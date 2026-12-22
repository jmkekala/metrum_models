# SPDX-License-Identifier: GPL-3.0-or-later

"""Albedo, ORM, normal and emission atlas for liikenneasema_kahvio_lataus, and
the layout build.py maps into.

build.py imports the levels, openings and region rects from here, so the pixel
layout and the UVs cannot drift apart. Importing this module only defines those
constants; the painting runs when paint() is called and is rasterised by
scripts/atlas.py (numpy and scipy; Pillow to save).

    python3 facade_atlas.py export      # writes every map into ./export

A trim sheet, rows from the bottom:

    y    3 ..  310   WALL    plinth, sheet cassettes and the parapet's flashing,
                             V is height from the ground
    y  321 ..  424   BATTEN  the upright battens over the shopfront, 3.2-4.8 m up
    y  435 ..  473   FASCIA  the canopy's edge; the columns run along it on end
    y  484 .. 1022   unique  entrance, cafe and shop glazing, the canopy's soffit
                             (a quarter of it at 32 px/m, mirrored) and top, the
                             shop's roof (both at 16 px/m), service door, power
                             cabinets, sign, pump, payment post, charging post,
                             island top (a half, mirrored), number plates, louvre,
                             floor slabs and flat patches

Each band spans the full width and tiles in U.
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

ASSET = "liikenneasema_kahvio_lataus"
ATLAS = 1024
PPM = 64.0

# ------------------------------------------------------------ levels, metres
Z_PLINTH = 0.25
Z_HEAD = 3.20                   # the shopfront's head; battens above it
Z_TOP = 4.80                    # the parapet
Z_DECK = 4.35
PARAPET = 0.30
SOFFIT_Z, FASCIA_Z, CANOPY_Z = 4.80, 5.00, 5.60
SHOP_X, SHOP_D = 18.0, 11.0     # the shop's plan
CAN_X, CAN_D = 19.0, 14.0       # the canopy's
FOLD = 0.35                     # the soffit's edge folds up to the fascia over this
RIM = 0.20                      # the canopy's edge round its top

# ------------------------------------------------------------------ openings
SILL = 0.30
OPENINGS = {"cafe": (6.40, Z_HEAD - SILL), "shop": (6.40, Z_HEAD - SILL),
            "entrance": (3.60, Z_HEAD), "service": (1.20, 2.25)}
MODULE = 1.60                   # the glazing's mullions
GLASS_D = 0.15
DOOR_D = {"entrance": 0.30, "service": 0.15}
LEAF = (2.00, 2.30)             # the sliding pair's clear opening
SERVICE_LEAF = (1.00, 2.10)

SIGN_W, SIGN_H = 4.80, 1.10
SIGN_TEXT, SIGN_CAP, SIGN_WEIGHT, SIGN_TRACK = "KAHVIO", 0.72, 0.105, 0.30
CAB_W, CAB_D, CAB_H, CAB_HEAD = 3.00, 0.90, 2.20, 0.46
CAB_TEXT, CAB_CAP, CAB_WEIGHT = "LATAUS", 0.28, 0.042
CAB_SHIFT = 0.92
PUMP_W, PUMP_D, PUMP_H = 0.92, 0.50, 2.00      # a hose tower beside a lower cabinet
TOWER_W, PUMP_LOW = 0.42, 1.40
HOSES = 4
PAY_W, PAY_D, PAY_H = 0.35, 0.26, 1.45
POST_W, POST_H = 0.30, 2.10
ISLE_X, ISLE_D, ISLE_H = 5.00, 1.20, 0.15
PLATE = 0.40                    # the island's number on its column

# --------------------------------------------------------------- atlas bands
WALL_Y0, WALL_H = 3.0, Z_TOP * PPM                       # 307.2
BAT_Y0, BAT_H = 321.0, (Z_TOP - Z_HEAD) * PPM            # 102.4
FAS_Y0, FAS_H = 435.0, (CANOPY_Z - FASCIA_Z) * PPM       # 38.4
FLASH = 0.14                    # the parapet's flashing, at the top of both wall bands

U1, U2 = 484.0, 702.0           # the unique regions' two shelves


def m(v):
    """Metres -> pixels."""
    return v * PPM


def _at(x, y, kind):
    return (x, y, m(OPENINGS[kind][0]), m(OPENINGS[kind][1]))


ITEMS = {"entrance": _at(4.0, U1, "entrance"), "cafe": _at(243.0, U1, "cafe"),
         "shop": _at(4.0, U2, "shop"), "service": _at(920.0, 876.0, "service")}
SOF_PPM, ROOF_PPM = 32.0, 16.0
SOFFIT = (662.0, U1, (CAN_X / 2.0 - FOLD) * SOF_PPM, (CAN_D / 2.0 - FOLD) * SOF_PPM)
CAN_TOP = (422.0, U2, (CAN_X - 2 * RIM) * ROOF_PPM, (CAN_D - 2 * RIM) * ROOF_PPM)
ROOF = (728.0, U2, (SHOP_X - 2 * PARAPET) * ROOF_PPM, (SHOP_D - 2 * PARAPET) * ROOF_PPM)
CABINET = (724.0, 876.0, m(CAB_W), m(CAB_H))
SIGN = (4.0, 898.0, m(SIGN_W), m(SIGN_H))
PUMP = (319.0, 893.0, m(PUMP_W), m(PUMP_H))
PUMP_END = (384.0, 893.0, m(PUMP_D), m(PUMP_H))
PAY = (586.0, 926.0, m(PAY_W), m(PAY_H))
POST = (962.0, U1, m(POST_W), m(POST_H))
ISLE = (422.0, 926.0, m(ISLE_X / 2.0), m(ISLE_D))
INLAY = (566.0, 680.0, m(0.60), 8.0)         # across a column's broad face: sheet, inlay, sheet
LOUVRE_W, LOUVRE_H = 1.20, 0.60
LOUVRE = (616.0, 926.0, m(LOUVRE_W), m(LOUVRE_H))
PLATES = [(4.0 + 32.0 * k, 976.0, m(PLATE), m(PLATE)) for k in range(4)]
FLOORS = {"entrance": DF.Floor(243.0, 676.0, OPENINGS["entrance"][0], DOOR_D["entrance"]),
          "service": DF.Floor(480.0, 676.0, OPENINGS["service"][0], DOOR_D["service"])}
# each patch in the middle of a 16 px cell of its own, on that mip's grid
PATCHES = {name: (148.0 + 16.0 * (i % 10), 980.0 + 16.0 * (i // 10), 8.0, 8.0)
           for i, name in enumerate((
               "blank", "sill", "frame", "cope", "upstand", "eave_top", "trim", "rim",
               "rim_in", "fold", "kerb", "steel", "dark", "cabinet", "plant", "plant_top",
               "hose", "body", "sign_side", "batten"))}
LAMPS_U, LAMPS_V = (1.5, 4.5, 7.5), (1.3, 5.4)      # the soffit's lights, m from its middle
LAMP = 0.42
COL_U, COL_V = 4.5, 3.85        # a column, m from the canopy's middle
COL_W, COL_D = 0.60, 0.40
DRAINS = ((3.2, 3.4), (14.2, 3.4))                   # the shop roof's, m from its corner
PADS = (0.8, 1.4, 11.6)         # the walkway: its first x, y and last x on the roof, m

# ---------------------------------------------------------- material ids
(ID_BLANK, ID_PLINTH, ID_WALL, ID_BATTEN, ID_GAP, ID_TRIM, ID_FLASH, ID_FRAME, ID_GLASS,
 ID_FELT, ID_MEMB, ID_SOFFIT, ID_LAMP, ID_KERB, ID_STEEL, ID_DARK, ID_BODY, ID_SCREEN,
 ID_INK, ID_LETTER, ID_LETTER_C, ID_SIGN, ID_CAB, ID_DOOR, ID_FLOOR, ID_RUBBER, ID_PAD,
 ID_SHELF, ID_WOOD, ID_BACK, ID_RLAMP, ID_G1, ID_G2, ID_G3, ID_G4, ID_G5) = range(36)
GRADES = (ID_DARK, ID_BODY, ID_STEEL, ID_RUBBER)             # the nozzles' collars
GOODS = (ID_G1, ID_G2, ID_G3, ID_G4, ID_G5)
ROOM = (ID_SHELF, ID_WOOD, ID_BACK, ID_RLAMP) + GOODS       # what stands behind the glass
PANES = (ID_GLASS,) + ROOM
SURFACE = {
    ID_BLANK: (0.95, 0.0), ID_PLINTH: (0.90, 0.0), ID_WALL: (0.46, 0.0),
    ID_BATTEN: (0.72, 0.0), ID_GAP: (0.92, 0.0), ID_TRIM: (0.40, 0.0), ID_FLASH: (0.44, 0.0),
    ID_FRAME: (0.42, 0.0), ID_FELT: (0.93, 0.0), ID_MEMB: (0.70, 0.0), ID_SOFFIT: (0.48, 0.0),
    ID_LAMP: (0.30, 0.0), ID_KERB: (0.88, 0.0), ID_STEEL: (0.38, 0.75), ID_DARK: (0.55, 0.0),
    ID_BODY: (0.38, 0.0), ID_SCREEN: (0.16, 0.0), ID_INK: (0.50, 0.0), ID_LETTER: (0.40, 0.0),
    ID_LETTER_C: (0.40, 0.0), ID_SIGN: (0.45, 0.0), ID_CAB: (0.44, 0.0), ID_DOOR: (0.46, 0.0),
    ID_FLOOR: DF.SURFACE, ID_RUBBER: (0.70, 0.0), ID_PAD: (0.90, 0.0),
}
SURFACE.update({i: (glazing.ROUGHNESS, 0.0) for i in PANES})

# -------------------------------------------------------------- palettes
VARIANTS = {
    "graphite_white": {"wall": (62, 65, 69), "batten": (84, 85, 85), "trim": (218, 218, 213),
                       "door": (74, 77, 81)},
    "bronze_grey": {"wall": (92, 77, 64), "batten": (116, 97, 79), "trim": (178, 178, 173),
                    "door": (84, 71, 60)},
    "larch_graphite": {"wall": (72, 72, 71), "batten": (168, 124, 82), "trim": (84, 86, 89),
                       "door": (78, 78, 77)},
    "burgundy_light_grey": {"wall": (84, 45, 46), "batten": (98, 56, 56),
                            "trim": (200, 200, 196), "door": (84, 50, 51)},
}
DEFAULT_VARIANT = "graphite_white"
FIXED = {
    ID_GLASS: glazing.BASE, ID_BLANK: (52, 52, 52), ID_PLINTH: (126, 125, 121),
    ID_GAP: (30, 30, 31), ID_FRAME: (92, 94, 96), ID_FELT: (84, 84, 84),
    ID_MEMB: (164, 165, 162), ID_SOFFIT: (214, 214, 209), ID_LAMP: (232, 230, 222),
    ID_KERB: (150, 148, 142), ID_STEEL: (150, 152, 153), ID_DARK: (58, 60, 62),
    ID_BODY: (204, 205, 202), ID_SCREEN: (38, 42, 46), ID_INK: (52, 54, 56),
    ID_LETTER: (226, 222, 210), ID_LETTER_C: (218, 224, 228), ID_SIGN: (46, 47, 49),
    ID_CAB: (186, 188, 187), ID_FLOOR: DF.COLOUR, ID_RUBBER: (36, 36, 37),
    ID_PAD: (120, 120, 117),
    ID_SHELF: (44, 44, 44), ID_WOOD: (104, 84, 62), ID_BACK: (77, 71, 62),
    ID_RLAMP: (176, 170, 156), ID_G1: (116, 109, 93), ID_G2: (108, 66, 54),
    ID_G3: (76, 90, 72), ID_G4: (74, 84, 100), ID_G5: (120, 100, 64),
}
LIT_FACTOR = (1.0, 0.94, 0.82)
# glazing and the room behind it neutral, a level each; lamps and letters coloured
EMIT = {ID_GLASS: (176, 176, 176), ID_BACK: (212, 212, 212), ID_SHELF: (52, 52, 52),
        ID_WOOD: (112, 112, 112), ID_RLAMP: (255, 255, 255), ID_G1: (176, 176, 176),
        ID_G2: (88, 88, 88), ID_G3: (100, 100, 100), ID_G4: (92, 92, 92),
        ID_G5: (144, 144, 144),
        ID_LAMP: (255, 243, 210), ID_LETTER: (255, 240, 204), ID_LETTER_C: (206, 234, 255)}
BAND_IDS = {
    "WALL": ((0, 313), {ID_PLINTH, ID_WALL, ID_FLASH}),
    "BATTEN": ((318, 427), {ID_BATTEN, ID_GAP, ID_FLASH}),
    "FASCIA": ((432, 477), {ID_TRIM}),
}


# =================================================================== bands
def flashing(c, y0, y1):
    """The parapet's folded flashing, 2 m lengths, a drip along its foot."""
    a = y1 - m(FLASH)
    c.paint(0, ATLAS, a, y1 + 3, ID_FLASH, 1.0, 1.0, height=0.012)
    c.mul(0, ATLAS, a - 1.4, a, 0.62, ao=0.7)
    for k in range(8):
        c.mul(k * 128.0, k * 128.0 + 0.9, a, y1 + 3, 0.72, ao=0.8)


