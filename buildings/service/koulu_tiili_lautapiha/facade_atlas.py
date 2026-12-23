# SPDX-License-Identifier: GPL-3.0-or-later

"""Albedo, ORM, normal and emission atlas for koulu_tiili_lautapiha, and the
layout build.py maps into.

build.py imports the levels, openings and region rects from here, so the pixel
layout and the UVs cannot drift apart. Importing this module only defines those
constants; the painting runs when paint() is called and is rasterised by
scripts/atlas.py (numpy and scipy; Pillow to save).

    python3 facade_atlas.py export      # writes every map into ./export

A trim sheet, rows from the bottom:

    y    3 ..  268   BRICK   plinth and 49 courses; V is height from the ground
                             up to Z1, and again from row BRICK_UP above it
    y  276 ..  460   BOARD   plinth, flashing and upright boards, V height from
                             the ground at 22 px/m (boards are plain along their
                             length); the soffits run over its middle rows
    y  468 ..  495   FASCIA  the roof's and the canopy's sheet edge
    y  501 ..  528   GUTTER  the same under the street eave's gutter
    y  536 ..  628   ROOF    felt with battens down the slope, V from the eave
    y  635 .. 1022   unique  lobby (48 px/m), two classroom windows, the halls'
                             glazing, exit door, clock, louvre, sign, floor slabs
                             and flat patches

Each band spans the full width and tiles in U.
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

ASSET = "koulu_tiili_lautapiha"
ATLAS = 1024
PPM = 64.0

# ------------------------------------------------------------ levels, metres
FLOOR_1 = 3.60                  # the upper storey's floor
Z_EAVE = 7.05                   # the soffit at the street wall
TAN = 0.08                      # the roof's one slope, up toward the yard
LONG, DEEP = 48.0, 16.0         # the walls
EAVE_OUT, YARD_OUT, RAKE = 0.50, 3.00, 0.30
ROOF_T = 0.42
Z_YARD = Z_EAVE + TAN * DEEP    # 8.33, the soffit at the yard wall
SLOPE_Y = EAVE_OUT + DEEP + YARD_OUT

# ------------------------------------------------------------------ openings
OPENINGS = {"room4": (5.40, 1.90), "room3": (4.05, 1.90), "hall": (6.00, 2.40),
            "lobby": (8.00, 6.40), "exit": (1.20, 2.25)}
SILL, SILL_HALL, SILL_UP = 0.80, 0.30, FLOOR_1 + 0.90
LEAF = (2.00, 2.20)             # the lobby door's pair
EXIT_LEAF = (1.00, 2.10)
LOBBY_D = {"street": 1.00, "yard": 0.30}
EXIT_D = 0.15
LIGHTS = {"room4": (1.50, 1.50, 0.90, 1.50), "room3": (0.55, 1.30, 0.90, 1.30),
          "hall": (1.50, 1.50, 1.50, 1.50)}
LOBBY_U = (0.0, 1.50, 2.90, 5.10, 6.50, 8.00)     # its mullions
LOBBY_Z = (3.45, 5.00)                            # and rails, over the doors' transom

SIGN_W, SIGN_H = 3.40, 0.90
SIGN_TEXT, SIGN_CAP, SIGN_WEIGHT, SIGN_TRACK = "KOULU", 0.56, 0.082, 0.26
CLOCK_R = 0.55

# --------------------------------------------------------------- atlas bands
COURSE = brickwork.COURSE * PPM                          # 5 px
PLINTH_PX, BRICK_UP = 20.0, 40.0
BRICK_Y0, BRICK_H = 3.0, 265.0
Z_PLINTH = PLINTH_PX / PPM
Z1 = 230.0 / PPM                                         # 3.594, a bed joint
Z2 = round(Z1 + (BRICK_H - BRICK_UP) / PPM, 4)           # 7.109, the next; off a rounding tie
BOARD_Y0, BOARD_PPM, BOARD_H = 276.0, 22.0, 184.0
Z_SKIRT = 0.25
FASCIA_Y0, GUTTER_Y0, FASCIA_H = 468.0, 501.0, ROOF_T * PPM      # 26.9
GUTTER = (GUTTER_Y0 + 13.0, GUTTER_Y0 + 22.6)            # the half-round gutter's rows
PIPE_STRIP = (GUTTER[0] + 1.5, GUTTER[1] - 1.5)
ROOF_Y0, ROOF_H = 536.0, 92.0
UNI, ROW_B, ROW_C = 635.0, 763.0, 948.0
LOBBY_PPM = 48.0


def m(v):
    """Metres -> pixels."""
    return v * PPM


def _at(x, y, kind, ppm=PPM):
    return (x, y, OPENINGS[kind][0] * ppm, OPENINGS[kind][1] * ppm)


ITEMS = {"lobby": _at(4.0, UNI, "lobby", LOBBY_PPM), "room4": _at(394.0, UNI, "room4"),
         "room3": _at(746.0, UNI, "room3"), "hall": _at(394.0, ROW_B, "hall"),
         "exit": _at(786.0, ROW_B, "exit")}
DENSITY = {"lobby": LOBBY_PPM}
CLOCK = (872.0, ROW_B, 2 * m(CLOCK_R), 2 * m(CLOCK_R))
LOUVRE = (872.0, 842.0, 96.0, 80.0)
SIGN = (4.0, ROW_C, m(SIGN_W), m(SIGN_H))
FLOORS = {"street": DF.Floor(228.0, ROW_C, 8.0, LOBBY_D["street"], ppm=32.0),
          "yard": DF.Floor(228.0, ROW_C + 40.0, 8.0, LOBBY_D["yard"], ppm=32.0),
          "exit": DF.Floor(492.0, ROW_C, OPENINGS["exit"][0], EXIT_D)}
# each patch in the middle of a 16 px cell of its own, on that mip's grid
PATCHES = {name: (500.0 + 16.0 * (i % 10), 980.0 + 16.0 * (i // 10), 8.0, 8.0)
           for i, name in enumerate((
               "blank", "sill", "frame", "canopy_top", "column", "steel", "sign_side",
               "clock_side", "plant", "plant_top", "cowl", "cowl_top"))}

# ---------------------------------------------------------- material ids
(ID_BLANK, ID_PLINTH, ID_BRICK, ID_BRICK2, ID_MORTAR, ID_BOARD, ID_GAP, ID_SHEET, ID_FELT,
 ID_FRAME, ID_GLASS, ID_VENT, ID_DOOR, ID_STEEL, ID_SIGN, ID_LETTER, ID_DIAL, ID_HAND,
 ID_FLOOR, ID_COLUMN, ID_PLANT, ID_BACK, ID_WOOD, ID_DARK, ID_PALE, ID_RLAMP, ID_P1, ID_P2,
 ID_P3) = range(29)
BRICKS = (ID_BRICK, ID_BRICK2, ID_MORTAR)
WOODS = (ID_BOARD, ID_VENT)
ROOM = (ID_BACK, ID_WOOD, ID_DARK, ID_PALE, ID_RLAMP, ID_P1, ID_P2, ID_P3)   # behind the glass
PANES = (ID_GLASS,) + ROOM
SURFACE = {
    ID_BLANK: (0.95, 0.0), ID_PLINTH: (0.90, 0.0), ID_BRICK: (0.82, 0.0),
    ID_BRICK2: (0.80, 0.0), ID_MORTAR: (0.94, 0.0), ID_BOARD: (0.72, 0.0),
    ID_GAP: (0.92, 0.0), ID_SHEET: (0.46, 0.0), ID_FELT: (0.93, 0.0), ID_FRAME: (0.42, 0.0),
    ID_VENT: (0.66, 0.0), ID_DOOR: (0.46, 0.0), ID_STEEL: (0.36, 0.75), ID_SIGN: (0.48, 0.0),
    ID_LETTER: (0.40, 0.0), ID_DIAL: (0.35, 0.0), ID_HAND: (0.45, 0.0), ID_FLOOR: DF.SURFACE,
    ID_COLUMN: (0.55, 0.0), ID_PLANT: (0.50, 0.0),
}
SURFACE.update({i: (glazing.ROUGHNESS, 0.0) for i in PANES})

# -------------------------------------------------------------- palettes
VARIANTS = {
    "light_brick_honey": {"brick": (190, 178, 158), "brick2": (166, 152, 131),
                          "mortar": (164, 157, 145), "board": (170, 126, 80)},
    "red_brick_grey": {"brick": (114, 77, 64), "brick2": (92, 65, 56),
                       "mortar": (132, 122, 111), "board": (172, 168, 158)},
    "whitewash_ochre_red": {"brick": (208, 203, 193), "brick2": (187, 174, 160),
                            "mortar": (193, 188, 179), "board": (124, 70, 54)},
}
DEFAULT_VARIANT = "light_brick_honey"
FIXED = {
    ID_GLASS: glazing.BASE, ID_BLANK: (52, 52, 52), ID_PLINTH: (128, 126, 121),
    ID_GAP: (34, 31, 29), ID_SHEET: (70, 71, 72), ID_FELT: (86, 86, 86),
    ID_FRAME: (80, 78, 76), ID_DOOR: (74, 73, 72), ID_STEEL: (156, 157, 157),
    ID_SIGN: (56, 56, 57), ID_LETTER: (228, 225, 214), ID_DIAL: (222, 220, 210),
    ID_HAND: (44, 44, 45), ID_FLOOR: DF.COLOUR, ID_COLUMN: (196, 190, 178),
    ID_PLANT: (118, 120, 121),
    # seen through the glass, so all of it dimmed and near neutral
    ID_BACK: (64, 66, 65), ID_WOOD: (82, 74, 64), ID_DARK: (40, 41, 43), ID_PALE: (98, 99, 97),
    ID_RLAMP: (160, 160, 153), ID_P1: (100, 75, 65), ID_P2: (68, 83, 94), ID_P3: (102, 95, 70),
}
LIT_FACTOR = (1.0, 0.95, 0.84)
# glazing and the room behind it neutral, a level each; letters and dial in their own colour
EMIT = {ID_GLASS: (178, 178, 178), ID_BACK: (206, 206, 206), ID_WOOD: (134, 134, 134),
        ID_DARK: (54, 54, 54), ID_PALE: (222, 222, 222), ID_RLAMP: (255, 255, 255),
        ID_P1: (112, 112, 112), ID_P2: (120, 120, 120), ID_P3: (140, 140, 140),
        ID_LETTER: (255, 241, 208), ID_DIAL: (238, 222, 184)}
BAND_IDS = {
    "BRICK": ((0, 271), {ID_PLINTH} | set(BRICKS)),
    "BOARD": ((273, 463), {ID_PLINTH, ID_BOARD, ID_GAP, ID_SHEET}),
    "FASCIA": ((465, 531), {ID_SHEET}),
    "ROOF": ((533, 631), {ID_FELT}),
}


# =================================================================== bands
def paint_brick(c):
    """A cast plinth, then the catalog's stretcher bond with a wide spread of
    tone. Rows from BRICK_UP serve the wall again above Z1."""
    top = BRICK_Y0 + PLINTH_PX
    c.paint(0, ATLAS, BRICK_Y0 - 3, top, ID_PLINTH, 1.0, 1.0, height=0.0)
    brickwork.paint(c, 0, ATLAS, top, BRICK_Y0 + BRICK_H + 3, BRICKS, tone_courses=60, seed=41,
                    tone=(0.86, 0.26), arris=0.002)
    c.mul(0, ATLAS, top - 1.4, top, 0.72, ao=0.7)


BOARD_W = (9.0, 7.0, 10.0, 6.0)          # one repeat of the cladding, 0.5 m


def paint_boards(c):
    """Upright boards of four widths with open joints between them, every
    other one set 12 mm forward; a flashing at the upper floor breaks them."""
    y0, y1 = BOARD_Y0, BOARD_Y0 + BOARD_H
    foot, mid = y0 + Z_SKIRT * BOARD_PPM, y0 + FLOOR_1 * BOARD_PPM
    c.paint(0, ATLAS, y0 - 3, foot, ID_PLINTH, 1.0, 1.0, height=0.0)
    c.paint(0, ATLAS, foot, y1 + 3, ID_GAP, 1.0, 0.55, height=0.0)
    n, total = len(BOARD_W), sum(BOARD_W)
    for r in range(int(ATLAS / total)):
        x = r * total
        for k, w in enumerate(BOARD_W):
            i = r * n + k
            for j, (a, b) in enumerate(((foot, mid), (mid, y1 + 3))):
                tone = 0.86 + 0.24 * float(atlas.hash_unit(i, j, 7))
                c.paint(x + 0.55, x + w - 0.55, a, b, ID_BOARD, tone, 1.0)
                c.bevel(x + 0.55, x + w - 0.55, a, b, 0.030 if k % 2 else 0.018, 0.7, axes="x")
            x += w
    c.mul(0, ATLAS, foot, foot + 0.8, 0.70, ao=0.75)
    c.paint(0, ATLAS, mid - 0.7, mid + 0.7, ID_SHEET, 1.0, 1.0, height=0.034)
    c.mul(0, ATLAS, mid - 1.5, mid - 0.7, 0.62, ao=0.7)


def paint_fascia(c):
    """Folded sheet in 4 m lengths with a drip; under the street eave the
    same with a half-round gutter on its hangers in front."""
    for y0, seams in ((FASCIA_Y0, 4), (GUTTER_Y0, 4)):
        y1 = y0 + FASCIA_H
        c.paint(0, ATLAS, y0 - 3, y1 + 3, ID_SHEET, 1.0, 1.0, height=0.0)
        c.paint(0, ATLAS, y1 - 5.0, y1 + 3, ID_SHEET, 1.08, 1.0, height=0.012)
        c.mul(0, ATLAS, y1 - 6.2, y1 - 5.0, 0.66, ao=0.7)
        for k in range(seams):
            c.mul(k * 256.0, k * 256.0 + 1.0, y0 - 3, y1 + 3, 0.72, ao=0.8)
    a, b = GUTTER
    sy, sx, Y, X = c.field(0, ATLAS, a, b)
    t = (Y - a) / (b - a) * 2.0 - 1.0
    c.shade[sy, sx], c.ao[sy, sx] = 1.12, 1.0
    c.height[sy, sx] = 0.012 + 0.055 * np.sqrt(np.clip(1.0 - t * t, 0.0, 1.0))
    c.mul(0, ATLAS, a - 1.6, a, 0.60, ao=0.65)
    for k in range(16):
        c.mul(k * 64.0 + 30.0, k * 64.0 + 32.0, a, b, 0.82)


def paint_roof(c):
    """Bitumen felt laid up the slope, a triangular batten under each lap."""
    y0, y1 = ROOF_Y0 - 3, ROOF_Y0 + ROOF_H + 3
    c.paint(0, ATLAS, y0, y1, ID_FELT, 1.0, 1.0, height=0.0)
    sy, sx, Y, X = c.field(0, ATLAS, y0, y1)
    k = np.floor(X / 64.0).astype(np.int64)
    d = np.abs((X % 64.0) - 32.0)
    c.shade[sy, sx] = 0.93 + 0.12 * atlas.hash_unit(k, 3, 29)
    c.height[sy, sx] = 0.045 * np.clip(1.0 - d / 2.4, 0.0, 1.0)
    c.shade[sy, sx] *= np.where(d < 2.4, 1.10, np.where(d < 4.0, 0.80, 1.0))


# ================================================================ openings
def ceiling_lights(c, x0, x1, y, n, w=0.8, ppm=PPM):
    for k in range(n):
        q = x0 + (k + 0.5) * (x1 - x0) / n
        c.paint(q - w * ppm / 2.0, q + w * ppm / 2.0, y, y + 1.8, ID_RLAMP, 1.0, 0.92)


def bar(c, clip, x0, x1, y0, y1, shade=1.0, height=0.020, mid=ID_FRAME):
    """A frame member, kept inside the region and its 2 px bleed."""
    x, y, w, h = clip
    c.paint(max(x0, x - 2), min(x1, x + w + 2), max(y0, y - 2), min(y1, y + h + 2), mid, shade,
            1.0, height=height)


def window(c, kind, vent=None, opener=None, transom=None):
    """The frame over a room painted first: the outer frame, uprights between
    the lights, a sash of its own in the *opener* light, a boarded shutter
    over the *vent* light's fresh-air hatch, a thin *transom*."""
    r = x, y, w, h = ITEMS[kind]
    e = m(0.075)
    u = [0.0]
    for v in LIGHTS[kind]:
        u.append(u[-1] + v)
    if vent is not None:
        a, b = x + m(u[vent]), x + m(u[vent + 1])
        c.paint(a, b, y, y + h, ID_GAP, 1.0, 0.7, height=0.0)
        n = 5
        for k in range(n):
            p, q = a + (b - a) * k / n, a + (b - a) * (k + 1) / n
            c.paint(p + 0.5, q - 0.5, y, y + h, ID_VENT,
                    0.90 + 0.18 * float(atlas.hash_unit(k, 77)), 1.0, height=0.012)
    if transom is not None:
        bar(c, r, x, x + w, y + m(transom), y + m(transom + 0.055))
    if opener is not None:
        a, b = x + m(u[opener]), x + m(u[opener + 1])
        s = m(0.115)
        for p in ((a, a + s, y, y + h), (b - s, b, y, y + h), (a, b, y, y + s), (a, b, y + h - s, y + h)):
            bar(c, r, *p, shade=1.06, height=0.032)
        bar(c, r, b - s * 0.75, b - s * 0.35, y + m(0.80), y + m(1.02), 1.0, 0.05, ID_STEEL)
    for k, v in enumerate(u):
        half = m(0.038)
        bar(c, r, x + m(v) - half, x + m(v) + half, y - 2, y + h + 2)
    for p in ((x - 2, x + e, y - 2, y + h + 2), (x + w - e, x + w + 2, y - 2, y + h + 2),
              (x - 2, x + w + 2, y - 2, y + e), (x - 2, x + w + 2, y + h - e, y + h + 2)):
        bar(c, r, *p)
    # the frame's own shadow gap on the glass
    c.mul(x + e, x + w - e, y + h - e - 1.0, y + h - e, 0.80, ao=0.8)


