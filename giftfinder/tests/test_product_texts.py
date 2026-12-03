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
    item.update(rt="£15.00", rp=15.0, dl={"off": 17, "text": "10% off with code MUG10", "code": "MUG10"}, det={"condition": "new", "stock": "in", "gtin": "4006381333931"})
    plain = dict(item, id="def456", od="", why="")
    render = lambda lang, head, html="", cfg=None, slots=None: f'<html lang="{lang}"><head>{head}</head><body>{slots["product"]}<!--{cfg}--></body></html>'
    name = product_texts.build_pages(str(tmp_path), render, [item, plain], {"abc123": [("/gb/gifts/for-coffee-and-tea-lovers/", "Gifts for coffee and tea lovers")]}, COUNTRIES, UI_LABELS)
    assert name == "sitemap-products.xml"
    page = (tmp_path / "p" / "abc123" / "index.html").read_text(encoding="utf-8")
    assert '<link rel="canonical" href="https://giftdetect.com/p/abc123/">' in page and "<h1>Stoneware mug</h1>" in page
    assert "Why it makes a good gift" in page and GOOD["w"] in page and '"@type": "Product"' in page
    assert 'href="/gb/gifts/for-coffee-and-tea-lovers/"' in page and 'rel="nofollow sponsored noopener"' in page
    assert '"priceType": "https://schema.org/StrikethroughPrice", "price": "15.00"' in page and '"availability": "https://schema.org/InStock"' in page
    assert '"itemCondition": "https://schema.org/NewCondition"' in page and '"gtin": "4006381333931"' in page
    assert '<s class="was">£15.00</s><span class="off">−17%</span>' in page and "<code>MUG10</code>" in page
    assert not (tmp_path / "p" / "def456").exists()
    assert (tmp_path / "sitemap-products.xml").read_text(encoding="utf-8").count("<url>") == 1


def test_results_are_spread_so_neighbours_differ():
    from app.ml.search import spread
    rows = [("toys", "a", "bean bag")] * 3 + [("home", "b", "candle set"), ("toys", "a", "bean bag"), ("food", "c", "tea box"), ("home", "b", "candle jar")]
    out = spread(list(enumerate(rows)), lambda r: r[1])
    kinds = [k for _, k in out]
    assert sorted(i for i, _ in out) == list(range(len(rows)))            # nothing dropped
    assert out[0][0] == 0                                                 # the best match stays first
    assert all(a[0] != b[0] for a, b in zip(kinds[:5], kinds[1:5]))       # no two of a category side by side while others are in reach
    same = [("toys", "a", "x")] * 4
    assert [i for i, _ in spread(list(enumerate(same)), lambda r: r[1])] == [0, 1, 2, 3]   # one category only: the ranking as it was
