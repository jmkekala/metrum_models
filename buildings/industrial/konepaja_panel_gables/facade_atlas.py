# SPDX-License-Identifier: GPL-3.0-or-later

"""Albedo, ORM, normal and emission atlas, and shared layout, for
konepaja_panel_gables.

Run standalone to bake the textures into export/:

    python3 facade_atlas.py export

build.py imports this module for every number the mesh and the atlas share:
the plan, every height, opening sizes, region rectangles.

The sheet, in rows from the bottom:

    y   4 .. 426   bay_a, bay_b   one 6 m bay of the halls' sandwich panels,
                                  ground to the top of the pale course: a
                                  plain, b with the wear beside a big door.
                                  A bay is not a divisor of the sheet's 16 m,
                                  so the walls are split on the column lines
                                  and each bay samples one of the two; the
                                  seam lies under the dark column strip.
                                  Above the pale course the gables sample the
                                  courses from 1.1 m up again.
                   right of them  the big sectional door in its frame, the
                                  steel walk door, louvre, roof fan
    y 434 .. 588   up_win         a hall bay over the pale course, with its
                                  strip window; nav_win, the nave's, from
                                  4.4 m to the top of the pale course; the
                                  office's paired window
    y 600 .. 788   ROOF, EAVE, PLINTH   bands tiling in U
    y 798 .. 1022  unique         the office's white panels (one storey), its
                                  entrance, the sign's course, felt, LOD3's
                                  two office pictures, floor slabs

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

ASSET = "konepaja_panel_gables"
ATLAS = 1024
PPM = 64.0
PAD = 2                 # rows a band or region paints beyond its own edge

# ------------------------------------------------------------------ plan
# Build frame: x left to right from the street, y from the front to the rear.
HX0, HX1, HY0, HY1 = 11.0, 29.0, 0.0, 30.0      # the crane hall
NX0, NX1, NY0, NY1 = 0.0, 11.0, 8.0, 30.0       # the low nave
OX0, OX1, OY0, OY1 = 0.0, 11.0, 0.5, 8.0        # the office
BAY = 6.0

# ----------------------------------------------------------- heights (m)
COURSE = 1.1                    # one panel
Z_PLINTH = 0.40
Z_BAND, Z_BAND1 = 5.5, 6.6      # the pale course
H_EAVE, N_EAVE = 9.0, 6.0       # the soffits at the wall faces
TAN = 1.0 / 6.0
ROOF_T = 0.30
EAVE_OV, RAKE = 0.40, 0.30
NAVE_RAKE = 0.10                # over the office's roof
LID = 0.08                      # how far a wall runs up into its roof slab
GUT_X, GUT_Z = 10.40, 6.12      # the box gutter between the nave and the hall
STOREY = 3.0
O_DECK, O_TOP, O_PARAPET = 6.10, 6.40, 0.30
O_PLINTH = 0.3125
O_SILL, O_HEAD = 0.90, 2.30

# ------------------------------------------------------------- openings
STRIP = 0.20                    # the dark column strip
WIN_S0, WIN_S1, WIN_H = 0.60, 5.40, 1.0         # a strip window in its bay
UPW_Z0, NVW_Z0 = 6.65, 4.45
NVW_FOOT = 4.4
BIG = (5.0, 5.5)                # the front door's leaf; the side doors' is
SIDE = (4.5, 5.0)               # the same picture a tenth smaller
RING = 0.25                     # the big door's steel frame, on the wall plane
BIG_D, WALK_D, ENT_D, OWIN_D, WIN_D = 0.25, 0.15, 0.20, 0.10, 0.10
SECTIONS, LIGHT_SEC = 9, 2
WALK, WALK_LEAF = (1.10, 2.20), (0.96, 2.10)
ENT, ENT_LEAF = (2.40, 2.45), (1.00, 2.10)
OWIN = (2.40, 1.40)
LOUV = (1.50, 1.10)
BIG_X = 20.0                    # plan centres
WALK_X = 14.95
SIDE_Y = (9.0, 21.0)
ENT_X = 8.55
OWIN_X = (2.15, 5.35, 8.55)
OWIN_Y = (2.45, 6.05)

TEXT = "KONEISTAMO"
SIGN_Z, SIGN_W = 7.7, 7.0       # the course it stands on, in the gable's middle bay
GABLE_COLS = (0.0, 5.0, 13.0, 18.0)             # the street gable's column lines
CAP, STROKE, TRACK = 0.72, 0.125, 0.11          # m, m, em

# ---------------------------------------------------------------- regions
# name -> (x, y, w, h, pixels a metre)
BIGP = 41.6
R = {
    "bay_a": (4, 4, 384, Z_BAND1 * PPM, PPM),
    "bay_b": (396, 4, 384, Z_BAND1 * PPM, PPM),
    "big": (789, 4, (BIG[0] + 2 * RING) * BIGP, (BIG[1] + RING) * BIGP, BIGP),
    "walk": (789, 252, WALK[0] * PPM, WALK[1] * PPM, PPM),
    "louvre": (869, 252, LOUV[0] * PPM, LOUV[1] * PPM, PPM),
    "rvent": (869, 332, 148, 30, PPM),
    "fan_t": (975, 252, 44, 44, 34.0),
    "fan_s": (975, 304, 44, 20, 40.0),
    "up_win": (4, 434, 384, 2.4 * PPM, PPM),
    "nav_win": (396, 434, 384, 2.2 * PPM, PPM),
    "owin": (789, 434, OWIN[0] * PPM, OWIN[1] * PPM, PPM),
    "far_f": (789, 534, 110, 50, 10.0),
    "far_l": (908, 534, 75, 50, 10.0),
    "off": (4, 798, 5.5 * PPM, 3.4 * PPM, PPM),
    "entry": (366, 798, ENT[0] * PPM, ENT[1] * PPM, PPM),
    "sign": (528, 798, SIGN_W * PPM, COURSE * PPM, PPM),
    "felt": (528, 878, 176, 120, 16.0),
}
ROOF_Y0, ROOF_ROWS = 600.0, 128.0
ROOF_RUN = (HX1 - HX0) / 2.0 + EAVE_OV          # the hall's slope on the plan
EAVE_Y0, EAVE_ROWS = 740.0, ROOF_T * PPM
PLN_Y0, PLN_ROWS = 768.0, O_PLINTH * PPM
UNI_Y = 790.0
GUTTER_PX, GUTTER_R = 10, 0.07
PIPE_STRIP = (EAVE_Y0 + EAVE_ROWS - 7.6, EAVE_Y0 + EAVE_ROWS - 2.4)

FLOORS = {
    "big": DF.Floor(712, 878, BIG[0], BIG_D, ppm=58.0, tread=2.5, spread=1.7),
    "side": DF.Floor(712, 902, SIDE[0], BIG_D, ppm=64.0, tread=2.25, spread=1.5),
    "entry": DF.Floor(712, 928, ENT[0], ENT_D, tread=0.70),
    "walk": DF.Floor(874, 928, WALK[0], WALK_D),
}

PATCH_NAMES = ("blank", "strip", "reveal", "ireveal", "oreveal", "sill", "cope", "upstand",
               "trim", "soffit", "canopy", "gutter", "soot", "rim", "flue", "steel",
               "bollard", "vent_cap")
PATCHES = {n: (716 + 24 * (i % 12), 954 + 24 * (i // 12), 16, 16)
           for i, n in enumerate(PATCH_NAMES)}

# LOD3's pictures of the office's street and left walls: region, wall length
FAR = {"office_front": ("far_f", OX1 - OX0), "office_left": ("far_l", OY1 - OY0)}

# ----------------------------------------------------------- material ids
(ID_BLANK, ID_PANEL, ID_BAND, ID_STRIP, ID_JOINT, ID_PLINTH, ID_FRAME, ID_GLASS, ID_SILL,
 ID_DOOR, ID_WALK, ID_STEEL, ID_HANDLE, ID_DARK, ID_ROOF, ID_TRIM, ID_GUTTER, ID_WHITE,
 ID_FELT, ID_LOUVRE, ID_LETTER, ID_FLOOR, ID_RUBBER, ID_FLUE, ID_YELLOW, ID_OFRAME,
 ID_BJOINT, ID_LAP) = range(28)

SURFACE = {
    ID_BLANK: (0.95, 0.0), ID_PANEL: (0.46, 0.0), ID_BAND: (0.46, 0.0),
    ID_STRIP: (0.42, 0.0), ID_JOINT: (0.72, 0.0), ID_PLINTH: (0.90, 0.0),
    ID_FRAME: (0.42, 0.0), ID_GLASS: (glazing.ROUGHNESS, 0.0), ID_SILL: (0.45, 0.0),
    ID_DOOR: (0.50, 0.0), ID_WALK: (0.50, 0.0), ID_STEEL: (0.45, 0.60),
    ID_HANDLE: (0.32, 0.85), ID_DARK: (0.95, 0.0), ID_ROOF: (0.52, 0.0),
    ID_TRIM: (0.45, 0.0), ID_GUTTER: (0.42, 0.0), ID_WHITE: (0.52, 0.0),
    ID_FELT: (0.92, 0.0), ID_LOUVRE: (0.50, 0.0), ID_LETTER: (0.40, 0.0),
    ID_FLOOR: DF.SURFACE, ID_RUBBER: (0.88, 0.0), ID_FLUE: (0.38, 0.75),
    ID_YELLOW: (0.55, 0.0), ID_OFRAME: (0.42, 0.0), ID_BJOINT: (0.72, 0.0),
    ID_LAP: (0.90, 0.0),
}

# --------------------------------------------------------------- palettes
# One coherent scheme an instance: the halls' panels, the course at the door
# heads, the column strips (with every flashing, gutter and frame of the
# doors), the big doors, the roofs, the sign's letters. The office stays white.
VARIANTS = {
    "blue_grey": {"panel": (104, 121, 137), "band": (190, 196, 198), "strip": (50, 56, 64),
                  "door": (72, 80, 89), "roof": (74, 79, 84), "letter": (222, 225, 224)},
    "light_grey": {"panel": (176, 180, 181), "band": (92, 97, 100), "strip": (58, 61, 64),
                   "door": (78, 82, 85), "roof": (82, 85, 87), "letter": (48, 52, 56)},
    "dull_red": {"panel": (116, 68, 60), "band": (172, 173, 170), "strip": (62, 63, 65),
                 "door": (88, 90, 92), "roof": (80, 80, 80), "letter": (220, 219, 213)},
    "sand_brown": {"panel": (186, 171, 142), "band": (104, 86, 70), "strip": (70, 58, 49),
                   "door": (88, 76, 65), "roof": (84, 75, 68), "letter": (66, 54, 46)},
}
DEFAULT_VARIANT = "blue_grey"

FIXED = {
    ID_BLANK: (60, 60, 60), ID_PLINTH: (140, 139, 134), ID_GLASS: glazing.BASE,
    ID_HANDLE: (166, 166, 164), ID_DARK: (24, 24, 25), ID_WHITE: (204, 206, 203),
    ID_FELT: (92, 93, 93), ID_LAP: (80, 81, 81), ID_FLOOR: DF.COLOUR,
    ID_RUBBER: (38, 38, 39), ID_FLUE: (150, 153, 153), ID_YELLOW: (176, 142, 52),
    ID_STEEL: (138, 142, 143), ID_LOUVRE: (120, 125, 128), ID_OFRAME: (92, 97, 102),
}
EMIT = {ID_GLASS: (255, 255, 255)}
LIT_FACTOR = (1.0, 0.92, 0.80)          # linear: cool-white hall lamps
HALL_NIGHT = 0.55                       # the halls' panes against the office's

# glazing.rooms() draws a level for each pane, one for a whole strip window;
# these drew one under the glass band, so they start from a brighter base
DIM_PANES = ("up_win", "nav_win", "entry", "walk")
DIM_BASE = tuple(1.18 * v for v in glazing.BASE)
SEED_A = 2                              # bay_a's tones, the sign's course too
JOINT_H, STRIP_H, FRAME_H, LETTER_H = -0.008, 0.014, 0.022, 0.03


def bled(name):
    x, y, w, h, _p = R[name]
    return x - PAD, x + w + PAD, y - PAD, y + h + PAD


# ============================================================== the panels
def paint_panels(c, name, z0, seed, strips=True):
    """The halls' wall over region *name*, one bay wide, from height *z0*:
    smooth sandwich panels laid level, each toned a little apart from its
    neighbours, a joint every course, half a dark column strip down either
    side (*strips*), the cast plinth at the foot where the region reaches it."""
    x, y, w, h, p = R[name]
    X0, X1, Y0, Y1 = bled(name)
    c.paint(X0, X1, Y0, Y1, ID_PANEL, 1.0, 1.0, height=0.0)
    sy, sx, Y, X = c.field(X0, X1, Y0, Y1)
    z = np.clip(z0 + (Y - y) / p, z0 + 1e-3, z0 + h / p - 1e-3)
    k = np.floor(z / COURSE).astype(np.int64)
    band = (z > Z_BAND) & (z < Z_BAND1)
    c.mid[sy, sx] = np.where(band, ID_BAND, ID_PANEL)
    c.shade[sy, sx] *= 1.0 + 0.13 * (atlas.hash_unit(k + 3, seed) - 0.5)
    # two shallow stiffening lines a panel, as rolled faces have
    t = (z / COURSE) % 1.0
    for q in (1 / 3.0, 2 / 3.0):
        d = np.abs(t - q) * COURSE * p
        c.height[sy, sx] -= 0.0025 * np.clip(1.0 - d / 0.9, 0.0, 1.0)
        c.shade[sy, sx] *= 1.0 - 0.035 * np.clip(1.0 - d / 0.8, 0.0, 1.0)
    for j in range(0, 10):
        yj = y + (j * COURSE - z0) * p
        if j and Y0 + 1 < yj < Y1 - 1:
            mid = ID_BJOINT if abs(j * COURSE - Z_BAND1) < 0.01 else ID_JOINT
            c.mul(X0, X1, yj - 2.2, yj + 2.2, 0.93, ao=0.88)
            c.paint(X0, X1, yj - 0.7, yj + 0.7, mid, 0.74, 0.66, height=JOINT_H)
    hw = STRIP / 2.0 * p
    edges = ((X0, x + hw, x + hw + 2.4), (x + w - hw, X1, x + w - hw - 2.4))
    for a, b, e in edges if strips else ():
        c.mul(min(b, e), max(a, e), Y0, Y1, 0.90, ao=0.82)
        c.paint(a, b, Y0, Y1, ID_STRIP, 1.0, 1.0)
        sy, sx, Y, X = c.field(a, b, Y0, Y1)
        edge = x + hw - X if a == X0 else X - (x + w - hw)
        c.height[sy, sx] = STRIP_H * np.clip(edge / 1.4, 0.0, 1.0)
    if z0 == 0.0:
        yp = y + Z_PLINTH * p
        c.paint(X0, X1, Y0, yp, ID_PLINTH, 1.0, 1.0, height=-0.012)
        c.mul(X0, X1, yp - 2.5, yp, 0.78, ao=0.75)
        c.paint(X0, X1, yp, yp + 2.0, ID_STRIP, 1.0, 1.0, height=0.010)
        c.mul(X0, X1, Y0, Y0 + 5, 0.90, ao=0.86)


def paint_strip_window(c, name, z0, zw):
    """A bay's strip window: five lights in slim frames, a sill flashing."""
    x, y, _w, _h, p = R[name]
    x0, x1 = x + WIN_S0 * p, x + WIN_S1 * p
    y0, y1 = y + (zw - z0) * p, y + (zw + WIN_H - z0) * p
    c.mul(x0 - 3, x1 + 3, y0 - 2, y1 + 3, 0.92, ao=0.86)
    c.paint(x0 - 1.5, x1 + 1.5, y0 - 1.5, y1 + 1.5, ID_STRIP, 1.0, 0.95, height=0.012)
    c.paint(x0, x1, y0, y1, ID_FRAME, 1.0, 0.92, height=0.0)
    pitch = (x1 - x0) / 5.0
    for i in range(5):
        a, b = x0 + i * pitch + 2.0, x0 + (i + 1) * pitch - 2.0
        c.bevel(a - 2, b + 2, y0, y1, FRAME_H, 1.0)
        c.paint(a, b, y0 + 3.0, y1 - 2.5, ID_GLASS, 1.0, 0.92, height=0.0)
        c.mul(a, b, y1 - 5.0, y1 - 2.5, 0.92, ao=0.85)


