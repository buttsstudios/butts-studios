#!/usr/bin/env python3
"""Single source of truth for the buttsstudios.com URL map (2026-10-28, STUDIOS-URL-MAP-1).

Canonical URLs have no .html. Page files keep their names in the repo; at deploy, stage_pages() moves each page to
<clean path>/index.html so the clean URL is served directly by the filesystem.

No forwarding (Principal 2026-10-28: "no forwarding except for the domains we particularly setup for the purpose of
forwarding"): retired URLs (old .html paths, /slate, /titles/the-channels, the old game/store subdomains) are not
redirected; they stop existing (404), and the old subdomains are removed (~/go-remove-studios-subdomains.sh).
scripts/check_url_map.py proves every LEGACY_PATHS entry 404s and that vercel.json carries no redirect rules.
"""
import glob
import os
import re

SITE = os.path.normpath(os.environ.get('STUDIOS_SITE') or os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'site'))

# file (relative to site/) -> canonical clean path
STATIC_PAGES = {
    'index.html': '/',
    'books.html': '/books',
    'video.html': '/video',
    'games.html': '/games',
    'channels.html': '/channels',
    'work.html': '/work',
    # 2026-11-02: nav is About / Releases / Work / Shop; /releases = the studio's own titles, /work = made for others.
    'releases.html': '/releases',
    'how-we-work.html': '/how-we-work',
    'terms.html': '/terms',
    'privacy.html': '/privacy',
    'refunds.html': '/refunds',
    'titles/talon.html': '/titles/talon',
    'titles/the-little-things.html': '/titles/the-little-things',
    'titles/us-against-the-world.html': '/titles/us-against-the-world',
    # STUDIOS-COHESION-1 (2026-10-28): contact page + fold-ins for the retiring novels./film./animation./clients. sites
    'contact.html': '/contact',
    'titles/the-signal.html': '/titles/the-signal',
    'video/film.html': '/video/film',
    'video/animation.html': '/video/animation',
}

# Games run in their own Vercel projects and are served under /games/<slug> by a proxy rewrite (same pattern as /shop).
GAMES = {
    # former_host = the subdomain each game used to live on (DNS removed 2026-11-02); kept only so checks can name it.
    'glowgrid': {'origin': 'https://glb-game.vercel.app', 'former_host': 'glb.buttsstudios.com', 'basepath': False},
    'cards': {'origin': 'https://butts-cards.vercel.app', 'former_host': 'cards.buttsstudios.com', 'basepath': True},
    'sliding-numbers': {'origin': 'https://butts-puzzle.vercel.app', 'former_host': 'puzzle.buttsstudios.com', 'basepath': True},
}

# Butts Studios has NO subdomains (Principal 2026-10-28 "fix butts studios to no subdomain"; 2026-11-02 "if any subdomain
# exists for butts studios it should be removed"). All ten are removed from DNS/Vercel, not forwarded. Nothing in site/,
# games/ or nginx/ may name them, even as plain text. Path replacements:
RETIRED_HOSTS = ['glb.buttsstudios.com', 'cards.buttsstudios.com', 'puzzle.buttsstudios.com', 'games.buttsstudios.com',
                 'portal.buttsstudios.com', 'store.buttsstudios.com',
                 'novels.buttsstudios.com', 'film.buttsstudios.com', 'animation.buttsstudios.com', 'clients.buttsstudios.com']
RETIRED_HOST_PATHS = {
    'glb.buttsstudios.com': '/games/glowgrid', 'cards.buttsstudios.com': '/games/cards',
    'puzzle.buttsstudios.com': '/games/sliding-numbers', 'games.buttsstudios.com': '/games', 'portal.buttsstudios.com': '/games',
    'store.buttsstudios.com': '/shop', 'novels.buttsstudios.com': '/books', 'film.buttsstudios.com': '/video/film',
    'animation.buttsstudios.com': '/video/animation', 'clients.buttsstudios.com': '/work',
}
# Kept for older callers; every pending host is now removed.
PENDING_REMOVAL_HOSTS = []
# Dead partner / typo domains that must never appear either (butts-studios.com hyphenated; retired partner sites).
DEAD_DOMAINS = ['butts-studios.com', '5am.com', 'charbondew.com', 'pablopodcasto.com']

