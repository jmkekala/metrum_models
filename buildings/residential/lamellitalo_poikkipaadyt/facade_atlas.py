# SPDX-License-Identifier: GPL-3.0-or-later

"""Albedo, ORM, normal and emission atlas for lamellitalo_poikkipaadyt, and
the layout build.py maps into.

build.py imports the levels, openings, elevations and region rects from here,
so the pixel layout and the UVs cannot drift apart. Importing this module only
defines those constants; the painting runs when paint() is called and is
rasterised by scripts/atlas.py (numpy and scipy; Pillow to save).

    python3 facade_atlas.py export      # writes every map into ./export

A trim sheet, rows from the bottom:

    y    4 ..  168   BASE    the grey ground-storey band, z 0 .. 3.42
    y  176 ..  356   RENDER  smooth coloured render, periodic in V every 3.0 m
    y  364 ..  622   ROOF    concrete tile, V down from the ridge
    y  630 ..  649   FASCIA  the eave's edge with its gutter
    y  657 ..  673   BARGE   the verge boards, U along the slope
    y  682 .. 1021   unique  openings, balcony front, the far tier's walls,
                             flat patches

Every band spans the full width and tiles in U at 64 texels/m. In V the walls
take 48 and the roof 42.8: smooth render and long tiles lose nothing by it,
and the sheet then holds both walls, the roof and every opening. RENDER wraps
in V: each storey samples one period, so the wall runs on unbroken.

The far tier's walls (FAR) are not painted a second time. far_walls() lays
each elevation out from the finished maps, wall bands and openings as LOD2
maps them, and averages it down to PPM3, so the last switch keeps every
colour, roughness and lit pane at its level.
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

ASSET = "lamellitalo_poikkipaadyt"
ATLAS = 1024
PPM = 64.0                      # along U everywhere, and in the unique regions
VPPM = 48.0                     # up the two wall bands

# ------------------------------------------------------------ levels, metres
FLOORS = (0.60, 3.60, 6.60)     # the three residential storeys
Z_BAND = 3.42                   # the grey ground-storey band's top
STOREY = 3.00
Z_FOLD = Z_BAND + STOREY        # where the wall ring is cut again
Z_EAVE = 9.60                   # the level soffit
EAVE_T = 0.30                   # the eave's edge, gutter included
Z_GABLE = 9.55                  # the street gables' render starts a new period
Z_PED = 9.25                    # the yard gables' foot, the top balconies' ceiling

# ---------------------------------------------------------------------- plan
HX = 19.80
BAY_W, BAY_X = 7.20, (-10.95, 10.65)        # the two gabled stair bays
END_W = (BAY_X[0] - BAY_W / 2.0 + HX, HX - BAY_X[1] - BAY_W / 2.0)   # 5.25, 5.55
MID_W = BAY_X[1] - BAY_X[0] - BAY_W                                  # 14.40
SIDE_W = 9.55                               # the hipped ends' walls
PAIR_X = (-13.20, 0.0, 13.20)               # the yard's pairs of balcony stacks
FIN_T = 0.16                                # their side walls
FIN_X = (-3.38, 0.0, 3.38)                  # from a pair's middle
STACK_X = (-1.69, 1.69)
PAIR_W = 2.0 * 3.48                         # a pair's gable wall
GAP_W = PAIR_X[0] - PAIR_W / 2.0 + HX       # 3.12, the wall beside a pair

# ------------------------------------------------------------------ openings
# kind -> (width, height, surround side, sill, surround top), metres
WIN = (1.30, 1.40, 0.12, 0.08, 0.12)
OPENINGS = {
    "entrance": (1.80, 2.45, 0.15, 0.0, 0.20),
    "bal_a": (2.25, 2.15, 0.10, 0.04, 0.10),
    "bal_b": (2.25, 2.15, 0.10, 0.04, 0.10),
    "win_a": WIN, "win_b": WIN, "win_d": WIN,
    "win_c": (1.50, 1.40, 0.12, 0.08, 0.12), "win_e": (1.50, 1.40, 0.12, 0.08, 0.12),
    "stair": (1.20, 1.90, 0.12, 0.08, 0.12),
    "round": (0.80, 0.80, 0.15, 0.15, 0.15),
}
REVEAL_DEPTH = {"entrance": 0.30, "bal_a": 0.12, "bal_b": 0.12, "round": 0.10}
REVEAL_DEFAULT = 0.14
LEAF_W, LEAF_H = 1.00, 2.10     # the street door's leaf, between two side
                                # lights and under a transom light
BAL_DOOR = 0.86                 # the balcony door's share of its opening
BAL_SILL = 0.06                 # its threshold over the floor

SILL = 0.85                     # every flat window over its floor
STAIR_SILLS = (3.70, 6.70)
ROUND_Z = 10.35                 # the round gable light's foot
MID_X = (1.35, 3.69, 6.03)      # half the middle section, from a bay
BAY_WIN = 2.25                  # a bay's flat windows, from its axis


# ---------------------------------------------------------------- elevations
# The window regions a storey's flat windows take, section by section; the far
# tier repeats one end, one bay and half the middle, so these repeat with it.
PICKS = {"end": (0, 1), "bay": (2, 0), "mid": (1, 2, 0)}


def _pick(i, f):
    return ("win_a", "win_b", "win_d")[(i + 2 * f) % 3]


def _wide(i):
    return ("win_c", "win_e")[i % 2]


def front_items():
    """(kind, x, z) over the whole street side. The two end sections differ by
    0.30 m, so each places its windows on its own module: width / 2."""
    out = []
    xs = [-HX + END_W[0] * k for k in (0.25, 0.75)]
    xs += [BAY_X[0] - BAY_WIN, BAY_X[0] + BAY_WIN]
    a, b = BAY_X[0] + BAY_W / 2.0, BAY_X[1] - BAY_W / 2.0
    xs += [a + x for x in MID_X] + [b - x for x in reversed(MID_X)]
    xs += [BAY_X[1] - BAY_WIN, BAY_X[1] + BAY_WIN]
    xs += [HX - END_W[1] * k for k in (0.75, 0.25)]
    picks = (PICKS["end"] + PICKS["bay"] + PICKS["mid"] + PICKS["mid"][::-1]
             + PICKS["bay"] + PICKS["end"])
    for f, z in enumerate(FLOORS):
        out += [(_pick(i, f), x, z + SILL) for i, x in zip(picks, xs)]
    for x in BAY_X:
        out += [("entrance", x, 0.0), ("round", x, ROUND_Z)]
        out += [("stair", x, z) for z in STAIR_SILLS]
    return out


def rear_items():
    """(kind, x, z) over the whole yard side: a balcony unit in every stack,
    one window to every flat beside it."""
    out = []
    wide = [HX - GAP_W / 2.0, PAIR_X[2] - PAIR_W / 2.0 - GAP_W / 2.0,
            PAIR_X[1] + PAIR_W / 2.0 + GAP_W / 2.0]
    wide = wide + [-x for x in reversed(wide)]
    for f, z in enumerate(FLOORS):
        out += [(_wide(f), x, z + SILL) for x in wide]
        # seen from the yard the +X stack of a pair is on the left
        out += [("bal_a" if (i + f) % 2 else "bal_b", p - s, z + BAL_SILL)
                for p in PAIR_X for i, s in enumerate(STACK_X)]
    return out


SIDE_ITEMS = [(_wide(f), SIDE_W / 2.0, z + SILL) for f, z in enumerate(FLOORS)]
BALC_SLAB, BALC_H = 0.16, 1.05  # a balcony's slab, and its front over the floor
TRAY_W = 3.22                   # a balcony between its side walls

# --------------------------------------------------------------- atlas bands
BASE_Y0, BASE_H = 4.0, Z_BAND * VPPM
REN_Y0, REN_P, REN_PAD, REN_FADE = 200, 144, 12, 24     # whole pixels
ROOF_Y0, ROOF_H = 364.0, 258.0
SLOPE = 5.22 / np.cos(np.radians(30.0))                 # the main slope, metres
ROOF_PPM = ROOF_H / SLOPE
FASC_Y0, FASC_H = 630.0, EAVE_T * PPM
GUTTER_PX = 8.0
PIPE_STRIP = (FASC_Y0 + FASC_H - 1 - GUTTER_PX / 2.0 - 2.5,
              FASC_Y0 + FASC_H - 1 - GUTTER_PX / 2.0 + 2.5)
BARGE_Y0, BARGE_H = 657.0, 16.0
UNI, UNI2 = 682.0, 859.0

ITEM_ORIGIN = {
    "entrance": (6.0, UNI), "bal_a": (148.0, UNI), "bal_b": (313.0, UNI),
    "win_a": (478.0, UNI), "win_b": (585.0, UNI), "win_c": (692.0, UNI),
    "stair": (818.0, UNI), "round": (918.0, UNI), "win_d": (803.0, UNI2),
    "win_e": (908.0, UNI2),
}
PPM3 = 13.0
Z_FAR = 12.40
FAR = {                         # name -> (x, y, w, h) px: whole elevations
    "end": (6.0, UNI2, END_W[1] * PPM3, Z_EAVE * PPM3),
    "bay": (86.0, UNI2, BAY_W * PPM3, Z_FAR * PPM3),
    "mid": (188.0, UNI2, MID_W / 2.0 * PPM3, Z_EAVE * PPM3),
    "side": (290.0, UNI2, SIDE_W * PPM3, Z_EAVE * PPM3),
    "gap": (422.0, UNI2, GAP_W * PPM3, Z_EAVE * PPM3),
    "stack": (471.0, UNI2, PAIR_W * PPM3, Z_FAR * PPM3),
    "tone": (572.0, UNI2, 1.0 * PPM3, Z_FAR * PPM3),    # the bare wall, both colours
}
FAR_BLEED = 3
FRONT = (591.0, UNI2, TRAY_W * PPM, (BALC_SLAB + BALC_H) * PPM)
TOP_PPM = 32.0                  # a balcony from above, for LOD2's boxes
BALC_TOP = (591.0, 946.0, TRAY_W * TOP_PPM, 1.23 * TOP_PPM)
LOUVRE = (918.0, 762.0, 1.40 * PPM, 0.80 * PPM)
FLOOR = DF.Floor(478.0, 794.0, OPENINGS["entrance"][0], REVEAL_DEPTH["entrance"])
PATCHES = {name: (604.0 + 20.0 * (i % 10), 794.0 + 20.0 * (i // 10), 12.0, 12.0)
           for i, name in enumerate((
               "reveal", "soffit", "slab", "post", "canopy_under", "cap", "metal", "sill",
               "rail", "pave", "guard", "blank", "inner", "ceiling", "vent"))}


def item_size_px(kind):
    w, h, cs, cb, ct = OPENINGS[kind]
    return (w + 2.0 * cs) * PPM, (h + cb + ct) * PPM


# -------------------------------------------------------------- material ids
ID_BLANK, ID_BASE, ID_RENDER, ID_SMOOTH, ID_ROOF, ID_TRIM = 0, 1, 2, 3, 4, 5
ID_SASH, ID_GLASS, ID_DOOR, ID_METAL, ID_CONC, ID_FRONT = 6, 7, 8, 9, 10, 11
ID_HANDLE, ID_GAP, ID_FLOOR = 12, 13, 14
SURFACE = {
    ID_BLANK: (0.95, 0.0), ID_BASE: (0.88, 0.0), ID_RENDER: (0.90, 0.0),
    ID_SMOOTH: (0.78, 0.0), ID_ROOF: (0.78, 0.0), ID_TRIM: (0.58, 0.0),
    ID_SASH: (0.42, 0.0), ID_GLASS: (0.08, 0.0), ID_DOOR: (0.46, 0.0),
    ID_METAL: (0.46, 0.0), ID_CONC: (0.86, 0.0), ID_FRONT: (0.52, 0.0),
    ID_HANDLE: (0.32, 0.80), ID_GAP: (0.95, 0.0), ID_FLOOR: DF.SURFACE,
}

# ------------------------------------------------------------------ palettes
ORANGE, ORANGE_DEEP = (184, 98, 64), (172, 88, 60)
VARIANTS = {
    "pink": {"wall": (206, 160, 147), "roof": ORANGE, "front": (62, 71, 71),
             "door": (128, 86, 54)},
    "warm_yellow": {"wall": (226, 199, 140), "roof": ORANGE_DEEP, "front": (78, 68, 61),
                    "door": (112, 74, 48)},
    "peach_cream": {"wall": (228, 204, 176), "roof": ORANGE, "front": (68, 72, 77),
                    "door": (122, 82, 52)},
    "pale_green": {"wall": (176, 189, 160), "roof": ORANGE_DEEP, "front": (58, 68, 61),
                   "door": (120, 82, 54)},
}
DEFAULT_VARIANT = "pink"
FIXED = {
    ID_GLASS: glazing.BASE, ID_BASE: (152, 147, 138), ID_SMOOTH: (224, 221, 212),
    ID_TRIM: (220, 217, 208), ID_SASH: (222, 220, 213), ID_CONC: (178, 175, 167),
    ID_METAL: (176, 175, 169), ID_HANDLE: (160, 156, 146), ID_BLANK: (52, 52, 52),
    ID_GAP: (34, 32, 30), ID_FLOOR: DF.COLOUR,
}
BAND_IDS = {
    "BASE": ((0, 171), {ID_BASE, ID_SMOOTH}),
    "RENDER": ((177, 355), {ID_RENDER}),
    "ROOF": ((362, 624), {ID_ROOF}),
    "FASCIA": ((628, 651), {ID_TRIM, ID_METAL}),
    "BARGE": ((655, 675), {ID_TRIM, ID_METAL}),
}

# --------------------------------------------------------------- relief, metres
SURROUND_H, SILL_H, SASH_H = 0.015, 0.035, 0.012
SASH_W = 0.045
GUTTER_R = 0.065
TILES_U, TILE_COURSES = 48, 18  # 0.333 m wide, 0.33 m to a course
TILE_ROLL, TILE_STEP = 0.028, 0.020
RIDGE_PX = 8.0                  # the ridge tile's share of each slope


def m(v):
    """Metres -> pixels."""
    return v * PPM


# =================================================================== bands
def paint_base(c):
    """The ground storey's grey render: smooth, a drip profile at its top."""
    top = BASE_Y0 + BASE_H
    c.paint(0, ATLAS, BASE_Y0 - 3, top + 3, ID_BASE, 1.0, 1.0, height=0.0)
    sy, sx = c.sl(0, ATLAS, BASE_Y0 - 3, top + 3)
    c.shade[sy, sx] = 1.0 + 0.014 * atlas.noise(c, 21, 0.8)[sy, sx] \
        + 0.022 * atlas.noise(c, 24, 26.0)[sy, sx]
    c.height[sy, sx] = 0.0005 * atlas.noise(c, 22, 0.9)[sy, sx]
    # the white moulding the coloured render stands on
    c.paint(0, ATLAS, top - 4.5, top + 3, ID_SMOOTH, 1.0, 1.0, height=0.030)
    c.mul(0, ATLAS, top - 6.0, top - 4.5, 0.80, ao=0.80)


