# SPDX-License-Identifier: GPL-3.0-or-later

"""Albedo, ORM, normal and emission atlas for omakotitalo_brick_dormer, and
the layout build.py maps into.

This describes one asset, so it lives beside build.py, which imports the
heights, opening sizes and region rects from here: the pixel layout and the
UVs are one set of numbers. Importing defines constants only (numpy alone);
painting needs scipy and Pillow and runs in system Python:

    python3 facade_atlas.py export      # writes every map into ./export

The atlas is a trim sheet, V up, in pixels:

    y    2 ..  262   WALL    concrete plinth and facing brick, z 0 .. 4.06
    y  268 ..  402   TIMBER  dark-stained vertical boards over a belt board,
                             V at 32 px/m from each boarded wall's own foot
    y  408 ..  696   ROOF    concrete tiles, 18 courses, V at 46.9 px/m of slope
    y  702 ..  722   FASCIA  the eave board with its gutter
    y  728 ..  752   SOFFIT  boarded eave underside, V stretched over the overhang
    y  758 ..  899   unique  doors, chimney, sunroom glazing, balcony railing
    y  905 .. 1001   unique  windows, roof window
    y 1007 .. 1021   VERGE   barge board under the tiles' edge, V across it

WALL, TIMBER, ROOF, FASCIA, SOFFIT and VERGE span the full width and tile in U. Every
opening's region carries its casing as well as its glazing: a tiling band
cannot place a casing.

Painting produces a material-id map, a shade multiplier, an AO map and a
height map once; each variant is those coloured by its own palette, so the
variants differ in colour alone. Relief that answers the sun (tile waves and
laps, brick faces, boards, the gutter's roll) is height and reaches the
renderer through the normal map; shade carries tone, wear and occlusion.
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

ASSET = "omakotitalo_brick_dormer"
ATLAS = 1024
PPM = 64.0

# ------------------------------------------------------- heights, metres
COURSE = brickwork.COURSE
Z_FLOOR = 0.3125         # plinth top and ground floor: 4 courses
Z_UPPER = 3.4375         # upper floor and the foot of the gable boarding: 40 more
Z_EAVE = 3.95            # the main roof's underside meets the eave walls here
BELT = 0.1875            # belt board at the foot of a boarded wall

# -------------------------------------------------------------- openings
# kind -> (width, height, casing side, casing bottom, casing top), metres.
OPENINGS = {
    "door_front": (0.95, 2.10, 0.10, 0.0, 0.10),
    "door_glazed": (0.90, 2.10, 0.10, 0.0, 0.10),
    "sun": (1.25, 1.65, 0.08, 0.08, 0.10),
    "win": (1.80, 1.30, 0.10, 0.10, 0.10),
    "win_wide": (2.40, 1.30, 0.10, 0.10, 0.10),
    "win_small": (0.80, 1.10, 0.10, 0.10, 0.10),
    "win_dormer": (1.50, 1.10, 0.10, 0.10, 0.10),
}
REVEAL_DEPTH = {"door_front": 0.20, "sun": 0.08}
REVEAL_DEFAULT = 0.12
# where a window's mullion stands, from the left of its opening: a wide fixed
# light beside a narrow one that opens, as the period's windows are
MULLION = {"win": 0.50, "win_wide": 0.60, "win_dormer": 1.05, "sun": 0.625}
FRAME = 0.06

# ----------------------------------------------------------------- bands
WALL_Y0, WALL_H = 2.0, 260.0
TIM_Y0, TIM_H, TIM_PPM = 268.0, 134.0, 32.0
TAN = 0.84                              # 40 degrees
SLOPE_F = math.sqrt(1.0 + TAN * TAN)    # slope length per metre of plan
ROOF_Y0, ROOF_H = 408.0, 288.0
COURSES = 18                            # tile courses, eave to ridge
SLOPE_LEN = 4.70 * SLOPE_F              # build.py asserts it: half depth + eave
ROOF_PPM = ROOF_H / SLOPE_LEN
TILE_C = SLOPE_LEN / COURSES            # one course up the slope: 0.341 m
WAVES = 108                             # tile rolls round the atlas: 0.148 m each
FASC_Y0, FASC_H = 702.0, 20.0           # = the roof slab's 0.3125 m
GUTTER_PX = 8.0
PIPE_STRIP = (FASC_Y0 + FASC_H - 1 - GUTTER_PX / 2.0 - 2.5,
              FASC_Y0 + FASC_H - 1 - GUTTER_PX / 2.0 + 2.5)
SOF_Y0, SOF_H = 728.0, 24.0
UNI_A, UNI_B = 758.0, 905.0
VERGE_Y0, VERGE_H = 1007.0, 14.0

ITEM_ORIGIN = {
    "door_front": (4.0, UNI_A), "door_glazed": (84.0, UNI_A),
    "sun": (228.0, UNI_A),
    "win": (4.0, UNI_B), "win_wide": (138.0, UNI_B),
    "win_small": (310.0, UNI_B), "win_dormer": (380.0, UNI_B),
}
CHIMNEY = (160.0, UNI_A, 62.0, 134.0)   # anchored at its top
CHIM_HEAD = 0.234                       # three courses of cap under the rim
RAIL_W, RAIL_H = 3.40, 1.26
RAIL = (326.0, UNI_A, RAIL_W * PPM, RAIL_H * PPM)
ROOFWIN_W, ROOFWIN_L = 0.90, 1.20       # across, up the slope
ROOFWIN = (496.0, UNI_B, ROOFWIN_W * PPM, ROOFWIN_L * PPM)
PATCHES = {n: (560.0 + 16.0 * i, UNI_A, 8.0, 8.0) for i, n in enumerate(
    ("reveal", "blank", "tread", "cap", "barge", "flue", "deck", "soffit", "metal", "sill"))}


def item_size_px(kind):
    w, h, cs, cb, ct = OPENINGS[kind]
    return (w + 2.0 * cs) * PPM, (h + cb + ct) * PPM


# ---------------------------------------------------------- material ids
(ID_BLANK, ID_PLINTH, ID_BRICK, ID_BRICK2, ID_MORTAR, ID_TIMBER, ID_ROOF, ID_TRIM,
 ID_SASH, ID_GLASS, ID_DOOR, ID_METAL, ID_SOFFIT, ID_RAIL, ID_HANDLE, ID_BARGE,
 ID_GAP) = range(17)
SURFACE = {
    ID_BLANK: (0.95, 0.0), ID_PLINTH: (0.90, 0.0), ID_BRICK: (0.84, 0.0),
    ID_BRICK2: (0.80, 0.0), ID_MORTAR: (0.93, 0.0), ID_TIMBER: (0.70, 0.0),
    ID_ROOF: (0.78, 0.0), ID_TRIM: (0.50, 0.0), ID_SASH: (0.46, 0.0),
    ID_GLASS: (glazing.ROUGHNESS, 0.0), ID_DOOR: (0.48, 0.0), ID_METAL: (0.50, 0.0),
    ID_SOFFIT: (0.74, 0.0), ID_RAIL: (0.62, 0.0), ID_HANDLE: (0.32, 0.80),
    ID_BARGE: (0.58, 0.0), ID_GAP: (0.90, 0.0),
}

# -------------------------------------------------------------- palettes
VARIANTS = {
    # red brick, brown-stained timber and joinery, brown tiles
    "red_brick": {"brick": (138, 81, 62), "brick2": (116, 68, 55),
                  "mortar": (130, 116, 104), "timber": (92, 62, 45),
                  "roof": (100, 76, 63), "trim": (114, 82, 60), "door": (134, 88, 56),
                  "barge": (74, 51, 39), "metal": (72, 53, 43), "soffit": (138, 104, 76)},
    # white sand-lime brick, black-stained timber, dark grey tiles
    "white_brick": {"brick": (204, 200, 190), "brick2": (190, 186, 176),
                    "mortar": (176, 172, 164), "timber": (72, 68, 64),
                    "roof": (74, 74, 76), "trim": (78, 74, 70), "door": (118, 78, 52),
                    "barge": (66, 62, 59), "metal": (62, 61, 60), "soffit": (186, 180, 168)},
    # yellow brick, brown timber, brown-grey tiles
    "yellow_brick": {"brick": (198, 168, 118), "brick2": (180, 148, 100),
                     "mortar": (174, 164, 146), "timber": (100, 68, 46),
                     "roof": (92, 76, 66), "trim": (102, 72, 52), "door": (112, 72, 46),
                     "barge": (92, 63, 45), "metal": (82, 62, 48), "soffit": (166, 134, 98)},
    # red brick, white-painted timber and joinery, red tiles, tile-red sheet metal
    "red_brick_white": {"brick": (138, 81, 62), "brick2": (116, 68, 55),
                        "mortar": (134, 122, 110), "timber": (212, 208, 198),
                        "roof": (136, 76, 59), "trim": (216, 213, 204), "door": (70, 88, 82),
                        "barge": (214, 210, 201), "metal": (112, 64, 52),
                        "soffit": (206, 202, 192)},
}
DEFAULT_VARIANT = "red_brick"
FIXED = {ID_GLASS: glazing.BASE, ID_PLINTH: (146, 144, 138), ID_BLANK: (52, 52, 52),
         ID_HANDLE: (152, 148, 140), ID_GAP: (44, 40, 37)}

BAND_IDS = {
    "WALL": ((0, 264), {ID_PLINTH, ID_BRICK, ID_BRICK2, ID_MORTAR}),
    "TIMBER": ((266, 404), {ID_TIMBER, ID_BARGE}),
    "ROOF": ((406, 698), {ID_ROOF}),
    "FASCIA": ((700, 724), {ID_METAL, ID_BARGE}),
    "SOFFIT": ((726, 754), {ID_SOFFIT}),
    "VERGE": ((1005, 1023), {ID_ROOF, ID_BARGE}),
}

# ---------------------------------------------------------------- relief
BATTEN_H, CASING_H, SILL_H, SASH_H = 0.016, 0.020, 0.030, 0.012
GUTTER_R = 0.065
WAVE_H = 0.030           # a tile's roll over its pan
TILE_STEP = 0.022        # a course's nose over the one below


def m(v):
    return v * PPM


# ================================================================= bands
def paint_wall(c):
    y0 = WALL_Y0
    yp = y0 + m(Z_FLOOR)
    brickwork.paint(c, 0, ATLAS, yp, y0 + WALL_H + 2, (ID_BRICK, ID_BRICK2, ID_MORTAR),
                    tone_courses=64, seed=31, tone=(0.90, 0.20), joint_shade=0.94,
                    arris=0.002)
    c.paint(0, ATLAS, y0 - 2, yp, ID_PLINTH, 1.0, 1.0, height=0.0)
    sy, sx, Y, _ = c.field(0, ATLAS, 0, yp)
    z = (Y - y0) / PPM
    c.shade[sy, sx] *= 0.84 + 0.16 * np.clip(z / 0.22, 0.0, 1.0) ** 0.7
    c.ao[sy, sx] = np.minimum(c.ao[sy, sx], 0.84 + 0.16 * np.clip(z / 0.22, 0, 1))
    c.mul(0, ATLAS, yp - 1.5, yp + 0.5, 0.82, ao=0.78)      # the damp course's joint


def paint_timber(c):
    """Vertical boards, battens over their joints, 0.125 m pitch; nothing
    changes along a board, so the band runs at half density in V. A belt
    board, flashed at its foot, closes the boarding over the brick."""
    y0, h = TIM_Y0, TIM_H
    c.paint(0, ATLAS, y0 - 2, y0 + h + 2, ID_TIMBER, 1.0, 1.0)
    sy, sx, _, X = c.field(0, ATLAS, y0 - 2, y0 + h + 2)
    p = m(0.125)
    b = np.floor(X / p).astype(np.int64)
    col = X - b * p
    tone = 1.0 + 0.10 * (atlas.hash_unit(11, b) - 0.5)
    gap = col < 1.0
    batten = (col >= 1.0) & (col < 3.5)
    c.shade[sy, sx] = tone * np.where(gap, 0.72, np.where(col >= p - 1.0, 0.86, 1.0))
    c.ao[sy, sx] = np.where(gap, 0.76, 1.0)
    c.height[sy, sx] = np.where(batten, BATTEN_H * np.clip(
        np.minimum(col - 1.0, 3.5 - col) / 0.6, 0, 1), 0.0)
    top = y0 + BELT * TIM_PPM
    c.paint(0, ATLAS, y0 - 2, top, ID_BARGE, 1.0, 1.0, height=0.026)
    c.paint(0, ATLAS, y0 - 2, y0 + 0.75, ID_BARGE, 0.74, 0.78)
    c.paint(0, ATLAS, top, top + 1, None, 0.80, 0.80)


def paint_roof(c):
    """Double-roll concrete tiles in straight courses: rolls across U, each
    course's nose lapping the one below. V runs at ROOF_PPM, so heights that
    vary with V are scaled by ROOF_PPM / PPM to keep their slopes physical."""
    y0, h = ROOF_Y0, ROOF_H
    k = ROOF_PPM / PPM
    c.paint(0, ATLAS, y0 - 2, y0 + h + 2, ID_ROOF, 1.0, 1.0, height=0.0)
    sy, sx, Y, X = c.field(0, ATLAS, y0 - 2, y0 + h + 2)
    cp = h / COURSES
    v = (Y - y0) / cp
    row = np.floor(v).astype(np.int64)
    r = v - row                                         # 0 at a course's nose
    wp = ATLAS / float(WAVES)
    u = X / wp
    wave = np.floor(u).astype(np.int64) % WAVES
    t = u - np.floor(u)
    roll = 0.5 + 0.5 * np.cos(2.0 * np.pi * (t - 0.5))  # 1 on the roll, 0 in the pan
    roll = roll ** 0.8
    tone = 0.90 + 0.20 * atlas.hash_unit(wave // 2, row % COURSES, 23)
    side = (t < 0.09) & (wave % 2 == 0)                 # the side lap, every other pan
    nose = r < 0.09
    shade = tone * (0.80 + 0.20 * roll)
    shade = np.where(nose, shade * 0.66, shade)
    shade = np.where(side, shade * 0.80, shade)
    ao = 0.78 + 0.22 * roll
    ao = np.where(nose, ao * 0.75, ao)
    c.shade[sy, sx], c.ao[sy, sx] = shade, ao
    c.height[sy, sx] = WAVE_H * roll + TILE_STEP * k * (1.0 - r)
    # the ridge tiles: half-round caps, one every 0.4 m, bedded over the top course
    r0 = y0 + h - 0.15 * ROOF_PPM
    sy, sx, Y, X = c.field(0, ATLAS, r0, y0 + h + 2)
    q = X / (ATLAS / 40.0)
    cell = np.floor(q).astype(np.int64)
    d = np.clip((Y - r0) / (0.15 * ROOF_PPM), 0.0, 1.0)
    c.shade[sy, sx] = (0.92 + 0.14 * atlas.hash_unit(cell, 41)) * np.where(q - cell < 0.06, 0.72, 1.0)
    c.ao[sy, sx] = 1.0
    c.height[sy, sx] = 0.03 + 0.05 * k * np.sqrt(np.clip(1.0 - (1.0 - d) ** 2, 0.0, 1.0))
    c.mul(0, ATLAS, r0 - 1.5, r0, 0.62, ao=0.65)


def paint_fascia(c):
    y0, h = FASC_Y0, FASC_H
    top = y0 + h
    c.paint(0, ATLAS, y0 - 2, top + 2, ID_BARGE, 1.0, 1.0, height=0.0)
    c.paint(0, ATLAS, y0 - 2, y0 + 1, ID_BARGE, 0.84, 0.85)
    g0 = top - 1 - GUTTER_PX
    c.paint(0, ATLAS, g0, top - 1, ID_METAL, 1.0)
    sy, sx, Y, _ = c.field(0, ATLAS, g0, top - 1)
    u = 2.0 * (Y - g0) / GUTTER_PX - 1.0
    c.height[sy, sx] = GUTTER_R * np.sqrt(np.clip(1.0 - u * u, 0.0, 1.0))
    c.paint(0, ATLAS, g0, g0 + 1, ID_METAL, 0.80)
    c.paint(0, ATLAS, top - 1, top + 2, ID_METAL, 0.78, height=0.0)
    c.ao[c.sl(0, ATLAS, g0 - 3, top + 2)] = 0.9
    for k, f in enumerate((0.92, 0.86, 0.78)):
        c.mul(0, ATLAS, g0 - 3 + k, g0 - 2 + k, f)
    sy, sx, _, X = c.field(0, ATLAS, g0 + 2, top - 1)
    hang = (X % 64.0) < 2.0
    c.shade[sy, sx] = np.where(hang, c.shade[sy, sx] * 0.82, c.shade[sy, sx])
    c.height[sy, sx] = np.where(hang, c.height[sy, sx] + 0.004, c.height[sy, sx])


def paint_soffit(c):
    """Boards along the eave, four across the overhang."""
    y0, h = SOF_Y0, SOF_H
    c.paint(0, ATLAS, y0 - 2, y0 + h + 2, ID_SOFFIT, 0.92, 0.80, height=0.0)
    sy, sx, Y, _ = c.field(0, ATLAS, y0 - 2, y0 + h + 2)
    v = np.clip((Y - y0) / h, 0.0, 1.0)
    joint = ((Y - y0) % (h / 4.0)) < 1.0
    c.shade[sy, sx] = np.where(joint, 0.72, 0.94) * (0.82 + 0.18 * v)
    c.ao[sy, sx] = np.where(joint, 0.60, 0.68 + 0.24 * v)
    c.height[sy, sx] = np.where(joint, -0.006, 0.0)


def paint_verge(c):
    """A gable's edge, V square to the slope: two lapped boards, and over
    them the edge of the tiles in its shadow line."""
    y0, h = VERGE_Y0, VERGE_H
    c.paint(0, ATLAS, y0 - 2, y0 + h + 2, ID_BARGE, 1.0, 1.0, height=0.0)
    c.paint(0, ATLAS, y0 - 2, y0 + 1, None, 0.84, 0.88)
    mid, top = y0 + 5.5, y0 + 11.0
    c.paint(0, ATLAS, mid, top, None, 1.06, 1.0, height=0.022)
    c.mul(0, ATLAS, mid - 1, mid, 0.72, ao=0.75)
    c.paint(0, ATLAS, top, y0 + h + 2, ID_ROOF, 0.95, 1.0, height=0.045)
    c.mul(0, ATLAS, top - 1, top, 0.62, ao=0.68)
    sy, sx, _, X = c.field(0, ATLAS, top, y0 + h + 2)
    c.shade[sy, sx] *= np.where((X % (ATLAS / 47.0)) < 1.5, 0.68, 1.0)


# ============================================================== openings
def glass_pane(c, x0, x1, y0, y1):
    c.paint(x0, x1, y0, y1, ID_GLASS, 1.0, 0.9, height=0.0)
    c.mul(x0, x1, y1 - 1, y1, 0.82, ao=0.8)


def paint_opening(c, kind):
    x0, y0 = ITEM_ORIGIN[kind]
    w, h, cs, cb, ct = OPENINGS[kind]
    rw, rh = item_size_px(kind)
    ox0, ox1 = x0 + m(cs), x0 + m(cs + w)
    oy0, oy1 = y0 + m(cb), y0 + m(cb + h)
    c.paint(x0 - 2, x0 + rw + 2, y0 - 2, y0 + rh + 2, ID_TRIM, 1.0, 1.0, height=0.0)
    c.bevel(x0, x0 + rw, y0, y0 + rh, CASING_H, 1.0)
    # the casing's outline: the joint against the wall, and at the opening
    for a, b, e, f in ((x0, x0 + 1, y0, y0 + rh), (x0 + rw - 1, x0 + rw, y0, y0 + rh)):
        c.mul(a, b, e, f, 0.86, ao=0.86)
    top = y0 + rh
    c.paint(x0 - 2, x0 + rw + 2, top - 1.5, top + 2, ID_METAL, 1.0, height=0.030)
    c.mul(x0 - 2, x0 + rw + 2, top - 2.5, top - 1.5, 0.80, ao=0.8)
    c.mul(ox0 - 1, ox1 + 1, oy1, oy1 + 1, 0.84, ao=0.80)
    if cb > 0:                                          # sheet-metal sill
        c.paint(x0 - 2, x0 + rw + 2, y0 - 2, oy0 - 1, ID_METAL, 1.0)
        c.bevel(x0, x0 + rw, y0, oy0 - 1, SILL_H, 1.5)
        c.mul(x0 - 2, x0 + rw + 2, y0 - 2, y0 + 1, 0.76, ao=0.8)
    if kind.startswith("door"):
        paint_door(c, ox0, ox1, oy0, oy1, kind)
        return
    f = m(FRAME)
    c.paint(ox0, ox1, oy0, oy1, ID_SASH, 1.0, 1.0)
    c.bevel(ox0, ox1, oy0, oy1, SASH_H, 1.0)
    lights = [(ox0 + f, ox1 - f)]
    if kind in MULLION:
        mx = ox0 + m(MULLION[kind])
        lights = [(ox0 + f, mx - f * 0.8), (mx + f * 0.8, ox1 - f)]
        c.mul(mx - 0.5, mx + 0.5, oy0 + 1, oy1 - 1, 0.74, ao=0.8)
    for a, b in lights:
        glass_pane(c, a, b, oy0 + f, oy1 - f)


def paint_door(c, x0, x1, y0, y1, kind):
    c.paint(x0, x1, y0, y1, ID_DOOR if kind == "door_front" else ID_SASH, 1.0, 1.0, height=0.0)
    if kind == "door_front":
        # a panelled hardwood leaf of the 1980s: vertical boards, a tall
        # narrow light on the lock side
        for xx in np.arange(x0 + m(0.10), x1 - 2, m(0.105)):
            c.mul(xx, xx + 1, y0 + m(0.10), y1 - m(0.08), 0.74, ao=0.82)
            c.lift(xx, xx + 1, y0 + m(0.10), y1 - m(0.08), -0.004)
        gx0, gx1 = x1 - m(0.36), x1 - m(0.20)
        gy0, gy1 = y0 + m(0.55), y0 + m(1.90)
        c.paint(gx0 - 2, gx1 + 2, gy0 - 2, gy1 + 2, ID_DOOR, 0.86, 0.9)
        c.bevel(gx0 - 2, gx1 + 2, gy0 - 2, gy1 + 2, SASH_H, 1.0)
        glass_pane(c, gx0, gx1, gy0, gy1)
        c.mul(x0, x1, y1 - 1, y1, 0.70, ao=0.75)
        c.mul(x0, x0 + 1, y0, y1, 0.76, ao=0.8)
        c.mul(x1 - 1, x1, y0, y1, 0.76, ao=0.8)
    else:
        f = m(0.10)
        c.bevel(x0, x1, y0, y1, SASH_H, 1.0)
        glass_pane(c, x0 + f, x1 - f, y0 + m(0.42), y1 - f)
        c.mul(x0 + f, x1 - f, y0 + m(0.36), y0 + m(0.36) + 1, 0.82, ao=0.85)
        c.mul(x0 + f, x1 - f, y0 + m(0.10), y0 + m(0.10) + 1, 0.82, ao=0.85)
    hx = x1 - m(0.07)
    c.paint(hx - 1.5, hx + 0.5, y0 + m(0.95), y0 + m(1.12), ID_HANDLE, 0.9, height=0.018)
    c.paint(hx - 5, hx, y0 + m(1.05), y0 + m(1.05) + 1.5, ID_HANDLE, 1.0, height=0.035)
    c.paint(x0, x1, y0, y0 + 1.5, None, 0.76, 0.7)


def paint_rail(c):
    """The balcony's railing: upright boards on a dark gap, under a wide top
    rail, over the deck's edge board. An opaque approximation."""
    x0, y0, w, h = RAIL
    c.paint(x0 - 2, x0 + w + 2, y0 - 2, y0 + h + 2, ID_RAIL, 1.0, 1.0, height=0.020)
    a, b = y0 + m(0.24), y0 + h - m(0.09)
    c.paint(x0 - 2, x0 + w + 2, a, b, ID_GAP, 1.0, 0.60, height=0.0)
    p = m(0.125)
    for i, xx in enumerate(np.arange(x0, x0 + w - 1, p)):
        tone = 0.95 + 0.08 * float(atlas.hash_unit(np.int64(i), 5))
        c.paint(xx + 0.9, xx + p - 0.9, a - 4, b, ID_RAIL, tone, 0.95, height=0.020)
        c.mul(xx + 0.9, xx + p - 0.9, b - 2, b, 0.74, ao=0.8)
    c.mul(x0 - 2, x0 + w + 2, a - 5, a - 4, 0.80, ao=0.85)
    c.paint(x0 - 2, x0 + w + 2, y0 - 2, y0 + 1, None, 0.82, 0.85)


