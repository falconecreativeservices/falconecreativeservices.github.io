// Pages set window.fcsCalm in <head>; this fallback covers any page that doesn't.
window.fcsCalm=window.fcsCalm||function(){return window.matchMedia('(prefers-reduced-motion:reduce)').matches;};


(function(){
  var rm = window.fcsCalm();
  // Cursor — instant tracking
  var cur = document.getElementById('cur');
  if(cur){
    document.addEventListener('mousemove', function(e){
      // -50% keeps the dot centered on the pointer at any size (8px default, 18px over links)
      cur.style.transform = 'translate(calc(' + e.clientX + 'px - 50%),calc(' + e.clientY + 'px - 50%))';
    }, {passive:true});
    var chDepth=0;
    function enterCh(){chDepth++;document.body.classList.add('ch');}
    function leaveCh(){if(--chDepth<=0){chDepth=0;document.body.classList.remove('ch');}}
    document.querySelectorAll('a,.dg-item,.news-card,.project,.vpath').forEach(function(el){
      el.addEventListener('mouseenter',enterCh);
      el.addEventListener('mouseleave',leaveCh);
    });
    document.querySelectorAll('button,.btn-p,.btn-s,.section-btn,.nav-cta').forEach(function(el){
      el.addEventListener('mouseenter',function(){document.body.classList.add('cb');});
      el.addEventListener('mouseleave',function(){document.body.classList.remove('cb');});
    });
    var navEl=document.getElementById('nav');
    if(navEl){
      navEl.addEventListener('mouseenter',function(){document.body.classList.add('cn');});
      navEl.addEventListener('mouseleave',function(){document.body.classList.remove('cn');});
    }
    // Navy cursor over light backgrounds: look at what's actually under the pointer (paper sections, white
    // cards, photos, the dark preview panels) instead of guessing by section. Checked once per frame.
    var bgCache=new WeakMap(),pend=false,px=0,py=0;
    function lightUnder(el){
      for(var n=el;n&&n!==document.documentElement;n=n.parentElement){
        var v=bgCache.get(n);
        if(v===undefined){
          v=null;
          if(n.tagName==='IMG'||n.tagName==='VIDEO'||n.tagName==='IFRAME') v=false;
          else{
            var m=getComputedStyle(n).backgroundColor.match(/[\d.]+/g);
            if(m&&(m.length<4||+m[3]>0.5)) v=(0.299*m[0]+0.587*m[1]+0.114*m[2])>150;
            else if(getComputedStyle(n).backgroundImage.indexOf('url(')>-1) v=false; // a photo behind it; thin gradient underlines don't count
          }
          bgCache.set(n,v);
        }
        if(v!==null) return v;
      }
      return false;
    }
    document.addEventListener('mousemove',function(e){
      px=e.clientX;py=e.clientY;
      if(pend) return; pend=true;
      requestAnimationFrame(function(){pend=false;var t=document.elementFromPoint(px,py);document.body.classList.toggle('cl',!!t&&lightUnder(t));});
    });
  }
  // Nav elevation
  var nav = document.getElementById('nav');
  window.addEventListener('scroll', function(){
    nav.classList.toggle('elevated', window.scrollY > 60);
  }, {passive:true});
  // Video hover (desktop) / autoplay-on-scroll (touch)
  var noHover = window.matchMedia('(hover:none)').matches;
  [{'p':'vp-int','v':'vid-int'},{'p':'vp-pro','v':'vid-pro'}].forEach(function(o){
    var panel = document.getElementById(o.p), vid = document.getElementById(o.v);
    if(!panel||!vid||rm) return;
    new IntersectionObserver(function(en){
      if(en[0].isIntersecting){
        vid.preload='auto';
        if(noHover) vid.play().catch(function(){});
      } else {
        if(noHover) vid.pause();
      }
    },{threshold:0.3}).observe(panel);
    if(!noHover){
      panel.addEventListener('mouseenter',function(){vid.play().catch(function(){});});
      panel.addEventListener('mouseleave',function(){vid.pause();});
      panel.addEventListener('focus',function(){vid.play().catch(function(){});});
      panel.addEventListener('blur',function(){vid.pause();});
    }
  });
  // Lightbox
  var lb=document.getElementById('lightbox'),lbv=document.getElementById('lb-video'),
      lbt=document.getElementById('lb-title'),lbc=document.getElementById('lb-close'),lf=null;
  function openLb(title,src){lf=document.activeElement;lbt.textContent=title;lbv.src=src;lb.classList.add('open');document.body.style.overflow='hidden';lbc.focus();}
  function closeLb(){lb.classList.remove('open');lbv.pause();lbv.src='';document.body.style.overflow='';if(lf)lf.focus();}
  document.querySelectorAll('.vpath-play').forEach(function(btn){
    btn.addEventListener('click',function(){
      var p=btn.closest('.vpath'),v=p.querySelector('video'),t=p.querySelector('.vpath-title');
      if(v&&t) openLb(t.textContent.trim().replace(/\s+/g,' '),v.src||v.getAttribute('src'));
    });
    btn.addEventListener('keydown',function(e){if(e.key==='Enter'||e.key===' '){e.preventDefault();btn.click();}});
  });
  if(lb){
    lbc.addEventListener('click',closeLb);
    lb.addEventListener('click',function(e){if(e.target===lb)closeLb();});
    document.addEventListener('keydown',function(e){if(e.key==='Escape'&&lb.classList.contains('open'))closeLb();});
  }

  // Looping video panels (.loop-video): play while on screen, pause off screen, never autoplay when the visitor
  // asked for less motion; the button pauses or plays and remembers that choice for the panel.
  document.querySelectorAll('.loop-video').forEach(function(fig){
    var v=fig.querySelector('video'),b=fig.querySelector('.lv-toggle');if(!v||!b)return;
    var calm=window.fcsCalm&&window.fcsCalm(),held=calm,seen=false;
    function load(){if(!v.src&&v.getAttribute('data-src'))v.src=v.getAttribute('data-src');}
    function label(){var p=v.paused;b.textContent=p?'Play':'Pause';b.setAttribute('aria-label',p?'Play the animation':'Pause the animation');}
    function sync(){if(seen&&!held){load();v.play().catch(function(){});}else if(!v.paused)v.pause();label();}
    b.addEventListener('click',function(){held=!v.paused;if(!held){load();v.play().catch(function(){});}else v.pause();});
    v.addEventListener('play',label);v.addEventListener('pause',label);
    new IntersectionObserver(function(es){seen=es[0].isIntersecting;sync();},{threshold:0.35}).observe(fig);
    label();
  });

  // Films ([data-yt]): open in a player on the page. YouTube loads only when one is opened; the link
  // underneath still goes to YouTube if scripts are off.
  var ytBtns=document.querySelectorAll('[data-yt]');
  if(ytBtns.length&&window.HTMLDialogElement){
    var ytd=document.createElement('dialog');ytd.className='ytd';ytd.setAttribute('aria-label','Video');
    ytd.innerHTML='<button type="button" class="ytd-close">Close</button><div class="ytd-frame"></div>';
    document.body.appendChild(ytd);
    var ytFrame=ytd.querySelector('.ytd-frame'),ytFrom=null;
    ytd.querySelector('.ytd-close').addEventListener('click',function(){ytd.close();});
    ytd.addEventListener('click',function(e){if(e.target===ytd)ytd.close();});
    ytd.addEventListener('close',function(){ytFrame.innerHTML='';document.body.style.overflow='';if(ytFrom)ytFrom.focus();});
    ytBtns.forEach(function(b){b.addEventListener('click',function(e){
      e.preventDefault();ytFrom=b;
      var f=document.createElement('iframe');
      f.src='https://www.youtube-nocookie.com/embed/'+encodeURIComponent(b.getAttribute('data-yt'))+'?autoplay=1&rel=0';
      f.title=b.getAttribute('data-title')||'Video';f.allow='autoplay; encrypted-media; fullscreen';f.setAttribute('allowfullscreen','');
      ytFrame.innerHTML='';ytFrame.appendChild(f);document.body.style.overflow='hidden';ytd.showModal();
    });});
  }

  // Equalize testimonial card heights to tallest card
  function equalizeTestimonials(){
    var cards=document.querySelectorAll('.testimonial-card');
    if(!cards.length) return;
    cards.forEach(function(c){c.style.height='';});
    if(window.innerWidth<=1024) return;
    var maxH=0;
    cards.forEach(function(c){if(c.offsetHeight>maxH)maxH=c.offsetHeight;});
    if(maxH>0) cards.forEach(function(c){c.style.height=maxH+'px';});
  }
  if(document.fonts){document.fonts.ready.then(equalizeTestimonials);}
  else{window.addEventListener('load',equalizeTestimonials);}
  var eqTimer;
  window.addEventListener('resize',function(){clearTimeout(eqTimer);eqTimer=setTimeout(equalizeTestimonials,150);},{passive:true});

  // Scroll reveal — add class names here to animate new elements on any page.
  // rev(selector, staggerMs) — stagger staggers children by index.
  // Elements already carrying 'reveal' are skipped (safe to call multiple times).
  if(!rm){
    var revObs=new IntersectionObserver(function(entries){
      entries.forEach(function(e){
        if(e.isIntersecting){e.target.classList.add('in');revObs.unobserve(e.target);}
      });
    },{rootMargin:'0px 0px -48px 0px',threshold:0.08});
    function rev(sel,stagger){
      document.querySelectorAll(sel).forEach(function(el,i){
        if(el.classList.contains('reveal'))return;
        el.classList.add('reveal');
        if(stagger)el.style.transitionDelay=Math.min(i*stagger,400)+'ms';
        revObs.observe(el);
      });
    }
    // Homepage: staggered section header groups (run first to claim elements before generic pass)
    rev('#services .eyebrow,#services .h-sec,#services .body-lg',80);
    rev('#video .eyebrow,#video .h-sec',80);
    rev('#web .eyebrow,#web .h-sec',80);
    rev('#design .eyebrow,#design .h-sec',80);
    rev('#testimonials .eyebrow,#testimonials .h-sec',80);
    rev('#newsworthy .eyebrow,#newsworthy .h-sec',80);
    rev('#contact .eyebrow,#contact h2,#contact p,#contact .btn-p',80);
    rev('.as-headline,.as-body',80);
    rev('.as-block',100);
    rev('.section-btn-wrap',0);
    rev('.dg-item',80);
    rev('.testimonial-card',90);
    rev('.news-card',80);
    rev('.vpath',90);
    rev('.project',0);
    // All pages: page hero
    // full-screen heroes run their own entrance (below); only the short heroes use the plain reveal
    rev('.page-hero:not(.full) h1,.page-hero:not(.full) .eyebrow',80);
    rev('.page-hero:not(.full) .page-hero-sub',0);
    // All pages: generic section headers (skip already-claimed above)
    rev('.eyebrow',0);
    rev('.h-sec,.h-disp',0);
    // About page
    rev('.chapter-inner',0);
    // Services overview (section header, then its framed panel)
    rev('.ch-head',0);
    rev('.stage',0);
    // Services: video
    rev('.reel-panel',90);
    // Services: web
    rev('.tier-card',90);
    rev('.project-card',0);
    // Services: content
    rev('.ct-row',60);
    // Services: design
    rev('.sample',80);
    // Services: strategy
    rev('.offering',80);
    // Work + blog
    rev('.wk-client',80);
    rev('.wk-film',60);
    // Project pages
    rev('.pj-prose,.pj-list,.pj-quote,.pj-next',0);
    rev('.pj-block',0);
    rev('.blog-card',80);
    // Rail labels (all pages)
    rev('.rail-label',0);
  }

  // Design grid masonry — shortest-column placement so items always pack to the top
  function masonryDesignGrid(){
    var grid=document.querySelector('.design-grid');
    if(!grid) return;
    var items=Array.from(grid.querySelectorAll('.dg-item'));
    if(!items.length) return;
    // Reset to auto so getBoundingClientRect gives correct widths
    items.forEach(function(it){it.style.gridColumn='';it.style.gridRow='';});
    var rowUnit=4, rowGap=14;
    var numCols=window.innerWidth<=640?1:window.innerWidth<=1024?2:3;
    var colH=new Array(numCols).fill(0);
    items.forEach(function(it){
      var img=it.querySelector('img');
      if(!img||!img.naturalWidth) return;
      var span=it.classList.contains('dg-spread')?Math.min(2,numCols):1;
      var w=it.getBoundingClientRect().width;
      var h=w*(img.naturalHeight/img.naturalWidth);
      var rowSpan=Math.ceil((h+rowGap)/(rowUnit+rowGap));
      // Find starting column whose max height across spanned cols is lowest
      var bestCol=0, bestH=Infinity;
      for(var c=0;c<=numCols-span;c++){
        var top=0;
        for(var s=0;s<span;s++) top=Math.max(top,colH[c+s]);
        if(top<bestH){bestH=top;bestCol=c;}
      }
      it.style.gridColumn=(bestCol+1)+' / span '+span;
      it.style.gridRow=(bestH+1)+' / span '+rowSpan;
      for(var s=0;s<span;s++) colH[bestCol+s]=bestH+rowSpan;
    });
  }
  window.addEventListener('load',masonryDesignGrid);
  window.addEventListener('resize',function(){requestAnimationFrame(masonryDesignGrid);},{passive:true});
  document.querySelectorAll('.dg-item img').forEach(function(img){
    if(!img.complete) img.addEventListener('load',function(){requestAnimationFrame(masonryDesignGrid);});
  });
})();

