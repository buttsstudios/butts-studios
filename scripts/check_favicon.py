#!/usr/bin/env python3
"""Favicons: svg/png/ico have a transparent background (corner alpha 0, no white fill in the SVG);
apple-touch-icon is 180x180 with an explicit dark fill (no white)."""
import os, re, sys
from PIL import Image
root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
bad = []
svgs = [f'{root}/site/favicon.svg']
sf = os.environ.get('STOREFRONT')   # optional: storefront checkout, must hold an identical svg
if sf: svgs.append(f'{sf}/brands/buttsstudios/assets/favicon.svg')
ref = None
for p in svgs:
    s = open(p).read()
    if re.search(r'<rect[^>]*(width="100(%|")|height="100(%|")|x="0")[^>]*fill="(#fff\w*|white|#ffffff)"', s, re.I) or re.search(r'fill="(#fff|#ffffff|white)"', s, re.I):
        bad.append(f'white fill in {p}')
    if 'stroke="#808a54"' not in s or '<style' in s or 'prefers-color-scheme' in s: bad.append(f'svg must be one olive #808a54, no media query: {p}')
    if 'viewBox="0 0 100 100"' not in s: bad.append(f'viewBox changed {p}')
    ref = ref or s
    if s != ref: bad.append('svg copies differ')
def corners(im):
    im = im.convert('RGBA'); w, h = im.size
    return [im.getpixel(p)[3] for p in ((0, 0), (w - 1, 0), (0, h - 1), (w - 1, h - 1))]
png = Image.open(f'{root}/site/favicon.png')
if max(corners(png)) != 0: bad.append(f'favicon.png corner alpha {corners(png)}')
def opaque_rgb(im):
    im = im.convert('RGBA'); return {p[:3] for p in im.getdata() if p[3] == 255}
if opaque_rgb(png) != {(0x80, 0x8a, 0x54)}: bad.append(f'favicon.png mark colour {opaque_rgb(png)}')
ico = Image.open(f'{root}/site/favicon.ico')
for s in sorted(ico.ico.sizes()):
    a = max(corners(ico.ico.getimage(s)))
    # at 16px the outer stroke edge itself reaches the corner pixel (anti-aliasing of the mark, not a background)
    if a > (64 if s[0] <= 16 else 0): bad.append(f'favicon.ico {s} corner alpha {a}')
for sz in sorted(ico.ico.sizes()):
    if opaque_rgb(ico.ico.getimage(sz)) != {(0x80, 0x8a, 0x54)}: bad.append(f'favicon.ico {sz} mark colour')
ap = Image.open(f'{root}/site/apple-touch-icon.png')
if ap.size != (180, 180): bad.append(f'apple size {ap.size}')
rgb = ap.convert('RGB')
for p in ((0, 0), (179, 0), (0, 179), (179, 179), (90, 5)):
    if sum(rgb.getpixel(p)) > 90: bad.append(f'apple pixel {p} not dark: {rgb.getpixel(p)}')
print('FAIL ' + '; '.join(bad) if bad else 'OK favicons: svg/png/ico transparent, apple-touch dark 180x180'); sys.exit(1 if bad else 0)
