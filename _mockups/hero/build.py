#!/usr/bin/env python3
"""Builds three homepage hero mockups from the live index.html. Only #hero changes.
Run from anywhere: python3 _mockups/hero/build.py"""
import pathlib, re

ROOT = pathlib.Path(__file__).resolve().parents[2]
OUT = pathlib.Path(__file__).resolve().parent
base = (ROOT / 'index.html').read_text()

R2 = 'https://pub-2f2e0b2928ae4124b5355c23ee1fa57d.r2.dev/'
INT = R2 + 'FCS%20Interviews%202026.mp4'
PRO = R2 + 'FCS%20Products%202026.mp4'

LEFT = '''  <div class="hero-left" style="padding-left:56px">
    <div class="hero-tag">Independent Creative Studio &middot; By Referral</div>
    <h1>Your story,<br><em>in every format.</em></h1>
    <p class="hero-sub">Video, web, print and the systems behind them, from one person who cares how it turns out.</p>
    <div class="hero-ctas">
      <a href="/contact/" class="btn-p">Let&rsquo;s talk &rarr;</a>
      <a href="/work/" class="btn-s">See the work</a>
    </div>
  </div>'''

STRIP = re.search(r'\n  <div class="hero-strip">.*?\n  </div>', base, re.S).group(0)

SWITCH_CSS = '''
.mk-switch{position:fixed;left:50%;bottom:14px;transform:translateX(-50%);z-index:9000;display:flex;gap:4px;padding:5px;background:rgba(10,15,23,0.92);border:1px solid rgba(183,194,204,0.25);border-radius:10px;font-family:'Sora',sans-serif;font-size:0.72rem;box-shadow:0 10px 30px rgba(0,0,0,0.4)}
.mk-switch a{color:rgba(239,241,244,0.75);text-decoration:none;padding:0.45rem 0.75rem;border-radius:7px;white-space:nowrap}
.mk-switch a:hover{color:var(--paper)}
.mk-switch a.on{background:var(--platinum);color:var(--ink);font-weight:600}
@media(max-width:640px){.mk-switch{font-size:0.62rem;max-width:calc(100vw - 16px);overflow-x:auto}.mk-switch a{padding:0.4rem 0.5rem}}
/* shared: pause control */
.hx-pause{position:absolute;right:0;bottom:-3.25rem;z-index:5;font-family:'Sora',sans-serif;font-size:0.72rem;font-weight:600;color:var(--paper);background:rgba(15,20,27,0.55);border:1px solid rgba(183,194,204,0.3);border-radius:7px;padding:0.5rem 0.95rem;min-height:36px;cursor:none}
.hx-pause:hover{background:rgba(15,20,27,0.85)}
.hx-pause:focus-visible{outline:2px solid var(--platinum);outline-offset:2px}
.hx-cap{position:absolute;left:0;bottom:-3.1rem;font-family:'Sora',sans-serif;font-size:0.68rem;font-weight:500;letter-spacing:0.1em;text-transform:uppercase;color:var(--steel)}
.hx-cap b{color:var(--paper);font-weight:600;margin-left:0.5rem;letter-spacing:0.04em;text-transform:none;font-size:0.82rem}
'''

def switch(active):
    items = [('1. The bulb is the window', 'hero-1-window.html'), ('2. The bulb turns on', 'hero-2-lights-on.html'),
             ('3. Five at once', 'hero-3-five.html'), ('Current', '/')]
    links = ''.join('<a href="%s"%s>%s</a>' % (h, ' class="on"' if i == active else '', t) for i, (t, h) in enumerate(items))
    return '<div class="mk-switch" role="navigation" aria-label="Hero mockups">%s</div>' % links

