# SPDX-License-Identifier: GPL-3.0-or-later

"""hiekkalaatikko: the sandbox's dimensions, atlas and textures.

The numbers build.py builds from and the pixels they are painted into live
here together. Write the textures, from the repository root, before the
Blender build reads them:

    python3 props/yard/hiekkalaatikko/hiekkalaatikko_atlas.py export

Build frame: metres, Z up, the origin on the ground at the box's middle, the
lid leaning on its +X side.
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

ASSET = "hiekkalaatikko"

# ================================================================ geometry
R = 0.90                       # half the ledge's outside
LEDGE_W, LEDGE_T = 0.15, 0.028
LIP = 0.02                     # the ledge over the box's side
Z_TOP = 0.28
R_IN = R - LEDGE_W
SAND = 0.200                   # the sand's level at the frame, on average

LID_L = 1.70                   # along Y
SLAT_W, SLAT_T, SLAT_GAP, SLATS = 0.115, 0.022, 0.016, 6
LID_D = SLATS * SLAT_W + (SLATS - 1) * SLAT_GAP
BATTEN_W, BATTEN_T, BATTEN_Y = 0.07, 0.034, 0.60
LEAN = math.radians(42.0)      # the lid's slope; its weight stays outside the box

BUCKET_R0, BUCKET_R1, BUCKET_H = 0.062, 0.088, 0.17
BUCKET_AT = (0.36, -0.33)
CAKE_AT = (0.10, -0.46)


def sand_z(x, y):
    """The sand's surface: heaped behind the middle, dug out beside the
    bucket, uneven along the frame."""
    def hill(cx, cy, s):
        return math.exp(-((x - cx) ** 2 + (y - cy) ** 2) / (2 * s * s))
    return (SAND + 0.092 * hill(-0.20, 0.22, 0.27) - 0.050 * hill(0.22, -0.18, 0.24)
            + 0.030 * hill(0.45, 0.45, 0.2) + 0.012 * math.sin(5.1 * x + 1.0) * math.cos(4.3 * y))


# ================================================================== atlas
ID_BOX, ID_LEDGE, ID_LID, ID_SAND, ID_DARK, ID_WORN = 1, 2, 3, 4, 5, 6
ID_BUCKET, ID_SPADE, ID_SHAFT, ID_INNER = 7, 8, 9, 10
CLEAN = (ID_DARK, ID_BUCKET, ID_SPADE)
SURFACE = {ID_BOX: (0.78, 0.0), ID_LEDGE: (0.82, 0.0), ID_LID: (0.84, 0.0),
           ID_SAND: (0.96, 0.0), ID_DARK: (0.95, 0.0), ID_WORN: (0.88, 0.0),
           ID_BUCKET: (0.42, 0.0), ID_SPADE: (0.45, 0.0), ID_SHAFT: (0.75, 0.0),
           ID_INNER: (0.90, 0.0)}
VARIANTS = {
    "red": {ID_BOX: (126, 54, 44), ID_LEDGE: (138, 112, 84), ID_LID: (126, 54, 44),
            ID_WORN: (150, 134, 114)},
    "brown": {ID_BOX: (92, 64, 47), ID_LEDGE: (124, 94, 66), ID_LID: (92, 64, 47),
              ID_WORN: (140, 126, 108)},
}
DEFAULT_VARIANT = "red"
FIXED = {ID_SAND: (174, 159, 134), ID_DARK: (44, 40, 36), ID_BUCKET: (64, 92, 116),
         ID_SPADE: (166, 126, 58), ID_SHAFT: (158, 130, 96), ID_INNER: (112, 98, 80)}

SHEET = YT.Sheet(
    strips={"slat": (SLAT_W, SLAT_T, ID_LID), "batten": (BATTEN_W, BATTEN_T, ID_LID),
            "shaft": (0.05, 0.0, ID_SHAFT)},
    rects={"sand": (2 * R_IN, 2 * R_IN), "side_a": (2 * (R - LIP), Z_TOP - LEDGE_T),
           "side_b": (2 * (R - LIP), Z_TOP - LEDGE_T),
           "ledge_a": (2 * R, LEDGE_W + LEDGE_T), "ledge_b": (2 * R, LEDGE_W + LEDGE_T),
           "inner": (2 * R_IN, 0.16), "lid": (LID_L, LID_D), "bucket": (0.55, BUCKET_H + 0.02)},
    patches=("end", "dark", "bucket_in", "spade", "cake", "shaft_end"))
m = SHEET.m


def paint(ss=atlas.SS):
    c = atlas.Canvas(SHEET.size, ss, SHEET.ppm)
    YT.strips(c, SHEET)
    for k, name in enumerate(("side_a", "side_b")):
        x, y, w, h = SHEET.rects[name]
        c.paint(x, x + w, y, y + h, mid=ID_DARK, shade=1.0, ao=0.6, height=-0.01)
        for j, (z0, z1) in enumerate(((0.004, 0.122), (0.130, Z_TOP - LEDGE_T))):
            YT.board(c, x, x + w, y + m(z0), y + m(z1), ID_BOX, h=0.004, axes="y",
                     shade=0.95 + 0.07 * ((j + k) % 2), seed=21 + 5 * k + j)
        for u in (0.045, 2 * (R - LIP) - 0.045):         # nailed to the corner posts
            for z in (0.035, 0.095, 0.165, 0.225):
                c.disc(x + m(u), y + m(z), m(0.006), shade=0.6)
    for k, name in enumerate(("ledge_a", "ledge_b")):
        # the outer edge below, the top above it, mitred at both ends
        x, y, w, h = SHEET.rects[name]
        e = m(LEDGE_T)
        YT.board(c, x, x + w, y, y + e, ID_LEDGE, h=0.002, axes="y", shade=0.92, seed=31 + k)
        YT.boards(c, (x, y + e, w, h - e), ID_LEDGE, LEDGE_W, 0.0, seed=41 + 9 * k, tone=0.1)
        sy, sx, Y, X = c.field(x, x + w, y + e, y + h)
        d = np.minimum(X - x, x + w - X) - (Y - y - e)
        c.shade[sy, sx] *= np.where(np.abs(d) < 0.35, 0.62, 1.0).astype(np.float32)
        YT.wear(c, x, x + w, y, y + h, (ID_LEDGE,), ID_WORN, amount=0.55, seed=911 + k)
    x, y, w, h = SHEET.rects["inner"]
    YT.boards(c, (x, y, w, h), ID_INNER, 0.16, 0.0, seed=51)
    c.ao[c.sl(x, x + w, y, y + h * 0.5)] *= 0.8
    x, y, w, h = SHEET.rects["lid"]
    YT.boards(c, (x, y, w, h), ID_LID, SLAT_W, SLAT_GAP, seed=61, gap_mid=ID_DARK,
              gap_depth=0.002, gap_ao=0.9,
              screws=(LID_L / 2 - BATTEN_Y, LID_L / 2 + BATTEN_Y))
    a, b = SHEET.faces("slat")[0]
    YT.wear(c, 0, c.size, a, b, (ID_LID,), ID_WORN, amount=0.3, seed=921, edge=0.02)
    sand(c)
    x, y, w, h = SHEET.rects["bucket"]
    c.paint(x, x + w, y, y + h, mid=ID_BUCKET, shade=1.0, ao=1.0)
    c.paint(x, x + w, y + h - m(0.035), y + h, shade=1.12)
    c.paint(x, x + w, y + h - m(0.050), y + h - m(0.035), shade=0.8)
    atlas.paint_patches(c, SHEET.patches, {
        "end": (ID_LID, 0.8, 0.9), "dark": (ID_DARK, 1.0, 0.6),
        "bucket_in": (ID_BUCKET, 0.55, 0.6), "spade": (ID_SPADE, 1.0, 1.0),
        "cake": (ID_SAND, 0.92, 0.95), "shaft_end": (ID_SHAFT, 0.9, 1.0)})
    weather(c)
    c.pad()
    return c


def sand(c):
    """Raked and trodden sand: damp where it is dug, small prints."""
    x, y, w, h = SHEET.rects["sand"]
    sy, sx, Y, X = c.field(x, x + w, y, y + h)
    fine = atlas.noise(c, 71, 0.35, 0.35)[sy, sx]
    lumps = atlas.noise(c, 73, 1.6, 1.6)[sy, sx]
    big = atlas.noise(c, 75, 14.0, 14.0)[sy, sx]
    u, v = (X - x) / c.ppm - R_IN, (Y - y) / c.ppm - R_IN
    damp = np.exp(-((u - 0.22) ** 2 + (v + 0.18) ** 2) / (2 * 0.22 ** 2))
    c.mid[sy, sx] = ID_SAND
    c.shade[sy, sx] = (1.0 + 0.035 * fine + 0.018 * lumps + 0.03 * big - 0.20 * damp
                       ).astype(np.float32)
    c.height[sy, sx] = (0.0028 * lumps + 0.0012 * fine).astype(np.float32)
    # darker where it lies against the boards
    rim = np.minimum(np.minimum(X - x, x + w - X), np.minimum(Y - y, y + h - Y))
    c.ao[sy, sx] = (0.75 + 0.25 * np.clip(rim / m(0.05), 0.0, 1.0)).astype(np.float32)


def weather(c):
    """Rain, feet and sand: soil splash on the sides, the ledge bleached and
    dusty, the lid's upper face faded."""
    w = weathering.Weather(c, clean=(ID_DARK, ID_BUCKET, ID_SPADE, ID_SAND))
    w.grime(0.03)
    for name in ("side_a", "side_b"):
        x, y, rw, h = SHEET.rects[name]
        w.splash(x, x + rw, y, y + h, (ID_BOX,), amount=0.30, fall=0.08, specks=0.22,
                 speck_fall=0.12)
        w.add("G", x, x + rw, y, y + h, lambda Y, X, nz: 0.12 * np.exp(-(Y - y) / m(0.05))
              * nz("blotch"), (ID_BOX,))
        w.add("F", x, x + rw, y, y + h, lambda Y, X, nz: 0.10 * nz("big"), (ID_BOX,))
    for name in ("ledge_a", "ledge_b"):
        x, y, rw, h = SHEET.rects[name]
        w.add("F", x, x + rw, y, y + h, lambda Y, X, nz: 0.10 * (0.5 + 0.5 * nz("big")),
              (ID_LEDGE,))
        w.add("D", x, x + rw, y, y + h, lambda Y, X, nz: 0.10 * nz("blotch"),
              (ID_LEDGE, ID_WORN))
    x, y, rw, h = SHEET.rects["lid"]
    w.add("F", x, x + rw, y, y + h, lambda Y, X, nz: 0.13 * (0.5 + 0.5 * nz("big")), (ID_LID,))
    w.add("D", x, x + rw, y, y + h, lambda Y, X, nz: 0.05 * (0.4 + 0.6 * nz("blotch")), (ID_LID,))
    YT.weather_strips(w, SHEET, names=("slat", "batten"), sun=0.13, dirt=0.05)
    return w


def check_layout():
    out = SHEET.problems()
    steps = [-R_IN + 2 * R_IN * k / 12.0 for k in range(13)]
    top = max(sand_z(x, y) for x in steps for y in steps)
    if top > Z_TOP + 0.02:
        out.append("the sand rises %.3f m over the ledge" % (top - Z_TOP))
    if max(sand_z(s * R_IN, y) for s in (-1, 1) for y in steps) > Z_TOP - 0.05:
        out.append("the sand spills over the ledge")
    if LID_D * math.sin(LEAN) > 2 * Z_TOP:
        out.append("the lid would tip into the box")
    return out


if __name__ == "__main__":
    YT.run(sys.modules[__name__], HERE)
