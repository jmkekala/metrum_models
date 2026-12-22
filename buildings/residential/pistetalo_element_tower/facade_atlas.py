# SPDX-License-Identifier: GPL-3.0-or-later

"""Albedo, ORM, normal and emission atlas for pistetalo_element_tower, and
the layout build.py maps into.

build.py imports the levels, openings, module pattern and region rects from
here, so the pixel layout and the UVs cannot drift apart. Importing this
module only defines those constants; the painting runs when paint() is called:
scripts/element_facade.py paints, scripts/atlas.py rasterises (numpy and
scipy; Pillow to save).

    python3 facade_atlas.py export      # writes every map into ./export

A trim sheet, rows from the bottom; every band spans the width and tiles in U
once every five modules:

    y    6 ..  177   GROUND  ribbed concrete, painted dark, z 0 .. 3.0
    y  192 ..  363   WALL    smooth painted elements, periodic in V, a storey
    y  378 ..  450   ROOF    felt, periodic in V every 3.0 m
    y  462 ..  476   EDGE    the roof edge's sheet
    y  488 ..  706   far-tier storeys, 22 px/m, three rows; patches beside them
    y  716 .. 1020   unique  the end element, entrance, balconies, windows, plant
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

ASSET = "pistetalo_element_tower"
ATLAS = 1024
GRID = EF.Grid(module=3.6, storey=3.0, columns=5, size=ATLAS)
PPM = GRID.ppv                  # 57 px/m, both ways, on every unique region

# ------------------------------------------------------------ levels, metres
M, STOREY = GRID.module, GRID.storey
FLOORS = tuple(3.0 * k for k in range(1, 8))      # the seven residential storeys
Z_TOP = 24.0                    # the last storey's ceiling line
Z_WALL = 24.30                  # the walls' own top, inside the roof slab
EDGE_LOW, Z_EDGE = 24.25, 24.50 # the sheet round the roof

# ------------------------------------------------------- the module pattern
# What each wall's modules hold, from the viewer's left: a stack of balconies,
# a window or nothing. The last module of every wall is the end element, which
# one variant paints in its second colour.
WALLS = {
    "front": ("stack", "win", "win", "win", "win", "stack"),
    "rear": ("stack", "win", "win", "win", "win", "stack"),
    "east": (None, "win", "stack", "win", None),
    "west": (None, "win", "win", "win", None),
}
WINDOW = (1.80, 1.40)           # every flat window
SILL = 0.90
STACK_W, STACK_D = 3.00, 1.40
BALC = EF.Balcony(jamb=True)
BACK_H = STOREY - BALC.slab     # the wall behind one, from its floor
FRONT_H = BALC.slab + BALC.front
ENTRANCE = (3.40, 2.60)
LOBBY = 1.50
LEAF_W, LEAF_H = 1.00, 2.10
STORE = (0.90, 0.45)            # the ground storey's small high windows
STORE_SILL = 2.00
# by wall, where the store windows stand, in modules from the viewer's left
STORES = {"front": (0.5, 1.5, 4.5, 5.5), "rear": (0.5, 1.5, 2.5, 3.5, 4.5, 5.5),
          "east": (1.5, 3.5), "west": (1.5, 2.5, 3.5)}

# --------------------------------------------------------------- atlas bands
GROUND_Y0, WALL_Y0 = 6, 192
ROOF_Y0, ROOF_PPV = 378, 24.0
EDGE_Y0, EDGE_H = 462.0, Z_EDGE - EDGE_LOW
PPF = 22.0                      # the far tiers' storeys: name -> (x, y, metres wide)
FAR_ROWS = (488.0, 564.0, 640.0)
FAR = {"front": (5.0, FAR_ROWS[0], 6 * M), "west": (491.0, FAR_ROWS[0], 5 * M),
       "east": (5.0, FAR_ROWS[1], 5 * M), "g_front": (412.0, FAR_ROWS[1], 6 * M),
       "g_side": (5.0, FAR_ROWS[2], 5 * M), "g_rear": (412.0, FAR_ROWS[2], 6 * M)}
FAR["rear"] = FAR["front"]

U0, U1 = 716.0, 898.0           # the unique regions' two rows


def _size(wh):
    return wh[0] * PPM, wh[1] * PPM


PLANT, PLANT_PPM = (8.0, 4.5, 2.2), 30.0          # the machine room
REGIONS = {
    "end": (6.0, U0, GRID.pitch, float(GRID.rows)),
    "entrance": (221.0, U0) + _size(ENTRANCE),
    "back_a": (425.0, U0) + _size((STACK_W, BACK_H)),
    "back_b": (606.0, U0) + _size((STACK_W, BACK_H)),
    "win_a": (787.0, U0) + _size(WINDOW),
    "win_b": (787.0, U0 + 90.0) + _size(WINDOW),
    "win_c": (900.0, U0) + _size(WINDOW),
    "win_d": (900.0, U0 + 90.0) + _size(WINDOW),
    "front": (6.0, U1) + _size((STACK_W, FRONT_H)),
    "front_end": (187.0, U1) + _size((STACK_W, FRONT_H)),
    "timber": (368.0, U1) + _size((ENTRANCE[0], LOBBY)),
    "plant": (776.0, U1, PLANT[0] * PLANT_PPM, PLANT[2] * PLANT_PPM),
    "store": (6.0, U1 + 82.0) + _size(STORE),
}
FLOOR = DF.Floor(572.0, U1, ENTRANCE[0], LOBBY, ppm=PPM)
PATCHES = {name: (902.0 + 18.0 * (i % 6), FAR_ROWS[0] + 6.0 + 18.0 * (i // 6), 9.0, 9.0)
           for i, name in enumerate((
               "reveal", "sill", "blank", "cheek", "inner", "rim", "inner_end", "rim_end",
               "deck", "soffit", "lobby", "metal", "vent", "plant_top", "plant_side",
               "foot", "jamb", "jamb_end"))}
WINDOWS = {"win_a": "left", "win_b": "right", "win_c": "left", "win_d": "right"}

# ------------------------------------------------------------------ palettes
VARIANTS = {
    "white": {"wall": (214, 212, 204), "end": (214, 212, 204), "front": (220, 218, 211),
              "back": (64, 77, 98), "ground": (112, 112, 110), "edge": (78, 80, 82),
              "sash": (186, 184, 176)},
    "light_grey": {"wall": (164, 163, 157), "end": (164, 163, 157), "front": (194, 192, 185),
                   "back": (104, 76, 58), "ground": (102, 100, 96), "edge": (72, 68, 64),
                   "sash": (98, 80, 66)},
    "pale_yellow": {"wall": (209, 195, 158), "end": (209, 195, 158), "front": (220, 214, 198),
                    "back": (80, 82, 84), "ground": (128, 123, 114), "edge": (86, 83, 78),
                    "sash": (190, 186, 174)},
    "white_green": {"wall": (212, 211, 203), "end": (98, 124, 100), "front": (216, 215, 208),
                    "back": (150, 152, 144), "ground": (110, 112, 108), "edge": (76, 80, 77),
                    "sash": (120, 108, 94)},
}
DEFAULT_VARIANT = "white"
ID_END, ID_TIMBER, ID_FEND = 32, 33, 34     # the end element; the lobby's boards; its fronts
SURFACE = dict(EF.SURFACE)
SURFACE.update({EF.WALL: (0.80, 0.0), ID_END: (0.80, 0.0), ID_TIMBER: (0.62, 0.0),
                ID_FEND: (0.76, 0.0), EF.GROUND: (0.82, 0.0), EF.FLOOR: DF.SURFACE})
FIXED = dict(EF.FIXED)
FIXED.update({ID_TIMBER: (142, 104, 70), EF.DOOR: (66, 64, 62), EF.METAL: (134, 132, 126),
              EF.JOINT: (124, 121, 114), EF.PLANT: (190, 189, 182), EF.FLOOR: DF.COLOUR,
              EF.GLASS: glazing.BASE})
BAND_IDS = {
    "GROUND": ((2, 182), {EF.GROUND}),
    "WALL": ((184, 371), {EF.WALL, EF.JOINT}),
    "ROOF": ((373, 456), {EF.FELT}),
    "EDGE": ((460, 478), {EF.EDGE}),
}


def m(v):
    return v * PPM


# ================================================================== regions
def paint_ribs(c, rib=0.12):
    """The ground storey's concrete, cast ribbed: a groove every *rib* metres,
    smooth for the last 0.15 m under its head, an open joint on each module
    line."""
    y0, h = GROUND_Y0, GRID.rows
    n = int(round(GRID.columns * M / rib))
    p = ATLAS / float(n)
    c.paint(0, ATLAS, y0 - 4, y0 + h + 4, EF.GROUND, 1.0, 1.0, height=0.0)
    sy, sx, Y, X = c.field(0, ATLAS, y0 - 4, y0 + h + 4)
    f = X / p - np.floor(X / p)
    groove = (np.abs(f - 0.5) < 0.17) & (Y < y0 + h - m(0.15))
    c.shade[sy, sx] = np.where(groove, 0.80, 1.0)
    c.ao[sy, sx] = np.where(groove, 0.78, 1.0)
    c.height[sy, sx] = np.where(groove, -0.014, 0.0)
    for j in range(GRID.columns + 1):
        x = j * GRID.pitch
        c.mul(x - 0.6, x + 0.6, y0 - 4, y0 + h + 4, 0.66, ao=0.7)


def paint_end(c):
    """The end element, a module of its own."""
    x, y, w, h = REGIONS["end"]
    c.paint(x - 3, x + w + 3, y - 3, y + h + 3, ID_END, 1.0, 1.0, height=0.0)
    sl = c.sl(x - 3, x + w + 3, y - 3, y + h + 3)
    c.shade[sl] = 1.0 + 0.012 * atlas.noise(c, 47, 0.9)[sl]
    half = EF.JOINT_W * PPM / 2.0
    for a, b, lo, hi in ((x - 3, x + half, y - 3, y + h + 3), (x + w - half, x + w + 3, y - 3, y + h + 3),
                         (x - 3, x + w + 3, y - 3, y + half), (x - 3, x + w + 3, y + h - half, y + h + 3)):
        c.paint(a, b, lo, hi, EF.JOINT, 1.0, 0.7, height=-0.007)


def _entrance(c, x, y, q, fine=True):
    """The street door's screen at *q* px a metre: the leaf in the middle, a
    light either side of it and one long light over all three."""
    w, h = ENTRANCE[0] * q, ENTRANCE[1] * q
    c.paint(x, x + w, y, y + h, EF.DOOR, 0.95, 0.85, height=0.0)
    f = 0.055 * q
    head = y + LEAF_H * q
    lx0, lx1 = x + (w - LEAF_W * q) / 2.0, x + (w + LEAF_W * q) / 2.0

    def pane(a, b, z0, z1):
        c.paint(a, b, z0, z1, EF.GLASS, 1.0, 0.8, height=0.0)
    for a, b in ((x + f, lx0 - f), (lx1 + f, x + w - f)):
        pane(a, b, y + 0.12 * q, head - f)
    pane(x + f, x + w - f, head + 0.6 * f, y + h - f)
    if fine:
        c.bevel(lx0, lx1, y + 1, head, 0.018, 1.0)
        for a in (lx0, lx1):
            c.mul(a - 0.4, a + 0.4, y, head, 0.55, ao=0.7)
        c.mul(lx0, lx1, head - 0.4, head + 0.4, 0.55, ao=0.7)
    pane(lx0 + 0.11 * q, lx1 - 0.11 * q, y + 0.85 * q, head - 0.11 * q)
    if fine:
        c.bevel(lx0 + 0.11 * q, lx1 - 0.11 * q, y + 0.12 * q, y + 0.74 * q, 0.012, 0.9)
        c.paint(lx1 - 0.10 * q, lx1 - 0.05 * q, y + 0.90 * q, y + 1.40 * q, EF.HANDLE, 1.0, 1.0,
                height=0.045)
        c.paint(x, x + w, y, y + 1.4, EF.METAL, 0.7, 0.7)


def paint_openings(c):
    for name, side in WINDOWS.items():
        x, y, _w, _h = REGIONS[name]
        EF.paint_window(c, x, y, *WINDOW, PPM, vent=0.62, side=side, bleed=3)
    x, y, _w, _h = REGIONS["store"]
    EF.paint_window(c, x, y, *STORE, PPM, vent=0, bleed=3)
    x, y, w, h = REGIONS["entrance"]
    c.paint(x - 3, x + w + 3, y - 3, y + h + 3, EF.DOOR, 0.95, 0.8, height=0.0)
    _entrance(c, x, y, PPM)
    # the lobby's soffit: boards along the wall
    x, y, w, h = REGIONS["timber"]
    c.paint(x - 3, x + w + 3, y - 3, y + h + 3, ID_TIMBER, 0.86, 0.62, height=0.0)
    n = 15
    for k in range(n + 1):
        ys = y + h * k / n
        if k < n:
            c.mul(x - 3, x + w + 3, ys, ys + h / n, 0.92 + 0.16 * float(atlas.hash_unit(5, k)))
        c.mul(x - 3, x + w + 3, ys - 0.4, ys + 0.4, 0.62, ao=0.8)


def paint_balconies(c):
    for name, door in (("back_a", "left"), ("back_b", "right")):
        x, y, _w, _h = REGIONS[name]
        EF.paint_back(c, x, y, STACK_W, BACK_H, PPM, door=door, shade=0.96, ao=0.66)
    for name, mid in (("front", EF.FRONT), ("front_end", ID_FEND)):
        x, y, _w, _h = REGIONS[name]
        EF.paint_front(c, x, y, STACK_W, FRONT_H, PPM, slab=BALC.slab, slots=0, mid=mid)


def paint_plant(c):
    """The machine room's long side: pale sheet, a door and two louvres."""
    x, y, _w, _h = REGIONS["plant"]
    q = PLANT_PPM
    EF.paint_sheet(c, x, y, PLANT[0], PLANT[2], q, seam=0.8, mid=EF.PLANT, top=0.12)
    c.paint(x + 0.9 * q, x + 1.8 * q, y + 0.1 * q, y + 2.0 * q, EF.PLANT, 0.62, 0.9, height=0.01)
    c.paint(x + 1.66 * q, x + 1.71 * q, y + 0.95 * q, y + 1.10 * q, EF.HANDLE, 1.0, 1.0)
    for a, b in ((3.2, 4.8), (5.6, 7.2)):
        for k in range(6):
            z = y + (1.0 + 0.13 * k) * q
            c.paint(x + a * q, x + b * q, z, z + 0.065 * q, EF.GAP, 1.4, 0.5, height=-0.01)


