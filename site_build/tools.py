# -*- coding: utf-8 -*-
"""Interactive tools drawn inside article pages (the "centerpiece" field).

An article sets  "centerpiece": "<name>"  and  "tools": {"<name>": {"type": ...}}.
Types:
  painmap  clickable top and sole views of a right foot, 13 fixed zones, symptom filter
  quiz     multiple-choice questions; each answer shows a pre-written result block
  soakcalc water amount -> salt amount from a sourced per-gallon ratio, plus goal (soak time)
           and health checks that turn into stop or caution notes
  datatable our own compiled dataset (one row per product or ingredient, each with its source),
           with filter chips (or stop chips), sortable columns, Amazon search links, CSV download
           and a "last checked" + cite line

  sizer, calc, checker, planner, hotmap, builder: see toolkit.py and TOOLKIT.md

All result text is rendered into the HTML (crawlable, works without JS); the script only
shows and hides it. Text may hold {{link:slug|anchor}} markers, which render.py resolves.
"""
import datetime
import html as html_lib
import os
import sys
from urllib.parse import quote_plus

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import toolkit  # noqa: E402

try:
    from common import AMAZON_TAG
except ImportError:  # tools.py loaded outside site_build
    AMAZON_TAG = 'beautyfeetnow-20'
REL = 'nofollow sponsored noopener'
SITE = 'https://beautyfeetnow.com'

esc = lambda s: html_lib.escape(str(s), quote=True)

# ---------------------------------------------------------------------------
# Foot drawing (right foot, top view; the sole view is its mirror image)
# ---------------------------------------------------------------------------
FOOT_BODY = ('M110 428 C74 420 66 395 68 370 C70 340 66 300 63 260 C60 220 52 180 52 150 '
             'C52 128 56 112 62 104 C90 96 140 106 180 140 C186 150 186 190 182 230 '
             'C180 250 184 262 178 280 C172 320 160 360 158 390 C156 418 136 430 110 428 Z')
TOES = [(78, 70, 20, 32, -6), (113, 74, 12, 21, 4), (136, 86, 11, 19, 10),
        (157, 102, 10, 17, 18), (175, 122, 9, 14, 28)]

# zone id -> (view, svg shape)
ZONES = {
    'top-toes':          ('top', '<ellipse cx="133" cy="98" rx="27" ry="12" transform="rotate(32 133 98)"/>'),
    'top-big-toe-joint': ('top', '<circle cx="58" cy="150" r="16"/>'),
    'pinky-toe':         ('top', '<circle cx="180" cy="138" r="14"/>'),
    'top-midfoot':       ('top', '<ellipse cx="118" cy="228" rx="34" ry="42"/>'),
    'outer-midfoot':     ('top', '<ellipse cx="177" cy="272" rx="11" ry="30"/>'),
    'inner-ankle':       ('top', '<circle cx="72" cy="352" r="15"/>'),
    'outer-ankle':       ('top', '<circle cx="154" cy="364" r="15"/>'),
    'back-heel':         ('top', '<ellipse cx="110" cy="421" rx="26" ry="10"/>'),
    'big-toe':           ('sole', '<ellipse cx="162" cy="72" rx="18" ry="28" transform="rotate(6 162 72)"/>'),
    'toes':              ('sole', '<ellipse cx="97" cy="96" rx="42" ry="13" transform="rotate(-38 97 96)"/>'),
    'ball':              ('sole', '<ellipse cx="122" cy="154" rx="56" ry="19" transform="rotate(-14 122 154)"/>'),
    'arch':              ('sole', '<ellipse cx="160" cy="256" rx="19" ry="46" transform="rotate(-4 160 256)"/>'),
    'heel-bottom':       ('sole', '<ellipse cx="128" cy="390" rx="32" ry="27"/>'),
}
ZONE_ORDER = ['top-toes', 'top-big-toe-joint', 'pinky-toe', 'top-midfoot', 'outer-midfoot', 'inner-ankle',
              'outer-ankle', 'back-heel', 'big-toe', 'toes', 'ball', 'arch', 'heel-bottom']
TAGS = [('morning', 'Worst with first steps'), ('activity', 'During or after activity'),
        ('rest-night', 'At rest or at night'), ('nerve', 'Burning, tingling or numb'),
        ('injury', 'Started with an injury'), ('bump', 'Swelling, redness or a bump'),
        ('skin', 'Hard skin, corn or wart')]


def _zone_center(shape):
    import re
    m = re.search(r'cx="([\d.]+)" cy="([\d.]+)"', shape)
    return float(m.group(1)), float(m.group(2))


