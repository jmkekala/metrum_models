# SPDX-License-Identifier: GPL-3.0-or-later

"""Albedo, ORM, normal and emission atlas, and shared layout, for
toimistotalo_ribbon_window.

Run standalone to bake the textures into export/:

    python3 facade_atlas.py export

build.py imports this module for every number the mesh and the atlas share,
so a change here cannot leave the UVs pointing at the wrong artwork.

Everything on the facade is a multiple of the 1.2 m window light: a 3.6 m
bay is three, the 14.4 m gable twelve. So the atlas is laid out at 1024 px to
14.4 m (PPM, 71.1 texels a metre): a bay is 256 px, and every band wraps on a
bay line. Five bands run the full width and tile in U:

    y    4 ..   32   PLINTH   0.4 m of cast concrete
    y   44 ..  272   WALL     one 3.2 m storey of tiled precast panel: tile,
                              the sill string, tile where the windows are cut,
                              the lintel string, tile
    y  292 ..  392   WIN      twelve 1.2 m window lights, 1.4 m tall
    y  404 ..  454   FASCIA   the metal band over the ground floor, 0.7 m
    y  464 ..  476   COPE     the coping's face

and over them the unique regions: the glazed stair and the dark tile beside
it, a storey each; the ground floor's bays; the entrance; the plant room's
sheet, at half density; the sign; the floor slabs; the roof plan (DPPM); the
roof plant (RPPM); patches.

Every storey samples WALL from its own floor, the ground storey from the
plinth's top, so the strings run round the building at every storey.

Rasterising is scripts/atlas.py's; weathering is scripts/weathering.py's,
placed by weather() below; glass is scripts/glazing.py's.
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

ASSET = "toimistotalo_ribbon_window"
ATLAS = 1024
LIGHT = 1.2                     # one window light, m: the facade's module
BAY = 3 * LIGHT                 # 3.6 m
PPM = ATLAS / (12 * LIGHT)      # 71.11: 14.4 m to the sheet
SPPM = PPM / 2.0                # the plant room's sheet
RPPM = 40.0                     # the roof plant
DPPM = 10.0                     # the roof plan
PAD = 2

# ------------------------------------------------------------------ plan
# Front is -Y. Walls at x = +-HX, y = +-HY: 24.0 x 14.4 m, six bays and a
# 2.4 m stair bay, two bays from the left.
HX, HY = 12.0, 7.2
STAIR_S = (2 * BAY, 2 * BAY + 2 * LIGHT)        # along the front from its left end
STAIR_X = -HX + sum(STAIR_S) / 2.0              # -3.6

# ------------------------------------------------------------ vertical layout
Z_PLINTH = 0.4                  # the plinth's top: the ground storey's panel starts
STOREY = 3.2
FLOORS_Z = (3.6, 6.8, 10.0)     # the upper floors
Z_DECK = 13.2
Z_WALL = 13.6                   # the parapet's tile, up inside the coping
Z_TOP = 13.7                    # the coping's top
COPE_H, COPE_OUT = 0.16, 0.04
PARAPET = 0.3                   # its thickness
SILL, HEAD = 0.9, 2.3           # a window's, over the storey's foot
WIN_H = HEAD - SILL
STRING_H = 0.2                  # the concrete strings under sill and over head
Z_TOPZONE = 12.5                # over the top lintel string: plain tile
WIN_D = 0.12                    # window reveals
STAIR_D = 0.15
STAIR_HEAD = FLOORS_Z[-1] + HEAD

# the ground floor: set back SET_D behind piers under the metal fascia
SET_D = 0.9
SET_S = (0.6, 2 * HX - 0.6)     # between the two corner piers
SET_H = 2.95                    # its soffit
FASCIA_Z = (2.9, 3.6)
FASCIA_OUT = 0.06
LEAF_W, LEAF_H = 0.85, 2.1      # one of the entrance's pair
CANOPY_Z = (2.6, 2.76)          # over the transom light
SD_W, SD_H, SD_D = 1.0, 2.15, 0.15      # the service door's opening
SD_FRAME = 0.05

# ------------------------------------------------------------------- bands
PLN_Y0, PLN_H = 4, 28
WALL_Y0, WALL_H = 44, 228
WIN_Y0, WIN_PX = 292, 100
FAS_Y0, FAS_H = 404, 50
COPE_Y0, COPE_PX = 464, 12
BANDS_TOP = 478
# rows a metre of each band: the storey rounded to whole rows
PLN_V, WALL_V = PLN_H / Z_PLINTH, WALL_H / STOREY
WIN_V, FAS_V = WIN_PX / WIN_H, FAS_H / (FASCIA_Z[1] - FASCIA_Z[0])
PIPE_STRIP = (COPE_Y0 + 4, COPE_Y0 + 9)         # the ladder takes the coping's metal

TILE_W, TILE_H = 0.2, 0.1       # stack-bonded glazed tile: 6 to a light, 32 a storey
JOINT = 0.009

# ------------------------------------------------------------ unique regions
R_Y = 486
STAIR = (4, R_Y, 2 * LIGHT * PPM, WALL_H)
ACCENT = (184, R_Y, LIGHT * PPM, WALL_H)
GB1 = (280, R_Y, BAY * PPM, SET_H * PPM)
GB2 = (546, R_Y, BAY * PPM, SET_H * PPM)
ENTRANCE = (812, R_Y, 2 * LIGHT * PPM, SET_H * PPM)
SHEET = (4, 726, 9.6 * SPPM, 2.8 * SPPM)
SIGN_W, SIGN_H = 2 * BAY, 0.8
SIGN_S, SIGN_Z = 16.2, 12.6     # along the front, and its foot
SIGN = (354, 726, SIGN_W * PPM, SIGN_H * PPM)
SERVICE = (4, 836, SD_W * PPM, SD_H * PPM)
DECK = (84, 836, 2 * HX * DPPM, 2 * HY * DPPM)
FLOORS = {"bay": DF.Floor(354, 792, BAY, SET_D, ppm=PPM),
          "stair": DF.Floor(620, 792, 2 * LIGHT, SET_D, ppm=PPM, spread=0.7),
          "service": DF.Floor(4, 1000, SD_W, SD_D, ppm=PPM)}
LV_W, LV_H = 2.4, 1.2
LOUVRE = (802, 792, LV_W * RPPM, LV_H * RPPM)
CD = (2.0, 1.1, 1.3)            # the roof's cooling unit: length, width, height
COND_S = (908, 792, CD[0] * RPPM, CD[2] * RPPM)
COND_T = (802, 850, CD[0] * RPPM, CD[1] * RPPM)
COND_E = (892, 854, CD[1] * RPPM, CD[2] * RPPM)
UNIT = (0.95, 0.38, 0.85)       # a yard cooling unit: width, depth, height
UNIT_F = (354, 868, UNIT[0] * PPM, UNIT[2] * PPM)
UNIT_GAP = 1.4                  # between the two units' centres
FAR_UNITS = (440, 966, (UNIT[0] + UNIT_GAP) * 16.0, UNIT[2] * 16.0)     # LOD3's pair, small
FAN_R, FAN_H, FAN_CAP_R = 0.34, 0.45, 0.46
FAN_S = (432, 868, 86, FAN_H * RPPM)
FAN_T = (432, 896, 2 * FAN_CAP_R * RPPM, 2 * FAN_CAP_R * RPPM)
EXH_W, EXH_H = 0.8, 0.9
EXH_S = (528, 868, EXH_W * RPPM, EXH_H * RPPM)
EXH_T = (570, 868, EXH_W * RPPM, EXH_W * RPPM)

PATCH_NAMES = ("blank", "reveal", "stair_reveal", "sill", "cope", "upstand", "soffit",
               "canopy", "canopy_edge", "galv", "conc", "frame", "unit", "dark", "felt",
               "sheet", "fascia", "accent")
PATCHES = {n: (354 + 20 * (i % 16), 940 + 20 * (i // 16), 16, 16) for i, n in enumerate(PATCH_NAMES)}
FPPM = 8.0                      # LOD3's whole gable, small
FAR_GABLE = (704, 911, 2 * HY * FPPM, Z_TOP * FPPM)

# the roof plant, in plan: the plant room, then fans, exhausts and the unit
PLANT = (-3.0, 6.6, -1.8, 3.0)
PLANT_Z = 16.0
FANS = [(-8.4, 1.4), (-8.4, 3.0), (9.0, 2.6)]
EXHAUSTS = [(-6.0, -2.6), (9.0, -1.0)]
COOLER = (-6.0, 1.8)
OUTLETS = [(-9.6, -3.6), (0.0, -4.4), (9.0, -4.4), (0.0, 5.0)]

# ----------------------------------------------------------- material ids
(ID_BLANK, ID_PLINTH, ID_TILE, ID_TILEJ, ID_STRING, ID_ACC, ID_ACCJ, ID_SEAL, ID_FRAME,
 ID_GLASS, ID_SILL, ID_FASCIA, ID_COPE, ID_SHEET, ID_DECK, ID_LAP, ID_DOOR, ID_HANDLE,
 ID_DARK, ID_GALV, ID_LOUVRE, ID_UNIT, ID_CONC, ID_LETTER, ID_FLOOR, ID_PANEL,
 ID_SOFFIT) = range(27)

SURFACE = {
    ID_BLANK: (0.95, 0.0), ID_PLINTH: (0.90, 0.0), ID_TILE: (0.38, 0.0),
    ID_TILEJ: (0.90, 0.0), ID_STRING: (0.86, 0.0), ID_ACC: (0.34, 0.0),
    ID_ACCJ: (0.90, 0.0), ID_SEAL: (0.80, 0.0), ID_FRAME: (0.46, 0.0),
    ID_GLASS: (glazing.ROUGHNESS, 0.0), ID_SILL: (0.45, 0.0), ID_FASCIA: (0.46, 0.0),
    ID_COPE: (0.46, 0.0), ID_SHEET: (0.50, 0.0), ID_DECK: (0.92, 0.0),
    ID_LAP: (0.88, 0.0), ID_DOOR: (0.50, 0.0), ID_HANDLE: (0.30, 0.85),
    ID_DARK: (0.92, 0.0), ID_GALV: (0.42, 0.65), ID_LOUVRE: (0.48, 0.0),
    ID_UNIT: (0.50, 0.0), ID_CONC: (0.90, 0.0), ID_LETTER: (0.35, 0.0),
    ID_FLOOR: DF.SURFACE, ID_PANEL: (0.46, 0.0), ID_SOFFIT: (0.70, 0.0),
}

# ---------------------------------------------------------------- palettes
# One coherent scheme a building: the tile, its strings, the dark tile at the
# stair, the frames and the metal move together.
VARIANTS = {
    "sand_clinker": {
        ID_TILE: (188, 160, 118), ID_TILEJ: (150, 134, 110), ID_STRING: (196, 183, 158),
        ID_ACC: (92, 70, 56), ID_ACCJ: (74, 62, 54), ID_FRAME: (86, 66, 50),
        ID_FASCIA: (88, 74, 62), ID_COPE: (98, 84, 70), ID_SHEET: (92, 86, 80),
        ID_DOOR: (86, 72, 60), ID_LETTER: (36, 58, 88), ID_PANEL: (72, 58, 46)},
    "red_tile": {
        ID_TILE: (126, 70, 57), ID_TILEJ: (112, 96, 86), ID_STRING: (184, 178, 166),
        ID_ACC: (88, 54, 46), ID_ACCJ: (74, 62, 58), ID_FRAME: (84, 78, 72),
        ID_FASCIA: (92, 90, 86), ID_COPE: (98, 96, 92), ID_SHEET: (90, 90, 88),
        ID_DOOR: (80, 78, 74), ID_LETTER: (220, 217, 208), ID_PANEL: (66, 62, 58)},
    "white_tile": {
        ID_TILE: (206, 204, 195), ID_TILEJ: (164, 163, 156), ID_STRING: (186, 185, 178),
        ID_ACC: (78, 90, 92), ID_ACCJ: (68, 76, 78), ID_FRAME: (72, 102, 100),
        ID_FASCIA: (76, 90, 92), ID_COPE: (84, 98, 98), ID_SHEET: (86, 94, 96),
        ID_DOOR: (68, 88, 88), ID_LETTER: (34, 62, 84), ID_PANEL: (56, 78, 78)},
}
DEFAULT_VARIANT = "sand_clinker"

FIXED = {
    ID_BLANK: (52, 52, 52), ID_PLINTH: (134, 131, 124), ID_SEAL: (92, 88, 82),
    ID_GLASS: glazing.BASE, ID_SILL: (128, 126, 120), ID_DECK: (98, 97, 94),
    ID_LAP: (84, 83, 81), ID_HANDLE: (168, 168, 166), ID_DARK: (30, 31, 32),
    ID_GALV: (150, 152, 151), ID_LOUVRE: (112, 112, 109), ID_UNIT: (190, 189, 182),
    ID_CONC: (146, 143, 136), ID_FLOOR: DF.COLOUR, ID_SOFFIT: (168, 164, 154),
}

BAND_IDS = {
    "PLINTH": ((2, 34), {ID_PLINTH, ID_SEAL}),
    "WALL": ((42, 274), {ID_TILE, ID_TILEJ, ID_STRING, ID_SEAL}),
    "WIN": ((290, 394), {ID_FRAME, ID_GLASS, ID_SILL}),
    "FASCIA": ((402, 456), {ID_FASCIA, ID_DARK}),
    "COPE": ((462, 478), {ID_COPE}),
}

SIGN_TEXT = "TILITOIMISTO"
LETTER_CAP, LETTER_WEIGHT, LETTER_TRACK = 0.58, 0.085, 0.36     # m, m, em
# glazing neutral, the sign's letters cool white behind their coloured faces
EMIT = {ID_GLASS: (255, 255, 255), ID_LETTER: (188, 220, 255)}
LIT_FACTOR = (1.0, 0.90, 0.76)

# ---------------------------------------------------------------- relief, m
FRAME_H, SASH_H, RIB_H, LETTER_H = 0.03, 0.045, 0.03, 0.05
SEAL_H = -0.008
RIB = 0.2                       # the plant room's sheet, rib to rib


def m(v):
    return v * PPM


# ================================================================== tile
def tile(c, x0, x1, y0, y1, ids, vppm=PPM, oy=None, seed=5):
    """Stack-bonded glazed tile over a rect, courses counted from row *oy*:
    each tile its own shade, the joints a little recessed. The tones repeat
    on the atlas's width, so a band wraps."""
    face, joint = ids
    sy, sx, Y, X = c.field(x0, x1, y0, y1)
    tw, th = TILE_W * PPM, TILE_H * vppm
    a, b = X / tw, (Y - (y0 if oy is None else oy)) / th
    i, j = np.floor(a).astype(np.int64), np.floor(b).astype(np.int64)
    da = np.minimum(a - i, 1.0 - (a - i)) * TILE_W
    db = np.minimum(b - j, 1.0 - (b - j)) * TILE_H
    d = np.minimum(da, db)
    gap = d < JOINT / 2.0
    n = int(round(ATLAS / tw))
    tone = 1.0 + 0.10 * (atlas.hash_unit(i % n, j % 32, seed) - 0.5)
    tone = tone * np.where(atlas.hash_unit(i % n, j % 32, seed + 1) > 0.94, 0.93, 1.0)
    c.mid[sy, sx] = np.where(gap, joint, face)
    c.shade[sy, sx] = np.where(gap, 0.96, tone)
    c.ao[sy, sx] = np.where(gap, 0.86, 1.0)
    c.height[sy, sx] = np.where(gap, -0.003, 0.0)


