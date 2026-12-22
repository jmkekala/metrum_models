# SPDX-License-Identifier: GPL-3.0-or-later

"""Deterministic rebuild of puhdistamon_prosessihalli, all four LOD tiers.

    blender --background source.blend --python build.py

builds, exports, renders preview.png and variants.png, and writes the facts
sidecar; `-- facts` and `-- variants` after it do one thing alone. Bake the
textures first (python3 facade_atlas.py export): the UVs index into the
atlas, and the renders read it.

The process hall of a small town's wastewater plant, built in the 2020s: a
flat-roofed hall in light profiled sheet, a taller part over the sludge
containers at its left end, and round its right end the plant that the smell
and the sludge need: two odour cylinders, fed by a duct that runs the length
of the roof, a stack that takes their air away, and a sludge silo on legs in
a court cut from the rear corner. Build frame: x along the street front from
its left end, y back from the front plane, z up (facade_atlas.py); asset_build
moves the pivot to the plan's centre.

Construction. The house is one closed shell; everything else is a closed
solid of its own, GAP apart from it (mill_build). The tall part's left wall,
the two canopies and the plant's concrete pad set the four sides of the plan
on every tier.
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
import door_floor as DF  # noqa: E402
import mill_build as MB  # noqa: E402
import model_facts  # noqa: E402
import roof_safety as RS  # noqa: E402
import shell_build as SB  # noqa: E402
from mill_build import GAP, Item, true_r  # noqa: E402
from shell_build import Frame  # noqa: E402

asset_build.check_toolchain()
BUILD = asset_build.Asset(L.ASSET, HERE, L.VARIANTS, L.DEFAULT_VARIANT, tint=L.LIT_FACTOR)
K = MB.Kit(L.ATLAS, L.R, L.PATCHES)
P = K.P
PAINT = RS.Paint(L.ATLAS, patch=L.PATCHES["rail"])

XE, YE = 26.0, 13.98                            # the plan's far sides
XT, XH, XN, YT0, YT1, YH0, YH1, YN = L.XT, L.XH, L.XN, L.YT0, L.YT1, L.YH0, L.YH1, L.YN
H, HT = L.H_HALL, L.H_TALL
RIM = 0.25                                      # the parapets' thickness
ZR, ZT = H - L.COPING, HT - L.COPING            # the two roofs
WALLS = {n: Frame(*w[:2]) for n, w in L.WALLS.items()}
STEP = Frame((XT, YT0), (XT, YT1))              # the tall part's wall over the hall's roof


def item(name, s, z):
    return Item(name, s, z, L.SIZES[name], L.DEPTH[name], L.CASES.get(name, L.CASE), name in L.DOORS, L.FLOORS.get(name))


ITEMS = {n: [item(*i) for i in w[3]] for n, w in L.WALLS.items()}


class Pair:
    """Two louvres side by side as one, for the farthest tier: the picture's
    middle post falls on the wall between them."""

    def __init__(self, a, b):
        self.foot, self.name = False, a.name
        self.hole = (a.hole[0], b.hole[1], *a.hole[2:])

    def add(self, k, S, B, fr, _cut):
        x, y, w, h, _p = L.R[self.name]
        a0, a1, b0, b1 = self.hole
        S.rect(fr.P, *self.hole, lambda co: (x + (fr.s_of(co) - a0) / (a1 - a0) * w, y + (co[2] - b0) / (b1 - b0) * h))


def paired(items):
    out = []
    for i in items:
        if out and i.name == out[-1].name == "vent" and isinstance(out[-1], Item):
            out[-1] = Pair(out[-1], i)
        else:
            out.append(i)
    return out


def cut(level, i):
    """Whether opening *i* stands back from its wall: all on the close tiers,
    the two gates, whose shadows still tell, on LOD2."""
    return level < 2 or level == 2 and i.name in ("vdoor", "cdoor")


# =================================================================== the house
def on(fr, f):
    """A mapping of the atlas over (s, z) as one over points on wall *fr*."""
    return lambda co: f(fr.s_of(co), co[2])


def course(S, fr, z0, z1, uv, items):
    """Wall *fr* between two lines, split at the doors that fill it, round
    those that end in it, with the other openings as holes."""
    s, line, doors = 0.0, [], sorted((i for i in items if i.foot and i.hole[3] > z0 + 1e-6), key=lambda i: i.s)
    holes = [SB.rect_poly(i.hole) for i in items if not i.foot and z0 < i.hole[2] and i.hole[3] < z1]
    runs = []
    for i in doors:
        a0, a1, _b0, b1 = i.hole
        if b1 > z1 - 1e-6:
            runs.append((s, a0, line))
            s, line = a1, []
        else:
            line = line + [(a0, z0), (a0, b1), (a1, b1), (a1, z0)]
    runs.append((s, fr.L, line))
    for a, b, notch in runs:
        inside = [h for h in holes if a < h[0][0] < b]
        S.add(fr.P, [(a, z0)] + notch + [(b, z0), (b, z1), (a, z1)], on(fr, uv), inside)


def roof_rim(S, outer, inner, z, zr, closed=True):
    """A parapet's top at *z* and its inner faces down to the roof at *zr*:
    round the whole roof, or along an open line of it."""
    if closed:
        S.add(lambda x, y: (x, y, z), outer, P("edge"), [inner])
    else:
        S.add(lambda x, y: (x, y, z), outer + inner[::-1], P("edge"))
    for a, b in SB.edges(inner) if closed else list(zip(inner, inner[1:])):
        S.add(lambda t, q, a=a, b=b: (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, q),
              [(0.0, zr), (1.0, zr), (1.0, z), (0.0, z)], P("reveal"))


HALL = [(XT, YH0), (XH, YH0), (XH, YN), (XN, YN), (XN, YH1), (XT, YH1)]
_i = RIM
HALL_IN = [(XT, YH0 + _i), (XH - _i, YH0 + _i), (XH - _i, YN - _i), (XN - _i, YN - _i), (XN - _i, YH1 - _i), (XT, YH1 - _i)]


def house(level):
    """The hall and the tall part as one solid, no wall between them inside."""
    S, B = MB.Shell(), K.builder()
    line, top = L.Z_LINE, HT - L.COPING
    for name, fr in WALLS.items():
        off, items = L.WALLS[name][2], ITEMS[name] if level < 3 else paired(ITEMS[name])
        if name.startswith("tall"):
            course(S, fr, 0.0, L.FOOT, L.hall_uv(off), [i for i in items if i.foot])
            course(S, fr, L.FOOT, line, L.tall_uv(off, L.FOOT), items)
            course(S, fr, line, top, L.tall_uv(off, line), items)
            S.rect(fr.P, 0.0, fr.L, top, HT, P("edge"))
        else:
            course(S, fr, 0.0, ZR, L.hall_uv(off), items)
            S.rect(fr.P, 0.0, fr.L, ZR, H, P("edge"))
        for i in items:
            i.add(K, S, B, fr, cut(level, i))
    a, b, n = YH0 - YT0, YH1 - YT0, YT1 - YT0       # the step: two strips beside the hall, the rest over its roof
    for s0, s1 in ((0.0, a), (b, n)):
        S.rect(STEP.P, s0, s1, 0.0, L.FOOT, on(STEP, L.hall_uv(2.0)))
        S.rect(STEP.P, s0, s1, L.FOOT, line, on(STEP, L.tall_uv(2.0, L.FOOT)))
    S.add(STEP.P, [(0.0, line), (a, line), (a, H), (a + RIM, H), (a + RIM, ZR), (b - RIM, ZR), (b - RIM, H), (b, H),
                   (b, line), (n, line), (n, top), (0.0, top)], on(STEP, L.tall_uv(2.0, line)))
    S.rect(STEP.P, 0.0, n, top, HT, P("edge"))
    roof_rim(S, HALL, HALL_IN, H, ZR, closed=False)
    S.add(lambda x, y: (x, y, ZR), HALL_IN, lambda co: (co[0] * L.FELT_U, L.FELT_Y0 + (co[1] - YH0) * L.FELT_P))
    ring = SB.rect_poly((0.0, XT, YT0, YT1))
    inner = SB.rect_poly((RIM, XT - RIM, YT0 + RIM, YT1 - RIM))
    roof_rim(S, ring, inner, HT, ZT)
    S.add(lambda x, y: (x, y, ZT), inner,
          lambda co: (co[0] * L.FELT_U + 380.0, L.FELT_Y0 + (co[1] - YT0 - RIM) * L.FELT_P))
    S.build(B)
    SB.close_solid(B, P("conc"), count=1)
    B.bm.normal_update()
    return B


# ================================================================ on the walls
CANOPIES = ((1.0, 6.0, YT0, 4.86, 5.06), (XT + 0.5, XT + 2.7, YH0, 2.62, 2.80))     # x, x, their wall, z, z


def fronts(level):
    """The gates' and the entrance's canopies, the lamps and the bollards."""
    out = [K.box(a, b, 0.0, y - GAP, z0, z1, P("edge"), P("edge"), P("soffit")) for a, b, y, z0, z1 in CANOPIES]
    if level == 3:
        return out
    m, g = P("lamp"), P("edge")
    for a, b, y, z0, _z1 in CANOPIES if level < 2 else ():      # under a canopy, seen by its glow
        for x in ((a + 0.9, b - 0.9) if b - a > 3 else ((a + b) / 2,)):
            out.append(K.box(x - 0.30, x + 0.30, y * 0.35, y * 0.35 + 0.16, z0 - 0.07, z0 - GAP, m, g, m))
    vdoor, back = ITEMS["front"][-1], ITEMS["rear"][-1]

    def lamp(fr, s, z):
        """A wall lamp, its box square to the wall."""
        ring = [(s - 0.26, z), (s + 0.26, z), (s + 0.26, z + 0.14), (s - 0.26, z + 0.14)]
        out.append(K.extrude(ring, lambda p, q, a: fr.P(p, q, a), GAP, 0.16, [m, g, g, g], g, m))
    lamp(WALLS["front"], vdoor.s, 4.42)
    lamp(WALLS["rear"], back.s, 2.42)
    lamp(WALLS["right"], 6.2, 3.4)
    lamp(WALLS["court_side"], 2.6, 3.4)
    n = (10, 6, 3)[level]
    for x, y in POSTS:
        out.append(K.turned(x, y, [(true_r(0.09, n), 0.0), (true_r(0.09, n), 0.95)], n, [P("safe")], P("safe"), P("conc"),
                            smooth=level < 2))
    return out


_c, _v = 3.5, XT + 14.0
POSTS = [(_c - 2.45, 0.55), (_c + 2.45, 0.55), (_v - 2.2, 0.80), (_v + 2.2, 0.80), (24.20, 1.55), (25.55, 1.55)]


# ================================================================= on the roof
PLANT = (9.6, 15.6, 5.2, 9.2, 2.0)              # the plant box: x, x, y, y, height
COWLS = [(9.4, 11.95, ZR), (12.4, 11.95, ZR), (15.4, 11.95, ZR), (2.2, 9.6, ZT), (4.8, 9.6, ZT)]
FAN, STACK = (21.75, 22.75, 5.45, 6.45), (20.75, 5.95)  # the exhaust fan's box and the stack
Z_DUCT, R_DUCT, Z_STACK = 7.05, 0.25, H + 4.0
DUCT_Y, SLUDGE_Y = 3.2, 10.3


def plant(level):
    """The dark box: louvres all round, a flat cap standing out; without the
    cap and the louvres' posts on the farthest tier."""
    x0, x1, y0, y1, h = PLANT
    z0, z1 = ZR + GAP, ZR + h - (0.12 if level < 3 else 0.0)
    u, v, w, _h, p = L.R["plant"]
    S = MB.Shell()
    for a, b in SB.edges(SB.rect_poly((x0, x1, y0, y1))):
        fr = Frame(a, b)
        m = 2.0 if level < 3 else fr.L
        for i in range(int(round(fr.L / m))):
            S.rect(fr.P, m * i, m * i + m, z0, z1,
                   lambda co, fr=fr, i=i, m=m: (u + (fr.s_of(co) / m - i) * w, v + (co[2] - ZR) * p))
    for z, fn in ((z0, "conc"), (z1, "clad")):
        S.rect(lambda x, y, z=z: (x, y, z), x0, x1, y0, y1, P(fn))
    out = [S.build(K.builder())]
    if level < 3:
        e = 0.10
        out.append(K.box(x0 - e, x1 + e, y0 - e, y1 + e, z1 + GAP, ZR + h, P("edge"), P("clad"), P("soffit")))
    return out


