---
name: videotoken-video-api
description: Generate, edit, and extend AI videos with Alibaba HappyWan / Wan 4.0 (50% OFF official from $1, 4-45s, 70 refs), ByteDance Seedance 2.5 / Flash (50% OFF official from $1, 480p-4K Draft Mode), and Alibaba Wan 3.0 / Prime (55% / 45% OFF official from $1) via VideoToken REST API or MCP server.
homepage: https://video-token.cc
license: MIT
metadata:
  author: VideoToken
  version: "1.0.0"
  openclaw:
    requires:
      env:
        - VIDEOTOKEN_API_KEY
    primaryEnv: VIDEOTOKEN_API_KEY
---

# VideoToken AI Video Generation Skill

Use this skill whenever the user wants to generate, edit, or extend AI videos via API, compare Alibaba HappyWan (Wan 4 / Wan 4.0) / Seedance 2.5 / Alibaba Wan 3.0 pricing, or wire video generation into automated agent pipelines (OpenClaw, Claude Code, Cursor, n8n, Python, Node.js).

## Live Zero-Minimum Discounted Pricing (From $1, No Contract)

Verify live rates anytime without an API key:

```bash
curl -s https://video-token.cc/api/pricing
```

| Model ID | Discount vs Official | Key Rates (USD) | Protocol |
| --- | :---: | --- | --- |
| `happywan` | **50% OFF** | `$0.025/s` (480p) · `$0.05/s` (720p) · `$0.10/s` (1080p) · **4–45s, 70 refs** | `POST /api/v1/services/aigc/video-generation/video-synthesis` → `GET /api/v1/tasks/{task_id}` (`SUCCEEDED`) or `POST /v1/videos` |
| `wan3.0-video` | **55% OFF** | `$0.0225/s` (480p) · `$0.045/s` (720p) · `$0.09/s` (1080p) | `POST /v1/videos` → `GET /v1/videos/{id}` (`completed`) |
| `wan3.0-video-prime` | **45% OFF** | `$0.0374/s` (480p) · `$0.077/s` (720p) · `$0.154/s` (1080p) | `POST /v1/videos` → `GET /v1/videos/{id}` (`completed`) |
| `seedance-2-5-flash` | **50% OFF** | `$0.0352/s` (480p) · `$0.0756/s` (720p) | `POST /v1/videos/generations` → `GET /v1/tasks/{task_id}` (`succeeded`) |
| `seedance-2-5` | **50% OFF** | `$0.0538` (480p) · `$0.1156` (720p) · `$0.2843` (1080p) · `$0.4569/s` (4K) | `POST /v1/videos/generations` → `GET /v1/tasks/{task_id}` (`succeeded`) |
| `doubao-seedance-2-5-260628` | **28% OFF** | `$7.704 / $4.608` per 1M output tokens (480p/720p) | `POST /api/v3/contents/generations/tasks` → `GET .../tasks/{id}` (`succeeded`) |

- Create an instant pay-as-you-go API key at `https://video-token.cc/keys` and export `VIDEOTOKEN_API_KEY`.
- Failed, cancelled, or moderated tasks **automatically refund 100%** of reserved USD balance.

## Workflow 1: Generate Seedance 2.5 Video (Text, Image, or 480p Draft Mode)

Always include `Idempotency-Key` (UUIDv4) to prevent duplicate billing on retries:

```bash
curl -X POST 'https://video-token.cc/v1/videos/generations' \
  -H "Authorization: Bearer $VIDEOTOKEN_API_KEY" \
  -H "Content-Type: application/json" \
  -H "Idempotency-Key: $(uuidgen)" \
  -d '{
    "model": "seedance-2-5",
    "resolution": "720p",
    "ratio": "16:9",
    "duration": 5,
    "generate_audio": true,
    "content": [{"type": "text", "text": "Cinematic macro commercial of cold brew coffee swirling over crystal ice"}]
  }'
# Poll GET https://video-token.cc/v1/tasks/{task_id} until status == "succeeded" -> video_url
```