def paint_chimney(c):
    x0, y0, w, h = CHIMNEY
    top = y0 + h
    brickwork.paint(c, x0 - 2, x0 + w + 2, y0 - 2, top + 2, (ID_BRICK, ID_BRICK2, ID_MORTAR),
                    tone_courses=64, seed=37, y_ref=top, arris=0.002)
    head = top - m(CHIM_HEAD)
    c.lift(x0 - 2, x0 + w + 2, head, top + 2, 0.03)     # the corbelled head courses
    c.mul(x0 - 2, x0 + w + 2, head - 2, head, 0.70, ao=0.72)
    c.paint(x0 - 2, x0 + w + 2, top - 2.5, top + 2, ID_METAL, 1.0, 1.0, height=0.04)


def paint_roofwin(c):
    x0, y0, w, h = ROOFWIN
    c.paint(x0 - 2, x0 + w + 2, y0 - 2, y0 + h + 2, ID_METAL, 1.0, 1.0, height=0.0)
    c.bevel(x0, x0 + w, y0, y0 + h, 0.02, 2.0)
    f = m(0.10)
    c.mul(x0 + f - 1, x0 + w - f + 1, y0 + f - 1, y0 + h - f + 1, 0.80, ao=0.85)
    glass_pane(c, x0 + f, x0 + w - f, y0 + f, y0 + h - f)


