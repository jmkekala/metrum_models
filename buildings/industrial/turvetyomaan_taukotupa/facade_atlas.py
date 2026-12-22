# SPDX-License-Identifier: GPL-3.0-or-later

"""Texture set of turvetyomaan_taukotupa, and the numbers its mesh shares.

    python3 facade_atlas.py export

writes export/: an albedo per colour, and one ORM, normal map and emission
mask for all of them. build.py imports this module, so the layout, the walls
and their openings are stated here once.

Build frame: x along the front from the roof's left edge, 0..8.6; y from the
steps' outer side back, 0..4.1; z up.

The sheet. The cabin is small, so nothing repeats: each wall is one picture
from the ground to the roof's edge, its openings painted in place, and the
roof is another. A tier that cuts an opening back samples the same picture as
one that leaves it flat. Then the steps' grating, the equipment's faces and
flat patches. scripts/mill_kit.py paints what the peat works share.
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

ASSET = "turvetyomaan_taukotupa"
DEFAULT_VARIANT = "light_grey"
VARIANTS = dict(MK.PEAT)

# ================================================================== the cabin
EDGE = 0.03                                     # the roof's edge stands out this far all round
X0, XR = EDGE, EDGE + 8.20                      # its left and right walls
YF, YR = 1.00, 3.90                             # its front and rear walls
ZF, ZW, Z1, H = 0.20, 0.40, 2.86, 3.00          # the skid frame, the sheet's foot, the walls' top, the roof's ridge
ZE = 2.97                                       # the roof's edge
SET = 0.10                                      # the skirt under the frame stands back this far
FLOOR = 0.57                                    # the floor, three risers up
CASE = 0.06
WIN_D, DOOR_D = 0.08, 0.10
RIB = 0.125                                     # the fine sheet's rib to rib

# wall -> (its plan ends, [(opening, s of its middle, z, width, height)]):
# walked anticlockwise, s from the first end
WALLS = {
    "front": ((X0, YF), (XR, YF), [("winl", 1.80, 1.50, 1.50, 1.10), ("door", 4.25, FLOOR, 1.00, 2.10),
                                   ("winr", 6.55, 1.50, 1.50, 1.10)]),
    "right": ((XR, YF), (XR, YR), []),
    "rear": ((XR, YR), (X0, YR), [("rwin", 3.30, 1.80, 0.90, 0.80), ("rwin2", 6.00, 1.80, 0.90, 0.80)]),
    "left": ((X0, YR), (X0, YF), []),
}
LENGTH = {n: abs(q[0] - p[0]) + abs(q[1] - p[1]) for n, (p, q, _o) in WALLS.items()}

# the steps: risers, their height and going, the clear width, the landing's length
RISERS, RISE, GOING, STAIR_W, LANDING = 3, FLOOR / 3, 0.28, 0.89, 1.30
BENCH = (1.80, 0.36)                            # its length and depth
UNIT = (0.80, 0.58)                             # the heat pump's face
METER = (0.50, 0.75)
LAMP = (0.22, 0.14)

ID_SKIRT, ID_FRAME, ID_WOOD, ID_YELLOW, ID_BRISTLE = range(10, 15)
SURFACE = {ID_SKIRT: (0.70, 0.0), ID_FRAME: (0.55, 0.0), ID_WOOD: (0.80, 0.0), ID_YELLOW: (0.50, 0.0),
           ID_BRISTLE: (0.90, 0.0), **{i: BK.SURFACE[i] for i in (BK.ID_GALV, BK.ID_GRATE)}}
FIXED = {ID_SKIRT: (52, 52, 51), ID_FRAME: (50, 53, 56), ID_WOOD: (142, 128, 108), ID_YELLOW: (196, 158, 52),
         ID_BRISTLE: (66, 54, 45), **{i: BK.FIXED[i] for i in (BK.ID_GALV, BK.ID_GRATE)}}
PEAT = (116, 86, 68)                            # dry peat dust, sRGB
ALL = tuple(range(256))

# ==================================================================== layout
EQ = 96.0                                       # px a metre on the small equipment's faces
R, _y1 = MK.shelves([
    {"front": size(LENGTH["front"], Z1), "left": size(LENGTH["left"], Z1), "right": size(LENGTH["right"], Z1),
     "meter": size(*METER, EQ)},
    {"rear": size(LENGTH["rear"], Z1), "grate": size((RISERS - 1) * GOING + LANDING, STAIR_W + 0.104),
     "unit": size(*UNIT, EQ), "bench": size(*BENCH), "lamp": size(*LAMP, EQ)},
    {"roof": size(XR - X0 + 2 * EDGE, YR - YF + 2 * EDGE)}], 6.0)
_ry = R["roof"][1]
# large patches: they keep their tone on coarse mips
PATCHES = {n: (550.0 + 72 * (i % 6), _ry + 56.0 * (i // 6), 60.0, 44.0) for i, n in enumerate(
    ("edge", "reveal", "soffit", "dusty", "galv", "galvd", "dark", "conc", "cab", "wood", "bristle", "lamp"))}
PIPE_STRIP = (_y1 + 6.0, _y1 + 14.0)            # the handrail, full rows
PATCH_SPEC = {**{n: MK.PATCH_SPEC[n] for n in ("edge", "reveal", "soffit", "dark", "conc", "cab", "lamp")},
              "dusty": (MK.ID_EDGE, 1.0, 1.0), "galv": BK.PATCH_SPEC["galv"], "galvd": BK.PATCH_SPEC["galvd"],
              "wood": (ID_WOOD, 0.90, 0.95), "bristle": (ID_BRISTLE, 1.0, 0.8)}


# ================================================================== painters
def sheet(c, r):
    """A wall from the ground: the dark skirt, the skid frame's beam, the
    fine-ribbed sheet between its corner flashings, the roof edge's shade."""
    x, y, w, h, p = r
    a, b, _lo, hi = bled(r)
    c.paint(a, b, y - PAD, y + ZF * p, ID_SKIRT, 1.0, 0.75, height=-0.02)
    for i in range(1, int(w / p / 1.2) + 1):    # the skirt's panels
        q = x + i * 1.2 * p
        c.mul(q - 0.5, q + 0.5, y - PAD, y + ZF * p, 0.6)
    c.mul(a, b, y + (ZF - 0.05) * p, y + ZF * p, 0.6, ao=0.5)
    c.paint(a, b, y + ZF * p, y + ZW * p, ID_FRAME, 0.80, 0.85, height=-0.015)
    for z0, z1 in ((ZF, ZF + 0.03), (ZW - 0.045, ZW - 0.012)):
        c.paint(a, b, y + z0 * p, y + z1 * p, ID_FRAME, 1.12, 1.0, height=0.0)
    sy, sx, _Y, X = c.field(a, b, y + ZW * p, hi)
    t = ((X - x) / (RIB * p)) % 1.0
    up = atlas.smoothstep(0.10, 0.24, t) * (1.0 - atlas.smoothstep(0.60, 0.74, t))
    c.mid[sy, sx], c.shade[sy, sx], c.ao[sy, sx] = MK.ID_WALL, 0.89 + 0.11 * up, 0.88 + 0.12 * up
    c.height[sy, sx] = 0.02 + 0.014 * up
    for q0, q1, dark in ((a, x + 0.07 * p, x + 0.07 * p), (x + w - 0.07 * p, b, x + w - 0.07 * p - 1.0)):
        c.mul(dark, dark + 1.0, y + ZW * p, hi, 0.72, ao=0.8)
        c.paint(q0, q1, y + ZW * p, hi, MK.ID_EDGE, 1.0, 1.0, height=0.036)
    c.mul(a, b, y + ZW * p, y + ZW * p + 1.0, 0.75, ao=0.85)
    c.mul(a, b, y + h - 2.5, hi, 0.74, ao=0.8)
    c.mul(a, b, y + h - 6.0, y + h - 2.5, 0.92, ao=0.9)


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
    """Opening *o*'s region in its wall's picture, casing included."""
    x, y, _w, _h, p = R[wall]
    _n, s, z, w, h = o
    return (x + (s - w / 2 - CASE) * p, y + (z - CASE) * p, (w + 2 * CASE) * p, (h + 2 * CASE) * p, p)


