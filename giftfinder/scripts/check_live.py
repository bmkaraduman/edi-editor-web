"""After a deploy: does the live site serve its stylesheet and script as what they are?

    python scripts/check_live.py [https://giftdetect.com]

Reads the home page, takes the /assets/app.<tag>.css and .js it links and fetches them the way a
visitor does (same address, no cache buster). Exits 1 when one is missing or comes back as anything
but CSS / JavaScript: Cloudflare answers unknown paths with index.html, and a cache that kept such an
answer under an asset's name leaves the whole site unstyled.
"""
import re, subprocess, sys

def get(url):
    """Content type and body, through curl (this Python has no root certificates)."""
    out = subprocess.run(["curl", "-s", "--max-time", "30", "-w", "\n%{content_type}", url], capture_output=True, check=True).stdout
    body, _, ctype = out.rpartition(b"\n")
    return ctype.decode(), body

def main(base="https://giftdetect.com"):
    base = base.rstrip("/")
    _, html = get(base + "/")
    bad = []
    for ext, want in (("css", "text/css"), ("js", "javascript")):
        m = re.search(rb'/assets/app\.[0-9a-f]+\.' + ext.encode(), html)
        if not m:
            bad.append(f"home page links no app.<tag>.{ext}")
            continue
        path = m.group().decode()
        ctype, body = get(base + path)
        if want not in ctype or body.lstrip()[:15].lower().startswith(b"<!doctype"):
            bad.append(f"{path} is served as {ctype or 'nothing'}")
        else:
            print(f"ok {path} ({ctype}, {len(body)} bytes)")
    for line in bad:
        print("BROKEN:", line)
    if bad:
        print("The site is unstyled for visitors. Raise ASSET_REV in scripts/export_static.py, export and deploy again.")
    return 1 if bad else 0

if __name__ == "__main__":
    sys.exit(main(*sys.argv[1:2]))
