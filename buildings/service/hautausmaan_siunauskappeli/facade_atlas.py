# SPDX-License-Identifier: GPL-3.0-or-later

"""Texture set of hautausmaan_siunauskappeli, and the numbers its mesh shares.

    python3 facade_atlas.py export

writes export/: an albedo per colour, and one ORM, normal map and emission
mask for all of them. build.py imports this module, so the layout, the walls
and their openings are stated here once.

Build frame: x along the street front from the chapel's middle, y back from
the front wall, z up from the ground. The hall runs from y 0 to HALL_D, the
staff wing on from there to its rear gable.

The sheet, all of it at 64 texels a metre. The hall's street gable and the
wing's rear gable are each one picture, their openings painted in place. The
hall's long side, its roof and its eave are drawn for half the hall's length
and mirrored about the middle, so that no seam shows where the halves meet;
both sides share them, and the wing's roof takes its rows from the ridge down.
The small regions lie in the corners the gables leave free. The colours are
those of the parish church the chapel belongs with, under the same four names.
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

ASSET = "hautausmaan_siunauskappeli"

# ================================================================= the chapel
HX, HALL_D = 4.30, 10.40                        # the hall: half its width, its depth
Z1, TAN = 4.40, 1.15                            # its walls' top and its roof's pitch
WX, WING_D = 3.70, 6.50                         # the staff wing behind it
ZW, TANW = 2.95, 0.75
YR = HALL_D + WING_D                            # the wing's rear wall
EAVE, VERGE = 0.35, 0.30                        # the overhangs, level
ROOF_T = 0.25                                   # the roofs' edge, upright: the board and its gutter
PLINTH = 0.45
APEX, APEXW = Z1 + HX * TAN, ZW + WX * TANW
COS, COSW = 1.0 / math.hypot(1.0, TAN), 1.0 / math.hypot(1.0, TANW)
SLOPE, SLOPEW = (HX + EAVE) / COS, (WX + EAVE) / COSW
HALF = HALL_D / 2                               # half the hall's side
BAY = HALF + VERGE                              # and of its roof

LAND_W, LAND_D, LAND_H = 3.20, 1.20, 0.15       # the granite landing, one low step
SILL_H = 0.02                                   # the threshold on it
CANOPY = (1.50, 1.00, 3.16, 0.14)               # half its width, its reach, its underside, its thickness
CROSS = (4.62, 6.62, 5.98, 0.58, 0.11)          # foot, top, the arms' middle, their reach, the bars' width

LEAF_W, LEAF_H = 1.80, 2.25                     # the main pair, clear
TRANSOM, LIGHT_H = 0.09, 0.40                   # the bar over it, and the lights over that
SIDE_W, SIDE_H = 1.00, 2.10                     # the service leaf, clear over its floor slab
GAR_W, GAR_H = 2.60, 2.40                       # the garage's pair, likewise
FRAME = 0.07
BAND = 0.11                                     # the smooth render round an opening
SHEET = 0.07                                    # a window's sheet sill

# wall -> (its plan ends, [(opening, s of its middle, z, width, height)]):
# walked anticlockwise, s from the first end
_HALL = [("tall", s, 1.20, 0.80, 2.70) for s in (1.30, 3.90, 6.50, 9.10)]
WALLS = {
    "front": ((-HX, 0.0), (HX, 0.0), [
        ("main", HX, LAND_H + SILL_H, LEAF_W + 2 * FRAME, LEAF_H + TRANSOM + LIGHT_H + FRAME)]),
    "right": ((HX, 0.0), (HX, HALL_D), _HALL),
    "left": ((-HX, HALL_D), (-HX, 0.0), _HALL),
    "w_right": ((WX, HALL_D), (WX, YR), [("low", 3.25, 1.10, 1.00, 1.10)]),
    "w_rear": ((WX, YR), (-WX, YR), [("garage", 1.98, 0.0, GAR_W + 2 * FRAME, DF.T + GAR_H + FRAME),
                                     ("service", 5.90, 0.0, SIDE_W + 2 * FRAME, DF.T + SIDE_H + FRAME),
                                     ("vent", WX, 3.72, 0.46, 0.62)]),
    "w_left": ((-WX, YR), (-WX, HALL_D), [("low", 3.25, 1.10, 1.00, 1.10)]),
}
DEPTH = {"main": 0.26, "tall": 0.22, "low": 0.16, "garage": 0.20, "service": 0.16, "vent": 0.08}
PICTURE = {"front": "front", "right": "side", "left": "side", "w_right": "wside", "w_left": "wside",
           "w_rear": "w_rear"}                  # wall -> its picture

# ---------------------------------------------------------------- materials
(ID_STONE, ID_WARM, ID_MORTAR, ID_RENDER, ID_SMOOTH, ID_SHEET, ID_METAL, ID_DOOR, ID_TAR, ID_SASH, ID_IRON,
 ID_TRIM) = range(10, 22)
SURFACE = {
    ID_STONE: (0.83, 0.0), ID_WARM: (0.83, 0.0), ID_MORTAR: (0.93, 0.0), ID_RENDER: (0.92, 0.0),
    ID_SMOOTH: (0.85, 0.0), ID_SHEET: (0.63, 0.0), ID_METAL: (0.50, 0.0), ID_DOOR: (0.58, 0.0), ID_TAR: (0.72, 0.0),
    ID_SASH: (0.52, 0.0), ID_IRON: (0.55, 0.45), ID_TRIM: (0.74, 0.0),
}
FIXED = {ID_STONE: (120, 118, 114), ID_WARM: (126, 116, 109), ID_MORTAR: (152, 148, 139), ID_SASH: (176, 176, 167),
         ID_IRON: (45, 43, 41), ID_TRIM: (150, 143, 130), MK.ID_GLASS: glazing.BASE}
PAINTED = {ID_RENDER: "wall", ID_SMOOTH: "smooth", ID_SHEET: "roof", ID_METAL: "metal", ID_DOOR: "door",
           ID_TAR: "tar"}

VARIANTS = {
    "white": {"wall": (224, 221, 211), "smooth": (232, 229, 220), "roof": (76, 62, 52), "metal": (72, 60, 51),
              "door": (62, 45, 34), "tar": (50, 41, 34)},
    "cream": {"wall": (218, 203, 168), "smooth": (230, 222, 202), "roof": (52, 52, 53), "metal": (52, 52, 53),
              "door": (57, 43, 34), "tar": (39, 46, 41)},
    "pale_apricot": {"wall": (214, 180, 147), "smooth": (229, 214, 194), "roof": (112, 63, 49),
                     "metal": (104, 60, 48), "door": (56, 43, 34), "tar": (49, 39, 33)},
    "light_grey": {"wall": (166, 167, 163), "smooth": (214, 213, 206), "roof": (99, 125, 111),
                   "metal": (96, 122, 108), "door": (55, 44, 36), "tar": (37, 46, 42)},
}
DEFAULT_VARIANT = "white"
# mill_kit's own painted ids, which this sheet does not use, need a name in every palette
PALETTES = {v: {**dict.fromkeys(("edge", "sign", "letter", "rail", "clad", "foot"), p["tar"]), **p}
            for v, p in VARIANTS.items()}

# ==================================================================== layout
XL, XC = 6.0, 563.0                             # the two columns
R = {
    "eave": (XL, 6.0) + size(BAY, ROOF_T),
    "front": (XL, 28.0) + size(2 * HX, APEX),
    "w_rear": (XL, 633.0) + size(2 * WX, APEXW),
    "side": (XC, 6.0) + size(HALF, Z1),
    "wside": (XC, 294.0) + size(WING_D, ZW),
    "under": (XC, 489.0) + size(BAY, EAVE / COS),
    "slope": (XC, 530.0) + size(BAY, SLOPE),
    "verge": (XC, 990.0) + size(SLOPE, ROOF_T),
    "pave": (XC + 354.0, 6.0) + size(LAND_W / 2, LAND_D),
}
GUTTER_PX = 8.0
_g = R["eave"][1] + ROOF_T * PPM - 1.0 - GUTTER_PX / 2
PIPE_STRIP = (_g - 2.5, _g + 2.5)               # the gutter's middle rows
FLOORS = {"garage": DF.Floor(380.0, 607.0, GAR_W + 2 * FRAME, DEPTH["garage"]),
          "service": DF.Floor(XC + 380.0, 530.0, SIDE_W + 2 * FRAME, DEPTH["service"])}
# two columns, clear of the slope's edge, which is the hall roof's middle: the
# sheet's own metal and the dark ones stand on that side, so coarse mips stay dark
PATCH_SPEC = {
    "sill": (ID_METAL, 1.0, 0.9), "reveal": (ID_SMOOTH, 0.90, 0.80), "slab_t": (ID_METAL, 1.0, 1.0),
    "slab": (ID_SMOOTH, 0.97, 0.95), "cross": (ID_IRON, 1.0, 1.0), "slab_u": (ID_SMOOTH, 0.86, 0.72),
    "dark": (MK.ID_DARK, 1.0, 0.6), "soffit": (ID_TRIM, 0.80, 0.72), "stone": (ID_STONE, 0.98, 0.95)}
PATCHES = {n: (XC + 380.0 + 40.0 * (i % 2), 556.0 + 56.0 * (i // 2), 32.0, 46.0) for i, n in enumerate(PATCH_SPEC)}


def items(picture):
    """The openings painted in *picture*, (name, s, z, w, h) in its metres."""
    wall = next(w for w, p in PICTURE.items() if p == picture)
    return [o for o in WALLS[wall][2] if (o[1] + o[3] / 2) * PPM < R[picture][2]]


def rect_px(picture, o):
    x, y, _w, _h, p = R[picture]
    _n, s, z, w, h = o
    return x + (s - w / 2) * p, x + (s + w / 2) * p, y + z * p, y + (z + h) * p


# ================================================================== painters
def stones(c, name, seed):
    """The plinth: hammer-dressed granite blocks in two level courses, long
    ones over short, in tight mortar joints. The picture's ends fall in the
    middle of a block, where a mirrored neighbour joins it."""
    x, y, w, _h, p = R[name]
    sy, sx, Y, X = c.field(x - PAD, x + w + PAD, y - PAD, y + PLINTH * p)
    rs = np.random.RandomState(seed)
    v, split = Y - y, 0.21 * p
    row = (v >= split).astype(int)
    d, tone, warm = np.full(Y.shape, 99.0, np.float32), np.ones(Y.shape, np.float32), np.zeros(Y.shape, bool)
    for k, (lo, hi) in enumerate(((0.46, 0.86), (0.62, 1.18))):
        q = [-0.55 * p * rs.uniform(0.6, 1.0)]
        while q[-1] < w + 0.2 * p:
            q.append(q[-1] + p * rs.uniform(lo, hi))
        q = np.array([a for a in q if abs(a) > 8 and abs(a - w) > 8])      # none on the ends
        i = np.searchsorted(q, X - x)
        e = np.abs((X - x)[..., None] - q).min(-1)
        e = np.minimum(e, np.abs(v - split))
        if k:
            e = np.minimum(e, PLINTH * p - v + 0.8)
        on = row == k
        d = np.where(on, e, d)
        tone = np.where(on, 1.0 + 0.30 * (atlas.hash_unit(seed, k, i) - 0.5), tone)
        warm = np.where(on, atlas.hash_unit(seed + 5, k, i) < 0.22, warm)
    joint = d < 0.7
    face = atlas.smoothstep(0.4, 2.6, d)
    rough = atlas.noise(c, seed + 3, 1.6)[sy, sx]
    c.mid[sy, sx] = np.where(joint, ID_MORTAR, np.where(warm, ID_WARM, ID_STONE))
    c.shade[sy, sx] = np.where(joint, 0.90, tone * (0.90 + 0.10 * face) * (1.0 + 0.05 * rough))
    c.ao[sy, sx] = np.where(joint, 0.82, 0.86 + 0.14 * face)
    c.height[sy, sx] = np.where(joint, 0.0, 0.004 + 0.015 * face + 0.0020 * rough)


def paint_wall(c, name, seed):
    """Lime render on the stone plinth, a drip where it stops; the shade of
    the roof's underside along its top."""
    x, y, w, h, p = R[name]
    a, b, _lo, hi = bled(R[name])
    t = y + PLINTH * p
    c.paint(a, b, t, hi, ID_RENDER, 1.0, 1.0, height=0.012)
    stones(c, name, seed)
    c.mul(a, b, t - 1.4, t, 0.70, ao=0.70)
    if name in ("side", "wside"):
        c.mul(a, b, y + h - 5.0, hi, 0.95, ao=0.80)
        return
    z1, half, tan, cos = (Z1, HX, TAN, COS) if name == "front" else (ZW, WX, TANW, COSW)
    sy, sx, Y, X = c.field(a, b, y + z1 * p, hi)
    d = (y + (z1 + half * tan) * p - np.abs(X - x - half * p) * tan - Y) * cos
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


