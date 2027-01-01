# -*- coding: utf-8 -*-
"""Generic interactive tools (added 2027-01-01). Pages only supply data; no page writes JavaScript.

Types (see TOOLKIT.md for the full field list and examples):
  sizer    size matcher: pick a known size or type a measurement -> the matching row of a size chart
  calc     number calculator: inputs, formulas, result bands; "tests" are run by render.py --check
  checker  questions -> scored results, with reasons and stop answers
  planner  start date -> dated phases from sourced day ranges, with a calendar file
  hotmap   clickable map on a drawn view (top, sole, inner, outer, nail, nail-side, bones)
  builder  choices -> a filtered plan with a tick list and a print button

All text is in the HTML (crawlable, works without JS). Behaviour lives in /assets/bf-tools.js.
Text may hold {{link:slug|anchor}} markers, which render.py resolves.
"""
import html as html_lib
import json
import os
import re
import subprocess
import tempfile

esc = lambda s: html_lib.escape(str(s), quote=True)
JS_VERSION = '4'
LEVELS = ('ok', 'caution', 'stop')


def need(t, slug, *keys):
    for k in keys:
        if t.get(k) in (None, '', [], {}):
            raise KeyError(f'{slug}: tool field "{k}" is missing or empty')


def _uniq(items, slug, what):
    ids = [i['id'] for i in items]
    if len(ids) != len(set(ids)):
        raise KeyError(f'{slug}: duplicate {what} ids')
    return set(ids)


def _stops(t, slug, split=False):
    """Health flags the reader can tick. Returns one html string, or (chips with their notes, all notes) when split."""
    st = t.get('stops') or []
    if not st:
        return ('', '') if split else ''
    _uniq(st, slug, 'stop')
    chips = ''.join(f'<button type="button" class="bf-pm-chip bf-t-flag" data-stop="{esc(s["id"])}" '
                    f'aria-pressed="false">{esc(s["label"])}</button>' for s in st if s.get('label'))
    notes = ''.join(f'<div class="bf-t-stop bf-t-{s.get("level", "stop")}" data-stop="{esc(s["id"])}">'
                    f'<p><strong>{esc(s.get("title") or s["label"])}</strong></p>{s["html"]}</div>' for s in st)
    head = f'<p class="bf-pm-lh">{esc(t.get("stops_label", "Tap anything that applies to you"))}</p>'
    box = f'<div class="bf-pm-chips bf-t-flags">{head}{chips}</div>' if chips else ''
    if split:
        top = ''.join(f'<div class="bf-t-stop bf-t-{s.get("level", "stop")}" data-stop="{esc(s["id"])}" data-chip="1" hidden>'
                      f'<p><strong>{esc(s.get("title") or s["label"])}</strong></p>{s["html"]}</div>' for s in st if s.get('label'))
        return box + top, notes
    return box + notes


def _wrap(kind, t, slug, inner, attrs=''):
    need(t, slug, 'heading', 'lead')
    foot = t.get('note') or ''
    made = t.get('made_from')
    made = (f'<p class="bf-tool-note">Built by the Beauty Feet Now team from {made}. '
            f'It is a guide, not a diagnosis or medical advice.</p>') if made else (
            '<p class="bf-tool-note">Built by the Beauty Feet Now team from the guidance listed under Sources. '
            'It is a guide, not a diagnosis or medical advice.</p>')
    return (f'<section class="bf-tool bf-t bf-t-{kind}" data-kind="{kind}" data-slug="{esc(slug)}" '
            f'aria-label="{esc(t["heading"])}"{attrs}>\n<p class="bf-tool-h">{esc(t["heading"])}</p>\n'
            f'<p class="bf-tool-lead">{t["lead"]}</p>\n{inner}\n{foot}\n{made}\n</section>')


