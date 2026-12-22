# SPDX-License-Identifier: GPL-3.0-or-later

"""Deterministic rebuild of osatehdas_punaharmaa_pelti, all four LOD tiers.

    blender --background source.blend --python build.py

builds, exports, renders preview.png and variants.png, and writes the facts
sidecar; `-- facts` and `-- variants` after it do one thing alone. Regenerate
the textures first (python3 facade_atlas.py export): the UVs index into the
atlas, and the renders read it.

A small Finnish components factory of about 1990-2015: a composite, not any
real works. Build frame: x left to right from the street, y from the front to
the rear, the hall's front left corner at the origin.

    hall         x 0-32.4, y 0-17.6, six bays in two colours, eaves 6.6 to the
                 street, a 1:10 roof with its ridge along the street
    dock house   before bay 5, its floor 1.2 m up, with a stair at its left
    office       a lean-to on the left gable, its roof falling to the left
    cold store   a lean-to on the right gable, set back 5.9 m; the skip and two
                 bins stand in the recess before it

Construction. Every volume is a closed solid: walls of one tile a bay cut
round their openings, a floor, and a lid inside its roof slab. They, the
slabs, the dock's fittings, the canopy, the sign's board, the downpipes, the
ducts and the roof's fans and vents are unioned with Blender's exact boolean.
The wall ladder, the snow guard, the stair's handrail, the skip and the bins
touch nothing and are appended after the cleanup, checked for clashes.
"""

import functools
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

ASSET = L.ASSET
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "scripts"))
import asset_build  # noqa: E402
import door_floor as DF  # noqa: E402
import downpipes as DP  # noqa: E402
import handrails as HR  # noqa: E402
import model_facts  # noqa: E402
import roof_safety as RS  # noqa: E402
import shell_build as SB  # noqa: E402
from asset_build import to_object, union  # noqa: E402
from shell_build import Frame  # noqa: E402

asset_build.check_toolchain()
BUILD = asset_build.Asset(ASSET, HERE, L.VARIANTS, L.DEFAULT_VARIANT, tint=L.LIT_FACTOR)
Builder = functools.partial(SB.Builder, L.ATLAS)
PPM = L.PPM
EPS = 1e-6
SUNK = 0.05             # what stands on something else runs this far into it
GAP = 0.002             # or, on LOD3, stands this far clear of it

X1, Y1, BAY = L.HX1, L.HY1, L.BAY
YC = Y1 / 2.0
DX0, DX1, DY = L.DOCK_X - L.DOCK_W / 2.0, L.DOCK_X + L.DOCK_W / 2.0, -L.DOCK_OUT


# ================================================================== tiers
def cut(level):
    """Openings are recessed on the close tiers and painted flush after."""
    return level < 2


def far(level):
    return level == 3


PIPE_MODES = ((8, True), (4, True), (3, False), (0, False))     # LOD3: far_pipes()
GUARD_MODES = ((RS.GUARD_V, "box", "prism"), (RS.GUARD_V, "prism", "tetra"),
               (((RS.GUARD_V[0][0], RS.GUARD_V[1][1]),), "prism", None), None)
DUCT_SIDES = (12, 8, 6, 4)
FAN_SIDES = (12, 8, 6, 4)


# ================================================================ UV helpers
def P(name):
    return SB.uv_patch(L.PATCHES[name])


def reg(fr, name, s0, z0):
    """Region *name* at its own density, its lower-left corner at (s0, z0)."""
    x, y, w, h, p = L.R[name]
    return SB.uv_region(fr, (x, y, w, h), s0, z0, p)


def uv_far(fr, name, a, b, top=None):
    """LOD3: one of the atlas's wall pictures, or a sheet region whole, over
    the wall from *a* to *b*, its height drawn from 0 to *top*."""
    if name in L.FAR:
        (x, y, w, h), _l, top = L.FAR[name][:3]
    else:
        x, y, w, h, p = L.R[name]
        top = max(top or 0.0, h / p)
    return lambda co: (x + (fr.s_of(co) - a) / (b - a) * w, y + co.z / top * h)


FLIP_IN = 4.0       # px: over the UV distance Blender's dissolve takes for none


def uv_bay(fr, name, a, b, drop=0.0, flip=False):
    """The whole width of sheet region *name* on the wall from *a* to *b*, V
    the height less *drop*. A flipped tile stops FLIP_IN short of its ends:
    with one UV on both sides of a seam the cleanup would take two bays for
    one face."""
    x, y, w, _h, p = L.R[name]

    def f(co):
        t = (fr.s_of(co) - a) / (b - a)
        u = x + w - FLIP_IN - t * (w - 2 * FLIP_IN) if flip else x + t * w
        return (u, y + (co.z - drop) * p)
    return f