def cowl(x, y, zr, level):
    """A roof fan's cowl; on the farthest tier its cap alone, a low pyramid."""
    if level == 3:
        B, z = K.builder(), zr + 0.45
        base = [(*q, z) for q in SB.circle(x, y, 0.60, 4)]
        for p, q in SB.edges(base):
            B.face([p, q, (x, y, z + 0.32)], P("cab"))
        B.face(base[::-1], P("soffit"))
        return B
    n = (12, 8, 6)[level]
    r, c = true_r(0.28, n), true_r(0.46, n)
    z = zr + GAP
    if level == 2:
        return K.turned(x, y, [(r, z), (r, z + 0.55), (c, z + 0.55), (0.6 * c, z + 0.82)], n,
                        [P("steeld"), P("soffit"), P("cab")], P("cab"), P("conc"), smooth=False)
    return K.turned(x, y, [(r, z), (r, z + 0.55), (c, z + 0.55), (c, z + 0.72), (0.4 * c, z + 0.84)], n,
                    [P("steeld"), P("soffit"), P("cab"), P("cab")], P("cab"), P("conc"), smooth=False)


def flat(r, n):
    """How far down a pipe of *n* sides reaches."""
    return r if n % 4 else r * math.cos(math.pi / n)


def ducts(level):
    """The foul air's way: along the roof from the sludge room, over the
    parapet into the first cylinder, across at the foot, out of the second,
    back to a fan and up the stack."""
    n = (12, 8, 6, 4)[level]
    near = level < 2
    r, out, skin = true_r(R_DUCT, n), [], ("wrap", L.duct_uv, P("duct"))
    z, top = Z_DUCT, SCRUB_TOP + GAP

    def pipe(pts):
        out.append(K.pipe(pts, r, n, skin, smooth=near))
    x, ya, yb = SCRUB_X, *SCRUB_YS
    a = XT + GAP
    if near:                                    # a collar where it leaves the tall part's wall
        out.append(K.pipe([(a, ya, z), (a + 0.08, ya, z)], r + 0.09, n, P("steeld"), smooth=False))
        a += 0.08 + GAP
    pipe([(a, ya, z), (x, ya, z), (x, ya, top)])
    e = skirt(level)
    if near:
        pipe([(x, ya + e + 0.006, 0.75), (x, yb - e - 0.006, 0.75)])
    x0, x1, y0, y1 = FAN
    m = (16, 10, 8, 4)[level]
    rs, sx, sy = true_r(0.35, m), *STACK
    pipe([(x, yb, top), (x, yb, z), (x1 + GAP, yb, z)])
    wrap = ("wrap", lambda t, q: L.duct_uv(t, q))
    foot = ZR + GAP
    rings = [(rs, foot), (rs, Z_STACK), (rs - 0.05, Z_STACK), (rs - 0.05, Z_STACK - 1.0)]
    out.append(K.turned(sx, sy, rings, m, [wrap, P("duct"), P("dark")], P("dark"), P("conc"), smooth=level < 3))
    c, (u, v, w, h, _p) = P("clad"), L.R["plant"]   # the fan on its frame, its outlet into the stack
    x0 = x0 if level < 3 else sx + rs + 0.01
    za, zb = ZR + (0.25 if level < 3 else GAP), ZR + 1.45

    def grille(co):
        return u + (co[0] - x0) / (x1 - x0) * w, v + (co[2] - za) / (zb - za) * h
    out.append(K.box(x0, x1, y0, y1, za, zb, [grille, c, grille, c], c, P("steeld")))
    if level < 3:
        pipe([(x0 - GAP, yb, z), (sx + rs + 0.004, yb, z)])
        for y in (y0 + 0.12, y1 - 0.12):
            out.append(K.box(x0 + 0.05, x1 - 0.05, y - 0.06, y + 0.06, ZR + GAP, ZR + 0.25 - GAP, P("steeld")))
        bed = z - flat(r, n) - 0.006
        for q in (9.0, 12.0, 15.0, 18.0, 21.0) if near else (9.0, 15.0, 21.0):   # the duct's trestles
            if level == 0:
                out.append(K.box(q - 0.05, q + 0.05, ya - 0.34, ya + 0.34, bed - 0.08, bed, P("steeld")))
                for s in (-0.28, 0.28):
                    out.append(K.bar((q, ya + s, ZR + GAP), (q, ya + s, bed - 0.08 - GAP), 0.07, 0.07, P("steeld"),
                                     up=(1, 0, 0), sides=3))
            else:
                out.append(K.box(q - 0.05, q + 0.05, ya - 0.28, ya + 0.28, ZR + GAP, bed, P("steeld")))
        if near:                                # a guy clamp half way up the stack, and its three stays
            zc = ZR + 2.6
            for a in (45.0, 165.0, 285.0):
                u = (math.cos(math.radians(a)), math.sin(math.radians(a)))
                out.append(K.bar((sx + u[0] * (rs + 0.03), sy + u[1] * (rs + 0.03), zc),
                                 (sx + u[0] * 1.7, sy + u[1] * 1.7, ZR + 0.03), 0.035, 0.035, P("steeld"), sides=3))
    return out


