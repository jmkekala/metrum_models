# SPDX-License-Identifier: GPL-3.0-or-later

"""Albedo, ORM, normal and emission atlas for kodintavaratalo_lasijulkisivu,
and the layout build.py maps into.

build.py imports the levels, openings and region rects from here, so the pixel
layout and the UVs cannot drift apart. Importing this module only defines those
constants; the painting runs when paint() is called and is rasterised by
scripts/atlas.py (numpy and scipy; Pillow to save).

    python3 facade_atlas.py export      # writes every map into ./export

Rows from the bottom:

    y    3 ..  451   WALL    cast plinth, sheet cassettes 1.6 m wide whose level
                             joints meet the windows' sills and heads, and the
                             parapet's flashing; V is height from the ground
    y  464 ..  677   the dock's shelter, two display windows, the entrance, the
                             canopy's fascia, the entrance's floor slab
    y  677 .. 1020   the tower's ribbed sheet (half its width), two gallery
                             windows, the canopy's soffit, the sign, the roof (a
                             quarter of the hall's at 10 px/m), the dock's
                             concrete, a side window, the exit door, roof plant
                             and flat patches

The WALL band spans the full width and tiles in U.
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

ASSET = "kodintavaratalo_lasijulkisivu"
ATLAS = 1024
PPM = 64.0
PAD = 2

# ------------------------------------------------------------ levels, metres
SILL, HEAD = 0.35, 3.35         # the display windows
G_SILL, G_HEAD = 4.80, 6.30     # the gallery's
Z_GALLERY = 3.90                # its floor
Z_TOP, Z_DECK = 7.00, 6.50      # the hall's parapet and roof
T_TOP, T_DECK = 8.80, 8.40      # the tower's
W_TOP, W_DECK = 5.00, 4.60      # the dock wing's
PARAPET = 0.30
FLASH = 0.20                    # the folded flashing at the top of every wall
MODULE = 4.80
CASSETTE = 1.60
COURSES = (SILL, 1.35, 2.35, HEAD, 4.075, G_SILL, 5.55, G_HEAD)     # level joints

# ------------------------------------------------------------------ openings
OPENINGS = {"disp_a": (4.00, HEAD - SILL), "disp_b": (4.00, HEAD - SILL),
            "gal_a": (4.00, G_HEAD - G_SILL), "gal_b": (4.00, G_HEAD - G_SILL),
            "entrance": (4.00, 3.00), "exit": (1.20, 2.25), "high": (2.40, 0.90)}
DEPTH = {"disp_a": 0.15, "disp_b": 0.15, "gal_a": 0.15, "gal_b": 0.15, "entrance": 0.32,
         "exit": 0.15, "high": 0.15}
LEAF = (2.00, 2.30)             # the sliding pair's clear opening
EXIT_LEAF = (1.00, 2.10)
DOCK_Z, DOCK_DOOR = 1.20, (2.60, 2.80)
SHELTER, SHELTER_Z = (3.40, 3.20), 1.05
TOWER_W = 4.80
TOWER_SPLIT = 3.50              # behind the canopy: the ribs start again here

SIGN_TEXT = "KODINTAVARATALO"
SIGN_W, SIGN_H = 10.70, 1.00
SIGN_CAP, SIGN_WEIGHT, SIGN_TRACK = 0.70, 0.115, 0.17
CANOPY_T, CANOPY_D = 0.25, 1.50


def m(v):
    """Metres -> pixels."""
    return v * PPM


# --------------------------------------------------------------- the layout
WALL_Y0, WALL_H = 3.0, Z_TOP * PPM                       # 448


def _at(x, y, kind):
    return (x, y, m(OPENINGS[kind][0]), m(OPENINGS[kind][1]))


ITEMS = {"disp_a": _at(230.0, 464.0, "disp_a"), "disp_b": _at(494.0, 464.0, "disp_b"),
         "entrance": _at(758.0, 464.0, "entrance"),
         "gal_a": _at(166.0, 686.0, "gal_a"), "gal_b": _at(430.0, 686.0, "gal_b"),
         "high": _at(582.0, 862.0, "high"), "exit": _at(860.0, 790.0, "exit")}
SHELTER_R = (4.0, 464.0, m(SHELTER[0]), m(SHELTER[1]))
FASCIA = (230.0, 662.0, m(MODULE), m(CANOPY_T))
TOWER = (4.0, 677.0, m(TOWER_W / 2.0), m(T_TOP - TOWER_SPLIT))
SOFFIT = (694.0, 686.0, m(MODULE), m(CANOPY_D))
SIGN = (166.0, 790.0, m(SIGN_W), m(SIGN_H))
ROOF_PPM = 10.0
ROOF = (184.0, 877.0, 14.10 * ROOF_PPM, 12.70 * ROOF_PPM)    # a quarter of the hall's deck
BASE = (344.0, 862.0, m(3.60), m(DOCK_Z))
UNIT = (2.40, 1.60, 1.10)       # an air unit
UNIT_PPM = 44.0
LOUVRE = (744.0, 862.0, UNIT[0] * UNIT_PPM, UNIT[2] * UNIT_PPM)
FAN_PPM = 28.0
FAN = (948.0, 790.0, UNIT[0] * FAN_PPM, UNIT[1] * FAN_PPM)
FLOORS = {"entrance": DF.Floor(545.0, 660.0, OPENINGS["entrance"][0], DEPTH["entrance"]),
          "exit": DF.Floor(944.0, 846.0, OPENINGS["exit"][0], DEPTH["exit"])}
# each patch 16 px on a pitch of 24, so a coarse mip still finds its own colour
PATCHES = {name: (348.0 + 24.0 * (i % 21), 950.0 + 24.0 * (i // 21), 16.0, 16.0)
           for i, name in enumerate((
               "blank", "sill", "frame", "cope", "upstand", "tupstand", "canopy_top",
               "canopy", "sign_side", "rubber", "concrete", "steel", "unit", "unit_top", "vent",
               "eframe", "lip"))}
# the tower's strong colour keeps off the greys, which it tints in a coarse mip
PATCHES["tcope"] = (948.0, 996.0, 16.0, 16.0)

# ---------------------------------------------------------- material ids
(ID_BLANK, ID_PLINTH, ID_WALL, ID_FLASH, ID_JOINT, ID_TOWER, ID_TFLASH, ID_FRAME, ID_GLASS,
 ID_FELT, ID_DARK, ID_SOFFIT, ID_LAMP, ID_STEEL, ID_LETTER, ID_DOOR, ID_FLOOR, ID_RUBBER,
 ID_MARK, ID_DDOOR, ID_CONC, ID_UNIT, ID_BLACK, ID_BACK, ID_PODIUM, ID_SOFA, ID_WHITE, ID_WOOD,
 ID_SHADE, ID_SCREEN, ID_DEEP, ID_CEIL) = range(32)
ROOM = (ID_BACK, ID_PODIUM, ID_SOFA, ID_WHITE, ID_WOOD, ID_SHADE, ID_SCREEN, ID_DEEP, ID_CEIL)
PANES = (ID_GLASS,) + ROOM                                  # the glass and what stands behind it
SURFACE = {
    ID_BLANK: (0.95, 0.0), ID_PLINTH: (0.90, 0.0), ID_WALL: (0.44, 0.0), ID_FLASH: (0.45, 0.0),
    ID_JOINT: (0.80, 0.0), ID_TOWER: (0.44, 0.0), ID_TFLASH: (0.45, 0.0), ID_FRAME: (0.40, 0.0),
    ID_FELT: (0.93, 0.0), ID_DARK: (0.45, 0.0), ID_SOFFIT: (0.50, 0.0), ID_LAMP: (0.30, 0.0),
    ID_STEEL: (0.42, 0.70), ID_LETTER: (0.38, 0.0), ID_DOOR: (0.46, 0.0), ID_FLOOR: DF.SURFACE,
    ID_RUBBER: (0.86, 0.0), ID_MARK: (0.60, 0.0), ID_DDOOR: (0.52, 0.0), ID_CONC: (0.88, 0.0),
    ID_UNIT: (0.50, 0.0), ID_BLACK: (0.90, 0.0),
}
SURFACE.update({i: (glazing.ROUGHNESS, 0.0) for i in PANES})

# -------------------------------------------------------------- palettes
VARIANTS = {
    "sand_terracotta": {"wall": (205, 196, 178), "tower": (158, 84, 58), "letter": (112, 52, 36)},
    "white_petrol": {"wall": (222, 222, 216), "tower": (38, 84, 92), "letter": (28, 64, 72)},
    "light_grey_ochre": {"wall": (160, 163, 163), "tower": (168, 126, 70), "letter": (54, 55, 57)},
}
DEFAULT_VARIANT = "sand_terracotta"
FIXED = {
    ID_BLANK: (60, 60, 60), ID_PLINTH: (134, 133, 128), ID_JOINT: (92, 90, 86),
    ID_FRAME: (116, 118, 120), ID_GLASS: glazing.BASE, ID_FELT: (84, 84, 84),
    ID_FLASH: (92, 94, 96), ID_DARK: (78, 80, 83), ID_SOFFIT: (212, 211, 205),
    ID_LAMP: (232, 230, 222), ID_STEEL: (146, 149, 150), ID_DOOR: (120, 122, 123),
    ID_FLOOR: DF.COLOUR, ID_RUBBER: (38, 38, 40), ID_MARK: (190, 190, 184),
    ID_DDOOR: (160, 162, 161), ID_CONC: (138, 137, 131), ID_UNIT: (172, 174, 172),
    ID_BLACK: (28, 28, 29),
    # the room by day: all of it dark, the goods a little lighter than the glass
    ID_BACK: (66, 63, 58), ID_PODIUM: (78, 74, 68), ID_SOFA: (98, 88, 76), ID_WHITE: (102, 103, 102),
    ID_WOOD: (92, 74, 57), ID_SHADE: (108, 103, 90), ID_SCREEN: (36, 39, 43), ID_DEEP: (44, 44, 45),
    ID_CEIL: (106, 104, 98),
}
LIT_FACTOR = (1.0, 0.93, 0.80)
# the room by night: a lit back wall, the goods dark before it, all neutral
EMIT = {ID_GLASS: (150, 150, 150), ID_BACK: (214, 214, 214), ID_PODIUM: (112, 112, 112),
        ID_SOFA: (62, 62, 62), ID_WHITE: (84, 84, 84), ID_WOOD: (54, 54, 54),
        ID_SHADE: (255, 255, 255), ID_SCREEN: (40, 40, 40), ID_DEEP: (36, 36, 36),
        ID_CEIL: (255, 255, 255),
        ID_LAMP: (255, 236, 194), ID_LETTER: (255, 226, 168)}


# ==================================================================== walls
def flashing(c, x0, x1, y1, mid, lengths=None):
    """A parapet's folded flashing under row *y1*, a drip along its foot."""
    a = y1 - m(FLASH)
    c.paint(x0, x1, a, y1 + 3, mid, 1.0, 1.0, height=0.042)
    c.mul(x0, x1, a - 1.6, a, 0.66, ao=0.72)
    for q in lengths or ():
        c.mul(q, q + 0.9, a, y1 + 3, 0.72, ao=0.8)


