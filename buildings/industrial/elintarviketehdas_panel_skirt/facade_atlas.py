# SPDX-License-Identifier: GPL-3.0-or-later

"""Albedo, ORM, normal and emission atlas, and shared layout, for
elintarviketehdas_panel_skirt.

Run standalone to bake the textures into export/:

    python3 facade_atlas.py export

build.py imports this module for every number the mesh and the atlas share:
the plan, every height, opening sizes, region rectangles.

The sheet, in rows from the bottom:

    y   4 .. 676   BAYS           two bays of the core's sandwich panels side by
                                  side, ground to coping, 304 px each: 64
                                  texels/m up the wall, 47.5-50.7 along it.
                                  A wall face spans one bay or the pair
                   right of them  the roof plan, the doors, the silo's side,
                                  the roof plant, the ribbon, the sign
    y 684 .. 761   BASE           the skirt's concrete base, tiling in U
    y 767 .. 885   SHEET          the skirt's dark upright sheet, tiling in U,
                                  35 texels/m up the wall
    y 891 .. 971   ROOF           the skirt's roof sheet, tiling in U, V from
                                  the eave up the slope
    y 977 .. 989   COPE           folded steel: coping, gutter, downpipes,
                                  ladders and handrails
    y 1001 .. 1018 unique         floor slabs (scripts/door_floor.py), patches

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

ASSET = "elintarviketehdas_panel_skirt"
ATLAS = 1024
PPM = 64.0
DPPM = 8.0              # the core's roof plan
SPPM = 32.0             # the silos and the air handlers
CPPM = 26.0             # the coolers
LPPM = 48.0             # the wall louvres and the dock numbers
PAD = 2                 # rows a band or region paints beyond its own edge

# ------------------------------------------------------------------ plan
# Blender frame, front (street) toward -Y, the viewer's right +X. The walls
# are 38 x 30 m, centred on the origin.
X0, X1 = -19.0, 19.0
Y0, Y1 = -15.0, 15.0
CX, CY = 13.0, -9.0     # the core's right-hand wall, and its front
SX = -7.0               # the skirt's left end on the front
BAY_X, BAY_Y = 6.4, 6.0     # the core's joints: five bays by four

# ----------------------------------------------------------- heights (m)
Z_PLINTH = 0.3          # the core's own low plinth
ROW = 1.2               # the panels
Z_BAND0, Z_BAND1 = 7.5, 8.1     # the one dark band, a half panel
Z_TOP = 10.5
COPE_H = 0.15           # the coping's face, dark
COPE_OUT = 0.05
PARAPET = 0.30          # its thickness
Z_DECK = 9.9
Z_BASE = 1.2            # the skirt's concrete base, and the dispatch floor
Z_EAVE = 4.6            # the skirt's soffit
FASCIA = 0.15           # and its gutter
EAVE_OUT = 0.30
VERGE = 0.08
Z_RIDGE = 5.8           # its roof against the core
ZL = 3.0                # the offices' upper floor

# the docks on the right-hand wall: houses DW wide, their centres in y
DOCKS = (-10.0, -3.5, 3.0)
DW = 3.6
DX1 = X1 + 2.5          # their face
DZ_WALL = 4.45          # their roof slab runs from here to the soffit
DD_W, DD_H, DD_SECS, DD_WIN, DD_D = 2.625, 3.0, 5, 3, 0.2
# the dock houses' side doors and the exits: steel personnel doors
SD_W, SD_H, SD_FRAME, SD_D = 1.0625, 2.1875, 0.0625, 0.15
SIDE_X = X1 + 0.85
EXIT_X = 3.4            # on the rear wall
EXIT_Y = -1.0           # on the left wall
SHELTER = (0.45, 0.35, 0.20)    # out from the face, jamb pads' width, head's height
PLATE = 0.625           # the docks' number plates, on the skirt beside them
PLATE_Z = 3.25

# the entrance on the core's own wall: a glazed leaf beside a fixed light,
# under a transom
ENT_X = -9.4
ENT_W, ENT_H, ENT_D_ = 2.1875, 2.75, 0.2
LEAF_W, LEAF_H = 1.0, 2.109375
CANOPY = (-11.3, SX, 2.2)       # x0, x1, projection
CANOPY_Z = (2.8125, 3.0625)

# two short ribbons of five lights, one a floor, left of the entrance
O_LIGHT, O_N = 1.046875, 5
O_SILL, O_WIN_H = 0.90, 1.203125
RIB_X = -18.42
O_D = 0.12

# wall louvres: (wall, centre along x or y)
LV_W, LV_H, LV_Z = 1.2, 0.8, 5.3
LOUVRES = {"left": (12.0, 6.0), "rear": ()}

# the sign, over the entrance and the dark band
TEXT = "LEIPOMO"
SIGN_W, SIGN_H = 6.0, 1.59375
SIGN_X0, SIGN_Z0 = ENT_X - SIGN_W / 2.0, 8.4375
CAP, STROKE, TRACK = 0.90, 0.17, 0.12       # m, m, em

# the silos at the right-hand wall's rear end, on a pad
SILO_R, SILO_X, SILO_Y = 1.2, X1 + 1.65, (9.75, 12.6)
SILO_Z, SILO_TOP, SILO_CAP = 8.5, 9.0, 0.35
SILO_FOOT = 1.3                             # the steel skirt under the shell
PAD_RECT, PAD_H = (X1, X1 + 2.9, 8.35, 14.0), 0.15

# the core's roof: heights over the deck
COOLERS = [(2.6, 10.4), (7.9, 10.4)]        # a row of dry coolers, long along X
CL_L, CL_W, CL_Z0, CL_Z1 = 4.4, 2.0, 0.35, 1.60
AHUS = [(-11.0, 3.2), (-4.6, 3.2), (6.6, 2.4)]
AH_L, AH_W, AH_H = 2.4, 1.5, 1.4
DUCT = (-9.8, -5.8, 2.9, 3.5, 0.35, 0.95)   # between the first two
VENTS = [(-15.6, -4.6), (-8.4, -4.6), (-1.2, -4.6), (6.0, -4.6), (-15.6, 9.6), (-5.0, 10.4)]
VENT_W, VENT_H, VENT_TW, VENT_T = 1.5, 0.42, 1.2, 0.62
OUTLETS = [(-12.0, -0.6), (0.6, -0.6), (10.2, -1.0), (-12.0, 11.8), (-1.6, 12.6), (11.2, 6.4)]

# ------------------------------------------------------------------- rows
BAYS = (4, 4, 608, 672)
BAY_PX = 304
BASE_Y0, BASE_PX = 684, 77
SHEET_Y0, SHEET_PX = 767, 118
ROOF_Y0, ROOF_PX = 891, 80
COPE_Y0, COPE_PX = 977, 12
PIPE_STRIP = (COPE_Y0 + 3, COPE_Y0 + 9)
SHEET_PPM = SHEET_PX / (Z_EAVE - Z_BASE)    # up the wall
SLOPE = ((X1 + EAVE_OUT - CX) ** 2 + (Z_RIDGE - Z_EAVE - FASCIA) ** 2) ** 0.5
RIB_PITCH, RIB_H = 0.25, 0.035
SEAM_PITCH, SEAM_H = 0.5, 0.030

# --------------------------------------------------- unique regions, x y w h
PLAN = (624, 4, 256, 192)
SERVICE = (888, 4, 68, 140)
FAR_DOOR = (964, 4, 53, 52.8)           # LOD3's dock front, shelter and door, at 16 px/m
VENT_R = (964, 64, 34, 34)              # a roof vent from above
LOUVRE = (962, 106, 57.6, 38.4)
PLATES = [(888 + 40 * i, 156, 30, 30) for i in range(3)]
SILO = (624, 204, 120, 272)             # half round, mirrored; ground to shell top
ENT = (752, 204, 140, 176)
COOL_T = (902, 204, 114.4, 52)
COOL_S = (902, 264, 114.4, 32.5)
COOL_E = (902, 305, 52, 32.5)
AHU_E = (964, 305, 48, 44.8)
DOCK = (752, 392, 168, 76.8)            # a plain section, then the windowed one
AHU_S = (930, 392, 76.8, 44.8)
AHU_T = (930, 445, 76.8, 30)
RIB = (624, 484, 335, 77)
SIGN = (624, 572, 384, 102)
FLOORS = {"entrance": DF.Floor(4, 1001, ENT_W, ENT_D_, tread=1.55, spread=0.6),
          "service": DF.Floor(152, 1001, SD_W, SD_D)}

PATCH_NAMES = ("blank", "reveal", "oreveal", "sill", "cope", "upstand", "canopy",
               "soffit", "rubber", "galv", "conc", "door_reveal", "duct", "sheet",
               "ahu", "foot", "vent", "roofdark", "silo", "slope")
PATCHES = {n: (232 + 20 * i, 1002, 16, 16) for i, n in enumerate(PATCH_NAMES)}

# ----------------------------------------------------------- material ids
ID_BLANK, ID_PLINTH, ID_PANEL, ID_JOINT, ID_COVER, ID_BAND = 0, 1, 2, 3, 4, 5
ID_SHEET, ID_ROOF, ID_COPE, ID_FRAME, ID_GLASS, ID_SILL = 6, 7, 8, 9, 10, 11
ID_DECK, ID_LAP, ID_DOOR, ID_SDOOR, ID_HANDLE, ID_DARK = 12, 13, 14, 15, 16, 17
ID_GALV, ID_LOUVRE, ID_UNIT, ID_RUBBER, ID_CONC, ID_LETTER = 18, 19, 20, 21, 22, 23
ID_FLOOR, ID_ALU, ID_FIN, ID_SILO, ID_VENT, ID_PLATE = 24, 25, 26, 27, 28, 29

SURFACE = {
    ID_BLANK: (0.95, 0.0), ID_PLINTH: (0.90, 0.0), ID_PANEL: (0.46, 0.0),
    ID_JOINT: (0.70, 0.0), ID_COVER: (0.42, 0.0), ID_BAND: (0.46, 0.0),
    ID_SHEET: (0.48, 0.0), ID_ROOF: (0.52, 0.0), ID_COPE: (0.45, 0.0),
    ID_FRAME: (0.42, 0.0), ID_GLASS: (glazing.ROUGHNESS, 0.0), ID_SILL: (0.45, 0.0),
    ID_DECK: (0.90, 0.0), ID_LAP: (0.88, 0.0), ID_DOOR: (0.50, 0.0),
    ID_SDOOR: (0.48, 0.0), ID_HANDLE: (0.32, 0.85), ID_DARK: (0.95, 0.0),
    ID_GALV: (0.42, 0.65), ID_LOUVRE: (0.50, 0.0), ID_UNIT: (0.48, 0.0),
    ID_RUBBER: (0.88, 0.0), ID_CONC: (0.90, 0.0), ID_LETTER: (0.38, 0.0),
    ID_FLOOR: DF.SURFACE, ID_ALU: (0.38, 0.70), ID_FIN: (0.55, 0.30),
    ID_SILO: (0.40, 0.0), ID_VENT: (0.45, 0.0), ID_PLATE: (0.45, 0.0),
}

# --------------------------------------------------------------- palettes
# Core and skirt: the panels, and the one dark colour of the skirt's sheet,
# the band, the coping, the frames and the sign's letters. The skirt's roof
# is the same sheet a little lighter, as a slope to the sky weathers.
VARIANTS = {
    "light_grey_graphite": {"panel": (184, 188, 189), "sheet": (56, 60, 64),
                            "roof": (72, 76, 79), "door": (104, 108, 111)},
    "cream_brown": {"panel": (203, 191, 162), "sheet": (72, 56, 46),
                    "roof": (86, 71, 61), "door": (118, 108, 96)},
    "white_blue_grey": {"panel": (205, 207, 204), "sheet": (68, 84, 102),
                        "roof": (84, 98, 113), "door": (106, 115, 124)},
    "sand_green": {"panel": (187, 173, 143), "sheet": (46, 66, 54),
                   "roof": (62, 80, 69), "door": (102, 110, 100)},
}
DEFAULT_VARIANT = "light_grey_graphite"

FIXED = {
    ID_BLANK: (52, 52, 52), ID_PLINTH: (146, 145, 140), ID_GLASS: glazing.BASE,
    ID_DECK: (122, 124, 124), ID_LAP: (108, 110, 110), ID_HANDLE: (168, 168, 166),
    ID_DARK: (26, 26, 27), ID_GALV: (156, 159, 159), ID_UNIT: (180, 183, 181),
    ID_RUBBER: (32, 32, 33), ID_CONC: (152, 150, 145), ID_FLOOR: DF.COLOUR,
    ID_ALU: (164, 167, 168), ID_FIN: (92, 96, 98), ID_SILO: (190, 193, 191),
    ID_VENT: (172, 176, 176), ID_PLATE: (206, 206, 200),
}

BAND_IDS = {
    "BASE": ((BASE_Y0 - PAD, BASE_Y0 + BASE_PX + PAD), {ID_CONC}),
    "SHEET": ((SHEET_Y0 - PAD, SHEET_Y0 + SHEET_PX + PAD), {ID_SHEET}),
    "ROOF": ((ROOF_Y0 - PAD, ROOF_Y0 + ROOF_PX + PAD), {ID_ROOF}),
    "COPE": ((COPE_Y0 - PAD, COPE_Y0 + COPE_PX + PAD), {ID_COPE}),
}

# The candidate-glazing mask, neutral white, and the sign's letters in their
# own warm white, which is how the validator tells them from glazing.
EMIT = {ID_GLASS: (255, 255, 255), ID_LETTER: (255, 226, 176)}
LIT_FACTOR = (1.0, 0.92, 0.78)      # linear RGB: neutral white works lighting

FRAME_H, SASH_H, DOOR_FRAME_H = 0.020, 0.030, 0.020
JOINT_H, COVER_H, LETTER_H = -0.007, 0.012, 0.03


def m(v):
    """Metres -> pixels."""
    return v * PPM


# ============================================================== the panels
def tone(bay, row):
    """A panel's own shade, 4 percent either way: sheets from different coils."""
    return 1.0 + 0.085 * (atlas.hash_unit(np.asarray(row) + 31, np.asarray(bay) * 7 + 3) - 0.5)


