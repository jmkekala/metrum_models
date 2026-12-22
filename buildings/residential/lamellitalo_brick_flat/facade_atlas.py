# SPDX-License-Identifier: GPL-3.0-or-later

"""Albedo, ORM, normal and emission atlas for lamellitalo_brick_flat, and the
layout build.py maps into.

build.py imports the levels, modules, openings and region rects from here, so
the pixel layout and the UVs cannot drift apart. Importing this module only
defines those constants; the painting runs when paint() is called and is
rasterised by scripts/atlas.py (numpy and scipy; Pillow to save).

    python3 facade_atlas.py export      # writes every map into ./export

A trim sheet, rows from the bottom:

    y    3 ..   41   PLINTH  cast concrete, z 0 .. 0.60
    y   64 ..  254   BRICK   facing brick, 38 courses, periodic in V
    y  287 ..  455   ROOF    felt in 1 m strips at 30 px/m, the roof's edge at
                             the band's head
    y  461 ..  490   FASCIA  the roof edge's dark sheet
    y  496 ..  560   SHEET   ribbed sheet, the roof boxes' sides
    y  565 ..  573   METAL   the ladder's steel (PIPE_STRIP)
    y  579 .. 1022   unique  stair strip, entrance, windows, balconies, the
                             last tier's painted walls, flat patches

Every band spans the full width and tiles in U. BRICK also wraps in V every
2.969 m: the walls are cut at those heights, inside the balconies' slabs, and
each piece samples one period, so the bond runs on unbroken.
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

ASSET = "lamellitalo_brick_flat"
ATLAS = 1024
PPM = 64.0

# ------------------------------------------------------------ levels, metres
Z_PLINTH = 0.60                 # the concrete base's top, and the first floor
FLOORS = (0.60, 3.60, 6.60)
Z_ROOF = 9.65                   # the roof slab's underside
FASCIA_T = 0.45                 # its edge, up to 10.10
Z_WALL = 9.75                   # the wall ring's top, inside the slab
COURSES = 38                    # the brick band's period
PERIOD = COURSES * brickwork.COURSE                       # 2.96875
CUTS = tuple(round(Z_PLINTH + k * PERIOD, 3) for k in range(3))

# ------------------------------------------------------- modules and openings
MODULE, MODULES = 3.60, 11
STAIR_MODULES = (3, 9)
YARD = "WBBWBWBWBBW"            # W a window a storey, B a balcony a storey
WIN_W, WIN_H, SILL = 1.80, 1.35, 0.90
VENT_W = 0.46                   # the narrow sash
WIN_DEPTH = 0.12
STAIR_W = 2.40                  # the stair module's dark bay
LOBBY_H, LOBBY_DEPTH = 2.55, 1.00
LEAF_W, LEAF_H = 1.00, 2.10     # on the stair's axis, a fixed light over it
LEAF_X = 1.20                   # the leaf's centre from the lobby's left side
STRIP_Z0, STRIP_Z1, STRIP_DEPTH = 2.72, 9.70, 0.12        # hidden at both ends
STRIP_REF, STRIP_TOP = 2.80, Z_ROOF                       # what shows of it
GLAZED_W, GLAZED = 1.20, (3.20, 9.32)                     # its glazed strip
LIGHTS = 6                      # one over another

BALC_W, BALC_DEPTH = 3.30, 1.50
BALC_SLAB, BALC_H, BALC_T, BALC_OUT = 0.20, 1.00, 0.10, 0.08
FRONT_W = BALC_W + 0.10         # the front laps the brick either side
BACK_H = Z_ROOF - FLOORS[2]     # the tallest back wall, the top storey's
STACK_Z = (0.50, 9.70)          # a balcony stack's recess
BDOOR = (0.35, 0.95, 2.20)      # left, width, height of the balcony door
BWIN = (1.30, 1.50, 0.85)       # left, width, sill of the window beside it

# --------------------------------------------------------------- atlas bands
PLINTH_Y0, PLINTH_H = 3.0, Z_PLINTH * PPM
BR_Y0, BR_P, BR_PAD = 64, 190, 18                         # whole pixels
# the roof's middle lies at the band's foot, over a gutter wide enough to keep
# the brick below out of it on coarse mips
ROOF_Y0, ROOF_H, ROOF_PPM, ROOF_PAD = 287.2, 168.0, 30.0, 13.0
FASC_Y0, FASC_H = 461.0, FASCIA_T * PPM
CAP_PX = 5.0
SHEET_Y0, SHEET_H = 496.0, 64.0
METAL_Y0, METAL_H = 565.0, 8.0
PIPE_STRIP = (METAL_Y0 + 2.0, METAL_Y0 + METAL_H - 2.0)
UNI = 579.0

STRIP = (4.0, UNI, STAIR_W * PPM, (STRIP_TOP - STRIP_REF) * PPM)
BACK = {"back_a": (164.0, UNI, BALC_W * PPM, BACK_H * PPM),
        "back_b": (381.5, UNI, BALC_W * PPM, BACK_H * PPM)}
ENTRANCE = (599.0, UNI, STAIR_W * PPM, LOBBY_H * PPM)
# the last tier's painted walls: a run of the street's first six modules, one
# window module of the yard and one balcony stack's back
PPM3 = 20.0
RUN = 6
W_SPAN = 2.0 * MODULE - BALC_W                            # 3.90: between stacks
# the street run's ends meet each other: wide gutters keep neighbours out of
# the seam on coarse mips
FAR = {"yard": (759.0, UNI, W_SPAN * PPM3, Z_WALL * PPM3),
       "stack": (843.0, UNI, BALC_W * PPM3, (STACK_Z[1] - STACK_Z[0]) * PPM3),
       "street": (170.0, 781.0, RUN * MODULE * PPM3, Z_WALL * PPM3)}
SIDE = (915.0, UNI, BALC_DEPTH * PPM, BACK_H * PPM)
FRONT = (612.0, 781.0, FRONT_W * PPM, (BALC_SLAB + BALC_H) * PPM)
FLOOR = DF.Floor(612.0, 864.0, STAIR_W, LOBBY_DEPTH, tread=LEAF_X, spread=0.6)
WINDOWS = {"win_a": (836.0, 781.0), "win_b": (836.0, 874.0), "win_c": (612.0, 934.0)}
PATCHES = {name: (962.0 + 16.0 * (i % 4), 784.0 + 16.0 * (i // 4), 8.0, 8.0)
           for i, name in enumerate((
               "blank", "sill", "head", "reveal", "lobby_head", "canopy", "canopy_edge",
               "canopy_under", "ceiling", "pave", "slab", "rail", "inner", "cap", "flue",
               "vent", "far_floor", "roof_flat", "inner_side", "soffit"))}


def m(v):
    """Metres -> pixels."""
    return v * PPM


# ---------------------------------------------------------- material ids
(ID_BLANK, ID_PLINTH, ID_BRICK, ID_BRICK2, ID_MORTAR, ID_FAR, ID_FELT, ID_FASCIA,
 ID_SHEET, ID_METAL, ID_BOARD, ID_FRAME, ID_GLASS, ID_DOOR, ID_HANDLE, ID_BACK,
 ID_CONC, ID_FRONT, ID_FLOOR) = range(19)
BRICKS = (ID_BRICK, ID_BRICK2, ID_MORTAR)
SURFACE = {
    ID_BLANK: (0.95, 0.0), ID_PLINTH: (0.90, 0.0), ID_BRICK: (0.84, 0.0),
    ID_BRICK2: (0.80, 0.0), ID_MORTAR: (0.93, 0.0), ID_FAR: (0.86, 0.0),
    ID_FELT: (0.92, 0.0), ID_FASCIA: (0.50, 0.0), ID_SHEET: (0.56, 0.0),
    ID_METAL: (0.48, 0.0), ID_BOARD: (0.66, 0.0), ID_FRAME: (0.48, 0.0),
    ID_GLASS: (glazing.ROUGHNESS, 0.0), ID_DOOR: (0.46, 0.0), ID_HANDLE: (0.32, 0.80),
    ID_BACK: (0.74, 0.0), ID_CONC: (0.86, 0.0), ID_FRONT: (0.76, 0.0), ID_FLOOR: DF.SURFACE,
}

# -------------------------------------------------------------- palettes
VARIANTS = {
    "red_brick": {"brick": (138, 77, 59), "brick2": (114, 65, 52), "mortar": (143, 128, 113),
                  "front": (214, 210, 199), "back": (142, 124, 104), "board": (82, 62, 51),
                  "fascia": (70, 60, 55), "sheet": (112, 106, 99), "door": (120, 76, 48)},
    "brown_brick": {"brick": (108, 82, 66), "brick2": (88, 68, 57), "mortar": (124, 113, 101),
                    "front": (216, 211, 200), "back": (150, 136, 116), "board": (74, 60, 52),
                    "fascia": (60, 55, 52), "sheet": (104, 100, 95), "door": (142, 88, 48)},
    "yellow_brick": {"brick": (190, 160, 112), "brick2": (172, 142, 98),
                     "mortar": (174, 162, 142), "front": (100, 72, 54), "back": (204, 194, 172),
                     "board": (86, 64, 50), "fascia": (76, 60, 50), "sheet": (118, 108, 96),
                     "door": (120, 74, 44)},
    "white_brick": {"brick": (203, 198, 187), "brick2": (189, 183, 171),
                    "mortar": (178, 173, 162), "front": (88, 67, 55), "back": (198, 191, 175),
                    "board": (78, 62, 53), "fascia": (66, 57, 52), "sheet": (124, 121, 115),
                    "door": (136, 84, 48)},
}
DEFAULT_VARIANT = "red_brick"
FIXED = {
    ID_GLASS: glazing.BASE, ID_PLINTH: (142, 140, 134), ID_BLANK: (52, 52, 52),
    ID_FELT: (88, 87, 85), ID_METAL: (122, 122, 119), ID_FRAME: (88, 69, 57),
    ID_HANDLE: (158, 154, 146), ID_CONC: (176, 172, 162), ID_FLOOR: DF.COLOUR,
}
BAND_IDS = {
    "PLINTH": ((0, 43), {ID_PLINTH}),
    "BRICK": ((46, 272), set(BRICKS)),
    "ROOF": ((274, 457), {ID_FELT}),
    "FASCIA": ((459, 492), {ID_FASCIA}),
    "SHEET": ((494, 562), {ID_SHEET}),
    "METAL": ((563, 575), {ID_METAL}),
}


# =================================================================== bands
def paint_plinth(c):
    """Smooth cast concrete, a joint every 3.2 m."""
    y0, h = PLINTH_Y0, PLINTH_H
    c.paint(0, ATLAS, y0 - 3, y0 + h + 2, ID_PLINTH, 1.0, 1.0, height=0.0)
    for k in range(5):
        x = k * 204.8 + 60.0
        c.mul(x, x + 1.0, y0 - 3, y0 + h + 2, 0.72, ao=0.8)
        c.lift(x, x + 1.0, y0 - 3, y0 + h + 2, -0.006)
    c.mul(0, ATLAS, y0 + h - 1.5, y0 + h + 2, 0.80, ao=0.78)       # under the brick


def paint_brick(c):
    brickwork.paint(c, 0, ATLAS, BR_Y0 - BR_PAD, BR_Y0 + BR_P + BR_PAD, BRICKS,
                    tone_courses=COURSES, seed=43, y_ref=BR_Y0, tone=(0.88, 0.24),
                    joint_shade=0.92, arris=0.003)


def close_brick(c):
    """Make BRICK periodic: the bond already is, but noise and weathering are
    not, so the last BR_PAD rows fade into the rows under the first; then the
    gutters."""
    s = c.ss
    n, lo, hi = BR_PAD * s, BR_Y0 * s, (BR_Y0 + BR_P) * s
    w = atlas.smoothstep(0.0, 1.0, (np.arange(n) + 0.5) / n)[:, None].astype(np.float32)
    for a in (c.shade, c.ao, c.height) + tuple(c.weather.f.values()):
        a[hi - n:hi] = a[hi - n:hi] * (1.0 - w) + a[lo - n:lo] * w
    atlas.pad_periodic(c, BR_Y0, BR_P, BR_PAD)


def paint_roof(c):
    """Mineral felt: 1 m strips along the building, a dark torched lap at each
    edge and end laps now and then."""
    y0, h = ROOF_Y0, ROOF_H
    c.paint(0, ATLAS, y0 - ROOF_PAD, y0 + h + 2, ID_FELT, 1.0, 1.0, height=0.0)
    sy, sx, Y, X = c.field(0, ATLAS, y0 - ROOF_PAD, y0 + h + 2)
    p = ROOF_PPM
    v = y0 + h - Y                                # from the roof's edge inward
    r = np.floor(v / p).astype(np.int64)
    d = v - r * p
    u = X + 173.0 * r
    piece = np.floor(u / 512.0).astype(np.int64) % 2
    lap, end = d < 1.2, (u % 512.0) < 1.6
    c.shade[sy, sx] = (0.90 + 0.18 * atlas.hash_unit(r % 8, piece, 5)) * np.where(
        lap | end, 0.70, 1.0)
    c.ao[sy, sx] = np.where(lap | end, 0.85, 1.0)
    c.height[sy, sx] = 0.004 * np.clip(1.0 - d / p, 0.0, 1.0)


def paint_fascia(c):
    """The roof edge in folded sheet: two lapped lengths of its height under a
    capping, upright seams every 2 m."""
    y0, h = FASC_Y0, FASC_H
    top, cap = y0 + h, y0 + h - CAP_PX
    c.paint(0, ATLAS, y0 - 2, top + 2, ID_FASCIA, 1.0, 1.0, height=0.0)
    mid = y0 + 0.5 * (cap - y0)
    c.paint(0, ATLAS, mid, cap, None, 1.04, 1.0, height=0.010)
    c.mul(0, ATLAS, mid - 1.0, mid, 0.72, ao=0.75)
    c.paint(0, ATLAS, y0 - 2, y0 + 1, None, 0.80, 0.82, height=0.010)
    c.paint(0, ATLAS, cap, top + 2, None, 1.08, 1.0, height=0.026)
    c.mul(0, ATLAS, cap - 1.2, cap, 0.68, ao=0.72)
    sy, sx, _, X = c.field(0, ATLAS, y0 - 2, top + 2)
    seam = (X % 128.0) < 1.25
    c.shade[sy, sx] *= np.where(seam, 0.74, 1.0)
    c.height[sy, sx] += np.where(seam, 0.012, 0.0)


def paint_sheet(c):
    """Profiled sheet, ribs upright every 0.20 m, a trim at its head."""
    y0, h = SHEET_Y0, SHEET_H
    c.paint(0, ATLAS, y0 - 2, y0 + h + 2, ID_SHEET, 1.0, 1.0, height=0.0)
    sy, sx, _, X = c.field(0, ATLAS, y0 - 2, y0 + h + 2)
    t = (X % 12.8) / 12.8
    rib = np.clip(np.minimum(t, 0.40 - t) / 0.08, 0.0, 1.0)
    c.height[sy, sx] = 0.022 * rib
    c.shade[sy, sx] = 0.93 + 0.09 * rib
    c.ao[sy, sx] = 0.90 + 0.10 * rib
    c.paint(0, ATLAS, y0 + h - 7, y0 + h + 2, ID_SHEET, 1.02, 1.0, height=0.030)
    c.mul(0, ATLAS, y0 + h - 8, y0 + h - 7, 0.72, ao=0.76)
    c.mul(0, ATLAS, y0 - 2, y0 + 3, 0.84, ao=0.80)


def paint_metal(c):
    y0, h = METAL_Y0, METAL_H
    c.paint(0, ATLAS, y0 - 2, y0 + h + 2, ID_METAL, 1.0, 1.0, height=0.0)
    sy, sx, Y, _ = c.field(0, ATLAS, y0 - 2, y0 + h + 2)
    u = np.clip(2.0 * (Y - y0) / h - 1.0, -1.0, 1.0)
    c.height[sy, sx] = 0.03 * np.sqrt(1.0 - u * u)


# ================================================================ openings
def boards(c, x0, x1, y0, y1, mid, pitch=0.125, seed=11, shade=1.0):
    """Upright boards with an open joint between them."""
    sy, sx, _, X = c.field(x0, x1, y0, y1)
    p = m(pitch)
    b = np.floor((X - x0) / p).astype(np.int64)
    col = X - x0 - b * p
    gap = col < 1.0
    c.mid[sy, sx] = mid
    c.shade[sy, sx] = shade * (0.92 + 0.16 * atlas.hash_unit(seed, b)) * np.where(
        gap, 0.62, 1.0)
    c.ao[sy, sx] = np.where(gap, 0.70, 1.0)
    c.height[sy, sx] = 0.010 * np.clip(np.minimum(col, p - col) / 1.4, 0.0, 1.0)


def pane(c, x0, x1, y0, y1, shade=1.0, line=1.0):
    c.paint(x0, x1, y0, y1, ID_GLASS, shade, 0.9, height=0.0)
    if line:
        c.mul(x0, x1, y1 - line, y1, 0.82, ao=0.8)


def sash(c, x0, x1, y0, y1, f, h=0.012):
    """One light: its frame *f* px wide round a pane."""
    c.paint(x0, x1, y0, y1, ID_FRAME, 1.04, 1.0, height=0.0)
    c.bevel(x0, x1, y0, y1, h, 1.0)
    c.mul(x0, x0 + 0.5, y0, y1, 0.74, ao=0.8)
    c.mul(x1 - 0.5, x1, y0, y1, 0.74, ao=0.8)
    pane(c, x0 + f, x1 - f, y0 + f, y1 - f)


def window(c, x0, x1, y0, y1, vent_left):
    """A wide fixed pane and a narrow vent sash in one dark frame."""
    c.paint(x0, x1, y0, y1, ID_FRAME, 0.96, 1.0, height=0.0)
    c.bevel(x0, x1, y0, y1, 0.018, 1.0)
    e, f = m(0.035), m(0.050)
    cut = x0 + m(VENT_W) if vent_left else x1 - m(VENT_W)
    a, b = x0 + e, x1 - e
    sash(c, a, cut, y0 + e, y1 - e, f)
    sash(c, cut, b, y0 + e, y1 - e, f)


def paint_window(c, kind):
    x0, y0 = WINDOWS[kind]
    x1, y1 = x0 + m(WIN_W), y0 + m(WIN_H)
    c.paint(x0 - 2, x1 + 2, y0 - 2, y1 + 2, ID_FRAME, 0.96, 1.0, height=0.0)
    window(c, x0, x1, y0, y1, vent_left=kind != "win_b")
    c.mul(x0 - 2, x1 + 2, y1 - 1.2, y1 + 2, 0.72, ao=0.72)
    c.paint(x0 - 2, x1 + 2, y0 - 2, y0 + 2.2, ID_METAL, 1.0, 1.0, height=0.022)
    c.mul(x0 - 2, x1 + 2, y0 - 2, y0 + 0.75, 0.74, ao=0.8)


def glazed_strip(c, x0, x1, y0, y1, q, line=1.0):
    """The stair's lights one over another at *q* px a metre: each a fixed
    pane, every other one with a low vent under it."""
    c.paint(x0, x1, y0, y1, ID_FRAME, 1.0, 1.0, height=0.012 if line else 0.0)
    f, p = 0.065 * q, (y1 - y0) / LIGHTS
    for k in range(LIGHTS):
        a, b = y0 + k * p + f, y0 + (k + 1) * p - 0.4 * f
        if k % 2 == 0:
            pane(c, x0 + f, x1 - f, a, a + 0.20 * q, line=line)
            a += 0.20 * q + 0.7 * f
        pane(c, x0 + f, x1 - f, a, b, line=line)


def paint_strip(c):
    x, y, w, h = STRIP
    boards(c, x - 2, x + w + 2, y - 2, y + h + 2, ID_BOARD, seed=12)
    ax = x + m((STAIR_W - GLAZED_W) / 2.0)
    a, b = y + m(GLAZED[0] - STRIP_REF), y + m(GLAZED[1] - STRIP_REF)
    c.mul(ax - 1.5, ax + m(GLAZED_W) + 1.5, a - 1.5, b + 1.5, 0.66, ao=0.7)
    glazed_strip(c, ax, ax + m(GLAZED_W), a, b, PPM)
    for z in FLOORS[1:]:                          # the boards' level joints
        yy = y + m(z - STRIP_REF - 0.20)
        for p, q in ((x - 2, ax - 1), (ax + m(GLAZED_W) + 1, x + w + 2)):
            c.mul(p, q, yy, yy + 1.2, 0.60, ao=0.7)
    for p, q in ((x - 2, x + 1), (x + w - 1, x + w + 2)):
        c.mul(p, q, y - 2, y + h + 2, 0.80, ao=0.78)
    c.mul(x - 2, x + w + 2, y + h - m(0.25), y + h + 2, 0.86, ao=0.74)


def entrance(c, x0, y0, q, fine=True):
    """The lobby's back wall at *q* px a metre: the leaf on the stair's axis
    with a light over it, a fixed side light on one side and a boarded panel
    with the bell plate and letter flap on the other."""
    w, h = STAIR_W, LOBBY_H
    X = lambda v: x0 + v * q  # noqa: E731
    Y = lambda v: y0 + v * q  # noqa: E731
    line = 1.0 if fine else 0.0
    l0, l1 = LEAF_X - LEAF_W / 2.0, LEAF_X + LEAF_W / 2.0
    c.paint(X(0), X(w), Y(0), Y(h), ID_FRAME, 0.96, 0.92, height=0.0)
    if fine:
        boards(c, X(0) - 2, X(l0 - 0.06), Y(0), Y(h), ID_BOARD, seed=13)
        c.paint(X(0.24), X(0.44), Y(1.30), Y(1.62), ID_HANDLE, 0.92, 1.0, height=0.02)
        c.mul(X(0.24), X(0.44), Y(1.30), Y(1.30) + 0.8, 0.7)
        for k in range(4):
            c.mul(X(0.28), X(0.40), Y(1.36 + 0.06 * k), Y(1.36 + 0.06 * k) + 1.0, 0.55)
        c.bevel(X(l0 - 0.06), X(w), Y(0), Y(h), 0.02, 1.0)
    else:
        c.paint(X(0), X(l0 - 0.06), Y(0), Y(h), ID_BOARD, 0.95, 0.9)
    # side light, over a low solid panel, and the lights above the door head
    pane(c, X(l1 + 0.08), X(w - 0.07), Y(0.55), Y(LEAF_H - 0.03), line=line)
    pane(c, X(l0 + 0.02), X(l1 - 0.02), Y(LEAF_H + 0.07), Y(h - 0.08), line=line)
    pane(c, X(l1 + 0.08), X(w - 0.07), Y(LEAF_H + 0.07), Y(h - 0.08), line=line)
    c.paint(X(l0), X(l1), Y(0), Y(LEAF_H), ID_DOOR, 1.0, 1.0, height=0.012 if fine else 0.0)
    pane(c, X(l0 + 0.14), X(l1 - 0.14), Y(0.50), Y(LEAF_H - 0.14), line=line)
    if fine:
        c.mul(X(l0) - 0.6, X(l0) + 0.4, Y(0), Y(LEAF_H), 0.55, ao=0.7)
        c.mul(X(l1) - 0.4, X(l1) + 0.6, Y(0), Y(LEAF_H), 0.55, ao=0.7)
        c.mul(X(l0), X(l1), Y(LEAF_H) - 0.4, Y(LEAF_H) + 0.8, 0.55, ao=0.7)
        c.paint(X(l0) + 2, X(l1) - 2, Y(0) + 2, Y(0.22), ID_HANDLE, 0.82, 0.95, height=0.018)
        c.paint(X(l0 + 0.05), X(l0 + 0.09), Y(0.80), Y(1.35), ID_HANDLE, 1.0, 1.0,
                height=0.045)
        c.paint(X(0), X(w), Y(0), Y(0) + 1.5, ID_METAL, 0.75, 0.7, height=0.0)


def paint_entrance(c):
    x, y, w, h = ENTRANCE
    c.paint(x - 2, x + w + 2, y - 2, y + h + 2, ID_FRAME, 0.9, 0.9, height=0.0)
    entrance(c, x, y, PPM)
    # a sheltered lobby: less sky toward its head and sides
    sy, sx, Y, X = c.field(x - 2, x + w + 2, y - 2, y + h + 2)
    v = np.clip((Y - y) / h, 0.0, 1.0)
    u = np.clip(np.minimum(X - x, x + w - X) / m(0.5), 0.0, 1.0)
    c.ao[sy, sx] *= (1.0 - 0.35 * v ** 2) * (0.85 + 0.15 * u)


def paint_back(c, kind):
    """A balcony's back wall: painted boarding, the glazed door and the window
    beside it in one frame, darker toward the slab above."""
    x, y, w, h = BACK[kind]
    boards(c, x - 2, x + w + 2, y - 2, y + h + 2, ID_BACK, pitch=0.15,
           seed=14 if kind == "back_a" else 15)
    dx, dw, dh = BDOOR
    wx, ww, sill = BWIN
    a, b, e = x + m(dx), x + m(dx + dw), y + m(dh)
    p, q = x + m(wx), x + m(wx + ww)
    c.mul(a - 1.2, b + 1.2, y - 2, e + 1.2, 0.72, ao=0.75)
    c.mul(p - 1.2, q + 1.2, y + m(sill) - 1.2, e + 1.2, 0.72, ao=0.75)
    c.paint(a, b, y - 2, e, ID_FRAME, 0.96, 1.0, height=0.0)
    c.bevel(a, b, y, e, 0.018, 1.0)
    sash(c, a + m(0.04), b - m(0.04), y + m(0.05), e - m(0.04), m(0.085))
    c.paint(a + m(0.125), b - m(0.125), y + m(0.12), y + m(0.42), ID_FRAME, 1.08, 1.0,
            height=0.006)
    c.paint(b - m(0.10), b - m(0.065), y + m(0.98), y + m(1.12), ID_HANDLE, 0.9, height=0.03)
    window(c, p, q, y + m(sill), e, vent_left=False)
    c.paint(p, q, y + m(sill) - 1.5, y + m(sill) + 0.6, ID_METAL, 0.9, 0.9, height=0.02)
    shade_recess(c, x, y, w, h, PPM)


def shade_recess(c, x, y, w, h, q):
    """What a wall deep in a balcony loses of the sky: toward the slab over
    it, the floor behind the solid front, and the side walls."""
    sy, sx, Y, X = c.field(x - 2, x + w + 2, y - 2, y + h + 2)
    z = np.clip((Y - y) / q, 0.0, None)
    u = np.clip(np.minimum(X - x, x + w - X) / q / 0.6, 0.0, 1.0)
    top = np.clip((h / q - z) / 1.0, 0.0, 1.0)
    f = (0.78 + 0.22 * np.clip(z / 1.1, 0.0, 1.0)) * (0.74 + 0.26 * top) * (0.88 + 0.12 * u)
    c.ao[sy, sx] *= f
    c.shade[sy, sx] *= 0.80 + 0.20 * f


def paint_side(c):
    """A balcony's side wall: smooth painted concrete, U inward from the wall
    plane."""
    x, y, w, h = SIDE
    c.paint(x - 2, x + w + 2, y - 2, y + h + 2, ID_CONC, 1.0, 1.0, height=0.0)
    sy, sx, Y, X = c.field(x - 2, x + w + 2, y - 2, y + h + 2)
    u = np.clip((X - x) / w, 0.0, 1.0)
    z = np.clip((Y - y) / PPM, 0.0, None)
    f = (1.0 - 0.30 * u) * (0.80 + 0.20 * np.clip(z / 1.1, 0.0, 1.0))
    c.ao[sy, sx] = f
    c.shade[sy, sx] = 0.86 + 0.14 * f


def paint_front(c):
    """A balcony's solid front: a cast panel with shallow upright grooves
    between a plain foot, which covers the slab's edge, and the rail."""
    x, y, w, h = FRONT
    c.paint(x - 2, x + w + 2, y - 2, y + h + 2, ID_FRONT, 1.0, 1.0, height=0.012)
    a, b = y + m(BALC_SLAB) + 1.0, y + h - m(0.17)
    x0, x1 = x + m(0.14), x + w - m(0.14)
    sy, sx, _, X = c.field(x0, x1, a, b)
    p = (x1 - x0) / 26.0
    t = np.abs(((X - x0) / p) % 1.0 - 0.5) * p    # from a groove's middle, px
    k = np.clip((t - 0.7) / 0.8, 0.0, 1.0)
    c.height[sy, sx] = 0.012 * k
    c.shade[sy, sx] = 0.84 + 0.16 * k
    c.ao[sy, sx] = 0.82 + 0.18 * k
    c.paint(x - 2, x + w + 2, y + h - m(0.05), y + h + 2, ID_METAL, 1.0, 1.0, height=0.03)
    c.mul(x - 2, x + w + 2, y + h - m(0.05) - 1.2, y + h - m(0.05), 0.78, ao=0.80)
    c.mul(x - 2, x + w + 2, y - 2, y + 1.2, 0.80, ao=0.82)


