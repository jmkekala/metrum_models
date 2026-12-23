# SPDX-License-Identifier: GPL-3.0-or-later

r"""The shopping trolleys of props/shop_yard/: their shared atlas, the nested
trolleys' solids, and the tiers, layout checks and facts of every piece.
Each piece's build.py names its piece:

    PIECE = "ostoskarryt_rivi"
    P = ostoskarryt.piece_prop(HERE, PIECE)

    ostoskarryt_rivi            a loose row of six nested trolleys
    ostoskarrykatos_kaksi_rivia a shelter with a row of twelve and one of ten

Two steps rebuild the family. The atlas (system Python with scipy and
Pillow), one for all, written into each piece's export/ under its name:

    python3 scripts/ostoskarryt.py export \
        props/shop_yard/{ostoskarryt_rivi,ostoskarrykatos_kaksi_rivia}

then each piece in Blender, which only reads the PNGs:

    blender --background --python props/shop_yard/<piece>/build.py

Frame (build frame): metres, Z up, handles toward -Y, noses toward +Y. A
trolley's own frame has y = 0 at the back of its handle; the next one in the
row stands PITCH further on.

A basket is a real open tub: thin closed walls with the wire painted on both
faces, light wires over the dim space behind them. The trolleys nest as real
ones do, each narrower toward its nose and inside the one before it, and the
flap at a basket's back lies lifted on the one that is pushed in.

Imports numpy alone at the top, so Blender's Python can read the layout.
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
import lettering  # noqa: E402
import weathering  # noqa: E402
import yard_timber as YT  # noqa: E402

# ================================================================ geometry
PITCH = 0.23
ROW = 6
# a basket's corners in its trolley's frame: (y, z, half width)
RT, RB = (0.105, 0.930, 0.262), (0.190, 0.500, 0.232)      # back, rim and floor
FT, FB = (1.020, 0.862, 0.205), (0.945, 0.615, 0.175)      # nose
WALL = 0.008
HANDLE = (0.015, 0.985)        # the bar's middle, y and z
HANDLE_R, HANDLE_X = 0.015, 0.300
WHEEL_R, WHEEL_T = 0.0625, 0.017
REAR_WHEEL = (0.278, 0.090)    # x and y
FRONT_WHEEL = (0.200, 0.900)
KNEE = (0.236, 0.205, 0.492)   # where the front legs meet the basket's back
JOINT = 0.42                   # how far along the front leg the rear one joins
TUBE_R = 0.0135
FLAP_X = 0.236
LIFTED = ((0.118, 0.934), (0.415, 0.893))   # a flap on the basket pushed in
SHUT = ((0.112, 0.926), (0.196, 0.505))     # the last trolley's
LENGTH = FT[0]
# the shelter: five frames under a roof that falls to one side
ROOF_X, ROOF_Y = 0.875, 2.475                 # half plan
ROOF_Z, ROOF_FALL, ROOF_T = 2.35, 0.13, 0.045
POST_X, POST_W, POST_T = 0.822, 0.065, 0.043  # its middle; along the row, across it
FRAMES = (-2.40, -1.20, 0.0, 1.20, 2.40)
RAILS = (0.06, 0.47, 0.86)                    # the lowest on the ground between the posts
SIGN_X, SIGN_Z = 0.45, (1.83, 2.11)
ROWS = ((-0.335, 12), (0.335, 10))            # each row's line and its trolleys
NOSE_Y = 2.33


def row_length(n):
    return (n - 1) * PITCH + LENGTH


# =============================================================== materials
WIRE, GAP, FRAME, RUBBER, GRIP, SEAT, BLACK, HUB, POST, ROOF, FACE, INK = range(1, 13)
SURFACE = {WIRE: (0.42, 0.0), GAP: (0.90, 0.0), FRAME: (0.44, 0.0), RUBBER: (0.80, 0.0),
           GRIP: (0.45, 0.0), SEAT: (0.55, 0.0), BLACK: (0.60, 0.0), HUB: (0.60, 0.0),
           POST: (0.45, 0.0), ROOF: (0.50, 0.0), FACE: (0.45, 0.0), INK: (0.50, 0.0)}
FIXED = {WIRE: (160, 163, 164), GAP: (64, 65, 66), FRAME: (146, 149, 150),
         RUBBER: (54, 54, 55), BLACK: (36, 37, 38), HUB: (112, 114, 115), SEAT: (112, 115, 117),
         ROOF: (172, 175, 175), FACE: (212, 212, 206), INK: (54, 58, 62)}
GREEN, GREY = (62, 104, 74), (96, 101, 106)
ANTHRACITE, ALUMINIUM = (66, 69, 72), (160, 163, 164)
# piece -> its variants, the default first; the maps they share are the same
PIECES = {
    "ostoskarryt_rivi": {"green_handle": {GRIP: GREEN, POST: ANTHRACITE},
                         "grey_handle": {GRIP: GREY, POST: ANTHRACITE}},
    "ostoskarrykatos_kaksi_rivia": {"anthracite": {GRIP: GREEN, POST: ANTHRACITE},
                                    "aluminium": {GRIP: GREY, POST: ALUMINIUM}}}

# region -> width, height in metres and its texels a metre
PPM = 256.0
R = {"side": (0.93, 0.46, 256), "floor": (0.80, 0.47, 128), "nose": (0.42, 0.27, 256),
     "flap": (0.48, 0.43, 224), "row_side": (2.08, 0.46, 160), "row_top": (2.08, 0.53, 160),
     "leg": (0.13, 0.50, 256), "wheel": (0.13, 0.13, 384), "handle": (0.60, 0.09, 256), "far_handle": (0.60, 0.13, 256),
     "far_row": (3.58, 0.95, 64), "far_deck": (2.68, 0.60, 64), "roof": (4.95, 1.75, 52),
     "sign": (0.90, 0.28, 128)}
SHEET = YT.Sheet({"frame": (0.06, 0.0, FRAME), "post": (0.02, 0.01, POST)},
                 {k: (w * d / PPM, h * d / PPM) for k, (w, h, d) in R.items()},
                 ("steel", "dark", "black", "gap", "post"), size=512, ppm=PPM, gap=4)
SIDE0 = (0.095, 0.485)         # the side region's corner in the trolley's frame


def at(name, u, v):
    """Metres in a region to atlas pixels."""
    x, y, _, _ = SHEET.rects[name]
    d = R[name][2]
    return x + u * d, y + v * d


def rect_field(c, name):
    x, y, w, h = SHEET.rects[name]
    sy, sx, Y, X = c.field(x - 2, x + w + 2, y - 2, y + h + 2)
    d = R[name][2]
    return sy, sx, (X - x) / d, (Y - y) / d


# ================================================================ painting
def wires(d, pitch, w, phase=0.0):
    """Distance field of parallel wires: True on a wire *w* thick."""
    return np.abs((d / pitch + phase + 0.5) % 1.0 - 0.5) * pitch <= w / 2.0


def lattice(c, sl, near, far, heavy, shade=1.0):
    """Wires over the dim space behind: *near* the wires of this face, *far*
    those seen through it, *heavy* the rims and bands."""
    sy, sx = sl
    n = atlas.noise(c, 31, 5.0)[sy, sx]
    c.mid[sy, sx] = np.where(near | far | heavy, WIRE, GAP)
    c.shade[sy, sx] = np.where(heavy, 1.10, np.where(near, 1.0, np.where(
        far, 0.36, 1.0 + 0.10 * n))) * shade
    c.ao[sy, sx] = np.where(near | heavy, 1.0, 0.55)
    c.height[sy, sx] = np.where(heavy, 0.0035, np.where(near, 0.0025, 0.0))


def lerp(a, b, t):
    return a + (b - a) * t


def side_wires(y, z, s_n=33, rows=5):
    """The wires of a basket's side at (y, z) of its trolley's frame."""
    k = (z - RB[1]) / (RT[1] - RB[1])
    yr = lerp(RB[0], RT[0], k)
    yf = lerp(FB[0], FT[0], (z - FB[1]) / (FT[1] - FB[1]))
    s = (y - yr) / (yf - yr)
    q = (y - RT[0]) / (FT[0] - RT[0])
    top = lerp(RT[1], FT[1], q)
    foot = lerp(RB[1], FB[1], (y - RB[0]) / (FB[0] - RB[0]))
    t = (z - foot) / (top - foot)
    up = wires(s * s_n, 1.0, 0.19)
    along = wires(t * rows, 1.0, 0.075)
    heavy = (top - z < 0.011) | (z - foot < 0.008) | (s * 0.87 < 0.009) | ((1 - s) * 0.87 < 0.009)
    return up | along, heavy, s, t


def paint_baskets(c):
    sy, sx, u, v = rect_field(c, "side")
    y, z = u + SIDE0[0], v + SIDE0[1]
    near, heavy, s, t = side_wires(y, z)
    far = wires(s * 31 + 0.35, 1.0, 0.17) | wires(t * 5 + 0.45, 1.0, 0.06)
    lattice(c, (sy, sx), near, far, heavy)

    sy, sx, u, v = rect_field(c, "floor")
    near = wires(v - 0.235, 0.030, 0.005) | wires(u, 0.115, 0.006)
    far = wires(v + u * 0.15, 0.034, 0.005, 0.4)
    lattice(c, (sy, sx), near, far, np.zeros(u.shape, bool), 0.92)

    sy, sx, u, v = rect_field(c, "nose")
    half = lerp(FB[2], FT[2], v / 0.257)
    near = wires((u - 0.21) / half * 0.19, 0.029, 0.0052, 0.5) | wires(v, 0.062, 0.006)
    far = wires(u, 0.033, 0.005, 0.2) | wires(v, 0.062, 0.005, 0.4)
    heavy = (v > 0.246) | (v < 0.008) | (np.abs(u - 0.21) > half - 0.008)
    lattice(c, (sy, sx), near, far, heavy)

    # the flap: hinged at v = its top, a moulded seat back clipped to it
    sy, sx, u, v = rect_field(c, "flap")
    near = wires(u - 0.24, 0.030, 0.005, 0.5) | wires(v, 0.105, 0.006)
    far = wires(u, 0.034, 0.005, 0.2)
    heavy = (np.abs(u - 0.24) > FLAP_X - 0.009) | (v > 0.420) | (v < 0.009)
    lattice(c, (sy, sx), near, far, heavy)
    x0, y0 = at("flap", 0.075, 0.215)
    w, h = 0.33 * R["flap"][2], 0.165 * R["flap"][2]
    c.rounded_rect(x0, y0, w, h, 5.0, mid=SEAT, shade=1.0, ao=1.0, height=0.006)
    for k in range(4):                       # grip ribs in the moulding
        a = x0 + w * (0.14 + 0.19 * k)
        c.rounded_rect(a, y0 + h * 0.2, w * 0.13, h * 0.6, 2.0, shade=0.72, height=0.003)


def paint_rows(c):
    """A whole row's side and top, for the tiers whose row is one tub."""
    sy, sx, u, v = rect_field(c, "row_side")
    y, z = u + RT[0] - 0.01, v + SIDE0[1]
    near = np.zeros(u.shape, bool)
    far, heavy = near.copy(), near.copy()
    k0 = np.zeros(u.shape)
    for k in range(ROW):
        a, b, s, t = side_wires(y - k * PITCH, z)
        mine = (s >= 0) & (s <= 1.02)
        near = np.where(mine, a, near)
        far = np.where(mine, wires(s * 31 + 0.35, 1.0, 0.17), far)
        heavy = np.where(mine, b, heavy)
        k0 = np.where(mine, s, k0)
    under = z < np.select([y < RT[0] + 0.02 + k * PITCH + (RB[0] - RT[0]) for k in range(1, ROW)],
                          [RB[1] + (y - RB[0] - k * PITCH) * (FB[1] - RB[1]) / (FB[0] - RB[0])
                           for k in range(ROW - 1)],
                          RB[1] + (y - RB[0] - 5 * PITCH) * (FB[1] - RB[1]) / (FB[0] - RB[0]))
    lattice(c, (sy, sx), near & ~under, far & ~under, heavy & ~under)
    # each basket's back stands proud of the one inside it: a shaded line
    c.shade[sy, sx] *= np.where(k0 < 0.02, 1.0, 0.97)

    sy, sx, u, v = rect_field(c, "row_top")
    y, x = u + RT[0] - 0.01, np.abs(v - 0.265)
    shade = np.ones(u.shape, np.float32)
    near, far, heavy = (np.zeros(u.shape, bool) for _ in range(3))
    seat = near.copy()
    last = (ROW - 1) * PITCH
    for k in range(ROW):                     # the lifted flaps, one on the next
        q = y - k * PITCH - LIFTED[0][0]
        mine = (q >= 0) & (q <= LIFTED[1][0] - LIFTED[0][0]) & (x < FLAP_X)
        near = np.where(mine, wires(v - 0.265, 0.030, 0.006, 0.5) | wires(q, 0.105, 0.007), near)
        seat = np.where(mine, (q > 0.05) & (q < 0.215) & (x < 0.165), seat)
        shade = np.where(mine, 0.80 + 0.20 * np.clip(q / 0.05, 0, 1), shade)
        heavy = np.where(mine, (x > FLAP_X - 0.010) | (q < 0.008), heavy)
    q = y - last                             # the front basket, open
    well = q > LIFTED[1][0]
    half = lerp(RT[2], FT[2], (q - RT[0]) / (FT[0] - RT[0]))
    near = np.where(well, wires(v - 0.265, 0.030, 0.005) & (x < half), near)
    for k in range(ROW):
        nose = y - k * PITCH - FT[0]
        own = lerp(RT[2], FT[2], (y - k * PITCH - RT[0]) / (FT[0] - RT[0]))
        inside = (y - k * PITCH > LIFTED[1][0]) & (nose <= 0.0)
        heavy |= inside & ((nose > -0.012) & (x < own) | (np.abs(x - own + 0.005) < 0.005)) & well
        heavy |= inside & (np.abs(x - own + 0.005) < 0.004) & (k == ROW - 1)
    shade = np.where(well & ~heavy, 0.38, shade)
    lattice(c, (sy, sx), near & ~seat, far, heavy & ~seat, shade)
    c.mid[sy, sx][seat] = SEAT
    c.shade[sy, sx][seat] = 0.95
    c.ao[sy, sx][seat] = 1.0


