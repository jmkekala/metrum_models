# SPDX-License-Identifier: GPL-3.0-or-later

"""The sizes, openings and colours of rantasauna_hewn_log, and its atlas.

    python3 facade_atlas.py export      # writes every map into ./export

build.py imports the same numbers. The layout and the painters are
scripts/log_cabin.py's: one 1024 trim sheet at 64 px/m, bands that wrap in U
for the walls (stones and hewn logs, V their height from the ground), the
porch floor, the roof's edge, the boarded undersides and the roof sheet, and
a region for each kind of opening, the stack, the log ends and the stones
above them. Importing defines constants only; painting needs scipy and Pillow.
"""

import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "scripts"))
import log_cabin  # noqa: E402

ASSET = "rantasauna_hewn_log"

# ------------------------------------------------------- heights, metres
COURSE = 0.1875                  # one log, 12 px
Z_BASE = 0.25                    # the stone base's top, under the sill log
Z_WALL = Z_BASE + 12 * COURSE    # 2.50: the side walls' top, twelve whole logs
Z_FLOOR = 0.30                   # room and porch alike, on two 0.15 risers
TAN = math.tan(math.radians(27.0))
ROOF_T = 0.171875                # the roof's edge, upright, 11 px
HALF = 1.80                      # the gable's half span
EAVE = 0.40                      # past the walls, at eaves and gables
PORCH = 1.60                     # the porch's depth
Z_TIE = Z_WALL - COURSE          # the underside of the tie logs round it

# ---------------------------------------------------- openings, metres
# size: width, height, and the casing at the sides, below and above
OPENINGS = {
    "door": dict(kind="door", size=(0.80, 2.00, 0.10, 0.0, 0.10), handle="left"),
    "window": dict(kind="window", size=(0.60, 0.60, 0.10, 0.07, 0.10), rows=2, cols=2),
}
STACK_W = 0.45

SHEET = log_cabin.Sheet(
    ASSET, base=Z_BASE, wall_h=Z_WALL + HALF * TAN + 0.12, course=COURSE, profile="hewn",
    slope=(HALF + EAVE) * math.sqrt(1.0 + TAN * TAN), roof_t=ROOF_T, ceiling=PORCH, deck=PORCH,
    openings=OPENINGS, stack=(STACK_W, 1.10, "render"),
    ends_top=Z_WALL + 0.12, variants=log_cabin.HEWN)

if __name__ == "__main__":
    log_cabin.run(SHEET, HERE)
