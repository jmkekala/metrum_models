# SPDX-License-Identifier: GPL-3.0-or-later

"""Albedo, ORM, normal and emission atlas for omakotitalo_mono_pitch_box, and
the layout build.py maps into.

This describes one asset, so it lives beside build.py, which imports the
heights, opening sizes and region rects from here: the pixel layout and the
UVs are one set of numbers. Importing defines constants only (numpy alone);
painting needs scipy and Pillow and runs in system Python:

    python3 facade_atlas.py export      # writes every map into ./export

The atlas is a trim sheet, V up, in pixels:

    y    2 ..  210   WALL    plinth and upright boards, z 0 .. 3.25
    y  216 ..  358   UPPER   the storey joint's flashing and the boards over
                             it, z 3.25 up, V at 32 px/m
    y  364 ..  590   ROOF    standing-seam sheet, V at 24 px/m up the slope
                             from the rear eave
    y  596 ..  670   TIMBER  warm fine boards lining the entrance, V at 32 px/m
    y  676 ..  696   SOFFIT  boarded eave underside, V stretched over it
    y  702 ..  722   FASCIA  the rear eave's edge with its gutter (PIPE_STRIP)
    y  728 ..  748   VERGE   the other three roof edges, and the canopy's
    y  754 ..  853   DECK    decking boards, V at 36 px/m out from the wall
    y  859 .. 1020   unique  doors, windows, the heat pump, flat patches

The bands span the full width and tile in U. Boards that run up a wall change
nothing along V, which is why the bands above the ground's splash zone can run
at a lower density there.

Painting produces a material-id map, a shade multiplier, an AO map and a
height map once; each variant is those coloured by its own palette, so the
variants differ in colour alone. Relief that answers the sun (board joints,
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

ASSET = "omakotitalo_mono_pitch_box"
ATLAS = 1024
PPM = 64.0

# ------------------------------------------------------- heights, metres
Z_FLOOR = 0.30                   # plinth top and ground floor
Z_JOINT = 3.25                   # the flashing between the storeys' boards
Z_UPPER = 3.40                   # upper floor
Z_REAR = 6.10                    # the roof's underside at the rear wall
TAN = 1.0 / 6.0                  # the one slope, up toward the street
SLOPE_F = math.sqrt(1.0 + TAN * TAN)
ROOF_T = 0.32                    # the roof slab, measured upright
ROOF_RUN = 9.30                  # its plan depth, both eaves included
DECK_D = 2.75                    # terrace and its step, out from the wall
RECESS_H = 2.30                  # the entrance recess, floor to ceiling

# ------------------------------------------------ windows and doors, metres
# kind -> (width, height) of its region, frame included
UNITS = {
    "door_front": (1.625, 2.20), "door_slide": (2.40, 2.30),
    "win_a": (2.40, 2.20), "win_b": (2.40, 2.20), "win_side": (1.80, 2.10),
    "win_up": (2.00, 1.80), "win_side_up": (1.80, 1.50), "win_small": (1.20, 0.60),
}
LEAF = {"door_front": (1.00, 2.10), "door_slide": (1.10, 2.10)}
FRAME = 0.075
DOOR_AXIS = FRAME + LEAF["door_front"][0] / 2.0     # the leaf's, from the unit's left
SLIDE_AXIS = 0.625                                  # the sliding leaf's
HEAT_PUMP = (0.80, 0.60)

# ----------------------------------------------------------------- bands
WALL_Y0, WALL_H = 2.0, Z_JOINT * PPM
UP_Y0, UP_H, UP_PPM = 216.0, 142.0, 32.0
ROOF_Y0, ROOF_PPM = 364.0, 24.0
ROOF_H = ROOF_RUN * SLOPE_F * ROOF_PPM
TIM_Y0, TIM_H, TIM_PPM = 596.0, 74.0, 32.0
SOF_Y0, SOF_H = 676.0, 20.0
FASC_Y0, FASC_H = 702.0, ROOF_T * PPM
GUTTER = (6.0, 15.0)             # its rows, from the band's foot
PIPE_STRIP = (FASC_Y0 + GUTTER[0] + 2.2, FASC_Y0 + GUTTER[1] - 2.2)
VERGE_Y0, VERGE_H = 728.0, ROOF_T * PPM
DECK_Y0, DECK_PPM = 754.0, 36.0
DECK_H = DECK_D * DECK_PPM
UNI = 859.0

BOARD_PX = ATLAS / 110.0         # 0.1455 m, a whole number round the atlas
SLAT_PX = ATLAS / 170.0          # the lining's, 0.094 m
SEAM_PX = 32.0                   # a seam every 0.5 m

ITEM_ORIGIN = {
    "door_front": (4.0, UNI), "door_slide": (116.0, UNI), "win_a": (278.0, UNI),
    "win_b": (440.0, UNI), "win_side": (602.0, UNI), "win_up": (726.0, UNI),
    "win_side_up": (862.0, UNI), "win_small": (726.0, UNI + 121.0),
}
PUMP = (862.0, UNI + 105.0, HEAT_PUMP[0] * PPM, HEAT_PUMP[1] * PPM)
PATCHES = {n: (924.0 + 16.0 * (i % 6), UNI + 107.0 + 18.0 * (i // 6), 8.0, 8.0)
           for i, n in enumerate(("blank", "reveal", "sill", "cap", "soot", "steel", "tread",
                                  "frame", "vent", "slat", "pump", "deck"))}


def item_size_px(kind):
    w, h = UNITS[kind]
    return w * PPM, h * PPM


# ---------------------------------------------------------- material ids
(ID_BLANK, ID_PLINTH, ID_BOARD, ID_ROOF, ID_SLAT, ID_SOFFIT, ID_EDGE, ID_METAL, ID_DECK,
 ID_FRAME, ID_GLASS, ID_DOOR, ID_HANDLE, ID_STEEL, ID_PUMP) = range(15)
SURFACE = {
    ID_BLANK: (0.95, 0.0), ID_PLINTH: (0.88, 0.0), ID_BOARD: (0.62, 0.0),
    ID_ROOF: (0.40, 0.0), ID_SLAT: (0.58, 0.0), ID_SOFFIT: (0.66, 0.0),
    ID_EDGE: (0.42, 0.0), ID_METAL: (0.40, 0.0), ID_DECK: (0.80, 0.0),
    ID_FRAME: (0.42, 0.0), ID_GLASS: (glazing.ROUGHNESS, 0.0), ID_DOOR: (0.40, 0.0),
    ID_HANDLE: (0.32, 0.80), ID_STEEL: (0.36, 0.75), ID_PUMP: (0.50, 0.0),
}

# -------------------------------------------------------------- palettes
VARIANTS = {
    # black-stained boards; every dark tone stays lighter than the glass
    "black": {"board": (77, 76, 76), "soffit": (82, 81, 81), "door": (78, 78, 79),
              "slat": (176, 132, 90)},
    # white boards under the same dark roof and frames
    "white": {"board": (219, 218, 212), "soffit": (206, 205, 200), "door": (80, 80, 81),
              "slat": (178, 136, 94)},
    # warm grey boards
    "warm_grey": {"board": (150, 142, 131), "soffit": (140, 133, 123), "door": (80, 80, 80),
                  "slat": (174, 130, 87)},
    # muted petrol blue boards, the door in the same colour
    "petrol_blue": {"board": (81, 98, 104), "soffit": (82, 97, 102), "door": (77, 93, 99),
                    "slat": (177, 134, 92)},
}
DEFAULT_VARIANT = "black"
FIXED = {ID_GLASS: glazing.BASE, ID_PLINTH: (150, 149, 145), ID_BLANK: (52, 52, 52),
         ID_HANDLE: (168, 166, 160), ID_ROOF: (84, 86, 88), ID_EDGE: (78, 79, 80),
         ID_METAL: (75, 76, 77), ID_FRAME: (80, 80, 81), ID_DECK: (156, 143, 126),
         ID_STEEL: (158, 160, 160), ID_PUMP: (182, 182, 178)}

BAND_IDS = {
    "WALL": ((0, 212), {ID_PLINTH, ID_BOARD}),
    "UPPER": ((214, 360), {ID_BOARD}),
    "ROOF": ((362, 592), {ID_ROOF}),
    "TIMBER": ((594, 672), {ID_SLAT}),
    "SOFFIT": ((674, 698), {ID_SOFFIT}),
    "FASCIA": ((700, 725), {ID_EDGE, ID_METAL}),
    "VERGE": ((726, 751), {ID_EDGE}),
    "DECK": ((752, 855), {ID_DECK}),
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
    y0 = WALL_Y0
    yp, top = y0 + m(Z_FLOOR), y0 + WALL_H
    boards(c, yp, top + 2, ID_BOARD, BOARD_PX, 31, 0.13)
    c.paint(0, ATLAS, y0 - 2, yp, ID_PLINTH, 1.0, 1.0, height=0.0)
    sy, sx, Y, _ = c.field(0, ATLAS, 0, yp)
    z = np.clip((Y - y0) / PPM / 0.20, 0.0, 1.0)
    c.shade[sy, sx] *= 0.88 + 0.12 * z ** 0.7
    c.ao[sy, sx] = np.minimum(c.ao[sy, sx], 0.86 + 0.14 * z)
    c.mul(0, ATLAS, yp - 1.5, yp, 0.74, ao=0.74)         # under the boards' feet
    c.lift(0, ATLAS, yp, top + 2, 0.020)
    c.mul(0, ATLAS, top - 1.5, top + 2, 0.72, ao=0.72)   # under the storey joint


def paint_upper(c):
    """The boards over the storey joint; at their foot its folded flashing,
    0.06 m of sheet in the boards' own colour."""
    y0, h = UP_Y0, UP_H
    boards(c, y0 - 2, y0 + h + 2, ID_BOARD, BOARD_PX, 47, 0.13)
    c.paint(0, ATLAS, y0 - 2, y0 + 1.6, ID_BOARD, 1.10, 1.0, height=0.012)
    c.mul(0, ATLAS, y0 + 1.6, y0 + 2.4, 0.74, ao=0.76)


