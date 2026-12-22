# SPDX-License-Identifier: GPL-3.0-or-later

"""Albedo, ORM, normal and emission atlas for rivitalo_porrastettu_tiili, and
the layout build.py maps into.

build.py imports the z-levels, opening sizes, bay layouts and region rects
from here, so the pixel layout and the UVs cannot drift apart. Importing this
module only defines those constants; the painting runs when paint() is called
and is rasterised by scripts/atlas.py (numpy and scipy; Pillow to save).

    python3 facade_atlas.py export      # writes every map into ./export

The building is three pairs of dwellings, each 12 m long, so the wall and the
roof need no wrap in U: each is one sheet a pair long, and the columns to
their right hold the openings. Rows from the bottom:

    y    2 ..  400   WALL    x 0..780: plinth, brick and the white band under
                             the eaves, z 0 .. 6.2; V is height from the ground
    y    3 ..  406   BAYS    x 790..982: one dwelling's front and rear at half
                             density, for the tiers whose openings are painted
    y  412 ..  788   ROOF    x 0..821: tile-profiled sheet, V up the slope
    y  412 ..  764   doors, yard window, two street windows, x 828 up
    y  796 ..  882   FASCIA, BARGE, SOFFIT, GBOARD: full-width bands
    y  890 .. 1006   screen, upper windows, canopy, deck

The bays are composed from the finished maps of the wall and the openings
(bay()), so a painted bay cannot differ from the built one.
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

ASSET = "rivitalo_porrastettu_tiili"
ATLAS = 1024
PPM = 64.0

# ------------------------------------------------------------ levels, metres
Z_FLOOR = 0.30          # plinth top, ground floor, door thresholds
Z_STOREY = 3.30         # upper floor
Z_BAND = Z_FLOOR + 67 * brickwork.COURSE      # 5.534: brick to white boards
Z_TRIM = 5.66           # top of the drip board at the white band's foot
Z_WALL = 6.20           # the taller pair's eave, the wall sheet's top
STRIPE = (37, 39)       # courses of darker brick at the upper floor's line

# ------------------------------------------------------------------ openings
# kind -> (width, height, casing side, casing bottom, casing top), metres.
# The upper windows' head casing ends where the white band begins.
SILL_UP = 4.12
HEAD = Z_BAND - SILL_UP - 1.30
OPENINGS = {
    "door_front": (1.40, 2.10, 0.08, 0.0, 0.10),
    "door_back": (1.00, 2.10, 0.08, 0.0, 0.10),
    "win_yard": (1.80, 1.40, 0.08, 0.08, 0.10),
    "win_street": (1.20, 1.30, 0.08, 0.08, HEAD),
    "win_up_a": (1.20, 1.30, 0.08, 0.08, HEAD),
    "win_up_b": (1.20, 1.30, 0.08, 0.08, HEAD),
    "win_up_c": (1.20, 1.30, 0.08, 0.08, HEAD),
    "win_gable": (0.90, 1.30, 0.08, 0.08, HEAD),
}
REVEAL_DEPTH = 0.13
# the front door's set: the leaf at the left, a post, a side light
LEAF_W, POST_W = 1.00, 0.06

# --------------------------------------------------- one dwelling's elevations
# (kind, s, sill z): s along the wall from the dwelling's left party line as
# it is seen, on the street and on the yard side alike.
UNIT_W = 6.0
DOOR_S = 3.39                                       # the front door's leaf
DOOR_SET_S = DOOR_S + (1.40 - LEAF_W) / 2.0         # its set's centre
FRONT_UNIT = [("win_street", 1.50, 1.20), ("door_front", DOOR_SET_S, Z_FLOOR),
              ("win_up_a", 1.50, SILL_UP), ("win_up_b", 4.50, SILL_UP)]
REAR_UNIT = [("door_back", 1.40, Z_FLOOR), ("win_yard", 3.60, 1.00),
             ("win_up_c", 1.60, SILL_UP), ("win_up_b", 4.40, SILL_UP)]
GABLE_ITEMS = [("win_gable", 1.20), ("win_gable", SILL_UP)]      # on its centre

# --------------------------------------------------------------- atlas sheets
WALL_U0, WALL_Y0, WALL_W, WALL_H = 8.0, 2.0, 768.0, 398.0
BAY_PPM = 32.0
BAY_W, BAY_H = 192, 199
BAYS = {"front": (790, 3), "rear": (790, 207)}
ROOF_U0, ROOF_Y0, ROOF_W, ROOF_H = 4.0, 412.0, 813.0, 376.0
FASC_Y0, FASC_H = 796.0, 16.0
GUTTER_PX = 8.0
PIPE_STRIP = (FASC_Y0 + FASC_H - 1 - GUTTER_PX / 2.0 - 2.5,
              FASC_Y0 + FASC_H - 1 - GUTTER_PX / 2.0 + 2.5)
BARGE_Y0, BARGE_H = 818.0, 14.0
SOF_Y0, SOF_H = 838.0, 10.0
GB_Y0, GB_H = 854.0, 28.0
UNI = 890.0

ITEM_ORIGIN = {
    "door_front": (828.0, 412.0), "door_back": (934.0, 412.0),
    "win_yard": (828.0, 560.0),
    "win_street": (828.0, 668.0), "win_up_a": (921.0, 668.0),
    "win_up_b": (206.0, UNI), "win_up_c": (300.0, UNI), "win_gable": (394.0, UNI),
}
SCREEN = (4.0, UNI, 194.0, 116.0)       # board screen, 3.03 x 1.81 m
CANOPY = (470.0, UNI, 110.0, 68.0)      # the canopy's sheet, true scale
DECK = (588.0, UNI, 96.0, 128.0)        # deck boards, stretched along them
PATCHES = {name: (842.0 + 16.0 * (i % 11), UNI + 16.0 * (i // 11), 8.0, 8.0)
           for i, name in enumerate(
               ("reveal", "blank", "sill", "tread", "beam", "flue", "crown",
                "flash", "canopy", "canopy_under", "timber"))}

# -------------------------------------------------------------- material ids
ID_BLANK, ID_PLINTH, ID_BRICK, ID_BRICK2, ID_MORTAR, ID_STRIPE = 0, 1, 2, 3, 4, 5
ID_BOARD, ID_ROOF, ID_TRIM, ID_METAL, ID_SASH, ID_GLASS = 6, 7, 8, 9, 10, 11
ID_DOOR, ID_CANOPY, ID_DECK, ID_HANDLE, ID_SCREEN, ID_CROWN = 12, 13, 14, 15, 16, 17
SURFACE = {
    ID_BLANK: (0.95, 0.0), ID_PLINTH: (0.90, 0.0), ID_BRICK: (0.84, 0.0),
    ID_BRICK2: (0.84, 0.0), ID_MORTAR: (0.92, 0.0), ID_STRIPE: (0.82, 0.0),
    ID_BOARD: (0.62, 0.0), ID_ROOF: (0.50, 0.0), ID_TRIM: (0.55, 0.0),
    ID_METAL: (0.42, 0.0), ID_SASH: (0.45, 0.0), ID_GLASS: (0.08, 0.0),
    ID_DOOR: (0.46, 0.0), ID_CANOPY: (0.46, 0.0), ID_DECK: (0.80, 0.0),
    ID_HANDLE: (0.32, 0.80), ID_SCREEN: (0.68, 0.0), ID_CROWN: (0.55, 0.0),
}

# ------------------------------------------------------------------ palettes
WHITE = (209, 206, 197)
VARIANTS = {
    "yellow_brick": {"brick": (206, 183, 136), "mortar": (186, 176, 154),
                     "stripe": (164, 104, 76), "roof": (126, 61, 50),
                     "accent": (126, 47, 41), "crown": (106, 55, 47)},
    "white_brick": {"brick": (205, 200, 187), "mortar": (182, 177, 166),
                    "stripe": (148, 122, 100), "roof": (100, 73, 58),
                    "accent": (70, 90, 106), "crown": (82, 62, 51)},
    "red_brick": {"brick": (130, 69, 55), "mortar": (148, 139, 129),
                  "stripe": (92, 51, 45), "roof": (68, 69, 71),
                  "accent": (62, 88, 78), "crown": (60, 61, 63)},
    "sand_brick": {"brick": (196, 176, 148), "mortar": (178, 168, 152),
                   "stripe": (152, 104, 80), "roof": (74, 95, 81),
                   "accent": (56, 86, 71), "crown": (60, 82, 69)},
}
DEFAULT_VARIANT = "yellow_brick"
FIXED = {
    ID_GLASS: glazing.BASE, ID_PLINTH: (146, 143, 136), ID_BLANK: (52, 52, 52),
    ID_HANDLE: (150, 146, 138), ID_BOARD: WHITE, ID_TRIM: WHITE, ID_SASH: WHITE,
    ID_METAL: (205, 204, 198), ID_SCREEN: (198, 194, 183), ID_DECK: (136, 122, 104),
}
BAND_IDS = {
    "WALL": ((0, 406), {ID_PLINTH, ID_BRICK, ID_BRICK2, ID_MORTAR, ID_STRIPE,
                        ID_BOARD, ID_TRIM}),
    "ROOF": ((409, 791), {ID_ROOF}),
    "FASCIA": ((793, 815), {ID_TRIM, ID_METAL}),
    "BARGE": ((815, 835), {ID_TRIM, ID_ROOF}),
    "SOFFIT": ((835, 851), {ID_TRIM}),
    "GBOARD": ((851, 885), {ID_BOARD}),
}

# --------------------------------------------------------------- relief, metres
BOARD_PX = 8.0          # upright boards of 0.125 m in the band and the gables
CASING_H, SILL_H, SASH_H = 0.020, 0.035, 0.012
GUTTER_R = 0.060
TILE_W = 0.1875         # one wave of the sheet, 12 px
TILE_ROLL = 0.022
TILE_STEP = 0.014
TILE_COURSES = 17
RIDGE_PX = 9.0


def m(v):
    """Metres -> pixels."""
    return v * PPM


def item_size_px(kind):
    w, h, cs, cb, ct = OPENINGS[kind]
    return (w + 2.0 * cs) * PPM, (h + cb + ct) * PPM


# =================================================================== sheets
def _boards(c, x0, x1, y0, y1, mid, pitch, seed, depth=0.005):
    """Upright boards with a shadow gap; nothing changes along them."""
    c.paint(x0, x1, y0, y1, mid, 1.0, 1.0, height=0.0)
    sy, sx, _, X = c.field(x0, x1, y0, y1)
    k = np.floor((X - x0) / pitch).astype(np.int64)
    gap = (X - x0) - k * pitch < 0.8
    c.shade[sy, sx] = np.where(gap, 0.74, 0.97 + 0.06 * atlas.hash_unit(seed, k))
    c.ao[sy, sx] = np.where(gap, 0.74, 1.0)
    c.height[sy, sx] = np.where(gap, -depth, 0.0)


def paint_wall(c):
    """Plinth, 67 courses of brick with a darker stripe at the upper floor's
    line, and the white boards under the eaves behind a drip board."""
    x1, y0 = WALL_U0 + WALL_W + 4, WALL_Y0
    top = y0 + WALL_H + 2
    b0, b1, t1 = y0 + m(Z_FLOOR), y0 + m(Z_BAND), y0 + m(Z_TRIM)
    c.paint(0, x1, 0, b0, ID_PLINTH, 1.0, 1.0, height=0.0)
    sy, sx, Y, _ = c.field(0, x1, 0, b0)
    z = np.clip((Y - y0) / PPM / 0.20, 0.0, 1.0)
    c.shade[sy, sx] *= 0.84 + 0.16 * z ** 0.7
    c.ao[sy, sx] = 0.84 + 0.16 * z
    c.mul(0, x1, b0 - 2, b0, 0.84, ao=0.80)
    brickwork.paint(c, 0, x1, b0, b1, (ID_BRICK, ID_BRICK2, ID_MORTAR),
                    tone_courses=67, seed=61, y_ref=b0, tone=(0.92, 0.14),
                    joint_shade=0.96, arris=0.002)
    course = m(brickwork.COURSE)
    sy, sx, _, _ = c.field(0, x1, b0 + STRIPE[0] * course, b0 + STRIPE[1] * course)
    face = np.isin(c.mid[sy, sx], (ID_BRICK, ID_BRICK2))
    c.mid[sy, sx][face] = ID_STRIPE
    c.mul(0, x1, b1 - 3, b1, 0.82, ao=0.78)          # under the drip board
    _boards(c, 0, x1, b1, top, ID_BOARD, BOARD_PX, 71)
    c.paint(0, x1, b1, t1, ID_TRIM, 1.0, 1.0)
    c.bevel(0, x1, b1, t1, 0.030, 1.0, axes="y")
    c.mul(0, x1, b1, b1 + 1, 0.82)
    c.mul(0, x1, t1, t1 + 1.2, 0.86, ao=0.85)
    c.mul(0, x1, top - 14, top, 0.95, ao=0.80)       # the soffit's corner


def paint_roof(c):
    """Tile-profiled sheet steel: waves every 0.1875 m, a pressed step every
    0.33 m up the slope, and the ridge cap."""
    x1, y0, h = ROOF_U0 + ROOF_W + 4, ROOF_Y0, ROOF_H
    c.paint(0, x1, y0 - 2, y0 + h + 2, ID_ROOF, 1.0, 1.0, height=0.0)
    sy, sx, Y, X = c.field(0, x1, y0 - 2, y0 + h + 2)
    top = h - RIDGE_PX
    p, cp = m(TILE_W), top / TILE_COURSES
    v = np.clip(Y - y0, 0.0, None)
    r = np.floor(v / cp).astype(np.int64)
    f = v / cp - r
    t = (X / p) % 1.0
    wave = 0.5 - 0.5 * np.cos(2.0 * np.pi * t)
    lap = f < 1.3 / cp
    sheet = np.floor(X / (p * 6.0)).astype(np.int64)        # sheets 1.125 m wide
    tone = 1.0 + 0.045 * (atlas.hash_unit(37, sheet) - 0.5)
    shade = tone * np.where(lap, 0.68, 1.0) * (0.90 + 0.10 * wave)
    ao = np.where(lap, 0.72, 0.86 + 0.14 * wave)
    height = TILE_ROLL * wave + TILE_STEP * (1.0 - f)
    ridge = v >= top
    w = np.clip((v - top) / RIDGE_PX, 0.0, 1.0)
    shade = np.where(ridge, np.where(v < top + 1.0, 0.70, 1.0), shade)
    shade = np.where(ridge & ((X % 128.0) < 0.8), 0.80, shade)
    c.shade[sy, sx] = shade
    c.height[sy, sx] = np.where(ridge, 0.03 + 0.05 * np.sqrt(w), height)
    c.ao[sy, sx] = np.where(ridge, 1.0, ao)


def paint_fascia(c):
    """The eave's edge: a white board with a half-round gutter on it."""
    y0, top = FASC_Y0, FASC_Y0 + FASC_H
    c.paint(0, ATLAS, y0 - 2, top + 2, ID_TRIM, 1.0, 1.0, height=0.0)
    c.paint(0, ATLAS, y0 - 2, y0 + 1, ID_TRIM, 0.86, 0.85)
    g0 = top - 1 - GUTTER_PX
    c.paint(0, ATLAS, g0, top + 2, ID_METAL, 1.0)
    sy, sx, Y, X = c.field(0, ATLAS, g0, top - 1)
    u = 2.0 * (Y - g0) / GUTTER_PX - 1.0
    hang = (X % 64.0) < 2.0
    c.height[sy, sx] = GUTTER_R * np.sqrt(np.clip(1.0 - u * u, 0.0, 1.0)) \
        + np.where(hang, 0.004, 0.0)
    c.shade[sy, sx] = np.where(hang, 0.84, 1.0)
    c.paint(0, ATLAS, g0, g0 + 1, ID_METAL, 0.80)
    c.paint(0, ATLAS, top - 1, top + 2, ID_METAL, 0.84, height=0.0)
    for k, f in enumerate((0.92, 0.86, 0.80)):
        c.mul(0, ATLAS, g0 - 3 + k, g0 - 2 + k, f, ao=0.88)