def paint_panels(c, rect, bay0, bays, z0, z1):
    """The core's wall over *rect*: *bays* bays side by side from number
    *bay0*, heights *z0* to *z1*: smooth flat panels laid level, a hairline
    joint every ROW, a narrow cover strip on each column line, the one dark
    band, the cast plinth. bays < 1: a cut-out inside one bay (the sign's)."""
    x, y, w, h = rect
    ax, bx, ay, by = x - PAD, x + w + PAD, y - PAD, y + h + PAD
    c.paint(ax, bx, ay, by, ID_PANEL, 1.0, 1.0, height=0.0)
    sy, sx, Y, X = c.field(ax, bx, ay, by)
    z = z0 + (Y - y) / PPM
    row = np.floor((z - Z_PLINTH) / ROW).astype(np.int64)
    over = z > Z_BAND1
    row = np.where(over, 20 + np.floor((z - Z_BAND1) / ROW).astype(np.int64), row)
    bay = np.full(row.shape, bay0, np.int64)
    if bays >= 1:
        bay = bay0 + np.clip(np.floor((X - x) / (w / bays)), 0, bays - 1).astype(np.int64)
    c.shade[sy, sx] *= tone(bay, row)

    def row_y(zz):
        return y + m(zz - z0)
    joints = [Z_PLINTH + ROW * k for k in range(1, 6)] + [Z_BAND0, Z_BAND1, Z_BAND1 + ROW]
    if z0 < Z_BAND0:
        c.paint(ax, bx, row_y(Z_BAND0), row_y(Z_BAND1), ID_BAND, 1.0, 1.0, height=0.0)
    for zj in joints:
        yj = row_y(zj)
        if ay < yj < by:
            c.mul(ax, bx, yj - 2.2, yj + 1.2, 0.95, ao=0.90)
            c.paint(ax, bx, yj - 0.6, yj + 0.6, ID_JOINT, 0.80, 0.70, height=JOINT_H)
    if bays >= 1:
        hw = 2.2                            # 4.4 px: a 9 cm strip at the bays' density
        for k in range(int(bays) + 1):
            xc = x + k * w / bays
            a, b = max(ax, xc - hw), min(bx, xc + hw)
            c.mul(max(ax, a - 1.5), min(bx, b + 1.5), ay, by, 0.95, ao=0.88)
            for q0, q1, mid in ((ay, row_y(Z_BAND0), ID_COVER),
                                (row_y(Z_BAND0), row_y(Z_BAND1), ID_BAND),
                                (row_y(Z_BAND1), by, ID_COVER)):
                c.paint(a, b, q0, q1, mid, 1.0, 1.0)
            sy, sx, Y, X = c.field(a, b, ay, by)
            c.height[sy, sx] = COVER_H * np.clip((hw - np.abs(X - xc)) / 1.2, 0.0, 1.0)
    if z0 < Z_PLINTH:
        paint_cast(c, ax, bx, ay, row_y(Z_PLINTH), row_y(0.0), ID_PLINTH)
    if z1 >= Z_TOP - 1e-6:                      # under the coping's drip
        yd = row_y(Z_TOP - COPE_H)
        c.mul(ax, bx, yd - 2.5, by, 0.86, ao=0.80)
        c.mul(ax, bx, yd - 7.0, yd - 2.5, 0.96, ao=0.92)


