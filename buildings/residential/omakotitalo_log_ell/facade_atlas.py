# SPDX-License-Identifier: GPL-3.0-or-later

"""Albedo, ORM, normal and emission atlas for omakotitalo_log_ell, and the
layout build.py maps into.

This describes one asset, so it lives beside build.py, which imports the
heights, opening sizes and region rects from here: the pixel layout and the
UVs are one set of numbers. Importing defines constants only (numpy alone);
painting needs scipy and Pillow and runs in system Python:

    python3 facade_atlas.py export      # writes every map into ./export

The atlas is a trim sheet, V up, in pixels:

    y    2 ..  220   WALL    plinth and squared logs, z 0 .. 3.40; the gables
                             over 3.30 repeat its middle courses
    y  228 ..  451   ROOF    standing-seam sheet, V at 32 px/m, the ridge
                             at 451, more sheet over it for the coarse mips
    y  476 ..  576   TIMBER  warm fine boards lining the entrance and the
                             terrace's ceiling, V at 40 px/m
    y  584 ..  604   SOFFIT  boarded eave underside, V stretched over it
    y  610 ..  631   FASCIA  an eave's edge with its gutter (PIPE_STRIP)
    y  637 ..  658   VERGE   the gables' roof edges
    y  664 ..  769   DECK    decking boards, V at 36 px/m out from the wall
    y  776 .. 1020   unique  doors, windows, the stack, the heat pump, patches

The bands span the full width and tile in U.

Painting produces a material-id map, a shade multiplier, an AO map and a
height map once; each variant is those coloured by its own palette, so the
variants differ in colour alone. Relief that answers the sun (log joints,
seams, the gutter) is height and reaches the renderer through the normal map;
shade carries tone, wear and occlusion.
"""

import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                "..", "..", "..", "scripts"))
import atlas  # noqa: E402
import glazing  # noqa: E402
import weathering  # noqa: E402

ASSET = "omakotitalo_log_ell"
ATLAS = 1024
PPM = 64.0

# ------------------------------------------------------- heights, metres
Z_FLOOR = 0.30                   # plinth top and the floor
COURSE = 0.25                    # one log
Z_EAVE = Z_FLOOR + 12 * COURSE   # 3.30: the roof's underside at every eave wall
HEAD = Z_FLOOR + 9 * COURSE      # 2.55: the openings' heads, on a joint
TAN = 1.0 / 3.0                  # every slope
SLOPE_F = math.sqrt(1.0 + TAN * TAN)
ROOF_T = 0.32                    # the roof slab, measured upright
ROOF_RUN = 6.60                  # the longest slope in plan: ridge to terrace
WALL_TOP = 3.40                  # the band's: a wall runs 0.1 m into the roof
GABLE_DROP = 8 * COURSE          # gables over Z_EAVE sample this much lower
DECK_D = 2.90                    # terrace and its step, out from the wall
RECESS_H = 10 * COURSE           # the entrance recess, floor to ceiling

# ------------------------------------------------ windows and doors, metres
# kind -> (width, height) of its region, frame included
UNITS = {
    "door_front": (1.625, 2.20), "door_slide": (3.20, 2.25),
    "win_big": (2.40, 2.10), "win_a": (1.80, 1.40), "win_b": (1.80, 1.40),
    "win_g": (1.60, 1.40), "win_h": (1.60, 1.40),
    "win_small": (1.20, 0.60), "win_sauna": (1.20, 0.60),
}
LEAF = {"door_front": (1.00, 2.10), "door_slide": (1.50, 2.10)}
FRAME = 0.075
DOOR_AXIS = FRAME + LEAF["door_front"][0] / 2.0     # the leaf's, from the unit's left
SLIDE_AXIS = 0.825                                  # the sliding leaf's
HEAT_PUMP = (0.80, 0.60)
STACK = (0.80, 1.30)             # one side of the stack's sheet case

