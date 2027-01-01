# Builder brief: non-commodity pages (batch Jan 6 to Feb 4, 2027)

Repo: `F:\ubersuggest\beautyfeetnow`. US foot-care site, Amazon affiliate (tag beautyfeetnow-20).

You get a list of slugs. For each one you build, from scratch:
- `content/articles/<slug>.json`, with a working interactive tool or compiled dataset at its heart
- Figure 1 (a 1600 x 900 diagram or chart)
- one tall infographic

Finish one page completely (all checks passed, file saved) before you start the next, in the order given. If you are cut off, finished pages must be usable.

## Read first

1. `site_build/TOOLKIT.md`: the tool types and every field. Required reading.
2. Your pages in `content/graphics/plan-60.json`: title, keyword, supporting queries, category, cluster, slot, tool and `notes`. The notes are rules.
3. One model article for structure, tone and HTML: `content/articles/over-the-counter-athletes-foot-treatment.json` (tool page with data) and, for a plain guide body, `content/articles/seed-corn-on-foot.json`.
4. `content/products.json`: the only product keys you may use.
5. `F:\ubersuggest\graphics-tools\README.md`, and run `diagram.py` and `infographic_pro.py` once with no arguments to see the spec format.

Use your own temp folder for crops and scratch files: `C:/Users/User/AppData/Local/Temp/claude/s/353775858554/scratchpad/nc60/<your-builder-name>/`.

## Why these pages exist

Anyone can write "what is gout in the foot". The page must give the reader something they cannot get from the top 10 results: an answer for their own case, a compiled table with a source per row, or a dated plan. So:
- Build the tool first, from sources you opened. Then write the article around it.
- The text near the top tells the reader what the tool does for them. Do not repeat the tool's whole content in prose.
- Include one short passage on how the tool was built: which sources, what it cannot tell you.

## Facts (the most important part)

- Open 4 to 8 reputable pages per topic with WebFetch before you write. Good ones: AAOS OrthoInfo, FootCareMD, APMA, Cleveland Clinic, Mayo Clinic, NHS, MedlinePlus, Merck Manual, AAD, AAFP, NIAMS, NIDDK, CDC, FDA, eCFR on Cornell LII, CMS / Medicare.gov, DailyMed, USDA, PubMed and PMC abstracts, Cochrane. For size charts: the maker's own size page. If a site blocks you, use another. Cite only URLs that loaded for you.
- Every number has a named source, in the same sentence or the table row: days, weeks, percent, mg, mmHg, cm, sizes. If you cannot source it, say it without a number. Nothing from memory.
- Write in your own words. No copied sentences.
- Published scores and rules (Ottawa rules, gout score, CEAP and similar) must be copied exactly from the source and named.
- If two sources disagree, show both.

## Never

- Claim or imply testing, hands-on use, patients, experts on staff, a podiatrist author or reviewer, lab work, surveys. The byline is the team. Honest wording: "built by our team from published guidance", "we compiled this table from ...".
- "cure", "guaranteed", "100%", "safe for everyone", "diagnose yourself".
- Alcohol remedies (no wine, beer, vodka or Listerine soaks), pork products, tobacco, gambling, adult topics. In food data, leave out pork and alcoholic drinks rows completely.
- Drug doses beyond what an OTC label or public guidance says. For prescription drugs: "your doctor decides".
- A year in the title, slug or headings. Prices. Brand rankings.

## Safety

- Red flags go in the tool (as `stops`) and in a "when to see a doctor" H2. Use them where they apply: cannot bear weight, deformity, open wound, spreading redness, fever, pus; one-sided calf swelling, chest pain or short breath; sudden cold, pale or blue foot; diabetes, numbness or poor circulation with any foot wound.
- Diabetes, neuropathy, poor circulation: see a clinician before any home treatment of skin, nails, warts or wounds, and before compression.
- Pregnancy: ask the midwife or doctor. Children: pediatrician.

## The article JSON

Fields: `slug, type, status, title, card_title, meta_description, category, cluster, role, kicker, centerpiece, date_published, date_modified, answer, intro, tools, body, figures, rail, related, faqs, sources, about`, plus `shop` if you use `{{shop}}`.

- `"type": "info"`, `"status": "scheduled"` (never "published"), `"role": "support"`.
- `kicker`, `category`, `cluster`, `date_published`, `date_modified`: copy from the plan entry (both dates are its `slot`).
- `title` and `card_title`: the plan title. Change wording only for accuracy, keep the keyword near the start.
- `meta_description`: 140 to 158 characters, with the keyword, naming the tool.
- `answer`: `<p><strong>One direct answer, 40 words or fewer.</strong> 2 to 3 short sentences with conditions and a safety line.</p>`
- `intro`: `<p class="bf-kt"><strong>Key takeaways</strong></p><ul>` with 5 one-fact bullets, all sourced in the body.
- `body`: HTML only (`h2 h3 p ul ol li strong a`, tables as `<div class="bf-table"><table><thead>...` with `scope="col"`).
  - 6 to 8 H2s, each a question people search (use the supporting queries). The first sentence under each H2 answers it.
  - One comparison table and one numbered list at least. 1,000 to 1,700 words. No filler.
  - `{{figure:diagram}}` right after the first `</p>` that follows the 2nd `<h2>`. `{{figure:infographic}}` as the very last thing.
