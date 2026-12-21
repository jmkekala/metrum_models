# SPDX-License-Identifier: GPL-3.0-or-later

"""Albedo, ORM, normal and emission atlas, and shared layout, for
elektroniikkatehdas_panel_hall.

Run standalone to bake the textures into export/:

    python3 facade_atlas.py export

build.py imports this module for every number the mesh and the atlas share:
the plan, every height, opening sizes, region rectangles.

The sheet, in rows from the bottom:

    y   4 .. 484   BAY_A, BAY_B   one 6 m bay of the hall's sandwich panels,
                                  ground to coping, 384 x 480 each: A blank,
                                  B with the high strip window. A bay is not
                                  a divisor of the sheet's 16 m, so the hall's
                                  walls are split on the column lines and
                                  every bay samples one of the two; the seam
                                  falls under the painted cover strip.
                   right of them  the roof plan (turned a quarter), the steel
                                  door, the louvre, the dock's concrete base,
                                  the round fans
    y 496 .. 726   SHEET          the office's dark profiled sheet, tiling in
                                  U; both storeys, the dock house and the
                                  plant storey sample it from its foot
    y 738 .. 750   COPE           the coping's folded steel, tiling in U; the
                                  ladder, its cage and the handrail sample it
    y 762 .. 782   PLINTH         the office's concrete plinth, tiling in U
    y 804 .. 1020  unique         the sign, the entrance's two glazed modules,
                                  the two sectional doors' sections, the
                                  ribbon lights, the roof plant, the floor
                                  slabs (scripts/door_floor.py), patches

Rasterising is scripts/atlas.py's, the letters scripts/lettering.py's, the
weather scripts/weathering.py's, placed by weather() below, and the glass
scripts/glazing.py's.
"""

import os
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                "..", "..", "..", "scripts"))
import atlas  # noqa: E402
import door_floor as DF  # noqa: E402
import glazing  # noqa: E402
import lettering  # noqa: E402
import weathering  # noqa: E402

ASSET = "elektroniikkatehdas_panel_hall"
ATLAS = 1024
PPM = 64.0
DPPM = 8.0              # the roof plan
SPPM = 40.0             # the roof plant
LPPM = 48.0             # the plant storey's louvres
RPPM = 12.0             # LOD3's rows of condensers
BPPM = 32.0             # the dock house's concrete base
PAD = 2                 # rows a band or region paints beyond its own edge

# ------------------------------------------------------------------ plan
# Blender frame, front (street) toward -Y, the viewer's right +X.
HX = 15.0               # the hall, 30 m: five bays
YO = -10.5              # the office's front
YH = -7.5               # the hall's front, 3 m behind it
YB = -1.5               # the office's back wall, a column line
YR = 10.5               # the hall's rear
OX1 = -3.0              # the office's right-hand wall, a column line
BAY = 6.0
# the dock house on the right-hand wall, in the rear bay
DX0, DX1 = HX, HX + 2.5
DY0, DY1 = 5.4, 9.6

# ----------------------------------------------------------- heights (m)
Z_PLINTH = 0.3125       # 20 px
Z_TOP = 7.5
ROWS = 6                # panels up the hall
ROW = (Z_TOP - Z_PLINTH) / ROWS         # 1.198 m
Z_DECK = 7.0
COPE_H = 0.125          # the coping's face
COPE_OUT = 0.05
PARAPET = 0.30          # the parapet's thickness
ZL = 3.3125             # the office's first floor, and its sheet's joint
OZ_DECK = 6.5625
OZ_TOP = 6.90625
Z_BASE = 1.0            # the dock house's concrete base
Z_DOCK = 1.2            # its floor and both its doors' sills
DZ_TOP = 4.625          # its roof slab, which runs out over the dock
DZ_WALL = 4.375
PZ_TOP = 9.9            # the plant storey
PZ_WALL = PZ_TOP - COPE_H

# the hall's strip window, painted in BAY_B
HWIN_S0, HWIN_S1 = 0.625, 5.375         # 4.75 m, four lights
HWIN_Z0, HWIN_Z1 = 4.0625, 4.96875
HWIN_D = 0.10

# the office's ribbons: 1.1875 m lights, four to the region
O_LIGHT = 1.1875
O_SILL = 0.90625
O_WIN_H = 1.390625      # 89 px: head 2.297 m over the floor

# the glazed corner: a cut CUT_D deep out of the office's right front corner,
# CUT_H high, holding the door module and one glazing module on the front and
# one glazing module on the return
CUT_D = 0.1875
CUT_H = 2.75
ENT_W, GMOD_W = 1.90625, 2.375
CUT_X0 = OX1 - CUT_D - GMOD_W - ENT_W   # -7.46875
CUT_Y1 = YO + CUT_D + GMOD_W            # -7.9375
LEAF_PX, LEAF_H = 52, 2.109375          # each of the pair; 0.8125 x 2.109 m
CANOPY = (-7.875, OX1, 1.1)             # x0, x1, projection: the accent box
CANOPY_T = 0.34375
CANOPY_BLADE = 0.25

# the grade-level goods door on the right-hand wall
GD_W, GD_H, GD_SECS, GD_WIN = 3.0, 3.5, 5, 3
GD_D = 0.2
GD_Y = 0.3
# the dock door in the dock house's face
DD_W, DD_H, DD_SECS, DD_WIN = 2.625, 3.0, 5, 3
DD_D = 0.2
# steel personnel doors: the rear exit and the dock house's side door
SD_W, SD_H, SD_FRAME, SD_D = 1.0625, 2.1875, 0.0625, 0.15
EXIT_X = 6.0
SIDE_X = 16.25

# the sign: its background on the hall's front, over the joint of bays 2 and 3
TEXT = "ELEKTRONIIKKA"
SIGN_X0, SIGN_Z0 = 6.25, 5.625
SIGN_W, SIGN_H = 8.0, 1.0
CAP, STROKE, TRACK = 0.70, 0.15, 0.09 # m, m, em

# the plant storey on the hall's deck, and its louvres (LOUVRE)
PLANT = (-6.0, 3.0, 0.0, 5.0)           # x0, x1, y0, y1
LV_W, LV_H, LV_Z = 2.4, 1.6, 7.75
# condensers on frames, long side along X
CONDS = [(x, y) for y in (0.9, 3.9) for x in (5.9, 9.0, 12.1)]
CD_L, CD_W, CD_Z0, CD_Z1 = 2.2, 1.1, 0.35, 1.35         # z over the deck
# square cowled exhausts, and round fans
COWLS = [(-9.0, 1.2), (-9.0, 3.8), (-0.5, -4.4), (3.2, -4.4), (6.9, -4.4)]
CW_B, CW_C = 0.45, 0.6                  # the shaft's and the cowl's half side
CW_H, CW_H0, CW_H1 = 0.75, 0.70, 1.15   # the shaft's top, the cowl's foot and top
FANS = [(-12.4, 7.6), (-8.4, 7.6), (5.9, 7.6), (10.6, 7.6)]
FAN_R, FAN_H, FAN_CAP_R, FAN_CAP_H = 0.38, 0.55, 0.5, 0.14
DUCT = (-10.4, -6.0, 2.2, 2.8)          # from the plant storey to the cowls
DUCT_Z = (7.25, 7.85)
OUTLETS = [(-12.0, 5.0), (0.0, 8.4), (13.2, 7.0), (4.6, -2.4), (12.5, -5.0),
           (-9.0, -5.0)]