def drawing(c, x, y, w, h, mid, seed):
    """A pupil's picture taped to the pane: a pale sheet with a blot on it."""
    c.paint(x, x + w, y, y + h, ID_PALE, 0.92, 0.95)
    u, v = atlas.hash_unit(seed, 1), atlas.hash_unit(seed, 2)
    c.disc(x + w * (0.35 + 0.3 * u), y + h * (0.4 + 0.25 * v), 0.27 * min(w, h), mid=mid, shade=1.0)


def paint_classroom(c, kind, seed):
    """A classroom from the street: two rows of ceiling lights, the back wall
    with its board and pin-up strip, desks along the sill, drawings on a pane."""
    x, y, w, h = ITEMS[kind]
    c.paint(x, x + w, y, y + h, ID_GLASS, 1.0, 0.92, height=0.0)
    c.paint(x, x + w, y + m(0.42), y + m(1.52), ID_BACK, 0.94, 0.92)
    ceiling_lights(c, x, x + w, y + m(1.68), 4, 0.95)
    ceiling_lights(c, x + m(0.3), x + w - m(0.3), y + m(1.57), 5, 0.55)
    a = x + w * (0.46 if seed % 2 else 0.16)
    c.paint(a, a + m(1.65), y + m(0.70), y + m(1.32), ID_DARK, 1.15, 0.92)
    c.paint(a + 2, a + m(1.65) - 2, y + m(0.70) + 2, y + m(1.32) - 2, ID_PALE, 0.86, 0.92)
    b = x + w * (0.12 if seed % 2 else 0.62)
    for k in range(6):
        q = b + k * m(0.24)
        c.paint(q, q + m(0.17), y + m(0.98), y + m(1.22), (ID_P1, ID_P2, ID_P3, ID_PALE)[
            int(atlas.hash_int(seed, k)) % 4], 0.85, 0.92)
    n = int(w / m(0.62))                                 # chair backs over the desk tops
    c.paint(x, x + w, y + m(0.10), y + m(0.17), ID_WOOD, 1.0, 0.92)
    for k in range(n):
        q = x + (k + 0.5) * w / n + m(0.10) * (float(atlas.hash_unit(seed, k, 5)) - 0.5)
        c.paint(q - m(0.16), q + m(0.16), y + m(0.22), y + m(0.44), ID_WOOD, 0.80, 0.92)


