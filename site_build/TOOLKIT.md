# Interactive tools: field reference

An article sets `"centerpiece": "<name>"` and `"tools": {"<name>": {"type": "...", ...}}`. The renderer draws the tool
right after the answer box. Pages supply data only. Nobody writes JavaScript for a page.

- Renderer: `site_build/toolkit.py` (types below), `site_build/tools.py` (datatable, quiz, painmap, soakcalc).
- Behaviour: `assets/bf-tools.js`. Styles: the "generic tools" block in `assets/bf.css`.
- Check a page without publishing it: `python -I site_build/render.py --check <slug>`. It validates every field and runs `calc` tests in node.
- Look at a page without publishing it: `python -I site_build/render.py --preview <dir> <slug>`.

Text fields called `html`, `lead` and `note` take simple HTML (`<p>`, `<ul>`, `<li>`, `<strong>`) and `{{link:slug|anchor}}` markers.
Fields called `label`, `title`, `heading` and `q` are plain text.

## Fields every type shares

| Field | Meaning |
|---|---|
| `heading`, `lead` | Required. The lead is 1 or 2 sentences: what to enter and what comes back. |
| `made_from` | Finishes the line "Built by the Beauty Feet Now team from ...". Name the real sources. |
| `note` | Extra HTML under the tool, for example limits of the tool. |
| `stops` | `[{"id", "label", "title"?, "html", "level"?}]`. Health flags the reader can tap. `level`: `stop` (default, red) or `caution`. A stop without a `label` shows only when an answer with `"stop": "<id>"` triggers it. |
| | Not for `datatable`: there a warning is a filter chip with `"stop": "<p>...</p>"`. `--check` refuses `stops` on a datatable. |
| `stops_label` | Text above the flags. |

Levels for results and bands: `ok`, `caution`, `stop`.

## checker: questions to a result

```json
{"type": "checker", "heading": "...", "lead": "...", "top": 2, "min": 3,
 "questions": [
   {"id": "color", "q": "Which color is closest?", "help": "<optional>", "options": [
     {"id": "yellow", "label": "Yellow", "swatch": "#E3C766", "points": {"fungus": 2, "stain": 1}},
     {"id": "stripe", "label": "New dark stripe", "points": {"bruise": 1}, "stop": "melanoma"}]},
   {"id": "signs", "q": "What else do you see?", "multi": true, "options": []}],
 "results": [{"id": "fungus", "title": "Fungal nail", "html": "<p>...</p>", "level": "caution"}],
 "stops": [{"id": "melanoma", "title": "Show a new dark stripe to a doctor", "html": "<p>...</p>"}]}
```

- `points` add up per result. `top` = how many results show (1 to 3). `min` = answers needed before a result shows.
- Every result must be reachable. Points are our own matching weights: say so in `note`, and never call the output a diagnosis or a probability.
- When a published rule exists (for example the Ottawa ankle rules), make the options follow the rule exactly and name it.
- Test at least 3 realistic cases by adding the points by hand before you finish.

## calc: number calculator

```json
{"type": "calc", "heading": "...", "lead": "...",
 "inputs": [
   {"key": "len", "label": "Foot length", "default": 25, "min": 10, "max": 35, "units": [{"label": "cm", "factor": 1}, {"label": "in", "factor": 2.54}]},
   {"key": "act", "label": "Use", "kind": "select", "default": "walk", "options": [{"id": "walk", "label": "Walking", "v": 1}]}],
 "formulas": {"inside": "len + 1.2", "months": "Math.ceil(inside / act)"},
 "outputs": [{"key": "inside", "label": "Inside shoe length", "unit": "cm", "decimals": 1, "main": true}],
 "bands": [{"on": "months", "rows": [{"max": 6, "title": "...", "html": "<p>...</p>"}, {"title": "...", "html": "<p>...</p>", "level": "caution"}]}],
 "when": [{"if": "len > 30", "html": "<p>...</p>", "level": "caution"}],
 "tests": [{"in": {"len": 25, "act": "walk"}, "out": {"inside": 26.2}}],
 "examples": {"caption": "Worked examples", "cols": ["Foot", "Shoe"], "rows": [["25 cm", "26.2 cm"]]},
 "method": "foot length plus 1.2 cm (Source name)."}
```