# ==================================================================== walls
class Opening:
    """One opening on a wall: its picture's rectangle *hole* on the wall
    plane, the reveal *rect* inside it, the reveal's depth and lining."""

    def __init__(self, kind, s, z=0.0):
        self.kind, self.s, self.z = kind, s, z
        (w, h), self.depth, self.name, self.side = {
            "goods": (L.GOODS, L.GOODS_D, "goods", "dreveal"),
            "walk": (L.WALK, L.WALK_D, "walk", "dreveal"),
            "entry": (L.ENT, L.ENT_D, "entry", "oreveal"),
            "win": (L.WIN, L.WIN_D, "win", "oreveal"),
            "owin": (L.OWIN, L.WIN_D, "owin", "oreveal"),
            "dock": (L.DOOR, L.DOOR_D, "shelter", "rubber")}[kind]
        r = L.RING if kind == "goods" else 0.0
        self.rect = (s - w / 2.0, s + w / 2.0, z, z + h)
        self.hole = (self.rect[0] - r, self.rect[1] + r, z, z + h + r)
        self.floor = L.FLOORS.get(kind) if z == 0.0 else None

    def uv(self, fr):
        if self.kind == "dock":     # the door inside the shelter's picture
            return reg(fr, "shelter", self.s - L.SHELTER[0] / 2.0, L.SHELTER_Z)
        return reg(fr, self.name, self.hole[0], self.hole[2])

    def foot(self, level):
        """The wall foot's detour round an opening standing on it."""
        s0, s1, z0, z1 = self.hole
        if self.floor and cut(level) and self.hole == self.rect:
            return DF.notch(self.rect)
        return [(s0, z0), (s0, z1), (s1, z1), (s1, z0)]

    def build(self, B, fr, level):
        fn = self.uv(fr)
        if not cut(level):
            B.face([fr.P(s, z) for s, z in SB.rect_poly(self.hole)], fn)
            return
        s0, s1, z0, z1 = self.rect
        if self.hole != self.rect:                  # the frame on the wall plane
            a0, a1, _z, b1 = self.hole
            SB.fill_region(B, fr, [(a0, 0.0)] + DF.notch(self.rect)
                           + [(a1, 0.0), (a1, b1), (a0, b1)], [], fn)
        side = P(self.side)
        if self.floor:
            DF.recess(B, fr, self.rect, 0.0, -self.depth, None, [side] * 4, self.floor)
            z0 += DF.T
        else:
            SB.recess(B, fr, SB.rect_poly(self.rect), 0.0, -self.depth, None,
                      [P("sill"), side, side, side])
        B.face([fr.P(s, z, -self.depth) for s, z in SB.rect_poly((s0, s1, z0, z1))], fn)


class Wall:
    """One wall: its plan ends, top(s) and tiles (s0, s1, z0, z1 or None for
    the wall's top, uv), and its openings, each within one tile. *corner* is a height at which the
    neighbouring walls' tiles divide, for a wall whose own do not."""

    def __init__(self, name, p0, p1, top, items=(), crest=None, corner=None):
        self.name, self.p0, self.p1, self.top, self.crest = name, p0, p1, top, crest
        self.fr, self.items, self.tiles = Frame(p0, p1), list(items), []
        self.corner, self.far = corner, []

    def bays(self, stops, names, split=None):
        """A tile per bay between *stops*, *names* giving each bay's region
        with a trailing "-" for a mirrored one; above *split* the sheet is
        sampled again from Z_BACK lower."""
        for (a, b), n in zip(zip(stops, stops[1:]), names):
            region, flip = n.rstrip("-"), n.endswith("-")
            self.tiles.append((a, b, 0.0, split, uv_bay(self.fr, region, a, b, 0.0, flip)))
            if split:
                self.tiles.append((a, b, split, None,
                                   uv_bay(self.fr, region, a, b, L.Z_BACK, flip)))
        return self

    def distant(self, stops, names, top=None):
        """LOD3's tiles: a picture a bay, its openings painted in."""
        self.far = [(a, b, 0.0, None, uv_far(self.fr, n, a, b, top))
                    for (a, b), n in zip(zip(stops, stops[1:]), names)]
        return self

    def build(self, B, level):
        fr, tiles, items, corner = self.fr, self.tiles, self.items, self.corner
        if far(level) and self.far:
            tiles, items, corner = self.far, [], None
        for a, b, z0, z1, fn in tiles:
            mine = sorted((o for o in items if a - EPS < o.s < b + EPS), key=lambda o: o.s)
            low = [o for o in mine if abs(o.hole[2] - z0) < EPS]
            line = [(a, z0)] + [p for o in low for p in o.foot(level)] + [(b, z0)]
            if z1 is None:
                if corner and b > fr.L - 1e-3:
                    line.append((b, corner))
                line.append((b, self.top(b)))
                if self.crest is not None and a + EPS < self.crest < b - EPS:
                    line.append((self.crest, self.top(self.crest)))
                line.append((a, self.top(a)))
                if corner and a < EPS:
                    line.append((a, corner))
            else:       # with the corners of what stands on this tile's head
                on = [q for o in mine if abs(o.hole[2] - z1) < EPS for q in (o.hole[1], o.hole[0])]
                line += [(b, z1)] + [(s, z1) for s in sorted(on, reverse=True)] + [(a, z1)]
            zt = z1 if z1 is not None else 99.0
            holes = [SB.rect_poly(o.hole) for o in mine if z0 + EPS < o.hole[2] < zt - EPS]
            SB.fill_region(B, fr, line, holes, fn, quad=True)
        for o in items:
            o.build(B, fr, level)


def shell(walls, level, count=2, ridges=()):
    """Walls round a plan, closed with a floor and a lid."""
    B = Builder()
    for w in walls:
        w.build(B, level)
    SB.close_solid(B, P("blank"), count=count, ridges=ridges)
    return B


def bay_x(i, d):
    """x at *d* metres into bay *i* (from 1)."""
    return (i - 1) * BAY + d


COLOURS = ("red", "grey", "grey", "red", "grey", "red")          # bays 1 to 6
WINDOWS = [bay_x(i, d) for i in (1, 4) for d in L.WIN_AT] + [bay_x(3, L.WIN_AT[1])]
REAR_WINDOWS = [bay_x(i, L.MID_AT) for i in (2, 3, 5)]
GOODS_X, WALK_X = bay_x(2, L.MID_AT), bay_x(3, L.WALK_AT)
ENT_X = L.OX0 + L.ENT_AT


