#!/usr/bin/env python3
"""Fetch live published USD rates from VideoToken (no API key required).

Dynamically reflects whichever models are currently published on https://video-token.cc/api/pricing.

Usage:
    python3 python/fetch_live_pricing.py
    python3 python/fetch_live_pricing.py --clips 1000 --duration 5
"""

import argparse
import json
import urllib.request
from typing import Optional

PRICING_URL = "https://video-token.cc/api/pricing"


def fetch_pricing() -> dict:
    req = urllib.request.Request(
        PRICING_URL,
        headers={"User-Agent": "Mozilla/5.0 VideoToken-Examples/1.0", "Accept": "application/json"},
    )
    with urllib.request.urlopen(req, timeout=20) as resp:
        return json.loads(resp.read().decode("utf-8"))


def find_rate(models: list, model_id: str, spec: str) -> Optional[float]:
    for m in models:
        if m.get("model_name") != model_id:
            continue
        for p in m.get("prices", []):
            if (
                str(p.get("currency", "")).upper() == "USD"
                and p.get("spec_key") == spec
                and p.get("meter") == "seconds"
                and p.get("input_mode") != "with_video"
            ):
                rate = float(p["rate"])
                unit = float(p.get("unit_size") or 1)
                return rate / unit
    return None


def main() -> None:
    parser = argparse.ArgumentParser(description="Inspect live VideoToken USD pricing.")
    parser.add_argument("--clips", type=int, default=1000, help="Monthly clip volume for cost estimate")
    parser.add_argument("--duration", type=int, default=5, help="Seconds per clip")
    args = parser.parse_args()

    payload = fetch_pricing()
    models = payload.get("data", [])
    print(f"Fetched {len(models)} published models from {PRICING_URL}\n")
    print(f"{'Model ID':<38} {'Category':<8} {'Live USD Rates'}")
    print("-" * 108)
    for m in models:
        rates = []
        seen = set()
        for p in m.get("prices", []):
            if str(p.get("currency", "")).upper() != "USD":
                continue
            r = round(float(p["rate"]), 4)
            unit = p.get("meter", "")
            spec = p.get("spec_key", "default")
            if p.get("input_mode") == "with_video":
                spec = f"{spec}(ref)"
            item = f"{spec}: ${r:g}/{unit}"
            if item in seen:
                continue
            seen.add(item)
            rates.append(item)
        print(f"{m.get('model_name', ''):<38} {m.get('category', ''):<8} {' · '.join(rates[:4])}")

    total_sec = args.clips * args.duration
    print(f"\nEstimated cost for {args.clips:,} x {args.duration}s 720p clips ({total_sec:,} seconds):")

    # Dynamically summarize every published per-second 720p model against official USD reference rates
    benchmarks = [
        ("seedance-2-5", "Seedance 2.5 Official Rec (R2 CDN)", 0.2311, "BytePlus Intl"),
        ("seedance-2-5-flash", "Seedance 2.5 Flash Rec (R2 CDN)", 0.1512, "BytePlus Flash Intl"),
        ("seedance-2-0", "Seedance 2.0 Official Rec (R2 CDN)", 0.1512, "BytePlus Intl"),
        ("wan3.0-video", "Alibaba Wan 3.0 (R2 CDN)", 0.100, "Alibaba Cloud Intl"),
        ("wan3.0-video-prime", "Alibaba Wan 3.0 Prime (R2 CDN)", 0.140, "Alibaba Cloud Prime"),
    ]
    shown_seedance = False
    for model_id, label, ref_rate, ref_name in benchmarks:
        rate = find_rate(models, model_id, "720p")
        if rate is None:
            continue
        pct = round((1 - rate / ref_rate) * 100)
        print(f"  {label:<40} ({model_id:<18}) ${rate:.4f}/s ({pct}% OFF {ref_name}) -> ${rate * total_sec:,.2f}/mo")
        if model_id.startswith("seedance-2-5"):
            shown_seedance = True

    if shown_seedance:
        print(f"    vs BytePlus ModelArk Intl Official ($0.2311/s):                     $0.2311/s -> ${0.2311 * total_sec:,.2f}/mo")
        print(f"    Official Ark Token lines (doubao-seedance-2-5-*):                   28% OFF BytePlus Intl USD list")


if __name__ == "__main__":
    main()
