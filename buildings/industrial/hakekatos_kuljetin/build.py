# SPDX-License-Identifier: GPL-3.0-or-later

"""Deterministic rebuild of hakekatos_kuljetin, all four LOD tiers.

    blender --background source.blend --python build.py

builds, exports, renders preview.png and variants.png, and writes the facts
sidecar; `-- facts` and `-- variants` after it do one thing alone. Bake the
textures first (python3 facade_atlas.py export): the UVs index into the
atlas, and the renders read it.

A sawmill's by-products: three bays open to the front, concrete below and
boards above, with chips, sawdust and bark in them, and the conveyor that
fills them, in a sheet casing on trestles over their rear part, with its drive
and a platform at the outer end. Build frame: x along the front from its left
end, y back from the slab's front edge, z up (facade_atlas.py); asset_build
moves the pivot to the plan's centre.

Construction. Disjoint closed solids in one mesh, GAP apart (mill_build); one of
them is the walls, the boards and the heaps against them, fused, so nothing is
left of the walls' faces behind the heaps. The slab covers the whole plan and sets its four sides on every tier.
"""

import importlib
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import facade_atlas as L  # noqa: E402  (layout constants shared with the atlas)
importlib.reload(L)       # an interactive session must not keep a stale layout

sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "scripts"))
import asset_build  # noqa: E402
import mill_build as MB  # noqa: E402
import roof_safety as RS  # noqa: E402
import shell_build as SB  # noqa: E402
from mill_build import GAP  # noqa: E402
from shell_build import Frame  # noqa: E402

asset_build.check_toolchain()
BUILD = asset_build.Asset(L.ASSET, HERE, L.VARIANTS, L.DEFAULT_VARIANT, tint=L.LIT_FACTOR)
K = MB.Kit(L.ATLAS, L.R, L.PATCHES)
P = K.P

XE, YE = L.XE, L.YE
ZS = 0.02                                       # the slab's top
ZF = ZS + GAP                                   # what stands on it
T, WX0, WX1, YF, (YR0, YR1) = L.WALL_T, L.WALL_X0, L.WALL_X1, L.MOUTH, L.REAR
WALLS = [WX0 + k * L.PITCH for k in range(4)]   # each wall's left face
ZC, ZT = L.Z_CONC, L.Z_WALL
BOARD_T = 0.14
CONV = (14.7, 15.9, 6.5, 7.9)                   # the casing: y, z; it starts on the plane x = 0
CASE_X1 = 11.30                                 # and ends in the drive head


# ================================================================ UV helpers
def band(y0, z0=0.0, u=0.0, ppm=L.PPM):
    """A full-width band on an upright face: U along it, V up from *z0*."""
    return lambda co: ((co[0] + co[1] + u) * L.PPM, y0 + (co[2] - z0) * ppm)


CONC, BOARDS = band(L.CONC_Y0), band(L.BOARD_Y0, ZC)
CASING = band(L.CASE_Y0, CONV[2])


def deck(name, x0, y0):
    """A region lying flat, U along the depth from *y0*, V along x from *x0*."""
    x, y, _w, _h, p = L.R[name]
    return lambda co: (x + (co[1] - y0) * p, y + (co[0] - x0) * p)


# ================================================================== the bays
def slab():
    return K.box(0.0, XE, 0.0, YE, 0.0, ZS, P("conc"), deck("slab", 0.0, 0.0), P("conc"))


def walls():
    """The concrete: four walls and the rear one, one solid."""
    ring = [(WX0, YF)]
    for k, x in enumerate(WALLS):
        ring += [(x, YF), (x + T, YF)] + ([(x + T, YR0), (WALLS[k + 1], YR0)] if k < 3 else [])
    ring = SB.dedupe(ring + [(WX1, YR1), (WX0, YR1)])
    return K.extrude(ring, lambda x, y, z: (x, y, z), ZF, ZC, CONC, P("conc"), P("conct"))


LEGS = ((14.30, 14.55), (16.05, 16.30))         # the trestles' legs along a wall
LEG_TOP = 6.25