# ------------------------------------------------------------------- rows
BAY_A, BAY_B = (4, 4, 384, 480), (404, 4, 384, 480)
OFF_Y0, OFF_PX = 496, 230
COPE_Y0, COPE_PX = 738, 12
PLN_Y0, PLN_PX = 762, 20
UNI_Y = 784
PIPE_STRIP = (COPE_Y0 + 3, COPE_Y0 + 9)
SHEET_PITCH, SHEET_H = 0.2, 0.025

# --------------------------------------------------- unique regions, x y w h
PLAN = (806, 4, 168, 260)               # 21 m across, 32.5 m up, at DPPM
SERVICE = (806, 276, 68, 140)
LOUVRE = (884, 276, 115, 77)
DBASE = (884, 363, 134.4, 32)
FAN_S = (884, 411, 96, 22)
FAN_T = (990, 409, 30, 30)              # the cap from above, at 30 px a metre
COND_RS = (884, 446, 100.8, 16.2)       # a row of three on LOD3: its side,
COND_RT = (884, 468, 100.8, 13.2)       # and its top, at RPPM
SIGN = (4, 804, 512, 64)
ENT_D = (526, 804, 122, 176)
ENT_G = (658, 804, 152, 176)
FAR_DOOR = (797, 424, 48, 56)           # LOD3's sectional door, whole, at 16 px/m
GOODS = (820, 804, 192, 89.6)           # a plain section, then the windowed one
RIB = (4, 878, 304, 89)
DOCK = (318, 878, 168, 76.8)
COND_S = (820, 904, 88, 54)
COND_T = (918, 904, 88, 44)
COND_E = (820, 966, 44, 54)
COWL_S = (874, 968, 48, 46)
COWL_T = (932, 958, 48, 48)
FLOORS = {"goods": DF.Floor(4, 977, GD_W, GD_D, tread=-1e3),
          "entrance": DF.Floor(206, 977, ENT_W + GMOD_W + CUT_D, CUT_D,
                               tread=ENT_W / 2.0, spread=0.7),
          "service": DF.Floor(4, 1001, SD_W, SD_D)}

PATCH_NAMES = ("blank", "reveal", "oreveal", "sill", "cope", "upstand", "accent",
               "accent_soffit", "rubber", "galv", "conc", "door_reveal", "duct",
               "sheet", "cond", "condfoot", "felt", "accent_edge")
PATCHES = {n: (82 + 20 * i, 1002, 16, 16) for i, n in enumerate(PATCH_NAMES)}

# ----------------------------------------------------------- material ids
ID_BLANK, ID_PLINTH, ID_PANEL, ID_JOINT, ID_COVER, ID_SHEET = 0, 1, 2, 3, 4, 5
ID_COPE, ID_FRAME, ID_GLASS, ID_SILL, ID_ACCENT, ID_DECK = 6, 7, 8, 9, 10, 11
ID_LAP, ID_DOOR, ID_SDOOR, ID_HANDLE, ID_DARK, ID_GALV = 12, 13, 14, 15, 16, 17
ID_LOUVRE, ID_COND, ID_RUBBER, ID_CONC, ID_LETTER, ID_FLOOR = 18, 19, 20, 21, 22, 23
ID_ALU, ID_FIN = 24, 25

SURFACE = {
    ID_BLANK: (0.95, 0.0), ID_PLINTH: (0.90, 0.0), ID_PANEL: (0.44, 0.0),
    ID_JOINT: (0.70, 0.0), ID_COVER: (0.40, 0.0), ID_SHEET: (0.46, 0.0),
    ID_COPE: (0.45, 0.0), ID_FRAME: (0.42, 0.0), ID_GLASS: (glazing.ROUGHNESS, 0.0),
    ID_SILL: (0.45, 0.0), ID_ACCENT: (0.42, 0.0), ID_DECK: (0.90, 0.0),
    ID_LAP: (0.88, 0.0), ID_DOOR: (0.48, 0.0), ID_SDOOR: (0.48, 0.0),
    ID_HANDLE: (0.32, 0.85), ID_DARK: (0.95, 0.0), ID_GALV: (0.42, 0.65),
    ID_LOUVRE: (0.50, 0.0), ID_COND: (0.48, 0.0), ID_RUBBER: (0.88, 0.0),
    ID_CONC: (0.90, 0.0), ID_LETTER: (0.35, 0.0), ID_FLOOR: DF.SURFACE,
    ID_ALU: (0.38, 0.70), ID_FIN: (0.55, 0.30),
}

# --------------------------------------------------------------- palettes
# One coherent scheme an instance: the hall's panels and cover strips, the
# office's sheet (the dock house's and the plant storey's too), the coping
# and window frames, the accent, the big doors and the sign's letters.
VARIANTS = {
    "white_graphite": {"panel": (200, 203, 201), "cover": (176, 180, 179),
                       "sheet": (62, 66, 69), "cope": (52, 55, 58),
                       "frame": (128, 133, 135), "accent": (38, 108, 110),
                       "door": (150, 155, 156), "letter": (54, 58, 62)},
    "silver_blue": {"panel": (150, 155, 159), "cover": (174, 178, 181),
                    "sheet": (46, 60, 82), "cope": (40, 50, 66),
                    "frame": (150, 155, 159), "accent": (170, 96, 56),
                    "door": (168, 172, 174), "letter": (36, 46, 64)},
    "sand_graphite": {"panel": (190, 180, 160), "cover": (168, 159, 141),
                      "sheet": (68, 67, 66), "cope": (56, 55, 54),
                      "frame": (132, 129, 124), "accent": (122, 48, 44),
                      "door": (158, 151, 138), "letter": (62, 58, 56)},
}
DEFAULT_VARIANT = "white_graphite"

