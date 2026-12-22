# SPDX-License-Identifier: GPL-3.0-or-later

"""laituri_t_head: the T-shaped dock's dimensions, atlas and textures.

The numbers build.py builds from and the pixels they are painted into live
here together. Write the textures, from the repository root, before the
Blender build reads them:

    python3 props/shore/laituri_t_head/laituri_t_head_atlas.py export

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

ASSET = "laituri_t_head"

# ================================================================ geometry
WALK, HEAD = 0.60, 1.50        # half widths
Y_HEAD = 4.90                  # the head's landward edge
LENGTH, REACH = 7.10, 7.20     # the deck's end, and the ladder's outer edge
JOINT = 0.012                  # the open joint between walkway and head
Z_DECK, DECK_T = 0.15, 0.028
PILE_R, FOOT = 0.050, -1.85
RISE = 0.30                    # the pipes over the deck
PILES = [(s * 1.43, y) for y in (5.00, 7.02) for s in (-1, 1)]
FRAME = (0.148, 0.048)
LIP = 0.020
D = KIT.Dock(
    -HEAD, HEAD, LENGTH, Z_DECK, DECK_T, boards=64, gap=0.008, frame=FRAME, lip=LIP,
    pile_r=PILE_R, foot=FOOT, steel=True, ladder=True,
    piles=[(x, y, Z_DECK + RISE) for x, y in PILES])
SHEET = D.sheet
# the ladder on the lake edge: hoops 0.9 m over the deck, 1 m into the water
LADDER_X, LADDER_W, RAIL_R = 0.55, 0.44, 0.020
RAIL_D = REACH - LENGTH - RAIL_R
HOOP, LADDER_FOOT = 0.90, -1.25
TREADS = (-0.10, -0.37, -0.64, -0.91, -1.18)

# ================================================================== atlas
SURFACE = KIT.surface(steel_piles=True)
CLEAN = (KIT.DARK, KIT.STEEL)
VARIANTS = {
    # brown pressure-treated timber; and the same left to go grey
    "brown_treated": {KIT.DECK: (114, 94, 71), KIT.WORN: (134, 119, 98),
                      KIT.FRAME: (96, 78, 57), KIT.FRAME_FAR: (88, 71, 52)},
    "silvered": {KIT.DECK: (139, 136, 128), KIT.WORN: (156, 152, 144), KIT.FRAME: (116, 111, 102),
                 KIT.FRAME_FAR: (106, 101, 93)},
}
DEFAULT_VARIANT = "brown_treated"
FIXED = {KIT.DARK: (36, 33, 30), KIT.CAP: (40, 41, 42), KIT.PILE: (134, 138, 139),
         KIT.STEEL: (158, 161, 162)}


def path(x, y):
    """Where people walk: out along the walkway, then to the ladder, and
    about the middle of the head."""
    s = 0.26 + 0.55 * atlas.smoothstep(4.6, 5.8, y)
    c = LADDER_X * 0.6 * atlas.smoothstep(4.8, 6.6, y)
    return np.exp(-((x - c) / s) ** 2)


def paint(ss=atlas.SS):
    c = atlas.Canvas(SHEET.size, ss, SHEET.ppm)
    D.paint(c, screws=(-1.44, -0.55, 0.0, 0.55, 1.44), seed=37, tone=0.18)
    D.weather(c, path, wear=0.40)
    c.pad()
    return c


def check_layout():
    out = D.problems([(-WALK, WALK, 0.0, Y_HEAD), (-HEAD, HEAD, Y_HEAD, LENGTH)])
    if RAIL_D - RAIL_R < 0.04:
        out.append("the ladder stands under 40 mm off the deck")
    if LADDER_X + LADDER_W / 2 > HEAD - 0.2:
        out.append("the ladder meets the corner pile")
    return out


if __name__ == "__main__":
    YT.run(sys.modules[__name__], HERE)
