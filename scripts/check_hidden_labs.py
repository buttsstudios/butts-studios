#!/usr/bin/env python3
"""Hidden labs pages (R1119-STUDIOS-HIDDEN-LABS, 2026-11-19). Stdlib only. Exit 1 on any problem.

Proves for /labs/preserve-one and /labs/electronics (site/labs/*/index.html):
- both pages exist, carry <meta name="robots" content="noindex...">, and vercel.json has the X-Robots-Tag rule for them;
- nothing else references them: no page, nav, footer, sitemap, robots.txt (and no Disallow line that would reveal them);
  they are not in url_map.page_map();
- banned-word scan (AHL, Ridgefield, free, guarantee, certified, UL listed, shelf, safe, sterile, FDA, military-grade,
  lab-grade, 17 minutes, price/$ patterns, order/buy/cart/checkout except the exact phrase "not available to order");
- Preserve One carries "A computed heat-up is not a validated process." and no fab-readiness score or eligibility result;
  the electronics page carries none of the 0.018/0.019 scores; no persona/market lines;
- logo and favicon files are byte-identical to origin/main (git diff --stat empty), and the page header/footer logo
  markup equals the one on how-we-work.html;
- Studios header/footer present, no Ridgefield nav/footer.

Switch (Principal's OK needed) to name the engineering partner: add one sentence under the stage badge on both pages
and drop 'Ridgefield' from BANNED below; until then the partner is not named.

  python3 scripts/check_hidden_labs.py
"""
import os
import re
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import url_map as U  # noqa: E402

SITE = U.SITE
ROOT = os.path.normpath(os.path.join(SITE, '..'))
PAGES = {'/labs/preserve-one': 'labs/preserve-one/index.html', '/labs/electronics': 'labs/electronics/index.html'}
BANNED = [r'\bAHL\b', r'Anne Huntington', r'Ridgefield', r'\bfree\b', r'guarantee', r'certif', r'UL[ -]listed', r'shelf', r'\bsafe',
          r'sterile', r'\bFDA\b', r'military-grade', r'lab-grade', r'17 minutes', r'\$\s*\d', r'\d\s*(USD|dollars)\b',
          r'\border', r'\bbuy', r'\bcart', r'checkout', r'waitlist', r'pre-?order', r'clean air', r'clean-air air', r'wellness',
          r'0\.0?1[0-9]{1,2}\b', r'0\.1[35][0-9]\b', r'not eligible', r'persona', r'market size', r'\bTAM\b']
# allowed negated disclaimers on the electronics page ("No clean-air or filtration claim is made.", "No wellness or health claim...")
ALLOW = [r'not available to order', r'No clean-air or filtration claim is made', r'No wellness or health claim is made']


def text_of(s):
    s = re.sub(r'<head>.*?</head>', '', s, flags=re.S)
    s = re.sub(r'<(script|style)[^>]*>.*?</\1>', ' ', s, flags=re.S)
    return re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', s))


