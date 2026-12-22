# SPDX-License-Identifier: GPL-3.0-or-later

"""Albedo, ORM, normal and emission atlas for lamellitalo_pulpettiportaat,
and the layout build.py maps into.

build.py imports the levels, openings, positions and region rects from here,
so the pixel layout and the UVs cannot drift apart. Importing this module only
defines those constants; the painting runs when paint() is called and is
rasterised by scripts/atlas.py (numpy and scipy; Pillow to save).

    python3 facade_atlas.py export      # writes every map into ./export

A trim sheet, rows from the bottom:

    y    3 ..   35   PLINTH  cast concrete, z 0 .. 0.50
    y   48 ..  248   BRICK   facing brick, periodic in V every 40 courses
    y  272 ..  480   RENDER  smooth white render, periodic in V every 3.25 m
    y  506 ..  596   ROOF    standing seam sheet, V compressed down the slope
    y  604 ..  622   FASCIA  the yard eave's edge with its gutter
    y  632 ..  650   VERGE   every other roof edge, U along it
    y  660 .. 1022   unique  balcony storey, far-tier bays, openings, patches

Every band spans the full width and tiles in U. The levels at which build.py
cuts the walls are the bands' own periods, so brick and render run on unbroken
over the cuts.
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

ASSET = "lamellitalo_pulpettiportaat"
ATLAS = 1024
PPM = 64.0

# ------------------------------------------------------------ levels, metres
Z_PLINTH = 0.50                 # the concrete base's top
FLOORS = (0.60, 3.60, 6.60)     # the three residential storeys
BRICK_P = 40 * brickwork.COURSE                 # the brick band's period
Z_LINE = round(Z_PLINTH + 78 * brickwork.COURSE, 3)     # 6.594: brick ends, render begins
Z_TOWER = Z_PLINTH + 32 * brickwork.COURSE      # 3.000: the same on the stair towers
RENDER_P = 3.25                 # the render band's period

# ------------------------------------------------------------------ openings
# kind -> (width, height, casing side, sill, casing top), metres
_PAIR = (1.30, 1.40, 0.06, 0.09, 0.06)
OPENINGS = {
    "entrance": (1.70, 2.40, 0.08, 0.0, 0.08),
    "pair_a": _PAIR, "pair_b": _PAIR, "pair_c": _PAIR, "pair_d": _PAIR,
    "slot": (0.80, 0.45, 0.06, 0.07, 0.06),
    "stair": (1.20, 1.50, 0.06, 0.09, 0.06),
}
REVEAL_DEPTH = {"entrance": 0.30}
REVEAL_DEFAULT = 0.13
VENT_W = 0.48                   # a pair's narrow casement
STAIR_VENT = 0.42               # the stair windows' low light
LEAF_W, LEAF_H = 1.00, 2.10     # the street door's leaf, on the stair's axis;
LEAF_IN = 0.05                  # its hinge side in from the opening's, the
                                # side light beyond it, a transom over both
DOOR_OFF = LEAF_W / 2.0 + LEAF_IN - OPENINGS["entrance"][0] / 2.0   # leaf from the
                                # opening's centre: -0.30

# --------------------------------------------------------------- the layout
# One bay is one stair with its two flats a storey, the stair on its middle.
BAY_W = 13.20
TOWER_W = 3.60
SILL, SLOT_SILL = 0.90, 1.85    # over the floor; the slots' heads match the windows'
# (kind, metres from the stair's axis, + to the viewer's right)
STREET_ROW = (("pair", -5.55), ("slot", -4.15), ("pair", -2.75),
              ("slot", 2.45), ("pair", 3.80), ("pair", 5.55))
STAIR_SILLS = (3.62, 6.62, 9.62)
YARD_X = 1.05                   # the yard's windows, from the axis
BALC_X, BALC_W = 4.20, 3.60     # the balcony stacks, from the axis
BALC_D = 1.52                   # their slabs' depth from the wall
BALC_DROP, BALC_SLAB, BALC_RAIL = 0.02, 0.18, 1.00    # slab top under the floor;
                                # its thickness; the parapet's top over the floor
STOREY = 3.0
Z_BALC_TOP = 9.29               # the top balcony's glazing ends under its roof
D_WALL = 10.20                  # the gables, y -5.00 .. 5.20
# the far tiers' wall over a lower roof: flashing and render, plain in U
STEP_PPM, STEP_Z = 28.0, (-0.20, 1.50)          # metres over the lower sheet
FLASH = 0.15                    # the flashing's height over it
STEP = (760.0, 801.0, 8.0, (STEP_Z[1] - STEP_Z[0]) * STEP_PPM)


def pick(*key):
    """Which of the four painted window pairs goes where."""
    return "pair_" + "abcd"[int(atlas.hash_int(41, *key)) % 4]


# --------------------------------------------------------------- atlas bands
PLINTH_Y0, PLINTH_H = 3.0, Z_PLINTH * PPM
BRICK_Y0, BRICK_H, BRICK_PAD = 48, 200, 10
REN_Y0, REN_H, REN_PAD, REN_TOP = 272, 208, 12, 20      # REN_TOP: its upper gutter
ROOF_Y0, ROOF_H = 506.0, 90.0
FASC_Y0, FASC_H = 604.0, 18.0
GUTTER_PX = 8.0
PIPE_STRIP = (FASC_Y0 + FASC_H - 1 - GUTTER_PX / 2.0 - 2.5,
              FASC_Y0 + FASC_H - 1 - GUTTER_PX / 2.0 + 2.5)
VERGE_Y0, VERGE_H = 632.0, 18.0
UNI, UNI2 = 660.0, 862.0

BALC_FRONTS = {"a": (4.0, UNI, BALC_W * PPM, STOREY * PPM),
               "b": (243.0, UNI, BALC_W * PPM, STOREY * PPM)}
BALC_SIDE = (482.0, UNI, BALC_D * PPM, STOREY * PPM)
# the far tiers' painted elevations, from the ground
PPM3 = 12.0
FAR = {"street": (588.0, UNI, BAY_W * PPM3, 13.0 * PPM3),
       "yard": (755.0, UNI, BAY_W * PPM3, 11.2 * PPM3),
       "gable": (132.0, UNI2, D_WALL * PPM3, 12.2 * PPM3)}
STACK_PPM = 16.0                # a whole balcony stack, front and then side,
Z_STACK = 9.41                  # up to its roof's top edge
STACK_FAR = (922.0, UNI, (BALC_W + BALC_D) * STACK_PPM, Z_STACK * STACK_PPM)
# LOD2's street windows: one flank's row of a storey, wall and all, as one strip
STRIP_PPM = 24.0
FLANK_W = (BAY_W - TOWER_W) / 2.0
STRIP_Z = (0.78, 2.40)          # from the floor
STRIPS = {(side, wall): (770.0 + 126.0 * i, 933.0 + 47.0 * j, FLANK_W * STRIP_PPM,
                         (STRIP_Z[1] - STRIP_Z[0]) * STRIP_PPM)
          for i, side in enumerate(("left", "right")) for j, wall in enumerate(("brick", "render"))}

ITEM_ORIGIN = {
    "entrance": (4.0, UNI2),
    "pair_a": (264.0, UNI2), "pair_b": (366.0, UNI2),
    "pair_c": (468.0, UNI2), "pair_d": (570.0, UNI2),
    "stair": (672.0, UNI2), "slot": (768.0, UNI2),
}
FLOOR = DF.Floor(768.0, 904.0, OPENINGS["entrance"][0], REVEAL_DEPTH["entrance"],
                 tread=LEAF_IN + LEAF_W / 2.0)
PATCHES = {name: (898.0 + 18.0 * (i % 7), 868.0 + 18.0 * (i // 7), 8.0, 8.0)
           for i, name in enumerate((
               "reveal", "sill", "blank", "soffit", "slab", "under", "flash",
               "canopy", "canopy_edge", "canopy_under", "post", "hatch", "vent", "cap"))}


def item_size_px(kind):
    w, h, cs, cb, ct = OPENINGS[kind]
    return (w + 2.0 * cs) * PPM, (h + cb + ct) * PPM


# -------------------------------------------------------------- material ids
ID_BLANK, ID_PLINTH, ID_BRICK, ID_BRICK2, ID_MORTAR, ID_RENDER = 0, 1, 2, 3, 4, 5
ID_ROOF, ID_TRIM, ID_SASH, ID_GLASS, ID_DOOR, ID_METAL = 6, 7, 8, 9, 10, 11
ID_CONC, ID_PANEL, ID_BGLASS, ID_HANDLE, ID_FLOOR, ID_FARBRICK = 12, 13, 14, 15, 16, 17
ID_GAP = 18
SURFACE = {
    ID_BLANK: (0.95, 0.0), ID_PLINTH: (0.90, 0.0), ID_BRICK: (0.86, 0.0),
    ID_BRICK2: (0.84, 0.0), ID_MORTAR: (0.94, 0.0), ID_RENDER: (0.90, 0.0),
    ID_ROOF: (0.46, 0.0), ID_TRIM: (0.55, 0.0), ID_SASH: (0.42, 0.0),
    ID_GLASS: (0.08, 0.0), ID_DOOR: (0.42, 0.0), ID_METAL: (0.44, 0.0),
    ID_CONC: (0.86, 0.0), ID_PANEL: (0.50, 0.0), ID_BGLASS: (0.20, 0.0),
    ID_HANDLE: (0.32, 0.80), ID_FLOOR: DF.SURFACE, ID_FARBRICK: (0.88, 0.0),
    ID_GAP: (0.95, 0.0),
}

# ------------------------------------------------------------------ palettes
GREY_SHEET = (104, 107, 109)
VARIANTS = {
    # brick, its darker sixth, mortar, render, roof sheet, street door
    "red_brown_white": {"brick": (143, 83, 63), "dark": (116, 68, 53),
                        "mortar": (178, 168, 154), "render": (216, 213, 204),
                        "roof": GREY_SHEET, "door": (92, 112, 126)},
    "yellow_brick_white": {"brick": (196, 166, 116), "dark": (176, 142, 94),
                           "mortar": (190, 182, 166), "render": (218, 214, 203),
                           "roof": (122, 82, 70), "door": (120, 84, 60)},
    "red_brick_grey": {"brick": (142, 70, 56), "dark": (116, 58, 50),
                       "mortar": (164, 158, 148), "render": (176, 177, 173),
                       "roof": (92, 95, 98), "door": (156, 158, 154)},
    "brown_brick_cream": {"brick": (116, 84, 68), "dark": (94, 70, 58),
                          "mortar": (156, 146, 132), "render": (220, 206, 176),
                          "roof": (110, 100, 92), "door": (88, 108, 94)},
}
DEFAULT_VARIANT = "red_brown_white"
FIXED = {
    ID_GLASS: glazing.BASE, ID_PLINTH: (146, 144, 138), ID_TRIM: (214, 212, 204),
    ID_SASH: (222, 220, 212), ID_METAL: (196, 197, 194), ID_CONC: (178, 175, 167),
    ID_PANEL: (212, 210, 202), ID_BGLASS: (112, 121, 121), ID_HANDLE: (150, 150, 146),
    ID_BLANK: (60, 60, 60), ID_FLOOR: DF.COLOUR, ID_GAP: (100, 98, 94),
}
BAND_IDS = {
    "PLINTH": ((0, 37), {ID_PLINTH}),
    "BRICK": ((38, 258), {ID_BRICK, ID_BRICK2, ID_MORTAR}),
    "RENDER": ((260, 500), {ID_RENDER}),
    "ROOF": ((503, 599), {ID_ROOF}),
    "FASCIA": ((602, 624), {ID_TRIM}),
    "VERGE": ((630, 652), {ID_TRIM, ID_ROOF}),
}

# --------------------------------------------------------------- relief, metres
CASING_H, SILL_H, SASH_H = 0.008, 0.035, 0.014
SASH_W = 0.055                  # a sash's frame, seen from outside
GUTTER_R = 0.060
SEAM_H = 0.025                  # the roof sheet's standing seams, 0.5 m apart
SLAT = 0.125                    # the balcony panels' boards


def m(v):
    """Metres -> pixels."""
    return v * PPM


# =================================================================== bands
def paint_plinth(c):
    """Smooth cast concrete, a panel joint every 3.2 m."""
    y0, h = PLINTH_Y0, PLINTH_H
    c.paint(0, ATLAS, y0 - 3, y0 + h + 2, ID_PLINTH, 1.0, 1.0, height=0.0)
    for x in range(5):
        xx = x * 204.8 + 40.0
        c.paint(xx, xx + 1.0, y0 - 3, y0 + h + 2, ID_PLINTH, 0.80, 0.85, height=-0.008)
    # the brick stands a little over it
    c.mul(0, ATLAS, y0 + h - 2, y0 + h + 2, 0.82, ao=0.80)


def paint_brick(c):
    """The catalog's stretcher bond, its tone repeating every 40 courses, one
    pad of whole courses below and above for close_band()."""
    brickwork.paint(c, 0, ATLAS, BRICK_Y0 - BRICK_PAD, BRICK_Y0 + BRICK_H + BRICK_PAD,
                    (ID_BRICK, ID_BRICK2, ID_MORTAR), tone_courses=40, seed=23,
                    y_ref=BRICK_Y0 - 40 * 5, tone=(0.88, 0.24))


def paint_render(c):
    """Smooth painted render: a fine float texture and soft clouds."""
    a, b = REN_Y0 - REN_PAD, REN_Y0 + REN_H + REN_TOP
    c.paint(0, ATLAS, a, b, ID_RENDER, 1.0, 1.0)
    sy, sx = c.sl(0, ATLAS, a, b)
    grain = 0.7 * atlas.noise(c, 21, 0.6)[sy, sx] + 0.4 * atlas.noise(c, 22, 1.6)[sy, sx]
    c.height[sy, sx] = 0.0009 * grain
    c.shade[sy, sx] = 1.0 + 0.010 * grain
    c.shade[sy, sx] *= 1.0 + 0.018 * atlas.noise(c, 24, 24.0)[sy, sx]


def close_band(c, y0, h, pad, top):
    """Make a band periodic: its last *pad* rows fade into the rows below its
    first, in shade, AO, height and weather; then its gutters."""
    s = c.ss
    n, lo, hi = pad * s, y0 * s, (y0 + h) * s
    w = atlas.smoothstep(0.0, 1.0, (np.arange(n) + 0.5) / n)[:, None].astype(np.float32)
    fields = tuple(c.weather.f.values())
    for a in (c.shade, c.ao, c.height) + fields:
        a[hi - n:hi] = a[hi - n:hi] * (1.0 - w) + a[lo - n:lo] * w
    for a in (c.mid, c.shade, c.ao, c.height) + fields:
        a[lo - n:lo] = a[hi - n:hi]
        a[hi:hi + top * s] = a[lo:lo + top * s]


def paint_roof(c):
    """Standing seam sheet: a seam every 0.5 m down the slope. V is
    compressed, so nothing else crosses it."""
    y0, h = ROOF_Y0, ROOF_H
    sy, sx, Y, X = c.field(0, ATLAS, y0 - 3, y0 + h + 3)
    dx = (X - 16.0) % 32.0
    dx = np.minimum(dx, 32.0 - dx)
    tray = np.floor((X - 16.0) / 32.0).astype(np.int64) % 32
    foot = (dx >= 1.1) & (dx < 2.3)
    c.mid[sy, sx] = ID_ROOF
    c.shade[sy, sx] = (1.0 + 0.07 * (atlas.hash_unit(5, tray) - 0.5)) * np.where(foot, 0.86, 1.0)
    c.height[sy, sx] = SEAM_H * np.clip((1.6 - dx) / 0.8, 0.0, 1.0)
    c.ao[sy, sx] = np.where(foot, 0.85, 1.0)


def paint_fascia(c):
    """The yard eave: a white board and a white half-round gutter over it."""
    y0, top = FASC_Y0, FASC_Y0 + FASC_H
    c.paint(0, ATLAS, y0 - 2, top + 2, ID_TRIM, 0.97, 1.0, height=0.0)
    c.paint(0, ATLAS, y0 - 2, y0 + 1, ID_TRIM, 0.86, 0.85)
    g0 = top - 1 - GUTTER_PX
    sy, sx, Y, X = c.field(0, ATLAS, g0, top - 1)
    u = 2.0 * (Y - g0) / GUTTER_PX - 1.0
    hang = (X % 64.0) < 2.0
    c.height[sy, sx] = GUTTER_R * np.sqrt(np.clip(1.0 - u * u, 0.0, 1.0))
    c.shade[sy, sx] = np.where(hang, 0.84, 1.0)
    c.mul(0, ATLAS, g0 - 2, g0 + 1, 0.80, ao=0.8)
    c.paint(0, ATLAS, top - 1, top + 2, ID_TRIM, 0.82, 1.0, height=0.0)


def paint_verge(c):
    """A white edge board under the roof sheet's own folded edge."""
    y0, h = VERGE_Y0, VERGE_H
    c.paint(0, ATLAS, y0 - 2, y0 + 9.0, ID_TRIM, 0.96, 1.0, height=0.0)
    c.paint(0, ATLAS, y0 - 2, y0 + 1, ID_TRIM, 0.86, 0.85)
    c.paint(0, ATLAS, y0 + 9.0, y0 + h + 2, ID_ROOF, 0.92, 1.0, height=0.022)
    c.mul(0, ATLAS, y0 + 7.6, y0 + 9.0, 0.76, ao=0.78)


