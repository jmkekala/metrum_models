# SPDX-License-Identifier: GPL-3.0-or-later

"""Deterministic rebuild of huonekalutehdas_lautaverhous, all four LOD tiers.

    blender --background source.blend --python build.py

builds, exports, renders preview.png and variants.png, and writes the facts
sidecar; `-- facts` and `-- variants` after it do one thing alone. Regenerate
the textures first (python3 facade_atlas.py export): the UVs index into the
atlas, and the renders read it.

A Finnish furniture factory of about 1970-1995 in painted vertical boards: a
composite, not any real works. Build frame: x left to right from the street, y
from the front to the rear, the hall's front left corner at the origin.

    hall         x 0-36, y 0-15, nine modules of 4 m, eaves 4.8, a 1:4 roof with
                 its ridge along the street
    wing         x 0-11, y -11-0, the office, its gable to the street, its
                 lower 1:4 roof running into the hall's in two valleys
    dock house   on the hall's front, its floor 1.2 m up, a stair on its left
    board store  a lean-to on the right gable, open to the street, with stacks
    silos        two beside the store, each with its cyclone, fed by one duct
                 that comes off the hall's roof

Construction. Every volume is a closed solid: walls of tiles cut round their
openings, a floor, and a lid inside its roof slab. They, the slabs, the
store's walls and stacks, the dock, canopy, downpipes, silos, duct, roof
ladder and walkway are unioned with Blender's exact boolean. Fans, vents and
the duct's drops stand GAP clear of the sheet and so cut nothing in it; on
LOD3 whatever stands against a wall does the same. The wall ladder, the
silo's caged ladder, the snow guards and the stair's rails touch nothing and
are appended after the cleanup, checked for clashes.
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
PPM, TAN, T = L.PPM, L.TAN, L.ROOF_T
EPS = 1e-6
SUNK = 0.05             # what stands on something else runs this far into it
GAP = 0.002             # or stands this far clear of it

X1, Y1, YC = L.HX1, L.HY1, L.HY1 / 2.0
WX, WY, WC = L.WX1, L.WY0, L.WX1 / 2.0
DX0, DX1, DY = L.DOCK_X - L.DOCK_W / 2.0, L.DOCK_X + L.DOCK_W / 2.0, -L.DOCK_OUT


# ================================================================== tiers
def cut(level):
    """Openings are recessed on the close tiers and painted flush after."""
    return level < 2


def far(level):
    return level == 3


PIPE_MODES = ((8, True), (4, True))     # then far_pipes(), then none
GUARD_MODES = ((RS.GUARD_V, "box", "prism"), (RS.GUARD_V, "prism", "tetra"),
               (((RS.GUARD_V[0][0], RS.GUARD_V[1][1]),), "prism", None), None)
ROOF_MODES = ((1, True), (2, False), (6, False), (None, False))
SILO_SIDES = (16, 12, 8, 8)
DUCT_SIDES = (12, 8, 6, 4)
FAN_SIDES = (12, 8, 4, 3)


# ================================================================ UV helpers
def P(name):
    return SB.uv_patch(L.PATCHES[name])


def reg(fr, name, s0, z0):
    """Region *name* at its own density, its lower-left corner at (s0, z0)."""
    x, y, w, h, p = L.R[name]
    return SB.uv_region(fr, (x, y, w, h), s0, z0, p)


def uv_boards(fr, a, shift, back=0.0):
    """The board band from its metre *shift* at *a* along the wall, V the
    height less *back*."""
    return lambda co: ((fr.s_of(co) - a + shift) * PPM, L.BAND_Y0 + (co.z - back) * PPM)


def uv_corner(co):
    x, y, w, _h, p = L.R["corner"]
    return (x + w / 2.0, y + co.z * p)


def uv_far(fr, name, a):
    """LOD3: one of the atlas's wall pictures, whole, on the wall from *a*."""
    (x, y, w, h), length, top = L.FAR[name][:3]
    return lambda co: (x + (fr.s_of(co) - a) / length * w, y + co.z / top * h)


# ==================================================================== walls
class Opening:
    """One opening on a wall: its picture's rectangle *hole* on the wall
    plane, casing included, the reveal *rect* inside it, and the depth."""

    def __init__(self, kind, s, z=0.0):
        self.kind, self.s, self.z = kind, s, z
        (w, h), self.depth, self.name = {
            "win": (L.WIN, L.WIN_D, "win"), "entry": (L.ENT, L.ENT_D, "entry"),
            "walk": (L.WALK, L.WALK_D, "walk"), "bdoor": (L.BDOOR, L.BDOOR_D, "bdoor"),
            "dock": (L.DOOR, L.DOOR_D, "shelter"),
            "louvre": (L.LOUVRE, 0.0, "louvre"),
            "sign": ((L.SIGN_W, L.SIGN_H), 0.0, "sign")}[kind]
        self.rect = (s - w / 2.0, s + w / 2.0, z, z + h)
        e = L.CASE if kind in ("win", "entry", "walk", "bdoor") else 0.0
        self.hole = (self.rect[0] - e, self.rect[1] + e, z - (e if kind == "win" else 0.0),
                     z + h + e)
        self.floor = L.FLOORS.get(kind) if z == 0.0 else None

    def points(self):
        return [(s, z) for r in (self.hole, self.rect) for s, z in SB.rect_poly(r)]

    def flat(self, level):
        return not cut(level) or not self.depth

    def foot(self, level):
        """The wall foot's detour round an opening standing on it."""
        s0, s1, z0, z1 = self.hole
        return [(s0, z0), (s0, z1), (s1, z1), (s1, z0)]

    def build(self, B, fr, level, pts):
        if self.kind == "dock":     # the door inside the shelter's picture
            fn = reg(fr, "shelter", self.s - L.SHELTER[0] / 2.0, L.SHELTER_Z)
        else:
            fn = reg(fr, self.name, self.hole[0], self.hole[2])
        if self.flat(level):
            B.face([fr.P(s, z) for s, z in threaded(SB.rect_poly(self.hole), pts)], fn)
            return
        s0, s1, z0, z1 = self.rect
        a0, a1, b0, b1 = self.hole
        if self.kind == "win":                      # the casing on the wall plane
            SB.fill_region(B, fr, SB.rect_poly(self.hole), [SB.rect_poly(self.rect)], fn)
        elif self.hole != self.rect:
            inner = DF.notch(self.rect) if self.floor else [(s0, z0), (s0, z1), (s1, z1), (s1, z0)]
            SB.fill_region(B, fr, [(a0, b0)] + inner + [(a1, b0), (a1, b1), (a0, b1)], [], fn)
        side = P("rubber" if self.kind == "dock" else "reveal")
        if self.floor:
            DF.recess(B, fr, self.rect, 0.0, -self.depth, None, [side] * 4, self.floor)
            z0 += DF.T
        else:
            foot = P({"win": "sill", "entry": "conct"}.get(self.kind, "steel"))
            SB.recess(B, fr, SB.rect_poly(self.rect), 0.0, -self.depth, None,
                      [foot, side, side, side])
        B.face([fr.P(s, z, -self.depth) for s, z in SB.rect_poly((s0, s1, z0, z1))], fn)


