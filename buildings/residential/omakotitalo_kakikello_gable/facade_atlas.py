# SPDX-License-Identifier: GPL-3.0-or-later

"""Albedo, ORM, normal and emission atlas for omakotitalo_kakikello_gable, and
the layout build.py maps into.

build.py imports the z-levels, cladding panels, opening sizes and region rects
from here, so the pixel layout and the UVs cannot drift apart. Importing this
module only defines those constants; the painting runs when paint() is called
and is rasterised by scripts/atlas.py (numpy and scipy; Pillow to save).

    python3 facade_atlas.py export      # writes every map into ./export

A trim sheet, rows from the bottom:

    y    2 ..   22   PLINTH  concrete base, z 0 .. 0.30
    y   26 ..  216   BRICK   sand-lime brick, z 0.30 up, 38 courses
    y  222 ..  282   VBOARD  board on board, V stretched over each panel
    y  288 ..  386   HBOARD  the balcony's beam boards and railing, z 2.80 up
    y  392 ..  792   ROOF    concrete tile, true scale up the slope
    y  798 ..  820   FASCIA  the eave's edge with its gutter
    y  826 ..  844   SOFFIT  boarding, V stretched
    y  850 ..  866   BARGE   the rake's barge boards, U along the slope
    y  872 .. 1022   unique  doors, windows, flat patches

Every band spans the full width and tiles in U. BRICK's V is height from the
ground on every wall, because only the ground storey is brick.
"""

import os
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                "..", "..", "..", "scripts"))
import atlas  # noqa: E402
import brickwork  # noqa: E402
import glazing  # noqa: E402
import weathering  # noqa: E402

ASSET = "omakotitalo_kakikello_gable"
ATLAS = 1024
PPM = 64.0

# ------------------------------------------------------------ levels, metres
Z_FLOOR = 0.30          # plinth top, ground floor, door thresholds
Z_STOREY = 3.30         # upper floor
Z_TIMBER = 2.80         # foot of the timber gable: the balcony's beam in front,
                        # the boarded gable behind
PARAPET_H = 1.50        # beam and railing together, up from Z_TIMBER

# ------------------------------------------------------------------ openings
# kind -> (width, height, casing side, casing bottom, casing top), metres
OPENINGS = {
    "door_front": (1.00, 2.10, 0.10, 0.0, 0.10),
    "door_back": (0.90, 2.10, 0.08, 0.0, 0.08),
    "balcony_set": (2.20, 2.10, 0.08, 0.0, 0.08),
    "win_living": (2.40, 1.50, 0.08, 0.08, 0.08),
    "win_kitchen": (2.40, 1.50, 0.08, 0.08, 0.08),
    "win_side": (1.40, 1.30, 0.08, 0.08, 0.08),
    "win_rear": (1.80, 1.20, 0.08, 0.08, 0.08),
    "win_small": (0.90, 0.60, 0.08, 0.08, 0.08),
}
REVEAL_DEPTH = {"door_front": 0.20}
REVEAL_DEFAULT = 0.14
# The balcony set is one frame: the door's leaf at the left, a post, a window
# over a boarded panel.
BALC_LEAF = 0.90
BALC_POST = 0.08
BALC_PANEL = 0.85       # the window's sill over the floor

# --------------------------------------------------------------- atlas bands
PLINTH_Y0, PLINTH_H = 2.0, 20.0
BRICK_Y0, BRICK_H = 26.0, 190.0
VB_Y0, VB_H = 222.0, 60.0
HB_Y0, HB_H = 288.0, 98.0
ROOF_Y0, ROOF_H = 392.0, 400.0
FASC_Y0, FASC_H = 798.0, 22.0
GUTTER_PX = 8.0
PIPE_STRIP = (FASC_Y0 + FASC_H - 1 - GUTTER_PX / 2.0 - 2.5,
              FASC_Y0 + FASC_H - 1 - GUTTER_PX / 2.0 + 2.5)
SOF_Y0, SOF_H = 826.0, 18.0
BARGE_Y0, BARGE_H = 850.0, 16.0
UNI = 874.0

