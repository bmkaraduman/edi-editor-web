"""Our own icons: small flat drawings in the palette of the site, one SVG sprite for every page.

    icons.use("tech")          -> '<svg class="gi" ...><use href="/assets/icons.<tag>.svg#i-tech"/></svg>'
    icons.sprite()             -> the sprite file (export_static writes it to dist/assets/)
    icons.inline("gift")       -> a complete <svg> (favicon, places without the sprite)

Every search option (who, age, occasion, personality, category, budget), the labels of the
search bar and the decorations of the pages have a drawing here, in a 120 x 120 box, flat
fills only (a sprite referenced from another file cannot use gradients reliably). Many reuse
the motifs of the blog covers (art.py). web/ui.js draws the same symbols by id.
"""
import hashlib

import art

B, V, A, M, W, D = art.B, art.V, art.A, art.M, art.W, art.D
PINK, LILAC, SAND, SKIN, BROWN, SKY, LEAF = "#ff8fb1", "#c9bfff", "#ffd98a", "#ffd9b8", "#8a5a3c", "#7fd3ff", "#0f9e6e"
HEART = art._HEART


def _person(top, hair_back="", hair_front="", extra="", skin=SKIN, cheeks=True):
    """A head and shoulders: hair behind the head, the face, hair in front, then anything worn."""
    return (f'{hair_back}<path d="M18 116c0-24 18-36 42-36s42 12 42 36z" fill="{top}"/><rect x="52" y="68" width="16" height="18" rx="6" fill="{skin}"/>'
            f'<circle cx="60" cy="48" r="27" fill="{skin}"/>{hair_front}'
            f'<circle cx="50" cy="50" r="3" fill="{D}"/><circle cx="70" cy="50" r="3" fill="{D}"/>'
            + (f'<circle cx="43" cy="58" r="4" fill="{PINK}" opacity=".7"/><circle cx="77" cy="58" r="4" fill="{PINK}" opacity=".7"/>' if cheeks else "")
            + f'<path d="M52 60c4 5 12 5 16 0" stroke="{D}" stroke-width="3" stroke-linecap="round" fill="none"/>{extra}')


def _spark(x, y, s=1.0, colour=A):
    return f'<path transform="translate({x} {y}) scale({s})" d="M0-12l3 9 9 3-9 3-3 9-3-9-9-3 9-3z" fill="{colour}"/>'


def _coin(cx, cy, r=18):
    return f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{A}"/><circle cx="{cx}" cy="{cy}" r="{r * 0.62:.1f}" fill="{SAND}"/>'


