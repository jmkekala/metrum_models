# SPDX-License-Identifier: GPL-3.0-or-later

"""Albedo, ORM, normal and emission atlas for toimistotorni_pilari_sokkeli,
and the layout build.py maps into.

build.py imports the levels, openings and region rects from here, so the pixel
layout and the UVs cannot drift apart. Importing this module only defines those
constants; the painting runs when paint() is called and is rasterised by
scripts/atlas.py (numpy and scipy; Pillow to save).

    python3 facade_atlas.py export      # writes every map into ./export

A trim sheet, rows from the bottom:

    y   12 ..  247   TOWER   one storey of two bays, periodic in U and V: six
                             lights a bay between spandrels, a pier on each axis
    y  276 ..  298   PIER    a tower pier lying down, its whole height along U
    y  318 ..  560   the base's ground storey: a wall bay, a lobby bay
    y  570 ..  726   the base's second storey, its fascia, the service door
    y  736 .. 1020   entrance, plant floor and sign, soffit, roofs, floor slabs,
                     the last tier's base bays, flat patches

Two bays of 7.20 m span the sheet, so the facade is at 71.1 texels a metre.
The last tier's base bays are not painted: far_bays() resamples them from the
near regions of every finished map, so a switch keeps colour and light.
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

ASSET = "toimistotorni_pilari_sokkeli"
ATLAS = 1024

# ----------------------------------------------------------------- the grid
BAY = 7.20
PPM = ATLAS / (2 * BAY)         # 71.1: two bays to the sheet
PIER, OUT = 0.60, 0.30          # a pier's width; how far it stands out of the wall
FIELD = BAY - PIER              # six lights of 1.10 between two piers
LIGHTS, LIGHT = 6, 1.10
BASE = (18.00, 10.80)           # the walls' half sizes: 5 x 3 bays
TOWER = (14.40, 7.20)           # 4 x 2 bays, 3.60 in on every side

# ------------------------------------------------------------ levels, metres
GROUND, STOREY = 4.50, 3.30
FLOORS = (0.0,) + tuple(round(GROUND + STOREY * k, 3) for k in range(9))    # ten storeys
Z_SOFFIT = 3.40                 # the ground storey's head: a fascia over it
Z_SILL2, Z_HEAD2 = 5.00, 7.20   # the second storey's windows
Z_BASE, Z_GRAVEL = 8.50, 7.95   # the base's parapet and roof
Z_DECK, Z_TOP, Z_PLANT = 34.20, 35.10, 38.40
SILL, HEAD = 0.90, 2.40         # a tower window over its floor
G_SILL, G_HEAD = 1.00, 3.00     # a ground-storey one
STONE = 0.40                    # the stone base's height
SETBACK = 1.50                  # the street front's glass behind the wall line
CANOPY = (1.80, 0.30)           # how far past the piers, how thick
PLANT = (14.40, 7.20)

# ------------------------------------------------------------------- doors
ENTRANCE_W = 3.60
LEAF = (2.00, 2.30)             # the pair's clear opening
TRANSOM = 3.20
SERVICE = (1.20, 2.25)          # the opening, and the leaf in it
SERVICE_LEAF = (1.00, 2.10)
SERVICE_S = 5.40                # its centre along its bay
SERVICE_D = 0.15

SIGN_TEXT, SIGN_CAP, SIGN_WEIGHT, SIGN_TRACK = "VAKUUTUS", 1.50, 0.20, 0.24
SIGN_Z = 2.25                   # the letters' foot over the deck

# --------------------------------------------------------------- atlas layout
TOWER_Y0, ROWS, PAD = 12, 235, 12
PPV = ROWS / STOREY
PIER_Z = (Z_GRAVEL, Z_TOP)
PIER_Q = 37.0                   # a tower pier, texels a metre
PQ, FQ, SQ, CQ = 32.0, 56.0, 34.0, 60.0     # plant floor, fascia, service bay, column
FAR_Q = 10.4
LOBBY_H = Z_SOFFIT - DF.T


def _px(w, h, q=PPM):
    return w * q, h * q


Y1, Y2, Y3 = 318.0, 570.0, 737.0
REGIONS = {
    "pier": (9.7, 276.0) + _px(PIER_Z[1] - PIER_Z[0], PIER, PIER_Q),
    "ground": (4.0, Y1) + _px(FIELD, Z_SOFFIT),
    "lobby": (488.0, Y1) + _px(BAY, LOBBY_H),
    "second": (4.0, Y2) + _px(FIELD, Z_HEAD2 - Z_SILL2),
    "fascia": (484.0, Y2) + _px(BAY, Z_SILL2 - Z_SOFFIT, FQ),
    "unit": (756.0, Y2 + 100.0) + _px(2.40, 1.20, 40.0),
    "door": (898.0, Y2) + _px(*SERVICE, 64.0),
    "entrance": (4.0, Y3) + _px(ENTRANCE_W, LOBBY_H),
    "column": (4.0, Y3 + 248.0) + _px(Z_SOFFIT, PIER, CQ),
    "plant": (270.0, Y3) + _px(PLANT[0], Z_PLANT - Z_DECK, PQ),
    "soffit": (270.0, Y3 + 143.0) + _px(BAY, 1.0, 64.0)[:1] + (38.0,),
    "far_bay": (276.0, Y3 + 190.0) + _px(BAY, Z_BASE, FAR_Q),
    "far_service": (366.0, Y3 + 190.0) + _px(BAY, Z_BASE, FAR_Q),
    "gravel": (456.0, Y3 + 192.0, 275.0, 27.0),
    "felt": (456.0, Y3 + 228.0, 275.0, 27.0),
    "plant_b": (788.0, Y3) + _px(PLANT[1], Z_PLANT - Z_DECK, PQ),
    "service": (790.0, Y3 + 144.0) + _px(FIELD, Z_SOFFIT, SQ),
}
FLOOR = DF.Floor(484.0, Y2 + 99.0, BAY, SETBACK, ppm=35.5, falloff=0.25)
FLOOR_SERVICE = DF.Floor(790.0, Y3 + 269.0, SERVICE[0], SERVICE_D, ppm=64.0)
PATCHES = {name: ((742.0 + 20.0 * (i % 2), Y3 + 2.0 + 18.0 * (i // 2)) if i < 14 else
                  (458.0 + 18.0 * (i - 14), Y3 + 266.0)) + (8.0, 8.0)
           for i, name in enumerate((
               "reveal", "sill", "head", "jamb", "blank", "coping", "upstand", "ledge", "under",
               "canopy", "canopy_edge", "fan", "fan_top", "mast", "hatch", "unit_top"))}


def bay_shift(k, side):
    """Which way round the two bays lie on tower storey *k* of wall *side* (0
    to 3): (bays moved along, mirrored). Four patterns, so that no window's
    room repeats straight up the wall."""
    n = (3 * k + side) % 4
    return n % 2, n > 1


# -------------------------------------------------------------- material ids
(BLANK, CONC, JOINT, INFILL, FRAME, GLASS, STONE_ID, SOFFIT, LAMP, SHEET, LOUVRE, LETTER, METAL,
 GRAVEL, FELT, DOOR, HANDLE, FLOORCOL, UNIT) = range(19)
PANES = (GLASS,)
SURFACE = {
    BLANK: (0.95, 0.0), CONC: (0.88, 0.0), JOINT: (0.85, 0.0), INFILL: (0.48, 0.0),
    FRAME: (0.42, 0.0), GLASS: (glazing.ROUGHNESS, 0.0), STONE_ID: (0.62, 0.0),
    SOFFIT: (0.80, 0.0), LAMP: (0.35, 0.0), SHEET: (0.55, 0.0), LOUVRE: (0.60, 0.0),
    LETTER: (0.40, 0.0), METAL: (0.50, 0.0), GRAVEL: (0.95, 0.0), FELT: (0.93, 0.0),
    DOOR: (0.46, 0.0), HANDLE: (0.30, 0.80), FLOORCOL: DF.SURFACE, UNIT: (0.50, 0.0),
}

# ------------------------------------------------------------------ palettes
VARIANTS = {
    "pale_bronze": {"pier": (188, 180, 165), "infill": (72, 63, 53), "frame": (76, 67, 57),
                    "sheet": (82, 74, 65)},
    "brown_aggregate": {"pier": (127, 105, 91), "infill": (62, 59, 56), "frame": (70, 67, 64),
                        "sheet": (74, 70, 66)},
    "grey_green": {"pier": (152, 152, 146), "infill": (63, 70, 65), "frame": (69, 76, 71),
                   "sheet": (76, 83, 77)},
    "light_graphite": {"pier": (203, 202, 196), "infill": (63, 65, 68), "frame": (68, 70, 73),
                       "sheet": (76, 78, 81)},
}
DEFAULT_VARIANT = "pale_bronze"
FIXED = {
    BLANK: (52, 52, 52), GLASS: glazing.BASE, STONE_ID: (88, 85, 81), SOFFIT: (176, 172, 163),
    LAMP: (222, 218, 206), LETTER: (222, 217, 204), METAL: (112, 110, 106),
    GRAVEL: (138, 133, 124), FELT: (88, 87, 86), HANDLE: (162, 158, 148), FLOORCOL: DF.COLOUR,
    UNIT: (150, 150, 146),
}
# what is lit by night: rooms neutral; the letters and the soffit's lamps warm
EMIT = {GLASS: (255, 255, 255), LETTER: (255, 236, 192), LAMP: (255, 234, 188)}
BAND_IDS = {"TOWER": ((0, TOWER_Y0 + ROWS + PAD), {CONC, JOINT, INFILL, FRAME, GLASS})}


# ================================================================== painting
class Pen:
    """Paints in metres on a region at *q* px a metre from its corner; *lying*
    turns it: the second coordinate runs along U, the first up V."""

    def __init__(self, c, region, q=PPM, qv=None, lying=False, at=(0.0, 0.0)):
        self.c, self.q, self.qv, self.lying = c, q, qv or q, lying
        self.x, self.y, self.w, self.h = region
        self.x, self.y = self.x + at[0] * q, self.y + at[1] * self.qv

    def rect(self, u0, u1, v0, v1):
        if self.lying:
            u0, u1, v0, v1 = v0, v1, u0, u1
        return (self.x + u0 * self.q, self.x + u1 * self.q,
                self.y + v0 * self.qv, self.y + v1 * self.qv)

    def paint(self, u0, u1, v0, v1, *a, **k):
        self.c.paint(*self.rect(u0, u1, v0, v1), *a, **k)

    def mul(self, u0, u1, v0, v1, *a, **k):
        self.c.mul(*self.rect(u0, u1, v0, v1), *a, **k)

    def bevel(self, u0, u1, v0, v1, h, w, base=0.0):
        self.c.bevel(*self.rect(u0, u1, v0, v1), h, w, base)

    def fill(self, *a, bleed=3, **k):
        self.c.paint(self.x - bleed, self.x + self.w + bleed, self.y - bleed,
                     self.y + self.h + bleed, *a, **k)


def light(p, u0, u1, v0, v1, f=0.05, ao=0.92):
    """One light: a frame *f* metres wide round a pane."""
    p.paint(u0, u1, v0, v1, FRAME, 1.06, ao, height=0.012)
    p.paint(u0 + f, u1 - f, v0 + f, v1 - f, GLASS, 1.0, ao, height=0.0)


def post(p, u, v0, v1, w=0.07, h=0.045, shade=1.12):
    """An upright of the metal grid, proud of the panels."""
    p.paint(u - w / 2.0, u + w / 2.0, v0, v1, FRAME, shade, 1.0, height=h)
    p.mul(u - w / 2.0 - 0.03, u - w / 2.0, v0, v1, 0.88, ao=0.85)
    p.mul(u + w / 2.0, u + w / 2.0 + 0.03, v0, v1, 0.88, ao=0.85)


def rail(p, u0, u1, v, w=0.06, h=0.030, shade=1.06):
    p.paint(u0, u1, v - w / 2.0, v + w / 2.0, FRAME, shade, 1.0, height=h)


def panels(p, v0, v1, seed, n=LIGHTS, pitch=LIGHT):
    """The dark sheet between posts: *n* panels, each its own tone."""
    for i in range(n):
        t = 0.96 + 0.08 * float(atlas.hash_unit(i, seed, 7))
        p.paint(i * pitch, (i + 1) * pitch, v0, v1, INFILL, t, 0.95, height=0.0)


def edges(p, v0, v1, w=FIELD, ao=0.72):
    """What the piers at both sides keep from the sky, whatever the sun does."""
    for d, f in ((0.10, 0.94), (0.24, 0.96)):
        p.mul(-0.01, d, v0, v1, f, ao=ao if d < 0.2 else 0.86)
        p.mul(w - d, w + 0.01, v0, v1, f, ao=ao if d < 0.2 else 0.86)


def tower_field(p, seed):
    """A tower bay's six lights between spandrels, one storey, from the floor."""
    b = 0.17                                    # into the band's gutter
    panels(p, -b, SILL, seed)
    panels(p, HEAD, STOREY + b, seed)           # one panel runs across the floor
    for i in range(LIGHTS):
        light(p, i * LIGHT, (i + 1) * LIGHT, SILL, HEAD)
    for v in (SILL, HEAD):
        rail(p, 0.0, FIELD, v)
    for v in (0.0, STOREY):                     # the panels' joint at the floor
        p.mul(0.0, FIELD, v - 0.012, v + 0.012, 0.72, ao=0.8)
    for i in range(LIGHTS + 1):
        post(p, i * LIGHT, -b, STOREY + b)
    edges(p, -b, STOREY + b)


