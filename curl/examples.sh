#!/usr/bin/env bash
# VideoToken AI Video API cURL Cookbook
# Live Pricing & Docs: https://video-token.cc/docs
set -euo pipefail

BASE_URL="${VIDEOTOKEN_BASE_URL:-https://video-token.cc}"

# 1. Fetch live published USD rates (no authentication required)
curl -s "${BASE_URL}/api/pricing" | jq '.data[] | {id: .model_name, category: .category, prices: [.prices[] | select(.currency=="USD") | {spec: .spec_key, rate: .rate, meter: .meter}]}' | head -n 40

: "${VIDEOTOKEN_API_KEY:?Set VIDEOTOKEN_API_KEY first (https://video-token.cc/keys)}"

# 2. Official Recommended Seedance 2.5 (480p-4K, R2 CDN, Draft Mode, 50% OFF BytePlus) — 5s 720p ($0.1156/s -> ~$0.58)
# Returns HTTP 202 {"task_id": "...", "status": "pending"} -> Poll GET /v1/tasks/{task_id} (status: succeeded)
curl -s -X POST "${BASE_URL}/v1/videos/generations" \
  -H "Authorization: Bearer ${VIDEOTOKEN_API_KEY}" \
  -H "Content-Type: application/json" \
  -H "Idempotency-Key: $(uuidgen)" \
  -d '{
    "model": "seedance-2-5",
    "content": [
      {
        "type": "text",
        "text": "Slow 85mm macro dolly push-in on a faceted luxury perfume bottle resting on wet black basalt, warm golden caustic reflections, commercial lighting"
      }
    ],
    "resolution": "720p",
    "ratio": "16:9",
    "duration": 5,
    "generate_audio": true
  }'

# 3. Seedance 2.5 Video Editing & Video Extension (omni_reference_task_type: "edit" | "extend")
# Video Edit (Recommended seedance-2-5, 50% OFF with-reference-video tier, R2 CDN):
# curl -s -X POST "${BASE_URL}/v1/videos/generations" \
#   -H "Authorization: Bearer ${VIDEOTOKEN_API_KEY}" -H "Content-Type: application/json" \
#   -d '{"model":"seedance-2-5","resolution":"720p","ratio":"9:16","duration":5,"omni_reference_task_type":"edit","content":[{"type":"text","text":"Edit @视频1: change the jacket to a deep crimson wool coat, warm sunset lighting, keep camera motion unchanged"},{"type":"video_url","role":"reference_video","video_url":{"url":"https://cdn.example.com/source.mp4"}}]}'
# Video Extend (continue forward from the last frame of @视频1):
# curl -s -X POST "${BASE_URL}/v1/videos/generations" \
#   -H "Authorization: Bearer ${VIDEOTOKEN_API_KEY}" -H "Content-Type: application/json" \
#   -d '{"model":"seedance-2-5","resolution":"720p","ratio":"9:16","duration":4,"omni_reference_task_type":"extend","content":[{"type":"text","text":"Extend @视频1 forward: continue smoothly from its last frame as the camera slowly pulls back"},{"type":"video_url","role":"reference_video","video_url":{"url":"https://cdn.example.com/source.mp4"}}]}'

# 4. Seedance 2.5 Draft Mode (Stage 1: 480p draft — text or first_frame; Stage 2: promote draft_task)
# On seedance-2-5 (R2 CDN): promote to 1080p or 4k (omit ratio/duration/generate_audio)
# curl -s -X POST "${BASE_URL}/v1/videos/generations" \
#   -H "Authorization: Bearer ${VIDEOTOKEN_API_KEY}" -H "Content-Type: application/json" \
#   -d '{"model":"seedance-2-5","draft":true,"resolution":"480p","ratio":"16:9","duration":5,"content":[{"type":"text","text":"Aerial drone shot over a minimalist concrete cliffside villa at golden hour"}]}'
# Promote winning draft to 4K:
# curl -s -X POST "${BASE_URL}/v1/videos/generations" \
#   -H "Authorization: Bearer ${VIDEOTOKEN_API_KEY}" -H "Content-Type: application/json" \
#   -d '{"model":"seedance-2-5","resolution":"4k","content":[{"type":"draft_task","draft_task":{"id":"WINNING_DRAFT_TASK_ID"}}]}'
# On Official Ark v3 (doubao-seedance-2-5-260628): supports 720p, 1080p, or 4k promotion via POST /api/v3/contents/generations/tasks.

