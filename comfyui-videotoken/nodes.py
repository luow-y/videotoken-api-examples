"""ComfyUI custom nodes for VideoToken (https://video-token.cc).

Run ByteDance Seedance 2.5 / 2.5 Flash (50% OFF official USD list from $1, up to 4K,
Draft Mode, Video Edit & Extend) and Alibaba Wan 3.0 / Prime (55% / 45% OFF from $1)
directly inside ComfyUI without local GPU VRAM limits.
"""

from __future__ import annotations

import json
import os
import re
import time
import uuid
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple
from urllib.error import HTTPError
from urllib.parse import quote
from urllib.request import Request, urlopen

DEFAULT_BASE_URL = os.environ.get("VIDEOTOKEN_BASE_URL", "https://video-token.cc").rstrip("/")
USER_AGENT = "ComfyUI-VideoToken/1.0 (+https://video-token.cc)"


def _http_json(
    method: str,
    url: str,
    *,
    headers: Optional[Dict[str, str]] = None,
    payload: Optional[Dict[str, Any]] = None,
    timeout: int = 30,
) -> Dict[str, Any]:
    req_headers = {"User-Agent": USER_AGENT, **(headers or {})}
    body = None
    if payload is not None:
        body = json.dumps(payload).encode("utf-8")
        req_headers.setdefault("Content-Type", "application/json")
    req = Request(url, data=body, headers=req_headers, method=method)
    try:
        with urlopen(req, timeout=timeout) as resp:
            raw = resp.read().decode("utf-8", errors="replace")
            return json.loads(raw) if raw.strip() else {}
    except HTTPError as exc:
        err_body = exc.read().decode("utf-8", errors="replace")
        raise RuntimeError(f"HTTP {exc.code} from {url}: {err_body}") from exc


def _resolve_api_key(api_key: str) -> str:
    key = (api_key or "").strip() or os.environ.get("VIDEOTOKEN_API_KEY", "").strip()
    if not key:
        raise ValueError(
            "VideoToken API key required. Set VIDEOTOKEN_API_KEY in your environment "
            "or paste a key from https://video-token.cc/keys into the node's api_key field."
        )
    return key


def _assert_public_url(url: str, field_name: str) -> str:
    cleaned = (url or "").strip()
    if not cleaned:
        return ""
    if re.match(r"^data:", cleaned, re.IGNORECASE):
        raise ValueError(
            f"{field_name} cannot be an inline Base64 data URI (gateway rejects Base64 with "
            "HTTP 400 base64_media_unsupported). Pass a direct public http:// or https:// URL."
        )
    if not re.match(r"^https?://", cleaned, re.IGNORECASE):
        raise ValueError(f"{field_name} must start with http:// or https://")
    return cleaned


def _get_output_dir() -> Path:
    try:
        import folder_paths  # type: ignore

        base = Path(folder_paths.get_output_directory())
    except Exception:
        base = Path.cwd() / "output"
    out_dir = base / "videotoken"
    out_dir.mkdir(parents=True, exist_ok=True)
    return out_dir


def _download_mp4(video_url: str, prefix: str, task_id: str) -> str:
    safe_id = re.sub(r"[^a-zA-Z0-9_-]+", "_", task_id)[:48] or uuid.uuid4().hex[:12]
    target = _get_output_dir() / f"{prefix}_{safe_id}.mp4"
    req = Request(video_url, headers={"User-Agent": USER_AGENT}, method="GET")
    with urlopen(req, timeout=180) as r:
        with open(target, "wb") as f:
            while True:
                chunk = r.read(1024 * 256)
                if not chunk:
                    break
                f.write(chunk)
    return str(target)


def _extract_video_url(data: Dict[str, Any]) -> str:
    return (
        data.get("video_url")
        or (data.get("content") or {}).get("video_url")
        or (data.get("output") or {}).get("video_url")
        or data.get("url")
        or ""
    )


