# SPDX-License-Identifier: GPL-3.0-or-later

"""Deterministic rebuild of soodakattila_piippu, all four LOD tiers.

    blender --background source.blend --python build.py

builds, exports, renders preview.png and variants.png, and writes the facts
sidecar; `-- facts` and `-- variants` after it do one thing alone. Bake the
textures first (python3 facade_atlas.py export): the UVs index into the
atlas, and the renders read it.

A pulp mill's recovery boiler house: a tall pale box with a grey field set
back in the middle of each side, its stair shaft at the right front corner;
at its right rear the flue gas filter on a concrete frame, and in front of
that the stack, joined by two bent ducts. Build frame: x along the front from
its left end, y back from the front plane, z up (facade_atlas.py);
asset_build moves the pivot to the plan's centre.

Construction. Disjoint closed solids in one mesh, GAP apart (mill_build). The
house's left wall, the shaft's front and the filter's right and rear walls
set the four sides of the plan on every tier; the rod sets the height.
"""

import importlib
import math
import os
import sys

import bmesh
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
from mill_build import DECK_T, GAP, RAIL_H, Item, octagon, true_r  # noqa: E402
from shell_build import Frame  # noqa: E402

asset_build.check_toolchain()
BUILD = asset_build.Asset(L.ASSET, HERE, L.VARIANTS, L.DEFAULT_VARIANT, tint=L.LIT_FACTOR)
K = MB.Kit(L.ATLAS, L.R, L.PATCHES)
P = K.P
PAINT = RS.Paint(L.ATLAS, strip=L.PIPE_STRIP)

XE, YE = 23.0, 16.6                             # the plan's far sides
X1, XS, Y0, Y1, YS, H, HS = L.X1, L.XS, L.Y0, L.Y1, L.YS, L.H, L.H_SHAFT
Z_ROOF, RIM = H - 0.35, 0.25                    # the roof behind its parapet
WC, SC = H - L.COPING, HS - L.COPING            # the flashings' feet


def cut(level):
    """Openings are recessed on the close tiers and painted flush after."""
    return level < 2


# ================================================================ UV functions
def strip(fr, name, s0, k=0, to=None):
    """The panels on wall *fr*, strip *name* from *s0*; stretched to end at
    *to* where a far tier covers more than one strip's length."""
    f = L.strip_uv(name, s0, k)
    q = 1.0 if to is None else L.STRIP / (to - s0)
    return lambda co: f(s0 + (fr.s_of(co) - s0) * q, co.z)


def far(fr, name, d=0.0):
    """Whole wall picture *name*, its s from *d* where *fr* starts."""
    x, y, _w, _h, p = L.R["far_" + name]
    return lambda co: (x + co.z * p, y + (fr.s_of(co) + d) * p)


def felt(au, av, u0, v0):
    """Roof felt: U along axis *au* from *u0*, V along *av* from *v0*."""
    return lambda co: ((co[au] - u0) * L.PPM, L.FELT_Y0 + (co[av] - v0) * L.FELT_P)


# ============================================================ the boiler house
def item(name, s, z):
    depth = {"sdoor": L.SDOOR_D, "entry": L.ENTRY_D, "win": L.WIN_D}.get(name, 0.0)
    return Item(name, s, z, L.SIZES[name], depth, L.CASE_D if name == "sdoor" else L.CASE, name in L.DOORS,
                L.FLOORS.get(name))


ITEMS = {n: [item(*i) for i in w[6]] for n, w in L.WALLS.items()}
FRAMES = {n: Frame(*w[:2]) for n, w in L.WALLS.items()}
JOG = Frame((XS, Y0), (XS, 0.0))                # the shaft stands half a metre proud of the front
UP_LEFT, UP_REAR = Frame((XS, YS), (XS, 0.0)), Frame((X1, YS), (XS, YS))       # its sides over the roof
ROOF_DOOR = Item("roofd", 2.0, Z_ROOF + 0.15, L.ROOFD, 0.0, L.CASE, True)


