# SPDX-License-Identifier: GPL-3.0-or-later

"""Texture set of turvevoimala_varasto, and the numbers its mesh shares.

    python3 facade_atlas.py export

writes export/: an albedo per colour, and one ORM, normal map and emission
mask for all of them. build.py imports this module, so the layout, the walls
and their openings are stated here once.

Build frame: x along the store, y back from the middle, z up, the origin on
the ground at the plan's centre; the front is toward -y.

The sheet, in rows from the bottom:

    y   6 .. 400   the ridge housing's side and top, turve_silta.Section's
    y 410 .. 602   its end face and collar, and every other picture and patch
    y 612 .. 756   FOOT   the lowest 2.25 m of all four walls: cast concrete,
                          then sheet, V the height from the ground, so that the
                          peat may follow it; wraps every 16 m
    y 766 .. 1018  SLOPE  one slope, whole: its 30 m fill the sheet's width
                          once, so nothing on it is seen twice from one side

The gables above the foot take the housing's top band, courses of plain sheet
with no height of their own.
"""

import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "scripts"))
import atlas  # noqa: E402
import door_floor as DF  # noqa: E402
import mill_kit as MK  # noqa: E402
import turve_silta as TS  # noqa: E402
from mill_kit import ATLAS, LIT_FACTOR, PAD, PPM, bled, size  # noqa: E402,F401

ASSET = "turvevoimala_varasto"
DEFAULT_VARIANT = "light_grey"
VARIANTS = dict(MK.PEAT)
ID_GRP, ID_GALV, ID_SAFE = 1, 2, 3              # aged fibreglass sheets, new zinc ones, the posts' paint
SURFACE = {ID_GRP: (0.40, 0.0), ID_GALV: (0.44, 0.30), ID_SAFE: (0.55, 0.0)}
FIXED = {ID_GRP: (150, 149, 132), ID_GALV: (146, 151, 153), ID_SAFE: (170, 136, 58)}

# ================================================================== the store
XE, YE = TS.X_END, 8.95                         # half the plan
XW, YW = 14.70, 8.42                            # the outer wall planes
YR = 8.77                                       # the roof's edge
RIDGE = TS.HIGH + TS.HALF                       # where the slopes' tops would meet
T_ROOF = 0.21                                   # the slab's upright thickness
WALL = 1.50                                     # the concrete's top
SLOPE = (YR - TS.HALF) * 2 ** 0.5               # a slope's length, eave to housing
VERGE, APRON = 0.20, 0.24                       # the flashings along the rakes and under the housing
CASE, CASE_D = 0.08, 0.12
GATE, DOOR, VENT = (3.6, 4.2), (1.0, 2.1), (1.6, 1.2)
SIZES = {"gate": GATE, "entry": DOOR, "exit": DOOR, "vent": VENT}
DEPTH = {"gate": 0.30, "entry": 0.15, "exit": 0.15, "vent": 0.10}
CASES = {"gate": CASE_D}
DOORS = ("gate", "entry", "exit")
WELL = (2.40, 0.75)                             # a basement louvre's face
PIER = (0.70, 1.44)                             # a pier's width and height

# wall -> (its plan ends, the band's metre at its start, [(picture, plan y, z)]),
# walked anticlockwise
WALLS = {
    "front": ((-XW, -YW), (XW, -YW), 0.3, []),
    "right": ((XW, -YW), (XW, YW), 5.2, [("gate", -3.80, 0.0), ("entry", 3.50, 0.0)]),
    "rear": ((XW, YW), (-XW, YW), 9.1, []),
    "left": ((-XW, YW), (-XW, -YW), 11.4, [("exit", 3.50, 0.0), ("vent", -1.60, 5.30), ("vent", 1.60, 5.30)]),
}

# ==================================================================== layout
SIDE_Y, TOP_Y, _S = 6.0, 208.0, 410.0
SEC = TS.Section(SIDE_Y, TOP_Y, end=(6.0, _S), collar=(206.0, _S))
FOOT_Y, FOOT_H = 612.0, 2.25
SLOPE_Y, SLOPE_Y1 = 766.0, 1018.0
SLOPE_U, SLOPE_V = ATLAS / (2 * XE), (SLOPE_Y1 - SLOPE_Y) / SLOPE
COURSE = (0.165, 2.855)                         # the plain part of the top band, metres from its edge
_e = 2 * CASE
R, _ = MK.shelves([{"gate": size(GATE[0] + 2 * CASE_D, GATE[1] + CASE_D, 44.0),
                    "entry": size(DOOR[0] + _e, DOOR[1] + CASE), "exit": size(DOOR[0] + _e, DOOR[1] + CASE),
                    "well": size(*WELL), "vent": size(VENT[0] + _e, VENT[1] + _e), "pier": size(*PIER),
                    "post": (16.0, 64.0, 64.0)}], _S, x=262.0)
