# -*- coding: utf-8 -*-
"""Renders article pages from content/articles/<slug>.json.

    python -I site_build/render.py            render every article
    python -I site_build/render.py SLUG ...   render the given slugs

Layout (same pattern as seniorlearningnetwork.com roundups):
  left column  : sticky "On this page" table of contents + earning note
  middle       : the article card
  right column : sticky "Our top picks" (best pages) or "Products in this guide"
Best pages: intro with links to picks 1-3, "Our picks at a glance" (top 3 cards +
rows), numbered pick cards with score, spec chips, pros and cons, comparison
table, buying guide, verdict, top 3 again, FAQ, about box, how we picked.
Info pages: answer box, intro, product boxes placed in the text, diagram,
infographic, FAQ, sources.

Body markers:  {{product:key}}  {{product:key|text}}  {{figure:name}}  {{top3}}
               {{link:slug|anchor}}  (a link once the target page is live, plain text before)
               {{shop}}  (product types with an Amazon search link, from a["shop"]; see TOOLKIT.md)
Interactive tools: "centerpiece": name + "tools": {name: {...}}, see site_build/tools.py
"""
import html as html_lib
import datetime
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import (ROOT, SITE_URL, BRAND, CATEGORIES, esc, strip_tags, slugify,  # noqa: E402
                    amazon_url, load_products, load_articles)
import tools as site_tools  # noqa: E402

CSS_VERSION = '9'
REL = 'nofollow sponsored noopener'


def fmt_date(iso):
    d = datetime.datetime.fromisoformat(iso.replace('Z', '+00:00'))
    return f'{d.strftime("%B")} {d.day}, {d.year}'


def amz(p, cls='', text=None, label=None):
    t = esc(text if text is not None else p['short'])
    lab = f' aria-label="{esc(label)}"' if label else ''
    c = f' class="{cls}"' if cls else ''
    return f'<a{c} href="{amazon_url(p["asin"])}" target="_blank" rel="{REL}"{lab}>{t}</a>'


def img(p, w, h, cls='', lazy=True):
    load = ' loading="lazy" decoding="async"' if lazy else ' decoding="async"'
    c = f' class="{cls}"' if cls else ''
    return f'<img{c} src="{esc(p["img"])}" alt="{esc(p["name"])}" width="{w}" height="{h}"{load}>'


# ---------------------------------------------------------------------------
# Page frame
# ---------------------------------------------------------------------------
HEAD_SCRIPTS = """<!-- Google tag (gtag.js) -->
<script async src="https://www.googletagmanager.com/gtag/js?id=GTM-WM5WJX4Z"></script>
<script>
  window.dataLayer = window.dataLayer || [];
  function gtag(){dataLayer.push(arguments);}
  gtag('js', new Date());

  gtag('config', 'GTM-WM5WJX4Z');
  gtag('config', 'G-P46YK8P571');
</script>
<!-- Ahrefs Web Analytics -->
<script src="https://analytics.ahrefs.com/analytics.js" data-key="FwihcJlqbrwNHm4MgpI/GA" async></script>"""

HEADER = """<header class="site-header">
  <div class="wrap">
    <a class="logo" href="/" aria-label="Beauty Feet Now">
      <picture>
        <source srcset="/assets/logo.webp" type="image/webp">
        <img src="/assets/logo.png" alt="Beauty Feet Now" width="220" height="33">
      </picture>
    </a>
    <button class="nav-toggle" id="navToggle" aria-label="Toggle Navigation" aria-expanded="false">
      <span class="bar"></span><span class="bar"></span><span class="bar"></span>
    </button>
    <nav class="nav" aria-label="Main">
      <a href="/">Home</a>
      <a href="/callus-removers-and-tools/"{a1}>Callus Removers</a>
      <a href="/foot-creams-and-lotions/"{a2}>Creams &amp; Lotions</a>
      <a href="/foot-massagers-and-spas/"{a3}>Massagers &amp; Spas</a>
      <a href="/orthotics-and-insoles/"{a4}>Orthotics &amp; Insoles</a>
    </nav>
  </div>
</header>"""