def paint_wall(c):
    """A cast plinth, then flat sheet cassettes 3.2 x 0.6 m in courses, their
    open joints 20 mm wide, each a hair off its neighbours in tone."""
    top = WALL_Y0 + m(Z_PLINTH)
    c.paint(0, ATLAS, WALL_Y0 - 3, top, ID_PLINTH, 1.0, 1.0, height=0.0)
    c.paint(0, ATLAS, top, WALL_Y0 + WALL_H + 3, ID_WALL, 1.0, 1.0, height=0.020)
    sy, sx, Y, X = c.field(0, ATLAS, top, WALL_Y0 + WALL_H + 3)
    z = (Y - WALL_Y0) / PPM - Z_PLINTH
    course = np.floor(z / 0.60).astype(np.int64)
    w = m(3.2)
    col = np.floor(X / w).astype(np.int64)
    c.shade[sy, sx] = 0.95 + 0.10 * atlas.hash_unit(course, col % 5, 71)
    for k in range(1, 8):
        y = top + k * m(0.60)
        c.mul(0, ATLAS, y - 0.7, y + 0.7, 0.50, ao=0.6)
        c.lift(0, ATLAS, y - 0.7, y + 0.7, -0.020)
    for k in range(5):
        c.mul(k * w, k * w + 1.4, top, WALL_Y0 + WALL_H + 3, 0.50, ao=0.6)
        c.lift(k * w, k * w + 1.4, top, WALL_Y0 + WALL_H + 3, -0.020)
    c.mul(0, ATLAS, top - 1.6, top, 0.70, ao=0.70)
    flashing(c, WALL_Y0, WALL_Y0 + WALL_H)


