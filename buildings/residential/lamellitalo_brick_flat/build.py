# SPDX-License-Identifier: GPL-3.0-or-later

"""Deterministic rebuild of lamellitalo_brick_flat, all four LOD tiers.

    python3 facade_atlas.py export                 # the textures, first
    blender --background source.blend --python build.py

A Finnish slab block of about 1980: three storeys of facing brick on a low
concrete plinth under a flat felt roof with a dark sheet edge, laid out in
eleven 3.60 m modules. On the street one window a module and storey, and two
stair modules, each a full-height dark bay with a glazed strip over a deep
entrance lobby and its flat canopy. On the yard side stacks of balconies
recessed 1.5 m, a solid front to each.

The walls are one closed ring, cut at three heights so the brick band can
repeat in V; the two dark bays and the six balcony stacks are recesses that
run up into the roof slab. The slab, the balconies' floors and fronts, the
canopies, roof boxes and vents join it by one exact union. The caged wall
ladder, from LOD2 the balconies and vents, and on the last tier the canopies,
are closed solids that touch nothing, appended after the weld. Every number shared with
the atlas comes from facade_atlas.py.
"""

import functools
import importlib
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
# Front (the street) faces -Y; module 1 is at the viewer's left of it.
HX, HY = L.MODULE * L.MODULES / 2.0, 5.70         # 19.80
OV = 0.15                        # the roof's edge past the walls
RIM_W, RIM_D = 0.25, 0.12        # its capping, and how far the felt lies under it
Z_TOP = L.Z_ROOF + L.FASCIA_T    # 10.10
FELT_Z = Z_TOP - RIM_D
BURY = 0.05                      # what runs into a wall
GAP = 2.0 * RS.LEAN_GAP          # what stands clear of one


def module_x(i):
    return (i - 0.5) * L.MODULE - HX


STAIRS = [module_x(i) for i in L.STAIR_MODULES]   # -10.80, 10.80
STACKS = [module_x(i + 1) for i, k in enumerate(L.YARD) if k == "B"]

CANOPY_W, CANOPY_OUT = 3.00, 0.90
CANOPY_Z = (2.58, 2.80)

ROOF_BOX = (1.50, -4.30, -0.90, 1.00)             # half x, y0, y1, height
VENTS = [(x, y, 0.30, h) for x, y, h in (
    (-17.1, 1.9, 0.55), (-14.6, -1.6, 0.40), (-7.6, 2.3, 0.55), (-5.0, -1.2, 0.40),
    (-1.9, 1.9, 0.55), (1.9, -1.6, 0.40), (4.6, 2.3, 0.55), (7.4, -1.2, 0.40),
    (13.9, 1.9, 0.55), (16.9, -1.6, 0.40))]

WALLS = {
    "front": ((-HX, -HY), (HX, -HY)),
    "east": ((HX, -HY), (HX, HY)),
    "rear": ((HX, HY), (-HX, HY)),
    "west": ((-HX, HY), (-HX, -HY)),
}
LEVELS_Z = (0.0,) + L.CUTS + (L.Z_WALL,)          # where the wall ring is cut


def _items():
    """(kind, s, z) on the two long walls: windows by their sill, the dark
    bays and the balcony stacks once each."""
    front, rear = [], []
    fr = InwardFrame(*WALLS["rear"])
    for i in range(1, L.MODULES + 1):
        s = (i - 0.5) * L.MODULE
        if i in L.STAIR_MODULES:
            front += [("lobby", s, 0.0), ("strip", s, L.STRIP_Z0)]
        else:
            front += [("window", s, z + L.SILL) for z in L.FLOORS]
        sr = fr.s_at(module_x(i))
        if L.YARD[i - 1] == "B":
            rear.append(("stack", sr, L.STACK_Z[0]))
        else:
            rear += [("window", sr, z + L.SILL) for z in L.FLOORS]
    return {"front": front, "rear": rear, "east": [], "west": []}


