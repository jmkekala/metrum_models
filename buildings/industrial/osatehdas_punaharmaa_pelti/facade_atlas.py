# SPDX-License-Identifier: GPL-3.0-or-later

"""Albedo, ORM, normal and emission atlas, and shared layout, for
osatehdas_punaharmaa_pelti.

Run standalone to bake the textures into export/:

    python3 facade_atlas.py export

build.py imports this module for every number the mesh and the atlas share:
the plan, every height, opening sizes, region rectangles.

The sheet, in rows from the bottom:

    y   6 .. 438   red, grey      one 5.4 m bay of level corrugated sheet in
                                  each colour, V the height from the ground,
                                  half a cover strip down either side
                   right of them  the goods door in its frame, the steel door,
                                  the hall's and the office's window, a bin,
                                  the roof fan, the duct's skin
    y 448 .. 736   unique         the cold store's dark sheet, the dock's
                                  shelter with the door in it, the entrance,
                                  the dock's concrete, the skip, the sign
    y 746 .. 898   ROOF, EAVE     bands tiling in U
    y 906 .. 1020  floor slabs, flat patches, and LOD3's walls: whole bays with
                   their openings, composed at 12-16 px a metre from the rest

The sheet's ribs run level, so a bay may be stretched along the wall without
a trace: 5.8 m walls take the 5.4 m tiles.

Rasterising is scripts/atlas.py's, the letters scripts/lettering.py's, the
weather scripts/weathering.py's, placed by weather() below, the glass
scripts/glazing.py's, the slabs under the doors scripts/door_floor.py's.
"""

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

ASSET = "osatehdas_punaharmaa_pelti"
ATLAS = 1024
PPM = 64.0
PAD = 2                 # rows a band or region paints beyond its own edge

# ------------------------------------------------------------------ plan
# Build frame: x left to right from the street, y from the front to the rear,
# the hall's front left corner at the origin.
BAY = 5.4
HX1, HY1 = 6 * BAY, 17.6                        # the hall
OX0, OY0, OY1 = -5.8, 0.6, 12.6                 # the office lean-to, to x 0
SX1, SY0 = HX1 + 5.1, 5.9                       # the cold store, to the hall's rear
DOCK_X, DOCK_W, DOCK_OUT = 4.5 * BAY, 4.2, 1.6  # the dock house, before bay 5

# ----------------------------------------------------------- heights (m)
Z_PLINTH = 0.40
RIB = 0.15                      # the sheet's pitch, up the wall
Z_SHEET = 6.75                  # the bay regions' height, 45 ribs
Z_SPLIT, Z_BACK = 6.0, 3.0      # over the first a gable samples this much lower
EAVE, TAN = 6.6, 0.1            # the hall's soffit at the wall; 1:10
OFF_LO, OFF_HI = 3.3, 4.8       # the lean-tos' soffits at the low wall and the hall
STO_LO, STO_HI = 3.5, 4.4
ROOF_T = 0.22
EAVE_OV, RAKE = 0.30, 0.30
LID = 0.08                      # how far a wall runs up into its roof slab
DOCK_Z = 1.20                   # the dock's floor
DOCK_LO, DOCK_HI = 4.95, 5.10   # the dock house's soffit at its face and the hall

# ------------------------------------------------------------- openings
STRIP = 0.16                    # the cover strips on the bay lines
GOODS, RING = (3.6, 4.0), 0.20  # the leaf, and its frame on the wall plane
WALK, WALK_LEAF = (1.10, 2.20), (0.96, 2.10)
ENT, ENT_LEAF = (1.80, 2.60), (1.00, 2.20)
WIN, WIN_SILL = (2.0, 0.8), 4.30
OWIN, OWIN_SILL = (1.8, 1.3), 0.90
DOOR, SHELTER = (2.6, 2.8), (3.4, 3.6)
SHELTER_Z = DOCK_Z - 0.10       # the shelter's foot
GOODS_D, WALK_D, ENT_D, WIN_D, DOOR_D = 0.25, 0.15, 0.20, 0.10, 0.15

# where they stand: metres into a bay, or along the lean-tos' walls
WIN_AT, WALK_AT, MID_AT = (1.55, 3.85), 1.40, BAY / 2.0
OWIN_AT, ENT_AT = 1.80, 4.35                    # along the office's street front
OWIN_Y = (2.1, 5.1, 8.1)                        # y of the three on its long wall
STORE_AT = 3.90                                 # along the cold store's front

TEXT = "KOMPONENTIT"
SIGN_W, SIGN_H, SIGN_Z = 9.0, 1.10, 5.36        # the board, over bays 3 and 4
CAP, STROKE, TRACK = 0.80, 0.135, 0.11          # m, m, em

SKIP = (2.3, 4.4, 2.1)          # x, y, z
BIN = (1.2, 0.8, 1.2)

