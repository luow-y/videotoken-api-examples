#!/usr/bin/env python3
"""Fetch live published USD rates from VideoToken (no API key required).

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
            item = f"{spec}: ${r:g}/{unit}"
            if item in seen:
                continue
            seen.add(item)
            rates.append(item)
        print(f"{m.get('model_name', ''):<38} {m.get('category', ''):<8} {' · '.join(rates[:4])}")

    s_rec_720 = find_rate(models, "seedance-2-5", "720p")
    sf_rec_720 = find_rate(models, "seedance-2-5-flash", "720p")
    s_val_720 = find_rate(models, "dreamina-seedance-2-5-cheap", "720p")
    sf_val_720 = find_rate(models, "dreamina-seedance-2-5-flash-cheap", "720p")
    w720 = find_rate(models, "wan3.0-video", "720p")
    wp720 = find_rate(models, "wan3.0-video-prime", "720p")
    total_sec = args.clips * args.duration

    print(f"\nEstimated cost for {args.clips:,} x {args.duration}s 720p clips ({total_sec:,} seconds):")
    if s_rec_720 is not None:
        pct = round((1 - s_rec_720 / 0.231) * 100)
        print(f"  Seedance 2.5 Official Rec (seedance-2-5, R2 CDN):               ${s_rec_720:.4f}/s (~{pct}% OFF) -> ${s_rec_720 * total_sec:,.2f}/mo")
    if sf_rec_720 is not None:
        pct = round((1 - sf_rec_720 / 0.151) * 100)
        print(f"  Seedance 2.5 Flash Rec (seedance-2-5-flash, R2 CDN):            ${sf_rec_720:.4f}/s (~{pct}% OFF) -> ${sf_rec_720 * total_sec:,.2f}/mo")
    if s_val_720 is not None:
        pct = round((1 - s_val_720 / 0.231) * 100)
        print(f"  Seedance 2.5 Value (dreamina-seedance-2-5-cheap, R2 CDN):       ${s_val_720:.4f}/s (~{pct}% OFF) -> ${s_val_720 * total_sec:,.2f}/mo")
    if sf_val_720 is not None:
        pct = round((1 - sf_val_720 / 0.151) * 100)
        print(f"  Seedance 2.5 Flash Value (dreamina-seedance-2-5-flash-cheap):   ${sf_val_720:.4f}/s (~{pct}% OFF) -> ${sf_val_720 * total_sec:,.2f}/mo")
    if s_rec_720 is not None or s_val_720 is not None:
        print(f"    vs BytePlus ModelArk Intl Official (~$0.231/s):               $0.2310/s           -> ${0.231 * total_sec:,.2f}/mo")
        print(f"    Official Ark Token lines (doubao-seedance-2-5-*):             28% OFF BytePlus Intl USD list")
    if w720 is not None:
        pct = round((1 - w720 / 0.10) * 100)
        print(f"  Alibaba Wan 3.0 (wan3.0-video, R2 CDN):                         ${w720:.4f}/s ({pct}% OFF)  -> ${w720 * total_sec:,.2f}/mo")
        print(f"    vs Alibaba Cloud International List ($0.1000/s):              $0.1000/s           -> ${0.10 * total_sec:,.2f}/mo")
    if wp720 is not None:
        pct = round((1 - wp720 / 0.14) * 100)
        print(f"  Alibaba Wan 3.0 Prime (wan3.0-video-prime, R2 CDN):             ${wp720:.4f}/s ({pct}% OFF)  -> ${wp720 * total_sec:,.2f}/mo")
        print(f"    vs Alibaba Cloud International Prime ($0.1400/s):             $0.1400/s           -> ${0.14 * total_sec:,.2f}/mo")


if __name__ == "__main__":
    main()
