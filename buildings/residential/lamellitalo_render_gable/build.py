# SPDX-License-Identifier: GPL-3.0-or-later

"""Deterministic rebuild of lamellitalo_render_gable, all four LOD tiers.

    python3 facade_atlas.py export                 # the textures, first
    blender --background source.blend --python build.py

A Finnish slab block of the 1950s: three storeys of rough-cast render on a
concrete cellar plinth under a plain 1:2 tiled gable. Three stairs, each with
its street door at grade under a small gabled canopy and its windows half a
storey off the flats'; on the yard side a balcony to every flat.

The walls are one closed ring, cut storey by storey so the render band can
repeat in V; the roof slab, stacks, canopies, balconies, hatch, walkway and
downpipes join it by one exact union. The snow guards, and from LOD2 the
balconies, canopies and pipes, are closed solids that touch nothing, appended after
the weld. Every number shared with the atlas comes from facade_atlas.py.
"""

import functools
import importlib
import math
import os
import sys

import bmesh
from mathutils import Vector, geometry

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import facade_atlas as L  # noqa: E402
importlib.reload(L)       # an interactive session must not keep a stale layout

sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "scripts"))
import asset_build  # noqa: E402
import door_floor as DF  # noqa: E402
import downpipes as DP  # noqa: E402
import model_facts  # noqa: E402
import roof_safety as RS  # noqa: E402
import shell_build as SB  # noqa: E402
from asset_build import to_object, union  # noqa: E402
from shell_build import InwardFrame, overlap, rect_poly  # noqa: E402

asset_build.check_toolchain()
TINT = (1.0, 0.88, 0.72)         # the reference lit factor, warm white
BUILD = asset_build.Asset(L.ASSET, HERE, L.VARIANTS, L.DEFAULT_VARIANT, tint=TINT)
Builder = functools.partial(SB.Builder, L.ATLAS)
PPM = L.PPM
EPS = 1e-6

# ------------------------------------------------------------------- massing
# Front (the street) faces -Y; the ridge runs along X.
STAIRS = (-13.20, 0.0, 13.20)
HX, HY = 1.5 * L.BAY_W, L.GABLE_W / 2.0           # 19.80, 5.60
TAN = 0.5
EAVE_OV, VERGE_OV = 0.40, 0.30
ROOF_T = L.FASC_H / PPM                           # the slab's vertical thickness
INTO = L.Z_WALL - L.Z_SOFFIT                      # how far walls run into it
Z_UNDER = L.Z_SOFFIT + HY * TAN                   # the soffit's apex
Z_RIDGE = Z_UNDER + ROOF_T
Z_APEX = L.Z_WALL + HY * TAN                      # the gable walls' apex
# where the wall ring is cut, and the floor each piece's render counts from
LEVELS_Z = (0.0, L.Z_PLINTH, L.FLOORS[1], L.FLOORS[2], L.Z_WALL)
RENDER_FROM = {1: 1.20, 2: 4.20, 3: 7.20, 4: 10.20}

CANOPY_W, CANOPY_OUT = 2.60, 1.20                 # as deep as the balconies
CANOPY_Z, CANOPY_RISE, CANOPY_T = 2.62, 0.40, 0.16    # its underside at the edge
BURY = 0.10                                       # what runs into a wall

STACK = (0.80, 0.35, 1.00)       # half x, half y, height over the ridge
FLUE_WALL, FLUE_DEPTH = 0.12, 0.90
CAP = (0.06, 0.12)               # its sheet cap: how far out, how deep
HATCH = (1.55, 2.25, 0.40, 1.10, 0.16)            # x0, x1, y0, y1, over the tiles


def under(y):
    """The roof's underside at *y*."""
    return Z_UNDER - abs(y) * TAN


WALLS = {
    "front": ((-HX, -HY), (HX, -HY)),
    "east": ((HX, -HY), (HX, HY)),
    "rear": ((HX, HY), (-HX, HY)),
    "west": ((-HX, HY), (-HX, -HY)),
}


def bays(items):
    return [(kind, k * L.BAY_W + s, z) for k in range(3) for kind, s, z in items]


ITEMS = {"front": bays(L.FRONT_BAY), "rear": bays(L.REAR_BAY),
         "east": L.GABLE_ITEMS, "west": L.GABLE_ITEMS}

