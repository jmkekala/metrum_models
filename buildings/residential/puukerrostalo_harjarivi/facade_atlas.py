# SPDX-License-Identifier: GPL-3.0-or-later

"""Albedo, ORM, normal and emission atlas for puukerrostalo_harjarivi, and
the layout build.py maps into.

build.py imports the levels, openings, positions and region rects from here,
so the pixel layout and the UVs cannot drift apart. Importing this module only
defines those constants; the painting runs when paint() is called and is
rasterised by scripts/atlas.py (numpy and scipy; Pillow to save).

    python3 facade_atlas.py export      # writes every map into ./export

A trim sheet, rows from the bottom:

    y    3 ..   29   PLINTH  dark concrete, z 0 .. 0.40
    y   47 ..  181   WALL a  close upright boards of the left house
    y  209 ..  343   WALL b  the middle house's
    y  371 ..  505   WALL c  the right house's
    y  524 ..  596   ROOF    standing seam sheet, V compressed down the slope
    y  603 ..  621   FASCIA  the end eaves' edge with its gutter
    y  628 ..  646   VERGE   the gables' roof edge, U along it
    y  654 .. 1022   unique  far elevations, openings, balcony, patches

Every band spans the full width and tiles in U. The three wall bands carry the
same boards in three ids; 28 px, half of it each neighbour's own colour, keep
them apart down to mip 4. Boards run up the wall, so a band looks the same
wherever it is cut: build.py starts it afresh at every row, and no row is
taller than the band.
"""

import os
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                "..", "..", "..", "scripts"))
import atlas  # noqa: E402
import door_floor as DF  # noqa: E402
import glazing  # noqa: E402
import weathering  # noqa: E402

ASSET = "puukerrostalo_harjarivi"
ATLAS = 1024
PPM = 64.0

# ------------------------------------------------------------ levels, metres
Z_PLINTH = 0.40                 # the concrete base's top
FLOORS = (0.15, 3.15, 6.15)     # the three residential storeys
STOREY = 3.0
SILL = 0.55                     # the windows' sill over the floor
# where the walls are cut: under each storey's windows, where a flashing runs
# along the band's foot, and over them, where the band starts above it
ROWS = ((0.40, 0.0), (2.50, 0.07), (3.55, 0.0), (5.50, 0.07), (6.55, 0.0),
        (8.50, 0.07), (10.50, 0.07))            # (z, metres into the band)
Z_FAR = 8.80                    # the last tier's painted elevations end here

# ------------------------------------------------------------------ openings
# kind -> (width, height, casing side, sill, casing top), metres
_WIN = (1.10, 1.70, 0.08, 0.09, 0.08)
OPENINGS = {"win_a": _WIN, "win_b": _WIN, "win_c": _WIN, "win_d": _WIN}
REVEAL = 0.14
VENT_W = 0.36                   # a window's narrow casement
NICHE_W, NICHE_H, NICHE_D = 2.40, 2.42, 1.20    # the door's timber niche
LEAF_W, LEAF_H = 1.00, 2.10     # the street door's leaf, on the house's axis

# --------------------------------------------------------------- the facades
HOUSE_W = 13.20
# metres from the house's axis, + to the street viewer's right, by floor; the
# middle house's street front is the outer ones' mirror image
STREET_X = ((-5.00, -2.70, 2.70, 5.00), (-4.45, -2.15, 0.55, 3.25, 5.45),
            (-5.00, -2.70, 0.0, 2.70, 5.00))
MIRROR = (1.0, -1.0, 1.0)
YARD_X = 1.10                   # the yard's windows, either side of the axis
# the end walls, y in the build frame: the street is at -5.80
END_Y = ((-3.10, 2.30), (-2.45, 1.65), (-3.10, 2.30))
END_Y0, END_W = -5.80, 11.00
# the balcony stacks
BALC_X, BALC_W, BALC_D = 4.05, 4.20, 1.60
POST_W = 0.18                   # their frames' posts
RAIL = 1.05                     # the slatted front's top over the floor
BEAM = 0.28                     # the frame's beam, under every floor
Z_STACK = FLOORS[-1] + STOREY   # 9.15
BACK_W = BALC_W - 2.0 * POST_W  # 3.84: the wall at the back of a balcony
BACK_H = STOREY - BEAM


def pick(*key):
    """Which of the four painted windows goes where."""
    return "win_" + "abcd"[int(atlas.hash_int(17, *key)) % 4]


def street_items(k):
    """House *k*'s street windows, (kind, metres from the axis, sill)."""
    return [(pick(1, k, f, i), MIRROR[k] * x, z + SILL)
            for f, z in enumerate(FLOORS) for i, x in enumerate(STREET_X[f])]


def yard_items(k):
    return [(pick(2, k, f, i), x, z + SILL) for f, z in enumerate(FLOORS)
            for i, x in enumerate((-YARD_X, YARD_X))]


def end_items(k):
    """(kind, y, sill) on the end wall of house *k*, 0 or 2."""
    return [(pick(3, k, f, i), y, z + SILL) for f, z in enumerate(FLOORS)
            for i, y in enumerate(END_Y[f])]


