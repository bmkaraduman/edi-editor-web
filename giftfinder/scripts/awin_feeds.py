"""What Awin's feed list gives the site today: active shops and feeds per country, the
countries that are new or gone compared with the catalog, and regions without a site country.

    python3 scripts/awin_feeds.py

Reads .env like the ingest does; prints no URLs (they carry the feed key).
"""
import json
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))

from app.config import ACTIVE_COUNTRIES, COUNTRIES  # noqa: E402
from app.sources import awin_feeds  # noqa: E402

CATALOG = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "app", "data", "catalog.json")


def main():
    rows = awin_feeds.read_list()
    if not rows:
        sys.exit("no feed list: set AWIN_FEED_LIST or one AWIN_FEED_ALL_<CC> feed URL in .env")
    per, other = awin_feeds.summary(rows)
    have = {}
    if os.path.exists(CATALOG):
        for p in json.load(open(CATALOG, encoding="utf-8")):
            if p.get("source") == "awin":
                have[p["country"]] = have.get(p["country"], 0) + 1
    print(f"{len(awin_feeds.active(rows))} active feeds of {len(rows)}")
    print(f"{'country':8} {'shops':>6} {'feeds':>6} {'in catalog':>11}")
    for cc, (shops, feeds) in sorted(per.items(), key=lambda x: -x[1][0]):
        note = "" if cc in ACTIVE_COUNTRIES else "  (not in ACTIVE_COUNTRIES)"
        note += "  NEW" if cc in ACTIVE_COUNTRIES and not have.get(cc) else ""
        print(f"{cc:8} {shops:>6} {feeds:>6} {have.get(cc, 0):>11}{note}")
    gone = [cc for cc in have if cc not in per]
    if gone:
        print("in the catalog but no active shop any more:", " ".join(gone))
    if other:
        print("active shops in regions the site has no country for: " + ", ".join(f"{r} {len(n)}" for r, n in sorted(other.items(), key=lambda x: -len(x[1]))))
    return per


if __name__ == "__main__":
    main()
