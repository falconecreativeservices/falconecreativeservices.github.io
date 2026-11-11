// node pdf.mjs jobs.json   vector PDFs through headless Chrome. each job: {svg|html, out, w_in, h_in}
import { spawn } from 'node:child_process';
import { readFileSync, writeFileSync } from 'node:fs';
const { pdf_jobs: jobs } = JSON.parse(readFileSync(process.argv[2], 'utf8'));
const port = 9500 + Math.floor(Math.random() * 400);
const chrome = spawn('/Applications/Google Chrome.app/Contents/MacOS/Google Chrome', ['--headless=new', `--remote-debugging-port=${port}`, '--user-data-dir=/tmp/claude-501/pdf' + Date.now(), 'about:blank'], { stdio: 'ignore' });
const sleep = ms => new Promise(r => setTimeout(r, ms));
for (let i = 0; i < 50; i++) { try { await fetch(`http://127.0.0.1:${port}/json/version`); break; } catch { await sleep(200); } }
const t = (await (await fetch(`http://127.0.0.1:${port}/json/list`)).json()).find(t => t.type === 'page');
const ws = new WebSocket(t.webSocketDebuggerUrl); await new Promise(r => ws.onopen = r);
let id = 0; const P = new Map();
ws.onmessage = e => { const m = JSON.parse(e.data); if (m.id && P.has(m.id)) { P.get(m.id)(m); P.delete(m.id); } };
const send = (method, params = {}) => new Promise(r => { const i = ++id; P.set(i, r); ws.send(JSON.stringify({ id: i, method, params })); });
await send('Page.enable');
const frame = (await send('Page.getFrameTree')).result.frameTree.frame.id;
for (const j of jobs) {
  const html = j.html || `<!doctype html><html><head><title>Falcone Creative Services logo</title><style>@page{size:${j.w_in}in ${j.h_in}in;margin:0}html,body{margin:0;padding:0}svg{display:block;width:${j.w_in}in;height:${j.h_in}in}</style></head><body>${j.svg}</body></html>`;
  await send('Page.setDocumentContent', { frameId: frame, html });
  await sleep(j.wait || 80);
  const r = await send('Page.printToPDF', { preferCSSPageSize: true, printBackground: true, paperWidth: j.w_in, paperHeight: j.h_in, marginTop: 0, marginBottom: 0, marginLeft: 0, marginRight: 0 });
  if (!r.result) { console.log('FAIL', j.out, JSON.stringify(r.error)); continue; }
  writeFileSync(j.out, Buffer.from(r.result.data, 'base64'));
}
console.log('pdfs', jobs.length);
ws.close(); chrome.kill();