def paint_sign(c):
    """KONEISTAMO: ten plain letters standing off the panel course, which is
    toned as the course bay_a gives the gable at that height."""
    paint_panels(c, "sign", SIGN_Z - Z_BAND, SEED_A, strips=False)
    x, y, w, h, p = R["sign"]
    cap, wt = CAP * p, STROKE * p
    wide = lettering.text_width(TEXT, cap, TRACK, wt)
    if wide + wt > w - 16:
        raise ValueError("the sign is %.0f px wide on a %d px course" % (wide + wt, w))
    bx, by = x + (w - wide) / 2.0, y + (h - cap) / 2.0
    lettering.text(c, TEXT, bx + 0.7, by - 1.4, cap, wt + 2.0, None, TRACK - 2.0 / cap,
                   shade=0.76, ao=0.68)
    lettering.text(c, TEXT, bx, by, cap, wt, ID_LETTER, TRACK, shade=1.0, ao=1.0,
                   height=LETTER_H)


def paint_office(c):
    """The office's white panels, upright, 1.1 m apart, one storey."""
    x, y, w, _h, p = R["off"]
    X0, X1, Y0, Y1 = bled("off")
    c.paint(X0, X1, Y0, Y1, ID_WHITE, 1.0, 1.0, height=0.0)
    for i in range(5):
        c.mul(x + i * COURSE * p - (PAD if i == 0 else 0),
              x + (i + 1) * COURSE * p + (PAD if i == 4 else 0), Y0, Y1,
              1.0 + 0.035 * (atlas.hash_unit(i, 77) - 0.5))
    for i in range(6):
        xj = min(max(x + i * COURSE * p, x + 0.3), x + w - 0.3)
        c.mul(max(X0, xj - 1.8), min(X1, xj + 1.8), Y0, Y1, 0.95, ao=0.90)
        c.paint(max(X0, xj - 0.5), min(X1, xj + 0.5), Y0, Y1, ID_WHITE, 0.62, 0.7, height=-0.006)


