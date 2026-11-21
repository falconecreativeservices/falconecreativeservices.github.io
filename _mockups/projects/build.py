#!/usr/bin/env python3
"""Builds the project pages at /work/<slug>/index.html from the data below.

The head, nav, mobile menu and footer are copied from the live work/index.html, so the pages always match
the rest of the site. Styles live in style.css (WORK AND PROJECT PAGES); the film player is in main.js.
To add or change a project, edit PROJECTS and run from the site root:  python3 _mockups/projects/build.py
Then add the new page to sitemap.xml and give its card on /work/ the link.

Section order: hero, the ask (paper), what I made (ink), then a quote (paper) when there is one, then
next project + start a project. The last section alternates so light and dark never repeat.
House rules: no em dashes, no arrows, first person, short sentences. Quotes are the clients' own words
already on the site; new facts need Paul's OK."""
import re, html, pathlib

ROOT = pathlib.Path(__file__).resolve().parents[2]
WORK = (ROOT / 'work/index.html').read_text(encoding='utf8')

PLAY = '<span class="pj-play"><svg viewBox="0 0 16 16" aria-hidden="true"><polygon points="3,1 14,8 3,15"/></svg>Play</span>'
mark = (ROOT / '_mockups/bulb/fcs-mark.svg').read_text(encoding='utf8')
SCREW = ''.join('<path d="%s"/>' % re.search(r'<path id="%s" d="([^"]+)"' % p, mark).group(1) for p in ('base1', 'base2', 'base3'))
DIVIDER = ('    <div class="screw-rule" aria-hidden="true"><span class="sr-line l"></span>'
           f'<svg class="sr-screw" viewBox="395 746 232 157">{SCREW}</svg><span class="sr-line r"></span></div>\n')

def img(src, alt, w, h, lazy=True):
    lz = ' loading="lazy"' if lazy else ''
    return f'<img src="{src}" alt="{alt}"{lz} width="{w}" height="{h}">'

def shot(src, alt, w, h):
    return f'<div class="pj-shot">{img(src, alt, w, h)}</div>'

def film(yt, title, src, alt, w, h):
    return (f'<a class="pj-shot pj-video" href="https://youtu.be/{yt}" data-yt="{yt}" data-title="{title}" '
            f'target="_blank" rel="noopener noreferrer">{img(src, alt, w, h)}{PLAY}</a>')