_f, _ = MK.shelves([{"fl_gate": size(GATE[0], DEPTH["gate"] + DF.T)},
                    {"fl_" + n: size(DOOR[0], DEPTH[n] + DF.T) for n in ("entry", "exit")}], 557.0, x=440.0)
R.update(_f)
PATCHES = MK.patch_row(("dark", "steel", "steeld", "rail", "conc", "lamp"), 466.0, x=602, pitch=24)
PATCHES.update(MK.patch_row(("grate", "safe", "kerb", "conct"), 490.0, x=602, pitch=24))
# the large ones keep their tone on coarse mips
PATCHES.update({n: (690.0 + 74 * i, 520.0, 64.0, 74.0) for i, n in enumerate(("edge", "reveal", "soffit", "zinc"))})
PATCH_SPEC = {**MK.PATCH_SPEC, "grate": (MK.ID_STEEL, 0.80, 0.8), "safe": (ID_SAFE, 1.0, 1.0),
              "kerb": (MK.ID_CONC, 0.80, 0.85), "zinc": (MK.ID_STEEL, 1.0, 1.0)}
FLOORS = {n: DF.Floor(R["fl_" + n][0], R["fl_" + n][1], SIZES[n][0], DEPTH[n]) for n in DOORS}


def h(*k):
    """A steady random number, 0..1."""
    return float(atlas.hash_unit(*k))


# ================================================================== the slope
LAP = 4.90                                      # the lower sheets' length, metres up from the eave
STRIPS = (4, 11, 18, 25)                        # a fibreglass sheet every seven, in the upper course
GRP = (5.30, 9.30)                              # how far up the slope they reach
# what has been changed since: sheet, from, to, its material, its shade
NEW = ((2, 0.0, LAP, MK.ID_CLAD, 0.90), (8, 1.9, LAP, ID_GALV, 1.0), (9, 1.9, LAP, ID_GALV, 0.96),
       (14, LAP, SLOPE, MK.ID_CLAD, 0.88), (18, 5.30, 9.30, ID_GALV, 1.0), (21, 0.0, 2.6, ID_GALV, 1.02),
       (22, 0.0, LAP, MK.ID_CLAD, 0.90), (27, LAP, SLOPE, MK.ID_CLAD, 0.91))


def su(x):
    """The column of the metre *x* from the slope's left end, its row *v* up it."""
    return x * SLOPE_U


def sv(v):
    return SLOPE_Y + v * SLOPE_V


def paint_slope(c):
    """Ribbed sheets a metre wide in two courses, lapped, each a shade of its
    own; some fibreglass, some changed; flashings round three sides."""
    y0, y1 = SLOPE_Y - PAD, SLOPE_Y1 + PAD
    sy, sx, _Y, X = c.field(0, ATLAS, y0, y1)
    t = (X / (MK.RIB * SLOPE_U)) % 1.0
    up = atlas.smoothstep(0.08, 0.22, t) * (1.0 - atlas.smoothstep(0.60, 0.74, t))
    c.mid[sy, sx] = MK.ID_CLAD
    c.shade[sy, sx] = 0.90 + 0.10 * up
    c.ao[sy, sx] = 0.82 + 0.18 * up
    c.height[sy, sx] = 0.035 * SLOPE_U / c.ppm * up     # to its slope at this band's scale
    for i in range(30):
        a, b = su(i), su(i + 1)
        for k, (lo, hi) in enumerate(((y0, sv(LAP)), (sv(LAP), y1))):
            c.mul(a, b, lo, hi, 1.0 + 0.15 * (h(71 + k, i) - 0.5))
    def sheet(i, lo, hi, mid, shade):
        q = c.sl(su(i), su(i + 1), sv(lo), sv(hi))
        c.mid[q] = mid
        c.mul(su(i), su(i + 1), sv(lo), sv(hi), shade)
        c.mul(su(i), su(i + 1), sv(lo) - 1.0, sv(lo), 0.66, ao=0.8)
        c.mul(su(i), su(i + 1), sv(hi), sv(hi) + 0.8, 0.74, ao=0.8)
    for i in STRIPS:
        sheet(i, *GRP, ID_GRP, 1.0)
    for i, lo, hi, mid, shade in NEW:
        sheet(i, lo, hi, mid, shade)
    for i in range(1, 30):                      # side laps
        c.mul(su(i), su(i) + 0.7, y0, y1, 0.80, ao=0.88)
    for v in np.arange(0.35, SLOPE - 0.3, 1.21):    # rows of fixings on the purlins
        c.mul(0, ATLAS, sv(v) - 0.4, sv(v) + 0.4, 0.80)
    q = sv(LAP)
    c.mul(0, ATLAS, q - 1.1, q, 0.62, ao=0.75)
    c.mul(0, ATLAS, q, q + 0.8, 1.06)
    e = 0.02 * SLOPE_V / c.ppm
    c.paint(0, ATLAS, sv(SLOPE - APRON), y1, MK.ID_EDGE, 0.97, 1.0, height=e)
    c.mul(0, ATLAS, sv(SLOPE - APRON) - 1.2, sv(SLOPE - APRON), 0.62, ao=0.75)
    for a, b, s in ((0.0, VERGE, 1), (30.0 - VERGE, 30.0, -1)):
        c.paint(su(a), su(b), y0, y1, MK.ID_EDGE, 1.0, 1.0, height=0.02)
        q = su(b) if s > 0 else su(a) - 0.9
        c.mul(q, q + 0.9, y0, y1, 0.66, ao=0.75)


