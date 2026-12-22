# SPDX-License-Identifier: GPL-3.0-or-later

"""Albedo, ORM, normal and emission atlas for rivitalo_kuisti_lauta, and the
layout build.py maps into.

build.py imports the levels, opening sizes, bay layouts and region rects from
here, so the pixel layout and the UVs cannot drift apart. Importing this
module only defines those constants; the painting runs when paint() is called
and is rasterised by scripts/atlas.py (numpy and scipy; Pillow to save).

    python3 facade_atlas.py export      # writes every map into ./export

The row is four equal dwellings of 7.5 m, so the roof is a sheet one dwelling
long that joins itself, and the wall a sheet one gable long with a white
corner board at each end. Rows from the bottom:

    y    2 ..  253   WALL    x 2..602: plinth, battened boards and the white
                             belt, z 0 .. 3.92; V is height from the ground
    y    2 ..  271   PORCH   the porch front with its door; BAYS beside it
    y  264 ..  687   ROOF    x 0..544: tile-profiled sheet, V up the slope
    y  264 ..  679   GABLE, the street dormer, windows, yard door, bay window
    y  692 ..  778   FASCIA, BARGE, SOFFIT, GBOARD: full-width bands
    y  786 .. 1000   yard dormer, cheek, porch side, screen, deck, store,
                     chimney, patches

The porch, the dormers, the store and the bay window are painted whole, their
openings in place, so a tier that recesses an opening and one that does not
sample the same texels. The far tiers' elevations (BAYS, GABLE) are composed
from the finished maps by compose().
"""

import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                "..", "..", "..", "scripts"))
import atlas  # noqa: E402
import brickwork  # noqa: E402
import glazing  # noqa: E402
import weathering  # noqa: E402

ASSET = "rivitalo_kuisti_lauta"
ATLAS = 1024
PPM = 64.0

# ------------------------------------------------------------ levels, metres
Z_FLOOR = 0.30          # plinth top, ground floor, every threshold
Z_STOREY = 3.30         # upper floor, under the roof
Z_BELT = 3.90           # the soffit on the eave walls; the gables' white belt
Z_WALL = 3.92           # the wall sheet's top
TAN = math.tan(math.radians(38.0))

# --------------------------------------------------------- the small gables
# (width, soffit's height on the side wall, roof thickness, sheet's foot)
PORCH_W, PORCH_EAVE, SMALL_T = 2.60, 2.985, 0.20
DORM_W, DORM_EAVE = 2.40, 5.55
YDORM_W, YDORM_EAVE, YDORM_TAN = 3.00, 5.80, 0.20
Z_DORM = 4.36                                   # the dormer sheets' foot
CORNER_W = 0.14                                 # corner boards

# ------------------------------------------------------------------ openings
# kind -> (width, height, casing side, casing bottom, casing top), metres
OPENINGS = {
    "win": (1.20, 1.30, 0.09, 0.08, 0.10),
    "win_yard": (1.80, 1.40, 0.09, 0.08, 0.10),
    "door_yard": (1.00, 2.10, 0.09, 0.0, 0.10),
    "door_front": (1.00, 2.10, 0.11, 0.0, 0.14),
    "door_store": (0.90, 2.00, 0.08, 0.0, 0.08),
    "win_dormer": (1.40, 1.20, 0.09, 0.08, 0.10),
    "win_ydormer": (2.00, 1.10, 0.09, 0.08, 0.10),
    "win_bay_front": (0.82, 1.40, 0.06, 0.08, 0.10),
    "win_bay_side": (0.38, 1.40, 0.07, 0.08, 0.10),
}
REVEAL_DEPTH = 0.12

# --------------------------------------------------- one dwelling's elevations
# (kind, s, sill z): s along the wall from the dwelling's left party line as
# it is seen, on the street and on the yard side alike.
UNIT_W = 7.5
DOOR_S = 3.84                                       # the front door
HEAD = Z_FLOOR + 2.10                               # every ground-floor head
FRONT_UNIT = [("win", 6.30, HEAD - 1.30)]
REAR_UNIT = [("door_yard", 2.65, Z_FLOOR), ("win_yard", 4.75, HEAD - 1.40)]
GABLE_W = 9.40
GABLE_ITEMS = [("win", HEAD - 1.30), ("win", Z_STOREY + 0.80)]     # on its centre
DORM_SILL = 4.55

# the bay window: a canted front on the street wall, hung clear of the ground
BAY_S, BAY_W, BAY_FRONT, BAY_OUT = 1.41, 1.80, 1.00, 0.40
BAY_SIDE = math.hypot((BAY_W - BAY_FRONT) / 2.0, BAY_OUT)
BAY_Z = (0.45, 2.52)
BAY_SILL = HEAD - 1.40

# the store, against the yard wall; its side with the door faces the terrace
STORE_OUT, STORE_TOP, STORE_DOOR = 1.80, 2.72, 0.95

# --------------------------------------------------------------- atlas sheets
WALL_U0, WALL_Y0, WALL_W, WALL_H = 2.0, 2.0, 600.0, Z_WALL * PPM
WALL_UNIT = (0.0, 60.0, 60.0, 120.0)     # where each dwelling starts in it, px
FAR_PPM = 32.0
FAR_EDGE = 0.10         # the white strip at both ends of a far elevation
BAYS = {"front": (782, 2, 240, 125), "rear": (782, 132, 240, 125)}
GABLE = (552, 278, 301, 246)
ROOF_U0, ROOF_Y0, ROOF_H = 32.0, 264.0, 422.5       # U0: a party line
ROOF_X1 = 544.0
FASC_Y0, FASC_H = 692.0, 16.0
GUTTER_PX = 8.0
PIPE_STRIP = (FASC_Y0 + FASC_H - 1 - GUTTER_PX / 2.0 - 2.5,
              FASC_Y0 + FASC_H - 1 - GUTTER_PX / 2.0 + 2.5)