- Products: 1 to 3 `{{product:key|1 to 3 plain sentences}}` boxes, only where a catalog product truly fits the problem, never next to an open wound or a red flag. For types the catalog lacks, use one `{{shop}}` block instead. If neither fits, use none. Respect maker warnings: the HoMedics manual says not for people with diabetes.
- `rail`: the keys you used in boxes (0 to 4). `related`: 4 slugs from the same topic.
- `faqs`: 5 or 6 `{"q","a"}`, real question wordings, answer first, 2 to 4 sentences.
- `sources`: `[{"title": "Publisher: Page title", "url": "..."}]`, every page you used, 5 or more.
- `about`: one paragraph: "This page summarizes published guidance from X, Y and Z. The tool was built by our team from those sources. It is general information, not a diagnosis. See <a href=\"/how-we-test/\">how we research</a>." Adjust to what you did.
- Links: every link to an article is `{{link:slug|anchor}}`. Allowed targets: any slug in `content/articles/` or in `plan-60.json` (other builders are writing those now; the link switches on by itself when the page goes live). Never invent a slug. 4 to 7 links in `body`, each anchor once, none in the answer or key takeaways. The anchor is the target's topic in natural words. Category hubs are plain `<a href="/orthotics-and-insoles/">` style links.
- If a live page already covers a subtopic in depth, give it 1 or 2 sentences and link.
- Plain American English, short sentences, one fact per sentence, no hype, no em dash chains.
- Save: UTF-8, `json.dump(a, f, indent=1, ensure_ascii=False)`, newline at the end, `newline='\n'`.

## Graphics

- Figure 1: `python -I F:/ubersuggest/graphics-tools/diagram.py content/graphics/<slug>-diagram.json` (spec has `"brand_name": "Beauty Feet Now"`, `"site": "beautyfeetnow.com"`, `"slug"`, `"size": "wide"`, `"file": "F:/ubersuggest/beautyfeetnow/assets/images/diagrams/<slug>-diagram.webp"`), or, when you have real numbers to compare, `python -I site_build/bar_chart.py content/graphics/<slug>-diagram.json assets/images/diagrams/<slug>-diagram.webp`.
- Infographic: `python -I F:/ubersuggest/graphics-tools/infographic_pro.py content/graphics/<slug>-infographic.json` (`"brand": "beautyfeetnow"`, `"slug"`, `"file": "F:/ubersuggest/beautyfeetnow/assets/images/infographics/<slug>-infographic.webp"`, 4 sections, a `sources` list). It must show something Figure 1 does not. Icons car, windshield and wiper are for another site. The hero `value` is 5 characters or fewer.
- Every number in a graphic comes from a source of the article. Graphics, tool and text must agree.
- Look at each image once with the Read tool (crop the infographic into 2 or 3 parts first). Fix clipped or crowded text, then move on.
- `figures`: `"diagram": {"src": "/assets/images/diagrams/<slug>-diagram.webp", "alt", "caption": "Figure 1: ... Sources: ...", "kind": "diagram", "w": 1600, "h": 900}` and `"infographic": {"src": "/assets/images/infographics/<slug>-infographic.webp", "alt", "caption": "Infographic: ... Free to share with credit and a link to this page.", "kind": "infographic", "w": 1200, "h": <real height>}`.

## Checks before a page counts as finished

1. `python -I site_build/render.py --check <slug>`: 2 figures, the right tool type, no error.
2. Work 3 realistic cases through your tool by hand (add up the points, or the calc tests, or look up 3 sizes in the source chart). Fix what comes out wrong or unsafe. A red-flag answer must always show its stop.
3. Grep your JSON, case-insensitive, and fix every hit that is not a sourced fact or a plain negative: `tested|testing|laborator|our (patients|experts|podiatrist)|100%|guarantee|cure|best |wine|beer|vodka|listerine|pork|bacon`.
4. The answer, tool, table, figures and FAQ give the same numbers.

## Hard limits

- NEVER run `site_build/render.py` without `--check` or `--preview`. It would write a live page.
- No git. Never run publish_scheduler.py, migrate.py or any .py in the repo root.
- Never edit toolkit.py, tools.py, render.py, CSS, JS, products.json, schedule_manifest.json, the plan, or files of a slug that is not yours. If the toolkit blocks you, say so in your report and choose another way to shape the data.

## Report back (short)

Per slug: tool type and what it returns, word count, number of sources and the 2 main URLs, product keys or shop items, the `--check` line, and anything you could not source, left out, or are unsure about.
