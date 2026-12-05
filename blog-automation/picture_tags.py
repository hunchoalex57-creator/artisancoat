#!/usr/bin/env python3
"""
Artisan Coat — wrap blog images in <picture> with a WebP source.

    python3 blog-automation/picture_tags.py          # rewrite pages in place
    python3 blog-automation/picture_tags.py --check  # exit 1 if any blog <img> lacks a WebP source

Every <img src="../images/blog/NAME.jpg"> in blog/*.html becomes

  <picture>
    <source type="image/webp" srcset="../images/blog/NAME.webp">
    <img src="../images/blog/NAME.jpg" ...>
  </picture>

Hero images (NAME ends in -hero) get a responsive srcset so phones download the
800px version. Run blog-automation/webp_images.py first so the .webp files exist.
"""
import os, re, sys, glob

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
IMG_RE = re.compile(r'<img\b[^>]*\bsrc="\.\./images/blog/([a-z0-9-]+)\.jpg"[^>]*>', re.I)


def wrap(m):
    tag, name = m.group(0), m.group(1)
    if name.endswith('-hero') and os.path.exists(os.path.join(ROOT, 'images', 'blog', name + '-800.webp')):
        src = (f'<source type="image/webp" sizes="100vw" '
               f'srcset="../images/blog/{name}-800.webp 800w, ../images/blog/{name}.webp 1536w">')
    else:
        src = f'<source type="image/webp" srcset="../images/blog/{name}.webp">'
    return f'<picture>{src}{tag}</picture>'


def process(path, check):
    h = open(path, encoding='utf-8').read()
    out, pos, changed, bare = [], 0, 0, []
    for m in IMG_RE.finditer(h):
        before = h[max(0, m.start() - 400):m.start()]
        if re.search(r'<picture>(?:(?!</picture>).)*$', before, re.S):
            continue  # already wrapped
        if not os.path.exists(os.path.join(ROOT, 'images', 'blog', m.group(1) + '.webp')):
            bare.append(m.group(1) + '.webp missing'); continue
        out.append(h[pos:m.start()]); out.append(wrap(m)); pos = m.end(); changed += 1
    out.append(h[pos:])
    if check:
        return changed, bare
    if changed:
        open(path, 'w', encoding='utf-8').write(''.join(out))
    return changed, bare


def main():
    check = '--check' in sys.argv
    problems, total = [], 0
    for f in sorted(glob.glob(os.path.join(ROOT, 'blog', '*.html'))):
        changed, bare = process(f, check)
        total += changed
        rel = os.path.relpath(f, ROOT)
        if check and changed:
            problems.append(f'{rel}: {changed} blog image(s) without a <picture>/WebP source')
        problems += [f'{rel}: {b}' for b in bare]
    if check:
        if problems:
            print('\n'.join(problems)); sys.exit(1)
        print('all blog images have WebP sources')
    else:
        print(f'wrapped {total} image(s)')
        if problems: print('\n'.join(problems))


if __name__ == '__main__':
    main()
