// CDP screenshot harness — captures SCOPE screens at desktop and 320x480.
// Usage: node tools/shot.mjs <desktop|portrait> [page1,page2,...]
import { spawn, spawnSync } from 'node:child_process';
import fs from 'node:fs';
import path from 'node:path';
import os from 'node:os';

const CHROME = 'C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe';
const BASE = process.env.SCOPE_BASE || 'http://127.0.0.1:8000';
const mode = process.argv[2] || 'desktop';
const theme = process.env.SCOPE_THEME === 'dark' ? 'dark' : 'light';
const pages = (process.argv[3] || 'login,home,study,exams,more,scan-textbook,chapter-summary,chat,psychometric-test,study-plans,resources,wellness').split(',');
const OUT = path.join(os.tmpdir(), 'opencode', 'scope-qa', mode + (theme === 'dark' ? '-dark' : ''));
fs.mkdirSync(OUT, { recursive: true });

const sleep = ms => new Promise(r => setTimeout(r, ms));

// Kill any stale QA Chrome from a previous run still holding the debug port,
// otherwise we connect to an orphan tab and capture the wrong page.
spawnSync('powershell.exe', ['-NoProfile', '-Command',
  "Get-CimInstance Win32_Process -Filter \"Name='chrome.exe'\" | Where-Object { $_.CommandLine -match 'scope-shot-|scope-probe-|9333|9334' } | ForEach-Object { Stop-Process -Id $_.ProcessId -Force -ErrorAction SilentlyContinue }"],
  { stdio: 'ignore' });
await sleep(400);

const profile = fs.mkdtempSync(path.join(os.tmpdir(), 'scope-shot-'));
const chrome = spawn(CHROME, [
  '--headless=new', '--remote-debugging-port=9333', '--no-first-run',
  '--no-default-browser-check', '--disable-gpu', '--hide-scrollbars',
  '--window-size=1440,900', `--user-data-dir=${profile}`,
  '--use-fake-ui-for-media-stream', '--use-fake-device-for-media-stream',
  '--allow-file-access-from-files', 'about:blank',
], { stdio: 'ignore' });

async function getWsUrl() {
  for (let i = 0; i < 60; i++) {
    try {
      const r = await fetch('http://127.0.0.1:9333/json/version');
      const j = await r.json();
      if (j.webSocketDebuggerUrl) return j.webSocketDebuggerUrl;
    } catch {}
    await sleep(250);
  }
  throw new Error('Chrome CDP not reachable');
}

class CDP {
  constructor(ws) { this.ws = ws; this.id = 0; this.pending = new Map(); this.events = []; }
  static async connect(url) {
    const ws = new WebSocket(url);
    await new Promise((res, rej) => { ws.onopen = res; ws.onerror = rej; });
    const c = new CDP(ws);
    ws.onmessage = ev => {
      const m = JSON.parse(ev.data);
      if (m.id && c.pending.has(m.id)) { const { res, rej } = c.pending.get(m.id); c.pending.delete(m.id); m.error ? rej(new Error(m.error.message)) : res(m.result); }
      else c.events.push(m);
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
      const i = this.events.findIndex(e => e.method === name);
      if (i >= 0) return this.events.splice(i, 1)[0];
      await sleep(100);
    }
    throw new Error('timeout waiting ' + name);
  }
  async evalJs(expression) {
    const r = await this.send('Runtime.evaluate', { expression, returnByValue: true, awaitPromise: true });
    if (r.exceptionDetails) throw new Error('eval: ' + (r.exceptionDetails.exception?.description || r.exceptionDetails.text));
    return r.result.value;
  }
  async shot(file) {
    const r = await this.send('Page.captureScreenshot', { format: 'png' });
    fs.writeFileSync(path.join(OUT, file), Buffer.from(r.data, 'base64'));
  }
}

const wsUrl = await getWsUrl();
let targetInfos = null;
for (let i = 0; i < 40 && !targetInfos; i++) {
  try {
    const j = await (await fetch('http://127.0.0.1:9333/json/list')).json();
    if (Array.isArray(j)) targetInfos = j;
  } catch {}
  if (!targetInfos) await sleep(250);
}
if (!targetInfos) throw new Error('no CDP targets: ' + wsUrl);
const page = targetInfos.find(t => t.type === 'page');
const cdp = await CDP.connect(page.webSocketDebuggerUrl);

await cdp.send('Page.enable');
await cdp.send('Runtime.enable');
const w = mode === 'portrait' ? 320 : 1440;
const h = mode === 'portrait' ? 480 : 900;
await cdp.send('Emulation.setDeviceMetricsOverride', { width: w, height: h, deviceScaleFactor: 1, mobile: mode === 'portrait' });

// Seed a logged-in profile so screens render real content.
await cdp.send('Page.navigate', { url: BASE });
await cdp.waitEvent('Page.loadEventFired');
// Wait until the document is actually our origin (localStorage is blocked on about:blank).
for (let i = 0; i < 40; i++) {
  try { const ok = await cdp.evalJs(`location.origin`); if (ok && ok !== 'null' && ok.includes('127.0.0.1')) break; } catch {}
  await sleep(250);
}
await cdp.evalJs(`localStorage.setItem('scope_user', JSON.stringify({name:'Aarav',class:10,location:'New Delhi',curriculum:'cbse',nickname:'Ace Aarav',created_at:new Date().toISOString()})); localStorage.removeItem('scope_display_mode'); localStorage.setItem('scope_theme','${theme}'); ${mode === 'portrait' ? "localStorage.setItem('scope_display_mode','portrait');" : ''} location.reload(); 'ok'`);
await cdp.waitEvent('Page.loadEventFired');
await sleep(2600); // splash (1.5s) + home loader

// Re-assert the viewport after reload and verify it took (guards against a
// stale emulation state producing a wrong-size capture).
await cdp.send('Emulation.clearDeviceMetricsOverride');
await cdp.send('Emulation.setDeviceMetricsOverride', { width: w, height: h, deviceScaleFactor: 1, mobile: mode === 'portrait' });
const vp = await cdp.evalJs(`JSON.stringify({ w: innerWidth, h: innerHeight, pm: document.documentElement.classList.contains('portrait-mode'), dark: document.documentElement.classList.contains('dark') })`);
console.log('viewport', vp);
const vpj = JSON.parse(vp);
if (vpj.w !== w || vpj.pm !== (mode === 'portrait') || vpj.dark !== (theme === 'dark')) {
  console.log('FAIL viewport/theme mismatch — expected', w, 'portrait=' + (mode === 'portrait'), 'dark=' + (theme === 'dark'));
  process.exit(1);
}

for (const p of pages) {
  try {
    let active = 'none';
    for (let attempt = 0; attempt < 2 && active !== 'page-' + p; attempt++) {
      await cdp.evalJs(`navigate('${p}'); 'ok'`);
      await sleep(p === 'home' ? 1800 : 1200);
      active = await cdp.evalJs(`document.querySelector('.page.active')?.id || 'none'`);
    }
    await cdp.shot(`${p}.png`);
    console.log('shot', p, '->', active);
  } catch (e) { console.log('FAIL', p, e.message); }
}

chrome.kill();
await sleep(300);
try { fs.rmSync(profile, { recursive: true, force: true }); } catch {}
console.log('OUT=' + OUT);
process.exit(0);
