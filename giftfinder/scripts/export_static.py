"""Build the serverless storefront for static hosting (Cloudflare Pages, GitHub Pages ...):

    python3 scripts/export_static.py dist/

Writes dist/index.html (the shared UI with the browser-side provider), dist/data.json
(the visible catalog of the active countries with everything the ranker needs
precomputed: facet scores, giftability, the next dated occasion per country; duplicate
keys and the near-duplicate test are cheap enough to run in the browser), dist/_redirects so /p/{id} product pages
resolve to the app, the country home pages and gift lists (list_pages.py) and the blog (blog_pages.py). Everything that needs the model or pairwise similarity is done
here, once, so the browser only sorts.
"""
import hashlib
import html
import json
import os
import re
import shutil
import sys
import urllib.parse

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))

from app.config import ACTIVE_COUNTRIES, COUNTRIES, GA_MEASUREMENT_ID, MERCHANT_BY_ID, affiliate_link, format_price  # noqa: E402
from app.i18n import web_script  # noqa: E402
from app import deals  # noqa: E402
import blog_pages  # noqa: E402
import icons  # noqa: E402
import list_pages  # noqa: E402
import product_texts  # noqa: E402
import partners  # noqa: E402
from app.ml.preprocess import normalize  # noqa: E402
from app.ml.search import GiftSearch  # noqa: E402
from app.occasions import upcoming  # noqa: E402
from app.taxonomy import FACETS, FACET_TITLES, LEXICON, UI_LABELS, clashes  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
WEB = os.path.join(HERE, "..", "web")
DESC_CHARS = 400


FAVICON = urllib.parse.quote(icons.inline("gift", ""), safe="/:=' ")


# Part of the asset names' hash. Raise it to rename app.<tag>.css/js when a bad copy is cached under
# the current name (assets are cached for a year, so a fixed file under the same name is not seen).
ASSET_REV = "2"

def page_renderer(dest=None):
    """render(lang, head, blog_html="", blog_cfg=None, slots=None) -> a full page: the gift search, plus
    (on blog and list pages) content under the results.

    blog_cfg becomes window.BLOG (web/ui.js): the page's language and country and what kind of
    page it is. slots fill the static parts of a landing page: {"hero": (h1, sub)}, {"show": banners html},
    {"before_results": html, "results": cards html, "title": heading of the results}.
    With dest, the styles and scripts are written once to dest/assets/ and linked (every page
    shares them from the browser cache); without it they are inlined."""
    read = lambda name: open(os.path.join(WEB, name), encoding="utf-8").read()
    body = re.sub(r"\{\{i:([\w-]+)\}\}", lambda m: icons.use(m.group(1)), read("body.html"))             # our own drawings (icons.py)
    body = re.sub(r"\{\{f:(\w+)\}\}", lambda m: icons.use(icons.FIELD[m.group(1)]), body)
    css = read("style.css")
    js = "\n".join([web_script(), read("provider_static.js"), read("ui.js"), read("analytics.js")])
    if dest:
        assets = os.path.join(dest, "assets")
        shutil.rmtree(assets, ignore_errors=True)
        os.makedirs(assets)
        tag = hashlib.sha1((ASSET_REV + css + js).encode("utf-8")).hexdigest()[:10]
        open(os.path.join(assets, f"app.{tag}.css"), "w", encoding="utf-8").write(css)
        open(os.path.join(assets, f"app.{tag}.js"), "w", encoding="utf-8").write(js)
        open(os.path.join(assets, os.path.basename(icons.URL)), "w", encoding="utf-8").write(icons.sprite())
        style, script = f'<link rel="stylesheet" href="/assets/app.{tag}.css">', f'<script src="/assets/app.{tag}.js"></script>'
    else:
        style, script = f"<style>\n{css}\n</style>", f"<script>\n{js}\n</script>"

    def render(lang, head, blog_html="", blog_cfg=None, slots=None):
        b, slots = body, slots or {}
        results = '<main class="results gutter" id="results-wrap" hidden>'
        if slots.get("results"):
            b = b.replace(results, slots.get("before_results", "") + '\n<main class="results gutter" id="results-wrap">', 1)
            b = b.replace('<section class="grid" id="results"></section>', f'<section class="grid" id="results">{slots["results"]}</section>', 1)
            b = b.replace('<h2 id="title"></h2>', f'<h2 id="title">{html.escape(slots.get("title", ""))}</h2>', 1)
        if slots.get("hero"):
            h1, sub = slots["hero"]
            b = b.replace('<h1 id="t-hero"></h1>', f'<h1 id="t-hero">{html.escape(h1)}</h1>', 1).replace('<p id="t-sub"></p>', f'<p id="t-sub">{html.escape(sub)}</p>', 1)
        if slots.get("show"):                    # a home page: banners under the search bar (list_pages.showcase)
            b = b.replace('<section class="show gutter" id="show" hidden></section>', f'<section class="show gutter" id="show">{slots["show"]}</section>', 1)
        if slots.get("product"):                 # a product page: the product is in the HTML, the search is one click away
            b = b.replace('<section class="product-page gutter" id="product-wrap" hidden>', '<section class="product-page gutter" id="product-wrap">', 1)
            b = b.replace('<div class="product" id="product"></div>', f'<div class="product" id="product">{slots["product"]}</div>', 1)
            b = b.replace('<div class="bar-wrap gutter" id="bar-wrap">', '<div class="bar-wrap gutter" id="bar-wrap" hidden>', 1)
        if blog_html:
            b = b.replace('<section class="product-page gutter" id="product-wrap" hidden>', blog_html + '\n<section class="product-page gutter" id="product-wrap" hidden>', 1)
        cfg = f"window.BLOG={json.dumps(blog_cfg)};" if blog_cfg else ""
        mode = ' class="blog-mode product-mode"' if slots.get("product") else ' class="blog-mode"' if blog_cfg and not blog_cfg.get("home") else ""
        return f"""<!doctype html><html lang="{lang}"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
{head}
<link rel="icon" href="data:image/svg+xml,{FAVICON}">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Outfit:wght@600;700&family=Manrope:wght@500;600;700&display=swap">
{style}</head><body{mode}>
{b}
<script>{cfg}window.ICONS={json.dumps(icons.URL)};window.GA_ID={json.dumps(GA_MEASUREMENT_ID)};</script>
{script}</body></html>"""
    return render


