# SPDX-License-Identifier: GPL-3.0-or-later

"""Albedo, ORM, normal and emission atlas for lamellitalo_render_gable, and
the layout build.py maps into.

build.py imports the levels, openings, bay layouts and region rects from here,
so the pixel layout and the UVs cannot drift apart. Importing this module only
defines those constants; the painting runs when paint() is called and is
rasterised by scripts/atlas.py (numpy and scipy; Pillow to save).

    python3 facade_atlas.py export      # writes every map into ./export

A trim sheet, rows from the bottom:

    y    3 ..   70   PLINTH  shuttered concrete, z 0 .. 1.05
    y  106 ..  298   RENDER  rough-cast render, periodic in V every 3.0 m
    y  316 ..  745   ROOF    cement tile, true scale up the slope
    y  752 ..  774   FASCIA  the eave's edge with its gutter
    y  780 ..  796   BARGE   the verge boards, U along the slope
    y  804 .. 1022   unique  openings, balcony front, far-tier bays, patches

Every band spans the full width and tiles in U. RENDER also wraps in V: each
storey samples one period, so the wall runs on unbroken over the floor lines.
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

ASSET = "lamellitalo_render_gable"
ATLAS = 1024
PPM = 64.0

# ------------------------------------------------------------ levels, metres
Z_PLINTH = 1.05                 # the concrete base's top
FLOORS = (1.20, 4.20, 7.20)     # the three residential storeys
Z_SOFFIT = 10.25                # where the soffit meets the eave walls
Z_WALL = 10.37                  # the wall ring's top, inside the roof slab

# ------------------------------------------------------------------ openings
# kind -> (width, height, surround side, sill, surround top), metres
OPENINGS = {
    "entrance": (1.50, 2.45, 0.15, 0.0, 0.15),
    "flat_a": (1.50, 1.30, 0.10, 0.08, 0.10),
    "flat_b": (1.50, 1.30, 0.10, 0.08, 0.10),
    "stair": (1.40, 1.40, 0.10, 0.08, 0.10),
    "stair_low": (1.40, 0.50, 0.10, 0.08, 0.10),
    "living_a": (1.80, 1.30, 0.10, 0.08, 0.10),
    "living_b": (1.80, 1.30, 0.10, 0.08, 0.10),
    "kitchen": (1.10, 1.30, 0.10, 0.08, 0.10),
    "balcony": (0.80, 2.14, 0.10, 0.04, 0.10),
    "cellar": (0.80, 0.40, 0.06, 0.06, 0.06),
    "attic": (0.80, 0.50, 0.08, 0.08, 0.08),
}
REVEAL_DEPTH = {"entrance": 0.30, "cellar": 0.12, "attic": 0.08}
REVEAL_DEFAULT = 0.14
VENT_W = {"kitchen": 0.36}      # the narrow casement, 0.46 on the wider windows
STAIR_VENT = 0.38               # the stair windows' low light
LEAF_W, LEAF_H = 1.00, 2.10     # the entrance's leaf, between two side lights
                                # and under a transom light
BALC_SILL = 0.06                # the balcony doors' thresholds over the floor

# ---------------------------------------------------------------- the layout
# One bay is one stair with its two flats, BAY_W wide, the stair on its middle
# line. Items are (kind, s along the bay, sill z), seen from outside.
BAY_W = 13.20
AXIS = BAY_W / 2.0
SILL = 0.90                     # every flat window over its floor
CELLAR_SILL = 0.45
STAIR_SILLS = (3.55, 6.55)      # centres half a storey off the flat windows'
STAIR_LOW = 9.15                # the low window over the last flight
FLAT_X = (3.10, 5.20)           # from the stair's axis
BALC_X, BALC_W, BALC_OUT = 1.90, 2.60, 1.20     # the balcony, from the axis
BALC_DOOR_X, KITCHEN_X, LIVING_X = 1.22, 2.41, 4.90
BALC_SLAB, BALC_FRONT, BALC_T = 0.16, 1.00, 0.08
BALC_DROP = 0.05                # its floor under the flat's


def _front_bay():
    out = [("entrance", AXIS, 0.0), ("stair_low", AXIS, STAIR_LOW)]
    out += [("stair", AXIS, z) for z in STAIR_SILLS]
    xs = (-FLAT_X[1], -FLAT_X[0], FLAT_X[0], FLAT_X[1])
    out += [("cellar", AXIS + x, CELLAR_SILL) for x in xs]
    for f, z in enumerate(FLOORS):
        out += [("flat_a" if (i + f) % 2 == 0 else "flat_b", AXIS + x, z + SILL)
                for i, x in enumerate(xs)]
    return out


def _rear_bay():
    out = []
    for i, side in enumerate((-1.0, 1.0)):
        out += [("cellar", AXIS + side * x, CELLAR_SILL) for x in (BALC_X, LIVING_X)]
        for f, z in enumerate(FLOORS):
            out += [("balcony", AXIS + side * BALC_DOOR_X, z + BALC_SILL),
                    ("kitchen", AXIS + side * KITCHEN_X, z + SILL),
                    ("living_a" if (i + f) % 2 == 0 else "living_b",
                     AXIS + side * LIVING_X, z + SILL)]
    return out


FRONT_BAY, REAR_BAY = _front_bay(), _rear_bay()
GABLE_W = 11.20
GABLE_ITEMS = [("flat_a" if f % 2 else "flat_b", GABLE_W / 2.0, z + SILL)
               for f, z in enumerate(FLOORS)] + [("attic", GABLE_W / 2.0, 11.35)]

# --------------------------------------------------------------- atlas bands
PLINTH_Y0, PLINTH_H = 3.0, Z_PLINTH * PPM
REN_Y0, REN_P, REN_PAD, REN_FADE = 106, 192, 14, 32     # whole pixels
ROOF_Y0, ROOF_H = 316.0, 6.0 * np.sqrt(1.25) * PPM      # 6 m in plan at 1:2
FASC_Y0, FASC_H = 752.0, 22.0
GUTTER_PX = 8.0
PIPE_STRIP = (FASC_Y0 + FASC_H - 1 - GUTTER_PX / 2.0 - 2.5,
              FASC_Y0 + FASC_H - 1 - GUTTER_PX / 2.0 + 2.5)
BARGE_Y0, BARGE_H = 780.0, 16.0
UNI = 804.0

ITEM_ORIGIN = {
    "entrance": (4.0, UNI),
    "balcony": (125.0, UNI),
    "stair": (573.0, UNI),
    "flat_a": (681.0, UNI),
    "flat_b": (795.0, UNI),
    "kitchen": (909.0, UNI),
    "living_a": (573.0, 911.0),
    "living_b": (707.0, 911.0),
    "stair_low": (841.0, 911.0),
    "cellar": (841.0, 961.0),
    "attic": (949.0, 911.0),
}
# The far tiers' bays, a whole elevation 0 .. Z_WALL of one stair each
PPM3 = 13.0
BAYS = {"front": (195.0, UNI, BAY_W * PPM3, Z_WALL * PPM3),
        "rear": (382.0, UNI, BAY_W * PPM3, Z_WALL * PPM3)}
FRONT = (195.0, 945.0, BALC_W * PPM, (BALC_SLAB + BALC_FRONT) * PPM)
TOP_PPM = 32.0                  # the balcony from above, for the far tiers
BALC_TOP = (367.0, 945.0, BALC_W * TOP_PPM, BALC_OUT * TOP_PPM)
FLOOR = DF.Floor(456.0, 945.0, OPENINGS["entrance"][0], REVEAL_DEPTH["entrance"])
PATCHES = {name: (8.0 + 16.0 * (i % 11), 978.0 + 16.0 * (i // 11), 8.0, 8.0)
           for i, name in enumerate((
               "reveal", "blank", "pave", "cap", "soffit", "slab", "front", "flue",
               "rim", "wall", "metal", "sill", "canopy", "canopy_under", "canopy_edge",
               "guard"))}


def item_size_px(kind):
    w, h, cs, cb, ct = OPENINGS[kind]
    return (w + 2.0 * cs) * PPM, (h + cb + ct) * PPM


# -------------------------------------------------------------- material ids
ID_BLANK, ID_PLINTH, ID_RENDER, ID_SMOOTH, ID_ROOF, ID_TRIM = 0, 1, 2, 3, 4, 5
ID_SASH, ID_GLASS, ID_DOOR, ID_METAL, ID_CONC, ID_FRONT = 6, 7, 8, 9, 10, 11
ID_HANDLE, ID_GAP, ID_FLOOR = 12, 13, 14
SURFACE = {
    ID_BLANK: (0.95, 0.0), ID_PLINTH: (0.90, 0.0), ID_RENDER: (0.93, 0.0),
    ID_SMOOTH: (0.82, 0.0), ID_ROOF: (0.80, 0.0), ID_TRIM: (0.62, 0.0),
    ID_SASH: (0.46, 0.0), ID_GLASS: (0.08, 0.0), ID_DOOR: (0.44, 0.0),
    ID_METAL: (0.46, 0.0), ID_CONC: (0.86, 0.0), ID_FRONT: (0.74, 0.0),
    ID_HANDLE: (0.32, 0.80), ID_GAP: (0.95, 0.0), ID_FLOOR: DF.SURFACE,
}

# ------------------------------------------------------------------ palettes
RED_TILE, GREY_TILE = (136, 78, 62), (98, 97, 94)
VARIANTS = {
    "ochre_yellow": {"wall": (206, 172, 108), "roof": RED_TILE, "front": (186, 188, 174),
                     "metal": (158, 157, 150), "door": (116, 76, 48)},
    "cream": {"wall": (220, 205, 166), "roof": GREY_TILE, "front": (170, 176, 170),
              "metal": (150, 151, 147), "door": (104, 72, 48)},
    "light_brick_brown": {"wall": (150, 118, 95), "roof": GREY_TILE,
                          "front": (206, 198, 182), "metal": (120, 108, 98),
                          "door": (92, 62, 44)},
    "grey_beige": {"wall": (158, 151, 136), "roof": RED_TILE, "front": (210, 205, 192),
                   "metal": (142, 141, 136), "door": (120, 80, 50)},
}
DEFAULT_VARIANT = "ochre_yellow"
FIXED = {
    ID_GLASS: glazing.BASE, ID_PLINTH: (142, 140, 134), ID_SMOOTH: (216, 212, 200),
    ID_TRIM: (196, 192, 180), ID_SASH: (208, 205, 195), ID_CONC: (164, 161, 153),
    ID_HANDLE: (158, 150, 132), ID_BLANK: (52, 52, 52), ID_GAP: (34, 32, 30),
    ID_FLOOR: DF.COLOUR,
}
BAND_IDS = {
    "PLINTH": ((0, 72), {ID_PLINTH}),
    "RENDER": ((74, 312), {ID_RENDER}),
    "ROOF": ((314, 748), {ID_ROOF}),
    "FASCIA": ((750, 776), {ID_TRIM, ID_METAL}),
    "BARGE": ((778, 798), {ID_TRIM, ID_METAL}),
}

# --------------------------------------------------------------- relief, metres
ROUGH = 0.0032                  # the rough-cast's relief, one sigma
SURROUND_H, SILL_H, SASH_H = 0.006, 0.035, 0.012
SASH_W = 0.050                  # a sash's frame, seen from outside
GUTTER_R = 0.070
TILES_U = 52                    # rolls round the 16 m sheet: 0.31 m each
TILE_COURSES = 19
TILE_ROLL, TILE_STEP = 0.030, 0.022
RIDGE_PX = 10.0                 # the ridge tile's share of each slope


def m(v):
    """Metres -> pixels."""
    return v * PPM


# =================================================================== bands
def paint_plinth(c):
    """Concrete cast in board shutters 0.15 m high, a pour joint every 3.2 m."""
    y0, h = PLINTH_Y0, PLINTH_H
    c.paint(0, ATLAS, y0 - 3, y0 + h + 2, ID_PLINTH, 1.0, 1.0, height=0.0)
    sy, sx, Y, X = c.field(0, ATLAS, y0 - 3, y0 + h + 2)
    p = m(0.15)
    k = np.floor((Y - y0) / p).astype(np.int64)
    board = np.floor((X + 64.0 * (k % 3)) / 204.8).astype(np.int64) % 5
    f = (Y - y0) / p - k
    c.shade[sy, sx] = (1.0 + 0.06 * (atlas.hash_unit(7, k, board) - 0.5)) * np.where(
        f < 0.08, 0.93, 1.0)
    c.height[sy, sx] = 0.0015 * (atlas.hash_unit(8, k, board) - 0.5) + np.where(
        f < 0.08, 0.002, 0.0)
    for x in range(5):
        xx = x * 204.8 + 40.0
        c.mul(xx, xx + 0.8, y0 - 3, y0 + h + 2, 0.84, ao=0.9)
    # the render's drip edge stands over the concrete
    c.mul(0, ATLAS, y0 + h - 2, y0 + h + 2, 0.80, ao=0.78)


def paint_render(c):
    """Rough-cast: coarse thrown grains, no joints. Painted REN_FADE rows below
    its period too, for close_render() to fold in at the top."""
    a, b = REN_Y0 - REN_FADE, REN_Y0 + REN_P + REN_PAD
    c.paint(0, ATLAS, a, b, ID_RENDER, 1.0, 1.0)
    sy, sx = c.sl(0, ATLAS, a, b)
    grain = (0.62 * atlas.noise(c, 21, 0.95)[sy, sx] + 0.55 * atlas.noise(c, 22, 2.1)[sy, sx]
             + 0.30 * atlas.noise(c, 23, 0.45)[sy, sx])
    c.height[sy, sx] = ROUGH * grain
    pit = np.clip(-grain, 0.0, 2.5)
    c.shade[sy, sx] = 1.0 + 0.018 * grain - 0.012 * pit
    c.ao[sy, sx] = 1.0 - 0.07 * pit
    c.shade[sy, sx] *= 1.0 + 0.022 * atlas.noise(c, 24, 26.0)[sy, sx]


def close_render(c):
    """Make RENDER periodic: its last REN_FADE rows fade into the rows below
    its first, in every channel and weathering field; then its gutters."""
    s = c.ss
    n, lo, hi = REN_FADE * s, REN_Y0 * s, (REN_Y0 + REN_P) * s
    w = atlas.smoothstep(0.0, 1.0, (np.arange(n) + 0.5) / n)[:, None].astype(np.float32)
    for a in (c.shade, c.ao, c.height) + tuple(c.weather.f.values()):
        a[hi - n:hi] = a[hi - n:hi] * (1.0 - w) + a[lo - n:lo] * w
    atlas.pad_periodic(c, REN_Y0, REN_P, REN_PAD)


def paint_roof(c):
    """Cement tile: a roll and a pan every 0.31 m, 19 courses to the ridge
    tile. The slope is mapped at true scale, so the relief needs no scaling."""
    y0, h = ROOF_Y0, ROOF_H
    c.paint(0, ATLAS, y0 - 2, y0 + h + 2, ID_ROOF, 1.0, 1.0, height=0.0)
    sy, sx, Y, X = c.field(0, ATLAS, y0 - 2, y0 + h + 2)
    top = h - RIDGE_PX
    p, cp = ATLAS / TILES_U, top / TILE_COURSES
    v = np.clip(Y - y0, 0.0, None)
    r = np.floor(v / cp).astype(np.int64)
    f = v / cp - r
    k = np.floor(X / p).astype(np.int64) % TILES_U
    t = X / p - np.floor(X / p)
    roll = np.where(t < 0.5, np.sin(np.pi * np.clip(t / 0.5, 0, 1)), 0.0)
    pan = np.where(t >= 0.5, -0.30 * np.sin(np.pi * np.clip((t - 0.5) / 0.5, 0, 1)), 0.0)
    height = TILE_ROLL * (roll + pan) + TILE_STEP * (1.0 - f)
    tone = 1.0 + 0.15 * (atlas.hash_unit(31, r, k) - 0.5)
    lap = f < 1.2 / cp
    shade = tone * np.where(lap, 0.68, 1.0 - 0.10 * atlas.smoothstep(0.80, 1.0, f))
    shade = shade * np.where(t >= 0.5, 0.92, 1.0)
    ao = np.where(lap, 0.72, np.where(t >= 0.5, 0.88, 1.0))
    ridge = v >= top
    w = (v - top) / RIDGE_PX
    shade = np.where(ridge, np.where(v < top + 1.0, 0.68, 0.98), shade)
    shade = np.where(ridge & ((X % 25.6) < 0.8), 0.76, shade)
    height = np.where(ridge, 0.03 + 0.05 * np.sqrt(np.clip(w, 0.0, 1.0)), height)
    c.shade[sy, sx], c.height[sy, sx] = shade, height
    c.ao[sy, sx] = np.where(ridge, 1.0, ao)


def paint_fascia(c):
    """The eave's edge: a painted board with a half-round gutter on it."""
    y0, h = FASC_Y0, FASC_H
    top = y0 + h
    c.paint(0, ATLAS, y0 - 2, top + 2, ID_TRIM, 1.0, 1.0, height=0.0)
    c.paint(0, ATLAS, y0 - 2, y0 + 1, ID_TRIM, 0.86, 0.85)
    g0 = top - 1 - GUTTER_PX
    c.paint(0, ATLAS, g0, top + 2, ID_METAL, 1.0)
    sy, sx, Y, X = c.field(0, ATLAS, g0, top - 1)
    u = 2.0 * (Y - g0) / GUTTER_PX - 1.0
    c.height[sy, sx] = GUTTER_R * np.sqrt(np.clip(1.0 - u * u, 0.0, 1.0))
    hang = (X % 64.0) < 2.0
    c.shade[sy, sx] = np.where(hang, 0.80, 1.0)
    c.height[sy, sx] += np.where(hang, 0.004, 0.0)
    c.paint(0, ATLAS, g0, g0 + 1, ID_METAL, 0.80)
    c.paint(0, ATLAS, top - 1, top + 2, ID_METAL, 0.80, height=0.0)
    for k, f in enumerate((0.92, 0.86, 0.80)):
        c.mul(0, ATLAS, g0 - 3 + k, g0 - 2 + k, f, ao=0.88)