# Everything the Principal-facing site has ever linked or served (live crawl 2026-10-28 plus repo history).
LEGACY_PATHS = [
    '/index.html', '/books.html', '/video.html', '/games.html', '/slate.html', '/work.html', '/portfolio.html',
    '/partnerships.html', '/how-we-work.html', '/terms.html', '/privacy.html', '/refunds.html',
    '/titles/talon.html', '/titles/the-little-things.html', '/titles/us-against-the-world.html',
    '/titles/runwae-and-glb.html', '/titles/the-channels.html', '/slate', '/titles/the-channels', '/the-signal',
    '/refund', '/channels.html',
    # STUDIOS-WORK-PAGE-1 (2026-10-28), reorganized 2026-11-02: folded into /releases (own titles) and /work (made for
    # others); sources kept as data in scripts/sources/. No forwarding: these 404.
    '/titles', '/portfolio', '/partnerships', '/titles/runwae-and-glb',
]


def clean_target(path):
    """Clean URL path -> ('file', relpath) | ('proxy', slug) | None."""
    path = path.rstrip('/') or '/'
    for f, clean in page_map().items():
        if clean == path:
            return ('file', f)
    if path == '/shop' or path.startswith('/shop/'):
        return ('proxy', 'shop')
    if path.startswith('/games/') and path.split('/')[2] in GAMES:
        return ('proxy', path.split('/')[2])
    return None


def portfolio_slugs():
    return sorted(os.path.basename(p)[:-5] for p in glob.glob(os.path.join(SITE, 'portfolio', '*.html')))


def page_map():
    """file -> clean path, including the generated portfolio item pages."""
    m = dict(STATIC_PAGES)
    for s in portfolio_slugs():
        m['portfolio/%s.html' % s] = '/portfolio/%s' % s
    return m


# Hidden pages (2026-11-19, R1119-STUDIOS-HIDDEN-LABS): deployed but NOT in page_map, sitemap, robots or any nav/footer/link.
# They carry <meta name=robots noindex> and the X-Robots-Tag header below. To show a page: add it to STATIC_PAGES, link it, drop it here.
HIDDEN_PATHS = ['/labs/preserve-one', '/labs/electronics']
HIDDEN_SOURCE = '/labs/(preserve-one|electronics)(/.*)?'
HIDDEN_ROBOTS = 'noindex, nofollow, noarchive'

SHOP_ORIGIN = 'https://shop-buttsstudios.vercel.app'

# R1119-HQ4-STUDIOS-47 (2026-11-20): security headers. Same CSP family as the GLB/Runwae shops. inline scripts are allowed by hash (R1119-HQ4-STUDIOS-103); 'unsafe-inline' remains for the game pages (Next bootstraps + onclick handlers) and for
# styles: the pages carry an inline theme snippet and the Next game builds inline their bootstrap; no nonce/hash pipeline yet.
# HSTS: includeSubDomains WITHOUT preload (preload only once every subdomain is confirmed https-only).
HSTS = 'max-age=63072000; includeSubDomains'

def inline_script_hashes():
    """R1119-HQ4-STUDIOS-103: CSP hashes of every executable inline <script> on the pages that carry APEX_CSP
    (all of site/ except work/ subpages, which carry WORK_CSP). Replaces 'unsafe-inline' for scripts."""
    import base64, glob, hashlib, os, re
    root = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'site')
    out = set()
    for f in glob.glob(os.path.join(root, '**', '*.html'), recursive=True):
        if os.sep + 'work' + os.sep in os.path.relpath(f, root).join([os.sep, '']):
            continue
        for m in re.finditer(r'<script\b([^>]*)>(.*?)</script>', open(f, encoding='utf-8').read(), re.S):
            if 'src=' in m.group(1) or 'application/ld+json' in m.group(1):
                continue
            out.add("'sha256-%s'" % base64.b64encode(hashlib.sha256(m.group(2).encode('utf-8')).digest()).decode())
    return sorted(out)