# --------------------------------------------------------------- atlas bands
PLINTH_Y0, PLINTH_H = 3.0, Z_PLINTH * PPM
WALL_H, WALL_PAD = 134.0, 14
WALL_Y0 = (47.0, 209.0, 371.0)
JOINT = 4.0                     # px at the band's foot: the storey's flashing
ROOF_Y0, ROOF_H = 524.0, 72.0
ROOF_IN = 12.0                  # the slopes sample from here up: at mip 4, which a roof at
                                # 64 px/m meets by 180 m, the row under it is half white wall
FASC_Y0, FASC_H = 603.0, 18.0
GUTTER_PX = 8.0
PIPE_STRIP = (FASC_Y0 + FASC_H - 1 - GUTTER_PX / 2.0 - 2.5,
              FASC_Y0 + FASC_H - 1 - GUTTER_PX / 2.0 + 2.5)
VERGE_Y0, VERGE_H = 628.0, 18.0

# the last tier's elevations, z 0 .. Z_FAR, a house's side by side
PPM3 = 11.0
_FW, _FH, _FY = HOUSE_W * PPM3, Z_FAR * PPM3, 655.0
FAR = {}
for _k in range(3):
    FAR["street", _k] = (6.0 + _k * 338.0, _FY, _FW, _FH)
    FAR["yard", _k] = (6.0 + _k * 338.0 + _FW + 14.0, _FY, _FW, _FH)
UNI = 764.0                     # the row over them
FAR["end", 0] = (442.0, UNI + 128.0, END_W * PPM3, _FH)
FAR["end", 2] = (442.0 + END_W * PPM3 + 16.0, UNI + 128.0, END_W * PPM3, _FH)

NICHE = (4.0, UNI, NICHE_W * PPM, NICHE_H * PPM)
FLOOR = DF.Floor(4.0, UNI + 164.0, NICHE_W, NICHE_D, tread=NICHE_W / 2.0)
FRONT = (165.0, UNI, BALC_W * PPM, (BEAM + RAIL) * PPM)      # a beam and the slats on it
BACK_PPM = 56.0
BACK = (165.0, UNI + 94.0, BACK_W * BACK_PPM, BACK_H * BACK_PPM)
WIN_W, WIN_H = (_WIN[0] + 2 * _WIN[2]) * PPM, (_WIN[1] + _WIN[3] + _WIN[4]) * PPM
ITEM_ORIGIN = {"win_a": (442.0, UNI), "win_b": (530.0, UNI), "win_c": (618.0, UNI),
               "win_d": (938.0, UNI + 92.0)}