def paint_rooms(c):
    paint_classroom(c, "room4", 1)
    x, y, w, h = ITEMS["room4"]
    for k, (u, v) in enumerate(((3.98, 0.16), (4.32, 0.20), (4.66, 0.14), (4.15, 0.56), (4.52, 0.60))):
        drawing(c, x + m(u), y + m(v), m(0.27), m(0.35), (ID_P1, ID_P2, ID_P3)[k % 3], k)
    window(c, "room4", opener=2)
    paint_classroom(c, "room3", 2)
    x, y, w, h = ITEMS["room3"]
    for k, u in enumerate((0.70, 1.02, 1.36)):
        drawing(c, x + m(u), y + m(0.15), m(0.25), m(0.32), (ID_P3, ID_P1, ID_P2)[k], 20 + k)
    window(c, "room3", vent=0, opener=2)


def paint_hall(c):
    """The dining hall and the library alike: a deep bright room, round
    tables with stools, pendants, a long shelf along the back wall."""
    x, y, w, h = ITEMS["hall"]
    c.paint(x, x + w, y, y + h, ID_GLASS, 1.0, 0.92, height=0.0)
    c.paint(x, x + w, y + m(0.72), y + m(1.98), ID_BACK, 1.0, 0.92)
    ceiling_lights(c, x, x + w, y + m(2.16), 5, 0.8)
    c.paint(x + m(0.2), x + m(3.4), y + m(0.72), y + m(1.44), ID_DARK, 1.1, 0.92)
    for r in range(2):
        q, i = x + m(0.26), 0
        while q < x + m(3.3):
            d = m(0.05 + 0.10 * float(atlas.hash_unit(r, i, 8)))
            c.paint(q, q + d, y + m(0.78 + 0.34 * r), y + m(1.02 + 0.34 * r - 0.06 * (i % 3)),
                    (ID_P1, ID_P2, ID_P3, ID_PALE, ID_WOOD)[int(atlas.hash_int(r, i)) % 5], 0.78, 0.92)
            q, i = q + d + 0.5, i + 1
    c.paint(x + m(3.9), x + m(5.7), y + m(0.72), y + m(1.04), ID_WOOD, 0.9, 0.92)
    c.paint(x + m(3.9), x + m(5.7), y + m(1.30), y + m(1.70), ID_PALE, 0.80, 0.92)
    for u in (0.8, 2.3, 3.7, 5.2):
        c.paint(x + m(u) - 0.5, x + m(u) + 0.5, y + m(1.74), y + m(2.3), ID_DARK, 1.0, 0.92)
        c.disc(x + m(u), y + m(1.68), m(0.13), mid=ID_RLAMP, shade=1.0)
    for u in (1.0, 2.9, 4.7):
        t = x + m(u)
        c.paint(t - m(0.52), t + m(0.52), y + m(0.44), y + m(0.50), ID_WOOD, 1.2, 0.92)
        c.paint(t - 1.2, t + 1.2, y, y + m(0.44), ID_DARK, 1.0, 0.92)
        for s, col in ((-1.0, ID_P2), (1.0, ID_P3)):
            q = t + s * m(0.72)
            c.paint(q - m(0.15), q + m(0.15), y + m(0.20), y + m(0.26), col, 0.9, 0.92)
            c.paint(q + s * m(0.12) - 1.2, q + s * m(0.12) + 1.2, y, y + m(0.58), col, 0.9, 0.92)
    window(c, "hall", transom=1.78)


