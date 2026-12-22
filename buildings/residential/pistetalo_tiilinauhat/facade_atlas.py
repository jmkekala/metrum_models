# SPDX-License-Identifier: GPL-3.0-or-later

"""Albedo, ORM, normal and emission atlas for pistetalo_tiilinauhat, and the
layout build.py maps into.

build.py imports the levels, openings, positions and region rects from here,
so the pixel layout and the UVs cannot drift apart. Importing this module only
defines those constants; the painting runs when paint() is called and is
rasterised by scripts/atlas.py (numpy and scipy; Pillow to save).

    python3 facade_atlas.py export      # writes every map into ./export

A trim sheet, rows from the bottom:

    y    4 ..   24   PLINTH  cast concrete, z 0 .. 0.31
    y   40 ..  232   WALL    one storey of brick, periodic in U and V
    y  248 ..  284   ROOF    felt, V compressed over the deck's depth
    y  294 ..  470   the balconies' back walls, entrance, oak, screen, patches
    y  480 ..  592   windows, slats, the floor slab
    y  600 ..  693   plant room, solar row, the far tiers' small regions
    y  702 ..  746   the far tiers' ground storey
    y  756 ..  987   the far tiers' walls, seven storeys each, lying down

A storey is 192 px: a relief band of 27 (a soldier course between two
stretcher courses, 17 + 2 x 5) and 33 courses of 5, the catalog's brick module
exactly. The coursing therefore runs on from storey to storey.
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
import weathering  # noqa: E402

ASSET = "pistetalo_tiilinauhat"
ATLAS = 1024
PPM = 64.0

# ------------------------------------------------------------ levels, metres
STOREY = 3.0
FLOORS = tuple(3.0 * k for k in range(1, 8))      # seven residential storeys
COURSE = brickwork.COURSE
SLAB = 0.27                     # the relief band starts this far under a floor
BAND_PX, SOLDIER_PX = 27, 17
BAND = BAND_PX / PPM            # 0.422
Z_PLINTH = round(BAND - SLAB + 2 * COURSE, 3)     # 0.308, on a bed joint
Z_TOP, Z_DECK, COPING = 24.60, 24.05, 0.06
DROP, RAIL = 0.02, 1.10         # a balcony's floor under the flat's; its front's
                                # head over it


def cell(k):
    """The foot of storey *k*'s wall (0: the ground storey): its band's."""
    return STOREY * k - SLAB


# ------------------------------------------------------------------ the plan
HX, HY = 10.80, 9.00
NX, NY = 3.60, 1.80             # a corner balcony, along x and along y
RUN = 14.40                     # the wall between two corners, on every side
LOGGIA = (3.60, 7.20)           # the fifth flat's, along the west run
LOGGIA_D = 1.80

# ------------------------------------------------------------------ openings
WINDOW, SILL = (1.60, 1.70), 0.70
SHIFT = 0.60                    # between the windows of alternate storeys
# window centres along a run, from the viewer's left, before the shift
COLUMNS = {"front": (2.40, 7.20, 12.00), "rear": (2.40, 7.20, 12.00),
           "east": (1.80, 5.40, 9.00, 12.60), "west": (1.80, 9.00, 12.60)}
# the ground storey's, along the whole wall: common rooms' windows, and slatted
# screens before the bicycle and plant stores
GROUND = {
    "front": (("screen", 2.20), ("win", 5.70), ("win", 15.90), ("screen", 19.40)),
    "rear": (("screen", 2.20), ("win", 6.00), ("screen", 10.80), ("win", 15.60),
             ("screen", 19.40)),
    "east": (("screen", 3.30), ("win", 7.10), ("win", 10.90), ("screen", 14.70)),
}
GROUND["west"] = GROUND["east"]
ENTRANCE, LOBBY = (4.80, round(Z_PLINTH + 29 * COURSE, 3)), 1.50    # 2.574 high
LEAF_W, LEAF_H = 1.00, 2.10


def windows(name, k):
    """The window centres of run *name* on storey *k* (1 .. 7)."""
    d = SHIFT / 2.0 * (1 if k % 2 else -1)
    return [s + d for s in COLUMNS[name]]


# --------------------------------------------------------------- atlas layout
PLINTH_Y0, WALL_Y0, ROWS, PAD = 4.0, 40, 192, 8
ROOF_Y0, ROOF_H = 248.0, 36.0
U1, U2, U3, U4, U5 = 294.0, 480.0, 600.0, 702.0, 756.0
PPF = 16.0                      # the far tiers: a storey is 48 px
PPB = 32.0                      # their balcony fronts
BACK_H = STOREY - SLAB + DROP   # a balcony, from its floor to the slab above
SLAT_H = SLAB + RAIL - BAND     # the slats, from the band's top to the head
H_FAR = STOREY * 7
PLANT, PLANT_PPM = (9.0, 4.5, 2.4), 30.0
SOLAR = (8.0, 1.14, 24.0)       # a row's length, slope and density


def _px(w, h, q=PPM):
    return w * q, h * q


REGIONS = {
    "back": (4.0, U1) + _px(NX, BACK_H),
    "sback": (241.0, U1) + _px(NY, BACK_H),
    "entrance": (363.0, U1) + _px(*ENTRANCE),
    "oak": (677.0, U1) + _px(LOBBY, ENTRANCE[1]),
    "screen": (780.0, U1) + _px(*WINDOW),
    "win_a": (4.0, U2) + _px(*WINDOW),
    "win_b": (113.0, U2) + _px(*WINDOW),
    "win_c": (222.0, U2) + _px(*WINDOW),
    "slats": (331.0, U2) + _px(NX, SLAT_H),
    "front": (331.0, U2 + 68.0) + _px(NX, BAND + SLAT_H, PPB),
    "plant": (4.0, U3) + _px(PLANT[0], PLANT[2], PLANT_PPM),
    "plant_side": (281.0, U3) + _px(PLANT[1], PLANT[2], PLANT_PPM),
    "far_back": (424.0, U3) + _px(H_FAR, NX, PPF),
    "far_sback": (424.0, U3 + 64.0) + _px(H_FAR, NY, PPF),
    "far_top": (767.0, U3) + (64.0, (Z_TOP - cell(8)) * PPF),
    "lid": (840.0, U3) + _px(NX, NY, PPF),
    "solar": (767.0, U3 + 38.0) + _px(SOLAR[0], SOLAR[1], SOLAR[2]),
    "g_front": (4.0, U4) + _px(2 * HX, cell(1), PPF),
    "g_rear": (356.0, U4) + _px(2 * HX, cell(1), PPF),
    "f_front": (3.0, U5) + _px(H_FAR, RUN, PPF),
    "f_east": (344.0, U5) + _px(H_FAR, RUN, PPF),
    "f_west": (685.0, U5) + _px(H_FAR, RUN, PPF),
}
REGIONS["g_east"] = (708.0, U4) + _px(2 * HY, cell(1), PPF)
FLOOR = DF.Floor(568.0, U2, ENTRANCE[0], LOBBY)
PATCHES = {name: (890.0 + 18.0 * (i % 7), U1 + 2.0 + 18.0 * (i // 7), 8.0, 8.0)
           for i, name in enumerate((
               "reveal", "sill", "blank", "coping", "upstand", "soffit", "floor", "inner",
               "rim", "ledge", "cheek", "plant_top", "vent", "cap", "solar_back", "s_reveal"))}

# -------------------------------------------------------------- material ids
(BLANK, BRICK, BRICK2, MORTAR, DARK, DARK2, DMORTAR, FAR_FIELD, FAR_BAND, SASH, GLASS, DEEP,
 SLAT, GAP, BACK, METAL, PLINTH, FELT, OAK, OAKGAP, DOOR, HANDLE, SLABCOL, PLANTCOL, LOUVRE,
 SOLARCOL, SOLARBAR, FLOORCOL) = range(28)
# DEEP is glass at the back of a loggia painted on a far wall: it lights with
# the rest, but matte, since out there it would mirror the sky
PANES = (GLASS, DEEP)
BRICKS = (BRICK, BRICK2, MORTAR, DARK, DARK2, DMORTAR)
SURFACE = {
    BLANK: (0.95, 0.0), BRICK: (0.84, 0.0), BRICK2: (0.80, 0.0), MORTAR: (0.93, 0.0),
    DARK: (0.78, 0.0), DARK2: (0.74, 0.0), DMORTAR: (0.93, 0.0), FAR_FIELD: (0.86, 0.0),
    FAR_BAND: (0.82, 0.0), SASH: (0.46, 0.0), GLASS: (0.08, 0.0), DEEP: (0.90, 0.0),
    SLAT: (0.45, 0.0), GAP: (0.92, 0.0), BACK: (0.62, 0.0), METAL: (0.46, 0.0),
    PLINTH: (0.90, 0.0), FELT: (0.93, 0.0), OAK: (0.62, 0.0), OAKGAP: (0.90, 0.0),
    DOOR: (0.44, 0.0), HANDLE: (0.32, 0.80), SLABCOL: (0.86, 0.0), PLANTCOL: (0.55, 0.0),
    LOUVRE: (0.60, 0.0), SOLARCOL: (0.22, 0.0), SOLARBAR: (0.45, 0.0), FLOORCOL: DF.SURFACE,
}

# ------------------------------------------------------------------ palettes
VARIANTS = {
    "sand": {"brick": (190, 173, 144), "brick2": (174, 155, 126), "mortar": (178, 166, 146),
             "dark": (122, 107, 89), "dmortar": (126, 116, 102), "accent": (124, 74, 60)},
    "dark_brown": {"brick": (112, 90, 76), "brick2": (97, 78, 66), "mortar": (116, 102, 91),
                   "dark": (70, 57, 50), "dmortar": (80, 70, 64), "accent": (164, 122, 66)},
    "light_grey": {"brick": (174, 172, 165), "brick2": (159, 157, 150), "mortar": (166, 164, 158),
                   "dark": (114, 112, 108), "dmortar": (118, 116, 112), "accent": (84, 104, 98)},
    "brick_red": {"brick": (147, 86, 67), "brick2": (131, 76, 60), "mortar": (142, 118, 104),
                  "dark": (92, 56, 47), "dmortar": (98, 78, 70), "accent": (74, 86, 98)},
}
DEFAULT_VARIANT = "sand"
FIXED = {
    BLANK: (52, 52, 52), SASH: (76, 66, 56), GLASS: glazing.BASE, DEEP: (27, 29, 31),
    SLAT: (96, 76, 58), GAP: (42, 36, 31), BACK: (86, 77, 68), METAL: (72, 66, 60),
    PLINTH: (134, 131, 124), FELT: (92, 91, 90), OAK: (164, 124, 82), OAKGAP: (76, 54, 36),
    DOOR: (80, 68, 56), HANDLE: (158, 150, 132), SLABCOL: (172, 168, 159),
    SOLARCOL: (32, 36, 46), SOLARBAR: (92, 94, 98), FLOORCOL: DF.COLOUR,
}
BAND_IDS = {
    "PLINTH": ((0, 30), {PLINTH}),
    "WALL": ((WALL_Y0 - PAD, WALL_Y0 + ROWS + PAD), set(BRICKS)),
    "ROOF": ((244, 288), {FELT}),
}


# =================================================================== bands
def paint_plinth(c):
    y0, h = PLINTH_Y0, Z_PLINTH * PPM
    c.paint(0, ATLAS, 0, y0 + h + 4, PLINTH, 1.0, 1.0, height=0.0)
    for x in range(0, ATLAS, 256):
        c.mul(max(x - 0.6, 0), x + 0.6, 0, y0 + h + 4, 0.80, ao=0.8)
    c.mul(0, ATLAS, y0 + h - 1.0, y0 + h + 4, 0.86, ao=0.85)


def paint_wall(c):
    """One storey: the relief band from its foot, then 33 courses of the
    catalog's stretcher bond. The band stands 12 mm proud, its soldiers 20."""
    y0 = float(WALL_Y0)
    y1, y2 = y0 + BAND_PX, y0 + ROWS
    p = 5.0
    brickwork.paint(c, 0, ATLAS, y1, y2, (BRICK, BRICK2, MORTAR), tone_courses=33, seed=17,
                    tone=(0.91, 0.18), joint_shade=0.92)
    for a in (y0, y1 - p):
        brickwork.paint(c, 0, ATLAS, a, a + p, (DARK, DARK2, DMORTAR), tone_courses=1,
                        seed=int(29 + a), tone=(0.92, 0.16), joint_shade=0.90, y_ref=a - p)
        c.lift(0, ATLAS, a, a + p, 0.012)
    # the soldiers, 5.12 px wide: 200 of them round the sheet
    a, b = y0 + p, y1 - p
    sy, sx, Y, X = c.field(0, ATLAS, a, b)
    w = ATLAS / 200.0
    n = np.floor(X / w).astype(np.int64)
    joint = ((X - n * w) < 1.0) | (Y - a < 1.0)
    dark = atlas.hash_unit(n, 5) < 0.17
    c.mid[sy, sx] = np.where(joint, DMORTAR, np.where(dark, DARK2, DARK))
    c.shade[sy, sx] = np.where(joint, 0.90, 0.92 + 0.16 * atlas.hash_unit(n, 7))
    c.ao[sy, sx] = np.where(joint, 0.80, 1.0)
    c.height[sy, sx] = np.where(joint, 0.012, 0.020)
    # what the band's relief keeps from the sky, whatever the sun does
    c.mul(0, ATLAS, y2 - 1.2, y2, 0.90, ao=0.82)


