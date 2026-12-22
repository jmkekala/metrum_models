# SPDX-License-Identifier: GPL-3.0-or-later

"""Deterministic rebuild of ilmastusallas_kolme_linjaa, all four LOD tiers.

    blender --background source.blend --python build.py

builds, exports, renders preview.png and variants.png, and writes the facts
sidecar; `-- facts` and `-- variants` after it do one thing alone. Bake the
textures first (python3 facade_atlas.py export): the UVs index into the
atlas, and the renders read it.

An open aeration basin of a wastewater plant: a low cast wall round a still
first zone and three long aerated lanes, steel walkways on the inner walls, an
air header along the outlet end with a drop pipe and a valve to each lane, two
davits for the first zone's mixers, and a steel stair. Build frame: the middle
of the plan bounds at x = y = 0, z up, the stair toward -y (facade_atlas.py).

Construction. Disjoint closed solids in one mesh, GAP apart (mill_build). The
walls and the water are one solid. The coping, the stair, the header's foot and
the return pipe's sleeper set the plan bounds on every tier.
"""

import importlib
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import facade_atlas as L  # noqa: E402  (layout constants shared with the atlas)
importlib.reload(L)       # an interactive session must not keep a stale layout

sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "scripts"))
import asset_build  # noqa: E402
import basin_kit as BK  # noqa: E402
import mill_build as MB  # noqa: E402
import shell_build as SB  # noqa: E402
from mill_build import GAP  # noqa: E402

asset_build.check_toolchain()
BUILD = asset_build.Asset(L.ASSET, HERE, L.VARIANTS, L.DEFAULT_VARIANT, tint=L.LIT_FACTOR)
K = MB.Kit(L.ATLAS, L.R, L.PATCHES)
P = K.P
GRATE = L.R["grate"]

DECK, DEPTH, KICK = 1.96, 0.158, 0.10           # the walking level, the girders under it and over it
HALF = L.WALK_W / 2 + 0.10                      # half a walkway with its girders
RAIL_V = L.WALK_W / 2 + 0.05                    # its railings, on the girders
RAILS = (0, 0, 1, 3)                            # basin_kit's level for them: every post, half of them, none
C_AT = BK.Place(L.CROSS, L.Y0 - 0.024, 90.0)    # the cross walkway: from the stair's landing to the rear
C_LEN = L.Y1 - 0.05 - C_AT.y
JOINTS = [y - C_AT.y for y in L.YD]             # where the long ones leave it
LONG_X = 13.55                                  # their far ends, short of the header
LONG_LEN = LONG_X - (L.CROSS + HALF + 0.004)
S_AT = BK.Place(L.CROSS - HALF - L.GOING * (L.N_RISE - 1), -7.5 + L.STAIR_E)
HEAD_X, HEAD_Z, HEAD_R = 14.22, 2.10, 0.20      # the air header on the end wall
RISER = (14.72, -5.20)
FOOT = (14.46, 15.0, 0.27)                      # its foot: from, to, half its width
DROPS = (L.YD[0] - 1.0, L.YD[1] - 1.0, L.YD[1] + 1.0)       # beside a walkway's end, one a lane
DAVITS = (-2.70, 3.60)                          # along y, over the still zone
RET_Y, RET_X, RET_Z, RET_R = 7.25, (2.0, -12.0), 0.46, 0.14     # the return sludge pipe
SLEEPERS = (-0.5, -5.0, -9.5)


# =================================================================== the basin
def flat(z):
    return lambda x, y: (x, y, z)


def along(y0, axis, v, sign=1.0):
    """A band's UVs on a straight run: U the metres along *axis* (0 x, 1 y),
    V *y0* plus *sign* times the metres from *v* on the other axis (2: up)."""
    a, b = axis
    return lambda co: (co[a] * L.PPM, y0 + sign * (co[b] - v) * L.PPM)