def hall_walls():
    flat = lambda s: L.EAVE + L.LID                                     # noqa: E731
    gable = lambda s: L.EAVE + L.LID + L.TAN * (YC - abs(s - YC))       # noqa: E731
    stops, g = [i * BAY for i in range(7)], [0.0, Y1 / 3.0, 2.0 * Y1 / 3.0, Y1]
    front = Wall("front", (0.0, 0.0), (X1, 0.0), flat,
                 [Opening("win", x, L.WIN_SILL) for x in WINDOWS]
                 + [Opening("goods", GOODS_X), Opening("walk", WALK_X)],
                 corner=L.Z_SPLIT).bays(stops, COLOURS).distant(
        stops, ("far_red", "far_goods", "far_walk", "far_red", "grey", "red"))
    right = Wall("right", (X1, 0.0), (X1, Y1), gable, crest=YC).bays(
        g, ("red", "grey", "red"), L.Z_SPLIT).distant(g, ("red", "grey", "red"), gable(YC))
    rear = Wall("rear", (X1, Y1), (0.0, Y1), flat, [
        Opening("win", X1 - x, L.WIN_SILL) for x in REAR_WINDOWS],
                corner=L.Z_SPLIT).bays(stops, COLOURS[::-1]).distant(
        stops, ("red", "far_win", "red", "far_win", "far_win", "red"))
    left = Wall("left", (0.0, Y1), (0.0, 0.0), gable, crest=YC).bays(
        g, ("red", "grey", "red"), L.Z_SPLIT).distant(g, ("red", "grey", "red"), gable(YC))
    return [front, right, rear, left]


def office_walls():
    x0, y0, y1 = L.OX0, L.OY0, L.OY1
    k = (L.OFF_HI - L.OFF_LO) / -x0
    top = lambda x: L.OFF_LO + L.LID + (x - x0) * k                     # noqa: E731
    front = Wall("office front", (x0, y0), (0.0, y0), lambda s: top(x0 + s), [
        Opening("owin", L.OWIN_AT, L.OWIN_SILL), Opening("entry", L.ENT_AT)]).bays(
        [0.0, -x0], ["red"]).distant([0.0, -x0], ["far_ofront"])
    right = Wall("office inside", (0.0, y0), (0.0, y1), lambda s: top(0.0))
    right.tiles = [(0.0, y1 - y0, 0.0, None, P("blank"))]
    rear = Wall("office rear", (0.0, y1), (x0, y1), lambda s: top(-s)).bays([0.0, -x0], ["red"])
    left = Wall("office left", (x0, y1), (x0, y0), lambda s: top(x0), [
        Opening("owin", y1 - y, L.OWIN_SILL) for y in L.OWIN_Y]).bays(
        [0.0, (y1 - y0) / 2.0, y1 - y0], ["grey", "grey"]).distant([0.0, y1 - y0], ["far_oleft"])
    return [front, right, rear, left]


def store_walls():
    x1, y0 = L.SX1, L.SY0
    w, d = x1 - X1, Y1 - y0
    k = (L.STO_HI - L.STO_LO) / w
    top = lambda s: L.STO_HI + L.LID - s * k                            # noqa: E731
    front = Wall("store front", (X1, y0), (x1, y0), top, [Opening("walk", L.STORE_AT)]).bays(
        [0.0, w / 2.0, w], ["dark", "dark-"]).distant([0.0, w], ["far_store"])
    right = Wall("store right", (x1, y0), (x1, Y1), lambda s: top(w)).bays(
        [d * i / 4.0 for i in range(5)], ["dark", "dark-"] * 2).distant([0.0, d], ["dark"])
    rear = Wall("store rear", (x1, Y1), (X1, Y1), lambda s: top(w - s)).bays(
        [0.0, w / 2.0, w], ["dark", "dark-"]).distant([0.0, w], ["dark"])
    left = Wall("store inside", (X1, Y1), (X1, y0), lambda s: top(0.0))
    left.tiles = [(0.0, d, 0.0, None, P("blank"))]
    return [front, right, rear, left]


DOCK_K = (L.DOCK_HI - L.DOCK_LO) / L.DOCK_OUT


def dock_walls(level=0):
    """The dock house: concrete to its floor, the bay's sheet over it. LOD3's
    shelter is a box over the door, which leaves out the opening behind it."""
    top = lambda y: L.DOCK_HI + L.LID + y * DOCK_K                      # noqa: E731
    out, w, z = L.DOCK_OUT, L.DOCK_W, L.DOCK_Z
    front = Wall("dock front", (DX0, DY), (DX1, DY), lambda s: top(DY),
                 [] if far(level) else [Opening("dock", w / 2.0, z)])
    right = Wall("dock right", (DX1, DY), (DX1, 0.0), lambda s: top(DY + s))
    back = Wall("dock inside", (DX1, 0.0), (DX0, 0.0), lambda s: top(0.0), corner=z)
    left = Wall("dock left", (DX0, 0.0), (DX0, DY), lambda s: top(-s), [
        Opening("walk", out / 2.0, z)])
    for wl, s0 in ((front, 0.6), (right, 0.5), (left, 3.0)):
        ln, x, y, p = wl.fr.L, *L.R["grey"][:2], PPM
        sheet = lambda co, fr=wl.fr, s0=s0: (x + (s0 + fr.s_of(co)) * p, y + co.z * p)  # noqa: E731
        base = reg(wl.fr, "base", 0.0, 0.0)
        if wl is not front:         # plain concrete, short of the leveller's pit
            bx, by = L.R["base"][:2]
            base = lambda co, fr=wl.fr: (bx + fr.s_of(co) / out * p, by + co.z * p)  # noqa: E731
        wl.tiles = [(0.0, ln, 0.0, z, base), (0.0, ln, z, None, sheet)]
    back.tiles = [(0.0, w, 0.0, None, P("blank"))]
    return [front, right, back, left]


