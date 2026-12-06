# -*- coding: utf-8 -*-
"""
DO NOT re-run with --force after 2026-12-06: the article JSON files are now the source of truth
and have hand edits (new links, merged statuses). Without --force existing files are skipped.
One-time move of the legacy article sources into content/articles/*.json.

    python -I site_build/migrate.py

Sources: roundup_*_data.py (4 best pages), cat1-4_data.py (12 guides),
master_content_hub drafts (25 scheduled/published posts), and the live HTML
in git HEAD (product boxes and rail products of the 12 guides).
Claims of lab testing and a board-certified author are removed on the way
(see common.clean_html). Existing JSON files are not overwritten unless
--force is given, so hand edits survive.
"""
import json
import os
import re
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import (ROOT, ARTICLES_DIR, CATEGORIES, load_module, clean_html, clean_plain,  # noqa: E402
                    strip_tags, write_json, read_json, load_products)
from catalog import image_for  # noqa: E402

TODAY = '2026-12-06T09:00:00+00:00'

TITLES = {
    'best-electric-callus-removers': '8 Best Electric Callus Removers for Smooth Feet (2026): Ranked and Compared',
    'best-cracked-heel-creams-with-urea': '8 Best Cracked Heel Creams with Urea (2026): Ranked and Compared',
    'best-heated-foot-massagers-for-plantar-fasciitis': '7 Best Heated Foot Massagers for Plantar Fasciitis (2026): Ranked and Compared',
    'best-orthotic-insoles-for-flat-feet': '8 Best Orthotic Insoles for Flat Feet (2026): Ranked and Compared',
    'how-to-use-electric-callus-remover-safely': 'How to Use an Electric Callus Remover Safely: Step-by-Step Guide',
    'nano-glass-foot-file-vs-electric-callus-remover': 'Nano Glass Foot File vs Electric Callus Remover: Which Is Safer?',
    'why-do-foot-calluses-keep-coming-back': 'Why Do Foot Calluses Keep Coming Back? Causes and Fixes',
    'urea-cream-20-vs-40-percent-difference': 'Urea Cream 20% vs 40%: Differences, Uses and Safety',
    'how-to-heal-deep-cracked-heels-overnight': 'How to Heal Deep Cracked Heels Overnight: What Actually Works',
    'salicylic-acid-vs-lactic-acid-for-rough-feet': 'Salicylic Acid vs Lactic Acid for Rough Feet: Which to Use?',
    'how-often-should-you-use-a-foot-massager': 'How Often Should You Use a Foot Massager? Safe Session Limits',
    'shiatsu-vs-air-compression-foot-massager': 'Shiatsu vs Air Compression Foot Massager: Which Is Better?',
    'why-do-feet-burn-at-night-causes-and-relief': 'Why Do Feet Burn at Night? Causes and Fast Relief',
    'rigid-vs-soft-orthotic-insoles-plantar-fasciitis': 'Rigid vs Soft Orthotic Insoles for Plantar Fasciitis: Which to Choose?',
    'how-to-tell-if-you-have-flat-feet-or-high-arches': 'How to Tell if You Have Flat Feet or High Arches: 4 Home Tests',
    'signs-you-need-custom-orthotics-vs-otc-insoles': 'Signs You Need Custom Orthotics vs Over-the-Counter Insoles',
    'how-to-safely-remove-calluses-between-toes': 'How to Safely Remove Calluses Between Toes',
    'electric-foot-file-friction-burns-causes-and-immediate-treatment': 'Electric Foot File Friction Burns: Causes, Stages and First Aid',
    'how-to-clean-and-disinfect-electric-callus-remover-roller-heads': 'How to Clean and Disinfect Electric Callus Remover Roller Heads',
    'electric-callus-remover-vs-chemical-foot-peel': 'Electric Callus Remover vs Chemical Foot Peel: Which Is Better?',
    'ceramic-foot-file-vs-pumice-stone-vs-nano-glass': 'Ceramic Foot File vs Pumice Stone vs Nano Glass: Which Works Best?',
    'best-urea-cream-for-severe-cracked-heels-and-deep-bleeding-fissures': 'Best Urea Cream for Severe Cracked Heels and Bleeding Fissures: Buying Guide',
    'urea-cream-safe-for-open-fissures-or-bleeding-heel-cracks': 'Is Urea Cream Safe for Open Fissures or Bleeding Heel Cracks?',
    'cerave-sa-renewing-foot-cream-vs-ebanel-urea-40-plus': 'CeraVe SA Renewing Foot Cream vs Ebanel Urea 40 Plus: Which to Buy?',
    'petroleum-jelly-vs-medical-grade-urea-cream-for-heel-cracks': 'Petroleum Jelly vs Urea Cream for Heel Cracks: Which Heals Faster?',
    'best-organic-natural-foot-balm-without-synthetic-urea': 'Best Natural Foot Balm Without Synthetic Urea: Buying Guide',
    'why-do-feet-feel-itchy-or-hot-after-electric-foot-massage': 'Why Do Feet Feel Itchy or Hot After an Electric Foot Massage?',
    'best-quiet-foot-massager-machine-to-use-under-office-desk': 'Best Quiet Foot Massager to Use Under an Office Desk: Buying Guide',
    'homedics-air-pro-vs-tisscare-reflexology-massager': 'HoMedics Air Pro vs TISSCARE Reflexology Foot Massager: Which to Buy?',
    'best-deep-tissue-foot-massager-for-high-arches-and-heel-spurs': 'Best Deep Tissue Foot Massager for High Arches and Heel Spurs: Buying Guide',
    'how-many-minutes-per-day-should-you-use-a-shiatsu-foot-massager': 'How Many Minutes a Day Should You Use a Shiatsu Foot Massager?',
    'deep-heel-cup-benefits-for-heel-fat-pad-atrophy-and-plantar-fasciitis': 'Deep Heel Cup Benefits for Heel Fat Pad Atrophy and Plantar Fasciitis',
    'rigid-carbon-fiber-vs-semi-rigid-plastic-vs-soft-foam-orthotics': 'Rigid Carbon Fiber vs Semi-Rigid Plastic vs Soft Foam Orthotics',
    'best-3-4-length-orthotic-insoles-for-dress-shoes-and-tight-boots': 'Best 3/4 Length Orthotic Insoles for Dress Shoes and Tight Boots: Fit Guide',
    'cork-orthotics-vs-eva-foam-vs-polyurethane-insole-durability': 'Cork vs EVA Foam vs Polyurethane Insoles: Which Lasts Longest?',
    'dr-scholls-custom-fit-sizing-kiosk-vs-online-podiatrist-orthotics': "Dr. Scholl's Custom Fit Kiosk vs Online Custom Orthotics: Which Is Better?",
    'best-orthotic-insoles-for-severe-flat-feet-and-heavy-weight-support': 'Orthotic Insoles for Severe Flat Feet and Heavy Weight Support: Buying Guide',
    'heat-moldable-custom-insoles-at-home-vs-podiatrist-plaster-cast': 'Heat-Moldable Insoles at Home vs Plaster-Cast Custom Orthotics',
    'can-over-the-counter-insoles-cure-posterior-tibial-tendon-dysfunction': 'Can Over-the-Counter Insoles Fix Posterior Tibial Tendon Dysfunction?',
    'best-heated-foot-massager-for-severe-morning-plantar-fasciitis-pain': 'Heated Foot Massager for Morning Plantar Fasciitis Pain: Buying Guide',
    'can-pregnant-women-safely-use-heated-electric-foot-massagers': 'Can Pregnant Women Safely Use Heated Electric Foot Massagers?',
}