- Input keys are lower-case letters, digits and `_`. Formulas run in order and may use input keys, earlier formula names, `Math.min max round floor ceil pow sqrt abs log exp` and operators (`? :` works).
- A band row without `max` is the last, open-ended one. `to` on an output draws a range ("204 to 224 lb"). `format: "hm"` shows minutes as hours and minutes.
- `tests` are required: 3 or more, worked out by hand from the source, not by running the formula.

## sizer: size matcher with the full chart under it

Mode `lookup` (one known value to the whole row) or `ranges` (several measurements to the row that fits all).

```json
{"type": "sizer", "mode": "lookup", "heading": "...", "lead": "...",
 "groups": [{"id": "w", "label": "Women"}, {"id": "m", "label": "Men"}], "group_label": "Who is it for?",
 "columns": [
   {"key": "eu", "label": "EU", "input": "select"},
   {"key": "us", "label": "US", "input": "select", "main": true},
   {"key": "cm", "label": "Foot length", "unit": "cm", "input": "number", "alt": {"unit": "in", "factor": 2.54}, "step": 0.1}],
 "rows": [{"group": "w", "cells": {"eu": 38, "us": 7.5, "cm": 24.1}, "note": "optional"}],
 "start": {"col": "cm", "value": 24}, "round": "up",
 "between": "...", "outside": "Outside this chart. ..."}
```

- A cell is a number, a text, or `{"v", "min", "max", "t"}` (`t` = what the table shows). Mode `ranges` needs `min` and `max` cells in every number column, and a `default` on each number input.
- `round`: `up` picks the next size up, `nearest` the closest row.
- Groups split the table (men / women, or one brand per group). Values come from the chart you opened, never worked out from memory.

## planner: start date to dated phases

```json
{"type": "planner", "heading": "...", "lead": "...", "date_label": "Date of the injury",
 "variant_label": "How bad is it?",
 "variants": [{"id": "g1", "label": "Mild (grade 1)", "html": "<p>optional intro</p>", "phases": [
   {"from": 0, "to": 3, "title": "Rest and ice", "html": "<p>...</p>"},
   {"from": 14, "to": 28, "title": "Back to walking", "html": "<p>...</p>"},
   {"from": 42, "title": "Check-up", "html": "<p>...</p>"}]}]}
```

- `from` and `to` are day numbers from the start date (week 6 = 42), in order, from a named source. `span` replaces the automatic "Weeks 2 to 4" text.
- Shows "Today is day N", real dates and a calendar download. Say that these are typical ranges and the reader's own clinician's dates win.

## hotmap: clickable drawing

```json
{"type": "hotmap", "heading": "...", "lead": "...", "quiz": true,
 "views": [{"view": "top"}, {"view": "sole", "caption": "optional"}],
 "chips_label": "Highlight", "chips": [{"tag": "burn", "label": "Burning"}],
 "points": [{"id": "ball", "view": "sole", "x": 120, "y": 130, "rx": 50, "ry": 20, "rot": -8, "label": "Ball of the foot", "html": "<p>...</p>", "tags": ["burn"]}]}
```

- `view`: `top`, `sole` (240 x 445), `inner`, `outer` (420 x 275), `bones` (240 x 445), `nail` (300 x 300), `nail-side` (420 x 230).
- Points are ellipses (`r`, or `rx` and `ry`, optional `rot`). On `bones`, use `"bones": ["cuboid"]` instead of x and y; the whole bone lights up.
- Landmarks for placing points:
  - `top` (right foot from above, big toe on the left): toes at (78,70) (113,74) (136,86) (157,102) (175,122); ball about y 150; midfoot y 210 to 290; ankle y 340 to 400. Inner edge x about 60, outer edge x about 175.
  - `sole` is the mirror image: big toe on the right at (162,70), toes 2 to 5 at (127,74) (104,86) (83,102) (65,122). Heel center (125,385). Inner arch x about 165, outer edge x about 70.
  - `inner` and `outer` (toes point right): ankle bone at (150,128) inner and (146,138) outer, heel (75,225), arch (215,205), big toe nail (365,230), top of the foot (255,165), Achilles (100,120).
  - `nail`: plate center (150,120), moon (150,192), free edge (150,58), side folds (92,130) and (208,130), cuticle (150,208). `nail-side`: root (98,110), plate (250,94), nail bed (250,122), bone (160,160), tip (396,120).