# ---------------------------------------------------------------- regions
# name -> (x, y, w, h, pixels a metre)
R = {
    "red": (6, 6, BAY * PPM, Z_SHEET * PPM, PPM),
    "grey": (362, 6, BAY * PPM, Z_SHEET * PPM, PPM),
    "goods": (718, 6, (GOODS[0] + 2 * RING) * PPM, (GOODS[1] + RING) * PPM, PPM),
    "walk": (718, 283, WALK[0] * PPM, WALK[1] * PPM, PPM),
    "win": (797, 283, WIN[0] * PPM, WIN[1] * PPM, PPM),
    "owin": (797, 343, OWIN[0] * PPM, OWIN[1] * PPM, PPM),
    "bin": (922, 343, BIN[0] * 48, BIN[2] * 48, 48.0),
    "fan_t": (933, 283, 42, 42, 32.0),
    "fan_s": (984, 283, 34, 18, 40.0),
    "duct": (990, 310, 28, 118, 32.0),
    "dark": (6, 448, 2.75 * PPM, 4.5 * PPM, PPM),
    "shelter": (192, 448, SHELTER[0] * PPM, SHELTER[1] * PPM, PPM),
    "entry": (420, 448, ENT[0] * PPM, ENT[1] * PPM, PPM),
    "base": (546, 448, DOCK_W * PPM, DOCK_Z * PPM, PPM),
    "skip_s": (546, 534, SKIP[1] * 48, SKIP[2] * 48, 48.0),
    "skip_e": (767, 534, SKIP[0] * 48, SKIP[2] * 48, 48.0),
    "sign": (420, 646, SIGN_W * PPM, SIGN_H * PPM, PPM),
}
# LOD3's walls. name -> (x, y, w, h), the wall's length and the height drawn,
# its sheets (region, s0, s1) and its openings (region, centre, sill)
FAR = {
    "far_red": ((592, 908, 86, 107), BAY, 6.70, [("red", 0.0, BAY)],
                [("win", s, WIN_SILL) for s in WIN_AT]),
    "far_goods": ((690, 908, 86, 107), BAY, 6.70, [("grey", 0.0, BAY)], [("goods", MID_AT, 0.0)]),
    "far_walk": ((788, 908, 86, 107), BAY, 6.70, [("grey", 0.0, BAY)],
                 [("walk", WALK_AT, 0.0), ("win", WIN_AT[1], WIN_SILL)]),
    "far_win": ((886, 908, 86, 107), BAY, 6.70, [("grey", 0.0, BAY)], [("win", MID_AT, WIN_SILL)]),
    "far_oleft": ((8, 961, 192, 54), OY1 - OY0, OFF_LO + LID,
                  [("grey", 0.0, 6.0), ("grey", 6.0, 12.0)],
                  [("owin", OY1 - y, OWIN_SILL) for y in OWIN_Y]),
    "far_ofront": ((212, 957, 70, 59), -OX0, OFF_HI + LID, [("red", 0.0, -OX0)],
                   [("owin", OWIN_AT, OWIN_SILL), ("entry", ENT_AT, 0.0)]),
    "far_store": ((294, 961, 61, 54), SX1 - HX1, STO_HI + LID, [("dark", 0.0, SX1 - HX1)],
                  [("walk", STORE_AT, 0.0)]),
}
ROOF_Y0, ROOF_ROWS = 746.0, 128.0
ROOF_RUN = HY1 / 2.0 + EAVE_OV                  # the hall's slope on the plan
EAVE_Y0, EAVE_ROWS = 884.0, ROOF_T * PPM
UNI_Y = 902.0
GUTTER_PX, GUTTER_R = 9, 0.07
PIPE_STRIP = (EAVE_Y0 + EAVE_ROWS - 6.8, EAVE_Y0 + EAVE_ROWS - 2.2)

FLOORS = {
    "goods": DF.Floor(6, 908, GOODS[0], GOODS_D, tread=1.8, spread=1.3),
    "entry": DF.Floor(246, 908, ENT[0], ENT_D, tread=0.57),
    "walk": DF.Floor(371, 908, WALK[0], WALK_D),
}

PATCH_NAMES = ("blank", "strip", "reveal", "dreveal", "oreveal", "sill", "trim", "soffit",
               "canopy", "rubber", "steel", "tread", "riser", "vent", "duct", "cowl",
               "skip", "skip_in", "scrap", "bin", "lid", "drum", "flash", "slope")
PATCHES = {n: (8 + 24 * i, 936, 16, 16) for i, n in enumerate(PATCH_NAMES)}

# ----------------------------------------------------------- material ids
(ID_BLANK, ID_RED, ID_GREY, ID_DARK, ID_STRIP, ID_PLINTH, ID_FRAME, ID_GLASS, ID_SILL,
 ID_DOOR, ID_DFRAME, ID_WALK, ID_STEEL, ID_HANDLE, ID_BLACK, ID_ROOF, ID_TRIM, ID_GUTTER,
 ID_LETTER, ID_BOARD, ID_FLOOR, ID_RUBBER, ID_DUCT, ID_OFRAME, ID_SKIP, ID_SCRAP, ID_BIN,
 ID_CONC, ID_MARK, ID_DDOOR) = range(30)

SURFACE = {
    ID_BLANK: (0.95, 0.0), ID_RED: (0.50, 0.0), ID_GREY: (0.50, 0.0), ID_DARK: (0.50, 0.0),
    ID_STRIP: (0.42, 0.0), ID_PLINTH: (0.90, 0.0), ID_FRAME: (0.42, 0.0),
    ID_GLASS: (glazing.ROUGHNESS, 0.0), ID_SILL: (0.45, 0.0), ID_DOOR: (0.50, 0.0),
    ID_DFRAME: (0.46, 0.0), ID_WALK: (0.50, 0.0), ID_STEEL: (0.48, 0.60),
    ID_HANDLE: (0.32, 0.85), ID_BLACK: (0.95, 0.0), ID_ROOF: (0.52, 0.0),
    ID_TRIM: (0.45, 0.0), ID_GUTTER: (0.42, 0.0), ID_LETTER: (0.40, 0.0),
    ID_BOARD: (0.46, 0.0), ID_FLOOR: DF.SURFACE, ID_RUBBER: (0.88, 0.0),
    ID_DUCT: (0.42, 0.70), ID_OFRAME: (0.42, 0.0), ID_SKIP: (0.55, 0.0),
    ID_SCRAP: (0.60, 0.55), ID_BIN: (0.55, 0.0), ID_CONC: (0.88, 0.0),
    ID_MARK: (0.60, 0.0), ID_DDOOR: (0.55, 0.0),
}

