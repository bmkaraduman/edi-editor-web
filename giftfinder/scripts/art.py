"""Our own cover drawings for blog articles and home page banners: small inline SVG scenes.

    art.svg(article_id, motif=None) -> '<svg ...>' (viewBox 320 x 180, crops to any box)

An article without a photo gets a drawing: a soft backdrop in the article's own colour and
one motif (a gift, a tree, a cake, a constellation for a star sign ...). `MOTIF` maps the
article ids to motifs; a new article names one in its `art` front matter, otherwise it gets
the gift box. Everything is drawn here, so there is no licence to track.
"""
import random

B, V, A, M, W, D = "#e8336d", "#6d4df2", "#ffb020", "#15b981", "#ffffff", "#2a1b2e"


def _flower(cx, cy, colour, r=7):
    petals = "".join(f'<circle cx="{cx + dx}" cy="{cy + dy}" r="{r}" fill="{colour}"/>'
                     for dx, dy in ((0, -r), (r, -2), (r - 2, r - 1), (-r + 2, r - 1), (-r, -2)))
    return petals + f'<circle cx="{cx}" cy="{cy}" r="{r - 2}" fill="#ffd166"/>'


def _gift(box=B, lid="#ff5c8d", ribbon=A):
    return (f'<rect x="18" y="52" width="84" height="58" rx="8" fill="{box}"/><rect x="12" y="38" width="96" height="22" rx="7" fill="{lid}"/>'
            f'<rect x="52" y="38" width="16" height="72" fill="{ribbon}"/>'
            f'<path d="M60 38c-10-22-34-20-30-4 2 8 18 8 30 4zM60 38c10-22 34-20 30-4-2 8-18 8-30 4z" fill="{ribbon}"/><circle cx="60" cy="37" r="6" fill="#ffd98a"/>')