# ================================================================ bands
def paint_roof(c):
    """Long-run steel roofing, V from the eave to the ridge, a rib every
    0.5 m; the ridge's flashing at the top."""
    y0, y1 = ROOF_Y0 - PAD, ROOF_Y0 + ROOF_ROWS + PAD
    c.paint(0, ATLAS, y0, y1, ID_ROOF, 1.0, 1.0, height=0.0)
    sy, sx, Y, X = c.field(0, ATLAS, y0, y1)
    d = np.abs((X % 32.0) - 16.0)
    c.height[sy, sx] = 0.032 * np.clip((2.6 - d) / 1.2, 0.0, 1.0)
    c.shade[sy, sx] *= np.where((d > 2.0) & (d < 4.4), 0.84, 1.0)
    c.ao[sy, sx] = np.where((d > 2.0) & (d < 4.4), 0.82, 1.0)
    c.shade[sy, sx] *= 1.0 + 0.05 * (atlas.hash_unit(np.floor(X / 32.0).astype(np.int64), 21) - 0.5)
    c.mul(0, ATLAS, y0, ROOF_Y0 + 1.0, 0.86)
    r0 = ROOF_Y0 + ROOF_ROWS - 3.0
    c.paint(0, ATLAS, r0, y1, ID_TRIM, 1.0, 1.0, height=0.03)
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