# ----------------------------------------------------------------- bands
WALL_Y0, WALL_H = 2.0, WALL_TOP * PPM
ROOF_Y0, ROOF_PPM = 228.0, 32.0
ROOF_H = ROOF_RUN * SLOPE_F * ROOF_PPM
ROOF_OVER = 18.0                 # sheet past the ridge, next to the timber
TIM_Y0, TIM_H, TIM_PPM = 476.0, 100.0, 40.0
SOF_Y0, SOF_H = 584.0, 20.0
FASC_Y0, FASC_H = 610.0, ROOF_T * PPM
GUTTER = (6.0, 15.0)             # its rows, from the band's foot
PIPE_STRIP = (FASC_Y0 + GUTTER[0] + 2.2, FASC_Y0 + GUTTER[1] - 2.2)
VERGE_Y0, VERGE_H = 637.0, ROOF_T * PPM
DECK_Y0, DECK_PPM = 664.0, 36.0
DECK_H = DECK_D * DECK_PPM
UNI, UNI2 = 776.0, 930.0

LOG_PX = COURSE * PPM            # 16
SLAT_PX = ATLAS / 170.0          # the lining's, 0.094 m
SEAM_PX = 32.0                   # a seam every 0.5 m

ITEM_ORIGIN = {
    "door_front": (4.0, UNI), "door_slide": (116.0, UNI), "win_big": (329.0, UNI),
    "win_a": (491.0, UNI), "win_b": (614.0, UNI), "win_g": (737.0, UNI),
    "win_h": (848.0, UNI), "win_small": (4.0, UNI2), "win_sauna": (89.0, UNI2),
}
PUMP = (174.0, UNI2, HEAT_PUMP[0] * PPM, HEAT_PUMP[1] * PPM)
CASE = (234.0, UNI2, STACK[0] * PPM, STACK[1] * PPM)
PATCHES = {n: (300.0 + 18.0 * i, UNI2, 8.0, 8.0)
           for i, n in enumerate(("blank", "reveal", "sill", "cap", "soot", "tread",
                                  "post", "vent", "slat", "pump", "deck"))}


def item_size_px(kind):
    w, h = UNITS[kind]
    return w * PPM, h * PPM


# ---------------------------------------------------------- material ids
(ID_BLANK, ID_PLINTH, ID_LOG, ID_ROOF, ID_SLAT, ID_SOFFIT, ID_EDGE, ID_METAL, ID_DECK,
 ID_FRAME, ID_GLASS, ID_DOOR, ID_HANDLE, ID_TRIM, ID_PUMP) = range(15)
SURFACE = {
    ID_BLANK: (0.95, 0.0), ID_PLINTH: (0.88, 0.0), ID_LOG: (0.66, 0.0),
    ID_ROOF: (0.40, 0.0), ID_SLAT: (0.58, 0.0), ID_SOFFIT: (0.66, 0.0),
    ID_EDGE: (0.42, 0.0), ID_METAL: (0.40, 0.0), ID_DECK: (0.80, 0.0),
    ID_FRAME: (0.42, 0.0), ID_GLASS: (glazing.ROUGHNESS, 0.0), ID_DOOR: (0.40, 0.0),
    ID_HANDLE: (0.32, 0.80), ID_TRIM: (0.62, 0.0), ID_PUMP: (0.50, 0.0),
}

# -------------------------------------------------------------- palettes
VARIANTS = {
    # light grey stain, the grain still in it
    "light_grey": {"log": (155, 157, 155), "soffit": (162, 164, 161), "trim": (150, 152, 150),
                   "slat": (176, 133, 91)},
    # between grey and beige
    "greige": {"log": (171, 163, 149), "soffit": (178, 170, 156), "trim": (166, 158, 144),
               "slat": (172, 128, 86)},
    # dark brown stain; its trim stays lighter than the glass
    "dark_brown": {"log": (92, 79, 69), "soffit": (99, 86, 76), "trim": (90, 78, 69),
                   "slat": (180, 137, 95)},
    # white
    "white": {"log": (220, 219, 213), "soffit": (212, 211, 205), "trim": (214, 213, 207),
              "slat": (178, 136, 94)},
}
DEFAULT_VARIANT = "light_grey"
FIXED = {ID_GLASS: glazing.BASE, ID_PLINTH: (148, 147, 143), ID_BLANK: (52, 52, 52),
         ID_HANDLE: (168, 166, 160), ID_ROOF: (84, 86, 88), ID_EDGE: (78, 79, 80),
         ID_METAL: (75, 76, 77), ID_FRAME: (80, 80, 81), ID_DOOR: (80, 80, 81),
         ID_DECK: (156, 143, 126), ID_PUMP: (182, 182, 178)}

