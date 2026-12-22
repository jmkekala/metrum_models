# SPDX-License-Identifier: GPL-3.0-or-later

"""Albedo, ORM, normal and emission atlas for elementtitalo_parveketornit,
and the layout build.py maps into.

build.py imports the levels, openings, columns and region rects from here, so
the pixel layout and the UVs cannot drift apart. Importing this module only
defines those constants; the painting runs when paint() is called and is
rasterised by scripts/atlas.py (numpy and scipy; Pillow to save).

    python3 facade_atlas.py export      # writes every map into ./export

Seven storeys at 64 texels a metre do not fit 1024 rows, so nothing here is a
full-height band. A wall element is a region: its joint is painted along its
left edge and its foot, build.py starts every element on that edge, and one
region serves elements of any width up to its own. Rows from the bottom:

    y    8 ..   56   ROOF    felt, tiles in U and every 2.0 m in V
    y   68 ..  298   elements: coloured (3.0 m), white (3.6 m, the roof edge
                     on top); a storey of stair glazing; windows
    y  307 ..  569   a balcony storey, the top one, their sides; entrance
    y  577 ..  667   LOD2's wall tiles, a storey each, 25 px/m
    y  675 ..  920   LOD3's whole elevations, 10.7 px/m; ground-storey element
    y  929 .. 1019   windows, patches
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

ASSET = "elementtitalo_parveketornit"
ATLAS = 1024
PPM = 64.0

# ------------------------------------------------------------ levels, metres
STOREY = 3.0
FLOORS = tuple(3.0 * k for k in range(1, 7))     # the six residential storeys
Z_WHITE = 18.0                  # the white top storey's foot
Z_ROOF = 21.6                   # the roof edge
Z_STAIR, Z_CAP = 22.6, 22.9     # a stair bay's walls end; its cap's top
EDGE_H = 0.30                   # the sheet edge, the head of the white element
PARAPET = 1.10                  # the end terraces', over the top storey's floor

# ------------------------------------------------- plan, metres from the axis
HX = 30.60
Y_F, Y_S, Y_E, Y_R, Y_T = -5.90, -6.80, -6.70, 5.10, 6.90   # street wall, stair
                                # bays, bay windows, yard wall, balcony towers
STAIRS = (-21.6, 0.0, 21.6)
STAIR_W = 4.20
ERK_X, ERK_W = 5.00, 3.00       # the bay windows, either side of each stair
ERKERS = tuple(a + s * ERK_X for a in STAIRS for s in (-1.0, 1.0))
END_IN = 2.40                   # the top storey's setback at the ends
TOWER_P, TOWER_W = 6.40, 4.20
TOWERS = tuple(TOWER_P * k for k in range(-4, 5))
TOWER_D = Y_T - Y_R             # 1.80
GAP_W = TOWER_P - TOWER_W       # the yard wall between two towers: 2.20

# ------------------------------------------------------------------ openings
WINDOW = (1.50, 1.40)
ERK_WIN = (2.40, 1.40)
SLOT = (0.45, 1.40)             # a bay window's cheek
STORE = (1.20, 0.50)
STRIP_W = 2.20                  # the stair glazing
ENTRANCE = (2.40, 2.60)
LEAF_W, LEAF_H = 1.00, 2.10
LOBBY = 0.90
TDOOR = (1.00, 2.15)            # onto an end terrace
SILL, STORE_SILL = 0.90, 1.90
WIN_NAMES = ("win_a", "win_b", "win_c", "win_d")

# A balcony storey, metres over its floor: panel, glazing, the next slab.
B_RAIL, B_SLAB = 1.00, 2.78
TOP_H, TOP_CAP = 4.10, 3.92     # the top one: to the cap's top, to its underside
TOP_BAR = 2.70                  # a transom under its row of upper lights
Z_SOFFIT = B_SLAB               # 2.78, the lowest slab's underside
Z_TOWER = Z_WHITE + TOP_H       # 22.10

# --------------------------------------------------------------- the layout
ROOF_Y0, ROOF_H, ROOF_PPV = 8, 48, 24.0
EL_W, GR_W = 5.80, 3.70         # the widest element; the widest at the ground
R1, R2, R3, R4, R5 = 68.0, 307.0, 577.0, 675.0, 929.0
PPF, PPM3 = 25.0, 10.7


def _sz(w, h, q=PPM):
    return (w * q, h * q)


REGIONS = {
    "wall": (6.0, R1) + _sz(EL_W, STOREY),
    "white": (386.0, R1) + _sz(EL_W, STOREY + 0.6),
    "strip": (766.0, R1) + _sz(STRIP_W, STOREY),
    "win_c": (917.0, R1) + _sz(*WINDOW), "win_d": (917.0, R1 + 98.0) + _sz(*WINDOW),
    "bal": (6.0, R2) + _sz(TOWER_W, STOREY),
    "bal_top": (283.0, R2) + _sz(TOWER_W, TOP_H),
    "side": (560.0, R2) + _sz(TOWER_D, STOREY),
    "side_top": (684.0, R2) + _sz(TOWER_D, TOP_H),
    "entrance": (808.0, R2) + _sz(*ENTRANCE),
    "slot": (971.0, R2) + _sz(*SLOT),
    "store": (6.0, R2 + 204.0) + _sz(*STORE),
    "ground": (690.0, R4) + _sz(GR_W, STOREY),
    "tdoor": (936.0, R4) + _sz(*TDOOR),
    "erk_a": (6.0, R5) + _sz(*ERK_WIN), "erk_b": (168.0, R5) + _sz(*ERK_WIN),
    "win_a": (330.0, R5) + _sz(*WINDOW), "win_b": (434.0, R5) + _sz(*WINDOW),
}
FLOOR = DF.Floor(808.0, R2 + 176.0, ENTRANCE[0], LOBBY)


def _row(y, q, gap, spec):
    out, x = {}, 6.0
    for name, w, h in spec:
        out[name] = (x, y, w * q, h * q)
        x += w * q + gap
    return out


# LOD2's tiles: name -> metres wide, high. "pair" has two windows, "one" one.
TILES = _row(R3, PPF, 7.0, (
    ("pair", EL_W, STOREY), ("one", 3.0, STOREY), ("wpair", EL_W, 3.6), ("wone", EL_W, 3.6),
    ("erk", ERK_W, STOREY), ("erk_side", Y_F - Y_E, STOREY), ("gone", 3.0, STOREY),
    ("gpair", EL_W, STOREY), ("stair", STAIR_W, STOREY)))
# LOD3's elevations, from the ground
MID_W, END_W, GABLE_W = 17.40, 6.90, Y_R - Y_F
YEND_W = HX - TOWERS[-1] - TOWER_W / 2.0         # 2.90
FAR = _row(R4, PPM3, 8.0, (
    ("mid", MID_W, Z_ROOF), ("end", END_W, Z_ROOF), ("stair", STAIR_W, Z_STAIR),
    ("gable", GABLE_W, Z_ROOF), ("gap", GAP_W, Z_ROOF), ("yend", YEND_W, Z_ROOF),
    ("tower", TOWER_W, Z_TOWER), ("tside", TOWER_D, Z_TOWER),
    ("erk", ERK_W, 15.0), ("erk_side", Y_F - Y_E, 15.0)))
PATCHES = {name: (546.0 + 18.0 * (i % 12), R5 + 4.0 + 18.0 * (i // 12), 9.0, 9.0)
           for i, name in enumerate((
               "reveal", "wreveal", "sill", "blank", "soffit", "slab", "under", "steel",
               "steel_top", "cap_under", "post", "deck", "coping", "inner", "wall", "white",
               "lobby", "lobby_soffit", "rim", "vent", "vent_top", "hatch", "bay_top", "well",
               "tower_back", "strip_side"))}

# -------------------------------------------------------------- material ids
ID_WHITE, ID_BGLASS, ID_PANEL, ID_STEEL, ID_LEAF, ID_OPEN, ID_WJOINT = range(32, 39)
SURFACE = dict(EF.SURFACE)
SURFACE.update({EF.WALL: (0.84, 0.0), EF.GROUND: (0.86, 0.0), EF.SASH: (0.42, 0.0),
                ID_WHITE: (0.84, 0.0), ID_BGLASS: (0.22, 0.0), ID_PANEL: (0.52, 0.0),
                ID_STEEL: (0.46, 0.0), ID_LEAF: (0.42, 0.0), ID_OPEN: (0.70, 0.0),
                ID_WJOINT: (0.80, 0.0), EF.FLOOR: DF.SURFACE})
FIXED = dict(EF.FIXED)
FIXED.update({EF.JOINT: (122, 114, 104), ID_WJOINT: (146, 145, 140), EF.GLASS: glazing.BASE,
              EF.FLOOR: DF.COLOUR, EF.SASH: (224, 222, 215), EF.METAL: (188, 188, 184),
              EF.CONC: (214, 212, 204), EF.EDGE: (196, 197, 194), EF.DOOR: (206, 205, 199),
              ID_BGLASS: (150, 157, 154), ID_OPEN: (96, 99, 97)})

# ------------------------------------------------------------------ palettes
VARIANTS = {
    # elements, top storey and stair bays, ground storey, steel caps, door leaf
    "beige_white": {"wall": (203, 175, 139), "white": (222, 219, 210), "ground": (137, 130, 121),
                    "steel": (94, 104, 116), "leaf": (78, 94, 112)},
    "pink_grey": {"wall": (190, 150, 138), "white": (206, 205, 200), "ground": (120, 116, 114),
                  "steel": (98, 102, 106), "leaf": (112, 66, 62)},
    "yellow_white": {"wall": (212, 187, 126), "white": (223, 220, 209), "ground": (150, 143, 130),
                     "steel": (96, 110, 102), "leaf": (76, 96, 85)},
    "pale_green_white": {"wall": (165, 178, 154), "white": (220, 219, 210),
                         "ground": (128, 130, 124), "steel": (116, 82, 74), "leaf": (118, 78, 68)},
}
DEFAULT_VARIANT = "beige_white"
BAND_IDS = {"ROOF": ((2, 62), {EF.FELT})}

JOINT_PX = 2.4                  # an element's joint, 37 mm
GROOVE = 0.60                   # the ground storey's grooves


def pick(*key):
    """Which of the four painted windows goes where."""
    return WIN_NAMES[int(atlas.hash_int(17, *key)) % 4]


# ================================================================= elements
def paint_element(c, name, mid, joint, seed):
    """One wall element: smooth painted concrete with its joint along the left
    edge and the foot."""
    x, y, w, h = REGIONS[name]
    b = 4
    c.paint(x - b, x + w + b, y - b, y + h + b, mid, 1.0, 1.0, height=0.0)
    sy, sx, Y, X = c.field(x - b, x + w + b, y - b, y + h + b)
    grain = 0.7 * atlas.noise(c, seed, 0.7)[sy, sx] + 0.4 * atlas.noise(c, seed + 1, 2.0)[sy, sx]
    c.shade[sy, sx] = 1.0 + 0.010 * grain + 0.016 * atlas.noise(c, seed + 2, 26.0)[sy, sx]
    c.height[sy, sx] = 0.0006 * grain
    if name == "ground":
        n = int(round(STOREY / GROOVE))
        for k in range(1, n):
            z = y + k * GROOVE * PPM
            c.mul(x - b, x + w + b, z - 1.0, z + 1.0, 0.70, ao=0.75)
            c.lift(x - b, x + w + b, z - 1.0, z + 1.0, -0.018)
    for box in ((x - b, x + JOINT_PX, y - b, y + h + b), (x - b, x + w + b, y - b, y + JOINT_PX)):
        c.paint(*box, joint, 0.62 if joint == mid else 1.0, 0.70, height=-0.012)
    return x, y, w, h


def paint_elements(c):
    paint_element(c, "wall", EF.WALL, EF.JOINT, 20)
    paint_element(c, "ground", EF.GROUND, EF.GROUND, 26)
    x, y, w, h = paint_element(c, "white", ID_WHITE, ID_WJOINT, 32)
    # the roof's sheet edge over the top storey's element
    e = y + h - EDGE_H * PPM
    c.paint(x - 4, x + w + 4, e, y + h + 4, EF.EDGE, 1.0, 1.0, height=0.020)
    c.mul(x - 4, x + w + 4, e - 1.6, e, 0.74, ao=0.75)
    c.paint(x - 4, x + w + 4, e, e + 1.2, EF.EDGE, 0.82, 0.9)
    for k in range(4):
        xs = x + 40.0 + 128.0 * k
        c.mul(xs, xs + 1.0, e, y + h + 4, 0.86, ao=0.9)


# ================================================================= openings
def paint_strip(c, x, y, q, fine=True, bleed=3):
    """A storey of the stair's glazing, periodic in V: three lights by three,
    a deeper rail at each landing."""
    w, h = STRIP_W * q, STOREY * q
    b = bleed
    c.paint(x - b, x + w + b, y - b, y + h + b, EF.SASH, 0.98, 1.0, height=0.0)
    if not fine:
        a0, z = round(x), round(y)
        c.paint(a0, a0 + round(w), z, round(y + h), EF.SASH, 0.86, 0.95, height=0.0)
        f = 1 if q < 20 else 2
        for p0, p1 in bars(a0, a0 + round(w) - f, (0.0, 0.31, 0.69, 1.0), f):
            for v0, v1 in bars(z, round(y + h), (0.0, 0.30, 0.66, 1.0), f):
                c.paint(p0, p1, v0, v1, EF.GLASS, 0.96, 0.9, height=0.0)
        return
    f, r = 0.055 * q, 0.10 * q
    cuts_x = [0.0, 0.31, 0.69, 1.0]
    cuts_y = [0.0, 0.30, 0.66, 1.0]
    for i in range(3):
        for j in range(3):
            a, d = x + cuts_x[i] * w + f / 2.0, x + cuts_x[i + 1] * w - f / 2.0
            z0 = y + cuts_y[j] * h + (r if j == 0 else f / 2.0)
            z1 = y + cuts_y[j + 1] * h - (r if j == 2 else f / 2.0)
            c.bevel(a - f / 2, d + f / 2, z0 - f / 2, z1 + f / 2, 0.012, 0.9)
            c.paint(a, d, z0, z1, EF.GLASS, 1.0, 0.9, height=0.0)
    c.mul(x - b, x + w + b, y - 0.5, y + 0.5, 0.80)


def paint_entrance(c, x, y, q, bleed):
    """The street door's screen at *q* px a metre: a painted leaf with a tall
    pane between two side lights, under a transom light, in light metal."""
    w, h = ENTRANCE[0] * q, ENTRANCE[1] * q
    c.paint(x - bleed, x + w + bleed, y - bleed, y + h + bleed, EF.DOOR, 0.92, 0.85, height=0.0)
    f = 0.06 * q
    head = y + LEAF_H * q
    l0, l1 = x + (w - LEAF_W * q) / 2.0, x + (w + LEAF_W * q) / 2.0

    def pane(a, b, z0, z1):
        c.paint(a, b, z0, z1, EF.GLASS, 1.0, 0.8, height=0.0)
    pane(x + f, l0 - f, y + 0.45 * q, head - f / 2)
    pane(l1 + f, x + w - f, y + 0.45 * q, head - f / 2)
    for a, b in ((x + f, l0 - f), (l0, l1), (l1 + f, x + w - f)):
        pane(a, b, head + f, y + h - f)
    c.paint(l0, l1, y, head, ID_LEAF, 1.0, 0.92, height=0.0)
    c.bevel(l0, l1, y + 1, head, 0.018, 1.0)
    for a in (l0, l1):
        c.mul(a - 0.5, a + 0.5, y, head, 0.55, ao=0.7)
    c.mul(l0, l1, head - 0.5, head + 0.5, 0.55, ao=0.7)
    pane(l0 + 0.17 * q, l1 - 0.17 * q, y + 0.40 * q, head - 0.17 * q)
    c.paint(l0 + 2, l1 - 2, y + 2, y + 0.22 * q, EF.HANDLE, 0.92, 0.9, height=0.02)
    c.paint(l1 - 0.12 * q, l1 - 0.08 * q, y + 0.85 * q, y + 1.30 * q, EF.HANDLE, 1.0, 1.0,
            height=0.045)
    c.paint(x, x + w, y, y + 1.4, EF.METAL, 0.62, 0.7)


def paint_tdoor(c, x, y, q, bleed):
    w, h = TDOOR[0] * q, TDOOR[1] * q
    f = 0.09 * q
    c.paint(x - bleed, x + w + bleed, y - bleed, y + h + bleed, EF.SASH, 0.97, 0.95, height=0.0)
    c.paint(x + f, x + w - f, y + 0.55 * q, y + h - f, EF.GLASS, 1.0, 0.9, height=0.0)
    c.bevel(x + f, x + w - f, y + f, y + 0.55 * q - f, 0.010, 1.0)


def paint_openings(c):
    for n, name in enumerate(WIN_NAMES):
        x, y, _w, _h = REGIONS[name]
        EF.paint_window(c, x, y, *WINDOW, PPM, vent=0.50 if n < 2 else 0.62,
                        side="left" if n % 2 else "right", bleed=3)
    for name, side in (("erk_a", "left"), ("erk_b", "right")):
        x, y, w, h = REGIONS[name]
        EF.paint_window(c, x, y, *ERK_WIN, PPM, vent=0.55, side=side, bleed=3)
        # a second mullion: the wide light is two
        xm = x + (0.55 + 0.925) * PPM if side == "left" else x + 0.925 * PPM
        c.paint(xm - 2.6, xm + 2.6, y + 0.045 * PPM, y + h, EF.SASH, 1.0, 1.0, height=0.010)
        c.mul(xm - 0.35, xm + 0.35, y + 0.045 * PPM, y + h, 0.70, ao=0.8)
    x, y, _w, _h = REGIONS["slot"]
    EF.paint_window(c, x, y, *SLOT, PPM, vent=0, bleed=3)
    x, y, _w, _h = REGIONS["store"]
    EF.paint_window(c, x, y, *STORE, PPM, vent=0.60, side="left", bleed=3)
    x, y, _w, _h = REGIONS["strip"]
    paint_strip(c, x, y, PPM)
    x, y, _w, _h = REGIONS["entrance"]
    paint_entrance(c, x, y, PPM, bleed=3)
    x, y, _w, _h = REGIONS["tdoor"]
    paint_tdoor(c, x, y, PPM, bleed=3)


# ================================================================ balconies
# a front's lights, (share of the width, panes across, panes up, open)
LIGHTS = {"front": ((0.25, 1, 1, True), (0.25, 2, 3, False), (0.25, 2, 3, False),
                    (0.25, 2, 3, False)),
          "side": ((0.5, 2, 3, False), (0.5, 2, 3, False))}


def paint_balcony(c, x, y, w, q, lights, seed, top=False, fine=True, bleed=3):
    """One storey of a balcony tower from its floor up, *w* metres wide, at
    *q* px a metre: a pale solid panel under a rail, opaque glazing in a grid
    of white bars, and the next slab's white edge; the *top* one has a row of
    upper lights and the steel cap instead. One light stands open, so the
    screen reads as a screen."""
    X0, X1 = x - bleed, x + w * q + bleed
    end = TOP_H if top else STOREY
    lo, hi = (bleed, bleed) if fine else (0, 0)
    c.paint(X0, X1, y - lo, y + end * q + hi, EF.SASH, 1.0, 1.0, height=0.0)
    # the panel: plates between posts, a dark slit at its foot
    rail = B_RAIL * q
    c.paint(X0, X1, y - lo, y + rail, ID_PANEL, 0.97, 1.0, height=0.0)
    c.paint(X0, X1, y - lo, y + max(0.05 * q, 0.8), ID_PANEL, 0.60, 0.65, height=0.0)
    n = max(2, int(round(w / 1.05)))
    if fine:
        for k in range(n + 1):
            xs = x + k * w * q / n
            c.mul(xs - 0.8, xs + 0.8, y, y + rail, 0.72, ao=0.8)
            c.lift(xs - 0.8, xs + 0.8, y, y + rail, -0.012)
        c.mul(X0, X1, y + rail - 0.09 * q, y + rail - 0.055 * q, 0.70, ao=0.8)
    c.paint(X0, X1, y + rail - 0.055 * q, y + rail, EF.SASH, 1.0, 1.0,
            height=0.025 if fine else 0.0)

    def screen(z0, z1, rows_of):
        post, bar = 0.09, 0.045 if fine else 0.055
        a = x + post * q
        span = (w - 2.0 * post) * q
        for i, (share, cols, rows, opened) in enumerate(lights):
            b = a + share * span
            rows = rows_of(rows)
            g = 0.045 * q
            for r in range(rows):
                for k in range(cols):
                    l0 = a + g + (b - a - 2 * g) * k / cols + (bar * q / 2 if k else 0.0)
                    l1 = a + g + (b - a - 2 * g) * (k + 1) / cols - (bar * q / 2 if k < cols - 1
                                                                    else 0.0)
                    p0 = z0 + (z1 - z0) * r / rows + (bar * q / 2 if r else 0.0)
                    p1 = z0 + (z1 - z0) * (r + 1) / rows - (bar * q / 2 if r < rows - 1 else 0.0)
                    tone = 0.93 + 0.16 * float(atlas.hash_unit(seed, i, r, k))
                    c.paint(l0, l1, p0, p1, ID_OPEN if opened else ID_BGLASS, tone,
                            0.75 if opened else 0.95, height=-0.010 if fine else 0.0)
                    if fine:
                        c.mul(l0, l1, p1 - 1.2, p1, 0.82, ao=0.8)
            a = b
    if top:
        screen(y + (B_RAIL + 0.04) * q, y + (TOP_BAR - 0.05) * q, lambda r: r)
        screen(y + (TOP_BAR + 0.05) * q, y + (TOP_CAP - 0.09) * q, lambda r: 2 if r > 1 else 1)
        c.paint(X0, X1, y + TOP_CAP * q, y + end * q + hi, ID_STEEL, 1.0, 1.0, height=0.0)
    else:
        screen(y + (B_RAIL + 0.04) * q, y + (B_SLAB - 0.07) * q, lambda r: r)
        c.mul(X0, X1, y + (B_SLAB - 0.03) * q, y + B_SLAB * q, 0.80, ao=0.8)
        c.paint(X0, X1, y + B_SLAB * q, y + end * q + hi, EF.CONC, 1.05, 1.0, height=0.0)


def paint_balconies(c):
    for name, kind, top in (("bal", "front", False), ("bal_top", "front", True),
                            ("side", "side", False), ("side_top", "side", True)):
        x, y, w, _h = REGIONS[name]
        paint_balcony(c, x, y, w / PPM, PPM, LIGHTS[kind], 51 + len(name), top)


# ================================================================ far tiers
def far_ground(c, x, y, w, q):
    c.paint(x - 4, x + w * q + 4, y - 4, y + STOREY * q, EF.GROUND, 0.955, 0.95, height=0.0)
    for k in range(1, 5):
        z = y + k * GROOVE * q
        c.mul(x - 4, x + w * q + 4, z - 0.3, z + 0.3, 0.88)


def bars(a, b, cuts, least=1.0):
    """The panes between a and b px, split at the shares *cuts*: whole pixels,
    so a far tier's one-pixel frame is not halved between two and lost."""
    lines = [int(round(a + t * (b - a))) for t in cuts]
    out = [(p + int(least), q) for p, q in zip(lines, lines[1:])]
    return [(p, max(q, p + 1)) for p, q in out]


