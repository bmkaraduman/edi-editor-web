"""giftdetect.com landing pages for search engines: a home page per country and gift lists.

    dist/index.html                           the detecting home page (hreflang x-default)
    dist/<cc>/index.html                      a country's home page in its language, with links to its lists
    dist/<cc>/<root>/<slug>/index.html        a gift list ("Geschenke für Papa"): intro, numbers, top products
    dist/<cc>/<root>/<slug>/<under-n>/        the same list under a price ceiling
    dist/sitemap-pages.xml                    all of them, with hreflang alternates

A list is a fixed search (LISTS below) run at build time, so the products are in the HTML
for crawlers; in the browser the page is the normal gift search with those filters set.
A list is only written for a country where at least MIN_PRODUCTS products fit it well.
Texts: content/lists/<lang>.json (README.md there). Product pages (/p/<id>) repeat the
shops' own texts and are kept out of the index; these pages are what we want found.
"""
import html
import json
import os
import re
import shutil
import statistics

import art
import blog_pages
import icons
import legal
import partners

SITE = "https://giftdetect.com"
CONTENT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "content", "lists")
MIN_PRODUCTS = 12        # fewer good matches than this: no page
MIN_MATCH = 70           # "fits well": the match badge the search shows, in percent
SHOWN = 36               # products in the HTML (one page of the search)
POOL = 1000              # how deep we look for good matches