- Bone ids: `metatarsal-1` to `-5`, `proximal-phalanx-1` to `-5`, `middle-phalanx-2` to `-5`, `distal-phalanx-1` to `-5`, `medial-cuneiform`, `intermediate-cuneiform`, `lateral-cuneiform`, `cuboid`, `navicular`, `talus`, `calcaneus`.
- `quiz: true` adds a "Quiz me" button (needs 4 or more points). Good for anatomy pages.
- Keep points at least about 20 units apart so a thumb can hit them. 6 to 20 points.

## builder: choices to a plan with a tick list

```json
{"type": "builder", "heading": "...", "lead": "...",
 "groups": [{"id": "goal", "label": "Your goal", "options": [{"id": "arch", "label": "Stronger arch"}]},
            {"id": "gear", "label": "What you have", "multi": true, "options": []}],
 "items": [{"id": "short-foot", "title": "Short foot", "dose": "3 sets of 10", "minutes": 3, "tags": ["goal:arch", "gear:*"], "html": "<p>...</p>"}]}
```

- Every item needs a tag for every group (`"gear:*"` = any). Doses come from a named source.

## datatable: our own compiled dataset

```json
{"type": "datatable", "heading": "...", "lead": "...", "checked": "2027-01-01",
 "compiled_from": "the Drug Facts labels on DailyMed (US National Library of Medicine)",
 "search": "Search foods", "source_head": "Source", "row_note": "Each row links to the page we read.",
 "columns": [{"key": "food", "label": "Food", "sort": "text"}, {"key": "mg", "label": "Purines (mg per 100 g)", "sort": "num"}],
 "rows": [{"id": "lentils", "cells": {"food": "Lentils", "mg": {"v": 75, "t": "75"}}, "tags": ["moderate"],
           "source": {"label": "Study name", "url": "https://..."}, "amazon": "optional search phrase"}],
 "filters": {"label": "Show me", "mode": "all", "chips": [{"tag": "moderate", "label": "Moderate"}, {"tag": "dm", "label": "I have diabetes", "stop": "<p>...</p>"}]},
 "sort": "mg", "note": "<p>...</p>"}
```

- Every cell comes from the page the row links to. Write "Not stated" when the source is silent.
- `sort: "num"` columns use `{"v", "t"}` in every row. `search` adds a search box (use it from about 15 rows).
- `amazon` adds an Amazon search link for the product type. No brand claims, no prices.

## {{shop}}: product types with an Amazon search link

For product types the catalog (`content/products.json`) lacks. Put `{{shop}}` in `body` and add:

```json
"shop": {"heading": "What to look for on Amazon", "items": [
  {"name": "15 to 20 mmHg knee-high socks", "why": "One plain sentence: what it is for, from the guidance in the article.", "q": "compression socks 15-20 mmhg"}]}
```

2 to 4 items. No brand claims, no prices, no "best".

## Bar chart for Figure 1

`python -I site_build/bar_chart.py <spec.json> <out.webp>` draws a 1600 x 900 chart. The spec format is at the top of the script.
Use `#00866A` for one series, plus `#D2691E` for a second. Save the spec in `content/graphics/<slug>-diagram.json`.

## Two article fields outside the tool

- `"rail_default": "tools"`: the sidebar lists our other live tools in place of the default top-rated products. Use it on every medical topic where a default product would be wrong (clots, diabetes, infection, fractures).
- `"labeled"`: options for `site_build/labeled_map.py`, which draws a labeled picture from a hotmap's own data: `title`, `subtitle`, `caption`, `skip` (view names to leave out), `wide` (one view per row), `color_by` (chip tags that color the areas).

## Red flags in a checker

Warning chips (`stops` with a `label`) are drawn before the first question. While a red stop is on, results of level `ok` are hidden and the others fade, except level `stop`. Give a result that must stay readable beside a warning the level `caution` or `stop`. Run `python -I -X utf8 site_build/checker_sim.py <slug>` after every change of points.
