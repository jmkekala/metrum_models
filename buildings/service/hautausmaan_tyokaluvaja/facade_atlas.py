# SPDX-License-Identifier: GPL-3.0-or-later

"""Texture set of hautausmaan_tyokaluvaja, and the numbers its mesh shares.

    python3 facade_atlas.py export

writes export/: an albedo per colour, and one ORM, normal map and emission
mask for all of them. build.py imports this module, so the layout, the walls
and their openings are stated here once.

Build frame: x along the front, y back from it, both from the shed's middle;
z up from the ground.

The sheet. The shed is small, so nothing repeats: each wall is one picture
from the ground to the roof's underside, its openings painted in place, and
each roof slope is another. A tier that cuts an opening back samples the same
picture as one that leaves it flat. Then the roof's edges and undersides, the
door's floor slab and flat patches. The colours are those of the parish church
the shed stands behind, under the same four names.
"""

import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "scripts"))
import atlas  # noqa: E402
import door_floor as DF  # noqa: E402
import glazing  # noqa: E402
import mill_kit as MK  # noqa: E402
import weathering  # noqa: E402
from mill_kit import ATLAS, PAD, PPM, bled, size  # noqa: E402,F401

ASSET = "hautausmaan_tyokaluvaja"

# =================================================================== the shed
HX, HY = 2.50, 3.00                             # half its width and depth, over the walls
Z1 = 2.75                                       # the walls' top, where the roof's underside meets them
TAN = 1.0                                       # the roof's pitch, 45 degrees
APEX = Z1 + HX * TAN                            # the gables' top
EAVE, VERGE = 0.35, 0.30                        # the overhangs, level
ROOF_T = 0.18                                   # the roof's thickness, upright
PLINTH = 0.42

LEAF_W, LEAF_H = 1.90, 2.15                     # the pair, clear
FRAME = 0.07
DOOR_D, WIN_D, VENT_D = 0.18, 0.15, 0.08        # the reveals
BAND = 0.11                                     # the smooth render round an opening
SILL = 0.07                                     # a window's sheet sill
LIGHTS = (4, 4)                                 # a window's lights, across and up

# wall -> (its plan ends, [(opening, s of its middle, z, width, height)]):
# walked anticlockwise, s from the first end
WALLS = {
    "front": ((-HX, -HY), (HX, -HY), [("door", HX, 0.0, LEAF_W + 2 * FRAME, LEAF_H + FRAME),
                                          ("vent_f", HX, 3.35, 0.46, 0.62)]),
    "right": ((HX, -HY), (HX, HY), [("win_r", HY, 1.05, 0.96, 0.96)]),
    "rear": ((HX, HY), (-HX, HY), [("vent_r", HX, 3.35, 0.46, 0.62)]),
    "left": ((-HX, HY), (-HX, -HY), [("win_l", HY, 1.05, 0.96, 0.96)]),
}
DEPTH = {"door": DOOR_D, "win_r": WIN_D, "win_l": WIN_D, "vent_f": VENT_D, "vent_r": VENT_D}

COS = 1.0 / math.hypot(1.0, TAN)
RUN = HX + EAVE                                 # a slope's reach in plan
SLOPE = RUN / COS                               # and its length
LONG = 2 * (HY + VERGE)
TAILS = [-2.70 + 0.90 * i for i in range(7)]    # the rafters' tails under an eave
TAIL_W, TAIL_H = 0.09, 0.11

# ---------------------------------------------------------------- materials
ID_STONE, ID_RENDER, ID_SMOOTH, ID_SHEET, ID_TAR, ID_SASH, ID_IRON, ID_TRIM, ID_MORTAR, ID_WARM = range(10, 20)
SURFACE = {
    ID_STONE: (0.84, 0.0), ID_RENDER: (0.92, 0.0), ID_SMOOTH: (0.85, 0.0), ID_SHEET: (0.62, 0.0),
    ID_TAR: (0.72, 0.0), ID_SASH: (0.52, 0.0), ID_IRON: (0.58, 0.45), ID_TRIM: (0.72, 0.0),
    ID_MORTAR: (0.93, 0.0), ID_WARM: (0.84, 0.0),
}
FIXED = {ID_STONE: (116, 114, 110), ID_WARM: (122, 111, 104), ID_MORTAR: (164, 160, 150), ID_SASH: (176, 176, 167), ID_IRON: (47, 45, 43),
         ID_TRIM: (150, 143, 130), MK.ID_GLASS: glazing.BASE}
