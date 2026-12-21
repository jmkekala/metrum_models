# SPDX-License-Identifier: GPL-3.0-or-later

"""Albedo, ORM, normal and emission atlas, and shared layout, for
terassulatto_sheet_hall.

Run standalone to bake the textures into export/:

    python3 facade_atlas.py export

build.py imports this module for every number the mesh and the atlas share
(plan, heights, openings, band rows, region rectangles), so a change here
cannot leave the UVs pointing at the wrong artwork. Importing it only defines
those constants; the painting runs when paint() is called. Rasterising is
scripts/atlas.py's; dirt, rust, soot and faded paint are
scripts/weathering.py's fields, placed by weather() below.

A trim sheet, 1024 px. Rows from the bottom, the first five full width and
wrapping in U every 16 m (64 ribs of 0.25 m):

    y    4 ..  260   CLAD    z 0 .. 4.0 m at 64 px/m: concrete kerb, base
                             flashing, vertical trapezoidal sheet, end lap at
                             the top. Walls above 4 m sample its rows 0.5 ..
                             4.0 again, so every 3.5 m of wall has its lap
    y  268 ..  332   BAND    the pale sheet band under every eave, 1.0 m
    y  340 ..  436   RIBBON  the glazing ribbon, 1.5 m
    y  444 ..  463.2 EAVE    the eave fascia with its gutter (PIPE_STRIP)
    y  472 ..  592   ROOF    roof sheet: U at 64 px/m, V the slope from eave
                             to ridge whatever its length (17-23 px/m)
    y  604 .. 1020   unique  doors, windows, scrap, filter, furnace box, stack
                             and duct, concrete, felt, sign, floors, patches
"""

import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "scripts"))
import atlas  # noqa: E402
import door_floor as DF  # noqa: E402
import glazing  # noqa: E402
import lettering  # noqa: E402
import weathering  # noqa: E402

ASSET = "terassulatto_sheet_hall"
ATLAS = 1024
PPM = 64.0
PAD = 2

# ==================================================================== plan
# Metres, build frame: x across, left to right from the street, y from the
# front to the rear. Everything lies inside 0 .. 42 by 0 .. 26.
# Melt hall: ridge along x
HX0, HX1, HY0, HY1 = 6.0, 30.0, 12.0, 25.6
H_EAVE = 13.5
H_OV = 0.40             # front and rear eaves
# Finishing bay: ridge along x
BX0, BX1, BY0, BY1 = 12.0, 41.7, 2.0, 12.0
B_EAVE = 7.5
B_OV = 0.40
RAKE = 0.30
TAN = 0.125             # 1:8, both roofs
ROOF_T = 0.30           # the roof slabs' vertical thickness: the eave fascia
LID_INTO = 0.10         # the walls run this far up into the slabs
# Office strip, two storeys, flat roof behind a parapet
OX0, OX1, OY0, OY1 = 0.0, 12.0, 0.5, 7.0
O_TOP, O_DECK, O_PARAPET = 7.0, 6.55, 0.20
STOREY = 3.2
# the cladding
Z_KERB, Z_CLEAN, CLAD_H = 0.45, 0.50, 4.0
REPEAT = CLAD_H - Z_CLEAN       # 3.5 m of clean sheet
BAND_H = 1.0
RIBBON_H = 1.5
# furnace box on the melt hall's roof, over the second frame
FX0, FX1, FY0, FY1 = 12.0, 18.0, 15.8, 21.8
F_FOOT, F_TOP, F_CAP, F_CAP_OV = 14.0, 17.5, 0.18, 0.12
# filter house: body on hoppers and legs
GX0, GX1, GY0, GY1 = 0.8, 4.8, 8.6, 16.6
G_Z0, G_TOP = 4.3, 10.5
# stack
SX, SY, S_R, S_FOOT, S_TOP = 2.7, 23.4, 0.60, 0.5, 22.0
S_FLANGES = (4.8, 9.1, 13.4, 17.7)
S_DECK = 17.7
# scrap yard: three bays along the rear edge, a loader lane before them
YX0, YX1, YY0, YY1 = 30.0, 42.0, 19.2, 26.0
Y_WALL, Y_H = 0.30, 2.8

# ================================================================ openings
# kind -> (width, height)
OPENINGS = {
    "win": (1.8, 1.4), "win_b": (1.8, 1.4), "entry": (1.9, 2.5), "man": (1.0, 2.15),
    "load": (4.0, 4.5), "scrap": (4.5, 5.0), "vent": (1.8, 1.2),
}
REVEAL = {"win": 0.12, "win_b": 0.12, "entry": 0.60, "man": 0.12, "load": 0.30,
          "scrap": 0.30, "vent": 0.08, "ribbon": 0.12}
LEAF = {"entry": (1.0, 2.1), "man": (0.86, 2.08), "load": (4.0, 4.5), "scrap": (4.5, 5.0)}
# The openings of the walls that LOD3 takes from one painted picture each
# (FAR): (kind, centre in plan along the wall, sill); a ribbon has its two ends.
WIN_G, WIN_U = 0.9, STOREY + 0.9
Z_BR = B_EAVE - BAND_H - RIBBON_H       # the finishing bay's ribbon
ENTRY_X, LOAD_Y, MAN_Y, SCRAP_Y = 10.4, 5.6, 9.5, 15.5
ITEMS = {
    "office_front": [("win" if i % 2 else "win_b", 1.6 + 2.2 * i, WIN_G) for i in range(4)]
    + [("win_b" if i % 3 else "win", 1.6 + 2.2 * i, WIN_U) for i in range(5)]
    + [("entry", ENTRY_X, 0.0)],
    "office_left": [("win", 2.2, WIN_G), ("win_b", 5.2, WIN_G), ("win_b", 2.2, WIN_U),
                    ("win", 5.2, WIN_U)],
    "bay_front": [("ribbon", (13.6, 25.6), Z_BR), ("ribbon", (28.1, 40.1), Z_BR),
                  ("vent", 19.6, 1.1), ("vent", 34.1, 1.1)],
    "bay_right": [("load", LOAD_Y, 0.0), ("man", MAN_Y, 0.0)],
    "hall_right": [("scrap", SCRAP_Y, 0.0)],
}
SIGN_X, SIGN_Z = 9.9, 6.34      # the sign's centre and foot
LAMPS = {"office_front": [(ENTRY_X, 2.90, 0.42)],           # centre, foot, width
         "bay_right": [(LOAD_Y, 4.95, 0.60), (MAN_Y, 2.45, 0.42)],
         "hall_right": [(SCRAP_Y, 5.45, 0.60)]}
LEAF_X = 0.10           # the entry leaf's left side, from the opening's

# =================================================================== atlas
CLAD_Y0 = 4.0
BAND_Y0 = 268.0
RIB_Y0 = 340.0
EAVE_Y0, EAVE_ROWS = 444.0, ROOF_T * PPM
ROOF_Y0, ROOF_ROWS = 472.0, 120.0
UNI_Y = 604.0
GUTTER_PX = 11
PIPE_STRIP = (EAVE_Y0 + EAVE_ROWS - GUTTER_PX + 2.5, EAVE_Y0 + EAVE_ROWS - 2.5)

