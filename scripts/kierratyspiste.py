# SPDX-License-Identifier: GPL-3.0-or-later

"""The recycling containers of props/street_furniture/: their shared atlas,
the four containers' solids, and the tiers and layout checks of every piece.
Each piece's build.py names its piece:

    PIECE = "keraysastia_lasi"
    BUILD, build_all = kierratyspiste.piece_asset(HERE, PIECE)

    keraysastia_lasi        glass: three round holes, green
    keraysastia_metalli     metal: one square hole under a visor, ochre
    keraysastia_kartonki    cardboard: two wide slots under the lid, blue
    keraysastia_vaatteet    clothes: a tipping hatch in a hood, brick red
    kierratyspiste_nelja    the four in a row, their fronts on one line

A present-day Finnish collection point's containers: welded steel boxes on
skids, a folded channel round the body, a lifting bracket on the lid. The
body takes the variant's paint; lid and label take the material's colour, so
the four are told apart from every side and from above.

Two steps rebuild the family. The atlas (system Python with scipy and
Pillow), one for all, written into each piece's export/ under its name:

    python3 scripts/kierratyspiste.py export \\
        props/street_furniture/{keraysastia_*,kierratyspiste_nelja}

then each piece in Blender, which only reads the PNGs:

    blender --background --python props/street_furniture/<piece>/build.py

Frame (build frame): metres, Z up, openings toward -Y. A container's origin
is on the ground at its plan bounds' centre, which is its skids' centre too;
the set places the same solids at SET's offsets and has the same rule.

A container's five steps of detail:

    FULL    openings recessed, hatch, visor and skids modelled
    EASED   the same, the glass container's holes eight-sided
    CLOSED  the openings and the hatch painted on their faces
    BOX     the skids painted too, the box standing on the ground; channel,
            lid, hood and bracket stay
    FAR     a tapered box, the lid's slopes and a four-triangle bracket

A container alone changes tier at a few metres, where a painted opening is
visibly grey beside a recessed one, and the set at three times that. So TIERS
gives them different steps: FULL, EASED, CLOSED alone; FULL, BOX, FAR in the
set. EASED equals FULL on every container but the glass one.

The sheet, the solids' container and the asset are scripts/yard_timber.py's.
Imports numpy alone at the top, so Blender's Python can read the layout.
"""

import math
import os
import sys
import types

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import atlas  # noqa: E402
import lettering  # noqa: E402
import weathering  # noqa: E402
import yard_timber as YT  # noqa: E402

# ================================================================ geometry
SKID = 0.10                    # skids' height and width
# glass and metal: a box to the channel, then slopes to a narrow crown
BELT = (1.05, 1.11)            # the folded channel's foot and top
CROWN_Z = 1.52
FOOT_Y, BELLY_Y, HOPPER_D, CROWN_Y = 0.62, 0.71, 0.75, 0.42      # half depths
SLOPE = math.hypot(BELLY_Y - CROWN_Y, CROWN_Z - BELT[1])
HOPPERS = {                    # half widths: foot, belly, plan, crown; the skids' x
    "lasi": (0.70, 0.76, 0.80, 0.62, 0.58),
    "metalli": (0.45, 0.50, 0.54, 0.38, 0.33)}
HOLE_R, HOLE_X, HOLE_B = 0.118, (-0.42, 0.0, 0.42), 0.25         # b: up the slope
SQUARE = (0.14, 0.10, 0.36)    # half width, foot and head up the slope
VISOR_X = 0.20
DEEP = 0.16                    # an opening's depth
HOPPER_TOP = 1.75
# cardboard
KX, KY, KFX, KFY, KBX, KBY = 0.90, 0.80, 0.82, 0.70, 0.86, 0.76  # plan, foot, body
K_BELT, K_EAVE, K_EDGE, K_CROWN = (1.10, 1.16), 1.46, 1.53, 1.64
K_CX, K_CY, K_TOP, K_SKID_X = 0.74, 0.46, 1.80, 0.70
SLOTS = ((-0.77, -0.10), (0.10, 0.77))
SLOT_Z = (1.20, 1.43)
# clothes
V, VX, VY0, VY1 = 0.575, 0.51, -0.46, 0.525                      # plan half, body
V_EAVE, V_EDGE, V_TOP, V_CROWN = 1.84, 1.90, 1.98, 0.42
HOOD_X, HOOD_Z = 0.40, (1.17, 1.62)
MOUTH_X, MOUTH_Z = 0.33, (1.25, 1.54)
V_SKID_X = 0.355

SIZE = {"lasi": (1.60, 1.50, HOPPER_TOP), "metalli": (1.08, 1.50, HOPPER_TOP),
        "kartonki": (2 * KX, 2 * KY, K_TOP), "vaatteet": (2 * V, 2 * V, V_TOP)}
GROUND = {"lasi": (1.26, 1.20), "metalli": (0.76, 1.20), "kartonki": (1.50, 1.36),
          "vaatteet": (0.81, 0.84)}
WORDS = {"lasi": "LASI", "metalli": "METALLI", "kartonki": "KARTONKI", "vaatteet": "VAATTEET"}
GAP = 0.12