# (id, group, search filters, blog article id or None, icon: a drawing of icons.py)
LISTS = [
    ("deals", "deal", {"deal": True}, None, "deal"),          # campaign products: reduced or with a voucher (app/deals.py)
    ("for-her", "who", {"gender": "female"}, "birthday-gifts-for-her", "female"),
    ("for-him", "who", {"gender": "male"}, "birthday-gifts-for-him", "male"),
    ("for-mom", "who", {"gender": "female", "occasion": "mothers_day"}, "gifts-for-mom", "mothers_day"),
    ("for-dad", "who", {"gender": "male", "occasion": "fathers_day"}, "gifts-for-dad", "fathers_day"),
    ("for-girlfriend", "who", {"gender": "female", "occasion": "valentines"}, "valentines-day-gifts", "heart"),
    ("for-boyfriend", "who", {"gender": "male", "occasion": "valentines"}, "valentines-day-gifts", "gift-violet"),
    ("for-kids", "who", {"age": "child"}, None, "child"),
    ("for-teens", "who", {"age": "teen"}, "gifts-for-teenagers", "teen"),
    ("for-grandparents", "who", {"age": "senior"}, "gifts-for-grandparents", "senior"),
    ("birthday", "occasion", {"occasion": "birthday"}, None, "birthday"),
    ("christmas", "occasion", {"occasion": "christmas"}, "christmas-gift-ideas", "christmas"),
    ("valentines", "occasion", {"occasion": "valentines"}, "valentines-day-gifts", "valentines"),
    ("anniversary", "occasion", {"occasion": "anniversary"}, "anniversary-gifts", "anniversary"),
    ("wedding", "occasion", {"occasion": "wedding"}, None, "wedding"),
    ("housewarming", "occasion", {"occasion": "housewarming"}, "housewarming-gifts", "housewarming"),
    ("graduation", "occasion", {"occasion": "graduation"}, "graduation-gifts", "graduation"),
    ("retirement", "occasion", {"occasion": "retirement"}, "retirement-gifts", "retirement"),
    ("new-baby", "occasion", {"occasion": "new_baby"}, "new-baby-gifts", "new_baby"),
    ("thank-you", "occasion", {"occasion": "thank_you"}, None, "thank_you"),
    ("get-well", "occasion", {"occasion": "get_well"}, None, "get_well"),
    ("birthday-for-her", "combo", {"gender": "female", "occasion": "birthday"}, "birthday-gifts-for-her", "birthday"),
    ("birthday-for-him", "combo", {"gender": "male", "occasion": "birthday"}, "birthday-gifts-for-him", "popper"),
    ("birthday-for-kids", "combo", {"age": "child", "occasion": "birthday"}, None, "balloon"),
    ("birthday-for-teens", "combo", {"age": "teen", "occasion": "birthday"}, "gifts-for-teenagers", "teen"),
    ("christmas-for-her", "combo", {"gender": "female", "occasion": "christmas"}, "christmas-gift-ideas", "christmas"),
    ("christmas-for-him", "combo", {"gender": "male", "occasion": "christmas"}, "christmas-gift-ideas", "santa"),
    ("christmas-for-kids", "combo", {"age": "child", "occasion": "christmas"}, "christmas-gift-ideas", "teddy"),
    ("christmas-for-teens", "combo", {"age": "teen", "occasion": "christmas"}, "christmas-gift-ideas", "gift"),
    ("tech", "interest", {"personality": "tech"}, None, "tech"),
    ("gamer", "interest", {"personality": "gamer"}, "gifts-for-gamers", "gamer"),
    ("foodie", "interest", {"personality": "foodie"}, None, "foodie"),
    ("coffee_tea", "interest", {"personality": "coffee_tea"}, "coffee-and-tea-gifts", "coffee_tea"),
    ("outdoor", "interest", {"personality": "outdoor"}, None, "outdoor"),
    ("fitness", "interest", {"personality": "fitness"}, None, "fitness"),
    ("bookworm", "interest", {"personality": "bookworm"}, None, "bookworm"),
    ("artist", "interest", {"personality": "artist"}, None, "artist"),
    ("music", "interest", {"personality": "music"}, None, "music"),
    ("traveler", "interest", {"personality": "traveler"}, "gifts-for-travelers", "traveler"),
    ("homebody", "interest", {"personality": "homebody"}, None, "homebody"),
    ("fashion", "interest", {"personality": "fashion"}, None, "fashion"),
    ("gardener", "interest", {"personality": "gardener"}, "gifts-for-gardeners", "gardener"),
    ("pet_lover", "interest", {"personality": "pet_lover"}, "gifts-for-pet-lovers", "pet_lover"),
    ("wellness", "interest", {"personality": "wellness"}, None, "wellness"),
    ("maker", "interest", {"personality": "maker"}, None, "maker"),
]
GROUPS = ["deal", "who", "occasion", "combo", "interest"]
BY_ID = {l[0]: l for l in LISTS}
# further reading under a list besides its guide (blog article ids), and the articles every list falls back on.
# The same pairs link back: an article shows the lists it is read under (article_lists).
READ = {
    "for-mom": ["mothers-day-around-the-world"], "for-girlfriend": ["valentines-day-around-the-world"], "for-boyfriend": ["valentines-day-around-the-world"],
    "for-kids": ["birthday-traditions-around-the-world", "coming-of-age-gifts-around-the-world"], "for-teens": ["coming-of-age-gifts-around-the-world"],
    "birthday": ["birthday-gifts-for-her", "birthday-gifts-for-him", "birthday-traditions-around-the-world"],
    "birthday-for-her": ["birthday-traditions-around-the-world"], "birthday-for-him": ["birthday-traditions-around-the-world"],
    "birthday-for-kids": ["birthday-traditions-around-the-world"], "birthday-for-teens": ["birthday-traditions-around-the-world"],
    "christmas": ["secret-santa-gifts", "christmas-gift-bringers-around-the-world"], "christmas-for-her": ["secret-santa-gifts", "christmas-gift-bringers-around-the-world"],
    "christmas-for-him": ["secret-santa-gifts", "christmas-gift-bringers-around-the-world"], "christmas-for-kids": ["christmas-gift-bringers-around-the-world", "gift-exchange-games"],
    "christmas-for-teens": ["gifts-for-teenagers", "gift-exchange-games"], "valentines": ["valentines-day-around-the-world", "flowers-as-gifts-around-the-world"],
    "anniversary": ["flowers-as-gifts-around-the-world"], "wedding": ["wedding-gift-traditions-around-the-world", "anniversary-gifts"],
    "housewarming": ["housewarming-traditions-around-the-world"], "graduation": ["coming-of-age-gifts-around-the-world"],
    "new-baby": ["new-baby-traditions-around-the-world"], "thank-you": ["flowers-as-gifts-around-the-world", "food-gifts-around-the-world"],
    "get-well": ["flowers-as-gifts-around-the-world"], "foodie": ["food-gifts-around-the-world", "coffee-and-tea-gifts"],
    "coffee_tea": ["tea-and-coffee-gift-traditions"], "artist": ["handmade-gifts-from-around-the-world"], "maker": ["handmade-gifts-from-around-the-world"],
    "gardener": ["flowers-as-gifts-around-the-world"], "deals": ["secret-santa-gifts"],
}
READ_ALWAYS = ["how-to-choose-a-gift", "gift-wrapping-traditions", "why-we-give-gifts"]
READ_SHOWN = 3           # article cards under a list
ARTICLE_LISTS = 6        # list links under an article
# lists that also get "under <price>" pages, and the three price ceilings per currency
# (the first three steps of the search bar's budget picker, web/ui.js BUDGETS)
BUDGET_LISTS = ["christmas", "birthday", "for-her", "for-him", "for-mom", "for-dad", "for-kids"]
TIERS = {"USD": [25, 50, 100], "EUR": [25, 50, 100], "GBP": [20, 40, 80], "CAD": [30, 60, 120], "AUD": [30, 70, 150],
         "CHF": [25, 50, 100], "PLN": [100, 200, 400], "SEK": [250, 500, 1000], "DKK": [200, 400, 750],
         "BRL": [100, 200, 500], "RON": [100, 250, 500], "TRY": [1000, 2000, 4000]}
# English reads "shops in the United Kingdom"; "mum" outside North America
EN_COUNTRY = {"US": "the United States", "GB": "the United Kingdom"}
MUM = {"GB", "IE", "AU"}
ROOT_TEXT = {
    "title": "giftdetect.com: gift finder with ideas from shops in your country",
    "description": "giftdetect.com is a gift search engine: choose who the gift is for, the occasion, their personality and your budget, and get matching ideas from shops in your country.",
}
esc = lambda s: html.escape(str(s), quote=True)