def paint_plinth(c):
    c.paint(0, ATLAS, PLN_Y0 - PAD, PLN_Y0 + PLN_ROWS + PAD, ID_PLINTH, 1.0, 1.0, height=0.0)
    c.mul(0, ATLAS, PLN_Y0 - PAD, PLN_Y0 + 5, 0.90, ao=0.86)
    c.mul(0, ATLAS, PLN_Y0 + PLN_ROWS - 2.0, PLN_Y0 + PLN_ROWS + PAD, 0.80, ao=0.78)


# ================================================================ openings
def paint_big(c):
    """The big sectional door whole, in its steel frame: nine sections, five
    small lights in the third, a rubber seal on the floor, the dirt and the
    knocks of the traffic through it. Two doors of 4.5 x 5.0 m take the same
    picture a tenth smaller."""
    x, y, w, h, p = R["big"]
    X0, X1, Y0, Y1 = bled("big")
    c.paint(X0, X1, Y0, Y1, ID_STRIP, 1.0, 1.0, height=STRIP_H)
    a, b, t = x + RING * p, x + w - RING * p, y + BIG[1] * p
    c.paint(a, b, Y0, t, ID_DOOR, 1.0, 0.98, height=0.0)
    sec = BIG[1] / SECTIONS * p
    for i in range(SECTIONS):
        z = y + i * sec
        c.mul(a, b, z, z + sec, 1.0 + 0.06 * (atlas.hash_unit(5, i) - 0.5))
        c.lift(a, b, z + sec / 2 - 0.5, z + sec / 2 + 0.5, -0.004)
        c.mul(a, b, z + sec / 2 - 0.5, z + sec / 2 + 0.5, 0.90)
        if i:
            c.mul(a, b, z - 1.6, z + 1.6, 0.92, ao=0.88)
            c.paint(a, b, z - 0.6, z + 0.6, ID_DOOR, 0.58, 0.66, height=-0.008)
    z = y + LIGHT_SEC * sec
    pitch = (b - a) / 5.0
    for i in range(5):
        gx = a + (i + 0.5) * pitch
        c.rounded_rect(gx - 14.5, z + 4.5, 29.0, sec - 9.0, 2, ID_FRAME, 1.0, 0.95, height=0.012)
        c.rounded_rect(gx - 12.5, z + 6.5, 25.0, sec - 13.0, 1.2, ID_GLASS, 1.0, 0.92, height=0.0)
    c.paint(a, b, Y0, y + 2.4, ID_RUBBER, 1.0, 0.85, height=0.0)
    c.mul(a, a + 2.5, Y0, t, 0.82, ao=0.75)
    c.mul(b - 2.5, b, Y0, t, 0.82, ao=0.75)
    c.mul(a, b, t - 4.0, t, 0.80, ao=0.72)


