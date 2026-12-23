# SPDX-License-Identifier: GPL-3.0-or-later

"""postilaatikkorivi_kahdeksan: the mailbox row's dimensions, atlas and textures.

The numbers build.py builds from and the pixels they are painted into live
here together. Write the textures, from the repository root, before the
Blender build reads them:

    python3 props/street_furniture/postilaatikkorivi_kahdeksan/postilaatikkorivi_atlas.py export

Build frame: metres, Z up, the row along X, the boxes' fronts toward -Y, the
origin on the ground at the middle of the posts' outline.

The row is painted as it stands: the regions "fronts", "lids" and "backs" are
the whole row seen from its front, along its lids' slope and from behind, the
gaps between the boxes dark. Every tier samples them by position, whether its
boxes are eight solids or one.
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

ASSET = "postilaatikkorivi_kahdeksan"

# ================================================================ geometry
BOXES, PITCH, BOX_W = 8, 0.34, 0.32
ROW = BOXES * PITCH - (PITCH - BOX_W)          # 2.70, box edge to box edge
LENGTH = 2.80                                  # over the end posts
POST, POST_Z = 0.045, 1.30                     # square tube
POST_X = (-(LENGTH - POST) / 2, 0.0, (LENGTH - POST) / 2)
RAIL, RAIL_Y, RAIL_Z = 0.030, -0.003, (0.93, 1.17)
# a box's section, (y, z): back, front, the lid's lip standing over the front
Y_BACK, Y_FRONT, Y_LIP = -0.0245, -0.2265, -0.2425
Z_FOOT, Z_LIP, Z_EDGE, Z_TOP = 0.86, 1.185, 1.215, 1.28
SLOPE = math.hypot(Y_BACK - Y_LIP, Z_TOP - Z_EDGE)

# ================================================================== atlas
ID_BOX = 10                                    # ID_BOX + i is box i's paint
ID_ZINC, ID_GAP, ID_PLATE, ID_LOCK = 1, 2, 3, 4
IDS = tuple(range(ID_BOX, ID_BOX + BOXES))
SURFACE = {ID_ZINC: (0.52, 0.0), ID_GAP: (0.90, 0.0), ID_PLATE: (0.60, 0.0),
           ID_LOCK: (0.38, 0.8), **{i: (0.50, 0.0) for i in IDS}}
FIXED = {ID_ZINC: (142, 145, 144), ID_GAP: (30, 31, 32), ID_PLATE: (176, 174, 164),
         ID_LOCK: (150, 150, 146)}
_DARK, _MID, _GREEN, _PALE = (62, 65, 68), (84, 87, 89), (64, 84, 70), (182, 180, 170)
_MIXED = (_DARK, _GREEN, _DARK, _MID, _PALE, _DARK, _GREEN, _DARK)
_GREY = (_DARK, _DARK, _MID, _DARK, _DARK, _MID, _DARK, _DARK)
VARIANTS = {"mixed": dict(zip(IDS, _MIXED)), "grey": dict(zip(IDS, _GREY))}
DEFAULT_VARIANT = "mixed"
NO_PLATE = (3, 6)                              # two households never put one up

PPM = 128.0
SHEET = YT.Sheet(strips={"post": (POST, POST, ID_ZINC), "rail": (RAIL, RAIL, ID_ZINC)},
                 rects={"fronts": (ROW, Z_EDGE - Z_FOOT), "lids": (ROW, SLOPE),
                        "backs": (ROW, Z_TOP - Z_FOOT),
                        **{"side%d" % i: (Y_BACK - Y_LIP, Z_TOP - Z_FOOT) for i in range(BOXES)}},
                 patches=("metal", "under"), size=512, ppm=PPM)
m = SHEET.m


def box_x(i):
    """Box *i*'s left edge, the first at the -X end."""
    return -ROW / 2 + i * PITCH