# the showcase under the search bar of a home page: (coming up, see the gifts, gift guide, sign of the month,
# from around the world, on a budget, new on the blog, all guides, show all)
SHOW = {
    "en": ("Coming up", "See the gifts", "Gift guide", "Star sign of the month", "From around the world", "On a budget", "New on the blog", "All gift guides", "Show all"),
    "de": ("Bald ist es so weit", "Geschenke ansehen", "Ratgeber", "Sternzeichen des Monats", "Aus aller Welt", "Für kleines Budget", "Neu im Blog", "Alle Ratgeber", "Alle anzeigen"),
    "nl": ("Binnenkort", "Bekijk de cadeaus", "Cadeaugids", "Sterrenbeeld van de maand", "Uit de hele wereld", "Voor een klein budget", "Nieuw op de blog", "Alle cadeaugidsen", "Alles tonen"),
    "fr": ("Bientôt", "Voir les cadeaux", "Guide cadeaux", "Le signe du mois", "Autour du monde", "Petit budget", "Nouveau sur le blog", "Tous les guides", "Tout afficher"),
    "pl": ("Już wkrótce", "Zobacz prezenty", "Poradnik", "Znak zodiaku miesiąca", "Z całego świata", "Na każdą kieszeń", "Nowości na blogu", "Wszystkie poradniki", "Pokaż wszystkie"),
    "it": ("In arrivo", "Vedi i regali", "Guida ai regali", "Il segno del mese", "Dal mondo", "Per piccoli budget", "Novità dal blog", "Tutte le guide", "Mostra tutto"),
    "es": ("Muy pronto", "Ver los regalos", "Guía de regalos", "El signo del mes", "Del mundo", "Con poco presupuesto", "Novedades del blog", "Todas las guías", "Ver todo"),
    "sv": ("Snart är det dags", "Se presenterna", "Presentguide", "Månadens stjärntecken", "Från hela världen", "För liten budget", "Nytt på bloggen", "Alla presentguider", "Visa alla"),
    "fi": ("Pian on aika", "Katso lahjat", "Lahjaopas", "Kuukauden horoskooppimerkki", "Maailmalta", "Pienellä budjetilla", "Uutta blogissa", "Kaikki lahjaoppaat", "Näytä kaikki"),
    "da": ("Snart er det tid", "Se gaverne", "Gaveguide", "Månedens stjernetegn", "Fra hele verden", "Til det lille budget", "Nyt på bloggen", "Alle gaveguides", "Vis alle"),
    "pt": ("Está chegando", "Ver os presentes", "Guia de presentes", "O signo do mês", "Pelo mundo", "Para gastar pouco", "Novidades do blog", "Todos os guias", "Mostrar tudo"),
    "ro": ("În curând", "Vezi cadourile", "Ghid de cadouri", "Zodia lunii", "Din lume", "Pentru buget mic", "Noutăți pe blog", "Toate ghidurile", "Arată tot"),
    "tr": ("Yaklaşıyor", "Hediyelere bak", "Hediye rehberi", "Ayın burcu", "Dünyadan", "Küçük bütçeye", "Blogda yeni", "Tüm hediye rehberleri", "Tümünü göster"),
}
OCCASION_LIST = {"christmas": "christmas", "valentines": "valentines", "mothers_day": "for-mom", "fathers_day": "for-dad"}
# (month, day) a sign starts on, in calendar order; Capricorn runs over the new year
SIGNS = [((1, 20), "aquarius"), ((2, 19), "pisces"), ((3, 21), "aries"), ((4, 20), "taurus"), ((5, 21), "gemini"), ((6, 21), "cancer"),
         ((7, 23), "leo"), ((8, 23), "virgo"), ((9, 23), "libra"), ((10, 23), "scorpio"), ((11, 22), "sagittarius"), ((12, 22), "capricorn")]


def sign_of(day):
    """The zodiac sign of a date, as the blog article id of its gift guide."""
    name = "capricorn"
    for start, sign in SIGNS:
        if (day.month, day.day) >= start:
            name = sign
    return f"gifts-for-{name}"


