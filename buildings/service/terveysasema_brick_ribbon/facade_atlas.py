# SPDX-License-Identifier: GPL-3.0-or-later

"""Albedo, ORM, normal and emission atlas for terveysasema_brick_ribbon, and
the layout build.py maps into.

build.py imports the levels, openings and region rects from here, so the pixel
layout and the UVs cannot drift apart. Importing this module only defines those
constants; the painting runs when paint() is called and is rasterised by
scripts/atlas.py (numpy and scipy; Pillow to save).

    python3 facade_atlas.py export      # writes every map into ./export

A trim sheet, rows from the bottom:

    y    3 ..  455   WALL    plinth and brick, V is height from the ground
    y  478 ..  589   FELT    the roof's felt at 16 px/m, V out from the ridge line
    y  602 ..  673   SHEET   the ventilation room's ribbed sheet at 32 px/m
    y  684 ..  700   COPE    the parapet's sheet coping (PIPE_STRIP in it)
    y  712 ..  732   CANOPY  the steel canopy's edge
    y  744 .. 1022   unique  waiting-room glazing, entrance, stair window,
                             steel door, windows, ribbon panel, the sign on its
                             own piece of wall, soffit, louvre, floor slabs and
                             flat patches

Every band spans the full width and tiles in U. The brick's neighbour is the
felt, with a wide gutter of its own, so no strongly coloured wall bleeds into
the thin strips on coarse mips.
"""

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

ASSET = "terveysasema_brick_ribbon"
ATLAS = 1024
PPM = 64.0
MODULE = 1.20

# ------------------------------------------------------------ levels, metres
Z_PLINTH = 0.28125              # brick courses run from here
FLOORS_Z = (0.0, 3.30)
Z_DECK = 6.90
Z_WALL = 7.05                   # the brick's top, under the coping
Z_TOP = 7.30
COPE_OUT, PARAPET = 0.05, 0.30
HX, HY = 10.20, 7.20
CANOPY_Z = (2.80, 3.10)
PLANT_H = 2.20

# ------------------------------------------------------------------ openings
# kind: width, height, reveal; windows and panels are cells of one recess
RIBBON_D = 0.12
OPENINGS = {
    "win_a": (2.40, 1.40), "win_b": (2.40, 1.40), "win_c": (2.40, 1.40), "panel": (1.20, 1.40),
    "waiting": (7.20, 2.30), "stair": (1.20, 2.60),
    "entrance": (2.40, 2.70), "exit": (1.20, 2.25),
}
DOOR_D = {"entrance": 0.30, "exit": 0.15}
SILL, SILL_WAIT, SILL_STAIR = 0.90, 0.40, 3.00
LEAF_W, LEAF_H = 0.95, 2.10     # one of the entrance's pair
EXIT_LEAF = (1.00, 2.10)

SIGN_TEXT = "TERVEYSASEMA"
LETTER_CAP, LETTER_WEIGHT, LETTER_TRACK = 0.45, 0.068, 0.27     # m, m, em
# the sign's piece of front wall: whole pixels from the wall band, so it can be
# copied out of it and its edges meet the wall's own bricks
SIGN_S, SIGN_Z = 272 / PPM, 208 / PPM           # 4.25 along the front, 3.25 up
SIGN_PX = (378, 44)
SIGN_W, SIGN_H = SIGN_PX[0] / PPM, SIGN_PX[1] / PPM

# --------------------------------------------------------------- atlas bands
WALL_Y0, WALL_H = 3.0, Z_WALL * PPM                        # 451.2
FELT_Y0, FELT_PPM, FELT_PAD = 478.0, 16.0, 16.0
FELT_HALF = HY - PARAPET                                   # 6.90
FELT_H = FELT_HALF * FELT_PPM                              # 110.4
SHEET_Y0, SHEET_PPM = 602.0, 32.0
SHEET_H = PLANT_H * SHEET_PPM                              # 70.4
COPE_Y0, COPE_H = 684.0, (Z_TOP - Z_WALL) * PPM            # 16
PIPE_STRIP = (COPE_Y0 + 5.0, COPE_Y0 + 11.0)
CAN_Y0, CAN_H = 712.0, (CANOPY_Z[1] - CANOPY_Z[0]) * PPM   # 19.2
UNI, ROW_B = 744.0, 928.0