def paint_barge(c):
    """The verge: two lapped boards and the sheet strip over them."""
    y0, h = BARGE_Y0, BARGE_H
    c.paint(0, ATLAS, y0 - 2, y0 + h + 2, ID_TRIM, 1.0, 1.0, height=0.0)
    c.bevel(0, ATLAS, y0 - 2, y0 + 7.5, 0.022, 0.8, axes="y")
    c.bevel(0, ATLAS, y0 + 7.5, y0 + 13.0, 0.044, 0.8, axes="y")
    c.mul(0, ATLAS, y0 + 6.7, y0 + 7.5, 0.76, ao=0.78)
    c.paint(0, ATLAS, y0 + 13.0, y0 + h + 2, ID_METAL, 1.0, 1.0, height=0.050)
    c.mul(0, ATLAS, y0 + 12.3, y0 + 13.0, 0.80, ao=0.8)


# ================================================================ openings
def _sash(c, x0, x1, y0, y1, f, shade=1.0, mid=ID_SASH):
    """One light: a frame *f* px wide round a pane."""
    c.paint(x0, x1, y0, y1, mid, 1.0, 1.0)
    c.bevel(x0, x1, y0, y1, SASH_H, 1.0)
    c.paint(x0 + f, x1 - f, y0 + f, y1 - f, ID_GLASS, shade, 0.9, height=0.0)
    c.mul(x0 + f, x1 - f, y1 - f - 1, y1 - f, 0.82, ao=0.8)