def paint_wall(c):
    """The plinth, then flat sheet cassettes on open joints 22 mm wide, each
    a hair off its neighbours in tone, their folded edges raised."""
    top, end = WALL_Y0 + m(SILL), WALL_Y0 + WALL_H + 3
    c.paint(0, ATLAS, WALL_Y0 - 3, top, ID_PLINTH, 1.0, 1.0, height=0.0)
    c.paint(0, ATLAS, top, end, ID_WALL, 1.0, 1.0, height=0.024)
    rows = [WALL_Y0 + m(z) for z in COURSES] + [end]
    w = m(CASSETTE)
    for i, (a, b) in enumerate(zip(rows, rows[1:])):
        for k in range(10):
            c.mul(k * w, (k + 1) * w, a, b, 0.965 + 0.07 * atlas.hash_unit(i, k, 71))
    for k in range(10):
        c.paint(k * w - 0.7, k * w + 0.7, top, end, ID_JOINT, 1.0, 0.6, height=0.0)
    c.paint(ATLAS - 0.7, ATLAS, top, end, ID_JOINT, 1.0, 0.6, height=0.0)
    for y in rows[1:-1]:
        c.paint(0, ATLAS, y - 0.7, y + 0.7, ID_JOINT, 1.0, 0.6, height=0.0)
    c.mul(0, ATLAS, top - 1.6, top, 0.70, ao=0.70)
    flashing(c, 0, ATLAS, WALL_Y0 + WALL_H, ID_FLASH, [k * 128.0 for k in range(8)])