def threaded(outline, pts):
    """*outline* with every one of *pts* that lies on an edge made a corner
    of it, so faces that meet along the edge meet on the same vertices."""
    out = []
    for (ax, az), (bx, bz) in SB.edges(outline):
        out.append((ax, az))
        dx, dz = bx - ax, bz - az
        ll = dx * dx + dz * dz
        if ll < 1e-10:
            continue
        on = set()
        for px, pz in pts:
            t = ((px - ax) * dx + (pz - az) * dz) / ll
            if 1e-5 < t < 1.0 - 1e-5 and abs((px - ax) * dz - (pz - az) * dx) < 1e-5 * math.sqrt(ll):
                on.add((round(t, 7), px, pz))
        last = 0.0
        for t, px, pz in sorted(on):
            if t - last > 1e-5:
                out.append((px, pz))
                last = t
    return SB.dedupe(out)


class Wall:
    """One wall: its plan ends, its top as a function of s (with a *crest* for
    a gable), its openings, and its tiles (s0, s1, z0, z1 or None for the
    wall's top, uv). Each opening lies within one tile, or stands on its foot."""

    def __init__(self, name, p0, p1, top, items=(), crest=None):
        self.name, self.p0, self.p1, self.top, self.crest = name, p0, p1, top, crest
        self.fr, self.items = Frame(p0, p1), list(items)
        self.tiles, self.mid, self.far = [], [], []

    def corners(self, left=True, right=True):
        """The white corner boards at the wall's ends."""
        ln = self.fr.L
        self.tiles += [(a, b, 0.0, None, uv_corner) for on, a, b in (
            (left, 0.0, L.CORNER), (right, ln - L.CORNER, ln)) if on]
        self.lo, self.hi = L.CORNER * bool(left), ln - L.CORNER * bool(right)
        return self

    def row(self, z0, z1, stops, seed, back=0.0, shifts=None):
        """A row of board tiles between *stops*, each from its own board."""
        n = len(stops) - 1
        for a, b, u in zip(stops, stops[1:], shifts or L.shifts(n, seed)):
            p, q = max(a, self.lo), min(b, self.hi)
            self.tiles.append((p, q, z0, z1, uv_boards(self.fr, a, u, back)))
        return self

    def plain(self, a, b, z0, z1, name="blank"):
        self.tiles.append((a, b, z0, z1, P(name)))
        return self

    def broad(self, stops, seed, split=None, back=0.0, shifts=None):
        """LOD2's tiles: whole boards from the ground to the eave, or to a
        gable's *split*, in fewer and longer runs, and the corner boards."""
        keep, self.tiles = self.tiles, [t for t in self.tiles if t[4] is uv_corner]
        self.row(0.0, split, stops, seed, shifts=shifts)
        if split:
            self.row(split, None, [0.0, self.fr.L], seed + 1, back)
        self.tiles, self.mid = keep, self.tiles
        return self

    def distant(self, *spans):
        """LOD3's tiles: (from, to, picture)."""
        self.far = [(a, b, 0.0, None, uv_far(self.fr, n, a) if n else
                     uv_boards(self.fr, a, 5.0))
                    for a, b, n in spans]
        return self

    def _use(self, level):
        if far(level) and self.far:
            return self.far, []
        return (self.mid if level == 2 and self.mid else self.tiles), self.items

    def points(self, level):
        """Every corner on this wall, (s, z)."""
        tiles, items = self._use(level)
        out = [p for o in items for p in o.points()]
        for a, b, z0, z1, _fn in tiles:
            out += [(a, z0), (b, z0)] + ([(a, z1), (b, z1)] if z1 is not None else
                                         [(a, self.top(a)), (b, self.top(b))])
        return out

    def build(self, B, level, shared):
        fr = self.fr
        tiles, items = self._use(level)
        pts = self.points(level) + [(fr.s_of(c), c.z) for c in shared if abs(fr.out_of(c)) < 1e-5
                                    and min(abs(fr.s_of(c)), abs(fr.s_of(c) - fr.L)) < 1e-5]
        for a, b, z0, z1, fn in tiles:
            hi = z1 if z1 is not None else 99.0
            mine = sorted((o for o in items if a - EPS < o.s < b + EPS and
                           z0 - EPS < o.hole[2] < hi - EPS), key=lambda o: o.s)
            low = [o for o in mine if abs(o.hole[2] - z0) < EPS]
            line = [(a, z0)] + [p for o in low for p in o.foot(level)] + [(b, z0)]
            if z1 is None:
                line.append((b, self.top(b)))
                if self.crest is not None and a + EPS < self.crest < b - EPS:
                    line.append((self.crest, self.top(self.crest)))
                line.append((a, self.top(a)))
            else:
                line += [(b, z1), (a, z1)]
            holes = [threaded(SB.rect_poly(o.hole), pts)
                     for o in mine if o not in low]
            SB.fill_region(B, fr, threaded(line, pts), holes, fn, quad=True)
        for o in items:
            o.build(B, fr, level, pts)


def shell(walls, level, count=2, ridges=()):
    """Walls round a plan, closed with a floor and a lid."""
    B = Builder()
    shared = [Vector(w.fr.P(s, z)) for w in walls for s, z in w.points(level)]
    for w in walls:
        w.build(B, level, shared)
    SB.close_solid(B, P("blank"), count=count, ridges=ridges)
    return B


def every(length, *at):
    return [0.0] + list(at) + [length]


def hall_walls():
    ze, d = L.HALL_H, L.Z_DRIP
    flat = lambda s: ze                                                 # noqa: E731
    gable = lambda s: ze + TAN * (YC - abs(s - YC))                     # noqa: E731
    mods = [4.0 * i for i in range(10)]
    front = Wall("front", (0.0, 0.0), (X1, 0.0), flat,
                 [Opening("win", x, L.WIN_SILL) for x in L.FRONT_WIN]).corners()
    front.plain(L.CORNER, WX, 0.0, d)
    front.row(0.0, d, [WX, 16.0, 20.0] + mods[6:], 11).row(d, None, [L.CORNER, WX, 15.0, 18.6] + mods[6:], 12)
    front.broad([WX, 20.0, 28.0, X1], 11)
    front.mid.append((L.CORNER, WX, 0.0, None, uv_boards(front.fr, 0.0, 5.0)))
    front.distant((0.0, WX, None), (WX, X1, "far_front"))
    right = Wall("right", (X1, 0.0), (X1, Y1), gable, [
        Opening("win", L.RIGHT_WIN, L.WIN_SILL), Opening("bdoor", L.BDOOR_Y)], YC).corners()
    s0, s1 = 5.0, 9.2                               # the board door's own tile
    right.row(0.0, d, [0.0, s0], 21).row(d, L.Z_GABLE, [0.0, s0], 22).row(
        0.0, L.Z_GABLE, [s0, s1], 23).row(0.0, d, [s1, 11.2, Y1], 24).row(
        d, L.Z_GABLE, [s1, 12.6, Y1], 25)
    right.broad([0.0, Y1], 23, L.Z_GABLE, L.G_BACK)
    rear = Wall("rear", (X1, Y1), (0.0, Y1), flat, [
        Opening("win", X1 - x, L.WIN_SILL) for x in L.REAR_WIN] + [
        Opening("walk", X1 - L.REAR_DOOR)] + [
        Opening("louvre", X1 - x, L.LOUVRE_Z) for x in L.REAR_LOUVRE]).corners()
    rear.row(0.0, d, mods, 31).row(d, None, every(X1, 6.0, 10.0, 14.0, 18.0, 22.0, 26.0, 30.0), 32)
    rear.broad([0.0, 12.0, 24.0, X1], 31).distant((0.0, X1, "far_rear"))
    left = Wall("left", (0.0, Y1), (0.0, 0.0), gable, [
        Opening("win", Y1 - y, L.WIN_SILL) for y in L.LEFT_WIN], YC).corners()
    left.row(0.0, d, every(Y1, 5.4, 9.6), 41).row(d, L.Z_GABLE, every(Y1, 4.0, 8.0, 12.0), 42)
    left.broad([0.0, Y1], 41, L.Z_GABLE, L.G_BACK)
    for w, name in ((right, "far_right"), (left, "far_left")):
        w.row(L.Z_GABLE, None, every(Y1, 6.0), 43, L.G_BACK)
        w.distant((0.0, Y1, name))
    return [front, right, rear, left]