# ──────────────────────────── 1. THE BULB IS THE WINDOW ────────────────────────────
H1 = '''<section id="hero" class="hx1">
''' + LEFT + '''
  <div class="hero-right">
    <div class="bw">
      <div class="bw-glow" aria-hidden="true"></div>
      <div class="bw-glass" aria-hidden="true">
        <video class="bw-s on" muted loop playsinline preload="none" poster="/Images/Interview Reel Poster.webp?v=2" data-src="''' + INT + '''#t=0.5" data-label="Video" data-what="Interview reel"></video>
        <img class="bw-s" src="/Images/Don Ruperto Homepage.webp" alt="" width="4164" height="2206" data-label="Web" data-what="Don Ruperto Cigars" style="object-position:30% 20%">
        <img class="bw-s" src="/Images/Don Ruperto Catalog Example.webp" alt="" width="2562" height="1654" data-label="Print" data-what="Don Ruperto catalog">
        <video class="bw-s" muted loop playsinline preload="none" poster="/Images/Product Reel Poster.webp" data-src="''' + PRO + '''" data-label="Video" data-what="Product reel"></video>
        <img class="bw-s" src="/Images/HBZ Media Website.webp" alt="" width="1280" height="720" data-label="Web" data-what="HBZ Media" style="object-position:50% 30%">
      </div>
      <img class="bw-tree" src="bulb-tree.png" alt="" aria-hidden="true">
      <img class="bw-frame" src="bulb-frame.png" alt="" aria-hidden="true">
      <div class="hx-cap" aria-live="polite"><span id="bw-label">Video</span><b id="bw-what">Interview reel</b></div>
      <button type="button" class="hx-pause" id="bw-pause" aria-label="Pause the hero animation">Pause</button>
    </div>
  </div>''' + STRIP + '''
</section>'''

C1 = '''
.hx1 .hero-mark-bg{display:none}
.bw{position:relative;height:min(68vh,600px);aspect-ratio:524/778;margin-bottom:3rem}
.bw-glow{position:absolute;inset:-12%;background:radial-gradient(closest-side,rgba(183,194,204,0.22),rgba(183,194,204,0.06) 60%,transparent 75%);filter:blur(10px);animation:bwBreathe 6s ease-in-out infinite}
@keyframes bwBreathe{50%{opacity:0.6}}
.bw-glass{position:absolute;inset:0;background:#0b0f15;-webkit-mask:url(glass-mask.png) center/contain no-repeat;mask:url(glass-mask.png) center/contain no-repeat}
.bw-s{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;opacity:0;transition:opacity .9s cubic-bezier(.22,1,.36,1);filter:saturate(0.9) brightness(0.9)}
.bw-s.on{opacity:1}
img.bw-s.on{animation:bwDrift 5.5s ease-out both}
@keyframes bwDrift{from{transform:scale(1.12)}to{transform:scale(1.02)}}
.bw-tree,.bw-frame{position:absolute;inset:0;width:100%;height:100%;object-fit:contain;pointer-events:none}
.bw-tree{opacity:0.16}
.bw-frame{opacity:0.95;filter:drop-shadow(0 0 18px rgba(183,194,204,0.35))}
@media(max-width:1024px){.bw{height:min(48vh,420px);margin:0 auto 3.5rem}}
html.a11y-calm .bw-glow{animation:none}
@media(prefers-reduced-motion:reduce){.bw-glow{animation:none}}
'''

J1 = '''
(function(){
  var slides=[].slice.call(document.querySelectorAll('.bw-s')), btn=document.getElementById('bw-pause');
  var lab=document.getElementById('bw-label'), what=document.getElementById('bw-what');
  var calm=window.fcsCalm(), i=0, timer=null, paused=calm;
  function show(n){
    slides.forEach(function(s,j){ s.classList.toggle('on',j===n); if(s.tagName==='VIDEO'&&j!==n) s.pause(); });
    var s=slides[n]; lab.textContent=s.dataset.label; what.innerHTML=s.dataset.what;
    if(s.tagName==='VIDEO'&&!paused){ if(!s.src) s.src=s.dataset.src; s.play().catch(function(){}); }
  }
  function tick(){ i=(i+1)%slides.length; show(i); }
  function start(){ stop(); timer=setInterval(tick,4500); show(i); }
  function stop(){ clearInterval(timer); timer=null; slides.forEach(function(s){ if(s.tagName==='VIDEO') s.pause(); }); }
  function label(){ btn.textContent=paused?'Play':'Pause'; btn.setAttribute('aria-label',(paused?'Play':'Pause')+' the hero animation'); }
  btn.addEventListener('click',function(){ paused=!paused; paused?stop():start(); label(); });
  // only run while the hero is on screen
  new IntersectionObserver(function(es){ if(paused) return; es[0].isIntersecting?start():stop(); },{threshold:0.2}).observe(document.querySelector('.bw'));
  label(); show(0);
})();
'''

