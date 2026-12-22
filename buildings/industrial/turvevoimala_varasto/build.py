# SPDX-License-Identifier: GPL-3.0-or-later

"""Deterministic rebuild of turvevoimala_varasto, all four LOD tiers.

    blender --background source.blend --python build.py

builds, exports, renders preview.png and variants.png, and writes the facts
sidecar; `-- facts` and `-- variants` after it do one thing alone. Bake the
textures first (python3 facade_atlas.py export): the UVs index into the
atlas, and the renders read it.

The A-frame fuel store of a peat-fired plant: a low concrete wall, two sheet
slopes at 45 degrees and, along the ridge, a housing that is the conveyor
galleries' own section (scripts/turve_silta.py), so that a gallery meets it
face to face at either gable. Build frame: x along the store, y back, z up,
the origin on the ground at the plan's centre (facade_atlas.py), which is the
pivot.

Construction. The roof is one closed solid: the housing's sides, top and ends
stand on the slopes, open below, and the slab's faces close it. The walls and
their lid are another, GAP under it. What stands against them is closed solids
of its own (mill_build). The housing's and the roof's ends set the plan's
length on every tier, the basement louvres and the wall ladder its depth.
"""

import importlib
import math
import os
import sys

from mathutils import Matrix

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
XE, YE, XW, YW, YR = L.XE, L.YE, L.XW, L.YW, L.YR
HALF, FLOOR = L.TS.HALF, L.TS.HIGH              # the housing's half width and its underside
FLAT = FLOOR - L.T_ROOF                         # the roof's underside below the housing


def roof_z(y):
    """The slopes' top at *y*."""
    return L.RIDGE - abs(y)


def lid_z(y):
    """The walls' top there, just under the roof."""
    return min(roof_z(y) - L.T_ROOF, FLAT) - GAP


# ================================================================== the roof
def roof():
    """The housing and the two slopes it stands on, as one solid."""
    S, t = MB.Shell(), L.T_ROOF
    L.SEC.faces(S, lambda x: FLOOR, bottom=None)
    r2 = 2 ** 0.5
    for s in (-1, 1):
        def sheet(co, s=s):                     # the rear one turned half round, not mirrored
            return (XE - s * co[0]) * L.SLOPE_U, L.SLOPE_Y + (YR - abs(co[1])) * r2 * L.SLOPE_V
        S.rect(lambda x, y, s=s: (x, s * y, roof_z(y)), -XE, XE, HALF, YR, sheet)
        S.rect(lambda x, y, s=s: (x, s * y, roof_z(y) - t), -XE, XE, HALF, YR, P("soffit"))
        S.rect(lambda x, z, s=s: (x, s * YR, z), -XE, XE, roof_z(YR) - t, roof_z(YR), P("edge"))
    S.rect(lambda x, y: (x, y, FLAT), -XE, XE, -HALF, HALF, P("soffit"))
    for x in (-XE, XE):
        line = [(-YR, roof_z(YR) - t), (-HALF, FLAT), (HALF, FLAT), (YR, roof_z(YR) - t), (YR, roof_z(YR)),
                (HALF, FLOOR), (-HALF, FLOOR), (-YR, roof_z(YR))]
        S.add(lambda y, z, x=x: (x, y, z), line, P("edge"))
    return S.build(K.builder())


# ================================================================= the walls
class Opening(Item):
    """An Item whose reveal, where it stands on the ground, takes the strip of
    its picture's casing beside it, so that the peat runs on round the jamb."""

    def add(self, k, S, B, fr, cut):
        if not (cut and self.foot):
            return super().add(k, S, B, fr, cut)
        a0, a1, b0, b1 = self.hole
        s0, s1, _z0, z1 = self.rect
        fn = k.region(fr, self.name, a0, b0)
        x, y, _w, _h, p = L.R[self.name]
        S.add(fr.P, [(a0, b0)] + DF.notch(self.rect) + [(a1, b0), (a1, b1), (a0, b1)], fn)

        def jamb(co):
            return x + 0.5 * (s0 - a0) * p, y + co[2] * p
        DF.recess(B, fr, self.rect, 0.0, -self.depth, None, [jamb, jamb, k.P("reveal"), jamb], self.floor)
        B.face([fr.P(s, z, -self.depth) for s, z in SB.rect_poly((s0, s1, DF.T, z1))], fn)


