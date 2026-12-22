# SPDX-License-Identifier: GPL-3.0-or-later

"""Deterministic rebuild of sellukeittamo_torni, all four LOD tiers.

    blender --background source.blend --python build.py

builds, exports, renders preview.png and variants.png, and writes the facts
sidecar; `-- facts` and `-- variants` after it do one thing alone. Bake the
textures first (python3 facade_atlas.py export): the UVs index into the
atlas, and the renders read it.

A pulp mill's cooking plant: the digester in the open on its concrete ring,
narrowing upward and ringed by galleries; beside it the chip lift's shaft
with the feeder house on top; the washing building in an L round its foot;
two steel towers on a plinth at the right front corner. Build frame: x along
the front from its left end, y back from the front plane, z up
(facade_atlas.py); asset_build moves the pivot to the plan's centre.

Construction. Disjoint closed solids in one mesh, GAP apart (mill_build). The
culvert's mouth, the towers' plinth and the washing building's rear wall set
the four sides of the plan on every tier.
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
from mill_build import GAP, Item  # noqa: E402
from shell_build import Frame  # noqa: E402

asset_build.check_toolchain()
BUILD = asset_build.Asset(L.ASSET, HERE, L.VARIANTS, L.DEFAULT_VARIANT, tint=L.LIT_FACTOR)
K = MB.Kit(L.ATLAS, L.R, L.PATCHES)
P = K.P
PAINT = RS.Paint(L.ATLAS, strip=L.PIPE_STRIP)

XE, YE = 20.5, 17.2                             # the plan's far sides
X0, X1, X2, Y0, Y1, Y2, H = L.X0, L.X1, L.X2, L.Y0, L.Y1, L.Y2, L.H


def cut(level):
    """Openings are recessed on the close tiers and painted flush after."""
    return level < 2


# ================================================================ the digester
CX, CY = 10.5, 8.3
R_RING, Z_RING = 2.95, 5.0                      # the concrete ring under it
R_LOW, R_TOP = 2.6, 2.2
TAPER = (20.6, 22.6)                            # where it narrows
Z_TOP = 38.0
GALLERY = ((11.0, 3.7), (17.0, 3.7), (23.0, 3.7), (29.0, 3.4), (35.0, 3.4))    # deck, half its width
DECK_T, RAIL_H = 0.20, 1.10
SIDES = (24, 12, 8, 8)                         # the vessels' sides a tier


def true_r(r, n):
    """The corner radius of *n* sides whose outline is on average as wide as
    the round one's, so that the vessel keeps its width at a tier switch."""
    return r * (math.pi / n) / math.sin(math.pi / n)


def vessel_r(z):
    a, b = TAPER
    return R_LOW + (R_TOP - R_LOW) * min(max((z - a) / (b - a), 0.0), 1.0)


def clad(z0):
    """The cladding from *z0* up, once round."""
    return ("wrap", lambda t, z: (t * L.ATLAS, L.CLAD_Y0 + (z - z0) * L.CLAD_P))


CONCRETE = ("wrap", lambda t, z: (t * L.ATLAS, L.WALL_Y0 + z * L.WALL_P))


def digester(level):
    n = SIDES[level]
    if level == 3:                              # one solid with a disc for each gallery
        rings, skins = [(R_LOW, 0.0), (R_LOW, Z_RING)], [CONCRETE]
        z0 = Z_RING
        for z, a in GALLERY:
            if z0 < TAPER[0] < z:
                rings, skins = rings + [(R_LOW, TAPER[0])], skins + [clad(z0)]
            r = vessel_r(z)
            rings += [(r, z - 0.42), (a / math.cos(math.pi / 8) * math.sin(math.pi / 8) * 8 / math.pi, z), (r, z)]
            skins += [clad(z0), under(z, r, a), P("grate")]
            z0 = z
        rings += [(R_TOP, 37.1), (0.9, Z_TOP + 0.6)]
        skins += [clad(z0), P("clad")]
    else:
        rings = [(R_RING, 0.0), (R_RING, Z_RING), (R_LOW, Z_RING), (R_LOW, 11.0), (R_LOW, 17.0),
                 (R_LOW, TAPER[0]), (R_TOP, TAPER[1]), (R_TOP, 23.0), (R_TOP, 29.0), (R_TOP, 35.0),
                 (R_TOP, 37.0), (1.75, 37.65), (0.9, Z_TOP)]
        skins = [CONCRETE, P("conct"), clad(5.0), clad(11.0)] + [clad(17.0)] * 3 + \
            [clad(23.0), clad(29.0), clad(35.0), P("clad"), P("clad")]
        if level == 2:
            del rings[11], skins[11], rings[7], skins[6]    # the dome's shoulder, the short band under a deck
            skins[6] = ("wrap", lambda t, z: clad(TAPER[1])[1](t, TAPER[1] + (z - TAPER[1]) * L.CLAD_H / 6.4))
    return K.turned(CX, CY, [(true_r(r, n), z) for r, z in rings], n, skins, P("clad"), P("conc"))


