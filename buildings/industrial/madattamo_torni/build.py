# SPDX-License-Identifier: GPL-3.0-or-later

"""Deterministic rebuild of madattamo_torni, all four LOD tiers.

    blender --background source.blend --python build.py

builds, exports, renders preview.png and variants.png, and writes the facts
sidecar; `-- facts` and `-- variants` after it do one thing alone. Bake the
textures first (python3 facade_atlas.py export): the UVs index into the
atlas, and the renders read it.

The sludge digester of a wastewater plant: an insulated upright vessel on a
concrete foot, a steel stair winding up its front in three flights, a railed
platform with the mixer and the gas dome in the middle of its roof, the gas
pipe down its right side, and a low pump and heating house against its right
front. Build frame: x along the front from its left end, y back from the
front plane, z up (facade_atlas.py); asset_build moves the pivot to the
plan's centre.

Construction. Disjoint closed solids in one mesh, GAP apart (mill_build). The
stair's concrete pad, the house's right wall, the lamp over its door and the
vessel's manhole set the four sides of the plan on every tier.
"""

import importlib
import math
import os
import sys

from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import facade_atlas as L  # noqa: E402  (layout constants shared with the atlas)
importlib.reload(L)       # an interactive session must not keep a stale layout

sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "scripts"))
import asset_build  # noqa: E402
import door_floor as DF  # noqa: E402
import mill_build as MB  # noqa: E402
import model_facts  # noqa: E402
import roof_safety as RS  # noqa: E402
import shell_build as SB  # noqa: E402
from mill_build import DECK_T, GAP, RAIL_H, Item, true_r  # noqa: E402
from shell_build import Frame  # noqa: E402

asset_build.check_toolchain()
BUILD = asset_build.Asset(L.ASSET, HERE, L.VARIANTS, L.DEFAULT_VARIANT, tint=L.LIT_FACTOR)
K = MB.Kit(L.ATLAS, L.R, L.PATCHES)
P = K.P
PAINT = RS.Paint(L.ATLAS, patch=L.PATCHES["rail"])

XE, YE = 14.0, 13.0                             # the plan's far sides
CX, CY, H = L.CX, L.CY, L.H
SIDES = (48, 24, 16, 12)                        # the vessel's sides a tier


def polar(az, r, side=0.0):
    """The plan point *r* out from the vessel's middle toward *az* degrees,
    *side* metres to the left of that line."""
    a = math.radians(az)
    return CX + r * math.cos(a) - side * math.sin(a), CY + r * math.sin(a) + side * math.cos(a)


def at(az, r, z, side=0.0):
    return (*polar(az, r, side), z)


def skin(level):
    """Just clear of the vessel's corners on this tier: where things begin."""
    return true_r(L.R_VESSEL, SIDES[level]) + 0.004


# ================================================================ curved solids
def sector(a0, a1, r0, r1, z0, z1, sides, top=None, bottom=None, step=6.0):
    """A block between two bearings and two radii."""
    m = max(1, math.ceil((a1 - a0) / step - 1e-6))
    azs = [a0 + (a1 - a0) * i / m for i in range(m + 1)]
    ring = [polar(a, r1) for a in azs] + [polar(a, r0) for a in reversed(azs)]
    return SB.prism(K.builder(), ring, z0, z1, sides, top or sides, bottom or top or sides)


def helix(nodes, sec, skins, low=None):
    """A member along the stair: the section *sec* of (radius, height) carried
    through *nodes* of (bearing, z), plumb. *skins*: a UV function, or one an
    edge of the section, or ("run", fn) with fn(i, d, r), i the leg and d the
    metres along it. *low* cuts its underside off at that height."""
    B, m = K.builder(), len(sec)
    skins = skins if isinstance(skins, list) else [skins] * m
    rows = [[at(a, r, max(z + h, low) if low is not None else z + h) for r, h in sec] for a, z in nodes]
    for i, (g, h) in enumerate(zip(rows, rows[1:])):
        d = math.radians(nodes[i + 1][0] - nodes[i][0]) * (R_IN + R_OUT) / 2
        for k in range(m):
            j = (k + 1) % m
            fn = skins[k]
            if isinstance(fn, tuple):
                fn = [fn[1](i, 0.0, sec[k][0]), fn[1](i, 0.0, sec[j][0]), fn[1](i, d, sec[j][0]), fn[1](i, d, sec[k][0])]
            B.face([g[k], g[j], h[j], h[k]], fn)
    B.face(rows[0], P("rail"))
    B.face(list(reversed(rows[-1])), P("rail"))
    return B