BAND_IDS = {
    "WALL": ((0, 224), {ID_PLINTH, ID_LOG}),
    "ROOF": ((226, 470), {ID_ROOF}),
    "TIMBER": ((474, 578), {ID_SLAT}),
    "SOFFIT": ((582, 606), {ID_SOFFIT}),
    "FASCIA": ((608, 633), {ID_TRIM, ID_EDGE, ID_METAL}),
    "VERGE": ((635, 660), {ID_TRIM, ID_EDGE}),
    "DECK": ((662, 771), {ID_DECK}),
}


def m(v):
    return v * PPM


# ================================================================= bands
def boards(c, y0, y1, mid, pitch, seed, spread, joint=0.62, depth=0.010, gap=1.1):
    """Upright boards: a dark open joint a board, each with its own tone."""
    sy, sx, _, X = c.field(0, ATLAS, y0, y1)
    b = np.floor(X / pitch).astype(np.int64)
    d = X - b * pitch
    lit = np.clip(np.minimum(d, pitch - d) / gap, 0.0, 1.0)
    c.mid[sy, sx] = mid
    c.shade[sy, sx] = (1.0 - spread / 2.0 + spread * atlas.hash_unit(b, seed)) * (
        joint + (1.0 - joint) * lit)
    c.ao[sy, sx] = 0.68 + 0.32 * lit
    c.height[sy, sx] = -depth * (1.0 - lit)


def paint_wall(c):
    """Squared laminated logs, 0.25 m to a course: a flat face with a small
    chamfer to each joint, its own tone, and a few fine drying checks."""
    y0 = WALL_Y0
    yp, top = y0 + m(Z_FLOOR), y0 + WALL_H + 4
    sy, sx, Y, X = c.field(0, ATLAS, yp, top)
    k = np.floor((Y - yp) / LOG_PX).astype(np.int64)
    d = Y - yp - k * LOG_PX
    d = np.minimum(d, LOG_PX - d)
    cham = np.clip(d / 2.3, 0.0, 1.0)
    c.mid[sy, sx] = ID_LOG
    c.shade[sy, sx] = (0.955 + 0.09 * atlas.hash_unit(k, 31)) * np.where(d < 0.75, 0.46, 0.90 + 0.10 * cham)
    c.ao[sy, sx] = 0.55 + 0.45 * cham
    c.height[sy, sx] = 0.020 - 0.018 * (1.0 - cham)
    c.paint(0, ATLAS, y0 - 2, yp, ID_PLINTH, 1.0, 1.0, height=0.0)
    sy, sx, Y, _ = c.field(0, ATLAS, 0, yp)
    z = np.clip((Y - y0) / PPM / 0.20, 0.0, 1.0)
    c.shade[sy, sx] *= 0.88 + 0.12 * z ** 0.7
    c.ao[sy, sx] = np.minimum(c.ao[sy, sx], 0.86 + 0.14 * z)
    c.mul(0, ATLAS, yp - 1.5, yp, 0.74, ao=0.74)         # under the first log


def paint_roof(c):
    """Standing-seam sheet: a seam every 0.5 m up the slope, and
    the ridge's flashing along the top row."""
    y0, h = ROOF_Y0, ROOF_H
    c.paint(0, ATLAS, y0 - 2, y0 + h + 2, ID_ROOF, 1.0, 1.0, height=0.0)
    sy, sx, Y, X = c.field(0, ATLAS, y0 - 2, y0 + h + 2)
    b = np.floor(X / SEAM_PX).astype(np.int64)
    u = X - b * SEAM_PX
    tone = 0.96 + 0.08 * atlas.hash_unit(b, 23)
    seam = u < 2.2
    c.shade[sy, sx] = tone * np.where(seam, 1.10, np.where((u < 4.0) | (u > SEAM_PX - 1.5),
                                                             0.74, 1.0))
    c.ao[sy, sx] = np.where(seam, 1.0, np.where(u < 4.0, 0.80, 1.0))
    c.height[sy, sx] = np.where(seam, 0.030 * np.clip(np.minimum(u, 2.2 - u) / 0.6, 0, 1),
                                0.002 * np.sin(np.pi * np.clip(u / SEAM_PX, 0, 1)))
    r0 = y0 + h - 0.16 * ROOF_PPM
    c.paint(0, ATLAS, r0, y0 + h + ROOF_OVER, ID_ROOF, 1.05, 1.0, height=0.012)
    c.mul(0, ATLAS, r0 - 0.9, r0, 0.72, ao=0.74)