def foot_svg(view, numbers, interactive=True, labels=True):
    """One view as an inline SVG. numbers: zone id -> marker number."""
    toes = ''.join(f'<ellipse cx="{x}" cy="{y}" rx="{rx}" ry="{ry}" transform="rotate({r} {x} {y})"/>'
                   for x, y, rx, ry, r in TOES)
    outline = f'<g class="bf-pm-skin">{toes}<path d="{FOOT_BODY}"/></g>'
    if view == 'sole':
        outline = f'<g transform="translate(240 0) scale(-1 1)">{outline}</g>'
        extra = ''
        inner_x, outer_x = 214, 26
    else:
        extra = ''
        outline += '<ellipse class="bf-pm-leg" cx="112" cy="362" rx="34" ry="22"/>'
        inner_x, outer_x = 26, 214
    zones = []
    for zid in ZONE_ORDER:
        v, shape = ZONES[zid]
        if v != view:
            continue
        n = numbers.get(zid, '')
        cx, cy = _zone_center(shape)
        attrs = (f' tabindex="0" role="button" aria-label="{esc(n)}. {esc(LABELS.get(zid, zid))}"'
                 if interactive else '')
        zones.append(f'<g class="bf-pm-z" data-zone="{zid}"{attrs}>{shape}'
                     f'<circle class="bf-pm-n" cx="{cx}" cy="{cy}" r="9"/>'
                     f'<text x="{cx}" y="{cy + 3.6}">{n}</text></g>')
    side = ''
    if labels:
        side = (f'<text class="bf-pm-side" x="{inner_x}" y="250" transform="rotate(-90 {inner_x} 250)">inner side</text>'
                f'<text class="bf-pm-side" x="{outer_x}" y="250" transform="rotate(90 {outer_x} 250)">outer side</text>')
    title = 'Top of the right foot' if view == 'top' else 'Sole of the right foot, seen from below'
    return (f'<svg class="bf-pm-svg" viewBox="0 0 240 445" role="group" aria-label="{title}" '
            f'xmlns="http://www.w3.org/2000/svg">{extra}{outline}{side}{"".join(zones)}</svg>')


LABELS = {
    'top-toes': 'Tops of the smaller toes', 'top-big-toe-joint': 'Big toe joint (inner edge)',
    'pinky-toe': 'Little toe and outer forefoot', 'top-midfoot': 'Top of the foot',
    'outer-midfoot': 'Outer edge of the foot', 'inner-ankle': 'Inner ankle and inner edge',
    'outer-ankle': 'Outer ankle', 'back-heel': 'Back of the heel', 'big-toe': 'Under the big toe',
    'toes': 'Under the smaller toes', 'ball': 'Ball of the foot', 'arch': 'Arch',
    'heel-bottom': 'Bottom of the heel',
}


def painmap(t, slug):
    zones = t['zones']
    missing = [z for z in ZONE_ORDER if z not in zones]
    if missing:
        raise KeyError(f'{slug}: painmap zones missing {missing}')
    nums = {z: i for i, z in enumerate(ZONE_ORDER, 1)}
    for z in ZONE_ORDER:
        LABELS[z] = zones[z].get('label') or LABELS[z]
    btn = lambda z: (f'<button type="button" class="bf-pm-b" data-zone="{z}" aria-pressed="false">'
                     f'<span>{nums[z]}</span>{esc(zones[z]["label"])}</button>')
    top_btns = ''.join(btn(z) for z in ZONE_ORDER if ZONES[z][0] == 'top')
    sole_btns = ''.join(btn(z) for z in ZONE_ORDER if ZONES[z][0] == 'sole')
    chips = ''.join(f'<button type="button" class="bf-pm-chip" data-tag="{k}" aria-pressed="false">{esc(v)}</button>'
                    for k, v in TAGS)
    panels = []
    valid = {k for k, _ in TAGS}
    for z in ZONE_ORDER:
        d = zones[z]
        items = []
        for i, c in enumerate(d['causes']):
            bad = [x for x in c.get('tags', []) if x not in valid]
            if bad:
                raise KeyError(f'{slug}: painmap {z} unknown tags {bad}')
            name = f'{{{{link:{c["slug"]}|{c["name"]}}}}}' if c.get('slug') else esc(c['name'])
            items.append(f'<li class="bf-pm-cause" data-i="{i}" data-tags="{" ".join(c.get("tags", []))}">'
                         f'<p class="bf-pm-cn"><strong>{name}</strong><span class="bf-pm-m">Matches your answers</span></p>'
                         f'<p>{c["clue"]}</p></li>')
        panels.append(f'<div class="bf-pm-panel" data-zone="{z}">'
                      f'<p class="bf-pm-ph"><span>{nums[z]}</span>{esc(d["label"])}</p>'
                      f'<p class="bf-pm-sub">Common causes, most likely first</p>'
                      f'<ul class="bf-pm-causes">{"".join(items)}</ul>'
                      f'<p class="bf-pm-try"><strong>Try first:</strong> {d["try"]}</p>'
                      f'<p class="bf-pm-doc"><strong>See a doctor if:</strong> {d["doctor"]}</p></div>')
    return f"""<section class="bf-tool bf-pm" aria-label="Interactive foot pain diagram">
<p class="bf-tool-h">Where does your foot hurt?</p>
<p class="bf-tool-lead">Tap the area on the foot, or pick it from the list. Then tick what the pain is like to move the best matches to the top.</p>
<div class="bf-pm-views">
<figure><figcaption>Top and sides</figcaption>{foot_svg('top', nums)}</figure>
<figure><figcaption>Sole (bottom)</figcaption>{foot_svg('sole', nums)}</figure>
</div>
<div class="bf-pm-list"><p class="bf-pm-lh">Top and sides</p>{top_btns}<p class="bf-pm-lh">Sole</p>{sole_btns}</div>
<div class="bf-pm-chips" role="group" aria-label="What is the pain like?"><p class="bf-pm-lh">What is the pain like? (optional)</p>{chips}</div>
<div class="bf-pm-out" aria-live="polite">
<p class="bf-pm-empty">Pick an area to see its common causes, what to try first and the warning signs.</p>
{''.join(panels)}
</div>
<p class="bf-tool-note">Built by the Beauty Feet Now team from the published guidance listed under Sources. It points you to likely causes; it cannot diagnose you.</p>
</section>"""