def paint_battens(c):
    """Upright battens 85 mm wide on a 125 mm pitch over a black membrane."""
    y0, y1 = BAT_Y0 - 3, BAT_Y0 + BAT_H + 3
    c.paint(0, ATLAS, y0, y1, ID_GAP, 1.0, 0.55, height=0.0)
    sy, sx, Y, X = c.field(0, ATLAS, y0, y1)
    k = np.floor(X / 8.0).astype(np.int64)
    t = X - 8.0 * k
    on = (t >= 1.2) & (t < 6.8)
    c.mid[sy, sx] = np.where(on, ID_BATTEN, ID_GAP)
    c.shade[sy, sx] = np.where(on, 0.88 + 0.20 * atlas.hash_unit(k, 37, 5), 1.0)
    c.ao[sy, sx] = np.where(on, 1.0, 0.55)
    c.height[sy, sx] = 0.028 * np.clip(np.minimum(t - 1.0, 7.0 - t), 0.0, 1.0)
    c.mul(0, ATLAS, y0, BAT_Y0 + 1.6, 0.72, ao=0.75)
    flashing(c, BAT_Y0, BAT_Y0 + BAT_H)


def paint_fascia(c):
    """Smooth sheet in 4 m lengths over a rolled lower edge, a shadow line
    between them; the columns' narrow sides wear the smooth part on end."""
    y0, y1 = FAS_Y0, FAS_Y0 + FAS_H
    c.paint(0, ATLAS, y0 - 3, y1 + 3, ID_TRIM, 0.97, 1.0, height=0.0)
    c.paint(0, ATLAS, y0 - 3, y0 + m(0.15), ID_TRIM, 1.05, 1.0, height=0.012)
    c.mul(0, ATLAS, y0 + m(0.15), y0 + m(0.15) + 1.5, 0.62, ao=0.7)
    for k in range(4):
        c.mul(k * 256.0, k * 256.0 + 1.0, y0 - 3, y1 + 3, 0.72, ao=0.8)
        c.lift(k * 256.0, k * 256.0 + 1.0, y0 - 3, y1 + 3, -0.006)


# ================================================================ openings
def frame(c, rect, shade=1.0):
    x, y, w, h = rect
    c.paint(x - 2, x + w + 2, y - 2, y + h + 2, ID_FRAME, shade, 1.0, height=0.0)


def pane(c, x0, x1, y0, y1):
    c.paint(x0, x1, y0, y1, ID_GLASS, 1.0, 0.92, height=0.0)


def goods_row(c, x0, x1, y0, h, seed):
    """One shelf's goods in facings of a kind: wide packets, tall bottles with
    gaps between, stacked tins, low boxes; now and then a bare stretch."""
    rs = np.random.RandomState(seed)
    x = x0
    while x < x1 - 2.0:
        kind = GOODS[rs.randint(len(GOODS))]
        form = rs.choice((0, 0, 1, 2, 3, 3, 4))
        run = min(x1, x + rs.uniform(9.0, 22.0))
        shade = rs.uniform(0.70, 1.0)
        if form == 0:                                       # one display box
            c.paint(x, run - 1.0, y0, y0 + 0.62 * h, kind, shade, 0.92)
            c.paint(x + 1.5, run - 2.5, y0 + 0.30 * h, y0 + 0.46 * h, ID_G1, 0.85, 0.92)
        elif form == 1:                                     # bottles
            q = x
            while q < run - 2.0:
                c.paint(q, q + 1.7, y0, y0 + 0.60 * h, kind, shade, 0.92)
                c.paint(q + 0.5, q + 1.2, y0 + 0.60 * h, y0 + 0.86 * h, kind, shade * 0.9, 0.92)
                q += 2.6
        elif form in (2, 3):                                # packets, two high or one
            n = 2 if form == 2 else 1
            q, wide = x, rs.uniform(5.0, 9.5)
            top = 0.80 if n == 2 else rs.uniform(0.45, 0.78)
            c.paint(x, run - 0.6, y0, y0 + top * h, kind, shade, 0.92)
            while q + wide < run - 2.0:                     # a thin seam between two packets
                q += wide
                c.paint(q - 0.3, q + 0.3, y0, y0 + top * h, kind, shade * 0.72, 0.92)
            if n == 2:
                c.paint(x, run - 0.6, y0 + 0.39 * h, y0 + 0.43 * h, kind, shade * 0.72, 0.92)
        x = run + rs.uniform(0.3, 1.5)


def shelving(c, x0, x1, y0, y1, n, seed):
    """A shop's shelving unit of *n* shelves: a pale back in its own shade,
    goods on each shelf behind a light price rail, dark uprights every metre."""
    c.paint(x0, x1, y0, y1, ID_BACK, 0.62, 0.92)
    step = (y1 - y0) / n
    for k in range(n):
        c.paint(x0, x1, y0 + k * step, y0 + k * step + 1.6, ID_G1, 0.92, 0.92)
        goods_row(c, x0 + 1, x1 - 1, y0 + k * step + 1.6, step - 2.0, 7 * seed + k)
    bays = max(1, int(round((x1 - x0) / m(1.0))))
    for k in range(bays + 1):
        q = x0 + k * (x1 - x0 - 1.4) / bays
        c.paint(q, q + 1.4, y0, y1 + 1.0, ID_SHELF, 1.0, 0.92)


