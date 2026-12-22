# SPDX-License-Identifier: GPL-3.0-or-later

"""Deterministic rebuild of lipeasailiot_nelikko, all four LOD tiers.

    blender --background source.blend --python build.py

builds, exports, renders preview.png and variants.png, and writes the facts
sidecar; `-- facts` and `-- variants` after it do one thing alone. Bake the
textures first (python3 facade_atlas.py export): the UVs index into the
atlas, and the renders read it.

A pulp mill's liquor tanks in a low concrete bund: two low ones at the front,
one a step behind the other, and two tall ones behind them, the first with a
darker top. Railings round the roofs, a bridge between each pair, a caged
ladder to each, a pipe rack along the left side, and a pump shelter at the
front. Build frame: x along the front from its left end, y back from the
front plane, z up (facade_atlas.py); asset_build moves the pivot to the
plan's centre.

Construction. Disjoint closed solids in one mesh, GAP apart (mill_build). The
bund covers the whole plan and sets its four sides on every tier.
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
BUILD = asset_build.Asset(L.ASSET, HERE, L.VARIANTS, L.DEFAULT_VARIANT, tint=L.LIT_FACTOR)
K = MB.Kit(L.ATLAS, L.R, L.PATCHES)
P = K.P
PAINT = RS.Paint(L.ATLAS, strip=L.PIPE_STRIP)

XE, YE = L.XE, L.YE
ZS = 0.05                                       # the bund's floor
ZF = ZS + GAP                                   # what stands on it


def bund():
    """The floor and the low wall round it, one solid."""
    S, t, h = MB.Shell(), L.BUND_T, L.BUND_H
    outer = [(0.0, 0.0), (XE, 0.0), (XE, YE), (0.0, YE)]
    inner = [(t, t), (XE - t, t), (XE - t, YE - t), (t, YE - t)]

    def conc(co):
        return (co[0] + co[1]) * L.PPM, L.CONC_Y0 + co[2] * L.PPM
    for ring, z0 in ((outer, 0.0), (inner, ZS)):
        for a, b in SB.edges(ring):
            S.add(lambda s, z, a=a, b=b: (a[0] + (b[0] - a[0]) * s, a[1] + (b[1] - a[1]) * s, z),
                  [(0.0, z0), (1.0, z0), (1.0, h), (0.0, h)], conc)
    S.add(lambda x, y: (x, y, h), outer, P("conct"), [inner])
    x, y, _w, _h, p = L.R["floor"]
    S.add(lambda q, r: (q, r, ZS), inner, lambda co: (x + co[1] * p, y + co[0] * p))
    S.add(lambda q, r: (q, r, 0.0), outer, P("conc"))
    return S.build(K.builder())


# =================================================================== the tanks
SIDES = (24, 16, 12, 8)
LEDGE, RISE = 0.42, 0.24                        # the level edge a railing stands on; the cone's slope
RAIL_N = {2.50: 12, 3.75: 16}                   # the railings' sides


def polar(name, az, r):
    cx, cy = L.TANKS[name][:2]
    return cx + r * math.cos(math.radians(az)), cy + r * math.sin(math.radians(az))


def tank(name, level):
    cx, cy, r, h, off = L.TANKS[name]
    n = SIDES[level]
    x, y, w, _h, p = L.R["roof"]
    k = 3.75 / r

    def roof(co):
        return x + w / 2 + (co[0] - cx) * k * p, y + w / 2 + (co[1] - cy) * k * p

    def shell(y0, top):
        return "wrap", lambda t, z: ((t + off) * L.ATLAS, y0 + (z - top) * L.CLAD_P)
    low, dark = shell(L.CLAD_Y0, h - L.CLAD_H), shell(L.DARK_Y0, h - L.BAND_H)
    peak = h + RISE * (r - LEDGE - 0.25)
    rings, skins = [(r, ZF)], []
    if name == L.BANDED:
        rings, skins = rings + [(r, h - L.BAND_H), (r, h)], [low, dark]
    else:
        rings, skins = rings + [(r, h)], [low]
    if level < 3:
        rings, skins = rings + [(r - LEDGE, h)], skins + [roof]
    rings, skins = rings + [(0.25, peak)], skins + [roof]
    out = [K.turned(cx, cy, [(true_r(a, n), z) for a, z in rings], n, skins, P("clad"), P("conc"))]
    if level == 2:                              # the vent on its top
        out.append(K.thin((cx, cy, peak + GAP), (cx, cy, peak + 0.50), 0.36, "clad"))
    elif level < 2:
        out.append(K.turned(cx, cy, [(0.14, peak + GAP), (0.14, peak + 0.30), (0.26, peak + 0.34), (0.05, peak + 0.52)],
                            (10, 6)[level], [P("clad")] * 3, P("clad"), P("cladd")))
    return out


def facing(name, other):
    """The bearing of tank *other* from *name*, in degrees."""
    (ax, ay), (bx, by) = L.TANKS[name][:2], L.TANKS[other][:2]
    return math.degrees(math.atan2(by - ay, bx - ax))


BRIDGES = (("low_left", "low_right"), ("tall_front", "tall_rear"))
OTHER = {a: b for q in BRIDGES for a, b in (q, q[::-1])}


def rail_ring(name):
    """A railing's outline, its first side toward the tank it is bridged to."""
    cx, cy, r = L.TANKS[name][:3]
    n = RAIL_N[r]
    return SB.circle(cx, cy, r - 0.03, n, facing(name, OTHER[name]) / 360.0 * n - 0.5)