// Hamburger menu
(function(){
  var burger=document.querySelector('.nav-burger');
  var menu=document.getElementById('mobile-menu');
  if(!burger||!menu) return;
  burger.addEventListener('click',function(){
    var open=burger.classList.toggle('is-open');
    burger.setAttribute('aria-expanded',String(open));
    menu.classList.toggle('is-open');
    menu.setAttribute('aria-hidden',String(!open));
  });
  menu.querySelectorAll('a').forEach(function(a){
    a.addEventListener('click',function(){
      burger.classList.remove('is-open');
      burger.setAttribute('aria-expanded','false');
      menu.classList.remove('is-open');
      menu.setAttribute('aria-hidden','true');
    });
  });
})();

// Active nav link
(function(){
  var path=window.location.pathname;
  function mark(sel){document.querySelectorAll(sel).forEach(function(a){a.classList.add('is-active');});}
  if(path.indexOf('/services')===0){
    mark('.nav-links>.nav-item>a[href="/services/"]');
    mark('.mobile-menu>a[href="/services/"]');
  } else if(path.indexOf('/about')===0){
    mark('.nav-links a[href="/about/"]');
    mark('.mobile-menu>a[href="/about/"]');
  } else if(path.indexOf('/work')===0){
    mark('.nav-links a[href="/work/"]');
    mark('.mobile-menu>a[href="/work/"]');
  } else if(path.indexOf('/blog')===0){
    mark('.nav-links a[href="/blog/"]');
    mark('.mobile-menu>a[href="/blog/"]');
  }
})();

