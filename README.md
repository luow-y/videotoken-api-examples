# VideoToken API Examples — Discounted Alibaba HappyWan (HappyHorse 1.0/1.1 · Wan 4.0), Seedance 2.5 & Wan 3.0 API (Python SDK, Node.js, cURL, n8n, MCP, OpenClaw, ComfyUI)

> **VideoToken** ([video-token.cc](https://video-token.cc)) is a discounted, pay-as-you-go AI video generation API gateway and browser-based [Online Studio](https://video-token.cc/studio) — a drop-in **Alibaba Cloud DashScope & BytePlus ModelArk alternative** with **full public discounts starting from `$1` (zero monthly minimum, no contract)** and **unlimited concurrency** across **13 published video models** (live catalog synced via `GET /api/pricing`):
>
> - **NEW — Alibaba HappyWan (`happywan`, official Wan + HappyHorse 1.0/1.1 merger · Wan 4.0 / Black Falcon)**: **50% OFF** official Alibaba Cloud USD list from `$1` (`$0.025 / $0.05 / $0.10/s` vs `$0.05 / $0.10 / $0.20/s`), **4–45s single-pass multi-shot generation**, up to **70 multimodal reference assets** (50 images + 10 videos + 10 audio tracks), native audio, video `edit` & `extend`, **Cloudflare R2 CDN**
> - **Alibaba Wan 3.0 (`wan3.0-video`) — Deep Partnership with Alibaba Cloud**: **55% OFF** official list from `$1` (`$0.0225 / $0.045 / $0.09/s` vs `$0.05 / $0.10 / $0.20/s`, 2–30s native audio, unlimited concurrency)
> - **Alibaba Wan 3.0 Prime (`wan3.0-video-prime`) — Deep Partnership with Alibaba Cloud**: **45% OFF** official list from `$1` (`$0.0374 / $0.077 / $0.154/s` vs `$0.068 / $0.14 / $0.28/s`)
> - **ByteDance Seedance 2.5 / 2.5 Flash / 2.0 Official Token (`doubao-seedance-*`)**: **28% OFF** BytePlus ModelArk list from `$1` (`$7.704 / $4.608` per 1M tokens for 2.5; `$5.04 / $3.096` for 2.5 Flash)
> - **ByteDance Seedance 2.5 / 2.5 Flash Per-Second Recommended (`seedance-2-5`, `seedance-2-5-flash`, `seedance-2-0*`)**: **50% OFF** BytePlus official USD from `$1` across both standard and reference-video tiers (up to **75% OFF** fal.ai), **480p → 1080p/4K Draft Mode**, **Video Edit & Extend**, **unlimited concurrency**, **100% automatic refunds** on failed jobs
> - **Global Checkout, Non-Expiring Balance & Wholesale Supply**: Top up via Visa/Mastercard, Apple Pay, Google Pay, Alipay, WeChat Pay, or USDT (zero platform fees); balances never expire; commercial invoices & 24/7 support included. High-volume teams (`$5k–$20k+/mo`) & API resellers can unlock deeper wholesale tiers via `support@video-token.cc` ([Enterprise](https://video-token.cc/enterprise))

[![Live Pricing API](https://img.shields.io/badge/Live%20Pricing-GET%20%2Fapi%2Fpricing-0ea5e9)](https://video-token.cc/models)
[![Online Studio](https://img.shields.io/badge/Try%20Online-VideoToken%20Studio-6366f1)](https://video-token.cc/studio)
[![API Docs](https://img.shields.io/badge/Docs-video--token.cc%2Fdocs-10b981)](https://video-token.cc/docs)
[![VideoToken MCP server](https://glama.ai/mcp/servers/luow-y/videotoken-api-examples/badges/score.svg)](https://glama.ai/mcp/servers/luow-y/videotoken-api-examples)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

## Commercial Solutions & Batch Workflows

- **[Image-to-Video & Text-to-Video API](https://video-token.cc/solutions/image-to-video-api)** — Unified REST, DashScope & Ark endpoints at 50%–55% off official rates (`$0.045/s` Wan 3.0 720p, `$0.23 / 5s` clip)
- **[Bulk AI Video & B-Roll Generator](https://video-token.cc/solutions/bulk-video-generator)** — Generate **100 × 5s 720p clips for `$22.50`** (vs `$50.00` official) via n8n (`n8n/bulk-product-photo-to-video-100-clips.json`) or parallel REST API
- **[Product Photo to Video (E-Commerce)](https://video-token.cc/solutions/product-photo-to-video)** — Turn Shopify/Amazon product images into watermark-free commercial footage from `$0.23 / 5s` via Studio or API
- **[Free AI Video API Cost Calculator](https://video-token.cc/tools/ai-video-api-cost-calculator)** — Interactive per-clip & monthly budget estimator across Wan 3.0, HappyWan, Seedance 2.5, Sora 2, Veo 3, and Kling
- **AI Coding Agents (OpenCode / Cursor / Claude Code)**: Install our zero-dependency MCP server ([`luow-y/videotoken-mcp-server`](https://github.com/luow-y/videotoken-mcp-server)) or point your agent directly to `https://video-token.cc/llms.txt` and `GET https://video-token.cc/api/pricing`.

---

## Live Discounted USD Pricing Benchmark (December 2026)

VideoToken anchors official lines directly to **Alibaba Cloud International (Singapore)** and **BytePlus ModelArk International** USD list prices and applies instant public discounts with zero subscription or enterprise gate. Always check the live active catalog and USD rates anytime at [video-token.cc/models](https://video-token.cc/models) or via `GET https://video-token.cc/api/pricing` (no authentication required, or run `python3 python/fetch_live_pricing.py`).

### Alibaba HappyWan (`happywan` · HappyHorse 1.0/1.1 Merger · Wan 4.0 / Black Falcon · 50% OFF Official)

Alibaba's official next-generation flagship video model combining the **Wan** and **HappyHorse (1.0 / 1.1)** research lines — officially named **Alibaba HappyWan** (`model: "happywan"`), widely searched as **HappyHorse API**, **Happy Horse 1.1**, **Alibaba Wan 4 / Wan 4.0**, **HappyWan 1.0**, or early arena codename **Black Falcon** (closed-weight cloud API only) — generates **4–45s continuous multi-shot sequences** in one API call with synchronized audio and up to **70 reference assets** (50 images, 10 videos, 10 audio tracks).

| Provider / Model | Discount vs Official | 480p / sec | 720p / sec | 1080p / sec | 15s 720p Clip | 45s 720p Single-Pass | Delivery & Capabilities |
| --- | :---: | ---: | ---: | ---: | ---: | ---: | --- |
| **VideoToken HappyWan / HappyHorse** (`happywan`) | **50% OFF** | **$0.025** | **$0.05** | **$0.10** | **$0.75** | **$2.25** | **Cloudflare R2 CDN**, 4–45s, 70 refs, `edit` & `extend`, 100% auto-refund, unlimited concurrency from `$1` |
| Alibaba Cloud International — Official (list) | List | $0.05 | $0.10 | $0.20 | $1.50 | $4.50 | Direct international cloud account |
| Replicate / fal.ai (reference tier) | — | $0.05+ | $0.10+ | $0.20+ | $1.50+ | $4.50+ | General marketplace |

> **Reference-Video Billing Transparency:** On `happywan` tasks with `reference_video` inputs (`edit` or `extend`), billed duration equals `output_video_duration + input_video_duration`. VideoToken probes your source video duration, settles exact decimal seconds, and automatically refunds any unused pre-hold (and refunds 100% on failed/moderated tasks).

Full interactive calculator & engineering guides: [Alibaba HappyWan (HappyHorse / Wan 4.0) API Pricing (50% OFF)](https://video-token.cc/compare/happywan-api-pricing) · [HappyWan Model Page](https://video-token.cc/models/happywan) · [HappyWan API Docs](https://video-token.cc/docs/video/happywan) · [HappyWan (HappyHorse / Wan 4.0) Pricing & Integration Guide](https://video-token.cc/blog/alibaba-happywan-wan-4-0-api-pricing-and-guide) · [HappyWan (HappyHorse 1.1) vs Seedance 2.5 / 2.0 & Wan 3.0](https://video-token.cc/blog/happywan-wan-4-0-vs-wan-3-0-vs-seedance-2-5)

### ByteDance Seedance 2.5 & Seedance 2.5 Flash (Discounted BytePlus ModelArk Alternative)

#### Per-Second Recommended Tiers (Cloudflare R2 CDN)

| Provider / Tier | Discount vs Official | 480p / sec | 720p / sec | 1080p / sec | 4K / sec | 5s 720p Clip | 1,000 × 5s 720p / mo | Delivery & Capabilities |
| --- | :---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| **VideoToken Flash Rec** (`seedance-2-5-flash`) | **50% OFF** | **$0.0352** | **$0.0756** | — | — | **$0.38** | **~$378** | **Cloudflare R2 CDN**, fast low-latency Seedance 2.5 Flash (separate 50%-off ref-video tiers: `$0.0432` / `$0.0929/s`) |
| **VideoToken Official Rec** (`seedance-2-5`) | **50% OFF** | **$0.0538** | **$0.1156** | **$0.2843** | **$0.4569** | **$0.58** | **~$578** | **Cloudflare R2 CDN**, Draft Mode (480p → 1080p/4K), 4–30s, separate 50%-off ref-video tiers (`$0.0643`–`$0.5638/s`), up to **75% off** fal.ai |
| BytePlus Official (reference) | List | $0.1075 | $0.2311 | $0.5686 | $0.9137 | ~$1.16 | ~$1,156 | Enterprise onboarding |
| Replicate (reference) | — | ~$0.10 | ~$0.18–$0.23 | — | — | ~$0.90–$1.15 | ~$900–$1,150 | General marketplace |
| fal.ai (reference) | — | — | ~$0.30–$0.47 | — | — | ~$1.50–$2.35 | ~$1,500–$2,350 | General marketplace |

#### Official Ark Token Tiers (28% OFF BytePlus International List)

| Official Token Model ID | Discount | 480p/720p (No Ref Video) | 480p/720p (With Ref Video) | 1080p (No / With Video) | 4K (No / With Video) |
| --- | :---: | --- | --- | --- | --- |
| **`doubao-seedance-2-5-260628`** | **28% OFF** | **$7.704** (list $10.70) / 1M | **$4.608** (list $6.40) / 1M | **$8.424** ($11.70) / **$5.04** ($7.00) | **$3.384** ($4.70) / **$2.088** ($2.90) |
| **`doubao-seedance-2-5-flash-261115`** | **28% OFF** | **$5.04** (list $7.00) / 1M | **$3.096** (list $4.30) / 1M | — | — |
| **`doubao-seedance-2-0-260128`** | **28% OFF** | **$5.04** (list $7.00) / 1M | **$3.096** (list $4.30) / 1M | **$5.544** ($7.70) / **$3.384** ($4.70) | **$2.88** ($4.00) / **$1.728** ($2.40) |

Full interactive calculators & provider comparisons: [2026 7-Model AI Video API Pricing](https://video-token.cc/compare/ai-video-api-pricing-2026) · [Seedance 2.5 Discounts](https://video-token.cc/compare/seedance-api-pricing) · [Seedance 2.5 vs Seedance 2.0 Upgrade Guide](https://video-token.cc/blog/seedance-2-5-vs-seedance-2-0-api-pricing-and-upgrade-guide) · [BytePlus ModelArk Alternative](https://video-token.cc/compare/byteplus-modelark-alternative) · [fal.ai Video API Alternative](https://video-token.cc/compare/fal-ai-video-api-alternative) · [MiniMax H3 vs Seedance 2.5](https://video-token.cc/compare/minimax-h3-vs-seedance-2-5) · [Local GPU vs Cloud API & ComfyUI Guide](https://video-token.cc/blog/run-seedance-2-5-wan-3-0-locally-vs-cloud-api)

### Alibaba Wan 3.0 (`wan3.0-video` · 55% OFF & `wan3.0-video-prime` · 45% OFF)

| Provider / Model | Discount vs Official | 480p / sec | 720p / sec | 1080p / sec | 5s 720p Clip | 1,000 × 5s 720p / mo | Delivery & Capabilities |
| --- | :---: | ---: | ---: | ---: | ---: | ---: | --- |
| **VideoToken Wan 3.0** (`wan3.0-video`) | **55% OFF** | **$0.0225** | **$0.045** | **$0.09** | **$0.23** ($0.225) | **~$225** | **Cloudflare R2 CDN**, 2–30s or `-1` auto, combined `usage.duration` on ref video |
| **VideoToken Wan 3.0 Prime** (`wan3.0-video-prime`) | **45% OFF** | **$0.0374** | **$0.077** | **$0.154** | **$0.39** ($0.385) | **~$385** | **Cloudflare R2 CDN**, higher-priority Prime Wan 3.0 channel |
| Alibaba Cloud International — Standard (list) | List | $0.05 | $0.10 | $0.20 | $0.50 | $500 | Direct international cloud account |
| Alibaba Cloud International — Prime (list) | List | $0.068 | $0.14 | $0.28 | $0.70 | $700 | Direct international cloud account |
| Replicate / fal.ai (reference) | — | $0.05 | $0.10 | $0.15–$0.20 | $0.50 | $500 | General marketplace |

Full interactive calculator: [Discounted Alibaba Wan 3.0 API Pricing (55% OFF)](https://video-token.cc/compare/wan-3-api-pricing) · [International Alibaba DashScope Alternative](https://video-token.cc/compare/alibaba-dashscope-alternative) · [Seedance 2.5 & Wan 3.0 Prompt Library](https://video-token.cc/prompts)

---

## Verified API Protocols & Status Enums

Every script in this repository matches the exact live protocol contracts documented at [video-token.cc/docs/tasks](https://video-token.cc/docs/tasks):

| Protocol | Submit Endpoint | Poll Endpoint | Returned ID Field | Status Lifecycle | Output Video Field |
| --- | --- | --- | --- | --- | --- |
| **Native Recommended** (`seedance-2-5`, `seedance-2-5-flash`, `seedance-2-0*`) | `POST /v1/videos/generations` (HTTP 202) | `GET /v1/tasks/{task_id}` | `task_id` | `pending` → `running` → `succeeded` / `failed` | `video_url` (R2 CDN) |
| **Standard** (`happywan`, `wan3.0-video`, `wan3.0-video-prime`, all published models) | `POST /v1/videos` (HTTP 200) | `GET /v1/videos/{id}` | `id` | `queued` → `in_progress` → `completed` / `failed` | `video_url` (R2 CDN on HappyWan & Wan 3.0) |
| **Volcengine Ark v3** (`seedance-2-5`, `doubao-seedance-2-5-260628`) | `POST /api/v3/contents/generations/tasks` | `GET /api/v3/contents/generations/tasks/{id}` | `id` | `queued` → `running` → `succeeded` / `failed` / `cancelled` | `content.video_url` |
| **NewAPI JSON** (`seedance-2-5`, `doubao-seedance-2-5-260628`) | `POST /v1/video/generations` | `GET /v1/video/generations/{task_id}` | `task_id` | `queued` → `in_progress` → `completed` / `failed` | `url` |
| **Wan DashScope Native** (`happywan`, `wan3.0-video`, `wan3.0-video-prime`) | `POST /api/v1/services/aigc/video-generation/video-synthesis` (`X-DashScope-Async: enable`) | `GET /api/v1/tasks/{task_id}` | `output.task_id` | `PENDING` → `RUNNING` → `SUCCEEDED` / `FAILED` | `output.video_url` (R2 CDN) |

---

## Repository Contents

| File | Description |
| --- | --- |
| [`python-sdk/`](python-sdk/) | **Zero-dependency `videotoken` Python SDK & CLI** (`pip install videotoken` / stdlib only) — live `/api/pricing` lookup, cost estimator, Seedance 2.5 / Edit / Extend, and Wan 3.0 generation + polling |
| [`BYTEPLUS-ALTERNATIVE.md`](BYTEPLUS-ALTERNATIVE.md) | 5-minute migration guide from BytePlus ModelArk to VideoToken for discounted Seedance 2.5 & 2.5 Flash (28% OFF official Ark v3 token rates + flat 50% OFF per-second tiers) |
| [`python/fetch_live_pricing.py`](python/fetch_live_pricing.py) | Query `GET /api/pricing` (no API key needed) and dynamically print every currently published model, live discounted USD rates, and monthly cost estimates |
| [`python/seedance_text_to_video.py`](python/seedance_text_to_video.py) | Submit `seedance-2-5` / `seedance-2-5-flash` / `seedance-2-0*` via `POST /v1/videos/generations` → `GET /v1/tasks/{task_id}` (or Official Ark token tiers `doubao-seedance-*` via `POST /api/v3/contents/generations/tasks`) with `Idempotency-Key` |
| [`python/seedance_edit_extend.py`](python/seedance_edit_extend.py) | Seedance 2.5 **Video Editing (`omni_reference_task_type: "edit"`)** & **Video Extension (`"extend"`)** across both `seedance-2-5*` (R2 CDN) and `doubao-seedance-2-5*` (Ark v3, supports `duration: -1` & `ratio: "adaptive"`) |
| [`python/seedance_draft_to_4k.py`](python/seedance_draft_to_4k.py) | Two-stage **Draft Mode** (text or `first_frame` 480p draft → promote `draft_task` to `1080p`/`4k` on `seedance-2-5` R2 CDN, or `720p`/`1080p`/`4k` on `doubao-seedance-2-5-260628` Ark v3) |
| [`python/happywan_video_generation.py`](python/happywan_video_generation.py) | Call discounted **Alibaba HappyWan (Wan 4 / Wan 4.0, 50% OFF)** via DashScope native (`/api/v1/services/aigc/video-generation/video-synthesis`) or `--standard` (`/v1/videos`) — 4–45s multi-shot, multi-reference images/videos/audio, `edit` & `extend` |
| [`python/wan3_video_generation.py`](python/wan3_video_generation.py) | Call discounted Alibaba Wan 3.0 (`wan3.0-video` 55% OFF, `wan3.0-video-prime` 45% OFF) via Standard `POST /v1/videos` or `--native` DashScope `POST /api/v1/services/aigc/video-generation/video-synthesis` |
| [`node/generate_video.mjs`](node/generate_video.mjs) | Zero-dependency Node.js 20+ script with protocol-aware routing for `happywan`, `seedance-2-5`, `seedance-2-5-flash`, `doubao-seedance-2-5-260628`, and `wan3.0-video` |
| [`curl/examples.sh`](curl/examples.sh) | Copy-ready cURL cookbook for live discounted pricing, **Alibaba HappyWan (Wan 4.0, 50% OFF)**, `seedance-2-5`, Draft Mode 480p → 4K, Official Ark v3 `doubao-seedance-2-5-260628` (28% OFF), and Wan 3.0 (Standard + DashScope native) |
| [`n8n/seedance-2-5-video-automation.json`](n8n/seedance-2-5-video-automation.json) | Import-ready **n8n workflow JSON** for Seedance 2.5 / 2.5 Flash (50% OFF from `$1`, Draft Mode, `first_frame_url`, `Idempotency-Key`, async Wait+Poll loop) |
| [`n8n/wan-3-0-batch-shorts-automation.json`](n8n/wan-3-0-batch-shorts-automation.json) | Import-ready **n8n workflow JSON** for Alibaba Wan 3.0 faceless Shorts / TikTok factories (55% OFF from `$1`, ~`$0.23`/5s 720p clip, async Wait+Poll loop) |
| [`mcp-server/`](mcp-server/) | Zero-dependency **MCP Server (`videotoken-mcp-server`)** for Claude Desktop, Claude Code, Cursor, Windsurf, OpenClaw & Glama ([browse tools & quality score on Glama](https://glama.ai/mcp/servers/luow-y/videotoken-api-examples) or test with [MCP Inspector](https://glama.ai/mcp/inspector)) |
| [`skills/videotoken-video-api/SKILL.md`](skills/videotoken-video-api/SKILL.md) | **OpenClaw / ClawHub & Agent Skill** (`npx skills add luow-y/videotoken-api-examples`) for autonomous video generation, editing, and cost estimation |
| [`comfyui-videotoken/`](comfyui-videotoken/) | Zero-dependency **ComfyUI Custom Nodes** (Seedance 2.5 50% OFF, Video Edit/Extend, Alibaba Wan 3.0 55% OFF, Live Pricing) — run 4K & Wan 3.0 with zero local GPU VRAM |

---

## Quickstart (30 Seconds)

### 1. Inspect live published models & discounted USD rates (no API key required)

```bash
python3 python/fetch_live_pricing.py
```

### 2. Generate your first video in Python

Create an API key at [video-token.cc/keys](https://video-token.cc/keys), then run:

```bash
export VIDEOTOKEN_API_KEY="vt_live_..."
pip install requests

# Discounted Alibaba HappyWan / Wan 4.0 (50% OFF Alibaba Cloud Intl, R2 CDN, 4-45s, $0.05/s 720p)
python3 python/happywan_video_generation.py --resolution 720p --duration 15

# Discounted Official Recommended Seedance 2.5 (50% OFF BytePlus official, R2 CDN, 480p-4K, Draft Mode)
python3 python/seedance_text_to_video.py --model seedance-2-5 --resolution 720p --duration 5

# Discounted Seedance 2.5 Flash Rec (50% OFF BytePlus Flash, R2 CDN, $0.0756/s 720p)
python3 python/seedance_text_to_video.py --model seedance-2-5-flash --resolution 720p --duration 5

# Official Ark Token Seedance 2.5 (28% OFF BytePlus Intl list, drop-in Ark v3 schema)
python3 python/seedance_text_to_video.py --model doubao-seedance-2-5-260628 --resolution 720p --duration 5

# Discounted Alibaba Wan 3.0 (55% OFF Alibaba Cloud Intl, R2 CDN, $0.045/s 720p)
python3 python/wan3_video_generation.py --model wan3.0-video --resolution 720p --duration 5
```

### 3. Or run with zero dependencies in Node.js 20+

```bash
export VIDEOTOKEN_API_KEY="vt_live_..."
node node/generate_video.mjs --model happywan --resolution 720p --duration 15
node node/generate_video.mjs --model seedance-2-5 --resolution 720p --duration 5
node node/generate_video.mjs --model seedance-2-5-flash --resolution 720p --duration 5
node node/generate_video.mjs --model wan3.0-video --resolution 720p --duration 5
```

---

## Why Developers Use VideoToken

- **Full Public Discounts From `$1` (Zero Monthly Minimum):** Unlike volume-gated resellers requiring `$5k–$20k/mo`, every VideoToken account starts at **55% OFF** Alibaba Wan 3.0 (`wan3.0-video`, backed by our **deep partnership with Alibaba Cloud**), **45% OFF** Wan 3.0 Prime (`wan3.0-video-prime`), **50% OFF** per-second Recommended Seedance lines (`seedance-2-5`, `seedance-2-5-flash`, `seedance-2-0*`), and **28% OFF** BytePlus ModelArk official token lines (`doubao-seedance-*`) — plus even deeper wholesale tiers for high-volume teams (`support@video-token.cc`).
- **Unlimited Concurrency & Global Payments:** Run batch video factories, n8n pipelines, and high-traffic SaaS apps with **unlimited concurrency** (no artificial 10-job cap). Top up via Visa/Mastercard, Apple Pay, Google Pay, Alipay, WeChat Pay, or USDT (zero platform fees); prepaid balances never expire; commercial invoices & 24/7 support available.
- **Video Editing, Video Extension & Seedance 2.5 Draft Mode:** Use `omni_reference_task_type: "edit" | "extend"` with `reference_video` on Seedance 2.5 (or prompt-driven `reference_video` on Wan 3.0); iterate 5 takes at 480p with `draft: true` (supports text & `first_frame`) and promote only the winning `draft_task` to `1080p`/`4k` on `seedance-2-5` (`720p`/`1080p`/`4k` on `doubao-seedance-2-5-260628`).
- **Idempotency & 100% Auto-Refund:** Send `Idempotency-Key` (UUID v4) on every submission to prevent duplicate charges on retries. Failed, cancelled, or timed-out tasks automatically refund 100% of reserved funds.
- **Protocol Compatibility:** Use native `/v1/videos/generations`, standard `/v1/videos`, Volcengine Ark v3 `/api/v3/contents/generations/tasks`, NewAPI `/v1/video/generations`, or Alibaba DashScope `/api/v1/services/aigc/video-generation/video-synthesis` with one USD balance.
- **Browser Online Studio:** Test prompts visually on an infinite canvas at [video-token.cc/studio](https://video-token.cc/studio) sharing the exact same discounted pay-as-you-go USD balance.

---

## Helpful Links

- **Live Discounted Models & Pricing:** https://video-token.cc/models
- **Alibaba HappyWan (Wan 4 / Wan 4.0) Pricing Comparison (50% OFF):** https://video-token.cc/compare/happywan-api-pricing
- **Alibaba HappyWan Model Page (`happywan`, 4–45s, 70 Refs):** https://video-token.cc/models/happywan
- **Alibaba HappyWan API Documentation:** https://video-token.cc/docs/video/happywan
- **Alibaba HappyWan (Wan 4.0) Pricing & Integration Guide:** https://video-token.cc/blog/alibaba-happywan-wan-4-0-api-pricing-and-guide
- **HappyWan (Wan 4.0) vs Wan 3.0 vs Seedance 2.5 Benchmark:** https://video-token.cc/blog/happywan-wan-4-0-vs-wan-3-0-vs-seedance-2-5
- **Seedance 2.5 Discount Comparison:** https://video-token.cc/compare/seedance-api-pricing
- **Alibaba Wan 3.0 Discount Comparison (55% OFF):** https://video-token.cc/compare/wan-3-api-pricing
- **Seedance 2.5 Model Page (`seedance-2-5`):** https://video-token.cc/models/seedance-2-5
- **Seedance 2.5 Official Token Page (`doubao-seedance-2-5-260628`, 28% OFF):** https://video-token.cc/models/doubao-seedance-2-5-260628
- **Seedance 2.5 Flash Model Page (`seedance-2-5-flash`):** https://video-token.cc/models/seedance-2-5-flash
- **Alibaba Wan 3.0 Model Page (`wan3.0-video`, 55% OFF):** https://video-token.cc/models/wan3.0-video
- **Alibaba Wan 3.0 Prime Page (`wan3.0-video-prime`, 45% OFF):** https://video-token.cc/models/wan3.0-video-prime
- **Enterprise & Custom Volume Discounts:** https://video-token.cc/enterprise
- **About VideoToken:** https://video-token.cc/about
- **Curated Prompt Library (1-click Studio + cURL):** https://video-token.cc/prompts
- **MCP Server, OpenClaw Skill & ComfyUI Integration Guide:** https://video-token.cc/blog/videotoken-mcp-server-comfyui-openclaw-ai-video-agents
- **Automate Seedance 2.5 & Wan 3.0 in n8n (Free JSON Templates):** https://video-token.cc/blog/n8n-seedance-2-5-wan-3-0-video-automation
- **Seedance 2.5 Video Edit & Extend API Guide:** https://video-token.cc/blog/seedance-2-5-video-editing-and-extension-api-guide
- **Engineering Tutorials & Benchmarks:** https://video-token.cc/blog
- **API Documentation:** https://video-token.cc/docs
- **Machine-Readable Docs for AI Agents:** https://video-token.cc/llms.txt · https://video-token.cc/llms-full.txt

---

## License

MIT — see [LICENSE](LICENSE).