FOOTER = """<footer class="site-footer">
  <div class="wrap">
    <div class="footer-grid">
      <div class="footer-col">
        <a class="footer-logo" href="/" aria-label="Beauty Feet Now">
          <picture>
            <source srcset="/assets/logo.webp" type="image/webp">
            <img src="/assets/logo.png" alt="Beauty Feet Now" width="220" height="33" loading="lazy">
          </picture>
        </a>
        <p>Practical guides to calluses, cracked heels, foot massagers and insoles. We compare maker specs, Amazon listing details and published foot-care guidance so you can choose with confidence.</p>
      </div>
      <div class="footer-col">
        <div class="footer-head">Guides</div>
        <ul class="footer-links">
          <li><a href="/callus-removers-and-tools/">Callus Removers</a></li>
          <li><a href="/foot-creams-and-lotions/">Creams &amp; Lotions</a></li>
          <li><a href="/foot-massagers-and-spas/">Massagers &amp; Spas</a></li>
          <li><a href="/orthotics-and-insoles/">Orthotics &amp; Insoles</a></li>
          <li><a href="/how-we-test/">How We Research</a></li>
        </ul>
      </div>
      <div class="footer-col">
        <div class="footer-head">About</div>
        <ul class="footer-links">
          <li><a href="/about-us/">About Us</a></li>
          <li><a href="/contact/">Contact Us</a></li>
          <li><a href="/editorial-policy/">Editorial Policy</a></li>
          <li><a href="/privacy-policy/">Privacy Policy</a></li>
          <li><a href="/terms-of-service/">Terms of Service</a></li>
          <li><a href="/affiliate-disclosure/">Affiliate Disclosure</a></li>
        </ul>
      </div>
    </div>
    <div class="footer-bottom">
      <p>&copy; 2026 Beauty Feet Now. Beauty Feet Now is a participant in the Amazon Services LLC Associates Program, an affiliate advertising program designed to provide a means for sites to earn advertising fees by advertising and linking to Amazon.com.</p>
      <p class="footer-medical-note">Foot-care information on this site is general education. It does not replace advice from a podiatrist or doctor, especially if you have diabetes, poor circulation or numb feet.</p>
    </div>
  </div>
</footer>"""

SCRIPT = """<script>
document.getElementById('navToggle').addEventListener('click', function() {
  var nav = document.querySelector('.site-header .nav');
  var isOpen = nav.classList.toggle('nav-open');
  this.setAttribute('aria-expanded', isOpen);
});
(function(){
  var links = document.querySelectorAll('.bf-toc a');
  if (!links.length) return;
  var hs = [];
  links.forEach(function(a){ var h = document.getElementById(a.getAttribute('href').slice(1)); if (h) hs.push([h, a]); });
  var tick = false;
  function upd(){
    tick = false; var cur = null;
    for (var i = 0; i < hs.length; i++) { if (hs[i][0].getBoundingClientRect().top < 140) cur = hs[i][1]; else break; }
    links.forEach(function(a){ a.classList.toggle('on', a === cur); });
  }
  window.addEventListener('scroll', function(){ if (!tick) { tick = true; requestAnimationFrame(upd); } }, {passive: true});
  upd();
})();
(function(){
  var bar = document.querySelector('.bf-mbar'); if (!bar) return;
  var shown = false;
  window.addEventListener('scroll', function(){
    var s = window.scrollY > 700;
    if (s !== shown) { shown = s; bar.classList.toggle('show', s); }
  }, {passive: true});
})();
</script>"""


def head(a, title_tag, canonical, og_image, ld):
    desc = esc(a['meta_description'])
    return f"""<!doctype html>
<html lang="en-US">
<head>
{HEAD_SCRIPTS}
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="yandex-verification" content="e4afa2ce4345655a">
<title>{esc(title_tag)}</title>
<meta name="description" content="{desc}">
<link rel="canonical" href="{canonical}">
<meta name="robots" content="{'noindex, follow' if a.get('noindex') else 'index, follow, max-image-preview:large, max-snippet:-1, max-video-preview:-1'}">
<meta property="og:locale" content="en_US">
<meta property="og:site_name" content="{BRAND}">
<meta property="og:type" content="article">
<meta property="og:title" content="{esc(a['title'])}">
<meta property="og:description" content="{desc}">
<meta property="og:url" content="{canonical}">
<meta property="og:image" content="{og_image}">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#1C4E43">
<meta property="article:published_time" content="{a['date_published']}">
<meta property="article:modified_time" content="{a['date_modified']}">
<meta property="article:section" content="{esc(CATEGORIES[a['category']])}">
<link rel="stylesheet" href="/assets/style.css">
<link rel="stylesheet" href="/assets/bf.css?v={CSS_VERSION}">
<link rel="icon" href="/favicon.ico" sizes="any">
<link rel="icon" type="image/png" sizes="32x32" href="/assets/images/favicon-32x32.png">
<link rel="apple-touch-icon" sizes="180x180" href="/assets/images/apple-touch-icon.png">
<link rel="alternate" type="application/rss+xml" title="{BRAND}" href="{SITE_URL}/feed.xml">
{ld}
</head>"""