def _entrance(c, x0, y0, q, fine=True):
    """The street door's glazing at *q* px a metre, its opening's lower-left at
    (x0, y0): a timber leaf with one tall pane, a side light each side and the
    transom light over all three."""
    w, h = OPENINGS["entrance"][:2]
    c.paint(x0, x0 + w * q, y0, y0 + h * q, ID_DOOR, 0.92, 0.9, height=0.0)
    lx0, lx1 = x0 + (w - LEAF_W) / 2.0 * q, x0 + (w + LEAF_W) / 2.0 * q
    head, fr = y0 + LEAF_H * q, 0.05 * q

    def pane(a, b, z0, z1, shade=0.95):
        c.paint(a, b, z0, z1, ID_GLASS, shade, 0.9, height=0.0)
        if fine:
            c.mul(a, b, z1 - 1, z1, 0.82, ao=0.8)
    pane(x0 + fr, lx0 - 0.6 * fr, y0 + 0.75 * q, head - 0.6 * fr)
    pane(lx1 + 0.6 * fr, x0 + w * q - fr, y0 + 0.75 * q, head - 0.6 * fr)
    pane(x0 + fr, x0 + w * q - fr, head + fr, y0 + h * q - fr)
    if fine:
        c.bevel(lx0, lx1, y0 + 1, head, 0.018, 1.0)
        c.mul(lx0 - 0.5, lx0 + 0.3, y0, head, 0.55, ao=0.7)
        c.mul(lx1 - 0.3, lx1 + 0.5, y0, head, 0.55, ao=0.7)
        c.mul(x0, x0 + w * q, head - 0.4, head + 0.5, 0.60, ao=0.7)
        c.paint(x0, x0 + w * q, head + 0.5, head + 3.0, ID_DOOR, 0.98, 1.0, height=0.020)
        # upright boards in the side lights' lower panels
        for a, b in ((x0 + fr, lx0 - 0.6 * fr), (lx1 + 0.6 * fr, x0 + w * q - fr)):
            c.lift(a, b, y0 + 0.12 * q, y0 + 0.68 * q, -0.008)
            c.mul(a, b, y0 + 0.68 * q - 1, y0 + 0.68 * q, 0.78, ao=0.8)
    pane(lx0 + 0.15 * q, lx1 - 0.15 * q, y0 + 0.42 * q, head - 0.15 * q)
    if fine:
        # a push rail across the pane, a kick plate, and the pull handle
        c.paint(lx0 + 0.13 * q, lx1 - 0.13 * q, y0 + 0.98 * q, y0 + 1.05 * q, ID_DOOR, 1.0,
                1.0, height=0.022)
        c.paint(lx0 + 2, lx1 - 2, y0 + 2, y0 + 0.24 * q, ID_HANDLE, 0.80, 0.95, height=0.020)
        c.paint(lx1 - 0.10 * q, lx1 - 0.06 * q, y0 + 0.90 * q, y0 + 1.25 * q, ID_HANDLE,
                1.0, 1.0, height=0.045)
        c.paint(x0, x0 + w * q, y0, y0 + 1.5, ID_METAL, 0.72, 0.7, height=0.0)


