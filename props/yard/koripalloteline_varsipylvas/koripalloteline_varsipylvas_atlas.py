# SPDX-License-Identifier: GPL-3.0-or-later

"""koripalloteline_varsipylvas: the schoolyard basketball hoop's dimensions,
atlas and textures.

The numbers build.py builds from and the pixels they are painted into live
here together. Write the textures, from the repository root, before the
Blender build reads them:

    python3 props/yard/koripalloteline_varsipylvas/koripalloteline_varsipylvas_atlas.py export

Build frame: metres, Z up, the backboard's face on the plane y = 0 looking
toward -Y, the post behind it, x = 0 the middle.
"""

import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
SCRIPTS = os.path.normpath(os.path.join(HERE, "..", "..", "..", "scripts"))
if SCRIPTS not in sys.path:
    sys.path.insert(0, SCRIPTS)
import atlas  # noqa: E402
import weathering  # noqa: E402
import yard_timber as YT  # noqa: E402

ASSET = "koripalloteline_varsipylvas"

# ================================================================ geometry
BOARD_X, BOARD_Z, BOARD_T = 0.90, (2.90, 3.95), 0.030
RING_Z, RING_IN, RING_GAP = 3.05, 0.225, 0.15   # rim's top, inner radius, to the board
RING_R = 0.011                                  # the bar it is bent from
RING_OUT = RING_IN + 2 * RING_R
RING_Y = -(RING_GAP + RING_IN)

POST_Y, POST_R, POST_Z = 1.30, 0.075, 3.42
ARM_Z, ARM_R = 3.00, 0.045
BRACE_Z, BRACE_Y, BRACE_R = 2.10, 0.35, 0.032   # on the post; where it meets the arm
STAY_Z, STAY_TO, STAY_R = 3.34, (0.62, 3.76), 0.021
PLATE, PLATE_T = 0.42, 0.022
GUSSET, GUSSET_Z, GUSSET_T = 0.095, 0.20, 0.012
FRAME = 0.040                                   # the tubes behind the board
FRAME_X, FRAME_Z = 0.62, (3.00, 3.76)

LINE = 0.05
TARGET = (0.59, 0.45)                           # over the ring, outside its lines

# ================================================================== atlas
ID_STEEL, ID_BOARD, ID_LINE, ID_RING, ID_BOLT = 1, 2, 3, 4, 5
SURFACE = {ID_STEEL: (0.55, 0.0), ID_BOARD: (0.52, 0.0), ID_LINE: (0.55, 0.0),
           ID_RING: (0.58, 0.0), ID_BOLT: (0.50, 0.0)}
VARIANTS = {"galvanised": {ID_STEEL: (138, 141, 139)}, "green": {ID_STEEL: (52, 74, 62)}}
DEFAULT_VARIANT = "galvanised"
FIXED = {ID_BOARD: (204, 204, 196), ID_LINE: (66, 68, 70), ID_RING: (160, 74, 48),
         ID_BOLT: (118, 120, 118)}

BOARD = (2 * BOARD_X, BOARD_Z[1] - BOARD_Z[0])
SHEET = YT.Sheet(
    # the ring's strip lies between the frame's, which LOD0 alone shows, and
    # the patches: beside the post or the board its red showed on them at mip 3
    strips={"post": (0.44, 0.0, ID_STEEL), "tube": (0.20, 0.0, ID_STEEL),
            "bar": (FRAME, FRAME, ID_STEEL), "ring": (0.08, 0.0, ID_RING)},
    rects={"board": BOARD, "board_rear": BOARD, "plate": (PLATE, PLATE)},
    patches=("metal", "edge"))
m = SHEET.m


def board(c):
    x, y, w, h = SHEET.rects["board"]
    c.paint(x, x + w, y, y + h, mid=ID_BOARD, shade=1.0, ao=1.0)
    sy, sx, Y, X = c.field(x, x + w, y, y + h)
    px, pz = (X - x) / c.ppm - BOARD_X, (Y - y) / c.ppm + BOARD_Z[0]
    edge = np.minimum(BOARD_X - np.abs(px), np.minimum(pz - BOARD_Z[0], BOARD_Z[1] - pz))
    line = edge < LINE
    tx, tz = TARGET[0] / 2 - np.abs(px), np.minimum(pz - RING_Z, RING_Z + TARGET[1] - pz)
    d = np.minimum(tx, tz)
    line |= (d >= 0) & (d < LINE)
    c.mid[sy, sx][line] = ID_LINE
    # where the ball lands the face is dulled a little
    hit = np.exp(-((px / 0.34) ** 2 + ((pz - 3.33) / 0.26) ** 2))
    c.shade[sy, sx] *= (1.0 - 0.07 * hit * (0.6 + 0.4 * atlas.noise(c, 5, 5.0)[sy, sx])
                        ).astype(np.float32)
    for bx in (-FRAME_X, FRAME_X):
        for bz in FRAME_Z:
            near = np.hypot(px - bx, pz - bz) < 0.015
            c.mid[sy, sx][near] = ID_BOLT
            c.height[sy, sx][near] = 0.004