def paint_render(c):
    """Smooth render: a fine float grain and long, faint streaks where rain
    runs. Painted REN_FADE rows below its period too, for close_render()."""
    a, b = REN_Y0 - REN_FADE, REN_Y0 + REN_P + REN_PAD
    c.paint(0, ATLAS, a, b, ID_RENDER, 1.0, 1.0)
    sy, sx = c.sl(0, ATLAS, a, b)
    grain = atlas.noise(c, 21, 0.8)[sy, sx]
    c.height[sy, sx] = 0.0005 * atlas.noise(c, 22, 0.9)[sy, sx]
    c.shade[sy, sx] = 1.0 + 0.010 * grain + 0.016 * atlas.noise(c, 24, 30.0)[sy, sx]
    streak = atlas.smoothstep(1.1, 2.8, atlas.noise(c, 25, 2.6, 22.0)[sy, sx])
    c.shade[sy, sx] *= 1.0 - 0.045 * streak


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
    """Concrete tile: a roll and a pan to each tile, eighteen courses down
    from the ridge tile. Heights are eased by the band's shorter V, so the
    laps' slopes stay true."""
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
    wave = np.where(t < 0.45, np.sin(np.pi * np.clip(t / 0.45, 0, 1)),
                    -0.35 * np.sin(np.pi * np.clip((t - 0.45) / 0.55, 0, 1)))
    height = TILE_ROLL * wave + TILE_STEP * ROOF_PPM / PPM * (1.0 - f)
    tone = 1.0 + 0.11 * (atlas.hash_unit(31, r, k) - 0.5)
    lap = f < 1.1 / cp
    shade = tone * np.where(lap, 0.74, 1.0 - 0.06 * atlas.smoothstep(0.80, 1.0, f))
    shade = shade * np.where(t >= 0.45, 0.94, 1.0)
    ao = np.where(lap, 0.76, np.where(t >= 0.45, 0.90, 1.0))
    ridge = v >= top
    w = (v - top) / RIDGE_PX
    shade = np.where(ridge, np.where(v < top + 1.0, 0.72, 1.0), shade)
    shade = np.where(ridge & ((X % 21.333) < 0.8), 0.78, shade)
    height = np.where(ridge, 0.03 + 0.04 * np.sqrt(np.clip(w, 0.0, 1.0)), height)
    c.shade[sy, sx], c.height[sy, sx] = shade, height
    c.ao[sy, sx] = np.where(ridge, 1.0, ao)