# ================================================================ openings
def _sash(c, x0, x1, y0, y1, f, shade=1.0):
    """One light: a frame *f* px wide round a pane."""
    c.paint(x0, x1, y0, y1, ID_SASH, 1.0, 1.0)
    c.bevel(x0, x1, y0, y1, SASH_H, 1.0)
    c.paint(x0 + f, x1 - f, y0 + f, y1 - f, ID_GLASS, shade, 0.9, height=0.0)
    c.mul(x0 + f, x1 - f, y1 - f - 1, y1 - f, 0.82, ao=0.8)


def _entrance(c, x0, y0, q, fine=True):
    """The street door at *q* px a metre, its opening's lower-left at (x0, y0):
    white frames, a painted leaf with one tall pane, a side light on the
    viewer's right and a transom light over the leaf."""
    w, h = OPENINGS["entrance"][:2]
    f = 0.055 * q
    x1, y1 = x0 + w * q, y0 + h * q
    lx0, lx1, head = x0 + LEAF_IN * q, x0 + (LEAF_IN + LEAF_W) * q, y0 + LEAF_H * q
    c.paint(x0, x1, y0, y1, ID_SASH, 0.98, 0.95, height=0.0)

    def pane(a, b, z0, z1):
        c.paint(a, b, z0, z1, ID_GLASS, 0.96, 0.9, height=0.0)
        if fine:
            c.mul(a, b, z1 - 1, z1, 0.82, ao=0.8)
    pane(lx1 + f, x1 - f, y0 + 0.12 * q, y1 - f)
    pane(lx0 + 0.3 * f, lx1 - 0.3 * f, head + f, y1 - f)
    c.paint(lx0, lx1, y0, head, ID_DOOR, 1.0, 1.0, height=0.0)
    if fine:
        c.bevel(lx0, lx1, y0 + 1, head, 0.018, 1.0)
        for a, b in ((lx0 - 0.5, lx0 + 0.3), (lx1 - 0.3, lx1 + 0.5)):
            c.mul(a, b, y0, head, 0.60, ao=0.7)
        c.mul(lx0, lx1, head - 0.4, head + 0.5, 0.64, ao=0.7)
        # a cross rail in the side light at the leaf's head
        c.paint(lx1 + f, x1 - f, head, head + 0.8 * f, ID_SASH, 0.98, 1.0, height=0.012)
    pane(lx0 + 0.16 * q, lx1 - 0.16 * q, y0 + 0.40 * q, head - 0.16 * q)
    if fine:
        c.paint(lx0 + 2, lx1 - 2, y0 + 2, y0 + 0.22 * q, ID_HANDLE, 0.92, 0.95, height=0.020)
        c.paint(lx1 - 0.11 * q, lx1 - 0.07 * q, y0 + 0.88 * q, y0 + 1.28 * q, ID_HANDLE,
                1.0, 1.0, height=0.045)
        c.paint(x0, x1, y0, y0 + 1.5, ID_METAL, 0.66, 0.7, height=0.0)