_HEART = "M60 104C20 76 8 54 14 36c6-18 32-20 46 0 14-20 40-18 46 0 6 18-6 40-46 68z"
# every motif is drawn in a 120 x 120 box
MOTIFS = {
    "gift": _gift(),
    "gift-violet": _gift(V, "#8f76ff", A),
    "gift-mint": _gift(M, "#3ddc9e", B),
    "tree": (f'<rect x="54" y="92" width="12" height="18" rx="2" fill="#8a5a3c"/><path d="M60 8l26 34H70l22 28H74l24 26H22l24-26H28l22-28H34z" fill="{M}"/>'
             f'<circle cx="50" cy="48" r="4" fill="{A}"/><circle cx="68" cy="62" r="4" fill="{B}"/><circle cx="46" cy="78" r="4" fill="{V}"/>'
             f'<circle cx="76" cy="86" r="4" fill="{A}"/><circle cx="60" cy="74" r="3.5" fill="{W}"/>'
             f'<path d="M60 0l3 7 8 1-6 5 2 8-7-4-7 4 2-8-6-5 8-1z" fill="{A}"/>'
             f'<rect x="10" y="96" width="20" height="14" rx="3" fill="{B}"/><rect x="18" y="96" width="4" height="14" fill="{A}"/>'
             f'<rect x="92" y="98" width="18" height="12" rx="3" fill="{V}"/><rect x="99" y="98" width="4" height="12" fill="{W}"/>'),
    "heart": (f'<path d="{_HEART}" fill="{B}"/><path d="M30 34c6-8 16-8 20-2" stroke="#fff" stroke-width="5" stroke-linecap="round" fill="none" opacity=".6"/>'
              f'<path transform="translate(92 2) scale(.24)" d="{_HEART}" fill="#ff8fb1"/><path transform="translate(-8 72) scale(.2)" d="{_HEART}" fill="{V}"/>'),
    "cake": (f'<ellipse cx="60" cy="106" rx="50" ry="7" fill="{W}"/><rect x="20" y="66" width="80" height="38" rx="8" fill="#ffd9a0"/>'
             f'<path d="M20 74c0-10 8-12 14-12h52c8 0 14 4 14 12v6c-6 8-12 8-16 0-4 8-12 8-16 0-4 8-12 8-16 0-4 8-12 8-16 0-4 8-10 6-16 0z" fill="{B}"/>'
             f'<rect x="36" y="40" width="48" height="26" rx="7" fill="#ffe9c4"/><rect x="36" y="40" width="48" height="11" rx="5" fill="{V}"/>'
             f'<rect x="45" y="22" width="5" height="18" rx="2" fill="{A}"/><rect x="57.5" y="22" width="5" height="18" rx="2" fill="{M}"/><rect x="70" y="22" width="5" height="18" rx="2" fill="{B}"/>'
             f'<ellipse cx="47.5" cy="16" rx="3" ry="5" fill="{A}"/><ellipse cx="60" cy="16" rx="3" ry="5" fill="{A}"/><ellipse cx="72.5" cy="16" rx="3" ry="5" fill="{A}"/>'),
    "teddy": (f'<circle cx="36" cy="28" r="12" fill="#c58a5a"/><circle cx="84" cy="28" r="12" fill="#c58a5a"/><ellipse cx="60" cy="92" rx="26" ry="22" fill="#c58a5a"/>'
              f'<circle cx="60" cy="48" r="28" fill="#d49a6a"/><ellipse cx="60" cy="57" rx="12" ry="9" fill="#f3d2b3"/><ellipse cx="60" cy="96" rx="13" ry="12" fill="#f3d2b3"/>'
              f'<circle cx="50" cy="44" r="3" fill="{D}"/><circle cx="70" cy="44" r="3" fill="{D}"/><circle cx="60" cy="53" r="3.2" fill="{D}"/>'
              f'<path d="M60 74l-14-7v14zM60 74l14-7v14z" fill="{B}"/><circle cx="60" cy="74" r="4" fill="#ff8fb1"/>'),
    "house": (f'<rect x="80" y="20" width="11" height="24" fill="#c2255c"/><rect x="22" y="54" width="76" height="54" rx="4" fill="{W}"/><path d="M8 58L60 14l52 44z" fill="{B}"/>'
              f'<rect x="51" y="74" width="18" height="34" rx="3" fill="{V}"/><circle cx="65" cy="92" r="2" fill="{A}"/>'
              f'<rect x="29" y="66" width="16" height="16" rx="2" fill="#ffd98a"/><rect x="75" y="66" width="16" height="16" rx="2" fill="#ffd98a"/>'
              f'<path transform="translate(51 30) scale(.15)" d="{_HEART}" fill="{W}"/>'),
    "cap": (f'<path d="M30 60v22c0 11 60 11 60 0V60L60 74z" fill="#54407a"/><path d="M60 26L6 50l54 24 54-24z" fill="#3b2a55"/>'
            f'<path d="M104 52v24" stroke="{A}" stroke-width="3"/><circle cx="104" cy="80" r="5" fill="{A}"/>'
            f'<rect x="24" y="94" width="72" height="14" rx="7" fill="{W}"/><rect x="56" y="92" width="8" height="18" rx="2" fill="{B}"/>'),
    "cup": (f'<ellipse cx="58" cy="104" rx="46" ry="8" fill="{W}"/><path d="M88 60h8c12 0 12 24 0 24h-10" fill="none" stroke="{B}" stroke-width="7"/>'
            f'<path d="M24 52h64v22c0 20-14 30-32 30S24 94 24 74z" fill="{B}"/><ellipse cx="56" cy="52" rx="32" ry="7" fill="#6b3f2a"/>'
            f'<path d="M42 38c-6-8 6-12 0-20M58 38c-6-8 6-12 0-20M74 38c-6-8 6-12 0-20" stroke="#fff" stroke-width="4" fill="none" stroke-linecap="round" opacity=".9"/>'),
    "plane": (f'<path d="M6 100c20 8 30-10 46-8" stroke="{V}" stroke-width="3" stroke-dasharray="2 7" stroke-linecap="round" fill="none"/>'
              f'<path d="M8 56l104-42-30 92-22-36z" fill="{W}"/><path d="M60 70l52-56-52 40z" fill="#e3dcff"/><path d="M60 70l2 28 14-18z" fill="#c9bfff"/>'),
    "plant": (f'<path d="M60 72C58 42 40 28 24 30c0 22 14 38 36 42z" fill="{M}"/><path d="M60 72c2-36 22-48 38-44 0 24-16 40-38 44z" fill="#0f9e6e"/>'
              f'<path d="M60 72C50 44 60 20 60 8c13 16 10 46 0 64z" fill="#3ddc9e"/><path d="M34 80h52l-6 30H40z" fill="#e07b4c"/><rect x="30" y="70" width="60" height="13" rx="4" fill="#f09162"/>'),
    "paw": (f'<ellipse cx="60" cy="80" rx="27" ry="23" fill="{V}"/><circle cx="28" cy="50" r="11" fill="{V}"/><circle cx="48" cy="32" r="11" fill="{V}"/>'
            f'<circle cx="72" cy="32" r="11" fill="{V}"/><circle cx="92" cy="50" r="11" fill="{V}"/><path transform="translate(50 70) scale(.18)" d="{_HEART}" fill="#ff8fb1"/>'),
    "gamepad": (f'<path d="M22 40h76c14 0 20 12 22 30 2 20-6 30-16 26-8-3-12-14-20-14H36c-8 0-12 11-20 14C6 100-2 90 0 70c2-18 8-30 22-30z" fill="{V}"/>'
                f'<rect x="26" y="57" width="24" height="8" rx="2" fill="{W}"/><rect x="34" y="49" width="8" height="24" rx="2" fill="{W}"/>'
                f'<circle cx="86" cy="52" r="5" fill="{A}"/><circle cx="98" cy="62" r="5" fill="{B}"/><circle cx="74" cy="62" r="5" fill="{M}"/><circle cx="86" cy="72" r="5" fill="{W}"/>'),
    "books": (f'<rect x="18" y="84" width="84" height="22" rx="4" fill="{B}"/><rect x="24" y="90" width="60" height="4" rx="2" fill="#fff" opacity=".7"/>'
              f'<rect x="26" y="60" width="78" height="22" rx="4" fill="{V}"/><rect x="34" y="66" width="52" height="4" rx="2" fill="#fff" opacity=".7"/>'
              f'<rect x="12" y="36" width="82" height="22" rx="4" fill="{M}"/><rect x="20" y="42" width="54" height="4" rx="2" fill="#fff" opacity=".7"/>'
              f'<path d="M78 36v-22h12v22l-6-5z" fill="{A}"/>'),
    "flowers": (f'<path d="M60 108L40 48M60 108V36M60 108l22-58" stroke="#0f9e6e" stroke-width="4" stroke-linecap="round"/>'
                + _flower(38, 42, B) + _flower(60, 26, V) + _flower(84, 44, "#ff8fb1")
                + '<path d="M38 72l22 40 22-40z" fill="#fff" opacity=".92"/><path d="M48 88h24l-4 8H52z" fill="' + A + '"/>'),
    "rings": (f'<circle cx="44" cy="70" r="28" fill="none" stroke="{A}" stroke-width="9"/><circle cx="78" cy="70" r="28" fill="none" stroke="#ffd98a" stroke-width="9"/>'
              f'<path d="M34 34l10-12 10 12-10 12z" fill="{W}"/><path d="M34 34h20" stroke="#cfe9ff" stroke-width="2"/>'),
    "globe": (f'<circle cx="58" cy="62" r="46" fill="#7fd3ff"/><path d="M32 40c10-10 24-6 22 6-2 10-14 6-16 16-6 2-12-12-6-22zM68 58c12-4 22 4 18 14-4 8-12 14-18 6-4-6-6-16 0-20zM40 84c8-4 16 2 12 10-4 6-12 4-12-10z" fill="{M}"/>'
              f'<ellipse cx="58" cy="62" rx="46" ry="16" fill="none" stroke="#fff" stroke-width="2" opacity=".6"/>'
              f'<path d="M88 12c-8 0-14 6-14 13 0 10 14 24 14 24s14-14 14-24c0-7-6-13-14-13z" fill="{B}"/><circle cx="88" cy="25" r="5" fill="#fff"/>'),
    "piggy": (f'<rect x="36" y="88" width="11" height="18" rx="4" fill="#ff7fa6"/><rect x="70" y="88" width="11" height="18" rx="4" fill="#ff7fa6"/>'
              f'<ellipse cx="58" cy="68" rx="42" ry="30" fill="#ff9fbd"/><path d="M72 42l10-14 6 18z" fill="#ff7fa6"/><ellipse cx="97" cy="68" rx="10" ry="12" fill="#ff7fa6"/>'
              f'<circle cx="95" cy="65" r="2" fill="{D}"/><circle cx="100" cy="65" r="2" fill="{D}"/><circle cx="80" cy="58" r="3" fill="{D}"/>'
              f'<rect x="44" y="42" width="24" height="5" rx="2.5" fill="{D}"/><circle cx="56" cy="22" r="13" fill="{A}"/><circle cx="56" cy="22" r="8" fill="#ffd98a"/>'
              f'<path d="M16 62c-8-2-10 8-4 8" stroke="#ff7fa6" stroke-width="4" fill="none" stroke-linecap="round"/>'),
    "lantern": (f'<path d="M60 0v14M60 102v10" stroke="{A}" stroke-width="3"/><rect x="46" y="12" width="28" height="9" rx="3" fill="#c2255c"/><ellipse cx="60" cy="58" rx="36" ry="40" fill="{B}"/>'
                f'<ellipse cx="60" cy="58" rx="20" ry="40" fill="none" stroke="#ff8fb1" stroke-width="2.5"/><path d="M60 18v80" stroke="#ff8fb1" stroke-width="2.5"/>'
                f'<rect x="46" y="95" width="28" height="9" rx="3" fill="#c2255c"/><rect x="56" y="108" width="8" height="10" rx="2" fill="{A}"/>'),
    "sun": (f'<circle cx="86" cy="32" r="18" fill="{A}"/><path d="M86 4v8M86 52v8M58 32h8M106 32h8M66 12l6 6M100 46l6 6M106 12l-6 6M72 46l-6 6" stroke="{A}" stroke-width="4" stroke-linecap="round"/>'
            f'<path d="M44 48v60" stroke="#8a5a3c" stroke-width="4"/><path d="M8 72c4-34 68-34 72 0z" fill="{B}"/><path d="M32 72c2-22 22-22 24 0z" fill="#ff8fb1"/>'
            f'<path d="M0 100c15-8 25 8 40 0s25 8 40 0 25 8 40 0v20H0z" fill="#7fd3ff"/>'),
    "envelope": (f'<rect x="26" y="16" width="68" height="94" rx="8" fill="#e23b3b"/><path d="M26 24a8 8 0 018-8h52a8 8 0 018 8v16L60 62 26 40z" fill="#c92a2a"/>'
                 f'<circle cx="60" cy="60" r="14" fill="{A}"/><circle cx="60" cy="60" r="8" fill="#ffd98a"/><path d="M40 92h40M46 100h28" stroke="{A}" stroke-width="3" stroke-linecap="round"/>'),
    "headphones": (f'<path d="M22 78V62a38 38 0 0176 0v16" fill="none" stroke="{V}" stroke-width="9" stroke-linecap="round"/>'
                   f'<rect x="10" y="68" width="22" height="38" rx="10" fill="{B}"/><rect x="88" y="68" width="22" height="38" rx="10" fill="{B}"/>'
                   f'<path d="M54 66v22a6 6 0 11-4-5.600V70l18-4v18a6 6 0 11-4-5.600V62z" fill="{A}"/>'),
    "dice": (f'<rect x="10" y="46" width="52" height="52" rx="11" fill="{W}"/><circle cx="24" cy="60" r="4.500" fill="{D}"/><circle cx="48" cy="60" r="4.500" fill="{D}"/>'
             f'<circle cx="36" cy="72" r="4.500" fill="{D}"/><circle cx="24" cy="84" r="4.500" fill="{D}"/><circle cx="48" cy="84" r="4.500" fill="{D}"/>'
             f'<g transform="rotate(14 84 44)"><rect x="60" y="20" width="48" height="48" rx="10" fill="#ffe3ec"/><circle cx="73" cy="33" r="4.500" fill="{B}"/>'
             f'<circle cx="95" cy="55" r="4.500" fill="{B}"/><circle cx="84" cy="44" r="4.500" fill="{B}"/></g>'),
    "news": (f'<rect x="14" y="20" width="92" height="88" rx="9" fill="{W}"/><rect x="24" y="30" width="54" height="11" rx="3" fill="{D}"/>'
             f'<rect x="24" y="50" width="34" height="28" rx="5" fill="{V}"/><path d="M28 74l10-12 8 8 6-5 6 9z" fill="#c9bfff"/><circle cx="34" cy="58" r="3" fill="{A}"/>'
             f'<path d="M66 53h30M66 62h30M66 71h22M24 88h72M24 97h54" stroke="#d9cfe0" stroke-width="5" stroke-linecap="round"/>'
             f'<circle cx="100" cy="22" r="14" fill="{B}"/><path d="M100 14v10" stroke="#fff" stroke-width="4" stroke-linecap="round"/><circle cx="100" cy="30" r="2.500" fill="#fff"/>'),
    "food": (f'<circle cx="38" cy="52" r="17" fill="{A}"/><circle cx="64" cy="46" r="18" fill="#e23b3b"/><circle cx="88" cy="56" r="14" fill="{M}"/>'
             f'<path d="M64 30c0-8 6-12 12-12-2 8-6 12-12 12z" fill="#0f9e6e"/><path d="M14 66h92c0 26-20 42-46 42S14 92 14 66z" fill="#e07b4c"/>'
             f'<path d="M24 80h72" stroke="#f09162" stroke-width="4" stroke-linecap="round"/>'),
    "briefcase": (f'<path d="M44 44V32a8 8 0 018-8h16a8 8 0 018 8v12" fill="none" stroke="#5d3d22" stroke-width="7"/><rect x="14" y="42" width="92" height="62" rx="10" fill="#8a5a3c"/>'
                  f'<rect x="14" y="64" width="92" height="9" fill="#5d3d22"/><rect x="53" y="59" width="14" height="19" rx="3" fill="{A}"/>'),
    "question": (_gift(V, "#8f76ff", A) + f'<circle cx="98" cy="20" r="18" fill="{W}"/>'
                 f'<path d="M92 15c0-9 14-9 14-1 0 6-8 6-8 12" fill="none" stroke="{B}" stroke-width="4.500" stroke-linecap="round"/><circle cx="98" cy="32" r="2.800" fill="{B}"/>'),
    "santa": (f'<path d="M18 88c6-46 38-72 74-56-18 6-24 30-20 56z" fill="#e23b3b"/><rect x="8" y="82" width="76" height="20" rx="10" fill="{W}"/><circle cx="94" cy="32" r="12" fill="{W}"/>'
              f'<path d="M96 70l3 7 8 1-6 5 2 8-7-4-7 4 2-8-6-5 8-1z" fill="{A}"/>'),
    "doll": (f'<path d="M60 8c-18 0-26 14-26 28 0 9-9 15-9 36 0 23 15 38 35 38s35-15 35-38c0-21-9-27-9-36 0-14-8-28-26-28z" fill="{B}"/>'
             f'<circle cx="60" cy="36" r="16" fill="#ffe1c9"/><path d="M44 34c2-12 30-12 32 0-8-6-24-6-32 0z" fill="#6b3f2a"/><circle cx="54" cy="38" r="2" fill="{D}"/><circle cx="66" cy="38" r="2" fill="{D}"/>'
             f'<circle cx="50" cy="43" r="3" fill="#ff8fb1" opacity=".7"/><circle cx="70" cy="43" r="3" fill="#ff8fb1" opacity=".7"/><ellipse cx="60" cy="82" rx="19" ry="22" fill="{W}"/>'
             + _flower(60, 82, V, 6)),
}
# the stars of a sign as points in a 100 x 100 box, joined in order ("|" starts a new line)
STARS = {
    "aries": "18,62 44,46 66,40 80,48",
    "taurus": "14,22 40,50 56,58 72,48 88,22 | 56,58 50,82",
    "gemini": "30,18 30,50 24,82 | 62,18 64,50 70,82 | 30,18 62,18 | 30,50 64,50",
    "cancer": "50,16 50,50 28,82 | 50,50 74,78",
    "leo": "26,36 32,22 46,18 52,32 42,46 70,50 88,62 68,70 42,46",
    "virgo": "18,30 40,40 56,28 | 40,40 50,60 72,66 88,54 | 50,60 40,84",
    "libra": "50,18 24,50 34,82 | 50,18 76,50 66,82 | 24,50 76,50",
    "scorpio": "14,22 24,34 34,46 44,58 54,70 68,78 80,72 86,60 78,50",
    "sagittarius": "30,56 46,40 66,42 76,58 60,72 40,72 30,56 | 46,40 56,22 | 66,42 82,30",
    "capricorn": "14,34 50,44 86,28 72,70 44,82 14,34",
    "aquarius": "10,38 26,28 42,40 58,28 74,40 90,30 | 10,66 26,56 42,68 58,56 74,68 90,58",
    "pisces": "20,24 36,46 50,78 66,50 82,36 90,22 76,18 82,36",
}
MOTIF = {
    "christmas-gift-ideas": "tree", "secret-santa-gifts": "santa", "gifts-for-dad": "briefcase", "gifts-for-mom": "flowers",
    "valentines-day-gifts": "heart", "birthday-gifts-for-her": "cake", "birthday-gifts-for-him": "gift-violet", "gifts-for-teenagers": "headphones",
    "gifts-for-grandparents": "cup", "new-baby-gifts": "teddy", "housewarming-gifts": "house", "anniversary-gifts": "rings",
    "graduation-gifts": "cap", "retirement-gifts": "sun", "gifts-for-gamers": "gamepad", "coffee-and-tea-gifts": "cup",
    "gifts-for-travelers": "plane", "gifts-for-gardeners": "plant", "gifts-for-pet-lovers": "paw", "how-to-choose-a-gift": "question",
    "gift-giving-in-japan": "lantern", "gift-giving-in-china": "envelope", "gift-giving-in-korea": "gift-mint", "gift-giving-in-india": "lantern",
    "german-gift-traditions": "gift", "dutch-gift-traditions": "gift-violet", "nordic-gift-traditions": "books",
    "italian-and-spanish-gift-traditions": "santa", "gift-giving-in-turkey-and-the-middle-east": "globe", "latin-american-gift-traditions": "cake",
    "gift-taboos-around-the-world": "question", "lucky-gifts-around-the-world": "plant", "wedding-gift-traditions-around-the-world": "rings",
    "new-baby-traditions-around-the-world": "teddy", "housewarming-traditions-around-the-world": "house", "new-year-gifts-around-the-world": "envelope",
    "gift-wrapping-traditions": "gift-mint", "why-we-give-gifts": "heart", "strangest-gifts-in-history": "question", "gift-exchange-games": "dice",
    "handmade-gifts-from-around-the-world": "doll", "food-gifts-around-the-world": "food", "tea-and-coffee-gift-traditions": "cup",
    "valentines-day-around-the-world": "heart", "mothers-day-around-the-world": "flowers", "christmas-gift-bringers-around-the-world": "santa",
    "birthday-traditions-around-the-world": "cake", "coming-of-age-gifts-around-the-world": "cap", "flowers-as-gifts-around-the-world": "flowers",
    "business-gift-etiquette-around-the-world": "briefcase",
}


