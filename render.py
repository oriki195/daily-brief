#!/usr/bin/env python3
"""Render a daily-brief issue (JSON) into a PDF sized for the Boox Go 7 (1264x1680 @ 300 ppi).

usage: python3 render.py issues/2026-11-29.json out/brief-2026-11-29.pdf
"""
import json
import sys
from datetime import date
from pathlib import Path

from jinja2 import Template
from pyluach import dates as hdates
from weasyprint import HTML

ROOT = Path(__file__).resolve().parent
HE_MONTHS = ["ינואר", "פברואר", "מרץ", "אפריל", "מאי", "יוני", "יולי",
             "אוגוסט", "ספטמבר", "אוקטובר", "נובמבר", "דצמבר"]
HE_DAYS = ["שני", "שלישי", "רביעי", "חמישי", "שישי", "שבת", "ראשון"]

# Boox Go 7: 1264 x 1680 px at 300 ppi -> 4.2133 x 5.6 in
PAGE_W, PAGE_H = "4.2133in", "5.6in"


def font_faces():
    # Hebrew+Latin subsets are pre-merged into one TTF per weight (fonts/merged):
    # WeasyPrint garbles text when one line mixes two unicode-range faces.
    css = []
    fams = {"Frank Ruhl Libre": ("frank-ruhl-libre", [400, 500, 700, 900]),
            "Heebo": ("heebo", [400, 500, 700, 800])}
    for fam, (slug, weights) in fams.items():
        for w in weights:
            f = ROOT / "fonts" / "merged" / f"{slug}-{w}.ttf"
            css.append(f"@font-face{{font-family:'{fam}';font-weight:{w};src:url('{f.as_uri()}')}}")
    for w in (400, 600, 700):
        for style in ("normal", "italic"):
            f = ROOT / "fonts" / f"source-serif-4-latin-{w}-{style}.woff"
            if f.exists():
                css.append(f"@font-face{{font-family:'Source Serif 4';font-weight:{w};font-style:{style};src:url('{f.as_uri()}')}}")
    for w in (700, 900):
        f = ROOT / "fonts" / f"playfair-display-latin-{w}-normal.woff"
        css.append(f"@font-face{{font-family:'Playfair Display';font-weight:{w};src:url('{f.as_uri()}')}}")
    return "\n".join(css)