def paint_opening(c, kind):
    """One opening's region: its smooth surround, sheet sill, and what closes
    it."""
    x0, y0 = ITEM_ORIGIN[kind]
    w, h, cs, cb, ct = OPENINGS[kind]
    rw, rh = item_size_px(kind)
    ox0, ox1 = x0 + m(cs), x0 + m(cs + w)
    oy0, oy1 = y0 + m(cb), y0 + m(cb + h)
    top = y0 + rh
    round_ = ID_PLINTH if kind == "cellar" else ID_SMOOTH
    c.paint(x0 - 2, x0 + rw + 2, y0 - 2, top + 2, round_, 1.0, 1.0, height=0.0)
    c.bevel(x0, x0 + rw, y0, top, SURROUND_H, 0.8)
    for a, b, p, q in ((x0 - 2, x0 + 0.7, y0 - 2, top + 2),
                       (x0 + rw - 0.7, x0 + rw + 2, y0 - 2, top + 2),
                       (x0 - 2, x0 + rw + 2, top - 0.7, top + 2)):
        c.mul(a, b, p, q, 0.86, ao=0.86)
    c.mul(ox0, ox1, oy1, oy1 + 1, 0.86, ao=0.80)
    if cb > 0:
        c.paint(x0 - 2, x0 + rw + 2, y0 - 2, oy0, ID_METAL, 1.0)
        c.bevel(x0, x0 + rw, y0, oy0, SILL_H, 1.0)
        c.paint(x0 - 2, x0 + rw + 2, y0 - 2, y0 + 1, ID_METAL, 0.78, 0.8)
    f = m(SASH_W)
    if kind == "entrance":
        _entrance(c, ox0, oy0, PPM)
    elif kind == "balcony":
        # a painted timber door: a boarded foot under one tall pane
        c.paint(ox0, ox1, oy0, oy1, ID_SASH, 0.96, 1.0, height=0.0)
        a, b = ox0 + m(0.05), ox1 - m(0.05)
        _sash(c, a, b, oy0 + m(0.05), oy1 - m(0.05), m(0.09))
        c.paint(a + m(0.09), b - m(0.09), oy0 + m(0.14), oy0 + m(0.72), ID_SASH, 0.97, 0.95,
                height=0.004)
        for k in range(1, 4):
            x = a + m(0.09) + (b - a - m(0.18)) * k / 4.0
            c.mul(x - 0.4, x + 0.4, oy0 + m(0.14), oy0 + m(0.72), 0.80, ao=0.85)
        c.paint(a + m(0.09), b - m(0.09), oy0 + m(0.72), oy0 + m(0.80), ID_SASH, 1.0, 1.0,
                height=SASH_H)
        c.paint(b - m(0.065), b - m(0.03), oy0 + m(0.98), oy0 + m(1.12), ID_HANDLE, 0.9,
                1.0, height=0.03)
    elif kind == "attic":
        # a louvred vent: sloped blades with dark between
        c.paint(ox0, ox1, oy0, oy1, ID_TRIM, 0.9, 0.9, height=0.0)
        n = 6
        for k in range(n):
            a = oy0 + 2 + (oy1 - oy0 - 4) * k / n
            b = a + (oy1 - oy0 - 4) / n
            c.paint(ox0 + 3, ox1 - 3, a, a + 0.45 * (b - a), ID_GAP, 1.0, 0.5, height=-0.01)
            c.paint(ox0 + 3, ox1 - 3, a + 0.45 * (b - a), b, ID_TRIM, 0.94, 0.9, height=0.006)
    elif kind == "stair_low":
        _sash(c, ox0, ox1, oy0, oy1, m(0.05))
    elif kind == "cellar":
        mx = (ox0 + ox1) / 2.0
        _sash(c, ox0, mx, oy0, oy1, m(0.045))
        _sash(c, mx, ox1, oy0, oy1, m(0.045))
    elif kind == "stair":
        # a fixed pane over a low bottom-hung light
        _sash(c, ox0, ox1, oy0, oy0 + m(STAIR_VENT), f)
        _sash(c, ox0, ox1, oy0 + m(STAIR_VENT), oy1, f)
    else:
        # a wide pane and a narrow casement beside it
        vent = m(VENT_W.get(kind, 0.46))
        cut = ox1 - vent if kind.endswith("_a") else ox0 + vent
        _sash(c, ox0, cut, oy0, oy1, f)
        _sash(c, cut, ox1, oy0, oy1, f)


