#!/usr/bin/env node
/**
 * VideoToken MCP Server (Model Context Protocol, JSON-RPC 2.0 over stdio)
 *
 * Zero runtime dependencies — requires Node.js 18+ (built-in fetch & crypto).
 * Exposes discounted Alibaba HappyWan / Wan 4.0 (50% OFF from $1, 4-45s, 70 refs),
 * ByteDance Seedance 2.5 / 2.5 Flash (50% OFF from $1), and Alibaba Wan 3.0 / Prime
 * (55% / 45% OFF from $1) to Claude Desktop, Claude Code, Cursor, Windsurf,
 * OpenClaw, Antigravity, and any MCP-compatible client.
 *
 * Environment variables:
 *   VIDEOTOKEN_API_KEY   Pay-as-you-go API key from https://video-token.cc/keys
 *                        (optional for get_live_pricing and estimate_video_cost)
 *   VIDEOTOKEN_BASE_URL  Optional override (default: https://video-token.cc)
 */

import { randomUUID } from 'node:crypto';
import readline from 'node:readline';

const SERVER_NAME = 'videotoken-mcp-server';
const SERVER_VERSION = '1.0.0';
const DEFAULT_BASE_URL = (process.env.VIDEOTOKEN_BASE_URL || 'https://video-token.cc').replace(/\/+$/, '');

// Fallback live USD rates (exact match to GET /api/pricing as of Dec 2026)
const FALLBACK_RATES = {
  'seedance-2-5': {
    no_video: { '480p': 0.05375, '720p': 0.11555, '1080p': 0.2843, '4k': 0.45685 },
    with_video: { '480p': 0.0643, '720p': 0.13825, '1080p': 0.3402, '4k': 0.56375 },
    official_no_video: { '480p': 0.1075, '720p': 0.2311, '1080p': 0.5686, '4k': 0.9137 },
    discount: '50% OFF official BytePlus list from $1',
  },
  'seedance-2-5-flash': {
    no_video: { '480p': 0.03515, '720p': 0.0756 },
    with_video: { '480p': 0.0432, '720p': 0.0929 },
    official_no_video: { '480p': 0.0703, '720p': 0.1512 },
    discount: '50% OFF official BytePlus Flash list from $1',
  },
  'happywan': {
    no_video: { '480p': 0.025, '720p': 0.05, '1080p': 0.10 },
    with_video: { '480p': 0.025, '720p': 0.05, '1080p': 0.10 },
    official_no_video: { '480p': 0.05, '720p': 0.10, '1080p': 0.20 },
    discount: '50% OFF official Alibaba Cloud Intl list from $1 (HappyWan / Wan 4.0, 4-45s)',
  },
  'wan3.0-video': {
    no_video: { '480p': 0.0225, '720p': 0.045, '1080p': 0.09 },
    with_video: { '480p': 0.0225, '720p': 0.045, '1080p': 0.09 },
    official_no_video: { '480p': 0.05, '720p': 0.10, '1080p': 0.20 },
    discount: '55% OFF official Alibaba Cloud Intl list from $1',
  },
  'wan3.0-video-prime': {
    no_video: { '480p': 0.0374, '720p': 0.077, '1080p': 0.154 },
    with_video: { '480p': 0.0374, '720p': 0.077, '1080p': 0.154 },
    official_no_video: { '480p': 0.068, '720p': 0.14, '1080p': 0.28 },
    discount: '45% OFF official Alibaba Cloud Intl Prime list from $1',
  },
};