def paint_lobby(c):
    """Two storeys of lobby at LOBBY_PPM: wide sitting steps climbing to the
    gallery, its railing, lamps hung at three heights; in front the curtain
    wall with the door pair in its middle bay."""
    r = x, y, w, h = ITEMS["lobby"]
    q = LOBBY_PPM

    def U(v):
        return x + v * q

    def V(v):
        return y + v * q
    c.paint(x, x + w, y, y + h, ID_GLASS, 1.0, 0.92, height=0.0)
    c.paint(x, x + w, V(3.62), V(5.75), ID_BACK, 1.06, 0.92)            # the gallery's back wall
    c.paint(x, U(5.4), V(0.55), V(3.20), ID_BACK, 0.80, 0.92)
    for k in range(10):                                                 # its door leaves and lockers
        c.paint(U(0.25 + 0.42 * k), U(0.60 + 0.42 * k), V(0.55), V(2.35),
                (ID_P2, ID_WOOD, ID_P3)[k % 3], 0.62, 0.92)
    for k in range(8):                                                  # the sitting steps
        a, z = 3.3 + 0.52 * k, 0.45 * (k + 1)
        c.paint(U(a), x + w, V(z - 0.45), V(z), ID_WOOD, 0.80 + 0.035 * k, 0.92)
        c.paint(U(a), x + w, V(z - 0.05), V(z), ID_PALE, 0.86, 0.92)
    c.paint(x, U(6.4), V(3.32), V(3.62), ID_PALE, 0.84, 0.92)           # the gallery's edge
    c.paint(x, U(6.4), V(4.52), V(4.58), ID_PALE, 1.0, 0.92)
    for k in range(43):
        c.paint(U(0.15 * k), U(0.15 * k) + 0.7, V(3.62), V(4.52), ID_DARK, 1.2, 0.92)
    for k in range(3):
        c.paint(U(1.0 + 2.2 * k), U(1.95 + 2.2 * k), V(3.62), V(5.55), ID_WOOD, 0.72, 0.92)
    ceiling_lights(c, x, x + w, V(5.95), 6, 0.9, q)
    ceiling_lights(c, x, U(5.6), V(3.06), 5, 0.6, q)
    for k, (u, z) in enumerate(((0.8, 5.0), (2.2, 4.55), (3.6, 5.2), (4.6, 4.7), (5.8, 5.3), (7.2, 5.0))):
        c.paint(U(u) - 0.45, U(u) + 0.45, V(z), y + h, ID_DARK, 1.0, 0.92)
        c.disc(U(u), V(z), 0.19 * q, mid=ID_RLAMP, shade=1.0)
    # the curtain wall
    a, b, top = U(4.0 - LEAF[0] / 2), U(4.0 + LEAF[0] / 2), V(LEAF[1])
    for u in LOBBY_U:
        bar(c, r, U(u) - 0.055 * q, U(u) + 0.055 * q, y - 2, y + h + 2, height=0.045)
    for z in LOBBY_Z:
        bar(c, r, x - 2, x + w + 2, V(z) - 0.05 * q, V(z) + 0.05 * q, height=0.035)
    bar(c, r, x - 2, x + w + 2, top, V(LEAF[1] + 0.13), 1.04, 0.045)
    for p in ((x - 2, x + 0.10 * q, y - 2, y + h + 2), (x + w - 0.10 * q, x + w + 2, y - 2, y + h + 2),
              (x - 2, x + w + 2, y + h - 0.10 * q, y + h + 2), (x - 2, a, y - 2, V(0.12)),
              (b, x + w + 2, y - 2, V(0.12))):
        bar(c, r, *p, height=0.04)
    mid = (a + b) / 2.0
    for p, s in ((a, 1.0), (b, -1.0)):                                  # the leaves
        lo, hi = min(p, mid), max(p, mid)
        for f in ((lo, lo + 0.085 * q, y - 2, top), (hi - 0.085 * q, hi, y - 2, top),
                  (lo, hi, y - 2, V(0.20)), (lo, hi, top - 0.09 * q, top)):
            bar(c, r, *f, shade=1.12, height=0.030)
        g = mid - s * 0.17 * q
        c.paint(g - 0.9, g + 0.9, V(0.72), V(1.72), ID_STEEL, 1.05, 1.0, height=0.07)
        for k in range(4):                                              # the band at eye height
            t = lo + 0.18 * q + k * 0.20 * q
            c.paint(t, t + 2.4, V(1.40), V(1.40) + 2.4, ID_PALE, 1.0, 0.95)
    for t in (a, mid, b):
        c.mul(t - 0.5, t + 0.5, y - 2, top, 0.50, ao=0.7)


