#!/usr/bin/env node
/**
 * Zero-dependency Node.js 20+ example for VideoToken AI Video API.
 * Automatically picks the matching protocol for Official Recommended Seedance 2.5
 * (`POST /v1/videos/generations` -> `GET /v1/tasks/{task_id}`) vs Value Seedance &
 * Alibaba Wan 3.0 (`POST /v1/videos` -> `GET /v1/videos/{id}`).
 *
 * Usage:
 *   export VIDEOTOKEN_API_KEY="vt_live_..."
 *   node node/generate_video.mjs --model seedance-2-5 --resolution 720p --duration 5
 *   node node/generate_video.mjs --model dreamina-seedance-2-5-cheap --resolution 720p --duration 5
 *   node node/generate_video.mjs --model wan3.0-video --resolution 720p --duration 5
 */

import crypto from "node:crypto";
import fs from "node:fs/promises";

const BASE_URL = (process.env.VIDEOTOKEN_BASE_URL || "https://video-token.cc").replace(/\/$/, "");
const API_KEY = (process.env.VIDEOTOKEN_API_KEY || "").trim();

function arg(name, fallback) {
  const i = process.argv.indexOf("--" + name);
  return i >= 0 && process.argv[i + 1] ? process.argv[i + 1] : fallback;
}

if (!API_KEY) {
  console.error("Set VIDEOTOKEN_API_KEY first (create one at https://video-token.cc/keys)");
  process.exit(1);
}

const model = arg("model", "seedance-2-5");
const resolution = arg("resolution", "720p");
const ratio = arg("ratio", "16:9");
const duration = Number(arg("duration", "5"));
const prompt = arg(
  "prompt",
  "Orbital shuttle approaching a sunlit space station above Earth, smooth 35mm anamorphic cinema lens movement, photorealistic lighting."
);
const outFile = arg("out", `${model.replace(/[^a-z0-9_-]/gi, "_")}.mp4`);

const useNativeRecommended = /^seedance-2-[05]/.test(model);
const submitUrl = useNativeRecommended
  ? `${BASE_URL}/v1/videos/generations`
  : `${BASE_URL}/v1/videos`;
const body = useNativeRecommended
  ? {
      model,
      content: [{ type: "text", text: prompt }],
      resolution,
      ratio,
      duration,
      generate_audio: true,
    }
  : {
      model,
      prompt,
      resolution,
      ratio,
      duration,
      generate_audio: true,
    };

const createRes = await fetch(submitUrl, {
  method: "POST",
  headers: {
    Authorization: `Bearer ${API_KEY}`,
    "Content-Type": "application/json",
    "Idempotency-Key": crypto.randomUUID(),
  },
  body: JSON.stringify(body),
});

const created = await createRes.json();
if (!createRes.ok) {
  throw new Error(`Submission failed (${createRes.status}): ${JSON.stringify(created)}`);
}

const taskId = useNativeRecommended ? created.task_id : created.id;
const pollUrl = useNativeRecommended
  ? `${BASE_URL}/v1/tasks/${taskId}`
  : `${BASE_URL}/v1/videos/${taskId}`;
const doneStatus = useNativeRecommended ? "succeeded" : "completed";

console.log(`Submitted task ${taskId} via ${submitUrl} (${model}, ${resolution}, ${duration}s)`);

for (let i = 0; i < 120; i++) {
  await new Promise((r) => setTimeout(r, 5000));
  const pollRes = await fetch(pollUrl, {
    headers: { Authorization: `Bearer ${API_KEY}` },
  });
  const task = await pollRes.json();
  console.log(`  status=${task.status} progress=${task.progress ?? ""}`);
  if (task.status === doneStatus) {
    const videoUrl = task.video_url || task.output?.video_url;
    console.log(`Ready: ${videoUrl}`);
    const bin = await fetch(videoUrl).then((r) => r.arrayBuffer());
    await fs.writeFile(outFile, Buffer.from(bin));
    console.log(`Saved to ${outFile}`);
    process.exit(0);
  }
  if (["failed", "cancelled", "expired"].includes(task.status)) {
    throw new Error(`Task ended with ${task.status} (100% auto-refunded): ${JSON.stringify(task)}`);
  }
}

throw new Error(`Timed out waiting for task ${taskId}`);