def basin(level):
    """Walls and water as one closed solid: the outside, the coping, four
    cells with their wet walls and their water."""
    S = MB.Shell()
    x0, x1, y0, y1 = L.X0, L.X1, L.Y0, L.Y1
    h, w, p = L.H, L.COPE_W, L.PPM
    lip = L.LIP if level < 3 else 0.0           # the last tier's wall is flush with its coping
    zc = h - L.COPE
    a0, a1, b0, b1 = x0 + lip, x1 - lip, y0 + lip, y1 - lip
    for y, yc in ((b0, y0), (b1, y1)):
        S.rect(lambda x, z, y=y: (x, y, z), a0, a1, 0.0, zc if lip else h, along(L.WALL_Y0, (0, 2), 0.0))
        if lip:
            S.rect(lambda x, z, y=yc: (x, y, z), x0, x1, zc, h, along(L.WALL_Y0, (0, 2), 0.0))
    for x, xc in ((a0, x0), (a1, x1)):
        S.rect(lambda y, z, x=x: (x, y, z), b0, b1, 0.0, zc if lip else h, along(L.WALL_Y0, (1, 2), 0.0))
        if lip:
            S.rect(lambda y, z, x=xc: (x, y, z), y0, y1, zc, h, along(L.WALL_Y0, (1, 2), 0.0))
    S.rect(flat(0.0), a0, a1, b0, b1, P("conc"))
    i0, i1, j0, j1 = L.IX0, L.IX1, L.IY0, L.IY1

    def ring(z, o, i, uvs):
        """Four mitred strips between the rectangles *o* and *i*."""
        (ox0, ox1, oy0, oy1), (ix0, ix1, iy0, iy1) = o, i
        for q, uv in zip(([(ox0, oy0), (ox1, oy0), (ix1, iy0), (ix0, iy0)], [(ox1, oy0), (ox1, oy1), (ix1, iy1), (ix1, iy0)],
                          [(ox1, oy1), (ox0, oy1), (ix0, iy1), (ix1, iy1)], [(ox0, oy1), (ox0, oy0), (ix0, iy0), (ix0, iy1)]),
                         uvs):
            S.add(flat(z), q, uv)
    if lip:
        ring(zc, (x0, x1, y0, y1), (a0, a1, b0, b1), [P("dark")] * 4)
    c = L.COPE_Y0
    ring(h, (x0, x1, y0, y1), (i0, i1, j0, j1), [along(c, (0, 1), y0), along(c, (1, 0), x1, -1.0),
                                                 along(c, (0, 1), y1, -1.0), along(c, (1, 0), x0)])
    assert abs(i0 - x0 - w) < 1e-9
    s1, l0 = L.SX1, L.LX0
    S.rect(flat(h), s1, l0, j0, j1, along(c + 4.0, (1, 0), s1))         # the cross wall's top, under the walkway
    for (_a, a), (b, _b) in zip(L.LANES, L.LANES[1:]):
        S.rect(flat(h), l0, i1, a, b, along(c + 4.0, (0, 1), a))
    zw = L.Z_WATER
    wet = [along(L.WET_Y0 + 0.02 * p, ax, zw) for ax in ((0, 2), (1, 2))]
    cells = [((i0, s1, j0, j1), still)] + [((l0, i1, a, b), lane(i)) for i, (a, b) in enumerate(L.LANES)]
    for (u0, u1, v0, v1), uv in cells:
        for y in (v0, v1):
            S.rect(lambda x, z, y=y: (x, y, z), u0, u1, zw, h, wet[0])
        for x in (u0, u1):
            S.rect(lambda y, z, x=x: (x, y, z), v0, v1, zw, h, wet[1])
        S.rect(flat(zw), u0, u1, v0, v1, uv)
    return S.build(K.builder())


def lane(i):
    x, y, _w, _h, p = L.R["lane%d" % i]
    return lambda co: (x + (co[0] - L.LX0) * p, y + (co[1] - L.LANES[i][0]) * p)


def still(co):
    """The first zone's picture: U along +y, V from the cross wall out."""
    x, y, _w, _h, p = L.R["still"]
    return x + (co[1] - L.IY0) * p, y + (L.SX1 - co[0]) * p


