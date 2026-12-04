# VideoToken API Examples — Discounted Seedance 2.5, 2.5 Flash & Alibaba Wan 3.0 API (Python, Node.js, cURL)

> **VideoToken** ([video-token.cc](https://video-token.cc)) is a discounted, self-serve AI video generation API gateway and browser-based [Online Studio](https://video-token.cc/studio) — a drop-in **BytePlus ModelArk & Alibaba Cloud DashScope alternative** with instant API keys (no enterprise approval gate), covering **20 published video models** at verified public discounts off international official USD list prices:
>
> - **Alibaba Wan 3.0 (`wan3.0-video`)**: **59% OFF** Alibaba Cloud International (`$0.0205 / $0.041 / $0.082/s` vs `$0.05 / $0.10 / $0.20/s`, Cloudflare R2 CDN)
> - **Alibaba Wan 3.0 Prime (`wan3.0-video-prime`)**: **41% OFF** Alibaba Cloud International (`$0.0401 / $0.0826 / $0.1652/s` vs `$0.068 / $0.14 / $0.28/s`, Cloudflare R2 CDN)
> - **ByteDance Seedance 2.5 / 2.5 Flash / 2.0 Official Token (`doubao-seedance-*`)**: **28% OFF** BytePlus ModelArk International list (`$7.704 / $4.608` per 1M tokens for 2.5; `$5.04 / $3.096` for 2.5 Flash) · **27% OFF** Dreamina Official (`dreamina-seedance-*`)
> - **ByteDance Seedance 2.5 Per-Second (`seedance-2-5`, `seedance-2-5-flash`, `dreamina-seedance-2-5*-cheap`)**: **~52%–68% OFF** BytePlus official (up to **79% OFF** fal.ai), **Cloudflare R2 CDN** delivery across every per-second tier, **100% automatic refunds** on failed jobs
> - **Custom Volume / Enterprise Discounts**: High-volume teams can unlock deeper custom per-account discounts stacked on official international USD list rates via `support@video-token.cc` ([Enterprise](https://video-token.cc/enterprise))

[![Live Pricing API](https://img.shields.io/badge/Live%20Pricing-GET%20%2Fapi%2Fpricing-0ea5e9)](https://video-token.cc/models)
[![Online Studio](https://img.shields.io/badge/Try%20Online-VideoToken%20Studio-6366f1)](https://video-token.cc/studio)
[![API Docs](https://img.shields.io/badge/Docs-video--token.cc%2Fdocs-10b981)](https://video-token.cc/docs)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

---

## Live Discounted USD Pricing Benchmark (December 2026)

VideoToken anchors official lines directly to **Alibaba Cloud International (Singapore)** and **BytePlus ModelArk International** USD list prices and applies instant public discounts with zero subscription or enterprise gate. Query live rates anytime at [video-token.cc/models](https://video-token.cc/models) or via `GET https://video-token.cc/api/pricing` (no authentication required).

### ByteDance Seedance 2.5 & Seedance 2.5 Flash (Discounted BytePlus ModelArk Alternative)

#### Per-Second Tiers (Cloudflare R2 CDN)

| Provider / Tier | Discount vs Official | 480p / sec | 720p / sec | 1080p / sec | 4K / sec | 5s 720p Clip | 1,000 × 5s 720p / mo | Delivery & Capabilities |
| --- | :---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| **VideoToken Flash Value** (`dreamina-seedance-2-5-flash-cheap`) | **~68% OFF** | **$0.0303** | **$0.0485** | — | — | **$0.24** | **~$242** | **Cloudflare R2 CDN**, lowest Seedance 2.5 Flash rate ($0.15 / 5s at 480p) |
| **VideoToken Flash Rec** (`seedance-2-5-flash`) | **~52% OFF** | **$0.0614** | **$0.0727** | — | — | **$0.36** | **~$364** | **Cloudflare R2 CDN**, fast low-latency Seedance 2.5 Flash, zero ref-video surcharge |
| **VideoToken Value** (`dreamina-seedance-2-5-cheap`) | **~65% OFF** | **$0.0485** | **$0.0818** | — | — | **$0.41** | **~$409** | **Cloudflare R2 CDN**, 480p/720p standard batches, up to 79% off fal.ai |
| **VideoToken Official Rec** (`seedance-2-5`) | **~56% OFF** | **$0.0677** | **$0.1023** | **$0.2273** | **$0.5455** | **$0.51** | **~$512** | **Cloudflare R2 CDN**, Draft Mode (480p → 1080p/4K), 4–30s, zero ref-video surcharge (~60% off 1080p) |
| BytePlus Official (reference) | List | ~$0.10 | ~$0.231 | ~$0.57 | ~$0.91 | ~$1.15 | ~$1,155 | Enterprise onboarding |
| Replicate (reference) | — | ~$0.10 | ~$0.18–$0.23 | — | — | ~$0.90–$1.15 | ~$900–$1,150 | General marketplace |
| fal.ai (reference) | — | — | ~$0.30–$0.47 | — | — | ~$1.50–$2.35 | ~$1,500–$2,350 | General marketplace |

#### Official Ark Token Tiers (28% / 27% OFF BytePlus International List)

| Official Token Model ID | Discount | 480p/720p (No Ref Video) | 480p/720p (With Ref Video) | 1080p (No / With Video) | 4K (No / With Video) |
| --- | :---: | --- | --- | --- | --- |
| **`doubao-seedance-2-5-260628`** | **28% OFF** | **$7.704** (list $10.70) / 1M | **$4.608** (list $6.40) / 1M | **$8.424** ($11.70) / **$5.04** ($7.00) | **$3.384** ($4.70) / **$2.088** ($2.90) |
| **`doubao-seedance-2-5-flash-261115`** | **28% OFF** | **$5.04** (list $7.00) / 1M | **$3.096** (list $4.30) / 1M | — | — |
| **`dreamina-seedance-2-5`** | **27% OFF** | **$7.811** (list $10.70) / 1M | **$4.672** (list $6.40) / 1M | **$8.541** ($11.70) / **$5.11** ($7.00) | **$3.431** ($4.70) / **$2.117** ($2.90) |
| **`doubao-seedance-2-0-260128`** | **28% OFF** | **$5.04** (list $7.00) / 1M | **$3.096** (list $4.30) / 1M | **$5.544** ($7.70) / **$3.384** ($4.70) | **$2.88** ($4.00) / **$1.728** ($2.40) |

Full interactive calculator & discount breakdown: [Discounted Seedance 2.5 & 2.5 Flash API Pricing](https://video-token.cc/compare/seedance-api-pricing) · [BytePlus ModelArk Migration Guide](BYTEPLUS-ALTERNATIVE.md)

### Alibaba Wan 3.0 (`wan3.0-video` · 59% OFF & `wan3.0-video-prime` · 41% OFF)

| Provider / Model | Discount vs Official | 480p / sec | 720p / sec | 1080p / sec | 5s 720p Clip | 1,000 × 5s 720p / mo | Delivery & Capabilities |
| --- | :---: | ---: | ---: | ---: | ---: | ---: | --- |
| **VideoToken Wan 3.0** (`wan3.0-video`) | **59% OFF** | **$0.0205** | **$0.041** | **$0.082** | **$0.21** ($0.205) | **~$205** | **Cloudflare R2 CDN**, 2–30s or `-1` auto, combined `usage.duration` on ref video |
| **VideoToken Wan 3.0 Prime** (`wan3.0-video-prime`) | **41% OFF** | **$0.0401** | **$0.0826** | **$0.1652** | **$0.41** | **~$413** | **Cloudflare R2 CDN**, higher-priority Prime Wan 3.0 channel |
| Alibaba Cloud International — Standard (list) | List | $0.05 | $0.10 | $0.20 | $0.50 | $500 | Direct international cloud account |
| Alibaba Cloud International — Prime (list) | List | $0.068 | $0.14 | $0.28 | $0.70 | $700 | Direct international cloud account |
| Replicate / fal.ai (reference) | — | $0.05 | $0.10 | $0.15–$0.20 | $0.50 | $500 | General marketplace |

Full interactive calculator: [Discounted Alibaba Wan 3.0 API Pricing (59% OFF)](https://video-token.cc/compare/wan-3-api-pricing)

---

## Verified API Protocols & Status Enums

Every script in this repository matches the exact live protocol contracts documented at [video-token.cc/docs/tasks](https://video-token.cc/docs/tasks):

| Protocol | Submit Endpoint | Poll Endpoint | Returned ID Field | Status Lifecycle | Output Video Field |
| --- | --- | --- | --- | --- | --- |
| **Native Recommended** (`seedance-2-5`, `seedance-2-5-flash`, `seedance-2-0*`) | `POST /v1/videos/generations` (HTTP 202) | `GET /v1/tasks/{task_id}` | `task_id` | `pending` → `running` → `succeeded` / `failed` | `video_url` (R2 CDN) |
| **Standard** (`dreamina-seedance-*-cheap`, `wan3.0-*`, all models) | `POST /v1/videos` (HTTP 200) | `GET /v1/videos/{id}` | `id` | `queued` → `in_progress` → `completed` / `failed` | `video_url` (R2 CDN on Seedance Value & Wan 3.0) |
| **Volcengine Ark v3** (`seedance-2-5`, `doubao-seedance-2-5-260628`, `dreamina-seedance-2-5`) | `POST /api/v3/contents/generations/tasks` | `GET /api/v3/contents/generations/tasks/{id}` | `id` | `queued` → `running` → `succeeded` / `failed` / `cancelled` | `content.video_url` |
| **NewAPI JSON** (`seedance-2-5`, `doubao-seedance-2-5-260628`, `dreamina-seedance-2-5`) | `POST /v1/video/generations` | `GET /v1/video/generations/{task_id}` | `task_id` | `queued` → `in_progress` → `completed` / `failed` | `url` |
| **Wan DashScope Native** (`wan3.0-video`, `wan3.0-video-prime`) | `POST /api/v1/services/aigc/video-generation/video-synthesis` (`X-DashScope-Async: enable`) | `GET /api/v1/tasks/{task_id}` | `output.task_id` | `PENDING` → `RUNNING` → `SUCCEEDED` / `FAILED` | `output.video_url` (R2 CDN) |

---

## Repository Contents

| File | Description |
| --- | --- |
| [`BYTEPLUS-ALTERNATIVE.md`](BYTEPLUS-ALTERNATIVE.md) | 5-minute migration guide from BytePlus ModelArk to VideoToken for discounted Seedance 2.5 & 2.5 Flash (28% OFF official Ark v3 token rates + ~52%–68% OFF per-second R2 CDN tiers) |
| [`python/fetch_live_pricing.py`](python/fetch_live_pricing.py) | Query `GET /api/pricing` (no API key needed) and print live discounted USD rates, official international list comparisons, and monthly savings |
| [`python/seedance_text_to_video.py`](python/seedance_text_to_video.py) | Submit `seedance-2-5` / `seedance-2-5-flash` via `POST /v1/videos/generations` → `GET /v1/tasks/{task_id}` (or `dreamina-seedance-2-5*-cheap` via `POST /v1/videos` → `GET /v1/videos/{id}`) with `Idempotency-Key` |
| [`python/seedance_draft_to_4k.py`](python/seedance_draft_to_4k.py) | Two-stage **Draft Mode** on `seedance-2-5` (`POST /v1/videos/generations`): iterate at 480p (`$0.0677/s`) and deterministically promote the winning `draft_task` to 1080p (`$0.2273/s`) or 4K (`$0.5455/s`) |
| [`python/wan3_video_generation.py`](python/wan3_video_generation.py) | Call discounted Alibaba Wan 3.0 (`wan3.0-video` 59% OFF, `wan3.0-video-prime` 41% OFF) via Standard `POST /v1/videos` or `--native` DashScope `POST /api/v1/services/aigc/video-generation/video-synthesis` |
| [`node/generate_video.mjs`](node/generate_video.mjs) | Zero-dependency Node.js 20+ script with protocol-aware routing for `seedance-2-5`, `seedance-2-5-flash`, `dreamina-seedance-2-5-cheap`, and `wan3.0-video` |
| [`curl/examples.sh`](curl/examples.sh) | Copy-ready cURL cookbook for live discounted pricing, `seedance-2-5`, Draft Mode 480p → 4K, Value `dreamina-seedance-2-5-cheap`, and Wan 3.0 (Standard + DashScope native) |

---

## Quickstart (30 Seconds)

### 1. Inspect live discounted USD rates (no API key required)

```bash
python3 python/fetch_live_pricing.py
```

### 2. Generate your first video in Python

Create an API key at [video-token.cc/keys](https://video-token.cc/keys), then run:

```bash
export VIDEOTOKEN_API_KEY="vt_live_..."
pip install requests

# Discounted Official Recommended Seedance 2.5 (~56% off BytePlus, R2 CDN, 480p-4K, Draft Mode)
python3 python/seedance_text_to_video.py --model seedance-2-5 --resolution 720p --duration 5

# Discounted Seedance 2.5 Flash Rec (~52% off BytePlus Flash, R2 CDN, $0.0727/s 720p)
python3 python/seedance_text_to_video.py --model seedance-2-5-flash --resolution 720p --duration 5

# Value Seedance 2.5 Flash (~68% off BytePlus Flash, R2 CDN, $0.0303/s 480p, $0.0485/s 720p)
python3 python/seedance_text_to_video.py --model dreamina-seedance-2-5-flash-cheap --resolution 720p --duration 5

# Value Seedance 2.5 Standard (~65% off BytePlus, R2 CDN, $0.0485/s 480p, $0.0818/s 720p)
python3 python/seedance_text_to_video.py --model dreamina-seedance-2-5-cheap --resolution 720p --duration 5

# Discounted Alibaba Wan 3.0 (59% OFF Alibaba Cloud Intl, R2 CDN, $0.041/s 720p)
python3 python/wan3_video_generation.py --model wan3.0-video --resolution 720p --duration 5
```

### 3. Or run with zero dependencies in Node.js 20+

```bash
export VIDEOTOKEN_API_KEY="vt_live_..."
node node/generate_video.mjs --model seedance-2-5 --resolution 720p --duration 5
node node/generate_video.mjs --model wan3.0-video --resolution 720p --duration 5
```

---

## Why Developers Use VideoToken

- **Verified Public Discounts Off International Official List Prices:** **59% OFF** Alibaba Wan 3.0 (`wan3.0-video`), **41% OFF** Wan 3.0 Prime (`wan3.0-video-prime`), **28% OFF** BytePlus ModelArk official token lines (`doubao-seedance-2-5-260628`, `doubao-seedance-2-5-flash-261115`), **27% OFF** Dreamina Official, and **~52%–68% OFF** per-second Seedance lines — plus custom enterprise/volume per-account discounts (`support@video-token.cc`).
- **Cloudflare R2 CDN Across Per-Second Seedance & Wan 3.0:** Both Official Recommended (`seedance-2-5`, `seedance-2-5-flash`), Value (`dreamina-seedance-2-5-cheap`, `dreamina-seedance-2-5-flash-cheap`, `dreamina-seedance-2-0-cheap`), and Alibaba Wan 3.0 (`wan3.0-video`, `wan3.0-video-prime`) mirror final MP4s to global Cloudflare R2 edge storage.
- **Seedance 2.5 Draft Mode (480p → 1080p/4K):** On `seedance-2-5`, iterate 5 takes at 480p (`$0.0677/s` ≈ `$0.34` per 5s draft) and promote only the winning `draft_task` to 1080p or 4K instead of burning full 4K compute on rejected takes.
- **Idempotency & 100% Auto-Refund:** Send `Idempotency-Key` (UUID v4) on every submission to prevent duplicate charges on retries. Failed, cancelled, or timed-out tasks automatically refund 100% of reserved funds.
- **Protocol Compatibility:** Use native `/v1/videos/generations`, standard `/v1/videos`, Volcengine Ark v3 `/api/v3/contents/generations/tasks`, NewAPI `/v1/video/generations`, or Alibaba DashScope `/api/v1/services/aigc/video-generation/video-synthesis` with one USD balance.
- **Browser Online Studio:** Test prompts visually on an infinite canvas at [video-token.cc/studio](https://video-token.cc/studio) sharing the exact same discounted pay-as-you-go USD balance.

---

## Helpful Links

- **Live Discounted Models & Pricing:** https://video-token.cc/models
- **Seedance 2.5 Discount Comparison:** https://video-token.cc/compare/seedance-api-pricing
- **Alibaba Wan 3.0 Discount Comparison (59% OFF):** https://video-token.cc/compare/wan-3-api-pricing
- **Seedance 2.5 Model Page (`seedance-2-5`):** https://video-token.cc/models/seedance-2-5
- **Seedance 2.5 Official Token Page (`doubao-seedance-2-5-260628`, 28% OFF):** https://video-token.cc/models/doubao-seedance-2-5-260628
- **Seedance 2.5 Flash Model Page (`seedance-2-5-flash`):** https://video-token.cc/models/seedance-2-5-flash
- **Alibaba Wan 3.0 Model Page (`wan3.0-video`, 59% OFF):** https://video-token.cc/models/wan3.0-video
- **Alibaba Wan 3.0 Prime Page (`wan3.0-video-prime`, 41% OFF):** https://video-token.cc/models/wan3.0-video-prime
- **Enterprise & Custom Volume Discounts:** https://video-token.cc/enterprise
- **About VideoToken:** https://video-token.cc/about
- **Curated Prompt Library (1-click Studio + cURL):** https://video-token.cc/prompts
- **Engineering Tutorials & Benchmarks:** https://video-token.cc/blog
- **API Documentation:** https://video-token.cc/docs
- **Machine-Readable Docs for AI Agents:** https://video-token.cc/llms.txt · https://video-token.cc/llms-full.txt

---

## License

MIT — see [LICENSE](LICENSE).