ICONS = {
    # ------------------------------------------------------------ who and age
    "female": _person(B, f'<path d="M28 50c0-24 14-36 32-36s32 12 32 36c0 16 4 26 8 34H20c4-8 8-18 8-34z" fill="#6b3f2a"/>',
                      f'<path d="M33 46c2-18 14-26 27-26s25 8 27 26c-12-2-20-8-25-16-6 8-16 14-29 16z" fill="#6b3f2a"/>'),
    "male": _person(V, "", f'<path d="M32 44c0-20 12-30 28-30s28 10 28 30c-6-8-12-12-20-12-6 6-22 8-36 12z" fill="{D}"/>'),
    "baby": _person(M, "", f'<path d="M56 22c0-8 10-10 10-2 0 5-6 5-6 0" stroke="{BROWN}" stroke-width="4" fill="none" stroke-linecap="round"/>',
                    f'<circle cx="60" cy="63" r="8" fill="{A}"/><circle cx="60" cy="63" r="3.500" fill="{SAND}"/>'),
    "child": _person(A, "", f'<path d="M33 42c2-16 13-24 27-24s25 8 27 24c-10-6-44-6-54 0z" fill="{BROWN}"/>'
                     f'<path d="M31 40c2-18 14-28 29-28s27 10 29 28H74c-2-6-8-10-14-10s-12 4-14 10z" fill="{B}"/><rect x="74" y="36" width="26" height="8" rx="4" fill="#c2255c"/>'),
    "teen": _person(V, "", f'<path d="M32 46c0-20 12-30 28-30s28 10 28 30c-4-10-14-16-28-16s-24 6-28 16z" fill="#54407a"/>',
                    f'<path d="M30 52V44a30 30 0 0160 0v8" fill="none" stroke="{D}" stroke-width="6" stroke-linecap="round"/>'
                    f'<rect x="22" y="44" width="14" height="24" rx="7" fill="{B}"/><rect x="84" y="44" width="14" height="24" rx="7" fill="{B}"/>'),
    "young_adult": _person(M, f'<circle cx="60" cy="14" r="12" fill="{BROWN}"/>',
                           f'<path d="M33 46c0-20 12-28 27-28s27 8 27 28c-6-10-16-14-27-14s-21 4-27 14z" fill="{BROWN}"/>',
                           f'<path d="M50 84v16M70 84v16" stroke="{W}" stroke-width="3.500" stroke-linecap="round"/>'),
    "adult": _person(B, "", f'<path d="M32 44c0-20 12-30 28-30s28 10 28 30c-8-8-48-8-56 0z" fill="#6b3f2a"/>',
                     f'<path d="M34 54c0 16 10 24 26 24s26-8 26-24c-4 8-10 10-14 6-6-6-18-6-24 0-4 4-10 2-14-6z" fill="#6b3f2a"/>'
                     f'<path d="M53 66c4 3 10 3 14 0" stroke="{SKIN}" stroke-width="3" stroke-linecap="round" fill="none"/>', cheeks=False),
    "senior": _person(V, f'<circle cx="60" cy="14" r="11" fill="#d9d2e0"/>',
                      f'<path d="M32 46c0-20 12-30 28-30s28 10 28 30c-8-10-18-14-28-14s-20 4-28 14z" fill="#d9d2e0"/>',
                      f'<circle cx="49" cy="50" r="9" fill="none" stroke="{D}" stroke-width="3"/><circle cx="71" cy="50" r="9" fill="none" stroke="{D}" stroke-width="3"/>'
                      f'<path d="M58 50h4" stroke="{D}" stroke-width="3"/>'),
    # ------------------------------------------------------------ occasions
    "birthday": art.MOTIFS["cake"],
    "anniversary": (f'<path transform="translate(-4 14) scale(.78)" d="{HEART}" fill="{B}"/><path transform="translate(40 4) scale(.66)" d="{HEART}" fill="{V}"/>'
                    f'<path d="M22 46c5-7 13-7 17-2" stroke="#fff" stroke-width="4" stroke-linecap="round" fill="none" opacity=".6"/>' + _spark(100, 96, 0.9)),
    "valentines": art.MOTIFS["heart"],
    "christmas": art.MOTIFS["tree"],
    "mothers_day": art.MOTIFS["flowers"],
    "fathers_day": (f'<path d="M60 22L22 40l12 62h52l12-62z" fill="{W}"/><path d="M60 22L36 34l10 20 14-14 14 14 10-20z" fill="#e6dcf0"/>'
                    f'<path d="M52 40h16l-4 12 8 40-12 14-12-14 8-40z" fill="{V}"/><path d="M52 40h16l-4 12h-8z" fill="#54407a"/>'
                    f'<path d="M54 66l12 6M52 80l16 8" stroke="{LILAC}" stroke-width="3" stroke-linecap="round"/>'),
    "wedding": art.MOTIFS["rings"],
    "graduation": art.MOTIFS["cap"],
    "new_baby": (f'<rect x="44" y="8" width="32" height="14" rx="7" fill="{SAND}"/><rect x="38" y="20" width="44" height="14" rx="5" fill="{V}"/>'
                 f'<rect x="34" y="34" width="52" height="76" rx="16" fill="{W}"/><path d="M34 70h52v24a16 16 0 01-16 16H50a16 16 0 01-16-16z" fill="#ffe3ec"/>'
                 f'<path d="M72 48h14M76 60h10M72 72h14M76 84h10" stroke="{B}" stroke-width="3" stroke-linecap="round"/>'
                 f'<path transform="translate(42 74) scale(.2)" d="{HEART}" fill="{B}"/>'),
    "housewarming": art.MOTIFS["house"],
    "retirement": art.MOTIFS["sun"],
    "get_well": (f'<path d="M60 112V58" stroke="{LEAF}" stroke-width="5" stroke-linecap="round"/><path d="M60 96c-18 0-26-10-28-24 16 0 26 8 28 24z" fill="{M}"/>'
                 f'<path d="M60 86c16 0 24-8 26-20-14 0-24 6-26 20z" fill="{LEAF}"/>'
                 f'<path d="M36 22c8 2 12 8 14 14 4-12 6-22 10-28 4 6 6 16 10 28 2-6 6-12 14-14 2 22-8 40-24 40S34 44 36 22z" fill="{B}"/>'
                 f'<path d="M50 36c2 10 6 18 10 22 4-4 8-12 10-22-4 4-6 8-10 8s-6-4-10-8z" fill="{PINK}"/>'),
    "thank_you": (f'<rect x="12" y="34" width="96" height="66" rx="10" fill="{W}"/><path d="M12 44a10 10 0 0110-10h76a10 10 0 0110 10L60 76z" fill="#ffe3ec"/>'
                  f'<path d="M12 96l34-30M108 96L74 66" stroke="#f0d6e0" stroke-width="3"/><circle cx="60" cy="62" r="19" fill="{B}"/>'
                  f'<path transform="translate(47 50) scale(.215)" d="{HEART}" fill="{W}"/>'),
    # ------------------------------------------------------------ personality
    "tech": (f'<rect x="20" y="24" width="80" height="56" rx="8" fill="{D}"/><rect x="27" y="31" width="66" height="42" rx="3" fill="{SKY}"/>'
             f'<path d="M27 60l18-14 14 10 12-8 22 16v9H27z" fill="{V}" opacity=".55"/><circle cx="78" cy="42" r="5" fill="{A}"/>'
             f'<path d="M8 86h104l-8 12a8 8 0 01-6 3H22a8 8 0 01-6-3z" fill="#54407a"/><rect x="50" y="88" width="20" height="4" rx="2" fill="{LILAC}"/>'),
    "gamer": art.MOTIFS["gamepad"],
    "foodie": (f'<ellipse cx="60" cy="100" rx="52" ry="8" fill="{W}"/><path d="M12 92a48 48 0 0196 0z" fill="{LILAC}"/><path d="M26 92a34 34 0 0128-33" stroke="#fff" stroke-width="5" stroke-linecap="round" fill="none" opacity=".7"/>'
               f'<rect x="6" y="90" width="108" height="8" rx="4" fill="{V}"/><circle cx="60" cy="38" r="8" fill="{V}"/>'
               f'<path d="M48 18c-5-6 5-9 0-15M60 22c-5-6 5-9 0-15M72 18c-5-6 5-9 0-15" stroke="{B}" stroke-width="3.500" fill="none" stroke-linecap="round"/>'),
    "coffee_tea": art.MOTIFS["cup"],
    "outdoor": (f'<circle cx="92" cy="26" r="13" fill="{A}"/><path d="M10 100L46 34l14 22 12-18 38 62z" fill="{M}"/><path d="M46 34l10 16-8 6-8-4z" fill="{W}"/>'
                f'<path d="M30 104l30-44 30 44z" fill="{B}"/><path d="M60 60l12 44H48z" fill="#c2255c"/><path d="M60 78l8 26H52z" fill="{D}"/>'
                f'<rect x="4" y="102" width="112" height="8" rx="4" fill="{LEAF}"/>'),
    "fitness": (f'<rect x="34" y="54" width="52" height="12" rx="4" fill="{D}"/><rect x="20" y="36" width="16" height="48" rx="6" fill="{B}"/><rect x="84" y="36" width="16" height="48" rx="6" fill="{B}"/>'
                f'<rect x="8" y="46" width="12" height="28" rx="5" fill="#c2255c"/><rect x="100" y="46" width="12" height="28" rx="5" fill="#c2255c"/>'
                + _spark(60, 26, 0.9) + _spark(92, 100, 0.6, V)),
    "bookworm": art.MOTIFS["books"],
    "artist": (f'<path d="M60 12C30 12 8 32 8 58c0 24 20 42 44 42 8 0 10-6 8-12-3-8 2-14 10-14h14c16 0 28-10 28-24 0-22-22-38-52-38z" fill="{SAND}"/>'
               f'<circle cx="36" cy="44" r="9" fill="{B}"/><circle cx="60" cy="32" r="9" fill="{V}"/><circle cx="86" cy="42" r="9" fill="{M}"/><circle cx="30" cy="70" r="9" fill="{SKY}"/>'
               f'<path d="M70 110l34-42 8 6-30 44z" fill="{BROWN}"/><path d="M104 68l6-10c3-4 9 0 6 5l-4 11z" fill="{B}"/>'),
    "music": (f'<path d="M44 86V26l52-12v60" fill="none" stroke="{V}" stroke-width="8" stroke-linejoin="round"/><path d="M44 42l52-12" stroke="{V}" stroke-width="8"/>'
              f'<ellipse cx="32" cy="88" rx="17" ry="13" fill="{B}"/><ellipse cx="84" cy="76" rx="17" ry="13" fill="{B}"/>' + _spark(22, 28, 0.8) + _spark(104, 104, 0.6, M)),
    "traveler": art.MOTIFS["plane"],
    "homebody": (f'<rect x="20" y="30" width="80" height="44" rx="14" fill="{V}"/><rect x="6" y="52" width="24" height="44" rx="11" fill="#8f76ff"/><rect x="90" y="52" width="24" height="44" rx="11" fill="#8f76ff"/>'
                 f'<rect x="24" y="66" width="72" height="26" rx="8" fill="{LILAC}"/><rect x="22" y="94" width="10" height="14" rx="3" fill="{BROWN}"/><rect x="88" y="94" width="10" height="14" rx="3" fill="{BROWN}"/>'
                 f'<rect x="42" y="44" width="36" height="26" rx="8" fill="{B}"/><path transform="translate(51 49) scale(.15)" d="{HEART}" fill="{W}"/>'),
    "fashion": (f'<path d="M44 10l6 22h20l6-22" fill="none" stroke="{D}" stroke-width="5" stroke-linecap="round"/><path d="M46 30h28l8 26-8 6 22 48H24l22-48-8-6z" fill="{B}"/>'
                f'<path d="M38 56l8 6h28l8-6-6 14H44z" fill="#c2255c"/><path d="M40 84l-6 14M60 78v32M80 84l6 14" stroke="{PINK}" stroke-width="3" stroke-linecap="round"/>'),
    "gardener": art.MOTIFS["plant"],
    "pet_lover": art.MOTIFS["paw"],
    "wellness": (f'<ellipse cx="60" cy="104" rx="50" ry="8" fill="{SKY}" opacity=".6"/><path d="M60 100C38 96 14 84 10 60c20 0 40 12 50 40z" fill="{PINK}"/><path d="M60 100c22-4 46-16 50-40-20 0-40 12-50 40z" fill="{PINK}"/>'
                 f'<path d="M60 100C44 86 34 62 40 36c14 10 22 34 20 64z" fill="{B}"/><path d="M60 100c16-14 26-38 20-64-14 10-22 34-20 64z" fill="{B}"/>'
                 f'<path d="M60 100C48 80 48 44 60 20c12 24 12 60 0 80z" fill="#ff5c8d"/>' + _spark(26, 26, 0.7) + _spark(98, 22, 0.5, V)),
    "maker": (f'<path d="M26 104l44-44" stroke="{BROWN}" stroke-width="11" stroke-linecap="round"/><path d="M58 30l32 32-12 12-32-32z" fill="{D}"/><path d="M66 22l32 32 8-8-32-32z" fill="#54407a"/>'
              f'<path d="M94 104L50 60" stroke="{LILAC}" stroke-width="9" stroke-linecap="round"/><path d="M50 60c-12 4-26-6-22-22l12 10 10-2 2-10-12-10c16-4 26 10 22 22z" fill="{V}"/>'),
    # ------------------------------------------------------------ categories
    "perfume": (f'<rect x="50" y="8" width="20" height="16" rx="4" fill="{A}"/><rect x="54" y="24" width="12" height="12" fill="{SAND}"/>'
                f'<rect x="28" y="36" width="64" height="74" rx="14" fill="{PINK}"/><rect x="38" y="58" width="44" height="42" rx="8" fill="{B}"/>'
                f'<path d="M38 46v20" stroke="#fff" stroke-width="5" stroke-linecap="round" opacity=".7"/>' + _spark(98, 22, 0.8) + _spark(16, 30, 0.5, V)),
    "flowers": art.MOTIFS["flowers"],
    "clothing": (f'<path d="M42 16l-34 18 12 26 16-8v58h48V52l16 8 12-26-34-18c-4 12-32 12-36 0z" fill="{M}"/><path d="M42 16c4 16 32 16 36 0l-6-2c-4 8-20 8-24 0z" fill="{LEAF}"/>'
                 f'<path transform="translate(49 58) scale(.19)" d="{HEART}" fill="{W}"/>'),
    "jewelry": (f'<circle cx="60" cy="78" r="30" fill="none" stroke="{A}" stroke-width="10"/><path d="M40 28l10-14h20l10 14-20 24z" fill="{SKY}"/>'
                f'<path d="M40 28h40M50 14l10 14 10-14M60 28v24" stroke="#fff" stroke-width="2.500" opacity=".8" fill="none"/>' + _spark(98, 30, 0.7) + _spark(20, 40, 0.5, B)),
    "beauty": (f'<rect x="20" y="62" width="32" height="48" rx="6" fill="{D}"/><rect x="24" y="48" width="24" height="16" fill="{A}"/><path d="M26 48V26l20-12v34z" fill="{B}"/>'
               f'<circle cx="84" cy="64" r="28" fill="{PINK}"/><circle cx="84" cy="64" r="20" fill="#ffe3ec"/><path d="M72 58c4-6 12-8 18-4" stroke="#fff" stroke-width="4" stroke-linecap="round" fill="none"/>'
               f'<rect x="80" y="90" width="8" height="20" rx="3" fill="{B}"/>'),
    "electronics": art.MOTIFS["headphones"],
    "games": art.MOTIFS["dice"],
    "toys": art.MOTIFS["teddy"],
    "furniture": (f'<path d="M34 8h36l14 40H20z" fill="{A}"/><path d="M40 12h8l-6 30h-10z" fill="{SAND}"/><rect x="48" y="48" width="8" height="52" fill="{BROWN}"/><rect x="30" y="98" width="44" height="10" rx="5" fill="{BROWN}"/>'
                  f'<rect x="82" y="62" width="30" height="8" rx="3" fill="{V}"/><rect x="86" y="70" width="6" height="38" rx="2" fill="#54407a"/><rect x="102" y="70" width="6" height="38" rx="2" fill="#54407a"/>'),
    "home": art.MOTIFS["house"],
    "kitchen": (f'<rect x="78" y="52" width="40" height="11" rx="5" fill="{BROWN}"/><ellipse cx="46" cy="64" rx="42" ry="38" fill="{D}"/><ellipse cx="46" cy="62" rx="34" ry="30" fill="#54407a"/>'
                f'<path d="M24 60c-2-14 12-22 22-16 8-8 24-2 22 12 6 10-4 22-16 20-10 6-26 0-28-16z" fill="{W}"/><circle cx="46" cy="62" r="11" fill="{A}"/>'),
    "food": art.MOTIFS["food"],
    "books": art.MOTIFS["books"],
    "hobby": (f'<path d="M18 30h28c-4-14 22-14 18 0h30v28c14-4 14 22 0 18v30H64c4-14-22-14-18 0H18V78c14 4 14-22 0-18z" fill="{V}"/>'
              f'<path d="M28 40h10" stroke="#fff" stroke-width="5" stroke-linecap="round" opacity=".55"/>'),
    "sports": (f'<circle cx="60" cy="60" r="48" fill="{W}"/><path d="M60 36l22 16-8 26H46l-8-26z" fill="{D}"/>'
               f'<path d="M60 36V14M82 52l22-8M74 78l14 20M46 78L32 98M38 52l-22-8" stroke="{D}" stroke-width="5" stroke-linecap="round"/>'
               f'<circle cx="60" cy="60" r="48" fill="none" stroke="{D}" stroke-width="5"/>'),
    "travel": (f'<path d="M46 30V18a6 6 0 016-6h16a6 6 0 016 6v12" fill="none" stroke="{D}" stroke-width="6"/><rect x="20" y="30" width="80" height="72" rx="12" fill="{B}"/>'
               f'<rect x="20" y="52" width="80" height="8" fill="#c2255c"/><rect x="34" y="30" width="8" height="72" fill="{A}"/><rect x="78" y="30" width="8" height="72" fill="{A}"/>'
               f'<rect x="30" y="102" width="12" height="10" rx="4" fill="{D}"/><rect x="78" y="102" width="12" height="10" rx="4" fill="{D}"/><circle cx="60" cy="78" r="9" fill="{W}"/><path transform="translate(54.500 72.500) scale(.092)" d="{HEART}" fill="{B}"/>'),
    "automotive": (f'<path d="M24 62l10-24a10 10 0 019-6h34a10 10 0 019 6l10 24z" fill="{V}"/><path d="M36 60l7-17h34l7 17z" fill="{SKY}"/>'
                   f'<rect x="8" y="58" width="104" height="32" rx="12" fill="{B}"/><circle cx="34" cy="90" r="13" fill="{D}"/><circle cx="34" cy="90" r="5" fill="{W}"/>'
                   f'<circle cx="86" cy="90" r="13" fill="{D}"/><circle cx="86" cy="90" r="5" fill="{W}"/><rect x="12" y="66" width="12" height="7" rx="3" fill="{SAND}"/><rect x="96" y="66" width="12" height="7" rx="3" fill="{SAND}"/>'),
    "garden": (f'<path d="M30 52h54v46a10 10 0 01-10 10H40a10 10 0 01-10-10z" fill="{M}"/><path d="M84 62l24-18 4 6-28 26z" fill="{LEAF}"/><path d="M104 38l12 16" stroke="{LEAF}" stroke-width="8" stroke-linecap="round"/>'
               f'<path d="M30 60C10 60 10 92 30 92" fill="none" stroke="{LEAF}" stroke-width="7"/><rect x="26" y="44" width="62" height="12" rx="6" fill="{LEAF}"/>'
               f'<path d="M110 62v6M118 60l2 6M102 64l-2 6" stroke="{SKY}" stroke-width="3.500" stroke-linecap="round"/>' + art._flower(56, 26, B, 6)),
    "pets": art.MOTIFS["paw"],
    "experience": (f'<path d="M10 40h100v14a10 10 0 000 20v14H10V74a10 10 0 000-20z" fill="{A}" transform="rotate(-10 60 64)"/>'
                   f'<g transform="rotate(-10 60 64)"><path d="M82 44v40" stroke="#fff" stroke-width="3" stroke-dasharray="5 5"/>'
                   f'<path transform="translate(33 49) scale(.26)" d="M60 8l15 32 35 4-26 24 8 36-32-18-32 18 8-36L10 44l35-4z" fill="{W}"/></g>' + _spark(98, 22, 0.8, B)),
    # ------------------------------------------------------------ budget, from small to large
    "budget-0": _coin(60, 64, 30),
    "budget-1": _coin(42, 70, 26) + _coin(78, 52, 26),
    "budget-2": (f'<rect x="10" y="34" width="100" height="56" rx="10" fill="{M}"/><rect x="18" y="42" width="84" height="40" rx="6" fill="none" stroke="#d9f7ea" stroke-width="3"/>'
                 f'<circle cx="60" cy="62" r="14" fill="#d9f7ea"/><circle cx="28" cy="62" r="4" fill="#d9f7ea"/><circle cx="92" cy="62" r="4" fill="#d9f7ea"/>'),
    "budget-3": (f'<path d="M44 34c-6-10-4-18 0-22 6 4 10 4 16 0 6 4 10 4 16 0 4 4 6 12 0 22z" fill="{BROWN}"/><path d="M40 36h40c20 16 30 34 26 54-3 14-14 22-46 22s-43-8-46-22c-4-20 6-38 26-54z" fill="#c58a5a"/>'
                 f'<rect x="38" y="32" width="44" height="9" rx="4.500" fill="{B}"/>' + _coin(60, 76, 17)),
    "budget-4": (f'<path d="M30 20h60l22 28-52 62L8 48z" fill="{SKY}"/><path d="M8 48h104M30 20l14 28 16 62 16-62 14-28M44 48l16-28 16 28" stroke="#fff" stroke-width="3" fill="none" stroke-linejoin="round" opacity=".85"/>'
                 f'<path d="M44 48h32l-16 62z" fill="#a9e3ff"/>' + _spark(104, 18, 0.7) + _spark(14, 22, 0.5, B)),
    # ------------------------------------------------------------ the page itself
    "gift": art.MOTIFS["gift"],
    "gift-violet": art.MOTIFS["gift-violet"],
    "gift-mint": art.MOTIFS["gift-mint"],
    "heart": art.MOTIFS["heart"],
    "cake": art.MOTIFS["cake"],
    "teddy": art.MOTIFS["teddy"],
    "santa": art.MOTIFS["santa"],
    "piggy": art.MOTIFS["piggy"],
    "headphones": art.MOTIFS["headphones"],
    "balloon": (f'<path d="M60 76c-4 12 6 18 0 32" stroke="{D}" stroke-width="2.500" fill="none" stroke-linecap="round" opacity=".5"/><ellipse cx="60" cy="42" rx="30" ry="36" fill="{V}"/>'
                f'<path d="M54 76h12l-6-8z" fill="#54407a"/><path d="M42 30c4-10 12-14 20-12" stroke="#fff" stroke-width="5" stroke-linecap="round" fill="none" opacity=".6"/>'),
    "bow": (f'<path d="M60 56C40 30 10 28 10 50s30 26 50 6z" fill="{B}"/><path d="M60 56c20-26 50-28 50-6s-30 26-50 6z" fill="{B}"/>'
            f'<path d="M56 62L36 108l14-6 8 10 6-46zM64 62l20 46-14-6-8 10-6-46z" fill="#c2255c"/><rect x="48" y="44" width="24" height="24" rx="8" fill="#ff5c8d"/>'),
    "popper": (f'<path d="M14 106l22-64 42 42z" fill="{A}"/><path d="M26 71l22 22M20 89l11 11" stroke="{B}" stroke-width="6"/>'
               f'<path d="M58 44c-4-14 6-22 14-18M76 62c14-4 22 6 18 14" stroke="{V}" stroke-width="4.500" fill="none" stroke-linecap="round"/>'
               f'<circle cx="92" cy="32" r="6" fill="{B}"/><circle cx="56" cy="16" r="5" fill="{M}"/><circle cx="106" cy="60" r="5" fill="{A}"/><rect x="74" y="12" width="10" height="10" rx="2" fill="{SKY}" transform="rotate(20 79 17)"/>'
               + _spark(104, 96, 0.6, B) + _spark(36, 22, 0.6)),
    "sparkle": _spark(52, 62, 3.4) + _spark(96, 28, 1.3, B) + _spark(98, 98, 0.9, V),
    "book": (f'<path d="M60 30C46 20 26 18 10 22v70c16-4 36-2 50 8z" fill="{V}"/><path d="M60 30c14-10 34-12 50-8v70c-16-4-36-2-50 8z" fill="#8f76ff"/>'
             f'<path d="M22 40c10-2 20 0 28 4M22 56c10-2 20 0 28 4M70 44c8-4 18-6 28-4M70 60c8-4 18-6 28-4" stroke="#fff" stroke-width="3.500" stroke-linecap="round" opacity=".7" fill="none"/>'
             f'<path d="M78 22v30l8-6 8 6V20z" fill="{A}"/>'),
    "camera": (f'<path d="M40 30l8-12h24l8 12z" fill="{D}"/><rect x="10" y="30" width="100" height="70" rx="12" fill="#54407a"/><circle cx="60" cy="64" r="24" fill="{W}"/><circle cx="60" cy="64" r="16" fill="{V}"/>'
               f'<circle cx="54" cy="58" r="5" fill="#fff" opacity=".7"/><rect x="86" y="40" width="14" height="8" rx="4" fill="{A}"/>'),
    "search": (f'<circle cx="50" cy="50" r="32" fill="{SKY}" opacity=".35"/><circle cx="50" cy="50" r="32" fill="none" stroke="{V}" stroke-width="10"/>'
               f'<path d="M74 74l30 30" stroke="{V}" stroke-width="13" stroke-linecap="round"/><path d="M34 44c3-9 11-13 19-12" stroke="#fff" stroke-width="5" stroke-linecap="round" fill="none"/>'),
    "globe": art.MOTIFS["globe"],
    "star": f'<path d="M60 8l15 34 37 4-28 25 8 37-32-19-32 19 8-37L8 46l37-4z" fill="{A}"/><path d="M60 26l9 21 22 3-17 15 5 22-19-11z" fill="{SAND}"/>',
}
# a price tag with a percent sign: campaign products (app/deals.py)
ICONS["deal"] = (f'<path d="M58 10h44a8 8 0 0 1 8 8v44a8 8 0 0 1-2.3 5.7l-46 46a8 8 0 0 1-11.4 0L8.3 71.7a8 8 0 0 1 0-11.4l46-46A8 8 0 0 1 58 10z" fill="#ff5a5f"/>'
                 f'<path d="M58 10h44a8 8 0 0 1 8 8v22L40 110 8.3 71.7a8 8 0 0 1 0-11.4l46-46A8 8 0 0 1 58 10z" fill="#ff7a6b"/>'
                 f'<circle cx="90" cy="30" r="8" fill="#fff"/>'
                 f'<circle cx="42" cy="56" r="8" fill="none" stroke="#fff" stroke-width="6"/><circle cx="64" cy="82" r="8" fill="none" stroke="#fff" stroke-width="6"/>'
                 f'<path d="M70 50L36 88" stroke="#fff" stroke-width="7" stroke-linecap="round"/>'
                 + _spark(22, 24, .9) + _spark(104, 96, .7, SAND))