ITEM_ORIGIN = {
    "door_front": (4.0, UNI),
    "door_back": (88.0, UNI),
    "balcony_set": (162.0, UNI),
    "win_living": (320.0, UNI),
    "win_side": (491.0, UNI),
    "win_rear": (598.0, UNI),
    "win_small": (731.0, UNI),
    "win_kitchen": (806.0, UNI),
}
PATCHES = {name: (330.0 + 16.0 * i, 994.0, 8.0, 8.0) for i, name in enumerate(
    ("reveal", "blank", "pave", "post", "cap", "tread", "beam", "flue", "vent"))}

# ------------------------------------------------------- cladding and openings
# Each wall runs counter-clockwise seen from above; s runs along it from its
# start. Panels are (s0, s1, band) over the ground storey, items (kind, s, z).
FRONT_W, SIDE_L = 7.60, 9.60
SILL_FRONT, SILL_SIDE, SILL_REAR, SILL_UP = 0.95, 1.15, 1.20, 4.20
SILL_SMALL = 1.85

FRONT_PANELS = [(0.0, 3.0, "brick"), (3.0, 4.6, "vboard"), (4.6, 7.6, "brick")]
FRONT_ITEMS = [("win_kitchen", 1.62, SILL_FRONT),
               ("door_front", 3.80, Z_FLOOR),
               ("win_living", 5.98, SILL_FRONT)]
FRONT_UP = [("balcony_set", 3.80, Z_STOREY)]
# the side windows stand in boarded strips from the plinth to the soffit
EAST_PANELS = [(0.0, 1.1, "brick"), (1.1, 2.9, "vboard"), (2.9, 4.7, "brick"),
               (4.7, 6.5, "vboard"), (6.5, 9.6, "brick")]
EAST_ITEMS = [("win_side", 2.0, SILL_SIDE), ("win_side", 5.6, SILL_SIDE),
              ("win_small", 8.1, SILL_SMALL)]
WEST_PANELS = [(0.0, 4.4, "brick"), (4.4, 6.2, "vboard"), (6.2, 7.1, "brick"),
               (7.1, 8.9, "vboard"), (8.9, 9.6, "brick")]
WEST_ITEMS = [("win_side", 5.3, SILL_SIDE), ("win_side", 8.0, SILL_SIDE)]
REAR_PANELS = [(0.0, 7.6, "brick")]
REAR_ITEMS = [("door_back", 1.80, Z_FLOOR), ("win_rear", 5.15, SILL_REAR)]
REAR_UP = [("win_rear", 3.80, SILL_UP)]      # in the boarded gable


def item_size_px(kind):
    w, h, cs, cb, ct = OPENINGS[kind]
    return (w + 2.0 * cs) * PPM, (h + cb + ct) * PPM


# -------------------------------------------------------------- material ids
ID_BLANK, ID_PLINTH, ID_BRICK, ID_BRICK2, ID_MORTAR, ID_WOOD = 0, 1, 2, 3, 4, 5
ID_RAIL, ID_GAP, ID_ROOF, ID_TRIM, ID_SASH, ID_GLASS = 6, 7, 8, 9, 10, 11
ID_DOOR, ID_METAL, ID_SOFFIT, ID_PAVE, ID_HANDLE = 12, 13, 14, 15, 16
SURFACE = {
    ID_BLANK: (0.95, 0.0), ID_PLINTH: (0.90, 0.0), ID_BRICK: (0.84, 0.0),
    ID_BRICK2: (0.84, 0.0), ID_MORTAR: (0.92, 0.0), ID_WOOD: (0.72, 0.0),
    ID_RAIL: (0.70, 0.0), ID_GAP: (0.95, 0.0), ID_ROOF: (0.78, 0.0),
    ID_TRIM: (0.55, 0.0), ID_SASH: (0.48, 0.0), ID_GLASS: (0.08, 0.0),
    ID_DOOR: (0.46, 0.0), ID_METAL: (0.46, 0.0), ID_SOFFIT: (0.76, 0.0),
    ID_PAVE: (0.88, 0.0), ID_HANDLE: (0.32, 0.80),
}

