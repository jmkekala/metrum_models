# SPDX-License-Identifier: GPL-3.0-or-later

"""The hook-lift skips of buildings/industrial/: one of scrap metal
(vaihtolava_metalliromu) and one of mixed waste (vaihtolava_sekajate).

    python3 scripts/vaihtolava.py export

paints the family's one atlas and writes it into both pieces' export/ under
each piece's name; each piece's build.py names itself and calls
piece_asset(), which runs inside Blender:

    A = vaihtolava.piece_asset(HERE, "vaihtolava_metalliromu")

A skip is a ribbed steel tub on two skids with rollers, double gates at the
front end and the hook frame at the rear. Its load is a closed, jagged height
field from wall to wall below the rim, and loose pieces lying in it, each a
closed solid from the piece's own list (SCRAP, WASTE). Tub, load and pieces
are one exact union, so nothing is buried; what hangs on the tub stands GAP
clear of it.

    LOD0    all of it
    LOD1    half the height field's grid, the larger pieces, no hinges or lever
    LOD2    a quarter of it, the largest pieces; the gates' bars painted
    LOD3    a plain tub with the coarse load, the hook frame one block

The sheet, 1024 px: the tub's elevations at 80 texels/m, *_f with the ribs
and bars painted for the far tiers at 64; the two loads from above at 128;
and tiles for the loose pieces at 128.

Build frame: metres, x 0 to W across the gates, y 0 (gates) to L, z up.
numpy only at import.
"""

import math
import os
import sys
import types

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import atlas  # noqa: E402
import weathering  # noqa: E402
from merikontti import Pic, rust, scratches, touch_ups  # noqa: E402

FOLDER = os.path.join(HERE, "..", "buildings", "industrial")
PIECES = {"vaihtolava_metalliromu": "scrap", "vaihtolava_sekajate": "waste"}

# ================================================================ geometry
W, L, H = 2.50, 6.10, 1.75                      # over the ribs and the hook frame, to the rim
BODY, BODY_Y = 0.058, (0.090, 5.800)            # the tub's walls: x in from the ribs' faces, y
RIM_Y, RIM_Z = (0.050, 5.840), 1.600            # the rim tube's plan and its foot
IN_X, IN_Y = 0.110, (0.150, 5.740)              # the inside
FLOOR, BEVEL, BEVEL_X = 0.200, 0.440, 0.260     # the tub's floor, its lower corners cut to there
RIBS = [0.62 + 0.972 * k for k in range(6)]     # their middles
RIB_W = 0.080
POCKET, BED = 1.12, 1.02                        # the open tub's floor under the load, the load's own
LOAD_X, LOAD_Y = 0.088, (0.126, 5.764)          # the load's plan, inside the walls' thickness
SKID_X, SKID_W = 0.53, 0.09
ROLLER_R = 0.095
BARS_Z = (0.56, 0.90, 1.24, 1.50)               # the gates' stiffeners
FRAME_X, FRAME_W = 0.40, 0.10                   # the hook frame's uprights either side of the middle
HOOK = (6.005, 1.570)                           # the hook bar, y and z
GAP = 0.002
GRID = {0: (8, 24), 1: (4, 12), 2: (2, 6), 3: (2, 6)}     # each grid's nodes are the one before's
KEEP = {0: 0, 1: 1, 2: 2, 3: 3}                 # a piece is on a tier if its rank is no lower


def load_height(kind, i, j):
    """The load's height at node (i, j) of the finest grid."""
    nx, ny = GRID[0]
    u, v = i / nx, j / ny
    seed = {"scrap": 5, "waste": 9}[kind]
    hill = math.sin(math.pi * min(max(0.10 + 0.80 * u, 0), 1)) ** 1.2
    waves = {"scrap": 0.12 * math.sin(6.3 * v * 1.35 + 0.9) + 0.06 * math.sin(17.0 * v + 2.0),
             "waste": 0.10 * math.sin(6.3 * v * 1.1 + 2.6) + 0.07 * math.sin(14.0 * v + 0.4)}[kind]
    ends = min(1.0, 5.0 * v + 0.35, 5.0 * (1.0 - v) + 0.35)
    jolt = (float(atlas.hash_unit(i, j, seed)) - 0.5) * {"scrap": 0.22, "waste": 0.17}[kind]
    if i % 4 == 0 and j % 4 == 0:               # the coarse tiers' nodes stay near the mean
        jolt *= 0.45
    return 1.38 + (0.31 + waves) * hill * ends + jolt * (0.5 if i in (0, nx) or j in (0, ny) else 1.0)


def load_z(kind, x, y):
    """The finest load's height at a plan point, for a piece to lie on."""
    nx, ny = GRID[0]
    a = min(max((x - LOAD_X) / (W - 2 * LOAD_X), 0.0), 0.9999) * nx
    b = min(max((y - LOAD_Y[0]) / (LOAD_Y[1] - LOAD_Y[0]), 0.0), 0.9999) * ny
    i, j = int(a), int(b)
    fa, fb = a - i, b - j
    q = [load_height(kind, i + s, j + t) for s, t in ((0, 0), (1, 0), (0, 1), (1, 1))]
    return (q[0] * (1 - fa) + q[1] * fa) * (1 - fb) + (q[2] * (1 - fa) + q[3] * fa) * fb


