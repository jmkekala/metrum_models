# SPDX-License-Identifier: GPL-3.0-or-later

"""Deterministic rebuild of saha_peltihalli, all four LOD tiers.

    blender --background source.blend --python build.py

builds, exports, renders preview.png and variants.png, and writes the facts
sidecar; `-- facts` and `-- variants` after it do one thing alone. Bake the
textures first (python3 facade_atlas.py export): the UVs index into the
atlas, and the renders read it.

A sawmill's saw hall: tall ribbed sheet on a concrete foot, a very flat gable
roof with its ridge along the front, an inlet box where the logs come in and
the sign over it. Build frame: x along the front from its left end, y back
from the front plane, z up (facade_atlas.py); asset_build moves the pivot to
the plan's centre.

Construction. Disjoint closed solids in one mesh, GAP apart (mill_build). The
walls with their lid are one solid, built face by face. The entrance's
canopy, the inlet box, the conveyor's collar with the roof's edge, and the
ladder's cage set the four sides of the plan on every tier.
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
import downpipes as DP  # noqa: E402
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

XE, YE = 38.0, 17.2                             # the plan's far sides
EAVE, RAKE, T_ROOF, TAN = 0.25, 0.30, 0.28, 1.0 / 12.0
CAGE = 0.12 + RS.CAGE_OUT + RS.CAGE_R + RS.STRAP_T      # the ladder's cage past the eave
X0, X1, Y0, Y1 = 1.0, XE - RAKE, 0.6, YE - EAVE - CAGE  # the outer walls
YM = (Y0 + Y1) / 2.0
ZB, C = L.Z_BASE, 0.16                          # the sheet's foot, the corner flashings
Z_EAVE = 9.0                                    # the roof's top at its edge
J0 = 1.35                                       # a joint between two 4 m panels, on the front


def mod(k):
    """The middle of the front's panel *k*, 0..8, from the left."""
    return J0 + L.MODULE * (k + 0.5)


def roof_z(y):
    """The roof's top at depth *y*."""
    return Z_EAVE + (min(y - Y0, Y1 - y) + EAVE) * TAN


def lid_z(y):
    """The walls' top there, just under the roof."""
    return roof_z(y) - T_ROOF - GAP


def cut(level):
    """Openings are recessed on the close tiers and painted flush after."""
    return level < 2


# ================================================================= the walls
FRONT, RIGHT = Frame((X0, Y0), (X1, Y0)), Frame((X1, Y0), (X1, Y1))
REAR, LEFT = Frame((X1, Y1), (X0, Y1)), Frame((X0, Y1), (X0, Y0))
Z_STAFF = 3.3                                   # the upper floor
WIN_LOW, WIN_HIGH, STRIP_Z = 1.1, Z_STAFF + 0.9, 6.7


def win(s, z):
    return Item("win", s, z, L.WIN, L.WIN_D, L.CASE)


def strip(s):
    return Item("strip", s, STRIP_Z, L.STRIP, L.WIN_D, L.CASE)


def door(name, s, sz, depth, case):
    return Item(name, s, 0.0, sz, depth, case, True, L.FLOORS[name])


fx, rx, ly = (lambda x: x - X0), (lambda x: X1 - x), (lambda y: Y1 - y)
GDOOR = door("gdoor", fx(35.0), L.GDOOR, L.GDOOR_D, L.CASE_D)
ENTRY = door("entry", ly(YM), L.ENTRY, L.ENTRY_D, L.CASE)
EXIT = door("exit", rx(mod(4)), L.EXIT, L.EXIT_D, L.CASE)
SIGN = Item("sign", fx(J0 + 6 * L.MODULE), L.BAND[1], L.SIGN, 0.0, 0.0)
# wall -> (frame, its start on the bands so that a joint falls on U 0, items)
WALLS = {
    "front": (FRONT, X0 - J0, [GDOOR, SIGN] + [strip(fx(J0 + L.MODULE * k)) for k in (2, 4, 8)]
              + [win(fx(x), z) for x in (mod(0), 7.0) for z in (WIN_LOW, WIN_HIGH)]
              + [win(fx(mod(k)), WIN_HIGH) for k in (3, 4, 5, 6)]),
    "right": (RIGHT, 6.0 - (YM - Y0), [strip(YM - Y0)]),
    "rear": (REAR, X0 - J0, [EXIT] + [strip(rx(J0 + L.MODULE * k)) for k in (2, 4, 6)]
             + [win(rx(mod(0)), z) for z in (WIN_LOW, WIN_HIGH)]),
    "left": (LEFT, 6.0 - (YM - Y0), [ENTRY] + [win(ly(YM + d), WIN_LOW) for d in (-4.0, 4.0)]
             + [win(ly(YM + d), WIN_HIGH) for d in (-4.0, 0.0, 4.0)]),
}