def hue(key):
    return sum(ord(c) * (k + 1) for k, c in enumerate(key)) % 360


def _sky(key, sign):
    """A night sky with the sign's constellation."""
    h, rnd = 205 + hue(key) % 95, random.Random(key)          # blue to violet
    dust = "".join(f'<circle cx="{rnd.randint(4, 316)}" cy="{rnd.randint(4, 176)}" r="{rnd.choice((0.800, 1.100, 1.600))}" fill="#fff" opacity="{rnd.choice((0.350, 0.550, 0.800))}"/>'
                   for _ in range(46))
    lines, dots = "", ""
    for seg in STARS[sign].split("|"):
        pts = [tuple(float(v) for v in p.split(",")) for p in seg.split()]
        xy = [(92 + x * 1.360, 22 + y * 1.360) for x, y in pts]
        lines += '<polyline points="' + " ".join(f"{x:.0f},{y:.0f}" for x, y in xy) + '" fill="none" stroke="#fff" stroke-width="1.600" opacity=".55" stroke-linejoin="round"/>'
        dots += "".join(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="7" fill="#ffd98a" opacity=".22"/><circle cx="{x:.0f}" cy="{y:.0f}" r="3.200" fill="#fff6d6"/>' for x, y in xy)
    return (f'<defs><linearGradient id="s{h}" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="hsl({h} 55% 26%)"/><stop offset="1" stop-color="hsl({(h + 50) % 360} 60% 13%)"/></linearGradient></defs>'
            f'<rect width="320" height="180" fill="url(#s{h})"/><circle cx="262" cy="34" r="60" fill="#fff" opacity=".05"/>{dust}{lines}{dots}')


def svg(key, motif=None, cls=""):
    """The cover drawing of an article (or of anything else with a stable key)."""
    sign = key[len("gifts-for-"):] if key.startswith("gifts-for-") else ""
    if sign in STARS and not motif:
        inner = _sky(key, sign)
    else:
        name = motif if motif in MOTIFS else MOTIF.get(key) or ("news" if key.startswith("news-") else "gift")
        h, rnd = hue(key), random.Random(key)
        sparks = "".join(f'<path transform="translate({x} {y}) scale({s})" d="M0-8l2 6 6 2-6 2-2 6-2-6-6-2 6-2z" fill="#fff" opacity=".85"/>'
                         for x, y, s in ((rnd.randint(22, 70), rnd.randint(22, 70), 1.300), (rnd.randint(250, 300), rnd.randint(96, 150), 1), (rnd.randint(228, 290), rnd.randint(18, 46), 0.700)))
        inner = (f'<defs><linearGradient id="b{h}" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="hsl({h} 90% 90%)"/><stop offset="1" stop-color="hsl({(h + 50) % 360} 88% 79%)"/></linearGradient></defs>'
                 f'<rect width="320" height="180" fill="url(#b{h})"/><circle cx="{rnd.randint(40, 90)}" cy="{rnd.randint(120, 170)}" r="62" fill="#fff" opacity=".28"/>'
                 f'<circle cx="{rnd.randint(230, 290)}" cy="{rnd.randint(10, 60)}" r="48" fill="#fff" opacity=".22"/>{sparks}'
                 f'<ellipse cx="160" cy="154" rx="58" ry="8" fill="{D}" opacity=".12"/><g transform="translate(88 16) scale(1.2)">{MOTIFS[name]}</g>')
    return f'<svg{f" class=\"{cls}\"" if cls else ""} viewBox="0 0 320 180" preserveAspectRatio="xMidYMid slice" xmlns="http://www.w3.org/2000/svg" aria-hidden="true">{inner}</svg>'


if __name__ == "__main__":                   # a contact sheet of every drawing, to look at: python3 scripts/art.py > /tmp/art.html
    keys = list(MOTIF) + [f"gifts-for-{s}" for s in STARS] + ["news-example", "something-new"]
    print('<body style="display:grid;grid-template-columns:repeat(6,1fr);gap:8px;margin:8px;font:11px sans-serif">'
          + "".join(f'<div><div style="aspect-ratio:16/9;border-radius:10px;overflow:hidden">{svg(k).replace("<svg", "<svg width=100% height=100%")}</div>{k}</div>' for k in keys) + "</body>")
