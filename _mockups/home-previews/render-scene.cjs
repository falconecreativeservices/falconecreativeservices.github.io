// Records any scene page here that defines window.render(t) and window.TOTAL: one JPEG per frame at 30 fps.
// node _mockups/home-previews/render-scene.cjs <scene.html> <outDir> [fps] [scale]   (scale 2 = 2240x1400 frames, sharp on Retina screens)   (needs _audit/tools/node_modules and the 8000 server)
const path = require('path');
const { chromium } = require(path.resolve(__dirname, '../../_audit/tools/node_modules/playwright-core'));
(async () => {
  const [scene, out, fpsArg, scaleArg] = process.argv.slice(2); const fps = +(fpsArg || 30), scale = +(scaleArg || 2);
  require('fs').mkdirSync(out, { recursive: true });
  const b = await chromium.launch({ channel: 'chrome' });
  const p = await b.newPage({ viewport: { width: 1120, height: 700 }, deviceScaleFactor: scale });
  await p.goto(`http://localhost:8000/_mockups/home-previews/${scene}`, { waitUntil: 'networkidle' });
  await p.evaluate(async () => { await document.fonts.ready; await Promise.all([...document.images].map(i => i.decode().catch(() => {}))); });
  const total = await p.evaluate(() => window.TOTAL);
  const n = Math.round(total * fps);
  for (let f = 0; f < n; f++) {
    await p.evaluate(t => window.render(t), f / fps);
    await p.screenshot({ path: `${out}/${String(f).padStart(4, '0')}.jpg`, type: 'jpeg', quality: 92 });
  }
  console.log(scene, 'frames', n, 'seconds', total.toFixed(2));
  await b.close();
})();