def far_window(c, x, y, q, size, seed):
    """A window on a far tier's wall, centred on x px over sill y px."""
    w, h = size[0] * q, size[1] * q
    a, b = round(x - w / 2.0), round(x + w / 2.0)
    z0, z1 = round(y), round(y + h)
    c.paint(a, b, z0, z1, EF.SASH, 0.90, 0.95, height=0.0)
    vent = 0.55 / size[0]
    cuts = [0.0, 1.0] if size[0] < 0.8 else [0.0, vent, 1.0]
    if size[0] > 2.0:
        cuts = [0.0, vent, vent + (1.0 - vent) / 2.0, 1.0]
    if not seed % 2:
        cuts = [1.0 - t for t in reversed(cuts)]
    f = 1 if q < 20 else 2
    for p0, p1 in bars(a, b - f, cuts, f):
        c.paint(p0, p1, z0 + f, z1 - f, EF.GLASS, 0.96, 0.9, height=0.0)


def paint_tiles(c):
    """LOD2's storeys, joints and windows in one quad each."""
    q = PPF

    def base(name, mid, joint):
        x, y, w, h = TILES[name]
        c.paint(x - 3, x + w + 3, y - 3, y + h + 3, mid, 1.0, 0.98, height=0.0)
        c.paint(x - 3, x + w + 3, y - 3, y + 0.037 * q, joint, 1.0, 0.85)
        if name in ("pair", "wpair"):
            c.paint(x - 3, x + 0.037 * q, y - 3, y + h + 3, joint, 1.0, 0.85)
        if h > STOREY * q + 1:
            c.paint(x - 3, x + w + 3, y + (3.6 - EDGE_H) * q, y + h + 3, EF.EDGE, 0.98, 1.0)
        return x, y, w, h
    for name, mid, joint, at in (
            ("pair", EF.WALL, EF.JOINT, (-1.5, 1.5)), ("one", EF.WALL, EF.JOINT, (0.0,)),
            ("wpair", ID_WHITE, ID_WJOINT, (-1.5, 1.5)), ("wone", ID_WHITE, ID_WJOINT, (0.0,))):
        x, y, w, _h = base(name, mid, joint)
        for i, s in enumerate(at):
            far_window(c, x + w / 2.0 + s * q, y + SILL * q, q, WINDOW, i)
    x, y, w, _h = base("erk", EF.WALL, EF.JOINT)
    far_window(c, x + w / 2.0, y + SILL * q, q, ERK_WIN, 1)
    x, y, w, _h = base("erk_side", EF.WALL, EF.JOINT)
    far_window(c, x + w / 2.0, y + SILL * q, q, SLOT, 0)
    for name, at in (("gone", ((0.0, STORE, STORE_SILL),)),
                     ("gpair", ((-1.5, WINDOW, SILL), (1.5, WINDOW, SILL)))):
        x, y, w, h = TILES[name]
        far_ground(c, x, y, w / q, q)
        c.paint(x - 3, x + w + 3, y + h, y + h + 3, EF.GROUND, 0.955, 0.95)
        for s, size, sill in at:
            far_window(c, x + w / 2.0 + s * q, y + sill * q, q, size, 1)
    x, y, w, _h = base("stair", ID_WHITE, ID_WJOINT)
    paint_strip(c, x + (w - STRIP_W * q) / 2.0, y, q, fine=False, bleed=0)


