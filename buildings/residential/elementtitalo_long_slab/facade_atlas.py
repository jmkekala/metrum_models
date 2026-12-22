# SPDX-License-Identifier: GPL-3.0-or-later

"""Albedo, ORM, normal and emission atlas for elementtitalo_long_slab, and
the layout build.py maps into.

build.py imports the levels, openings, module pattern and region rects from
here, so the pixel layout and the UVs cannot drift apart. Importing this
module only defines those constants; the painting runs when paint() is called:
scripts/element_facade.py paints, scripts/atlas.py rasterises (numpy and
scipy; Pillow to save).

    python3 facade_atlas.py export      # writes every map into ./export

A trim sheet, rows from the bottom; every band spans the width and tiles in U
once every five modules:

    y    6 ..  177   GROUND  board-marked concrete, z 0 .. 3.0
    y  192 ..  363   WALL    washed-concrete elements, periodic in V, a storey
    y  378 ..  450   ROOF    felt, periodic in V every 3.0 m
    y  464 ..  504   EDGE    the roof edge's standing-seam sheet
    y  514 ..  580   far-tier storeys, 22 px/m: street, gable, balcony tower
    y  590 ..  656   far-tier ground storeys: street, yard, under a tower
    y  666 .. 1020   unique  stair strip, entrance, windows, balconies, patches
"""

import os
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                "..", "..", "..", "scripts"))
import atlas  # noqa: E402
import door_floor as DF  # noqa: E402
import element_facade as EF  # noqa: E402
import glazing  # noqa: E402
import weathering  # noqa: E402

ASSET = "elementtitalo_long_slab"
ATLAS = 1024
GRID = EF.Grid(module=3.6, storey=3.0, columns=5, size=ATLAS)
PPM = GRID.ppv                  # 57 px/m, both ways, on every unique region

# ------------------------------------------------------------ levels, metres
M, STOREY = GRID.module, GRID.storey
FLOORS = tuple(3.0 * k for k in range(1, 7))      # the six residential storeys
Z_TOP = 21.0                    # the elements' top, where the roof edge begins
Z_EDGE = 21.6
EDGE_LOW = 20.9                 # the sheet's foot, lapping the elements

# ------------------------------------------------------- the module pattern
MODULES = 17
STAIRS = (3, 9, 15)             # one-based, from the viewer's left
TOWERS = ((2, 4), (8, 10), (14, 16))    # yard modules behind balconies, by the
                                        # same count (seen from the street)
WINDOW = (1.80, 1.40)           # every flat window
SILL = 0.90
STRIP_W = 2.80                  # the stairs' strip and the entrance under it
STAIR_WIN = (0.90, 1.70)
STAIR_SILL = 0.65
ENTRANCE = (2.80, 2.60)
LOBBY = 1.20
LEAF_W, LEAF_H = 1.00, 2.10
STORE = (1.20, 0.50)            # the ground storey's small high windows
STORE_SILL = 1.85
CLUB = (2.80, 2.05)             # club room, laundry, hobby room: board and glass
CLUB_SILL = 0.40
# the ground storey's openings by module, in the stairs' six-module rhythm
GROUND_STREET = {1: "store", 5: "club", 6: "store"}
GROUND_YARD = {1: "store", 3: "store", 5: "store", 7: "store"}

BAY_W, WALL_T = 3.40, 0.20      # a balcony between two bearing walls
TOWER_D = 1.80
BALC = EF.Balcony()
UNDER_WIN = (0.55, 2.05)        # the left edges of two store windows, 0.80 wide
BACK_H = STOREY - BALC.slab     # the wall behind one, from its floor
FRONT_H = BALC.slab + BALC.front
UNDER_H = STOREY - BALC.drop - BALC.slab        # the open bay under a tower

# --------------------------------------------------------------- atlas bands
GROUND_Y0, WALL_Y0 = 6, 192
ROOF_Y0, ROOF_PPV = 378, 24.0
EDGE_Y0, EDGE_H = 464.0, Z_EDGE - EDGE_LOW
PPF = 22.0                      # the far tiers' storeys
FAR_Y, FARG_Y = 514.0, 590.0
FAR = {                         # name -> (x, metres wide)
    "street": (5.0, 6 * M), "gable": (491.0, 12.0), "tower": (766.0, 11.0)}