FIXED = {
    ID_BLANK: (52, 52, 52), ID_PLINTH: (142, 141, 137), ID_GLASS: glazing.BASE,
    ID_DECK: (126, 128, 128), ID_LAP: (112, 114, 114), ID_HANDLE: (168, 168, 166),
    ID_DARK: (26, 26, 27), ID_GALV: (156, 159, 159), ID_LOUVRE: (126, 131, 134),
    ID_COND: (188, 190, 186), ID_RUBBER: (34, 34, 35), ID_CONC: (146, 145, 140),
    ID_FLOOR: DF.COLOUR, ID_ALU: (164, 167, 168), ID_FIN: (92, 96, 98),
}

BAND_IDS = {
    "SHEET": ((OFF_Y0 - PAD, OFF_Y0 + OFF_PX + PAD), {ID_SHEET}),
    "COPE": ((COPE_Y0 - PAD, COPE_Y0 + COPE_PX + PAD), {ID_COPE}),
    "PLINTH": ((PLN_Y0 - PAD, PLN_Y0 + PLN_PX + PAD), {ID_PLINTH}),
}

# The candidate-glazing mask, neutral white, and the sign's letters in their
# own cool white, which is how the validator tells them from glazing.
EMIT = {ID_GLASS: (255, 255, 255), ID_LETTER: (188, 220, 255)}
# Linear RGB: LED panels, cooler than the catalog's older works
LIT_FACTOR = (1.0, 0.94, 0.84)

FRAME_H, SASH_H, DOOR_FRAME_H = 0.020, 0.030, 0.020
JOINT_H, COVER_H, LETTER_H = -0.006, 0.012, 0.03


def m(v):
    """Metres -> pixels."""
    return v * PPM


# ============================================================== the panels
def paint_panels(c, rect, u0, z0, z1, bleed=PAD):
    """The hall's wall over *rect*, whose lower-left corner is *u0* metres
    along the wall from a column line and *z0* up it, to height *z1*: smooth
    flat sandwich panels laid level, a hairline joint every ROW, a cover
    strip on each column line, the cast plinth under them. Tone goes by row,
    so a rect cut out of the wall (the sign's) meets it unseen."""
    x, y, w, h = rect
    X0, X1, Y0, Y1 = x - bleed, x + w + bleed, y - bleed, y + h + bleed
    c.paint(X0, X1, Y0, Y1, ID_PANEL, 1.0, 1.0, height=0.0)
    sy, sx, Y, X = c.field(X0, X1, Y0, Y1)
    z = z0 + (Y - y) / PPM
    row = np.floor((z - Z_PLINTH) / ROW).astype(np.int64)
    c.shade[sy, sx] *= 1.0 + 0.025 * (atlas.hash_unit(row + 9, 5) - 0.5)

    def row_y(zz):
        return y + m(zz - z0)
    for k in range(1, ROWS):
        yj = row_y(Z_PLINTH + k * ROW)
        if Y0 < yj < Y1:
            c.mul(X0, X1, yj - 1.8, yj + 1.8, 0.96, ao=0.92)
            c.paint(X0, X1, yj - 0.55, yj + 0.55, ID_JOINT, 0.80, 0.72, height=JOINT_H)
    # the cover strips
    hw = m(0.10)
    k = int(np.floor(u0 / BAY)) - 1
    while k * BAY < u0 + w / PPM + BAY:
        xc = x + m(k * BAY - u0)
        a, b = max(X0, xc - hw), min(X1, xc + hw)
        if b > a:
            c.mul(max(X0, xc - hw - 2.0), min(X1, xc + hw + 2.0), Y0, Y1, 0.94, ao=0.88)
            c.paint(a, b, Y0, Y1, ID_COVER, 1.0, 1.0)
            sy, sx, Y, X = c.field(a, b, Y0, Y1)
            c.height[sy, sx] = COVER_H * np.clip((hw - np.abs(X - xc)) / 1.5, 0.0, 1.0)
        k += 1
    if z0 < Z_PLINTH:
        paint_plinth(c, X0, X1, y - bleed, row_y(Z_PLINTH), row_y(0.0))
    if z1 >= Z_TOP - 1e-6:                      # under the coping's drip
        yd = row_y(Z_TOP - COPE_H)
        c.mul(X0, X1, yd - 2.5, Y1, 0.86, ao=0.80)
        c.mul(X0, X1, yd - 6.0, yd - 2.5, 0.96, ao=0.92)


def paint_plinth(c, x0, x1, y0, y1, yg):
    """The cast plinth from ground row *yg* to *y1*, a flashing over it."""
    c.paint(x0, x1, y0, y1, ID_PLINTH, 1.0, 1.0, height=-0.01)
    sy, sx, Y, X = c.field(x0, x1, y0, y1)
    z = np.clip((Y - yg) / PPM, 0.0, None)
    c.shade[sy, sx] *= 0.88 + 0.12 * np.clip(z / 0.2, 0.0, 1.0)
    c.ao[sy, sx] = 0.86 + 0.14 * np.clip(z / 0.2, 0.0, 1.0)
    c.mul(x0, x1, y1 - 2.0, y1, 0.80, ao=0.78)


MULL = 1.5
HEAD, FOOT = 3, 4


def _bar(c, a0, a1, b0, b1, mid=ID_FRAME, h=FRAME_H, ao=0.88, shade=1.0, axes="xy"):
    c.paint(a0, a1, b0, b1, mid, shade, ao)
    c.bevel(a0, a1, b0, b1, h, 1.0, axes=axes)


def _light(c, a0, a1, b0, b1):
    """A pane in its frame, the head rail occluding its top."""
    c.paint(a0, a1, b0, b1, ID_GLASS, 1.0, 0.92, height=0.0)
    c.mul(a0, a1, b1 - 2, b1, 0.92, ao=0.86)


def paint_bays(c):
    """The two bays: blank, and with the high strip window."""
    for rect in (BAY_A, BAY_B):
        paint_panels(c, rect, 0.0, 0.0, Z_TOP)
    x, y, _w, _h = BAY_B
    x0, x1 = x + m(HWIN_S0), x + m(HWIN_S1)
    y0, y1 = y + m(HWIN_Z0), y + m(HWIN_Z1)
    c.mul(x0 - 3, x1 + 3, y0 - 3, y1 + 3, 0.95, ao=0.90)
    c.paint(x0, x1, y0, y1, ID_FRAME, 1.0, 1.0)
    c.bevel(x0, x1, y0, y1, FRAME_H, 1.0)
    pitch = (x1 - x0) / 4.0
    for i in range(4):
        _light(c, x0 + i * pitch + (3 if i == 0 else MULL),
               x0 + (i + 1) * pitch - (3 if i == 3 else MULL), y0 + FOOT, y1 - HEAD)
    c.paint(x0 - 2, x1 + 2, y0 - 2.5, y0, ID_SILL, 1.0, 1.0, height=0.02)
    c.mul(x0 - 2, x1 + 2, y0 - 4.5, y0 - 2.5, 0.86, ao=0.80)
    c.mul(x0, x1, y1 - 3, y1, 0.84, ao=0.78)            # the reveal's occlusion


