"""Which Awin feeds a country reads, taken from Awin's own feed list instead of a fixed list.

Awin publishes a CSV of every product feed with the publisher's membership status. Reading it
at ingest time means a shop that approved us last week is in the catalog this week, a shop
that left is gone, and a country opens by itself once its first shop is active: nobody has to
edit AWIN_FEED_ALL_<CC>.

The list's address carries the publisher's feed key, so it is never written down here: it is
AWIN_FEED_LIST, or it is derived from any configured AWIN_FEED_ALL_<CC> feed URL (same
publisher, same key). AWIN_FEEDS=static turns the discovery off.
"""
import csv
import io
import os
import re
import tempfile
import time

import requests

from ..config import COUNTRIES

LANGUAGES = {"English": "en", "German": "de", "Dutch": "nl", "French": "fr", "Polish": "pl", "Italian": "it", "Spanish": "es",
             "Swedish": "sv", "Finnish": "fi", "Danish": "da", "Portuguese": "pt", "Romanian": "ro", "Turkish": "tr"}
CACHE_SECONDS = 6 * 3600        # one run ingests the countries one after the other: fetch the list once


def _configured():
    return [u for k, v in os.environ.items() if k.startswith("AWIN_FEED_ALL_") for u in v.split()]


def list_url():
    """The feed list's address, or None when there is nothing to derive it from."""
    if os.environ.get("AWIN_FEED_LIST"):
        return os.environ["AWIN_FEED_LIST"]
    for u in _configured():
        m = re.match(r"(https://ui\.awin\.com/productdata-darwin-download/publisher/\d+/[^/]+/\d+)/feed/", u)
        if m:
            return m.group(1) + "/feedList"
    return None


def template():
    """A configured Create-a-Feed URL with our column set; its feed ids and language are swapped per feed."""
    for u in _configured():
        if re.search(r"/datafeed/download/apikey/[^/]+/language/[a-z]{2}/fid/[\d,]+/", u):
            return with_columns(u)
    return None


# asked for on top of the configured columns: the article's numbers and stock, for the product pages' structured data
EXTRA_COLUMNS = ["ean", "mpn", "upc", "isbn", "product_GTIN", "in_stock", "stock_status"]


def with_columns(url):
    m = re.search(r"/columns/([^/]+)/", url)
    if not m:
        return url
    cols = m.group(1).split(",")
    return url[:m.start(1)] + ",".join(cols + [c for c in EXTRA_COLUMNS if c not in cols]) + url[m.end(1):]


def read_list():
    """Every row of Awin's feed list (cached for a few hours in the temp folder), or [] when unavailable."""
    url = list_url()
    if not url or os.environ.get("AWIN_FEEDS", "auto") == "static":
        return []
    cache = os.path.join(tempfile.gettempdir(), "giftdetect-awin-feedlist.csv")
    if not (os.path.exists(cache) and time.time() - os.path.getmtime(cache) < CACHE_SECONDS and os.path.getsize(cache) > 1000):
        try:
            r = requests.get(url, timeout=120)
            r.raise_for_status()
            if "Advertiser ID" not in r.text[:400]:
                raise ValueError("not a feed list")
            with open(cache, "w", encoding="utf-8") as f:
                f.write(r.text.lstrip("﻿"))
            os.chmod(cache, 0o600)                 # the rows' URLs carry the feed key
        except Exception as e:                     # Awin down: the caller falls back to the configured feeds
            print(f"  awin feed list unavailable ({type(e).__name__}); using the configured feeds")
            return []
    with open(cache, encoding="utf-8") as f:
        return list(csv.DictReader(io.StringIO(f.read())))


def active(rows):
    return [r for r in rows if r.get("Membership Status") == "active" and int(r.get("No of products") or 0) > 0]


def feeds_for(country, rows=None):
    """[(advertiser id, advertiser name, url)] of the feeds to read for a country: the active
    advertisers whose primary region it is, in the country's language; one feed format per
    advertiser (Awin's own, which has more columns, before the Google one)."""
    rows = active(read_list() if rows is None else rows)
    lang = COUNTRIES[country]["lang"]
    mine = [r for r in rows if r["Primary Region"] == country and LANGUAGES.get(r["Language"], lang) == lang]
    by_adv = {}
    for r in mine:
        by_adv.setdefault(r["Advertiser ID"], []).append(r)
    tpl, out = template(), []
    for adv, rs in by_adv.items():
        fmt = "Awin" if any(r["Datafeed Format"] == "Awin" for r in rs) else rs[0]["Datafeed Format"]
        for r in rs:
            if r["Datafeed Format"] != fmt:
                continue
            url = r["URL"]
            if fmt == "Awin" and tpl and r["Feed ID"].isdigit():
                url = re.sub(r"/fid/[\d,]+/", f"/fid/{r['Feed ID']}/", re.sub(r"/language/[a-z]{2}/", f"/language/{lang}/", tpl))
            out.append((adv, r["Advertiser Name"], url))
    return out


def summary(rows=None):
    """{country: (advertisers, feeds)} for the site's countries, and the regions we have shops in but no site for."""
    rows = active(read_list() if rows is None else rows)
    per = {}
    for cc in COUNTRIES:
        fs = feeds_for(cc, rows)
        if fs:
            per[cc] = (len({a for a, _, _ in fs}), len(fs))
    other = {}
    for r in rows:
        if r["Primary Region"] not in COUNTRIES:
            other.setdefault(r["Primary Region"], set()).add(r["Advertiser Name"])
    return per, other