def paint_front(c):
    """The balcony's front: the slab's edge, a shadow joint, the cast panel and
    the rail on its head. The balcony's sides sample its first 1.2 m."""
    x, y, w, h = FRONT
    s = m(BALC_SLAB)
    c.paint(x - 2, x + w + 2, y - 2, y + h + 2, ID_FRONT, 1.0, 1.0, height=0.0)
    c.paint(x - 2, x + w + 2, y - 2, y + s, ID_CONC, 1.0, 1.0, height=0.0)
    c.paint(x - 2, x + w + 2, y + s - 0.6, y + s + 0.6, ID_GAP, 1.6, 0.6, height=-0.008)
    c.paint(x - 2, x + w + 2, y + h - m(0.055), y + h + 2, ID_METAL, 0.96, 1.0, height=0.02)
    c.mul(x - 2, x + w + 2, y + h - m(0.055) - 1.2, y + h - m(0.055), 0.80, ao=0.82)
    c.mul(x - 2, x + w + 2, y - 2, y + 1, 0.86, ao=0.86)


def paint_balcony_top(c):
    """What shows over the front from the usual raised view, for the tiers that
    build the balcony as a box: the wall behind it with the foot of its door,
    and a strip of floor along the front. The wall is at the region's top, the
    door toward the region's left, as on the +X side of a stair."""
    x, y, w, h = BALC_TOP
    c.paint(x - 2, x + w + 2, y - 2, y + h + 2, ID_METAL, 0.96, 1.0, height=0.0)
    t = max(BALC_T * TOP_PPM, 2.0)
    door = x + (BALC_W / 2.0 - (BALC_X - BALC_DOOR_X)) * TOP_PPM
    half = (OPENINGS["balcony"][0] / 2.0 + OPENINGS["balcony"][2]) * TOP_PPM
    floor = y + t + 0.20 * TOP_PPM
    c.paint(x + t, x + w - t, y + t, y + h + 2, ID_RENDER, 0.74, 0.70, height=0.0)
    c.paint(door - half, door + half, y + t, y + h + 2, ID_SMOOTH, 0.76, 0.75, height=0.0)
    c.paint(x + t, x + w - t, y + t, floor, ID_CONC, 0.62, 0.55, height=0.0)