def seal(c, x0, x1, y0, y1):
    """A panel joint: a sealed groove."""
    c.paint(x0, x1, y0, y1, ID_SEAL, 0.86, 0.72, height=SEAL_H)


def paint_plinth(c):
    c.paint(0, ATLAS, PLN_Y0 - PAD, PLN_Y0 + PLN_H + PAD, ID_PLINTH, 1.0, 1.0, height=0.0)
    for k in range(4):
        x = k * m(BAY)
        seal(c, x - 0.6, x + 0.6, PLN_Y0 - PAD, PLN_Y0 + PLN_H + PAD)
    seal(c, ATLAS - 0.6, ATLAS, PLN_Y0 - PAD, PLN_Y0 + PLN_H + PAD)
    c.mul(0, ATLAS, PLN_Y0 + PLN_H - 1, PLN_Y0 + PLN_H + PAD, 0.80, ao=0.78)


def string(c, x0, x1, y0, y1):
    """A cast concrete string, a little proud of the tile."""
    c.paint(x0, x1, y0, y1, ID_STRING, 1.0, 1.0)
    c.bevel(x0, x1, y0, y1, 0.012, 1.2, axes="y")
    c.mul(x0, x1, y0 - 1.0, y0, 0.86, ao=0.82)


def paint_wall(c):
    y0, v = WALL_Y0, WALL_V
    tile(c, 0, ATLAS, y0 - PAD, y0 + WALL_H + PAD, (ID_TILE, ID_TILEJ), v, oy=y0)
    string(c, 0, ATLAS, y0 + (SILL - STRING_H) * v, y0 + SILL * v)
    string(c, 0, ATLAS, y0 + HEAD * v, y0 + (HEAD + STRING_H) * v)
    # the panels: a joint on every bay line and one at the storey's foot
    for k in range(5):
        x = k * m(BAY)
        seal(c, max(0.0, x - 0.7), min(ATLAS, x + 0.7), y0 - PAD, y0 + WALL_H + PAD)
    seal(c, 0, ATLAS, y0 - PAD, y0 + 1.2)