def showcase(cc, lang, pages, h1_of, intro_of, articles, pics, today, up, ui=None):
    """The banners under the search bar of a country's home page: tiles to the occasion's guide, the sign
    of the month, a guide from around the world and a budget list, the next dated occasion (to its gift list), the campaign
    products (when the country has enough of them),
    and, for the bottom of the page, the newest blog articles. Returns (banners html, blog html).
    Built at export time, so the weekly run keeps it current."""
    S = dict(zip(("coming", "see", "k_guide", "k_sign", "k_world", "k_budget", "new", "all"), SHOW.get(lang, SHOW["en"])))
    by = {a["id"]: a for a in articles}
    lid = OCCASION_LIST.get(up["occasion"], "birthday")
    if (cc, lid, None) not in pages:
        lid = next((x for x in ("birthday", "for-her", "for-him") if (cc, x, None) in pages), None)
    parts, used, strip = [], set(), ""
    deal = pages.get((cc, "deals", None))
    if deal:                                     # the campaign strip, under the occasion banner (vouchers only, no reduced price:
                                                 # the line's first part, "143 gifts on offer")
        thumbs = "".join(f'<span class="sd-pic"><img src="{esc(r["image"])}" alt="" loading="lazy" onerror="this.parentNode.remove()">{off_badge(r)}</span>'
                         for r in sorted((r for r in deal["results"] if r.get("image")), key=lambda r: -((r.get("deal") or {}).get("off") or 0))[:8])
        strip = (f'<a class="show-deal" href="{deal["url"]}" data-show="deals"><span class="sd-icon" aria-hidden="true">{icons.use("deal")}</span>'
                     f'<span class="sd-text"><span class="sd-kicker">{esc(ui["deal"])}</span><strong class="sd-title">{esc(h1_of(cc, "deals", None))}</strong>'
                     f'<span class="sd-sub">{esc(fill(ui["deal_stats"] if deal["off"] else ui["deal_stats"].split(",")[0], n=deal["n"], off=deal["off"]))}</span></span>'
                     f'<span class="sd-pics" aria-hidden="true">{thumbs}</span><span class="sd-cta">{esc(S["see"])} →</span></a>')
    if lid:
        p, emoji = pages[(cc, lid, None)], BY_ID[lid][4]
        dated = OCCASION_LIST.get(up["occasion"]) == lid
        when = f'<time datetime="{up["date"]}" data-day></time>' if dated else ""
        thumbs = "".join(f'<img src="{esc(r["image"])}" alt="" loading="lazy">' for r in [r for r in p["results"] if r.get("image")][:4])
        parts.append(f'<a class="show-hero" href="{p["url"]}" data-show="hero"><span class="sh-text">'
                     f'<span class="sh-kicker">{icons.use(emoji)} {esc(S["coming"]) if dated else ""}{when}</span>'
                     f'<strong class="sh-title">{esc(h1_of(cc, lid, None))}</strong><span class="sh-sub">{esc(intro_of(lid))}</span>'
                     f'<span class="sh-cta">{esc(S["see"])} →</span></span><span class="sh-pics" aria-hidden="true">{thumbs}</span></a>')
    tiles = []

    def tile(url, kicker, title, cover, name):
        tiles.append(f'<a class="show-tile" href="{url}" data-show="{name}">{cover}<span class="st-body"><small>{esc(kicker)}</small><b>{esc(title)}</b></span></a>')

    def article_tile(aid, kicker, name):
        a = by.get(aid)
        if a and aid not in used:
            used.add(aid)
            tile(f'/blog/{lang}/{a["slug"]}/', kicker, a["title"], blog_pages.cover(a, pics, "st-cover"), name)

    article_tile(BY_ID[lid][3] if lid else None, S["k_guide"], "guide")
    article_tile(sign_of(today), S["k_sign"], "sign")
    world = [i for i in dict(blog_pages.GROUPS)["g_world"] if i in by]
    if world:
        article_tile(world[today.isocalendar()[1] % len(world)], S["k_world"], "world")
    budget = next(((cc, x, 1) for x in ([lid] if lid else []) + BUDGET_LISTS if (cc, x, 1) in pages), None)
    if budget:
        tile(pages[budget]["url"], S["k_budget"], h1_of(*budget),
             f'<span class="st-cover" aria-hidden="true">{art.svg("budget-" + budget[1], "piggy")}</span>', "budget")
    if tiles:                                    # the guides first, then the occasion, then the campaign strip
        parts.insert(0, f'<div class="show-tiles">{"".join(tiles)}</div>')
    if strip:
        parts.append(strip)
    made = partners.banner(cc, lang)             # personalised gifts of partner shops (DE, NL, BE: content/partners), to their page
    if made:                                     # beside the occasion as a square tile; alone it lies flat
        hero = next((i for i, x in enumerate(parts) if x.startswith('<a class="show-hero"')), None)
        if hero is None:
            parts.append(made.replace('class="pz-tile"', 'class="pz-tile solo"', 1))
        else:
            parts[hero] = f'<div class="show-duo">{parts[hero]}{made}</div>'
    week, group_of = today.isocalendar()[1], {i: g for g, ids in blog_pages.GROUPS for i in ids}
    ranked = sorted((a for a in articles if a["id"] not in used),           # newest first, news before guides of the same day; the rest take turns by week
                    key=lambda a: (a.get("date", ""), a.get("kind") == "news", (blog_pages.hue(a["id"]) + week * 37) % 360), reverse=True)
    fresh, per = [], {}
    for a in ranked:                                                        # at most two of a series, so a batch of new guides does not fill the row
        g = group_of.get(a["id"], a["id"])
        if per.get(g, 0) < 2 and len(fresh) < 4:
            per[g] = per.get(g, 0) + 1
            fresh.append(a)
    news = ""
    if fresh:
        news = (f'<div class="show-in"><div class="show-head"><h2>{esc(S["new"])}</h2><a href="/blog/{lang}/">{esc(S["all"])} →</a></div>'
                f'<div class="post-grid">{"".join(blog_pages.card(a, lang, pics) for a in fresh)}</div></div>')
    return (f'<div class="show-in">{"".join(parts)}</div>' if parts else ""), news



# ---------------------------------------------------------------- texts
def load(content=CONTENT):
    """{lang: texts} for every language that has a complete, valid file."""
    out = {}
    for name in sorted(os.listdir(content)) if os.path.isdir(content) else []:
        if not name.endswith(".json"):
            continue
        lang = name[:-5]
        d = json.load(open(os.path.join(content, name), encoding="utf-8"))
        slugs = [d["lists"][lid]["slug"] for lid in BY_ID]            # KeyError: a list is missing
        for s in slugs + [d["root"], d["under_slug"].replace("{n}", "1")]:
            if not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", s):
                raise ValueError(f"{name}: {s!r} must be lowercase ASCII with hyphens")
        if len(set(slugs)) != len(slugs):
            raise ValueError(f"{name}: two lists share a slug")
        out[lang] = d
    return out


def _mum(s):
    return re.sub(r"\bmom(s?)\b", r"mum\1", re.sub(r"\bMom(s?)\b", r"Mum\1", s))


def texts_for(cc, lang, texts):
    """The language's texts for one country (British English says "mum")."""
    t = texts[lang]
    if lang == "en" and cc in MUM:
        walk = lambda v: {k: walk(x) for k, x in v.items()} if isinstance(v, dict) else _mum(v)     # values only: ids stay
        t = walk(t)
    return t


