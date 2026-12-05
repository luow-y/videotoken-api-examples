#!/usr/bin/env python3
"""Generate an AI video with Alibaba Wan 3.0 via VideoToken (55% OFF official, from $0.0225/s).

Supports both Wan 3.0 protocols (both deliver final MP4s via Cloudflare R2 CDN):
  - Standard (default): POST /v1/videos -> GET /v1/videos/{id} (status: completed)
  - DashScope Native (--native):
      POST /api/v1/services/aigc/video-generation/video-synthesis (X-DashScope-Async: enable)
      -> GET /api/v1/tasks/{task_id} (output.task_status: SUCCEEDED)

Duration supports 2-30s or -1 (auto duration: reserves 30s, settles actual decimal seconds).
Reference video inputs bill combined usage.duration (input_video_duration + output_video_duration <= 30s).

Docs: https://video-token.cc/blog/alibaba-wan-3-0-api-pricing-and-integration-guide
"""

from __future__ import annotations

import argparse
import os
import sys
import time
import uuid

import requests

BASE_URL = os.environ.get("VIDEOTOKEN_BASE_URL", "https://video-token.cc").rstrip("/")


def run_standard(api_key: str, args: argparse.Namespace) -> None:
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
        "Idempotency-Key": str(uuid.uuid4()),
    }
    payload = {
        "model": args.model,
        "prompt": args.prompt,
        "resolution": args.resolution,
        "ratio": args.ratio,
        "duration": args.duration,
        "generate_audio": True,
    }
    r = requests.post(f"{BASE_URL}/v1/videos", json=payload, headers=headers, timeout=30)
    r.raise_for_status()
    task_id = r.json()["id"]
    print(f"Submitted Wan 3.0 task (Standard): {task_id} ({args.model}, {args.resolution}, {args.duration}s)")

    poll_headers = {"Authorization": f"Bearer {api_key}"}
    for _ in range(120):
        res = requests.get(f"{BASE_URL}/v1/videos/{task_id}", headers=poll_headers, timeout=20)
        res.raise_for_status()
        data = res.json()
        status = data.get("status")
        print(f"  status={status} progress={data.get('progress')}")
        if status == "completed":
            url = data.get("video_url")
            usage = data.get("usage") or {}
            print(f"Cloudflare R2 MP4 ready: {url} (billed duration={usage.get('duration')}s)")
            video = requests.get(url, timeout=120)
            video.raise_for_status()
            with open(args.out, "wb") as f:
                f.write(video.content)
            print(f"Saved to {args.out}")
            return
        if status in ("failed", "cancelled", "expired"):
            raise RuntimeError(f"Task failed (100% auto-refunded): {data}")
        time.sleep(5)
    raise TimeoutError(f"Timed out waiting for {task_id}")


def run_dashscope_native(api_key: str, args: argparse.Namespace) -> None:
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
        "X-DashScope-Async": "enable",
        "Idempotency-Key": str(uuid.uuid4()),
    }
    payload = {
        "model": args.model,
        "input": {"prompt": args.prompt},
        "parameters": {
            "resolution": args.resolution,
            "ratio": args.ratio,
            "duration": args.duration,
            "audio": True,
        },
    }
    r = requests.post(
        f"{BASE_URL}/api/v1/services/aigc/video-generation/video-synthesis",
        json=payload,
        headers=headers,
        timeout=30,
    )
    r.raise_for_status()
    task_id = r.json()["output"]["task_id"]
    print(f"Submitted Wan 3.0 task (DashScope Native): {task_id} ({args.model}, {args.resolution}, {args.duration}s)")

    poll_headers = {"Authorization": f"Bearer {api_key}"}
    for _ in range(120):
        res = requests.get(f"{BASE_URL}/api/v1/tasks/{task_id}", headers=poll_headers, timeout=20)
        res.raise_for_status()
        data = res.json()
        out = data.get("output") or {}
        status = out.get("task_status")
        print(f"  task_status={status}")
        if status == "SUCCEEDED":
            url = out.get("video_url")
            usage = data.get("usage") or {}
            print(f"Cloudflare R2 MP4 ready: {url} (billed duration={usage.get('duration')}s)")
            video = requests.get(url, timeout=120)
            video.raise_for_status()
            with open(args.out, "wb") as f:
                f.write(video.content)
            print(f"Saved to {args.out}")
            return
        if status in ("FAILED", "CANCELED"):
            raise RuntimeError(f"Task failed (100% auto-refunded): {data}")
        time.sleep(5)
    raise TimeoutError(f"Timed out waiting for {task_id}")


def main() -> None:
    api_key = os.environ.get("VIDEOTOKEN_API_KEY", "").strip()
    if not api_key:
        print("Set VIDEOTOKEN_API_KEY first (https://video-token.cc/keys)", file=sys.stderr)
        sys.exit(1)

    parser = argparse.ArgumentParser(description="Call Alibaba Wan 3.0 via VideoToken API.")
    parser.add_argument(
        "--prompt",
        default="120fps macro slow motion of golden tonkotsu broth pouring into a handcrafted ceramic ramen bowl, backlit steam, warm Tokyo counter bokeh.",
    )
    parser.add_argument("--model", default="wan3.0-video", choices=["wan3.0-video", "wan3.0-video-prime"])
    parser.add_argument("--resolution", default="720p", choices=["480p", "720p", "1080p"])
    parser.add_argument("--ratio", default="9:16")
    parser.add_argument("--duration", type=int, default=5, help="2-30 seconds, or -1 for auto duration")
    parser.add_argument("--native", action="store_true", help="Use DashScope native /api/v1/services/aigc/video-generation/video-synthesis")
    parser.add_argument("--out", default="wan3_output.mp4")
    args = parser.parse_args()

    if args.native:
        run_dashscope_native(api_key, args)
    else:
        run_standard(api_key, args)


if __name__ == "__main__":
    main()
