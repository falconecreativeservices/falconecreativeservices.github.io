// Steps catalog-flip.html through time and saves one JPEG per frame (30 fps).
// node _mockups/home-previews/render-flip.cjs <outDir> [fps]   (needs _audit/tools/node_modules and the 8000 server)
const path = require('path');
const { chromium } = require(path.resolve(__dirname, '../../_audit/tools/node_modules/playwright-core'));
(async () => {
  const out = process.argv[2], fps = +(process.argv[3] || 30);
  require('fs').mkdirSync(out, { recursive: true });
  const b = await chromium.launch({ channel: 'chrome' });
  const p = await b.newPage({ viewport: { width: 1120, height: 700 }, deviceScaleFactor: 1 });
  await p.goto('http://localhost:8000/_mockups/home-previews/catalog-flip.html', { waitUntil: 'networkidle' });
  // make sure every page image is decoded before the first frame
  await p.evaluate(async () => { for (let n = 1; n <= 14; n++) { const i = new Image(); i.src = `/PDFs/Don Ruperto Product Catalog/Don Ruperto Product Catalog copy${n === 1 ? '' : n}.jpg`; await i.decode(); } });
  const total = await p.evaluate(() => window.TOTAL);
  const n = Math.round(total * fps);
  for (let f = 0; f < n; f++) {
    await p.evaluate(t => window.render(t), f / fps);
    await p.screenshot({ path: `${out}/${String(f).padStart(4, '0')}.jpg`, type: 'jpeg', quality: 92 });
  }
  console.log('frames', n, 'seconds', total.toFixed(2));
  await b.close();
})();
