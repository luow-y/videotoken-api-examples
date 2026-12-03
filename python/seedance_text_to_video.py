#!/usr/bin/env python3
"""Generate an AI video with ByteDance Seedance 2.5 via VideoToken REST API.

Docs: https://video-token.cc/blog/seedance-2-5-api-python-tutorial
"""

from __future__ import annotations

import argparse
import os
import sys
import time
import uuid
import requests

BASE_URL = os.environ.get("VIDEOTOKEN_BASE_URL", "https://video-token.cc").rstrip("/")


def generate_seedance_video(
    api_key: str,
    prompt: str,
    model: str = "dreamina-seedance-2-5-cheap",
    resolution: str = "720p",
    ratio: str = "16:9",
    duration: int = 5,
    generate_audio: bool = True,
    image_url: str | None = None,
    output_path: str = "seedance_output.mp4",
) -> str:
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
        "Idempotency-Key": str(uuid.uuid4()),
    }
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

    resp = requests.post(f"{BASE_URL}/v1/videos", json=payload, headers=headers, timeout=30)
    resp.raise_for_status()
    task = resp.json()
    task_id = task["id"]
    print(f"Submitted task: {task_id} (model={model}, resolution={resolution}, duration={duration}s)")

    poll_headers = {"Authorization": f"Bearer {api_key}"}
    deadline = time.time() + 600
    while time.time() < deadline:
        poll = requests.get(f"{BASE_URL}/v1/tasks/{task_id}", headers=poll_headers, timeout=20)
        poll.raise_for_status()
        data = poll.json()
        status = data.get("status")
        print(f"  status={status} progress={data.get('progress')}")

        if status == "succeeded":
            video_url = data.get("video_url") or (data.get("output") or {}).get("video_url")
            if not video_url:
                raise RuntimeError(f"Succeeded task missing video_url: {data}")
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
    parser.add_argument("--model", default="dreamina-seedance-2-5-cheap")
    parser.add_argument("--resolution", default="720p", choices=["480p", "720p"])
    parser.add_argument("--ratio", default="16:9")
    parser.add_argument("--duration", type=int, default=5)
    parser.add_argument("--image-url", default=None, help="Optional public HTTPS image URL for image-to-video")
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
