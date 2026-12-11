#!/usr/bin/env python3
"""
Artisan Coat — static "From the Blog" blocks on site pages.

    python3 blog-automation/blog_teasers.py          # (re)write every block
    python3 blog-automation/blog_teasers.py --check  # exit 1 if any block is stale

Each block is a <section data-blog-teaser="..."> inserted before the WhatsApp
speed-quote section. The homepage block always shows the 4 newest posts, so the
daily writer must re-run this script after adding a post. Service pages use the
curated lists below; add a slug here when a new post clearly belongs on a page.
Real <a> links, no JavaScript, so crawlers can reach posts from the main site.
"""
import json, os, re, sys, html

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
POSTS = json.load(open(os.path.join(ROOT, 'blog', 'posts.json'), encoding='utf-8'))
BY = {p['slug']: p for p in POSTS}

CURATED = {
    'services.html': ('Guides Before You Book', [
        'concrete-resurfacing-vs-replacement-toronto', 'how-long-does-concrete-resurfacing-last-toronto',
        'poured-concrete-toronto', 'best-time-to-resurface-concrete-toronto']),
    'jewelstone.html': ('Jewelstone, Explained', [
        'what-is-jewelstone-decorative-concrete-toronto', 'trending-exterior-concrete-designs-gta-2026',
        'stamped-concrete-overlay-toronto', 'how-long-does-concrete-resurfacing-last-toronto']),
    'microcement.html': ('Microcement Ideas &amp; Costs', [
        'microcement-over-tile-toronto', 'microcement-kitchen-island-toronto',
        'dark-microcement-bathroom-toronto', 'microcement-range-hood-toronto']),
    'concrete-repair-toronto.html': ('Repair Guides', [
        'concrete-crack-repair-toronto', 'efflorescence-concrete-repair-toronto',
        'failed-concrete-coating-repair-gta', 'can-you-resurface-cracked-concrete-toronto']),
    'driveway-resurfacing-toronto.html': ('Driveway Guides', [
        'new-concrete-driveway-toronto', 'exposed-aggregate-overlay-toronto',
        'stamped-concrete-toronto', 'ice-melt-safe-for-concrete-toronto']),
    'porch-resurfacing-toronto.html': ('Porch &amp; Steps Guides', [
        'concrete-steps-resurfacing-toronto', 'new-concrete-front-steps-toronto',
        'tile-to-decorative-concrete-porch-steps-vaughan', 'what-is-jewelstone-decorative-concrete-toronto']),
    'patio-resurfacing-toronto.html': ('Patio Ideas &amp; Costs', [
        'fire-pit-patio-concrete-overlay-toronto', 'stamped-concrete-toronto',
        'stamped-concrete-overlay-toronto', 'trending-exterior-concrete-designs-gta-2026']),
    'pool-deck-resurfacing-toronto.html': ('Pool Deck Guides', [
        'pool-deck-resurfacing-toronto-2026', 'protect-concrete-freeze-thaw-toronto',
        'concrete-sealing-staining-toronto', 'best-time-to-resurface-concrete-toronto']),
}
HOME = ('Latest From the Blog', [p['slug'] for p in POSTS[:4]])

START = '<!-- BLOG TEASER START -->'
END = '<!-- BLOG TEASER END -->'
ANCHOR = '<!-- WHATSAPP SPEED QUOTE -->'


def block(title, slugs):
    cards = []
    for s in slugs:
        p = BY[s]
        cards.append(
            f'      <a class="blog-teaser-card" href="blog/{s}.html">\n'
            f'        <span class="blog-teaser-cat">{html.escape(p["category"])}</span>\n'
            f'        <span class="blog-teaser-title">{html.escape(p["title"], quote=False)}</span>\n'
            f'        <span class="blog-teaser-more">Read the guide &rarr;</span>\n'
            f'      </a>\n')
    return f'''{START}
<section class="section-alt" data-blog-teaser aria-labelledby="blog-teaser-heading">
  <style>
    .blog-teaser-grid {{ display:grid; grid-template-columns:repeat(4,1fr); gap:20px; }}
    @media (max-width:1000px) {{ .blog-teaser-grid {{ grid-template-columns:repeat(2,1fr); }} }}
    @media (max-width:560px) {{ .blog-teaser-grid {{ grid-template-columns:1fr; }} }}
    .blog-teaser-card {{ display:flex; flex-direction:column; gap:10px; background:#fff; border:1px solid #e5e0d6; border-radius:4px; padding:22px; text-decoration:none; transition:border-color .2s, transform .2s; }}
    .blog-teaser-card:hover {{ border-color:rgba(196,151,42,.6); transform:translateY(-3px); }}
    .blog-teaser-cat {{ font-family:'Inter',sans-serif; font-size:.65rem; font-weight:700; letter-spacing:.12em; text-transform:uppercase; color:var(--gold); }}
    .blog-teaser-title {{ font-family:'Cormorant Garamond',serif; font-size:1.15rem; font-weight:600; line-height:1.3; color:#111; flex:1; }}
    .blog-teaser-more {{ font-family:'Inter',sans-serif; font-size:.78rem; font-weight:600; color:#6a6460; }}
    .blog-teaser-all {{ text-align:center; margin-top:32px; }}
    .blog-teaser-all a {{ font-family:'Inter',sans-serif; font-size:.85rem; font-weight:600; color:var(--gold); text-decoration:none; }}
  </style>
  <div class="container">
    <div class="section-header">
      <span class="eyebrow">From the Blog</span>
      <h2 class="section-title" id="blog-teaser-heading">{title}</h2>
    </div>
    <div class="blog-teaser-grid">
{''.join(cards)}    </div>
    <div class="blog-teaser-all"><a href="/blog/">All guides &rarr;</a></div>
  </div>
</section>
{END}
'''


