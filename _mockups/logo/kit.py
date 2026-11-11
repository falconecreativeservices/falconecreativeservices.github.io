"""Build the FCS logo kit into ~/Desktop/Claude Output/FCS Logo Kit.
Everything is drawn from the vector mark (_mockups/bulb/fcs-mark.svg) and Sora outlines, so no file depends on an installed font.
Run from the site root:  venv/bin/python _mockups/logo/kit.py   (then node _mockups/logo/pdf.mjs <jobs.json> makes the PDFs)"""
import re, io, os, json, shutil, sys
import resvg_py, uharfbuzz as hb
from PIL import Image, ImageCms
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.transformPen import TransformPen

FONT = sys.argv[1]
OUT = os.path.expanduser('~/Desktop/Claude Output/FCS Logo Kit')
SITE = os.getcwd()

C = dict(ink='#0F141B', navy='#20324C', platinum='#B7C2CC', steel='#9FB1C2', paper='#EFF1F4', cream='#F5F0E8', white='#FFFFFF', black='#000000')

# ---------- the mark ----------
SRC = open('_mockups/bulb/fcs-mark.svg').read()
MARK_D = re.findall(r'<path [^>]*\bd="([^"]+)"', SRC)
def bbox_of(svg, size):
    im = Image.open(io.BytesIO(bytes(resvg_py.svg_to_bytes(svg_string=svg, width=size, height=size))))
    return [v * 1024 / size for v in im.getchannel('A').getbbox()]
ALL_PATHS = ''.join('<path d="%s"/>' % d for d in MARK_D)
mx0, my0, mx1, my1 = bbox_of('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1024 1024"><g fill="#000">' + ALL_PATHS + '</g></svg>', 4096)
MW, MH = mx1 - mx0, my1 - my0

def mark_g(x, y, h, fill):
    """the mark with its top-left at (x, y), h tall"""
    s = h / MH
    return (f'<g transform="translate({x:.2f} {y:.2f}) scale({s:.6f}) translate({-mx0:.2f} {-my0:.2f})" fill="{fill}" fill-rule="evenodd">'
            + ALL_PATHS + '</g>')

# ---------- the wordmark, as outlines ----------
face = hb.Face(hb.Blob.from_file_path(FONT)); font = hb.Font(face); UPM = face.upem
def run(text, wght):
    font.set_variations({'wght': wght})
    buf = hb.Buffer(); buf.add_str(text); buf.guess_segment_properties()
    hb.shape(font, buf, {'kern': True, 'liga': True})
    return [(i.codepoint, p.x_advance, p.x_offset, p.y_offset) for i, p in zip(buf.glyph_infos, buf.glyph_positions)], wght
def draw(runs, size, x, base):
    """outline paths for runs at font size `size`, pen starting at x on baseline `base`. returns ([d per run], bounds)"""
    s = size / UPM; out = []; bx = [1e9, 1e9, -1e9, -1e9]
    for glyphs, wght in runs:
        font.set_variations({'wght': wght}); sp = SVGPathPen(None)
        for gid, adv, xo, yo in glyphs:
            t = (s, 0, 0, -s, x + xo * s, base - yo * s)
            font.draw_glyph_with_pen(gid, TransformPen(sp, t))
            bp = BoundsPen(None); font.draw_glyph_with_pen(gid, TransformPen(bp, t))
            if bp.bounds: b = bp.bounds; bx = [min(bx[0], b[0]), min(bx[1], b[1]), max(bx[2], b[2]), max(bx[3], b[3])]
            x += adv * s
        out.append(sp.getCommands())
    return out, bx, x
W1, W2 = run('Falcone', 600), run(' Creative Services', 400)
CAP = 700 / 1000   # Sora cap height, as a share of the font size (checked below)
font.set_variations({'wght': 600}); _, capb, _ = draw([run('F', 600)], 1000, 0, 0); CAP = -capb[1] / 1000