def paint_exit(c):
    """A flat steel leaf with a narrow glazed slot."""
    r = x, y, w, h = ITEMS["exit"]
    c.paint(x - 2, x + w + 2, y - 2, y + h + 2, ID_FRAME, 0.95, 1.0, height=0.0)
    a = x + (w - m(EXIT_LEAF[0])) / 2.0
    b, top = a + m(EXIT_LEAF[0]), y + m(EXIT_LEAF[1])
    c.paint(a, b, y - 2, top, ID_DOOR, 1.0, 1.0, height=0.012)
    for p, q in ((a - 0.6, a + 0.4), (b - 0.4, b + 0.6)):
        c.mul(p, q, y - 2, top, 0.55, ao=0.7)
    c.mul(a, b, top - 0.4, top + 0.8, 0.55, ao=0.7)
    c.paint(b - m(0.36), b - m(0.16), y + m(1.15), y + m(1.90), ID_FRAME, 1.1, 1.0, height=0.02)
    c.paint(b - m(0.33), b - m(0.19), y + m(1.18), y + m(1.87), ID_GLASS, 1.0, 0.92, height=0.0)
    c.paint(a + 3, b - 3, y + 1.5, y + m(0.26), ID_STEEL, 0.9, 0.95, height=0.016)
    c.paint(b - m(0.19), b - m(0.06), y + m(1.02), y + m(1.06), ID_STEEL, 1.0, height=0.045)
    c.paint(a + m(0.10), a + m(0.45), top - m(0.12), top - m(0.04), ID_STEEL, 0.9, height=0.04)