def _set():
    """The set's offsets: GAP between neighbours, every front on one line."""
    x = -(sum(s[0] for s in SIZE.values()) + 3 * GAP) / 2.0
    front = max(s[1] for s in SIZE.values()) / 2.0
    out = []
    for name, (w, d, _) in SIZE.items():
        out.append((name, x + w / 2.0, d / 2.0 - front))
        x += w + GAP
    return out


SET = _set()
PIECES = {"keraysastia_" + k: [(k, 0.0, 0.0)] for k in SIZE}
PIECES["kierratyspiste_nelja"] = SET
FULL, EASED, CLOSED, BOX, FAR = range(5)
TIERS = {p: (FULL, BOX, FAR) if len(at) > 1 else (FULL, EASED, CLOSED)
         for p, at in PIECES.items()}

# =============================================================== materials
BODY, BANK, DARK, RUBBER, STEEL, WHITE, PAPER, INK = range(1, 9)
ACCENT = {"lasi": 10, "metalli": 11, "kartonki": 12, "vaatteet": 13}
SURFACE = {BODY: (0.56, 0.0), BANK: (0.56, 0.0), DARK: (0.92, 0.0), RUBBER: (0.80, 0.0),
           STEEL: (0.62, 0.0), WHITE: (0.55, 0.0), PAPER: (0.60, 0.0), INK: (0.60, 0.0)}
SURFACE.update({i: (0.54, 0.0) for i in ACCENT.values()})
FIXED = {DARK: (13, 13, 14), RUBBER: (52, 52, 53), STEEL: (70, 72, 73),
         WHITE: (222, 220, 211), PAPER: (205, 204, 197), INK: (128, 128, 125),
         ACCENT["lasi"]: (98, 140, 92), ACCENT["metalli"]: (188, 148, 72),
         ACCENT["kartonki"]: (78, 106, 138), ACCENT["vaatteet"]: (142, 79, 68)}
VARIANTS = {"grey": {BODY: (92, 95, 97), BANK: (176, 175, 167)},
            "green": {BODY: (74, 90, 78), BANK: (124, 138, 118)}}
DEFAULT_VARIANT = "grey"

SHEET = YT.Sheet(
    strips={},
    rects={"f_lasi": (1.52, BELT[0]), "s_lasi": (1.52, SLOPE), "l_lasi": (1.52, 0.84),
           "f_metalli": (1.00, BELT[0]), "s_metalli": (1.00, SLOPE), "l_metalli": (1.42, 0.84),
           "f_kartonki": (2 * KBX, K_EAVE), "l_kartonki": (2 * KX, 2 * KY),
           "f_vaatteet": (2 * VX, V_EAVE), "w_vaatteet": (1.05, V_EAVE),
           "l_vaatteet": (2 * V, 2 * V), "hood": (2 * HOOD_X, HOOD_Z[1] - HOOD_Z[0]),
           "hatch": (2 * MOUTH_X, 0.22), "side": (2 * KBY, K_EAVE), "back": (2 * KBX, K_EAVE),
           "bracket": (0.36, 0.26)},
    patches=("dark", "hole", "under", "body", "bank", "steel", "a_lasi", "a_metalli",
             "a_kartonki", "a_vaatteet"))
m = SHEET.m


# ================================================================ painting
def sheet_steel(c, name, mid, ribs=(), seed=0):
    """A painted steel sheet, faintly uneven, with upright pressed ribs."""
    x, y, w, h = SHEET.rects[name]
    c.paint(x, x + w, y, y + h, mid=mid, shade=1.0, ao=1.0, height=0.0)
    sl = c.sl(x, x + w, y, y + h)
    c.shade[sl] *= 1.0 + 0.025 * atlas.noise(c, 40 + seed, 14.0)[sl]
    for u, v0, v1 in ribs:
        a = x + w / 2.0 + m(u)
        c.bevel(a - m(0.035), a + m(0.035), y + m(v0), y + m(v1), 0.014, 1.2)
        c.mul(a - m(0.055), a - m(0.035), y + m(v0), y + m(v1), 0.93, ao=0.85)
        c.mul(a + m(0.035), a + m(0.055), y + m(v0), y + m(v1), 0.93, ao=0.85)


def skids(c, name, xs, half=None):
    """The gap under the box and the skids in it, for the tiers that paint
    them. *half*: the skids seen along their length, that far to each side."""
    x, y, w, _ = SHEET.rects[name]
    c.paint(x, x + w, y, y + m(SKID), mid=DARK, shade=2.4, ao=0.5, height=-0.01)
    mid = x + w / 2.0
    for a, b in ([(-half, half)] if half else [(u - SKID / 2, u + SKID / 2) for u in xs]):
        c.paint(mid + m(a), mid + m(b), y, y + m(SKID), mid=STEEL, shade=0.95, ao=0.8,
                height=0.0)
    c.mul(x, x + w, y + m(SKID), y + m(SKID + 0.03), 0.92, ao=0.8)


