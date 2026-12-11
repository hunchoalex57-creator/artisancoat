#!/usr/bin/env python3
"""
Artisan Coat — faster images on the main (non-blog) pages.

    python3 blog-automation/site_images.py          # build WebP files and rewrite pages
    python3 blog-automation/site_images.py --check  # exit 1 if any page image is missing them

For every <img src="images/NAME.jpg|png"> in the top-level *.html pages:
  - images/NAME.webp is made (quality 80, at most 1600px wide; the logo keeps its alpha)
  - the <img> is wrapped in <picture> with a WebP <source>; the JPG/PNG stays as fallback
  - width/height are added from the real file when missing (stops the page jumping)
  - decoding="async" is added

The blog has its own pipeline (webp_images.py + picture_tags.py); this script
does not touch blog/.
"""
import glob, os, re, sys
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
IMG_RE = re.compile(r'<img\b[^>]*?\ssrc="(/?)images/([A-Za-z0-9_-]+)\.(jpg|jpeg|png)"[^>]*>', re.S)
MAX_W = 1600


def webp_for(name, ext):
    src = os.path.join(ROOT, 'images', f'{name}.{ext}')
    dst = os.path.join(ROOT, 'images', f'{name}.webp')
    if not os.path.exists(src):
        return None
    if not os.path.exists(dst) or os.path.getmtime(dst) < os.path.getmtime(src):
        return src, dst
    return src, None


def build(src, dst):
    im = Image.open(src)
    im = im.convert('RGBA') if im.mode in ('RGBA', 'LA', 'P') else im.convert('RGB')
    if im.width > MAX_W:
        im = im.resize((MAX_W, round(im.height * MAX_W / im.width)), Image.LANCZOS)
    im.save(dst, 'WEBP', quality=80 if im.mode == 'RGB' else 90, method=6)


def process(path, check):
    h = open(path, encoding='utf-8').read()
    out, pos, todo = [], 0, []
    for m in IMG_RE.finditer(h):
        tag, slash, name, ext = m.group(0), m.group(1), m.group(2), m.group(3)
        got = webp_for(name, ext)
        if not got:
            continue
        src, dst = got
        wrapped = re.search(r'<picture>(?:(?!</picture>).)*$', h[max(0, m.start() - 300):m.start()], re.S)
        new = tag
        if ' width=' not in tag or ' height=' not in tag:
            w, hh = Image.open(src).size
            new = re.sub(r'<img\b', f'<img width="{w}" height="{hh}"', new, count=1)
            new = re.sub(r'\s(width|height)="[^"]*"(?=.*\s\1=)', '', new, flags=re.S)
        if 'decoding=' not in new:
            new = new.replace('<img ', '<img decoding="async" ', 1)
        if not wrapped:
            new = f'<picture><source type="image/webp" srcset="{slash}images/{name}.webp">{new}</picture>'
        if dst or new != tag:
            todo.append(path if new != tag else dst)
        if check:
            continue
        if dst:
            build(src, dst)
        out.append(h[pos:m.start()]); out.append(new); pos = m.end()
    if not check and out:
        out.append(h[pos:])
        nh = ''.join(out)
        if nh != h:
            open(path, 'w', encoding='utf-8').write(nh)
    return todo


def main():
    check = '--check' in sys.argv
    pending = []
    for p in sorted(glob.glob(os.path.join(ROOT, '*.html'))):
        pending += process(p, check)
    if check and pending:
        print('site images not optimized:', ', '.join(sorted({os.path.basename(x) for x in pending})))
        sys.exit(1)
    print('site images OK' if check else f'updated {len(set(pending))} items')


if __name__ == '__main__':
    main()