# ---------------------------------------------------------------------------
# Quiz
# ---------------------------------------------------------------------------
def _toes_icon(tops):
    xs = [(20, 11, 15), (41, 8.5, 12), (58, 8, 11), (73, 7.5, 10), (86, 6.5, 9)]
    toes = ''.join(f'<ellipse cx="{x}" cy="{t + ry}" rx="{rx}" ry="{ry}"/>' for (x, rx, ry), t in zip(xs, tops))
    return (f'<svg class="bf-qz-ic" viewBox="0 0 100 92" aria-hidden="true">{toes}'
            f'<path d="M8 40 C10 32 92 36 94 50 L92 92 L10 92 Z"/></svg>')


def _print_icon(cx):
    """Wet footprint of a right foot; cx sets how far the inner arch edge curves in (flat 12, high 50)."""
    d = (f'M32 17 C46 17 54 28 53 40 C52 52 47 60 47 72 C47 84 48 92 45 102 C42 112 26 114 21 104 '
         f'C17 96 19 86 21 80 C{cx} 70 {cx} 58 13 48 C10 36 15 18 32 17 Z')
    return (f'<svg class="bf-qz-ic" viewBox="0 0 60 116" aria-hidden="true">'
            f'<circle cx="17" cy="8" r="5"/><circle cx="28" cy="5.5" r="3.6"/><circle cx="37" cy="7.5" r="3.3"/>'
            f'<circle cx="45" cy="11.5" r="3"/><circle cx="51" cy="17.5" r="2.7"/><path d="{d}"/></svg>')


ICONS = {
    'toes-egyptian': lambda: _toes_icon([6, 14, 21, 28, 35]),
    'toes-greek': lambda: _toes_icon([10, 3, 14, 23, 32]),
    'toes-roman': lambda: _toes_icon([7, 7, 9, 22, 31]),
    'print-flat': lambda: _print_icon(12),
    'print-normal': lambda: _print_icon(34),
    'print-high': lambda: _print_icon(50),
}