ROUNDUP_TOPIC = {
    'best-electric-callus-removers': ('electric callus removers', 'electric callus remover', 'Electric callus removers'),
    'best-cracked-heel-creams-with-urea': ('cracked heel creams with urea', 'cracked heel cream', 'Urea heel creams'),
    'best-heated-foot-massagers-for-plantar-fasciitis': ('heated foot massagers for plantar fasciitis', 'heated foot massager', 'Heated foot massagers'),
    'best-orthotic-insoles-for-flat-feet': ('orthotic insoles for flat feet', 'orthotic insole', 'Orthotic insoles'),
}

# cluster labels used by the topical map (content/topical_map.json)
CLUSTER = {
    'callus-removers-and-tools': 'callus-tools',
    'foot-creams-and-lotions': 'heel-creams',
    'foot-massagers-and-spas': 'foot-massagers',
    'orthotics-and-insoles': 'insoles',
}


def git_html(slug):
    try:
        return subprocess.run(['git', 'show', f'HEAD:{slug}/index.html'], cwd=ROOT, capture_output=True,
                              check=True).stdout.decode('utf-8')
    except subprocess.CalledProcessError:
        return ''


def asin_to_key(P):
    m = {p['asin']: k for k, p in P.items()}
    return m


def product_key(P, asin=None, img=None, name=None):
    by_asin = asin_to_key(P)
    if asin and asin in by_asin:
        return by_asin[asin]
    if img:
        stem = os.path.basename(img.split('?')[0])[:-5]
        if stem in P:
            return stem
    if name:
        k = image_for(name)
        if k in P:
            return k
    return None