# =================================================================== the vessel
def cladding(t, z):
    return t * 2 * L.ATLAS, L.CLAD_Y0 + (z - L.Z_FOOT) * L.CLAD_P


def concrete(t, z):
    return t * 2 * L.ATLAS, L.FOOT_Y0 + z * L.PPM


def roof_uv(co):
    x, y, w, h, p = L.R["roof"]
    return x + w / 2 + (co[0] - CX) * p, y + h / 2 + (co[1] - CY) * p


def cone_z(r):
    """The roof's height *r* from the middle."""
    return L.Z_PEAK - (L.Z_PEAK - L.Z_EAVE) * (max(r, L.PEAK_R) - L.PEAK_R) / (L.R_TRIM - L.PEAK_R)


def vessel(level):
    n = SIDES[level]
    rings = [(L.R_FOOT, 0.0), (L.R_FOOT, L.Z_FOOT), (L.R_VESSEL, L.Z_FOOT), (L.R_VESSEL, L.Z_CLAD),
             (L.R_TRIM, L.Z_CLAD), (L.R_TRIM, L.Z_EAVE), (L.PEAK_R, L.Z_PEAK)]
    skins = [("wrap", concrete), P("cladd"), ("wrap", cladding), P("soffit"), P("edge"), roof_uv]
    if level == 3:                              # one side from foot to eave, the ledges gone
        rings = [(L.R_VESSEL, 0.0), (L.R_VESSEL, L.Z_FOOT), (L.R_VESSEL, L.Z_CLAD), (L.R_VESSEL, L.Z_EAVE),
                 (L.PEAK_R, L.Z_PEAK)]
        skins = [("wrap", concrete), ("wrap", cladding), P("edge"), roof_uv]
    return K.turned(CX, CY, [(true_r(r, n), z) for r, z in rings], n, skins, roof_uv, P("conc"))


# ==================================================================== the stair
R_IN, R_OUT = 5.64, 5.64 + L.STAIR_W
AZ0, STEP = -144.0, 2.4                         # where it starts; one tread's bearing
FLIGHTS, RISERS, LANDING = 3, 20, 8.5           # flights, risers in each, a landing's bearing
Z_DECK = 11.0                                   # the roof platform's floor and the stair's top
RISE = Z_DECK / (FLIGHTS * RISERS)
FLIGHT = (RISERS - 1) * STEP
LEGS = [AZ0 + k * (FLIGHT + LANDING) for k in range(FLIGHTS)]           # each flight's foot
AZ_TOP = LEGS[-1] + FLIGHT                      # the top landing
TOP_ARC = 9.5
AZ_C = AZ_TOP + TOP_ARC / 2                     # the catwalk from it to the platform
STR_T, STR_LO, STR_HI = 0.05, -0.12, 0.16       # the stringers: thickness, below and above the line of travel


def line_z(az):
    """The line of travel: from landing to landing, level across each."""
    for k, a in enumerate(LEGS):
        if az <= a + FLIGHT:
            return (k + min(max((az - a) / FLIGHT, 0.0), 1.0)) * Z_DECK / FLIGHTS
        if az <= a + FLIGHT + LANDING:
            break
    return min((k + 1), FLIGHTS) * Z_DECK / FLIGHTS


def path(parts, a0=None, a1=None, landing=1):
    """The line's nodes, *parts* to a flight, from bearing *a0* to *a1*."""
    a0, a1 = AZ0 if a0 is None else a0, AZ_TOP + TOP_ARC if a1 is None else a1
    out = []
    for k, a in enumerate(LEGS):
        out += [a + FLIGHT * i / parts for i in range(parts)]
        end = LANDING if k < FLIGHTS - 1 else TOP_ARC
        out += [a + FLIGHT + end * i / landing for i in range(landing)]
    out.append(AZ_TOP + TOP_ARC)
    out = [a0] + [a for a in out if a0 + 0.3 < a < a1 - 0.3] + [a1]
    return [(a, line_z(a)) for a in out]