PAINTED = {ID_RENDER: "wall", ID_SMOOTH: "smooth", ID_SHEET: "roof", ID_TAR: "tar"}

VARIANTS = {
    "white": {"wall": (224, 221, 211), "smooth": (232, 229, 220), "roof": (76, 62, 52), "tar": (50, 41, 34)},
    "cream": {"wall": (218, 203, 168), "smooth": (230, 222, 202), "roof": (52, 52, 53), "tar": (39, 46, 41)},
    "pale_apricot": {"wall": (214, 180, 147), "smooth": (229, 214, 194), "roof": (112, 63, 49),
                     "tar": (49, 39, 33)},
    "light_grey": {"wall": (166, 167, 163), "smooth": (214, 213, 206), "roof": (99, 125, 111),
                   "tar": (37, 46, 42)},
}
DEFAULT_VARIANT = "white"
# mill_kit's own painted ids, which this sheet does not use, need a name in every palette
PALETTES = {v: {**dict.fromkeys(("edge", "sign", "letter", "door", "rail", "clad", "foot"), p["tar"]), **p}
            for v, p in VARIANTS.items()}

# ==================================================================== layout
R, _y1 = MK.shelves([
    {"front": size(2 * HX, APEX), "rear": size(2 * HX, APEX)},
    {"right": size(2 * HY, Z1), "left": size(2 * HY, Z1)},
    {"slope_r": size(LONG, SLOPE), "slope_l": size(LONG, SLOPE)},
    {"eave": size(LONG, ROOF_T), "under_eave": size(LONG, EAVE / COS)},
    {"verge": size(SLOPE, ROOF_T), "under_verge": size(HX / COS, VERGE)}], 6.0)
