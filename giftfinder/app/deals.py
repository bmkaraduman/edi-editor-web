"""Campaign products ("deals"): what the search shows under "only campaign gifts".

A product is a deal when one of these holds:
  - its shop's feed gives a former price MIN_OFF..MAX_OFF percent above today's price;
  - its feed row carries a voucher text with a number in it ("10% Rabatt mit Gutscheincode X");
  - its shop runs an active offer in Awin's Offers API for a programme we have joined
    (advertiser campaigns reach publishers as these offers): one with a voucher code and an
    amount in its title ("15% off everything"), shown on the shop's products.

The third needs AWIN_API_TOKEN and AWIN_PUBLISHER_ID in giftfinder/.env (created at ui.awin.com/awin-api). Without
it that part is empty and the first two still work. refresh() fetches the offers and stores
them in app/data/offers.json; everything else only reads that file, so the search engine and
the tests never touch the network.
"""
import datetime
import json
import os
import re
import time

DATA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")
OFFERS = os.path.join(DATA, "offers.json")
API = "https://api.awin.com/publisher/{pid}/promotions"
PAUSE = 3.5
MIN_OFF, MAX_OFF = 5, 80          # percent; more than MAX_OFF is a feed error far more often than a bargain
# a voucher or reduction, not "free delivery" or a slogan: an amount and a word for it
AMOUNT = re.compile(r"\d\s*(%|€|£|\$|eur\b|gbp\b|usd\b|zł|kr\b|lei\b|r\$)", re.I)
WORD = re.compile(r"code|gutschein|rabatt|spar|coupon|voucher|promo|r[ée]duc|remise|sconto|korting|descuento|descont|cup[oó]n|cupom|"
                  r"kod\b|rabat|zniżk|alennus|reducere|indirim|kupon|\boff\b|save|discount|sale\b", re.I)


# a shop's voucher is shown on all its products, so the one for the whole shop goes first
WIDE = re.compile(r"sitewide|site-wide|everything|all orders|all products|entire|any order|auf alles|gesamte|alle produkte|tout le site|"
                  r"todo el|tutto il|hele assortiment|op alles|wszystk", re.I)
MINIMUM = re.compile(r"\bover\b|\bab\b|\bmin|\bspend|\+|\bfirst\b|new customer|neukunden|erst", re.I)


GIFT_CARD = re.compile(r"gift ?card|gift voucher|e-?gift|cadeaubon|cadeaukaart|gutschein|geschenkkarte|carte cadeau|ch[eè]que cadeau|"
                       r"buono regalo|tarjeta regalo|presentkort|lahjakortti|gavekort|karta podarunkowa|vale[- ]presente|card cadou", re.I)


def percent_off(p):
    """The reduction in percent the shop's feed states, or 0."""
    rrp, price = p.get("rrp") or 0, p.get("price") or 0
    if not rrp or not price or rrp <= price:
        return 0
    off = round(100 * (1 - price / rrp))
    return off if MIN_OFF <= off <= MAX_OFF else 0


def voucher_text(text):
    """A feed's promotional text, if it is a voucher or a reduction."""
    text = " ".join((text or "").split())
    return text[:160] if text and "$$" not in text and AMOUNT.search(text) and WORD.search(text) else ""


def _regions(o):
    r = o.get("regions") or {}
    if r.get("all"):
        return None
    out = set()
    for x in r.get("list") or []:
        code = x.get("countryCode") or x.get("code") or "" if isinstance(x, dict) else str(x)
        if code:
            out.add(code.upper()[:2])
    return sorted(out)


def parse(rows, today=None):
    """Awin's promotions -> {advertiser id: [{"text", "code", "end", "regions"}]}: joined shops, running today."""
    today = today or datetime.date.today().isoformat()
    out = {}
    for o in rows:
        adv = o.get("advertiser") or {}
        if not adv.get("id") or adv.get("joined") is False:
            continue
        start, end = (o.get("startDate") or "")[:10], (o.get("endDate") or "")[:10]
        if (start and start > today) or (end and end < today):
            continue
        code = ((o.get("voucher") or {}).get("code") or "").strip()
        title = " ".join((o.get("title") or "").split())
        if not code or not AMOUNT.search(title):
            continue                                   # a sale without a code, "free delivery", a new collection: nothing the visitor can redeem
        text = title + " " + (o.get("description") or "")
        rank = (not WIDE.search(text), bool(MINIMUM.search(text)))     # for the whole shop first, then without a minimum spend
        out.setdefault(str(adv["id"]), []).append((rank, {"text": title[:160], "code": code[:40], "end": end, "regions": _regions(o)}))
    return {adv: [o for _, o in sorted(rows, key=lambda r: r[0])][:5] for adv, rows in out.items()}


def refresh(path=OFFERS, post=None):
    """Fetch the active offers of joined programmes and store them. Returns how many shops have one;
    without a token, or when Awin does not answer, the stored file stays as it is and 0 is returned."""
    token = os.environ.get("AWIN_API_TOKEN", "").strip()
    pid = (os.environ.get("AWIN_PUBLISHER_ID") or os.environ.get("AWIN_AFFILIATE_ID") or "").strip()
    if not token or not pid:
        return 0
    if post is None:
        import requests
        post = lambda body: requests.post(API.format(pid=pid), json=body, timeout=60,
                                          headers={"Authorization": f"Bearer {token}"}).json()
    rows, page = [], 1
    try:
        while page <= 50:
            d = post({"filters": {"membership": "joined", "status": "active", "type": "all"}, "pagination": {"page": page, "pageSize": 200}})
            batch = d.get("data") or []
            rows += batch
            if len(batch) < 200:
                break
            page += 1
            time.sleep(PAUSE)                          # Awin allows 20 calls a minute
    except Exception as e:                             # the build goes on with the reductions the feeds state
        print(f"deals: Awin offers not fetched ({type(e).__name__})")
        return 0
    offers = parse(rows)
    with open(path, "w", encoding="utf-8") as f:
        json.dump({"fetched": datetime.date.today().isoformat(), "offers": offers}, f, ensure_ascii=False, indent=1)
    return len(offers)


def offers(path=OFFERS, today=None):
    """{merchant id: [offer]} from the stored file, without the ones that have ended."""
    if not os.path.exists(path):
        return {}
    from .config import MERCHANT_BY_ID
    today = today or datetime.date.today().isoformat()
    try:
        stored = json.load(open(path, encoding="utf-8")).get("offers", {})
    except ValueError:
        return {}
    out = {}
    for adv, rows in stored.items():
        live = [o for o in rows if not o.get("end") or o["end"] >= today]
        if live:
            out[f"awin_{adv}"] = live
            for mid, m in MERCHANT_BY_ID.items():
                if m.get("network") == "awin" and str(m.get("mid")) == adv:
                    out[mid] = live
    return out


def of(p, shop_offers=None):
    """The deal of a product: {"off": percent or 0, "text": voucher or offer text, "code"} or None."""
    off = percent_off(p)
    text, code = voucher_text((p.get("details") or {}).get("promotion")), ""
    if not text and not GIFT_CARD.search(p.get("title") or ""):      # shops do not take a voucher code for a gift card
        for o in (shop_offers or {}).get(p.get("merchant_id"), []):
            if o.get("regions") is None or p.get("country") in o["regions"]:
                text, code = o["text"], o.get("code", "")
                break
    if not off and not text:
        return None
    return {"off": off, "text": text, "code": code}