def _poll_task(
    poll_url: str,
    api_key: str,
    done_statuses: Tuple[str, ...],
    fail_statuses: Tuple[str, ...],
    timeout_sec: int,
    poll_interval_sec: int = 5,
) -> Dict[str, Any]:
    headers = {"Authorization": f"Bearer {api_key}"}
    deadline = time.time() + max(15, int(timeout_sec))
    while time.time() < deadline:
        data = _http_json("GET", poll_url, headers=headers, timeout=25)
        status = str(data.get("status") or (data.get("output") or {}).get("task_status") or "").lower()
        if status in done_statuses:
            return data
        if status in fail_statuses:
            raise RuntimeError(
                f"VideoToken task ended with status='{status}' "
                f"(100% of reserved USD balance is automatically refunded): {json.dumps(data)}"
            )
        time.sleep(poll_interval_sec)
    raise TimeoutError(f"Timed out after {timeout_sec}s polling {poll_url}")


def build_seedance_payload(
    *,
    prompt: str,
    model: str,
    resolution: str,
    ratio: str,
    duration: int,
    generate_audio: bool,
    draft_mode: bool = False,
    draft_task_id: str = "",
    first_frame_url: str = "",
    last_frame_url: str = "",
) -> Dict[str, Any]:
    draft_id = (draft_task_id or "").strip()
    if draft_id:
        if model != "seedance-2-5":
            raise ValueError("Draft promotion requires model='seedance-2-5'.")
        if resolution not in ("1080p", "4k"):
            raise ValueError("On seedance-2-5, draft promotion supports resolution='1080p' or '4k'.")
        return {
            "model": model,
            "resolution": resolution,
            "generate_audio": bool(generate_audio),
            "content": [{"type": "draft_task", "draft_task": {"id": draft_id}}],
        }

    first_url = _assert_public_url(first_frame_url, "first_frame_url")
    last_url = _assert_public_url(last_frame_url, "last_frame_url")
    if not (prompt or "").strip():
        raise ValueError("prompt cannot be empty unless draft_task_id is set.")

    content: List[Dict[str, Any]] = [{"type": "text", "text": prompt.strip()}]
    if first_url:
        content.append({"type": "image_url", "role": "first_frame", "image_url": {"url": first_url}})
    if last_url:
        content.append({"type": "image_url", "role": "last_frame", "image_url": {"url": last_url}})

    payload: Dict[str, Any] = {
        "model": model,
        "resolution": "480p" if draft_mode else resolution,
        "ratio": ratio,
        "duration": int(duration),
        "generate_audio": bool(generate_audio),
        "content": content,
    }
    if draft_mode:
        payload["draft"] = True
    return payload


class VideoTokenSeedance25Node:
    """Generate AI videos with ByteDance Seedance 2.5 / Flash (50% OFF official from $1)."""

    CATEGORY = "VideoToken/AI Video"
    FUNCTION = "generate"
    RETURN_TYPES = ("STRING", "STRING", "STRING", "STRING")
    RETURN_NAMES = ("video_path", "video_url", "task_id", "metadata_json")
    OUTPUT_NODE = True

    @classmethod
    def INPUT_TYPES(cls) -> Dict[str, Any]:
        return {
            "required": {
                "prompt": (
                    "STRING",
                    {
                        "multiline": True,
                        "default": "Cinematic studio commercial macro shot of an obsidian luxury watch emerging from dark water, golden rim light, slow dolly push-in. Audio: subtle water ripple and resonant bass swell.",
                    },
                ),
                "model": (["seedance-2-5", "seedance-2-5-flash", "seedance-2-0"], {"default": "seedance-2-5"}),
                "resolution": (["480p", "720p", "1080p", "4k"], {"default": "720p"}),
                "ratio": (["16:9", "9:16", "1:1", "4:3", "3:4", "21:9"], {"default": "16:9"}),
                "duration": ("INT", {"default": 5, "min": 4, "max": 30, "step": 1}),
                "generate_audio": ("BOOLEAN", {"default": True}),
                "draft_mode": ("BOOLEAN", {"default": False}),
                "download_to_output": ("BOOLEAN", {"default": True}),
                "timeout_seconds": ("INT", {"default": 360, "min": 30, "max": 900, "step": 15}),
            },
            "optional": {
                "api_key": ("STRING", {"default": "", "multiline": False}),
                "first_frame_url": ("STRING", {"default": "", "multiline": False}),
                "last_frame_url": ("STRING", {"default": "", "multiline": False}),
                "draft_task_id": ("STRING", {"default": "", "multiline": False}),
                "base_url": ("STRING", {"default": DEFAULT_BASE_URL, "multiline": False}),
            },
        }

    def generate(
        self,
        prompt: str,
        model: str,
        resolution: str,
        ratio: str,
        duration: int,
        generate_audio: bool,
        draft_mode: bool,
        download_to_output: bool,
        timeout_seconds: int,
        api_key: str = "",
        first_frame_url: str = "",
        last_frame_url: str = "",
        draft_task_id: str = "",
        base_url: str = DEFAULT_BASE_URL,
    ) -> Tuple[str, str, str, str]:
        key = _resolve_api_key(api_key)
        base = (base_url or DEFAULT_BASE_URL).rstrip("/")
        payload = build_seedance_payload(
            prompt=prompt,
            model=model,
            resolution=resolution,
            ratio=ratio,
            duration=duration,
            generate_audio=generate_audio,
            draft_mode=draft_mode,
            draft_task_id=draft_task_id,
            first_frame_url=first_frame_url,
            last_frame_url=last_frame_url,
        )
        headers = {
            "Authorization": f"Bearer {key}",
            "Content-Type": "application/json",
            "Idempotency-Key": str(uuid.uuid4()),
        }
        submit_data = _http_json("POST", f"{base}/v1/videos/generations", headers=headers, payload=payload, timeout=30)
        task_id = submit_data.get("task_id") or submit_data.get("id")
        if not task_id:
            raise RuntimeError(f"Missing task_id in submit response: {submit_data}")

        result = _poll_task(
            f"{base}/v1/tasks/{quote(str(task_id))}",
            key,
            done_statuses=("succeeded",),
            fail_statuses=("failed", "cancelled", "expired"),
            timeout_sec=timeout_seconds,
        )
        video_url = _extract_video_url(result)
        video_path = _download_mp4(video_url, model, str(task_id)) if (download_to_output and video_url) else ""
        return (video_path, video_url, str(task_id), json.dumps(result, ensure_ascii=False, indent=2))


