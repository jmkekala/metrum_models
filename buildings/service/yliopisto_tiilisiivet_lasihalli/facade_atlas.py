# SPDX-License-Identifier: GPL-3.0-or-later

"""Texture set of yliopisto_tiilisiivet_lasihalli, and the numbers its mesh
shares.

    python3 facade_atlas.py export

writes export/: an albedo per colour, and one ORM, normal map and emission
mask for all of them. build.py imports this module, so the layout, the walls
and their openings are stated here once.

Build frame: x along the street front from its left end, 0..54; y from the
wings' front walls back, 0..24; z up.

The sheet. Three full-width bands that wrap along U every 16 m: the wings'
concrete foot, one ground storey of brick, which every storey samples from its
own floor line up, and the roof felt, laid in strips mirrored on each other.
Then single pictures: the windows, the hall's curtain wall, the cassettes, the
sign, and for the far tiers a whole group of windows with the brick between
them. The painters are scripts/mill_kit.py's where it has them.
"""

import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "scripts"))
import atlas  # noqa: E402
import brickwork  # noqa: E402
import door_floor as DF  # noqa: E402
import lettering  # noqa: E402
import mill_kit as MK  # noqa: E402
import weathering  # noqa: E402
from mill_kit import ATLAS, LIT_FACTOR, PAD, PPM, bled, size  # noqa: E402,F401

ASSET = "yliopisto_tiilisiivet_lasihalli"
DEFAULT_VARIANT = "red_brown_brick"
ID_BRICK, ID_BRICK2, ID_MORTAR = 10, 11, 12
VARIANTS = {
    "red_brown_brick": {"brick": (104, 71, 58), "brick2": (80, 58, 50), "mortar": (98, 89, 81),
                        "clad": (134, 112, 86), "edge": (82, 72, 62), "door": (76, 72, 68),
                        "letter": (232, 228, 218)},
    "dark_brown_brick": {"brick": (80, 70, 64), "brick2": (62, 55, 51), "mortar": (94, 89, 84),
                         "clad": (158, 161, 160), "edge": (86, 88, 90), "door": (74, 76, 78),
                         "letter": (44, 47, 50)},
    "buff_brick": {"brick": (170, 150, 116), "brick2": (150, 129, 97), "mortar": (160, 151, 135),
                   "clad": (74, 84, 79), "edge": (68, 74, 71), "door": (70, 76, 74),
                   "letter": (232, 230, 220)},
}
for _p in VARIANTS.values():
    _p.update(wall=_p["brick"], sign=_p["clad"], rail=_p["edge"], board=(158, 126, 90),
              cab=(150, 152, 149))
PAINTED = {MK.ID_CAB: "cab", ID_BRICK: "brick", ID_BRICK2: "brick2", ID_MORTAR: "mortar"}
SURFACE = {ID_BRICK: (0.82, 0.0), ID_BRICK2: (0.78, 0.0), ID_MORTAR: (0.93, 0.0),
           MK.ID_CLAD: (0.42, 0.30), MK.ID_LETTER: (0.45, 0.0)}
EMIT = {MK.ID_LETTER: (188, 210, 232)}          # the sign's letters: white under the warm lit factor

# =============================================================== the building
COURSE = brickwork.COURSE
FOOT = 6 * COURSE                               # the wings' concrete foot
STOREYS = (0.0, 50 * COURSE, 92 * COURSE, 134 * COURSE, 176 * COURSE)   # floors, and the roof slab
ROWS = (FOOT,) + STOREYS[1:] + (218 * COURSE, 260 * COURSE)     # where the brick band starts again
LY = 24.0
XA, XB, XC = 21.5, 34.5, 54.0                   # the left wing's end, the hall's, the right wing's
TAN = 0.1235                                    # the roofs' fall toward the hall, just under 1:8
LOW_L, LOW_R = 15.55, 14.95                     # each coping's top at the hall
COPING = 0.16