def m(v):
    """Metres -> pixels."""
    return v * PPM


def _at(x, y, kind):
    return (x, y, m(OPENINGS[kind][0]), m(OPENINGS[kind][1]))


ITEMS = {
    "waiting": _at(4.0, UNI, "waiting"), "entrance": _at(474.0, UNI, "entrance"),
    "stair": _at(638.0, UNI, "stair"), "exit": _at(725.0, UNI, "exit"),
    "win_a": _at(4.0, ROW_B, "win_a"), "win_b": _at(168.0, ROW_B, "win_b"),
    "win_c": _at(332.0, ROW_B, "win_c"), "panel": _at(496.0, ROW_B, "panel"),
}
SIGN = (584.0, ROW_B) + tuple(float(v) for v in SIGN_PX)
CANOPY_W, CANOPY_D, SOF_PPM = 4.80, 2.40, 32.0
SOFFIT = (812.0, UNI, CANOPY_W * SOF_PPM, CANOPY_D * SOF_PPM)
LV_W, LV_H = 1.60, 1.00
LOUVRE = (812.0, 832.0, LV_W * SHEET_PPM, LV_H * SHEET_PPM)
HATCH_W, HATCH_H = 1.00, 2.00
HATCH = (876.0, 832.0, HATCH_W * SHEET_PPM, HATCH_H * SHEET_PPM)
FLOORS = {"entrance": DF.Floor(584.0, 988.0, OPENINGS["entrance"][0], DOOR_D["entrance"]),
          "exit": DF.Floor(750.0, 988.0, OPENINGS["exit"][0], DOOR_D["exit"])}