def bridge(a, b, level):
    """From roof to roof, its rails going on from the two railings' ends."""
    z = L.TANKS[a][3]
    p, q = rail_ring(a), rail_ring(b)
    out = []
    mid = [((e[0][0] + e[1][0]) / 2, (e[0][1] + e[1][1]) / 2) for e in (p, q)]
    d = [(mid[1][i] - mid[0][i]) for i in (0, 1)]
    ln = math.hypot(*d)
    d = [v / ln for v in d]
    w = math.hypot(p[1][0] - p[0][0], p[1][1] - p[0][1])
    e, up = (0.16, 0.03) if level < 3 else (0.0, 0.17)      # it rests on the ledges, or lies clear of a bare cone
    out.append(K.bar(*[(m[0] - s * d[0] * e, m[1] - s * d[1] * e, z + up + GAP) for m, s in zip(mid, (1, -1))],
                     w - 0.24, 0.06, P("grate")))
    if level == 3:
        return out
    for i, j, s in ((0, 1, 1.0), (1, 0, -1.0)):             # left and right, inside the railings' corners
        for h, t, inset in ((RAIL_H - 0.03, 0.06, 0.07), (0.555, 0.045, 0.14))[:2 if level < 2 else 1]:
            ends = []
            for v, u in ((p[i], 1.0), (q[j], -1.0)):
                ends.append((v[0] + u * d[0] * 0.03 - s * d[1] * inset, v[1] + u * d[1] * 0.03 + s * d[0] * inset, z + h))
            out.append(K.bar(*ends, t, t, P("rail"), sides=3))
    return out


# ---------------------------------------------------------------- the ladders
LADDER_AZ = {"low_left": 128.0, "tall_front": 222.0}
KIT_MODES = ((1, True), (2, False), (None, False), (None, False))
KIT_FORMS = (("tetra", "tetra"),) * 4
HOOPS = (1, 3, None, None)


def ladder(name):
    cx, cy, r, h, _o = L.TANKS[name]
    a, k = LADDER_AZ[name], true_r(r, SIDES[0]) + 0.03
    x, y = polar(name, a, k)
    tx, ty = -math.sin(math.radians(a)), math.cos(math.radians(a))
    w = RS.WallLadder(RS.Eave((x - tx, y - ty), (x + tx, y + ty), h - 0.1, 0.0, h, 0.0), 1.0, foot=ZF, lean=True)
    return [w, RS.Cage(w, modes=HOOPS)]