MODULE = 1.625                                  # the hall's mullions
HALL_Y = (2.4, 23.5)                            # its glass, front and rear
HALL_EDGE = (STOREYS[4], 14.55)                 # its dark roof edge
STOREY = 42 * COURSE
CASSETTE = STOREY / 3
BOX = (XA + 3 * MODULE, XA + 7 * MODULE, 0.9, 7.95)     # the metal volume's plan
BOX_Z = (STOREYS[2], STOREYS[2] + 7 * CASSETTE)

SILL, HEAD = 7 * COURSE, 36 * COURSE            # a window's, over its floor
W, PITCH = 0.875, 1.375                           # the narrow window and its rhythm
REVEAL = 0.30
SINGLE = (W, HEAD - SILL)
DOUBLE = (W, STOREY + HEAD - SILL)
STUDIO = (W, 43 * COURSE)                       # the top storey's, where the roof stands high
GROUND_HEAD = 42 * COURSE
BAY, BAY_PITCH = (3.0, GROUND_HEAD - FOOT), 3.5     # the ground storey's wide lights
ENTRY, ENTRY_D = (4 * MODULE, 3.0), 0.60        # the hall's doorway, two mirrored halves
PAIR = (0.75, 2.55, 2.2)                        # a half's pair of leaves: from, to, head
EXIT, EXIT_D = (1.0, 2.1), 0.30

GROUND_SILL = GROUND_HEAD - SINGLE[1]


# a stack of windows over the ground storey: (window, floor) from below; "low"
# stands by the hall, "high" where the roof is
STACKS = {"low": (("single", 1), ("double", 2)), "high": (("double", 1), ("studio", 3))}

# wall -> (its plan ends, its windows): walked anticlockwise, s from the first
# end; each is (what, the first one's left side, how many abreast), "ground"
# the narrow windows of the ground storey and "bay" its wide lights
WALLS = {
    "left_front": ((0.0, 0.0), (XA, 0.0),
                   [("high", 1.5, 5), ("low", 11.375, 6), ("ground", 1.5, 5), ("bay", 10.25, 3)]),
    "right_front": ((XB, 0.0), (XC, 0.0),
                    [("low", 3.0, 5), ("high", 11.75, 5), ("ground", 13.125, 4), ("bay", 1.25, 3)]),
    "right_end": ((XC, 0.0), (XC, LY),
                  [("low", 1.625, 6), ("high", 15.5, 5), ("ground", 16.875, 4), ("bay", 1.625, 2),
                   ("exit", 11.5, 1)]),
    "right_rear": ((XC, LY), (XB, LY),
                   [("high", 1.375, 5), ("low", 11.75, 5), ("ground", 1.375, 5), ("bay", 11.625, 2)]),
    "left_rear": ((XA, LY), (0.0, LY),
                  [("low", 1.375, 6), ("high", 13.5, 5), ("ground", 13.5, 5), ("bay", 1.375, 2)]),
    "left_end": ((0.0, LY), (0.0, 0.0),
                 [("high", 2.125, 5), ("low", 14.625, 6), ("ground", 2.125, 4), ("bay", 15.875, 2),
                  ("exit", 11.5, 1)]),
}
LADDER_S = 9.75                                 # on the right wing's rear wall
SIZES = {"single": SINGLE, "double": DOUBLE, "studio": STUDIO, "bay": BAY, "exit": EXIT}
COPIES = {"single": 4, "double": 2, "studio": 1}


def abreast(n, w=W, pitch=PITCH):
    """The width of *n* windows side by side."""
    return (n - 1) * pitch + w


def stack_z(name):
    """A stack's foot and head over the ground."""
    (_a, f0), (b, f1) = STACKS[name]
    return STOREYS[f0] + SILL, STOREYS[f1] + SILL + SIZES[b][1]


def height(name):
    a, b = stack_z(name)
    return b - a


