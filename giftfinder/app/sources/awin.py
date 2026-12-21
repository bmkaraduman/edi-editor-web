"""Awin product-feed connector (Etsy, OTTO, Fnac, Cdiscount, Coolblue, Thalia,
Douglas, Nature & Découvertes ...).

Awin's "Create-a-Feed" gives a CSV download URL. Two ways to configure it:
  AWIN_FEED_<merchant_id>=<url>   one feed per merchant, e.g. AWIN_FEED_otto=...
  AWIN_FEED_ALL_<CC>=<url> [<url> ...]
                                  combined feeds with several advertisers for a country,
                                  separated by spaces (Create-a-Feed URLs contain commas),
                                  e.g. one Awin-format Create-a-Feed URL plus the
                                  Google-format feeds of shops that only offer that format;
                                  rows are split by the merchant_id / advertiser_id column
                                  (matched to config `mid`, unknown advertisers become
                                  "awin_<id>" merchants)
AWIN_AFFILIATE_ID is used for click tracking of products without a deep link.
The feed's `aw_deep_link` is already a tracked URL, so it is kept as the product URL.

A combined feed can hold hundreds of thousands of rows from shops that mostly
sell non-gifts (office supplies, network cables ...). The download is streamed
and every advertiser gets at most `limit` products, picked by `Sample`
sampling so the catalog gets a spread of each shop's range instead of its first
rows; rows whose text mentions a gift word ("Geschenk", "gift", "cadeau" ...)
are preferred.

Non-gifts never enter the catalog: rows in an Awin category that is never a present
(NOT_GIFT_CATEGORIES) are skipped, and so are rows whose title / category / keywords
hit a "not a present" rule (screws, taps, cables, spare parts ... see
app/data/rules.py). Create-a-Feed ignores its category filter once advertisers are
picked, so both checks run here.
"""
import csv
import gzip
import heapq
import html
import io
import itertools
import json
import os
import re

import requests

from ..config import COUNTRIES, GIFT_WORDS, MERCHANTS
from ..data.rules import GIFT_FLOOR, KEEP_STEMS, kept_for_category, match_rules
from ..ml.labeling import strong_text
from ..ml.preprocess import normalize
from . import awin_feeds
from .base import Product, Source
from .csv_feed import parse_price, pick
from .images import is_placeholder

csv.field_size_limit(1 << 30)     # some advertisers ship 25k-character descriptions
MAX_DESCRIPTION = 2000

# Awin taxonomy ids (category_id column) of ranges that are never a present.
NOT_GIFT_CATEGORIES = {
    596: "Office Supplies", 209: "Printer Consumables", 210: "Printers", 211: "Scanners", 68: "Software",
    130: "Cables", 537: "Cables, Parts & Power Supplies", 62: "Computer Components", 71: "CPUs", 75: "Graphics Cards",
    603: "RAM", 69: "Storage Media", 220: "Hard Drives", 226: "Networking", 224: "Bluetooth Adapters", 228: "Wireless Adapters",
    65: "Input Devices", 85: "Monitors", 83: "Computers", 84: "Laptops", 64: "Hardware", 348: "Mobile Phones",
    349: "Other Telephones", 358: "House Telephones", 360: "Video Conferencing", 86: "Headsets", 475: "Home Security",
    563: "In-Car Entertainment", 633: "Appliance Spares", 375: "Vacuum Cleaners", 616: "Cleaning",
    121: "Health", 594: "Oral Health", 123: "Nutrition", 125: "Vitamins & Supplements", 127: "Diet", 255: "Support Aids",
    422: "Bathrooms & Accessories", 436: "Bespoke Bathrooms", 426: "General Household", 470: "House Accessories",
    450: "Tables", 448: "Chairs", 449: "Sofas", 424: "Furniture", 452: "Storage", 469: "Furniture Accessories",
    459: "Garden Tools", 425: "Garden", 457: "Garden & Leisure", 458: "Sheds & Garden Furniture", 428: "DIY",
}
# shops whose whole range is adult products: nothing of theirs is listed (see the `adult` rule for single products)
ADULT_SHOP = re.compile(r"\b(sex|sexual|sextoys?|erotic|erotik|erotiek|pleasure|intimat\w*|adult toys?|tu mando circle|body body|sedusia|sitre)\b", re.I)
# single adult products of general shops, by the shop's own category path ("... > Intiem > Intieme speeltjes") or plain words
# anywhere in the row; the `adult` rule only sees title, keywords and category, and these shops give coy titles
ADULT_PATH = re.compile(r"(^|>)\s*(intiem|intimate|intiimi|intim|intieme speeltjes|intimate play|intiimilelut|intim leget\S*|voksen leget\S*|"
                        r"vuxen ?leksaker[^>]*|intimo per gambe|anello fallico)\s*(>|$)", re.I)