def paint_roof(c):
    c.paint(0, ATLAS, ROOF_Y0 - 4, ROOF_Y0 + ROOF_H + 4, FELT, 1.0, 1.0, height=0.0)
    sy, sx, Y, X = c.field(0, ATLAS, ROOF_Y0 - 4, ROOF_Y0 + ROOF_H + 4)
    k = np.floor((Y - ROOF_Y0) / 4.0).astype(np.int64)
    c.shade[sy, sx] = ((1.0 + 0.07 * (atlas.hash_unit(8, k) - 0.5))
                       * (1.0 + 0.05 * atlas.noise(c, 80, 6.0, 2.0)[sy, sx]))


# ================================================================== openings
class Pen:
    """Paints in metres on a region whose corner is (x, y) at *q* px a metre;
    *lying* turns it: the second coordinate runs along U, the first up V."""

    def __init__(self, c, region, q=PPM, lying=False):
        self.c, self.q, self.lying = c, q, lying
        self.x, self.y = region[0], region[1]
        self.w, self.h = region[2], region[3]

    def rect(self, u0, u1, v0, v1):
        if self.lying:
            u0, u1, v0, v1 = v0, v1, u0, u1
        q = self.q
        return self.x + u0 * q, self.x + u1 * q, self.y + v0 * q, self.y + v1 * q

    def paint(self, u0, u1, v0, v1, *a, **k):
        self.c.paint(*self.rect(u0, u1, v0, v1), *a, **k)

    def mul(self, u0, u1, v0, v1, *a, **k):
        self.c.mul(*self.rect(u0, u1, v0, v1), *a, **k)

    def bevel(self, u0, u1, v0, v1, h, w):
        self.c.bevel(*self.rect(u0, u1, v0, v1), h, w)

    def fill(self, *a, bleed=2, **k):
        """The whole region and *bleed* px round it."""
        self.c.paint(self.x - bleed, self.x + self.w + bleed, self.y - bleed,
                     self.y + self.h + bleed, *a, **k)