# ================================================================ rack and pipes
FRAMES = (7.7, 12.6, 17.5, 22.4)                # the rack's frames: y
DECKS = (4.2, 5.7)                              # its two beams' tops
ENDS = (23.0, 23.7)                             # where the pipes go into the ground: the lower deck's, the upper's


def rack(level):
    s, out = P("steel"), []
    x0, x1 = L.RACK_X
    frames = FRAMES if level < 3 else FRAMES[:2] + FRAMES[3:]
    for y in frames:
        for x in (x0, x1):
            out.append(K.box(x - 0.11, x + 0.11, y - 0.11, y + 0.11, ZF, DECKS[1] + 0.3 if level < 3 else DECKS[1], s))
        for z in DECKS if level < 3 else DECKS[1:]:
            out.append(K.box(x0 + 0.11 + GAP, x1 - 0.11 - GAP, y - 0.09, y + 0.09, z - 0.2, z, s))
    for a, b in zip(frames, frames[1:]):        # the stringers between the frames; far off the outer one alone
        for x in (x0, x1)[:2 if level < 2 else 1]:
            out.append(K.box(x - 0.06, x + 0.06, a + 0.11 + GAP, b - 0.11 - GAP, DECKS[1] - 0.2, DECKS[1] - 0.04, s))
    return out


def side(name, az, level, r=0.0):
    """How far a tank's side is from its middle toward *az*, on this tier's
    own flat sides, less a joint; *r*, the radius of a pipe that ends there."""
    n = SIDES[level]
    k = 360.0 / n
    a = math.radians((az + k / 2) % k - k / 2)  # from the middle of the flat side
    return true_r(L.TANKS[name][2], n) * math.cos(math.pi / n) / math.cos(a) + r * math.tan(abs(a)) + 0.012


def pipes(level):
    """Five on the rack, each of its own thickness: two down to a valve at a
    tall tank's foot, one up a tall tank's side, one down behind a low one,
    one into the ground; and the two suction lines of the pumps."""
    n = (10, 6, 4, 3)[level]
    out = []

    def pipe(path, r, uv="clad"):
        out.append(K.pipe(path, r if level < 3 else r * 1.15, n, P(uv), smooth=level < 3))
    for name, x, r, z, uv in (("tall_front", 1.12, 0.26, 0.95, "clad"), ("tall_rear", 1.60, 0.15, 0.80, "edge")):
        cx, cy = L.TANKS[name][:2]
        zz = DECKS[0 if level < 3 else 1] + 1.15 * r + GAP
        end = cx - side(name, 180.0, level)
        xd = 2.55
        if level == 3:
            if name == "tall_front":
                pipe([(x, ENDS[0], zz), (x, cy, zz), (end, cy, zz)], r, uv)
            continue
        pipe([(x, ENDS[0], ZF), (x, ENDS[0], zz), (x, cy, zz), (xd, cy, zz), (xd, cy, z), (xd + 0.30, cy, z)], r, uv)
        v = xd + 0.30 + GAP                     # the valve, its stub into the tank and its wheel
        e = r + 0.07
        out.append(K.box(v, v + 0.26, cy - e, cy + e, z - e, z + e, P("steel")))
        if end - v - 0.26 > 0.02:
            pipe([(v + 0.26 + GAP, cy, z), (end, cy, z)], r, uv)
        if level < 2:
            zt = z + e + GAP
            out.append(K.bar((v + 0.13, cy, zt), (v + 0.13, cy, zt + 0.3), 0.05, 0.05, P("rail"), up=(1, 0, 0), sides=3))
            out.append(K.turned(v + 0.13, cy, [(0.18, zt + 0.3 + GAP), (0.18, zt + 0.35)], (10, 6)[level],
                                [P("dark")], P("dark"), P("dark"), smooth=False))
    top = DECKS[1] + GAP
    r = 0.18                                    # the filling line up the first tall tank
    a, b = polar("tall_front", 156.0, L.TANKS["tall_front"][2] + 0.42)
    e = side("tall_front", 156.0, level, 1.15 * r)
    pipe([(1.66, ENDS[1], ZF if level < 3 else top + r), (1.66, ENDS[1], top + r), (1.66, b, top + r), (a, b, top + r),
          (a, b, 11.2), (*polar("tall_front", 156.0, e), 11.2)][0 if level < 3 else 1:], r)
    if level == 3:
        return out
    r, x = 0.12, 1.25                           # down to the low tank's rear
    e = side("low_left", 90.0, level)
    cx, cy = L.TANKS["low_left"][:2]
    pipe([(x, ENDS[1], ZF), (x, ENDS[1], top + r), (x, 6.85, top + r), (cx, 6.85, top + r), (cx, 6.85, 1.1), (cx, cy + e, 1.1)],
         r, "edge")
    if level < 2:
        r, x = 0.07, 0.98
        pipe([(x, ENDS[1], ZF), (x, ENDS[1], top + r), (x, 7.25, top + r), (x, 7.25, ZF)], r, "rail")
    x0, x1, y0, y1, _h = L.SHELTER              # suction
    e = side("low_left", -45.0, level, 0.15)
    y = L.TANKS["low_left"][1] - 3.3 * math.sin(math.pi / 4)
    pipe([(*polar("low_left", -45.0, e), 0.55), (*polar("low_left", -45.0, 3.3), 0.55), (x0 - GAP, y, 0.55)], 0.13)
    cx, cy = L.TANKS["low_right"][:2]
    pipe([(cx, cy - side("low_right", -90.0, level), 0.55), (cx, y1 + GAP, 0.55)], 0.13)
    return out