def paint_fascia(c):
    """The eave's edge: a white board with a half-round gutter on it."""
    y0, top = FASC_Y0, FASC_Y0 + FASC_H
    c.paint(0, ATLAS, y0 - 2, top + 2, ID_TRIM, 1.0, 1.0, height=0.0)
    c.paint(0, ATLAS, y0 - 2, y0 + 1, ID_TRIM, 0.88, 0.85)
    g0 = top - 1 - GUTTER_PX
    c.paint(0, ATLAS, g0, top + 2, ID_METAL, 1.0)
    sy, sx, Y, X = c.field(0, ATLAS, g0, top - 1)
    u = 2.0 * (Y - g0) / GUTTER_PX - 1.0
    c.height[sy, sx] = GUTTER_R * np.sqrt(np.clip(1.0 - u * u, 0.0, 1.0))
    hang = (X % 64.0) < 2.0
    c.shade[sy, sx] = np.where(hang, 0.82, 1.0)
    c.paint(0, ATLAS, g0, g0 + 1, ID_METAL, 0.80)
    c.paint(0, ATLAS, top - 1, top + 2, ID_METAL, 0.80, height=0.0)
    for k, f in enumerate((0.94, 0.88, 0.82)):
        c.mul(0, ATLAS, g0 - 3 + k, g0 - 2 + k, f, ao=0.88)


