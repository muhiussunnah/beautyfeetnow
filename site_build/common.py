# -*- coding: utf-8 -*-
"""Shared helpers for the Beauty Feet Now article builder (site_build/).

Every article page is rendered from content/articles/<slug>.json by render.py.
Products live in content/products.json. Nothing here is served (.assetsignore
hides *.py and /content).
"""
import html as html_lib
import importlib.util
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CONTENT = os.path.join(ROOT, 'content')
ARTICLES_DIR = os.path.join(CONTENT, 'articles')
PRODUCTS_FILE = os.path.join(CONTENT, 'products.json')
SITE_URL = 'https://beautyfeetnow.com'
AMAZON_TAG = 'beautyfeetnow-20'
BRAND = 'Beauty Feet Now'

CATEGORIES = {
    'callus-removers-and-tools': 'Callus Removers and Tools',
    'foot-creams-and-lotions': 'Foot Creams and Lotions',
    'foot-massagers-and-spas': 'Foot Massagers and Spas',
    'orthotics-and-insoles': 'Orthotics and Insoles',
}


def esc(s):
    return html_lib.escape(str(s or ''), quote=True)


def strip_tags(s):
    return re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', s or '')).strip()


def slugify(s):
    s = strip_tags(s).lower().replace('&amp;', 'and').replace('&', 'and')
    s = re.sub(r'^\d+\.\s*', '', s)
    s = re.sub(r'[^a-z0-9]+', '-', s).strip('-')
    return s[:70].rstrip('-')


def amazon_url(asin):
    return f'https://www.amazon.com/dp/{asin}?tag={AMAZON_TAG}'


def load_module(path, name=None):
    spec = importlib.util.spec_from_file_location(name or os.path.basename(path)[:-3], path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def read_json(path):
    with open(path, encoding='utf-8') as f:
        return json.load(f)


def write_json(path, data):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=1, ensure_ascii=False)
        f.write('\n')


def load_products():
    return read_json(PRODUCTS_FILE)


def load_articles():
    out = {}
    if not os.path.isdir(ARTICLES_DIR):
        return out
    for fn in sorted(os.listdir(ARTICLES_DIR)):
        if fn.endswith('.json'):
            a = read_json(os.path.join(ARTICLES_DIR, fn))
            out[a['slug']] = a
    return out


# ---------------------------------------------------------------------------
# Honesty filter. The legacy drafts claim lab testing, patient trials and a
# board-certified podiatrist author. The site does not do that, so sentences
# that make those claims are removed when content is migrated.
# ---------------------------------------------------------------------------
_CLAIM_PATTERNS = [
    r"\b(?:our|we|we've|we have|we've)\b[^.!?]{0,140}?\b(?:tested|testing|bench[- ]?test\w*|laborator\w*|lab|trials?|measured|measure|measuring|facility|panel|patients?|clinic|practice|stress tests?|evaluated|evaluate|benchmark\w*|logged|timed|submerge\w*|recorded)\b",
    r"\b(?:board[- ]certified|podiatrist[- ]tested|FLIR|TEWL|evaporimeter|corneometer|load cells?|tachometer\w*|decibel meter|sound level meter)\b",
    r"\bin (?:our|my) (?:clinic|practice|experience|lab|laboratory)\b",
    r"\b(?:our|my) (?:podiatr\w+|clinical team|patients|medical team|testing)\b",
    r"\bhours of (?:clinical |laboratory )?(?:testing|trials)\b",
]
CLAIM_RE = re.compile('|'.join(_CLAIM_PATTERNS), re.I)
_SENT_SPLIT = re.compile(r'(?<=[.!?])\s+(?=(?:<[^>]+>)*[A-Z0-9"“(])')


def is_claim(text):
    return bool(CLAIM_RE.search(strip_tags(text)))


def clean_text_block(inner):
    """Drop claim sentences from the inside of one <p>/<li>/<td> block."""
    if not is_claim(inner):
        return inner
    parts = _SENT_SPLIT.split(inner.strip())
    kept = [p for p in parts if not is_claim(p)]
    return ' '.join(kept).strip()


def clean_html(h):
    """Remove fake-testing sentences from paragraphs and list items."""
    if not h:
        return h

    def fix_p(m):
        inner = clean_text_block(m.group(2))
        if not strip_tags(inner):
            return ''
        return f'{m.group(1)}{inner}</{m.group(3)}>'

    h = re.sub(r'(<p\b[^>]*>)([\s\S]*?)</(p)>', fix_p, h)
    h = re.sub(r'(<li\b[^>]*>)([\s\S]*?)</(li)>', fix_p, h)
    h = re.sub(r'<(ul|ol)\b[^>]*>\s*</\1>', '', h)
    # legacy "Podiatrist" labels on boxes
    h = re.sub(r'(?i)top podiatrist (?:recommendation|pick)', 'Our top pick', h)
    return h


def clean_plain(s):
    """Same filter for plain strings (takeaways, FAQ answers, blurbs)."""
    if not s:
        return s
    if not is_claim(s):
        return s
    parts = _SENT_SPLIT.split(s.strip())
    return ' '.join(p for p in parts if not is_claim(p)).strip()


def word_count(h):
    return len(strip_tags(h).split())
