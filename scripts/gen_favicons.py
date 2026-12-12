#!/usr/bin/env python3
"""Rebuild site/favicon.{svg,png,ico} (transparent background) and site/apple-touch-icon.png (dark fill)
from the one vector mark: 100x100 viewBox, square outline (10..90, stroke 12) + two diagonals.
Mark proportions are unchanged from the previous files."""
import os
from PIL import Image, ImageDraw
root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OLIVE = "#808a54"; INK = (0x80, 0x8a, 0x54)   # one mid-tone olive: >=3.2:1 on light (#f1f3f4) and dark (#35363a) tab backgrounds
DARK_BG, DARK_FG = (0, 0, 0), INK   # styles.css dark: --bg #000000, --fg #EDE7DB
SVG = ("<svg xmlns=\"http://www.w3.org/2000/svg\" viewBox=\"0 0 100 100\"><g fill=\"none\" stroke=\""+OLIVE+"\" stroke-width=\"12\">"
       "<rect x=\"10\" y=\"10\" width=\"80\" height=\"80\"/><path d=\"M10 10 L90 90 M90 10 L10 90\"/></g></svg>")

def mask(px, scale=1.0, off=0.0, ss=8):
    n = px * ss
    m = Image.new("L", (n, n), 0)
    d = ImageDraw.Draw(m)
    T = lambda v: (v * scale + off) * n / 100.0
    d.rectangle([T(4), T(4), T(96), T(96)], fill=255)
    d.rectangle([T(16), T(16), T(84), T(84)], fill=0)
    for x1, y1, x2, y2 in ((10, 10, 90, 90), (90, 10, 10, 90)):
        dx, dy = x2 - x1, y2 - y1
        L = (dx * dx + dy * dy) ** 0.5
        nx, ny = -dy / L * 6, dx / L * 6
        d.polygon([(T(x1 + nx), T(y1 + ny)), (T(x2 + nx), T(y2 + ny)),
                   (T(x2 - nx), T(y2 - ny)), (T(x1 - nx), T(y1 - ny))], fill=255)
    return m.resize((px, px), Image.BOX)

def rgba(px):
    im = Image.new("RGBA", (px, px), INK + (0,))
    im.putalpha(mask(px))
    return im

if __name__ == "__main__":
    open(f"{root}/site/favicon.svg", "w").write(SVG)
    rgba(64).save(f"{root}/site/favicon.png", optimize=True)
    rgba(48).save(f"{root}/site/favicon.ico", format="ICO", sizes=[(16, 16), (32, 32), (48, 48)], append_images=[rgba(16), rgba(32)])
    ap = Image.new("RGB", (180, 180), DARK_BG)          # iOS ignores alpha: explicit dark fill
    ap.paste(Image.new("RGB", (180, 180), DARK_FG), (0, 0), mask(180, 1.5 / 1.8, 15 / 1.8))   # same 1.5x scale + 15px pad as before
    ap.save(f"{root}/site/apple-touch-icon.png", optimize=True)