PAD = [(0.0, 3.0), (1.2, 3.0), (1.2, 3.75), (0.55, 4.6), (0.0, 4.6)]     # the concrete it starts from
PAD_H = 0.10
PARTS = (8, 5, 4, 2)                            # nodes to a flight, a tier
RAIL_IN = AZ_TOP - 22.0                         # from here up the stair is railed on its inner side too


def flight_uv(i, d, r):
    x, y, _w, _h, p = L.R["stair"]
    return x + d * p, y + (r - R_IN) * p


def rails(level):
    """The stair's railing: a rail, a knee rail and posts on its outer side,
    and the inner side's where it rises past the eave."""
    rail, out, n = P("rail"), [], PARTS[level]
    out.append(helix(path(n), [(R_OUT, RAIL_H), (R_OUT - 0.06, RAIL_H), (R_OUT, RAIL_H - 0.06)], rail))
    out.append(helix(path(n), [(R_OUT - 0.07, 0.62), (R_OUT - 0.11, 0.62), (R_OUT - 0.07, 0.57)], rail))
    out.append(helix(path(n, RAIL_IN, AZ_TOP - 0.6), [(R_IN, RAIL_H), (R_IN + 0.06, RAIL_H), (R_IN, RAIL_H - 0.06)], rail))
    m = 5 if level < 2 else 2
    posts = [(leg + FLIGHT * i / m, R_OUT - 0.032) for leg in LEGS for i in range(m + 1)]
    posts += [(AZ0 + 0.5, R_OUT - 0.032), (AZ_TOP + TOP_ARC - 0.4, R_OUT - 0.032)]
    if level < 2:
        posts += [(RAIL_IN + 0.4 + i * 7.0, R_IN + 0.032) for i in range(4)]
    for az, r in posts:
        if az in LEGS[:1]:
            continue
        z = line_z(az)
        p, q = at(az, r, z + STR_HI + 0.04), at(az, r, z + RAIL_H - 0.085)
        d = Vector(polar(az, 1.0)) - Vector((CX, CY))
        out.append(K.bar(p, q, 0.05, 0.05, rail, up=(d.x, d.y, 0.0), sides=3) if level == 0 else K.thin(p, q, 0.055))
    return out


def stair(level):
    rail, out = P("rail"), []
    out.append(SB.prism(K.builder(), PAD, 0.0, PAD_H, P("conc"), P("conct"), P("conc")))
    n = PARTS[level]
    low = PAD_H + GAP
    if level > 1:                               # one ribbon, its treads painted
        r0, r1 = (R_IN, R_OUT) if level == 2 else (R_IN + 0.08, R_OUT + 0.06)
        out.append(helix(path(n), [(r0, STR_LO), (r1, STR_LO), (r1, STR_HI), (r0, STR_HI)],
                         [P("steeld"), rail, ("run", flight_uv), rail], low))
        return out + (rails(level) if level == 2 else [])
    for r, end in ((R_IN, AZ_TOP), (R_OUT - STR_T, None)):
        out.append(helix(path(n, a1=end, landing=2), [(r, STR_LO), (r + STR_T, STR_LO), (r + STR_T, STR_HI), (r, STR_HI)],
                         rail, low))
    a, b = R_IN + STR_T + 0.014, R_OUT - STR_T - (0.012, 0.026)[level]      # clear of the stringers' chords
    grate, dark = P("grate"), P("steeld")
    for k, leg in enumerate(LEGS):
        for i in range(RISERS - 1):
            z = (k * RISERS + i + 1) * RISE
            out.append(sector(leg + i * STEP, leg + (i + 1) * STEP, a, b, z - 0.04, z, rail, grate, dark))
        z = (k + 1) * Z_DECK / FLIGHTS
        end = LANDING if k < FLIGHTS - 1 else TOP_ARC
        out.append(sector(leg + FLIGHT + 0.02, leg + FLIGHT + end - 0.02, a if k < FLIGHTS - 1 else R_IN + GAP, b, z - 0.05, z,
                          rail, grate, dark))
    out += rails(level)
    e = skin(level)
    for k, leg in enumerate(LEGS):              # brackets from the vessel's wall
        end = LANDING if k < FLIGHTS - 1 else TOP_ARC
        for az in (leg + FLIGHT / 3, leg + FLIGHT * 2 / 3, leg + FLIGHT + 0.6, leg + FLIGHT + end - 0.6):
            z = line_z(az) + STR_LO - 0.09
            if z < 1.2:
                continue
            if z > L.Z_CLAD - 0.1:              # over the eave: a longer strut from under the flashing
                out.append(K.bar(at(az, e + 0.04, 9.40), at(az, R_OUT - 0.25, z + 0.01), 0.07, 0.07, P("steeld"), sides=3))
                continue
            out.append(K.bar(at(az, e, z), at(az, R_OUT - 0.02, z), 0.07, 0.10, P("steeld"), sides=3))
            out.append(K.bar(at(az, e + 0.04, z - 0.80), at(az, R_OUT - 0.25, z - 0.13), 0.06, 0.06, P("steeld"), sides=3))
    return out