# ------------------------------------------------------------------ palettes
VARIANTS = {
    "dark_brown": {"wood": (82, 60, 46), "brick": (204, 199, 187),
                   "roof": (72, 58, 51), "trim": (60, 45, 37), "sash": (62, 47, 39),
                   "metal": (72, 58, 49), "door": (126, 78, 46)},
    "brown": {"wood": (124, 82, 54), "brick": (190, 165, 119),
              "roof": (88, 66, 54), "trim": (74, 53, 42), "sash": (74, 53, 42),
              "metal": (82, 63, 52), "door": (86, 54, 38)},
    "red": {"wood": (126, 54, 44), "brick": (206, 202, 192),
            "roof": (64, 58, 56), "trim": (206, 202, 192), "sash": (206, 202, 192),
            "metal": (186, 183, 175), "door": (104, 62, 40)},
    "ochre": {"wood": (166, 120, 70), "brick": (200, 194, 180),
              "roof": (48, 48, 50), "trim": (62, 48, 39), "sash": (62, 48, 39),
              "metal": (58, 54, 52), "door": (84, 56, 40)},
}
DEFAULT_VARIANT = "dark_brown"
FIXED = {
    ID_GLASS: glazing.BASE, ID_PLINTH: (146, 143, 136), ID_PAVE: (152, 149, 142),
    ID_HANDLE: (150, 146, 138), ID_BLANK: (52, 52, 52), ID_GAP: (30, 27, 25),
}
BAND_IDS = {
    "PLINTH": ((0, 24), {ID_PLINTH}),
    "BRICK": ((24, 219), {ID_BRICK, ID_BRICK2, ID_MORTAR}),
    "VBOARD": ((219, 285), {ID_WOOD}),
    "HBOARD": ((285, 389), {ID_RAIL, ID_GAP}),
    "ROOF": ((389, 795), {ID_ROOF}),
    "FASCIA": ((795, 823), {ID_TRIM, ID_METAL}),
    "SOFFIT": ((823, 847), {ID_SOFFIT}),
    "BARGE": ((847, 869), {ID_TRIM, ID_METAL}),
}

# --------------------------------------------------------------- relief, metres
VB_PITCH = 0.25         # one under-board and one over-board
VB_UNDER = 0.078        # the under-board's visible width
BOARD_T = 0.022
CASING_H, SILL_H, SASH_H = 0.020, 0.035, 0.012
GUTTER_R = 0.070
TILE_W = 0.25           # one roll and pan
TILE_ROLL = 0.030
TILE_STEP = 0.022
TILE_COURSES = 18
RIDGE_PX = 10.0         # the ridge tile's share of each slope
# the railing: (foot, head) of each board over Z_TIMBER, metres
RAIL_BOARDS = ((0.00, 0.23), (0.24, 0.47),                   # the beam's two boards
               (0.53, 0.68), (0.74, 0.89), (0.95, 1.10), (1.16, 1.31),
               (1.36, 1.54))                                 # the handrail board


def m(v):
    """Metres -> pixels."""
    return v * PPM


# =================================================================== bands
def paint_plinth(c):
    y0, h = PLINTH_Y0, PLINTH_H
    c.paint(0, ATLAS, y0 - 2, y0 + h + 2, ID_PLINTH, 1.0, 1.0, height=0.0)
    sy, sx, Y, _ = c.field(0, ATLAS, 0, y0 + h + 2)
    z = np.clip((Y - y0) / PPM / 0.20, 0.0, 1.0)
    c.shade[sy, sx] *= 0.84 + 0.16 * z ** 0.7
    c.ao[sy, sx] = 0.84 + 0.16 * z
    c.mul(0, ATLAS, y0 + m(Z_FLOOR) - 2, y0 + h + 2, 0.84, ao=0.80)


def paint_brick(c):
    """Sand-lime brick in the catalog's bond, courses from the plinth."""
    brickwork.paint(c, 0, ATLAS, BRICK_Y0 - 2, BRICK_Y0 + BRICK_H + 3,
                    (ID_BRICK, ID_BRICK2, ID_MORTAR), tone_courses=38, seed=29,
                    y_ref=BRICK_Y0, tone=(0.93, 0.13), joint_shade=0.90, arris=0.002)