# ================================================================ fittings
def paint_sign(c):
    x, y, w, h = SIGN
    c.paint(x - 2, x + w + 2, y - 2, y + h + 2, ID_SIGN, 1.0, 1.0, height=0.0)
    lettering.centred_text(c, SIGN_TEXT, (x + 0.8, y - 1.0, w, h), m(SIGN_CAP), m(SIGN_WEIGHT) + 1.4,
                           None, SIGN_TRACK, shade=0.55, ao=0.7)
    lettering.centred_text(c, SIGN_TEXT, SIGN, m(SIGN_CAP), m(SIGN_WEIGHT), ID_LETTER, SIGN_TRACK,
                           shade=1.0, ao=1.0, height=0.04)


def paint_clock(c):
    """A plain round dial: a dark rim, twelve strokes, two hands at ten past
    ten; no numerals, no name."""
    x, y, w, h = CLOCK
    cx, cy, r = x + w / 2.0, y + h / 2.0, w / 2.0
    c.paint(x - 2, x + w + 2, y - 2, y + h + 2, ID_HAND, 1.2, 1.0, height=0.0)
    c.disc(cx, cy, r - 2.6, mid=ID_DIAL, shade=1.0, ao=1.0, height=-0.004)
    for k in range(12):
        a = np.radians(30.0 * k)
        s, q = np.sin(a), np.cos(a)
        lo = r - (10.5 if k % 3 == 0 else 8.5)
        c.stroke((cx + s * lo, cy + q * lo), (cx + s * (r - 5.5), cy + q * (r - 5.5)),
                 2.4 if k % 3 == 0 else 1.5, mid=ID_HAND, shade=1.0)
    for deg, length, wide in ((305.0, 0.50, 3.0), (60.0, 0.74, 2.2)):
        a = np.radians(deg)
        c.stroke((cx - np.sin(a) * 0.12 * r, cy - np.cos(a) * 0.12 * r),
                 (cx + np.sin(a) * length * r, cy + np.cos(a) * length * r), wide, mid=ID_HAND, shade=1.0)
    c.disc(cx, cy, 2.6, mid=ID_HAND, shade=1.0)


