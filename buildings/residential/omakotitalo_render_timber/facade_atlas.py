# SPDX-License-Identifier: GPL-3.0-or-later

"""Albedo, ORM, normal and emission atlas for omakotitalo_render_timber, and
the layout build.py maps into.

This describes one asset, so it lives beside build.py, which imports the
heights, opening sizes and region rects from here: the pixel layout and the
UVs are one set of numbers. Importing defines constants only (numpy alone);
painting needs scipy and Pillow and runs in system Python:

    python3 facade_atlas.py export      # writes every map into ./export

The atlas is a trim sheet, V up, in pixels:

    y    2 ..  104   TIMBER  heat-treated boards laid level: U is height on
                             the wall, V runs along the boards at 12 px/m
    y  110 ..  189   DECK    decking boards, V at 36 px/m out from the wall
    y  196 ..  388   WALL    plinth and render, z 0 .. 3.0
    y  394 ..  549   UPPER   render over that, V at 32 px/m
    y  556 ..  570   SOFFIT  boarded underside of eaves and verges
    y  580 ..  716   ROOF    standing-seam sheet, V at 28 px/m up from the eave
    y  722 ..  740   FASCIA  the eave's edge with its gutter (PIPE_STRIP)
    y  746 ..  764   VERGE   the gables' roof edge, and the terrace roof's
    y  770 .. 1020   unique  doors, windows, the stack, flat patches

The bands span the full width and tile in U. The gutter's rows stand among
the other dark metal bands, far from the timber, so that no colour reaches
the pipes and ladders in the coarse mips.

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

ASSET = "omakotitalo_render_timber"
ATLAS = 1024
PPM = 64.0

# ------------------------------------------------------- heights, metres
Z_FLOOR = 0.30                   # plinth top and ground floor
Z_JOINT = 3.00                   # where the wall's two bands meet; nothing shows
Z_UPPER = 3.40                   # upper floor
Z_EAVE = 6.10                    # the roof's underside at the eave walls
TAN = 0.40                       # 1:2.5
SLOPE_F = math.sqrt(1.0 + TAN * TAN)
ROOF_T = 0.28                    # the roof slab, measured upright
ROOF_RUN = 4.50                  # one slope's plan width, eave included
DECK_D = 2.20                    # terrace and its step, out from the wall

# ------------------------------------------------ windows and doors, metres
# kind -> (width, height) of its region, frame included
UNITS = {
    "win_street": (2.40, 2.10), "side_a": (0.90, 2.10), "side_b": (0.90, 2.10),
    "door_front": (1.70, 2.20), "door_slide": (3.00, 2.25), "win_rear": (1.80, 2.25),
    "up_street": (2.40, 1.50), "up_rear": (2.40, 1.50),
    "up_side_a": (0.90, 1.50), "up_side_b": (0.90, 1.50),
}
LEAF = {"door_front": (1.00, 2.10), "door_slide": (1.40, 2.10)}
FRAME = 0.075
DOOR_AXIS = FRAME + LEAF["door_front"][0] / 2.0     # the leaf's, from the unit's left
SLIDE_AXIS = FRAME + LEAF["door_slide"][0] / 2.0    # the sliding leaf's
STACK_W = 0.56                   # the cased stack, square

# ----------------------------------------------------------------- bands
TIM_Y0, TIM_PPM, TIM_L = 2.0, 12.0, 8.50
TIM_H = TIM_L * TIM_PPM
DECK_Y0, DECK_PPM = 110.0, 36.0
DECK_H = DECK_D * DECK_PPM
WALL_Y0, WALL_H = 196.0, Z_JOINT * PPM
UP_Y0, UP_H, UP_PPM = 394.0, 155.0, 32.0
SOF_Y0, SOF_H = 556.0, 14.0
ROOF_Y0, ROOF_PPM = 580.0, 28.0
ROOF_H = ROOF_RUN * SLOPE_F * ROOF_PPM
FASC_Y0, FASC_H = 722.0, ROOF_T * PPM
GUTTER = (5.0, 14.0)             # its rows, from the band's foot
PIPE_STRIP = (FASC_Y0 + GUTTER[0] + 2.2, FASC_Y0 + GUTTER[1] - 2.2)
VERGE_Y0, VERGE_H = 746.0, ROOF_T * PPM
UNI_A, UNI_B = 770.0, 920.0

BOARD_PX = ATLAS / 128.0         # the timber's boards, 0.125 m
SEAM_PX = 32.0                   # a seam every 0.5 m


def item_size_px(kind):
    w, h = UNITS[kind]
    return w * PPM, h * PPM


ITEM_ORIGIN = {}
for _y, _row in ((UNI_A, ("win_street", "side_a", "side_b", "door_front", "door_slide",
                          "win_rear")),
                 (UNI_B, ("up_street", "up_rear", "up_side_a", "up_side_b"))):
    _x = 4.0
    for _k in _row:
        ITEM_ORIGIN[_k] = (_x, _y)
        _x += math.ceil(item_size_px(_k)[0]) + 5.0
# two of the stack's faces side by side, anchored at its top
STACK = (728.0, UNI_A, 2.0 * STACK_W * PPM, 84.0)
PATCHES = {n: (812.0 + 16.0 * (i % 6), UNI_A + 2.0 + 18.0 * (i // 6), 8.0, 8.0)
           for i, n in enumerate(("blank", "reveal", "sill", "cap", "soot", "tread", "frame",
                                  "vent", "timber", "deck"))}

# ---------------------------------------------------------- material ids
(ID_BLANK, ID_PLINTH, ID_RENDER, ID_ROOF, ID_TIMBER, ID_SOFFIT, ID_EDGE, ID_METAL, ID_DECK,
 ID_FRAME, ID_GLASS, ID_DOOR, ID_HANDLE) = range(13)
SURFACE = {
    ID_BLANK: (0.95, 0.0), ID_PLINTH: (0.88, 0.0), ID_RENDER: (0.90, 0.0),
    ID_ROOF: (0.42, 0.0), ID_TIMBER: (0.62, 0.0), ID_SOFFIT: (0.62, 0.0),
    ID_EDGE: (0.42, 0.0), ID_METAL: (0.40, 0.0), ID_DECK: (0.80, 0.0),
    ID_FRAME: (0.42, 0.0), ID_GLASS: (glazing.ROUGHNESS, 0.0), ID_DOOR: (0.44, 0.0),
    ID_HANDLE: (0.32, 0.80),
}

# -------------------------------------------------------------- palettes
VARIANTS = {
    "white": {"render": (221, 219, 212), "timber": (138, 104, 78)},
    "light_grey": {"render": (180, 181, 178), "timber": (138, 104, 78)},
    "sand": {"render": (203, 188, 160), "timber": (132, 97, 71)},
    "white_dark_timber": {"render": (221, 220, 215), "timber": (88, 72, 61)},
}
DEFAULT_VARIANT = "white"
FIXED = {ID_GLASS: glazing.BASE, ID_PLINTH: (146, 145, 141), ID_BLANK: (52, 52, 52),
         ID_HANDLE: (168, 166, 160), ID_ROOF: (82, 84, 86), ID_EDGE: (78, 79, 80),
         ID_METAL: (76, 77, 78), ID_FRAME: (80, 80, 81), ID_DECK: (150, 137, 120),
         ID_SOFFIT: (86, 86, 86), ID_DOOR: (80, 80, 80)}

BAND_IDS = {
    "TIMBER": ((0, 107), {ID_TIMBER}),
    "DECK": ((108, 192), {ID_DECK}),
    "WALL": ((194, 391), {ID_PLINTH, ID_RENDER}),
    "UPPER": ((392, 552), {ID_RENDER}),
    "SOFFIT": ((554, 573), {ID_SOFFIT}),
    "ROOF": ((575, 719), {ID_ROOF}),
    "FASCIA": ((720, 743), {ID_EDGE, ID_METAL}),
    "VERGE": ((744, 767), {ID_EDGE}),
}


def m(v):
    return v * PPM


# ================================================================= bands
def paint_timber(c):
    """Level boards with a shadow gap: a board every BOARD_PX of U, which is
    height on the wall. Along V, the board's length, only the tone changes,
    where one length ends and the next begins."""
    y0, y1 = TIM_Y0 - 2, TIM_Y0 + TIM_H + 2
    c.paint(0, ATLAS, y0, y1, ID_TIMBER, 1.0, 1.0, height=0.0)
    sy, sx, Y, X = c.field(0, ATLAS, y0, y1)
    b = np.floor(X / BOARD_PX).astype(np.int64)
    d = X - b * BOARD_PX
    length = 44.0                                       # 3.7 m
    q = np.floor((Y + length * atlas.hash_unit(b, 3)) / length).astype(np.int64)
    lit = np.clip(np.minimum(d, BOARD_PX - d) / 1.1, 0.0, 1.0)
    c.shade[sy, sx] = (0.88 + 0.24 * atlas.hash_unit(b, q, 11)) * (0.55 + 0.45 * lit)
    c.ao[sy, sx] = 0.66 + 0.34 * lit
    c.height[sy, sx] = -0.012 * (1.0 - lit)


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


def paint_wall(c):
    """Smooth-floated render from the plinth up, in two bands that meet
    without a mark. It stands a little proud of the plinth, on a drip bead."""
    y0 = WALL_Y0
    yp, top = y0 + m(Z_FLOOR), y0 + WALL_H
    c.paint(0, ATLAS, yp, top + 3, ID_RENDER, 1.0, 1.0, height=0.020)
    c.paint(0, ATLAS, y0 - 3, yp, ID_PLINTH, 1.0, 1.0, height=0.0)
    sy, sx, Y, _ = c.field(0, ATLAS, y0 - 3, yp)
    z = np.clip((Y - y0) / PPM / 0.20, 0.0, 1.0)
    c.shade[sy, sx] *= 0.88 + 0.12 * z ** 0.7
    c.ao[sy, sx] = np.minimum(c.ao[sy, sx], 0.86 + 0.14 * z)
    c.mul(0, ATLAS, yp - 1.5, yp, 0.70, ao=0.72)
    c.mul(0, ATLAS, yp, yp + 1.0, 0.86, ao=0.95)
    c.paint(0, ATLAS, UP_Y0 - 3, UP_Y0 + UP_H + 3, ID_RENDER, 1.0, 1.0, height=0.020)


def paint_soffit(c):
    """Boards along the edge, V 0 at the wall, 1 at the fascia."""
    y0, h = SOF_Y0, SOF_H
    sy, sx, Y, _ = c.field(0, ATLAS, y0 - 2, y0 + h + 3)
    c.paint(0, ATLAS, y0 - 2, y0 + h + 3, ID_SOFFIT, 0.92, 0.80, height=0.0)
    v = np.clip((Y - y0) / h, 0.0, 1.0)
    joint = ((Y - y0) % (h / 3.0)) < 0.8
    c.shade[sy, sx] = np.where(joint, 0.76, 0.98) * (0.86 + 0.14 * v)
    c.ao[sy, sx] = np.where(joint, 0.62, 0.70 + 0.24 * v)
    c.height[sy, sx] = np.where(joint, -0.006, 0.0)


def paint_roof(c):
    """Standing-seam sheet: a seam every 0.5 m up the slope, the drip fold at
    the eave and the ridge flashing."""
    y0, h = ROOF_Y0, ROOF_H
    c.paint(0, ATLAS, y0 - 5, y0 + h + 3, ID_ROOF, 1.0, 1.0, height=0.0)
    sy, sx, _, X = c.field(0, ATLAS, y0 - 5, y0 + h + 3)
    b = np.floor(X / SEAM_PX).astype(np.int64)
    u = X - b * SEAM_PX
    tone = 0.96 + 0.08 * atlas.hash_unit(b, 23)
    seam = u < 2.2
    c.shade[sy, sx] = tone * np.where(seam, 1.10, np.where((u < 4.0) | (u > SEAM_PX - 1.5),
                                                           0.76, 1.0))
    c.ao[sy, sx] = np.where(seam, 1.0, np.where(u < 4.0, 0.80, 1.0))
    c.height[sy, sx] = np.where(seam, 0.030 * np.clip(np.minimum(u, 2.2 - u) / 0.6, 0, 1),
                                0.002 * np.sin(np.pi * np.clip(u / SEAM_PX, 0, 1)))
    c.paint(0, ATLAS, y0 - 5, y0 + 1.2, None, 0.86, 0.9)
    r0 = y0 + h - 0.16 * ROOF_PPM
    c.paint(0, ATLAS, r0, y0 + h + 3, ID_ROOF, 1.04, 1.0, height=0.012)
    c.mul(0, ATLAS, r0 - 0.9, r0, 0.72, ao=0.74)


def paint_fascia(c):
    """The eave: a plain board, the half-round gutter on it and the sheet's
    drip over the gutter."""
    y0, h = FASC_Y0, FASC_H
    top = y0 + h
    c.paint(0, ATLAS, y0 - 2, top + 3, ID_EDGE, 1.0, 1.0, height=0.0)
    c.paint(0, ATLAS, y0 - 2, y0 + 1, ID_EDGE, 0.84, 0.85)
    g0, g1 = y0 + GUTTER[0], y0 + GUTTER[1]
    c.mul(0, ATLAS, g0 - 2, g0, 0.76, ao=0.78)
    c.paint(0, ATLAS, g0, g1, ID_METAL, 1.0, 1.0)
    sy, sx, Y, X = c.field(0, ATLAS, g0, g1)
    u = 2.0 * (Y - g0) / (g1 - g0) - 1.0
    c.height[sy, sx] = 0.070 * np.sqrt(np.clip(1.0 - u * u, 0.0, 1.0))
    c.shade[sy, sx] = np.where((X % 64.0) < 2.0, 0.80, 1.0)
    c.mul(0, ATLAS, g1, g1 + 1.2, 0.66, ao=0.68)
    c.paint(0, ATLAS, top - 2.5, top + 3, ID_EDGE, 1.04, 1.0, height=0.030)
    c.mul(0, ATLAS, top - 2.5, top - 1.75, 0.84)


def paint_verge(c):
    """A gable's edge: a flat board under a folded sheet edge, its lengths
    lapped every 2 m."""
    y0, h = VERGE_Y0, VERGE_H
    top = y0 + h
    c.paint(0, ATLAS, y0 - 2, top + 3, ID_EDGE, 1.0, 1.0, height=0.0)
    c.paint(0, ATLAS, y0 - 2, y0 + 1, ID_EDGE, 0.82, 0.84)
    k = top - 6.0
    c.mul(0, ATLAS, k - 1.25, k, 0.68, ao=0.70)
    c.paint(0, ATLAS, k, top + 3, ID_EDGE, 1.05, 1.0, height=0.026)
    sy, sx, _, X = c.field(0, ATLAS, y0 - 2, top + 3)
    c.shade[sy, sx] *= np.where((X % 128.0) < 1.0, 0.78, 1.0)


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
    """A flat dark leaf with level grooves and a long bar handle, and a
    full-height side light on its right."""
    x0, y0 = ITEM_ORIGIN["door_front"]
    w, h = item_size_px("door_front")
    x1, y1, f = x0 + w, y0 + h, m(FRAME)
    lw, lh = LEAF["door_front"]
    casing(c, x0, x1, y0, y1)
    a, b, t = x0 + f, x0 + f + m(lw), y0 + m(lh)
    c.paint(a, b, y0 - 2, t, ID_DOOR, 1.0, 1.0, height=0.008)
    for zz in (0.52, 1.05, 1.58):
        c.paint(a + 1.5, b - 1.5, y0 + m(zz), y0 + m(zz) + 1, None, 0.70, 0.8, height=0.0)
    for e, g in ((a, a + 0.75), (b - 0.75, b)):
        c.mul(e, g, y0, t, 0.66, ao=0.76)
    c.mul(a, b, t - 1, t, 0.66, ao=0.75)
    hx = b - m(0.09)
    c.paint(hx - 1.1, hx + 1.1, y0 + m(0.60), y0 + m(1.60), ID_HANDLE, 1.0, height=0.045)
    c.mul(hx + 1.1, hx + 2.1, y0 + m(0.58), y0 + m(1.59), 0.74, ao=0.85)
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


def paint_stack(c):
    """The stack's sheet casing, two faces: folded corners, two level joints
    and the flange under its mouth."""
    x, y, w, h = STACK
    top = y + h
    c.paint(x - 2, x + w + 2, y - 2, top + 2, ID_METAL, 1.04, 1.0, height=0.0)
    for k in range(3):
        cx = x + w * k / 2.0
        c.mul(cx - 0.75, cx + 0.75, y, top, 0.86, ao=0.9)
    for yy in (top - m(0.62), top - m(1.18)):
        c.paint(x - 2, x + w + 2, yy, yy + 1.5, None, 1.10, 1.0, height=0.010)
        c.mul(x - 2, x + w + 2, yy - 1.0, yy, 0.72, ao=0.8)
    c.paint(x - 2, x + w + 2, top - 5.0, top + 2, None, 1.08, 1.0, height=0.020)
    c.mul(x - 2, x + w + 2, top - 6.0, top - 5.0, 0.70, ao=0.76)


# ================================================================ sheet
def check_regions():
    rects = {k: ITEM_ORIGIN[k] + item_size_px(k) for k in UNITS}
    rects["stack"] = STACK
    rects.update(PATCHES)
    bad = atlas.region_problems(rects, ATLAS, bands_top=VERGE_Y0 + VERGE_H)
    if bad:
        raise ValueError("atlas layout: " + "; ".join(bad))


def weather(c):
    """Where the weather goes, lightly: a well-kept house a few years old.
    WALL's V is height from the ground on every wall and the roof's runs up
    from its eaves; the other bands carry noise alone."""
    w = weathering.Weather(c, clean=(ID_GLASS,), steel=(ID_METAL, ID_ROOF, ID_EDGE))
    w.grime(0.018)
    w.fade((ID_TIMBER, ID_SOFFIT), amount=0.07, base=0.01)
    w.wash((ID_TIMBER,))
    yp = WALL_Y0 + m(Z_FLOOR)
    w.plinth(0, ATLAS, WALL_Y0, yp, (ID_PLINTH,))
    w.splash(0, ATLAS, yp, WALL_Y0 + m(0.9), (ID_RENDER,), amount=0.06, specks=0.03)
    w.add("D", 0, ATLAS, ROOF_Y0 - 5, ROOF_Y0 + ROOF_H + 3, lambda Y, X, nz: 0.07
          * atlas.smoothstep(0.0, 1.5, nz("long")) + 0.07 * np.exp(
              -np.clip(Y - ROOF_Y0, 0.0, None) / 8.0), (ID_ROOF,))
    w.add("D", 0, ATLAS, DECK_Y0 - 2, DECK_Y0 + DECK_H + 2,
          lambda Y, X, nz: 0.05 + 0.10 * nz("blotch"), (ID_DECK,))
    x, y, _w, _h = PATCHES["tread"]
    w.add("D", x - 2, x + 10, y - 2, y + 10, 0.10)
    return w


def paint(ss=atlas.SS):
    """Paint once: ids, shade, AO and height. Colour comes later, per variant."""
    check_regions()
    c = atlas.Canvas(ATLAS, ss, PPM)
    for fn in (paint_timber, paint_deck, paint_wall, paint_soffit, paint_roof, paint_fascia,
               paint_verge, paint_door_front, paint_door_slide, paint_stack):
        fn(c)
    for kind in UNITS:
        if not kind.startswith("door"):
            paint_window(c, kind)
    atlas.paint_patches(c, PATCHES, {
        "blank": (ID_BLANK, 1.0, 0.5), "reveal": (ID_RENDER, 0.94, 0.85),
        "sill": (ID_METAL, 1.05, 0.95), "cap": (ID_EDGE, 1.05, 1.0),
        "soot": (ID_BLANK, 0.45, 0.35), "tread": (ID_PLINTH, 1.0, 0.92),
        "frame": (ID_FRAME, 1.0, 1.0), "vent": (ID_METAL, 1.0, 1.0),
        "timber": (ID_TIMBER, 0.86, 0.80), "deck": (ID_DECK, 0.80, 0.85)})
    c.check_bands(BAND_IDS)

    c.shade *= 1.0 + 0.014 * atlas.noise(c, 3, 40.0) + 0.010 * atlas.noise(c, 4, 8.0)
    # the timber's grain runs along V, the deck's and the soffit's along U
    for mid, k, n in ((ID_TIMBER, 0.055, atlas.noise(c, 10, 0.35, 14.0)),
                      (ID_DECK, 0.045, atlas.noise(c, 12, 60.0, 0.35)),
                      (ID_SOFFIT, 0.040, atlas.noise(c, 12, 60.0, 0.35))):
        wood = c.mid == mid
        c.shade[wood] *= 1.0 + k * n[wood]
        c.height[wood] += 0.0003 * n[wood]
    pores = atlas.noise(c, 9, 0.8)
    fine = atlas.noise(c, 14, 0.7) + 0.6 * atlas.noise(c, 15, 2.2)
    half = c.sl(0, ATLAS, UP_Y0 - 3, UP_Y0 + UP_H + 3)      # UPPER's V, at half density
    fine[half] = (atlas.noise(c, 14, 0.7, 0.35) + 0.6 * atlas.noise(c, 15, 2.2, 1.1))[half]
    for mid, k, dh, n in ((ID_PLINTH, 0.030, 0.0004, pores), (ID_RENDER, 0.012, 0.0004, fine)):
        cast = c.mid == mid
        c.shade[cast] *= 1.0 + k * n[cast]
        c.height[cast] += dh * n[cast]
    weather(c)
    c.pad()
    return c


def lut(variant):
    t = np.zeros((256, 3), np.float32)
    for i, col in FIXED.items():
        t[i] = col
    for i, key in ((ID_RENDER, "render"), (ID_TIMBER, "timber")):
        t[i] = VARIANTS[variant][key]
    return t


def export(out_dir, ss=atlas.SS, variants=None):
    c = paint(ss)
    cav = atlas.cavity(c, radius_px=1.5, depth_m=0.012)
    c.weather.dust(cav, (ID_RENDER,), amount=0.05)
    rough = 0.03 * atlas.noise(c, 13, 20.0)
    rough[c.mid == ID_ROOF] *= 0.25     # more shows as stains in the sheet's sheen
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
