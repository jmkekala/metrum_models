# SPDX-License-Identifier: GPL-3.0-or-later

"""Deterministic rebuild of vesisailiot_pari, all four LOD tiers.

    blender --background source.blend --python build.py

builds, exports, renders preview.png and variants.png, and writes the facts
sidecar; `-- facts` and `-- variants` after it do one thing alone. Bake the
textures first (python3 facade_atlas.py export): the UVs index into the
atlas, and the renders read it.

The two clear-water tanks of a water works: closed round drums of cast
concrete side by side, each with a roof that falls gently to a dark flashing,
a locked hatch, two vents and a railed ladder head, and between them the small
boarded valve house from which a pipe with a valve runs into either tank. Build
frame: x to the right, y back, z up, the origin midway between the tanks
(facade_atlas.py); asset_build moves the pivot to the plan's centre.

Construction. Disjoint closed solids in one mesh, GAP apart (mill_build). Both
tanks are one tank placed twice, turned differently. Their slabs have corners
on the axes on every tier, so all share LOD0's plan bounds.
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
import door_floor as DF  # noqa: E402
import mill_build as MB  # noqa: E402
import model_facts  # noqa: E402
import roof_safety as RS  # noqa: E402
import shell_build as SB  # noqa: E402
from mill_build import GAP, RAIL_H, Item  # noqa: E402
from shell_build import Frame  # noqa: E402

asset_build.check_toolchain()
BUILD = asset_build.Asset(L.ASSET, HERE, L.VARIANTS, L.DEFAULT_VARIANT, tint=L.LIT_FACTOR)
K = MB.Kit(L.ATLAS, L.R, L.PATCHES)
P = K.P
PAINT = RS.Paint(L.ATLAS, strip=L.PIPE_STRIP)

SIDES = (64, 48, 32, 24)                        # multiples of 4: corners on the axes
LADDER_AZ = {"left": -52.0, "right": 116.0}     # each tank's ladder: by the house's front, and behind it
TANKS = {n: BK.Place(s * L.CX, 0.0, LADDER_AZ[n]) for n, s in (("left", -1.0), ("right", 1.0))}
SPILL_AZ = {"left": 145.0, "right": 35.0}       # the overflow's bearing, at the rear


# =================================================================== the tanks
Z_APEX = L.Z_EDGE + (L.Z_PEAK - L.Z_EDGE) * L.R_EDGE / (L.R_EDGE - L.PEAK_R)   # where the slope would meet


def roof_z(at, x, y, level):
    """The roof's height under the plan point (x, y) of the tank *at*, on
    this tier's own flat faces."""
    dx, dy, n = x - at.x, y - at.y, SIDES[level]
    k = 2.0 * math.pi / n
    a = math.atan2(dy, dx) % k - k / 2
    r = math.hypot(dx, dy) * math.cos(a) / math.cos(k / 2)
    r = min(max(r, L.PEAK_R if level < 2 else 0.0), L.R_EDGE)
    return Z_APEX - (Z_APEX - L.Z_EDGE) * r / L.R_EDGE


def wall_r(az, z, level, r=0.0):
    """How far a tank's wall is from its middle toward *az* at height *z*, on
    this tier's own flat sides, with room for the square end of a pipe of
    radius *r* and a joint."""
    k = 360.0 / SIDES[level]
    a = math.radians(az % k - k / 2)
    wall = L.R_WALL if level < 3 else L.R_SLAB - (L.R_SLAB - L.R_EDGE) * z / L.Z_WALL
    return wall * math.cos(math.radians(k / 2)) / math.cos(a) + r * math.tan(abs(a)) + 0.010