def paint_opening(c, kind):
    """One opening's region: white casing, sheet sill, and what closes it."""
    x0, y0 = ITEM_ORIGIN[kind]
    w, h, cs, cb, ct = OPENINGS[kind]
    rw, rh = item_size_px(kind)
    ox0, ox1 = x0 + m(cs), x0 + m(cs + w)
    oy0, oy1 = y0 + m(cb), y0 + m(cb + h)
    top = y0 + rh
    c.paint(x0 - 2, x0 + rw + 2, y0 - 2, top + 2, ID_TRIM, 1.0, 1.0, height=0.0)
    c.bevel(x0, x0 + rw, y0, top, CASING_H, 0.8)
    c.mul(ox0, ox1, oy1, oy1 + 1, 0.86, ao=0.80)
    if cb > 0:
        c.paint(x0 - 2, x0 + rw + 2, y0 - 2, oy0, ID_METAL, 1.04, 1.0)
        c.bevel(x0, x0 + rw, y0, oy0, SILL_H, 1.0)
        c.paint(x0 - 2, x0 + rw + 2, y0 - 2, y0 + 1, ID_METAL, 0.74, 0.8)
    f = m(SASH_W)
    if kind == "entrance":
        _entrance(c, ox0, oy0, PPM)
    elif kind == "slot":
        _sash(c, ox0, ox1, oy0, oy1, m(0.05))
    elif kind == "stair":
        _sash(c, ox0, ox1, oy0, oy0 + m(STAIR_VENT), f)
        _sash(c, ox0, ox1, oy0 + m(STAIR_VENT), oy1, f)
    else:
        cut = ox1 - m(VENT_W) if kind in ("pair_a", "pair_c") else ox0 + m(VENT_W)
        _sash(c, ox0, cut, oy0, oy1, f)
        _sash(c, cut, ox1, oy0, oy1, f)