def weather_slope(w):
    """What thirty years over a peat store leave: dust sifted out under the
    housing and washed down in runs, dust lying behind the snow guard, rust
    from laps and fixings, dirt on the fibreglass."""
    M, V = MK, SLOPE_V
    y0, y1 = SLOPE_Y - PAD, SLOPE_Y1 + PAD
    skin = (M.ID_CLAD, ID_GRP, ID_GALV)

    def top(Y):
        return np.clip((SLOPE_Y1 - Y) / V, 0.0, None)

    def foot(Y):
        return np.clip((Y - SLOPE_Y) / V, 0.0, None)
    wide = atlas.noise(w.c, 121, 7.0, 70.0)     # runs a couple of ribs wide and metres long
    drift = atlas.smoothstep(-1.2, 1.4, atlas.noise(w.c, 122, 70.0, 26.0))

    def of(field, x0, x1, lo, hi):
        sy, sx, _Y, _X = w.c.field(x0, x1, lo, hi)
        return field[sy, sx]
    wide, drift = of(wide, 0, ATLAS, y0, y1), of(drift, 0, ATLAS, y0, y1)
    w.add("F", 0, ATLAS, y0, y1, lambda Y, X, nz: 0.12 + 0.24 * drift, (M.ID_CLAD,))
    for i in range(30):                         # each sheet has chalked at its own rate
        for k, (lo, hi) in enumerate(((0.0, LAP), (LAP, SLOPE))):
            w.add("F", su(i), su(i + 1), sv(lo), sv(hi), 0.20 * h(81 + k, i), (M.ID_CLAD,))
    for i, lo, hi, _m, _s in NEW:
        w.add("F", su(i), su(i + 1), sv(lo), sv(hi), -0.16, (M.ID_CLAD,))
    # rain-washed dirt, from the housing down and again from the lap
    w.add("D", 0, ATLAS, y0, y1, lambda Y, X, nz: 0.06 * nz("blotch") + 0.05 * atlas.smoothstep(0.4, 1.8, nz("long"))
          + 0.46 * atlas.smoothstep(0.35, 2.0, wide) * (0.35 + 0.65 * np.exp(-np.where(
              Y > sv(LAP), top(Y), np.clip(sv(LAP) - Y, 0, None) / V) / 3.0)), skin)
    w.coal(0, ATLAS, y0, y1, lambda Y, X, nz: 0.03 + 0.14 * (1.0 - drift) * nz("blotch")
           + (0.20 + 0.48 * nz("blotch")) * np.exp(-top(Y) / (0.30 + 0.9 * nz("big")))
           + 0.50 * atlas.smoothstep(0.1, 1.7, -wide) * np.exp(-top(Y) / 2.2)
           + 0.50 * nz("blotch") * np.exp(-((foot(Y) - 0.66) / 0.26) ** 2)
           + 0.22 * nz("big") * np.exp(-foot(Y) / 0.9), skin + (M.ID_EDGE,), dark=0.24)
    w.add("G", 0, ATLAS, y0, y1, lambda Y, X, nz: 0.20 * nz("big") * nz("blotch") * np.exp(-foot(Y) / 2.2), (M.ID_CLAD,))
    for i in STRIPS:                            # grime and moss at a fibreglass sheet's lower lap
        w.add("G", su(i), su(i + 1), sv(GRP[0]), sv(GRP[1]), lambda Y, X, nz: 0.06 + 0.40 * np.exp(
            -np.clip(Y - sv(GRP[0]), 0, None) / (0.5 * V)) * nz("blotch"), (ID_GRP,))
    w.add("R", 0, ATLAS, sv(LAP) - 1.6 * V, sv(LAP), lambda Y, X, nz: 0.62 * atlas.smoothstep(
        0.7, 1.9, nz("runs")) * np.exp(-(sv(LAP) - Y) / (0.55 * V)) * nz("big"), (M.ID_CLAD,))

    def run(x, v, length, width, amount):
        a, b = su(x), sv(v)
        w.add("R", a - 3 * width, a + 3 * width, b - 2.2 * length * V, b + 0.8, lambda Y, X, nz: amount * np.exp(
            -((X - a) / width) ** 2) * np.exp(-np.clip(b - Y, 0, None) / (length * V)), (M.ID_CLAD, ID_GRP))
    rows = np.arange(0.35, SLOPE - 0.3, 1.21)
    for i in range(130):                        # a fixing here and there has lost its cap
        v = rows[int(h(91, i) * len(rows)) % len(rows)]
        x = 0.25 * round(4 * (0.3 + 29.4 * h(92, i))) + 0.09
        k = h(93, i)
        run(x, v, 0.18 + 1.1 * k ** 3, 0.55 + 0.7 * k, 0.28 + 0.42 * h(94, i))
    for x, v in ((6.1, 6.4), (6.35, 6.4), (12.6, 4.9), (16.85, 8.8), (17.1, 8.8), (23.6, 4.9), (28.1, 7.6)):
        run(x, v, 1.6, 1.9, 0.85)               # and a few long ones