def tank(at, level):
    n = SIDES[level]
    x, y, w, h, p = L.R["roof"]

    def roof(co):
        u, v = at.uv(co)
        return x + w / 2 + u * p, y + h / 2 + v * p

    def band(y0, z0):
        return "wrap", lambda t, z: (t * L.WRAPS * L.ATLAS, y0 + (z - z0) * L.PPM)
    rings = [(L.R_SLAB, 0.0), (L.R_SLAB, L.Z_SLAB), (L.R_WALL, L.Z_SLAB), (L.R_WALL, L.Z_WALL),
             (L.R_EDGE, L.Z_WALL), (L.R_EDGE, L.Z_EDGE)]
    wall, flash, slab = band(L.WALL_Y0, 0.0), band(L.FLASH_Y0, L.Z_WALL), P("conct")
    skins = [slab, slab, wall, P("soffit"), flash]
    if level == 3:                              # the wall leans out to the slab's edge, the flashing is flush
        rings, skins = [rings[0], rings[4], rings[5]], [wall, flash]
    if level < 2:                               # round a small level middle, or the slopes meet in a point
        rings, skins = rings + [(L.PEAK_R, L.Z_PEAK)], skins + [roof]
    B = K.turned(at.x, at.y, rings, n, skins, roof, P("conc"), phase=0.0)
    if level > 1:
        B.bm.faces.remove(next(f for f in B.bm.faces if len(f.verts) == n and f.verts[0].co.z > 1.0))
        rim = [(a, b, L.Z_EDGE) for a, b in SB.circle(at.x, at.y, L.R_EDGE, n, 0.0)]
        for a, b in SB.edges(rim):
            B.face([a, b, (at.x, at.y, Z_APEX)], roof, True)
        K._round(B)
    return B


def standing(at, ring, z1, level, sides, top):
    """An upright solid on the roof, its plan *ring* of (u, v): each corner's
    foot just off the roof, its top level at *z1*."""
    B = K.builder()
    p = [at.P(u, v, 0.0)[:2] for u, v in ring]
    lo = [(a, b, roof_z(at, a, b, level) + 0.006) for a, b in p]
    hi = [(a, b, z1) for a, b in p]
    for i in range(len(p)):
        j = (i + 1) % len(p)
        B.face([lo[i], lo[j], hi[j], hi[i]], sides)
    B.face(hi, top)
    B.face(list(reversed(lo)), P("dark"))
    return B


def hatch(at, level):
    """A cast curb and a steel lid that overlaps it, with its hinge bar."""
    u, v, h = L.HATCH
    z = 5.22
    ring = [(u - h, v - h), (u + h, v - h), (u + h, v + h), (u - h, v + h)]
    if level == 3:
        return [standing(at, ring, z + 0.09, level, P("conct"), P("galv"))]
    out = [standing(at, ring, z, level, P("conct"), P("conct"))]
    e = h + 0.06
    out.append(at.box(K, u - e, u + e, v - e, v + e, z + GAP, z + 0.09, P("galv"), P("galv"), P("galvd")))
    if level < 2:
        out.append(at.box(K, u - 0.34, u + 0.34, v - e - 0.05, v - e - GAP, z - 0.02, z + 0.07, P("galvd")))
        out.append(at.box(K, u - 0.07, u + 0.07, v + e + GAP, v + e + 0.05, z - 0.06, z + 0.07, P("steel")))
    return out


def vents(at, level):
    """Two mushroom vents."""
    out, g = [], P("galv")
    for u, v in L.VENTS:
        x, y, _z = at.P(u, v, 0.0)
        r = 0.17
        z = max(roof_z(at, x + r * math.cos(a), y + r * math.sin(a), level) for a in (i * math.pi / 8 for i in range(16)))
        z = max(z, roof_z(at, x, y, level)) + 0.006
        if level == 3:
            out.append(K.turned(x, y, [(0.24, z), (0.32, z + 0.70)], 3, [g], g, P("dark"), smooth=False))
            continue
        rings = [(r, z), (r, z + 0.52), (0.36, z + 0.46), (0.36, z + 0.58), (0.10, z + 0.76)]
        skins = [g, P("galvd"), g, g]
        if level == 2:
            rings, skins = [(r, z), (r, z + 0.50), (0.36, z + 0.50), (0.12, z + 0.76)], [g, P("galvd"), g]
        out.append(K.turned(x, y, rings, (16, 10, 6)[level], skins, g, P("dark")))
    return out


# the ladder head's railing: from beside the ladder along the edge, then in past the hatch
RAIL_R, RAIL_A, RAIL_IN = 6.36, (3.4, 12.6, 21.8), 4.0