def label(c, name, key, v, w, h, cap):
    """The material's colour plate with its word, centred, foot at *v*."""
    x, y, rw, _ = SHEET.rects[name]
    r = (x + rw / 2.0 - m(w) / 2.0, y + m(v), m(w), m(h))
    c.mul(r[0] - 1, r[0] + r[2] + 1, r[1] - 1, r[1] + r[3] + 1, 0.85, ao=0.85)
    c.paint(r[0], r[0] + r[2], r[1], r[1] + r[3], mid=ACCENT[key], shade=1.0, ao=1.0)
    c.bevel(r[0], r[0] + r[2], r[1], r[1] + r[3], 0.004, 0.6)
    lettering.centred_text(c, WORDS[key], r, m(cap), m(cap) * 0.17, WHITE, 0.16, shade=1.0,
                           ao=1.0)


def poster(c, name, key, u, v, w=0.32, h=0.44):
    """The sorting instructions: a plate with a coloured head and lines too
    fine to be words."""
    x, y, rw, _ = SHEET.rects[name]
    x0, y0 = x + rw / 2.0 + m(u - w / 2), y + m(v)
    x1, y1 = x0 + m(w), y0 + m(h)
    c.mul(x0 - 1, x1 + 1, y0 - 1, y1 + 1, 0.88, ao=0.88)
    c.paint(x0, x1, y0, y1, mid=PAPER, shade=1.0, ao=1.0)
    c.bevel(x0, x1, y0, y1, 0.003, 0.5)
    c.paint(x0 + 1.2, x1 - 1.2, y1 - m(0.13), y1 - 1.2, mid=ACCENT[key])
    k, row = 0, y1 - m(0.17)
    while row > y0 + 2.5:
        for a, b in ((x0 + 2, x0 + m(w) / 2 - 1), (x0 + m(w) / 2 + 1, x1 - 2)):
            c.paint(a, a + (b - a) * (0.65 + 0.35 * atlas.hash_unit(k, int(a), 5)),
                    row - 0.8, row, mid=INK)
        row, k = row - 2.2, k + 1


def round_holes(c):
    """Three holes in rubber collars; the mesh cuts them through on LOD0."""
    x, y, w, _ = SHEET.rects["s_lasi"]
    for u in HOLE_X:
        cx, cy = x + w / 2.0 + m(u), y + m(HOLE_B)
        c.disc(cx, cy, m(0.168), shade=0.86, ao=0.8)
        c.disc(cx, cy, m(0.155), mid=RUBBER, shade=1.0, height=0.014)
        c.disc(cx, cy, m(0.118), mid=DARK, shade=0.75, ao=0.45, height=0.0)


def square_hole(c):
    x, y, w, _ = SHEET.rects["s_metalli"]
    mid, (hw, b0, b1) = x + w / 2.0, SQUARE
    e = 0.04
    c.mul(mid - m(hw + e) - 1, mid + m(hw + e) + 1, y + m(b0 - e) - 1, y + m(b1 + e) + 1, 0.88,
          ao=0.8)
    c.paint(mid - m(hw + e), mid + m(hw + e), y + m(b0 - e), y + m(b1 + e), mid=RUBBER,
            shade=1.0, height=0.012)
    c.paint(mid - m(hw), mid + m(hw), y + m(b0), y + m(b1), mid=DARK, shade=0.75, ao=0.45,
            height=0.0)
    # the visor's fold, over the hole
    c.paint(mid - m(VISOR_X), mid + m(VISOR_X), y + m(b1 + 0.02), y + m(b1 + 0.10),
            mid=ACCENT["metalli"], shade=0.92, ao=0.9, height=0.010)


def cardboard_front(c):
    x, y, w, _ = SHEET.rects["f_kartonki"]
    mid = x + w / 2.0
    c.paint(x, x + w, y + m(K_BELT[0]), y + m(K_BELT[1]), mid=BODY, shade=1.04, ao=1.0)
    c.bevel(x, x + w, y + m(K_BELT[0]), y + m(K_BELT[1]), 0.02, 0.8, axes="y")
    c.mul(x, x + w, y + m(K_BELT[0] - 0.03), y + m(K_BELT[0]), 0.86, ao=0.7)
    for a, b in SLOTS:
        c.paint(mid + m(a), mid + m(b), y + m(SLOT_Z[0]), y + m(SLOT_Z[1]), mid=DARK,
                shade=0.75, ao=0.45, height=0.0)
    c.mul(x, x + w, y + m(SLOT_Z[1]), y + m(K_EAVE), 0.86, ao=0.7)