# the far tiers' pictures: name -> (windows abreast at most, their width and
# rhythm, foot over the ground, height, density)
FAR = {"low": (6, W, PITCH, stack_z("low")[0], height("low"), 24.0),
       "high": (5, W, PITCH, stack_z("high")[0], height("high"), 24.0),
       "ground": (6, W, PITCH, GROUND_HEAD - SINGLE[1], SINGLE[1], 22.0),
       "bay": (3, BAY[0], BAY_PITCH, FOOT, BAY[1], 12.8)}

TEXT, CAP, STROKE, TRACK = "YLIOPISTO", 0.74, 0.105, 0.17

# ==================================================================== layout
FELT_P, FELT_H = 20.0, 5.4                      # the felt's strips
FOOT_Y0, BRICK_Y0, BRICK_H = 4.0, 41.0, 220.0
FELT_Y0 = 268.0
_A, _B = 384.0, 746.0                           # the two shelves
R = {"double0": (6.0, _A, *size(*DOUBLE)), "double1": (68.0, _A, *size(*DOUBLE)),
     "single0": (130.0, _A, *size(*SINGLE)), "single1": (130.0, _A + 151.0, *size(*SINGLE)),
     "single2": (192.0, _A, *size(*SINGLE)), "single3": (192.0, _A + 151.0, *size(*SINGLE)),
     "hall": (287.0, _A, *size(4 * MODULE, STOREY)),
     "sign": (287.0, _A + 217.0, *size(4 * MODULE, CASSETTE)),
     "fl_entry": (287.0, _A + 294.0, *size(ENTRY[0], ENTRY_D + DF.T)),
     "bay": (710.0, _A, *size(*BAY)),
     "soffit": (710.0, _A + 187.0, *size(2 * MODULE, 2.0)),
     "exit": (930.0, _A, *size(*EXIT)),
     "studio0": (934.0, _A + 141.0, *size(*STUDIO)),
     "hallg": (6.0, _B, *size(2 * MODULE, STOREYS[1])),
     "entry": (221.0, _B, *size(2 * MODULE, ENTRY[1])),
     "clad": (436.0, _B, *size(2 * MODULE, STOREY)),
     "plant": (436.0, _B + 217.0, *size(2.4, 1.4, 26.0)),
     "fl_exit": (506.0, _B + 217.0, *size(EXIT[0], EXIT_D + DF.T))}
R.update({"far_" + k: (*at, *size(abreast(*FAR[k][:3]), FAR[k][4], FAR[k][5])) for k, at in (
    ("low", (651.0, _B)), ("high", (846.0, _B)), ("ground", (221.0, _B + 198.0)), ("bay", (710.0, _A + 322.0)))})
