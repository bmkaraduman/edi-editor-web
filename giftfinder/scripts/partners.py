"""Partner shops without a feed: products we show by hand, each linking to the shop's own post.

content/partners/<name>.json (README.md, "Partner mağazalar"): the shop's Instagram profile, the
countries it is shown in, the texts of its module per language and its products (Instagram post
code, picture content/partners/<name>/img/<code>.jpg, title and description per language, the
categories and labels it fits, search words). Used in two places:

  module(cc, lang)   the "personalised gifts" row on the country's home page (list_pages.showcase)
  cards(cc, lang)    the same products for data.json; web/provider_static.js puts the ones that fit
                     a search above its results

Every link opens the Instagram post in a new tab. The products have no price and no page of ours.
"""
import html
import json
import os
import shutil

HERE = os.path.dirname(os.path.abspath(__file__))
CONTENT = os.path.join(HERE, "..", "content", "partners")
esc = lambda s: html.escape(str(s), quote=True)


def load():
    out = []
    for name in sorted(os.listdir(CONTENT)) if os.path.isdir(CONTENT) else []:
        if name.endswith(".json"):
            out.append(dict(json.load(open(os.path.join(CONTENT, name), encoding="utf-8")), key=name[:-5]))
    return out


def copy_images(dest):
    """dist/partners/<name>/<code>.jpg"""
    shutil.rmtree(os.path.join(dest, "partners"), ignore_errors=True)
    for p in load():
        src = os.path.join(CONTENT, p["key"], "img")
        os.makedirs(os.path.join(dest, "partners", p["key"]))
        for prod in p["products"]:
            shutil.copy(os.path.join(src, prod["code"] + ".jpg"), os.path.join(dest, "partners", p["key"], prod["code"] + ".jpg"))


def cards(cc, lang):
    """The partners' products shown in a country, as the app's cards."""
    out = []
    for p in load():
        if cc not in p["countries"] or lang not in p["heading"]:
            continue
        for prod in p["products"]:
            out.append({"id": f"{p['key']}-{prod['code']}", "title": prod["title"][lang], "description": prod["desc"][lang],
                        "image": f"/partners/{p['key']}/{prod['code']}.jpg", "link": f"https://www.instagram.com/p/{prod['code']}/",
                        "merchant": p["name"], "view": p["view"][lang], "price_text": p["price"][lang],
                        "cat": prod["category"], "labels": prod["labels"], "kw": " ".join([prod["title"][lang], prod.get("kw", "")])})
    return out


def module(cc, lang):
    """The row of a country's home page, or "" when no partner is shown there."""
    out = []
    for p in load():
        if cc not in p["countries"] or lang not in p["heading"]:
            continue
        tiles = "".join(
            f'<a class="pt-card" href="https://www.instagram.com/p/{prod["code"]}/" target="_blank" rel="noopener" data-show="partner" data-partner="{esc(prod["code"])}">'
            f'<span class="pt-pic"><img src="/partners/{p["key"]}/{prod["code"]}.jpg" alt="{esc(prod["title"][lang])}" loading="lazy" width="640" height="640"></span>'
            f'<span class="pt-body"><b>{esc(prod["title"][lang])}</b><small>{esc(p["view"][lang])} →</small></span></a>' for prod in p["products"])
        out.append(f'<section class="partner" aria-labelledby="pt-{p["key"]}"><div class="pt-head"><div><span class="pt-kicker">@{esc(p["handle"])}</span>'
                   f'<h2 id="pt-{p["key"]}">{esc(p["heading"][lang])}</h2><p>{esc(p["sub"][lang])}</p></div>'
                   f'<a class="pt-all" href="{esc(p["profile"])}" target="_blank" rel="noopener" data-show="partner-all">{esc(p["all"][lang])} →</a></div>'
                   f'<div class="pt-row">{tiles}</div></section>')
    return "".join(out)