# ================================================================== the shelter
def shelter(level):
    """Three sheet walls under a lean-to roof, open to the front, over the
    pumps and their switch cabinet."""
    x0, x1, y0, y1, h = L.SHELTER
    x, y, _w, _hh, p = L.R["sheet"]

    def sheet(co):
        s = co[0] - x0 if abs(co[1] - y1) < 1e-3 or abs(co[1] - y1 + 0.1) < 1e-3 else co[1] - y0
        return x + s * p, y + (co[2] - ZF) * p
    e = P("edge")
    rise, o = 0.30, 0.18

    def lid(q, z, a):
        return a, q, z
    zr = h + GAP
    ring = [(y0 - o, zr + rise * -o / (y1 - y0) + rise), (y1 + o * 0.6, zr - 0.06), (y1 + o * 0.6, zr + 0.06),
            (y0 - o, zr + rise * -o / (y1 - y0) + rise + 0.12)]
    ring = [(q, z + 0.09) for q, z in ring]
    out = [K.extrude(ring, lid, x0 - 0.15, x1 + 0.15, [P("steeld"), e, P("clad"), e], e)]
    if level == 3:
        out.append(K.box(x0, x1, y0, y1, ZF, h, [P("dark"), sheet, sheet, sheet], e, P("dark")))
        return out
    t = 0.1
    plan = [(x0, y0), (x0 + t, y0), (x0 + t, y1 - t), (x1 - t, y1 - t), (x1 - t, y0), (x1, y0), (x1, y1), (x0, y1)]
    dark = P("cladd")
    out.append(K.extrude(plan, lambda q, r, z: (q, r, z), ZF, h, [e, dark, dark, dark, e, sheet, sheet, sheet],
                         P("conc"), e))
    a, b = y0 + 0.35, y1 - t - 0.12             # two pumps on their plinths, and the cabinet
    for q in (x0 + 0.45, x0 + 1.45):
        out.append(K.box(q, q + 0.75, a, b, ZF, 0.45, P("conc"), P("conct"), P("conc")))
        if level < 2:
            m = (a + b) / 2
            out.append(K.pipe([(q + 0.05, m, 0.45 + 0.22), (q + 0.70, m, 0.45 + 0.22)], 0.19, (10, 6)[level], P("steel")))
    out.append(K.box(x1 - 1.05, x1 - 0.30, b - 0.40, b, ZF + 0.1, 1.95, P("cab"), P("cab"), P("dark")))
    return out