# name -> (x, y, w, h, px per metre)
R = {
    "load": (4, 604, 80, 180, 40),              # half the door, mirrored
    "scrap": (92, 604, 90, 200, 40),           # half the door, mirrored
    "heap_a": (274, 604, 148, 248, 40),
    "heap_b": (430, 604, 148, 248, 40),
    "filter": (586, 604, 160, 248, 40),
    "fbox": (754, 604, 240, 140, 40),
    "stack": (4, 914, 128, 106, 24),            # U: once round; V: flange to flange
    "duct": (140, 910, 126, 110, 27.5),         # U: once round; V: 4 m of its run
    "conc": (274, 860, 160, 112, 40),
    "felt": (442, 860, 192, 104, 16),
    "man": (642, 860, 64, 137.6, 64),
    "entry": (754, 752, 121.6, 160, 64),
    "win": (884, 752, 115.2, 89.6, 64),
    "win_b": (884, 850, 115.2, 89.6, 64),
    "hopper": (714, 920, 56, 52, 14),
    "fan": (786, 920, 52, 52, 21),
    "sign": (274, 980, 230.4, 32, 64),
    "glow": (512, 996, 115.2, 21.6, 48),
    "vent": (884, 948, 72, 48, 40),
}
# LOD3's pictures of whole walls, composed from the finished atlas by far():
# wall -> (x, y, w, h, metres of wall along s, metres up from the ground). The
# finishing bay's front is its left half, mirrored; the office's rear wall
# borrows the left one's.
FAR = {
    "office_front": (4, 824, 120, 60, OX1 - OX0, O_TOP),
    "bay_front": (134, 824, 132, 60, (BX1 - BX0) / 2.0, B_EAVE + LID_INTO),
    "office_left": (192, 604, 74, 58, OY1 - OY0, O_TOP),
    "bay_right": (192, 670, 74, 58, BY1 - BY0, B_EAVE - BAND_H),
    "hall_right": (192, 736, 74, 78, HY1 - HY0, H_EAVE - BAND_H),
}
FLOORS = {
    "entry": DF.Floor(714.0, 980.0, 1.9, REVEAL["entry"], tread=0.6),
    "man": DF.Floor(642.0, 1004.0, 1.0, REVEAL["man"]),
    "load": DF.Floor(4.0, 897.0, 4.0, REVEAL["load"], ppm=32.0),
    "scrap": DF.Floor(140.0, 892.0, 4.5, REVEAL["scrap"], ppm=32.0),
}
_CELLS = ([(514 + 20 * i, 973) for i in range(6)] + [(1003, 604 + 20 * i) for i in range(7)]
          + [(964 + 20 * i, 948 + 20 * j) for j in range(3) for i in range(3)])
PATCH_NAMES = ("blank", "soffit", "reveal", "sill", "conc", "coping", "trim", "steel",
               "soot", "rim", "motor", "fan_steel", "roof_dark", "lamp_body", "lens",
               "canopy", "filter_top", "reveal_dark", "duct_flange", "pipe", "vent_cap", "jamb")
PATCHES = {n: (float(x), float(y), 16.0, 16.0) for n, (x, y) in zip(PATCH_NAMES, _CELLS)}

SIGN = "TERÄSVALIMO"

# ----------------------------------------------------------- material ids
(ID_BLANK, ID_CLAD, ID_KERB, ID_BAND, ID_TRIM, ID_FRAME, ID_GLASS, ID_ROOF,
 ID_GUTTER, ID_DOOR, ID_DOOR_FR, ID_HANDLE, ID_DARK, ID_CONC, ID_STEEL,
 ID_FILTER, ID_PANEL, ID_STACK, ID_DUCT, ID_FELT, ID_SIGN, ID_INK, ID_SOFFIT,
 ID_FLOOR, ID_LAMP, ID_GLOW, ID_MOTOR, ID_SOOT, ID_S_RUST, ID_S_RUST2,
 ID_S_GREY, ID_S_BRIGHT, ID_S_DARK, ID_S_PAINT, ID_S_PAINT2, ID_YARD_DOOR) = range(36)

# (roughness, metallic): painted sheet is mostly dielectric
SURFACE = {
    ID_BLANK: (0.95, 0.0), ID_CLAD: (0.56, 0.08), ID_KERB: (0.90, 0.0),
    ID_BAND: (0.54, 0.08), ID_TRIM: (0.50, 0.12), ID_FRAME: (0.46, 0.20),
    ID_GLASS: (glazing.ROUGHNESS, 0.0), ID_ROOF: (0.66, 0.08),
    ID_GUTTER: (0.48, 0.60), ID_DOOR: (0.52, 0.06), ID_DOOR_FR: (0.50, 0.10),
    ID_HANDLE: (0.35, 0.80), ID_DARK: (0.94, 0.0), ID_CONC: (0.90, 0.0),
    ID_STEEL: (0.60, 0.25), ID_FILTER: (0.55, 0.15), ID_PANEL: (0.56, 0.08),
    ID_STACK: (0.66, 0.35), ID_DUCT: (0.60, 0.30), ID_FELT: (0.92, 0.0),
    ID_SIGN: (0.45, 0.05), ID_INK: (0.45, 0.0), ID_SOFFIT: (0.72, 0.0),
    ID_FLOOR: DF.SURFACE, ID_LAMP: (0.30, 0.0), ID_GLOW: (0.60, 0.10),
    ID_MOTOR: (0.52, 0.10), ID_SOOT: (0.96, 0.0),
    ID_S_RUST: (0.86, 0.15), ID_S_RUST2: (0.88, 0.10), ID_S_GREY: (0.58, 0.55),
    ID_S_BRIGHT: (0.40, 0.75), ID_S_DARK: (0.95, 0.0), ID_S_PAINT: (0.62, 0.10),
    ID_S_PAINT2: (0.62, 0.10), ID_YARD_DOOR: (0.60, 0.15),
}

# ---------------------------------------------------------------- palettes
VARIANTS = {
    # dark brown sheet, a pale band
    "dark_brown": {"clad": (80, 65, 54), "band": (192, 186, 170), "roof": (66, 64, 62),
                   "trim": (60, 49, 42), "door": (120, 110, 96), "panel": (98, 74, 58),
                   "yard_door": (84, 80, 74)},
    # brick-red sheet, a blue-grey band
    "brick_red": {"clad": (112, 64, 54), "band": (136, 148, 158), "roof": (62, 64, 66),
                  "trim": (78, 84, 90), "door": (104, 116, 126), "panel": (98, 58, 50),
                  "yard_door": (82, 88, 94)},
    # weathered light grey sheet, the furnace box a muted red panel
    "light_grey": {"clad": (160, 160, 154), "band": (118, 122, 122), "roof": (76, 78, 78),
                   "trim": (92, 94, 94), "door": (126, 66, 54), "panel": (136, 74, 60),
                   "yard_door": (98, 96, 90)},
}
DEFAULT_VARIANT = "dark_brown"

FIXED = {
    ID_BLANK: (52, 52, 52), ID_KERB: (146, 143, 136), ID_FRAME: (128, 131, 130),
    ID_GLASS: glazing.BASE, ID_GUTTER: (134, 137, 137), ID_HANDLE: (150, 150, 148),
    ID_DARK: (30, 30, 30), ID_CONC: (152, 149, 141), ID_STEEL: (104, 106, 104),
    ID_FILTER: (158, 162, 158), ID_STACK: (72, 68, 65), ID_DUCT: (112, 104, 96),
    ID_FELT: (92, 92, 90), ID_SIGN: (42, 45, 48), ID_INK: (216, 210, 196),
    ID_SOFFIT: (128, 128, 124), ID_FLOOR: DF.COLOUR, ID_LAMP: (182, 175, 156),
    ID_GLOW: (120, 66, 38), ID_MOTOR: (70, 92, 96), ID_SOOT: (26, 25, 24),
    ID_S_RUST: (112, 70, 48), ID_S_RUST2: (84, 56, 42), ID_S_GREY: (118, 118, 116),
    ID_S_BRIGHT: (176, 178, 178), ID_S_DARK: (54, 48, 43), ID_S_PAINT: (72, 88, 104),
    ID_S_PAINT2: (150, 126, 70),
}

# Glass is the neutral mask; the lamps and the furnace box's louvre strip are
# luminous fixtures in their own colours, the strip dim.
EMIT = {ID_GLASS: (255, 255, 255), ID_LAMP: (255, 206, 138), ID_GLOW: (126, 52, 14)}
RIBBON_NIGHT = 0.42     # the melt hall's ribbon, linear, against an office window
# Linear RGB: industrial lamps, as the catalog's other works buildings.
LIT_FACTOR = (1.0, 0.88, 0.72)

BAND_IDS = {
    "CLAD": ((0, 264), {ID_CLAD, ID_KERB, ID_TRIM}),
    "BAND": ((266, 334), {ID_BAND, ID_TRIM}),
    "RIBBON": ((338, 438), {ID_FRAME, ID_GLASS}),
    "EAVE": ((442, 465), {ID_TRIM, ID_GUTTER}),
    "ROOF": ((470, 594), {ID_ROOF, ID_TRIM}),
}