def paint_walk(c):
    x, y, w, h, p = R["walk"]
    c.paint(*bled("walk"), ID_STRIP, 1.0, 1.0, height=0.02)
    a, b = x + (w - WALK_LEAF[0] * p) / 2, x + (w + WALK_LEAF[0] * p) / 2
    y0, y1 = y + DF.T * p, y + WALK_LEAF[1] * p
    c.paint(a, b, y0, y1, ID_WALK, 1.0, 1.0, height=0.0)
    for r in ((a, a + 1, y0, y1), (b - 1, b, y0, y1), (a, b, y1 - 1, y1)):
        c.mul(*r, 0.60, ao=0.7)
    c.paint(b - 26, b - 10, y + 1.28 * p, y + 1.88 * p, ID_FRAME, 1.0, 1.0, height=0.008)
    c.paint(b - 24, b - 12, y + 1.31 * p, y + 1.85 * p, ID_GLASS, 1.0, 0.92, height=0.0)
    c.paint(a + 2, b - 2, y0 + 1, y0 + 13, ID_STEEL, 1.0, 1.0, height=0.003)
    hx, hy = a + 6.0, y + 1.02 * p
    c.paint(hx - 1.5, hx + 1.5, hy - 5, hy + 5, ID_HANDLE, 1.0, 0.9, height=0.01)
    c.stroke((hx, hy + 1), (hx + 8, hy + 1), 2.2, ID_HANDLE, 1.0, 0.9, height=0.04)


def paint_entry(c):
    """The office's entrance: a glazed leaf, a wide side light, a transom."""
    x, y, w, h, p = R["entry"]
    c.paint(*bled("entry"), ID_OFRAME, 1.0, 1.0, height=0.02)
    F = 4.5
    yl = y + ENT_LEAF[1] * p
    a0, a1 = x + F, x + F + ENT_LEAF[0] * p
    c.paint(a0, a1, y + DF.T * p, yl, ID_OFRAME, 1.10, 0.95)
    c.bevel(a0, a1, y, yl, 0.035, 1.0)
    c.paint(a0 + 5, a1 - 5, y + 12, yl - 6, ID_GLASS, 1.0, 0.92, height=0.0)
    c.mul(a1 - 0.4, a1 + 0.8, y, yl, 0.5, ao=0.6)
    hx = a1 - 7.0
    c.paint(hx - 1.2, hx + 1.2, y + 0.80 * p, y + 1.45 * p, ID_HANDLE, 1.0, 0.95, height=0.045)
    mid = a1 + 4.0 + (x + w - F - a1 - 4.0) / 2.0
    for b0, b1 in ((a1 + 4.0, mid - 1.5), (mid + 1.5, x + w - F)):
        c.paint(b0, b1, y + 7, yl - 2, ID_GLASS, 1.0, 0.92, height=0.0)
    c.paint(x + F, mid - 1.5, yl + 3.5, y + h - F, ID_GLASS, 1.0, 0.90, height=0.0)
    c.paint(mid + 1.5, x + w - F, yl + 3.5, y + h - F, ID_GLASS, 1.0, 0.90, height=0.0)


def paint_owin(c):
    """The office's paired window: two sashes and the dark panel between."""
    x, y, w, h, p = R["owin"]
    X0, X1, Y0, Y1 = bled("owin")
    c.paint(X0, X1, Y0, Y1, ID_OFRAME, 1.0, 1.0, height=0.0)
    m0, m1 = x + w / 2 - 9.0, x + w / 2 + 9.0
    for a, b, split in ((x, m0, 0.0), (m1, x + w, 0.0)):
        c.bevel(a, b, y, y + h, 0.02, 1.2)
        c.paint(a + 4, b - 4, y + 5, y + h - 4, ID_GLASS, 1.0, 0.92, height=0.0)
        c.mul(a + 4, b - 4, y + h - 7, y + h - 4, 0.92, ao=0.85)
    c.paint(m0, m1, Y0, Y1, ID_STRIP, 1.05, 0.95, height=0.008)
    c.paint(X0, X1, Y0, y + 1.5, ID_SILL, 1.0, 1.0, height=0.02)


def paint_louvre(c):
    x, y, w, h, p = R["louvre"]
    c.paint(*bled("louvre"), ID_LOUVRE, 1.05, 1.0, height=0.015)
    _slats(c, x + 4, x + w - 4, y + 4, y + h - 4, 5.0)
    c.paint(x + w / 2 - 1.5, x + w / 2 + 1.5, y, y + h, ID_LOUVRE, 1.05, 1.0, height=0.015)


def _slats(c, p0, p1, q0, q1, pitch):
    sy, sx, Y, _X = c.field(p0, p1, q0, q1)
    t = ((Y - q0) % pitch) / pitch
    blade = t > 0.32
    c.mid[sy, sx] = np.where(blade, ID_LOUVRE, ID_DARK)
    c.shade[sy, sx] = np.where(blade, 0.86 + 0.16 * t, 0.8)
    c.height[sy, sx] = np.where(blade, 0.015 * t, -0.01)
    c.ao[sy, sx] = np.where(blade, 0.75 + 0.25 * t, 0.5)