def paint_openings(c):
    for wall, (_p, _q, items) in WALLS.items():
        for o in items:
            r = x, y, w, h, p = opening(wall, o)
            shadow = (x - 1.2, x + w + 1.2, y - 2.0, y + h + 1.0)
            c.mul(*shadow, 0.80, ao=0.85)
            if o[0] == "door":
                e = CASE * p
                inset(c, r, lambda: (c.paint(*bled(r), MK.ID_EDGE, 1.0, 1.0, height=0.04),
                                     MK.steel_door(c, (x, y + e, w, h - e, p), CASE)))
            else:
                inset(c, r, lambda: MK.window(c, r, CASE, 2 if o[3] > 1.2 else 1, frame=4.0))


def pockets(c, wall):
    """The two forklift pockets in the long sides' frame."""
    x, y, w, _h, p = R[wall]
    for s in (-1.0, 1.0):
        m = x + w / 2 + s * 1.0 * p
        c.paint(m - 0.20 * p, m + 0.20 * p, y + 0.225 * p, y + 0.355 * p, ID_FRAME, 1.15, 1.0, height=0.0)
        c.paint(m - 0.17 * p, m + 0.17 * p, y + 0.245 * p, y + 0.335 * p, MK.ID_DARK, 0.9, 0.5, height=-0.03)