# ---------------------------------------------------------------- relief, metres
RIB = 16.0              # px at 64 px/m: a rib every 0.25 m
RIB_H = 0.035
GUTTER_R = 0.070


# ================================================================ helpers
def sheet(c, x0, x1, y0, y1, mid, seed, period=RIB, k=1.0, cover=4, wrap=None, origin=0.0):
    """Trapezoidal sheet, ribs upright: a crown over 5/16 of the period on
    sloping flanks, the pan in the crown's lee, a side lap every *cover* ribs
    and each sheet its own faint tone. *k* scales the relief of a region
    painted at another density, so its slopes stay physical."""
    sy, sx, Y, X = c.field(x0, x1, y0, y1)
    x = (X - origin) / period * 16.0
    xm = np.mod(x, 16.0)
    rib = np.where(xm < 8.0, np.minimum(np.clip(xm / 1.8, 0, 1), np.clip((8.0 - xm) / 1.8, 0, 1)),
                   0.0)
    n = np.floor(x / (16.0 * cover)).astype(np.int64)
    if wrap:
        n %= wrap
    tone = 1.0 + 0.06 * (atlas.hash_unit(seed, n) - 0.5)
    foot = ((xm >= 8.0) & (xm < 9.2)) | (xm >= 15.0)
    lap = (np.mod(x, 16.0 * cover) >= 6.4) & (np.mod(x, 16.0 * cover) < 8.0)
    pan = xm >= 8.0
    shade = np.where(foot, tone * 0.86, np.where(pan, tone * 0.95, tone))
    shade = np.where(lap, shade * 0.88, shade)
    c.mid[sy, sx], c.shade[sy, sx] = mid, shade
    c.ao[sy, sx] = np.where(foot | lap, 0.84, np.where(pan, 0.94, 1.0))
    c.height[sy, sx] = RIB_H * k * rib


def bled(name):
    x, y, w, h = R[name][:4]
    return x - PAD, x + w + PAD, y - PAD, y + h + PAD


# ================================================================== bands
def paint_clad(c):
    """Kerb, base flashing and 3.5 m of sheet; the end lap at the top is the
    only feature that repeats up the wall, as real sheet lengths do."""
    y0 = CLAD_Y0
    sheet(c, 0, ATLAS, y0, y0 + CLAD_H * PPM + PAD, ID_CLAD, 11, wrap=16)
    top = y0 + CLAD_H * PPM
    c.mul(0, ATLAS, top - 3.0, top - 1.6, 0.80, ao=0.84)
    c.lift(0, ATLAS, top - 1.6, top + PAD, 0.003)
    sy, sx, Y, X = c.field(0, ATLAS, top - 6.5, top - 4.5)       # its fasteners
    c.shade[sy, sx] *= np.where(np.abs(np.mod(X, RIB) - 12.0) < 0.8, 0.72, 1.0)
    k1 = y0 + Z_KERB * PPM
    c.paint(0, ATLAS, 0, k1, ID_KERB, 1.0, 1.0, height=0.0)
    sy, sx, Y, X = c.field(0, ATLAS, 0, k1)
    c.shade[sy, sx] *= np.where(np.mod(X, 256.0) < 1.0, 0.82, 1.0)       # joints every 4 m
    c.paint(0, ATLAS, k1, y0 + Z_CLEAN * PPM, ID_TRIM, 1.0, 0.95, height=0.02)
    c.mul(0, ATLAS, k1 - 2.0, k1, 0.78, ao=0.8)


def paint_band(c):
    y0, h = BAND_Y0, BAND_H * PPM
    sheet(c, 0, ATLAS, y0 - PAD, y0 + h + PAD, ID_BAND, 23, wrap=16)
    c.paint(0, ATLAS, y0 - PAD, y0 + 3.5, ID_TRIM, 1.0, 1.0, height=0.02)    # drip flashing
    c.mul(0, ATLAS, y0 - PAD, y0 + 0.8, 0.80, ao=0.85)
    for i, f in enumerate((0.90, 0.84, 0.78)):                                # under the soffit
        a = y0 + h - 9 + 3 * i
        c.mul(0, ATLAS, a, a + (3 if i < 2 else 3 + PAD), f, ao=f)


def paint_ribbon(c):
    """The hall's daylight ribbon: lights a metre wide in steel sections, a
    post every 2 m, a transom a third of the way down."""
    y0, h = RIB_Y0, RIBBON_H * PPM
    c.paint(0, ATLAS, y0 - PAD, y0 + h + PAD, ID_FRAME, 1.0, 1.0, height=0.03)
    for i in range(16):
        x = 64.0 * i
        a, b = x + (4.0 if i % 2 == 0 else 1.5), x + 64.0 - (4.0 if i % 2 else 1.5)
        for r0, r1 in ((y0 + 5.0, y0 + 60.0), (y0 + 63.0, y0 + h - 5.0)):
            c.paint(a, b, r0, r1, ID_GLASS, 1.0, 0.9, height=0.0)
            c.mul(a, b, r1 - 2.5, r1, 1.0, ao=0.7)


def paint_eave(c):
    y0, top = EAVE_Y0, EAVE_Y0 + EAVE_ROWS
    c.paint(0, ATLAS, y0 - PAD, top + PAD, ID_TRIM, 1.0, 1.0, height=0.0)
    gh = float(GUTTER_PX)
    g0 = top - gh
    c.paint(0, ATLAS, g0, top + PAD, ID_GUTTER, 1.0, 1.0)
    sy, sx, Y, _ = c.field(0, ATLAS, g0, top)
    u = 2.0 * (Y - g0) / gh - 1.0
    c.height[sy, sx] = GUTTER_R * np.sqrt(np.clip(1.0 - u * u, 0.0, 1.0))
    c.paint(0, ATLAS, g0, g0 + 1, ID_GUTTER, 0.82, 0.86)
    for k, f in enumerate((0.84, 0.90, 0.95)):
        c.mul(0, ATLAS, g0 - 1 - k, g0 - k, f, ao=0.86)
    sy, sx, _, X = c.field(0, ATLAS, g0 + 1, top)
    hang = (X % 64.0) < 2.0
    c.shade[sy, sx] = np.where(hang, c.shade[sy, sx] * 0.84, c.shade[sy, sx])


def paint_roof(c):
    """Roof sheet, V from the eave to the ridge on either roof: only ribs, the
    drip line, a lap at mid-slope and the ridge flashing, so the stretch
    between the two slopes' lengths does not show."""
    y0, h = ROOF_Y0, ROOF_ROWS
    sheet(c, 0, ATLAS, y0 - PAD, y0 + h + PAD, ID_ROOF, 37, wrap=16)
    c.mul(0, ATLAS, y0 - PAD, y0 + 1.0, 0.85)
    c.mul(0, ATLAS, y0 + 0.5 * h - 1.0, y0 + 0.5 * h, 0.80, ao=0.86)
    r0 = y0 + h - 4.5
    c.paint(0, ATLAS, r0, y0 + h + PAD, ID_TRIM, 1.0, 1.0, height=0.03)
    c.mul(0, ATLAS, r0 - 1.0, r0, 0.78, ao=0.84)


# ================================================================ openings
def paint_window(c, name, split, F=4.0, S=3.0):
    """An office window: a steel-grey frame, one casement split off at *split*
    of the width, glass."""
    x, y, w, h, _ = R[name]
    c.paint(x - PAD, x + w + PAD, y - PAD, y + h + PAD, ID_FRAME, 1.0, 1.0, height=0.0)
    c.bevel(x, x + w, y, y + h, 0.03, 1.0)
    xm = x + F + split * (w - 2 * F)
    for a, b in ((x + F, xm - 2.0), (xm + 2.0, x + w - F)):
        c.mul(a - 0.8, b + 0.8, y + F - 0.8, y + h - F + 0.8, 0.70)
        c.paint(a, b, y + F, y + h - F, ID_FRAME, 1.0, 1.0, height=0.022)
        c.paint(a + S, b - S, y + F + S, y + h - F - S, ID_GLASS, 1.0, 0.92, height=0.0)