WALLS = hall_walls() + office_walls() + store_walls() + dock_walls()


def spec(name):
    return next(w for w in WALLS if w.name == name)


# ==================================================================== roofs
def slab(sec, place, a0, a1, fns, end):
    """A roof slab: the section *sec* of (across, z), counter-clockwise,
    extruded from a0 to a1; place(across, along, z); a UV function an edge."""
    B = Builder()
    for (p, q), fn in zip(SB.edges(sec), fns):
        B.face([place(p[0], a0, p[1]), place(q[0], a0, q[1]),
                place(q[0], a1, q[1]), place(p[0], a1, p[1])], fn)
    B.face([place(u, a0, z) for u, z in sec], end)
    B.face([place(u, a1, z) for u, z in reversed(sec)], end)
    return B


ROOF_K = L.ROOF_ROWS / L.ROOF_RUN                           # rows a plan metre


def hall_roof():
    T, ya, yb = L.ROOF_T, -L.EAVE_OV, Y1 + L.EAVE_OV
    ze, zr = L.EAVE - L.EAVE_OV * L.TAN, L.EAVE + YC * L.TAN
    roof = lambda co: (co.x * PPM, L.ROOF_Y0 + L.ROOF_ROWS - abs(co.y - YC) * ROOF_K)  # noqa: E731
    eave = lambda co: (co.x * PPM, L.EAVE_Y0 + (co.z - ze) * PPM)       # noqa: E731
    sec = [(ya, ze), (YC, zr), (yb, ze), (yb, ze + T), (YC, zr + T), (ya, ze + T)]
    return slab(sec, lambda u, x, z: (x, u, z), -L.RAKE, X1 + L.RAKE,
                [P("soffit"), P("soffit"), eave, roof, roof, eave], P("trim"))


def lean_roof(x_lo, x_hi, z_lo, z_hi, y0, y1):
    """A lean-to's slab, from its eave outside x_lo up to the hall at x_hi."""
    d = 1.0 if x_lo > x_hi else -1.0
    k, T = (z_hi - z_lo) / abs(x_hi - x_lo), L.ROOF_T
    xe, ze = x_lo + d * L.EAVE_OV, z_lo - k * L.EAVE_OV
    roof = lambda co: (co.y * PPM, L.ROOF_Y0 + abs(co.x - xe) * ROOF_K)  # noqa: E731
    eave = lambda co: (co.y * PPM, L.EAVE_Y0 + (co.z - ze) * PPM)       # noqa: E731
    sec = [(xe, ze), (x_hi, z_hi), (x_hi, z_hi + T), (xe, ze + T)]
    return slab(sec, lambda u, y, z: (u, y, z), y0, y1, [P("soffit"), P("blank"), roof, eave],
                P("trim"))


def dock_roof():
    o, T = 0.10, 0.16
    ze = L.DOCK_LO - o * DOCK_K
    roof = lambda co: (co.x * PPM, L.ROOF_Y0 + (co.y - DY + o) * ROOF_K)    # noqa: E731
    sec = [(DY - o, ze), (0.0, L.DOCK_HI), (0.0, L.DOCK_HI + T), (DY - o, ze + T)]
    return slab(sec, lambda u, x, z: (x, u, z), DX0 - o, DX1 + o,
                [P("soffit"), P("blank"), roof, P("trim")], P("trim"))


# ================================================================== solids
def box(x0, x1, y0, y1, z0, z1, side, top=None, bottom=None):
    return SB.box(Builder(), x0, x1, y0, y1, z0, z1, side, top or side, bottom or side)


def fold(name, k, n):
    """U of corner *k* of *n* round a turned solid: the region once each way,
    so it closes without a seam."""
    x, _y, w, _h, _p = L.R[name]
    return x + w * (1.0 - abs(1.0 - 2.0 * k / n))


def turned(cx, cy, prof, n, fns):
    """A solid turned about a vertical axis: *prof* (radius across flats, z)
    from the foot up, a last radius of 0 for a point; a UV function a ring,
    then the top's and the bottom's."""
    B = Builder()
    rings = [[(x, y, z) for x, y in SB.circle(cx, cy, r / math.cos(math.pi / n), n)] if r else
             [(cx, cy, z)] * n for r, z in prof]
    for lo, hi, fn in zip(rings, rings[1:], fns):
        for k in range(n):
            j = (k + 1) % n
            B.face([lo[k], lo[j], hi[j], hi[k]], fn)
    if prof[-1][0]:
        B.face(rings[-1], fns[-2])
    B.face(list(reversed(rings[0])), fns[-1])
    return B


# --------------------------------------------------------------- the ducts
DUCT_Y = (4.0, 5.6)
DUCT_R, DUCT_X, DUCT_Z0, DUCT_Z1 = 0.25, -0.66, 5.75, 8.35