def paint_barge(c):
    """The verge: a wide white board, a narrower one on it, the sheet edge."""
    y0, h = BARGE_Y0, BARGE_H
    c.paint(0, ATLAS, y0 - 2, y0 + h + 2, ID_TRIM, 1.0, 1.0, height=0.0)
    c.bevel(0, ATLAS, y0 - 2, y0 + 9.0, 0.022, 0.8, axes="y")
    c.bevel(0, ATLAS, y0 + 9.0, y0 + 14.0, 0.044, 0.8, axes="y")
    c.mul(0, ATLAS, y0 + 8.2, y0 + 9.0, 0.80, ao=0.80)
    c.paint(0, ATLAS, y0 + 14.0, y0 + h + 2, ID_METAL, 0.95, 1.0, height=0.050)


# ================================================================ openings
def _sash(c, x0, x1, y0, y1, rows=(0.66,), f=m(SASH_W)):
    """One white casement: a frame round a pane crossed by thin bars at the
    heights *rows*, shares of the pane."""
    c.paint(x0, x1, y0, y1, ID_SASH, 1.0, 1.0)
    c.bevel(x0, x1, y0, y1, SASH_H, 1.0)
    c.paint(x0 + f, x1 - f, y0 + f, y1 - f, ID_GLASS, 1.0, 0.9, height=0.0)
    c.mul(x0 + f, x1 - f, y1 - f - 1, y1 - f, 0.82, ao=0.8)
    for r in rows:
        y = y0 + f + (y1 - y0 - 2 * f) * r
        c.paint(x0 + f, x1 - f, y - 0.9, y + 0.9, ID_SASH, 0.98, 1.0, height=0.008)