# ===================================================== the last tier's walls
def far_wall(c, x, y, w):
    """Brick and plinth from the ground to Z_WALL at PPM3, one mean colour
    with the bond's mottling."""
    q, h = PPM3, Z_WALL * PPM3
    c.paint(x - 2, x + w + 2, y - 2, y + h + 2, ID_FAR, 1.0, 0.95, height=0.0)
    c.paint(x - 2, x + w + 2, y - 2, y + Z_PLINTH * q, ID_PLINTH, 0.98, 0.95, height=0.0)
    c.mul(x - 2, x + w + 2, y + (Z_ROOF - 0.12) * q, y + h + 2, 0.90, ao=0.85)


def far_window(c, x, y, s, z, vent_left):
    """A window centred at *s*, its sill at *z*, on the wall whose foot's left
    end is (x, y)."""
    q = PPM3
    a, b = x + (s - WIN_W / 2.0) * q, x + (s + WIN_W / 2.0) * q
    lo, hi = y + z * q, y + (z + WIN_H) * q
    c.paint(a, b, lo, hi, ID_FRAME, 0.92, 0.95)
    f = 0.085 * q
    cut = a + VENT_W * q if vent_left else b - VENT_W * q
    for p, r in ((a + f, cut - 0.6 * f), (cut + 0.6 * f, b - f)):
        pane(c, p, r, lo + f, hi - f, 0.96, line=0.0)
    # the reveal's shadow at its head, and the sill
    c.mul(a, b, hi - 1.2, hi, 0.70, ao=0.8)
    c.paint(a, b, lo, lo + 0.8, ID_METAL, 0.95, 1.0)