def boards(level):
    """The boards over the concrete, between the walls' end posts and the
    trestles' legs; far away one panel a wall, as thick as it."""
    s, b = P("steel"), P("boards")
    t = BOARD_T if level < 3 else T
    z0, r = ZC, (YR0 + YR1) / 2.0
    out = [K.box(WX0, WX1, r - t / 2, r + t / 2, z0, ZT, BOARDS, s, b)]
    back = r - t / 2
    for k, x in enumerate(WALLS):
        a = x + (T - t) / 2
        legs = [] if k == 0 else [(p, q, LEG_TOP) for p, q in LEGS]
        posts = [(YF, YF + 0.2, ZT + 0.12)] + legs if level < 3 else []
        at = YF
        for p, q, zt in posts:
            if p - at > 0.05:
                out.append(K.box(a, a + t, at, p, z0, ZT, BOARDS, s, b))
            out.append(K.box(x, x + T, p, q, z0, zt, s))
            at = q
        out.append(K.box(a, a + t, at, back, z0, ZT,
                         [s, BOARDS, BOARDS, BOARDS], s, b))
    return out


def trestles(level):
    """The beam on each pair of legs; far away one panel over the boards."""
    s = P("steel")
    out = []
    for x in WALLS[1:]:
        if level < 3:
            out.append(K.box(x, x + T, 14.2, 16.4, LEG_TOP + GAP, CONV[2] - GAP, s))
        else:
            out.append(K.box(x, x + T, 14.6, 16.0, ZT + GAP, CONV[2] - GAP, s))
    return out


# ================================================================= the heaps
GRID = ((9, 15), (6, 10), (4, 6), (2, 4))       # cells across and along, per tier
TANA = math.tan(math.radians(37.0))
INTO = 0.11                                     # how far a heap runs into the walls it is fused with


def wave(x, y, seed):
    """A smooth unevenness, about -1 to 1, the same for every tier."""
    return (0.5 * math.sin(1.7 * x + 0.9 * y + seed) + 0.3 * math.sin(2.9 * x - 1.6 * y + 2.1 * seed)
            + 0.35 * math.sin(0.8 * x + 2.7 * y + 0.7 * seed))


def heap(k, level):
    """One bay's heap: a crest under the conveyor, a slope to the front at the
    angle loose wood lies at, an uneven foot. It is closed all round and runs
    into the walls: build_lod() fuses the two."""
    kind, top, crest, _toe, seed = L.HEAPS[k]
    x0, x1 = (q + d for q, d in zip(L.BAYS[k], (-INTO, INTO)))
    y1, xm = YR0 + INTO, (x0 + x1) / 2.0
    nx, ny = GRID[level]

    def crest_z(x):
        return top + 0.20 * wave(x * 1.6, 3.0, seed) - 0.10 * (x - xm) ** 2

    def foot(x):
        return crest - crest_z(x) / TANA + 0.40 * wave(1.3 * x, 0.0, seed + 5)

    def height(x, y):
        zt = crest_z(x)
        slope = (y - foot(x)) / (crest - foot(x))
        z = zt * min(slope, 1.0) - 0.25 * max(y - crest, 0.0) * (1 if y > crest else 0)
        rounded = 0.35 * math.exp(-((y - crest) / 0.8) ** 2)
        mid = min(max(min(slope, 1.0) * 4.0, 0.0), 1.0)
        return max(z - rounded + 0.20 * mid * wave(x * 1.4, y * 1.3, seed), 0.06)
    # rows from the foot to the rear, one of them on the crest
    m = max(int(round(ny * 0.68)), 1)
    ts = [i / m for i in range(m + 1)]
    pts = []
    for i in range(nx + 1):
        x = x0 + (x1 - x0) * i / nx
        f = foot(x)
        ys = [f + (crest - f) * t for t in ts] + [crest + (y1 - crest) * (j + 1) / (ny - m) for j in range(ny - m)]
        pts.append([(x, y, ZF + (height(x, y) if j else 0.05)) for j, y in enumerate(ys)])
    rx, ry, _w, rh, p = L.R[kind]
    fn = lambda co: (rx + (co[1] - y1 + L.HEAP_L - 0.02) * p, ry + (co[0] - x0) / (x1 - x0) * rh)  # noqa: E731
    side = P(kind + "_")
    B = K.builder()
    low = [[(x, y, ZF) for x, y, _z in col] for col in pts]
    for i in range(nx):
        for j in range(ny):
            B.face([pts[i][j], pts[i + 1][j], pts[i + 1][j + 1], pts[i][j + 1]], fn)
        B.face([low[i][0], low[i + 1][0], pts[i + 1][0], pts[i][0]], side)
        B.face([low[i + 1][-1], low[i][-1], pts[i][-1], pts[i + 1][-1]], side)
    for i in range(1, nx - 1):                  # the base: strips, and a fan to each side
        B.face([low[i][0], low[i][-1], low[i + 1][-1], low[i + 1][0]], side)
    for i, k_in in ((0, 1), (nx, nx - 1)):
        a, b, col = low[k_in][0], low[k_in][-1], low[i]
        for j in range(ny):
            B.face([col[j], col[j + 1], pts[i][j + 1], pts[i][j]], side)
            B.face([a, col[j], col[j + 1]], side)
        B.face([a, col[-1], b], side)
    return B


