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
    assert partners.module("GB", "en") == "" and partners.cards("FR", "fr") == []
    for cc, lang in (("DE", "de"), ("NL", "nl"), ("BE", "nl")):
        html, cards = partners.module(cc, lang), partners.cards(cc, lang)
        assert cards and all(c["link"].startswith("https://www.instagram.com/p/") for c in cards)
        assert html.count('target="_blank"') == len(cards) + 1 and "https://www.instagram.com/giftpress.de/" in html
