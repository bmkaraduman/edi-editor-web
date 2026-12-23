"""The catalogue pictures of the blank products (content/partners/studio.json): each product's drawing
with a sample design in its print area, as content/partners/studio/img/<code>.jpg (640x640).

    python scripts/studio_images.py          # needs Google Chrome and macOS' sips

Run it again after a drawing ("art") or a print area changed; the pictures are committed."""
import json
import os
import subprocess
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "..", "content", "partners", "studio.json")
OUT = os.path.join(HERE, "..", "content", "partners", "studio", "img")
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
HEART = "M0 30c-26-24-46-36-46-58a23 23 0 0 1 46-10 23 23 0 0 1 46 10c0 22-20 34-46 58z"


def sample(area):
    x, y, w, h = area
    cx, s = x + w / 2, min(w, h) / 200
    return (f'<defs><linearGradient id="pz" x1="0" x2="1"><stop offset="0" stop-color="#f58529"/><stop offset=".55" stop-color="#dd2a7b"/><stop offset="1" stop-color="#8134af"/></linearGradient></defs>'
            f'<g transform="translate({cx} {y + h * .42}) scale({s})"><path d="{HEART}" fill="url(#pz)"/></g>'
            f'<text x="{cx}" y="{y + h * .78}" text-anchor="middle" font-family="Outfit,Manrope,Arial,sans-serif" font-weight="800" font-size="{26 * s + 8:.0f}" fill="#2a2540">Mia &amp; Ben</text>')


def main():
    os.makedirs(OUT, exist_ok=True)
    for prod in json.load(open(SRC, encoding="utf-8"))["products"]:
        base = prod["base"]
        svg = base["art"].replace("{color}", base["colors"][0]["hex"]).replace("</svg>", sample(base["area"]) + "</svg>").replace('width="900" height="900"', 'width="640" height="640"')
        with tempfile.TemporaryDirectory() as tmp:
            page, png = os.path.join(tmp, "p.html"), os.path.join(tmp, "p.png")
            open(page, "w", encoding="utf-8").write(f'<!doctype html><meta charset="utf-8"><style>html,body{{margin:0;overflow:hidden}}svg{{display:block}}</style>{svg}')
            subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--force-device-scale-factor=1", "--window-size=640,640", f"--screenshot={png}", "file://" + page],
                           check=True, capture_output=True, timeout=120)
            subprocess.run(["sips", "-s", "format", "jpeg", "-s", "formatOptions", "88", png, "--out", os.path.join(OUT, prod["code"] + ".jpg")], check=True, capture_output=True)
        print("wrote", prod["code"] + ".jpg")


if __name__ == "__main__":
    main()
