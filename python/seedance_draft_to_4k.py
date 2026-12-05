#!/usr/bin/env python3
"""Cut AI video API costs by iterating at 480p and promoting the winning take to 1080p/4K.

Uses Official Recommended `seedance-2-5` on `POST /v1/videos/generations` (the per-second
Seedance 2.5 tier supporting Draft Mode, 480p-4K output, and Cloudflare R2 CDN delivery):
  - Stage 1: Render fast 480p drafts at $0.0538/s (50% OFF official, ~$0.27 per 5s clip).
  - Stage 2: Deterministically promote the winning `draft_task` ID to 1080p ($0.2843/s)
             or 4K ($0.4569/s) without re-rolling camera motion or subject framing.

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
MODEL = "seedance-2-5"


def wait_task(api_key: str, task_id: str) -> dict:
    headers = {"Authorization": f"Bearer {api_key}"}
    deadline = time.time() + 600
    while time.time() < deadline:
        r = requests.get(f"{BASE_URL}/v1/tasks/{task_id}", headers=headers, timeout=20)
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


def create_draft(api_key: str, prompt: str, ratio: str = "16:9", duration: int = 5) -> dict:
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
        "Idempotency-Key": str(uuid.uuid4()),
    }
    payload = {
        "model": MODEL,
        "draft": True,
        "resolution": "480p",
        "ratio": ratio,
        "duration": duration,
        "content": [{"type": "text", "text": prompt}],
    }
    r = requests.post(f"{BASE_URL}/v1/videos/generations", json=payload, headers=headers, timeout=30)
    r.raise_for_status()
    task_id = r.json()["task_id"]
    print(f"Stage 1 — Created 480p draft task on {MODEL}: {task_id}")
    return wait_task(api_key, task_id)


def promote_draft(api_key: str, draft_task_id: str, target_resolution: str = "4k") -> dict:
    """Promote an approved 480p draft to 1080p or 4k.

    Note: Omit prompt, ratio, duration, and generate_audio on promotion;
    Seedance inherits every original parameter deterministically from the draft.
    """
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
        "Idempotency-Key": str(uuid.uuid4()),
    }
    payload = {
        "model": MODEL,
        "resolution": target_resolution,
        "content": [
            {"type": "draft_task", "draft_task": {"id": draft_task_id}},
        ],
    }
    r = requests.post(f"{BASE_URL}/v1/videos/generations", json=payload, headers=headers, timeout=30)
    r.raise_for_status()
    task_id = r.json()["task_id"]
    print(f"Stage 2 — Promoting draft {draft_task_id} to {target_resolution}: {task_id}")
    return wait_task(api_key, task_id)


def main() -> None:
    api_key = os.environ.get("VIDEOTOKEN_API_KEY", "").strip()
    if not api_key:
        print("Set VIDEOTOKEN_API_KEY first (https://video-token.cc/keys)", file=sys.stderr)
        sys.exit(1)

    parser = argparse.ArgumentParser(description="Seedance 2.5 Draft Mode (480p -> 1080p/4K)")
    parser.add_argument(
        "--prompt",
        default="Continuous stabilized aerial drone shot gliding smoothly over a minimalist concrete cliffside villa overlooking the Pacific Ocean at golden hour.",
    )
    parser.add_argument("--ratio", default="16:9", help="Explicit ratio (16:9, 9:16, 1:1, etc.)")
    parser.add_argument("--duration", type=int, default=5, help="Duration in seconds (4-30)")
    parser.add_argument("--target", default="4k", choices=["1080p", "4k"])
    parser.add_argument("--promote-id", default=None, help="Promote an existing succeeded draft task_id directly")
    args = parser.parse_args()

    if args.promote_id:
        master = promote_draft(api_key, args.promote_id, args.target)
        print("Master R2 MP4 ready:", master.get("video_url"))
        return

    draft = create_draft(api_key, args.prompt, ratio=args.ratio, duration=args.duration)
    draft_id = draft["task_id"]
    print(f"Draft preview ready (R2 CDN): {draft.get('video_url')}")
    print(f"To promote this exact take to {args.target}, run:")
    print(f"  python3 python/seedance_draft_to_4k.py --promote-id {draft_id} --target {args.target}")


if __name__ == "__main__":
    main()