def _boxes(c, name, h, detail):
    """One of the row's three views: the dark gaps, then each box's face in
    its own paint, slightly rounded at its edges."""
    x0, y0, _, _ = SHEET.rects[name]
    c.paint(x0 - 2, x0 + m(ROW) + 2, y0 - 2, y0 + m(h) + 2, mid=ID_GAP, shade=1.0, ao=0.5,
            height=-0.004)
    for i in range(BOXES):
        a, b = x0 + m(i * PITCH), x0 + m(i * PITCH + BOX_W)
        lo, hi = (a - 2 if i == 0 else a), (b + 2 if i == BOXES - 1 else b)
        tone = 0.97 + 0.06 * atlas.hash_unit(i, 5)
        c.paint(lo, hi, y0 - 2, y0 + m(h) + 2, mid=ID_BOX + i, shade=tone, ao=1.0, height=0.0)
        c.bevel(a, b, y0 - 2, y0 + m(h) + 2, 0.0, 0.8, base=-0.003, axes="x")
        detail(i, a, b, y0)


def _front(c):
    def detail(i, a, b, y0):
        lip = y0 + m(Z_LIP - Z_FOOT)
        mid = (a + b) / 2
        # the shade the lip throws whatever the sun does, and the lip's edge
        c.mul(a, b, lip - 2.2, lip, 0.74, ao=0.55)
        c.bevel(a, b, lip, y0 + m(Z_EDGE - Z_FOOT) + 2, 0.003, 0.8, axes="xy")
        # a pressed panel round the front, the lock, the name plate
        p0, p1, q0, q1 = a + m(0.022), b - m(0.022), y0 + m(0.028), lip - m(0.030)
        for r in ((p0, p1, q0, q0 + 1.0), (p0, p1, q1 - 1.0, q1), (p0, p0 + 1.0, q0, q1),
                  (p1 - 1.0, p1, q0, q1)):
            c.lift(*r, -0.0022)
            c.mul(*r, 0.86)
        ly = y0 + m(0.105)
        c.disc(mid, ly, m(0.017), shade=0.86)
        c.disc(mid, ly, m(0.0125), mid=ID_LOCK, shade=1.0, height=0.004)
        c.paint(mid - 0.3, mid + 0.3, ly - 0.9, ly + 0.9, shade=0.45)
        if i not in NO_PLATE:
            w, h, py = m(0.075), m(0.020), y0 + m(0.205)
            c.paint(mid - w - 0.7, mid + w + 0.7, py - h - 0.7, py + h + 0.7, shade=0.70)
            c.paint(mid - w, mid + w, py - h, py + h, mid=ID_PLATE, shade=1.0, height=0.0015)
    _boxes(c, "fronts", Z_EDGE - Z_FOOT, detail)


def _lids(c):
    def detail(i, a, b, y0):
        # turned-down edges, and the hinge's knuckles at the back
        c.bevel(a, b, y0 - 2, y0 + m(SLOPE) + 2, 0.002, 1.2, axes="x")
        c.mul(a, b, y0 + m(SLOPE - 0.022), y0 + m(SLOPE - 0.014), 0.72, ao=0.7)
        c.lift(a, b, y0 + m(SLOPE - 0.022), y0 + m(SLOPE - 0.014), -0.003)
    _boxes(c, "lids", SLOPE, detail)


def _backs(c):
    def detail(i, a, b, y0):
        for u in (0.25, 0.75):                 # the bolts through the rails
            for z in RAIL_Z:
                c.disc(a + u * (b - a), y0 + m(z - 0.028 - Z_FOOT), 0.9, mid=ID_ZINC, height=0.003)
    _boxes(c, "backs", Z_TOP - Z_FOOT, detail)


def _side(c, i):
    x, y, w, h = SHEET.rects["side%d" % i]
    c.paint(x - 2, x + w + 2, y - 2, y + h + 2, mid=ID_BOX + i, shade=0.98, ao=1.0, height=0.0)
    # the lid's turned-down edge, parallel to the slope; u runs from the lip to the back
    sy, sx, Y, X = c.field(x - 2, x + w + 2, y - 2, y + h + 2)
    top = y + m(Z_EDGE - Z_FOOT) + (X - x) * (Z_TOP - Z_EDGE) / (Y_BACK - Y_LIP)
    d = top - Y
    c.height[sy, sx] = np.where(d < m(0.030), 0.003, 0.0).astype(np.float32)
    line = (d >= m(0.030)) & (d < m(0.030) + 1.1)
    c.shade[sy, sx] *= np.where(line, 0.68, 1.0).astype(np.float32)
    c.ao[sy, sx] = np.where(line, 0.7, 1.0).astype(np.float32)