def paint_entry(c):
    """The office entrance: a glazed leaf 1.0 x 2.1 m with a solid lower
    panel, a side light, and a transom rail with lights over both."""
    x, y, w, h, p = R["entry"]
    c.paint(x - PAD, x + w + PAD, y - PAD, y + h + PAD, ID_DOOR_FR, 1.0, 1.0, height=0.03)
    lw, lh = LEAF["entry"]
    a, b = x + LEAF_X * p, x + (LEAF_X + lw) * p
    y0, y1 = y + DF.T * p, y + lh * p
    c.paint(a, b, y0, y1, ID_DOOR, 1.0, 1.0, height=0.015)
    c.mul(a, a + 1, y0, y1, 0.55, ao=0.7)
    c.mul(b - 1, b, y0, y1, 0.55, ao=0.7)
    c.mul(a, b, y1 - 1, y1, 0.55, ao=0.7)
    c.paint(a + 8, b - 8, y + 0.85 * p, y1 - 9, ID_GLASS, 1.0, 0.92, height=0.0)
    c.bevel(a + 8, b - 8, y0 + 8, y + 0.70 * p, 0.022, 1.5, base=0.010)
    c.stroke((b - 5, y + 0.90 * p), (b - 5, y + 1.25 * p), 2.0, ID_HANDLE, 1.0, height=0.05)
    s0, s1 = b + 5, x + w - 5
    c.paint(s0, s1, y + 0.35 * p, y1 - 3, ID_GLASS, 1.0, 0.92, height=0.0)
    t0, t1 = y1 + 6, y + h - 5
    c.paint(a, b, t0, t1, ID_GLASS, 1.0, 0.92, height=0.0)
    c.paint(s0, s1, t0, t1, ID_GLASS, 1.0, 0.92, height=0.0)
    c.mul(x - PAD, x + w + PAD, y - PAD, y + 2, 0.75, ao=0.8)


def paint_man(c):
    x, y, w, h, p = R["man"]
    c.paint(x - PAD, x + w + PAD, y - PAD, y + h + PAD, ID_DOOR_FR, 1.0, 1.0, height=0.03)
    lw, lh = LEAF["man"]
    a, b = x + (w - lw * p) / 2, x + (w + lw * p) / 2
    y0, y1 = y + DF.T * p, y + lh * p
    c.paint(a, b, y0, y1, ID_DOOR, 1.0, 1.0, height=0.015)
    for r in ((a, a + 1, y0, y1), (b - 1, b, y0, y1), (a, b, y1 - 1, y1)):
        c.mul(*r, 0.55, ao=0.7)
    gx = (a + b) / 2
    c.paint(gx - 8, gx + 8, y + 1.42 * p, y + 1.85 * p, ID_DOOR_FR, 1.0, 1.0, height=0.022)
    c.paint(gx - 6, gx + 6, y + 1.45 * p, y + 1.82 * p, ID_GLASS, 1.0, 0.92, height=0.0)
    c.paint(a + 2, b - 2, y0 + 1, y0 + 12, ID_STEEL, 1.0, 1.0, height=0.017)     # kick plate
    c.stroke((b - 9, y + 1.03 * p), (b - 4, y + 1.03 * p), 2.0, ID_HANDLE, 1.0, height=0.05)


def paint_load(c):
    """Half the loading door, the meeting line its right edge: a sectional
    overhead door of nine 0.5 m panels in a steel surround, a row of lights in
    the fourth, a rubber seal on the floor."""
    x, y, w, h, p = R["load"]
    c.paint(x - PAD, x + w + PAD, y - PAD, y + h + PAD, ID_DOOR, 1.0, 1.0, height=0.0)
    for i in range(9):
        a = y + 0.5 * i * p
        tone = 1.0 + 0.05 * (atlas.hash_unit(5, i) - 0.5)
        c.mul(x, x + w + PAD, a, a + 0.5 * p, tone)
        for j in range(1, 3):                                   # pressed lines
            b = a + p * j / 6.0
            c.lift(x, x + w + PAD, b - 0.6, b + 0.6, -0.004)
            c.mul(x, x + w + PAD, b - 0.5, b + 0.5, 0.93)
        c.mul(x, x + w + PAD, a - 0.7, a + 0.7, 0.62, ao=0.75)
        c.lift(x, x + w + PAD, a - 0.7, a + 0.7, -0.008)
    a = y + 1.5 * p
    for u in (0.30, 1.10):
        gx = x + u * p
        c.rounded_rect(gx - 1.5, a + 3.5, 0.70 * p + 3, 13, 2, ID_DOOR_FR, 1.0, height=0.012)
        c.rounded_rect(gx, a + 5, 0.70 * p, 10, 1.2, ID_GLASS, 1.0, 0.92, height=0.0)
    c.paint(x - PAD, x + 4.5, y - PAD, y + h + PAD, ID_STEEL, 0.85, 0.95, height=0.03)
    c.paint(x - PAD, x + w + PAD, y + h - 3.5, y + h + PAD, ID_STEEL, 0.80, 0.9, height=0.03)
    c.paint(x + 4.5, x + w + PAD, y - PAD, y + 2.4, ID_DARK, 1.0, 0.9, height=0.0)


def paint_scrap_door(c):
    """Half the scrap door, mirrored at its right edge: a pair of sliding
    leaves of flat plate on a welded frame, dented and rusty at the foot."""
    x, y, w, h, p = R["scrap"]
    c.paint(x - PAD, x + w + PAD, y - PAD, y + h + PAD, ID_YARD_DOOR, 1.0, 1.0, height=0.0)
    sy, sx, Y, X = c.field(x, x + w + PAD, y, y + h)
    k = np.floor((X - x) / (0.45 * p)).astype(np.int64)
    c.shade[sy, sx] *= 1.0 + 0.08 * (atlas.hash_unit(7, k) - 0.5)
    c.shade[sy, sx] *= np.where(np.mod(X - x, 0.45 * p) < 0.9, 0.82, 1.0)
    F = 0.14 * p
    for r in ((x, x + F, y, y + h), (x + w - F, x + w + PAD, y, y + h), (x, x + w + PAD, y, y + F),
              (x, x + w + PAD, y + h - F, y + h + PAD),
              (x, x + w + PAD, y + 0.48 * h, y + 0.48 * h + F)):
        c.mul(r[0] - 1.5, r[1] + 1.5, r[2] - 1.5, r[3] + 1.5, 0.86, ao=0.85)
    for r in ((x - PAD, x + F, y - PAD, y + h + PAD), (x + w - F, x + w + PAD, y - PAD, y + h + PAD),
              (x, x + w, y - PAD, y + F), (x, x + w, y + h - F, y + h + PAD),
              (x, x + w, y + 0.48 * h, y + 0.48 * h + F)):
        c.paint(*r, ID_YARD_DOOR, 1.06, 1.0, height=0.05)
    c.paint(x + w - 1.6, x + w + PAD, y - PAD, y + h + PAD, ID_DARK, 1.0, 0.7, height=0.0)
    c.paint(x - PAD, x + w + PAD, y - PAD, y + 2, ID_DARK, 1.0, 0.8, height=0.0)


