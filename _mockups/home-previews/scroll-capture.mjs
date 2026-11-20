// Drive headless Chrome over CDP: real scrolling so scroll-reveal animations fire.
// node scroll-capture.mjs <url> <outdir> <mode: stills|video> <w> <h> <dpr> <mobile 0|1> [frames]
import { spawn } from 'node:child_process';
import { mkdirSync, writeFileSync, mkdtempSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';

const [url, out, mode, W, H, DPR, MOB, FRAMES] = process.argv.slice(2);
const w = +W, h = +H, dpr = +DPR, mobile = MOB === '1', frames = +(FRAMES || 360);
mkdirSync(out, { recursive: true });
const port = 9300 + Math.floor(Math.random() * 500);
const chrome = spawn('/Applications/Google Chrome.app/Contents/MacOS/Google Chrome', [
  '--headless=new', '--disable-gpu', '--hide-scrollbars', `--remote-debugging-port=${port}`,
  `--user-data-dir=${mkdtempSync(join(tmpdir(), 'cdp-'))}`, `--window-size=${w},${h}`, 'about:blank'], { stdio: 'ignore' });
const sleep = ms => new Promise(r => setTimeout(r, ms));
let tgt;
for (let i = 0; i < 50 && !tgt; i++) {
  await sleep(200);
  try { tgt = (await (await fetch(`http://127.0.0.1:${port}/json`)).json()).find(t => t.type === 'page'); } catch {}
}
const ws = new WebSocket(tgt.webSocketDebuggerUrl);
await new Promise(r => ws.onopen = r);
let id = 0; const pending = new Map();
ws.onmessage = e => { const m = JSON.parse(e.data); if (m.id && pending.has(m.id)) { pending.get(m.id)(m.result); pending.delete(m.id); } };
const send = (method, params = {}) => new Promise(r => { const i = ++id; pending.set(i, r); ws.send(JSON.stringify({ id: i, method, params })); });
const ev = async expr => (await send('Runtime.evaluate', { expression: expr, awaitPromise: true, returnByValue: true }))?.result?.value;

await send('Page.enable');
await send('Emulation.setDeviceMetricsOverride', { width: w, height: h, deviceScaleFactor: dpr, mobile });
if (mobile) await send('Emulation.setTouchEmulationEnabled', { enabled: true });
await send('Page.navigate', { url });
await sleep(6000);
// Hide any custom cursor that sits at 0,0 with no mouse present, and the
// site's age-gate overlay (avwp plugin) so the capture shows the page itself
await ev(`(()=>{const s=document.createElement('style');s.textContent='.cursor,.custom-cursor,[class*="cursor-dot"],[class*="cursor-ring"],#cursor,.cursor-dot,.cursor-outline,[class^="avwp"],[class*=" avwp"],[id^="avwp"]{display:none!important}html,body{overflow:auto!important}';document.head.appendChild(s)})()`);
const total = await ev('document.documentElement.scrollHeight');
console.log('page height', total);
const shot = async (file, q = 92) => {
  const r = await send('Page.captureScreenshot', { format: 'jpeg', quality: q });
  writeFileSync(join(out, file), Buffer.from(r.data, 'base64'));
};

if (mode === 'stills') {
  // Walk down once so every reveal fires, then shoot each viewport-height step
  for (let y = 0; y < total; y += h / 2) { await ev(`window.scrollTo(0,${y})`); await sleep(350); }
  await ev('window.scrollTo(0,0)'); await sleep(1200);
  let n = 0;
  for (let y = 0; y < total; y += Math.round(h * 0.5)) {
    await ev(`window.scrollTo(0,${y})`); await sleep(1400);
    await shot(`s${String(n++).padStart(2, '0')}_${y}.jpg`);
  }
} else {
  // Eased scroll from top to the end of the page over N frames, holding on the hero first
  const end = Math.min(total - h, +(process.env.END || total));
  const hold = 30;
  for (let f = 0; f < frames; f++) {
    const t = Math.max(0, Math.min(1, (f - hold) / (frames - hold * 2)));
    const e = t < .5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2;
    await ev(`window.scrollTo(0,${Math.round(e * end)})`);
    await sleep(40);
    await shot(`f${String(f).padStart(4, '0')}.jpg`, 90);
  }
}
ws.close(); chrome.kill();
process.exit(0);