# ============================================================== the conveyor
HEAD = (CASE_X1 + GAP, 12.55, 14.55, 16.05, 6.50, 8.35)
PLAT = (WX1 + 0.02, XE, 13.2, 16.7, 6.20, 6.34)      # the platform round the drive
MOTOR = (11.45, 12.35, 14.75, 15.25, HEAD[5] + GAP, 8.86)


def conveyor(level):
    """The casing, closed on the hall's plane, its three spouts and lamps,
    the drive head and its motor."""
    y0, y1, z0, z1 = CONV
    e, s, d = P("edge"), P("steel"), P("steeld")
    out = [K.box(0.0, CASE_X1, y0, y1, z0, z1, [CASING, d, CASING, P("dark")], e, d)]
    for a, b in L.BAYS:
        m = (a + b) / 2.0
        out.append(K.box(m - 0.35, m + 0.35, y0 + 0.25, y1 - 0.25, 5.75, z0 - GAP, d, d, P("dark")))
        yb = y0 - GAP
        if level < 3:
            out.append(K.box(m - 0.30, m + 0.30, yb - 0.24, yb, z0 + 0.02, z0 + 0.18,
                             [P("lamp"), e, e, e], e, P("lamp")))
        else:
            out.append(K.extrude([(yb - 0.2, z0), (yb, z0), (yb, z0 + 0.2)], lambda q, zz, u: (u, q, zz),
                                 m - 0.30, m + 0.30, P("lamp"), e))
    a, b, p, q, lo, hi = HEAD
    x, y, w, h, ppm = L.R["head"]
    side = lambda co: (x + 2 + (min(co[0] - a, 1.4) if abs(co[1] - (p + q) / 2) > 0.7  # noqa: E731
                                else co[1] - p) * (w - 4) / 1.5, y + (co[2] - lo) * ppm)
    out.append(K.box(a, b, p, q, lo, hi, side, s, d))
    a, b, p, q, lo, hi = MOTOR
    x1, y1_, w1, h1, _p = L.R["motor"]
    fins = lambda co: (x1 + 2 + (co[0] - a + co[1] - p) / 1.4 * (w1 - 4), y1_ + (co[2] - lo) / (hi - lo) * h1)  # noqa
    out.append(K.box(a, b, p, q, lo, hi, fins, s, s))
    return out