# Four pipes an eave: one at each end, one on each line between two stairs.
PIPE_IN = 0.28
PIPE_S = (PIPE_IN, L.BAY_W, 2.0 * L.BAY_W, 3.0 * L.BAY_W - PIPE_IN)
PIPES = [(w, DP.eave_pipe(*WALLS[w], s, L.Z_SOFFIT, TAN, EAVE_OV))
         for w in ("front", "rear") for s in PIPE_S]
SHORT_PIPES = [DP.Pipe(*WALLS[w], s, lambda out: L.Z_SOFFIT - 0.12 - DP.BURY)
               for w in ("front", "rear") for s in PIPE_S]

# Up from the attic through the hatch: a walkway behind the middle stack.
Z_EDGE = under(HY + EAVE_OV) + ROOF_T
EAVE_F = RS.Eave(*WALLS["front"], L.Z_SOFFIT, EAVE_OV, Z_EDGE, TAN)
EAVE_R = RS.Eave(*WALLS["rear"], L.Z_SOFFIT, EAVE_OV, Z_EDGE, TAN)
WALK = RS.Walkway(EAVE_R, HX - HATCH[0] + 0.05, HX + STACK[0],
                  STACK[1] + 0.08 + RS.WALK_W - HY)

# Snow guards on the eave over the street doors: two bars on brackets.
GUARD_HALF, GUARD_UP, GUARD_BAR = 1.80, 0.45, 0.035
GUARD_V = ((0.055, 0.090), (0.145, 0.180))        # the bars, off the tiles
GUARD_BRACKETS = 4

# ---------------------------------------------------------------------- tiers
# ring: the surround on the wall and the opening recessed inside it; cut: one
# recess the surround's size; flush: a flat quad; bay: painted, the wall one
# quad a stair.
ITEM_MODES = ("ring", "cut", "flush", "bay")
GUARD_MODES = (("box", "prism"), ("prism", "tetra"), None, None)
# LOD2's pipes stop just under the soffit; LOD3's are painted in its bays
PIPE_MODES = DP.MODES[:2] + ((3, False), (0, False))
APART = 2        # from this tier on canopies, balconies and pipes stand apart


def item_mode(kind, level):
    if kind == "entrance":                        # in relief as long as any
        return ("ring", "ring", "flush", "bay")[level]
    if kind == "cellar":                          # in the bay's painted plinth
        return ("cut", "flush", "bay", "bay")[level]
    return ITEM_MODES[level]


# ================================================================ UV mappings
def patch(name):
    return SB.uv_patch(L.PATCHES[name])


def uv_plinth(fr):
    return lambda co: (fr.s_of(co) * PPM, L.PLINTH_Y0 + co.z * PPM)


def uv_render(fr, layer):
    z0 = RENDER_FROM[layer]
    return lambda co: (fr.s_of(co) * PPM, L.REN_Y0 + (co.z - z0) * PPM)


def uv_bay(fr, side, k):
    x, y, _w, _h = L.BAYS[side]
    return lambda co: (x + (fr.s_of(co) - k * L.BAY_W) * L.PPM3, y + co.z * L.PPM3)


def uv_item(fr, kind, s_left, z_bot):
    return SB.uv_region(fr, L.ITEM_ORIGIN[kind] + (0, 0), s_left, z_bot, PPM)


# ====================================================================== walls
def rects(kind, s, z):
    return SB.item_rects(L.OPENINGS[kind], s, z)


def between(z0, z1):
    return [z for z in LEVELS_Z if z0 + EPS < z < z1 - EPS]


