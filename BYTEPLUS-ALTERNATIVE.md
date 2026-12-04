# Discounted BytePlus ModelArk Alternative for ByteDance Seedance 2.5 & 2.5 Flash API (2026)

If you are looking for a **discounted ByteDance Seedance 2.5 / 2.5 Flash API** or a **self-serve BytePlus ModelArk alternative** without enterprise approval gates or steep aggregator markups, [VideoToken (`video-token.cc`)](https://video-token.cc) delivers:

- **28% OFF BytePlus ModelArk International USD list prices** on drop-in official Ark token models (`doubao-seedance-2-5-260628`, `doubao-seedance-2-5-flash-261115`, `doubao-seedance-2-0-*`) and **27% OFF** on Dreamina official token lines (`dreamina-seedance-*`).
- **~52%–68% OFF BytePlus official** (and up to **79% OFF fal.ai**) on flat per-second **Cloudflare R2 CDN** tiers (`seedance-2-5`, `seedance-2-5-flash`, `dreamina-seedance-2-5-cheap`, `dreamina-seedance-2-5-flash-cheap`).
- **Deeper custom enterprise/volume account discounts** stacked directly on official international USD list rates via `support@video-token.cc` ([video-token.cc/enterprise](https://video-token.cc/enterprise)).
- Instant self-serve API keys, pay-as-you-go USD billing, and live zero-auth pricing verification via [`GET https://video-token.cc/api/pricing`](https://video-token.cc/api/pricing).

## 1. Official Ark Token Discount Table (28% / 27% OFF BytePlus International List)

| Model ID | Public Discount | 480p / 720p (No Ref Video) | 480p / 720p (With Ref Video) | 1080p (No / With Video) | 4K (No / With Video) |
| --- | :---: | --- | --- | --- | --- |
| **`doubao-seedance-2-5-260628`** | **28% OFF** | **$7.704** (list $10.70) / 1M | **$4.608** (list $6.40) / 1M | **$8.424** ($11.70) / **$5.04** ($7.00) | **$3.384** ($4.70) / **$2.088** ($2.90) |
| **`doubao-seedance-2-5-flash-261115`** | **28% OFF** | **$5.04** (list $7.00) / 1M | **$3.096** (list $4.30) / 1M | — | — |
| **`dreamina-seedance-2-5`** | **27% OFF** | **$7.811** (list $10.70) / 1M | **$4.672** (list $6.40) / 1M | **$8.541** ($11.70) / **$5.11** ($7.00) | **$3.431** ($4.70) / **$2.117** ($2.90) |
| **`doubao-seedance-2-0-260128`** | **28% OFF** | **$5.04** (list $7.00) / 1M | **$3.096** (list $4.30) / 1M | **$5.544** ($7.70) / **$3.384** ($4.70) | **$2.88** ($4.00) / **$1.728** ($2.40) |

## 2. Live Per-Second Pricing Comparison (~52%–68% OFF BytePlus, R2 CDN)

| Tier / Model ID | Discount vs Official | 480p / sec | 720p / sec | 1080p / sec | 4K / sec | 5s 720p Clip | Delivery & Key Guarantees |
| --- | :---: | ---: | ---: | ---: | ---: | ---: | --- |
| **Seedance 2.5 Flash Value** (`dreamina-seedance-2-5-flash-cheap`) | **~68% OFF** | **$0.0303** | **$0.0485** | — | — | **$0.24** | **Cloudflare R2 CDN** · Lowest Flash cost (`POST /v1/videos`) |
| **Seedance 2.5 Flash Rec** (`seedance-2-5-flash`) | **~52% OFF** | **$0.0614** | **$0.0727** | — | — | **$0.36** | **Cloudflare R2 CDN** · Fast turnaround · Zero ref-video surcharge (`POST /v1/videos/generations`) |
| **Seedance 2.5 Value** (`dreamina-seedance-2-5-cheap`) | **~65% OFF** | **$0.0485** | **$0.0818** | — | — | **$0.41** | **Cloudflare R2 CDN** · Lowest standard 480p/720p cost · Up to 79% off fal.ai (`POST /v1/videos`) |
| **Seedance 2.5 Recommended** (`seedance-2-5`) | **~56% OFF** | **$0.0677** | **$0.1023** | **$0.2273** | **$0.5455** | **$0.51** | **Cloudflare R2 CDN** · 480p–4K · Draft Mode · Zero ref-video surcharge (~60% off 1080p) |
| BytePlus Official (reference) | List | ~$0.10 | ~$0.231 | ~$0.57 | ~$0.91 | ~$1.15 | Enterprise cloud account |
| Replicate (reference) | — | ~$0.10 | ~$0.18–$0.23 | — | — | ~$0.90–$1.15 | General marketplace |
| fal.ai (reference) | — | — | ~$0.30–$0.47 | — | — | ~$1.50–$2.35 | General marketplace |

Interactive calculator: https://video-token.cc/compare/seedance-api-pricing

## 3. 5-Minute Drop-In Migration from BytePlus ModelArk

### Option A: Keep your exact Volcengine Ark v3 schema (28% OFF Official Token Rates)

Point your existing Ark v3 client to `https://video-token.cc/api/v3/contents/generations/tasks` with your VideoToken Bearer API key:

```bash
curl -X POST 'https://video-token.cc/api/v3/contents/generations/tasks' \
  -H "Authorization: Bearer $VIDEOTOKEN_API_KEY" \
  -H "Content-Type: application/json" \
  -H "Idempotency-Key: $(uuidgen)" \
  -d '{
    "model": "doubao-seedance-2-5-260628",
    "resolution": "720p",
    "ratio": "16:9",
    "duration": 5,
    "content": [
      {"type": "text", "text": "Slow cinematic 85mm dolly shot of rain falling on neon-lit Tokyo asphalt at night, subtle film grain"}
    ]
  }'

# Poll status (queued -> running -> succeeded; output in content.video_url)
curl 'https://video-token.cc/api/v3/contents/generations/tasks/TASK_ID' \
  -H "Authorization: Bearer $VIDEOTOKEN_API_KEY"
```

### Option B: Switch to Per-Second R2 CDN (~52%–56% OFF BytePlus: `seedance-2-5` / `seedance-2-5-flash`)

For predictable per-second USD billing, **Cloudflare R2 CDN delivery**, **zero reference-video surcharge**, and **480p-to-4K Draft Mode** (`seedance-2-5`), use `POST /v1/videos/generations` → `GET /v1/tasks/{task_id}`:

```bash
python3 python/seedance_text_to_video.py --model seedance-2-5-flash --resolution 720p --duration 5
python3 python/seedance_text_to_video.py --model seedance-2-5 --resolution 720p --duration 5
```

### Option C: Minimum Per-Second Cost (~65%–68% OFF BytePlus, R2 CDN: `dreamina-seedance-2-5*-cheap`)

For high-volume 480p/720p batches with Cloudflare R2 delivery at the lowest per-second cost:

```bash
python3 python/seedance_text_to_video.py --model dreamina-seedance-2-5-flash-cheap --resolution 720p --duration 5
python3 python/seedance_text_to_video.py --model dreamina-seedance-2-5-cheap --resolution 720p --duration 5
```

## 4. Key Engineering Guarantees on VideoToken

1. **Instant Self-Serve Onboarding & Public Discounts:** Sign in with Google, GitHub, or email at [video-token.cc](https://video-token.cc), generate a Bearer API key at `/keys`, and get instant 28%–68% discounts off official Seedance rates in under 5 minutes.
2. **Custom Enterprise / Volume Discounts:** Teams running high monthly clip volumes can request custom account-level discount rates stacked on BytePlus ModelArk & Alibaba Cloud International USD lists at `support@video-token.cc`.
3. **100% Automatic Refund on Failed Jobs:** Submitting a task reserves an estimated USD amount; upstream failures, timeouts, or moderation rejections automatically release 100% of reserved balance back to your wallet.
4. **Idempotent Retries:** Supply an `Idempotency-Key` header (UUID v4) so network retries never double-charge.
5. **Programmatic Live Rate Verification:** Verify live discounted rates without an API key via `python3 python/fetch_live_pricing.py` or `curl -s https://video-token.cc/api/pricing`.