def ceiling_lights(c, x0, x1, y, n, w=0.8):
    for k in range(n):
        q = x0 + (k + 0.5) * (x1 - x0) / n
        c.paint(q - m(w) / 2.0, q + m(w) / 2.0, y, y + 1.8, ID_RLAMP, 1.0, 0.92)


def mullions(c, rect, transom=2.30 - SILL):
    """The glazing's grid over the room painted first: a frame round it,
    uprights on the module, a thin transom level with the door's head."""
    x, y, w, h = rect
    e = m(0.06)
    parts = [(x - 2, x + w + 2, y - 2, y + e), (x - 2, x + w + 2, y + h - e, y + h + 2)]
    n = int(round(w / m(MODULE)))
    for k in range(n + 1):
        parts.append((x + k * m(MODULE) - m(0.035), x + k * m(MODULE) + m(0.035), y - 2, y + h + 2))
    parts += [(x - 2, x + e, y - 2, y + h + 2), (x + w - e, x + w + 2, y - 2, y + h + 2)]
    parts.append((x - 2, x + w + 2, y + m(transom), y + m(transom) + m(0.05)))
    for x0, x1, y0, y1 in parts:
        c.paint(max(x0, x - 2), min(x1, x + w + 2), y0, y1, ID_FRAME, 1.0, 1.0, height=0.018)


def paint_shop(c):
    """The food shop: a lit back wall of full shelves, two low gondolas in
    front of it, a chilled cabinet with its own light at one end."""
    x, y, w, h = ITEMS["shop"]
    pane(c, x, x + w, y, y + h)
    c.paint(x, x + w, y + m(0.85), y + m(2.62), ID_BACK, 1.0, 0.92)
    ceiling_lights(c, x, x + w, y + m(2.70), 5)
    shelving(c, x + m(0.10), x + m(4.70), y + m(0.62), y + m(1.98), 4, 11)
    # the chilled cabinet: a bright header, taller, three doors
    a, b = x + m(4.90), x + m(6.32)
    c.paint(a, b, y + m(0.10), y + m(2.02), ID_SHELF, 1.0, 0.92)
    c.paint(a, b, y + m(1.86), y + m(2.02), ID_RLAMP, 0.95, 0.92)
    for k in range(3):
        d = (b - a) / 3.0
        for r in range(4):
            goods_row(c, a + k * d + 1.4, a + (k + 1) * d - 1.0, y + m(0.20) + r * m(0.41),
                      m(0.36), 60 + 5 * k + r)
    for x0, x1, seed in ((0.35, 2.55, 31), (2.95, 4.55, 41)):
        shelving(c, x + m(x0), x + m(x1), y + m(0.02), y + m(1.02), 3, seed)
    mullions(c, ITEMS["shop"])


def paint_cafe(c):
    """The cafe: a counter with a lit menu board and a glass case of pastries
    behind, pendant lamps, and tables with chairs along the window."""
    x, y, w, h = ITEMS["cafe"]
    pane(c, x, x + w, y, y + h)
    c.paint(x, x + w, y + m(0.95), y + m(2.62), ID_BACK, 1.0, 0.92)
    ceiling_lights(c, x, x + w, y + m(2.72), 4)
    for k in range(3):                                     # menu boards, no writing
        q = x + m(3.55 + 0.92 * k)
        c.paint(q, q + m(0.82), y + m(1.62), y + m(2.10), ID_SHELF, 1.0, 0.92)
        for r in range(4):
            c.paint(q + 3, q + m(0.35 + 0.35 * atlas.hash_unit(k, r, 9)), y + m(1.70) + r * 6.0,
                    y + m(1.70) + r * 6.0 + 1.6, ID_G1, 0.9, 0.92)
    c.paint(x + m(3.35), x + m(6.32), y + m(0.05), y + m(0.88), ID_WOOD, 1.0, 0.92)
    c.paint(x + m(3.30), x + m(6.32), y + m(0.88), y + m(0.93), ID_G1, 1.0, 0.92)
    c.paint(x + m(3.60), x + m(5.00), y + m(0.93), y + m(1.30), ID_SHELF, 1.3, 0.92)
    for r in range(2):
        goods_row(c, x + m(3.64), x + m(4.96), y + m(0.95) + r * 11.0, 8.0, 80 + r)
    c.paint(x + m(5.35), x + m(5.95), y + m(0.93), y + m(1.40), ID_G4, 0.7, 0.92)   # the machine
    for q in (0.75, 1.75, 2.75):                           # pendants over the tables
        c.paint(x + m(q) - 0.5, x + m(q) + 0.5, y + m(1.98), y + m(2.75), ID_SHELF, 1.0, 0.92)
        c.disc(x + m(q), y + m(1.92), m(0.13), mid=ID_RLAMP, shade=1.0)
    for q in (0.75, 2.45):
        t = x + m(q)
        c.paint(t - m(0.40), t + m(0.40), y + m(0.42), y + m(0.47), ID_WOOD, 1.25, 0.92)
        c.paint(t - 1.2, t + 1.2, y, y + m(0.42), ID_SHELF, 1.0, 0.92)
        for s in (-1.0, 1.0):
            a = t + s * m(0.58)
            c.paint(a - m(0.17), a + m(0.17), y + m(0.14), y + m(0.20), ID_WOOD, 0.9, 0.92)
            b = a + s * m(0.15)
            c.paint(b - m(0.03), b + m(0.03), y, y + m(0.62), ID_WOOD, 0.9, 0.92)
    mullions(c, ITEMS["cafe"])


def paint_entrance(c):
    """A sliding pair in a glazed screen: a side light each side, the drive's
    housing across the head, a clear light over it."""
    x, y, w, h = ITEMS["entrance"]
    frame(c, ITEMS["entrance"])
    mid, top = x + w / 2.0, y + m(LEAF[1])
    a, b = mid - m(LEAF[0]) / 2.0, mid + m(LEAF[0]) / 2.0
    panes = [(x + m(0.07), a - m(0.05), y + m(0.12), top - m(0.02)),
             (b + m(0.05), x + w - m(0.07), y + m(0.12), top - m(0.02))]
    leaves = [(a + m(0.06), mid - m(0.05), y + m(0.12), top - m(0.06)),
              (mid + m(0.05), b - m(0.06), y + m(0.12), top - m(0.06))]
    head = [(x + m(0.07), mid - m(0.03), top + m(0.22), y + h - m(0.07)),
            (mid + m(0.03), x + w - m(0.07), top + m(0.22), y + h - m(0.07))]
    for k, r in enumerate(panes + leaves + head):
        pane(c, *r)
    for r in panes + leaves:                               # the aisle seen through it
        c.paint(r[0], r[1], y + m(1.02), y + m(2.05), ID_BACK, 1.0, 0.92)
    for k, r in enumerate(panes):
        shelving(c, r[0] + 1, r[1] - 1, y + m(0.30), y + m(1.62), 4, 21 + 9 * k)
    shelving(c, a + m(0.25), mid - m(0.12), y + m(0.62), y + m(1.40), 3, 51)
    c.paint(mid + m(0.12), b - m(0.10), y + m(0.55), y + m(1.02), ID_WOOD, 1.0, 0.92)
    for r in head:
        ceiling_lights(c, r[0], r[1], y + m(2.72), 2, 0.6)
    c.paint(x, x + w, top, top + m(0.18), ID_FRAME, 1.08, 1.0, height=0.035)
    c.mul(x, x + w, top - 1.0, top, 0.6, ao=0.7)
    for q in (a, mid, b):
        c.mul(q - 0.6, q + 0.6, y - 2, top, 0.55, ao=0.7)
    for r in leaves:                                       # the band at eye height
        for k in range(5):
            q = r[0] + (k + 0.5) * (r[1] - r[0]) / 5.0
            c.paint(q - 1.6, q + 1.6, y + m(1.42), y + m(1.42) + 3.0, ID_G1, 1.0, 0.92)