def paint_fittings(c):
    x, y, w, h = LOUVRE
    c.paint(x - 2, x + w + 2, y - 2, y + h + 2, ID_PLANT, 1.0, 1.0, height=0.0)
    n = 13
    for k in range(n):
        q = y + 6.0 + k * (h - 12.0) / n
        c.paint(x - 2, x + w + 2, q, q + 2.3, ID_PLANT, 0.50, 0.6, height=-0.012)
    atlas.paint_patches(c, PATCHES, {
        "blank": (ID_BLANK, 1.0, 0.5), "sill": (ID_FRAME, 1.10, 0.95), "frame": (ID_FRAME, 0.92, 0.8),
        "canopy_top": (ID_FELT, 1.0, 1.0), "column": (ID_COLUMN, 1.0, 1.0),
        "steel": (ID_SHEET, 1.15, 1.0), "sign_side": (ID_SIGN, 1.1, 1.0),
        "clock_side": (ID_HAND, 1.2, 1.0), "plant": (ID_PLANT, 1.0, 1.0),
        "plant_top": (ID_PLANT, 0.92, 1.0), "cowl": (ID_PLANT, 1.15, 1.0),
        "cowl_top": (ID_PLANT, 1.05, 1.0)})


# ================================================================== checks
def check_regions():
    rects = dict(PATCHES)
    rects.update(ITEMS)
    rects.update({"floor_" + k: f.rect for k, f in FLOORS.items()})
    rects.update(clock=CLOCK, louvre=LOUVRE, sign=SIGN)
    bad = atlas.region_problems(rects, ATLAS, bands_top=ROOF_Y0 + ROOF_H)
    if Z_YARD * BOARD_PPM > BOARD_H:
        bad.append("the boards are taller than their band")
    if Z_EAVE > Z2:
        bad.append("the street wall needs a third stretch of brick")
    for k, v in LIGHTS.items():
        if abs(sum(v) - OPENINGS[k][0]) > 1e-6:
            bad.append("the lights of %s do not fill it" % k)
    wide = lettering.text_width(SIGN_TEXT, SIGN_CAP, SIGN_TRACK, SIGN_WEIGHT) + SIGN_WEIGHT
    if wide > SIGN_W - 0.4:
        bad.append("%s is %.2f m wide on a %.2f m board" % (SIGN_TEXT, wide, SIGN_W))
    if bad:
        raise ValueError("atlas layout: " + "; ".join(bad))


