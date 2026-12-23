# SPDX-License-Identifier: GPL-3.0-or-later

"""kiipeilyteline_tikkaat_seina: the schoolyard climbing frame's dimensions,
atlas and textures.

The numbers build.py builds from and the pixels they are painted into live
here together. Write the textures, from the repository root, before the
Blender build reads them:

    python3 props/yard/kiipeilyteline_tikkaat_seina/kiipeilyteline_tikkaat_seina_atlas.py export

Build frame: metres, Z up, the frame's length along X, the climbing wall's
face toward -Y, the origin on the ground on the frame's centre line.
"""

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

ASSET = "kiipeilyteline_tikkaat_seina"

# ================================================================ geometry
POST_X, POST_Y = (-1.30, 0.80, 2.15), 0.55    # three pairs of posts
POST_R, POST_Z = 0.055, 2.30
SHOE_R, SHOE_Z = 0.036, 0.16                  # the steel shoe a post stands on
RAIL_R, RAIL_Z = 0.024, 2.10                  # along X on both rows
BAR_R = 0.017
OVERHEAD = (-0.95, -0.60, -0.25, 0.10, 0.45)  # the monkey bars, in x
REAR_BARS = (0.55, 1.10, 1.60)                # behind the wall's bay, in z

LADDER_X, LADDER_Z = (-2.20, -1.30), 2.16     # the stringers' foot and top
STRING_W, STRING_T, STRING_Y = 0.095, 0.045, 0.468
RUNGS = (0.36, 0.78, 1.20, 1.62, 2.04)

WALL_X, WALL_Z, WALL_T = (0.848, 2.102), (0.30, 1.95), 0.022
# the holds: x, z, size, turn, colour
HOLDS = ((1.02, 0.55, 0.13, 0.2, "a"), (1.42, 0.48, 0.11, 0.9, "b"), (1.86, 0.62, 0.13, 1.4, "c"),
         (1.20, 0.82, 0.10, 0.5, "c"), (1.62, 0.90, 0.14, 0.1, "a"), (1.98, 0.98, 0.10, 1.1, "b"),
         (1.00, 1.12, 0.12, 1.2, "b"), (1.38, 1.22, 0.12, 0.4, "c"), (1.80, 1.30, 0.12, 0.8, "a"),
         (1.12, 1.52, 0.11, 0.7, "a"), (1.55, 1.60, 0.13, 1.3, "b"), (1.94, 1.68, 0.11, 0.3, "c"))
HOLD_OUT = 0.050
WALL_Y = -0.542                               # its middle: the holds end inside the posts' line

# ================================================================== atlas
ID_POST, ID_STEEL, ID_STRING, ID_WALL, ID_WALL2, ID_CAP = 1, 2, 3, 4, 5, 6
ID_HOLD = {"a": 7, "b": 8, "c": 9}
ID_BOLT = 10
CLEAN = tuple(ID_HOLD.values())
SURFACE = {ID_POST: (0.84, 0.0), ID_STEEL: (0.55, 0.0), ID_STRING: (0.86, 0.0),
           ID_WALL: (0.58, 0.0), ID_WALL2: (0.58, 0.0), ID_CAP: (0.70, 0.0),
           ID_BOLT: (0.50, 0.0)}
SURFACE.update({i: (0.72, 0.0) for i in ID_HOLD.values()})
VARIANTS = {"green": {ID_WALL: (72, 98, 78), ID_WALL2: (122, 138, 98)},
            "blue": {ID_WALL: (62, 86, 106), ID_WALL2: (118, 138, 146)}}
DEFAULT_VARIANT = "green"
FIXED = {ID_POST: (146, 122, 92), ID_STEEL: (138, 141, 139), ID_STRING: (142, 118, 89),
         ID_CAP: (58, 58, 56), ID_BOLT: (112, 114, 112),
         ID_HOLD["a"]: (164, 126, 70), ID_HOLD["b"]: (142, 72, 58), ID_HOLD["c"]: (168, 166, 156)}

WALL = (WALL_X[1] - WALL_X[0], WALL_Z[1] - WALL_Z[0])
SHEET = YT.Sheet(
    strips={"post": (0.34, 0.0, ID_POST), "steel": (0.13, 0.0, ID_STEEL),
            "stringer": (STRING_W, STRING_T, ID_STRING)},
    rects={"wall": WALL, "wall_rear": WALL},
    patches=("end", "cap", "metal", "edge", "hold_a", "hold_b", "hold_c"))
m = SHEET.m


def hold_ring(x, z, size, turn):
    """The hold's four base corners on the wall, metres (x, z)."""
    out = []
    for k, (r, q) in enumerate(((0.72, 0.0), (0.55, 1.25), (0.70, 2.9), (0.48, 4.4))):
        a = turn + q
        out.append((x + size * r * float(np.cos(a)), z + size * r * float(np.sin(a))))
    return out


def inside(px, pz, ring, grow=0.0):
    """Which sample points lie in the counter-clockwise convex *ring*."""
    hit = np.ones(px.shape, bool)
    for (x0, z0), (x1, z1) in zip(ring, ring[1:] + ring[:1]):
        d = np.hypot(x1 - x0, z1 - z0)
        hit &= ((x1 - x0) * (pz - z0) - (z1 - z0) * (px - x0)) / d > -grow
    return hit