def grille(c, wall, s, z, w=0.24, h=0.24):
    """A small air grille in a wall."""
    x, y, _w, _h, p = R[wall]
    a, b, lo, hi = x + (s - w / 2) * p, x + (s + w / 2) * p, y + (z - h / 2) * p, y + (z + h / 2) * p
    c.mul(a - 1, b + 1, lo - 1.6, hi + 0.6, 0.78, ao=0.85)
    c.paint(a, b, lo, hi, MK.ID_EDGE, 1.0, 1.0, height=0.045)
    n = 4
    for i in range(n):
        q = lo + 2.0 + i * (hi - lo - 4.0) / n
        c.paint(a + 2, b - 2, q, q + 1.5, MK.ID_DARK, 1.1, 0.6, height=0.02)


def paint_unit(c):
    """The heat pump's face: a round fan guard, a service panel beside it."""
    x, y, w, h, p = R["unit"]
    c.paint(*bled(R["unit"]), MK.ID_CAB, 1.0, 1.0, height=0.0)
    cx, cy, q = x + 0.31 * p, y + h / 2, 0.24 * p
    c.disc(cx, cy, q + 1.0, MK.ID_CAB, 0.72, 0.8, height=-0.004)
    c.disc(cx, cy, q, MK.ID_DARK, 1.3, 0.6, height=-0.02)
    for t in np.arange(0.18, 1.0, 0.18):
        c.disc(cx, cy, q * t + 0.7, MK.ID_CAB, 0.80, 0.9, inner=q * t - 0.7, height=0.0)
    for k in range(4):
        d = np.pi * (k / 4 + 0.125)
        v = (np.cos(d) * q, np.sin(d) * q)
        c.stroke((cx - v[0], cy - v[1]), (cx + v[0], cy + v[1]), 1.6, MK.ID_CAB, 0.85, 0.9, height=0.0)
    c.disc(cx, cy, 0.05 * p, MK.ID_CAB, 0.75, 0.9, height=0.002)
    c.mul(x + 0.62 * p, x + 0.62 * p + 1.2, y, y + h, 0.68, ao=0.8)
    c.paint(x + 0.66 * p, x + 0.76 * p, y + 0.44 * p, y + 0.49 * p, MK.ID_EDGE, 1.0, 1.0, height=0.001)


def paint_meter(c):
    """The electric meter's box: a door with a small window and a warning
    triangle, and its lock."""
    x, y, w, h, p = R["meter"]
    c.paint(*bled(R["meter"]), MK.ID_CAB, 0.92, 1.0, height=0.0)
    m = 0.035 * p
    c.mul(x + m, x + w - m, y + m, y + h - m, 0.62, ao=0.75)
    c.paint(x + m + 1.2, x + w - m - 1.2, y + m + 1.2, y + h - m - 1.2, MK.ID_CAB, 0.97, 1.0, height=0.004)
    cx, z = x + w / 2, y + 0.50 * p
    c.paint(cx - 0.11 * p, cx + 0.11 * p, z, z + 0.14 * p, MK.ID_RUBBER, 1.0, 0.9, height=0.006)
    c.paint(cx - 0.09 * p, cx + 0.09 * p, z + 0.02 * p, z + 0.12 * p, MK.ID_DARK, 1.5, 0.95, height=0.003)
    q, t = y + 0.20 * p, 0.17 * p                # the triangle, its black rim and bolt
    for k, mid, shade in ((1.0, MK.ID_RUBBER, 1.0), (0.72, ID_YELLOW, 1.0)):
        g = 0.866 * t * k
        zc = q + 0.29 * t

        def tri(X, Y, g=g, zc=zc, k=k):
            v = Y - (zc - 0.289 * t * k)
            return (v >= 0) & (np.abs(X - cx) <= (g - v) * 0.577)
        c.shape(cx - t, cx + t, q - t, q + 2 * t, tri, mid, shade, 1.0, 0.005)
    c.stroke((cx + 0.6, zc + 0.24 * t), (cx - 1.0, zc), 1.3, MK.ID_RUBBER, 1.0, 1.0)
    c.stroke((cx - 1.0, zc), (cx + 1.0, zc), 1.3, MK.ID_RUBBER, 1.0, 1.0)
    c.stroke((cx + 1.0, zc), (cx - 0.4, zc - 0.20 * t), 1.3, MK.ID_RUBBER, 1.0, 1.0)
    c.disc(x + w - m - 5.0, y + 0.34 * p, 1.7, MK.ID_HANDLE, 1.0, 1.0, height=0.01)