// Image loading: tone the slot while a photo loads, then fade the photo in.
// Skips logos/marks (transparent), images already loaded, and images with their own opacity rules.
(function(){
  var reduce=window.fcsCalm();
  [].forEach.call(document.images,function(img){
    if(img.complete && img.naturalWidth) return;
    if(/logo|mark|favicon/i.test(img.getAttribute('src')||'')) return;
    if(img.closest('nav,footer,.mobile-menu')) return;
    var p=img.parentElement, solo=!!p && p!==document.body && p.children.length===1;
    var slot=solo?p:img;
    var fade=solo && !reduce && getComputedStyle(img).opacity==='1';
    slot.classList.add('img-wait');
    if(fade) img.classList.add('img-fade');
    img.addEventListener('load',function(){
      slot.classList.remove('img-wait');
      if(!fade) return;
      requestAnimationFrame(function(){img.classList.add('img-in');});
      setTimeout(function(){img.classList.remove('img-fade','img-in');},600);
    },{once:true});
    img.addEventListener('error',function(){slot.classList.remove('img-wait');img.classList.remove('img-fade');},{once:true});
  });
})();

// Autoplaying YouTube walkthroughs: each gets a Pause/Play button (moving video needs a way to stop it).
// With less motion asked for, they load paused instead, and the button says Play.
(function(){
  var calm=window.fcsCalm();
  // the homepage holds its embeds in data-src until the hero intro has finished, then loads them
  [].forEach.call(document.querySelectorAll('iframe[src*="autoplay=1"],iframe[data-src*="autoplay=1"]'),function(f){
    var attr=f.hasAttribute('data-src')?'data-src':'src';
    if(calm) f.setAttribute(attr,f.getAttribute(attr).replace('autoplay=1','autoplay=0'));
    if(f.getAttribute(attr).indexOf('enablejsapi=1')<0) return;
    var box=f.parentElement, playing=!calm;
    box.classList.add('yt-box');
    var btn=document.createElement('button');
    btn.type='button'; btn.className='yt-toggle';
    var name=(f.getAttribute('title')||'video');
    function label(){ btn.textContent=playing?'Pause':'Play'; btn.setAttribute('aria-label',(playing?'Pause ':'Play ')+name); }
    btn.addEventListener('click',function(e){
      e.preventDefault(); e.stopPropagation();
      playing=!playing;
      f.contentWindow.postMessage(JSON.stringify({event:'command',func:playing?'playVideo':'pauseVideo',args:[]}),'*');
      label();
    });
    btn.addEventListener('mouseenter',function(){document.body.classList.add('cb');});
    btn.addEventListener('mouseleave',function(){document.body.classList.remove('cb');});
    label();
    box.appendChild(btn);
  });
})();