def paint_cast(c, x0, x1, y0, y1, yg, mid):
    """Cast concrete from ground row *yg* to *y1*, a flashing over it."""
    c.paint(x0, x1, y0, y1, mid, 1.0, 1.0, height=-0.01)
    sy, sx, Y, X = c.field(x0, x1, y0, y1)
    z = np.clip((Y - yg) / PPM, 0.0, None)
    c.shade[sy, sx] *= 0.88 + 0.12 * np.clip(z / 0.25, 0.0, 1.0)
    c.ao[sy, sx] = 0.86 + 0.14 * np.clip(z / 0.25, 0.0, 1.0)
    c.mul(x0, x1, y1 - 2.0, y1, 0.78, ao=0.76)


def paint_base(c):
    """The skirt's precast base: 4 m elements, an upright joint between two,
    a chamfered foot line and lifting-hook plugs."""
    y0, y1 = BASE_Y0, BASE_Y0 + BASE_PX
    paint_cast(c, 0, ATLAS, y0 - PAD, y1 + PAD, y0, ID_CONC)
    for k in range(4):
        sy, sx, Y, X = c.field(256 * k, 256 * (k + 1), y0 - PAD, y1)
        c.shade[sy, sx] *= (0.97, 1.03, 0.99, 1.02)[k]
        c.paint(256 * k + 127, 256 * k + 129, y0 - PAD, y1, ID_CONC, 0.62, 0.70, height=-0.02)
        for u in (30, 226):
            c.disc(256 * k + 128 + (u if u < 128 else u - 256), y1 - 14, 1.4, ID_CONC, 0.76, 0.8)


