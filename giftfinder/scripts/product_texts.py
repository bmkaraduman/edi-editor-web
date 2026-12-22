"""Our own product texts: a title, a description in our words and "why it makes a good gift".

The shops' descriptions are the same on every site that reads their feeds. For every product
we write texts of our own (the daily job, most visible products first), from the shop's data
and our labels, in content/products/<CC>.json:

    {"<product id>": {"n": "our title", "d": "our description", "w": "why it makes a good gift", "t": "<shop title they were written for>"}}

A product with texts gets an indexable page at /p/<id>/ and shows the texts in the product
view; the others keep the shop's text and stay out of the index. Cloudflare Pages takes at most
20000 files a deployment, so the pages are not files: dist/pdata/<first 3 id characters>.json
holds each product's head and body, dist/pdata/shell-<CC>.tpl the page around them, and the
Pages Function functions/p/[[path]].js puts the two together.

    python3 scripts/product_texts.py todo OUT_DIR [--limit 600] [--batch 60]
        writes OUT_DIR/batch-<n>.json: the next products without texts, most visible first
        (from app/data/product_queue.json, which export_static.py writes: every product)
    python3 scripts/product_texts.py todo-titles OUT_DIR [--limit 600] [--batch 60]
        the same for products that have texts but no title of ours yet (rows carry our "d")
    python3 scripts/product_texts.py merge OUT_DIR
        reads OUT_DIR/out-<n>.json ({"<id>": {"n": ..., "d": ..., "w": ...}}, or {"<id>": {"n": ...}}
        for a product whose texts are current), checks and stores them
    python3 scripts/product_texts.py prune
        drops the texts of products that left the catalog
"""
import html
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import icons  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))

SITE = "https://giftdetect.com"
CONTENT = os.path.join(HERE, "..", "content", "products")
QUEUE = os.path.join(HERE, "..", "app", "data", "product_queue.json")
CATALOG = os.path.join(HERE, "..", "app", "data", "catalog.json")
WHY = {"en": "Why it makes a good gift", "de": "Warum es ein gutes Geschenk ist", "nl": "Waarom dit een goed cadeau is",
       "fr": "Pourquoi c'est une bonne idée cadeau", "pl": "Dlaczego to dobry prezent", "it": "Perché è un buon regalo",
       "es": "Por qué es un buen regalo", "sv": "Därför är det en bra present", "fi": "Miksi tämä on hyvä lahja",
       "da": "Derfor er det en god gave", "pt": "Por que é um bom presente", "ro": "De ce este un cadou bun", "tr": "Neden iyi bir hediye"}
ALSO = {"en": "Found in", "de": "Zu finden in", "nl": "Te vinden in", "fr": "À retrouver dans", "pl": "Znajdziesz w", "it": "Lo trovi in",
        "es": "Aparece en", "sv": "Finns i", "fi": "Löytyy listoilta", "da": "Findes i", "pt": "Aparece em", "ro": "Apare în", "tr": "Listeler"}
esc = lambda s: html.escape(str(s), quote=True)


def load():
    """{product id: {"n", "d", "w", "t"}} of every country ("n" is missing on texts older than our titles)."""
    out = {}
    for name in sorted(os.listdir(CONTENT)) if os.path.isdir(CONTENT) else []:
        if name.endswith(".json"):
            out.update(json.load(open(os.path.join(CONTENT, name), encoding="utf-8")))
    return out


def save(cc, texts):
    os.makedirs(CONTENT, exist_ok=True)
    with open(os.path.join(CONTENT, f"{cc}.json"), "w", encoding="utf-8") as f:
        json.dump(dict(sorted(texts.items())), f, ensure_ascii=False, indent=0)


def current(texts, pid, title):
    """The stored texts of a product, unless the shop has renamed it since (then they are rewritten)."""
    t = texts.get(pid)
    return t if t and t.get("t") == title else None


def title_problems(n):
    """Why our title is refused (empty list: fine)."""
    n = (n or "").strip()
    out = [] if 8 <= len(n) <= 80 else [f"title has {len(n)} characters (8-80)"]
    if re.search(r"https?://|www\.|—|[<>]", n):
        out.append("title contains a link, an em dash or markup")
    return out


