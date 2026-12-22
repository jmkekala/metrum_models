# SPDX-License-Identifier: GPL-3.0-or-later

"""Deterministic rebuild of sellun_kuivaushalli, all four LOD tiers.

    blender --background source.blend --python build.py

builds, exports, renders preview.png and variants.png, and writes the facts
sidecar; `-- facts` and `-- variants` after it do one thing alone. Bake the
textures first (python3 facade_atlas.py export): the UVs index into the
atlas, and the renders read it.

A pulp mill's drying hall: a lower bale store towards the street, with the
loading doors, the entrance and the mill's sign, and the taller machine hall
behind it, with darker fields set back in its long walls and, on its roof, a
heat recovery box under three round exhaust ducts, a row of hoods and a plant
room. Build frame: x along the street front from its left end, y back from
the front plane, z up (facade_atlas.py); asset_build moves the pivot to the
plan's centre.

Construction. Both halls are one closed shell; everything else is a closed
solid of its own, GAP apart from it (mill_build). The entrance's canopy, the
pipes at the left and the hall's right and rear walls set the four sides of
the plan on every tier, the ducts the height.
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
PAINT = RS.Paint(L.ATLAS, strip=L.PIPE_STRIP)

X0, XS, X1, YF, YM, Y1 = L.X0, L.XS, L.X1, L.YF, L.YM, L.Y1
HS, HH = L.H_STORE, L.H_HALL
XE, YE = X1, Y1                                 # the plan's far sides
PARAPET, RIM = 0.35, 0.25                       # the roofs lie behind one, on every tier
ZS, ZH = HS - PARAPET, HH - PARAPET


def cut(level):
    """Openings are recessed on the close tiers and painted flush after."""
    return level < 2


# ================================================================ UV functions
def on(fr, f):
    """A mapping of the atlas over (s, z) as one over points on wall *fr*."""
    return lambda co: f(fr.s_of(co), co.z)


def far(fr, name):
    """Whole wall picture *name*."""
    x, y, _w, _h, p = L.R["far_" + name]
    base = L.Z_UPPER if name == "upper" else 0.0
    return lambda co: (x + fr.s_of(co) * p, y + (co.z - base) * p)


def felt(y0):
    """Roof felt, V back from *y0*; coarser along U than the walls, or its
    grain would draw out into streaks."""
    return lambda co: (co[0] * L.FELT_U, L.FELT_Y0 + (co[1] - y0) * L.FELT_P)


def sheet(fr, s0=0.0, shift=0):
    """The panels on a small house on the roof, a course from its foot."""
    return lambda z0: on(fr, L.panel_uv("field", s0, z0, shift))


# =================================================================== the halls
def item(name, s, z):
    depth = {"ldoor": L.LDOOR_D, "entry": L.ENTRY_D, "exit": L.EXIT_D, "win": L.WIN_D, "vent": L.VENT_D}[name]
    return Item(name, s, z, L.SIZES[name], depth, L.CASE_D if name == "ldoor" else L.CASE, name in L.DOORS,
                L.FLOORS.get(name))


ITEMS = {n: [item(*i) for i in w[5]] for n, w in L.WALLS.items()}
FRAMES = {n: Frame(*w[:2]) for n, w in L.WALLS.items()}


def field(S, name, level):
    """The darker field of wall *name*, set back between its jambs."""
    f0, f1 = L.WALLS[name][4]
    fr, d, z0, z1 = FRAMES[name], L.FIELD_D, L.FOOT, L.FIELD_TOP
    n = fr.n * d
    inner = Frame(fr.p0 - n, fr.p0 - n + fr.t * fr.L)
    for s in (f0, f1):
        S.rect(lambda o, z, s=s: fr.P(s, z, -o), 0.0, d, z0, z1, P("reveal"))
    for z, fn in ((z0, "edge"), (z1, "soffit")):
        S.rect(lambda s, o, z=z: fr.P(s, z, -o), f0, f1, 0.0, d, P(fn))
    if level > 2:
        S.rect(inner.P, f0, f1, z0, z1, far(inner, name))
    return inner


def outline(name):
    """Wall *name*'s outline; the one over the store ends on its roof."""
    fr, top = FRAMES[name], L.WALLS[name][3]
    if name != "upper":
        return SB.rect_poly((0.0, fr.L, 0.0, top))
    return [(0.0, HS), (RIM, HS), (RIM, ZS), (fr.L - RIM, ZS), (fr.L - RIM, HS), (fr.L, HS), (fr.L, top), (0.0, top)]