def paint_tower(c):
    p = Pen(c, (0.0, TOWER_Y0, ATLAS, ROWS), PPM, PPV)
    p.paint(0, 2 * BAY, -0.17, STOREY + 0.17, CONC, 1.0, 0.95, height=0.0)
    for v in (0.0, STOREY):
        p.mul(0, 2 * BAY, v - 0.012, v + 0.012, 0.78, ao=0.8)
    for k in range(2):
        tower_field(Pen(c, (0.0, TOWER_Y0, ATLAS, ROWS), PPM, PPV,
                        at=(k * BAY + PIER / 2.0, 0.0)), 11 + k)


def aggregate(c, x0, x1, y0, y1, seed, amount=1.0):
    """Washed concrete: fine stones in tone and in height."""
    sy, sx, _Y, _X = c.field(x0, x1, y0, y1)
    n = 0.7 * atlas.noise(c, seed, 0.45)[sy, sx] + 0.6 * atlas.noise(c, seed + 1, 0.9)[sy, sx]
    hit = c.mid[sy, sx] == CONC
    c.shade[sy, sx] *= np.where(hit, 1.0 + 0.045 * amount * n, 1.0)
    c.height[sy, sx] += np.where(hit, 0.0010 * amount * n, 0.0)


def paint_pier(c):
    """A tower pier lying down: storey-high elements, their joints at the
    floors, over its whole height; the arrises a shade paler."""
    x, y, w, h = REGIONS["pier"]
    p = Pen(c, REGIONS["pier"], PIER_Q)
    c.paint(0, ATLAS, y - 13, y + h + 13, CONC, 1.0, 1.0, height=0.0)
    H = PIER_Z[1] - PIER_Z[0]
    for i, f in enumerate(FLOORS[2:] + (Z_DECK,)):
        v = f - PIER_Z[0]
        t = 0.97 + 0.06 * float(atlas.hash_unit(i, 5))
        c.mul(x + v * PIER_Q, min(x + (v + STOREY) * PIER_Q, ATLAS), y - 13, y + h + 13, t)
        if v > 0.3:
            c.mul(x + v * PIER_Q - 0.5, x + v * PIER_Q + 0.5, y - 13, y + h + 13, 0.70, ao=0.8)
            c.lift(x + v * PIER_Q - 0.5, x + v * PIER_Q + 0.5, y - 13, y + h + 13, -0.008)
    p.paint(0.0, H, -0.35, 0.02, CONC)
    aggregate(c, 0, ATLAS, y - 13, y + h + 13, 31)