def wing_walls():
    ze, d, ln = L.WING_H, L.Z_DRIP, -WY
    flat = lambda s: ze                                                 # noqa: E731
    gable = lambda s: ze + TAN * (WC - abs(s - WC))                     # noqa: E731
    front = Wall("wing front", (0.0, WY), (WX, WY), gable, [
        Opening("win", x, L.WIN_SILL) for x in L.WGABLE_WIN] + [
        Opening("entry", WC, L.W_FLOOR), Opening("sign", WC, L.SIGN_Z)], WC).corners()
    front.row(0.0, d, every(WX, 4.0, 7.0), 51).row(
        d, L.Z_WGABLE, [0.0, WX], 0, shifts=[L.SIGN_SHIFT]).row(
        L.Z_WGABLE, None, every(WX, 5.4), 53, L.W_BACK).broad(
        [0.0, WX], 53, L.Z_WGABLE, L.W_BACK, [L.SIGN_SHIFT]).distant((0.0, WX, "far_wfront"))
    right = Wall("wing right", (WX, WY), (WX, 0.0), flat, [
        Opening("win", y - WY, L.WIN_SILL) for y in L.WRIGHT_WIN]).corners(True, False)
    right.row(0.0, d, every(ln, 4.0, 8.0), 61).row(d, None, every(ln, 5.0), 62).broad(
        [0.0, ln], 61).distant(
        (0.0, ln, "far_wright"))
    back = Wall("wing inside", (WX, 0.0), (0.0, 0.0), gable, (), WC).plain(0.0, WX, 0.0, None)
    left = Wall("wing left", (0.0, 0.0), (0.0, WY), flat, [
        Opening("win", -y, L.WIN_SILL) for y in L.WLEFT_WIN]).corners(False, True)
    left.row(0.0, d, every(ln, 3.6, 7.2), 71).row(d, None, every(ln, 6.0), 72).broad(
        [0.0, ln], 71).distant(
        (0.0, ln, "far_wleft"))
    return [front, right, back, left]


DOCK_K = (L.DOCK_HI - L.DOCK_LO) / L.DOCK_OUT


def dock_walls(level=0):
    """The dock house: concrete to its floor, the boards over it."""
    top = lambda y: L.DOCK_HI + L.LID + y * DOCK_K                      # noqa: E731
    out, w, z = L.DOCK_OUT, L.DOCK_W, L.DOCK_Z
    front = Wall("dock front", (DX0, DY), (DX1, DY), lambda s: top(DY),
                 [Opening("dock", w / 2.0, z)]).corners()
    right = Wall("dock right", (DX1, DY), (DX1, 0.0), lambda s: top(DY + s)).corners(True, False)
    back = Wall("dock inside", (DX1, 0.0), (DX0, 0.0), lambda s: top(0.0)).plain(0.0, w, 0.0, None)
    left = Wall("dock left", (DX0, 0.0), (DX0, DY), lambda s: top(-s), [
        Opening("walk", L.DSIDE_AT, z)]).corners(False, True)
    for wl, seed in ((front, 81), (right, 82), (left, 83)):
        bx, by, _w, _h, p = L.R["base"]
        base = reg(wl.fr, "base", 0.0, 0.0)
        if wl is not front:         # plain concrete, short of the leveller's pit
            base = lambda co, fr=wl.fr: (bx + fr.s_of(co) * L.BASE_SIDE * p, by + co.z * p)  # noqa
        wl.tiles = [(a, b, z, None, fn) for a, b, _z, _t, fn in wl.tiles]
        wl.tiles.append((0.0, wl.fr.L, 0.0, z, base))
        wl.row(z, None, [0.0, wl.fr.L], seed)
    if far(level):                  # one picture each, but the plain right side
        front.distant((0.0, w, "far_dock"))
        left.distant((0.0, out, "far_dside"))
    return [front, right, back, left]


WALLS = hall_walls() + wing_walls() + dock_walls()


def spec(name):
    return next(w for w in WALLS if w.name == name)


# ==================================================================== roofs
def slab(sec, place, a0, a1, fns, end):
    """A slab: the section *sec* of (across, z), counter-clockwise, extruded
    from a0 to a1; place(across, along, z); a UV function an edge, or one."""
    B = Builder()
    fns = fns if isinstance(fns, list) else [fns] * len(sec)
    for (p, q), fn in zip(SB.edges(sec), fns):
        B.face([place(p[0], a0, p[1]), place(q[0], a0, q[1]),
                place(q[0], a1, q[1]), place(p[0], a1, p[1])], fn)
    B.face([place(u, a0, z) for u, z in sec], end)
    B.face([place(u, a1, z) for u, z in reversed(sec)], end)
    return B


ROOF_K = L.ROOF_ROWS / L.ROOF_RUN                           # rows a plan metre
RIDGE_V = L.ROOF_Y0 + L.ROOF_ROWS


def gable_section(c, half, z_wall, over, drop=0.0):
    """A gable slab's section about ridge *c*: walls *half* away with their
    soffit at *z_wall*, eaves *over* further out."""
    a, ze, zr = half + over, z_wall - over * TAN, z_wall + half * TAN
    return [(c - a, ze), (c, zr), (c + a, ze), (c + a, ze + T), (c, zr + T), (c - a, ze + T)]


def hall_roof():
    ze = L.EAVE - L.EAVE_OV * TAN
    roof = lambda co: (co.x * PPM, RIDGE_V - abs(co.y - YC) * ROOF_K)   # noqa: E731
    eave = lambda co: (co.x * PPM, L.EAVE_Y0 + (co.z - ze) * PPM)       # noqa: E731
    return slab(gable_section(YC, YC, L.EAVE, L.EAVE_OV), lambda u, x, z: (x, u, z),
                -L.RAKE, X1 + L.RAKE, [P("soffit"), P("soffit"), eave, roof, roof, eave], P("trim"))


VALLEY = 2.7            # half the width in which the wing's roof runs on into the hall's


def wing_roofs():
    """The wing's slab to the hall's wall, and its middle running on through
    the hall's eave and slope: above the slope it is seen up to the two
    valleys, below it the union takes it."""
    ze = L.WEAVE - L.EAVE_OV * TAN
    roof = lambda co: (co.y * PPM, RIDGE_V - abs(co.x - WC) * ROOF_K)   # noqa: E731
    eave = lambda co: (co.y * PPM, L.EAVE_Y0 + (co.z - ze) * PPM)       # noqa: E731
    fns = [P("soffit"), P("soffit"), eave, roof, roof, eave]
    put = lambda u, y, z: (u, y, z)                                     # noqa: E731
    main = slab(gable_section(WC, WC, L.WEAVE, L.EAVE_OV), put, WY - L.RAKE, 0.0, fns, P("trim"))
    zr = L.WEAVE + WC * TAN     # solid down into the hall, so no void is left under it
    zb, zt = zr - VALLEY * TAN, zr - VALLEY * TAN + T
    mid = slab([(WC - VALLEY, zb), (WC + VALLEY, zb), (WC + VALLEY, zt), (WC, zr + T),
                (WC - VALLEY, zt)], put, 0.0, 2.6, [P("blank"), P("blank"), roof, roof, P("blank")],
               P("blank"))
    return [main, mid]