_o = DEPTH["door"]
FLOOR = DF.Floor(664.0, 12.0, WALLS["front"][2][0][3], DOOR_D)
PATCHES = {n: (664.0 + 72 * (i % 4), 60.0 + 58.0 * (i // 4), 60.0, 46.0) for i, n in enumerate(
    ("reveal", "sill", "tail", "tail_end", "dark"))}
PATCH_SPEC = {"reveal": (ID_SMOOTH, 0.90, 0.80), "sill": (ID_SHEET, 1.0, 0.9), "tail": (ID_TRIM, 0.80, 0.70),
              "tail_end": (ID_TRIM, 0.98, 0.95), "dark": (MK.ID_DARK, 1.0, 0.6)}


def rect_px(wall, o, grow=(0.0, 0.0, 0.0, 0.0)):
    """Opening *o* in its wall's picture, x0, x1, y0, y1, grown by metres at
    its sides, below and above."""
    x, y, _w, _h, p = R[wall]
    _n, s, z, w, h = o
    a, b, lo, hi = grow
    return (x + (s - w / 2 - a) * p, x + (s + w / 2 + b) * p, y + (z - lo) * p, y + (z + h + hi) * p)


# ================================================================== painters
def stones(c, wall, seed):
    """The plinth: split granite in two uneven courses, set in lime mortar,
    their joints wandering a little."""
    x, y, w, _h, p = R[wall]
    a, b, lo, top = x - PAD, x + w + PAD, y - PAD, y + PLINTH * p
    sy, sx, Y, X = c.field(a, b, lo, top)
    wob = 0.9 * atlas.noise(c, seed + 1, 7.0)[sy, sx]
    v = Y - y + wob
    rs = np.random.RandomState(seed)

    def ends():                                 # a course's joints, stones 0.35 to 0.75 m long
        q = [-60.0]
        while q[-1] < w + 60:
            q.append(q[-1] + p * rs.uniform(0.34, 0.76))
        return np.array(q)
    split = (0.215 + 0.03 * np.sin((X - x) / 41.0 + seed)) * p
    k = (v >= split).astype(int)
    u = X - x + 0.7 * atlas.noise(c, seed + 2, 6.0)[sy, sx]
    d = np.full(Y.shape, 99.0, np.float32)
    tone = np.ones(Y.shape, np.float32)
    warm = np.zeros(Y.shape, bool)              # one stone in four is a warmer granite
    for row in (0, 1):
        q = ends()
        i = np.clip(np.searchsorted(q, u) - 1, 0, len(q) - 2)
        e = np.minimum(u - q[i], q[i + 1] - u)
        e = np.minimum(e, np.abs(v - split))
        if row:
            e = np.minimum(e, PLINTH * p - v + 0.8)
        on = k == row
        d = np.where(on, e, d)
        tone = np.where(on, 1.0 + 0.46 * (atlas.hash_unit(seed, row, i) - 0.5), tone)
        warm = np.where(on, atlas.hash_unit(seed + 5, row, i) < 0.26, warm)
    joint = d < 1.0
    c.mid[sy, sx] = np.where(joint, ID_MORTAR, np.where(warm, ID_WARM, ID_STONE))
    face = atlas.smoothstep(0.6, 3.4, d)
    rough = atlas.noise(c, seed + 3, 2.4)[sy, sx]
    c.shade[sy, sx] = np.where(joint, 0.95, tone * (0.90 + 0.10 * face) * (1.0 + 0.045 * rough))
    c.ao[sy, sx] = np.where(joint, 0.84, 0.86 + 0.14 * face)
    c.height[sy, sx] = np.where(joint, 0.0, 0.004 + 0.018 * face + 0.0022 * rough)


def wall(c, name, seed):
    """Lime render to the roof on its stone plinth, a drip where it stops."""
    r = x, y, _w, _h, p = R[name]
    a, b, lo, hi = bled(r)
    c.paint(a, b, y + PLINTH * p, hi, ID_RENDER, 1.0, 1.0, height=0.012)
    stones(c, name, seed)
    t = y + PLINTH * p
    c.mul(a, b, t - 1.4, t, 0.70, ao=0.70)
    if name in ("left", "right"):               # under the eave
        c.mul(a, b, hi - PAD - 5.0, hi, 0.95, ao=0.80)
    else:                                       # and along the verges
        sy, sx, Y, X = c.field(a, b, y + Z1 * p, hi)
        d = (y + APEX * p - np.abs(X - x - HX * p) * TAN - Y) * COS
        c.ao[sy, sx] = np.minimum(c.ao[sy, sx], 0.80 + 0.20 * atlas.smoothstep(0.0, 6.0, d))


def band(c, q, foot=None):
    """The smooth render round an opening *q*, from row *foot* if given."""
    x0, x1, y0, y1 = q
    e = BAND * PPM
    lo = y0 - e if foot is None else foot
    c.paint(x0 - e, x1 + e, lo, y1 + e, ID_SMOOTH, 1.0, 1.0)
    c.bevel(x0 - e, x1 + e, lo, y1 + e, 0.022, 0.8, base=0.012)
    for s in ((x0 - e, x0 - e + 0.7), (x1 + e - 0.7, x1 + e)):
        c.mul(*s, lo, y1 + e, 0.93, ao=0.9)


def paint_window(c, name, o):
    """A small-paned sash in its band, over a sheet sill."""
    q = x0, x1, y0, y1 = rect_px(name, o)
    band(c, q, foot=y0 - SILL * PPM)
    c.paint(x0 - 4.0, x1 + 4.0, y0 - SILL * PPM, y0, ID_SHEET, 1.0, 1.0)
    c.bevel(x0 - 4.0, x1 + 4.0, y0 - SILL * PPM, y0, 0.045, 1.0, base=0.012)
    c.mul(x0 - 4.0, x1 + 4.0, y0 - SILL * PPM - 1.6, y0 - SILL * PPM, 0.76, ao=0.72)
    c.paint(x0, x1, y0, y1, ID_SASH, 1.0, 1.0, height=0.022)
    f, (nx, ny) = 3.2, LIGHTS
    a0, a1, b0, b1 = x0 + f, x1 - f, y0 + f, y1 - f
    c.paint(a0, a1, b0, b1, MK.ID_GLASS, 1.0, 0.92, height=0.0)
    c.mul(a0, a1, b1 - 1.2, b1, 0.82, ao=0.8)
    for i in range(1, nx):                      # two casements, their meeting stile the wider
        g, t = a0 + (a1 - a0) * i / nx, 3.4 if 2 * i == nx else 1.7
        c.paint(g - t / 2, g + t / 2, b0, b1, ID_SASH, 0.96, 0.95, height=0.016)
        if t > 3:
            c.mul(g - 0.3, g + 0.3, b0, b1, 0.70)
    for j in range(1, ny):
        g = b0 + (b1 - b0) * j / ny
        c.paint(a0, a1, g - 0.85, g + 0.85, ID_SASH, 0.96, 0.95, height=0.016)


def paint_door(c):
    """The pair of tarred board leaves in a timber frame, on strap hinges."""
    o = WALLS["front"][2][0]
    q = x0, x1, y0, y1 = rect_px("front", o)
    p = PPM
    band(c, q, foot=y0 + PLINTH * p)
    c.paint(x0, x1, y0 - PAD, y1, ID_TAR, 0.84, 0.9, height=0.03)
    e, mid, top = FRAME * p, (x0 + x1) / 2, y0 + LEAF_H * p
    c.paint(x0 + e, x1 - e, y0 - PAD, top, ID_TAR, 1.0, 1.0, height=0.0)
    n = 7
    for leaf, (a, b) in enumerate(((x0 + e, mid), (mid, x1 - e))):
        for k in range(n):
            u, v = a + (b - a) * k / n, a + (b - a) * (k + 1) / n
            c.mul(u, v, y0 - PAD, top, 1.0 + 0.26 * (float(atlas.hash_unit(51, leaf, k)) - 0.5))
            c.bevel(u, v, y0 - PAD, top, 0.010, 1.0, axes="x")
            if k:
                c.paint(u - 0.45, u + 0.45, y0 - PAD, top, ID_TAR, 0.55, 0.75, height=-0.004)
    for u, v in ((x0 + e - 0.6, x0 + e + 0.5), (x1 - e - 0.5, x1 - e + 0.6)):
        c.mul(u, v, y0 - PAD, top, 0.45, ao=0.6)
    c.mul(x0 + e, x1 - e, top - 1.3, top, 0.50, ao=0.6)
    # the cover strip over the meeting edges, on the right leaf
    c.paint(mid - 1.0, mid + 3.0, y0 - PAD, top - 1, ID_TAR, 1.10, 1.0)
    c.bevel(mid - 1.0, mid + 3.0, y0 - PAD, top - 1, 0.028, 0.8, base=0.010, axes="x")
    c.mul(mid - 1.8, mid - 1.0, y0 - PAD, top - 1, 0.50, ao=0.6)
    for z in (0.36, 1.76):                      # the straps, tapering to a round end
        for hinge, s in ((x0 + e, 1.0), (x1 - e, -1.0)):
            y, far = y0 + z * p, 0.66 * p

            def strap(X, Y, hinge=hinge, s=s, y=y, far=far):
                t = (X - hinge) * s
                return (t >= -2.0) & (t <= far) & (np.abs(Y - y) <= 2.1 - 0.9 * np.clip(t, 0, far) / far)
            c.shape(min(hinge - 2, hinge - far), max(hinge + 2, hinge + far), y - 6, y - 2.0,
                    lambda X, Y, f=strap: f(X, Y + 1.2), shade=0.42)
            c.shape(min(hinge - 3, hinge - far), max(hinge + 3, hinge + far), y - 3, y + 3, strap, ID_IRON, 1.05, 1.0,
                    0.022)
            c.disc(hinge + s * far, y, 2.5, ID_IRON, 1.05, 1.0, height=0.022)
            c.paint(hinge - 1.6, hinge + 1.6, y - 3.4, y + 3.4, ID_IRON, 0.90, 1.0, height=0.034)
            for t in (0.12, 0.30, 0.48):
                c.disc(hinge + s * t * p, y, 0.8, ID_IRON, 1.45, 1.0, height=0.028)
    x, z = mid + 0.15 * p, y0 + 1.04 * p         # a ring on its plate, the keyhole under it
    c.paint(x - 2.4, x + 2.4, z - 9.0, z + 5.0, ID_IRON, 0.95, 1.0, height=0.018)
    c.disc(x, z - 1.0, 3.3, ID_IRON, 1.7, 1.0, inner=2.1, height=0.034)
    c.disc(x, z - 6.6, 0.8, MK.ID_DARK, 0.8, 0.6, height=0.010)


def paint_vent(c, name, o):
    """A louvre high in either gable, airing the shed from end to end:
    sloping boards in a frame."""
    q = x0, x1, y0, y1 = rect_px(name, o)
    band(c, q)
    c.paint(x0, x1, y0, y1, ID_TAR, 0.95, 0.95, height=0.02)
    a, b, lo, hi = x0 + 2.4, x1 - 2.4, y0 + 2.4, y1 - 2.4
    c.paint(a, b, lo, hi, MK.ID_DARK, 0.8, 0.5, height=-0.02)
    n = 6
    t = (hi - lo) / n
    for k in range(n):
        v = lo + k * t
        c.paint(a, b, v + 0.32 * t, v + t, ID_TAR, 0.95 + 0.12 * float(atlas.hash_unit(71, k)), 0.85, height=0.0)
        c.paint(a, b, v + 0.32 * t, v + 0.55 * t, ID_TAR, 1.18, 0.95, height=0.014)


def paint_slope(c, name, seed):
    """Standing-seam sheet, eleven trays of 0.60 m, a cross welt in each; the
    ridge's capping along its top and a folded edge down either verge."""
    r = x, y, w, h, p = R[name]
    a, b, lo, hi = bled(r)
    c.paint(a, b, lo, hi, ID_SHEET, 1.0, 1.0, height=0.0)
    sy, sx, Y, X = c.field(a, b, lo, hi)
    n = 11
    t = w / n
    k = np.clip(np.floor((X - x) / t), 0, n - 1).astype(np.int64)
    f = X - x - k * t
    d = np.where((k == 0) & (f < t / 2), 99.0, np.where((k == n - 1) & (f > t / 2), 99.0, np.minimum(f, t - f)))
    welt = h * (0.22 + 0.50 * atlas.hash_unit(seed, k))
    up = (Y - y > welt).astype(np.int64)
    e = np.abs(Y - y - welt)
    side = atlas.smoothstep(4.0, 1.2, d)
    c.shade[sy, sx] = (1.0 + 0.13 * (atlas.hash_unit(seed + 1, k, up) - 0.5)) * np.where(e < 0.8, 0.80, 1.0) \
        * (1.0 - 0.20 * side)
    c.ao[sy, sx] = 1.0 - 0.20 * side
    c.height[sy, sx] = 0.028 * atlas.smoothstep(1.7, 0.6, d) + 0.004 * (e < 1.2)
    for q0, q1, line in ((a, x + 3.0, x + 3.0), (x + w - 3.0, b, x + w - 4.0)):
        c.mul(line, line + 1.0, lo, hi, 0.72, ao=0.8)
        c.paint(q0, q1, lo, hi, ID_SHEET, 0.96, 1.0, height=0.022)
    top = y + h - 0.16 * p                      # the capping
    c.mul(a, b, top - 1.4, top, 0.62, ao=0.70)
    c.paint(a, b, top, hi, ID_SHEET, 0.98, 1.0, height=0.030)
    for i in range(1, 4):
        c.mul(x + w * i / 4, x + w * i / 4 + 1.0, top, hi, 0.74, ao=0.8)
    c.mul(a, b, lo, y + 1.0, 0.85)


def paint_edges(c):
    """The roof's edge boards, tarred as the doors are, under the sheet's
    turned-down edge; the boarded undersides, the tails' places a shade
    darker so that a tier without them keeps their rhythm."""
    for name in ("eave", "verge"):
        r = x, y, w, h, p = R[name]
        a, b, _lo, hi = bled(r)
        c.paint(*bled(r), ID_TAR, 1.0, 1.0, height=0.0)
        c.paint(a, b, y + h - 4.0, hi, ID_SHEET, 0.96, 1.0, height=0.012)
        c.mul(a, b, y + h - 5.2, y + h - 4.0, 0.60, ao=0.7)
        for i in range(1, int(w / p / 2.2) + 1):
            c.mul(x + i * 2.2 * p, x + i * 2.2 * p + 0.8, y, y + h - 5, 0.66)
    for name in ("under_eave", "under_verge"):
        r = x, y, w, h, p = R[name]
        a, b, lo, hi = bled(r)
        c.paint(a, b, lo, hi, ID_TRIM, 0.90, 0.78, height=0.0)
        for i in range(int(h / 7.0) + 1):       # boards along the wall
            v = y + 7.0 * (i + 1)
            if v < y + h - 2:
                c.paint(a, b, v - 0.5, v + 0.5, ID_TRIM, 0.55, 0.6, height=-0.006)
    x, y, w, h, p = R["under_eave"]
    for t in TAILS:
        u = x + (t + HY + VERGE) * p
        c.mul(u - TAIL_W * p / 2, u + TAIL_W * p / 2, y, y + h, 0.78, ao=0.7)


# ==================================================================== checks
def check_regions():
    rects = {k: v[:4] for k, v in R.items()}
    rects.update({"patch_" + k: r for k, r in PATCHES.items()})
    rects["floor"] = FLOOR.rect
    bad = atlas.region_problems(rects, ATLAS)
    if bad:
        raise ValueError("atlas layout: " + "; ".join(bad))


# =================================================================== weather
def weather(c):
    """Weathered, and looked after: soil and a green film at the foot, rain
    splash on the render, runs from the sills' ends, dust under the eaves."""
    w = weathering.Weather(c, clean=(MK.ID_GLASS,), steel=(ID_SHEET, ID_IRON))
    w.grime()
    w.fade((ID_RENDER,), 0.07)
    w.fade((ID_TAR,), 0.09, 0.03)
    w.wash((ID_RENDER,), 0.022)
    p = PPM
    for name, (_p, _q, items) in WALLS.items():
        r = x, y, rw, h, _ppm = R[name]
        a, b, _lo, hi = bled(r)
        t = y + PLINTH * p
        w.plinth(a, b, y, t, (ID_STONE, ID_WARM, ID_MORTAR))
        w.splash(a, b, t, y + 1.7 * p, (ID_RENDER, ID_SMOOTH), amount=0.26, fall=0.17, specks=0.20, speck_fall=0.22)
        w.add("G", a, b, t, t + 34, lambda Y, X, nz, t=t: 0.13 * np.exp(-(Y - t) / 6.0) * nz("big"), (ID_RENDER,))
        if name in ("left", "right"):
            w.shelter(a, b, y + (Z1 - 0.55) * p, y + Z1 * p, (ID_RENDER,), 0.11, top=hi)
        for o in items:
            x0, x1, y0, y1 = rect_px(name, o)
            if o[0] == "door":
                e = FRAME * p
                w.splash(x0, x1, y0, y0 + 1.2 * p, (ID_TAR,), amount=0.24, fall=0.16, specks=0.10)
                w.spot((x0 + x1) / 2 + 0.15 * p, y0 + 1.02 * p, 0.10 * p, (ID_TAR,), 0.16)
                for z in (0.36, 1.76):          # a little rust under the straps
                    for s in (x0 + e + 3, x1 - e - 3):
                        w.add("R", s - 5, s + 5, y0 + z * p - 16, y0 + z * p - 2, lambda Y, X, nz, s=s, v=y0 + z * p:
                              0.20 * np.exp(-((X - s) / 2.2) ** 2 - (v - Y) / 7.0), (ID_TAR,))
                continue
            g = BAND * p
            if not o[0].startswith("vent"):
                top = y0 - SILL * p
                w.window(x0 - g, top, x1 - x0 + 2 * g, y1 + g - top, y0, y1, 3.2, (ID_SMOOTH, ID_SHEET), (ID_SASH,))
            else:
                top = y0 - g
            w.runs(x0 - g, x1 + g, top - 0.7 * p, top, (ID_RENDER,), 0.30, fall=0.18 * p, lo=0.0, hi=1.8)
            for q in (x0 - 2.0, x1 + 2.0):      # rain leaves a sill at its ends
                w.add("D", q - 6, q + 6, top - 0.8 * p, top, lambda Y, X, nz, q=q, top=top:
                      0.26 * np.exp(-((X - q) / 2.2) ** 2 - (top - Y) / (0.20 * p)), (ID_RENDER,))
    for name in ("slope_r", "slope_l"):
        x, y, rw, h, _p = R[name]
        w.roof(x - PAD, x + rw + PAD, y, h, SLOPE, (ID_SHEET,))
        w.add("G", x - PAD, x + rw + PAD, y, y + 0.7 * p, lambda Y, X, nz, y=y:
              0.10 * np.exp(-(Y - y) / 14.0) * nz("big"), (ID_SHEET,))
    DF.weather(w, FLOOR, MK.ID_FLOOR, bleed=PAD)


# ================================================================== painting
def paint(ss=atlas.SS):
    """Paint once: ids, shade, AO and height. Colour comes later, per variant."""
    check_regions()
    c = atlas.Canvas(ATLAS, ss, PPM)
    for i, name in enumerate(WALLS):
        wall(c, name, 200 + 10 * i)
    for name, (_p, _q, items) in WALLS.items():
        for o in items:
            if o[0].startswith("win"):
                paint_window(c, name, o)
            elif o[0].startswith("vent"):
                paint_vent(c, name, o)
    paint_door(c)
    paint_slope(c, "slope_r", 41)
    paint_slope(c, "slope_l", 47)
    paint_edges(c)
    DF.paint(c, FLOOR, MK.ID_FLOOR, bleed=PAD)
    atlas.paint_patches(c, PATCHES, PATCH_SPEC, bleed=PAD)
    MK.grain(c, mineral=(ID_STONE, ID_WARM, ID_MORTAR))
    # hand-floated lime render: a fine grain and the slow unevenness of a trowel
    on = c.mid == ID_RENDER
    fine = 0.70 * atlas.noise(c, 21, 0.9) + 0.50 * atlas.noise(c, 22, 2.6)
    trowel = atlas.noise(c, 25, 10.0, 12.0)
    c.height[on] += (0.0016 * fine + 0.0018 * trowel)[on]
    c.shade[on] *= (1.0 + 0.012 * fine + 0.018 * atlas.noise(c, 24, 30.0) + 0.012 * trowel)[on]
    wood = c.mid == ID_TAR
    c.shade[wood] *= 1.0 + 0.09 * atlas.noise(c, 10, 0.4, 40.0)[wood]
    weather(c)
    c.pad()
    return c


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "export":
        for q in MK.export(ASSET, os.path.join(HERE, "export"), paint(), PALETTES, surface=SURFACE, fixed=FIXED,
                           painted=PAINTED, dusty=(ID_RENDER, ID_STONE, ID_WARM, ID_SHEET, ID_TAR)):
            print(q)
    else:
        print(__doc__)