# ================================================================== painters
def paint_foot(c):
    """Cast concrete to WALL, a drip over it, and the sheet's foot."""
    y0, k, y1 = FOOT_Y, FOOT_Y + WALL * PPM, FOOT_Y + FOOT_H * PPM
    MK.concrete(c, y0, WALL * PPM, holes=(0.40, 1.10), joints=(0.75,), tone=0.12)
    MK.ribs(c, 0, ATLAS, k, y1 + PAD)
    for i in range(16):
        x = i * 64.0
        c.mul(x, x + 64, k, y1 + PAD, 1.0 + 0.085 * (h(16, i) - 0.5))
        c.mul(x + 1.0, x + 1.8, k, y1 + PAD, 0.84, ao=0.9)
    c.paint(0, ATLAS, k, k + 5.0, MK.ID_EDGE, 1.0, 1.0, height=0.045)
    c.mul(0, ATLAS, k - 2.4, k, 0.66, ao=0.7)


def blades(c, a, b, lo, hi, n):
    """A louvre's dark mouth and its *n* blades."""
    c.paint(a, b, lo, hi, MK.ID_DARK, 1.2, 0.6, height=-0.02)
    s = (hi - lo) / n
    for i in range(n):
        z = lo + (i + 0.30) * s
        c.paint(a, b, z, z + 0.52 * s, MK.ID_STEEL, 1.0, 0.8, height=0.0)
        c.mul(a, b, z, z + 0.16 * s, 0.70)


def paint_vent(c):
    a, b, lo, hi = MK.casing(c, R["vent"], CASE)
    blades(c, a, b, lo, hi, 8)


def paint_well(c):
    """A basement louvre's concrete face: two steel louvres in it."""
    x, y, w, ht, p = R["well"]
    c.paint(*bled(R["well"]), MK.ID_CONC, 1.0, 1.0, height=0.0)
    e, m = 0.14 * p, 0.07 * p
    for a, b in ((x + e, x + w / 2 - m), (x + w / 2 + m, x + w - e)):
        lo, hi = y + 0.16 * p, y + ht - 0.10 * p
        c.paint(a - 2, b + 2, lo - 2, hi + 2, MK.ID_EDGE, 0.9, 0.9, height=0.01)
        blades(c, a, b, lo, hi, 5)