# --------------------------------------------------------------- palettes
# Two sheet colours by the bay, a third for the cold store, the roof, one dark
# trim with the gutters and the sign's board, the goods door and its frame.
VARIANTS = {
    "red_grey": {"red": (116, 61, 53), "grey": (172, 176, 177), "dark": (76, 80, 85),
                 "strip": (62, 65, 69), "roof": (127, 66, 58), "door": (112, 117, 121),
                 "dframe": (62, 65, 69)},
    "graphite_yellow": {"red": (82, 86, 90), "grey": (184, 171, 143), "dark": (68, 71, 75),
                        "strip": (52, 54, 57), "roof": (70, 72, 75), "door": (112, 110, 103),
                        "dframe": (178, 142, 62)},
    "green_grey": {"red": (71, 88, 78), "grey": (176, 180, 177), "dark": (70, 75, 74),
                   "strip": (52, 60, 56), "roof": (66, 80, 72), "door": (104, 110, 108),
                   "dframe": (52, 60, 56)},
}
DEFAULT_VARIANT = "red_grey"

FIXED = {
    ID_BLANK: (60, 60, 60), ID_PLINTH: (142, 141, 136), ID_GLASS: glazing.BASE,
    ID_HANDLE: (166, 166, 164), ID_BLACK: (26, 26, 27), ID_FLOOR: DF.COLOUR,
    ID_RUBBER: (36, 36, 38), ID_DUCT: (156, 159, 159), ID_STEEL: (138, 142, 143),
    ID_LETTER: (224, 222, 212), ID_SKIP: (66, 90, 112), ID_SCRAP: (128, 126, 121),
    ID_BIN: (72, 92, 74), ID_CONC: (138, 137, 131), ID_MARK: (196, 196, 190),
    ID_DDOOR: (76, 80, 84),
}
# the sign glows in its own warm white, which tells it from the glazing
EMIT = {ID_GLASS: (255, 255, 255), ID_LETTER: (255, 218, 160)}
LIT_FACTOR = (1.0, 0.92, 0.80)          # linear: cool-white hall lamps
# regions whose panes draw a level under the glass band from the shared base
DIM_PANES = ("win", "entry")
DIM_BASE = tuple(1.16 * v for v in glazing.BASE)
HALL_NIGHT = 0.70                       # the hall's panes against the office's
RIB_H, STRIP_H, LETTER_H = 0.006, 0.020, 0.04


def bled(name):
    x, y, w, h, _p = R[name]
    return x - PAD, x + w + PAD, y - PAD, y + h + PAD


# ============================================================== the sheet
def paint_sheet(c, name, mid, seed, strips=True):
    """Corrugated sheet laid level over region *name*, V the height from the
    ground: seven ribs a sheet, each sheet toned a little apart; half a cover
    strip down either side; the cast plinth under a flashing."""
    x, y, w, h, p = R[name]
    X0, X1, Y0, Y1 = bled(name)
    c.paint(X0, X1, Y0, Y1, mid, 1.0, 1.0, height=0.0)
    sy, sx, Y, X = c.field(X0, X1, Y0, Y1)
    z = np.clip((Y - y) / p, 0.0, h / p)
    wave = np.cos(2.0 * np.pi * z / RIB)
    c.height[sy, sx] = RIB_H * wave
    c.shade[sy, sx] *= 0.955 + 0.045 * wave
    c.ao[sy, sx] = 0.93 + 0.07 * wave
    k = np.floor(z / (7 * RIB)).astype(np.int64)
    c.shade[sy, sx] *= 1.0 + 0.045 * (atlas.hash_unit(k + 3, seed) - 0.5)
    for j in range(1, int(h / p / (7 * RIB)) + 1):          # the sheets' laps
        yj = y + j * 7 * RIB * p
        if yj < Y1 - 1:
            c.mul(X0, X1, yj - 0.9, yj + 0.3, 0.88, ao=0.85)
    hw = STRIP / 2.0 * p
    for a, b, e in ((X0, x + hw, x + hw + 2.2), (x + w - hw, X1, x + w - hw - 2.2)) if strips else ():
        c.mul(min(b, e), max(a, e), Y0, Y1, 0.90, ao=0.82)
        c.paint(a, b, Y0, Y1, ID_STRIP, 1.0, 1.0)
        sy, sx, _Y, X = c.field(a, b, Y0, Y1)
        edge = x + hw - X if a == X0 else X - (x + w - hw)
        c.height[sy, sx] = STRIP_H * np.clip(edge / 1.4, 0.0, 1.0)
    yp = y + Z_PLINTH * p
    c.paint(X0, X1, Y0, yp, ID_PLINTH, 1.0, 1.0, height=-0.012)
    c.mul(X0, X1, yp - 2.5, yp, 0.78, ao=0.75)
    c.paint(X0, X1, yp, yp + 2.2, ID_STRIP, 1.0, 1.0, height=0.014)
    c.mul(X0, X1, Y0, Y0 + 5, 0.90, ao=0.86)


