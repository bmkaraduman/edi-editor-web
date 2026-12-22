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


def test_our_title_is_checked():
    assert product_texts.problems({"description": SHOP}, dict(GOOD, n="Glazed stoneware coffee mug, 350 ml")) == []
    assert product_texts.problems({"description": SHOP}, dict(GOOD, n="Mug"))
    assert product_texts.title_problems("Mug — the best") and product_texts.title_problems("<b>Mug</b> for coffee lovers")


def test_only_products_with_texts_get_a_page(tmp_path):
    import json
    item = {"id": "abc1234567890def", "c": "GB", "t": "Stoneware mug", "p": 12.5, "pt": "£12.50", "m": "Mug Shop", "u": "https://shop.example/mug",
            "i": "https://img.example/mug.jpg", "lab": {"personality": ["coffee_tea"]}, "od": GOOD["d"], "why": GOOD["w"], "on": "Glazed stoneware mug, 350 ml"}
    item.update(rt="£15.00", rp=15.0, dl={"off": 17, "text": "10% off with code MUG10", "code": "MUG10"}, det={"condition": "new", "stock": "in", "gtin": "4006381333931"})
    plain = dict(item, id="def4567890abcdef", od="", why="")
    render = lambda lang, head, html="", cfg=None, slots=None: f'<html lang="{lang}"><head>{head}</head><body>{slots["product"]}<script>window.BLOG={json.dumps(cfg)};</script></body></html>'
    names = product_texts.build_pages(str(tmp_path), render, [item, plain], {item["id"]: [("/gb/gifts/for-coffee-and-tea-lovers/", "Gifts for coffee and tea lovers")]}, COUNTRIES, UI_LABELS)
    assert names == ["sitemap-products-1.xml"]
    row = json.loads((tmp_path / "pdata" / "abc.json").read_text(encoding="utf-8"))[item["id"]]
    shell = (tmp_path / "pdata" / "shell-GB.tpl").read_text(encoding="utf-8")
    assert "<!--HEAD-->" in shell and "<!--PRODUCT-->" in shell and '"product": "PRODUCT_ID"' in shell     # what functions/p/[[path]].js replaces
    page = shell.replace("<!--HEAD-->", row["h"]).replace("<!--PRODUCT-->", row["b"])
    assert row["c"] == "GB" and row["d"] == GOOD["d"] and row["w"] == GOOD["w"]
    assert f'<link rel="canonical" href="https://giftdetect.com/p/{item["id"]}/">' in page and "<h1>Glazed stoneware mug, 350 ml</h1>" in page
    assert "Why it makes a good gift" in page and GOOD["w"] in page and '"@type": "Product"' in page
    assert 'href="/gb/gifts/for-coffee-and-tea-lovers/"' in page and 'rel="nofollow sponsored noopener"' in page
    assert '"priceType": "https://schema.org/StrikethroughPrice", "price": "15.00"' in page and '"availability": "https://schema.org/InStock"' in page
    assert '"itemCondition": "https://schema.org/NewCondition"' in page and '"gtin": "4006381333931"' in page
    assert '<s class="was">£15.00</s><span class="off">−17%</span>' in page and "<code>MUG10</code>" in page
    assert not (tmp_path / "pdata" / "def.json").exists()
    assert (tmp_path / "sitemap-products-1.xml").read_text(encoding="utf-8").count("<url>") == 1


def test_merge_takes_a_title_for_current_texts(tmp_path, monkeypatch):
    import json
    catalog = [{"id": "p1", "country": "GB", "title": "Stoneware mug", "description": SHOP}, {"id": "p2", "country": "GB", "title": "Tea box", "description": ""}]
    (tmp_path / "catalog.json").write_text(json.dumps(catalog))
    content = tmp_path / "products"
    content.mkdir()
    (content / "GB.json").write_text(json.dumps({"p1": dict(GOOD, t="Stoneware mug")}))
    monkeypatch.setattr(product_texts, "CATALOG", str(tmp_path / "catalog.json"))
    monkeypatch.setattr(product_texts, "CONTENT", str(content))
    out = tmp_path / "out"
    out.mkdir()
    (out / "out-1.json").write_text(json.dumps({"p1": {"n": "Glazed stoneware mug, 350 ml"}, "p2": {"n": "Loose leaf tea gift box"}}))
    ok, bad = product_texts.merge(str(out))
    stored = json.loads((content / "GB.json").read_text())
    assert ok == 1 and bad == [("p2", "has no current texts")]
    assert stored["p1"]["n"] == "Glazed stoneware mug, 350 ml" and stored["p1"]["d"] == GOOD["d"] and "p2" not in stored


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