WALLS = {n: Frame(*w[:2]) for n, w in L.WALLS.items()}


def item(wall, name, y, z):
    return Opening(name, y + YW if wall == "right" else YW - y, z, L.SIZES[name], L.DEPTH[name], L.CASES.get(name, L.CASE),
                   name in L.DOORS, L.FLOORS.get(name))


ITEMS = {n: [item(n, *i) for i in w[3]] for n, w in L.WALLS.items()}


def cut(level, i):
    """Whether opening *i* stands back from its wall: all on the close tiers,
    the vehicle door, whose shadow still tells, on LOD2."""
    return level < 2 or level == 2 and i.name == "gate"


COURSES = [L.FOOT_H]                            # the heights at which a gable's sheets lap
while COURSES[-1] + L.COURSE[1] - L.COURSE[0] < lid_z(0.0):
    COURSES.append(COURSES[-1] + L.COURSE[1] - L.COURSE[0])


def gable_bands():
    """A gable's level bands: (bottom, top, (offset along the band, the row
    of its bottom)); the foot's own picture, then courses of plain sheet."""
    tops = COURSES[1:] + [lid_z(0.0)]
    out = [(0.0, L.FOOT_H, None)]
    for i, (a, b) in enumerate(zip(COURSES, tops)):
        out.append((a, b, (5.0 * i + 3.0, L.TOP_Y + L.COURSE[0] * L.PPM)))
    return out


def reach(z):
    """How far from the middle a gable goes at height *z*."""
    return min(YW, L.RIDGE - L.T_ROOF - GAP - z)


def gable(S, fr, name, off):
    """A gable's sheet round its openings, band by band."""
    m = fr.L / 2.0
    holes = [i.hole for i in ITEMS[name]]
    for a, b, course in gable_bands():
        def fn(co, a=a, course=course):
            if course is None:
                return (fr.s_of(co) + off) * L.PPM, L.FOOT_Y + co[2] * L.PPM
            return (fr.s_of(co) + off + course[0]) * L.PPM, course[1] + (co[2] - a) * L.PPM
        here = sorted(q for q in holes if q[2] < b - 1e-6 and q[3] > a + 1e-6)
        through = [q for q in here if q[2] <= a and q[3] >= b]
        cuts = [m - reach(a)] + [v for q in through for v in q[:2]] + [m + reach(a)]
        for s0, s1 in zip(cuts[::2], cuts[1::2]):
            part = [q for q in here if s0 < (q[0] + q[1]) / 2 < s1 and q not in through]
            line = [(s0, a)]
            for q in part:
                if q[2] <= a:                   # it stands on the band's foot
                    line += [(q[0], a), (q[0], q[3]), (q[1], q[3]), (q[1], a)]
            line.append((s1, a))
            left, right = s0 == cuts[0], s1 == cuts[-1]
            kink = L.RIDGE - L.T_ROOF - GAP - YW    # where the wall's end meets the slope
            if right:
                line += ([(m + YW, kink)] if a < kink < b else []) + [(m + reach(b), b)]
            else:
                line.append((s1, b))
            for q in reversed(part):
                if q[2] > a and q[3] >= b:
                    line += [(q[1], b), (q[1], q[2]), (q[0], q[2]), (q[0], b)]
            if left:
                line += [(m - reach(b), b)] + ([(m - YW, kink)] if a < kink < b else [])
            else:
                line.append((s0, b))
            S.add(fr.P, line, fn, [SB.rect_poly(q) for q in part if q[2] > a and q[3] < b])


def walls(level):
    """The four walls, their lid under the roof and the floor, as one solid."""
    S, B = MB.Shell(), K.builder()
    for name, fr in WALLS.items():
        off = L.WALLS[name][2]
        for i in ITEMS[name]:
            i.add(K, S, B, fr, cut(level, i))
        if name in ("left", "right"):
            gable(S, fr, name, off)
        else:
            S.rect(fr.P, 0.0, fr.L, 0.0, lid_z(YW), lambda co, fr=fr, off=off: (
                (fr.s_of(co) + off) * L.PPM, L.FOOT_Y + co[2] * L.PPM))
    for a, b in ((-YW, -HALF), (-HALF, HALF), (HALF, YW)):
        S.rect(lambda x, y: (x, y, lid_z(y)), -XW, XW, a, b, P("dark"))
    S.build(B)
    SB.close_solid(B, P("conc"), count=1)
    return B