# ---------------------------------------------------------------------------
# Components
# ---------------------------------------------------------------------------
def pick_data(pk, P):
    p = dict(P[pk['product']])
    for k in ('best_for', 'score', 'chips', 'blurb', 'pros', 'cons', 'short', 'name'):
        if pk.get(k):
            p[k] = pk[k]
    return p


def glance(picks, P, heading='Our picks at a glance', top_only=False, hid='picks'):
    top = picks[:3]
    out = [f'<div class="bf-glance" id="{hid}">', f'<p class="bf-glance-h">{esc(heading)}</p>', '<div class="bf-g-top">']
    for i, pk in enumerate(top, 1):
        p = pick_data(pk, P)
        out.append(f"""<div class="bf-g-card{' first' if i == 1 else ''}">
  <span class="bf-num">{i}</span>
  <a class="bf-g-img" href="{amazon_url(p['asin'])}" target="_blank" rel="{REL}" tabindex="-1" aria-hidden="true">{img(p, 150, 150)}</a>
  <span class="bf-label">Best for {esc(p['best_for'])}</span>
  {amz(p, 'bf-g-name')}
  <span class="bf-g-score"><b>{p['score']:.1f}</b>/10 our score</span>
  {amz(p, 'bf-btn', 'See it on Amazon', f"See {p['short']} on Amazon")}
</div>""")
    out.append('</div>')
    if not top_only and len(picks) > 3:
        out.append('<ol class="bf-g-rows" start="4">')
        for i, pk in enumerate(picks[3:], 4):
            p = pick_data(pk, P)
            out.append(f"""<li><span class="bf-num sm">{i}</span>
  <a class="bf-r-img" href="{amazon_url(p['asin'])}" target="_blank" rel="{REL}" tabindex="-1" aria-hidden="true">{img(p, 44, 44)}</a>
  <span class="bf-r-txt">{amz(p, 'bf-r-name')}<small>Best for {esc(p['best_for'])}</small></span>
  {amz(p, 'bf-check-link', 'Check it', f"Check {p['short']} on Amazon")}</li>""")
        out.append('</ol>')
    out.append('</div>')
    return '\n'.join(out)


def pick_card(i, pk, P):
    p = pick_data(pk, P)
    chips = ''.join(f'<li>{esc(c)}</li>' for c in p.get('chips', [])[:4])
    pros = ''.join(f'<li>{esc(x)}</li>' for x in p.get('pros', [])[:3])
    cons = ''.join(f'<li>{esc(x)}</li>' for x in p.get('cons', [])[:2])
    pc = ''
    if pros or cons:
        pc = f"""<div class="bf-pc">
    <div><p class="bf-pro">Pros</p><ul>{pros}</ul></div>
    <div><p class="bf-con">Cons</p><ul>{cons}</ul></div>
  </div>"""
    bf = p['best_for']
    return f"""<section class="bf-pick" id="pick-{i}">
  <h3 class="bf-pick-h"><span class="bf-num">{i}</span><span>{esc(p['short'])}: Best for {esc(bf)}</span></h3>
  <div class="bf-pick-body">
    <a class="bf-pick-img" href="{amazon_url(p['asin'])}" target="_blank" rel="{REL}" tabindex="-1" aria-hidden="true">{img(p, 220, 220)}</a>
    <div class="bf-pick-info">
      <div class="bf-score"><span class="bf-score-b">{p['score']:.1f}<small>/10</small></span> Our score</div>
      <ul class="bf-chips">{chips}</ul>
      <p>{p.get('blurb', '')}</p>
      {amz(p, 'bf-btn', 'See it on Amazon', f"See {p['short']} on Amazon")}
    </div>
  </div>
  {pc}
</section>"""