def wordmark_g(x, y_top, size, c1, c2):
    """wordmark with the top of its capitals at y_top. returns (svg, width, cap height)"""
    base = y_top + CAP * size
    (d1, d2), b, _ = draw([W1, W2], size, x, base)
    return f'<path fill="{c1}" d="{d1}"/><path fill="{c2}" d="{d2}"/>', b, CAP * size

# ---------- lockups ----------
H = 1000                       # mark height in drawing units
def lockup(kind, cm, c1, c2, pad=60):
    if kind == 'mark':
        w, h = MW / MH * H, H; body = mark_g(pad, pad, H, cm)
    elif kind == 'horizontal':
        size = 300; gap = 190
        mw = MW / MH * H
        cap = CAP * size; top = pad + (H - cap) / 2          # capitals centred on the bulb
        wm, b, _ = wordmark_g(pad + mw + gap, top, size, c1, c2)
        body = mark_g(pad, pad, H, cm) + wm
        w, h = b[2] - pad, H
    elif kind == 'stacked':
        size = 168; gap = 150
        wm0, b0, cap = wordmark_g(0, 0, size, c1, c2); tw = b0[2] - b0[0]
        mw = MW / MH * H; w = max(tw, mw)
        wm, b, cap = wordmark_g(pad + (w - tw) / 2 - b0[0], pad + H + gap, size, c1, c2)
        body = mark_g(pad + (w - mw) / 2, pad, H, cm) + wm
        h = b[3] - pad   # down to the lowest descender
    elif kind == 'wordmark':
        size = 300
        wm0, b0, cap = wordmark_g(0, 0, size, c1, c2)
        wm, b, cap = wordmark_g(pad - b0[0], pad, size, c1, c2)
        body = wm; w = b0[2] - b0[0]; h = b[3] - pad
    W_, H_ = w + 2 * pad, h + 2 * pad
    return W_, H_, body

def svg_doc(w, h, body, bg=None, title='Falcone Creative Services'):
    r = f'<rect width="{w:.0f}" height="{h:.0f}" fill="{bg}"/>' if bg else ''
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w:.0f} {h:.0f}" width="{w:.0f}" height="{h:.0f}">'
            f'<title>{title}</title>{r}{body}</svg>\n')

def png(svg, width=None, height=None):
    kw = {'width': width} if width else {'height': height}
    return Image.open(io.BytesIO(bytes(resvg_py.svg_to_bytes(svg_string=svg, **kw))))

COLORWAYS = {   # name: (mark, "Falcone", "Creative Services"), with a note for the README
    'full-color-dark-bg':  (C['cream'], C['cream'], C['platinum']),
    'full-color-light-bg': (C['navy'], C['ink'], C['navy']),
    'white':    (C['white'],) * 3,
    'black':    (C['black'],) * 3,
    'navy':     (C['navy'],) * 3,
    'platinum': (C['platinum'],) * 3,
    'cream':    (C['cream'],) * 3,
}
KINDS = {'mark': '01 Mark', 'horizontal': '02 Horizontal logo', 'stacked': '03 Stacked logo', 'wordmark': '04 Wordmark'}
PNG_SIZES = {'mark': [256, 1024, 4096], 'horizontal': [800, 2000, 5000], 'stacked': [600, 1600, 4000], 'wordmark': [800, 2000, 5000]}
PDF_INCHES = {'mark': 2.0, 'horizontal': 6.0, 'stacked': 4.0, 'wordmark': 6.0}   # printed width of the PDF page

if os.path.exists(OUT): shutil.rmtree(OUT)
pdf_jobs = []
def mk(*p):
    d = os.path.join(OUT, *p); os.makedirs(d, exist_ok=True); return d

for kind, folder in KINDS.items():
    for cname, (cm, c1, c2) in COLORWAYS.items():
        w, h, body = lockup(kind, cm, c1, c2)
        base = f'fcs-{kind}-{cname}'
        doc = svg_doc(w, h, body)
        open(os.path.join(mk(folder, 'SVG'), base + '.svg'), 'w').write(doc)
        pdf_jobs.append({'svg': doc, 'out': os.path.join(mk(folder, 'PDF'), base + '.pdf'), 'w_in': PDF_INCHES[kind], 'h_in': PDF_INCHES[kind] * h / w})
        for s in PNG_SIZES[kind]:
            im = png(doc, width=round(s * w / h)) if kind == 'mark' else png(doc, width=s)
            im.save(os.path.join(mk(folder, 'PNG'), f'{base}-{im.width}px.png'), optimize=True)