def paint_sign(c):
    """KOMPONENTIT in pale letters standing off a dark sheet-steel board."""
    x, y, w, h, p = R["sign"]
    c.paint(*bled("sign"), ID_BOARD, 1.0, 1.0, height=0.0)
    for q in (x + w / 3.0, x + 2.0 * w / 3.0):              # its three sheets
        c.mul(q - 0.6, q + 0.6, y - PAD, y + h + PAD, 0.72, ao=0.85)
    cap, wt = CAP * p, STROKE * p
    wide = lettering.text_width(TEXT, cap, TRACK, wt)
    if wide + wt > w - 24:
        raise ValueError("the sign is %.0f px wide on a %d px board" % (wide + wt, w))
    bx, by = x + (w - wide) / 2.0, y + (h - cap) / 2.0
    lettering.text(c, TEXT, bx + 0.7, by - 1.4, cap, wt + 2.0, None, TRACK - 2.0 / cap,
                   shade=0.76, ao=0.68)
    lettering.text(c, TEXT, bx, by, cap, wt, ID_LETTER, TRACK, shade=1.0, ao=1.0,
                   height=LETTER_H)


# ================================================================ bands
def paint_roof(c):
    """Long-run steel roofing, V from the eave to the ridge, a seam every
    0.5 m; the ridge's flashing at the top."""
    y0, y1 = ROOF_Y0 - PAD, ROOF_Y0 + ROOF_ROWS + PAD
    c.paint(0, ATLAS, y0, y1, ID_ROOF, 1.0, 1.0, height=0.0)
    sy, sx, _Y, X = c.field(0, ATLAS, y0, y1)
    d = np.abs((X % 32.0) - 16.0)
    c.height[sy, sx] = 0.032 * np.clip((2.4 - d) / 1.2, 0.0, 1.0)
    side = (d > 1.8) & (d < 4.2)
    c.shade[sy, sx] *= np.where(side, 0.84, 1.0)
    c.ao[sy, sx] = np.where(side, 0.82, 1.0)
    c.shade[sy, sx] *= 1.0 + 0.06 * (atlas.hash_unit(np.floor(X / 32.0).astype(np.int64), 21) - 0.5)
    c.mul(0, ATLAS, y0, ROOF_Y0 + 1.0, 0.86)
    r0 = ROOF_Y0 + ROOF_ROWS - 3.0
    c.paint(0, ATLAS, r0, y1, ID_ROOF, 0.92, 1.0, height=0.03)
    c.mul(0, ATLAS, r0 - 1.0, r0, 0.80, ao=0.84)


def paint_eave(c):
    """The eave's fascia with its half-round gutter, a hanger every metre."""
    y0, top = EAVE_Y0, EAVE_Y0 + EAVE_ROWS
    c.paint(0, ATLAS, y0 - PAD, top + PAD, ID_TRIM, 1.0, 1.0, height=0.0)
    g0 = top - GUTTER_PX
    c.paint(0, ATLAS, g0, top + PAD, ID_GUTTER, 1.0, 1.0)
    sy, sx, Y, _X = c.field(0, ATLAS, g0, top)
    u = 2.0 * (Y - g0) / GUTTER_PX - 1.0
    c.height[sy, sx] = GUTTER_R * np.sqrt(np.clip(1.0 - u * u, 0.0, 1.0))
    c.paint(0, ATLAS, g0, g0 + 1, ID_GUTTER, 0.82, 0.86)
    for k, f in enumerate((0.84, 0.90, 0.95)):
        c.mul(0, ATLAS, g0 - 1 - k, g0 - k, f, ao=0.86)
    sy, sx, _Y, X = c.field(0, ATLAS, g0 + 1, top)
    c.shade[sy, sx] *= np.where((X % 64.0) < 2.0, 0.84, 1.0)


# ================================================================ openings
def paint_sections(c, a, b, y, top, n, mid, seed):
    """A sectional leaf from *a* to *b*, *n* sections up from *y*."""
    sec = (top - y) / n
    c.paint(a, b, y - PAD, top, mid, 1.0, 0.98, height=0.0)
    for i in range(n):
        z = y + i * sec
        c.mul(a, b, z, z + sec, 1.0 + 0.06 * (atlas.hash_unit(seed, i) - 0.5))
        c.lift(a, b, z + sec / 2 - 0.5, z + sec / 2 + 0.5, -0.004)
        c.mul(a, b, z + sec / 2 - 0.5, z + sec / 2 + 0.5, 0.90)
        if i:
            c.mul(a, b, z - 1.6, z + 1.6, 0.92, ao=0.88)
            c.paint(a, b, z - 0.6, z + 0.6, mid, 0.58, 0.66, height=-0.008)
    c.paint(a, b, y - PAD, y + 2.4, ID_RUBBER, 1.0, 0.85, height=0.0)
    return sec


def light(c, x0, x1, y0, y1):
    """One light in a leaf: its frame, then the pane."""
    c.rounded_rect(x0 - 2, y0 - 2, x1 - x0 + 4, y1 - y0 + 4, 2, ID_FRAME, 1.0, 0.95, height=0.012)
    c.rounded_rect(x0, y0, x1 - x0, y1 - y0, 1.2, ID_GLASS, 1.0, 0.92, height=0.0)


def paint_goods(c):
    """The goods door whole in its steel frame: seven sections, a row of four
    lights in the third."""
    x, y, w, _h, p = R["goods"]
    c.paint(*bled("goods"), ID_DFRAME, 1.0, 1.0, height=STRIP_H)
    a, b, t = x + RING * p, x + w - RING * p, y + GOODS[1] * p
    sec = paint_sections(c, a, b, y, t, 7, ID_DOOR, 5)
    z, pitch = y + 2 * sec, (b - a) / 4.0
    for i in range(4):
        gx = a + (i + 0.5) * pitch
        light(c, gx - 20, gx + 20, z + 8, z + sec - 8)
    c.mul(a, a + 2.5, y - PAD, t, 0.82, ao=0.75)
    c.mul(b - 2.5, b, y - PAD, t, 0.82, ao=0.75)
    c.mul(a, b, t - 4.0, t, 0.80, ao=0.72)


