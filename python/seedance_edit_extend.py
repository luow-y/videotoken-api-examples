#!/usr/bin/env python3
"""Seedance 2.5 Video Editing & Video Extension via VideoToken API.

Supports both live Seedance 2.5 channel families:
  1. Official Recommended (`seedance-2-5`, `seedance-2-5-flash`, 50% OFF official, R2 CDN):
     POST /v1/videos/generations -> poll GET /v1/tasks/{task_id}
  2. Official Ark v3 Token (`doubao-seedance-2-5-260628`, `doubao-seedance-2-5-flash-261115`, 28% OFF):
     POST /api/v3/contents/generations/tasks -> poll GET /api/v3/contents/generations/tasks/{id}
     (also supports ratio="adaptive" and duration=-1 on edit)

Examples:
  # Video Edit on Recommended Seedance 2.5 (R2 CDN)
  python3 python/seedance_edit_extend.py --mode edit --model seedance-2-5 \\
      --video-url https://cdn.example.com/source.mp4 \\
      --prompt "Edit @视频1: change the jacket to a deep crimson wool coat, warm sunset lighting, keep face and camera motion unchanged"

  # Video Extend on Official Ark v3 (adaptive ratio)
  python3 python/seedance_edit_extend.py --mode extend --model doubao-seedance-2-5-260628 \\
      --video-url https://cdn.example.com/source.mp4 --ratio adaptive --duration 4 \\
      --prompt "Extend @视频1 forward: continue smoothly from its last frame as the camera slowly pulls back"
"""

from __future__ import annotations

import argparse
import os
import sys
import time
import uuid

import requests

BASE_URL = os.environ.get("VIDEOTOKEN_BASE_URL", "https://video-token.cc").rstrip("/")


def is_ark_model(model: str) -> bool:
    return model.startswith("doubao-seedance-")


def submit_and_poll(api_key: str, payload: dict, ark: bool) -> dict:
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
        "Idempotency-Key": str(uuid.uuid4()),
    }
    submit_url = f"{BASE_URL}/api/v3/contents/generations/tasks" if ark else f"{BASE_URL}/v1/videos/generations"
    r = requests.post(submit_url, json=payload, headers=headers, timeout=30)
    r.raise_for_status()
    created = r.json()
    task_id = created["id"] if ark else created["task_id"]
    print(f"Submitted {payload['omni_reference_task_type']} task on {payload['model']}: {task_id}")

    poll_url = f"{BASE_URL}/api/v3/contents/generations/tasks/{task_id}" if ark else f"{BASE_URL}/v1/tasks/{task_id}"
    poll_headers = {"Authorization": f"Bearer {api_key}"}
    deadline = time.time() + 600
    while time.time() < deadline:
        res = requests.get(poll_url, headers=poll_headers, timeout=20)
        res.raise_for_status()
        data = res.json()
        status = data.get("status")
        print(f"  [{task_id}] status={status} progress={data.get('progress')}")
        if status == "succeeded":
            return data
        if status in ("failed", "cancelled", "expired"):
            raise RuntimeError(f"Task {task_id} ended with {status} (100% auto-refunded): {data}")
        time.sleep(5)
    raise TimeoutError(f"Timed out waiting for {task_id}")


def main() -> None:
    api_key = os.environ.get("VIDEOTOKEN_API_KEY", "").strip()
    if not api_key:
        print("Set VIDEOTOKEN_API_KEY first (https://video-token.cc/keys)", file=sys.stderr)
        sys.exit(1)

    parser = argparse.ArgumentParser(description="Seedance 2.5 Video Editing & Video Extension")
    parser.add_argument("--mode", required=True, choices=["edit", "extend"])
    parser.add_argument("--model", default="seedance-2-5")
    parser.add_argument("--video-url", required=True, help="Direct public HTTPS MP4 URL (or asset:// on Official Ark)")
    parser.add_argument("--prompt", required=True, help="Edit or extend instructions referencing @视频1")
    parser.add_argument("--resolution", default="720p", choices=["480p", "720p", "1080p", "4k"])
    parser.add_argument("--ratio", default="9:16", help="Explicit ratio (16:9, 9:16, etc.) or adaptive (Ark / ref-video)")
    parser.add_argument("--duration", type=int, default=5, help="Target seconds (4-30; -1 supported on Official Ark)")
    parser.add_argument("--no-audio", action="store_true", help="Disable generated audio")
    args = parser.parse_args()

    ark = is_ark_model(args.model)
    payload = {
        "model": args.model,
        "resolution": args.resolution,
        "ratio": args.ratio,
        "duration": args.duration,
        "generate_audio": not args.no_audio,
        "omni_reference_task_type": args.mode,
        "content": [
            {"type": "text", "text": args.prompt},
            {"type": "video_url", "role": "reference_video", "video_url": {"url": args.video_url}},
        ],
    }
    result = submit_and_poll(api_key, payload, ark=ark)
    video_url = result.get("content", {}).get("video_url") if ark else result.get("video_url")
    print("Output video ready:", video_url)


if __name__ == "__main__":
    main()