# ================================================================ sheet
def check_regions():
    rects = {k: ITEM_ORIGIN[k] + item_size_px(k) for k in OPENINGS}
    rects.update(chimney=CHIMNEY, rail=RAIL, roofwin=ROOFWIN)
    rects.update(PATCHES)
    bad = atlas.region_problems(rects, ATLAS)
    if bad:
        raise ValueError("atlas layout: " + "; ".join(bad))


def weather(c):
    """Where the weather goes; scripts/weathering.py says what it looks like.
    WALL's V is height from the ground on every wall that samples it. The roof
    band is sampled again below the main eave (the sunroom's roof carries five
    more courses), so nothing on it gathers toward the eave."""
    w = weathering.Weather(c, clean=(ID_GLASS,), steel=(ID_METAL,))
    brick = (ID_BRICK, ID_BRICK2, ID_MORTAR)
    w.grime()
    w.fade((ID_TIMBER, ID_TRIM, ID_SASH, ID_DOOR, ID_RAIL, ID_BARGE, ID_SOFFIT), amount=0.08)
    w.wash((ID_TIMBER,) + brick)
    w.plinth(0, ATLAS, WALL_Y0, WALL_Y0 + m(Z_FLOOR), (ID_PLINTH,))
    w.splash(0, ATLAS, WALL_Y0 + m(Z_FLOOR), WALL_Y0 + m(1.3), brick, amount=0.12, specks=0.12)
    w.bloom(0, ATLAS, WALL_Y0 + m(Z_FLOOR), WALL_Y0 + m(1.6), brick, amount=0.10, fade=m(0.8))
    w.shelter(0, ATLAS, WALL_Y0 + m(3.2), WALL_Y0 + m(3.7), brick, amount=0.07,
              top=WALL_Y0 + WALL_H + 2)
    # tiles: runs down the slope, moss-grey patches in the pans, chalking
    y0, y1 = ROOF_Y0 - 2, ROOF_Y0 + ROOF_H + 2
    w.add("D", 0, ATLAS, y0, y1, lambda Y, X, nz: 0.12 * atlas.smoothstep(0.0, 1.5, nz("long")),
          (ID_ROOF,))
    w.add("G", 0, ATLAS, y0, y1, lambda Y, X, nz: 0.16 * atlas.smoothstep(0.55, 1.0, nz("blotch"))
          * (0.5 + 0.5 * np.cos(2.0 * np.pi * X * WAVES / ATLAS)), (ID_ROOF,))
    w.add("F", 0, ATLAS, y0, y1, lambda Y, X, nz: 0.05 + 0.10 * nz("big"), (ID_ROOF,))
    g0 = FASC_Y0 + FASC_H - 9.0
    w.runs(0, ATLAS, FASC_Y0 - 2, g0, (ID_BARGE,), 0.16, fall=6.0, lo=0.4, hi=1.6)
    w.add("D", 0, ATLAS, g0, g0 + 4, lambda Y, X, nz: 0.06 + 0.10 * nz("blotch"), (ID_METAL,))
    x0, y0, cw, ch = CHIMNEY
    w.runs(x0 - 2, x0 + cw + 2, y0, y0 + ch - 2.5, brick, 0.22, fall=30.0)
    x0, y0, rw, rh = RAIL
    w.runs(x0 - 2, x0 + rw + 2, y0 - 2, y0 + rh - m(0.09), (ID_RAIL,), 0.14, fall=24.0)
    for kind, (wd, h, cs, cb, ct) in OPENINGS.items():
        x0, yb = ITEM_ORIGIN[kind]
        rw, rh = item_size_px(kind)
        ox0, ox1 = x0 + m(cs), x0 + m(cs + wd)
        oy0, oy1 = yb + m(cb), yb + m(cb + h)
        if kind.startswith("door"):
            w.door(ox0, ox1, oy0, oy1, (ID_DOOR, ID_SASH), handle=(ox1 - m(0.07), oy0 + m(1.05)))
        else:
            w.window(x0, yb, rw, rh, oy0, oy1, m(FRAME), (ID_TRIM, ID_METAL), (ID_SASH,))
    return w