def paint_shelter(c):
    """The dock's front: black pads with a pale edge and a guide mark on each
    side, the sectional door between them."""
    x, y, w, h, p = R["shelter"]
    c.paint(*bled("shelter"), ID_RUBBER, 1.0, 0.95, height=0.0)
    c.paint(x - PAD, x + 3.4, y - PAD, y + h + PAD, ID_MARK, 0.92, 0.95, height=0.006)
    c.paint(x + w - 3.4, x + w + PAD, y - PAD, y + h + PAD, ID_MARK, 0.92, 0.95, height=0.006)
    c.paint(x - PAD, x + w + PAD, y + h - 3.0, y + h + PAD, ID_MARK, 0.92, 0.95, height=0.006)
    s0, s1 = x + (w - DOOR[0] * p) / 2.0, x + (w + DOOR[0] * p) / 2.0
    y0 = y + (DOCK_Z - SHELTER_Z) * p
    top = y0 + DOOR[1] * p
    c.mul(x + 4, x + w - 4, top + 3, top + 4.5, 0.75)       # the head pad's fold
    for m, d in ((x + 13.0, 1.0), (x + w - 13.0, -1.0)):
        for q in (-1.0, 1.0):
            c.stroke((m - 3.5 * d, y + 62 + 8 * q), (m + 3.5 * d, y + 62), 4.0, ID_MARK, 1.0, 0.95)
    c.paint(s0 - 1, s1 + 1, y - PAD, y0, ID_BLACK, 1.0, 0.6)
    sec = paint_sections(c, s0, s1, y0, top, 5, ID_DDOOR, 9)
    c.paint(s0, s1, y0 - 1, y0 + 2.4, ID_RUBBER, 1.0, 0.85, height=0.0)
    m = (s0 + s1) / 2.0
    light(c, m - 26, m + 26, y0 + 2 * sec + 9, y0 + 3 * sec - 9)
    c.mul(s0, s0 + 3, y0, top, 0.80, ao=0.72)
    c.mul(s1 - 3, s1, y0, top, 0.80, ao=0.72)
    c.mul(s0, s1, top - 5, top, 0.78, ao=0.70)


def paint_base(c):
    """The dock house's concrete, with the leveller's pit under the door."""
    x, y, w, h, p = R["base"]
    c.paint(*bled("base"), ID_CONC, 1.0, 1.0, height=0.0)
    m = x + w / 2.0
    c.paint(m - 1.0 * p, m + 1.0 * p, y + 0.78 * p, y + h - 5, ID_BLACK, 1.0, 0.5, height=-0.01)
    c.paint(x - PAD, x + w + PAD, y + h - 5, y + h + PAD, ID_STEEL, 0.9, 1.0, height=0.008)
    c.mul(x - PAD, x + w + PAD, y - PAD, y + 5, 0.88, ao=0.84)


def paint_walk(c):
    """A steel door; also the cold store's and the dock's side door."""
    x, y, w, _h, p = R["walk"]
    c.paint(*bled("walk"), ID_DFRAME, 1.0, 1.0, height=0.02)
    a, b = x + (w - WALK_LEAF[0] * p) / 2, x + (w + WALK_LEAF[0] * p) / 2
    y0, y1 = y + DF.T * p, y + WALK_LEAF[1] * p
    c.paint(a, b, y0, y1, ID_WALK, 1.0, 1.0, height=0.0)
    for r in ((a, a + 1, y0, y1), (b - 1, b, y0, y1), (a, b, y1 - 1, y1)):
        c.mul(*r, 0.60, ao=0.7)
    light(c, b - 25, b - 12, y + 1.31 * p, y + 1.85 * p)
    c.paint(a + 2, b - 2, y0 + 1, y0 + 13, ID_STEEL, 1.0, 1.0, height=0.003)
    hx, hy = a + 6.0, y + 1.02 * p
    c.paint(hx - 1.5, hx + 1.5, hy - 5, hy + 5, ID_HANDLE, 1.0, 0.9, height=0.01)
    c.stroke((hx, hy + 1), (hx + 8, hy + 1), 2.2, ID_HANDLE, 1.0, 0.9, height=0.04)


def paint_entry(c):
    """The office's entrance: a glazed leaf, a side light, a transom."""
    x, y, w, h, p = R["entry"]
    c.paint(*bled("entry"), ID_OFRAME, 1.0, 1.0, height=0.02)
    F = 4.5
    yl = y + ENT_LEAF[1] * p
    a0, a1 = x + F, x + F + ENT_LEAF[0] * p
    c.paint(a0, a1, y + DF.T * p, yl, ID_OFRAME, 1.12, 0.95)
    c.bevel(a0, a1, y, yl, 0.035, 1.0)
    c.paint(a0 + 5, a1 - 5, y + 13, yl - 6, ID_GLASS, 1.0, 0.92, height=0.0)
    c.mul(a1 - 0.4, a1 + 0.8, y, yl, 0.5, ao=0.6)
    hx = a1 - 7.0
    c.paint(hx - 1.2, hx + 1.2, y + 0.80 * p, y + 1.45 * p, ID_HANDLE, 1.0, 0.95, height=0.045)
    c.paint(a1 + 4.0, x + w - F, y + 7, yl - 2, ID_GLASS, 1.0, 0.92, height=0.0)
    c.paint(x + F, x + w - F, yl + 3.5, y + h - F, ID_GLASS, 1.0, 0.90, height=0.0)