def light(p, u0, u1, v0, v1, f, fine, ao=0.9, glass=GLASS, frame=1.0):
    """One light: a dark frame *f* metres wide round a pane."""
    p.paint(u0, u1, v0, v1, SASH, frame, ao, height=0.0)
    if fine:
        p.bevel(u0, u1, v0, v1, 0.012, 0.9)
    p.paint(u0 + f, u1 - f, v0 + f, v1 - f, glass, 1.0, ao, height=0.0)
    if fine:
        p.mul(u0 + f, u1 - f, v1 - f - 1.0 / p.q, v1 - f, 0.82, ao=ao * 0.85)


def window(p, u, v, vent, fine=True):
    """A window with its corner at (u, v): one large fixed light and a vent
    sash at *vent* ("left", "right" or None: one light over a low one)."""
    w, h = WINDOW
    f = 0.055 if fine else 0.065
    b = 3.0 / p.q if fine else 0.0
    s = 0.045 if fine else 0.0
    p.paint(u - b, u + w + b, v - b, v + h + b, SASH, 0.95, 0.95, height=0.0)
    if vent is None:
        light(p, u, u + w, v + 0.52, v + h, f, fine)
        light(p, u, u + w, v + s, v + 0.52, f, fine)
    else:
        cut = u + 0.50 if vent == "left" else u + w - 0.50
        light(p, u, cut, v + s, v + h, f, fine)
        light(p, cut, u + w, v + s, v + h, f, fine)
        if fine:
            p.mul(cut - 0.4 / p.q, cut + 0.4 / p.q, v + s, v + h, 0.65, ao=0.75)
    if fine:
        p.paint(u - b, u + w + b, v - b, v + s, METAL, 1.12, 0.95, height=0.025)