class VideoTokenSeedanceEditExtendNode:
    """Seedance 2.5 Video Editing ('edit') and Video Extension ('extend') node."""

    CATEGORY = "VideoToken/AI Video"
    FUNCTION = "run"
    RETURN_TYPES = ("STRING", "STRING", "STRING", "STRING")
    RETURN_NAMES = ("video_path", "video_url", "task_id", "metadata_json")
    OUTPUT_NODE = True

    @classmethod
    def INPUT_TYPES(cls) -> Dict[str, Any]:
        return {
            "required": {
                "task_type": (["edit", "extend"], {"default": "edit"}),
                "reference_video_url": ("STRING", {"default": "", "multiline": False}),
                "prompt": (
                    "STRING",
                    {
                        "multiline": True,
                        "default": "Edit @视频1: change lighting to warm golden-hour sunset while keeping camera movement and subject identity unchanged.",
                    },
                ),
                "model": (["seedance-2-5", "seedance-2-5-flash", "doubao-seedance-2-5-260628"], {"default": "seedance-2-5"}),
                "resolution": (["480p", "720p", "1080p", "4k"], {"default": "720p"}),
                "ratio": (["adaptive", "16:9", "9:16", "1:1", "4:3", "3:4", "21:9"], {"default": "adaptive"}),
                "duration": ("INT", {"default": 5, "min": -1, "max": 30, "step": 1}),
                "generate_audio": ("BOOLEAN", {"default": True}),
                "download_to_output": ("BOOLEAN", {"default": True}),
                "timeout_seconds": ("INT", {"default": 360, "min": 30, "max": 900, "step": 15}),
            },
            "optional": {
                "api_key": ("STRING", {"default": "", "multiline": False}),
                "base_url": ("STRING", {"default": DEFAULT_BASE_URL, "multiline": False}),
            },
        }

    def run(
        self,
        task_type: str,
        reference_video_url: str,
        prompt: str,
        model: str,
        resolution: str,
        ratio: str,
        duration: int,
        generate_audio: bool,
        download_to_output: bool,
        timeout_seconds: int,
        api_key: str = "",
        base_url: str = DEFAULT_BASE_URL,
    ) -> Tuple[str, str, str, str]:
        key = _resolve_api_key(api_key)
        ref_url = _assert_public_url(reference_video_url, "reference_video_url")
        if not ref_url:
            raise ValueError("reference_video_url is required.")
        base = (base_url or DEFAULT_BASE_URL).rstrip("/")
        is_ark = model.startswith("doubao-seedance-")
        if not is_ark and duration == -1:
            raise ValueError("duration=-1 is supported on doubao-seedance-2-5-260628 (Ark v3); use 4-30 on seedance-2-5*.")

        text = prompt.strip()
        if "@视频1" not in text:
            prefix = "Edit @视频1: " if task_type == "edit" else "Extend @视频1: "
            text = prefix + text

        payload = {
            "model": model,
            "resolution": resolution,
            "ratio": ratio,
            "duration": int(duration),
            "generate_audio": bool(generate_audio),
            "omni_reference_task_type": task_type,
            "content": [
                {"type": "text", "text": text},
                {"type": "video_url", "role": "reference_video", "video_url": {"url": ref_url}},
            ],
        }
        headers = {
            "Authorization": f"Bearer {key}",
            "Content-Type": "application/json",
            "Idempotency-Key": str(uuid.uuid4()),
        }
        submit_url = f"{base}/api/v3/contents/generations/tasks" if is_ark else f"{base}/v1/videos/generations"
        submit_data = _http_json("POST", submit_url, headers=headers, payload=payload, timeout=30)
        task_id = submit_data.get("id") if is_ark else (submit_data.get("task_id") or submit_data.get("id"))
        poll_url = (
            f"{base}/api/v3/contents/generations/tasks/{quote(str(task_id))}"
            if is_ark
            else f"{base}/v1/tasks/{quote(str(task_id))}"
        )
        result = _poll_task(
            poll_url,
            key,
            done_statuses=("succeeded",),
            fail_statuses=("failed", "cancelled", "expired"),
            timeout_sec=timeout_seconds,
        )
        video_url = _extract_video_url(result)
        video_path = _download_mp4(video_url, f"seedance_{task_type}", str(task_id)) if (download_to_output and video_url) else ""
        return (video_path, video_url, str(task_id), json.dumps(result, ensure_ascii=False, indent=2))


