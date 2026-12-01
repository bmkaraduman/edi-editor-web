"""Our own product texts: what a written text must look like, and the static page of a product that has one."""
import os
import sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "scripts"))

import product_texts  # noqa: E402
from app.config import COUNTRIES  # noqa: E402
from app.taxonomy import UI_LABELS  # noqa: E402

SHOP = "This mug holds 350 ml and is made of glazed stoneware that keeps your coffee warm for a long time on cold mornings. Dishwasher safe."
GOOD = {"d": "A stoneware mug with a glazed finish for the first coffee of the day. " * 4, "w": "Anyone who starts the morning with coffee will use it daily, which makes it an easy pick for a birthday or as a small thank-you for a colleague."}


def test_a_text_must_be_long_enough_and_our_own():
    src = {"description": SHOP}
    assert product_texts.problems(src, GOOD) == []
    assert product_texts.problems(src, {"d": "Too short.", "w": GOOD["w"]})
    assert product_texts.problems(src, dict(GOOD, d=GOOD["d"] + " See https://example.com"))
    copied = dict(GOOD, d=SHOP.split(". ")[0] + ". " + GOOD["d"])
    assert any("copies" in p for p in product_texts.problems(src, copied))


def test_texts_follow_the_title_they_were_written_for():
    texts = {"p1": dict(GOOD, t="Stoneware mug")}
    assert product_texts.current(texts, "p1", "Stoneware mug")
    assert product_texts.current(texts, "p1", "Stoneware mug, set of 4") is None
    assert product_texts.current(texts, "p2", "Stoneware mug") is None


def test_only_products_with_texts_get_a_page(tmp_path):
    item = {"id": "abc123", "c": "GB", "t": "Stoneware mug", "p": 12.5, "pt": "£12.50", "m": "Mug Shop", "u": "https://shop.example/mug",
            "i": "https://img.example/mug.jpg", "lab": {"personality": ["coffee_tea"]}, "od": GOOD["d"], "why": GOOD["w"]}
    plain = dict(item, id="def456", od="", why="")
    render = lambda lang, head, html="", cfg=None, slots=None: f'<html lang="{lang}"><head>{head}</head><body>{slots["product"]}<!--{cfg}--></body></html>'
    name = product_texts.build_pages(str(tmp_path), render, [item, plain], {"abc123": [("/gb/gifts/for-coffee-and-tea-lovers/", "Gifts for coffee and tea lovers")]}, COUNTRIES, UI_LABELS)
    assert name == "sitemap-products.xml"
    page = (tmp_path / "p" / "abc123" / "index.html").read_text(encoding="utf-8")
    assert '<link rel="canonical" href="https://giftdetect.com/p/abc123/">' in page and "<h1>Stoneware mug</h1>" in page
    assert "Why it makes a good gift" in page and GOOD["w"] in page and '"@type": "Product"' in page
    assert 'href="/gb/gifts/for-coffee-and-tea-lovers/"' in page and 'rel="nofollow sponsored noopener"' in page
    assert not (tmp_path / "p" / "def456").exists()
    assert (tmp_path / "sitemap-products.xml").read_text(encoding="utf-8").count("<url>") == 1