# ================================================================ balconies
def _balcony(c, x, y, w, q, layout, seed, zs, fine=True, bleed=2):
    """One storey of a balcony stack, *w* metres wide, at *q* px a metre: the
    slab's edge, a boarded white panel with its rail, and glazing in white
    frames, opaque. *layout* is the glazing's lights, (width share, bars
    across); *zs* the rows of slab top, rail and glazing top, metres."""
    slab, rail, top = zs
    X1 = x + w * q
    c.paint(x - bleed, X1 + bleed, y - (bleed if fine else 0), y + slab * q, ID_CONC, 1.06, 1.0,
            height=0.0)
    c.paint(x - bleed, X1 + bleed, y + slab * q, y + rail * q, ID_PANEL, 1.0, 1.0, height=0.0)
    c.mul(x - bleed, X1 + bleed, y + slab * q, y + (slab + (0.04 if fine else 0.07)) * q, 0.62,
          ao=0.7)
    if fine:
        n = int(round((rail - slab) / SLAT))
        for k in range(1, n):
            z = y + (slab + k * SLAT) * q
            c.mul(x - bleed, X1 + bleed, z - 0.7, z + 0.3, 0.84, ao=0.85)
            c.lift(x - bleed, X1 + bleed, z - 0.7, z + 0.3, -0.006)
    c.paint(x - bleed, X1 + bleed, y + rail * q, y + top * q + (bleed if fine else 0), ID_SASH,
            1.0, 1.0, height=0.010)
    c.paint(x - bleed, X1 + bleed, y + (rail - 0.05) * q, y + rail * q, ID_SASH, 0.98, 1.0,
            height=0.025)
    c.mul(x - bleed, X1 + bleed, y + (rail - 0.07) * q, y + (rail - 0.05) * q, 0.80, ao=0.85)
    post, bar = 0.10, 0.045 if fine else 0.05
    x0, z0, z1 = x + post * q, y + (rail + 0.05) * q, y + (top - 0.07) * q
    span = (w - 2.0 * post) * q
    a = x0
    for i, (share, rows) in enumerate(layout):
        b = a + share * span
        for r in range(rows):
            p0 = z0 + (z1 - z0) * r / rows + (bar * q / 2.0 if r else 0.0)
            p1 = z0 + (z1 - z0) * (r + 1) / rows - (bar * q / 2.0 if r < rows - 1 else 0.0)
            l0 = a + (bar * q / 2.0 if i else 0.0)
            l1 = b - (bar * q / 2.0 if i < len(layout) - 1 else 0.0)
            tone = 0.90 + 0.22 * float(atlas.hash_unit(seed, i, r))
            c.paint(l0, l1, p0, p1, ID_BGLASS, tone, 0.95, height=0.0)
            if fine:
                c.mul(l0, l1, p1 - 1.2, p1, 0.80, ao=0.8)
        a = b