# ========================================================= the platform on top
R_PLAT, HALF = 2.10, 0.475                      # its corners' distance; half the catwalk's width
_a = math.degrees(math.asin(HALF / R_PLAT))
RING = [polar(AZ_C + a, R_PLAT) for a in [-_a] + [_a + (360.0 - 2 * _a) * i / 7 for i in range(7)]]
AZ_GAS, R_GAS = 40.0, 5.85                      # the gas pipe's bearing, and how far out it comes down
Z_GAS = Z_DECK + 0.28


def platform(level):
    rail, out = P("rail"), []
    out.append(K.deck(RING, Z_DECK))
    a = R_PLAT * math.cos(math.radians(_a)) + GAP
    b = R_IN * math.cos(math.radians(TOP_ARC / 2)) - 0.004
    out.append(K.bar(at(AZ_C, a, Z_DECK - 0.06), at(AZ_C, b, Z_DECK - 0.06), 2 * HALF - 0.02, 0.12,
                     P("grate")))
    if level < 3:
        out += K.railing(RING, Z_DECK, min(level, 1), skip=0)
        c = R_PLAT + 0.03
        for h, t, s in ((RAIL_H - 0.03, 0.06, HALF - 0.07), (0.555, 0.045, HALF - 0.14)):
            out.append(K.bar(at(AZ_C, c, Z_DECK + h, s), at(AZ_C, R_OUT - 0.14, Z_DECK + h, s), t, t, rail, sides=3))
            out.append(K.bar(at(AZ_C, c, Z_DECK + h, -s), at(AZ_C, R_IN - 0.05, Z_DECK + h, -s), t, t, rail, sides=3))
    if level < 2:
        for r in (3.3, 4.5, 5.55):              # the catwalk's posts, and its legs on the roof
            for s in (-1, 1):
                d = Vector(polar(AZ_C, 1.0)) - Vector((CX, CY))
                p = [at(AZ_C, r, Z_DECK + z, s * (HALF - 0.05)) for z in (GAP, RAIL_H - 0.075)]
                out.append(K.bar(*p, 0.05, 0.05, rail, up=(d.x, d.y, 0.0), sides=3) if level == 0 else K.thin(*p, 0.055))
                if r < 5:
                    p = [at(AZ_C, r, z, s * (HALF - 0.08)) for z in (cone_z(r) + 0.02, Z_DECK - 0.12 - GAP)]
                    out.append(K.bar(*p, 0.08, 0.08, P("steeld"), up=(d.x, d.y, 0.0), sides=3))
        for i in range(1, 9):                   # the platform's
            x, y = RING[i % len(RING)]
            q = Vector((x - CX, y - CY)) * 0.93
            out.append(K.bar((CX + q.x, CY + q.y, cone_z(q.length) + 0.02), (CX + q.x, CY + q.y, Z_DECK - DECK_T - GAP),
                             0.08, 0.08, P("steeld"), up=(1, 0, 0), sides=3))
    return out