def paint_lamp(c):
    """The bulkhead lamp's face: a lens in a dark rim."""
    x, y, w, h, _p = R["lamp"]
    c.paint(*bled(R["lamp"]), MK.ID_EDGE, 0.8, 1.0, height=0.0)
    c.paint(x + 2.5, x + w - 2.5, y + 2.5, y + h - 2.5, MK.ID_LAMP, 1.0, 1.0, height=0.004)


def paint_bench(c):
    """Two planks from above, a dark slit between them."""
    x, y, w, h, p = R["bench"]
    c.paint(*bled(R["bench"]), ID_WOOD, 1.0, 1.0, height=0.0)
    sy, sx, Y, _X = c.field(*bled(R["bench"]))
    c.shade[sy, sx] *= np.where(Y > y + h / 2, 0.93, 1.03) * (1.0 + 0.06 * atlas.noise(c, 51, 24.0, 0.6)[sy, sx])


def paint_roof(c):
    """Felt in lengths across the roof, a thin metal edge round it."""
    x, y, w, h, p = R["roof"]
    c.paint(*bled(R["roof"]), MK.ID_ROOF, 1.0, 1.0, height=0.0)
    n = 9
    for i in range(n):
        q = x + i * w / n
        c.mul(q, q + w / n, y, y + h, 1.0 + 0.09 * (float(atlas.hash_unit(23, i)) - 0.5))
        if i:
            c.mul(q, q + 1.0, y, y + h, 0.78, ao=0.85)
            c.lift(q + 1.0, q + 5.0, y, y + h, 0.004)
    e = 0.07 * p
    a, b, lo, hi = bled(R["roof"])
    for r in ((a, x + e, lo, hi), (x + w - e, b, lo, hi), (a, b, lo, y + e), (a, b, y + h - e, hi)):
        c.paint(*r, MK.ID_EDGE, 1.0, 1.0, height=0.012)


# ==================================================================== checks
def check_regions():
    rects = {k: v[:4] for k, v in R.items()}
    rects.update({"patch_" + k: r for k, r in PATCHES.items()})
    bad = atlas.region_problems(rects, ATLAS)
    if PIPE_STRIP[1] + 4 > ATLAS or PIPE_STRIP[0] - 3 < max(y + h for _x, y, _w, h in rects.values()) + PAD:
        bad.append("the handrail's strip does not fit: %.0f to %.0f" % PIPE_STRIP)
    if bad:
        raise ValueError("atlas layout: " + "; ".join(bad))