def compare_table(picks, P, cols=None):
    first = pick_data(picks[0], P)
    labels = cols or [s[0] for s in first.get('specs', [])][:3]
    head_cells = ''.join(f'<th scope="col">{esc(l)}</th>' for l in labels)
    rows = []
    for pk in picks:
        p = pick_data(pk, P)
        spec = {s[0]: s[1] for s in p.get('specs', [])}
        cells = ''.join(f'<td>{esc(spec.get(l, "—"))}</td>' for l in labels)
        rows.append(f'<tr><td>{amz(p)}</td><td>{esc(p["best_for"])}</td>{cells}<td>{p["score"]:.1f}</td></tr>')
    return f"""<div class="bf-table bf-compare"><table>
<thead><tr><th scope="col">Product</th><th scope="col">Best for</th>{head_cells}<th scope="col">Our score</th></tr></thead>
<tbody>
{chr(10).join(rows)}
</tbody></table></div>"""


def product_box(key, P, text=None):
    p = P[key]
    t = text or p.get('blurb', '')
    return f"""<aside class="bf-pbox" aria-label="{esc(p['short'])}">
  <a class="bf-pbox-img" href="{amazon_url(p['asin'])}" target="_blank" rel="{REL}" tabindex="-1" aria-hidden="true">{img(p, 120, 120)}</a>
  <div class="bf-pbox-body">
    <p class="bf-pbox-name">{amz(p, '', p['short'])}</p>
    <p>{t}</p>
    {amz(p, 'bf-btn', 'See it on Amazon', f"See {p['short']} on Amazon")}
  </div>
</aside>"""


def figure(f):
    kind = f.get('kind', 'diagram')
    cap = f'<figcaption>{f["caption"]}</figcaption>' if f.get('caption') else ''
    w = f.get('w', 1600)
    h = f.get('h', 900)
    return f"""<figure class="bf-fig bf-fig-{kind}">
  <img src="{esc(f['src'])}" alt="{esc(f['alt'])}" width="{w}" height="{h}" loading="lazy" decoding="async">
  {cap}
</figure>"""


def faq_block(faqs):
    items = '\n'.join(
        f'<div class="bf-faq">\n<h3>{esc(f["q"])}</h3>\n<p>{f["a"]}</p>\n</div>'
        for f in faqs)
    return f'<h2 id="faq" class="bf-notoc">Frequently asked questions</h2>\n<div class="bf-faqs">\n{items}\n</div>'


def sources_block(sources):
    if not sources:
        return ''
    lis = ''.join(f'<li><a href="{esc(s["url"])}" target="_blank" rel="noopener">{esc(s["title"])}</a></li>' for s in sources)
    return f'<div class="bf-sources"><p class="bf-sources-h">Sources</p><ol>{lis}</ol></div>'


def tool_rail(a, A):
    """Other live tool pages, same cluster first. Used where a product list would be wrong beside the topic."""
    live = [x for x in A.values() if x.get('status') == 'published' and x.get('centerpiece') and x['slug'] != a['slug']]
    live.sort(key=lambda x: (x.get('cluster') != a.get('cluster'), x['category'] != a['category'], x['slug'] not in ('foot-pain-diagram', 'foot-type'), x['slug']))
    if not live:
        return ''
    lis = ''.join(f'<li><a href="/{x["slug"]}/">{esc(x["title"].split(":")[0])}</a></li>' for x in live[:5])
    return f'<div class="bf-rail bf-rail-2"><p class="bf-rail-h">Free foot tools</p><ul class="bf-rail-t">{lis}</ul></div>'