def paint_service(c):
    """A flat steel leaf in its frame, a closer's box and a kick plate."""
    x, y, w, h = ITEMS["service"]
    frame(c, ITEMS["service"], 0.92)
    a = x + (w - m(SERVICE_LEAF[0])) / 2.0
    b, top = a + m(SERVICE_LEAF[0]), y + m(SERVICE_LEAF[1])
    c.paint(a, b, y - 2, top, ID_DOOR, 1.0, 1.0, height=0.012)
    for p, q in ((a - 0.6, a + 0.4), (b - 0.4, b + 0.6)):
        c.mul(p, q, y - 2, top, 0.55, ao=0.7)
    c.mul(a, b, top - 0.4, top + 0.8, 0.55, ao=0.7)
    c.paint(a + 3, b - 3, y + 1.5, y + m(0.28), ID_STEEL, 0.9, 0.95, height=0.016)
    c.paint(b - m(0.17), b - m(0.05), y + m(1.02), y + m(1.06), ID_STEEL, 1.0, height=0.045)
    c.paint(a + m(0.10), a + m(0.45), top - m(0.12), top - m(0.04), ID_STEEL, 0.9, height=0.04)


# ===================================================================== canopy
def paint_soffit(c):
    """A quarter of the soffit from the canopy's middle out: pressed strips
    200 mm wide, square recessed lights over the lanes, a shade round the
    column."""
    x, y, w, h = SOFFIT
    q = SOF_PPM
    c.paint(x - 3, x + w + 3, y - 3, y + h + 3, ID_SOFFIT, 1.0, 0.92, height=0.0)
    sy, sx, Y, X = c.field(x - 3, x + w + 3, y - 3, y + h + 3)
    seam = np.abs(((Y - y) / q + 0.10) % 0.20 - 0.10) < 0.014       # 200 mm strips
    c.shade[sy, sx] = np.where(seam, 0.80, 1.0)
    c.height[sy, sx] = np.where(seam, -0.008, 0.0)
    for u in LAMPS_U:
        for v in LAMPS_V:
            s = LAMP * q / 2.0
            cx, cy = x + u * q, y + v * q
            c.paint(cx - s - 1.0, cx + s + 1.0, cy - s - 1.0, cy + s + 1.0, ID_DARK, 1.6, 0.9,
                    height=0.0)
            c.paint(cx - s, cx + s, cy - s, cy + s, ID_LAMP, 1.0, 1.0, height=0.0)
    sy, sx, Y, X = c.field(x - 3, x + w + 3, y - 3, y + h + 3)
    dx = np.clip(np.abs((X - x) / q - COL_U) - COL_W / 2.0, 0.0, None)
    dy = np.clip(np.abs((Y - y) / q - COL_V) - COL_D / 2.0, 0.0, None)
    near = np.exp(-np.hypot(dx, dy) / 0.22)
    c.shade[sy, sx] *= 1.0 - 0.10 * near
    c.ao[sy, sx] *= 1.0 - 0.25 * near


def drain(c, cx, cy, q, stain=1.5):
    """A roof drain at (cx, cy): a sump, its grating, dirt drawn round it."""
    sy, sx, Y, X = c.field(cx - 3 * stain * q, cx + 3 * stain * q, cy - 3 * stain * q,
                           cy + 3 * stain * q)
    d = np.hypot(X - cx, Y - cy) / q
    c.shade[sy, sx] *= 1.0 - 0.16 * np.exp(-(d / stain) ** 2)
    c.disc(cx, cy, 0.34 * q, mid=ID_PAD, shade=0.72, ao=0.8, height=-0.01)
    c.disc(cx, cy, 0.20 * q, mid=ID_DARK, shade=0.8, ao=0.7, height=0.03)


def paint_canopy_top(c):
    """The canopy's membrane: 1.5 m sheets the short way, welded laps, falls
    to a drain over each column, patches where the lights' cables come up."""
    x, y, w, h = CAN_TOP
    q = ROOF_PPM
    c.paint(x - 3, x + w + 3, y - 3, y + h + 3, ID_MEMB, 1.0, 1.0, height=0.0)
    sy, sx, Y, X = c.field(x - 3, x + w + 3, y - 3, y + h + 3)
    u, v = (X - x) / q, (Y - y) / q
    sheet = np.floor(u / 1.55).astype(np.int64)
    end = v - 13.6 * (0.35 + 0.3 * (sheet % 2))
    lap = ((u - 1.55 * sheet) < 0.09) | (np.abs(end) < 0.045)
    c.shade[sy, sx] = (0.95 + 0.07 * atlas.hash_unit(sheet, end > 0, 17)) * np.where(lap, 0.84, 1.0)
    c.height[sy, sx] = np.where(lap, 0.003, 0.0)
    mx, my = x + w / 2.0, y + h / 2.0
    for s in (-1.0, 1.0):
        # the valley between the falls, a pair of drains in each
        c.mul(x, x + w, my + s * COL_V * q - 0.8, my + s * COL_V * q + 0.8, 0.90)
        for t in (-1.0, 1.0):
            drain(c, mx + t * (COL_U + 0.9) * q, my + s * COL_V * q, q)
            a, b = mx + t * (COL_U - 1.2) * q, my + s * COL_V * q + 0.9 * q
            c.paint(a - 0.35 * q, a + 0.35 * q, b - 0.25 * q, b + 0.25 * q, ID_MEMB, 0.80, 0.95,
                    height=0.004)
    edge = np.minimum(np.minimum(X - x, x + w - X), np.minimum(Y - y, y + h - Y)) / q
    c.shade[sy, sx] *= 1.0 - 0.18 * np.exp(-np.clip(edge, 0.0, None) / 0.22)
    c.ao[sy, sx] *= 1.0 - 0.25 * np.exp(-np.clip(edge, 0.0, None) / 0.18)


