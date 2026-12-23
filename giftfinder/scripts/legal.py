"""The legal pages of the countries where we sell personalised gifts ourselves (DE, NL, BE):
/<cc>/impressum/, /<cc>/datenschutz/, /<cc>/widerruf/, /<cc>/agb/ from content/legal/<lang>.json and the
seller's details in content/legal/seller.json (content/legal/README.md). While a detail is missing
the pages show its placeholder and a "draft" line, and stay out of the index.
"""
import html
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
CONTENT = os.path.join(HERE, "..", "content", "legal")
SITE = "https://giftdetect.com"
NEEDED = ("name", "owner", "street", "city", "country", "email", "delivery_days")
esc = lambda s: html.escape(str(s), quote=True)


def pages(cc, lang):
    """[(path, title, description, html, complete)] or [] when the language has no texts."""
    path = os.path.join(CONTENT, f"{lang}.json")
    if not os.path.exists(path):
        return []
    T, seller = json.load(open(path, encoding="utf-8")), json.load(open(os.path.join(CONTENT, "seller.json"), encoding="utf-8"))
    complete = all(seller.get(k) for k in NEEDED) and bool(seller.get("small_business") or seller.get("vat"))
    vals = {k: seller.get(k) or T["missing"].get(k, "") for k in ("name", "owner", "street", "city", "country", "email", "phone", "delivery_days")}
    vals["country"] = T.get("countries", {}).get(vals["country"], vals["country"])      # the country in the page's language
    vals["vat_line"] = T["vat_small"] if seller.get("small_business") else T["vat_id"].format(vat=seller["vat"]) if seller.get("vat") else T["vat_none"]
    nav = " · ".join(f'<a href="/{cc.lower()}/{slug}/">{esc(p["title"])}</a>' for slug, p in T["pages"].items())
    out = []
    for slug, p in T["pages"].items():
        body = "".join(f'<h2>{esc(h)}</h2><p>{esc(text.format(**vals)).replace(chr(10), "<br>")}</p>' for h, text in p["body"])
        page = (f'<div class="blog gutter" id="blog-wrap"><div class="blog-in"><article class="post legal"><h1>{esc(p["title"])}</h1>'
                f'{"" if complete else f"""<p class="legal-draft">{esc(T["draft"])}</p>"""}{body}<p class="legal-nav">{nav}</p></article></div></div>')
        out.append((f"/{cc.lower()}/{slug}/", f'{p["title"]} | giftdetect.com', p["title"], page, complete))
    return out