def paint_edges(c):
    """The barge board under its verge flashing, the soffit and the gables'
    upright boards."""
    y0, h = BARGE_Y0, BARGE_H
    c.paint(0, ATLAS, y0 - 2, y0 + h + 2, ID_TRIM, 1.0, 1.0, height=0.0)
    c.bevel(0, ATLAS, y0 - 2, y0 + 6.0, 0.022, 0.8, axes="y")
    c.bevel(0, ATLAS, y0 + 6.0, y0 + 11.0, 0.044, 0.8, axes="y")
    c.mul(0, ATLAS, y0 + 5.2, y0 + 6.0, 0.80, ao=0.80)
    c.paint(0, ATLAS, y0 + 11.0, y0 + h + 2, ID_ROOF, 0.96, 1.0, height=0.050)
    c.mul(0, ATLAS, y0 + 10.4, y0 + 11.0, 0.82, ao=0.8)
    _boards(c, 0, ATLAS, SOF_Y0 - 2, SOF_Y0 + SOF_H + 2, ID_TRIM, 8.0, 41)
    c.mul(0, ATLAS, SOF_Y0 - 2, SOF_Y0 + SOF_H + 2, 0.93, ao=0.80)
    _boards(c, 0, ATLAS, GB_Y0 - 2, GB_Y0 + GB_H + 2, ID_BOARD, BOARD_PX, 71)