def build_item(B, fr, kind, s, z, mode):
    """Faces for one opening. Its outer edge carries a corner wherever the
    wall is cut at a storey line beside it, which the stair windows straddle."""
    (ol, orr, ob, ot), (il, ir, ib, it) = rects(kind, s, z)
    fn = uv_item(fr, kind, ol, ob)
    depth = L.REVEAL_DEPTH.get(kind, L.REVEAL_DEFAULT)
    rev, sill = patch("reveal"), patch("sill")
    cuts = between(ob, ot)
    up = [(orr, c) for c in cuts]
    down = [(ol, c) for c in reversed(cuts)]
    if mode == "flush":
        B.face([fr.P(*p) for p in [(ol, ob), (orr, ob)] + up + [(orr, ot), (ol, ot)]
                + down], fn)
        return
    if mode == "cut":
        def cheek(pts, a, b, uv):
            B.face([fr.P(*p) for p in pts] + [fr.P(*b, depth), fr.P(*a, depth)], uv)
        c = rect_poly((ol, orr, ob, ot))
        cheek([c[0], c[1]], c[0], c[1], sill)
        cheek([c[1]] + up + [c[2]], c[1], c[2], rev)
        cheek([c[2], c[3]], c[2], c[3], rev)
        cheek([c[3]] + down + [c[0]], c[3], c[0], rev)
        B.face([fr.P(*p, depth) for p in c], fn)
        return
    foot = []                                     # the nosing's corner, at grade
    if kind == "entrance":
        DF.recess(B, fr, (il, ir, ib, it), 0.0, depth, fn, rev, L.FLOOR)
        foot = [ib + DF.T]
    else:
        SB.recess(B, fr, rect_poly((il, ir, ib, it)), 0.0, depth, fn, [sill, rev, rev, rev])
    B.face([fr.P(*p) for p in [(ol, ob), (il, ib)] + [(il, f) for f in foot]
            + [(il, it), (ol, ot)] + down], fn)
    B.face([fr.P(*p) for p in [(ir, ib), (orr, ob)] + up + [(orr, ot), (ir, it)]
            + [(ir, f) for f in foot]], fn)
    B.face([fr.P(*p) for p in [(il, it), (ir, it), (orr, ot), (ol, ot)]], fn)
    if ob < ib - EPS:
        B.face([fr.P(*p) for p in [(ol, ob), (orr, ob), (ir, ib), (il, ib)]], fn)


def fill_region(B, fr, outline, holes, uvfn):
    """A wall region, an (s, z) outline with holes, as constrained Delaunay
    triangles. A storey notched top and bottom by three stair windows defeats
    shell_build's tessellator: it joins collinear outline corners into slivers
    that have no neighbour to flip against."""
    loops = [outline] + list(holes)
    pts = [Vector(p) for loop in loops for p in loop]
    faces, n = [], 0
    for loop in loops:
        faces.append(list(range(n, n + len(loop))))
        n += len(loop)
    verts, _edges, tris, *_ = geometry.delaunay_2d_cdt(pts, [], faces, 1, 1e-6)

    def inside(p, loop):
        hit = False
        for (ax, az), (bx, bz) in zip(loop, loop[1:] + loop[:1]):
            if (az > p[1]) != (bz > p[1]) and \
                    p[0] < ax + (p[1] - az) / (bz - az) * (bx - ax):
                hit = not hit
        return hit
    for t in tris:
        c = [sum(verts[i][k] for i in t) / 3.0 for k in (0, 1)]
        if inside(c, outline) and not any(inside(c, h) for h in holes):
            B.face([fr.P(verts[i][0], verts[i][1]) for i in t], uvfn)