VENTS = {"win_a": "left", "win_b": "right", "win_c": None}


def window_kind(i, k):
    """Which of the three windows column *i* has on storey *k*."""
    return ("win_a", "win_c", "win_b")[(2 * i + k) % 3]


def back(p, u, v, wide=True, fine=True, ao=0.62, glass=GLASS, shade=0.95):
    """What stands behind a balcony, its floor at *v*: dark boarding with a
    glazed door and a wide low window, or one tall window in the short wall."""
    w = NX if wide else NY
    b = 2.0 / p.q if fine else 0.0
    p.paint(u - b, u + w + b, v - b, v + BACK_H + b, BACK, shade, ao, height=0.0)
    if fine:
        for i in range(1, int(w / 0.30)):
            x = u + 0.30 * i
            p.paint(x - 0.5 / p.q, x + 0.5 / p.q, v, v + BACK_H, BACK, shade * 0.72, ao * 0.9,
                    height=-0.006)
    p.mul(u - b, u + w + b, v + BACK_H - 0.22, v + BACK_H + b, 0.84, ao=ao * 0.75)
    top, f = v + 2.32, 0.06 if fine else 0.07
    if wide:
        light(p, u + 0.18, u + 1.10, v + 0.06, top, 0.085, fine, ao, glass)
        light(p, u + 1.10, u + 2.20, v + 0.42, top, f, fine, ao, glass)
        light(p, u + 2.20, u + 3.30, v + 0.42, top, f, fine, ao, glass)
        if fine:
            p.paint(u + 1.02, u + 1.045, v + 1.0, v + 1.15, HANDLE, 0.9, ao, height=0.03)
    else:
        light(p, u + 0.35, u + 1.45, v + 0.42, top, f, fine, ao, glass)


def boards(p, u0, u1, v0, v1, pitch, seed, mid=OAK, gap=OAKGAP, ao=0.9, h=0.012):
    """Upright boards with open joints."""
    c = p.c
    sy, sx, Y, X = c.field(*p.rect(u0, u1, v0, v1))
    if Y.size == 0:
        return
    s = (X - p.x) / p.q
    n = np.floor(s / pitch).astype(np.int64)
    f = s / pitch - n
    joint = f < 1.0 / (pitch * p.q)
    c.mid[sy, sx] = np.where(joint, gap, mid)
    grain = atlas.noise(c, seed, 0.6, 9.0)[sy, sx]
    c.shade[sy, sx] = np.where(joint, 1.0, (0.90 + 0.18 * atlas.hash_unit(n, seed))
                               * (1.0 + 0.030 * grain))
    c.ao[sy, sx] = np.where(joint, 0.6 * ao, ao)
    c.height[sy, sx] = np.where(joint, -h, 0.0)


def paint_entrance(c):
    """The back of the niche: oak boards, the glazed leaf on the axis, a wide
    light beside it and a row of lights over both."""
    w, h = ENTRANCE
    p = Pen(c, REGIONS["entrance"])
    px = 1.0 / PPM
    p.fill(OAK, 0.9, 0.75, height=0.0)
    boards(p, -2 * px, w + 2 * px, -2 * px, h + 2 * px, 0.125, 61, ao=0.75)
    a, z = (w - LEAF_W) / 2.0, (w + LEAF_W) / 2.0
    side, head = z + 1.30, LEAF_H
    p.paint(a - 0.06, side + 0.06, 0.0, h - 0.06, DOOR, 1.0, 0.75, height=0.012)
    light(p, z + 0.03, side, 0.10, head, 0.06, True, 0.75)
    light(p, a, z, head + 0.05, h - 0.12, 0.05, True, 0.75)
    light(p, z + 0.03, side, head + 0.05, h - 0.12, 0.05, True, 0.75)
    p.paint(a, z, DF.T, head, DOOR, 0.92, 0.75, height=0.02)
    p.paint(a + 0.13, z - 0.13, 0.32, head - 0.13, GLASS, 1.0, 0.75, height=0.0)
    for u in (a, z):
        p.mul(u - 0.4 * px, u + 0.4 * px, 0.0, head, 0.55, ao=0.6)
    p.mul(a, z, head - 0.4 * px, head + 0.4 * px, 0.55, ao=0.6)
    p.paint(a + 0.055, a + 0.09, 0.85, 1.45, HANDLE, 1.0, 0.8, height=0.045)
    # the letter boxes' panel beside the door, and the entry phone
    p.paint(0.55, 1.55, 0.75, 1.65, METAL, 1.25, 0.75, height=0.02)
    for i in range(1, 5):
        p.mul(0.55 + 0.2 * i - 0.4 * px, 0.55 + 0.2 * i + 0.4 * px, 0.75, 1.65, 0.7)
    for i in range(1, 6):
        p.mul(0.55, 1.55, 0.75 + 0.15 * i - 0.4 * px, 0.75 + 0.15 * i + 0.4 * px, 0.7)
    p.paint(1.70, 1.80, 1.20, 1.45, METAL, 1.6, 0.8, height=0.015)
    p = Pen(c, REGIONS["oak"])
    p.fill(OAK, 0.9, 0.7, height=0.0)
    boards(p, -2 * px, LOBBY + 2 * px, -2 * px, h + 2 * px, 0.125, 62, ao=0.72)


