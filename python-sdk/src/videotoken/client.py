"""Zero-dependency HTTP client for VideoToken (https://video-token.cc)."""

from __future__ import annotations

import json
import os
import time
import urllib.error
import urllib.request
import uuid
from typing import Any, Dict, List, Optional

DEFAULT_BASE_URL = "https://video-token.cc"
DEFAULT_USER_AGENT = "videotoken-python/0.1.0 (+https://video-token.cc)"


class VideoTokenError(RuntimeError):
    """Raised when the VideoToken API returns an error or a task fails."""

    def __init__(self, message: str, status_code: Optional[int] = None, payload: Any = None) -> None:
        super().__init__(message)
        self.status_code = status_code
        self.payload = payload


def _validate_media_url(url: str, label: str) -> str:
    clean = (url or "").strip()
    if not clean:
        raise ValueError(f"{label} must be a non-empty HTTPS URL")
    if clean.lower().startswith("data:"):
        raise ValueError(
            f"{label} cannot use a base64 data URI (base64_media_unsupported); "
            "upload to HTTPS storage first."
        )
    if not (clean.startswith("https://") or clean.startswith("http://")):
        raise ValueError(f"{label} must start with https:// or http://")
    return clean


class VideoTokenClient:
    """Minimal, zero-dependency Python client for VideoToken AI Video APIs."""

    def __init__(
        self,
        api_key: Optional[str] = None,
        base_url: str = DEFAULT_BASE_URL,
        timeout: float = 60.0,
    ) -> None:
        self.api_key = (api_key if api_key is not None else os.environ.get("VIDEOTOKEN_API_KEY", "")).strip()
        self.base_url = base_url.rstrip("/")
        self.timeout = float(timeout)

    def _request(
        self,
        method: str,
        path: str,
        body: Optional[Dict[str, Any]] = None,
        auth: bool = True,
        idempotency_key: Optional[str] = None,
    ) -> Dict[str, Any]:
        headers: Dict[str, str] = {
            "Accept": "application/json",
            "User-Agent": DEFAULT_USER_AGENT,
        }
        if auth:
            if not self.api_key:
                raise VideoTokenError(
                    "Missing API key. Pass api_key=... or set VIDEOTOKEN_API_KEY "
                    "(create one at https://video-token.cc/keys)."
                )
            headers["Authorization"] = f"Bearer {self.api_key}"

        data: Optional[bytes] = None
        if body is not None:
            headers["Content-Type"] = "application/json"
            data = json.dumps(body).encode("utf-8")
        if idempotency_key:
            headers["Idempotency-Key"] = idempotency_key

        req = urllib.request.Request(
            url=f"{self.base_url}{path}",
            data=data,
            headers=headers,
            method=method.upper(),
        )
        try:
            with urllib.request.urlopen(req, timeout=self.timeout) as resp:
                raw = resp.read().decode("utf-8", errors="replace")
                return json.loads(raw) if raw.strip() else {}
        except urllib.error.HTTPError as exc:
            raw = exc.read().decode("utf-8", errors="replace")
            parsed: Any = raw
            try:
                parsed = json.loads(raw)
            except Exception:
                pass
            raise VideoTokenError(
                f"VideoToken API HTTP {exc.code} on {method} {path}: {raw[:300]}",
                status_code=exc.code,
                payload=parsed,
            ) from exc
        except urllib.error.URLError as exc:
            raise VideoTokenError(f"Network error calling {self.base_url}{path}: {exc}") from exc

    def get_live_pricing(self) -> List[Dict[str, Any]]:
        """Fetch live public USD pricing for all published models (no auth required)."""
        payload = self._request("GET", "/api/pricing", auth=False)
        items = payload.get("data")
        if not isinstance(items, list):
            raise VideoTokenError("Unexpected /api/pricing response shape (missing 'data' list)", payload=payload)
        return items

    def estimate_cost(
        self,
        model: str,
        resolution: str = "720p",
        duration: float = 5.0,
        with_video: bool = False,
    ) -> Dict[str, Any]:
        """Estimate live USD clip cost from GET /api/pricing (per-second models)."""
        models = self.get_live_pricing()
        target = next((m for m in models if m.get("model_name") == model), None)
        if not target:
            raise VideoTokenError(f"Model {model!r} not found in live /api/pricing catalog")
        spec = resolution.lower().strip()
        wanted_mode = "with_video" if with_video else "no_video"
        prices = target.get("prices") or []
        row = (
            next(
                (
                    p
                    for p in prices
                    if str(p.get("currency", "")).upper() == "USD"
                    and str(p.get("spec_key", "")).lower() == spec
                    and p.get("meter") == "seconds"
                    and str(p.get("input_mode", "all")).lower() == wanted_mode
                ),
                None,
            )
            or next(
                (
                    p
                    for p in prices
                    if str(p.get("currency", "")).upper() == "USD"
                    and str(p.get("spec_key", "")).lower() == spec
                    and p.get("meter") == "seconds"
                ),
                None,
            )
        )
        if not row:
            raise VideoTokenError(f"No per-second USD price found for model={model!r}, resolution={spec!r}")
        unit = float(row.get("unit_size") or 1)
        rate_per_sec = float(row["rate"]) / unit
        estimated = round(rate_per_sec * float(duration), 4)
        return {
            "model": model,
            "display_name": target.get("display_name", model),
            "resolution": spec,
            "duration": float(duration),
            "input_mode": row.get("input_mode", "all"),
            "rate_per_sec": rate_per_sec,
            "estimated_usd": estimated,
        }

    def generate_seedance(
        self,
        prompt: str,
        model: str = "seedance-2-5",
        resolution: str = "720p",
        ratio: str = "16:9",
        duration: int = 5,
        generate_audio: bool = True,
        draft: bool = False,
        image_urls: Optional[List[str]] = None,
        reference_video_urls: Optional[List[str]] = None,
        idempotency_key: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Submit a Seedance 2.5 / Flash / 2.0 generation via POST /v1/videos/generations."""
        content: List[Dict[str, Any]] = [{"type": "text", "text": prompt}]
        for img in image_urls or []:
            content.append(
                {
                    "type": "image_url",
                    "role": "reference_image",
                    "image_url": {"url": _validate_media_url(img, "image_url")},
                }
            )
        for vid in reference_video_urls or []:
            content.append(
                {
                    "type": "video_url",
                    "role": "reference_video",
                    "video_url": {"url": _validate_media_url(vid, "reference_video_url")},
                }
            )
        body: Dict[str, Any] = {
            "model": model,
            "resolution": resolution,
            "ratio": ratio,
            "duration": int(duration),
            "generate_audio": bool(generate_audio),
            "content": content,
        }
        if draft:
            body["draft"] = True
        return self._request(
            "POST",
            "/v1/videos/generations",
            body=body,
            auth=True,
            idempotency_key=idempotency_key or str(uuid.uuid4()),
        )

    def edit_or_extend_seedance(
        self,
        prompt: str,
        reference_video_url: str,
        task_type: str = "edit",
        model: str = "seedance-2-5",
        resolution: str = "720p",
        ratio: str = "9:16",
        duration: int = 5,
        generate_audio: bool = True,
        idempotency_key: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Edit ('edit') or extend ('extend') an existing video using Seedance 2.5."""
        if task_type not in ("edit", "extend"):
            raise ValueError("task_type must be 'edit' or 'extend'")
        clean_url = _validate_media_url(reference_video_url, "reference_video_url")
        body: Dict[str, Any] = {
            "model": model,
            "resolution": resolution,
            "ratio": ratio,
            "duration": int(duration),
            "generate_audio": bool(generate_audio),
            "omni_reference_task_type": task_type,
            "content": [
                {"type": "text", "text": prompt},
                {
                    "type": "video_url",
                    "role": "reference_video",
                    "video_url": {"url": clean_url},
                },
            ],
        }
        return self._request(
            "POST",
            "/v1/videos/generations",
            body=body,
            auth=True,
            idempotency_key=idempotency_key or str(uuid.uuid4()),
        )

    def generate_wan3(
        self,
        prompt: str,
        model: str = "wan3.0-video",
        resolution: str = "720p",
        ratio: str = "9:16",
        duration: int = 5,
        generate_audio: bool = True,
        reference_video_url: Optional[str] = None,
        idempotency_key: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Submit an Alibaba Wan 3.0 / Prime video generation via POST /v1/videos."""
        body: Dict[str, Any] = {
            "model": model,
            "prompt": prompt,
            "resolution": resolution,
            "ratio": ratio,
            "duration": int(duration),
            "generate_audio": bool(generate_audio),
        }
        if reference_video_url:
            body["reference_video"] = _validate_media_url(reference_video_url, "reference_video_url")
        return self._request(
            "POST",
            "/v1/videos",
            body=body,
            auth=True,
            idempotency_key=idempotency_key or str(uuid.uuid4()),
        )

    def get_task(self, task_id: str, protocol: str = "generations") -> Dict[str, Any]:
        """Poll task status via GET /v1/tasks/{task_id} ('generations') or GET /v1/videos/{id} ('videos')."""
        if protocol == "generations":
            return self._request("GET", f"/v1/tasks/{task_id}", auth=True)
        if protocol == "videos":
            return self._request("GET", f"/v1/videos/{task_id}", auth=True)
        raise ValueError("protocol must be 'generations' or 'videos'")

    def wait_for_task(
        self,
        task_id: str,
        protocol: str = "generations",
        poll_interval: float = 5.0,
        timeout: float = 600.0,
    ) -> Dict[str, Any]:
        """Poll until terminal success or failure."""
        deadline = time.monotonic() + float(timeout)
        while True:
            result = self.get_task(task_id, protocol=protocol)
            status = str(result.get("status", "")).lower()
            if status in ("succeeded", "completed"):
                return result
            if status in ("failed", "cancelled", "canceled", "error"):
                raise VideoTokenError(
                    f"VideoToken task {task_id} ended with status={status}",
                    payload=result,
                )
            if time.monotonic() >= deadline:
                raise VideoTokenError(f"Timed out waiting for VideoToken task {task_id} (last status={status})")
            time.sleep(float(poll_interval))