def paint_elevation(c, key, items, white_from=Z_WHITE, joints=()):
    """A whole elevation at PPM3: ground storey, coloured storeys, white top.
    *items*: (metres from the left edge, sill, size)."""
    x, y, w, h = FAR[key]
    q = PPM3
    c.paint(x - 4, x + w + 4, y - 3, y + h + 4, EF.WALL, 1.0, 0.98, height=0.0)
    if white_from < h / q:
        c.paint(x - 4, x + w + 4, y + white_from * q, y + h + 4, ID_WHITE, 1.0, 0.98)
    far_ground(c, x, y, w / q, q)
    for s in joints:
        c.mul(x + s * q - 0.3, x + s * q + 0.3, y + STOREY * q, y + h, 0.70)
    for k in range(1, 8):
        z = y + k * STOREY * q
        if z < y + h - 2:
            c.mul(x - 4, x + w + 4, z - 0.3, z + 0.3, 0.70)
    if abs(h - Z_ROOF * q) < 0.5:
        c.paint(x - 4, x + w + 4, y + (Z_ROOF - EDGE_H) * q, y + h + 4, EF.EDGE, 0.98, 1.0)
    for n, (s, z, size) in enumerate(items):
        far_window(c, x + s * q, y + z * q, q, size, n)


def run_items(x0, x1):
    """The street wall's windows between x0 and x1 as (from x0, sill, size),
    the bay windows' own left out."""
    out = [(x - x0, z + SILL, WINDOW) for z in FLOORS for x in street_columns(z) if x0 < x < x1]
    out += [(x - x0, z, size) for x, z, size in ground_items() if x0 < x < x1]
    return out