def build_wall(B, name, level):
    """One elevation: a region for each storey, an opening that crosses a
    storey line notching both, one that fills a region's height splitting it."""
    fr = InwardFrame(*WALLS[name])
    gable = name in ("east", "west")
    placed = [(rects(kind, s, z)[0], kind, s, z) for kind, s, z in ITEMS[name]
              if item_mode(kind, level) != "bay"]
    for _r, kind, s, z in placed:
        build_item(B, fr, kind, s, z, item_mode(kind, level))
    n_layers = len(LEVELS_Z) - 1
    painted = level == 2 and not gable            # the plinth takes the bays' art
    lines = [L.BAY_W, 2.0 * L.BAY_W] if painted else []
    for i in range(n_layers):
        lo, hi = LEVELS_Z[i], LEVELS_Z[i + 1]
        fn = uv_plinth(fr) if i == 0 else uv_render(fr, i)
        full = sorted((r for r, *_ in placed if r[2] < lo + EPS and r[3] > hi - EPS),
                      key=lambda r: r[0])
        stops = ([0.0] + [v for r in full for v in r[:2]] + [fr.L])
        segs = list(zip(stops[::2], stops[1::2]))
        if i == 0 and lines:
            segs = [(a, b) for s0, s1 in segs for a, b in
                    zip([s0] + [x for x in lines if s0 < x < s1],
                        [x for x in lines if s0 < x < s1] + [s1])]
        for s0, s1 in segs:
            here = [r for r, *_ in placed if s0 - EPS < r[0] and r[1] < s1 + EPS]
            foot = sorted(r for r in here if r[2] < lo - EPS and r[3] > lo + EPS)
            head = sorted((r for r in here if r[2] < hi - EPS and r[3] > hi + EPS),
                          reverse=True)
            out = [(s0, lo)]
            marks = [((r[0], r[1]), r) for r in foot] + [
                ((x, x), None) for x in (lines if i == 1 else [])]
            for (a, b), r in sorted(marks, key=lambda t: t[0]):
                out += [(a, lo)] if r is None else [(a, lo), (a, r[3]), (b, r[3]), (b, lo)]
            out += [(s1, lo), (s1, hi)]
            for r in head:
                out += [(r[1], hi), (r[1], r[2]), (r[0], r[2]), (r[0], hi)]
            out.append((s0, hi))
            holes = [rect_poly(r) for r in here if r[2] > lo - EPS and r[3] < hi + EPS]
            use = fn
            if i == 0 and painted:
                use = uv_bay(fr, name, int((s0 + s1) / 2.0 // L.BAY_W))
            fill_region(B, fr, out, holes, use)
    if gable:
        lo = LEVELS_Z[-1]
        holes = [rect_poly(r) for r, *_ in placed if r[2] > lo]
        fill_region(B, fr, [(0.0, lo), (fr.L, lo), (fr.L / 2.0, Z_APEX)], holes,
                    uv_render(fr, n_layers))


def build_far_gable(B, name):
    """LOD3's gable: the plinth, and one plain region the bays' colour with
    its openings flush."""
    fr = InwardFrame(*WALLS[name])
    for item in ITEMS[name]:
        build_item(B, fr, *item, "flush")
    lo, hi = L.Z_PLINTH, L.Z_WALL
    fill_region(B, fr, rect_poly((0.0, fr.L, 0.0, lo)), [], uv_plinth(fr))
    fill_region(B, fr, [(0.0, lo), (fr.L, lo), (fr.L, hi), (fr.L / 2.0, Z_APEX), (0.0, hi)],
                [rect_poly(rects(*item)[0]) for item in ITEMS[name]], patch("wall"))


def build_bays(B, name):
    """LOD3's street or yard wall: one painted quad a stair. The outer two
    carry the gable walls' corners."""
    fr = InwardFrame(*WALLS[name])
    mids = [L.Z_PLINTH]
    for k in range(3):
        a, b = k * L.BAY_W, (k + 1) * L.BAY_W
        pts = [(a, 0.0), (b, 0.0)] + ([(b, z) for z in mids] if k == 2 else [])
        pts += [(b, L.Z_WALL), (a, L.Z_WALL)]
        pts += [(a, z) for z in reversed(mids)] if k == 0 else []
        B.face([fr.P(*p) for p in pts], uv_bay(fr, name, k))


def body(level):
    """The walls as one closed solid, its lid buried in the roof slab."""
    B = Builder()
    for name in WALLS:
        if level == 3:
            (build_bays if name in L.BAYS else build_far_gable)(B, name)
        else:
            build_wall(B, name, level)
    SB.close_solid(B, patch("blank"), ridges=[[(HX, 0.0, Z_APEX), (-HX, 0.0, Z_APEX)]])
    return B


# ======================================================================= roof
def roof():
    """One chevron slab along X."""
    B = Builder()
    pe, x1 = HY + EAVE_OV, HX + VERGE_OV
    sec = [(-pe, under(pe)), (0.0, Z_UNDER), (pe, under(pe)), (pe, under(pe) + ROOF_T),
           (0.0, Z_RIDGE), (-pe, under(pe) + ROOF_T)]
    k_slope = math.sqrt(1.0 + TAN * TAN)

    def slope(co):
        # the rear slope runs the other way, half a sheet on
        u = co.x if co.y <= 0.0 else 8.0 - co.x
        return ((u + 24.0) * PPM, L.ROOF_Y0 + (pe - abs(co.y)) * k_slope * PPM)

    def fascia(co):
        return ((co.x + 24.0) * PPM, L.FASC_Y0 + (co.z - under(pe)) * PPM)

    def barge(co):
        return ((abs(co.y) * k_slope + 4.0) * PPM,
                L.BARGE_Y0 + (co.z - under(co.y)) / ROOF_T * L.BARGE_H)

    front = lambda co: ((co.x + 24.0) * PPM,  # noqa: E731
                        L.ROOF_Y0 + (pe - abs(co.y)) * k_slope * PPM)
    back = lambda co: ((32.0 - co.x) * PPM,  # noqa: E731
                       L.ROOF_Y0 + (pe - abs(co.y)) * k_slope * PPM)
    fns = [patch("soffit"), patch("soffit"), fascia, back, front, fascia]
    for k in range(6):
        (ya, za), (yb, zb) = sec[k], sec[(k + 1) % 6]
        B.face([(-x1, ya, za), (-x1, yb, zb), (x1, yb, zb), (x1, ya, za)], fns[k])
    for x in (-x1, x1):
        for half in ([0, 1, 4, 5], [1, 2, 3, 4]):
            B.face([(x,) + sec[j] for j in half], barge)
    return B


def stack(x, level):
    hx, hy, up = STACK

    def side(co):
        return ((co.x + co.y + 32.0) * PPM, L.REN_Y0 + (co.z - 12.0) * PPM)
    return asset_build.open_stack(
        Builder(), x - hx, x + hx, -hy, hy, Z_RIDGE - hy * TAN - 0.10, Z_RIDGE + up,
        FLUE_WALL, FLUE_DEPTH, side, patch("rim" if level > 1 else "metal"), patch("flue"), patch("blank"))


def stack_cap(x):
    """The sheet cap's edge, a ring standing out round a stack's head."""
    B = Builder()
    hx, hy, up = STACK
    fn, z1 = patch("metal"), Z_RIDGE + up
    z0 = z1 - CAP[1]

    def ring(d):
        return [(x - hx - d, -hy - d), (x + hx + d, -hy - d), (x + hx + d, hy + d),
                (x - hx - d, hy + d)]
    outer, inner = ring(CAP[0]), ring(-FLUE_WALL)
    for k in range(4):
        (ax, ay), (bx, by) = outer[k], outer[(k + 1) % 4]
        (cx, cy), (dx, dy) = inner[k], inner[(k + 1) % 4]
        B.face([(ax, ay, z0), (bx, by, z0), (bx, by, z1), (ax, ay, z1)], fn)
        B.face([(ax, ay, z1), (bx, by, z1), (dx, dy, z1), (cx, cy, z1)], fn)
        B.face([(cx, cy, z0), (cx, cy, z1), (dx, dy, z1), (dx, dy, z0)], patch("flue"))
        B.face([(ax, ay, z0), (cx, cy, z0), (dx, dy, z0), (bx, by, z0)], fn)
    return B


def hatch(level):
    """The roof hatch: a sheet lid lying with the rear slope, on LOD3 a hair
    over the tiles rather than cut into them."""
    B = Builder()
    sink = -2.0 * RS.LEAN_GAP if level == 3 else BURY
    x0, x1, y0, y1, h = HATCH
    fn = patch("metal")
    lo = [(x, y, under(y) + ROOF_T - sink) for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))]
    hi = [(x, y, z + sink + h) for x, y, z in lo]
    for k in range(4):
        B.face([lo[k], lo[(k + 1) % 4], hi[(k + 1) % 4], hi[k]], fn)
    B.face(hi, fn)
    B.face(lo[::-1], fn)
    return B