def paint_sheet(c):
    """The skirt's dark sheet: upright trapezoidal ribs every RIB_PITCH, a
    drip flashing at the foot, the soffit's shade at the head."""
    y0, y1 = SHEET_Y0 - PAD, SHEET_Y0 + SHEET_PX + PAD
    c.paint(0, ATLAS, y0, y1, ID_SHEET, 1.0, 1.0, height=0.0)
    sy, sx, Y, X = c.field(0, ATLAS, y0, y1)
    p = m(RIB_PITCH)
    t = np.abs((X % p) / p - 0.5)
    c.height[sy, sx] = RIB_H * np.clip((0.33 - t) / 0.09, 0.0, 1.0)
    c.shade[sy, sx] *= np.where(t > 0.33, 0.90, 1.0)
    c.ao[sy, sx] = np.where(t > 0.33, 0.82, np.where(t > 0.24, 0.93, 1.0))
    sheet = np.floor((X + 0.5 * p) / (4 * p)).astype(np.int64) % 16     # a metre a sheet
    c.shade[sy, sx] *= 1.0 + 0.05 * (atlas.hash_unit(sheet, 17) - 0.5)
    c.paint(0, ATLAS, y0, SHEET_Y0 + 2.5, ID_SHEET, 1.08, 1.0, height=RIB_H)
    c.mul(0, ATLAS, SHEET_Y0 + 2.5, SHEET_Y0 + 3.5, 0.80, ao=0.80)
    c.mul(0, ATLAS, y1 - PAD - 5, y1, 0.86, ao=0.80)


def paint_roof(c):
    """The skirt's roof: long sheets with a standing seam every SEAM_PITCH, a
    lap across at two thirds, the flashing against the core at the head."""
    y0, y1 = ROOF_Y0 - PAD, ROOF_Y0 + ROOF_PX + PAD
    c.paint(0, ATLAS, y0, y1, ID_ROOF, 1.0, 1.0, height=0.0)
    sy, sx, Y, X = c.field(0, ATLAS, y0, y1)
    p = m(SEAM_PITCH)
    d = np.abs(X % p - p / 2.0)
    c.height[sy, sx] = SEAM_H * np.clip((2.0 - d) / 1.0, 0.0, 1.0)
    c.shade[sy, sx] *= np.where(d < 1.1, 1.10, np.where(d < 2.6, 0.86, 1.0))
    c.ao[sy, sx] = np.where((d >= 1.1) & (d < 2.6), 0.85, 1.0)
    pan = np.floor(X / p).astype(np.int64) % 32
    c.shade[sy, sx] *= 1.0 + 0.05 * (atlas.hash_unit(pan, 5) - 0.5)
    c.mul(0, ATLAS, ROOF_Y0 + ROOF_PX - 3, y1, 0.90, ao=0.80)


def paint_cope(c):
    """Folded steel, a lapped joint every 2 m."""
    y0, y1 = COPE_Y0 - PAD, COPE_Y0 + COPE_PX + PAD
    c.paint(0, ATLAS, y0, y1, ID_COPE, 1.0, 1.0, height=0.0)
    for k in range(8):
        c.paint(m(2.0 * k + 1.0) - 0.4, m(2.0 * k + 1.0) + 0.4, y0, y1, ID_COPE, 0.86, 0.92)


def paint_sign(c):
    """LEIPOMO: seven separate letters standing off the panels, the wall
    behind them painted as its bay is."""
    paint_panels(c, SIGN, 1, 0, SIGN_Z0, SIGN_Z0 + SIGN_H)
    cap, wt = m(CAP), m(STROKE)
    x, y, w, h = SIGN
    wide = lettering.text_width(TEXT, cap, TRACK, wt)
    if wide + wt > w - 8:
        raise ValueError("the sign is %.0f px wide on a %d px region" % (wide + wt, w))
    bx, by = x + (w - wide) / 2.0, y + (h - cap) / 2.0
    lettering.text(c, TEXT, bx + 0.8, by - 1.6, cap, wt + 2.0, None, TRACK - 2.0 / cap,
                   shade=0.82, ao=0.72)
    lettering.text(c, TEXT, bx, by, cap, wt, ID_LETTER, TRACK, shade=1.0, ao=1.0,
                   height=LETTER_H)


# ================================================================ openings
def _bar(c, a0, a1, b0, b1, mid=ID_FRAME, h=FRAME_H, ao=0.88, shade=1.0, axes="xy"):
    c.paint(a0, a1, b0, b1, mid, shade, ao)
    c.bevel(a0, a1, b0, b1, h, 1.0, axes=axes)


def _light(c, a0, a1, b0, b1):
    """A pane in its frame, the head rail occluding its top."""
    c.paint(a0, a1, b0, b1, ID_GLASS, 1.0, 0.92, height=0.0)
    c.mul(a0, a1, b1 - 2, b1, 0.92, ao=0.86)


def paint_ribbon(c):
    """The offices' ribbon: five lights, the second and fourth opening."""
    x, y, w, h = RIB
    c.paint(x - PAD, x + w + PAD, y - PAD, y + h + PAD, ID_FRAME, 1.0, 1.0, height=0.0)
    c.bevel(x - 4, x + w + 4, y, y + h, FRAME_H, 1.0, axes="y")
    p = m(O_LIGHT)
    for i in range(O_N):
        a0, a1 = x + i * p + (3 if i == 0 else 1.5), x + (i + 1) * p - (3 if i == O_N - 1 else 1.5)
        b0, b1 = y + 4, y + h - 3
        if i % 2:
            _bar(c, a0, a1, b0, b1, h=SASH_H)
            _light(c, a0 + 2.8, a1 - 2.8, b0 + 2.8, b1 - 2.8)
        else:
            _light(c, a0, a1, b0, b1)
    c.paint(x - PAD, x + w + PAD, y - PAD, y + 1.5, ID_SILL, 1.0, 1.0, height=0.02)