# ================================================================== scrap
def paint_heap(c, name, seed, kinds, n=1500):
    """A scrap heap from above: a dark ground under plates, sections, bars and
    turnings thrown every way, from *kinds* (id, weight). Bent sheet catches
    the light because its height is its own, not because it is painted lit."""
    x, y, w, h, p = R[name]
    k = p / PPM
    a, b, y0, y1 = bled(name)
    c.paint(a, b, y0, y1, ID_S_DARK, 1.0, 0.75, height=0.0)
    rs = np.random.RandomState(seed)
    ids = [i for i, _ in kinds]
    pr = np.array([v for _, v in kinds], float)
    pr /= pr.sum()
    for t in range(n):
        cx, cy = rs.uniform(a, b), rs.uniform(y0, y1)
        big = 1.0 - 0.6 * t / n                         # the largest lie lowest
        form = rs.rand()
        if form < 0.45:
            ln, wd = rs.uniform(5, 17) * big, rs.uniform(3, 9) * big       # plate
        elif form < 0.80:
            ln, wd = rs.uniform(8, 26) * big, rs.uniform(1.2, 2.4)         # bar, section
        else:
            ln, wd = rs.uniform(2, 5), rs.uniform(1.2, 3)                  # offcut
        th = rs.uniform(0, math.pi)
        ct, st = math.cos(th), math.sin(th)
        r = math.hypot(ln, wd) / 2 + 1
        mid = ids[rs.choice(len(ids), p=pr)]
        lift = (0.01 + 0.09 * rs.rand()) * k
        tilt = rs.uniform(-0.05, 0.05) * k
        tone = rs.uniform(0.82, 1.22)
        sy, sx, Y, X = c.field(max(a, cx - r - 1), min(b, cx + r + 1),
                               max(y0, cy - r - 1), min(y1, cy + r + 1))
        if Y.size == 0:
            continue
        u, v = (X - cx) * ct + (Y - cy) * st, -(X - cx) * st + (Y - cy) * ct
        halo = (np.abs(u) <= ln / 2 + 1.0) & (np.abs(v) <= wd / 2 + 1.0)
        c.shade[sy, sx] = np.where(halo, c.shade[sy, sx] * 0.80, c.shade[sy, sx])
        hit = (np.abs(u) <= ln / 2) & (np.abs(v) <= wd / 2)
        c.mid[sy, sx] = np.where(hit, mid, c.mid[sy, sx])
        c.shade[sy, sx] = np.where(hit, tone, c.shade[sy, sx])
        c.ao[sy, sx] = np.where(hit, 0.80 + 0.2 * t / n, c.ao[sy, sx])
        c.height[sy, sx] = np.where(hit, lift + tilt * u / max(ln, 1), c.height[sy, sx])


# ============================================================ gas cleaning
def paint_filter(c):
    """4 m of the filter house's side: plate panels a metre wide between
    upright stiffeners, two level ones, an inspection door in the third."""
    x, y, w, h, p = R["filter"]
    k = p / PPM
    a, b, y0, y1 = bled("filter")
    sy, sx, Y, X = c.field(a, b, y0, y1)
    u, z = (X - x) / p, (Y - y) / p
    c.mid[sy, sx] = ID_FILTER
    pu, pz = np.floor(u).astype(np.int64), np.floor(z / 2.05).astype(np.int64)
    shade = 1.0 + 0.07 * (atlas.hash_unit(3, pu + 9, pz + 9) - 0.5)
    ao = np.ones(Y.shape, np.float32)
    height = np.zeros(Y.shape, np.float32)
    du = np.abs(u - np.round(u))
    dz = np.abs(z - 2.05 * np.round(z / 2.05))
    for d, hw in ((du, 0.045), (dz, 0.05)):
        near = (d >= hw) & (d < hw + 0.05)
        shade = np.where(near, shade * 0.82, shade)
        ao = np.where(near, 0.82, ao)
    rib = (du < 0.045) | (dz < 0.05)
    shade = np.where(rib, 1.03, shade)
    ao = np.where(rib, 1.0, ao)
    height = np.where(rib, 0.07 * k, height)
    # light breaks across each panel: pressed folds every 0.34 m
    fold = np.abs(np.mod(z, 0.34) - 0.17) < 0.015
    height = np.where(fold & ~rib, 0.012 * k, height)
    shade = np.where(fold & ~rib, shade * 0.94, shade)
    c.shade[sy, sx], c.ao[sy, sx], c.height[sy, sx] = shade, ao, height
    dx = x + 2.2 * p
    c.paint(dx, dx + 0.6 * p, y + 2.3 * p, y + 3.7 * p, ID_FILTER, 0.86, 0.9, height=0.05 * k)
    c.paint(dx + 2, dx + 0.6 * p - 2, y + 2.3 * p + 2, y + 3.7 * p - 2, ID_FILTER, 1.0, 1.0,
            height=0.06 * k)
    c.stroke((dx + 4, y + 2.8 * p), (dx + 4, y + 3.15 * p), 1.6, ID_DARK, 1.0)


def paint_hopper(c):
    a, b, y0, y1 = bled("hopper")
    x, y, w, h, p = R["hopper"]
    c.paint(a, b, y0, y1, ID_FILTER, 0.86, 0.9, height=0.0)
    for f in (0.33, 0.66):
        r = y + f * h
        c.mul(a, b, r - 2, r, 0.78, ao=0.8)
        c.paint(a, b, r, r + 2, ID_FILTER, 0.95, 1.0, height=0.02)
    for i in range(1, 4):
        u = x + w * i / 4
        c.mul(u - 1, u + 1.5, y0, y1, 0.86)


def paint_fan(c):
    """The fan casing's side: a plate disc, a bolted ring, the shaft's boss."""
    a, b, y0, y1 = bled("fan")
    x, y, w, h, p = R["fan"]
    cx, cy = x + w / 2, y + h / 2
    c.paint(a, b, y0, y1, ID_STEEL, 0.92, 0.95, height=0.0)
    c.disc(cx, cy, 0.46 * w, ID_STEEL, 0.70, inner=0.43 * w)
    c.disc(cx, cy, 0.24 * w, ID_STEEL, 1.10, height=0.02)
    c.disc(cx, cy, 0.10 * w, ID_DARK, 1.0)
    for i in range(12):
        t = i * math.pi / 6
        c.disc(cx + 0.21 * w * math.cos(t), cy + 0.21 * w * math.sin(t), 0.9, ID_DARK, 1.0)


def paint_stack(c):
    """Once round the stack and from one flange to the next: rolled plate, a
    girth weld at mid-height and a seam that steps at it."""
    a, b, y0, y1 = bled("stack")
    x, y, w, h, p = R["stack"]
    c.paint(a, b, y0, y1, ID_STACK, 1.0, 1.0, height=0.0)
    for f in (0.0, 0.5):
        r = y + f * h
        c.paint(a, b, r - 0.7, r + 0.7, ID_STACK, 0.72, 0.9, height=0.006)
    c.paint(x + 0.30 * w, x + 0.30 * w + 1.2, y0, y + 0.5 * h, ID_STACK, 0.76, 0.9)
    c.paint(x + 0.78 * w, x + 0.78 * w + 1.2, y + 0.5 * h, y1, ID_STACK, 0.76, 0.9)


def paint_duct(c):
    """4 m of the raw gas duct, a stiffening ring every half metre."""
    a, b, y0, y1 = bled("duct")
    x, y, w, h, p = R["duct"]
    k = p / PPM
    sy, sx, Y, X = c.field(a, b, y0, y1)
    d = np.mod((Y - y) / p + 0.25, 0.5) - 0.25              # from the nearest ring
    ring = np.abs(d) < 0.055
    lee = (np.abs(d) >= 0.055) & (np.abs(d) < 0.12)
    n = np.round((Y - y) / p / 0.5).astype(np.int64) % 8
    tone = 1.0 + 0.06 * (atlas.hash_unit(19, n) - 0.5)
    c.mid[sy, sx] = ID_DUCT
    c.shade[sy, sx] = np.where(ring, 1.12, np.where(lee, 0.70, tone))
    c.ao[sy, sx] = np.where(lee, 0.72, 1.0)
    c.height[sy, sx] = np.where(ring, 0.06 * k, 0.0)


def paint_fbox(c):
    """The furnace box's side, its foot in the roof: sheet at its own density,
    trim at the corners and a girt line at mid-height."""
    x, y, w, h, p = R["fbox"]
    a, b, y0, y1 = bled("fbox")
    sheet(c, a, b, y0, y1, ID_PANEL, 53, period=0.25 * p, k=p / PPM, origin=x)
    c.mul(a, b, y + 1.95 * p - 1, y + 1.95 * p, 0.74, ao=0.82)
    for i, f in enumerate((0.90, 0.82)):
        c.mul(a, b, y + h - 6 + 3 * i, y1 if i else y + h - 3, f, ao=f)
    for e in (x - PAD, x + w - 3):                          # corner flashings
        c.paint(e, e + 3 + PAD, y0, y1, ID_TRIM, 1.0, 1.0, height=0.02)