def paint_pier(c):
    """A pier, foot to head: its arrises knocked, one level joint."""
    x, y, w, ht, p = R["pier"]
    c.paint(*bled(R["pier"]), MK.ID_CONC, 1.02, 1.0, height=0.0)
    c.mul(x - PAD, x + w + PAD, y + 0.75 * p - 0.6, y + 0.75 * p + 0.6, 0.76, ao=0.8)
    for q in ((x - PAD, x + 1.2), (x + w - 1.2, x + w + PAD)):
        c.mul(*q, y - PAD, y + ht + PAD, 1.07)
    for i in range(7):
        c.disc(x + w * (i % 2) + 1.5 * (1 - 2 * (i % 2)), y + p * (0.1 + 1.25 * h(61, i)), 0.8 + 1.6 * h(62, i),
               MK.ID_CONC, 0.80, 0.9, height=-0.008)


def paint_post(c):
    """A bumper post, black bands on its yellow, scuffed at bumper height."""
    x, y, w, _h, p = R["post"]
    c.paint(*bled(R["post"]), ID_SAFE, 1.0, 1.0, height=0.0)
    for z in (0.30, 0.70):
        c.paint(x - PAD, x + w + PAD, y + z * p, y + (z + 0.16) * p, MK.ID_RUBBER, 1.1, 1.0, height=0.0)
    for i, z in enumerate((0.50, 0.57, 0.63)):
        q = x + w * h(41, i)
        c.paint(max(x, q - 5), q + 2, y + z * p, y + z * p + 2.0, MK.ID_STEEL, 0.62, 1.0, height=0.0)


# =================================================================== weather
def foot_dust(w, x0, x1, y, y1, p, ids, amount, reach, wet=0.45):
    """Peat on what stands on the ground at row *y*: dry over about *reach*
    metres with a ragged edge, damp and darker at the very foot."""
    def z(Y):
        return np.clip((Y - y) / p, 0.0, None)
    w.coal(x0, x1, y - PAD, y1, lambda Y, X, nz: amount * np.exp(-(z(Y) * (1.2 - 0.4 * nz("big")) / reach) ** 2.8)
           * (0.80 + 0.20 * nz("blotch")) + 0.25 * nz("speck") * np.exp(-z(Y) / (0.8 * reach)), ids, dark=0.0)
    w.coal(x0, x1, y - PAD, min(y1, y + 0.7 * p), lambda Y, X, nz: wet * np.exp(-z(Y) / 0.13)
           * (0.5 + 0.5 * nz("blotch")), ids, dark=0.60)