def quiz(t, slug):
    qs, res = [], []
    n = len(t['questions'])
    for qi, q in enumerate(t['questions'], 1):
        opts = []
        for o in q['options']:
            icon = o.get('icon')
            if icon and icon not in ICONS:
                raise KeyError(f'{slug}: quiz unknown icon {icon}')
            ic = ICONS[icon]() if icon else ''
            opts.append(f'<button type="button" class="bf-qz-opt" data-q="{q["id"]}" data-o="{o["id"]}" '
                        f'data-t="{esc(o["title"])}" aria-pressed="false">{ic}<span>{esc(o["label"])}</span></button>')
            res.append(f'<div class="bf-qz-res" data-q="{q["id"]}" data-o="{o["id"]}">'
                       f'<p class="bf-qz-rh">{esc(o["title"])}</p>{o["result"]}</div>')
        help_ = f'<p class="bf-qz-help">{q["help"]}</p>' if q.get('help') else ''
        qs.append(f'<fieldset class="bf-qz-q" data-q="{q["id"]}"><legend><span>{qi}/{n}</span>{esc(q["q"])}</legend>'
                  f'{help_}<div class="bf-qz-opts">{"".join(opts)}</div></fieldset>')
    return f"""<section class="bf-tool bf-qz" aria-label="Foot type test">
<p class="bf-tool-h">Find your foot type</p>
<p class="bf-tool-lead">{t.get('intro', '')}</p>
{''.join(qs)}
<div class="bf-qz-out" aria-live="polite">
<p class="bf-qz-sum"><strong>Your foot type so far:</strong> <span class="bf-qz-sumt">answer a question above</span></p>
{''.join(res)}
<button type="button" class="bf-qz-reset">Start again</button>
</div>
{t.get('note', '')}
<p class="bf-tool-note">Built by the Beauty Feet Now team from the published guidance listed under Sources. A home test is a rough guide, not a diagnosis.</p>
</section>"""

# ---------------------------------------------------------------------------
# Soak calculator
# ---------------------------------------------------------------------------
UNITS = [('cup', 'cups', 1 / 16), ('qt', 'quarts', 1 / 4), ('gal', 'gallons', 1.0), ('l', 'liters', 0.264172)]
FRAC = {0: '', 1: '1/8', 2: '1/4', 3: '3/8', 4: '1/2', 5: '5/8', 6: '3/4', 7: '7/8'}


def fmt_cups(c):
    """Cups as a kitchen amount: tablespoons below 1/4 cup, else eighths of a cup."""
    tbsp = c * 16
    if c < 0.25:
        t = round(tbsp * 2) / 2
        t = int(t) if t == int(t) else t
        return f'{t} tablespoon' + ('' if t == 1 else 's')
    e = round(c * 8)
    whole, rem = divmod(e, 8)
    amount = (f'{whole} {FRAC[rem]}' if whole and rem else (str(whole) if whole else FRAC[rem]))
    return f'{amount} cup' + ('s' if c > 1 else '') + f' ({round(tbsp)} tbsp)'


def soakcalc(t, slug):
    r = t['ratio']
    per = float(r['cups_per_gallon'])
    units = ''.join(f'<option value="{k}"{" selected" if k == t.get("default_unit", "gal") else ""}>{n}</option>'
                    for k, n, _ in UNITS)
    goals = ''.join(f'<label class="bf-sc-goal"><input type="radio" name="bf-sc-goal-{slug}" value="{g["id"]}"'
                    f'{" checked" if i == 0 else ""}> {esc(g["label"])}</label>' for i, g in enumerate(t['goals']))
    goal_txt = ''.join(f'<p class="bf-sc-time" data-goal="{g["id"]}"><strong>{esc(g["label"])}:</strong> {g["time"]}</p>'
                       for g in t['goals'])
    checks = ''.join(f'<label class="bf-sc-chk"><input type="checkbox" value="{c["id"]}" data-level="{c["level"]}"> '
                     f'{esc(c["label"])}</label>' for c in t['checks'])
    notes = ''.join(f'<p class="bf-sc-note bf-sc-{c["level"]}" data-check="{c["id"]}">'
                    f'<strong>{"Ask first" if c["level"] == "stop" else "Check first"}:</strong> {c["text"]}</p>'
                    for c in t['checks'])
    rows = ''.join(f'<tr><td>{esc(lbl)}</td><td>{fmt_cups(gal * per)}</td></tr>' for lbl, gal in t['table'])
    return f"""<section class="bf-tool bf-sc" aria-label="{esc(t['heading'])}" data-per="{per}">
<p class="bf-tool-h">{esc(t['heading'])}</p>
<p class="bf-tool-lead">{t['lead']}</p>
<div class="bf-sc-grid">
<div class="bf-sc-in">
<p class="bf-pm-lh">1. How much warm water is in your basin?</p>
<div class="bf-sc-row"><input class="bf-sc-v" type="number" inputmode="decimal" min="0" step="0.25" value="{t.get('default_value', 1)}" aria-label="Amount of water">
<select class="bf-sc-u" aria-label="Unit">{units}</select></div>
<p class="bf-sc-help">{t['measure_tip']}</p>
<p class="bf-pm-lh">2. What is the soak for?</p>{goals}
<p class="bf-pm-lh">3. Tick anything that applies to you</p>{checks}
</div>
<div class="bf-sc-out" aria-live="polite">
<p class="bf-sc-lab">Epsom salt for your water</p>
<p class="bf-sc-amt">{fmt_cups(float(t.get('default_value', 1)) * dict((k, g) for k, _, g in UNITS)[t.get('default_unit', 'gal')] * per)}</p>
<p class="bf-sc-src">Based on {esc(r['label'])} ({esc(r['source'])}). If your package says something different, follow your package.</p>
{notes}
{goal_txt}
<p class="bf-sc-temp">{t['temp']}</p>
</div>
</div>
<div class="bf-table bf-sc-tbl"><table><thead><tr><th scope="col">Water in the basin</th><th scope="col">Epsom salt (at {esc(r['short'])})</th></tr></thead><tbody>{rows}</tbody></table></div>
<p class="bf-tool-note">Built by the Beauty Feet Now team from the label directions and guidance listed under Sources. It is a kitchen-measure guide, not medical advice.</p>
</section>"""


