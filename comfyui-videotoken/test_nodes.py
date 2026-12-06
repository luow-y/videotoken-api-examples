#!/usr/bin/env python3
"""Unit & live pricing smoke tests for ComfyUI-VideoToken nodes (no GPU required)."""

import importlib.util
import json
from pathlib import Path

NODES_PATH = Path(__file__).parent / "nodes.py"
spec = importlib.util.spec_from_file_location("vt_comfy_nodes", NODES_PATH)
mod = importlib.util.module_from_spec(spec)
assert spec.loader is not None
spec.loader.exec_module(mod)


def main() -> None:
    # 1. Verify ComfyUI registry mappings
    assert len(mod.NODE_CLASS_MAPPINGS) == 4
    assert set(mod.NODE_CLASS_MAPPINGS.keys()) == set(mod.NODE_DISPLAY_NAME_MAPPINGS.keys())
    for cls in mod.NODE_CLASS_MAPPINGS.values():
        types = cls.INPUT_TYPES()
        assert "required" in types

    # 2. Verify payload builder & Base64 guardrail
    p = mod.build_seedance_payload(
        prompt="Test prompt",
        model="seedance-2-5",
        resolution="720p",
        ratio="16:9",
        duration=5,
        generate_audio=True,
        draft_mode=True,
    )
    assert p["resolution"] == "480p" and p["draft"] is True

    promo = mod.build_seedance_payload(
        prompt="",
        model="seedance-2-5",
        resolution="4k",
        ratio="16:9",
        duration=5,
        generate_audio=True,
        draft_task_id="cgt-test-123",
    )
    assert promo["content"] == [{"type": "draft_task", "draft_task": {"id": "cgt-test-123"}}]

    try:
        mod.build_seedance_payload(
            prompt="Bad base64",
            model="seedance-2-5",
            resolution="720p",
            ratio="16:9",
            duration=5,
            generate_audio=True,
            first_frame_url="data:image/png;base64,iVBORw0KGgo=",
        )
        raise AssertionError("Expected ValueError on Base64 URL")
    except ValueError as exc:
        assert "base64_media_unsupported" in str(exc)

    # 3. Live zero-auth pricing node check against https://video-token.cc/api/pricing
    summary, raw_json = mod.VideoTokenLivePricingNode().fetch_pricing(model_filter="wan3.0-video")
    parsed = json.loads(raw_json)
    assert len(parsed["data"]) >= 2, f"Expected >=2 Wan 3.0 models, got {len(parsed['data'])}"
    assert "wan3.0-video" in summary

    print("COMFYUI_NODES_TESTS_PASSED (4 nodes verified + live https://video-token.cc/api/pricing)")


if __name__ == "__main__":
    main()