# ================================================================ openings
def _sash(c, x0, x1, y0, y1, f, bars=(1, 1), shade=1.0):
    """One light: a sash frame *f* px wide round a pane, divided into
    *bars* = (columns, rows) by glazing bars."""
    c.paint(x0, x1, y0, y1, ID_SASH, 1.0, 1.0)
    c.bevel(x0, x1, y0, y1, SASH_H, 1.0)
    gx0, gx1, gy0, gy1 = x0 + f, x1 - f, y0 + f, y1 - f
    c.paint(gx0, gx1, gy0, gy1, ID_GLASS, shade, 0.9, height=0.0)
    c.mul(gx0, gx1, gy1 - 1, gy1, 0.82, ao=0.8)
    b = 0.8
    for i in range(1, bars[0]):
        x = gx0 + (gx1 - gx0) * i / bars[0]
        c.paint(x - b, x + b, gy0, gy1, ID_SASH, 0.98, 0.95, height=0.008)
    for j in range(1, bars[1]):
        y = gy0 + (gy1 - gy0) * j / bars[1]
        c.paint(gx0, gx1, y - b, y + b, ID_SASH, 0.98, 0.95, height=0.008)


def _panel(c, x0, x1, y0, y1, mid):
    """A raised panel in a door leaf."""
    c.paint(x0 - 1, x1 + 1, y0 - 1, y1 + 1, mid, 0.74, 0.8, height=-0.006)
    c.paint(x0, x1, y0, y1, mid, 1.03, 1.0)
    c.bevel(x0, x1, y0, y1, 0.006, 2.0)