# ---------- on solid backgrounds (JPG), for places that do not take transparency ----------
for kind in ('mark', 'horizontal', 'stacked'):
    for bgname, bg, cw in (('navy', C['navy'], 'full-color-dark-bg'), ('ink', C['ink'], 'full-color-dark-bg'), ('white', C['white'], 'full-color-light-bg')):
        cm, c1, c2 = COLORWAYS[cw]
        w, h, body = lockup(kind, cm, c1, c2, pad=260 if kind != 'mark' else 220)
        im = png(svg_doc(w, h, body, bg), width=2400 if kind != 'mark' else 1600).convert('RGB')
        im.save(os.path.join(mk('05 On backgrounds (JPG)'), f'fcs-{kind}-on-{bgname}.jpg'), quality=94)

# ---------- social ----------
GRAD = ('<defs><radialGradient id="bg" cx="50%" cy="46%" r="75%"><stop offset="0" stop-color="#22344F"/>'
        '<stop offset="0.6" stop-color="#141C27"/><stop offset="1" stop-color="#0B1017"/></radialGradient>'
        '<linearGradient id="sheen" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#DAE0E6"/><stop offset="0.33" stop-color="#BDC6CF"/>'
        '<stop offset="0.6" stop-color="#B0BCC8"/><stop offset="1" stop-color="#A4B5C4"/></linearGradient></defs>')
def canvas(W, Hh, inner, bg='url(#bg)'):
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {Hh}" width="{W}" height="{Hh}">{GRAD}<rect width="{W}" height="{Hh}" fill="{bg}"/>{inner}</svg>'
def placed(kind, cx, cy, height, cm=C['cream'], c1=C['cream'], c2=C['platinum']):
    w, h, body = lockup(kind, cm, c1, c2, pad=0); s = height / h
    return f'<g transform="translate({cx - w * s / 2:.1f} {cy - height / 2:.1f}) scale({s:.5f})">{body}</g>'
def sheen_mark(cx, cy, height):
    s = height / MH; x = cx - MW * s / 2; y = cy - height / 2
    return mark_g(x, y, height, 'url(#sheen)').replace('<g ', '<g ', 1)
soc = mk('06 Social')
jobs = {
    'profile-photo-navy-1080.png':      canvas(1080, 1080, sheen_mark(540, 540, 640), C['navy']),
    'profile-photo-dark-1080.png':      canvas(1080, 1080, placed('mark', 540, 540, 640)),
    'profile-photo-ink-1080.png':       canvas(1080, 1080, placed('mark', 540, 540, 640), C['ink']),
    'facebook-cover-1640x624.png':      canvas(1640, 624, placed('horizontal', 820, 312, 150)),
    'linkedin-company-cover-2256x382.png': canvas(2256, 382, placed('horizontal', 1350, 191, 120)),
    'x-twitter-header-1500x500.png':    canvas(1500, 500, placed('horizontal', 750, 250, 130)),
    'youtube-banner-2560x1440.png':     canvas(2560, 1440, placed('horizontal', 1280, 720, 230)),
}
for name, sv in jobs.items():
    W, Hh = map(int, re.search(r'(\d+)x(\d+)', name).groups()) if 'x' in name.split('-')[-1] else (1080, 1080)
    png(sv, width=W).convert('RGB').save(os.path.join(soc, name), optimize=True)