def paint_timber(c):
    boards(c, TIM_Y0 - 2, TIM_Y0 + TIM_H + 2, ID_SLAT, SLAT_PX, 11, 0.26, joint=0.55,
           depth=0.012, gap=1.0)


def paint_soffit(c):
    """Boards along the eave, V 0 at the wall, 1 at the fascia."""
    y0, h = SOF_Y0, SOF_H
    c.paint(0, ATLAS, y0 - 2, y0 + h + 2, ID_SOFFIT, 0.92, 0.80, height=0.0)
    sy, sx, Y, _ = c.field(0, ATLAS, y0 - 2, y0 + h + 2)
    v = np.clip((Y - y0) / h, 0.0, 1.0)
    joint = ((Y - y0) % (h / 3.0)) < 1.0
    c.shade[sy, sx] = np.where(joint, 0.72, 0.95) * (0.84 + 0.16 * v)
    c.ao[sy, sx] = np.where(joint, 0.62, 0.70 + 0.24 * v)
    c.height[sy, sx] = np.where(joint, -0.006, 0.0)


def paint_fascia(c):
    """An eave: a board in the walls' colour, the half-round gutter on it and
    the sheet's drip over the gutter."""
    y0, h = FASC_Y0, FASC_H
    top = y0 + h
    c.paint(0, ATLAS, y0 - 2, top + 2, ID_TRIM, 1.0, 1.0, height=0.0)
    c.paint(0, ATLAS, y0 - 2, y0 + 1, ID_TRIM, 0.84, 0.85)
    g0, g1 = y0 + GUTTER[0], y0 + GUTTER[1]
    c.mul(0, ATLAS, g0 - 2, g0, 0.76, ao=0.78)
    c.paint(0, ATLAS, g0, g1, ID_METAL, 1.0, 1.0)
    sy, sx, Y, X = c.field(0, ATLAS, g0, g1)
    u = 2.0 * (Y - g0) / (g1 - g0) - 1.0
    c.height[sy, sx] = 0.070 * np.sqrt(np.clip(1.0 - u * u, 0.0, 1.0))
    hang = (X % 64.0) < 2.0
    c.shade[sy, sx] = np.where(hang, 0.80, 1.0)
    c.paint(0, ATLAS, g1, top + 2, ID_EDGE, 1.04, 1.0, height=0.030)
    c.mul(0, ATLAS, g1, g1 + 1.5, 0.66, ao=0.66)


def paint_verge(c):
    """A gable's edge: a board in the walls' colour under the folded edge of
    the sheet, its lengths lapped every 2 m."""
    y0, h = VERGE_Y0, VERGE_H
    top = y0 + h
    c.paint(0, ATLAS, y0 - 2, top + 2, ID_TRIM, 1.0, 1.0, height=0.0)
    c.paint(0, ATLAS, y0 - 2, y0 + 1, ID_TRIM, 0.82, 0.84)
    k = top - 6.5
    c.mul(0, ATLAS, k - 1.25, k, 0.68, ao=0.70)
    c.paint(0, ATLAS, k, top + 2, ID_EDGE, 1.05, 1.0, height=0.026)
    sy, sx, _, X = c.field(0, ATLAS, k, top + 2)
    c.shade[sy, sx] *= np.where((X % 128.0) < 1.0, 0.78, 1.0)


def paint_deck(c):
    """Boards along the house, 0.125 m, with open gaps, each length its own
    tone; the last 0.35 m is the step's tread."""
    y0, h = DECK_Y0, DECK_H
    p = 0.125 * DECK_PPM
    c.paint(0, ATLAS, y0 - 2, y0 + h + 2, ID_DECK, 1.0, 1.0, height=0.0)
    sy, sx, Y, X = c.field(0, ATLAS, y0 - 2, y0 + h + 2)
    r = np.floor((Y - y0) / p).astype(np.int64)
    d = (Y - y0) - r * p
    q = np.floor((X + 97.0 * r) / 256.0).astype(np.int64) % 4
    gap = (d < 0.8) | (((X + 97.0 * r) % 256.0) < 1.0)
    c.shade[sy, sx] = np.where(gap, 0.50, 0.90 + 0.18 * atlas.hash_unit(r + 8, q, 9))
    c.ao[sy, sx] = np.where(gap, 0.60, 1.0)
    c.height[sy, sx] = np.where(gap, -0.004, 0.0)