def lights(c, x0, x1, y0, y1, nx, ny, f=2.8, bar=1.7, stile=0.0, strong=()):
    """A sash of *nx* x *ny* lights; *stile*, its middle upright where two
    casements meet; *strong*, the heavier bars, counted from the foot."""
    c.paint(x0, x1, y0, y1, ID_SASH, 1.0, 1.0, height=0.022)
    a0, a1, b0, b1 = x0 + f, x1 - f, y0 + f, y1 - f
    c.paint(a0, a1, b0, b1, MK.ID_GLASS, 1.0, 0.92, height=0.0)
    c.mul(a0, a1, b1 - 1.2, b1, 0.82, ao=0.8)
    for i in range(1, nx):
        g, t = a0 + (a1 - a0) * i / nx, stile if stile and 2 * i == nx else bar
        c.paint(g - t / 2, g + t / 2, b0, b1, ID_SASH, 0.96, 0.95, height=0.016)
        if t > 3:
            c.mul(g - 0.3, g + 0.3, b0, b1, 0.70)
    for j in range(1, ny):
        g, t = b0 + (b1 - b0) * j / ny, 2.0 * bar if j in strong else bar
        c.paint(a0, a1, g - t / 2, g + t / 2, ID_SASH, 0.96, 0.95, height=0.016)