// Display settings (footer): standard cursor and reduce motion, saved on this device.
(function(){
  var KEY='fcs-display', root=document.documentElement;
  function load(){try{return JSON.parse(localStorage.getItem(KEY)||'{}');}catch(e){return {};}}
  function save(p){try{localStorage.setItem(KEY,JSON.stringify(p));}catch(e){}}
  var dlg=null;
  function build(){
    var osCalm=window.matchMedia('(prefers-reduced-motion:reduce)').matches;
    dlg=document.createElement('dialog');
    dlg.className='ds';
    dlg.setAttribute('aria-labelledby','ds-title');
    dlg.innerHTML=
      '<h2 id="ds-title">Display settings</h2>'+
      '<p class="ds-intro">Saved on this device.</p>'+
      '<label class="ds-row"><span><b id="ds-cur-l">Standard cursor</b><span id="ds-cur-d">Use your normal pointer instead of the site\u2019s dot.</span></span>'+
        '<input type="checkbox" role="switch" data-k="cursor" aria-labelledby="ds-cur-l" aria-describedby="ds-cur-d"></label>'+
      '<label class="ds-row"><span><b id="ds-mo-l">Reduce motion</b><span id="ds-mo-d">'+(osCalm?'Already on, because your device asks for less motion.':'Stops autoplaying video and animations. The page refreshes to apply it.')+'</span></span>'+
        '<input type="checkbox" role="switch" data-k="calm" aria-labelledby="ds-mo-l" aria-describedby="ds-mo-d"'+(osCalm?' checked disabled':'')+'></label>'+
      '<div class="ds-foot"><a href="/accessibility/">Accessibility statement</a><button type="button" class="ds-close">Done</button></div>';
    document.body.appendChild(dlg);
    var p=load();
    [].forEach.call(dlg.querySelectorAll('input[data-k]'),function(box){
      var k=box.getAttribute('data-k');
      if(!box.disabled) box.checked=!!p[k];
      box.addEventListener('change',function(){
        var q=load(); q[k]=box.checked; save(q);
        if(k==='cursor'){ root.classList.toggle('a11y-cursor',box.checked); }
        if(k==='calm'){ root.classList.toggle('a11y-calm',box.checked); setTimeout(function(){location.reload();},350); }
      });
    });
    dlg.querySelector('.ds-close').addEventListener('click',function(){dlg.close();});
    // click on the backdrop closes it
    dlg.addEventListener('click',function(e){ if(e.target===dlg) dlg.close(); });
    // the dialog sits above the custom cursor, so show the normal pointer while it's open
    dlg.addEventListener('close',function(){ root.classList.remove('ds-open'); });
  }
  [].forEach.call(document.querySelectorAll('[data-display-settings]'),function(btn){
    btn.addEventListener('click',function(){
      if(!dlg) build();
      root.classList.add('ds-open');
      document.body.classList.remove('cb','ch');
      dlg.showModal();
    });
  });
})();

