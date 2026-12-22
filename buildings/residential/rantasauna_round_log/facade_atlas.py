# SPDX-License-Identifier: GPL-3.0-or-later

"""The sizes, openings and colours of rantasauna_round_log, and its atlas.

    python3 facade_atlas.py export      # writes every map into ./export

build.py imports the same numbers. The layout and the painters are
scripts/log_cabin.py's: one 1024 trim sheet at 64 px/m, bands that wrap in U
for the walls (the plinth and round logs, V their height from the ground),
the decking, the gables' boards, the eaves with their gutter, planed timber,
the boarded undersides and the felt roof, and a region for each kind of
opening, the stack and the log ends above them. Importing defines constants
only; painting needs scipy and Pillow.
"""

import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "scripts"))
import log_cabin  # noqa: E402

ASSET = "rantasauna_round_log"

# ------------------------------------------------------- heights, metres
COURSE = 0.1875                  # one log, 12 px
Z_BASE = 0.2225                  # the plinth's top, under the sill log
Z_WALL = Z_BASE + 13 * COURSE    # 2.66: the side walls' top, thirteen whole logs
Z_FLOOR = 0.36                   # room and porch alike, on two 0.18 risers
Z_HEAD = Z_FLOOR + 2.00          # every opening's head, 2.36
TAN = math.tan(math.radians(20.0))
ROOF_T = 0.1875                  # the roof's edge, upright, 12 px
GUTTER = 0.09375                 # the gutter on its upper half, 6 px
HALF = 2.60                      # the gable's half span
EAVE = 0.50                      # past the walls, at eaves and gables
PORCH = 1.80                     # the porch's depth
Z_TIE = Z_WALL - COURSE          # the underside of the tie logs round it

# ---------------------------------------------------- openings, metres
# size: width, height, and the casing at the sides, below and above
OPENINGS = {
    "door_main": dict(kind="door", size=(0.90, 2.00, 0.10, 0.0, 0.10), handle="right",
                      glass=(0.17, 0.73, 1.02, 1.82, 1, 1)),
    "door_side": dict(kind="door", size=(0.80, 2.00, 0.10, 0.0, 0.10), handle="left"),
    "win_porch": dict(kind="window", size=(0.90, 1.00, 0.10, 0.07, 0.10)),
    "win_small": dict(kind="window", size=(0.60, 0.60, 0.10, 0.07, 0.10)),
}
STACK = (0.50, 0.90)             # the stack across the ridge and along it

SHEET = log_cabin.Sheet(
    ASSET, base=Z_BASE, wall_h=Z_WALL + HALF * TAN + 0.12, course=COURSE, profile="round",
    log_t=0.1875, slope=(HALF + EAVE) * math.sqrt(1.0 + TAN * TAN), roof_t=ROOF_T,
    ceiling=PORCH, deck=PORCH, openings=OPENINGS, stack=(STACK[1], 1.25, "brick"),
    ends_top=Z_WALL + 0.12, variants=log_cabin.ROUND, fixed=log_cabin.ROUND_FIXED,
    plinth=True, felt=True, gutter=GUTTER, plank=0.125)

if __name__ == "__main__":
    log_cabin.run(SHEET, HERE)