# ---------------------------------------------------------------------------
# Data table (compiled dataset)
# ---------------------------------------------------------------------------
def _cell(c):
    return (c.get('t', ''), c.get('v')) if isinstance(c, dict) else (c, None)


def _long_date(iso):
    d = datetime.date.fromisoformat(iso)
    return f'{d.strftime("%B")} {d.day}, {d.year}'


def datatable(t, slug):
    if t.get('stops'):
        raise KeyError(f'{slug}: a datatable takes its warnings as filter chips with "stop", not as "stops"')
    cols, rows = t['columns'], list(t['rows'])
    chips = (t.get('filters') or {}).get('chips', [])
    tags_ok = {c['tag'] for c in chips if not c.get('stop')}
    for r in rows:
        bad = set(r.get('tags', [])) - tags_ok
        if bad:
            raise KeyError(f'{slug}: row {r.get("id")} has tags without a chip: {sorted(bad)}')
        if not (r.get('source') or {}).get('url'):
            raise KeyError(f'{slug}: row {r.get("id")} has no source url')
    keys = [c['key'] for c in cols]
    sort_key = t.get('sort')
    if sort_key:
        col = cols[keys.index(sort_key)]
        num = col.get('sort') == 'num'

        def k(r):
            txt, v = _cell(r['cells'].get(sort_key, ''))
            return (v is None, v if num and v is not None else str(txt).lower())
        rows.sort(key=k)
    has_amz = any(r.get('amazon') for r in rows)

    ths = []
    for i, c in enumerate(cols):
        if c.get('sort'):
            aria = ' aria-sort="ascending"' if c['key'] == sort_key else ''
            ths.append(f'<th scope="col" data-sort="{c["sort"]}" data-col="{i}"{aria}><button type="button" '
                       f'class="bf-dt-sort">{esc(c["label"])}<span class="bf-dt-ar" aria-hidden="true"></span></button></th>')
        else:
            ths.append(f'<th scope="col">{esc(c["label"])}</th>')
    ths.append(f'<th scope="col">{esc(t.get("source_head", "Label"))}</th>')
    if has_amz:
        ths.append('<th scope="col" class="bf-dt-shop">Shop</th>')

    trs = []
    for n, r in enumerate(rows):
        tds = []
        for i, c in enumerate(cols):
            txt, v = _cell(r['cells'].get(c['key'], ''))
            dv = f' data-v="{v}"' if v is not None else ''
            tag = 'th scope="row"' if i == 0 else 'td'
            tds.append(f'<{tag}{dv}>{txt}</{tag.split()[0]}>')
        src = r['source']
        tds.append(f'<td class="bf-dt-src"><a href="{esc(src["url"])}" target="_blank" rel="noopener">'
                   f'{esc(src.get("label", "Label"))}</a></td>')
        if has_amz:
            q = r.get('amazon')
            link = (f'<a class="bf-dt-amz" href="{esc(f"https://www.amazon.com/s?k={quote_plus(q)}&tag={AMAZON_TAG}")}" '
                    f'target="_blank" rel="{REL}">See options</a>') if q else ''
            tds.append(f'<td class="bf-dt-shop">{link}</td>')
        trs.append(f'<tr data-i="{n}" data-tags="{esc(" ".join(r.get("tags", [])))}">{"".join(tds)}</tr>')

    chip_html = ''
    stop_html = ''
    if chips:
        flabel = esc((t.get('filters') or {}).get('label', 'Show me'))
        chip_html = (f'<div class="bf-pm-chips bf-dt-chips"><p class="bf-pm-lh">{flabel}</p>' + ''.join(
            f'<button type="button" class="bf-pm-chip bf-dt-chip" data-tag="{esc(c["tag"])}"'
            f'{" data-stop=" + chr(34) + "1" + chr(34) if c.get("stop") else ""} aria-pressed="false">{esc(c["label"])}</button>'
            for c in chips) + '</div>')
        stop_html = ''.join(f'<div class="bf-dt-stop" data-tag="{esc(c["tag"])}"><p class="bf-dt-stoph">'
                            f'<strong>{esc(c["label"])}:</strong></p>{c["stop"]}</div>' for c in chips if c.get('stop'))
    when = _long_date(t['checked'])
    heading = t['heading']
    each = t.get('row_note', 'Each row links to the label we read.')
    find = ''
    if t.get('search'):
        find = (f'<div class="bf-t-f"><label class="bf-pm-lh" for="bf-find-{esc(slug)}">{esc(t["search"])}</label>'
                f'<input id="bf-find-{esc(slug)}" class="bf-sc-v bf-dt-find" type="search" autocomplete="off"></div>')
    total = len(rows)
    return f"""<section class="bf-tool bf-dt" aria-label="{esc(heading)}" data-file="{esc(slug)}-data">
<p class="bf-tool-h">{esc(heading)}</p>
<p class="bf-tool-lead">{t['lead']}</p>
{chip_html}
{stop_html}
{find}<p class="bf-dt-count" aria-live="polite">Showing all {total} rows</p>
<p class="bf-dt-hint" hidden>Scroll the table sideways to see every column &rarr;</p>
<div class="bf-table bf-dt-wrap" tabindex="0" role="region" aria-label="{esc(heading)}, scrollable table"><table><thead><tr>{''.join(ths)}</tr></thead><tbody>{''.join(trs)}</tbody></table></div>
<p class="bf-dt-empty" hidden>No row has every chip you picked. Turn one chip off.</p>
<p class="bf-dt-meta"><strong>Last checked:</strong> {when}. Compiled by the Beauty Feet Now team from {esc(t['compiled_from'])}. {each} <button type="button" class="bf-dt-csv">Download CSV</button></p>
<p class="bf-dt-cite">Cite this table: Beauty Feet Now, "{esc(heading)}", last checked {when}, {SITE}/{esc(slug)}/</p>
{t.get('note', '')}
</section>"""