def paint_plant(c):
    """The ridge vent's side (stretched along its length: level slats and a
    bracket's line only) and the roof fan's side and top."""
    x, y, w, h, _p = R["rvent"]
    c.paint(*bled("rvent"), ID_LOUVRE, 1.0, 1.0, height=0.0)
    _slats(c, x - PAD, x + w + PAD, y + 9, y + h - 2, 5.0)
    for i in range(7):
        xc = x + w * i / 6.0
        c.paint(max(x - PAD, xc - 0.7), min(x + w + PAD, xc + 0.7), y, y + h, ID_LOUVRE, 0.95, 0.9)
    x, y, w, h, _p = R["fan_s"]
    c.paint(*bled("fan_s"), ID_LOUVRE, 1.12, 1.0, height=0.0)
    c.mul(x - PAD, x + w + PAD, y - PAD, y + 4, 0.70, ao=0.65)
    x, y, w, h, _p = R["fan_t"]
    c.paint(*bled("fan_t"), ID_LOUVRE, 1.12, 1.0, height=0.0)
    cx, cy = x + w / 2, y + h / 2
    c.disc(cx, cy, w * 0.34, ID_LOUVRE, 0.92, 0.9)
    c.disc(cx, cy, w * 0.27, ID_LOUVRE, 1.16, 1.0, height=0.012)


def paint_felt(c):
    """The office's roof at 16 texels a metre: felt in 1 m sheets, outlets."""
    x, y, w, h, p = R["felt"]
    X0, X1, Y0, Y1 = bled("felt")
    c.paint(X0, X1, Y0, Y1, ID_FELT, 1.0, 1.0, height=0.0)
    for i in range(1, 11):
        c.paint(x + i * p - 0.6, x + i * p + 0.6, Y0, Y1, ID_LAP, 1.0, 0.95)
    c.mul(X0, X1, Y1 - 9, Y1, 0.90, ao=0.80)
    c.mul(X1 - 9, X1, Y0, Y1, 0.90, ao=0.80)
    c.mul(X0, X0 + 11, Y0, Y1, 0.90, ao=0.80)
    c.mul(X0, X1, Y0, Y0 + 11, 0.90, ao=0.80)
    for u, v in ((3.6, 3.6), (8.2, 4.4)):
        c.disc(x + u * p, y + v * p, 0.30 * p, ID_LAP, 0.85, 0.8)
        c.disc(x + u * p, y + v * p, 0.12 * p, ID_DARK, 1.0, 0.5)


PATCH_SPEC = {
    "blank": (ID_BLANK, 1.0, 1.0), "strip": (ID_STRIP, 1.0, 1.0),
    "reveal": (ID_STRIP, 0.92, 0.82), "ireveal": (ID_FRAME, 0.92, 0.84),
    "oreveal": (ID_OFRAME, 0.92, 0.84), "sill": (ID_SILL, 1.0, 0.95),
    "cope": (ID_STRIP, 1.10, 1.0), "upstand": (ID_FELT, 0.95, 0.85),
    "trim": (ID_TRIM, 1.0, 1.0), "soffit": (ID_TRIM, 0.95, 0.80),
    "canopy": (ID_STRIP, 1.05, 1.0), "gutter": (ID_GUTTER, 0.82, 0.70),
    "soot": (ID_DARK, 1.0, 0.45), "rim": (ID_FLUE, 0.92, 1.0),
    "flue": (ID_FLUE, 1.0, 1.0), "steel": (ID_STEEL, 1.0, 1.0),
    "bollard": (ID_YELLOW, 1.0, 1.0), "vent_cap": (ID_TRIM, 1.08, 1.0),
}


# ================================================================= checks
def check_regions():
    rects = {k: v[:4] for k, v in R.items()}
    low = {k: r for k, r in rects.items() if r[1] < ROOF_Y0}
    high = {k: r for k, r in rects.items() if r[1] > ROOF_Y0}
    high.update({"floor_" + k: f.rect for k, f in FLOORS.items()})
    high.update({"patch_" + k: r for k, r in PATCHES.items()})
    bad = atlas.region_problems(low, ATLAS) + atlas.region_problems(high, ATLAS, bands_top=UNI_Y)
    bad += ["%s runs into the bands" % k for k, r in low.items()
            if r[1] + r[3] + 4 > ROOF_Y0]
    if EAVE_Y0 < ROOF_Y0 + ROOF_ROWS + 6 or PLN_Y0 < EAVE_Y0 + EAVE_ROWS + 6:
        bad.append("the bands crowd one another")
    if bad:
        raise ValueError("atlas layout: " + "; ".join(bad))