# ================================================================ the walkways
def walk(at, n, boards=(True, True)):
    """A walkway's deck and girders as one section that lies on the wall, *n*
    long, with a toe board on the left and on the right where *boards* says
    so: nothing between them that the wall would hide."""
    w, e, lo, d, k = L.WALK_W / 2, HALF, DECK - DEPTH, DECK, DECK + KICK
    g = P("galv")
    left, right = ([(s * e, k), (s * w, k), (s * w, d)] if b else [(s * e, d), (s * w, d)]
                   for s, b in zip((1, -1), boards))
    ring = [(-e, lo), (e, lo)] + left + right[::-1]
    skins = [P("galvd")] + [g] * len(left) + [at.over(GRATE, 0.0, -w)] + [g] * len(right)
    return K.extrude(ring, lambda v, z, u: at.P(u, v, z), 0.0, n, skins, g)


def far_walk(at, n):
    """The last tier's: a plain slab, as high as the toe boards' middle."""
    w = L.WALK_W / 2
    return at.box(K, 0.0, n, -HALF, HALF, DECK - DEPTH, DECK + KICK / 2, P("galv"), at.over(GRATE, 0.0, -w), P("galvd"))


def across(at, u, level, inward):
    """The railing across a walkway's end, between its two side rails."""
    m = RAIL_V - 0.03 - GAP
    return BK.rail(K, at, (u, -m, DECK), (u, m, DECK), RAILS[level], inward, step=9.0, ends=(False, False),
                   cut=(0.05, 0.05))


def cross_walkway(level):
    """Over the cross wall, from the stair to the rear: its left side railed
    throughout, its right side open where the long walkways leave it."""
    at, n, e, w = C_AT, C_LEN, RAIL_V, L.WALK_W / 2
    gaps = [(j - HALF, j + HALF) for j in JOINTS]
    runs = list(zip([0.0] + [b for _a, b in gaps], [a for a, _b in gaps] + [n]))
    if level < 3:
        out = [walk(at, n, (True, False))]
        out += [at.box(K, a, b, -HALF, -w, DECK + GAP, DECK + KICK, P("galv")) for a, b in runs]
        out += across(at, n - 0.07, level, 1.0)
    else:
        out = [far_walk(at, n)]
    out += BK.rail(K, at, (0.03, e, DECK), (n - 0.03, e, DECK), RAILS[level], -1.0, foot=KICK)
    for a, b in runs:
        out += BK.rail(K, at, (a + 0.03 * (a == 0.0), -e, DECK), (b - 0.03 * (b == n), -e, DECK), RAILS[level], 1.0,
                       foot=KICK)
    return out


def long_walkways(level):
    """Along the walls between the lanes, from the header's end back to the
    cross walkway."""
    out, n = [], LONG_LEN
    for y in L.YD:
        at = BK.Place(LONG_X, y, 180.0)
        out += [walk(at, n)] + across(at, 0.07, level, -1.0) if level < 3 else [far_walk(at, n)]
        for s in (1, -1):
            out += BK.rail(K, at, (0.03, s * RAIL_V, DECK), (n - 0.10, s * RAIL_V, DECK), RAILS[level], -s, foot=KICK)
    return out


def fittings(level):
    """Lamps, two lifebuoys and the switch cabinet by the stair."""
    out = []
    for at, u, s in ((C_AT, 0.95, -1.0), (BK.Place(LONG_X, L.YD[0], 180.0), 5.2, 1.0),
                     (BK.Place(LONG_X, L.YD[1], 180.0), 13.3, -1.0)):
        out += BK.lamp_post(K, at.at(u, s * (HALF + 0.05), -90.0 * s), 0.0, 0.0, DECK - 0.15, 2.60, level)
    if level < 3:
        out += BK.lifebuoy(K, C_AT, 9.0, RAIL_V + 0.09, DECK + 0.62, level)
    out += BK.lifebuoy(K, BK.Place(LONG_X, L.YD[0], 180.0), 8.0, RAIL_V + 0.09, DECK + 0.62, level)
    out.append(C_AT.box(K, 0.10, 0.80, HALF + 0.006, HALF + 0.30, L.H + GAP, DECK + 1.0, P("cab")))
    return out