def railing(at, level):
    """Two runs of it, one either side of the ladder, bent round the edge."""
    out, g = [], P("galv")
    m = (6, 4, 3, 3)[level]
    for s in (1.0, -1.0):
        arc = [(RAIL_R * math.cos(math.radians(a)), s * RAIL_R * math.sin(math.radians(a))) for a in RAIL_A]
        line = arc + [(RAIL_IN, arc[-1][1])]
        if level == 3:
            line = [line[0], line[2], line[3]]

        def run(h, inset, line=line):
            pts = []
            for i, (u, v) in enumerate(line):
                f = inset if i < len(line) - 1 else 0.0
                x, y, _z = at.P(u - f, v - s * inset, 0.0)
                pts.append((x, y, roof_z(at, x, y, level) + h))
            return pts
        r = 0.032 if level < 2 else 0.038
        out.append(K.pipe(run(RAIL_H - r, 0.0), r, m, g, smooth=level == 0))
        if level < 2:
            out.append(K.pipe(run(0.56, 0.075), 0.024, 4 if level == 0 else 3, g, smooth=False))
        if level == 3:
            continue
        posts = [line[0], line[1], line[2], ((line[2][0] + line[3][0]) / 2, line[3][1]), (line[3][0] + 0.03, line[3][1])]
        for i, (u, v) in enumerate(posts[::2] if level == 2 else posts):
            u, v = (u, v) if i else (u, v + s * 0.03)
            x, y, _z = at.P(u, v, 0.0)
            z = roof_z(at, x, y, level)
            lo, hi = (x, y, z + 0.012), (x, y, z + RAIL_H - 2 * r - 0.012)
            if level == 0:
                out.append(K.bar(lo, hi, 0.05, 0.05, g, up=(at.c, at.s, 0.0), sides=4))
            else:
                out.append(K.thin(lo, hi, 0.055, "galv"))
    return out


def ladder(at):
    p0, p1 = at.P(L.R_WALL, -1.0, 0.0)[:2], at.P(L.R_WALL, 1.0, 0.0)[:2]
    eave = RS.Eave(p0, p1, L.Z_WALL, L.R_EDGE - L.R_WALL, L.Z_EDGE, 0.0)
    return RS.WallLadder(eave, 1.0, lean=True, brackets=[0.6, 2.3, 4.0])


KIT_MODES = ((1, True), (2, True), (4, False), (None, False))


def guard(at, level):
    """The locked plate over the ladder's lower rungs."""
    u = L.R_EDGE + RS.EAVE_CLEAR + RS.RAIL_D + 0.004
    if level == 3:                              # the ladder's two rails instead
        return [K.thin(at.P(u - 0.03, v, 0.0), at.P(u - 0.03, v, L.Z_EDGE + RS.LADDER_TOP), 0.07, "galv")
                for v in (-RS.LADDER_W / 2, RS.LADDER_W / 2)]
    out = [at.box(K, u, u + 0.03, -0.27, 0.27, 0.45, 2.45, P("galv"))]
    if level < 2:
        out.append(at.box(K, u + 0.03 + GAP, u + 0.08, 0.13, 0.22, 1.30, 1.46, P("steel")))
    return out


def spill(name, level):
    """The overflow: a pipe from under the roof's edge down the wall, open
    over a small gully on the ground."""
    at = TANKS[name]
    q = BK.Place(at.x, at.y, SPILL_AZ[name])
    r, n = 0.11, (10, 7, 4, 3)[level]
    u0, u1 = wall_r(SPILL_AZ[name], 3.7, level, 1.1 * r), L.R_WALL + 0.36
    path = [q.P(u0, 0.0, 3.85), q.P(u1, 0.0, 3.85), q.P(u1, 0.0, 0.42)]
    out = [K.pipe(path, r, n, P("galv"), smooth=level < 3)]
    if level < 3:
        out.append(q.box(K, u1 - 0.12, u1 + 0.52, -0.30, 0.30, 0.0, 0.26, P("conc"), P("conct"), P("conc")))
    if level < 2:
        out.append(q.box(K, u1 - 0.02, u1 + 0.42, -0.20, 0.20, 0.26 + GAP, 0.29, P("galvd")))
        for z in (1.6, 3.0):
            out.append(q.box(K, L.R_WALL + 0.004, u1 - r - 0.012, -0.03, 0.03, z, z + 0.05, P("galvd")))
    return out