def street_columns(z):
    """The windows in the street wall's own plane at floor *z*."""
    mid = [s * (10.8 + d) for s in (-1.0, 1.0) for d in (-1.5, 1.5)]
    return sorted(mid + (list(ERKERS) if z >= Z_WHITE else [-29.4, 29.4]))


def ground_items():
    """The street's ground storey: stores under the bay windows, clubrooms and
    the laundry between them."""
    return [(x, STORE_SILL, STORE) for x in ERKERS] + \
        [(s * (10.8 + d), SILL, WINDOW) for s in (-1.0, 1.0) for d in (-1.5, 1.5)]


def paint_far(c):
    paint_elevation(c, "mid", run_items(2.1, 19.5), joints=(5.8, 11.6))
    paint_elevation(c, "end", run_items(-30.6, -23.7))
    col = [(GABLE_W / 2.0, z + SILL, WINDOW) for z in FLOORS[:-1]]
    # the last two: what shows of a terrace's window and door over its parapet
    paint_elevation(c, "gable", col + [(GABLE_W / 2.0, STORE_SILL, STORE),
                                       (GABLE_W / 2.0 + 0.8, Z_WHITE + 1.2, (WINDOW[0], 1.1)),
                                       (GABLE_W / 2.0 - 1.0, Z_WHITE + 1.2, (0.79, 1.0))],
                    joints=(3.0, 8.0))
    for key in ("gap", "yend"):
        w = FAR[key][2] / PPM3
        s = w / 2.0 if key == "gap" else yard_end_s()
        items = [(s, z + SILL, WINDOW) for z in FLOORS]
        paint_elevation(c, key, items + [(s, STORE_SILL, STORE)])
    # a stair bay: white over the ground storey, glazing, the door
    q = PPM3
    paint_elevation(c, "stair", (), white_from=STOREY)
    x, y, w, h = FAR["stair"]
    for z in FLOORS:
        paint_strip(c, x + (w - STRIP_W * q) / 2.0, y + z * q, q, fine=False, bleed=0)
    # a bay window's front and cheek, from their foot
    for key, size in (("erk", ERK_WIN), ("erk_side", SLOT)):
        x, y, w, h = FAR[key]
        c.paint(x - 4, x + w + 4, y - 3, y + h + 4, EF.WALL, 1.0, 0.98, height=0.0)
        for k in range(5):
            if k:
                c.mul(x - 4, x + w + 4, y + k * STOREY * q - 0.3, y + k * STOREY * q + 0.3,
                      0.70)
            far_window(c, x + w / 2.0, y + (k * STOREY + SILL) * q, q, size, 1)
    # a balcony tower from the ground: posts before a dark bay, slabs, screens
    for key, kind in (("tower", "front"), ("tside", "side")):
        x, y, w, h = FAR[key]
        wm = w / q
        c.paint(x - 4, x + w + 4, y - 3, y + Z_SOFFIT * q, EF.GROUND, 0.62, 0.55, height=0.0)
        c.mul(x - 4, x + w + 4, y + (Z_SOFFIT - 0.9) * q, y + Z_SOFFIT * q, 0.72)
        # a side's U runs from the front back to the wall; the posts are the front's
        for s in (POST_IN, wm - POST_IN) if key == "tower" else ():
            c.paint(x + (s - POST_R) * q, x + (s + POST_R) * q, y - 3, y + Z_SOFFIT * q, EF.CONC,
                    0.92, 0.9)
        c.paint(x - 4, x + w + 4, y + Z_SOFFIT * q, y + STOREY * q, EF.CONC, 1.05, 1.0)
        for n, z in enumerate(FLOORS):
            paint_balcony(c, x, y + z * q, wm, q, LIGHTS[kind], 80 + n, n == 5, fine=False,
                          bleed=4)
        c.paint(x - 4, x + w + 4, y + h, y + h + 4, ID_STEEL, 1.0, 1.0)