def paint_running_gear(c):
    x, y, w, h = SHEET.rects["wheel"]
    d = R["wheel"][2]
    c.paint(x - 2, x + w + 2, y - 2, y + h + 2, mid=RUBBER, shade=1.0, ao=1.0, height=0.0)
    cx, cy = x + w / 2.0, y + h / 2.0
    c.disc(cx, cy, 0.9 * WHEEL_R * d, mid=RUBBER, shade=1.25)
    c.disc(cx, cy, 0.040 * d, mid=HUB, shade=1.0, height=0.002)
    c.disc(cx, cy, 0.031 * d, mid=HUB, shade=0.62, height=0.0)
    for k in range(5):
        a = 2 * math.pi * k / 5 + 0.3
        c.stroke((cx, cy), (cx + 0.031 * d * math.cos(a), cy + 0.031 * d * math.sin(a)), 3.2,
                 mid=HUB, shade=0.95, height=0.001)
    c.disc(cx, cy, 0.012 * d, mid=FRAME, shade=0.9, height=0.003)
    # far tiers' leg and castor in one: the wheel at the foot, the fork, the tube
    sy, sx, u, v = rect_field(c, "leg")
    r = np.hypot(u - 0.065, v - WHEEL_R)
    c.mid[sy, sx] = np.where(r < 0.024, HUB, np.where(v < 0.118, RUBBER, FRAME))
    c.shade[sy, sx] = np.where(v < 0.118, np.where(r > 0.056, 0.6, 0.95),
                               np.where(np.abs(u - 0.065) > 0.017, 0.38, 1.0))
    x, y, w, h = SHEET.rects["handle"]
    c.paint(x - 2, x + w + 2, y - 2, y + h + 2, mid=GRIP, shade=1.0, ao=1.0, height=0.0)
    for a, b in ((-0.01, 0.050), (0.550, 0.61)):
        c.paint(x + a * PPM, x + b * PPM, y - 2, y + h + 2, mid=BLACK, shade=1.0)
    c.paint(x + 0.40 * PPM, x + 0.475 * PPM, y - 2, y + h + 2, mid=BLACK, shade=1.3)
    # far tiers' handle with what lies before it: the brackets, the hinge wires
    sy, sx, u, v = rect_field(c, "far_handle")
    arm = np.abs(np.abs(u - 0.30) - 0.262) < 0.016
    lattice(c, (sy, sx), wires(u - 0.30, 0.030, 0.006, 0.5) & (np.abs(u - 0.3) < FLAP_X),
            np.zeros(u.shape, bool), v < 0.012, 0.9)
    bar = v > 0.085
    end = (np.abs(u - 0.30) > 0.25) | (np.abs(u - 0.4375) < 0.0375)
    c.mid[sy, sx] = np.where(bar, np.where(end, BLACK, GRIP), np.where(arm, BLACK, c.mid[sy, sx]))
    c.shade[sy, sx] = np.where(bar | arm, 1.0, c.shade[sy, sx])
    c.ao[sy, sx] = np.where(bar | arm, 1.0, c.ao[sy, sx])
    c.height[sy, sx] = np.where(bar | arm, 0.0, c.height[sy, sx])


