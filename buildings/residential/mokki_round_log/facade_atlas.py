# SPDX-License-Identifier: GPL-3.0-or-later

"""The sizes, openings and colours of mokki_round_log, and its atlas.

    python3 facade_atlas.py export      # writes every map into ./export

build.py imports the same numbers. The layout and the painters are
scripts/log_cabin.py's: one 1024 trim sheet at 64 px/m, bands that wrap in U
for the walls (the plinth and round logs, V their height from the ground),
the decking, the gables' boards, the eaves with their gutter, planed timber,
the boarded undersides and the felt roof, and a region for each kind of
opening, the chimney, the log ends and the step above them. Importing defines
constants only; painting needs scipy and Pillow.
"""

import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "scripts"))
import log_cabin  # noqa: E402

ASSET = "mokki_round_log"

# ------------------------------------------------------- heights, metres
COURSE = 0.1875                  # one log, 12 px
Z_BASE = 0.335                   # the plinth's top, under the sill log
Z_WALL = Z_BASE + 14 * COURSE    # 2.96: the eave walls' top, fourteen whole logs
Z_FLOOR = 0.36                   # room, porch and deck alike, on two 0.18 risers
Z_HEAD = Z_FLOOR + 2.10          # every opening's head, 2.46
TAN = math.tan(math.radians(20.0))
ROOF_T = 0.1875                  # the roof's edge, upright, 12 px
GUTTER = 0.09375                 # the gutter on its upper half, 6 px
HALF = 4.60                      # the gable's half span, porch included
EAVE = 0.60
PORCH = 2.20                     # the porch's depth
Z_CEIL = Z_WALL - COURSE         # its ceiling, the plate log's underside

# ---------------------------------------------------- openings, metres
# size: width, height, and the casing at the sides, below and above
OPENINGS = {
    "door_street": dict(kind="door", size=(0.90, 2.10, 0.10, 0.0, 0.10), handle="left",
                        glass=(0.24, 0.40, 0.55, 1.88, 1, 1)),
    "door_lake": dict(kind="door", size=(0.90, 2.10, 0.10, 0.0, 0.10), handle="right",
                      glass=(0.15, 0.75, 0.42, 1.94, 1, 1)),
    "win_lake": dict(kind="window", size=(2.60, 1.40, 0.10, 0.07, 0.10), lights=(1, 2.4, 1)),
    "win_wide": dict(kind="window", size=(1.40, 1.20, 0.10, 0.07, 0.10), lights=(2.1, 1)),
    "win_square": dict(kind="window", size=(1.20, 1.20, 0.10, 0.07, 0.10), lights=(1.9, 1)),
}
STACK = (0.90, 0.60)             # the chimney along the ridge and across it

SHEET = log_cabin.Sheet(
    ASSET, base=Z_BASE, wall_h=Z_WALL + HALF * TAN + 0.12, course=COURSE, profile="round",
    log_t=0.1875, slope=(HALF + EAVE) * math.sqrt(1.0 + TAN * TAN), roof_t=ROOF_T,
    ceiling=PORCH / 2.0, deck=PORCH / 2.0, openings=OPENINGS, stack=(STACK[0], 1.45, "brick"),
    ends_top=Z_WALL + 0.12, variants=log_cabin.ROUND, fixed=log_cabin.ROUND_FIXED,
    plinth=True, felt=True, gutter=GUTTER, plank=0.125)

if __name__ == "__main__":
    log_cabin.run(SHEET, HERE)