# ============================================================== openings
def glass_pane(c, x0, x1, y0, y1):
    c.paint(x0, x1, y0, y1, ID_GLASS, 1.0, 0.9, height=0.0)
    c.mul(x0, x1, y1 - 1, y1, 0.82, ao=0.8)


def casing(c, x0, x1, y0, y1):
    """The dark outer frame, with the joint round it."""
    c.paint(x0 - 2, x1 + 2, y0 - 2, y1 + 2, ID_FRAME, 1.0, 1.0, height=0.0)
    c.bevel(x0, x1, y0, y1, 0.018, 1.0)
    for a, b, e, f in ((x0, x0 + 1, y0, y1), (x1 - 1, x1, y0, y1), (x0, x1, y1 - 1.5, y1)):
        c.mul(a, b, e, f, 0.80, ao=0.80)


def light(c, x0, x1, y0, y1):
    """A sash line and the pane inside the rect."""
    c.mul(x0 - 1.75, x1 + 1.75, y0 - 1.75, y1 + 1.75, 0.84, ao=0.84)
    c.paint(x0 - 1.0, x1 + 1.0, y0 - 1.0, y1 + 1.0, ID_FRAME, 1.08, 1.0, height=0.010)
    glass_pane(c, x0, x1, y0, y1)


def paint_window(c, kind):
    """One undivided pane in a slim dark frame over a sheet sill."""
    x0, y0 = ITEM_ORIGIN[kind]
    w, h = item_size_px(kind)
    x1, y1, f = x0 + w, y0 + h, m(FRAME)
    casing(c, x0, x1, y0, y1)
    light(c, x0 + f, x1 - f, y0 + f, y1 - f)
    c.paint(x0 - 2, x1 + 2, y0 - 2, y0 + 1.5, ID_METAL, 1.0, 1.0, height=0.020)


def paint_door_front(c):
    """A flat leaf of upright boards with a long bar handle, and a full-height
    side light on its right."""
    x0, y0 = ITEM_ORIGIN["door_front"]
    w, h = item_size_px("door_front")
    x1, y1, f = x0 + w, y0 + h, m(FRAME)
    lw, lh = LEAF["door_front"]
    casing(c, x0, x1, y0, y1)
    a, b, t = x0 + f, x0 + f + m(lw), y0 + m(lh)
    c.paint(a, b, y0 - 2, t, ID_DOOR, 1.0, 1.0, height=0.008)
    for k in range(1, 7):
        gx = a + (b - a) * k / 7.0
        c.paint(gx - 0.5, gx + 0.5, y0 + 2, t - 2, None, 0.72, 0.8, height=0.0)
    for e, g in ((a, a + 0.75), (b - 0.75, b)):
        c.mul(e, g, y0, t, 0.66, ao=0.76)
    c.mul(a, b, t - 1, t, 0.66, ao=0.75)
    hx = b - m(0.09)
    c.paint(hx - 1.1, hx + 1.1, y0 + m(0.70), y0 + m(1.50), ID_HANDLE, 1.0, height=0.045)
    c.mul(hx + 1.1, hx + 2.1, y0 + m(0.68), y0 + m(1.49), 0.74, ao=0.85)
    light(c, b + f, x1 - f, y0 + f, y1 - f)
    c.paint(x0, x1, y0 - 2, y0 + 1.25, ID_METAL, 0.95, 0.8, height=0.012)


def paint_door_slide(c):
    """Two tall panes; the left one slides, on a slightly heavier frame."""
    x0, y0 = ITEM_ORIGIN["door_slide"]
    w, h = item_size_px("door_slide")
    x1, y1, f = x0 + w, y0 + h, m(FRAME)
    casing(c, x0, x1, y0, y1)
    xm = x0 + m(SLIDE_AXIS + LEAF["door_slide"][0] / 2.0)
    s = m(0.060)
    c.paint(x0 + f - 1, xm + s / 2, y0 + 2, y1 - f + 1, ID_FRAME, 1.05, 1.0, height=0.016)
    c.mul(xm + s / 2, xm + s / 2 + 1, y0 + 2, y1 - f, 0.70, ao=0.76)
    light(c, x0 + f + s / 2, xm - s / 2, y0 + m(0.10), y1 - f - 1.5)
    light(c, xm + s / 2 + 1.5, x1 - f, y0 + f, y1 - f)
    hx = x0 + f + 1.4
    c.paint(hx - 0.9, hx + 0.9, y0 + m(0.92), y0 + m(1.22), ID_HANDLE, 1.0, height=0.03)
    c.paint(x0, x1, y0 - 2, y0 + 1.5, ID_METAL, 0.95, 0.8, height=0.012)