def rail(a, P, picks, A=None):
    if a['type'] == 'best' and picks:
        lis = []
        for i, pk in enumerate(picks[:7], 1):
            p = pick_data(pk, P)
            lis.append(f"""<li><span class="bf-num xs">{i}</span>
  <a class="bf-rail-img" href="{amazon_url(p['asin'])}" target="_blank" rel="{REL}" tabindex="-1" aria-hidden="true">{img(p, 52, 52)}</a>
  <div>{amz(p, 'bf-rail-name')}<span class="bf-rail-score"><b>{p['score']:.1f}</b>/10 our score</span>
  {amz(p, 'bf-check', 'Check it', f"Check {p['short']} on Amazon")}</div></li>""")
        more = f'<a class="bf-rail-more" href="#picks">See all {len(picks)} picks</a>' if len(picks) > 7 or True else ''
        return f'<div class="bf-rail"><p class="bf-rail-h">Our top picks</p><ol>{"".join(lis)}</ol>{more}</div>'
    keys = a.get('rail') or []

    def li(p, score=False):
        sc = f'<span class="bf-rail-score"><b>{p["score"]:.1f}</b>/10 our score</span>' if score else ''
        return f"""<li><a class="bf-rail-img" href="{amazon_url(p['asin'])}" target="_blank" rel="{REL}" tabindex="-1" aria-hidden="true">{img(p, 52, 52)}</a>
  <div>{amz(p, 'bf-rail-name')}{sc}{amz(p, 'bf-check', 'Check it', f"Check {p['short']} on Amazon")}</div></li>"""
    out = ''
    if keys:
        out += f'<div class="bf-rail"><p class="bf-rail-h">Products in this guide</p><ol>{"".join(li(P[k]) for k in keys[:6])}</ol></div>'
    if a.get('rail_default') == 'tools':      # medical topics: no default product list beside them
        return out + tool_rail(a, A or {})
    # top-rated products of the same category (from its roundup), not already listed
    more = [p for p in sorted(P.values(), key=lambda p: -p['score'])
            if p['category'] == a['category'] and p['key'] not in keys][:max(0, 4 - min(len(keys), 2))]
    if more:
        hub = {'callus-removers-and-tools': 'callus removers', 'foot-creams-and-lotions': 'foot creams',
               'foot-massagers-and-spas': 'foot massagers', 'orthotics-and-insoles': 'insoles'}[a['category']]
        out += (f'<div class="bf-rail bf-rail-2"><p class="bf-rail-h">Top-rated {hub}</p>'
                f'<ol>{"".join(li(p, True) for p in more)}</ol></div>')
    return out


def mobile_bar(a, P, picks):
    if a['type'] == 'best' and picks:
        p = pick_data(picks[0], P)
        lead = 'Our top pick'
    elif a.get('rail'):
        p = P[a['rail'][0]]
        lead = 'In this guide'
    else:
        return ''
    return f"""<div class="bf-mbar" aria-hidden="true">
  {img(p, 40, 40)}
  <span class="bf-mbar-t"><small>{lead}</small>{esc(p['short'])}</span>
  <a class="bf-btn" href="{amazon_url(p['asin'])}" target="_blank" rel="{REL}" tabindex="-1">See it on Amazon</a>
</div>"""


def related_block(a, A, P):
    live = lambda s: A[s].get('status', 'published') == 'published' and not A[s].get('noindex')
    slugs = [s for s in a.get('related', []) if s in A and s != a['slug'] and live(s)]
    same = [s for s, x in A.items() if s != a['slug'] and x['category'] == a['category'] and s not in slugs and live(s)]
    # same cluster first
    same.sort(key=lambda s: (A[s].get('cluster') != a.get('cluster'), A[s]['type'] != 'best', s))
    slugs = (slugs + same)[:4]
    if not slugs:
        return ''
    cards = []
    for s in slugs:
        x = A[s]
        pic = thumb_for(x, P)
        cards.append(f"""<a class="bf-rel" href="/{s}/">
  <img src="{esc(pic)}" alt="" width="64" height="64" loading="lazy" decoding="async">
  <span><small>{esc(CATEGORIES[x['category']])}</small><b>{esc(x.get('card_title') or x['title'])}</b></span>
</a>""")
    return f'<section class="bf-related"><h2 class="bf-notoc">Related guides</h2><div class="bf-rel-grid">{"".join(cards)}</div></section>'


def thumb_for(x, P):
    if x.get('thumb'):
        return x['thumb']
    if x['type'] == 'best' and x.get('picks'):
        return P[x['picks'][0]['product']]['img']
    if x.get('rail'):
        return P[x['rail'][0]]['img']
    return '/assets/images/apple-touch-icon.png'