def davit(level, y):
    """A mixer's lifting davit: a post on the walkway's edge, its arm out over
    the still zone, the winch, and the mixer's guide mast in the water."""
    at = BK.Place(L.CROSS, y, 180.0)            # u out over the still zone
    g, u, z0, z1 = P("galv"), HALF + 0.065, DECK - 0.15, DECK + 2.05
    out = [at.box(K, u - 0.05, u + 0.05, -0.05, 0.05, z0, z1, g),
           at.box(K, u - 0.14, u + 1.42, -0.05, 0.05, z1 + GAP, z1 + 0.12, g)]
    m = u + 1.05
    out.append(at.box(K, m - 0.05, m + 0.05, -0.05, 0.05, L.Z_WATER + GAP, DECK + 1.10, g))
    if level < 3:
        out.append(at.box(K, u - 0.06, u + 0.18, 0.05 + GAP, 0.30, DECK + 0.95, DECK + 1.25, P("steel")))
        out.append(at.box(K, u + 0.05 + GAP, m - 0.05 - GAP, -0.04, 0.04, DECK - 0.10, DECK - 0.02, g))
        out.append(K.bar(at.P(m + 0.28, 0.0, L.Z_WATER + GAP), at.P(m + 0.28, 0.0, z1 - GAP), 0.03, 0.03, P("dark"),
                         up=(1.0, 0.0, 0.0), sides=3))
    if level < 2:                               # the strut under the arm
        a = u + 0.05 + GAP
        out.append(K.extrude([(a, z1 - 0.66), (a + 0.66, z1), (a + 0.57, z1), (a, z1 - 0.57)],
                             lambda q, z, v: at.P(q, v, z), -0.03, 0.03, g, g))
        out.append(at.box(K, m + 0.055, m + 0.075, -0.16, 0.16, DECK + 0.70, DECK + 0.95, P("steel")))
    return out


# =================================================================== the pipes
def air(level):
    """The header on the end wall, its riser at the front corner, and to each
    lane a branch, a valve and a drop pipe into the water."""
    c, r = "inox", HEAD_R
    here = BK.Place()
    x, z, (rx, ry) = HEAD_X, HEAD_Z, RISER
    out = []
    if level < 2:                               # two lengths, flanged where they meet
        mid = 0.6
        out += BK.pipe_run(K, here, [(x, 6.45, z), (x, mid + GAP, z)], r, level, patch=c)
        out += BK.pipe_run(K, here, [(x, mid, z), (x, ry, z), (rx, ry, z), (rx, ry, 0.12 + GAP)], r, level, patch=c)
    else:
        out += BK.pipe_run(K, here, [(x, 6.45, z), (x, ry, z), (rx, ry, z), (rx, ry, 0.12 + GAP)], r, level, patch=c)
    a, b, h = FOOT
    out.append(K.box(a, b, ry - h, ry + h, 0.0, 0.12, P("conc"), P("conct")))
    if level < 3:
        for y in (5.6, 2.45, -1.0, -4.4):
            out.append(K.box(x - 0.12, x + 0.12, y - 0.08, y + 0.08, L.H + GAP, z - r - GAP, P("galv")))
    q, s = 0.085, z - 0.02
    for y in DROPS:
        at = BK.Place(x - r - 0.004, y, 180.0)
        end = (1.10, 0.0, L.Z_WATER + GAP)
        if level < 3:
            out += BK.pipe_run(K, at, [(0.0, 0.0, s), (0.248, 0.0, s)], q, level, (True, False), c)
            out += BK.valve(K, at, 0.38, 0.0, s, q, level)
            out += BK.pipe_run(K, at, [(0.512, 0.0, s), (1.10, 0.0, s), end], q, level, (False, False), c)
        else:
            out += BK.pipe_run(K, at, [(0.0, 0.0, s), (1.10, 0.0, s), end], 0.10, level, patch=c)
    return out