# ================================================================== other
def paint_conc(c):
    """A 4 m panel of the scrap bays' concrete wall: form joints, tie holes,
    a chipped top arris."""
    x, y, w, h, p = R["conc"]
    a, b, y0, y1 = bled("conc")
    c.paint(a, b, y0, y1, ID_CONC, 1.0, 1.0, height=0.0)
    for f in (0.0, 1.0):
        c.mul(x + f * w - 1.0, x + f * w + 1.0, y0, y1, 0.66, ao=0.7)
    for i in range(1, 4):
        c.mul(x + i * w / 4 - 0.4, x + i * w / 4 + 0.4, y0, y1, 0.90)
    for i in range(4):
        for z in (0.6, 2.1):
            c.disc(x + (i + 0.5) * w / 4, y + z * p, 1.1, shade=0.62)
    c.mul(a, b, y + 1.4 * p, y + 1.4 * p + 0.8, 0.90)


def paint_felt(c):
    """The office's roof: felt in metre-wide lengths, a gully, a patch."""
    x, y, w, h, p = R["felt"]
    a, b, y0, y1 = bled("felt")
    c.paint(a, b, y0, y1, ID_FELT, 1.0, 1.0, height=0.0)
    sy, sx, Y, X = c.field(a, b, y0, y1)
    n = np.floor((Y - y) / p).astype(np.int64)
    c.shade[sy, sx] *= 1.0 + 0.10 * (atlas.hash_unit(31, n + 3) - 0.5)
    c.shade[sy, sx] *= np.where(np.mod(Y - y, p) < 1.0, 0.82, 1.0)
    c.paint(x + 60, x + 92, y + 30, y + 52, ID_FELT, 0.80, 1.0)
    c.disc(x + 128, y + 50, 2.4, ID_DARK, 1.0)
    for r in ((a, b, y0, y + 2), (a, b, y + h - 2, y1), (a, x + 2, y0, y1), (x + w - 2, b, y0, y1)):
        c.mul(*r, 0.74, ao=0.7)


def paint_sign(c):
    x, y, w, h, _ = R["sign"]
    c.paint(*bled("sign"), ID_SIGN, 1.0, 1.0, height=0.0)
    lettering.centred_text(c, SIGN, (x, y - 1.5, w, h), 18.0, 3.2, ID_INK, 0.26,
                           shade=1.0, height=0.006)


def paint_louvres(c):
    """The furnace box's glowing strip (heat behind sheet-steel blades) and
    the ventilators' and wall intakes' louvres."""
    for name, mid, pitch in (("glow", ID_GLOW, 5.4), ("vent", ID_STEEL, 5.0)):
        x, y, w, h, p = R[name]
        c.paint(*bled(name), ID_STEEL, 0.70, 1.0, height=0.02)
        f = 2.0 if name == "glow" else 3.0
        sy, sx, Y, X = c.field(x + f, x + w - f, y + f, y + h - f)
        t = np.mod(Y - y - f, pitch) / pitch
        if name == "glow":
            lit = t < 0.55
            c.mid[sy, sx] = np.where(lit, mid, ID_DARK)
            hot = 0.55 + 0.45 * np.sin(np.pi * np.clip((X - x) / w, 0, 1)) ** 0.7
            c.shade[sy, sx] = np.where(lit, hot, 1.0)
            c.height[sy, sx] = np.where(lit, 0.0, 0.02)
        else:
            c.mid[sy, sx] = ID_STEEL
            c.shade[sy, sx] = np.where(t < 0.35, 0.34, 0.80 + 0.25 * t)
            c.ao[sy, sx] = np.where(t < 0.35, 0.5, 1.0)
            c.height[sy, sx] = 0.02 * t


PATCH_SPEC = {
    "blank": (ID_BLANK, 1.0, 1.0), "soffit": (ID_SOFFIT, 0.80, 0.75),
    "reveal": (ID_TRIM, 0.95, 0.85), "sill": (ID_TRIM, 1.12, 1.0), "conc": (ID_CONC, 1.0, 1.0),
    "coping": (ID_TRIM, 1.12, 1.0), "trim": (ID_TRIM, 1.0, 1.0), "steel": (ID_STEEL, 1.0, 0.95),
    "soot": (ID_SOOT, 1.0, 0.5), "rim": (ID_STACK, 0.72, 0.9), "motor": (ID_MOTOR, 1.0, 1.0),
    "fan_steel": (ID_STEEL, 0.92, 0.95), "roof_dark": (ID_ROOF, 0.90, 1.0),
    "lamp_body": (ID_STEEL, 0.70, 1.0), "lens": (ID_LAMP, 1.0, 1.0),
    "canopy": (ID_TRIM, 1.0, 1.0), "filter_top": (ID_FILTER, 0.88, 1.0),
    "reveal_dark": (ID_STEEL, 0.55, 0.7), "duct_flange": (ID_DUCT, 0.92, 0.95),
    "pipe": (ID_DUCT, 1.10, 1.0), "vent_cap": (ID_STEEL, 0.90, 1.0),
    "jamb": (ID_FRAME, 0.72, 0.75),
}


# ================================================================== checks
def check_regions():
    rects = {n: v[:4] for n, v in R.items()}
    rects.update(PATCHES)
    rects.update({"far_" + n: v[:4] for n, v in FAR.items()})
    rects.update({"floor_" + k: f.rect for k, f in FLOORS.items()})
    bad = atlas.region_problems(rects, ATLAS, bands_top=ROOF_Y0 + ROOF_ROWS + PAD)
    for kind, k in (("win", 1), ("win_b", 1), ("entry", 1), ("man", 1), ("load", 2),
                    ("scrap", 2), ("vent", 1)):
        w, h = OPENINGS[kind]
        _, _, rw, rh, p = R[kind]
        if abs(rw * k / p - w) > 1e-6 or abs(rh / p - h) > 1e-6:
            bad.append("%s region is not its opening's size" % kind)
    ends = [(CLAD_Y0, CLAD_H * PPM), (BAND_Y0, BAND_H * PPM), (RIB_Y0, RIBBON_H * PPM),
            (EAVE_Y0, EAVE_ROWS), (ROOF_Y0, ROOF_ROWS), (UNI_Y, 0.0)]
    for (a, h), (b, _) in zip(ends, ends[1:]):
        if a + h + 2 * PAD > b:
            bad.append("the band at row %d runs into the next" % a)
    if len(PATCH_NAMES) != len(PATCHES) or set(PATCH_SPEC) != set(PATCH_NAMES):
        bad.append("the patches and their cells disagree")
    if bad:
        raise ValueError("atlas layout: " + "; ".join(bad))