def _entrance(c, x0, y0, w, h):
    """The street door in its opening: an oak leaf with a tall pane, a side
    light each side and a transom light over all three, in white frames."""
    fr = m(0.05)
    c.paint(x0, x0 + w, y0, y0 + h, ID_SASH, 0.98, 0.95, height=0.0)
    lx0, lx1 = x0 + (w - m(LEAF_W)) / 2.0, x0 + (w + m(LEAF_W)) / 2.0
    head = y0 + m(LEAF_H)

    def pane(a, b, z0, z1):
        c.paint(a, b, z0, z1, ID_GLASS, 1.0, 0.9, height=0.0)
        c.mul(a, b, z1 - 1, z1, 0.82, ao=0.8)
    for a, b in ((x0 + fr, lx0 - 0.7 * fr), (lx1 + 0.7 * fr, x0 + w - fr)):
        pane(a, b, y0 + m(0.55), head - 2.0 * fr)
        c.lift(a, b, y0 + m(0.12), y0 + m(0.48), -0.008)
        c.mul(a, b, y0 + m(0.48) - 1, y0 + m(0.48), 0.80, ao=0.85)
    pane(x0 + fr, x0 + w - fr, head + fr, y0 + h - fr)
    c.paint(lx0, lx1, y0, head, ID_DOOR, 1.0, 1.0)
    c.bevel(lx0, lx1, y0 + 1, head, 0.018, 1.0)
    for a, b, p, q in ((lx0 - 0.6, lx0 + 0.3, y0, head), (lx1 - 0.3, lx1 + 0.6, y0, head),
                       (lx0, lx1, head - 0.4, head + 0.6)):
        c.mul(a, b, p, q, 0.55, ao=0.7)
    pane(lx0 + m(0.16), lx1 - m(0.16), y0 + m(0.35), head - m(0.16))
    c.paint(lx0 + 2, lx1 - 2, y0 + 2, y0 + m(0.20), ID_HANDLE, 0.80, 0.95, height=0.020)
    c.paint(lx1 - m(0.11), lx1 - m(0.07), y0 + m(0.80), y0 + m(1.35), ID_HANDLE, 1.0, 1.0,
            height=0.045)
    c.paint(x0, x0 + w, y0, y0 + 1.5, ID_METAL, 0.72, 0.7, height=0.0)


def _balcony_unit(c, x0, y0, w, h):
    """A balcony door and the window beside it in one white frame, a boarded
    panel under the window."""
    c.paint(x0, x0 + w, y0, y0 + h, ID_SASH, 0.96, 1.0, height=0.0)
    xd = x0 + m(BAL_DOOR)
    _sash(c, x0, xd, y0, y0 + h, rows=(0.70,), f=m(0.075))
    c.paint(x0 + m(0.075), xd - m(0.075), y0 + m(0.075), y0 + m(0.45), ID_SASH, 0.95, 0.95,
            height=0.002)
    zs = y0 + m(0.72)
    mid = (xd + x0 + w) / 2.0
    _sash(c, xd, mid, zs, y0 + h, rows=(0.55,))
    _sash(c, mid, x0 + w, zs, y0 + h, rows=(0.55,))
    c.paint(xd, x0 + w, zs - 2.5, zs, ID_METAL, 1.0, 1.0, height=0.02)
    c.mul(xd, x0 + w, zs - 3.5, zs - 2.5, 0.80, ao=0.85)
    for k in range(1, 9):
        x = xd + (x0 + w - xd) * k / 9.0
        c.mul(x - 0.4, x + 0.4, y0 + 1, zs - 3.5, 0.84, ao=0.88)
    c.paint(xd - m(0.075), xd - m(0.04), y0 + m(0.95), y0 + m(1.08), ID_HANDLE, 0.9, 1.0,
            height=0.03)


def paint_opening(c, kind):
    """One opening's region: its white surround, sheet sill, and what closes
    it."""
    x0, y0 = ITEM_ORIGIN[kind]
    w, h, cs, cb, ct = OPENINGS[kind]
    rw, rh = item_size_px(kind)
    ox0, ox1 = x0 + m(cs), x0 + m(cs + w)
    oy0, oy1 = y0 + m(cb), y0 + m(cb + h)
    top = y0 + rh
    c.paint(x0 - 2, x0 + rw + 2, y0 - 2, top + 2, ID_SMOOTH, 1.0, 1.0, height=0.0)
    if kind == "round":
        cx, cy, r = x0 + rw / 2.0, y0 + rh / 2.0, m(w) / 2.0
        c.disc(cx, cy, r + 1.0, ID_SMOOTH, 0.84, 0.82)
        c.disc(cx, cy, r, ID_SASH, 1.0, 1.0)
        c.disc(cx, cy, r - m(SASH_W), ID_GLASS, 1.0, 0.9)
        c.paint(cx - 1.0, cx + 1.0, cy - r + 2, cy + r - 2, ID_SASH, 0.98, 1.0)
        c.paint(cx - r + 2, cx + r - 2, cy - 1.0, cy + 1.0, ID_SASH, 0.98, 1.0)
        return
    c.bevel(x0, x0 + rw, y0, top, SURROUND_H, 0.8)
    for a, b, p, q in ((x0 - 2, x0 + 0.7, y0 - 2, top + 2),
                       (x0 + rw - 0.7, x0 + rw + 2, y0 - 2, top + 2),
                       (x0 - 2, x0 + rw + 2, top - 0.7, top + 2)):
        c.mul(a, b, p, q, 0.90, ao=0.88)
    c.mul(ox0, ox1, oy1, oy1 + 1, 0.86, ao=0.80)
    if cb > 0:
        c.paint(x0 - 2, x0 + rw + 2, y0 - 2, oy0, ID_METAL, 1.0)
        c.bevel(x0, x0 + rw, y0, oy0, SILL_H, 1.0)
        c.paint(x0 - 2, x0 + rw + 2, y0 - 2, y0 + 1, ID_METAL, 0.78, 0.8)
    if kind == "entrance":
        _entrance(c, ox0, oy0, m(w), m(h))
    elif kind.startswith("bal"):
        _balcony_unit(c, ox0, oy0, m(w), m(h))
    else:
        mx = (ox0 + ox1) / 2.0
        rows = (0.34, 0.67) if kind == "stair" else (0.66,)
        _sash(c, ox0, mx, oy0, oy1, rows)
        _sash(c, mx, ox1, oy0, oy1, rows)