BARGE_Y0, BARGE_H = 714.0, 14.0
SOF_Y0, SOF_H = 734.0, 10.0
GB_Y0, GB_H = 750.0, 28.0
UNI = 786.0

ITEM_ORIGIN = {"win": (861.0, 421.0), "win_yard": (636.0, 532.0),
               "door_yard": (552.0, 532.0)}
_apex = PORCH_EAVE + PORCH_W / 2.0 * TAN + SMALL_T
_dapex = DORM_EAVE + DORM_W / 2.0 * TAN + SMALL_T
PORCH = (608.0, 2.0, PORCH_W * PPM, _apex * PPM)
DORM = (861.0, 264.0, DORM_W * PPM, (_dapex - Z_DORM) * PPM)
BAYF = (770.0, 532.0, BAY_FRONT * PPM, (BAY_Z[1] - BAY_Z[0]) * PPM)
BAYS_SIDE = (842.0, 532.0, BAY_SIDE * PPM, BAYF[3])
YDORM = (4.0, UNI, YDORM_W * PPM, (YDORM_EAVE + SMALL_T - Z_DORM) * PPM)
CHEEK = (204.0, UNI, 156.0, YDORM[3])               # U from the dormer's face
PSIDE = (368.0, UNI, 92.0, 206.0)                   # U from the porch's face
SCREEN = (468.0, UNI, 134.0, 116.0)
DECK = (610.0, UNI, 96.0, 141.0)
STORE = (714.0, UNI, STORE_OUT * PPM, 176.0)        # U from its outer corner
BRICK = (838.0, UNI, 60.0, 128.0)
# the last tier's porch and dormer faces, out to their roofs' eaves: sheet ->
# (its near sheet, how far it reaches past the walls, the roof's fall there)
FAR_FACES = {"porch": (PORCH, 0.22, TAN), "dormer": (DORM, 0.22, TAN),
             "ydormer": (YDORM, 0.18, 0.0)}
_far_at = {"porch": (908, 822), "dormer": (4, 900), "ydormer": (106, 900)}
FAR_FACE = {k: _far_at[k] + (int(round((r[2] / PPM + 2.0 * ov) * FAR_PPM)), int(r[3] / 2.0))
            for k, (r, ov, _t) in FAR_FACES.items()}