def paint_vboard(c):
    """Board on board: a 0.17 m over-board lapping a recessed under-board."""
    y0, h = VB_Y0, VB_H
    c.paint(0, ATLAS, y0 - 2, y0 + h + 2, ID_WOOD, 1.0, 1.0)
    sy, sx, _, X = c.field(0, ATLAS, y0 - 2, y0 + h + 2)
    p, u = m(VB_PITCH), m(VB_UNDER)
    k = np.floor(X / p).astype(np.int64)
    col = X - k * p
    under = col < u
    edge = np.minimum(col, np.abs(u - col))
    tone = np.where(under, 0.93, 1.0) + 0.09 * (atlas.hash_unit(
        11, k * 2 + under.astype(np.int64)) - 0.5)
    c.shade[sy, sx] = tone * np.where(under & (edge < 1.0), 0.72, 1.0)
    c.ao[sy, sx] = np.where(under, np.where(edge < 1.0, 0.70, 0.86), 1.0)
    c.height[sy, sx] = np.where(under, 0.0, BOARD_T)


def paint_hboard(c):
    """The balcony's front: two beam boards, then a railing of level boards
    with the dark balcony between them, on stanchions 2 m apart."""
    y0, h = HB_Y0, HB_H
    c.paint(0, ATLAS, y0 - 2, y0 + h + 2, ID_GAP, 1.0, 0.45, height=-0.02)
    for i, (z0, z1) in enumerate(RAIL_BOARDS):
        a = y0 + m(z0) - (2 if i == 0 else 0)
        b = min(y0 + m(z1), y0 + h + 2)
        tone = 1.0 + 0.10 * (atlas.hash_unit(23, i) - 0.5)
        c.paint(0, ATLAS, a, b, ID_RAIL, tone, 1.0)
        c.bevel(0, ATLAS, a, b, BOARD_T, 0.7, axes="y")
    sy, sx, Y, X = c.field(0, ATLAS, y0 + m(0.47), y0 + m(1.36))
    hit = np.abs((X % 128.0) - 64.0) < 3.0
    c.mid[sy, sx][hit] = ID_RAIL
    gap = hit & (c.height[sy, sx] < 0.0)
    c.shade[sy, sx][gap] = 0.72
    c.height[sy, sx][gap] = -0.005
    # butt joints in the boards, staggered, every 4 m
    for i, (z0, z1) in enumerate(RAIL_BOARDS):
        for x in range(4):
            xx = x * 256.0 + 64.0 + 128.0 * (i % 2)
            c.mul(xx, xx + 0.6, y0 + m(z0), y0 + m(z1), 0.70, ao=0.8)


def paint_roof(c):
    """Concrete tile: a roll and a pan every 0.25 m, 18 courses to the ridge
    tile. The slope is mapped at true scale, so the relief needs no scaling."""
    y0, h = ROOF_Y0, ROOF_H
    c.paint(0, ATLAS, y0 - 2, y0 + h + 2, ID_ROOF, 1.0, 1.0, height=0.0)
    sy, sx, Y, X = c.field(0, ATLAS, y0 - 2, y0 + h + 2)
    top = m(4.4 * np.sqrt(2.0)) - RIDGE_PX
    p, cp = m(TILE_W), top / TILE_COURSES
    v = np.clip(Y - y0, 0.0, None)
    r = np.floor(v / cp).astype(np.int64)
    f = v / cp - r
    k = np.floor(X / p).astype(np.int64)
    t = X / p - k
    roll = np.where(t < 0.55, np.sin(np.pi * np.clip(t / 0.55, 0, 1)), 0.0)
    pan = np.where(t >= 0.55, -0.25 * np.sin(np.pi * np.clip((t - 0.55) / 0.45, 0, 1)), 0.0)
    height = TILE_ROLL * (roll + pan) + TILE_STEP * (1.0 - f)
    tone = 1.0 + 0.10 * (atlas.hash_unit(31, r, k) - 0.5)
    lap = f < 1.2 / cp
    shade = tone * np.where(lap, 0.66, 1.0 - 0.10 * atlas.smoothstep(0.80, 1.0, f))
    shade = shade * np.where(t >= 0.55, 0.92, 1.0)
    ao = np.where(lap, 0.70, np.where(t >= 0.55, 0.88, 1.0))
    ridge = v >= top
    w = (v - top) / RIDGE_PX
    shade = np.where(ridge, np.where(v < top + 1.0, 0.68, 0.98), shade)
    shade = np.where(ridge & ((X % 24.0) < 0.8), 0.76, shade)
    height = np.where(ridge, 0.03 + 0.05 * np.sqrt(np.clip(w, 0.0, 1.0)), height)
    c.shade[sy, sx], c.height[sy, sx] = shade, height
    c.ao[sy, sx] = np.where(ridge, 1.0, ao)