def field(S, name, level):
    """The middle field of wall *name*, set back between its jambs."""
    _a, _b, _off, _top, joints, (f0, f1), _i = L.WALLS[name]
    fr, d, z0, z1 = FRAMES[name], L.FIELD_D, L.FOOT, L.FIELD_TOP
    n = fr.n * d
    inner = Frame(fr.p0 - n, fr.p0 - n + fr.t * fr.L)
    for s in (f0, f1):                          # jambs, then the ledge and the head
        S.rect(lambda o, z, s=s: fr.P(s, z, -o), 0.0, d, z0, z1, P("reveal"))
    for z, fn in ((z0, "edge"), (z1, "soffit")):
        S.rect(lambda s, o, z=z: fr.P(s, z, -o), f0, f1, 0.0, d, P(fn))
    if level > 1:
        S.rect(inner.P, f0, f1, z0, z1, far(inner, name))
        return inner, []
    pieces = [(i, a, b) for i, (a, b) in enumerate(zip(joints, joints[1:])) if f0 <= a < f1]
    return inner, [((a, b, z0, z1), strip(inner, "field", a, L.shift(name, i))) for i, a, b in pieces]


def wall(S, B, name, level):
    """Wall *name*: the foot with its doors, the panels in strips, the
    flashing; from the third tier on one picture round the set-back field."""
    _a, _b, off, top, joints, fld, _i = L.WALLS[name]
    fr, items = FRAMES[name], ITEMS[name]
    inner, sheets = field(S, name, level) if fld else (None, [])
    if level > 1:
        line = SB.rect_poly((0.0, fr.L, 0.0, top))
        if name == "right":                     # with the shaft's side
            line = [(0.0, 0.0), (fr.L, 0.0), (fr.L, H), (YS, H), (YS, HS), (0.0, HS)]
        S.add(fr.P, line, far(fr, "front", XS) if name == "shaft" else far(fr, name),
              [SB.rect_poly((*fld, L.FOOT, L.FIELD_TOP))] if fld else [])
        return
    low = [i for i in items if i.z < L.FOOT]
    line = [(0.0, 0.0)]
    for i in sorted((i for i in low if i.foot), key=lambda i: i.s):
        a0, a1, _b0, b1 = i.hole
        line += [(a0, 0.0), (a0, b1), (a1, b1), (a1, 0.0)]
    S.add(fr.P, line + [(fr.L, 0.0), (fr.L, L.FOOT), (0.0, L.FOOT)],
          lambda co: ((fr.s_of(co) + off) * L.PPM, L.FOOT_Y0 + co.z * L.FOOT_P),
          [SB.rect_poly(i.hole) for i in low if not i.foot])
    panels = [((a, b, L.FIELD_TOP if fld and fld[0] <= a < fld[1] else L.FOOT, top - L.COPING),
               strip(fr, "wall", a, L.shift(name, i))) for i, (a, b) in enumerate(zip(joints, joints[1:]))]
    if name == "right":
        q = YS / 2
        panels += [((a, a + q, L.FOOT, SC), strip(fr, "wall", a, 6 + i)) for i, a in enumerate((0.0, q))]
        S.rect(fr.P, 0.0, YS, SC, HS, P("edge"))
    S.rect(fr.P, joints[0], fr.L, top - L.COPING, top, P("edge"))
    for f, group in ((fr, panels), (inner, sheets)):
        for rect, fn in group:
            mine = [i for i in items if i.z > L.FOOT and rect[0] < i.s < rect[1] and rect[2] < i.z < rect[3]]
            S.rect(f.P, *rect, fn, [SB.rect_poly(i.hole) for i in mine])
            for i in mine:
                i.add(K, S, B, f, cut(level))
    for i in low:
        i.add(K, S, B, fr, cut(level))