# =============================================================== windows
def bar(c, a0, a1, b0, b1, mid=ID_FRAME, h=FRAME_H, ao=0.9, shade=1.0, axes="xy"):
    c.paint(a0, a1, b0, b1, mid, shade, ao)
    c.bevel(a0, a1, b0, b1, h, 1.0, axes=axes)


def pane(c, a0, a1, b0, b1, shade_px=5.0):
    c.paint(a0, a1, b0, b1, ID_GLASS, 1.0, 1.0, height=0.0)
    c.mul(a0, a1, b1 - shade_px, b1, 0.88, ao=0.80)


def sash(c, a0, a1, b0, b1, t=3.0):
    """An opening light: its own frame, proud of the fixed one."""
    bar(c, a0, a1, b0, b1, h=SASH_H, shade=1.08)
    pane(c, a0 + t, a1 - t, b0 + t, b1 - t, 3.0)


def paint_windows(c):
    """Twelve lights: mullions on the module, and in the middle one of every
    three a narrow opening light beside the fixed one."""
    y0, y1 = WIN_Y0, WIN_Y0 + WIN_PX
    c.paint(0, ATLAS, y0 - PAD, y1 + PAD, ID_FRAME, 1.0, 1.0, height=FRAME_H)
    foot, head, half = y0 + 7, y1 - 5, 3.2
    for k in range(12):
        a0, a1 = k * m(LIGHT) + half, (k + 1) * m(LIGHT) - half
        if k % 3 == 1:
            s = a0 + 27.0
            sash(c, a0, s, foot, head)
            pane(c, s + 3.0, a1, foot, head)
        else:
            pane(c, a0, a1, foot, head)
    # the sill's metal flashing along the band's foot
    c.paint(0, ATLAS, y0 - PAD, y0 + 2.5, ID_SILL, 1.0, 0.92, height=0.045)