def paint_shelter(c):
    """The roof's sheet, the sign, and a row of trolleys for the far tiers."""
    sy, sx, u, v = rect_field(c, "roof")
    j = np.abs(u[..., None] - (np.array(FRAMES) + ROOF_Y)).min(-1)       # cover strips
    rib = 0.5 + 0.5 * np.cos(2 * np.pi * v / 0.125)
    c.mid[sy, sx] = ROOF
    c.shade[sy, sx] = np.where(j < 0.030, 1.06, np.where(j < 0.045, 0.80, 0.97 + 0.03 * rib))
    c.height[sy, sx] = np.where(j < 0.030, 0.006, 0.004 * rib)
    x, y, w, h = SHEET.rects["sign"]
    d = R["sign"][2]
    c.paint(x - 2, x + w + 2, y - 2, y + h + 2, mid=POST, shade=1.0, ao=1.0, height=0.0)
    c.paint(x + 1.5, x + w - 1.5, y + 1.5, y + h - 1.5, mid=FACE, shade=1.0)
    lettering.text(c, "KÄRRYT", x + 0.32 * d, y + 0.085 * d, 0.095 * d, 2.3, INK, 0.13, shade=1.0)
    # a trolley: handle, basket, frame and castors
    q = [(0.045, 0.215), (0.075, 0.215), (0.115, 0.105), (0.225, 0.105)]
    b = [(0.082, 0.195), (0.245, 0.180), (0.225, 0.130), (0.104, 0.130)]
    for a, e in list(zip(q, q[1:])) + list(zip(b, b[1:])):
        c.stroke((x + a[0] * d, y + a[1] * d), (x + e[0] * d, y + e[1] * d), 1.9, mid=INK, shade=1.0)
    for a in (0.125, 0.215):
        c.disc(x + a * d, y + 0.068 * d, 0.019 * d, mid=INK, shade=1.0)

    # the row from the side, y = 0 at u = 0.02, down to the ground
    sy, sx, u, v = rect_field(c, "far_row")
    y = u - 0.02
    n = max(k for _, k in ROWS)
    last = (n - 1) * PITCH
    foot = np.where(y < last + RB[0], RB[1] + 0.02,
                    RB[1] + (y - last - RB[0]) * (FB[1] - RB[1]) / (FB[0] - RB[0]))
    lean = y - RT[0] - (RT[1] - v) * (RB[0] - RT[0]) / (RT[1] - RB[1])
    step = np.where(lean < last + 0.02, np.abs((lean / PITCH + 0.5) % 1.0 - 0.5) * PITCH, 1.0)
    basket = v > foot
    bands = np.abs(((v - foot) / 0.082 + 0.5) % 1.0 - 0.5) * 0.082 < 0.006
    c.mid[sy, sx] = np.where(basket, WIRE, GAP)
    c.shade[sy, sx] = np.where(basket, np.where((step < 0.010) | (v > 0.905), 0.85, np.where(
        bands, 0.62, 0.40)), 0.55)
    c.ao[sy, sx] = np.where(basket, 0.8, 0.5)
    x, y0, w, h = SHEET.rects["far_row"]
    d = R["far_row"][2]
    clip = (x - 2, y0 - 2, w + 4, h + 4)
    for k in range(n):
        o = x + (0.02 + k * PITCH) * d
        fy, ry = FRONT_WHEEL[1] * d, REAR_WHEEL[1] * d
        c.stroke((o + fy, y0 + 0.09 * d), (o + KNEE[1] * d, y0 + KNEE[2] * d), 1.5, mid=FRAME,
                 shade=0.45, clip=clip)
        c.stroke((o + ry, y0 + 0.09 * d), (o + 0.50 * d, y0 + 0.32 * d), 1.7, mid=FRAME, shade=0.7,
                 clip=clip)
        for a in (fy, ry):
            c.disc(o + a, y0 + WHEEL_R * d, WHEEL_R * d, mid=RUBBER, shade=0.9)
            c.disc(o + a, y0 + WHEEL_R * d, 0.028 * d, mid=HUB, shade=0.9)

    # the handles from above, one bar a trolley over the shaded flaps
    sy, sx, u, v = rect_field(c, "far_deck")
    q = (u / PITCH) % 1.0 * PITCH
    bar = q < 0.085                          # wider than it is, for it is seen edge on
    c.mid[sy, sx] = np.where(bar, np.where(np.abs(v - 0.30) > 0.25, BLACK, GRIP), WIRE)
    c.shade[sy, sx] = np.where(bar, 1.0, 0.14)