const TOOLS = [
  {
    name: 'get_live_pricing',
    description:
      'Fetch real-time published video models and discounted USD rates directly from https://video-token.cc/api/pricing (no API key required). Covers Alibaba HappyWan / Wan 4.0 (50% OFF, 4-45s), Seedance 2.5 / Flash (50% OFF), Official Ark v3 Tokens (28% OFF), and Alibaba Wan 3.0 / Prime (55% / 45% OFF) from $1 with zero monthly minimum.',
    inputSchema: {
      type: 'object',
      properties: {
        model_filter: {
          type: 'string',
          description: 'Optional substring filter, e.g. "happywan", "seedance", "wan3", or "doubao".',
        },
      },
      additionalProperties: false,
    },
  },
  {
    name: 'estimate_video_cost',
    description:
      'Calculate exact USD generation cost and savings vs official BytePlus / Alibaba Cloud International list prices for Alibaba HappyWan (Wan 4.0), Seedance 2.5, Seedance 2.5 Flash, Alibaba Wan 3.0, or Wan 3.0 Prime (no API key required).',
    inputSchema: {
      type: 'object',
      properties: {
        model: {
          type: 'string',
          enum: ['happywan', 'seedance-2-5', 'seedance-2-5-flash', 'wan3.0-video', 'wan3.0-video-prime'],
          description: 'Model ID to price.',
        },
        resolution: {
          type: 'string',
          enum: ['480p', '720p', '1080p', '4k'],
          description: 'Target video resolution.',
        },
        duration_seconds: {
          type: 'number',
          minimum: 2,
          maximum: 45,
          description: 'Clip length in seconds (4-45 for HappyWan/Wan 4.0, 4-30 for Seedance, 2-30 for Wan 3.0).',
        },
        clip_count: {
          type: 'integer',
          minimum: 1,
          default: 1,
          description: 'Number of clips to price (e.g., 1000 for monthly batch estimate).',
        },
        has_reference_video: {
          type: 'boolean',
          default: false,
          description: 'Set true for Seedance 2.5 video edit/extend/reference_video tasks.',
        },
      },
      required: ['model', 'resolution', 'duration_seconds'],
      additionalProperties: false,
    },
  },
  {
    name: 'generate_seedance_video',
    description:
      'Generate an AI video with ByteDance Seedance 2.5 or Seedance 2.5 Flash via VideoToken (50% OFF official USD list from $1, 100% auto-refund on failure). Supports text-to-video, first_frame/last_frame image-to-video, and 480p Draft Mode -> 1080p/4K promotion.',
    inputSchema: {
      type: 'object',
      properties: {
        prompt: {
          type: 'string',
          description: 'Detailed cinematic video prompt (optional when promoting draft_task_id).',
        },
        model: {
          type: 'string',
          enum: ['seedance-2-5', 'seedance-2-5-flash', 'seedance-2-0'],
          default: 'seedance-2-5',
          description: 'Recommended per-second Seedance model ID.',
        },
        resolution: {
          type: 'string',
          enum: ['480p', '720p', '1080p', '4k'],
          default: '720p',
          description: 'Output resolution (seedance-2-5-flash supports 480p and 720p).',
        },
        ratio: {
          type: 'string',
          enum: ['16:9', '9:16', '1:1', '4:3', '3:4', '21:9'],
          default: '16:9',
          description: 'Aspect ratio (omit when promoting draft_task_id).',
        },
        duration: {
          type: 'integer',
          minimum: 4,
          maximum: 30,
          default: 5,
          description: 'Video duration in seconds (4-30; omit when promoting draft_task_id).',
        },
        generate_audio: {
          type: 'boolean',
          default: true,
          description: 'Generate native synchronized audio.',
        },
        first_frame_url: {
          type: 'string',
          description: 'Optional public HTTPS image URL for first_frame (Base64 data URLs are not supported).',
        },
        last_frame_url: {
          type: 'string',
          description: 'Optional public HTTPS image URL for last_frame.',
        },
        draft: {
          type: 'boolean',
          default: false,
          description: 'Set true with resolution="480p" on seedance-2-5 to render a low-cost Draft preview ($0.0538/s).',
        },
        draft_task_id: {
          type: 'string',
          description: 'Existing 480p draft task ID to promote deterministically to 1080p or 4k on seedance-2-5.',
        },
        wait_for_completion: {
          type: 'boolean',
          default: true,
          description: 'If true, polls until the video finishes (up to max_wait_seconds) and returns video_url. If false, returns task_id immediately.',
        },
        max_wait_seconds: {
          type: 'integer',
          minimum: 15,
          maximum: 600,
          default: 300,
          description: 'Maximum polling duration in seconds when wait_for_completion is true.',
        },
      },
      additionalProperties: false,
    },
  },
  {
    name: 'edit_or_extend_seedance_video',
    description:
      'Edit an existing video (wardrobe, lighting, background) or extend it smoothly from its final frame using ByteDance Seedance 2.5 omni_reference_task_type ("edit" or "extend") at 50% OFF official rates.',
    inputSchema: {
      type: 'object',
      properties: {
        task_type: {
          type: 'string',
          enum: ['edit', 'extend'],
          description: '"edit" modifies @视频1 while preserving camera motion; "extend" continues forward from the final frame of @视频1.',
        },
        reference_video_url: {
          type: 'string',
          description: 'Publicly reachable HTTPS MP4 URL of the source clip (Base64 data URLs rejected).',
        },
        prompt: {
          type: 'string',
          description: 'Edit or extension instruction referencing @视频1 (automatically prefixed if omitted).',
        },
        model: {
          type: 'string',
          enum: ['seedance-2-5', 'seedance-2-5-flash', 'doubao-seedance-2-5-260628'],
          default: 'seedance-2-5',
          description: 'Use seedance-2-5 / flash (50% OFF per-sec) or doubao-seedance-2-5-260628 (28% OFF Ark v3, supports duration=-1 & ratio="adaptive").',
        },
        resolution: {
          type: 'string',
          enum: ['480p', '720p', '1080p', '4k'],
          default: '720p',
        },
        ratio: {
          type: 'string',
          enum: ['adaptive', '16:9', '9:16', '1:1', '4:3', '3:4', '21:9'],
          default: 'adaptive',
        },
        duration: {
          type: 'integer',
          minimum: -1,
          maximum: 30,
          default: 5,
          description: '4-30s on seedance-2-5*; -1 auto-match supported on doubao-seedance-2-5-260628.',
        },
        generate_audio: {
          type: 'boolean',
          default: true,
        },
        wait_for_completion: {
          type: 'boolean',
          default: true,
        },
        max_wait_seconds: {
          type: 'integer',
          minimum: 15,
          maximum: 600,
          default: 300,
        },
      },
      required: ['task_type', 'reference_video_url', 'prompt'],
      additionalProperties: false,
    },
  },
  {
    name: 'generate_wan3_video',
    description:
      'Generate an AI video with Alibaba HappyWan / Wan 4.0 (50% OFF: $0.025/$0.05/$0.10/s, 4-45s), Alibaba Wan 3.0 (55% OFF: $0.0225/$0.045/$0.09/s, 2-30s), or Wan 3.0 Prime (45% OFF: $0.0374/$0.077/$0.154/s) with native synchronized audio and optional reference_video editing/extension.',
    inputSchema: {
      type: 'object',
      properties: {
        prompt: {
          type: 'string',
          description: 'Detailed prompt describing subject, motion, cinematography, and audio.',
        },
        model: {
          type: 'string',
          enum: ['happywan', 'wan3.0-video', 'wan3.0-video-prime'],
          default: 'wan3.0-video',
          description: 'happywan (Wan 4.0, 50% OFF, 4-45s), wan3.0-video (55% OFF, 2-30s), or wan3.0-video-prime (45% OFF).',
        },
        resolution: {
          type: 'string',
          enum: ['480p', '720p', '1080p'],
          default: '720p',
        },
        ratio: {
          type: 'string',
          enum: ['16:9', '9:16', '1:1', '4:3', '3:4'],
          default: '9:16',
        },
        duration: {
          type: 'integer',
          minimum: -1,
          maximum: 45,
          default: 5,
          description: '4-45 seconds for happywan (Wan 4.0); 2-30 seconds (or -1 auto) for wan3.0-video*.',
        },
        generate_audio: {
          type: 'boolean',
          default: true,
        },
        reference_video_url: {
          type: 'string',
          description: 'Optional public HTTPS MP4 URL for prompt-driven Wan 3.0 editing/extension (input + output <= 30s).',
        },
        first_frame_url: {
          type: 'string',
          description: 'Optional public HTTPS image URL for image-to-video.',
        },
        wait_for_completion: {
          type: 'boolean',
          default: true,
        },
        max_wait_seconds: {
          type: 'integer',
          minimum: 15,
          maximum: 600,
          default: 300,
        },
      },
      required: ['prompt'],
      additionalProperties: false,
    },
  },
  {
    name: 'check_video_task',
    description:
      'Poll the live status and retrieve the finished video_url for any previously submitted VideoToken task across Seedance (/v1/tasks/{id}), Wan 3.0 Standard (/v1/videos/{id}), or Official Ark v3 (/api/v3/contents/generations/tasks/{id}).',
    inputSchema: {
      type: 'object',
      properties: {
        task_id: {
          type: 'string',
          description: 'Task ID returned by a prior generation tool call.',
        },
        protocol: {
          type: 'string',
          enum: ['seedance', 'standard', 'ark'],
          default: 'seedance',
          description: '"seedance" for seedance-2-5*, "standard" for wan3.0-video*, "ark" for doubao-seedance-*.',
        },
      },
      required: ['task_id'],
      additionalProperties: false,
    },
  },
];

