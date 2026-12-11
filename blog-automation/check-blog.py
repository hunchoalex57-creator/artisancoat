#!/usr/bin/env python3
"""
Artisan Coat — blog consistency check. Run before every publish:

    python3 blog-automation/check-blog.py

Exits non-zero if anything is wrong. It catches the problems that have
bitten this site before:
  * blog/posts.json entries whose HTML page does not exist (they render as
    404 cards on /blog/)
  * live posts missing from blog/posts.json (invisible on /blog/)
  * live posts missing from sitemap.xml
  * manifest categories that do not match a filter on blog/index.html
  * internal links (href/src) to files that do not exist, in every HTML page
  * manifest heroImage URLs on artisancoat.ca that point to missing files
  * SEO/template rules on every post: title 50-60 chars, meta description
    140-160 chars, FAQPage JSON-LD questions that are not visible on the page,
    hot-linked (http) images, footer year, missing Article JSON-LD,
    fewer than 2 Keep Reading cards
  * WebP derivatives, <picture> tags, blog-index <noscript> list and the
    "From the Blog" teaser blocks being out of date (delegated to the sibling
    scripts in this folder)
"""
import datetime, html as htmlmod, subprocess
import json, os, re, sys
from urllib.parse import unquote

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
problems = []

# Posts merged into a main page for SEO (Dec 2026): their canonical points at that
# page and they stay out of sitemap.xml on purpose. Do not "fix" these two things.
CONSOLIDATED = {
    'how-much-does-concrete-resurfacing-cost-toronto': '/concrete-resurfacing-cost-toronto.html',
}

def rel(p): return os.path.relpath(p, ROOT)

# --- manifest vs files ------------------------------------------------------
posts = json.load(open(os.path.join(ROOT, 'blog', 'posts.json'), encoding='utf-8'))
live = sorted(f[:-5] for f in os.listdir(os.path.join(ROOT, 'blog'))
              if f.endswith('.html') and f != 'index.html')
slugs = [p['slug'] for p in posts]
for s in slugs:
    if s not in live:
        problems.append(f'manifest entry has no page: blog/{s}.html (move it to blog-automation/topics.json)')
for s in live:
    if s not in slugs and s not in CONSOLIDATED:
        problems.append(f'live post missing from blog/posts.json: {s}')
if len(set(slugs)) != len(slugs):
    problems.append('duplicate slugs in blog/posts.json')

# --- categories vs index filters -------------------------------------------
index_html = open(os.path.join(ROOT, 'blog', 'index.html'), encoding='utf-8').read()
filters = set(re.findall(r'data-filter="([^"]+)"', index_html)) - {'all'}
for p in posts:
    if p.get('category') not in filters:
        problems.append(f"category '{p.get('category')}' on {p['slug']} matches no blog/index.html filter {sorted(filters)}")

# --- sitemap ----------------------------------------------------------------
sitemap = open(os.path.join(ROOT, 'sitemap.xml'), encoding='utf-8').read()
in_sitemap = set(re.findall(r'blog/([a-z0-9-]+)\.html', sitemap))
for s in live:
    if s not in in_sitemap and s not in CONSOLIDATED:
        problems.append(f'live post missing from sitemap.xml: blog/{s}.html')
    if s in in_sitemap and s in CONSOLIDATED:
        problems.append(f'consolidated post should not be in sitemap.xml: blog/{s}.html')
for s in in_sitemap:
    if s != 'index' and s not in live:
        problems.append(f'sitemap.xml lists a page that does not exist: blog/{s}.html')

# --- hero images -------------------------------------------------------------
for p in posts:
    hi = p.get('heroImage', '')
    if hi.startswith('https://artisancoat.ca/'):
        if not os.path.exists(os.path.join(ROOT, hi[len('https://artisancoat.ca/'):])):
            problems.append(f'heroImage missing for {p["slug"]}: {hi}')

# --- internal links in every HTML page --------------------------------------
SKIP = ('http', 'mailto:', 'tel:', 'javascript:', 'data:', '//', '${')
for d, _, fs in os.walk(ROOT):
    if '/.git' in d or 'blog-automation' in d or 'blog-drafts' in d:
        continue
    for f in fs:
        if not f.endswith('.html'):
            continue
        fp = os.path.join(d, f)
        html = open(fp, encoding='utf-8', errors='replace').read()
        for m in re.finditer(r'(?:href|src)="([^"#?]+)', html):
            h = m.group(1).strip()
            if not h or h.startswith(SKIP):
                continue
            target = os.path.join(ROOT, h.lstrip('/')) if h.startswith('/') else os.path.normpath(os.path.join(d, unquote(h)))
            if os.path.isdir(target):
                target = os.path.join(target, 'index.html')
            if not os.path.exists(target):
                problems.append(f'broken link in {rel(fp)}: {h}')
        for m in re.finditer(r'https://artisancoat\.ca/([^"\s#?]+\.html)', html):
            if not os.path.exists(os.path.join(ROOT, m.group(1))):
                problems.append(f'broken absolute link in {rel(fp)}: {m.group(0)}')

