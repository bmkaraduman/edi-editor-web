"""Partner shops without a feed: products we show by hand, each linking to the shop's own post.

content/partners/<name>.json (README.md, "Partner mağazalar"): the shop's Instagram profile, the
countries it is shown in, the texts of its module per language and its products (Instagram post
code, picture content/partners/<name>/img/<code>.jpg, title and description per language, the
categories and labels it fits, search words). Used in two places:

  banner(cc, lang)   the "personalised gifts" banner on the country's home page (list_pages.showcase)
  page(cc, lang, …)  the page the banner leads to (/de/personalisierte-geschenke/): a section per shop
  cards(cc, lang)    the same products for data.json; web/provider_static.js puts the ones that fit
                     a search above its results

Every product link opens the Instagram post in a new tab. The products have no price and no page of ours.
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


SITE = "https://giftdetect.com"
SLUG = {"de": "personalisierte-geschenke", "nl": "gepersonaliseerde-cadeaus"}
PAGE = {   # the texts of the page and of the home page's banner
    "de": {"kicker": "Handgemacht & mit Namen", "h1": "Personalisierte Geschenke", "title": "Personalisierte Geschenke: handgemacht mit Namen, Foto oder Wunschmotiv",
           "intro": "Geschenke, die es nur einmal gibt: kleine Werkstätten bedrucken sie mit Namen, Foto oder eigenem Motiv. Such dir etwas aus und bestelle direkt beim Shop auf Instagram.",
           "banner": "Mit Namen, Foto oder Wunschmotiv: Unikate aus kleinen Werkstätten, direkt auf Instagram bestellbar.",
           "cta": "Jetzt entdecken", "count": "{n} Ideen", "follow": "Profil auf Instagram", "how": "So funktioniert es",
           "steps": [("Idee aussuchen", "Stöbere durch die Motive und tippe auf das, was dir gefällt."),
                     ("Nachricht schreiben", "Der Shop nimmt die Bestellung per Nachricht auf Instagram an: Name, Foto oder Motiv einfach mitschicken."),
                     ("Unikat erhalten", "Der Shop bedruckt dein Geschenk und schickt es zu dir.")],
           "note": "Die Shops auf dieser Seite verkaufen selbst: Preis, Lieferzeit und Bezahlung klärst du direkt mit ihnen.", "home": "Zur Geschenksuche"},
    "nl": {"kicker": "Handgemaakt & met naam", "h1": "Gepersonaliseerde cadeaus", "title": "Gepersonaliseerde cadeaus: handgemaakt met naam, foto of eigen ontwerp",
           "intro": "Cadeaus die maar één keer bestaan: kleine ateliers bedrukken ze met een naam, foto of eigen ontwerp. Kies iets uit en bestel rechtstreeks bij de shop op Instagram.",
           "banner": "Met naam, foto of eigen ontwerp: unieke stukken van kleine ateliers, rechtstreeks via Instagram te bestellen.",
           "cta": "Nu ontdekken", "count": "{n} ideeën", "follow": "Profiel op Instagram", "how": "Zo werkt het",
           "steps": [("Idee kiezen", "Blader door de ontwerpen en tik op wat je aanspreekt."),
                     ("Bericht sturen", "De shop neemt bestellingen aan via een bericht op Instagram: stuur de naam, foto of het ontwerp gewoon mee."),
                     ("Uniek cadeau ontvangen", "De shop bedrukt je cadeau en stuurt het naar je toe.")],
           "note": "De shops op deze pagina verkopen zelf: prijs, levertijd en betaling spreek je rechtstreeks met hen af.", "home": "Naar de cadeauzoeker"},
}
# our own drawing for the banner and the page: a mug, a tote bag, a shirt and a framed star map, each with a name on it
ART = """<svg class="pz-art" viewBox="0 0 420 260" role="img" aria-hidden="true" xmlns="http://www.w3.org/2000/svg">
<defs><linearGradient id="pz-g" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#f58529"/><stop offset=".55" stop-color="#dd2a7b"/><stop offset="1" stop-color="#8134af"/></linearGradient></defs>
<g fill="#fff" opacity=".55"><circle cx="36" cy="40" r="5"/><circle cx="392" cy="70" r="4"/><circle cx="210" cy="22" r="3"/><circle cx="300" cy="238" r="4"/><circle cx="96" cy="236" r="3"/></g>
<g transform="rotate(-7 92 150)"><rect x="30" y="74" width="124" height="150" rx="10" fill="#2a2540"/><rect x="42" y="86" width="100" height="126" rx="4" fill="#fff8ef"/>
<circle cx="92" cy="140" r="38" fill="#1d1b2f"/><g fill="#ffd66b"><circle cx="76" cy="126" r="2.4"/><circle cx="92" cy="118" r="1.8"/><circle cx="108" cy="130" r="2.6"/><circle cx="100" cy="150" r="1.8"/><circle cx="80" cy="154" r="2.2"/><circle cx="114" cy="148" r="1.6"/></g>
<path d="M76 126 92 118 108 130 100 150 80 154Z" fill="none" stroke="#ffd66b" stroke-width="1" opacity=".7"/><path d="M92 163c-5-5-9-7-9-11a4.6 4.6 0 0 1 9-2 4.6 4.6 0 0 1 9 2c0 4-4 6-9 11z" fill="#ff4d6d"/>
<text x="92" y="202" text-anchor="middle" font-family="Outfit,Manrope,sans-serif" font-weight="700" font-size="13" fill="#2a2540">Lena &amp; Tom</text></g>
<g transform="rotate(5 232 120)"><path d="M190 62l26-16c4 9 28 9 32 0l26 16 22 30-22 16-10-12v92h-64V96l-10 12-22-16z" fill="#fff" stroke="#e8dff0" stroke-width="2"/>
<text x="232" y="150" text-anchor="middle" font-family="Outfit,Manrope,sans-serif" font-weight="800" font-size="52" fill="url(#pz-g)">7</text>
<text x="232" y="98" text-anchor="middle" font-family="Outfit,Manrope,sans-serif" font-weight="800" font-size="15" letter-spacing="2" fill="#2a2540">EMMA</text></g>
<g transform="rotate(-4 348 176)"><path d="M322 120c0-34 52-34 52 0" fill="none" stroke="#c99a5b" stroke-width="7" stroke-linecap="round"/><path d="M300 118h96l8 112h-112z" fill="#f6e7cf"/>
<path d="M348 196c-13-12-23-18-23-29a11.5 11.500 0 0 1 23-5 11.5 11.5 0 0 1 23 5c0 11-10 17-23 29z" fill="#ff4d6d"/>
<text x="348" y="218" text-anchor="middle" font-family="Outfit,Manrope,sans-serif" font-weight="800" font-size="15" fill="#2a2540">Mia</text></g>
<g transform="rotate(8 176 214)"><path d="M214 196c22 0 22 30 0 30" fill="none" stroke="#fff" stroke-width="8"/><rect x="140" y="184" width="78" height="62" rx="9" fill="#fff"/>
<text x="179" y="222" text-anchor="middle" font-family="Outfit,Manrope,sans-serif" font-weight="800" font-size="17" fill="url(#pz-g)">Papa</text></g>
</svg>"""
fill = lambda s, **kw: s.format(**kw)


def url(cc, lang):
    return f"/{cc.lower()}/{SLUG[lang]}/"


def shown(cc, lang):
    return [p for p in load() if cc in p["countries"] and lang in p["heading"] and lang in PAGE]


def banner(cc, lang):
    """The banner on a country's home page: our drawing, three of the photos and the way to the page."""
    ps = shown(cc, lang)
    if not ps:
        return ""
    T, prods = PAGE[lang], [(p, prod) for p in ps for prod in p["products"]]
    pics = "".join(f'<img src="/partners/{p["key"]}/{prod["code"]}.jpg" alt="" loading="lazy" width="640" height="640">' for p, prod in prods[:3])
    return (f'<a class="pz-banner" href="{url(cc, lang)}" data-show="personalised">{ART}'
            f'<span class="pz-text"><span class="pz-kicker">{esc(T["kicker"])}</span><strong class="pz-title">{esc(T["h1"])}</strong>'
            f'<span class="pz-sub">{esc(T["banner"])}</span><span class="pz-foot"><span class="pz-cta">{esc(T["cta"])} →</span>'
            f'<span class="pz-pics" aria-hidden="true">{pics}</span><small>{esc(fill(T["count"], n=len(prods)))}</small></span></span></a>')


