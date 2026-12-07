# `videotoken` — Zero-Dependency Python SDK for Seedance 2.5 & Alibaba Wan 3.0

Official lightweight Python SDK for **[VideoToken (`video-token.cc`)](https://video-token.cc)** — a pay-as-you-go AI video generation API gateway offering:

- **ByteDance Seedance 2.5 & 2.5 Flash — 50% OFF official** (`$0.0352–$0.1156/s`, 480p–4K, 480p→4K Draft Mode, 30-image R2V, native video `edit` & `extend`)
- **Alibaba Wan 3.0 — 55% OFF official** (`$0.0225 / $0.045 / $0.09 per sec`, backed by our deep partnership with Alibaba Cloud; Prime 45% OFF)
- **Full discounts from `$1`** (zero monthly minimum, non-expiring balance, **unlimited concurrency**, 100% automatic failure refunds, Visa/Mastercard/Apple Pay/Google Pay/Alipay/WeChat Pay/USDT, commercial invoices, 24/7 support)
- **Zero third-party dependencies** — uses Python 3.9+ standard library only (`urllib.request`, `json`, `uuid`).

## Install

```bash
pip install videotoken
```

Or install straight from GitHub:

```bash
pip install "git+https://github.com/luow-y/videotoken-api-examples.git#subdirectory=python-sdk"
```

## Quickstart

### 1. Check Live USD Pricing (No API Key Required)

```python
from videotoken import VideoTokenClient

client = VideoTokenClient()
models = client.get_live_pricing()
print(f"Published models: {len(models)}")

est = client.estimate_cost("wan3.0-video", resolution="720p", duration=5)
print(est)
# {'model': 'wan3.0-video', 'resolution': '720p', 'duration': 5, 'rate_per_sec': 0.045, 'estimated_usd': 0.225}
```

### 2. Generate Video with Seedance 2.5 (50% OFF)

```python
import os
from videotoken import VideoTokenClient

client = VideoTokenClient(api_key=os.environ["VIDEOTOKEN_API_KEY"])

job = client.generate_seedance(
    prompt="Slow 85mm macro dolly push-in on a luxury perfume bottle on wet black basalt at golden hour",
    model="seedance-2-5",
    resolution="720p",
    ratio="16:9",
    duration=5,
    generate_audio=True,
)
done = client.wait_for_task(job["task_id"], protocol="generations")
print("Video URL:", done["video_url"])
```

### 3. Generate Video with Alibaba Wan 3.0 (55% OFF)

```python
job = client.generate_wan3(
    prompt="120fps macro slow motion of golden ramen broth pouring into a ceramic bowl, backlit steam",
    model="wan3.0-video",
    resolution="720p",
    ratio="9:16",
    duration=5,
    generate_audio=True,
)
done = client.wait_for_task(job["id"], protocol="videos")
print("Video URL:", done["video_url"])
```

### 4. Edit or Extend Existing Video (Seedance 2.5)

```python
job = client.edit_or_extend_seedance(
    prompt="Edit @视频1: change jacket to crimson wool coat and shift lighting to warm sunset",
    reference_video_url="https://cdn.example.com/clip.mp4",
    task_type="edit",  # or "extend"
    resolution="720p",
    duration=5,
)
done = client.wait_for_task(job["task_id"], protocol="generations")
print("Edited URL:", done["video_url"])
```

## CLI Usage

```bash
videotoken pricing
videotoken estimate wan3.0-video 720p 5
videotoken estimate seedance-2-5 720p 5
```

## Links

- Live Pricing Comparison (7 Models): https://video-token.cc/compare/ai-video-api-pricing-2026
- Seedance 2.5 Discounts: https://video-token.cc/compare/seedance-api-pricing
- Alibaba Wan 3.0 Discounts: https://video-token.cc/compare/wan-3-api-pricing
- Get API Keys (from `$1`): https://video-token.cc/keys
- API Documentation: https://video-token.cc/docs
