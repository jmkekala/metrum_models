# SPDX-License-Identifier: GPL-3.0-or-later

"""tyomaakyltti_metsa: the forest site sign's dimensions, atlas and textures.

The numbers build.py builds from and the pixels they are painted into live
here together. Write the textures, from the repository root, before the
Blender build reads them:

    python3 props/street_furniture/tyomaakyltti_metsa/tyomaakyltti_atlas.py export

Build frame: metres, Z up, the panel toward -Y, the origin on the ground
midway between the posts.
"""

import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
SCRIPTS = os.path.normpath(os.path.join(HERE, "..", "..", "..", "scripts"))
if SCRIPTS not in sys.path:
    sys.path.insert(0, SCRIPTS)
import atlas  # noqa: E402
import weathering  # noqa: E402
import yard_timber as YT  # noqa: E402

ASSET = "tyomaakyltti_metsa"

# ================================================================ geometry
POST, POST_X, POST_TOP = 0.09, 0.27, 1.76      # square, their middles, the front of their sloped tops
POST_FALL = 0.022                              # the tops fall this much to the rear
ARRIS = 0.009                                  # planed off the posts' corners
PANEL_W, PANEL_H, PANEL_Z = 0.90, 0.70, 1.00   # its foot at PANEL_Z, its top at 1.70
PANEL_Y = (-0.090, -0.068)                     # its face and its folded rim's rear
TRAY = 0.018                                   # the rim's width, seen from behind
BATTENS = (1.16, 1.54)                         # their middles
BATTEN_W, BATTEN_L = 0.07, 0.84
BATTEN_Y = (-0.072, -0.042)                    # from in the panel to 3 mm in the posts

# ================================================================== atlas
ID_WOOD, ID_YELLOW, ID_DARK, ID_SPRUCE, ID_BACK, ID_BATTEN, ID_BOLT = range(1, 8)
SURFACE = {ID_WOOD: (0.86, 0.0), ID_YELLOW: (0.48, 0.0), ID_DARK: (0.52, 0.0), ID_SPRUCE: (0.52, 0.0),
           ID_BACK: (0.50, 0.0), ID_BATTEN: (0.84, 0.0), ID_BOLT: (0.45, 0.7)}
FIXED = {ID_WOOD: (134, 120, 98), ID_DARK: (44, 46, 44), ID_SPRUCE: (38, 58, 44), ID_BACK: (134, 138, 139),
         ID_BATTEN: (122, 112, 96), ID_BOLT: (142, 143, 140)}
VARIANTS = {"yellow": {ID_YELLOW: (206, 170, 56)}}
DEFAULT_VARIANT = "yellow"

PPM = 128.0
SHEET = YT.Sheet(strips={"post": (POST, POST, ID_WOOD), "batten": (BATTEN_W, 0.03, ID_BATTEN)},
                 rects={"face": (PANEL_W, PANEL_H), "back": (PANEL_W, PANEL_H)},
                 patches=("end", "rim", "batten_end"), size=256, ppm=PPM)
m = SHEET.m


def spruce(X, Y, cx, y0):
    """The spruce's silhouette, 0.54 m tall from (cx, y0): a short stem and
    five drooping whorls, each narrower than the one under it."""
    x, z = np.abs(X - cx) / PPM / 1.18, (Y - y0) / PPM / 1.18
    hit = (x < 0.013) & (z >= 0.0) & (z < 0.08)
    for i in range(5):
        foot, half, tall = 0.045 + 0.076 * i, 0.150 - 0.026 * i, 0.150 - 0.008 * i
        t = (z - foot) / tall
        droop = 0.020 * (x / half)              # the boughs' tips hang below their roots
        hit |= (z >= foot + 0.020 - droop) & (t <= 1.0) & (x <= half * np.clip(1.0 - t, 0.0, 1.0) ** 1.15)
    return hit