def paint_window(c, picture, o):
    """The hall's tall sash, twelve lights in three stages, or the wing's pair of
    casements, in a smooth band over a sheet sill."""
    q = x0, x1, y0, y1 = rect_px(picture, o)
    lo = y0 - SHEET * PPM
    band(c, q, foot=lo)
    c.paint(x0 - 4.0, x1 + 4.0, lo, y0, ID_METAL, 1.0, 1.0)
    c.bevel(x0 - 4.0, x1 + 4.0, lo, y0, 0.045, 1.0, base=0.012)
    c.mul(x0 - 4.0, x1 + 4.0, lo - 1.6, lo, 0.76, ao=0.72)
    if o[0] == "tall":
        lights(c, *q, 2, 6, strong=(2, 4))
    else:
        lights(c, *q, 2, 1, f=3.6, stile=5.0)


def leaf(c, a, b, y0, top, n, seed, mid=ID_DOOR):
    """Upright tongued boards, each a shade of its own."""
    for k in range(n):
        u, v = a + (b - a) * k / n, a + (b - a) * (k + 1) / n
        c.paint(u, v, y0, top, mid, 1.0 + 0.20 * (float(atlas.hash_unit(seed, k)) - 0.5), 1.0)
        c.bevel(u, v, y0, top, 0.009, 1.0, axes="x")
        if k:
            c.paint(u - 0.45, u + 0.45, y0, top, mid, 0.58, 0.75, height=-0.004)


