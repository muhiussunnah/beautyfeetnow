# -*- coding: utf-8 -*-
"""Check the pages of a plan file before they are scheduled (reads only, writes nothing).
usage: python -I site_build/validate_batch.py [plan.json] [--urls] [slug ...]
--urls also opens every source URL (20 at a time) and lists the ones that do not answer 200."""
import concurrent.futures as cf
import itertools
import json
import os
import re
import sys
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
args = [a for a in sys.argv[1:] if not a.startswith('--')]
plan_file = args.pop(0) if args and args[0].endswith('.json') else os.path.join(ROOT, 'content/graphics/plan-60.json')
plan = {x['slug']: x for x in json.load(open(plan_file, encoding='utf-8'))}
slugs = args or list(plan)
products = json.load(open(os.path.join(ROOT, 'content/products.json'), encoding='utf-8'))
articles = {f[:-5] for f in os.listdir(os.path.join(ROOT, 'content/articles')) if f.endswith('.json')}
known = articles | set(plan)
FIELDS = ('slug type status title card_title meta_description category cluster role kicker centerpiece date_published '
          'date_modified answer intro tools body figures rail related faqs sources about').split()
BAD = [
    (r'\bwe (tested|tried|measured|surveyed)\b|\bour (patients|experts|podiatrist|doctors|lab|tests|testing|clinic)\b|hands-on', 'testing or persona claim'),
    (r'\b100%|\bguarantee(d|s)?\b|\bmiracle\b|game.chang|\bultimate\b|risk.free', 'absolute or hype'),
    (r'\bwine\b|\bbeer\b|\bvodka\b|\blisterine\b|\bpork\b|\bbacon\b|\bham\b|\bgambl|\bcasino\b|\bcigar(?!ette)', 'haram topic'),
    (r'\b20(2[0-9])\b', 'year'),
    (r'\$\s?\d', 'price'),
]


def strings(v, path=''):
    if isinstance(v, dict):
        for k, x in v.items():
            yield from strings(x, f'{path}.{k}')
    elif isinstance(v, list):
        for i, x in enumerate(v):
            yield from strings(x, f'{path}[{i}]')
    elif isinstance(v, str):
        yield path, v


def text(h):
    return re.sub(r'\s+', ' ', re.sub(r'<[^>]+>|\{\{[^}]*\}\}', ' ', h))