class VideoTokenWan30Node:
    """Alibaba Wan 3.0 (55% OFF) & Wan 3.0 Prime (45% OFF) cloud video generation node."""

    CATEGORY = "VideoToken/AI Video"
    FUNCTION = "generate"
    RETURN_TYPES = ("STRING", "STRING", "STRING", "STRING")
    RETURN_NAMES = ("video_path", "video_url", "task_id", "metadata_json")
    OUTPUT_NODE = True

    @classmethod
    def INPUT_TYPES(cls) -> Dict[str, Any]:
        return {
            "required": {
                "prompt": (
                    "STRING",
                    {
                        "multiline": True,
                        "default": "Atmospheric rainy Tokyo ramen alley at night, warm steam rising into neon reflections on wet pavement, smooth handheld camera glide, 35mm film aesthetic. Audio: gentle rain and kitchen sizzle.",
                    },
                ),
                "model": (["wan3.0-video", "wan3.0-video-prime", "happywan"], {"default": "wan3.0-video"}),
                "resolution": (["480p", "720p", "1080p"], {"default": "720p"}),
                "ratio": (["9:16", "16:9", "1:1", "4:3", "3:4"], {"default": "9:16"}),
                "duration": ("INT", {"default": 5, "min": -1, "max": 45, "step": 1}),
                "generate_audio": ("BOOLEAN", {"default": True}),
                "download_to_output": ("BOOLEAN", {"default": True}),
                "timeout_seconds": ("INT", {"default": 360, "min": 30, "max": 900, "step": 15}),
            },
            "optional": {
                "api_key": ("STRING", {"default": "", "multiline": False}),
                "first_frame_url": ("STRING", {"default": "", "multiline": False}),
                "reference_video_url": ("STRING", {"default": "", "multiline": False}),
                "base_url": ("STRING", {"default": DEFAULT_BASE_URL, "multiline": False}),
            },
        }

    def generate(
        self,
        prompt: str,
        model: str,
        resolution: str,
        ratio: str,
        duration: int,
        generate_audio: bool,
        download_to_output: bool,
        timeout_seconds: int,
        api_key: str = "",
        first_frame_url: str = "",
        reference_video_url: str = "",
        base_url: str = DEFAULT_BASE_URL,
    ) -> Tuple[str, str, str, str]:
        key = _resolve_api_key(api_key)
        base = (base_url or DEFAULT_BASE_URL).rstrip("/")
        first_url = _assert_public_url(first_frame_url, "first_frame_url")
        ref_url = _assert_public_url(reference_video_url, "reference_video_url")

        media: List[Dict[str, str]] = []
        if first_url:
            media.append({"type": "first_frame", "url": first_url})
        if ref_url:
            media.append({"type": "reference_video", "url": ref_url})

        payload: Dict[str, Any] = {
            "model": model,
            "prompt": prompt.strip(),
            "resolution": resolution,
            "ratio": ratio,
            "duration": int(duration),
            "generate_audio": bool(generate_audio),
        }
        if media:
            payload["media"] = media

        headers = {
            "Authorization": f"Bearer {key}",
            "Content-Type": "application/json",
            "Idempotency-Key": str(uuid.uuid4()),
        }
        submit_data = _http_json("POST", f"{base}/v1/videos", headers=headers, payload=payload, timeout=30)
        task_id = submit_data.get("id") or submit_data.get("task_id")
        if not task_id:
            raise RuntimeError(f"Missing id in Wan 3.0 submit response: {submit_data}")

        result = _poll_task(
            f"{base}/v1/videos/{quote(str(task_id))}",
            key,
            done_statuses=("completed", "succeeded"),
            fail_statuses=("failed", "cancelled", "expired"),
            timeout_sec=timeout_seconds,
        )
        video_url = _extract_video_url(result)
        video_path = _download_mp4(video_url, model.replace(".", "_"), str(task_id)) if (download_to_output and video_url) else ""
        return (video_path, video_url, str(task_id), json.dumps(result, ensure_ascii=False, indent=2))