def paint_case(c):
    """One side of the stack's sheet case: a standing fold up its middle and
    at the corners, a lap half way, and the flashing at its foot."""
    x, y, w, h = CASE
    c.paint(x - 2, x + w + 2, y - 2, y + h + 2, ID_EDGE, 1.08, 1.0, height=0.0)
    for a in (x - 0.6, x + w / 2 - 0.6, x + w - 0.6):
        c.paint(a, a + 1.2, y - 2, y + h + 2, None, 1.16, 1.0, height=0.02)
        c.mul(a + 1.2, a + 2.0, y - 2, y + h + 2, 0.80, ao=0.85)
    c.mul(x - 2, x + w + 2, y + h - 1.5, y + h + 2, 0.80, ao=0.85)
    c.mul(x - 2, x + w + 2, y + h * 0.52, y + h * 0.52 + 0.8, 0.74, ao=0.8)


def paint_pump(c):
    """The heat pump's outdoor unit, its fan behind a wire guard."""
    x, y, w, h = PUMP
    c.paint(x - 2, x + w + 2, y - 2, y + h + 2, ID_PUMP, 1.0, 1.0, height=0.0)
    cx, cy, r = x + w * 0.40, y + h * 0.50, h * 0.41
    c.disc(cx, cy, r, ID_BLANK, 1.0, 0.7, height=-0.02)
    for k in range(1, 5):
        c.disc(cx, cy, r * k / 4.4, ID_BLANK, 1.7, None, inner=r * k / 4.4 - 0.5)
    c.disc(cx, cy, r * 0.2, ID_PUMP, 0.8, 0.9)
    c.mul(x + w * 0.80, x + w * 0.80 + 0.8, y, y + h, 0.72, ao=0.8)


# ================================================================ sheet
def check_regions():
    rects = {k: ITEM_ORIGIN[k] + item_size_px(k) for k in UNITS}
    rects["pump"] = PUMP
    rects.update(PATCHES)
    bad = atlas.region_problems(rects, ATLAS, bands_top=DECK_Y0 + DECK_H)
    if bad:
        raise ValueError("atlas layout: " + "; ".join(bad))


def weather(c):
    """Where the weather goes, lightly: a well-kept house a few years old.
    WALL's V is height from the ground up to the eaves, and the courses the
    gables repeat start over the splash zone. The other bands carry noise
    alone: slopes of three lengths share the roof's."""
    w = weathering.Weather(c, clean=(ID_GLASS,), steel=(ID_METAL, ID_ROOF, ID_EDGE))
    w.grime(0.020)
    w.fade((ID_LOG, ID_TRIM, ID_SLAT, ID_SOFFIT), amount=0.05, base=0.01)
    w.wash((ID_LOG, ID_SLAT))
    yp = WALL_Y0 + m(Z_FLOOR)
    w.plinth(0, ATLAS, WALL_Y0, yp, (ID_PLINTH,))
    w.splash(0, ATLAS, yp, WALL_Y0 + m(1.0), (ID_LOG,), amount=0.07, specks=0.05)
    w.add("D", 0, ATLAS, ROOF_Y0 - 2, ROOF_Y0 + ROOF_H + 2, lambda Y, X, nz: 0.09
          * atlas.smoothstep(0.0, 1.5, nz("long")), (ID_ROOF,))
    w.add("D", 0, ATLAS, DECK_Y0 - 2, DECK_Y0 + DECK_H + 2,
          lambda Y, X, nz: 0.05 + 0.10 * nz("blotch"), (ID_DECK,))
    x, y, _w, _h = PATCHES["tread"]
    w.add("D", x - 2, x + 10, y - 2, y + 10, 0.10)
    return w