def store_soffit(x):
    return L.STO_HI - (x - X1) * (L.STO_HI - L.STO_LO) / (L.SX1 - X1)


def store_roof():
    xe = L.SX1 + L.STO_OV
    ze, t = store_soffit(xe), L.SROOF_T
    roof = lambda co: (co.y * PPM, L.ROOF_Y0 + abs(co.x - xe) * ROOF_K)  # noqa: E731
    eave = lambda co: (co.y * PPM, L.EAVE_Y0 + L.EAVE_ROWS + (co.z - ze - t) * PPM)  # noqa: E731
    sec = [(X1, L.STO_HI), (xe, ze), (xe, ze + t), (X1, L.STO_HI + t)]
    return slab(sec, lambda u, y, z: (u, y, z), L.SY0 - L.RAKE, Y1 + L.RAKE,
                [P("innerp"), eave, roof, P("blank")], P("trim"))


def dock_roof():
    o, t = 0.10, 0.12
    ze = L.DOCK_LO - o * DOCK_K
    roof = lambda co: (co.x * PPM, L.ROOF_Y0 + (co.y - DY + o) * ROOF_K)    # noqa: E731
    sec = [(DY - o, ze), (0.0, L.DOCK_HI), (0.0, L.DOCK_HI + t), (DY - o, ze + t)]
    return slab(sec, lambda u, x, z: (x, u, z), DX0 - o, DX1 + o,
                [P("soffit"), P("blank"), roof, P("trim")], P("trim"))


# ================================================================== solids
def box(x0, x1, y0, y1, z0, z1, side, top=None, bottom=None):
    side_ = side if not isinstance(side, list) else side
    first = side if not isinstance(side, list) else side[0]
    return SB.box(Builder(), x0, x1, y0, y1, z0, z1, side_, top or first, bottom or first)


def fold(name, k, n):
    """U of corner *k* of *n* round a turned solid: the region once each way,
    so it closes without a seam."""
    x, _y, w = (L.R.get(name) or L.FAR[name][0])[:3]
    return x + w * (1.0 - abs(1.0 - 2.0 * k / n))


def turned(cx, cy, prof, n, fns):
    """A solid turned about a vertical axis: *prof* (radius across flats, z)
    from the foot up, a last radius of 0 for a point. *fns* has one entry a
    ring, then the top's and the bottom's: a UV function, or (region, v at
    the ring's foot, v at its head) in pixels up a region folded round it."""
    B = Builder()
    rings = [[(x, y, z) for x, y in SB.circle(cx, cy, r / math.cos(math.pi / n), n)] if r else
             [(cx, cy, z)] * n for r, z in prof]
    for lo, hi, fn in zip(rings, rings[1:], fns):
        for k in range(n):
            j = (k + 1) % n
            uv = fn
            if isinstance(fn, tuple):
                name, v0, v1 = fn
                y = (L.R.get(name) or L.FAR[name][0])[1]
                u0, u1 = fold(name, k, n), fold(name, k + 1, n)
                uv = [(u0, y + v0), (u1, y + v0), (u1, y + v1), (u0, y + v1)]
            B.face([lo[k], lo[j], hi[j], hi[k]], uv)
    if prof[-1][0]:
        B.face(rings[-1], fns[-2])
    B.face(list(reversed(rings[0])), fns[-1])
    return B


def seated(B, top):
    """*B*'s foot set GAP over the sheet top(x, y) under each of its corners:
    a solid of its own, so it cuts no triangle of the roof."""
    low = min(v.co.z for v in B.bm.verts)
    for v in B.bm.verts:
        if v.co.z < low + 1e-4:
            v.co.z = top(v.co.x, v.co.y) + GAP
    return B


def clear(parts, axis, at, to):
    """LOD3: the corners of *parts* on the plane *at* moved to *to*, a GAP off
    the wall they stand against, which they then do not cut."""
    for B in parts:
        for v in B.bm.verts:
            if abs(v.co[axis] - at) < 1e-4:
                v.co[axis] = to
    return parts


def swept(path, r, n):
    """A round duct along *path*, mitred at its bends, its length along the
    painted gutter as the downpipes': the hangers read as its flanges."""
    path = [Vector(q) for q in path]
    dirs = [(q - o).normalized() for o, q in zip(path, path[1:])]
    side = dirs[0].cross(Vector((0.0, 1.0, 0.0)))
    if side.length < 0.1:
        side = dirs[0].cross(Vector((1.0, 0.0, 0.0)))
    side.normalize()
    up = side.cross(dirs[0])
    R = r / math.cos(math.pi / n)
    ring = [path[0] + (side * math.cos(t) + up * math.sin(t)) * R
            for t in ((k + 0.5) * 2.0 * math.pi / n for k in range(n))]
    rings, run = [ring], [0.0]
    for i, d in enumerate(dirs):
        nrm = (d + dirs[i + 1]).normalized() if i + 1 < len(dirs) else d
        ring = [q + d * ((path[i + 1] - q).dot(nrm) / d.dot(nrm)) for q in ring]
        rings.append(ring)
        run.append(run[-1] + (path[i + 1] - path[i]).length)
    B, (v0, v1) = Builder(), L.PIPE_STRIP
    for i in range(len(dirs)):
        u0, u1 = run[i] * PPM, run[i + 1] * PPM
        for k in range(n):
            j = (k + 1) % n
            B.face([tuple(rings[i][k]), tuple(rings[i][j]), tuple(rings[i + 1][j]),
                    tuple(rings[i + 1][k])], [(u0, v0), (u0, v1), (u1, v1), (u1, v0)])
    B.face([tuple(q) for q in rings[0]], P("galvd"))
    B.face([tuple(q) for q in reversed(rings[-1])], P("galvd"))
    return B


# --------------------------------------------------------- the board store
STORE_T, HEAD = 0.15, 3.45                      # its walls, the opening's head
SLAB_Z = DF.T
# piles: x, y of the near left corner, packs high
PILES = [(39.24, 5.55, 3), (40.56, 5.75, 2), (39.24, 10.25, 2), (40.56, 10.30, 3),
         (36.24, 10.20, 3), (37.62, 10.30, 2)]

MID_PILES = [PILES[i] for i in (0, 1, 4, 5)]
FAR_PILES = [PILES[i] for i in (0, 1, 4)]        # what the open front shows