def paint(ss=atlas.SS):
    """Paint once: ids, shade, AO and height. Colour comes later, per variant."""
    check_regions()
    c = atlas.Canvas(ATLAS, ss, PPM)
    paint_wall(c)
    paint_timber(c)
    paint_roof(c)
    paint_fascia(c)
    paint_soffit(c)
    paint_verge(c)
    for kind in OPENINGS:
        paint_opening(c, kind)
    paint_rail(c)
    paint_chimney(c)
    paint_roofwin(c)
    atlas.paint_patches(c, PATCHES, {
        "reveal": (ID_TRIM, 0.72, 0.60), "blank": (ID_BLANK, 1.0, 0.5),
        "tread": (ID_PLINTH, 1.02, 1.0), "cap": (ID_METAL, 0.95, 0.95),
        "barge": (ID_BARGE, 1.0, 1.0), "flue": (ID_BLANK, 0.45, 0.35),
        "deck": (ID_RAIL, 0.84, 0.80), "soffit": (ID_SOFFIT, 0.88, 0.76),
        "metal": (ID_METAL, 1.0, 1.0), "sill": (ID_METAL, 0.92, 0.9)})
    c.check_bands(BAND_IDS)

    wear = 0.025 * atlas.noise(c, 3, 40.0) + 0.015 * atlas.noise(c, 4, 8.0)
    c.shade *= 1.0 + wear
    boards = np.isin(c.mid, (ID_TIMBER, ID_RAIL, ID_DOOR))
    vgrain = atlas.noise(c, 10, 0.35, 60.0)
    c.shade[boards] *= 1.0 + 0.030 * vgrain[boards]
    c.height[boards] += 0.0003 * vgrain[boards]
    mineral = np.isin(c.mid, (ID_PLINTH, ID_ROOF, ID_BRICK, ID_BRICK2, ID_MORTAR))
    pores = atlas.noise(c, 9, 0.8)
    c.shade[mineral] *= 1.0 + 0.030 * pores[mineral]
    c.height[mineral] += 0.0004 * pores[mineral]
    weather(c)
    c.pad()
    return c