def edges(c, a, b, y0, top):
    """The shut lines round a leaf."""
    for u, v in ((a - 0.6, a + 0.5), (b - 0.5, b + 0.6)):
        c.mul(u, v, y0, top, 0.45, ao=0.6)
    c.mul(a, b, top - 1.2, top + 0.2, 0.50, ao=0.6)


def paint_main(c):
    """The pair of dark board leaves, each in a frame with a deep foot rail,
    long upright pulls at their meeting edges, and four lights over a bar."""
    q = x0, x1, y0, y1 = rect_px("front", WALLS["front"][2][0])
    p, e = PPM, FRAME * PPM
    band(c, q, foot=R["front"][1] + PLINTH * p)
    c.paint(x0, x1, y0 - 1, y1, ID_DOOR, 0.86, 0.9, height=0.03)
    top, mid = y0 + LEAF_H * p, (x0 + x1) / 2
    bar = top + TRANSOM * p
    lights(c, x0 + e, x1 - e, bar, y1 - e, 4, 1, f=1.8, stile=3.4)
    c.paint(x0 + e, x1 - e, top, bar, ID_DOOR, 0.98, 1.0, height=0.034)
    for i, (a, b) in enumerate(((x0 + e, mid), (mid, x1 - e))):
        c.paint(a, b, y0, top, ID_DOOR, 1.04, 1.0, height=0.012)      # stiles and rails
        c.bevel(a, b, y0, top, 0.012, 0.8)
        u, v, lo, hi = a + 0.10 * p, b - 0.10 * p, y0 + 0.24 * p, top - 0.10 * p
        c.mul(u - 0.8, v + 0.8, lo - 0.8, hi + 0.8, 0.55, ao=0.7)
        leaf(c, u, v, lo, hi, 6, 51 + i)
        c.paint(a + 2, b - 2, y0 + 1.5, y0 + 0.17 * p, ID_IRON, 1.5, 0.95, height=0.016)      # a kicking plate
        h = mid + (0.06 * p if i else -0.06 * p)
        c.mul(h - 0.2, h + 2.4, y0 + 0.82 * p, y0 + 1.42 * p, 0.72)
        c.paint(h - 1.0, h + 1.0, y0 + 0.85 * p, y0 + 1.45 * p, ID_IRON, 1.5, 1.0, height=0.05)
        edges(c, a, b, y0, top)