def answer_html(text):
    text = clean_plain(strip_tags(text))
    parts = re.split(r'(?<=[.!?])\s+', text, maxsplit=1)
    if len(parts) == 2:
        return f'<p><strong>{parts[0]}</strong> {parts[1]}</p>'
    return f'<p><strong>{text}</strong></p>'


def takeaways_html(items):
    items = [clean_plain(strip_tags(t)) for t in items]
    items = [t for t in items if t]
    if not items:
        return ''
    lis = ''.join(f'<li>{t}</li>' for t in items)
    return f'<p class="bf-kt"><strong>Key takeaways</strong></p><ul>{lis}</ul>'


def table_html(t):
    if not t or not t.get('headers'):
        return ''
    th = ''.join(f'<th scope="col">{h}</th>' for h in t['headers'])
    trs = ''.join('<tr>' + ''.join(f'<td>{c}</td>' for c in row) + '</tr>' for row in t.get('rows', []))
    return f'<div class="bf-table"><table><thead><tr>{th}</tr></thead><tbody>{trs}</tbody></table></div>'


def sec_title(t):
    t = re.sub(r'^\s*\d+\.\s*', '', strip_tags(t))
    return t


def clean_section(h):
    h = clean_html(h)
    # drop legacy inline styles/classes that clash with the new layout
    h = re.sub(r'\sstyle="[^"]*"', '', h)
    return h


def fix_links(h):
    # legacy links to amazon must carry sponsored rel
    def f(m):
        tag = m.group(0)
        if 'amazon.com' in tag and 'sponsored' not in tag:
            tag = re.sub(r'\srel="[^"]*"', '', tag)
            tag = tag[:-1] + ' rel="nofollow sponsored noopener" target="_blank">'
        return tag
    return re.sub(r'<a\b[^>]*>', f, h)


OVERVIEW_H2 = {
    'best-electric-callus-removers': 'How does an electric callus remover work?',
    'best-cracked-heel-creams-with-urea': 'Why do heels crack, and how does urea help?',
    'best-heated-foot-massagers-for-plantar-fasciitis': 'How can a heated foot massager help plantar fasciitis?',
    'best-orthotic-insoles-for-flat-feet': 'How do orthotic insoles support flat feet?',
}


