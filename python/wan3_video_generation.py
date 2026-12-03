#!/usr/bin/env python3
"""Generate an AI video with Alibaba Wan 3.0 via VideoToken (from $0.0205/s).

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
    parser.add_argument("--duration", type=int, default=5)
    parser.add_argument("--out", default="wan3_output.mp4")
    args = parser.parse_args()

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
    print(f"Submitted Wan 3.0 task: {task_id} ({args.model}, {args.resolution}, {args.duration}s)")

    poll_headers = {"Authorization": f"Bearer {api_key}"}
    for _ in range(120):
        res = requests.get(f"{BASE_URL}/v1/tasks/{task_id}", headers=poll_headers, timeout=20)
        res.raise_for_status()
        data = res.json()
        status = data.get("status")
        print(f"  status={status} progress={data.get('progress')}")
        if status == "succeeded":
            url = data.get("video_url") or (data.get("output") or {}).get("video_url")
            print(f"Cloudflare R2 MP4 ready: {url}")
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


if __name__ == "__main__":
    main()