def paint_tower(c):
    """Half the tower's face from its corner to its middle: a corner trim,
    then upright trapezoid ribs 0.2 m apart; its flashing in its own colour."""
    x, y, w, h = TOWER
    X0, X1, Y0, Y1 = x - PAD, x + w + PAD, y - PAD, y + h + PAD
    c.paint(X0, X1, Y0, Y1, ID_TOWER, 1.0, 1.0, height=0.0)
    sy, sx, _Y, X = c.field(X0, X1, Y0, Y1)
    d = np.abs(((X - x) % 12.8) - 6.4)                      # 0 on a rib's middle
    c.height[sy, sx] = 0.034 * np.clip((4.2 - d) / 1.8, 0.0, 1.0)
    c.shade[sy, sx] = np.where(d > 4.2, 0.86, 1.0)
    c.ao[sy, sx] = np.where(d > 4.2, 0.80, 1.0)
    c.paint(X0, x + m(0.14), Y0, Y1, ID_TOWER, 1.02, 1.0, height=0.036)
    c.mul(x + m(0.14), x + m(0.14) + 1.3, Y0, Y1, 0.72, ao=0.75)
    flashing(c, X0, X1, y + h, ID_TFLASH)


# ================================================================ openings
def pane(c, rect):
    x, y, w, h = rect
    c.paint(x, x + w, y, y + h, ID_GLASS, 1.0, 0.92, height=0.0)


class Room:
    """What stands behind one window, drawn in metres from its lower left."""

    def __init__(self, c, rect):
        self.c, (self.x, self.y, self.w, self.h) = c, rect

    def box(self, x0, x1, z0, z1, mid, shade=1.0):
        X = self.x
        self.c.paint(max(X, X + m(x0)), min(X + self.w, X + m(x1)), max(self.y, self.y + m(z0)),
                     min(self.y + self.h, self.y + m(z1)), mid, shade, 0.92)

    def soft(self, x0, x1, z0, z1, r, mid, shade=1.0):
        self.c.rounded_rect(self.x + m(x0), self.y + m(z0), m(x1 - x0), m(z1 - z0), m(r), mid, shade)

    def disc(self, cx, cz, r, mid, shade=1.0, inner=0.0):
        self.c.disc(self.x + m(cx), self.y + m(cz), m(r), mid, shade, inner=m(inner))

    def line(self, p, q, w, mid, shade=1.0):
        X, Y = self.x, self.y
        self.c.stroke((X + m(p[0]), Y + m(p[1])), (X + m(q[0]), Y + m(q[1])), m(w), mid, shade,
                      clip=(X, Y, self.w, self.h))

    def shade(self, cx, z0, z1, lo, hi, mid=ID_SHADE):
        """A lampshade: *lo* and *hi* its half widths at its foot and head."""
        x, a, b = self.x + m(cx), self.y + m(z0), self.y + m(z1)

        def test(X, Y):
            t = np.clip((Y - a) / (b - a), 0.0, 1.0)
            return (Y >= a) & (Y <= b) & (np.abs(X - x) <= m(lo + (hi - lo) * t))
        self.c.shape(x - m(max(lo, hi)), x + m(max(lo, hi)), a, b, test, mid, 1.0)

    def lights(self, z, xs, w=0.55):
        for q in xs:
            self.box(q - w / 2.0, q + w / 2.0, z, z + 0.035, ID_CEIL)


def mullions(c, rect, n, transom=None):
    """The glazing's aluminium over the room painted first: a frame round it
    and uprights between its *n* panes."""
    x, y, w, h = rect
    e = m(0.07)
    F = lambda *r: c.paint(*r, ID_FRAME, 1.0, 1.0, height=0.02)             # noqa: E731
    F(x - PAD, x + w + PAD, y - PAD, y + e)
    F(x - PAD, x + w + PAD, y + h - e, y + h + PAD)
    F(x - PAD, x + e, y - PAD, y + h + PAD)
    F(x + w - e, x + w + PAD, y - PAD, y + h + PAD)
    for k in range(1, n):
        F(x + k * w / n - m(0.035), x + k * w / n + m(0.035), y, y + h)
    if transom:
        F(x, x + w, y + m(transom) - m(0.03), y + m(transom) + m(0.03))


