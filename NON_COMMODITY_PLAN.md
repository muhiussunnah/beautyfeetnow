# Non-commodity content plan: Beauty Feet Now (started 2026-12-12)

## 1. What Google says

Google's AI-features guide has a section titled "Create valuable, non-commodity content for your audience". It says this will likely influence a site's presence in generative AI search "more than any of the other suggestions".

- **Commodity content** is common-knowledge content that "could originate from anyone". Google's example: "7 Tips for First-Time Homebuyers".
- **Non-commodity content** gives a unique expert or experienced take.
- Source: https://developers.google.com/search/docs/appearance/ai-features

Danny Sullivan defined non-commodity content at Google Search Central Live in Toronto (April 2026), as reported by Search Engine Roundtable. It has three traits:
- **Unique:** it has something others lack or cannot easily copy.
- **Specific:** it covers a particular case, not general rules.
- **Authentic:** it shows first-hand knowledge.

His example: a running store's "Top 10 things to consider when buying running shoes" is commodity content. A wear-pattern analysis of one customer's shoes is not.
- Source: https://www.seroundtable.com/google-commodity-content-41200.html

Google's own self-check on helpful content asks four questions:
1. Does the page give original information, research or analysis?
2. Does it add substantial value compared with other results?
3. Does it go beyond the obvious?
4. Does it avoid mainly summarizing others?
- Source: https://developers.google.com/search/docs/fundamentals/creating-helpful-content

"Information gain" comes from a Google patent (WO2020081082). Google has not confirmed that it uses this as a ranking score, so treat it as a direction, not a rule.

## 2. Our limits: honesty comes first

This site must never claim things it has not done:
- product testing
- patients
- a podiatrist author
- lab results

So we may only use non-commodity levers that are true:

| Lever | What it is | Who can do it |
|---|---|---|
| A. Interactive tools | The reader enters their case and gets an answer for their own feet. Built from named sources. | Claude, now |
| B. Our own datasets | We compile what no single source lists: label facts, manual warnings, recalls, search-demand data. Each one has a "last checked" date. | Claude, now |
| C. Our own synthesis | Mapping tables, evidence scoreboards, decision trees and original diagrams drawn from named sources. | Claude, now |
| D. Real first-hand use | The team buys products, photographs them, measures them and uses them. The byline names a real person. | The user (needs purchases) |
| E. Real expert review | A licensed podiatrist reviews the pages, with name and license shown. | The user (needs budget) |
| F. Reader data | Anonymous tool counts, for example "which foot area readers pick most", published later as statistics. | Later (needs Cloudflare KV) |

## 3. Built: two tool pages, live 2026-12-12

| Page | Tool | Canonical query (US) | SERP |
|---|---|---|---|
| /foot-pain-diagram/ | Clickable top and sole views of the foot, with 13 areas, a symptom filter, causes with clues, a "try first" step and red flags. Links to our guides. | foot pain diagram, 22,200, SD 23 | Weak: DA 4 to 31 clinic posts, HSS at #4 |
| /foot-type/ | 4-question test (toe line, wet footprint, arch flexibility, width) that builds a personal result | foot type, 9,900, SD 14 | Weak: DA 9 to 15 clinic pages at #2 and #5 |

