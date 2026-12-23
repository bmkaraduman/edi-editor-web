"""Partner shops without a feed: products we show by hand, each linking to the shop's own post.

content/partners/<name>.json (README.md, "Partner mağazalar"): the shop's Instagram profile, the
countries it is shown in, the texts of its module per language and its products (Instagram post
code, picture content/partners/<name>/img/<code>.jpg, title and description per language, the
categories and labels it fits, search words). Used in two places:

  banner(cc, lang)   the "personalised gifts" banner on the country's home page (list_pages.showcase)
  page(cc, lang, …)  the page the banner leads to (/de/personalisierte-geschenke/): a section per shop
  cards(cc, lang)    the same products for data.json; web/provider_static.js puts the ones that fit
                     a search above its results

Every product has a page of ours (product_page) with the design and the checkout. A shop with "own": true
(content/partners/studio.json) sells blank products the customer designs: each has a "base" (our drawing with
{color}, the print area in the drawing's 600x600 units, colours, sizes) instead of an Instagram post.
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
    return sorted(out, key=lambda p: (p.get("order", 9), p["key"]))


def pic(p, prod):
    return f'/partners/{p["key"]}/{prod["code"]}.jpg'


def copy_images(dest):
    """dist/partners/<name>/<code>.jpg, and for the checkout: dist/partners/products.json (what functions/api/shop
    may sell: {code: {"title": {lang: ...}, "partner": name}}) and dist/partners/shop.js (web/shop.js)."""
    shutil.rmtree(os.path.join(dest, "partners"), ignore_errors=True)
    os.makedirs(os.path.join(dest, "partners"))
    json.dump({prod["code"]: {"title": prod["title"], "partner": p["key"], "image": pic(p, prod), "own": bool(prod.get("base"))} for p in load() for prod in p["products"]},
              open(os.path.join(dest, "partners", "products.json"), "w", encoding="utf-8"), ensure_ascii=False)
    shutil.copy(os.path.join(HERE, "..", "web", "shop.js"), os.path.join(dest, "partners", "shop.js"))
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
                        "image": f"/partners/{p['key']}/{prod['code']}.jpg", "link": product_url(cc, lang, prod),
                        "merchant": p["name"], "view": PAGE[lang]["shop"]["design"], "price_text": "",
                        "cat": prod["category"], "labels": prod["labels"], "kw": " ".join([prod["title"][lang], prod.get("kw", "")])})
    return out


SITE = "https://giftdetect.com"
SLUG = {"de": "personalisierte-geschenke", "nl": "gepersonaliseerde-cadeaus"}
PAGE = {   # the texts of the page and of the home page's banner
    "de": {"kicker": "Handgemacht & mit Namen", "h1": "Personalisierte Geschenke", "title": "Personalisierte Geschenke: handgemacht mit Namen, Foto oder Wunschmotiv",
           "intro": "Geschenke, die es nur einmal gibt: kleine Werkstätten bedrucken sie mit Namen, Foto oder eigenem Motiv. Such dir etwas aus und bestelle direkt beim Shop auf Instagram.",
           "banner": "Mit Namen, Foto oder Wunschmotiv: Unikate aus kleinen Werkstätten, direkt auf Instagram bestellbar.",
           "cta": "Jetzt entdecken", "snaps": ["mit Namen", "mit Foto", "dein Motiv"], "count": "{n} Ideen", "follow": "Profil auf Instagram", "how": "So funktioniert es",
           "steps": [("Idee aussuchen", "Stöbere durch die Motive und tippe auf das, was dir gefällt."),
                     ("Nachricht schreiben", "Der Shop nimmt die Bestellung per Nachricht auf Instagram an: Name, Foto oder Motiv einfach mitschicken."),
                     ("Unikat erhalten", "Der Shop bedruckt dein Geschenk und schickt es zu dir.")],
           "note": "Hergestellt und verschickt werden die Geschenke von den Shops selbst. Fragen zu Motiv, Größe und Lieferzeit beantwortet der Shop auf Instagram.", "home": "Zur Geschenksuche",
           "shop": {"by": "von {name}", "design": "Dein Design", "m_text": "Text", "m_image": "Bild", "text_label": "Dein Text (Name, Datum, Nummer …)", "text_ph": "z. B. Emma · 7",
                    "image_label": "Dein Bild (JPG, PNG oder WebP, höchstens 6 MB)", "image_pick": "Bild auswählen", "image_change": "Anderes Bild wählen", "note_label": "Wünsche (Größe, Farbe, Motiv …)",
                    "preview": "Vorschau deines Designs", "insta": "Per Instagram anfragen", "pay": "Mit PayPal kaufen", "or": "oder",
                    "price_ship": "zzgl. {p} Versand", "price_free": "Versand inklusive", "ship_to": "Lieferung nach Deutschland, in die Niederlande und nach Belgien.",
                    "legal": "Mit dem Kauf akzeptierst du die {agb} und die {widerruf}. Informationen zur Datenverarbeitung: {datenschutz}.", "soon": "Der Kauf mit PayPal ist bald verfügbar. Bis dahin nimmt der Shop Bestellungen per Instagram an.",
                    "need_text": "Bitte gib zuerst deinen Text ein.", "need_image": "Bitte wähle zuerst ein Bild aus.", "uploading": "Bild wird hochgeladen …", "bad_image": "Dieses Bild konnte nicht hochgeladen werden (JPG, PNG oder WebP, höchstens 6 MB).",
                    "bad_country": "Wir liefern nur nach Deutschland, in die Niederlande und nach Belgien.", "failed": "Die Zahlung konnte nicht abgeschlossen werden. Es wurde nichts abgebucht; bitte versuche es noch einmal.",
                    "thanks": "Danke für deine Bestellung!", "thanks_sub": "Bestellnummer {id}. Der Shop meldet sich, falls es Fragen zu deinem Design gibt.", "back": "Alle personalisierten Geschenke", "more": "Weitere Ideen",
                    "color": "Farbe", "size": "Größe", "size_pick": "Bitte wählen", "need_size": "Bitte wähle zuerst eine Größe.", "text_color": "Textfarbe",
                    "bg": "Hintergrund entfernen", "bg_tol": "Stärke", "bg_hint": "Funktioniert am besten bei einfarbigem Hintergrund, zum Beispiel bei Logos und Zeichnungen.",
                    "scale": "Größe des Motivs", "drag": "Zieh dein Motiv in der Vorschau an die gewünschte Stelle.", "mock": "Vorschau: {title}",
                    "mock_note": "Die Vorschau dient der Orientierung; Farben und Position können im Druck leicht abweichen.", "making": "Vorschau wird gespeichert …"}},
    "nl": {"kicker": "Handgemaakt & met naam", "h1": "Gepersonaliseerde cadeaus", "title": "Gepersonaliseerde cadeaus: handgemaakt met naam, foto of eigen ontwerp",
           "intro": "Cadeaus die maar één keer bestaan: kleine ateliers bedrukken ze met een naam, foto of eigen ontwerp. Kies iets uit en bestel rechtstreeks bij de shop op Instagram.",
           "banner": "Met naam, foto of eigen ontwerp: unieke stukken van kleine ateliers, rechtstreeks via Instagram te bestellen.",
           "cta": "Nu ontdekken", "snaps": ["met naam", "met foto", "jouw ontwerp"], "count": "{n} ideeën", "follow": "Profiel op Instagram", "how": "Zo werkt het",
           "steps": [("Idee kiezen", "Blader door de ontwerpen en tik op wat je aanspreekt."),
                     ("Bericht sturen", "De shop neemt bestellingen aan via een bericht op Instagram: stuur de naam, foto of het ontwerp gewoon mee."),
                     ("Uniek cadeau ontvangen", "De shop bedrukt je cadeau en stuurt het naar je toe.")],
           "note": "De cadeaus worden door de shops zelf gemaakt en verstuurd. Vragen over ontwerp, maat en levertijd beantwoordt de shop op Instagram.", "home": "Naar de cadeauzoeker",
           "shop": {"by": "van {name}", "design": "Jouw ontwerp", "m_text": "Tekst", "m_image": "Afbeelding", "text_label": "Jouw tekst (naam, datum, nummer …)", "text_ph": "bijv. Emma · 7",
                    "image_label": "Jouw afbeelding (JPG, PNG of WebP, maximaal 6 MB)", "image_pick": "Afbeelding kiezen", "image_change": "Andere afbeelding kiezen", "note_label": "Wensen (maat, kleur, motief …)",
                    "preview": "Voorbeeld van je ontwerp", "insta": "Vraag aan via Instagram", "pay": "Koop met PayPal", "or": "of",
                    "price_ship": "excl. {p} verzending", "price_free": "Inclusief verzending", "ship_to": "Levering in Duitsland, Nederland en België.",
                    "legal": "Met je aankoop ga je akkoord met de {agb} en het {widerruf}. Informatie over gegevensverwerking: {datenschutz}.", "soon": "Kopen met PayPal is binnenkort mogelijk. Tot dan neemt de shop bestellingen aan via Instagram.",
                    "need_text": "Vul eerst je tekst in.", "need_image": "Kies eerst een afbeelding.", "uploading": "Afbeelding wordt geüpload …", "bad_image": "Deze afbeelding kon niet worden geüpload (JPG, PNG of WebP, maximaal 6 MB).",
                    "bad_country": "We leveren alleen in Duitsland, Nederland en België.", "failed": "De betaling kon niet worden afgerond. Er is niets afgeschreven; probeer het opnieuw.",
                    "thanks": "Bedankt voor je bestelling!", "thanks_sub": "Bestelnummer {id}. De shop neemt contact op als er vragen over je ontwerp zijn.", "back": "Alle gepersonaliseerde cadeaus", "more": "Meer ideeën",
                    "color": "Kleur", "size": "Maat", "size_pick": "Maak een keuze", "need_size": "Kies eerst een maat.", "text_color": "Tekstkleur",
                    "bg": "Achtergrond verwijderen", "bg_tol": "Sterkte", "bg_hint": "Werkt het best bij een egale achtergrond, bijvoorbeeld bij logo's en tekeningen.",
                    "scale": "Grootte van het ontwerp", "drag": "Sleep je ontwerp in het voorbeeld naar de gewenste plek.", "mock": "Voorbeeld: {title}",
                    "mock_note": "Het voorbeeld is ter oriëntatie; kleuren en positie kunnen in druk iets afwijken.", "making": "Voorbeeld wordt opgeslagen …"}},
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


def product_url(cc, lang, prod):
    return f"{url(cc, lang)}{prod['slug'][lang]}/"


LEGAL = {"de": {"agb": ("AGB", "agb"), "widerruf": ("Widerrufsbelehrung", "widerruf"), "datenschutz": ("Datenschutzerklärung", "datenschutz"), "impressum": ("Impressum", "impressum")},
         "nl": {"agb": ("algemene voorwaarden", "agb"), "widerruf": ("herroepingsrecht", "widerruf"), "datenschutz": ("privacyverklaring", "datenschutz"), "impressum": ("colofon", "impressum")}}
legal_url = lambda cc, name: f"/{cc.lower()}/{name}/"


def product_page(cc, lang, p, prod, alternates):
    """The page of one product: photo, our title and description, the design (a text or a picture of the
    customer's own) and the two ways to order: a message on Instagram or PayPal (web/shop.js, functions/api/shop)."""
    T, S = PAGE[lang], PAGE[lang]["shop"]
    img, here, base = pic(p, prod), SITE + product_url(cc, lang, prod), prod.get("base")
    links = {k: f'<a href="{legal_url(cc, slug)}">{esc(name)}</a>' for k, (name, slug) in LEGAL[lang].items()}
    others = "".join(
        f'<a class="pz-card" href="{product_url(cc, lang, o)}"><span class="pz-pic"><img src="{pic(p, o)}" alt="{esc(o["title"][lang])}" loading="lazy" width="640" height="640"></span>'
        f'<span class="pz-body"><b>{esc(o["title"][lang])}</b><small>{esc(S["design"])} →</small></span></a>' for o in p["products"] if o["code"] != prod["code"])
    cfg = {"code": prod["code"], "cc": cc, "lang": lang, "mode": prod.get("design", "text"), "locale": "nl_NL" if lang == "nl" else "de_DE",
           "t": {k: S[k] for k in ("price_ship", "price_free", "need_text", "need_image", "uploading", "bad_image", "bad_country", "failed", "thanks", "thanks_sub", "image_pick", "image_change", "soon", "need_size", "making")}}
    stage = (f'<div class="pz-photo"><img src="{img}" alt="{esc(prod["title"][lang])}" width="640" height="640"><span class="pz-insta">Instagram</span></div>\n'
             f'<div class="pz-preview" id="pz-preview" hidden><small>{esc(S["preview"])}</small><div class="pz-preview-box" id="pz-preview-box"></div></div>')
    first = tcolor = bgcut = scale = ""
    if base:                                 # a blank product: the design is drawn on our mockup (web/shop.js)
        cfg["base"] = {"art": base["art"], "area": base["area"], "sizes": base.get("sizes", []),
                       "colors": [{"id": c["id"], "hex": c["hex"], "name": c["name"][lang]} for c in base["colors"]]}
        stage = (f'<div class="pz-mock"><canvas id="pz-canvas" width="900" height="900" role="img" aria-label="{esc(fill(S["mock"], title=prod["title"][lang]))}"></canvas></div>'
                 f'<p class="pz-mocknote"><b>{esc(S["drag"])}</b> {esc(S["mock_note"])}</p>')
        if len(base["colors"]) > 1:
            first += (f'<div class="pz-field"><span>{esc(S["color"])}: <b id="pz-color-name"></b></span><div class="pz-swatches" id="pz-colors">'
                      + "".join(f'<button type="button" data-color="{c["id"]}" style="--c:{c["hex"]}" title="{esc(c["name"][lang])}" aria-label="{esc(c["name"][lang])}"></button>' for c in base["colors"]) + '</div></div>\n')
        if base.get("sizes"):
            first += (f'<label class="pz-field"><span>{esc(S["size"])}</span><select id="pz-size"><option value="">{esc(S["size_pick"])}</option>'
                      + "".join(f'<option>{esc(x)}</option>' for x in base["sizes"]) + '</select></label>\n')
        tcolor = (f'<div class="pz-field" data-for="text"><span>{esc(S["text_color"])}</span><div class="pz-swatches" id="pz-tcolors">'
                  + "".join(f'<button type="button" data-color="{h}" style="--c:{h}" aria-label="{h}"></button>' for h in ("#1f1f23", "#ffffff", "#c62828", "#1f4fd8", "#2e7d5b", "#e0a100", "#dd2a7b")) + '</div></div>\n')
        bgcut = (f'<div class="pz-field" data-for="image"><label class="pz-check"><input type="checkbox" id="pz-bg"> {esc(S["bg"])}</label>'
                 f'<label class="pz-range" id="pz-tol-row" hidden><span>{esc(S["bg_tol"])}</span><input type="range" id="pz-tol" min="2" max="60" value="14"></label><small>{esc(S["bg_hint"])}</small></div>\n')
        scale = f'<label class="pz-field pz-range"><span>{esc(S["scale"])}</span><input type="range" id="pz-scale" min="25" max="100" value="80"></label>\n'
    html_ = f"""<div class="blog gutter" id="blog-wrap"><div class="list-in pz-page">
<nav class="crumbs" aria-label="breadcrumb"><a href="/{cc.lower()}/">giftdetect.com</a><span>›</span><a href="{url(cc, lang)}">{esc(T["h1"])}</a><span>›</span><span aria-current="page">{esc(prod["title"][lang])}</span></nav>
<article class="pz-product" id="pz-product">
<div class="pz-stage">{stage}</div>
<div class="pz-info">
<p class="pz-by"><span class="pz-avatar sm" aria-hidden="true">{esc(p["name"][:1])}</span>{esc(fill(S["by"], name=p["name"]))} · <a href="{esc(p["profile"])}" target="_blank" rel="noopener">@{esc(p["handle"])}</a></p>
<h1>{esc(prod["h1"][lang])}</h1>
<p class="pz-price" id="pz-price" hidden><b id="pz-amount"></b> <small id="pz-ship"></small></p>
<p class="pz-long">{esc(prod["long"][lang])}</p>
<form class="pz-design" id="pz-design" onsubmit="return false">
<h2>{esc(S["design"])}</h2>
{first}<div class="pz-modes" role="tablist"><button type="button" role="tab" data-mode="text">{esc(S["m_text"])}</button><button type="button" role="tab" data-mode="image">{esc(S["m_image"])}</button></div>
<label class="pz-field" data-for="text"><span>{esc(S["text_label"])}</span><textarea id="pz-text" rows="2" maxlength="300" placeholder="{esc(S["text_ph"])}"></textarea></label>
{tcolor}<div class="pz-field" data-for="image"><span>{esc(S["image_label"])}</span><label class="pz-file"><input type="file" id="pz-file" accept="image/jpeg,image/png,image/webp"><b id="pz-file-name">{esc(S["image_pick"])}</b></label></div>
{bgcut}{scale}<label class="pz-field"><span>{esc(S["note_label"])}</span><textarea id="pz-note" rows="2" maxlength="600"></textarea></label>
</form>
<p class="pz-msg" id="pz-msg" role="status" hidden></p>
<div class="pz-buy">
<a class="pz-btn insta" href="{esc(p.get("dm") or p["profile"])}" target="_blank" rel="noopener" id="pz-dm">{esc(S["insta"])}</a>
<div class="pz-or" id="pz-or" hidden><span>{esc(S["or"])}</span></div>
<div class="pz-paypal" id="pz-paypal" hidden><b>{esc(S["pay"])}</b><div id="pz-paypal-buttons"></div>
<p class="pz-legal">{fill(esc(S["legal"]), **links)} {esc(S["ship_to"])}</p></div>
<p class="pz-soon" id="pz-soon" hidden>{esc(S["soon"])}</p>
</div>
{"" if base else f'''<p class="pz-post"><a href="https://www.instagram.com/p/{prod["code"]}/" target="_blank" rel="noopener">{esc(p["view"][lang])} →</a></p>'''}
</div></article>
<section class="pz-shop"><header class="pz-shophead"><div><h2>{esc(S["more"])}</h2></div><a class="pz-follow" href="{url(cc, lang)}">{esc(S["back"])} →</a></header><div class="pz-grid">{others}</div></section>
<p class="pz-note">{esc(T["note"])} · {links["impressum"]}</p>
</div></div>
<script>window.PZ={json.dumps(cfg, ensure_ascii=False)};</script><script src="/partners/shop.js" defer></script>"""
    title = prod["h1"][lang]
    return {"title": f'{title if len(title) <= 60 else prod["title"][lang]} | giftdetect.com', "description": prod["long"][lang][:155].rsplit(" ", 1)[0] + "…", "url": here,
            "image": SITE + img, "alternates": alternates, "html": html_,
            "ld": [{"@context": "https://schema.org", "@type": "Product", "name": title, "description": prod["long"][lang], "image": SITE + img, "url": here,
                    "brand": {"@type": "Brand", "name": p["name"]}},
                   {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
                       {"@type": "ListItem", "position": 1, "name": "giftdetect.com", "item": f"{SITE}/{cc.lower()}/"},
                       {"@type": "ListItem", "position": 2, "name": T["h1"], "item": SITE + url(cc, lang)},
                       {"@type": "ListItem", "position": 3, "name": prod["title"][lang], "item": here}]}]}


