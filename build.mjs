// Builds the published copy of the site into dist/.
// The repo keeps the commented, readable source; dist/ gets the same files
// with comments and extra whitespace stripped. GitHub Actions runs this on
// every push to main and publishes dist/ (see .github/workflows/deploy.yml).
//
// Cache busting is automatic: every link to one of the site's own .css or .js
// files gets ?v=<fingerprint of that file> in the published HTML, so a changed
// file is always fetched fresh and an unchanged one stays cached. The ?v=
// numbers typed in the source pages no longer matter and never need bumping.
//
//   npm run build     build dist/
//   npm run preview   build, then serve dist/ at http://localhost:8001

import { execSync } from 'node:child_process';
import { createHash } from 'node:crypto';
import { mkdirSync, rmSync, readFileSync, writeFileSync, copyFileSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { minify as minifyHtml } from 'html-minifier-terser';
import { minify as minifyJs } from 'terser';
import CleanCSS from 'clean-css';

const OUT = 'dist';

// Only files committed to git get published, same as before the build step.
// These are tooling, not site files.
const SKIP = new Set(['package.json', 'package-lock.json', 'build.mjs', '.gitignore']);
const skip = f => SKIP.has(f) || f.startsWith('.github/') || f.startsWith('_') || f.endsWith('.md');

const htmlOptions = {
  removeComments: true,
  collapseWhitespace: true,
  conservativeCollapse: true, // keep one space where spaces matter between inline elements
  minifyCSS: true,
  minifyJS: true,
};

const files = execSync('git ls-files -z', { encoding: 'utf8' }).split('\0').filter(f => f && !skip(f));

rmSync(OUT, { recursive: true, force: true });

let saved = 0;
const stamp = {};   // '/style.css' -> 'a1b2c3d4', filled in as CSS and JS are written
const fingerprint = text => createHash('sha1').update(text).digest('hex').slice(0, 8);

// CSS, JS and everything else first, so the HTML pass below knows each file's fingerprint.
for (const file of files.filter(f => !f.endsWith('.html'))) {
  const dest = join(OUT, file);
  mkdirSync(dirname(dest), { recursive: true });

  if (file.endsWith('.css')) {
    const src = readFileSync(file, 'utf8');
    const out = new CleanCSS({ level: 1 }).minify(src);
    if (out.errors.length) throw new Error(`${file}: ${out.errors.join(', ')}`);
    writeFileSync(dest, out.styles);
    stamp['/' + file] = fingerprint(out.styles);
    saved += src.length - out.styles.length;
  } else if (file.endsWith('.js') && !file.endsWith('.min.js')) {
    const src = readFileSync(file, 'utf8');
    const out = await minifyJs(src, { compress: true, mangle: true });
    writeFileSync(dest, out.code);
    stamp['/' + file] = fingerprint(out.code);
    saved += src.length - out.code.length;
  } else {
    copyFileSync(file, dest);
    // videos and their poster frames in /media/ get fingerprinted too, so a re-rendered video never shows stale
    if (file.startsWith('media/')) stamp['/' + file] = fingerprint(readFileSync(file));
  }
}

// <link href="/style.css?v=26">, <script src="/bulb/story-kit.js">, <video data-src="/media/x.mp4" poster="/media/x.webp"> -> same path, ?v=<fingerprint>
// (only files with a fingerprint: the site's CSS and JS, and everything in /media/)
const versioned = html => html.replace(/\b(href|src|poster|data-src)="(\/[^"?#]+\.(?:css|js|mp4|webp))(?:\?[^"#]*)?"/g,
  (tag, attr, path) => stamp[path] ? `${attr}="${path}?v=${stamp[path]}"` : tag);

for (const file of files.filter(f => f.endsWith('.html'))) {
  const dest = join(OUT, file);
  mkdirSync(dirname(dest), { recursive: true });
  const src = readFileSync(file, 'utf8');
  const out = versioned(await minifyHtml(src, htmlOptions));
  writeFileSync(dest, out);
  saved += src.length - out.length;
}

console.log(`Built ${files.length} files into ${OUT}/, ${(saved / 1024).toFixed(0)} KB smaller`);