# ---------------------------------------------------------------------------
# Body assembly
# ---------------------------------------------------------------------------
def expand_markers(h, a, P, picks):
    def prod(m):
        key = m.group(1).strip()
        text = m.group(2)
        if key not in P:
            raise KeyError(f'{a["slug"]}: unknown product {key}')
        return product_box(key, P, text.strip() if text else None)

    h = re.sub(r'(?:<p>\s*)?\{\{product:([a-z0-9\-]+)(?:\|([\s\S]*?))?\}\}(?:\s*</p>)?', prod, h)

    def fig(m):
        name = m.group(1)
        f = (a.get('figures') or {}).get(name)
        if not f:
            raise KeyError(f'{a["slug"]}: unknown figure {name}')
        return figure(f)

    h = re.sub(r'(?:<p>\s*)?\{\{figure:([a-z0-9\-_]+)\}\}(?:\s*</p>)?', fig, h)
    h = re.sub(r'(?:<p>\s*)?\{\{shop\}\}(?:\s*</p>)?', lambda m: site_tools.shop_box(a), h)
    if picks:
        h = re.sub(r'(?:<p>\s*)?\{\{top3\}\}(?:\s*</p>)?', lambda m: glance(picks, P, 'Our top 3 picks at a glance', True, 'top3'), h)
    return h


LINK_RE = re.compile(r'\{\{link:([a-z0-9\-]+)\|([^}]*)\}\}')


_PLANNED = None


def planned_slugs():
    """Slugs from content/graphics/plan-*.json: pages still being written may already be linked."""
    global _PLANNED
    if _PLANNED is None:
        import glob
        _PLANNED = set()
        for f in glob.glob(os.path.join(ROOT, 'content', 'graphics', 'plan-*.json')):
            with open(f, encoding='utf-8') as fh:
                _PLANNED |= {x['slug'] for x in json.load(fh)}
    return _PLANNED


def expand_links(h, A, slug):
    """{{link:target|anchor}} -> <a> when the target is live, else the bare anchor (it switches on
    by itself when the publisher re-renders pages after the target goes live)."""
    def f(m):
        t, text = m.group(1), m.group(2)
        if t not in A:
            if t in planned_slugs():
                return text
            raise KeyError(f'{slug}: link to unknown article {t}')
        x = A[t]
        if x.get('status', 'published') == 'published' and not x.get('noindex'):
            return f'<a href="/{t}/">{text}</a>'
        return text
    return LINK_RE.sub(f, h)


def unmark_links(h):
    return LINK_RE.sub(lambda m: m.group(2), h)


def add_h2_ids(h):
    seen = set()

    def f(m):
        attrs, inner = m.group(1), m.group(2)
        if 'id=' in attrs:
            hid = re.search(r'id="([^"]+)"', attrs).group(1)
            seen.add(hid)
            return m.group(0)
        hid = slugify(inner) or 'section'
        base, n = hid, 2
        while hid in seen:
            hid, n = f'{base}-{n}', n + 1
        seen.add(hid)
        return f'<h2{attrs} id="{hid}">{inner}</h2>'
    return re.sub(r'<h2([^>]*)>([\s\S]*?)</h2>', f, h)


def toc_from(h):
    items = []
    for m in re.finditer(r'<h2([^>]*)>([\s\S]*?)</h2>', h):
        attrs = m.group(1)
        if 'bf-notoc' in attrs:
            continue
        hid = re.search(r'id="([^"]+)"', attrs)
        if hid:
            items.append((hid.group(1), html_lib.unescape(strip_tags(m.group(2)))))
    return items