def paint(ss=atlas.SS):
    """Paint once: ids, shade, AO and height. Colour comes later, per variant."""
    check_regions()
    c = atlas.Canvas(ATLAS, ss, PPM)
    for fn in (paint_wall, paint_roof, paint_timber, paint_soffit, paint_fascia,
               paint_verge, paint_deck, paint_door_front, paint_door_slide, paint_case,
               paint_pump):
        fn(c)
    for kind in UNITS:
        if kind.startswith("win"):
            paint_window(c, kind)
    atlas.paint_patches(c, PATCHES, {
        "blank": (ID_BLANK, 1.0, 0.5), "reveal": (ID_TRIM, 0.94, 0.82),
        "sill": (ID_METAL, 1.05, 0.95), "cap": (ID_EDGE, 1.05, 1.0),
        "soot": (ID_BLANK, 0.45, 0.35), "tread": (ID_PLINTH, 1.0, 0.92),
        "post": (ID_TRIM, 1.0, 1.0), "vent": (ID_METAL, 1.0, 1.0),
        "slat": (ID_SLAT, 0.96, 0.85), "pump": (ID_PUMP, 1.0, 1.0),
        "deck": (ID_DECK, 0.80, 0.85)})
    c.check_bands(BAND_IDS)

    c.shade *= 1.0 + 0.020 * atlas.noise(c, 3, 40.0) + 0.012 * atlas.noise(c, 4, 8.0)
    upright = c.mid == ID_SLAT
    grain = atlas.noise(c, 10, 0.35, 40.0)
    c.shade[upright] *= 1.0 + 0.045 * grain[upright]
    c.height[upright] += 0.0003 * grain[upright]
    level = np.isin(c.mid, (ID_DECK, ID_SOFFIT, ID_TRIM))
    hgrain = atlas.noise(c, 12, 60.0, 0.35)
    c.shade[level] *= 1.0 + 0.045 * hgrain[level]
    log = c.mid == ID_LOG
    lgrain = atlas.noise(c, 14, 45.0, 0.5)
    c.shade[log] *= 1.0 + 0.030 * lgrain[log] + 0.020 * hgrain[log]
    check = atlas.smoothstep(2.2, 3.0, atlas.noise(c, 15, 26.0, 0.3))
    c.shade[log] *= 1.0 - 0.28 * check[log]
    c.height[log] -= 0.003 * check[log]
    cast = c.mid == ID_PLINTH
    pores = atlas.noise(c, 9, 0.8)
    c.shade[cast] *= 1.0 + 0.030 * pores[cast]
    c.height[cast] += 0.0004 * pores[cast]
    weather(c)
    c.pad()
    return c


def lut(variant):
    pal = VARIANTS[variant]
    t = np.zeros((256, 3), np.float32)
    for i, col in FIXED.items():
        t[i] = col
    for i, key in ((ID_LOG, "log"), (ID_SOFFIT, "soffit"), (ID_TRIM, "trim"),
                   (ID_SLAT, "slat")):
        t[i] = pal[key]
    return t


def export(out_dir, ss=atlas.SS, variants=None):
    c = paint(ss)
    cav = atlas.cavity(c, radius_px=1.5, depth_m=0.012)
    c.weather.dust(cav, (ID_LOG,), amount=0.06)
    rough = 0.03 * atlas.noise(c, 13, 20.0)
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, ASSET)
    glass_any = atlas.coverage(c, ID_GLASS) > 0
    written = [atlas.save(atlas.orm(c, SURFACE, rough, 0.5 * cav), path + "_orm.png"),
               atlas.save(atlas.normal_map(c, flat_ids=(ID_GLASS,)), path + "_normal.png"),
               atlas.save(glazing.night_rooms(glass_any, atlas.emission(c, ID_GLASS)),
                          path + "_emission.png")]
    glass = atlas.coverage(c, ID_GLASS) >= 0.5
    for v in variants or VARIANTS:
        rgb = glazing.rooms(glass, atlas.albedo(c, lut(v), grime=0.20 * cav))
        written.append(atlas.save(rgb, "%s_albedo_%s.png" % (path, v)))
    return written


if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    if len(sys.argv) > 1 and sys.argv[1] == "export":
        for p in export(os.path.join(here, "export")):
            print(p)
    else:
        print(__doc__)
