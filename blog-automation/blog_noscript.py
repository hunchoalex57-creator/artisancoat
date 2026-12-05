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


def main():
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