# 5. Official Ark v3 Token Seedance 2.5 (28% OFF BytePlus Intl list: $7.704/$4.608 per 1M tokens)
# Drop-in Volcengine Ark v3 schema -> Poll GET /api/v3/contents/generations/tasks/{id} (status: succeeded, ~24h Volcengine TOS URL)
# Also supports ratio: "adaptive", duration: -1, omni_reference_task_type: "edit"|"extend", and asset:// from POST /v1/assets.
curl -s -X POST "${BASE_URL}/api/v3/contents/generations/tasks" \
  -H "Authorization: Bearer ${VIDEOTOKEN_API_KEY}" \
  -H "Content-Type: application/json" \
  -H "Idempotency-Key: $(uuidgen)" \
  -d '{
    "model": "doubao-seedance-2-5-260628",
    "content": [
      {
        "type": "text",
        "text": "Slow 85mm macro dolly push-in on a faceted luxury perfume bottle resting on wet black basalt, warm golden caustic reflections, commercial lighting"
      }
    ],
    "resolution": "720p",
    "ratio": "16:9",
    "duration": 5,
    "generate_audio": true
  }'

# 6. Discounted Alibaba HappyWan / Wan 4.0 (50% OFF Alibaba Cloud Intl, 4-45s, 70 refs, R2 CDN) — 15s 720p ($0.05/s -> $0.75)
# DashScope Native contract: POST /api/v1/services/aigc/video-generation/video-synthesis -> Poll GET /api/v1/tasks/{task_id} (SUCCEEDED)
curl -s -X POST "${BASE_URL}/api/v1/services/aigc/video-generation/video-synthesis" \
  -H "Authorization: Bearer ${VIDEOTOKEN_API_KEY}" \
  -H "Content-Type: application/json" \
  -H "X-DashScope-Async: enable" \
  -H "Idempotency-Key: $(uuidgen)" \
  -d '{
    "model": "happywan",
    "input": {
      "prompt": "Multi-shot 15s Kyoto teahouse in warm evening rain: slow dolly through shoji doors, macro matcha whisking with steam, serene pull-back to courtyard lanterns, gentle shamisen and rain audio"
    },
    "parameters": {
      "resolution": "720p",
      "ratio": "16:9",
      "duration": 15,
      "audio": true
    }
  }'

# HappyWan Reference-Video Extend (bills output + input_video_duration; unused pre-hold auto-refunded):
# curl -s -X POST "${BASE_URL}/api/v1/services/aigc/video-generation/video-synthesis" \
#   -H "Authorization: Bearer ${VIDEOTOKEN_API_KEY}" -H "Content-Type: application/json" -H "X-DashScope-Async: enable" \
#   -d '{"model":"happywan","input":{"prompt":"Continue seamlessly from the final frame as the camera rises into lantern-lit snow","media":[{"type":"reference_video","url":"https://cdn.example.com/source.mp4"}]},"parameters":{"resolution":"720p","ratio":"auto","duration":8,"audio":true,"omni_reference_task_type":"extend"}}'

# 7. Discounted Alibaba Wan 3.0 (55% OFF Alibaba Cloud Intl, 480p-1080p, R2 CDN, 2-30s or -1 auto) — 5s 720p ($0.045/s -> ~$0.23)
# Standard contract: POST /v1/videos -> Poll GET /v1/videos/{id} (status: completed)
curl -s -X POST "${BASE_URL}/v1/videos" \
  -H "Authorization: Bearer ${VIDEOTOKEN_API_KEY}" \
  -H "Content-Type: application/json" \
  -H "Idempotency-Key: $(uuidgen)" \
  -d '{
    "model": "wan3.0-video",
    "prompt": "120fps macro slow motion of golden tonkotsu broth pouring into a ceramic ramen bowl, backlit steam, warm Tokyo bokeh",
    "resolution": "720p",
    "ratio": "9:16",
    "duration": 5,
    "generate_audio": true
  }'

# 8. Poll endpoints (match your submission protocol):
#   Native Recommended (/v1/videos/generations):            curl -s "${BASE_URL}/v1/tasks/TASK_ID" -H "Authorization: Bearer ${VIDEOTOKEN_API_KEY}"
#   Official Ark v3 (/api/v3/contents/generations/tasks):   curl -s "${BASE_URL}/api/v3/contents/generations/tasks/TASK_ID" -H "Authorization: Bearer ${VIDEOTOKEN_API_KEY}"
#   Standard (/v1/videos):                                  curl -s "${BASE_URL}/v1/videos/TASK_ID" -H "Authorization: Bearer ${VIDEOTOKEN_API_KEY}"
#   DashScope Native (HappyWan / Wan 4.0 & Wan 3.0):        curl -s "${BASE_URL}/api/v1/tasks/TASK_ID" -H "Authorization: Bearer ${VIDEOTOKEN_API_KEY}"