def paint_window(c, name, lights):
    """A window in a slim steel frame, *lights* side by side, a sill flashing."""
    x, y, w, h, _p = R[name]
    c.paint(*bled(name), ID_FRAME, 1.0, 1.0, height=0.02)
    pitch = w / lights
    for i in range(lights):
        a, b = x + i * pitch + (4.0 if i == 0 else 2.0), x + (i + 1) * pitch - (4.0 if i == lights - 1 else 2.0)
        c.paint(a, b, y + 5.5, y + h - 4, ID_GLASS, 1.0, 0.92, height=0.0)
        c.mul(a, b, y + h - 7, y + h - 4, 0.92, ao=0.85)
    c.paint(x - PAD, x + w + PAD, y - PAD, y + 2.0, ID_SILL, 1.0, 1.0, height=0.026)


# ================================================================ plant
def paint_plant(c):
    """The fan's side and top, the duct's folded sections, the skip, a bin."""
    x, y, w, h, _p = R["fan_s"]
    c.paint(*bled("fan_s"), ID_DUCT, 1.0, 1.0, height=0.0)
    c.mul(x - PAD, x + w + PAD, y - PAD, y + 4, 0.70, ao=0.65)
    x, y, w, h, _p = R["fan_t"]
    c.paint(*bled("fan_t"), ID_DUCT, 1.0, 1.0, height=0.0)
    c.disc(x + w / 2, y + h / 2, w * 0.36, ID_DUCT, 0.90, 0.9)
    c.disc(x + w / 2, y + h / 2, w * 0.28, ID_DUCT, 1.05, 1.0, height=0.012)
    x, y, w, h, p = R["duct"]
    c.paint(*bled("duct"), ID_DUCT, 1.0, 1.0, height=0.0)
    for i in range(1, 4):                                   # a flange a metre
        yj = y + i * 1.0 * p - 6
        c.paint(x - PAD, x + w + PAD, yj - 1.2, yj + 1.2, ID_DUCT, 1.08, 1.0, height=0.015)
        c.mul(x - PAD, x + w + PAD, yj - 2.2, yj - 1.2, 0.72, ao=0.8)
    for name in ("skip_s", "skip_e"):
        x, y, w, h, p = R[name]
        c.paint(*bled(name), ID_SKIP, 1.0, 1.0, height=0.0)
        n = 7 if name == "skip_s" else 3
        for i in range(n + 1):
            xr = x + 3 + (w - 6) * i / n
            c.mul(xr - 5, xr + 5, y, y + h, 0.90, ao=0.86)
            c.paint(xr - 2.4, xr + 2.4, y, y + h, ID_SKIP, 1.04, 1.0, height=0.05)
        c.paint(x - PAD, x + w + PAD, y + h - 5, y + h + PAD, ID_SKIP, 1.04, 1.0, height=0.05)
        c.mul(x - PAD, x + w + PAD, y + h - 6.5, y + h - 5, 0.78, ao=0.8)
        c.paint(x - PAD, x + w + PAD, y - PAD, y + 7, ID_SKIP, 0.62, 0.7, height=0.02)
    x, y, w, h, p = R["bin"]
    c.paint(*bled("bin"), ID_BIN, 1.0, 1.0, height=0.0)
    for q in (0.25, 0.5, 0.75):
        c.mul(x + q * w - 1, x + q * w + 1, y + 8, y + h - 10, 0.86, ao=0.9)
    c.paint(x - PAD, x + w + PAD, y + h - 6, y + h + PAD, ID_BIN, 0.72, 1.0, height=0.03)
    c.paint(x - PAD, x + w + PAD, y - PAD, y + 6, ID_BLACK, 1.0, 0.6)


PATCH_SPEC = {
    "blank": (ID_BLANK, 1.0, 1.0), "strip": (ID_STRIP, 1.0, 1.0),
    "reveal": (ID_STRIP, 0.92, 0.82), "dreveal": (ID_DFRAME, 0.92, 0.82),
    "oreveal": (ID_FRAME, 0.92, 0.84), "sill": (ID_SILL, 1.0, 0.95),
    "trim": (ID_TRIM, 1.0, 1.0), "soffit": (ID_GREY, 0.86, 0.78),
    "canopy": (ID_STRIP, 1.05, 1.0), "rubber": (ID_RUBBER, 1.0, 0.9),
    "steel": (ID_STEEL, 1.0, 1.0), "tread": (ID_STEEL, 0.95, 0.95),
    "riser": (ID_STEEL, 0.62, 0.75), "vent": (ID_TRIM, 1.08, 1.0),
    "duct": (ID_DUCT, 1.0, 1.0), "cowl": (ID_DUCT, 1.05, 1.0),
    "skip": (ID_SKIP, 1.0, 1.0), "skip_in": (ID_SKIP, 0.50, 0.6),
    "scrap": (ID_SCRAP, 0.85, 0.7), "bin": (ID_BIN, 1.0, 1.0),
    "lid": (ID_BIN, 0.66, 1.0), "drum": (ID_DUCT, 0.72, 0.7),
    "flash": (ID_ROOF, 0.80, 1.0), "slope": (ID_STEEL, 0.62, 0.8),
}


