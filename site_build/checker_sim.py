# -*- coding: utf-8 -*-
"""Runs a checker's answers the way assets/bf-tools.js does and looks for results that contradict a red flag.
usage: python -I -X utf8 site_build/checker_sim.py [slug ...]     (default: every checker page)
For each page: how many answer sets with a red stop also show a result of level "ok", the worst examples, and answer sets
that end with no result. Every set answers all questions, with one pick per question; single extra picks are added on "multi" questions."""
import glob
import itertools
import json
import os
import random
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


SOFT = re.compile(r'no (?:alarm|warning|clear|danger)[a-z ]{0,12}sign|not serious|nothing serious|nothing to worry|no need to (?:worry|see)|watch and wait|try home care|home care first|treat it at home|can wait', re.I)


def shown(t, picks):
    score = {}
    for o in picks:
        for k, v in (o.get('points') or {}).items():
            score[k] = score.get(k, 0) + v
    top = t.get('top', 2)
    L = sorted([r for r in t['results'] if score.get(r['id'], 0) > 0], key=lambda r: -score[r['id']])
    cut = L[:top]
    if cut and len(L) > top and score[L[top]['id']] == score[cut[-1]['id']]:
        cut.append(L[top])
    return cut


def run(slug, t, cap=40000):
    red = {s['id'] for s in t.get('stops') or [] if s.get('level', 'stop') == 'stop'}
    Q = []
    for q in t['questions']:
        sets = [(o,) for o in q['options']]
        if q.get('multi'):
            sets += list(itertools.combinations(q['options'], 2))
        Q.append(sets)
    n = 1
    for s in Q:
        n *= len(s)
    rnd = random.Random(7)
    combos = itertools.product(*Q) if n <= cap else ([rnd.choice(s) for s in Q] for _ in range(cap))
    stop = bad = none = tot = soft = 0
    by, sb = {}, {}
    for c in combos:
        picks = [o for s in c for o in s]
        tot += 1
        res = shown(t, picks)
        none += not res
        hot = [o for o in picks if o.get('stop') in red]
        if hot:
            stop += 1
            for r in res:
                m = SOFT.search(re.sub('<[^>]+>', '', r['title'] + ' ' + r['html']))
                if m and r.get('level', 'ok') != 'ok':
                    soft += 1
                    k = (hot[0]['label'][:60], r['title'][:50], m.group(0))
                    sb[k] = sb.get(k, 0) + 1
            ok = [r for r in res if r.get('level', 'ok') == 'ok']
            if ok:
                bad += 1
                for o in hot:
                    by.setdefault((o['label'][:70], ok[0]['title'][:60]), 0)
                    by[(o['label'][:70], ok[0]['title'][:60])] += 1
    print(f'{"FIX" if bad else "ok "} {slug}: {tot} answer sets, {stop} with a red stop, {bad} of them also show an "ok" result; {none} with no result')
    for (o, r), k in sorted(by.items(), key=lambda x: -x[1])[:6]:
        print(f'      {k:6}  "{o}"  ->  {r}')
    for (o, r, w), k in sorted(sb.items(), key=lambda x: -x[1])[:4]:
        print(f'      LOOK {k:6}  "{o}"  ->  {r}  says "{w}"')
    skip = [q['q'][:60] for q in t['questions'] if any(o.get('stop') in red for o in q['options'])]
    if skip and int(t.get('min', 1)) < len(t['questions']):
        print(f'      LOOK a result shows after {t.get("min", 1)} of {len(t["questions"])} answers, so a question with a red stop can be skipped: {skip}')


if __name__ == '__main__':
    want = sys.argv[1:]
    for f in sorted(glob.glob(os.path.join(ROOT, 'content/articles/*.json'))):
        s = os.path.basename(f)[:-5]
        if want and s not in want:
            continue
        a = json.load(open(f, encoding='utf-8'))
        for t in (a.get('tools') or {}).values():
            if t.get('type') == 'checker':
                run(s, t)
