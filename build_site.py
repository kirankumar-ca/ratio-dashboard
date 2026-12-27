#!/usr/bin/env python3
"""Builds docs/index.html: the sample dashboard as one web page, with no program behind it.

Run it again after changing page.html, ratios.py, sample.py or site/sample-api.js.
"""
import base64
import hashlib
import json
import os

from ratios import NOT_FOR_LENDERS
from sample import Sample

ROOT = os.path.dirname(os.path.abspath(__file__))
URL = "https://kirankumar-ca.github.io/ratio-dashboard/"
CODE = "https://github.com/kirankumar-ca/ratio-dashboard"
ABOUT = "21 financial ratios for 30 invented companies on one screen. Tap any number to learn what it means."


def read(*parts):
    with open(os.path.join(ROOT, *parts), encoding="utf-8") as f:
        return f.read()


def sample():
    s, companies = Sample(), []
    for code, name, sector, lender in s.companies:
        year, day = s.year[code], s.day[code]
        now = year[-1][0]
        companies.append({
            "code": code, "name": name, "sector": sector, "lender": lender, "about": s.about[code],
            "prev": s.prev[code], "now": round(s.price[code], 2),
            "f": {k: round(v, 6) if isinstance(v, float) else v for k, v in s.accounts[code].items()},
            "day": [[t - now, p] for t, p in day], "year": [[t - now, p] for t, p in year]})
    return {"badge": s.badge, "note": s.note, "notForLenders": sorted(NOT_FOR_LENDERS), "companies": companies}


def swap(text, old, new):
    if text.count(old) != 1:
        raise SystemExit("page.html has changed: cannot find %r once" % old)
    return text.replace(old, new)


def build():
    data = json.dumps(sample(), separators=(",", ":")).replace("<", "\\u003c")
    page = read("page.html")
    page = swap(page, '<script nonce="@@NONCE@@">\n',
                "<script>\n{\n" + swap(read("site", "sample-api.js"), "/*SAMPLE*/null", data) + "}\n")
    page = swap(page, '<footer id="ft"></footer>', '<footer><span id="ft"></span> <a href="%s">Get the free code</a></footer>' % CODE)
    start = page.index("<script>") + len("<script>")
    script = page[start:page.index("</script>", start)]
    digest = base64.b64encode(hashlib.sha256(script.encode()).digest()).decode()
    csp = ("default-src 'none'; script-src 'sha256-%s'; style-src 'unsafe-inline'; img-src data:; "
           "base-uri 'none'; form-action 'none'" % digest)
    head = ('<meta http-equiv="Content-Security-Policy" content="%s"><meta name="referrer" content="no-referrer">'
            '<meta name="description" content="%s"><meta property="og:title" content="Ratio dashboard">'
            '<meta property="og:description" content="%s"><meta property="og:url" content="%s">'
            '<meta property="og:image" content="%smarket-map.png"><meta name="twitter:card" content="summary_large_image">'
            % (csp, ABOUT, ABOUT, URL, URL))
    return swap(page, "<title>Ratio dashboard</title>", head + "\n<title>Ratio dashboard</title>")


if __name__ == "__main__":
    out = os.path.join(ROOT, "docs", "index.html")
    with open(out, "w", encoding="utf-8", newline="\n") as f:
        f.write(build())
    print("Wrote docs/index.html, %d KB" % (os.path.getsize(out) // 1024))