ADULT_TEXT = re.compile(r"\b(sex ?toys?|sexspielzeug|sexleget\S*|dildos?|penis ?ring\w*|cock ?ring\w*|anal ?plug\w*|butt ?plug\w*|clitor\w+|klitor\w+|"
                        r"g-?spot|masturbat\w+|bondage|bdsm|crotchless|loveboxxx?|ouvert[\w .-]{0,30}strumpfhose|condoms?|kondome?)\b", re.I)


def adult_row(title, desc, category_path):
    return bool(ADULT_PATH.search(category_path or "") or ADULT_TEXT.search(f"{title} {desc}"))
# furniture is no classic present but has a category page of its own: rows in these Awin
# categories pass when a `keep` rule in app/data/rules.py names them (sofa, armchair, wardrobe)
FURNITURE_CATEGORIES = {450, 448, 449, 424}


# Countries whose product ids (and /p/<id> pages) predate multi-country shops; they keep the
# plain id. Elsewhere the country is part of the id, because one advertiser can sell the same
# product in several countries (WAU: CA, PL, FI, RO, DK) and each country needs its own copy.
PLAIN_ID_COUNTRIES = {"DE", "NL", "FR", "US", "TR"}


def external_id(country, row_id):
    return row_id if country in PLAIN_ID_COUNTRIES else f"{country}:{row_id}"


def is_gift(product):
    """False when a "not a present" rule decides the product (gift prior below GIFT_FLOOR)."""
    strong = strong_text(product.title, product.keywords, product.category, product.category_path, product.product_type, product.brand)
    _, hit, gift = match_rules(strong)
    return gift >= GIFT_FLOOR or kept_for_category(hit)


def kept_row(text, title, keywords, category, category_path, product_type, brand):
    """A row without any search word that a `keep` rule still wants (a sofa in a furniture shop)."""
    if not any(s in text for s in KEEP_STEMS):
        return False
    return kept_for_category(match_rules(strong_text(title, keywords, category, category_path, product_type, brand))[1])


def open_feed(url, timeout=120):
    """Stream a Create-a-Feed URL (or a local path) as decoded text, gunzipping on the fly."""
    if os.path.exists(url):
        buf = open(url, "rb")
    else:
        r = requests.get(url, stream=True, timeout=timeout)
        r.raise_for_status()
        r.raw.decode_content = True
        r.raw.auto_close = False      # gzip peeks past the last member; a closed stream would raise
        buf = io.BufferedReader(r.raw, 1 << 20)
    if buf.peek(2)[:2] == b"\x1f\x8b":
        buf = gzip.GzipFile(fileobj=buf)
    return io.TextIOWrapper(buf, encoding="utf-8-sig", errors="ignore", newline="")   # Google-format feeds start with a BOM


class Sample:
    """At most `cap` items of a stream, the same ones every week: an item's rank is its id (a
    hash, so the choice is as even as a random one) and the lowest ranks stay. A product therefore
    keeps its place for as long as its shop lists it, whatever else the feed gains or loses, and a
    product in `first` (we wrote our own texts for it) comes before every other. A random sample
    drew a new set at each ingest and threw two thirds of the written texts away."""

    def __init__(self, cap, first=()):
        self.cap, self.first, self.heap, self.seen = cap, first, [], 0

    def add(self, item, keep=None):
        """`keep(item)` is only asked when the item would enter the sample (it can be slow)."""
        self.seen += 1
        rank = (item.id not in self.first, item.id)
        if self.cap <= 0 or (len(self.heap) >= self.cap and rank >= self.heap[0][0].rank):
            return
        if keep is not None and not keep(item):
            return
        entry = (_Last(rank), item)
        heapq.heappush(self.heap, entry) if len(self.heap) < self.cap else heapq.heapreplace(self.heap, entry)

    @property
    def items(self):
        return [item for _, item in sorted(self.heap, key=lambda e: e[0].rank)]