# ================================================================= far tiers
def far_window(side):
    def cell(c, x, y, q):
        w, h = WINDOW
        EF.paint_window(c, x + (M - w) / 2.0 * q, y + SILL * q, w, h, q, vent=0.62, side=side,
                        fine=False, bleed=0)
    return cell


def far_stack(end=False, door="left"):
    """A stack's storey on the wall plane, for LOD3: the front, the dark
    opening over it with a hint of door and window, the next front's foot."""
    def cell(c, x, y, q):
        a, b = x + (M - STACK_W) / 2.0 * q, x + (M + STACK_W) / 2.0 * q
        zt, zc = BALC.front - BALC.drop, STOREY - BALC.drop - BALC.slab
        mid = ID_FEND if end else EF.FRONT
        if end:
            far_end(c, x, y, q)
        c.paint(a, b, y - 3, y + zt * q, mid, 0.98, 0.98)
        c.mul(a, b, y - 0.4, y + 0.4, 0.90)
        c.paint(a, b, y + zt * q, y + zc * q, EF.BACK, 0.36, 0.42)
        c.mul(a, b, y + (zc - 0.45) * q, y + zc * q, 0.70)
        c.paint(a, b, y + zc * q, y + STOREY * q + 3, mid, 0.98, 0.98)
        flip = (lambda s0, s1: (s0, s1)) if door == "left" else \
            (lambda s0, s1: (STACK_W - s1, STACK_W - s0))
        for span in ((0.24, 0.92), (1.07, 2.70)):
            s0, s1 = flip(*span)
            c.paint(a + s0 * q, a + s1 * q, y + zt * q, y + 2.1 * q, EF.DEEP, 0.66, 0.4)
    return cell