# =================================================================== the house
H = L.H
ROOF_D = 0.12                                   # how far its roof lies under the coping
PLAN = [(-L.HX, L.HY0), (L.HX, L.HY0), (L.HX, L.HY1), (-L.HX, L.HY1)]
ITEMS = {w: [Item(n, s, z, L.SIZES[n], L.ENTRY_D if n == "entry" else 0.0, L.CASE, foot=n == "entry",
                  floor=L.FLOOR if n == "entry" else None) for n, s, z in v[3]] for w, v in L.WALLS.items()}


def house(level):
    S, B = MB.Shell(), K.builder()
    x, y, _w, _h, p = L.R["boards"]
    for name, (p0, p1, off, _i) in L.WALLS.items():
        fr = Frame(p0, p1)
        if level == 3 and ITEMS[name]:
            S.rect(fr.P, 0.0, fr.L, 0.0, H, K.region(fr, "far_" + name, 0.0, 0.0))
            continue
        foot = [(0.0, 0.0)]
        for i in ITEMS[name]:
            i.add(K, S, B, fr, level < 2)
            if i.foot:
                a0, a1, _b0, b1 = i.hole
                foot += [(a0, 0.0), (a0, b1), (a1, b1), (a1, 0.0)]
        S.add(fr.P, foot + [(fr.L, 0.0), (fr.L, H), (0.0, H)],
              lambda co, fr=fr, off=off: (x + (fr.s_of(co) + off) * p, y + co[2] * p),
              [SB.rect_poly(i.hole) for i in ITEMS[name] if not i.foot])
    fx, fy, _w, _h, fp = L.R["felt"]

    def felt(co):
        return fx + (co[0] + L.HX) * fp, fy + (co[1] - L.HY0) * fp
    if level == 3:
        S.add(lambda a, b: (a, b, H), PLAN, felt)
    else:
        t, z = 0.18, H - ROOF_D
        inner = SB.rect_poly((-L.HX + t, L.HX - t, L.HY0 + t, L.HY1 - t))
        S.add(lambda a, b: (a, b, H), PLAN, P("edge"), [inner])
        for (a, b), (d, e) in SB.edges(inner):
            S.add(lambda q, zz, a=a, b=b, d=d, e=e: (a + (d - a) * q, b + (e - b) * q, zz),
                  [(0.0, z), (1.0, z), (1.0, H), (0.0, H)], P("reveal"))
        S.add(lambda a, b: (a, b, z), inner, felt)
    S.build(B)
    SB.close_solid(B, P("conc"), count=1)
    return B


def fittings(level):
    """The lamp over the door, the switch cabinet beside it."""
    x, y = -L.HX + ITEMS["front"][0].s, L.HY0
    out = [K.box(x - 0.22, x + 0.22, y - 0.15, y - GAP, 2.34, 2.47, P("lamp"), P("edge"), P("lamp"))]
    if level < 3:
        s0, s1, z0, z1 = L.CABINET
        out.append(K.box(s0 - L.HX, s1 - L.HX, y - 0.22, y - GAP, z0, z1, P("cab")))
    return out


PIPE_X, PIPE_Y, PIPE_Z, PIPE_R = 1.95, -3.85, 0.62, 0.17       # where the pipes turn toward their tanks


def pipe(s, level):
    """From the house's side toward the tank on side *s* (+1 right): out of
    the wall, a bend, a valve and into the tank square to its wall."""
    cx = s * L.CX
    az = math.degrees(math.atan2(-PIPE_Y, cx - s * PIPE_X))
    at = BK.Place(s * PIPE_X, PIPE_Y, az)
    end = math.hypot(cx - s * PIPE_X, PIPE_Y) - wall_r(az + 180.0, PIPE_Z - PIPE_R, level, PIPE_R + 0.06)
    m, r, n = 0.54, PIPE_R, (12, 8, 5, 3)[level]
    q = [(s * (L.HX + GAP), PIPE_Y, PIPE_Z), (s * PIPE_X, PIPE_Y, PIPE_Z)]
    if level == 3:
        return [K.pipe(q + [at.P(end, 0.0, PIPE_Z)], r, n, P("galv"))]
    out = BK.valve(K, at, m, 0.0, PIPE_Z, r, level)
    out.append(K.pipe(q + [at.P(m - 0.132, 0.0, PIPE_Z)], r, n, P("galv")))
    out += BK.pipe_run(K, at, [(m + 0.132, 0.0, PIPE_Z), (end, 0.0, PIPE_Z)], r, level, (False, True))
    return out