def bands(fr, u):
    """The concrete's and the sheet's UVs on wall *fr*, from *u* metres on."""
    return (lambda co: ((fr.s_of(co) + u) * L.PPM, L.CONC_Y0 + co.z * L.PPM),
            lambda co: ((fr.s_of(co) + u) * L.PPM, L.SHEET_Y0 + (co.z - ZB) * L.SHEET_P))


def walls(level):
    """The walls, their lid under the roof and the floor, as one solid."""
    S, B = MB.Shell(), K.builder()
    for name, (fr, u, items) in WALLS.items():
        ln, gable = fr.L, name in ("left", "right")

        def top(s):
            return lid_z(fr.xy(s)[1])

        conc, sheet = bands(fr, u)
        for i in items:
            i.add(K, S, B, fr, cut(level))
        low = sorted((i for i in items if i.foot), key=lambda i: i.s)
        ends = [0.0] + [q for i in low for q in i.hole[:2]] + [ln]
        line = [(C, ZB)]
        for a, b in zip(ends[::2], ends[1::2]):
            S.rect(fr.P, a, b, 0.0, ZB, conc)
        for i in low:
            a0, a1, _b0, b1 = i.hole
            line += [(a0, ZB), (a0, b1), (a1, b1), (a1, ZB)]
        for a, b in ((0.0, C), (ln - C, ln)):
            S.add(fr.P, [(a, ZB), (b, ZB), (b, top(b)), (a, top(a))], P("edge"))
        peak = [(ln / 2.0, top(ln / 2.0))] if gable else []
        S.add(fr.P, line + [(ln - C, ZB), (ln - C, top(ln - C))] + peak + [(C, top(C))], sheet,
              [SB.rect_poly(i.hole) for i in items if not i.foot])
    for a, b in ((Y0, YM), (YM, Y1)):
        S.rect(lambda x, y: (x, y, lid_z(y)), X0, X1, a, b, P("dark"))
    S.build(B)
    SB.close_solid(B, P("conc"), count=1)
    return B


def roof():
    """The felted slab with its pale edges."""
    a, b, x0 = Y0 - EAVE, Y1 + EAVE, X0 - RAKE

    def z(y):
        return Z_EAVE + (min(y - a, b - y)) * TAN
    t = T_ROOF
    ring = [(a, z(a) - t), (YM, z(YM) - t), (b, z(b) - t), (b, z(b)), (YM, z(YM)), (a, z(a))]

    def felt(co):
        return ((co[0] - J0) * L.PPM, L.ROOF_Y0 + min(co[1] - a, b - co[1]) * L.ROOF_P / 0.99655)
    so, e = P("soffit"), P("edge")
    return K.extrude(ring, lambda q, zz, x: (x, q, zz), x0, XE, [so, so, e, felt, felt, e], e)


# ============================================================== what it meets
INLET = (9.0, 13.0, 2.6, 5.2)                   # the wood's way in: the neighbour's opening
CONV = (14.9, 16.1, 6.5, 7.9)                   # the chip conveyor's way out: y, z on x = XE


def inlet():
    """The box round the logs' way in, on the front plane."""
    w = 0.05                                    # wider than the opening it takes
    a, b, lo, hi = INLET[0] - w, INLET[1] + w, INLET[2] - w, INLET[3] + w
    return K.mouth(Frame((0.0, 0.0), (XE, 0.0)), a, b, lo, hi, 0.28, Y0 - GAP)