def store_parts(level):
    """The store: right and rear walls of boards on studs, a posted front, its
    slab, and the stacks, which stand on it."""
    if far(level):
        return far_store()
    x1, y0, c = L.SX1, L.SY0, L.CORNER
    xi, yi = x1 - STORE_T, Y1 - STORE_T
    ix, iy, iw, _h, ip = L.R["inner"]
    inx = lambda co: (ix + (co.x - X1) / 6.0 * iw, iy + min(co.z, 3.9) * ip)    # noqa: E731
    iny = lambda co: (ix + (co.y - y0) / 10.0 * iw, iy + min(co.z, 3.9) * ip)   # noqa: E731
    white, b = P("case"), P("blank")
    fr, fx = Frame((x1, y0), (x1, Y1)), Frame((x1, Y1), (X1, Y1))
    ff = Frame((X1, y0), (x1, y0))
    top = lambda x: store_soffit(x) + 0.07                              # noqa: E731
    zr = top(x1)
    side = uv_boards(fr, 0.0, 6.2)
    out = [box(xi, x1, y0 + c, Y1 - c, 0.0, zr, [b, side, b, iny], b, b)]
    cb = uv_corner
    out += [box(xi, x1, y0, y0 + c, 0.0, zr, [cb, cb, cb, white], b, b),
            box(x1 - c, x1, Y1 - c, Y1, 0.0, zr, [white, cb, cb, white], b, b)]
    put = lambda u, y, z: (u, y, z)                                     # noqa: E731
    xe = x1 - c
    rear = slab([(X1, 0.0), (xe, 0.0), (xe, top(xe)), (X1, top(X1))], put, yi, Y1, b, b)
    # its two faces, the inside's and the rear's
    for f in rear.bm.faces:
        ys = {round(v.co.y, 4) for v in f.verts}
        if ys == {round(yi, 4)}:
            rear.set_uv(f, inx)
        elif ys == {round(Y1, 4)}:
            rear.set_uv(f, uv_boards(fx, 0.0, 9.4))
    head = slab([(X1, HEAD), (xi, HEAD), (xi, top(xi)), (X1, top(X1))], put, y0, y0 + STORE_T,
                white, b)
    for f in head.bm.faces:
        ys = {round(v.co.y, 4) for v in f.verts}
        if len(ys) == 1:
            head.set_uv(f, uv_boards(ff, 0.0, 3.0) if ys == {round(y0, 4)} else P("innerp"))
    s = P("slab")
    out += [rear, head, box(X1, x1, y0, Y1, 0.0, SLAB_Z, s),
            box(38.92, 39.08, y0, y0 + STORE_T, 0.0, HEAD + SUNK, white)]
    return out + [pile(*p) for p in (MID_PILES if level == 2 else PILES)]


def far_store():
    """LOD3's store: one solid with its bay sunk into the front, the post and
    the piles standing clear in it."""
    y0, x1, t = L.SY0, L.SX1, STORE_T
    w, wi, b = x1 - X1, x1 - X1 - t, P("blank")
    fr = Frame((X1, y0), (x1, y0))
    top = lambda s: store_soffit(X1 + s) + 0.07                         # noqa: E731
    ix, iy, iw, _h, ip = L.R["inner"]
    inner = lambda co: (ix + ((co.x - X1) if co.y > Y1 - 1.0 else 0.0) / 6.0 * iw,       # noqa: E731
                        iy + min(co.z, 3.9) * ip)
    side = lambda co: (ix + (co.y - y0) / 10.0 * iw, iy + min(co.z, 3.9) * ip)          # noqa: E731
    B = Builder()
    s0, d = 0.03, Y1 - t - y0
    hole = (s0, wi, SLAB_Z, HEAD)
    SB.fill_region(B, fr, [(0.0, 0.0), (wi, 0.0), (wi, SLAB_Z), (s0, SLAB_Z), (s0, HEAD), (wi, HEAD),
                           (wi, top(wi)), (0.0, top(0.0))], [], uv_boards(fr, 0.0, 3.0))
    B.face([fr.P(*q) for q in ((wi, 0.0), (w, 0.0), (w, top(w)), (wi, top(wi)), (wi, HEAD),
                               (wi, SLAB_Z))], uv_corner)
    hall = uv_far(Frame((X1, 0.0), (X1, Y1)), "far_right", 0.0)
    SB.recess(B, fr, SB.rect_poly(hole), 0.0, -d, None, [P("slab"), side, P("innerp"), hall])
    B.face([fr.P(s, z, -d) for s, z in SB.rect_poly(hole)], inner)
    fs, fb = Frame((x1, y0), (x1, Y1)), Frame((x1, Y1), (X1, Y1))
    ln = Y1 - y0
    B.face([fs.P(0.0, 0.0), fs.P(ln, 0.0), fs.P(ln, top(w)), fs.P(0.0, top(w))],
           uv_boards(fs, 0.0, 6.2))
    B.face([fb.P(0.0, 0.0), fb.P(w, 0.0), fb.P(w, top(0.0)), fb.P(0.0, top(w))],
           uv_boards(fb, 0.0, 9.4))
    B.face([(X1, Y1, 0.0), (X1, y0, 0.0), (X1, y0, top(0.0)), (X1, Y1, top(0.0))], b)
    SB.close_solid(B, b, count=2)
    post = SB.prism(Builder(), [(38.92, y0), (39.08, y0), (39.0, y0 + 0.14)], SLAB_Z + GAP,
                    HEAD - GAP, P("case"), P("case"), P("case"))
    return [B, post] + [pile(*p, up=GAP) for p in FAR_PILES]


def pile(x, y, packs, up=0.0):
    w, d, h = L.PILE_W, L.PILE_L, packs * L.PACK
    e = lambda a, b: reg(Frame(a, b), "stack_e", 0.0, SLAB_Z)           # noqa: E731
    s = lambda a, b: reg(Frame(a, b), "stack_s", 0.0, SLAB_Z)           # noqa: E731
    p, q, r, t = (x, y), (x + w, y), (x + w, y + d), (x, y + d)
    return box(x, x + w, y, y + d, SLAB_Z + up, SLAB_Z + h, [e(p, q), s(q, r), e(r, t), s(t, p)],
               P("pine"), P("blank"))


# --------------------------------------------------------- silos and ducts
S_FOOT, S_EAVE, S_CONE = 0.30, 8.0, 9.05
CY_R, CY_Z0, CY_Z1, CY_TOP = 0.58, 10.20, 11.10, 11.50


def silo(y, level):
    """A chip silo of galvanised rings on a low concrete foot, a closed cone,
    and on it its cyclone: one turned solid."""
    n, r = SILO_SIDES[level], L.SILO_R
    x = L.SILO_X
    cx, cy, cw, ch, cp = L.R["cone"]
    cone = lambda co: (cx + cw / 2 + (co.x - x) * cp, cy + ch / 2 + (co.y - y) * cp)    # noqa: E731
    h, p = L.R["silo"][3], L.R["cyc"][4]
    v = lambda z: (z - 8.98) * p                                        # noqa: E731
    g, d = P("galv"), P("galvd")
    zm = (S_FOOT + S_EAVE) / 2.0
    skin = ("far_silo", 0.0, L.FAR["far_silo"][0][3])       # both stages and the foot
    if far(level):              # the cyclone six-sided, clear of the cone's point
        return [turned(x, y, [(r, 0.0), (r, S_EAVE), (0.0, S_CONE + 0.1)], n,
                       [skin, cone, d, d]),
                turned(x, y, [(0.26, S_CONE + 0.1 + GAP), (CY_R, CY_Z0), (CY_R, CY_Z1 + 0.15)], 6,
                       [("cyc", 0.0, v(CY_Z0)), ("cyc", v(CY_Z0), v(CY_Z1)), g, d])]
    if level == 2:
        return [turned(x, y, [(r, 0.0), (r, zm), (r, S_EAVE), (0.26, S_CONE), (CY_R, CY_Z0),
                              (CY_R, CY_Z1)], n,
                       [("silo", 0.0, h), ("silo", 0.0, h), cone, ("cyc", v(S_CONE), v(CY_Z0)), ("cyc", v(CY_Z0), v(CY_Z1)), g, d]),
                turned(x, y, [(0.20, CY_Z1 + GAP), (0.20, CY_TOP)], 4, [g, d, d])]
    prof = [(r - 0.10, 0.0), (r - 0.10, S_FOOT), (r, S_FOOT), (r, zm), (r, S_EAVE),
            (0.26, S_CONE), (CY_R, CY_Z0), (CY_R, CY_Z1), (0.22, CY_Z1 + 0.06), (0.22, CY_TOP)]
    fns = [P("conc"), d, ("silo", 0.0, h), ("silo", 0.0, h), cone, ("cyc", v(S_CONE), v(CY_Z0)),
           ("cyc", v(CY_Z0), v(CY_Z1)), g, g, d, P("conc")]
    return [turned(x, y, prof, n, fns)]