def paint_sign(c):
    """ELEKTRONIIKKA: thirteen separate letters standing off the panels, the
    wall behind them painted as the bays are."""
    paint_panels(c, SIGN, SIGN_X0 - OX1, SIGN_Z0, SIGN_Z0 + SIGN_H)
    cap, wt = m(CAP), m(STROKE)
    x, y, w, h = SIGN
    wide = lettering.text_width(TEXT, cap, TRACK, wt)
    if wide + wt > w - 8:
        raise ValueError("the sign is %.0f px wide on a %d px region" % (wide + wt, w))
    bx, by = x + (w - wide) / 2.0, y + (h - cap) / 2.0
    # each letter's contact shade on the wall, then the letter
    lettering.text(c, TEXT, bx + 0.6, by - 1.2, cap, wt + 2.0, None, TRACK - 2.0 / cap,
                   shade=0.80, ao=0.70)
    lettering.text(c, TEXT, bx, by, cap, wt, ID_LETTER, TRACK, shade=1.0, ao=1.0,
                   height=LETTER_H)


# =============================================================== the bands
def paint_sheet(c):
    """The office's dark profiled sheet: vertical trapezoidal ribs every
    SHEET_PITCH, a folded flashing at its foot, where a storey ends too."""
    y0, h = OFF_Y0, OFF_PX
    c.paint(0, ATLAS, y0 - PAD, y0 + h + PAD, ID_SHEET, 1.0, 1.0, height=0.0)
    sy, sx, Y, X = c.field(0, ATLAS, y0 - PAD, y0 + h + PAD)
    p = m(SHEET_PITCH)
    t = np.abs((X % p) / p - 0.5)
    c.height[sy, sx] = SHEET_H * np.clip((0.34 - t) / 0.10, 0.0, 1.0)
    c.shade[sy, sx] *= np.where(t > 0.34, 0.93, 1.0)
    c.ao[sy, sx] = np.where(t > 0.34, 0.86, np.where(t > 0.24, 0.94, 1.0))
    c.paint(0, ATLAS, y0 - PAD, y0 + 4.0, ID_SHEET, 1.06, 1.0, height=SHEET_H)
    c.mul(0, ATLAS, y0 + 4.0, y0 + 5.5, 0.82, ao=0.80)


def paint_cope(c):
    """The coping's folded steel, a lapped joint every 2 m."""
    y0, y1 = COPE_Y0 - PAD, COPE_Y0 + COPE_PX + PAD
    c.paint(0, ATLAS, y0, y1, ID_COPE, 1.0, 1.0, height=0.0)
    for k in range(8):
        c.paint(m(2.0 * k + 1.0) - 0.4, m(2.0 * k + 1.0) + 0.4, y0, y1, ID_COPE, 0.86, 0.92)


def paint_plinth_band(c):
    paint_plinth(c, 0, ATLAS, PLN_Y0 - PAD, PLN_Y0 + PLN_PX + PAD, PLN_Y0)


# ================================================================ glazing
def paint_ribbon(c):
    """Four of the office's ribbon lights: slim dark frames, a tall opening
    light at the left of every other one."""
    x, y, w, h = RIB
    c.paint(x - PAD, x + w + PAD, y - PAD, y + h + PAD, ID_FRAME, 1.0, 1.0, height=0.0)
    c.bevel(x - 4, x + w + 4, y, y + h, FRAME_H, 1.0, axes="y")
    p = m(O_LIGHT)
    for i in range(4):
        a0, a1 = x + i * p + MULL, x + (i + 1) * p - MULL
        b0, b1 = y + FOOT, y + h - HEAD
        if i % 2 == 0:
            s1 = a0 + 26
            _bar(c, a0, s1, b0, b1, h=SASH_H)
            _light(c, a0 + 2.5, s1 - 2.5, b0 + 2.5, b1 - 2.5)
            _light(c, s1 + 1.5, a1, b0, b1)
        else:
            _light(c, a0, a1, b0, b1)
    c.paint(x - PAD, x + w + PAD, y - PAD, y + 1.5, ID_SILL, 1.0, 1.0, height=0.02)


def paint_entrance(c):
    """The entrance: a pair of glazed leaves under a transom light; and the
    glazed corner's module, two tall lights over a low rail."""
    x, y, w, h = ENT_D
    F = 9
    c.paint(x - PAD, x + w + PAD, y - PAD, y + h + PAD, ID_FRAME, 1.0, 1.0,
            height=DOOR_FRAME_H)
    yl = y + m(LEAF_H)
    for i in range(2):
        a0 = x + F + i * LEAF_PX
        a1 = a0 + LEAF_PX
        c.paint(a0, a1, y, yl, ID_FRAME, 1.06, 0.95)
        c.bevel(a0, a1, y, yl, SASH_H, 1.0)
        _light(c, a0 + 4, a1 - 4, y + 9, yl - 5)
        hx = a1 - 6.5 if i == 0 else a0 + 6.5
        c.paint(hx - 1.2, hx + 1.2, y + m(0.80), y + m(1.40), ID_HANDLE, 1.0, 0.95,
                height=0.045)
    c.mul(x + F + LEAF_PX - 0.5, x + F + LEAF_PX + 0.5, y, yl, 0.55, ao=0.6)
    _light(c, x + F, x + w - F, yl + 5, y + h - 5)
    c.paint(x + F, x + w - F, y - PAD, y + 2.5, ID_ALU, 1.0, 0.9, height=0.01)
    x, y, w, h = ENT_G
    c.paint(x - PAD, x + w + PAD, y - PAD, y + h + PAD, ID_FRAME, 1.0, 1.0,
            height=DOOR_FRAME_H)
    p = w / 2.0
    for i in range(2):
        a0, a1 = x + i * p + (3 if i == 0 else 1.5), x + (i + 1) * p - (3 if i else 1.5)
        _light(c, a0, a1, y + 6, yl)
        _light(c, a0, a1, y + m(LEAF_H) + 5, y + h - 5)
    c.mul(x, x + w, y, y + 2, 0.9, ao=0.85)