def paint_living(c):
    """A living room on a low podium: a long sofa before a lit wall, an arc
    lamp over it, an armchair, a tall bookcase, a pendant over a table."""
    r = ITEMS["disp_a"]
    pane(c, r)
    R = Room(c, r)
    R.box(0.0, 2.95, 0.55, 2.35, ID_BACK)
    R.lights(2.62, (0.70, 2.05, 3.35))
    R.box(0.0, 4.0, 0.0, 0.17, ID_PODIUM)
    # the bookcase at the right, open shelves with a few boxes
    R.box(3.02, 3.86, 0.17, 2.20, ID_WOOD)
    for k in range(5):
        z = 0.24 + 0.39 * k
        R.box(3.08, 3.80, z, z + 0.33, ID_DEEP)
        q = 3.12 + 0.30 * atlas.hash_unit(k, 3)
        R.box(q, q + 0.16 + 0.14 * atlas.hash_unit(k, 5), z, z + 0.14 + 0.12 * atlas.hash_unit(k, 7),
              ID_SOFA, 0.85)
    # the sofa: back, seat, arms, two cushions
    R.soft(0.34, 2.56, 0.42, 1.08, 0.10, ID_SOFA)
    R.box(0.50, 2.40, 0.30, 0.66, ID_SOFA, 1.08)
    R.soft(0.22, 0.52, 0.28, 0.84, 0.08, ID_SOFA, 1.10)
    R.soft(2.38, 2.68, 0.28, 0.84, 0.08, ID_SOFA, 1.10)
    R.box(1.44, 1.46, 0.32, 1.02, ID_DEEP)
    R.box(0.50, 2.40, 0.64, 0.665, ID_DEEP, 1.2)
    R.soft(0.62, 1.00, 0.68, 1.02, 0.06, ID_WOOD, 1.05)
    R.soft(1.92, 2.28, 0.68, 1.02, 0.06, ID_WHITE, 0.90)
    for q in (0.34, 2.52):
        R.box(q, q + 0.06, 0.17, 0.30, ID_DEEP)
    # the arc lamp: from the floor behind the sofa up and over
    for p, q in (((0.13, 0.17), (0.13, 1.55)), ((0.13, 1.55), (0.28, 1.95)), ((0.28, 1.95), (0.62, 2.18)),
                 ((0.62, 2.18), (0.98, 2.10))):
        R.line(p, q, 0.045, ID_DEEP, 0.9)
    R.shade(1.02, 1.78, 2.08, 0.26, 0.12)
    R.shade(2.05, 1.92, 2.20, 0.24, 0.20)
    R.line((2.05, 2.20), (2.05, 3.0), 0.03, ID_DEEP, 0.9)
    mullions(c, r, 3)


def paint_white(c):
    """White goods: tall refrigerators in a row, washing machines with their
    round doors, screens on the wall over them."""
    r = ITEMS["disp_b"]
    pane(c, r)
    R = Room(c, r)
    R.box(1.72, 4.0, 1.12, 2.42, ID_BACK)
    R.box(0.0, 1.72, 2.12, 2.42, ID_BACK)
    R.lights(2.62, (0.55, 1.95, 3.30))
    R.box(0.0, 4.0, 0.0, 0.17, ID_PODIUM)
    for k, (a, w, h) in enumerate(((0.12, 0.60, 1.86), (0.74, 0.60, 1.86), (1.36, 0.30, 0.0))):
        if not h:
            continue
        R.box(a, a + w, 0.17, 0.17 + h, ID_WHITE, 1.0 - 0.10 * k)
        R.box(a, a + w, 0.86, 0.885, ID_DEEP)
        R.box(a + 0.05, a + 0.085, 0.98, 1.50, ID_DEEP)
        R.box(a + 0.05, a + 0.085, 0.50, 0.78, ID_DEEP)
        R.box(a + w, a + w + 0.02, 0.17, 0.17 + h, ID_DEEP)
    for k in range(3):                                      # the washers
        a = 1.84 + 0.68 * k
        R.box(a, a + 0.62, 0.17, 1.03, ID_WHITE, (0.96, 1.0, 0.93)[k])
        R.box(a + 0.62, a + 0.645, 0.17, 1.03, ID_DEEP)
        R.disc(a + 0.31, 0.54, 0.215, ID_DEEP)
        R.disc(a + 0.31, 0.54, 0.155, ID_SCREEN, 1.15)
        R.box(a + 0.04, a + 0.58, 0.88, 0.895, ID_DEEP)
        R.box(a + 0.36, a + 0.55, 0.92, 0.985, ID_SCREEN)
    for a, w, z in ((1.86, 1.22, 1.38), (3.18, 0.72, 1.50)):    # the screens
        h = w * 0.57
        R.box(a, a + w, z, z + h, ID_DEEP, 0.9)
        R.box(a + 0.03, a + w - 0.03, z + 0.03, z + h - 0.03, ID_SCREEN)
    mullions(c, r, 3)


def paint_gallery(c):
    """The gallery's two pictures, their floor 0.9 m under the sill: lamps
    hanging in rows over the tops of cupboards; then wardrobes, a round
    mirror and a floor lamp."""
    r = ITEMS["gal_a"]
    pane(c, r)
    R = Room(c, r)
    R.box(0.0, 4.0, 0.22, 1.02, ID_BACK)
    R.lights(1.27, (0.75, 2.10, 3.30))
    R.box(0.18, 1.12, 0.0, 0.42, ID_WOOD)
    R.box(2.52, 3.85, 0.0, 0.30, ID_WOOD, 0.9)
    for k, (q, z, lo, hi, h) in enumerate(((0.45, 0.80, 0.20, 0.06, 0.20), (1.02, 0.66, 0.13, 0.13, 0.22),
                                           (1.62, 0.52, 0.27, 0.10, 0.22), (2.28, 0.76, 0.15, 0.15, 0.16),
                                           (2.92, 0.58, 0.22, 0.05, 0.26), (3.52, 0.78, 0.17, 0.10, 0.18))):
        R.line((q, z + h), (q, 1.5), 0.025, ID_DEEP, 0.9)
        R.shade(q, z, z + h, lo, hi)
        R.box(q - lo - 0.01, q + lo + 0.01, z - 0.025, z + 0.005, ID_DEEP)
    mullions(c, r, 3)
    r = ITEMS["gal_b"]
    pane(c, r)
    R = Room(c, r)
    R.box(1.30, 4.0, 0.12, 1.06, ID_BACK)
    R.lights(1.27, (0.60, 1.80, 3.10))
    R.box(0.12, 1.36, 0.0, 1.12, ID_WOOD)                   # a wardrobe, three doors
    for q in (0.53, 0.94):
        R.box(q, q + 0.02, 0.0, 1.10, ID_DEEP)
    R.box(0.94, 1.34, 0.04, 1.06, ID_WHITE, 0.80)
    R.disc(1.98, 0.56, 0.31, ID_DEEP)
    R.disc(1.98, 0.56, 0.265, ID_WHITE, 0.85)
    R.box(2.52, 3.08, 0.0, 0.62, ID_WOOD, 0.92)             # a high chest, a lamp on it
    R.box(2.52, 3.08, 0.30, 0.32, ID_DEEP)
    R.box(2.79, 2.81, 0.62, 0.76, ID_DEEP)
    R.shade(2.80, 0.76, 0.96, 0.15, 0.09)
    R.line((3.50, 0.0), (3.50, 0.72), 0.035, ID_DEEP, 0.9)
    R.shade(3.50, 0.70, 1.00, 0.23, 0.14)
    mullions(c, r, 3)