def lamps(level):
    """Few: one at the shelter's front, two under the rack's frames, and one
    beside the tall ladder. The farthest tier keeps one on the rack."""
    g, m, out = P("edge"), P("lamp"), []
    x0, x1, y0, _y1, h = L.SHELTER
    a, near = (x0 + x1) / 2, level < 3
    out.append(K.box(a - 0.35, a + 0.35, y0 - 0.14, y0 + 0.10 if near else y0 - GAP, h - 0.122 if near else h - 0.14,
                     h - GAP, m, g, m))
    z = DECKS[0 if near else 1] - 0.2 - GAP
    for y in (FRAMES[0], FRAMES[2]) if near else (FRAMES[0],):
        out.append(K.box(1.02, 1.62, y - 0.10, y + 0.10, z - 0.12, z, m, g, m))
    az = LADDER_AZ["tall_front"] + 26.0
    cx, cy = polar("tall_front", az, side("tall_front", az, level) + 0.22)
    out.append(K.turned(cx, cy, [(0.17, 5.0), (0.17, 5.14)], 4 if level else 8, [m], g, m, smooth=False))
    return out


# ================================================================== assembly
def build_lod(level):
    groups = {"bund": [bund()], "tanks": [B for n in L.TANKS for B in tank(n, level)], "rails": [],
              "bridges": [B for q in BRIDGES for B in bridge(*q, level)], "rack": rack(level), "pipes": pipes(level),
              "shelter": shelter(level), "lamps": lamps(level)}
    if level < 3:
        for n, (_x, _y, _r, h, _o) in L.TANKS.items():
            groups["rails"] += K.railing(rail_ring(n), h, level, skip=0, middles=False)
    parts = [q for n in LADDER_AZ for q in ladder(n)]
    kit = RS.solids(parts, level, PAINT, extents=level < 3, modes=KIT_MODES, forms=KIT_FORMS)
    if os.environ.get("TRIS"):
        print("TRIS", level, {k: sum(len(f.verts) - 2 for B in v for f in B.bm.faces) for k, v in groups.items()},
              "ladders", sum(len(f.verts) - 2 for M, _n in kit for f in M.bm.faces))
    return MB.assemble("%s_LOD%d" % (L.ASSET, level), [B for v in groups.values() for B in v], kit)


# ==================================================================== checks
def check_layout():
    """What has to agree before any geometry is worth looking at."""
    bad, t = [], L.BUND_T + 0.2
    tanks = list(L.TANKS.items())
    for i, (n, (x, y, r, _h, _o)) in enumerate(tanks):
        if x - r < t or x + r > XE - t or y - r < t or y + r > YE - t:
            bad.append("%s is within 0.2 m of the bund" % n)
        bad += ["%s and %s are within 0.4 m" % (n, m) for m, (u, v, q, _g, _p) in tanks[i + 1:]
                if math.hypot(x - u, y - v) < r + q + 0.4]
    for n in LADDER_AZ:
        cage = ladder(n)[1]
        for a in (-0.4, 0.0, 0.4):
            x, y, _z = cage.point(a, cage.o + RS.CAGE_R + RS.STRAP_T, 0.0)
            if not (t - 0.2 < x < XE - t + 0.2 and t - 0.2 < y < FRAMES[0] + 9.0):
                bad.append("%s's ladder leaves the bund" % n)
            bad += ["%s's ladder meets %s" % (n, m) for m, (u, v, q, _h, _o) in tanks
                    if m != n and math.hypot(x - u, y - v) < q + 0.3]
    return bad


def build_all():
    """Build every tier; the tier bookkeeping is asset_build's."""
    return BUILD.build_all(check_layout, build_lod)


# ===================================================================== facts
def facts():
    """The facts sidecar's per-asset half, in the build frame. The footprint
    is the bund. Tanks have no door and no occupied floor, so it lists none."""
    return {
        "hero": False, "dwellings": 0,
        "footprint": [(0.0, 0.0), (XE, 0.0), (XE, YE), (0.0, YE)],
        "storeys": [], "doors": [], "passages": [],
    }


if __name__ == "__main__":
    BUILD.main(build_all, facts)