def paint_front(c):
    """The balcony's front: the slab's pale edge, a shadow joint, three dark
    panels between slim pale posts, and the rail over them."""
    x, y, w, h = FRONT
    s, rail = m(BALC_SLAB), m(0.06)
    c.paint(x - 2, x + w + 2, y - 2, y + h + 2, ID_FRONT, 1.0, 1.0, height=0.0)
    c.paint(x - 2, x + w + 2, y - 2, y + s, ID_CONC, 1.08, 1.0, height=0.0)
    c.paint(x - 2, x + w + 2, y + s, y + s + m(0.05), ID_GAP, 1.4, 0.6, height=-0.010)
    for k in range(4):
        a = x + (w - m(0.05)) * k / 3.0
        c.paint(a - (2 if k == 0 else 0), a + m(0.05) + (2 if k == 3 else 0), y + s,
                y + h, ID_METAL, 1.0, 1.0, height=0.015)
    c.paint(x - 2, x + w + 2, y + h - rail, y + h + 2, ID_METAL, 1.06, 1.0, height=0.025)
    c.mul(x - 2, x + w + 2, y + h - rail - 1.2, y + h - rail, 0.80, ao=0.82)


def paint_balcony_top(c):
    """What shows over a front from above, for the tier that builds a balcony
    as a box: the rail at the region's foot, the floor behind it in shade."""
    x, y, w, h = BALC_TOP
    c.paint(x - 2, x + w + 2, y - 2, y + h + 2, ID_CONC, 0.60, 0.55, height=0.0)
    c.paint(x - 2, x + w + 2, y - 2, y + 2.0, ID_METAL, 1.0, 1.0, height=0.0)
    c.paint(x - 2, x + w + 2, y + h - 10, y + h + 2, ID_SASH, 0.50, 0.50, height=0.0)


def paint_louvre(c):
    """A roof fan housing's side: sheet, with a louvred outlet."""
    x, y, w, h = LOUVRE
    c.paint(x - 2, x + w + 2, y - 2, y + h + 2, ID_METAL, 0.92, 1.0, height=0.0)
    a, b, n = x + m(0.18), x + w - m(0.18), 7
    p, q = y + m(0.30), y + h - m(0.08)
    for k in range(n):
        z = p + (q - p) * k / n
        c.paint(a, b, z, z + (q - p) / n * 0.5, ID_GAP, 1.6, 0.6, height=-0.012)


def paint_patches(c):
    atlas.paint_patches(c, PATCHES, {
        "reveal": (ID_SMOOTH, 0.84, 0.74), "soffit": (ID_TRIM, 0.92, 0.80),
        "slab": (ID_CONC, 0.94, 0.75), "post": (ID_TRIM, 0.98, 1.0),
        "canopy_under": (ID_TRIM, 0.90, 0.75), "cap": (ID_METAL, 1.0, 1.0),
        "metal": (ID_METAL, 0.92, 1.0), "sill": (ID_METAL, 0.96, 0.85),
        "rail": (ID_METAL, 1.04, 1.0), "pave": (ID_CONC, 0.80, 0.70),
        "guard": (ID_ROOF, 0.72, 0.95),
        "blank": (ID_BLANK, 1.0, 0.5), "inner": (ID_FRONT, 1.05, 0.80),
        "ceiling": (ID_TRIM, 0.80, 0.62), "vent": (ID_METAL, 0.80, 0.95)})


# ================================================================== checks
def check_regions():
    rects = {k: ITEM_ORIGIN[k] + item_size_px(k) for k in OPENINGS}
    rects.update(PATCHES)
    rects.update({"far_" + k: r for k, r in FAR.items()})
    rects.update({"front": FRONT, "balcony_top": BALC_TOP, "floor": FLOOR.rect,
                  "louvre": LOUVRE})
    bad = atlas.region_problems(rects, ATLAS, bands_top=BARGE_Y0 + BARGE_H)
    names = sorted(FAR, key=lambda k: FAR[k][0])
    for a, b in zip(names, names[1:]):
        if FAR[b][0] - FAR[a][0] - FAR[a][2] < 2 * FAR_BLEED:
            bad.append("far_%s and far_%s bleed into each other" % (a, b))
    if (Z_EAVE - Z_FOLD) * VPPM > REN_P + REN_PAD - 1:
        bad.append("the top storey outgrows the render band")
    if bad:
        raise ValueError("atlas layout: " + "; ".join(bad))