def machines(level):
    """The mixer's drive in the middle, and the gas dome beside it with its
    relief valve, the model's highest point."""
    n, z = (16, 10, 6, 4)[level], Z_DECK + GAP
    s, c = P("steel"), P("cab")
    out = []
    if level < 3:
        out.append(K.turned(CX, CY, [(0.40, z), (0.40, 11.30), (0.21, 11.36), (0.21, 11.95)], n, [s, s, s], s, s))
    else:
        out.append(K.thin((CX, CY, z), (CX, CY, 11.95), 0.50, "steel"))
    x, y = polar(AZ_GAS, 1.15)
    rings, skins = [(0.45, z), (0.45, 11.52), (0.10, 11.74), (0.09, 12.38), (0.17, 12.40), (0.17, 12.55)], [c] * 5
    if level == 3:
        rings, skins = [(0.45, z), (0.45, 11.52), (0.12, 11.74), (0.12, 12.55)], [c] * 3
    out.append(K.turned(x, y, [(true_r(r, n), q) for r, q in rings], n, skins, c, c))
    return out


# =================================================================== the pipes
def pipes(level):
    """The gas pipe from the dome over the eave, down and round to the house;
    two sheet-jacketed heating pipes from the house's roof into the vessel;
    two sludge pipes at its foot; the overflow's jacketed riser at the rear."""
    n = (12, 8, 5, 3)[level]
    k = 1.0 if level < 3 else 1.2
    e, near = skin(level), level < 3
    gas, jacket, out = P("rail"), P("cab"), []

    def pipe(pts, r, uv):
        out.append(K.pipe(pts, r * k, n, uv, smooth=near))
    a = 1.15 + true_r(0.45, (16, 10, 6, 4)[level]) + 0.01
    rear = (11.44, L.HY1 + GAP, 2.62)
    down = [at(AZ_GAS, R_GAS, Z_GAS), at(AZ_GAS, R_GAS, 2.62), at(15.0, 5.98, 2.62), at(-10.0, 5.98, 2.62), rear]
    r = 0.11
    if level < 2:                               # the flame trap in its line over the roof
        pipe([at(AZ_GAS, a, Z_GAS), at(AZ_GAS, 3.10, Z_GAS)], r, gas)
        pipe([at(AZ_GAS, 3.10 + GAP, Z_GAS), at(AZ_GAS, 3.65, Z_GAS)], 0.21, P("steel"))
        pipe([at(AZ_GAS, 3.65 + GAP, Z_GAS)] + down, r, gas)
    else:
        pipe([at(AZ_GAS, a, Z_GAS)] + down, r, gas)
    if near:
        q = 4.55
        out.append(K.bar(at(AZ_GAS, q, cone_z(q) + 0.02), at(AZ_GAS, q, Z_GAS - r * 1.03 - 0.01), 0.10, 0.10, P("steeld"),
                         up=(1, 0, 0), sides=3))
        out.append(K.bar(at(15.0, 5.98, 0.0), at(15.0, 5.98, 2.62 - r * 1.1 - 0.02), 0.12, 0.12, P("steeld"), up=(1, 0, 0),
                         sides=3))
    z = H + GAP if level == 3 else H - ROOF_D + GAP
    for az, r, top in ((-43.0, 0.17, 5.50), (-36.5, 0.17, 5.50)):
        pipe([at(az, 6.75, z), at(az, 6.75, top), at(az, e + 0.01, top)], r, jacket)
    x = L.HX0 - GAP
    for y, zz, xv, r in ((1.35, 0.95, 7.15, 0.15), (0.78, 1.45, 6.35, 0.12))[:2 if near else 1]:
        yv = CY - math.sqrt(e * e - (xv - r * 1.3 - CX) ** 2) - 0.01
        pipe([(x, y, zz), (xv, y, zz), (xv, yv, zz)], r, P("steel"))
        if near:
            out.append(K.box(xv - 0.08, xv + 0.08, y - 0.08, y + 0.08, 0.0, zz - r * 1.1 - 0.02, P("conc")))
    pipe([at(126.0, 5.86, 0.36 + GAP), at(126.0, 5.86, 9.30), at(126.0, e + 0.01, 9.30)], 0.20, jacket)
    out.append(sector(120.0, 132.0, 5.62, 6.30, 0.0, 0.36, P("conc"), P("conct"), P("conc"), step=12.0))
    x, y0 = CX, CY + e + 0.01                   # the manhole, flanged, on the rear plane
    if level < 2:
        out.append(K.pipe([(x, y0, 1.25), (x, YE - 0.08 - GAP, 1.25)], 0.40, n + 4, P("steel")))
        y0 = YE - 0.08
    out.append(K.pipe([(x, y0, 1.25), (x, YE, 1.25)], 0.50, n + 4 if near else 4, P("steel")))
    return out