# ──────────────────────────── 2. THE BULB TURNS ON ────────────────────────────
H2 = '''<section id="hero" class="hx2">
  <div class="lo" aria-hidden="true">
    <div class="lo-glow"></div>
    <img class="lo-dim" src="/Images/fcs-mark.webp" alt="" width="1024" height="1024">
    <img class="lo-lit" src="/Images/fcs-mark.webp" alt="" width="1024" height="1024">
  </div>
''' + LEFT + '''
  <div class="hero-right" aria-hidden="true"></div>''' + STRIP + '''
</section>'''

C2 = '''
.hx2 .hero-mark-bg{display:none}
.lo{position:absolute;right:calc(var(--g) - 3vw);top:50%;transform:translateY(-50%);width:clamp(460px,52vw,760px);aspect-ratio:1;pointer-events:none;z-index:0}
.lo img{position:absolute;inset:0;width:100%;height:100%;object-fit:contain}
.lo-dim{opacity:0.06;filter:brightness(1.4)}
/* the lit copy grows from the base up, like the tree growing; the glow comes up with it */
.lo-lit{opacity:0.42;filter:brightness(1.6) drop-shadow(0 0 18px rgba(183,194,204,0.45));clip-path:inset(100% 0 0 0);animation:loGrow 2.2s cubic-bezier(.65,0,.35,1) .5s forwards}
@keyframes loGrow{to{clip-path:inset(0 0 0 0)}}
.lo-glow{position:absolute;left:18%;right:18%;top:8%;bottom:30%;border-radius:50%;background:radial-gradient(closest-side,rgba(239,241,244,0.18),rgba(183,194,204,0.06) 55%,transparent 75%);opacity:0;animation:loGlow 1.6s ease-out 2.1s forwards,loHum 7s ease-in-out 3.7s infinite}
@keyframes loGlow{to{opacity:1}}
@keyframes loHum{50%{opacity:0.7}}
.lo-frame{opacity:0;animation:up .9s cubic-bezier(.22,1,.36,1) 2.4s forwards;overflow:visible}
.lo-frame .lo-vid{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;border-radius:4px;filter:brightness(0.92)}
.lo-frame::after{border-radius:4px}
.lo-pause{right:0;bottom:-3rem}
.hx2 .hero-right{animation:none;opacity:1}
@media(max-width:1024px){.lo{right:auto;left:50%;transform:translate(-50%,0);width:min(72vw,420px);top:calc(var(--nav-h) + 1rem)}.hx2 .hero-left{padding-top:min(68vw,400px)}}
html.a11y-calm .lo-lit{clip-path:none;animation:none}
html.a11y-calm .lo-glow,html.a11y-calm .lo-frame{opacity:1;animation:none}
@media(prefers-reduced-motion:reduce){.lo-lit{clip-path:none}.lo-glow,.lo-frame{opacity:1}}
'''

J2 = '''
// nothing to control: the bulb lights once, then only a slow glow. Reduced motion shows it already lit.
'''

