# SPDX-License-Identifier: GPL-3.0-or-later

"""Deterministic rebuild of turvetyomaan_konehalli, all four LOD tiers.

    blender --background source.blend --python build.py

builds, exports, renders preview.png and variants.png, and writes the facts
sidecar; `-- facts` and `-- variants` after it do one thing alone. Bake the
textures first (python3 facade_atlas.py export): the UVs index into the
atlas, and the renders read it.

The machine hall of a peat works, built in the 2000s or 2010s: one long bay
in ribbed sheet under a low gable roof, two sectional doors in its front, the
larger as high as the eave allows, and a small workshop at the right end.
Build frame: x along the front from its left end, y back from the front
plane, z up (facade_atlas.py); asset_build moves the pivot to the plan's
centre.

Construction. The walls and their lid are one closed shell, the roof another;
the gutters, the pipes and what hangs on the walls are closed solids of their
own, GAP apart (mill_build). The roof's rakes and the two gutters set the four
sides of the plan on every tier.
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
import shell_build as SB  # noqa: E402
from mill_build import GAP, Item, true_r  # noqa: E402
from shell_build import Frame  # noqa: E402

asset_build.check_toolchain()
BUILD = asset_build.Asset(L.ASSET, HERE, L.VARIANTS, L.DEFAULT_VARIANT, tint=L.LIT_FACTOR)
K = MB.Kit(L.ATLAS, L.R, L.PATCHES)
P = K.P

XE, YE, X0, X1, Y0, Y1, YM = L.XE, L.YE, L.X0, L.X1, L.Y0, L.Y1, L.YM
EDGE = L.GUTTER + GAP                           # the roof's edge, behind its gutter
VERGE = 0.18                                    # the flashing along each rake
Z_MAX = 6.40                                    # nothing on the roof reaches higher


def roof_z(y):
    """The roof's top at depth *y*."""
    return L.RIDGE - abs(y - YM) * L.TAN


def lid_z(y):
    """The walls' top there, just under the roof."""
    return roof_z(y) - L.T_ROOF - GAP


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


def item(wall, name, q, z):
    return Opening(name, WALLS[wall].s_at(q), z, L.SIZES[name], L.DEPTH[name], L.CASES.get(name, L.CASE), name in L.DOORS,
                   L.FLOORS.get(name))


ITEMS = {n: [item(n, *i) for i in w[3]] for n, w in L.WALLS.items()}


def cut(level, i):
    """Whether opening *i* stands back from its wall: all on the close tiers,
    those of the front, whose shadows still tell, on LOD2."""
    return level < 2 or level == 2 and i.name in ("big", "mid", "entry", "band")


def corner_uv(fr, a):
    """The corner flashing's picture on the strip of *fr* from *a* on."""
    x, y, w, _h, p = L.R["corner"]
    return lambda co: (x + w / 2 + (fr.s_of(co) - a - L.CORNER / 2) * p, y + co[2] * p)


def walls(level):
    """The walls, their lid under the roof and the floor, as one solid."""
    S, B, c = MB.Shell(), K.builder(), L.CORNER
    for name, fr in WALLS.items():
        off, ln, items = L.WALLS[name][2], fr.L, ITEMS[name]

        def top(s):
            return lid_z(fr.xy(s)[1])
        for i in items:
            i.add(K, S, B, fr, cut(level, i))
        for a, b in ((0.0, c), (ln - c, ln)):
            S.add(fr.P, [(a, 0.0), (b, 0.0), (b, top(b)), (a, top(a))], corner_uv(fr, a))
        line = [(c, 0.0)]
        for i in sorted((i for i in items if i.foot), key=lambda i: i.s):
            a0, a1, _b0, b1 = i.hole
            line += [(a0, 0.0), (a0, b1), (a1, b1), (a1, 0.0)]
        peak = [(ln / 2.0, top(ln / 2.0))] if name in ("left", "right") else []
        S.add(fr.P, line + [(ln - c, 0.0), (ln - c, top(ln - c))] + peak + [(c, top(c))],
              lambda co, fr=fr, off=off: ((fr.s_of(co) + off) * L.PPM, L.WALL_Y0 + co[2] * L.PPM),
              [SB.rect_poly(i.hole) for i in items if not i.foot])
    for a, b in ((Y0, YM), (YM, Y1)):
        S.rect(lambda x, y: (x, y, lid_z(y)), X0, X1, a, b, P("dark"))
    S.build(B)
    SB.close_solid(B, P("conc"), count=1)
    return B