def paint_roof(c):
    """The shop's felt: 1 m sheets along the building, torched laps, two
    drains, a walkway of paving pads from the ladder to the plant."""
    x, y, w, h = ROOF
    q = ROOF_PPM
    c.paint(x - 3, x + w + 3, y - 3, y + h + 3, ID_FELT, 1.0, 1.0, height=0.0)
    sy, sx, Y, X = c.field(x - 3, x + w + 3, y - 3, y + h + 3)
    u, v = (X - x) / q, (Y - y) / q
    row = np.floor(v / 1.04).astype(np.int64)
    roll = np.floor((u + 2.7 * (row % 3)) / 8.0).astype(np.int64)
    lap = ((v - 1.04 * row) < 0.10) | (((u + 2.7 * (row % 3)) % 8.0) < 0.10)
    c.shade[sy, sx] = (0.92 + 0.13 * atlas.hash_unit(row, roll, 23)) * np.where(lap, 0.76, 1.0)
    c.height[sy, sx] = np.where(lap, 0.004, 0.0)
    for u0, v0 in DRAINS:
        drain(c, x + u0 * q, y + v0 * q, q, 1.8)
    p0, v0, p1 = PADS
    n = int(round((p1 - p0) / 0.60))
    for k in range(n):
        a = x + (p0 + 0.60 * k) * q
        c.paint(a + 0.6, a + 0.60 * q - 0.6, y + (h / q - v0 - 0.25) * q,
                y + (h / q - v0 + 0.25) * q, ID_PAD, 0.90 + 0.2 * atlas.hash_unit(k, 3), 1.0,
                height=0.03)
    edge = np.minimum(np.minimum(X - x, x + w - X), np.minimum(Y - y, y + h - Y)) / q
    c.shade[sy, sx] *= 1.0 - 0.22 * np.exp(-np.clip(edge, 0.0, None) / 0.30)
    c.ao[sy, sx] *= 1.0 - 0.30 * np.exp(-np.clip(edge, 0.0, None) / 0.25)


# ==================================================================== fittings
def louvre(c, x0, x1, y0, y1, mid, pitch=4.0):
    c.paint(x0, x1, y0, y1, mid, 0.40, 0.6, height=0.0)
    n = int((y1 - y0) / pitch)
    for k in range(n):
        q = y0 + (k + 0.25) * (y1 - y0) / n
        c.paint(x0, x1, q, q + 0.55 * pitch, mid, 0.86, 0.85, height=0.015)


def paint_cabinet(c):
    """Three power cabinets in a row under one dark header with the word."""
    x, y, w, h = CABINET
    c.paint(x - 2, x + w + 2, y - 2, y + h + 2, ID_CAB, 1.0, 1.0, height=0.0)
    c.paint(x - 2, x + w + 2, y - 2, y + m(0.12), ID_DARK, 0.9, 0.8, height=0.0)
    top = y + h - m(CAB_HEAD)
    for k in range(3):
        a, b = x + k * w / 3.0, x + (k + 1) * w / 3.0
        c.mul(a - 0.7, a + 0.7, y, top, 0.45, ao=0.6)
        c.mul(b - 0.7, b + 0.7, y, top, 0.45, ao=0.6)
        louvre(c, a + 9, b - 9, y + m(0.28), y + m(0.78), ID_CAB)
        louvre(c, a + 9, b - 9, y + m(0.92), y + m(1.52), ID_CAB)
        c.paint(b - 6.0, b - 4.4, y + m(0.85), y + m(1.05), ID_DARK, 1.0, height=0.02)
    c.paint(x - 2, x + w + 2, top, y + h + 2, ID_SIGN, 1.0, 1.0, height=0.02)
    c.mul(x - 2, x + w + 2, top - 1.2, top, 0.6, ao=0.7)
    # off the middle, so the charging post in front of the bank leaves it clear
    lettering.centred_text(c, CAB_TEXT, (x + m(CAB_SHIFT), top, w - m(CAB_SHIFT), m(CAB_HEAD)),
                           m(CAB_CAP), m(CAB_WEIGHT), ID_LETTER_C, SIGN_TRACK, shade=1.0, ao=1.0, height=0.03)


def paint_sign(c):
    """KAHVIO in lit letters standing on a dark tray."""
    x, y, w, h = SIGN
    c.paint(x - 2, x + w + 2, y - 2, y + h + 2, ID_SIGN, 1.0, 1.0, height=0.0)
    for a, b, p, q in ((x - 2, x + w + 2, y - 2, y + 1.6), (x - 2, x + w + 2, y + h - 1.6, y + h + 2),
                       (x - 2, x + 1.6, y - 2, y + h + 2), (x + w - 1.6, x + w + 2, y - 2, y + h + 2)):
        c.paint(a, b, p, q, ID_SIGN, 1.35, 1.0, height=0.02)
    lettering.centred_text(c, SIGN_TEXT, (x + 0.8, y - 1.0, w, h), m(SIGN_CAP),
                           m(SIGN_WEIGHT) + 1.4, None, SIGN_TRACK, shade=0.55, ao=0.7)
    lettering.centred_text(c, SIGN_TEXT, SIGN, m(SIGN_CAP), m(SIGN_WEIGHT), ID_LETTER,
                           SIGN_TRACK, shade=1.0, ao=1.0, height=0.04)


def paint_pump(c):
    """One face of a pump: a tower whose hoses hang before their nozzles, and
    beside it a lower cabinet with a blank display; and the pump's end."""
    x, y, w, h = PUMP
    t = m(TOWER_W)
    for a, b, p, q in (PUMP, PUMP_END):
        c.paint(a - 2, a + p + 2, b - 2, b + q + 2, ID_BODY, 1.0, 1.0, height=0.0)
        c.paint(a - 2, a + p + 2, b - 2, b + m(0.09), ID_DARK, 0.9, 0.8)
    c.paint(x + 2.0, x + t - 1.2, y + m(0.42), y + h - m(0.14), ID_DARK, 0.95, 0.8)
    for k in range(HOSES):
        q = x + 2.0 + (k + 0.5) * (t - 3.2) / HOSES
        c.paint(q - 0.8, q + 0.8, y + m(0.50), y + h - m(0.14), ID_RUBBER, 0.9, 0.7)
        c.paint(q - 1.7, q + 1.7, y + m(0.98), y + m(1.26), ID_STEEL, 0.85, 0.9)
        c.paint(q - 1.9, q + 1.9, y + m(1.26), y + m(1.36), GRADES[k], 1.0, 0.9)
    c.mul(x + t - 0.7, x + t + 0.7, y, y + h, 0.62, ao=0.7)
    a, b, top = x + t, x + w, y + m(PUMP_LOW)
    c.mul(a, b + 2, y + m(0.84), y + m(0.84) + 0.9, 0.60, ao=0.7)
    c.paint(a + 2.4, b - 2.4, y + m(0.93), top - 3.0, ID_SCREEN, 1.0, 0.95)
    for k in range(3):                                      # rows of blank segments, no prices
        c.paint(a + 6, b - 13 + 3 * k, y + m(1.00) + k * 6.0, y + m(1.00) + k * 6.0 + 2.6,
                ID_SCREEN, 2.3, 0.95)
    c.paint(a + 4, b - 4, y + m(0.18), y + m(0.74), ID_BODY, 0.94, 0.95, height=-0.006)
    a, b, p, q = PUMP_END
    c.paint(a + 6, a + p - 6, b + m(0.24), b + m(1.10), ID_BODY, 0.94, 0.95, height=-0.006)