def house(level):
    """The boiler house and its stair shaft as one solid."""
    S, B = MB.Shell(), K.builder()
    for n in L.WALLS:
        wall(S, B, n, level)
    zr, c = (Z_ROOF, RIM) if level < 3 else (H, 0.0)
    # the shaft's front corner, half a metre deep, and its sides over the roof
    if level > 1:
        S.rect(JOG.P, 0.0, JOG.L, 0.0, H, far(JOG, "front", XS))
    else:
        S.rect(JOG.P, 0.0, JOG.L, 0.0, L.FOOT, lambda co: (JOG.s_of(co) * L.PPM, L.FOOT_Y0 + co.z * L.FOOT_P))
        S.rect(JOG.P, 0.0, JOG.L, L.FOOT, H, strip(JOG, "wall", 0.0, 5))
    q = YS - Y0
    up = [(0.0, zr), (q - c, zr), (q - c, H), (YS, H), (YS, SC), (0.0, SC)]
    S.add(UP_LEFT.P, SB.dedupe(up), strip(UP_LEFT, "wall", 0.0, 2, YS),
          [SB.rect_poly(ROOF_DOOR.hole)] if level < 3 else [])
    if level < 3:
        ROOF_DOOR.add(K, S, B, UP_LEFT, False)
    S.add(UP_REAR.P, SB.dedupe([(0.0, H), (c, H), (c, zr), (3.0, zr), (3.0, SC), (0.0, SC)]),
          strip(UP_REAR, "wall", 0.0, 9))
    for fr in (UP_LEFT, UP_REAR):
        S.rect(fr.P, 0.0, fr.L, SC, HS, P("edge"))
    if level < 2:
        S.rect(FRAMES["shaft"].P, 0.0, 3.0, SC, HS, P("edge"))
    S.rect(lambda x, y: (x, y, HS), XS, X1, 0.0, YS, felt(0, 1, XS, 0.0))
    if c:
        rim = [(XS, Y0 + c), (c, Y0 + c), (c, Y1 - c), (X1 - c, Y1 - c), (X1 - c, YS)]
        S.add(lambda x, y: (x, y, H), [(0.0, Y0), (XS, Y0)] + rim + [(X1, YS), (X1, Y1), (0.0, Y1)], P("edge"))
        for a, b in zip(rim, rim[1:]):
            S.add(lambda t, z, a=a, b=b: (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, z),
                  [(0.0, zr), (1.0, zr), (1.0, H), (0.0, H)], P("reveal"))
    m = 8.0                                     # the felt in two halves
    S.add(lambda x, y: (x, y, zr), [(c, Y0 + c), (XS, Y0 + c), (XS, YS), (X1 - c, YS), (X1 - c, m), (c, m)],
          felt(0, 1, 0.0, Y0))
    S.rect(lambda x, y: (x, y, zr), c, X1 - c, m, Y1 - c, felt(0, 1, 0.0, m))
    S.build(B)
    SB.close_solid(B, P("conc"), count=1)
    B.bm.normal_update()                        # or the triangulation folds the concave floor over the front corner
    return B


# =================================================================== the stack
CX, CY = 20.0, 4.5
R_FOOT, R_TOP, WALL_T = 2.0, 1.5, 0.3
Z_TOP, Z_DECK, FLUE = L.Z_STACK, 42.0, 1.0
Z_ROD = 58.0
A_DECK = 2.65                                   # the ring platform's half width
SIDES = (24, 16, 12, 8)
LAMP_AZ = (-90.0, 30.0, 150.0)
LADDER_AZ = (35.0, 80.0)                        # to the platform, and on to the top: at the back


def stack_r(z):
    return R_FOOT + (R_TOP - R_FOOT) * z / Z_TOP


def polar(az, r, side=0.0):
    a = math.radians(az)
    return CX + r * math.cos(a) - side * math.sin(a), CY + r * math.sin(a) + side * math.cos(a)


CONCRETE = ("wrap", lambda t, z: (z * L.PPM, L.STACK_Y0 + L.there_and_back(t) * L.HALF_ROUND * L.STACK_P))
BLACK = ("wrap", lambda t, z: (L.SOOT_X0 + (z - L.Z_BLACK) * L.PPM,
                               L.SOOT_Y0 + L.there_and_back(t) * L.SOOT_H))