# ================================================================== the roof
def roof():
    """The sheeted slab: ribs down both slopes, a flashing along each rake."""
    S, t = MB.Shell(), L.T_ROOF
    a, b = EDGE, YE - EDGE
    k = (1.0 + L.TAN ** 2) ** 0.5

    def sheet(co):
        return co[0] * L.PPM, L.ROOF_Y0 + min(co[1] - a, b - co[1]) * k * L.ROOF_P
    for y0, y1 in ((a, YM), (YM, b)):
        for x0, x1, fn in ((0.0, VERGE, P("verge")), (VERGE, XE - VERGE, sheet), (XE - VERGE, XE, P("verge"))):
            S.rect(lambda x, y: (x, y, roof_z(y)), x0, x1, y0, y1, fn)
        S.rect(lambda x, y: (x, y, roof_z(y) - t), 0.0, XE, y0, y1, P("soffit"))
    for y in (a, b):
        S.rect(lambda x, z, y=y: (x, y, z), 0.0, XE, roof_z(y) - t, roof_z(y), P("eave"))
    for x in (0.0, XE):
        S.add(lambda y, z, x=x: (x, y, z), [(a, roof_z(a) - t), (YM, roof_z(YM) - t), (b, roof_z(b) - t), (b, roof_z(b)),
                                            (YM, roof_z(YM)), (a, roof_z(a))], P("edge"))
    return S.build(K.builder())


VENTS = (7.4, 16.6)                             # two flush vents on the front slope, by the ridge
VENT_Y = YM - 1.25


def vents(level):
    """Low sheet hoods, below the ridge's height: a kerb and its lid."""
    out, r, h = [], 0.36, 0.10
    for x in VENTS:
        def ring(e, lo, hi):
            q0, q1 = VENT_Y - e, VENT_Y + e
            return [(q0, roof_z(q0) + lo), (q1, roof_z(q1) + lo), (q1, roof_z(q1) + hi), (q0, roof_z(q0) + hi)]

        def solid(e, lo, hi, side, top):
            return K.extrude(ring(e, lo, hi), lambda y, z, u: (u, y, z), x - 1.5 * e, x + 1.5 * e, [side, side, top, side], side)
        if level < 2:
            out += [solid(r, GAP, h, P("steeld"), P("steeld")), solid(r + 0.06, h + GAP, h + 0.06, P("edge"), P("verge"))]
        else:
            out.append(solid(r + 0.06, GAP, h + 0.06, P("edge"), P("verge")))
    return out


# ============================================================= the rainwater
GUT_TOP, GUT_H, GUT_W = roof_z(EDGE) - 0.015, 0.11, L.GUTTER


def gutters(level):
    """A gutter along each eave, hollow on the close tiers."""
    lo, hi, w, e = GUT_TOP - GUT_H, GUT_TOP, GUT_W, 0.014
    far = [(0.0, lo), (w, lo), (w, hi), (0.0, hi)]
    near = [(0.0, lo + 0.03), (0.03, lo), (w, lo), (w, hi), (w - e, hi), (w - e, lo + 0.03), (e, lo + 0.03), (e, hi), (0.0, hi)]
    g, d = P("rail"), P("raild")
    ring, skins = (near, [g] * 5 + [d] * 3 + [g]) if level < 2 else (far, [g, g, d, g])
    out = []
    for flip in (False, True):
        out.append(K.extrude(ring, lambda p, q, x, flip=flip: (x, YE - p if flip else p, q), 0.03, XE - 0.03, skins, g))
    return out


PIPES = [(n, WALLS[n].s_at(x)) for n, x in (("front", X0 + 0.40), ("front", X1 - 0.40), ("rear", X0 + 0.40),
                                           ("rear", X1 - 0.40))]
_x, _y, _w, _h = L.PATCHES["rail"]
STRIP = (_y + 2.0, _y + _h - 2.0)


