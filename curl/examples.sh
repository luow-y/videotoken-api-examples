#!/usr/bin/env bash
# VideoToken AI Video API cURL Cookbook
# Live Pricing & Docs: https://video-token.cc/docs
set -euo pipefail

BASE_URL="${VIDEOTOKEN_BASE_URL:-https://video-token.cc}"

# 1. Fetch live published USD rates (no authentication required)
curl -s "${BASE_URL}/api/pricing" | head -c 500
echo ""

# 2. Generate a 5s 720p clip with Seedance 2.5 Value ($0.0818/s -> ~$0.41)
: "${VIDEOTOKEN_API_KEY:?Set VIDEOTOKEN_API_KEY first (https://video-token.cc/keys)}"
curl -s -X POST "${BASE_URL}/v1/videos" \
  -H "Authorization: Bearer ${VIDEOTOKEN_API_KEY}" \
  -H "Content-Type: application/json" \
  -H "Idempotency-Key: $(uuidgen)" \
  -d '{
    "model": "dreamina-seedance-2-5-cheap",
    "prompt": "Slow 85mm macro dolly push-in on a faceted luxury perfume bottle resting on wet black basalt, warm golden caustic reflections, commercial lighting",
    "resolution": "720p",
    "ratio": "16:9",
    "duration": 5,
    "generate_audio": true
  }'

# 3. Generate a 5s 720p vertical clip with Alibaba Wan 3.0 ($0.0409/s -> ~$0.20)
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

# 4. Poll task status & retrieve Cloudflare R2 MP4 URL
# curl -s "${BASE_URL}/v1/tasks/TASK_ID" -H "Authorization: Bearer ${VIDEOTOKEN_API_KEY}"