def paint_sections(c, rect, n_lights):
    """A sectional door's two kinds of section, plain below and windowed
    above: smooth steel, a shallow line across the middle, a dark seal."""
    x, y, w, h = rect
    sec = h / 2.0
    for j in range(2):
        b0 = y + j * sec
        c.paint(x - PAD, x + w + PAD, b0 - (PAD if j == 0 else 0), b0 + sec + (PAD if j else 0),
                ID_DOOR, 1.0, 1.0, height=0.0)
        c.paint(x - PAD, x + w + PAD, b0, b0 + 1.0, ID_RUBBER, 1.2, 0.75, height=-0.004)
        c.mul(x - PAD, x + w + PAD, b0 + 1.0, b0 + 2.2, 0.90, ao=0.88)
        if j == 0:
            c.paint(x - PAD, x + w + PAD, b0 + sec / 2 - 0.5, b0 + sec / 2 + 0.5, ID_DOOR,
                    0.90, 0.92, height=-0.004)
            continue
        pitch = (w - 16) / n_lights
        for i in range(n_lights):
            a0 = x + 8 + i * pitch + 5
            a1 = a0 + pitch - 10
            _bar(c, a0 - 2, a1 + 2, b0 + 10, b0 + sec - 9, ID_RUBBER, 0.008, 0.85)
            _light(c, a0, a1, b0 + 12, b0 + sec - 11)
    for e0, e1 in ((x - PAD, x + 3), (x + w - 3, x + w + PAD)):
        c.mul(e0, e1, y, y + h, 0.88, ao=0.84)


def paint_far_door(c):
    """The goods door whole and small, for LOD3's one face a door: without
    its row of lights the door would go dark at night on that tier."""
    x, y, w, h = FAR_DOOR
    sec = h / GD_SECS
    c.paint(x - PAD, x + w + PAD, y - PAD, y + h + PAD, ID_DOOR, 0.97, 0.97, height=0.0)
    for j in range(1, GD_SECS):
        c.paint(x - PAD, x + w + PAD, y + j * sec - 0.3, y + j * sec + 0.3, ID_DOOR, 0.72, 0.8)
    b0 = y + GD_WIN * sec
    for i in range(4):
        a0 = x + 2 + i * 11 + 1.25
        c.paint(a0 - 0.5, a0 + 9.0, b0 + 2.0, b0 + sec - 1.7, ID_RUBBER, 1.0, 0.9)
        _light(c, a0, a0 + 8.5, b0 + 2.5, b0 + sec - 2.2)


def paint_service(c):
    """A steel personnel door, a vision panel, a kick plate, a lever."""
    x, y, w, h = SERVICE
    F = m(SD_FRAME)
    c.paint(x - PAD, x + w + PAD, y - PAD, y + h + PAD, ID_SDOOR, 0.88, 0.9,
            height=DOOR_FRAME_H)
    l0, l1, t = x + F, x + w - F, y + h - F
    c.paint(l0, l1, y - PAD, t, ID_SDOOR, 1.0, 0.96, height=0.0)
    c.mul(l0, l1, t - 2, t, 0.88, ao=0.84)
    _bar(c, l1 - 24, l1 - 9, y + m(1.30), y + m(1.85), ID_RUBBER, 0.008)
    _light(c, l1 - 22.5, l1 - 10.5, y + m(1.30) + 1.5, y + m(1.85) - 1.5)
    c.paint(l0 + 2, l1 - 2, y + 2, y + m(0.22), ID_ALU, 0.95, 0.95, height=0.003)
    hx, hy = l1 - 6, y + m(1.0)
    c.paint(hx - 1.5, hx + 1.5, hy - 5, hy + 5, ID_HANDLE, 1.0, 0.9, height=0.01)
    c.stroke((hx, hy + 2), (hx - 8, hy + 2), 2.2, ID_HANDLE, 1.0, 0.9, height=0.04)


# ============================================================= roof plant
def _slats(c, p0, p1, q0, q1, pitch, mid, back=ID_DARK):
    """Level louvre blades over a dark opening."""
    c.paint(p0, p1, q0, q1, back, 0.8, 0.5, height=-0.01)
    sy, sx, Y, X = c.field(p0, p1, q0, q1)
    t = ((Y - q0) % pitch) / pitch
    blade = t > 0.32
    c.mid[sy, sx] = np.where(blade, mid, back)
    c.shade[sy, sx] = np.where(blade, 0.86 + 0.18 * t, 0.7)
    c.height[sy, sx] = np.where(blade, 0.015 * t, -0.01)
    c.ao[sy, sx] = np.where(blade, 0.75 + 0.25 * t, 0.5)


def paint_louvre(c):
    x, y, w, h = LOUVRE
    c.paint(x - PAD, x + w + PAD, y - PAD, y + h + PAD, ID_LOUVRE, 1.05, 1.0, height=0.01)
    for i in range(2):
        a0 = x + 3 + i * (w - 3) / 2.0
        _slats(c, a0, a0 + (w - 3) / 2.0 - 3, y + 3, y + h - 3, 4.8, ID_LOUVRE)


def paint_condensers(c):
    """A condenser's long side, end and top at SPPM, the frame it stands on
    in the sides' lower CD_Z0: pale casing, coil fins, two fans on top."""
    foot = CD_Z0 * SPPM
    for rect, end in ((COND_S, False), (COND_E, True)):
        x, y, w, h = rect
        c.paint(x - PAD, x + w + PAD, y - PAD, y + h + PAD, ID_COND, 1.0, 1.0, height=0.0)
        c.paint(x - PAD, x + w + PAD, y - PAD, y + foot, ID_DARK, 1.0, 0.5, height=-0.01)
        for a in (x - PAD, x + w * 0.5 - 1.5, x + w - 3):
            c.paint(a, a + 3 + (PAD if a != x + w * 0.5 - 1.5 else 0), y - PAD, y + foot,
                    ID_GALV, 0.8, 0.8, height=0.0)
        b0, b1 = y + foot + 4, y + h - 5
        if end:
            c.paint(x + 5, x + w - 5, b0 + 2, b1 - 2, ID_COND, 0.94, 0.95, height=-0.004)
            c.paint(x + w - 11, x + w - 9, b0 + 12, b0 + 18, ID_HANDLE, 1.0, 0.9)
            continue
        for i in range(2):
            a0 = x + 4 + i * (w - 4) / 2.0
            a1 = a0 + (w - 4) / 2.0 - 4
            c.paint(a0, a1, b0, b1, ID_FIN, 0.9, 0.7, height=-0.008)
            sy, sx, Y, X = c.field(a0, a1, b0, b1)
            c.shade[sy, sx] *= np.where(((Y - b0) % 3.0) < 1.0, 0.72, 1.0)
    x, y, w, h = COND_T
    c.paint(x - PAD, x + w + PAD, y - PAD, y + h + PAD, ID_COND, 1.0, 1.0, height=0.0)
    for i in range(2):
        cx, cy, r = x + w * (0.25 + 0.5 * i), y + h / 2.0, h * 0.40
        c.disc(cx, cy, r + 1.5, ID_COND, 0.86, 0.85, height=0.012)
        c.disc(cx, cy, r, ID_DARK, 1.0, 0.45, height=-0.02)
        for k in range(5):
            a = 2 * np.pi * k / 5.0 + 0.4 * i
            c.stroke((cx, cy), (cx + 0.8 * r * np.cos(a), cy + 0.8 * r * np.sin(a)), 4.0,
                     ID_FIN, 0.55, 0.6)
        for q in (0.45, 0.78):
            c.disc(cx, cy, r * q + 0.45, ID_FIN, 1.1, 0.8, inner=r * q - 0.45, height=0.0)
        c.disc(cx, cy, r * 0.2, ID_FIN, 1.0, 0.8, height=0.0)
    c.paint(x + w / 2 - 0.5, x + w / 2 + 0.5, y, y + h, ID_COND, 0.8, 0.85, height=-0.003)