def sludge(level):
    """The jacketed sludge pipe: from the tall part along the roof and across
    the court to the top of the silo."""
    n = (10, 8, 4, 3)[level]
    r, y, z, up = true_r(0.15, n), SLUDGE_Y, ZR + 0.65, 8.45
    x1, x2 = XN - 0.7, SILO[0] - 0.55
    path = [(XT + GAP, y, z), (x1, y, z), (x1, y, up), (x2, y, up), (x2, y, silo_z(0.36, level) + 0.01)]
    out = [K.pipe(path[:5 if level < 3 else 4], r, n, P("cab"), smooth=level < 2)]
    if level < 2:
        for q in (8.6, 11.6, 14.6, 17.6):
            out.append(K.box(q - 0.05, q + 0.05, y - 0.16, y + 0.16, ZR + GAP, z - flat(r, n) - 0.006, P("steeld")))
    return out


# =================================================== the plant at the right end
PAD_H = 0.12
SCRUB_X, SCRUB_YS, SCRUB_R, SCRUB_TOP = 24.80, (DUCT_Y, 5.95), 1.10, 3.50
SCRUB_SIDES, SILO_SIDES = (24, 16, 10, 5), (24, 16, 12, 8)
SILO = (24.35, 10.30, 1.50)                     # its axis and radius
Z_HOP, Z_SHELL = L.SILO_Z[0], L.SILO_Z[1]
PEAK = 0.40                                     # its roof's rise