# ---------- email ----------
em = mk('07 Email')
for cw, tag in (('full-color-light-bg', 'for-light-emails'), ('full-color-dark-bg', 'for-dark-emails')):
    cm, c1, c2 = COLORWAYS[cw]
    w, h, body = lockup('horizontal', cm, c1, c2, pad=20)
    png(svg_doc(w, h, body), width=600).save(os.path.join(em, f'signature-logo-{tag}-600px.png'), optimize=True)
    w, h, body = lockup('mark', cm, c1, c2, pad=20)
    png(svg_doc(w, h, body), height=200).save(os.path.join(em, f'signature-mark-{tag}-200px.png'), optimize=True)
png(canvas(1200, 300, placed('horizontal', 600, 150, 96)), width=1200).convert('RGB').save(os.path.join(em, 'newsletter-header-dark-1200x300.png'), optimize=True)
png(canvas(1200, 300, placed('horizontal', 600, 150, 96, C['navy'], C['ink'], C['navy']), C['white']), width=1200).convert('RGB').save(os.path.join(em, 'newsletter-header-light-1200x300.png'), optimize=True)

# ---------- on the brand gradient: ink top-left fading to navy bottom-right, platinum logo ----------
# Matched to the site's lightbulb artwork: a straight-line gradient, angled about 68 degrees, that reaches navy just before the bottom.
GX, GY = 0.42, 1.04                                    # gradient end point, as a share of the canvas
GSTOPS = [(0, C['ink']), (0.5, '#182536'), (1, C['navy'])]
GDEF = ('<defs><linearGradient id="brand" x1="0" y1="0" x2="%g" y2="%g">' % (GX, GY)
        + ''.join(f'<stop offset="{o}" stop-color="{c}"/>' for o, c in GSTOPS) + '</linearGradient></defs>')
def gradient_rgb(W, Hh):
    """the same gradient as a float raster with a light dither, so large PNGs and JPGs show no banding"""
    import numpy as np
    yy, xx = np.mgrid[0:Hh, 0:W].astype(np.float32)
    t = np.clip(((xx + 0.5) / W * GX + (yy + 0.5) / Hh * GY) / (GX * GX + GY * GY), 0, 1)
    offs = [o for o, _ in GSTOPS]; cols = [[int(c[i:i + 2], 16) for i in (1, 3, 5)] for _, c in GSTOPS]
    rgb = np.stack([np.interp(t, offs, [c[k] for c in cols]) for k in range(3)], -1)
    rng = np.random.default_rng(7)
    rgb += rng.random(rgb.shape[:2] + (1,), dtype=np.float32) - rng.random(rgb.shape[:2] + (1,), dtype=np.float32)
    return Image.fromarray(np.clip(np.round(rgb), 0, 255).astype(np.uint8), 'RGB')
def on_gradient(kind, W, Hh, max_w, max_h):
    """logo centred on a W x Hh canvas, scaled to fit max_w x max_h (shares of the canvas). returns (svg with bg, svg logo only)"""
    w, h, body = lockup(kind, C['platinum'], C['platinum'], C['platinum'], pad=0)
    s = min(max_w * W / w, max_h * Hh / h)
    g = f'<g transform="translate({(W - w * s) / 2:.2f} {(Hh - h * s) / 2:.2f}) scale({s:.6f})">{body}</g>'
    head = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {Hh}" width="{W}" height="{Hh}"><title>Falcone Creative Services</title>'
    return head + GDEF + f'<rect width="{W}" height="{Hh}" fill="url(#brand)"/>' + g + '</svg>\n', head + g + '</svg>'
gr = mk('09 On gradient')
for name, kind, W, Hh, mw, mh, w_in in (
        ('fcs-mark-on-gradient-4000x4000', 'mark', 4000, 4000, 1, 0.62, 8),
        ('fcs-stacked-on-gradient-4000x4000', 'stacked', 4000, 4000, 0.72, 0.62, 8),
        ('fcs-horizontal-on-gradient-3840x2160', 'horizontal', 3840, 2160, 0.74, 0.40, 12)):
    full, logo = on_gradient(kind, W, Hh, mw, mh)
    open(os.path.join(gr, name + '.svg'), 'w').write(full)
    pdf_jobs.append({'svg': full, 'out': os.path.join(gr, name + '.pdf'), 'w_in': w_in, 'h_in': w_in * Hh / W})
    im = gradient_rgb(W, Hh); im.paste(png(logo, width=W), (0, 0), png(logo, width=W))
    im.save(os.path.join(gr, name + '.png'), optimize=True)
    im.save(os.path.join(gr, name + '.jpg'), quality=95)