# =================================================================== the house
ROOF_D = 0.15                                   # its roof, under the coping


def items(name):
    out = []
    for i, s, z in L.WALLS[name][3]:
        depth = {"entry": L.ENTRY_D, "win": L.WIN_D}.get(i, 0.0)
        out.append(Item(i, s, z, L.SIZES[i], depth, L.CASE, i in L.DOORS, L.FLOORS.get(i)))
    return out


ITEMS = {n: items(n) for n in L.WALLS}
PLAN = [w[0] for w in L.WALLS.values()]


def inset(d):
    """The house's plan drawn in by *d* metres."""
    fr = [Frame(a, b) for a, b in SB.edges(PLAN)]
    out = []
    for f, g in zip([fr[-1]] + fr[:-1], fr):
        k = d / (1.0 + f.n.dot(g.n))
        out.append((g.p0.x - (f.n.x + g.n.x) * k, g.p0.y - (f.n.y + g.n.y) * k))
    return out


def house(level):
    S, B = MB.Shell(), K.builder()
    for name, (p0, p1, off, _i) in L.WALLS.items():
        fr = Frame(p0, p1)
        if level == 3 and ITEMS[name]:
            S.rect(fr.P, 0.0, fr.L, 0.0, H, K.region(fr, "far_" + name, 0.0, 0.0))
            continue
        for i in ITEMS[name]:
            i.add(K, S, B, fr, level < 2)
        foot = [(0.0, 0.0)]
        for i in ITEMS[name]:
            if i.foot:
                a0, a1, _b0, b1 = i.hole
                foot += [(a0, 0.0), (a0, b1), (a1, b1), (a1, 0.0)]
        S.add(fr.P, foot + [(fr.L, 0.0), (fr.L, H), (0.0, H)],
              lambda co, fr=fr, off=off: ((fr.s_of(co) + off) * L.PPM, L.WALL_Y0 + co.z * L.PPM),
              [SB.rect_poly(i.hole) for i in ITEMS[name] if not i.foot])
    x, y, _w, _h, p = L.R["deck"]

    def felt(co):
        return x + (co[0] - L.HX0) * p, y + (co[1] - L.HY0) * p
    if level == 3:
        S.add(lambda a, b: (a, b, H), PLAN, felt)
    else:
        inner, z = inset(0.22), H - ROOF_D
        S.add(lambda a, b: (a, b, H), PLAN, P("edge"), [inner])
        for (a, b), (d, e) in SB.edges(inner):
            S.add(lambda t, zz, a=a, b=b, d=d, e=e: (a + (d - a) * t, b + (e - b) * t, zz),
                  [(0.0, z), (1.0, z), (1.0, H), (0.0, H)], P("reveal"))
        S.add(lambda a, b: (a, b, z), inner, felt)
    S.build(B)
    SB.close_solid(B, P("conc"), count=1)
    return B


LADDER = RS.WallLadder(RS.Eave(L.WALLS["rear"][0], L.WALLS["rear"][1], H, 0.0, H, 0.0), 1.0, lean=True)
KIT_MODES = ((1, True), (2, False), (None, False), (None, False))


def fittings(level):
    """The boiler's flue, and the lamps: over the door, and on the vessel's
    wall beside the stair's flights."""
    out, m, g = [], P("lamp"), P("edge")
    z = H - ROOF_D + GAP if level < 3 else H + GAP
    if level < 3:
        s = P("cab")
        d = P("dark")                           # open at the top round a dark flue
        out.append(K.turned(13.25, 2.95, [(0.15, z), (0.15, 4.72), (0.20, 4.74), (0.20, 4.90), (0.12, 4.90), (0.12, 3.90)],
                            (12, 8, 5)[level], [s, s, s, s, d], d, s))
    else:
        out.append(K.thin((13.25, 2.95, z), (13.25, 2.95, 4.90), 0.34, "cab"))
    x = L.HX0 + ITEMS["front"][0].s
    out.append(K.box(x - 0.24, x + 0.24, 0.0, L.HY0 - GAP, 2.42, 2.56, m, g, m))
    e = skin(level)
    for az, h in ((-132.0, 2.2), (LEGS[0] + FLIGHT + 4.0, 2.2), (LEGS[1] + FLIGHT + 4.0, 2.2)):
        z = line_z(az) + h
        out.append(sector(az - 1.6, az + 1.6, e + 0.002, e + 0.12, z, z + 0.14, m, g, m))
    return out


