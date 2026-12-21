"""Reviewed labels: checked against the taxonomy, stored per product with its title, applied by the
search engine only while the title is unchanged, and "hide" takes a product off the site."""
import json
import os
import sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "scripts"))

import review_labels  # noqa: E402
from app.ml.search import apply_reviewed  # noqa: E402

GOOD = {"gender": ["unisex"], "age": ["adult", "senior"], "occasion": ["birthday"], "personality": ["coffee_tea"], "category": ["kitchen"]}


def test_problems():
    assert review_labels.problems(GOOD) == []
    assert review_labels.problems(dict(GOOD, gender=["female", "male"]))
    assert review_labels.problems(dict(GOOD, age=[]))
    assert review_labels.problems(dict(GOOD, occasion=["easter"]))
    assert review_labels.problems(dict(GOOD, personality=["tech", "gamer", "music", "maker"]))
    assert review_labels.problems({k: v for k, v in GOOD.items() if k != "category"})
    assert review_labels.problems("hide")


def test_merge_stores_labels_and_hides(tmp_path, monkeypatch):
    catalog = [{"id": "a1", "title": "Espresso cups", "labels": {"gender": ["female"]}},
               {"id": "b2", "title": "Brake pads", "labels": {}},
               {"id": "c3", "title": "Mug", "labels": {}}]
    (tmp_path / "catalog.json").write_text(json.dumps(catalog))
    monkeypatch.setattr(review_labels, "CATALOG", str(tmp_path / "catalog.json"))
    monkeypatch.setattr(review_labels, "LABELS", str(tmp_path / "labels.json"))
    monkeypatch.setattr(review_labels, "BLOCKED", str(tmp_path / "blocked.json"))
    out = tmp_path / "work"
    out.mkdir()
    (out / "out-1.json").write_text(json.dumps({"a1": GOOD, "b2": "hide", "c3": dict(GOOD, age=["old"]), "zz": GOOD}))
    reviewed, hide, bad = review_labels.merge(str(out))
    assert set(reviewed) == {"a1"} and reviewed["a1"] == {"t": "Espresso cups", "l": GOOD}
    assert hide == {"b2"} and json.load(open(tmp_path / "blocked.json")) == ["b2"]
    assert {pid for pid, _ in bad} == {"c3", "zz"}
    assert review_labels.load(str(tmp_path / "labels.json")) == reviewed


def test_engine_takes_reviewed_labels_while_the_title_is_unchanged(tmp_path):
    path = tmp_path / "labels.json"
    review_labels.save({"a1": {"t": "Espresso cups", "l": GOOD}, "b2": {"t": "Old name", "l": GOOD}}, str(path))
    products = [{"id": "a1", "title": "Espresso cups", "labels": {"gender": ["female"]}},
                {"id": "b2", "title": "New name", "labels": {"gender": ["male"]}}]
    assert apply_reviewed(products, str(path)) == 1
    assert products[0]["labels"] == GOOD and products[0]["reviewed"]
    assert products[1]["labels"] == {"gender": ["male"]} and "reviewed" not in products[1]