def paint_stair(c):
    """One storey of the glazed stair: three lights across, the floor's edge
    behind a panel at its foot, a rail at the half landing and one at the
    windows' head, where the top storey stops."""
    x, y, w, h = STAIR
    v = WALL_V
    c.paint(x - PAD, x + w + PAD, y - PAD, y + h + PAD, ID_FRAME, 1.0, 1.0, height=FRAME_H)
    c.paint(x + 4, x + w - 4, y, y + 0.30 * v, ID_PANEL, 1.0, 0.95, height=0.01)
    rows = [(0.36, 1.32), (1.40, 2.20), (2.30, 3.14)]
    for k in range(3):
        a0 = x + 5 + k * (w - 10 + 4) / 3.0
        a1 = a0 + (w - 10 + 4) / 3.0 - 4
        for b0, b1 in rows:
            pane(c, a0, a1, y + b0 * v, y + b1 * v, 3.0)
        c.mul(a1, a1 + 4 if k < 2 else a1, y, y + 0.30 * v, 0.8)


def paint_accent(c):
    """The dark tile beside the stair, a storey of it, its panel joint at
    the foot."""
    x, y, w, h = ACCENT
    tile(c, x - PAD, x + w + PAD, y - PAD, y + h + PAD, (ID_ACC, ID_ACCJ), WALL_V, oy=y, seed=9)
    seal(c, x - PAD, x + w + PAD, y - PAD, y + 1.2)


def paint_ground_bay(c, rect, wide):
    """A set-back ground-floor bay: dark frames, a panel at the foot, three
    lights under a transom rail; *wide* joins two of them."""
    x, y, w, h = rect
    c.paint(x - PAD, x + w + PAD, y - PAD, y + h + PAD, ID_FRAME, 1.0, 1.0, height=FRAME_H)
    c.paint(x - PAD, x + w + PAD, y - PAD, y + m(0.30), ID_PANEL, 1.0, 0.9, height=0.012)
    zt, top = y + m(2.25), y + h - 5
    cuts = [0, 2, 3] if wide else [0, 1, 2, 3]
    for a, b in zip(cuts, cuts[1:]):
        a0, a1 = x + a * m(LIGHT) + 3, x + b * m(LIGHT) - 3
        pane(c, a0, a1, y + m(0.36), zt)
    for k in range(3):
        pane(c, x + k * m(LIGHT) + 3, x + (k + 1) * m(LIGHT) - 3, zt + 5, top, 6.0)