# ================================================================= checks
def check_regions():
    rects = {k: v[:4] for k, v in R.items()}
    high = {"floor_" + k: f.rect for k, f in FLOORS.items()}
    high.update({"patch_" + k: r for k, r in PATCHES.items()})
    high.update({k: f[0] for k, f in FAR.items()})
    bad = atlas.region_problems(rects, ATLAS) + atlas.region_problems(high, ATLAS, bands_top=UNI_Y)
    bad += ["%s runs into the bands" % k for k, r in rects.items() if r[1] + r[3] + 4 > ROOF_Y0]
    if EAVE_Y0 < ROOF_Y0 + ROOF_ROWS + 6 or UNI_Y < EAVE_Y0 + EAVE_ROWS + 3:
        bad.append("the bands crowd one another")
    if bad:
        raise ValueError("atlas layout: " + "; ".join(bad))


# ================================================================ weather
def weather(c):
    """Fifteen to twenty-five years of a tidy works at the module's moderate
    level: splashed plinths, runs under the laps and the eave, tyre dirt on
    the goods door and the dock."""
    steel = (ID_ROOF, ID_GUTTER, ID_TRIM, ID_STRIP, ID_STEEL, ID_DUCT, ID_DOOR, ID_DFRAME,
             ID_BOARD, ID_SCRAP)
    w = weathering.Weather(c, clean=(ID_GLASS, ID_LETTER), steel=steel)
    w.grime(0.045)
    sheet = (ID_RED, ID_GREY, ID_DARK)
    w.fade(sheet + (ID_STRIP, ID_DOOR, ID_TRIM, ID_BOARD, ID_SKIP), 0.09, 0.02)
    w.wash(sheet, 0.014)
    for name in ("red", "grey", "dark"):
        x, y, rw, rh, p = R[name]
        X0, X1, _Y0, Y1 = bled(name)
        yp = y + Z_PLINTH * p
        w.plinth(X0, X1, y, yp, (ID_PLINTH,))
        w.splash(X0, X1, yp, y + 1.6 * p, sheet + (ID_STRIP,), 0.34, 0.30, 0.24, 0.45)
        w.runs(X0, X1, y + 2.0 * p, Y1, sheet, 0.13, 110.0)
        w.shelter(X0, X1, y + rh - 0.6 * p, y + rh - 0.15 * p, sheet, 0.10)
    x, y, rw, rh, p = R["goods"]
    w.splash(x - PAD, x + rw + PAD, y - PAD, y + rh, (ID_DOOR, ID_DFRAME), 0.32, 0.45, 0.30, 0.8)
    w.add("D", x - PAD, x + rw + PAD, y - PAD, y + rh + PAD, lambda Y, X, nz: 0.06 * nz("blotch")
          + 0.10 * atlas.smoothstep(0.4, 1.7, nz("runs")), (ID_DOOR,))
    w.add("R", x - PAD, x + rw + PAD, y, y + 1.4 * p, lambda Y, X, nz: 0.26 * nz("speck"),
          (ID_DFRAME,))
    x, y, rw, rh, p = R["shelter"]
    w.add("D", *bled("shelter"), lambda Y, X, nz: 0.06 + 0.16 * nz("blotch") * nz("big"),
          (ID_RUBBER, ID_MARK, ID_DDOOR))
    x, y, rw, rh, p = R["base"]
    w.plinth(x - PAD, x + rw + PAD, y, y + rh, (ID_CONC,))
    w.add("D", *bled("base"), lambda Y, X, nz: 0.08 + 0.14 * nz("blotch"), (ID_CONC,))
    x, y, rw, rh, p = R["walk"]
    w.door(x + 4, x + rw - 4, y, y + rh - 4, (ID_WALK,), handle=(x + 12, y + 1.02 * p))
    x, y, rw, rh, p = R["entry"]
    w.door(x, x + rw, y, y + rh, (ID_OFRAME,))
    w.roof(0, ATLAS, ROOF_Y0, ROOF_ROWS, ROOF_RUN, (ID_ROOF,))
    w.add("D", 0, ATLAS, ROOF_Y0 - PAD, ROOF_Y0 + ROOF_ROWS + PAD,
          lambda Y, X, nz: 0.05 + 0.10 * nz("big") * nz("blotch"), (ID_ROOF,))
    for name in ("skip_s", "skip_e"):
        x, y, rw, rh, p = R[name]
        w.add("R", *bled(name), lambda Y, X, nz: 0.28 * nz("speck") + 0.12 * nz("blotch")
              * atlas.smoothstep(0.4, 1.6, nz("runs")), (ID_SKIP,))
        w.splash(x - PAD, x + rw + PAD, y, y + rh, (ID_SKIP,), 0.30, 0.35, 0.2, 0.5, ppm=p)
    w.add("D", *bled("duct"), lambda Y, X, nz: 0.08 + 0.10 * nz("blotch"), (ID_DUCT,))
    w.add("D", *bled("bin"), lambda Y, X, nz: 0.06 + 0.14 * nz("blotch"), (ID_BIN,))
    for f in FLOORS.values():
        DF.weather(w, f, ID_FLOOR, bleed=PAD)
    return w


# =============================================================== painting
def paint(ss=atlas.SS):
    """Paint once: ids, shade, AO and height. Colour comes later, per variant."""
    check_regions()
    c = atlas.Canvas(ATLAS, ss, PPM)
    paint_roof(c)
    paint_eave(c)
    paint_sheet(c, "red", ID_RED, 2)
    paint_sheet(c, "grey", ID_GREY, 7)
    paint_sheet(c, "dark", ID_DARK, 5, strips=False)
    paint_goods(c)
    paint_shelter(c)
    paint_base(c)
    paint_walk(c)
    paint_entry(c)
    paint_window(c, "win", 2)
    paint_window(c, "owin", 2)
    paint_sign(c)
    paint_plant(c)
    for f in FLOORS.values():
        DF.paint(c, f, ID_FLOOR, bleed=PAD)
    atlas.paint_patches(c, PATCHES, PATCH_SPEC)

    c.shade *= 1.0 + 0.018 * atlas.noise(c, 3, 40.0) + 0.010 * atlas.noise(c, 4, 8.0)
    mineral = np.isin(c.mid, (ID_PLINTH, ID_CONC))
    pores = atlas.noise(c, 9, 0.8)
    c.shade[mineral] *= 1.0 + 0.045 * pores[mineral]
    c.height[mineral] += 0.0005 * pores[mineral]
    DF.grain(c, ID_FLOOR, pores)
    weather(c)
    c.pad()
    return c