def paint_column(c):
    p = Pen(c, REGIONS["column"], CQ)
    p.fill(CONC, 1.0, 1.0, height=0.0)
    x, y, w, h = REGIONS["column"]
    p.paint(-0.05, STONE, -0.05, PIER + 0.05, STONE_ID, 1.0, 0.95)
    p.mul(STONE - 0.012, STONE + 0.012, -0.05, PIER + 0.05, 0.75, ao=0.8)
    aggregate(c, x - 3, x + w + 3, y - 3, y + h + 3, 33)


def paint_fascia(c):
    """The base's pale beam: two panels a bay, open joints on the axis and
    the middle, a drip under its top edge."""
    x, y, w, h = REGIONS["fascia"]
    p = Pen(c, REGIONS["fascia"], FQ)
    p.fill(CONC, 1.0, 1.0, height=0.0)
    H = Z_SILL2 - Z_SOFFIT
    p.mul(0.0, BAY / 2.0, -0.05, H + 0.05, 0.985)
    aggregate(c, x - 3, x + w + 3, y - 3, y + h + 3, 35)
    for u in (0.0, BAY / 2.0, BAY):
        p.paint(u - 0.011, u + 0.011, -0.05, H + 0.05, JOINT, 0.80, 0.75, height=-0.010)
    p.mul(-0.05, BAY + 0.05, H - 0.10, H - 0.08, 0.86, ao=0.88)
    p.mul(-0.05, BAY + 0.05, -0.05, 0.02, 0.86, ao=0.85)