def paint(ss=atlas.SS):
    c = atlas.Canvas(SHEET.size, ss, SHEET.ppm)
    YT.strip(c, SHEET, "frame", 5, tone=0.0, grain=0.03, knots=0.0, arris=0.0)
    paint_baskets(c)
    paint_rows(c)
    paint_running_gear(c)
    YT.strip(c, SHEET, "post", 9, tone=0.0, grain=0.02, knots=0.0, arris=0.0)
    paint_shelter(c)
    atlas.paint_patches(c, SHEET.patches, {
        "steel": (FRAME, 1.0, 1.0), "dark": (FRAME, 0.35, 0.6), "black": (BLACK, 1.0, 0.9),
        "gap": (GAP, 0.9, 0.5), "post": (POST, 0.95, 1.0)})
    w = weathering.Weather(c, clean=(), steel=(WIRE, FRAME, HUB, POST, ROOF))
    n = SHEET.size
    w.add("D", 0, n, 0, n, lambda Y, X, nz: 0.05 + 0.10 * nz("blotch"),
          (WIRE, FRAME, GRIP, SEAT, HUB))
    w.add("R", 0, n, 0, n, lambda Y, X, nz: 0.10 * nz("speck") + 0.05 * nz("big") ** 2,
          (WIRE, FRAME))
    w.add("D", 0, n, 0, n, lambda Y, X, nz: 0.06 + 0.10 * nz("blotch"), (RUBBER,))
    w.add("D", 0, n, 0, n, lambda Y, X, nz: 0.06 + 0.10 * nz("blotch"), (POST, FACE))
    w.add("D", 0, n, 0, n, lambda Y, X, nz: 0.10 + 0.20 * nz("blotch") + 0.10 * nz("speck"),
          (ROOF,))
    c.pad()
    return c


def check_layout():
    out = SHEET.problems()
    if abs(row_length(ROW) - 2.17) > 1e-6:
        out.append("the row is not 2.17 m long")
    shrink = (RT[2] - FT[2]) / (FT[0] - RT[0]) * PITCH
    if shrink < WALL + 0.004:
        out.append("a nested basket's side touches the one outside it")
    return out


