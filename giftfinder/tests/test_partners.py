"""Partner shops (content/partners): shown only in their countries, every product complete."""
import os
import sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "scripts"))

import partners  # noqa: E402
from app.taxonomy import FACETS  # noqa: E402


def test_partner_products_are_complete_and_link_to_their_post():
    known = {l for ls in FACETS.values() for l in ls}
    for p in partners.load():
        for prod in p["products"]:
            assert os.path.exists(os.path.join(partners.CONTENT, p["key"], "img", prod["code"] + ".jpg"))
            assert set(prod["category"]) <= set(FACETS["category"]) and set(prod["labels"]) <= known
            assert all(prod["title"].get(lang) and prod["desc"].get(lang) for lang in p["heading"])


def test_partners_show_only_in_their_countries():
    assert partners.banner("GB", "en") == "" and partners.cards("FR", "fr") == [] and partners.page("FR", "fr", {}) is None
    for cc, lang in (("DE", "de"), ("NL", "nl"), ("BE", "nl")):
        cards, pg = partners.cards(cc, lang), partners.page(cc, lang, {})
        assert cards and all(c["link"].startswith(partners.url(cc, lang)) for c in cards)        # to the product's page of ours
        assert f'href="{partners.url(cc, lang)}"' in partners.banner(cc, lang)                 # the banner leads to the page
        assert pg["html"].count('class="pz-card"') == len(cards) and "https://www.instagram.com/giftpress.de/" in pg["html"]
        assert pg["url"] == "https://giftdetect.com" + partners.url(cc, lang) and pg["image"].endswith(".jpg")


def test_a_product_page_has_the_design_and_both_ways_to_order():
    from app.config import COUNTRIES
    made = partners.product_pages(COUNTRIES)
    assert {cc for cc, *_ in made} == {"DE", "NL", "BE"}
    assert len({partners.product_url(cc, lang, prod) for cc, lang, _, prod in made}) == len(made)
    for cc, lang, shop, prod in made:
        pg = partners.product_page(cc, lang, shop, prod, {})
        assert f'<h1>{prod["h1"][lang]}</h1>'.replace("&", "&amp;") in pg["html"] or prod["h1"][lang] in pg["html"]
        assert 'data-mode="text"' in pg["html"] and 'data-mode="image"' in pg["html"] and 'id="pz-paypal-buttons"' in pg["html"]
        assert "https://ig.me/m/giftpress.de" in pg["html"] and f'"code": "{prod["code"]}"' in pg["html"]
        assert 200 <= len(prod["long"][lang]) <= 700 and all(f"/{cc.lower()}/{x}/" in pg["html"] for x in ("agb", "widerruf", "datenschutz", "impressum"))


def test_legal_pages_stay_drafts_until_the_seller_is_filled_in():
    import legal
    pages = legal.pages("DE", "de")
    assert [u for u, *_ in pages] == ["/de/impressum/", "/de/datenschutz/", "/de/widerruf/", "/de/agb/"] and legal.pages("FR", "fr") == []
    for u, title, desc, html, complete in pages:
        assert complete or "legal-draft" in html
