#!/usr/bin/env python3
"""Generate, edit, or extend AI videos with Alibaba HappyWan (Wan 4 / Wan 4.0 / Black Falcon)
via VideoToken — 50% OFF official Alibaba Cloud USD list from $1 ($0.025/$0.05/$0.10 per second).

Supports both VideoToken HappyWan protocols (both mirror finished MP4s to Cloudflare R2 CDN):
  - DashScope Native (default):
      POST /api/v1/services/aigc/video-generation/video-synthesis (X-DashScope-Async: enable)
      -> GET /api/v1/tasks/{task_id} (output.task_status: SUCCEEDED)
  - Unified Standard (--standard):
      POST /v1/videos -> GET /v1/videos/{id} (status: completed)

Key HappyWan (Wan 4.0) capabilities:
  - Single-pass 4-45s multi-shot generation with native synchronized audio
  - Up to 70 multimodal reference assets (50 images + 10 videos + 10 audio tracks)
  - Video editing (omni_reference_task_type="edit") & extension ("extend")
  - Reference-video billing: billed duration = output_video_duration + input_video_duration
    (VideoToken probes actual input seconds and auto-refunds any unused pre-hold; failed jobs refund 100%).

Docs & Pricing:
  - https://video-token.cc/docs/video/happywan
  - https://video-token.cc/compare/happywan-api-pricing
"""

from __future__ import annotations

import argparse
import os
import sys
import time
import uuid

import requests

BASE_URL = os.environ.get("VIDEOTOKEN_BASE_URL", "https://video-token.cc").rstrip("/")


def run_dashscope_native(api_key: str, args: argparse.Namespace) -> None:
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
        "X-DashScope-Async": "enable",
        "Idempotency-Key": str(uuid.uuid4()),
    }

    input_obj: dict = {"prompt": args.prompt}
    if args.first_frame:
        input_obj["img_url"] = args.first_frame

    media: list[dict] = []
    for img_url in args.ref_image or []:
        media.append({"type": "reference_image", "url": img_url})
    for vid_url in args.ref_video or []:
        media.append({"type": "reference_video", "url": vid_url})
    for aud_url in args.ref_audio or []:
        media.append({"type": "reference_audio", "url": aud_url})
    if media:
        input_obj["media"] = media

    parameters: dict = {
        "resolution": args.resolution,
        "ratio": args.ratio,
        "duration": args.duration,
        "audio": not args.no_audio,
    }
    if args.task_type:
        parameters["omni_reference_task_type"] = args.task_type

    payload = {
        "model": "happywan",
        "input": input_obj,
        "parameters": parameters,
    }

    r = requests.post(
        f"{BASE_URL}/api/v1/services/aigc/video-generation/video-synthesis",
        json=payload,
        headers=headers,
        timeout=30,
    )
    r.raise_for_status()
    task_id = r.json()["output"]["task_id"]
    print(
        f"Submitted HappyWan (Wan 4.0) task (DashScope Native): {task_id} "
        f"(resolution={args.resolution}, duration={args.duration}s, refs={len(media)})"
    )

    poll_headers = {"Authorization": f"Bearer {api_key}"}
    for _ in range(180):
        res = requests.get(f"{BASE_URL}/api/v1/tasks/{task_id}", headers=poll_headers, timeout=20)
        res.raise_for_status()
        data = res.json()
        out = data.get("output") or {}
        status = out.get("task_status")
        print(f"  task_status={status}")
        if status == "SUCCEEDED":
            url = out.get("video_url")
            usage = data.get("usage") or {}
            print(
                f"Cloudflare R2 MP4 ready: {url}\n"
                f"  usage: total={usage.get('duration')}s "
                f"(output={usage.get('output_video_duration')}s, input={usage.get('input_video_duration', 0)}s)"
            )
            video = requests.get(url, timeout=180)
            video.raise_for_status()
            with open(args.out, "wb") as f:
                f.write(video.content)
            print(f"Saved to {args.out}")
            return
        if status in ("FAILED", "CANCELED"):
            raise RuntimeError(f"Task failed (100% auto-refunded): {data}")
        time.sleep(5)
    raise TimeoutError(f"Timed out waiting for {task_id}")