def render(page):
    title, slugs = HOME if page == 'index.html' else CURATED[page]
    missing = [s for s in slugs if s not in BY]
    if missing:
        raise SystemExit(f'{page}: unknown slugs {missing}')
    return block(title, slugs)


HUB_START = '<!-- MICROCEMENT HUB START -->'
HUB_END = '<!-- MICROCEMENT HUB END -->'


def hub_block():
    """Every microcement guide, linked from microcement.html (the hub page)."""
    items = []
    for p in POSTS:
        if 'microcement' not in p['slug']:
            continue
        if not os.path.exists(os.path.join(ROOT, 'blog', p['slug'] + '.html')):
            continue
        items.append(f'        <li><a href="blog/{p["slug"]}.html">{html.escape(p["title"], quote=False)}</a></li>\n')
    return f'''{HUB_START}
<section class="section" aria-labelledby="mc-hub-heading">
  <style>
    .mc-hub-list {{ columns:2; column-gap:40px; list-style:none; padding:0; margin:0 auto; max-width:1000px; }}
    @media (max-width:700px) {{ .mc-hub-list {{ columns:1; }} }}
    .mc-hub-list li {{ break-inside:avoid; padding:9px 0; border-bottom:1px solid #e5e0d6; }}
    .mc-hub-list a {{ font-family:'Inter',sans-serif; font-size:.92rem; color:#222; text-decoration:none; }}
    .mc-hub-list a:hover {{ color:var(--gold); }}
  </style>
  <div class="container">
    <div class="section-header">
      <span class="eyebrow">Microcement Guides</span>
      <h2 class="section-title" id="mc-hub-heading">Every Microcement Guide, by Room and Topic</h2>
    </div>
    <ul class="mc-hub-list">
{''.join(items)}    </ul>
  </div>
</section>
{HUB_END}
'''


def sync_hub(check):
    path = os.path.join(ROOT, 'microcement.html')
    h = open(path, encoding='utf-8').read()
    new = hub_block()
    if HUB_START in h:
        cur = h[h.index(HUB_START):h.index(HUB_END) + len(HUB_END) + 1]
        if cur == new:
            return True
        if check:
            return False
        h = h.replace(cur, new)
    else:
        if check:
            return False
        if ANCHOR not in h:
            raise SystemExit(f'microcement.html: no {ANCHOR} anchor')
        h = h.replace(ANCHOR, new + ANCHOR, 1)
    open(path, 'w', encoding='utf-8').write(h)
    print('updated microcement hub')
    return True


def main():
    check = '--check' in sys.argv
    stale = []
    for page in list(CURATED) + ['index.html']:
        path = os.path.join(ROOT, page)
        h = open(path, encoding='utf-8').read()
        new = render(page)
        if START in h:
            cur = h[h.index(START):h.index(END) + len(END) + 1]
            if cur == new:
                continue
            if check:
                stale.append(page); continue
            h = h.replace(cur, new)
        else:
            if check:
                stale.append(page); continue
            if ANCHOR not in h:
                raise SystemExit(f'{page}: no {ANCHOR} anchor')
            h = h.replace(ANCHOR, new + ANCHOR, 1)
        open(path, 'w', encoding='utf-8').write(h)
        print('updated', page)
    if not sync_hub(check):
        stale.append('microcement.html (hub)')
    if check:
        if stale:
            print('stale blog teaser blocks:', ', '.join(stale)); sys.exit(1)
        print('blog teaser blocks up to date')


if __name__ == '__main__':
    main()
