# SPDX-License-Identifier: GPL-3.0-or-later

"""Albedo, ORM, normal and emission atlas for ravintola_brick_hip, and the
layout build.py maps into.

build.py imports the levels, openings and region rects from here, so the pixel
layout and the UVs cannot drift apart. Importing this module only defines those
constants; the painting runs when paint() is called and is rasterised by
scripts/atlas.py (numpy and scipy; Pillow to save).

    python3 facade_atlas.py export      # writes every map into ./export

A trim sheet, rows from the bottom:

    y    3 ..  189   WALL    plinth and brick, V is height from the ground
    y  204 ..  524   ROOF    concrete tiles, V up the slope from the eave
    y  538 ..  569   FASCIA  upright boards under the painted gutter
    y  578 ..  590   METAL   the gutter's sheet on its own (PIPE_STRIP)
    y  604 ..  668   SOFFIT  boards, periodic in V every metre
    y  694 ..  758   RAIL    the terrace's planked rail, V up from the deck
    y  772 .. 1022   unique  entrance, doors, windows, sign, deck, housing,
                             floor slabs and flat patches

Every band spans the full width and tiles in U. Between the brick and the
unique regions lie only the roof, timber and metal in the roof's own tones, so
no strongly coloured wall bleeds into the thin strips on coarse mips.
"""

import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                "..", "..", "..", "scripts"))
import atlas  # noqa: E402
import brickwork  # noqa: E402
import door_floor as DF  # noqa: E402
import glazing  # noqa: E402
import lettering  # noqa: E402
import weathering  # noqa: E402

ASSET = "ravintola_brick_hip"
ATLAS = 1024
PPM = 64.0

# ------------------------------------------------------------ levels, metres
Z_PLINTH = 0.30
Z_SOFFIT = 2.72                 # the level soffit, 31 brick courses up
Z_EDGE = 3.20                   # the roof's edge
Z_WALL = 2.90                   # the wall ring's top, buried in the roof
Z_DECK = 0.15
TAN = 1.0 / 3.0                 # the roof's slope
SLOPE_F = math.hypot(1.0, TAN)  # slope length per metre of plan
RUN = 7.60                      # half the roof's depth, eave to ridge

# ------------------------------------------------------------------ openings
# kind: width, height of the wall opening, its reveal
OPENINGS = {
    "win_a": (2.40, 1.80, 0.14), "win_b": (2.40, 1.80, 0.14),
    "small": (1.20, 0.90, 0.12),
    "entrance": (1.80, 2.60, 0.30),
    "terrace": (1.02, 2.17, 0.12),
    "service": (1.12, 2.15, 0.12),
}
SILL, SILL_SMALL = 0.60, 1.20
LEAF_W, LEAF_H = 1.00, 2.10     # the entrance's leaf
LEAF_X = 1.22                   # its centre from the opening's left side
TERRACE_LEAF = (0.90, 2.10)
SERVICE_LEAF = (1.00, 2.10)

SIGN_W, SIGN_H, SIGN_PPM = 4.00, 0.60, 96.0
SIGN_CAP, SIGN_WEIGHT, SIGN_TRACK = 0.31, 0.058, 0.32
# the terrace's rail: planks (foot, head) over the deck, and its cap
PLANKS = ((0.10, 0.26), (0.32, 0.48), (0.54, 0.70), (0.76, 0.92))
RAIL_CAP = (0.95, 1.00)
DECK_W, DECK_D, DECK_PPM = 6.00, 3.00, 32.0
TABLE_W, TABLE_D = 1.60, 0.75
HOUSE_W, HOUSE_H = 1.00, 1.20
MENU_W, MENU_H = 0.60, 0.80
BIN_W, BIN_H = 0.58, 1.05

# --------------------------------------------------------------- atlas bands
WALL_Y0, WALL_H = 3.0, Z_WALL * PPM
ROOF_Y0, ROOF_PPM, ROOF_PAD = 204.0, 40.0, 12.0            # over the bricks' buried rows
ROOF_H = RUN * SLOPE_F * ROOF_PPM                          # 320.4
COURSES, WAVES = 25, 100                                   # 0.32 m; 0.16 m rolls
WAVE_H, TILE_STEP = 0.024, 0.024
FASC_Y0, FASC_H = 538.0, (Z_EDGE - Z_SOFFIT) * PPM         # 30.7
GUTTER_PX = 7.0
METAL_Y0, METAL_H = 578.0, 12.0
PIPE_STRIP = (METAL_Y0 + 3.0, METAL_Y0 + METAL_H - 3.0)
SOF_Y0, SOF_P, SOF_PAD = 604, 64, 10                       # whole pixels
RAIL_Y0, RAIL_H = 694.0, 64.0
UNI = 772.0


def m(v):
    """Metres -> pixels."""
    return v * PPM


