# SPDX-License-Identifier: GPL-3.0-or-later

"""Texture set of metsatyomaan_taukokoppi, and the numbers its mesh shares.

    python3 facade_atlas.py export

writes export/: an albedo per colour, and one ORM, normal map and emission
mask for all of them. build.py imports this module, so the layout, the walls
and their openings are stated here once.

Build frame: x along the front from the skids' left ends, 0..6.18; y from the
step's outer edge back, 0..2.98; z up.

The sheet. The cabin is small, so nothing repeats: each wall is one picture
from the floor frame's underside to the roof, its openings painted in place,
and the roof is another. A tier that cuts an opening back samples the same
picture as one that leaves it flat. Then a skid's side, the step's grating,
the small faces and flat patches. scripts/mill_kit.py paints what it can.
"""

import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "scripts"))
import atlas  # noqa: E402
import basin_kit as BK  # noqa: E402
import mill_kit as MK  # noqa: E402
import weathering  # noqa: E402
from mill_kit import ATLAS, LIT_FACTOR, PAD, PPM, bled, size  # noqa: E402,F401

ASSET = "metsatyomaan_taukokoppi"
DEFAULT_VARIANT = "light_grey"
VARIANTS = dict(MK.PEAT)                        # the peat works' colours: one contractor's cabins

# ================================================================== the cabin
SKID = 0.14                                     # the skids stand out this far at either end
X0, XR = SKID, SKID + 5.90                      # the left and right walls
YF, YR = 0.42, 2.86                             # the front and rear walls
ZF, FLOOR = 0.20, 0.30                          # the floor frame's underside, the floor and the sheet's foot
H, ROOF_T, FALL = 2.70, 0.07, 1.0 / 11.0        # the roof's front edge, its thickness, its fall to the rear
EAVE_F, EAVE_R, EAVE_S = 0.10, 0.05, 0.04       # its overhangs: front, rear, sides
CASE = 0.05
WIN_D, DOOR_D = 0.07, 0.08
RIB = 0.125                                     # the sheet's level ribs


def roof_z(y):
    """The roof's top over plan depth *y*."""
    return H - (y - (YF - EAVE_F)) * FALL


# wall -> (its plan ends, [(opening, s of its middle, z, width, height)]):
# walked anticlockwise, s from the first end
WALLS = {
    "front": ((X0, YF), (XR, YF), [("door", 1.30, FLOOR, 0.90, 2.00), ("win", 3.95, 1.25, 1.50, 1.00)]),
    "right": ((XR, YF), (XR, YR), [("gwin", 1.22, 1.25, 1.00, 1.00)]),
    "rear": ((XR, YR), (X0, YR), []),
    "left": ((X0, YR), (X0, YF), []),
}
LENGTH = {n: abs(q[0] - p[0]) + abs(q[1] - p[1]) for n, (p, q, _o) in WALLS.items()}
TOP = roof_z(YF) - ROOF_T                       # the front wall's top, the highest

STEP_W, STEP_D, STEP_Z = 1.10, 0.36, 0.15       # one step, half-way up to the floor
LAMP = (0.13, 0.22)
INLET = (0.34, 0.44)                            # the generator lead's box on the rear
LONG = XR - X0 + 2 * SKID                       # a skid's length
SKID_T = 0.125                                  # its height; the bearers across it carry the floor frame
BEARERS, BEAR_W = tuple(SKID + 0.12 + i * 1.415 for i in range(5)), 0.10     # from the skid's end, near sides

ID_FRAME, ID_WOOD, ID_SHEET = 10, 11, 12
SURFACE = {ID_FRAME: (0.58, 0.0), ID_WOOD: (0.86, 0.0), ID_SHEET: (0.55, 0.0),
           **{i: BK.SURFACE[i] for i in (BK.ID_GALV, BK.ID_GRATE)}}