def duct(y, level):
    """An extract duct: out of the gable over the lean-to's roof, up past the
    rake, a cowl on top. One mitred bend, two on the near tiers."""
    n = DUCT_SIDES[level]
    x, v0, w, _h, p = L.R["duct"]
    b = 0.22
    brim = DUCT_Z1 - 0.18           # LOD3's two solids stand clear of all
    path = [(-GAP if far(level) else 0.10, DUCT_Z0), (DUCT_X, DUCT_Z0),
            (DUCT_X, brim - GAP if far(level) else DUCT_Z1)]
    if cut(level):
        path[1:2] = [(DUCT_X + b, DUCT_Z0), (DUCT_X, DUCT_Z0 + b)]
    path = [Vector(q) for q in path]
    dirs = [(q - o).normalized() for o, q in zip(path, path[1:])]
    norms = [Vector((d.y, -d.x)) for d in dirs]
    mits = [norms[0]] + [(a + c) / (1.0 + a.dot(c)) for a, c in zip(norms, norms[1:])] + [norms[-1]]
    r = DUCT_R / math.cos(math.pi / n)
    ab = [(r * math.cos(t), r * math.sin(t)) for t in
          [(k + 0.5) * 2.0 * math.pi / n for k in range(n)]]
    B, rings, run = Builder(), [], [0.0]
    for q, m in zip(path, mits):
        rings.append([(q.x + m.x * e, y + a, q.y + m.y * e) for a, e in ab])
    for o, q in zip(path, path[1:]):
        run.append(run[-1] + (q - o).length)
    for i in range(len(path) - 1):
        for k in range(n):
            j = (k + 1) % n
            u0, u1 = fold("duct", k, n), fold("duct", k + 1, n)
            va, vb = v0 + run[i] * p, v0 + run[i + 1] * p
            B.face([rings[i][k], rings[i][j], rings[i + 1][j], rings[i + 1][k]],
                   [(u0, va), (u1, va), (u1, vb), (u0, vb)])
    B.face(rings[0], P("duct"))
    B.face(list(reversed(rings[-1])), P("duct"))
    c, d = P("cowl"), P("drum")
    hat = turned(DUCT_X, y, [(0.36, brim), (0.36, DUCT_Z1 + 0.24), (0.0, DUCT_Z1 + 0.42)],
                 n, [c, c, c, d])
    return [B, hat]


# ---------------------------------------------------------- the roof's plant
FANS = (bay_x(2, 0.0), bay_x(4, 0.0), bay_x(6, 0.0))        # on the ridge
VENTS = ((bay_x(1, 3.6), 5.2), (bay_x(5, 0.8), 12.4))
FAN_R, FAN_B = 0.50, 0.42


def roof_z(y):
    return L.EAVE + L.ROOF_T + L.TAN * (YC - abs(y - YC))


def fan(cx, level):
    n, z = FAN_SIDES[level], roof_z(YC)
    x, y, w, h, _p = L.R["fan_t"]
    side = lambda co: (L.R["fan_s"][0] + 17.0, L.R["fan_s"][1] + (co.z - z - 0.38) * 40.0)  # noqa
    top = lambda co: (x + w / 2 + (co.x - cx) / 1.3 * w, y + h / 2 + (co.y - YC) / 1.3 * h)  # noqa
    foot = z - L.TAN * FAN_B - SUNK
    drum = turned(cx, YC, [(FAN_R, z + 0.38), (FAN_R, z + 0.80)], n, [side, top, P("drum")])
    if far(level):
        r = 0.45
        zf = z + GAP - L.TAN * r        # one block astride the ridge, clear of it
        sec = [(YC - r, zf), (YC, z + GAP), (YC + r, zf), (YC + r, z + 0.80), (YC - r, z + 0.80)]
        d = P("duct")
        return [slab(sec, lambda u, x, zz: (x, u, zz), cx - r, cx + r, [d, d, d, top, d], d)]
    return [box(cx - FAN_B, cx + FAN_B, YC - FAN_B, YC + FAN_B, foot, z + 0.38 + SUNK, P("flash")),
            drum]


def vent(cx, cy, level):
    z, n = roof_z(cy), (8, 5, 3)[level]
    v = P("vent")
    return turned(cx, cy, [(0.09, z - 0.10), (0.09, z + 0.75)], n, [v, v, v])


# ---------------------------------------------------------------- the dock
def dock_fittings(level):
    """The shelter's pads round the door, bumpers and the leveller's lip."""
    y0, y1, c = DY - SHELTER_OUT, DY, L.DOCK_X
    w, h, z = L.SHELTER[0] / 2.0, L.SHELTER[1], L.SHELTER_Z
    d, dt = L.DOOR[0] / 2.0, L.DOCK_Z + L.DOOR[1]
    front = reg(Frame((c - w, y0), (c + w, y0)), "shelter", 0.0, z)
    rub = P("rubber")
    if far(level):                      # one box with the door painted on it
        return [box(c - w, c + w, y0, y1 - GAP, z, z + h, [front, rub, rub, rub], rub, rub)]
    ring = [(c - w, z), (c - d, z), (c - d, dt), (c + d, dt), (c + d, z), (c + w, z),
            (c + w, z + h), (c - w, z + h)]
    B = Builder()
    for p, q in SB.edges(ring):
        B.face([(p[0], y1, p[1]), (q[0], y1, q[1]), (q[0], y0, q[1]), (p[0], y0, p[1])], rub)
    SB.fill_planar(B, [ring], lambda x, zz: (x, y0, zz), front)
    SB.fill_planar(B, [ring], lambda x, zz: (x, y1, zz), rub)
    out = [B]
    if cut(level):
        out += [box(c + s * 1.02 - 0.13, c + s * 1.02 + 0.13, y1 - 0.18, y1, 0.55, 1.05, rub)
                for s in (-1, 1)]
        out.append(box(c - 0.95, c + 0.95, y1 - 0.16, y1, L.DOCK_Z - 0.08, L.DOCK_Z,
                       P("riser"), P("tread")))
    return out


SHELTER_OUT = 0.25
STAIR_N, STAIR_GO, STAIR_LAND = 7, 0.27, 1.05       # risers, going, landing
STAIR_Y = (-1.50, 0.0)                              # against the hall's wall