def page(cc, lang, alternates):
    """The page of a country's personalised gifts: (head parts, html) or None. alternates: {(lang, cc): url}.
    One section per partner shop, so further Instagram shops only need their file in content/partners."""
    ps = shown(cc, lang)
    if not ps:
        return None
    T = PAGE[lang]
    sections = []
    for p in ps:
        cards = "".join(
            f'<a class="pz-card" href="https://www.instagram.com/p/{prod["code"]}/" target="_blank" rel="noopener" data-partner="{esc(prod["code"])}">'
            f'<span class="pz-pic"><img src="/partners/{p["key"]}/{prod["code"]}.jpg" alt="{esc(prod["title"][lang])}" loading="{"eager" if i < 4 else "lazy"}" width="640" height="640">'
            f'<span class="pz-insta">Instagram</span></span>'
            f'<span class="pz-body"><b>{esc(prod["title"][lang])}</b><span>{esc(prod["desc"][lang])}</span><small>{esc(p["view"][lang])} →</small></span></a>'
            for i, prod in enumerate(p["products"]))
        sections.append(f'<section class="pz-shop" id="{p["key"]}"><header class="pz-shophead"><span class="pz-avatar" aria-hidden="true">{esc(p["name"][:1])}</span>'
                        f'<div><h2>{esc(p["name"])}</h2><p><b>@{esc(p["handle"])}</b> · {esc(p["sub"][lang])}</p></div>'
                        f'<a class="pz-follow" href="{esc(p["profile"])}" target="_blank" rel="noopener">{esc(T["follow"])} →</a></header>'
                        f'<div class="pz-grid">{cards}</div></section>')
    steps = "".join(f'<li><span class="pz-num">{i + 1}</span><b>{esc(h)}</b><span>{esc(d)}</span></li>' for i, (h, d) in enumerate(T["steps"]))
    html_ = (f'<div class="blog gutter" id="blog-wrap"><div class="list-in pz-page">'
             f'<header class="pz-hero"><div class="pz-herotext"><span class="pz-kicker">{esc(T["kicker"])}</span><h1>{esc(T["h1"])}</h1><p>{esc(T["intro"])}</p></div>{ART}</header>'
             f'<section class="pz-how"><h2>{esc(T["how"])}</h2><ol>{steps}</ol></section>{"".join(sections)}'
             f'<p class="pz-note">{esc(T["note"])}</p><p class="chips"><a class="chip-link" href="/{cc.lower()}/">{esc(T["home"])}</a></p></div></div>')
    first = ps[0]
    return {"title": f'{T["title"]} | giftdetect.com', "description": T["intro"], "url": SITE + url(cc, lang),
            "image": f'{SITE}/partners/{first["key"]}/{first["products"][0]["code"]}.jpg',
            "ld": [{"@context": "https://schema.org", "@type": "CollectionPage", "name": T["h1"], "description": T["intro"], "url": SITE + url(cc, lang), "inLanguage": lang}],
            "alternates": alternates, "html": html_}


def pages(countries):
    """{(cc, lang): url path} of every country that has a page."""
    return {(cc, c["lang"]): url(cc, c["lang"]) for cc, c in countries.items() if c["lang"] in SLUG and shown(cc, c["lang"])}