# ================================================================== assembly
def build_lod(level):
    groups = {"tanks": [tank(a, level) for a in TANKS.values()], "hatches": [], "vents": [], "rails": [], "guards": [],
              "spill": [B for n in TANKS for B in spill(n, level)], "house": [house(level)] + fittings(level),
              "pipes": pipe(-1.0, level) + pipe(1.0, level)}
    for a in TANKS.values():
        groups["hatches"] += hatch(a, level)
        groups["vents"] += vents(a, level)
        groups["rails"] += railing(a, level)
        groups["guards"] += guard(a, level)
    kit = RS.solids([ladder(a) for a in TANKS.values()], level, PAINT, modes=KIT_MODES)
    if os.environ.get("TRIS"):
        print("TRIS", level, {k: sum(len(f.verts) - 2 for B in v for f in B.bm.faces) for k, v in groups.items()},
              "ladders", sum(len(f.verts) - 2 for M, _n in kit for f in M.bm.faces))
    return MB.assemble("%s_LOD%d" % (L.ASSET, level), [B for v in groups.values() for B in v], kit)


# ==================================================================== checks
def check_layout():
    """What has to agree before any geometry is worth looking at."""
    bad = []
    if any(n % 4 for n in SIDES):
        bad.append("a tier has no corners on the axes")
    for x, y in PLAN:
        if min(math.hypot(x - a.x, y - a.y) for a in TANKS.values()) < L.R_SLAB + 0.15:
            bad.append("the house is within 0.15 m of a tank")
    for name, its in ITEMS.items():
        for i in its:
            if i.hole[0] < 0.2 or i.hole[1] > L.length(name) - 0.2 or i.hole[3] > H - L.COPING - 0.1:
                bad.append("%s: %s leaves its wall" % (name, i.name))
            if i.floor:
                bad += DF.problems(i.floor, i.name, i.rect, i.depth)
        if {i.hole for i in its} != {L.hole(*q) for q in L.WALLS[name][3]}:
            bad.append("%s: the far picture and the mesh place the openings apart" % name)
    far = [(n, a.P(L.R_EDGE + 0.35, v, 0.0)) for n, a in TANKS.items() for v in (-0.3, 0.3)]
    far += [(n, BK.Place(TANKS[n].x, 0.0, SPILL_AZ[n]).P(L.R_WALL + 0.9, v, 0.0)) for n in TANKS for v in (-0.3, 0.3)]
    for n, (x, y, _z) in far:
        if abs(x) > L.CX + L.R_SLAB or abs(y) > L.R_SLAB:
            bad.append("%s tank: a fitting leaves the tanks' bounds" % n)
        if abs(x) < L.HX + 0.6 and L.HY0 - 0.6 < y < L.HY1 + 0.6:
            bad.append("%s tank: its ladder crowds the house" % n)
    lad = ladder(TANKS["left"])
    return bad + RS.problems(lad, "a tank's ladder", [])


def build_all():
    """Build every tier; the tier bookkeeping is asset_build's."""
    return BUILD.build_all(check_layout, build_lod)


# ===================================================================== facts
def footprint():
    """The two tanks' walls and the house's as one outline, which bridges the
    gaps between them where the pipes run and at the house's rear."""
    a0, a1 = 207.0, 553.0                       # the right tank's far way round, from the house's front to its rear
    m = 48
    right = [(L.CX + L.R_WALL * math.cos(a), L.R_WALL * math.sin(a))
             for a in (math.radians(a0 + (a1 - a0) * i / m) for i in range(m + 1))]
    left = [(-x, y) for x, y in reversed(right)]
    return [PLAN[0], PLAN[1]] + right + [PLAN[2], PLAN[3]] + left


def facts():
    """The facts sidecar's per-asset half, in the build frame. The house has
    the one floor; the tanks have none."""
    i = ITEMS["front"][0]
    return {
        "hero": False, "dwellings": 0, "footprint": footprint(),
        "storeys": [(0.0, (2 * L.HX - 0.4) * (L.HY1 - L.HY0 - 0.4))],
        "doors": [model_facts.wall_door("entrance", "entrance", *L.WALLS["front"][:2], i.s, 0.0, *i.size, True)],
        "passages": [],
    }


if __name__ == "__main__":
    BUILD.main(build_all, facts)
