# SPDX-License-Identifier: GPL-3.0-or-later

"""Albedo, ORM, normal and emission atlas for omakotitalo_flat_roof, and the
layout build.py maps into.

This describes one asset, so it lives beside build.py, which imports the
heights, opening sizes and region rects from here: the pixel layout and the
UVs are one set of numbers. Importing defines constants only (numpy alone);
painting needs scipy and Pillow and runs in system Python:

    python3 facade_atlas.py export      # writes every map into ./export

The atlas is a trim sheet, V up, in pixels:

    y    2 ..  404   WALL    concrete plinth and facing brick, z 0 .. 6.28
    y  410 ..  490   TIMBER  stained vertical boards, V at 32 px/m from each
                             panel's own foot; soffits and decks too
    y  496 ..  628   ROOF    felt in 1 m strips, V at 32 px/m, the roof's
                             edge at the band's head
    y  634 ..  666   FASCIA  the roof edge: three boards under a sheet capping
    y  672 ..  694   SOFFIT  boarded eave underside, V stretched over it
    y  700 ..  764   RAIL    the balcony's horizontal boards and their gaps
    y  770 ..  780   METAL   sheet metal, rounded across V (PIPE_STRIP)
    y  786 ..  862   PAVE    0.5 m concrete slabs, V at 40 px/m
    y  868 .. 1008   unique  doors, windows, chimney, flat patches

The bands span the full width and tile in U. A window's region is its frame
and one undivided pane; the timber beside it is the TIMBER band, set back in
the same recess, so a row of windows and panels reads as one dark ribbon.

Painting produces a material-id map, a shade multiplier, an AO map and a
height map once; each variant is those coloured by its own palette, so the
variants differ in colour alone. Relief that answers the sun (brick faces,
boards, felt laps) is height and reaches the renderer through the normal
map; shade carries tone, wear and occlusion.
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

ASSET = "omakotitalo_flat_roof"
ATLAS = 1024
PPM = 64.0

# ------------------------------------------- heights, metres, whole courses
COURSE = brickwork.COURSE
Z_FLOOR = 4 * COURSE             # 0.3125: plinth top and ground floor
Z_UPPER = 43 * COURSE            # 3.359: the upper floor
Z_LOW = 34 * COURSE              # 2.656: the low roof's underside
Z_TOP = 79 * COURSE              # 6.172: the main roof's underside
FASCIA_T = 0.50                  # both roofs' edge

# --------------------------------------------- windows and doors, metres
# kind -> (width, height) of its region, frame included
WIN_H = 17 * COURSE              # 1.328
SILL = 11 * COURSE               # 0.859 over the floor
HEAD = SILL + WIN_H              # 2.188 over the floor, doors' frames too
UNITS = {
    "door_front": (1.15, HEAD), "door_glazed": (1.05, HEAD),
    "win_a": (2.40, WIN_H), "win_b": (2.40, WIN_H), "win_c": (2.40, WIN_H),
    "win_small": (1.20, 10 * COURSE),
}
LEAF = {"door_front": (0.95, 2.10), "door_glazed": (0.90, 2.10)}
FRAME = 0.075

# ----------------------------------------------------------------- bands
WALL_Y0, WALL_H = 2.0, 402.0
TIM_Y0, TIM_H, TIM_PPM = 410.0, 80.0, 32.0
ROOF_Y0, ROOF_H, ROOF_PPM = 496.0, 132.0, 32.0
FASC_Y0, FASC_H = 634.0, 32.0
CAP_PX = 6.0                     # the sheet capping at the fascia's head
SOF_Y0, SOF_H = 672.0, 22.0
RAIL_Y0, RAIL_H = 700.0, 64.0
METAL_Y0, METAL_H = 770.0, 10.0
PIPE_STRIP = (METAL_Y0 + 2.5, METAL_Y0 + METAL_H - 2.5)
PAVE_Y0, PAVE_H, PAVE_PPM = 786.0, 76.0, 40.0
UNI = 868.0

# the railing: horizontal boards, on this pitch from the band's foot
BOARDS, BOARD_H, BOARD_P = 4, 0.19, 0.25

CHIM_W, CHIM_H = 1.40, 1.40
CHIM_HEAD = 3 * COURSE           # the corbelled head courses
ITEM_ORIGIN = {
    "door_front": (4.0, UNI), "door_glazed": (84.0, UNI),
    "win_a": (158.0, UNI), "win_b": (318.0, UNI), "win_c": (478.0, UNI),
    "win_small": (158.0, UNI + 90.0),
}
CHIMNEY = (638.0, UNI, CHIM_W * PPM, CHIM_H * PPM)      # anchored at its top
PATCHES = {n: (320.0 + 16.0 * i, UNI + 92.0, 8.0, 8.0) for i, n in enumerate(
    ("blank", "head", "sill", "cap", "flue", "tread", "bark", "vent"))}


def item_size_px(kind):
    w, h = UNITS[kind]
    return w * PPM, h * PPM


# ---------------------------------------------------------- material ids
(ID_BLANK, ID_PLINTH, ID_BRICK, ID_BRICK2, ID_MORTAR, ID_TIMBER, ID_FELT, ID_FASCIA,
 ID_CAP, ID_FRAME, ID_GLASS, ID_DOOR, ID_METAL, ID_SOFFIT, ID_RAIL, ID_HANDLE,
 ID_PAVE, ID_GAP) = range(18)
SURFACE = {
    ID_BLANK: (0.95, 0.0), ID_PLINTH: (0.90, 0.0), ID_BRICK: (0.84, 0.0),
    ID_BRICK2: (0.80, 0.0), ID_MORTAR: (0.93, 0.0), ID_TIMBER: (0.68, 0.0),
    ID_FELT: (0.92, 0.0), ID_FASCIA: (0.62, 0.0), ID_CAP: (0.48, 0.0),
    ID_FRAME: (0.48, 0.0), ID_GLASS: (glazing.ROUGHNESS, 0.0), ID_DOOR: (0.46, 0.0),
    ID_METAL: (0.50, 0.0), ID_SOFFIT: (0.74, 0.0), ID_RAIL: (0.66, 0.0),
    ID_HANDLE: (0.32, 0.80), ID_PAVE: (0.90, 0.0), ID_GAP: (0.90, 0.0),
}

# -------------------------------------------------------------- palettes
VARIANTS = {
    # white-washed brick, dark brown timber and roof edge, a teak door
    "white_brick": {"brick": (220, 215, 204), "brick2": (206, 200, 188),
                    "mortar": (192, 187, 177), "timber": (84, 65, 53),
                    "fascia": (68, 53, 45), "cap": (62, 53, 48), "frame": (84, 69, 59),
                    "door": (132, 86, 54), "metal": (72, 64, 58),
                    "soffit": (146, 118, 90), "rail": (84, 65, 53)},
    # red brick under a white roof edge, dark brown timber between
    "red_brick": {"brick": (138, 78, 60), "brick2": (114, 66, 53),
                  "mortar": (140, 124, 110), "timber": (86, 64, 52),
                  "fascia": (212, 208, 198), "cap": (196, 194, 188), "frame": (84, 66, 56),
                  "door": (134, 84, 52), "metal": (92, 88, 84),
                  "soffit": (204, 200, 190), "rail": (212, 208, 198)},
    # yellow brick, mid-brown timber
    "yellow_brick": {"brick": (190, 158, 108), "brick2": (170, 138, 92),
                     "mortar": (174, 162, 142), "timber": (112, 76, 50),
                     "fascia": (88, 62, 45), "cap": (78, 59, 47), "frame": (98, 72, 54),
                     "door": (84, 96, 76), "metal": (82, 66, 54),
                     "soffit": (168, 134, 98), "rail": (112, 76, 50)},
    # dark brown brick, black-stained timber
    "brown_brick": {"brick": (98, 76, 62), "brick2": (78, 62, 53),
                    "mortar": (112, 103, 94), "timber": (68, 64, 61),
                    "fascia": (50, 48, 47), "cap": (48, 47, 47), "frame": (72, 69, 66),
                    "door": (152, 88, 44), "metal": (68, 67, 66),
                    "soffit": (142, 112, 84), "rail": (58, 55, 53)},
}
DEFAULT_VARIANT = "white_brick"
FIXED = {ID_GLASS: glazing.BASE, ID_PLINTH: (142, 140, 134), ID_BLANK: (52, 52, 52),
         ID_HANDLE: (152, 148, 140), ID_GAP: (42, 38, 35), ID_FELT: (84, 82, 80),
         ID_PAVE: (150, 147, 140)}

BAND_IDS = {
    "WALL": ((0, 406), {ID_PLINTH, ID_BRICK, ID_BRICK2, ID_MORTAR}),
    "TIMBER": ((408, 492), {ID_TIMBER}),
    "ROOF": ((494, 630), {ID_FELT}),
    "FASCIA": ((632, 668), {ID_FASCIA, ID_CAP}),
    "SOFFIT": ((670, 696), {ID_SOFFIT}),
    "RAIL": ((698, 766), {ID_RAIL, ID_GAP}),
    "METAL": ((768, 782), {ID_METAL}),
    "PAVE": ((784, 864), {ID_PAVE}),
}


def m(v):
    return v * PPM


# ================================================================= bands
def paint_wall(c):
    y0 = WALL_Y0
    yp = y0 + m(Z_FLOOR)
    # rough-faced bricks: a wider spread of tones than a smooth facing has
    brickwork.paint(c, 0, ATLAS, yp, y0 + WALL_H + 2, (ID_BRICK, ID_BRICK2, ID_MORTAR),
                    tone_courses=96, seed=71, tone=(0.88, 0.24), joint_shade=0.90,
                    arris=0.003)
    c.paint(0, ATLAS, y0 - 2, yp, ID_PLINTH, 1.0, 1.0, height=0.0)
    sy, sx, Y, _ = c.field(0, ATLAS, 0, yp)
    z = np.clip((Y - y0) / PPM / 0.22, 0.0, 1.0)
    c.shade[sy, sx] *= 0.84 + 0.16 * z ** 0.7
    c.ao[sy, sx] = np.minimum(c.ao[sy, sx], 0.84 + 0.16 * z)
    c.mul(0, ATLAS, yp - 1.5, yp + 0.5, 0.80, ao=0.78)      # the damp course's joint
    top = y0 + m(Z_TOP)
    sy, sx, Y, _ = c.field(0, ATLAS, top - m(0.20), y0 + WALL_H + 2)
    k = np.clip((top - Y) / m(0.20), 0.0, 1.0)
    c.ao[sy, sx] *= 0.80 + 0.20 * k


def paint_timber(c):
    """Vertical boards 0.125 m wide with a V groove between them; nothing
    changes along a board, so the band runs at half density in V."""
    y0, h = TIM_Y0, TIM_H
    c.paint(0, ATLAS, y0 - 2, y0 + h + 2, ID_TIMBER, 1.0, 1.0)
    sy, sx, _, X = c.field(0, ATLAS, y0 - 2, y0 + h + 2)
    p = m(0.125)
    b = np.floor(X / p).astype(np.int64)
    col = X - b * p
    tone = 0.92 + 0.18 * atlas.hash_unit(11, b)
    gap = col < 1.0
    c.shade[sy, sx] = tone * np.where(gap, 0.62, 1.0)
    c.ao[sy, sx] = np.where(gap, 0.70, 1.0)
    c.height[sy, sx] = 0.010 * np.clip(np.minimum(col, p - col) / 1.4, 0.0, 1.0)


def paint_roof(c):
    """Mineral felt: 1 m strips lapped, each lap a dark torched line, and
    end laps now and then along a strip."""
    y0, h = ROOF_Y0, ROOF_H
    c.paint(0, ATLAS, y0 - 2, y0 + h + 2, ID_FELT, 1.0, 1.0, height=0.0)
    sy, sx, Y, X = c.field(0, ATLAS, y0 - 2, y0 + h + 2)
    p = ROOF_PPM
    r = np.floor((Y - y0) / p).astype(np.int64)
    d = (Y - y0) - r * p
    u = X + 173.0 * r
    piece = np.floor(u / 512.0).astype(np.int64) % 2
    tone = 0.90 + 0.18 * atlas.hash_unit(r % 8, piece, 5)
    lap = d < 1.2
    end = (u % 512.0) < 1.6
    c.shade[sy, sx] = tone * np.where(lap | end, 0.68, 1.0)
    c.ao[sy, sx] = np.where(lap | end, 0.85, 1.0)
    c.height[sy, sx] = 0.004 * np.clip(1.0 - d / p, 0.0, 1.0)


def paint_fascia(c):
    """Three horizontal boards, the joints open and dark, under the folded
    sheet capping whose drip stands proud of them."""
    y0, h = FASC_Y0, FASC_H
    top = y0 + h
    c.paint(0, ATLAS, y0 - 2, top + 2, ID_FASCIA, 1.0, 1.0, height=0.0)
    cap = top - CAP_PX
    bp = (cap - y0) / 3.0
    for k in range(3):
        a = y0 + k * bp
        tone = (1.0, 1.05, 0.97)[k]
        c.paint(0, ATLAS, a - (2 if k == 0 else 0), a + bp, None, tone, 1.0, height=0.012)
        if k:
            c.paint(0, ATLAS, a - 0.5, a + 0.75, None, 0.58, 0.62, height=0.0)
    c.paint(0, ATLAS, y0 - 2, y0 + 1, None, 0.80, 0.82)
    c.paint(0, ATLAS, cap, top + 2, ID_CAP, 1.0, 1.0, height=0.030)
    c.paint(0, ATLAS, cap, cap + 0.75, ID_CAP, 0.80, 0.9)
    c.mul(0, ATLAS, cap - 2, cap - 1, 0.86, ao=0.84)
    c.mul(0, ATLAS, cap - 1, cap, 0.66, ao=0.70)
    sy, sx, _, X = c.field(0, ATLAS, cap, top + 2)          # its 2 m lengths
    c.shade[sy, sx] *= np.where((X % 128.0) < 1.0, 0.72, 1.0)
    sy, sx, Y, X = c.field(0, ATLAS, y0, cap)               # and the boards' butts
    k = np.clip(np.floor((Y - y0) / bp), 0, 2).astype(np.int64)
    c.shade[sy, sx] *= np.where(((X + k * 97.0) % 256.0) < 1.0, 0.70, 1.0)


def paint_soffit(c):
    """Boards along the eave, V 0 at the wall, 1 at the fascia."""
    y0, h = SOF_Y0, SOF_H
    c.paint(0, ATLAS, y0 - 2, y0 + h + 2, ID_SOFFIT, 0.92, 0.80, height=0.0)
    sy, sx, Y, _ = c.field(0, ATLAS, y0 - 2, y0 + h + 2)
    v = np.clip((Y - y0) / h, 0.0, 1.0)
    joint = ((Y - y0) % (h / 3.0)) < 1.0
    c.shade[sy, sx] = np.where(joint, 0.70, 0.94) * (0.82 + 0.18 * v)
    c.ao[sy, sx] = np.where(joint, 0.60, 0.68 + 0.24 * v)
    c.height[sy, sx] = np.where(joint, -0.006, 0.0)


def paint_rail(c):
    """The balcony's boards with dark gaps. The near tiers model the boards
    and sample them one by one; the last two take the band as a panel."""
    y0, h = RAIL_Y0, RAIL_H
    c.paint(0, ATLAS, y0 - 2, y0 + h + 2, ID_GAP, 1.0, 0.7, height=0.0)
    for k in range(BOARDS):
        a = y0 + m(k * BOARD_P)
        b = a + m(BOARD_H)
        tone = (0.97, 1.03, 0.99, 1.05)[k]
        c.paint(0, ATLAS, a, b, ID_RAIL, tone, 1.0, height=0.02)
        c.paint(0, ATLAS, a, a + 1, ID_RAIL, tone * 0.80, 0.9)
        sy, sx, _, X = c.field(0, ATLAS, a, b)
        c.shade[sy, sx] *= np.where(((X + 61.0 * k) % 256.0) < 1.0, 0.68, 1.0)
    c.paint(0, ATLAS, y0 - 2, y0, ID_RAIL, 0.8, 0.9)


def paint_metal(c):
    y0, h = METAL_Y0, METAL_H
    c.paint(0, ATLAS, y0 - 2, y0 + h + 2, ID_METAL, 1.0, 1.0, height=0.0)
    sy, sx, Y, X = c.field(0, ATLAS, y0 - 2, y0 + h + 2)
    u = np.clip(2.0 * (Y - y0) / h - 1.0, -1.0, 1.0)
    c.height[sy, sx] = 0.05 * np.sqrt(1.0 - u * u)


def paint_pave(c):
    y0, h = PAVE_Y0, PAVE_H
    c.paint(0, ATLAS, y0 - 2, y0 + h + 2, ID_PAVE, 1.0, 1.0, height=0.004)
    sy, sx, Y, X = c.field(0, ATLAS, y0 - 2, y0 + h + 2)
    pv, pu = 0.5 * PAVE_PPM, m(0.5)
    r = np.floor((Y - y0) / pv).astype(np.int64)
    q = np.floor(X / pu).astype(np.int64)
    joint = (((Y - y0) % pv) < 0.75) | ((X % pu) < 1.0)
    c.shade[sy, sx] = np.where(joint, 0.62, 0.90 + 0.18 * atlas.hash_unit(q, r + 4, 9))
    c.ao[sy, sx] = np.where(joint, 0.7, 1.0)
    c.height[sy, sx] = np.where(joint, 0.0, 0.004)


# ============================================================== openings
def glass_pane(c, x0, x1, y0, y1):
    c.paint(x0, x1, y0, y1, ID_GLASS, 1.0, 0.9, height=0.0)
    c.mul(x0, x1, y1 - 1, y1, 0.82, ao=0.8)


def joint_round(c, x0, x1, y0, y1):
    """The dark joint between a frame and the timber or brick beside it."""
    for a, b, e, f in ((x0, x0 + 1, y0, y1), (x1 - 1, x1, y0, y1), (x0, x1, y1 - 1.5, y1)):
        c.mul(a, b, e, f, 0.74, ao=0.76)


def paint_window(c, kind):
    """One undivided light: an outer frame, a slimmer sash inside it, the
    pane, and a sheet sill across the foot."""
    x0, y0 = ITEM_ORIGIN[kind]
    w, h = item_size_px(kind)
    x1, y1 = x0 + w, y0 + h
    c.paint(x0 - 2, x1 + 2, y0 - 2, y1 + 2, ID_FRAME, 1.0, 1.0, height=0.0)
    c.bevel(x0, x1, y0, y1, 0.022, 1.0)
    joint_round(c, x0, x1, y0, y1)
    f = m(FRAME)
    c.mul(x0 + 2, x1 - 2, y0 + 3, y0 + 4, 0.86, ao=0.85)
    c.mul(x0 + f - 2.5, x1 - f + 2.5, y0 + f - 2.0, y1 - f + 2.5, 0.84, ao=0.82)
    c.paint(x0 + f - 1.5, x1 - f + 1.5, y0 + f - 1.0, y1 - f + 1.5, ID_FRAME, 1.06, 1.0,
            height=0.010)
    glass_pane(c, x0 + f, x1 - f, y0 + f + 0.5, y1 - f)
    c.paint(x0 - 2, x1 + 2, y0 - 2, y0 + 2.5, ID_METAL, 1.0, 1.0, height=0.022)
    c.mul(x0 - 2, x1 + 2, y0 - 2, y0 + 0.75, 0.74, ao=0.8)


def paint_door(c, kind):
    x0, y0 = ITEM_ORIGIN[kind]
    w, h = item_size_px(kind)
    x1, y1 = x0 + w, y0 + h
    lw, lh = LEAF[kind]
    c.paint(x0 - 2, x1 + 2, y0 - 2, y1 + 2, ID_FRAME, 1.0, 1.0, height=0.0)
    c.bevel(x0, x1, y0, y1, 0.022, 1.0)
    joint_round(c, x0, x1, y0, y1)
    a, b = (x0 + x1 - m(lw)) / 2.0, (x0 + x1 + m(lw)) / 2.0
    t = y0 + m(lh)
    leaf = ID_DOOR if kind == "door_front" else ID_FRAME
    c.paint(a, b, y0 - 2, t, leaf, 1.0, 1.0, height=0.008)
    if kind == "door_front":
        # teak-veneered boards laid level, and a slot of glass on the lock
        # side running nearly the whole height
        for k, yy in enumerate(np.arange(y0 + m(0.10), t - 3, m(0.140))):
            tone = 0.94 + 0.12 * float(atlas.hash_unit(np.int64(k), 3))
            c.paint(a + 1, b - 1, yy, min(yy + m(0.140), t - 1), ID_DOOR, tone, 1.0, height=0.008)
            c.paint(a + 1, b - 1, yy, yy + 1, ID_DOOR, 0.66, 0.78, height=0.0)
        gx0, gx1 = b - m(0.33), b - m(0.17)
        gy0, gy1 = y0 + m(0.24), t - m(0.14)
        c.paint(gx0 - 2, gx1 + 2, gy0 - 2, gy1 + 2, ID_DOOR, 0.88, 0.9, height=0.018)
        glass_pane(c, gx0, gx1, gy0, gy1)
        hx = b - m(0.075)
        c.paint(hx - 1.2, hx + 1.2, y0 + m(0.86), y0 + m(1.34), ID_HANDLE, 1.0, height=0.045)
        c.mul(hx + 1.2, hx + 2.2, y0 + m(0.84), y0 + m(1.33), 0.74, ao=0.85)
        c.paint(a, b, y0, y0 + m(0.09), ID_METAL, 1.0, 0.9, height=0.010)
    else:
        f = m(0.10)
        c.bevel(a, b, y0, t, 0.012, 1.0)
        glass_pane(c, a + f, b - f, y0 + m(0.24), t - f)
        hx = b - m(0.05)
        c.paint(hx - 1.2, hx + 0.8, y0 + m(0.96), y0 + m(1.12), ID_HANDLE, 0.95, height=0.018)
        c.paint(hx - 5, hx, y0 + m(1.05), y0 + m(1.05) + 1.5, ID_HANDLE, 1.0, height=0.035)
    c.mul(a, b, t - 1, t, 0.70, ao=0.75)
    c.mul(a - 0.5, a + 0.5, y0, t, 0.70, ao=0.78)
    c.mul(b - 0.5, b + 0.5, y0, t, 0.70, ao=0.78)
    c.paint(x0, x1, y0 - 2, y0 + 1.25, ID_METAL, 0.85, 0.75, height=0.012)


def paint_chimney(c):
    x0, y0, w, h = CHIMNEY
    top = y0 + h
    brickwork.paint(c, x0 - 2, x0 + w + 2, y0 - 2, top + 2, (ID_BRICK, ID_BRICK2, ID_MORTAR),
                    tone_courses=64, seed=37, y_ref=top, tone=(0.88, 0.24),
                    joint_shade=0.90, arris=0.003)
    head = top - m(CHIM_HEAD)
    c.lift(x0 - 2, x0 + w + 2, head, top + 2, 0.03)
    c.mul(x0 - 2, x0 + w + 2, head - 2, head, 0.70, ao=0.72)
    c.paint(x0 - 2, x0 + w + 2, top - 4, top + 2, ID_METAL, 1.0, 1.0, height=0.04)
    c.mul(x0 - 2, x0 + w + 2, top - 5, top - 4, 0.72, ao=0.75)


# ================================================================ sheet
def check_regions():
    rects = {k: ITEM_ORIGIN[k] + item_size_px(k) for k in UNITS}
    rects["chimney"] = CHIMNEY
    rects.update(PATCHES)
    bad = atlas.region_problems(rects, ATLAS, bands_top=PAVE_Y0 + PAVE_H)
    if bad:
        raise ValueError("atlas layout: " + "; ".join(bad))


def weather(c):
    """Where the weather goes; scripts/weathering.py says what it looks like.
    WALL's V is height from the ground on every wall. TIMBER, ROOF, RAIL and
    PAVE are sampled from many feet, so nothing on them follows height."""
    w = weathering.Weather(c, clean=(ID_GLASS,), steel=(ID_METAL,))
    brick = (ID_BRICK, ID_BRICK2, ID_MORTAR)
    w.grime()
    w.fade((ID_TIMBER, ID_FRAME, ID_DOOR, ID_RAIL, ID_FASCIA, ID_SOFFIT), amount=0.08)
    w.wash((ID_TIMBER,) + brick)
    yp = WALL_Y0 + m(Z_FLOOR)
    w.plinth(0, ATLAS, WALL_Y0, yp, (ID_PLINTH,))
    w.splash(0, ATLAS, yp, WALL_Y0 + m(1.3), brick, amount=0.13, specks=0.12)
    w.bloom(0, ATLAS, yp, WALL_Y0 + m(1.6), brick, amount=0.10, fade=m(0.8))
    w.shelter(0, ATLAS, WALL_Y0 + m(Z_TOP - 0.45), WALL_Y0 + m(Z_TOP), brick, amount=0.08,
              top=WALL_Y0 + WALL_H + 2)
    # felt: standing water's tide marks, moss, and chalking
    y0, y1 = ROOF_Y0 - 2, ROOF_Y0 + ROOF_H + 2
    w.add("D", 0, ATLAS, y0, y1, lambda Y, X, nz: 0.16 * atlas.smoothstep(0.3, 1.0, nz("blotch")),
          (ID_FELT,))
    w.add("G", 0, ATLAS, y0, y1, lambda Y, X, nz: 0.14 * atlas.smoothstep(0.6, 1.0, nz("big")),
          (ID_FELT,))
    w.add("F", 0, ATLAS, y0, y1, lambda Y, X, nz: 0.06 + 0.12 * nz("big"), (ID_FELT,))
    w.runs(0, ATLAS, FASC_Y0 - 2, FASC_Y0 + FASC_H - CAP_PX, (ID_FASCIA,), 0.16, fall=10.0,
           lo=0.4, hi=1.6)
    w.add("D", 0, ATLAS, RAIL_Y0 - 2, RAIL_Y0 + RAIL_H + 2,
          lambda Y, X, nz: 0.08 * nz("blotch"), (ID_RAIL,))
    w.add("D", 0, ATLAS, PAVE_Y0 - 2, PAVE_Y0 + PAVE_H + 2,
          lambda Y, X, nz: 0.10 + 0.16 * nz("blotch"), (ID_PAVE,))
    w.add("G", 0, ATLAS, PAVE_Y0 - 2, PAVE_Y0 + PAVE_H + 2,
          lambda Y, X, nz: 0.10 * atlas.smoothstep(0.55, 1.0, nz("big")), (ID_PAVE,))
    x0, y0, cw, ch = CHIMNEY
    w.runs(x0 - 2, x0 + cw + 2, y0, y0 + ch - 4, brick, 0.20, fall=26.0)
    for kind in UNITS:
        x0, y0 = ITEM_ORIGIN[kind]
        rw, rh = item_size_px(kind)
        if kind.startswith("door"):
            hx = x0 + (rw + m(LEAF[kind][0])) / 2.0 - m(0.07)
            w.door(x0, x0 + rw, y0, y0 + rh, (ID_DOOR, ID_FRAME), handle=(hx, y0 + m(1.05)))
        else:
            w.window(x0, y0, rw, rh, y0 + 2.5, y0 + rh, m(FRAME), (ID_METAL,), (ID_FRAME,))
    return w


def paint(ss=atlas.SS):
    """Paint once: ids, shade, AO and height. Colour comes later, per variant."""
    check_regions()
    c = atlas.Canvas(ATLAS, ss, PPM)
    for fn in (paint_wall, paint_timber, paint_roof, paint_fascia, paint_soffit, paint_rail,
               paint_metal, paint_pave):
        fn(c)
    for kind in UNITS:
        (paint_door if kind.startswith("door") else paint_window)(c, kind)
    paint_chimney(c)
    atlas.paint_patches(c, PATCHES, {
        "blank": (ID_BLANK, 1.0, 0.5), "head": (ID_TIMBER, 0.72, 0.60),
        "sill": (ID_METAL, 1.0, 0.9), "cap": (ID_CAP, 1.0, 1.0),
        "flue": (ID_BLANK, 0.45, 0.35), "tread": (ID_PLINTH, 0.95, 0.85),
        "bark": (ID_TIMBER, 0.92, 0.95), "vent": (ID_METAL, 1.0, 1.0)})
    c.check_bands(BAND_IDS)

    wear = 0.025 * atlas.noise(c, 3, 40.0) + 0.015 * atlas.noise(c, 4, 8.0)
    c.shade *= 1.0 + wear
    upright = np.isin(c.mid, (ID_TIMBER,))
    vgrain = atlas.noise(c, 10, 0.35, 40.0)
    c.shade[upright] *= 1.0 + 0.045 * vgrain[upright]
    c.height[upright] += 0.0003 * vgrain[upright]
    level = np.isin(c.mid, (ID_FASCIA, ID_RAIL, ID_DOOR, ID_SOFFIT))
    hgrain = atlas.noise(c, 12, 60.0, 0.35)
    c.shade[level] *= 1.0 + 0.040 * hgrain[level]
    c.height[level] += 0.0003 * hgrain[level]
    # the bricks' rough faces, and the felt's mineral
    brick = np.isin(c.mid, (ID_BRICK, ID_BRICK2))
    rough = atlas.noise(c, 19, 2.2, 0.9)
    c.shade[brick] *= 1.0 + 0.035 * rough[brick]
    c.height[brick] += 0.0009 * rough[brick]
    mineral = np.isin(c.mid, (ID_PLINTH, ID_FELT, ID_PAVE, ID_BRICK, ID_BRICK2, ID_MORTAR))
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
                   (ID_TIMBER, "timber"), (ID_FASCIA, "fascia"), (ID_CAP, "cap"),
                   (ID_FRAME, "frame"), (ID_DOOR, "door"), (ID_METAL, "metal"),
                   (ID_SOFFIT, "soffit"), (ID_RAIL, "rail")):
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