def _handle(c, x, y0, side):
    c.paint(x - 1.2, x + 1.2, y0 + m(0.92), y0 + m(1.10), ID_HANDLE, 0.9, height=0.015)
    a, b = (x - 1.2, x + 5.0) if side > 0 else (x - 5.0, x + 1.2)
    c.paint(a, b, y0 + m(1.02), y0 + m(1.05), ID_HANDLE, 1.0, height=0.030)


def paint_opening(c, kind):
    """One opening's region: casing, sill, and what closes it."""
    x0, y0 = ITEM_ORIGIN[kind]
    w, h, cs, cb, ct = OPENINGS[kind]
    rw, rh = item_size_px(kind)
    ox0, ox1 = x0 + m(cs), x0 + m(cs + w)
    oy0, oy1 = y0 + m(cb), y0 + m(cb + h)
    top = y0 + rh
    c.paint(x0 - 2, x0 + rw + 2, y0 - 2, top + 2, ID_TRIM, 1.0, 1.0, height=0.0)
    c.bevel(x0, x0 + rw, y0, top, CASING_H, 1.0)
    c.mul(ox0, ox1, oy1, oy1 + 1, 0.84, ao=0.78)
    if cb > 0:
        c.paint(x0 - 2, x0 + rw + 2, y0 - 2, oy0, ID_METAL, 1.0)
        c.bevel(x0, x0 + rw, y0, oy0, SILL_H, 1.0)
        c.paint(x0 - 2, x0 + rw + 2, y0 - 2, y0 + 1, ID_METAL, 0.80, 0.8)
    f = m(0.045)
    if kind == "door_front":
        lx = ox0 + m(LEAF_W)
        c.paint(ox0, lx, oy0, oy1, ID_DOOR, 1.0, 1.0, height=0.0)
        a, b = ox0 + m(0.16), lx - m(0.16)
        mid = (a + b) / 2.0
        for z0, z1 in ((0.16, 0.62), (0.74, 1.20)):
            _panel(c, a, mid - 3, oy0 + m(z0), oy0 + m(z1), ID_DOOR)
            _panel(c, mid + 3, b, oy0 + m(z0), oy0 + m(z1), ID_DOOR)
        gy0, gy1 = oy0 + m(1.34), oy0 + m(1.92)
        c.paint(a - 2, b + 2, gy0 - 2, gy1 + 2, ID_DOOR, 0.86, 0.9, height=SASH_H)
        c.paint(a, b, gy0, gy1, ID_GLASS, 0.95, 0.9, height=0.0)
        for i in (1, 2):
            x = a + (b - a) * i / 3.0
            c.paint(x - 0.8, x + 0.8, gy0, gy1, ID_DOOR, 0.95, 0.95, height=0.008)
        y = (gy0 + gy1) / 2.0
        c.paint(a, b, y - 0.8, y + 0.8, ID_DOOR, 0.95, 0.95, height=0.008)
        c.mul(ox0, ox0 + 0.8, oy0, oy1, 0.7, ao=0.8)
        c.mul(lx - 0.8, lx, oy0, oy1, 0.7, ao=0.8)
        _handle(c, lx - m(0.08), oy0, -1)
        c.paint(lx, lx + m(POST_W), oy0, oy1, ID_TRIM, 1.0, 1.0, height=CASING_H)
        _sash(c, lx + m(POST_W), ox1, oy0, oy1, f, (1, 5))
        c.paint(ox0, ox1, oy0, oy0 + 1.5, ID_METAL, 0.78, 0.7, height=0.004)
    elif kind == "door_back":
        _sash(c, ox0, ox1, oy0, oy1, m(0.10), (2, 4))
        c.paint(ox0 + m(0.10), ox1 - m(0.10), oy0 + m(0.10), oy0 + m(0.60), ID_SASH,
                0.98, 0.95, height=SASH_H)
        _panel(c, ox0 + m(0.15), ox1 - m(0.15), oy0 + m(0.15), oy0 + m(0.55), ID_SASH)
        _handle(c, ox1 - m(0.05), oy0, -1)
        c.paint(ox0, ox1, oy0, oy0 + 1.5, ID_METAL, 0.78, 0.7, height=0.004)
    elif kind == "win_yard":
        # a narrow airing sash each side of a wide light
        v = m(0.45)
        _sash(c, ox0, ox0 + v, oy0, oy1, f, (1, 3))
        _sash(c, ox0 + v, ox1 - v, oy0, oy1, f, (2, 3))
        _sash(c, ox1 - v, ox1, oy0, oy1, f, (1, 3))
    elif kind == "win_gable":
        _sash(c, ox0, ox1, oy0, oy1, f, (2, 3))
    else:
        mx = (ox0 + ox1) / 2.0
        _sash(c, ox0, mx, oy0, oy1, f, (1, 3))
        _sash(c, mx, ox1, oy0, oy1, f, (1, 3))


