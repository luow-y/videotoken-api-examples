# VideoToken MCP Server (`videotoken-mcp-server`)

[![VideoToken MCP server](https://glama.ai/mcp/servers/luow-y/videotoken-api-examples/badges/score.svg)](https://glama.ai/mcp/servers/luow-y/videotoken-api-examples)

Zero-dependency **Model Context Protocol (MCP)** server connecting **Claude Desktop, Claude Code, Cursor, Windsurf, OpenClaw, and Antigravity** to **VideoToken** ([video-token.cc](https://video-token.cc)) — **Alibaba HappyWan (HappyHorse 1.0/1.1 · Wan 4.0, 50% OFF official from $1, 4–45s)**, ByteDance **Seedance 2.5 / Flash (50% OFF official from $1)**, and Alibaba **Wan 3.0 / Prime (55% / 45% OFF official from $1)**.

## Glama MCP Server Directory

View this server on [Glama MCP Servers](https://glama.ai/mcp/servers/luow-y/videotoken-api-examples) to:
- browse the server's available MCP tools and check its quality score
- test the server online using [MCP Inspector](https://glama.ai/mcp/inspector) before installing locally

## Available MCP Tools

| Tool | Auth Needed | What It Does |
| --- | :---: | --- |
| `get_live_pricing` | No | Fetches live published models and USD rates from `GET https://video-token.cc/api/pricing` |
| `estimate_video_cost` | No | Computes per-clip and batch USD cost + savings vs BytePlus / Alibaba Cloud Intl list |
| `generate_seedance_video` | Yes | Submits & polls `seedance-2-5` / `seedance-2-5-flash` (480p–4K, first/last frame, 480p Draft Mode → 1080p/4K) |
| `edit_or_extend_seedance_video` | Yes | Seedance 2.5 video editing (`"edit"`) and extension (`"extend"`) via `omni_reference_task_type` (per-sec or Ark v3) |
| `generate_wan3_video` | Yes | Submits & polls Alibaba `happywan` (Wan 4.0, 50% OFF, `$0.025–$0.10/s`, 4–45s), `wan3.0-video` (55% OFF, `$0.0225–$0.09/s`), or `wan3.0-video-prime` (45% OFF) with native audio |
| `check_video_task` | Yes | Polls any task ID across Seedance, Standard/Wan 3.0, or Official Ark v3 endpoints |

## Quick Setup (Claude Desktop / Cursor / Claude Code / Windsurf)

1. Create a pay-as-you-go API key at **[video-token.cc/keys](https://video-token.cc/keys)** (zero monthly minimum from `$1`, 100% auto-refund on failures).
2. Clone the repo (Node.js 18+, zero `npm install` needed):
   ```bash
   git clone https://github.com/luow-y/videotoken-api-examples.git
   ```
3. Add to your MCP client config (`claude_desktop_config.json`, `.cursor/mcp.json`, or Claude Code MCP settings):
   ```json
   {
     "mcpServers": {
       "videotoken": {
         "command": "node",
         "args": ["/ABS/PATH/TO/videotoken-api-examples/mcp-server/index.mjs"],
         "env": {
           "VIDEOTOKEN_API_KEY": "vt_live_your_key_here"
         }
       }
     }
   }
   ```
   *(Once published to npm, replace `command`/`args` with `"command": "npx", "args": ["-y", "videotoken-mcp-server"]`.)*

## Verify Locally

```bash
node mcp-server/test.mjs
```

Full integration guide: https://video-token.cc/blog/videotoken-mcp-server-comfyui-openclaw-ai-video-agents
