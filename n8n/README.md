# VideoToken × n8n Workflow Templates (Seedance 2.5 & Alibaba Wan 3.0)

Ready-to-import **n8n v1.x+** JSON workflows that generate AI videos with synchronized audio using core n8n nodes only (no community node install required).

Full walkthrough & cost breakdown: **[Automate Seedance 2.5 & Alibaba Wan 3.0 Videos in n8n](https://video-token.cc/blog/n8n-seedance-2-5-wan-3-0-video-automation)**

## Included Workflows

| File | Model & Discount (From $1) | Endpoint & Polling | Best Use Case |
| --- | --- | --- | --- |
| [`seedance-2-5-video-automation.json`](seedance-2-5-video-automation.json) | **Seedance 2.5 / 2.5 Flash** — **50% OFF** official list (`$0.0352–$0.4569/s`) | `POST /v1/videos/generations` → `GET /v1/tasks/{task_id}` | Product commercials, cinematic 720p/1080p/4K clips, 480p Draft Mode, Image-to-Video |
| [`wan-3-0-batch-shorts-automation.json`](wan-3-0-batch-shorts-automation.json) | **Alibaba Wan 3.0 / Prime** — **55% OFF / 45% OFF** official list (`$0.0225–$0.09/s`) | `POST /v1/videos` → `GET /v1/videos/{id}` | High-volume faceless YouTube Shorts, TikTok/Reels factories, multi-clip batch automation (~`$0.23` per 5s 720p clip) |

## 60-Second Import Guide

1. Download either `.json` file above (or click **Raw** on GitHub and copy the JSON).
2. In your **n8n** editor, click **⋯ → Import from File** (or press `Cmd/Ctrl + V` directly on a blank canvas).
3. Create an instant pay-as-you-go API key at **[video-token.cc/keys](https://video-token.cc/keys)** (zero monthly subscription or minimum spend).
4. Open the **Config** node, replace `YOUR_VIDEOTOKEN_API_KEY` with your `vt_live_...` key (for production workspaces, switch the HTTP Request nodes to an n8n **Header Auth** credential so secrets stay encrypted).
5. Click **Test workflow** — n8n submits with an `Idempotency-Key`, polls every 10 seconds, and outputs a clean `video_url` ready for YouTube, TikTok, Blotato, Telegram, or Google Sheets.

## Monthly Cost Comparison (1,000 × 5s 720p Videos in n8n)

| Model / Provider | Rate (720p) | 5s Clip Cost | 1,000 Clips / Mo | Notes |
| --- | ---: | ---: | ---: | --- |
| **VideoToken `wan3.0-video` (55% OFF)** | **$0.045/s** | **$0.23** | **~$225** | Zero minimum from $1, native audio, 100% auto-refund on failure |
| **VideoToken `seedance-2-5-flash` (50% OFF)** | **$0.0756/s** | **$0.38** | **~$378** | Fast Seedance 2.5 Flash, zero minimum from $1 |
| **VideoToken `seedance-2-5` (50% OFF)** | **$0.1156/s** | **$0.58** | **~$578** | 480p–4K, 480p Draft Mode, Edit & Extend |
| Alibaba Cloud Intl Wan 3.0 (List) | $0.10/s | $0.50 | $500 | Full international list price |
| BytePlus ModelArk Seedance 2.5 (List) | $0.2311/s | $1.16 | $1,156 | Enterprise onboarding + full list price |
| fal.ai Seedance / Kling (Reference) | ~$0.30–$0.47/s | ~$1.50–$2.35 | ~$1,500–$2,350 | General marketplace markup |

Live unauthenticated rate feed: `GET https://video-token.cc/api/pricing`