def stone(p, w, v1=STONE):
    """The dark stone base: slabs 1.10 m long."""
    p.paint(-0.05, w + 0.05, -0.05, v1, STONE_ID, 1.0, 0.95, height=0.02)
    for i in range(int(round(w / LIGHT))):
        t = 0.95 + 0.10 * float(atlas.hash_unit(i, 41))
        p.mul(i * LIGHT, (i + 1) * LIGHT, -0.05, v1, t)
        p.mul(i * LIGHT - 0.008, i * LIGHT + 0.008, -0.05, v1, 0.72, ao=0.8)
    p.mul(-0.05, w + 0.05, v1 - 0.03, v1, 1.06)
    p.mul(-0.05, w + 0.05, v1, v1 + 0.03, 0.80, ao=0.8)


def paint_ground(c):
    p = Pen(c, REGIONS["ground"])
    p.fill(INFILL, 1.0, 0.92, height=0.0)
    panels(p, -0.04, Z_SOFFIT + 0.04, 21)
    for i in range(LIGHTS):
        light(p, i * LIGHT, (i + 1) * LIGHT, G_SILL, G_HEAD)
    for v in (G_SILL, G_HEAD):
        rail(p, -0.04, FIELD + 0.04, v)
    for i in range(LIGHTS + 1):
        post(p, i * LIGHT, STONE, Z_SOFFIT + 0.04)
    stone(p, FIELD)
    p.mul(-0.04, FIELD + 0.04, G_HEAD + 0.03, Z_SOFFIT + 0.04, 0.88, ao=0.7)
    edges(p, -0.04, Z_SOFFIT + 0.04)


def paint_second(c):
    """The second storey's larger windows: four lights, a vent in the outer."""
    p = Pen(c, REGIONS["second"])
    p.fill(FRAME, 1.0, 0.9, height=0.0)
    w, h = FIELD / 4.0, Z_HEAD2 - Z_SILL2
    for i in range(4):
        light(p, i * w, (i + 1) * w, 0.04, h - 0.04, 0.055)
    for u in (0.55, FIELD - 0.55):
        p.paint(u - 0.03, u + 0.03, 0.06, h - 0.06, FRAME, 1.06, 0.92, height=0.012)
    for i in range(5):
        post(p, i * w, -0.04, h + 0.04, 0.08)
    p.mul(-0.04, FIELD + 0.04, h - 0.12, h + 0.04, 0.90, ao=0.7)
    edges(p, -0.04, h + 0.04)


def paint_lobby(c):
    """The street front's tall glass, in 1.20 m modules, a rail at the height
    of the door's head."""
    p = Pen(c, REGIONS["lobby"])
    p.fill(FRAME, 1.0, 0.85, height=0.0)
    n, m, rh = 6, BAY / 6.0, LEAF[1] + 0.04
    for i in range(n):
        light(p, i * m, (i + 1) * m, 0.12, rh, 0.045, 0.85)
        light(p, i * m, (i + 1) * m, rh, LOBBY_H - 0.12, 0.045, 0.85)
    for i in range(n + 1):
        post(p, i * m, -0.04, LOBBY_H + 0.04, 0.06)
    p.mul(-0.04, BAY + 0.04, LOBBY_H - 0.30, LOBBY_H + 0.04, 0.88, ao=0.6)