def product_pages(countries):
    """[(cc, lang, partner, product)] of every product page."""
    return [(cc, c["lang"], p, prod) for cc, c in countries.items() if c["lang"] in SLUG for p in shown(cc, c["lang"]) for prod in p["products"]]


def shown(cc, lang):
    return [p for p in load() if cc in p["countries"] and lang in p["heading"] and lang in PAGE]


def banner(cc, lang):
    """The tile on a country's home page, beside the occasion: three of the photos as a fan of instant
    pictures with a handwritten line each, and the way to the page."""
    ps = shown(cc, lang)
    if not ps:
        return ""
    T, prods = PAGE[lang], [(p, prod) for p in ps for prod in p["products"]]
    prods.sort(key=lambda x: bool(x[1].get("base")))                       # the photos first, our drawings after them
    pics = "".join(f'<span class="pz-snap"><img src="/partners/{p["key"]}/{prod["code"]}.jpg" alt="" loading="lazy" width="640" height="640"><i>{esc(tag)}</i></span>'
                   for (p, prod), tag in zip(prods[:3], T["snaps"]))
    return (f'<a class="pz-tile" href="{url(cc, lang)}" data-show="personalised"><span class="pz-fan" aria-hidden="true">{pics}</span>'
            f'<span class="pz-text"><span class="pz-kicker">{esc(T["kicker"])}</span><strong class="pz-title">{esc(T["h1"])}</strong>'
            f'<span class="pz-foot"><span class="pz-cta">{esc(T["cta"])} →</span><small>{esc(fill(T["count"], n=len(prods)))}</small></span></span></a>')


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
            f'<a class="pz-card" href="{product_url(cc, lang, prod)}" data-partner="{esc(prod["code"])}">'
            f'<span class="pz-pic"><img src="/partners/{p["key"]}/{prod["code"]}.jpg" alt="{esc(prod["title"][lang])}" loading="{"eager" if i < 4 else "lazy"}" width="640" height="640">'
            f'{"" if prod.get("base") else """<span class="pz-insta">Instagram</span>"""}</span>'
            f'<span class="pz-body"><b>{esc(prod["title"][lang])}</b><span>{esc(prod["desc"][lang])}</span><small>{esc(T["shop"]["design"])} →</small></span></a>'
            for i, prod in enumerate(p["products"]))
        sections.append(f'<section class="pz-shop" id="{p["key"]}"><header class="pz-shophead"><span class="pz-avatar" aria-hidden="true">{esc(p["name"][:1])}</span>'
                        f'<div><h2>{esc(p["heading"][lang] if p.get("own") else p["name"])}</h2><p><b>@{esc(p["handle"])}</b> · {esc(p["sub"][lang])}</p></div>'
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