def _size(kind):
    return m(OPENINGS[kind][0]), m(OPENINGS[kind][1])


ITEMS = {
    "entrance": (4.0, UNI) + _size("entrance"),
    "win_a": (128.0, UNI) + _size("win_a"),
    "win_b": (290.0, UNI) + _size("win_b"),
    "terrace": (452.0, UNI) + _size("terrace"),
    "service": (526.0, UNI) + _size("service"),
    "small": (806.0, UNI) + _size("small"),
}
DECK = (606.0, UNI, DECK_W * DECK_PPM, DECK_D * DECK_PPM)
MENU = (891.0, UNI, m(MENU_W), m(MENU_H))
BIN = (938.0, UNI, m(BIN_W), m(BIN_H))
SIGN = (606.0, 877.0, SIGN_W * SIGN_PPM, SIGN_H * SIGN_PPM)
HOUSE = (4.0, 944.0, m(HOUSE_W), m(HOUSE_H))
TABLE = (330.0, 896.0, m(TABLE_W), m(TABLE_D))
FLOORS = {"entrance": DF.Floor(128.0, 896.0, OPENINGS["entrance"][0], OPENINGS["entrance"][2],
                               tread=LEAF_X),
          "service": DF.Floor(250.0, 896.0, OPENINGS["service"][0], OPENINGS["service"][2])}