def clothes_front(c):
    """The hood (its own region too) and the emptying door below it."""
    for name, at in (("hood", None), ("f_vaatteet", HOOD_Z[0])):
        x, y, w, _ = SHEET.rects[name]
        mid, y0 = x + w / 2.0, y + (m(at) if at else 0.0)

        def z(v):
            return y0 + m(v - HOOD_Z[0])
        if at:
            c.mul(mid - m(HOOD_X) - 1.5, mid + m(HOOD_X) + 1.5, y0 - m(0.05), z(HOOD_Z[1]) + 1,
                  0.80, ao=0.7)
        c.paint(mid - m(HOOD_X), mid + m(HOOD_X), y0, z(HOOD_Z[1]), mid=BANK, shade=1.02, ao=1.0)
        c.paint(mid - m(MOUTH_X), mid + m(MOUTH_X), z(MOUTH_Z[0]), z(MOUTH_Z[1]), mid=DARK,
                shade=0.75, ao=0.45, height=0.0)
        c.paint(mid - m(MOUTH_X - 0.01), mid + m(MOUTH_X - 0.01), z(MOUTH_Z[0]),
                z(MOUTH_Z[0] + 0.205), mid=ACCENT["vaatteet"], shade=0.97, ao=0.85)
        c.paint(mid - m(0.25), mid + m(0.25), z(1.375), z(1.405), mid=STEEL, shade=1.1)
        c.mul(mid - m(0.25), mid + m(0.25), z(1.35), z(1.375), 0.8, ao=0.8)
    x, y, w, _ = SHEET.rects["f_vaatteet"]
    mid = x + w / 2.0
    # the door's joint, hinges on the left and a lock on the right
    a, b, d0, d1 = mid - m(0.46), mid + m(0.46), y + m(0.16), y + m(1.08)
    for p in ((a, b, d0, d0 + 0.8), (a, b, d1 - 0.8, d1), (a, a + 0.8, d0, d1),
              (b - 0.8, b, d0, d1)):
        c.paint(*p, mid=BANK, shade=0.55, ao=0.6, height=-0.006)
    for v in (0.28, 0.94):
        YT.board(c, a - 1.2, a + 1.6, y + m(v), y + m(v + 0.10), STEEL, h=0.012, soft=0.5)
    YT.board(c, b - m(0.09), b - m(0.03), y + m(0.52), y + m(0.60), STEEL, h=0.012, soft=0.5)


def lids(c):
    for k, key in enumerate(("lasi", "metalli")):
        sheet_steel(c, "l_" + key, ACCENT[key], [(u, 0.0, 0.84) for u in (-0.42, 0.42)], 3 + k)
        sheet_steel(c, "s_" + key, ACCENT[key], (), 5 + k)
    sheet_steel(c, "l_kartonki", ACCENT["kartonki"],
                [(u, 0.0, 2 * KY) for u in (-0.60, 0.60)], 7)
    x, y, w, h = SHEET.rects["l_kartonki"]     # the fold between slopes and crown
    c.paint(x + m(KX - K_CX), x + w - m(KX - K_CX), y + m(KY - K_CY) - 0.4,
            y + m(KY - K_CY) + 0.4, shade=0.93)
    sheet_steel(c, "l_vaatteet", ACCENT["vaatteet"], (), 8)
    sheet_steel(c, "hatch", ACCENT["vaatteet"], (), 9)


def paint(ss=atlas.SS):
    c = atlas.Canvas(SHEET.size, ss, SHEET.ppm)
    lids(c)
    round_holes(c)
    square_hole(c)
    edge = 0.05
    for k, (name, top, us) in enumerate((("f_lasi", BELT[0], (-0.68, 0.68)),
                                         ("f_metalli", BELT[0], ()),
                                         ("f_kartonki", K_BELT[0], (-0.78, 0.78)),
                                         ("side", K_EAVE, (-0.40, 0.0, 0.40)),
                                         ("back", K_EAVE, (-0.42, 0.0, 0.42)))):
        sheet_steel(c, name, BODY, [(u, SKID + edge, top - edge) for u in us], 11 + k)
    for name, us in (("f_vaatteet", ()), ("w_vaatteet", (-0.30, 0.30))):
        sheet_steel(c, name, BANK, [(u, SKID + edge, V_EAVE - edge) for u in us], 21 + len(us))
    sheet_steel(c, "hood", BANK, (), 24)
    cardboard_front(c)
    clothes_front(c)
    skids(c, "f_lasi", (-HOPPERS["lasi"][4], HOPPERS["lasi"][4]))
    skids(c, "f_metalli", (-HOPPERS["metalli"][4], HOPPERS["metalli"][4]))
    skids(c, "f_kartonki", (-K_SKID_X, K_SKID_X))
    skids(c, "f_vaatteet", (-V_SKID_X, V_SKID_X))
    skids(c, "back", (), half=0.36)
    skids(c, "side", (), half=0.60)
    skids(c, "w_vaatteet", (), half=0.42)
    label(c, "f_lasi", "lasi", 0.66, 1.10, 0.29, 0.17)
    poster(c, "f_lasi", "lasi", 0.0, 0.17)
    label(c, "f_metalli", "metalli", 0.68, 0.92, 0.25, 0.125)
    poster(c, "f_metalli", "metalli", 0.0, 0.18)
    label(c, "f_kartonki", "kartonki", 0.72, 1.36, 0.29, 0.17)
    poster(c, "f_kartonki", "kartonki", 0.0, 0.20)
    label(c, "f_vaatteet", "vaatteet", 0.70, 0.84, 0.21, 0.10)
    poster(c, "f_vaatteet", "vaatteet", 0.0, 0.23, h=0.40)
    x, y, w, h = SHEET.rects["bracket"]
    c.paint(x, x + w, y, y + h, mid=STEEL, shade=1.0, ao=1.0, height=0.0)
    c.disc(x + w / 2.0, y + h * 0.62, m(0.035), mid=DARK, shade=2.0, ao=0.6)
    atlas.paint_patches(c, SHEET.patches, {
        "dark": (DARK, 2.4, 0.6), "hole": (DARK, 0.65, 0.35), "under": (STEEL, 0.7, 0.5),
        "body": (BODY, 1.03, 1.0), "bank": (BANK, 0.98, 0.95), "steel": (STEEL, 1.0, 0.9),
        **{"a_" + k: (ACCENT[k], 0.96, 1.0) for k in ACCENT}})
    weather(c)
    c.pad()
    return c