def far_end(c, x, y, q):
    c.paint(x, x + M * q + 3, y - 3, y + STOREY * q + 3, ID_END, 1.0, 0.98)
    for v in (0.0, STOREY * q):
        c.mul(x, x + M * q + 3, y + v - 0.45, y + v + 0.45, 0.85)
    c.mul(x - 0.45, x + 0.45, y - 3, y + STOREY * q + 3, 0.85)


def paint_far(c):
    kind = {None: None, "win": far_window("left")}
    for name in ("front", "east", "west"):
        cells = []
        for k, what in enumerate(WALLS[name]):
            end = k == len(WALLS[name]) - 1
            if what == "stack":
                cells.append(far_stack(end, "right" if k else "left"))
            elif what == "win":
                cells.append(far_window(("left", "right")[k % 2]))
            else:
                cells.append(far_end if end else kind[what])
        x, y, _w = FAR[name]
        EF.paint_far(c, x, y, PPF, GRID, cells, joints=0.85)
    for name, key in (("g_front", "front"), ("g_rear", "rear"), ("g_side", "west")):
        x, y, w = FAR[name]
        EF.paint_far(c, x, y, PPF, GRID, [None] * int(round(w / M)), wall=(EF.GROUND, 0.93),
                     joints=0.85)
        for s in STORES[key]:
            EF.paint_window(c, x + (s * M - STORE[0] / 2.0) * PPF, y + STORE_SILL * PPF, *STORE, PPF,
                            vent=0, fine=False, bleed=0)
        for k, what in enumerate(WALLS[key]):
            if what == "stack":             # the lowest balcony's foot laps this storey
                a = x + (k * M + (M - STACK_W) / 2.0) * PPF
                c.paint(a, a + STACK_W * PPF, y + (STOREY - BALC.drop - BALC.slab) * PPF,
                        y + STOREY * PPF + 3, ID_FEND if k else EF.FRONT, 0.98, 0.98)
    x, y, w = FAR["g_front"]
    a = x + (w - ENTRANCE[0]) / 2.0 * PPF
    _entrance(c, a, y, PPF, fine=False)
    c.mul(a, a + ENTRANCE[0] * PPF, y, y + ENTRANCE[1] * PPF, 0.72, ao=0.5)


