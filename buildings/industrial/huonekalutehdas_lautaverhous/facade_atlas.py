# SPDX-License-Identifier: GPL-3.0-or-later

"""Albedo, ORM, normal and emission atlas, and shared layout, for
huonekalutehdas_lautaverhous.

Run standalone to bake the textures into export/:

    python3 facade_atlas.py export

build.py imports this module for every number the mesh and the atlas share:
the plan, every height, opening sizes, region rectangles.

The sheet, in rows from the bottom:

    y   6 .. 326   BOARDS         the walls' painted vertical boards, 16 m that
                                  wrap in U, V the height from the ground: the
                                  plinth, the boards, a drip board at 2.70 m.
                                  80 boards, each its own tone; build.py starts
                                  every 4 m of wall at another board, over and
                                  under the drip board apart, so no wall shows
                                  the 16 m repeat
    y 332 .. 530   unique         silo sheet, board door, dock shelter, entrance,
                                  steel door, board stacks' ends, silo cone,
                                  cyclone, roof fan
    y 538 .. 634   unique         window, stacks' sides, the store's inside, the
                                  dock's concrete, louvre, corner board, and the
                                  LOD3 silo, composed like the walls below
    y 642 .. 690   unique         the sign on its boards, the canopy's fascia
                                  with the lamp
    y 700 .. 812   ROOF, EAVE     bands tiling in U
    y 824 .. 1020  floor slabs, flat patches, and LOD3's walls: whole walls with
                   their openings, composed at 10-16 px a metre from the rest

Rasterising is scripts/atlas.py's, the letters scripts/lettering.py's, the
weather scripts/weathering.py's, placed by weather() below, the glass
scripts/glazing.py's, the slabs under the doors scripts/door_floor.py's.
"""

import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "scripts"))
import atlas  # noqa: E402
import door_floor as DF  # noqa: E402
import glazing  # noqa: E402
import lettering  # noqa: E402
import weathering  # noqa: E402

ASSET = "huonekalutehdas_lautaverhous"
ATLAS = 1024
PPM = 64.0
PAD = 2                 # rows a band or region paints beyond its own edge

# ------------------------------------------------------------------ plan
# Build frame: x left to right from the street, y from the front to the rear,
# the hall's front left corner at the origin.
MOD = 4.0
HX1, HY1 = 9 * MOD, 15.0                        # the hall
WX1, WY0 = 11.0, -11.0                          # the wing, its gable to the street
DOCK_X, DOCK_W, DOCK_OUT = 16.0, 4.2, 1.6       # the dock house, on the hall's front
SX1, SY0 = HX1 + 6.0, 5.0                       # the board store, to the hall's rear
SILO_X, SILO_Y, SILO_R = 44.28, (8.0, 12.0), 1.6

# ----------------------------------------------------------- heights (m)
Z_PLINTH, Z_DRIP = 0.40, 2.70
BOARD = 0.20                    # the boards' pitch
Z_BAND = 5.0                    # the board band's height
TAN = 0.25                      # both gable roofs, 1:4
EAVE, WEAVE = 4.8, 3.9          # the hall's and the wing's soffit at the wall
ROOF_T, SROOF_T = 0.20, 0.16
EAVE_OV, RAKE = 0.40, 0.40
LID = 0.08                      # how far a wall runs up into its roof slab
CORNER = 0.16                   # the white corner boards
STO_HI, STO_LO, STO_OV = 4.40, 3.80, 0.30       # the store's soffit, its eave
DOCK_Z = 1.20                   # the dock's floor
DOCK_LO, DOCK_HI = 4.30, 4.44   # the dock house's soffit at its face and the hall
W_FLOOR = 0.24                  # the wing's floor: two risers of 0.12

# ------------------------------------------------------------- openings
CASE = 0.12                     # the white casing round an opening
WIN, WIN_SILL = (2.4, 1.2), 1.20
ENT, ENT_LEAF = (1.20, 2.25), (1.00, 2.10)
WALK, WALK_LEAF = (1.10, 2.20), (0.96, 2.10)
BDOOR = (3.6, 3.6)
DOOR, SHELTER = (2.6, 2.6), (3.4, 3.1)
SHELTER_Z = DOCK_Z - 0.10       # the shelter's foot
LOUVRE, LOUVRE_Z = (1.44, 1.04), 3.30           # its casing included
WIN_D, ENT_D, WALK_D, BDOOR_D, DOOR_D = 0.12, 0.15, 0.15, 0.20, 0.15

FRONT_WIN = [22.0, 26.0, 30.0, 34.0]            # x along the hall's front
REAR_WIN = [2.0, 6.0, 10.0, 22.0, 26.0]         # x along its rear
DSIDE_AT, BASE_SIDE = 0.75, 1.0 / DOCK_OUT      # the dock's side door, from the hall
REAR_DOOR, REAR_LOUVRE = 14.0, (31.6, 34.0)
LEFT_WIN = [3.5, 7.5, 11.5]                     # y up the hall's left gable
RIGHT_WIN = 2.5                                 # y on its right one, before the store
BDOOR_Y = 7.1                                   # y of the board door, in the store
WGABLE_WIN = [2.4, 8.6]                         # x on the wing's gable
WLEFT_WIN = [-9.0, -5.4, -1.8]                  # y down the wing's outer side
WRIGHT_WIN = [-8.8, -5.2]                       # and its yard side

TEXT = "HUONEKALUTEHDAS"
SIGN_W, SIGN_H, SIGN_Z = 9.0, 0.72, 3.16        # the boards it stands on
CAP, STROKE, TRACK = 0.60, 0.105, 0.115         # m, m, em
SIGN_SHIFT = 5.0        # the board band's metre at the wing's front left corner
CANOPY_W, CANOPY_H = 2.6, 0.18

PILE_W, PILE_L, PACK = 1.2, 4.5, 1.0            # a pile of boards: packs of 1 m

