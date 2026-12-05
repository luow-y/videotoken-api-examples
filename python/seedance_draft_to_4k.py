#!/usr/bin/env python3
"""Cut AI video API costs by iterating at 480p and promoting the winning take to HD/4K.

Supports both Draft-capable Seedance 2.5 flagship tiers:
  1. Official Recommended `seedance-2-5` (`POST /v1/videos/generations`, Cloudflare R2 CDN):
     - Stage 1: Render 480p drafts at $0.0538/s (50% OFF official, text or first_frame).
     - Stage 2: Promote winning `draft_task` to `1080p` ($0.2843/s) or `4k` ($0.4569/s).
  2. Official Ark v3 `doubao-seedance-2-5-260628` (`POST /api/v3/contents/generations/tasks`, 28% OFF tokens):
     - Stage 1: Render 480p drafts (`draft: true`, supports `ratio: "adaptive"` and `first_frame`).
     - Stage 2: Promote winning `draft_task` to `720p`, `1080p`, or `4k`.

Full guide: https://video-token.cc/blog/seedance-2-5-draft-mode-480p-to-4k-workflow
"""

from __future__ import annotations

import argparse
import os
import sys
import time
import uuid

import requests

BASE_URL = os.environ.get("VIDEOTOKEN_BASE_URL", "https://video-token.cc").rstrip("/")


def is_ark(model: str) -> bool:
    return model.startswith("doubao-seedance-")


def wait_task(api_key: str, task_id: str, ark: bool) -> dict:
    headers = {"Authorization": f"Bearer {api_key}"}
    poll_url = f"{BASE_URL}/api/v3/contents/generations/tasks/{task_id}" if ark else f"{BASE_URL}/v1/tasks/{task_id}"
    deadline = time.time() + 600
    while time.time() < deadline:
        r = requests.get(poll_url, headers=headers, timeout=20)
        r.raise_for_status()
        data = r.json()
        status = data.get("status")
        print(f"  [{task_id}] status={status} progress={data.get('progress')}")
        if status == "succeeded":
            return data
        if status in ("failed", "cancelled", "expired"):
            raise RuntimeError(f"Task {task_id} ended with {status} (100% auto-refunded): {data}")
        time.sleep(5)
    raise TimeoutError(f"Timed out waiting for {task_id}")


def create_draft(
    api_key: str,
    model: str,
    prompt: str,
    ratio: str = "16:9",
    duration: int = 5,
    first_frame: str | None = None,
) -> dict:
    ark = is_ark(model)
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
        "Idempotency-Key": str(uuid.uuid4()),
    }
    content: list[dict] = [{"type": "text", "text": prompt}]
    if first_frame:
        content.append({"type": "image_url", "role": "first_frame", "image_url": {"url": first_frame}})
    payload = {
        "model": model,
        "draft": True,
        "resolution": "480p",
        "ratio": ratio,
        "duration": duration,
        "content": content,
    }
    url = f"{BASE_URL}/api/v3/contents/generations/tasks" if ark else f"{BASE_URL}/v1/videos/generations"
    r = requests.post(url, json=payload, headers=headers, timeout=30)
    r.raise_for_status()
    created = r.json()
    task_id = created["id"] if ark else created["task_id"]
    print(f"Stage 1 — Created 480p draft task on {model}: {task_id}")
    return wait_task(api_key, task_id, ark=ark)


def promote_draft(api_key: str, model: str, draft_task_id: str, target_resolution: str = "4k") -> dict:
    """Promote an approved 480p draft to high resolution.

    - `seedance-2-5`: target_resolution must be `1080p` or `4k` (omit prompt, ratio, duration, generate_audio).
    - `doubao-seedance-2-5-260628`: target_resolution supports `720p`, `1080p`, or `4k`.
    """
    ark = is_ark(model)
    if not ark and target_resolution == "720p":
        raise ValueError("seedance-2-5 draft promotion requires target resolution 1080p or 4k (use doubao-seedance-2-5-260628 for 720p)")
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
        "Idempotency-Key": str(uuid.uuid4()),
    }
    payload = {
        "model": model,
        "resolution": target_resolution,
        "content": [
            {"type": "draft_task", "draft_task": {"id": draft_task_id}},
        ],
    }
    url = f"{BASE_URL}/api/v3/contents/generations/tasks" if ark else f"{BASE_URL}/v1/videos/generations"
    r = requests.post(url, json=payload, headers=headers, timeout=30)
    r.raise_for_status()
    created = r.json()
    task_id = created["id"] if ark else created["task_id"]
    print(f"Stage 2 — Promoting draft {draft_task_id} on {model} to {target_resolution}: {task_id}")
    return wait_task(api_key, task_id, ark=ark)


def main() -> None:
    api_key = os.environ.get("VIDEOTOKEN_API_KEY", "").strip()
    if not api_key:
        print("Set VIDEOTOKEN_API_KEY first (https://video-token.cc/keys)", file=sys.stderr)
        sys.exit(1)

    parser = argparse.ArgumentParser(description="Seedance 2.5 Draft Mode (480p -> 720p/1080p/4K)")
    parser.add_argument("--model", default="seedance-2-5", choices=["seedance-2-5", "doubao-seedance-2-5-260628"])
    parser.add_argument(
        "--prompt",
        default="Continuous stabilized aerial drone shot gliding smoothly over a minimalist concrete cliffside villa overlooking the Pacific Ocean at golden hour.",
    )
    parser.add_argument("--first-frame", default=None, help="Optional direct HTTPS image URL for first_frame draft")
    parser.add_argument("--ratio", default="16:9", help="Explicit ratio (16:9, 9:16, etc.) or adaptive on Official Ark")
    parser.add_argument("--duration", type=int, default=5, help="Duration in seconds (4-30)")
    parser.add_argument("--target", default="4k", choices=["720p", "1080p", "4k"])
    parser.add_argument("--promote-id", default=None, help="Promote an existing succeeded draft task_id directly")
    args = parser.parse_args()

    ark = is_ark(args.model)
    if args.promote_id:
        master = promote_draft(api_key, args.model, args.promote_id, args.target)
        url = master.get("content", {}).get("video_url") if ark else master.get("video_url")
        print("Master video ready:", url)
        return

    draft = create_draft(api_key, args.model, args.prompt, ratio=args.ratio, duration=args.duration, first_frame=args.first_frame)
    draft_id = draft["id"] if ark else draft["task_id"]
    draft_url = draft.get("content", {}).get("video_url") if ark else draft.get("video_url")
    print(f"Draft preview ready: {draft_url}")
    print(f"To promote this exact take to {args.target}, run:")
    print(f"  python3 python/seedance_draft_to_4k.py --model {args.model} --promote-id {draft_id} --target {args.target}")


if __name__ == "__main__":
    main()