const RESOURCES = [
  {
    uri: 'videotoken://pricing',
    name: 'VideoToken Live USD Pricing Catalog',
    description: 'Real-time unauthenticated pricing JSON from https://video-token.cc/api/pricing',
    mimeType: 'application/json',
  },
];

function requireApiKey() {
  const key = (process.env.VIDEOTOKEN_API_KEY || '').trim();
  if (!key) {
    throw new Error(
      'Missing VIDEOTOKEN_API_KEY environment variable. Create an instant pay-as-you-go API key (zero minimum from $1) at https://video-token.cc/keys and set VIDEOTOKEN_API_KEY in your MCP server env config.'
    );
  }
  return key;
}

function assertPublicUrl(value, fieldName) {
  if (!value) return;
  if (/^data:/i.test(value.trim())) {
    throw new Error(
      `${fieldName} cannot be an inline Base64 data URI (gateway rejects Base64 with HTTP 400 base64_media_unsupported). Upload the file to public HTTPS storage and pass its direct http:// or https:// URL.`
    );
  }
  if (!/^https?:\/\//i.test(value.trim())) {
    throw new Error(`${fieldName} must be a direct public http:// or https:// URL.`);
  }
}

async function fetchJson(url, options = {}) {
  const controller = new AbortController();
  const timer = setTimeout(() => controller.abort(), options.timeoutMs || 30000);
  try {
    const res = await fetch(url, {
      ...options,
      signal: controller.signal,
    });
    const text = await res.text();
    let data;
    try {
      data = text ? JSON.parse(text) : {};
    } catch {
      data = { raw: text };
    }
    if (!res.ok) {
      throw new Error(`HTTP ${res.status} from ${url}: ${typeof data === 'object' ? JSON.stringify(data) : text}`);
    }
    return data;
  } finally {
    clearTimeout(timer);
  }
}