def lut(variant):
    pal = VARIANTS[variant]
    t = np.zeros((256, 3), np.float32)
    for i, col in FIXED.items():
        t[i] = col
    for i, key in ((ID_BRICK, "brick"), (ID_BRICK2, "brick2"), (ID_MORTAR, "mortar"),
                   (ID_TIMBER, "timber"), (ID_ROOF, "roof"), (ID_TRIM, "trim"),
                   (ID_SASH, "trim"), (ID_DOOR, "door"), (ID_METAL, "metal"),
                   (ID_BARGE, "barge"), (ID_SOFFIT, "soffit"), (ID_RAIL, "timber")):
        t[i] = pal[key]
    return t


def export(out_dir, ss=atlas.SS, variants=None):
    c = paint(ss)
    cav = atlas.cavity(c, radius_px=1.5, depth_m=0.012)
    c.weather.dust(cav, (ID_TIMBER, ID_BRICK, ID_BRICK2, ID_MORTAR))
    rough = 0.04 * atlas.noise(c, 13, 20.0)
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, ASSET)
    glass_any = atlas.coverage(c, ID_GLASS) > 0
    written = [atlas.save(atlas.orm(c, SURFACE, rough, 0.5 * cav), path + "_orm.png"),
               atlas.save(atlas.normal_map(c, flat_ids=(ID_GLASS,)), path + "_normal.png"),
               atlas.save(glazing.night_rooms(glass_any, atlas.emission(c, ID_GLASS)),
                          path + "_emission.png")]
    glass = atlas.coverage(c, ID_GLASS) >= 0.5
    for v in variants or VARIANTS:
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