def country_name(cc, lang, countries):
    """The country as the texts use it: after "in" ("in the United Kingdom", "in der Schweiz")."""
    if lang == "en":
        return EN_COUNTRY.get(cc, countries[cc]["name"])
    return {("de", "CH"): "der Schweiz"}.get((lang, cc), countries[cc]["name"])


def fill(s, **kw):
    for k, v in kw.items():
        s = s.replace("{" + k + "}", str(v))
    return s


def search_qs(filters, price_max=None):
    q = [f"{k}={1 if v is True else v}" for k, v in filters.items()]
    if price_max:
        q.append(f"max={price_max}")
    return "&".join(q)


def shop_name(m):
    """A shop as a sentence names it: without the affiliate network's additions ("X Partnerprogramm AWIN", "Y DE", "Z (DE)")."""
    m = re.sub(r"\s*[-|]?\s*(Partnerprogramm|Affiliate Program(me)?)?\s*\bAWIN\b", "", m, flags=re.I)
    return re.sub(r"\s*(\([A-Z]{2}\)|\b[A-Z]{2})$", "", m).strip(" -|") or m


def reading(lid):
    """The blog article ids to read under a list: its guide, its further reading, then the general ones."""
    ids = ([BY_ID[lid][3]] if BY_ID[lid][3] else []) + READ.get(lid, []) + READ_ALWAYS
    return list(dict.fromkeys(ids))


def article_lists(article_id, search=""):
    """The list ids an article leads to: the lists it is read under, then the lists its own search
    (`search` front matter, "occasion=christmas gender=female") is about, most specific first."""
    f = dict(p.split("=", 1) for p in search.split() if "=" in p)
    mine = {(k, v) for k in ("gender", "age", "occasion", "personality") for v in f.get(k, "").split(",") if v}
    named = [l[0] for l in LISTS if article_id == l[3] or article_id in READ.get(l[0], [])]
    about = [l[0] for l in sorted(LISTS, key=lambda l: -len(l[2])) if l[0] != "deals" and set(l[2].items()) <= mine]
    return list(dict.fromkeys(named + about))


# ---------------------------------------------------------------- html pieces
def off_badge(r):
    """The campaign mark of a card: "-25%", or a percent sign for a voucher code."""
    d = r.get("deal")
    return f'<span class="badge deal">{"−%d%%" % d["off"] if d.get("off") else "%"}</span>' if d else ""


def card(r, link, view, eager=False):
    """The search's result card (web/ui.js card()), as static HTML."""
    pid = esc(r["id"])
    thumb = (f'<img src="{esc(r["image"])}" alt="{esc(r["title"])}"{"" if eager else " loading=\"lazy\""} '
             f'onerror="this.closest(\'article\').remove()">' if r.get("image") else f'<span class="noimg" aria-hidden="true">{icons.use("gift")}</span>')
    was = f' <s class="was">{esc(r["rrp_text"])}</s>' if r.get("rrp_text") else ""
    return (f'<article class="card"><a class="thumb" href="/p/{pid}/" data-id="{pid}">{thumb}<span class="badge shop">{esc(r["merchant"])}</span>{off_badge(r)}</a>'
            f'<div class="body"><h4><a href="/p/{pid}/" data-id="{pid}">{esc(r["title"])}</a></h4><div class="desc">{esc((r.get("description") or "")[:300])}</div>'
            f'<div class="foot"><span class="price">{esc(r["price_text"])}{was}</span>'
            f'<a class="buy" href="{esc(link)}" target="_blank" rel="nofollow sponsored noopener">{esc(view)} →</a></div></div></article>')


def chip(url, label, icon="", flag=""):
    mark = icons.use(icon) + " " if icon else f'<span aria-hidden="true">{flag}</span> ' if flag else ""
    return f'<a class="chip-link" href="{url}">{mark}{esc(label)}</a>'


def hreflang_tags(alts, default=None):
    """alts: {(lang, cc): url}. Each country gets lang-CC; a language's main country also gets the bare lang."""
    tags = [f'<link rel="alternate" hreflang="{l}-{cc}" href="{u}">' for (l, cc), u in alts.items()]
    for (l, cc), u in alts.items():
        if blog_pages.LANG_COUNTRY.get(l) == cc:
            tags.append(f'<link rel="alternate" hreflang="{l}" href="{u}">')
    if default:
        tags.append(f'<link rel="alternate" hreflang="x-default" href="{default}">')
    return "\n".join(tags)


def sitemap_links(alts, default=None):
    out = "".join(f'<xhtml:link rel="alternate" hreflang="{l}-{cc}" href="{u}"/>' for (l, cc), u in alts.items())
    out += "".join(f'<xhtml:link rel="alternate" hreflang="{l}" href="{u}"/>' for (l, cc), u in alts.items() if blog_pages.LANG_COUNTRY.get(l) == cc)
    return out + (f'<xhtml:link rel="alternate" hreflang="x-default" href="{default}"/>' if default else "")