FARG = {"street": (5.0, 6 * M), "yard": (491.0, 3 * M), "tower": (740.0, 11.0)}

U0, U1 = 668.0, 848.0           # the unique regions' two rows


def _size(wh):
    return wh[0] * PPM, wh[1] * PPM


REGIONS = {
    "strip": (6.0, U0) + (STRIP_W * PPM, GRID.rows),
    "entrance": (174.0, U0) + _size(ENTRANCE),
    "win_a": (342.0, U0) + _size(WINDOW),
    "win_b": (342.0, U0 + 90.0) + _size(WINDOW),
    "win_c": (454.0, U0) + _size(WINDOW),
    "win_d": (454.0, U0 + 90.0) + _size(WINDOW),
    "club": (566.0, U0) + _size(CLUB),
    "store": (566.0, U0 + 128.0) + _size(STORE),
    "plant": (734.0, U0 + 88.0, 4.0 * 34.0, 2.2 * 34.0),
    "well": (734.0, U0, BAY_W * 38.0, TOWER_D * 38.0),
    "back_a": (6.0, U1) + _size((BAY_W, BACK_H)),
    "back_b": (208.0, U1) + _size((BAY_W, BACK_H)),
    "front": (410.0, U1) + _size((BAY_W, FRONT_H)),
    "under": (612.0, U1) + _size((BAY_W, UNDER_H)),
}
WELL_PPM, PLANT_PPM = 38.0, 34.0
FLOOR = DF.Floor(410.0, U1 + 80.0, ENTRANCE[0], LOBBY, ppm=PPM)
PATCHES = {name: (890.0 + 18.0 * (i % 7), U0 + 4.0 + 18.0 * (i // 7), 9.0, 9.0)
           for i, name in enumerate((
               "reveal", "sill", "blank", "edge", "cheek", "gcheek", "inner", "rim",
               "deck", "soffit", "lobby", "lobby_soffit", "strip_side", "metal", "vent",
               "plant_top", "plant_side", "tower_top", "wall", "ground"))}
WINDOWS = {"win_a": "left", "win_b": "right", "win_c": "left", "win_d": "right"}

# ------------------------------------------------------------------ palettes
BROWN = (96, 74, 58)
VARIANTS = {
    "cream_orange": {"wall": (207, 194, 168), "front": (166, 90, 56), "bear": (206, 200, 186),
                     "ground": (150, 146, 137), "edge": (120, 112, 102), "sash": BROWN,
                     "back": (186, 172, 146)},
    "grey_white": {"wall": (152, 150, 144), "front": (214, 212, 203), "bear": (186, 184, 177),
                   "ground": (122, 120, 115), "edge": (92, 92, 92), "sash": (100, 82, 68),
                   "back": (142, 139, 132)},
    "white_blue": {"wall": (214, 212, 203), "front": (66, 94, 126), "bear": (216, 214, 206),
                   "ground": (148, 147, 142), "edge": (150, 151, 150), "sash": (104, 98, 92),
                   "back": (196, 194, 186)},
    "grey_red": {"wall": (172, 169, 161), "front": (138, 62, 50), "bear": (196, 193, 185),
                 "ground": (136, 133, 126), "edge": (104, 98, 94), "sash": BROWN,
                 "back": (160, 156, 148)},
}
DEFAULT_VARIANT = "cream_orange"
ID_BEAR, ID_BOARD = 32, 33      # the towers' bearing walls; dark stained board
SURFACE = dict(EF.SURFACE)
SURFACE.update({ID_BEAR: (0.84, 0.0), ID_BOARD: (0.70, 0.0), EF.FLOOR: DF.SURFACE})
FIXED = dict(EF.FIXED)
FIXED.update({ID_BOARD: (78, 60, 48), EF.DOOR: (72, 66, 60), EF.METAL: (120, 114, 106),
              EF.FLOOR: DF.COLOUR, EF.GLASS: glazing.BASE})
BAND_IDS = {
    "GROUND": ((2, 182), {EF.GROUND}),
    "WALL": ((184, 371), {EF.WALL, EF.JOINT}),
    "ROOF": ((373, 456), {EF.FELT}),
    "EDGE": ((462, 506), {EF.EDGE}),
}


def m(v):
    return v * PPM


# ================================================================== regions
def paint_strip(c):
    """A stair's strip, a storey of it, periodic in V: ribbed panels in the
    fronts' colour round one tall narrow window."""
    x, y, w, h = REGIONS["strip"]
    c.paint(x - 3, x + w + 3, y - 3, y + h + 3, EF.STRIP, 1.0, 0.95, height=0.0)
    n = 14
    for k in range(n + 1):
        xs = x + w * k / n
        c.mul(xs - 0.8, xs + 0.8, y - 3, y + h + 3, 0.86, ao=0.85)
        c.lift(xs - 0.8, xs + 0.8, y - 3, y + h + 3, -0.012)
    for yj in (y, y + h):
        c.paint(x - 3, x + w + 3, yj - 0.8, yj + 0.8, EF.GAP, 1.6, 0.6, height=-0.01)
    sw, sh = STAIR_WIN
    x0, y0 = x + (w - m(sw)) / 2.0, y + m(STAIR_SILL)
    c.paint(x0 - 2.5, x0 + m(sw) + 2.5, y0 - 2.5, y0 + m(sh) + 2.5, EF.SASH, 0.88, 0.9, height=0.02)
    EF.paint_window(c, x0, y0, sw, sh, PPM, vent=0, bleed=0)


def _entrance(c, x, y, q, fine=True):
    """The street door's glazed screen at *q* px a metre: a leaf between two
    side lights under a transom light, in dark metal."""
    w, h = ENTRANCE[0] * q, ENTRANCE[1] * q
    c.paint(x, x + w, y, y + h, EF.DOOR, 0.95, 0.85, height=0.0)
    f = 0.055 * q
    head = y + LEAF_H * q
    lx0, lx1 = x + (w - LEAF_W * q) / 2.0, x + (w + LEAF_W * q) / 2.0

    def pane(a, b, z0, z1):
        c.paint(a, b, z0, z1, EF.GLASS, 1.0, 0.8, height=0.0)
    pane(x + f, lx0 - f, y + 0.30 * q, head - f)
    pane(lx1 + f, x + w - f, y + 0.30 * q, head - f)
    pane(x + f, lx0 - f, head + 0.6 * f, y + h - f)
    pane(lx0, lx1, head + 0.6 * f, y + h - f)
    pane(lx1 + f, x + w - f, head + 0.6 * f, y + h - f)
    if fine:
        c.bevel(lx0, lx1, y + 1, head, 0.018, 1.0)
        for a in (lx0, lx1):
            c.mul(a - 0.4, a + 0.4, y, head, 0.55, ao=0.7)
        c.mul(lx0, lx1, head - 0.4, head + 0.4, 0.55, ao=0.7)
    pane(lx0 + 0.11 * q, lx1 - 0.11 * q, y + 0.26 * q, head - 0.11 * q)
    if fine:
        c.paint(lx0 + 0.09 * q, lx1 - 0.09 * q, y + 1.00 * q, y + 1.07 * q, EF.DOOR, 1.1, 0.9,
                height=0.02)
        c.paint(lx1 - 0.09 * q, lx1 - 0.05 * q, y + 0.85 * q, y + 1.35 * q, EF.HANDLE, 1.0, 1.0,
                height=0.045)
        c.paint(x, x + w, y, y + 1.4, EF.METAL, 0.7, 0.7)


def _club(c, x, y, q, fine=True):
    """A room at the ground storey: three lights over upright dark boards."""
    w, h = CLUB[0] * q, CLUB[1] * q
    c.paint(x, x + w, y, y + h, ID_BOARD, 1.0, 0.9, height=0.0)
    foot = 0.55 * q
    if fine:
        n = 22
        for k in range(1, n):
            xs = x + w * k / n
            c.mul(xs - 0.4, xs + 0.4, y, y + h, 0.74, ao=0.8)
            c.lift(xs - 0.4, xs + 0.4, y, y + h, -0.008)
        c.bevel(x, x + w, y + foot - 2, y + foot + 1, 0.02, 0.8)
    y0, y1 = y + foot, y + h - 0.12 * q
    for a, b in ((0.05, 0.30), (0.32, 0.68), (0.70, 0.95)):
        c.paint(x + a * w, x + b * w, y0, y1, EF.SASH, 0.95, 0.95, height=0.008 if fine else 0.0)
        f = 0.055 * q
        c.paint(x + a * w + f, x + b * w - f, y0 + f, y1 - f, EF.GLASS, 1.0, 0.9, height=0.0)


def paint_openings(c):
    for name, side in WINDOWS.items():
        x, y, _w, _h = REGIONS[name]
        EF.paint_window(c, x, y, *WINDOW, PPM, vent=0.52, side=side, bleed=3)
    x, y, w, h = REGIONS["store"]
    EF.paint_window(c, x, y, *STORE, PPM, vent=0.60, side="left", bleed=3)
    x, y, w, h = REGIONS["entrance"]
    c.paint(x - 3, x + w + 3, y - 3, y + h + 3, EF.DOOR, 0.95, 0.8, height=0.0)
    _entrance(c, x, y, PPM)
    x, y, w, h = REGIONS["club"]
    c.paint(x - 3, x + w + 3, y - 3, y + h + 3, ID_BOARD, 1.0, 0.9, height=0.0)
    _club(c, x, y, PPM)


def paint_balconies(c):
    for name, door in (("back_a", "left"), ("back_b", "right")):
        x, y, _w, _h = REGIONS[name]
        EF.paint_back(c, x, y, BAY_W, BACK_H, PPM, door=door)
    # the ground storey's wall in the bays under the towers, two store windows in it
    x, y, w, h = REGIONS["under"]
    EF.paint_boards(c, y, GRID, rect=(x - 3, x + w + 3, y - 3, y + h + 3))
    c.paint(x - 3, x + w + 3, y - 3, y + h + 3, ao=0.62)
    c.mul(x - 3, x + w + 3, y + h - m(0.3), y + h + 3, 0.85)
    c.shade[c.sl(x - 3, x + w + 3, y - 3, y + h + 3)] *= 0.90
    for s in UNDER_WIN:
        EF.paint_window(c, x + m(s), y + m(STORE_SILL), 0.80, STORE[1], PPM, vent=0, bleed=0)
    x, y, w, h = REGIONS["front"]
    EF.paint_front(c, x, y, BAY_W, FRONT_H, PPM, slab=BALC.slab)
    # a balcony from above, for the tier that closes it at its front's head:
    # the front's rim at the region's foot, floor, then the wall's shadow
    x, y, w, h = REGIONS["well"]
    q = WELL_PPM
    c.paint(x - 3, x + w + 3, y - 3, y + h + 3, EF.CONC, 0.62, 0.45, height=0.0)
    c.paint(x - 3, x + w + 3, y - 3, y + 0.10 * q, EF.FRONT, 0.96, 1.0, height=0.0)
    c.paint(x - 3, x + w + 3, y + 0.10 * q, y + 0.50 * q, EF.FRONT, 0.62, 0.5, height=0.0)
    c.mul(x - 3, x + w + 3, y + h - 0.35 * q, y + h + 3, 0.8)


def paint_plant(c):
    """A machine room's long side: sheet with a door and a louvre."""
    x, y, w, h = REGIONS["plant"]
    q = PLANT_PPM
    EF.paint_sheet(c, x, y, 4.0, 2.2, q, seam=0.5, mid=EF.PLANT, top=0.12)
    c.paint(x + 0.40 * q, x + 1.25 * q, y + 0.1 * q, y + 2.0 * q, EF.PLANT, 0.70, 0.9, height=0.01)
    c.paint(x + 1.12 * q, x + 1.17 * q, y + 0.95 * q, y + 1.10 * q, EF.HANDLE, 1.0, 1.0)
    for k in range(6):
        z = y + (1.0 + 0.11 * k) * q
        c.paint(x + 2.2 * q, x + 3.4 * q, z, z + 0.055 * q, EF.GAP, 1.2, 0.5, height=-0.01)


# ================================================================= far tiers
def far_window(side):
    def cell(c, x, y, q):
        w, h = WINDOW
        EF.paint_window(c, x + (M - w) / 2.0 * q, y + SILL * q, w, h, q, vent=0.52, side=side,
                        fine=False, bleed=0)
    return cell


def far_strip(c, x, y, q):
    a = x + (M - STRIP_W) / 2.0 * q
    c.paint(a, a + STRIP_W * q, y - 3, y + STOREY * q + 3, EF.STRIP, 0.93, 0.92)
    c.mul(a, a + STRIP_W * q, y - 0.4, y + 0.4, 0.80)
    w, h = STAIR_WIN
    EF.paint_window(c, x + (M - w) / 2.0 * q, y + STAIR_SILL * q, w, h, q, vent=0, fine=False,
                    bleed=0)


def far_item(kind):
    def cell(c, x, y, q):
        if kind == "store":
            w, h = STORE
            EF.paint_window(c, x + (M - w) / 2.0 * q, y + STORE_SILL * q, w, h, q, vent=0.6,
                            fine=False, bleed=0)
        elif kind == "club":
            _club(c, x + (M - CLUB[0]) / 2.0 * q, y + CLUB_SILL * q, q, fine=False)
        else:
            a = x + (M - ENTRANCE[0]) / 2.0 * q
            _entrance(c, a, y, q, fine=False)
            c.mul(a, a + ENTRANCE[0] * q, y, y + ENTRANCE[1] * q, 0.72, ao=0.5)
    return cell


def far_tower(c):
    """The balcony towers as LOD3 sees them: fronts, dark openings with a hint
    of door and window, and the pale edges of the bearing walls."""
    x, w = FAR["tower"]
    y, q = FAR_Y, PPF
    W, H = w * q, STOREY * q
    c.paint(x - 3, x + W + 3, y - 3, y + H + 3, ID_BEAR, 0.97, 1.0, height=0.0)
    xg, _wg = FARG["tower"]
    c.paint(xg - 3, xg + W + 3, FARG_Y - 3, FARG_Y + H + 3, ID_BEAR, 0.97, 1.0, height=0.0)
    for k in range(3):
        a, b = [(WALL_T + k * (BAY_W + WALL_T)) * q + s for s in (0.0, BAY_W * q)]
        zt = BALC.front - BALC.drop
        zc = STOREY - BALC.drop - BALC.slab
        c.paint(x + a, x + b, y - 3, y + H + 3, EF.FRONT, 0.97, 0.98)
        EF.paint_front(c, x + a, y - (BALC.drop + BALC.slab) * q, BAY_W, FRONT_H, q, fine=False,
                       bleed=0)
        c.paint(x + a, x + b, y + zt * q, y + zc * q, EF.BACK, 0.34, 0.40)
        c.mul(x + a, x + b, y + (zc - 0.45) * q, y + zc * q, 0.72)
        d = (0.16 if k != 1 else BAY_W - 0.16 - 0.85) * q
        for s0, s1 in ((d + 0.1 * q, d + 0.75 * q),
                       ((1.10 if k != 1 else 0.55) * q, (2.75 if k != 1 else 2.2) * q)):
            c.paint(x + a + s0, x + a + s1, y + zt * q, y + 2.1 * q, EF.DEEP, 0.85, 0.4)
        # the open bay under the tower
        c.paint(xg + a, xg + b, FARG_Y - 3, FARG_Y + zc * q, EF.GROUND, 0.52, 0.42)
        c.mul(xg + a, xg + b, FARG_Y + (zc - 0.9) * q, FARG_Y + zc * q, 0.70)
        for s in UNDER_WIN:
            c.paint(xg + a + s * q, xg + a + (s + 0.8) * q, FARG_Y + STORE_SILL * q,
                    FARG_Y + (STORE_SILL + STORE[1]) * q, EF.DEEP, 0.85, 0.4)
        c.paint(xg + a, xg + b, FARG_Y + zc * q, FARG_Y + H + 3, EF.FRONT, 0.97, 0.98)


def paint_far(c):
    sides = ("left", "right", None, "left", "right", "left")
    cells = [far_strip if s is None else far_window(s) for s in sides]
    EF.paint_far(c, FAR["street"][0], FAR_Y, PPF, GRID, cells)
    pad = (12.0 - 3 * M) / 2.0
    EF.paint_far(c, FAR["gable"][0], FAR_Y, PPF, GRID, [None, far_window("left"), None],
                 x_pad=(pad, pad))
    far_tower(c)
    g = (EF.GROUND, 0.97)
    street = [far_item("door") if k == STAIRS[0] else
              far_item(GROUND_STREET[k]) if k in GROUND_STREET else None for k in range(1, 7)]
    EF.paint_far(c, FARG["street"][0], FARG_Y, PPF, GRID, street, wall=g, joints=0.85)
    EF.paint_far(c, FARG["yard"][0], FARG_Y, PPF, GRID,
                 [far_item("store"), None, far_item("store")], wall=g, joints=0.85)


def paint_patches(c):
    atlas.paint_patches(c, PATCHES, {
        "reveal": (EF.WALL, 0.84, 0.72), "sill": (EF.METAL, 0.95, 0.85),
        "blank": (EF.BLANK, 1.0, 0.5), "edge": (ID_BEAR, 1.0, 1.0),
        "cheek": (ID_BEAR, 0.94, 0.66), "gcheek": (ID_BEAR, 0.92, 0.66),
        "inner": (EF.FRONT, 0.88, 0.72), "rim": (EF.FRONT, 1.02, 1.0),
        "deck": (EF.CONC, 0.80, 0.62), "soffit": (ID_BEAR, 0.92, 0.60),
        "lobby": (EF.GROUND, 0.86, 0.62), "lobby_soffit": (EF.CONC, 0.92, 0.62),
        "strip_side": (EF.WALL, 0.88, 0.80), "metal": (EF.EDGE, 1.0, 0.95),
        "vent": (EF.PLANT, 0.80, 0.95), "plant_top": (EF.FELT, 1.05, 1.0),
        "plant_side": (EF.PLANT, 1.0, 1.0), "tower_top": (EF.FELT, 1.0, 1.0),
        "wall": (EF.WALL, 0.99, 0.98), "ground": (EF.GROUND, 0.97, 0.98)})


# =================================================================== checks
def check_regions():
    rects = dict(REGIONS)
    rects.update(PATCHES)
    rects["floor"] = FLOOR.rect
    bad = atlas.region_problems(rects, ATLAS, bands_top=FARG_Y + STOREY * PPF)
    for row, y in ((FAR, FAR_Y), (FARG, FARG_Y)):
        bad += atlas.region_problems({k: (x, y, w * PPF, STOREY * PPF)
                                      for k, (x, w) in row.items()}, ATLAS, gap=6)
    if bad:
        raise ValueError("atlas layout: " + "; ".join(bad))


def weather(c):
    """Where the weather goes. WALL repeats up the wall every storey, so it
    takes noise, and only the short runs that every element's own top joint
    sheds; GROUND's V is height, so soil and splash lie at its foot."""
    w = weathering.Weather(c, clean=EF.PANES, steel=(EF.EDGE, EF.METAL, EF.PLANT, EF.FELT))
    w.grime()
    w.fade((EF.FRONT, EF.STRIP, EF.EDGE), amount=0.07)
    w.wash((EF.WALL, EF.GROUND), amount=0.016)
    top = WALL_Y0 + GRID.rows
    w.runs(0, ATLAS, WALL_Y0, top, (EF.WALL,), 0.10, fall=26.0, lo=0.5, hi=2.0)
    w.plinth(0, ATLAS, GROUND_Y0, GROUND_Y0 + GRID.rows, (EF.GROUND,))
    w.add("D", 0, ATLAS, ROOF_Y0 - 6, ROOF_Y0 + 78, lambda Y, X, nz: 0.10 * nz("blotch"),
          (EF.FELT,))
    w.runs(0, ATLAS, EDGE_Y0 - 2, EDGE_Y0 + m(EDGE_H), (EF.EDGE,), 0.14, fall=14.0, lo=0.4, hi=1.8)
    x, y, rw, rh = REGIONS["front"]
    w.runs(x - 2, x + rw + 2, y, y + rh, (EF.FRONT,), 0.22, fall=26.0, lo=0.5, hi=1.9)
    for name in WINDOWS:
        x, y, rw, rh = REGIONS[name]
        w.window(x, y, rw, rh, y + 2.6, y + rh, m(0.055), (EF.METAL,), (EF.SASH,))
    x, y, rw, rh = REGIONS["entrance"]
    w.door(x, x + rw, y, y + rh, (EF.DOOR,))
    x, y, rw, rh = REGIONS["club"]
    w.splash(x, x + rw, y, y + rh, (ID_BOARD,), amount=0.12)
    for x, wd in FARG.values():
        w.splash(x - 3, x + wd * PPF + 3, FARG_Y, FARG_Y + STOREY * PPF, (EF.GROUND, ID_BEAR),
                 ppm=PPF, specks=0.0)
    DF.weather(w, FLOOR, EF.FLOOR)
    return w


# ================================================================ resolving
def paint(ss=atlas.SS):
    """Paint once: ids, shade, AO and height. Colour comes later, per variant."""
    check_regions()
    c = atlas.Canvas(ATLAS, ss, PPM)
    EF.paint_boards(c, GROUND_Y0, GRID)
    EF.paint_elements(c, WALL_Y0, GRID)
    EF.paint_felt(c, ROOF_Y0, 3.0, ROOF_PPV)
    EF.paint_sheet(c, 0.0, EDGE_Y0, ATLAS / GRID.ppu, EDGE_H, PPM, seam=0.60, wrap=True)
    c.check_bands(BAND_IDS)
    paint_far(c)
    paint_strip(c)
    paint_openings(c)
    paint_balconies(c)
    paint_plant(c)
    DF.paint(c, FLOOR, EF.FLOOR)
    paint_patches(c)

    c.shade *= 1.0 + 0.018 * atlas.noise(c, 3, 40.0) + 0.010 * atlas.noise(c, 4, 8.0)
    pores = atlas.noise(c, 9, 0.7)
    cast = np.isin(c.mid, (EF.GROUND, EF.CONC, EF.FRONT, ID_BEAR, EF.BACK))
    c.shade[cast] *= 1.0 + 0.022 * pores[cast]
    DF.grain(c, EF.FLOOR, pores)
    weather(c)
    atlas.pad_periodic(c, WALL_Y0, GRID.rows, 8)
    atlas.pad_periodic(c, ROOF_Y0, 72, 5)
    c.pad()
    return c


def lut(variant):
    pal = VARIANTS[variant]
    t = np.zeros((256, 3), np.float32)
    for i, col in FIXED.items():
        t[i] = col
    for i, key in ((EF.WALL, "wall"), (EF.FRONT, "front"), (EF.STRIP, "front"),
                   (ID_BEAR, "bear"), (EF.GROUND, "ground"), (EF.EDGE, "edge"),
                   (EF.SASH, "sash"), (EF.BACK, "back")):
        t[i] = pal[key]
    t[EF.PLANT] = [0.6 * a + 0.4 * 168 for a in pal["edge"]]
    return t


def export(out_dir, ss=atlas.SS):
    os.makedirs(out_dir, exist_ok=True)
    c = paint(ss)
    cav = atlas.cavity(c, radius_px=1.5, depth_m=0.012)
    cav[c.mid == EF.WALL] *= 0.4
    c.weather.dust(cav, (EF.WALL, EF.GROUND, EF.STRIP), 0.10)
    rough = 0.04 * atlas.noise(c, 13, 20.0)
    path = os.path.join(out_dir, ASSET)
    written = [
        atlas.save(atlas.orm(c, SURFACE, rough, 0.5 * cav), path + "_orm.png"),
        atlas.save(atlas.normal_map(c, flat_ids=EF.PANES), path + "_normal.png"),
        atlas.save(glazing.night_rooms(atlas.coverage(c, EF.PANES) > 0,
                                       atlas.emission(c, EF.PANES), merge=2),
                   path + "_emission.png")]
    glass = atlas.coverage(c, EF.GLASS) >= 0.5
    for v in VARIANTS:
        rgb = glazing.rooms(glass, atlas.albedo(c, lut(v), grime=0.25 * cav), merge=2)
        written.append(atlas.save(rgb, "%s_albedo_%s.png" % (path, v)))
    return written


if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    if len(sys.argv) > 1 and sys.argv[1] == "export":
        for p in export(os.path.join(here, "export")):
            print(p)
    else:
        print(__doc__)