def paint_posts(c):
    x, y, w, h = PAY                                        # the payment post, both faces
    c.paint(x - 2, x + w + 2, y - 2, y + h + 2, ID_DARK, 1.15, 1.0, height=0.0)
    c.paint(x + 3, x + w - 3, y + m(1.10), y + m(1.34), ID_SCREEN, 1.0, 1.0)
    c.paint(x + 4.5, x + w - 6, y + m(1.18), y + m(1.18) + 5, ID_SCREEN, 2.6, 1.0)
    for r in range(4):
        for k in range(3):
            c.paint(x + 5 + 4 * k, x + 7.6 + 4 * k, y + m(0.82) + 3.6 * r,
                    y + m(0.82) + 3.6 * r + 2.2, ID_STEEL, 0.95, 1.0)
    c.paint(x + 5, x + w - 5, y + m(0.68), y + m(0.72), ID_RUBBER, 1.0, 0.8)
    c.paint(x - 2, x + w + 2, y + h - 3.0, y + h + 2, ID_BODY, 1.0, 1.0)
    x, y, w, h = POST                                       # the charging post
    c.paint(x - 2, x + w + 2, y - 2, y + h + 2, ID_BODY, 1.0, 1.0, height=0.0)
    c.paint(x - 2, x + w + 2, y - 2, y + m(0.10), ID_DARK, 0.9, 0.8)
    c.paint(x + 1.6, x + w - 1.6, y + m(0.92), y + m(1.74), ID_DARK, 0.85, 0.95)
    c.paint(x + 3.2, x + w - 3.2, y + m(1.38), y + m(1.70), ID_SCREEN, 1.0, 1.0)
    c.paint(x + 5, x + w - 8, y + m(1.56), y + m(1.56) + 3, ID_LETTER_C, 0.7, 1.0)
    c.paint(x + 6.0, x + w - 6.0, y + m(1.00), y + m(1.22), ID_RUBBER, 0.9, 0.7)
    c.paint(x - 2, x + w + 2, y + m(1.90), y + m(1.95), ID_LETTER_C, 1.0, 1.0)
    c.paint(x - 2, x + w + 2, y + m(1.95), y + h + 2, ID_DARK, 1.0, 1.0)


def paint_island(c):
    """Half an island's top from its middle out: cast concrete, a worn steel
    edge, a dark plate where the pump or the post stands."""
    x, y, w, h = ISLE
    c.paint(x - 2, x + w + 2, y - 2, y + h + 2, ID_KERB, 1.0, 1.0, height=0.0)
    c.paint(x - 2, x + w + 2, y - 2, y + 5, ID_KERB, 1.10, 1.0)
    c.paint(x - 2, x + w + 2, y + h - 5, y + h + 2, ID_KERB, 1.10, 1.0)
    for a in (y + 5, y + h - 5):
        c.mul(x - 2, x + w + 2, a - 0.5, a + 0.5, 0.70, ao=0.8)
    c.mul(x + m(0.62), x + m(0.62) + 0.9, y + 5, y + h - 5, 0.72, ao=0.8)
    c.paint(x + m(1.3 - 0.56), x + m(1.3 + 0.56), y + m(0.26), y + m(0.94), ID_KERB, 0.74, 0.8)


def paint_plates(c):
    x, y, w, h = INLAY
    c.paint(x - 2, x + w + 2, y - 2, y + h + 2, ID_TRIM, 1.0, 1.0, height=0.0)
    c.paint(x + m(0.10), x + w - m(0.10), y - 2, y + h + 2, ID_WALL, 1.05, 1.0, height=-0.004)
    for k, r in enumerate(PLATES):
        x, y, w, h = r
        c.paint(x - 2, x + w + 2, y - 2, y + h + 2, ID_SIGN, 1.0, 1.0, height=0.0)
        lettering.centred_text(c, str(k + 1), r, m(0.24), m(0.042), ID_BODY, SIGN_TRACK,
                               shade=0.9, ao=1.0)


def paint_fittings(c):
    x, y, w, h = LOUVRE
    c.paint(x - 2, x + w + 2, y - 2, y + h + 2, ID_FRAME, 0.90, 1.0, height=0.02)
    louvre(c, x + 3, x + w - 3, y + 3, y + h - 3, ID_FRAME)
    atlas.paint_patches(c, PATCHES, {
        "blank": (ID_BLANK, 1.0, 0.5), "sill": (ID_FRAME, 1.0, 0.9), "frame": (ID_FRAME, 0.90, 0.8),
        "cope": (ID_FLASH, 1.05, 1.0), "upstand": (ID_FELT, 0.86, 0.8),
        "eave_top": (ID_FELT, 1.05, 1.0), "trim": (ID_TRIM, 1.0, 1.0), "rim": (ID_TRIM, 1.0, 1.0),
        "rim_in": (ID_MEMB, 0.86, 0.8), "fold": (ID_TRIM, 0.97, 0.92), "kerb": (ID_KERB, 1.0, 0.95),
        "steel": (ID_STEEL, 1.0, 1.0), "dark": (ID_DARK, 1.0, 0.95), "cabinet": (ID_CAB, 0.97, 1.0),
        "plant": (ID_CAB, 0.80, 0.95), "plant_top": (ID_CAB, 0.90, 1.0),
        "hose": (ID_RUBBER, 1.0, 0.9), "body": (ID_BODY, 0.98, 1.0), "sign_side": (ID_SIGN, 1.2, 1.0),
        "batten": (ID_BATTEN, 0.75, 0.8)})