function sleep(ms) {
  return new Promise((resolve) => setTimeout(resolve, ms));
}

function extractVideoUrl(data) {
  return (
    data?.video_url ||
    data?.content?.video_url ||
    data?.output?.video_url ||
    data?.url ||
    null
  );
}

async function pollUntilDone({ pollUrl, apiKey, doneStatuses, failStatuses, maxWaitSeconds }) {
  const deadline = Date.now() + maxWaitSeconds * 1000;
  let last = null;
  while (Date.now() < deadline) {
    last = await fetchJson(pollUrl, {
      method: 'GET',
      headers: { Authorization: `Bearer ${apiKey}` },
      timeoutMs: 20000,
    });
    const status = String(last?.status || last?.output?.task_status || '').toLowerCase();
    if (doneStatuses.includes(status)) {
      return {
        completed: true,
        status,
        video_url: extractVideoUrl(last),
        raw: last,
      };
    }
    if (failStatuses.includes(status)) {
      throw new Error(
        `Video task ended with status="${status}" (100% of reserved USD balance is automatically refunded): ${JSON.stringify(last)}`
      );
    }
    await sleep(5000);
  }
  return {
    completed: false,
    timed_out: true,
    note: `Still processing after ${maxWaitSeconds}s. Call check_video_task later to retrieve video_url.`,
    raw: last,
  };
}