def platform(level):
    """The platform round the drive, its two legs and its railing."""
    a, b, p, q, lo, hi = PLAT
    s, d, ra = P("steel"), P("steeld"), P("rail")
    out = [K.box(a, b, p, q, lo, hi, s, d, d)]
    w = 0.22
    legs = [(b - 0.10 - w, p + 0.08), (b - 0.10 - w, q - 0.08 - w)]
    out += [K.box(x, x + w, y, y + w, ZF, lo - GAP, s) for x, y in legs]
    x, y = legs[0]
    if level < 3:                               # the brace between them
        out.append(K.box(x + 0.04, x + w - 0.04, y + w + GAP, legs[1][1] - GAP, 3.0, 3.2, s))
    if level > 2:
        return out
    r, n = 0.05, (4, 3, 3)[level]
    top = hi + 1.1 - r / 2
    x = b - 0.05
    for yy in ((p + 0.05, (p + q) / 2, q - 0.05)):
        out.append(K.bar((x, yy, hi + GAP), (x, yy, top - r / 2 - GAP), r, r, ra, (0, 1, 0), n))
    out.append(K.bar((a + 0.05, q - 0.05, hi + GAP), (a + 0.05, q - 0.05, top - r / 2 - GAP), r, r, ra, (0, 1, 0), n))
    out.append(K.bar((x, p + 0.02, top), (x, q - 0.02, top), r, r, ra))
    out.append(K.bar((a + 0.02, q - 0.05, top), (x - r, q - 0.05, top), r, r, ra))
    if level == 0:
        for u, v in ((p + 0.08, (p + q) / 2 - 0.03), ((p + q) / 2 + 0.03, q - 0.08)):
            out.append(K.bar((x, u, hi + 0.55), (x, v, hi + 0.55), 0.04, 0.04, ra, sides=3))
        out.append(K.bar((a + 0.08, q - 0.05, hi + 0.55), (x - 0.03, q - 0.05, hi + 0.55), 0.04, 0.04, ra, sides=3))
    return out


# from the slab to the platform's front edge, which carries it
LADDER = RS.WallLadder(RS.Eave((PLAT[0], PLAT[2]), (PLAT[1], PLAT[2]), PLAT[4], 0.0, PLAT[5], 0.0), 0.60,
                       foot=ZF, brackets=[PLAT[4] + 0.07 - ZF], lean=True)
PAINT = RS.Paint(L.ATLAS, strip=L.PIPE_STRIP)


# ================================================================== assembly
def build_lod(level):
    bays = MB.Fused([walls()] + boards(level) + [heap(k, level) for k in range(3)])
    parts = [slab(), bays] + trestles(level) + conveyor(level) + platform(level)
    if os.environ.get("TRIS"):
        print("TRIS", level, [sum(len(f.verts) - 2 for f in B.bm.faces) for B in parts])
    return MB.assemble("%s_LOD%d" % (L.ASSET, level), parts, RS.solids([LADDER], level, PAINT, extents=True))


# ==================================================================== checks
def check_layout():
    """What has to agree before any geometry is worth looking at."""
    bad = []
    if LADDER.length > RS.CAGE_LADDER:
        bad.append("the ladder needs a cage")
    if MOTOR[5] > 9.0:
        bad.append("the motor is over 9.0 m")
    for (kind, top, crest, _t, _s) in L.HEAPS:
        if top + 0.35 > 5.75:
            bad.append("the %s reach the spout" % kind)
        if YR0 - L.HEAP_L > crest - (top + 0.3) / TANA - 0.5:
            bad.append("the %s run off their region" % kind)
    if WX1 > PLAT[0] or max(HEAD[1], MOTOR[1]) > XE:
        bad.append("the outer end does not fit")
    return bad


def build_all():
    """Build every tier; the tier bookkeeping is asset_build's."""
    return BUILD.build_all(check_layout, build_lod)


# ===================================================================== facts
def facts():
    """The facts sidecar's per-asset half, in the build frame. The footprint
    is the walls' outline, the bays between them included; the slab reaches
    past it on every side, within the bounds. A store without a roof, a door
    or an occupied floor lists none."""
    return {
        "hero": False, "dwellings": 0,
        "footprint": [(WX0, YF), (WX1, YF), (WX1, YR1), (WX0, YR1)],
        "storeys": [], "doors": [], "passages": [],
    }


if __name__ == "__main__":
    BUILD.main(build_all, facts)