# ---------------------------------------------------------------------------
def migrate_roundup(fn, P):
    D = load_module(os.path.join(ROOT, fn)).DATA
    slug = D['slug']
    topic, single, short = ROUNDUP_TOPIC[slug]
    picks = []
    for p in D['products']:
        k = product_key(P, p['asin'], name=p['name'])
        picks.append({'product': k})
    pd = [P[x['product']] for x in picks]
    link = lambda p: f'<a href="https://www.amazon.com/dp/{p["asin"]}?tag=beautyfeetnow-20" target="_blank" rel="nofollow sponsored noopener">{p["short"]}</a>'
    intro = (f'<p>The best {topic} include the {link(pd[0])} for {pd[0]["best_for"]}, the {link(pd[1])} for '
             f'{pd[1]["best_for"]}, and the {link(pd[2])} for {pd[2]["best_for"]}.</p>')
    qa = clean_plain(strip_tags(D.get('quickAnswer', '')))
    if qa:
        intro += f'<p>{qa}</p>'
    lead = (f'<p>The <strong>{pd[0]["short"]}</strong> leads this group for {pd[0]["best_for"]}. Other picks suit '
            f'priorities such as {pd[1]["best_for"]}, {pd[2]["best_for"]} or {pd[3]["best_for"]}.</p>')
    labels = [s[0].lower() for s in pd[0]['specs']]
    chose = (f'<h2>How we chose {topic}</h2>'
             f'<p>We compared {", ".join(labels[:-1])} and {labels[-1]} as listed by each maker. We also considered '
             f'whether the described features fit common needs such as {pd[0]["best_for"]}, {pd[1]["best_for"]} and {pd[5]["best_for"]}.</p>'
             f'<p>A higher score reflects a closer match to the search for {topic}, based on those features. Our score '
             f'weighs specs and features against what you are shopping for.</p>')
    guide = clean_section(D.get('buyingGuideHtml', ''))
    guide = re.sub(r'<h2[^>]*>[\s\S]*?</h2>', f'<h2>What should you compare in {"an" if single[0] in "aeiou" else "a"} {single}?</h2>', guide, count=1)
    overview = clean_section(D.get('overviewHtml', ''))
    if slug in OVERVIEW_H2:
        overview = re.sub(r'<h2[^>]*>[\s\S]*?</h2>', f'<h2>{OVERVIEW_H2[slug]}</h2>', overview, count=1)
    verdict = clean_section(D.get('verdictHtml', ''))
    verdict = re.sub(r'<h2[^>]*>[\s\S]*?</h2>', f'<h2>Which {single} should you choose?</h2>', verdict, count=1)
    body = fix_links('\n'.join([chose, guide, overview, verdict]))
    faqs = [{'q': q, 'a': clean_plain(a)} for q, a in D.get('faqs', [])]
    return {
        'slug': slug, 'type': 'best', 'status': 'published',
        'title': TITLES[slug], 'card_title': TITLES[slug].split(' (')[0],
        'meta_description': clean_plain(D['metaDescription']).replace('Evaluated by board-certified podiatrists for', 'Compared by'),
        'category': D['categorySlug'], 'cluster': CLUSTER[D['categorySlug']], 'role': 'money',
        'topic': topic,
        'date_published': D['date'], 'date_modified': TODAY,
        'intro': fix_links(intro),
        'picks_heading': f'Which {topic} stand out for different needs?',
        'picks_lead': lead,
        'picks': picks,
        'body': body,
        'faqs': faqs,
    }


def migrate_guide(a, P):
    slug = a['slug']
    old = git_html(slug)
    # products from the live page: in-text boxes first, then the rail
    keys = []
    for m in re.finditer(r'amazon\.com/dp/([A-Z0-9]{10})', old):
        k = product_key(P, m.group(1))
        if k and k not in keys:
            keys.append(k)
    for m in re.finditer(r'/assets/images/products/([a-z0-9\-]+)\.webp', old):
        if m.group(1) in P and m.group(1) not in keys:
            keys.append(m.group(1))
    figures = {}
    for n in ('1', '2'):
        im = a.get(f'image{n}')
        if im and os.path.exists(os.path.join(ROOT, 'assets', 'images', im['file'])):
            figures[f'photo{n}'] = {'src': f'/assets/images/{im["file"]}', 'alt': im['alt'], 'caption': clean_plain(im.get('caption', '')),
                                    'kind': 'photo', 'w': 1200, 'h': 800}
        dg = f'/assets/images/diagrams/{slug}-diagram{n}.webp'
        if os.path.exists(os.path.join(ROOT, dg.lstrip('/'))):
            cap = (a.get(f'diagram{n}') or {}).get('caption', '')
            cap = re.sub(r'^(Vector )?Diagram \d+:\s*', '', cap)
            figures[f'diagram{n}'] = {'src': dg, 'alt': cap or a['title'], 'caption': cap, 'kind': 'diagram', 'w': 1600, 'h': 900}
    secs = a['sections']
    out = []
    box_after = {1: 0, 3: 1, 6: 2}  # section index -> product index
    for i, s in enumerate(secs):
        out.append(f'<h2 id="{s.get("id") or ""}">{sec_title(s["title"])}</h2>' if s.get('id') else f'<h2>{sec_title(s["title"])}</h2>')
        out.append(clean_section(s['content']))
        if 'video' in (s.get('id') or '') and a.get('videoId'):
            out.append(f'<div class="bf-video"><iframe src="https://www.youtube-nocookie.com/embed/{a["videoId"]}" title="{a.get("videoTitle", "Video")}" loading="lazy" allow="accelerometer; encrypted-media; gyroscope; picture-in-picture" allowfullscreen></iframe></div>')
        if i == 0 and 'photo1' in figures:
            out.append('{{figure:photo1}}')
        if i == 1 and 'diagram1' in figures:
            out.append('{{figure:diagram1}}')
        if i == 3 and a.get('table'):
            out.append(table_html(a['table']))
        if i == 4 and 'photo2' in figures:
            out.append('{{figure:photo2}}')
        if i == 5 and 'diagram2' in figures:
            out.append('{{figure:diagram2}}')
        if i in box_after and box_after[i] < len(keys):
            out.append('{{product:%s}}' % keys[box_after[i]])
    body = fix_links('\n'.join(out))
    return {
        'slug': slug, 'type': 'info', 'status': 'published',
        'title': TITLES[slug], 'card_title': TITLES[slug].split(':')[0],
        'meta_description': clean_plain(a['metaDescription']).replace('podiatric ', '').replace('Podiatrist ', ''),
        'category': a['categorySlug'], 'cluster': CLUSTER[a['categorySlug']], 'role': 'support',
        'kicker': 'Guide',
        'date_published': a['date'], 'date_modified': TODAY,
        'answer': answer_html(a['directAnswer']),
        'intro': takeaways_html(a.get('takeaways', [])),
        'body': body,
        'figures': figures,
        'rail': keys,
        'faqs': [{'q': f['q'], 'a': clean_plain(f['a'])} for f in a.get('faqs', []) if clean_plain(f['a'])],
        'sources': [s for s in a.get('sources', []) if s.get('url') and not s['url'].rstrip('/').endswith(('pubmed.ncbi.nlm.nih.gov', 'ncbi.nlm.nih.gov'))],
    }