# ---------------------------------------------------------------- regions
BAND_Y0 = 6.0
# name -> (x, y, w, h, pixels a metre)
A, B, C = 332, 538, 642
R = {
    "silo": (6, A, 160, 192, 48.0),
    "bdoor": (174, A, (BDOOR[0] + 2 * CASE) * 48, (BDOOR[1] + CASE) * 48, 48.0),
    "shelter": (366, A, SHELTER[0] * PPM, SHELTER[1] * PPM, PPM),
    "entry": (592, A, (ENT[0] + 2 * CASE) * PPM, (ENT[1] + CASE) * PPM, PPM),
    "walk": (692, A, (WALK[0] + 2 * CASE) * PPM, (WALK[1] + CASE) * PPM, PPM),
    "stack_e": (786, A, PILE_W * PPM, 3 * PACK * PPM, PPM),
    "cone": (872, A, 72, 72, 72 / 3.4),
    "cyc": (872, A + 80, 40, 64, 25.0),
    "fan_t": (872, A + 152, 38, 38, 38.0),
    "fan_s": (920, A + 152, 30, 18, 40.0),
    "win": (6, B, (WIN[0] + 2 * CASE) * PPM, (WIN[1] + 2 * CASE) * PPM, PPM),
    "stack_s": (184, B, PILE_L * 32, 3 * PACK * 32, 32.0),
    "inner": (336, B, 120, 96, 24.0),
    "base": (464, B, DOCK_W * PPM, DOCK_Z * PPM, PPM),
    "louvre": (741, B, LOUVRE[0] * PPM, LOUVRE[1] * PPM, PPM),
    "corner": (842, B, 10, 96, 96 / Z_BAND),
    "sign": (6, C, SIGN_W * PPM, SIGN_H * PPM, PPM),
    "canopy": (592, C, CANOPY_W * PPM, CANOPY_H * PPM, PPM),
}
ROOF_Y0, ROOF_ROWS = 700.0, 96.0
ROOF_RUN = HY1 / 2.0 + EAVE_OV                  # the hall's slope on the plan
EAVE_Y0, EAVE_ROWS = 804.0, ROOF_T * PPM
UNI_Y = 820.0
GUTTER_PX, GUTTER_R = 8, 0.06
PIPE_STRIP = (EAVE_Y0 + EAVE_ROWS - 6.2, EAVE_Y0 + EAVE_ROWS - 1.8)

FLOORS = {
    "bdoor": DF.Floor(698, 892, BDOOR[0], BDOOR_D, tread=1.8, spread=1.3),
    "walk": DF.Floor(940, 892, WALK[0], WALK_D),
}

PATCH_NAMES = ("blank", "case", "reveal", "dreveal", "sill", "trim", "soffit", "rubber",
               "steel", "tread", "riser", "slope", "conc", "conct", "galv", "galvd",
               "flash", "pine", "slab", "innerp", "drum", "canopyt")