# ================================================================ projections
def canopy(x, level):
    """A small gabled concrete slab over one street door. From LOD2 it
    stands clear of the wall by a hair and is not joined to it."""
    B = Builder()
    hw = CANOPY_W / 2.0
    ya = -HY - CANOPY_OUT
    yb = -HY - RS.LEAN_GAP if level >= APART else -HY + BURY
    z, zr = CANOPY_Z, CANOPY_Z + CANOPY_RISE
    sec = [(-hw, z), (0.0, zr), (hw, z), (hw, z + CANOPY_T), (0.0, zr + CANOPY_T),
           (-hw, z + CANOPY_T)]
    kinds = ("canopy_under", "canopy_under", "canopy_edge", "canopy", "canopy",
             "canopy_edge")
    if level == 3:
        sec, kinds = ([(-hw, z), (hw, z), (0.0, zr + CANOPY_T)],
                      ("canopy_under", "canopy", "canopy"))
    n = len(sec)
    for k in range(n):
        (xa, za), (xb, zb) = sec[k], sec[(k + 1) % n]
        B.face([(x + xa, ya, za), (x + xa, yb, za), (x + xb, yb, zb), (x + xb, ya, zb)],
               patch(kinds[k]))
    halves = [[0, 1, 2]] if n == 3 else [[0, 1, 4, 5], [1, 2, 3, 4]]
    for y in (ya, yb):
        for h in halves:
            B.face([(x + sec[j][0], y, sec[j][1]) for j in h], patch("canopy_edge"))
    return B


