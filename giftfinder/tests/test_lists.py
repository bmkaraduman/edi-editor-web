"""Landing pages: every language has the texts of every list, and the build writes a home page
per country and a page per list that has enough well-fitting products, with the products in
the HTML, hreflang alternates and a sitemap."""
import os
import re
import sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "scripts"))

import list_pages  # noqa: E402
from app.config import COUNTRIES, format_price  # noqa: E402
from app.taxonomy import FACETS  # noqa: E402

TEXTS = list_pages.load()
placeholders = lambda s: sorted(re.findall(r"\{\w+\}", s))


def test_every_language_has_every_list_with_the_same_placeholders():
    en = TEXTS["en"]
    assert set(en["lists"]) == set(list_pages.BY_ID)
    for lang, t in TEXTS.items():
        assert set(t["lists"]) == set(en["lists"]), lang
        for key in ("under_slug", "under_h1", "under_description"):
            assert placeholders(t[key]) == placeholders(en[key]), (lang, key)
        for part in ("home", "ui"):
            assert set(t[part]) == set(en[part]), (lang, part)
            for k, v in en[part].items():
                assert placeholders(t[part][k]) == placeholders(v), (lang, part, k)
        for lid, v in t["lists"].items():
            assert set(v) == {"slug", "h1", "title", "description", "intro"}, (lang, lid)
            assert len(v["title"]) <= 62 and 110 <= len(v["description"]) <= 170, (lang, lid)


def test_lists_use_real_facet_ids():
    for lid, group, filters, guide, emoji in list_pages.LISTS:
        assert group in list_pages.GROUPS
        for k, v in filters.items():
            assert (k, v) == ("deal", True) or v in FACETS[k], (lid, k, v)
    assert set(list_pages.BUDGET_LISTS) <= set(list_pages.BY_ID)
    assert set(list_pages.READ) <= set(list_pages.BY_ID)
    articles = {n[:-3] for n in os.listdir(os.path.join(ROOT, "content", "blog", "en"))}
    assert {i for ids in list_pages.READ.values() for i in ids} | set(list_pages.READ_ALWAYS) | {l[3] for l in list_pages.LISTS if l[3]} <= articles
    assert list_pages.article_lists("gifts-for-dad", "gender=male occasion=fathers_day")[0] == "for-dad"
    assert "christmas-for-her" in list_pages.article_lists("x", "occasion=christmas gender=female")


def test_british_english_says_mum_under_the_same_id():
    gb = list_pages.texts_for("GB", "en", TEXTS)
    assert gb["lists"]["for-mom"]["h1"] == "Gifts for mum" and gb["lists"]["for-mom"]["slug"] == "for-mum"
    assert list_pages.texts_for("US", "en", TEXTS)["lists"]["for-mom"]["h1"] == "Gifts for mom"


class FakeEngine:
    """Twenty products fit every search in GB and DE; in FR only five do (no list pages there)."""
    def search(self, country, price_max=None, limit=24, **filters):
        n = 5 if country == "FR" else 20
        rows = [{"id": f"{country}{i}", "title": f"Gift {i}", "description": "A nice thing", "price": 10.0 + i, "price_text": format_price(10.0 + i, country),
                 "rrp_text": None, "merchant": f"Shop {i % 3}", "image": f"https://img.example/{i}.jpg", "emoji": "🎁", "match": 90,
                 "deal": {"off": 10 + i, "text": "", "code": ""} if i % 3 else None} for i in range(n)]
        if filters.get("deal"):
            rows = [dict(r, match=None) for r in rows if r["deal"]][:14 if country == "GB" else 3]   # enough campaign products in GB only
        rows = [r for r in rows if price_max is None or r["price"] <= price_max]
        return {"total": len(rows), "demo": False, "results": rows[:limit]}