def paint_bay(c, side):
    """One stair's whole elevation for the far tiers, at PPM3."""
    x, y, w, h = BAYS[side]
    q = PPM3
    c.paint(x - 2, x + w + 2, y - 2, y + h + 2, ID_RENDER, 0.965, 0.95, height=0.0)
    c.paint(x - 2, x + w + 2, y - 2, y + Z_PLINTH * q, ID_PLINTH, 0.97, 0.95, height=0.0)
    if side == "rear":
        for sgn in (-1.0, 1.0):
            a = x + (AXIS + sgn * BALC_X - BALC_W / 2.0) * q
            for z in FLOORS:
                # the wall behind and under each balcony sees little sky
                c.mul(a, a + BALC_W * q, y + z * q, y + (z + BALC_FRONT) * q, 0.80, ao=0.65)
                zb = z - BALC_DROP - BALC_SLAB
                c.mul(a, a + BALC_W * q, y + max(zb - 0.9, 0.0) * q, y + zb * q, 0.84, ao=0.70)
    # half a downpipe at each edge, so one stands on every line between bays
    for a, b in ((x - 2, x + 0.06 * q), (x + w - 0.06 * q, x + w + 2)):
        c.paint(a, b, y + Z_PLINTH * q, y + h + 2, ID_METAL, 0.66, 0.85)
    for kind, s, z in (FRONT_BAY if side == "front" else REAR_BAY):
        wd, ht, cs, cb, ct = OPENINGS[kind]
        a, b = x + (s - wd / 2.0) * q, x + (s + wd / 2.0) * q
        z0, z1 = y + z * q, y + (z + ht) * q
        c.paint(a - cs * q, b + cs * q, z0 - cb * q, z1 + ct * q,
                ID_PLINTH if kind == "cellar" else ID_SMOOTH, 0.98, 1.0)
        if cb:
            c.paint(a - cs * q, b + cs * q, z0 - cb * q, z0, ID_METAL, 0.95, 1.0)
        if kind == "entrance":
            _entrance(c, a, z0, q, fine=False)
            continue
        c.paint(a, b, z0, z1, ID_SASH, 0.92, 0.95)
        f = 0.055 * q
        lo = z0 + (0.80 * q if kind == "balcony" else f)
        vent = VENT_W.get(kind, 0.46) * q
        if kind in ("balcony", "stair_low", "cellar"):
            panes = [(a + 1.5 * f if kind == "balcony" else a + f,
                      b - 1.5 * f if kind == "balcony" else b - f)]
        elif kind == "stair":
            zm = z0 + STAIR_VENT * q
            c.paint(a + f, b - f, lo, zm - f, ID_GLASS, 0.96, 0.9)
            lo, panes = zm + f, [(a + f, b - f)]
        elif kind.endswith("_a"):
            panes = [(a + f, b - vent - f), (b - vent + f, b - f)]
        else:
            panes = [(a + f, a + vent - f), (a + vent + f, b - f)]
        for p0, p1 in panes:
            c.paint(p0, p1, lo, z1 - f, ID_GLASS, 0.96, 0.9)


