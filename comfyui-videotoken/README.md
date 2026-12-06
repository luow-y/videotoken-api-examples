# ComfyUI-VideoToken (Seedance 2.5 & Alibaba Wan 3.0 Cloud Nodes)

Run **ByteDance Seedance 2.5 / Flash (50% OFF official from $1, up to native 4K, Draft Mode, Edit & Extend)** and **Alibaba Wan 3.0 / Prime (55% / 45% OFF official from $1)** directly inside **ComfyUI** — zero local GPU VRAM requirements and 100% automatic refunds on failed jobs.

## Included ComfyUI Nodes

| Node Name | Model & Discount (From $1) | Highlights |
| --- | --- | --- |
| **VideoToken: Seedance 2.5 / Flash (50% OFF)** | `seedance-2-5` (`$0.0538–$0.4569/s`), `seedance-2-5-flash` (`$0.0352–$0.0756/s`) | 480p–4K, `first_frame_url`/`last_frame_url`, 480p Draft Mode → 1080p/4K promotion, synced audio |
| **VideoToken: Seedance 2.5 Video Edit / Extend** | `seedance-2-5*` (50% OFF) & `doubao-seedance-2-5-260628` (28% OFF Ark v3) | `omni_reference_task_type: "edit" | "extend"` on `@视频1`, auto-downloads MP4 to `output/videotoken/` |
| **VideoToken: Alibaba Wan 3.0 / Prime (55% OFF)** | `wan3.0-video` (`$0.0225/$0.045/$0.09/s`), `wan3.0-video-prime` (45% OFF) | 2–30s or `-1` auto duration with native audio, prompt-driven edit/extend via `reference_video_url` |
| **VideoToken: Live USD Pricing (No Auth)** | Live catalog (`GET /api/pricing`) | Inspect active models & live rates right on the ComfyUI canvas |

## Installation

Copy or clone `comfyui-videotoken` into your ComfyUI `custom_nodes` directory:

```bash
cd ComfyUI/custom_nodes
git clone --depth 1 https://github.com/luow-y/videotoken-api-examples.git _vt_tmp
mv _vt_tmp/comfyui-videotoken ./ComfyUI-VideoToken
rm -rf _vt_tmp
pip install -r ComfyUI-VideoToken/requirements.txt
```

Then restart ComfyUI, create a pay-as-you-go API key at **[video-token.cc/keys](https://video-token.cc/keys)**, and set `VIDEOTOKEN_API_KEY` in your environment (or paste it into the node's optional `api_key` field).

## Verify Locally (No GPU Needed)

```bash
python3 comfyui-videotoken/test_nodes.py
```

Full setup guide: https://video-token.cc/blog/videotoken-mcp-server-comfyui-openclaw-ai-video-agents