def strap(c, hinge, s, y, far):
    """An iron strap hinge from *hinge* toward *s*, narrowing to a round end."""
    def on(X, Y):
        t = (X - hinge) * s
        return (t >= -1.5) & (t <= far) & (np.abs(Y - y) <= 1.9 - 0.8 * np.clip(t, 0, far) / far)
    box = (min(hinge - 3, hinge + s * far), max(hinge + 3, hinge + s * far))
    c.shape(*box, y - 6, y + 2, lambda X, Y: on(X, Y + 1.2), shade=0.45)
    c.shape(*box, y - 4, y + 4, on, ID_IRON, 1.05, 1.0, 0.020)
    c.disc(hinge + s * far, y, 1.9, ID_IRON, 1.05, 1.0, height=0.020)


def paint_yard_door(c, o):
    """The garage's pair, wide enough for a hearse, or the service leaf:
    boards on strap hinges in a timber frame, on the ground."""
    q = x0, x1, y0, y1 = rect_px("w_rear", o)
    p, e = PPM, FRAME * PPM
    band(c, q, foot=y0 + PLINTH * p)
    c.paint(x0, x1, y0 - PAD, y1, ID_DOOR, 0.84, 0.9, height=0.03)
    a, b, top, mid = x0 + e, x1 - e, y1 - e, (x0 + x1) / 2
    pair = o[0] == "garage"
    for i, (u, v, s) in enumerate(((a, mid, 1.0), (b, mid, -1.0)) if pair else ((b, a, -1.0),)):
        leaf(c, min(u, v), max(u, v), y0 - PAD, top, 9 if pair else 7, 61 + i)
        edges(c, min(u, v), max(u, v), y0 - PAD, top)
        for z in (0.34, 1.22, 2.08) if pair else (0.34, 1.74):
            strap(c, u, s, y0 + z * p, 0.70 * abs(v - u))
    if pair:                                    # the cover strip over the meeting edges, and a bar handle
        c.paint(mid - 1.4, mid + 2.4, y0 - PAD, top - 1, ID_DOOR, 1.10, 1.0)
        c.bevel(mid - 1.4, mid + 2.4, y0 - PAD, top - 1, 0.026, 0.8, base=0.010, axes="x")
        c.mul(mid - 2.2, mid - 1.4, y0 - PAD, top - 1, 0.50, ao=0.6)
    h = mid + 0.13 * p if pair else a + 0.11 * p
    c.paint(h - 1.8, h + 1.8, y0 + 0.94 * p, y0 + 1.14 * p, ID_IRON, 1.0, 1.0, height=0.016)
    c.paint(h - 0.6, h + (0.6 if pair else 7.0), y0 + 1.03 * p, y0 + (1.12 if pair else 1.06) * p, ID_IRON, 1.9, 1.0,
            height=0.045)