# ──────────────────────────── 3. FIVE AT ONCE ────────────────────────────
H3 = '''<section id="hero" class="hx3">
''' + LEFT + '''
  <div class="hero-right">
    <div class="fv">
      <div class="fv-t fv-video on" data-name="Video &amp; Photo" aria-hidden="true">
        <video muted loop playsinline preload="none" poster="/Images/Product Reel Poster.webp" data-src="''' + PRO + '''"></video>
        <span class="fv-k">Video</span>
      </div>
      <div class="fv-t fv-print" data-name="Design &amp; Print" aria-hidden="true">
        <img class="on" src="/Images/Don Ruperto Catalog Cover.webp" alt="" width="900" height="1165">
        <img src="/Images/Don Ruperto Catalog History Page.webp" alt="" width="900" height="1165">
        <img src="/Images/Don Ruperto Catalog Maduro Page.webp" alt="" width="900" height="1165">
        <span class="fv-k">Print</span>
      </div>
      <div class="fv-t fv-bulb" aria-hidden="true">
        <img src="/Images/fcs-mark.webp" alt="" width="1024" height="1024">
      </div>
      <div class="fv-t fv-copy" data-name="Copy &amp; Content" aria-hidden="true">
        <p>&ldquo;They need visibility, consistency, and story.&rdquo;</p>
        <span class="fv-k">Copy</span>
      </div>
      <div class="fv-t fv-web" data-name="Web Design" aria-hidden="true">
        <img src="/Images/Don Ruperto Homepage.webp" alt="" width="4164" height="2206">
        <span class="fv-k">Web</span>
      </div>
      <div class="fv-t fv-sys" data-name="Strategy &amp; Systems" aria-hidden="true">
        <ul><li class="done">Inquiry</li><li class="done">Proposal</li><li>Contract</li><li>Invoice</li></ul>
        <span class="fv-k">Systems</span>
      </div>
      <div class="hx-cap" aria-live="polite">Now<b id="fv-name">Video &amp; Photo</b></div>
      <button type="button" class="hx-pause" id="fv-pause" aria-label="Pause the hero animation">Pause</button>
    </div>
  </div>''' + STRIP + '''
</section>'''

C3 = '''
.hx3 .hero-mark-bg{display:none}
.fv{position:relative;width:min(560px,100%);aspect-ratio:1/0.9;display:grid;grid-template-columns:1fr 1fr 0.9fr;grid-template-rows:1.15fr 0.85fr 0.9fr;gap:8px;margin-bottom:3rem}
.fv-t{position:relative;border-radius:6px;overflow:hidden;background:#0b0f15;border:1px solid rgba(183,194,204,0.12);opacity:0.5;transition:opacity .6s,border-color .6s,transform .6s cubic-bezier(.22,1,.36,1)}
.fv-t.on{opacity:1;border-color:rgba(183,194,204,0.55);transform:translateY(-2px)}
.fv-t>img,.fv-t>video{position:absolute;inset:0;width:100%;height:100%;object-fit:cover}
.fv-k{position:absolute;left:8px;bottom:7px;font-family:'Sora',sans-serif;font-size:0.6rem;font-weight:600;letter-spacing:0.1em;text-transform:uppercase;color:var(--paper);background:rgba(15,20,27,0.6);padding:0.2rem 0.45rem;border-radius:4px}
.fv-video{grid-column:1/3;grid-row:1}
.fv-print{grid-column:3;grid-row:1/3}
.fv-print img{opacity:0;transition:opacity .5s}
.fv-print img.on{opacity:1}
.fv-bulb{grid-column:1;grid-row:2;display:flex;align-items:center;justify-content:center;background:radial-gradient(closest-side,rgba(183,194,204,0.16),transparent 80%),#0b0f15;opacity:1}
.fv-bulb img{position:static;width:72%;height:72%;object-fit:contain;opacity:0.55;transition:opacity .4s,filter .4s}
.fv-bulb.flash img{opacity:0.95;filter:drop-shadow(0 0 14px rgba(239,241,244,0.55))}
.fv-copy{grid-column:2;grid-row:2;display:flex;align-items:center;padding:0.9rem;background:linear-gradient(160deg,#20324C,#0F141B)}
.fv-copy p{font-family:'Spectral',serif;font-style:italic;font-size:clamp(0.85rem,1.2vw,1.05rem);line-height:1.3;color:var(--paper);margin:0 0 1rem}
.fv-web{grid-column:1/3;grid-row:3}
.fv-web img{object-position:0% 15%;transition:object-position 6s linear}
.fv-web.on img{object-position:100% 15%}
.fv-sys{grid-column:3;grid-row:3;padding:0.8rem;background-image:linear-gradient(rgba(183,194,204,0.07) 1px,transparent 1px),linear-gradient(90deg,rgba(183,194,204,0.07) 1px,transparent 1px),linear-gradient(160deg,#20324C,#0F141B);background-size:22px 22px,22px 22px,100% 100%}
.fv-sys ul{list-style:none;margin:0;padding:0;display:grid;gap:0.4rem}
.fv-sys li{font-family:'Sora',sans-serif;font-size:0.6rem;font-weight:500;letter-spacing:0.08em;text-transform:uppercase;color:var(--steel);display:flex;align-items:center;gap:0.45rem}
.fv-sys li::before{content:'';width:6px;height:6px;border-radius:50%;border:1px solid var(--steel);transition:background .3s}
.fv-sys li.done{color:var(--paper)}
.fv-sys li.done::before{background:var(--platinum);border-color:var(--platinum)}
@media(max-width:1024px){.fv{width:min(460px,100%);margin:0 auto 3.5rem}}
'''