POST_IN, POST_R = 0.35, 0.15    # a tower's posts: in from its edges; their radius


def yard_end_s():
    """The end window of the yard wall, metres from the block's corner."""
    return 1.35


def paint_patches(c):
    atlas.paint_patches(c, PATCHES, {
        "reveal": (EF.WALL, 0.90, 0.78), "wreveal": (ID_WHITE, 0.90, 0.78),
        "sill": (EF.METAL, 1.0, 0.9), "blank": (EF.BLANK, 1.0, 0.5),
        "soffit": (EF.WALL, 0.90, 0.66), "slab": (EF.CONC, 1.02, 0.95),
        "under": (EF.CONC, 0.84, 0.60), "steel": (ID_STEEL, 1.0, 1.0),
        "steel_top": (ID_STEEL, 1.06, 1.0), "cap_under": (ID_STEEL, 0.86, 0.7),
        "post": (EF.CONC, 0.92, 0.88), "deck": (EF.FLOOR, 0.96, 0.75),
        "coping": (EF.EDGE, 1.0, 1.0), "inner": (ID_WHITE, 0.92, 0.80),
        "wall": (EF.WALL, 1.0, 0.95), "white": (ID_WHITE, 1.0, 0.98),
        "lobby": (EF.GROUND, 0.92, 0.66), "lobby_soffit": (EF.CONC, 0.90, 0.60),
        "rim": (EF.EDGE, 0.98, 1.0), "vent": (EF.EDGE, 0.82, 0.95),
        "vent_top": (EF.EDGE, 0.72, 1.0), "hatch": (EF.EDGE, 0.92, 1.0),
        "bay_top": (EF.EDGE, 0.96, 1.0), "well": (EF.FLOOR, 0.88, 0.70),
        "tower_back": (ID_PANEL, 0.90, 0.85), "strip_side": (ID_WHITE, 0.90, 0.80)})