# ================================================================ weather
def weather(c):
    """Moderate soot and rust. The cladding, its band and the ribbon repeat,
    along the wall and up it, so they carry only noise on the kerb's own rows
    and even films; everything that has a place (the soot over the furnace
    box, rust under the stack's flanges, the filter's foot) lies in a region
    of its own."""
    steel = (ID_ROOF, ID_GUTTER, ID_STEEL, ID_STACK, ID_DUCT, ID_FILTER, ID_TRIM, ID_YARD_DOOR)
    w = weathering.Weather(c, clean=(ID_GLASS, ID_LAMP, ID_GLOW, ID_INK), steel=steel,
                           coal_dust=(38, 36, 34))
    w.grime(0.05)
    sheets = (ID_CLAD, ID_BAND, ID_PANEL)
    w.fade(sheets, 0.12, 0.03)
    w.wash(sheets, 0.022)
    w.plinth(0, ATLAS, CLAD_Y0, CLAD_Y0 + Z_KERB * PPM, (ID_KERB,))
    w.add("D", 0, ATLAS, CLAD_Y0, CLAD_Y0 + CLAD_H * PPM + PAD,
          lambda Y, X, nz: 0.05 + 0.10 * nz("big") * nz("blotch")
          + 0.07 * atlas.smoothstep(0.6, 1.8, nz("wash")), (ID_CLAD,))
    w.add("R", 0, ATLAS, CLAD_Y0, CLAD_Y0 + CLAD_H * PPM + PAD,
          lambda Y, X, nz: 0.12 * nz("speck"), (ID_CLAD,))
    w.add("D", 0, ATLAS, BAND_Y0 - PAD, BAND_Y0 + 66, lambda Y, X, nz: 0.06 + 0.16
          * atlas.smoothstep(0.2, 1.6, nz("runs")), (ID_BAND,))
    w.roof(0, ATLAS, ROOF_Y0, ROOF_ROWS, 7.0, (ID_ROOF, ID_TRIM))
    w.coal(0, ATLAS, ROOF_Y0 - PAD, ROOF_Y0 + ROOF_ROWS + PAD,
           lambda Y, X, nz: 0.10 + 0.14 * nz("big"), (ID_ROOF,), dark=0.15)
    w.add("R", 0, ATLAS, ROOF_Y0 - PAD, ROOF_Y0 + ROOF_ROWS + PAD,
          lambda Y, X, nz: 0.16 * atlas.smoothstep(0.8, 2.0, nz("long")), (ID_ROOF,))
    # the furnace box: soot thick under its cap, running down; rust at its foot
    x, y, rw, rh, p = R["fbox"]
    a, b, y0, y1 = bled("fbox")
    w.coal(a, b, y0, y1, lambda Y, X, nz: 0.10 + 0.40 * np.exp(-(y + rh - Y) / (0.9 * p))
           * (0.5 + 0.5 * nz("blotch")) + 0.30 * atlas.smoothstep(0.3, 1.6, nz("runs"))
           * np.exp(-(y + rh - Y) / (2.2 * p)), (ID_PANEL, ID_TRIM))
    w.add("R", a, b, y0, y1, lambda Y, X, nz: 0.32 * atlas.smoothstep(0.4, 1.8, nz("runs"))
          * np.exp(-(Y - y) / (1.4 * p)), (ID_PANEL, ID_TRIM))
    # the filter: rust running from its level stiffeners and foot, dust above
    x, y, rw, rh, p = R["filter"]
    a, b, y0, y1 = bled("filter")
    w.add("R", a, b, y0, y1, lambda Y, X, nz: 0.42 * atlas.smoothstep(0.6, 2.0, nz("runs"))
          * np.exp(-np.mod(y + 2.05 * p * 4 - Y, 2.05 * p) / (0.55 * p))
          + 0.30 * nz("blotch") * np.exp(-(Y - y) / (0.25 * p)), (ID_FILTER,))
    w.add("D", a, b, y0, y1, lambda Y, X, nz: 0.10 + 0.14 * nz("blotch"), (ID_FILTER,))
    w.add("R", *bled("hopper"), lambda Y, X, nz: 0.10 + 0.24 * nz("blotch"), (ID_FILTER,))
    # the stack: rust under its flange (the region's top) and at the weld
    x, y, rw, rh, p = R["stack"]
    w.add("R", *bled("stack"), lambda Y, X, nz: 0.04 + 0.12 * nz("blotch") + 0.26
          * atlas.smoothstep(0.2, 1.6, nz("runs")) * np.exp(-(y + rh - Y) / (1.2 * p)),
          (ID_STACK,))
    x, y, rw, rh, p = R["duct"]
    w.add("R", *bled("duct"), lambda Y, X, nz: 0.06 + 0.26 * nz("blotch") * nz("big"), (ID_DUCT,))
    w.coal(*bled("duct"), lambda Y, X, nz: 0.08 + 0.10 * nz("big"), (ID_DUCT,))
    # doors
    x, y, rw, rh, p = R["man"]
    w.door(x, x + rw, y, y + rh, (ID_DOOR, ID_DOOR_FR), handle=(x + rw - 12, y + 1.03 * p))
    x, y, rw, rh, p = R["entry"]
    w.door(x, x + rw, y, y + rh, (ID_DOOR, ID_DOOR_FR))
    x, y, rw, rh, p = R["load"]
    w.splash(x - PAD, x + rw + PAD, y, y + rh, (ID_DOOR, ID_STEEL), 0.35, 0.35, 0.3, 0.6, ppm=p)
    w.wash((ID_DOOR,), 0.02)
    x, y, rw, rh, p = R["scrap"]
    w.splash(x - PAD, x + rw + PAD, y, y + rh, (ID_YARD_DOOR,), 0.40, 0.6, 0.3, 0.9, ppm=p)
    w.add("R", x - PAD, x + rw + PAD, y - PAD, y + rh + PAD, lambda Y, X, nz: 0.06 + 0.45
          * nz("blotch") * np.exp(-(Y - y) / (0.7 * p)) + 0.30
          * atlas.smoothstep(0.7, 2.0, nz("runs"))
          * np.exp(-np.mod(y + rh - Y, 0.52 * rh) / (0.8 * p)), (ID_YARD_DOOR,))
    for n in ("win", "win_b"):
        x, y, rw, rh, p = R[n]
        w.window(x, y, rw, rh, y + 4, y + rh - 4, 4, (ID_FRAME,), (ID_FRAME,))
    # the scrap bays' walls: iron oxide and splash up from the heaps
    x, y, rw, rh, p = R["conc"]
    w.add("D", *bled("conc"), lambda Y, X, nz: 0.12 + 0.16 * nz("blotch")
          + 0.35 * np.exp(-(Y - y) / (0.4 * p)), (ID_CONC,))
    w.add("R", *bled("conc"), lambda Y, X, nz: 0.30 * nz("blotch") * np.exp(-(Y - y) / (1.2 * p))
          + 0.16 * atlas.smoothstep(0.5, 1.8, nz("runs")), (ID_CONC,))
    w.add("D", *bled("felt"), lambda Y, X, nz: 0.10 + 0.25 * nz("blotch"), (ID_FELT,))
    w.add("G", *bled("felt"), lambda Y, X, nz: 0.20 * nz("big") * nz("blotch"), (ID_FELT,))
    w.add("R", *bled("vent"), lambda Y, X, nz: 0.05 + 0.18 * nz("blotch"), (ID_STEEL,))
    w.add("R", *bled("fan"), lambda Y, X, nz: 0.05 + 0.22 * nz("blotch"), (ID_STEEL,))
    for n, v in (("steel", 0.16), ("rim", 0.10), ("fan_steel", 0.14), ("duct_flange", 0.20)):
        px, py, pw, ph = PATCHES[n]
        w.add("R", px - 2, px + pw + 2, py - 2, py + ph + 2, v)
    px, py, pw, ph = PATCHES["conc"]
    w.add("D", px - 2, px + pw + 2, py - 2, py + ph + 2, 0.18)
    for f in FLOORS.values():
        DF.weather(w, f, ID_FLOOR, bleed=PAD)
    return w


