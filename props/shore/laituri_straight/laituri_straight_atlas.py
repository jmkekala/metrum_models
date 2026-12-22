# SPDX-License-Identifier: GPL-3.0-or-later

"""laituri_straight: the plank dock's dimensions, atlas and textures.

The numbers build.py builds from and the pixels they are painted into live
here together. Write the textures, from the repository root, before the
Blender build reads them:

    python3 props/shore/laituri_straight/laituri_straight_atlas.py export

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

ASSET = "laituri_straight"

# ================================================================ geometry
HALF, LENGTH = 0.60, 7.00
Z_DECK, DECK_T = 0.15, 0.045
PILE_R, FOOT = 0.065, -1.85
PILE_X = 0.525                 # outside the stringers, under the boards' ends
PILE_Y = (1.0, 3.0, 5.0, 6.9)
RISE = 0.45                    # the end pair over the deck, to moor a boat to
STRINGER_X = (-0.41, 0.0, 0.41)
FRAME = (0.15, 0.05)
D = KIT.Dock(
    -HALF, HALF, LENGTH, Z_DECK, DECK_T, boards=52, gap=0.010, frame=FRAME,
    lip=HALF - STRINGER_X[-1] - FRAME[1] / 2.0, pile_r=PILE_R, foot=FOOT,
    piles=[(s * PILE_X, y, Z_DECK + RISE if y == PILE_Y[-1] else Z_DECK - DECK_T + 0.006)
           for y in PILE_Y for s in (-1, 1)])
SHEET = D.sheet

# ================================================================== atlas
SURFACE = KIT.surface()
CLEAN = (KIT.DARK,)
VARIANTS = {
    # brown tar stain, thin where people walk; and bare timber gone grey
    "brown": {KIT.DECK: (112, 92, 73), KIT.WORN: (132, 117, 99), KIT.FRAME: (84, 66, 51),
              KIT.FRAME_FAR: (50, 41, 34), KIT.PILE: (92, 77, 62)},
    "silvered": {KIT.DECK: (136, 132, 124), KIT.WORN: (154, 150, 141), KIT.FRAME: (108, 103, 95),
                 KIT.FRAME_FAR: (62, 59, 54), KIT.PILE: (116, 110, 101)},
}
DEFAULT_VARIANT = "brown"
FIXED = {KIT.DARK: (36, 33, 30), KIT.CAP: (60, 60, 60)}


def path(x, y):
    """Where people walk: down the middle, spreading at the lake end."""
    s = 0.26 + 0.12 * atlas.smoothstep(5.4, 6.8, y)
    return np.exp(-(x / s) ** 2)


def paint(ss=atlas.SS):
    c = atlas.Canvas(SHEET.size, ss, SHEET.ppm)
    D.paint(c, screws=STRINGER_X, tone=0.30)
    D.weather(c, path, wear=0.55)
    c.pad()
    return c


def check_layout():
    return D.problems([(-HALF, HALF, 0.0, LENGTH)])


if __name__ == "__main__":
    YT.run(sys.modules[__name__], HERE)