class _Last:
    """Orders a heap by highest rank first, so its top is the item to drop next."""

    def __init__(self, rank):
        self.rank = rank

    def __lt__(self, other):
        return self.rank > other.rank


def with_texts(country):
    """Ids of the country's products that have our own texts (content/products/<CC>.json)."""
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "content", "products", f"{country}.json")
    try:
        return set(json.load(open(path, encoding="utf-8")))
    except (OSError, ValueError):
        return set()


class AwinSource(Source):
    name = "awin"

    def __init__(self, country):
        super().__init__(country)
        self.feeds = {m["id"]: os.environ.get(f"AWIN_FEED_{m['id']}")
                      for m in MERCHANTS[country] if m["network"] == "awin"}
        self.feeds = {k: v for k, v in self.feeds.items() if v}
        # Awin's feed list knows which shops have approved us (awin_feeds.py); the fixed
        # AWIN_FEED_ALL_<CC> list is the fallback when it cannot be read
        found = awin_feeds.feeds_for(country) if country in COUNTRIES else []
        combined = [url for _, _, url in found] or (os.environ.get(f"AWIN_FEED_ALL_{country}") or "").split()
        if found:
            print(f"  awin feed list: {len({a for a, _, _ in found})} active advertisers, {len(found)} feeds for {country}")
        for i, url in enumerate(combined):
            self.feeds[f"*{i}"] = url
        self.by_mid = {m["mid"]: m["id"] for m in MERCHANTS[country] if m["network"] == "awin"}

    def available(self):
        return bool(self.feeds)

    @staticmethod
    def _rows(reader, max_rows):
        """The feed's rows, at most max_rows; a download that breaks off keeps what it had."""
        try:
            for n, row in enumerate(reader):
                if n >= max_rows:
                    print(f"  awin feed cut at {max_rows} rows")
                    return
                yield row
        except Exception as e:
            print(f"  awin feed broke off: {type(e).__name__}")

    def fetch(self, queries, limit=50):
        """Yield up to `limit` products per advertiser from every configured feed."""
        cinfo = COUNTRIES[self.country]
        words = {w for q in queries for w in q.lower().split()}
        gift_words = GIFT_WORDS.get(cinfo["lang"], []) + GIFT_WORDS["en"]
        texted = with_texts(self.country)
        max_rows = int(os.environ.get("AWIN_MAX_ROWS", "150000"))      # of one feed; some shops list a million posters
        failed = 0
        for feed_merchant, url in self.feeds.items():
            # merchant -> (rows mentioning a gift word, other matching rows)
            pools = {}
            try:
                reader = csv.DictReader(open_feed(url))
                rows = self._rows(reader, max_rows)
                first = next(rows, None)
            except Exception as e:                 # one shop's feed is down: the others still load
                failed += 1
                print(f"  awin feed {feed_merchant} failed: {type(e).__name__}")
                if failed == len(self.feeds):
                    raise
                continue
            for row in itertools.chain([first] if first else [], rows):
                title = html.unescape(pick(row, "product_name", "title")).strip()
                desc = html.unescape(pick(row, "description", "product_short_description"))
                # main picture: the first real one; a stand-in ("noimage.gif") falls back to the gallery
                candidates = [pick(row, c) for c in ("merchant_image_url", "image_link", "aw_image_url", "large_image",
                                                     "alternate_image", "alternate_image_two", "alternate_image_three", "alternate_image_four")]
                candidates += [u.strip() for u in pick(row, "additional_image_link").split(",")]
                image = next((u for u in candidates if u and not is_placeholder(u)), "")
                if not title or not image:          # rule: a product without a picture is never shown
                    continue
                if ADULT_SHOP.search(pick(row, "merchant_name", "advertiser_name")):
                    continue
                cid = int(pick(row, "category_id")) if pick(row, "category_id").isdigit() else None
                if cid in NOT_GIFT_CATEGORIES and cid not in FURNITURE_CATEGORIES:
                    continue
                if feed_merchant.startswith("*"):
                    mid = pick(row, "merchant_id", "advertiser_id", "merchant_product_id_source")
                    merchant_id = self.by_mid.get(str(mid), f"awin_{mid}" if mid else "awin_unknown")
                else:
                    merchant_id = feed_merchant
                keywords = pick(row, "keywords")
                category = pick(row, "merchant_category", "category_name")
                category_path = pick(row, "merchant_product_category_path")
                product_type = pick(row, "product_type")
                if adult_row(title, desc, f"{category} > {category_path}"):
                    continue
                text = f"{title} {desc} {keywords} {category} {category_path} {product_type}".lower()
                kept = None
                if cid in FURNITURE_CATEGORIES or not any(w in text for w in words):
                    # Awin's furniture categories only let through what a `keep` rule wants (a sofa, not a shelf bracket)
                    kept = kept_row(normalize(text), title, keywords, category, category_path, product_type, pick(row, "brand_name", "brand"))
                    if not kept:
                        continue
                price = parse_price(pick(row, "search_price", "store_price", "price", "sale_price"))
                if price is None:
                    continue
                rrp = parse_price(pick(row, "rrp_price", "product_price_old")) or 0.0
                sale = parse_price(pick(row, "sale_price"))
                if sale and sale < price:          # Google format: price is the list price
                    rrp, price = price, sale
                images = []
                extra = [pick(row, c) for c in ("large_image", "alternate_image", "alternate_image_two", "alternate_image_three", "alternate_image_four")]
                extra += pick(row, "additional_image_link").split(",")     # Google format: comma-separated list
                for u in (x.strip() for x in extra):
                    if u and u != image and u not in images and not is_placeholder(u):
                        images.append(u)
                images = images[:6]
                details = {k: pick(row, c) for k, c in (
                    ("colour", "colour"), ("condition", "condition"), ("model", "product_model"),
                    ("dimensions", "dimensions"), ("specifications", "specifications"),
                    ("delivery_cost", "delivery_cost"), ("promotion", "promotional_text"),
                    ("short_description", "product_short_description"))}
                details = {k: v[:400] for k, v in details.items() if v}
                # for the product page's structured data: the article's numbers and whether the shop has it
                gtin = re.sub(r"\D", "", pick(row, "ean", "product_GTIN", "gtin", "upc", "isbn"))
                if len(gtin) in (8, 12, 13, 14):
                    details["gtin"] = gtin
                if pick(row, "mpn"):
                    details["mpn"] = pick(row, "mpn")[:70]
                stock = pick(row, "in_stock", "stock_status", "availability").strip().lower()
                if stock:
                    details["stock"] = "out" if stock in ("0", "no", "false") or "out" in stock or "sold" in stock else "in"
                if details.get("stock") == "out":      # nothing to give: a product the shop cannot deliver is not listed
                    continue
                product = Product(
                    id=Product.make_id(merchant_id, external_id(self.country, pick(row, "aw_product_id", "merchant_product_id", "id"))),
                    country=self.country, lang=cinfo["lang"], merchant_id=merchant_id, title=title,
                    description=desc[:MAX_DESCRIPTION], price=price, currency=pick(row, "currency") or cinfo["currency"],
                    url=pick(row, "aw_deep_link", "link", "merchant_deep_link"), image=image,
                    brand=pick(row, "brand_name", "brand"), category=category,
                    source="awin", merchant_name=pick(row, "merchant_name", "advertiser_name"),
                    images=images, keywords=keywords, category_path=category_path, product_type=product_type,
                    rrp=rrp if rrp > price else 0.0, details=details,
                )
                if merchant_id not in pools:
                    pools[merchant_id] = (Sample(limit, texted), Sample(limit, texted))
                tier = 0 if any(g in text for g in gift_words) else 1
                pools[merchant_id][tier].add(product, keep=is_gift)
            for merchant_id, (gifts, rest) in pools.items():
                # products with our texts first (of either kind), then gift-word rows, then the rest
                chosen = sorted(gifts.items + rest.items[:limit], key=lambda p: p.id not in texted)[:limit]
                print(f"  awin {merchant_id}: {len(chosen)} of {gifts.seen + rest.seen} matching rows ({gifts.seen} mention a gift word)")
                yield from chosen