def paint_high(c):
    """A high window to the hall behind: its lights and the tops of racks."""
    r = ITEMS["high"]
    pane(c, r)
    R = Room(c, r)
    R.box(0.0, 2.4, 0.18, 0.52, ID_BACK)
    R.lights(0.64, (0.55, 1.75), 0.8)
    R.box(0.25, 1.02, 0.0, 0.30, ID_WOOD)
    R.box(1.40, 2.20, 0.0, 0.22, ID_WHITE, 0.8)
    mullions(c, r, 2)


def paint_entrance(c):
    """A sliding pair between two side lights, the drive's housing drawn as a
    deep transom over it, three lights above."""
    r = ITEMS["entrance"]
    x, y, w, h = r
    pane(c, r)
    R = Room(c, r)
    R.box(0.0, 4.0, 0.80, 2.12, ID_BACK)
    R.lights(2.74, (0.65, 2.0, 3.35), 0.7)
    R.box(0.10, 0.82, 0.10, 1.62, ID_WOOD)                  # shelving in the left light
    for k in range(4):
        R.box(0.15, 0.77, 0.16 + 0.37 * k, 0.45 + 0.37 * k, ID_DEEP)
        R.box(0.20, 0.42 + 0.25 * atlas.hash_unit(k, 13), 0.16 + 0.37 * k, 0.34 + 0.37 * k, ID_SOFA, 0.9)
    R.box(3.26, 3.88, 0.10, 0.74, ID_SOFA)                  # an armchair in the right one
    R.soft(3.18, 3.92, 0.42, 1.12, 0.08, ID_SOFA, 0.94)
    R.line((3.12, 0.1), (3.12, 1.62), 0.035, ID_DEEP)
    R.shade(3.14, 1.56, 1.88, 0.16, 0.10)
    R.box(1.30, 1.78, 0.10, 1.00, ID_WOOD, 0.95)            # the desk far down the aisle
    R.box(2.24, 2.66, 0.30, 1.74, ID_WHITE, 0.72)
    F = lambda x0, x1, z0, z1, s=1.0, dh=0.02: c.paint(                     # noqa: E731
        x + m(x0) - (PAD if x0 <= 0 else 0), x + m(x1) + (PAD if x1 >= 4.0 else 0),
        y + m(z0) - (PAD if z0 <= 0 else 0), y + m(z1) + (PAD if z1 >= 3.0 else 0),
        ID_FRAME, s, 1.0, height=dh)
    a, b, t = 2.0 - LEAF[0] / 2.0, 2.0 + LEAF[0] / 2.0, LEAF[1]
    for p in (0.0, 3.93):
        F(p, p + 0.07, 0.0, 3.0)
    F(0.0, 4.0, 2.93, 3.0)
    F(0.0, a, 0.0, 0.12)
    F(b, 4.0, 0.0, 0.12)
    for p in (a - 0.07, b):
        F(p, p + 0.07, 0.0, 3.0)
    for p, q in ((a, 2.0), (2.0, b)):                       # the leaves
        F(p, q, 0.0, 0.12, 1.08)
        F(p, q, t - 0.07, t, 1.08)
        F(p, p + 0.055, 0.0, t, 1.08)
        F(q - 0.055, q, 0.0, t, 1.08)
    F(0.0, 4.0, t, t + 0.20, 1.05, 0.035)                   # the transom and drive
    c.mul(x, x + w, y + m(t) - 1.1, y + m(t), 0.6, ao=0.7)
    for q in (a, 2.0, b):
        c.mul(x + m(q) - 0.6, x + m(q) + 0.6, y, y + m(t), 0.55, ao=0.7)
    for p, q in ((a, 2.0), (2.0, b)):                       # the dots at eye height
        for k in range(4):
            e = x + m(p + (k + 0.5) * (q - p) / 4.0)
            c.paint(e - 1.4, e + 1.4, y + m(1.45), y + m(1.45) + 2.6, ID_CEIL, 1.0, 0.92)


def paint_exit(c):
    """A flat steel leaf in its frame, a closer and a kick plate."""
    x, y, w, h = ITEMS["exit"]
    c.paint(x - PAD, x + w + PAD, y - PAD, y + h + PAD, ID_FRAME, 0.90, 1.0, height=0.0)
    a = x + (w - m(EXIT_LEAF[0])) / 2.0
    b, top = a + m(EXIT_LEAF[0]), y + m(EXIT_LEAF[1])
    c.paint(a, b, y - PAD, top, ID_DOOR, 1.0, 1.0, height=0.012)
    for p in (a, b):
        c.mul(p - 0.5, p + 0.5, y - PAD, top, 0.55, ao=0.7)
    c.mul(a, b, top - 0.4, top + 0.8, 0.55, ao=0.7)
    c.paint(a + 3, b - 3, y + 1.5, y + m(0.28), ID_STEEL, 0.9, 0.95, height=0.016)
    c.paint(b - m(0.17), b - m(0.05), y + m(1.02), y + m(1.06), ID_STEEL, 1.0, height=0.045)
    c.paint(a + m(0.10), a + m(0.45), top - m(0.12), top - m(0.04), ID_STEEL, 0.9, height=0.04)