def stair_profile():
    """The stair in (out from the house, z): its landing at the side door's
    sill, then its treads."""
    r = L.DOCK_Z / STAIR_N
    pts, d = [(0.0, L.DOCK_Z), (STAIR_LAND, L.DOCK_Z)], STAIR_LAND
    for k in range(1, STAIR_N):
        pts += [(d, L.DOCK_Z - k * r), (d + STAIR_GO, L.DOCK_Z - k * r)]
        d += STAIR_GO
    return pts + [(d, 0.0)], d


def stair(level):
    top, run = stair_profile()
    zu, g0 = L.DOCK_Z - 0.22, GAP if far(level) else 0.0
    prof = ([(g0, L.DOCK_Z), (STAIR_LAND, L.DOCK_Z), (run, 0.0), (g0, 0.0)] if far(level)
            else top + [(run - 0.25, 0.0), (STAIR_LAND - 0.12, zu), (0.0, zu)])
    y0, y1 = STAIR_Y[0], STAIR_Y[1] - g0
    B = Builder()
    for (da, za), (db, zb) in SB.edges(prof):
        riser = abs(da - db) < EPS and da > EPS
        ramp = far(level) and db > da and za > zb       # the treads as one slope
        B.face([(DX0 - da, y0, za), (DX0 - db, y0, zb), (DX0 - db, y1, zb), (DX0 - da, y1, za)],
               P("slope" if ramp else "riser" if riser else "tread"))
    for y in (y0, y1):
        SB.fill_planar(B, [prof], lambda d, z, y=y: (DX0 - d, y, z), P("riser"))
    out = [B]
    if cut(level):
        x = DX0 - STAIR_LAND + 0.16
        out.append(box(x - 0.04, x + 0.04, y0 + 0.02, y0 + 0.10, 0.0, zu + SUNK, P("steel")))
    return out


FLIGHT = HR.Flight(*STAIR_Y, DX0, -1.0, [(0.0, 0.0)] + stair_profile()[0], axis="x", lean=True)


# -------------------------------------------------------- canopy and sign
CANOPY = (-2.75, -0.20, L.OY0 - 1.15, L.OY0, 2.72, 2.90)
SIGN_X = 3 * BAY                        # on the hall's middle line
SIGN_OUT = 0.08


def canopy(level):
    x0, x1, y0, y1, z0, z1 = CANOPY
    c = P("canopy")
    if far(level):
        return [box(x0, x1, y0, y1 - GAP, z0, z1, c, P("flash"), P("soffit"))]
    out = [box(x0, x1, y0, y1, z0, z1, c, P("flash"), P("soffit"))]
    out.append(box(x0 + 0.06, x0 + 0.16, y0 + 0.06, y0 + 0.16, 0.0, z0 + SUNK, c))
    return out


def sign(level):
    a, b, z = SIGN_X - L.SIGN_W / 2.0, SIGN_X + L.SIGN_W / 2.0, L.SIGN_Z
    front = reg(Frame((a, -SIGN_OUT), (b, -SIGN_OUT)), "sign", 0.0, z)
    s = P("strip")
    return box(a, b, -SIGN_OUT, -GAP if far(level) else 0.0, z, z + L.SIGN_H, [front, s, s, s], s, s)


# ---------------------------------------------------- the skip and the bins
SKIP_AT = (X1 + 0.35, 0.15)
BINS_AT = ((X1 + 0.35, 4.75), (X1 + 1.75, 4.75))


def skip():
    """An open roll-off skip, part full of offcuts."""
    (x0, y0), (w, d, h) = SKIP_AT, L.SKIP
    x1, y1, t = x0 + w, y0 + d, 0.10
    side = lambda a, b: reg(Frame(a, b), "skip_s" if a[0] == b[0] else "skip_e", 0.0, 0.0)  # noqa
    ring = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    inn = [(x0 + t, y0 + t), (x1 - t, y0 + t), (x1 - t, y1 - t), (x0 + t, y1 - t)]
    B, zf = Builder(), h - 0.65
    for (p, q), (i, j) in zip(SB.edges(ring), SB.edges(inn)):
        B.face([p + (0.0,), q + (0.0,), q + (h,), p + (h,)], side(p, q))
        B.face([p + (h,), q + (h,), j + (h,), i + (h,)], P("skip"))
        B.face([i + (h,), j + (h,), j + (zf,), i + (zf,)], P("skip_in"))
    B.face([p + (zf,) for p in inn], P("scrap"))
    B.face([p + (0.0,) for p in reversed(ring)], P("blank"))
    return B


def bins():
    out, (w, d, h) = [], L.BIN
    for x, y in BINS_AT:
        front = reg(Frame((x, y), (x + w, y)), "bin", 0.0, 0.0)
        B, b, lid = Builder(), P("bin"), P("lid")
        lo, hi = h - 0.18, h
        for face, fn in (
                ([(x, y, 0), (x + w, y, 0), (x + w, y, lo), (x, y, lo)], front),
                ([(x + w, y, 0), (x + w, y + d, 0), (x + w, y + d, hi), (x + w, y, lo)], b),
                ([(x + w, y + d, 0), (x, y + d, 0), (x, y + d, hi), (x + w, y + d, hi)], b),
                ([(x, y + d, 0), (x, y, 0), (x, y, lo), (x, y + d, hi)], b),
                ([(x, y, lo), (x + w, y, lo), (x + w, y + d, hi), (x, y + d, hi)], lid),
                ([(x, y + d, 0), (x + w, y + d, 0), (x + w, y, 0), (x, y, 0)], P("blank"))):
            B.face(face, fn)
        out.append(B)
    return out