def skirt(level):
    """How far an odour cylinder's flat side stands from its axis."""
    n = SCRUB_SIDES[level]
    return true_r(SCRUB_R, n) * math.cos(math.pi / n)


def shell(name, z0):
    """A round shell's skin from the picture lying on its side."""
    x, y, _w, h, p = L.R[name]
    return ("wrap", lambda t, z: (x + (z - z0) * p, y + L.there_and_back(t) * h))


def spindle(x, y, r, n, zs, skins):
    """The far silo: a shell of *n* sides between two points. *zs* are its
    foot, the shell's ends and its peak, *skins* the hopper's, the shell's
    and the roof's."""
    B, (low, wrap, high) = K.builder(), skins
    ring = SB.circle(x, y, r, n)
    for k, ((a, b), (c, d)) in enumerate(SB.edges(ring)):
        p, q, s, t = (a, b, zs[1]), (c, d, zs[1]), (c, d, zs[2]), (a, b, zs[2])
        B.face([q, p, (x, y, zs[0])], low)
        B.face([p, q, s, t], [wrap[1](u, co[2]) for u, co in ((k / n, p), ((k + 1) / n, q), ((k + 1) / n, s), (k / n, t))],
               True)
        B.face([t, s, (x, y, zs[3])], high)
    return K._round(B)