def paint_entrance(c):
    """Two glazed leaves between side lights, a transom over the whole."""
    w, h = ENTRANCE_W, LOBBY_H
    p = Pen(c, REGIONS["entrance"])
    px = 1.0 / PPM
    p.fill(FRAME, 1.0, 0.85, height=0.0)
    a, b, m = (w - LEAF[0]) / 2.0, (w + LEAF[0]) / 2.0, w / 2.0
    top, head = LEAF[1], TRANSOM - DF.T
    for u0, u1 in ((0.03, a - 0.05), (b + 0.05, w - 0.03)):
        light(p, u0, u1, 0.12, top + 0.04, 0.05, 0.85)
        light(p, u0, u1, top + 0.04, head, 0.05, 0.85)
    for u0, u1 in ((a - 0.02, m), (m, b + 0.02)):
        light(p, u0, u1, top + 0.10, head, 0.05, 0.85)
    p.paint(a - 0.05, b + 0.05, 0.0, top + 0.10, FRAME, 1.15, 0.85, height=0.03)
    for u0, u1 in ((a, m), (m, b)):
        p.paint(u0, u1, 0.0, top, DOOR, 1.0, 0.85, height=0.045)
        p.paint(u0 + 0.09, u1 - 0.09, 0.24, top - 0.10, GLASS, 1.0, 0.85, height=0.03)
        p.mul(u0 - 0.5 * px, u0 + 0.5 * px, 0.0, top, 0.55, ao=0.6)
        p.mul(u1 - 0.5 * px, u1 + 0.5 * px, 0.0, top, 0.55, ao=0.6)
        g = m - 0.055 if u0 < m - 0.1 else m + 0.055
        p.paint(g - 0.02, g + 0.02, 0.80, 1.50, HANDLE, 1.0, 0.9, height=0.09)
    p.mul(a, b, top - 0.5 * px, top + 0.5 * px, 0.55, ao=0.6)
    for u in (0.0, w):
        post(p, u, -0.04, h + 0.04, 0.06)
    p.mul(-0.04, w + 0.04, h - 0.30, h + 0.04, 0.88, ao=0.6)


def louvre(p, u0, u1, v0, v1, pitch):
    """A louvre: blades *pitch* metres apart in a frame."""
    p.paint(u0, u1, v0, v1, SHEET, 0.92, 0.9, height=0.02)
    f = 0.07
    p.paint(u0 + f, u1 - f, v0 + f, v1 - f, LOUVRE, 1.0, 0.75, height=-0.02)
    n = int(round((v1 - v0 - 2 * f) / pitch))
    d = (v1 - v0 - 2 * f) / n
    for i in range(n):
        v = v0 + f + i * d
        p.paint(u0 + f, u1 - f, v + 0.45 * d, v + d, SHEET, 0.86, 0.85, height=0.01)


def leaf(p, u, z, fine):
    """The service door, its leaf from (u, z)."""
    w, h = SERVICE_LEAF
    p.paint(u, u + w, z, z + h, DOOR, 0.95, 0.85, height=0.01 if fine else 0.0)
    if fine:
        for s in (u, u + w):
            p.mul(s - 0.009, s + 0.009, z, z + h, 0.55, ao=0.6)
        p.mul(u, u + w, z + h - 0.009, z + h + 0.009, 0.55, ao=0.6)
        p.paint(u + 0.02, u + w - 0.02, z, z + 0.22, METAL, 0.92, 0.85, height=0.014)
    p.paint(u + 0.07, u + 0.19, z + 1.00, z + 1.04, HANDLE, 1.0, 0.9, height=0.04)


def paint_service(c):
    """The rear bay with the service door: panels and a wide louvre."""
    p = Pen(c, REGIONS["service"], SQ)
    p.fill(INFILL, 1.0, 0.92, height=0.0)
    panels(p, -0.05, Z_SOFFIT + 0.05, 23)
    for i in range(LIGHTS + 1):
        post(p, i * LIGHT, STONE, Z_SOFFIT + 0.05, 0.08)
    stone(p, FIELD)
    louvre(p, 0.55, 3.85, 0.90, 2.90, 0.20)
    u = SERVICE_S - PIER / 2.0 - SERVICE[0] / 2.0
    p.paint(u - 0.04, u + SERVICE[0] + 0.04, 0.0, SERVICE[1] + 0.04, FRAME, 1.1, 0.9, height=0.0)
    leaf(p, u + 0.1, DF.T, False)
    edges(p, -0.05, Z_SOFFIT + 0.05)
    p = Pen(c, REGIONS["door"], 64.0)
    p.fill(FRAME, 1.05, 0.85, height=0.0)
    leaf(p, 0.1, DF.T, True)


def sheet(p, w, h):
    """Upright profiled sheet, a rib every 0.30 m, under a folded edge."""
    p.fill(SHEET, 1.0, 1.0, height=0.0)
    for i in range(int(round(w / 0.30)) + 1):
        u = 0.30 * i
        p.paint(u - 0.05, u + 0.05, -0.08, h + 0.08, SHEET, 1.06, 1.0, height=0.035)
        p.mul(u + 0.05, u + 0.09, -0.08, h + 0.08, 0.84, ao=0.85)
    p.mul(-0.08, w + 0.08, -0.08, 0.10, 0.85, ao=0.8)


def edge(p, w, h):
    p.paint(-0.08, w + 0.08, h - 0.16, h + 0.08, METAL, 0.92, 1.0, height=0.02)
    p.mul(-0.08, w + 0.08, h - 0.20, h - 0.16, 0.80, ao=0.85)