def paint_fascia(c):
    """The eave's edge: a painted board with a half-round gutter on it."""
    y0, h = FASC_Y0, FASC_H
    top = y0 + h
    c.paint(0, ATLAS, y0 - 2, top + 2, ID_TRIM, 1.0, 1.0, height=0.0)
    c.paint(0, ATLAS, y0 - 2, y0 + 1, ID_TRIM, 0.86, 0.85)
    g0 = top - 1 - GUTTER_PX
    c.paint(0, ATLAS, g0, top + 2, ID_METAL, 1.0)
    sy, sx, Y, X = c.field(0, ATLAS, g0, top - 1)
    u = 2.0 * (Y - g0) / GUTTER_PX - 1.0
    c.height[sy, sx] = GUTTER_R * np.sqrt(np.clip(1.0 - u * u, 0.0, 1.0))
    hang = (X % 64.0) < 2.0
    c.shade[sy, sx] = np.where(hang, 0.80, 1.0)
    c.height[sy, sx] += np.where(hang, 0.004, 0.0)
    c.paint(0, ATLAS, g0, g0 + 1, ID_METAL, 0.80)
    c.paint(0, ATLAS, top - 1, top + 2, ID_METAL, 0.80, height=0.0)
    for k, f in enumerate((0.92, 0.86, 0.80)):
        c.mul(0, ATLAS, g0 - 3 + k, g0 - 2 + k, f, ao=0.88)


def paint_soffit(c):
    """Planed boards 0.125 m wide; nothing changes along them, so V stretches."""
    y0, h = SOF_Y0, SOF_H
    c.paint(0, ATLAS, y0 - 2, y0 + h + 2, ID_SOFFIT, 1.0, 0.80, height=0.0)
    sy, sx, _, X = c.field(0, ATLAS, y0 - 2, y0 + h + 2)
    k = np.floor(X / 8.0).astype(np.int64)
    gap = X - k * 8.0 < 0.8
    c.shade[sy, sx] = np.where(gap, 0.66, 0.96 + 0.08 * atlas.hash_unit(41, k))
    c.ao[sy, sx] = np.where(gap, 0.60, 0.80)
    c.height[sy, sx] = np.where(gap, -0.006, 0.0)


def paint_barge(c):
    """The rake's edge: a broad barge board, a narrower one lapping its head,
    and the sheet-metal verge strip over both."""
    y0, h = BARGE_Y0, BARGE_H
    c.paint(0, ATLAS, y0 - 2, y0 + h + 2, ID_TRIM, 1.0, 1.0, height=0.0)
    c.bevel(0, ATLAS, y0 - 2, y0 + 9.5, 0.022, 0.8, axes="y")
    c.bevel(0, ATLAS, y0 + 9.5, y0 + 14.0, 0.044, 0.8, axes="y")
    c.mul(0, ATLAS, y0 + 8.7, y0 + 9.5, 0.72, ao=0.74)
    c.paint(0, ATLAS, y0 + 14.0, y0 + h + 2, ID_METAL, 1.0, 1.0, height=0.050)
    c.mul(0, ATLAS, y0 + 13.4, y0 + 14.0, 0.78, ao=0.8)


# ================================================================ openings
def _sash(c, x0, x1, y0, y1, f, shade=1.0):
    """One light: a sash frame *f* px wide round a pane."""
    c.paint(x0, x1, y0, y1, ID_SASH, 1.0, 1.0)
    c.bevel(x0, x1, y0, y1, SASH_H, 1.0)
    c.paint(x0 + f, x1 - f, y0 + f, y1 - f, ID_GLASS, shade, 0.9, height=0.0)
    c.mul(x0 + f, x1 - f, y1 - f - 1, y1 - f, 0.82, ao=0.8)