def paint_patches(c):
    atlas.paint_patches(c, PATCHES, {
        "reveal": (ID_SMOOTH, 0.80, 0.70), "blank": (ID_BLANK, 1.0, 0.5),
        "pave": (ID_CONC, 0.84, 0.78), "cap": (ID_METAL, 0.96, 0.95),
        "soffit": (ID_TRIM, 0.88, 0.78), "slab": (ID_CONC, 0.96, 0.80),
        "front": (ID_FRONT, 0.90, 0.80), "flue": (ID_BLANK, 0.45, 0.35),
        "rim": (ID_CONC, 0.92, 1.0), "wall": (ID_RENDER, 0.965, 0.95),
        "metal": (ID_METAL, 0.74, 0.95),
        "sill": (ID_METAL, 0.94, 0.85), "canopy": (ID_METAL, 0.80, 1.0),
        "canopy_under": (ID_CONC, 0.98, 0.72), "canopy_edge": (ID_CONC, 1.10, 1.0),
        "guard": (ID_ROOF, 0.72, 0.95)})


# ================================================================== checks
def check_regions():
    rects = {k: ITEM_ORIGIN[k] + item_size_px(k) for k in OPENINGS}
    rects.update(PATCHES)
    rects.update({"bay_" + k: r for k, r in BAYS.items()})
    rects.update({"front": FRONT, "balcony_top": BALC_TOP, "floor": FLOOR.rect})
    bad = atlas.region_problems(rects, ATLAS, bands_top=BARGE_Y0 + BARGE_H)
    if bad:
        raise ValueError("atlas layout: " + "; ".join(bad))