def migrate_draft(slug, d, item, P):
    pb = d.get('pbox') or {}
    k = product_key(P, None, pb.get('img'), pb.get('name'))
    keys = [k] if k else []
    out = []
    for i, s in enumerate(d.get('sections', [])):
        out.append(f'<h2>{sec_title(s["title"])}</h2>')
        out.append(clean_section(s['content']))
        if i == 1 and d.get('table'):
            out.append(table_html(d['table']))
        if i == 2 and keys:
            text = clean_plain(strip_tags(pb.get('why', ''))) or None
            out.append('{{product:%s%s}}' % (keys[0], ('|' + text) if text else ''))
    status = item['status'] if item else 'scheduled'
    pub = (item or {}).get('published_at_utc') or (item or {}).get('scheduled_publish_utc') or TODAY
    pub = pub.replace('Z', '+00:00')
    cat = (item or {}).get('category_slug') or d.get('category_slug')
    return {
        'slug': slug, 'type': 'info', 'status': 'published' if status == 'published' else 'scheduled',
        'title': TITLES.get(slug, d.get('title')), 'card_title': TITLES.get(slug, d.get('title')).split(':')[0],
        'meta_description': clean_plain(strip_tags(d.get('direct_answer', '')))[:155].rsplit(' ', 1)[0].rstrip(',.;') + '.',
        'category': cat, 'cluster': CLUSTER[cat], 'role': 'support',
        'kicker': 'Buying guide' if slug.startswith('best-') else 'Guide',
        'date_published': pub, 'date_modified': pub if status != 'published' else TODAY,
        'answer': answer_html(d.get('direct_answer', '')),
        'intro': takeaways_html(d.get('takeaways', [])),
        'body': fix_links('\n'.join(out)),
        'figures': {},
        'rail': keys,
        'faqs': [{'q': f['q'], 'a': clean_plain(f['a'])} for f in d.get('faqs', []) if clean_plain(f['a'])],
        'sources': [],
    }


def main(force=False):
    P = load_products()
    os.makedirs(ARTICLES_DIR, exist_ok=True)
    made = []

    def save(a):
        path = os.path.join(ARTICLES_DIR, a['slug'] + '.json')
        if os.path.exists(path) and not force:
            return
        write_json(path, a)
        made.append(a['slug'])

    for fn in ('roundup_callus_data.py', 'roundup_creams_data.py', 'roundup_massagers_data.py', 'roundup_orthotics_data.py'):
        save(migrate_roundup(fn, P))
    for fn in ('cat1_data.py', 'cat2_data.py', 'cat3_data.py', 'cat4_data.py'):
        for a in load_module(os.path.join(ROOT, fn)).ARTICLES:
            save(migrate_guide(a, P))
    sys.path.insert(0, ROOT)
    import master_content_hub as mh
    manifest = {i['slug']: i for i in read_json(os.path.join(ROOT, 'schedule_manifest.json'))}
    for slug, d in mh.get_all_drafts().items():
        save(migrate_draft(slug, d, manifest.get(slug), P))
    print(f'wrote {len(made)} article files')


if __name__ == '__main__':
    main('--force' in sys.argv)