def _planks(c, x0, x1, y0, y1, pitch, mid):
    c.paint(x0, x1, y0, y1, mid, 1.0, 1.0, height=0.0)
    n = max(1, int(round((x1 - x0) / pitch)))
    for k in range(n):
        a, b = x0 + (x1 - x0) * k / n, x0 + (x1 - x0) * (k + 1) / n
        c.mul(a, b, y0, y1, 1.0 + 0.08 * (float(atlas.hash_unit(53, k, n)) - 0.5))
        if k:
            c.mul(a - 0.4, a + 0.4, y0, y1, 0.72, ao=0.82)
            c.lift(a - 0.4, a + 0.4, y0, y1, -0.004)


def _handle(c, x, y0):
    c.paint(x - 1.2, x + 1.2, y0 + m(0.92), y0 + m(1.10), ID_HANDLE, 0.9, height=0.015)
    c.paint(x - 1.2, x + 5.0, y0 + m(1.02), y0 + m(1.05), ID_HANDLE, 1.0, height=0.030)


def paint_opening(c, kind):
    """One opening's region: casing, drip cap, sill, and what closes it."""
    x0, y0 = ITEM_ORIGIN[kind]
    w, h, cs, cb, ct = OPENINGS[kind]
    rw, rh = item_size_px(kind)
    ox0, ox1 = x0 + m(cs), x0 + m(cs + w)
    oy0, oy1 = y0 + m(cb), y0 + m(cb + h)
    top = y0 + rh
    c.paint(x0 - 2, x0 + rw + 2, y0 - 2, top + 2, ID_TRIM, 1.0, 1.0, height=0.0)
    c.bevel(x0, x0 + rw, y0, top, CASING_H, 1.0)
    c.paint(x0 - 2, x0 + rw + 2, top - 1.5, top + 2, ID_METAL, 1.0, height=0.030)
    c.mul(x0 - 2, x0 + rw + 2, top - 2.3, top - 1.5, 0.82, ao=0.8)
    c.mul(ox0, ox1, oy1, oy1 + 1, 0.84, ao=0.78)
    if cb > 0:
        c.paint(x0 - 2, x0 + rw + 2, y0 - 2, oy0, ID_METAL, 1.0)
        c.bevel(x0, x0 + rw, y0, oy0, SILL_H, 1.0)
        c.paint(x0 - 2, x0 + rw + 2, y0 - 2, y0 + 1, ID_METAL, 0.80, 0.8)
    f = m(0.06)
    if kind == "door_front":
        # stained upright planks and a tall light down the lock side
        _planks(c, ox0, ox1, oy0, oy1, m(0.125), ID_DOOR)
        gx0, gx1 = ox1 - m(0.36), ox1 - m(0.18)
        gy0, gy1 = oy0 + m(0.45), oy0 + m(1.90)
        c.paint(gx0 - 2, gx1 + 2, gy0 - 2, gy1 + 2, ID_DOOR, 0.78, 0.9)
        c.bevel(gx0 - 2, gx1 + 2, gy0 - 2, gy1 + 2, SASH_H, 1.0)
        c.paint(gx0, gx1, gy0, gy1, ID_GLASS, 0.9, 0.85, height=0.0)
        _handle(c, ox1 - m(0.10) - 3.0, oy0)
        c.paint(ox0, ox1, oy0, oy0 + 2, ID_METAL, 0.80, 0.7, height=0.004)
    elif kind == "door_back":
        # a plain boarded leaf with a square light at head height
        _planks(c, ox0, ox1, oy0, oy1, m(0.11), ID_DOOR)
        _sash(c, ox0 + m(0.20), ox1 - m(0.20), oy0 + m(1.25), oy0 + m(1.85), m(0.05))
        _handle(c, ox0 + m(0.10), oy0)
        c.paint(ox0, ox1, oy0, oy0 + 2, ID_METAL, 0.80, 0.7, height=0.004)
    elif kind == "balcony_set":
        lx = ox0 + m(BALC_LEAF)
        _sash(c, ox0, lx, oy0, oy1, m(0.10))
        _planks(c, ox0 + m(0.10), lx - m(0.10), oy0 + m(0.10), oy0 + m(0.60), m(0.12), ID_DOOR)
        c.paint(ox0 + m(0.10), lx - m(0.10), oy0 + m(0.60), oy0 + m(0.68), ID_SASH, 1.0,
                1.0, height=SASH_H)
        _handle(c, lx - m(0.08) - 2.0, oy0)
        c.paint(lx, lx + m(BALC_POST), oy0, oy1, ID_TRIM, 1.0, 1.0, height=CASING_H)
        wx = lx + m(BALC_POST)
        _planks(c, wx, ox1, oy0, oy0 + m(BALC_PANEL), m(0.125), ID_WOOD)
        _sash(c, wx, ox1, oy0 + m(BALC_PANEL), oy1, f)
        c.paint(wx, ox1, oy0 + m(BALC_PANEL) - 1, oy0 + m(BALC_PANEL) + 1, ID_METAL, 0.9,
                0.9, height=0.030)
    elif kind in ("win_living", "win_kitchen", "win_side"):
        # a wide fixed pane and a narrow airing sash beside it
        vent = m(0.52 if w > 2.0 else 0.38)
        if kind == "win_kitchen":
            _sash(c, ox0, ox0 + vent, oy0, oy1, f)
            _sash(c, ox0 + vent, ox1, oy0, oy1, f)
        else:
            _sash(c, ox0, ox1 - vent, oy0, oy1, f)
            _sash(c, ox1 - vent, ox1, oy0, oy1, f)
    elif kind == "win_rear":
        mx = (ox0 + ox1) / 2.0
        _sash(c, ox0, mx, oy0, oy1, f)
        _sash(c, mx, ox1, oy0, oy1, f)
    else:
        _sash(c, ox0, ox1, oy0, oy1, f)