# =================================================================== weather
def weather(c):
    """Peat dust, laid as weathering.py's settled dust in peat's own brown:
    thick on the skirt and the frame, thinning up the sheet to about a metre,
    on sills, the door's foot, the steps, the roof and level tops; wet and
    dark along the ground. Then ordinary dirt, chalking and rain runs."""
    M = MK
    w = weathering.Weather(c, clean=(M.ID_GLASS, M.ID_LAMP), steel=(BK.ID_GALV, BK.ID_GRATE, M.ID_HANDLE, M.ID_CAB),
                           coal_dust=PEAT)
    w.grime(0.04)
    w.fade((M.ID_WALL, M.ID_EDGE, M.ID_DOOR), 0.10, 0.02)
    w.wash((M.ID_WALL,), 0.022)
    low = (ID_SKIRT, ID_FRAME, M.ID_DARK)       # dark already: the same dust shows far more on them
    for name in WALLS:
        r = x, y, rw, h, p = R[name]
        a, b, lo, hi = bled(r)

        def dust(Y, X, nz, y=y, p=p):
            z = np.clip((Y - y) / p, 0.0, None)
            reach = 0.72 + 0.28 * nz("big")     # how high it climbs, from place to place
            return (0.98 * np.exp(-(z / reach) ** 1.5) * (0.66 + 0.34 * nz("blotch"))
                    + 0.40 * nz("speck") * np.exp(-z / 0.6) + 0.05 * nz("blotch"))
        w.coal(a, b, lo, hi, dust, tuple(i for i in ALL if i not in low), dark=0.0)
        w.coal(a, b, lo, hi, lambda Y, X, nz, f=dust: 0.30 * f(Y, X, nz), low, dark=0.0)
        w.coal(a, b, lo, y + 0.35 * p, lambda Y, X, nz, y=y, p=p: 0.30 * np.exp(
            -np.clip((Y - y) / p, 0.0, None) / 0.10) * (0.5 + 0.5 * nz("blotch")), dark=1.4)
        w.runs(a, b, y + 1.2 * p, y + h, (M.ID_WALL,), 0.16, 34.0)
        for o in WALLS[name][2]:
            ox, oy, ow, oh, _p = opening(name, o)
            if o[0] == "door":
                e = CASE * p
                w.coal(ox, ox + ow, oy, oy + 1.0 * p, lambda Y, X, nz, q=oy + e: 0.25 * np.exp(
                    -np.clip(Y - q, 0.0, None) / (0.22 * 64)) * (0.6 + 0.4 * nz("blotch")), dark=0.1)
                w.spot(ox + e + 0.14 * p, oy + e + 1.02 * p, 0.10 * p, (M.ID_DOOR,), 0.20)
            else:                               # dust on the sill, washed down the sheet from its ends
                w.coal(ox, ox + ow, oy, oy + CASE * p + 3.0, lambda Y, X, nz: 0.22 + 0.30 * nz("blotch"), dark=0.0)
                for q in (ox + 2.0, ox + ow - 2.0):
                    w.add("D", q - 4, q + 4, oy - 0.8 * p, oy, lambda Y, X, nz, q=q, t=oy: 0.42 * np.exp(
                        -((X - q) / 1.8) ** 2 - (t - Y) / (0.30 * 64)) * (0.5 + 0.5 * nz("blotch")), (M.ID_WALL,))
    a, b, lo, hi = bled(R["grate"])
    w.coal(a, b, lo, hi, lambda Y, X, nz: 0.18 + 0.42 * nz("blotch") * nz("big") + 0.3 * nz("speck"), dark=0.15)
    a, b, lo, hi = bled(R["roof"])
    w.coal(a, b, lo, hi, lambda Y, X, nz: 0.05 + 0.16 * nz("big") * nz("blotch"), dark=0.0)
    a, b, lo, hi = bled(R["bench"])
    w.coal(a, b, lo, hi, lambda Y, X, nz: 0.06 + 0.18 * nz("blotch"), dark=0.0)
    for n in ("unit", "meter"):
        x, y, rw, h, p = R[n]
        w.coal(*bled(R[n]), lambda Y, X, nz, y=y: 0.05 + 0.20 * np.exp(-np.clip(Y - y, 0, None) / 12.0) * nz("blotch"),
               dark=0.0)
    for n, v in (("dusty", 0.17), ("conc", 0.26), ("bristle", 0.45), ("galvd", 0.15), ("wood", 0.10), ("soffit", 0.04)):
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
    paint_openings(c)
    pockets(c, "front")
    pockets(c, "rear")
    grille(c, "left", 1.45, 2.45)
    grille(c, "rear", 4.65, 2.45)
    grille(c, "right", 0.45, 0.72, 0.30, 0.16)
    BK.grating(c, R["grate"], LANDING + (RISERS - 1) * GOING + 1.0)
    paint_unit(c)
    paint_meter(c)
    paint_bench(c)
    paint_lamp(c)
    paint_roof(c)
    atlas.paint_patches(c, PATCHES, PATCH_SPEC)
    c.paint(0, ATLAS, PIPE_STRIP[0] - 3, PIPE_STRIP[1] + 4, BK.ID_GALV, 1.0, 1.0, height=0.0)
    MK.grain(c)
    weather(c)
    c.pad()
    return c


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "export":
        for q in MK.export(ASSET, os.path.join(HERE, "export"), paint(), VARIANTS, surface=SURFACE, fixed=FIXED,
                           dusty=(MK.ID_WALL, MK.ID_DOOR, MK.ID_EDGE, ID_FRAME)):
            print(q)
    else:
        print(__doc__)
