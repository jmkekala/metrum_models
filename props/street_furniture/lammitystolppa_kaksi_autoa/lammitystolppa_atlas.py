# SPDX-License-Identifier: GPL-3.0-or-later

"""lammitystolppa_kaksi_autoa: the car heating post's dimensions, atlas and
textures.

The numbers build.py builds from and the pixels they are painted into live
here together. Write the textures, from the repository root, before the
Blender build reads them:

    python3 props/street_furniture/lammitystolppa_kaksi_autoa/lammitystolppa_atlas.py export

Build frame: metres, Z up, the box's door toward -Y, the origin on the ground
on the tube's axis.
"""

import math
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

ASSET = "lammitystolppa_kaksi_autoa"

# ================================================================ geometry
TUBE_R, TUBE_TOP = 0.030, 0.850                # runs a little way into the box
COLLAR = ((0.080, 0.0), (0.080, 0.012), (TUBE_R, 0.052))      # (radius, z)
BOX_W, BOX_D = 0.20, 0.21
Z_FOOT, Z_BACK = 0.84, 1.10
# the box's section from the door's foot round its curve and up the lid to the
# back, (y, z); the back runs down from the last point
FACE = ((-0.080, 0.840), (-0.101, 0.880), (-0.105, 0.960), (-0.097, 1.030), (-0.070, 1.066),
        (0.105, 1.100))
RUN = [0.0]                                    # metres along that face
for _a, _b in zip(FACE, FACE[1:]):
    RUN.append(RUN[-1] + math.dist(_a, _b))
S_LID = RUN[4]                                 # the door ends, the lid begins
CHEEK = 0.013                                  # the black sides' edge on the face

# ================================================================== atlas
ID_ZINC, ID_DOOR, ID_BLACK, ID_LOCK, ID_DARK, ID_PLATE = 1, 2, 3, 4, 5, 6
SURFACE = {ID_ZINC: (0.54, 0.0), ID_DOOR: (0.42, 0.0), ID_BLACK: (0.62, 0.0),
           ID_LOCK: (0.35, 0.8), ID_DARK: (0.90, 0.0), ID_PLATE: (0.55, 0.0)}
FIXED = {ID_ZINC: (140, 143, 141), ID_BLACK: (44, 45, 46), ID_LOCK: (158, 156, 148),
         ID_DARK: (22, 22, 23), ID_PLATE: (84, 88, 92)}
VARIANTS = {"aluminium": {ID_DOOR: (158, 161, 162)}, "green": {ID_DOOR: (62, 88, 72)}}
DEFAULT_VARIANT = "aluminium"

PPM = 128.0
SHEET = YT.Sheet(strips={"tube": (TUBE_TOP - COLLAR[2][1], 0.0, ID_ZINC),
                         "collar": (0.075, 0.0, ID_BLACK)},
                 rects={"face": (BOX_W, RUN[-1]), "side": (BOX_D, Z_BACK - Z_FOOT),
                        "back": (BOX_W, Z_BACK - Z_FOOT)},
                 patches=("metal", "dark"), size=256, ppm=PPM)
m = SHEET.m