def paint_vent(c, o):
    """A louvre in the wing's gable, airing its roof."""
    q = x0, x1, y0, y1 = rect_px("w_rear", o)
    band(c, q)
    c.paint(x0, x1, y0, y1, ID_TAR, 0.95, 0.95, height=0.02)
    a, b, lo, t = x0 + 2.4, x1 - 2.4, y0 + 2.4, (y1 - y0 - 4.8) / 6
    c.paint(a, b, lo, y1 - 2.4, MK.ID_DARK, 0.8, 0.5, height=-0.02)
    for k in range(6):
        v = lo + k * t
        c.paint(a, b, v + 0.32 * t, v + t, ID_TAR, 0.95 + 0.12 * float(atlas.hash_unit(71, k)), 0.85, height=0.0)
        c.paint(a, b, v + 0.32 * t, v + 0.55 * t, ID_TAR, 1.18, 0.95, height=0.014)


def paint_slope(c, seed=41):
    """Standing-seam sheet, U from the verge to the hall's middle and V up
    from the eave: nine trays, a cross welt or two in each, a folded edge at
    the verge and the ridge's capping along the top."""
    x, y, w, h, p = R["slope"]
    a, b, lo, hi = bled(R["slope"])
    c.paint(a, b, lo, hi, ID_SHEET, 1.0, 1.0, height=0.0)
    sy, sx, Y, X = c.field(a, b, lo, hi)
    n = 9
    t = w / n
    k = np.clip(np.floor((X - x) / t), 0, n - 1).astype(np.int64)
    f = X - x - k * t
    d = np.where((k == 0) & (f < t / 2), 99.0, np.minimum(f, t - f))    # a seam on the mirror line too
    w1 = h * (0.16 + 0.26 * atlas.hash_unit(seed, k))
    w2 = w1 + h * (0.26 + 0.14 * atlas.hash_unit(seed + 7, k))
    up = (Y - y > w1).astype(np.int64) + (Y - y > w2)
    e = np.minimum(np.abs(Y - y - w1), np.abs(Y - y - w2))
    side = atlas.smoothstep(4.0, 1.2, d)
    c.shade[sy, sx] = (1.0 + 0.11 * (atlas.hash_unit(seed + 1, k, up) - 0.5)) * np.where(e < 0.8, 0.82, 1.0) \
        * (1.0 - 0.20 * side)
    c.ao[sy, sx] = 1.0 - 0.20 * side
    c.height[sy, sx] = 0.028 * atlas.smoothstep(1.7, 0.6, d) + 0.004 * (e < 1.2)
    c.mul(x + 3.0, x + 4.0, lo, hi, 0.72, ao=0.8)
    c.paint(a, x + 3.0, lo, hi, ID_SHEET, 0.96, 1.0, height=0.022)
    top = y + h - 0.17 * p
    c.mul(a, b, top - 1.4, top, 0.62, ao=0.70)
    c.paint(a, b, top, hi, ID_SHEET, 0.98, 1.0, height=0.030)
    for i in (1, 2, 3):
        c.mul(x + w * (i - 0.5) / 3, x + w * (i - 0.5) / 3 + 1.0, top, hi, 0.74, ao=0.8)
    c.mul(a, b, lo, y + 1.0, 0.85)