# =========================================================== canopy and yard
def paint_canopy(c):
    """The canopy's sheet: standing seams down its fall, V from its edge."""
    x, y, w, h = CANOPY
    c.paint(x - 2, x + w + 2, y - 2, y + h + 2, ID_CANOPY, 1.0, 1.0, height=0.0)
    n = 5
    for k in range(n + 1):
        a = x + w * k / n
        c.paint(a - 1.0, a + 1.0, y - 2, y + h + 2, ID_CANOPY, 1.06, 1.0, height=0.022)
        c.mul(a + 1.0, a + 2.0, y - 2, y + h + 2, 0.82, ao=0.85)
    c.mul(x - 2, x + w + 2, y + h - 3, y + h + 2, 0.84, ao=0.8)      # at the wall
    c.mul(x - 2, x + w + 2, y - 2, y + 1.5, 0.90)


def paint_screen(c):
    """A board screen: upright boards between posts, a rail and a cap."""
    x, y, w, h = SCREEN
    _boards(c, x - 2, x + w + 2, y - 2, y + h + 2, ID_SCREEN, 7.0, 83, 0.012)
    for px in (x + 3.0, x + w / 2.0, x + w - 3.0):
        c.paint(px - 3.0, px + 3.0, y - 2, y + h + 2, ID_SCREEN, 1.02, 1.0)
        c.bevel(px - 3.0, px + 3.0, y - 2, y + h + 2, 0.020, 0.8, axes="x")
        c.mul(px + 3.0, px + 4.0, y - 2, y + h + 2, 0.80, ao=0.8)
    c.paint(x - 2, x + w + 2, y + h - 6, y + h + 2, ID_SCREEN, 1.02, 1.0, height=0.024)
    c.mul(x - 2, x + w + 2, y + h - 7.5, y + h - 6, 0.76, ao=0.78)