def test_build_writes_home_and_list_pages(tmp_path):
    render = lambda lang, head, html="", cfg=None, slots=None: (
        f'<html lang="{lang}"><head>{head}</head><body>{(slots or {}).get("before_results", "")}{(slots or {}).get("results", "")}{html}<!--{cfg}--></body></html>')
    built = list_pages.build(str(tmp_path), render, FakeEngine(), {"GB0": "https://shop.example/0"}, ["GB", "DE", "FR"], COUNTRIES, format_price)
    assert built["sitemap"] == "sitemap-pages.xml"
    assert built["queue"][0]["id"] in ("GB0", "GB1", "DE0") and ("/gb/gifts/for-dad/", "Gifts for dad") in built["appears"]["GB0"]
    page = (tmp_path / "gb" / "gifts" / "for-dad" / "index.html").read_text(encoding="utf-8")
    assert "<h1>" in page and "Gifts for dad" in page and page.count('<article class="card">') == 20
    assert 'href="https://shop.example/0"' in page and 'rel="nofollow sponsored noopener"' in page
    assert "20 gift ideas from 3 shops in the United Kingdom" in page
    assert "Shops on this page include: Shop 0, Shop 1, Shop 2." in page        # the country's own shops: pages of one language differ by country
    assert page.count('class="post-card"') == 3 and 'href="/blog/en/' in page    # the guide and further reading
    wedding = (tmp_path / "gb" / "gifts" / "wedding" / "index.html").read_text(encoding="utf-8")
    assert wedding.count('class="post-card"') == 3                               # a list without a guide of its own still leads into the blog
    chips = built["lists_of"]("de", "gifts-for-dad", "gender=male occasion=fathers_day")
    assert 'href="/de/geschenke/fuer-papa/"' in chips and 0 < chips.count("chip-link") <= list_pages.ARTICLE_LISTS
    assert 'href="/de/geschenke/' in built["lists_of"]("de", "story-of-something", "") and built["lists_of"]("fr", "gifts-for-dad", "") == ""
    assert '<link rel="canonical" href="https://giftdetect.com/gb/gifts/for-dad/">' in page
    assert '<link rel="alternate" hreflang="de-DE" href="https://giftdetect.com/de/geschenke/fuer-papa/">' in page
    assert 'hreflang="fr-FR"' not in page                       # too few products in France: no page, no alternate
    assert "'sel': 'gender=male&occasion=fathers_day'" in page and '"@type": "ItemList"' in page
    assert (tmp_path / "gb" / "gifts" / "for-mum" / "index.html").exists()
    under = (tmp_path / "gb" / "gifts" / "christmas" / "under-40" / "index.html").read_text(encoding="utf-8")
    assert "Christmas gifts under £40" in under and "max=40" in under
    home = (tmp_path / "de" / "index.html").read_text(encoding="utf-8")
    assert 'href="/de/geschenke/fuer-papa/"' in home and 'hreflang="x-default" href="https://giftdetect.com/"' in home
    assert not (tmp_path / "fr" / "cadeaux").exists() and (tmp_path / "fr" / "index.html").exists()
    root = (tmp_path / "index.html").read_text(encoding="utf-8")
    assert 'href="/gb/"' in root and '<link rel="canonical" href="https://giftdetect.com/">' in root
    sitemap = (tmp_path / "sitemap-pages.xml").read_text(encoding="utf-8")
    assert "<loc>https://giftdetect.com/gb/gifts/for-dad/</loc>" in sitemap and "/p/" not in sitemap


def test_home_showcase_follows_the_calendar(tmp_path):
    import datetime as dt
    assert list_pages.sign_of(dt.date(2026, 12, 1)) == "gifts-for-sagittarius"
    assert list_pages.sign_of(dt.date(2026, 12, 22)) == "gifts-for-capricorn" == list_pages.sign_of(dt.date(2027, 1, 19))
    assert list_pages.sign_of(dt.date(2027, 1, 20)) == "gifts-for-aquarius" and list_pages.sign_of(dt.date(2027, 3, 21)) == "gifts-for-aries"
    assert set(list_pages.SHOW) == set(list_pages.blog_pages.LANG_COUNTRY) and all(len(v) == 9 for v in list_pages.SHOW.values())
    render = lambda lang, head, html="", cfg=None, slots=None: (slots or {}).get("show", "")
    list_pages.build(str(tmp_path), render, FakeEngine(), {}, ["GB", "DE", "FR"], COUNTRIES, format_price)
    home = (tmp_path / "gb" / "index.html").read_text(encoding="utf-8")
    top, low = (tmp_path / "home" / "gb.html").read_text(encoding="utf-8").split("<!--blog-->")   # what the detecting home page loads
    assert home == top
    assert home.startswith('<div class="show-in">') and 'class="show-hero" href="/gb/gifts/' in home
    assert home.count('class="show-tile"') >= 3 and 'data-show="sign"' in home and 'href="/blog/en/' in home
    assert "post-card" not in top and low.count("post-card") == 4 and "<svg" in top    # the newest articles go to the bottom of the page
    # the campaign strip stands above the occasion banner and leads to the campaign list; no strip where a country has too few
    assert home.index('class="show-tiles"') < home.index('class="show-hero"') < home.index('class="show-deal" href="/gb/gifts/deals/"') and "up to 29% off" in home
    deals = (tmp_path / "gb" / "gifts" / "deals" / "index.html")
    assert deals.exists() and "show-deal" not in (tmp_path / "home" / "de.html").read_text(encoding="utf-8")
    fr = (tmp_path / "home" / "fr.html").read_text(encoding="utf-8")                    # no list pages in France: guides only
    assert "show-hero" not in fr and "post-card" in fr.split("<!--blog-->")[1]