def balcony(x, floor, level):
    """One balcony: a slab with a solid front and sides, open to the sky; on
    the two far tiers a box painted open, clear of the wall by a hair."""
    B = Builder()
    x0, x1 = x - L.BALC_W / 2.0, x + L.BALC_W / 2.0
    ya = HY + RS.LEAN_GAP if level >= APART else HY - BURY
    yb = HY + L.BALC_OUT
    zf = floor - L.BALC_DROP
    zb, zt = zf - L.BALC_SLAB, zf + L.BALC_FRONT
    rx, ry, _w, _h = L.FRONT

    def front(co):
        return (rx + (x1 - co.x) * PPM, ry + (co.z - zb) * PPM)

    def side(co):
        return (rx + 2.0 + max(0.0, yb - co.y) * PPM, ry + (co.z - zb) * PPM)
    slab, inner, rim = patch("slab"), patch("front"), patch("cap")
    B.face([(x0, ya, zb), (x1, ya, zb), (x1, yb, zb), (x0, yb, zb)], slab)
    B.face([(x0, yb, zb), (x1, yb, zb), (x1, yb, zt), (x0, yb, zt)], front)
    for x_ in (x0, x1):
        B.face([(x_, ya, zb), (x_, yb, zb), (x_, yb, zt), (x_, ya, zt)], side)
    if level >= 2:
        tx, ty, _tw, _th = L.BALC_TOP
        right = x > min(STAIRS, key=lambda a: abs(a - x))    # the door's side
        B.face([(x0, ya, zt), (x1, ya, zt), (x1, yb, zt), (x0, yb, zt)],
               lambda co: (tx + (co.x - x0 if right else x1 - co.x) * L.TOP_PPM,
                           ty + min(yb - co.y, L.BALC_OUT) * L.TOP_PPM))
        B.face([(x0, ya, zb), (x1, ya, zb), (x1, ya, zt), (x0, ya, zt)], patch("blank"))
        return B
    t = L.BALC_T
    a0, a1, yi = x0 + t, x1 - t, yb - t
    B.face([(x0, ya, zt), (a0, ya, zt), (a0, yi, zt), (x0, yb, zt)], rim)
    B.face([(a1, ya, zt), (x1, ya, zt), (x1, yb, zt), (a1, yi, zt)], rim)
    B.face([(a0, yi, zt), (a1, yi, zt), (x1, yb, zt), (x0, yb, zt)], rim)
    B.face([(a0, ya, zf), (a0, yi, zf), (a0, yi, zt), (a0, ya, zt)], inner)
    B.face([(a1, ya, zf), (a1, yi, zf), (a1, yi, zt), (a1, ya, zt)], inner)
    B.face([(a0, yi, zf), (a1, yi, zf), (a1, yi, zt), (a0, yi, zt)], inner)
    B.face([(a0, ya, zf), (a1, ya, zf), (a1, yi, zf), (a0, yi, zf)], patch("pave"))
    B.face([(x0, ya, zb), (x1, ya, zb), (x1, ya, zt), (a1, ya, zt), (a1, ya, zf),
            (a0, ya, zf), (a0, ya, zt), (x0, ya, zt)], patch("blank"))
    return B


def balcony_x():
    return [a + sgn * L.BALC_X for a in STAIRS for sgn in (-1.0, 1.0)]