PROJECTS = [
  dict(
    slug='hbz-media', name='HBZ Media', tags='Web · Video · Print · Systems · Copy',
    title='HBZ Media · Work · Falcone Creative Services',
    desc='How I helped HBZ Media, a Boston wedding and brand film company, relaunch: the site, the relaunch film, the print, and the systems behind it.',
    hero='/Images/HBZ Media Zach.webp', hero_pos='center 35%',
    sub='A wedding and brand film company in Boston. When Zach relaunched, I did nearly every piece of it, and we still work together.',
    facts=[('Client', 'Zach Johnson, CEO'), ('Site built on', 'Wix'), ('Working together', 'Since 2023')],
    ask_h='Relaunch the company.<br>Get it organized while we&rsquo;re at it.',
    ask=['Zach brought me on as a creative consultant and to help get HBZ Media organized as a small business.',
         'That meant the public side of a relaunch, the site, the film and the print, and the parts nobody sees: domains, business email, the CRM, billing and the pricing behind it all.'],
    ask_list=['Web redesign and branding', 'Relaunch video series', 'Domains and business email', 'HoneyBook pipeline',
              'Billing and invoicing', 'Copy and pricing guides', 'Blog posts and LinkedIn', 'Monthly consulting'],
    made_h='The site, the film, the print.',
    made=[
      film('6h6BxgHyENM', 'HBZ Media website walkthrough', '/Images/HBZ Media Website.webp', 'HBZ Media website homepage', 1280, 720),
      '<p class="pj-cap">The new site, rebuilt on Wix with HoneyBook connected, so an inquiry turns into a proposal on its own.</p>',
      film('AfR3GpKjJlk', 'HBZ Media relaunch film', '/Images/HBZ Relaunch Film Still.webp', 'Still from the HBZ Media relaunch film', 1280, 720),
      '<p class="pj-cap">The relaunch film, made to introduce the new HBZ to the people who already knew them.</p>',
      '<div class="pj-pages">' + shot('/Images/hbz-collections-spread.webp', 'HBZ Media services and pricing guide cover', 1236, 1600)
        + shot('/Images/hbz-catalog-example.webp', 'HBZ Media wedding brochure spread', 2358, 1540)
        + shot('/Images/hbz-business-card-front.webp', 'HBZ Media business card', 1912, 1130) + '</div>'
        + '<p class="pj-cap">The pricing guide, the brochure and the business card, all in the new identity.</p>',
    ],
    quote=('Over the last year, I brought Paul on to my team for marketing and logistics assistance. He has brought a high level of professionalism to our systems, processes, and our overall presentation.', 'Zach Johnson', 'CEO, HBZ Media'),
    story='/blog/hbz-media-relaunch/',
    card=('/Images/HBZ Media Website.webp', 1280, 720, 'One client, all five services, and still going.'),
  ),
  dict(
    slug='don-ruperto', name='Don Ruperto Cigars', tags='Web · Print · 2026',
    title='Don Ruperto Cigars · Work · Falcone Creative Services',
    desc='A luxury landing page, then an 11-page product catalog, for Don Ruperto, a hand-rolled Honduran cigar line.',
    hero='/Images/Don Ruperto Cigar Hand.webp', hero_pos='center',
    sub='A luxury landing page, then an 11-page catalog, for a hand-rolled Honduran cigar line.',
    facts=[('Client', 'Sheena Pinet, CEO'), ('Built on', 'WordPress and Elementor Pro'), ('Photography', 'Gabriela Berinstein')],
    ask_h='They had a site.<br>It didn&rsquo;t feel like them.',
    ask=['Don Ruperto is a trade-exclusive cigar line with real history behind it, passed from founder to grandson. The old site didn&rsquo;t show any of that.',
         'I spent time inside the brand before I touched anything: the story, the buyers, the look. Then I built a landing page with slow reveals, a custom cursor and a gated catalog download. Custom CSS kept it from feeling like a template.'],
    made_h='The site, then the catalog.',
    made=[
      film('ukTQGYn_d5U', 'Don Ruperto Cigars website walkthrough', '/Images/Don Ruperto Homepage.webp', 'Don Ruperto Cigars landing page', 4164, 2206),
      '<p class="pj-cap">The landing page. Built to feel as refined as the product.</p>',
      '<div class="pj-pages">' + shot('/Images/Don Ruperto Catalog Cover.webp', 'Don Ruperto catalog cover', 900, 1165)
        + shot('/Images/Don Ruperto Catalog History Page.webp', 'Catalog page on the history of Honduran cigars', 900, 1165)
        + shot('/Images/Don Ruperto Catalog Maduro Page.webp', 'Catalog page for the Maduro line', 900, 1165) + '</div>',
      shot('/Images/Don Ruperto Catalog Example.webp', 'Catalog spread for the Connecticut line with its SKU table', 2562, 1654)
        + '<p class="pj-cap">Once the site felt right, the print had to match. Each of the four wrapper lines got a two-page spread and a SKU table for retail buyers.</p>',
    ],
    quote=('His professionalism, attention to detail, and willingness to go above and beyond exceeded our expectations.', 'Sheena Pinet', 'CEO, Don Ruperto Cigars'),
    story='/blog/don-ruperto/',
    card=('/Images/Don Ruperto Catalog Example Card.webp', 1281, 827, 'A luxury landing page, then an 11-page catalog.'),
  ),
  dict(
    slug='chris-mclernon', name='Chris McLernon', tags='Web · Systems · Copy · 2026',
    title='Chris McLernon · Work · Falcone Creative Services',
    desc='A Squarespace site for bassist Chris McLernon, a hidden recreation of his original site, and the email, press kit and launch for his memoir.',
    hero='/Images/CM Pic.webp', hero_pos='center 30%',
    sub='He came to me for a website. Then came DNS, a hidden archive of his old site, Mailchimp, a book launch and a press kit.',
    facts=[('Client', 'Chris McLernon, Saigon Kick and Cold Sweat'), ('Site built on', 'Squarespace'), ('Came through', 'A referral')],
    ask_h='A new site.<br>Without losing the old one.',
    ask=['Chris came to me through a referral in January needing a website. He has 35+ years of music behind him, and an early-2000s site full of band history that fans still dig for.',
         'One project kept leading to the next. Before I built anything, I mapped where his domain, DNS and email lived, so moving the site wouldn&rsquo;t take his email down with it.'],
    ask_list=['DNS and domain migration', 'Squarespace website', 'Hidden recreation of his original site', 'Mailchimp setup and automation',
              'Linktree', 'Book launch and chapter visualizers', 'Electronic press kit', 'Blog editing, updates and support'],
    made_h='The site, the archive, the launch.',
    made=[
      film('MEyVo2l9mAA', 'Chris McLernon website walkthrough', '/Images/Chris McLernon Homepage.webp', 'Homepage of chrismclernon.com', 1240, 684),
      '<p class="pj-cap">The new site on Squarespace: clean, easy for Chris to update, and ready for whatever came next.</p>',
      '<div class="pj-pages two">' + shot('/Images/Chris McLernon Original Site.webp', 'Recreation of Chris McLernon&rsquo;s original early-2000s site', 1240, 585)
        + shot('/Images/Chris McLernon Visualizer.webp', 'Chapter visualizer: Chris reading from his book over the cover and a waveform', 1240, 698) + '</div>'
        + '<p class="pj-cap">His original site, rebuilt as a hidden time capsule inside the new one. And one of four chapter visualizers for his memoir, <em>Screaming in Hollywood</em>, sent to his list before launch day.</p>',
      shot('/Images/Chris McLernon Press Kit.webp', 'Chris McLernon&rsquo;s electronic press kit page', 1240, 775)
        + '<p class="pj-cap">The press kit: one link with everything a podcast host needs. I read the whole book to write the story hooks.</p>',
    ],
    quote=('Paul has an artist&rsquo;s eye and a project manager&rsquo;s patience. He came highly recommended, and surpassed every expectation. You cannot lose by hiring him.', 'Chris McLernon', 'Saigon Kick, Cold Sweat and more'),
    story='/blog/chris-mclernon/',
    card=('/Images/Chris McLernon Homepage.webp', 1240, 684, 'A site, a hidden archive, and a book launch.'),
  ),
  dict(
    slug='matec', name='Matec Instrument Companies', tags='Video',
    title='Matec Instrument Companies · Work · Falcone Creative Services',
    desc='A four-part video series for Matec Instrument Companies, an industry leader in ultrasonic testing, made with Parthena Design and HBZ Media.',
    hero='/Images/Matec Blog Thumbnail.webp', hero_pos='center',
    sub='Their first video content: a four-part series on custom-built ultrasonic testing systems.',
    facts=[('Client', 'Matec Instrument Companies'), ('Made with', 'Parthena Design and HBZ Media'), ('Delivered', 'Four films')],
    ask_h='Make massive machines<br>make sense on screen.',
    ask=['Matec builds large, custom-engineered ultrasonic testing systems. These aren&rsquo;t products you pick off a shelf, and they take a trained eye to appreciate.',
         'The films had to do two jobs: walk engineers and buyers through what they&rsquo;re investing in, and work as a commercial that opens doors. Wide shots gave the machines room to show their size. Close shots showed the craft.'],
    made_h='Four films.',
    made=[
      '<div class="pj-pages two">'
        + film('QxO50go38v4', 'Matec: Fan Blade Development', 'https://img.youtube.com/vi/QxO50go38v4/maxresdefault.jpg', 'Matec fan blade development', 1280, 720)
        + film('hFuJOdrLAL8', 'Matec: R&amp;D Tank Testing', 'https://img.youtube.com/vi/hFuJOdrLAL8/maxresdefault.jpg', 'Matec R&amp;D tank testing', 1280, 720)
        + film('Ci3Z83rq-Zs', 'Matec: Immersion Systems', 'https://img.youtube.com/vi/Ci3Z83rq-Zs/maxresdefault.jpg', 'Matec immersion systems', 1280, 720)
        + film('e0LgeJDrFnw', 'Matec: Dual Billet Immersion Tanks', 'https://img.youtube.com/vi/e0LgeJDrFnw/maxresdefault.jpg', 'Matec dual billet immersion tanks', 1280, 720)
        + '</div><p class="pj-cap">Fan blade development, R&amp;D tank testing, immersion systems and dual billet immersion tanks.</p>',
    ],
    quote=None,
    story='/blog/matec/',
    card=('/Images/Matec Blog Thumbnail Card.webp', 1546, 875, 'A four-part series on custom-built testing systems.'),
  ),
  dict(
    slug='tata-howard', name='Tata &amp; Howard', tags='Video',
    title='Tata &amp; Howard · Work · Falcone Creative Services',
    desc='A multi-day corporate interview shoot for Tata & Howard, made with Parthena Design: 13 executive interviews across two locations, cut into a company overview, a recruitment video and social cut-downs.',
    hero='/Images/Tata and Howard Still.webp', hero_pos='center 30%',
    sub='Thirteen executive interviews across two locations, cut into a company overview, a recruitment video and social cut-downs.',
    facts=[('Client', 'Tata &amp; Howard'), ('Made with', 'Parthena Design'), ('Delivered', 'Overview, recruitment video, social cuts')],
    ask_h='Put their leaders on camera.',
    ask=['Tata &amp; Howard wanted their executives to speak for the company in their own words.',
         'Working with Parthena Design, I filmed 13 executive interviews over several days and two locations. From that footage came a corporate overview the whole organization could use, a recruitment video, and a set of social cut-downs.'],
    made_h='Thirteen interviews, cut three ways.',
    made=[
      '<div class="pj-pages two">'
        + film('WiU7Tc0YZo0', 'Tata &amp; Howard company overview', '/Images/Tata and Howard Still.webp', 'Tata &amp; Howard company overview', 3200, 1670)
        + film('nwOCA_PJQw0', 'Tata &amp; Howard recruitment video', 'https://img.youtube.com/vi/nwOCA_PJQw0/sddefault.jpg', 'Tata &amp; Howard recruitment video', 640, 480)
        + '</div><p class="pj-cap">The company overview and the recruitment video, both built from the interviews.</p>',
    ],
    quote=None, story=None,
    card=('/Images/Tata and Howard Still Card.webp', 1600, 835, 'Thirteen executive interviews, cut for the company, recruiting and social.'),
  ),
]