def paint_far_gable(c):
    """The whole gable at FPPM for LOD3: plinth, tile with its strings and
    storey joints, the four windows, the coping. The tile's joints are
    averaged into its shade; relief this small would only alias."""
    x, y, w, h = FAR_GABLE
    f = FPPM
    c.paint(x - PAD, x + w + PAD, y - PAD, y + h + PAD, ID_TILE, 0.965, 0.98, height=0.0)
    c.paint(x - PAD, x + w + PAD, y - PAD, y + Z_PLINTH * f, ID_PLINTH, 1.0, 1.0)
    for z in (Z_PLINTH,) + FLOORS_Z:
        c.mul(x - PAD, x + w + PAD, y + z * f, y + z * f + 0.25, 0.7)
        for a in (SILL - STRING_H, HEAD):
            c.paint(x - PAD, x + w + PAD, y + (z + a) * f, y + (z + a + STRING_H) * f, ID_STRING)
        x0, x1 = x + 5 * LIGHT * f, x + 7 * LIGHT * f
        c.paint(x0, x1, y + (z + SILL) * f, y + (z + HEAD) * f, ID_FRAME)
        for a in (x0, (x0 + x1) / 2.0):
            pane(c, a + 0.6, a + LIGHT * f - 0.6, y + (z + SILL) * f + 0.9,
                 y + (z + HEAD) * f - 0.6, 1.0)
    c.paint(x - PAD, x + w + PAD, y + (Z_TOP - COPE_H) * f, y + h + PAD, ID_COPE)


def handle(c, x, y0, y1):
    c.paint(x - 1.2, x + 1.2, y0, y1, ID_HANDLE, 1.0, 0.9, height=0.05)


def paint_entrance(c):
    """The stair bay at the ground: a pair of glazed leaves, a transom light
    up to the canopy, a panel each side behind the piers."""
    x, y, w, h = ENTRANCE
    c.paint(x - PAD, x + w + PAD, y - PAD, y + h + PAD, ID_FRAME, 1.0, 1.0, height=FRAME_H)
    xm, top = x + w / 2.0, y + m(LEAF_H)
    pane(c, xm - m(LEAF_W), xm + m(LEAF_W), top + 5, y + m(CANOPY_Z[0]) + 2, 5.0)
    pane(c, xm - m(LEAF_W), xm + m(LEAF_W), y + m(CANOPY_Z[1]) + 2, y + h - 3, 3.0)
    for a0, a1 in ((xm - m(LEAF_W), xm), (xm, xm + m(LEAF_W))):
        bar(c, a0, a1, y, top, ID_FRAME, 0.045, shade=1.10)
        pane(c, a0 + 5, a1 - 5, y + 15, top - 6)
    c.mul(xm - 0.6, xm + 0.6, y, top, 0.6, ao=0.6)
    c.mul(x, x + w, top, top + 1, 0.75, ao=0.7)
    c.mul(x, x + w, y - PAD, y + 1.5, 0.75, ao=0.7)
    for s in (-1, 1):
        handle(c, xm + s * 5.0, y + m(0.8), y + m(1.5))
        a0, a1 = sorted((xm + s * (m(LEAF_W) + 4), xm + s * (w / 2.0)))
        c.paint(a0, a1, y - PAD, y + h + PAD, ID_PANEL, 1.0, 0.9, height=0.012)


def paint_service(c):
    """The plain steel service door in its frame."""
    x, y, w, h = SERVICE
    c.paint(x - PAD, x + w + PAD, y - PAD, y + h + PAD, ID_DOOR, 0.88, 0.95, height=0.02)
    f = m(SD_FRAME)
    c.paint(x + f, x + w - f, y - PAD, y + h - f, ID_DOOR, 1.0, 1.0, height=0.0)
    c.mul(x + f, x + f + 1, y, y + h - f, 0.7, ao=0.7)
    c.mul(x + w - f - 1, x + w - f, y, y + h - f, 0.7, ao=0.7)
    c.mul(x + f, x + w - f, y + h - f - 1.5, y + h - f, 0.7, ao=0.7)
    c.paint(x + f + 3, x + w - f - 3, y + 2, y + 15, ID_HANDLE, 0.72, 0.95, height=0.002)
    c.paint(x + 12, x + 15, y + m(0.98), y + m(1.12), ID_HANDLE, 1.0, 0.9, height=0.03)


# ================================================================= metal
def paint_fascia(c):
    """The metal band over the ground floor: flat cassettes a light wide, a
    fold at top and foot."""
    y0, y1 = FAS_Y0, FAS_Y0 + FAS_H
    c.paint(0, ATLAS, y0 - PAD, y1 + PAD, ID_FASCIA, 1.0, 1.0, height=0.02)
    c.bevel(0, ATLAS, y0 + 3, y1 - 3, 0.02, 1.2, base=0.012, axes="y")
    c.paint(0, ATLAS, y0 - PAD, y0 + 3, ID_FASCIA, 0.90, 0.95, height=0.03)
    c.paint(0, ATLAS, y1 - 3, y1 + PAD, ID_FASCIA, 1.06, 1.0, height=0.03)
    sy, sx, _, X = c.field(0, ATLAS, y0 + 3, y1 - 3)
    p = m(LIGHT)
    d = np.abs((X + p / 2.0) % p - p / 2.0)
    j = d < 0.7
    c.shade[sy, sx] = np.where(j, 0.70, c.shade[sy, sx])
    c.ao[sy, sx] = np.where(j, 0.72, c.ao[sy, sx])
    c.height[sy, sx] = np.where(j, 0.010, c.height[sy, sx])


def paint_cope(c):
    y0, y1 = COPE_Y0, COPE_Y0 + COPE_PX
    c.paint(0, ATLAS, y0 - PAD, y1 + PAD, ID_COPE, 1.0, 1.0, height=0.0)
    c.paint(0, ATLAS, y0 - PAD, y0 + 2, ID_COPE, 0.84, 0.9, height=0.008)
    for k in range(8):
        x = (k + 0.5) * ATLAS / 8.0
        c.paint(x - 0.8, x + 0.8, y0 - PAD, y1 + PAD, ID_COPE, 0.88, 0.9, height=0.004)