LIGHTS = {"a": ((0.34, 1),) + ((0.11, 3),) * 6, "b": ((0.11, 3),) * 6 + ((0.34, 1),),
          "side": ((0.5, 3), (0.5, 3))}
ROWS = (BALC_SLAB, BALC_SLAB + BALC_DROP + BALC_RAIL, STOREY)


def paint_balconies(c):
    for k, (x, y, _w, _h) in BALC_FRONTS.items():
        _balcony(c, x, y, BALC_W, PPM, LIGHTS[k], 51 + ord(k), ROWS)
    x, y, _w, _h = BALC_SIDE
    _balcony(c, x, y, BALC_D, PPM, LIGHTS["side"], 57, ROWS)
    # the whole stack for the last tier: the gap under it, then three storeys
    x, y, w, h = STACK_FAR
    q = STACK_PPM
    base = (FLOORS[0] - BALC_DROP - BALC_SLAB) * q
    c.paint(x - 2, x + w + 2, y - 2, y + base, ID_GAP, 1.0, 0.6, height=0.0)
    for px in (0.10, BALC_W - 0.24):
        c.paint(x + px * q, x + (px + 0.14) * q, y - 2, y + base, ID_TRIM, 0.90, 0.9)
    for n, z in enumerate(FLOORS):
        yb = y + (z - BALC_DROP - BALC_SLAB) * q
        top = STOREY if n < 2 else Z_BALC_TOP - (z - BALC_DROP - BALC_SLAB)
        zs = (ROWS[0], ROWS[1], top)
        _balcony(c, x, yb, BALC_W, q, LIGHTS["ab"[n % 2]], 60 + n, zs, fine=False)
        _balcony(c, x + BALC_W * q, yb, BALC_D, q, LIGHTS["side"], 70 + n, zs, fine=False,
                 bleed=0)
    c.paint(x - 2, x + w + 2, y + Z_BALC_TOP * q, y + h + 2, ID_METAL, 1.04, 1.0)