# ================================================================== assembly
def build_lod(level):
    groups = {"vessel": [vessel(level)], "stair": stair(level), "platform": platform(level), "machines": machines(level),
              "pipes": pipes(level), "house": [house(level)], "fittings": fittings(level)}
    kit = RS.solids([LADDER], level, PAINT, extents=level < 3, modes=KIT_MODES, forms=(("tetra", "tetra"),) * 4)
    if os.environ.get("TRIS"):
        print("TRIS", level, {k: sum(len(f.verts) - 2 for B in v for f in B.bm.faces) for k, v in groups.items()},
              "ladder", sum(len(f.verts) - 2 for M, _n in kit for f in M.bm.faces))
    return MB.assemble("%s_LOD%d" % (L.ASSET, level), [B for v in groups.values() for B in v], kit)


# ==================================================================== checks
def check_layout():
    """What has to agree before any geometry is worth looking at."""
    bad = []
    for name, its in ITEMS.items():
        for i in its:
            if i.hole[0] < 0.2 or i.hole[1] > L.length(name) - 0.2 or i.hole[3] > H - L.COPING - 0.1:
                bad.append("%s: %s leaves its wall" % (name, i.name))
            if i.floor:
                bad += DF.problems(i.floor, i.name, i.rect, i.depth)
        if {i.hole for i in its} != {L.hole(*q) for q in L.WALLS[name][3]}:
            bad.append("%s: the far picture and the mesh place the openings apart" % name)
        bad += ["%s: openings within 0.15 m" % name for a in its for b in its if a is not b and SB.overlap(a.hole, b.hole, 0.15)]
    if L.JOINT < max(true_r(L.R_VESSEL, n) for n in SIDES) + GAP:
        bad.append("the house meets the vessel")
    if min(line_z(a) for a in range(-75, -25)) + STR_LO - 1.0 < H + 0.3:
        bad.append("the stair is too low over the house")
    if abs(line_z(AZ_TOP) - Z_DECK) > 1e-6 or min(polar(a, R_OUT)[0] for a, _z in path(8)) < 0.0:
        bad.append("the stair misses the platform or leaves the plan")
    rear = [("the gas pipe", L.HX1 - 11.44 - 0.12, L.HX1 - 11.44 + 0.12)]
    return bad + RS.problems(LADDER, "the house's ladder", rear)


def build_all():
    """Build every tier; the tier bookkeeping is asset_build's."""
    return BUILD.build_all(check_layout, build_lod)


# ===================================================================== facts
def footprint():
    """The vessel's outline and the house's as one: they stand a joint apart."""
    (a, b), (c, d) = L.CUT
    lo, hi = (math.degrees(math.atan2(y - CY, x - CX)) for x, y in ((c, d), (a, b)))
    round_ = [hi + 0.5 + i * (360.0 - (hi - lo) - 1.0) / 36 for i in range(37)]
    return [polar(az, L.R_VESSEL) for az in round_] + [L.CUT[1]] + PLAN[:3] + [L.CUT[0]]


def facts():
    """The facts sidecar's per-asset half, in the build frame. The house has
    the one floor; the vessel has none."""
    i = ITEMS["front"][0]
    q = inset(0.20)
    area = abs(sum(a * d - b * c for (a, b), (c, d) in SB.edges(q))) / 2
    return {
        "hero": False, "dwellings": 0, "footprint": footprint(), "storeys": [(0.0, area)],
        "doors": [model_facts.wall_door("entrance", "entrance", *L.WALLS["front"][:2], i.s, 0.0, *i.size, True)],
        "passages": [],
    }


if __name__ == "__main__":
    BUILD.main(build_all, facts)