# ============================================================ the wall's foot
PIERS = (-12.5, -7.5, -2.5, 2.5, 7.5, 12.5)
PIER_FOOT, PIER_HEAD = 0.30, 0.16               # how far a pier stands out, below and above
WELLS = (-10.0, -5.0, 5.0, 10.0)
WELL_TOP = 1.10                                 # where its lid meets the wall


def piers():
    """Shallow buttresses on both long walls, leaning in a little."""
    out, (w, h) = [], L.PIER
    x0, y0, _w, _h, p = L.R["pier"]
    for s in (-1, 1):
        for x in PIERS:
            def front(co, x=x):
                return x0 + (co[0] - x + w / 2) * p, y0 + co[2] * p

            def cheek(co):
                return x0 + (abs(co[1]) - YW) * p, y0 + co[2] * p
            ring = [(GAP, 0.0), (PIER_FOOT, 0.0), (PIER_HEAD, h), (GAP, h)]
            out.append(K.extrude(ring, lambda q, z, a, s=s: (a, s * (YW + q), z), x - w / 2, x + w / 2,
                                 [P("conc"), front, P("conct"), P("conc")], cheek))
    return out


def wells():
    """The screw basement's air: louvres in concrete upstands on the front,
    each under a sloping steel lid. Their faces set the plan's front."""
    out, (w, h), d = [], L.WELL, YE - YW
    x0, y0, _w, _h, p = L.R["well"]
    for x in WELLS:
        def face(co, x=x):
            return x0 + (co[0] - x + w / 2) * p, y0 + co[2] * p
        ring = [(GAP, 0.0), (d, 0.0), (d, h), (GAP, WELL_TOP)]
        out.append(K.extrude(ring, lambda q, z, a: (a, -YW - q, z), x - w / 2, x + w / 2,
                             [P("conc"), face, P("zinc"), P("conc")], P("kerb")))
    return out


# ================================================================ on the walls
LAMP_Z = {"gate": 4.42, "entry": 2.34, "exit": 2.34}
LAMP = (0.50, 0.20, 0.11)                       # width, reach, height
POST_R, POST_H, POST_X = 0.085, 1.00, XW + 0.16


def lamp(place, s, z, e):
    """A wall pack *e* wide: glass below and in front, a sloping back."""
    _w, d, h = LAMP
    ring = [(GAP, z), (d, z), (d, z + 0.05), (GAP, z + h)]
    return K.extrude(ring, lambda q, zz, a: place(a, zz, q), s - e / 2, s + e / 2, [P("lamp"), P("lamp"), P("edge"), P("edge")],
                     P("edge"))


def lamps():
    return [lamp(WALLS[n].P, i.s, LAMP_Z[i.name], LAMP[0] if i.name == "gate" else 0.6 * LAMP[0])
            for n in ("right", "left") for i in ITEMS[n] if i.foot]


def posts(level):
    """Two bumper posts at the vehicle door's jambs, under the rake."""
    n = (10, 6, 4, 3)[level]
    u, v, w, _h, p = L.R["post"]
    r = true_r(POST_R, n)
    g = next(i for i in ITEMS["right"] if i.name == "gate")
    return [K.turned(POST_X, q - YW, [(r, 0.0), (r, POST_H)], n, [("wrap", lambda t, z: (u + t * w, v + z * (p - 1.0)))],
                     P("safe"), P("conc"), smooth=level < 2) for q in (g.hole[0] - 0.12, g.hole[1] + 0.12)]


