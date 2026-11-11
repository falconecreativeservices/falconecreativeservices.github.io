"""Rebuild every FCS logo file from the vector mark (_mockups/bulb/fcs-mark.svg).
Run from the site root with the scratch venv:  venv/bin/python _mockups/logo/build.py
Keeps the same colours, framing and file names as the old raster files; only the source changes."""
import re, io, json
import resvg_py
from PIL import Image

SRC = open('_mockups/bulb/fcs-mark.svg').read()
PATHS = re.findall(r'<path [^>]*\bd="([^"]+)"', SRC)          # every filled shape, in order
D = ''.join(f'<path d="{d}"/>' for d in PATHS)

CREAM, PLATINUM, NAVY, INK = '#F5F0E8', '#B7C2CC', '#20324C', '#0F141B'
# the favicon mark is platinum with a soft top-to-bottom sheen, sampled from the old favicon.png
SHEEN = [(0, '#DAE0E6'), (0.33, '#BDC6CF'), (0.6, '#B0BCC8'), (1, '#A4B5C4')]

def mark_svg(fill, title):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1024 1024" width="1024" height="1024">'
            f'<title>{title}</title><g fill="{fill}" fill-rule="evenodd">{D}</g></svg>\n')

def icon_svg():
    # navy square, mark scaled to 0.9 of its 1024 framing and centred, as on the old favicons
    stops = ''.join(f'<stop offset="{o}" stop-color="{c}"/>' for o, c in SHEEN)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1024 1024">'
            f'<defs><linearGradient id="s" gradientUnits="userSpaceOnUse" x1="0" y1="124" x2="0" y2="901">{stops}</linearGradient></defs>'
            f'<rect width="1024" height="1024" fill="{NAVY}"/>'
            f'<g transform="translate(512 512) scale(0.9) translate(-512 -512)" fill="url(#s)" fill-rule="evenodd">{D}</g></svg>\n')

def png(svg, size):
    return Image.open(io.BytesIO(bytes(resvg_py.svg_to_bytes(svg_string=svg, width=size, height=size)))).convert('RGBA')

def save(im, path, **kw):
    im.save(path, **kw); print('wrote', path, im.size)

cream, plat, icon = mark_svg(CREAM, 'Falcone Creative Services'), mark_svg(PLATINUM, 'Falcone Creative Services'), icon_svg()
open('Images/fcs-mark.svg', 'w').write(cream)
open('Images/fcs-mark-platinum.svg', 'w').write(plat)
open('favicon.svg', 'w').write(icon)

# rasters at the old names, drawn straight from the vector at a size that stays sharp on 3x screens
# fcs-mark: hero background, up to 620px wide.  nav-logo: nav and footer, 34px at most.  platinum: up to 140px.
for name, fill, size in (('fcs-mark', cream, 2048), ('nav-logo', cream, 256), ('fcs-mark-platinum', plat, 768)):
    im = png(fill, size)
    save(im, f'Images/{name}.png', optimize=True)
    save(im, f'Images/{name}.webp', lossless=True, method=6)

# favicons
ic = {s: png(icon, s).convert('RGB') for s in (16, 32, 48, 96, 180, 192, 512)}
ic[48].save('favicon.ico', sizes=[(16, 16), (32, 32), (48, 48)], append_images=[ic[16], ic[32]]); print('wrote favicon.ico 16/32/48')
save(ic[96], 'favicon-96x96.png', optimize=True)
save(ic[180], 'apple-touch-icon.png', optimize=True)
save(ic[192], 'icon-192.png', optimize=True)
save(ic[512], 'icon-512.png', optimize=True)
save(ic[512], 'Images/favicon.png', optimize=True)
json.dump({"name": "Falcone Creative Services", "short_name": "FCS",
           "icons": [{"src": "/icon-192.png", "sizes": "192x192", "type": "image/png"},
                     {"src": "/icon-512.png", "sizes": "512x512", "type": "image/png"}],
           "theme_color": NAVY, "background_color": INK, "display": "browser"},
          open('site.webmanifest', 'w'), indent=2)
print('wrote site.webmanifest')

# the two standalone square logo files: same layout, vector mark instead of an embedded PNG
for f, (x, y, w) in {'fcs-logo-mark.svg': (190, 140, 700), 'fcs-logo-full.svg': (290, 60, 500)}.items():
    s = open(f).read()
    g = f'<g transform="translate({x} {y}) scale({w/1024:.6f})" fill="{CREAM}" fill-rule="evenodd">{D}</g>'
    s2 = re.sub(r'<image [^>]*/>', g, s)
    if s2 != s: open(f, 'w').write(s2); print('vectorised', f)
