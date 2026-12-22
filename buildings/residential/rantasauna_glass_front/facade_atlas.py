# SPDX-License-Identifier: GPL-3.0-or-later

"""The sizes, openings and colours of rantasauna_glass_front, and its atlas.

    python3 facade_atlas.py export      # writes every map into ./export

build.py imports the same numbers. The layout and the painters are
scripts/log_cabin.py's: one 1024 trim sheet at 64 px/m, bands that wrap in U
for the walls (the plinth and smooth logs, V their height from the ground),
the decking, the roof's edges with their gutter, planed timber, the boarded
underside and the sheet roof, and above them a region for each kind of
opening, the round flues, the corner boards and the flat patches. Importing
defines constants only; painting needs scipy and Pillow.
"""

import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "scripts"))
import log_cabin  # noqa: E402

ASSET = "rantasauna_glass_front"

# ------------------------------------------------------- heights, metres
COURSE = 0.21875                 # one log, 14 px
Z_BASE = 0.21625                 # the plinth's top, under the sill log
Z_FLOOR = 0.36                   # rooms, terrace and deck alike, on two 0.18 risers
Z_HEAD = Z_FLOOR + 2.20          # the head of every opening on the lake side
TAN = math.tan(math.radians(7.0))
ROOF_T = 0.15625                 # the roof's thin edge, upright, 10 px
GUTTER = 0.078125                # the street eave's gutter on its upper half, 5 px
Y_F, Y_L = -2.30, 2.30           # the street wall; the lake front
STREET_OUT, LAKE_OUT, SIDE_OUT = 0.30, 0.40, 0.30      # the roof past the walls
Z_STREET_EDGE = 3.10             # its top at the street eave; 3.75 at the lake


def roof_top(y):
    return Z_STREET_EDGE + (y - Y_F + STREET_OUT) * TAN


def under(y):
    """The roof's underside at *y*."""
    return roof_top(y) - ROOF_T


# ----------------------------------------------- the rooms behind the glass
# x from the pane's left seen from outside, z from the floor: (x0, x1, z0, z1,
# soft edge, day colour, its share, night gain)
SAUNA_ROOM = (
    (-1.0, 4.0, 0.60, 3.00, 0.60, (88, 80, 70), 0.55, 1.10),    # the panelled wall
    (0.15, 1.85, 0.98, 1.10, 0.05, (92, 81, 68), 0.60, 1.35),  # the upper bench's edge
    (0.15, 1.85, 0.55, 0.96, 0.06, (40, 38, 36), 0.75, 0.50),   # its shade
    (0.00, 1.95, 0.42, 0.54, 0.05, (88, 78, 65), 0.60, 1.25),  # the lower bench
    (-1.0, 4.0, -0.5, 0.40, 0.10, (40, 39, 37), 0.65, 0.55),
    (1.98, 2.36, -0.5, 0.92, 0.06, (34, 34, 35), 0.85, 0.35),   # the stove
)
LOUNGE = (
    (-1.0, 4.0, 0.70, 3.00, 0.70, (84, 78, 70), 0.50, 1.12),    # the far timber wall
    (1.75, 2.25, 0.10, 2.05, 0.10, (92, 94, 93), 0.45, 0.55),   # the street window
    (-1.0, 4.0, -0.5, 0.28, 0.30, (44, 42, 39), 0.55, 0.75),    # the floor
    (0.15, 1.45, -0.5, 0.74, 0.10, (36, 37, 39), 0.85, 0.42),   # a sofa
    (0.55, 0.85, 1.45, 1.65, 0.14, (98, 92, 80), 0.45, 1.55),    # a lamp
)

RETURN = (                       # the same room from the terrace's side
    (-1.0, 3.0, 0.60, 3.00, 0.70, (84, 78, 70), 0.50, 1.12),
    (-1.0, 3.0, -0.5, 0.28, 0.30, (44, 42, 39), 0.55, 0.75),
    (0.62, 1.60, -0.5, 0.74, 0.10, (36, 37, 39), 0.80, 0.45),
)

# ---------------------------------------------------- openings, metres
# size: width, height, and the casing at the sides, below and above
_C = (0.07, 0.05, 0.07)
OPENINGS = {
    "glass_sauna": dict(kind="glass", size=(2.40, 2.00) + _C, lights=(1,),
                        room=(-0.07, 0.15, SAUNA_ROOM)),
    "glass_lounge": dict(kind="glass", size=(2.60, 2.20, 0.07, 0.0, 0.07), lights=(1, 1),
                         room=(-0.07, 0.0, LOUNGE)),
    "glass_return": dict(kind="glass", size=(1.36, 2.20, 0.07, 0.0, 0.07), lights=(0.42, 0.94),
                         leaf=1, room=(-0.07, 0.0, RETURN)),
    "door_terrace": dict(kind="entrance", size=(0.90, 2.13, 0.07, 0.0, 0.07), leaf=(0.0, 0.90),
                         slot=(0.17, 0.33, 0.45, 1.92), handle="right"),
    "win_tall": dict(kind="glass", size=(0.80, 2.00) + _C, lights=(1,)),
    "win_strip": dict(kind="glass", size=(1.40, 0.50) + _C, lights=(1,)),
}
FLUE_R = 0.125                   # the two round flues

SHEET = log_cabin.Sheet(
    ASSET, base=Z_BASE, wall_h=under(Y_L) + 0.12, course=COURSE, profile="smooth",
    log_t=0.21875, slope=(Y_L - Y_F + STREET_OUT + LAKE_OUT) * math.sqrt(1.0 + TAN * TAN),
    roof_t=ROOF_T, roof_ppm=32.0, ceiling=1.20, deck=1.20, openings=OPENINGS,
    stack=(math.pi * FLUE_R, 1.35, "steel"), ends_top=under(Y_L) + 0.12,
    variants=log_cabin.GLASS_FRONT,
    fixed={log_cabin.DECK: (150, 130, 106), log_cabin.CONCRETE: (128, 127, 123)},
    plinth=True, gutter=GUTTER, plank=0.16, corner=0.14, merge=1)

if __name__ == "__main__":
    log_cabin.run(SHEET, HERE)
