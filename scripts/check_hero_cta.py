#!/usr/bin/env python3
"""Hero CTA row on / has the two hrefs; legal pages byte-identical to BASE (default HEAD)."""
import re, subprocess, sys, os
root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
base = os.environ.get("BASE", "7721486")
bad = []
html = open(f"{root}/site/index.html").read()
m = re.search(r'<div class="hero-cta"[^>]*>(.*?)</div>', html, re.S)
if not m: bad.append("no hero-cta row")
else:
    links = re.findall(r'<a class="([^"]+)" href="([^"]+)">([^<]+)</a>', m.group(1))
    if [(l[1], l[2]) for l in links] != [("/releases", "See the releases"), ("/work", "Work with us")]:
        bad.append(f"cta links wrong: {links}")
    if html.find("hero-cta") < html.find('class="lede"'): bad.append("CTA not after lede")
for f in ("terms", "refunds", "privacy"):
    old = subprocess.run(["git", "-C", root, "show", f"{base}:site/{f}.html"], capture_output=True).stdout
    if old != open(f"{root}/site/{f}.html", "rb").read(): bad.append(f"{f}.html changed")
print("FAIL " + "; ".join(bad) if bad else "OK hero CTA + legal byte-identical"); sys.exit(1 if bad else 0)