def collar():
    """The collar round the conveyor's way out, on the right-hand plane."""
    y0, y1, z0, z1 = CONV
    return K.mouth(Frame((XE, 0.0), (XE, YE)), y0, y1, z0, z1, 0.07, RAKE - GAP)


# =============================================================== small things
FANS = (6.0, 14.5, 23.0, 31.5)
FAN_Y = YM + 1.2


def fans(level):
    out = []
    x, y, w, h, p = L.R["fan"]

    def side(z0):
        return lambda co: (x + 2 + ((co[0] + co[1]) % 0.9) * p, y + 1 + (co[2] - z0) * p)
    zb = roof_z(FAN_Y - 0.5) + GAP              # over the slab along its upper edge
    for q in FANS:
        if level < 3:                           # a sloping kerb, a louvred drum, a flat hood
            ring = [(FAN_Y - 0.45, roof_z(FAN_Y - 0.45) + GAP), (FAN_Y + 0.45, roof_z(FAN_Y + 0.45) + GAP),
                    (FAN_Y + 0.45, zb + 0.22), (FAN_Y - 0.45, zb + 0.22)]
            out.append(K.extrude(ring, lambda a, z, s: (s, a, z), q - 0.45, q + 0.45, P("cab"), P("cab")))
            n = (10, 6, 6)[level]
            z = zb + 0.22 + GAP
            out.append(K.drum(q, FAN_Y, [(0.38, z), (0.38, z + 0.5)], n, side(z), P("cab")))
            out.append(K.drum(q, FAN_Y, [(0.55, z + 0.5 + GAP), (0.55, z + 0.56), (0.30, z + 0.66)], n,
                              P("cab"), P("cab")))
        else:
            r = 0.42
            ring = [(FAN_Y - r, roof_z(FAN_Y - r) + GAP), (FAN_Y + r, roof_z(FAN_Y + r) + GAP),
                    (FAN_Y + r, zb + 0.86), (FAN_Y - r, zb + 0.86)]
            c = P("cab")
            sd = lambda co: side(roof_z(FAN_Y) + 0.2)((co[0], co[1], min(co[2], zb + 0.7)))  # noqa: E731
            out.append(K.extrude(ring, lambda a, z, s: (s, a, z), q - r, q + r, [c, sd, c, sd], sd))
    return out


CANOPY = (YM - 1.1, YM + 1.1, 2.45)


def fittings(level):
    """The entrance's canopy, and the lamp over the goods door."""
    a, b, z = CANOPY
    xb = X0 - GAP
    ring = [(0.0, z), (xb, z), (xb, z + 0.26), (0.0, z + 0.14)]
    out = [K.extrude(ring, lambda x, zz, y: (x, y, zz), a, b,
                     [P("soffit"), P("dark"), P("steeld"), P("edge")], P("edge"))]
    x, yb, z = GDOOR.s + X0, Y0 - GAP, 4.62
    if level < 3:
        out.append(K.box(x - 0.45, x + 0.45, yb - 0.22, yb, z, z + 0.16,
                         [P("lamp"), P("edge"), P("edge"), P("edge")], P("edge"), P("lamp")))
    else:
        out.append(K.extrude([(yb - 0.2, z), (yb, z), (yb, z + 0.18)], lambda q, zz, u: (u, q, zz),
                             x - 0.45, x + 0.45, P("lamp"), P("edge")))
    return out


PIPES = [(FRONT, fx(x)) for x in (J0, J0 + 20.0, J0 + 36.0)] + [(REAR, rx(x)) for x in (J0, J0 + 20.0, J0 + 36.0)]


def pipe(p):
    """A downpipe that stops just under the soffit: a closed solid apart."""
    fr, s = p

    def under(out):
        return roof_z(Y0 - out) - T_ROOF - DP.BURY - 0.025
    return DP.Pipe(fr.xy(0), fr.xy(fr.L), s, under, outlet=DP.outlet(EAVE))


LADDER = RS.WallLadder(RS.Eave((X1, Y1), (X0, Y1), lid_z(Y1), EAVE, Z_EAVE, TAN), rx(J0 + 30.0), lean=True)
CAGED = RS.Cage(LADDER)
PAINT = RS.Paint(L.ATLAS, strip=L.PIPE_STRIP)