def layout_module(piece):
    """What yard_timber's export() and Prop read of an asset's atlas module."""
    return types.SimpleNamespace(
        ASSET=piece, SHEET=SHEET, VARIANTS=PIECES[piece],
        DEFAULT_VARIANT=next(iter(PIECES[piece])),
        FIXED=FIXED, SURFACE=SURFACE, CLEAN=(GAP, WIRE), paint=paint, check_layout=check_layout)


def export(asset_dirs):
    """The family's maps, into each piece's export/ under its name: its own
    variants' albedos, and the one ORM and normal map."""
    written = []
    for d in asset_dirs:
        piece = os.path.basename(os.path.normpath(d))
        if piece not in PIECES:
            raise ValueError("%s is not one of %s" % (d, ", ".join(PIECES)))
        written += YT.export(layout_module(piece), os.path.join(d, "export"))
    return written


# ================================================================ geometry
# Inside Blender only: closed solids, joined without a boolean by
# yard_timber.Prop, which checks each tier closed and triangulates it.
def sliver(K, a, da, b, db, uv):
    """A tapered bar in four triangles: from *a* with an edge of half length
    *da* to *b* with an edge of half length *db*, the two edges crossing. A
    closed solid for the far tiers' legs, castors and posts."""
    A = [YT._add(a, YT._mul(da, q)) for q in (-1, 1)]
    C = [YT._add(b, YT._mul(db, q)) for q in (-1, 1)]
    B = K.new()
    for f in ((A[0], A[1], C[0]), (A[1], A[0], C[1]), (C[0], C[1], A[0]), (C[1], C[0], A[1])):
        B.face(f, uv)
    return B


def castor_wheel(K, at_, r, t, n, uv):
    """A wheel across X round the point *at_*, *r* in radius with a corner on
    the ground, thickest (half *t*) at its hub: 2 n triangles."""
    B = K.new()
    ring = [YT._add(at_, (0.0, r * math.sin(q), -r * math.cos(q)))
            for q in (2 * math.pi * k / n for k in range(n))]
    for s in (-1, 1):
        for q in range(n):
            B.face([ring[q], ring[(q + 1) % n], YT._add(at_, (s * t, 0.0, 0.0))], uv)
    return B