# ============================================== the way up to the housing, rear
WAY_X = -5.0                                    # the ladders' middle, between two piers
SILL = FLOOR + 0.12                             # the landing's top and the hatch's foot
LAND = (0.72, 0.62)                             # half its width, how far it stands out
PAINT = RS.Paint(L.ATLAS, patch=SB.patch_centre(L.PATCHES["rail"]))
REAR = RS.Eave(L.WALLS["rear"][0], L.WALLS["rear"][1], lid_z(YW), YR - YW, roof_z(YR), 1.0)
FRONT = RS.Eave(L.WALLS["front"][0], L.WALLS["front"][1], lid_z(YW), YR - YW, roof_z(YR), 1.0)
WAY_S = XW - WAY_X
RS_OUT = REAR.eave_out + RS.EAVE_CLEAR + RS.RAIL_D  # the wall ladder's outer face, from the wall
FOOT_LADDER = RS.WallLadder(REAR, WAY_S, brackets=[0.5, 1.2], lean=True)
# The slope's ladder and its hoops are the wall kit's, built upright against a
# plane at y = 0 and laid back onto the sheet.
CLIMB_FROM = 0.25                               # its foot, metres up the slope from the eave
CLIMB = L.SLOPE - CLIMB_FROM - 0.92             # its length, to under the landing's edge
UPRIGHT = RS.Eave((XW, 0.0), (-XW, 0.0), CLIMB, RS.ROOF_STANDOFF - RS.EAVE_CLEAR, CLIMB - RS.LADDER_TOP, 1.0)
CLIMBER = RS.WallLadder(UPRIGHT, WAY_S, brackets=[0.3 + (CLIMB - 0.6) * k / 6 for k in range(7)], lean=True)
CAGE = RS.Cage(CLIMBER)
LAID = Matrix.Translation((0.0, YR - CLIMB_FROM / 2 ** 0.5, roof_z(YR) + CLIMB_FROM / 2 ** 0.5)) \
    @ Matrix.Rotation(math.radians(45.0), 4, "X")


def climb(level):
    """The wall ladder past the eave, whose rails stay on every tier, and the
    hooped ladder up the slope, bare rails on the last."""
    out = RS.solids([FOOT_LADDER], level, PAINT, extents=True)
    laid = RS.solids([CLIMBER, CAGE], level, PAINT) or [(CLIMBER.solid(PAINT, None, False), "tmp_rails")]
    for M, _name in laid:
        M.bm.transform(LAID)
    return out + laid


def landing(level):
    """A grating before the hatch in the housing's side, on two legs, with a
    rail at each end; the hatch, a cased leaf, and its lamp."""
    out, (w, d), x, t = [], LAND, WAY_X, 0.06
    y0, y1 = HALF + GAP, HALF + d
    out.append(K.extrude([(y0, SILL), (y1, SILL), (y1, SILL - t), (y0 + 0.03, SILL - t)], lambda q, z, a: (a, q, z), x - w, x + w,
                         [P("grate"), P("steeld"), P("steeld"), P("steeld")], P("steeld")))
    u, v, rw, rh, p = L.R["exit"]
    a, z = rw / p / 2, rh / p

    def leaf(co):
        return u + (x + a - co[0]) * p, v + (co[2] - SILL - GAP) * p
    out.append(K.box(x - a, x + a, y0, HALF + 0.05, SILL + GAP, SILL + GAP + z, [P("reveal"), P("reveal"), leaf, P("reveal")],
                     P("edge"), P("edge")))
    out.append(lamp(lambda s, zz, q: (x - s, HALF + q, zz), 0.0, SILL + z + 0.10, 0.6 * LAMP[0]))
    if level > 2:
        return out
    r, form = 0.045, 4 if level == 0 else 3
    for s in (-1, 1):
        q = x + s * (w - r)
        foot = roof_z(y1 - 0.08) + 0.03 + GAP
        out.append(K.bar((q, y1 - 0.08, foot), (q, y1 - 0.08, SILL - t - GAP), r, r, P("rail"), up=(0, 1, 0), sides=form))
        out.append(K.bar((q, y1 - 0.08, SILL + GAP), (q, y1 - 0.08, SILL + 1.05), r, r, P("rail"), up=(0, 1, 0), sides=form))
        for h in (1.0, 0.55)[:2 if level < 2 else 1]:
            out.append(K.bar((q, HALF + GAP, SILL + h), (q, y1 - 0.08 - r / 2 - GAP, SILL + h), r, r, P("rail"), sides=form))
    return out