# ================================================================ weather
def weather(c):
    """Twenty to thirty years of a tidy workshop at the module's moderate
    level: the panels' feet splashed, tyre dirt beside and on the big doors,
    runs under the joints and the windows. V is height from the ground in the
    two bays only up to the pale course, and the gables sample them again from
    1.1 m, so what follows the ground stays under that."""
    steel = (ID_ROOF, ID_GUTTER, ID_TRIM, ID_STRIP, ID_STEEL, ID_LOUVRE, ID_FLUE, ID_FELT,
             ID_LAP, ID_DOOR)
    w = weathering.Weather(c, clean=(ID_GLASS,), steel=steel)
    w.grime(0.045)
    panel = (ID_PANEL, ID_BAND, ID_JOINT, ID_BJOINT)
    w.fade(panel + (ID_STRIP, ID_DOOR, ID_TRIM), 0.09, 0.02)
    w.wash(panel + (ID_WHITE,), 0.014)
    for name in ("bay_a", "bay_b"):
        x, y, rw, rh, p = R[name]
        X0, X1, _Y0, Y1 = bled(name)
        yp = y + Z_PLINTH * p
        w.plinth(X0, X1, y, yp, (ID_PLINTH,))
        heavy = name == "bay_b"
        w.splash(X0, X1, yp, y + COURSE * p, panel + (ID_STRIP,), 0.46 if heavy else 0.38,
                 0.32, 0.26, 0.45)
        for j in range(2, 7):
            w.runs(X0, X1, y + (j - 1) * COURSE * p, y + j * COURSE * p - 0.7, panel,
                   0.10 if j < 6 else 0.13, 26.0)
        if heavy:       # tyre dirt and knocks either side of the door
            def rub(Y, X, nz, x=x, y=y, rw=rw, p=p):
                z = (Y - y) / p
                side = np.minimum(X - x, x + rw - X) / p
                return (0.42 * np.exp(-((z - 0.75) / 0.55) ** 2) * nz("blotch")
                        + 0.30 * nz("speck") * np.exp(-z / 1.4)) * (side < 1.6)
            w.add("D", X0, X1, y, y + 1.9 * p, rub, panel + (ID_STRIP,))
    for name, zw, z0 in (("up_win", UPW_Z0, Z_BAND1), ("nav_win", NVW_Z0, NVW_FOOT)):
        x, y, rw, rh, p = R[name]
        X0, X1, _Y0, Y1 = bled(name)
        w.runs(X0, X1, y + (zw + WIN_H - z0) * p, Y1, panel, 0.12, 40.0)
    x, y, rw, rh, p = R["up_win"]
    w.shelter(x - PAD, x + rw + PAD, y + 1.9 * p, y + 2.4 * p, panel, 0.12)
    x, y, rw, rh, p = R["big"]
    w.splash(x - PAD, x + rw + PAD, y - PAD, y + rh, (ID_DOOR, ID_STRIP), 0.34, 0.45, 0.30, 0.8,
             ppm=p)
    w.add("D", x - PAD, x + rw + PAD, y - PAD, y + rh + PAD, lambda Y, X, nz: 0.06 * nz("blotch")
          + 0.12 * atlas.smoothstep(0.4, 1.7, nz("runs")), (ID_DOOR,))
    # scraped to the zinc on the frame's inner edges, to about 1.6 m
    w.add("R", x - PAD, x + rw + PAD, y, y + 1.6 * p, lambda Y, X, nz: 0.30 * nz("speck")
          + 0.10 * nz("blotch") * np.exp(-(Y - y) / (0.4 * p)), (ID_STRIP,))
    x, y, rw, rh, p = R["walk"]
    w.door(x + 4, x + rw - 4, y, y + rh - 4, (ID_WALK,), handle=(x + 12, y + 1.02 * p))
    x, y, rw, rh, p = R["entry"]
    w.door(x, x + rw, y, y + rh, (ID_OFRAME,))
    x, y, rw, rh, p = R["off"]
    w.add("D", *bled("off"), lambda Y, X, nz: 0.03 + 0.05 * nz("blotch")
          + 0.05 * atlas.smoothstep(0.6, 1.8, nz("wash")), (ID_WHITE,))
    w.plinth(0, ATLAS, PLN_Y0, PLN_Y0 + PLN_ROWS + PAD, (ID_PLINTH,))
    w.roof(0, ATLAS, ROOF_Y0, ROOF_ROWS, ROOF_RUN, (ID_ROOF, ID_TRIM))
    w.add("D", 0, ATLAS, ROOF_Y0 - PAD, ROOF_Y0 + ROOF_ROWS + PAD,
          lambda Y, X, nz: 0.05 + 0.10 * nz("big") * nz("blotch"), (ID_ROOF,))
    x, y, rw, rh, p = R["louvre"]
    w.add("D", *bled("louvre"), lambda Y, X, nz: 0.10 + 0.12 * nz("blotch"), (ID_LOUVRE,))
    w.add("D", *bled("rvent"), lambda Y, X, nz: 0.12 + 0.10 * nz("blotch"), (ID_LOUVRE,))
    w.add("D", *bled("felt"), lambda Y, X, nz: 0.08 + 0.20 * nz("blotch"), (ID_FELT, ID_LAP))
    w.add("G", *bled("felt"), lambda Y, X, nz: 0.14 * nz("big") * nz("blotch"), (ID_FELT, ID_LAP))
    x, y, rw, rh, p = R["felt"]
    for u, v in ((3.6, 3.6), (8.2, 4.4)):
        w.spot(x + u * p, y + v * p, 9.0, (ID_FELT, ID_LAP), 0.16)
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
    paint_plinth(c)
    paint_panels(c, "bay_a", 0.0, SEED_A)
    paint_panels(c, "bay_b", 0.0, 4)
    paint_panels(c, "up_win", Z_BAND1, 3)
    paint_strip_window(c, "up_win", Z_BAND1, UPW_Z0)
    paint_panels(c, "nav_win", NVW_FOOT, 8)
    paint_strip_window(c, "nav_win", NVW_FOOT, NVW_Z0)
    paint_sign(c)
    paint_office(c)
    paint_big(c)
    paint_walk(c)
    paint_entry(c)
    paint_owin(c)
    paint_louvre(c)
    paint_plant(c)
    paint_felt(c)
    for f in FLOORS.values():
        DF.paint(c, f, ID_FLOOR, bleed=PAD)
    atlas.paint_patches(c, PATCHES, PATCH_SPEC)

    c.shade *= 1.0 + 0.018 * atlas.noise(c, 3, 40.0) + 0.010 * atlas.noise(c, 4, 8.0)
    mineral = np.isin(c.mid, (ID_PLINTH, ID_FELT))
    pores = atlas.noise(c, 9, 0.8)
    c.shade[mineral] *= 1.0 + 0.045 * pores[mineral]
    c.height[mineral] += 0.0005 * pores[mineral]
    DF.grain(c, ID_FLOOR, pores)
    weather(c)
    c.pad()
    return c