async function handleToolCall(name, args = {}) {
  switch (name) {
    case 'get_live_pricing': {
      const data = await fetchJson(`${DEFAULT_BASE_URL}/api/pricing`, { method: 'GET', timeoutMs: 20000 });
      const items = Array.isArray(data.data) ? data.data : Array.isArray(data.models) ? data.models : [];
      const filter = (args.model_filter || '').trim().toLowerCase();
      if (filter) {
        const filtered = items.filter((m) =>
          JSON.stringify(m).toLowerCase().includes(filter)
        );
        return {
          source: `${DEFAULT_BASE_URL}/api/pricing`,
          filter,
          matched_count: filtered.length,
          models: filtered,
        };
      }
      return {
        source: `${DEFAULT_BASE_URL}/api/pricing`,
        total_models: items.length,
        models: items,
      };
    }

    case 'estimate_video_cost': {
      const { model, resolution, duration_seconds, clip_count = 1, has_reference_video = false } = args;
      const spec = FALLBACK_RATES[model];
      if (!spec) throw new Error(`Unsupported model: ${model}`);
      const table = has_reference_video ? spec.with_video : spec.no_video;
      const rate = table[resolution];
      if (!rate) {
        throw new Error(
          `Resolution "${resolution}" is not available on "${model}". Supported: ${Object.keys(table).join(', ')}`
        );
      }
      const perClip = Number((rate * duration_seconds).toFixed(4));
      const total = Number((perClip * clip_count).toFixed(2));
      const officialRate = spec.official_no_video[resolution];
      const officialTotal = officialRate ? Number((officialRate * duration_seconds * clip_count).toFixed(2)) : null;
      return {
        model,
        resolution,
        duration_seconds,
        clip_count,
        has_reference_video,
        discount_summary: spec.discount,
        rate_usd_per_second: rate,
        estimated_usd_per_clip: perClip,
        estimated_total_usd: total,
        official_list_total_usd_reference: has_reference_video ? undefined : officialTotal,
        estimated_savings_usd:
          !has_reference_video && officialTotal !== null ? Number((officialTotal - total).toFixed(2)) : undefined,
        live_pricing_url: `${DEFAULT_BASE_URL}/api/pricing`,
      };
    }

    case 'generate_seedance_video': {
      const apiKey = requireApiKey();
      const model = args.model || 'seedance-2-5';
      const resolution = args.resolution || '720p';
      const wait = args.wait_for_completion !== false;
      const maxWait = args.max_wait_seconds || 300;

      assertPublicUrl(args.first_frame_url, 'first_frame_url');
      assertPublicUrl(args.last_frame_url, 'last_frame_url');

      let payload;
      if (args.draft_task_id) {
        if (model !== 'seedance-2-5') {
          throw new Error('Draft promotion on per-second Recommended line requires model="seedance-2-5" and resolution="1080p" or "4k".');
        }
        if (resolution !== '1080p' && resolution !== '4k') {
          throw new Error('On seedance-2-5, draft_task promotion supports resolution="1080p" or "4k" (720p is rejected by upstream).');
        }
        payload = {
          model,
          resolution,
          generate_audio: args.generate_audio !== false,
          content: [{ type: 'draft_task', draft_task: { id: args.draft_task_id } }],
        };
      } else {
        if (!args.prompt || !args.prompt.trim()) {
          throw new Error('prompt is required unless draft_task_id is provided.');
        }
        const content = [{ type: 'text', text: args.prompt.trim() }];
        if (args.first_frame_url) {
          content.push({ type: 'image_url', role: 'first_frame', image_url: { url: args.first_frame_url.trim() } });
        }
        if (args.last_frame_url) {
          content.push({ type: 'image_url', role: 'last_frame', image_url: { url: args.last_frame_url.trim() } });
        }
        payload = {
          model,
          resolution: args.draft ? '480p' : resolution,
          ratio: args.ratio || '16:9',
          duration: args.duration ?? 5,
          generate_audio: args.generate_audio !== false,
          ...(args.draft ? { draft: true } : {}),
          content,
        };
      }

      const submit = await fetchJson(`${DEFAULT_BASE_URL}/v1/videos/generations`, {
        method: 'POST',
        headers: {
          Authorization: `Bearer ${apiKey}`,
          'Content-Type': 'application/json',
          'Idempotency-Key': randomUUID(),
        },
        body: JSON.stringify(payload),
        timeoutMs: 30000,
      });

      const taskId = submit.task_id || submit.id;
      if (!wait) {
        return { task_id: taskId, protocol: 'seedance', submitted: submit };
      }
      const result = await pollUntilDone({
        pollUrl: `${DEFAULT_BASE_URL}/v1/tasks/${encodeURIComponent(taskId)}`,
        apiKey,
        doneStatuses: ['succeeded'],
        failStatuses: ['failed', 'cancelled', 'expired'],
        maxWaitSeconds: maxWait,
      });
      return { task_id: taskId, protocol: 'seedance', model, ...result };
    }

    case 'edit_or_extend_seedance_video': {
      const apiKey = requireApiKey();
      assertPublicUrl(args.reference_video_url, 'reference_video_url');
      const model = args.model || 'seedance-2-5';
      const isArk = model.startsWith('doubao-seedance-');
      const wait = args.wait_for_completion !== false;
      const maxWait = args.max_wait_seconds || 300;
      const promptText = args.prompt.includes('@视频1')
        ? args.prompt.trim()
        : `${args.task_type === 'edit' ? 'Edit' : 'Extend'} @视频1: ${args.prompt.trim()}`;

      if (!isArk && args.duration === -1) {
        throw new Error('duration: -1 is supported on model="doubao-seedance-2-5-260628" (Ark v3). On seedance-2-5*, pass an explicit integer duration between 4 and 30.');
      }

      const payload = {
        model,
        resolution: args.resolution || '720p',
        ratio: args.ratio || 'adaptive',
        duration: args.duration ?? 5,
        generate_audio: args.generate_audio !== false,
        omni_reference_task_type: args.task_type,
        content: [
          { type: 'text', text: promptText },
          { type: 'video_url', role: 'reference_video', video_url: { url: args.reference_video_url.trim() } },
        ],
      };

      const submitUrl = isArk
        ? `${DEFAULT_BASE_URL}/api/v3/contents/generations/tasks`
        : `${DEFAULT_BASE_URL}/v1/videos/generations`;

      const submit = await fetchJson(submitUrl, {
        method: 'POST',
        headers: {
          Authorization: `Bearer ${apiKey}`,
          'Content-Type': 'application/json',
          'Idempotency-Key': randomUUID(),
        },
        body: JSON.stringify(payload),
        timeoutMs: 30000,
      });

      const taskId = isArk ? submit.id : submit.task_id || submit.id;
      const protocol = isArk ? 'ark' : 'seedance';
      if (!wait) {
        return { task_id: taskId, protocol, model, task_type: args.task_type, submitted: submit };
      }

      const pollUrl = isArk
        ? `${DEFAULT_BASE_URL}/api/v3/contents/generations/tasks/${encodeURIComponent(taskId)}`
        : `${DEFAULT_BASE_URL}/v1/tasks/${encodeURIComponent(taskId)}`;

      const result = await pollUntilDone({
        pollUrl,
        apiKey,
        doneStatuses: ['succeeded'],
        failStatuses: ['failed', 'cancelled', 'expired'],
        maxWaitSeconds: maxWait,
      });
      return { task_id: taskId, protocol, model, task_type: args.task_type, ...result };
    }

    case 'generate_wan3_video': {
      const apiKey = requireApiKey();
      assertPublicUrl(args.reference_video_url, 'reference_video_url');
      assertPublicUrl(args.first_frame_url, 'first_frame_url');

      const model = args.model || 'wan3.0-video';
      const wait = args.wait_for_completion !== false;
      const maxWait = args.max_wait_seconds || 300;

      const media = [];
      if (args.first_frame_url) media.push({ type: 'first_frame', url: args.first_frame_url.trim() });
      if (args.reference_video_url) media.push({ type: 'reference_video', url: args.reference_video_url.trim() });

      const payload = {
        model,
        prompt: args.prompt.trim(),
        resolution: args.resolution || '720p',
        ratio: args.ratio || '9:16',
        duration: args.duration ?? 5,
        generate_audio: args.generate_audio !== false,
        ...(media.length > 0 ? { media } : {}),
      };

      const submit = await fetchJson(`${DEFAULT_BASE_URL}/v1/videos`, {
        method: 'POST',
        headers: {
          Authorization: `Bearer ${apiKey}`,
          'Content-Type': 'application/json',
          'Idempotency-Key': randomUUID(),
        },
        body: JSON.stringify(payload),
        timeoutMs: 30000,
      });

      const taskId = submit.id || submit.task_id;
      if (!wait) {
        return { task_id: taskId, protocol: 'standard', model, submitted: submit };
      }

      const result = await pollUntilDone({
        pollUrl: `${DEFAULT_BASE_URL}/v1/videos/${encodeURIComponent(taskId)}`,
        apiKey,
        doneStatuses: ['completed', 'succeeded'],
        failStatuses: ['failed', 'cancelled', 'expired'],
        maxWaitSeconds: maxWait,
      });
      return { task_id: taskId, protocol: 'standard', model, ...result };
    }

    case 'check_video_task': {
      const apiKey = requireApiKey();
      const protocol = args.protocol || 'seedance';
      const id = encodeURIComponent(args.task_id);
      const pollUrl =
        protocol === 'standard'
          ? `${DEFAULT_BASE_URL}/v1/videos/${id}`
          : protocol === 'ark'
            ? `${DEFAULT_BASE_URL}/api/v3/contents/generations/tasks/${id}`
            : `${DEFAULT_BASE_URL}/v1/tasks/${id}`;

      const data = await fetchJson(pollUrl, {
        method: 'GET',
        headers: { Authorization: `Bearer ${apiKey}` },
        timeoutMs: 20000,
      });
      return {
        task_id: args.task_id,
        protocol,
        status: data?.status || data?.output?.task_status,
        video_url: extractVideoUrl(data),
        raw: data,
      };
    }

    default:
      throw new Error(`Unknown tool: ${name}`);
  }
}