def paint_entrance(c):
    """The staff entrance: a fixed light over a low panel at the left, a
    glazed leaf at the right, a transom light over both."""
    x, y, w, h = ENT
    F = 5.0
    c.paint(x - PAD, x + w + PAD, y - PAD, y + h + PAD, ID_FRAME, 1.0, 1.0, height=DOOR_FRAME_H)
    yl = y + m(LEAF_H)
    a1 = x + w - F
    a0 = a1 - m(LEAF_W)
    c.paint(a0, a1, y, yl, ID_FRAME, 1.10, 0.95)
    c.bevel(a0, a1, y, yl, SASH_H, 1.0)
    _light(c, a0 + 6, a1 - 6, y + 16, yl - 6)
    c.paint(a0 + 3, a1 - 3, y + 3, y + 13, ID_ALU, 0.95, 0.95, height=0.03)
    c.paint(a0 + 7.6, a0 + 10.0, y + m(0.80), y + m(1.45), ID_HANDLE, 1.0, 0.95, height=0.045)
    _light(c, x + F, a0 - F, y + m(0.62), yl - 1)
    c.paint(x + F, a0 - F, y + 4, y + m(0.62) - 4, ID_FRAME, 1.12, 0.95, height=0.028)
    _light(c, x + F, x + w / 2.0 - 1.5, yl + 5, y + h - 5)
    _light(c, x + w / 2.0 + 1.5, x + w - F, yl + 5, y + h - 5)
    c.paint(x + F, x + w - F, y - PAD, y + 2.0, ID_ALU, 1.0, 0.9, height=0.01)


def paint_dock_door(c):
    """The dock door's two kinds of section, plain below and windowed above."""
    x, y, w, h = DOCK
    sec = h / 2.0
    for j in range(2):
        b0 = y + j * sec
        c.paint(x - PAD, x + w + PAD, b0 - (PAD if j == 0 else 0), b0 + sec + (PAD if j else 0),
                ID_DOOR, 1.0, 1.0, height=0.0)
        c.paint(x - PAD, x + w + PAD, b0, b0 + 1.0, ID_RUBBER, 1.2, 0.75, height=-0.004)
        c.mul(x - PAD, x + w + PAD, b0 + 1.0, b0 + 2.2, 0.90, ao=0.88)
        if j == 0:
            for q in (1 / 3.0, 2 / 3.0):
                c.paint(x - PAD, x + w + PAD, b0 + q * sec - 0.5, b0 + q * sec + 0.5, ID_DOOR,
                        0.88, 0.92, height=-0.004)
            continue
        for u in (0.27, 0.73):
            a = x + u * w
            c.rounded_rect(a - 17, b0 + 9, 34, sec - 18, 5, ID_RUBBER, 1.0, 0.9, height=0.006)
            c.rounded_rect(a - 14.5, b0 + 11.5, 29, sec - 23, 3.5, ID_GLASS, 1.0, 0.92, height=0.0)
    for e0, e1 in ((x - PAD, x + 4), (x + w - 4, x + w + PAD)):
        c.mul(e0, e1, y, y + h, 0.84, ao=0.80)


def paint_far_door(c):
    """A dock's front whole and small, for LOD3's one face: the shelter's
    black pads, the door sunk between them."""
    x, y, w, h = FAR_DOOR
    k = 16.0
    c.paint(x - PAD, x + w + PAD, y - PAD, y + h + PAD, ID_RUBBER, 1.0, 0.9, height=0.0)
    x0, x1 = x + SHELTER[1] * k, x + w - SHELTER[1] * k
    y0, y1 = y + 0.1 * k, y + (0.1 + DD_H) * k
    sec = (y1 - y0) / DD_SECS
    c.paint(x0, x1, y - PAD, y1, ID_DOOR, 0.62, 0.80, height=0.0)
    c.mul(x0, x1, y1 - 8, y1, 0.70)
    for j in range(1, DD_SECS):
        c.paint(x0, x1, y0 + j * sec - 0.3, y0 + j * sec + 0.3, ID_DOOR, 0.48, 0.8)
    b0 = y0 + DD_WIN * sec
    for u in (0.27, 0.73):
        a = x0 + u * (x1 - x0)
        c.paint(a - 4.3, a + 4.3, b0 + 2.2, b0 + sec - 2.2, ID_RUBBER, 1.0, 0.9)
        _light(c, a - 3.7, a + 3.7, b0 + 2.8, b0 + sec - 2.8)


def paint_service(c):
    """A steel personnel door, a vision panel, a kick plate, a lever."""
    x, y, w, h = SERVICE
    F = m(SD_FRAME)
    c.paint(x - PAD, x + w + PAD, y - PAD, y + h + PAD, ID_SDOOR, 0.86, 0.9, height=DOOR_FRAME_H)
    l0, l1, t = x + F, x + w - F, y + h - F
    c.paint(l0, l1, y - PAD, t, ID_SDOOR, 1.0, 0.96, height=0.0)
    c.mul(l0, l1, t - 2, t, 0.88, ao=0.84)
    _bar(c, l0 + 20, l1 - 20, y + m(1.35), y + m(1.80), ID_RUBBER, 0.008)
    _light(c, l0 + 21.5, l1 - 21.5, y + m(1.35) + 1.5, y + m(1.80) - 1.5)
    c.paint(l0 + 2, l1 - 2, y + 2, y + m(0.22), ID_ALU, 0.95, 0.95, height=0.003)
    hx, hy = l1 - 6, y + m(1.0)
    c.paint(hx - 1.5, hx + 1.5, hy - 5, hy + 5, ID_HANDLE, 1.0, 0.9, height=0.01)
    c.stroke((hx, hy + 2), (hx - 8, hy + 2), 2.2, ID_HANDLE, 1.0, 0.9, height=0.04)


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
    c.paint(x - PAD, x + w + PAD, y - PAD, y + h + PAD, ID_LOUVRE, 1.05, 1.0, height=0.02)
    _slats(c, x + 3, x + w - 3, y + 3, y + h - 3, 4.6, ID_LOUVRE)


def paint_plates(c):
    """The docks' numbers, dark on white plates."""
    for i, rect in enumerate(PLATES):
        x, y, w, h = rect
        c.paint(x - PAD, x + w + PAD, y - PAD, y + h + PAD, ID_PLATE, 1.0, 1.0, height=0.008)
        lettering.centred_text(c, str(i + 1), rect, 18.0, 3.6, ID_RUBBER, 0.1, shade=1.0, ao=1.0)