CSS = """
@page {
  size: %(w)s %(h)s;
  margin: 0.2in 0.19in 0.3in 0.19in;
  @bottom-center { content: counter(page); font: 600 6.5pt 'Heebo'; color: #222; }
  @bottom-left  { content: string(sec-en); font: 500 6pt 'Heebo'; color: #444; text-transform: uppercase; letter-spacing: .08em; }
  @bottom-right { content: string(sec-he); font: 500 6.5pt 'Heebo'; color: #444; }
}
@page :first { @bottom-left { content: none } @bottom-right { content: none } @bottom-center { content: none } }

html { font-size: 8.6pt; color: #000; }
body { margin: 0; font-family: 'Source Serif 4', 'Frank Ruhl Libre', serif; line-height: 1.36; }
a { color: inherit; text-decoration: none; }

/* ---------- front page ---------- */
.front { text-align: center; }
.mast { font: 900 27pt/1 'Playfair Display', serif; letter-spacing: -.01em; margin-top: .04in; }
.mast-he { font: 800 13pt/1.1 'Heebo'; margin-top: 2pt; }
.dateline { display: flex; justify-content: space-between; border-top: 1.6pt solid #000; border-bottom: .6pt solid #000;
            margin-top: 6pt; padding: 2.5pt 0; font: 500 7pt 'Heebo'; }
.dateline .he { direction: rtl; }
.box { text-align: start; border: .8pt solid #000; padding: 5pt 7pt; margin-top: 9pt; }
.box h3 { font: 800 7pt 'Heebo'; letter-spacing: .14em; text-transform: uppercase; margin: 0 0 3pt; }
.box .row { font-size: 8.4pt; margin: 2pt 0; }
.box .row[dir=rtl] { font-family: 'Frank Ruhl Libre'; font-size: 9pt; }
.toc { margin-top: 9pt; text-align: start; }
.toc a { display: block; padding: 3.2pt 0; border-bottom: .4pt dotted #555; }
.toc .en { font: 700 9.5pt 'Source Serif 4'; }
.toc .pg { float: right; width: 16pt; text-align: right; font: 600 8pt 'Heebo'; padding-top: 1.5pt; }
.toc .pg::before { content: target-counter(attr(data-t url), page); }
.toc .he { float: right; font: 700 9.5pt 'Heebo'; direction: rtl; }
.colophon { margin-top: 8pt; font: 400 6.3pt 'Heebo'; color: #444; }

/* ---------- sections ---------- */
section.sec { margin-top: 10pt; }
section.sec:first-of-type { break-before: page; margin-top: 0; }
.sec-head { break-after: avoid; break-inside: avoid; page-break-inside: avoid; }
article { break-inside: auto; }
h2, .dek { break-after: avoid; }
.src { break-before: avoid; }
.sec-head { background: #000; color: #fff; padding: 3pt 6pt 2.5pt; margin-bottom: 7pt; overflow: hidden; }
.sec-head .alt { float: right; padding-top: 3pt; }
section[dir=rtl] .sec-head .alt { float: left; }
.sec-head .t { font: 800 11pt 'Heebo'; letter-spacing: .02em; }
.sec-head .t-en { font-family: 'Playfair Display'; font-weight: 900; font-size: 12pt; }
.sec-head .alt { font: 500 7pt 'Heebo'; opacity: .85; }
.sec-head { string-set: sec-en attr(data-en), sec-he attr(data-he); }

section[dir=rtl] { font-family: 'Frank Ruhl Libre', serif; font-size: 9.2pt; line-height: 1.42; }

article { margin-bottom: 8pt; padding-bottom: 7pt; border-bottom: .5pt solid #000; }
article:last-child { border-bottom: none; }
h2 { font-weight: 700; font-size: 11.2pt; line-height: 1.16; margin: 0 0 3pt; break-after: avoid; }
section[dir=ltr] h2 { font-family: 'Source Serif 4'; }
section[dir=rtl] h2 { font-family: 'Heebo'; font-weight: 800; font-size: 11pt; }
article.lead h2 { font-size: 14pt; line-height: 1.1; }
section[dir=rtl] article.lead h2 { font-size: 13.5pt; }
.dek { font-style: italic; font-size: 9pt; line-height: 1.3; margin: 0 0 4pt; color: #111; break-after: avoid; }
section[dir=rtl] .dek { font-style: normal; font-family: 'Heebo'; font-weight: 400; font-size: 8.8pt; }
p { margin: 0 0 3.5pt; text-align: justify; orphans: 2; widows: 2; }
section[dir=ltr] p { hyphens: auto; hyphenate-character: "-"; }
article.lead p:first-of-type::first-letter { font-weight: 700; }
ul.brief { list-style: none; padding: 0; margin: 0; }
ul.brief li { margin: 0 0 3.5pt; text-align: start; }
ul.brief li::before { content: "■  "; font-size: 5pt; vertical-align: 1.5pt; }
.src { font: 500 6.4pt 'Heebo'; color: #333; margin-top: 2pt; letter-spacing: .02em; }
.src a { border-bottom: .4pt solid #666; }
.cov { margin: 5pt 0 3pt; border-top: 1.4pt solid #000; padding-top: 3pt; font-size: 0; }
.cov-h { font: 800 8pt 'Heebo'; margin-bottom: 3pt; overflow: hidden; break-after: avoid; page-break-after: avoid; }
.cov-n { font: 400 6pt 'Heebo'; color: #444; float: left; padding-top: 1.5pt; }
.tile { display: inline-block; vertical-align: top; width: 48.5%%; box-sizing: border-box; border: .7pt solid #000;
        padding: 3pt 4pt; margin: 0 0 3pt; min-height: 52pt; break-inside: avoid; font-size: 8pt; line-height: 1.3; }
.tile:nth-of-type(odd) { margin-left: 3%%; }
.tile-o { font: 800 7.6pt 'Heebo'; margin-bottom: 1.5pt; }
.kind { font: 500 5.8pt 'Heebo'; border: .5pt solid #000; padding: 0 2pt; margin-right: 3pt; }
.tile-a { font-family: 'Frank Ruhl Libre'; font-size: 8.4pt; }
.tile-e { font: 400 7pt 'Heebo'; color: #222; margin-top: 2pt; }
.end { text-align: center; font: 900 10pt 'Playfair Display'; margin-top: 6pt; }
"""