def street_vent(i, f):
    """Which side the vent sash is on in street module *i*, storey *f*: each
    flat's pair of windows is alike."""
    return ((i + 1) // 2 + f) % 2 == 0


def paint_far(c):
    q = PPM3
    x, y, w, _h = FAR["street"]
    far_wall(c, x, y, w)
    for i in range(1, RUN + 1):
        s = (i - 0.5) * MODULE
        if i not in STAIR_MODULES:
            for f, z in enumerate(FLOORS):
                far_window(c, x, y, s, z + SILL, street_vent(i, f))
            continue
        a, b = x + (s - STAIR_W / 2.0) * q, x + (s + STAIR_W / 2.0) * q
        c.paint(a, b, y + LOBBY_H * q, y + Z_WALL * q + 2, ID_BOARD, 0.94, 0.9, height=0.0)
        g = GLAZED_W / 2.0 * q
        glazed_strip(c, x + s * q - g, x + s * q + g, y + GLAZED[0] * q, y + GLAZED[1] * q,
                     q, line=0.0)
        c.mul(a, b, y + (Z_ROOF - 0.12) * q, y + Z_WALL * q + 2, 0.86, ao=0.85)
        entrance(c, a, y, q, fine=False)
        # a lobby a metre deep: floor and walls in its own shade
        c.mul(a, b, y, y + LOBBY_H * q, 0.52, ao=0.50)
        c.mul(a, a + 0.25 * q, y, y + LOBBY_H * q, 0.85)
        c.mul(b - 0.25 * q, b, y, y + LOBBY_H * q, 0.85)
    x, y, w, _h = FAR["yard"]
    far_wall(c, x, y, w)
    for f, z in enumerate(FLOORS):
        far_window(c, x, y, W_SPAN / 2.0, z + SILL, f % 2 == 0)
    x, y, w, h = FAR["stack"]
    c.paint(x - 2, x + w + 2, y - 2, y + h + 2, ID_BACK, 0.98, 1.0, height=0.0)
    dx, dw, dh = BDOOR
    wx, ww, sill = BWIN
    for k, z in enumerate(FLOORS):
        yf = y + (z - STACK_Z[0]) * q
        head = (FLOORS + (Z_ROOF + BALC_SLAB,))[k + 1] - BALC_SLAB - z
        for p, r, lo, vent in ((dx, dx + dw, 0.0, 0.0), (wx, wx + ww, sill, VENT_W)):
            a, b = x + p * q, x + r * q
            c.paint(a, b, yf + lo * q, yf + dh * q, ID_FRAME, 0.94, 0.95)
            g = 0.09 * q
            foot = yf + max(lo * q + g, 0.42 * q if not lo else 0.0)
            pane(c, a + g, b - vent * q - g, foot, yf + dh * q - g, 0.96, line=0.0)
            if vent:
                pane(c, b - vent * q + 0.4 * g, b - g, foot, yf + dh * q - g, 0.96, line=0.0)
        shade_recess(c, x, yf, w, head * q, q)
        # the floor, or the slab over the storey below, that this tier leaves
        # out: seen over a front from above and under one from the ground
        c.paint(x - 2, x + w + 2, max(yf - 0.45 * q, y - 2), yf, ID_CONC, 0.66, 0.60)
    c.paint(x - 2, x + w + 2, y + (Z_ROOF - STACK_Z[0]) * q, y + h + 2, ID_CONC, 0.6, 0.6)


def paint_patches(c):
    atlas.paint_patches(c, PATCHES, {
        "blank": (ID_BLANK, 1.0, 0.5), "sill": (ID_METAL, 0.94, 0.85),
        "head": (ID_FAR, 0.66, 0.60), "reveal": (ID_FAR, 0.80, 0.75),
        "lobby_head": (ID_CONC, 0.88, 0.55), "canopy": (ID_FELT, 1.0, 1.0),
        "canopy_edge": (ID_CONC, 1.08, 1.0), "canopy_under": (ID_CONC, 0.94, 0.66),
        "ceiling": (ID_CONC, 0.92, 0.55), "pave": (ID_CONC, 0.76, 0.66),
        "slab": (ID_CONC, 0.92, 0.70), "rail": (ID_METAL, 1.0, 1.0),
        "inner": (ID_FRONT, 0.90, 0.75), "cap": (ID_FASCIA, 1.05, 1.0),
        "flue": (ID_BLANK, 0.45, 0.35), "vent": (ID_METAL, 1.0, 1.0),
        "far_floor": (ID_CONC, 0.66, 0.60), "roof_flat": (ID_FELT, 0.97, 1.0),
        "inner_side": (ID_CONC, 0.92, 0.75), "soffit": (ID_FASCIA, 0.90, 0.75)})


# ================================================================== checks
def check_regions():
    rects = dict(PATCHES)
    rects.update(BACK)
    rects.update({k: v + (m(WIN_W), m(WIN_H)) for k, v in WINDOWS.items()})
    rects.update({"far_" + k: r for k, r in FAR.items()})
    rects.update({"strip": STRIP, "entrance": ENTRANCE, "side": SIDE, "front": FRONT,
                  "floor": FLOOR.rect})
    bad = atlas.region_problems(rects, ATLAS, bands_top=METAL_Y0 + METAL_H)
    if bad:
        raise ValueError("atlas layout: " + "; ".join(bad))


def weather(c):
    """Where the weather goes; scripts/weathering.py says what it looks like.
    BRICK repeats up the wall, so it only takes noise."""
    w = weathering.Weather(c, clean=(ID_GLASS,), steel=(ID_METAL,))
    w.grime()
    w.fade((ID_BOARD, ID_FRAME, ID_DOOR, ID_FASCIA, ID_SHEET, ID_FRONT, ID_BACK), amount=0.08)
    w.wash(BRICKS + (ID_FAR,), amount=0.012)
    w.add("F", 0, ATLAS, BR_Y0 - BR_PAD, BR_Y0 + BR_P + BR_PAD,
          lambda Y, X, nz: 0.06 * atlas.smoothstep(0.6, 1.6, nz("bloom")), BRICKS)
    w.plinth(0, ATLAS, PLINTH_Y0, PLINTH_Y0 + PLINTH_H, (ID_PLINTH,))
    y0, y1 = ROOF_Y0 - ROOF_PAD, ROOF_Y0 + ROOF_H + 2
    w.add("D", 0, ATLAS, y0, y1, lambda Y, X, nz: 0.16 * atlas.smoothstep(0.3, 1.0, nz("blotch")),
          (ID_FELT,))
    w.add("G", 0, ATLAS, y0, y1, lambda Y, X, nz: 0.12 * atlas.smoothstep(0.6, 1.0, nz("big")),
          (ID_FELT,))
    w.add("F", 0, ATLAS, y0, y1, lambda Y, X, nz: 0.06 + 0.12 * nz("big"), (ID_FELT,))
    w.runs(0, ATLAS, FASC_Y0 - 2, FASC_Y0 + FASC_H - CAP_PX, (ID_FASCIA,), 0.14, fall=10.0,
           lo=0.4, hi=1.6)
    w.runs(0, ATLAS, SHEET_Y0 - 2, SHEET_Y0 + SHEET_H - 7, (ID_SHEET,), 0.18, fall=20.0)
    x, y, rw, rh = FRONT
    w.runs(x - 2, x + rw + 2, y - 2, y + rh - m(0.05), (ID_FRONT,), 0.24, fall=20.0, lo=0.4,
           hi=1.8)
    w.add("D", x - 2, x + rw + 2, y - 2, y + 9, lambda Y, X, nz: 0.10
          * np.exp(-(Y - y).clip(0) / 4.0) * (0.6 + 0.4 * nz("blotch")), (ID_FRONT,))
    x, y, rw, rh = STRIP
    w.runs(x - 2, x + rw + 2, y + rh - m(1.2), y + rh, (ID_BOARD,), 0.12, fall=40.0)
    x, y, rw, rh = ENTRANCE
    w.door(x + m(LEAF_X - LEAF_W / 2.0), x + m(LEAF_X + LEAF_W / 2.0), y, y + m(LEAF_H),
           (ID_DOOR,), handle=(x + m(LEAF_X - LEAF_W / 2.0 + 0.07), y + m(1.05)))
    w.splash(x - 2, x + rw + 2, y, y + rh, (ID_BOARD, ID_FRAME))
    for k in ("street", "yard"):
        bx, by, bw, _bh = FAR[k]
        w.splash(bx - 2, bx + bw + 2, by, by + Z_PLINTH * PPM3, (ID_PLINTH,), ppm=PPM3,
                 specks=0.0)
    for x0, y0 in WINDOWS.values():
        w.window(x0, y0, m(WIN_W), m(WIN_H), y0 + 2.2, y0 + m(WIN_H), m(0.06), (ID_METAL,),
                 (ID_FRAME,))
    DF.weather(w, FLOOR, ID_FLOOR)
    return w


# ================================================================ resolving
def paint(ss=atlas.SS):
    """Paint once: ids, shade, AO and height. Colour comes later, per variant."""
    check_regions()
    c = atlas.Canvas(ATLAS, ss, PPM)
    for fn in (paint_plinth, paint_brick, paint_roof, paint_fascia, paint_sheet, paint_metal):
        fn(c)
    c.check_bands(BAND_IDS)
    paint_strip(c)
    paint_entrance(c)
    for kind in BACK:
        paint_back(c, kind)
    paint_side(c)
    for kind in WINDOWS:
        paint_window(c, kind)
    paint_front(c)
    paint_far(c)
    DF.paint(c, FLOOR, ID_FLOOR)
    paint_patches(c)

    c.shade *= 1.0 + 0.022 * atlas.noise(c, 3, 40.0) + 0.013 * atlas.noise(c, 4, 8.0)
    upright = np.isin(c.mid, (ID_BOARD, ID_DOOR))
    vgrain = atlas.noise(c, 10, 0.35, 40.0)
    c.shade[upright] *= 1.0 + 0.045 * vgrain[upright]
    c.height[upright] += 0.0003 * vgrain[upright]
    brick = np.isin(c.mid, (ID_BRICK, ID_BRICK2))
    rough = atlas.noise(c, 19, 2.2, 0.9)
    c.shade[brick] *= 1.0 + 0.035 * rough[brick]
    c.height[brick] += 0.0008 * rough[brick]
    far = c.mid == ID_FAR
    c.shade[far] *= 1.0 + 0.035 * atlas.noise(c, 20, 3.0, 1.2)[far]
    mineral = np.isin(c.mid, (ID_PLINTH, ID_CONC, ID_FRONT, ID_FELT, ID_BACK) + BRICKS)
    pores = atlas.noise(c, 9, 0.8)
    c.shade[mineral] *= 1.0 + 0.026 * pores[mineral]
    c.height[mineral] += 0.0003 * pores[mineral]
    DF.grain(c, ID_FLOOR, pores)
    weather(c)
    close_brick(c)
    c.pad()
    return c


def lut(variant, far=None):
    pal = VARIANTS[variant]
    t = np.zeros((256, 3), np.float32)
    for i, col in FIXED.items():
        t[i] = col
    for i, key in ((ID_BRICK, "brick"), (ID_BRICK2, "brick2"), (ID_MORTAR, "mortar"),
                   (ID_FRONT, "front"), (ID_BACK, "back"), (ID_BOARD, "board"),
                   (ID_FASCIA, "fascia"), (ID_SHEET, "sheet"), (ID_DOOR, "door")):
        t[i] = pal[key]
    t[ID_FAR] = pal["brick"] if far is None else far
    return t


def resolve(c, variant, grime):
    """One variant's albedo, the last tier's flat wall colour matched to the
    brick band's mean as it came out."""
    rgb = atlas.albedo(c, lut(variant), grime=grime)
    x, y, _w, _h = FAR["yard"]
    flat = (slice(int(y + 0.8 * PPM3), int(y + 9.0 * PPM3)),
            slice(int(x), int(x) + 14))           # brick beside the windows
    mean = [atlas.srgb_to_linear(rgb[s]).reshape(-1, 3).mean(0)
            for s in ((slice(BR_Y0, BR_Y0 + BR_P), slice(None)), flat)]
    base = atlas.srgb_to_linear(np.asarray(VARIANTS[variant]["brick"], np.float32))
    far = atlas.linear_to_srgb(base * mean[0] / mean[1])
    return atlas.albedo(c, lut(variant, far), grime=grime)


def export(out_dir, ss=atlas.SS):
    os.makedirs(out_dir, exist_ok=True)
    c = paint(ss)
    cav = atlas.cavity(c, radius_px=1.5, depth_m=0.012)
    c.weather.dust(cav, (ID_BOARD,) + BRICKS)
    rough = 0.04 * atlas.noise(c, 13, 20.0)
    path = os.path.join(out_dir, ASSET)
    written = [
        atlas.save(atlas.orm(c, SURFACE, rough, 0.5 * cav), path + "_orm.png"),
        atlas.save(atlas.normal_map(c, flat_ids=(ID_GLASS,)), path + "_normal.png"),
        atlas.save(glazing.night_rooms(atlas.coverage(c, ID_GLASS) > 0,
                                       atlas.emission(c, ID_GLASS)), path + "_emission.png")]
    glass = atlas.coverage(c, ID_GLASS) >= 0.5
    for v in VARIANTS:
        rgb = glazing.rooms(glass, resolve(c, v, 0.25 * cav))
        written.append(atlas.save(rgb, "%s_albedo_%s.png" % (path, v)))
    return written


if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    if len(sys.argv) > 1 and sys.argv[1] == "export":
        for p in export(os.path.join(here, "export")):
            print(p)
    else:
        print(__doc__)