def paint(ss=atlas.SS):
    c = atlas.Canvas(SHEET.size, ss, SHEET.ppm)
    n = c.size
    YT.strips(c, SHEET, seed=140, grain=0.09, knots=0.45, tone=0.10)
    y0, h = SHEET.rows["post"]                 # U is height: the posts' feet at 0, their tops near 1.76 m
    for k in range(7):                         # drying checks up the faces
        u, v, w = (float(atlas.hash_unit(71, k, j)) for j in range(3))
        q = y0 + m(POST) * ((k % 4) + 0.25 + 0.5 * v)
        c.stroke((m(0.3 + 0.9 * u), q), (m(0.3 + 0.9 * u) + 14 + 26 * w, q + 0.5), 0.5, ID_WOOD, 0.55, 0.7,
                 height=-0.004)

    x, y, _, _ = SHEET.rects["face"]
    w, hh = m(PANEL_W), m(PANEL_H)
    c.paint(x - 2, x + w + 2, y - 2, y + hh + 2, mid=ID_YELLOW, shade=1.0, ao=1.0, height=0.0)
    a, b = m(0.022), m(0.040)                  # a thin dark line, a finger in from the edge
    for r in ((x + a, x + w - a, y + a, y + b), (x + a, x + w - a, y + hh - b, y + hh - a),
              (x + a, x + b, y + a, y + hh - a), (x + w - b, x + w - a, y + a, y + hh - a)):
        c.paint(*r, mid=ID_DARK, shade=1.0)
    cx, foot = x + w / 2, y + m(0.082)
    c.shape(cx - m(0.20), cx + m(0.20), foot, foot + m(0.56), lambda X, Y: spruce(X, Y, cx, foot), ID_SPRUCE, 1.0, 1.0,
            0.0)
    for z in BATTENS:                          # the bolts into the battens
        for u in (0.075, PANEL_W - 0.075):
            c.disc(x + m(u), y + m(z - PANEL_Z), 1.5, mid=ID_YELLOW, shade=0.62, ao=0.8)
            c.disc(x + m(u), y + m(z - PANEL_Z), 1.0, mid=ID_BOLT, shade=1.0, height=0.004)

    x, y, _, _ = SHEET.rects["back"]
    c.paint(x - 2, x + w + 2, y - 2, y + hh + 2, mid=ID_BACK, shade=1.0, ao=1.0, height=0.0)
    e = m(TRAY)
    for r in ((x + e, x + w - e, y + e, y + e + 1.2), (x + e, x + w - e, y + hh - e - 1.2, y + hh - e),
              (x + e, x + e + 1.2, y + e, y + hh - e), (x + w - e - 1.2, x + w - e, y + e, y + hh - e)):
        c.mul(*r, 0.72, ao=0.7)
    for z in BATTENS:                          # under the real battens; the last tier's only ones
        lo, hi = y + m(z - PANEL_Z - BATTEN_W / 2), y + m(z - PANEL_Z + BATTEN_W / 2)
        q = m((PANEL_W - BATTEN_L) / 2)
        c.mul(x + q - 1, x + w - q + 1, lo - 1.6, hi + 1, 0.74, ao=0.7)
        c.paint(x + q, x + w - q, lo, hi, mid=ID_BATTEN, shade=0.95, ao=0.95)
    atlas.paint_patches(c, SHEET.patches, {"end": (ID_WOOD, 0.80, 0.9), "rim": (ID_BACK, 0.90, 0.9),
                                           "batten_end": (ID_BATTEN, 0.78, 0.85)})

    w_ = weathering.Weather(c)
    w_.grime(0.05)
    YT.weather_strips(w_, SHEET, sun=0.14, dirt=0.10)
    y0, h = SHEET.rows["post"]                 # splash and algae at the foot
    w_.add("D", 0, m(0.6), y0, y0 + h, lambda Y, X, nz: 0.50 * np.exp(-X / m(0.13)) * (0.5 + 0.5 * nz("blotch")),
           (ID_WOOD,))
    w_.bloom(0, m(0.7), y0, y0 + h, (ID_WOOD,), 0.22)
    x, y, _, _ = SHEET.rects["face"]
    paints = (ID_YELLOW, ID_DARK, ID_SPRUCE)
    w_.fade(paints, 0.12, 0.03)
    w_.runs(x, x + w, y, y + hh, paints, 0.20, m(0.16))
    w_.add("D", x - 2, x + w + 2, y - 2, y + m(0.16), lambda Y, X, nz: 0.30 * np.exp(
        -np.clip(Y - y, 0, None) / m(0.06)) * nz("blotch") + 0.10 * nz("speck"), paints)
    x, y, _, _ = SHEET.rects["back"]
    w_.add("D", x - 2, x + w + 2, y - 2, y + hh + 2, lambda Y, X, nz: 0.06 + 0.14 * nz("blotch"),
           (ID_BACK, ID_BATTEN))
    c.pad()
    return c


def check_layout():
    out = SHEET.problems()
    if not (PANEL_Y[0] < BATTEN_Y[0] < PANEL_Y[1] and BATTEN_Y[1] > -POST / 2):
        out.append("the battens do not reach from the panel to the posts")
    if any(abs(z - PANEL_Z - PANEL_H / 2) + BATTEN_W / 2 > PANEL_H / 2 - 0.05 for z in BATTENS):
        out.append("a batten runs into the panel's rim")
    return out


if __name__ == "__main__":
    YT.run(sys.modules[__name__], HERE)