def paint_patches(c):
    atlas.paint_patches(c, PATCHES, {
        "reveal": (ID_TRIM, 0.74, 0.62), "blank": (ID_BLANK, 1.0, 0.5),
        "pave": (ID_PAVE, 0.96, 0.92), "post": (ID_TRIM, 1.06, 1.0),
        "cap": (ID_METAL, 0.96, 0.9), "tread": (ID_PLINTH, 1.0, 1.0),
        "beam": (ID_TRIM, 0.94, 0.9),
        "flue": (ID_BLANK, 0.45, 0.35), "vent": (ID_ROOF, 0.96, 0.95)})


# ================================================================== checks
def check_regions():
    rects = {k: ITEM_ORIGIN[k] + item_size_px(k) for k in OPENINGS}
    rects.update(PATCHES)
    bad = atlas.region_problems(rects, ATLAS, bands_top=BARGE_Y0 + BARGE_H)
    if bad:
        raise ValueError("atlas layout: " + "; ".join(bad))


def weather(c):
    """Where the weather goes; scripts/weathering.py says what it looks like.
    BRICK's V is height from the ground on every wall, so the splash at its
    foot is exact; the chimney samples the band's upper courses, clear of it."""
    w = weathering.Weather(c, clean=(ID_GLASS,), steel=(ID_ROOF, ID_METAL))
    w.grime()
    w.fade((ID_WOOD, ID_RAIL, ID_TRIM, ID_SASH, ID_DOOR))
    w.wash((ID_WOOD, ID_BRICK, ID_BRICK2))
    w.plinth(0, ATLAS, PLINTH_Y0, PLINTH_Y0 + m(Z_FLOOR), (ID_PLINTH,))
    w.splash(0, ATLAS, BRICK_Y0, BRICK_Y0 + m(0.6), (ID_BRICK, ID_BRICK2, ID_MORTAR),
             amount=0.10, fall=0.14, specks=0.10, speck_fall=0.2)
    w.roof(0, ATLAS, ROOF_Y0, ROOF_H, ROOF_H / PPM, (ID_ROOF,))
    g0 = FASC_Y0 + FASC_H - 1 - GUTTER_PX
    w.runs(0, ATLAS, FASC_Y0 - 2, g0, (ID_TRIM,), 0.18, fall=6.0, lo=0.4, hi=1.6)
    w.add("D", 0, ATLAS, g0, g0 + 4, lambda Y, X, nz: 0.08 + 0.10 * nz("blotch"), (ID_METAL,))
    for kind, (wd, h, cs, cb, ct) in OPENINGS.items():
        x0, yb = ITEM_ORIGIN[kind]
        rw, rh = item_size_px(kind)
        ox0, ox1 = x0 + m(cs), x0 + m(cs + wd)
        oy0, oy1 = yb + m(cb), yb + m(cb + h)
        if kind.startswith("door"):
            hx = ox1 - m(0.12) if kind == "door_front" else ox0 + m(0.10)
            w.door(ox0, ox1, oy0, oy1, (ID_DOOR,), handle=(hx, oy0 + m(1.03)))
        elif kind != "balcony_set":
            w.window(x0, yb, rw, rh, oy0, oy1, m(0.06), (ID_TRIM, ID_METAL), (ID_SASH,))
    return w


