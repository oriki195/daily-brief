#!/usr/bin/env python3
"""Build RSS + OPDS feeds and an index page from the PDFs in docs/issues/.

Keeps the newest KEEP issues in the feeds. Served by GitHub Pages from docs/.
usage: python3 build_feed.py
"""
import re
from datetime import datetime, timezone, timedelta
from email.utils import format_datetime
from pathlib import Path
from xml.sax.saxutils import escape

BASE = "https://oriki195.github.io/daily-brief"
TITLE = "The Daily Brief"
KEEP = 14
IL = timezone(timedelta(hours=2))  # publish stamp: 07:00 Israel time
DOCS = Path(__file__).resolve().parent / "docs"


def issues():
    out = []
    for p in (DOCS / "issues").glob("brief-*.pdf"):
        m = re.match(r"brief-(\d{4}-\d{2}-\d{2})\.pdf$", p.name)
        if m:
            d = datetime.fromisoformat(m.group(1)).replace(hour=7, tzinfo=IL)
            out.append((d, p))
    return sorted(out, reverse=True)[:KEEP]


def rss(items):
    now = format_datetime(datetime.now(timezone.utc))
    rows = []
    for d, p in items:
        url = f"{BASE}/issues/{p.name}"
        label = d.strftime("%A, %-d %B %Y")
        rows.append(f"""  <item>
    <title>{TITLE} — {escape(label)}</title>
    <link>{url}</link>
    <guid isPermaLink="true">{url}</guid>
    <pubDate>{format_datetime(d)}</pubDate>
    <description>{escape(label)} edition (PDF)</description>
    <enclosure url="{url}" length="{p.stat().st_size}" type="application/pdf"/>
  </item>""")
    return f"""<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0"><channel>
  <title>{TITLE}</title>
  <link>{BASE}/</link>
  <description>Daily Hebrew + English news brief, laid out for the Boox Go 7</description>
  <lastBuildDate>{now}</lastBuildDate>
{chr(10).join(rows)}
</channel></rss>
"""


def opds(items):
    now = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    rows = []
    for d, p in items:
        url = f"{BASE}/issues/{p.name}"
        rows.append(f"""  <entry>
    <title>{TITLE} — {d.strftime('%Y-%m-%d')}</title>
    <id>urn:daily-brief:{d.strftime('%Y-%m-%d')}</id>
    <updated>{d.astimezone(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')}</updated>
    <author><name>{TITLE}</name></author>
    <link rel="http://opds-spec.org/acquisition" href="{url}" type="application/pdf"/>
  </entry>""")
    return f"""<?xml version="1.0" encoding="UTF-8"?>
<feed xmlns="http://www.w3.org/2005/Atom" xmlns:opds="http://opds-spec.org/2010/catalog">
  <id>urn:daily-brief:catalog</id>
  <title>{TITLE}</title>
  <updated>{now}</updated>
  <link rel="self" href="{BASE}/opds.xml" type="application/atom+xml;profile=opds-catalog;kind=acquisition"/>
  <link rel="start" href="{BASE}/opds.xml" type="application/atom+xml;profile=opds-catalog;kind=acquisition"/>
{chr(10).join(rows)}
</feed>
"""


def index(items):
    li = "\n".join(f'<li><a href="issues/{p.name}">{d.strftime("%A, %-d %B %Y")}</a></li>' for d, p in items)
    return f"""<!doctype html><meta charset="utf-8"><meta name="viewport" content="width=device-width">
<title>{TITLE}</title><style>body{{font:18px Georgia,serif;max-width:32em;margin:2em auto;padding:0 1em}}li{{margin:.5em 0}}</style>
<h1>{TITLE}</h1><p><a href="feed.xml">RSS</a> · <a href="opds.xml">OPDS</a></p><ul>{li}</ul>
"""


if __name__ == "__main__":
    items = issues()
    (DOCS / "feed.xml").write_text(rss(items), encoding="utf-8")
    (DOCS / "opds.xml").write_text(opds(items), encoding="utf-8")
    (DOCS / "index.html").write_text(index(items), encoding="utf-8")
    (DOCS / ".nojekyll").write_text("")
    print(f"feeds built with {len(items)} issue(s)")
