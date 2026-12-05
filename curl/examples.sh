#!/usr/bin/env bash
# VideoToken AI Video API cURL Cookbook
# Live Pricing & Docs: https://video-token.cc/docs
set -euo pipefail

BASE_URL="${VIDEOTOKEN_BASE_URL:-https://video-token.cc}"

# 1. Fetch live published USD rates (no authentication required)
curl -s "${BASE_URL}/api/pricing" | jq '.data[] | {id: .model_name, category: .category, prices: [.prices[] | select(.currency=="USD") | {spec: .spec_key, rate: .rate, meter: .meter}]}' | head -n 40

: "${VIDEOTOKEN_API_KEY:?Set VIDEOTOKEN_API_KEY first (https://video-token.cc/keys)}"

# 2. Official Recommended Seedance 2.5 (480p-4K, R2 CDN, Draft Mode, ~56% off BytePlus) — 5s 720p ($0.1023/s -> ~$0.51)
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

# 3. Seedance 2.5 Draft Mode (Stage 1: 480p draft at $0.0677/s; Stage 2: promote draft_task to 1080p/4k)
# curl -s -X POST "${BASE_URL}/v1/videos/generations" \
#   -H "Authorization: Bearer ${VIDEOTOKEN_API_KEY}" -H "Content-Type: application/json" \
#   -d '{"model":"seedance-2-5","draft":true,"resolution":"480p","ratio":"16:9","duration":5,"content":[{"type":"text","text":"Aerial drone shot over a minimalist concrete cliffside villa at golden hour"}]}'
# Promote winning draft:
# curl -s -X POST "${BASE_URL}/v1/videos/generations" \
#   -H "Authorization: Bearer ${VIDEOTOKEN_API_KEY}" -H "Content-Type: application/json" \
#   -d '{"model":"seedance-2-5","resolution":"4k","content":[{"type":"draft_task","draft_task":{"id":"WINNING_DRAFT_TASK_ID"}}]}'

# 4. Official Ark v3 Token Seedance 2.5 (28% OFF BytePlus Intl list: $7.704/$4.608 per 1M tokens)
# Drop-in Volcengine Ark v3 schema -> Poll GET /api/v3/contents/generations/tasks/{id} (status: succeeded)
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

# 5. Discounted Alibaba Wan 3.0 (59% OFF Alibaba Cloud Intl, 480p-1080p, R2 CDN, 2-30s or -1 auto) — 5s 720p ($0.041/s -> ~$0.21)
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

# 6. Poll endpoints (match your submission protocol):
#   Native Recommended (/v1/videos/generations):            curl -s "${BASE_URL}/v1/tasks/TASK_ID" -H "Authorization: Bearer ${VIDEOTOKEN_API_KEY}"
#   Official Ark v3 (/api/v3/contents/generations/tasks):   curl -s "${BASE_URL}/api/v3/contents/generations/tasks/TASK_ID" -H "Authorization: Bearer ${VIDEOTOKEN_API_KEY}"
#   Standard (/v1/videos):                                  curl -s "${BASE_URL}/v1/videos/TASK_ID" -H "Authorization: Bearer ${VIDEOTOKEN_API_KEY}"
#   DashScope Native (Wan 3.0):                             curl -s "${BASE_URL}/api/v1/tasks/TASK_ID" -H "Authorization: Bearer ${VIDEOTOKEN_API_KEY}"