# ================================================================ downpipes
PIPES = [(n, s, z, k) for n, z, k, at in (
    ("front", L.EAVE, L.TAN, (0.30, 2 * BAY, X1 - 0.30)),
    ("rear", L.EAVE, L.TAN, (0.30, 2 * BAY, 4 * BAY, X1 - 0.30)),
    ("office left", L.OFF_LO, (L.OFF_HI - L.OFF_LO) / -L.OX0, (0.30, L.OY1 - L.OY0 - 0.30)),
    ("store right", L.STO_LO, (L.STO_HI - L.STO_LO) / (L.SX1 - X1), (Y1 - L.SY0 - 0.30,)))
    for s in at]


def far_pipes():
    """LOD3's downpipes on the street front: straight three-sided bars, clear
    of the wall and the soffit."""
    v0, v1 = L.PIPE_STRIP
    fn = lambda co: (co.z * PPM, (v0 + v1) / 2.0)                       # noqa: E731
    return [turned(s, -0.10, [(0.035, 0.05), (0.035, z - 0.10 * k - 0.03)], 3, [fn] * 3)
            for n, s, z, k in PIPES if n == "front"]


def pipe(p):
    n, s, z, k = p
    w = spec(n)
    return DP.eave_pipe(w.p0, w.p1, s, z, k, L.EAVE_OV)


# ============================================================== roof safety
PAINT = RS.Paint(L.ATLAS, strip=L.PIPE_STRIP)
PAINT_STEEL = RS.Paint(L.ATLAS, patch=L.PATCHES["steel"])
EDGE = L.EAVE - L.EAVE_OV * L.TAN + L.ROOF_T
LADDER_X = bay_x(6, 2.7)
LADDER = RS.WallLadder(RS.Eave((X1, Y1), (0.0, Y1), L.EAVE, L.EAVE_OV, EDGE, L.TAN), X1 - LADDER_X,
                       lean=True)
# one snow guard over the goods door, the personnel door, the stair and the dock
GUARDS = [(RS.Eave((0.0, 0.0), (X1, 0.0), L.EAVE, L.EAVE_OV, EDGE, L.TAN),
           bay_x(2, 0.2), bay_x(5, 5.2))]


# ================================================================= assembly
def build_lod(level):
    ridge = [((0.0, YC, L.EAVE + L.LID + L.TAN * YC), (X1, YC, L.EAVE + L.LID + L.TAN * YC))]
    hall = shell(hall_walls(), level, ridges=ridge)
    parts = [shell(w, level) for w in (office_walls(), store_walls(), dock_walls(level))]
    parts += [hall_roof(), dock_roof(),
              lean_roof(L.OX0, 0.0, L.OFF_LO, L.OFF_HI, L.OY0 - L.RAKE, L.OY1 + L.RAKE),
              lean_roof(L.SX1, X1, L.STO_LO, L.STO_HI, L.SY0 - L.RAKE, Y1 + L.RAKE)]
    loose = [skip()] + bins()
    on = canopy(level) + dock_fittings(level) + stair(level) + [sign(level)]
    for x in FANS:
        on += fan(x, level)
    for y in DUCT_Y:
        on += duct(y, level)
    if far(level):
        loose += on + far_pipes()
    else:
        parts += on + [vent(x, y, level) for x, y in VENTS]
    parts = [to_object(B, "tmp_%d" % i) for i, B in enumerate(parts)]
    parts += [to_object(B, n) for B, n in DP.solids([pipe(p) for p in PIPES], *PIPE_MODES[level],
                                                    L.PIPE_STRIP, L.ATLAS)]
    obj = union(to_object(hall, "tmp_hall"), parts, snap=asset_build.SNAP)
    obj.name = "{}_LOD{}".format(ASSET, level)
    obj.data.name = obj.name + "_mesh"
    tidy(obj, level)
    for B in loose:
        bmesh.ops.recalc_face_normals(B.bm, faces=B.bm.faces[:])
    kit = RS.solids([LADDER], level, PAINT, extents=True) \
        + RS.snow_guards(GUARDS, GUARD_MODES[level], PAINT) + HR.solids([FLIGHT], level, PAINT_STEEL)
    RS.append(obj, [(B, "loose%d" % i) for i, B in enumerate(loose)] + kit, check=True)
    return obj


def tidy(obj, level):
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=1e-4)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    # coplanar leftovers of the tiles and the boolean, keeping UV seams
    bmesh.ops.dissolve_limit(bm, angle_limit=0.001, verts=bm.verts[:], edges=bm.edges[:],
                             delimit={'UV', 'MATERIAL'})
    bmesh.ops.triangulate(bm, faces=bm.faces[:], quad_method='BEAUTY', ngon_method='BEAUTY')
    if any(f.calc_area() < 1e-8 for f in bm.faces):
        bmesh.ops.dissolve_degenerate(bm, dist=1e-5, edges=bm.edges[:])
        bmesh.ops.triangulate(bm, faces=bm.faces[:], quad_method='BEAUTY', ngon_method='BEAUTY')
    flat = [f for f in bm.faces if f.calc_area() < 1e-8]
    if flat:
        raise ValueError("LOD%d keeps %d zero-area triangles, e.g. at %s"
                         % (level, len(flat), tuple(flat[0].calc_center_median())))
    for f in bm.faces:
        f.smooth = False
    bm.to_mesh(obj.data)
    bm.free()