APEX_CSP = "default-src 'self'; script-src 'self' %s; style-src 'self' 'unsafe-inline' https://fonts.googleapis.com; font-src 'self' https://fonts.gstatic.com data:; img-src 'self' data: https:; media-src 'self' https:; connect-src 'self'; frame-src https://www.youtube-nocookie.com https://www.youtube.com; form-action 'self' mailto: https://checkout.stripe.com https://buy.stripe.com; frame-ancestors 'none'; base-uri 'self'; object-src 'none'" % ' '.join(inline_script_hashes())
GAME_CSP = "default-src 'self'; script-src 'self' 'unsafe-inline'; style-src 'self' 'unsafe-inline' https://fonts.googleapis.com; font-src 'self' https://fonts.gstatic.com data:; img-src 'self' data: https://*.stripe.com; media-src 'self' data: blob:; connect-src 'self' https://api.stripe.com https://*.googleapis.com https://*.firebaseio.com; frame-src https://checkout.stripe.com; form-action 'self' https://checkout.stripe.com https://buy.stripe.com; frame-ancestors 'none'; base-uri 'self'; object-src 'none'"
WORK_CSP = "frame-ancestors 'none'; base-uri 'self'; object-src 'none'"
GAMES_RE = '(cards|glowgrid|sliding-numbers)'
ACAO_SELF = 'https://buttsstudios.com'


def _h(*pairs):
    return [{'key': k, 'value': v} for k, v in pairs]


def build_headers():
    common = _h(('Strict-Transport-Security', HSTS), ('X-Frame-Options', 'DENY'), ('X-Content-Type-Options', 'nosniff'),
                ('Referrer-Policy', 'strict-origin-when-cross-origin'), ('Permissions-Policy', 'camera=(), microphone=(), geolocation=()'))
    return [
        {'source': '/(.*)', 'headers': common},
        {'source': '/((?!shop(?:/|$)|work/.|games/(?:cards|glowgrid|sliding-numbers)(?:/|$)).*)', 'headers': _h(('Content-Security-Policy', APEX_CSP))},
        {'source': '/work/(.+)', 'headers': _h(('Content-Security-Policy', WORK_CSP))},
        {'source': '/games/' + GAMES_RE, 'headers': _h(('Content-Security-Policy', GAME_CSP), ('Access-Control-Allow-Origin', ACAO_SELF))},
        {'source': '/games/' + GAMES_RE + '/(.*)', 'headers': _h(('Content-Security-Policy', GAME_CSP))},
        # R1119-HQ4-STUDIOS-101: static HTML/JS/policy pages never send ACAO *; APIs (api/) send none.
        {'source': '/((?!api/)(?!games/[^/]+/api/).*)', 'headers': _h(('Access-Control-Allow-Origin', ACAO_SELF))},
        {'source': '/', 'headers': _h(('Access-Control-Allow-Origin', ACAO_SELF))},
        {'source': '/((?!assets/|shop|games/|work/)[^.]+)', 'headers': _h(('Access-Control-Allow-Origin', ACAO_SELF))},
        {'source': '/assets/(.*)', 'headers': [{'key': 'Cache-Control', 'value': 'public, max-age=604800'}]},
        {'source': HIDDEN_SOURCE, 'headers': _h(('X-Robots-Tag', HIDDEN_ROBOTS))},
    ]