function writeMessage(msg) {
  process.stdout.write(`${JSON.stringify(msg)}\n`);
}

async function handleRequest(msg) {
  if (!msg || typeof msg !== 'object') return;
  const { id, method, params } = msg;

  // Notifications have no id and require no response
  if (id === undefined || id === null) {
    return;
  }

  try {
    if (method === 'initialize') {
      const clientVersion = params?.protocolVersion || '2024-11-05';
      writeMessage({
        jsonrpc: '2.0',
        id,
        result: {
          protocolVersion: clientVersion,
          capabilities: {
            tools: {},
            resources: {},
          },
          serverInfo: {
            name: SERVER_NAME,
            version: SERVER_VERSION,
          },
        },
      });
      return;
    }

    if (method === 'ping') {
      writeMessage({ jsonrpc: '2.0', id, result: {} });
      return;
    }

    if (method === 'tools/list') {
      writeMessage({ jsonrpc: '2.0', id, result: { tools: TOOLS } });
      return;
    }

    if (method === 'tools/call') {
      const toolName = params?.name;
      const toolArgs = params?.arguments || {};
      try {
        const result = await handleToolCall(toolName, toolArgs);
        writeMessage({
          jsonrpc: '2.0',
          id,
          result: {
            content: [{ type: 'text', text: JSON.stringify(result, null, 2) }],
          },
        });
      } catch (err) {
        writeMessage({
          jsonrpc: '2.0',
          id,
          result: {
            isError: true,
            content: [{ type: 'text', text: String(err?.message || err) }],
          },
        });
      }
      return;
    }

    if (method === 'resources/list') {
      writeMessage({ jsonrpc: '2.0', id, result: { resources: RESOURCES } });
      return;
    }

    if (method === 'resources/read') {
      const uri = params?.uri;
      if (uri !== 'videotoken://pricing') {
        writeMessage({
          jsonrpc: '2.0',
          id,
          error: { code: -32602, message: `Unknown resource URI: ${uri}` },
        });
        return;
      }
      const data = await fetchJson(`${DEFAULT_BASE_URL}/api/pricing`, { method: 'GET', timeoutMs: 20000 });
      writeMessage({
        jsonrpc: '2.0',
        id,
        result: {
          contents: [
            {
              uri,
              mimeType: 'application/json',
              text: JSON.stringify(data, null, 2),
            },
          ],
        },
      });
      return;
    }

    writeMessage({
      jsonrpc: '2.0',
      id,
      error: { code: -32601, message: `Method not found: ${method}` },
    });
  } catch (err) {
    writeMessage({
      jsonrpc: '2.0',
      id,
      error: { code: -32603, message: String(err?.message || err) },
    });
  }
}

const rl = readline.createInterface({
  input: process.stdin,
  crlfDelay: Infinity,
});

rl.on('line', (line) => {
  const trimmed = line.trim();
  if (!trimmed || trimmed.startsWith('Content-Length:') || trimmed.startsWith('Content-Type:')) {
    return;
  }
  try {
    const parsed = JSON.parse(trimmed);
    void handleRequest(parsed);
  } catch (err) {
    process.stderr.write(`[${SERVER_NAME}] Failed to parse JSON line: ${err.message}\n`);
  }
});