def paint_plant(c):
    """The plant floor: louvres low on its street side under the sign, large
    ones on the others."""
    h = Z_PLANT - Z_DECK
    p = Pen(c, REGIONS["plant"], PQ)
    sheet(p, PLANT[0], h)
    for u in (0.90, 5.25, 9.60):
        louvre(p, u, u + 3.90, 1.02, 1.98, 0.16)
    edge(p, PLANT[0], h)
    x, y, w, _h = REGIONS["plant"]
    # the letters stand clear of the sheet: the ground close round them is dull
    rect = (x, y + (SIGN_Z) * PQ, w, SIGN_CAP * PQ)
    lettering.centred_text(c, SIGN_TEXT, rect, SIGN_CAP * PQ, SIGN_WEIGHT * PQ + 2.4, None,
                           SIGN_TRACK - 2.4 / (SIGN_CAP * PQ), shade=0.72, ao=0.7)
    lettering.centred_text(c, SIGN_TEXT, rect, SIGN_CAP * PQ, SIGN_WEIGHT * PQ, LETTER,
                           SIGN_TRACK, shade=1.0, ao=1.0, height=0.10)
    p = Pen(c, REGIONS["plant_b"], PQ)
    sheet(p, PLANT[1], h)
    louvre(p, 1.05, 6.15, 1.10, 3.50, 0.20)
    p.paint(3.56, 3.64, 1.10, 3.50, SHEET, 0.92, 0.9, height=0.02)
    edge(p, PLANT[1], h)
    x, y, w, uh = REGIONS["unit"]
    p = Pen(c, REGIONS["unit"], 40.0)
    p.fill(UNIT, 1.0, 1.0, height=0.0)
    for a, b in ((0.12, 1.12), (1.28, 2.28)):
        p.paint(a, b, 0.20, 1.02, LOUVRE, 1.0, 0.8, height=-0.01)
        for i in range(6):
            p.paint(a, b, 0.24 + 0.13 * i, 0.30 + 0.13 * i, UNIT, 0.72, 0.85, height=0.0)


def paint_soffit(c):
    """The set-back's and the canopy's underside, a bay long: pale boards and
    two lamps."""
    x, y, w, h = REGIONS["soffit"]
    q, qv = w / BAY, h / (SETBACK + OUT)
    p = Pen(c, REGIONS["soffit"], q, qv)
    p.fill(SOFFIT, 0.92, 0.75, height=0.0)
    for i in range(13):
        p.mul(0.6 * i - 0.010, 0.6 * i + 0.010, -0.1, SETBACK + OUT + 0.1, 0.80)
    for u in (1.80, 5.40):
        p.paint(u - 0.26, u + 0.26, 0.64, 1.16, METAL, 1.0, 0.85)
        p.paint(u - 0.21, u + 0.21, 0.69, 1.11, LAMP, 1.0, 1.0)


def paint_roofs(c):
    for name, mid, seed, amount in (("gravel", GRAVEL, 51, 0.10), ("felt", FELT, 53, 0.05)):
        x, y, w, h = REGIONS[name]
        c.paint(x - 3, x + w + 3, y - 3, y + h + 3, mid, 1.0, 1.0, height=0.0)
        sy, sx, Y, X = c.field(x - 3, x + w + 3, y - 3, y + h + 3)
        n = atlas.noise(c, seed, 0.7)[sy, sx]
        big = atlas.noise(c, seed + 1, 9.0)[sy, sx]
        c.shade[sy, sx] = 1.0 + amount * n + 0.03 * big
        if name == "felt":
            c.shade[sy, sx] *= np.where((Y - y) % 9.0 < 0.8, 0.86, 1.0)


def paint_patches(c):
    atlas.paint_patches(c, PATCHES, {
        "reveal": (FRAME, 0.92, 0.75), "sill": (FRAME, 1.18, 0.85), "head": (FRAME, 0.80, 0.60),
        "jamb": (FRAME, 0.92, 0.70), "blank": (BLANK, 1.0, 0.5), "coping": (METAL, 1.0, 1.0),
        "upstand": (FELT, 1.05, 0.85), "ledge": (CONC, 0.94, 0.90), "under": (CONC, 0.72, 0.60),
        "canopy": (METAL, 1.05, 1.0), "canopy_edge": (FRAME, 1.10, 1.0),
        "fan": (UNIT, 0.92, 0.95), "fan_top": (LOUVRE, 1.0, 0.85), "mast": (UNIT, 0.95, 1.0),
        "hatch": (UNIT, 0.90, 1.0), "unit_top": (UNIT, 1.04, 1.0)})


# ==================================================================== checks
def check_regions():
    rects = dict(REGIONS)
    x, y, w, h = rects["pier"]
    rects["pier"] = (x, y - 8, w, h + 16)
    rects.update(PATCHES)
    rects.update(floor=FLOOR.rect, floor_service=FLOOR_SERVICE.rect)
    bad = atlas.region_problems(rects, ATLAS, bands_top=TOWER_Y0 + ROWS + PAD)
    wide = lettering.text_width(SIGN_TEXT, SIGN_CAP, SIGN_TRACK, SIGN_WEIGHT) + SIGN_WEIGHT
    if wide > PLANT[0] - 1.0:
        bad.append("the sign is %.2f m wide on a %.2f m wall" % (wide, PLANT[0]))
    if bad:
        raise ValueError("atlas layout: " + "; ".join(bad))