def paint_patches(c):
    atlas.paint_patches(c, PATCHES, {
        "reveal": (EF.WALL, 0.86, 0.74), "sill": (EF.METAL, 0.95, 0.85),
        "blank": (EF.BLANK, 1.0, 0.5), "cheek": (EF.BACK, 1.0, 0.66),
        "inner": (EF.FRONT, 0.88, 0.72), "rim": (EF.FRONT, 1.02, 1.0),
        "inner_end": (ID_FEND, 0.88, 0.72), "rim_end": (ID_FEND, 1.02, 1.0),
        "deck": (EF.CONC, 0.78, 0.62), "soffit": (EF.FRONT, 0.90, 0.60),
        "lobby": (EF.GROUND, 0.92, 0.62), "metal": (EF.EDGE, 1.0, 0.95),
        "vent": (EF.PLANT, 0.72, 0.95), "plant_top": (EF.FELT, 1.05, 1.0),
        "plant_side": (EF.PLANT, 1.0, 1.0), "foot": (EF.CONC, 0.9, 0.7),
        "jamb": (EF.WALL, 0.96, 0.9), "jamb_end": (ID_END, 0.96, 0.9)})


# =================================================================== checks
def check_regions():
    rects = dict(REGIONS)
    rects["floor"] = FLOOR.rect
    bad = atlas.region_problems(rects, ATLAS, bands_top=FAR_ROWS[2] + STOREY * PPF)
    far = {k: (x, y, w * PPF, STOREY * PPF) for k, (x, y, w) in FAR.items() if k != "rear"}
    far.update(PATCHES)
    bad += atlas.region_problems(far, ATLAS, gap=6, bands_top=EDGE_Y0 + EDGE_H * PPM)
    if bad:
        raise ValueError("atlas layout: " + "; ".join(bad))