PATCHES = {n: (698 + 24 * (i % 13), 930 + 24 * (i // 13), 16, 16)
           for i, n in enumerate(PATCH_NAMES)}

# ----------------------------------------------------------- material ids
(ID_BLANK, ID_WALL, ID_PLINTH, ID_CASE, ID_SASH, ID_GLASS, ID_SILL, ID_DOOR, ID_STEEL,
 ID_HANDLE, ID_BLACK, ID_ROOF, ID_GUTTER, ID_LETTER, ID_LAMP, ID_FLOOR, ID_RUBBER, ID_GALV,
 ID_INNER, ID_PINE, ID_PINE_E, ID_CONC, ID_MARK, ID_DDOOR) = range(24)

SURFACE = {
    ID_BLANK: (0.95, 0.0), ID_WALL: (0.72, 0.0), ID_PLINTH: (0.90, 0.0), ID_CASE: (0.58, 0.0),
    ID_SASH: (0.48, 0.0), ID_GLASS: (glazing.ROUGHNESS, 0.0), ID_SILL: (0.45, 0.2),
    ID_DOOR: (0.58, 0.0), ID_STEEL: (0.48, 0.60), ID_HANDLE: (0.32, 0.85),
    ID_BLACK: (0.95, 0.0), ID_ROOF: (0.50, 0.0), ID_GUTTER: (0.44, 0.60),
    ID_LETTER: (0.55, 0.0), ID_LAMP: (0.30, 0.0), ID_FLOOR: DF.SURFACE,
    ID_RUBBER: (0.88, 0.0), ID_GALV: (0.44, 0.60), ID_INNER: (0.88, 0.0),
    ID_PINE: (0.80, 0.0), ID_PINE_E: (0.86, 0.0), ID_CONC: (0.88, 0.0), ID_MARK: (0.60, 0.0),
    ID_DDOOR: (0.55, 0.0),
}

# --------------------------------------------------------------- palettes
VARIANTS = {
    "straw_yellow": {"wall": (196, 170, 112), "case": (226, 222, 210), "roof": (164, 167, 166),
                     "letter": (58, 43, 34), "door": (112, 86, 62)},
    "light_grey_boards": {"wall": (150, 154, 150), "case": (228, 227, 221),
                          "roof": (84, 87, 90), "letter": (46, 50, 54), "door": (84, 92, 98)},
    "dark_brown_boards": {"wall": (84, 66, 52), "case": (216, 204, 176), "roof": (160, 162, 160),
                          "letter": (222, 210, 182), "door": (138, 110, 78)},
}
DEFAULT_VARIANT = "straw_yellow"

FIXED = {
    ID_BLANK: (60, 60, 60), ID_PLINTH: (142, 141, 136), ID_GLASS: glazing.BASE,
    ID_HANDLE: (166, 166, 164), ID_BLACK: (26, 26, 27), ID_FLOOR: DF.COLOUR,
    ID_RUBBER: (36, 36, 38), ID_STEEL: (138, 142, 143), ID_GUTTER: (166, 170, 172),
    ID_GALV: (160, 165, 168), ID_INNER: (104, 88, 70), ID_PINE: (208, 166, 100),
    ID_PINE_E: (216, 176, 112), ID_CONC: (138, 137, 131), ID_MARK: (196, 196, 190),
    ID_DDOOR: (112, 118, 122), ID_SILL: (150, 153, 154), ID_LAMP: (222, 212, 190),
}
# the lamp over the entrance glows in its own warm white, which tells it from
# the glazing
EMIT = {ID_GLASS: (255, 255, 255), ID_LAMP: (255, 206, 140)}
LIT_FACTOR = (1.0, 0.92, 0.80)          # linear: a workshop's fluorescent tubes
ENTRY_GAIN = 1.25                       # linear, on the entrance's glass
BATTEN_H, CASE_H, LETTER_H = 0.020, 0.022, 0.035


def bled(name):
    x, y, w, h, _p = R[name]
    return x - PAD, x + w + PAD, y - PAD, y + h + PAD


# ============================================================= the boards
def paint_boards(c, X0, X1, Y0, Y1, u0, y0, mid=ID_WALL, seed=4, ppm=PPM):
    """Vertical boards with a batten over each joint, painted: every board and
    every batten its own tone. *u0* is the pixel where the band's board 0
    starts, *y0* the pixel of the ground."""
    c.paint(X0, X1, Y0, Y1, mid, 1.0, 1.0, height=0.0)
    sy, sx, Y, X = c.field(X0, X1, Y0, Y1)
    t = (X - u0) / (BOARD * ppm)
    k = np.floor(t).astype(np.int64) % 80
    j = np.floor(t + 0.5).astype(np.int64) % 80
    d = np.abs(t - np.floor(t + 0.5)) * BOARD           # metres from the joint
    batten = d < 0.025
    tone = 1.0 + 0.17 * (atlas.hash_unit(k, seed) - 0.5)
    lath = 1.04 + 0.12 * (atlas.hash_unit(j, seed + 50) - 0.5)
    c.shade[sy, sx] = np.where(batten, lath, tone)
    side = (d >= 0.025) & (d < 0.040)
    c.shade[sy, sx] *= np.where(side, 0.80, 1.0)
    c.ao[sy, sx] = np.where(side, 0.78, 1.0)
    c.height[sy, sx] = BATTEN_H * np.clip((0.028 - d) / 0.006, 0.0, 1.0)


def paint_wall_band(c):
    """The board band: plinth, boards, the drip board at Z_DRIP."""
    y0, top = BAND_Y0, BAND_Y0 + Z_BAND * PPM
    paint_boards(c, 0, ATLAS, y0 - PAD, top + PAD, 0.0, y0)
    yp = y0 + Z_PLINTH * PPM
    c.paint(0, ATLAS, y0 - PAD, yp, ID_PLINTH, 1.0, 1.0, height=-0.02)
    c.mul(0, ATLAS, yp - 3.0, yp, 0.74, ao=0.72)
    c.mul(0, ATLAS, y0 - PAD, y0 + 5, 0.90, ao=0.86)
    a, b = y0 + Z_DRIP * PPM, y0 + (Z_DRIP + 0.10) * PPM
    c.mul(0, ATLAS, a - 2.5, a, 0.70, ao=0.72)
    c.paint(0, ATLAS, a, b, ID_WALL, 1.05, 1.0, height=0.034)
    for q in range(4):                                      # its joints
        c.mul(q * 256 + 127.4, q * 256 + 128.6, a, b, 0.7)
    c.mul(0, ATLAS, b, b + 1.0, 0.86, ao=0.86)


def paint_sign(c):
    """HUONEKALUTEHDAS in painted wooden letters, on the wing's own boards."""
    x, y, w, h, p = R["sign"]
    s0 = (WX1 - SIGN_W) / 2.0
    X0, X1, Y0, Y1 = bled("sign")
    paint_boards(c, X0, X1, Y0, Y1, x - (s0 + SIGN_SHIFT) * p, y)
    cap, wt = CAP * p, STROKE * p
    wide = lettering.text_width(TEXT, cap, TRACK, wt)
    if wide + wt > w - 8:
        raise ValueError("the sign is %.0f px wide on a %d px strip" % (wide + wt, w))
    bx, by = x + (w - wide) / 2.0, y + (h - cap) / 2.0
    lettering.text(c, TEXT, bx + 0.6, by - 1.2, cap, wt + 1.6, None, TRACK - 1.6 / cap,
                   shade=0.72, ao=0.66)
    lettering.text(c, TEXT, bx, by, cap, wt, ID_LETTER, TRACK, shade=1.0, ao=1.0,
                   height=LETTER_H)


# ================================================================ bands
def paint_roof(c):
    """Long-run steel roofing, V from the eave to the ridge, a seam every
    0.5 m; the ridge's flashing at the top."""
    y0, y1 = ROOF_Y0 - PAD, ROOF_Y0 + ROOF_ROWS + PAD
    c.paint(0, ATLAS, y0, y1, ID_ROOF, 1.0, 1.0, height=0.0)
    sy, sx, _Y, X = c.field(0, ATLAS, y0, y1)
    d = np.abs((X % 32.0) - 16.0)
    c.height[sy, sx] = 0.032 * np.clip((2.4 - d) / 1.2, 0.0, 1.0)
    side = (d > 1.8) & (d < 4.2)
    c.shade[sy, sx] *= np.where(side, 0.84, 1.0)
    c.ao[sy, sx] = np.where(side, 0.82, 1.0)
    c.shade[sy, sx] *= 1.0 + 0.07 * (atlas.hash_unit(np.floor(X / 32.0).astype(np.int64), 21) - 0.5)
    c.mul(0, ATLAS, y0, ROOF_Y0 + 1.0, 0.86)
    r0 = ROOF_Y0 + ROOF_ROWS - 2.5
    c.paint(0, ATLAS, r0, y1, ID_ROOF, 0.92, 1.0, height=0.03)
    c.mul(0, ATLAS, r0 - 1.0, r0, 0.80, ao=0.84)


def paint_eave(c):
    """The eave's white fascia with its galvanised half-round gutter, a hanger
    every metre. The pipes, the ducts and the ladders sample the gutter."""
    y0, top = EAVE_Y0, EAVE_Y0 + EAVE_ROWS
    c.paint(0, ATLAS, y0 - PAD, top + PAD, ID_CASE, 1.0, 1.0, height=0.0)
    g0 = top - GUTTER_PX
    c.paint(0, ATLAS, g0, top + PAD, ID_GUTTER, 1.0, 1.0)
    sy, sx, Y, _X = c.field(0, ATLAS, g0, top)
    u = 2.0 * (Y - g0) / GUTTER_PX - 1.0
    c.height[sy, sx] = GUTTER_R * np.sqrt(np.clip(1.0 - u * u, 0.0, 1.0))
    c.paint(0, ATLAS, g0, g0 + 1, ID_GUTTER, 0.82, 0.86)
    for k, f in enumerate((0.84, 0.92)):
        c.mul(0, ATLAS, g0 - 1 - k, g0 - k, f, ao=0.86)
    sy, sx, _Y, X = c.field(0, ATLAS, g0 + 1, top)
    c.shade[sy, sx] *= np.where((X % 64.0) < 2.0, 0.80, 1.0)


# ================================================================ openings
def casing(c, name, foot=False):
    """The white casing round an opening's region, its joints and the shadow
    inside it; returns the opening's own rectangle in pixels."""
    x, y, w, h, p = R[name]
    e = CASE * p
    X0, X1, Y0, Y1 = bled(name)
    c.paint(X0, X1, Y0, Y1, ID_CASE, 1.0, 1.0, height=CASE_H)
    a, b, lo, hi = x + e, x + w - e, y + (0.0 if foot else e), y + h - e
    for r in ((X0, a, hi - 0.5, hi + 0.5), (b, X1, hi - 0.5, hi + 0.5)):
        c.mul(*r, 0.80)
    return a, b, lo, hi


def pane(c, x0, x1, y0, y1):
    c.paint(x0, x1, y0, y1, ID_GLASS, 1.0, 0.92, height=0.0)


def paint_window(c):
    """An ordinary painted window of two lights, each with a small top light."""
    a, b, lo, hi = casing(c, "win")
    x, _y, w, _h, _p = R["win"]
    c.paint(x - PAD, x + w + PAD, lo - 3.0, lo, ID_SILL, 1.0, 1.0, height=0.035)
    c.mul(x - PAD, x + w + PAD, lo - 4.5, lo - 3.0, 0.80, ao=0.80)
    c.paint(a, b, lo, hi, ID_SASH, 0.97, 0.95, height=0.0)
    m, bar = (a + b) / 2.0, lo + 0.70 * (hi - lo)
    for p0, p1 in ((a + 4.0, m - 3.0), (m + 3.0, b - 4.0)):
        pane(c, p0, p1, lo + 4.0, bar - 1.6)
        pane(c, p0, p1, bar + 1.6, hi - 4.0)
    c.mul(m - 0.5, m + 0.5, lo, hi, 0.70, ao=0.75)
    c.mul(a, b, hi - 1.5, hi, 0.84, ao=0.80)


def leaf_boards(c, a, b, y0, y1, step, shade=1.0, seed=31):
    """A boarded door leaf: upright boards *step* px wide."""
    c.paint(a, b, y0, y1, ID_DOOR, shade, 1.0, height=0.0)
    n = max(1, int(round((b - a) / step)))
    for i in range(n):
        q = a + (b - a) * i / n
        c.mul(q, q + (b - a) / n, y0, y1, 1.0 + 0.10 * (atlas.hash_unit(seed, i) - 0.5))
        if i:
            c.paint(q - 0.5, q + 0.5, y0, y1, ID_DOOR, 0.66 * shade, 0.75, height=-0.006)


def paint_entry(c):
    """The office's entrance: a boarded leaf, glazed above the lock rail."""
    a, b, lo, hi = casing(c, "entry", foot=True)
    p = R["entry"][4]
    c.paint(a, b, lo - PAD, hi, ID_SASH, 0.96, 0.95, height=0.012)
    m, hw = (a + b) / 2.0, ENT_LEAF[0] * p / 2.0
    l0, l1, top = m - hw, m + hw, lo + ENT_LEAF[1] * p
    leaf_boards(c, l0, l1, lo - PAD, top, 7.0)
    for r in ((l0 - 0.7, l0 + 0.4, lo, top), (l1 - 0.4, l1 + 0.7, lo, top), (l0, l1, top - 0.4, top + 0.7)):
        c.mul(*r, 0.55, ao=0.65)
    c.paint(l0 + 9, l1 - 9, lo + 0.98 * p, top - 9, ID_DOOR, 1.08, 1.0, height=0.008)
    pane(c, l0 + 11.5, l1 - 11.5, lo + 1.02 * p, top - 11.5)
    c.paint(l0 + 2, l1 - 2, lo + 1, lo + 11, ID_STEEL, 1.0, 1.0, height=0.004)
    hx, hy = l1 - 5.0, lo + 0.92 * p
    c.paint(hx - 1.4, hx + 1.4, hy - 4, hy + 5, ID_HANDLE, 1.0, 0.9, height=0.012)
    c.stroke((hx, hy + 1), (hx - 8, hy + 1), 2.2, ID_HANDLE, 1.0, 0.9, height=0.04)


def paint_walk(c):
    """A steel door with a small light; the rear's and the dock's side door."""
    a, b, lo, hi = casing(c, "walk", foot=True)
    p = R["walk"][4]
    c.paint(a, b, lo - PAD, hi, ID_SASH, 0.94, 0.95, height=0.012)
    m, hw = (a + b) / 2.0, WALK_LEAF[0] * p / 2.0
    l0, l1, y0, top = m - hw, m + hw, lo + DF.T * p, lo + WALK_LEAF[1] * p
    c.paint(l0, l1, y0, top, ID_DOOR, 1.0, 1.0, height=0.0)
    for r in ((l0, l0 + 1, y0, top), (l1 - 1, l1, y0, top), (l0, l1, top - 1, top)):
        c.mul(*r, 0.60, ao=0.7)
    c.paint(l1 - 26, l1 - 9, lo + 1.29 * p, lo + 1.88 * p, ID_SASH, 1.0, 0.95, height=0.01)
    pane(c, l1 - 24, l1 - 11, lo + 1.33 * p, lo + 1.84 * p)
    c.paint(l0 + 2, l1 - 2, y0 + 1, y0 + 13, ID_STEEL, 1.0, 1.0, height=0.003)
    hx, hy = l0 + 6.0, lo + 1.02 * p
    c.paint(hx - 1.5, hx + 1.5, hy - 5, hy + 5, ID_HANDLE, 1.0, 0.9, height=0.01)
    c.stroke((hx, hy + 1), (hx + 8, hy + 1), 2.2, ID_HANDLE, 1.0, 0.9, height=0.04)


def paint_board_door(c):
    """The board store's way in: a pair of boarded leaves on ledges."""
    a, b, lo, hi = casing(c, "bdoor", foot=True)
    m = (a + b) / 2.0
    for k, (l0, l1) in enumerate(((a, m), (m, b))):
        leaf_boards(c, l0, l1, lo - PAD, hi, 7.2, seed=41 + k)
        for f in (0.10, 0.52, 0.93):
            z = lo + f * (hi - lo)
            c.mul(l0 + 2, l1 - 2, z - 6.0, z - 4.5, 0.78, ao=0.8)
            c.paint(l0 + 2, l1 - 2, z - 4.5, z + 4.5, ID_DOOR, 1.05, 1.0, height=0.025)
    c.paint(m - 0.7, m + 0.7, lo - PAD, hi, ID_BLACK, 1.0, 0.5, height=-0.01)
    c.mul(a, b, hi - 4, hi, 0.80, ao=0.72)
    y = lo + 1.05 * R["bdoor"][4]
    c.paint(m + 4, m + 6.5, y - 7, y + 7, ID_HANDLE, 1.0, 0.9, height=0.04)


def paint_shelter(c):
    """The dock's front: black pads with a pale edge and a guide mark on each
    side, the sectional door between them."""
    x, y, w, h, p = R["shelter"]
    c.paint(*bled("shelter"), ID_RUBBER, 1.0, 0.95, height=0.0)
    for a, b in ((x - PAD, x + 3.2), (x + w - 3.2, x + w + PAD)):
        c.paint(a, b, y - PAD, y + h + PAD, ID_MARK, 0.92, 0.95, height=0.006)
    s0, s1 = x + (w - DOOR[0] * p) / 2.0, x + (w + DOOR[0] * p) / 2.0
    y0 = y + (DOCK_Z - SHELTER_Z) * p
    top = y0 + DOOR[1] * p
    c.mul(x + 4, x + w - 4, top + 8, top + 9.5, 0.75)       # the head pad's fold
    c.paint(s0 - 1, s1 + 1, y - PAD, y0, ID_BLACK, 1.0, 0.6)
    n, sec = 5, (top - y0) / 5.0
    c.paint(s0, s1, y0, top, ID_DDOOR, 1.0, 0.98, height=0.0)
    for i in range(n):
        z = y0 + i * sec
        c.mul(s0, s1, z, z + sec, 1.0 + 0.06 * (atlas.hash_unit(9, i) - 0.5))
        c.mul(s0, s1, z + sec / 2 - 0.5, z + sec / 2 + 0.5, 0.90)
        if i:
            c.paint(s0, s1, z - 0.6, z + 0.6, ID_DDOOR, 0.58, 0.66, height=-0.008)
    c.paint(s0, s1, y0 - 1, y0 + 2.4, ID_RUBBER, 1.0, 0.85, height=0.0)
    m = (s0 + s1) / 2.0
    c.rounded_rect(m - 28, y0 + 2 * sec + 6, 56, sec - 12, 2, ID_SASH, 1.0, 0.95, height=0.012)
    c.rounded_rect(m - 26, y0 + 2 * sec + 8, 52, sec - 16, 1.2, ID_GLASS, 1.0, 0.92, height=0.0)
    c.mul(s0, s0 + 3, y0, top, 0.80, ao=0.72)
    c.mul(s1 - 3, s1, y0, top, 0.80, ao=0.72)
    c.mul(s0, s1, top - 5, top, 0.78, ao=0.70)


def paint_base(c):
    """The dock house's concrete, with the leveller's pit under the door."""
    x, y, w, h, p = R["base"]
    c.paint(*bled("base"), ID_CONC, 1.0, 1.0, height=0.0)
    m = x + w / 2.0
    c.paint(m - 1.0 * p, m + 1.0 * p, y + 0.78 * p, y + h - 5, ID_BLACK, 1.0, 0.5, height=-0.01)
    c.paint(x - PAD, x + w + PAD, y + h - 5, y + h + PAD, ID_STEEL, 0.9, 1.0, height=0.008)
    c.mul(x - PAD, x + w + PAD, y - PAD, y + 5, 0.88, ao=0.84)


def paint_louvre(c):
    a, b, lo, hi = casing(c, "louvre")
    c.paint(a, b, lo, hi, ID_BLACK, 1.6, 0.5, height=-0.02)
    n = 9
    for i in range(n):
        z = lo + (hi - lo) * i / n
        c.paint(a, b, z + 0.5, z + (hi - lo) / n * 0.62, ID_GALV, 0.80, 0.9, height=0.0)


def paint_canopy(c):
    """The canopy's fascia, a bulkhead lamp in its middle: over the entrance."""
    x, y, w, h, _p = R["canopy"]
    c.paint(*bled("canopy"), ID_CASE, 1.0, 1.0, height=0.0)
    c.paint(x - PAD, x + w + PAD, y + h - 2.5, y + h + PAD, ID_ROOF, 0.85, 1.0, height=0.012)
    m = x + w / 2.0
    c.rounded_rect(m - 17, y + 0.6, 34, h - 3.0, 2, ID_BLACK, 1.8, 0.9, height=0.02)
    c.rounded_rect(m - 15, y + 1.6, 30, h - 5.0, 2, ID_LAMP, 1.0, 1.0, height=0.03)


# ================================================================== plant
def paint_silo(c):
    """Galvanised silo sheet: rings of corrugated sheet bolted on flanges, the
    sheets' upright laps staggered from ring to ring. V wraps."""
    x, y, w, h, p = R["silo"]
    X0, X1, Y0, Y1 = bled("silo")
    c.paint(X0, X1, Y0, Y1, ID_GALV, 1.0, 1.0, height=0.0)
    sy, sx, Y, X = c.field(X0, X1, Y0, Y1)
    n = 4                                                   # rings in the region
    t = (Y - y) / h * n
    k = np.floor(t).astype(np.int64)
    wave = np.cos(2.0 * np.pi * t * 7.0)
    c.height[sy, sx] = 0.008 * wave
    c.shade[sy, sx] *= 0.95 + 0.05 * wave
    c.ao[sy, sx] = 0.94 + 0.06 * wave
    u = (X - x) / w * 3.0 + 0.5 * (k % 2)                   # three sheets a half turn
    c.shade[sy, sx] *= 1.0 + 0.20 * (atlas.hash_unit(np.floor(u).astype(np.int64) + 5, k + 9) - 0.5)
    for i in range(n + 1):
        yj = y + h * i / n
        c.mul(X0, X1, yj - 3.0, yj - 1.4, 0.66, ao=0.7)
        c.paint(X0, X1, yj - 1.4, yj + 1.6, ID_GALV, 1.14, 1.0, height=0.05)
    for i in range(n):
        for q in range(4):
            xj = x + (q - 0.5 * (i % 2)) * w / 3.0
            if x - 1 < xj < x + w + 1:
                c.mul(max(X0, xj - 0.8), min(X1, xj + 0.8), y + h * i / n + 2, y + h * (i + 1) / n - 3, 0.72)


def paint_plant(c):
    """The silos' cone from above, the cyclone's skin, the roof fan."""
    x, y, w, h, _p = R["cone"]
    c.paint(*bled("cone"), ID_GALV, 1.02, 1.0, height=0.0)
    mx, my = x + w / 2.0, y + h / 2.0
    for i in range(16):
        a = (i + 0.5) * np.pi / 8.0
        c.stroke((mx, my), (mx + 48 * np.cos(a), my + 48 * np.sin(a)), 1.4, ID_GALV, 0.76, 0.85,
                 clip=(x - PAD, y - PAD, w + 2 * PAD, h + 2 * PAD), height=0.02)
    x, y, w, h, p = R["cyc"]
    c.paint(*bled("cyc"), ID_GALV, 0.98, 1.0, height=0.0)
    for z in (0.02, 0.54, 0.74, 0.97):
        yj = y + z * h
        c.mul(x - PAD, x + w + PAD, yj - 1.8, yj - 0.8, 0.70, ao=0.8)
        c.paint(x - PAD, x + w + PAD, yj - 0.8, yj + 1.0, ID_GALV, 1.10, 1.0, height=0.03)
    x, y, w, h, _p = R["fan_s"]
    c.paint(*bled("fan_s"), ID_GALV, 1.0, 1.0, height=0.0)
    c.mul(x - PAD, x + w + PAD, y - PAD, y + 4, 0.70, ao=0.65)
    x, y, w, h, _p = R["fan_t"]
    c.paint(*bled("fan_t"), ID_GALV, 1.0, 1.0, height=0.0)
    c.disc(x + w / 2, y + h / 2, w * 0.36, ID_GALV, 0.86, 0.9)
    c.disc(x + w / 2, y + h / 2, w * 0.28, ID_GALV, 1.05, 1.0, height=0.012)


def paint_stacks(c):
    """Sawn boards in packs of a metre on bearers: their ends, and their long
    sides; and the store's unpainted inside."""
    for name, bw, seed in (("stack_e", 0.13, 61), ("stack_s", None, 71)):
        x, y, w, h, p = R[name]
        mid = ID_PINE_E if bw else ID_PINE
        X0, X1, Y0, Y1 = bled(name)
        c.paint(X0, X1, Y0, Y1, ID_BLACK, 1.2, 0.5, height=-0.02)
        for k in range(3):
            z0 = y + k * PACK * p
            if bw:                                          # the bearers' sides
                c.paint(X0, X1, z0 + 0.5, z0 + 0.09 * p, ID_PINE, 0.50, 0.7, height=-0.02)
            else:                                           # their ends
                for q in range(4):
                    bx = x + (0.10 + 0.265 * q) * w
                    c.paint(bx - 0.05 * p, bx + 0.05 * p, z0 - 0.5, z0 + 0.10 * p, ID_PINE, 0.80, 0.8)
            rows = 17
            t = (PACK - 0.12) / rows * p
            for r in range(rows):
                a, b = z0 + 0.10 * p + r * t, z0 + 0.10 * p + (r + 1) * t
                gap = 0.16 * t
                if bw:
                    n = int(round(w / (bw * p)))
                    for i in range(n):
                        f = 0.72 + 0.44 * float(atlas.hash_unit(seed, k, r, i))
                        c.paint(x + i * w / n + 0.4, x + (i + 1) * w / n - 0.4, a, b - gap, mid,
                                f, 1.0, height=0.0)
                else:
                    f = 0.78 + 0.34 * float(atlas.hash_unit(seed, k, r))
                    c.paint(X0, X1, a, b - gap, mid, f, 1.0, height=0.0)
            for f in ((0.12, 0.88) if bw else (0.18, 0.50, 0.82)):      # straps
                c.paint(x + f * w - 0.7, x + f * w + 0.7, z0 + 0.10 * p, z0 + (PACK - 0.02) * p,
                        ID_BLACK, 1.5, 0.9, height=0.004)
    x, y, w, h, p = R["inner"]
    paint_boards(c, *bled("inner"), x, y, ID_INNER, 91, p)
    for f in (0.30, 0.72):                                  # the rails
        c.paint(x - PAD, x + w + PAD, y + f * h - 1.5, y + f * h + 1.5, ID_INNER, 1.12, 1.0, height=0.05)
        c.mul(x - PAD, x + w + PAD, y + f * h - 3.0, y + f * h - 1.5, 0.66, ao=0.7)


def paint_corner(c):
    """A corner board, on its plinth."""
    x, y, w, h, p = R["corner"]
    c.paint(*bled("corner"), ID_CASE, 1.0, 1.0, height=0.0)
    c.paint(x - PAD, x + w + PAD, y - PAD, y + Z_PLINTH * p, ID_PLINTH, 1.0, 1.0)


PATCH_SPEC = {
    "blank": (ID_BLANK, 1.0, 1.0), "case": (ID_CASE, 1.0, 1.0),
    "reveal": (ID_CASE, 0.88, 0.80), "dreveal": (ID_CASE, 0.86, 0.80),
    "sill": (ID_SILL, 1.0, 0.95), "trim": (ID_CASE, 1.0, 1.0),
    "soffit": (ID_CASE, 0.84, 0.78), "rubber": (ID_RUBBER, 1.0, 0.9),
    "steel": (ID_STEEL, 1.0, 1.0), "tread": (ID_STEEL, 0.95, 0.95),
    "riser": (ID_STEEL, 0.62, 0.75), "slope": (ID_CONC, 0.80, 0.85),
    "conc": (ID_CONC, 0.90, 0.9), "conct": (ID_CONC, 1.05, 1.0),
    "galv": (ID_GALV, 1.0, 1.0), "galvd": (ID_GALV, 0.60, 0.7),
    "flash": (ID_ROOF, 0.80, 1.0), "pine": (ID_PINE, 1.0, 1.0),
    "slab": (ID_FLOOR, 1.0, 0.92), "innerp": (ID_INNER, 0.90, 0.75),
    "drum": (ID_GALV, 0.72, 0.7), "canopyt": (ID_ROOF, 1.0, 1.0),
}


# ============================================================ LOD3's walls
def shifts(n, seed):
    """Where the *n* successive 4 m of a wall start on the board band, metres:
    any board but the one that would carry the last 4 m on."""
    out, last = [], -9
    for i in range(n):
        k = int(atlas.hash_int(seed, i)) % 80
        if (k - last) % 80 == 20:
            k += 7
        out.append((k % 80) * BOARD)
        last = k
    return out


# name -> (x, y, w, h), the wall's length and the height drawn, its corner
# boards (left, right), where its upper boards start (height, how much lower
# they are sampled) and its openings (region, centre, foot)
Z_GABLE, G_BACK = 4.50, 1.80            # the hall's gables
Z_WGABLE, W_BACK = 3.96, 1.26           # the wing's
HALL_H, WING_H = EAVE + LID, WEAVE + LID
RIDGE_H = HALL_H + TAN * HY1 / 2.0
WRIDGE_H = WING_H + TAN * WX1 / 2.0
_ws = WIN_SILL - CASE
_F1, _F2 = 826, 930
FAR = {
    "far_wfront": ((8, _F1, 176, 86), WX1, WRIDGE_H, (1, 1), (Z_WGABLE, W_BACK),
                   [("win", s, _ws) for s in WGABLE_WIN]
                   + [("entry", WX1 / 2.0, W_FLOOR), ("sign", WX1 / 2.0, SIGN_Z)]),
    "far_left": ((196, _F1, 180, 86), HY1, RIDGE_H, (1, 1), (Z_GABLE, G_BACK),
                 [("win", HY1 - y, _ws) for y in LEFT_WIN]),
    "far_right": ((388, _F1, 180, 86), HY1, RIDGE_H, (1, 1), (Z_GABLE, G_BACK),
                  [("win", RIGHT_WIN, _ws), ("bdoor", BDOOR_Y, 0.0)]),
    "far_dock": ((580, _F1, 67, 72), DOCK_W, DOCK_HI + LID, (1, 1), None,
                 [("base", DOCK_W / 2.0, 0.0), ("shelter", DOCK_W / 2.0, SHELTER_Z)]),
    "far_dside": ((659, _F1, 27, 72), DOCK_OUT, DOCK_HI + LID, (0, 1), None,
                  [("base", DOCK_OUT / 2.0, 0.0), ("walk", DSIDE_AT, DOCK_Z)]),
    "far_wleft": ((698, _F1, 144, 52), -WY0, WING_H, (0, 1), None,
                  [("win", -y, _ws) for y in WLEFT_WIN]),
    "far_wright": ((854, _F1, 144, 52), -WY0, WING_H, (1, 0), None,
                   [("win", y - WY0, _ws) for y in WRIGHT_WIN]),
    "far_front": ((8, _F2, 300, 59), HX1 - WX1, HALL_H, (0, 1), None,
                  [("win", x - WX1, _ws) for x in FRONT_WIN]),
    "far_rear": ((320, _F2, 360, 49), HX1, HALL_H, (1, 1), None,
                 [("win", HX1 - x, _ws) for x in REAR_WIN] + [("walk", HX1 - REAR_DOOR, 0.0)]
                 + [("louvre", HX1 - x, LOUVRE_Z) for x in REAR_LOUVRE]),
    "far_silo": ((868, B, 80, 96), 160 / 48.0, 8.0, (0, 0), None, []),      # LOD3's, half round
}


def far_layers(name):
    """A wall's picture as (s0, s1, z0, z1, u(s), v(z)) layers, the later over
    the earlier, u and v in atlas pixels."""
    _r, length, top, ends, gable, items = FAR[name]
    if name == "far_silo":                          # a foot, then the skin in two stages
        x, y, _w, h, p = R["silo"]
        cx, cy = PATCHES["conc"][0] + 8, PATCHES["conc"][1] + 8
        zm = (0.30 + top) / 2.0
        return [(0.0, length, 0.0, 0.30, lambda s: 0.0 * s + cx, lambda z: 0.0 * z + cy)] + [
            (0.0, length, a, b, lambda s: x + s * p,
             lambda z, a=a, b=b: y + np.minimum((z - a) / (b - a), 0.999) * h)
            for a, b in ((0.30, zm), (zm, top))]
    out = [(0.0, length, 0.0, top, lambda s: (s * PPM) % ATLAS,
            lambda z: BAND_Y0 + np.minimum(z, Z_BAND - 0.05) * PPM)]
    if gable:
        z0, back = gable
        out.append((0.0, length, z0, top, lambda s: ((s + 6.4) * PPM) % ATLAS,
                    lambda z: BAND_Y0 + (z - back) * PPM))
    cx, cy, cw, _ch, cp = R["corner"]
    for on, a, b in ((ends[0], 0.0, CORNER), (ends[1], length - CORNER, length)):
        if on:
            out.append((a, b, 0.0, top, lambda s: 0.0 * s + cx + cw / 2.0,
                        lambda z: cy + np.minimum(z, 4.9) * cp))
    for reg, s, z0 in items:
        x, y, w, h, p = R[reg]
        s0 = s - w / p / 2.0
        lo, hi = max(0.0, s0), min(length, s0 + w / p)
        q = p
        if reg == "base" and length < DOCK_W:       # a side: short of the leveller's pit
            s0, q = 0.0, BASE_SIDE * p
        out.append((lo, hi, z0, z0 + h / p, lambda s, x=x, q=q, s0=s0: x + (s - s0) * q,
                    lambda z, y=y, p=p, z0=z0: y + (z - z0) * p))
    return out


def far(img, decode=lambda v: v, encode=lambda v: v, n=12):
    """Compose LOD3's walls into a finished map, box-filtered from the
    full-size artwork in linear values, their own edges bled round them."""
    src, out = np.asarray(img), np.array(img, dtype=np.float32)
    e = 2 * PAD
    for name, ((x, y, w, h), length, top, _c, _g, _i) in FAR.items():
        S = np.clip((np.arange((w + 2 * e) * n) + 0.5) / n - e, 0.02, w - 0.02) * length / w
        Z = np.clip((np.arange((h + 2 * e) * n) + 0.5) / n - e, 0.02, h - 0.02) * top / h
        row, col = (np.zeros((len(Z), len(S)), np.int32) for _ in range(2))
        for s0, s1, z0, z1, u, v in far_layers(name):
            a, b = np.searchsorted(S, (s0, s1))
            c, d = np.searchsorted(Z, (z0, z1))
            col[c:d, a:b] = np.floor(u(S[a:b])).astype(np.int32)[None, :]
            row[c:d, a:b] = np.floor(v(Z[c:d])).astype(np.int32)[:, None]
        px = np.asarray(decode(src[row, col]), np.float32)
        px = px.reshape(h + 2 * e, n, w + 2 * e, n, 3).mean(axis=(1, 3))
        out[y - e:y + h + e, x - e:x + w + e] = encode(px)
    return out


def far_colour(img):
    return far(img, atlas.srgb_to_linear, atlas.linear_to_srgb)


def far_normal(img):
    def pack(v):
        v = v / 127.5 - 1.0
        return (v / np.linalg.norm(v, axis=-1, keepdims=True) + 1.0) * 127.5
    return far(img, encode=pack)


# ================================================================= checks
def check_regions():
    rects = {k: v[:4] for k, v in R.items()}
    high = {"floor_" + k: f.rect for k, f in FLOORS.items()}
    high.update({"patch_" + k: r for k, r in PATCHES.items()})
    rects["far_silo"] = FAR["far_silo"][0]
    high.update({k: f[0] for k, f in FAR.items() if k != "far_silo"})
    bad = atlas.region_problems(rects, ATLAS, bands_top=BAND_Y0 + Z_BAND * PPM) \
        + atlas.region_problems(high, ATLAS, bands_top=UNI_Y)
    bad += ["%s runs into the bands" % k for k, r in rects.items() if r[1] + r[3] + 4 > ROOF_Y0]
    if EAVE_Y0 < ROOF_Y0 + ROOF_ROWS + 6 or UNI_Y < EAVE_Y0 + EAVE_ROWS + 3:
        bad.append("the bands crowd one another")
    if bad:
        raise ValueError("atlas layout: " + "; ".join(bad))


# ================================================================ weather
def weather(c):
    """Twenty to forty years of a kept-up works at the module's moderate
    level: splashed plinths, runs under the drip board and the eave, sawdust
    and rain on the galvanised plant, tyre dirt on the dock."""
    steel = (ID_ROOF, ID_GUTTER, ID_STEEL, ID_GALV, ID_SILL)
    w = weathering.Weather(c, clean=(ID_GLASS, ID_LAMP), steel=steel)
    w.grime(0.045)
    w.fade((ID_WALL, ID_CASE, ID_DOOR, ID_LETTER, ID_DDOOR), 0.10, 0.02)
    w.wash((ID_WALL,), 0.014)
    y0 = BAND_Y0
    yp, yd = y0 + Z_PLINTH * PPM, y0 + Z_DRIP * PPM
    w.plinth(0, ATLAS, y0, yp, (ID_PLINTH,))
    w.splash(0, ATLAS, yp, y0 + 1.7 * PPM, (ID_WALL,), 0.32, 0.28, 0.24, 0.45)
    w.runs(0, ATLAS, y0 + 1.2 * PPM, yd, (ID_WALL,), 0.16, 60.0)
    w.runs(0, ATLAS, yd + 8, y0 + Z_BAND * PPM + PAD, (ID_WALL,), 0.10, 90.0)
    w.shelter(0, ATLAS, y0 + 4.2 * PPM, y0 + 4.7 * PPM, (ID_WALL,), 0.10,
              top=y0 + Z_BAND * PPM + PAD)
    x, y, rw, rh, p = R["win"]
    e = CASE * p
    w.window(x, y, rw, rh, y + e, y + rh - e, 4.0, (ID_CASE, ID_SILL), (ID_SASH,))
    for name in ("entry", "walk", "bdoor"):
        x, y, rw, rh, p = R[name]
        w.door(x, x + rw, y, y + rh, (ID_DOOR, ID_CASE, ID_SASH), ppm=p)
    w.splash(*bled("bdoor"), (ID_DOOR, ID_CASE), 0.25, 0.35, 0.2, 0.6, ppm=48.0)
    x, y, rw, rh, p = R["corner"]
    w.splash(*bled("corner")[:2], y + Z_PLINTH * p, y + rh, (ID_CASE,), 0.25, 0.3, 0.2, 0.4, ppm=p)
    w.add("D", *bled("shelter"), lambda Y, X, nz: 0.06 + 0.16 * nz("blotch") * nz("big"),
          (ID_RUBBER, ID_MARK, ID_DDOOR))
    x, y, rw, rh, p = R["base"]
    w.plinth(x - PAD, x + rw + PAD, y, y + rh, (ID_CONC,))
    w.add("D", *bled("base"), lambda Y, X, nz: 0.08 + 0.14 * nz("blotch"), (ID_CONC,))
    w.roof(0, ATLAS, ROOF_Y0, ROOF_ROWS, ROOF_RUN, (ID_ROOF,))
    w.add("D", 0, ATLAS, ROOF_Y0 - PAD, ROOF_Y0 + ROOF_ROWS + PAD,
          lambda Y, X, nz: 0.05 + 0.10 * nz("big") * nz("blotch"), (ID_ROOF,))
    for name in ("silo", "cone", "cyc", "louvre"):
        w.add("D", *bled(name), lambda Y, X, nz: 0.06 + 0.16 * nz("blotch")
              + 0.14 * atlas.smoothstep(0.4, 1.6, nz("runs")), (ID_GALV,))
        w.add("R", *bled(name), lambda Y, X, nz: 0.10 * nz("speck"), (ID_GALV,))
    for name in ("stack_e", "stack_s"):
        w.add("D", *bled(name), lambda Y, X, nz: 0.04 + 0.10 * nz("blotch"), (ID_PINE, ID_PINE_E))
    w.add("D", *bled("inner"), lambda Y, X, nz: 0.10 + 0.12 * nz("blotch"), (ID_INNER,))
    for f in FLOORS.values():
        DF.weather(w, f, ID_FLOOR, bleed=PAD)
    return w


# =============================================================== painting
def paint(ss=atlas.SS):
    """Paint once: ids, shade, AO and height. Colour comes later, per variant."""
    check_regions()
    c = atlas.Canvas(ATLAS, ss, PPM)
    paint_roof(c)
    paint_eave(c)
    paint_wall_band(c)
    paint_silo(c)
    paint_board_door(c)
    paint_shelter(c)
    paint_entry(c)
    paint_walk(c)
    paint_plant(c)
    paint_stacks(c)
    paint_window(c)
    paint_base(c)
    paint_louvre(c)
    paint_corner(c)
    paint_sign(c)
    paint_canopy(c)
    for f in FLOORS.values():
        DF.paint(c, f, ID_FLOOR, bleed=PAD)
    atlas.paint_patches(c, PATCHES, PATCH_SPEC)

    c.shade *= 1.0 + 0.018 * atlas.noise(c, 3, 40.0) + 0.010 * atlas.noise(c, 4, 8.0)
    wood = np.isin(c.mid, (ID_WALL, ID_INNER, ID_DOOR))     # the grain runs up
    c.shade[wood] *= 1.0 + 0.022 * atlas.noise(c, 6, 0.6, 22.0)[wood]
    mineral = np.isin(c.mid, (ID_PLINTH, ID_CONC))
    pores = atlas.noise(c, 9, 0.8)
    c.shade[mineral] *= 1.0 + 0.045 * pores[mineral]
    c.height[mineral] += 0.0005 * pores[mineral]
    DF.grain(c, ID_FLOOR, pores)
    weather(c)
    c.pad()
    return c


# ================================================================= export
def lut(variant):
    pal = VARIANTS[variant]
    t = np.zeros((256, 3), np.float32)
    for i, col in FIXED.items():
        t[i] = col
    for i, k in ((ID_WALL, "wall"), (ID_CASE, "case"), (ID_SASH, "case"), (ID_ROOF, "roof"),
                 (ID_LETTER, "letter"), (ID_DOOR, "door")):
        t[i] = pal[k]
    return t


def export(out_dir, ss=atlas.SS):
    """Every pane of the mask is the lit room behind it, neutral grey; the
    lamp over the entrance an even warm white."""
    os.makedirs(out_dir, exist_ok=True)
    c = paint(ss)
    cav = atlas.cavity(c, radius_px=1.5, depth_m=0.010)
    c.weather.dust(cav, (ID_WALL, ID_DOOR, ID_ROOF, ID_CASE), amount=0.10)
    rough = 0.04 * atlas.noise(c, 13, 20.0)
    rough[np.isin(c.mid, (ID_GLASS, ID_LAMP))] = 0.0        # a pane is even
    path = os.path.join(out_dir, ASSET)
    glass = atlas.coverage(c, ID_GLASS)
    emit = glazing.night_rooms(glass > 0, atlas.emission_colours(c, EMIT))
    written = [atlas.save(far(atlas.orm(c, SURFACE, rough, 0.4 * cav)), path + "_orm.png"),
               atlas.save(far_normal(atlas.normal_map(c, flat_ids=(ID_GLASS,))),
                          path + "_normal.png"),
               atlas.save(far_colour(emit), path + "_emission.png")]
    for v in VARIANTS:
        rgb = glazing.rooms(glass >= 0.5, atlas.albedo(c, lut(v), grime=0.12 * cav))
        # the entrance's light drew a room under the glazing band: a little up
        x, y, w, h = (int(q) for q in R["entry"][:4])
        rows, cols = slice(y, y + h), slice(x, x + w)
        px = np.asarray(rgb)[rows, cols].astype(np.float32)
        lit = atlas.linear_to_srgb(atlas.srgb_to_linear(px) * ENTRY_GAIN)
        rgb = np.array(rgb, np.float32)
        rgb[rows, cols] = np.where((glass >= 0.5)[rows, cols][..., None], lit, px)
        written.append(atlas.save(far_colour(rgb), "%s_albedo_%s.png" % (path, v)))
    return written


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "export":
        for p in export(os.path.join(HERE, "export")):
            print(p)
    else:
        print(__doc__)