def paint_sheet(c):
    """The plant room's upright profiled sheet, at half density."""
    x, y, w, h = SHEET
    c.paint(x - PAD, x + w + PAD, y - PAD, y + h + PAD, ID_SHEET, 1.0, 1.0, height=0.0)
    sy, sx, _, X = c.field(x - PAD, x + w + PAD, y - PAD, y + h + PAD)
    t = ((X - x) / SPPM / RIB) % 1.0
    prof = np.clip((np.abs(t - 0.5) - 0.18) / 0.10, 0.0, 1.0)
    # the canvas measures slopes at PPM: half the height keeps the true slope
    c.height[sy, sx] = RIB_H * prof * (PPM / SPPM) * 0.5
    c.shade[sy, sx] = 0.80 + 0.22 * prof
    c.ao[sy, sx] = 0.72 + 0.28 * prof
    c.mul(x - PAD, x + w + PAD, y - PAD, y + 4, 0.75, ao=0.7)


def slats(c, x0, x1, y0, y1, pitch, mid=ID_LOUVRE):
    """Louvre blades, dark between."""
    sy, sx, Y, _ = c.field(x0, x1, y0, y1)
    t = ((Y - y0) / pitch) % 1.0
    blade = t > 0.38
    c.mid[sy, sx] = np.where(blade, mid, ID_DARK)
    c.shade[sy, sx] = np.where(blade, 0.80 + 0.25 * t, 1.0)
    c.ao[sy, sx] = np.where(blade, 0.9, 0.5)
    c.height[sy, sx] = np.where(blade, 0.02 * t, -0.01)


def grille(c, cx, cy, r):
    """A fan behind its round guard."""
    c.disc(cx, cy, r, ID_DARK, 1.0, 0.6, height=-0.01)
    for k in (0.45, 0.75):
        c.disc(cx, cy, r * k + 0.5, ID_LOUVRE, 0.8, 0.8, inner=r * k - 0.5, height=0.004)
    c.disc(cx, cy, r * 0.2, ID_LOUVRE, 0.7, 0.8, height=0.006)


def paint_plant(c):
    x, y, w, h = LOUVRE
    c.paint(x - PAD, x + w + PAD, y - PAD, y + h + PAD, ID_LOUVRE, 0.9, 1.0, height=0.02)
    slats(c, x + 2, x + w - 2, y + 2, y + h - 2, 5.5)
    for rect in (COND_S, COND_E):
        x, y, w, h = rect
        c.paint(x - PAD, x + w + PAD, y - PAD, y + h + PAD, ID_UNIT, 1.0, 1.0, height=0.0)
        c.paint(x - PAD, x + w + PAD, y - PAD, y + 5, ID_DARK, 1.0, 0.7)
        slats(c, x + 4, x + w - 4, y + 9, y + h - 9, 3.4, ID_UNIT)
    x, y, w, h = COND_T
    c.paint(x - PAD, x + w + PAD, y - PAD, y + h + PAD, ID_UNIT, 0.96, 1.0, height=0.0)
    for k in (0.27, 0.73):
        grille(c, x + w * k, y + h / 2.0, 0.40 * h)
    x, y, w, h = UNIT_F
    c.paint(x - PAD, x + w + PAD, y - PAD, y + h + PAD, ID_UNIT, 1.0, 1.0, height=0.0)
    grille(c, x + 0.42 * w, y + 0.5 * h, 0.36 * h)
    c.paint(x + 0.80 * w, x + 0.81 * w + 1, y + 2, y + h - 2, ID_UNIT, 0.75, 0.8)
    x, y, w, h = FAR_UNITS
    c.paint(x - PAD, x + w + PAD, y - PAD, y + h + PAD, ID_UNIT, 1.0, 1.0, height=0.0)
    for s in (0.0, UNIT_GAP):
        c.disc(x + (s + 0.42 * UNIT[0]) * 16.0, y + 0.5 * h, 0.34 * h, ID_DARK, 1.3, 0.7)
    c.paint(x + UNIT[0] * 16.0, x + UNIT_GAP * 16.0, y - PAD, y + h + PAD, ID_DARK, 1.0, 0.7)
    c.paint(x - PAD, x + w + PAD, y - PAD, y + h + PAD, ID_GALV, 0.92, 0.95, height=0.0)
    c.mul(x - PAD, x + w + PAD, y + h - 4, y + h + PAD, 0.7, ao=0.7)
    x, y, w, h = FAN_T
    c.paint(x - PAD, x + w + PAD, y - PAD, y + h + PAD, ID_GALV, 1.0, 1.0, height=0.0)
    c.disc(x + w / 2, y + h / 2, 0.36 * w, ID_GALV, 0.86, 0.9, inner=0.32 * w)
    x, y, w, h = EXH_S
    c.paint(x - PAD, x + w + PAD, y - PAD, y + h + PAD, ID_GALV, 1.0, 1.0, height=0.0)
    slats(c, x + 3, x + w - 3, y + 0.55 * h, y + h - 3, 3.4, ID_GALV)
    x, y, w, h = EXH_T
    c.paint(x - PAD, x + w + PAD, y - PAD, y + h + PAD, ID_GALV, 0.98, 1.0, height=0.0)
    c.paint(x + 4, x + w - 4, y + 4, y + h - 4, ID_GALV, 1.05, 1.0, height=0.01)