PATCHES = {name: (908.0 + 16.0 * (i % 7), UNI + 16.0 * (i // 7), 8.0, 8.0)
           for i, name in enumerate(
               ("reveal", "blank", "sill", "tread", "beam", "flue", "crown",
                "flash", "timber", "board"))}

# where the painted-in openings stand: sheet -> (kind, s of centre, sill z,
# the sheet's foot z)
BAKED = {
    "porch": (PORCH, "door_front", PORCH_W / 2.0, Z_FLOOR, 0.0),
    "dormer": (DORM, "win_dormer", DORM_W / 2.0, DORM_SILL, Z_DORM),
    "ydormer": (YDORM, "win_ydormer", YDORM_W / 2.0, DORM_SILL, Z_DORM),
    "bay_front": (BAYF, "win_bay_front", BAY_FRONT / 2.0, BAY_SILL, BAY_Z[0]),
    "bay_side": (BAYS_SIDE, "win_bay_side", BAY_SIDE / 2.0, BAY_SILL, BAY_Z[0]),
    "store": (STORE, "door_store", STORE_OUT - STORE_DOOR, Z_FLOOR, 0.0),
}

# -------------------------------------------------------------- material ids
ID_BLANK, ID_PLINTH, ID_BOARD, ID_ROOF, ID_TRIM, ID_METAL = 0, 1, 2, 3, 4, 5
ID_SASH, ID_GLASS, ID_DOOR, ID_DECK, ID_HANDLE, ID_SCREEN = 6, 7, 8, 9, 10, 11
ID_BRICK, ID_BRICK2, ID_MORTAR, ID_CROWN = 12, 13, 14, 15
SURFACE = {
    ID_BLANK: (0.95, 0.0), ID_PLINTH: (0.90, 0.0), ID_BOARD: (0.68, 0.0),
    ID_ROOF: (0.50, 0.0), ID_TRIM: (0.55, 0.0), ID_METAL: (0.42, 0.0),
    ID_SASH: (0.45, 0.0), ID_GLASS: (0.08, 0.0), ID_DOOR: (0.46, 0.0),
    ID_DECK: (0.80, 0.0), ID_HANDLE: (0.32, 0.80), ID_SCREEN: (0.70, 0.0),
    ID_BRICK: (0.84, 0.0), ID_BRICK2: (0.84, 0.0), ID_MORTAR: (0.92, 0.0),
    ID_CROWN: (0.55, 0.0),
}

# ------------------------------------------------------------------ palettes
WHITE = (216, 214, 206)
VARIANTS = {
    "yellow": {"board": (199, 168, 104), "roof": (72, 95, 80),
               "accent": (54, 80, 66), "crown": (60, 80, 68)},
    "red": {"board": (124, 54, 44), "roof": (74, 75, 77),
            "accent": (78, 96, 104), "crown": (64, 65, 67)},
    "white": {"board": (205, 198, 180), "roof": (104, 74, 58),
              "accent": (112, 62, 48), "crown": (86, 63, 51)},
    "pale_blue": {"board": (143, 156, 163), "roof": (128, 64, 52),
                  "accent": (62, 80, 98), "crown": (108, 57, 48)},
}
DEFAULT_VARIANT = "yellow"
FIXED = {
    ID_GLASS: glazing.BASE, ID_PLINTH: (142, 139, 132), ID_BLANK: (52, 52, 52),
    ID_HANDLE: (150, 146, 138), ID_TRIM: WHITE, ID_SASH: WHITE,
    ID_METAL: (206, 205, 199), ID_DECK: (132, 118, 100),
    ID_BRICK: (136, 82, 66), ID_BRICK2: (120, 72, 60), ID_MORTAR: (156, 147, 136),
}
BAND_IDS = {
    "FASCIA": ((689, 711), {ID_TRIM, ID_METAL}),
    "BARGE": ((711, 731), {ID_TRIM, ID_ROOF}),
    "SOFFIT": ((731, 747), {ID_TRIM}),
    "GBOARD": ((747, 781), {ID_BOARD}),
}

# --------------------------------------------------------------- relief, metres
BOARD_PX = 12.0         # one board and its cover batten, 0.1875 m
BATTEN_PX = 3.2         # the batten, 50 mm
BATTEN_H = 0.022
CASING_H, SILL_H, SASH_H = 0.022, 0.035, 0.012
GUTTER_R = 0.060
TILE_W = 0.1875         # one wave of the sheet, 12 px: 40 a dwelling
TILE_ROLL = 0.022
TILE_STEP = 0.014
TILE_COURSES = 19
RIDGE_PX = 9.0


def m(v):
    """Metres -> pixels."""
    return v * PPM


def item_size_px(kind):
    w, h, cs, cb, ct = OPENINGS[kind]
    return (w + 2.0 * cs) * PPM, (h + cb + ct) * PPM


def baked_origin(sheet):
    """The painted-in opening's lower left casing corner, atlas pixels."""
    (x, y, _w, _h), kind, s, z, foot = BAKED[sheet]
    w, _, cs, cb, _ = OPENINGS[kind]
    return x + m(s - w / 2.0 - cs), y + m(z - cb - foot)


# =================================================================== sheets
def _battens(c, x0, x1, y0, y1, mid, seed, ref=None):
    """Upright boards 0.1875 m apart under cover battens, counted from *ref*;
    nothing changes along them."""
    c.paint(x0, x1, y0, y1, mid, 1.0, 1.0, height=0.0)
    sy, sx, _, X = c.field(x0, x1, y0, y1)
    ref = x0 if ref is None else ref
    k = np.floor((X - ref) / BOARD_PX).astype(np.int64)
    f = (X - ref) - k * BOARD_PX
    a = (BOARD_PX - BATTEN_PX) / 2.0
    on = (f >= a) & (f < a + BATTEN_PX)
    foot = (np.abs(f - a + 0.5) < 0.5) | (np.abs(f - a - BATTEN_PX - 0.5) < 0.5)
    tone = 0.965 + 0.07 * atlas.hash_unit(seed, k % 40)
    c.shade[sy, sx] = np.where(foot, 0.80, np.where(on, 1.02, tone))
    c.ao[sy, sx] = np.where(foot, 0.76, 1.0)
    c.height[sy, sx] = np.where(on, BATTEN_H, 0.0)


def _boards(c, x0, x1, y0, y1, mid, pitch, seed, depth=0.005):
    """Upright boards with a shadow gap."""
    c.paint(x0, x1, y0, y1, mid, 1.0, 1.0, height=0.0)
    sy, sx, _, X = c.field(x0, x1, y0, y1)
    k = np.floor((X - x0) / pitch).astype(np.int64)
    gap = (X - x0) - k * pitch < 0.8
    c.shade[sy, sx] = np.where(gap, 0.74, 0.97 + 0.06 * atlas.hash_unit(seed, k))
    c.ao[sy, sx] = np.where(gap, 0.74, 1.0)
    c.height[sy, sx] = np.where(gap, -depth, 0.0)


def _plinth(c, x0, x1, y0):
    """The concrete plinth's rows, and the boards' drip over it."""
    b0 = y0 + m(Z_FLOOR)
    c.paint(x0, x1, y0 - 2, b0, ID_PLINTH, 1.0, 1.0, height=-0.02)
    sy, sx, Y, _ = c.field(x0, x1, y0 - 2, b0)
    z = np.clip((Y - y0) / PPM / 0.20, 0.0, 1.0)
    c.shade[sy, sx] *= 0.84 + 0.16 * z ** 0.7
    c.ao[sy, sx] = 0.84 + 0.16 * z
    c.mul(x0, x1, b0 - 2, b0, 0.80, ao=0.76)


def _corner(c, x0, x1, y0, y1, inner):
    """A white corner board; *inner* is the side its shadow falls on."""
    c.paint(x0, x1, y0, y1, ID_TRIM, 1.0, 1.0, height=CASING_H + BATTEN_H)
    if inner > 0:
        c.mul(x1, x1 + 1, y0, y1, 0.80, ao=0.78)
    else:
        c.mul(x0 - 1, x0, y0, y1, 0.80, ao=0.78)


def _belt(c, x0, x1, y0, y1):
    """A white board laid level over the battens."""
    c.paint(x0, x1, y0, y1, ID_TRIM, 1.0, 1.0, height=CASING_H + BATTEN_H)
    c.mul(x0, x1, y0 - 1.2, y0, 0.78, ao=0.76)


def paint_wall(c):
    """Plinth, battened boards, the white belt, a corner board at each end."""
    x0, x1, y0 = WALL_U0 - 2, WALL_U0 + WALL_W + 2, WALL_Y0
    top = y0 + WALL_H + 2
    b0 = y0 + m(Z_FLOOR)
    _battens(c, x0, x1, b0, top, ID_BOARD, 71, WALL_U0)
    _plinth(c, x0, x1, y0)
    cw = m(CORNER_W)
    _corner(c, x0, WALL_U0 + cw, b0, top, 1)
    _corner(c, WALL_U0 + WALL_W - cw, x1, b0, top, -1)
    _belt(c, x0, x1, y0 + m(Z_BELT - 0.16), top)


def _verge(c, rect, foot, eave, half):
    """The barge boards of a small gable painted over its wall sheet, for the
    tiers whose roof ends flush with the wall: white from the soffit line up,
    the sheet's verge along the top."""
    x, y, w, h = rect
    sy, sx, Y, X = c.field(x - 2, x + w + 2, y, y + h + 2)
    line = y + m(eave - foot) + (m(half) - np.abs(X - x - w / 2.0)) * TAN
    up = Y - line
    band = up > 0
    c.mid[sy, sx] = np.where(band, np.where(up > m(SMALL_T) - 3.0, ID_ROOF, ID_TRIM),
                             c.mid[sy, sx])
    c.shade[sy, sx] = np.where(band, 1.0, np.where(up > -2.5, c.shade[sy, sx] * 0.85,
                                                   c.shade[sy, sx]))
    c.ao[sy, sx] = np.where(band, 1.0, c.ao[sy, sx])
    c.height[sy, sx] = np.where(band, 0.04, c.height[sy, sx])


def paint_porch(c):
    x, y, w, h = PORCH
    b0, cw = y + m(Z_FLOOR), m(CORNER_W)
    _battens(c, x - 2, x + w + 2, b0, y + h + 2, ID_BOARD, 73, x + w / 2.0 - 6.0)
    _plinth(c, x - 2, x + w + 2, y)
    _corner(c, x - 2, x + cw, b0, y + h + 2, 1)
    _corner(c, x + w - cw, x + w + 2, b0, y + h + 2, -1)
    z = y + m(PORCH_EAVE - 0.10)
    _belt(c, x - 2, x + w + 2, z, z + m(0.13))
    _verge(c, PORCH, 0.0, PORCH_EAVE, PORCH_W / 2.0)
    x, y, w, h = PSIDE
    _battens(c, x - 2, x + w + 2, y + m(Z_FLOOR), y + h + 2, ID_BOARD, 74, x)
    _plinth(c, x - 2, x + w + 2, y)
    _corner(c, x - 2, x + cw, y + m(Z_FLOOR), y + h + 2, 1)


def paint_dormers(c):
    cw = m(CORNER_W)
    for rect in (DORM, YDORM, CHEEK):
        x, y, w, h = rect
        _battens(c, x - 2, x + w + 2, y - 2, y + h + 2, ID_BOARD, 75,
                 x if rect is CHEEK else x + w / 2.0 - 6.0)
        _corner(c, x - 2, x + cw, y - 2, y + h + 2, 1)
        if rect is not CHEEK:
            _corner(c, x + w - cw, x + w + 2, y - 2, y + h + 2, -1)
        # the lead apron where the wall stands on the roof
        c.mul(x - 2, x + w + 2, y - 2, y + m(0.08), 0.86, ao=0.8)
    _verge(c, DORM, Z_DORM, DORM_EAVE, DORM_W / 2.0)
    x, y, w, h = YDORM
    z = y + m(YDORM_EAVE - Z_DORM)
    c.paint(x - 2, x + w + 2, z, y + h + 2, ID_TRIM, 1.0, 1.0, height=0.04)
    c.paint(x - 2, x + w + 2, y + h - 3, y + h + 2, ID_ROOF, 0.96, 1.0, height=0.05)
    c.mul(x - 2, x + w + 2, z - 2, z, 0.85, ao=0.8)


def paint_bay_window(c):
    """The bay window's three faces: boarded apron, corner posts, frieze."""
    for rect in (BAYF, BAYS_SIDE):
        x, y, w, h = rect
        _battens(c, x - 2, x + w + 2, y - 2, y + h + 2, ID_BOARD, 77, x + w / 2.0 - 6.0)
        foot, top = y + m(BAY_SILL - 0.08 - BAY_Z[0]), y + m(HEAD - BAY_Z[0])
        c.paint(x - 2, x + w + 2, foot, y + h + 2, ID_TRIM, 1.0, 1.0, height=CASING_H)
        c.mul(x - 2, x + w + 2, top, top + 0.8, 0.86, ao=0.85)
        for a, b in ((x - 2, x + 4.0), (x + w - 4.0, x + w + 2)):
            c.paint(a, b, y - 2, y + h + 2, ID_TRIM, 1.0, 1.0, height=CASING_H + BATTEN_H)
        c.paint(x - 2, x + w + 2, y - 2, y + m(0.09), ID_TRIM, 0.98, 0.95,
                height=CASING_H + BATTEN_H)


def paint_store(c):
    x, y, w, h = STORE
    _battens(c, x - 2, x + w + 2, y + m(Z_FLOOR), y + h + 2, ID_BOARD, 79, x)
    _plinth(c, x - 2, x + w + 2, y)
    _corner(c, x - 2, x + m(CORNER_W), y + m(Z_FLOOR), y + h + 2, 1)


def paint_roof(c):
    """Tile-profiled sheet steel: waves every 0.1875 m, a pressed step every
    0.34 m up the slope, and the ridge cap. One dwelling long and periodic
    on it, with a rake's margin drawn on at both ends."""
    x1, y0, h = ROOF_X1, ROOF_Y0, ROOF_H
    c.paint(0, x1, y0 - 2, y0 + h + 2, ID_ROOF, 1.0, 1.0, height=0.0)
    sy, sx, Y, X = c.field(0, x1, y0 - 2, y0 + h + 2)
    X = (X - ROOF_U0) % m(UNIT_W)
    top = h - RIDGE_PX
    p, cp = m(TILE_W), top / TILE_COURSES
    v = np.clip(Y - y0, 0.0, None)
    r = np.floor(v / cp).astype(np.int64)
    f = v / cp - r
    wave = 0.5 - 0.5 * np.cos(2.0 * np.pi * ((X / p) % 1.0))
    lap = f < 1.3 / cp
    sheet = np.floor(X / (p * 5.0)).astype(np.int64)
    tone = 1.0 + 0.045 * (atlas.hash_unit(37, sheet) - 0.5)
    shade = tone * np.where(lap, 0.68, 1.0) * (0.90 + 0.10 * wave)
    ao = np.where(lap, 0.72, 0.86 + 0.14 * wave)
    height = TILE_ROLL * wave + TILE_STEP * (1.0 - f)
    ridge = v >= top
    w = np.clip((v - top) / RIDGE_PX, 0.0, 1.0)
    shade = np.where(ridge, np.where(v < top + 1.0, 0.70, 1.0), shade)
    shade = np.where(ridge & ((X % 120.0) < 0.8), 0.80, shade)
    c.shade[sy, sx] = shade
    c.height[sy, sx] = np.where(ridge, 0.03 + 0.05 * np.sqrt(w), height)
    c.ao[sy, sx] = np.where(ridge, 1.0, ao)


def paint_bands(c):
    """The eave's board with its half-round gutter; the barge board under its
    verge flashing; the soffit; the gables' battened boards."""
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

    y0, h = BARGE_Y0, BARGE_H
    c.paint(0, ATLAS, y0 - 2, y0 + h + 2, ID_TRIM, 1.0, 1.0, height=0.0)
    c.bevel(0, ATLAS, y0 - 2, y0 + 10.5, 0.022, 0.8, axes="y")
    c.paint(0, ATLAS, y0 + 11.0, y0 + h + 2, ID_ROOF, 0.96, 1.0, height=0.050)
    c.mul(0, ATLAS, y0 + 10.4, y0 + 11.0, 0.82, ao=0.8)
    _boards(c, 0, ATLAS, SOF_Y0 - 2, SOF_Y0 + SOF_H + 2, ID_TRIM, 8.0, 41)
    c.mul(0, ATLAS, SOF_Y0 - 2, SOF_Y0 + SOF_H + 2, 0.93, ao=0.80)
    _battens(c, 0, ATLAS, GB_Y0 - 2, GB_Y0 + GB_H + 2, ID_BOARD, 71, WALL_U0)


# ================================================================ openings
def _sash(c, x0, x1, y0, y1, f, cols=1, bars=(0.66,), shade=1.0):
    """One light: a sash frame *f* px wide round a pane, with level glazing
    bars at *bars* of its height and *cols* columns."""
    c.paint(x0, x1, y0, y1, ID_SASH, 1.0, 1.0)
    c.bevel(x0, x1, y0, y1, SASH_H, 1.0)
    gx0, gx1, gy0, gy1 = x0 + f, x1 - f, y0 + f, y1 - f
    c.paint(gx0, gx1, gy0, gy1, ID_GLASS, shade, 0.9, height=0.0)
    c.mul(gx0, gx1, gy1 - 1, gy1, 0.82, ao=0.8)
    b = 0.9
    for i in range(1, cols):
        x = gx0 + (gx1 - gx0) * i / cols
        c.paint(x - b, x + b, gy0, gy1, ID_SASH, 0.98, 0.95, height=0.008)
    for t in bars:
        y = gy0 + (gy1 - gy0) * t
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


def paint_opening(c, kind, x0, y0, margin=0.0):
    """One opening, its casing's lower left corner at (x0, y0): casing, sill,
    and what closes it. *margin* bleeds a free region's edge."""
    w, h, cs, cb, ct = OPENINGS[kind]
    rw, rh = item_size_px(kind)
    ox0, ox1 = x0 + m(cs), x0 + m(cs + w)
    oy0, oy1 = y0 + m(cb), y0 + m(cb + h)
    top, g = y0 + rh, margin
    proud = 0.0 if g else BATTEN_H
    c.paint(x0 - g, x0 + rw + g, y0 - g, top + g, ID_TRIM, 1.0, 1.0, height=proud)
    c.bevel(x0, x0 + rw, y0, top, CASING_H + proud, 1.0)
    if not g:
        c.mul(x0 - 1, x0, y0, top, 0.82, ao=0.8)
        c.mul(x0 + rw, x0 + rw + 1, y0, top, 0.82, ao=0.8)
        c.mul(x0, x0 + rw, y0 - 1.5, y0, 0.78, ao=0.76)
    c.mul(ox0, ox1, oy1, oy1 + 1, 0.84, ao=0.78)
    if cb > 0:
        c.paint(x0 - g, x0 + rw + g, y0 - g, oy0, ID_METAL, 1.0)
        c.bevel(x0, x0 + rw, y0, oy0, SILL_H + proud, 1.0)
        c.paint(x0 - g, x0 + rw + g, y0 - g, y0 + 1, ID_METAL, 0.80, 0.8)
    f = m(0.045)
    if kind == "door_front":
        # a panelled leaf with a glazed upper half in six lights
        c.paint(ox0, ox1, oy0, oy1, ID_DOOR, 1.0, 1.0, height=0.0)
        a, b = ox0 + m(0.15), ox1 - m(0.15)
        mid = (a + b) / 2.0
        for p0, p1 in ((a, mid - 3), (mid + 3, b)):
            _panel(c, p0, p1, oy0 + m(0.18), oy0 + m(0.86), ID_DOOR)
        gy0, gy1 = oy0 + m(1.08), oy0 + m(1.92)
        c.paint(a - 2, b + 2, gy0 - 2, gy1 + 2, ID_DOOR, 0.86, 0.9, height=SASH_H)
        c.paint(a, b, gy0, gy1, ID_GLASS, 0.95, 0.9, height=0.0)
        c.paint(mid - 0.9, mid + 0.9, gy0, gy1, ID_DOOR, 0.95, 0.95, height=0.008)
        for t in (1 / 3.0, 2 / 3.0):
            y = gy0 + (gy1 - gy0) * t
            c.paint(a, b, y - 0.9, y + 0.9, ID_DOOR, 0.95, 0.95, height=0.008)
        for a, b in ((ox0, ox0 + 0.8), (ox1 - 0.8, ox1)):
            c.mul(a, b, oy0, oy1, 0.7, ao=0.8)
        _handle(c, ox1 - m(0.07), oy0, -1)
        c.paint(ox0, ox1, oy0, oy0 + 1.5, ID_METAL, 0.78, 0.7, height=0.004)
    elif kind == "door_store":
        # ledged boards in the casings' white
        _boards(c, ox0, ox1, oy0, oy1, ID_TRIM, m(0.90 / 7.0), 87, 0.008)
        c.mul(ox0, ox1, oy0, oy1, 0.95)
        for t in (0.22, 1.62):
            c.paint(ox0 + 2, ox1 - 2, oy0 + m(t), oy0 + m(t + 0.13), ID_TRIM, 0.97, 1.0,
                    height=0.022)
            c.mul(ox0 + 2, ox1 - 2, oy0 + m(t) - 1, oy0 + m(t), 0.78, ao=0.8)
        _handle(c, ox0 + m(0.07), oy0, 1)
    elif kind == "door_yard":
        _sash(c, ox0, ox1, oy0, oy1, m(0.10), 2, (0.52, 0.76))
        c.paint(ox0 + m(0.10), ox1 - m(0.10), oy0 + m(0.10), oy0 + m(0.62), ID_SASH,
                0.98, 0.95, height=SASH_H)
        _panel(c, ox0 + m(0.15), ox1 - m(0.15), oy0 + m(0.15), oy0 + m(0.56), ID_SASH)
        _handle(c, ox1 - m(0.05), oy0, -1)
        c.paint(ox0, ox1, oy0, oy0 + 1.5, ID_METAL, 0.78, 0.7, height=0.004)
    elif kind in ("win_yard", "win_ydormer"):
        v = m(0.50)
        _sash(c, ox0, ox0 + v, oy0, oy1, f)
        _sash(c, ox0 + v, ox1 - v, oy0, oy1, f, 2)
        _sash(c, ox1 - v, ox1, oy0, oy1, f)
    elif kind == "win_bay_front":
        _sash(c, ox0, ox1, oy0, oy1, f, 2)
    elif kind == "win_bay_side":
        _sash(c, ox0, ox1, oy0, oy1, f)
    else:
        mx = (ox0 + ox1) / 2.0
        _sash(c, ox0, mx, oy0, oy1, f)
        _sash(c, mx, ox1, oy0, oy1, f)


# ==================================================================== yard
def paint_screen(c):
    """A board screen: upright boards between posts, and a white cap."""
    x, y, w, h = SCREEN
    _boards(c, x - 2, x + w + 2, y - 2, y + h + 2, ID_SCREEN, 9.0, 83, 0.012)
    for px in (x + 3.0, x + w - 3.0):
        c.paint(px - 3.0, px + 3.0, y - 2, y + h + 2, ID_SCREEN, 1.02, 1.0)
        c.bevel(px - 3.0, px + 3.0, y - 2, y + h + 2, 0.020, 0.8, axes="x")
    c.mul(x + 6.0, x + 7.0, y - 2, y + h + 2, 0.80, ao=0.8)
    c.paint(x - 2, x + w + 2, y + h - 6, y + h + 2, ID_TRIM, 1.0, 1.0, height=0.024)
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


def paint_brick(c):
    """The chimneys' brick, its courses counted down from the crown."""
    x, y, w, h = BRICK
    brickwork.paint(c, x - 2, x + w + 2, y - 2, y + h + 2, (ID_BRICK, ID_BRICK2, ID_MORTAR),
                    tone_courses=26, seed=61, y_ref=y + h, tone=(0.92, 0.14),
                    joint_shade=0.96, arris=0.002)


def paint_patches(c):
    atlas.paint_patches(c, PATCHES, {
        "reveal": (ID_TRIM, 0.90, 0.72), "blank": (ID_BLANK, 1.0, 0.5),
        "sill": (ID_METAL, 0.96, 0.9), "tread": (ID_PLINTH, 1.02, 1.0),
        "beam": (ID_TRIM, 0.94, 0.9), "flue": (ID_BLANK, 0.45, 0.35),
        "crown": (ID_CROWN, 1.0, 1.0), "flash": (ID_ROOF, 0.92, 0.9),
        "timber": (ID_TRIM, 1.0, 0.95), "board": (ID_BOARD, 0.96, 0.95)})


# ================================================================== checks
def check_regions():
    rects = {k: ITEM_ORIGIN[k] + item_size_px(k) for k in ITEM_ORIGIN}
    rects.update(PATCHES)
    rects.update({"porch": PORCH, "dormer": DORM, "ydormer": YDORM, "cheek": CHEEK,
                  "porch_side": PSIDE, "bay_front": BAYF, "bay_side": BAYS_SIDE,
                  "screen": SCREEN, "deck": DECK, "store": STORE, "brick": BRICK,
                  "far_gable": GABLE})
    rects.update({"far_" + k: v for k, v in BAYS.items()})
    rects.update({"far_" + k + "_face": v for k, v in FAR_FACE.items()})
    rects["wall"] = (WALL_U0, WALL_Y0, WALL_W, WALL_H)
    rects["roof"] = (2.0, ROOF_Y0, ROOF_X1 - 4.0, ROOF_H)
    for name, y, h in (("fascia", FASC_Y0, FASC_H), ("barge", BARGE_Y0, BARGE_H),
                       ("soffit", SOF_Y0, SOF_H), ("gboard", GB_Y0, GB_H)):
        rects[name] = (2.0, y, ATLAS - 4.0, h)
    bad = atlas.region_problems(rects, ATLAS)
    for name, (rect, kind, _s, _z, _f) in BAKED.items():
        x, y = baked_origin(name)
        w, h = item_size_px(kind)
        if x < rect[0] - 1e-6 or x + w > rect[0] + rect[2] + 1e-6 or y + h > rect[1] + rect[3]:
            bad.append("%s leaves its sheet" % name)
    if bad:
        raise ValueError("atlas layout: " + "; ".join(bad))


def weather(c):
    """Where the weather goes; scripts/weathering.py says what it looks like.
    Every sheet that stands on the ground has V as height from it, so the
    splash and the shelter under an eave are exact."""
    w = weathering.Weather(c, clean=(ID_GLASS,), steel=(ID_ROOF, ID_METAL))
    w.grime()
    w.fade((ID_BOARD, ID_TRIM, ID_SASH, ID_DOOR, ID_SCREEN), 0.09)
    w.wash((ID_BOARD, ID_SCREEN, ID_BRICK, ID_BRICK2, ID_MORTAR))
    low = (ID_BOARD, ID_TRIM)
    for x, y, wd, h in ((WALL_U0, WALL_Y0, WALL_W, WALL_H), PORCH, PSIDE, STORE):
        a, b = x - 2, x + wd + 2
        w.plinth(a, b, y, y + m(Z_FLOOR), (ID_PLINTH,))
        w.splash(a, b, y + m(Z_FLOOR), y + m(Z_FLOOR + 0.7), low, amount=0.13, fall=0.16,
                 specks=0.10, speck_fall=0.2)
    w.shelter(0, WALL_U0 + WALL_W + 2, WALL_Y0 + m(3.0), WALL_Y0 + WALL_H, low, 0.08)
    for x, y, wd, h in (DORM, YDORM, CHEEK):
        w.splash(x - 2, x + wd + 2, y, y + m(0.5), low, amount=0.10, fall=0.12)
    w.roof(0, ROOF_X1, ROOF_Y0, ROOF_H, ROOF_H / PPM, (ID_ROOF,))
    g0 = FASC_Y0 + FASC_H - 1 - GUTTER_PX
    w.runs(0, ATLAS, FASC_Y0 - 2, g0, (ID_TRIM,), 0.18, fall=6.0, lo=0.4, hi=1.6)
    w.add("D", 0, ATLAS, g0, g0 + 4, lambda Y, X, nz: 0.08 + 0.10 * nz("blotch"), (ID_METAL,))
    x, y, wd, h = SCREEN
    w.splash(x - 2, x + wd + 2, y, y + h, (ID_SCREEN,), amount=0.24, fall=0.20)
    w.add("G", x - 2, x + wd + 2, y - 2, y + 24, lambda Y, X, nz: 0.16
          * np.exp(-np.clip(Y - y, 0, None) / 9.0) * nz("blotch"), (ID_SCREEN,))
    dx, dy, dw, dh = DECK
    w.add("D", dx - 2, dx + dw + 2, dy - 2, dy + dh + 2,
          lambda Y, X, nz: 0.18 * nz("blotch") + 0.12 * nz("speck"), (ID_DECK,))
    places = [(k,) + ITEM_ORIGIN[k] for k in ITEM_ORIGIN]
    places += [(BAKED[n][1],) + baked_origin(n) for n in BAKED]
    for kind, x0, yb in places:
        wd, h, cs, cb, ct = OPENINGS[kind]
        rw, rh = item_size_px(kind)
        ox0, oy0, oy1 = x0 + m(cs), yb + m(cb), yb + m(cb + h)
        if kind == "door_front":
            w.door(ox0, ox0 + m(wd), oy0, oy1, (ID_DOOR,),
                   handle=(ox0 + m(wd - 0.09), oy0 + m(1.03)))
        elif kind == "door_yard":
            w.door(ox0, ox0 + m(wd), oy0, oy1, (ID_SASH,))
        elif kind == "door_store":
            w.door(ox0, ox0 + m(wd), oy0, oy1, (ID_TRIM,))
        else:
            w.window(x0, yb, rw, rh, oy0, oy1, m(0.045), (ID_TRIM, ID_METAL), (ID_SASH,))
    return w


# ================================================================ resolving
def paint(ss=atlas.SS):
    """Paint once: ids, shade, AO and height. Colour comes later, per variant."""
    check_regions()
    c = atlas.Canvas(ATLAS, ss, PPM)
    paint_bands(c)
    c.check_bands(BAND_IDS)
    for fn in (paint_wall, paint_roof, paint_porch, paint_dormers, paint_bay_window,
               paint_store):
        fn(c)
    for kind, (x, y) in ITEM_ORIGIN.items():
        paint_opening(c, kind, x, y, 2.0)
    for name in BAKED:
        paint_opening(c, BAKED[name][1], *baked_origin(name))
    for fn in (paint_screen, paint_deck, paint_brick, paint_patches):
        fn(c)
    for x, y, w, h in list(BAYS.values()) + list(FAR_FACE.values()) + [GABLE]:      # held for compose()
        c.paint(x - 2, x + w + 2, y - 2, y + h + 2, ID_BOARD, 1.0, 1.0, height=0.0)

    c.shade *= 1.0 + 0.025 * atlas.noise(c, 3, 40.0) + 0.012 * atlas.noise(c, 4, 8.0)
    upright = np.isin(c.mid, (ID_BOARD, ID_SCREEN))
    vgrain = atlas.noise(c, 10, 0.35, 60.0)
    c.shade[upright] *= 1.0 + 0.030 * vgrain[upright]
    c.height[upright] += 0.0003 * vgrain[upright]
    deck = c.mid == ID_DECK
    c.shade[deck] *= 1.0 + 0.05 * atlas.noise(c, 5, 60.0, 0.35)[deck]
    mineral = np.isin(c.mid, (ID_PLINTH, ID_BRICK, ID_BRICK2))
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
    t[ID_BOARD], t[ID_ROOF] = pal["board"], pal["roof"]
    t[ID_SCREEN] = np.array(pal["board"], np.float32) * 0.96
    t[ID_DOOR], t[ID_CROWN] = pal["accent"], pal["crown"]
    return t


def _cut(img, x, y, w, h):
    return img[int(round(y)):int(round(y)) + int(round(h)),
               int(round(x)):int(round(x)) + int(round(w))]


def _halve(big, kind, rect, img):
    """Average *big* two by two and write it at *rect* with a gutter; *kind*
    says how texels average: "srgb" in linear light, "normal" renormalised,
    "linear" as they are."""
    x, y, w, h = rect
    big = np.array(big[:2 * h, :2 * w], np.float32)
    if kind == "srgb":
        big = atlas.srgb_to_linear(big)
    elif kind == "normal":
        big = big / 127.5 - 1.0
    small = big.reshape(h, 2, w, 2, 3).mean(axis=(1, 3))
    if kind == "srgb":
        small = atlas.linear_to_srgb(small)
    elif kind == "normal":
        small /= np.maximum(np.linalg.norm(small, axis=-1, keepdims=True), 1e-6)
        small = (small + 1.0) * 127.5
    g = 2
    y0, x0 = max(y - g, 0), max(x - g, 0)
    x1 = min(x + w + g, ATLAS)
    img[y0:y + h + g, x0:x1] = np.pad(
        small, ((y - y0, g), (x - x0, x1 - x - w), (0, 0)), mode="edge")


def compose(img, kind):
    """The far tiers' elevations out of *img*'s own finished sheets, at half
    density (rows from the bottom): a dwelling's street and yard walls, the
    street one with its bay window seen flat, a whole gable, and the porch's
    and the dormers' faces, their edges carried on out to the eaves."""
    img = np.array(img, np.float32)

    def put(big, item, s, z):
        w, h, cs, cb, _ = OPENINGS[item]
        a = _cut(img, *ITEM_ORIGIN[item], *item_size_px(item))
        px, py = int(round(m(s - w / 2.0 - cs))), int(round(m(z - cb)))
        big[py:py + a.shape[0], px:px + a.shape[1]] = a
    for side, unit in (("front", FRONT_UNIT), ("rear", REAR_UNIT)):
        h = 2 * BAYS[side][3]
        big = _cut(img, WALL_U0 + WALL_UNIT[1], WALL_Y0, 480, h).copy()
        for it in unit:
            put(big, *it)
        if side == "front":
            y = int(round(m(BAY_Z[0])))
            front, cheek = _cut(img, *BAYF), _cut(img, *BAYS_SIDE)
            n = int(round(m(BAY_OUT)))
            cheek = cheek[:, (np.arange(n) * cheek.shape[1] / n).astype(int)]
            row = np.concatenate([cheek, front, cheek], axis=1)
            x = int(round(m(BAY_S - BAY_W / 2.0)))
            big[y:y + row.shape[0], x:x + row.shape[1]] = row
            px, py, pw, _ = PATCHES["flash"]
            y += row.shape[0]
            big[y:y + int(m(0.24)), x + 6:x + row.shape[1] - 6] = img[int(py + 4), int(px + pw / 2)]
        # the corner boards, and on a party line the pipe's white line
        n = int(m(FAR_EDGE))
        edge = _cut(img, WALL_U0 + 1, WALL_Y0, n, h)
        low = int(m(Z_FLOOR))
        big[low:, :n], big[low:, -n:] = edge[low:], edge[low:]
        _halve(big, kind, BAYS[side], img)
    h = 2 * GABLE[3]
    wall = _cut(img, WALL_U0, WALL_Y0, 602, WALL_H)
    up = _cut(img, WALL_U0, GB_Y0 + 6, 602, 16).mean(axis=0, keepdims=True)
    big = np.concatenate([wall, np.repeat(up, h - wall.shape[0], axis=0)])
    for item, z in GABLE_ITEMS:
        put(big, item, GABLE_W / 2.0, z)
    _halve(big, kind, GABLE, img)
    for name, (rect, _ov, fall) in FAR_FACES.items():
        _x, _y, w, h = FAR_FACE[name]
        near = _cut(img, *rect)
        n = (2 * w - near.shape[1] + 1) // 2
        cols = np.arange(2 * w) - n
        inside = np.clip(cols, 1, near.shape[1] - 2)
        drop = np.round(np.abs(cols - inside) * fall).astype(int)
        rows = np.minimum(np.arange(2 * h)[:, None] + drop[None, :], near.shape[0] - 1)
        _halve(near[rows, inside[None, :]], kind, FAR_FACE[name], img)
    return img


def export(out_dir, ss=atlas.SS):
    os.makedirs(out_dir, exist_ok=True)
    c = paint(ss)
    cav = atlas.cavity(c, radius_px=1.5, depth_m=0.012)
    c.weather.dust(cav, (ID_BOARD, ID_SCREEN, ID_BRICK, ID_BRICK2, ID_MORTAR), 0.12)
    rough = 0.04 * atlas.noise(c, 13, 20.0)
    path = os.path.join(out_dir, ASSET)
    orm = compose(atlas.orm(c, SURFACE, rough, 0.5 * cav), "linear")
    normal = compose(atlas.normal_map(c, flat_ids=(ID_GLASS,)), "normal")
    lit = compose(glazing.night_rooms(atlas.coverage(c, ID_GLASS) > 0,
                                      atlas.emission(c, ID_GLASS)), "srgb")
    written = [atlas.save(orm, path + "_orm.png"), atlas.save(normal, path + "_normal.png"),
               atlas.save(lit, path + "_emission.png")]
    glass = atlas.coverage(c, ID_GLASS) >= 0.5
    for v in VARIANTS:
        rgb = glazing.rooms(glass, atlas.albedo(c, lut(v), grime=0.25 * cav))
        written.append(atlas.save(compose(rgb, "srgb"), "%s_albedo_%s.png" % (path, v)))
    return written


if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    if len(sys.argv) > 1 and sys.argv[1] == "export":
        for p in export(os.path.join(here, "export")):
            print(p)
    else:
        print(__doc__)