def wall(S, B, name, level):
    """Wall *name*: the foot with its doors, the panels and the flashing; on
    the farthest tier one picture round the set-back field."""
    _a, _b, off, top, fld, _i = L.WALLS[name]
    fr, items = FRAMES[name], ITEMS[name]
    inner = field(S, name, level) if fld else None
    if level > 2 and "far_" + name in L.R:
        S.add(fr.P, outline(name), far(fr, name),
              [SB.rect_poly((*fld, L.FOOT, L.FIELD_TOP))] if fld else [])
        return
    low = [i for i in items if i.z < L.FOOT]
    if name != "upper":
        line = [(0.0, 0.0)]
        for i in sorted((i for i in low if i.foot), key=lambda i: i.s):
            a0, a1, _b0, b1 = i.hole
            line += [(a0, 0.0), (a0, b1), (a1, b1), (a1, 0.0)]
        S.add(fr.P, line + [(fr.L, 0.0), (fr.L, L.FOOT), (0.0, L.FOOT)], on(fr, L.foot_uv(off)),
              [SB.rect_poly(i.hole) for i in low if not i.foot])
    outer, sunk = L.pieces(name)
    for f, group in ((fr, outer), (inner, sunk)):
        for (a, b, z0, z1), fn in group:
            line = SB.rect_poly((a, b, z0, z1))
            if name == "upper":
                line = outline(name)[:-2] + [(b, z1), (a, z1)]
            mine = [i for i in items if i.z > L.FOOT and a < i.s < b and z0 < i.z < z1]
            S.add(f.P, line, on(f, fn), [SB.rect_poly(i.hole) for i in mine])
            for i in mine:
                i.add(K, S, B, f, cut(level))
    S.rect(fr.P, 0.0, fr.L, top - L.COPING, top, P("edge"))
    for i in low:
        i.add(K, S, B, fr, cut(level))


def halls(level):
    """The bale store and the machine hall as one solid."""
    S, B = MB.Shell(), K.builder()
    for n in L.WALLS:
        wall(S, B, n, level)
    c = RIM
    S.rect(lambda x, y: (x, y, ZS), X0 + c, XS - c, YF + c, YM, felt(YF))
    m = (YM + Y1) / 2                           # the hall's felt in two halves, clear of the band's edges
    S.rect(lambda x, y: (x, y, ZH), X0 + c, X1 - c, YM + c, m, felt(YM - 0.8))
    S.rect(lambda x, y: (x, y, ZH), X0 + c, X1 - c, m, Y1 - c, felt(m - 0.8))
    ring = [(X0, YF), (XS, YF), (XS, YM), (XS - c, YM), (XS - c, YF + c), (X0 + c, YF + c), (X0 + c, YM), (X0, YM)]
    S.add(lambda x, y: (x, y, HS), ring, P("edge"))
    hole = SB.rect_poly((X0 + c, X1 - c, YM + c, Y1 - c))
    S.add(lambda x, y: (x, y, HH), [(X0, YM), (XS, YM), (X1, YM), (X1, Y1), (X0, Y1)], P("edge"), [hole])
    for line, z0, z1 in ((ring[3:7], ZS, HS), (hole + hole[:1], ZH, HH)):
        for a, b in zip(line, line[1:]):
            S.add(lambda t, z, a=a, b=b: (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, z),
                  [(0.0, z0), (1.0, z0), (1.0, z1), (0.0, z1)], P("reveal"))
    S.build(B)
    SB.close_solid(B, P("conc"), count=1)
    B.bm.normal_update()                        # or the triangulation folds the L-shaped floor over itself
    return B


