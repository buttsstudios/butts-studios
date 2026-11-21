#!/usr/bin/env python3
"""Hidden kinds check (2026-11-21). Stdlib only; exit 1 on any problem. See scripts/hidden_kinds.py.
For each hidden path: the page file exists (nothing deleted), carries meta robots noindex, a vercel.json X-Robots-Tag rule
matches it, it is not in sitemap.xml, and no public page (outside the hidden ones and archived client work) links to it.
The rule must not match public paths (/, /releases, /games, /channels, /work, /shop, /how-we-work, /contact).
"""
import glob, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import url_map as U
from hidden_kinds import HIDDEN
SITE = U.SITE
PUBLIC = ['/', '/releases', '/games', '/games/glowgrid', '/channels', '/work', '/shop', '/how-we-work', '/contact', '/terms', '/privacy', '/refunds']
problems = []
sm = open(os.path.join(SITE, 'sitemap.xml')).read()
cfg = json.load(open(os.path.join(SITE, 'vercel.json')))
rules = [h['source'] for h in cfg['headers'] if any(x['key'] == 'X-Robots-Tag' and 'noindex' in x['value'] for x in h['headers'])]
for p in HIDDEN:
    f = os.path.join(SITE, p.strip('/') + '.html')
    if not os.path.exists(f):
        problems.append('%s: page file missing (must be kept)' % p); continue
    if not re.search(r'<meta name="robots" content="noindex', open(f, encoding='utf-8').read()):
        problems.append('%s: no meta robots noindex' % p)
    if not any(re.fullmatch(r, p) for r in rules):
        problems.append('%s: no X-Robots-Tag noindex rule matches' % p)
    if '<loc>https://buttsstudios.com%s</loc>' % p in sm:
        problems.append('%s: still in sitemap.xml' % p)
for pub in PUBLIC:
    for r in rules:
        if re.fullmatch(r, pub):
            problems.append('X-Robots-Tag rule %s matches public %s' % (r, pub))
hid_files = {os.path.join(SITE, p.strip('/') + '.html') for p in HIDDEN}
LINK = re.compile(r'href="(?:https://buttsstudios\.com)?(/[^"#?]*)')
for f in glob.glob(os.path.join(SITE, '**', '*.html'), recursive=True):
    rel = os.path.relpath(f, SITE)
    if f in hid_files or rel.startswith('work' + os.sep) or rel.startswith('labs'):
        continue
    for m in LINK.finditer(open(f, encoding='utf-8').read()):
        if m.group(1).rstrip('/') in HIDDEN:
            problems.append('%s links hidden %s' % (rel, m.group(1)))
for p in problems:
    print('FAIL', p)
print('check_hidden_kinds: %d hidden paths, %d problems' % (len(HIDDEN), len(problems)))
sys.exit(1 if problems else 0)