def paint_edges(c):
    """The eave's sheet-clad board with its half-round gutter, the verge's
    board under the sheet's turned-down edge, and the eaves' boarded
    underside."""
    x, y, w, h, p = R["eave"]
    a, b, lo, hi = 0.0, x + w + PAD, y - PAD, y + h + PAD
    c.paint(a, b, lo, hi, ID_METAL, 0.94, 1.0, height=0.0)
    c.mul(a, b, lo, y + 1.0, 0.80, ao=0.8)
    g0 = y + h - 1.0 - GUTTER_PX
    sy, sx, Y, X = c.field(a, b, g0, g0 + GUTTER_PX)
    u = 2.0 * (Y - g0) / GUTTER_PX - 1.0
    c.height[sy, sx] = 0.070 * np.sqrt(np.clip(1.0 - u * u, 0.0, 1.0))
    c.shade[sy, sx] = np.where((X - x + 16.0) % 58.667 < 2.0, 0.80, 1.0)       # its hangers
    c.paint(a, b, g0 - 1, g0 + 0.6, ID_METAL, 0.70, 0.75)
    c.paint(a, b, y + h - 1, hi, ID_METAL, 0.80, height=0.0)
    x, y, w, h, p = R["verge"]
    a, b, lo, hi = bled(R["verge"])
    c.paint(a, b, lo, hi, ID_TAR, 1.0, 1.0, height=0.0)
    c.paint(a, b, y + h - 5.0, hi, ID_SHEET, 0.96, 1.0, height=0.012)
    c.mul(a, b, y + h - 6.2, y + h - 5.0, 0.60, ao=0.7)
    for i in (1, 2, 3):
        c.mul(x + i * 2.3 * p, x + i * 2.3 * p + 0.8, lo, y + h - 6, 0.66)
    x, y, w, h, p = R["under"]
    a, b, lo, hi = bled(R["under"])
    c.paint(a, b, lo, hi, ID_TRIM, 0.90, 0.78, height=0.0)
    for v in range(7, int(h) - 2, 7):
        c.paint(a, b, y + v - 0.5, y + v + 0.5, ID_TRIM, 0.55, 0.6, height=-0.006)


def paint_pave(c):
    """Half the landing's top: two granite slabs, joints on the chapel's axis
    and between them, a worn arris at the front."""
    x, y, w, h, p = R["pave"]
    a, b, lo, hi = bled(R["pave"])
    c.paint(a, b, lo, hi, ID_STONE, 1.05, 1.0, height=0.0)
    for i in range(2):
        c.mul(x + i * w / 2 - PAD * (i == 0), x + (i + 1) * w / 2 + PAD * i, lo, hi,
              1.0 + 0.16 * (float(atlas.hash_unit(91, i)) - 0.5))
    for g in ((a, x + 0.5), (x + w / 2 - 0.5, x + w / 2 + 0.5)):
        c.mul(*g, lo, hi, 0.70, ao=0.8)
    c.mul(a, b, lo, y + 1.0, 1.08)


# ==================================================================== checks
def gable_rects(name, z1, half, tan, n=8):
    """The stretches of sheet a gable's picture covers, as rects: its wall,
    then the gable in steps."""
    x, y, w, h, p = R[name]
    out, t = [(x, y, w, z1 * p)], (h - z1 * p) / n
    for i in range(n):
        q = i * t / tan
        out.append((x + q, y + z1 * p + i * t, w - 2 * q, t))
    return out


def check_regions():
    rects = {k: v[:4] for k, v in R.items() if k not in ("front", "w_rear")}
    rects.update({"patch_" + k: r for k, r in PATCHES.items()})
    rects.update({"floor_" + k: f.rect for k, f in FLOORS.items()})
    bad = []
    for name, args in (("front", (Z1, HX, TAN)), ("w_rear", (ZW, WX, TANW))):
        for r in gable_rects(name, *args):      # its own steps touch, so each is tried alone
            bad += [q for q in atlas.region_problems({**rects, name: r}, ATLAS) if name in q]
    bad += atlas.region_problems(rects, ATLAS)
    if bad:
        raise ValueError("atlas layout: " + "; ".join(sorted(set(bad))))