def paint_roof(c):
    """Standing-seam sheet: a seam every 0.5 m up the slope, the drip fold at
    the eave and the flashing over the high edge."""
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
    c.paint(0, ATLAS, y0 - 2, y0 + 1.2, None, 0.86, 0.9)
    r0 = y0 + h - 0.18 * ROOF_PPM
    c.paint(0, ATLAS, r0, y0 + h + 2, ID_ROOF, 1.05, 1.0, height=0.012)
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
    """The rear eave: a plain board, the half-round gutter on it and the
    sheet's drip over the gutter."""
    y0, h = FASC_Y0, FASC_H
    top = y0 + h
    c.paint(0, ATLAS, y0 - 2, top + 2, ID_EDGE, 1.0, 1.0, height=0.0)
    c.paint(0, ATLAS, y0 - 2, y0 + 1, ID_EDGE, 0.84, 0.85)
    g0, g1 = y0 + GUTTER[0], y0 + GUTTER[1]
    c.mul(0, ATLAS, g0 - 2, g0, 0.76, ao=0.78)
    c.paint(0, ATLAS, g0, g1, ID_METAL, 1.0, 1.0)
    sy, sx, Y, X = c.field(0, ATLAS, g0, g1)
    u = 2.0 * (Y - g0) / (g1 - g0) - 1.0
    c.height[sy, sx] = 0.070 * np.sqrt(np.clip(1.0 - u * u, 0.0, 1.0))
    hang = (X % 64.0) < 2.0
    c.shade[sy, sx] = np.where(hang, 0.80, 1.0)
    c.mul(0, ATLAS, g1, g1 + 1.5, 0.62, ao=0.64)
    c.paint(0, ATLAS, top - 3, top + 2, ID_EDGE, 1.04, 1.0, height=0.030)
    c.mul(0, ATLAS, top - 3, top - 2.25, 0.84)