def weather(c):
    """Where the weather goes; scripts/weathering.py says what it looks like.
    RENDER repeats up the wall every storey, so it only takes noise."""
    w = weathering.Weather(c, clean=(ID_GLASS,), steel=(ID_METAL,))
    w.grime(0.025)
    w.fade((ID_RENDER, ID_TRIM, ID_SASH), amount=0.06)
    w.wash((ID_RENDER, ID_BASE), amount=0.006)
    w.plinth(0, ATLAS, BASE_Y0, BASE_Y0 + BASE_H - 5, (ID_BASE,), ppm=VPPM)
    w.roof(0, ATLAS, ROOF_Y0, ROOF_H, SLOPE, (ID_ROOF,))
    g0 = FASC_Y0 + FASC_H - 1 - GUTTER_PX
    w.runs(0, ATLAS, FASC_Y0 - 2, g0, (ID_TRIM,), 0.15, fall=6.0, lo=0.4, hi=1.6)
    w.add("D", 0, ATLAS, g0, g0 + 4, lambda Y, X, nz: 0.06 + 0.10 * nz("blotch"), (ID_METAL,))
    x, y, rw, rh = FRONT
    w.runs(x - 2, x + rw + 2, y - 2, y + m(BALC_SLAB), (ID_CONC,), 0.26, fall=8.0)
    for kind, (wd, h, cs, cb, _ct) in OPENINGS.items():
        x0, yb = ITEM_ORIGIN[kind]
        rw, rh = item_size_px(kind)
        ox0, ox1 = x0 + m(cs), x0 + m(cs + wd)
        oy0, oy1 = yb + m(cb), yb + m(cb + h)
        if kind == "entrance":
            w.door(ox0, ox1, oy0, oy1, (ID_DOOR, ID_SASH),
                   handle=((ox0 + ox1) / 2.0 + m(0.41), oy0 + m(1.05)))
            w.splash(x0 - 2, x0 + rw + 2, yb, yb + rh, (ID_SMOOTH,))
        elif kind != "round":
            w.window(x0, yb, rw, rh, oy0, oy1, m(0.05), (ID_SMOOTH, ID_METAL), (ID_SASH,))
    DF.weather(w, FLOOR, ID_FLOOR)
    return w


# ================================================================ resolving
def paint(ss=atlas.SS):
    """Paint once: ids, shade, AO and height. Colour comes later, per variant."""
    check_regions()
    c = atlas.Canvas(ATLAS, ss, PPM)
    for fn in (paint_base, paint_render, paint_roof, paint_fascia, paint_barge):
        fn(c)
    c.check_bands(BAND_IDS)
    for kind in OPENINGS:
        paint_opening(c, kind)
    paint_front(c)
    paint_balcony_top(c)
    paint_louvre(c)
    for x, y, w, h in FAR.values():               # claimed; far_walls() fills them
        c.paint(x - FAR_BLEED, x + w + FAR_BLEED, y - FAR_BLEED, y + h + FAR_BLEED,
                ID_BLANK, 1.0, 1.0, height=0.0)
    DF.paint(c, FLOOR, ID_FLOOR)
    paint_patches(c)

    c.shade *= 1.0 + 0.016 * atlas.noise(c, 3, 40.0) + 0.010 * atlas.noise(c, 4, 8.0)
    upright = c.mid == ID_DOOR
    c.shade[upright] *= 1.0 + 0.07 * atlas.noise(c, 10, 0.35, 60.0)[upright]
    mineral = np.isin(c.mid, (ID_CONC, ID_ROOF))
    pores = atlas.noise(c, 9, 0.8)
    c.shade[mineral] *= 1.0 + 0.025 * pores[mineral]
    DF.grain(c, ID_FLOOR, pores)
    weather(c)
    close_render(c)
    c.pad()
    return c


# ============================================================ the far walls
def _far_layout(name):
    """(rect, atlas x, atlas y, px per metre along s, up z, gain, turned over)
    for each piece of one far elevation, back to front; metres from its lower
    left as seen from outside. The gain is the lasting occlusion that LOD2's
    own geometry casts, for the pieces it stands in front of."""
    x, _y, w, _h = FAR[name]
    wd = w / PPM3
    out = []

    def wall(s0, s1, gain=1.0):
        zs = (0.0, Z_BAND, Z_FOLD, Z_GABLE if name != "stack" else Z_PED, 13.0)
        for k in range(4):
            y0 = BASE_Y0 if k == 0 else REN_Y0
            out.append(((s0, s1, zs[k], zs[k + 1]), 40.0 + s0 * PPM, y0, PPM, VPPM,
                        gain if zs[k] < Z_PED - 0.01 else 1.0, False))

    def item(kind, s, z, flip=False, gain=1.0):
        ow, oh, cs, cb, ct = OPENINGS[kind]
        r = (s - ow / 2.0 - cs, s + ow / 2.0 + cs, z - cb, z + oh + ct)
        out.append((r,) + ITEM_ORIGIN[kind] + (PPM, PPM, gain, flip))
    wall(-1.0, wd + 1.0)
    if name in ("end", "mid", "bay"):
        xs = {"end": (0.25 * wd, 0.75 * wd), "mid": MID_X,
              "bay": (wd / 2.0 - BAY_WIN, wd / 2.0 + BAY_WIN)}[name]
        for f, z in enumerate(FLOORS):
            for i, s in zip(PICKS[name], xs):
                item(_pick(i, f), s, z + SILL)
    if name == "bay":
        item("entrance", wd / 2.0, 0.0)
        item("round", wd / 2.0, ROUND_Z)
        for z in STAIR_SILLS:
            item("stair", wd / 2.0, z)
    elif name in ("side", "gap"):
        for f, z in enumerate(FLOORS):
            item(_wide(f), wd / 2.0, z + SILL)
    elif name == "stack":
        wall(0.02, wd - 0.02, 0.42)
        for i, sx in enumerate(STACK_X):
            s = wd / 2.0 + sx
            for f, z in enumerate(FLOORS):
                item("bal_a" if (i + f) % 2 else "bal_b", s, z + BAL_SILL,
                     balcony_flip(i), 0.42)
                fx, fy, fw, _fh = FRONT
                out.append(((s - TRAY_W / 2.0, s + TRAY_W / 2.0, z - BALC_SLAB, z + BALC_H),
                            fx, fy, PPM, PPM, 1.0, False))
        for fin in FIN_X:
            s = wd / 2.0 + fin
            zs = (0.0, Z_BAND, Z_FOLD, Z_PED)
            for k in range(3):
                out.append(((s - FIN_T / 2.0, s + FIN_T / 2.0, zs[k], zs[k + 1]), 700.0,
                            BASE_Y0 if k == 0 else REN_Y0, PPM, VPPM, 1.0, False))
    return out