# ================================================================== checks
def check_regions():
    rects = dict(PATCHES)
    rects.update(ITEMS)
    rects.update({"floor_" + k: f.rect for k, f in FLOORS.items()})
    rects.update({"plate%d" % k: r for k, r in enumerate(PLATES)})
    rects.update(soffit=SOFFIT, canopy_top=CAN_TOP, roof=ROOF, cabinet=CABINET, sign=SIGN,
                 pump=PUMP, pump_end=PUMP_END, payment=PAY, post=POST, island=ISLE,
                 louvre=LOUVRE, inlay=INLAY)
    bad = atlas.region_problems(rects, ATLAS, bands_top=FAS_Y0 + FAS_H)
    for text, cap, weight, room in ((SIGN_TEXT, SIGN_CAP, SIGN_WEIGHT, SIGN_W),
                                    (CAB_TEXT, CAB_CAP, CAB_WEIGHT, CAB_W - CAB_SHIFT)):
        wide = lettering.text_width(text, cap, SIGN_TRACK, weight)
        if wide + weight > room - 0.3:
            bad.append("%s is %.2f m wide on a %.2f m tray" % (text, wide, room))
    if bad:
        raise ValueError("atlas layout: " + "; ".join(bad))


def weather(c):
    """Where the weather goes; scripts/weathering.py says what it looks like.
    WALL's V is height from the ground on every face that samples it."""
    w = weathering.Weather(
        c, clean=PANES + (ID_LETTER, ID_LETTER_C, ID_LAMP, ID_SCREEN),
        steel=(ID_WALL, ID_TRIM, ID_FLASH, ID_FRAME, ID_STEEL, ID_DARK, ID_BODY, ID_CAB, ID_SIGN,
               ID_FELT, ID_MEMB, ID_DOOR, ID_SOFFIT))
    w.grime()
    w.fade((ID_WALL, ID_FLASH, ID_DOOR), amount=0.035)
    w.fade((ID_BATTEN,), amount=0.12)
    top = WALL_Y0 + m(Z_PLINTH)
    w.plinth(0, ATLAS, WALL_Y0, top, (ID_PLINTH,))
    w.splash(0, ATLAS, top, WALL_Y0 + m(1.1), (ID_WALL,), amount=0.16, specks=0.12)
    edge = WALL_Y0 + WALL_H - m(FLASH)
    w.runs(0, ATLAS, edge - m(1.2), edge, (ID_WALL,), 0.10, fall=26.0, lo=0.4, hi=1.6)
    edge = BAT_Y0 + BAT_H - m(FLASH)
    w.runs(0, ATLAS, edge - m(1.2), edge, (ID_BATTEN,), 0.14, fall=24.0, lo=0.3, hi=1.6)
    w.runs(0, ATLAS, FAS_Y0 - 3, FAS_Y0 + FAS_H + 3, (ID_TRIM,), 0.13, fall=22.0)
    for (x, y, rw, rh), mid, d in ((ROOF, ID_FELT, 0.18), (CAN_TOP, ID_MEMB, 0.30)):
        w.add("D", x - 3, x + rw + 3, y - 3, y + rh + 3,
              lambda Y, X, nz, d=d: d * nz("blotch") * nz("big"), (mid,))
    x, y, rw, rh = CAN_TOP
    my = y + rh / 2.0
    # water stands in the two valleys and leaves its silt and a green tinge there
    for s in (-1.0, 1.0):
        v = my + s * COL_V * ROOF_PPM
        w.add("D", x, x + rw, v - 28, v + 28, lambda Y, X, nz, v=v: 0.13 * np.exp(
            -((Y - v) / 5.0) ** 2) * (0.35 + 0.65 * nz("blotch")), (ID_MEMB,))
        w.add("G", x, x + rw, v - 28, v + 28, lambda Y, X, nz, v=v: 0.16 * np.exp(
            -((Y - v) / 6.0) ** 2) * nz("big"), (ID_MEMB,))
    x, y, rw, rh = ROOF
    w.add("G", x, x + rw, y, y + rh, lambda Y, X, nz: 0.14 * atlas.smoothstep(
        0.6, 1.0, nz("big")), (ID_FELT,))
    x, y, rw, rh = ISLE
    w.add("D", x - 2, x + rw + 2, y - 2, y + rh + 2, lambda Y, X, nz: 0.10 + 0.22 * nz("blotch")
          + 0.15 * nz("speck"), (ID_KERB,))
    for r, ids in ((PUMP, (ID_BODY, ID_DARK)), (PUMP_END, (ID_BODY, ID_DARK)), (PAY, (ID_DARK,)),
                   (POST, (ID_BODY, ID_DARK)), (CABINET, (ID_CAB, ID_DARK))):
        x, y, rw, rh = r
        w.splash(x - 2, x + rw + 2, y, y + m(0.8), ids, amount=0.20, fall=0.16, specks=0.10)
    x, y, rw, rh = ITEMS["service"]
    w.door(x, x + rw, y, y + rh, (ID_DOOR,), handle=(x + rw - m(0.22), y + m(1.04)))
    for f in FLOORS.values():
        DF.weather(w, f, ID_FLOOR)
    return w


# ================================================================ resolving
def paint(ss=atlas.SS):
    """Paint once: ids, shade, AO and height. Colour comes later, per variant."""
    check_regions()
    c = atlas.Canvas(ATLAS, ss, PPM)
    for fn in (paint_wall, paint_battens, paint_fascia):
        fn(c)
    c.check_bands(BAND_IDS)
    for fn in (paint_soffit, paint_canopy_top, paint_roof, paint_shop, paint_cafe,
               paint_entrance, paint_service, paint_cabinet, paint_sign, paint_pump,
               paint_posts, paint_island, paint_plates, paint_fittings):
        fn(c)
    for f in FLOORS.values():
        DF.paint(c, f, ID_FLOOR)

    free = ~np.isin(c.mid, PANES)
    wear = 1.0 + 0.020 * atlas.noise(c, 3, 40.0) + 0.010 * atlas.noise(c, 4, 8.0)
    c.shade[free] *= wear[free]
    pores = atlas.noise(c, 9, 0.8)
    mineral = np.isin(c.mid, (ID_PLINTH, ID_KERB, ID_FELT, ID_PAD))
    c.shade[mineral] *= 1.0 + 0.03 * pores[mineral]
    c.height[mineral] += 0.0003 * pores[mineral]
    grain = atlas.noise(c, 21, 0.7, 26.0)
    wood = c.mid == ID_BATTEN
    c.shade[wood] *= 1.0 + 0.05 * grain[wood]
    DF.grain(c, ID_FLOOR, pores)
    weather(c)
    c.pad()
    return c


def lut(variant):
    pal = VARIANTS[variant]
    t = np.zeros((256, 3), np.float32)
    for i, col in FIXED.items():
        t[i] = col
    for i, key in ((ID_WALL, "wall"), (ID_FLASH, "wall"), (ID_BATTEN, "batten"),
                   (ID_TRIM, "trim"), (ID_DOOR, "door")):
        t[i] = pal[key]
    return t


def export(out_dir, ss=atlas.SS):
    os.makedirs(out_dir, exist_ok=True)
    c = paint(ss)
    cav = atlas.cavity(c, radius_px=1.5, depth_m=0.012)
    c.weather.dust(cav, (ID_FELT, ID_WALL), amount=0.10)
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
