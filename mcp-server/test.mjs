#!/usr/bin/env node
/**
 * End-to-end stdio JSON-RPC test for videotoken-mcp-server.
 */

import assert from 'node:assert/strict';
import { spawn } from 'node:child_process';
import path from 'node:path';
import readline from 'node:readline';
import { fileURLToPath } from 'node:url';

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const serverPath = path.join(__dirname, 'index.mjs');

const child = spawn(process.execPath, [serverPath], {
  env: { ...process.env, VIDEOTOKEN_API_KEY: '' },
  stdio: ['pipe', 'pipe', 'pipe'],
});

const rl = readline.createInterface({ input: child.stdout });
const pending = new Map();

rl.on('line', (line) => {
  const msg = JSON.parse(line);
  if (msg.id !== undefined && pending.has(msg.id)) {
    const resolve = pending.get(msg.id);
    pending.delete(msg.id);
    resolve(msg);
  }
});

function rpc(id, method, params = {}) {
  return new Promise((resolve, reject) => {
    const timer = setTimeout(() => reject(new Error(`Timeout waiting for ${method}`)), 25000);
    pending.set(id, (msg) => {
      clearTimeout(timer);
      resolve(msg);
    });
    child.stdin.write(`${JSON.stringify({ jsonrpc: '2.0', id, method, params })}\n`);
  });
}

try {
  // 1. Initialize
  const init = await rpc(1, 'initialize', { protocolVersion: '2025-03-26', clientInfo: { name: 'test', version: '1.0' } });
  assert.equal(init.result.serverInfo.name, 'videotoken-mcp-server');
  assert.equal(init.result.protocolVersion, '2025-03-26');
  child.stdin.write(`${JSON.stringify({ jsonrpc: '2.0', method: 'notifications/initialized' })}\n`);

  // 2. Tools list
  const tools = await rpc(2, 'tools/list');
  const toolNames = tools.result.tools.map((t) => t.name);
  assert.deepEqual(toolNames, [
    'get_live_pricing',
    'estimate_video_cost',
    'generate_seedance_video',
    'edit_or_extend_seedance_video',
    'generate_wan3_video',
    'check_video_task',
  ]);

  // 3. Offline cost estimation (Wan 3.0 55% OFF & Seedance 2.5 50% OFF)
  const est = await rpc(3, 'tools/call', {
    name: 'estimate_video_cost',
    arguments: { model: 'wan3.0-video', resolution: '720p', duration_seconds: 5, clip_count: 1000 },
  });
  assert.equal(est.result.isError, undefined);
  const estData = JSON.parse(est.result.content[0].text);
  assert.equal(estData.rate_usd_per_second, 0.045);
  assert.equal(estData.estimated_total_usd, 225);
  assert.equal(estData.estimated_savings_usd, 275);

  // 3b. Offline cost estimation (Alibaba HappyWan / Wan 4.0 50% OFF, 15s 720p)
  const hwEst = await rpc(31, 'tools/call', {
    name: 'estimate_video_cost',
    arguments: { model: 'happywan', resolution: '720p', duration_seconds: 15, clip_count: 100 },
  });
  assert.equal(hwEst.result.isError, undefined);
  const hwEstData = JSON.parse(hwEst.result.content[0].text);
  assert.equal(hwEstData.rate_usd_per_second, 0.05);
  assert.equal(hwEstData.estimated_total_usd, 75);
  assert.equal(hwEstData.estimated_savings_usd, 75);

  // 4. Live pricing fetch from https://video-token.cc/api/pricing
  const live = await rpc(4, 'tools/call', {
    name: 'get_live_pricing',
    arguments: { model_filter: 'happywan' },
  });
  assert.equal(live.result.isError, undefined);
  const liveData = JSON.parse(live.result.content[0].text);
  assert.ok(liveData.matched_count >= 1, `Expected >=1 happywan model, got ${liveData.matched_count}`);

  // 5. Helpful missing API key error on generation call
  const noKey = await rpc(5, 'tools/call', {
    name: 'generate_seedance_video',
    arguments: { prompt: 'test prompt' },
  });
  assert.equal(noKey.result.isError, true);
  assert.match(noKey.result.content[0].text, /video-token\.cc\/keys/);

  // 6. Resources list
  const resList = await rpc(6, 'resources/list');
  assert.equal(resList.result.resources[0].uri, 'videotoken://pricing');

  console.log('MCP_SERVER_TESTS_PASSED (6/6 assertions, including live https://video-token.cc/api/pricing)');
} finally {
  child.kill();
}