# ---------- favicons and app icons: the site's own files, plus a 1024 app icon ----------
fav = mk('08 Favicon and app icons')
for f in ('favicon.ico', 'favicon.svg', 'favicon-96x96.png', 'apple-touch-icon.png', 'icon-192.png', 'icon-512.png', 'site.webmanifest'):
    shutil.copy(os.path.join(SITE, f), fav)
png(open(os.path.join(SITE, 'favicon.svg')).read(), width=1024).convert('RGB').save(os.path.join(fav, 'app-icon-1024.png'), optimize=True)

# ---------- colour values ----------
srgb = ImageCms.createProfile('sRGB'); cmyk = ImageCms.getOpenProfile('/System/Library/ColorSync/Profiles/Generic CMYK Profile.icc')
tf = ImageCms.buildTransform(srgb, cmyk, 'RGB', 'CMYK', renderingIntent=ImageCms.Intent.RELATIVE_COLORIMETRIC)
colors = []
for name in ('ink', 'navy', 'platinum', 'steel', 'paper', 'cream'):
    hx = C[name]; rgb = tuple(int(hx[i:i + 2], 16) for i in (1, 3, 5))
    k = ImageCms.applyTransform(Image.new('RGB', (1, 1), rgb), tf).getpixel((0, 0))
    colors.append({'name': name, 'hex': hx, 'rgb': rgb, 'cmyk': tuple(round(v / 2.55) for v in k)})
shutil.copy(os.path.join(SITE, '_mockups/logo/README.txt'), os.path.join(OUT, 'README.txt'))

# ---------- one-page guide ----------
def inline(kind, cm, c1, c2, css):
    w, h, body = lockup(kind, cm, c1, c2, pad=0)
    return f'<svg viewBox="0 0 {w:.0f} {h:.0f}" style="{css}" role="img" aria-label="Falcone Creative Services">{body}</svg>'