# ============================================================== the plant
def paint_silo(c):
    """Half round a silo, from the pad to the shell's top: welded rings a
    metre and a half high, the darker steel skirt under them with its hatch."""
    x, y, w, h = SILO
    c.paint(x - PAD, x + w + PAD, y - PAD, y + h + PAD, ID_SILO, 1.0, 1.0, height=0.0)
    yf = y + SILO_FOOT * SPPM
    c.paint(x - PAD, x + w + PAD, y - PAD, yf, ID_GALV, 0.86, 0.95, height=0.0)
    c.paint(x - PAD, x + w + PAD, yf - 1.5, yf + 1.5, ID_GALV, 1.0, 0.95, height=0.02)
    c.mul(x - PAD, x + w + PAD, yf - 5.0, yf - 1.5, 0.80, ao=0.78)
    z = SILO_FOOT + 1.5
    k = 0
    while z < SILO_Z - 0.4:
        yj = y + z * SPPM
        c.mul(x - PAD, x + w + PAD, yf + 1.5 if k == 0 else yj - 1.5 * SPPM, yj,
              (0.985, 1.01, 0.995, 1.015, 0.99)[k % 5])
        c.paint(x - PAD, x + w + PAD, yj - 0.45, yj + 0.45, ID_SILO, 0.87, 0.92, height=0.003)
        z += 1.5
        k += 1
    c.paint(x - PAD, x + w + PAD, y + h - 3.0, y + h + PAD, ID_GALV, 1.0, 0.95, height=0.015)
    c.rounded_rect(x + 48, y + 6, 24, 30, 4, ID_DARK, 1.6, 0.7, height=-0.01)


def paint_coolers(c):
    """A dry cooler's top (two rows of fans), long side (coil fins on a
    frame) and end, at CPPM."""
    x, y, w, h = COOL_T
    c.paint(x - PAD, x + w + PAD, y - PAD, y + h + PAD, ID_UNIT, 1.0, 1.0, height=0.0)
    for i in range(4):
        for j in range(2):
            cx, cy, r = x + w * (i + 0.5) / 4.0, y + h * (j + 0.5) / 2.0, 10.6
            c.disc(cx, cy, r + 1.0, ID_UNIT, 0.84, 0.85, height=0.012)
            c.disc(cx, cy, r, ID_DARK, 1.0, 0.45, height=-0.02)
            for k in range(5):
                a = 2 * np.pi * k / 5.0 + 0.5 * i + j
                c.stroke((cx, cy), (cx + 0.8 * r * np.cos(a), cy + 0.8 * r * np.sin(a)), 3.0,
                         ID_FIN, 0.55, 0.6)
            c.disc(cx, cy, r * 0.62 + 0.4, ID_FIN, 1.1, 0.8, inner=r * 0.62 - 0.4, height=0.0)
            c.disc(cx, cy, r * 0.2, ID_FIN, 1.0, 0.8, height=0.0)
    for rect, end in ((COOL_S, False), (COOL_E, True)):
        x, y, w, h = rect
        c.paint(x - PAD, x + w + PAD, y - PAD, y + h + PAD, ID_UNIT, 1.0, 1.0, height=0.0)
        if end:
            c.paint(x + 4, x + w - 4, y + 4, y + h - 5, ID_UNIT, 0.93, 0.95, height=-0.004)
            continue
        for i in range(4):
            a0 = x + 3 + i * (w - 3) / 4.0
            a1 = a0 + (w - 3) / 4.0 - 3
            c.paint(a0, a1, y + 3, y + h - 6, ID_FIN, 0.9, 0.7, height=-0.008)
            sy, sx, Y, X = c.field(a0, a1, y + 3, y + h - 6)
            c.shade[sy, sx] *= np.where(((X - a0) % 2.5) < 0.8, 0.74, 1.0)


def paint_units(c):
    """An air handler's side, end and top; a roof vent from above."""
    for rect, end in ((AHU_S, False), (AHU_E, True)):
        x, y, w, h = rect
        c.paint(x - PAD, x + w + PAD, y - PAD, y + h + PAD, ID_UNIT, 1.0, 1.0, height=0.0)
        c.paint(x - PAD, x + w + PAD, y - PAD, y + 4, ID_GALV, 0.62, 0.7, height=-0.01)
        c.mul(x - PAD, x + w + PAD, y + h - 2, y + h + PAD, 1.05)
        if end:
            _slats(c, x + 7, x + w - 7, y + 12, y + h - 7, 3.4, ID_UNIT)
            continue
        _slats(c, x + 2 * w / 3.0 + 3, x + w - 4, y + 9, y + h - 6, 3.4, ID_UNIT)
        for k in range(1, 3):
            xx = x + w * k / 3.0
            c.paint(xx - 0.4, xx + 0.4, y + 4, y + h, ID_UNIT, 0.80, 0.85, height=-0.004)
        for k in (0.1, 1.1):
            c.paint(x + w * k / 3.0 + 6, x + w * k / 3.0 + 7.5, y + 18, y + 25, ID_HANDLE, 0.9, 0.9)
    x, y, w, h = AHU_T
    c.paint(x - PAD, x + w + PAD, y - PAD, y + h + PAD, ID_UNIT, 0.98, 1.0, height=0.0)
    for k in range(1, 3):
        c.paint(x + w * k / 3.0 - 0.5, x + w * k / 3.0 + 0.5, y, y + h, ID_UNIT, 0.86, 0.95,
                height=0.005)
    x, y, w, h = VENT_R
    c.paint(x - PAD, x + w + PAD, y - PAD, y + h + PAD, ID_VENT, 1.0, 1.0, height=0.0)
    c.bevel(x, x + w, y, y + h, 0.02, 2.0)
    c.paint(x + w / 2 - 0.5, x + w / 2 + 0.5, y, y + h, ID_VENT, 0.84, 0.9, height=0.0)


# ----------------------------------------------------------------- the plan
def plan_px(x, y):
    """Atlas pixel of plan point (x, y) on the core's roof."""
    return PLAN[0] + (x - X0) * DPPM, PLAN[1] + (y - CY) * DPPM