def paint_deck(c):
    """Deck boards laid along the wall, 0.12 m; U is stretched along them."""
    x, y, w, h = DECK
    c.paint(x - 2, x + w + 2, y - 2, y + h + 2, ID_DECK, 1.0, 1.0, height=0.0)
    sy, sx, Y, _ = c.field(x - 2, x + w + 2, y - 2, y + h + 2)
    k = np.floor((Y - y) / 8.0).astype(np.int64)
    gap = (Y - y) - k * 8.0 < 0.8
    c.shade[sy, sx] = np.where(gap, 0.55, 0.92 + 0.16 * atlas.hash_unit(91, k))
    c.ao[sy, sx] = np.where(gap, 0.6, 1.0)
    c.height[sy, sx] = np.where(gap, -0.008, 0.0)


def paint_patches(c):
    atlas.paint_patches(c, PATCHES, {
        "reveal": (ID_TRIM, 0.90, 0.72), "blank": (ID_BLANK, 1.0, 0.5),
        "sill": (ID_METAL, 0.96, 0.9), "tread": (ID_PLINTH, 1.02, 1.0),
        "beam": (ID_TRIM, 0.94, 0.9), "flue": (ID_BLANK, 0.45, 0.35),
        "crown": (ID_CROWN, 1.0, 1.0), "flash": (ID_ROOF, 0.92, 0.9),
        "canopy": (ID_CANOPY, 0.98, 0.95), "canopy_under": (ID_TRIM, 0.90, 0.78),
        "timber": (ID_SCREEN, 1.0, 0.95)})