def silo_z(r, level):
    """The silo's roof *r* from its axis, at the most."""
    return Z_SHELL + PEAK * min(1.0, (true_r(SILO[2], SILO_SIDES[level]) - r) / (SILO[2] - 0.35))


def yard(level):
    """The concrete pad, the two odour cylinders and the silo on its legs."""
    out, g = [], P("rail")
    ring = [(XH + GAP, 1.90), (XE, 1.90), (XE, YE), (XN + GAP, YE), (XN + GAP, YN + GAP), (XH + GAP, YN + GAP)]
    out.append(K.extrude(ring, lambda p, q, a: (p, q, a), 0.0, PAD_H, P("conc"), P("conc"), P("conct")))
    n = SCRUB_SIDES[level]
    r, z0, z1 = true_r(SCRUB_R, n), PAD_H + GAP, L.SCRUB_Z[1]
    s = P("scrub")
    for y in SCRUB_YS:
        rings = [(r, z0), (r, z1), (0.40, SCRUB_TOP)]
        out.append(K.turned(SCRUB_X, y, rings[:3 if level < 3 else 2], n, [shell("scrub", PAD_H), s], s, P("conc")))
    x, y, big = SILO
    n = SILO_SIDES[level]
    r, d = true_r(big, n), P("silod")
    rings = [(0.30, 1.75), (0.30, 2.05), (r, Z_HOP), (r, Z_SHELL), (0.35, Z_SHELL + PEAK)]
    skins = [P("steel"), d, shell("silo", Z_HOP), P("silo")]
    out.append(K.turned(x, y, rings, n, skins, P("silo"), d) if level < 3 else
               spindle(x, y, r, n, (2.0, Z_HOP, Z_SHELL, Z_SHELL + PEAK), (d, skins[2], P("silo"))))
    q = 1.24 if level < 3 else 1.16             # the legs stand outside the shell on its diagonals
    legs = [(x + a * q, y + b * q) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    w = 0.09
    for a, b in legs:
        if level < 3:
            out.append(K.box(a - w, a + w, b - w, b + w, z0, Z_HOP + 0.9, g, g, P("conc")))
        else:
            out.append(K.thin((a, b, z0), (a, b, Z_HOP - 0.25), 0.24))
    if level < 3:
        for (a, b), (c, e) in SB.edges(legs):   # a tie and a brace a side
            u, v = (c - a) / (2 * q), (e - b) / (2 * q)
            k, h = w + GAP, 2.55
            out.append(K.bar((a + u * k, b + v * k, h), (c - u * k, e - v * k, h), 0.08, 0.12, g, sides=4 if level == 0 else 3))
            if level < 2:
                out.append(K.bar((a + u * (k + 0.03), b + v * (k + 0.03), PAD_H + 0.25),
                                 (c - u * (k + 0.03), e - v * (k + 0.03), h - 0.16), 0.05, 0.05, g, sides=3))
        deck = MB.octagon(x, y, big - 0.12)
        out += [B for B in K.railing(deck, Z_SHELL + 0.05, level, middles=False)]
        m = (12, 8, 6)[level]                   # its filter
        f = true_r(0.34, m)
        out.append(K.turned(x, y, [(f, Z_SHELL + PEAK + GAP), (f, 8.75)], m, [P("cab")], P("cab"), P("conc"),
                            smooth=level < 2))
    if level < 2:                               # the discharge screw's drive, and a control cabinet by the wall
        out.append(K.pipe([(x - 0.62, y, 1.45), (x + 0.75, y, 1.45)], 0.20, (10, 8)[level], P("steel")))
        out.append(K.box(x - 1.0, x - 0.62 - GAP, y - 0.16, y + 0.16, 1.27, 1.62, P("steeld")))
        for a in (x - 0.45, x + 0.6):
            out.append(K.box(a - 0.05, a + 0.05, y - 0.15, y + 0.15, z0, 1.45 - 0.206, P("steeld")))
        out.append(K.box(XN + 0.03, XN + 0.33, 9.2, 10.1, z0, 1.75, P("cab")))
    return out


# ================================================================= the ladders
LADDER = RS.WallLadder(RS.Eave((XN, YH1), (XT, YH1), H, 0.0, H, 0.0), 1.9, lean=True)
UPPER = RS.WallLadder(RS.Eave((XT, YT0), (XT, YT1), HT, 0.0, HT, 0.0), 11.3, foot=ZR + GAP, brackets=[0.7, 1.9], lean=True)
_y = SILO[1] + true_r(SILO[2], 24) + 0.01
SILO_L = RS.WallLadder(RS.Eave((SILO[0] + 1.5, _y), (SILO[0] - 1.5, _y), Z_SHELL, 0.0, Z_SHELL, 0.0), 1.5,
                       foot=PAD_H + GAP, brackets=[4.1, 5.6, 7.1], lean=True)
CAGE = RS.Cage(SILO_L, modes=(1, 2, None, None))
KIT_MODES = ((1, True), (2, True), (4, False), (None, False))


# ================================================================== assembly
def build_lod(level):
    groups = {"house": [house(level)], "fronts": fronts(level), "plant": plant(level),
              "cowls": [cowl(*q, level) for q in COWLS], "ducts": ducts(level), "sludge": sludge(level), "yard": yard(level)}
    kit = RS.solids([LADDER, UPPER, SILO_L, CAGE], level, PAINT, modes=KIT_MODES)
    if os.environ.get("TRIS"):
        print("TRIS", level, {k: sum(len(f.verts) - 2 for B in v for f in B.bm.faces) for k, v in groups.items()},
              "ladders", sum(len(f.verts) - 2 for M, _n in kit for f in M.bm.faces))
    return MB.assemble("%s_LOD%d" % (L.ASSET, level), [B for v in groups.values() for B in v], kit)


# ==================================================================== checks
def check_layout():
    """What has to agree before any geometry is worth looking at."""
    bad = []
    for name, items in ITEMS.items():
        lines = [0.0, L.FOOT, L.Z_LINE, ZT] if name.startswith("tall") else [0.0, ZR]
        for k, o in enumerate(items):
            if o.floor:
                bad += DF.problems(o.floor, o.name, o.rect, o.depth)
            if o.hole[0] < 0.2 or o.hole[1] > L.length(name) - 0.2:
                bad.append("%s: %s leaves its wall" % (name, o.name))
            if not o.foot and not any(a + 0.1 < o.hole[2] and o.hole[3] < b - 0.1 for a, b in zip(lines, lines[1:])):
                bad.append("%s: %s at %.1f crosses a line" % (name, o.name, o.s))
            bad += ["%s: %s and %s are within 0.15 m" % (name, o.name, q.name)
                    for q in items[k + 1:] if SB.overlap(o.hole, q.hole, 0.15)]
    bad += RS.problems(LADDER, "the ladder", [(i.name, *i.hole[:2]) for i in ITEMS["rear"]])
    bad += RS.problems(UPPER, "the upper ladder", [("sludge pipe", SLUDGE_Y - YT0 - 0.2, SLUDGE_Y - YT0 + 0.2)])
    if abs(WALLS["front"].p0.x + ITEMS["front"][-1].s - (XE / 2 + 8.0)) > 1e-6:
        bad.append("the van door is not 8 m from the pivot")
    x, y, r = SILO
    if x + true_r(r, 8) > XE or y - r < YN + 0.3 or SCRUB_X + true_r(SCRUB_R, 5) > XE or SCRUB_X - SCRUB_R < XH + 0.1:
        bad.append("the silo or the cylinders leave the pad")
    if y + max(o for _a, o in CAGE.hoop_path()) + r > YE - 0.1:
        bad.append("the silo's cage leaves the plan")
    return bad


def build_all():
    """Build every tier; the tier bookkeeping is asset_build's."""
    return BUILD.build_all(check_layout, build_lod)


# ===================================================================== facts
def facts():
    """The facts sidecar's per-asset half, in the build frame: the ground
    floor through the house, the sludge room's floor over the containers."""
    def door_(door_id, kind, wall, name, main=False):
        i = next(i for i in ITEMS[wall] if i.name == name)
        return model_facts.wall_door(door_id, kind, *L.WALLS[wall][:2], i.s, 0.0, *i.size, main)
    t = 0.25
    tall = (XT - 2 * t) * (YT1 - YT0 - 2 * t)
    hall = (XH - XT - t) * (YH1 - YH0 - 2 * t) - (XH - XN) * (YH1 - YN)
    return {
        "hero": False, "dwellings": 0,
        "footprint": [(0.0, YT0), (XT, YT0)] + HALL + [(XT, YT1), (0.0, YT1)],
        "storeys": [(0.0, tall + hall), (L.UPPER, tall)],
        "doors": [door_("entrance", "entrance", "front", "entry", True), door_("loading", "vehicle", "front", "vdoor"),
                  door_("container", "vehicle", "tall_front", "cdoor"), door_("service_rear", "service", "rear", "exit")],
        "passages": [],
    }


if __name__ == "__main__":
    BUILD.main(build_all, facts)
