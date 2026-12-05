#!/usr/bin/env python3
"""
Artisan Coat — WebP derivatives for blog images and blog-index cards.

    python3 blog-automation/webp_images.py          # build anything missing/stale
    python3 blog-automation/webp_images.py --check  # exit 1 if anything is missing

For every images/blog/*.jpg:
  images/blog/<name>.webp          same size, quality 80   (used by <picture> in posts)
For every *-hero.jpg additionally:
  images/blog/<name>-800.webp      800px wide              (srcset for phones)
For every post in blog/posts.json:
  images/blog/cards/<slug>.webp    800px wide card image   (blog/index.html grid)
  and posts.json gets "cardImage": "https://artisancoat.ca/images/blog/cards/<slug>.webp"

The JPGs stay: they remain the og:image / manifest heroImage and the <img>
fallback for browsers without WebP.
"""
import json, os, re, sys
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BLOG_IMG = os.path.join(ROOT, 'images', 'blog')
CARDS = os.path.join(BLOG_IMG, 'cards')
MANIFEST = os.path.join(ROOT, 'blog', 'posts.json')
INDEX = os.path.join(ROOT, 'blog', 'index.html')
Q = 80


def stale(src, dst):
    return not os.path.exists(dst) or os.path.getmtime(dst) < os.path.getmtime(src)


def save_webp(src, dst, width=None):
    im = Image.open(src).convert('RGB')
    if width and im.width > width:
        im = im.resize((width, round(im.height * width / im.width)), Image.LANCZOS)
    im.save(dst, 'WEBP', quality=Q, method=6)


def card_source(slug, hero):
    """Same rule as blog/index.html: an explicit postImages entry wins, else the hero."""
    h = open(INDEX, encoding='utf-8').read()
    m = re.search(r'const postImages = \{(.*?)\};', h, re.S)
    pm = dict(re.findall(r"'([a-z0-9-]+)':\s*'([^']+)'", m.group(1))) if m else {}
    src = pm.get(slug) or hero.replace('https://artisancoat.ca/', '../')
    return os.path.normpath(os.path.join(ROOT, 'blog', src))


def main():
    check = '--check' in sys.argv
    missing, made = [], 0
    os.makedirs(CARDS, exist_ok=True)
    for f in sorted(os.listdir(BLOG_IMG)):
        if not f.lower().endswith('.jpg'):
            continue
        src = os.path.join(BLOG_IMG, f)
        targets = [(src, os.path.join(BLOG_IMG, f[:-4] + '.webp'), None)]
        if f.endswith('-hero.jpg'):
            targets.append((src, os.path.join(BLOG_IMG, f[:-4] + '-800.webp'), 800))
        for s, d, w in targets:
            if stale(s, d):
                if check:
                    missing.append(os.path.relpath(d, ROOT)); continue
                save_webp(s, d, w); made += 1
    posts = json.load(open(MANIFEST, encoding='utf-8'))
    changed = False
    for p in posts:
        src = card_source(p['slug'], p['heroImage'])
        dst = os.path.join(CARDS, p['slug'] + '.webp')
        url = f'https://artisancoat.ca/images/blog/cards/{p["slug"]}.webp'
        if not os.path.exists(src):
            missing.append(f'card source missing for {p["slug"]}: {src}'); continue
        if stale(src, dst):
            if check:
                missing.append(os.path.relpath(dst, ROOT)); continue
            save_webp(src, dst, 800); made += 1
        if p.get('cardImage') != url:
            if check:
                missing.append(f'posts.json cardImage for {p["slug"]}'); continue
            p['cardImage'] = url; changed = True
    if changed:
        with open(MANIFEST, 'w', encoding='utf-8') as fh:
            json.dump(posts, fh, indent=2, ensure_ascii=False); fh.write('\n')
    if check:
        if missing:
            print(f'{len(missing)} webp derivative(s) missing or stale:')
            for m in missing: print('  -', m)
            sys.exit(1)
        print('webp derivatives up to date')
    else:
        print(f'webp: {made} file(s) written; manifest {"updated" if changed else "unchanged"}')


if __name__ == '__main__':
    main()
