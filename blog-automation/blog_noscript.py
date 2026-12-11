#!/usr/bin/env python3
"""
Artisan Coat — keep the <noscript> fallback on blog/index.html in sync with
blog/posts.json so every post has a crawlable static link on the blog index.

    python3 blog-automation/blog_noscript.py          # rewrite the block
    python3 blog-automation/blog_noscript.py --check  # exit 1 if stale
"""
import json, os, re, sys, html

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
INDEX = os.path.join(ROOT, 'blog', 'index.html')
POSTS = json.load(open(os.path.join(ROOT, 'blog', 'posts.json'), encoding='utf-8'))


def render():
    cards = []
    for p in POSTS:
        cards.append(
            '      <article class="post-card">\n'
            '        <div class="post-card-body">\n'
            f'          <div class="post-meta"><span class="post-category">{html.escape(p["category"])}</span></div>\n'
            f'          <a href="{p["slug"]}.html" class="post-title">{html.escape(p["title"], quote=False)}</a>\n'
            f'          <p class="post-excerpt">{html.escape(p["excerpt"], quote=False)}</p>\n'
            f'          <a href="{p["slug"]}.html" class="post-read-more">Read Article <span>&rarr;</span></a>\n'
            '        </div>\n'
            '      </article>\n')
    return '<noscript>\n      <div class="posts-grid">\n' + ''.join(cards) + '      </div>\n    </noscript>'


def ensure_breadcrumbs():
    """Add BreadcrumbList JSON-LD (Home > Blog > post) to any post that lacks it."""
    import glob
    added = 0
    for f in sorted(glob.glob(os.path.join(ROOT, 'blog', '*.html'))):
        if f.endswith('index.html'):
            continue
        s = open(f, encoding='utf-8').read()
        if 'BreadcrumbList' in s or s.count('</head>') != 1:
            continue
        can = re.search(r'<link rel="canonical" href="([^"]+)"', s)
        url = can.group(1) if can else 'https://artisancoat.ca/blog/' + os.path.basename(f)
        h1 = re.search(r'<h1[^>]*>(.*?)</h1>', s, re.S)
        if h1:
            name = html.unescape(re.sub(r'<[^>]+>', ' ', h1.group(1)))
        else:
            t = re.search(r'<title>(.*?)</title>', s, re.S)
            name = html.unescape(t.group(1).split('|')[0]) if t else os.path.basename(f)
        name = ' '.join(name.split())
        d = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Home", "item": "https://artisancoat.ca/"},
            {"@type": "ListItem", "position": 2, "name": "Blog", "item": "https://artisancoat.ca/blog/"},
            {"@type": "ListItem", "position": 3, "name": name, "item": url}]}
        blk = '<script type="application/ld+json">\n' + json.dumps(d, indent=2, ensure_ascii=False) + '\n</script>\n'
        open(f, 'w', encoding='utf-8').write(s.replace('</head>', blk + '</head>'))
        added += 1
    if added:
        print(f'breadcrumb schema added to {added} post(s)')


def main():
    if '--check' not in sys.argv:
        ensure_breadcrumbs()
    h = open(INDEX, encoding='utf-8').read()
    m = re.search(r'<noscript>.*?</noscript>', h, re.S)
    if not m:
        raise SystemExit('blog/index.html has no <noscript> block')
    new = render()
    if m.group(0) == new:
        print('noscript block up to date'); return
    if '--check' in sys.argv:
        print('noscript block is stale: run python3 blog-automation/blog_noscript.py'); sys.exit(1)
    open(INDEX, 'w', encoding='utf-8').write(h[:m.start()] + new + h[m.end():])
    print(f'noscript block rewritten with {len(POSTS)} posts')


if __name__ == '__main__':
    main()