# =================================================================== weather
def weather(c):
    """Weathered, and looked after: soil and a green film at the foot, rain
    splash on the render, runs from the sills' ends, dust under the eaves."""
    w = weathering.Weather(c, clean=(MK.ID_GLASS,), steel=(ID_SHEET, ID_METAL, ID_IRON))
    w.grime()
    w.fade((ID_RENDER,), 0.07)
    w.fade((ID_DOOR, ID_TAR), 0.08, 0.03)
    w.wash((ID_RENDER,), 0.022)
    p = PPM
    for name in ("front", "side", "wside", "w_rear"):
        x, y, _rw, h, _p = R[name]
        a, b, _lo, hi = bled(R[name])
        t = y + PLINTH * p
        w.plinth(a, b, y, t, (ID_STONE, ID_WARM, ID_MORTAR))
        w.splash(a, b, t, y + 1.7 * p, (ID_RENDER, ID_SMOOTH), amount=0.24, fall=0.17, specks=0.18, speck_fall=0.22)
        w.add("G", a, b, t, t + 34, lambda Y, X, nz, t=t: 0.12 * np.exp(-(Y - t) / 6.0) * nz("big"), (ID_RENDER,))
        if name in ("side", "wside"):
            w.shelter(a, b, y + h - 0.55 * p, y + h, (ID_RENDER,), 0.10, top=hi)
        for o in items(name):
            x0, x1, y0, y1 = rect_px(name, o)
            if o[0] in ("main", "garage", "service"):
                w.splash(x0, x1, y0, y0 + 1.2 * p, (ID_DOOR,), amount=0.18, fall=0.15, specks=0.06)
                w.spot((x0 + x1) / 2, y0 + 1.1 * p, 0.11 * p, (ID_DOOR,), 0.10)
                continue
            g = BAND * p
            top = y0 - (g if o[0] == "vent" else SHEET * p)
            if o[0] != "vent":
                w.window(x0 - g, top, x1 - x0 + 2 * g, y1 + g - top, y0, y1, 2.8, (ID_SMOOTH, ID_METAL), (ID_SASH,))
            w.runs(x0 - g, x1 + g, top - 0.7 * p, top, (ID_RENDER,), 0.28, fall=0.18 * p, lo=0.0, hi=1.8)
            for q in (x0 - 2.0, x1 + 2.0):      # rain leaves a sill at its ends
                w.add("D", q - 6, q + 6, top - 0.8 * p, top, lambda Y, X, nz, q=q, top=top:
                      0.26 * np.exp(-((X - q) / 2.2) ** 2 - (top - Y) / (0.20 * p)), (ID_RENDER,))
    x, y, rw, h, _p = R["slope"]
    w.roof(x - PAD, x + rw + PAD, y, h, SLOPE, (ID_SHEET,))
    x, y, rw, h, _p = R["pave"]
    w.add("D", *bled(R["pave"]), lambda Y, X, nz: 0.06 + 0.12 * nz("blotch"), (ID_STONE,))
    for f in FLOORS.values():
        DF.weather(w, f, MK.ID_FLOOR, bleed=PAD)


# ================================================================== painting
def paint(ss=atlas.SS):
    """Paint once: ids, shade, AO and height. Colour comes later, per variant."""
    check_regions()
    c = atlas.Canvas(ATLAS, ss, PPM)
    for name, seed in (("front", 211), ("w_rear", 210), ("side", 235), ("wside", 230)):
        paint_wall(c, name, seed)           # seeds with about one warmer block in six
    for name in ("side", "wside"):
        for o in items(name):
            paint_window(c, name, o)
    paint_main(c)
    for o in WALLS["w_rear"][2]:
        paint_vent(c, o) if o[0] == "vent" else paint_yard_door(c, o)
    paint_slope(c)
    paint_edges(c)
    paint_pave(c)
    for f in FLOORS.values():
        DF.paint(c, f, MK.ID_FLOOR, bleed=PAD)
    atlas.paint_patches(c, PATCHES, PATCH_SPEC, bleed=PAD)
    MK.grain(c, mineral=(ID_STONE, ID_WARM, ID_MORTAR))
    # hand-floated lime render: a fine grain and the slow unevenness of a trowel
    on = c.mid == ID_RENDER
    fine = 0.70 * atlas.noise(c, 21, 0.9) + 0.50 * atlas.noise(c, 22, 2.6)
    trowel = atlas.noise(c, 25, 10.0, 12.0)
    c.height[on] += (0.0016 * fine + 0.0016 * trowel)[on]
    c.shade[on] *= (1.0 + 0.012 * fine + 0.016 * atlas.noise(c, 24, 30.0) + 0.012 * trowel)[on]
    wood = np.isin(c.mid, (ID_DOOR, ID_TAR))
    c.shade[wood] *= 1.0 + 0.08 * atlas.noise(c, 10, 0.4, 40.0)[wood]
    weather(c)
    c.pad()
    return c


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "export":
        for q in MK.export(ASSET, os.path.join(HERE, "export"), paint(), PALETTES, surface=SURFACE, fixed=FIXED,
                           painted=PAINTED, dusty=(ID_RENDER, ID_STONE, ID_WARM, ID_SHEET, ID_DOOR)):
            print(q)
    else:
        print(__doc__)