# ==================================================================== dock
def paint_shelter(c):
    """The dock's front: black pads with a pale edge and a guide mark each
    side, a pale sectional door with two lights between them."""
    x, y, w, h = SHELTER_R
    c.paint(x - PAD, x + w + PAD, y - PAD, y + h + PAD, ID_RUBBER, 1.0, 0.95, height=0.0)
    for r in ((x - PAD, x + 3.2, y - PAD, y + h + PAD), (x + w - 3.2, x + w + PAD, y - PAD, y + h + PAD),
              (x - PAD, x + w + PAD, y + h - 3.0, y + h + PAD)):
        c.paint(*r, ID_MARK, 0.92, 0.95, height=0.006)
    s0, s1 = x + (w - m(DOCK_DOOR[0])) / 2.0, x + (w + m(DOCK_DOOR[0])) / 2.0
    y0 = y + m(DOCK_Z - SHELTER_Z)
    top = y0 + m(DOCK_DOOR[1])
    for q, d in ((x + 13.0, 1.0), (x + w - 13.0, -1.0)):
        for k in (-1.0, 1.0):
            c.stroke((q - 3.5 * d, y + 60 + 8 * k), (q + 3.5 * d, y + 60), 4.0, ID_MARK, 1.0, 0.95)
    c.paint(s0 - 1, s1 + 1, y - PAD, y0, ID_BLACK, 1.0, 0.6)
    sec = (top - y0) / 5.0
    for i in range(5):
        a, b = y0 + i * sec, y0 + (i + 1) * sec
        c.paint(s0, s1, a, b, ID_DDOOR, 1.0 + 0.05 * (atlas.hash_unit(9, i) - 0.5), 0.98, height=0.0)
        c.mul(s0, s1, a + sec / 2 - 0.5, a + sec / 2 + 0.5, 0.90)
        if i:
            c.paint(s0, s1, a - 0.6, a + 0.6, ID_DDOOR, 0.58, 0.66, height=-0.008)
    c.paint(s0, s1, y0 - 1, y0 + 2.4, ID_RUBBER, 1.0, 0.85, height=0.0)
    for q in (s0 + 42.0, s1 - 42.0):
        lo, hi = y0 + 2 * sec + 9, y0 + 3 * sec - 9
        c.rounded_rect(q - 20, lo - 2, 40, hi - lo + 4, 2, ID_FRAME, 1.0, 0.95, height=0.012)
        c.rounded_rect(q - 18, lo, 36, hi - lo, 1.2, ID_GLASS, 1.0, 0.92, height=0.0)
    c.mul(s0, s0 + 3, y0, top, 0.80, ao=0.72)
    c.mul(s1 - 3, s1, y0, top, 0.80, ao=0.72)
    c.mul(s0, s1, top - 5, top, 0.78, ao=0.70)


def paint_base(c):
    """The wing's cast concrete up to the dock's floor, in 1.2 m boards."""
    x, y, w, h = BASE
    c.paint(x - PAD, x + w + PAD, y - PAD, y + h + PAD, ID_CONC, 1.0, 1.0, height=0.0)
    for k in range(1, 3):
        c.mul(x + k * w / 3.0 - 0.5, x + k * w / 3.0 + 0.5, y, y + h, 0.86, ao=0.9)
    c.paint(x - PAD, x + w + PAD, y + h - 4, y + h + PAD, ID_STEEL, 0.85, 1.0, height=0.008)
    c.mul(x - PAD, x + w + PAD, y + h - 5.2, y + h - 4, 0.75, ao=0.8)


# =================================================================== canopy
def paint_canopy(c):
    """One 4.8 m bay of the canopy: its fascia with a drip and a joint, and
    its soffit of pressed strips with three square lights."""
    x, y, w, h = FASCIA
    c.paint(x - PAD, x + w + PAD, y - PAD, y + h + PAD, ID_DARK, 1.0, 1.0, height=0.0)
    c.paint(x - PAD, x + w + PAD, y - PAD, y + 3.0, ID_DARK, 1.12, 1.0, height=0.01)
    c.mul(x - PAD, x + w + PAD, y + 3.0, y + 4.2, 0.65, ao=0.75)
    for q in (x + w / 2.0,):
        c.mul(q - 0.5, q + 0.5, y, y + h, 0.7, ao=0.8)
    x, y, w, h = SOFFIT
    c.paint(x - PAD, x + w + PAD, y - PAD, y + h + PAD, ID_SOFFIT, 1.0, 0.92, height=0.0)
    for k in range(1, 8):
        c.mul(x - PAD, x + w + PAD, y + k * 12.0 - 0.5, y + k * 12.0 + 0.5, 0.80, ao=0.85)
        c.lift(x - PAD, x + w + PAD, y + k * 12.0 - 0.5, y + k * 12.0 + 0.5, -0.006)
    c.paint(x - PAD, x + w + PAD, y - PAD, y + m(0.10), ID_DARK, 1.0, 0.95, height=0.004)
    for k in range(3):
        cx, cy, s = x + (k + 0.5) * w / 3.0, y + m(0.55), m(0.17)
        c.paint(cx - s - 1.2, cx + s + 1.2, cy - s - 1.2, cy + s + 1.2, ID_DARK, 1.2, 0.9)
        c.paint(cx - s, cx + s, cy - s, cy + s, ID_LAMP, 1.0, 1.0, height=0.0)


def paint_sign(c):
    """KODINTAVARATALO in dark letters on a board of the wall's own sheet."""
    x, y, w, h = SIGN
    c.paint(x - PAD, x + w + PAD, y - PAD, y + h + PAD, ID_WALL, 1.03, 1.0, height=0.0)
    for k in range(1, 5):
        c.mul(x + k * w / 5.0 - 0.5, x + k * w / 5.0 + 0.5, y - PAD, y + h + PAD, 0.86, ao=0.9)
    cap, wt = m(SIGN_CAP), m(SIGN_WEIGHT)
    wide = lettering.text_width(SIGN_TEXT, cap, SIGN_TRACK, wt)
    if wide + wt > w - 12:
        raise ValueError("the sign is %.0f px wide on a %.0f px board" % (wide + wt, w))
    lettering.centred_text(c, SIGN_TEXT, (x + 0.7, y - 1.2, w, h), cap, wt + 1.4, None,
                           SIGN_TRACK - 1.4 / cap, shade=0.80, ao=0.72)
    lettering.centred_text(c, SIGN_TEXT, SIGN, cap, wt, ID_LETTER, SIGN_TRACK, shade=1.0, ao=1.0,
                           height=0.05)


