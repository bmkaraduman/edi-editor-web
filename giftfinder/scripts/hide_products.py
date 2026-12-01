"""Take products off the site: python3 scripts/hide_products.py DIR
reads DIR/adult-*.txt (one product id per line, written by the product text writers for adult-only
products), adds the ids to content/blocked.json (the search engine and the export skip them) and
removes any stored texts of theirs."""
import glob
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
BLOCKED = os.path.join(HERE, "..", "content", "blocked.json")
CONTENT = os.path.join(HERE, "..", "content", "products")


def main(folder):
    ids = set()
    for name in glob.glob(os.path.join(folder, "adult-*.txt")):
        ids.update(x.strip() for x in open(name, encoding="utf-8") if x.strip())
    have = set(json.load(open(BLOCKED, encoding="utf-8"))) if os.path.exists(BLOCKED) else set()
    json.dump(sorted(have | ids), open(BLOCKED, "w", encoding="utf-8"), indent=0)
    ids |= have
    dropped = 0
    for name in glob.glob(os.path.join(CONTENT, "*.json")) + glob.glob(os.path.join(folder, "out-*.json")):
        try:
            texts = json.load(open(name, encoding="utf-8"))
        except ValueError:
            continue
        gone = [i for i in texts if i in ids]
        for i in gone:
            del texts[i]
        if gone:
            dropped += len(gone)
            json.dump(texts, open(name, "w", encoding="utf-8"), ensure_ascii=False, indent=0 if CONTENT in name else 1)
    print(f"{len(ids)} products blocked ({len(ids - have)} new); dropped {dropped} texts")


if __name__ == "__main__":
    main(sys.argv[1])