# each patch in the middle of a 16 px cell of its own, on that mip's grid, so a
# corner sampling it finds one colour down to level 4
PATCHES = {name: (84.0 + 16.0 * (i % 14), 964.0 + 16.0 * (i // 14), 8.0, 8.0)
           for i, name in enumerate((
               "blank", "sill", "head", "timber", "timber_top", "timber_under", "post", "cap",
               "house_top", "cowl", "cowl_top", "bin_top", "bin_side", "sign_edge", "deck_edge",
               "table_under", "menu_edge", "mat", "guard"))}

# ---------------------------------------------------------- material ids
(ID_BLANK, ID_PLINTH, ID_BRICK, ID_BRICK2, ID_MORTAR, ID_ROOF, ID_FASCIA, ID_METAL, ID_SOFFIT,
 ID_TIMBER, ID_GAP, ID_FRAME, ID_GLASS, ID_DOOR, ID_HANDLE, ID_DECK, ID_STEEL, ID_SIGN, ID_INK,
 ID_BIN, ID_PAPER, ID_FLOOR, ID_SIGN_RIM) = range(23)
BRICKS = (ID_BRICK, ID_BRICK2, ID_MORTAR)
SURFACE = {
    ID_BLANK: (0.95, 0.0), ID_PLINTH: (0.90, 0.0), ID_BRICK: (0.82, 0.0),
    ID_BRICK2: (0.78, 0.0), ID_MORTAR: (0.93, 0.0), ID_ROOF: (0.80, 0.0),
    ID_FASCIA: (0.66, 0.0), ID_METAL: (0.46, 0.0), ID_SOFFIT: (0.62, 0.0),
    ID_TIMBER: (0.70, 0.0), ID_GAP: (0.92, 0.0), ID_FRAME: (0.48, 0.0),
    ID_GLASS: (glazing.ROUGHNESS, 0.0), ID_DOOR: (0.46, 0.0), ID_HANDLE: (0.32, 0.80),
    ID_DECK: (0.84, 0.0), ID_STEEL: (0.44, 0.60), ID_SIGN: (0.30, 0.0), ID_INK: (0.30, 0.0),
    ID_BIN: (0.58, 0.0), ID_PAPER: (0.60, 0.0), ID_FLOOR: DF.SURFACE, ID_SIGN_RIM: (0.45, 0.0),
}

# -------------------------------------------------------------- palettes
VARIANTS = {
    "yellow_brick": {"brick": (190, 150, 92), "brick2": (170, 128, 76),
                     "mortar": (168, 154, 132), "roof": (78, 60, 51), "metal": (70, 55, 48),
                     "fascia": (98, 74, 58), "soffit": (164, 122, 80),
                     "timber": (118, 91, 67), "frame": (80, 60, 48), "door": (118, 80, 52)},
    "red_brick": {"brick": (141, 78, 60), "brick2": (116, 65, 53), "mortar": (146, 132, 118),
                  "roof": (76, 77, 79), "metal": (66, 67, 70), "fascia": (88, 86, 84),
                  "soffit": (168, 134, 96), "timber": (110, 85, 65), "frame": (62, 58, 56),
                  "door": (118, 72, 44)},
    "white_brick": {"brick": (205, 200, 188), "brick2": (190, 184, 171),
                    "mortar": (180, 175, 164), "roof": (108, 56, 46), "metal": (96, 51, 43),
                    "fascia": (106, 66, 54), "soffit": (170, 132, 92),
                    "timber": (118, 89, 66), "frame": (88, 62, 50), "door": (112, 58, 46)},
    "brown_brick": {"brick": (112, 84, 66), "brick2": (92, 70, 57), "mortar": (130, 118, 105),
                    "roof": (56, 55, 55), "metal": (50, 49, 49), "fascia": (72, 60, 52),
                    "soffit": (158, 120, 82), "timber": (124, 95, 69), "frame": (60, 50, 44),
                    "door": (136, 84, 48)},
}
DEFAULT_VARIANT = "yellow_brick"
FIXED = {
    ID_GLASS: glazing.BASE, ID_PLINTH: (142, 140, 134), ID_BLANK: (52, 52, 52),
    ID_GAP: (38, 32, 28), ID_HANDLE: (158, 154, 146), ID_DECK: (128, 116, 102),
    ID_STEEL: (132, 134, 134), ID_SIGN: (232, 220, 190), ID_INK: (104, 34, 28),
    ID_BIN: (62, 74, 66), ID_PAPER: (206, 200, 184), ID_FLOOR: DF.COLOUR,
    ID_SIGN_RIM: (66, 58, 52),
}
# the emission mask: glazing in neutral grey, the sign's face in its own warm
# white, its letters dark
EMIT = {ID_GLASS: (255, 255, 255), ID_SIGN: (255, 228, 172)}
BAND_IDS = {
    "WALL": ((0, 191), {ID_PLINTH} | set(BRICKS)),
    "ROOF": ((192, 528), {ID_ROOF}),
    "FASCIA": ((535, 571), {ID_FASCIA, ID_METAL}),
    "METAL": ((575, 592), {ID_METAL}),
    "SOFFIT": ((594, 679), {ID_SOFFIT}),
    "RAIL": ((691, 761), {ID_TIMBER, ID_GAP}),
}


# =================================================================== bands
def paint_wall(c):
    """A smooth cast plinth, then facing brick up into the roof."""
    top = WALL_Y0 + m(Z_PLINTH)
    c.paint(0, ATLAS, WALL_Y0 - 3, top, ID_PLINTH, 1.0, 1.0, height=0.004)
    for k in range(5):
        x = k * 204.8 + 40.0
        c.mul(x, x + 1.0, WALL_Y0 - 3, top, 0.74, ao=0.8)
        c.lift(x, x + 1.0, WALL_Y0 - 3, top, -0.006)
    c.mul(0, ATLAS, top - 1.3, top, 0.80, ao=0.78)
    brickwork.paint(c, 0, ATLAS, top, WALL_Y0 + WALL_H + 3, BRICKS, tone_courses=40, seed=61,
                    y_ref=WALL_Y0 + m(Z_SOFFIT), tone=(0.86, 0.28), joint_shade=0.92,
                    arris=0.003)
    # little sky reaches the last courses, under a deep eave
    sy, sx, Y, _ = c.field(0, ATLAS, WALL_Y0 + m(1.9), WALL_Y0 + WALL_H + 3)
    t = np.clip((Y - WALL_Y0 - m(1.9)) / m(Z_SOFFIT - 1.9), 0.0, 1.0)
    c.ao[sy, sx] *= 1.0 - 0.28 * t ** 2
    c.shade[sy, sx] *= 1.0 - 0.08 * t ** 2


def paint_roof(c):
    """Double-roll concrete tiles in straight courses: rolls across U, each
    course's nose lapping the one below. V runs at ROOF_PPM, so heights that
    vary with V are scaled to keep their slopes physical."""
    y0, h = ROOF_Y0, ROOF_H
    c.paint(0, ATLAS, y0 - ROOF_PAD, y0 + h + 3, ID_ROOF, 1.0, 1.0, height=0.0)
    sy, sx, Y, X = c.field(0, ATLAS, y0 - ROOF_PAD, y0 + h + 3)
    v = (Y - y0) / (h / COURSES)
    row = np.floor(v).astype(np.int64)
    r = v - row                                        # 0 at a course's nose
    u = X / (ATLAS / float(WAVES))
    wave = np.floor(u).astype(np.int64) % WAVES
    t = u - np.floor(u)
    roll = (0.5 - 0.5 * np.cos(2.0 * np.pi * t)) ** 0.8
    tone = 0.88 + 0.22 * atlas.hash_unit(wave // 2, row, 71)
    nose, side = r < 0.10, (t < 0.10) & (wave % 2 == 0)
    c.shade[sy, sx] = tone * (0.80 + 0.20 * roll) * np.where(nose, 0.62, 1.0) * np.where(
        side, 0.84, 1.0)
    c.ao[sy, sx] = (0.80 + 0.20 * roll) * np.where(nose, 0.75, 1.0)
    c.height[sy, sx] = WAVE_H * roll + TILE_STEP * ROOF_PPM / PPM * (1.0 - r)


def paint_fascia(c):
    """Upright boards 0.10 m wide, the gutter hung over their heads."""
    y0, top = FASC_Y0, FASC_Y0 + FASC_H
    boards(c, 0, ATLAS, y0 - 3, top + 3, ID_FASCIA, 0.10, seed=62, count=160)
    c.mul(0, ATLAS, y0 - 3, y0 + 1.0, 0.80, ao=0.85)
    g0 = top - GUTTER_PX
    c.mul(0, ATLAS, g0 - 2.2, g0, 0.60, ao=0.62)
    c.paint(0, ATLAS, g0, top + 3, ID_METAL, 1.0, 1.0)
    sy, sx, Y, X = c.field(0, ATLAS, g0, top + 3)
    q = np.clip(2.0 * (Y - g0) / GUTTER_PX - 1.0, -1.0, 1.0)
    c.height[sy, sx] = 0.02 + 0.05 * np.sqrt(1.0 - q * q)
    c.shade[sy, sx] *= np.where(X % 64.0 < 1.5, 0.78, 1.0)      # hangers


def paint_metal(c):
    y0, h = METAL_Y0, METAL_H
    c.paint(0, ATLAS, y0 - 3, y0 + h + 3, ID_METAL, 1.0, 1.0, height=0.0)
    sy, sx, Y, _ = c.field(0, ATLAS, y0 - 3, y0 + h + 3)
    u = np.clip(2.0 * (Y - y0) / h - 1.0, -1.0, 1.0)
    c.height[sy, sx] = 0.02 * np.sqrt(1.0 - u * u)


def boards(c, x0, x1, y0, y1, mid, pitch, seed, shade=1.0, along="y", ref=None, count=None,
           lip=0.008):
    """Boards *pitch* metres wide running up V (or along U), a dark joint
    between them; *count* boards fill the atlas exactly, for a band."""
    sy, sx, Y, X = c.field(x0, x1, y0, y1)
    q, base = (X, x0) if along == "y" else (Y, y0)
    base = base if ref is None else ref
    p = ATLAS / float(count) if count else m(pitch)
    b = np.floor((q - base) / p).astype(np.int64)
    col = q - base - b * p
    if count:
        b %= count
    gap = col < 0.9
    c.mid[sy, sx] = mid
    c.shade[sy, sx] = shade * (0.90 + 0.18 * atlas.hash_unit(seed, b)) * np.where(gap, 0.60, 1.0)
    c.ao[sy, sx] = np.where(gap, 0.70, 1.0)
    c.height[sy, sx] = lip * np.clip(np.minimum(col, p - col) / 1.2, 0.0, 1.0)


def paint_soffit(c):
    """Lacquered boards along the eave and over the terrace, eight a metre."""
    sy, sx, Y, X = c.field(0, ATLAS, SOF_Y0 - SOF_PAD, SOF_Y0 + SOF_P + SOF_PAD)
    p = SOF_P / 8.0
    b = np.floor((Y - SOF_Y0) / p).astype(np.int64)
    col = Y - SOF_Y0 - b * p
    piece = np.floor((X + 211.0 * (b % 8)) / 256.0).astype(np.int64) % 4
    gap = (col < 1.0) | (((X + 211.0 * (b % 8)) % 256.0) < 0.8)
    c.mid[sy, sx] = ID_SOFFIT
    c.shade[sy, sx] = (0.86 + 0.20 * atlas.hash_unit(b % 8, piece, 63)) * np.where(gap, 0.62, 1.0)
    c.ao[sy, sx] = np.where(gap, 0.56, 0.78)
    c.height[sy, sx] = np.where(gap, 0.0, 0.006)


def paint_rail(c):
    """The rail as planks with the dark of the terrace between them: the
    modelled planks sample their own rows, the last tier's panel all."""
    y0 = RAIL_Y0
    c.paint(0, ATLAS, y0 - 3, y0 + RAIL_H + 3, ID_GAP, 1.0, 0.7, height=0.0)
    for k, (a, b) in enumerate(PLANKS + (RAIL_CAP,)):
        lo, hi = y0 + m(a), y0 + m(b) + (3.0 if (a, b) == RAIL_CAP else 0.0)
        c.paint(0, ATLAS, lo, hi, ID_TIMBER, 0.93 + 0.05 * (k * 2 % 3), 1.0)
        c.bevel(0, ATLAS, lo, hi, 0.012, 1.0, axes="y")
        sy, sx, _, X = c.field(0, ATLAS, lo, hi)
        c.shade[sy, sx] *= np.where((X + 97.0 * k) % 256.0 < 1.0, 0.65, 1.0)
        c.mul(0, ATLAS, lo, lo + 0.8, 0.82)


# ================================================================ openings
def pane(c, x0, x1, y0, y1, line=1.0):
    c.paint(x0, x1, y0, y1, ID_GLASS, 1.0, 0.9, height=0.0)
    if line:
        c.mul(x0, x1, y1 - line, y1, 0.82, ao=0.8)


def light(c, x0, x1, y0, y1, f, h=0.014, mid=ID_FRAME, shade=1.04):
    """One light: its sash *f* px wide round a pane."""
    c.paint(x0, x1, y0, y1, mid, shade, 1.0, height=0.0)
    c.bevel(x0, x1, y0, y1, h, 1.0)
    for a, b in ((x0, x0 + 0.5), (x1 - 0.5, x1)):
        c.mul(a, b, y0, y1, 0.72, ao=0.8)
    pane(c, x0 + f, x1 - f, y0 + f, y1 - f)


def surround(c, rect, shade=0.94):
    x, y, w, h = rect
    c.paint(x - 2, x + w + 2, y - 2, y + h + 2, ID_FRAME, shade, 1.0, height=0.0)


def paint_window(c, kind):
    """A dining window: two tall fixed lights and one low row of vents over
    them, the split off centre on the one and centred on the other."""
    x, y, w, h = ITEMS[kind]
    surround(c, ITEMS[kind])
    e, f = m(0.04), m(0.055)
    split = x + w * (0.5 if kind == "win_a" else 0.64)
    bar = y + h - m(0.46)
    for a, b in ((x + e, split), (split, x + w - e)):
        light(c, a, b, y + e, bar, f)
        light(c, a, b, bar, y + h - e, 0.8 * f)
    c.mul(x - 2, x + w + 2, y + h - 1.2, y + h + 2, 0.70, ao=0.70)
    c.paint(x - 2, x + w + 2, y - 2, y + 2.4, ID_METAL, 1.05, 1.0, height=0.024)


def paint_small(c):
    x, y, w, h = ITEMS["small"]
    surround(c, ITEMS["small"])
    e, f = m(0.04), m(0.05)
    light(c, x + e, x + m(0.78), y + e, y + h - e, f)
    light(c, x + m(0.78), x + w - e, y + e, y + h - e, f)
    c.mul(x - 2, x + w + 2, y + h - 1.2, y + h + 2, 0.70, ao=0.70)
    c.paint(x - 2, x + w + 2, y - 2, y + 2.2, ID_METAL, 1.05, 1.0, height=0.024)


def leaf_edges(c, a, b, y, top):
    c.mul(a - 0.6, a + 0.4, y, top, 0.55, ao=0.7)
    c.mul(b - 0.4, b + 0.6, y, top, 0.55, ao=0.7)
    c.mul(a, b, top - 0.4, top + 0.8, 0.55, ao=0.7)


def paint_entrance(c):
    """A stained timber leaf with a tall light, a side light beside it and a
    transom light over each."""
    x, y, w, h = ITEMS["entrance"]
    surround(c, ITEMS["entrance"])
    c.bevel(x, x + w, y, y + h, 0.02, 1.0)
    a, b = x + m(LEAF_X - LEAF_W / 2.0), x + m(LEAF_X + LEAF_W / 2.0)
    top = y + m(LEAF_H)
    s0, s1 = x + m(0.07), a - m(0.08)
    pane(c, s0, s1, y + m(0.42), top - m(0.02))
    c.paint(s0, s1, y + m(0.07), y + m(0.36), ID_DOOR, 0.92, 1.0, height=0.012)
    for p, q in ((s0, s1), (a + m(0.02), b - m(0.02))):
        pane(c, p, q, top + m(0.08), y + h - m(0.07))
    c.paint(a, b, y - 2, top, ID_DOOR, 1.0, 1.0, height=0.014)
    pane(c, a + m(0.15), b - m(0.15), y + m(0.42), top - m(0.14))
    leaf_edges(c, a, b, y - 2, top)
    c.paint(a + 2, b - 2, y + 1.5, y + m(0.20), ID_HANDLE, 0.82, 0.95, height=0.018)
    c.paint(a + m(0.05), a + m(0.09), y + m(0.75), y + m(1.45), ID_HANDLE, 1.0, 1.0, height=0.045)
    sy, sx, Y, X = c.field(x - 2, x + w + 2, y - 2, y + h + 2)
    v = np.clip((Y - y) / h, 0.0, 1.0)
    c.ao[sy, sx] *= 1.0 - 0.22 * v ** 2


def paint_terrace_door(c):
    x, y, w, h = ITEMS["terrace"]
    surround(c, ITEMS["terrace"])
    a, b = x + m((OPENINGS["terrace"][0] - TERRACE_LEAF[0]) / 2.0), 0.0
    b = a + m(TERRACE_LEAF[0])
    top = y + m(TERRACE_LEAF[1])
    c.paint(a, b, y - 2, top, ID_DOOR, 1.0, 1.0, height=0.014)
    pane(c, a + m(0.12), b - m(0.12), y + m(0.36), top - m(0.12))
    leaf_edges(c, a, b, y - 2, top)
    c.paint(b - m(0.10), b - m(0.06), y + m(0.95), y + m(1.15), ID_HANDLE, 1.0, height=0.04)


def paint_service_door(c):
    """A plain steel leaf in the frame's colour, a kick plate at its foot."""
    x, y, w, h = ITEMS["service"]
    surround(c, ITEMS["service"], 0.90)
    a = x + m((OPENINGS["service"][0] - SERVICE_LEAF[0]) / 2.0)
    b, top = a + m(SERVICE_LEAF[0]), y + m(SERVICE_LEAF[1])
    c.paint(a, b, y - 2, top, ID_STEEL, 0.86, 1.0, height=0.012)
    leaf_edges(c, a, b, y - 2, top)
    c.paint(a + 3, b - 3, y + 2, y + m(0.28), ID_HANDLE, 0.86, 0.95, height=0.016)
    c.paint(a + m(0.06), a + m(0.18), y + m(1.02), y + m(1.06), ID_HANDLE, 1.0, height=0.04)


# ==================================================================== fittings
def paint_sign(c):
    """A light box: a cream face in a dark rim, RAVINTOLA in dark red."""
    x, y, w, h = SIGN
    q = SIGN_PPM
    c.paint(x - 2, x + w + 2, y - 2, y + h + 2, ID_SIGN_RIM, 1.0, 1.0, height=0.0)
    e = 0.028 * q
    c.paint(x + e, x + w - e, y + e, y + h - e, ID_SIGN, 1.0, 1.0, height=0.0)
    lettering.centred_text(c, "RAVINTOLA", SIGN, SIGN_CAP * q, SIGN_WEIGHT * q, ID_INK,
                           SIGN_TRACK, shade=1.0, ao=1.0)


def paint_deck(c):
    """Weathered boards along the building at DECK_PPM."""
    x, y, w, h = DECK
    p = 0.15 * DECK_PPM
    sy, sx, Y, X = c.field(x - 2, x + w + 2, y - 2, y + h + 2)
    b = np.floor((Y - y) / p).astype(np.int64)
    gap = (Y - y - b * p) < 0.8
    piece = np.floor((X + 37.0 * b) / 96.0).astype(np.int64)
    end = ((X + 37.0 * b) % 96.0) < 0.6
    c.mid[sy, sx] = ID_DECK
    c.shade[sy, sx] = (0.88 + 0.20 * atlas.hash_unit(b, piece, 64)) * np.where(gap | end, 0.62, 1.0)
    # under a deep roof: less sky toward the two walls
    u = np.clip((X - x) / DECK_PPM, 0.0, None)
    v = np.clip((Y - y) / DECK_PPM, 0.0, DECK_D)
    c.ao[sy, sx] = (0.62 + 0.38 * np.clip(np.minimum(u, DECK_D - v) / 1.6, 0.0, 1.0)) * np.where(
        gap, 0.75, 1.0)
    c.height[sy, sx] = np.where(gap, 0.0, 0.006)


def paint_fittings(c):
    x, y, w, h = HOUSE                            # sheet, a louvre in each side
    c.paint(x - 2, x + w + 2, y - 2, y + h + 2, ID_STEEL, 1.0, 1.0, height=0.0)
    a, b, lo, hi = x + m(0.14), x + w - m(0.14), y + m(0.55), y + h - m(0.14)
    c.paint(a, b, lo, hi, ID_STEEL, 0.62, 0.7, height=-0.02)
    n = 6
    for k in range(n):
        q = lo + (hi - lo) * k / n
        c.paint(a + 1, b - 1, q + 0.35 * (hi - lo) / n, q + (hi - lo) / n - 0.4, ID_STEEL, 0.94,
                0.95, height=0.004)
    c.mul(x - 2, x + w + 2, y + h - 1.5, y + h + 2, 0.78, ao=0.8)
    x, y, w, h = TABLE
    boards(c, x - 2, x + w + 2, y - 2, y + h + 2, ID_TIMBER, 0.125, seed=65, along="x", ref=y,
           shade=1.04)
    x, y, w, h = MENU                             # a menu case: lines, no words
    c.paint(x - 2, x + w + 2, y - 2, y + h + 2, ID_FRAME, 1.0, 1.0, height=0.02)
    c.paint(x + 3, x + w - 3, y + 3, y + h - 3, ID_PAPER, 1.0, 0.95, height=0.0)
    c.paint(x + 11, x + w - 11, y + h - 10, y + h - 7.4, ID_INK, 1.0)
    for k in range(9):
        q = y + 7 + 3.4 * k
        c.mul(x + 7, x + w - 9 - 3 * (k * 5 % 4), q, q + 0.9, 0.55)
    x, y, w, h = BIN                              # a wheeled bin's front
    c.paint(x - 2, x + w + 2, y - 2, y + h + 2, ID_BIN, 1.0, 1.0, height=0.0)
    c.paint(x - 2, x + w + 2, y + h - m(0.14), y + h + 2, ID_BIN, 1.14, 1.0, height=0.02)
    c.mul(x - 2, x + w + 2, y + h - m(0.14) - 1.3, y + h - m(0.14), 0.60, ao=0.7)
    c.mul(x - 2, x + w + 2, y - 2, y + m(0.12), 0.62, ao=0.7)
    for k in (0.33, 0.67):
        c.mul(x + k * w - 0.6, x + k * w + 0.6, y + m(0.18), y + h - m(0.2), 0.88)


def paint_patches(c):
    atlas.paint_patches(c, PATCHES, {
        "blank": (ID_BLANK, 1.0, 0.5), "sill": (ID_METAL, 1.05, 0.85),
        "head": (ID_BRICK, 0.66, 0.55), "timber": (ID_TIMBER, 0.98, 0.95),
        "timber_top": (ID_TIMBER, 1.08, 1.0), "timber_under": (ID_TIMBER, 0.72, 0.6),
        "post": (ID_TIMBER, 1.0, 0.95), "cap": (ID_ROOF, 0.98, 1.0),
        "house_top": (ID_STEEL, 1.0, 1.0), "cowl": (ID_STEEL, 0.90, 0.95),
        "cowl_top": (ID_STEEL, 0.98, 1.0), "bin_top": (ID_BIN, 1.14, 1.0),
        "bin_side": (ID_BIN, 0.94, 0.85), "sign_edge": (ID_SIGN_RIM, 1.0, 0.95),
        "deck_edge": (ID_DECK, 0.82, 0.8), "table_under": (ID_TIMBER, 0.62, 0.5),
        "menu_edge": (ID_FRAME, 1.0, 0.9), "mat": (ID_GAP, 1.0, 0.8),
        "guard": (ID_METAL, 1.0, 1.0)})


# ================================================================== checks
def check_regions():
    rects = dict(PATCHES)
    rects.update(ITEMS)
    rects.update({"floor_" + k: f.rect for k, f in FLOORS.items()})
    rects.update(deck=DECK, menu=MENU, bin=BIN, sign=SIGN, house=HOUSE, table=TABLE)
    bad = atlas.region_problems(rects, ATLAS, bands_top=RAIL_Y0 + RAIL_H)
    if bad:
        raise ValueError("atlas layout: " + "; ".join(bad))


def weather(c):
    """Where the weather goes; scripts/weathering.py says what it looks like.
    WALL's V is height from the ground and ROOF's the way up from the eave on
    every face that samples them."""
    w = weathering.Weather(c, clean=(ID_GLASS, ID_SIGN, ID_INK),
                           steel=(ID_METAL, ID_STEEL, ID_ROOF))
    w.grime()
    w.fade((ID_FASCIA, ID_TIMBER, ID_FRAME, ID_DOOR, ID_METAL, ID_SOFFIT), amount=0.08)
    w.wash(BRICKS)
    top = WALL_Y0 + m(Z_PLINTH)
    w.plinth(0, ATLAS, WALL_Y0, top, (ID_PLINTH,))
    w.splash(0, ATLAS, top, WALL_Y0 + m(1.2), BRICKS, amount=0.12, specks=0.12)
    w.bloom(0, ATLAS, top, WALL_Y0 + m(1.5), BRICKS, amount=0.10, fade=m(0.8))
    w.shelter(0, ATLAS, WALL_Y0 + m(2.2), WALL_Y0 + m(Z_SOFFIT), BRICKS, amount=0.07,
              top=WALL_Y0 + WALL_H + 3)
    w.roof(0, ATLAS, ROOF_Y0, ROOF_H, RUN * SLOPE_F, (ID_ROOF,))
    w.add("G", 0, ATLAS, ROOF_Y0 - 3, ROOF_Y0 + ROOF_H + 3, lambda Y, X, nz: 0.12
          * atlas.smoothstep(0.55, 1.0, nz("blotch")), (ID_ROOF,))
    g0 = FASC_Y0 + FASC_H - GUTTER_PX
    w.runs(0, ATLAS, FASC_Y0 - 3, g0, (ID_FASCIA,), 0.16, fall=8.0, lo=0.4, hi=1.6)
    for k in ("win_a", "win_b", "small"):
        x, y, rw, rh = ITEMS[k]
        w.window(x, y, rw, rh, y + 2.4, y + rh, m(0.06), (ID_METAL,), (ID_FRAME,))
    x, y, rw, rh = ITEMS["entrance"]
    w.door(x + m(LEAF_X - LEAF_W / 2.0), x + m(LEAF_X + LEAF_W / 2.0), y, y + m(LEAF_H),
           (ID_DOOR,), handle=(x + m(LEAF_X - LEAF_W / 2.0 + 0.07), y + m(1.05)))
    for k, side in (("terrace", 1.0), ("service", 0.0)):
        x, y, rw, rh = ITEMS[k]
        w.door(x, x + rw, y, y + rh, (ID_DOOR, ID_STEEL),
               handle=(x + (rw - m(0.13) if side else m(0.17)), y + m(1.04)))
    x, y, rw, rh = BIN
    w.splash(x - 2, x + rw + 2, y, y + rh, (ID_BIN,), amount=0.25)
    x, y, rw, rh = HOUSE
    w.runs(x - 2, x + rw + 2, y - 2, y + m(0.55), (ID_STEEL,), 0.25, fall=20.0)
    x, y, rw, rh = DECK
    w.add("D", x - 2, x + rw + 2, y - 2, y + rh + 2, lambda Y, X, nz: 0.10 * nz("blotch"),
          (ID_DECK,))
    for f in FLOORS.values():
        DF.weather(w, f, ID_FLOOR)
    return w


# ================================================================ resolving
def paint(ss=atlas.SS):
    """Paint once: ids, shade, AO and height. Colour comes later, per variant."""
    check_regions()
    c = atlas.Canvas(ATLAS, ss, PPM)
    for fn in (paint_wall, paint_roof, paint_fascia, paint_metal, paint_soffit, paint_rail):
        fn(c)
    c.check_bands(BAND_IDS)
    paint_entrance(c)
    for k in ("win_a", "win_b"):
        paint_window(c, k)
    paint_small(c)
    paint_terrace_door(c)
    paint_service_door(c)
    paint_sign(c)
    paint_deck(c)
    paint_fittings(c)
    for f in FLOORS.values():
        DF.paint(c, f, ID_FLOOR)
    paint_patches(c)

    sign = np.isin(c.mid, (ID_SIGN, ID_INK))
    keep = c.shade[sign].copy()
    c.shade *= 1.0 + 0.022 * atlas.noise(c, 3, 40.0) + 0.013 * atlas.noise(c, 4, 8.0)
    c.shade[sign] = keep
    for ids, seed, sx, sy in (((ID_FASCIA, ID_DOOR), 10, 0.35, 40.0),
                              ((ID_TIMBER, ID_SOFFIT, ID_DECK), 11, 40.0, 0.35)):
        hit = np.isin(c.mid, ids)
        grain = atlas.noise(c, seed, sx, sy)
        c.shade[hit] *= 1.0 + 0.05 * grain[hit]
        c.height[hit] += 0.0003 * grain[hit]
    brick = np.isin(c.mid, (ID_BRICK, ID_BRICK2))
    rough = atlas.noise(c, 19, 2.2, 0.9)
    c.shade[brick] *= 1.0 + 0.035 * rough[brick]
    c.height[brick] += 0.0008 * rough[brick]
    mineral = np.isin(c.mid, (ID_PLINTH, ID_ROOF) + BRICKS)
    pores = atlas.noise(c, 9, 0.8)
    c.shade[mineral] *= 1.0 + 0.026 * pores[mineral]
    c.height[mineral] += 0.0003 * pores[mineral]
    DF.grain(c, ID_FLOOR, pores)
    weather(c)
    atlas.pad_periodic(c, SOF_Y0, SOF_P, SOF_PAD)
    c.pad()
    return c


def lut(variant):
    pal = VARIANTS[variant]
    t = np.zeros((256, 3), np.float32)
    for i, col in FIXED.items():
        t[i] = col
    for i, key in ((ID_BRICK, "brick"), (ID_BRICK2, "brick2"), (ID_MORTAR, "mortar"),
                   (ID_ROOF, "roof"), (ID_METAL, "metal"), (ID_FASCIA, "fascia"),
                   (ID_SOFFIT, "soffit"), (ID_TIMBER, "timber"), (ID_FRAME, "frame"),
                   (ID_DOOR, "door")):
        t[i] = pal[key]
    return t


def export(out_dir, ss=atlas.SS):
    os.makedirs(out_dir, exist_ok=True)
    c = paint(ss)
    cav = atlas.cavity(c, radius_px=1.5, depth_m=0.012)
    c.weather.dust(cav, (ID_FASCIA, ID_ROOF) + BRICKS)
    rough = 0.04 * atlas.noise(c, 13, 20.0)
    rough[c.mid == ID_GLASS] *= 0.25               # glass keeps to its 0.05-0.12
    path = os.path.join(out_dir, ASSET)
    written = [
        atlas.save(atlas.orm(c, SURFACE, rough, 0.5 * cav), path + "_orm.png"),
        atlas.save(atlas.normal_map(c, flat_ids=(ID_GLASS, ID_SIGN, ID_INK)),
                   path + "_normal.png"),
        atlas.save(glazing.night_rooms(atlas.coverage(c, ID_GLASS) > 0,
                                       atlas.emission_colours(c, EMIT)), path + "_emission.png")]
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