class Trolleys:
    """Solids of trolleys nested in a row whose first handle backs onto y0,
    on the line x."""

    def __init__(self, K, x, y0):
        self.K, self.x, self.y0 = K, x, y0

    def P(self, k, x, y, z):
        return (self.x + x, self.y0 + k * PITCH + y, z)

    def fn(self, name, k, f):
        """A UV function on region *name*: *f(x, y, z)* in trolley *k*'s
        frame gives metres in the region."""
        def uv(co):
            return at(name, *f(co[0] - self.x, co[1] - self.y0 - k * PITCH, co[2]))
        return uv

    def side_uv(self, k):
        return self.fn("side", k, lambda x, y, z: (y - SIDE0[0], z - SIDE0[1]))

    def nose_uv(self, k):
        return self.fn("nose", k, lambda x, y, z: (0.21 + x, z - FB[1] + 0.005))

    def floor_uv(self, k):
        return self.fn("floor", k, lambda x, y, z: (y - 0.17, 0.235 + x))

    def bar(self, a, b, r, n, uv, end="steel", phase=0.0, side=(1.0, 0.0, 0.0)):
        """A straight bar with *uv(s, q)*: *s* metres along, *q* 0..1 round."""
        d = YT._unit(YT._add(b, YT._mul(a, -1.0)))
        e = YT._unit(YT._add(side, YT._mul(d, -YT._dot(side, d))))
        g = YT._cross(d, e)
        rings = []
        for p in (a, b):
            rings.append([YT._add(p, YT._mul(e, r * math.cos(t)), YT._mul(g, r * math.sin(t)))
                          for t in ((q + phase) * 2 * math.pi / n for q in range(n))])
        B, L = self.K.new(), math.dist(a, b)
        for q in range(n):
            j = (q + 1) % n
            B.face([rings[0][q], rings[0][j], rings[1][j], rings[1][q]],
                   [uv(0, q / n), uv(0, (q + 1) / n), uv(L, (q + 1) / n), uv(L, q / n)],
                   smooth=True)
        for ring in rings:
            B.face(ring, self.K.patch(end))
        return B

    def tube(self, a, b, n=3, r=TUBE_R, **kw):
        y0, h = SHEET.rows["frame"]
        u0 = self.K.start(a, b)
        return self.bar(a, b, r, n, lambda s, q: ((u0 + s) * PPM, y0 + h * q), **kw)

    def handle(self, k, n):
        y, z = HANDLE
        # a corner at the back, so every tier keeps the plan bounds
        return self.bar(self.P(k, -HANDLE_X, y, z), self.P(k, HANDLE_X, y, z), HANDLE_R, n,
                        lambda s, q: at("handle", s, 0.09 * q), end="black", side=(0, -1.0, 0))

    def arms(self, k):
        """The handle's two brackets: a sliver from the bar to the rim."""
        return [sliver(self.K, self.P(k, s * 0.263, HANDLE[0] + 0.004, HANDLE[1] - 0.004),
                       (0.013, 0.0, 0.0), self.P(k, s * 0.2605, RT[0] + 0.030, RT[1] - 0.027),
                       (0.0, 0.0, 0.023), self.K.patch("black")) for s in (-1, 1)]

    def basket(self, k):
        """One open tub: walls that thin to the back edge, a rim, no lid."""
        def corner(c, s, dy=0.0, dz=0.0, dx=0.0):
            return self.P(k, s * (c[2] - dx), c[0] - dy, c[1] + dz)
        L, M = -1, 1
        rt, rb, ft, fb = ({s: corner(c, s) for s in (L, M)} for c in (RT, RB, FT, FB))
        fi = {s: corner(FT, s, dy=WALL, dx=WALL) for s in (L, M)}
        gi = {s: corner(FB, s, dy=WALL, dz=WALL, dx=WALL) for s in (L, M)}
        B = self.K.new()
        side, nose, floor = self.side_uv(k), self.nose_uv(k), self.floor_uv(k)
        for s in (L, M):
            B.face([rt[s], rb[s], fb[s], ft[s]], side)
            B.face([rt[s], rb[s], gi[s], fi[s]], side)
            B.face([rt[s], ft[s], fi[s]], self.K.patch("steel"))
        B.face([rb[L], rb[M], fb[M], fb[L]], floor)
        B.face([rb[L], rb[M], gi[M], gi[L]], floor)
        B.face([fb[L], fb[M], ft[M], ft[L]], nose)
        B.face([gi[L], gi[M], fi[M], fi[L]], nose)
        B.face([ft[L], ft[M], fi[M], fi[L]], self.K.patch("steel"))
        return B

    def flap_uv(self, k, shut):
        (y0, z0), (y1, z1) = SHUT if shut else LIFTED
        d = math.hypot(y1 - y0, z1 - z0)
        return self.fn("flap", k, lambda x, y, z: (
            0.24 + x, 0.428 - math.hypot(y - y0, z - z0) * 0.424 / d))

    def flap(self, k, shut):
        (y0, z0), (y1, z1) = SHUT if shut else LIFTED
        t = 0.010
        d = math.hypot(y1 - y0, z1 - z0)
        n = (0.0, (z1 - z0) / d * t, -(y1 - y0) / d * t)
        fn = self.flap_uv(k, shut)
        tri = [self.P(k, -FLAP_X, y0, z0), self.P(k, -FLAP_X, y1, z1),
               YT._add(self.P(k, -FLAP_X, y0, z0), n)]
        return self.K.extrude(tri, (2 * FLAP_X, 0.0, 0.0),
                              [fn, fn, self.K.patch("steel")], self.K.patch("steel"),
                              self.K.patch("steel"))

    def wheel(self, k, x, y, n=6):
        fn = self.fn("wheel", k, lambda px, py, pz: (0.065 + py - y, 0.065 + pz - WHEEL_R))
        return castor_wheel(self.K, self.P(k, x, y, WHEEL_R), WHEEL_R, WHEEL_T, n, fn)

    def gear(self, k, last):
        """Four castors and the legs from them to the basket. The row's end
        castors, seen on their own, are rounder."""
        out = []
        front, rear = 8 if k == last else 6, 8 if k in (0, 1, last) else 6
        top = 0.088
        for s in (-1, 1):
            fx, fy = FRONT_WHEEL
            rx, ry = REAR_WHEEL
            foot, knee = self.P(k, s * fx, fy, top), self.P(k, s * KNEE[0], KNEE[1], KNEE[2])
            meet = tuple(lerp(a, b, 1.0 - JOINT) for a, b in zip(foot, knee))
            out += [self.tube(foot, knee), self.tube(self.P(k, s * rx, ry, top), meet),
                    self.wheel(k, s * fx, fy, front), self.wheel(k, s * rx, ry, rear)]
        return out

    def full(self, n):
        out = []
        for k in range(n):
            out += [self.basket(k), self.flap(k, k == 0), self.handle(k, 4)]
            out += self.arms(k) + self.gear(k, n - 1)
        return out

    # ------------------------------------------------- the row as one tub
    def hull(self, n, well):
        """The nested baskets as one tub under one lattice: open from the
        front trolley's flap on with *well*, else closed, its top painted."""
        last = (n - 1) * PITCH
        yw = LIFTED[1][0]
        q = (yw - RT[0]) / (FT[0] - RT[0])
        C = (yw + last, lerp(RT[1], FT[1], q), lerp(RT[2], FT[2], q))

        def two(c, dy=0.0, dx=0.0, dz=0.0):
            return [self.P(0, s * (c[2] - dx), c[0] + dy, c[1] + dz) for s in (-1, 1)]
        A0, B0 = two(RT), two(RB)
        A1, B1 = two(RT, last), two(RB, last)
        # the painted row is six long: a longer one starts with a piece of it
        more = (n - ROW) * PITCH
        A2, B2 = (two(RT, more), two(RB, more)) if n > ROW else (A0, B0)
        F, G, W = two(FT, last), two(FB, last), two(C)
        B = self.K.new()
        def maps(j):
            return (self.fn("row_side", j, lambda x, y, z: (y - RT[0] + 0.01, z - SIDE0[1])),
                    self.fn("row_top", j, lambda x, y, z: (y - RT[0] + 0.01, 0.265 + x)))
        side, top = maps(n - ROW)
        nose, dark = self.nose_uv(n - 1), self.K.patch("dark")
        for s in (0, 1):
            B.face([A2[s], B2[s], B1[s], A1[s]], side)
            if n > ROW:
                B.face([A0[s], B0[s], B2[s], A2[s]], maps(0)[0])
            B.face([A1[s], B1[s], G[s], F[s]] + ([W[s]] if well else []), side)
        if n > ROW:
            B.face([B0[0], B0[1], B2[1], B2[0]], dark)
            B.face([A0[0], A0[1], A2[1], A2[0]], maps(0)[1])
        B.face([B2[0], B2[1], B1[1], B1[0]], dark)
        B.face([B1[0], B1[1], G[1], G[0]], dark)
        B.face([G[0], G[1], F[1], F[0]], nose)
        B.face([A0[0], A0[1], B0[1], B0[0]], self.flap_uv(0, True))
        B.face([A2[0], A2[1], A1[1], A1[0]], top)
        if not well:
            B.face([A1[0], A1[1], F[1], F[0]], top)
            return B
        B.face([A1[0], A1[1], W[1], W[0]], top)
        w, k = WALL, n - 1
        Fi, Gi = two(FT, last - w, w), two(FB, last - w, w, w)
        Hi = two((C[0] + 0.05, lerp(RB[1], FB[1], 0.30) + w, lerp(RB[2], FB[2], 0.30)), 0.0, w)
        for s in (0, 1):
            B.face([W[s], F[s], Fi[s]], self.K.patch("steel"))
            B.face([W[s], Hi[s], Gi[s], Fi[s]], self.side_uv(k))
        B.face([F[0], F[1], Fi[1], Fi[0]], self.K.patch("steel"))
        B.face([Gi[0], Gi[1], Fi[1], Fi[0]], nose)
        B.face([Hi[0], Hi[1], Gi[1], Gi[0]], self.floor_uv(k))
        B.face([W[0], W[1], Hi[1], Hi[0]], self.fn("nose", k, lambda x, y, z: (
            0.21 + 0.85 * x, (z - Hi[0][2]) * 0.24 / (W[0][2] - Hi[0][2]))))
        return B

    def nested_nose(self, k):
        """The nose of a trolley pushed into the front one: a wedge."""
        z0 = FB[1] + 0.05
        B0 = lerp(FB[2], FT[2], 0.2) - 0.012
        y = lerp(FB[0], FT[0], 0.2)
        sec = [(FT[0], FT[1]), (FT[0] - WALL, FT[1]), (y, z0)]
        L = [self.P(k, -(FT[2] if j < 2 else B0), a, b) for j, (a, b) in enumerate(sec)]
        M = [self.P(k, (FT[2] if j < 2 else B0), a, b) for j, (a, b) in enumerate(sec)]
        steel, nose = self.K.patch("steel"), self.nose_uv(k)
        return self.K.loft([L, M], [[steel, nose, nose]], steel, steel)

    def far_handle(self, k):
        """The bar and the brackets under it as one three-sided bar."""
        y, z, r = HANDLE[0], HANDLE[1], HANDLE_R
        sec = [(y - r, z - 0.004), (y + 0.004, z + r), (RT[0] + 0.012, RT[1] + 0.004)]
        L = [self.P(k, -HANDLE_X, a, b) for a, b in sec]
        M = [self.P(k, HANDLE_X, a, b) for a, b in sec]

        def band(v0, v1, y0, y1):
            return self.fn("far_handle", k, lambda x, y, z: (
                0.30 + x, lerp(v0, v1, (y - y0) / (y1 - y0))))
        return self.K.loft([L, M], [[band(0.13, 0.10, sec[0][0], sec[1][0]),
                                     band(0.11, 0.0, sec[1][0], sec[2][0]),
                                     band(0.11, 0.0, sec[0][0], sec[2][0])]],
                           self.K.patch("black"), self.K.patch("black"))

    def sliver(self, k, x, y, x1, y1, z1):
        """Leg and castor in four triangles: at the foot an edge as long as
        the wheel is wide, square to the leg, across the top one as wide as
        the tube."""
        d = math.hypot(y1 - y, z1 - WHEEL_R)
        e = ((y1 - y) / d, (z1 - WHEEL_R) / d)          # up the leg, in y and z
        half = 0.043
        low = (y - 0.035 * e[0], half * abs(e[0]))
        fn = self.fn("leg", k, lambda px, py, pz: (
            0.065 + (py - low[0]) * e[1] - (pz - low[1]) * e[0],
            WHEEL_R - 0.035 + (py - low[0]) * e[0] + (pz - low[1]) * e[1]))
        return sliver(self.K, self.P(k, x, *low), (0.0, half * e[1], -half * e[0]),
                      self.P(k, x1, y1, z1), (0.017, 0.0, 0.0), fn)

    def slivers(self, n, step=1, sides=(-1, 1)):
        """Every front leg and, *step* apart, the rear ones that join them, on
        the row's *sides*; the last trolley's on both."""
        out = []
        (fx, fy), (rx, ry) = FRONT_WHEEL, REAR_WHEEL
        t = 1.0 - JOINT
        meet = (lerp(fx, KNEE[0], t), lerp(fy, KNEE[1], t), lerp(0.09, KNEE[2], t))
        for k in range(n):
            for s in (-1, 1) if k == 0 else sides:
                out.append(self.sliver(k, s * fx, fy, s * KNEE[0], KNEE[1], KNEE[2]))
                if k % step == 0:
                    out.append(self.sliver(k, s * rx, ry, s * meet[0], *meet[1:]))
        return out

    def merged(self, n, sides=(-1, 1)):
        noses = [k for k in range(n - 1) if FT[0] + k * PITCH > (n - 1) * PITCH + LIFTED[1][0]]
        return ([self.hull(n, True)] + [self.nested_nose(k) for k in noses]
                + [self.far_handle(k) for k in range(n)] + self.slivers(n, 1, sides))

    def far(self, n):
        return ([self.hull(n, False)] + [self.far_handle(k) for k in range(n)]
                + self.slivers(n, 2))

    def block(self, n, deck):
        """A row in a shelter's shade: the baskets one closed block, under it a
        narrower dark one with the legs painted on, and with *deck* the
        handles as one low slab."""
        last, x = (n - 1) * PITCH, 0.268
        # the painted row is twelve long and ends at its nose
        skip = max(k for _, k in ROWS) - n
        side = self.fn("far_row", -skip, lambda px, y, z: (y + 0.02, z))
        sec = [(RT[0], RT[1]), (RB[0], RB[1]), (last + FB[0], RB[1] + 0.06), (last + FT[0], FT[1])]
        w = 0.19
        legs = [(0.12, 0.0), (last + 0.93, 0.0), (last + 0.45, RB[1] + 0.02),
                (0.24, RB[1] + 0.02)]
        top = self.fn("row_top", n - ROW, lambda px, y, z: (y - RT[0] + 0.01, 0.265 + px))
        flat = self.fn("far_deck", 0, lambda px, y, z: (y, 0.30 + px))
        out = [self.K.extrude([self.P(0, -x, a, b) for a, b in sec], (2 * x, 0.0, 0.0),
                              [self.flap_uv(0, True), self.K.patch("gap"), self.nose_uv(n - 1), flat if not deck else top],
                              side, side),
               self.K.extrude([self.P(0, -w, a, b) for a, b in legs], (2 * w, 0.0, 0.0),
                              self.fn("far_row", 0, lambda px, y, z: (1.42 + px, z)), side, side)]
        if deck:
            z0, z1 = RT[1] - 0.03, HANDLE[1] + 0.008
            sec = [(0.0, z1 - 0.012), (0.06, z0), (last + 0.10, z0), (last + 0.035, z1)]
            out.append(self.K.extrude([self.P(0, -HANDLE_X, a, b) for a, b in sec],
                                      (2 * HANDLE_X, 0.0, 0.0),
                                      [self.K.patch("black"), self.K.patch("gap"),
                                       self.K.patch("black"), flat],
                                      self.fn("far_deck", 0, lambda px, y, z: (y, 0.30)),
                                      self.fn("far_deck", 0, lambda px, y, z: (y, 0.30))))
        return out