def weather(c):
    """Some years outdoors: chalked paint, splash and a little rust at the
    foot, runs under the channel and the openings, hands round the holes."""
    paints = (BODY, BANK) + tuple(ACCENT.values())
    w = weathering.Weather(c, clean=(DARK,), steel=(STEEL,))
    w.grime(0.04)
    w.fade(paints, amount=0.10, base=0.02)
    for name in ("f_lasi", "f_metalli", "f_kartonki", "side", "back", "f_vaatteet",
                 "w_vaatteet"):
        x, y, rw, h = SHEET.rects[name]
        w.splash(x, x + rw, y + m(SKID), y + m(0.8), paints + (PAPER,), amount=0.24, fall=0.13)
        w.runs(x, x + rw, y + m(SKID), y + h, (BODY, BANK), 0.18, m(0.40))
        w.add("R", x, x + rw, y + m(SKID), y + m(0.30), lambda Y, X, nz, y=y: 0.55
              * nz("speck") * np.exp(-(Y - y - m(SKID)) / m(0.07)), (BODY, BANK))
        w.add("R", x, x + rw, y, y + m(SKID), lambda Y, X, nz: 0.30 * nz("blotch"), (STEEL,))
    for name in ("s_lasi", "s_metalli", "l_lasi", "l_metalli", "l_kartonki", "l_vaatteet"):
        x, y, rw, h = SHEET.rects[name]
        w.add("D", x, x + rw, y, y + h, lambda Y, X, nz: 0.06 + 0.14 * nz("blotch")
              + 0.10 * nz("speck"), paints)
    x, y, rw, _ = SHEET.rects["s_lasi"]
    for u in HOLE_X:
        w.spot(x + rw / 2.0 + m(u), y + m(HOLE_B - 0.06), m(0.16), paints, amount=0.16)
    x, y, rw, _ = SHEET.rects["s_metalli"]
    w.spot(x + rw / 2.0, y + m(0.12), m(0.18), paints, amount=0.16)
    x, y, rw, h = SHEET.rects["bracket"]
    w.add("R", x, x + rw, y, y + h, lambda Y, X, nz: 0.22 * nz("blotch"), (STEEL,))
    return w


def check_layout():
    out = SHEET.problems()
    if abs(sum(s[0] for s in SIZE.values()) + 3 * GAP - 5.99) > 1e-6:
        out.append("the set is not 5.99 m long")
    for key, (hf, hb, hp, hc, sx) in HOPPERS.items():
        if abs(2 * hp - SIZE[key][0]) > 1e-9 or abs(2 * sx + SKID - GROUND[key][0]) > 1e-9:
            out.append("%s: SIZE or GROUND does not state the solids" % key)
    if max(HOLE_X) + 0.155 > HOPPERS["lasi"][3]:
        out.append("the round holes reach the slope's edge")
    if K_BELT[1] >= SLOT_Z[0] or SLOT_Z[1] >= K_EAVE:
        out.append("the slots leave their band")
    return out


def layout_module(piece):
    """What yard_timber's export() and Prop read of an asset's atlas module,
    for *piece*: every piece the same atlas under its own name."""
    return types.SimpleNamespace(
        ASSET=piece, SHEET=SHEET, VARIANTS=VARIANTS, DEFAULT_VARIANT=DEFAULT_VARIANT,
        FIXED=FIXED, SURFACE=SURFACE, CLEAN=(DARK, RUBBER, WHITE), paint=paint,
        check_layout=check_layout)


def export(asset_dirs):
    """The family's albedos, ORM and normal map, into each piece's export/."""
    import shutil
    written, first, name = [], None, None
    for d in asset_dirs:
        piece = os.path.basename(os.path.normpath(d))
        if piece not in PIECES:
            raise ValueError("%s is not one of %s" % (d, ", ".join(PIECES)))
        out = os.path.join(d, "export")
        if first is None:                       # painted once, then copied
            first, name = YT.export(layout_module(piece), out), piece
            written = list(first)
            continue
        os.makedirs(out, exist_ok=True)
        for path in first:
            to = os.path.join(out, piece + os.path.basename(path)[len(name):])
            shutil.copyfile(path, to)
            written.append(to)
    return written