def build_vercel():
    """vercel.json for the buttsstudios.com project. No redirects (no forwarding); clean paths are served by the
    staged layout (stage_pages); only the separately deployed shop and games are proxied under this domain."""
    rewrites = [
        {'source': '/shop', 'destination': SHOP_ORIGIN + '/shop/'},
        {'source': '/shop/:path*', 'destination': SHOP_ORIGIN + '/shop/:path*'},
    ]
    for slug, g in GAMES.items():
        if g['basepath']:
            rewrites.append({'source': '/games/%s' % slug, 'destination': '%s/games/%s' % (g['origin'], slug)})
            rewrites.append({'source': '/games/%s/:path*' % slug, 'destination': '%s/games/%s/:path*' % (g['origin'], slug)})
        else:
            rewrites.append({'source': '/games/%s' % slug, 'destination': g['origin'] + '/'})
            rewrites.append({'source': '/games/%s/:path*' % slug, 'destination': g['origin'] + '/:path*'})
    return {
        'cleanUrls': False,
        'trailingSlash': False,
        'headers': build_headers(),
        'rewrites': rewrites,
    }


def staged_file(f):
    """Repo page file -> path inside the deploy stage (clean path + /index.html; the home page stays index.html)."""
    clean = page_map().get(f)
    if clean is None or clean == '/':
        return f
    return clean.lstrip('/') + '/index.html'


def stage_pages(stage):
    """Move every page in a staged copy of site/ to <clean>/index.html, so /books serves and /books.html 404s.
    Browsers resolve relative refs against the URL, which does not change, so page content needs no edit."""
    moves = []
    for f in sorted(page_map(), key=lambda x: -x.count('/')):  # deepest first: titles/talon.html before slate.html
        dst = staged_file(f)
        if dst == f:
            continue
        src_p, dst_p = os.path.join(stage, f), os.path.join(stage, dst)
        if not os.path.isfile(src_p):
            continue
        if os.path.exists(dst_p):
            raise SystemExit('stage_pages: %s already exists' % dst)
        os.makedirs(os.path.dirname(dst_p), exist_ok=True)
        os.rename(src_p, dst_p)
        moves.append((f, dst))
    return moves


if __name__ == '__main__':
    import json
    import sys
    if '--write-vercel' in sys.argv:
        with open(os.path.join(SITE, 'vercel.json'), 'w') as fh:
            json.dump(build_vercel(), fh, indent=2)
            fh.write('\n')
        print('wrote site/vercel.json')
    if '--stage' in sys.argv:
        stage = sys.argv[sys.argv.index('--stage') + 1]
        moved = stage_pages(stage)
        print('staged %d pages as <clean>/index.html' % len(moved))
    if '--write-sitemap' in sys.argv:
        # R1119-HQ4-STUDIOS-36 (2026-11-20): the generated portfolio item pages are noindex, so they stay out of the sitemap while they are.
        urls = sorted(set(u for u in page_map().values() if not u.startswith('/portfolio/')) | {'/games/%s' % g for g in GAMES} | {'/shop'})
        # R1119-HQ4-STUDIOS-107: <lastmod> on every URL, from real change dates only (never invented, never today's date by default).
        # Apex pages: date of the last git commit that touched the page file. Games and /shop live in other repos: their dates come
        # from scripts/lastmod_external.json (last content commit of that repo, source recorded beside each date).
        import subprocess
        ext = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'lastmod_external.json')))
        by_url = {u: f for f, u in page_map().items()}

        def lastmod(u):
            if u in ext:
                return ext[u]['lastmod']
            out = subprocess.run(['git', 'log', '-1', '--format=%cs', '--', os.path.join(SITE, by_url[u])], capture_output=True, text=True, cwd=SITE).stdout.strip()
            if not out:
                raise SystemExit('no git date for %s: refusing to invent a lastmod' % u)
            return out
        body = ''.join('  <url><loc>https://buttsstudios.com%s</loc><lastmod>%s</lastmod></url>\n' % (u, lastmod(u)) for u in urls)
        with open(os.path.join(SITE, 'sitemap.xml'), 'w') as fh:
            fh.write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + body + '</urlset>\n')
        with open(os.path.join(SITE, 'robots.txt'), 'w') as fh:
            fh.write('User-agent: *\nAllow: /\nSitemap: https://buttsstudios.com/sitemap.xml\n')
        print('wrote sitemap.xml, robots.txt')
