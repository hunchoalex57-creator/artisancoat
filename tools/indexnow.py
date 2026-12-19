"""Tell Bing and the other IndexNow engines which pages changed.

Run after changes go live:   python3 tools/indexnow.py [url ...]
With no URLs it submits every page in sitemap.xml.
The key file 7d12f2b7c3cdc27f0e24b91944d00e06.txt at the site root must stay published.
"""
import json, re, sys, urllib.request, pathlib

HOST = "artisancoat.ca"
KEY = "7d12f2b7c3cdc27f0e24b91944d00e06"

urls = sys.argv[1:]
if not urls:
    sm = (pathlib.Path(__file__).resolve().parent.parent / "sitemap.xml").read_text()
    urls = re.findall(r"<loc>(.*?)</loc>", sm)
body = json.dumps({"host": HOST, "key": KEY,
                   "keyLocation": f"https://{HOST}/{KEY}.txt",
                   "urlList": urls}).encode()
req = urllib.request.Request("https://api.indexnow.org/indexnow", data=body,
                             headers={"Content-Type": "application/json; charset=utf-8"})
with urllib.request.urlopen(req) as r:
    print("IndexNow:", r.status, "for", len(urls), "URLs")