# ---------------------------------------------------------------- build
def build(dest, render, engine, links, shown, countries, format_price):
    """Write the home pages, the list pages and sitemap-pages.xml. Returns
    {"sitemap": its name, "appears": {product id: [(list url, heading)]}, "queue": [{"id", "lists"}], "lists_of": ...}:
    the products the lists show, most visible first (the order our own texts are written in), and
    lists_of(lang, article id, search) -> the links an article shows to its gift lists.

    render(lang, head, blog_html, cfg, slots) -> page;  links: {product id: shop link};
    shown: the countries with products;  countries: app.config.COUNTRIES."""
    texts = load()
    shown = [cc for cc in shown if countries[cc]["lang"] in texts]
    blog = blog_pages.load()                 # only the languages of the shown countries are used below
    blog_by = {lang: {a["id"]: a for a in arts} for lang, arts in blog.items()}

    # 1) run every list's search in every country --------------------------------------
    pages = {}                               # (cc, list id, tier index or None) -> page data
    for cc in shown:
        lang = countries[cc]["lang"]
        t = texts_for(cc, lang, texts)
        tiers = TIERS.get(countries[cc]["currency"], [])
        for lid, group, filters, guide, emoji in LISTS:
            for ti in [None] + (list(range(len(tiers))) if lid in BUDGET_LISTS else []):
                ceiling = None if ti is None else tiers[ti]
                res = engine.search(cc, gender=filters.get("gender"), age=[filters.get("age")], occasion=[filters.get("occasion")],
                                    personality=[filters.get("personality")], price_max=ceiling, limit=POOL, **({"deal": True} if filters.get("deal") else {}))
                # a campaign list has no person or occasion to match: every gift-like campaign product counts
                good = [r for r in res["results"] if filters.get("deal") or (r.get("match") or 0) >= MIN_MATCH]
                if filters.get("deal"):
                    good = [r for r in good if r.get("deal")]
                if len(good) < MIN_PRODUCTS:
                    continue
                url = f"/{cc.lower()}/{t['root']}/{t['lists'][lid]['slug']}/"
                if ti is not None:
                    url += t["under_slug"].replace("{n}", str(ceiling)) + "/"
                prices = sorted(r["price"] for r in good)
                per_shop = {}
                for r in good:
                    per_shop[r["merchant"]] = per_shop.get(r["merchant"], 0) + 1
                pages[(cc, lid, ti)] = {
                    "url": url, "results": good[:SHOWN], "n": len(good), "shops": len(per_shop), "names": sorted(per_shop, key=lambda m: -per_shop[m])[:5],
                    "min": format_price(prices[0], cc), "max": format_price(prices[-1], cc),
                    "median": format_price(statistics.median(prices), cc), "off": max(((r.get("deal") or {}).get("off") or 0) for r in good), "price": None if ti is None else re.sub(r"[.,]00(?!\d)", "", format_price(ceiling, cc)),     # "under £40", not "£40.00"
                }
    # an "under" page needs its base page (breadcrumb, budget links)
    pages = {k: v for k, v in pages.items() if k[2] is None or (k[0], k[1], None) in pages}

    def h1_of(cc, lid, ti):
        t = texts_for(cc, countries[cc]["lang"], texts)
        h1 = t["lists"][lid]["h1"]
        return h1 if ti is None else fill(t["under_h1"], h1=h1, price=pages[(cc, lid, ti)]["price"])

    for cc in {k[0] for k in pages} | set(shown):
        shutil.rmtree(os.path.join(dest, cc.lower()), ignore_errors=True)

    def write(url, text):
        path = os.path.join(dest, url.strip("/"), "index.html")
        os.makedirs(os.path.dirname(path), exist_ok=True)
        open(path, "w", encoding="utf-8").write(text)

    homes = {(countries[cc]["lang"], cc): f"{SITE}/{cc.lower()}/" for cc in shown}
    country_links = "".join(chip(f"/{cc.lower()}/", countries[cc]["name"], flag=countries[cc]["flag"]) for cc in shown)
    urls = [(f"{SITE}/", homes, f"{SITE}/")]

    def list_chips(cc, keys):
        return "".join(chip(pages[k]["url"], h1_of(*k), BY_ID[k[1]][4]) for k in keys if k in pages)

    pics = blog_pages.pictures()

    def lists_of(lang, article_id, search=""):
        """The links from an article to the gift lists of its language's main country (blog_pages.article_page)."""
        cc = blog_pages.LANG_COUNTRY.get(lang)
        keys = [(cc, lid, None) for lid in article_lists(article_id, search)]
        if not any(k in pages for k in keys):
            keys = [(cc, lid, None) for lid in ("birthday", "for-her", "for-him", "christmas")]
        return list_chips(cc, [k for k in keys if k in pages][:ARTICLE_LISTS])

    # 2) list pages ------------------------------------------------------------------------
    for (cc, lid, ti), p in pages.items():
        lang = countries[cc]["lang"]
        t = texts_for(cc, lang, texts)
        ui, L = t["ui"], t["lists"][lid]
        _, group, filters, guide, emoji = BY_ID[lid]
        cname = country_name(cc, lang, countries)
        h1 = h1_of(cc, lid, ti)
        nums = dict(n=p["n"], shops=p["shops"], country=cname, min=p["min"], max=p["max"], median=p["median"], price=p["price"] or "", h1=L["h1"])
        title = L["title"] if ti is None else h1
        desc = L["description"] if ti is None else fill(t["under_description"], **nums)
        url = SITE + p["url"]
        alts = {(countries[c]["lang"], c): SITE + pages[(c, lid, ti)]["url"] for c in shown if (c, lid, ti) in pages}
        default = alts.get(("en", "US"))
        urls.append((url, alts, default))
        base = pages[(cc, lid, None)]
        crumbs = [("giftdetect.com", f"/{cc.lower()}/"), (L["h1"], base["url"])] + ([(p["price"], p["url"])] if ti is not None else [])
        ld = [{"@context": "https://schema.org", "@type": "CollectionPage", "name": h1, "description": desc, "url": url, "inLanguage": lang,
               "mainEntity": {"@type": "ItemList", "numberOfItems": len(p["results"]), "itemListElement": [
                   {"@type": "ListItem", "position": i + 1, "name": r["title"], "url": f"{SITE}/p/{r['id']}/"} for i, r in enumerate(p["results"])]}},
              {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
                  {"@type": "ListItem", "position": i + 1, "name": n, "item": SITE + u} for i, (n, u) in enumerate(crumbs)]}]
        head = blog_pages.head(lang, title if "giftdetect" in title else f"{title} | giftdetect.com", desc, url, hreflang_tags(alts, default), ld=ld)
        tier_keys = [(cc, lid, i) for i in range(3)]
        budget = list_chips(cc, [k for k in tier_keys if k != (cc, lid, ti)])
        if ti is not None:
            budget = chip(base["url"], L["h1"], emoji) + budget
        top = f"""<div class="list-head gutter" id="list-head"><div class="list-in">
<nav class="crumbs" aria-label="breadcrumb">{'<span>›</span>'.join(f'<a href="{u}">{esc(n)}</a>' if i < len(crumbs) - 1 else f'<span aria-current="page">{esc(n)}</span>' for i, (n, u) in enumerate(crumbs))}</nav>
<h1>{icons.use(emoji, "gi h1-icon")}{esc(h1)}</h1>
<p class="list-intro">{esc(L['intro'])}</p>
<p class="list-stats">{esc(fill(ui['stats'], **nums))}{' ' + esc(fill(ui['under_intro'], **nums)) if ti is not None else ''}{' ' + esc(fill(ui['from_shops'], names=', '.join(dict.fromkeys(shop_name(m) for m in p['names'])))) if len(p['names']) > 1 else ''}</p>
{f'<p class="chips"><b>{esc(ui["budget"])}</b> {budget}</p>' if budget else ''}
</div></div>"""
        art = blog_by.get(lang, {}).get(guide) if guide else None
        guide_html = (f'<p class="list-guide"><a href="/blog/{lang}/{art["slug"]}/">{icons.use("book")} {esc(fill(ui["guide"], title=art["title"]))}</a></p>' if art else "")
        read = [blog_by.get(lang, {}).get(i) for i in reading(lid)]
        read_html = "".join(blog_pages.card(a, lang, pics) for a in [a for a in read if a][:READ_SHOWN])
        if read_html:                            # the guide and further reading as cards: the list's way into the blog
            guide_html += f'<aside class="related"><h2>{esc(ui["blog"])}</h2><div class="post-grid">{read_html}</div></aside>'
        same = [(cc, x[0], None) for x in LISTS if x[1] == group and x[0] != lid]
        other = [(cc, x[0], None) for x in LISTS if x[1] != group and x[1] != "combo"]
        related = filters.get("occasion") or filters.get("gender") or filters.get("age")
        combos = [(cc, x[0], None) for x in LISTS if x[1] == "combo" and x[0] != lid and related and related in x[2].values()]
        after = f"""<div class="blog gutter" id="blog-wrap"><div class="list-in">
{guide_html}
<aside class="hub"><h2>{esc(ui['more'])}</h2>
<p class="chips">{list_chips(cc, combos + same)}</p>
<p class="chips">{list_chips(cc, other)}</p>
<p class="chips"><a class="chip-link" href="/{cc.lower()}/">{icons.use("search")} {esc(ui['home'])}</a>{f'<a class="chip-link" href="/blog/{lang}/">{icons.use("book")} {esc(ui["blog"])}</a>' if lang in blog else ''}</p>
</aside></div></div>"""
        cards = "".join(card(r, links.get(r["id"], f"/p/{r['id']}/"), ui["view"], eager=i < 4) for i, r in enumerate(p["results"]))
        cfg = {"lang": lang, "country": cc, "fixed": True, "root": f"/{cc.lower()}/", "sel": search_qs(filters, None if ti is None else TIERS[countries[cc]["currency"]][ti])}
        write(p["url"], render(lang, head, after, cfg, {"before_results": top, "results": cards, "title": ui["picks"]}))

    # 3) country home pages ----------------------------------------------------------------
    import datetime
    from app.occasions import upcoming
    today = datetime.date.today()
    os.makedirs(os.path.join(dest, "home"), exist_ok=True)
    for cc in shown:
        lang = countries[cc]["lang"]
        t = texts_for(cc, lang, texts)
        ui, H = t["ui"], t["home"]
        cname = country_name(cc, lang, countries)
        url = f"{SITE}/{cc.lower()}/"
        groups = "".join(
            f'<h3>{esc(ui[g])}</h3><p class="chips">{chips}</p>'
            for g in GROUPS for chips in [list_chips(cc, [(cc, x[0], None) for x in LISTS if x[1] == g])] if chips)
        budget = list_chips(cc, [(cc, lid, i) for lid in BUDGET_LISTS for i in range(3)])
        if budget:
            groups += f'<h3>{esc(ui["budget"])}</h3><p class="chips">{budget}</p>'
        show, news = showcase(cc, lang, pages, h1_of, lambda lid, t=t: t["lists"][lid]["intro"], blog.get(lang, []), pics, today, upcoming(cc, today), ui)
        more = SHOW.get(lang, SHOW["en"])[8]
        # the bottom of the page: the newest articles, then the links to every list in a compact block (one row
        # per group until "show all"; the links stay in the HTML for search engines)
        hub = f"""<div class="blog gutter" id="blog-wrap"><div class="list-in"><section class="home-blog" id="home-blog">{news}</section>
<aside class="hub compact">
{f'<h2>{esc(ui["popular"])}</h2>{groups}' if groups else ''}
<h3>{esc(ui['countries'])}</h3><p class="chips">{country_links}</p>
<button type="button" class="hub-all" onclick="this.closest('.hub').classList.add('open')">{esc(more)} ▾</button>
</aside></div></div>"""
        ld = [{"@context": "https://schema.org", "@type": "WebSite", "name": "giftdetect.com", "url": url, "inLanguage": lang}]
        head = blog_pages.head(lang, fill(H["title"], country=cname), fill(H["description"], country=cname), url, hreflang_tags(homes, f"{SITE}/"), ld=ld)
        cfg = {"lang": lang, "country": cc, "fixed": True, "home": True, "root": f"/{cc.lower()}/"}
        # the detecting home page loads both parts from this file (web/ui.js loadShow)
        open(os.path.join(dest, "home", f"{cc.lower()}.html"), "w", encoding="utf-8").write(f"{show}<!--blog-->{news}")
        write(f"/{cc.lower()}/", render(lang, head, hub, cfg, {"hero": (fill(H["h1"], country=cname), fill(H["sub"], country=cname)), "show": show}))

    # 3b) personalised gifts of partner shops (scripts/partners.py): one page per country that has them
    made = {k: v for k, v in partners.pages(countries).items() if k[0] in shown}
    alts = {(lang, cc): SITE + u for (cc, lang), u in made.items()}
    for (cc, lang), u in made.items():
        pg = partners.page(cc, lang, alts)
        head = blog_pages.head(lang, pg["title"], pg["description"], pg["url"], hreflang_tags(alts, None), ld=pg["ld"])
        head += f'\n<meta property="og:image" content="{pg["image"]}"><meta name="twitter:image" content="{pg["image"]}">'
        write(u, render(lang, head, pg["html"], {"lang": lang, "country": cc, "fixed": True, "root": f"/{cc.lower()}/"}))
        urls.append((SITE + u, alts, None))

    for cc, lang, shop, prod in partners.product_pages(countries):       # each product's own page, with the design and the checkout
        if cc not in shown:
            continue
        alts = {(l, c): SITE + partners.product_url(c, l, prod) for c, l, _, x in partners.product_pages(countries) if x is prod and c in shown}
        pg = partners.product_page(cc, lang, shop, prod, alts)
        head = blog_pages.head(lang, pg["title"], pg["description"], pg["url"], hreflang_tags(alts, None), "product", pg["ld"])
        head += f'\n<meta property="og:image" content="{pg["image"]}"><meta name="twitter:image" content="{pg["image"]}">'
        write(partners.product_url(cc, lang, prod), render(lang, head, pg["html"], {"lang": lang, "country": cc, "fixed": True, "root": f"/{cc.lower()}/"}))
        urls.append((pg["url"], alts, None))
    for cc, lang in made:                        # the legal pages of the countries we sell in ourselves (scripts/legal.py)
        for u, title, desc, page, complete in legal.pages(cc, lang):
            head = blog_pages.head(lang, title, desc, SITE + u, "", robots=None if complete else "noindex")
            write(u, render(lang, head, page, {"lang": lang, "country": cc, "fixed": True, "root": f"/{cc.lower()}/"}))

    # 4) the detecting home page (x-default) -------------------------------------------------
    en = texts.get("en")
    hub = (f'<div class="blog gutter" id="blog-wrap"><div class="list-in"><section class="home-blog" id="home-blog" hidden></section>'
           f'<aside class="hub compact open"><h3>{esc(en["ui"]["countries"] if en else "giftdetect.com")}</h3><p class="chips">{country_links}</p></aside></div></div>')
    ld = [{"@context": "https://schema.org", "@type": "WebSite", "name": "giftdetect.com", "url": f"{SITE}/"}]
    head = blog_pages.head("en", ROOT_TEXT["title"], ROOT_TEXT["description"], f"{SITE}/", hreflang_tags(homes, f"{SITE}/"), ld=ld)
    with open(os.path.join(dest, "index.html"), "w", encoding="utf-8") as f:
        f.write(render("en", head, hub, None, None))

    # 5) sitemap ---------------------------------------------------------------------------
    for cc in shown:
        urls.append((f"{SITE}/{cc.lower()}/", homes, f"{SITE}/"))
    with open(os.path.join(dest, "sitemap-pages.xml"), "w", encoding="utf-8") as f:
        f.write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">\n')
        for loc, alts, default in urls:
            f.write(f"<url><loc>{loc}</loc>{sitemap_links(alts, default)}</url>\n")
        f.write("</urlset>\n")
    appears, rank = {}, {}
    for key, p in pages.items():
        for i, r in enumerate(p["results"]):
            if key[2] is None:
                appears.setdefault(r["id"], []).append((p["url"], h1_of(*key)))
            rank[r["id"]] = min(rank.get(r["id"], 99), i)
    queue = [{"id": pid, "lists": [h for _, h in appears.get(pid, [])]} for pid in sorted(rank, key=lambda x: (rank[x], -len(appears.get(x, []))))]
    per = {cc: sum(1 for k in pages if k[0] == cc) for cc in shown}
    print(f"lists: {len(pages)} pages in {len(shown)} countries ({', '.join(f'{cc} {n}' for cc, n in per.items())})")
    return {"sitemap": "sitemap-pages.xml", "appears": appears, "queue": queue, "lists_of": lists_of}