def paint_condenser_rows(c):
    """A row of condensers for LOD3, its side and its top: the units, and
    between them the deck and the shade a gap shows."""
    xs = sorted({cx for cx, _cy in CONDS})
    a0 = xs[0] - CD_L / 2.0
    for rect in (COND_RS, COND_RT):
        x, y, w, h = rect
        c.paint(x - PAD, x + w + PAD, y - PAD, y + h + PAD, ID_DECK, 0.62, 0.7, height=0.0)
        for cx in xs:
            u0 = x + (cx - CD_L / 2.0 - a0) * RPPM
            u1 = u0 + CD_L * RPPM
            if rect is COND_RT:
                c.paint(u0, u1, y - PAD, y + h + PAD, ID_COND, 1.0, 1.0)
                for k in (0.25, 0.75):
                    c.disc(u0 + k * (u1 - u0), y + h / 2.0, 0.4 * h, ID_DARK, 1.6, 0.6)
            else:
                yf = y + CD_Z0 * RPPM
                c.paint(u0, u1, y - PAD, yf, ID_DARK, 1.0, 0.6)
                c.paint(u0, u1, yf, y + h + PAD, ID_COND, 1.0, 1.0)
                for k in (0.03, 0.52):
                    c.paint(u0 + k * (u1 - u0), u0 + (k + 0.45) * (u1 - u0), yf + 1.2,
                            y + h - 1.5, ID_FIN, 0.82, 0.8)


def paint_exhausts(c):
    """The square exhausts' side (shaft, then the louvred cowl) and top, the
    round fans' side and cap."""
    x, y, w, h = COWL_S
    c.paint(x - PAD, x + w + PAD, y - PAD, y + h + PAD, ID_COND, 1.0, 1.0, height=0.0)
    y1 = y + CW_H0 * SPPM
    c.mul(x - PAD, x + w + PAD, y1 - 5, y1, 0.70, ao=0.6)
    c.paint(x - PAD, x + w + PAD, y - PAD, y + 3, ID_COND, 0.85, 0.85)
    c.paint(x - PAD, x + w + PAD, y1, y1 + 1.2, ID_COND, 1.08, 1.0, height=0.006)
    _slats(c, x + 4, x + w - 4, y1 + 3, y + h - 4, 3.0, ID_COND)
    x, y, w, h = COWL_T
    c.paint(x - PAD, x + w + PAD, y - PAD, y + h + PAD, ID_COND, 1.0, 1.0, height=0.0)
    for d in (0.0, 1.0):
        c.stroke((x, y + d * h), (x + w, y + (1 - d) * h), 1.0, ID_COND, 0.86, 0.95,
                 clip=(x, y, w, h), height=0.004)
    c.bevel(x - PAD, x + w + PAD, y - PAD, y + 1.5, 0.004, 1.0, axes="y")
    x, y, w, h = FAN_S
    c.paint(x - PAD, x + w + PAD, y - PAD, y + h + PAD, ID_COND, 1.0, 1.0, height=0.0)
    c.paint(x - PAD, x + w + PAD, y - PAD, y + 3, ID_COND, 0.85, 0.85, height=0.005)
    c.mul(x - PAD, x + w + PAD, y + h - 5, y + h + PAD, 0.72, ao=0.6)
    x, y, w, h = FAN_T
    c.paint(x - PAD, x + w + PAD, y - PAD, y + h + PAD, ID_COND, 1.0, 1.0, height=0.0)
    cx, cy = x + w / 2.0, y + h / 2.0
    c.disc(cx, cy, w * 0.30, ID_COND, 0.80, 0.85, height=0.006)
    c.disc(cx, cy, w * 0.24, ID_COND, 1.06, 1.0, height=0.012)


def paint_dock_base(c):
    """The dock house's cast base, at BPPM: formwork joints, tie holes."""
    x, y, w, h = DBASE
    c.paint(x - PAD, x + w + PAD, y - PAD, y + h + PAD, ID_CONC, 1.0, 1.0, height=0.0)
    for u in (1.25, 2.5, 3.75):
        c.paint(x + u * BPPM - 0.3, x + u * BPPM + 0.3, y, y + h, ID_CONC, 0.84, 0.85)
    for u in (0.4, 0.85, 1.65, 2.1, 2.9, 3.35, 4.0):
        for v in (0.3, 0.75):
            c.disc(x + u * BPPM, y + v * BPPM, 0.7, ID_CONC, 0.72, 0.8)
    c.mul(x - PAD, x + w + PAD, y + h - 1.5, y + h + PAD, 0.82, ao=0.8)


# ----------------------------------------------------------------- the plan
def plan_px(x, y):
    """Atlas pixel of plan point (x, y): the plan lies turned a quarter, the
    building's length up the sheet."""
    px, py, _w, _h = PLAN
    return px + (YR - y) * DPPM, py + (x + HX) * DPPM


def prect(x0, x1, y0, y1):
    """A plan rect as a pixel rect (x0, x1, y0, y1)."""
    ax, ay = plan_px(x0, y1)
    bx, by = plan_px(x1, y0)
    return ax, bx, ay, by


