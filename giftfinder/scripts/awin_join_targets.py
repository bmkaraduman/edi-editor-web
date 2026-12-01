"""Awin programmes with a product feed that we have not joined yet, for the countries of the site.

    python3 scripts/awin_join_targets.py            # a table
    python3 scripts/awin_join_targets.py --json     # [{"id", "name", "region", "products"}]

From Awin's feed list (app/sources/awin_feeds.py). Shops whose whole range is adult products or
plainly no presents (SKIP) are left out. Joining itself needs the publisher's signed-in Awin session, so it is done in the
browser by the weekly task, not here.
"""
import json
import os
import re
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))

from app.config import COUNTRIES  # noqa: E402
from app.sources import awin_feeds  # noqa: E402
from app.sources.awin import ADULT_SHOP  # noqa: E402

# ranges that are never a present: not worth an application
SKIP = re.compile(r"esim|auto ?parts|tyre|tirendo|chemie|energy|canopy|led\b|lights 4|tickets?", re.I)


def targets():
    rows = awin_feeds.read_list()
    joined = {r["Advertiser ID"] for r in rows if r.get("Membership Status") == "active"}
    out = {}
    for r in rows:
        adv = r["Advertiser ID"]
        if adv in joined or r["Primary Region"] not in COUNTRIES or ADULT_SHOP.search(r["Advertiser Name"]) or SKIP.search(r["Advertiser Name"]):
            continue
        t = out.setdefault(adv, {"id": adv, "name": r["Advertiser Name"], "region": r["Primary Region"], "products": 0, "status": r.get("Membership Status", "")})
        t["products"] = max(t["products"], int(r.get("No of products") or 0))
    return sorted(out.values(), key=lambda t: -t["products"])


if __name__ == "__main__":
    ts = targets()
    if "--json" in sys.argv:
        print(json.dumps(ts, ensure_ascii=False))
    else:
        for t in ts:
            print(f"{t['id']:>8}  {t['region']}  {t['products']:>8}  {t['status']:12}  {t['name']}")
        print(f"{len(ts)} programmes not joined")