FIXED = {ID_FRAME: (54, 56, 58), ID_WOOD: (124, 110, 90), ID_SHEET: (112, 116, 117),
         **{i: BK.FIXED[i] for i in (BK.ID_GALV, BK.ID_GRATE)}}
ALL_BUT_FRAME = tuple(i for i in range(256) if i != ID_FRAME)      # dark already: mud shows more on it
MUD = (106, 92, 74)                             # dried forest-road mud, sRGB

# ==================================================================== layout
EQ = 96.0                                       # px a metre on the small faces
R, _y1 = MK.shelves([
    {"front": size(LENGTH["front"], TOP - ZF), "left": size(LENGTH["left"], TOP - ZF),
     "right": size(LENGTH["right"], TOP - ZF)},
    {"rear": size(LENGTH["rear"], TOP - ZF), "grate": size(STEP_W, STEP_D), "inlet": size(*INLET, EQ),
     "lamp": size(*LAMP, EQ)},
    {"roof": size(XR - X0 + 2 * EAVE_S, YR - YF + EAVE_F + EAVE_R)},
    {"skid": size(LONG, ZF)}], 6.0)
_ry = R["roof"][1]
# large patches: they keep their tone on coarse mips
PATCHES = {n: (550.0 + 72 * (i % 6), _ry + 56.0 * (i // 6), 60.0, 44.0) for i, n in enumerate(
    ("edge", "reveal", "soffit", "dusty", "galv", "galvd", "dark", "frame", "wood", "end", "cab", "lamp"))}
PATCH_SPEC = {**{n: MK.PATCH_SPEC[n] for n in ("edge", "reveal", "soffit", "dark", "cab", "lamp")},
              "dusty": (MK.ID_EDGE, 1.0, 1.0), "galv": BK.PATCH_SPEC["galv"], "galvd": BK.PATCH_SPEC["galvd"],
              "frame": (ID_FRAME, 1.0, 0.9), "wood": (ID_WOOD, 0.95, 0.9), "end": (ID_WOOD, 0.78, 0.85)}


# ================================================================== painters
def sheet(c, r):
    """A wall from the frame's underside: the floor frame's channel, then the
    sheet with its level ribs between two corner flashings."""
    x, y, w, h, p = r
    a, b, _lo, hi = bled(r)
    foot = y + (FLOOR - ZF) * p
    c.paint(a, b, y - PAD, foot, ID_FRAME, 0.85, 0.85, height=-0.010)
    for z0, z1 in ((0.0, 0.022), (FLOOR - ZF - 0.03, FLOOR - ZF)):
        c.paint(a, b, y + z0 * p - (0 if z0 else PAD), y + z1 * p, ID_FRAME, 1.12, 1.0, height=0.0)
    sy, sx, Y, _X = c.field(a, b, foot, hi)
    t = ((Y - foot) / (RIB * p)) % 1.0
    up = atlas.smoothstep(0.08, 0.26, t) * (1.0 - atlas.smoothstep(0.62, 0.80, t))
    c.mid[sy, sx], c.shade[sy, sx], c.ao[sy, sx] = MK.ID_WALL, 0.915 + 0.085 * up, 0.89 + 0.11 * up
    c.height[sy, sx] = 0.010 * up
    e = 0.08 * p
    for q0, q1, dark in ((a, x + e, x + e), (x + w - e, b, x + w - e - 1.0)):
        c.mul(dark, dark + 1.0, foot, hi, 0.72, ao=0.8)
        c.paint(q0, q1, foot, hi, MK.ID_EDGE, 1.0, 1.0, height=0.018)
    c.mul(a, b, foot, foot + 1.0, 0.74, ao=0.8)


def joint(c, wall, s):
    """An upright cover strip where two lengths of sheet meet."""
    x, y, _w, _h, p = R[wall]
    m, lo, hi = x + s * p, y + (FLOOR - ZF) * p, bled(R[wall])[3]
    c.mul(m - 3.0, m + 3.0, lo, hi, 0.80, ao=0.85)
    c.paint(m - 2.0, m + 2.0, lo, hi, MK.ID_WALL, 0.97, 1.0, height=0.016)


def head_shade(c, wall):
    """The soft occlusion under the roof's edge, along its fall."""
    r = x, y, w, h, p = R[wall]
    a, b, lo, hi = bled(r)
    sy, sx, Y, X = c.field(a, b, lo, hi)
    s = np.clip((X - x) / p, 0.0, w / p)
    depth = {"front": YF + 0 * s, "rear": YR + 0 * s, "right": YF + s, "left": YR - s}[wall]
    d = (roof_z(depth) - ROOF_T - ZF) * p - (Y - y)
    k = np.where(d < 2.5, 0.76, np.where(d < 6.0, 0.92, 1.0)).astype(np.float32)
    c.shade[sy, sx] *= k
    c.ao[sy, sx] *= k


def inset(c, r, fn):
    """Paint an opening within the wall's picture: *fn* bleeds past its
    region as a shelf's picture must, so what lay round it is put back."""
    sy, sx, Y, X = c.field(*bled(r, PAD + 2))
    x, y, w, h, _p = r
    out = (X < x) | (X > x + w) | (Y < y) | (Y > y + h)
    layers = (c.mid, c.shade, c.ao, c.height)
    kept = [a[sy, sx].copy() for a in layers]
    fn()
    for a, k in zip(layers, kept):
        a[sy, sx] = np.where(out, k, a[sy, sx])


def opening(wall, o):
    """Opening *o*'s region in its wall's picture, casing included; a door has
    none at its foot."""
    x, y, _w, _h, p = R[wall]
    n, s, z, w, h = o
    foot = 0.0 if n == "door" else CASE
    return (x + (s - w / 2 - CASE) * p, y + (z - foot - ZF) * p, (w + 2 * CASE) * p, (h + foot + CASE) * p, p)


def door(c, r):
    """A plain steel leaf: a small square light at eye level, two pressed
    panels' edges, a handle and the bar lock's hasp."""
    a, b, lo, hi = MK.casing(c, r, CASE, foot=True)
    p = r[4]
    c.paint(a, b, lo - PAD, hi, MK.ID_DOOR, 1.0, 1.0, height=0.0)
    for q in ((a, a + 1.2), (b - 1.2, b)):
        c.mul(*q, lo, hi, 0.6, ao=0.7)
    c.mul(a, b, hi - 1.4, hi, 0.6, ao=0.7)
    m = (a + b) / 2
    z0, z1 = lo + 0.18 * p, lo + 0.88 * p       # the lower panel, pressed in
    c.mul(a + 0.12 * p, b - 0.12 * p, z0, z1, 0.80, ao=0.85)
    c.paint(a + 0.12 * p + 1.0, b - 0.12 * p - 1.0, z0 + 1.0, z1 - 1.0, MK.ID_DOOR, 0.98, 1.0, height=-0.006)
    MK.pane(c, m - 0.21 * p, m + 0.21 * p, lo + 1.24 * p, lo + 1.78 * p)
    c.paint(a + 2, b - 2, lo, lo + 4.0, MK.ID_HANDLE, 0.8, 1.0, height=0.003)
    x, z = b - 0.09 * p, lo + 1.03 * p          # the handle, on the lamp's side
    c.paint(x - 1.5, x + 1.5, z - 5, z + 5, MK.ID_HANDLE, 1.0, 0.9, height=0.01)
    c.stroke((x, z + 1), (x - 8, z + 1), 2.2, MK.ID_HANDLE, 1.0, 0.9, height=0.03)
    c.paint(b - 0.13 * p, b, lo + 1.16 * p, lo + 1.20 * p, MK.ID_HANDLE, 0.8, 0.9, height=0.012)
    for f in (0.12, 0.5, 0.88):                 # hinges on the other side
        q = lo + f * (hi - lo)
        c.paint(a - 1.0, a + 1.6, q - 3.5, q + 3.5, MK.ID_HANDLE, 0.7, 0.9, height=0.012)


def paint_openings(c):
    for wall, (_p, _q, items) in WALLS.items():
        for o in items:
            r = x, y, w, h, _pp = opening(wall, o)
            c.mul(x - 1.2, x + w + 1.2, y - (0.0 if o[0] == "door" else 2.0), y + h + 1.0, 0.80, ao=0.85)
            if o[0] == "door":
                inset(c, r, lambda: door(c, r))
            else:
                inset(c, r, lambda: MK.window(c, r, CASE, 2 if o[3] > 1.2 else 1, frame=3.5))


def grille(c, wall, s, z, w=0.26, h=0.20):
    """A small air grille in a wall, *z* over the ground."""
    x, y, _w, _h, p = R[wall]
    a, b, lo, hi = x + (s - w / 2) * p, x + (s + w / 2) * p, y + (z - ZF - h / 2) * p, y + (z - ZF + h / 2) * p
    c.mul(a - 1, b + 1, lo - 1.6, hi + 0.6, 0.78, ao=0.85)
    c.paint(a, b, lo, hi, MK.ID_EDGE, 1.0, 1.0, height=0.022)
    for i in range(3):
        q = lo + 2.0 + i * (hi - lo - 4.0) / 3
        c.paint(a + 2, b - 2, q, q + 1.6, MK.ID_DARK, 1.1, 0.6, height=0.010)


def paint_inlet(c):
    """The generator lead's box: a door, its latch and the hooded socket."""
    x, y, w, h, p = R["inlet"]
    c.paint(*bled(R["inlet"]), MK.ID_CAB, 0.92, 1.0, height=0.0)
    m, z = 0.03 * p, y + 0.15 * p
    c.mul(x + m, x + w - m, z, y + h - m, 0.62, ao=0.75)
    c.paint(x + m + 1.2, x + w - m - 1.2, z + 1.2, y + h - m - 1.2, MK.ID_CAB, 0.98, 1.0, height=0.004)
    c.disc(x + w - m - 4.5, (z + y + h - m) / 2, 1.6, MK.ID_HANDLE, 1.0, 1.0, height=0.008)
    cx, cy = x + w / 2, y + 0.075 * p
    c.disc(cx, cy, 5.2, MK.ID_RUBBER, 1.2, 0.9, height=0.012)
    c.disc(cx, cy, 3.2, MK.ID_DARK, 0.8, 0.6, height=-0.005)


def paint_lamp(c):
    """The bulkhead lamp's face: a lens in a dark rim, a guard bar across it."""
    x, y, w, h, _p = R["lamp"]
    c.paint(*bled(R["lamp"]), MK.ID_EDGE, 0.8, 1.0, height=0.0)
    c.paint(x + 2.0, x + w - 2.0, y + 2.5, y + h - 2.5, MK.ID_LAMP, 1.0, 1.0, height=0.004)
    c.paint(x + 2.0, x + w - 2.0, y + h / 2 - 0.7, y + h / 2 + 0.7, MK.ID_EDGE, 0.8, 1.0, height=0.008)


def paint_roof(c):
    """Profiled sheet, its ribs down the fall, in a thin edge flashing."""
    x, y, w, h, p = R["roof"]
    a, b, lo, hi = bled(R["roof"])
    MK.ribs(c, a, b, lo, hi, x_ref=x, mid=ID_SHEET)
    for i, q in enumerate(np.arange(1.0, w / p, 1.0)):      # the sheets' laps
        c.mul(x + q * p, x + q * p + 1.0, lo, hi, 0.80)
    e = 0.06 * p
    for r in ((a, x + e, lo, hi), (x + w - e, b, lo, hi), (a, b, lo, y + e)):
        c.paint(*r, MK.ID_EDGE, 1.0, 1.0, height=0.036)


def paint_skid(c):
    """A skid's side: one squared log, grained along it, checked and bolted;
    over it the bearers' ends and the dark between them, which the far tiers
    show here instead of the gap."""
    x, y, w, _h, p = R["skid"]
    a, b, lo, hi = bled(R["skid"])
    h = SKID_T * p
    c.paint(a, b, lo, hi, ID_WOOD, 1.0, 0.95, height=0.0)
    sl = c.sl(a, b, lo, hi)
    c.shade[sl] *= 1.0 + 0.10 * atlas.noise(c, 51, 0.6, 22.0)[sl] + 0.05 * atlas.noise(c, 52, 3.0, 40.0)[sl]
    for i in range(9):                          # drying checks
        u, v, n = (float(atlas.hash_unit(61, i, k)) for k in range(3))
        q, z = x + u * (w - 50), y + 3 + v * (h - 6)
        c.stroke((q, z), (q + 14 + 34 * n, z + 0.8 * (n - 0.5)), 0.7, ID_WOOD, 0.55, 0.7, height=-0.006)
    for s in (0.45, 1.75, 3.09, 4.43, 5.73):    # the frame's bolts
        c.disc(x + s * p, y + 0.62 * h, 1.3, MK.ID_HANDLE, 0.6, 0.9, height=0.006)
    c.paint(a, b, y + h + 0.6, hi, MK.ID_DARK, 1.2, 0.6, height=0.0)
    for s in BEARERS:
        c.paint(x + s * p, x + (s + BEAR_W) * p, y + h + 0.6, hi, ID_WOOD, 0.80, 0.85, height=0.0)


# ==================================================================== checks
def check_regions():
    rects = {k: v[:4] for k, v in R.items()}
    rects.update({"patch_" + k: r for k, r in PATCHES.items()})
    bad = atlas.region_problems(rects, ATLAS)
    if bad:
        raise ValueError("atlas layout: " + "; ".join(bad))


# =================================================================== weather
def weather(c):
    """A forest road's wear: mud thrown up from below, thinning out within
    half a metre, on the step and the skids; needles and algae on the roof and
    the shaded rear; then ordinary dirt, chalking and rain runs."""
    M = MK
    w = weathering.Weather(c, clean=(M.ID_GLASS, M.ID_LAMP), steel=(BK.ID_GALV, BK.ID_GRATE, M.ID_HANDLE, M.ID_CAB),
                           coal_dust=MUD)
    w.grime(0.045)
    w.fade((M.ID_WALL, M.ID_EDGE, M.ID_DOOR, ID_SHEET), 0.10, 0.02)
    w.wash((M.ID_WALL,), 0.022)
    for name in WALLS:
        r = x, y, rw, h, p = R[name]
        a, b, lo, hi = bled(r)
        w.coal(a, b, lo, hi, lambda Y, X, nz, y=y, p=p: (
            0.72 * np.exp(-(np.clip((Y - y) / p, 0.0, None) / (0.22 + 0.22 * nz("big"))) ** 1.3)
            * (0.45 + 0.55 * nz("blotch"))
            + 0.30 * np.exp(-(np.clip((Y - y) / p, 0.0, None) / 0.75) ** 2) * nz("blotch")
            + 0.45 * nz("speck") * np.exp(-np.clip((Y - y) / p, 0.0, None) / 0.40)),
               ALL_BUT_FRAME, dark=0.05)
        w.coal(a, b, lo, hi, lambda Y, X, nz: 0.08 + 0.16 * nz("blotch"), (ID_FRAME,), dark=0.2)
        w.runs(a, b, y + 0.9 * p, y + h, (M.ID_WALL,), 0.17, 34.0)
        for o in WALLS[name][2]:
            ox, oy, ow, _oh, _p = opening(name, o)
            if o[0] == "door":
                w.spot(ox + ow - (CASE + 0.12) * p, oy + 1.02 * p, 0.10 * p, (M.ID_DOOR,), 0.20)
            else:                               # washed down the sheet from the sill's ends
                for q in (ox + 2.0, ox + ow - 2.0):
                    w.add("D", q - 4, q + 4, oy - 0.7 * p, oy, lambda Y, X, nz, q=q, t=oy: 0.42 * np.exp(
                        -((X - q) / 1.8) ** 2 - (t - Y) / (0.30 * 64)) * (0.5 + 0.5 * nz("blotch")), (M.ID_WALL,))
    for name, v in (("rear", 0.22), ("left", 0.12)):        # the side toward the trees
        x, y, rw, h, p = R[name]
        w.bloom(x - PAD, x + rw + PAD, y + 0.1 * p, y + 1.3 * p, (M.ID_WALL, M.ID_EDGE), v)
    a, b, lo, hi = bled(R["grate"])
    w.coal(a, b, lo, hi, lambda Y, X, nz: 0.20 + 0.45 * nz("blotch") * nz("big") + 0.3 * nz("speck"), dark=0.12)
    a, b, lo, hi = bled(R["skid"])
    y, h = R["skid"][1], R["skid"][3]
    w.coal(a, b, lo, hi, lambda Y, X, nz: 0.14 + 0.50 * np.exp(-np.clip(Y - y, 0, None) / 4.5) * nz("blotch"),
           dark=0.35)
    w.bloom(a, b, lo, hi, (ID_WOOD,), 0.20)
    a, b, lo, hi = bled(R["roof"])
    w.bloom(a, b, lo, hi, (ID_SHEET,), 0.12)
    w.coal(a, b, lo, hi, lambda Y, X, nz: 0.04 + 0.14 * nz("big") * nz("blotch") + 0.22 * nz("speck") * nz("big"),
           dark=0.25)
    x, y, rw, h, p = R["inlet"]
    w.coal(*bled(R["inlet"]), lambda Y, X, nz: 0.04 + 0.12 * nz("blotch"), dark=0.0)
    for n, v in (("dusty", 0.14), ("galvd", 0.22), ("galv", 0.10), ("wood", 0.16), ("end", 0.24), ("frame", 0.20)):
        x, y, pw, ph = PATCHES[n]
        w.coal(x - PAD, x + pw + PAD, y - PAD, y + ph + PAD,
               lambda Y, X, nz, v=v: v * (0.7 + 0.6 * nz("blotch")), dark=0.0)


# ================================================================== painting
def paint(ss=atlas.SS):
    """Paint once: ids, shade, AO and height. Colour comes later, per variant."""
    check_regions()
    c = atlas.Canvas(ATLAS, ss, PPM)
    for name in WALLS:
        sheet(c, R[name])
    joint(c, "front", 2.62)
    joint(c, "rear", 1.95)
    joint(c, "rear", 3.95)
    for name in WALLS:
        head_shade(c, name)
    paint_openings(c)
    grille(c, "left", 0.55, 2.18)
    grille(c, "rear", 5.35, 2.18)
    grille(c, "rear", 0.55, 0.62)
    BK.grating(c, R["grate"], STEP_W + 1.0)
    paint_inlet(c)
    paint_lamp(c)
    paint_roof(c)
    paint_skid(c)
    atlas.paint_patches(c, PATCHES, PATCH_SPEC)
    MK.grain(c)
    weather(c)
    c.pad()
    return c


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "export":
        for q in MK.export(ASSET, os.path.join(HERE, "export"), paint(), VARIANTS, surface=SURFACE, fixed=FIXED,
                           dusty=(MK.ID_WALL, MK.ID_DOOR, MK.ID_EDGE, ID_FRAME, ID_SHEET)):
            print(q)
    else:
        print(__doc__)