# ================================================================ geometry
# Inside Blender only: closed solids, joined without a boolean by
# yard_timber.Prop, which checks each tier closed and triangulates it.
def rect(hx, hy, z, y0=None):
    """A plan rectangle's corners at height z: front left, front right, back
    right, back left. *y0* places the front edge apart from -hy."""
    f = -hy if y0 is None else y0
    return [(-hx, f, z), (hx, f, z), (hx, hy, z), (-hx, hy, z)]


class Solids:
    def __init__(self, K, step, at):
        self.K, self.step, self.at, self.out = K, step, at, []

    # Every mapping reads a container's own coordinates; add() then moves the
    # finished solid to its place in the set.
    def add(self, B):
        for v in B.bm.verts:
            v.co.x += self.at[0]
            v.co.y += self.at[1]
        self.out.append(B)

    def wall(self, name, axis, half, z0=0.0, z1=None, v1=None):
        """Region *name* across a wall: its middle on the axis, its edges at
        *half* (a tier's wall may be a little wider than LOD0's), its rows
        z0 to z1 running to *v1* metres."""
        w, h = SHEET.rects[name][2] / SHEET.ppm, SHEET.rects[name][3] / SHEET.ppm
        w, h = w - 0.01, h - 0.01
        z1 = z0 + h if z1 is None else z1
        k = (v1 if v1 is not None else h) / (z1 - z0)
        # seen from outside, u runs right: the back's and the left side's turn
        s = -1.0 if name in ("back",) else 1.0
        return SHEET.rect_uv(name, lambda co: 0.005 + w / 2.0 * (1.0 + s * co[axis] / half),
                             lambda co: 0.003 + (co[2] - z0) * k)

    def plan(self, name, hx, hy):
        """Region *name* from above, its edges at the plan's."""
        w, h = SHEET.rects[name][2] / SHEET.ppm, SHEET.rects[name][3] / SHEET.ppm
        return SHEET.rect_uv(name, lambda co: w / 2.0 + (w - 0.01) / 2.0 * co[0] / hx,
                             lambda co: h / 2.0 + (h - 0.01) / 2.0 * co[1] / hy)

    def loft(self, rings, gaps, top, holes=None):
        """Rectangles stitched upward. *gaps*: per gap one mapping, or four
        (front, right, back, left). *holes*: {gap: (outline, polygons, to3d,
        depth)} for a front face with openings cut in."""
        B, P = self.K.new(), self.K.patch
        for i, (a, b, fns) in enumerate(zip(rings, rings[1:], gaps)):
            for k in range(4):
                j, fn = (k + 1) % 4, fns[k] if isinstance(fns, (list, tuple)) else fns
                if k == 0 and holes and i in holes:
                    outline, polys, to3d, depth = holes[i]
                    self.K.SB.fill_planar(B, [outline] + polys,
                                          lambda s, t: to3d(s, t, 0.0), fn)
                    for poly in polys:
                        n = len(poly)
                        for q in range(n):
                            p0, p1 = poly[q], poly[(q + 1) % n]
                            B.face([to3d(*p0, 0.0), to3d(*p1, 0.0), to3d(*p1, -depth),
                                    to3d(*p0, -depth)], P("dark"))
                        B.face([to3d(*p, -depth) for p in poly], P("hole"))
                    continue
                B.face([a[k], a[j], b[j], b[k]], fn)
        B.face(rings[0], P("under"))
        B.face(rings[-1], top)
        self.add(B)

    def skid_pair(self, x, y):
        for s in (-1, 1):
            self.add(self.K.box(s * x - SKID / 2, s * x + SKID / 2, -y, y, 0.0, SKID + 0.004,
                                "steel", "under", "under"))

    def bracket(self, z0, z1):
        """The lifting bracket: a folded plate housing, tapering upward."""
        (hx, hy), (tx, ty) = (0.17, 0.075), (0.11, 0.05)
        if self.step == FAR:                    # the tetrahedron on the box's corners
            uv = self.K.patch("steel")
            p = [(-hx, -hy, z0), (hx, hy, z0), (hx * 0.8, -hy, z1), (-hx * 0.8, hy, z1)]
            B = self.K.new()
            for q in range(4):
                B.face([p[r] for r in range(4) if r != q], uv)
            self.add(B)
            return
        w, h = SHEET.rects["bracket"][2] / SHEET.ppm, z1 - z0
        front = SHEET.rect_uv("bracket", lambda co: w / 2.0 + co[0],
                              lambda co: 0.01 + (co[2] - z0) * 0.24 / h)
        end = self.K.patch("steel")
        self.loft([rect(hx, hy, z0), rect(tx, ty, z1)], [[front, end, front, end]], end)

    # ------------------------------------------------------ glass and metal
    def hopper(self, key):
        foot, belly, plan, crown, skid_x = HOPPERS[key]
        step, P = self.step, self.K.patch
        run, rise = BELLY_Y - CROWN_Y, CROWN_Z - BELT[1]
        full, z0 = rect(plan, HOPPER_D, 0.0), SKID if step < BOX else 0.0

        def at(z):
            return [(x, y, z) for x, y, _ in full]
        hx, hy = (belly, BELLY_Y) if step < BOX else (plan, HOPPER_D)
        top = BELT[1] if step == FAR else BELT[0]
        body = [self.wall("f_" + key, 0, hx, 0.0, top), self.wall("side", 1, hy, 0.0, top, 1.05),
                self.wall("back", 0, hx * KBX / belly, 0.0, top, 1.05),
                self.wall("side", 1, hy, 0.0, top, 1.05)]
        lid = "l_" + key
        lw = SHEET.rects[lid][2] / SHEET.ppm

        def slope(axis):                        # a slope on the lid's own sheet
            return SHEET.rect_uv(lid, lambda co: lw / 2.0 + co[axis] * 0.90,
                                 lambda co: 0.02 + (co[2] - BELT[1]) * SLOPE / rise)
        front = self.wall("s_" + key, 0, hx, BELT[1], CROWN_Z)
        crowned = [front, slope(1), slope(0), slope(1)]
        cap = SHEET.rect_uv(lid, lambda co: lw / 2.0 + co[0], lambda co: 0.42 + co[1] * 0.98)
        head = rect(crown, CROWN_Y, CROWN_Z)
        if step == FAR:
            self.loft([rect(foot, FOOT_Y, 0.0), at(BELT[1]), head], [body, crowned], cap)
        elif step == BOX:
            self.loft([rect(foot, FOOT_Y, 0.0), at(BELT[0]), at(BELT[1]), head],
                      [body, P("body"), crowned], cap)
        else:
            def to3d(a, b, h):
                y, z = b * run / SLOPE - BELLY_Y, BELT[1] + b * rise / SLOPE
                return (a, y - h * rise / SLOPE, z + h * run / SLOPE)
            if key == "lasi":
                n = 14 if step == FULL else 8
                polys = [self.K.SB.circle(x, HOLE_B, HOLE_R, n) for x in HOLE_X]
            else:
                w, b0, b1 = SQUARE
                polys = [[(-w, b0), (w, b0), (w, b1), (-w, b1)]]
            outline = [(-belly, 0.0), (belly, 0.0), (crown, SLOPE), (-crown, SLOPE)]
            self.loft([rect(foot, FOOT_Y, z0), rect(belly, BELLY_Y, BELT[0]), at(BELT[0]),
                       at(BELT[1]), rect(belly, BELLY_Y, BELT[1]), head],
                      [body, P("under"), P("body"), P("body"), crowned], cap,
                      holes={4: (outline, polys, to3d, DEEP)} if step <= EASED else None)
            if key == "metalli":
                b1, acc = SQUARE[2], P("a_metalli")
                prof = [(b1 + 0.10, -0.004), (b1 + 0.02, -0.004), (b1 - 0.02, 0.10)]
                self.add(self.K.extrude([to3d(-VISOR_X, b, h) for b, h in prof],
                                        (2 * VISOR_X, 0.0, 0.0), acc, acc, acc))
            self.skid_pair(skid_x, GROUND[key][1] / 2)
        self.bracket(CROWN_Z - 0.004, HOPPER_TOP)

    # ------------------------------------------------------------ cardboard
    def cardboard(self):
        step, P = self.step, self.K.patch
        acc, lid = P("a_kartonki"), self.plan("l_kartonki", KX, KY)
        crown = rect(K_CX, K_CY, K_CROWN)

        def walls(hx, hy, top):
            return [self.wall("f_kartonki", 0, hx, 0.0, top), self.wall("side", 1, hy, 0.0, top),
                    self.wall("back", 0, hx, 0.0, top), self.wall("side", 1, hy, 0.0, top)]
        if step == FAR:
            self.loft([rect(KFX, KFY, 0.0), rect(KX, KY, K_EDGE), crown],
                      [walls(KX, KY, K_EDGE), lid], lid)
        elif step == BOX:
            self.loft([rect(KFX, KFY, 0.0), rect(KBX, KBY, K_EAVE), rect(KX, KY, K_EAVE),
                       rect(KX, KY, K_EDGE), crown],
                      [walls(KBX, KBY, K_EAVE), P("under"), acc, lid], lid)
        else:
            body = walls(KBX, KBY, K_EAVE)
            e = 0.025
            polys = [[(a, SLOT_Z[0]), (b, SLOT_Z[0]), (b, SLOT_Z[1]), (a, SLOT_Z[1])]
                     for a, b in SLOTS]
            outline = [(-KBX, K_BELT[1]), (KBX, K_BELT[1]), (KBX, K_EAVE), (-KBX, K_EAVE)]
            self.loft([rect(KFX, KFY, SKID), rect(KBX, KBY, K_BELT[0]),
                       rect(KBX + e, KBY + e, K_BELT[0]), rect(KBX + e, KBY + e, K_BELT[1]),
                       rect(KBX, KBY, K_BELT[1]), rect(KBX, KBY, K_EAVE), rect(KX, KY, K_EAVE),
                       rect(KX, KY, K_EDGE), crown],
                      [body, P("under"), P("body"), P("body"), body, P("under"), acc, lid], lid,
                      holes={4: (outline, polys, lambda a, z, h: (a, -KBY - h, z), 0.30)}
                      if step <= EASED else None)
            self.skid_pair(K_SKID_X, GROUND["kartonki"][1] / 2)
        self.bracket(K_CROWN - 0.004, K_TOP)

    # -------------------------------------------------------------- clothes
    def clothes(self):
        step, P = self.step, self.K.patch
        acc, roof = P("a_vaatteet"), self.plan("l_vaatteet", V, V)
        crown = rect(V_CROWN, V_CROWN, V_TOP)

        def walls(hx, y0, y1, top):
            side = self.wall("w_vaatteet", 1, max(-y0, y1), 0.0, top)
            return [self.wall("f_vaatteet", 0, hx, 0.0, top), side,
                    self.wall("w_vaatteet", 0, hx, 0.0, top), side]
        self.loft([rect(VX, VY1, SKID if step < BOX else 0.0, VY0), rect(VX, VY1, V_EAVE, VY0),
                   rect(V, V, V_EAVE), rect(V, V, V_EDGE), crown],
                  [walls(VX, VY0, VY1, V_EAVE), P("under"), acc, roof], roof)
        if step == FAR:                         # the hood is painted on the wall
            return
        bank, (z0, z1) = P("bank"), HOOD_Z
        face = self.wall("hood", 0, HOOD_X, z0, z1)
        ring0 = [(-HOOD_X, -V, z0), (HOOD_X, -V, z0), (HOOD_X, -V, z1), (-HOOD_X, -V, z1)]
        ring1 = [(x, VY0 + 0.006, z) for x, _, z in ring0]
        if step < BOX:
            self.skid_pair(V_SKID_X, GROUND["vaatteet"][1] / 2)
        if step > EASED:
            self.add(self.K.loft([ring0, ring1], [bank], face, bank))
            return
        mouth = [(x, -V, z) for x, z in ((-MOUTH_X, MOUTH_Z[0]), (MOUTH_X, MOUTH_Z[0]),
                                         (MOUTH_X, MOUTH_Z[1]), (-MOUTH_X, MOUTH_Z[1]))]
        inner = [(x, VY0 - 0.012, z) for x, _, z in mouth]
        self.add(self.K.loft([ring1, ring0, mouth, inner], [bank, face, P("dark")], bank,
                             P("hole")))
        # the hatch: a tipping tray, its lip leaning in from the mouth's foot
        x, zf = MOUTH_X - 0.006, MOUTH_Z[0] - 0.005
        lip = SHEET.rect_uv("hatch", lambda co: MOUTH_X + co[0] * 0.98,
                            lambda co: 0.005 + (co[2] - zf))
        self.add(self.K.extrude([(-x, -V + 0.018, zf), (-x, -V + 0.05, zf + 0.205),
                                 (-x, VY0 - 0.015, zf)], (2 * x, 0.0, 0.0),
                                [lip, acc, acc], acc, acc))
        self.add(self.K.box(-0.25, 0.25, -V + 0.002, -V + 0.045, 1.375, 1.40, "steel", "steel",
                            "steel"))

    def container(self, key):
        {"kartonki": self.cardboard, "vaatteet": self.clothes}.get(
            key, lambda: self.hopper(key))()
        return self.out