# =============================================================== far tiers
def street_items(k):
    """Bay *k*'s street windows, (kind, metres from the axis, sill)."""
    out = [("stair", 0.0, z) for z in STAIR_SILLS]
    out.append(("entrance", -DOOR_OFF, 0.0))
    for f, z in enumerate(FLOORS):
        for i, (kind, x) in enumerate(STREET_ROW):
            out.append(("slot", x, z + SLOT_SILL) if kind == "slot"
                       else (pick(1, k, f, i), x, z + SILL))
    return out


def yard_items(k):
    """Bay *k*'s yard windows; x still counts to the street viewer's right."""
    return [(pick(2, k, f, i), x, z + SILL) for f, z in enumerate(FLOORS)
            for i, x in enumerate((-YARD_X, YARD_X))]


def gable_items(k):
    return [(pick(3, k, f), D_WALL / 2.0, z + SILL) for f, z in enumerate(FLOORS)]


def paint_far(c, side):
    """A whole elevation for the last tier, at PPM3."""
    x, y, w, h = FAR[side]
    q = PPM3
    c.paint(x - 2, x + w + 2, y - 2, y + h + 2, ID_RENDER, 1.012, 0.97, height=0.0)
    c.paint(x - 2, x + w + 2, y - 2, y + Z_LINE * q, ID_FARBRICK, 0.99, 0.95)
    c.paint(x - 2, x + w + 2, y - 2, y + Z_PLINTH * q, ID_PLINTH, 0.95, 0.95)
    if side == "street":
        a, b = x + (BAY_W - TOWER_W) / 2.0 * q, x + (BAY_W + TOWER_W) / 2.0 * q
        c.paint(a, b, y + Z_TOWER * q, y + h + 2, ID_RENDER, 1.012, 0.97)
        items = [(kd, BAY_W / 2.0 + s, z) for kd, s, z in street_items(1)]
    elif side == "yard":
        # from outside the yard runs the other way: left to right is -X
        items = [(kd, BAY_W / 2.0 - s, z) for kd, s, z in yard_items(1)]
        for s in (0.30, BAY_W / 2.0, BAY_W - 0.30):
            c.paint(x + (s - 0.05) * q, x + (s + 0.05) * q, y + 0.2 * q, y + h + 2, ID_TRIM,
                    0.92, 0.9)
    else:
        items = gable_items(0)
    paint_small(c, x, y, q, items)


def paint_strips(c):
    """A flank's windows of one storey for LOD2, on brick and on render."""
    q = STRIP_PPM
    for (side, wall), (x, y, w, h) in STRIPS.items():
        if wall == "render":
            c.paint(x - 3, x + w + 3, y - 3, y + h + 3, ID_RENDER, 1.003, 0.98, height=0.0)
        else:
            c.paint(x - 3, x + w + 3, y - 3, y + h + 3, ID_BRICK, 1.0, 1.0, height=0.0)
            sy, sx, Y, X = c.field(x - 3, x + w + 3, y - 3, y + h + 3)
            r, b, bed, perp = brickwork.bond(Y, X - x + 64.0, y - 40.0, brickwork.COURSE * q,
                                             brickwork.BRICK_L * q, 4096, joint=q / PPM)
            joint = bed | perp
            dark = atlas.hash_unit(b, r, 35) < 0.17
            c.mid[sy, sx] = np.where(joint, ID_MORTAR, np.where(dark, ID_BRICK2, ID_BRICK))
            c.shade[sy, sx] = np.where(joint, 0.94, 0.88 + 0.24 * atlas.hash_unit(b, r, 23))
            c.ao[sy, sx] = np.where(joint, 0.80, 1.0)
        # metres from the flank's left edge, and from the strip's foot
        s0 = -BAY_W / 2.0 if side == "left" else TOWER_W / 2.0
        items = [("slot", s - s0, SLOT_SILL - STRIP_Z[0]) if kd == "slot"
                 else ("pair_" + ("ab" if wall == "brick" else "dc")[n % 2], s - s0,
                       SILL - STRIP_Z[0])
                 for n, (kd, s) in enumerate(STREET_ROW) if 0.0 < s - s0 < FLANK_W]
        paint_small(c, x, y, q, items)