J3 = '''
(function(){
  var order=['fv-video','fv-web','fv-print','fv-copy','fv-sys'];
  var tiles=order.map(function(c){return document.querySelector('.'+c);});
  var bulb=document.querySelector('.fv-bulb'), name=document.getElementById('fv-name'), btn=document.getElementById('fv-pause');
  var vid=document.querySelector('.fv-video video'), pages=[].slice.call(document.querySelectorAll('.fv-print img'));
  var steps=[].slice.call(document.querySelectorAll('.fv-sys li'));
  var calm=window.fcsCalm(), paused=calm, i=0, timer=null, sub=[];
  function clearSub(){ sub.forEach(clearTimeout); sub=[]; }
  function show(n){
    clearSub();
    tiles.forEach(function(t,j){ t.classList.toggle('on',j===n); });
    name.innerHTML=tiles[n].dataset.name;
    bulb.classList.add('flash'); sub.push(setTimeout(function(){bulb.classList.remove('flash');},500));
    if(n===0&&!paused){ if(!vid.src) vid.src=vid.dataset.src; vid.play().catch(function(){}); } else vid.pause();
    if(n===2&&!paused){ var p=0; [1,2].forEach(function(k){ sub.push(setTimeout(function(){ pages.forEach(function(im,j){im.classList.toggle('on',j===k);}); },k*1300)); }); }
    else pages.forEach(function(im,j){im.classList.toggle('on',j===0);});
    if(n===4&&!paused){ steps.forEach(function(s,k){ s.classList.toggle('done',k<1); }); [1,2,3].forEach(function(k){ sub.push(setTimeout(function(){ steps[k].classList.add('done'); },k*700)); }); }
  }
  function start(){ stop(); show(i); timer=setInterval(function(){ i=(i+1)%tiles.length; show(i); },4200); }
  function stop(){ clearInterval(timer); timer=null; clearSub(); vid.pause(); }
  function label(){ btn.textContent=paused?'Play':'Pause'; btn.setAttribute('aria-label',(paused?'Play':'Pause')+' the hero animation'); }
  btn.addEventListener('click',function(){ paused=!paused; paused?stop():start(); label(); });
  new IntersectionObserver(function(es){ if(paused) return; es[0].isIntersecting?start():stop(); },{threshold:0.2}).observe(document.querySelector('.fv'));
  label(); if(paused){ tiles.forEach(function(t){t.classList.add('on');}); }
})();
'''

def build(fname, hero, css, js, active, title):
    s = base
    s = re.sub(r'<section id="hero">.*?\n</section>', lambda m: hero, s, count=1, flags=re.S)
    s = re.sub(r'<!-- Google tag \(gtag\.js\) -->.*?</script>\s*<script>.*?</script>', '', s, count=1, flags=re.S)
    s = s.replace('<title>Falcone Creative Services</title>', '<title>Hero mockup: %s</title>' % title, 1)
    s = s.replace('<meta name="viewport"', '<meta name="robots" content="noindex">\n<meta name="viewport"', 1)
    s = s.replace('</head>', '<style>' + SWITCH_CSS + css + '</style>\n</head>', 1)
    s = s.replace('</body>', switch(active) + '\n<script>' + js + '</script>\n</body>', 1)
    if '—' in hero + css: raise SystemExit('em dash in ' + fname)
    (OUT / fname).write_text(s)
    print('built', fname)

build('hero-1-window.html', H1, C1, J1, 0, 'The bulb is the window')
build('hero-2-lights-on.html', H2, C2, J2, 1, 'The bulb turns on')
build('hero-3-five.html', H3, C3, J3, 2, 'Five at once')
