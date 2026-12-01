"""Give a blog article a freely licensed picture from Wikimedia Commons:

    python3 scripts/blog_image.py <article id> <https://commons.wikimedia.org/wiki/File:...>

Reads the file's license and author from the Commons API, refuses anything that is not public
domain, CC0, CC BY or CC BY-SA, saves a 1200 px JPEG to content/blog/img/<id>.jpg and records
author, license and source page in content/blog/img/credits.json (the page shows the credit).
"""
import html
import json
import os
import re
import subprocess
import sys
import urllib.parse

import requests

IMG = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "content", "blog", "img")
API = "https://commons.wikimedia.org/w/api.php"
FREE = re.compile(r"^(public domain|pd\b|cc0|cc[ -]by(-sa)?[ -]\d)", re.I)
AGENT = {"User-Agent": "giftdetect-blog/1.0 (static site build; python-requests)"}


def main(article, page):
    m = re.search(r"/wiki/(File:[^?#]+)", page)
    if not m:
        sys.exit("not a Commons file page (https://commons.wikimedia.org/wiki/File:...)")
    title = urllib.parse.unquote(m.group(1)).replace("_", " ")
    if not re.search(r"\.(jpe?g|png)$", title, re.I):
        sys.exit("only .jpg and .png files")
    r = requests.get(API, headers=AGENT, timeout=30, params={
        "action": "query", "format": "json", "titles": title, "prop": "imageinfo",
        "iiprop": "url|extmetadata|size", "iiurlwidth": 1200})
    pages = r.json().get("query", {}).get("pages", {})
    info = next(iter(pages.values()), {}).get("imageinfo")
    if not info:
        sys.exit(f"no such file on Commons: {title}")
    info = info[0]
    meta = {k: re.sub(r"<[^>]+>", "", html.unescape(str(v.get("value", "")))).strip() for k, v in info.get("extmetadata", {}).items()}
    lic = meta.get("LicenseShortName", "")
    if not FREE.match(lic):
        sys.exit(f"license {lic!r} is not public domain, CC0, CC BY or CC BY-SA: not used")
    credit = " ".join(meta.get("Artist", "").split())[:120] or "Wikimedia Commons"
    os.makedirs(IMG, exist_ok=True)
    dest = os.path.join(IMG, f"{article}.jpg")
    data = requests.get(info.get("thumburl") or info["url"], headers=AGENT, timeout=60).content
    if title.lower().endswith(".png"):
        tmp = dest[:-4] + ".png"
        open(tmp, "wb").write(data)
        subprocess.run(["sips", "-s", "format", "jpeg", tmp, "--out", dest], check=True, capture_output=True)
        os.remove(tmp)
    else:
        open(dest, "wb").write(data)
    path = os.path.join(IMG, "credits.json")
    credits = json.load(open(path, encoding="utf-8")) if os.path.exists(path) else {}
    credits[article] = {"credit": credit, "license": lic, "source": "https://commons.wikimedia.org/wiki/" + urllib.parse.quote(title.replace(" ", "_")),
                        "width": info.get("thumbwidth") or info.get("width"), "height": info.get("thumbheight") or info.get("height")}
    json.dump(dict(sorted(credits.items())), open(path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"{article}: {os.path.getsize(dest) // 1024} KB, {lic}, {credit}")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    main(sys.argv[1], sys.argv[2])