def paint_small(c, x, y, q, items):
    """Openings (kind, s, sill) of an elevation painted at *q* px a metre."""
    for kind, s, z in items:
        wd, ht, cs, cb, ct = OPENINGS[kind]
        a, b = x + (s - wd / 2.0) * q, x + (s + wd / 2.0) * q
        z0, z1 = y + z * q, y + (z + ht) * q
        c.paint(a - cs * q, b + cs * q, z0 - cb * q, z1 + ct * q, ID_TRIM, 0.96, 0.95)
        if kind == "entrance":
            _entrance(c, a, z0, q, fine=False)
            continue
        f = SASH_W * q
        if kind == "slot":
            panes = [(a + f, b - f)]
        elif kind == "stair":
            zm = z0 + STAIR_VENT * q
            c.paint(a + f, b - f, z0 + f, zm - f, ID_GLASS, 0.96, 0.9)
            z0, panes = zm, [(a + f, b - f)]
        else:
            cut = b - VENT_W * q if kind in ("pair_a", "pair_c") else a + VENT_W * q
            panes = [(a + f, cut - f), (cut + f, b - f)]
        for p0, p1 in panes:
            c.paint(p0, p1, z0 + f, z1 - f, ID_GLASS, 0.96, 0.9)


def paint_step(c):
    x, y, w, h = STEP
    z = y + (FLASH - STEP_Z[0]) * STEP_PPM
    c.paint(x - 3, x + w + 3, y - 2, z, ID_ROOF, 0.96, 0.85, height=0.0)
    c.paint(x - 3, x + w + 3, z, y + h + 2, ID_RENDER, 1.012, 0.97, height=0.0)


def paint_patches(c):
    atlas.paint_patches(c, PATCHES, {
        "reveal": (ID_TRIM, 0.88, 0.75), "sill": (ID_METAL, 0.96, 0.85),
        "blank": (ID_BLANK, 1.0, 0.5), "soffit": (ID_TRIM, 0.90, 0.80),
        "slab": (ID_CONC, 1.04, 0.95), "under": (ID_CONC, 0.86, 0.62),
        "flash": (ID_ROOF, 0.96, 0.85), "canopy": (ID_METAL, 0.92, 1.0),
        "canopy_edge": (ID_METAL, 1.04, 1.0), "canopy_under": (ID_TRIM, 0.94, 0.78),
        "post": (ID_TRIM, 0.94, 0.92), "hatch": (ID_ROOF, 1.16, 1.0),
        "vent": (ID_METAL, 0.78, 0.95),
        "cap": (ID_METAL, 0.62, 1.0)})


# ================================================================== checks
def check_regions():
    rects = {k: ITEM_ORIGIN[k] + item_size_px(k) for k in OPENINGS}
    rects.update(PATCHES)
    rects.update({"far_" + k: r for k, r in FAR.items()})
    rects.update({"strip_%s_%s" % k: r for k, r in STRIPS.items()})
    rects.update({"front_" + k: r for k, r in BALC_FRONTS.items()})
    rects.update({"step": STEP, "side": BALC_SIDE, "stack_far": STACK_FAR, "floor": FLOOR.rect})
    bad = atlas.region_problems(rects, ATLAS, bands_top=VERGE_Y0 + VERGE_H)
    if bad:
        raise ValueError("atlas layout: " + "; ".join(bad))


def weather(c):
    """Where the weather goes; scripts/weathering.py says what it looks like.
    BRICK and RENDER repeat up the wall, so they take only noise."""
    w = weathering.Weather(c, clean=(ID_GLASS,), steel=(ID_ROOF, ID_METAL))
    w.grime()
    w.fade((ID_RENDER, ID_TRIM, ID_SASH, ID_PANEL), amount=0.05)
    w.wash((ID_RENDER,), amount=0.012)
    w.bloom(0, ATLAS, BRICK_Y0 - BRICK_PAD, BRICK_Y0 + BRICK_H + BRICK_PAD,
            (ID_BRICK, ID_BRICK2), amount=0.09)
    w.plinth(0, ATLAS, PLINTH_Y0, PLINTH_Y0 + PLINTH_H, (ID_PLINTH,))
    w.roof(0, ATLAS, ROOF_Y0, ROOF_H, 10.9, (ID_ROOF,))
    g0 = FASC_Y0 + FASC_H - 1 - GUTTER_PX
    w.runs(0, ATLAS, FASC_Y0 - 2, g0, (ID_TRIM,), 0.16, fall=6.0, lo=0.4, hi=1.6)
    w.add("D", 0, ATLAS, g0, g0 + 4, lambda Y, X, nz: 0.05 + 0.08 * nz("blotch"), (ID_TRIM,))
    for x, y, rw, _rh in list(BALC_FRONTS.values()) + [BALC_SIDE]:
        w.runs(x - 2, x + rw + 2, y - 2, y + m(ROWS[0]), (ID_CONC,), 0.24, fall=9.0)
        w.runs(x - 2, x + rw + 2, y + m(ROWS[0]), y + m(ROWS[1]), (ID_PANEL,), 0.14, fall=24.0,
               lo=0.5, hi=1.9)
    for kind, (wd, h, cs, cb, _ct) in OPENINGS.items():
        x0, yb = ITEM_ORIGIN[kind]
        rw, rh = item_size_px(kind)
        ox0, ox1 = x0 + m(cs), x0 + m(cs + wd)
        oy0, oy1 = yb + m(cb), yb + m(cb + h)
        if kind == "entrance":
            w.door(ox0, ox1, oy0, oy1, (ID_DOOR,),
                   handle=(ox0 + m(LEAF_IN + LEAF_W - 0.09), oy0 + m(1.05)))
            w.splash(x0 - 2, x0 + rw + 2, yb, yb + rh, (ID_TRIM, ID_SASH), amount=0.12)
        else:
            w.window(x0, yb, rw, rh, oy0, oy1, m(0.06), (ID_TRIM, ID_METAL), (ID_SASH,))
    DF.weather(w, FLOOR, ID_FLOOR)
    return w