# one row of six panels; three rows make a house's array
SOLAR_PPM = 32.0
PANEL_W, PANEL_H, SOLAR_N = 1.05, 1.74, 6
SOLAR = (710.0, UNI + 20.0, SOLAR_N * PANEL_W * SOLAR_PPM, PANEL_H * SOLAR_PPM)
STACK_PPM = 17.0                # a whole balcony stack's front, for the far tiers
STACK_FAR = (712.0, UNI + 92.0, BALC_W * STACK_PPM, Z_STACK * STACK_PPM)
TIMBER = (796.0, UNI + 92.0, BALC_D * PPM, 2.0 * PPM)         # the stacks' side walls
# the sheet's colours together on the left and the timber's on the right, clear of
# the white elevation under them: a mip-4 texel is as wide as a cell
PATCHES = {name: (926.0 + 18.0 * (i % 5), UNI + 10.0 + 18.0 * (i // 5), 8.0, 8.0)
           for i, name in enumerate((
               "blank", "base", "soffit", "sill", "deck",
               "valley", "canopy", "canopy_edge", "reveal", "frame",
               "lid", "vent", "cap", "canopy_under", "ceiling",
               "solar", "rail", "hatch"))}


def item_size_px(kind):
    w, h, cs, cb, ct = OPENINGS[kind]
    return (w + 2.0 * cs) * PPM, (h + cb + ct) * PPM


# -------------------------------------------------------------- material ids
ID_BLANK, ID_PLINTH, ID_WA, ID_WB, ID_WC, ID_ROOF = 0, 1, 2, 3, 4, 5
ID_TRIM, ID_SASH, ID_GLASS, ID_DOOR, ID_METAL, ID_TIMBER = 6, 7, 8, 9, 10, 11
ID_SLAT, ID_HANDLE, ID_FLOOR, ID_DECK, ID_CELL, ID_CFRAME, ID_BACK = 12, 13, 14, 15, 16, 17, 18
WALLS = (ID_WA, ID_WB, ID_WC)
SURFACE = {
    ID_BLANK: (0.95, 0.0), ID_PLINTH: (0.90, 0.0), ID_WA: (0.84, 0.0), ID_WB: (0.84, 0.0),
    ID_WC: (0.84, 0.0), ID_ROOF: (0.46, 0.0), ID_TRIM: (0.62, 0.0), ID_SASH: (0.52, 0.0),
    ID_GLASS: (0.08, 0.0), ID_DOOR: (0.44, 0.0), ID_METAL: (0.46, 0.0),
    ID_TIMBER: (0.74, 0.0), ID_SLAT: (0.80, 0.0), ID_HANDLE: (0.32, 0.80),
    ID_FLOOR: DF.SURFACE, ID_DECK: (0.88, 0.0), ID_CELL: (0.32, 0.0), ID_CFRAME: (0.45, 0.0),
    ID_BACK: (0.80, 0.0),
}

# ------------------------------------------------------------------ palettes
OCHRE = (166, 126, 80)
VARIANTS = {
    # the three houses' boards from the viewer's left, window surrounds,
    # balcony frames and niches, balcony slats, roof sheet, street doors
    "red_green_white": {"walls": ((106, 51, 43), (68, 81, 70), (204, 199, 186)),
                        "trim": OCHRE, "timber": (168, 128, 80), "slat": (108, 98, 88),
                        "roof": (66, 68, 70), "door": (70, 76, 78)},
    "tar_ochre": {"walls": ((74, 60, 50), (152, 115, 70), (98, 78, 64)),
                  "trim": (98, 76, 56), "timber": (162, 120, 74), "slat": (84, 72, 62),
                  "roof": (60, 61, 62), "door": (66, 58, 52)},
    "grey_natural": {"walls": ((146, 142, 134), (150, 124, 94), (92, 92, 90)),
                     "trim": (164, 128, 84), "timber": (168, 134, 92), "slat": (116, 110, 102),
                     "roof": (70, 73, 76), "door": (76, 80, 82)},
    "brown_sand": {"walls": ((92, 74, 62), (184, 166, 138), (118, 94, 76)),
                   "trim": (112, 82, 56), "timber": (164, 124, 80), "slat": (96, 82, 70),
                   "roof": (68, 66, 64), "door": (82, 70, 60)},
}
DEFAULT_VARIANT = "red_green_white"
FIXED = {
    ID_GLASS: glazing.BASE, ID_PLINTH: (82, 80, 77), ID_METAL: (104, 107, 109),
    ID_HANDLE: (150, 150, 146), ID_BLANK: (60, 60, 60), ID_FLOOR: DF.COLOUR,
    ID_DECK: (136, 128, 116), ID_CELL: (34, 38, 46), ID_CFRAME: (74, 77, 80),
    ID_BACK: (150, 142, 128),   # the boards behind the balconies, a greyed pine
}
BAND_IDS = {
    "PLINTH": ((0, 32), {ID_PLINTH}),
    "WALL_A": ((33, 195), {ID_WA}), "WALL_B": ((195, 357), {ID_WB}),
    "WALL_C": ((357, 519), {ID_WC}),
    "ROOF": ((520, 599), {ID_ROOF}), "FASCIA": ((600, 624), {ID_ROOF}),
    "VERGE": ((625, 649), {ID_ROOF}),
}

# --------------------------------------------------------------- relief, metres
BOARD_PX = 10.24                # a wall board, 0.16 m, 100 a sheet
BOARD_SHIFT = 3.6               # each joint's play, so boards are 0.10 to 0.22 m wide
JOINT_PX, JOINT_H = 1.0, 0.009
CASING_H, SILL_H, SASH_H = 0.020, 0.035, 0.014
SASH_W = 0.060                  # a sash's frame, seen from outside
GUTTER_R = 0.060
SEAM_H = 0.025                  # the roof sheet's standing seams, 0.5 m apart
FAR_SHADE = 0.955               # what the boards average to from afar


def m(v):
    """Metres -> pixels."""
    return v * PPM


# =================================================================== bands
def paint_plinth(c):
    """Dark smooth concrete, a joint every 3.2 m."""
    y0, h = PLINTH_Y0, PLINTH_H
    c.paint(0, ATLAS, y0 - 3, y0 + h + 3, ID_PLINTH, 1.0, 1.0, height=0.0)
    for x in range(5):
        xx = x * 204.8 + 40.0
        c.paint(xx, xx + 1.0, y0 - 3, y0 + h + 3, ID_PLINTH, 0.80, 0.85, height=-0.008)
    c.mul(0, ATLAS, y0 + h - 2, y0 + h + 3, 0.80, ao=0.80)     # under the boards' drip


def paint_walls(c):
    """Flat upright boards, close laid in uneven widths, a narrow open joint
    between them and each board its own tone; along the foot the flashing that
    parts the storeys."""
    for k, mid in enumerate(WALLS):
        a, b = WALL_Y0[k] - WALL_PAD, WALL_Y0[k] + WALL_H + WALL_PAD
        sy, sx, Y, X = c.field(0, ATLAS, a, b)
        # joints on the pitch, each moved a little, the first and last alike
        i = np.arange(int(ATLAS / BOARD_PX) + 1)
        at = i * BOARD_PX + BOARD_SHIFT * (atlas.hash_unit(51 + k, i % i[-1]) - 0.5)
        at -= at[0]
        at[-1] = ATLAS
        n = np.clip(np.searchsorted(at, X, side="right") - 1, 0, len(at) - 2)
        groove = X - at[n] < JOINT_PX
        tone = 0.92 + 0.13 * atlas.hash_unit(31 + k, n)
        grain = atlas.noise(c, 21 + k, 0.7, 18.0)[sy, sx]
        c.mid[sy, sx] = mid
        c.shade[sy, sx] = tone * np.where(groove, 0.70, 1.0) * (1.0 + 0.035 * grain)
        c.ao[sy, sx] = np.where(groove, 0.78, 1.0)
        c.height[sy, sx] = np.where(groove, -JOINT_H, 0.0) + 0.0008 * grain
        # the flashing: a thin edge of sheet and the shadow gap under it
        y0 = WALL_Y0[k]
        c.paint(0, ATLAS, y0, y0 + 1.6, mid, 0.62, 0.70, height=0.0)
        c.paint(0, ATLAS, y0 + 1.6, y0 + 3.2, mid, 0.90, 0.95, height=0.028)


def paint_roof(c):
    """Standing seam sheet: a seam every 0.5 m down the slope, and the ridge
    cap. V is compressed, so nothing else crosses it."""
    y0, h = ROOF_Y0, ROOF_H
    sy, sx, Y, X = c.field(0, ATLAS, y0 - 4, y0 + h + 3)
    dx = (X - 16.0) % 32.0
    dx = np.minimum(dx, 32.0 - dx)
    tray = np.floor((X - 16.0) / 32.0).astype(np.int64) % 32
    foot = (dx >= 1.1) & (dx < 2.3)
    c.mid[sy, sx] = ID_ROOF
    c.shade[sy, sx] = (1.0 + 0.09 * (atlas.hash_unit(5, tray) - 0.5)) * np.where(foot, 0.84, 1.0)
    c.height[sy, sx] = SEAM_H * np.clip((1.6 - dx) / 0.8, 0.0, 1.0)
    c.ao[sy, sx] = np.where(foot, 0.85, 1.0)
    c.paint(0, ATLAS, y0 + h - 1.6, y0 + h + 3, ID_ROOF, 1.06, 1.0, height=0.0)
    c.mul(0, ATLAS, y0 + h - 2.2, y0 + h - 1.6, 0.80, ao=0.85)


def paint_fascia(c):
    """The end eaves: a sheet-clad board and a half-round gutter over it."""
    y0, top = FASC_Y0, FASC_Y0 + FASC_H
    c.paint(0, ATLAS, y0 - 3, top + 3, ID_ROOF, 0.94, 1.0, height=0.0)
    c.paint(0, ATLAS, y0 - 3, y0 + 1, ID_ROOF, 0.82, 0.85)
    g0 = top - 1 - GUTTER_PX
    sy, sx, Y, X = c.field(0, ATLAS, g0, top - 1)
    u = 2.0 * (Y - g0) / GUTTER_PX - 1.0
    hang = (X % 64.0) < 2.0
    c.height[sy, sx] = GUTTER_R * np.sqrt(np.clip(1.0 - u * u, 0.0, 1.0))
    c.shade[sy, sx] = np.where(hang, 0.92, 1.12)
    c.mul(0, ATLAS, g0 - 2, g0 + 1, 0.80, ao=0.8)
    c.paint(0, ATLAS, top - 1, top + 3, ID_ROOF, 0.86, 1.0, height=0.0)


def paint_verge(c):
    """The gables' roof edge: a dark board under the sheet's folded edge."""
    y0, h = VERGE_Y0, VERGE_H
    c.paint(0, ATLAS, y0 - 3, y0 + 9.0, ID_ROOF, 0.90, 1.0, height=0.0)
    c.paint(0, ATLAS, y0 - 3, y0 + 1, ID_ROOF, 0.78, 0.85)
    c.paint(0, ATLAS, y0 + 9.0, y0 + h + 3, ID_ROOF, 1.08, 1.0, height=0.022)
    c.mul(0, ATLAS, y0 + 7.6, y0 + 9.0, 0.74, ao=0.78)


# ================================================================ openings
def boards(c, x, y, w, h, mid, pitch, seed, horizontal=False, gap=0.9, bleed=2):
    """Close timber boards over a rect: a groove every *pitch* px, each
    board its own tone."""
    sy, sx, Y, X = c.field(x - bleed, x + w + bleed, y - bleed, y + h + bleed)
    t = (Y - y) if horizontal else (X - x)
    n = np.floor(t / pitch).astype(np.int64)
    d = t - n * pitch
    groove = d < gap
    grain = (atlas.noise(c, seed, 14.0, 0.7) if horizontal
             else atlas.noise(c, seed, 0.7, 14.0))[sy, sx]
    c.mid[sy, sx] = mid
    c.shade[sy, sx] = (0.93 + 0.13 * atlas.hash_unit(seed, n + 7)) * np.where(
        groove, 0.66, 1.0) * (1.0 + 0.03 * grain)
    c.ao[sy, sx] = np.where(groove, 0.75, 1.0)
    c.height[sy, sx] = np.where(groove, -0.010, 0.0)


def _sash(c, x0, x1, y0, y1, f, shade=1.0):
    """One light: a frame *f* px wide round a pane."""
    c.paint(x0, x1, y0, y1, ID_SASH, 1.0, 1.0)
    c.bevel(x0, x1, y0, y1, SASH_H, 1.0)
    c.paint(x0 + f, x1 - f, y0 + f, y1 - f, ID_GLASS, shade, 0.9, height=0.0)
    c.mul(x0 + f, x1 - f, y1 - f - 1, y1 - f, 0.82, ao=0.8)


def paint_window(c, kind):
    """One window: timber surround, sheet sill, a fixed light and a narrow
    casement on one side."""
    x0, y0 = ITEM_ORIGIN[kind]
    w, h, cs, cb, ct = OPENINGS[kind]
    rw, rh = item_size_px(kind)
    ox0, ox1, oy0, oy1 = x0 + m(cs), x0 + m(cs + w), y0 + m(cb), y0 + m(cb + h)
    c.paint(x0 - 2, x0 + rw + 2, y0 - 2, y0 + rh + 2, ID_TRIM, 1.0, 1.0, height=0.0)
    c.bevel(x0, x0 + rw, y0, y0 + rh, CASING_H, 0.8)
    c.mul(ox0, ox1, oy1, oy1 + 1, 0.84, ao=0.80)
    c.paint(x0 - 2, x0 + rw + 2, y0 - 2, oy0, ID_METAL, 1.06, 1.0)
    c.bevel(x0, x0 + rw, y0, oy0, SILL_H, 1.0)
    c.paint(x0 - 2, x0 + rw + 2, y0 - 2, y0 + 1, ID_METAL, 0.72, 0.8)
    cut = ox1 - m(VENT_W) if kind in ("win_a", "win_c") else ox0 + m(VENT_W)
    _sash(c, ox0, cut, oy0, oy1, m(SASH_W))
    _sash(c, cut, ox1, oy0, oy1, m(SASH_W))


def entrance(c, x, y, q, fine=True):
    """The niche's back wall at *q* px a metre, from its lower-left corner:
    timber boards, the painted leaf on the axis with one tall pane, a light
    on either side and one over the leaf."""
    w, h = NICHE_W * q, NICHE_H * q
    if fine:
        boards(c, x, y, w, h, ID_TIMBER, m(0.10), 41)
    else:
        c.paint(x, x + w, y, y + h, ID_TIMBER, 0.62, 0.70, height=0.0)
    a = (NICHE_W - LEAF_W) / 2.0
    lx0, lx1, head = x + a * q, x + (a + LEAF_W) * q, y + LEAF_H * q
    s0, s1, top = x + 0.14 * q, x + w - 0.14 * q, y + (LEAF_H + 0.27) * q
    c.paint(s0, s1, y, top, ID_SASH, 0.96, 0.95, height=0.010 if fine else 0.0)
    f = 0.06 * q

    def pane(x0, x1, z0, z1):
        c.paint(x0, x1, z0, z1, ID_GLASS, 0.96, 0.9, height=0.0)
        if fine:
            c.mul(x0, x1, z1 - 1, z1, 0.82, ao=0.8)
    pane(s0 + f, lx0 - f, y + 0.12 * q, head)
    pane(lx1 + f, s1 - f, y + 0.12 * q, head)
    if fine:
        pane(lx0, lx1, head + f, top - 0.6 * f)
    c.paint(lx0, lx1, y, head, ID_DOOR, 1.0, 1.0, height=0.0)
    if fine:
        c.bevel(lx0, lx1, y + 1, head, 0.018, 1.0)
        for p, r in ((lx0 - 0.5, lx0 + 0.3), (lx1 - 0.3, lx1 + 0.5)):
            c.mul(p, r, y, head, 0.60, ao=0.7)
        c.mul(lx0, lx1, head - 0.4, head + 0.5, 0.64, ao=0.7)
    pane(lx0 + 0.18 * q, lx1 - 0.18 * q, y + 0.40 * q, head - 0.18 * q)
    if fine:
        c.paint(lx0 + 2, lx1 - 2, y + 2, y + 0.22 * q, ID_HANDLE, 0.92, 0.95, height=0.020)
        c.paint(lx1 - 0.12 * q, lx1 - 0.08 * q, y + 0.88 * q, y + 1.28 * q, ID_HANDLE,
                1.0, 1.0, height=0.045)
        c.mul(x - 2, x + w + 2, y + h - 5, y + h + 2, 0.86, ao=0.75)     # under the lintel


# ================================================================ balconies
def paint_front(c):
    """The frame's beam and the slatted front standing on it, between the
    frame's posts."""
    x, y, w, h = FRONT
    beam = m(BEAM)
    boards(c, x + m(POST_W), y + beam, w - 2 * m(POST_W), h - beam, ID_SLAT, m(0.11), 43, gap=1.5,
           bleed=0)
    c.paint(x - 2, x + w + 2, y - 2, y + beam, ID_TIMBER, 1.0, 1.0, height=0.0)
    c.mul(x - 2, x + w + 2, y + beam - 1.0, y + beam, 0.86, ao=0.9)
    c.mul(x, x + w, y + beam, y + beam + 2.0, 0.66, ao=0.7)
    for a in (x - 2, x + w - m(POST_W)):
        c.paint(a, a + m(POST_W) + 2, y - 2, y + h + 2, ID_TIMBER, 1.0, 1.0, height=0.0)
    a, b = x + m(POST_W), x + w - m(POST_W)
    c.mul(a, a + 1.2, y + beam, y + h, 0.72, ao=0.75)
    c.mul(b - 1.2, b, y + beam, y + h, 0.72, ao=0.75)
    c.paint(a, b, y + h - m(0.05), y + h + 2, ID_ROOF, 1.10, 1.0, height=0.020)
    c.mul(a, b, y + h - m(0.05) - 1, y + h - m(0.05), 0.70, ao=0.8)


def back_wall(c, x, y, q, h, fine=True, z0=0.0):
    """The wall at the back of a balcony, from *z0* over its floor: timber
    boards, a glazed door and a wide window beside it."""
    w = BACK_W * q
    if fine:
        boards(c, x, y, w, h * q, ID_BACK, 0.12 * q, 45)
        c.shade[c.sl(x - 2, x + w + 2, y - 2, y + h * q + 2)] *= 0.94
    f = 0.06 * q
    for a, b, sill, head in ((0.42, 1.32, 0.06, 2.16), (1.52, 3.36, 0.55, 2.16)):
        lo = y + max(sill - z0, 0.0) * q
        c.paint(x + a * q - f, x + b * q + f, lo - (f if sill > z0 else 0.0),
                y + (head - z0) * q + f, ID_TRIM, 0.90, 0.9, height=0.012 if fine else 0.0)
        cuts = (a, b) if b - a < 1.0 else (a, b - 0.62, b)
        for p, r in zip(cuts, cuts[1:]):
            if fine:
                _sash(c, x + p * q, x + r * q, lo, y + (head - z0) * q, f)
            else:
                c.paint(x + p * q + 0.5 * f, x + r * q - 0.5 * f, lo, y + (head - z0) * q,
                        ID_GLASS, 0.96, 0.9)
    if fine:        # least sky under the ceiling and along the floor
        sy, sx, Y, X = c.field(x - 2, x + w + 2, y - 2, y + h * q + 2)
        c.shade[sy, sx] *= 1.0 - 0.10 * np.clip((Y - y) / (h * q), 0.0, 1.0)
        c.ao[sy, sx] *= 0.72


def paint_stack_far(c):
    """A whole stack's front from the ground, its open part as deep and dark
    as the near tiers' recess."""
    x, y, w, h = STACK_FAR
    q = STACK_PPM
    c.paint(x - 3, x + w + 3, y - 3, y + h + 3, ID_TIMBER, 1.0, 1.0, height=0.0)
    a, b = x + POST_W * q, x + w - POST_W * q
    for z in FLOORS:
        c.paint(a, b, y + z * q, y + (z + RAIL) * q, ID_SLAT, 0.95, 0.95)
        c.paint(a, b, y + (z + RAIL) * q, y + (z + BACK_H) * q, ID_BACK, 0.30, 0.50)
        back_wall(c, a, y + (z + RAIL) * q, q, BACK_H - RAIL, fine=False, z0=RAIL)
        c.mul(a, b, y + (z + BACK_H - 0.30) * q, y + (z + BACK_H) * q, 0.60, ao=0.5)


# =============================================================== far tiers
def paint_far(c, side, k):
    """A whole elevation of house *k* for the last tier, z 0 .. Z_FAR."""
    x, y, w, h = FAR[side, k]
    q, pad = PPM3, 5
    c.paint(x - pad, x + w + pad, y - pad, y + h + pad, WALLS[k], FAR_SHADE, 0.96, height=0.0)
    c.paint(x - pad, x + w + pad, y - pad, y + Z_PLINTH * q, ID_PLINTH, 0.95, 0.95)
    if side == "street":
        items = [(kd, HOUSE_W / 2.0 + s, z) for kd, s, z in street_items(k)]
        entrance(c, x + (HOUSE_W - NICHE_W) / 2.0 * q, y, q, fine=False)
    elif side == "yard":        # from outside the yard runs the other way
        items = [(kd, HOUSE_W / 2.0 - s, z) for kd, s, z in yard_items(k)]
    else:
        items = [(kd, s - END_Y0, z) for kd, s, z in end_items(k)]
    for kind, s, z in items:
        wd, ht, cs, cb, ct = OPENINGS[kind]
        a, b = x + (s - wd / 2.0) * q, x + (s + wd / 2.0) * q
        z0, z1 = y + z * q, y + (z + ht) * q
        c.paint(a - cs * q, b + cs * q, z0, z1 + ct * q, ID_TRIM, 0.96, 0.95)
        c.paint(a - cs * q, b + cs * q, z0 - cb * q, z0, ID_METAL, 1.0, 0.95)
        f = SASH_W * q
        cut = b - VENT_W * q if kind in ("win_a", "win_c") else a + VENT_W * q
        for p0, p1 in ((a, cut), (cut, b)):
            c.paint(p0 + f, p1 - f, z0 + f, z1 - f, ID_GLASS, 0.94, 0.9)


def paint_solar(c):
    """One row of dark glass panels in thin frames, their cells just seen."""
    x, y, w, h = SOLAR
    q = SOLAR_PPM
    c.paint(x - 2, x + w + 2, y - 2, y + h + 2, ID_CFRAME, 0.80, 1.0, height=0.0)
    for i in range(SOLAR_N):
        a, b = x + (i * PANEL_W + 0.035) * q, x + ((i + 1) * PANEL_W - 0.035) * q
        lo, hi = y + 0.035 * q, y + h - 0.035 * q
        c.paint(a, b, lo, hi, ID_CELL, 0.94 + 0.12 * float(atlas.hash_unit(71, i)), 1.0)
        for n in range(1, 6):
            xx = a + (b - a) * n / 6.0
            c.mul(xx - 0.3, xx + 0.3, lo, hi, 1.35)
        for n in range(1, 10):
            yy = lo + (hi - lo) * n / 10.0
            c.mul(a, b, yy - 0.3, yy + 0.3, 1.35)


def paint_patches(c):
    boards(c, *TIMBER, ID_TIMBER, m(0.10), 47)
    atlas.paint_patches(c, PATCHES, {
        "reveal": (ID_TRIM, 0.84, 0.75), "sill": (ID_METAL, 0.96, 0.85),
        "blank": (ID_BLANK, 1.0, 0.5), "soffit": (ID_ROOF, 1.10, 0.80),
        "valley": (ID_ROOF, 0.84, 0.85), "canopy": (ID_ROOF, 1.04, 1.0),
        "canopy_edge": (ID_ROOF, 1.12, 1.0), "canopy_under": (ID_TIMBER, 0.90, 0.75),
        "frame": (ID_TIMBER, 1.0, 1.0), "deck": (ID_DECK, 0.92, 0.75),
        "ceiling": (ID_TIMBER, 0.86, 0.62), "vent": (ID_ROOF, 1.14, 0.95),
        "cap": (ID_ROOF, 0.96, 1.0), "hatch": (ID_ROOF, 1.24, 1.0),
        "solar": (ID_CFRAME, 0.80, 0.9), "rail": (ID_ROOF, 1.10, 1.0),
        "base": (ID_PLINTH, 1.10, 0.85), "lid": (ID_ROOF, 1.0, 1.0)})


# ================================================================== checks
def check_regions():
    rects = {k: ITEM_ORIGIN[k] + item_size_px(k) for k in OPENINGS}
    rects.update(PATCHES)
    rects.update({"far_%s_%d" % k: r for k, r in FAR.items()})
    rects.update({"niche": NICHE, "floor": FLOOR.rect, "front": FRONT, "back": BACK,
                  "solar_row": SOLAR, "stack_far": STACK_FAR, "timber": TIMBER})
    bad = atlas.region_problems(rects, ATLAS, bands_top=VERGE_Y0 + VERGE_H)
    far = {k: r for k, r in rects.items() if k.startswith("far")}
    bad += atlas.region_problems(far, ATLAS, gap=10)
    for a, b in zip(ROWS, ROWS[1:]):
        if (b[0] - a[0] + a[1]) * PPM > WALL_H + 0.5:
            bad.append("the wall row at %.2f is taller than its band" % a[0])
    if bad:
        raise ValueError("atlas layout: " + "; ".join(bad))


def weather(c):
    """Where the weather goes; scripts/weathering.py says what it looks like.
    A wall band starts again at every row, so it takes only noise."""
    w = weathering.Weather(c, clean=(ID_GLASS,), steel=(ID_ROOF, ID_METAL))
    w.grime()
    w.fade(WALLS, amount=0.09, base=0.03)
    w.fade((ID_TIMBER, ID_TRIM, ID_SASH, ID_SLAT, ID_BACK), amount=0.08)
    w.wash(WALLS, amount=0.016)
    w.plinth(0, ATLAS, PLINTH_Y0, PLINTH_Y0 + PLINTH_H, (ID_PLINTH,))
    w.roof(0, ATLAS, ROOF_Y0, ROOF_H, 8.6, (ID_ROOF,))
    g0 = FASC_Y0 + FASC_H - 1 - GUTTER_PX
    w.runs(0, ATLAS, FASC_Y0 - 2, g0, (ID_ROOF,), 0.14, fall=6.0, lo=0.4, hi=1.6)
    x, y, rw, rh = FRONT
    w.runs(x - 2, x + rw + 2, y - 2, y + m(BEAM), (ID_TIMBER,), 0.16, fall=9.0)
    w.runs(x, x + rw, y + m(BEAM), y + rh, (ID_SLAT,), 0.12, fall=22.0, lo=0.5, hi=1.9)
    x, y, rw, rh = NICHE
    a = x + m((NICHE_W - LEAF_W) / 2.0)
    w.door(a, a + m(LEAF_W), y, y + m(LEAF_H), (ID_DOOR,),
           handle=(a + m(LEAF_W - 0.10), y + m(1.05)))
    w.splash(x - 2, x + rw + 2, y, y + rh, (ID_TIMBER, ID_SASH), amount=0.14)
    for kind, (_wd, h, _cs, cb, _ct) in OPENINGS.items():
        x0, yb = ITEM_ORIGIN[kind]
        rw, rh = item_size_px(kind)
        w.window(x0, yb, rw, rh, yb + m(cb), yb + m(cb + h), m(0.06), (ID_TRIM, ID_METAL),
                 (ID_SASH,))
    DF.weather(w, FLOOR, ID_FLOOR)
    return w


# ================================================================ resolving
def paint(ss=atlas.SS):
    """Paint once: ids, shade, AO and height. Colour comes later, per variant."""
    check_regions()
    c = atlas.Canvas(ATLAS, ss, PPM)
    for fn in (paint_plinth, paint_walls, paint_roof, paint_fascia, paint_verge):
        fn(c)
    c.check_bands(BAND_IDS)
    for side, k in FAR:
        paint_far(c, side, k)
    for kind in OPENINGS:
        paint_window(c, kind)
    entrance(c, *NICHE[:2], PPM)
    paint_front(c)
    back_wall(c, *BACK[:2], BACK_PPM, BACK_H)
    paint_stack_far(c)
    paint_solar(c)
    DF.paint(c, FLOOR, ID_FLOOR)
    paint_patches(c)

    c.shade *= 1.0 + 0.016 * atlas.noise(c, 3, 40.0) + 0.010 * atlas.noise(c, 4, 8.0)
    pores = atlas.noise(c, 9, 0.8)
    mineral = c.mid == ID_PLINTH
    c.shade[mineral] *= 1.0 + 0.025 * pores[mineral]
    DF.grain(c, ID_FLOOR, pores)
    weather(c)
    c.pad()
    return c


def lut(variant):
    pal = VARIANTS[variant]
    t = np.zeros((256, 3), np.float32)
    for i, col in FIXED.items():
        t[i] = col
    for mid, col in zip(WALLS, pal["walls"]):
        t[mid] = col
    t[ID_TRIM] = t[ID_SASH] = pal["trim"]
    t[ID_TIMBER], t[ID_SLAT] = pal["timber"], pal["slat"]
    t[ID_ROOF], t[ID_DOOR] = pal["roof"], pal["door"]
    return t


STACK_SEEN = 0.50               # how much of a balcony's lit back wall shows past its front


def level_far(rgb):
    """Bring each far region's lit panes to the light the near tiers' own
    windows give the same wall, so the last switch keeps the night's level."""
    lin = atlas.srgb_to_linear(np.asarray(rgb, np.float32))

    def cut(x, y, w, h):
        return (slice(int(y), int(np.ceil(y + h))), slice(int(x), int(np.ceil(x + w))))

    def light(rect, ppm):
        return float(lin[cut(*rect)].sum()) / ppm ** 2
    lit = {k: light(ITEM_ORIGIN[k] + item_size_px(k), PPM) for k in OPENINGS}
    want = {}
    for side, k in FAR:
        items = {"street": street_items, "yard": yard_items, "end": end_items}[side](k)
        near = sum(lit[i[0]] for i in items)
        want[side, k] = near + (light(NICHE, PPM) if side == "street" else 0.0)
    back = light(BACK, BACK_PPM)
    todo = [(FAR[key], PPM3, v) for key, v in want.items()]
    todo.append((STACK_FAR, STACK_PPM, len(FLOORS) * STACK_SEEN * back))
    for rect, ppm, near in todo:
        at = cut(*rect)
        lin[at] = np.minimum(lin[at] * near / light(rect, ppm), 1.0)
    return atlas.linear_to_srgb(lin)


def export(out_dir, ss=atlas.SS):
    os.makedirs(out_dir, exist_ok=True)
    c = paint(ss)
    cav = atlas.cavity(c, radius_px=1.5, depth_m=0.012)
    c.weather.dust(cav, (ID_PLINTH, ID_ROOF, ID_SLAT), 0.10)
    rough = 0.04 * atlas.noise(c, 13, 20.0)
    path = os.path.join(out_dir, ASSET)
    written = [
        atlas.save(atlas.orm(c, SURFACE, rough, 0.5 * cav), path + "_orm.png"),
        atlas.save(atlas.normal_map(c, flat_ids=(ID_GLASS, ID_CELL)), path + "_normal.png"),
        atlas.save(level_far(glazing.night_rooms(atlas.coverage(c, ID_GLASS) > 0,
                                                 atlas.emission(c, ID_GLASS))),
                   path + "_emission.png")]
    glass = atlas.coverage(c, ID_GLASS) >= 0.5
    for v in VARIANTS:
        rgb = glazing.rooms(glass, atlas.albedo(c, lut(v), grime=0.25 * cav))
        written.append(atlas.save(rgb, "%s_albedo_%s.png" % (path, v)))
    return written


if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    if len(sys.argv) > 1 and sys.argv[1] == "export":
        for p in export(os.path.join(here, "export")):
            print(p)
    else:
        print(__doc__)