def roof_z(y):
    """The top of the hall's roof at *y*."""
    return L.EAVE + T + TAN * (YC - abs(y - YC))


def on_hall(x, y):
    return roof_z(y)


def on_wing(x, y):
    return L.WEAVE + T + TAN * (WC - abs(x - WC))


DUCT_R, DUCT_Y, DUCT_X0 = 0.275, 8.3, 13.0
DUCT_Z = roof_z(DUCT_Y) + 0.25 + DUCT_R         # its axis along the roof
DUCT_UP, DUCT_TOP = 37.5, 10.72                 # where it leaves the level; the cyclones' inlets
DROPS = (17.0, 21.0, 25.0, 29.0, 33.0)


def ducts(level):
    """The extract main behind the ridge, its bent run up to the front
    cyclone, the branch to the rear one, and the drops from the hall."""
    n = DUCT_SIDES[level]
    x_up = DUCT_UP + (DUCT_TOP - DUCT_Z)                    # 45 degrees
    main = [(DUCT_X0, DUCT_Y, roof_z(DUCT_Y)), (DUCT_X0, DUCT_Y, DUCT_Z), (DUCT_UP, DUCT_Y, DUCT_Z),
            (x_up, DUCT_Y, DUCT_TOP), (L.SILO_X - 0.25, DUCT_Y, DUCT_TOP)]
    a = Vector((x_up + 0.5, DUCT_Y, DUCT_TOP))
    b = Vector((L.SILO_X, L.SILO_Y[1], DUCT_TOP))
    d = (b - a).normalized()
    if far(level):              # both stop short of what they run into
        # and the main lies on the sheet at its start instead of turning down
        main[:2] = [(DUCT_X0 - DUCT_R, DUCT_Y, roof_z(DUCT_Y - DUCT_R) + DUCT_R + GAP)]
        main[-1] = (L.SILO_X - CY_R - GAP, DUCT_Y, DUCT_TOP)
        a, b = a + d * ((DUCT_R + 0.12) / d.y), b - d * (CY_R / math.cos(math.pi / 6) + 0.01)
    else:
        b -= d * 0.3
    m = swept(main, DUCT_R, n)
    out = [m if far(level) else seated(m, on_hall), swept([a, b], 0.20, n)]
    if cut(level):
        g, zt = P("galv"), DUCT_Z - DUCT_R / math.cos(math.pi / n) - GAP
        out += [seated(turned(x, DUCT_Y, [(0.11, roof_z(DUCT_Y) - 0.05), (0.11, zt)], (6, 5)[level],
                              [g, g, g]), on_hall) for x in DROPS]
    return out


# ---------------------------------------------------------- the roof's plant
FANS, FAN_Y = (8.0, 12.0, 16.0, 20.0, 24.0, 28.0), 9.45
FAN_R, FAN_B = 0.38, 0.33
VENTS = ((3.4, -3.6), (7.4, -6.8))              # the office's, on the wing


def fan(cx, level):
    n, z = FAN_SIDES[level], roof_z(FAN_Y)
    x, y, w, h, _p = L.R["fan_t"]
    sx, sy = L.R["fan_s"][0] + 15.0, L.R["fan_s"][1]
    side = lambda co: (sx, sy + (co.z - z - 0.34) * 40.0)               # noqa: E731
    top = lambda co: (x + w / 2 + (co.x - cx) / 1.0 * w, y + h / 2 + (co.y - FAN_Y) / 1.0 * h)  # noqa
    foot = z - TAN * FAN_B - SUNK
    if far(level):              # a wedge, its broad side down the slope to the rear
        ring = [(cx - 0.36, FAN_Y + 0.36), (cx, FAN_Y - 0.36), (cx + 0.36, FAN_Y + 0.36)]
        return [seated(SB.prism(Builder(), ring, foot, z + 0.70, P("galv"), top, P("drum")), on_hall)]
    if not cut(level):
        return [seated(turned(cx, FAN_Y, [(0.34, foot), (0.34, z + 0.70)], n,
                              [P("galv"), top, P("drum")]), on_hall)]
    drum = turned(cx, FAN_Y, [(FAN_R, z + 0.34), (FAN_R, z + 0.70)], n, [side, top, P("drum")])
    return [seated(box(cx - FAN_B, cx + FAN_B, FAN_Y - FAN_B, FAN_Y + FAN_B, foot, z + 0.34 - GAP,
                       P("flash")), on_hall), drum]


def vent(cx, cy, level):
    z, n = L.WEAVE + T + TAN * (WC - abs(cx - WC)), (8, 5, 3)[level]
    g = P("galv")
    return seated(turned(cx, cy, [(0.09, z - 0.10), (0.09, z + 0.65)], n, [g, g, g]), on_wing)


# ---------------------------------------------------------------- the dock
SHELTER_OUT = 0.25


def dock_fittings(level):
    """The shelter's pads round the door, bumpers and the leveller's lip."""
    if far(level):
        return []
    y0, y1, c = DY - SHELTER_OUT, DY, L.DOCK_X
    w, h, z = L.SHELTER[0] / 2.0, L.SHELTER[1], L.SHELTER_Z
    d, dt = L.DOOR[0] / 2.0, L.DOCK_Z + L.DOOR[1]
    front = reg(Frame((c - w, y0), (c + w, y0)), "shelter", 0.0, z)
    rub = P("rubber")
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


# The stair is cast concrete: a landing against the hall at the side door, and
# from its left half a flight toward the street, clear of the truck's 6 m.
STAIR_X, STAIR_N, STAIR_GO, STAIR_LAND = (11.80, 12.95), 7, 0.27, 1.45


def stair_profile():
    """The flight in (out from the hall, z): the landing, then the treads."""
    r = L.DOCK_Z / STAIR_N
    pts, d = [(0.0, L.DOCK_Z), (STAIR_LAND, L.DOCK_Z)], STAIR_LAND
    for k in range(1, STAIR_N):
        pts += [(d, L.DOCK_Z - k * r), (d + STAIR_GO, L.DOCK_Z - k * r)]
        d += STAIR_GO
    return pts + [(d, 0.0)], d