# ================================================================== checks
def check_regions():
    rects = {k: ITEM_ORIGIN[k] + item_size_px(k) for k in OPENINGS}
    rects.update(PATCHES)
    rects.update({"screen": SCREEN, "canopy": CANOPY, "deck": DECK})
    rects.update({"bay_" + k: v + (BAY_W, BAY_H) for k, v in BAYS.items()})
    rects["wall"] = (2.0, WALL_Y0, WALL_U0 + WALL_W, WALL_H)
    rects["roof"] = (2.0, ROOF_Y0, ROOF_U0 + ROOF_W, ROOF_H)
    for name, y, h in (("fascia", FASC_Y0, FASC_H), ("barge", BARGE_Y0, BARGE_H),
                       ("soffit", SOF_Y0, SOF_H), ("gboard", GB_Y0, GB_H)):
        rects[name] = (2.0, y, ATLAS - 4.0, h)
    bad = atlas.region_problems(rects, ATLAS)
    if bad:
        raise ValueError("atlas layout: " + "; ".join(bad))


def weather(c):
    """Where the weather goes; scripts/weathering.py says what it looks like.
    The wall sheet's V is height from the ground on every wall, so its splash,
    its sheltered band and the roof's runs are exact. The chimneys sample its
    brick between the stripe and the band."""
    w = weathering.Weather(c, clean=(ID_GLASS,), steel=(ID_ROOF, ID_METAL, ID_CANOPY))
    x1 = WALL_U0 + WALL_W + 4
    brick = (ID_BRICK, ID_BRICK2, ID_MORTAR, ID_STRIPE)
    w.grime()
    w.fade((ID_BOARD, ID_TRIM, ID_SASH, ID_DOOR, ID_CANOPY, ID_SCREEN), 0.08)
    w.wash(brick + (ID_BOARD, ID_SCREEN))
    b0, b1 = WALL_Y0 + m(Z_FLOOR), WALL_Y0 + m(Z_BAND)
    w.plinth(0, x1, WALL_Y0, b0, (ID_PLINTH,))
    w.splash(0, x1, b0, b0 + m(0.7), brick, amount=0.12, fall=0.16, specks=0.10,
             speck_fall=0.2)
    w.runs(0, x1, b1 - 60, b1, brick, 0.14, fall=22.0)
    w.shelter(0, x1, b1, WALL_Y0 + WALL_H, (ID_BOARD, ID_TRIM), 0.08)
    w.roof(0, ROOF_U0 + ROOF_W + 4, ROOF_Y0, ROOF_H, ROOF_H / PPM, (ID_ROOF,))
    g0 = FASC_Y0 + FASC_H - 1 - GUTTER_PX
    w.runs(0, ATLAS, FASC_Y0 - 2, g0, (ID_TRIM,), 0.18, fall=6.0, lo=0.4, hi=1.6)
    w.add("D", 0, ATLAS, g0, g0 + 4, lambda Y, X, nz: 0.08 + 0.10 * nz("blotch"), (ID_METAL,))
    x, y, wd, h = SCREEN
    w.splash(x - 2, x + wd + 2, y, y + h, (ID_SCREEN,), amount=0.26, fall=0.20)
    w.add("G", x - 2, x + wd + 2, y - 2, y + 24, lambda Y, X, nz: 0.16
          * np.exp(-np.clip(Y - y, 0, None) / 9.0) * nz("blotch"), (ID_SCREEN,))
    x, y, wd, h = DECK
    w.add("D", x - 2, x + wd + 2, y - 2, y + h + 2,
          lambda Y, X, nz: 0.18 * nz("blotch") + 0.12 * nz("speck"), (ID_DECK,))
    for kind, (wd, h, cs, cb, ct) in OPENINGS.items():
        x0, yb = ITEM_ORIGIN[kind]
        rw, rh = item_size_px(kind)
        ox0, oy0, oy1 = x0 + m(cs), yb + m(cb), yb + m(cb + h)
        if kind == "door_front":
            w.door(ox0, ox0 + m(LEAF_W), oy0, oy1, (ID_DOOR,),
                   handle=(ox0 + m(LEAF_W - 0.10), oy0 + m(1.03)))
        elif kind == "door_back":
            w.door(ox0, ox0 + m(wd), oy0, oy1, (ID_SASH,))
        else:
            w.window(x0, yb, rw, rh, oy0, oy1, m(0.045), (ID_TRIM, ID_METAL), (ID_SASH,))
    return w