def balcony_flip(i):
    """A pair's two balcony units are mirrored, the doors toward the middle."""
    return i == 0


def far_walls(a, kind):
    """Fill FAR in the finished map *a* (V-up, 0-255): "albedo" and "emission"
    averaged in linear light, "orm" as it is, "normal" left flat."""
    n = 8
    light = kind in ("albedo", "emission")
    src = atlas.srgb_to_linear(a) if light else np.asarray(a, np.float32)
    for name, (x, y, w, h) in FAR.items():
        x0, x1 = int(np.floor(x - FAR_BLEED)), int(np.ceil(x + w + FAR_BLEED))
        y0, y1 = int(np.floor(y - FAR_BLEED)), min(ATLAS, int(np.ceil(y + h + FAR_BLEED)))
        px = x0 + (np.arange((x1 - x0) * n) + 0.5) / n
        py = y0 + (np.arange((y1 - y0) * n) + 0.5) / n
        s, z = np.meshgrid((px - x) / PPM3, np.maximum((py - y) / PPM3, 0.001))
        s = np.clip(s, 0.03, w / PPM3 - 0.03) if name == "stack" else s
        val = np.zeros(s.shape + (3,), np.float32)
        for (s0, s1, z0, z1), ax, ay, pu, pv, gain, flip in _far_layout(name):
            hit = (s >= s0) & (s < s1) & (z >= z0) & (z < z1)
            ds = (s1 - s[hit]) if flip else (s[hit] - s0)
            u = np.floor(ax + ds * pu).astype(int) % ATLAS
            v = np.clip(np.floor(ay + (z[hit] - z0) * pv).astype(int), 0, ATLAS - 1)
            if ay == REN_Y0:                      # nothing past the band's gutter
                v = np.minimum(v, REN_Y0 + REN_P + REN_PAD - 2)
            got = src[v, u]
            if kind == "orm":
                got = got * np.array([0.35 + 0.65 * gain, 1.0, 1.0], np.float32)
            elif kind == "albedo":
                got = got * gain
            val[hit] = got
        val = val.reshape(y1 - y0, n, x1 - x0, n, 3).mean(axis=(1, 3))
        a[y0:y1, x0:x1] = atlas.linear_to_srgb(val) if light else val
    return a


def lut(variant):
    pal = VARIANTS[variant]
    t = np.zeros((256, 3), np.float32)
    for i, col in FIXED.items():
        t[i] = col
    t[ID_RENDER], t[ID_ROOF] = pal["wall"], pal["roof"]
    t[ID_FRONT], t[ID_DOOR] = pal["front"], pal["door"]
    return t


def export(out_dir, ss=atlas.SS):
    os.makedirs(out_dir, exist_ok=True)
    c = paint(ss)
    cav = atlas.cavity(c, radius_px=1.5, depth_m=0.012)
    c.weather.dust(cav, (ID_BASE, ID_ROOF), 0.10)
    rough = 0.04 * atlas.noise(c, 13, 20.0)
    path = os.path.join(out_dir, ASSET)
    merge = 4                   # a window's two casements show one room
    night = glazing.night_rooms(atlas.coverage(c, ID_GLASS) > 0,
                                atlas.emission(c, ID_GLASS), merge)
    written = [
        atlas.save(far_walls(atlas.orm(c, SURFACE, rough, 0.5 * cav), "orm"),
                   path + "_orm.png"),
        atlas.save(atlas.normal_map(c, flat_ids=(ID_GLASS,)), path + "_normal.png"),
        atlas.save(far_walls(night, "emission"), path + "_emission.png")]
    glass = atlas.coverage(c, ID_GLASS) >= 0.5
    for v in VARIANTS:
        rgb = glazing.rooms(glass, atlas.albedo(c, lut(v), grime=0.22 * cav), merge=merge)
        written.append(atlas.save(far_walls(rgb, "albedo"), "%s_albedo_%s.png" % (path, v)))
    return written


if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    if len(sys.argv) > 1 and sys.argv[1] == "export":
        for p in export(os.path.join(here, "export")):
            print(p)
    else:
        print(__doc__)