def paint_plan(c):
    """The core's deck: felt in 1 m sheets, dressed up the parapet, the
    outlets, the shade at the plant's feet."""
    x, y, w, h = PLAN
    c.paint(x - PAD, x + w + PAD, y - PAD, y + h + PAD, ID_DECK, 1.0, 1.0, height=0.0)
    sy, sx, Y, X = c.field(x - PAD, x + w + PAD, y - PAD, y + h + PAD)
    f = ((Y - y) / DPPM) % 1.5
    c.mid[sy, sx] = np.where(f < 0.10, ID_LAP, ID_DECK)
    c.height[sy, sx] = np.where(f < 0.10, 0.003, 0.0)

    def shade(x0, x1, y0, y1, k, ao):
        (a, b), (d, e) = plan_px(x0, y0), plan_px(x1, y1)
        c.mul(a, d, b, e, k, ao=ao)
    e = 0.8
    for r in ((X0, CX, CY, CY + e), (X0, CX, Y1 - e, Y1), (X0, X0 + e, CY, Y1),
              (CX - e, CX, CY, Y1)):
        shade(*r, 0.90, 0.80)
    feet = [(px, py, CL_L / 2, CL_W / 2) for px, py in COOLERS]
    feet += [(px, py, AH_L / 2, AH_W / 2) for px, py in AHUS]
    feet += [(px, py, VENT_W / 2, VENT_W / 2) for px, py in VENTS]
    feet.append(((DUCT[0] + DUCT[1]) / 2, (DUCT[2] + DUCT[3]) / 2, (DUCT[1] - DUCT[0]) / 2, 0.3))
    for px, py, rx, ry in feet:
        shade(px - rx - 0.25, px + rx + 0.25, py - ry - 0.25, py + ry + 0.25, 0.82, 0.70)
    # under the vents and the duct, and all that LOD3 shows of them
    for px, py in VENTS:
        for r, mid, k in ((VENT_W / 2, ID_ROOF, 0.55), (VENT_TW / 2, ID_VENT, 0.86)):
            (a, b), (d, f) = plan_px(px - r, py - r), plan_px(px + r, py + r)
            c.paint(a, d, b, f, mid, k, 1.0, height=0.0)
    (a, b), (d, f) = plan_px(DUCT[0], DUCT[2]), plan_px(DUCT[1], DUCT[3])
    c.paint(a, d, b, f, ID_GALV, 1.0, 0.95, height=0.0)
    for ox, oy in OUTLETS:
        px, py = plan_px(ox, oy)
        c.disc(px, py, 0.40 * DPPM, ID_LAP, 0.8, 0.8)
        c.disc(px, py, 0.16 * DPPM, ID_DARK, 1.0, 0.5)


def paint_patches(c):
    atlas.paint_patches(c, PATCHES, {
        "blank": (ID_BLANK, 1.0, 1.0), "reveal": (ID_COVER, 0.92, 0.86),
        "oreveal": (ID_FRAME, 0.95, 0.84), "sill": (ID_SILL, 1.0, 0.95),
        "cope": (ID_COPE, 1.06, 1.0), "upstand": (ID_DECK, 0.92, 0.86),
        "canopy": (ID_COPE, 1.0, 1.0), "soffit": (ID_COPE, 0.90, 0.80),
        "rubber": (ID_RUBBER, 1.0, 0.9), "galv": (ID_GALV, 1.0, 1.0),
        "conc": (ID_CONC, 0.95, 1.0), "door_reveal": (ID_COPE, 0.95, 0.86),
        "duct": (ID_GALV, 1.05, 0.95), "sheet": (ID_SHEET, 0.95, 0.95),
        "ahu": (ID_UNIT, 1.0, 1.0), "foot": (ID_GALV, 0.70, 0.7),
        "vent": (ID_VENT, 0.72, 0.9), "roofdark": (ID_ROOF, 0.95, 0.95),
        "silo": (ID_SILO, 1.0, 1.0), "slope": (ID_CONC, 0.50, 0.7),
    })


# ================================================================= checks
def check_regions():
    """Fail the bake if two regions overlap, meet the bands or run off the
    sheet, or do not fit what samples them."""
    low = {"bays": BAYS, "plan": PLAN, "service": SERVICE, "far_door": FAR_DOOR,
           "vent": VENT_R, "louvre": LOUVRE, "silo": SILO, "ent": ENT, "cool_t": COOL_T,
           "cool_s": COOL_S, "cool_e": COOL_E, "ahu_e": AHU_E, "dock": DOCK, "ahu_s": AHU_S,
           "ahu_t": AHU_T, "rib": RIB, "sign": SIGN}
    low.update({"plate_%d" % i: r for i, r in enumerate(PLATES)})
    high = {"floor_" + k: f.rect for k, f in FLOORS.items()}
    high.update({"patch_" + k: r for k, r in PATCHES.items()})
    bad = atlas.region_problems(low, ATLAS)
    bad += atlas.region_problems(high, ATLAS, bands_top=COPE_Y0 + COPE_PX + PAD)
    bad += ["%s runs into the bands" % k for k, r in low.items() if r[1] + r[3] + 6 > BASE_Y0]
    fits = [("bays", BAYS, (2 * BAY_PX, m(Z_TOP))), ("sign", SIGN, (m(SIGN_W), m(SIGN_H))),
            ("ribbon", RIB, (m(O_N * O_LIGHT), m(O_WIN_H))), ("entrance", ENT, (m(ENT_W), m(ENT_H))),
            ("dock door", DOCK, (m(DD_W), 2 * m(DD_H / DD_SECS))),
            ("steel door", SERVICE, (m(SD_W), m(SD_H))),
            ("plan", PLAN, ((CX - X0) * DPPM, (Y1 - CY) * DPPM)),
            ("silo", SILO, (np.pi * SILO_R * SPPM, SILO_Z * SPPM)),
            ("cooler", COOL_T, (CL_L * CPPM, CL_W * CPPM)),
            ("cooler's side", COOL_S, (CL_L * CPPM, (CL_Z1 - CL_Z0) * CPPM)),
            ("air handler", AHU_S, (AH_L * SPPM, AH_H * SPPM)),
            ("louvre", LOUVRE, (LV_W * LPPM, LV_H * LPPM)),
            ("dock front", FAR_DOOR, (16 * (DD_W + 2 * SHELTER[1]),
                                      16 * (0.1 + DD_H + SHELTER[2])))]
    for name, r, (w, h) in fits:
        if abs(r[2] - w) > 1.0 or abs(r[3] - h) > 1.0:
            bad.append("the %s's region is not %.1f x %.1f px" % (name, w, h))
    if bad:
        raise ValueError("atlas layout: " + "; ".join(bad))


