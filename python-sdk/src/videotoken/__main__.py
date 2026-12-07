"""Minimal CLI for inspecting live VideoToken USD pricing and estimating clip costs."""

from __future__ import annotations

import json
import sys

from .client import VideoTokenClient


def main(argv: list[str] | None = None) -> int:
    args = list(sys.argv[1:] if argv is None else argv)
    client = VideoTokenClient()
    if not args or args[0] == "pricing":
        items = client.get_live_pricing()
        print(f"VideoToken Live Pricing ({len(items)} models — https://video-token.cc/api/pricing):")
        for item in items:
            name = item.get("model_name", "")
            disp = item.get("display_name", name)
            prices = item.get("prices") or []
            usd = [p for p in prices if str(p.get("currency", "")).upper() == "USD"]
            summary = ", ".join(
                f"{p.get('spec_key')}: ${p.get('rate')}/{p.get('meter')}" for p in usd[:4]
            )
            print(f"  - {name} ({disp}): {summary}")
        return 0
    if args[0] == "estimate" and len(args) >= 2:
        model = args[1]
        res = args[2] if len(args) >= 3 else "720p"
        dur = float(args[3]) if len(args) >= 4 else 5.0
        est = client.estimate_cost(model, resolution=res, duration=dur)
        print(json.dumps(est, indent=2))
        return 0
    print("Usage:\n  videotoken pricing\n  videotoken estimate <model> [resolution] [duration_sec]")
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