# ================================================================== sign
def paint_sign(c):
    """TILITOIMISTO in separate letters on the wall's own tile. The I has no
    width of its own, so the tracking is wide: the gaps round it are as open
    as those between the round letters."""
    x, y, w, h = SIGN
    tile(c, x - PAD, x + w + PAD, y - PAD, y + h + PAD, (ID_TILE, ID_TILEJ), PPM, oy=y)
    for s in (BAY / 2.0, 3 * BAY / 2.0):        # the wall's joints run on behind
        seal(c, x + m(s) - 0.7, x + m(s) + 0.7, y - PAD, y + h + PAD)
    cap, wt = m(LETTER_CAP), m(LETTER_WEIGHT)
    wide = lettering.text_width(SIGN_TEXT, cap, LETTER_TRACK, wt)
    ox, oy = x + w - wide - wt, y + (h - cap) / 2.0
    # a soft shade under and beside each letter: they stand off the wall
    lettering.text(c, SIGN_TEXT, ox + 0.8, oy - 1.0, cap, wt + 1.2, None, LETTER_TRACK, ao=0.72)
    lettering.text(c, SIGN_TEXT, ox, oy, cap, wt, ID_LETTER, LETTER_TRACK, shade=1.0,
                   height=LETTER_H)
    return wide


# ================================================================== roof
def plan_px(x, y):
    """Atlas pixels of a build-frame plan point on the roof plan."""
    return DECK[0] + (x + HX) * DPPM, DECK[1] + (y + HY) * DPPM


def paint_deck(c):
    """The roof in plan: bitumen felt in one-metre strips, shaded at the
    parapet and at the foot of what stands on it, the outlets dark."""
    x, y, w, h = DECK
    c.paint(x - PAD, x + w + PAD, y - PAD, y + h + PAD, ID_DECK, 1.0, 1.0, height=0.0)
    sy, sx, Y, X = c.field(x - PAD, x + w + PAD, y - PAD, y + h + PAD)
    px, py = (X - x) / DPPM - HX, (Y - y) / DPPM - HY
    row = np.floor(py).astype(np.int64)
    lap = ((py - row) < 0.07) | (((px + 2.7 * (row % 3)) % 8.0) < 0.07)
    c.mid[sy, sx] = np.where(lap, ID_LAP, ID_DECK)
    c.shade[sy, sx] *= 1.0 + 0.06 * (atlas.hash_unit(row, 3) - 0.5)
    edge = np.minimum(HX - PARAPET - np.abs(px), HY - PARAPET - np.abs(py))
    c.shade[sy, sx] *= 0.80 + 0.20 * np.clip(edge / 0.5, 0.0, 1.0)

    def foot(cx, cy, rx, ry):
        d = np.maximum(np.abs(px - cx) - rx, np.abs(py - cy) - ry)
        c.shade[sy, sx] *= 0.74 + 0.26 * np.clip(d / 0.35, 0.0, 1.0)
    x0, x1, y0, y1 = PLANT
    foot((x0 + x1) / 2, (y0 + y1) / 2, (x1 - x0) / 2, (y1 - y0) / 2)
    foot(*COOLER, CD[0] / 2, CD[1] / 2)
    for q in EXHAUSTS:
        foot(*q, EXH_W / 2, EXH_W / 2)
    for q in FANS:
        foot(*q, FAN_R, FAN_R)
    for ox, oy in OUTLETS:
        cx, cy = plan_px(ox, oy)
        c.disc(cx, cy, 1.6, ID_DARK, 1.0, 0.6)


def paint_patches(c):
    atlas.paint_patches(c, PATCHES, {
        "blank": (ID_BLANK, 1.0, 1.0), "reveal": (ID_FRAME, 0.92, 0.80),
        "stair_reveal": (ID_FRAME, 0.86, 0.75), "sill": (ID_SILL, 1.0, 0.92),
        "cope": (ID_COPE, 1.04, 1.0), "upstand": (ID_LAP, 0.95, 0.85),
        "soffit": (ID_SOFFIT, 0.90, 0.60), "canopy": (ID_FASCIA, 0.95, 0.85),
        "canopy_edge": (ID_FASCIA, 1.10, 1.0), "galv": (ID_GALV, 1.0, 1.0),
        "conc": (ID_CONC, 1.0, 1.0), "frame": (ID_FRAME, 1.0, 0.95),
        "unit": (ID_UNIT, 0.96, 1.0), "dark": (ID_DARK, 1.2, 0.8),
        "felt": (ID_DECK, 1.0, 1.0), "sheet": (ID_SHEET, 1.0, 1.0),
        "fascia": (ID_FASCIA, 0.80, 0.80), "accent": (ID_ACC, 0.97, 0.98)})


# ================================================================= checks
def check_regions():
    rects = {"stair": STAIR, "accent": ACCENT, "gb1": GB1, "gb2": GB2, "entrance": ENTRANCE,
             "sheet": SHEET, "sign": SIGN, "service": SERVICE, "deck": DECK, "louvre": LOUVRE,
             "cond_s": COND_S, "cond_t": COND_T, "cond_e": COND_E, "unit": UNIT_F, "far_units": FAR_UNITS,
             "far_gable": FAR_GABLE, "fan_s": FAN_S, "fan_t": FAN_T, "exh_s": EXH_S, "exh_t": EXH_T}
    rects.update({"floor_" + k: f.rect for k, f in FLOORS.items()})
    rects.update(PATCHES)
    bad = atlas.region_problems(rects, ATLAS, bands_top=BANDS_TOP)
    for k, v in (("a bay", BAY / LIGHT), ("the stair", 2.0), ("a gable", 2 * HY / LIGHT),
                 ("the front", 2 * HX / LIGHT), ("a light in tiles", LIGHT / TILE_W),
                 ("a storey in tiles", STOREY / TILE_H), ("the window in tiles", WIN_H / TILE_H)):
        if abs(v - round(v)) > 1e-6:
            bad.append("%s is not a whole number of modules" % k)
    wide = lettering.text_width(SIGN_TEXT, m(LETTER_CAP), LETTER_TRACK, m(LETTER_WEIGHT))
    if wide + 3 * m(LETTER_WEIGHT) > SIGN[2]:
        bad.append("the sign is %.0f px wide on a %.0f px region" % (wide, SIGN[2]))
    if bad:
        raise ValueError("atlas layout: " + "; ".join(bad))