# ================================================================ on the front
def front(level):
    """The sign, the canopy, the lamps and the bumpers by the loading doors."""
    yb = YF - GAP
    w, h = L.SIGN
    fr = Frame((X0, YF - 0.16), (XS, YF - 0.16))
    a = X0 + L.SIGN_S - w / 2
    out = [K.box(a, a + w, YF - 0.16, yb, L.SIGN_Z, L.SIGN_Z + h,
                 [K.region(fr, "sign", L.SIGN_S - w / 2, L.SIGN_Z)] + [P("edge")] * 3, P("edge"), P("soffit"))]
    s0, s1, z0, z1 = L.CANOPY
    out.append(K.box(X0 + s0, X0 + s1, 0.0, yb, z0, z1, P("edge"), P("edge"), P("soffit")))
    if level == 3:
        return out
    m = X0 + (s0 + s1) / 2
    out.append(K.box(m - 0.3, m + 0.3, 0.16, 0.36, z0 - 0.08, z0 - GAP, P("lamp"), P("edge"), P("lamp")))
    lamp = [P("lamp")] + [P("edge")] * 3
    for s0, s1, z0, z1 in L.LAMPS:
        out.append(K.box(X0 + s0, X0 + s1, yb - 0.2, yb, z0, z1, lamp, P("edge"), P("lamp")))
    s0, s1, z0, z1 = L.SIDE_LAMP
    side = [P("edge"), P("lamp"), P("edge"), P("edge")]
    out.append(K.box(XS + GAP, XS + 0.2, YF + s0, YF + s1, z0, z1, side, P("edge"), P("lamp")))
    for s in L.LOADING:                         # rubber blocks at a load bed's height
        for q in (s - 1.78, s + 1.78):
            out.append(K.box(X0 + q - 0.13, X0 + q + 0.13, yb - 0.16, yb, 0.70, 1.30, P("rubber")))
    return out


# ================================================================= on the roof
RECOVERY = (2.6, 13.2, 14.4, 17.2, 1.0)         # the heat recovery box: x, x, y, y, height
DUCTS, DUCT_Y, R_DUCT = (4.5, 7.9, 11.3), 15.8, 0.68
Z_TOP, FLUE = 15.4, 1.0
SIDES = (20, 14, 10, 8)
HOODS = (15.0, 19.0, 23.0, 27.0)                # their near sides
HOOD = (16.4, 19.2, 2.2, 1.15)                  # x, x, depth, height
PLANT = (3.2, 9.6, 23.6, 28.4, 2.3)             # the plant room


def house(x0, x1, y0, y1, h, shift=0):
    """A panelled box on the hall's roof."""
    z0, z1 = ZH + GAP, ZH + h
    S = MB.Shell()
    for i, (a, b) in enumerate(SB.edges([(x0, y0), (x1, y0), (x1, y1), (x0, y1)])):
        fr = Frame(a, b)
        S.rect(fr.P, 0.0, fr.L, z0, z1, sheet(fr, 3.0 * i, shift)(ZH))
    for z, fn in ((z0, "conc"), (z1, "roof")):
        S.rect(lambda x, y, z=z: (x, y, z), x0, x1, y0, y1, P(fn))
    return S.build(K.builder())