def checker_cases(t):
    """Every single-answer path (up to 20,000): which results can come first, and which never do."""
    qs = [[o.get('points') or {} for o in q['options']] for q in t['questions']]
    n = 1
    for q in qs:
        n *= len(q)
    combos = itertools.islice(itertools.product(*qs), 0, None, max(1, n // 20000)) if n > 20000 else itertools.product(*qs)
    top = {}
    for c in combos:
        s = {}
        for p in c:
            for k, v in p.items():
                s[k] = s.get(k, 0) + v
        if s:
            b = max(s, key=lambda k: s[k])
            top[b] = top.get(b, 0) + 1
    return top


problems, urls = {}, {}
for s in slugs:
    bad, note = [], []
    p = os.path.join(ROOT, 'content/articles', s + '.json')
    if not os.path.exists(p):
        problems[s] = (['MISSING'], [])
        continue
    try:
        a = json.load(open(p, encoding='utf-8'))
    except ValueError as e:
        problems[s] = ([f'JSON error {e}'], [])
        continue
    q = plan.get(s, {})
    bad += [f'field {f} missing' for f in FIELDS if f not in a]
    if a.get('status') != 'scheduled':
        bad.append(f'status is {a.get("status")}')
    for f in ('category', 'cluster', 'kicker'):
        if q and a.get(f) != q[f]:
            bad.append(f'{f} {a.get(f)} should be {q[f]}')
    for f in ('date_published', 'date_modified'):
        if q and a.get(f) != q['slot']:
            bad.append(f'{f} {a.get(f)} should be {q["slot"]}')
    md = a.get('meta_description', '')
    if not 130 <= len(md) <= 162:
        bad.append(f'meta length {len(md)}')
    m = re.search(r'<strong>(.*?)</strong>', a.get('answer', ''), re.S)
    if not m or len(text(m.group(1)).split()) > 46:
        bad.append(f'answer lead {len(text(m.group(1)).split()) if m else 0} words')
    body = a.get('body', '')
    words, h2 = len(text(body).split()), len(re.findall(r'<h2', body))
    if not 850 <= words <= 2300:
        bad.append(f'body {words} words')
    if not 5 <= h2 <= 10:
        bad.append(f'{h2} H2s')
    for mk in ('{{figure:diagram}}', '{{figure:infographic}}'):
        if body.count(mk) != 1:
            bad.append(f'{mk} x{body.count(mk)}')
    if not body.rstrip().endswith('{{figure:infographic}}'):
        bad.append('infographic is not last')
    for k in ('diagram', 'infographic'):
        f = (a.get('figures') or {}).get(k) or {}
        if not f or not os.path.exists(os.path.join(ROOT, f.get('src', 'x').lstrip('/'))):
            bad.append(f'figure file {k} missing')
    tool = (a.get('tools') or {}).get(a.get('centerpiece') or '') or {}
    if q and tool.get('type') != q['tool']:
        note.append(f'tool {tool.get("type")} (plan {q["tool"]})')
    if tool.get('type') == 'checker':
        top = checker_cases(tool)
        never = [r['id'] for r in tool['results'] if r['id'] not in top]
        if never:
            note.append(f'results never first with one answer per question: {never}')
    everything = json.dumps(a, ensure_ascii=False)
    links = re.findall(r'\{\{link:([a-z0-9\-]+)\|', everything)
    bad += [f'link to unknown {l}' for l in set(links) if l not in known]
    bad += [f'self link' for l in links if l == s][:1]
    body_links = re.findall(r'\{\{link:([a-z0-9\-]+)\|', body)
    if not 3 <= len(set(body_links)) <= 10:
        note.append(f'{len(set(body_links))} links in body')
    raw = [h for h in re.findall(r'href=\\?"(/[^"\\]*)', everything)
           if h not in ('/how-we-test/', '/orthotics-and-insoles/', '/foot-creams-and-lotions/', '/callus-removers-and-tools/', '/foot-massagers-and-spas/')]
    if raw:
        bad.append(f'raw internal links {sorted(set(raw))}')
    keys = set(re.findall(r'\{\{product:([a-z0-9\-]+)', body)) | set(a.get('rail') or [])
    bad += [f'unknown product {k}' for k in keys if k not in products]
    if ('{{shop}}' in body) != bool(a.get('shop')):
        bad.append('shop block and marker do not match')
    srcs = a.get('sources') or []
    if len(srcs) < 5:
        note.append(f'{len(srcs)} sources')
    if not 4 <= len(a.get('faqs') or []) <= 7:
        bad.append(f'{len(a.get("faqs") or [])} faqs')
    for x in srcs:
        urls.setdefault(x['url'], set()).add(s)
    for r in tool.get('rows') or []:
        if isinstance(r.get('source'), dict):
            urls.setdefault(r['source']['url'], set()).add(s)
    for path, v in strings({k: v for k, v in a.items() if k not in ('sources', 'date_published', 'date_modified')}):
        if path.endswith(('.src', '.url', '.checked', '.q')) and not path.startswith('.faqs'):
            continue
        for rx, why in BAD:
            for h in re.finditer(rx, v, re.I):
                if why == 'year' and not path.startswith(('.title', '.card_title', '.meta')) and '<h' not in v[max(0, h.start() - 60):h.start()]:
                    continue
                note.append(f'{why}: {path[:30]} "...{v[max(0, h.start() - 45):h.end() + 30]}..."')
    if '—' in text(body) and text(body).count('—') > 4:
        note.append(f'{text(body).count("—")} em dashes')
    problems[s] = (bad, note + [f'{words} words, {h2} H2, {len(srcs)} sources, {len(keys)} products{", shop" if a.get("shop") else ""}'])

done = [s for s in slugs if problems[s][0] != ['MISSING']]
print(f'{len(done)} of {len(slugs)} pages exist')
for s in done:
    b, n = problems[s]
    print(('FIX ' if b else 'ok  ') + s + ('  ' + '; '.join(b) if b else ''))
    for x in n:
        print('      ' + x)

if '--urls' in sys.argv:
    def get(u):
        try:
            rq = urllib.request.Request(u, headers={'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/131 Safari/537.36'})
            with urllib.request.urlopen(rq, timeout=15) as r:
                return u, r.status
        except Exception as e:
            return u, getattr(e, 'code', type(e).__name__)
    with cf.ThreadPoolExecutor(20) as ex:
        res = [r for r in ex.map(get, urls) if r[1] != 200]
    print(f'\n{len(urls)} source URLs, {len(res)} not 200:')
    for u, c in res:
        print(' ', c, u, sorted(urls[u])[:3])