/* Full-screen hero entrance: the headline comes in, the screw base builds just under it, its hairlines shoot out,
   then it drops to its place and uncovers the intro text on the way (anything after the divider, like a project's
   facts, follows). Visitors who asked for less motion get the finished hero with no movement. */
(function(){
  var hero=document.querySelector('.page-hero.full'); if(!hero) return;
  var rule=hero.querySelector('.screw-rule'); if(!rule||!rule.animate) return;
  var col=rule.parentElement, h1=col.querySelector('h1'); if(!h1) return;
  var kids=[].slice.call(col.children), iH=kids.indexOf(h1), iR=kids.indexOf(rule);
  var lead=kids.slice(0,iH+1), mid=kids.slice(iH+1,iR), tail=kids.slice(iR+1);
  var calm=window.fcsCalm&&window.fcsCalm();
  if(calm) return;
  // hold everything at its starting point right away, so nothing shows in its final place first
  hero.classList.add('hero-seq');
  lead.concat(mid,tail).forEach(function(el){el.style.opacity='0';});
  rule.style.opacity='0';
  var lines=rule.querySelectorAll('.sr-line'), pieces=rule.querySelectorAll('.sr-screw path');
  // Motion tokens (shared rhythm): 'out' decelerates into place; springs come from real damped-spring physics so
  // the burst and the landing settle naturally. Browsers without linear() easing get the 'out' curve instead.
  var out='cubic-bezier(.22,1,.36,1)';
  function spring(damping){ // 0..1 progress of a damped spring, sampled into a CSS linear() curve
    if(!(window.CSS&&CSS.supports&&CSS.supports('animation-timing-function','linear(0, 1)'))) return out;
    var w=2*Math.PI, z=damping, wd=w*Math.sqrt(1-z*z), end=1, pts=[];
    for(var t=0;t<6;t+=0.01){var x=1-Math.exp(-z*w*t)*(Math.cos(wd*t)+(z*w/wd)*Math.sin(wd*t));if(Math.abs(1-x)>0.002)end=t;}
    for(var k=0;k<=48;k++){var tt=end*k/48;pts.push((1-Math.exp(-z*w*tt)*(Math.cos(wd*tt)+(z*w/wd)*Math.sin(wd*tt))).toFixed(4));}
    pts[pts.length-1]='1'; return 'linear('+pts.join(',')+')';
  }
  var burst=spring(0.62), land=spring(0.78);
  function go(){
    // how far above its place the divider starts: tucked just under the headline
    var gap=Math.round(parseFloat(getComputedStyle(h1).fontSize)*0.45);
    var off=Math.max(0,Math.round(rule.getBoundingClientRect().top-h1.getBoundingClientRect().bottom-gap));
    // One continuous motion, each step overlapping the last:
    //   headline rises in -> the top two pieces of the screw base settle -> the bottom piece drops, hits and
    //   bounces -> the hit is the force that fires the hairlines out (spring, slight overshoot) -> once the
    //   lines are fully out, the whole divider drops to its place (spring landing), uncovering the intro.
    // The pieces live in the logo's own units, about 5x smaller on screen (45 units is about 9px).
    var LAST=460, HIT=0.36, RELEASE=0.42;
    var T={lead:0,build:170,step:70,fallDur:880};
    T.last=T.build+2*T.step;                         // bottom piece starts dropping
    T.impact=T.last+Math.round(LAST*HIT);            // it hits
    T.shoot=T.last+Math.round(LAST*RELEASE);         // the hit pushes the lines out as it bounces
    T.lineDur=680;
    T.fall=T.shoot+Math.round(T.lineDur*0.9);        // the drop waits for the lines to fully extend and settle
    T.tail=T.fall+Math.round(T.fallDur*0.55);
    lead.forEach(function(el,i){el.style.opacity='';el.animate([{opacity:0,transform:'translateY(14px)'},{opacity:1,transform:'none'}],{duration:520,delay:T.lead+i*50,easing:out,fill:'both'});});
    rule.style.opacity='';
    [].forEach.call(pieces,function(p,i){
      if(i<pieces.length-1){
        p.animate([{opacity:0,transform:'translateY(-45px)'},{opacity:1,transform:'none'}],{duration:300,delay:T.build+i*T.step,easing:out,fill:'both'});
        // knocked down a hair by the bottom piece's impact
        p.animate([{transform:'none'},{transform:'translateY(9px)',offset:0.3},{transform:'none'}],{duration:240,delay:T.impact,easing:out,composite:'add'});
      } else {
        // falls, hits, bounces up a little, taps down once more and settles (no squash)
        p.animate([
          {opacity:0,transform:'translateY(-80px)',easing:'cubic-bezier(.5,0,1,.6)'},   // falls, speeding up
          {opacity:1,transform:'translateY(0)',offset:HIT,easing:'cubic-bezier(.2,.7,.4,1)'},   // hits
          {transform:'translateY(-9px)',offset:0.56,easing:'cubic-bezier(.6,0,.8,.4)'},          // bounces up, staying clear of the piece above
          {transform:'translateY(0)',offset:0.74,easing:'cubic-bezier(.2,.7,.4,1)'},             // lands again
          {transform:'translateY(-3px)',offset:0.84,easing:'cubic-bezier(.6,0,.8,.4)'},          // small tap
          {opacity:1,transform:'translateY(0)',offset:0.92},
          {opacity:1,transform:'none'}
        ],{duration:LAST,delay:T.last,fill:'both'});
      }
    });
    [].forEach.call(lines,function(l){l.animate([{transform:'scaleX(0)'},{transform:'scaleX(1)'}],{duration:T.lineDur,delay:T.shoot,easing:burst,fill:'both'});});
    rule.animate([{transform:'translateY('+(-off)+'px)'},{transform:'none'}],{duration:T.fallDur,delay:T.fall,easing:land,fill:'both'});
    mid.forEach(function(el){el.style.opacity='';el.animate([{opacity:0,clipPath:'inset(0 0 100% 0)'},{opacity:1,clipPath:'inset(0 0 0 0)'}],{duration:Math.round(T.fallDur*0.8),delay:T.fall+40,easing:out,fill:'both'});});
    tail.forEach(function(el,i){el.style.opacity='';el.animate([{opacity:0,transform:'translateY(12px)'},{opacity:1,transform:'none'}],{duration:520,delay:T.tail+i*50,easing:out,fill:'both'});});
  }
  // measure after the fonts settle so the headline's height is final
  (document.fonts&&document.fonts.ready?document.fonts.ready:Promise.resolve()).then(function(){requestAnimationFrame(go);});
})();