sw = ''.join(f'''<div class="sw"><div class="chip" style="background:{c['hex']}"></div><b>{c['name'].title()}</b>
<span>{c['hex']}</span><span>RGB {c['rgb'][0]} {c['rgb'][1]} {c['rgb'][2]}</span><span>CMYK {' '.join(str(v) for v in c['cmyk'])}</span></div>''' for c in colors)
guide = f'''<!doctype html><html><head><title>Falcone Creative Services logo guide</title>
<link href="https://fonts.googleapis.com/css2?family=Sora:wght@400;600&family=Spectral:ital@0;1&display=block" rel="stylesheet">
<style>@page{{size:11in 8.5in;margin:0}}*{{box-sizing:border-box;margin:0;padding:0}}
body{{width:11in;height:8.5in;background:#F4F5F7;color:#0F141B;font-family:'Sora',sans-serif;padding:0.5in 0.55in;display:flex;flex-direction:column;gap:0.26in}}
header{{display:flex;justify-content:space-between;align-items:center;border-bottom:1px solid #D5DBE1;padding-bottom:0.16in}}
h1{{font-size:20pt;font-weight:600;letter-spacing:-0.01em}} header p{{font-family:'Spectral',serif;font-style:italic;color:#4A5B6E;font-size:11pt}}
h2{{font-size:8pt;font-weight:600;letter-spacing:0.08em;text-transform:uppercase;color:#4A5B6E;margin-bottom:0.09in}}
.logos{{display:grid;grid-template-columns:1.35fr 1.35fr 1fr 0.62fr;gap:0.14in;height:2.15in}}
.panel{{border-radius:8px;display:grid;place-items:center;position:relative}}
.panel small{{position:absolute;left:0.12in;bottom:0.09in;font-size:6.5pt;letter-spacing:0.04em;opacity:0.7}}
.dark{{background:#0F141B;color:#B7C2CC}} .light{{background:#fff;color:#4A5B6E;border:1px solid #D5DBE1}} .navy{{background:#20324C;color:#B7C2CC}}
.sws{{display:grid;grid-template-columns:repeat(6,1fr);gap:0.14in}}
.sw{{background:#fff;border:1px solid #D5DBE1;border-radius:8px;overflow:hidden;font-size:7.5pt;line-height:1.5;padding-bottom:0.08in}}
.chip{{height:0.55in;border-bottom:1px solid #E3E7EB;margin-bottom:0.07in}} .sw b{{display:block;font-weight:600;font-size:8.5pt;padding:0 0.1in}} .sw span{{display:block;padding:0 0.1in;color:#3A4A5C}}
.rules{{display:grid;grid-template-columns:repeat(4,1fr);gap:0.14in;flex:1}}
.rule{{background:#fff;border:1px solid #D5DBE1;border-radius:8px;padding:0.14in 0.16in;font-family:'Spectral',serif;font-size:9.5pt;line-height:1.45;color:#26323F}}
.rule h2{{font-family:'Sora',sans-serif}} .rule p+p{{margin-top:0.06in}} .rule .tf{{white-space:nowrap;font-family:'Sora';font-size:12.5pt;color:#20324C}} .rule .tf b{{font-weight:600;color:#0F141B}}
.note{{font-size:6.5pt;color:#6A7A8C;margin-top:0.05in}}
</style></head><body>
<header><div>{inline('horizontal', C['navy'], C['ink'], C['navy'], 'height:0.5in;display:block')}</div><p>Logo and color guide</p></header>
<section><h2>Logos</h2><div class="logos">
<div class="panel dark">{inline('horizontal', C['cream'], C['cream'], C['platinum'], 'width:82%')}<small>Horizontal, on dark</small></div>
<div class="panel light">{inline('horizontal', C['navy'], C['ink'], C['navy'], 'width:82%')}<small>Horizontal, on light</small></div>
<div class="panel navy">{inline('stacked', C['cream'], C['cream'], C['platinum'], 'width:80%;height:64%')}<small>Stacked</small></div>
<div class="panel dark">{inline('mark', C['cream'], C['cream'], C['platinum'], 'height:62%')}<small>Mark</small></div>
</div></section>
<section><h2>Colors</h2><div class="sws">{sw}</div><p class="note">CMYK values are converted from the screen colors and are a starting point. Ask your printer for a proof before a large run.</p></section>
<section class="rules">
<div class="rule"><h2>Clear space</h2><p>Leave space around the logo at least as tall as the bulb&rsquo;s screw base, on every side.</p><p>Keep text, photos and edges out of that space.</p></div>
<div class="rule"><h2>Minimum size</h2><p>Mark: 16px on screen, 0.25in in print.</p><p>Horizontal logo: 140px wide on screen, 1.25in in print.</p><p>Below that, use the mark on its own.</p></div>
<div class="rule"><h2>Typeface</h2><p class="tf"><b>Falcone</b> Creative Services</p><p>Sora SemiBold and Regular for the name and headings. Spectral for body text.</p></div>
<div class="rule"><h2>Keep it clean</h2><p>Don&rsquo;t stretch, rotate, outline or add shadows to the logo.</p><p>Use the colors here only, and keep enough contrast with the background.</p></div>
</section></body></html>'''
open(os.path.join(OUT, 'guide.html'), 'w').write(guide)
pdf_jobs.append({'html': guide, 'out': os.path.join(OUT, 'FCS Logo Guide.pdf'), 'w_in': 11, 'h_in': 8.5, 'wait': 2500})

json.dump({'pdf_jobs': pdf_jobs, 'colors': colors, 'out': OUT}, open('/tmp/claude-501/fcs-kit-jobs.json', 'w'))
print('done', MW, MH, 'cap', CAP, 'pdf jobs', len(pdf_jobs))
