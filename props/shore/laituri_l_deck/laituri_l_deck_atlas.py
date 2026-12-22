# SPDX-License-Identifier: GPL-3.0-or-later

"""laituri_l_deck: the L-shaped deck dock's dimensions, atlas and textures.

The numbers build.py builds from and the pixels they are painted into live
here together. Write the textures, from the repository root, before the
Blender build reads them:

    python3 props/shore/laituri_l_deck/laituri_l_deck_atlas.py export

Build frame: metres, Z up, the shore line y = 0, the water toward +Y.
"""

import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
SCRIPTS = os.path.normpath(os.path.join(HERE, "..", "..", "..", "scripts"))
if SCRIPTS not in sys.path:
    sys.path.insert(0, SCRIPTS)
import atlas  # noqa: E402
import laituri as KIT  # noqa: E402
import yard_timber as YT  # noqa: E402

ASSET = "laituri_l_deck"

# ================================================================ geometry
WALK = 1.00                    # the walkway's half width
X1 = 3.40                      # the head runs from -WALK to here
Y_HEAD, LENGTH = 5.60, 8.80
JOINT = 0.010                  # the open joint between walkway and head
Z_DECK, DECK_T = 0.15, 0.028
PILE_R, FOOT = 0.075, -1.85
GRAB = 0.90                    # the pile beside the ladder, over the deck
FRAME = (0.195, 0.045)
LIP = 0.050
UNDER = Z_DECK - DECK_T + 0.004
PILES = [(-0.90, 5.72, UNDER), (0.90, 5.72, UNDER), (3.29, 5.72, Z_DECK + GRAB),
         (-0.90, 8.68, UNDER), (3.29, 8.68, UNDER)]
JOISTS = ((0.0,), (0.05, 1.15, 2.25))
# the bench: three boards on a closed box, along the head's far side
SEAT_X, SEAT_Y = (2.80, 3.20), (6.50, 8.30)
SEAT_Z, SEAT_T = Z_DECK + 0.45, 0.045
SEAT_W, SEAT_GAP = 0.128, 0.008
SEAT_LIP = 0.03                # the seat's overhang over the box
# the ladder on the head's landward edge, in the lee of the walkway
LADDER_X, LADDER_W, RAIL_R, RAIL_D = 2.62, 0.44, 0.020, 0.085
CURL, LADDER_FOOT = 0.16, -1.25
TREADS = (-0.10, -0.37, -0.64, -0.91, -1.18)

SEAT = 9
D = KIT.Dock(
    -WALK, X1, LENGTH, Z_DECK, DECK_T, boards=80, gap=0.006, frame=FRAME, lip=LIP,
    pile_r=PILE_R, foot=FOOT, steel=True, ladder=True, piles=PILES,
    strips={"seat": (SEAT_W, SEAT_T, SEAT)},
    rects={"bench": (SEAT_Y[1] - SEAT_Y[0], SEAT_X[1] - SEAT_X[0]),
           "bench_side": (SEAT_Y[1] - SEAT_Y[0], SEAT_Z - Z_DECK)},
    patches=("end_seat",))
SHEET = D.sheet
m = SHEET.m

# ================================================================== atlas
SURFACE = {**KIT.surface(), KIT.PILE: (0.55, 0.0), SEAT: (0.82, 0.0)}
CLEAN = (KIT.DARK, KIT.STEEL)
VARIANTS = {
    # oiled softwood gone a little pale; and grey-stained boards
    "light_brown": {KIT.DECK: (146, 121, 93), KIT.WORN: (160, 144, 122), KIT.FRAME: (126, 101, 75),
                    KIT.FRAME_FAR: (120, 96, 72), SEAT: (150, 122, 92)},
    "grey": {KIT.DECK: (124, 123, 119), KIT.WORN: (142, 140, 135), KIT.FRAME: (100, 99, 95),
             KIT.FRAME_FAR: (96, 95, 91), SEAT: (118, 117, 113)},
}
DEFAULT_VARIANT = "light_brown"
FIXED = {KIT.DARK: (36, 34, 32), KIT.CAP: (58, 60, 62), KIT.PILE: (74, 77, 79),
         KIT.STEEL: (158, 161, 162)}


def path(x, y):
    """Where people walk: out along the walkway, then over the head to the
    ladder and the bench."""
    on = atlas.smoothstep(4.8, 6.2, y)
    walk = np.exp(-(x / 0.42) ** 2)
    head = np.exp(-((x - 1.4) / 1.5) ** 2) * np.exp(-((y - 6.7) / 1.1) ** 2)
    return (1.0 - on) * walk + on * head


def paint(ss=atlas.SS):
    c = atlas.Canvas(SHEET.size, ss, SHEET.ppm)
    D.paint(c, screws=(-0.93, 0.0, 0.93, 1.15, 2.25, 3.33), seed=43, tone=0.13)
    x, y, w, h = SHEET.rects["bench"]
    YT.boards(c, (x, y, w, h), SEAT, SEAT_W, SEAT_GAP, seed=51, gap_mid=KIT.DARK, tone=0.08)
    # the box: three boards laid level over a dark foot, the seat's edge on top
    x, y, w, h = SHEET.rects["bench_side"]
    c.paint(x, x + w, y, y + h, mid=KIT.DARK, shade=1.0, ao=0.6, height=0.0)
    for k in range(3):
        a = 0.02 + 0.130 * k
        YT.board(c, x, x + w, y + m(a), y + m(a + 0.122), SEAT, h=0.006, axes="y",
                 shade=0.88 + 0.04 * (k % 2), seed=55 + k)
    c.paint(x, x + w, y + h - m(SEAT_T), y + h, mid=SEAT, shade=0.97, ao=1.0)
    atlas.paint_patches(c, SHEET.patches, {"end_seat": (SEAT, 0.85, 0.95)})
    w = D.weather(c, path, wear=0.30)
    x, y, rw, h = SHEET.rects["bench"]
    w.add("F", x, x + rw, y, y + h, lambda Y, X, nz: 0.12 * (0.5 + 0.5 * nz("big")), (SEAT,))
    c.pad()
    return c


def check_layout():
    out = D.problems([(-WALK, WALK, 0.0, Y_HEAD), (-WALK, X1, Y_HEAD, LENGTH)])
    if RAIL_D - RAIL_R < 0.04:
        out.append("the ladder stands under 40 mm off the deck")
    if LADDER_X + LADDER_W / 2 + 0.15 > PILES[2][0] - PILE_R:
        out.append("the ladder crowds the grab post")
    if SEAT_X[1] + 0.1 > X1 or SEAT_Y[1] + 0.1 > LENGTH:
        out.append("the bench leaves no margin at the deck's edge")
    return out


if __name__ == "__main__":
    YT.run(sys.modules[__name__], HERE)