def stack(level):
    """Plain concrete, black at the top, open round a dark flue; the farthest
    tier has its ring platform in the same solid."""
    n = SIDES[level]
    rings, skins = [(stack_r(0.0), 0.0)], []
    if level < 3:
        rings, skins = [(2.4, 0.0), (2.4, 0.5), (stack_r(0.5), 0.5)], [CONCRETE, P("conct")]
    else:
        r = stack_r(Z_DECK)
        rings += [(r, Z_DECK - 0.42), (A_DECK, Z_DECK), (r, Z_DECK)]
        skins += [CONCRETE, under(r), P("grate")]
    rings += [(stack_r(L.Z_BLACK), L.Z_BLACK), (R_TOP, Z_TOP)]
    skins += [CONCRETE, BLACK, P("steeld"), P("dark")]
    rings = [(true_r(r, n), z) for r, z in rings]
    ri = true_r(R_TOP - WALL_T, n)
    return K.turned(CX, CY, rings + [(ri, Z_TOP), (ri, Z_TOP - FLUE)], n, skins, P("dark"), P("conc"))


def under(r):
    """The farthest tier's undersides of the platform, side by side: flat,
    and the lamp's picture on the two sides that carry one."""
    x, y, w, _h, p = L.R["under"]
    out = [P("steeld")] * 8
    out[5] = lambda co: (x + w / 2 + (co[0] - CX) * p, y + (CY - r - co[1]) * p)
    out[7] = lambda co: (x + w / 2 + (co[1] - CY) * p, y + (co[0] - CX - r) * p)
    return out


def stack_ladders(level):
    """A caged ladder up the back to the platform, and another to the top.
    They lean in with the stack: built upright, then sheared to its taper."""
    out = []
    for az, z0, z1 in ((LADDER_AZ[0], 0.5 + GAP, Z_DECK), (LADDER_AZ[1], Z_DECK + GAP, Z_TOP - RS.LADDER_TOP - 0.1)):
        p, q = (polar(az, true_r(stack_r(z0), 24) + 0.03, s) for s in (-1.0, 1.0))
        top = z1 if level == 0 or az == LADDER_AZ[1] else z1 - DECK_T - RS.LADDER_TOP - 0.02
        w = RS.WallLadder(RS.Eave(p, q, z1 - 0.1, 0.0, top, 0.0), 1.0, foot=z0, lean=True)
        kit = RS.solids([w, RS.Cage(w, modes=HOOPS)], level, PAINT, extents=True, modes=KIT_MODES, forms=KIT_FORMS)
        d = Vector((math.cos(math.radians(az)), math.sin(math.radians(az)), 0.0))
        for M, _n in kit:
            for v in M.bm.verts:
                v.co += d * (stack_r(v.co.z) - stack_r(z0))
        out += kit
    return out


def hatch():
    """The hole in the platform for the ladder from below."""
    r = true_r(stack_r(Z_DECK), 24) + 0.03
    return [polar(LADDER_AZ[0], r + a, s) for a, s in ((0.05, -0.43), (0.85, -0.43), (0.85, 0.43), (0.05, 0.43))]


def beacon(x, y, z, foot, level):
    """A red obstruction lamp on a short pole."""
    if level == 3:
        return [K.thin((x, y, z - 0.05), (x, y, z + 0.4), 0.36, "beacon")]
    return [K.bar((x, y, foot + GAP), (x, y, z), 0.07, 0.07, P("steel"), up=(1, 0, 0), sides=3),
            K.turned(x, y, [(0.15, z + GAP), (0.15, z + 0.35)], (8, 6, 4)[level], [P("beacon")], P("beacon"),
                     P("beacon"), smooth=False)]