ITEMS = _items()
SIZE = {"window": (L.WIN_W, L.WIN_H), "lobby": (L.STAIR_W, L.LOBBY_H),
        "strip": (L.STAIR_W, L.STRIP_Z1 - L.STRIP_Z0),
        "stack": (L.BALC_W, L.STACK_Z[1] - L.STACK_Z[0])}

# the wall ladder on the +X gable, near the rear corner
EAVE = RS.Eave(*WALLS["east"], L.Z_ROOF, OV, Z_TOP, 0.0)
LADDER = RS.WallLadder(EAVE, 2.0 * HY - 1.10, lean=True)
CAGE = RS.Cage(LADDER)

FLAT_FROM = 2                    # windows and the dark bays' boarding lie flush,
                                 # balconies and vents stand apart, joined to nothing
FAR_FROM = 3                     # long walls painted, fronts without slabs


# ================================================================ UV mappings
def patch(name):
    return SB.uv_patch(L.PATCHES[name])


def layer_of(z):
    return max(k for k, lo in enumerate(LEVELS_Z[:-1]) if z >= lo - EPS)


def uv_wall(fr, layer):
    """Plinth or brick on one layer of the ring; a reveal's depth counts on
    along U, so it shows brick returns."""
    if layer == 0:
        return lambda co: ((fr.s_of(co) - fr.out_of(co)) * PPM, L.PLINTH_Y0 + co.z * PPM)
    z0 = LEVELS_Z[layer]
    return lambda co: ((fr.s_of(co) - fr.out_of(co)) * PPM, L.BR_Y0 + (co.z - z0) * PPM)


def uv_at(fr, rect, s0, z0, ppm=PPM, flip=False):
    return SB.uv_region(fr, rect, s0, z0, ppm, flip)


# ====================================================================== walls
def rect_of(kind, s, z, level=0):
    w, h = SIZE[kind]
    # the lowest slab stands in a stack's recess where it is not joined to it
    foot = L.FLOORS[0] - L.BALC_SLAB - GAP if (kind, level) == ("stack", FLAT_FROM) else z
    return (s - w / 2.0, s + w / 2.0, foot, z + h)


def with_cuts(r):
    """An opening's outline, counter-clockwise from its foot, with a corner
    on each side wherever the wall is cut beside it."""
    s0, s1, z0, z1 = r
    cuts = [z for z in LEVELS_Z if z0 + EPS < z < z1 - EPS]
    return ([(s0, z0), (s1, z0)] + [(s1, z) for z in cuts] + [(s1, z1), (s0, z1)]
            + [(s0, z) for z in reversed(cuts)])


def cheeks(poly, foot, side, head):
    """One UV function per edge of *poly*: *side* is called with the edge's
    middle height."""
    out = []
    for (s0, z0), (s1, z1) in SB.edges(poly):
        if abs(z0 - z1) < EPS:
            out.append(foot if s1 > s0 else head)
        else:
            out.append(side((z0 + z1) / 2.0))
    return out