# ================================================================ weather
def weather(c):
    """A food plant of fifteen to thirty years, washed but not new: moderate.
    V is height from the ground on the bays and the base, so runs hang under
    the coping and the band and the foot is dirtier; the sheet's V is height
    over the base; the roof's V runs up from the eave."""
    steel = (ID_DECK, ID_LAP, ID_SHEET, ID_ROOF, ID_BAND, ID_COPE, ID_FRAME, ID_DOOR, ID_SDOOR,
             ID_GALV, ID_LOUVRE, ID_UNIT, ID_HANDLE, ID_ALU, ID_FIN, ID_SILL, ID_VENT, ID_SILO)
    w = weathering.Weather(c, clean=(ID_GLASS, ID_LETTER), steel=steel)
    w.grime(0.035)
    w.fade((ID_SHEET, ID_ROOF, ID_BAND, ID_COPE, ID_DOOR, ID_SDOOR), amount=0.07, base=0.02)
    panel = (ID_PANEL, ID_COVER, ID_JOINT)
    w.wash(panel, 0.009)
    x, y, rw, rh = BAYS
    yp, yd = y + m(Z_PLINTH), y + m(Z_TOP - COPE_H)
    w.plinth(x - PAD, x + rw + PAD, y, yp, (ID_PLINTH,))
    w.splash(x - PAD, x + rw + PAD, yp, y + rh, panel, amount=0.30, fall=0.55, specks=0.16)
    w.runs(x - PAD, x + rw + PAD, yd - 150, yd, panel, 0.15, fall=48.0)
    w.runs(x - PAD, x + rw + PAD, y + m(Z_BAND0) - 90, y + m(Z_BAND0), panel, 0.09, fall=30.0)
    x, y, rw, rh = SIGN
    top = y + m(Z_TOP - COPE_H - SIGN_Z0)
    w.runs(x - PAD, x + rw + PAD, y - PAD, top, panel, 0.15, fall=48.0)
    w.plinth(0, ATLAS, BASE_Y0, BASE_Y0 + BASE_PX, (ID_CONC,))
    w.splash(0, ATLAS, SHEET_Y0, SHEET_Y0 + SHEET_PX, (ID_SHEET,), amount=0.14, fall=0.4,
             specks=0.06, ppm=SHEET_PPM)
    w.runs(0, ATLAS, SHEET_Y0, SHEET_Y0 + SHEET_PX, (ID_SHEET,), 0.07, fall=40.0)
    w.add("D", 0, ATLAS, ROOF_Y0 - PAD, ROOF_Y0 + ROOF_PX + PAD, lambda Y, X, nz: 0.03
          + 0.12 * np.exp(-np.clip(Y - ROOF_Y0, 0, None) / 14.0) * nz("blotch")
          + 0.06 * nz("big"), (ID_ROOF,))
    x, y, rw, rh = PLAN
    w.add("D", x - PAD, x + rw + PAD, y - PAD, y + rh + PAD, lambda Y, X, nz: 0.02
          + 0.06 * nz("big"), (ID_DECK, ID_LAP))
    for ox, oy in OUTLETS:
        px, py = plan_px(ox, oy)
        w.spot(px, py, 6.0, (ID_DECK, ID_LAP), amount=0.16)
    x, y, rw, rh = SERVICE
    w.door(x + 4, x + rw - 4, y, y + rh - 4, (ID_SDOOR,), handle=(x + rw - 12, y + m(1.0)))
    x, y, rw, rh = DOCK
    w.add("D", x, x + rw, y, y + rh, lambda Y, X, nz: 0.05 + 0.08 * nz("blotch"), (ID_DOOR,))
    x, y, rw, rh = SILO
    w.runs(x - PAD, x + rw + PAD, y + 40, y + rh - 3, (ID_SILO,), 0.12, fall=60.0)
    w.splash(x - PAD, x + rw + PAD, y, y + rh, (ID_GALV,), amount=0.20, fall=0.3, ppm=SPPM)
    for f in FLOORS.values():
        DF.weather(w, f, ID_FLOOR, bleed=PAD)
    return w


# =============================================================== painting
def paint(ss=atlas.SS):
    """Paint once: ids, shade, AO and height. Colour comes later, per variant."""
    check_regions()
    c = atlas.Canvas(ATLAS, ss, PPM)
    paint_base(c)
    paint_sheet(c)
    paint_roof(c)
    paint_cope(c)
    c.check_bands(BAND_IDS)
    paint_panels(c, BAYS, 0, 2, 0.0, Z_TOP)
    paint_sign(c)
    paint_ribbon(c)
    paint_entrance(c)
    paint_dock_door(c)
    paint_far_door(c)
    paint_service(c)
    paint_louvre(c)
    paint_plates(c)
    paint_silo(c)
    paint_coolers(c)
    paint_units(c)
    paint_plan(c)
    for f in FLOORS.values():
        DF.paint(c, f, ID_FLOOR, bleed=PAD)
    paint_patches(c)

    c.shade *= 1.0 + 0.012 * atlas.noise(c, 3, 40.0) + 0.006 * atlas.noise(c, 4, 8.0)
    deck = np.isin(c.mid, (ID_DECK, ID_LAP))
    fine = atlas.noise(c, 11, 0.7)
    c.shade[deck] *= 1.0 + 0.03 * atlas.noise(c, 6, 6.0)[deck] + 0.05 * fine[deck]
    mineral = np.isin(c.mid, (ID_PLINTH, ID_CONC))
    pores = atlas.noise(c, 9, 0.8)
    c.shade[mineral] *= 1.0 + 0.05 * pores[mineral] + 0.03 * atlas.noise(c, 14, 9.0)[mineral]
    c.height[mineral] += 0.0005 * pores[mineral]
    DF.grain(c, ID_FLOOR, pores)
    weather(c)
    c.pad()
    return c


def lut(variant):
    pal = VARIANTS[variant]
    t = np.zeros((256, 3), np.float32)
    for i, col in FIXED.items():
        t[i] = col

    def k(key, f):
        return [min(255.0, f * v) for v in pal[key]]
    t[ID_PANEL], t[ID_COVER], t[ID_JOINT] = pal["panel"], k("panel", 0.93), k("panel", 0.68)
    for i in (ID_SHEET, ID_BAND):
        t[i] = pal["sheet"]
    t[ID_ROOF], t[ID_DOOR] = pal["roof"], pal["door"]
    t[ID_COPE], t[ID_LETTER] = k("sheet", 0.92), k("sheet", 0.85)
    # a light frame round the dark glass, so the panes stay darker than it
    t[ID_FRAME] = t[ID_SILL] = k("sheet", 1.32)
    t[ID_SDOOR] = k("sheet", 1.35)
    t[ID_LOUVRE] = k("panel", 0.72)
    return t


def export(out_dir, ss=atlas.SS):
    """Every pane of the mask is the lit room behind it, neutral grey; the
    sign's letters are an even warm white; nothing else glows."""
    os.makedirs(out_dir, exist_ok=True)
    c = paint(ss)
    cav = atlas.cavity(c, radius_px=1.5, depth_m=0.008)
    c.weather.dust(cav, (ID_JOINT, ID_SHEET, ID_CONC), amount=0.12)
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