def pipe(p):
    """A downpipe from under its gutter; the far tiers' straight one stops
    under the soffit instead."""
    fr = WALLS[p[0]]

    def under(out):
        z = GUT_TOP - GUT_H - GAP if out > 0.2 else roof_z(Y0 - out) - L.T_ROOF - 0.035
        return z - DP.BURY
    return DP.Pipe(fr.xy(0), fr.xy(fr.L), p[1], under, outlet=Y0 - GUT_W / 2)


def pipes(level):
    """Every pipe in the gutter's one flat colour: it has its own patch, not
    a painted gutter's strip."""
    out = []
    for p in PIPES:
        B = DP.solid(pipe(p), *DP.MODES[level], STRIP, L.ATLAS, ppm=0.0)
        for f in B.bm.faces:
            for lp in f.loops:
                lp[B.uv].uv.x = (_x + _w / 2) / L.ATLAS
        out.append(B)
    return out


# ============================================================== on the walls
LAMP_Z = {"big": 5.17, "mid": 4.74, "entry": 2.34, "exit": 2.34}
LAMP = (0.50, 0.20, 0.11)                       # width, reach, height
CABINET = (8.75, 0.95, 0.60, 0.90, 0.20)        # x, z, width, height, depth
REEL = (15.60, 1.25, 0.28, 0.20)                # x, z, radius, depth
POST_Y, POST_R, POST_H = 0.24, 0.085, 1.00
POSTS = [q + s * (w / 2 + 0.27) for q, w in ((4.75, L.BIG[0]), (12.25, L.MID[0])) for s in (-1, 1)]


def lamps():
    """A wall pack over each door: glass below and in front, a sloping back."""
    out, (w, d, h), m, g = [], LAMP, P("lamp"), P("edge")
    for name, fr in WALLS.items():
        for i in ITEMS[name]:
            if not i.foot:
                continue
            z, e = LAMP_Z[i.name], w if i.name in ("big", "mid") else 0.6 * w
            ring = [(GAP, z), (d, z), (d, z + 0.05), (GAP, z + h)]
            out.append(K.extrude(ring, lambda q, zz, s, fr=fr: fr.P(s, zz, q), i.s - e / 2, i.s + e / 2,
                                 [m, m, g, g], g))
    return out


def fittings(level):
    """The cable box and its conduit, the hose reel and its hose, and the
    bumper posts beside the two large doors."""
    out, fr = [], WALLS["front"]
    x, z, w, h, d = CABINET
    c = P("cab")
    out.append(K.box(x - w / 2, x + w / 2, Y0 - d, Y0 - GAP, z, z + h, [K.region(fr, "cabinet", x - w / 2 - X0, z), c, c, c],
                     c, P("steeld")))
    if level < 3:
        out.append(K.bar((x, Y0 - 0.04, z + h + GAP), (x, Y0 - 0.04, lid_z(Y0) - 0.03), 0.06, 0.06, P("rail"),
                         up=(0, -1, 0), sides=4 if level == 0 else 3))
    x, z, r, d = REEL
    n = (16, 10, 8, 6)[level]
    q = true_r(r, n)
    u, v, rw, rh, p = L.R["reel"]

    def face(co):
        return u + rw / 2 + (co[0] - x) * 0.30 / r * p, v + rh / 2 + (co[2] - z) * 0.30 / r * p
    out.append(K.pipe([(x, Y0 - GAP, z), (x, Y0 - d, z)], q, n, ("wrap", lambda t, e: SB.patch_centre(L.PATCHES["hose"]), face),
                      smooth=level < 2))
    if level < 2:                               # the hose's end, hanging beside it
        a = x + q + 0.026
        out.append(K.bar((a, Y0 - 0.06, z + 0.05), (a, Y0 - 0.06, 0.42), 0.045, 0.045, P("hose"), up=(0, -1, 0), sides=3))
    n = (10, 6, 4, 3)[level]
    u, v, rw, _rh, p = L.R["post"]
    r = true_r(POST_R, n)
    for x in POSTS:
        out.append(K.turned(x, POST_Y, [(r, 0.0), (r, POST_H)], n, [("wrap", lambda t, e: (u + t * rw, v + e * (p - 1.0)))],
                            P("safe"), P("conc"), smooth=level < 2))
    return out


