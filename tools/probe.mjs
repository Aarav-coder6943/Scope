// Quick CDP probe: evaluate an expression against the running headless Chrome.
// Usage: node tools/probe.mjs "<js expression>"
import { spawn, spawnSync } from 'node:child_process';
import fs from 'node:fs';
import path from 'node:path';
import os from 'node:os';

const CHROME = 'C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe';
const BASE = 'http://127.0.0.1:8000';
const expr = process.argv[2] || 'document.title';
const nav = process.argv[3] || null;

const sleep = ms => new Promise(r => setTimeout(r, ms));

// Kill any stale QA Chrome from a previous run still holding the debug port.
spawnSync('powershell.exe', ['-NoProfile', '-Command',
  "Get-CimInstance Win32_Process -Filter \"Name='chrome.exe'\" | Where-Object { $_.CommandLine -match 'scope-shot-|scope-probe-|9333|9334' } | ForEach-Object { Stop-Process -Id $_.ProcessId -Force -ErrorAction SilentlyContinue }"],
  { stdio: 'ignore' });
await new Promise(r => setTimeout(r, 400));

const profile = fs.mkdtempSync(path.join(os.tmpdir(), 'scope-probe-'));
const chrome = spawn(CHROME, [
  '--headless=new', '--remote-debugging-port=9334', '--no-first-run',
  '--no-default-browser-check', '--disable-gpu', '--hide-scrollbars',
  '--window-size=1440,900', `--user-data-dir=${profile}`,
  '--use-fake-ui-for-media-stream', '--use-fake-device-for-media-stream',
  'about:blank',
], { stdio: 'ignore' });

async function getWsUrl() {
  for (let i = 0; i < 60; i++) {
    try {
      const j = await (await fetch('http://127.0.0.1:9334/json/version')).json();
      if (j.webSocketDebuggerUrl) return j.webSocketDebuggerUrl;
    } catch {}
    await sleep(250);
  }
  throw new Error('CDP not reachable');
}
class CDP {
  constructor(ws) { this.ws = ws; this.id = 0; this.pending = new Map(); }
  static async connect(url) {
    const ws = new WebSocket(url);
    await new Promise((res, rej) => { ws.onopen = res; ws.onerror = rej; });
    const c = new CDP(ws);
    ws.onmessage = ev => {
      const m = JSON.parse(ev.data);
      if (m.id && c.pending.has(m.id)) { const { res, rej } = c.pending.get(m.id); c.pending.delete(m.id); m.error ? rej(new Error(m.error.message)) : res(m.result); }
    };
    return c;
  }
  send(method, params = {}) {
    const id = ++this.id;
    this.ws.send(JSON.stringify({ id, method, params }));
    return new Promise((res, rej) => this.pending.set(id, { res, rej }));
  }
  async waitEvent(name, timeout = 15000) {
    const t0 = Date.now();
    while (Date.now() - t0 < timeout) {
      // simplistic: poll via short sleep then rely on events array — reuse pattern from shot.mjs
      await sleep(100);
      if (this._ev && this._ev.method === name) { this._ev = null; return; }
    }
  }
  async evalJs(expression) {
    const r = await this.send('Runtime.evaluate', { expression, returnByValue: true, awaitPromise: true });
    if (r.exceptionDetails) throw new Error('eval: ' + (r.exceptionDetails.exception?.description || r.exceptionDetails.text));
    return r.result.value;
  }
}
// track events
const wsUrl = await getWsUrl();
let targets = null;
for (let i = 0; i < 40 && !targets; i++) {
  try { const j = await (await fetch('http://127.0.0.1:9334/json/list')).json(); if (Array.isArray(j)) targets = j; } catch {}
  if (!targets) await sleep(250);
}
const page = targets.find(t => t.type === 'page');
const cdp = await CDP.connect(page.webSocketDebuggerUrl);
const origSend = cdp.send.bind(cdp);
cdp.send = (m, p) => {
  const pr = origSend(m, p);
  if (m === 'Page.loadEventFired') return pr;
  return pr;
};
await cdp.send('Page.enable');
await cdp.send('Runtime.enable');
// Optional viewport override: SCOPE_W=320 SCOPE_H=480 node tools/probe.mjs ...
const VW = parseInt(process.env.SCOPE_W || '0', 10);
if (VW) {
  await cdp.send('Emulation.setDeviceMetricsOverride', {
    width: VW, height: parseInt(process.env.SCOPE_H || '480', 10),
    deviceScaleFactor: 1, mobile: VW < 500,
  });
}
await cdp.send('Page.navigate', { url: BASE });
await sleep(2500);
const portrait = process.env.SCOPE_PORTRAIT === '1' || (VW && VW <= 500);
await cdp.evalJs(`localStorage.setItem('scope_user', JSON.stringify({name:'Aarav',class:10,location:'New Delhi',curriculum:'cbse',nickname:'Ace Aarav',created_at:new Date().toISOString()})); localStorage.removeItem('scope_display_mode'); ${portrait ? "localStorage.setItem('scope_display_mode','portrait');" : ''} location.reload(); 'ok'`);
await sleep(2500);
if (nav) { await cdp.evalJs(`navigate('${nav}'); 'ok'`); await sleep(1500); }
const out = await cdp.evalJs(expr);
console.log(typeof out === 'string' ? out : JSON.stringify(out, null, 1));
if (process.argv[4]) {
  const r = await cdp.send('Page.captureScreenshot', { format: 'png' });
  fs.writeFileSync(process.argv[4], Buffer.from(r.data, 'base64'));
  console.log('saved', process.argv[4]);
}
chrome.kill();
await sleep(300);
try { fs.rmSync(profile, { recursive: true, force: true }); } catch {}
process.exit(0);