def stair(level):
    top, run = stair_profile()
    (x0, x1), c, t = STAIR_X, P("conc"), P("conct")
    ramp = far(level)
    prof = ([(0.0, L.DOCK_Z), (STAIR_LAND, L.DOCK_Z), (run, 0.0)] if ramp else top) + [(0.0, 0.0)]
    B = Builder()
    for (da, za), (db, zb) in SB.edges(prof):
        flat, slope = abs(za - zb) < EPS and za > EPS, ramp and za > zb and db > da
        B.face([(x0, -da, za), (x0, -db, zb), (x1, -db, zb), (x1, -da, za)],
               P("slope") if slope else t if flat else c)
    for x in (x0, x1):
        SB.fill_planar(B, [prof], lambda d, z, x=x: (x, -d, z), c)
    return [B, box(x1, DX0, -STAIR_LAND, 0.0, 0.0, L.DOCK_Z, c, t)]


FLIGHT = HR.Flight(*STAIR_X, 0.0, -1.0, [(0.0, 0.0)] + stair_profile()[0], side="left", lean=True)


def landing_guard(level):
    """The rail along the landing's street edge, between the flight and the
    dock house: loose bars, as the flight's own."""
    if not HR.MODES[level]:
        return []
    s, y, r = P("steel"), -STAIR_LAND + 0.05, HR.RAIL / 2.0
    x0, x1, zt = STAIR_X[1] + 0.05, DX0 - 0.10, L.DOCK_Z + HR.HEIGHT
    g = RS.LEAN_GAP
    out = [box(x0 - r, x1 + r, y - r, y + r, zt - 2 * r, zt, s)]
    return out + [box(x - r, x + r, y - r, y + r, L.DOCK_Z + g, zt - 2 * r - g, s) for x in (x0, x1)]


# ------------------------------------------------------------ the entrance
CANOPY_Y = -11.90
CANOPY_Z = 2.66                     # its fascia's foot
PORCH = (WC - 1.2, WC + 1.2)


def entrance(level):
    """The landing and its one step, and the pent canopy with the lamp."""
    x0, x1 = WC - L.CANOPY_W / 2.0, WC + L.CANOPY_W / 2.0
    front = reg(Frame((x0, CANOPY_Y), (x1, CANOPY_Y)), "canopy", 0.0, CANOPY_Z)
    g, h = GAP if far(level) else 0.0, L.CANOPY_H
    yb = WY - g
    sec = [(CANOPY_Y, CANOPY_Z), (yb, CANOPY_Z + 0.16), (yb, CANOPY_Z + 0.16 + h),
           (CANOPY_Y, CANOPY_Z + h)]
    canopy = slab(sec, lambda u, x, z: (x, u, z), x0, x1,
                  [P("soffit"), P("blank"), P("canopyt"), front], P("case"))
    c, t = P("conc"), P("conct")
    if far(level):
        return [canopy, box(*PORCH, WY - 0.88, yb, 0.0, L.W_FLOOR, c, t)]
    return [canopy, box(*PORCH, WY - 0.60, yb, 0.0, L.W_FLOOR, c, t),
            box(*PORCH, WY - 0.88, WY - 0.60, 0.0, L.W_FLOOR / 2.0, c, t)]


# ================================================================ downpipes
STO_K = (L.STO_HI - L.STO_LO) / (L.SX1 - X1)
STORE_WALL = ((L.SX1, L.SY0), (L.SX1, Y1))
PIPES = [("front", s, DP.eave_pipe((0.0, 0.0), (X1, 0.0), s, L.EAVE, TAN, L.EAVE_OV))
         for s in (18.95, X1 - 0.30)]
PIPES += [("rear", s, DP.eave_pipe((X1, Y1), (0.0, Y1), s, L.EAVE, TAN, L.EAVE_OV))
          for s in (0.30, 12.0, 24.0, X1 - 0.30)]
PIPES += [("wing right", s, DP.eave_pipe((WX, WY), (WX, 0.0), s, L.WEAVE, TAN, L.EAVE_OV))
          for s in (0.30, 10.60)]
PIPES += [("wing left", s, DP.eave_pipe((0.0, 0.0), (0.0, WY), s, L.WEAVE, TAN, L.EAVE_OV))
          for s in (0.30, 10.70)]
PIPES += [("store", 9.65, DP.eave_pipe(*STORE_WALL, 9.65, L.STO_LO, STO_K, L.STO_OV))]


def far_pipes():
    """LOD2's downpipes: straight three-sided bars, clear of wall and soffit."""
    v = sum(L.PIPE_STRIP) / 2.0
    fn = lambda co: (co.z * PPM, v)                                     # noqa: E731
    out = []
    for _n, _s, p in PIPES:
        q = p.point(0.0, DP.OUT, 0.0)
        out.append(turned(q.x, q.y, [(0.034, DP.FOOT), (0.034, p.under(DP.OUT + 0.07) - 0.01)], 3,
                          [fn, fn, fn]))
    return out


# ============================================================== roof safety
PAINT = RS.Paint(L.ATLAS, strip=L.PIPE_STRIP)
PAINT_STEEL = RS.Paint(L.ATLAS, patch=L.PATCHES["steel"])
EDGE = L.EAVE - L.EAVE_OV * TAN + T
EAVE_F = RS.Eave((0.0, 0.0), (X1, 0.0), L.EAVE, L.EAVE_OV, EDGE, TAN)
EAVE_R = RS.Eave((X1, Y1), (0.0, Y1), L.EAVE, L.EAVE_OV, EDGE, TAN)
LADDER_X, WALK_OUT = 18.0, 10.30 - Y1           # the walkway's downslope edge, y 10.30
LADDER = RS.WallLadder(EAVE_R, X1 - LADDER_X, lean=True)
ROOF_LADDER = RS.RoofLadder(EAVE_R, X1 - LADDER_X, EAVE_R.roof_z(WALK_OUT))
WALKWAY = RS.Walkway(EAVE_R, X1 - FANS[-1] - 0.5, X1 - FANS[0] + 0.5, WALK_OUT)
# the front silo's caged ladder, on the flat that faces the street
_sy = L.SILO_Y[0] - L.SILO_R
SILO_LADDER = RS.WallLadder(RS.Eave((L.SILO_X - 1.0, _sy), (L.SILO_X + 1.0, _sy), 8.2, 0.05, S_EAVE,
                                    0.0), 1.0, lean=True)
SILO_CAGE = RS.Cage(SILO_LADDER)              # to LOD1; a hoop's bar is under a pixel after
# snow guards over what is walked under: the stair and the dock, the rear door
GUARDS = [(EAVE_F, 11.7, 19.4), (EAVE_R, X1 - 15.6, X1 - 12.4)]