def problems(src, t):
    """Why a written text is refused (empty list: fine)."""
    out = title_problems(t["n"]) if "n" in t else []
    d, w = (t.get("d") or "").strip(), (t.get("w") or "").strip()
    if not 220 <= len(d) <= 900:
        out.append(f"description has {len(d)} characters (220-900)")
    if not 110 <= len(w) <= 480:
        out.append(f"why has {len(w)} characters (110-480)")
    if re.search(r"https?://|www\.|—", d + w):
        out.append("contains a link or an em dash")
    shop = " ".join((src.get("description") or "").split())
    for sentence in re.split(r"(?<=[.!?])\s+", d):
        if len(sentence) > 60 and sentence in shop:
            out.append("copies a sentence of the shop's text")
            break
    return out


# ---------------------------------------------------------------- todo / merge / prune
def todo(out_dir, limit=600, batch=60, titles=False):
    """titles: products whose texts are current but have no title of ours yet."""
    from app.config import COUNTRIES, format_price
    from app.taxonomy import UI_LABELS
    queue = json.load(open(QUEUE, encoding="utf-8"))
    catalog = {p["id"]: p for p in json.load(open(CATALOG, encoding="utf-8"))}
    texts = load()
    rows = []
    for q in queue:
        p = catalog.get(q["id"])
        own = current(texts, p["id"], p["title"]) if p else None
        if not p or (not own or own.get("n") if titles else own):
            continue
        lang = COUNTRIES[p["country"]]["lang"]
        labels = {f: [UI_LABELS.get(l, {}).get(lang, l) for l in ls if l != "unisex"] for f, ls in (p.get("labels") or {}).items()}
        rows.append({
            "id": p["id"], "country": p["country"], "lang": lang, "title": p["title"],
            "description": " ".join((p.get("description") or "").split())[:900], "brand": p.get("brand", ""),
            "shop": p.get("merchant_name", ""), "category": p.get("category_path") or p.get("category", ""),
            "price": format_price(p["price"], p["country"]), "fits": {f: ls for f, ls in labels.items() if ls}, "lists": q.get("lists", [])[:4],
        })
        if titles:
            rows[-1]["our_description"] = own["d"]
        if len(rows) >= limit:
            break
    os.makedirs(out_dir, exist_ok=True)
    rows.sort(key=lambda r: r["lang"])                       # one language per batch where possible
    n = 0
    for i in range(0, len(rows), batch):
        n += 1
        json.dump(rows[i:i + batch], open(os.path.join(out_dir, f"batch-{n}.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    what = "with texts but without our title" if titles else "without texts"
    print(f"{len(rows)} products {what} in {n} batches ({out_dir}/batch-<n>.json); {sum(1 for q in queue if q['id'] in texts)} of {len(queue)} queued products have texts, "
          f"{sum(1 for q in queue if (texts.get(q['id']) or {}).get('n'))} our title")
    return n


def merge(out_dir):
    catalog = {p["id"]: p for p in json.load(open(CATALOG, encoding="utf-8"))}
    texts = load()
    by_cc, ok, bad = {}, 0, []
    for name in sorted(os.listdir(out_dir)):
        if not re.fullmatch(r"out-\d+\.json", name):
            continue
        try:
            got = json.load(open(os.path.join(out_dir, name), encoding="utf-8"))
        except ValueError as e:
            bad.append((name, f"not valid JSON: {e}"))
            continue
        for pid, t in got.items():
            p = catalog.get(pid)
            if not p or not isinstance(t, dict):
                bad.append((pid, "not in the catalog" if not p else "not an object"))
                continue
            if set(t) == {"n"}:                          # a title for texts we already have
                own = current(texts, pid, p["title"])
                errs = ["has no current texts"] if not own else title_problems(t["n"])
                new = dict(own or {}, n=t["n"].strip())
            else:
                errs = problems(p, t)
                new = {"d": (t.get("d") or "").strip(), "w": (t.get("w") or "").strip(), "t": p["title"]}
                if t.get("n"):
                    new["n"] = t["n"].strip()
            if errs:
                bad.append((pid, "; ".join(errs)))
                continue
            by_cc.setdefault(p["country"], {})[pid] = new
            ok += 1
    for cc, new in by_cc.items():
        path = os.path.join(CONTENT, f"{cc}.json")
        old = json.load(open(path, encoding="utf-8")) if os.path.exists(path) else {}
        old.update(new)
        save(cc, old)
    print(f"stored {ok} product texts ({', '.join(f'{cc} {len(v)}' for cc, v in sorted(by_cc.items()))}); refused {len(bad)}")
    for pid, why in bad[:40]:
        print(f"  refused {pid}: {why}")
    return ok, bad


def prune():
    catalog = {p["id"] for p in json.load(open(CATALOG, encoding="utf-8"))}
    gone = 0
    for name in sorted(os.listdir(CONTENT)) if os.path.isdir(CONTENT) else []:
        if not name.endswith(".json"):
            continue
        texts = json.load(open(os.path.join(CONTENT, name), encoding="utf-8"))
        keep = {k: v for k, v in texts.items() if k in catalog}
        gone += len(texts) - len(keep)
        if len(keep) != len(texts):
            save(name[:-5], keep)
    print(f"pruned the texts of {gone} products that left the catalog")
    return gone


# ---------------------------------------------------------------- static product pages
NEW = re.compile(r"\s*(new|neu|nieuw|ny|nouveau|neuf|nuovo|nuevo|novo|nowy|uusi|nou)\b", re.I)


SHARD = 3                                     # id characters that name a dist/pdata file: 16**3 = 4096 files at most
SITEMAP_URLS = 40000                          # a sitemap takes at most 50000


def build_pages(dest, render, items, appears, countries, labels):
    """The page of every product that has our texts (item["od"], item["why"], our title item["on"]):
    dist/pdata/<id[:SHARD]>.json = {id: {"c": country, "h": head, "b": body, "d": our description, "w": why}}
    and dist/pdata/shell-<CC>.tpl, the page with <!--HEAD-->, <!--PRODUCT--> and PRODUCT_ID in place of
    the product (functions/p/[[path]].js serves /p/<id>/ from them; the app reads "d" and "w").
    appears: {product id: [(list url, list heading)]}. Returns the sitemaps' names."""
    import shutil
    import blog_pages
    shutil.rmtree(os.path.join(dest, "p"), ignore_errors=True)        # the pages were files until December 2026
    root = os.path.join(dest, "pdata")
    shutil.rmtree(root, ignore_errors=True)
    os.makedirs(root)
    urls, shards = [], {}
    for it in items:
        if not it.get("od"):
            continue
        cc, lang = it["c"], countries[it["c"]]["lang"]
        name = it.get("on") or it["t"]
        url = f"{SITE}/p/{it['id']}/"
        imgs = ([it["i"]] if it.get("i") else []) + list(it.get("imgs") or [])
        gallery = (f'<div class="gallery"><div class="main"><img id="g-main" src="{esc(imgs[0])}" alt="{esc(name)}"></div></div>' if imgs
                   else f'<div class="gallery"><div class="main emoji">{icons.use("gift")}</div></div>')
        chips = "".join(f'<span class="chip {f}">{esc(labels.get(l, {}).get(lang, l))}</span>' for f, ls in (it.get("lab") or {}).items() for l in ls if l != "unisex")
        lists = "".join(f'<a class="chip-link" href="{u}">{esc(h)}</a>' for u, h in appears.get(it["id"], [])[:6])
        deal, det = it.get("dl") or {}, it.get("det") or {}
        voucher = (f'<div class="voucher">{icons.use("deal")}<span>{f"<b><code>{esc(deal["code"])}</code></b>" if deal.get("code") else ""}'
                   f'<small>{esc(deal["text"])}</small></span></div>' if deal.get("text") else "")
        body = f"""{gallery}
<div class="info">
<div class="shopline"><span class="badge shop">{esc(it['m'])}</span>{f'<span class="brand">{esc(it["b"])}</span>' if it.get('b') else ''}</div>
<h1>{esc(name)}</h1>
<div class="priceline"><span class="price">{esc(it['pt'])}</span>{f'<s class="was">{esc(it["rt"])}</s>' if it.get('rt') else ''}{f'<span class="off">−{deal["off"]}%</span>' if deal.get('off') else ''}</div>
{voucher}
<a class="cta" href="{esc(it['u'])}" target="_blank" rel="nofollow sponsored noopener">{esc(it['m'])} →</a>
<div class="whygift"><h3>{esc(WHY.get(lang, WHY['en']))}</h3><p>{esc(it['why'])}</p></div>
{f'<div class="fits">{chips}</div>' if chips else ''}
<p class="longdesc">{esc(it['od'])}</p>
{f'<p class="chips"><b>{esc(ALSO.get(lang, ALSO["en"]))}</b> {lists}</p>' if lists else ''}
</div>"""
        # what the shop's feed states and nothing more: stock and the article's numbers only when the feed gives them,
        # the former price as the struck-through price when it lies in the range we show as a reduction
        cur = countries[cc]["currency"]
        offer = {"@type": "Offer", "price": f"{it['p']:.2f}", "priceCurrency": cur, "url": url, "seller": {"@type": "Organization", "name": it["m"]}}
        if deal.get("off") and it.get("rp"):
            offer["priceSpecification"] = {"@type": "UnitPriceSpecification", "priceType": "https://schema.org/StrikethroughPrice",
                                           "price": f"{it['rp']:.2f}", "priceCurrency": cur}
        if det.get("stock"):
            offer["availability"] = "https://schema.org/" + ("InStock" if det["stock"] == "in" else "OutOfStock")
        if NEW.match(det.get("condition") or ""):
            offer["itemCondition"] = "https://schema.org/NewCondition"
        ld = [{"@context": "https://schema.org", "@type": "Product", "name": name, "description": it["od"], "url": url,
               **({"image": imgs[:3]} if imgs else {}), **({"brand": {"@type": "Brand", "name": it["b"]}} if it.get("b") else {}),
               **({"gtin": det["gtin"]} if det.get("gtin") else {}), **({"mpn": det["mpn"]} if det.get("mpn") else {}),
               "offers": offer},
              {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
                  {"@type": "ListItem", "position": 1, "name": "giftdetect.com", "item": f"{SITE}/{cc.lower()}/"},
                  {"@type": "ListItem", "position": 2, "name": name, "item": url}]}]
        title = name if len(name) <= 58 else name[:58].rsplit(" ", 1)[0] + "…"
        desc = it["od"] if len(it["od"]) <= 158 else it["od"][:158].rsplit(" ", 1)[0] + "…"
        head = blog_pages.head(lang, f"{title} | giftdetect.com", desc, url, "", "product", ld)
        if imgs:
            head += f'\n<meta property="og:image" content="{esc(imgs[0])}">'
        shards.setdefault(it["id"][:SHARD], {})[it["id"]] = {"c": cc, "h": head, "b": body, "d": it["od"], "w": it["why"]}
        urls.append(url)
    for key, rows in shards.items():
        json.dump(rows, open(os.path.join(root, f"{key}.json"), "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
    for cc in sorted({it["c"] for it in items}):
        lang = countries[cc]["lang"]
        cfg = {"lang": lang, "country": cc, "fixed": True, "root": f"/{cc.lower()}/", "product": "PRODUCT_ID"}
        open(os.path.join(root, f"shell-{cc}.tpl"), "w", encoding="utf-8").write(render(lang, "<!--HEAD-->", "", cfg, {"product": "<!--PRODUCT-->"}))
    names = []
    for i in range(0, len(urls), SITEMAP_URLS):
        names.append(f"sitemap-products-{len(names) + 1}.xml")
        with open(os.path.join(dest, names[-1]), "w", encoding="utf-8") as f:
            f.write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n')
            f.writelines(f"<url><loc>{u}</loc></url>\n" for u in urls[i:i + SITEMAP_URLS])
            f.write("</urlset>\n")
    print(f"products: {len(urls)} pages with our own texts ({sum(1 for it in items if it.get('on'))} with our title) in {len(shards)} pdata files")
    return names


if __name__ == "__main__":
    args = sys.argv[1:]
    opt = lambda name, default: int(args[args.index(name) + 1]) if name in args else default
    if args[:1] in (["todo"], ["todo-titles"]) and len(args) >= 2:
        todo(args[1], opt("--limit", 600), opt("--batch", 60), titles=args[0] == "todo-titles")
    elif args[:1] == ["merge"] and len(args) >= 2:
        merge(args[1])
    elif args[:1] == ["prune"]:
        prune()
    else:
        sys.exit(__doc__)