def projections(level):
    out = [(canopy(x, level), "tmp_canopy") for x in STAIRS]
    return out + [(balcony(x, z, level), "tmp_balcony")
                  for x in balcony_x() for z in L.FLOORS]


def snow_guards(level, paint):
    """A short guard over each street door as lean solids: bars, and brackets
    on their upslope side, RS.LEAN_GAP clear of the tiles and each other."""
    if GUARD_MODES[level] is None:
        return []
    form, bracket = GUARD_MODES[level]
    M = RS.Mesh(paint)
    e, g = EAVE_F, RS.LEAN_GAP
    out = e.eave_out - GUARD_UP * e.cos
    foot = e.point(0.0, out, e.roof_z(out))

    def P(s, u, v):
        return tuple(foot + e.t * s + e.up * u + e.off * v)
    for x in STAIRS:
        s0, s1 = HX + x - GUARD_HALF, HX + x + GUARD_HALF
        for v0, v1 in GUARD_V:
            RS.bar(M, P, s0, s1, GUARD_BAR, 0.0, v0, v1, form, e.t)
        for k in range(GUARD_BRACKETS):
            s = s0 + 0.25 + (s1 - s0 - 0.5) * k / (GUARD_BRACKETS - 1)
            RS.bar(M, lambda v, a, u, s=s: P(s + a, u, v), g, GUARD_V[-1][1],
                   -0.02, 0.02, GUARD_BAR + g + 0.05, GUARD_BAR + g, bracket, e.off)
    return [(RS._finish(M), "tmp_snow_guard")]


# =================================================================== assembly
def build_lod(level):
    paint = RS.Paint(L.ATLAS, strip=L.PIPE_STRIP)
    parts = [(roof(), "tmp_roof")] + [(stack(x, level), "tmp_stack") for x in STAIRS]
    pipes = DP.solids([p for _w, p in PIPES] if level < APART else SHORT_PIPES,
                      *PIPE_MODES[level], L.PIPE_STRIP, L.ATLAS)
    if level < APART:
        parts += projections(level) + pipes
    if level < 3:
        parts.append((hatch(level), "tmp_hatch"))
    if level < 2:                                 # LOD2 has no triangles left for these
        parts += RS.solids([WALK], level, paint)
        parts += [(stack_cap(x), "tmp_cap") for x in STAIRS]
    obj = union(to_object(body(level), "tmp_body"),
                [to_object(B, name) for B, name in parts], snap=asset_build.SNAP)
    obj.name = "{}_LOD{}".format(L.ASSET, level)
    obj.data.name = obj.name + "_mesh"
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=1e-4)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    # merge the coplanar splits the regions and the boolean left; UV seams stay
    bmesh.ops.dissolve_limit(bm, angle_limit=0.001, verts=bm.verts[:],
                             edges=bm.edges[:], delimit={'UV', 'MATERIAL'})
    bm.to_mesh(obj.data)
    bm.free()
    loose = snow_guards(level, RS.Paint(L.ATLAS, patch=SB.patch_centre(L.PATCHES["guard"])))
    if level >= APART:
        apart = projections(level) + pipes
        apart += [(hatch(level), "tmp_hatch")] if level == 3 else []
        for B, name in apart:
            bmesh.ops.recalc_face_normals(B.bm, faces=B.bm.faces[:])
            loose.append((B, name))
    if loose:
        RS.append(obj, loose, check=True)
    return obj