# ================================================================== assembly
def build_lod(level):
    groups = {"walls": [walls(level)], "roof": [roof()], "vents": vents(level), "gutters": gutters(level),
              "pipes": pipes(level), "lamps": lamps(), "fittings": fittings(level)}
    if os.environ.get("TRIS"):
        print("TRIS", level, {k: sum(len(f.verts) - 2 for B in v for f in B.bm.faces) for k, v in groups.items()})
    return MB.assemble("%s_LOD%d" % (L.ASSET, level), [B for v in groups.values() for B in v])


# ==================================================================== checks
def check_layout():
    """What has to agree before any geometry is worth looking at."""
    bad = []
    k = (1.0 + L.TAN ** 2) ** 0.5
    if lid_z(YM) > L.WALL_H or abs((YM - EDGE) * k - L.SLOPE) > 0.03:
        bad.append("the atlas's gable or slope is not the roof's: %.3f, %.3f" % (lid_z(YM), (YM - EDGE) * k))
    if max(L.RIDGE, roof_z(VENT_Y + 0.42) + 0.16) > Z_MAX:
        bad.append("something stands over %.2f m" % Z_MAX)
    eave = GUT_TOP - GUT_H
    if eave < L.BIG[1] + 0.25:
        bad.append("the front gutter hangs %.2f m over the ground, before a door %.2f m high" % (eave, L.BIG[1]))
    for name, items in ITEMS.items():
        ln = WALLS[name].L
        for n, o in enumerate(items):
            if o.floor:
                bad += DF.problems(o.floor, o.name, o.rect, o.depth)
            low = min(lid_z(WALLS[name].xy(s)[1]) for s in o.hole[:2])
            if o.hole[0] < L.CORNER + 0.2 or o.hole[1] > ln - L.CORNER - 0.2 or o.hole[3] > low - 0.15:
                bad.append("%s: %s leaves its wall" % (name, o.name))
            bad += ["%s: %s and %s are within 0.3 m" % (name, o.name, q.name)
                    for q in items[n + 1:] if SB.overlap(o.hole, q.hole, 0.3)]
            if o.foot and LAMP_Z[o.name] + LAMP[2] > roof_z(Y0 - LAMP[1]) - L.T_ROOF - 0.01:
                bad.append("%s's lamp meets the soffit" % o.name)
    front = [(i.name, *i.hole[:2]) for i in ITEMS["front"]]
    small = [("cable box", CABINET[0] - X0 - CABINET[2] / 2, CABINET[0] - X0 + CABINET[2] / 2),
             ("hose reel", REEL[0] - X0 - 0.42, REEL[0] - X0 + 0.42)]
    for what, a, b in small:
        bad += ["the %s crowds the %s" % (what, n) for n, c, d in front if a - 0.25 < d and c < b + 0.25]
    spans = {"front": front + small, "rear": [(i.name, *i.hole[:2]) for i in ITEMS["rear"]]}
    for n, p in enumerate(PIPES):
        bad += DP.problems(pipe(p), "downpipe %d" % n, spans[p[0]])
    for x in POSTS:
        for i in ITEMS["front"]:
            if i.foot and i.rect[0] - 0.1 < x - X0 < i.rect[1] + 0.1:
                bad.append("a bumper post stands before the %s door" % i.name)
    if POST_Y - POST_R * 1.3 < 0.05:
        bad.append("the bumper posts leave the plan")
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
    t = 0.2
    return {
        "hero": False, "dwellings": 0,
        "footprint": [(X0, Y0), (X1, Y0), (X1, Y1), (X0, Y1)],
        "storeys": [(0.0, (X1 - X0 - 2 * t) * (Y1 - Y0 - 2 * t))],
        "doors": [door_("entrance", "entrance", "front", "entry", True), door_("machines_large", "vehicle", "front", "big"),
                  door_("machines", "vehicle", "front", "mid"), door_("service_rear", "service", "rear", "exit")],
        "passages": [],
    }


if __name__ == "__main__":
    BUILD.main(build_all, facts)
