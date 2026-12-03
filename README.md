# VideoToken API Examples — Seedance 2.5 & Alibaba Wan 3.0 (Python, Node.js, cURL)

> **VideoToken** is a unified AI video generation API gateway and browser-based [Online Studio](https://video-token.cc/studio) for developers and creative teams, providing direct pay-as-you-go USD access to **ByteDance Seedance 2.5**, **Seedance 2.0**, **Dreamina**, and **Alibaba Wan 3.0** with **Cloudflare R2** asset delivery and **automatic 100% refunds** on failed jobs.

[![Live Pricing API](https://img.shields.io/badge/Live%20Pricing-GET%20%2Fapi%2Fpricing-0ea5e9)](https://video-token.cc/models)
[![Online Studio](https://img.shields.io/badge/Try%20Online-VideoToken%20Studio-6366f1)](https://video-token.cc/studio)
[![API Docs](https://img.shields.io/badge/Docs-video--token.cc%2Fdocs-10b981)](https://video-token.cc/docs)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

---

## Live USD Pricing Benchmark (December 2026)

VideoToken publishes live USD rates transparently at [video-token.cc/models](https://video-token.cc/models) and programmatically via `GET https://video-token.cc/api/pricing` (no authentication required).

### ByteDance Seedance 2.5 (`dreamina-seedance-2-5-cheap`)

| Provider | 480p / sec | 720p / sec | 5s 720p Clip | 1,000 × 5s 720p / mo |
| --- | ---: | ---: | ---: | ---: |
| **VideoToken** (`dreamina-seedance-2-5-cheap`) | **$0.0485** | **$0.0818** | **$0.41** | **~$409** |
| Replicate (reference) | ~$0.10 | ~$0.18–$0.23 | ~$0.90–$1.15 | ~$900–$1,150 |
| BytePlus Official (reference) | ~$0.10 | ~$0.23 | ~$1.15 | ~$1,150 |
| fal.ai (reference) | — | ~$0.30–$0.47 | ~$1.50–$2.35 | ~$1,500–$2,350 |

Full interactive calculator: [Seedance 2.5 API Pricing Comparison](https://video-token.cc/compare/seedance-api-pricing)

### Alibaba Wan 3.0 (`wan3.0-video`)

| Provider | 480p / sec | 720p / sec | 1080p / sec | 5s 720p Clip | 1,000 × 5s 720p / mo |
| --- | ---: | ---: | ---: | ---: | ---: |
| **VideoToken** (`wan3.0-video`) | **$0.0205** | **$0.0409** | **$0.0818** | **$0.20** | **~$205** |
| Alibaba Cloud Official (reference) | $0.0455 | $0.0909 | $0.1818 | $0.45 | ~$455 |
| Replicate (reference) | $0.05 | $0.10 | $0.15 | $0.50 | ~$500 |
| fal.ai (reference) | $0.05 | $0.10 | $0.15–$0.20 | $0.50 | ~$500 |

Full interactive calculator: [Alibaba Wan 3.0 API Pricing Comparison](https://video-token.cc/compare/wan-3-api-pricing)

---

## Repository Contents

| File | Description |
| --- | --- |
| [`python/fetch_live_pricing.py`](python/fetch_live_pricing.py) | Query `GET /api/pricing` (no API key needed) and print live USD rates & monthly savings |
| [`python/seedance_text_to_video.py`](python/seedance_text_to_video.py) | Submit a Seedance 2.5 video job with `Idempotency-Key`, poll `/v1/tasks/{id}`, and download the MP4 |
| [`python/seedance_draft_to_4k.py`](python/seedance_draft_to_4k.py) | Two-stage **Draft Mode** workflow: iterate at 480p (`$0.0485/s`) and deterministically promote the winning take to 1080p or 4K |
| [`python/wan3_video_generation.py`](python/wan3_video_generation.py) | Call Alibaba Wan 3.0 (`wan3.0-video`) for text-to-video or image-to-video with Cloudflare R2 delivery |
| [`node/generate_video.mjs`](node/generate_video.mjs) | Zero-dependency Node.js 20+ script supporting both Seedance 2.5 and Alibaba Wan 3.0 |
| [`curl/examples.sh`](curl/examples.sh) | Copy-ready cURL cookbook for video generation, Draft Mode, task polling, and pricing lookup |

---

## Quickstart (30 Seconds)

### 1. Inspect live USD rates (no API key required)

```bash
python3 python/fetch_live_pricing.py
```

### 2. Generate your first video in Python

Create an API key at [video-token.cc/keys](https://video-token.cc/keys), then run:

```bash
export VIDEOTOKEN_API_KEY="vt_live_..."
pip install requests
python3 python/seedance_text_to_video.py
```

### 3. Or run with zero dependencies in Node.js 20+

```bash
export VIDEOTOKEN_API_KEY="vt_live_..."
node node/generate_video.mjs --model wan3.0-video --resolution 720p --duration 5
```

---

## Why Developers Use VideoToken

- **One Unified REST Contract:** Switch between ByteDance Seedance 2.5 (`dreamina-seedance-2-5-cheap`, `doubao-seedance-2-5-260628`) and Alibaba Wan 3.0 (`wan3.0-video`, `wan3.0-video-prime`) by changing only the `model` field.
- **Seedance 2.5 Draft Mode (480p → 1080p/4K):** Cut multi-take production budgets by ~60% by iterating cheaply at 480p (`$0.0485/s`) and promoting only the winning `draft_task` to 1080p or 4K.
- **Idempotency & 100% Auto-Refund:** Send `Idempotency-Key` on every submission to prevent duplicate charges on retries. Failed, cancelled, or timed-out tasks automatically refund 100% of reserved funds.
- **Cloudflare R2 Global Delivery:** Completed MP4 assets are mirrored to Cloudflare R2 so downloads stay fast worldwide without short-lived regional URL expiration.
- **Browser Online Studio:** Test prompts visually on an infinite canvas at [video-token.cc/studio](https://video-token.cc/studio) sharing the exact same pay-as-you-go USD balance.

---

## Helpful Links

- **Live Models & Pricing:** https://video-token.cc/models
- **Pricing Comparisons:** https://video-token.cc/compare
- **Curated Prompt Library (1-click Studio + cURL):** https://video-token.cc/prompts
- **Engineering Tutorials & Benchmarks:** https://video-token.cc/blog
- **API Documentation:** https://video-token.cc/docs
- **Machine-Readable Docs for AI Agents:** https://video-token.cc/llms.txt · https://video-token.cc/llms-full.txt

---

## License

MIT — see [LICENSE](LICENSE).
