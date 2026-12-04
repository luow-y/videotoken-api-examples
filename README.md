# VideoToken API Examples — Seedance 2.5, 2.5 Flash & Alibaba Wan 3.0 (Python, Node.js, cURL)

> **VideoToken** ([video-token.cc](https://video-token.cc)) is a self-serve AI video generation API gateway and browser-based [Online Studio](https://video-token.cc/studio) — a drop-in **BytePlus ModelArk & Alibaba DashScope alternative** with instant API keys (no enterprise approval gate), covering **20 published video models** including **ByteDance Seedance 2.5**, **Seedance 2.5 Flash**, **Seedance 2.0**, **Dreamina**, and **Alibaba Wan 3.0**, with **automatic 100% refunds** on failed jobs and **Cloudflare R2 CDN** delivery on Official Recommended Seedance and Wan 3.0 lines.

[![Live Pricing API](https://img.shields.io/badge/Live%20Pricing-GET%20%2Fapi%2Fpricing-0ea5e9)](https://video-token.cc/models)
[![Online Studio](https://img.shields.io/badge/Try%20Online-VideoToken%20Studio-6366f1)](https://video-token.cc/studio)
[![API Docs](https://img.shields.io/badge/Docs-video--token.cc%2Fdocs-10b981)](https://video-token.cc/docs)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

---

## Live USD Pricing Benchmark (December 2026)

VideoToken publishes live USD rates transparently at [video-token.cc/models](https://video-token.cc/models) and programmatically via `GET https://video-token.cc/api/pricing` (no authentication required).

### ByteDance Seedance 2.5 & Seedance 2.5 Flash (Self-Serve BytePlus ModelArk Alternative)

| Provider / Tier | 480p / sec | 720p / sec | 1080p / sec | 4K / sec | 5s 720p Clip | 1,000 × 5s 720p / mo | Delivery & Capabilities |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| **VideoToken Official Recommended** (`seedance-2-5`) | **$0.0677** | **$0.1023** | **$0.2273** | **$0.5455** | **$0.51** | **~$512** | **Cloudflare R2 CDN**, Draft Mode (480p → 1080p/4K), 4–30s, zero ref-video surcharge |
| **VideoToken Flash Recommended** (`seedance-2-5-flash`) | **$0.0614** | **$0.0727** | — | — | **$0.36** | **~$364** | **Cloudflare R2 CDN**, fast low-latency Seedance 2.5 Flash, zero ref-video surcharge |
| **VideoToken Value** (`dreamina-seedance-2-5-cheap`) | **$0.0485** | **$0.0818** | — | — | **$0.41** | **~$409** | Direct upstream URL (no R2 mirroring), 480p/720p only, no Draft Mode |
| **VideoToken Flash Value** (`dreamina-seedance-2-5-flash-cheap`) | **$0.0303** | **$0.0485** | — | — | **$0.24** | **~$242** | Direct upstream URL, lowest Seedance 2.5 Flash rate ($0.15 / 5s at 480p) |
| Replicate (reference) | ~$0.10 | ~$0.18–$0.23 | — | — | ~$0.90–$1.15 | ~$900–$1,150 | General marketplace |
| BytePlus Official (reference) | ~$0.10 | ~$0.23 | — | — | $1.15 | ~$1,150 | Enterprise onboarding |
| fal.ai (reference) | — | ~$0.30–$0.47 | — | — | ~$1.50–$2.35 | ~$1,500–$2,350 | General marketplace |

Full interactive calculator & BytePlus alternative breakdown: [Seedance 2.5 & 2.5 Flash API Pricing Comparison](https://video-token.cc/compare/seedance-api-pricing) · [BytePlus ModelArk Migration Guide](BYTEPLUS-ALTERNATIVE.md)

### Alibaba Wan 3.0 (`wan3.0-video`)

| Provider | 480p / sec | 720p / sec | 1080p / sec | 5s 720p Clip | 1,000 × 5s 720p / mo | Delivery & Capabilities |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| **VideoToken** (`wan3.0-video`) | **$0.0205** | **$0.0409** | **$0.0818** | **$0.20** | **~$205** | **Cloudflare R2 CDN**, 2–30s or `-1` auto, reference video billed on combined `usage.duration` |
| Alibaba Cloud Official (reference) | $0.0455 | $0.0909 | $0.1818 | $0.45 | ~$455 | Direct cloud account |
| Replicate (reference) | $0.05 | $0.10 | $0.15 | $0.50 | ~$500 | General marketplace |
| fal.ai (reference) | $0.05 | $0.10 | $0.15–$0.20 | $0.50 | ~$500 | General marketplace |

Full interactive calculator: [Alibaba Wan 3.0 API Pricing Comparison](https://video-token.cc/compare/wan-3-api-pricing)

---

## Verified API Protocols & Status Enums

Every script in this repository matches the exact live protocol contracts documented at [video-token.cc/docs/tasks](https://video-token.cc/docs/tasks):

| Protocol | Submit Endpoint | Poll Endpoint | Returned ID Field | Status Lifecycle | Output Video Field |
| --- | --- | --- | --- | --- | --- |
| **Native Recommended** (`seedance-2-5`, `seedance-2-5-flash`, `seedance-2-0*`) | `POST /v1/videos/generations` (HTTP 202) | `GET /v1/tasks/{task_id}` | `task_id` | `pending` → `running` → `succeeded` / `failed` | `video_url` (R2 CDN) |
| **Standard** (`dreamina-seedance-*-cheap`, `wan3.0-*`, all models) | `POST /v1/videos` (HTTP 200) | `GET /v1/videos/{id}` | `id` | `queued` → `in_progress` → `completed` / `failed` | `video_url` |
| **Volcengine Ark v3** (`seedance-2-5`, `doubao-seedance-2-5-260628`, `dreamina-seedance-2-5`) | `POST /api/v3/contents/generations/tasks` | `GET /api/v3/contents/generations/tasks/{id}` | `id` | `queued` → `running` → `succeeded` / `failed` / `cancelled` | `content.video_url` |
| **NewAPI JSON** (`seedance-2-5`, `doubao-seedance-2-5-260628`, `dreamina-seedance-2-5`) | `POST /v1/video/generations` | `GET /v1/video/generations/{task_id}` | `task_id` | `queued` → `in_progress` → `completed` / `failed` | `url` |
| **Wan DashScope Native** (`wan3.0-video`, `wan3.0-video-prime`) | `POST /api/v1/services/aigc/video-generation/video-synthesis` (`X-DashScope-Async: enable`) | `GET /api/v1/tasks/{task_id}` | `output.task_id` | `PENDING` → `RUNNING` → `SUCCEEDED` / `FAILED` | `output.video_url` (R2 CDN) |

---

## Repository Contents

| File | Description |
| --- | --- |
| [`BYTEPLUS-ALTERNATIVE.md`](BYTEPLUS-ALTERNATIVE.md) | 5-minute migration guide from BytePlus ModelArk to VideoToken for Seedance 2.5 & Seedance 2.5 Flash (Ark v3 drop-in + R2 CDN & Value per-second comparison) |
| [`python/fetch_live_pricing.py`](python/fetch_live_pricing.py) | Query `GET /api/pricing` (no API key needed) and print live USD rates & monthly estimates for `seedance-2-5`, `seedance-2-5-flash`, `dreamina-seedance-2-5-cheap`, `dreamina-seedance-2-5-flash-cheap`, and `wan3.0-video` |
| [`python/seedance_text_to_video.py`](python/seedance_text_to_video.py) | Submit `seedance-2-5` via `POST /v1/videos/generations` → `GET /v1/tasks/{task_id}` (or `dreamina-seedance-2-5-cheap` via `POST /v1/videos` → `GET /v1/videos/{id}`) with `Idempotency-Key` |
| [`python/seedance_draft_to_4k.py`](python/seedance_draft_to_4k.py) | Two-stage **Draft Mode** on `seedance-2-5` (`POST /v1/videos/generations`): iterate at 480p (`$0.0677/s`) and deterministically promote the winning `draft_task` to 1080p (`$0.2273/s`) or 4K (`$0.5455/s`) |
| [`python/wan3_video_generation.py`](python/wan3_video_generation.py) | Call Alibaba Wan 3.0 (`wan3.0-video`) via Standard `POST /v1/videos` → `GET /v1/videos/{id}` or `--native` DashScope `POST /api/v1/services/aigc/video-generation/video-synthesis` → `GET /api/v1/tasks/{task_id}` |
| [`node/generate_video.mjs`](node/generate_video.mjs) | Zero-dependency Node.js 20+ script with protocol-aware routing for `seedance-2-5`, `dreamina-seedance-2-5-cheap`, and `wan3.0-video` |
| [`curl/examples.sh`](curl/examples.sh) | Copy-ready cURL cookbook for live pricing, `seedance-2-5`, Draft Mode 480p → 4K, Value `dreamina-seedance-2-5-cheap`, and Wan 3.0 (Standard + DashScope native) |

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

# Official Recommended Seedance 2.5 (R2 CDN, 480p-4K, Draft Mode)
python3 python/seedance_text_to_video.py --model seedance-2-5 --resolution 720p --duration 5

# Fast Seedance 2.5 Flash with Cloudflare R2 CDN ($0.0727/s 720p)
python3 python/seedance_text_to_video.py --model seedance-2-5-flash --resolution 720p --duration 5

# Or Value Seedance 2.5 Flash ($0.0303/s 480p, $0.0485/s 720p, direct upstream)
python3 python/seedance_text_to_video.py --model dreamina-seedance-2-5-flash-cheap --resolution 720p --duration 5

# Or Value Seedance 2.5 Standard ($0.0485/s 480p, $0.0818/s 720p, direct upstream)
python3 python/seedance_text_to_video.py --model dreamina-seedance-2-5-cheap --resolution 720p --duration 5
```

### 3. Or run with zero dependencies in Node.js 20+

```bash
export VIDEOTOKEN_API_KEY="vt_live_..."
node node/generate_video.mjs --model seedance-2-5 --resolution 720p --duration 5
node node/generate_video.mjs --model wan3.0-video --resolution 720p --duration 5
```

---

## Why Developers Use VideoToken

- **Clear Model Tiering (No Hidden Tradeoffs):** Pick `seedance-2-5` when you need 480p–4K, Draft Mode, Cloudflare R2 CDN delivery, and zero reference-video surcharge; pick `dreamina-seedance-2-5-cheap` for minimum-cost 480p/720p batches; pick `wan3.0-video` for ultra-low-cost 480p–1080p clips (2–30s or `-1` auto) on R2 CDN.
- **Seedance 2.5 Draft Mode (480p → 1080p/4K):** On `seedance-2-5`, iterate 5 takes at 480p (`$0.0677/s` ≈ `$0.34` per 5s draft) and promote only the winning `draft_task` to 1080p or 4K instead of burning full 4K compute on rejected takes.
- **Idempotency & 100% Auto-Refund:** Send `Idempotency-Key` (UUID v4) on every submission to prevent duplicate charges on retries. Failed, cancelled, or timed-out tasks automatically refund 100% of reserved funds.
- **Protocol Compatibility:** Use native `/v1/videos/generations`, standard `/v1/videos`, Volcengine Ark v3 `/api/v3/contents/generations/tasks`, NewAPI `/v1/video/generations`, or Alibaba DashScope `/api/v1/services/aigc/video-generation/video-synthesis` with one USD balance.
- **Browser Online Studio:** Test prompts visually on an infinite canvas at [video-token.cc/studio](https://video-token.cc/studio) sharing the exact same pay-as-you-go USD balance.

---

## Helpful Links

- **Live Models & Pricing:** https://video-token.cc/models
- **Seedance 2.5 Model Page:** https://video-token.cc/models/seedance-2-5
- **Seedance 2.5 Flash Model Page (R2 CDN):** https://video-token.cc/models/seedance-2-5-flash
- **Seedance 2.5 Value Model Page:** https://video-token.cc/models/dreamina-seedance-2-5-cheap
- **Seedance 2.5 Flash Value Model Page:** https://video-token.cc/models/dreamina-seedance-2-5-flash-cheap
- **Alibaba Wan 3.0 Model Page:** https://video-token.cc/models/wan3.0-video
- **About VideoToken:** https://video-token.cc/about
- **Pricing Comparisons:** https://video-token.cc/compare/seedance-api-pricing · https://video-token.cc/compare/wan-3-api-pricing
- **Curated Prompt Library (1-click Studio + cURL):** https://video-token.cc/prompts
- **Engineering Tutorials & Benchmarks:** https://video-token.cc/blog
- **API Documentation:** https://video-token.cc/docs
- **Machine-Readable Docs for AI Agents:** https://video-token.cc/llms.txt · https://video-token.cc/llms-full.txt

---

## License

MIT — see [LICENSE](LICENSE).
