"""Our own product texts: a description in our words and "why it makes a good gift".

The shops' descriptions are the same on every site that reads their feeds. For the products
that our lists show first we keep two texts of our own, written by Claude from the shop's
data and our labels, in content/products/<CC>.json:

    {"<product id>": {"d": "our description", "w": "why it makes a good gift", "t": "<title it was written for>"}}

A product with texts gets a static, indexable page (dist/p/<id>/index.html) and shows the
texts in the product view; the others keep the shop's text and stay out of the index.

    python3 scripts/product_texts.py todo OUT_DIR [--limit 600] [--batch 60]
        writes OUT_DIR/batch-<n>.json: the next products without texts, most visible first
        (from app/data/product_queue.json, which export_static.py writes)
    python3 scripts/product_texts.py merge OUT_DIR
        reads OUT_DIR/out-<n>.json ({"<id>": {"d": ..., "w": ...}}), checks and stores them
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
    """{product id: {"d", "w", "t"}} of every country."""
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


def problems(src, t):
    """Why a written text is refused (empty list: fine)."""
    out = []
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
def todo(out_dir, limit=600, batch=60):
    from app.config import COUNTRIES, format_price
    from app.taxonomy import UI_LABELS
    queue = json.load(open(QUEUE, encoding="utf-8"))
    catalog = {p["id"]: p for p in json.load(open(CATALOG, encoding="utf-8"))}
    texts = load()
    rows = []
    for q in queue:
        p = catalog.get(q["id"])
        if not p or current(texts, p["id"], p["title"]):
            continue
        lang = COUNTRIES[p["country"]]["lang"]
        labels = {f: [UI_LABELS.get(l, {}).get(lang, l) for l in ls if l != "unisex"] for f, ls in (p.get("labels") or {}).items()}
        rows.append({
            "id": p["id"], "country": p["country"], "lang": lang, "title": p["title"],
            "description": " ".join((p.get("description") or "").split())[:900], "brand": p.get("brand", ""),
            "shop": p.get("merchant_name", ""), "category": p.get("category_path") or p.get("category", ""),
            "price": format_price(p["price"], p["country"]), "fits": {f: ls for f, ls in labels.items() if ls}, "lists": q.get("lists", [])[:4],
        })
        if len(rows) >= limit:
            break
    os.makedirs(out_dir, exist_ok=True)
    rows.sort(key=lambda r: r["lang"])                       # one language per batch where possible
    n = 0
    for i in range(0, len(rows), batch):
        n += 1
        json.dump(rows[i:i + batch], open(os.path.join(out_dir, f"batch-{n}.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"{len(rows)} products without texts in {n} batches ({out_dir}/batch-<n>.json); {sum(1 for q in queue if q['id'] in texts)} of {len(queue)} queued products have texts")
    return n


def merge(out_dir):
    catalog = {p["id"]: p for p in json.load(open(CATALOG, encoding="utf-8"))}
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
            errs = ["not in the catalog"] if not p else problems(p, t) if isinstance(t, dict) else ["not an object"]
            if errs:
                bad.append((pid, "; ".join(errs)))
                continue
            by_cc.setdefault(p["country"], {})[pid] = {"d": t["d"].strip(), "w": t["w"].strip(), "t": p["title"]}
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


def build_pages(dest, render, items, appears, countries, labels):
    """dist/p/<id>/index.html for every product that has our texts (item["od"], item["why"]);
    appears: {product id: [(list url, list heading)]}. Returns the sitemap's name or None."""
    import shutil
    import blog_pages
    root = os.path.join(dest, "p")
    shutil.rmtree(root, ignore_errors=True)
    urls = []
    for it in items:
        if not it.get("od"):
            continue
        cc, lang = it["c"], countries[it["c"]]["lang"]
        url = f"{SITE}/p/{it['id']}/"
        imgs = ([it["i"]] if it.get("i") else []) + list(it.get("imgs") or [])
        gallery = (f'<div class="gallery"><div class="main"><img id="g-main" src="{esc(imgs[0])}" alt="{esc(it["t"])}"></div></div>' if imgs
                   else f'<div class="gallery"><div class="main emoji">{icons.use("gift")}</div></div>')
        chips = "".join(f'<span class="chip {f}">{esc(labels.get(l, {}).get(lang, l))}</span>' for f, ls in (it.get("lab") or {}).items() for l in ls if l != "unisex")
        lists = "".join(f'<a class="chip-link" href="{u}">{esc(h)}</a>' for u, h in appears.get(it["id"], [])[:6])
        deal, det = it.get("dl") or {}, it.get("det") or {}
        voucher = (f'<div class="voucher">{icons.use("deal")}<span>{f"<b><code>{esc(deal["code"])}</code></b>" if deal.get("code") else ""}'
                   f'<small>{esc(deal["text"])}</small></span></div>' if deal.get("text") else "")
        body = f"""{gallery}
<div class="info">
<div class="shopline"><span class="badge shop">{esc(it['m'])}</span>{f'<span class="brand">{esc(it["b"])}</span>' if it.get('b') else ''}</div>
<h1>{esc(it['t'])}</h1>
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
        ld = [{"@context": "https://schema.org", "@type": "Product", "name": it["t"], "description": it["od"], "url": url,
               **({"image": imgs[:3]} if imgs else {}), **({"brand": {"@type": "Brand", "name": it["b"]}} if it.get("b") else {}),
               **({"gtin": det["gtin"]} if det.get("gtin") else {}), **({"mpn": det["mpn"]} if det.get("mpn") else {}),
               "offers": offer},
              {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
                  {"@type": "ListItem", "position": 1, "name": "giftdetect.com", "item": f"{SITE}/{cc.lower()}/"},
                  {"@type": "ListItem", "position": 2, "name": it["t"], "item": url}]}]
        title = it["t"] if len(it["t"]) <= 58 else it["t"][:58].rsplit(" ", 1)[0] + "…"
        desc = it["od"] if len(it["od"]) <= 158 else it["od"][:158].rsplit(" ", 1)[0] + "…"
        head = blog_pages.head(lang, f"{title} | giftdetect.com", desc, url, "", "product", ld)
        if imgs:
            head += f'\n<meta property="og:image" content="{esc(imgs[0])}">'
        cfg = {"lang": lang, "country": cc, "fixed": True, "root": f"/{cc.lower()}/", "product": it["id"]}
        path = os.path.join(root, it["id"], "index.html")
        os.makedirs(os.path.dirname(path), exist_ok=True)
        open(path, "w", encoding="utf-8").write(render(lang, head, "", cfg, {"product": body}))
        urls.append(url)
    if not urls:
        return None
    with open(os.path.join(dest, "sitemap-products.xml"), "w", encoding="utf-8") as f:
        f.write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n')
        f.writelines(f"<url><loc>{u}</loc></url>\n" for u in urls)
        f.write("</urlset>\n")
    print(f"products: {len(urls)} pages with our own texts")
    return "sitemap-products.xml"


if __name__ == "__main__":
    args = sys.argv[1:]
    opt = lambda name, default: int(args[args.index(name) + 1]) if name in args else default
    if args[:1] == ["todo"] and len(args) >= 2:
        todo(args[1], opt("--limit", 600), opt("--batch", 60))
    elif args[:1] == ["merge"] and len(args) >= 2:
        merge(args[1])
    elif args[:1] == ["prune"]:
        prune()
    else:
        sys.exit(__doc__)