def main(dest):
    n = deals.refresh()                           # Awin offers of joined shops, when AWIN_API_TOKEN is set (app/deals.py)
    if n:
        print(f"deals: {n} shops with an active Awin offer")
    engine = GiftSearch()
    rows = [i for i, p in enumerate(engine.products) if engine.visible[i] and p["country"] in ACTIVE_COUNTRIES]
    items = []
    texts = product_texts.load()
    for i in rows:
        p = engine.products[i]
        scores = {}
        for facet, cols in engine.label_cols.items():
            for label, j in cols.items():
                s = float(engine.S[facet][i, j])
                if s >= 0.05:
                    scores[label] = round(s, 2)
        m = MERCHANT_BY_ID.get(p["merchant_id"]) or {"name": p.get("merchant_name") or "Shop"}
        item = {
            "id": p["id"], "c": p["country"], "t": p["title"],
            "d": (p.get("details", {}).get("short_description") or p["description"])[:DESC_CHARS],
            "p": p["price"], "pt": format_price(p["price"], p["country"]), "m": m["name"], "mid": p["merchant_id"],
            "e": p.get("emoji", ""), "g": round(float(engine.gifty[i]), 2),
            "u": affiliate_link(p["merchant_id"], product_url=p.get("url") or None, query=p["title"]),
            "s": scores, "lab": p.get("labels", {}), "src": p.get("source", "feed"),
        }
        own = product_texts.current(texts, p["id"], p["title"])
        if own:                                   # our own description and "why it makes a good gift" (in dist/pdata only)
            item["od"], item["why"] = own["d"], own["w"]
            if own.get("n"):                      # our title: shown instead of the shop's, which stays for search
                item["on"] = own["n"]
        if p.get("concept_id"):
            item["cid"] = p["concept_id"]
        for key, field in (("i", "image"), ("imgs", "images"), ("b", "brand"), ("r", "rules"), ("det", "details")):
            if p.get(field):
                item[key] = p[field]
        if p.get("rrp"):
            item["rt"], item["rp"] = format_price(p["rrp"], p["country"]), p["rrp"]
        deal = engine.deals[i]
        if deal:                                  # a campaign product: percent off and/or the shop's voucher text
            item["dl"] = {k: v for k, v in deal.items() if v}
        if p.get("category_path") or p.get("category"):
            item["cat"] = p.get("category_path") or p.get("category")
        if p.get("product_type"):
            item["pt2"] = p["product_type"]
        if p.get("keywords"):
            item["kw"] = [k.strip() for k in re.split(r"[,;>|]", p["keywords"]) if k.strip()]
        items.append(item)
    # countries are listed only once they have products (CH and BE wait for their shops' approval);
    # their visitors land on a neighbour (web/ui.js NEAR)
    shown = [cc for cc in ACTIVE_COUNTRIES if any(it["c"] == cc for it in items)]
    lex = {label: {lang: [normalize(x) for x in ws] for lang, ws in by.items()} for label, by in LEXICON.items()}
    report_path = os.path.join(HERE, "..", "app", "data", "models", "report.json")
    data = {
        "countries": {cc: {k: c[k] for k in ("name", "lang", "currency", "flag", "locale")} for cc, c in COUNTRIES.items() if cc in shown},
        "real": sorted(engine.real_countries & set(shown)),
        "upcoming": {cc: dict(upcoming(cc), label=UI_LABELS[upcoming(cc)["occasion"]][COUNTRIES[cc]["lang"]]) for cc in shown},
        "facets": FACETS, "titles": FACET_TITLES, "clashes": clashes(), "labels": UI_LABELS, "lexicon": lex, "why": product_texts.WHY,
        "partners": {cc: c for cc in shown for c in [partners.cards(cc, COUNTRIES[cc]["lang"])] if c},   # products of partner shops, above fitting searches
        "counts": {cc: sum(it["c"] == cc for it in items) for cc in shown},
        "report": json.load(open(report_path)) if os.path.exists(report_path) else {},
    }
    os.makedirs(dest, exist_ok=True)
    read = lambda name: open(os.path.join(WEB, name), encoding="utf-8").read()
    # Shared metadata in data.json, each country's products in items-<CC>.json (the browser
    # loads only the chosen country; one file for all would pass Cloudflare's 25 MB limit),
    # and where.json (product id -> country) for product links opened from outside.
    for name in os.listdir(dest) if os.path.isdir(dest) else []:
        if name.startswith("items-") and name.endswith(".json"):
            os.remove(os.path.join(dest, name))
    dump = lambda name, obj: json.dump(obj, open(os.path.join(dest, name), "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
    dump("data.json", data)
    for cc in shown:
        # our descriptions stay out (they would push items-GB.json past 25 MB): the app reads them from dist/pdata
        dump(f"items-{cc}.json", [{k: v for k, v in it.items() if k not in ("od", "why")} for it in items if it["c"] == cc])
    dump("where.json", {cc: "".join(it["id"] for it in items if it["c"] == cc) for cc in shown})
    render = page_renderer(dest)
    partners.copy_images(dest)
    with open(os.path.join(dest, "_redirects"), "w") as f:
        # /p/<id>/ is served by functions/p/[[path]].js: the product's page when it has our texts
        # (dist/pdata), otherwise 404.html with status 404, which still opens the product in the browser
        f.write("# /p/<id>/: functions/p/[[path]].js\n")
    with open(os.path.join(dest, "_headers"), "w") as f:
        # browsers keep the assets for a year (their names change with their content); Cloudflare's
        # own cache keeps none: in the seconds after a deploy an edge still on the old version answers
        # a new asset name with index.html, and it once kept that answer as the stylesheet for a year
        f.write("/assets/*\n  Cache-Control: public, max-age=31536000, immutable\n  Cloudflare-CDN-Cache-Control: no-store\n")
        f.write("/pdata/*\n  X-Robots-Tag: noindex\n")              # the parts of the product pages, not pages
    with open(os.path.join(dest, "robots.txt"), "w") as f:
        f.write("User-agent: *\nAllow: /\nSitemap: https://giftdetect.com/sitemap.xml\n")
    root = os.path.join(WEB, "root")              # files served as they are from the site's root (search engines' ownership checks)
    for name in os.listdir(root) if os.path.isdir(root) else []:
        shutil.copy(os.path.join(root, name), os.path.join(dest, name))
    for name in os.listdir(dest):
        if name.startswith("sitemap-") and name.endswith(".xml"):
            os.remove(os.path.join(dest, name))
    # the home pages and gift lists (they also write index.html), then the blog; sitemap.xml indexes both
    lists = list_pages.build(dest, render, engine, {it["id"]: it["u"] for it in items}, shown, COUNTRIES, format_price)
    parts = [lists["sitemap"]]
    # 404.html: the home page as the answer to every unknown path, so the app still opens an old or
    # text-less /p/<id> for a visitor while search engines get a real 404 instead of a copy of the
    # home page (Search Console listed thousands of old product addresses as "excluded by noindex")
    home = open(os.path.join(dest, "index.html"), encoding="utf-8").read()
    missing, n = re.subn(r'<link rel="canonical"[^>]*>', '<meta name="robots" content="noindex">', home, count=1)
    if not n:
        missing = home.replace("<head>", '<head><meta name="robots" content="noindex">', 1)
    missing = re.sub(r'<link rel="alternate" hreflang="[^"]*"[^>]*>\n?', "", missing)
    open(os.path.join(dest, "404.html"), "w", encoding="utf-8").write(missing)
    # for product_texts.py todo: the products our lists show first, then every other one, most gift-like first
    queued = {q["id"] for q in lists["queue"]}
    rest = [{"id": it["id"], "lists": []} for it in sorted(items, key=lambda it: -it["g"]) if it["id"] not in queued]
    json.dump(lists["queue"] + rest, open(product_texts.QUEUE, "w", encoding="utf-8"), ensure_ascii=False)
    parts.extend(product_texts.build_pages(dest, render, items, lists["appears"], COUNTRIES, UI_LABELS))
    blog_map = blog_pages.build(dest, lambda lang, head, html, cfg: render(lang, head, html, cfg), engine, {it["id"]: it["u"] for it in items}, lists["lists_of"])
    if blog_map:
        parts.append(blog_map)
    with open(os.path.join(dest, "sitemap.xml"), "w", encoding="utf-8") as f:
        f.write('<?xml version="1.0" encoding="UTF-8"?>\n<sitemapindex xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n')
        for name in parts:
            f.write(f"<sitemap><loc>https://giftdetect.com/{name}</loc></sitemap>\n")
        f.write("</sitemapindex>\n")
    files = ["index.html", "data.json", "where.json"] + [f"items-{cc}.json" for cc in shown]
    sizes = ", ".join(f"{n} {os.path.getsize(os.path.join(dest, n)) // 1024} KB" for n in files)
    print(f"wrote {dest}: {sizes}; {len(items)} products")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "..", "dist"))