def paint_verge(c):
    """The high edge and the two sides: a flat board under a folded sheet
    edge, its lengths lapped every 2 m."""
    y0, h = VERGE_Y0, VERGE_H
    top = y0 + h
    c.paint(0, ATLAS, y0 - 2, top + 2, ID_EDGE, 1.0, 1.0, height=0.0)
    c.paint(0, ATLAS, y0 - 2, y0 + 1, ID_EDGE, 0.82, 0.84)
    k = top - 7.0
    c.mul(0, ATLAS, k - 1.25, k, 0.68, ao=0.70)
    c.paint(0, ATLAS, k, top + 2, ID_EDGE, 1.05, 1.0, height=0.026)
    sy, sx, _, X = c.field(0, ATLAS, y0 - 2, top + 2)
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
    WALL's V is height from the ground on every wall and the roof's runs up
    from its one eave; TIMBER, DECK and the edges carry noise alone."""
    w = weathering.Weather(c, clean=(ID_GLASS,), steel=(ID_METAL, ID_ROOF, ID_EDGE, ID_STEEL))
    w.grime(0.020)
    w.fade((ID_BOARD, ID_SLAT, ID_SOFFIT), amount=0.05, base=0.01)
    w.wash((ID_BOARD, ID_SLAT))
    yp = WALL_Y0 + m(Z_FLOOR)
    w.plinth(0, ATLAS, WALL_Y0, yp, (ID_PLINTH,))
    w.splash(0, ATLAS, yp, WALL_Y0 + m(1.0), (ID_BOARD,), amount=0.07, specks=0.05)
    w.add("D", 0, ATLAS, ROOF_Y0 - 2, ROOF_Y0 + ROOF_H + 2, lambda Y, X, nz: 0.08
          * atlas.smoothstep(0.0, 1.5, nz("long")) + 0.08 * np.exp(-(Y - ROOF_Y0) / 8.0),
          (ID_ROOF,))
    w.add("D", 0, ATLAS, DECK_Y0 - 2, DECK_Y0 + DECK_H + 2,
          lambda Y, X, nz: 0.05 + 0.10 * nz("blotch"), (ID_DECK,))
    x, y, _w, _h = PATCHES["tread"]
    w.add("D", x - 2, x + 10, y - 2, y + 10, 0.10)
    return w


def paint(ss=atlas.SS):
    """Paint once: ids, shade, AO and height. Colour comes later, per variant."""
    check_regions()
    c = atlas.Canvas(ATLAS, ss, PPM)
    for fn in (paint_wall, paint_upper, paint_roof, paint_timber, paint_soffit, paint_fascia,
               paint_verge, paint_deck, paint_door_front, paint_door_slide, paint_pump):
        fn(c)
    for kind in UNITS:
        if kind.startswith("win"):
            paint_window(c, kind)
    atlas.paint_patches(c, PATCHES, {
        "blank": (ID_BLANK, 1.0, 0.5), "reveal": (ID_BOARD, 0.92, 0.82),
        "sill": (ID_METAL, 1.05, 0.95), "cap": (ID_EDGE, 1.05, 1.0),
        "soot": (ID_BLANK, 0.45, 0.35), "steel": (ID_STEEL, 1.0, 1.0),
        "tread": (ID_PLINTH, 1.0, 0.92), "frame": (ID_FRAME, 1.0, 1.0),
        "vent": (ID_METAL, 1.0, 1.0), "slat": (ID_SLAT, 0.96, 0.85),
        "pump": (ID_PUMP, 1.0, 1.0), "deck": (ID_DECK, 0.80, 0.85)})
    c.check_bands(BAND_IDS)

    c.shade *= 1.0 + 0.020 * atlas.noise(c, 3, 40.0) + 0.012 * atlas.noise(c, 4, 8.0)
    upright = np.isin(c.mid, (ID_BOARD, ID_SLAT))
    grain = atlas.noise(c, 10, 0.35, 40.0)
    c.shade[upright] *= 1.0 + 0.045 * grain[upright]
    c.height[upright] += 0.0003 * grain[upright]
    level = np.isin(c.mid, (ID_DECK, ID_SOFFIT))
    hgrain = atlas.noise(c, 12, 60.0, 0.35)
    c.shade[level] *= 1.0 + 0.045 * hgrain[level]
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
    for i, key in ((ID_BOARD, "board"), (ID_SOFFIT, "soffit"), (ID_DOOR, "door"),
                   (ID_SLAT, "slat")):
        t[i] = pal[key]
    return t


def export(out_dir, ss=atlas.SS, variants=None):
    c = paint(ss)
    cav = atlas.cavity(c, radius_px=1.5, depth_m=0.012)
    c.weather.dust(cav, (ID_BOARD,), amount=0.06)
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
