# SPDX-License-Identifier: GPL-3.0-or-later

"""Deterministic rebuild of selkeytysallas_pyorea, all four LOD tiers.

    blender --background source.blend --python build.py

builds, exports, renders preview.png and variants.png, and writes the facts
sidecar; `-- facts` and `-- variants` after it do one thing alone. Bake the
textures first (python3 facade_atlas.py export): the UVs index into the
atlas, and the renders read it.

An open round settling basin of a wastewater plant: a low cast wall round
still dark water, the overflow plate and the scum board as two thin rings, a
stilling drum round the centre column, and half a bridge from the column to a
wheeled carriage on the wall top, with a steel stair at its end. Build frame:
the basin's middle at x = y = 0, z up (facade_atlas.py).

Construction. Disjoint closed solids in one mesh, GAP apart (mill_build). The
wall, the water and the two rings are one turned solid; its corners lie on the
axes on every tier, so all share LOD0's plan bounds.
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
import basin_kit as BK  # noqa: E402
import mill_build as MB  # noqa: E402
import shell_build as SB  # noqa: E402
from mill_build import GAP  # noqa: E402

asset_build.check_toolchain()
BUILD = asset_build.Asset(L.ASSET, HERE, L.VARIANTS, L.DEFAULT_VARIANT, tint=L.LIT_FACTOR)
K = MB.Kit(L.ATLAS, L.R, L.PATCHES)
P = K.P

SIDES = (48, 40, 32, 32)                        # multiples of 8: corners on the axes and the diagonals
WRAPS = 4                                       # how often a band goes round
DECK = 1.90                                     # the bridge's walking level
BRIDGE = (-0.72, 9.17, 1.00)                    # from, to, clear width
CARRIAGE = (9.172, 9.40, 1.02)                  # its beam on the wall top: from, to, half its length
RUN = L.GOING * (L.N_RISE - 1)
B_AT = BK.Place(az=L.BRIDGE_AZ)
STAIR_U = L.R_OUT + 0.03 + L.STAIR_W / 2 + 0.052
S_AT = B_AT.at(STAIR_U, -0.5 - RUN, 90.0)       # the landing lies at the bridge's end
W_AT = BK.Place(az=L.WELL_AZ)
WELL_U, WELL_H = (10.50, 10.50 + L.WELL), 0.70


# =================================================================== the basin
def around(n, y0, f):
    """A band's UVs on a turned solid's *n* sides, one function a side, so
    that the last meets the first; V is *y0* plus f(radius, z) pixels."""
    def side(k):
        def uv(co):
            t = math.atan2(co[1], co[0]) / (2.0 * math.pi) - k / n
            t -= math.floor(t + 0.5)
            return (k / n + t) * WRAPS * L.ATLAS, y0 + f(math.hypot(co[0], co[1]), co[2])
        return uv
    return [side(k) for k in range(n)]


def above(name):
    x, y, w, h, p = L.R[name]
    return lambda co: (x + w / 2 + co[0] * p, y + h / 2 + co[1] * p)


def far_water(B, n):
    """The last tier's water: triangles from the wall to a small square under
    the drum, whose UVs run out along the radius alone (facade_atlas.py)."""
    x, y, w, _h, p = L.R["far"]

    def out(co):
        return x + w / 2, y + math.hypot(co[0], co[1]) * p
    rim = [(a, b, L.Z_WATER) for a, b in SB.circle(0.0, 0.0, L.R_IN, n, 0.0)]
    mid = [(a, b, L.Z_WATER) for a, b in SB.circle(0.0, 0.0, 1.2, 4)]
    for k in range(n):
        q, s = 4 * k // n, 4 * ((k + 1) % n) // n
        B.face([rim[k], rim[(k + 1) % n], mid[q]], out)
        if s != q:
            B.face([rim[(k + 1) % n], mid[s], mid[q]], out)
    B.face(mid, out)


def basin(level):
    n, p = SIDES[level], L.PPM
    wall = around(n, L.WALL_Y0, lambda r, z: z * L.WALL_P)
    cope = around(n, L.COPE_Y0, lambda r, z: (L.R_OUT - r) * p)
    wet = around(n, L.WET_Y0, lambda r, z: (z - L.Z_RUN + 0.02) * p)
    if level == 3:                              # the rings are painted
        rings = [(L.R_OUT, 0.0), (L.R_OUT, L.H), (L.R_IN, L.H), (L.R_IN, L.Z_WATER)]
        B = K.turned(0.0, 0.0, rings, n, [wall, cope, wet], P("dark"), P("conc"), phase=0.0)
        B.bm.faces.remove(next(f for f in B.bm.faces if len(f.verts) == n and f.verts[0].co.z > 0.0))
        far_water(B, n)
        return B
    water = above("water")
    zw, zc = L.Z_WATER, L.H - L.COPE

    def plate(top):
        return around(n, L.WEIR_Y0 + L.WEIR_H * p, lambda r, z: (z - top) * p)
    o, i, t = L.WEIR
    q, s, u = L.SCUM
    rings = [(L.R_WALL, 0.0), (L.R_WALL, zc), (L.R_OUT, zc), (L.R_OUT, L.H), (L.R_IN, L.H), (L.R_IN, L.Z_RUN),
             (o, L.Z_RUN), (o, t), (i, t), (i, zw), (q, zw), (q, u), (s, u), (s, zw)]
    g = P("galv")
    skins = [wall, P("dark"), wall, cope, wet, water, plate(t), g, plate(t), water, g, g, g]
    return K.turned(0.0, 0.0, rings, n, skins, water, P("conc"), phase=0.0)


def centre(level):
    """The stilling drum, open at the top, and the column in it."""
    r, t, z = L.DRUM
    n, z0 = (28, 20, 14, 12)[level], L.Z_WATER + GAP
    if level == 3:
        return [K.turned(0.0, 0.0, [(r, z0), (r, z)], n, [P("galv")], above("drum"), P("galv"))]
    drum = K._round(K.hoop(SB.circle(0.0, 0.0, r, n), z, t, z - z0, P("galv"), sides=4))
    return [drum, K.turned(0.0, 0.0, [(L.COLUMN, z0), (L.COLUMN, DECK - 0.052)], (16, 12, 8)[level], [P("conc")],
                           P("conct"), P("conc"))]


# ================================================================== the bridge
def bridge(level):
    u0, u1, w = BRIDGE
    g, d = P("galv"), P("galvd")
    out = BK.walkway(K, B_AT, u0, u1, DECK, w, level, L.R["grate"], end=True, inset=(0.03, 0.03))
    c0, c1, half = CARRIAGE
    foot = L.H + GAP
    out.append(B_AT.box(K, c0, c1, -half, half, DECK - 0.28, DECK, g, g, d))
    out.append(B_AT.box(K, 9.02, 9.55, 0.68, 1.42, DECK + GAP, DECK + 0.52, P("steel")))      # the drive
    for v in (-1.20, 1.20):
        if level < 3:
            a, b = B_AT.P(9.22, v, foot + 0.16), B_AT.P(9.36, v, foot + 0.16)
            out.append(K.pipe([a, b], 0.16, (12, 8, 5)[level], P("rubber")))
    out.append(B_AT.box(K, 8.20, 8.70, -0.92, -0.605, DECK - 0.15, DECK + 0.95, P("cab")))      # its switches
    out += BK.lifebuoy(K, B_AT, 7.0, -0.64, DECK + 0.68, level)
    if level < 3:
        out.append(B_AT.box(K, c1 + GAP, 9.72, -0.42, 0.42, L.H + 0.16, L.H + 0.20, g,          # the step up from the landing
                            B_AT.over(L.R["grate"], c1, -0.42), d))
        v = L.SKIM_V                            # the skimmer board, hung under a girder
        z = L.Z_WATER + 0.16
        out.append(B_AT.box(K, L.DRUM[0] + 0.12, L.SCUM[1] - 0.08, v - 0.02, v + 0.02, L.Z_WATER + GAP, z, d))
        if level < 2:
            for u in (2.3, 4.0, 5.7, 7.4):
                out.append(K.thin(B_AT.P(u, v, z + GAP), B_AT.P(u, v, DECK - 0.34 - GAP), 0.05, "galvd"))
        out.append(K.turned(0.0, 0.0, [(0.20, DECK + GAP), (0.20, DECK + 0.60)], (14, 8, 6)[level],
                            [P("steel")], P("steel"), P("steel")))      # the slip rings' cover
    for u in (8.30, -0.42):
        out += BK.lamp_post(K, B_AT.at(u, 0.66, -90.0), 0.0, 0.0, DECK - 0.24, 2.55, level)
    return out


# ============================================================ on the ground
def stair(level):
    return BK.stair(K, S_AT, L.N_RISE, L.H / L.N_RISE, L.GOING, L.STAIR_W, level, L.R["grate"], L.R["flight"])


def well(level):
    """The sludge well outside the wall, and the pipe and valve to it."""
    u0, u1 = WELL_U
    h = L.WELL / 2

    def side(co):
        u, v = W_AT.uv(co)
        return (u + v) * L.PPM, L.WALL_Y0 + co[2] * L.WALL_P
    out = [W_AT.box(K, u0, u1, -h, h, 0.0, WELL_H, side, W_AT.over(L.R["well"], u0, -h), P("conc"))]
    if level < 3:
        z, r, m = 0.36, 0.15, 10.0
        out += BK.valve(K, W_AT, m, 0.0, z, r, level)
        out += BK.pipe_run(K, W_AT, [(L.R_WALL + 0.006, 0.0, z), (m - 0.132, 0.0, z)], r, level, (True, False))
        out += BK.pipe_run(K, W_AT, [(m + 0.132, 0.0, z), (u0 - GAP, 0.0, z)], r, level, (False, True))
    else:
        out += BK.pipe_run(K, W_AT, [(L.R_OUT + 0.006, 0.0, 0.36), (u0 - GAP, 0.0, 0.36)], 0.17, level)
    return out


# ================================================================== assembly
def build_lod(level):
    groups = {"basin": [basin(level)], "centre": centre(level), "bridge": bridge(level), "stair": stair(level),
              "well": well(level)}
    if os.environ.get("TRIS"):
        print("TRIS", level, {k: sum(len(f.verts) - 2 for B in v for f in B.bm.faces) for k, v in groups.items()})
    return MB.assemble("%s_LOD%d" % (L.ASSET, level), [B for v in groups.values() for B in v])


# ==================================================================== checks
def check_layout():
    """What has to agree before any geometry is worth looking at."""
    bad = []
    e = L.STAIR_W / 2 + 0.052
    outside = {"the stair": [S_AT.P(u, v, 0.0) for u in (0.0, RUN + 1.0) for v in (-e, e)],
               "the well": [W_AT.P(u, v, 0.0) for u in WELL_U for v in (-L.WELL / 2, L.WELL / 2)]}
    for what, pts in outside.items():
        if any(max(abs(p[0]), abs(p[1])) > L.R_OUT - 0.1 for p in pts):
            bad.append("%s leaves the basin's bounding square" % what)
        if any(math.hypot(p[0], p[1]) < L.R_OUT for p in pts):
            bad.append("%s meets the wall" % what)
    if any(n % 8 for n in SIDES):
        bad.append("a tier has no corners on the axes and the diagonals")
    if DECK - 0.34 - L.SCUM[2] < 0.15 or DECK - 0.34 < L.H + 0.04:
        bad.append("the bridge touches the rings or the wall")
    if not (L.TRACK[0] <= L.R_OUT - CARRIAGE[1] + 1e-9 and L.R_OUT - CARRIAGE[0] <= L.TRACK[1] + 0.02):
        bad.append("the carriage is off its track")
    return bad


def build_all():
    """Build every tier; the tier bookkeeping is asset_build's."""
    return BUILD.build_all(check_layout, build_lod)


# ===================================================================== facts
def facts():
    """The facts sidecar's per-asset half, in the build frame. The footprint
    is the wall's foot, without the stair and the well. A basin has no door
    and no occupied floor, so it lists none."""
    return {
        "hero": False, "dwellings": 0,
        "footprint": SB.circle(0.0, 0.0, L.R_WALL, SIDES[0], 0.0),
        "storeys": [], "doors": [], "passages": [],
    }


if __name__ == "__main__":
    BUILD.main(build_all, facts)