# =================================================================== checks
def check_layout():
    """What has to agree before any geometry is worth looking at."""
    bad = []
    for w in WALLS:
        for i, o in enumerate(w.items):
            if o.hole[0] < 0.2 or o.hole[1] > w.fr.L - 0.2:
                bad.append("%s: the %s is within 0.2 m of its end" % (w.name, o.kind))
            if o.floor:
                bad += DF.problems(o.floor, "%s's %s" % (w.name, o.kind), o.rect, o.depth)
            bad += ["%s: the %s and the %s are within 0.2 m" % (w.name, o.kind, q.kind)
                    for q in w.items[i + 1:] if SB.overlap(o.hole, q.hole, 0.2)]
            for a, b, _z0, _z1, _fn in w.tiles:
                if a - EPS < o.s < b + EPS and not (a + 0.08 < o.hole[0] and o.hole[1] < b - 0.08):
                    bad.append("%s: the %s at %.2f crosses a bay line" % (w.name, o.kind, o.s))
            if o.hole[3] > min(w.top(o.hole[0]), w.top(o.hole[1])) - L.LID - 0.1:
                bad.append("%s: the %s reaches the eave" % (w.name, o.kind))
        avoid = [(o.kind, o.hole[0], o.hole[1]) for o in w.items]
        if w.name == "front":
            avoid += [("dock", DX0 - 0.1, DX1 + 0.1), ("sign", SIGN_X - L.SIGN_W / 2.0,
                                                      SIGN_X + L.SIGN_W / 2.0),
                      ("stair", DX0 - stair_profile()[1], DX0)]
        if w.name == "rear":
            avoid.append(("ladder",) + LADDER.span())
            bad += RS.problems(LADDER, "the wall ladder", avoid[:-1])
        for p in PIPES:
            if p[0] == w.name:
                bad += DP.problems(pipe(p), "%s's pipe at %.2f" % (w.name, p[1]), avoid)
    if LADDER.length > RS.CAGE_LADDER:
        bad.append("the wall ladder needs a cage")
    bad += HR.problems(FLIGHT, "the dock's handrail", door_w=L.WALK_LEAF[0], door_c=DY / 2.0)
    if L.SIGN_Z < L.WIN_SILL + L.WIN[1] + 0.2 or L.SIGN_Z + L.SIGN_H > L.EAVE - 0.05:
        bad.append("the sign's board crowds the windows or the eave")
    if DX0 - stair_profile()[1] < WALK_X + 3.0:
        bad.append("the stair's foot crowds the personnel door")
    if L.SHELTER_Z + L.SHELTER[1] > L.DOCK_LO - 0.1:
        bad.append("the shelter is higher than its house")
    if CANOPY[4] < L.ENT[1] + 0.05 or DUCT_X + DUCT_R > -L.RAKE - 0.05:
        bad.append("the canopy or the ducts clash")
    # the skip and the bins: in the recess, clear of the hall, the store and its door
    for (x, y), (w, d, _h) in [(SKIP_AT, L.SKIP)] + [(q, L.BIN) for q in BINS_AT]:
        if x < X1 + 0.3 or x + w > X1 + L.STORE_AT - 0.7 or y < 0.0 or y + d > L.SY0 - 0.3:
            bad.append("the skip or a bin at (%.2f, %.2f) leaves its place" % (x, y))
    # nothing before the goods door's or the dock's 6 m
    if CANOPY[1] > GOODS_X - 3.0 or DX0 - stair_profile()[1] < GOODS_X + 3.0:
        bad.append("something stands before the goods door")
    return bad


def build_all():
    """Build every tier; the tier bookkeeping is asset_build's."""
    return BUILD.build_all(check_layout, build_lod)


# ==================================================================== facts
def facts():
    """The geometry facts sidecar's per-asset half, in the build frame. The
    footprint is the outer wall faces, the dock house's included. One storey:
    the hall, the office and the cold store inside 0.2 m walls; the dock
    house's floor, 1.2 m up, is none of its own, so its two doors state no
    storey."""
    def door(door_id, kind, wall, item, leaf, main=False, off=0.0, **kw):
        w = spec(wall)
        o = next(o for o in w.items if o.kind == item)
        return model_facts.wall_door(door_id, kind, w.p0, w.p1, o.s + off, o.z, *leaf, main, **kw)
    t = 0.4
    area = ((X1 - t) * (Y1 - t) + (-L.OX0 - t) * (L.OY1 - L.OY0 - t)
            + (L.SX1 - X1 - t) * (Y1 - L.SY0 - t))
    leaf_off = -L.ENT[0] / 2.0 + 4.5 / PPM + L.ENT_LEAF[0] / 2.0
    return {
        "hero": False,
        "dwellings": 0,
        "footprint": [(L.OX0, L.OY0), (0.0, L.OY0), (0.0, 0.0), (DX0, 0.0), (DX0, DY), (DX1, DY),
                      (DX1, 0.0), (X1, 0.0), (X1, L.SY0), (L.SX1, L.SY0), (L.SX1, Y1), (0.0, Y1),
                      (0.0, L.OY1), (L.OX0, L.OY1)],
        "storeys": [(0.0, area)],
        "doors": [door("office", "entrance", "office front", "entry", L.ENT_LEAF, True, leaf_off),
                  door("goods", "vehicle", "front", "goods", L.GOODS),
                  door("hall", "service", "front", "walk", L.WALK_LEAF),
                  door("dock", "vehicle", "dock front", "dock", L.DOOR, storey=None),
                  door("dock_side", "service", "dock left", "walk", L.WALK_LEAF, storey=None),
                  door("cold_store", "store", "store front", "walk", L.WALK_LEAF)],
        "passages": [],
    }


if __name__ == "__main__":
    BUILD.main(build_all, facts)