# loose pieces: rank (the last tier that keeps it), form, tile, x, y, lift of
# its middle over the load, yaw, pitch, roll in degrees, and the form's sizes
SCRAP = [
    (3, "pipe", "rust_a", 1.55, 3.55, 0.12, 78, 9, 0, (2.60, 0.085)),
    (3, "sheet", "sheet", 0.78, 1.45, 0.10, 24, 6, 8, (1.05, 0.72, 0.16)),
    (3, "ibeam", "rust_b", 0.95, 4.35, 0.10, 104, -7, 14, (1.90, 0.16, 0.12)),
    (3, "sheet", "rust_c", 1.72, 1.75, 0.13, -38, -10, 12, (1.10, 0.66, -0.20)),
    (2, "sheet", "rust_a", 1.62, 5.05, 0.09, 62, 12, -9, (0.95, 0.70, 0.22)),
    (2, "drum", "blue", 0.62, 2.62, 0.13, 28, 5, 0, (0.78, 0.26)),
    (2, "sheet", "blue", 1.30, 2.55, 0.12, 8, -13, 5, (0.90, 0.60, 0.13)),
    (2, "pipe", "rust_c", 1.10, 0.98, 0.10, 12, 7, 0, (1.45, 0.055)),
    (2, "angle", "rust_b", 1.98, 2.95, 0.10, 84, -11, 30, (1.70, 0.11)),
    (2, "channel", "rust_a", 0.45, 3.70, 0.07, 82, 8, -20, (1.55, 0.14, 0.07)),
    (1, "sheet", "rust_b", 0.60, 5.10, 0.09, -20, -9, 10, (0.72, 0.52, 0.12)),
    (1, "sheet", "sheet", 2.00, 4.20, 0.09, 40, 16, -6, (0.62, 0.42, -0.12)),
    (1, "pipe", "sheet", 1.25, 4.72, 0.13, -28, -12, 0, (1.10, 0.040)),
    (1, "box", "rust_c", 1.95, 0.72, 0.06, 33, 8, 17, (0.42, 0.30, 0.20)),
    (1, "angle", "rust_a", 0.50, 0.95, 0.10, 66, 13, 40, (1.05, 0.08)),
    (1, "wheel", "rust_b", 1.12, 3.10, 0.09, 0, 24, 14, (0.30, 0.12)),
    (1, "box", "blue", 0.98, 5.35, 0.05, 15, -14, 6, (0.50, 0.38, 0.24)),
    (0, "sheet", "rust_c", 0.42, 1.98, 0.07, 75, 18, 5, (0.46, 0.34, 0.10)),
    (0, "sheet", "rust_a", 1.35, 0.52, 0.08, -15, 14, 8, (0.50, 0.32, -0.09)),
    (0, "sheet", "sheet", 1.48, 4.30, 0.10, 100, -20, 12, (0.40, 0.26, 0.08)),
    (0, "angle", "rust_c", 1.60, 2.22, 0.12, -62, 20, 10, (0.80, 0.06)),
    (0, "pipe", "rust_b", 0.88, 2.10, 0.11, 130, 16, 0, (0.70, 0.032)),
    (0, "pipe", "rust_a", 2.06, 5.28, 0.07, 96, -14, 0, (0.62, 0.045)),
    (0, "box", "rust_b", 0.40, 4.52, 0.05, 50, 12, 20, (0.26, 0.20, 0.12)),
    (0, "wheel", "sheet", 1.90, 3.62, 0.08, 40, -20, 25, (0.19, 0.08)),
    (0, "channel", "rust_c", 1.30, 5.42, 0.09, -35, 18, 15, (0.60, 0.09, 0.05)),
    (0, "sheet", "blue", 2.02, 2.35, 0.08, 18, 22, -12, (0.36, 0.30, 0.09)),
    (0, "angle", "sheet", 1.08, 1.86, 0.10, 48, -19, 35, (0.66, 0.05)),
]
WASTE = [
    (3, "box", "card", 0.80, 1.35, 0.12, 24, 10, 9, (0.74, 0.52, 0.34)),
    (3, "pallet", "wood", 1.62, 4.45, 0.13, 72, 14, 9, (1.20, 0.80)),
    (3, "bag", "bag", 1.75, 1.55, 0.08, 35, 0, 0, (0.42, 0.31, 0.24)),
    (3, "sheet", "card", 0.78, 3.90, 0.11, -22, -9, 6, (1.20, 0.80, 0.20)),
    (2, "board", "wood", 1.28, 2.85, 0.14, 64, -9, 12, (2.30, 0.15, 0.045)),
    (2, "bag", "film", 0.62, 2.68, 0.09, 80, 0, 0, (0.40, 0.33, 0.22)),
    (2, "board", "grey", 1.02, 4.98, 0.13, 118, 10, -9, (1.75, 0.20, 0.028)),
    (2, "slab", "wool", 1.86, 2.75, 0.10, 18, 12, -10, (0.95, 0.58, 0.12)),
    (2, "pipe", "plastic", 1.36, 0.88, 0.11, 8, 6, 0, (1.60, 0.055)),
    (2, "bag", "bag", 0.55, 5.18, 0.08, -30, 0, 0, (0.36, 0.30, 0.22)),
    (1, "board", "wood", 1.74, 3.50, 0.12, 98, 12, 20, (1.50, 0.10, 0.045)),
    (1, "box", "card", 1.95, 5.25, 0.07, -16, -12, 14, (0.46, 0.36, 0.26)),
    (1, "slab", "plaster", 0.98, 2.15, 0.09, -34, -13, 7, (0.80, 0.50, 0.035)),
    (1, "bag", "tarp", 1.32, 3.72, 0.07, 10, 0, 0, (0.38, 0.27, 0.16)),
    (1, "board", "grey", 0.46, 1.90, 0.09, 79, 8, -25, (1.30, 0.12, 0.022)),
    (1, "bag", "film", 2.00, 0.75, 0.06, 55, 0, 0, (0.30, 0.25, 0.18)),
    (1, "sheet", "film", 1.42, 5.40, 0.09, 30, 10, -8, (0.72, 0.50, -0.16)),
    (0, "sheet", "card", 0.52, 0.62, 0.08, 40, 14, 6, (0.52, 0.38, 0.12)),
    (0, "board", "wood", 1.12, 1.80, 0.12, 20, 17, 10, (0.86, 0.10, 0.022)),
    (0, "slab", "plaster", 1.55, 2.08, 0.09, 50, 18, -9, (0.42, 0.30, 0.035)),
    (0, "pipe", "plastic", 0.46, 3.30, 0.08, 72, -13, 0, (0.80, 0.040)),
    (0, "box", "wood", 2.04, 3.98, 0.06, 30, 16, 12, (0.34, 0.12, 0.10)),
    (0, "slab", "wool", 0.98, 5.45, 0.09, 74, -14, 16, (0.44, 0.34, 0.10)),
    (0, "board", "grey", 1.82, 2.20, 0.12, 140, -16, 14, (0.78, 0.14, 0.022)),
    (0, "sheet", "sheet", 0.98, 3.30, 0.10, 12, 18, 10, (0.48, 0.34, 0.11)),
    (0, "box", "card", 1.18, 4.48, 0.06, 55, 15, -11, (0.30, 0.24, 0.17)),
    (0, "board", "wood", 1.92, 4.92, 0.10, 58, 20, 0, (0.70, 0.07, 0.045)),
]
LOADS = {"scrap": SCRAP, "waste": WASTE}

# ================================================================== layout
SIZE, NEAR, FAR, FINE = 1024, 80.0, 64.0, 128.0
SURFACE, FIXED, ID = {}, {}, {}
for _i, (_n, _rough, _metal, _col) in enumerate((
        ("paint", 0.55, 0.0, None), ("patch", 0.62, 0.0, None), ("bare", 0.82, 0.0, (92, 62, 46)),
        ("inner", 0.80, 0.0, (98, 74, 60)), ("dark", 0.95, 0.0, (30, 28, 26)), ("rubber", 0.85, 0.0, (44, 44, 45)),
        ("tape", 0.45, 0.0, (178, 142, 60)), ("tape_red", 0.45, 0.0, (128, 48, 40)), ("mark", 0.60, 0.0, (182, 184, 178)),
        ("rust_a", 0.84, 0.0, (98, 71, 57)), ("rust_b", 0.86, 0.0, (80, 58, 48)), ("rust_c", 0.84, 0.0, (116, 86, 65)),
        ("mill", 0.60, 0.4, (88, 88, 88)), ("sheet", 0.42, 0.6, (150, 153, 152)), ("blue", 0.60, 0.0, (78, 96, 110)),
        ("wood", 0.82, 0.0, (164, 136, 100)), ("grey", 0.88, 0.0, (128, 119, 106)), ("card", 0.88, 0.0, (156, 124, 88)),
        ("film", 0.40, 0.0, (188, 191, 190)), ("bag", 0.42, 0.0, (48, 49, 52)), ("wool", 0.95, 0.0, (186, 168, 114)),
        ("plaster", 0.90, 0.0, (182, 178, 168)), ("plastic", 0.55, 0.0, (138, 92, 66)),
        ("tarp", 0.60, 0.0, (72, 96, 116))), 1):
    ID[_n] = _i
    SURFACE[_i] = (_rough, _metal)
    if _col:
        FIXED[_i] = _col