GUARD_MODES = ((RS.GUARD_V, "prism", "prism"), (RS.GUARD_V, "prism", "tetra"), (((0.055, 0.180),), "prism", None),
               (((0.055, 0.180),), "tetra", None))
GUARDS = [(FRONT, -0.10, 2 * XW + 0.10), (REAR, -0.10, WAY_S - 0.45), (REAR, WAY_S + 0.45, 2 * XW + 0.10)]


# ================================================================== assembly
def build_lod(level):
    groups = {"roof": [roof()], "walls": [walls(level)], "piers": piers(), "wells": wells(), "lamps": lamps(),
              "posts": posts(level), "landing": landing(level)}
    kit = {"climb": climb(level), "guards": RS.snow_guards(GUARDS, GUARD_MODES[level], PAINT)}
    if os.environ.get("TRIS"):
        n = {k: sum(len(f.verts) - 2 for B in v for f in B.bm.faces) for k, v in groups.items()}
        n.update({k: sum(len(f.verts) - 2 for B, _n in v for f in B.bm.faces) for k, v in kit.items()})
        print("TRIS", level, n)
    return MB.assemble("%s_LOD%d" % (L.ASSET, level), [B for v in groups.values() for B in v],
                       kit=[b for v in kit.values() for b in v])


# ==================================================================== checks
def check_layout():
    """What has to agree before any geometry is worth looking at."""
    bad = []
    D = L.TS.DOCK
    if (XE, HALF, FLOOR, D["height"]) != (15.0, 1.5, 9.0, 3.0):
        bad.append("the housing is not the galleries' docking section")
    if abs(YW + RS_OUT - YE) > 0.05 or YW + RS_OUT > YE + 1e-6:
        bad.append("the wall ladder reaches %.3f m, the louvres %.3f" % (YW + RS_OUT, YE))
    if roof_z(YR) - L.T_ROOF < L.WALL:
        bad.append("the eave hangs below the concrete's top")
    for what, x in (("the lamps", XW + LAMP[1]), ("the bumper posts", POST_X + true_r(POST_R, 3))):
        if x > XE - 0.02:
            bad.append("%s stand out to x %.3f, past the rake" % (what, x))
    for name, items in ITEMS.items():
        for n, o in enumerate(items):
            if o.floor:
                bad += DF.problems(o.floor, o.name, o.rect, o.depth)
            low = min(lid_z(WALLS[name].xy(s)[1]) for s in o.hole[:2])
            if o.hole[3] > low - 0.15:
                bad.append("%s: %s is %.2f m under the rake" % (name, o.name, low - o.hole[3]))
            bad += ["%s: %s and %s are within 0.3 m" % (name, o.name, q.name)
                    for q in items[n + 1:] if SB.overlap(o.hole, q.hole, 0.3)]
    spans = [("pier", XW - x - L.PIER[0] / 2, XW - x + L.PIER[0] / 2) for x in PIERS]
    bad += RS.problems(FOOT_LADDER, "the wall ladder", spans)
    for x in WELLS:
        if any(abs(x - q) < (L.WELL[0] + L.PIER[0]) / 2 + 0.2 for q in PIERS):
            bad.append("the louvre at %.1f crowds a pier" % x)
    return bad


def build_all():
    """Build every tier; the tier bookkeeping is asset_build's."""
    return BUILD.build_all(check_layout, build_lod)


# ===================================================================== facts
def facts():
    """The facts sidecar's per-asset half, in the build frame: one floor on
    the ground, open to the roof."""
    def door_(door_id, kind, wall, name, main=False):
        i = next(i for i in ITEMS[wall] if i.name == name)
        return model_facts.wall_door(door_id, kind, *L.WALLS[wall][:2], i.s, 0.0, *i.size, main)
    t = 0.3
    return {
        "hero": False, "dwellings": 0,
        "footprint": [(-XW, -YW), (XW, -YW), (XW, YW), (-XW, YW)],
        "storeys": [(0.0, 4 * (XW - t) * (YW - t))],
        "doors": [door_("entrance", "entrance", "right", "entry", True), door_("loader", "vehicle", "right", "gate"),
                  door_("service_far", "service", "left", "exit")],
        "passages": [],
    }


if __name__ == "__main__":
    BUILD.main(build_all, facts)