# =========================================================== far pictures
def far_layers(name):
    """An office wall's picture as (s0, s1, z0, z1, u(s), v(z)) layers, the
    later over the earlier, u and v in atlas pixels."""
    _reg, length = FAR[name]
    out = []

    def lay(s0, s1, z0, z1, x, y, p):
        out.append((s0, s1, z0, z1, lambda s: x + (s - s0) * p, lambda z: y + (z - z0) * p))
    x, y, _w, _h, p = R["off"]
    for lo, hi in ((0.0, STOREY), (STOREY, O_TOP)):
        for a in np.arange(0.0, length, 5.5):
            lay(a, min(a + 5.5, length), lo, hi, x, y, p)
    lay(0.0, length, 0.0, O_PLINTH, 0.0, PLN_Y0, PPM)
    cx, cy, cw, ch = PATCHES["cope"]
    out.append((0.0, length, O_TOP - 0.12, O_TOP, lambda s: 0 * s + cx + cw / 2,
                lambda z: 0 * z + cy + ch / 2))
    for kind, s, z in office_items(name):
        (w, h), (x, y, _w, _h, p) = {"owin": OWIN, "entry": ENT}[kind], R[kind]
        lay(s - w / 2, s + w / 2, z, z + h, x, y, p)
    return out


def office_items(name):
    """(kind, s, sill) of an office wall's openings."""
    if name == "office_front":
        out = [("owin", q - OX0, z) for z in (O_SILL, STOREY + O_SILL) for q in OWIN_X
               if (q, z) != (OWIN_X[2], O_SILL)]
        return out + [("entry", ENT_X - OX0, 0.0)]
    return [("owin", OY1 - q, z) for z in (O_SILL, STOREY + O_SILL) for q in OWIN_Y]


def far(img, decode=lambda v: v, encode=lambda v: v, n=12):
    """Compose LOD3's office pictures into a finished map, box-filtered from
    the full-size artwork in linear values, their own edges bled round them."""
    src, out = np.asarray(img), np.array(img, dtype=np.float32)
    e = 2 * PAD
    for name, (reg, length) in FAR.items():
        x, y, w, h, _p = R[reg]
        S = np.clip((np.arange((w + 2 * e) * n) + 0.5) / n - e, 0.02, w - 0.02) * length / w
        Z = np.clip((np.arange((h + 2 * e) * n) + 0.5) / n - e, 0.02, h - 0.02) * O_TOP / h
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


# ================================================================= export
def lut(variant):
    pal = VARIANTS[variant]
    t = np.zeros((256, 3), np.float32)
    for i, col in FIXED.items():
        t[i] = col
    for i, k in ((ID_PANEL, "panel"), (ID_BAND, "band"), (ID_STRIP, "strip"), (ID_TRIM, "strip"),
                 (ID_GUTTER, "strip"), (ID_SILL, "strip"), (ID_DOOR, "door"), (ID_WALK, "door"),
                 (ID_ROOF, "roof"), (ID_LETTER, "letter")):
        t[i] = pal[k]
    t[ID_FRAME] = [min(255.0, 1.25 * v + 34) for v in pal["strip"]]
    t[ID_JOINT] = [0.70 * v for v in pal["panel"]]
    t[ID_BJOINT] = [0.70 * v for v in pal["panel"]]
    return t


def export(out_dir, ss=atlas.SS):
    """Every pane of the mask is the lit room behind it, neutral grey, the
    halls' dimmer than the office's; nothing else glows."""
    os.makedirs(out_dir, exist_ok=True)
    c = paint(ss)
    cav = atlas.cavity(c, radius_px=1.5, depth_m=0.010)
    c.weather.dust(cav, (ID_PANEL, ID_BAND, ID_JOINT, ID_DOOR, ID_ROOF), amount=0.12)
    rough = 0.04 * atlas.noise(c, 13, 20.0)
    path = os.path.join(out_dir, ASSET)
    glass = atlas.coverage(c, ID_GLASS)
    emit = glazing.night_rooms(glass > 0, atlas.emission_colours(c, EMIT))
    for name in ("up_win", "nav_win", "big", "walk"):
        x0, x1, y0, y1 = (int(round(v)) for v in bled(name))
        emit[y0:y1, x0:x1] = atlas.linear_to_srgb(
            atlas.srgb_to_linear(emit[y0:y1, x0:x1]) * HALL_NIGHT)
    written = [atlas.save(far(atlas.orm(c, SURFACE, rough, 0.5 * cav)), path + "_orm.png"),
               atlas.save(far_normal(atlas.normal_map(c, flat_ids=(ID_GLASS,))),
                          path + "_normal.png"),
               atlas.save(far_colour(emit), path + "_emission.png")]
    for v in VARIANTS:
        rgb = atlas.albedo(c, lut(v), grime=0.20 * cav)
        low = np.zeros(glass.shape, bool)
        for n in DIM_PANES:
            x, y, w, h, _p = R[n]
            low[int(y):int(y + h), int(x):int(x + w)] = True
        rgb = glazing.rooms((glass >= 0.5) & ~low, rgb)
        rgb = glazing.rooms((glass >= 0.5) & low, rgb, base=DIM_BASE)
        written.append(atlas.save(far_colour(rgb), "%s_albedo_%s.png" % (path, v)))
    return written


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "export":
        for p in export(os.path.join(HERE, "export")):
            print(p)
    else:
        print(__doc__)