def weather(c):
    """Where the weather goes. WALL repeats up the wall every storey, so it
    takes noise and the short runs each element's top joint sheds; GROUND's V
    is height, so soil and splash lie at its foot."""
    w = weathering.Weather(c, clean=EF.PANES, steel=(EF.EDGE, EF.METAL, EF.PLANT, EF.FELT))
    w.grime()
    w.fade((EF.FRONT, ID_END, ID_FEND, EF.EDGE), amount=0.06)
    w.wash((EF.WALL, ID_END, EF.GROUND), amount=0.014)
    w.runs(0, ATLAS, WALL_Y0, WALL_Y0 + GRID.rows, (EF.WALL,), 0.12, fall=30.0, lo=0.5, hi=2.0)
    x, y, rw, rh = REGIONS["end"]
    w.runs(x, x + rw, y, y + rh, (ID_END,), 0.12, fall=30.0, lo=0.5, hi=2.0)
    w.plinth(0, ATLAS, GROUND_Y0, GROUND_Y0 + GRID.rows, (EF.GROUND,))
    w.add("D", 0, ATLAS, ROOF_Y0 - 6, ROOF_Y0 + 78, lambda Y, X, nz: 0.10 * nz("blotch"),
          (EF.FELT,))
    for name, mid in (("front", EF.FRONT), ("front_end", ID_FEND)):
        x, y, rw, rh = REGIONS[name]
        w.runs(x - 2, x + rw + 2, y, y + rh, (mid,), 0.24, fall=30.0, lo=0.5, hi=1.9)
    for name in WINDOWS:
        x, y, rw, rh = REGIONS[name]
        w.window(x, y, rw, rh, y + 2.6, y + rh, m(0.055), (EF.METAL,), (EF.SASH,))
    x, y, rw, rh = REGIONS["entrance"]
    w.door(x, x + rw, y, y + rh, (EF.DOOR,))
    for name in ("g_front", "g_rear", "g_side"):
        x, y, wd = FAR[name]
        w.splash(x - 3, x + wd * PPF + 3, y, y + STOREY * PPF, (EF.GROUND,), ppm=PPF, specks=0.0)
    DF.weather(w, FLOOR, EF.FLOOR)
    return w