def run_standard(api_key: str, args: argparse.Namespace) -> None:
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
        "Idempotency-Key": str(uuid.uuid4()),
    }
    media: list[dict] = []
    if args.first_frame:
        media.append({"type": "first_frame", "url": args.first_frame})
    for img_url in args.ref_image or []:
        media.append({"type": "reference_image", "url": img_url})
    for vid_url in args.ref_video or []:
        media.append({"type": "reference_video", "url": vid_url})
    for aud_url in args.ref_audio or []:
        media.append({"type": "reference_audio", "url": aud_url})

    payload: dict = {
        "model": "happywan",
        "prompt": args.prompt,
        "resolution": args.resolution,
        "ratio": args.ratio,
        "duration": args.duration,
        "generate_audio": not args.no_audio,
    }
    if media:
        payload["media"] = media
    if args.task_type:
        payload["omni_reference_task_type"] = args.task_type

    r = requests.post(f"{BASE_URL}/v1/videos", json=payload, headers=headers, timeout=30)
    r.raise_for_status()
    task_id = r.json()["id"]
    print(f"Submitted HappyWan (Wan 4.0) task (Standard): {task_id} ({args.resolution}, {args.duration}s)")

    poll_headers = {"Authorization": f"Bearer {api_key}"}
    for _ in range(180):
        res = requests.get(f"{BASE_URL}/v1/videos/{task_id}", headers=poll_headers, timeout=20)
        res.raise_for_status()
        data = res.json()
        status = data.get("status")
        print(f"  status={status} progress={data.get('progress')}")
        if status == "completed":
            url = data.get("video_url")
            usage = data.get("usage") or {}
            print(f"Cloudflare R2 MP4 ready: {url} (billed duration={usage.get('duration')}s)")
            video = requests.get(url, timeout=180)
            video.raise_for_status()
            with open(args.out, "wb") as f:
                f.write(video.content)
            print(f"Saved to {args.out}")
            return
        if status in ("failed", "cancelled", "expired"):
            raise RuntimeError(f"Task failed (100% auto-refunded): {data}")
        time.sleep(5)
    raise TimeoutError(f"Timed out waiting for {task_id}")


def main() -> None:
    api_key = os.environ.get("VIDEOTOKEN_API_KEY", "").strip()
    if not api_key:
        print("Set VIDEOTOKEN_API_KEY first (https://video-token.cc/keys)", file=sys.stderr)
        sys.exit(1)

    parser = argparse.ArgumentParser(
        description="Call Alibaba HappyWan (Wan 4 / Wan 4.0) via VideoToken API (50% OFF official)."
    )
    parser.add_argument(
        "--prompt",
        default=(
            "Multi-shot 15s Kyoto cedar teahouse sequence at dusk: Shot 1 slow dolly through rain-beaded "
            "shoji doors toward warm lantern light; Shot 2 close-up whisking vibrant ceremonial matcha in "
            "dark raku pottery with rising steam; Shot 3 serene pull-back revealing maple courtyard rain, "
            "soft shamisen and rain ambience."
        ),
    )
    parser.add_argument("--resolution", default="720p", choices=["480p", "720p", "1080p"])
    parser.add_argument("--ratio", default="16:9", help="e.g. 16:9, 9:16, 1:1, 4:3, 3:4, or auto")
    parser.add_argument("--duration", type=int, default=15, help="Single-pass output length: 4-45 seconds")
    parser.add_argument("--first-frame", help="Optional public HTTPS image URL for first frame")
    parser.add_argument("--ref-image", action="append", help="Public HTTPS reference image URL (repeatable, up to 50)")
    parser.add_argument("--ref-video", action="append", help="Public HTTPS reference video URL (repeatable, up to 10)")
    parser.add_argument("--ref-audio", action="append", help="Public HTTPS reference audio URL (repeatable, up to 10)")
    parser.add_argument("--task-type", choices=["edit", "extend"], help="Optional video edit or extend mode")
    parser.add_argument("--no-audio", action="store_true", help="Disable native synchronized audio")
    parser.add_argument("--standard", action="store_true", help="Use unified POST /v1/videos instead of DashScope native")
    parser.add_argument("--out", default="happywan_output.mp4")
    args = parser.parse_args()

    if args.standard:
        run_standard(api_key, args)
    else:
        run_dashscope_native(api_key, args)


if __name__ == "__main__":
    main()