def weather(c):
    """Where the weather goes; scripts/weathering.py says what it looks like.
    TOWER repeats up the wall every storey, so it takes only noise."""
    w = weathering.Weather(c, clean=PANES + (LETTER, LAMP),
                           steel=(METAL, INFILL, FRAME, SHEET, LOUVRE, FELT, UNIT))
    w.grime(0.030)
    w.fade((INFILL,), amount=0.05, base=0.01)
    w.fade((SHEET,), amount=0.07)
    # rain down a pier: long runs along its length, darker under the coping
    x, y, rw, rh = REGIONS["pier"]
    runs = atlas.noise(c, 61, 70.0, 1.1)
    sy, sx, _Y, X = c.field(0, ATLAS, y - 13, y + rh + 13)
    d = 0.10 * atlas.smoothstep(0.2, 1.7, runs[sy, sx])
    d = d * (0.6 + 0.4 * atlas.smoothstep(x, x + rw, X)) \
        + 0.10 * np.exp(-(x + rw - X) / 25.0) + 0.07 * np.exp(-(X - x) / 12.0)
    w.f["D"][sy, sx] += d.astype(np.float32)
    x, y, rw, rh = REGIONS["fascia"]
    w.runs(x - 3, x + rw + 3, y, y + rh, (CONC,), 0.18, fall=36.0)
    x, y, rw, rh = REGIONS["column"]
    w.add("D", x - 3, x + 0.8 * CQ, y - 3, y + rh + 3, lambda Y, X, nz: 0.22 * np.exp(
        -np.clip(X - x, 0.0, None) / (0.15 * CQ)) * (0.6 + 0.4 * nz("blotch")), (STONE_ID, CONC))
    for name, q in (("ground", PPM), ("service", SQ)):
        x, y, rw, rh = REGIONS[name]
        w.plinth(x - 3, x + rw + 3, y, y + STONE * q, (STONE_ID,), ppm=q)
    x, y, rw, rh = REGIONS["door"]
    w.door(x, x + rw, y, y + rh, (DOOR,), ppm=64.0)
    for name in ("plant", "plant_b"):
        x, y, rw, rh = REGIONS[name]
        w.runs(x - 3, x + rw + 3, y, y + rh - 5.0, (SHEET,), 0.12, fall=40.0)
    x, y, rw, rh = REGIONS["gravel"]
    w.add("D", x - 3, x + rw + 3, y - 3, y + rh + 3, lambda Y, X, nz: 0.12 * nz("blotch"),
          (GRAVEL,))
    DF.weather(w, FLOOR, FLOORCOL)
    DF.weather(w, FLOOR_SERVICE, FLOORCOL)
    return w


# ================================================================= resolving
def paint(ss=atlas.SS):
    """Paint once: ids, shade, AO and height. Colour comes later, per variant."""
    check_regions()
    c = atlas.Canvas(ATLAS, ss, PPM)
    paint_tower(c)
    c.check_bands(BAND_IDS)
    for f in (paint_pier, paint_ground, paint_lobby, paint_second, paint_fascia, paint_column,
              paint_entrance, paint_service, paint_plant, paint_soffit, paint_roofs):
        f(c)
    for name in ("far_bay", "far_service"):          # far_bays() fills them
        Pen(c, REGIONS[name], FAR_Q).fill(BLANK, 1.0, 1.0, height=0.0, bleed=6)
    DF.paint(c, FLOOR, FLOORCOL)
    DF.paint(c, FLOOR_SERVICE, FLOORCOL)
    paint_patches(c)
    n = 1.0 + 0.014 * atlas.noise(c, 3, 40.0) + 0.008 * atlas.noise(c, 4, 8.0)
    c.shade *= n
    pores = atlas.noise(c, 9, 0.8)
    DF.grain(c, FLOORCOL, pores)
    weather(c)
    atlas.pad_periodic(c, TOWER_Y0, ROWS, PAD)
    c.pad()
    return c


def lut(variant):
    pal = VARIANTS[variant]
    t = np.zeros((256, 3), np.float32)
    for i, col in FIXED.items():
        t[i] = col
    t[CONC], t[INFILL], t[FRAME], t[SHEET] = (pal[k] for k in ("pier", "infill", "frame", "sheet"))
    t[JOINT] = 0.72 * np.array(pal["pier"], np.float32)
    t[LOUVRE] = 0.62 * np.array(pal["sheet"], np.float32)
    t[DOOR] = 1.12 * np.array(pal["frame"], np.float32)
    return t


# ---------------------------------------------------- rooms behind the glass
def rooms():
    """The panes that share a room, as pixel rects: one to three lights of an
    office, so the lit pattern is a building at work and not a row of cells."""
    out = []

    def add(p, spans, v0, v1):
        for u0, u1 in spans:
            out.append(p.rect(u0, u1, v0, v1))
    for k, cells in enumerate(((2, 1, 3), (3, 2, 1))):
        p = Pen(None, (0.0, TOWER_Y0, ATLAS, ROWS), PPM, PPV, at=(k * BAY + PIER / 2.0, 0.0))
        add(p, _spans(cells, LIGHT), SILL, HEAD)
    add(Pen(None, REGIONS["ground"]), _spans((1, 2, 3), LIGHT), G_SILL, G_HEAD)
    add(Pen(None, REGIONS["second"]), _spans((1, 2, 1), FIELD / 4.0), 0.0, Z_HEAD2 - Z_SILL2)
    add(Pen(None, REGIONS["lobby"]), _spans((3, 3), BAY / 6.0), 0.0, LOBBY_H)
    add(Pen(None, REGIONS["entrance"]), [(0.0, ENTRANCE_W)], 0.0, LOBBY_H)
    return out


def _spans(cells, pitch):
    a, out = 0, []
    for n in cells:
        out.append((a * pitch, (a + n) * pitch))
        a += n
    return out


def by_room(fn, mask, image):
    """*fn*, glazing.rooms() or night_rooms(), one room at a time; its merge
    bridges the posts between a room's lights."""
    for x0, x1, y0, y1 in rooms():
        part = np.zeros_like(mask)
        at = (slice(int(round(y0)), int(round(y1))), slice(int(round(x0)), int(round(x1))))
        part[at] = mask[at]
        image = fn(part, image, merge=8)
    return image