# each patch in the middle of a 16 px cell of its own, on that mip's grid
PATCHES = {name: (852.0 + 16.0 * (i % 10), 980.0 + 16.0 * (i // 10), 8.0, 8.0)
           for i, name in enumerate((
               "blank", "sill", "head", "upstand", "cope", "post", "canopy_top", "cowl",
               "cowl_top", "plant_top", "plant_cap", "frame", "felt", "sheet"))}

# ---------------------------------------------------------- material ids
(ID_BLANK, ID_PLINTH, ID_BRICK, ID_BRICK2, ID_MORTAR, ID_FELT, ID_SHEET, ID_COPE, ID_CANOPY,
 ID_SOFFIT, ID_FRAME, ID_GLASS, ID_PANEL, ID_DOOR, ID_HANDLE, ID_STEEL, ID_LETTER, ID_FLOOR,
 ID_GAP, ID_LAMP) = range(20)
BRICKS = (ID_BRICK, ID_BRICK2, ID_MORTAR)
TRIM = (ID_COPE, ID_CANOPY, ID_FRAME, ID_DOOR)
SURFACE = {
    ID_BLANK: (0.95, 0.0), ID_PLINTH: (0.90, 0.0), ID_BRICK: (0.80, 0.0),
    ID_BRICK2: (0.78, 0.0), ID_MORTAR: (0.93, 0.0), ID_FELT: (0.92, 0.0),
    ID_SHEET: (0.50, 0.0), ID_COPE: (0.46, 0.0), ID_CANOPY: (0.44, 0.0),
    ID_SOFFIT: (0.52, 0.0), ID_FRAME: (0.42, 0.0), ID_GLASS: (glazing.ROUGHNESS, 0.0),
    ID_PANEL: (0.48, 0.0), ID_DOOR: (0.44, 0.0), ID_HANDLE: (0.32, 0.80),
    ID_STEEL: (0.44, 0.60), ID_LETTER: (0.40, 0.0), ID_FLOOR: DF.SURFACE,
    ID_GAP: (0.92, 0.0), ID_LAMP: (0.35, 0.0),
}

# -------------------------------------------------------------- palettes
VARIANTS = {
    "white_brick": {"brick": (212, 207, 195), "brick2": (199, 193, 180),
                    "mortar": (177, 172, 162), "trim": (116, 48, 42), "panel": (74, 68, 66),
                    "sheet": (146, 146, 143)},
    "red_brick": {"brick": (134, 74, 58), "brick2": (112, 63, 52), "mortar": (144, 131, 119),
                  "trim": (196, 193, 184), "panel": (70, 71, 73), "sheet": (156, 156, 152)},
    "pale_tile": {"brick": (196, 189, 164), "brick2": (184, 176, 151),
                  "mortar": (168, 163, 149), "trim": (52, 74, 104), "panel": (62, 68, 76),
                  "sheet": (150, 152, 152)},
    "yellow_brick": {"brick": (180, 150, 105), "brick2": (163, 131, 90),
                     "mortar": (166, 153, 133), "trim": (84, 60, 47), "panel": (64, 57, 52),
                     "sheet": (136, 132, 125)},
}
DEFAULT_VARIANT = "white_brick"
FIXED = {
    ID_GLASS: glazing.BASE, ID_PLINTH: (138, 136, 131), ID_BLANK: (52, 52, 52),
    ID_FELT: (92, 91, 89), ID_SOFFIT: (188, 186, 178), ID_HANDLE: (158, 156, 150),
    ID_STEEL: (134, 136, 136), ID_LETTER: (34, 33, 34), ID_FLOOR: DF.COLOUR,
    ID_GAP: (40, 40, 40), ID_LAMP: (206, 204, 196),
}
LIT_FACTOR = (1.0, 0.94, 0.82)
EMIT = {ID_GLASS: (255, 255, 255)}
BAND_IDS = {
    "WALL": ((0, 456), {ID_PLINTH} | set(BRICKS)),
    "FELT": ((462, 591), {ID_FELT}),
    "SHEET": ((599, 675), {ID_SHEET}),
    "COPE": ((681, 703), {ID_COPE}),
    "CANOPY": ((709, 734), {ID_CANOPY}),
}


# =================================================================== bands
def paint_wall(c):
    """A smooth cast plinth, then facing brick up under the coping."""
    top = WALL_Y0 + m(Z_PLINTH)
    c.paint(0, ATLAS, WALL_Y0 - 3, top, ID_PLINTH, 1.0, 1.0, height=0.004)
    for k in range(5):
        x = k * 204.8 + 40.0
        c.mul(x, x + 1.0, WALL_Y0 - 3, top, 0.74, ao=0.8)
        c.lift(x, x + 1.0, WALL_Y0 - 3, top, -0.006)
    c.mul(0, ATLAS, top - 1.3, top, 0.80, ao=0.78)
    brickwork.paint(c, 0, ATLAS, top, WALL_Y0 + WALL_H + 3, BRICKS, tone_courses=90, seed=83,
                    y_ref=top, tone=(0.89, 0.22), joint_shade=0.93, arris=0.003)
    c.mul(0, ATLAS, WALL_Y0 + WALL_H - 1.6, WALL_Y0 + WALL_H + 3, 0.72, ao=0.70)


def paint_felt(c):
    """Mineral felt in 1 m strips along the building, a torched lap at each."""
    y0, y1 = FELT_Y0 - FELT_PAD, FELT_Y0 + FELT_H + 3
    c.paint(0, ATLAS, y0, y1, ID_FELT, 1.0, 1.0, height=0.0)
    sy, sx, Y, X = c.field(0, ATLAS, y0, y1)
    v = (Y - FELT_Y0) / FELT_PPM
    row = np.floor(v).astype(np.int64)
    roll = np.floor((X + 173.0 * (row % 3)) / 256.0).astype(np.int64) % 4
    lap = (v - row < 0.07) | (((X + 173.0 * (row % 3)) % 256.0) < 1.0)
    c.shade[sy, sx] = (0.97 + 0.05 * atlas.hash_unit(row % 8, roll, 84)) * np.where(lap, 0.88, 1.0)
    c.height[sy, sx] = np.where(lap, 0.004, 0.0)
    c.mul(0, ATLAS, FELT_Y0 + FELT_H - 5.0, y1, 0.84, ao=0.75)


def ribs(c, x0, x1, y0, y1, mid, pitch_px, h=0.028, shade=1.0):
    """Trapezoidal sheet, ribs running up."""
    sy, sx, _, X = c.field(x0, x1, y0, y1)
    t = (X / pitch_px) % 1.0
    p = np.clip(np.minimum(t, 1.0 - t) * 5.0 - 0.8, 0.0, 1.0)
    c.mid[sy, sx] = mid
    c.shade[sy, sx] = shade * (0.86 + 0.14 * p)
    c.ao[sy, sx] = 0.78 + 0.22 * p
    c.height[sy, sx] = h * p


def paint_sheet(c):
    y0, y1 = SHEET_Y0 - 3, SHEET_Y0 + SHEET_H + 3
    ribs(c, 0, ATLAS, y0, y1, ID_SHEET, 8.0)
    c.mul(0, ATLAS, y0, SHEET_Y0 + 2.5, 0.72, ao=0.75)


def paint_cope(c):
    """The coping's face in 2 m lengths, a drip fold along its foot."""
    y0, y1 = COPE_Y0, COPE_Y0 + COPE_H
    c.paint(0, ATLAS, y0 - 3, y1 + 3, ID_COPE, 1.0, 1.0, height=0.0)
    c.paint(0, ATLAS, y0 - 3, y0 + 1.8, ID_COPE, 0.82, 0.88, height=0.010)
    c.paint(0, ATLAS, y1 - 1.5, y1 + 3, ID_COPE, 1.06, 1.0, height=0.004)
    for k in range(8):
        c.mul(k * 128.0, k * 128.0 + 0.9, y0 - 3, y1 + 3, 0.72, ao=0.8)


def paint_canopy(c):
    """A rolled steel channel round the canopy: two flanges, the web between."""
    y0, y1 = CAN_Y0, CAN_Y0 + CAN_H
    c.paint(0, ATLAS, y0 - 3, y1 + 3, ID_CANOPY, 0.92, 0.92, height=0.0)
    for a, b in ((y0 - 3, y0 + 2.2), (y1 - 2.2, y1 + 3)):
        c.paint(0, ATLAS, a, b, ID_CANOPY, 1.05, 1.0, height=0.025)
    c.mul(0, ATLAS, y1 - 3.4, y1 - 2.2, 0.74, ao=0.7)


# ================================================================ openings
def pane(c, x0, x1, y0, y1, line=1.0):
    c.paint(x0, x1, y0, y1, ID_GLASS, 1.0, 0.9, height=0.0)
    if line:
        c.mul(x0, x1, y1 - line, y1, 0.82, ao=0.8)


def light(c, x0, x1, y0, y1, f, h=0.016, mid=ID_FRAME, shade=1.04):
    """One light: its sash *f* px wide round a pane."""
    c.paint(x0, x1, y0, y1, mid, shade, 1.0, height=0.0)
    c.bevel(x0, x1, y0, y1, h, 1.0)
    for a, b in ((x0, x0 + 0.5), (x1 - 0.5, x1)):
        c.mul(a, b, y0, y1, 0.72, ao=0.8)
    pane(c, x0 + f, x1 - f, y0 + f, y1 - f)


def surround(c, rect, shade=0.94):
    x, y, w, h = rect
    c.paint(x - 2, x + w + 2, y - 2, y + h + 2, ID_FRAME, shade, 1.0, height=0.0)


def sill_and_head(c, rect):
    x, y, w, h = rect
    c.mul(x - 2, x + w + 2, y + h - 1.4, y + h + 2, 0.70, ao=0.70)
    c.paint(x - 2, x + w + 2, y - 2, y + 2.2, ID_COPE, 1.0, 0.95, height=0.024)


def paint_windows(c):
    """Three 2.4 m windows: a narrow vent at one end, the other, or between."""
    for kind, cuts in (("win_a", (0.0, 0.72, 2.40)), ("win_b", (0.0, 1.68, 2.40)),
                       ("win_c", (0.0, 0.86, 1.54, 2.40))):
        rect = ITEMS[kind]
        x, y, w, h = rect
        surround(c, rect)
        e = m(0.035)
        for a, b in zip(cuts, cuts[1:]):
            vent = b - a < 0.80
            light(c, x + max(m(a), e), x + min(m(b), w - e), y + e, y + h - e,
                  m(0.075) if vent else m(0.05), 0.022 if vent else 0.014,
                  shade=1.08 if vent else 1.0)
        sill_and_head(c, rect)


def paint_panel(c):
    """The dark sheet between two windows, one upright fold in it."""
    x, y, w, h = ITEMS["panel"]
    c.paint(x - 2, x + w + 2, y - 2, y + h + 2, ID_PANEL, 1.0, 1.0, height=0.008)
    for q in (x + w / 2.0,):
        c.mul(q - 0.7, q + 0.7, y - 2, y + h + 2, 0.66, ao=0.7)
        c.lift(q - 0.7, q + 0.7, y - 2, y + h + 2, -0.008)
    sill_and_head(c, ITEMS["panel"])


def paint_waiting(c):
    """The waiting room's front: six fixed lights to a tall pane and a low
    transom row, two of them opening."""
    rect = ITEMS["waiting"]
    x, y, w, h = rect
    surround(c, rect)
    e, bar = m(0.035), y + m(1.76)
    for k in range(6):
        a = x + max(k * m(MODULE), e)
        b = x + min((k + 1) * m(MODULE), w - e)
        light(c, a, b, y + e, bar, m(0.05), 0.014, shade=1.0)
        vent = k in (1, 4)
        light(c, a, b, bar, y + h - e, m(0.07) if vent else m(0.05), 0.022 if vent else 0.014,
              shade=1.08 if vent else 1.0)
    sill_and_head(c, rect)


def paint_stair(c):
    rect = ITEMS["stair"]
    x, y, w, h = rect
    surround(c, rect)
    e = m(0.035)
    rows = (0.0, 0.92, 1.76, 2.60)
    for a, b in zip(rows, rows[1:]):
        light(c, x + e, x + w - e, y + max(m(a), e), y + min(m(b), h - e), m(0.05), shade=1.0)
    sill_and_head(c, rect)


def leaf_edges(c, a, b, y, top):
    c.mul(a - 0.6, a + 0.4, y, top, 0.55, ao=0.7)
    c.mul(b - 0.4, b + 0.6, y, top, 0.55, ao=0.7)
    c.mul(a, b, top - 0.4, top + 0.8, 0.55, ao=0.7)


def paint_entrance(c):
    """Two glazed leaves with long pull bars, a narrow side light each side,
    a transom light over them."""
    rect = ITEMS["entrance"]
    x, y, w, h = rect
    surround(c, rect)
    mid, top = x + w / 2.0, y + m(LEAF_H)
    a, b = mid - m(LEAF_W), mid + m(LEAF_W)
    for p, q in ((x + m(0.05), a - m(0.05)), (b + m(0.05), x + w - m(0.05))):
        pane(c, p, q, y + m(0.12), top - m(0.02))
    for p, q in ((x + m(0.05), mid - m(0.03)), (mid + m(0.03), x + w - m(0.05))):
        pane(c, p, q, top + m(0.08), y + h - m(0.07))
    for p, q in ((a, mid), (mid, b)):
        c.paint(p, q, y - 2, top, ID_DOOR, 1.04, 1.0, height=0.016)
        pane(c, p + m(0.09), q - m(0.09), y + m(0.26), top - m(0.09))
        leaf_edges(c, p, q, y - 2, top)
        c.paint(p + 2, q - 2, y + 1.5, y + m(0.20), ID_HANDLE, 0.86, 0.95, height=0.020)
    for s in (-1.0, 1.0):
        q = mid + s * m(0.055)
        c.paint(q - m(0.018), q + m(0.018), y + m(0.70), y + m(1.60), ID_HANDLE, 1.0, 1.0,
                height=0.05)
    sy, sx, Y, X = c.field(x - 2, x + w + 2, y - 2, y + h + 2)
    c.ao[sy, sx] *= 1.0 - 0.22 * np.clip((Y - y) / h, 0.0, 1.0) ** 2


def paint_exit(c):
    """A steel leaf with a tall wired light by its lock side."""
    rect = ITEMS["exit"]
    x, y, w, h = rect
    surround(c, rect, 0.90)
    a = x + (w - m(EXIT_LEAF[0])) / 2.0
    b, top = a + m(EXIT_LEAF[0]), y + m(EXIT_LEAF[1])
    c.paint(a, b, y - 2, top, ID_DOOR, 1.0, 1.0, height=0.014)
    pane(c, b - m(0.42), b - m(0.20), y + m(0.95), top - m(0.20))
    leaf_edges(c, a, b, y - 2, top)
    c.paint(a + 3, b - 3, y + 2, y + m(0.26), ID_HANDLE, 0.86, 0.95, height=0.016)
    c.paint(b - m(0.15), b - m(0.05), y + m(1.02), y + m(1.06), ID_HANDLE, 1.0, height=0.045)


# ==================================================================== fittings
def paint_fittings(c):
    x, y, w, h = SOFFIT                           # enamelled sheet, two lamps
    c.paint(x - 2, x + w + 2, y - 2, y + h + 2, ID_SOFFIT, 0.94, 0.80, height=0.0)
    for k in range(1, 8):
        c.mul(x + k * w / 8.0 - 0.4, x + k * w / 8.0 + 0.4, y - 2, y + h + 2, 0.76, ao=0.8)
    for k in (0.27, 0.73):
        c.disc(x + k * w, y + h / 2.0, 0.17 * SOF_PPM, mid=ID_GAP, shade=1.0)
        c.disc(x + k * w, y + h / 2.0, 0.13 * SOF_PPM, mid=ID_LAMP, shade=1.0)
    x, y, w, h = LOUVRE
    c.paint(x - 2, x + w + 2, y - 2, y + h + 2, ID_SHEET, 0.96, 1.0, height=0.03)
    c.paint(x + 1.6, x + w - 1.6, y + 1.6, y + h - 1.6, ID_SHEET, 0.42, 0.6, height=0.0)
    for k in range(7):
        q = y + 2.6 + k * 4.0
        c.paint(x + 1.6, x + w - 1.6, q, q + 2.0, ID_SHEET, 0.74, 0.8, height=0.02)
    x, y, w, h = HATCH
    c.paint(x - 2, x + w + 2, y - 2, y + h + 2, ID_SHEET, 0.80, 1.0, height=0.02)
    c.paint(x + 1.4, x + w - 1.4, y - 2, y + h - 1.4, ID_SHEET, 0.96, 1.0, height=0.0)
    c.paint(x + 3.0, x + 5.6, y + 31.0, y + 32.6, ID_HANDLE, 1.0, height=0.03)


def paint_patches(c):
    atlas.paint_patches(c, PATCHES, {
        "blank": (ID_BLANK, 1.0, 0.5), "sill": (ID_COPE, 1.0, 0.85),
        "head": (ID_BRICK, 0.70, 0.55), "upstand": (ID_FELT, 0.80, 0.8),
        "cope": (ID_COPE, 1.05, 1.0), "post": (ID_CANOPY, 1.0, 1.0),
        "canopy_top": (ID_FELT, 0.95, 1.0), "cowl": (ID_STEEL, 0.90, 0.95),
        "cowl_top": (ID_STEEL, 0.98, 1.0), "plant_top": (ID_FELT, 1.04, 1.0),
        "plant_cap": (ID_COPE, 0.98, 1.0), "frame": (ID_FRAME, 0.94, 0.85),
        "felt": (ID_FELT, 1.0, 1.0), "sheet": (ID_SHEET, 0.94, 0.95)})


def paint_sign(c):
    """TERVEYSASEMA in separate letters on the wall's own bricks: the piece of
    wall band behind it is copied here, weather and all, so its edges vanish."""
    x, y, w, h = SIGN
    dy, dx = c.sl(x - 2, x + w + 2, y - 2, y + h + 2)
    u, v = SIGN_S * PPM, WALL_Y0 + SIGN_Z * PPM
    sy, sx = c.sl(u - 2, u + w + 2, v - 2, v + h + 2)
    for a in [c.mid, c.shade, c.ao, c.height] + list(c.weather.f.values()):
        a[dy, dx] = a[sy, sx].copy()
    cap, wt = m(LETTER_CAP), m(LETTER_WEIGHT)
    wide = lettering.text_width(SIGN_TEXT, cap, LETTER_TRACK, wt)
    ox, oy = x + (w - wide) / 2.0, y + (h - cap) / 2.0
    # a soft shade under and beside each letter: they stand off the wall
    lettering.text(c, SIGN_TEXT, ox + 0.7, oy - 0.9, cap, wt + 1.0, None, LETTER_TRACK, ao=0.72)
    lettering.text(c, SIGN_TEXT, ox, oy, cap, wt, ID_LETTER, LETTER_TRACK, shade=1.0, ao=1.0,
                   height=0.035)


# ================================================================== checks
def check_regions():
    rects = dict(PATCHES)
    rects.update(ITEMS)
    rects.update({"floor_" + k: f.rect for k, f in FLOORS.items()})
    rects.update(sign=SIGN, soffit=SOFFIT, louvre=LOUVRE, hatch=HATCH)
    bad = atlas.region_problems(rects, ATLAS, bands_top=CAN_Y0 + CAN_H)
    wide = lettering.text_width(SIGN_TEXT, m(LETTER_CAP), LETTER_TRACK, m(LETTER_WEIGHT))
    if wide + m(LETTER_WEIGHT) > SIGN[2] - 8:
        bad.append("the sign's word is %.0f px wide, its wall %.0f" % (wide, SIGN[2]))
    if any(abs(v - round(v)) > 1e-9 for v in (SIGN_S * PPM, SIGN_Z * PPM) + SIGN):
        bad.append("the sign's wall is not whole pixels from the band")
    if bad:
        raise ValueError("atlas layout: " + "; ".join(bad))


def weather(c):
    """Where the weather goes; scripts/weathering.py says what it looks like.
    WALL's V is height from the ground on every face that samples it."""
    w = weathering.Weather(c, clean=(ID_GLASS, ID_LETTER, ID_LAMP),
                           steel=(ID_COPE, ID_CANOPY, ID_SHEET, ID_STEEL, ID_FELT, ID_PANEL))
    w.grime()
    w.fade(TRIM + (ID_PANEL,), amount=0.08)
    w.wash(BRICKS)
    top = WALL_Y0 + m(Z_PLINTH)
    w.plinth(0, ATLAS, WALL_Y0, top, (ID_PLINTH,))
    w.splash(0, ATLAS, top, WALL_Y0 + m(1.2), BRICKS, amount=0.12, specks=0.12)
    w.bloom(0, ATLAS, top, WALL_Y0 + m(1.5), BRICKS, amount=0.08, fade=m(0.8))
    # an open flat-roofed wall: water runs from under the coping, no shelter
    w.runs(0, ATLAS, WALL_Y0 + m(5.75), WALL_Y0 + WALL_H + 3, BRICKS, 0.09, fall=26.0,
           lo=0.4, hi=1.6)
    w.runs(0, ATLAS, COPE_Y0 - 3, COPE_Y0 + COPE_H, (ID_COPE,), 0.12, fall=8.0)
    w.runs(0, ATLAS, CAN_Y0 - 3, CAN_Y0 + CAN_H, (ID_CANOPY,), 0.12, fall=8.0)
    w.runs(0, ATLAS, SHEET_Y0 - 3, SHEET_Y0 + SHEET_H, (ID_SHEET,), 0.16, fall=24.0)
    y0, y1 = FELT_Y0 - FELT_PAD, FELT_Y0 + FELT_H + 3
    w.add("D", 0, ATLAS, y0, y1, lambda Y, X, nz: 0.16 * nz("blotch") * nz("big"), (ID_FELT,))
    w.add("G", 0, ATLAS, y0, y1, lambda Y, X, nz: 0.12 * atlas.smoothstep(0.6, 1.0, nz("big"))
          * np.clip((Y - FELT_Y0) / FELT_H, 0.0, 1.0), (ID_FELT,))
    for k in ("win_a", "win_b", "win_c", "panel", "waiting", "stair"):
        x, y, rw, rh = ITEMS[k]
        w.window(x, y, rw, rh, y + 2.2, y + rh, m(0.05), (ID_COPE,), (ID_FRAME, ID_PANEL))
    x, y, rw, rh = ITEMS["entrance"]
    w.door(x + rw / 2.0 - m(LEAF_W), x + rw / 2.0 + m(LEAF_W), y, y + m(LEAF_H), (ID_DOOR,),
           handle=(x + rw / 2.0, y + m(1.1)))
    x, y, rw, rh = ITEMS["exit"]
    w.door(x, x + rw, y, y + rh, (ID_DOOR,), handle=(x + rw - m(0.20), y + m(1.04)))
    for f in FLOORS.values():
        DF.weather(w, f, ID_FLOOR)
    return w


# ================================================================ resolving
def paint(ss=atlas.SS):
    """Paint once: ids, shade, AO and height. Colour comes later, per variant."""
    check_regions()
    c = atlas.Canvas(ATLAS, ss, PPM)
    for fn in (paint_wall, paint_felt, paint_sheet, paint_cope, paint_canopy):
        fn(c)
    c.check_bands(BAND_IDS)
    for fn in (paint_waiting, paint_entrance, paint_stair, paint_exit, paint_windows,
               paint_panel, paint_fittings):
        fn(c)
    for f in FLOORS.values():
        DF.paint(c, f, ID_FLOOR)
    paint_patches(c)

    c.shade *= 1.0 + 0.022 * atlas.noise(c, 3, 40.0) + 0.013 * atlas.noise(c, 4, 8.0)
    brick = np.isin(c.mid, (ID_BRICK, ID_BRICK2))
    rough = atlas.noise(c, 19, 2.2, 0.9)
    c.shade[brick] *= 1.0 + 0.030 * rough[brick]
    c.height[brick] += 0.0008 * rough[brick]
    mineral = np.isin(c.mid, (ID_PLINTH, ID_FELT) + BRICKS)
    pores = atlas.noise(c, 9, 0.8)
    c.shade[mineral] *= 1.0 + 0.026 * pores[mineral]
    c.height[mineral] += 0.0003 * pores[mineral]
    DF.grain(c, ID_FLOOR, pores)
    weather(c)
    paint_sign(c)
    c.pad()
    return c


def lut(variant):
    pal = VARIANTS[variant]
    t = np.zeros((256, 3), np.float32)
    for i, col in FIXED.items():
        t[i] = col
    for i, key in ((ID_BRICK, "brick"), (ID_BRICK2, "brick2"), (ID_MORTAR, "mortar"),
                   (ID_PANEL, "panel"), (ID_SHEET, "sheet")) + tuple((i, "trim") for i in TRIM):
        t[i] = pal[key]
    return t


def export(out_dir, ss=atlas.SS):
    os.makedirs(out_dir, exist_ok=True)
    c = paint(ss)
    cav = atlas.cavity(c, radius_px=1.5, depth_m=0.012)
    c.weather.dust(cav, (ID_FELT,) + BRICKS)
    rough = 0.04 * atlas.noise(c, 13, 20.0)
    rough[c.mid == ID_GLASS] *= 0.25               # glass keeps to its 0.05-0.12
    path = os.path.join(out_dir, ASSET)
    written = [
        atlas.save(atlas.orm(c, SURFACE, rough, 0.5 * cav), path + "_orm.png"),
        atlas.save(atlas.normal_map(c, flat_ids=(ID_GLASS,)), path + "_normal.png"),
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