# ================================================================ resolving
def paint(ss=atlas.SS):
    """Paint once: ids, shade, AO and height. Colour comes later, per variant."""
    check_regions()
    c = atlas.Canvas(ATLAS, ss, PPM)
    for fn in (paint_plinth, paint_brick, paint_render, paint_roof, paint_fascia, paint_verge):
        fn(c)
    c.check_bands(BAND_IDS)
    for kind in OPENINGS:
        paint_opening(c, kind)
    paint_balconies(c)
    for side in FAR:
        paint_far(c, side)
    paint_strips(c)
    paint_step(c)
    DF.paint(c, FLOOR, ID_FLOOR)
    paint_patches(c)

    c.shade *= 1.0 + 0.016 * atlas.noise(c, 3, 40.0) + 0.010 * atlas.noise(c, 4, 8.0)
    mineral = np.isin(c.mid, (ID_PLINTH, ID_CONC))
    pores = atlas.noise(c, 9, 0.8)
    c.shade[mineral] *= 1.0 + 0.025 * pores[mineral]
    DF.grain(c, ID_FLOOR, pores)
    weather(c)
    close_band(c, BRICK_Y0, BRICK_H, BRICK_PAD, BRICK_PAD)
    close_band(c, REN_Y0, REN_H, REN_PAD, REN_TOP)
    c.pad()
    return c


def lut(variant):
    pal = VARIANTS[variant]
    t = np.zeros((256, 3), np.float32)
    for i, col in FIXED.items():
        t[i] = col
    t[ID_BRICK], t[ID_BRICK2], t[ID_MORTAR] = pal["brick"], pal["dark"], pal["mortar"]
    t[ID_RENDER], t[ID_ROOF], t[ID_DOOR] = pal["render"], pal["roof"], pal["door"]
    # what the bond averages to from afar: a quarter is joints
    lin = [atlas.srgb_to_linear(np.array(pal[k], np.float32)) for k in
           ("brick", "dark", "mortar")]
    t[ID_FARBRICK] = atlas.linear_to_srgb(0.75 * (0.83 * lin[0] + 0.17 * lin[1])
                                          + 0.25 * 0.94 * lin[2])
    return t


def level_far(rgb):
    """Raise each far elevation's lit panes to the light the near tiers' own
    windows give the same bays, so the last switch keeps the night's level."""
    lin = atlas.srgb_to_linear(np.asarray(rgb, np.float32))

    def cut(x, y, w, h):
        return (slice(int(y), int(np.ceil(y + h))), slice(int(x), int(np.ceil(x + w))))
    lit = {k: float(lin[cut(*(ITEM_ORIGIN[k] + item_size_px(k)))].sum()) / PPM ** 2
           for k in OPENINGS}
    for side, items in (("street", street_items), ("yard", yard_items), ("gable", gable_items)):
        bays = range(2 if side == "gable" else 3)
        near = sum(lit[it[0]] for k in bays for it in items(k)) / len(bays)
        at = cut(*FAR[side])
        gain = max(1.0, near * PPM3 ** 2 / float(lin[at].sum()))
        lin[at] = np.minimum(lin[at] * gain, 1.0)
    return atlas.linear_to_srgb(lin)


def export(out_dir, ss=atlas.SS):
    os.makedirs(out_dir, exist_ok=True)
    c = paint(ss)
    cav = atlas.cavity(c, radius_px=1.5, depth_m=0.012)
    c.weather.dust(cav, (ID_PLINTH, ID_ROOF, ID_PANEL), 0.10)
    rough = 0.04 * atlas.noise(c, 13, 20.0)
    path = os.path.join(out_dir, ASSET)
    written = [
        atlas.save(atlas.orm(c, SURFACE, rough, 0.5 * cav), path + "_orm.png"),
        atlas.save(atlas.normal_map(c, flat_ids=(ID_GLASS, ID_BGLASS)), path + "_normal.png"),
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