def paint(ss=atlas.SS):
    c = atlas.Canvas(SHEET.size, ss, SHEET.ppm)
    n = c.size
    for k, name in enumerate(SHEET.strips):
        y0, h = SHEET.rows[name]
        c.paint(0, n, y0, y0 + h, mid=ID_ZINC, shade=1.0, ao=1.0)
        sl = c.sl(0, n, y0, y0 + h)
        c.shade[sl] *= (1.0 + 0.05 * atlas.noise(c, 31 + k, 2.2, 2.2)[sl]).astype(np.float32)
        for a, b in SHEET.faces(name):         # rounded arrises
            c.bevel(0, n, a, b, 0.0, 0.8, base=-0.002, axes="y")
    _front(c)
    _lids(c)
    _backs(c)
    for i in range(BOXES):
        _side(c, i)
    atlas.paint_patches(c, SHEET.patches, {"metal": (ID_ZINC, 0.9, 1.0), "under": (ID_GAP, 1.3, 0.6)})
    painted = np.isin(c.mid, IDS)
    c.shade[painted] *= (1.0 + 0.025 * atlas.noise(c, 41, 5.0))[painted]

    w = weathering.Weather(c, clean=(ID_GAP,))
    w.grime(0.05)
    x, y, rw, rh = SHEET.rects["lids"]         # what lies up: sun, dust, leaf stain
    w.add("F", x - 2, x + rw + 2, y - 2, y + rh + 2, lambda Y, X, nz: 0.10 + 0.16 * nz("big"), IDS)
    w.add("D", x - 2, x + rw + 2, y - 2, y + rh + 2, lambda Y, X, nz: 0.05 + 0.18 * nz("blotch")
          * nz("speck") + 0.10 * atlas.smoothstep(y + rh * 0.55, y + rh, Y), IDS)
    x, y, rw, rh = SHEET.rects["fronts"]
    lip = y + m(Z_LIP - Z_FOOT)
    w.runs(x, x + rw, y, lip, IDS + (ID_PLATE,), 0.26, m(0.14))
    w.add("D", x, x + rw, y - 2, y + rh, lambda Y, X, nz: 0.16 * np.exp(-np.maximum(Y - y, 0.0) / m(0.05))
          * (0.4 + 0.6 * nz("blotch")), IDS)
    w.fade(IDS, 0.07, 0.02)
    # some boxes have hung there longer: chalkier paint, a little rust at the
    # foot's seam and under the lip
    for i in range(BOXES):
        old = float(atlas.hash_unit(i, 23))
        a, b = x + m(i * PITCH), x + m(i * PITCH + BOX_W)
        for name in ("fronts", "lids"):
            _, ry, _, h = SHEET.rects[name]
            w.add("F", a, b, ry, ry + h, 0.14 * old, IDS)
        w.add("R", a, b, y - 2, lip, lambda Y, X, nz, o=old: o * atlas.smoothstep(0.55, 0.95, nz("blotch"))
              * (0.55 * np.exp(-np.maximum(Y - y, 0.0) / m(0.016)) + 0.30 * nz("speck")), IDS)
    for name in SHEET.strips:
        y0, h = SHEET.rows[name]
        w.add("D", 0, n, y0, y0 + h, lambda Y, X, nz: 0.08 + 0.10 * nz("blotch"), (ID_ZINC,))
    c.pad()
    return c


def check_layout():
    out = SHEET.problems()
    if abs(POST_X[2] + POST / 2 - LENGTH / 2) > 1e-9 or ROW > LENGTH:
        out.append("the boxes run past the posts")
    if not (Y_LIP < Y_FRONT < Y_BACK < RAIL_Y - RAIL / 2):
        out.append("the boxes stand in the rails")
    if not Z_FOOT < RAIL_Z[0] < RAIL_Z[1] < Z_TOP < POST_Z:
        out.append("the heights are out of order")
    return out


if __name__ == "__main__":
    YT.run(sys.modules[__name__], HERE)
