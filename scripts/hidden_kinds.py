#!/usr/bin/env python3
"""Hidden kinds (Principal 2026-11-21: books, novels, film, comic hidden; novel/writings on hold, comic/film stay hidden
until a first product passes his review). HIDE, never delete: the pages and data stay in site/, are served 200 but
noindex (meta robots + X-Robots-Tag), unlinked from nav/footer/Releases, and absent from the sitemap.
Games, Channels, Work, Shop and the labs pages are not touched. Revert = remove the paths from HIDDEN and re-add the links.
"""
HIDDEN = ['/books', '/video', '/video/film', '/video/animation',
          '/titles/talon', '/titles/the-signal', '/titles/us-against-the-world', '/titles/the-little-things']