# ================================================================ resolving
def paint(ss=atlas.SS):
    """Paint once: ids, shade, AO and height. Colour comes later, per variant."""
    check_regions()
    c = atlas.Canvas(ATLAS, ss, PPM)
    paint_ribs(c)
    EF.paint_elements(c, WALL_Y0, GRID, grain=0.25, tone=0.035, joint=0.66)
    EF.paint_felt(c, ROOF_Y0, 3.0, ROOF_PPV)
    EF.paint_sheet(c, 0.0, EDGE_Y0, ATLAS / GRID.ppu, EDGE_H, PPM, seam=1.8, top=0.0, wrap=True)
    c.check_bands(BAND_IDS)
    paint_far(c)
    paint_end(c)
    paint_openings(c)
    paint_balconies(c)
    paint_plant(c)
    DF.paint(c, FLOOR, EF.FLOOR)
    paint_patches(c)

    c.shade *= 1.0 + 0.016 * atlas.noise(c, 3, 40.0) + 0.008 * atlas.noise(c, 4, 8.0)
    pores = atlas.noise(c, 9, 0.7)
    cast = np.isin(c.mid, (EF.GROUND, EF.CONC, EF.FRONT, ID_FEND, EF.BACK))
    c.shade[cast] *= 1.0 + 0.016 * pores[cast]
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
    for i, key in ((EF.WALL, "wall"), (ID_END, "end"), (EF.FRONT, "front"), (EF.BACK, "back"),
                   (EF.GROUND, "ground"), (EF.EDGE, "edge"), (EF.SASH, "sash")):
        t[i] = pal[key]
    t[ID_FEND] = pal["front"]
    return t


def export(out_dir, ss=atlas.SS):
    os.makedirs(out_dir, exist_ok=True)
    c = paint(ss)
    cav = atlas.cavity(c, radius_px=1.5, depth_m=0.012)
    cav[c.mid == EF.WALL] *= 0.4
    c.weather.dust(cav, (EF.WALL, EF.GROUND, ID_END), 0.10)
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
