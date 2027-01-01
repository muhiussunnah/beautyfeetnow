# -*- coding: utf-8 -*-
# Scheduled publisher. Runs hourly from .github/workflows/scheduled-publish.yml:
# releases every manifest item whose scheduled_publish_utc has passed AND that has an
# article JSON (content/articles), renders it with site_build/render.py, links it from its category hub, the home page and feed.xml,
# then the workflow commits and pushes (Cloudflare Workers Builds deploys the push).
#
#   python publish_scheduler.py                       publish due posts + ping IndexNow
#   python publish_scheduler.py --urls-out FILE       publish due posts, write URLs, no ping
#   python publish_scheduler.py --ping-file FILE      only ping IndexNow for URLs in FILE
#   python publish_scheduler.py --link-new SLUG ...   add hub/home cards, feed and sitemap for hand-published articles
import json, datetime, os, re, sys, html as html_lib, urllib.request, urllib.parse
sys.stdout.reconfigure(encoding='utf-8')

BASE_URL = "https://beautyfeetnow.com"
HOME_CARD_LIMIT = None  # set a number to cap the home "Latest" list

# Articles live in content/articles/<slug>.json and are rendered by site_build/render.py
# (left table of contents, right Amazon product rail). A manifest item is released only when
# its article JSON exists, so no placeholder page can ship.
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, 'site_build'))
import render as site_render  # noqa: E402
from common import ARTICLES_DIR, read_json, write_json, load_products, strip_tags  # noqa: E402

PRODUCTS = load_products()


def load_article(slug):
    path = os.path.join(ARTICLES_DIR, f'{slug}.json')
    return read_json(path) if os.path.exists(path) else None


def load_manifest():
    with open('schedule_manifest.json', 'r', encoding='utf-8') as f:
        return json.load(f)

def ping_indexnow(urls):
    """Pings Bing and Yandex using IndexNow protocol for instant indexing."""
    if not urls:
        return
    api_url = "https://api.indexnow.org/indexnow"
    payload = {
        "host": "beautyfeetnow.com",
        "key": "beautyfeetnow",
        "keyLocation": f"{BASE_URL}/beautyfeetnow.txt",
        "urlList": urls
    }
    try:
        data = json.dumps(payload).encode('utf-8')
        req = urllib.request.Request(api_url, data=data, headers={'Content-Type': 'application/json; charset=utf-8'})
        with urllib.request.urlopen(req, timeout=10) as resp:
            print(f"IndexNow Ping Response: {resp.status}")
    except Exception as e:
        print(f"IndexNow Ping Error (Non-blocking): {e}")

def update_sitemap(new_slugs):
    """Adds newly published URLs to sitemap.xml with today's lastmod date."""
    if not os.path.exists('sitemap.xml'):
        return
    with open('sitemap.xml', 'r', encoding='utf-8') as f:
        sitemap = f.read()
    
    today = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d")
    insert_blocks = []
    for slug in new_slugs:
        url = f"{BASE_URL}/{slug}/"
        if url not in sitemap:
            insert_blocks.append(f"""  <url>
    <loc>{url}</loc>
    <lastmod>{today}</lastmod>
    <changefreq>weekly</changefreq>
    <priority>0.80</priority>
  </url>""")
    
    if insert_blocks:
        sitemap = sitemap.replace('</urlset>', '\n'.join(insert_blocks) + '\n</urlset>')
        with open('sitemap.xml', 'w', encoding='utf-8') as f:
            f.write(sitemap)
        print(f"Updated sitemap.xml with {len(insert_blocks)} new URLs.")

def _short(text, limit=170):
    text = re.sub(r'<[^>]+>', '', text or '').strip()
    if len(text) <= limit:
        return text
    return text[:limit].rsplit(' ', 1)[0].rstrip(',.;:') + '…'

def _card_img(a):
    if a.get('thumb'):
        return a['thumb']
    keys = [x['product'] for x in a.get('picks') or []] + list(a.get('rail') or [])
    for k in keys:
        if k in PRODUCTS:
            return PRODUCTS[k]['img']
    return '/assets/images/products/own-harmony-cr900.webp'


def _card_html(item, heading_tag, img_size, now):
    a = load_article(item['slug']) or {}
    title = html_lib.escape(a.get('card_title') or a.get('title') or item['title'])
    desc = html_lib.escape(_short(strip_tags(a.get('answer') or a.get('intro') or a.get('meta_description', ''))))
    img = _card_img(a)
    tag = html_lib.escape(a.get('kicker') or item.get('archetype') or 'Guide')
    return f"""
        <li>
          <article class="card">
            <span class="card-pic">
              <img src="{img}" alt="{title}" width="{img_size}" height="{img_size}" loading="lazy" decoding="async" style="border-radius:6px;object-fit:cover;">
            </span>
            <div class="card-body">
              <span class="tag">{tag}</span>
              <{heading_tag}><a href="/{item['slug']}/">{title}</a></{heading_tag}>
              <p>{desc}</p>
              <time datetime="{now.strftime('%Y-%m-%d')}">Updated {now.strftime('%B')} {now.day}, {now.year}</time>
            </div>
          </article>
        </li>
"""