# --- per-post SEO / template rules ------------------------------------------
YEAR = str(datetime.date.today().year)
def unesc(t): return htmlmod.unescape(t).replace('\u2019', "'")
for s in live:
    fp = os.path.join(ROOT, 'blog', s + '.html')
    h = open(fp, encoding='utf-8').read()
    m = re.search(r'<title>(.*?)</title>', h, re.S)
    title = unesc(m.group(1).strip()) if m else ''
    if not 50 <= len(title) <= 60:
        problems.append(f'blog/{s}.html: title tag is {len(title)} chars (want 50-60)')
    m = re.search(r'<meta name="description" content="([^"]*)"', h)
    desc = unesc(m.group(1)) if m else ''
    if not 140 <= len(desc) <= 160:
        problems.append(f'blog/{s}.html: meta description is {len(desc)} chars (want 140-160)')
    if not re.search(r'<h1[\s>]', h):
        problems.append(f'blog/{s}.html: no <h1>')
    # Home is "/" and the blog is "/blog/": index.html URLs duplicate them (SEO audit, Dec 2026).
    if re.search(r'href="(?:\.\./)?(?:blog/)?index\.html"', h):
        problems.append(f'blog/{s}.html: links to index.html; use href="/" for Home and "/blog/" for the blog')
    c = re.search(r'rel="canonical" href="([^"]+)"', h)
    want = CONSOLIDATED.get(s, f'/blog/{s}.html')
    if not c or not c.group(1).endswith(want):
        problems.append(f'blog/{s}.html: canonical missing or wrong')
    scripts = re.findall(r'<script type="application/ld\+json">(.*?)</script>', h, re.S)
    types = []
    body = re.sub(r'<script type="application/ld\+json">.*?</script>', '', h, flags=re.S)
    body_n = unesc(re.sub(r'<[^>]+>', ' ', body))
    for sc in scripts:
        try:
            d = json.loads(sc)
        except Exception as e:
            problems.append(f'blog/{s}.html: invalid JSON-LD ({e})'); continue
        types.append(d.get('@type'))
        if d.get('@type') == 'FAQPage':
            for q in d.get('mainEntity', []):
                if unesc(q.get('name', '')) not in body_n:
                    problems.append(f'blog/{s}.html: FAQ question not visible on page: {q.get("name","")[:60]}')
    if not ({'Article', 'BlogPosting', 'NewsArticle'} & set(types)):
        problems.append(f'blog/{s}.html: no Article JSON-LD')
    for m in re.finditer(r'<img[^>]+src="(https?://[^"]+)"', h):
        if 'artisancoat.ca' not in m.group(1):
            problems.append(f'blog/{s}.html: hot-linked image {m.group(1)[:70]}')
    y = re.search(r'©\s*(\d{4})', h)
    if y and y.group(1) != YEAR:
        problems.append(f'blog/{s}.html: footer year {y.group(1)} (today is {YEAR})')
    if len(re.findall(r'class="related-card"', h)) < 2:
        problems.append(f'blog/{s}.html: fewer than 2 Keep Reading cards')

# --- derived files kept by sibling scripts ---------------------------------
HERE = os.path.dirname(os.path.abspath(__file__))
for script in ('webp_images.py', 'picture_tags.py', 'blog_noscript.py', 'blog_teasers.py'):
    r = subprocess.run([sys.executable, '-I', os.path.join(HERE, script), '--check'],
                       capture_output=True, text=True)
    if r.returncode != 0:
        out = (r.stdout + r.stderr).strip().splitlines()
        problems.append(f'{script} --check failed: ' + (out[0] if out else 'no output') +
                        f'  (fix: python3 blog-automation/{script})')
for p in posts:
    ci = p.get('cardImage', '')
    if not ci.startswith('https://artisancoat.ca/') or not os.path.exists(os.path.join(ROOT, ci[len('https://artisancoat.ca/'):])):
        problems.append(f'cardImage missing for {p["slug"]} (run blog-automation/webp_images.py)')

if problems:
    print(f'{len(problems)} problem(s):')
    for p in problems:
        print('  -', p)
    sys.exit(1)
print(f'OK: {len(live)} live posts, {len(posts)} manifest entries, {len(in_sitemap)} blog URLs in sitemap, no broken links.')