# ===================================================================== checks
def check_layout():
    """The constraints that are invisible in the numbers and plain once
    rendered; a list of what is wrong."""
    p = []
    if abs((HY + EAVE_OV) * math.sqrt(1.25) * PPM - L.ROOF_H) > 0.5:
        p.append("the slope does not fill the roof band")
    if (L.Z_WALL - L.FLOORS[2]) * PPM > L.REN_P + L.REN_PAD - 1:
        p.append("the top storey outgrows the render band")
    if not INTO < ROOF_T - 0.05:
        p.append("the walls run through the roof")
    if Z_RIDGE + STACK[2] - FLUE_DEPTH < Z_RIDGE + 0.05:
        p.append("a flue's floor is down in the roof")
    zc = CANOPY_Z + CANOPY_RISE + CANOPY_T
    z_door = rects("entrance", 0.0, 0.0)[0][3]
    z_stair = rects("stair", 0.0, L.STAIR_SILLS[0])[0][2]
    if CANOPY_Z < z_door or zc > z_stair - 0.1:
        p.append("a canopy does not fit between its door and the stair window")
    if abs(CANOPY_OUT - L.BALC_OUT) > EPS:
        p.append("canopies and balconies differ in depth: the pivot leaves the wall box")
    flat = [z + L.SILL + 0.65 for z in L.FLOORS]
    for z in L.STAIR_SILLS:
        if min(abs(z + 0.70 - f) for f in flat) < 1.49:
            p.append("a stair window is not half a storey off the flats'")

    spans = {}
    for name, items in ITEMS.items():
        rs = [(k, rects(k, s, z)[0]) for k, s, z in items]
        length = InwardFrame(*WALLS[name]).L
        spans[name] = [(k, r[0], r[1]) for k, r in rs]
        for i, (ka, a) in enumerate(rs):
            if a[0] < 0.3 or a[1] > length - 0.3:
                p.append("%s: %s at %.2f crowds a corner" % (name, ka, a[0]))
            for kb, b in rs[i + 1:]:
                if overlap(a, b, 0.03):
                    p.append("%s: %s and %s overlap at %.2f" % (name, ka, kb, a[0]))
    spans["rear"] += [("balcony", HX - x - L.BALC_W / 2.0, HX - x + L.BALC_W / 2.0)
                      for x in balcony_x()]
    spans["front"] += [("canopy", HX + x - CANOPY_W / 2.0, HX + x + CANOPY_W / 2.0)
                       for x in STAIRS]
    for w, pipe in PIPES:
        p += DP.problems(pipe, "the %s downpipe at %.2f" % (w, pipe.s), spans[w])
    # a balcony takes its door and the kitchen window between its sides
    half = L.BALC_W / 2.0 - L.BALC_T
    for kind, x in (("balcony", L.BALC_DOOR_X), ("kitchen", L.KITCHEN_X)):
        r = rects(kind, x, 0.0)[0]
        if r[0] < L.BALC_X - half or r[1] > L.BALC_X + half:
            p.append("the %s runs into a balcony's side" % kind)
    s = HX
    p += DF.problems(L.FLOOR, "a street door", rects("entrance", s, 0.0)[1],
                     L.REVEAL_DEPTH["entrance"])
    return p


def build_all():
    return BUILD.build_all(check_layout, build_lod)


# ====================================================================== facts
def facts():
    """The sidecar's per-asset half, in the build frame. The street doors open
    to a half landing at grade, between the cellar and the first storey, so
    they open to no listed storey."""
    area = 4.0 * HX * HY
    ids = ("stair_a", "stair_b", "stair_c")       # from the viewer's left
    return {
        "hero": False,
        "dwellings": 6 * len(L.FLOORS),
        "footprint": [(-HX, -HY), (HX, -HY), (HX, HY), (-HX, HY)],
        "storeys": [(z, area) for z in L.FLOORS],
        "doors": [model_facts.wall_door(ids[i], "entrance", *WALLS["front"], HX + x, 0.0,
                                        L.LEAF_W, L.LEAF_H, main=(i == 1))
                  for i, x in enumerate(STAIRS)],
    }


def render_views(out_dir, level=0, res=(1600, 1000)):
    """The working views CLAUDE.md asks for before export, and more at eye
    level; not committed."""
    return SB.render_views(BUILD, out_dir, level, res, figures=((1.6, -7.6), (-4.0, 8.4)),
                           views=(
        SB.AERIAL, SB.AERIAL_REAR,
        SB.look("eye_front", (9.0, -24.0, 1.7), (-3.0, -5.6, 5.0), 30.0),
        SB.look("eye_rear", (-9.0, 24.0, 1.7), (3.0, 5.6, 5.0), 30.0),
        SB.look("entrance", (4.2, -13.2, 1.7), (0.4, -5.6, 3.2)),
        SB.look("balconies", (-6.5, 15.5, 5.5), (-1.0, 5.6, 4.6)),
        SB.look("ridge", (8.0, 12.0, 17.5), (0.6, 0.0, 13.4), 50.0)))


if __name__ == "__main__":
    BUILD.main(build_all, facts)