# ============================================================ LOD3's walls
def far_layers(name):
    """A wall's picture as (s0, s1, z0, z1, u(s), v(z)) layers, the later over
    the earlier, u and v in atlas pixels."""
    _r, _l, top, sheets, items = FAR[name]
    out = []
    for reg, s0, s1 in sheets:
        x, y, w, _h, p = R[reg]
        out.append((s0, s1, 0.0, top, lambda s, x=x, w=w, s0=s0, s1=s1: x + (s - s0) / (s1 - s0) * w,
                    lambda z, y=y, p=p: y + z * p))
    for reg, s, z0 in items:
        x, y, w, h, p = R[reg]
        s0 = s - w / p / 2.0
        out.append((s0, s0 + w / p, z0, z0 + h / p, lambda s, x=x, p=p, s0=s0: x + (s - s0) * p,
                    lambda z, y=y, p=p, z0=z0: y + (z - z0) * p))
    return out


def far(img, decode=lambda v: v, encode=lambda v: v, n=12):
    """Compose LOD3's walls into a finished map, box-filtered from the
    full-size artwork in linear values, their own edges bled round them."""
    src, out = np.asarray(img), np.array(img, dtype=np.float32)
    e = 2 * PAD
    for name, ((x, y, w, h), length, top, _s, _i) in FAR.items():
        S = np.clip((np.arange((w + 2 * e) * n) + 0.5) / n - e, 0.02, w - 0.02) * length / w
        Z = np.clip((np.arange((h + 2 * e) * n) + 0.5) / n - e, 0.02, h - 0.02) * top / h
        row, col = (np.zeros((len(Z), len(S)), np.int32) for _ in range(2))
        for s0, s1, z0, z1, u, v in far_layers(name):
            a, b = np.searchsorted(S, (s0, s1))
            c, d = np.searchsorted(Z, (z0, z1))
            col[c:d, a:b] = np.floor(u(S[a:b])).astype(np.int32)[None, :]
            row[c:d, a:b] = np.floor(v(Z[c:d])).astype(np.int32)[:, None]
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


# ================================================================= export
def lut(variant):
    pal = VARIANTS[variant]
    t = np.zeros((256, 3), np.float32)
    for i, col in FIXED.items():
        t[i] = col
    for i, k in ((ID_RED, "red"), (ID_GREY, "grey"), (ID_DARK, "dark"), (ID_STRIP, "strip"),
                 (ID_TRIM, "strip"), (ID_GUTTER, "strip"), (ID_SILL, "strip"),
                 (ID_BOARD, "strip"), (ID_WALK, "door"), (ID_DOOR, "door"),
                 (ID_DFRAME, "dframe"), (ID_ROOF, "roof")):
        t[i] = pal[k]
    t[ID_FRAME] = [min(255.0, 1.20 * v + 22) for v in pal["strip"]]
    t[ID_OFRAME] = t[ID_FRAME]
    return t


def export(out_dir, ss=atlas.SS):
    """Every pane of the mask is the lit room behind it, neutral grey, the
    hall's dimmer than the office's; the sign's letters an even warm white."""
    os.makedirs(out_dir, exist_ok=True)
    c = paint(ss)
    cav = atlas.cavity(c, radius_px=1.5, depth_m=0.010)
    c.weather.dust(cav, (ID_RED, ID_GREY, ID_DARK, ID_DOOR, ID_ROOF), amount=0.10)
    rough = 0.04 * atlas.noise(c, 13, 20.0)
    path = os.path.join(out_dir, ASSET)
    glass = atlas.coverage(c, ID_GLASS)
    emit = glazing.night_rooms(glass > 0, atlas.emission_colours(c, EMIT))
    for name in ("win", "goods", "walk", "shelter"):
        x0, x1, y0, y1 = (int(round(v)) for v in bled(name))
        emit[y0:y1, x0:x1] = atlas.linear_to_srgb(
            atlas.srgb_to_linear(emit[y0:y1, x0:x1]) * HALL_NIGHT)
    written = [atlas.save(far(atlas.orm(c, SURFACE, rough, 0.4 * cav)), path + "_orm.png"),
               atlas.save(far_normal(atlas.normal_map(c, flat_ids=(ID_GLASS,))),
                          path + "_normal.png"),
               atlas.save(far_colour(emit), path + "_emission.png")]
    low = np.zeros(glass.shape, bool)
    for name in DIM_PANES:
        x0, x1, y0, y1 = (int(round(v)) for v in bled(name))
        low[y0:y1, x0:x1] = True
    for v in VARIANTS:
        rgb = glazing.rooms((glass >= 0.5) & ~low, atlas.albedo(c, lut(v), grime=0.12 * cav))
        rgb = glazing.rooms((glass >= 0.5) & low, rgb, base=DIM_BASE)
        written.append(atlas.save(far_colour(rgb), "%s_albedo_%s.png" % (path, v)))
    return written


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "export":
        for p in export(os.path.join(HERE, "export")):
            print(p)
    else:
        print(__doc__)