def duct(x, level):
    """An upright exhaust duct, open at the top round a dark flue."""
    n, z0 = SIDES[level], ZH + RECOVERY[4] + GAP
    u, v, _w, h, p = L.R["duct"]
    skin = ("wrap", lambda t, z: (u + (z - Z_TOP + L.DUCT_H) * p, v + L.there_and_back(t) * h))
    r, ri = true_r(R_DUCT, n), true_r(R_DUCT - 0.10, n)
    rings, skins = [(r, z0)], []
    if level < 2:                               # a collar at the foot and one at the mouth
        k, q = true_r(R_DUCT + 0.12, n), true_r(R_DUCT + 0.05, n)
        rings = [(k, z0), (k, z0 + 0.12), (r, z0 + 0.12), (r, Z_TOP - 0.16), (q, Z_TOP - 0.16), (q, Z_TOP)]
        skins = [P("edge"), P("edge"), skin, P("cladd"), P("clad")]
    else:
        rings, skins = [(r, z0), (r, Z_TOP)], [skin]
    return K.turned(x, DUCT_Y, rings + [(ri, Z_TOP), (ri, Z_TOP - FLUE)], n, skins + [P("clad"), P("dark")],
                    P("dark"), P("conc"))


def hood(y, level):
    """A roof hood: louvred sides under a flat cap that stands out."""
    x0, x1, d, h = HOOD
    z0, z1 = ZH + GAP, ZH + h
    u, v, w, _h, p = L.R["hood"]
    sides = []
    for a, b in SB.edges([(x0, y), (x1, y), (x1, y + d), (x0, y + d)]):
        fr = Frame(a, b)
        sides.append(lambda co, fr=fr: (u + fr.s_of(co) / fr.L * w, v + (co.z - ZH) * (0.90 * p)))
    out = [K.box(x0, x1, y, y + d, z0, z1, sides, P("clad"), P("conc"))]
    if level < 3:
        e = 0.22
        out.append(K.box(x0 - e, x1 + e, y - e, y + d + e, z1 + GAP, z1 + 0.14, P("edge"), P("clad"), P("soffit")))
    return out


def trunks(level):
    """The ducts lying on the roof: from the plant room and from the first
    hood into the heat recovery box."""
    z, n = ZH + 0.62, (12, 8, 6, 5)[level]
    x0, x1, y0, y1, _h = RECOVERY
    out = [K.pipe([(x, y1 + GAP, z), (x, PLANT[2] - GAP, z)], true_r(0.42, n), n, P("clad"))
           for x in (4.6, 7.4)]
    out.append(K.pipe([(x1 + GAP, DUCT_Y, z), (HOOD[0] - GAP, DUCT_Y, z)], true_r(0.42, n), n, P("clad")))
    if level < 2:                               # their saddles
        for x in (4.6, 7.4):
            out.append(K.box(x - 0.3, x + 0.3, 20.2, 20.5, ZH + GAP, z - true_r(0.42, n) - GAP,
                             P("steel")))
    return out


def roof(level):
    out = [house(*RECOVERY), house(*PLANT, 1)]
    out += [duct(x, level) for x in DUCTS] + trunks(level)
    for y in HOODS:
        out += hood(y, level)
    if level < 3:                               # two small fans on the plant room
        z, n = ZH + PLANT[4] + GAP, (12, 8, 6)[level]
        for x in (4.9, 7.9):
            out.append(K.turned(x, 26.0, [(true_r(0.55, n), z), (true_r(0.55, n), z + 0.45)], n, [P("cab")],
                                P("dark"), P("cab"), smooth=False))
    return out


# =============================================================== the pipe entry
PIPE_Z, PIPE_Y = 9.6, 13.6                      # high at the left wall's front end
PIPES = ((-0.62, 0.30), (0.08, 0.20), (0.58, 0.14))     # from its middle, radius