# =================================================================== checks
def check_regions():
    rects = dict(REGIONS)
    rects.update(PATCHES)
    rects.update({"tile_" + k: r for k, r in TILES.items()})
    rects.update({"far_" + k: r for k, r in FAR.items()})
    rects["floor"] = FLOOR.rect
    bad = atlas.region_problems(rects, ATLAS, bands_top=ROOF_Y0 + ROOF_H + 6)
    if bad:
        raise ValueError("atlas layout: " + "; ".join(bad))


def weather(c):
    """Where the weather goes. The coloured and white elements and the balcony
    storeys repeat up the wall, so they take noise and the short runs their own
    top joint sheds; the ground element's V is height, so soil and splash lie
    at its foot."""
    w = weathering.Weather(c, clean=EF.PANES, steel=(EF.EDGE, EF.METAL, ID_STEEL, EF.FELT))
    w.grime()
    w.fade((EF.WALL, EF.SASH, ID_PANEL, ID_STEEL), amount=0.05)
    w.wash((EF.WALL, ID_WHITE, EF.GROUND), amount=0.014)
    x, y, rw, rh = REGIONS["wall"]
    w.runs(x - 3, x + rw + 3, y, y + rh, (EF.WALL,), 0.08, fall=24.0, lo=0.4, hi=1.8)
    x, y, rw, rh = REGIONS["white"]
    w.runs(x - 3, x + rw + 3, y, y + rh - EDGE_H * PPM, (ID_WHITE,), 0.10, fall=20.0, lo=0.4,
           hi=1.8)
    x, y, rw, rh = REGIONS["ground"]
    w.plinth(x - 3, x + rw + 3, y, y + rh, (EF.GROUND,))
    w.add("D", 0, ATLAS, ROOF_Y0 - 6, ROOF_Y0 + ROOF_H + 6, lambda Y, X, nz: 0.10 * nz("blotch"),
          (EF.FELT,))
    for name in ("bal", "bal_top", "side", "side_top"):
        x, y, rw, _rh = REGIONS[name]
        w.runs(x - 3, x + rw + 3, y, y + B_RAIL * PPM, (ID_PANEL,), 0.14, fall=22.0, lo=0.5, hi=1.8)
        if "top" not in name:
            w.runs(x - 3, x + rw + 3, y + B_SLAB * PPM, y + STOREY * PPM, (EF.CONC,), 0.18,
                   fall=8.0)
    for name in WIN_NAMES + ("erk_a", "erk_b", "slot", "store"):
        x, y, rw, rh = REGIONS[name]
        w.window(x, y, rw, rh, y + 2.9, y + rh, 0.055 * PPM, (EF.METAL,), (EF.SASH,))
    x, y, rw, rh = REGIONS["entrance"]
    w.door(x + 0.7 * PPM, x + 1.7 * PPM, y, y + LEAF_H * PPM, (ID_LEAF,))
    w.splash(x, x + rw, y, y + rh, (EF.DOOR,), amount=0.12)
    for key in FAR:
        x, y, rw, _rh = FAR[key]
        if not key.startswith("erk"):
            w.splash(x - 3, x + rw + 3, y, y + STOREY * PPM3, (EF.GROUND,), ppm=PPM3, specks=0.0)
    for key in ("gone", "gpair"):
        x, y, rw, rh = TILES[key]
        w.splash(x - 3, x + rw + 3, y, y + rh, (EF.GROUND,), ppm=PPF, specks=0.0)
    DF.weather(w, FLOOR, EF.FLOOR)
    return w


