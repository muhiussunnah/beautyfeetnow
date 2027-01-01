# -*- coding: utf-8 -*-
"""Put finished pages of a plan file on the publishing schedule.
usage: python -I site_build/schedule_batch.py <slug> [<slug> ...]      (slugs must be in content/graphics/plan-60.json)
For each slug: sets the topic thumbnail, then adds the schedule_manifest.json entry (status scheduled). Renders nothing."""
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
J = lambda *p: os.path.join(ROOT, *p)
plan = {x['slug']: x for x in json.load(open(J('content/graphics/plan-60.json'), encoding='utf-8'))}
man = json.load(open(J('schedule_manifest.json'), encoding='utf-8'))
have = {m['slug'] for m in man}
nid = max(m['id'] for m in man) + 1
KIND = {'datatable': 'data'}
# beside these topics the sidebar lists our other tools, never default products (a massager beside a possible clot, a 40% urea cream beside diabetes)
NO_DEFAULT = {'compression', 'circulation', 'toenails', 'skin-conditions', 'foot-injuries', 'gout'}
NO_DEFAULT_SLUGS = {'diabetic-foot-cream', 'diabetic-shoes-medicare', 'foot-nerves', 'sudden-foot-pain-no-injury', 'podiatrist-for-foot-pain', 'foot-dermatome-map', 'toe-walking', 'pigeon-toed'}
for s in sorted(sys.argv[1:], key=lambda s: plan[s]['slot']):
    q = plan[s]
    f = J('content/articles', s + '.json')
    a = json.load(open(f, encoding='utf-8'))
    if a['status'] != 'scheduled' or a['date_published'] != q['slot']:
        sys.exit(f'{s}: status or slot is wrong, nothing written')
    th = f'/assets/images/thumbs/{q["cluster"]}.webp'
    if not os.path.exists(J(th.lstrip('/'))):
        sys.exit(f'{s}: no thumbnail for cluster {q["cluster"]}')
    tools_rail = q['cluster'] in NO_DEFAULT or s in NO_DEFAULT_SLUGS
    if a.get('thumb') != th or (tools_rail and a.get('rail_default') != 'tools'):
        a['thumb'] = th
        if tools_rail:
            a['rail_default'] = 'tools'
        with open(f, 'w', encoding='utf-8', newline='\n') as fh:
            json.dump(a, fh, indent=1, ensure_ascii=False)
            fh.write('\n')
    if s in have:
        print('already scheduled', s)
        continue
    man.append({'id': nid, 'keyword': q['keyword'], 'title': a['title'], 'slug': s, 'category_slug': q['category'],
                'macro_context': f'{a["kicker"]} for the {q["cluster"]} cluster (non-commodity page)',
                'archetype': KIND.get(q['tool'], 'tool'),
                'scheduled_publish_utc': q['slot'].replace('+00:00', 'Z'), 'status': 'scheduled'})
    have.add(s)
    print('scheduled', nid, s, q['slot'])
    nid += 1
with open(J('schedule_manifest.json'), 'w', encoding='utf-8', newline='\n') as fh:
    json.dump(man, fh, indent=2, ensure_ascii=False)