def crown(level):
    """The ring platform with its lamps, the lamps on the rim and the rod."""
    out = []
    if level < 3:
        ring = octagon(CX, CY, A_DECK)
        r = true_r(stack_r(Z_DECK - DECK_T), SIDES[level]) + 0.004
        out.append(K.deck(ring, Z_DECK, [SB.circle(CX, CY, r, SIDES[level])] + ([hatch()] if level == 0 else [])))
        out += K.railing(ring, Z_DECK, level)
        q = Z_DECK - DECK_T - GAP
        for x, y in ((CX, CY - A_DECK + 0.35), (CX + A_DECK - 0.35, CY)):
            w, d = (0.24, 0.08) if x == CX else (0.08, 0.24)
            out.append(K.box(x - w, x + w, y - d, y + d, q - 0.12, q, P("lamp"), P("edge"), P("lamp")))
    for az in LAMP_AZ:
        out += beacon(*polar(az, A_DECK - 0.25), Z_DECK + 1.35, Z_DECK, level)
        out += beacon(*polar(az, R_TOP - 0.15), Z_TOP + 0.35, Z_TOP, level)
    x, y = polar(90.0, R_TOP - 0.15)
    if level < 3:
        out.append(K.bar((x, y, Z_TOP + GAP), (x, y, Z_ROD), 0.09, 0.09, P("steel"), up=(1, 0, 0), sides=3))
    else:
        out.append(K.thin((x, y, Z_TOP + 0.01), (x, y, Z_ROD), 0.16, "steel"))
    return out


# ================================================================== the filter
FX, FY, FZ = 16.0, 8.0, (5.6, 17.0)
COL = 0.8                                       # its frame's columns
F_RING = [(FX, FY), (XE, FY), (XE, YE), (FX, YE)]


def filter_box(level):
    """The casing, panelled as the house, under a flashing."""
    S = MB.Shell()
    z0, z1 = FZ
    k = z1 - L.COPING
    for i, (a, b) in enumerate(SB.edges(F_RING)):
        fr = Frame(a, b)
        joints = (0.0, 3.0, fr.L - 3.0, fr.L) if level < 2 else (0.0, fr.L)
        for j, (s0, s1) in enumerate(zip(joints, joints[1:])):
            S.rect(fr.P, s0, s1, z0, k, strip(fr, "wall", s0, 1 + 4 * i + 5 * j, s1 if level > 1 else None))
        S.rect(fr.P, 0.0, fr.L, k, z1, P("edge"))
    S.rect(lambda x, y: (x, y, z1), FX, XE, FY, YE, P("roof"))
    S.rect(lambda x, y: (x, y, z0), FX, XE, FY, YE, P("steeld"))
    return S.build(K.builder())


def filter_works(level):
    """The frame, hoppers and slab under the casing, and what is on top."""
    out = [K.box(FX, XE, FY, YE, 0.0, DF.T, P("conc"), P("conc"), P("conc"))]
    z0, z1 = FZ
    ym = (FY + YE) / 2
    rows = (FY, ym - COL / 2, YE - COL) if level < 3 else (FY, YE - COL)
    for x in (FX, XE - COL):
        for y in rows:
            out.append(K.box(x, x + COL, y, y + COL, DF.T + GAP, z0 - GAP, P("conc"), P("conc"), P("conc")))
    for y in (FY + 2.2, YE - 2.2):              # the hoppers, dust falling into a screw
        B = K.builder()
        a = [(FX + dx, y + dy, z0 - GAP) for dx, dy in ((1.0, -1.7), (6.0, -1.7), (6.0, 1.7), (1.0, 1.7))]
        b = [(FX + 3.5 + dx, y + dy, 2.5) for dx, dy in ((-0.4, -0.4), (0.4, -0.4), (0.4, 0.4), (-0.4, 0.4))]
        for k in range(4):
            j = (k + 1) % 4
            B.face([b[k], b[j], a[j], a[k]], P("steel"))
        B.face(a, P("steel"))
        B.face(b[::-1], P("steel"))
        out.append(B)
    if level < 3:
        out.append(K.box(FX + 3.2, FX + 3.8, FY + 1.2, YE - 1.2, 1.9, 2.5 - GAP, P("steeld")))
        g, w = COL + 0.12, 0.16                 # one brace a bay
        for (x0, y0), (x1, y1) in (((FX + g, FY + 0.4), (XE - g, FY + 0.4)),
                                   ((XE - 0.4, FY + g), (XE - 0.4, ym - 0.52)),
                                   ((XE - 0.4, YE - g), (XE - 0.4, ym + 0.52)),
                                   ((FX + g, YE - 0.4), (XE - g, YE - 0.4))):
            out.append(K.bar((x0, y0, 0.35), (x1, y1, z0 - 0.35), w, w, P("steel"), sides=4 if level == 0 else 3))
    for y, d in ((11.9, 0.45), (13.3, 0.45), (14.7, 0.45)) if level < 3 else ((13.3, 1.85),):     # the rectifiers
        out.append(K.box(21.6, 22.7, y - d, y + d, z1 + GAP, z1 + 1.15, P("cab"), P("cab"), P("cab")))
    return out