# ================================================================ resolving
def paint(ss=atlas.SS):
    """Paint once: ids, shade, AO and height. Colour comes later, per variant."""
    check_regions()
    c = atlas.Canvas(ATLAS, ss, PPM)
    for fn in (paint_wall, paint_roof, paint_fascia, paint_edges):
        fn(c)
    c.check_bands(BAND_IDS)
    for kind in OPENINGS:
        paint_opening(c, kind)
    for fn in (paint_canopy, paint_screen, paint_deck, paint_patches):
        fn(c)
    for x, y in BAYS.values():             # held for bay(), which fills them last
        c.paint(x - 2, x + BAY_W + 2, y - 2, y + BAY_H + 2, ID_BRICK, 1.0, 1.0, height=0.0)

    c.shade *= 1.0 + 0.025 * atlas.noise(c, 3, 40.0) + 0.012 * atlas.noise(c, 4, 8.0)
    upright = np.isin(c.mid, (ID_BOARD, ID_SCREEN))
    vgrain = atlas.noise(c, 10, 0.35, 60.0)
    c.shade[upright] *= 1.0 + 0.025 * vgrain[upright]
    c.height[upright] += 0.0003 * vgrain[upright]
    deck = c.mid == ID_DECK
    c.shade[deck] *= 1.0 + 0.05 * atlas.noise(c, 5, 60.0, 0.35)[deck]
    mineral = np.isin(c.mid, (ID_PLINTH, ID_BRICK, ID_BRICK2, ID_STRIPE))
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
    brick = np.array(pal["brick"], np.float32)
    t[ID_BRICK] = brick
    t[ID_BRICK2] = np.clip(brick * (0.93, 0.90, 0.86), 0, 255)
    t[ID_MORTAR], t[ID_STRIPE], t[ID_ROOF] = pal["mortar"], pal["stripe"], pal["roof"]
    t[ID_DOOR] = t[ID_CANOPY] = pal["accent"]
    t[ID_CROWN] = pal["crown"]
    return t


def bay(img, side, kind):
    """Compose one dwelling's elevation from *img*'s own wall and openings,
    halve it, and write it with a gutter into its place in *img* (rows from
    the bottom). *kind* says how texels average: "srgb" in linear light,
    "normal" renormalised, "linear" as they are."""
    y0, x0 = int(WALL_Y0), int(WALL_U0)
    big = img[y0:y0 + 2 * BAY_H, x0:x0 + 2 * BAY_W].astype(np.float32).copy()
    for item, s, z in {"front": FRONT_UNIT, "rear": REAR_UNIT}[side]:
        w, h, cs, cb, ct = OPENINGS[item]
        ax, ay = (int(v) for v in ITEM_ORIGIN[item])
        rw, rh = (int(round(v)) for v in item_size_px(item))
        px, py = int(round(m(s - w / 2.0 - cs))), int(round(m(z - cb)))
        big[py:py + rh, px:px + rw] = img[ay:ay + rh, ax:ax + rw]
    if kind == "srgb":
        big = atlas.srgb_to_linear(big)
    elif kind == "normal":
        big = big / 127.5 - 1.0
    small = big.reshape(BAY_H, 2, BAY_W, 2, 3).mean(axis=(1, 3))
    if kind == "srgb":
        small = atlas.linear_to_srgb(small)
    elif kind == "normal":
        small /= np.maximum(np.linalg.norm(small, axis=-1, keepdims=True), 1e-6)
        small = (small + 1.0) * 127.5
    g = 2
    bx, by = BAYS[side]
    img[by - g:by + BAY_H + g, bx - g:bx + BAY_W + g] = np.pad(
        small, ((g, g), (g, g), (0, 0)), mode="edge")


def with_bays(img, kind):
    img = np.array(img, np.float32)
    for side in BAYS:
        bay(img, side, kind)
    return img


def export(out_dir, ss=atlas.SS):
    os.makedirs(out_dir, exist_ok=True)
    c = paint(ss)
    cav = atlas.cavity(c, radius_px=1.5, depth_m=0.012)
    c.weather.dust(cav, (ID_BOARD, ID_SCREEN, ID_BRICK, ID_BRICK2, ID_MORTAR), 0.12)
    rough = 0.04 * atlas.noise(c, 13, 20.0)
    path = os.path.join(out_dir, ASSET)
    orm = with_bays(atlas.orm(c, SURFACE, rough, 0.5 * cav), "linear")
    normal = with_bays(atlas.normal_map(c, flat_ids=(ID_GLASS,)), "normal")
    lit = with_bays(glazing.night_rooms(atlas.coverage(c, ID_GLASS) > 0,
                                        atlas.emission(c, ID_GLASS)), "srgb")
    written = [atlas.save(orm, path + "_orm.png"), atlas.save(normal, path + "_normal.png"),
               atlas.save(lit, path + "_emission.png")]
    glass = atlas.coverage(c, ID_GLASS) >= 0.5
    for v in VARIANTS:
        rgb = glazing.rooms(glass, atlas.albedo(c, lut(v), grime=0.25 * cav))
        written.append(atlas.save(with_bays(rgb, "srgb"), "%s_albedo_%s.png" % (path, v)))
    return written


if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    if len(sys.argv) > 1 and sys.argv[1] == "export":
        for p in export(os.path.join(here, "export")):
            print(p)
    else:
        print(__doc__)