def returned(level):
    """The return sludge pipe along the rear wall and over it into the still
    zone, on concrete sleepers."""
    y, (xa, xb), z, r = RET_Y, RET_X, RET_Z, RET_R
    top, inner = 2.12, 6.20
    here, out = BK.Place(), []
    tail = [(xb, y, z), (xb, y, top), (xb, inner, top), (xb, inner, L.Z_WATER + GAP)]
    if level < 3:
        m = -2.6
        out += BK.pipe_run(K, here, [(xa, y, 0.0), (xa, y, z), (m + 0.132, y, z)], r, level, (False, False))
        out += BK.valve(K, here, m, y, z, r - 0.02, level)
        out += BK.pipe_run(K, here, [(m - 0.132, y, z)] + tail, r, level, (False, False))
    else:
        out += BK.pipe_run(K, here, [(xa, y, 0.0), (xa, y, z)] + tail, r, level)
    for x in SLEEPERS[:3 if level < 3 else 1]:
        out.append(K.box(x - 0.15, x + 0.15, L.Y1 + GAP, 7.5, 0.0, z - r - GAP, P("conc"), P("conct")))
    return out


def stair(level):
    return BK.stair(K, S_AT, L.N_RISE, DECK / L.N_RISE, L.GOING, L.STAIR_W, level, GRATE, L.R["flight"],
                    landing=2 * HALF)


# ================================================================== assembly
def build_lod(level):
    groups = {"basin": [basin(level)], "cross": cross_walkway(level), "long": long_walkways(level),
              "stair": stair(level), "davits": davit(level, DAVITS[0]) + davit(level, DAVITS[1]), "air": air(level),
              "return": returned(level), "fittings": fittings(level)}
    if os.environ.get("TRIS"):
        n = {k: sum(len(f.verts) - 2 for B in v for f in B.bm.faces) for k, v in groups.items()}
        print("TRIS", level, sum(n.values()), n)
    return MB.assemble("%s_LOD%d" % (L.ASSET, level), [B for v in groups.values() for B in v])


# ==================================================================== checks
def check_layout():
    """What has to agree before any geometry is worth looking at."""
    bad = []
    if abs(DECK - DEPTH - L.H) > 0.01 or DECK - DEPTH <= L.H:
        bad.append("the walkways do not lie on the walls")
    if not (L.SX1 - 1.0 < L.CROSS - HALF < L.SX1):
        bad.append("the cross walkway is off its wall")
    if L.X1 - HEAD_X - HEAD_R < 0.02 or LONG_X > HEAD_X - HEAD_R - 0.3:
        bad.append("the header leaves its wall or meets a walkway")
    for y, (a, b) in zip(DROPS, L.LANES):
        if not a + 0.2 < y < b - 0.2:
            bad.append("a drop pipe misses its lane")
    for y in DAVITS:
        if any(abs(y - q) < HALF for q in L.YD):
            bad.append("a davit stands at a joint")
    if S_AT.x < L.X0 or RET_X[1] < L.IX0 or RET_X[1] > L.SX1:
        bad.append("the stair or the return pipe is out of its place")
    return bad


def build_all():
    """Build every tier; the tier bookkeeping is asset_build's."""
    return BUILD.build_all(check_layout, build_lod)


# ===================================================================== facts
def facts():
    """The facts sidecar's per-asset half, in the build frame. The footprint
    is the wall's foot, without the stair and the pipes. A basin has no door
    and no occupied floor, so it lists none."""
    e = L.LIP
    return {
        "hero": False, "dwellings": 0,
        "footprint": SB.rect_poly((L.X0 + e, L.X1 - e, L.Y0 + e, L.Y1 - e)),
        "storeys": [], "doors": [], "passages": [],
    }


if __name__ == "__main__":
    BUILD.main(build_all, facts)