**How the tool system works**
- The tools are reusable. An article sets `"centerpiece": "<name>"` and `"tools": {...}`. The code is in `site_build/tools.py`.
- Type `datatable` (2026-12-15) shows our own compiled dataset: filter chips and stop chips, sortable columns, a Label source link and an Amazon search link per row, a CSV download, and a "last checked" plus cite line. The Figure 1 chart for a data page comes from scratchpad bar_chart.py (colors #00866A / #D2691E, checked with the dataviz validator).
- Body text can use `{{link:slug|anchor}}` markers. A marker becomes a link once its target is live, and stays plain text before that.
- So a hub page can point to scheduled guides, and its links switch on by themselves.

## 4. Coverage map: one non-commodity asset per cluster

| Cluster | Asset (type) | Demand / role | Status |
|---|---|---|---|
| Foot pain areas (all pain clusters) | Foot pain diagram (A + C) | 22,200 + ~10k long tail | LIVE |
| Arch / foot type | Foot type test (A) | 9,900 + long tail | LIVE |
| Foot soaks | Soak calculator inside `epsom-salt-foot-soak` (A): water volume → salt amount, with each maker's label directions | "how much epsom salt for foot soak" 3,600, SD 11 | Done 2026-12-13 (tool type `soakcalc`, Dr Teal's label ratio, 1/2 cup per gallon); goes live with the page Dec 26 |
| Heel creams | Urea cream label dataset (B): urea %, other actives, size, price per ounce, "last checked" date, each value taken from the maker's label | Supports best-cracked-heel-creams-with-urea and urea-cream-20-vs-40 | Parked 2026-12-15: every urea query is SD 25-50 with Amazon, Target and Walmart in the top 5, so no gem to carry it. Revisit as a section inside best-cracked-heel-creams-with-urea. |
| Massagers | Maker-manual warnings dataset (B): what each manual says about diabetes, pregnancy, pacemakers, session minutes and heat. Plus a "can I use a foot massager?" safety checker (A). | Safety plus money page; "foot massager for diabetics" 390 | Parked 2026-12-15: the safety queries have almost no demand ("foot massager side effects" 10). Better as a data section inside foot-massager-for-neuropathy (scheduled Jan 3). |
| Skin conditions | OTC athlete's foot label dataset (B): 7 DailyMed labels, course per area, prevention claim, age line, CSV download | "athlete's foot treatment over the counter" 14,800, SD 14 | LIVE 2026-12-15 (`datatable`) |
| Corns, calluses, warts | OTC plantar wart remover label dataset (B): 7 DailyMed labels + 2 freeze-kit leaflets, how often, limit, plantar on label, stop chips | "over the counter plantar wart treatment" 14,800, SD 19 | LIVE 2026-12-15 (`datatable`) |
| Insoles | Insole finder quiz (A): arch, condition, shoe type → insole type → catalog picks. Insole spec sheet from maker pages (B), which also fixes the unverified products.json specs. | Conversion tool for best-orthotic-insoles-for-flat-feet (low search volume, high money value) | Planned |
| Callus tools | Callus tool chooser (A): skin thickness, area and health flags → file vs electric vs urea, with a STOP for diabetes or neuropathy | Supports best-electric-callus-removers | Planned |
| Plantar fasciitis | Printable stretch-plan generator (A) plus an evidence scoreboard from systematic reviews (C) | Supports a strong live cluster | Planned |
| Whole site | Search-demand study, "What Americans search about their feet, month by month" (B, our Ubersuggest data). Example: cracked heels peak in winter, sweaty feet in summer. | Link magnet for digital PR and AI citations | Planned |
| Safety | Recall list for foot spas, massagers and callus removers (B, from CPSC and FDA) | Unique, trust-building | Planned |
| Outer bridge (user's call) | Shoe size converter (A). Examples: "shoe size chart 41 in us" 14,800, SD 13; "shoe size chart chinese to us" 5,400, SD 10. | Big volume, but outside the core; bridge via insole sizing | 7 size pages scheduled Jan 21 to Feb 3, 2027; the user can still drop them |

## 5. Rule for every new page from now on

Each new page must carry at least one of these:
1. an interactive element
2. a table or dataset we compiled, with sources and a "last checked" date
3. an original diagram drawn from our own data, never stock art
4. real first-hand material, only if it truly happened

Also:
- Info pages that are already scheduled stay as they are. Upgrade them over time by embedding the tool for their cluster: the pain map on pain pages, the quiz on arch pages.
- Write plainly how each asset was built: "built by the team from …". Never imply testing.

## 6. Decisions for the user

- **D: real product use.** Buy 3 to 5 core products (an electric callus remover, a urea 40% cream, two insoles) and photograph real use. Then the "best" pages can carry authentic first-hand sections.
- **E: podiatrist review.** A paid review of the top 10 pages by a licensed DPM, with name and license shown.
- **Shoe and sock sizes.** Seven fit pages are scheduled (Jan 21 to Feb 3, 2027). They are an outer bridge. The user can still drop any of them before its date.

## 7. The 60 tool pages, January 6 to February 4, 2027

Built on 2026-12-31 and 2027-01-01. The list with keywords, volume, SD, tool and date is in TOPICAL_MAP.md section 4d and `content/graphics/plan-60.json`. Two pages a day at irregular times. Next free day: February 5, 2027.

How a new tool page is made:

1. Write `content/articles/<slug>.json` with `centerpiece` and `tools`. Tool types and every field: `site_build/TOOLKIT.md`. Writing rules: `content/graphics/BUILDER_BRIEF.md`.
2. Anatomy maps: `labeled_map.py <slug> --write` draws the labeled picture from the same points as the tap map.
3. Check: `render.py --check <slug>`, `validate_batch.py <slug>` and, for checkers, `checker_sim.py <slug>`. The simulation plays every answer set and finds mild results beside a red flag.
4. Have a second reader compare every number with its source. In this batch that step found errors on almost every page that the writer had missed.
5. `schedule_batch.py <slug>` adds it to the manifest without rendering it.

Rules learned in this batch:

- A checker with a red-flag question needs an answer to every question before it shows a result.
- Warning chips come before the questions. A red stop hides mild results.
- Pages on clots, diabetes, nerves, fractures, gout and children show our tools in the sidebar, not products (`rail_default: tools`).
- Size tables: cover the exact inch value, or a lookup can jump one size.

To redo by date:

- Every January: the Medicare Part B deductible on `diabetic-shoes-medicare`.
- Once a year: maker size charts (socks, compression, shoes, ski boots) and DailyMed labels (nail creams, foot powders, diabetic creams).