def render_tool(a):
    name = a.get('centerpiece')
    if not name:
        return ''
    t = (a.get('tools') or {}).get(name)
    if not t:
        raise KeyError(f'{a["slug"]}: centerpiece {name} has no tools entry')
    if t['type'] == 'painmap':
        return painmap(t, a['slug'])
    if t['type'] == 'quiz':
        return quiz(t, a['slug'])
    if t['type'] == 'soakcalc':
        return soakcalc(t, a['slug'])
    if t['type'] == 'datatable':
        return datatable(t, a['slug'])
    if t['type'] in toolkit.TYPES:
        return toolkit.TYPES[t['type']](t, a['slug'])
    raise KeyError(f'{a["slug"]}: unknown tool type {t["type"]}')


def shop_box(a):
    """{{shop}}: product types the page talks about, each with an Amazon search link (no brand, no price)."""
    s = a.get('shop') or {}
    if not s.get('items'):
        raise KeyError(f'{a["slug"]}: {{{{shop}}}} needs "shop": {{"heading": ..., "items": [{{name, why, q}}]}}')
    lis = ''.join(
        f'<li><div><strong>{esc(i["name"])}</strong><p>{i["why"]}</p></div>'
        f'<a class="bf-btn" href="{esc(f"https://www.amazon.com/s?k={quote_plus(i["q"])}&tag={AMAZON_TAG}")}" '
        f'target="_blank" rel="{REL}" aria-label="See {esc(i["name"])} on Amazon">See options</a></li>'
        for i in s['items'])
    return (f'<div class="bf-shop"><p class="bf-shop-h">{esc(s.get("heading", "What to look for on Amazon"))}</p><ul>{lis}</ul>'
            f'<p class="bf-shop-n">Links open an Amazon search for that type of product. We have not tested these products.</p></div>')


def scripts(a):
    """Script tags an article page needs for its tool."""
    t = (a.get('tools') or {}).get(a.get('centerpiece') or '')
    if not t:
        return ''
    if t['type'] in toolkit.TYPES:
        return toolkit.script_tag()
    return TOOL_JS + (toolkit.script_tag() if t.get('search') else '')