VARIANTS = {"dull_green": {ID["paint"]: (74, 98, 76), ID["patch"]: (62, 82, 66)},
            "dull_blue": {ID["paint"]: (58, 84, 112), ID["patch"]: (48, 70, 94)}}
DEFAULT = "dull_green"
TILES = ("rust_a", "rust_b", "rust_c", "sheet", "blue", "wood", "grey", "card", "film", "bag", "wool", "plaster",
         "plastic", "tarp")
TILE = (1.0, 0.46)                              # a tile's metres


def _layout():
    R = {}
    lw, lh = (LOAD_Y[1] - LOAD_Y[0]) * FINE, (W - 2 * LOAD_X) * FINE
    y = 8.0
    for kind in ("scrap", "waste"):
        R["load_" + kind] = (8.0, y, lw, lh, FINE)
        y = math.ceil(y + lh + 10)
    x0 = math.ceil(8 + lw + 10)
    for k, n in enumerate(TILES):
        R["tile_" + n] = (x0 + (k % 2) * 140.0, 8.0 + (k // 2) * 70.0, TILE[0] * FINE, TILE[1] * FINE, FINE)
    for row in ((("side_n", L, H, NEAR), ("gate_n", W, H, NEAR), ("hook", W, H, NEAR)),
                (("side_f", L, H, FAR), ("gate_f", W, H, FAR)), (("inner", L, 0.72, NEAR), ("rim", L, 0.12, NEAR))):
        x = 8.0
        for n, w, h, p in row:
            R[n] = (x, y, w * p, h * p, p)
            x = math.ceil(x + w * p + 10)
        y = math.ceil(y + row[0][2] * row[0][3] + 10)
    return R


R = _layout()
PATCHES = {n: (590.0 + 26 * i, R["side_f"][1] + 8, 12.0, 12.0)
           for i, n in enumerate(("lit", "shade", "dark", "steel", "rubber", "hollow"))}


def check_layout():
    rects = {k: v[:4] for k, v in R.items()}
    rects.update({"patch_" + k: v for k, v in PATCHES.items()})
    out = atlas.region_problems(rects, SIZE, edge=3, gap=6)
    if not BODY < LOAD_X < IN_X or not BODY_Y[0] < LOAD_Y[0] < IN_Y[0] or not IN_Y[1] < LOAD_Y[1] < BODY_Y[1]:
        out.append("the load does not end inside the tub's walls")
    if not BED < POCKET < min(load_height(k, i, j) for k in LOADS for i in range(9) for j in range(25)):
        out.append("the load is thinner than its bed")
    top = max(load_height(k, i, j) for k in LOADS for i in (0, 8) for j in range(25))
    if top > H - 0.10:
        out.append("the load reaches the rim at the walls")
    return out


# ================================================================ painting
def _skin(pic, seed, n, ups, low=0.2):
    """A painted steel wall: broad knocks, repairs, scrapes."""
    rs = np.random.RandomState(seed)
    pic.rect(0, pic.lw, 0, pic.lh, mid=pic.paint_id, shade=1.0, ao=1.0, height=0.0)
    touch_ups(pic, ups, rs)
    scratches(pic, rs, n, low + 0.1, 1.5, ID["bare"])
    return rs


def _age(pic, rs, n):
    """Chips with their runs, rust along the rim and the foot, splash."""
    spots = []
    for _ in range(n):
        z = rs.choice((RIM_Z - abs(rs.normal(0, 0.05)), 0.25 + abs(rs.normal(0, 0.2)), rs.uniform(0.3, 1.7)))
        r = 0.006 + 0.030 * rs.rand() ** 3
        spots.append((rs.uniform(0.03, pic.lw - 0.03), z, r, rs.uniform(3, 14) * r, rs.uniform(0.5, 1.0)))
    rust(pic, spots)
    pic.weather("R", lambda S, Z, nz: 0.70 * nz("blotch") * np.exp(-np.abs(Z - H) / 0.035)
                + 0.40 * nz("blotch") ** 2 * np.exp(-np.abs(Z - RIM_Z) / 0.02)
                + 0.32 * atlas.smoothstep(0.7, 1.9, nz("runs")) * np.exp(-np.clip(RIM_Z - Z, 0, None) / 0.30)
                + 0.45 * nz("blotch") * np.exp(-np.clip(Z - FLOOR, 0, None) / 0.10))
    pic.weather("D", lambda S, Z, nz: 0.32 * np.exp(-Z / 0.35) * (0.6 + 0.4 * nz("blotch"))
                + 0.20 * nz("speck") * np.exp(-Z / 0.5) + 0.05 * nz("blotch")
                + 0.16 * atlas.smoothstep(0.3, 1.6, nz("runs")) * np.exp(-np.clip(RIM_Z - Z, 0, None) / 0.6))
    pic.weather("F", lambda S, Z, nz: 0.05 + 0.15 * nz("big"))


def _side(pic, far):
    rs = _skin(pic, 3, 34, ((1.15, 0.62, 0.42, 0.36), (3.35, 0.95, 0.52, 0.30), (4.55, 0.50, 0.34, 0.52),
                            (2.20, 1.22, 0.36, 0.24)))
    pic.mul(0, L, BEVEL - 0.010, BEVEL + 0.004, 0.80)
    pic.mul(0, L, 0, BEVEL, 0.86, ao=0.75)
    pic.mul(0, L, RIM_Z - 0.035, RIM_Z, 0.66, ao=0.6)
    pic.mul(0, L, RIM_Z - 0.10, RIM_Z - 0.035, 0.90, ao=0.85)
    for y in RIBS:
        a, b = y - RIB_W / 2, y + RIB_W / 2
        pic.mul(a - 0.030, a, 0.25, RIM_Z, 0.78, ao=0.7)
        pic.mul(b, b + 0.030, 0.25, RIM_Z, 0.78, ao=0.7)
        if far:
            pic.rect(a, b, 0.27, RIM_Z, shade=1.03, ao=1.0, height=0.035)
            pic.rect(a - 0.012, a, 0.27, RIM_Z, height=0.018)
            pic.rect(b, b + 0.012, 0.27, RIM_Z, height=0.018)
    for a, b in zip(RIBS, RIBS[1:]):            # the net's hooks under the rim
        c = (a + b) / 2
        pic.rect(c - 0.012, c + 0.012, 1.44, 1.53, mid=ID["bare"], shade=0.9, height=0.010)
    for s in (0.24, L - 0.62):                  # reflecting tape, muted
        for k in range(3):
            pic.rect(s, s + 0.05, 0.60 + 0.07 * k, 0.67 + 0.07 * k, mid=ID["tape_red" if k == 1 else "tape"], shade=0.9)
    _age(pic, rs, 110)


def _gate(pic, far):
    """The two gate leaves in their frame, hinged at the corners."""
    rs = _skin(pic, 7, 12, ((0.40, 0.62, 0.36, 0.22), (1.62, 0.98, 0.44, 0.20)))
    pic.mul(0, W, 0, FLOOR + 0.06, 0.70, ao=0.6)
    pic.mul(0, W, RIM_Z - 0.03, RIM_Z, 0.66, ao=0.6)
    for a in (0.112, W - 0.126, W / 2 - 0.007):
        pic.rect(a, a + 0.014, 0.26, RIM_Z, mid=ID["dark"], shade=1.0, ao=0.5, height=-0.006)
    for z in BARS_Z:
        pic.mul(0.14, W - 0.14, z - 0.075, z - 0.035, 0.80, ao=0.75)
        if far:
            for a, b in ((0.16, W / 2 - 0.03), (W / 2 + 0.03, W - 0.16)):
                pic.rect(a, b, z - 0.040, z + 0.040, shade=1.03, ao=1.0, height=0.030)
    if far:
        pic.mul(W / 2 - 0.05, W / 2 + 0.05, 0.3, 1.58, 0.75, ao=0.7)
        pic.rect(W / 2 - 0.026, W / 2 + 0.026, 0.3, 1.58, mid=ID["mill"], shade=0.95, ao=1.0, height=0.03)
    _age(pic, rs, 60)


def _hook_end(pic):
    rs = _skin(pic, 11, 9, ((0.34, 0.70, 0.30, 0.34),))
    pic.mul(0, W, 0, FLOOR + 0.05, 0.72, ao=0.6)
    pic.mul(0, W, RIM_Z - 0.03, RIM_Z, 0.66, ao=0.6)
    for m in (-1, 1):
        c = W / 2 + m * FRAME_X
        for s in (-1, 1):
            e = c + s * FRAME_W / 2
            pic.mul(min(e, e + s * 0.035), max(e, e + s * 0.035), 0.2, RIM_Z, 0.76, ao=0.7)
    s, z = 0.30, 1.32
    for _ in range(5):                          # a number that spells nothing
        for _q in range(3):
            a, b = rs.choice((0.0, 0.025, 0.05)), rs.choice((0.0, 0.05, 0.1))
            p, q = ((s + a, z), (s + a, z + 0.10)) if rs.rand() < 0.5 else ((s, z + b), (s + 0.05, z + b))
            pic.c.stroke((pic.u(p[0]), pic.v(p[1])), (pic.u(q[0]), pic.v(q[1])), 0.014 * pic.p, mid=ID["mark"])
        s += 0.085
    _age(pic, rs, 45)


def _inside(c, w):
    """The walls above the load, scraped to rusty steel, and the rim's top."""
    pic = Pic(c, w, R["inner"], (ID["inner"], ID["bare"]))
    rs = np.random.RandomState(13)
    pic.rect(0, L, 0, pic.lh, mid=ID["inner"], shade=0.9, ao=0.85, height=0.0)
    sy, sx, S, Z = pic.field(None, None, 0.45, 0.72)
    kept = atlas.noise(c, 71, 14.0, 5.0)[sy, sx] + (Z - 0.62) * 9.0 > 0.4
    c.mid[sy, sx] = np.where(kept, ID["paint"], c.mid[sy, sx])
    for _ in range(90):
        s, z = rs.uniform(0.1, L - 0.6), rs.uniform(0.1, 0.70)
        c.stroke((pic.u(s), pic.v(z)), (pic.u(s + rs.uniform(0.1, 0.5)), pic.v(z + rs.uniform(-0.08, 0.02))),
                 rs.uniform(0.6, 1.4), mid=ID["mill"] if rs.rand() < 0.3 else None, shade=rs.uniform(0.75, 1.2))
    pic.weather("R", lambda S, Z, nz: 0.35 * nz("blotch") + 0.25 * nz("speck"), (ID["inner"], ID["paint"]))
    pic = Pic(c, w, R["rim"], (ID["paint"], ID["patch"]))
    pic.rect(0, L, 0, pic.lh, mid=ID["paint"], shade=1.0, ao=1.0, height=0.0)
    sy, sx, S, Z = pic.field()
    worn = atlas.noise(c, 72, 5.0, 1.6)[sy, sx] + 0.6 * atlas.noise(c, 74, 1.5)[sy, sx] > 0.75
    c.mid[sy, sx] = np.where(worn, ID["bare"], c.mid[sy, sx])
    c.shade[sy, sx] *= (1.0 + 0.10 * atlas.noise(c, 73, 3.0)[sy, sx]).astype(np.float32)
    pic.weather("R", lambda S, Z, nz: 0.12 + 0.22 * nz("speck"), (ID["paint"],))


class Heap:
    """A load's picture from above: things thrown on one another, the largest
    lowest, each with its own relief, tone and the dark it lies in."""

    def __init__(self, c, r, seed):
        self.c, self.r, self.rs = c, r, np.random.RandomState(seed)
        x, y, w, h, self.p = r
        self.k = self.p / c.ppm
        self.box = (x - 4, x + w + 4, y - 4, y + h + 4)
        c.paint(*self.box, mid=ID["dark"], shade=1.0, ao=0.6, height=0.0)
        self.grain = atlas.noise(c, seed + 1, 2.2)
        self.blot = atlas.noise(c, seed + 2, 9.0)

    def put(self, mid, ln, wd, form, lift, tone=None):
        """One piece *ln* x *wd* metres of the *form* flat, bent, round, ring,
        torn or crumple, *lift* metres up."""
        c, rs, p = self.c, self.rs, self.p
        x0, x1, y0, y1 = self.box
        cx, cy, th = rs.uniform(x0, x1), rs.uniform(y0, y1), rs.uniform(0, math.pi)
        a, b = ln * p / 2, wd * p / 2
        r = math.hypot(a, b) + 5
        sy, sx, Y, X = c.field(max(x0, cx - r), min(x1, cx + r), max(y0, cy - r), min(y1, cy + r))
        if Y.size == 0:
            return
        ct, st = math.cos(th), math.sin(th)
        u, v = (X - cx) * ct + (Y - cy) * st, -(X - cx) * st + (Y - cy) * ct
        tone = rs.uniform(0.80, 1.20) if tone is None else tone
        hgt = np.full(Y.shape, lift, np.float32)
        if form == "ring":
            d = np.hypot(u, v) - a
            d = np.maximum(d, 0.62 * a - np.hypot(u, v))
        else:
            d = np.maximum(np.abs(u) - a, np.abs(v) - b)
        if form == "torn":
            t = rs.uniform(0, 6.3, 4)
            d = d + 0.10 * b * (np.sin(u * 0.9 / b * 2 + t[0]) + np.sin(v * 1.3 / b * 3 + t[1]) + np.sin(u / b * 7 + t[2]))
        if form == "round":
            hgt = hgt + wd / 2 * np.sqrt(np.clip(1.0 - (v / b) ** 2, 0.0, 1.0))
        elif form == "bent":
            q = rs.uniform(-0.5, 0.5) * a
            hgt = hgt + np.abs(u - q) / a * rs.uniform(-0.05, 0.05) + v / b * rs.uniform(-0.02, 0.02)
        elif form == "crumple":
            s = 0.9 / max(b, 4)
            t = rs.uniform(0, 6.3, 3)
            hgt = hgt + 0.012 * (np.abs(np.sin(u * s * 2 + v * s + t[0])) + np.abs(np.sin(v * s * 3 - u * s + t[1])))
        else:
            hgt = hgt + u / a * rs.uniform(-0.03, 0.03) + v / b * rs.uniform(-0.012, 0.012)
        hit = d <= 0.0
        near = np.clip(1.0 - d / 4.0, 0.0, 1.0) * ~hit
        c.shade[sy, sx] *= (1.0 - 0.38 * near).astype(np.float32)
        c.ao[sy, sx] = np.minimum(c.ao[sy, sx], 1.0 - 0.4 * near)
        s = tone * (1.0 + 0.06 * self.grain[sy, sx] + 0.07 * self.blot[sy, sx])
        s = np.where(d > -0.8, s * 1.10, s)     # a worn edge
        c.mid[sy, sx] = np.where(hit, mid, c.mid[sy, sx])
        c.shade[sy, sx] = np.where(hit, s, c.shade[sy, sx])
        c.ao[sy, sx] = np.where(hit, 1.0, c.ao[sy, sx])
        c.height[sy, sx] = np.where(hit, hgt * self.k, c.height[sy, sx])

    def throw(self, n, table):
        """*n* pieces from *table*: (weight, ids, form, (ln0, ln1), (wd0, wd1))."""
        rs = self.rs
        w = np.array([t[0] for t in table], float)
        for t in range(n):
            _w, ids, form, ln, wd = table[rs.choice(len(table), p=w / w.sum())]
            big = 1.15 - 0.6 * t / n
            self.put(ID[ids[rs.randint(len(ids))]], rs.uniform(*ln) * big,
                     rs.uniform(*wd) * (big if wd[1] > 0.08 else 1.0), form, 0.005 + 0.05 * rs.rand())


RUSTY = ("rust_a", "rust_a", "rust_b", "rust_b", "rust_c")
SCRAP_MIX = ((26, RUSTY + ("mill",), "bent", (0.20, 0.70), (0.12, 0.40)),
             (10, RUSTY, "torn", (0.12, 0.35), (0.08, 0.24)),
             (20, RUSTY + ("mill",), "flat", (0.25, 0.95), (0.025, 0.07)),
             (13, RUSTY + ("mill", "sheet"), "round", (0.20, 0.80), (0.03, 0.09)),
             (5, RUSTY + ("mill",), "ring", (0.10, 0.24), (0.10, 0.24)),
             (6, ("sheet", "mill"), "bent", (0.14, 0.42), (0.08, 0.24)),
             (4, ("blue",), "bent", (0.14, 0.45), (0.10, 0.26)),
             (22, RUSTY + ("mill", "sheet"), "flat", (0.05, 0.14), (0.02, 0.07)))
WASTE_MIX = ((15, ("card",), "bent", (0.25, 0.70), (0.20, 0.50)),
             (18, ("wood", "wood", "grey"), "flat", (0.35, 1.30), (0.05, 0.15)),
             (10, ("film", "film", "bag"), "crumple", (0.22, 0.60), (0.16, 0.42)),
             (5, ("bag",), "torn", (0.20, 0.45), (0.16, 0.34)),
             (5, ("wool",), "torn", (0.14, 0.40), (0.12, 0.28)),
             (8, ("plaster",), "torn", (0.08, 0.36), (0.06, 0.24)),
             (4, ("tarp",), "crumple", (0.14, 0.42), (0.10, 0.26)),
             (4, ("plastic", "mill"), "round", (0.20, 0.70), (0.03, 0.07)),
             (28, ("wood", "card", "plaster", "grey", "film"), "flat", (0.05, 0.16), (0.02, 0.08)))


def _tile(c, w, name, seed):
    """A loose piece's skin, a metre of it."""
    pic = Pic(c, w, R["tile_" + name], (ID[name], ID[name]))
    pic.rect(0, pic.lw, 0, pic.lh, mid=ID[name], shade=1.0, ao=1.0, height=0.0)
    sy, sx, S, Z = pic.field()
    fine, blot = atlas.noise(c, seed, 1.4)[sy, sx], atlas.noise(c, seed + 1, 10.0)[sy, sx]
    s, h = 1.0 + 0.06 * fine + 0.08 * blot, 0.0004 * fine
    if name.startswith("rust") or name == "blue":
        other = {"rust_a": "rust_c", "rust_b": "rust_a", "rust_c": "rust_b", "blue": "rust_a"}[name]
        c.mid[sy, sx] = np.where(blot + 0.8 * fine > (1.0 if name != "blue" else 1.1), ID[other], ID[name])
    elif name in ("wood", "grey"):
        grain = atlas.noise(c, seed + 2, 22.0, 0.5)[sy, sx]
        s, h = s + 0.09 * grain, 0.0008 * grain
        s = np.where(np.abs(np.mod(Z, 0.153) - 0.0765) > 0.0745, 0.7 * s, s)
    elif name == "card":
        s = s * (1.0 + 0.03 * np.sin(Z * 2 * math.pi / 0.03))
        s = np.where(np.abs(Z - 0.23) < 0.024, s * 1.12, s)         # packing tape
    elif name in ("film", "bag", "tarp"):
        fold = np.abs(atlas.noise(c, seed + 3, 7.0, 3.0)[sy, sx])
        s, h = s * (0.90 + 0.14 * np.clip(fold, 0, 1.5)), 0.008 * np.clip(fold, 0, 1.6)
    elif name == "sheet":
        c.mid[sy, sx] = np.where(blot + 0.4 * fine > 1.35, ID["rust_c"], ID[name])
    c.shade[sy, sx] = np.asarray(s, np.float32)
    c.height[sy, sx] = np.asarray(h * pic.k, np.float32)
    w.add("D", pic.x - 4, pic.x + pic.pw + 4, pic.y - 4, pic.y + pic.ph + 4,
          lambda Y, X, nz: 0.10 * nz("blotch") + 0.18 * nz("speck"))


def paint(ss=atlas.SS):
    c = atlas.Canvas(SIZE, ss, NEAR)
    w = weathering.Weather(c, clean=(ID["dark"],))
    paints = (ID["paint"], ID["patch"])
    for far in (False, True):
        t = "_f" if far else "_n"
        _side(Pic(c, w, R["side" + t], paints), far)
        _gate(Pic(c, w, R["gate" + t], paints), far)
    _hook_end(Pic(c, w, R["hook"], paints))
    _inside(c, w)
    Heap(c, R["load_scrap"], 101).throw(1500, SCRAP_MIX)
    Heap(c, R["load_waste"], 202).throw(1100, WASTE_MIX)
    for kind in ("scrap", "waste"):
        x, y, lw, lh, _p = R["load_" + kind]
        w.add("D", x - 4, x + lw + 4, y - 4, y + lh + 4, lambda Y, X, nz: 0.05 + 0.10 * nz("blotch"))
    for k, n in enumerate(TILES):
        _tile(c, w, n, 300 + 7 * k)
    atlas.paint_patches(c, PATCHES, {
        "lit": (ID["paint"], 0.95, 0.95), "shade": (ID["paint"], 0.60, 0.6), "dark": (ID["dark"], 1.0, 0.4),
        "steel": (ID["mill"], 0.95, 1.0), "rubber": (ID["rust_b"], 0.90, 0.9), "hollow": (ID["dark"], 1.0, 0.3)}, bleed=4)
    c.pad()
    return c


def layout(name):
    """What yard_timber.export() reads of the atlas, for piece *name*."""
    return types.SimpleNamespace(ASSET=name, VARIANTS=VARIANTS, FIXED=FIXED, SURFACE=SURFACE, DEFAULT_VARIANT=DEFAULT,
                                 paint=paint, check_layout=check_layout, CLEAN=(ID["dark"],))


# ================================================================ the mesh
class Pieces:
    """The loose pieces as closed solids, made about their own middle, their
    length along x, and set down in the load."""

    def __init__(self, K, kind):
        self.K, self.kind = K, kind

    def tile(self, name, flip=0.0):
        """A tile's UVs by metres (a, b), kept inside it."""
        x, y, w, h, p = R["tile_" + name]

        def at(a, b):
            q = lambda v, m: abs((v + 0.5 * m + flip) % (2 * m) - m)         # noqa: E731  (mirrored repeat)
            return (x + 1 + q(a, TILE[0]) * (w - 2) / TILE[0], y + 1 + q(b, TILE[1]) * (h - 2) / TILE[1])
        return at

    def make(self, item, level):
        import bmesh
        from mathutils import Euler, Matrix, Vector
        _rank, form, tile, x, y, lift, yaw, pitch, roll, size = item
        turn = Euler([math.radians(v) for v in (roll, pitch, yaw)], 'XYZ').to_matrix().to_4x4()
        M = Matrix.Translation(Vector((x, y, load_z(self.kind, x, y) + lift))) @ turn
        out = getattr(self, form)(self.tile(tile), level, *size)
        out = out if isinstance(out, list) else [out]
        for B in out:
            B.bm.transform(M)
            bmesh.ops.triangulate(B.bm, faces=B.bm.faces[:])    # bent faces, or the boolean leaves holes
        return out

    def extruded(self, ring, a, b, at, ends=None, smooth=False):
        """The section *ring* of (y, z) from x = a to b."""
        B, run = self.K.builder(), 0.0
        import shell_build as SB
        for (p, q), (r, s) in SB.edges(ring):
            d = math.hypot(r - p, s - q)
            B.face([(a, p, q), (a, r, s), (b, r, s), (b, p, q)],
                   [at(a, run), at(a, run + d), at(b, run + d), at(b, run)], smooth)
            run += d
        for e, rr in ((a, ring[::-1]), (b, ring)):
            SB.fill_planar(B, [rr], lambda p, q, e=e: (e, p, q), ends or (lambda co: at(co[1], co[2])))
        return B

    def sheet(self, at, level, ln, wd, bend, t=0.014):
        """A plate bent twice along its width, so it never lies flat."""
        n = 4 if level == 0 else 3
        mid = [(-wd / 2 + wd * k / (n - 1), bend * math.sin(math.pi * k / (n - 1) * 0.9) - bend / 2) for k in range(n)]
        ring = [(p, q) for p, q in mid] + [(p + 0.002, q + t) for p, q in reversed(mid)]
        B = self.extruded(ring, -ln / 2, ln / 2, at)
        k = 0.22 * ln                           # a corner bent up and one torn short
        for v in B.bm.verts:
            if v.co.x > 0 and v.co.y > wd * 0.3:
                v.co.x -= k
            if v.co.x < 0 and v.co.y < -wd * 0.3:
                v.co.z += 0.25 * wd
        return B

    def box(self, at, level, ln, wd, h):
        B = self.extruded([(-wd / 2, -h / 2), (wd / 2, -h / 2), (wd / 2, h / 2), (-wd / 2, h / 2)], -ln / 2, ln / 2, at)
        for v in B.bm.verts:                    # crushed a little
            if v.co.z > 0 and v.co.x > 0:
                v.co.y *= 0.86
                v.co.z *= 0.80 if v.co.y > 0 else 1.0
        return B

    def board(self, at, level, ln, wd, h):
        return self.extruded([(-wd / 2, -h / 2), (wd / 2, -h / 2), (wd / 2, h / 2), (-wd / 2, h / 2)], -ln / 2, ln / 2, at)

    slab = board

    def angle(self, at, level, ln, s, t=0.010):
        return self.extruded([(0, 0), (s, 0), (s, t), (t, t), (t, s), (0, s)], -ln / 2, ln / 2, at)

    def channel(self, at, level, ln, s, d, t=0.010):
        return self.extruded([(-s / 2, 0), (s / 2, 0), (s / 2, d), (s / 2 - t, d), (s / 2 - t, t), (-s / 2 + t, t),
                              (-s / 2 + t, d), (-s / 2, d)], -ln / 2, ln / 2, at)

    def ibeam(self, at, level, ln, h, b, t=0.012):
        a, c = b / 2, h / 2
        return self.extruded([(-a, -c), (a, -c), (a, t - c), (t / 2, t - c), (t / 2, c - t), (a, c - t), (a, c), (-a, c),
                              (-a, c - t), (-t / 2, c - t), (-t / 2, t - c), (-a, t - c)], -ln / 2, ln / 2, at)

    def pipe(self, at, level, ln, r, wall=0.18, deep=0.12):
        """A pipe, open at its ends on the near tiers."""
        import shell_build as SB
        n = {0: 10, 1: 8}.get(level, 5)
        o = SB.circle(0, 0, r, n)
        if level > 1 or r < 0.036:
            return self.extruded(o, -ln / 2, ln / 2, at, self.K.P("hollow"))
        B, i, dark = self.K.builder(), SB.circle(0, 0, r * (1 - wall), n), self.K.P("hollow")
        for k in range(n):
            j, g = (k + 1) % n, 2 * math.pi * r / n
            B.face([(-ln / 2, *o[k]), (-ln / 2, *o[j]), (ln / 2, *o[j]), (ln / 2, *o[k])],
                   [at(-ln / 2, k * g), at(-ln / 2, k * g + g), at(ln / 2, k * g + g), at(ln / 2, k * g)])
            for s in (-1, 1):
                e, f = s * ln / 2, s * (ln / 2 - deep)
                B.face([(e, *o[k]), (e, *o[j]), (e, *i[j]), (e, *i[k])], lambda co: at(co[1], co[2]))
                B.face([(e, *i[k]), (e, *i[j]), (f, *i[j]), (f, *i[k])], dark)
        for s in (-1, 1):
            B.face([(s * (ln / 2 - deep), *q) for q in i], dark)
        return B

    def drum(self, at, level, ln, r):
        """An oil drum without its lid, dented."""
        B = self.pipe(at, level, ln, r, wall=0.10, deep=0.40 * ln)
        for v in B.bm.verts:
            if v.co.z > 0:                      # along its whole length, or the inside comes through
                v.co.z *= 1.0 - 0.35 * v.co.z / r * (v.co.x / ln + 0.5)
        return B

    def wheel(self, at, level, r, h):
        """A flange or a gear blank: a thick ring's outline, its eye dark."""
        import shell_build as SB
        B, n = self.K.builder(), 10 if level == 0 else 8
        o, i, dark = SB.circle(0, 0, r, n), SB.circle(0, 0, 0.45 * r, n), self.K.P("hollow")
        for k in range(n):
            j, g = (k + 1) % n, 2 * math.pi * r / n
            B.face([(*o[k], -h / 2), (*o[j], -h / 2), (*o[j], h / 2), (*o[k], h / 2)],
                   [at(k * g, 0), at(k * g + g, 0), at(k * g + g, h), at(k * g, h)])
            B.face([(*o[k], h / 2), (*o[j], h / 2), (*i[j], h / 2), (*i[k], h / 2)], lambda co: at(co[0], co[1]))
            B.face([(*i[k], h / 2), (*i[j], h / 2), (*i[j], -h / 4), (*i[k], -h / 4)], dark)
        B.face([(*q, -h / 4) for q in i], dark)
        B.face([(*q, -h / 2) for q in reversed(o)], lambda co: at(co[0], co[1]))
        return B

    def bag(self, at, level, a, b, h):
        """A tied sack: a lumpy cushion, its neck to one side."""
        n = {0: 9, 1: 7}.get(level, 5)
        B, rings = self.K.builder(), []
        for z, k in ((-0.75, 0.62), (-0.10, 1.0), (0.55, 0.80)):
            ring = []
            for q in range(n):
                t = 2 * math.pi * q / n
                m = k * (0.88 + 0.24 * float(atlas.hash_unit(q, int(100 * z) + 200, int(1000 * a))))
                ring.append((a * m * math.cos(t), b * m * math.sin(t), h * z * (0.9 + 0.2 * float(
                    atlas.hash_unit(q, 7, int(1000 * b))))))
            rings.append(ring)
        uv = lambda co: at(co[0] + 0.4 * co[2], co[1] + 0.4 * co[2])         # noqa: E731
        for r, s in zip(rings, rings[1:]):
            for k in range(n):
                j = (k + 1) % n
                B.face([r[k], r[j], s[j]], uv)
                B.face([r[k], s[j], s[k]], uv)
        for ring, tip in ((rings[-1], (0.15 * a, 0.1 * b, 0.92 * h)), (rings[0][::-1], (0, 0, -0.9 * h))):
            for k in range(n):
                B.face([ring[k], ring[(k + 1) % n], tip], uv)
        return B

    def pallet(self, at, level, ln, wd):
        """A pallet with a board missing; one slab far off."""
        def bar(x0, x1, y0, y1, z0, z1):
            return self.K.box(x0, x1, y0, y1, z0, z1, lambda co: at(co[0], co[1] + co[2]))
        if level > 1:
            return [bar(-ln / 2, ln / 2, -wd / 2, wd / 2, -0.07, 0.07)]
        out = [bar(-ln / 2, ln / 2, y - 0.05, y + 0.05, -0.07, 0.049) for y in (-wd / 2 + 0.05, 0.0, wd / 2 - 0.05)]
        n = 7
        for k in range(n):
            if k != 4:
                x = -ln / 2 + 0.05 + (ln - 0.10) * k / (n - 1)
                out.append(bar(x - 0.05, x + 0.05, -wd / 2 - 0.001, wd / 2 + 0.001, 0.048, 0.070))
        return out


def tub(K, level):
    """The open tub, one closed solid: rings of a rectangle, from the floor's
    outline up the outside, over the rim and down the inside."""
    P = K.P
    side, gate = "side_n" if level < 3 else "side_f", "gate_n" if level < 2 else "gate_f"

    def pic(name, s, v):
        x, y, _w, _h, p = R[name]
        return lambda co: (x + s(co) * p, y + v(co) * p)
    up = lambda co: co[2]                       # noqa: E731
    out4 = [pic(gate, lambda co: co[0], up), pic(side, lambda co: co[1], up),
            pic("hook", lambda co: W - co[0], up), pic(side, lambda co: L - co[1], up)]
    deep = lambda co: co[2] - (H - 0.72)        # noqa: E731
    in4 = [pic("inner", lambda co: co[0], deep), pic("inner", lambda co: co[1], deep),
           pic("inner", lambda co: co[0] + 2.0, deep), pic("inner", lambda co: L - co[1], deep)]
    e = IN_X - 0.003
    top4 = [pic("rim", lambda co: co[0], lambda co: 0.005 + min(co[1] - RIM_Y[0], e)),
            pic("rim", lambda co: co[1], lambda co: 0.005 + min(W - co[0], e)),
            pic("rim", lambda co: co[0] + 3.0, lambda co: 0.005 + min(RIM_Y[1] - co[1], e)),
            pic("rim", lambda co: L - co[1], lambda co: 0.005 + min(co[0], e))]
    shade, dark = [P("shade")] * 4, [P("dark")] * 4
    by, ry, bx, fy = BODY_Y, RIM_Y, BODY, BEVEL_X
    if level < 3:
        rings = [(fy, by, FLOOR), (bx, by, BEVEL), (bx, by, RIM_Z), (0.0, ry, RIM_Z), (0.0, ry, H), (IN_X, IN_Y, H),
                 (IN_X, IN_Y, POCKET)]
        skins = [out4, out4, shade, out4, top4, in4]
    else:
        by = (0.0, RIM_Y[1])
        rings = [(0.12, by, FLOOR), (0.0, by, BEVEL), (0.0, by, H), (IN_X, IN_Y, H), (IN_X, IN_Y, POCKET)]
        skins = [out4, out4, top4, in4]
    pts = [[(x, y[0], z), (W - x, y[0], z), (W - x, y[1], z), (x, y[1], z)] for x, y, z in rings]
    B = K.builder()
    for a, b, fn in zip(pts, pts[1:], skins):
        for k in range(4):
            j = (k + 1) % 4
            B.face([a[k], a[j], b[j], b[k]], fn[k])
    B.face(pts[0][::-1], dark[0])
    B.face(pts[-1], dark[0])
    return B


def load(K, kind, level):
    """The load: a closed height field, its edges inside the tub's walls."""
    nx, ny = GRID[level]
    sx, sy = GRID[0][0] // nx, GRID[0][1] // ny
    x0, x1, y0, y1 = LOAD_X, W - LOAD_X, *LOAD_Y

    def at(i, j):
        shift = lambda q, r, n: 0.0 if q in (0, n) else (float(atlas.hash_unit(i * sx, j * sy, r)) - 0.5) * 0.55
        return (x0 + (x1 - x0) * (i * sx + shift(i, 3, nx)) / GRID[0][0],
                y0 + (y1 - y0) * (j * sy + shift(j, 4, ny)) / GRID[0][1], load_height(kind, i * sx, j * sy))
    rx, ry, _w, _h, p = R["load_" + kind]
    uv = lambda co: (rx + (co[1] - y0) * p, ry + (x1 - co[0]) * p)           # noqa: E731
    B, dark = K.builder(), K.P("dark")
    down = lambda q: (q[0], q[1], BED)          # noqa: E731
    for i in range(nx):
        for j in range(ny):
            a, b, c, d = at(i, j), at(i + 1, j), at(i + 1, j + 1), at(i, j + 1)
            if atlas.hash_unit(i * sx, j * sy, 8) < 0.5:
                B.face([a, b, c], uv)
                B.face([a, c, d], uv)
            else:
                B.face([a, b, d], uv)
                B.face([b, c, d], uv)
    edge = [at(i, 0) for i in range(nx)] + [at(nx, j) for j in range(ny)]
    edge += [at(i, ny) for i in range(nx, 0, -1)] + [at(0, j) for j in range(ny, 0, -1)]
    for a, b in zip(edge, edge[1:] + edge[:1]):
        B.face([a, down(a), down(b), b], dark)
    B.face([down(q) for q in reversed(edge)], dark)
    return B


def fittings(K, level):
    """What hangs on the tub, GAP clear of it: ribs, gate bars and lock, hook
    frame, skids, rollers and rungs."""
    P, out = K.P, []
    lit, shade, steel, tyre = P("lit"), P("shade"), P("steel"), P("rubber")

    def pic(name, s):
        x, y, _w, _h, p = R[name]
        return lambda co: (x + s(co) * p, y + co[2] * p)
    right, left = pic("side_n", lambda co: co[1]), pic("side_n", lambda co: L - co[1])
    gate, hook = pic("gate_n", lambda co: co[0]), pic("hook", lambda co: W - co[0])
    g = GAP
    if level < 3:
        rib = [(0.0, 0.262), (0.200, 0.262), (BODY - g, BEVEL - 0.004), (BODY - g, RIM_Z - g), (0.0, RIM_Z - g)]
        for y in RIBS:
            a, b = y - RIB_W / 2, y + RIB_W / 2
            out.append(K.extrude(rib, lambda p, z, q: (p, q, z), a, b, [shade, shade, lit, shade, left], lit))
            out.append(K.extrude(rib, lambda p, z, q: (W - p, q, z), a, b, [shade, shade, lit, shade, right], lit))
        for z in BARS_Z if level < 2 else ():
            for a, b in ((0.16, W / 2 - 0.035), (W / 2 + 0.035, W - 0.16)):
                out.append(K.box(a, b, 0.040, BODY_Y[0] - g, z - 0.040, z + 0.040 if z < 1.45 else z + 0.036,
                                 [gate, lit, lit, lit], lit, shade))
        for a, b in ((0.002, 0.104), (W - 0.104, W - 0.002)):                # hinge posts
            out.append(K.box(a, b, 0.030, BODY_Y[0] - g, 0.26, RIM_Z - g, [gate, right, lit, left], lit, shade))
        out.append(K.box(W / 2 - 0.024, W / 2 + 0.024, 0.0, 0.038, 0.30, 1.58, steel))          # the lock's bar
        if level == 0:
            out.append(K.box(W / 2 + 0.024 + g, W / 2 + 0.42, 0.006, 0.030, 1.02, 1.06, steel))     # its lever
            for z in (0.42, 0.98, 1.42):        # hinge knuckles
                for x in (0.112, W - 0.152):
                    out.append(K.box(x, x + 0.040, 0.020, BODY_Y[0] - g, z - 0.06, z + 0.06, steel))
    # the hook frame
    a0, b0 = BODY_Y[1] + g, RIM_Y[1] + g
    if level < 3:
        cheek = [(a0, 0.16), (L, 0.16), (L, 1.50), (6.03, 1.69), (b0, 1.69), (b0, RIM_Z - 0.004), (a0, RIM_Z - 0.004)]
        for m in (-1, 1):
            c = W / 2 + m * FRAME_X
            out.append(K.extrude(cheek, lambda y, z, x: (x, y, z), c - FRAME_W / 2, c + FRAME_W / 2,
                                 [shade, hook, lit, lit, lit, shade, lit], lit))
        r, i = 0.026, FRAME_X - FRAME_W / 2 - g
        out.append(K.extrude([(HOOK[0] + r * math.cos(t), HOOK[1] + r * math.sin(t)) for t in
                              (2 * math.pi * k / (8 if level == 0 else 5) for k in range(8 if level == 0 else 5))],
                             lambda y, z, x: (x, y, z), W / 2 - i, W / 2 + i, steel, steel))
        pocket = [(a0, 0.98), (5.96, 0.98), (5.96, 1.06), (a0, 1.44)]
        out.append(K.extrude(pocket, lambda y, z, x: (x, y, z), W / 2 - i, W / 2 + i, [shade, hook, lit, lit], lit))
        if level < 2:
            out.append(K.box(W / 2 - i, W / 2 + i, a0, 6.02, 0.24, 0.42, [lit, lit, hook, lit], lit, shade))
    else:
        c = FRAME_X + FRAME_W / 2
        out.append(K.box(W / 2 - c, W / 2 + c, b0, L, 0.16, 1.60, [lit, lit, hook, lit], lit, shade))
    if level < 2:                               # rungs, up the hook end's left
        for z in (0.55, 0.90, 1.25):
            path = [(1.98, a0, z), (1.98, a0 + 0.085, z), (2.28, a0 + 0.085, z), (2.28, a0, z)]
            out.append(K.pipe(path, 0.011, 4 if level == 0 else 3, lit, smooth=False))
    # skids and rollers
    if level < 3:
        for m in (-1, 1):
            c = W / 2 + m * SKID_X
            h = SKID_W / 2
            out.append(K.box(c - h, c + h, 0.12, 5.78, 0.012 if level < 2 else 0.0, FLOOR - g, shade, shade, P("dark")))
            if level == 2:
                continue
            for y in (0.26, 5.60):
                n = 12 if level == 0 else 7
                ring = [(y + ROLLER_R * math.sin(2 * math.pi * k / n), ROLLER_R * (1 - math.cos(2 * math.pi * k / n)))
                        for k in range(n)]
                a = c + m * (h + 0.012)
                out.append(K.extrude(ring, lambda q, z, x: (x, q, z), min(a, a + m * 0.12), max(a, a + m * 0.12),
                                     tyre, steel))
    else:
        out.append(K.box(0.40, W - 0.40, 0.12, 5.78, 0.0, FLOOR - g, shade, shade, P("dark")))
    return out


def piece_asset(here, name):
    """Piece *name*'s asset, its tiers and facts, as a namespace with main()."""
    import asset_build
    import bmesh
    import mill_build as MB
    asset_build.check_toolchain()
    kind = PIECES[name]
    A = asset_build.Asset(name, here, VARIANTS, DEFAULT, night_lit=False)
    K = MB.Kit(SIZE, R, PATCHES)

    def build_lod(level):
        make = Pieces(K, kind)
        loose = [B for item in LOADS[kind] if item[0] >= KEEP[level] for B in make.make(item, level)]
        for B in loose:
            for v in B.bm.verts:
                if not (0.03 < v.co.x < W - 0.03 and 0.10 < v.co.y < 5.82 and v.co.z > BED + 0.03):
                    raise ValueError("%s: a loose piece reaches (%.2f, %.2f, %.2f)" % (name, *v.co))
        body = MB.Fused([tub(K, level), load(K, kind, level)] + loose)
        bmesh.ops.triangulate(body.bm, faces=body.bm.faces[:])
        bmesh.ops.dissolve_degenerate(body.bm, edges=body.bm.edges[:], dist=3e-4)       # the cuts' slivers
        return MB.assemble("%s_LOD%d" % (name, level), [body] + fittings(K, level))

    def facts():
        """The plan outline is the footprint; no door, storey or dwelling."""
        return {"hero": False, "dwellings": 0, "storeys": [], "doors": [],
                "footprint": [(0.0, 0.0), (W, 0.0), (W, L), (0.0, L)]}

    def build_all():
        return A.build_all(check_layout, build_lod)
    return types.SimpleNamespace(asset=A, build_all=build_all, facts=facts, main=lambda: A.main(build_all, facts))


if __name__ == "__main__":
    if sys.argv[1:] == ["export"]:
        import shutil
        import yard_timber
        first, *others = PIECES
        for path in yard_timber.export(layout(first), os.path.join(FOLDER, first, "export")):
            print(os.path.relpath(path, os.path.join(HERE, "..")))
            for piece in others:                # the same sheet under its own name
                to = os.path.join(FOLDER, piece, "export")
                os.makedirs(to, exist_ok=True)
                shutil.copyfile(path, os.path.join(to, os.path.basename(path).replace(first, piece)))
    elif sys.argv[1:] == ["check"]:
        print(check_layout() or "layout ok")
    else:
        print(__doc__)