FILTER_LADDER = RS.WallLadder(RS.Eave((FX, FY), (XE, FY), FZ[1], 0.0, FZ[1], 0.0), 0.56, lean=True)
# rungs and brackets, their form, and the cages' hoops a tier; then bare rails and the cage's back
KIT_MODES = ((1, True), (2, False), (None, False), (None, False))
KIT_FORMS = (("prism", "prism"),) + (("tetra", "tetra"),) * 3
HOOPS = (1, 3, None, None)
FILTER_CAGE = RS.Cage(FILTER_LADDER, modes=HOOPS)


# =================================================================== the ducts
R_DUCT = 1.1
DUCT_IN = (18.2, 14.0, 23.6)                    # from the house down into the filter: its bend
DUCT_OUT = (20.0, 9.9, 20.2)                    # and from there over to the stack


def duct(path, level, k):
    """A bent duct along *path*, its corner cut on the close tiers, its laps
    a course apart."""
    a, b, c = (Vector(q) for q in path)
    if level < 2:
        path = [a, b + (a - b).normalized(), b + (c - b).normalized(), c]
    n = (16, 10, 8, 6)[level]
    y0 = L.FIELD_Y0 + 2.0
    skin = ("wrap", lambda t, d: ((d + k * L.COURSE) * L.UP, y0 + L.there_and_back(t) * (L.STRIP * L.STRIP_P - 4.0)),
            P("clad"))
    return K.pipe([tuple(q) for q in path], true_r(R_DUCT, n), n, skin)


def fit(B, level):
    """Fit the end of the duct *B* at the stack to its round side: each
    edge 2 cm off it at the nearest, the hidden end drawn back into a cone."""
    n = SIDES[level]
    bm = B.bm
    f = min(bm.faces, key=lambda f: f.calc_center_median().y)

    def side(x, z):
        """The stack's side at *x*, on its own flat faces."""
        ring = SB.edges(SB.circle(CX, CY, true_r(stack_r(z), n), n))
        return max(p[1] + (q[1] - p[1]) * (x - p[0]) / (q[0] - p[0]) for p, q in ring
                   if abs(q[0] - p[0]) > 1e-6 and min(p[0], q[0]) - 1e-9 <= x <= max(p[0], q[0]) + 1e-9)
    y0 = f.verts[0].co.y
    for v in f.verts:
        v.co.y = side(v.co.x, v.co.z)
    dip = 0.0
    for e in f.edges:
        a, b = (v.co for v in e.verts)
        for t in range(1, 20):
            q = a.lerp(b, t / 20)
            dip = max(dip, side(q.x, q.z) - q.y)
    for v in f.verts:                           # the laps stay where they were
        v.co.y += dip + 0.02
        for loop in v.link_loops:
            if loop.face is not f:
                loop[B.uv].uv.x += (y0 - v.co.y) * L.UP / L.ATLAS
    y = max(v.co.y for v in f.verts)
    c = bmesh.ops.poke(bm, faces=[f])["verts"][0]
    c.co.y = y + 0.5
    return B


def ducts(level):
    t = 0.12 + 2 * GAP if level < 3 else GAP
    x, y, z = DUCT_IN
    u, v, w = DUCT_OUT
    out = [duct([(X1 + t, y, z), DUCT_IN, (x, y, FZ[1] + t)], level, 2),
           fit(duct([(u, v, FZ[1] + t), DUCT_OUT, (u, CY + stack_r(w), w)], level, 7), level)]
    if level < 3:                               # the plates they meet the wall and the roof on
        e = R_DUCT + 0.2
        out.append(K.box(X1 + GAP, X1 + 0.12, y - e, y + e, z - e, z + e, P("edge")))
        for a, b in ((x, y), (u, v)):
            out.append(K.box(a - e, a + e, b - e, b + e, FZ[1] + GAP, FZ[1] + 0.12, P("edge")))
    return out


