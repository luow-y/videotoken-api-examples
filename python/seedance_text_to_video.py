#!/usr/bin/env python3
"""Generate an AI video with ByteDance Seedance 2.5 via VideoToken REST API.

Supports both per-second Seedance 2.5 tiers with their exact protocols:
  - Official Recommended (`seedance-2-5`, `seedance-2-5-flash`, 480p-4K, R2 CDN, Draft Mode, ~52%-56% off BytePlus):
      POST /v1/videos/generations -> GET /v1/tasks/{task_id} (status: succeeded)
  - Value (`dreamina-seedance-2-5-cheap`, `dreamina-seedance-2-5-flash-cheap`, 480p/720p, R2 CDN, ~65%-68% off BytePlus):
      POST /v1/videos             -> GET /v1/videos/{id}     (status: completed)

Docs: https://video-token.cc/blog/seedance-2-5-api-python-tutorial
"""

from __future__ import annotations

import argparse
import os
import sys
import time
import uuid
from typing import Optional

import requests

BASE_URL = os.environ.get("VIDEOTOKEN_BASE_URL", "https://video-token.cc").rstrip("/")
VALUE_MODELS = {
    "dreamina-seedance-2-5-cheap",
    "dreamina-seedance-2-5-flash-cheap",
    "dreamina-seedance-2-0-cheap",
}


def generate_seedance_video(
    api_key: str,
    prompt: str,
    model: str = "seedance-2-5",
    resolution: str = "720p",
    ratio: str = "16:9",
    duration: int = 5,
    generate_audio: bool = True,
    image_url: Optional[str] = None,
    output_path: str = "seedance_output.mp4",
) -> str:
    use_legacy = model in VALUE_MODELS
    if use_legacy and resolution not in ("480p", "720p"):
        raise ValueError(
            f"{model} supports 480p and 720p only. Use --model seedance-2-5 for 1080p/4k."
        )

    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
        "Idempotency-Key": str(uuid.uuid4()),
    }

    if use_legacy:
        payload: dict = {
            "model": model,
            "prompt": prompt,
            "resolution": resolution,
            "ratio": ratio,
            "duration": duration,
            "generate_audio": generate_audio,
        }
        if image_url:
            payload["image_url"] = image_url
        submit_url = f"{BASE_URL}/v1/videos"
        resp = requests.post(submit_url, json=payload, headers=headers, timeout=30)
        resp.raise_for_status()
        task = resp.json()
        task_id = task["id"]
        poll_url = f"{BASE_URL}/v1/videos/{task_id}"
        done_status = "completed"
    else:
        content: list[dict] = [{"type": "text", "text": prompt}]
        if image_url:
            content.append(
                {
                    "type": "image_url",
                    "image_url": {"url": image_url},
                    "role": "first_frame",
                }
            )
        payload = {
            "model": model,
            "content": content,
            "resolution": resolution,
            "ratio": ratio,
            "duration": duration,
            "generate_audio": generate_audio,
        }
        submit_url = f"{BASE_URL}/v1/videos/generations"
        resp = requests.post(submit_url, json=payload, headers=headers, timeout=30)
        resp.raise_for_status()
        task = resp.json()
        task_id = task["task_id"]
        poll_url = f"{BASE_URL}/v1/tasks/{task_id}"
        done_status = "succeeded"

    print(f"Submitted task: {task_id} via {submit_url} (model={model}, resolution={resolution}, duration={duration}s)")

    poll_headers = {"Authorization": f"Bearer {api_key}"}
    deadline = time.time() + 600
    while time.time() < deadline:
        poll = requests.get(poll_url, headers=poll_headers, timeout=20)
        poll.raise_for_status()
        data = poll.json()
        status = data.get("status")
        print(f"  status={status} progress={data.get('progress')}")

        if status == done_status:
            video_url = data.get("video_url") or (data.get("output") or {}).get("video_url")
            if not video_url:
                raise RuntimeError(f"Completed task missing video_url: {data}")
            print(f"Ready: {video_url}")
            video = requests.get(video_url, timeout=120)
            video.raise_for_status()
            with open(output_path, "wb") as f:
                f.write(video.content)
            print(f"Saved to {output_path}")
            return output_path

        if status in ("failed", "cancelled", "expired"):
            raise RuntimeError(f"Task {task_id} ended with {status} (100% auto-refunded): {data}")

        time.sleep(5)

    raise TimeoutError(f"Timed out waiting for task {task_id}")


def main() -> None:
    api_key = os.environ.get("VIDEOTOKEN_API_KEY", "").strip()
    if not api_key:
        print("Set VIDEOTOKEN_API_KEY first (create one at https://video-token.cc/keys)", file=sys.stderr)
        sys.exit(1)

    parser = argparse.ArgumentParser(description="Call Seedance 2.5 via VideoToken API.")
    parser.add_argument(
        "--prompt",
        default="Slow 85mm macro push-in on a smoked-glass luxury perfume bottle resting on wet black basalt, warm golden caustic light rays, crisp mist, photorealistic commercial cinematography.",
    )
    parser.add_argument(
        "--model",
        default="seedance-2-5",
        help="seedance-2-5 (Official Recommended, R2 CDN, 480p-4K) or dreamina-seedance-2-5-cheap (Value, 480p/720p)",
    )
    parser.add_argument("--resolution", default="720p", choices=["480p", "720p", "1080p", "4k"])
    parser.add_argument("--ratio", default="16:9", help="Explicit ratio (e.g. 16:9, 9:16, 1:1)")
    parser.add_argument("--duration", type=int, default=5, help="Clip duration in seconds (4-30 for seedance-2-5)")
    parser.add_argument("--image-url", default=None, help="Optional public HTTPS image URL for first-frame image-to-video")
    parser.add_argument("--out", default="seedance_output.mp4")
    args = parser.parse_args()

    generate_seedance_video(
        api_key=api_key,
        prompt=args.prompt,
        model=args.model,
        resolution=args.resolution,
        ratio=args.ratio,
        duration=args.duration,
        image_url=args.image_url,
        output_path=args.out,
    )


if __name__ == "__main__":
    main()