def weather(c):
    """Where the weather goes; scripts/weathering.py says what it looks like.
    RENDER repeats up the wall every storey, so it only takes noise."""
    w = weathering.Weather(c, clean=(ID_GLASS,), steel=(ID_ROOF, ID_METAL))
    w.grime()
    w.fade((ID_RENDER, ID_FRONT, ID_TRIM, ID_SASH), amount=0.08)
    w.wash((ID_RENDER,), amount=0.016)
    w.plinth(0, ATLAS, PLINTH_Y0, PLINTH_Y0 + PLINTH_H, (ID_PLINTH,))
    w.roof(0, ATLAS, ROOF_Y0, ROOF_H, ROOF_H / PPM, (ID_ROOF,))
    g0 = FASC_Y0 + FASC_H - 1 - GUTTER_PX
    w.runs(0, ATLAS, FASC_Y0 - 2, g0, (ID_TRIM,), 0.18, fall=6.0, lo=0.4, hi=1.6)
    w.add("D", 0, ATLAS, g0, g0 + 4, lambda Y, X, nz: 0.08 + 0.10 * nz("blotch"), (ID_METAL,))
    x, y, rw, rh = FRONT
    w.runs(x - 2, x + rw + 2, y + m(BALC_SLAB), y + rh - m(0.055), (ID_FRONT,), 0.26,
           fall=22.0, lo=0.4, hi=1.8)
    w.runs(x - 2, x + rw + 2, y - 2, y + m(BALC_SLAB), (ID_CONC,), 0.34, fall=8.0)
    for side, (bx, by, bw, _bh) in BAYS.items():
        w.splash(bx - 2, bx + bw + 2, by, by + Z_PLINTH * PPM3, (ID_PLINTH,), ppm=PPM3,
                 specks=0.0)
    for kind, (wd, h, cs, cb, ct) in OPENINGS.items():
        x0, yb = ITEM_ORIGIN[kind]
        rw, rh = item_size_px(kind)
        ox0, ox1 = x0 + m(cs), x0 + m(cs + wd)
        oy0, oy1 = yb + m(cb), yb + m(cb + h)
        if kind == "entrance":
            w.door(ox0, ox1, oy0, oy1, (ID_DOOR,),
                   handle=((ox0 + ox1) / 2.0 + m(0.42), oy0 + m(1.05)))
            w.splash(x0 - 2, x0 + rw + 2, yb, yb + rh, (ID_SMOOTH,))
        elif kind != "balcony":
            w.window(x0, yb, rw, rh, oy0, oy1, m(0.06), (ID_SMOOTH, ID_METAL, ID_PLINTH),
                     (ID_SASH,))
    DF.weather(w, FLOOR, ID_FLOOR)
    return w


# ================================================================ resolving
def paint(ss=atlas.SS):
    """Paint once: ids, shade, AO and height. Colour comes later, per variant."""
    check_regions()
    c = atlas.Canvas(ATLAS, ss, PPM)
    for fn in (paint_plinth, paint_render, paint_roof, paint_fascia, paint_barge):
        fn(c)
    c.check_bands(BAND_IDS)
    for kind in OPENINGS:
        paint_opening(c, kind)
    paint_front(c)
    paint_balcony_top(c)
    for side in BAYS:
        paint_bay(c, side)
    DF.paint(c, FLOOR, ID_FLOOR)
    paint_patches(c)

    c.shade *= 1.0 + 0.020 * atlas.noise(c, 3, 40.0) + 0.012 * atlas.noise(c, 4, 8.0)
    level = c.mid == ID_TRIM
    c.shade[level] *= 1.0 + 0.03 * atlas.noise(c, 5, 60.0, 0.35)[level]
    upright = c.mid == ID_DOOR
    vgrain = atlas.noise(c, 10, 0.35, 60.0)
    c.shade[upright] *= 1.0 + 0.07 * vgrain[upright]
    mineral = np.isin(c.mid, (ID_PLINTH, ID_CONC, ID_ROOF, ID_SMOOTH, ID_FRONT))
    pores = atlas.noise(c, 9, 0.8)
    c.shade[mineral] *= 1.0 + 0.025 * pores[mineral]
    DF.grain(c, ID_FLOOR, pores)
    weather(c)
    close_render(c)
    c.pad()
    return c


def lut(variant):
    pal = VARIANTS[variant]
    t = np.zeros((256, 3), np.float32)
    for i, col in FIXED.items():
        t[i] = col
    t[ID_RENDER], t[ID_ROOF], t[ID_FRONT] = pal["wall"], pal["roof"], pal["front"]
    t[ID_METAL], t[ID_DOOR] = pal["metal"], pal["door"]
    return t


def export(out_dir, ss=atlas.SS):
    os.makedirs(out_dir, exist_ok=True)
    c = paint(ss)
    cav = atlas.cavity(c, radius_px=1.5, depth_m=0.012)
    # the rough-cast is all cavities: at full strength they read as mould
    cav[c.mid == ID_RENDER] *= 0.35
    c.weather.dust(cav, (ID_RENDER, ID_PLINTH, ID_ROOF), 0.12)
    rough = 0.04 * atlas.noise(c, 13, 20.0)
    path = os.path.join(out_dir, ASSET)
    written = [
        atlas.save(atlas.orm(c, SURFACE, rough, 0.5 * cav), path + "_orm.png"),
        atlas.save(atlas.normal_map(c, flat_ids=(ID_GLASS,)), path + "_normal.png"),
        atlas.save(glazing.night_rooms(atlas.coverage(c, ID_GLASS) > 0,
                                       atlas.emission(c, ID_GLASS)), path + "_emission.png")]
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