def wall(c, name):
    """The laminate wall: a darker field over a paler slope, bolt heads
    where it hangs on the posts and, on the face, a grid of fixing holes and
    the holds themselves, which the solids cover on LOD0."""
    x, y, w, h = SHEET.rects[name]
    sy, sx, Y, X = c.field(x, x + w, y, y + h)
    front = name == "wall"
    u, v = (X - x) / c.ppm, (Y - y) / c.ppm
    px = WALL_X[0] + u if front else WALL_X[1] - u
    pz = WALL_Z[0] + v
    c.paint(x, x + w, y, y + h, mid=ID_WALL, shade=1.0, ao=1.0)
    slope = pz < 0.62 + 0.55 * (px - WALL_X[0])
    c.mid[sy, sx][slope] = ID_WALL2
    gx, gz = (px - 1.475) / 0.2, (pz - 0.425) / 0.2
    off = 0.2 * np.hypot(gx - np.round(gx), gz - np.round(gz))
    c.shade[sy, sx][off < 0.009] = 0.55
    c.height[sy, sx][off < 0.009] = -0.003
    for bx in (WALL_X[0] + 0.06, WALL_X[1] - 0.06):
        for bz in (WALL_Z[0] + 0.12, sum(WALL_Z) / 2, WALL_Z[1] - 0.12):
            hit = np.hypot(px - bx, pz - bz) < 0.016
            c.mid[sy, sx][hit] = ID_BOLT
            c.height[sy, sx][hit] = 0.005
    if front:
        for hx, hz, size, turn, col in HOLDS:
            ring = hold_ring(hx, hz, size, turn)
            near = inside(px, pz, ring, 0.018)
            c.ao[sy, sx][near] = 0.75
            hit = inside(px, pz, ring)
            c.mid[sy, sx][hit] = ID_HOLD[col]
            c.ao[sy, sx][hit] = 1.0
            c.height[sy, sx][hit] = 0.012


def paint(ss=atlas.SS):
    c = atlas.Canvas(SHEET.size, ss, SHEET.ppm)
    YT.strips(c, SHEET, plain=("steel", "post"), knots=0.35)
    # the round posts: turned timber, no arrises; one drying check on the side
    YT.strip(c, SHEET, "post", seed=71, tone=0.0, grain=0.07, knots=0.4, arris=0.0)
    y0, h = SHEET.rows["post"]
    sy, sx, Y, X = c.field(0, c.size, y0, y0 + h)
    line = np.abs(Y - (y0 + 0.62 * h) - 0.7 * np.sin(X / 23.0)) < 0.32
    line &= (X > m(0.5)) & (X < m(1.7))
    c.shade[sy, sx][line] *= 0.62
    c.height[sy, sx][line] = -0.004
    # a post starts at the strip's U = 0: its foot is the steel shoe
    c.paint(0, m(SHOE_Z), y0, y0 + h, mid=ID_STEEL, shade=0.92, ao=1.0, height=0.0)
    y0, h = SHEET.rows["steel"]
    sy, sx, Y, X = c.field(0, c.size, y0, y0 + h)
    c.paint(0, c.size, y0, y0 + h, mid=ID_STEEL, shade=1.0, ao=1.0)
    c.shade[sy, sx] *= (1.0 + 0.035 * atlas.noise(c, 21, 2.0, 2.0)[sy, sx]).astype(np.float32)
    wall(c, "wall")
    wall(c, "wall_rear")
    atlas.paint_patches(c, SHEET.patches, {
        "end": (ID_POST, 0.85, 0.95), "cap": (ID_CAP, 1.0, 1.0), "metal": (ID_STEEL, 0.9, 1.0),
        "edge": (ID_WALL, 0.72, 0.95), "hold_a": (ID_HOLD["a"], 1.0, 1.0),
        "hold_b": (ID_HOLD["b"], 1.0, 1.0), "hold_c": (ID_HOLD["c"], 1.0, 1.0)})
    weather(c)
    c.pad()
    return c


def weather(c):
    """Out all year and climbed on daily: posts greyed a little, a trace of
    dirt on the steel, the wall scuffed. Splash goes on the wall alone, whose
    V is height from the ground."""
    w = weathering.Weather(c, clean=CLEAN)
    w.grime(0.02)
    n = c.size
    y0, h = SHEET.rows["post"]
    w.add("F", 0, n, y0, y0 + h, lambda Y, X, nz: 0.12 * (0.5 + 0.5 * nz("big")), (ID_POST,))
    w.add("D", 0, n, y0, y0 + h, lambda Y, X, nz: 0.07 * (0.4 + 0.6 * nz("blotch")), (ID_POST,))
    y0, h = SHEET.rows["steel"]
    w.add("D", 0, n, y0, y0 + h, lambda Y, X, nz: 0.06 * (0.4 + 0.6 * nz("blotch")), (ID_STEEL,))
    YT.weather_strips(w, SHEET, names=("stringer",), sun=0.12, dirt=0.07)
    for name in ("wall", "wall_rear"):
        x, y, pw, ph = SHEET.rects[name]
        w.add("D", x, x + pw, y, y + ph,
              lambda Y, X, nz, y=y: 0.05 * (0.4 + 0.6 * nz("blotch"))
              + 0.12 * np.clip(1.0 - (Y - y) / m(0.45), 0, 1) * (0.5 + 0.5 * nz("blotch")),
              (ID_WALL, ID_WALL2))
    return w


def check_layout():
    out = SHEET.problems()
    length = POST_X[2] + POST_R - (LADDER_X[0] - STRING_W / 2)
    if not 4.0 <= length <= 5.0:
        out.append("the frame is %.2f m long" % length)
    if STRING_Y + STRING_T / 2 > POST_Y - POST_R + 0.0005:
        out.append("the ladder stands in the posts")
    for x, z, size, _, _ in HOLDS:
        if not (WALL_X[0] + size < x + 0.05 and x - 0.05 < WALL_X[1] - size
                and WALL_Z[0] + size < z < WALL_Z[1] - size):
            out.append("a hold at (%.2f, %.2f) leaves the wall" % (x, z))
    return out


if __name__ == "__main__":
    YT.run(sys.modules[__name__], HERE)