def weather(c):
    """Where the weather goes; scripts/weathering.py says what it looks like.
    Only the brick's rows under BRICK_UP lie at one height on every wall."""
    w = weathering.Weather(c, clean=PANES + (ID_LETTER, ID_DIAL, ID_HAND),
                           steel=(ID_SHEET, ID_FELT, ID_FRAME, ID_STEEL, ID_DOOR, ID_SIGN, ID_PLANT))
    w.grime()
    w.fade((ID_BOARD, ID_VENT), amount=0.10)
    w.fade((ID_SHEET, ID_DOOR), amount=0.04)
    w.plinth(0, ATLAS, BRICK_Y0, BRICK_Y0 + PLINTH_PX, (ID_PLINTH,))
    w.splash(0, ATLAS, BRICK_Y0 + PLINTH_PX, BRICK_Y0 + BRICK_UP, BRICKS, amount=0.14, fall=0.10,
             specks=0.10, speck_fall=0.12)
    w.bloom(0, ATLAS, BRICK_Y0 + PLINTH_PX, BRICK_Y0 + BRICK_H + 3, BRICKS, amount=0.10)
    foot = BOARD_Y0 + Z_SKIRT * BOARD_PPM
    w.plinth(0, ATLAS, BOARD_Y0, foot, (ID_PLINTH,), ppm=BOARD_PPM)
    w.splash(0, ATLAS, foot, foot + 2.0 * BOARD_PPM, (ID_BOARD,), amount=0.20, fall=0.30,
             specks=0.0, ppm=BOARD_PPM)
    w.roof(0, ATLAS, ROOF_Y0, ROOF_H, SLOPE_Y, (ID_FELT,))
    w.add("G", 0, ATLAS, ROOF_Y0 - 3, ROOF_Y0 + ROOF_H + 3, lambda Y, X, nz: 0.14 * atlas.smoothstep(
        0.6, 1.0, nz("big")), (ID_FELT,))
    w.runs(0, ATLAS, FASCIA_Y0 - 3, FASCIA_Y0 + FASCIA_H + 3, (ID_SHEET,), 0.12, fall=16.0)
    w.runs(0, ATLAS, GUTTER_Y0 - 3, GUTTER_Y0 + FASCIA_H + 3, (ID_SHEET,), 0.12, fall=16.0)
    x, y, rw, rh = ITEMS["exit"]
    w.door(x, x + rw, y, y + rh, (ID_DOOR,), handle=(x + rw - m(0.22), y + m(1.04)))
    for f in FLOORS.values():
        DF.weather(w, f, ID_FLOOR)
    return w


# ================================================================ resolving
def paint(ss=atlas.SS):
    """Paint once: ids, shade, AO and height. Colour comes later, per variant."""
    check_regions()
    c = atlas.Canvas(ATLAS, ss, PPM)
    for fn in (paint_brick, paint_boards, paint_fascia, paint_roof):
        fn(c)
    c.check_bands(BAND_IDS)
    for fn in (paint_lobby, paint_rooms, paint_hall, paint_exit, paint_sign, paint_clock,
               paint_fittings):
        fn(c)
    for f in FLOORS.values():
        DF.paint(c, f, ID_FLOOR)

    free = ~np.isin(c.mid, PANES)
    wear = 1.0 + 0.020 * atlas.noise(c, 3, 40.0) + 0.010 * atlas.noise(c, 4, 8.0)
    c.shade[free] *= wear[free]
    pores = atlas.noise(c, 9, 0.8)
    mineral = np.isin(c.mid, (ID_PLINTH, ID_FELT) + BRICKS)
    c.shade[mineral] *= 1.0 + 0.03 * pores[mineral]
    c.height[mineral] += 0.0003 * pores[mineral]
    grain = atlas.noise(c, 21, 0.7, 18.0)
    wood = np.isin(c.mid, WOODS)
    c.shade[wood] *= 1.0 + 0.055 * grain[wood]
    DF.grain(c, ID_FLOOR, pores)
    weather(c)
    c.pad()
    return c


def lut(variant):
    pal = VARIANTS[variant]
    t = np.zeros((256, 3), np.float32)
    for i, col in FIXED.items():
        t[i] = col
    for i, key in ((ID_BRICK, "brick"), (ID_BRICK2, "brick2"), (ID_MORTAR, "mortar"),
                   (ID_BOARD, "board"), (ID_VENT, "board")):
        t[i] = pal[key]
    return t


def export(out_dir, ss=atlas.SS):
    os.makedirs(out_dir, exist_ok=True)
    c = paint(ss)
    cav = atlas.cavity(c, radius_px=1.5, depth_m=0.012)
    c.weather.dust(cav, (ID_FELT,) + BRICKS, amount=0.10)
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
        print("%s: panes sRGB mean %.1f" % (v, rgb[cover >= 0.999].mean()))
    return written


if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    if len(sys.argv) > 1 and sys.argv[1] == "export":
        for p in export(os.path.join(here, "export")):
            print(p)
    else:
        print(__doc__)
