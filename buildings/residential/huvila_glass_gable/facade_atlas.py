# SPDX-License-Identifier: GPL-3.0-or-later

"""The sizes, openings and colours of huvila_glass_gable, and its atlas.

    python3 facade_atlas.py export      # writes every map into ./export

build.py imports the same numbers. The layout and the painters are
scripts/log_cabin.py's: one 1024 trim sheet at 64 px/m, bands that wrap in U
for the walls (the plinth and smooth logs, V their height from the ground),
the decking, the roof's edges with their gutter, planed timber, the boarded
undersides and the sheet roof, and above them a region for each kind of
opening, the two halves of the glass gable, the flue, the corner boards and
the step. Importing defines constants only; painting needs scipy and Pillow.
"""

import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "scripts"))
import log_cabin  # noqa: E402

ASSET = "huvila_glass_gable"

# ------------------------------------------------------- heights, metres
COURSE = 0.21875                 # one log, 14 px
Z_BASE = 0.21625                 # the plinth's top, under the sill log
Z_WALL = Z_BASE + 13 * COURSE    # 3.06: the eave walls' top, thirteen whole logs
Z_FLOOR = 0.36                   # room and deck alike, on two 0.18 risers
Z_HEAD = Z_FLOOR + 2.10          # the head of every opening but the glass gable
TAN = math.tan(math.radians(26.0))
ROOF_T = 0.25                    # the roof's edge, upright, 16 px
GUTTER = 0.09375                 # the gutter on its upper half, 6 px
HALF = 4.20                      # the gable's half span
EAVE = 0.60

# the glass gable: tall panes under one log that runs through as a transom,
# raked ones over it up to the rafters
GLASS_W = 6.60
Z_GLASS = Z_BASE + 11 * COURSE   # 2.62: the low panes' head, the transom's foot
Z_TRANSOM = Z_GLASS + COURSE     # 2.84: the raked panes' sill
RAFTER = 0.30                    # wall between them and the roof's underside


def under(x):
    """The roof's underside at *x* from the ridge."""
    return Z_WALL + (HALF - abs(x)) * TAN


_EDGE, _MID = (under(x) - RAFTER - Z_TRANSOM for x in (GLASS_W / 2.0, 0.0))

# ------------------------------------------------- the room behind the glass
# x from the lake's left, z from the floor: (x0, x1, z0, z1, soft edge, day
# colour, its share, night gain), for both halves of the glass gable
GREAT_ROOM = (
    (-1.0, 7.6, 0.70, 2.70, 0.70, (84, 78, 70), 0.50, 1.15),    # the far timber wall
    (-1.0, 7.6, 2.70, 5.00, 0.90, (90, 81, 70), 0.50, 1.10),    # the boarded ceiling
    (0.45, 1.05, 0.10, 2.10, 0.12, (92, 94, 93), 0.45, 0.60),   # tall side windows
    (5.75, 6.15, 0.10, 2.10, 0.12, (90, 92, 91), 0.42, 0.60),
    (-1.0, 7.6, -0.5, 0.30, 0.35, (44, 41, 38), 0.55, 0.75),    # the floor
    (3.75, 4.75, -0.5, 5.50, 0.10, (40, 41, 42), 0.80, 0.50),   # the fireplace and its flue
    (4.02, 4.48, 0.45, 0.85, 0.08, (30, 29, 28), 0.70, 2.00),
    (1.25, 3.05, -0.5, 0.74, 0.12, (36, 37, 39), 0.85, 0.42),   # a sofa, a table
    (5.05, 6.35, -0.5, 0.76, 0.10, (46, 41, 36), 0.80, 0.45),
    (5.45, 5.95, 1.55, 1.75, 0.10, (100, 94, 82), 0.45, 1.55),   # the lamp over it
    (1.95, 2.35, 1.95, 2.15, 0.16, (98, 92, 80), 0.40, 1.60),
)

# ---------------------------------------------------- openings, metres
# size: width, height, and the casing at the sides, below and above
BAYS = (1, 1, 1, 1, 1, 1)
DOOR_BAY = 3                     # from the lake's left: just past the middle
LEAF_W = GLASS_W / len(BAYS)
_C = (0.07, 0.05, 0.07)
OPENINGS = {
    "glass_low": dict(kind="glass", size=(GLASS_W, Z_GLASS - Z_FLOOR, 0.0, 0.0, 0.0), lights=BAYS,
                      leaf=DOOR_BAY, room=(0.0, 0.0, GREAT_ROOM)),
    "glass_high": dict(kind="glass", size=(GLASS_W, _MID, 0.0, 0.0, 0.0), lights=BAYS,
                       rake=(_EDGE, _MID, _EDGE), room=(0.0, Z_TRANSOM - Z_FLOOR, GREAT_ROOM)),
    "door_street": dict(kind="entrance", size=(1.53, 2.10, 0.07, 0.0, 0.07), leaf=(0.0, 1.0),
                        light=(1.0, 1.53), handle="right"),
    "win_street": dict(kind="glass", size=(1.60, 1.20) + _C, lights=(2.3, 1)),
    "win_tall_a": dict(kind="glass", size=(0.80, 2.00) + _C, lights=(1,)),
    "win_tall_b": dict(kind="glass", size=(0.80, 2.00) + _C, lights=(1,)),
}
FLUE = 0.50                      # the steel flue, square

SHEET = log_cabin.Sheet(
    ASSET, base=Z_BASE, wall_h=Z_WALL + 0.12, course=COURSE, profile="smooth", log_t=0.21875,
    slope=(HALF + EAVE) * math.sqrt(1.0 + TAN * TAN), roof_t=ROOF_T, roof_ppm=32.0,
    ceiling=1.20, deck=1.00, openings=OPENINGS, stack=(FLUE, 1.30, "steel"),
    ends_top=Z_WALL + 0.12, variants=log_cabin.GLASS_FRONT,
    fixed={log_cabin.DECK: (150, 130, 106), log_cabin.CONCRETE: (128, 127, 123)},
    plinth=True, gutter=GUTTER, plank=0.16, corner=0.14, merge=1)

if __name__ == "__main__":
    log_cabin.run(SHEET, HERE)