def board_rear(c):
    """The back with its steel frame, which solids cover on LOD0."""
    x, y, w, h = SHEET.rects["board_rear"]
    c.paint(x, x + w, y, y + h, mid=ID_BOARD, shade=0.86, ao=1.0)
    sy, sx, Y, X = c.field(x, x + w, y, y + h)
    px, pz = (X - x) / c.ppm - BOARD_X, (Y - y) / c.ppm + BOARD_Z[0]
    f = FRAME / 2
    ox = np.abs(np.abs(px) - FRAME_X)
    oz = np.minimum(np.abs(pz - FRAME_Z[0]), np.abs(pz - FRAME_Z[1]))
    up = np.where((pz > FRAME_Z[0] - f) & (pz < FRAME_Z[1] + f), ox, 9.0)
    along = np.where(np.abs(px) < FRAME_X + f, oz, 9.0)
    d = np.minimum(up, along)
    c.ao[sy, sx][d < f + 0.02] = 0.75
    hit = d < f
    c.mid[sy, sx][hit] = ID_STEEL
    c.shade[sy, sx][hit] = 1.0
    c.ao[sy, sx][hit] = 1.0
    c.height[sy, sx][hit] = 0.012


def plate(c):
    x, y, w, h = SHEET.rects["plate"]
    c.paint(x, x + w, y, y + h, mid=ID_STEEL, shade=0.95, ao=1.0)
    sy, sx, Y, X = c.field(x, x + w, y, y + h)
    px, py = (X - x) / c.ppm - PLATE / 2, (Y - y) / c.ppm - PLATE / 2
    c.ao[sy, sx][np.hypot(px, py) < POST_R + 0.03] = 0.7
    near = np.hypot(np.abs(px) - 0.155, np.abs(py) - 0.155) < 0.020
    c.mid[sy, sx][near] = ID_BOLT
    c.height[sy, sx][near] = 0.012


def paint(ss=atlas.SS):
    c = atlas.Canvas(SHEET.size, ss, SHEET.ppm)
    for k, name in enumerate(SHEET.strips):
        y0, h = SHEET.rows[name]
        c.paint(0, c.size, y0, y0 + h, mid=SHEET.strips[name][2], shade=1.0, ao=1.0)
        sl = c.sl(0, c.size, y0, y0 + h)
        c.shade[sl] *= (1.0 + 0.035 * atlas.noise(c, 21 + k, 2.0, 2.0)[sl]).astype(np.float32)
    board(c)
    board_rear(c)
    plate(c)
    atlas.paint_patches(c, SHEET.patches, {
        "metal": (ID_STEEL, 0.9, 1.0), "edge": (ID_BOARD, 0.8, 1.0)})
    weather(c)
    c.pad()
    return c


def weather(c):
    """Out all year: dirt and a trace of rust on the steel, splash at the
    post's foot (its strip starts at the ground), the ring's paint knocked
    dull, faint runs under the board's top edge."""
    w = weathering.Weather(c, clean=(ID_BOLT,))
    w.grime(0.02)
    n = c.size
    for name in ("post", "tube", "bar"):
        y0, h = SHEET.rows[name]
        w.add("D", 0, n, y0, y0 + h, lambda Y, X, nz: 0.06 * (0.4 + 0.6 * nz("blotch")),
              (ID_STEEL,))
        w.add("R", 0, n, y0, y0 + h, lambda Y, X, nz: 0.08 * np.clip(nz("blotch") - 0.6, 0, 1),
              (ID_STEEL,))
    y0, h = SHEET.rows["post"]
    w.add("D", 0, m(0.5), y0, y0 + h, lambda Y, X, nz: 0.22 * np.clip(1 - X / m(0.5), 0, 1)
          * (0.5 + 0.5 * nz("blotch")), (ID_STEEL,))
    y0, h = SHEET.rows["ring"]
    w.add("R", 0, n, y0, y0 + h, lambda Y, X, nz: 0.18 * np.clip(nz("blotch") - 0.4, 0, 1),
          (ID_RING,))
    for name, amount in (("board", 0.05), ("board_rear", 0.10)):
        x, y, pw, ph = SHEET.rects[name]
        w.add("D", x, x + pw, y, y + ph, lambda Y, X, nz, a=amount: a * (0.3 + 0.7 * nz("blotch")),
              (ID_BOARD, ID_LINE, ID_STEEL))
    x, y, pw, ph = SHEET.rects["plate"]
    w.add("D", x, x + pw, y, y + ph, lambda Y, X, nz: 0.20 * (0.5 + 0.5 * nz("blotch")),
          (ID_STEEL,))
    return w


def check_layout():
    out = SHEET.problems()
    if TARGET[1] + RING_Z + LINE > BOARD_Z[1] or 2 * STAY_TO[0] > 2 * BOARD_X:
        out.append("the board does not hold its marks or stays")
    if math.hypot(GUSSET + POST_R, 0) > PLATE / 2:
        out.append("the gussets leave the foot plate")
    if BRACE_Z - 0.1 < 2.0:
        out.append("the brace is within a head's reach")
    return out


if __name__ == "__main__":
    YT.run(sys.modules[__name__], HERE)