# ================================================================ weather
def weather(c):
    """Where the weather goes; scripts/weathering.py says what it looks like.
    WALL repeats at every storey, so nothing on it follows the height from
    the ground: only what hangs from its own strings."""
    tiles = (ID_TILE, ID_TILEJ)
    steel = (ID_FASCIA, ID_COPE, ID_SHEET, ID_DOOR, ID_HANDLE, ID_GALV, ID_LOUVRE, ID_UNIT,
             ID_DECK, ID_LAP)
    w = weathering.Weather(c, clean=(ID_GLASS, ID_LETTER), steel=steel)
    w.grime()
    w.fade((ID_FASCIA, ID_COPE, ID_SHEET, ID_DOOR, ID_FRAME, ID_PANEL), amount=0.08)
    w.wash(tiles + (ID_ACC, ID_ACCJ, ID_STRING))
    w.plinth(0, ATLAS, PLN_Y0, PLN_Y0 + PLN_H, (ID_PLINTH,), ppm=PLN_V)
    y0, v = WALL_Y0, WALL_V
    for z, amount in ((SILL - STRING_H, 0.16), (HEAD, 0.06)):
        w.runs(0, ATLAS, y0 + (z - 0.6) * v, y0 + z * v, tiles, amount, fall=16.0)
    w.runs(0, ATLAS, y0 + (SILL - STRING_H) * v, y0 + SILL * v, (ID_STRING,), 0.20, fall=10.0)
    w.runs(0, ATLAS, y0 + HEAD * v, y0 + (HEAD + STRING_H) * v, (ID_STRING,), 0.12, fall=10.0)
    x, y, rw, rh = ACCENT
    w.add("D", x - PAD, x + rw + PAD, y - PAD, y + rh + PAD,
          lambda Y, X, nz: 0.05 * nz("blotch"), (ID_ACC, ID_ACCJ))
    w.add("D", 0, ATLAS, WIN_Y0 - PAD, WIN_Y0 + 8, lambda Y, X, nz: 0.08 + 0.12 * nz("short"),
          (ID_SILL, ID_FRAME))
    w.runs(0, ATLAS, FAS_Y0, FAS_Y0 + FAS_H, (ID_FASCIA,), 0.10, fall=18.0)
    for r in (GB1, GB2, ENTRANCE):
        w.splash(r[0], r[0] + r[2], r[1], r[1] + r[3], (ID_PANEL, ID_FRAME), amount=0.16)
    x, y, rw, rh = SERVICE
    w.door(x, x + rw, y, y + rh, (ID_DOOR,), handle=(x + 13, y + m(1.05)))
    x, y, rw, rh = SHEET
    w.runs(x, x + rw, y, y + rh, (ID_SHEET,), 0.10, fall=30.0)
    w.splash(x, x + rw, y, y + rh, (ID_SHEET,), amount=0.12, ppm=SPPM)
    x, y, rw, rh = DECK
    w.add("D", x - PAD, x + rw + PAD, y - PAD, y + rh + PAD,
          lambda Y, X, nz: 0.05 + 0.10 * nz("blotch"), (ID_DECK, ID_LAP))
    for ox, oy in OUTLETS:
        w.spot(*plan_px(ox, oy), 7.0, (ID_DECK, ID_LAP), amount=0.22)
    for f in FLOORS.values():
        DF.weather(w, f, ID_FLOOR, bleed=PAD)
    return w


# ================================================================ painting
def paint(ss=atlas.SS):
    """Paint once: ids, shade, AO and height. Colour comes later, per variant."""
    check_regions()
    c = atlas.Canvas(ATLAS, ss, PPM)
    paint_plinth(c)
    paint_wall(c)
    paint_windows(c)
    paint_fascia(c)
    paint_cope(c)
    c.check_bands(BAND_IDS)
    paint_stair(c)
    paint_accent(c)
    paint_ground_bay(c, GB1, False)
    paint_ground_bay(c, GB2, True)
    paint_entrance(c)
    paint_service(c)
    paint_far_gable(c)
    paint_sheet(c)
    paint_sign(c)
    paint_plant(c)
    paint_deck(c)
    for f in FLOORS.values():
        DF.paint(c, f, ID_FLOOR, bleed=PAD)
    paint_patches(c)

    c.shade *= 1.0 + 0.015 * atlas.noise(c, 3, 40.0) + 0.010 * atlas.noise(c, 4, 8.0)
    cast = np.isin(c.mid, (ID_PLINTH, ID_STRING, ID_CONC))
    pores = atlas.noise(c, 9, 0.8)
    c.shade[cast] *= 1.0 + 0.04 * pores[cast]
    c.height[cast] += 0.0004 * pores[cast]
    felt = np.isin(c.mid, (ID_DECK, ID_LAP))
    c.shade[felt] *= 1.0 + 0.05 * atlas.noise(c, 6, 5.0)[felt]
    DF.grain(c, ID_FLOOR, pores)
    weather(c)
    c.pad()
    return c


def lut(variant):
    t = np.zeros((256, 3), np.float32)
    for table in (FIXED, VARIANTS[variant]):
        for i, col in table.items():
            t[i] = col
    return t


def export(out_dir, ss=atlas.SS):
    """The glazing in the emission map is neutral grey, each pane the lit
    room behind it; the sign's letters share the mask in their own colour."""
    os.makedirs(out_dir, exist_ok=True)
    c = paint(ss)
    cav = atlas.cavity(c, radius_px=1.5, depth_m=0.012)
    c.weather.dust(cav, (ID_TILE, ID_TILEJ, ID_STRING, ID_FASCIA, ID_SHEET), amount=0.12)
    rough = 0.04 * atlas.noise(c, 13, 20.0)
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