def paint(ss=atlas.SS):
    c = atlas.Canvas(SHEET.size, ss, SHEET.ppm)
    n = c.size
    y0, h = SHEET.rows["tube"]                 # V is height from the collar's top, U round it
    c.paint(0, n, y0, y0 + h, mid=ID_ZINC, shade=1.0, ao=1.0)
    sl = c.sl(0, n, y0, y0 + h)
    c.shade[sl] *= (1.0 + 0.05 * atlas.noise(c, 31, 2.4, 2.4)[sl]).astype(np.float32)
    c.mul(0, n, y0 + h - m(0.035), y0 + h, 0.78, ao=0.6)     # in the box's shade
    y0, h = SHEET.rows["collar"]
    c.paint(0, n, y0, y0 + h, mid=ID_BLACK, shade=1.0, ao=1.0)
    c.mul(0, n, y0 + h - 1.5, y0 + h, 0.8, ao=0.6)

    # the door and the lid, unrolled; the cheeks' edges stand proud beside them
    x, y, _, _ = SHEET.rects["face"]
    w, hh, lid = m(BOX_W), m(RUN[-1]), m(S_LID)
    c.paint(x - 2, x + w + 2, y - 2, y + hh + 2, mid=ID_BLACK, shade=1.0, ao=1.0, height=0.004)
    e = m(CHEEK)
    c.paint(x + e, x + w - e, y + m(0.012), y + lid, mid=ID_DOOR, shade=1.0, height=0.0)
    sl = c.sl(x + e, x + w - e, y + m(0.012), y + lid)
    c.shade[sl] *= (1.0 + 0.02 * atlas.noise(c, 33, 9.0, 0.4)[sl]).astype(np.float32)
    for r in ((x + e, x + w - e, y + lid - 1.1, y + lid), (x + e, x + w - e, y + m(0.012), y + m(0.012) + 0.7),
              (x + e, x + e + 0.7, y + m(0.012), y + lid), (x + w - e - 0.7, x + w - e, y + m(0.012), y + lid)):
        c.paint(*r, shade=0.55, ao=0.6, height=-0.003)
    lx, ly = x + w - e - m(0.026), y + m(0.055)      # the lock, and its finger grip
    c.disc(lx, ly, m(0.0165), shade=0.72)
    c.disc(lx, ly, m(0.0125), mid=ID_LOCK, shade=1.0, height=0.004)
    c.paint(lx - 0.3, lx + 0.3, ly - 0.9, ly + 0.9, shade=0.4)
    px, py = x + w / 2, y + m(0.172)                 # a blank plate
    c.rounded_rect(px - m(0.036), py - m(0.013), m(0.072), m(0.026), 0.8, mid=ID_PLATE, shade=1.0,
                   height=0.001)

    # a cheek: a raised rim and the hooded cable opening at its foot
    x, y, rw, rh = SHEET.rects["side"]
    c.paint(x - 2, x + rw + 2, y - 2, y + rh + 2, mid=ID_BLACK, shade=1.0, ao=1.0, height=0.0)
    cx = x + m(BOX_D / 2)
    c.rounded_rect(cx - m(0.055), y + m(0.028), m(0.110), m(0.075), 2.0, shade=1.25, height=0.005)
    c.rounded_rect(cx - m(0.040), y + m(0.028), m(0.080), m(0.048), 1.5, mid=ID_DARK, shade=1.0, ao=0.5,
                   height=-0.004)
    for u in (0.040, BOX_D - 0.030):
        c.disc(x + m(u), y + m(0.185), 0.8, mid=ID_LOCK, shade=0.8, height=0.002)

    x, y, rw, rh = SHEET.rects["back"]
    c.paint(x - 2, x + rw + 2, y - 2, y + rh + 2, mid=ID_BLACK, shade=1.0, ao=1.0, height=0.0)
    c.rounded_rect(x + m(0.020), y + m(0.030), m(0.160), m(0.190), 1.5, shade=1.12, height=0.002)
    for u, v in ((0.032, 0.045), (0.168, 0.045), (0.032, 0.205), (0.168, 0.205)):
        c.disc(x + m(u), y + m(v), 0.8, mid=ID_LOCK, shade=0.8, height=0.004)
    atlas.paint_patches(c, SHEET.patches, {"metal": (ID_ZINC, 0.85, 0.8), "dark": (ID_BLACK, 0.7, 0.6)})
    black = c.mid == ID_BLACK
    c.shade[black] *= (1.0 + 0.05 * atlas.noise(c, 41, 4.0))[black]

    w_ = weathering.Weather(c, clean=(ID_DARK,))
    w_.grime(0.06)
    y0, h = SHEET.rows["tube"]                 # splash and a little rust at the ground
    w_.add("D", 0, n, y0, y0 + h, lambda Y, X, nz: 0.42 * np.exp(-(Y - y0) / m(0.10)) * (0.5 + 0.5 * nz("blotch")),
           (ID_ZINC,))
    w_.add("R", 0, n, y0, y0 + h, lambda Y, X, nz: 0.42 * np.exp(-(Y - y0) / m(0.04)) * nz("blotch"), (ID_ZINC,))
    y0, h = SHEET.rows["collar"]
    w_.add("D", 0, n, y0, y0 + h, lambda Y, X, nz: 0.25 + 0.20 * nz("blotch"), (ID_BLACK,))
    x, y, rw, rh = SHEET.rects["face"]
    w_.fade((ID_DOOR, ID_BLACK), 0.10, 0.04)
    w_.add("F", x - 2, x + rw + 2, y + lid, y + rh + 2, 0.12, (ID_BLACK,))
    w_.add("D", x - 2, x + rw + 2, y + lid, y + rh + 2, lambda Y, X, nz: 0.08 + 0.12 * nz("blotch"), (ID_BLACK,))
    w_.runs(x, x + rw, y, y + lid, (ID_DOOR, ID_PLATE), 0.22, m(0.08))
    w_.spot(lx, ly, m(0.028), (ID_DOOR,), 0.20)
    c.pad()
    return c


def check_layout():
    out = SHEET.problems()
    if TUBE_TOP <= Z_FOOT or TUBE_TOP > Z_FOOT + 0.02:
        out.append("the tube does not end just inside the box")
    if min(p[0] for p in FACE) != -BOX_D / 2 or FACE[-1] != (BOX_D / 2, Z_BACK):
        out.append("the box's section leaves its plan")
    return out


if __name__ == "__main__":
    YT.run(sys.modules[__name__], HERE)