R["far_well"] = (252.0, _A + 303, 22.0, 22.0, 2.0)      # LOD3's plant well, and its brick, a pixel a metre
R["far_wall"] = (252.0, _A + 331, 22.0, 22.0, 1.0)
_NAMES = ("edge", "under", "upstand", "conc", "cladp", "cab", "lamp", "frame")
PATCHES = {n: (130.0 + 30 * (i % 4), _A + 303 + 28 * (i // 4), 22.0, 22.0) for i, n in enumerate(_NAMES)}
PATCH_SPEC = {**MK.PATCH_SPEC, "under": (MK.ID_EDGE, 0.80, 0.75), "upstand": (MK.ID_ROOF, 0.92, 0.85),
              "cladp": (MK.ID_CLAD, 0.97, 1.0), "frame": (MK.ID_DOOR, 1.0, 1.0)}
PIPE_STRIP = (1006.0, 1014.0)                   # the ladder, full rows
FLOORS = {"entry": DF.Floor(*R["fl_entry"][:2], ENTRY[0], ENTRY_D, spread=2.4),
          "exit": DF.Floor(*R["fl_exit"][:2], EXIT[0], EXIT_D)}


def brick_uv(s, z, row):
    """The brick at *s* along a wall and *z* over the ground, sampled from
    storey *row*'s foot; each storey starts elsewhere along the band."""
    return (s + 5.25 * row) * PPM, BRICK_Y0 + (z - ROWS[row]) * PPM


# ================================================================== painters
def lights(c, r, panes):
    """A picture all in the dark frame colour with *panes* of glass let into
    it, each (x0, x1, y0, y1) in metres from its lower-left corner."""
    x, y, _w, _h, p = r
    c.paint(*bled(r), MK.ID_DOOR, 1.0, 1.0, height=0.0)
    for a, b, lo, hi in panes:
        q = (x + a * p, x + b * p, y + lo * p, y + hi * p)
        c.mul(q[0] - 1.0, q[1] + 1.0, q[2] - 1.0, q[3] + 1.0, 0.62, ao=0.75)
        c.paint(*q, MK.ID_GLASS, 1.0, 0.95, height=-0.010)


def paint_foot(c):
    y1 = FOOT_Y0 + FOOT * PPM
    c.paint(0, ATLAS, FOOT_Y0 - PAD, y1 + PAD, MK.ID_CONC, 1.0, 1.0, height=0.0)
    for i in range(8):                          # its joints, every 2 m
        c.mul(i * 128.0, i * 128.0 + 0.9, FOOT_Y0 - PAD, y1 + PAD, 0.70, ao=0.8)
    c.mul(0, ATLAS, y1 - 1.2, y1 + PAD, 0.72, ao=0.75)


def paint_brick(c):
    """One storey of long-burnt, uneven brick in a dark joint."""
    brickwork.paint(c, 0, ATLAS, BRICK_Y0 - PAD, BRICK_Y0 + BRICK_H + PAD, (ID_BRICK, ID_BRICK2, ID_MORTAR),
                    tone_courses=50, seed=61, y_ref=BRICK_Y0, tone=(0.82, 0.34), arris=0.003)


def paint_window(c, name):
    """A narrow light with a low bar; a double one has a dark panel at the
    floor it passes, the studio's a second bar over head height."""
    r, f, bar = R[name], 0.065, 0.60
    h = SINGLE[1]
    foot = lambda z: (f, W - f, z + f, z + bar)                              # noqa: E731
    if name.startswith("studio"):
        lights(c, r, [foot(0.0), (f, W - f, bar + 0.05, h), (f, W - f, h + 0.05, STUDIO[1] - f)])
        return
    double = name.startswith("double")
    lights(c, r, [q for z in ((0.0, STOREY) if double else (0.0,))
                  for q in (foot(z), (f, W - f, z + bar + 0.05, z + h - f))])
    if double:
        x, y, w, _h, p = r
        a, b = y + (h + 0.03) * p, y + (STOREY - 0.03) * p
        c.paint(x + f * p, x + w - f * p, a, b, MK.ID_DOOR, 0.86, 0.95, height=-0.006)
        for q in (a, b):
            c.mul(x, x + w, q - 0.6, q + 0.6, 0.62, ao=0.75)


def paint_bay(c):
    lights(c, R["bay"], [(i + 0.06 if i else 0.07, i + 0.94 if i < 2 else 2.93, 0.07, BAY[1] - 0.07)
                         for i in range(3)])


def paint_hall(c):
    """The curtain wall: a dark band at every floor, one level transom."""
    m = 0.035
    for name, n, foot, bar in (("hall", 4, 0.44, 1.38), ("hallg", 2, 0.14, 1.38 + STOREYS[1] - STOREY)):
        h = R[name][3] / PPM
        lights(c, R[name], [(i * MODULE + m, (i + 1) * MODULE - m, *z) for i in range(n)
                            for z in ((foot, bar - m), (bar + m, h - m))])
        x, y, w, _h, p = R[name]
        c.mul(x - PAD, x + w + PAD, y - PAD, y + (foot - 0.05) * p, 1.10)
        c.mul(x - PAD, x + w + PAD, y + (foot - 0.05) * p - 0.6, y + (foot - 0.05) * p + 0.6, 0.6, ao=0.75)


def paint_entry(c):
    """Half the doorway's screen: a pair of sliding leaves between two side
    lights, under one line of lights at the ceiling."""
    r = R["entry"]
    a, b, head = PAIR
    w, h, m = r[2] / PPM, ENTRY[1], (a + b) / 2
    lights(c, r, [(0.08, a - 0.06, 0.10, head), (b + 0.06, w - 0.08, 0.10, head),
                  (a + 0.06, m - 0.045, 0.10, head - 0.07), (m + 0.045, b - 0.06, 0.10, head - 0.07),
                  (0.08, m - 0.04, head + 0.16, h - 0.08), (m + 0.04, w - 0.08, head + 0.16, h - 0.08)])
    x, y, _w, _h, p = r
    for q in (a, m, b):
        c.paint(x + q * p - 0.6, x + q * p + 0.6, y - PAD, y + head * p, MK.ID_DOOR, 0.45, 0.6, height=-0.01)
    c.mul(x, x + w * p, y + head * p + 1, y + head * p + 2.2, 0.55, ao=0.7)
    for q in (m - 0.13, m + 0.10):
        c.paint(x + q * p, x + q * p + 2.0, y + 0.85 * p, y + 1.45 * p, MK.ID_HANDLE, 1.1, 1.0, height=0.04)


def cassettes(c, r, cols, rows, first=0, holes=()):
    """Flat metal cassettes with open joints, each a shade of its own;
    *holes* names the perforated ones, (column, row)."""
    x, y, _w, _h, p = r
    c.paint(*bled(r), MK.ID_CLAD, 1.0, 1.0, height=0.0)
    w, h = MODULE * p, CASSETTE * p
    for i in range(cols):
        for j in range(rows):
            a, b = x + i * w, y + j * h
            c.mul(a, a + w, b, b + h, 1.0 + 0.11 * (float(atlas.hash_unit(77, i, first + j)) - 0.5))
            c.bevel(a, a + w, b, b + h, 0.012, 2.0)
            for q in ((a, a + 0.9, b, b + h), (a + w - 0.9, a + w, b, b + h),
                      (a, a + w, b, b + 0.9), (a, a + w, b + h - 0.9, b + h)):
                c.mul(*q, 0.50, ao=0.65)
            if (i, j) in holes:
                n, m = 11, 7
                for k in range(n):
                    for q in range(m):
                        c.disc(a + (k + 1) * w / (n + 1), b + (q + 1) * h / (m + 1), 1.9, MK.ID_CLAD,
                               0.42, 0.6, height=0.004)


def paint_soffit(c):
    """Oiled boards over the way in, with two round lamps."""
    x, y, w, h, p = r = R["soffit"]
    MK.boards(c, x, x + w, y - PAD, y + h + PAD, seed=58, width=0.12, element=1000, tone=0.13)
    for a in (x - PAD, x + w):
        c.paint(a, a + PAD, y - PAD, y + h + PAD, MK.ID_BOARD, 0.85, 0.85, height=0.0)
    for q in (0.25, 0.75):
        c.disc(x + q * w, y + 0.5 * p, 7.5, MK.ID_EDGE, 0.9, 0.9, height=0.0)
        c.disc(x + q * w, y + 0.5 * p, 6.0, MK.ID_LAMP, 1.0, 1.0, height=0.0)
    return r


def paint_plant(c):
    """2.4 m of an air handling unit: a louvre in smooth grey sheet."""
    x, y, w, h, p = R["plant"]
    c.paint(*bled(R["plant"]), MK.ID_CAB, 0.92, 1.0, height=0.0)
    for q in (x - PAD, x + w - 0.5):
        c.mul(q, q + PAD + 0.5, y - PAD, y + h + PAD, 0.70, ao=0.8)
    a, b, lo, hi = x + 0.30 * p, x + w - 0.30 * p, y + 0.50 * p, y + h - 0.16 * p
    c.paint(a, b, lo, hi, MK.ID_DARK, 1.3, 0.6, height=-0.02)
    for i in range(6):
        z = lo + (i + 0.35) * (hi - lo) / 6
        c.paint(a, b, z, z + 2.9, MK.ID_CAB, 0.70, 0.8, height=0.0)


def paint_far(c):
    """The far tiers' pictures, small: brick with its windows, each in
    the shade its reveal gives it. After weathering and grain."""
    for name, (n, w, pitch, foot, h, p) in FAR.items():
        r = R["far_" + name]
        layers = []
        for row, a in enumerate(ROWS[:-1]):
            if a < foot + h and ROWS[row + 1] > foot:
                layers.append(((0.0, 99.0, a - foot, ROWS[row + 1] - foot),
                               lambda s, z, row=row: brick_uv(s, z + foot, row)))
        heads, tops = [], {}
        for kind, z in ([(k, STOREYS[f] + SILL - foot) for k, f in STACKS[name]] if name in STACKS
                        else [("bay" if name == "bay" else "single", 0.0)]):
            tall = SIZES[kind][1]
            heads.append(z + tall)
            tops[z + tall] = tall
            for k in range(n):
                x, y = R[kind if kind in R else "%s%d" % (kind, k % COPIES[kind])][:2]
                s0 = k * pitch
                layers.append(((s0, s0 + w, z, z + tall),
                               lambda s, q, x=x, y=y, s0=s0, z=z: (x + (s - s0) * PPM, y + (q - z) * PPM)))
        MK.picture(c, r, layers)
        x, y = r[:2]
        for z in heads:
            for k in range(n):
                a = x + k * pitch * p
                c.mul(a, a + w * p, y + (z - 0.34) * p, y + z * p, 0.55, ao=0.6)
                c.mul(a, a + 0.12 * p, y + (z - tops[z]) * p, y + z * p, 0.70, ao=0.7)
                c.mul(a + (w - 0.12) * p, a + w * p, y + (z - tops[z]) * p, y + z * p, 0.70, ao=0.7)
    x, y, w, h, _p = R["far_well"]
    c.paint(*bled(R["far_well"]), MK.ID_DARK, 1.0, 0.8, height=0.0)
    c.paint(x + 0.15 * w, x + 0.63 * w, y + 0.12 * h, y + 0.72 * h, MK.ID_CAB, 1.0, 1.0, height=0.0)
    rng = np.random.default_rng(17)

    def scattered(s, z):
        """Each pixel's samples spread evenly over the courses and at random
        along them: even steps would beat with the coursing."""
        n = c.ss
        i, j = np.floor(s * n).astype(int), np.floor(z * n).astype(int)
        turn = rng.random((64, 64))[(i // n) % 64, (j // n) % 64]
        k = (i % n) * n + j % n + turn
        return brick_uv(rng.uniform(0.0, 16.0, s.shape), FOOT + 0.1 + k / n ** 2 * 3.2, 0)
    MK.picture(c, R["far_wall"], [((-9.0, 99.0, 0.0, 99.0), scattered)])


def paint_sign(c):
    """The word on the volume's top row of cassettes. After weathering."""
    x, y, w, h, p = R["sign"]
    wide = lettering.text_width(TEXT, CAP * p, TRACK, STROKE * p)
    at = (x + (w - wide) / 2, y + (h - CAP * p) / 2)
    lettering.text(c, TEXT, at[0] + 0.7, at[1] - 1.6, CAP * p, STROKE * p, None, TRACK, shade=0.62, ao=0.75)
    lettering.text(c, TEXT, *at, CAP * p, STROKE * p, MK.ID_LETTER, TRACK, shade=1.0, ao=1.0, height=0.05)


# ==================================================================== checks
def check_regions():
    rects = {k: v[:4] for k, v in R.items()}
    rects.update({"patch_" + k: r for k, r in PATCHES.items()})
    bad = atlas.region_problems(rects, ATLAS, bands_top=FELT_Y0 + FELT_H * FELT_P)
    top = max(y + h for _x, y, _w, h in rects.values())
    if PIPE_STRIP[1] + 4 > ATLAS or PIPE_STRIP[0] - 3 < top + PAD:
        bad.append("the ladder's strip does not fit over row %.0f" % top)
    if FOOT_Y0 + FOOT * PPM + 2 * PAD > BRICK_Y0 or BRICK_Y0 + BRICK_H + 2 * PAD > FELT_Y0:
        bad.append("the bands' gutters meet")
    wide = lettering.text_width(TEXT, CAP, TRACK, STROKE) + STROKE
    if wide > 4 * MODULE - 0.5 or CAP + STROKE > CASSETTE - 0.15:
        bad.append("the sign's word, %.2f m wide, leaves its cassettes" % wide)
    if bad:
        raise ValueError("atlas layout: " + "; ".join(bad))


# =================================================================== weather
def weather(c):
    """A splashed foot, brick and metal unevenly dulled; glass, letters and
    lamps clean. Nothing in the brick follows height: every storey shows it."""
    M, w = MK, weathering.Weather(c, clean=(MK.ID_GLASS, MK.ID_LAMP, MK.ID_LETTER),
                                  steel=(MK.ID_RAIL, MK.ID_HANDLE, MK.ID_CLAD, MK.ID_CAB))
    bricks = (ID_BRICK, ID_BRICK2, ID_MORTAR)
    w.grime(0.04)
    w.fade((M.ID_EDGE, M.ID_DOOR, M.ID_CLAD), 0.06, 0.01)
    w.add("D", 0, ATLAS, 0, ATLAS, lambda Y, X, nz: 0.07 * nz("big") + 0.05 * nz("blotch"), bricks)
    w.bloom(0, ATLAS, BRICK_Y0 - PAD, BRICK_Y0 + BRICK_H + PAD, bricks, amount=0.05)
    w.wash(bricks + (M.ID_CLAD,), 0.012)
    w.plinth(0, ATLAS, FOOT_Y0, FOOT_Y0 + FOOT * PPM, (M.ID_CONC,))
    for n in ("entry", "exit"):
        x, y, rw, rh, p = R[n]
        w.door(x, x + rw, y, y + rh, (M.ID_DOOR, M.ID_HANDLE), ppm=p)
    for f in FLOORS.values():
        DF.weather(w, f, M.ID_FLOOR, bleed=PAD)


# ================================================================== painting
def paint(ss=atlas.SS):
    """Paint once: ids, shade, AO and height. Colour comes later, per variant."""
    check_regions()
    c = atlas.Canvas(ATLAS, ss, PPM)
    paint_foot(c)
    paint_brick(c)
    MK.felt(c, FELT_Y0, FELT_H * FELT_P)
    for n in R:
        if n[:-1] in COPIES:
            paint_window(c, n)
    paint_bay(c)
    paint_hall(c)
    paint_entry(c)
    MK.steel_door(c, R["exit"], 0.0)
    cassettes(c, R["clad"], 2, 3, holes=((0, 1), (1, 2)))
    cassettes(c, R["sign"], 4, 1, first=6)
    paint_soffit(c)
    paint_plant(c)
    for f in FLOORS.values():
        DF.paint(c, f, MK.ID_FLOOR, bleed=PAD)
    atlas.paint_patches(c, PATCHES, {n: PATCH_SPEC[n] for n in PATCHES})
    c.paint(0, ATLAS, PIPE_STRIP[0] - 3, PIPE_STRIP[1] + 4, MK.ID_RAIL, 1.0, 1.0, height=0.0)
    MK.grain(c)
    fired = np.isin(c.mid, (ID_BRICK, ID_BRICK2))       # the bricks' own rough faces
    rough = atlas.noise(c, 71, 0.7)[fired]
    c.shade[fired] *= 1.0 + 0.040 * rough
    c.height[fired] += 0.0008 * rough
    weather(c)
    paint_far(c)
    paint_sign(c)
    c.pad()
    return c


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "export":
        for q in MK.export(ASSET, os.path.join(HERE, "export"), paint(), VARIANTS, SURFACE,
                           dusty=(MK.ID_DOOR, MK.ID_EDGE, MK.ID_CLAD, ID_MORTAR), painted=PAINTED, emit=EMIT):
            print(q)
    else:
        print(__doc__)