# ==================================================== railings and small things
def rails(line, z, level, step=1.6):
    """A railing along the plan points *line* at height *z*, on posts."""
    out, w = [], 0.06
    p = [Vector(q) for q in line]
    for k, (a, b) in enumerate(zip(p, p[1:])):
        d = (b - a).normalized()
        e = d * (w / 2 + GAP)                   # every second run stops against the others' sides
        if k % 2:
            a1, b1 = a - d * w / 2, b + d * w / 2 if k < len(p) - 2 else b
        else:
            a1, b1 = a + e if k else a, b - e
        for h, t in ((RAIL_H - w / 2, w), (0.55, 0.045))[:2 if level < 2 else 1]:
            out.append(K.bar((*a1, z + h), (*b1, z + h), t, t, P("rail"), sides=4 if level == 0 else 3))
        if level > 1:
            continue
        m = max(1, int(round((b - a).length / (step * (1 + level)))))
        for i in range(m + (k == len(p) - 2)):
            q = a + (b - a) * i / m
            foot, head = (*q, z + GAP), (*q, z + RAIL_H - w - GAP)
            for lo, hi in ((foot[2], z + 0.52), (z + 0.58, head[2])):
                if level == 0:
                    out.append(K.bar((*q, lo), (*q, hi), 0.05, 0.05, P("rail"), up=(d.x, d.y, 0.0), sides=3))
            if level == 1:
                q = q + Vector((d.y, -d.x)) * 0.07 + d * (0.10 if k and not i else 0.0)
                out.append(K.thin((*q, foot[2]), (*q, z + RAIL_H - 0.02), 0.055))
    return out


E = 0.40                                        # a railing's line in from the walls
HOUSE_RAIL = [(XS - 0.06, Y0 + E), (E, Y0 + E), (E, Y1 - E), (X1 - E, Y1 - E), (X1 - E, YS + 0.06)]
FILTER_RAIL = [(FX + 1.15, FY + 0.12), (XE - 0.12, FY + 0.12), (XE - 0.12, YE - 0.12), (FX + 0.12, YE - 0.12),
               (FX + 0.12, FY + 0.12)]
CROWN_HOUSE = (3.4, 8.4, 9.2, 13.0, 2.2)        # the fan house on the roof: x, x, y, y, height


def fittings(level):
    """The railings, the fan house and fans, canopy and door lamp."""
    zr = Z_ROOF if level < 3 else H
    out = rails(HOUSE_RAIL, Z_ROOF, level)
    if level < 3:
        out += rails(FILTER_RAIL, FZ[1], level)
    x0, x1, y0, y1, h = CROWN_HOUSE
    S = MB.Shell()
    for i, (a, b) in enumerate(SB.edges([(x0, y0), (x1, y0), (x1, y1), (x0, y1)])):
        fr = Frame(a, b)
        S.rect(fr.P, 0.0, fr.L, zr + GAP, Z_ROOF + h, strip(fr, "field", 0.0, 3 * i, fr.L))
    for z, fn in ((zr + GAP, "conc"), (Z_ROOF + h, "roof")):
        S.rect(lambda x, y, z=z: (x, y, z), x0, x1, y0, y1, P(fn))
    out.append(S.build(K.builder()))
    for x, y in ((10.6, 9.6), (10.6, 12.4)):    # two roof fans under their hoods
        n = (12, 8, 6, 3)[level]
        if level < 2:
            rings = [(0.45, zr + GAP), (0.45, zr + 0.6), (0.75, zr + 0.6), (0.75, zr + 0.85), (0.3, zr + 1.05)]
        else:
            rings = [(true_r(0.7, n), zr + GAP), (true_r(0.7, n), Z_ROOF + 0.95)]
        out.append(K.turned(x, y, rings, n, [P("cab")] * (len(rings) - 1), P("cab"), P("cab"), smooth=False))
    if level == 3:
        return out
    yb = Y0 - GAP
    x0, x1, z0, z1 = L.CANOPY
    out.append(K.box(x0, x1, 0.02, yb, z0, z1, P("edge"), P("edge"), P("soffit")))
    m = (x0 + x1) / 2
    out.append(K.box(m - 0.3, m + 0.3, 0.16, 0.36, z0 - 0.08, z0 - GAP, P("lamp"), P("edge"), P("lamp")))
    x0, x1, z0, z1 = L.DOOR_LAMP
    out.append(K.box(x0, x1, yb - 0.2, yb, z0, z1, [P("lamp")] + [P("edge")] * 3, P("edge"), P("lamp")))
    return out