# ================================================================ resolving
def paint(ss=atlas.SS):
    """Paint once: ids, shade, AO and height. Colour comes later, per variant."""
    check_regions()
    c = atlas.Canvas(ATLAS, ss, PPM)
    for fn in (paint_plinth, paint_brick, paint_vboard, paint_hboard, paint_roof,
               paint_fascia, paint_soffit, paint_barge):
        fn(c)
    c.check_bands(BAND_IDS)
    for kind in OPENINGS:
        paint_opening(c, kind)
    paint_patches(c)

    c.shade *= 1.0 + 0.025 * atlas.noise(c, 3, 40.0) + 0.012 * atlas.noise(c, 4, 8.0)
    level = np.isin(c.mid, (ID_RAIL, ID_TRIM))
    grain = atlas.noise(c, 5, 60.0, 0.35)
    c.shade[level] *= 1.0 + 0.03 * grain[level]
    upright = np.isin(c.mid, (ID_WOOD, ID_DOOR, ID_SOFFIT))
    vgrain = atlas.noise(c, 10, 0.35, 60.0)
    c.shade[upright] *= 1.0 + 0.03 * vgrain[upright]
    c.height[upright] += 0.0003 * vgrain[upright]
    mineral = np.isin(c.mid, (ID_PLINTH, ID_PAVE, ID_ROOF, ID_BRICK, ID_BRICK2))
    pores = atlas.noise(c, 9, 0.8)
    c.shade[mineral] *= 1.0 + 0.025 * pores[mineral]
    weather(c)
    c.pad()
    return c


def lut(variant):
    pal = VARIANTS[variant]
    t = np.zeros((256, 3), np.float32)
    for i, col in FIXED.items():
        t[i] = col
    wood, brick = (np.array(pal[k], np.float32) for k in ("wood", "brick"))
    t[ID_WOOD] = wood
    t[ID_RAIL] = np.clip(wood * 0.92, 0, 255)
    t[ID_SOFFIT] = np.clip(wood * 0.96 + 6, 0, 255)
    t[ID_BRICK] = brick
    t[ID_BRICK2] = np.clip(brick * 0.95, 0, 255)
    t[ID_MORTAR] = np.clip(brick * 0.78 + 14, 0, 255)
    t[ID_ROOF], t[ID_TRIM], t[ID_SASH] = pal["roof"], pal["trim"], pal["sash"]
    t[ID_METAL], t[ID_DOOR] = pal["metal"], pal["door"]
    return t


def export(out_dir, ss=atlas.SS):
    os.makedirs(out_dir, exist_ok=True)
    c = paint(ss)
    cav = atlas.cavity(c, radius_px=1.5, depth_m=0.012)
    c.weather.dust(cav, (ID_WOOD, ID_RAIL, ID_BRICK, ID_BRICK2, ID_MORTAR), 0.12)
    rough = 0.04 * atlas.noise(c, 13, 20.0)
    path = os.path.join(out_dir, ASSET)
    written = [
        atlas.save(atlas.orm(c, SURFACE, rough, 0.5 * cav), path + "_orm.png"),
        atlas.save(atlas.normal_map(c, flat_ids=(ID_GLASS,)), path + "_normal.png"),
        atlas.save(glazing.night_rooms(atlas.coverage(c, ID_GLASS) > 0,
                                       atlas.emission(c, ID_GLASS)), path + "_emission.png")]
    glass = atlas.coverage(c, ID_GLASS) >= 0.5
    for v in VARIANTS:
        rgb = glazing.rooms(glass, atlas.albedo(c, lut(v), grime=0.25 * cav))
        written.append(atlas.save(rgb, "%s_albedo_%s.png" % (path, v)))
    return written


if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    if len(sys.argv) > 1 and sys.argv[1] == "export":
        for p in export(os.path.join(here, "export")):
            print(p)
    else:
        print(__doc__)