def build_body(a, P, A=None):
    picks = a.get('picks') or []
    parts = []
    if a.get('answer'):
        parts.append(f'<div class="bf-answer">{a["answer"]}</div>')
    parts.append(site_tools.render_tool(a))
    parts.append(f'<div class="bf-intro">{a.get("intro", "")}</div>')
    if a['type'] == 'best':
        parts.append(glance(picks, P))
        parts.append(f'<h2 id="our-picks">{esc(a["picks_heading"])}</h2>')
        if a.get('picks_lead'):
            parts.append(a['picks_lead'])
        for i, pk in enumerate(picks, 1):
            parts.append(pick_card(i, pk, P))
        parts.append(compare_table(picks, P, a.get('table_cols')))
    body = a.get('body', '')
    if a['type'] == 'best' and '{{top3}}' not in body:
        body += '\n{{top3}}'
    parts.append(body)
    if a.get('faqs'):
        parts.append(faq_block(a['faqs']))
    if a['type'] == 'best':
        n = len(picks)
        about = a.get('about') or (f'Our look at {esc(a["topic"])} draws on maker specs, Amazon listing details and '
                                   f'published foot-care guidance. See <a href="/how-we-test/">how we research</a>.')
        parts.append(f"""<div class="bf-about"><p><strong>About this guide:</strong> {about}</p></div>
<p>Scores are our own. They weigh listed specs and features against what you're shopping for; they are not lab tests.</p>
<div class="bf-howpicked">
  <p class="bf-howpicked-h">How we picked</p>
  <p>We looked at Amazon listings for this topic and compared the {n} picks shown here using listed specifications and features.</p>
  <p>We did not test them ourselves.</p>
  <p class="bf-muted">Last checked {fmt_date(a.get('last_checked') or a['date_modified'])}</p>
</div>""")
    else:
        parts.append(f"""<div class="bf-about"><p><strong>About this guide:</strong> {a.get('about') or 'This guide summarizes published guidance from dermatology and podiatry sources and product details from maker and Amazon listings. It is general information, not a diagnosis. See <a href="/how-we-test/">how we research</a>.'}</p></div>""")
    parts.append(sources_block(a.get('sources')))
    h = '\n'.join(x for x in parts if x)
    h = expand_markers(h, a, P, picks)
    h = expand_links(h, A or {}, a['slug'])
    h = add_h2_ids(h)
    return h, picks


def json_ld(a, P, canonical, og_image, picks):
    cat = CATEGORIES[a['category']]
    blocks = [{
        '@context': 'https://schema.org',
        '@type': 'Article',
        'headline': a['title'],
        'description': a['meta_description'],
        'image': og_image,
        'datePublished': a['date_published'],
        'dateModified': a['date_modified'],
        'author': {'@type': 'Organization', 'name': f'{BRAND} team', 'url': f'{SITE_URL}/about-us/'},
        'publisher': {'@type': 'Organization', 'name': BRAND,
                      'logo': {'@type': 'ImageObject', 'url': f'{SITE_URL}/assets/logo.png'}},
        'mainEntityOfPage': {'@type': 'WebPage', '@id': canonical},
    }, {
        '@context': 'https://schema.org',
        '@type': 'BreadcrumbList',
        'itemListElement': [
            {'@type': 'ListItem', 'position': 1, 'name': 'Home', 'item': f'{SITE_URL}/'},
            {'@type': 'ListItem', 'position': 2, 'name': cat, 'item': f'{SITE_URL}/{a["category"]}/'},
            {'@type': 'ListItem', 'position': 3, 'name': a['title'], 'item': canonical},
        ]}]
    if picks:
        blocks.append({
            '@context': 'https://schema.org', '@type': 'ItemList', 'name': a['title'],
            'itemListElement': [{'@type': 'ListItem', 'position': i, 'name': pick_data(pk, P)['name'],
                                 'url': f'{canonical}#pick-{i}'} for i, pk in enumerate(picks, 1)]})
    if a.get('faqs'):
        blocks.append({
            '@context': 'https://schema.org', '@type': 'FAQPage',
            'mainEntity': [{'@type': 'Question', 'name': f['q'],
                            'acceptedAnswer': {'@type': 'Answer', 'text': strip_tags(unmark_links(f['a']))}} for f in a['faqs']]})
    return '\n'.join('<script type="application/ld+json">\n' + json.dumps(b, indent=2, ensure_ascii=False) + '\n</script>'
                     for b in blocks)


