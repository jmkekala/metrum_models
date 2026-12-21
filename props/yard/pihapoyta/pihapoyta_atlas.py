# SPDX-License-Identifier: GPL-3.0-or-later

"""pihapoyta: the picnic table's dimensions, atlas and textures.

The numbers build.py builds from and the pixels they are painted into live
here together. Write the textures, from the repository root, before the
Blender build reads them:

    python3 props/yard/pihapoyta/pihapoyta_atlas.py export

Build frame: metres, Z up, the table's length along X, the origin on the
ground at its middle.
"""

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SCRIPTS = os.path.normpath(os.path.join(HERE, "..", "..", "..", "scripts"))
if SCRIPTS not in sys.path:
    sys.path.insert(0, SCRIPTS)
import atlas  # noqa: E402
import weathering  # noqa: E402
import yard_timber as YT  # noqa: E402

ASSET = "pihapoyta"

# ================================================================ geometry
LX, LY = 0.90, 0.75            # half the length and half the width over the seats
Z_TOP, Z_SEAT = 0.75, 0.45
BOARD_W, BOARD_T = 0.138, 0.040
TOP_N, TOP_GAP = 5, 0.010
TOP_D = TOP_N * BOARD_W + (TOP_N - 1) * TOP_GAP
SEAT_N, SEAT_GAP = 2, 0.010
SEAT_D = SEAT_N * BOARD_W + (SEAT_N - 1) * SEAT_GAP
FRAME_X = 0.62                 # the A-frames' planes
LEG_W, LEG_T = 0.095, 0.045
LEG_TOP_Y, LEG_FOOT_Y = 0.25, 0.60  # a leg's axis under the top and at the ground

# ================================================================== atlas
ID_TOP, ID_LEG, ID_DARK, ID_WORN = 1, 2, 3, 4
CLEAN = (ID_DARK,)
SURFACE = {ID_TOP: (0.80, 0.0), ID_LEG: (0.84, 0.0), ID_DARK: (0.95, 0.0), ID_WORN: (0.90, 0.0)}
VARIANTS = {
    "brown": {ID_TOP: (106, 80, 61), ID_LEG: (88, 66, 51), ID_WORN: (130, 112, 94)},
    "green_treated": {ID_TOP: (132, 125, 98), ID_LEG: (116, 112, 88), ID_WORN: (148, 140, 120)},
}
DEFAULT_VARIANT = "brown"
FIXED = {ID_DARK: (44, 39, 33)}

SHEET = YT.Sheet(
    strips={"top_a": (BOARD_W, BOARD_T, ID_TOP), "top_b": (BOARD_W, BOARD_T, ID_TOP),
            "seat": (BOARD_W, BOARD_T, ID_TOP), "leg": (LEG_W, LEG_T, ID_LEG),
            "bearer": (LEG_W, LEG_T, ID_LEG)},
    rects={"slab_top": (2 * LX, TOP_D), "slab_seat": (2 * LX, SEAT_D)},
    patches=("end", "end_leg", "under"))
m = SHEET.m


def paint(ss=atlas.SS):
    c = atlas.Canvas(SHEET.size, ss, SHEET.ppm)
    YT.strips(c, SHEET, tone=0.10)
    bolts = (LX - FRAME_X, LX + FRAME_X)
    for name, seed in (("slab_top", 31), ("slab_seat", 37)):
        YT.boards(c, SHEET.rects[name], ID_TOP, BOARD_W, TOP_GAP, seed=seed, gap_mid=ID_DARK,
                  gap_depth=0.004, gap_ao=0.8, screws=bolts)
        x, y, w, h = SHEET.rects[name]
        YT.wear(c, x, x + w, y, y + h, (ID_TOP,), ID_WORN, amount=0.28, seed=901)
    for k, name in enumerate(("top_a", "top_b", "seat")):
        a, b = SHEET.faces(name)[0]
        YT.wear(c, 0, c.size, a, b, (ID_TOP,), ID_WORN, amount=0.28, seed=911 + 3 * k)
    atlas.paint_patches(c, SHEET.patches, {
        "end": (ID_TOP, 0.82, 0.95), "end_leg": (ID_LEG, 0.80, 0.9),
        "under": (ID_TOP, 0.70, 0.7)})
    weather(c)
    c.pad()
    return c


def weather(c):
    """Rain and use: the boards' upper faces bleached and a little dirty,
    a green film on the legs."""
    w = weathering.Weather(c, clean=(ID_DARK,))
    w.grime(0.03)
    for name in ("slab_top", "slab_seat"):
        x, y, rw, h = SHEET.rects[name]
        w.add("F", x, x + rw, y, y + h, lambda Y, X, nz: 0.13 * (0.5 + 0.5 * nz("big")),
              (ID_TOP,))
        w.add("D", x, x + rw, y, y + h, lambda Y, X, nz: 0.06 * (0.4 + 0.6 * nz("blotch")),
              (ID_TOP, ID_WORN))
    YT.weather_strips(w, SHEET, sun=0.13, dirt=0.06)
    for name in ("leg", "bearer"):
        y, h = SHEET.rows[name]
        w.add("G", 0, c.size, y, y + h, lambda Y, X, nz: 0.07 * nz("blotch"), (ID_LEG,))
    return w


def check_layout():
    out = SHEET.problems()
    gap = (LY - SEAT_D) - TOP_D / 2
    if gap < 0.08:
        out.append("the seat stands %.3f m from the top's edge" % gap)
    if FRAME_X + LEG_T > LX - 0.1:
        out.append("the frames stand too near the ends")
    return out


if __name__ == "__main__":
    YT.run(sys.modules[__name__], HERE)