def _data(obj):
    return ('<script type="application/json" class="bf-t-data">'
            + json.dumps(obj, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/') + '</script>')


# ---------------------------------------------------------------------------
# sizer
# ---------------------------------------------------------------------------
def _c(v):
    """cell -> dict(v, min, max, t)"""
    if v is None:
        return {'t': '&ndash;'}
    if isinstance(v, dict):
        d = dict(v)
        if 't' not in d:
            if 'min' in d and 'max' in d:
                d['t'] = f'{d["min"]:g} to {d["max"]:g}'
            else:
                d['t'] = str(d.get('v', ''))
        return d
    if isinstance(v, (int, float)):
        return {'v': v, 't': f'{v:g}'}
    return {'v': v, 't': str(v)}


def sizer(t, slug):
    need(t, slug, 'columns', 'rows')
    cols, rows = t['columns'], t['rows']
    keys = [c['key'] for c in cols]
    groups = t.get('groups') or []
    gids = {g['id'] for g in groups}
    mode = t.get('mode', 'lookup')
    if mode not in ('lookup', 'ranges'):
        raise KeyError(f'{slug}: sizer mode must be lookup or ranges')
    data_rows, trs = [], []
    for n, r in enumerate(rows):
        bad = set(r['cells']) - set(keys)
        if bad:
            raise KeyError(f'{slug}: sizer row {n} has unknown columns {sorted(bad)}')
        if groups and r.get('group') not in gids:
            raise KeyError(f'{slug}: sizer row {n} needs a valid group')
        cells = {k: _c(r['cells'].get(k)) for k in keys}
        data_rows.append({'g': r.get('group', ''), 'c': cells, 'n': r.get('note', '')})
        tds = ''.join(f'<{"th scope=" + chr(34) + "row" + chr(34) if i == 0 else "td"}>{cells[k]["t"]}</{"th" if i == 0 else "td"}>'
                      for i, k in enumerate(keys))
        trs.append(f'<tr data-i="{n}" data-g="{esc(r.get("group", ""))}">{tds}</tr>')
    inputs = [c for c in cols if c.get('input')]
    if not inputs:
        raise KeyError(f'{slug}: sizer needs at least one column with "input": "number" or "select"')
    for c in inputs:
        if c['input'] == 'number' and not any('min' in r['c'][c['key']] or isinstance(r['c'][c['key']].get('v'), (int, float))
                                              for r in data_rows):
            raise KeyError(f'{slug}: sizer column {c["key"]} is a number input but has no numeric cells')
    start = t.get('start') or {}
    if mode == 'lookup' and (start.get('col') not in [c['key'] for c in inputs] or start.get('value') is None):
        raise KeyError(f'{slug}: sizer needs "start": {{"col": <an input column>, "value": ...}}')
    chips = ''
    if groups:
        chips = ('<div class="bf-pm-chips"><p class="bf-pm-lh">' + esc(t.get('group_label', 'Who is it for?')) + '</p>'
                 + ''.join(f'<button type="button" class="bf-pm-chip bf-t-group" data-g="{esc(g["id"])}" '
                           f'aria-pressed="{"true" if i == 0 else "false"}">{esc(g["label"])}</button>'
                           for i, g in enumerate(groups)) + '</div>')
    ths = ''.join(f'<th scope="col">{esc(c["label"])}{" (" + esc(c["unit"]) + ")" if c.get("unit") else ""}</th>' for c in cols)
    form = '<div class="bf-t-form"></div>'
    return _wrap('sizer', t, slug, f"""{chips}{form}
<div class="bf-t-out" aria-live="polite"><p class="bf-t-empty">{esc(t.get('empty', 'Enter your size or measurement to see the match.'))}</p><div class="bf-t-res"></div></div>
{_stops(t, slug)}
<div class="bf-table bf-t-tbl" tabindex="0" role="region" aria-label="{esc(t['heading'])}, full chart"><table><thead><tr>{ths}</tr></thead><tbody>{''.join(trs)}</tbody></table></div>
{_data({'mode': mode, 'round': t.get('round', 'nearest'), 'start': start,
        'cols': [{k: c.get(k) for k in ('key', 'label', 'unit', 'input', 'alt', 'step', 'main', 'default') if c.get(k) is not None} for c in cols],
        'rows': data_rows, 'between': t.get('between', ''), 'outside': t.get('outside', '')})}""")


# ---------------------------------------------------------------------------
# calc
# ---------------------------------------------------------------------------
TOKEN = re.compile(r'\s*(Math\.(?:min|max|round|floor|ceil|pow|sqrt|abs|log|exp)|[A-Za-z_]\w*|\d+\.?\d*|\.\d+|'
                   r'===|!==|<=|>=|&&|\|\||[-+*/%()<>?:,!])')


def _check_expr(expr, names, slug):
    pos = 0
    while pos < len(expr.rstrip()):
        m = TOKEN.match(expr, pos)
        if not m:
            raise ValueError(f'{slug}: bad character in formula at "{expr[pos:pos + 12]}"')
        tok = m.group(1)
        if re.match(r'[A-Za-z_]', tok) and not tok.startswith('Math.') and tok not in names:
            raise ValueError(f'{slug}: formula uses unknown name "{tok}"')
        pos = m.end()
    return expr


def calc_js(t, slug):
    """The page's formulas as one JS function: v (numbers by input key) -> all values and true conditions."""
    names = [i['key'] for i in t['inputs']]
    lines = []
    for k, ex in t['formulas'].items():
        _check_expr(ex, names, slug)
        lines.append(f'var {k} = {ex};')
        names.append(k)
    conds = [_check_expr(w['if'], names, slug) for w in t.get('when') or []]
    head = ''.join(f'var {i["key"]} = v.{i["key"]};' for i in t['inputs'])
    ret = '{' + ','.join(f'{k}:{k}' for k in t['formulas']) + '}'
    return f'function(v){{{head}{"".join(lines)}return {{o:{ret},w:[{",".join("!!(" + c + ")" for c in conds)}]}};}}'


def calc(t, slug):
    need(t, slug, 'inputs', 'formulas', 'outputs', 'tests')
    fields = []
    for i in t['inputs']:
        k = i['key']
        if not re.fullmatch(r'[a-z][a-z0-9_]*', k):
            raise KeyError(f'{slug}: calc input key "{k}" must be lower-case letters, digits or _')
        if i.get('kind', 'number') == 'number':
            units = ''
            if i.get('units'):
                units = (f'<select class="bf-sc-u" data-unit="{k}" aria-label="{esc(i["label"])} unit">'
                         + ''.join(f'<option value="{u["factor"]}">{esc(u["label"])}</option>' for u in i['units']) + '</select>')
            elif i.get('unit'):
                units = f'<span class="bf-t-unit">{esc(i["unit"])}</span>'
            fields.append(f'<div class="bf-t-f"><label class="bf-pm-lh" for="bf-{slug}-{k}">{esc(i["label"])}</label>'
                          f'<div class="bf-sc-row"><input id="bf-{slug}-{k}" class="bf-sc-v" data-k="{k}" type="number" inputmode="decimal" '
                          f'min="{i.get("min", 0)}" max="{i.get("max", 100000)}" step="{i.get("step", "any")}" value="{i["default"]}">{units}</div>'
                          + (f'<p class="bf-sc-help">{i["help"]}</p>' if i.get('help') else '') + '</div>')
        else:
            opts = ''.join(f'<option value="{o["v"]}"{" selected" if o["id"] == i.get("default") else ""}>{esc(o["label"])}</option>'
                           for o in i['options'])
            fields.append(f'<div class="bf-t-f"><label class="bf-pm-lh" for="bf-{slug}-{k}">{esc(i["label"])}</label>'
                          f'<select id="bf-{slug}-{k}" class="bf-sc-u bf-t-sel" data-k="{k}">{opts}</select>'
                          + (f'<p class="bf-sc-help">{i["help"]}</p>' if i.get('help') else '') + '</div>')
    names = set(t['formulas'])
    outs = []
    for o in t['outputs']:
        for kk in ('key', 'to'):
            if o.get(kk) and o[kk] not in names:
                raise KeyError(f'{slug}: output "{o[kk]}" is not a formula')
        cls = 'bf-t-main' if o.get('main') else 'bf-t-sub'
        outs.append(f'<div class="bf-t-o {cls}"><p class="bf-sc-lab">{esc(o["label"])}</p><p class="bf-t-val" '
                    f'data-o="{o["key"]}" data-to="{o.get("to", "")}" data-d="{o.get("decimals", 0)}" '
                    f'data-f="{o.get("format", "number")}" data-pre="{esc(o.get("prefix", ""))}" data-u="{esc(o.get("unit", ""))}">&ndash;</p></div>')
    bands = []
    for b in t.get('bands') or []:
        if b['on'] not in names:
            raise KeyError(f'{slug}: band on unknown formula {b["on"]}')
        lo = None
        for r in b['rows']:
            if r.get('level', 'ok') not in LEVELS:
                raise KeyError(f'{slug}: band level must be one of {LEVELS}')
            bands.append(f'<div class="bf-t-band bf-t-{r.get("level", "ok")}" data-on="{b["on"]}" '
                         f'data-lo="{"" if lo is None else lo}" data-hi="{r.get("max", "")}">'
                         f'<p><strong>{esc(r["title"])}</strong></p>{r["html"]}</div>')
            lo = r.get('max')
    whens = ''.join(f'<div class="bf-t-when bf-t-{w.get("level", "caution")}" data-w="{n}">{w["html"]}</div>'
                    for n, w in enumerate(t.get('when') or []))
    ex = t.get('examples')
    ex_html = ''
    if ex:
        ex_html = (f'<div class="bf-table bf-sc-tbl"><table><caption>{esc(ex["caption"])}</caption><thead><tr>'
                   + ''.join(f'<th scope="col">{esc(c)}</th>' for c in ex['cols']) + '</tr></thead><tbody>'
                   + ''.join('<tr>' + ''.join(f'<td>{c}</td>' for c in r) + '</tr>' for r in ex['rows']) + '</tbody></table></div>')
    formula = f'<p class="bf-t-how"><strong>How it is worked out:</strong> {t["method"]}</p>' if t.get('method') else ''
    return _wrap('calc', t, slug, f"""<div class="bf-sc-grid"><div class="bf-sc-in">{''.join(fields)}</div>
<div class="bf-sc-out" aria-live="polite">{''.join(outs)}{''.join(bands)}{whens}</div></div>
{_stops(t, slug)}{ex_html}{formula}
<script>(window.bfCalc=window.bfCalc||{{}})["{slug}"]={calc_js(t, slug)};</script>""")


def run_calc_tests(t, slug):
    """Run the page's own test cases in node. Raises on a mismatch. Returns the number of tests."""
    opt = {i['key']: {o['id']: o['v'] for o in i.get('options', [])} for i in t['inputs']}
    cases = []
    for c in t['tests']:
        vals = {}
        for i in t['inputs']:
            x = c['in'].get(i['key'], i.get('default'))
            vals[i['key']] = opt[i['key']][x] if opt[i['key']] else x
        cases.append({'v': vals, 'out': c['out']})
    js = (f'var f={calc_js(t, slug)};var cs={json.dumps(cases)};var bad=[];cs.forEach(function(c,i){{var r=f(c.v).o;'
          'Object.keys(c.out).forEach(function(k){if(!(Math.abs(r[k]-c.out[k])<=Math.max(0.011,Math.abs(c.out[k])*0.002)))'
          'bad.push("test "+(i+1)+": "+k+" = "+r[k]+", expected "+c.out[k]);});});'
          'if(bad.length){console.log(bad.join("\\n"));process.exit(1);}')
    fd, p = tempfile.mkstemp(suffix='.js')
    os.write(fd, js.encode('utf-8'))
    os.close(fd)
    try:
        r = subprocess.run(['node', p], capture_output=True, text=True, timeout=30)
    finally:
        os.remove(p)
    if r.returncode:
        raise ValueError(f'{slug}: calc tests failed\n{r.stdout}{r.stderr}')
    return len(cases)


# ---------------------------------------------------------------------------
# checker
# ---------------------------------------------------------------------------
def checker(t, slug):
    need(t, slug, 'questions', 'results')
    rids = _uniq(t['results'], slug, 'result')
    _uniq(t['questions'], slug, 'question')
    sids = {s['id'] for s in t.get('stops') or []}
    reach, qs = set(), []
    n = len(t['questions'])
    for qi, q in enumerate(t['questions'], 1):
        opts = []
        for o in q['options']:
            pts = o.get('points') or {}
            bad = set(pts) - rids
            if bad:
                raise KeyError(f'{slug}: option {q["id"]}/{o["id"]} gives points to unknown results {sorted(bad)}')
            if o.get('stop') and o['stop'] not in sids:
                raise KeyError(f'{slug}: option {q["id"]}/{o["id"]} uses unknown stop {o["stop"]}')
            reach |= set(pts)
            sw = ''
            if o.get('swatch'):
                if not re.fullmatch(r'#[0-9A-Fa-f]{6}', o['swatch']):
                    raise KeyError(f'{slug}: swatch must be #RRGGBB')
                sw = f'<i class="bf-t-sw" style="background:{o["swatch"]}"></i>'
            opts.append(f'<button type="button" class="bf-t-opt" data-o="{esc(o["id"])}" data-p="{esc(json.dumps(pts))}" '
                        f'data-stop="{esc(o.get("stop", ""))}" aria-pressed="false">{sw}<span>{esc(o["label"])}</span></button>')
        help_ = f'<p class="bf-qz-help">{q["help"]}</p>' if q.get('help') else ''
        multi = ' data-multi="1"' if q.get('multi') else ''
        tip = ' <em>(pick all that fit)</em>' if q.get('multi') else ''
        qs.append(f'<fieldset class="bf-qz-q bf-t-q" data-q="{esc(q["id"])}"{multi}><legend><span>{qi}/{n}</span>'
                  f'<b>{esc(q["q"])}{tip}</b></legend>{help_}<div class="bf-t-opts">{"".join(opts)}</div></fieldset>')
    dead = rids - reach
    if dead:
        raise KeyError(f'{slug}: no answer gives points to {sorted(dead)}')
    res = ''.join(f'<div class="bf-t-r bf-t-{r.get("level", "ok")}" data-r="{esc(r["id"])}"><p class="bf-t-rh">{esc(r["title"])}'
                  f'<span class="bf-t-fit"></span></p><p class="bf-t-why"></p>{r["html"]}</div>' for r in t['results'])
    sh = t.get('result_label', 'What your answers point to')
    # warning chips come before the questions; their notes show there and again above the result
    chips, notes = _stops(t, slug, split=True)
    return _wrap('checker', t, slug, f"""{chips}{''.join(qs)}
{notes}
<div class="bf-qz-out" aria-live="polite"><p class="bf-pm-lh">{esc(sh)}</p>
<p class="bf-t-first">Your answers include a warning sign. Follow the red box first.</p>
<p class="bf-t-empty">Answer the questions above to see your result.</p>{res}
<button type="button" class="bf-qz-reset bf-t-reset">Start again</button></div>""",
                 f' data-top="{int(t.get("top", 1))}" data-min="{int(t.get("min", 1))}"')


# ---------------------------------------------------------------------------
# planner
# ---------------------------------------------------------------------------
def _span(a, b):
    if b is None or b == a:
        return f'Day {a}' if a < 14 or a % 7 else f'Week {a // 7}'
    if a % 7 == 0 and b % 7 == 0 and b >= 14:
        return f'Weeks {a // 7} to {b // 7}'
    return f'Days {a} to {b}'


def planner(t, slug):
    need(t, slug, 'variants', 'date_label')
    _uniq(t['variants'], slug, 'variant')
    vs = t['variants']
    opts = ''
    if len(vs) > 1:
        opts = (f'<div class="bf-pm-chips"><p class="bf-pm-lh">{esc(t.get("variant_label", "Which one fits you?"))}</p>'
                + ''.join(f'<button type="button" class="bf-pm-chip bf-t-var" data-v="{esc(v["id"])}" '
                          f'aria-pressed="{"true" if i == 0 else "false"}">{esc(v["label"])}</button>' for i, v in enumerate(vs)) + '</div>')
    lists = []
    for v in vs:
        need(v, slug, 'phases')
        lis, prev = [], -1
        for p in v['phases']:
            a, b = p['from'], p.get('to')
            if a < prev or (b is not None and b < a):
                raise ValueError(f'{slug}: planner phases must be in day order ({v["id"]}: {p["title"]})')
            prev = a
            lis.append(f'<li data-from="{a}" data-to="{"" if b is None else b}"><p class="bf-t-pd"><span class="bf-t-rel">{p.get("span") or _span(a, b)}</span>'
                       f'<span class="bf-t-date"></span></p><p class="bf-t-pt"><strong>{esc(p["title"])}</strong></p>{p["html"]}</li>')
        cap = f'<p class="bf-t-vh">{esc(v["label"])}</p>' if len(vs) > 1 else ''
        intro = v.get('html', '')
        lists.append(f'<div class="bf-t-line" data-v="{esc(v["id"])}" data-name="{esc(v["label"])}">{cap}{intro}<ol>{"".join(lis)}</ol></div>')
    return _wrap('planner', t, slug, f"""{opts}
<div class="bf-t-f"><label class="bf-pm-lh" for="bf-{slug}-d">{esc(t['date_label'])}</label>
<div class="bf-sc-row"><input id="bf-{slug}-d" class="bf-sc-v bf-t-dt" type="date"></div>
<p class="bf-sc-help">{t.get('date_help', 'The dates below update when you pick a day. Nothing you enter leaves this page.')}</p></div>
<p class="bf-t-now" aria-live="polite"></p>
{_stops(t, slug)}
{''.join(lists)}
<button type="button" class="bf-dt-csv bf-t-ics">Add these dates to my calendar</button>""")


# ---------------------------------------------------------------------------
# hotmap: drawn views
# ---------------------------------------------------------------------------
def _long_bone(x1, y1, x2, y2, w1, w2, shaft):
    """Long bone between two joint centres: wider ends, thin shaft."""
    import math
    dx, dy = x2 - x1, y2 - y1
    ln = math.hypot(dx, dy)
    ux, uy, px, py = dx / ln, dy / ln, -dy / ln, dx / ln
    pt = lambda d, o: f'{x1 + ux * d + px * o:.1f} {y1 + uy * d + py * o:.1f}'
    e1, e2 = min(w1 * .9, ln * .3), min(w2 * .9, ln * .3)
    return (f'M{pt(0, -w1 * .55)} C{pt(-w1 * .5, -w1 * .2)} {pt(-w1 * .5, w1 * .2)} {pt(0, w1 * .55)} '
            f'C{pt(e1 * .6, w1 * .6)} {pt(e1, shaft)} {pt(e1 * 1.5, shaft)} L{pt(ln - e2 * 1.5, shaft)} '
            f'C{pt(ln - e2, shaft)} {pt(ln - e2 * .6, w2 * .6)} {pt(ln, w2 * .55)} '
            f'C{pt(ln + w2 * .5, w2 * .2)} {pt(ln + w2 * .5, -w2 * .2)} {pt(ln, -w2 * .55)} '
            f'C{pt(ln - e2 * .6, -w2 * .6)} {pt(ln - e2, -shaft)} {pt(ln - e2 * 1.5, -shaft)} L{pt(e1 * 1.5, -shaft)} '
            f'C{pt(e1, -shaft)} {pt(e1 * .6, -w1 * .6)} {pt(0, -w1 * .55)} Z')


# right foot seen from above, big toe on the left; id -> (path, marker x, marker y)
def _bones():
    b = {}
    heads = [(74, 146), (107, 141), (131, 149), (153, 162), (173, 179)]
    bases = [(92, 232), (112, 226), (129, 230), (145, 240), (162, 252)]
    w = [(22, 24, 7), (14, 15, 4), (13, 15, 4), (13, 15, 4), (13, 16, 4)]
    for i in range(5):
        (hx, hy), (bx, by) = heads[i], bases[i]
        b[f'metatarsal-{i + 1}'] = (_long_bone(hx, hy, bx, by, *w[i]), (hx + bx) / 2, (hy + by) / 2)
    b['proximal-phalanx-1'] = (_long_bone(75, 84, 74, 126, 17, 20, 7), 75, 105)
    b['distal-phalanx-1'] = (_long_bone(77, 48, 76, 70, 13, 16, 6), 76, 60)
    toes = [((112, 92), (108, 126)), ((137, 103), (132, 134)), ((159, 119), (155, 147)), ((178, 139), (175, 165))]
    mids = [((113, 73), (112, 83)), ((139, 87), (138, 95)), ((162, 105), (160, 112)), ((181, 127), (179, 132))]
    dist = [((114, 57), (113, 65)), ((141, 73), (140, 80)), ((165, 92), (163, 98)), ((184, 116), (182, 121))]
    for k, (p, m, d) in enumerate(zip(toes, mids, dist), 2):
        for nm, seg, ww in (('proximal', p, (10, 11, 4)), ('middle', m, (9, 9, 4)), ('distal', d, (7, 8, 3.5))):
            (x1, y1), (x2, y2) = seg
            b[f'{nm}-phalanx-{k}'] = (_long_bone(x1, y1, x2, y2, *ww), (x1 + x2) / 2, (y1 + y2) / 2)
    b['medial-cuneiform'] = ('M80 244 C86 239 98 239 103 244 L104 276 C98 281 86 281 81 276 Z', 92, 260)
    b['intermediate-cuneiform'] = ('M106 238 C111 235 117 235 121 238 L120 268 C116 271 110 271 107 268 Z', 113, 253)
    b['lateral-cuneiform'] = ('M124 242 C129 239 135 240 139 245 L135 276 C131 279 126 278 123 274 Z', 131, 259)
    b['cuboid'] = ('M142 254 C150 252 163 258 169 266 L164 306 C156 313 144 311 138 302 C137 286 138 268 142 254 Z', 153, 283)
    b['navicular'] = ('M78 286 C92 279 118 278 134 284 C137 292 134 302 127 306 C112 300 96 301 84 308 C76 303 74 293 78 286 Z', 105, 293)
    b['talus'] = ('M86 313 C98 305 116 305 127 312 C131 322 129 330 133 340 C137 352 130 366 116 368 C100 369 90 360 91 346 C92 334 82 325 86 313 Z', 110, 337)
    b['calcaneus'] = ('M136 316 C146 314 156 318 159 328 C160 346 156 362 155 382 C154 404 142 417 122 417 C102 417 92 402 94 384 C95 374 104 373 116 373 C132 373 141 362 139 348 C137 336 133 326 136 316 Z', 126, 394)
    return b


BONES = _bones()
FOOT_BODY = ('M110 428 C74 420 66 395 68 370 C70 340 66 300 63 260 C60 220 52 180 52 150 '
             'C52 128 56 112 62 104 C90 96 140 106 180 140 C186 150 186 190 182 230 '
             'C180 250 184 262 178 280 C172 320 160 360 158 390 C156 418 136 430 110 428 Z')
TOES = [(78, 70, 20, 32, -6), (113, 74, 12, 21, 4), (136, 86, 11, 19, 10), (157, 102, 10, 17, 18), (175, 122, 9, 14, 28)]
SIDE = ('M108 12 C106 60 112 96 104 128 C96 156 66 160 52 186 C40 208 42 236 58 250 C72 260 102 258 122 250 '
        'C150 236 176 {arch} 214 {arch} C250 {arch} 268 250 292 256 C318 262 352 260 372 252 C388 245 386 226 368 220 '
        'C330 208 292 196 262 172 C232 148 204 130 196 100 C190 76 192 44 192 12 Z')


def _view(v):
    """(viewBox, outline svg, title)"""
    toes = ''.join(f'<ellipse cx="{x}" cy="{y}" rx="{rx}" ry="{ry}" transform="rotate({r} {x} {y})"/>' for x, y, rx, ry, r in TOES)
    top = f'{toes}<path d="{FOOT_BODY}"/>'
    if v == 'top':
        return '0 0 240 445', f'<g class="bf-pm-skin">{top}</g>', 'Top of the right foot'
    if v == 'sole':
        return ('0 0 240 445', f'<g class="bf-pm-skin" transform="translate(240 0) scale(-1 1)">{top}</g>',
                'Sole of the right foot, seen from below')
    if v == 'bones':
        bones = ''.join(f'<path class="bf-t-bone" data-bone="{k}" d="{d}"/>' for k, (d, _, _) in BONES.items())
        return '0 0 240 445', f'<g class="bf-pm-skin bf-t-ghost">{top}</g>{bones}', 'Bones of the right foot, seen from above'
    if v in ('inner', 'outer'):
        d = SIDE.format(arch='214' if v == 'inner' else '240')
        toe = '<path d="M352 222 C366 220 382 228 380 238 C374 242 360 240 352 236 Z"/>'
        ank = f'<circle cx="{150 if v == "inner" else 146}" cy="{128 if v == "inner" else 138}" r="17" class="bf-t-ank"/>'
        g = f'<g class="bf-pm-skin"><path d="{d}"/>{toe}{ank}</g>'
        name = 'Inner side of the left foot' if v == 'inner' else 'Outer side of the right foot'
        return '0 0 420 275', g, name
    if v == 'nail':
        g = ('<g class="bf-pm-skin"><path d="M60 300 L60 150 C60 70 100 26 150 26 C200 26 240 70 240 150 L240 300 Z"/></g>'
             '<path class="bf-t-nail" d="M92 196 C90 130 96 84 104 62 C124 46 176 46 196 62 C204 84 210 130 208 196 C196 214 104 214 92 196 Z"/>'
             '<path class="bf-t-lun" d="M104 204 C112 176 188 176 196 204 C180 212 120 212 104 204 Z"/>'
             '<path class="bf-t-free" d="M104 62 C124 46 176 46 196 62 C176 70 124 70 104 62 Z"/>')
        return '0 0 300 300', g, 'Big toenail, seen from above'
    if v == 'nail-side':
        g = ('<g class="bf-pm-skin"><path d="M10 88 C60 78 100 76 140 78 C230 74 330 84 380 112 C410 132 408 176 372 190 C300 212 120 214 10 208 Z"/></g>'
             '<path class="bf-t-nail" d="M104 104 C170 82 290 82 396 116 C400 122 398 126 392 126 C290 98 176 98 112 116 C104 118 98 110 104 104 Z"/>'
             '<path class="bf-t-lun" d="M84 114 C92 100 112 104 150 104 C132 108 118 112 112 120 C104 128 86 126 84 114 Z"/>'
             '<path class="bf-t-bone" d="M10 138 C90 130 150 140 220 142 C270 142 318 148 322 160 C318 172 270 176 220 176 C150 178 90 186 10 180 Z"/>')
        return '0 0 420 230', g, 'Toenail and toe tip, cut in half and seen from the side'
    raise KeyError(f'unknown map view {v}')


VIEWS = ('top', 'sole', 'inner', 'outer', 'nail', 'nail-side', 'bones')


def hotmap(t, slug):
    need(t, slug, 'views', 'points')
    _uniq(t['points'], slug, 'point')
    chips = t.get('chips') or []
    tags = {c['tag'] for c in chips}
    nums = {p['id']: i for i, p in enumerate(t['points'], 1)}
    figs, btns, panels = [], [], []
    for v in t['views']:
        vid = v['view']
        vb, art, title = _view(vid)
        pts = [p for p in t['points'] if p['view'] == vid]
        if not pts:
            raise KeyError(f'{slug}: map view {vid} has no points')
        marks = []
        W, H = [float(x) for x in vb.split()[2:]]
        big = 9 if W < 300 else 11
        for p in pts:
            shape = ''
            if vid == 'bones':
                ids = p.get('bones') or []
                bad = [b for b in ids if b not in BONES]
                if bad or not ids:
                    raise KeyError(f'{slug}: point {p["id"]} needs valid "bones" ids, bad: {bad}')
                shape = ''.join(f'<path class="bf-t-hit" d="{BONES[b][0]}"/>' for b in ids)
                x, y = (p['x'], p['y']) if 'x' in p else BONES[ids[len(ids) // 2]][1:]
            else:
                x, y = p['x'], p['y']
                if not (0 <= x <= W and 0 <= y <= H):
                    raise KeyError(f'{slug}: point {p["id"]} is outside the {vid} view ({W:g} x {H:g})')
                rx, ry = p.get('rx', p.get('r', 15)), p.get('ry', p.get('r', 15))
                rot = f' transform="rotate({p["rot"]} {x} {y})"' if p.get('rot') else ''
                shape = f'<ellipse class="bf-t-hit" cx="{x}" cy="{y}" rx="{rx}" ry="{ry}"{rot}/>'
            n = nums[p['id']]
            marks.append(f'<g class="bf-t-pt-g" data-p="{esc(p["id"])}" tabindex="0" role="button" aria-label="{n}. {esc(p["label"])}">'
                         f'{shape}<circle class="bf-pm-n" cx="{x}" cy="{y}" r="{big}"/><text x="{x}" y="{y + big * .4:.1f}">{n}</text></g>')
        figs.append(f'<figure class="bf-t-v-{vid}"><figcaption>{esc(v.get("caption") or title)}</figcaption>'
                    f'<svg class="bf-pm-svg" viewBox="{vb}" role="group" aria-label="{esc(title)}" xmlns="http://www.w3.org/2000/svg">{art}{"".join(marks)}</svg></figure>')
        if len(t['views']) > 1:
            btns.append(f'<p class="bf-pm-lh">{esc(v.get("caption") or title)}</p>')
        btns += [f'<button type="button" class="bf-pm-b" data-p="{esc(p["id"])}" aria-pressed="false"><span>{nums[p["id"]]}</span>{esc(p["label"])}</button>' for p in pts]
    for p in t['points']:
        bad = set(p.get('tags', [])) - tags
        if bad:
            raise KeyError(f'{slug}: point {p["id"]} has tags without a chip {sorted(bad)}')
        panels.append(f'<div class="bf-t-panel" data-p="{esc(p["id"])}" data-tags="{esc(" ".join(p.get("tags", [])))}">'
                      f'<p class="bf-pm-ph"><span>{nums[p["id"]]}</span>{esc(p["label"])}</p>{p["html"]}</div>')
    chip_html = ''
    if chips:
        chip_html = (f'<div class="bf-pm-chips"><p class="bf-pm-lh">{esc(t.get("chips_label", "Highlight on the map"))}</p>' + ''.join(
            f'<button type="button" class="bf-pm-chip bf-t-hl" data-tag="{esc(c["tag"])}" aria-pressed="false">{esc(c["label"])}</button>'
            for c in chips) + '</div>')
    cls = 'bf-pm-views' + (' one' if len(figs) == 1 else '')
    quiz = ''
    if t.get('quiz'):
        if len(t['points']) < 4:
            raise KeyError(f'{slug}: a map quiz needs at least 4 points')
        quiz = ('<div class="bf-t-quiz"><button type="button" class="bf-pm-chip bf-t-qgo" aria-pressed="false">Quiz me</button>'
                '<p class="bf-t-qask" aria-live="polite"></p></div>')
    return _wrap('hotmap', t, slug, f"""{quiz}{chip_html}<div class="{cls}">{''.join(figs)}</div>
<div class="bf-pm-list">{''.join(btns)}</div>
{_stops(t, slug)}
<div class="bf-pm-out" aria-live="polite"><p class="bf-pm-empty">{esc(t.get('empty', 'Tap a number on the drawing, or pick a name from the list.'))}</p>{''.join(panels)}</div>""")


# ---------------------------------------------------------------------------
# builder
# ---------------------------------------------------------------------------
def builder(t, slug):
    need(t, slug, 'groups', 'items')
    _uniq(t['items'], slug, 'item')
    valid = {f'{g["id"]}:{o["id"]}' for g in t['groups'] for o in g['options']} | {f'{g["id"]}:*' for g in t['groups']}
    used = set()
    gs = []
    for g in t['groups']:
        gs.append(f'<div class="bf-pm-chips bf-t-grp" data-g="{esc(g["id"])}"{" data-multi=" + chr(34) + "1" + chr(34) if g.get("multi") else ""}>'
                  f'<p class="bf-pm-lh">{esc(g["label"])}</p>' + ''.join(
                      f'<button type="button" class="bf-pm-chip" data-o="{esc(o["id"])}" aria-pressed="false">{esc(o["label"])}</button>'
                      for o in g['options']) + '</div>')
    lis = []
    for i in t['items']:
        bad = set(i['tags']) - valid
        if bad:
            raise KeyError(f'{slug}: item {i["id"]} has unknown tags {sorted(bad)}')
        for g in t['groups']:
            if not any(x.startswith(g['id'] + ':') for x in i['tags']):
                raise KeyError(f'{slug}: item {i["id"]} needs a tag for group {g["id"]} (use "{g["id"]}:*" for any)')
        used |= set(i['tags'])
        dose = f'<span class="bf-t-dose">{esc(i["dose"])}</span>' if i.get('dose') else ''
        lis.append(f'<li data-tags="{esc(" ".join(i["tags"]))}" data-min="{i.get("minutes", 0)}" data-id="{esc(i["id"])}">'
                   f'<label><input type="checkbox"> <strong>{esc(i["title"])}</strong></label>{dose}<div class="bf-t-ih">{i["html"]}</div></li>')
    for g in t['groups']:
        for o in g['options']:
            if f'{g["id"]}:{o["id"]}' not in used and f'{g["id"]}:*' not in used:
                raise KeyError(f'{slug}: no item for choice {g["id"]}:{o["id"]}')
    return _wrap('builder', t, slug, f"""{''.join(gs)}
{_stops(t, slug)}
<p class="bf-dt-count bf-t-count" aria-live="polite"></p>
<ol class="bf-t-plan">{''.join(lis)}</ol>
<p class="bf-t-empty bf-t-none" hidden>{esc(t.get('none', 'Nothing fits every choice. Turn one choice off.'))}</p>
<button type="button" class="bf-dt-csv bf-t-print">Print my plan</button>""")


TYPES = {'sizer': sizer, 'calc': calc, 'checker': checker, 'planner': planner, 'hotmap': hotmap, 'builder': builder}


def script_tag():
    return f'<script src="/assets/bf-tools.js?v={JS_VERSION}" defer></script>'