def test_every_search_option_has_a_drawing():
    import re
    import icons
    from app.taxonomy import FACETS
    ids = {i for f in ("gender", "age", "occasion", "personality", "category") for i in FACETS[f] if i != "unisex"}
    assert not ids - set(icons.ICONS), ids - set(icons.ICONS)
    assert {x[4] for x in list_pages.LISTS} <= set(icons.ICONS) and set(icons.FIELD.values()) <= set(icons.ICONS)
    assert all(f"budget-{n}" in icons.ICONS for n in range(5))
    web = os.path.join(ROOT, "web")
    used = set(re.findall(r'icon\("([\w-]+)"\)', open(os.path.join(web, "ui.js"), encoding="utf-8").read()))
    used |= set(re.findall(r"\{\{i:([\w-]+)\}\}", open(os.path.join(web, "body.html"), encoding="utf-8").read()))
    assert used and used <= set(icons.ICONS), used - set(icons.ICONS)
    sprite = icons.sprite()
    assert sprite.count("<symbol ") == len(icons.ICONS) and "Gradient" not in sprite        # flat fills: the sprite is referenced from another file
    for name in ("ui.js", "body.html", "style.css"):                                        # no stock emoji left in the interface
        text = open(os.path.join(web, name), encoding="utf-8").read().replace("\u2713", "")       # the check mark of the country menu is type
        assert not re.search("[\U0001F300-\U0001FAFF☀-➿]", text), name


def test_deals_come_from_reductions_vouchers_and_awin_offers(tmp_path):
    from app import deals
    assert deals.percent_off({"price": 75.0, "rrp": 100.0}) == 25
    assert deals.percent_off({"price": 99.0, "rrp": 100.0}) == 0 and deals.percent_off({"price": 5.0, "rrp": 100.0}) == 0   # too small, too good to be true
    assert deals.voucher_text("10% Rabatt mit Gutscheincode: BLAZES") and not deals.voucher_text("Free shipping on orders over £50")
    assert not deals.voucher_text("$$PLACEHOLDER_1$$") and deals.of({"price": 10.0, "details": {"promotion": "Free gift card"}}) is None
    rows = [{"advertiser": {"id": 111, "joined": True}, "title": "15% off everything", "endDate": "2026-12-31T23:59:59", "regions": {"all": True}, "voucher": {"code": "GIFT15"}},
            {"advertiser": {"id": 222, "joined": True}, "title": "Free delivery this week", "regions": {"all": True}},
            {"advertiser": {"id": 333, "joined": True}, "title": "20% off", "endDate": "2026-11-30", "regions": {"all": True}},
            {"advertiser": {"id": 444, "joined": True}, "title": "Save 5€ on toys", "regions": {"all": False, "list": [{"countryCode": "DE"}]}, "voucher": {"code": "TOY5"}},
            {"advertiser": {"id": 111, "joined": True}, "title": "20% off orders over 200", "regions": {"all": True}, "voucher": {"code": "BIG20"}},
            {"advertiser": {"id": 555, "joined": True}, "title": "Christmas sale: 30% off", "regions": {"all": True}}]       # no code to redeem
    path, calls = str(tmp_path / "offers.json"), []
    os.environ["AWIN_API_TOKEN"], os.environ["AWIN_PUBLISHER_ID"] = "t", os.environ.get("AWIN_PUBLISHER_ID") or "1"
    try:
        assert deals.refresh(path, post=lambda body: calls.append(body) or {"data": rows}) >= 2
    finally:
        del os.environ["AWIN_API_TOKEN"]
    assert calls[0]["filters"] == {"membership": "joined", "status": "active", "type": "all"}
    assert deals.refresh(path, post=lambda body: 1 / 0) == 0                    # no token: nothing fetched, the file stays
    offers = deals.offers(path, today="2026-12-03")
    assert set(offers) == {"awin_111", "awin_444"} and offers["awin_111"][0]["code"] == "GIFT15"
    assert deals.of({"price": 10.0, "merchant_id": "awin_111", "country": "GB"}, offers) == {"off": 0, "text": "15% off everything", "code": "GIFT15"}   # the shop-wide one first
    assert deals.of({"price": 10.0, "merchant_id": "awin_444", "country": "GB"}, offers) is None       # a German offer
    assert deals.of({"price": 10.0, "merchant_id": "awin_444", "country": "DE"}, offers)["text"] == "Save 5€ on toys"
    assert [o["code"] for o in offers["awin_111"]] == ["GIFT15", "BIG20"]