def under(z, r, a):
    """The farthest tier's undersides of a gallery, side by side: flat, and
    the lamp's picture on the two sides that carry one."""
    x, y, w, _h, p = L.R["under"]
    out = [P("steeld")] * 8
    out[5] = lambda co: (x + w / 2 + (co[0] - CX) * p, y + (CY - r - co[1]) * p)
    out[7] = lambda co: (x + w / 2 + (co[1] - CY) * p, y + (co[0] - CX - r) * p)
    return out


def octagon(cx, cy, a):
    """A platform's outline, its flat sides *a* from the middle."""
    return SB.circle(cx, cy, a / math.cos(math.pi / 8), 8)


def polar(az, r, side=0.0):
    a = math.radians(az)
    return CX + r * math.cos(a) - side * math.sin(a), CY + r * math.sin(a) + side * math.cos(a)


def deck(ring, z, holes=()):
    """A platform, its plan *ring* with *holes*."""
    S = MB.Shell()
    for zz, fn in ((z, "grate"), (z - DECK_T, "steeld")):
        S.add(lambda x, y, zz=zz: (x, y, zz), ring, P(fn), holes)
    for k, loop in enumerate([ring] + list(holes)):
        for (a, b), (c, d) in SB.edges(loop):
            S.add(lambda t, zz, a=a, b=b, c=c, d=d: (a + (c - a) * t, b + (d - b) * t, zz),
                  [(0.0, z - DECK_T), (1.0, z - DECK_T), (1.0, z), (0.0, z)], P("steeld" if k else "rail"))
    return S.build(K.builder())


