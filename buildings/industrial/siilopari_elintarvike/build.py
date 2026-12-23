# SPDX-License-Identifier: GPL-3.0-or-later

"""Deterministic rebuild of siilopari_elintarvike, all four LOD tiers.

    blender --background source.blend --python build.py

builds, exports, renders preview.png and variants.png and writes the facts
sidecar; `-- facts` and `-- variants` after it do one thing alone. Bake the
textures first (python3 facade_atlas.py export): the UVs index into the
atlas, and the renders read it.

A food factory's two outdoor silos on one slab: smooth shells on closed
skirts under flat cones, a filling pipe up the front of each to a coupling a
tanker's hose reaches, a caged ladder behind the left one, railings round
both roofs and a walk between them. Build frame: x along the front from its
left end, y back from the front plane, z up.

Construction. Disjoint closed solids in one mesh, GAP apart (mill_build). The
slab covers the whole plan and sets its four sides on every tier.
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
from mill_build import GAP, RAIL_H, true_r  # noqa: E402

asset_build.check_toolchain()
BUILD = asset_build.Asset(L.ASSET, HERE, L.VARIANTS, L.DEFAULT_VARIANT, night_lit=False)
K = MB.Kit(L.ATLAS, L.R, L.PATCHES)
P = K.P
PAINT = RS.Paint(L.ATLAS, strip=L.PIPE_STRIP)
XE, YE, H, RAD = L.XE, L.YE, L.H, L.RAD
ZF = L.SLAB + GAP                               # what stands on the slab
SIDES = (40, 28, 20, 12)                        # fours: a corner at the front, where the pipe is


def slab():
    B = K.builder()
    x, y, _w, _h, p = L.R["slab"]
    u, v, _w, _h, q = L.R["slab_side"]
    edge = [lambda c: (u + c[0] * q, v + c[2] * q), lambda c: (u + c[1] * q, v + c[2] * q)]
    return SB.box(B, 0.0, XE, 0.0, YE, 0.0, L.SLAB, edge * 2, lambda c: (x + c[0] * p, y + c[1] * p), P("conc"))


def silo(i, level):
    """The shell, its rim and its cone in one, and the filter on its top."""
    cx, cy, n = L.CX[i], L.CY, SIDES[level]
    x, y, w, _h, p = L.R["shell"]
    rx, ry, rw, _rh, rp = L.R["roof"]
    hand = 1.0 if i == 0 else -1.0

    def shell(t, z):                            # the right-hand one is the left one's mirror image
        return x + (t if i == 0 else (1.5 - t) % 1.0 if t < 1.0 else 0.5) * w, y + (z - L.SLAB) * p

    def roof(c):
        return rx + rw / 2 + hand * (c[0] - cx) * rp, ry + rw / 2 + (c[1] - cy) * rp
    peak = H + L.TAN * (RAD - L.LEDGE - 0.12)
    rings = [(RAD, ZF), (RAD, H), (RAD - L.LEDGE, H), (0.12, peak)]
    B = K.turned(cx, cy, [(true_r(a, n), z) for a, z in rings], n, [("wrap", shell), roof, roof], roof, P("conc"), phase=0.0)
    if i:                                       # its seam falls inside the picture: set those faces by hand
        uv = B.uv
        for f in B.bm.faces:
            us = [lp[uv].uv.x * L.ATLAS for lp in f.loops]
            if len(f.verts) == 4 and max(us) - min(us) > w / 2 and max(us) <= x + w + 1:
                for lp in f.loops:
                    if lp[uv].uv.x * L.ATLAS < x + w / 2:
                        lp[uv].uv.x += w / L.ATLAS
    out = [B]
    fx, fy, fw, fh, _fp = L.R["filter"]
    m, r, z = (16, 10, 8, 6)[level], L.FILTER_R, peak + GAP
    out.append(K.turned(cx, cy, [(true_r(r, m), z), (true_r(r, m), z + L.FILTER_H), (0.06, z + L.FILTER_H + 0.13)], m,
                        [("wrap", lambda t, q: (fx + t * fw, fy + (q - z) / L.FILTER_H * fh)), P("pipe")],
                        P("pipe"), P("dark"), phase=0.0))
    return out


# ================================================================== the tops
RAIL_N = 12


def rail_ring(i):
    """A railing's outline, its first side toward the other silo."""
    return SB.circle(L.CX[i], L.CY, RAD - 0.03, RAIL_N, (0.0 if i == 0 else RAIL_N / 2) - 0.5)