def slats(p, u0, u1, v0, v1, pitch=0.125, ao=0.95):
    """An opaque front of upright bronze slats, dark between them."""
    c = p.c
    sy, sx, _Y, X = c.field(*p.rect(u0, u1, v0, v1))
    s = (X - p.x) / p.q / pitch
    n = np.floor(s).astype(np.int64)
    f = s - n
    gap = f > 0.66
    c.mid[sy, sx] = np.where(gap, GAP, SLAT)
    c.shade[sy, sx] = np.where(gap, 1.0, 0.94 + 0.12 * atlas.hash_unit(n, 91))
    c.ao[sy, sx] = np.where(gap, 0.55, ao)
    c.height[sy, sx] = np.where(gap, 0.0, 0.025)


def paint_fronts(c):
    px = 1.0 / PPM
    p = Pen(c, REGIONS["slats"])
    slats(p, -2 * px, NX + 2 * px, -2 * px, SLAT_H + 2 * px)
    for i in range(0, 5):               # the panels' posts; the free corner's at 0
        u = 0.9 * i
        p.paint(u - 0.03, u + 0.03, -2 * px, SLAT_H, SLAT, 0.90, 0.95, height=0.03)
    p.paint(-2 * px, NX + 2 * px, SLAT_H - 0.055, SLAT_H + 2 * px, SLAT, 1.18, 1.0, height=0.04)
    p.paint(-2 * px, NX + 2 * px, -2 * px, 0.035, SLAT, 0.86, 0.85, height=0.03)
    p.mul(-2 * px, NX + 2 * px, SLAT_H - 0.075, SLAT_H - 0.055, 0.75, ao=0.8)
    # the far tiers' front: the band and the slats together
    p = Pen(c, REGIONS["front"], PPB)
    p.fill(FAR_SLAT_ID, 1.0, 0.95, height=0.0)
    p.paint(-0.1, NX + 0.1, -0.1, BAND, FAR_BAND, 1.0, 1.0, height=0.0)
    p.paint(-0.1, NX + 0.1, BAND + SLAT_H - 0.055, BAND + SLAT_H + 0.1, SLAT, 1.12, 1.0)
    # the same front from above, closed at its head: the rail round the floor
    p = Pen(c, REGIONS["lid"], PPF)
    p.fill(SLABCOL, 0.13, 0.45, height=0.0)    # as deep in shade as the open ones
    p.paint(-0.1, 0.07, -0.1, NY + 0.1, SLAT, 1.10, 1.0)
    p.paint(-0.1, NX + 0.1, -0.1, 0.07, SLAT, 1.10, 1.0)
    p = Pen(c, REGIONS["screen"])
    p.fill(SASH, 1.0, 0.95, height=0.0)
    slats(p, 0.06, WINDOW[0] - 0.06, 0.06, WINDOW[1] - 0.06, pitch=0.125)
    p.mul(0.0, WINDOW[0], WINDOW[1] - 0.09, WINDOW[1] - 0.06, 0.8, ao=0.8)


FAR_SLAT_ID = 28                # the slats' mean, measured as FAR_FIELD is


def paint_plant(c):
    """The plant room: standing-seam sheet in the accent colour; on its front
    the door onto the roof and two louvres."""
    q = PLANT_PPM
    for name in ("plant", "plant_side"):
        x, y, w, h = REGIONS[name]
        c.paint(x - 2, x + w + 2, y - 2, y + h + 2, PLANTCOL, 1.0, 1.0, height=0.0)
        n = int(round(w / q / 0.5))
        for i in range(n + 1):
            u = x + w * i / n
            c.paint(max(u - 0.5, x - 2), min(u + 0.5, x + w + 2), y - 2, y + h + 2, PLANTCOL, 1.06,
                    1.0, height=0.02)
            c.mul(u + 0.5, u + 1.2, y - 2, y + h + 2, 0.82, ao=0.9)
        c.paint(x - 2, x + w + 2, y + h - 2.6, y + h + 2, METAL, 1.0, 1.0, height=0.01)
        c.mul(x - 2, x + w + 2, y - 2, y + 2.0, 0.84, ao=0.8)
    p = Pen(c, REGIONS["plant"], q)
    p.paint(0.95, 2.05, 0.0, 2.12, METAL, 1.05, 0.9, height=0.0)
    p.paint(1.0, 2.0, 0.05, 2.07, PLANTCOL, 0.80, 0.9, height=0.0)
    p.paint(1.86, 1.93, 0.95, 1.10, HANDLE, 0.9, 0.9)
    for u in (3.6, 6.3):
        p.paint(u, u + 1.8, 0.75, 1.85, LOUVRE, 1.0, 0.85, height=0.0)
        for i in range(6):
            p.mul(u + 0.05, u + 1.75, 0.80 + 0.17 * i, 0.86 + 0.17 * i, 0.55, ao=0.6)
    p = Pen(c, REGIONS["solar"], SOLAR[2])
    p.fill(SOLARCOL, 1.0, 1.0, height=0.0)
    for i in range(8):
        u = float(i)
        p.mul(u, u + 1.0, -0.1, SOLAR[1] + 0.1, 0.94 + 0.12 * float(atlas.hash_unit(i, 3)))
    for i in range(9):
        p.paint(i - 0.02, i + 0.02, -0.1, SOLAR[1] + 0.1, SOLARBAR, 1.0, 1.0)
    for v in (0.0, SOLAR[1]):
        p.paint(-0.1, SOLAR[0] + 0.1, v - 0.03, v + 0.03, SOLARBAR, 1.0, 1.0)