def shelter(K, level):
    """Frames, rails, roof, rear panel and sign, and the two rows in it."""
    def under(x):
        """The roof's underside over *x*: it falls toward +X."""
        return ROOF_Z - ROOF_T - ROOF_FALL * (x + ROOF_X) / (2 * ROOF_X)
    out = []
    for x, n in ROWS:
        T = Trolleys(K, x, NOSE_Y - row_length(n))
        out += (T.merged(n, (-1 if x < 0 else 1,)) if level == 0 else T.block(n, level == 1))
    T = Trolleys(K, 0.0, 0.0)
    y0, h = SHEET.rows["post"]

    def bar3(a, b, r, side):
        return T.bar(a, b, r, 3, lambda s, q: (s * PPM, y0 + h * q), end="post", side=side)
    # past LOD0 the rear panel's edges stand for the last frame
    for y in FRAMES if level == 0 else FRAMES[:-1]:
        for s in (-1, 1):
            foot, head = (s * POST_X, y, 0.0), (s * POST_X, y, under(s * POST_X) + 0.015)
            if level == 2:
                # two pixels wide where it is seen: four triangles, an edge at each end
                out.append(sliver(K, foot, (0.0, 0.045, 0.0), head, (0.040, 0.0, 0.0),
                                  K.patch("post")))
                continue
            out.append(K.board("post", foot, head, (s, 0, 0), POST_W, POST_T, end="post")
                       if level == 0 else bar3(foot, head, 0.034, (s, 0, 0)))
        if level == 0:
            a, b = -POST_X + 0.018, POST_X - 0.018
            out.append(K.board("post", (a, y, under(a) - 0.024), (b, y, under(b) - 0.024),
                               (0, 0, 1), 0.040, 0.060, cuts=((1, 0, 0), (1, 0, 0)), end="post"))
    for s in (-1, 1):
        for z in RAILS if level == 0 else RAILS[1:] if level == 1 else RAILS[2:]:
            x = s * (POST_X - POST_T / 2 - 0.008)
            a, b = (x, FRAMES[0] + 0.01, z), (x, FRAMES[-1] - 0.01, z)
            out.append(K.board("post", a, b, (s, 0, 0), 0.050, 0.022, end="post")
                       if level == 0 else bar3(a, b, 0.030, (-s, 0, 0)))
    # the roof, its slope across the rows
    top = [(-ROOF_X, ROOF_Z), (ROOF_X, ROOF_Z - ROOF_FALL)]
    sec = [(x, z - d) for d, pts in ((ROOF_T, top), (0.0, top[::-1])) for x, z in pts]
    sheet = SHEET.rects["roof"]

    def roof(co):
        d = R["roof"][2]
        return sheet[0] + (co[1] + ROOF_Y) * d, sheet[1] + (co[0] + ROOF_X) * d
    out.append(K.extrude([(x, -ROOF_Y, z) for x, z in sec], (0.0, 2 * ROOF_Y, 0.0),
                         [roof, K.patch("post"), roof, K.patch("post")],
                         K.patch("post"), K.patch("post")))
    # the rear panel, the same sheet on end
    x = POST_X - 0.012 if level == 0 else POST_X + 0.018
    y1 = FRAMES[-1]

    def panel(co):
        d = R["roof"][2]
        return sheet[0] + (co[2] + 0.05) * d, sheet[1] + (co[0] + ROOF_X) * d
    out.append(K.extrude([(-x, y1 - 0.012, 0.10), (x, y1 - 0.012, 0.10),
                          (x, y1 - 0.012, under(x) + 0.01), (-x, y1 - 0.012, under(-x) + 0.01)],
                         (0.0, 0.024, 0.0), K.patch("post"), panel, panel))
    face = SHEET.rects["sign"]
    d = R["sign"][2]
    back = K.patch("post")
    front = -ROOF_Y + 0.012

    def art(co):
        return face[0] + (co[0] + SIGN_X) * d, face[1] + (co[2] - SIGN_Z[0]) * d
    sec = [(front, SIGN_Z[0]), (front, SIGN_Z[1]), (front + 0.024, SIGN_Z[1]),
           (front + 0.024, SIGN_Z[0])][:4 if level == 0 else 3]
    out.append(K.extrude([(-SIGN_X, a, b) for a, b in sec], (2 * SIGN_X, 0.0, 0.0),
                         [art] + [back] * (len(sec) - 1), back, back))
    return out


