"""Labels checked by a reader: the text-mining labels (gender, age, occasion, personality, category)
of the most visible products, read and corrected product by product.

    python3 scripts/review_labels.py todo DIR [--limit 600] [--batch 80]
        writes DIR/batch-<n>.json: products the gift lists show, most visible first, that have no
        reviewed labels yet (or were renamed since), each with its current labels
    python3 scripts/review_labels.py merge DIR
        reads DIR/out-<n>.json ({"<id>": {"gender": [...], "age": [...], "occasion": [...],
        "personality": [...], "category": [...]}} or {"<id>": "hide"} for a product that is no gift
        at all), checks every label against app/taxonomy.FACETS, stores them in content/labels.json
        and adds the "hide" ids to content/blocked.json

The search engine (app/ml/search.py) takes reviewed labels as they are, instead of the
classifier's, and the facet model learns from them (app/ml/train.py).
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))

from app.taxonomy import FACETS  # noqa: E402

LABELS = os.path.join(HERE, "..", "content", "labels.json")
BLOCKED = os.path.join(HERE, "..", "content", "blocked.json")
QUEUE = os.path.join(HERE, "..", "app", "data", "product_queue.json")
CATALOG = os.path.join(HERE, "..", "app", "data", "catalog.json")
MAX = {"gender": 1, "age": 4, "occasion": 6, "personality": 3, "category": 1}


def load(path=None):
    """{id: {"t": title when reviewed, "l": {facet: [labels]}}}"""
    path = path or LABELS
    return json.load(open(path, encoding="utf-8")) if os.path.exists(path) else {}


def current(reviewed, pid, title):
    """The reviewed labels of a product, unless the shop has renamed it since."""
    r = reviewed.get(pid)
    return r["l"] if r and r.get("t") == title else None


def save(reviewed, path=None):
    path = path or LABELS
    with open(path, "w", encoding="utf-8") as f:           # one product per line: readable diffs
        f.write("{\n" + ",\n".join(f"{json.dumps(k)}: {json.dumps(v, ensure_ascii=False, sort_keys=True)}"
                                   for k, v in sorted(reviewed.items())) + "\n}\n")


def problems(labels):
    """Why a reviewed label set is refused (empty list: fine)."""
    if not isinstance(labels, dict):
        return ["not an object"]
    out = []
    for facet, allowed in FACETS.items():
        got = labels.get(facet)
        if not isinstance(got, list):
            out.append(f"{facet} missing")
            continue
        wrong = [l for l in got if l not in allowed]
        if wrong:
            out.append(f"{facet}: unknown {wrong}")
        if len(got) > MAX[facet] or len(set(got)) != len(got):
            out.append(f"{facet}: at most {MAX[facet]}, no repeats")
    if labels.get("gender") is not None and len(labels.get("gender") or []) != 1:
        out.append("gender: exactly one")
    if not labels.get("age"):
        out.append("age: at least one")
    extra = set(labels) - set(FACETS)
    if extra:
        out.append(f"unknown facets {sorted(extra)}")
    return out


def todo(out_dir, limit=600, batch=80):
    queue = json.load(open(QUEUE, encoding="utf-8")) if os.path.exists(QUEUE) else []
    catalog = {p["id"]: p for p in json.load(open(CATALOG, encoding="utf-8"))}
    blocked = set(json.load(open(BLOCKED, encoding="utf-8"))) if os.path.exists(BLOCKED) else set()
    reviewed = load()
    rows = []
    for q in queue:
        p = catalog.get(q["id"])
        if not p or p["id"] in blocked or current(reviewed, p["id"], p["title"]):
            continue
        rows.append({
            "id": p["id"], "country": p["country"], "title": p["title"],
            "description": " ".join((p.get("description") or "").split())[:500], "brand": p.get("brand", ""),
            "shop": p.get("merchant_name", ""), "category": p.get("category_path") or p.get("category", ""),
            "price": f'{p["price"]} {p.get("currency", "")}'.strip(),
            "labels": {f: (p.get("labels") or {}).get(f, []) for f in FACETS},
        })
        if len(rows) >= limit:
            break
    os.makedirs(out_dir, exist_ok=True)
    n = 0
    for i in range(0, len(rows), batch):
        n += 1
        json.dump(rows[i:i + batch], open(os.path.join(out_dir, f"batch-{n}.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    done = sum(1 for q in queue if q["id"] in reviewed)
    print(f"{len(rows)} products to review in {n} batches ({out_dir}/batch-<n>.json); {done} of {len(queue)} listed products reviewed")
    return n


def merge(out_dir):
    catalog = {p["id"]: p for p in json.load(open(CATALOG, encoding="utf-8"))}
    reviewed, hide, bad, changed = load(), set(), [], 0
    for name in sorted(os.listdir(out_dir)):
        if not re.fullmatch(r"out-\d+\.json", name):
            continue
        try:
            got = json.load(open(os.path.join(out_dir, name), encoding="utf-8"))
        except ValueError as e:
            bad.append((name, f"not valid JSON: {e}"))
            continue
        for pid, labels in got.items():
            p = catalog.get(pid)
            if not p:
                bad.append((pid, "not in the catalog"))
                continue
            if labels == "hide":
                hide.add(pid)
                continue
            errs = problems(labels)
            if errs:
                bad.append((pid, "; ".join(errs)))
                continue
            labels = {f: labels[f] for f in FACETS}
            before = {f: sorted((p.get("labels") or {}).get(f, [])) for f in FACETS}
            changed += before != {f: sorted(v) for f, v in labels.items()}
            reviewed[pid] = {"t": p["title"], "l": labels}
    for pid in hide:
        reviewed.pop(pid, None)
    save(reviewed)
    if hide:
        have = set(json.load(open(BLOCKED, encoding="utf-8"))) if os.path.exists(BLOCKED) else set()
        json.dump(sorted(have | hide), open(BLOCKED, "w", encoding="utf-8"), indent=0)
    ok = sum(1 for name in os.listdir(out_dir) if re.fullmatch(r"out-\d+\.json", name))
    print(f"reviewed labels stored: {len(reviewed)} in all, {changed} corrected in this run, {len(hide)} hidden as no gift; refused {len(bad)} ({ok} files)")
    for pid, why in bad[:40]:
        print(f"  refused {pid}: {why}")
    return reviewed, hide, bad


if __name__ == "__main__":
    args = sys.argv[1:]
    if len(args) >= 2 and args[0] == "todo":
        opt = dict(zip(args[2::2], args[3::2]))
        todo(args[1], int(opt.get("--limit", 600)), int(opt.get("--batch", 80)))
    elif len(args) == 2 and args[0] == "merge":
        merge(args[1])
    else:
        sys.exit(__doc__)