# =============================================================== far tiers
def paint_far(c):
    """The runs of wall, seven storeys lying down; the ground storey; the
    walls behind a corner's balconies. FAR_FIELD and FAR_BAND take the mean
    colours of the near brick, variant by variant (export())."""
    for name in ("front", "east", "west"):
        p = Pen(c, REGIONS["f_" + name], PPF, lying=True)
        p.fill(FAR_FIELD, 1.0, 0.98, height=0.0)
        for k in range(1, 8):
            z = cell(k) - cell(1)
            p.paint(-0.13, RUN + 0.13, z - (0.13 if k == 1 else 0.0), z + BAND, FAR_BAND, 1.0, 1.0)
            for i, s in enumerate(windows(name, k)):
                window(p, s - WINDOW[0] / 2.0, z + SLAB + SILL, VENTS[window_kind(i, k)], False)
            if name == "west":          # the loggia, as the last tier shows it
                a, b = LOGGIA
                zr, zc = z + SLAB + RAIL, z + STOREY
                p.paint(a, b, zr, zc, BACK, 0.13, 0.30)
                light(p, a + 0.18, a + 1.10, zr, zc - 0.36, 0.07, False, 0.30, DEEP, 0.22)
                light(p, a + 1.10, a + 3.30, zr, zc - 0.36, 0.07, False, 0.30, DEEP, 0.22)
                p.paint(a, b, z + BAND, zr, FAR_SLAT_ID, 1.0, 0.95)
                p.paint(a, b, zr - 0.06, zr, SLAT, 1.12, 1.0)
    for key, wide in (("far_back", True), ("far_sback", False)):
        p = Pen(c, REGIONS[key], PPF, lying=True)
        p.fill(BACK, 0.95, 0.62, height=0.0)
        for k in range(7):
            back(p, 0.0, STOREY * k + SLAB - DROP, wide, fine=False)
    for name in ("front", "rear", "east"):
        p = Pen(c, REGIONS["g_" + name], PPF)
        p.fill(FAR_FIELD, 1.0, 0.98, height=0.0)
        n = p.w / PPF
        p.paint(-0.13, n + 0.13, -0.13, Z_PLINTH, PLINTH, 0.97, 0.95)
        for i, (kind, s) in enumerate(GROUND[name]):
            u = s - WINDOW[0] / 2.0
            if kind == "win":
                window(p, u, SILL, VENTS[window_kind(i, 0)], False)
            else:
                p.paint(u, u + WINDOW[0], SILL, SILL + WINDOW[1], SASH, 1.0, 0.95)
                p.paint(u + 0.06, u + WINDOW[0] - 0.06, SILL + 0.06, SILL + WINDOW[1] - 0.06,
                        FAR_SLAT_ID, 0.98, 0.9)
    p = Pen(c, REGIONS["far_top"], PPF)
    p.fill(FAR_FIELD, 1.0, 0.98, height=0.0)
    p.paint(-0.13, 4.13, -0.13, BAND, FAR_BAND, 1.0, 1.0)
    p.paint(-0.13, 4.13, Z_TOP - cell(8) - COPING, Z_TOP - cell(8) + 0.13, METAL, 1.05, 1.0)


def far_tone(c):
    """Bricks toned on the far tiers' plain walls, as the near ones look once
    filtered to that density: one in six darker. Turned with the lying ones."""
    names = {n: n[1] == "_" and n[0] == "f" for n in REGIONS if n[:2] in ("f_", "g_")}
    for name, lying in names.items():
        x, y, w, h = REGIONS[name]
        sy, sx, Y, X = c.field(x - 2, x + w + 2, y - 2, y + h + 2)
        z, s = (X - x, Y - y) if lying else (Y - y, X - x)
        row = np.floor(z / (brickwork.COURSE * PPF)).astype(np.int64)
        i = np.floor(s / (brickwork.BRICK_L * PPF) + 0.5 * (row % 2)).astype(np.int64)
        tone = 0.95 + 0.10 * atlas.hash_unit(i, row, 23)
        tone = np.where(atlas.hash_unit(i, row, 24) < 0.17, tone * 0.84, tone)
        c.shade[sy, sx] *= np.where(c.mid[sy, sx] == FAR_FIELD, tone, 1.0)