TOOL_JS = """<script>
(function(){
  document.querySelectorAll('.bf-pm').forEach(function(root){
    root.classList.add('js');
    var panels = root.querySelectorAll('.bf-pm-panel'), hits = root.querySelectorAll('[data-zone]:not(.bf-pm-panel)');
    var chips = root.querySelectorAll('.bf-pm-chip'), empty = root.querySelector('.bf-pm-empty'), out = root.querySelector('.bf-pm-out');
    panels.forEach(function(p){ p.hidden = true; });
    function apply(){
      var on = []; chips.forEach(function(c){ if (c.getAttribute('aria-pressed') === 'true') on.push(c.dataset.tag); });
      root.querySelectorAll('.bf-pm-causes').forEach(function(ul){
        var lis = Array.prototype.slice.call(ul.children);
        lis.forEach(function(li){ var t = li.dataset.tags.split(' '); li.classList.toggle('match', on.some(function(x){ return t.indexOf(x) > -1; })); });
        lis.sort(function(a, b){ return (b.classList.contains('match') - a.classList.contains('match')) || (a.dataset.i - b.dataset.i); });
        lis.forEach(function(li){ ul.appendChild(li); });
      });
    }
    function pick(z, scroll){
      panels.forEach(function(p){ p.hidden = p.dataset.zone !== z; });
      hits.forEach(function(h){ var s = h.dataset.zone === z; h.classList.toggle('on', s); if (h.tagName === 'BUTTON') h.setAttribute('aria-pressed', s); });
      if (empty) empty.hidden = true;
      apply();
      if (scroll) { var r = out.getBoundingClientRect(); if (r.top > window.innerHeight - 160 || r.top < 0) out.scrollIntoView({behavior: 'smooth', block: 'start'}); }
    }
    hits.forEach(function(h){
      h.addEventListener('click', function(){ pick(h.dataset.zone, true); });
      h.addEventListener('keydown', function(e){ if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); pick(h.dataset.zone, true); } });
    });
    chips.forEach(function(c){ c.addEventListener('click', function(){ c.setAttribute('aria-pressed', c.getAttribute('aria-pressed') === 'true' ? 'false' : 'true'); apply(); }); });
  });
  document.querySelectorAll('.bf-qz').forEach(function(root){
    root.classList.add('js');
    var res = root.querySelectorAll('.bf-qz-res'), opts = root.querySelectorAll('.bf-qz-opt');
    var sum = root.querySelector('.bf-qz-sumt'), out = root.querySelector('.bf-qz-out'), qs = root.querySelectorAll('.bf-qz-q');
    var picked = {};
    function draw(){
      res.forEach(function(r){ r.hidden = picked[r.dataset.q] !== r.dataset.o; });
      opts.forEach(function(o){ o.setAttribute('aria-pressed', picked[o.dataset.q] === o.dataset.o); });
      var parts = []; qs.forEach(function(q){ var id = q.dataset.q; if (picked[id]) { var b = root.querySelector('.bf-qz-opt[data-q="' + id + '"][data-o="' + picked[id] + '"]'); parts.push(b.dataset.t); } });
      sum.textContent = parts.length ? parts.join(' \\u00b7 ') : 'answer a question above';
      out.classList.toggle('has', parts.length > 0);
    }
    opts.forEach(function(o){ o.addEventListener('click', function(){ picked[o.dataset.q] = o.dataset.o; draw(); }); });
    root.querySelector('.bf-qz-reset').addEventListener('click', function(){ picked = {}; draw(); root.scrollIntoView({behavior: 'smooth'}); });
    draw();
  });
  document.querySelectorAll('.bf-sc').forEach(function(root){
    root.classList.add('js');
    var per = parseFloat(root.dataset.per), toGal = {cup: 1 / 16, qt: 0.25, gal: 1, l: 0.264172};
    var v = root.querySelector('.bf-sc-v'), u = root.querySelector('.bf-sc-u'), amt = root.querySelector('.bf-sc-amt');
    var fr = ['', '1/8', '1/4', '3/8', '1/2', '5/8', '3/4', '7/8'];
    function fmt(c){
      var tb = c * 16;
      if (!(c > 0)) return 'Enter the amount of water';
      if (c < 0.25) { var t = Math.round(tb * 2) / 2; return t + ' tablespoon' + (t === 1 ? '' : 's'); }
      var e = Math.round(c * 8), w = Math.floor(e / 8), r = e % 8;
      var a = w && r ? w + ' ' + fr[r] : (w ? String(w) : fr[r]);
      return a + ' cup' + (c > 1 ? 's' : '') + ' (' + Math.round(tb) + ' tbsp)';
    }
    function upd(){
      amt.textContent = fmt(parseFloat(v.value) * toGal[u.value] * per);
      var g = root.querySelector('input[type=radio]:checked');
      root.querySelectorAll('.bf-sc-time').forEach(function(p){ p.hidden = !g || p.dataset.goal !== g.value; });
      var stop = false;
      root.querySelectorAll('.bf-sc-chk input').forEach(function(c){
        var n = root.querySelector('.bf-sc-note[data-check="' + c.value + '"]'); if (n) n.hidden = !c.checked;
        if (c.checked && c.dataset.level === 'stop') stop = true;
      });
      root.classList.toggle('stop', stop);
    }
    root.addEventListener('input', upd); root.addEventListener('change', upd); upd();
  });
  document.querySelectorAll('.bf-dt').forEach(function(root){
    root.classList.add('js');
    var tbody = root.querySelector('tbody'), rows = Array.prototype.slice.call(tbody.rows), total = rows.length;
    var chips = root.querySelectorAll('.bf-dt-chip'), stops = root.querySelectorAll('.bf-dt-stop');
    var count = root.querySelector('.bf-dt-count'), empty = root.querySelector('.bf-dt-empty');
    function pressed(c){ return c.getAttribute('aria-pressed') === 'true'; }
    function apply(){
      var on = [], stop = false, n = 0;
      chips.forEach(function(c){ if (pressed(c)) { if (c.dataset.stop) stop = true; else on.push(c.dataset.tag); } });
      stops.forEach(function(s){ var c = root.querySelector('.bf-dt-chip[data-tag="' + s.dataset.tag + '"]'); s.hidden = !(c && pressed(c)); });
      rows.forEach(function(r){
        var t = r.dataset.tags.split(' '), ok = on.every(function(x){ return t.indexOf(x) > -1; });
        r.hidden = !ok; if (ok) n++;
      });
      root.classList.toggle('stop', stop);
      empty.hidden = n > 0;
      count.textContent = n === total ? 'Showing all ' + total + ' rows' : 'Showing ' + n + ' of ' + total + ' rows';
    }
    chips.forEach(function(c){ c.addEventListener('click', function(){ c.setAttribute('aria-pressed', pressed(c) ? 'false' : 'true'); apply(); }); });
    root.querySelectorAll('th[data-sort]').forEach(function(th){
      th.querySelector('button').addEventListener('click', function(){
        var col = +th.dataset.col, num = th.dataset.sort === 'num';
        var dir = th.getAttribute('aria-sort') === 'ascending' ? -1 : 1;
        root.querySelectorAll('th[data-sort]').forEach(function(h){ h.removeAttribute('aria-sort'); });
        th.setAttribute('aria-sort', dir === 1 ? 'ascending' : 'descending');
        function key(r){ var c = r.cells[col]; return num ? parseFloat(c.dataset.v) : c.textContent.trim().toLowerCase(); }
        rows.sort(function(a, b){
          var x = key(a), y = key(b);
          if (num) { var nx = isNaN(x), ny = isNaN(y); if (nx || ny) return (nx - ny) || (a.dataset.i - b.dataset.i); }
          return ((x > y) - (x < y)) * dir || (a.dataset.i - b.dataset.i);
        });
        rows.forEach(function(r){ tbody.appendChild(r); });
      });
    });
    var csv = root.querySelector('.bf-dt-csv');
    if (csv) csv.addEventListener('click', function(){
      function q(s){ return '"' + String(s).replace(/\\s+/g, ' ').trim().replace(/"/g, '""') + '"'; }
      var keep = Array.prototype.map.call(root.querySelectorAll('thead th'), function(th){ return !th.classList.contains('bf-dt-shop'); });
      var lines = [Array.prototype.filter.call(root.querySelectorAll('thead th'), function(th, i){ return keep[i]; }).map(function(th){ return q(th.innerText); }).join(',')];
      Array.prototype.slice.call(tbody.rows).forEach(function(r){
        lines.push(Array.prototype.filter.call(r.cells, function(c, i){ return keep[i]; }).map(function(c){
          var a = c.classList.contains('bf-dt-src') && c.querySelector('a'); return q(a ? a.href : c.innerText);
        }).join(','));
      });
      var a = document.createElement('a');
      a.href = URL.createObjectURL(new Blob([lines.join('\\r\\n')], {type: 'text/csv'}));
      a.download = root.dataset.file + '.csv'; document.body.appendChild(a); a.click(); a.remove();
    });
    var wrap = root.querySelector('.bf-dt-wrap'), hint = root.querySelector('.bf-dt-hint');
    function fit(){ hint.hidden = wrap.scrollWidth <= wrap.clientWidth + 2; }
    window.addEventListener('resize', fit);
    stops.forEach(function(s){ s.hidden = true; });
    apply(); fit();
  });
})();
</script>"""