- **480p → 1080p/4K Draft Mode** (saves multi-take 4K cost): pass `"resolution": "480p", "draft": true`, inspect the preview, then promote the winning task with `"content": [{"type": "draft_task", "draft_task": {"id": "<draft_task_id>"}}]` and `"resolution": "1080p"` or `"4k"` (omit `ratio` and `duration`).

## Workflow 2: Seedance 2.5 Video Edit & Video Extend

Pass a direct public HTTPS MP4 URL with `role: "reference_video"`, set `"omni_reference_task_type": "edit"` (modify wardrobe/lighting/scene on `@视频1`) or `"extend"` (continue smoothly from the final frame of `@视频1`):

```bash
curl -X POST 'https://video-token.cc/v1/videos/generations' \
  -H "Authorization: Bearer $VIDEOTOKEN_API_KEY" \
  -H "Content-Type: application/json" \
  -H "Idempotency-Key: $(uuidgen)" \
  -d '{
    "model": "seedance-2-5",
    "resolution": "720p",
    "ratio": "9:16",
    "duration": 5,
    "generate_audio": true,
    "omni_reference_task_type": "edit",
    "content": [
      {"type": "text", "text": "Edit @视频1: change jacket to crimson wool coat at golden hour"},
      {"type": "video_url", "role": "reference_video", "video_url": {"url": "https://cdn.example.com/source.mp4"}}
    ]
  }'
```

## Workflow 3: Alibaba Wan 3.0 Fast Batch Videos (55% OFF, ~$0.23/5s 720p)

```bash
curl -X POST 'https://video-token.cc/v1/videos' \
  -H "Authorization: Bearer $VIDEOTOKEN_API_KEY" \
  -H "Content-Type: application/json" \
  -H "Idempotency-Key: $(uuidgen)" \
  -d '{
    "model": "wan3.0-video",
    "resolution": "720p",
    "ratio": "9:16",
    "duration": 5,
    "generate_audio": true,
    "prompt": "Vertical rainy Tokyo ramen alley at night, steam rising in neon reflections, smooth glide"
  }'
# Poll GET https://video-token.cc/v1/videos/{id} until status == "completed" -> video_url
```

## Workflow 4: Alibaba HappyWan / Wan 4.0 Single-Pass Long-Form (50% OFF, 4–45s, 70 Refs)

```bash
curl -X POST 'https://video-token.cc/api/v1/services/aigc/video-generation/video-synthesis' \
  -H "Authorization: Bearer $VIDEOTOKEN_API_KEY" \
  -H "Content-Type: application/json" \
  -H "X-DashScope-Async: enable" \
  -H "Idempotency-Key: $(uuidgen)" \
  -d '{
    "model": "happywan",
    "input": {
      "prompt": "Multi-shot 15s Kyoto cedar teahouse sequence in warm evening rain with synchronized shamisen audio"
    },
    "parameters": {
      "resolution": "720p",
      "ratio": "16:9",
      "duration": 15,
      "audio": true
    }
  }'
# Poll GET https://video-token.cc/api/v1/tasks/{task_id} until output.task_status == "SUCCEEDED" -> output.video_url (R2 CDN)
```

## Guardrails

1. Never send inline Base64 (`data:...;base64,...`) media URLs to `seedance-2-5*` or `seedance-2-0*` (synchronously rejected with HTTP 400 `base64_media_unsupported` at zero cost); always use direct public `https://` URLs.
2. On Alibaba HappyWan (`happywan`, Wan 4.0), duration supports **4–45 seconds** at `480p`/`720p`/`1080p` (4K unsupported); when passing `reference_video`, total billed seconds = `output_video_duration + input_video_duration` (unused pre-hold auto-refunded).
3. On Wan 3.0 with `reference_video`, keep `input_video_duration + output_video_duration <= 30` seconds.
4. For native MCP tool-calling in Claude Desktop, Cursor, Claude Code, or OpenClaw, use `mcp-server/index.mjs` in `https://github.com/luow-y/videotoken-api-examples`.