TEMPLATE = Template("""<!doctype html>
<html><head><meta charset="utf-8"><title>The Daily Brief — {{ d.date_iso }}</title>
<style>{{ fonts }}{{ css }}</style></head>
<body>
<div class="front">
  <div class="mast">The Daily Brief</div>
  <div class="dateline"><span>{{ d.date_en }}</span><span>No. {{ d.issue_no }}</span><span class="he">{{ he_date }}</span></div>
  {% if d.today %}
  <div class="box"><h3>Today · היום</h3>
    {% for r in d.today %}<div class="row" dir="{{ 'rtl' if r.lang=='he' else 'ltr' }}">{{ r.text }}</div>{% endfor %}
  </div>{% endif %}
  <div class="toc">
    {% for s in d.sections %}<a href="#{{ s.id }}"><span class="pg" data-t="#{{ s.id }}"></span><span class="en">{{ s.title if s.lang=='en' else s.title_alt }}</span><span class="he">{{ s.title if s.lang=='he' else s.title_alt }}</span></a>
    {% endfor %}
  </div>
  <div class="colophon" dir="rtl">כתבות ממקורות באנגלית תורגמו · לחצו ↗ למקור</div>
</div>

{% for s in d.sections %}
<section class="sec" id="{{ s.id }}" dir="{{ 'rtl' if s.lang=='he' else 'ltr' }}" lang="{{ s.lang }}">
  <div class="sec-head" data-en="{{ s.title if s.lang=='en' else s.title_alt }}" data-he="{{ s.title if s.lang=='he' else s.title_alt }}">
    <span class="alt">{{ s.title_alt }}</span><span class="t {{ 't-en' if s.lang=='en' else '' }}">{{ s.title }}</span>
  </div>
  {% for a in s.articles %}
  <article class="{{ 'lead' if a.lead }}">
    <h2>{{ a.headline }}</h2>
    {% if a.dek %}<div class="dek">{{ a.dek }}</div>{% endif %}
    {% if a.brief %}<ul class="brief">{% for b in a.body %}<li>{{ b }}</li>{% endfor %}</ul>
    {% else %}{% for b in a.body %}<p>{{ b }}</p>{% endfor %}{% endif %}
    {% if a.coverage %}<div class="cov">
      <div class="cov-h"><span>{{ a.coverage.title }}</span><span class="cov-n">{{ a.coverage.note }}</span></div>
      {% for t in a.coverage.tiles %}<div class="tile"><div class="tile-o">{{ t.outlet }}<span class="kind">{{ t.kind }}</span></div><div class="tile-a">{{ t.angle }}</div><div class="tile-e">{{ t.emphasis }}</div></div>{% endfor %}
    </div>{% endif %}
    <div class="src">{{ a.source }}{% if a.url %} · <bdi dir="ltr"><a href="https://{{ a.url }}">↗ {{ a.url.split("/")[0] }}</a></bdi>{% endif %}</div>
  </article>
  {% endfor %}
  {% if loop.last %}<div class="end">— ◆ —</div>{% endif %}
</section>
{% endfor %}
</body></html>""")


def hebrew_date(iso):
    g = date.fromisoformat(iso)
    heb = hdates.GregorianDate(g.year, g.month, g.day).to_heb().hebrew_date_string()
    return f"יום {HE_DAYS[g.weekday()]} · {heb}"


def render(issue_path, out_path):
    d = json.loads(Path(issue_path).read_text(encoding="utf-8"))
    html = TEMPLATE.render(d=d, he_date=hebrew_date(d["date_iso"]), fonts=font_faces(),
                           css=CSS % {"w": PAGE_W, "h": PAGE_H})
    Path(out_path).parent.mkdir(parents=True, exist_ok=True)
    Path(out_path).with_suffix(".html").write_text(html, encoding="utf-8")
    doc = HTML(string=html, base_url=str(ROOT)).render()
    doc.write_pdf(out_path)
    return len(doc.pages)


if __name__ == "__main__":
    n = render(sys.argv[1], sys.argv[2])
    print(f"wrote {sys.argv[2]} ({n} pages)")