ICONS.update({f"m-{k}": v for k, v in art.MOTIFS.items()})          # the blog covers' motifs, for an article's label
# the labels of the search bar's five fields
FIELD = {"gender": "heart", "age": "cake", "occasion": "popper", "personality": "sparkle", "budget": "budget-1"}


def sprite():
    """Every drawing as a <symbol id="i-<name>">, to reference with <use href="...#i-<name>">."""
    return ('<svg xmlns="http://www.w3.org/2000/svg">'
            + "".join(f'<symbol id="i-{name}" viewBox="0 0 120 120">{body}</symbol>' for name, body in ICONS.items()) + "</svg>")


TAG = hashlib.sha1(sprite().encode("utf-8")).hexdigest()[:10]
URL = f"/assets/icons.{TAG}.svg"


def use(name, cls="gi"):
    """The icon as a reference into the sprite (the pages of the site)."""
    return f'<svg class="{cls}" aria-hidden="true"><use href="{URL}#i-{name if name in ICONS else "gift"}"/></svg>'


def inline(name, cls="gi"):
    """The icon as a complete drawing (a place that cannot load the sprite)."""
    return f'<svg class="{cls}" viewBox="0 0 120 120" xmlns="http://www.w3.org/2000/svg" aria-hidden="true">{ICONS.get(name, ICONS["gift"])}</svg>'


if __name__ == "__main__":                   # a contact sheet to look at: python3 scripts/icons.py > /tmp/icons.html
    cell = lambda n, bg: f'<div style="text-align:center"><div style="width:72px;height:72px;margin:auto;border-radius:20px;background:{bg};display:grid;place-items:center">{inline(n).replace("<svg", "<svg width=52 height=52")}</div>{n}</div>'
    grid = lambda bg, fg, tile: f'<div style="display:grid;grid-template-columns:repeat(10,1fr);gap:14px;padding:16px;background:{bg};color:{fg}">{"".join(cell(n, tile) for n in ICONS)}</div>'
    print(f'<body style="margin:0;font:11px sans-serif">{grid("#fff7f0", "#2a1b2e", "#ffe3ec")}{grid("#17111d", "#f6eef5", "#2d2233")}</body>')