def weather(c):
    M = MK
    w = TS.weather_for(c, steel=(ID_SAFE, ID_GALV, M.ID_CLAD))
    SEC.weather(w)
    weather_slope(w)
    y0, p, top = FOOT_Y, PPM, FOOT_Y + FOOT_H * PPM
    w.add("D", 0, ATLAS, y0 + WALL * p, top + PAD, lambda Y, X, nz: 0.05 + 0.08 * nz("big")
          + 0.10 * atlas.smoothstep(0.3, 1.6, nz("runs")), (M.ID_WALL,))    # as on the courses above
    w.coal(0, ATLAS, y0 + WALL * p, top + PAD, lambda Y, X, nz: 0.07 + 0.08 * nz("big"), (M.ID_WALL,), dark=0.05)
    foot_dust(w, 0, ATLAS, y0, top + PAD, p, (M.ID_CONC, M.ID_WALL, M.ID_EDGE), 0.80, 1.05)
    w.add("D", 0, ATLAS, y0, y0 + WALL * p, lambda Y, X, nz: 0.30 * atlas.smoothstep(0.4, 1.7, nz("runs"))
          * np.exp(-(y0 + WALL * p - Y) / 26.0), (M.ID_CONC,))
    w.add("G", 0, ATLAS, y0, y0 + 0.5 * p, lambda Y, X, nz: 0.20 * nz("blotch") * nz("big"), (M.ID_CONC,))
    w.coal(0, ATLAS, y0 + WALL * p, y0 + WALL * p + 9, lambda Y, X, nz: 0.30 + 0.35 * nz("blotch"), (M.ID_EDGE, M.ID_WALL))
    for n in DOORS:
        x, y, rw, rh, p = R[n]
        gate = n == "gate"
        ids = (M.ID_DOOR, M.ID_EDGE, M.ID_RUBBER, M.ID_HANDLE)
        foot_dust(w, x - PAD, x + rw + PAD, y, y + 2.2 * p, p, ids, 0.66 if gate else 0.50, 0.85 if gate else 0.45)
        w.coal(x - PAD, x + rw + PAD, y + rh - 0.12 * p, y + rh + PAD, lambda Y, X, nz: 0.35 + 0.5 * nz("blotch"),
               (M.ID_EDGE,), dark=0.10)         # on the head of its casing
        if gate:                                # on the joints between the panels
            w.coal(x, x + rw, y, y + rh, lambda Y, X, nz: 0.08 + 0.22 * atlas.smoothstep(0.3, 1.5, nz("runs")),
                   (M.ID_DOOR,), dark=0.05)
        else:
            w.spot(x + 0.20 * p, y + 1.02 * p, 0.10 * p, (M.ID_DOOR,))
    x, y, rw, rh, p = R["vent"]
    w.coal(x - PAD, x + rw + PAD, y - PAD, y + rh + PAD, lambda Y, X, nz: 0.14 + 0.50 * nz("blotch") * np.exp(
        -np.clip(Y - y, 0.0, None) / (0.30 * p)), (M.ID_EDGE, M.ID_STEEL), dark=0.10)
    x, y, rw, rh, p = R["well"]
    foot_dust(w, x - PAD, x + rw + PAD, y, y + rh + PAD, p, (M.ID_CONC, M.ID_EDGE, M.ID_STEEL), 0.80, 0.62)
    x, y, rw, rh, p = R["pier"]
    foot_dust(w, x - PAD, x + rw + PAD, y, y + rh + PAD, p, (M.ID_CONC,), 0.80, 1.05)
    w.runs(x - PAD, x + rw + PAD, y, y + rh + PAD, (M.ID_CONC,), 0.30, 26.0)
    x, y, rw, rh, p = R["post"]
    foot_dust(w, x - PAD, x + rw + PAD, y, y + rh + PAD, p, (ID_SAFE, M.ID_STEEL, M.ID_RUBBER), 0.80, 0.40)
    for n, v in (("edge", 0.14), ("conct", 0.50), ("kerb", 0.45), ("conc", 0.30), ("zinc", 0.26), ("grate", 0.25), ("rail", 0.08)):
        x, y, rw, rh = PATCHES[n]
        w.coal(x - PAD, x + rw + PAD, y - PAD, y + rh + PAD, v, dark=0.05)
    for f in FLOORS.values():
        DF.weather(w, f, M.ID_FLOOR, bleed=PAD)
        x, y, rw, rh = f.rect
        w.coal(x - PAD, x + rw + PAD, y - PAD, y + rh + PAD, lambda Y, X, nz: 0.35 + 0.25 * nz("blotch"),
               (M.ID_FLOOR,), dark=0.25)


# ==================================================================== checks
def check_regions():
    rects = {k: v[:4] for k, v in R.items()}
    rects.update(SEC.regions())
    rects.update({"patch_" + k: r for k, r in PATCHES.items()})
    bad = atlas.region_problems(rects, ATLAS, bands_top=TOP_Y + SEC.H)
    bad += ["%s reaches the foot band" % n for n, r in rects.items() if r[1] + r[3] > FOOT_Y - 2 * PAD]
    if FOOT_Y + FOOT_H * PPM + 2 * PAD > SLOPE_Y or SLOPE_Y1 + PAD > ATLAS:
        bad.append("the bands meet")
    if bad:
        raise ValueError("atlas layout: " + "; ".join(bad))


# ================================================================== painting
def paint(ss=atlas.SS):
    """Paint once: ids, shade, AO and height. Colour comes later, per variant."""
    check_regions()
    c = atlas.Canvas(ATLAS, ss, PPM)
    SEC.paint(c)
    paint_foot(c)
    paint_slope(c)
    MK.section_door(c, R["gate"], *GATE, panels=6, lights=(0.18, 0.50, 0.82), row=2)
    MK.steel_door(c, R["entry"], CASE)
    MK.steel_door(c, R["exit"], CASE, light=False)
    paint_vent(c)
    paint_well(c)
    paint_pier(c)
    paint_post(c)
    for f in FLOORS.values():
        DF.paint(c, f, MK.ID_FLOOR, bleed=PAD)
    atlas.paint_patches(c, PATCHES, {n: PATCH_SPEC[n] for n in PATCHES})
    MK.grain(c)
    weather(c)
    c.pad()
    return c


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "export":
        for q in MK.export(ASSET, os.path.join(HERE, "export"), paint(), VARIANTS, SURFACE, FIXED,
                           dusty=(MK.ID_WALL, MK.ID_DOOR, MK.ID_EDGE, MK.ID_STEEL, MK.ID_CLAD)):
            print(q)
    else:
        print(__doc__)