def paint_plan(c):
    """The decks at DPPM: single-ply felt in 2 m sheets, dressed up the
    parapets, the outlets, the plant's shade at its feet."""
    x, y, w, h = PLAN
    c.paint(x - PAD, x + w + PAD, y - PAD, y + h + PAD, ID_DECK, 1.0, 1.0, height=0.0)
    sy, sx, Y, X = c.field(x - PAD, x + w + PAD, y - PAD, y + h + PAD)
    f = ((X - x) / DPPM) % 1.5
    c.mid[sy, sx] = np.where(f < 0.10, ID_LAP, ID_DECK)
    c.height[sy, sx] = np.where(f < 0.10, 0.003, 0.0)
    a = prect(-HX, OX1, YO, YB)
    c.mul(a[0], a[1], a[2] - PAD, a[3], 0.95)           # the office's deck
    a = prect(DX0, DX1, DY0 - 1.0, DY1 + 0.9)
    c.paint(a[0], a[1], a[2], a[3] + PAD, ID_DECK, 0.92, 1.0, height=0.0)
    edges = [(-HX, HX, YR - 0.6, YR), (-HX, -HX + 0.6, YB, YR), (HX - 0.6, HX, YH, YR),
             (OX1, HX, YH, YH + 0.6), (OX1, OX1 + 0.6, YH, YB), (-HX, OX1, YB, YB + 0.6),
             (-HX, OX1, YO, YO + 0.6), (-HX, -HX + 0.6, YO, YB),
             (OX1 - 0.6, OX1, YO, YB), (-HX, OX1, YB - 0.4, YB)]
    for e in edges:
        a = prect(*e)
        c.mul(a[0], a[1], a[2], a[3], 0.90, ao=0.80)
    x0, x1, y0, y1 = PLANT
    feet = [(x0 - 0.3, x1 + 0.3, y0 - 0.3, y1 + 0.3)]
    feet += [(cx - CD_L / 2 - 0.2, cx + CD_L / 2 + 0.2, cy - CD_W / 2 - 0.2, cy + CD_W / 2 + 0.2)
             for cx, cy in CONDS]
    feet += [(cx - 0.65, cx + 0.65, cy - 0.65, cy + 0.65) for cx, cy in COWLS]
    feet.append((DUCT[0], DUCT[1], DUCT[2] - 0.15, DUCT[3] + 0.15))
    for e in feet:
        a = prect(*e)
        c.mul(a[0], a[1], a[2], a[3], 0.84, ao=0.70)
    for fx, fy in FANS:
        px, py = plan_px(fx, fy)
        c.disc(px, py, 0.62 * DPPM, None, 0.84, 0.75)
        # under the fan's drum, and all that LOD3 shows of it
        c.disc(px, py, 0.36 * DPPM, ID_COND, 1.0, 1.0)
    for ox, oy in OUTLETS:
        px, py = plan_px(ox, oy)
        c.disc(px, py, 0.30 * DPPM, ID_LAP, 0.8, 0.8)
        c.disc(px, py, 0.13 * DPPM, ID_DARK, 1.0, 0.5)


def paint_patches(c):
    atlas.paint_patches(c, PATCHES, {
        "blank": (ID_BLANK, 1.0, 1.0), "reveal": (ID_COVER, 0.92, 0.86),
        "oreveal": (ID_FRAME, 0.90, 0.84), "sill": (ID_SILL, 1.0, 0.95),
        "cope": (ID_COPE, 1.06, 1.0), "upstand": (ID_DECK, 0.92, 0.86),
        "accent": (ID_ACCENT, 1.0, 1.0), "accent_soffit": (ID_ACCENT, 0.92, 0.86),
        "rubber": (ID_RUBBER, 1.0, 0.9), "galv": (ID_GALV, 1.0, 1.0),
        "conc": (ID_CONC, 1.0, 1.0), "door_reveal": (ID_FRAME, 0.95, 0.86),
        "duct": (ID_COND, 0.9, 0.95), "sheet": (ID_SHEET, 0.95, 0.95),
        "cond": (ID_COND, 1.0, 1.0), "condfoot": (ID_GALV, 0.72, 0.7),
        "felt": (ID_DECK, 1.0, 1.0), "accent_edge": (ID_ACCENT, 1.08, 1.0),
    })


# ================================================================= checks
def check_regions():
    """Fail the bake if two regions overlap, meet the bands or run off the
    sheet, or do not fit what samples them."""
    low = {"bay_a": BAY_A, "bay_b": BAY_B, "plan": PLAN, "service": SERVICE,
           "louvre": LOUVRE, "dbase": DBASE, "fan_s": FAN_S, "fan_t": FAN_T,
           "cond_rs": COND_RS, "cond_rt": COND_RT, "far_door": FAR_DOOR}
    high = {"sign": SIGN, "ent_d": ENT_D, "ent_g": ENT_G, "goods": GOODS, "rib": RIB,
            "dock": DOCK, "cond_s": COND_S, "cond_t": COND_T, "cond_e": COND_E,
            "cowl_s": COWL_S, "cowl_t": COWL_T}
    high.update({"floor_" + k: f.rect for k, f in FLOORS.items()})
    high.update({"patch_" + k: r for k, r in PATCHES.items()})
    bad = atlas.region_problems(low, ATLAS)
    bad += atlas.region_problems(high, ATLAS, bands_top=UNI_Y)
    bad += ["%s runs into the bands" % k for k, r in low.items() if r[1] + r[3] + 8 > OFF_Y0]
    fits = [("bays", BAY_A, (m(BAY), m(Z_TOP))), ("sign", SIGN, (m(SIGN_W), m(SIGN_H))),
            ("ribbon", RIB, (m(4 * O_LIGHT), m(O_WIN_H))),
            ("door module", ENT_D, (m(ENT_W), m(CUT_H))),
            ("glazing module", ENT_G, (m(GMOD_W), m(CUT_H))),
            ("goods door", GOODS, (m(GD_W), 2 * m(GD_H / GD_SECS))),
            ("dock door", DOCK, (m(DD_W), 2 * m(DD_H / DD_SECS))),
            ("steel door", SERVICE, (m(SD_W), m(SD_H))),
            ("plan", PLAN, ((YR - YO) * DPPM, (DX1 + HX) * DPPM)),
            ("condenser", COND_S, (CD_L * SPPM, CD_Z1 * SPPM)),
            ("louvre", LOUVRE, (LV_W * LPPM, LV_H * LPPM)),
            ("dock base", DBASE, ((DY1 - DY0) * BPPM, Z_BASE * BPPM))]
    for name, r, (w, h) in fits:
        if abs(r[2] - w) > 0.5 or abs(r[3] - h) > 0.5:
            bad.append("the %s's region is not %.1f x %.1f px" % (name, w, h))
    if OZ_TOP - ZL > OFF_PX / PPM + 1e-6 or DZ_WALL - Z_BASE > OFF_PX / PPM:
        bad.append("the sheet band is lower than a wall that samples it")
    if 2 * LEAF_PX + 18 != ENT_D[2]:
        bad.append("the entrance's leaves do not fill its module")
    if bad:
        raise ValueError("atlas layout: " + "; ".join(bad))


