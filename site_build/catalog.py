# -*- coding: utf-8 -*-
"""Builds content/products.json from the roundup data files.

    python -I site_build/catalog.py

Products keep the ASINs that were checked when the roundups were built. Each
product gets a short "best for" label and a short display name (hand-written
below), so every page shows the same facts for the same product.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import ROOT, PRODUCTS_FILE, load_module, clean_plain, write_json, read_json  # noqa: E402

ROUNDUPS = [
    ('roundup_callus_data.py', 'callus-removers-and-tools'),
    ('roundup_creams_data.py', 'foot-creams-and-lotions'),
    ('roundup_massagers_data.py', 'foot-massagers-and-spas'),
    ('roundup_orthotics_data.py', 'orthotics-and-insoles'),
]

# image stem -> (short name, best for)
LABELS = {
    'amope-pedi-perfect': ('Amope Pedi Perfect Wet & Dry', 'everyday wet or dry use'),
    'own-harmony-cr900': ('Own Harmony CR900', 'thick heel calluses'),
    'pritech-3-roller': ('PRITECH 3-Roller Callus Remover', 'three roller grits in one kit'),
    'care-me-powerful': ('Care me Electric Callus Remover', 'a strong rechargeable motor'),
    'rikans-colossal-rasp': ('Rikans Colossal Foot Rasp', 'a manual rasp with no batteries'),
    'bonafide-nano-glass': ('Bona Fide Nano Glass Foot File', 'sensitive or thin skin'),
    'finishing-touch-flawless': ('Finishing Touch Flawless Pedi', 'toes and small areas'),
    'scholl-velvet-smooth': ('Scholl Velvet Smooth Express Pedi', 'a classic mineral roller'),
    'purorganica-urea-40': ('PurOrganica 40% Urea Cream', 'deep cracked heels'),
    'ebanel-urea-40-plus': ('Ebanel 40% Urea + 2% Salicylic Acid', 'thick calluses and corns'),
    'grocerism-urea-40-tub': ('Grocerism 40% Urea Cream Tub', 'overnight heel treatment'),
    'okeeffes-healthy-feet': ("O'Keeffe's Healthy Feet", 'everyday dry feet'),
    'cerave-sa-foot-cream': ('CeraVe SA Renewing Foot Cream', 'sensitive, rough skin'),
    'amlactin-rapid-relief': ('AmLactin Rapid Relief Foot Cream', 'a lactic acid formula'),
    'flexitol-heel-balm': ('Flexitol Heel Balm (25% Urea)', 'a mid-strength urea balm'),
    'urea-40-plus-gel': ('Urea 40 Plus Gel', 'a non-greasy daytime gel'),
    'miko-shiatsu-massager': ('Miko Shiatsu Foot Massager', 'plantar fasciitis relief'),
    'renpho-heated-compression': ('RENPHO Heated Foot Massager', 'air compression with heat'),
    'cloud-massage-shiatsu': ('Cloud Massage Shiatsu Foot & Calf', 'feet and calves together'),
    'homedics-air-pro': ('HoMedics Shiatsu Air Pro', 'gentle compression'),
    'best-choice-shiatsu-calf': ('Best Choice Shiatsu Foot & Calf', 'a budget foot and calf machine'),
    'tisscare-reflexology': ('TISSCARE Reflexology Massager', 'reflexology rollers'),
    'foot-cure-spa-bath': ('Foot Cure Heated Foot Spa', 'a heated water foot spa'),
    'superfeet-green-insole': ('Superfeet GREEN Insoles', 'overpronation and high arches'),
    'powerstep-pinnacle': ('Powerstep Pinnacle Insoles', 'plantar fasciitis cushioning'),
    'walkhero-plantar-fasciitis': ('WalkHero Plantar Fasciitis Insoles', 'everyday value'),
    'samurai-insoles-ninjas': ('Samurai Insoles Ninjas', 'tight shoes and loafers'),
    'easyfeet-heavy-duty': ('Easyfeet Heavy Duty Insoles', 'heavy-duty support'),
    'dr-scholls-plantar-fasciitis': ("Dr. Scholl's Plantar Fasciitis Orthotics", 'a drugstore option'),
    'sole-active-thick': ('SOLE Active Thick Footbeds', 'heat-moldable custom fit'),
    'physix-gear-sport': ('Physix Gear Sport Insoles', 'running and sports'),
}


def image_for(name):
    import re
    imgs = [f[:-5] for f in os.listdir(os.path.join(ROOT, 'assets', 'images', 'products')) if f.endswith('.webp')]

    def toks(s):
        return set(re.findall(r'[a-z0-9]+', s.lower().replace("'", '')))
    nt = toks(name)
    best = max(imgs, key=lambda i: len(toks(i.replace('-', ' ')) & nt) / len(toks(i.replace('-', ' '))))
    return best


def build():
    old = read_json(PRODUCTS_FILE) if os.path.exists(PRODUCTS_FILE) else {}
    products = {}
    for fn, cat in ROUNDUPS:
        data = load_module(os.path.join(ROOT, fn)).DATA
        for p in data['products']:
            key = image_for(p['name'])
            short, best_for = LABELS[key]
            specs = [list(s) for s in p.get('specs', [])]
            products[key] = {
                'key': key,
                'name': p['name'],
                'short': short,
                'asin': p['asin'],
                'img': f'/assets/images/products/{key}.webp',
                'category': cat,
                'best_for': best_for,
                'score': float(p['score']),
                'specs': specs,
                'chips': [v for _, v in specs][:4],
                'blurb': clean_plain(p.get('why', '')),
                'pros': [clean_plain(x) for x in p.get('pros', []) if clean_plain(x)],
                'cons': [clean_plain(x) for x in p.get('cons', []) if clean_plain(x)],
            }
    # keep products that were added by hand (new research) and are not in the roundups
    for k, v in old.items():
        if k not in products:
            products[k] = v
    write_json(PRODUCTS_FILE, products)
    print(f'{len(products)} products -> {PRODUCTS_FILE}')


if __name__ == '__main__':
    build()