# ================================================================ resolving
def paint(ss=atlas.SS):
    """Paint once: ids, shade, AO and height. Colour comes later, per variant."""
    check_regions()
    c = atlas.Canvas(ATLAS, ss, PPM)
    EF.paint_felt(c, ROOF_Y0, ROOF_H / ROOF_PPV, ROOF_PPV)
    c.check_bands(BAND_IDS)
    paint_elements(c)
    paint_openings(c)
    paint_balconies(c)
    paint_tiles(c)
    paint_far(c)
    DF.paint(c, FLOOR, EF.FLOOR)
    paint_patches(c)

    c.shade *= 1.0 + 0.012 * atlas.noise(c, 3, 40.0) + 0.008 * atlas.noise(c, 4, 8.0)
    pores = atlas.noise(c, 9, 0.7)
    cast = np.isin(c.mid, (EF.GROUND, EF.CONC))
    c.shade[cast] *= 1.0 + 0.020 * pores[cast]
    DF.grain(c, EF.FLOOR, pores)
    weather(c)
    atlas.pad_periodic(c, ROOF_Y0, ROOF_H, 5)
    c.pad()
    return c


def lut(variant):
    pal = VARIANTS[variant]
    t = np.zeros((256, 3), np.float32)
    for i, col in FIXED.items():
        t[i] = col
    for i, key in ((EF.WALL, "wall"), (ID_WHITE, "white"), (EF.GROUND, "ground"),
                   (ID_STEEL, "steel"), (ID_LEAF, "leaf")):
        t[i] = pal[key]
    # the balconies' panels: a pale tint of the elements, under white slab edges
    t[ID_PANEL] = 0.35 * np.array(pal["wall"]) + 0.65 * np.array((212, 210, 202))
    # sealant toned to its element
    t[EF.JOINT] = 0.45 * np.array(FIXED[EF.JOINT]) + 0.30 * np.array(pal["wall"])
    return t