def pipe_entry(level):
    """The pipes' way in: a plate on the wall and stubs that end, closed, on
    the plan's left side, where a rack may take them on."""
    xb = X0 - GAP
    if level == 3:
        return [K.box(0.0, xb, PIPE_Y - 0.92, PIPE_Y + 0.72, PIPE_Z - 0.30, PIPE_Z + 0.30, P("clad"))]
    out = [K.box(xb - 0.06, xb, PIPE_Y - 1.1, PIPE_Y + 0.9, PIPE_Z - 0.5, PIPE_Z + 0.5, P("steeld"))]
    n = (12, 8, 6)[level]
    for d, r in PIPES:
        out.append(K.pipe([(xb - 0.06 - GAP, PIPE_Y + d, PIPE_Z), (0.0, PIPE_Y + d, PIPE_Z)], r, n, P("clad")))
    return out


# ================================================================== the ladders
LADDER = RS.WallLadder(RS.Eave((XS, YF), (XS, YM), HS, 0.0, HS, 0.0), 10.4, lean=True)
UPPER = RS.WallLadder(RS.Eave((X0, YM), (XS, YM), HH, 0.0, HH, 0.0), 20.4, foot=ZS + GAP, lean=True)
# rungs and brackets, their form, and the cage's hoops a tier; then bare rails and the cage's back
KIT_MODES = ((1, True), (2, True), (4, False), (None, False))
HOOPS = (1, 2, 4, None)
CAGE = RS.Cage(LADDER, modes=HOOPS)


# ================================================================== assembly
def build_lod(level):
    groups = {"halls": [halls(level)], "front": front(level), "roof": roof(level), "pipes": pipe_entry(level)}
    kit = RS.solids([LADDER, CAGE, UPPER], level, PAINT, modes=KIT_MODES)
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
            if o.hole != L.hole(*L.WALLS[name][5][i]):
                bad.append("%s: the far picture and the mesh place %s apart" % (name, o.name))
            bad += ["%s: %s and %s are within 0.15 m" % (name, o.name, q.name)
                    for q in items[i + 1:] if SB.overlap(o.hole, q.hole, 0.15)]
    side = [(i.name, *i.hole[:2]) for i in ITEMS["sright"]]
    bad += RS.problems(LADDER, "the ladder", side) + RS.problems(CAGE, "its cage", side)
    bad += RS.problems(UPPER, "the upper ladder", [(i.name, *i.hole[:2]) for i in ITEMS["upper"]])
    if XS + max(o for _a, o in CAGE.hoop_path()) + 0.05 > XE:
        bad.append("the ladder's cage leaves the plan")
    if RECOVERY[3] > PLANT[2] or HOODS[-1] + HOOD[2] + 0.22 > Y1 - RIM:
        bad.append("the roof's plant does not fit")
    return bad


def build_all():
    """Build every tier; the tier bookkeeping is asset_build's."""
    return BUILD.build_all(check_layout, build_lod)


# ===================================================================== facts
def facts():
    """The facts sidecar's per-asset half, in the build frame: one floor on
    the ground through both halls, inside the walls."""
    def door_(door_id, kind, wall_, i, main=False):
        return model_facts.wall_door(door_id, kind, *L.WALLS[wall_][:2], i.s, 0.0, *i.size, main)
    t = 0.25
    area = (XS - X0 - 2 * t) * (YM - YF - t) + (X1 - X0 - 2 * t) * (Y1 - YM - t)
    by = {(n, i.name): i for n, items in ITEMS.items() for i in items}
    doors = [door_("entrance", "entrance", "front", by["front", "entry"], True)]
    doors += [door_("loading_%d" % (k + 1), "vehicle", "front", i)
              for k, i in enumerate(i for i in ITEMS["front"] if i.name == "ldoor")]
    doors += [door_("service_right", "service", "sright", by["sright", "exit"]),
              door_("service_rear", "service", "rear", by["rear", "exit"])]
    return {
        "hero": False, "dwellings": 0,
        "footprint": [(X0, YF), (XS, YF), (XS, YM), (X1, YM), (X1, Y1), (X0, Y1)],
        "storeys": [(0.0, area)], "doors": doors, "passages": [],
    }


if __name__ == "__main__":
    BUILD.main(build_all, facts)