# ================================================================ painting
def paint(ss=atlas.SS):
    """Paint once: ids, shade, AO and height. Colour comes later, per variant."""
    check_regions()
    c = atlas.Canvas(ATLAS, ss, PPM)
    paint_clad(c)
    paint_band(c)
    paint_ribbon(c)
    paint_eave(c)
    paint_roof(c)
    c.check_bands(BAND_IDS)
    paint_load(c)
    paint_scrap_door(c)
    paint_heap(c, "heap_a", 71, ((ID_S_RUST, 5), (ID_S_RUST2, 4), (ID_S_GREY, 1.6),
                                 (ID_S_BRIGHT, 0.35), (ID_S_DARK, 1.2), (ID_S_PAINT, 0.3),
                                 (ID_S_PAINT2, 0.25)))
    paint_heap(c, "heap_b", 72, ((ID_S_RUST, 1.6), (ID_S_RUST2, 1.5), (ID_S_GREY, 5),
                                 (ID_S_BRIGHT, 2.4), (ID_S_DARK, 1.4), (ID_S_PAINT, 0.4)))
    paint_filter(c)
    paint_hopper(c)
    paint_fan(c)
    paint_fbox(c)
    paint_stack(c)
    paint_duct(c)
    paint_conc(c)
    paint_felt(c)
    paint_window(c, "win", 0.66)
    paint_window(c, "win_b", 0.34)
    paint_entry(c)
    paint_man(c)
    paint_sign(c)
    paint_louvres(c)
    atlas.paint_patches(c, PATCHES, PATCH_SPEC)
    for f in FLOORS.values():
        DF.paint(c, f, ID_FLOOR, bleed=PAD)

    wear = 0.025 * atlas.noise(c, 3, 40.0) + 0.015 * atlas.noise(c, 4, 8.0)
    c.shade *= 1.0 + wear
    metal = np.isin(c.mid, (ID_CLAD, ID_BAND, ID_TRIM, ID_DOOR, ID_PANEL, ID_ROOF, ID_FILTER,
                            ID_STACK, ID_YARD_DOOR))
    grain = atlas.noise(c, 5, 0.8, 40.0)
    c.shade[metal] *= 1.0 + 0.025 * grain[metal]
    mineral = np.isin(c.mid, (ID_KERB, ID_CONC, ID_FELT))
    pores = atlas.noise(c, 9, 0.8)
    c.shade[mineral] *= 1.0 + 0.04 * pores[mineral]
    c.height[mineral] += 0.0006 * pores[mineral]
    DF.grain(c, ID_FLOOR, pores)
    weather(c)
    c.pad()
    return c


def far_layers(name):
    """A wall's picture as (s0, s1, z0, z1, u(s), v(z)) layers, the later over
    the earlier, u and v in atlas pixels."""
    length, top = FAR[name][4:]
    if name == "bay_front":
        length *= 2.0
    # plan coordinate -> s, the frame's own direction
    s_at = {"office_front": lambda q: q - OX0, "office_left": lambda q: OY1 - q,
            "bay_front": lambda q: q - BX0, "bay_right": lambda q: q - BY0,
            "hall_right": lambda q: q - HY0}[name]
    eave = {"o": O_TOP, "b": B_EAVE, "h": H_EAVE}[name[0]]
    zb, out = eave - BAND_H, []

    def lay(s0, s1, z0, z1, x, y, p, mirror=None):
        u = (lambda s: x + (s - s0) * p) if mirror is None else \
            (lambda s: x + (mirror - np.abs(s - s0 - mirror)) * p)
        out.append((s0, s1, z0, z1, u, lambda z: y + (z - z0) * p))
    lay(0.0, length, 0.0, CLAD_H, 0.0, CLAD_Y0, PPM)
    lo = CLAD_H
    while lo < zb:
        lay(0.0, length, lo, min(lo + REPEAT, zb), 0.0, CLAD_Y0 + Z_CLEAN * PPM, PPM)
        lo += REPEAT
    if top > zb:
        lay(0.0, length, zb, top, 0.0, BAND_Y0, PPM)
    for kind, q, z in ITEMS[name]:
        if kind == "ribbon":
            a, b = sorted(map(s_at, q))
            lay(a, b, z, z + RIBBON_H, 0.0, RIB_Y0, PPM)
            continue
        (w, h), s = OPENINGS[kind], s_at(q)
        x, y, _w, _h, p = R[kind]
        lay(s - w / 2, s + w / 2, z, z + h, x, y, p, w / 2 if kind in ("load", "scrap") else None)
    for q, z, w in LAMPS.get(name, ()):
        x, y, pw, ph = PATCHES["lens"]
        s = s_at(q)
        lay(s - w / 2, s + w / 2, z, z + 0.15, x + pw / 2, y + ph / 2, 1.0)
    if name == "office_front":
        x, y, w, h, p = R["sign"]
        lay(SIGN_X - w / p / 2, SIGN_X + w / p / 2, SIGN_Z, SIGN_Z + h / p, x, y, p)
    if name == "bay_front":                 # its downpipes, gone from the mesh
        for q in (BX0 + 0.45, (BX0 + BX1) / 2):
            lay(s_at(q) - 0.05, s_at(q) + 0.05, 0.1, zb + 0.6, 0.0, sum(PIPE_STRIP) / 2, 0.0)
    return out


def far(img, decode=lambda v: v, encode=lambda v: v, n=12):
    """Compose LOD3's wall pictures into a finished map, box-filtered from the
    full-size artwork in linear values, their own edges bled round them."""
    src, out = np.asarray(img), np.array(img, dtype=np.float32)
    e = 2 * PAD
    for name, (x, y, w, h, length, top) in FAR.items():
        S = np.clip((np.arange((w + 2 * e) * n) + 0.5) / n - e, 0.02, w - 0.02) * length / w
        Z = np.clip((np.arange((h + 2 * e) * n) + 0.5) / n - e, 0.02, h - 0.02) * top / h
        row, col = (np.zeros((len(Z), len(S)), np.int32) for _ in range(2))
        for s0, s1, z0, z1, u, v in far_layers(name):
            a, b = np.searchsorted(S, (s0, s1))
            c, d = np.searchsorted(Z, (z0, z1))
            col[c:d, a:b] = np.floor(u(S[a:b])).astype(np.int32)[None, :] % ATLAS
            row[c:d, a:b] = np.clip(np.floor(v(Z[c:d])), 0, ATLAS - 1).astype(np.int32)[:, None]
        px = np.asarray(decode(src[row, col]), np.float32)
        px = px.reshape(h + 2 * e, n, w + 2 * e, n, 3).mean(axis=(1, 3))
        out[y - e:y + h + e, x - e:x + w + e] = encode(px)
    return out


def far_colour(img):
    return far(img, atlas.srgb_to_linear, atlas.linear_to_srgb)


def far_normal(img):
    def pack(v):
        v = v / 127.5 - 1.0
        return (v / np.linalg.norm(v, axis=-1, keepdims=True) + 1.0) * 127.5
    return far(img, encode=pack)


def lut(variant):
    pal = VARIANTS[variant]
    t = np.zeros((256, 3), np.float32)
    for i, col in FIXED.items():
        t[i] = col
    for i, k in ((ID_CLAD, "clad"), (ID_BAND, "band"), (ID_ROOF, "roof"), (ID_TRIM, "trim"),
                 (ID_DOOR, "door"), (ID_PANEL, "panel"), (ID_YARD_DOOR, "yard_door")):
        t[i] = pal[k]
    t[ID_DOOR_FR] = np.minimum(np.array(pal["trim"], np.float32) * 1.10 + 22, 255)
    return t


def export(out_dir, ss=atlas.SS):
    """Candidate glazing in the emission map is neutral grey, each pane the
    lit room behind it, the hall's ribbon dimmer; the lamps and the furnace
    box's strip keep their own colours."""
    os.makedirs(out_dir, exist_ok=True)
    c = paint(ss)
    cav = atlas.cavity(c, radius_px=1.5, depth_m=0.012)
    c.weather.dust(cav, (ID_CLAD, ID_BAND, ID_PANEL, ID_FILTER))
    rough = 0.05 * atlas.noise(c, 13, 20.0)
    path = os.path.join(out_dir, ASSET)
    glass = atlas.coverage(c, ID_GLASS)
    emit = glazing.night_rooms(glass > 0, atlas.emission_colours(c, EMIT))
    a, b = int(RIB_Y0 - 2 * PAD), int(RIB_Y0 + RIBBON_H * PPM + 2 * PAD)
    emit[a:b] = atlas.linear_to_srgb(atlas.srgb_to_linear(emit[a:b]) * RIBBON_NIGHT)
    written = [atlas.save(far(atlas.orm(c, SURFACE, rough, 0.5 * cav)), path + "_orm.png"),
               atlas.save(far_normal(atlas.normal_map(c, flat_ids=(ID_GLASS,))), path + "_normal.png"),
               atlas.save(far_colour(emit), path + "_emission.png")]
    for v in VARIANTS:
        rgb = glazing.rooms(glass >= 0.5, atlas.albedo(c, lut(v), grime=0.22 * cav))
        written.append(atlas.save(far_colour(rgb), "%s_albedo_%s.png" % (path, v)))
    return written


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "export":
        for p in export(os.path.join(HERE, "export")):
            print(p)
    else:
        print(__doc__)