# ================================================================== assembly
def build_lod(level):
    groups = {"house": [house(level)], "stack": [stack(level)], "crown": crown(level),
              "filter": [filter_box(level)] + filter_works(level), "ducts": ducts(level), "fittings": fittings(level)}
    kit = [] if level == 3 else stack_ladders(level) + RS.solids(
        [FILTER_LADDER, FILTER_CAGE], level, PAINT, extents=True, modes=KIT_MODES, forms=KIT_FORMS)
    if os.environ.get("TRIS"):
        print("TRIS", level, {k: sum(len(f.verts) - 2 for B in v for f in B.bm.faces) for k, v in groups.items()},
              "ladders", sum(len(f.verts) - 2 for M, _n in kit for f in M.bm.faces))
    return MB.assemble("%s_LOD%d" % (L.ASSET, level), [B for v in groups.values() for B in v], kit)


# ==================================================================== checks
def check_layout():
    """What has to agree before any geometry is worth looking at."""
    bad = []
    for name, items in ITEMS.items():
        for i, o in enumerate(items):
            if o.floor:
                bad += DF.problems(o.floor, o.name, o.rect, o.depth)
            if o.hole != L.hole(*L.WALLS[name][6][i]):
                bad.append("%s: the far picture and the mesh place %s apart" % (name, o.name))
            bad += ["%s: %s and %s are within 0.15 m" % (name, o.name, q.name)
                    for q in items[i + 1:] if SB.overlap(o.hole, q.hole, 0.15)]
    e = R_DUCT + 0.2
    if any(SB.overlap(i.hole, (DUCT_IN[1] - e, DUCT_IN[1] + e, DUCT_IN[2] - e, DUCT_IN[2] + e), 0.1)
           for i in ITEMS["right"]):
        bad.append("a window stands behind the duct")
    bad += RS.problems(FILTER_LADDER, "the filter's ladder", []) + FILTER_CAGE.problems("its cage")
    r = max(A_DECK / math.cos(math.pi / 8), 2.4)
    if CX - r < X1 or CX + r > XE or CY - r < 0.0:
        bad.append("the stack's platform leaves the plan or meets the house")
    return bad


def build_all():
    """Build every tier; the tier bookkeeping is asset_build's."""
    return BUILD.build_all(check_layout, build_lod)


# ===================================================================== facts
def facts():
    """The facts sidecar's per-asset half, in the build frame: two floors in
    the foot, inside the walls and less the shaft; above them is the boiler."""
    def door_(door_id, kind, name, main=False):
        i = next(i for i in ITEMS["front"] if i.name == name)
        return model_facts.wall_door(door_id, kind, *L.WALLS["front"][:2], i.s, 0.0, *i.size, main)
    t = 0.25
    area = (X1 - 2 * t) * (Y1 - Y0 - 2 * t) - (X1 - XS) * (YS - Y0)
    return {
        "hero": False, "dwellings": 0,
        "footprint": [w[k] for n, w in L.WALLS.items() for k in ((0, 1) if n == "front" else (0,))],
        "storeys": [(z, area) for z in L.FLOORS_Z],
        "doors": [door_("entrance", "entrance", "entry", True), door_("service", "vehicle", "sdoor")],
        "passages": [],
    }


if __name__ == "__main__":
    BUILD.main(build_all, facts)