# ===================================================================== roof
def paint_roof(c):
    """A quarter of the hall's felt, from its corner to its middle: 1 m sheets,
    torched laps, a drain, dirt drawn round it."""
    x, y, w, h = ROOF
    q = ROOF_PPM
    X0, X1, Y0, Y1 = x - PAD, x + w + PAD, y - PAD, y + h + PAD
    c.paint(X0, X1, Y0, Y1, ID_FELT, 1.0, 1.0, height=0.0)
    sy, sx, Y, X = c.field(X0, X1, Y0, Y1)
    u, v = (X - x) / q, (Y - y) / q
    row = np.floor(v / 1.06).astype(np.int64)
    roll = np.floor((u + 2.7 * (row % 3)) / 7.0).astype(np.int64)
    lap = ((v - 1.06 * row) < 0.11) | (((u + 2.7 * (row % 3)) % 7.0) < 0.11)
    c.shade[sy, sx] = (0.92 + 0.13 * atlas.hash_unit(row, roll, 23)) * np.where(lap, 0.78, 1.0)
    c.height[sy, sx] = np.where(lap, 0.004, 0.0)
    cx, cy = x + 7.4 * q, y + 6.4 * q
    d = np.hypot(X - cx, Y - cy) / q
    c.shade[sy, sx] *= 1.0 - 0.18 * np.exp(-(d / 2.0) ** 2)
    c.disc(cx, cy, 0.30 * q, ID_BLACK, 1.3, 0.7)
    edge = np.minimum(X - x, Y - y) / q                     # the upstands are at two sides
    c.shade[sy, sx] *= 1.0 - 0.20 * np.exp(-np.clip(edge, 0.0, None) / 0.30)
    c.ao[sy, sx] *= 1.0 - 0.28 * np.exp(-np.clip(edge, 0.0, None) / 0.25)


def paint_plant(c):
    """An air unit's long side, louvres in two bays and a panel, and its top
    with two fans."""
    x, y, w, h = LOUVRE
    c.paint(x - PAD, x + w + PAD, y - PAD, y + h + PAD, ID_UNIT, 1.0, 1.0, height=0.0)
    for a, b in ((0.04, 0.36), (0.40, 0.72)):
        x0, x1 = x + a * w, x + b * w
        c.paint(x0, x1, y + 5, y + h - 5, ID_UNIT, 0.40, 0.6, height=-0.01)
        for k in range(8):
            q = y + 5 + (k + 0.25) * (h - 10) / 8.0
            c.paint(x0, x1, q, q + 2.6, ID_UNIT, 0.86, 0.85, height=0.012)
    c.mul(x + 0.76 * w - 0.5, x + 0.76 * w + 0.5, y, y + h, 0.6, ao=0.8)
    c.paint(x + 0.92 * w, x + 0.94 * w, y + 0.4 * h, y + 0.6 * h, ID_DARK, 1.0, 0.9)
    x, y, w, h = FAN
    c.paint(x - PAD, x + w + PAD, y - PAD, y + h + PAD, ID_UNIT, 0.95, 1.0, height=0.0)
    for k in (0.27, 0.73):
        c.disc(x + k * w, y + h / 2.0, 0.33 * h, ID_DARK, 1.0, 0.9)
        c.disc(x + k * w, y + h / 2.0, 0.28 * h, ID_BLACK, 1.1, 0.6)
        c.disc(x + k * w, y + h / 2.0, 0.09 * h, ID_UNIT, 0.9, 0.9)


def paint_fittings(c):
    atlas.paint_patches(c, PATCHES, {
        "blank": (ID_BLANK, 1.0, 0.5), "sill": (ID_FRAME, 1.02, 0.9), "frame": (ID_FRAME, 0.90, 0.8),
        "eframe": (ID_FRAME, 0.90, 0.85), "cope": (ID_FLASH, 1.05, 1.0),
        "upstand": (ID_FELT, 0.90, 0.8), "tcope": (ID_TFLASH, 1.0, 1.0),
        "tupstand": (ID_FELT, 0.90, 0.8), "canopy_top": (ID_FELT, 1.0, 1.0),
        "canopy": (ID_DARK, 1.0, 1.0), "sign_side": (ID_WALL, 0.90, 0.9),
        "rubber": (ID_RUBBER, 1.0, 0.9), "concrete": (ID_CONC, 1.0, 0.95),
        "steel": (ID_STEEL, 1.0, 1.0), "unit": (ID_UNIT, 0.96, 0.95),
        "unit_top": (ID_UNIT, 0.95, 1.0), "vent": (ID_STEEL, 0.80, 0.9), "lip": (ID_STEEL, 0.75, 0.9)},
        bleed=4)


# ================================================================== checks
def check_regions():
    rects = dict(PATCHES)
    rects.update(ITEMS)
    rects.update({"floor_" + k: f.rect for k, f in FLOORS.items()})
    rects.update(shelter=SHELTER_R, fascia=FASCIA, tower=TOWER, soffit=SOFFIT, sign=SIGN, roof=ROOF,
                 base=BASE, louvre=LOUVRE, fan=FAN)
    bad = atlas.region_problems(rects, ATLAS, bands_top=WALL_Y0 + WALL_H)
    if bad:
        raise ValueError("atlas layout: " + "; ".join(bad))


