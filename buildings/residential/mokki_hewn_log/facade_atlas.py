# SPDX-License-Identifier: GPL-3.0-or-later

"""The sizes, openings and colours of mokki_hewn_log, and its atlas.

    python3 facade_atlas.py export      # writes every map into ./export

build.py imports the same numbers. The layout and the painters are
scripts/log_cabin.py's: one 1024 trim sheet at 64 px/m, bands that wrap in U
for the walls (stones and hewn logs, V their height from the ground), the
porch floor, the roof's edge, the boarded undersides and the roof sheet, and
a region for each kind of opening, the chimney, the log ends and the stones
above them. Importing defines constants only; painting needs scipy and Pillow.
"""

import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "scripts"))
import log_cabin  # noqa: E402

ASSET = "mokki_hewn_log"

# ------------------------------------------------------- heights, metres
COURSE = 0.1875                  # one log, 12 px
Z_BASE = 0.41                    # the stone base's top, under the sill log
Z_WALL = Z_BASE + 12 * COURSE    # 2.66: the eave walls' top, twelve whole logs
Z_FLOOR = 0.36                   # room and veranda alike, on two 0.18 risers
Z_HEAD = 2.26                    # the windows' heads
TAN = math.tan(math.radians(25.0))
ROOF_T = 0.171875                # the roof's edge, upright, 11 px
HALF = 3.80                      # the gable's half span, veranda included
EAVE = 0.50
PORCH = 1.80                     # the veranda's depth
Z_CEIL = Z_WALL - COURSE         # its ceiling, the plate log's underside

# ---------------------------------------------------- openings, metres
# size: width, height, and the casing at the sides, below and above
OPENINGS = {
    "door_street": dict(kind="door", size=(0.90, 2.00, 0.10, 0.0, 0.10), handle="left",
                        glass=(0.28, 0.62, 1.38, 1.72, 2, 2)),
    "door_lake": dict(kind="door", size=(0.90, 2.00, 0.10, 0.0, 0.10), handle="right",
                      glass=(0.17, 0.73, 0.98, 1.80, 2, 2)),
    "win_lake": dict(kind="window", size=(1.80, 1.10, 0.10, 0.07, 0.10), lights=3),
    "win_lake_e": dict(kind="window", size=(1.00, 1.10, 0.10, 0.07, 0.10), lights=2),
    "win_street": dict(kind="window", size=(1.20, 1.00, 0.10, 0.07, 0.10), lights=2, rows=2),
    "win_small": dict(kind="window", size=(0.60, 0.60, 0.10, 0.07, 0.10), rows=2, cols=2),
    "win_gable": dict(kind="window", size=(1.00, 1.00, 0.10, 0.07, 0.10), lights=2, rows=2),
}
CORBEL = (0.05, 0.16)            # the chimney's head: out, high
STACK_W = 0.70

SHEET = log_cabin.Sheet(
    ASSET, base=Z_BASE, wall_h=Z_WALL + HALF * TAN + 0.12, course=COURSE, profile="hewn",
    slope=(HALF + EAVE) * math.sqrt(1.0 + TAN * TAN), roof_t=ROOF_T, ceiling=PORCH, deck=PORCH,
    openings=OPENINGS, stack=(STACK_W + 2 * CORBEL[0], 1.50, "brick"),
    ends_top=Z_WALL + 0.12, variants=log_cabin.HEWN)

if __name__ == "__main__":
    log_cabin.run(SHEET, HERE)