# ================================================================ weather
def weather(c):
    """A building of the last ten years, kept clean: the module's level cut
    to about a half, no rust, no algae but the plinth's film. V is height
    from the ground on the bays, the plinth band and the dock's base; the
    sheet band is sampled from each storey's foot, so it carries noise and
    runs only."""
    steel = (ID_DECK, ID_LAP, ID_SHEET, ID_COPE, ID_FRAME, ID_DOOR, ID_SDOOR, ID_GALV, ID_LOUVRE,
             ID_COND, ID_ACCENT, ID_HANDLE, ID_ALU, ID_FIN, ID_SILL)
    w = weathering.Weather(c, clean=(ID_GLASS, ID_LETTER), steel=steel)
    w.grime(0.025)
    w.fade((ID_SHEET, ID_COPE, ID_ACCENT, ID_DOOR, ID_SDOOR), amount=0.05, base=0.01)
    panel = (ID_PANEL, ID_COVER, ID_JOINT)
    w.wash(panel, 0.006)
    for x, y, rw, rh in (BAY_A, BAY_B):
        yp = y + m(Z_PLINTH)
        w.plinth(x - PAD, x + rw + PAD, y, yp, (ID_PLINTH,))
        w.splash(x - PAD, x + rw + PAD, yp, y + rh, panel, amount=0.12, fall=0.25, specks=0.08)
        yd = y + m(Z_TOP - COPE_H)
        w.runs(x - PAD, x + rw + PAD, yd - 80, yd, panel, 0.07, fall=30.0)
    x, y, _w, _h = BAY_B
    w.runs(x + m(HWIN_S0), x + m(HWIN_S1), y + m(HWIN_Z0) - 34, y + m(HWIN_Z0) - 3, panel,
           0.08, fall=14.0)
    w.plinth(0, ATLAS, PLN_Y0, PLN_Y0 + PLN_PX + PAD, (ID_PLINTH,))
    w.runs(0, ATLAS, OFF_Y0, OFF_Y0 + OFF_PX, (ID_SHEET,), 0.04, fall=70.0)
    x, y, rw, rh = DBASE
    w.plinth(x - PAD, x + rw + PAD, y, y + rh + PAD, (ID_CONC,), ppm=BPPM)
    x, y, rw, rh = PLAN
    w.add("D", x - PAD, x + rw + PAD, y - PAD, y + rh + PAD, lambda Y, X, nz: 0.02
          + 0.05 * nz("big"), (ID_DECK, ID_LAP))
    for ox, oy in OUTLETS:
        px, py = plan_px(ox, oy)
        w.spot(px, py, 5.0, (ID_DECK, ID_LAP), amount=0.14)
    x, y, rw, rh = SERVICE
    w.door(x + 4, x + rw - 4, y, y + rh - 4, (ID_SDOOR,), handle=(x + rw - 12, y + m(1.0)))
    for x, y, rw, rh in (GOODS, DOCK):
        w.add("D", x, x + rw, y, y + rh, lambda Y, X, nz: 0.03 + 0.05 * nz("blotch"),
              (ID_DOOR,))
    for x, y, rw, rh in (COND_S, COND_E, COWL_S, FAN_S):
        w.splash(x, x + rw, y, y + rh, (ID_GALV, ID_COND), amount=0.10, fall=0.2, ppm=SPPM)
    for f in FLOORS.values():
        DF.weather(w, f, ID_FLOOR, bleed=PAD)
    return w


# =============================================================== painting
def paint(ss=atlas.SS):
    """Paint once: ids, shade, AO and height. Colour comes later, per variant."""
    check_regions()
    c = atlas.Canvas(ATLAS, ss, PPM)
    paint_sheet(c)
    paint_cope(c)
    paint_plinth_band(c)
    c.check_bands(BAND_IDS)
    paint_bays(c)
    paint_sign(c)
    paint_ribbon(c)
    paint_entrance(c)
    paint_sections(c, GOODS, 4)
    paint_sections(c, DOCK, 3)
    paint_far_door(c)
    paint_service(c)
    paint_louvre(c)
    paint_condensers(c)
    paint_condenser_rows(c)
    paint_exhausts(c)
    paint_dock_base(c)
    paint_plan(c)
    for f in FLOORS.values():
        DF.paint(c, f, ID_FLOOR, bleed=PAD)
    paint_patches(c)

    c.shade *= 1.0 + 0.010 * atlas.noise(c, 3, 40.0) + 0.006 * atlas.noise(c, 4, 8.0)
    deck = np.isin(c.mid, (ID_DECK, ID_LAP))
    fine = atlas.noise(c, 11, 0.7)
    c.shade[deck] *= 1.0 + 0.03 * atlas.noise(c, 6, 6.0)[deck] + 0.05 * fine[deck]
    mineral = np.isin(c.mid, (ID_PLINTH, ID_CONC))
    pores = atlas.noise(c, 9, 0.8)
    c.shade[mineral] *= 1.0 + 0.04 * pores[mineral]
    c.height[mineral] += 0.0004 * pores[mineral]
    DF.grain(c, ID_FLOOR, pores)
    weather(c)
    c.pad()
    return c


def lut(variant):
    pal = VARIANTS[variant]
    t = np.zeros((256, 3), np.float32)
    for i, col in FIXED.items():
        t[i] = col
    for key, ids in (("panel", (ID_PANEL,)), ("cover", (ID_COVER,)), ("sheet", (ID_SHEET,)),
                     ("cope", (ID_COPE,)), ("frame", (ID_FRAME, ID_SILL)),
                     ("accent", (ID_ACCENT,)), ("door", (ID_DOOR,)), ("letter", (ID_LETTER,))):
        for i in ids:
            t[i] = pal[key]
    t[ID_JOINT] = [0.72 * v for v in pal["panel"]]
    t[ID_SDOOR] = [min(255.0, 1.25 * v) for v in pal["sheet"]]
    return t


def export(out_dir, ss=atlas.SS):
    """Every pane of the mask is the lit room behind it, neutral grey; the
    sign's letters are an even cool white; nothing else glows."""
    os.makedirs(out_dir, exist_ok=True)
    c = paint(ss)
    cav = atlas.cavity(c, radius_px=1.5, depth_m=0.008)
    c.weather.dust(cav, (ID_JOINT, ID_SHEET, ID_CONC), amount=0.10)
    rough = 0.03 * atlas.noise(c, 13, 20.0)
    path = os.path.join(out_dir, ASSET)
    glass = atlas.coverage(c, ID_GLASS)
    written = [atlas.save(atlas.orm(c, SURFACE, rough, 0.5 * cav), path + "_orm.png"),
               atlas.save(atlas.normal_map(c, flat_ids=(ID_GLASS,)), path + "_normal.png"),
               atlas.save(glazing.night_rooms(glass > 0, atlas.emission_colours(c, EMIT)),
                          path + "_emission.png")]
    for v in VARIANTS:
        rgb = glazing.rooms(glass >= 0.5, atlas.albedo(c, lut(v), grime=0.20 * cav))
        written.append(atlas.save(rgb, "%s_albedo_%s.png" % (path, v)))
    return written


if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    if len(sys.argv) > 1 and sys.argv[1] == "export":
        for p in export(os.path.join(here, "export")):
            print(p)
    else:
        print(__doc__)
