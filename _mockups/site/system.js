// FCS page system behaviors (mockups). Every block checks for its markup first.
(function(){
  var reduce = window.matchMedia('(prefers-reduced-motion:reduce)').matches;
  var body = document.body;
  // custom-cursor grow for non-link controls (main.js binds links at load)
  function hoverGrow(el){
    el.addEventListener('mouseenter',function(){body.classList.remove('cb');body.classList.add('ch');});
    el.addEventListener('mouseleave',function(){body.classList.remove('ch');});
  }

  // ── YouTube facades: a thumbnail until clicked, then the player ──
  function ytLoad(box){
    var id = box.getAttribute('data-yt');
    var title = box.getAttribute('data-title') || 'Video';
    var f = document.createElement('iframe');
    f.src = 'https://www.youtube-nocookie.com/embed/' + id + '?autoplay=1&rel=0';
    f.title = title;
    f.allow = 'autoplay; encrypted-media; picture-in-picture; fullscreen';
    f.allowFullscreen = true;
    box.innerHTML = '';
    box.appendChild(f);
  }
  function ytSet(box, id, title){
    box.setAttribute('data-yt', id);
    box.setAttribute('data-title', title);
    box.innerHTML = '<img src="https://img.youtube.com/vi/' + id + '/maxresdefault.jpg" alt="" loading="lazy" width="1280" height="720">' +
      '<button type="button" class="yt-play" aria-label="Play ' + title.replace(/"/g,'&quot;') + '"><span>Play video</span></button>';
    var b = box.querySelector('.yt-play');
    b.addEventListener('click', function(){ ytLoad(box); });
    hoverGrow(b);
  }
  [].forEach.call(document.querySelectorAll('.yt[data-yt]'), function(box){
    ytSet(box, box.getAttribute('data-yt'), box.getAttribute('data-title') || 'video');
  });

  // ── index + preview: hover, focus or tap picks the row ──
  [].forEach.call(document.querySelectorAll('.idx'), function(idx){
    var rows = [].slice.call(idx.querySelectorAll('.idx-row'));
    var shots = [].slice.call(idx.querySelectorAll('.idx-preview>img,.idx-preview>.idx-card'));
    var player = idx.querySelector('.idx-preview .yt');
    var parts = idx.parentNode.querySelector('.yt-parts');
    var meta = idx.parentNode.querySelector('.vid-meta');
    var act = function(i, fromTap){
      rows.forEach(function(r,j){var on=(j===i); r.classList.toggle('is-active',on); if(r.tagName==='BUTTON') r.setAttribute('aria-pressed', on?'true':'false');});
      shots.forEach(function(im,j){im.classList.toggle('on', j===i);});
      if(player){
        var r = rows[i], vids = JSON.parse(r.getAttribute('data-vids'));
        if(player.getAttribute('data-row') !== String(i)){
          player.setAttribute('data-row', i);
          ytSet(player, vids[0][0], vids[0][1]);
          if(meta){ meta.querySelector('.mono').textContent = r.getAttribute('data-type'); meta.querySelector('h3').textContent = r.querySelector('.idx-name').textContent; meta.querySelector('p').textContent = r.getAttribute('data-desc'); }
          if(parts){
            parts.innerHTML = '';
            parts.hidden = vids.length < 2;
            vids.forEach(function(v,k){
              var c = document.createElement('button');
              c.type='button'; c.className='chip'; c.textContent=v[1]; c.setAttribute('aria-pressed', k===0?'true':'false');
              c.addEventListener('click', function(){
                [].forEach.call(parts.children,function(x){x.setAttribute('aria-pressed','false');});
                c.setAttribute('aria-pressed','true'); ytSet(player, v[0], v[1]);
              });
              hoverGrow(c);
              parts.appendChild(c);
            });
          }
        }
        if(fromTap && window.innerWidth <= 900){ player.scrollIntoView({behavior: reduce?'auto':'smooth', block:'center'}); }
      }
    };
    rows.forEach(function(r,i){
      if(!player) ['mouseenter','focus'].forEach(function(ev){r.addEventListener(ev,function(){act(i);});});
      if(r.tagName==='BUTTON'){ r.addEventListener('click',function(){act(i,true);}); hoverGrow(r); }
    });
    if(player) act(0);
  });

  // ── reels: poster until clicked, then plays with sound and controls; pauses offscreen ──
  [].forEach.call(document.querySelectorAll('.reel-media'), function(m){
    var v = m.querySelector('video'), b = m.querySelector('.yt-play');
    if(!v || !b) return;
    hoverGrow(b);
    b.addEventListener('click', function(){
      b.hidden = true; v.controls = true; v.muted = false;
      v.play().catch(function(){ b.hidden = false; });
    });
    new IntersectionObserver(function(es){ if(!es[0].isIntersecting && !v.paused) v.pause(); },{threshold:0.2}).observe(v);
  });

  // ── sticky story index: the frame nearest the middle of the screen is "on" ──
  var links = [].slice.call(document.querySelectorAll('.hz-steps a')), frames = [].slice.call(document.querySelectorAll('.hz-frame'));
  if(links.length && frames.length){
    var pick = function(){
      var mid = window.innerHeight/2, best = null, bd = Infinity;
      frames.forEach(function(f){var r=f.getBoundingClientRect(); if(r.bottom>0 && r.top<window.innerHeight){var d=Math.abs((r.top+r.bottom)/2-mid); if(d<bd){bd=d; best=f;}}});
      if(best){var id='#'+best.id; links.forEach(function(a){a.classList.toggle('on', a.getAttribute('href')===id);});}
    };
    var th=[]; for(var i=0;i<=20;i++) th.push(i/20);
    var fo = new IntersectionObserver(pick,{threshold:th});
    frames.forEach(function(f){fo.observe(f);});
  }

  // ── work filters ──
  var fbtns = [].slice.call(document.querySelectorAll('.filters .chip'));
  if(fbtns.length){
    var items = [].slice.call(document.querySelectorAll('.wk'));
    var status = document.getElementById('wk-status');
    fbtns.forEach(function(b){
      var f = b.getAttribute('data-f');
      var n = f==='all' ? items.length : items.filter(function(it){return it.getAttribute('data-cat').indexOf(f)>-1;}).length;
      b.insertAdjacentHTML('beforeend','<span class="n">'+n+'</span>');
      hoverGrow(b);
      b.addEventListener('click', function(){
        fbtns.forEach(function(x){x.setAttribute('aria-pressed', x===b?'true':'false');});
        var shown = 0;
        items.forEach(function(it){var on = f==='all' || it.getAttribute('data-cat').indexOf(f)>-1; it.hidden = !on; if(on) shown++;});
        if(status) status.textContent = 'Showing ' + shown + ' project' + (shown===1?'':'s') + (f==='all'?'':' tagged ' + b.firstChild.textContent.trim());
      });
    });
  }

  // ── flip-book ──
  var catalog = document.getElementById('drCatalog');
  if(catalog){
    var BASE = '/PDFs/Don%20Ruperto%20Product%20Catalog/Don%20Ruperto%20Product%20Catalog%20copy';
    var PAGES = [BASE + '.jpg']; for (var n = 2; n <= 14; n++) PAGES.push(BASE + n + '.jpg');
    var SPREADS = [[0]]; for (var k = 1; k <= PAGES.length - 2; k += 2) SPREADS.push([k, k + 1]); SPREADS.push([PAGES.length - 1]);
    var spine = catalog.querySelector('.flip-spine'), prevBtn = document.getElementById('drPrev'), nextBtn = document.getElementById('drNext'), numEl = document.getElementById('drNum');
    var spreadEls = [], at = 0;
    var label = function(i){ if(i===0) return 'Cover'; if(i===SPREADS.length-1) return 'Back cover'; return 'Pages ' + (SPREADS[i][0]+1) + ' and ' + (SPREADS[i][1]+1); };
    var go = function(n){
      var leaving = spreadEls[at];
      leaving.classList.remove('active'); leaving.classList.add('going-out');
      setTimeout(function(){leaving.classList.remove('going-out');}, 300);
      at = n; spreadEls[at].classList.add('active'); numEl.textContent = label(at);
      prevBtn.disabled = at===0; nextBtn.disabled = at===spreadEls.length-1;
      spine.style.opacity = SPREADS[at].length===2 ? '1' : '0';
    };
    [prevBtn,nextBtn].forEach(hoverGrow);
    prevBtn.addEventListener('click',function(){ if(at>0) go(at-1); });
    nextBtn.addEventListener('click',function(){ if(at<spreadEls.length-1) go(at+1); });
    catalog.addEventListener('keydown',function(e){ if(e.key==='ArrowRight'&&at<spreadEls.length-1) go(at+1); if(e.key==='ArrowLeft'&&at>0) go(at-1); });
    var build = function(){
      catalog.querySelector('.flip-loading').remove();
      spine.style.opacity = '0';
      SPREADS.forEach(function(pages, si){
        var wrap = document.createElement('div'); wrap.className = 'flip-spread';
        if(pages.length===1) wrap.style.justifyContent = 'center';
        pages.forEach(function(pi){
          var img = document.createElement('img'); img.src = PAGES[pi]; img.alt = label(si) + ' of the Don Ruperto catalog';
          img.loading = si < 2 ? 'eager' : 'lazy';
          img.style.cssText = 'width:50%;height:100%;object-fit:cover;display:block;flex-shrink:0;';
          wrap.appendChild(img);
        });
        catalog.appendChild(wrap); spreadEls.push(wrap);
        if(si===0){ wrap.classList.add('active'); numEl.textContent='Cover'; prevBtn.disabled=true; nextBtn.disabled=SPREADS.length<=1; }
      });
    };
    // build when it gets close to the screen, so 14 large pages don't load with the page
    new IntersectionObserver(function(es,o){ if(es[0].isIntersecting){ o.disconnect(); build(); } },{rootMargin:'400px'}).observe(catalog);
  }

  // ── forms: mockup only, nothing is sent ──
  [].forEach.call(document.querySelectorAll('form.fm'), function(form){
    var btn = form.querySelector('.fm-submit'), err = form.querySelector('.form-error'), done = document.getElementById(form.getAttribute('data-done'));
    hoverGrow(btn);
    form.addEventListener('submit', function(e){
      e.preventDefault();
      if(err){ err.hidden = true; }
      // inline validation: name the missing fields, mark them, move focus to the first
      var bad = [].filter.call(form.elements, function(el){ el.removeAttribute('aria-invalid'); return el.willValidate && !el.checkValidity(); });
      if(bad.length){
        bad.forEach(function(el){ el.setAttribute('aria-invalid','true'); });
        var names = bad.map(function(el){ var l = form.querySelector('label[for="'+el.id+'"]'); return el.getAttribute('data-name') || (l ? l.firstChild.textContent.trim().toLowerCase() : el.name); });
        var emailBad = bad.some(function(el){ return el.type==='email' && el.value; });
        if(err){ err.textContent = emailBad ? 'That email address doesn’t look right.' : 'Still needed: ' + names.join(', ') + '.'; err.hidden = false; }
        bad[0].focus();
        return;
      }
      btn.disabled = true; btn.textContent = 'Sending…';
      setTimeout(function(){
        if(window.location.hash === '#fail' && err){
          btn.disabled = false; btn.innerHTML = btn.getAttribute('data-label');
          err.textContent = 'That didn’t send. Your message is still here, so give it another try in a moment.';
          err.hidden = false; return;
        }
        form.hidden = true; if(done){ done.hidden = false; done.setAttribute('tabindex','-1'); done.focus(); }
      }, 700);
    });
  });
})();