def window_look(name, s, z):
    """Which window region a window takes, and whether it is turned over: a
    flat's windows are alike, and rooms differ between neighbours."""
    i = int(s // L.MODULE) + 1
    f = min(range(3), key=lambda k: abs(L.FLOORS[k] + L.SILL - z))
    kind = ("win_a", "win_b", "win_c")[(i * 2 + f) % 3]
    left = L.street_vent(i, f) if name == "front" else f % 2 == 0
    return L.WINDOWS[kind] + (L.WIN_W * PPM, L.WIN_H * PPM), left == (kind == "win_b")


def build_item(B, fr, name, kind, s, z, level):
    r = rect_of(kind, s, z, level)
    s0, s1, z0, z1 = r
    flat = level >= FLAT_FROM

    def brick(zm):
        return uv_wall(fr, layer_of(zm))
    if kind == "window":
        rect, flip = window_look(name, s, z)
        fn = uv_at(fr, rect, s0, z0, flip=flip)
        if flat:
            B.face([fr.P(*p) for p in rect_poly(r)], fn)
        else:
            SB.recess(B, fr, rect_poly(r), 0.0, L.WIN_DEPTH, fn,
                      [patch("sill"), brick(z), patch("head"), brick(z)])
    elif kind == "strip":
        fn = uv_at(fr, L.STRIP, s0, L.STRIP_REF)
        poly = with_cuts(r)
        if flat:
            B.face([fr.P(*p) for p in poly], fn)
        else:
            SB.recess(B, fr, poly, 0.0, L.STRIP_DEPTH, fn,
                      cheeks(poly, patch("blank"), brick, patch("blank")))
    elif kind == "lobby":
        # as door_floor.recess(), with the wall's cut as a corner either side
        B.face([fr.P(s0, 0.0), fr.P(s1, 0.0), fr.P(s1, DF.T), fr.P(s0, DF.T)],
               DF.uv(fr, L.FLOOR, s0))
        poly = with_cuts((s0, s1, DF.T, z1))
        SB.recess(B, fr, poly, 0.0, L.LOBBY_DEPTH, uv_at(fr, L.ENTRANCE, s0, 0.0),
                  cheeks(poly, DF.uv(fr, L.FLOOR, s0), brick, patch("lobby_head")))
    else:
        build_stack(B, fr, r, level)


def build_stack(B, fr, r, level):
    """A balcony stack as one recess from the lowest slab into the roof: the
    cuts, and so the back walls' joints, fall inside the slabs."""
    s0, s1, z0, z1 = r
    d = L.BALC_DEPTH
    if level >= FAR_FROM:
        x, y, _w, _h = L.FAR["stack"]
        fn = uv_at(fr, (x, y, 0, 0), s0, z0, L.PPM3)
        SB.recess(B, fr, rect_poly(r), 0.0, d, fn,
                  [patch("far_floor"), patch("inner_side"), patch("ceiling"),
                   patch("inner_side")])
        return
    poly = with_cuts(r)
    sx, sy, _w, _h = L.SIDE

    def storey(zm):
        # the floor a piece shows; the lowest, inside the first slab, has none
        return max((k for k, f in enumerate(L.FLOORS) if f < zm), default=0)

    def side(zm):
        zf = L.FLOORS[storey(zm)]
        return lambda co: (sx - fr.out_of(co) * PPM, sy + (co.z - zf) * PPM)
    SB.recess(B, fr, poly, 0.0, d, None,
              cheeks(poly, patch("pave"), side, patch("ceiling")))
    stops = [z0] + [z for z in LEVELS_Z if z0 + EPS < z < z1 - EPS] + [z1]
    k0 = int((s0 + s1) / 2.0 // L.MODULE)
    for a, b in zip(stops, stops[1:]):
        f = storey((a + b) / 2.0)
        fn = uv_at(fr, L.BACK[("back_a", "back_b")[(k0 + f) % 2]], s0, L.FLOORS[f],
                   flip=stack_flip(k0))
        B.face([fr.P(p, q, d) for p, q in rect_poly((s0, s1, a, b))], fn)


def stack_flip(k):
    """Neighbouring balconies are mirrored."""
    return k % 2 == 0


def fill_region(B, fr, outline, holes, uvfn):
    """A wall region, an (s, z) outline with holes, as constrained Delaunay
    triangles: the tessellator behind shell_build.fill_region() joins the
    collinear corners of a notched outline into slivers."""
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
    """One elevation: a region for each layer, an opening that crosses a cut
    notching both, one that fills a layer's height splitting it."""
    fr = InwardFrame(*WALLS[name])
    rects = [rect_of(*it, level) for it in ITEMS[name]]
    for it in ITEMS[name]:
        build_item(B, fr, name, *it, level)
    for i in range(len(LEVELS_Z) - 1):
        lo, hi = LEVELS_Z[i], LEVELS_Z[i + 1]
        fn = uv_wall(fr, i)
        full = sorted(r for r in rects if r[2] < lo + EPS and r[3] > hi - EPS)
        stops = [0.0] + [v for r in full for v in r[:2]] + [fr.L]
        for s0, s1 in zip(stops[::2], stops[1::2]):
            here = [r for r in rects if s0 - EPS < r[0] and r[1] < s1 + EPS and r not in full]
            foot = sorted(r for r in here if r[2] < lo + EPS and r[3] > lo + EPS)
            head = sorted((r for r in here if r[2] > lo + EPS and r[2] < hi - EPS
                           and r[3] > hi + EPS), reverse=True)
            out = [(s0, lo)]
            for a, b, _z0, z1 in foot:
                out += [(a, lo), (a, z1), (b, z1), (b, lo)]
            out += [(s1, lo), (s1, hi)]
            for a, b, z0, _z1 in head:
                out += [(b, hi), (b, z0), (a, z0), (a, hi)]
            out.append((s0, hi))
            holes = [rect_poly(r) for r in here if r[2] > lo + EPS and r[3] < hi - EPS]
            if i == 0 and name == "front":        # the slabs' nosings' tops
                out = [q for p in out for q in _nosing(p, out, s0, s1)]
            fill_region(B, fr, SB.dedupe(out), holes, fn)


def _nosing(p, out, s0, s1):
    """Beside a lobby the wall's foot also has a corner at the slab's top."""
    lobbies = [rect_of(*it) for it in ITEMS["front"] if it[0] == "lobby"]
    left = any(abs(p[0] - r[1]) < EPS for r in lobbies) and abs(p[0] - s0) < EPS
    right = any(abs(p[0] - r[0]) < EPS for r in lobbies) and abs(p[0] - s1) < EPS
    if right and p[1] < EPS:
        return [p, (p[0], DF.T)]
    if left and p[1] < EPS:
        return [(p[0], DF.T), p]
    return [p]


def build_far_front(B):
    """The last tier's street wall: the painted run of six modules, and its
    first five again. The outer ends carry the gables' corners."""
    fr = InwardFrame(*WALLS["front"])
    x, y, _w, _h = L.FAR["street"]
    cut = L.RUN * L.MODULE
    side = LEVELS_Z[1:-1]
    for a, b in ((0.0, cut), (cut, fr.L)):
        pts = [(a, 0.0), (b, 0.0)] + ([(b, z) for z in side] if b == fr.L else [])
        pts += [(b, L.Z_WALL), (a, L.Z_WALL)]
        pts += [(a, z) for z in reversed(side)] if a == 0.0 else []
        B.face([fr.P(*p) for p in pts], uv_at(fr, (x, y, 0, 0), a, 0.0, L.PPM3))


def build_far_rear(B):
    """The last tier's yard wall: a painted piece between every two balcony
    stacks, the stacks still recessed."""
    fr = InwardFrame(*WALLS["rear"])
    x, y, w, _h = L.FAR["yard"]
    stacks = sorted(rect_of(*it) for it in ITEMS["rear"] if it[0] == "stack")
    for r in stacks:
        build_stack(B, fr, r, FAR_FROM)
        B.face([fr.P(*p) for p in rect_poly((r[0], r[1], 0.0, r[2]))], uv_wall(fr, 0))
        B.face([fr.P(*p) for p in rect_poly((r[0], r[1], r[3], L.Z_WALL))], patch("blank"))
    stops = [0.0] + [v for r in stacks for v in r[:2]] + [fr.L]
    side = LEVELS_Z[1:-1]
    for a, b in zip(stops[::2], stops[1::2]):
        up = side if b == fr.L else L.STACK_Z
        down = side if a == 0.0 else L.STACK_Z
        pts = ([(a, 0.0), (b, 0.0)] + [(b, z) for z in up] + [(b, L.Z_WALL), (a, L.Z_WALL)]
               + [(a, z) for z in reversed(down)])
        if b - a < L.MODULE / 2.0:                # the pier between two stacks
            B.face([fr.P(*p) for p in pts], lambda co, a=a: (
                x + 1.0 + (fr.s_of(co) - a) * L.PPM3, y + co.z * L.PPM3))
            continue
        # an end piece lacks a pier: line its window up with the region's
        u0 = x + (w - (b - a) * L.PPM3 if a == 0.0 else 0.0)
        B.face([fr.P(*p) for p in pts], uv_at(fr, (u0, y, 0, 0), a, 0.0, L.PPM3))


def body(level):
    """The walls as one closed solid, its lid buried in the roof slab."""
    B = Builder()
    for name in WALLS:
        if level >= FAR_FROM and name == "front":
            build_far_front(B)
        elif level >= FAR_FROM and name == "rear":
            build_far_rear(B)
        else:
            build_wall(B, name, level)
    SB.close_solid(B, patch("blank"))
    return B


# ======================================================================= roof
def roof(level):
    """A flat slab: a sheet edge and capping, the felt a little under it, and
    under it a dark strip out past the walls round the balconies' ceilings."""
    B = Builder()
    x1, y1 = HX + OV, HY + OV
    o = [(-x1, -y1), (x1, -y1), (x1, y1), (-x1, y1)]
    a, b = x1 - RIM_W, y1 - RIM_W
    i = [(-a, -b), (a, -b), (a, b), (-a, b)]
    zb, zt = L.Z_ROOF, Z_TOP
    for k in range(4):
        p, q, c, d = o[k], o[(k + 1) % 4], i[k], i[(k + 1) % 4]
        fr = InwardFrame(p, q)
        B.face([p + (zb,), q + (zb,), q + (zt,), p + (zt,)], lambda co, fr=fr: (
            fr.s_of(co) * PPM, L.FASC_Y0 + (co.z - zb) * PPM))
        B.face([p + (zt,), q + (zt,), d + (zt,), c + (zt,)], patch("cap"))
        mid = [(c[0], 0.0, FELT_Z)] if k % 2 else []
        B.face([d + (FELT_Z,)] + mid + [c + (FELT_Z,), c + (zt,), d + (zt,)], patch("cap"))

    def felt(co):
        return ((co.x + 24.0) * PPM, L.ROOF_Y0 + L.ROOF_H - (b - abs(co.y)) * L.ROOF_PPM)

    def rear_felt(co):
        # the other way along, or the weld would merge the two halves across
        # the middle, where V turns back
        return ((36.0 - co.x) * PPM, felt(co)[1])
    ml, mr = (-a, 0.0), (a, 0.0)
    B.face([p + (FELT_Z,) for p in (i[0], i[1], mr, ml)], felt)
    B.face([p + (FELT_Z,) for p in (ml, mr, i[2], i[3])], rear_felt)
    if level >= FAR_FROM:
        B.face([p + (zb,) for p in reversed(o)], patch("soffit"))
        return B
    w = [(-HX, -HY), (HX, -HY), (HX, HY), (-HX, HY)]
    for k in range(4):
        n = (k + 1) % 4
        B.face([o[n] + (zb,), o[k] + (zb,), w[k] + (zb,), w[n] + (zb,)], patch("soffit"))
    B.face([p + (zb,) for p in reversed(w)], patch("ceiling"))
    return B


def roof_box(x):
    hx, y0, y1, h = ROOF_BOX

    def side(co):
        return ((co.x + co.y + 32.0) * PPM, L.SHEET_Y0 + (co.z - FELT_Z) * PPM)
    return SB.box(Builder(), x - hx, x + hx, y0, y1, FELT_Z - BURY, FELT_Z + h, side,
                  patch("roof_flat"), patch("blank"))


def vent(x, y, w, h, level):
    """A square vent pipe with a lid; a stouter pyramid on the last tier,
    which shows it two or three pixels high."""
    r = w / 2.0
    if level >= FAR_FROM:
        B, r, z = Builder(), 0.7 * w, FELT_Z + GAP
        ring = [(x - r, y - r, z), (x + r, y - r, z), (x + r, y + r, z), (x - r, y + r, z)]
        for k in range(4):
            B.face([ring[k], ring[(k + 1) % 4], (x, y, FELT_Z + 1.2 * h)],
                   patch("canopy"))         # felt grey: as dark as the shaded pipes
        B.face(ring[::-1], patch("blank"))
        return B
    foot = GAP if level >= FLAT_FROM else -BURY
    return SB.box(Builder(), x - r, x + r, y - r, y + r, FELT_Z + foot, FELT_Z + h,
                  patch("vent"), patch("cap"), patch("blank"))


# ================================================================ projections
def canopy(x, level):
    """The flat concrete canopy over one entrance."""
    back = -HY - GAP if level >= FAR_FROM else -HY + 0.20
    r = CANOPY_W / 2.0
    return SB.box(Builder(), x - r, x + r, -HY - CANOPY_OUT, back, *CANOPY_Z,
                  patch("canopy_edge"), patch("canopy"), patch("canopy_under"))


def balcony(x, zf, level):
    """One balcony's slab and solid front, an L in section, run into the
    walls either side; from LOD2 it fits between them by a hair instead, and
    on the last tier it is the front alone, clear of the wall."""
    B = Builder()
    half = L.BALC_W / 2.0 - GAP if level == FLAT_FROM else L.FRONT_W / 2.0
    x0, x1 = x - half, x + half
    zb, zt = zf - L.BALC_SLAB, zf + L.BALC_H
    yo = HY + L.BALC_OUT
    fx, fy, _w, _h = L.FRONT

    def front(co):
        return (fx + (x + L.FRONT_W / 2.0 - co.x) * PPM, fy + (co.z - zb) * PPM)
    if level >= FAR_FROM:
        # a wedge, its back sloping in from the rail to the foot
        ya = HY + GAP
        sec = [(yo, zb), (yo, zt), (ya, zt)]
        for k, fn in enumerate((front, patch("rail"), patch("inner"))):
            (yc, zc), (ye, ze) = sec[k], sec[(k + 1) % 3]
            B.face([(x0, yc, zc), (x1, yc, zc), (x1, ye, ze), (x0, ye, ze)], fn)
        for x_ in (x0, x1):
            B.face([(x_,) + q for q in sec], patch("inner"))
        return B
    yi = yo - L.BALC_T
    yb = HY - L.BALC_DEPTH + (GAP if level >= FLAT_FROM else -BURY)
    sec = [(yb, zb), (yo, zb), (yo, zt), (yi, zt), (yi, zf), (yb, zf)]
    fns = [patch("slab"), front, patch("rail"), patch("inner"), patch("pave"), patch("blank")]
    for k, fn in enumerate(fns):
        (ya, za), (yc, zc) = sec[k], sec[(k + 1) % 6]
        B.face([(x0, ya, za), (x1, ya, za), (x1, yc, zc), (x0, yc, zc)], fn)
    for x_ in (x0, x1):
        for half in ((0, 1, 4, 5), (1, 2, 3, 4)):
            B.face([(x_,) + sec[j] for j in half], patch("inner"))
    return B


def balconies(level):
    return [(balcony(x, z, level), "tmp_balcony") for x in STACKS for z in L.FLOORS]


# =================================================================== assembly
def build_lod(level):
    canopies = [(canopy(x, level), "tmp_canopy") for x in STAIRS]
    parts = [(roof(level), "tmp_roof")] + [(roof_box(x), "tmp_box") for x in STAIRS]
    vents = [(vent(*v, level), "tmp_vent") for v in VENTS]
    if level < FLAT_FROM:
        parts, loose = parts + vents + balconies(level), []
    else:
        loose = vents + balconies(level)
    if level < FAR_FROM:
        parts += canopies
    else:
        loose += canopies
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
    for B, _name in loose:
        bmesh.ops.recalc_face_normals(B.bm, faces=B.bm.faces[:])
    loose += RS.solids([LADDER, CAGE], level, RS.Paint(L.ATLAS, strip=L.PIPE_STRIP),
                       extents=True)
    RS.append(obj, loose, check=True)
    return obj


# ===================================================================== checks
def check_layout():
    """The constraints that are invisible in the numbers and plain once
    rendered; a list of what is wrong."""
    p = []
    if [round(x, 3) for x in STAIRS] != [-10.8, 10.8]:
        p.append("the stairs' axes have moved")
    if abs((HY + OV - RIM_W) * L.ROOF_PPM - L.ROOF_H) > 0.5:
        p.append("half the roof does not fill the felt band")
    if (L.Z_WALL - LEVELS_Z[-2]) * PPM > L.BR_P + L.BR_PAD:
        p.append("the top layer outgrows the brick band")
    for z in L.CUTS[1:]:
        if not any(f - L.BALC_SLAB + 0.02 < z < f - 0.02 for f in L.FLOORS):
            p.append("the cut at %.3f is not inside a balcony slab" % z)
    for name, items in ITEMS.items():
        rs = [(k, rect_of(k, s, z)) for k, s, z in items]
        length = InwardFrame(*WALLS[name]).L
        for i, (ka, a) in enumerate(rs):
            if a[0] < 0.3 or a[1] > length - 0.3:
                p.append("%s: %s at %.2f crowds a corner" % (name, ka, a[0]))
            if ka == "window" and any(a[2] < z < a[3] for z in LEVELS_Z):
                p.append("%s: a window crosses a cut" % name)
            for kb, b in rs[i + 1:]:
                if overlap(a, b, 0.1):
                    p.append("%s: %s and %s overlap at %.2f" % (name, ka, kb, a[0]))
    if not L.LOBBY_H < CANOPY_Z[0] + 0.05 or not CANOPY_Z[0] < L.STRIP_Z0 < CANOPY_Z[1]:
        p.append("a canopy does not cover the joint between lobby and strip")
    if L.BALC_OUT > OV - 0.02:
        p.append("the balcony fronts stand out past the roof's edge")
    for x, y, w, _h in VENTS:
        if any(abs(x - s) < ROOF_BOX[0] + w and ROOF_BOX[1] - w < y < ROOF_BOX[2] + w
               for s in STAIRS):
            p.append("the vent at %.1f, %.1f meets a roof box" % (x, y))
    p += DF.problems(L.FLOOR, "a street door", rect_of("lobby", HX, 0.0), L.LOBBY_DEPTH)
    p += RS.problems(LADDER, "the wall ladder", [])
    p += RS.problems(CAGE, "the ladder's cage", [])
    return p


def build_all():
    return BUILD.build_all(check_layout, build_lod)


# ====================================================================== facts
def facts():
    """The sidecar's per-asset half, in the build frame. The street doors open
    into a hall at grade, 0.60 m under the first storey, the rise being
    indoors, so they open to no listed storey. The balconies' recesses count
    in no storey's area, nor the lobbies' in the first's."""
    area = 4.0 * HX * HY - len(STACKS) * L.BALC_W * L.BALC_DEPTH
    lobbies = len(STAIRS) * L.STAIR_W * L.LOBBY_DEPTH
    return {
        "hero": False,
        "dwellings": 6 * len(L.FLOORS),
        "footprint": [(-HX, -HY), (HX, -HY), (HX, HY), (-HX, HY)],
        "storeys": [(z, area - (0.0 if k else lobbies)) for k, z in enumerate(L.FLOORS)],
        "doors": [model_facts.wall_door(name, "entrance", *WALLS["front"], HX + x, 0.0,
                                        L.LEAF_W, L.LEAF_H, main=name == "stair_a")
                  for name, x in zip(("stair_a", "stair_b"), STAIRS)],
    }


def render_views(out_dir, level=0, res=(1600, 1000)):
    """The working views CLAUDE.md asks for before export, and more at eye
    level; not committed."""
    return SB.render_views(BUILD, out_dir, level, res, figures=((-8.2, -7.6), (-4.0, 8.4)),
                           views=(
        SB.AERIAL, SB.AERIAL_REAR,
        SB.look("eye_front", (8.0, -26.0, 1.7), (-4.0, -5.7, 4.6), 30.0),
        SB.look("eye_rear", (-9.0, 25.0, 1.7), (3.0, 5.7, 4.6), 30.0),
        SB.look("entrance", (-6.6, -14.5, 1.7), (-10.6, -5.7, 3.0)),
        SB.look("balconies", (4.5, 15.5, 5.5), (9.6, 5.7, 4.4)),
        SB.look("corner", (30.0, 19.0, 6.0), (17.5, 4.0, 5.0), 35.0)))


if __name__ == "__main__":
    BUILD.main(build_all, facts)
