# -*- coding: utf-8 -*-
"""Labeled drawing (a picture for image search) made from a page's own hotmap data, so the names always match the tool.
usage: python -I site_build/labeled_map.py <slug> [out.webp] [--write]
Without out.webp it saves assets/images/diagrams/<slug>-labeled.webp.
--write also adds figures.labeled to the article and puts {{figure:labeled}} after the first paragraph of the first H2."""
import html
import json
import math
import os
import re
import shutil
import subprocess
import sys
import tempfile

from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'site_build'))
import toolkit  # noqa: E402

CHROME = next(p for p in [r"C:\Program Files\Google\Chrome\Application\chrome.exe",
                          r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"] if os.path.exists(p))
e = lambda s: html.escape(str(s))
TINTS = ['#F3CF94', '#9CCBBE', '#F2B8A0', '#B9C6E4']
W, HEAD, FOOT = 1600, 196, 104
FS, LH = 21, 25


def wrap(s, n):
    out, cur = [], ''
    for w in s.split():
        if cur and len(cur) + 1 + len(w) > n:
            out.append(cur)
            cur = w
        else:
            cur = (cur + ' ' + w).strip()
    return out + [cur]


def spread(items, lo, hi):
    """items: [wanted y, height]; returns centre y for each, in order, without overlaps"""
    gap = 12
    ys = [max(lo + h / 2, y) for y, h in items]
    for _ in range(400):
        moved = False
        for i in range(len(ys) - 1):
            need = (items[i][1] + items[i + 1][1]) / 2 + gap
            d = need - (ys[i + 1] - ys[i])
            if d > .5:
                ys[i] -= d / 2
                ys[i + 1] += d / 2
                moved = True
        for i, (_, h) in enumerate(items):
            c = min(max(ys[i], lo + h / 2), hi - h / 2)
            if abs(c - ys[i]) > .5:
                ys[i] = c
                moved = True
        if not moved:
            break
    return ys


def split(pts, x_of):
    P = sorted(pts, key=x_of)
    half = math.ceil(len(P) / 2)
    return P[:half], P[half:]


def side_height(t, v, lw):
    pts = [p for p in t['points'] if p['view'] == v['view']]
    at = lambda p: toolkit.BONES[p['bones'][len(p['bones']) // 2]][1] if v['view'] == 'bones' else p['x']
    return max(sum(len(wrap(p['label'], int(lw / 10.6))) * LH + 12 for p in side) for side in split(pts, at))


def panel(t, v, px, py, pw, ph, color):
    vb, art, title = toolkit._view(v['view'])
    vw, vh = [float(x) for x in vb.split()[2:]]
    pts = [p for p in t['points'] if p['view'] == v['view']]
    out = [f'<text x="{px + pw / 2:.0f}" y="{py + 32}" class="vt">{e(v.get("caption") or title)}</text>']
    top, bot = py + 54, py + ph - 12
    lw = max(190, min(330, pw * .25))
    k = min((pw - 2 * lw - 70) / vw, (bot - top) / vh)
    ox, oy = px + (pw - vw * k) / 2, top + (bot - top - vh * k) / 2
    marks, P = [], []
    for p in pts:
        if v['view'] == 'bones':
            ids = p['bones']
            x, y = (p['x'], p['y']) if 'x' in p and len(ids) > 1 else toolkit.BONES[ids[len(ids) // 2]][1:]   # one bone: its centre, since the tap map may shift the number badge; a joint: the point itself
            marks += [f'<path d="{toolkit.BONES[b][0]}" fill="{color(p)}" stroke="#6B5A48" stroke-width="1"/>' for b in ids]
        else:
            x, y = p['x'], p['y']
            rx, ry = p.get('rx', p.get('r', 15)), p.get('ry', p.get('r', 15))
            rot = f' transform="rotate({p["rot"]} {x} {y})"' if p.get('rot') else ''
            marks.append(f'<ellipse cx="{x}" cy="{y}" rx="{rx}" ry="{ry}"{rot} fill="{color(p)}" fill-opacity=".85" stroke="#B9762A" stroke-width="1"/>')
        P.append([p, ox + x * k, oy + y * k])
    out.append(f'<g transform="translate({ox:.1f} {oy:.1f}) scale({k:.4f})">{art}{"".join(marks)}</g>')
    left, right = split(P, lambda q: q[1])
    for side, L in (('l', left), ('r', right)):
        L = sorted(L, key=lambda q: q[2])
        txt = [wrap(q[0]['label'], int(lw / 10.6)) for q in L]
        ys = spread([(q[2], len(x) * LH) for q, x in zip(L, txt)], top, bot)
        edge = px + lw + 6 if side == 'l' else px + pw - lw - 6
        for q, x, y in zip(L, txt, ys):
            ex = edge + (10 if side == 'l' else -10)
            out.append(f'<path d="M{edge:.0f} {y:.1f} L{ex + (16 if side == "l" else -16):.0f} {y:.1f} L{q[1]:.1f} {q[2]:.1f}" class="ln"/>'
                       f'<circle cx="{q[1]:.1f}" cy="{q[2]:.1f}" r="5" class="dt"/>')
            y0 = y - (len(x) - 1) * LH / 2 + FS * .35
            out += [f'<text x="{edge - 8 if side == "l" else edge + 8:.0f}" y="{y0 + i * LH:.1f}" class="nm" '
                    f'text-anchor="{"end" if side == "l" else "start"}">{e(s)}</text>' for i, s in enumerate(x)]
        if L and max(sum(len(x) * LH + 12 for x in txt), 0) > bot - top:
            print('WARNING: labels are too tight in view', v['view'])
    return ''.join(out)


def draw(a, out):
    t = a['tools'][a['centerpiece']]
    L = a.get('labeled') or {}
    V = [v for v in t['views'] if v['view'] not in L.get('skip', [])]
    by = L.get('color_by')
    chips = [c for c in t.get('chips') or [] if not by or c['tag'] in by]
    single = bool(by) or len(chips) in (2, 3, 4) and all(len(p.get('tags') or []) == 1 for p in t['points'])
    hue = {c['tag']: TINTS[i] for i, c in enumerate(chips)} if single else {}
    color = lambda p: next((hue[g] for g in p.get('tags') or [] if g in hue), '#E8E2D8') if single else TINTS[0]
    tall = lambda v: v['view'] in ('top', 'sole', 'bones')
    n = lambda v: sum(p['view'] == v['view'] for p in t['points'])
    # one panel per row when alone or crowded, two per row otherwise
    rows, i = [], 0
    while i < len(V):
        if not L.get('wide') and i + 1 < len(V) and tall(V[i]) == tall(V[i + 1]) and max(n(V[i]), n(V[i + 1])) <= 14:
            rows.append(V[i:i + 2])
            i += 2
        else:
            rows.append(V[i:i + 1])
            i += 1
    svg, y = [], HEAD + (58 if single else 18)
    for r in rows:
        h = ((1060 if len(r) == 1 else 760) if tall(r[0]) else (620 if len(r) == 1 else 440))
        pw = (W - 80 - 24 * (len(r) - 1)) / len(r)
        lw = max(190, min(330, pw * .25))
        need = max(side_height(t, v, lw) for v in r) + 90
        fit = max((lambda b: b[3] * (pw - 2 * lw - 70) / b[2])([float(x) for x in toolkit._view(v['view'])[0].split()]) for v in r)
        h = max(need, min(h, fit + 84))      # no empty band when the width sets the size
        for j, v in enumerate(r):
            svg.append(panel(t, v, 40 + j * (pw + 24), y, pw, h, color))
        y += h + 14
    H = int(y + FOOT)
    legend = ''
    if single:
        legend = '<div class="lg">' + ''.join(f'<span><i style="background:{hue[c["tag"]]}"></i>{e(c["label"])}</span>' for c in chips) + '</div>'
    css = open(os.path.join(ROOT, 'site_build', 'bar_chart.py'), encoding='utf-8').read().split('CSS = """')[1].split('"""')[0].replace('height:900px', f'height:{H}px')
    css += """
.vt{font-size:22px;font-weight:700;fill:#1C4E43;text-anchor:middle}.nm{font-size:21px;font-weight:600;fill:#1B1A17}
.ln{fill:none;stroke:#1C4E43;stroke-width:1.6}.dt{fill:#1C4E43;stroke:#fff;stroke-width:1.6}
.bf-pm-skin{fill:#F4E8DC;stroke:#8F7B68;stroke-width:1.6}.bf-t-ghost{fill:#FAF4EE;stroke:#CDBDAE}.bf-t-bone{fill:#FFFDF8;stroke:#6B5A48;stroke-width:1}
.bf-t-ank{fill:none;stroke:#B7A592}.bf-t-nail{fill:#FBE3DC;stroke:#A87C6C;stroke-width:1.4}.bf-t-lun{fill:#FFF7F3;stroke:none}.bf-t-free{fill:#FFFDF8;stroke:#A87C6C;stroke-width:1}
.lg{left:60px;right:auto;top:212px}"""
    page = f"""<!doctype html><html><head><meta charset="utf-8"><style>{css}</style></head><body>
<div class="hd"><span class="pill">Labeled diagram</span><h1>{e(L.get('title') or a['title'].split(':')[0])}</h1><p>{e(L.get('subtitle') or 'Every name on this drawing is explained in the tap map on the page')}</p>
<div class="brand"><b>Beauty Feet Now</b><span>Our drawing</span></div></div>{legend}
<svg width="{W}" height="{H}" viewBox="0 0 {W} {H}">{''.join(svg)}</svg>
<div class="ft"><div><div class="u">beautyfeetnow.com/{e(a['slug'])}/</div><div class="s">Simplified drawing, not to scale. It shows names, not injuries.</div></div>
<div class="r">Free to share with credit and a link</div></div></body></html>"""
    tmp = tempfile.mkdtemp(prefix='bfn_label_')
    hp, png = os.path.join(tmp, 'c.html'), os.path.join(tmp, 'c.png')
    open(hp, 'w', encoding='utf-8').write(page)
    subprocess.run([CHROME, '--headless=new', '--disable-gpu', f'--user-data-dir={os.path.join(tmp, "p")}', '--hide-scrollbars', '--no-first-run',
                    '--force-device-scale-factor=1', f'--window-size={W},{H}', f'--screenshot={png}', 'file:///' + hp.replace('\\', '/')],
                   check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=120)
    im = Image.open(png).convert('RGB').crop((0, 0, W, H))
    im.save(out, 'WEBP', quality=86, method=6)
    im.close()
    shutil.rmtree(tmp, ignore_errors=True)
    return H


if __name__ == '__main__':
    args = [x for x in sys.argv[1:] if x != '--write']
    slug = args[0]
    f = os.path.join(ROOT, 'content', 'articles', slug + '.json')
    a = json.load(open(f, encoding='utf-8'))
    rel = f'assets/images/diagrams/{slug}-labeled.webp'
    out = args[1] if len(args) > 1 else os.path.join(ROOT, rel)
    H = draw(a, out)
    print('saved', out, (W, H), os.path.getsize(out) // 1024, 'KB')
    if '--write' in sys.argv:
        t = a['tools'][a['centerpiece']]
        L = a.get('labeled') or {}
        names = [p['label'] for p in t['points'] if p['view'] not in L.get('skip', [])]
        ttl = L.get('title') or a['title'].split(':')[0]
        a['figures']['labeled'] = {'src': '/' + rel, 'alt': f'{ttl}, labeled drawing: ' + ', '.join(names) + '.',
                                   'caption': L.get('caption') or f'Labeled drawing with {len(names)} names, made by our team from the same data as the tap map above.',
                                   'kind': 'diagram', 'w': W, 'h': H}
        if '{{figure:labeled}}' not in a['body']:
            m = re.search(r'<h2[\s\S]*?</h2>\s*<p>[\s\S]*?</p>', a['body'])
            a['body'] = a['body'][:m.end()] + '\n{{figure:labeled}}' + a['body'][m.end():]
        with open(f, 'w', encoding='utf-8', newline='\n') as fh:
            json.dump(a, fh, indent=1, ensure_ascii=False)
            fh.write('\n')