def parts(K, piece, level):
    if piece != "ostoskarryt_rivi":
        return shelter(K, level)
    y0 = -row_length(ROW) / 2.0
    T = Trolleys(K, 0.0, y0)
    return (T.full, T.merged, T.far)[level](ROW)


def footprint(piece):
    """The rectangle round the castors' contact, or the shelter's posts'."""
    if piece != "ostoskarryt_rivi":
        x, y = POST_X + POST_T / 2, FRAMES[-1] + POST_W / 2
        return [(-x, -y), (x, -y), (x, y), (-x, y)]
    y0 = -row_length(ROW) / 2.0
    x = REAR_WHEEL[0] + WHEEL_T
    a, b = y0 + REAR_WHEEL[1] - 0.02, y0 + (ROW - 1) * PITCH + FRONT_WHEEL[1] + 0.02
    return [(-x, a), (x, a), (x, b), (-x, b)]


def piece_prop(here, piece):
    P = YT.Prop(here, layout_module(piece), lambda level: parts(P.kit, piece, level),
                footprint(piece))
    return P


if __name__ == "__main__":
    if len(sys.argv) > 2 and sys.argv[1] == "export":
        for path in export(sys.argv[2:]):
            print(path)
    elif sys.argv[1:] == ["check"]:
        print(check_layout() or "layout ok: %d of %d rows" % (SHEET.used, SHEET.size))
    else:
        print(__doc__)