# What each far region's panes stand for at full size, for level_far().
def far_glass():
    out = {}

    def add(row, key, q, names):
        out[(row, key)] = (q, names)
    w4 = 0.25
    add("tile", "pair", PPF, [(n, 2 * w4) for n in WIN_NAMES])
    add("tile", "one", PPF, [(n, w4) for n in WIN_NAMES])
    add("tile", "wpair", PPF, [(n, 2 * w4) for n in WIN_NAMES])
    add("tile", "wone", PPF, [(n, w4) for n in WIN_NAMES])
    add("tile", "gpair", PPF, [(n, 2 * w4) for n in WIN_NAMES])
    add("tile", "gone", PPF, [("store", 1)])
    add("tile", "erk", PPF, [("erk_a", 0.5), ("erk_b", 0.5)])
    add("tile", "erk_side", PPF, [("slot", 1)])
    add("tile", "stair", PPF, [("strip", 1)])
    n = {"mid": 16, "end": 6, "gable": 6, "gap": 6, "yend": 6}
    stores = {"mid": 2, "end": 1, "gable": 1, "gap": 1, "yend": 1}
    for k in n:
        names = [(m, n[k] * w4) for m in WIN_NAMES] + [("store", stores[k])]
        add("far", k, PPM3, names + ([("tdoor", 1)] if k == "gable" else []))
    add("far", "erk", PPM3, [("erk_a", 2.5), ("erk_b", 2.5)])
    add("far", "erk_side", PPM3, [("slot", 5)])
    add("far", "stair", PPM3, [("strip", 6)])
    return out


def level_far(rgb):
    """Bring each far region's lit panes to the light the near tiers' own
    windows give the same stretch of wall, so the night's level holds at the
    switches."""
    lin = atlas.srgb_to_linear(np.asarray(rgb, np.float32))

    def cut(r):
        x, y, w, h = r
        return (slice(int(y), int(np.ceil(y + h))), slice(int(x), int(np.ceil(x + w))))
    lit = {k: float(lin[cut(r)].sum()) / PPM ** 2 for k, r in REGIONS.items()}
    for (row, key), (q, names) in far_glass().items():
        at = cut((TILES if row == "tile" else FAR)[key])
        near = sum(lit[n] * k for n, k in names)
        for _pass in range(3):                    # again for what full white cuts off
            have = float(lin[at].sum()) / q ** 2
            gain = min(max(near / max(have, 1e-6), 0.5), 2.0)
            lin[at] = np.minimum(lin[at] * gain, 1.0)
    return atlas.linear_to_srgb(lin)


def level_day(rgb, glass):
    """The same by day: each far region's glass at the mean level of the near
    windows, since one tile's rooms repeat over the whole wall."""
    lin = atlas.srgb_to_linear(np.asarray(rgb, np.float32))

    def mask(r):
        x, y, w, h = r
        m = np.zeros(glass.shape, bool)
        m[int(y):int(np.ceil(y + h)), int(x):int(np.ceil(x + w))] = True
        return m & glass
    near = np.logical_or.reduce([mask(REGIONS[n]) for n in WIN_NAMES + ("erk_a", "erk_b")])
    want = float(lin[near].mean())
    for r in list(TILES.values()) + list(FAR.values()):
        m = mask(r)
        if m.any():
            lin[m] *= want / float(lin[m].mean())
    return atlas.linear_to_srgb(lin)


def export(out_dir, ss=atlas.SS):
    os.makedirs(out_dir, exist_ok=True)
    c = paint(ss)
    cav = atlas.cavity(c, radius_px=1.5, depth_m=0.012)
    c.weather.dust(cav, (EF.WALL, ID_WHITE, EF.GROUND, ID_PANEL), 0.10)
    rough = 0.04 * atlas.noise(c, 13, 20.0)
    path = os.path.join(out_dir, ASSET)
    written = [
        atlas.save(atlas.orm(c, SURFACE, rough, 0.5 * cav), path + "_orm.png"),
        atlas.save(atlas.normal_map(c, flat_ids=EF.PANES + (ID_BGLASS, ID_OPEN)),
                   path + "_normal.png"),
        atlas.save(level_far(glazing.night_rooms(atlas.coverage(c, EF.PANES) > 0,
                                                 atlas.emission(c, EF.PANES), merge=1)),
                   path + "_emission.png")]
    glass = atlas.coverage(c, EF.GLASS) >= 0.5
    for v in VARIANTS:
        rgb = glazing.rooms(glass, atlas.albedo(c, lut(v), grime=0.25 * cav), merge=1)
        rgb = level_day(rgb, glass)
        written.append(atlas.save(rgb, "%s_albedo_%s.png" % (path, v)))
    return written


if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    if len(sys.argv) > 1 and sys.argv[1] == "export":
        for p in export(os.path.join(here, "export")):
            print(p)
    else:
        print(__doc__)