/* Posts and project pages: the small bulb in the top bar fills with light as you read, and is full when the story ends
   (the big bulb on the year-in-review post, the bulb base on the other posts, the last section on project pages). Calm mode leaves the logo as is. */
(function(){
  var img=document.querySelector('#nav .nav-logo img'),top=document.querySelector('.mkw'),end=top||document.querySelector('.post-inner')||(/^\/work\/[^\/]+/.test(location.pathname)&&[].slice.call(document.querySelectorAll('.pj-sec')).pop());
  if(!img||!end||window.fcsCalm()) return;
  var box=document.createElement('span'),lit=img.cloneNode(),last=-1,due=false;
  box.className='nl-bulb'; lit.className='nl-lit'; lit.alt='';
  img.parentNode.insertBefore(box,img); box.appendChild(img); box.appendChild(lit);
  function set(){
    due=false;
    var r=end.getBoundingClientRect(),goal=Math.min((top?r.top:r.bottom-60)+scrollY-innerHeight*0.7,document.documentElement.scrollHeight-innerHeight);
    var p=Math.round(Math.max(0,Math.min(1,goal>0?scrollY/goal:1))*100)/100;
    if(p!==last){last=p;box.style.setProperty('--rp',p);}
  }
  function ask(){if(!due){due=true;requestAnimationFrame(set);}}
  addEventListener('scroll',ask,{passive:true}); addEventListener('resize',ask); addEventListener('load',ask); set();
})();
