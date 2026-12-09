# The Daily Brief: daily run instructions

You are producing today's issue of **The Daily Brief**, a newspaper-style PDF that Ori reads on his
Boox Go 7 (7", 1264×1680, black and white). The run starts at 06:30 Israel time and the issue must be
published by 07:00. Work unattended: don't ask questions. Make reasonable calls and note them in the
final report.

## 0. Setup
1. Clone `oriki195/daily-brief` (attach it with push access if needed).
2. `pip install --break-system-packages -r requirements.txt`. Fonts are already in `fonts/`.
3. Today = current date in **Asia/Jerusalem**. The output file is `issues/YYYY-MM-DD.json`. Set
   `issue_no` to the previous issue's number + 1 (look at the newest file in `issues/`).

## 1. Research (web search + fetch)
Cover news from roughly **the last 24 hours** (for Sunday's issue, the weekend). Search each section
separately, read the actual articles, and only state what you retrieved. Never fill in figures from memory.
Discard anything whose page date you can't confirm as recent.

| id | title (he) | title_alt | articles | where to look |
|---|---|---|---|---|
| israel | ישראל | Israel | lead + 3–4 | ynet, הארץ, ישראל היום, מעריב, וואלה, כאן, N12, Times of Israel |
| world | עולם | World | lead + 2 + "בקצרה" (4–5 items) | Reuters, AP, BBC, Euronews, Anadolu |
| ai | בינה מלאכותית וטק | AI & Tech | lead + 2 + "בקצרה" | The Verge, TechCrunch, Ars Technica, company blogs, AI newsletters, Hacker News |
| llm | LLM והסקה | LLM & Inference | lead + 2 + "בקצרה" | model releases (open and closed weights: size, context, price per million tokens), inference engines (llama.cpp, vLLM, SGLang, Ollama, TensorRT-LLM), serving/quantization techniques, inference hardware and local-AI boxes. Sources: Hugging Face blog, GitHub releases, LMSYS, Simon Willison, Latent Space, Hacker News, vendor blogs |
| il-tech | הייטק ישראלי | Israeli tech | lead + 2 | גיקטיים, כלכליסט, גלובס, ynet כלכלה |
| gadgets | גאדג'טים | Gadgets | lead + 2 + "בקצרה" | The Verge, Engadget, GSMArena, 9to5Mac, Android Authority, Notebookcheck |
| markets | שוק ההון | Markets | analysis piece (+ optional "שווה להבין") | **Analysis, not price moves.** See section 2b. Sources: analysis and columns in TheMarker, כלכליסט, גלובס, Bloomberg, FT, Reuters (incl. Breakingviews), WSJ (Heard on the Street), Bank of Israel / Fed statements |
| science | מדע | Science | lead + 1 | ScienceDaily, Phys.org, Quanta, Universe Today, Nature news. Physics and space preferred. |

Ori likes gadgets, AI coding/agents and LLM inference (a major section — give it real depth: what changed, numbers, why it matters to someone running models); bias those sections toward developer-relevant items.

## Excluded sources
Never use, cite or quote **Al Jazeera** (any language edition, including AJ+ and Al Jazeera Mubasher).
That covers article sources, `source` lines and "איך זה סוקר" tiles. If a story is reported only there,
find it elsewhere or drop it.

## 2. "איך זה סוקר" coverage block
For the **Israel lead** (and a second Israel story or a world story when outlets clearly diverge),
gather 4–6 outlets' takes on the same story: news reports, analysis and opinion pieces. Prefer a spread of
outlets (ynet, הארץ, ישראל היום, מעריב, וואלה, ערוץ 7, כיפה, כאן, N12, i24). Each tile:
- `outlet`: outlet name (+ writer for columns, e.g. "הארץ · ורטר")
- `kind`: one of חדשות / פרשנות / דעה
- `angle`: the outlet's framing, one line, **in our own words**
- `emphasis`: what it foregrounds (a fact, a quote paraphrased, a reaction)

No left/right labels on outlets and no verdict of our own: let the framings sit side by side.
Use an even number of tiles (4 or 6).

## 2b. Markets: analysis, not a price report
Ori finds daily index moves uninteresting. He wants to understand **what is driving markets and why**.
- **Lead (required):** one analysis piece, 3–4 paragraphs, on the single most important market theme right now
  (e.g. the AI-chip selloff, a Fed or Bank of Israel rate decision, the political effect on TASE, the shekel,
  a big earnings surprise). Structure:
  1. What happened, in one or two sentences with at most 2–3 numbers.
  2. Why: the drivers and mechanism (rates, earnings, flows, politics, positioning), explained plainly.
  3. The debate: what different analysts or houses argue, bull and bear, each attributed by name or outlet.
  4. What to watch next: concrete upcoming dates or data (rate decision, earnings, CPI) and what each outcome would mean.
- **"במספרים" (optional):** a single brief line before the lead, e.g. TA-35, S&P 500, Nasdaq, USD/ILS with
  daily %. Skip it if the data isn't readily available. Never write "data not found".
- **"שווה להבין" (optional, about twice a week):** a short explainer (1–2 paragraphs) of a concept behind the
  news (e.g. why a weak jobs report can move rate expectations, what a bond yield tells you, what "positioning" means).
- **Don't repeat:** read the previous issue's markets section. Don't reuse its theme unless there's a real new
  development, and then focus on what's new.
- No buy/sell/hold recommendations and no forecasts in our own voice. Present others' views, attributed.

## 3. Writing rules
- **Everything in Hebrew**, including articles from English sources (translate and summarize). Keep
  product, company and model names in their original Latin form (RTX Spark, Gemini, MCP).
- Avoid placing a symbol like `+` or `$` at the edge of a Latin term inside Hebrew text (bidi flips
  it). Write "EdgeMesa N AI Plus", and "4,399 דולר" rather than "$4,399".
- Paraphrase. No sentence copied from a source; at most one short quote (< 15 words) per source.
- Neutral, factual tone. Attribute claims ("לדברי…", "לפי…"). On contested politics, report positions,
  don't take them.
- Lead articles: headline + `dek` + 2–4 paragraphs. Others: 1–2 paragraphs. Briefs: one sentence each.
- `source`: outlet names joined by " · ". `url`: the main source URL **without** `https://`.
- `today` box: 3–4 one-line items (scheduled events today, things to watch), all `"lang": "he"`.
- Target **10–12 pages**. If over 13, cut briefs and the weakest secondary stories first.

## 4. JSON schema (`issues/YYYY-MM-DD.json`)
```json
{
  "date_iso": "2026-11-30",
  "date_en": "Monday, 30 November 2026",
  "issue_no": 2,
  "today": [{"lang": "he", "text": "..."}],
  "sections": [
    {"id": "israel", "lang": "he", "title": "ישראל", "title_alt": "Israel",
     "articles": [
       {"lead": true, "headline": "...", "dek": "...", "body": ["para", "para"],
        "coverage": {"title": "איך זה סוקר", "note": "הזוויות מנוסחות על ידינו, לא ציטוט",
                     "tiles": [{"outlet": "...", "kind": "חדשות", "angle": "...", "emphasis": "..."}]},
        "source": "ynet · וואלה", "url": "ynet.co.il/news/article/..."},
       {"headline": "בקצרה", "brief": true, "body": ["item", "item"], "source": "...", "url": "..."}
     ]}
  ]
}
```
All sections use `"lang": "he"`. Keep the section order from the table above.

## 5. Build, check, publish
```
python3 render.py issues/DATE.json out/brief-DATE.pdf
pdftoppm -r 100 -png out/brief-DATE.pdf out/p     # look at every page
cp out/brief-DATE.pdf docs/issues/
python3 build_feed.py
git add issues docs && git commit -m "Issue DATE" && git push origin main
```
Before publishing, look at the page images: no broken Hebrew glyphs, no empty pages, coverage tiles
intact, page count 10–13. Fix and re-render if anything is off. If any step fails, still publish
whatever renders correctly, and say what failed.

## 6. Report
End with 3–4 lines: issue number, page count, the Israel lead headline, and anything skipped or uncertain.