def main():
    problems = []
    srcs = {}
    for url, rel in PAGES.items():
        p = os.path.join(SITE, rel)
        if not os.path.exists(p):
            problems.append('%s: page file site/%s is missing' % (url, rel))
            continue
        srcs[url] = open(p, encoding='utf-8').read()
    for url, s in srcs.items():
        if not re.search(r'<meta name="robots" content="[^"]*noindex', s):
            problems.append('%s: no noindex meta' % url)
        t = text_of(s)
        for a in ALLOW:
            t = re.sub(a, ' ', t, flags=re.I)
        for pat in BANNED:
            m = re.search(pat, t, re.I)
            if m:
                problems.append('%s: banned wording %r (%r)' % (url, pat, t[max(0, m.start() - 30):m.end() + 30]))
        if '—' in s or '–' in s:
            problems.append('%s: em/en dash' % url)
        if 'class="site-head"' not in s and 'class="wrap site-head"' not in s:
            problems.append('%s: no Studios header' % url)
        if 'full-foot' not in s:
            problems.append('%s: no Studios footer' % url)
        if 'rel="canonical"' in s or 'og:url' in s:
            problems.append('%s: canonical/og:url on a hidden page' % url)
        if 'not available to order' not in s:
            problems.append('%s: no "not available to order" status line' % url)
    po = srcs.get('/labs/preserve-one', '')
    if po:
        if 'A computed heat-up is not a validated process.' not in po:
            problems.append('preserve-one: mandatory sentence missing')
        for need in ('About 20 minutes', '18 to 24 minutes', '80 percent', 'computed', 'Engineering design Rev A, not available to order'):
            if need not in po:
                problems.append('preserve-one: missing %r' % need)
        for g in ('Consumer', 'Military applications', 'Lab grade'):
            if g not in po:
                problems.append('preserve-one: grade %s missing' % g)
        if po.count('Target only') < 3:
            problems.append('preserve-one: each grade must say "Target only"')
        if not re.search(r'process authority', po):
            problems.append('preserve-one: no process-authority wording')
    el = srcs.get('/labs/electronics', '')
    if el:
        for sec in ('Beam lamp', 'Power strip', 'Backup UPS', 'Air purifier', 'Aura diffuser'):
            if '<h2>%s</h2>' % sec not in el:
                problems.append('electronics: section %s missing' % sec)
        for need in ('mains-side parts come from a listed ODM module'.lower(), 'need a listed odm module and lab approval'):
            if need not in el.lower():
                problems.append('electronics: missing %r' % need)

    # hidden: not in the URL map, sitemap, robots, or linked from anywhere else
    for url in PAGES:
        if url in U.page_map().values():
            problems.append('%s is in url_map.page_map()' % url)
    for f in ('sitemap.xml', 'robots.txt'):
        c = open(os.path.join(SITE, f), encoding='utf-8').read() if os.path.exists(os.path.join(SITE, f)) else ''
        if '/labs' in c:
            problems.append('%s mentions /labs' % f)
    own = {os.path.normpath(os.path.join(SITE, r)) for r in PAGES.values()}
    for root, _, files in os.walk(SITE):
        for f in files:
            fp = os.path.join(root, f)
            if os.path.normpath(fp) in own or f == 'vercel.json' or not f.lower().endswith(('.html', '.js', '.css', '.xml', '.txt', '.json', '.tmpl', '.md')):
                continue
            try:
                c = open(fp, encoding='utf-8', errors='replace').read()
            except OSError:
                continue
            if re.search(r'/labs(/|"|\')|labs/preserve-one|labs/electronics|preserve-one', c):
                problems.append('%s references the hidden pages' % os.path.relpath(fp, SITE))
    for f in ('shared/bar.tmpl', 'shared/foot.tmpl'):
        fp = os.path.join(SITE, f)
        if os.path.exists(fp) and 'labs' in open(fp).read():
            problems.append('%s links /labs' % f)
    # vercel.json X-Robots-Tag rule
    import json
    cfg = json.load(open(os.path.join(SITE, 'vercel.json')))
    ok = False
    for h in cfg.get('headers', []):
        if any(x['key'] == 'X-Robots-Tag' and 'noindex' in x['value'] for x in h['headers']):
            if all(re.fullmatch(h['source'].replace('(/.*)?', '(/.*)?'), pth) for pth in PAGES) or all(re.fullmatch(h['source'], pth + '/') for pth in PAGES):
                ok = True
    if not ok:
        problems.append('vercel.json: no X-Robots-Tag noindex rule matching both hidden paths')
    for pth in PAGES:  # the rule must not leak onto public pages
        for h in cfg.get('headers', []):
            if any(x['key'] == 'X-Robots-Tag' for x in h['headers']) and re.fullmatch(h['source'], '/games'):
                problems.append('X-Robots-Tag rule matches the public /games')
        break

    # logos untouched
    r = subprocess.run(['git', '-C', ROOT, 'diff', '--stat', 'origin/main', '--', 'site/assets/logo.png', 'site/assets/logo-white.png',
                        'site/favicon.svg', 'site/favicon.png', 'site/assets/og-default.png'], capture_output=True, text=True)
    if r.returncode != 0:
        problems.append('git diff failed: %s' % r.stderr.strip()[:120])
    elif r.stdout.strip():
        problems.append('logo/favicon files differ from origin/main:\n' + r.stdout)
    ref = open(os.path.join(SITE, 'how-we-work.html'), encoding='utf-8').read()
    mark = re.search(r'<a class="mark".*?</a>', ref, re.S).group(0)
    fmark = re.search(r'<a class="ff-mark".*?</a>', ref, re.S).group(0)
    for url, s in srcs.items():
        if mark not in s or fmark not in s:
            problems.append('%s: Studios mark markup differs from how-we-work.html' % url)

    for p in problems:
        print('FAIL', p)
    print('%d hidden pages, %d problem(s)' % (len(srcs), len(problems)))
    return 1 if problems else 0


if __name__ == '__main__':
    sys.exit(main())