def render(a, P, A):
    slug = a['slug']
    canonical = f'{SITE_URL}/{slug}/'
    body, picks = build_body(a, P, A)
    toc = toc_from(body)
    if a['type'] == 'best':
        og = f'{SITE_URL}{P[picks[0]["product"]]["img"]}'
    else:
        figs = a.get('figures') or {}
        og_src = (figs.get('infographic') or figs.get('diagram') or next(iter(figs.values()), None) or {}).get('src')
        og = f'{SITE_URL}{og_src}' if og_src else f'{SITE_URL}{thumb_for(a, P)}'
    ld = json_ld(a, P, canonical, og, picks)
    title_tag = a.get('seo_title') or f'{a["title"]} | {BRAND}'
    cat = a['category']
    nav_on = {k: (' aria-current="page"' if k == cat else '') for k in CATEGORIES}
    keys = list(CATEGORIES)
    header = HEADER.format(a1=nav_on[keys[0]], a2=nav_on[keys[1]], a3=nav_on[keys[2]], a4=nav_on[keys[3]])
    kicker = a.get('kicker') or ('Best picks' if a['type'] == 'best' else 'Buying guide')
    toc_html = ''.join(f'<li><a href="#{hid}">{esc(t)}</a></li>' for hid, t in toc)
    toc_inline = f'<details class="bf-toc-m"><summary>On this page</summary><ol>{toc_html}</ol></details>' if toc else ''
    page = f"""{head(a, title_tag, canonical, og, ld)}
<body class="bf-page">
<a class="skip" href="#main">Skip to content</a>
{header}
<div class="bf-shell">
  <aside class="bf-left" aria-label="On this page">
    <div class="bf-sticky">
      <nav class="bf-toc"><p class="bf-toc-h">On this page</p><ol>{toc_html}</ol></nav>
      <div class="bf-earn-s"><p class="bf-earn-h">Earning information</p><p>As an Amazon Associate, we earn from qualifying purchases, at no extra cost to you.</p></div>
    </div>
  </aside>
  <main class="bf-main" id="main">
    <article class="bf-card">
      <nav class="bf-crumbs" aria-label="Breadcrumb"><a href="/">Home</a><span>/</span><a href="/{cat}/">{esc(CATEGORIES[cat])}</a></nav>
      <p class="bf-kicker">{esc(kicker)}</p>
      <h1>{esc(a['title'])}</h1>
      <p class="bf-byline">Updated on <strong>{fmt_date(a['date_modified'])}</strong> · By the <a href="/about-us/">{BRAND} team</a></p>
      {toc_inline}
      <div class="bf-prose">
{body}
      </div>
    </article>
    <div class="bf-earn-w"><p><strong>Earning information:</strong> {BRAND} is a participant in the Amazon Services LLC Associates Program. As an Amazon Associate, we earn from qualifying purchases, at no extra cost to you. <a href="/affiliate-disclosure/">Read our disclosure</a>.</p></div>
    {related_block(a, A, P)}
  </main>
  <aside class="bf-right" aria-label="Products">
    <div class="bf-sticky">
      {rail(a, P, picks, A)}
    </div>
  </aside>
</div>
{mobile_bar(a, P, picks)}
{FOOTER}
{SCRIPT}{site_tools.scripts(a)}
</body>
</html>
"""
    return page


def write_page(slug, html):
    d = os.path.join(ROOT, slug)
    os.makedirs(d, exist_ok=True)
    with open(os.path.join(d, 'index.html'), 'w', encoding='utf-8', newline='\n') as f:
        f.write(html)


def main(slugs=None):
    P = load_products()
    A = load_articles()
    todo = slugs or [s for s, a in A.items() if a.get('status', 'published') == 'published']
    for s in todo:
        a = A[s]
        write_page(s, render(a, P, A))
        print('rendered', s)


def check(slugs, out_dir=None):
    """Render without touching the site: for scheduled drafts, a written page would go live
    with the next push. Prints figure and product box counts; --preview DIR writes copies there."""
    P = load_products()
    A = load_articles()
    for s in slugs:
        h = render(A[s], P, A)
        figs = h.count('<figure class="bf-fig')
        boxes = h.count('class="bf-pbox"')
        t = (A[s].get('tools') or {}).get(A[s].get('centerpiece') or '') or {}
        extra = f", tool {t['type']}" if t else ''
        if t.get('type') == 'calc':
            extra += f' ({site_tools.toolkit.run_calc_tests(t, s)} calc tests passed)'
        print(f'ok {s}: {len(h)} bytes, {figs} figures, {boxes} product boxes{extra}')
        if out_dir:
            d = os.path.join(out_dir, s)
            os.makedirs(d, exist_ok=True)
            with open(os.path.join(d, 'index.html'), 'w', encoding='utf-8') as f:
                f.write(h)


if __name__ == '__main__':
    args = sys.argv[1:]
    if args[:1] == ['--check']:
        check(args[1:])
    elif args[:1] == ['--preview']:
        check(args[2:], out_dir=args[1])
    else:
        main(args or None)
