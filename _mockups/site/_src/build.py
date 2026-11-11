#!/usr/bin/env python3
"""Wraps each _src/<page>.html body in the shared head, nav, contact block and footer.
First line of each source file:  <!-- title | description | contact headline (or 'none') -->"""
import pathlib, re

SRC = pathlib.Path(__file__).parent
OUT = SRC.parent

HEAD = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<link rel="icon" type="image/png" href="/Images/favicon.png">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{title}</title>
<meta name="description" content="{desc}">
<meta name="robots" content="noindex">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Sora:wght@400;500;600;700&family=Spectral:ital,wght@0,400;0,500;1,400;1,500&family=IBM+Plex+Mono:wght@400;500&display=swap" rel="stylesheet">
<link rel="stylesheet" href="/style.css?v=12">
<link rel="stylesheet" href="system.css?v=2">
<script>if(!window.matchMedia('(prefers-reduced-motion:reduce)').matches)document.documentElement.classList.add('js-motion');</script>
<style>.mk-badge{{position:fixed;left:12px;bottom:12px;z-index:600;font-family:'IBM Plex Mono',monospace;font-size:0.6rem;letter-spacing:0.1em;text-transform:uppercase;color:var(--paper);background:rgba(15,20,27,0.8);border:1px solid rgba(183,194,204,0.25);border-radius:6px;padding:0.35rem 0.6rem;pointer-events:none}}</style>
</head>
<body>
<a href="#main-content" class="skip-nav">Skip to main content</a>
<div class="grain" aria-hidden="true"></div>
<div id="cur" aria-hidden="true"></div>
<div class="mk-badge" aria-hidden="true">Mockup</div>

<nav id="nav">
  <a href="index.html" class="nav-logo">
    <img src="/Images/nav-logo.webp" alt="FCS" width="1024" height="1024">
    <span class="nav-wordmark">Falcone <span>Creative Services</span></span>
  </a>
  <ul class="nav-links">
    <li class="nav-item">
      <a href="/services/">Services</a>
      <div class="nav-dropdown">
        <a href="/services/">All Services</a>
        <div class="nav-dropdown-divider"></div>
        <a href="video.html">Video &amp; Photo</a>
        <a href="web.html">Web Design</a>
        <a href="content.html">Copy &amp; Content</a>
        <a href="design.html">Design &amp; Print</a>
        <a href="strategy.html">Strategy &amp; Systems</a>
      </div>
    </li>
    <li><a href="work.html">Work</a></li>
    <li><a href="about.html">About</a></li>
    <li><a href="blog.html">Blog</a></li>
    <li><a href="newsletter.html">Newsletter</a></li>
  </ul>
  <a href="contact.html" class="nav-cta">Contact</a>
  <button class="nav-burger" aria-label="Open menu" aria-expanded="false"><span></span><span></span><span></span></button>
</nav>
<div class="mobile-menu" id="mobile-menu" aria-hidden="true">
  <a href="/services/">Services</a>
  <div class="mobile-menu-sub">
    <a href="video.html">Video &amp; Photo</a>
    <a href="web.html">Web Design</a>
    <a href="content.html">Copy &amp; Content</a>
    <a href="design.html">Design &amp; Print</a>
    <a href="strategy.html">Strategy &amp; Systems</a>
  </div>
  <a href="work.html">Work</a>
  <a href="about.html">About</a>
  <a href="blog.html">Blog</a>
  <a href="newsletter.html">Newsletter</a>
  <a href="contact.html" class="mobile-menu-cta">Get in Touch</a>
</div>
"""

CONTACT = """
<section id="contact">
  <div style="width:100%;padding:7rem var(--g);text-align:center;display:flex;flex-direction:column;align-items:center;justify-content:center">
    <div class="eyebrow" style="margin-bottom:0.75rem">Get in Touch</div>
    <h2 class="h-disp" style="margin-bottom:0.85rem">{headline}</h2>
    <p class="body-lg" style="max-width:400px;margin:0 auto 2.5rem">Send a few details and we&rsquo;ll find a time to talk. Every project starts with a conversation.</p>
    <a href="contact.html" class="btn-p">Let&rsquo;s talk &rarr;</a>
  </div>
</section>
"""

FOOT = """
<footer>
  <div class="ft-logo" style="justify-self:start"><img src="/Images/nav-logo.webp" alt="FCS" width="1024" height="1024"><span class="ft-wm">Falcone Creative Services</span></div>
  <div class="ft-copy" style="justify-self:center;text-align:center">&copy; 2026 Falcone Creative Services</div>
  <div class="ft-links" style="justify-self:end">
    <a href="https://linkedin.com/in/paulmfalcone" target="_blank" rel="noopener noreferrer">LinkedIn</a>
    <a href="/services/">Services</a><a href="work.html">Work</a><a href="about.html">About</a><a href="blog.html">Blog</a><a href="contact.html">Contact</a>
  </div>
</footer>

<script src="/main.js?v=11"></script>
<script src="system.js?v=2"></script>
</body>
</html>
"""

for f in sorted(SRC.glob('*.html')):
    text = f.read_text()
    first, rest = text.split('\n', 1)
    m = re.match(r'<!--\s*(.*?)\s*-->', first)
    title, desc, headline = [p.strip() for p in m.group(1).rsplit('|', 2)]
    page = HEAD.format(title=title, desc=desc) + rest
    if headline != 'none':
        page += CONTACT.format(headline=headline)
    page += FOOT
    if '—' in page:
        raise SystemExit(f'em dash in {f.name}')
    (OUT / f.name).write_text(page)
    print('built', f.name)