# ================================================================== assembly
def build_lod(level):
    parts = [walls(level), roof(), inlet(), collar()] + fans(level) + fittings(level)
    parts += [B for B, _n in DP.solids([pipe(p) for p in PIPES], *DP.MODES[level], L.PIPE_STRIP, L.ATLAS)]
    if os.environ.get("TRIS"):
        print("TRIS", level, [sum(len(f.verts) - 2 for f in B.bm.faces) for B in parts])
    return MB.assemble("%s_LOD%d" % (L.ASSET, level), parts,
                       RS.solids([LADDER, CAGED], level, PAINT, extents=True))


# ==================================================================== checks
def check_layout():
    """What has to agree before any geometry is worth looking at."""
    bad = []
    if abs((J0 - X0) - (X1 - J0 - 9 * L.MODULE)) > 1e-6:
        bad.append("the nine panels are not centred on the front")
    if lid_z(YM) > L.Z_TOP or abs(((Y1 + EAVE - YM) ** 2 * (1 + TAN ** 2)) ** 0.5 - L.SLOPE) > 0.02:
        bad.append("the atlas's gable or slope is not the roof's (%.3f)" % (Y1 + EAVE - YM))
    for name, (fr, _u, items) in WALLS.items():
        for i, o in enumerate(items):
            if o.hole[0] < C or o.hole[1] > fr.L - C or o.hole[3] > lid_z(Y0) - 0.2:
                bad.append("%s: %s leaves its wall" % (name, o.name))
            if o.floor:
                bad += DF.problems(o.floor, o.name, o.rect, o.depth)
            bad += ["%s: %s and %s are within 0.15 m" % (name, o.name, q.name)
                    for q in items[i + 1:] if SB.overlap(o.hole, q.hole, 0.15)]
    a, b = fx(INLET[0]) - 0.33, fx(INLET[1]) + 0.33
    spans = {id(FRONT): [("inlet", a, b)], id(REAR): []}
    for name in ("front", "rear"):
        fr, _u, items = WALLS[name]
        spans[id(fr)] += [(i.name, *(i.rect[:2] if i.depth else i.hole[:2])) for i in items]
        bad += ["%s meets the inlet box" % i.name for i in items if name == "front"
                and SB.overlap(i.hole, (a, b, INLET[2] - 0.33, INLET[3] + 0.33))]
    for k, p in enumerate(PIPES):
        bad += DP.problems(pipe(p), "downpipe %d" % k, spans[id(p[0])])
    rear = spans[id(REAR)] + [("downpipe", s - DP.A, s + DP.A) for fr, s in PIPES if fr is REAR]
    bad += RS.problems(LADDER, "the wall ladder", rear) + RS.problems(CAGED, "its cage", rear)
    if CONV[1] + 0.07 > Y1 + 1e-6:
        bad.append("the conveyor's collar passes the rear corner")
    return bad


def build_all():
    """Build every tier; the tier bookkeeping is asset_build's."""
    return BUILD.build_all(check_layout, build_lod)


# ===================================================================== facts
SAW_END = J0 + 7 * L.MODULE                     # the saw floor stops at the goods bay


def facts():
    """The facts sidecar's per-asset half, in the build frame. Two storeys:
    the ground floor, and the saw level at 3.3 m, which runs on from the
    staff rooms' upper floor to the goods bay; that is open to the roof."""
    def door_(door_id, kind, fr, item, main=False):
        return model_facts.wall_door(door_id, kind, fr.xy(0), fr.xy(fr.L), item.s, 0.0, *item.size, main)
    t = 0.2
    deep = Y1 - Y0 - 2 * t
    return {
        "hero": False, "dwellings": 0,
        "footprint": [(X0, Y0), (X1, Y0), (X1, Y1), (X0, Y1)],
        "storeys": [(0.0, (X1 - X0 - 2 * t) * deep), (Z_STAFF, (SAW_END - X0 - t) * deep)],
        "doors": [door_("staff", "entrance", LEFT, ENTRY, True), door_("goods", "vehicle", FRONT, GDOOR),
                  door_("exit", "service", REAR, EXIT)],
        "passages": [],
    }


if __name__ == "__main__":
    BUILD.main(build_all, facts)