def paint_patches(c):
    atlas.paint_patches(c, PATCHES, {
        "reveal": (BRICK, 0.86, 0.75), "s_reveal": (BRICK, 0.80, 0.70),
        "sill": (METAL, 1.12, 0.85), "blank": (BLANK, 1.0, 0.5), "coping": (METAL, 1.12, 1.0),
        "upstand": (FELT, 0.95, 0.85), "soffit": (SLABCOL, 0.70, 0.55),
        "floor": (SLABCOL, 0.74, 0.62), "inner": (SLAT, 0.72, 0.70), "rim": (SLAT, 1.16, 1.0),
        "ledge": (DARK, 1.0, 0.92), "cheek": (BACK, 0.92, 0.62),
        "plant_top": (METAL, 1.25, 1.0), "vent": (METAL, 1.5, 0.95), "cap": (METAL, 1.2, 1.0),
        "solar_back": (SOLARBAR, 0.75, 0.8)})


# ================================================================== checks
def check_regions():
    rects = dict(REGIONS)
    rects.update(PATCHES)
    rects["floor_slab"] = FLOOR.rect
    bad = atlas.region_problems(rects, ATLAS, bands_top=ROOF_Y0 + ROOF_H)
    if BAND_PX + 33 * 5 != ROWS or abs(ROWS / PPM - STOREY) > 1e-9:
        bad.append("the storey is not a whole number of courses")
    if bad:
        raise ValueError("atlas layout: " + "; ".join(bad))


def weather(c):
    """Where the weather goes; scripts/weathering.py says what it looks like.
    WALL repeats up the wall every storey, so it takes only noise."""
    w = weathering.Weather(c, clean=PANES + (SOLARCOL,), steel=(METAL, SLAT, FELT, PLANTCOL))
    w.grime()
    w.wash(BRICKS, amount=0.010)
    w.bloom(0, ATLAS, WALL_Y0, WALL_Y0 + ROWS, (BRICK, BRICK2), amount=0.07)
    w.plinth(0, ATLAS, PLINTH_Y0, PLINTH_Y0 + Z_PLINTH * PPM, (PLINTH,))
    w.fade((PLANTCOL,), amount=0.06)
    w.fade((OAK,), amount=0.10)
    x, y, rw, rh = REGIONS["slats"]
    w.runs(x - 2, x + rw + 2, y, y + rh - 3.0, (SLAT,), 0.16, fall=20.0)
    for name in VENTS:
        x, y, rw, rh = REGIONS[name]
        w.window(x, y, rw, rh, y + 2.9, y + rh, 3.5, (METAL,), (SASH,))
    x, y, rw, rh = REGIONS["entrance"]
    w.splash(x, x + rw, y, y + rh, (OAK, DOOR), amount=0.18, fall=0.15, specks=0.0)
    x, y, rw, rh = REGIONS["oak"]
    w.splash(x, x + rw, y, y + rh, (OAK,), amount=0.18, fall=0.15, specks=0.0)
    for name in ("plant", "plant_side"):
        x, y, rw, rh = REGIONS[name]
        w.runs(x - 2, x + rw + 2, y, y + rh - 3.0, (PLANTCOL,), 0.14, fall=30.0)
    DF.weather(w, FLOOR, FLOORCOL)
    return w


# ================================================================ resolving
def paint(ss=atlas.SS):
    """Paint once: ids, shade, AO and height. Colour comes later, per variant."""
    check_regions()
    c = atlas.Canvas(ATLAS, ss, PPM)
    paint_plinth(c)
    paint_wall(c)
    paint_roof(c)
    c.check_bands(BAND_IDS)
    paint_far(c)
    far_tone(c)
    for name, vent in VENTS.items():
        window(Pen(c, REGIONS[name]), 0.0, 0.0, vent)
    back(Pen(c, REGIONS["back"]), 0.0, 0.0, True)
    back(Pen(c, REGIONS["sback"]), 0.0, 0.0, False)
    paint_entrance(c)
    paint_fronts(c)
    paint_plant(c)
    DF.paint(c, FLOOR, FLOORCOL)
    paint_patches(c)

    # broad tone over everything; the wall band's own, so that it wraps
    n = 1.0 + 0.016 * atlas.noise(c, 3, 40.0) + 0.008 * atlas.noise(c, 4, 8.0)
    sl = c.sl(0, ATLAS, WALL_Y0 - PAD, WALL_Y0 + ROWS + PAD)
    n[sl] = 1.0 + 0.020 * atlas.noise(c, 5, 60.0, 5.0)[sl]
    c.shade *= n
    pores = atlas.noise(c, 9, 0.8)
    cast = np.isin(c.mid, (PLINTH, SLABCOL))
    c.shade[cast] *= 1.0 + 0.020 * pores[cast]
    DF.grain(c, FLOORCOL, pores)
    weather(c)
    atlas.pad_periodic(c, WALL_Y0, ROWS, PAD)
    c.pad()
    return c


def lut(variant):
    pal = VARIANTS[variant]
    t = np.zeros((256, 3), np.float32)
    for i, col in FIXED.items():
        t[i] = col
    t[BRICK], t[BRICK2], t[MORTAR] = pal["brick"], pal["brick2"], pal["mortar"]
    t[DARK], t[DMORTAR] = pal["dark"], pal["dmortar"]
    t[DARK2] = 0.90 * np.array(pal["dark"], np.float32)
    t[PLANTCOL] = pal["accent"]
    t[LOUVRE] = 0.62 * np.array(pal["accent"], np.float32)
    t[FAR_FIELD], t[FAR_BAND], t[FAR_SLAT_ID] = pal["brick"], pal["dark"], FIXED[SLAT]
    return t