def section(kind, label, body, sid=''):
    dark = kind == 'paper'
    rule = '' if dark else ' dark'
    idattr = f' id="{sid}"' if sid else ''
    rail = (f'  <div class="rail pj-rail{" dark" if dark else ""}"><span class="rail-label{" dark" if dark else ""}" aria-hidden="true">{label}</span></div>\n')
    return (f'<span class="ch-rule{rule}"></span>\n<section class="pj-sec {kind}"{idattr}>\n{rail}'
            f'  <div class="pj-wrap">\n{body}  </div>\n</section>\n')

def page(p, nxt):
    head_end = WORK.index('<style>')
    head = WORK[:head_end]
    url = f'https://falconecreativeservices.com/work/{p["slug"]}/'
    t, d = p['title'], html.escape(html.unescape(p['desc']), quote=True)
    head = re.sub(r'<title>.*?</title>', f'<title>{t}</title>', head)
    head = re.sub(r'(<meta name="description" content=")[^"]*', r'\g<1>' + d, head)
    head = re.sub(r'(<meta property="og:title" content=")[^"]*', r'\g<1>' + t, head)
    head = re.sub(r'(<meta property="og:description" content=")[^"]*', r'\g<1>' + d, head)
    head = re.sub(r'(<meta property="og:url" content=")[^"]*', r'\g<1>' + url, head)
    head = re.sub(r'(<link rel="canonical" href=")[^"]*', r'\g<1>' + url, head)
    if not any('youtu' in m for m in p['made']):
        head = head.replace('<link rel="preconnect" href="https://www.youtube-nocookie.com">\n', '')
    style = ('<style>\n.page-hero{background:linear-gradient(157deg,rgba(15,20,27,0.86) 0%,rgba(32,50,76,0.80) 78%),'
             f"url('{p['hero']}') {p['hero_pos']}/cover no-repeat;position:relative}}\n</style>\n")
    mid = WORK[WORK.index('</style>') + len('</style>\n'):WORK.index('<main>')]
    foot = WORK[WORK.index('<!-- FOOTER -->'):WORK.index('<script src="/main.js')]

    facts = ''.join(f'<div><b>{k}</b>{v}</div>' for k, v in p['facts'])
    hero = ('<section class="page-hero full" id="main-content" tabindex="-1">\n'
            '  <div class="rail" style="position:absolute;left:0;top:0;bottom:0;width:56px;display:flex;align-items:center;justify-content:center;z-index:2">\n'
            '    <span class="rail-label" aria-hidden="true">Work</span>\n  </div>\n'
            '  <div style="padding-left:calc(56px + var(--g))">\n'
            f'    <span class="pj-tags">{p["tags"]}</span>\n    <h1>{p["name"]}</h1>\n'
            f'    <p class="page-hero-sub">{p["sub"]}</p>\n{DIVIDER}    <div class="pj-facts">{facts}</div>\n  </div>\n</section>\n')

    ask = ('    <div class="pj-head">\n      <div class="eyebrow dark">The ask</div>\n'
           f'      <h2 class="h-sec dark">{p["ask_h"]}</h2>\n    </div>\n'
           '    <div class="pj-prose">\n' + ''.join(f'      <p>{x}</p>\n' for x in p['ask']) + '    </div>\n')
    if p.get('ask_list'):
        ask += '    <ul class="pj-list">' + ''.join(f'<li>{x}</li>' for x in p['ask_list']) + '</ul>\n'
    made = ('    <div class="pj-head">\n      <div class="eyebrow">What I made</div>\n'
            f'      <h2 class="h-sec">{p["made_h"]}</h2>\n    </div>\n')
    blocks, cur = [], ''
    for m in p['made']:
        if m.startswith('<p class="pj-cap">') and cur:
            cur += m; blocks.append(cur); cur = ''
        else:
            if cur: blocks.append(cur)
            cur = m
    if cur: blocks.append(cur)
    made += ''.join(f'    <div class="pj-block">{b}</div>\n' for b in blocks)

    out = [hero, section('paper', 'The ask', ask), section('ink', 'The work', made)]
    last = 'ink'
    if p['quote']:
        q, who, role = p['quote']
        body = (f'    <figure class="pj-quote">\n      <blockquote>&ldquo;{q}&rdquo;</blockquote>\n'
                f'      <figcaption><cite>{who}<span>{role}</span></cite></figcaption>\n    </figure>\n')
        if p['story']:
            body += f'    <div class="pj-foot"><a href="{p["story"]}" class="btn-line">Read the full story</a></div>\n'
        out.append(section('paper', 'Client', body)); last = 'paper'
    elif p['story']:
        out[-1] = out[-1].replace('  </div>\n</section>\n', f'    <div class="pj-foot"><a href="{p["story"]}" class="btn-p">Read the full story</a></div>\n  </div>\n</section>\n')
    kind = 'navy' if last == 'paper' else 'paper'
    src, w, h, line = nxt['card']
    nb = ('    <div class="pj-head">\n      <div class="eyebrow' + (' dark' if kind == 'paper' else '') + '">Next project</div>\n    </div>\n'
          f'    <a class="pj-next" href="/work/{nxt["slug"]}/">{img(src, "", w, h)}<div>'
          f'<span class="pj-tags">{nxt["tags"]}</span><h3>{nxt["name"]}</h3><p>{line}</p><span class="go">See the project</span></div></a>\n'
          '    <div class="pj-foot"><span class="note">Need something like this? If someone sent you, mention their name.</span>'
          '<a href="/contact/" class="btn-p">Start a project</a></div>\n')
    out.append(section(kind, 'Next', nb))

    body = head + style + mid + '<main>\n' + ''.join(out) + '</main>\n\n' + foot + '<script src="/main.js"></script>\n</body>\n</html>\n'
    for bad in ('—', '&mdash;', '→', '←', '&rarr;', '&larr;'):
        assert bad not in ''.join(out), (p['slug'], bad)
    d = ROOT / 'work' / p['slug']
    d.mkdir(exist_ok=True)
    (d / 'index.html').write_text(body, encoding='utf8')
    print('built', f'work/{p["slug"]}/index.html')

if __name__ == '__main__':
    for i, p in enumerate(PROJECTS):
        page(p, PROJECTS[(i + 1) % len(PROJECTS)])