def weather(c):
    """Where the weather goes; scripts/weathering.py says what it looks like.
    WALL's V is height from the ground on the hall; the wing samples it from
    2 m up, clear of the splash."""
    w = weathering.Weather(
        c, clean=PANES + (ID_LETTER, ID_LAMP),
        steel=(ID_WALL, ID_TOWER, ID_TFLASH, ID_FLASH, ID_FRAME, ID_STEEL, ID_DARK, ID_FELT,
               ID_DOOR, ID_SOFFIT, ID_UNIT, ID_DDOOR))
    w.grime()
    w.fade((ID_WALL, ID_DOOR), amount=0.035)
    w.fade((ID_TOWER, ID_TFLASH), amount=0.06)
    top = WALL_Y0 + m(SILL)
    w.plinth(0, ATLAS, WALL_Y0, top, (ID_PLINTH,))
    w.splash(0, ATLAS, top, WALL_Y0 + m(1.3), (ID_WALL,), amount=0.14, specks=0.10)
    edge = WALL_Y0 + WALL_H - m(FLASH)
    w.runs(0, ATLAS, edge - m(1.4), edge, (ID_WALL,), 0.13, fall=30.0, lo=0.4, hi=1.6)
    x, y, rw, rh = TOWER
    w.runs(x - PAD, x + rw + PAD, y + rh - m(1.6), y + rh - m(FLASH), (ID_TOWER,), 0.14, fall=34.0)
    x, y, rw, rh = ROOF
    w.add("D", x - 3, x + rw + 3, y - 3, y + rh + 3,
          lambda Y, X, nz: 0.18 * nz("blotch") * nz("big"), (ID_FELT,))
    w.add("G", x, x + rw, y, y + rh, lambda Y, X, nz: 0.12 * atlas.smoothstep(
        0.6, 1.0, nz("big")), (ID_FELT,))
    x, y, rw, rh = BASE
    w.plinth(x - PAD, x + rw + PAD, y, y + rh - 4, (ID_CONC,))
    x, y, rw, rh = SHELTER_R
    w.splash(x, x + rw, y + m(0.15), y + m(1.2), (ID_DDOOR, ID_RUBBER), amount=0.22, fall=0.25)
    x, y, rw, rh = ITEMS["exit"]
    w.door(x, x + rw, y, y + rh, (ID_DOOR,), handle=(x + rw - m(0.22), y + m(1.04)))
    x, y, rw, rh = LOUVRE
    w.runs(x, x + rw, y, y + rh, (ID_UNIT,), 0.20, fall=26.0)
    for f in FLOORS.values():
        DF.weather(w, f, ID_FLOOR)
    return w


# ================================================================ resolving
def paint(ss=atlas.SS):
    """Paint once: ids, shade, AO and height. Colour comes later, per variant."""
    check_regions()
    c = atlas.Canvas(ATLAS, ss, PPM)
    paint_wall(c)
    c.check_bands({"WALL": ((0, 454), {ID_PLINTH, ID_WALL, ID_JOINT, ID_FLASH})})
    for fn in (paint_tower, paint_living, paint_white, paint_gallery, paint_high, paint_entrance,
               paint_exit, paint_shelter, paint_base, paint_canopy, paint_sign, paint_roof,
               paint_plant, paint_fittings):
        fn(c)
    for f in FLOORS.values():
        DF.paint(c, f, ID_FLOOR)
    free = ~np.isin(c.mid, PANES)
    wear = 1.0 + 0.018 * atlas.noise(c, 3, 40.0) + 0.008 * atlas.noise(c, 4, 8.0)
    c.shade[free] *= wear[free]
    pores = atlas.noise(c, 9, 0.8)
    mineral = np.isin(c.mid, (ID_PLINTH, ID_CONC, ID_FELT))
    c.shade[mineral] *= 1.0 + 0.03 * pores[mineral]
    c.height[mineral] += 0.0003 * pores[mineral]
    DF.grain(c, ID_FLOOR, pores)
    weather(c)
    c.pad()
    return c


def lut(variant):
    pal = VARIANTS[variant]
    t = np.zeros((256, 3), np.float32)
    for i, col in FIXED.items():
        t[i] = col
    t[ID_WALL], t[ID_LETTER] = pal["wall"], pal["letter"]
    t[ID_TOWER] = pal["tower"]
    t[ID_TFLASH] = [0.80 * v for v in pal["tower"]]
    return t


def export(out_dir, ss=atlas.SS):
    os.makedirs(out_dir, exist_ok=True)
    c = paint(ss)
    cav = atlas.cavity(c, radius_px=1.5, depth_m=0.012)
    c.weather.dust(cav, (ID_FELT, ID_WALL, ID_JOINT), amount=0.10)
    rough = 0.04 * atlas.noise(c, 13, 20.0)
    rough[np.isin(c.mid, PANES)] *= 0.25           # glass keeps to its 0.05-0.12
    path = os.path.join(out_dir, ASSET)
    cover, room = atlas.coverage(c, PANES), atlas.coverage(c, ROOM)
    written = [
        atlas.save(atlas.orm(c, SURFACE, rough, 0.5 * cav), path + "_orm.png"),
        atlas.save(atlas.normal_map(c, flat_ids=PANES), path + "_normal.png"),
        atlas.save(glazing.night_rooms(cover > 0, atlas.emission_colours(c, EMIT)),
                   path + "_emission.png")]
    # the room's own shade behind every pane, then what stands in it
    part = np.where(cover > 0, room / np.maximum(cover, 1e-6), 0.0)[..., None]
    for v in VARIANTS:
        flat = atlas.albedo(c, lut(v), grime=0.25 * cav)
        rgb = glazing.rooms(cover >= 0.5, flat.copy())
        rgb = rgb + (flat - rgb) * part
        written.append(atlas.save(rgb, "%s_albedo_%s.png" % (path, v)))
        print("%s: panes sRGB mean %.1f, their brightest percentile %.0f" % (
            v, rgb[cover >= 0.999].mean(), np.percentile(rgb[cover >= 0.999], 99)))
    return written


if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    if len(sys.argv) > 1 and sys.argv[1] == "export":
        for p in export(os.path.join(here, "export")):
            print(p)
    else:
        print(__doc__)