class VideoTokenLivePricingNode:
    """Fetch live VideoToken USD pricing directly inside ComfyUI (no API key required)."""

    CATEGORY = "VideoToken/Utility"
    FUNCTION = "fetch_pricing"
    RETURN_TYPES = ("STRING", "STRING")
    RETURN_NAMES = ("summary_text", "raw_json")

    @classmethod
    def INPUT_TYPES(cls) -> Dict[str, Any]:
        return {
            "required": {},
            "optional": {
                "model_filter": ("STRING", {"default": "", "multiline": False}),
                "base_url": ("STRING", {"default": DEFAULT_BASE_URL, "multiline": False}),
            },
        }

    def fetch_pricing(self, model_filter: str = "", base_url: str = DEFAULT_BASE_URL) -> Tuple[str, str]:
        base = (base_url or DEFAULT_BASE_URL).rstrip("/")
        data = _http_json("GET", f"{base}/api/pricing", timeout=20)
        items = data.get("data") if isinstance(data.get("data"), list) else []
        needle = (model_filter or "").strip().lower()
        if needle:
            items = [m for m in items if needle in json.dumps(m).lower()]
        lines = [f"VideoToken Live Catalog ({len(items)} models from {base}/api/pricing):"]
        for m in items:
            mid = m.get("model_name") or m.get("id") or m.get("public_id") or "unknown"
            name = m.get("display_name") or m.get("name") or mid
            group = m.get("group_name") or ""
            suffix = f" [{group}]" if group else ""
            lines.append(f"- {mid}: {name}{suffix}")
        return ("\n".join(lines), json.dumps({"data": items}, ensure_ascii=False, indent=2))


NODE_CLASS_MAPPINGS = {
    "VideoTokenSeedance25Node": VideoTokenSeedance25Node,
    "VideoTokenSeedanceEditExtendNode": VideoTokenSeedanceEditExtendNode,
    "VideoTokenWan30Node": VideoTokenWan30Node,
    "VideoTokenLivePricingNode": VideoTokenLivePricingNode,
}

NODE_DISPLAY_NAME_MAPPINGS = {
    "VideoTokenSeedance25Node": "VideoToken: Seedance 2.5 / Flash (50% OFF)",
    "VideoTokenSeedanceEditExtendNode": "VideoToken: Seedance 2.5 Video Edit / Extend",
    "VideoTokenWan30Node": "VideoToken: Alibaba Wan 3.0 / Prime (55% OFF)",
    "VideoTokenLivePricingNode": "VideoToken: Live USD Pricing (No Auth)",
}