def solids(K, piece, level):
    """One tier of *piece* as closed solids."""
    return [B for key, x, y in PIECES[piece]
            for B in Solids(K, TIERS[piece][level], (x, y)).container(key)]


def ground(piece):
    """The ground-contact rectangle of *piece*'s skids: (x0, x1, y0, y1)."""
    r = [(x - GROUND[k][0] / 2, x + GROUND[k][0] / 2, y - GROUND[k][1] / 2,
          y + GROUND[k][1] / 2) for k, x, y in PIECES[piece]]
    return (min(q[0] for q in r), max(q[1] for q in r), min(q[2] for q in r),
            max(q[3] for q in r))


# ==================================================================== asset
def piece_prop(here, piece):
    """The yard_timber.Prop that builds *piece*, all three tiers, pivoted on
    the middle of its ground contact."""
    x0, x1, y0, y1 = ground(piece)
    P = YT.Prop(here, layout_module(piece), lambda level: solids(P.kit, piece, level),
                [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], levels=(0, 1, 2),
                pivot=((x0 + x1) / 2.0, (y0 + y1) / 2.0, 0.0))
    return P


def piece_asset(here, piece):
    """(Asset, build_all) for *piece*. Street furniture ships no sidecar."""
    P = piece_prop(here, piece)
    return P.asset, P.build_all


if __name__ == "__main__":
    if len(sys.argv) > 2 and sys.argv[1] == "export":
        for path in export(sys.argv[2:]):
            print(path)
    elif sys.argv[1:] == ["check"]:
        print(check_layout() or "layout ok: %d of %d rows" % (SHEET.used, SHEET.size))
        for p in PIECES:
            print("%s ground %s" % (p, tuple(round(v, 3) for v in ground(p))))
    else:
        print(__doc__)