# ================================================================= assembly
def build_lod(level):
    zr = L.HALL_H + TAN * YC
    hall = shell(hall_walls(), level, ridges=[((0.0, YC, zr), (X1, YC, zr))])
    zw = L.WING_H + TAN * WC
    parts = [shell(wing_walls(), level, ridges=[((WC, WY, zw), (WC, 0.0, zw))]), hall_roof(),
             *wing_roofs()]
    store = [store_roof()] + store_parts(level)
    dock = [shell(dock_walls(level), level), dock_roof()] + dock_fittings(level)
    steps = stair(level)
    if far(level):
        clear(store, 0, X1, X1 + GAP)
        clear(steps, 0, DX0, DX0 - GAP)
        clear(dock + steps, 1, 0.0, -GAP)
    parts += store + dock + steps
    parts += [B for y in L.SILO_Y for B in silo(y, level)] + ducts(level)
    loose = landing_guard(level)
    (loose if far(level) else parts).extend(entrance(level))
    for x in FANS:
        parts += fan(x, level)
    if not far(level):
        parts += [vent(x, y, level) for x, y in VENTS]
    if level == 2:
        parts += far_pipes()
    parts = [to_object(B, "tmp_%d" % i) for i, B in enumerate(parts)]
    if cut(level):
        parts += [to_object(B, n) for B, n in DP.solids(
            [p for _n, _s, p in PIPES], *PIPE_MODES[level], L.PIPE_STRIP, L.ATLAS)]
    parts += [to_object(B, n) for B, n in RS.solids([ROOF_LADDER, WALKWAY], level, PAINT,
                                                    modes=ROOF_MODES)]
    obj = union(to_object(hall, "tmp_hall"), parts, snap=asset_build.SNAP)
    obj.name = "{}_LOD{}".format(ASSET, level)
    obj.data.name = obj.name + "_mesh"
    tidy(obj, level)
    for B in loose:
        bmesh.ops.recalc_face_normals(B.bm, faces=B.bm.faces[:])
    kit = RS.solids([LADDER], level, PAINT, extents=True) \
        + RS.solids([SILO_LADDER] + [SILO_CAGE] * cut(level), level, PAINT) \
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
    stair_y = -stair_profile()[1]
    for w in WALLS:
        for i, o in enumerate(w.items):
            if o.hole[0] < 0.05 or o.hole[1] > w.fr.L - 0.05:
                bad.append("%s: the %s runs off its end" % (w.name, o.kind))
            if o.floor:
                bad += DF.problems(o.floor, "%s's %s" % (w.name, o.kind), o.rect, o.depth)
            bad += ["%s: the %s and the %s are within 0.2 m" % (w.name, o.kind, q.kind)
                    for q in w.items[i + 1:] if SB.overlap(o.hole, q.hole, 0.2)]
            for a, b, z0, z1, _fn in w.tiles:
                if a < o.s < b and SB.overlap(o.hole, (a, b, z0, z1 or 99.0), -EPS) and not (
                        a - EPS < o.hole[0] and o.hole[1] < b + EPS and z0 - EPS < o.hole[2]
                        and o.hole[3] < (z1 or 99.0) + EPS) and w.name[:4] != "dock":
                    bad.append("%s: the %s at %.2f crosses its tile" % (w.name, o.kind, o.s))
            if o.hole[3] > min(w.top(o.hole[0]), w.top(o.hole[1])) - L.LID - 0.02:
                bad.append("%s: the %s reaches the eave" % (w.name, o.kind))
        avoid = [(o.kind, o.hole[0], o.hole[1], DP.CLEAR - 0.1) for o in w.items]
        if w.name == "front":
            avoid += [("dock", DX0 - 0.1, DX1 + 0.1), ("stair", STAIR_X[0], DX0),
                      ("valley", WC - VALLEY, WC + VALLEY), ("wing", 0.0, WX + L.EAVE_OV)]
        if w.name == "rear":
            avoid.append(("ladder",) + LADDER.span())
            bad += RS.problems(LADDER, "the wall ladder", avoid[:-1])
        for n, s, p in PIPES:
            if n == w.name:
                bad += DP.problems(p, "%s's pipe at %.2f" % (n, s), avoid)
    if LADDER.length > RS.CAGE_LADDER:
        bad.append("the wall ladder needs a cage")
    bad += HR.problems(FLIGHT, "the dock's handrail")
    if not -STAIR_LAND + 0.05 < -L.DSIDE_AT - L.WALK_LEAF[0] / 2.0:
        bad.append("the landing is shorter than the dock's side door")
    # nothing before the dock over a width of 6 m, nor against the wing
    if STAIR_X[1] > L.DOCK_X - 3.0 or STAIR_X[0] < WX + L.EAVE_OV + 0.2:
        bad.append("the stair leaves its place")
    if L.SHELTER_Z + L.SHELTER[1] > L.DOCK_LO - 0.02:
        bad.append("the shelter is higher than its house")
    if CANOPY_Z < L.W_FLOOR + L.ENT[1] + L.CASE - 0.02 or CANOPY_Z + 0.16 + L.CANOPY_H > L.SIGN_Z:
        bad.append("the canopy crowds the door or the sign")
    # the stacks: inside the store, clear of its walls, of one another and of the door
    for i, (x, y, k) in enumerate(PILES):
        r = (x, x + L.PILE_W, y, y + L.PILE_L)
        if r[0] < X1 + 0.2 or r[1] > L.SX1 - STORE_T - 0.05 or r[2] < L.SY0 + 0.3 \
                or r[3] > Y1 - STORE_T - 0.02 or k * L.PACK > store_soffit(r[1]) - 0.4:
            bad.append("pile %d leaves the store" % i)
        if r[0] < X1 + 3.0 and r[2] < L.BDOOR_Y + L.BDOOR[0] / 2.0 + 0.5:
            bad.append("pile %d stands before the board door" % i)
        bad += ["piles %d and %d meet" % (i, j) for j, (u, v, _k) in enumerate(PILES) if j > i
                and SB.overlap(r, (u, u + L.PILE_W, v, v + L.PILE_L), 0.05)]
    if L.SILO_X - L.SILO_R < L.SX1 + L.STO_OV + 0.2:
        bad.append("the silos crowd the store's eave")
    if stair_y < L.WRIGHT_WIN[1] + L.WIN[0] / 2.0:
        bad.append("the stair runs before the wing's window")
    return bad


def build_all():
    """Build every tier; the tier bookkeeping is asset_build's."""
    return BUILD.build_all(check_layout, build_lod)


# ==================================================================== facts
def facts():
    """The geometry facts sidecar's per-asset half, in the build frame. The
    footprint is the outer wall faces, the dock house's included; the open
    board store is there with its two walls, not its floor. One storey: the
    hall and the wing inside 0.2 m walls; the wing's floor is 0.24 m over the
    hall's. The dock house's floor, 1.2 m up, is none of its own, so its two
    doors state no storey."""
    def door(door_id, kind, wall, item, leaf, main=False, **kw):
        w = spec(wall)
        o = next(o for o in w.items if o.kind == item)
        return model_facts.wall_door(door_id, kind, w.p0, w.p1, o.s, o.z, *leaf, main, **kw)
    t = 0.4
    xi, yi, sx, sy = L.SX1 - STORE_T, Y1 - STORE_T, L.SX1, L.SY0
    return {
        "hero": False,
        "dwellings": 0,
        "footprint": [(0.0, WY), (WX, WY), (WX, 0.0), (DX0, 0.0), (DX0, DY), (DX1, DY), (DX1, 0.0),
                      (X1, 0.0), (X1, yi), (xi, yi), (xi, sy), (sx, sy), (sx, Y1), (0.0, Y1)],
        "storeys": [(0.0, (X1 - t) * (Y1 - t) + (WX - t) * (-WY - t / 2.0))],
        "doors": [door("office", "entrance", "wing front", "entry", L.ENT_LEAF, True),
                  door("dock", "vehicle", "dock front", "dock", L.DOOR, storey=None),
                  door("dock_side", "service", "dock left", "walk", L.WALK_LEAF, storey=None),
                  door("boards", "vehicle", "right", "bdoor", L.BDOOR),
                  door("rear", "service", "rear", "walk", L.WALK_LEAF)],
        "passages": [],
    }


if __name__ == "__main__":
    BUILD.main(build_all, facts)