# --------------------------------------------------- the last tier's base bays
def far_bays(image, linear):
    """The two base bays the last tier shows as one quad each, from the
    ground to the parapet, resampled out of *image*'s near regions: what the
    near tiers show, in one picture. *linear* maps are averaged as they are,
    the others in linear light."""
    from PIL import Image
    a = np.asarray(image, np.float32)
    a = a / 255.0 if linear else atlas.srgb_to_linear(a)

    def put(dst, src):
        """Area-average the pixel rect *src* over the pixel rect *dst*, both
        (x0, x1, y0, y1); a finer grid than the pixel keeps the edges true."""
        x0, x1, y0, y1 = src
        n = (int(round((dst[1] - dst[0]) * 8)), int(round((dst[3] - dst[2]) * 8)))
        ch = [np.asarray(Image.fromarray(a[..., k]).resize(n, Image.BOX, box=(x0, y0, x1, y1)))
              for k in range(3)]
        i, j = int(round(dst[2] * 8)), int(round(dst[0] * 8))
        fine[i:i + n[1], j:j + n[0]] = np.stack(ch, -1)

    def region(name, u0, u1, v0, v1, q, qv=None):
        x, y, _w, _h = REGIONS[name]
        return x + u0 * q, x + u1 * q, y + v0 * (qv or q), y + v1 * (qv or q)
    q = FAR_Q
    for far, near in (("far_bay", "ground"), ("far_service", "service")):
        X, Y, W, H = REGIONS[far]
        w, h = int(np.ceil(W)), int(np.ceil(H))
        fine = np.zeros((h * 8, w * 8, 3), np.float32)

        def at(u0, u1, v0, v1):
            return u0 * q, u1 * q, v0 * q, v1 * q
        e = BAY - PIER / 2.0
        put(at(PIER / 2.0, e, 0.0, Z_SOFFIT),
            region(near, 0.0, FIELD, 0.0, Z_SOFFIT, PPM if near == "ground" else SQ))
        put(at(0.0, BAY, Z_SOFFIT, Z_SILL2), region("fascia", 0.0, BAY, 0.0, Z_SILL2 - Z_SOFFIT, FQ))
        put(at(PIER / 2.0, e, Z_SILL2, Z_HEAD2),
            region("second", 0.0, FIELD, 0.0, Z_HEAD2 - Z_SILL2, PPM))
        put(at(0.0, BAY, Z_HEAD2, Z_BASE),
            region("fascia", 0.0, BAY, Z_SILL2 - Z_SOFFIT - (Z_BASE - Z_HEAD2),
                   Z_SILL2 - Z_SOFFIT, FQ))
        x, y, _w, _h = REGIONS["column"]             # it lies down: turn it up
        strip = a[int(y):int(y + PIER * CQ), int(x):int(x + Z_SOFFIT * CQ)].mean(0)
        for u0, u1 in ((0.0, PIER / 2.0), (e, BAY)):
            j0, j1 = int(round(u0 * q * 8)), int(round(u1 * q * 8))
            for v0, v1 in ((0.0, Z_SOFFIT), (Z_SILL2, Z_HEAD2)):
                i0, i1 = int(round(v0 * q * 8)), int(round(v1 * q * 8))
                z = (np.arange(i0, i1) + 0.5) / 8.0 / q - (0.0 if v0 == 0.0 else v0 - 1.0)
                fine[i0:i1, j0:j1] = strip[np.clip(z * CQ, 0, len(strip) - 1).astype(int)][:, None]
        # the last partial row and column repeat their neighbours
        i1, j1 = int(round(H * 8)), int(round(W * 8))
        fine[i1:] = fine[i1 - 1]
        fine[:, j1:] = fine[:, j1 - 1:j1]
        got = np.pad(atlas.box(fine, 8), ((6, 6), (6, 6), (0, 0)), "edge")
        i, j = int(round(Y)) - 6, int(round(X)) - 6
        a[i:i + got.shape[0], j:j + got.shape[1]] = got
    return a * 255.0 if linear else atlas.linear_to_srgb(a)


def export(out_dir, ss=atlas.SS):
    os.makedirs(out_dir, exist_ok=True)
    c = paint(ss)
    cav = atlas.cavity(c, radius_px=1.5, depth_m=0.03)
    c.weather.dust(cav, (CONC, JOINT, STONE_ID, SHEET), 0.10)
    rough = 0.03 * atlas.noise(c, 13, 20.0)
    path = os.path.join(out_dir, ASSET)
    emit = by_room(glazing.night_rooms, atlas.coverage(c, PANES) > 0,
                   atlas.emission_colours(c, EMIT))
    written = [
        atlas.save(far_bays(atlas.orm(c, SURFACE, rough, 0.5 * cav), True), path + "_orm.png"),
        atlas.save(atlas.normal_map(c, flat_ids=PANES), path + "_normal.png"),
        atlas.save(far_bays(emit, False), path + "_emission.png")]
    glass = atlas.coverage(c, GLASS) >= 0.5
    for v in VARIANTS:
        rgb = by_room(glazing.rooms, glass, atlas.albedo(c, lut(v), grime=0.25 * cav))
        written.append(atlas.save(far_bays(rgb, False), "%s_albedo_%s.png" % (path, v)))
    return written


if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    if len(sys.argv) > 1 and sys.argv[1] == "export":
        for p in export(os.path.join(here, "export")):
            print(p)
    else:
        print(__doc__)
