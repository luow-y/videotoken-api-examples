#!/usr/bin/env python3
"""Cut AI video API costs by ~60% with Seedance 2.5 Draft Mode (480p -> 1080p/4K).

Stage 1: Render fast 480p drafts at $0.0485/s (~$0.24 per 5s clip).
Stage 2: Deterministically promote the winning draft_task ID to 1080p or 4K
         without re-rolling camera motion or subject framing.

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
            raise RuntimeError(f"Task {task_id} ended with {status}: {data}")
        time.sleep(5)
    raise TimeoutError(f"Timed out waiting for {task_id}")


def create_draft(api_key: str, prompt: str, ratio: str = "16:9", duration: int = 6) -> dict:
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
        "Idempotency-Key": str(uuid.uuid4()),
    }
    payload = {
        "model": "dreamina-seedance-2-5-cheap",
        "draft": True,
        "resolution": "480p",
        "ratio": ratio,
        "duration": duration,
        "prompt": prompt,
    }
    r = requests.post(f"{BASE_URL}/v1/videos", json=payload, headers=headers, timeout=30)
    r.raise_for_status()
    task_id = r.json()["id"]
    print(f"Stage 1 — Created 480p draft task: {task_id}")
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
        "model": "dreamina-seedance-2-5-cheap",
        "resolution": target_resolution,
        "content": [
            {"type": "draft_task", "draft_task": {"id": draft_task_id}},
        ],
    }
    r = requests.post(f"{BASE_URL}/v1/videos", json=payload, headers=headers, timeout=30)
    r.raise_for_status()
    task_id = r.json()["id"]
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
    parser.add_argument("--target", default="4k", choices=["1080p", "4k"])
    parser.add_argument("--promote-id", default=None, help="Promote an existing completed draft task ID directly")
    args = parser.parse_args()

    if args.promote_id:
        master = promote_draft(api_key, args.promote_id, args.target)
        print("Master ready:", master.get("video_url") or (master.get("output") or {}).get("video_url"))
        return

    draft = create_draft(api_key, args.prompt)
    draft_id = draft["id"]
    draft_url = draft.get("video_url") or (draft.get("output") or {}).get("video_url")
    print(f"Draft preview ready: {draft_url}")
    print(f"To promote this exact take to {args.target}, run:")
    print(f"  python3 python/seedance_draft_to_4k.py --promote-id {draft_id} --target {args.target}")


if __name__ == "__main__":
    main()