def add_card(page_path, item, heading_tag, img_size, now, limit=None):
    """Prepends a card for item to the first <ul class="cards"> list of page_path."""
    if not os.path.exists(page_path):
        print(f"  [WARN] {page_path} not found, card not added")
        return
    with open(page_path, 'r', encoding='utf-8') as f:
        page = f.read()
    start = page.find('<ul class="cards">')
    if start == -1:
        print(f"  [WARN] no card list in {page_path}")
        return
    end = page.find('</ul>', start)
    block = page[start:end]
    if f'href="/{item["slug"]}/"' in block:
        return
    head = '<ul class="cards">'
    block = head + _card_html(item, heading_tag, img_size, now) + block[len(head):]
    if limit:
        items = re.findall(r'\s*<li>.*?</li>\s*', block, flags=re.DOTALL)
        while len(items) > limit:
            block = block.replace(items[-1], '\n', 1)
            items.pop()
    page = page[:start] + block + page[end:]
    with open(page_path, 'w', encoding='utf-8') as f:
        f.write(page)

def add_feed_item(item, now):
    if not os.path.exists('feed.xml'):
        return
    with open('feed.xml', 'r', encoding='utf-8') as f:
        feed = f.read()
    url = f"{BASE_URL}/{item['slug']}/"
    if url in feed:
        return
    a = load_article(item['slug']) or {}
    entry = f"""    <item>
      <title>{html_lib.escape(a.get('title') or item['title'])}</title>
      <link>{url}</link>
      <description>{html_lib.escape(_short(strip_tags(a.get('answer') or a.get('meta_description', '')), 300))}</description>
      <pubDate>{now.strftime('%a, %d %b %Y %H:%M:%S GMT')}</pubDate>
    </item>
"""
    feed = feed.replace('    <item>', entry + '    <item>', 1) if '    <item>' in feed else feed.replace('  </channel>', entry + '  </channel>', 1)
    with open('feed.xml', 'w', encoding='utf-8') as f:
        f.write(feed)

def link_everywhere(item, now):
    """Card on the category hub and home page, feed item."""
    add_card(f"{item['category_slug']}/index.html", item, 'h2', 120, now)
    add_card('index.html', item, 'h3', 88, now, limit=HOME_CARD_LIMIT)
    add_feed_item(item, now)


def main(urls_out=None, ping=True):
    print(f"[{datetime.datetime.now(datetime.timezone.utc).isoformat()}] Running Autonomous Content Publisher...")
    manifest = load_manifest()
    now = datetime.datetime.now(datetime.timezone.utc)
    stamp = now.strftime("%Y-%m-%dT%H:%M:%S+00:00")

    published_now = []
    for item in manifest:
        if item['status'] != 'scheduled':
            continue
        a = load_article(item['slug'])
        if not a:
            print(f"  [SKIP] {item['slug']}: no article JSON yet")
            continue
        scheduled_dt = datetime.datetime.fromisoformat(item['scheduled_publish_utc'].replace("Z", "+00:00"))
        if scheduled_dt <= now:
            a['status'] = 'published'
            a['date_published'] = a['date_modified'] = stamp
            write_json(os.path.join(ARTICLES_DIR, f"{item['slug']}.json"), a)
            site_render.main([item['slug']])
            link_everywhere(item, now)
            item['status'] = 'published'
            item['published_at_utc'] = now.strftime("%Y-%m-%dT%H:%M:%SZ")
            published_now.append(item['slug'])

    urls = [f"{BASE_URL}/{slug}/" for slug in published_now]
    if published_now:
        with open('schedule_manifest.json', 'w', encoding='utf-8') as f:
            json.dump(manifest, f, indent=2, ensure_ascii=False)
        update_sitemap(published_now)
        site_render.main()  # refresh related-guide links on every live page
        if ping:
            ping_indexnow(urls)
        print(f"Successfully released {len(published_now)} scheduled articles!")
    else:
        print("No articles currently due for release.")
    if urls_out:
        with open(urls_out, 'w', encoding='utf-8') as f:
            f.write('\n'.join(urls))


def link_new(slugs):
    """For articles published by hand (status published in their JSON): add hub/home cards,
    feed items and sitemap entries."""
    now = datetime.datetime.now(datetime.timezone.utc)
    for slug in slugs:
        a = load_article(slug)
        if not a or a.get('status') != 'published':
            print(f"  [SKIP] {slug}: not a published article")
            continue
        link_everywhere({'slug': slug, 'category_slug': a['category'], 'title': a['title']}, now)
    update_sitemap(slugs)

if __name__ == "__main__":
    args = sys.argv[1:]
    if '--ping-file' in args:
        path = args[args.index('--ping-file') + 1]
        with open(path, encoding='utf-8') as f:
            ping_indexnow([u.strip() for u in f if u.strip()])
    elif '--link-new' in args:
        link_new(args[args.index('--link-new') + 1:])
    elif '--urls-out' in args:
        main(urls_out=args[args.index('--urls-out') + 1], ping=False)
    else:
        main()