SURFACE[FAR_SLAT_ID] = (0.62, 0.0)


def cut(x, y, w, h):
    return (slice(int(round(y)), int(round(y + h))), slice(int(round(x)), int(round(x + w))))


def colour(c, variant, grime):
    """The variant's albedo, its far tiers' brick and slats set to what the
    near ones average to in linear light."""
    t = lut(variant)
    x, y, w, h = REGIONS["slats"]
    sx, sy, w_far, _h = REGIONS["f_front"]
    fx, fy, fw, _h = REGIONS["front"]
    s1 = PPF * STOREY
    near = {FAR_FIELD: (0, WALL_Y0 + BAND_PX, ATLAS, ROWS - BAND_PX),
            FAR_BAND: (0, WALL_Y0, ATLAS, BAND_PX), FAR_SLAT_ID: (x, y + 2, w, h - 6)}
    far = {FAR_FIELD: (sx, sy + 1, w_far, 17), FAR_BAND: (sx + s1 + 1, sy + 1, 4, 220),
           FAR_SLAT_ID: (fx, fy + 16, fw, 24)}
    for _ in range(2):
        lin = atlas.srgb_to_linear(atlas.albedo(c, t, grime=grime))
        for i in near:
            want = lin[cut(*near[i])].mean((0, 1))
            have = lin[cut(*far[i])]
            if i == FAR_FIELD:              # past the bands, which cross it
                have = have[:, np.arange(have.shape[1]) % int(s1) > 8]
            have = have.mean((0, 1))
            t[i] = atlas.linear_to_srgb(atlas.srgb_to_linear(t[i]) * want / have)
    return atlas.albedo(c, t, grime=grime)


# Of the loggia's glass the last tier's painted front shows this share of what
# the near tiers' back wall has behind the rail, cheeks and slab.
LOGGIA_NIGHT = 0.45


def level_far(rgb):
    """Bring each far window to the light the near tiers' own region of its
    kind gives, so a switch keeps the night."""
    lin = atlas.srgb_to_linear(np.asarray(rgb, np.float32))

    def total(name):
        return float(lin[cut(*REGIONS[name])].sum()) / PPM ** 2

    def level(p, u0, u1, v0, v1, near):
        a, b, y0, y1 = p.rect(u0, u1, v0, v1)
        at = (slice(int(y0), int(np.ceil(y1))), slice(int(a), int(np.ceil(b))))
        have = float(lin[at].sum())
        if have > 0.0:
            lin[at] = np.minimum(lin[at] * near * PPF ** 2 / have, 1.0)
    w, h = WINDOW
    for name in ("front", "east", "west"):
        p = Pen(None, REGIONS["f_" + name], PPF, lying=True)
        for k in range(1, 8):
            z = cell(k) - cell(1)
            for i, s in enumerate(windows(name, k)):
                level(p, s - w / 2.0, s + w / 2.0, z + SLAB + SILL, z + SLAB + SILL + h,
                      total(window_kind(i, k)))
            if name == "west":
                level(p, LOGGIA[0], LOGGIA[1], z + SLAB + RAIL, z + STOREY,
                      LOGGIA_NIGHT * total("back"))
    for key, near, n in (("far_back", "back", NX), ("far_sback", "sback", NY)):
        p = Pen(None, REGIONS[key], PPF, lying=True)
        for k in range(7):
            z = STOREY * k + SLAB - DROP
            level(p, 0.0, n, z, z + BACK_H, total(near))
    for name in ("front", "rear", "east"):
        p = Pen(None, REGIONS["g_" + name], PPF)
        for i, (kind, s) in enumerate(GROUND[name]):
            if kind == "win":
                level(p, s - w / 2.0, s + w / 2.0, SILL, SILL + h, total(window_kind(i, 0)))
    return atlas.linear_to_srgb(lin)


def export(out_dir, ss=atlas.SS):
    os.makedirs(out_dir, exist_ok=True)
    c = paint(ss)
    cav = atlas.cavity(c, radius_px=1.5, depth_m=0.012)
    cav[np.isin(c.mid, BRICKS)] *= 0.5
    c.weather.dust(cav, (PLINTH, PLANTCOL), 0.10)
    rough = 0.04 * atlas.noise(c, 13, 20.0)
    path = os.path.join(out_dir, ASSET)
    written = [
        atlas.save(atlas.orm(c, SURFACE, rough, 0.5 * cav), path + "_orm.png"),
        atlas.save(atlas.normal_map(c, flat_ids=PANES), path + "_normal.png"),
        atlas.save(level_far(glazing.night_rooms(atlas.coverage(c, PANES) > 0,
                                                 atlas.emission(c, PANES), merge=2)),
                   path + "_emission.png")]
    glass = atlas.coverage(c, GLASS) >= 0.5
    for v in VARIANTS:
        rgb = glazing.rooms(glass, colour(c, v, 0.25 * cav), merge=2)
        written.append(atlas.save(rgb, "%s_albedo_%s.png" % (path, v)))
    return written


if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    if len(sys.argv) > 1 and sys.argv[1] == "export":
        for p in export(os.path.join(here, "export")):
            print(p)
    else:
        print(__doc__)