def tops(level):
    """The two railings, and the walk from rim to rim with its own rails."""
    out = []
    for i in (0, 1):
        out += K.railing(rail_ring(i), H, min(level, 1) if level < 3 else 3, skip=0, middles=False)
    half = (RAD - 0.03) * math.sin(math.pi / RAIL_N)
    x0, x1 = (L.CX[i] + s * (RAD - 0.03) * math.cos(math.pi / RAIL_N) for i, s in ((0, 1), (1, -1)))
    out.append(K.box(x0 - 0.14, x1 + 0.14, L.CY - half + 0.12, L.CY + half - 0.12, H + GAP, H + 0.06, P("grate")))
    for s in (-1, 1):
        # each runs past the railings' cut ends, against their inner sides
        for h, t, inset, lap in ((RAIL_H - 0.03, 0.06, 0.062, 0.10), (0.555, 0.045, 0.092, 0.16))[:2 if level < 3 else 1]:
            y = L.CY + s * (half - inset)
            out.append(K.bar((x0 - lap, y, H + h), (x1 + lap, y, H + h), t, t, P("rail"), sides=3))
    return out


# ================================================================= the front
PIPE_R, PIPE_OFF = 0.060, 0.17                  # the filling pipe, and its middle off the shell


def pipes(level):
    """From a coupling at the front up the shell, over the rim under the knee
    rail, and down through the cone."""
    n, out = (12, 8, 5, 3)[level], []
    r = true_r(PIPE_R, n) if level < 3 else 1.2 * PIPE_R
    for cx in L.CX:
        y = L.CY - RAD - PIPE_OFF
        zt, ye = H + 0.27, L.CY - 0.66
        cone = H + L.TAN * (RAD - L.LEDGE - 0.66 + PIPE_R) + 0.015
        e = 0.16
        up = [(cx, y, zt - e), (cx, y + e, zt), (cx, ye - 0.08, zt), (cx, ye, zt - 0.05), (cx, ye, cone)]
        if level == 3:
            up = [(cx, y, zt), (cx, ye, zt)]
        foot = [(cx, y - 0.17, 1.20), (cx, y - 0.09, 1.20), (cx, y, 1.29)] if level < 3 else [(cx, y, 1.14)]
        out.append(K.pipe(foot + up, r, n, P("pipe"), smooth=level < 3))
        if level < 3:                           # the coupling
            c = (cx, y - 0.17 - GAP, 1.20)
            out.append(K.pipe([c, (c[0], c[1] - 0.10, c[2])], 0.092, max(n - 2, 5), P("steel"), smooth=True))
        if level < 2:                           # clips to the shell
            for z in (2.3, 4.5, 6.7, 8.9, 11.0):
                ya, yb = y + PIPE_R + 0.004, L.CY - true_r(RAD, SIDES[level]) - 0.004
                out.append(K.box(cx - 0.05, cx + 0.05, ya, yb, z - 0.03, z + 0.03, P("steel")))
    return out


# ---------------------------------------------------------------- the ladder
KIT_MODES = ((1, True), (2, False), (4, False), (None, False))
KIT_FORMS = (("prism", "tetra"), ("tetra", "tetra"), ("tetra", "tetra"), ("tetra", "tetra"))
HOOPS = (1, 2, 3, None)


def ladder():
    """Up the back of the left silo to its rim."""
    y = L.CY + true_r(RAD, SIDES[2]) + 0.02
    cx = L.CX[0]
    # walked right to left, the outward side to the rear
    w = RS.WallLadder(RS.Eave((cx + 1.0, y), (cx - 1.0, y), H - 0.1, 0.0, H, 0.0), 1.0, foot=ZF, lean=True)
    return [w, RS.Cage(w, modes=HOOPS)]


# ================================================================== assembly
def build_lod(level):
    groups = {"slab": [slab()], "silos": silo(0, level) + silo(1, level), "tops": tops(level), "pipes": pipes(level)}
    kit = RS.solids(ladder(), level, PAINT, extents=True, modes=KIT_MODES, forms=KIT_FORMS)
    print("TRIS", level, {k: sum(len(f.verts) - 2 for B in v for f in B.bm.faces) for k, v in groups.items()},
          "ladder", sum(len(f.verts) - 2 for M, _n in kit for f in M.bm.faces))
    return MB.assemble("%s_LOD%d" % (L.ASSET, level), [B for v in groups.values() for B in v], kit)


def check_layout():
    """What has to agree before any geometry is worth looking at."""
    bad = []
    cage = ladder()[1]
    if cage.point(0.0, cage.o + RS.CAGE_R + RS.STRAP_T, 0.0)[1] > YE - 0.05:
        bad.append("the ladder's cage leaves the slab")
    if L.CY - RAD - PIPE_OFF - 0.273 < 0.0:
        bad.append("a coupling leaves the slab")
    if L.CX[1] - L.CX[0] < 2 * RAD + 0.4:
        bad.append("the silos are too close")
    return bad


def build_all():
    """Build every tier; the tier bookkeeping is asset_build's."""
    return BUILD.build_all(check_layout, build_lod)


def facts():
    """The footprint is the slab. The skirts' doors open on machinery, not on
    a floor, so it lists none."""
    return {"hero": False, "dwellings": 0, "footprint": [(0.0, 0.0), (XE, 0.0), (XE, YE), (0.0, YE)],
            "storeys": [], "doors": []}


if __name__ == "__main__":
    BUILD.main(build_all, facts)