def railing(ring, z, level):
    """Round a platform: a rail, a knee rail and posts."""
    w = 0.06
    out = [K.hoop(ring, z + RAIL_H, w, w, P("rail"), 0.04)]
    if level < 2:
        out.append(K.hoop(ring, z + 0.58, 0.04, 0.05, P("rail"), 0.12))
        m = Vector((sum(q[0] for q in ring), sum(q[1] for q in ring))) / len(ring)
        posts = []
        for a, b in SB.edges(ring):
            posts += [a] + ([((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)] if level == 0 else [])
        for q in posts:
            d = (Vector(q) - m).normalized()
            x, y = Vector(q) - d * 0.07
            a, b = (x, y, z + GAP), (x, y, z + RAIL_H - w - GAP)
            if level == 0:
                out.append(K.bar(a, b, 0.05, 0.05, P("rail"), up=(d.x, d.y, 0.0), sides=3))
            else:
                out.append(thin(a, b, 0.055))
    return out


def thin(a, b, w, patch="rail"):
    """An upright bar as a tetrahedron on the skew diagonals of its box."""
    B, h = K.builder(), w / 2
    p, q = (a[0] - h, a[1] - h, a[2]), (a[0] + h, a[1] + h, a[2])
    r, s = (b[0] - h, b[1] + h, b[2]), (b[0] + h, b[1] - h, b[2])
    for f in ((p, q, r), (q, p, s), (r, s, p), (s, r, q)):
        B.face(f, P(patch))
    return B


# ------------------------------------------------------------------ its ladders
LADDER_AZ = (-112.0, -62.0, -112.0, -62.0)      # turn about, each in its own hatch
# rungs and brackets, their form, and the cages' hoops a tier; then bare rails and the cage's back
KIT_MODES = ((1, True), (2, False), (None, False), (None, False))
KIT_FORMS = (("prism", "prism"),) + (("tetra", "tetra"),) * 3
HOOPS = (1, 3, None, None)


def ladders(level):
    """A caged ladder from each gallery to the next, through a hatch; past the
    first tier it ends under the deck."""
    out = []
    for i, az in enumerate(LADDER_AZ):
        z0, z1 = GALLERY[i][0] + GAP, GALLERY[i + 1][0]
        r = vessel_r(z0)
        p, q = (polar(az, true_r(r, 24) + 0.03, s) for s in (-1.0, 1.0))
        top = z1 if level == 0 else z1 - DECK_T - RS.LADDER_TOP - 0.02
        w = RS.WallLadder(RS.Eave(p, q, z1 - 0.1, 0.0, top, 0.0), 1.0, foot=z0, lean=True,
                          behind=lambda z, r=r: vessel_r(z) - r)
        out += [w, RS.Cage(w, modes=HOOPS)]
    return out


def hatch(i):
    """The hole in gallery *i*'s deck for the ladder from below."""
    if i == 0:
        return []
    r = true_r(vessel_r(GALLERY[i - 1][0]), 24) + 0.03
    return [[polar(LADDER_AZ[i - 1], r + a, s) for a, s in ((0.05, -0.43), (0.85, -0.43), (0.85, 0.43), (0.05, 0.43))]]


def galleries(level):
    out = []
    if level == 3:
        return out
    n = SIDES[level]
    for i, (z, a) in enumerate(GALLERY):
        ring = octagon(CX, CY, a)
        r = true_r(vessel_r(z), n) + 0.004
        out.append(deck(ring, z, [SB.circle(CX, CY, r, n)] + (hatch(i) if level == 0 else [])))
        out += railing(ring, z, level)
    return out


# ================================================== the chip lift, the feeder
SHAFT = (3.7, 6.7, 6.8, 9.8)
Z_HOUSE = 37.2
HX0, HY0 = 3.4, 6.5
HX1, HY1, HZ1 = HX0 + L.HOUSE[0], HY0 + L.HOUSE[1], Z_HOUSE + L.HOUSE[2]
ROOF_D = 0.35                                   # the washing building's roof, under its coping


def sheet(fr, z0, z1, v0, v1):
    """The ribbed sheet on wall *fr*, its rows *v0* to *v1* metres on z0..z1."""
    x, y = L.R["sheet"][:2]
    return lambda co: (x + fr.s_of(co) * L.PPM, y + (v0 + (co.z - z0) * (v1 - v0) / (z1 - z0)) * L.SHEET_P)


def ring_frames(pts):
    return [Frame(a, b) for a, b in SB.edges(pts)]


def shaft(level):
    x0, x1, y0, y1 = SHAFT
    a = H - (ROOF_D if level < 3 else 0.0) + GAP
    b, m = Z_HOUSE - GAP, (1 if level else 5)
    B, v = K.builder(), L.SHEET_H - L.FASCIA - 0.05
    pts = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    for fr in ring_frames(pts):
        for k in range(m):
            z0, z1 = a + (b - a) * k / m, a + (b - a) * (k + 1) / m
            B.face([fr.P(0, z0), fr.P(fr.L, z0), fr.P(fr.L, z1), fr.P(0, z1)], sheet(fr, z0, z1, 0.0, v))
    B.face([(x, y, b) for x, y in pts], P("dark"))
    B.face([(x, y, a) for x, y in reversed(pts)], P("dark"))
    return B


def house(level):
    """The feeder house: a window in the front, the left and the rear side."""
    S, B = MB.Shell(), K.builder()
    pts = [(HX0, HY0), (HX1, HY0), (HX1, HY1), (HX0, HY1)]
    s, z = L.HOUSE_WIN
    for k, fr in enumerate(ring_frames(pts)):
        fn = sheet(fr, Z_HOUSE, HZ1, L.SHEET_H - L.HOUSE[2], L.SHEET_H)
        if level > 1:
            S.rect(fr.P, 0.0, fr.L, Z_HOUSE, HZ1, fn if k == 1 else K.region(fr, "house", 0.0, Z_HOUSE))
            continue
        items = [] if k == 1 else [Item("win", s + L.WIN[0] / 2, Z_HOUSE + z, L.WIN, L.WIN_D, L.CASE)]
        for i in items:
            i.add(K, S, B, fr, cut(level))
        S.rect(fr.P, 0.0, fr.L, Z_HOUSE, HZ1, fn, [SB.rect_poly(i.hole) for i in items])
    S.add(lambda x, y: (x, y, HZ1), pts, felt(0, 1, HX0, HY0))
    S.add(lambda x, y: (x, y, Z_HOUSE), pts, P("steeld"))
    return S.build(B)


def felt(au, av, u0, v0):
    """Roof felt: U along axis *au* from *u0*, V along *av* from *v0*."""
    return lambda co: ((co[au] - u0) * L.PPM, L.FELT_Y0 + 1.0 + (co[av] - v0) * L.FELT_P)


def crown(level):
    """The screw from the feeder house to the vessel's top, and the
    obstruction lamps over the house."""
    out = [K.box(HX1 + GAP, 11.5, 7.6, 9.0, Z_TOP + 0.65, Z_TOP + 1.95, [P("wall")] * 4, P("edge"), P("steeld"))]
    if level < 3:
        out.append(K.turned(CX, CY, [(0.75, Z_TOP + GAP), (0.75, Z_TOP + 0.65 - GAP)], (12, 8, 6)[level],
                            [P("steel")], P("steel"), P("steel")))
    for x, y in ((HX0 + 0.35, HY0 + 0.35), (HX1 - 0.35, HY1 - 0.35)):
        if level < 3:
            out.append(K.bar((x, y, HZ1 + GAP), (x, y, 40.72), 0.07, 0.07, P("steel"), up=(1, 0, 0), sides=3))
            out.append(K.turned(x, y, [(0.13, 40.72 + GAP), (0.13, 41.0)], (8, 6, 4)[level], [P("beacon")],
                                P("beacon"), P("beacon"), smooth=False))
        else:
            out.append(thin((x, y, 40.6), (x, y, 41.0), 0.32, "beacon"))
    return out


# ======================================================= the washing building
def walls(level):
    """Its walls, coping and roof as one solid."""
    S, B = MB.Shell(), K.builder()
    for name, (p0, p1, off, _i) in L.WALLS.items():
        fr = Frame(p0, p1)
        if level > 1:
            S.rect(fr.P, 0.0, fr.L, 0.0, H, K.region(fr, "far_" + name, 0.0, 0.0))
            continue
        items = ITEMS[name]
        for i in items:
            i.add(K, S, B, fr, cut(level))
        line = [(0.0, 0.0)]
        for i in sorted((i for i in items if i.foot), key=lambda i: i.s):
            a0, a1, _b0, b1 = i.hole
            line += [(a0, 0.0), (a0, b1), (a1, b1), (a1, 0.0)]
        S.add(fr.P, line + [(fr.L, 0.0), (fr.L, H), (0.0, H)],
              lambda co, fr=fr, off=off: ((fr.s_of(co) + off) * L.PPM, L.WALL_Y0 + co.z * L.WALL_P),
              [SB.rect_poly(i.hole) for i in items if not i.foot])
    ring = [w[0] for w in L.WALLS.values()]
    c, z = 0.25, H
    if level < 3:
        z = H - ROOF_D
        x0, x1, x2, y0, y1, y2 = X0 + c, X1 - c, X2 - c, Y0 + c, Y1 + c, Y2 - c
        inner = [(x0, y0), (x1, y0), (x1, y1), (x2, y1), (x2, y2), (x0, y2)]
        S.add(lambda x, y: (x, y, H), ring, P("edge"), [inner])
        for (a, b), (d, e) in SB.edges(inner):
            S.add(lambda t, zz, a=a, b=b, d=d, e=e: (a + (d - a) * t, b + (e - b) * t, zz),
                  [(0.0, z), (1.0, z), (1.0, H), (0.0, H)], P("reveal"))
    else:
        x0, x1, x2, y0, y1, y2 = X0, X1, X2, Y0, Y1, Y2
    S.rect(lambda x, y: (x, y, z), x0, x1, y0, y2, felt(1, 0, Y0, X0))
    S.rect(lambda x, y: (x, y, z), x1, x2, y1, y2, felt(0, 1, X0, Y1))
    S.build(B)
    SB.close_solid(B, P("conc"), count=1)
    return B


def item(name, s, z):
    depth = {"sdoor": L.SDOOR_D, "entry": L.ENTRY_D, "exit": L.EXIT_D}.get(name, L.WIN_D)
    return Item(name, s, z, L.SIZES[name], 0.0 if name == "vent" else depth,
                L.CASE_D if name == "sdoor" else L.CASE, name in L.DOORS, L.FLOORS.get(name))


ITEMS = {n: [item(*i) for i in w[3]] for n, w in L.WALLS.items()}
CULVERT = (6.8, 9.8, 2.4)                       # y, y, top on the plane x = 0


def culvert(level):
    """The chips' way in from the pile: a concrete culvert's closed mouth, a
    painted box on the farthest tier."""
    fr, f = Frame((0.0, YE), (0.0, 0.0)), 0.3
    y0, y1, z = CULVERT
    if level == 3:
        c, mouth = P("conc"), K.region(fr, "culvert", YE - y1, 0.0)
        return K.box(0.0, X0 - GAP, y0, y1, 0.0, z, [c, c, c, mouth], P("conct"), c)
    return K.mouth(fr, YE - y1 + f, YE - y0 - f, f, z - f, f, X0 - GAP, skins=("conc", "conc", "conct", "conc"),
                   face="conct")


def fittings(level):
    """The entrance's canopy, the lamp over the service door and the galleries'."""
    out, yb = [], Y0 - GAP
    x = X0 + 5.15
    if level < 3:
        out.append(K.box(x - 0.9, x + 0.9, 0.05, yb, *L.CANOPY[2:], P("edge"), P("edge"), P("soffit")))
        x = X0 + 2.05
        out.append(K.box(x - 0.4, x + 0.4, yb - 0.2, yb, *L.DOOR_LAMP[2:], [P("lamp")] + [P("edge")] * 3, P("edge"),
                         P("lamp")))
    for z, a in GALLERY:
        if level < 3:
            for x, y in ((CX, CY - a + 0.35), (CX + a - 0.35, CY)):
                w, d = (0.24, 0.08) if x == CX else (0.08, 0.24)
                q = z - DECK_T - GAP
                if level:
                    out.append(K.turned(x, y, [(0.24, q - 0.14), (0.24, q)], 3, [P("lamp")], P("edge"), P("lamp"),
                                        smooth=False))
                    continue
                out.append(K.box(x - w, x + w, y - d, y + d, q - 0.12, q, P("lamp"), P("edge"), P("lamp")))
    z = H - (ROOF_D if level < 3 else 0.0) + GAP         # the washers' exhaust through the roof
    out.append(K.turned(16.6, 14.4, [(0.45, z), (0.45, 12.6)], (16, 8, 6, 4)[level], [P("clad")], P("dark"),
                        P("dark"), smooth=level < 3))
    if level < 2:                               # steps from the roof up to the first gallery
        for k, (y, h) in enumerate(((CY + 3.7 + 0.02, 0.50), (CY + 3.7 + 0.34, 0.25))):
            out.append(K.box(CX - 0.5, CX + 0.5, y, y + 0.30, z, z + h, P("steeld"), P("grate"), P("steeld")))
        for z, a in GALLERY[3:]:                # and from the shaft out to the narrower ones
            out.append(K.box(SHAFT[1] + GAP, CX - a - GAP, 7.7, 8.9, z - 0.1, z, P("rail"), P("grate"), P("steeld")))
    return out


LADDER = RS.WallLadder(RS.Eave((X0, Y2), (X0, Y0), H, 0.0, H, 0.0), 5.2, lean=True)
CAGED = RS.Cage(LADDER, modes=HOOPS)

# ============================================================= the two towers
PLINTH = (15.6, XE, 0.0, 9.8, 0.5)
TOWERS = ((18.05, 2.45), (18.05, 7.3))
R_TOWER, A_TOWER, Z_TOWER = 2.25, 2.4, 17.0
BRIDGE = (7.25, 8.15)                           # from the second gallery to the rear tower: y, y


def far_tower(cx, cy, az, z0):
    """A far tier's tower side, whole, its middle at *az* + half a side."""
    x, y, w, _h, p = L.R["tower"]
    a = math.radians(az + 360 / SIDES[3])
    return lambda co: (x + w / 2 + ((co[1] - cy) * math.cos(a) - (co[0] - cx) * math.sin(a)) * p, y + (co[2] - z0) * p)


def towers(level):
    n = SIDES[level]
    x0, x1, y0, y1, h = PLINTH
    out = [K.box(x0, x1, y0, y1, 0.0, h, P("conc"), P("conct"), P("conc"))]
    r, top = true_r(R_TOWER, n), Z_TOWER - (DECK_T + GAP if level < 3 else 0.0)
    for x, y in TOWERS:
        z = h + GAP
        cuts = [z, h + 6.0, h + 12.0, top] if level < 2 else [z, top]
        skins = [clad(q) for q in cuts[:-1]] if level < 2 else [[far_tower(x, y, k * 360 / n, h) for k in range(n)]]
        out.append(K.turned(x, y, [(r, q) for q in cuts], n, skins, P("grate"), P("conc")))
        if level < 3:
            ring = octagon(x, y, A_TOWER)
            out.append(deck(ring, Z_TOWER))
            out += railing(ring, Z_TOWER, level)
    a, b = CX + GALLERY[1][1] + GAP, TOWERS[1][0] - A_TOWER - GAP
    if level < 3:
        y0, y1 = BRIDGE
        out.append(K.box(a, b, y0, y1, Z_TOWER - DECK_T, Z_TOWER, P("rail"), P("grate"), P("steeld")))
        for y in (y0 + 0.05, y1 - 0.05):
            for z in (RAIL_H - 0.03, 0.55)[:2 if level < 2 else 1]:
                out.append(K.bar((a, y, Z_TOWER + z), (b, y, Z_TOWER + z), 0.06, 0.06, P("rail"), sides=3))
    return out


# =================================================================== the pipes
def pipes(level):
    """Few and bent: the relief line down the vessel's right front to the
    rear tower, a circulation loop at its left front, the blow line, and the
    line from the front tower to the washing building. The farthest tier
    keeps the upright legs of three."""
    n = (10, 6, 4, 3)[level]
    uv, g = P("clad"), 0.03

    def at(az, r, z):
        return (*polar(az, r), z)

    def on(c, r, q):
        """The point on round *c* of radius *r* toward plan point *q*."""
        d = (Vector(q) - Vector(c)).normalized()
        return tuple(Vector(c) + d * (true_r(r, SIDES[level]) + g))
    far, z = 4.02, 7.6
    x, y = polar(-45, far)
    if level == 3:
        legs = ((x, y, 37.0, z, 0.21), (*polar(-135, far), 20.2, 13.2, 0.25), (14.75, 7.3, 12.9, 2.9, 0.37))
        return [K.pipe([(a, b, top), (a, b, foot)], r, 3, uv) for a, b, top, foot, r in legs]
    rt = R_TOP + 0.05
    e = on(TOWERS[1], R_TOWER, (x, y))
    out = [K.pipe([at(-45, rt, 36.6), (x, y, 36.6), (x, y, z), (*e, z)], 0.17, n, uv)]
    rl = R_LOW + 0.08
    out.append(K.pipe([at(-135, rl, 20.0), at(-135, far, 20.0), at(-135, far, 13.4), at(-135, rl, 13.4)],
                      0.20, n, uv))
    e = on(TOWERS[1], R_TOWER, (14.75, TOWERS[1][1]))
    out.append(K.pipe([(CX + R_RING + 0.08, 7.3, 3.2), (14.75, 7.3, 3.2), (14.75, 7.3, 12.6), (e[0], 7.3, 12.6)],
                      0.30, n, uv))
    e = on(TOWERS[0], R_TOWER, (15.2, TOWERS[0][1]))
    out.append(K.pipe([(e[0], TOWERS[0][1], 9.4), (15.25, TOWERS[0][1], 9.4), (15.25, Y1 - g, 9.4)], 0.17, n, uv))
    return out


# ================================================================== assembly
def build_lod(level):
    groups = {"digester": [digester(level)], "galleries": galleries(level), "shaft": [shaft(level), house(level)],
              "crown": crown(level), "building": [walls(level), culvert(level)], "fittings": fittings(level),
              "towers": towers(level), "pipes": pipes(level)}
    kit = [] if level == 3 else RS.solids([LADDER, CAGED] + ladders(level), level, PAINT, extents=True,
                                          modes=KIT_MODES, forms=KIT_FORMS)
    if os.environ.get("TRIS"):
        print("TRIS", level, {k: sum(len(f.verts) - 2 for B in v for f in B.bm.faces) for k, v in groups.items()},
              "ladders", sum(len(f.verts) - 2 for M, _n in kit for f in M.bm.faces))
    return MB.assemble("%s_LOD%d" % (L.ASSET, level), [B for v in groups.values() for B in v], kit)


# ==================================================================== checks
def check_layout():
    """What has to agree before any geometry is worth looking at."""
    bad = []
    for name, items in ITEMS.items():
        ln = L.length(name)
        for i, o in enumerate(items):
            if o.hole[0] < 0.2 or o.hole[1] > ln - 0.2 or o.hole[3] > H - L.COPING - 0.1:
                bad.append("%s: %s leaves its wall" % (name, o.name))
            if o.floor:
                bad += DF.problems(o.floor, o.name, o.rect, o.depth)
            bad += ["%s: %s and %s are within 0.15 m" % (name, o.name, q.name)
                    for q in items[i + 1:] if SB.overlap(o.hole, q.hole, 0.15)]
    if {i.hole for i in ITEMS["front"]} != {L.hole(*q) for q in L.WALLS["front"][3]}:
        bad.append("the far pictures and the mesh place the openings apart")
    spans = [(i.name, *i.hole[:2]) for i in ITEMS["left"]] + [("culvert", Y2 - CULVERT[1], Y2 - CULVERT[0])]
    bad += RS.problems(LADDER, "the wall ladder", spans) + RS.problems(CAGED, "its cage", spans)
    if CAGED.point(0.0, CAGED.o + RS.CAGE_R + RS.STRAP_T, 0.0)[0] < 0.0:
        bad.append("the ladder's cage passes the left plane")
    if CX - GALLERY[0][1] < SHAFT[1] or CX - R_RING < X1 or CY + R_RING > Y1:
        bad.append("the digester meets its neighbours")
    if any(q[0] > XE or q[1] < 0.0 for x, y in TOWERS for q in octagon(x, y, A_TOWER)):
        bad.append("a tower's platform leaves the plan")
    return bad


def build_all():
    """Build every tier; the tier bookkeeping is asset_build's."""
    return BUILD.build_all(check_layout, build_lod)


# ===================================================================== facts
def facts():
    """The facts sidecar's per-asset half, in the build frame: the washing
    building alone has storeys, three, each less its walls and the shaft."""
    def door_(door_id, kind, wall, name, main=False):
        i = next(i for i in ITEMS[wall] if i.name == name)
        return model_facts.wall_door(door_id, kind, *L.WALLS[wall][:2], i.s, 0.0, *i.size, main)
    t = 0.25
    x0, x1, y0, y1 = SHAFT
    area = (X1 - X0 - 2 * t) * (Y2 - Y0 - 2 * t) + (X2 - X1) * (Y2 - Y1 - 2 * t) - (x1 - x0) * (y1 - y0)
    return {
        "hero": False, "dwellings": 0,
        "footprint": [w[0] for w in L.WALLS.values()],
        "storeys": [(z, area) for z in L.FLOORS_Z],
        "doors": [door_("entrance", "entrance", "front", "entry", True),
                  door_("service", "vehicle", "front", "sdoor"), door_("exit", "service", "end", "exit")],
        "passages": [],
    }


if __name__ == "__main__":
    BUILD.main(build_all, facts)
