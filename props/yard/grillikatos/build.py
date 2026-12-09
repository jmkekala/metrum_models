# SPDX-License-Identifier: GPL-3.0-or-later

"""Deterministic rebuild of grillikatos, LOD0 to LOD2.

A Finnish back-yard grill shelter: a felt pent roof on four posts, a boarded
back wall, boarded half-walls, a brick grill against the back wall with its
stack open through the roof, and a bench. Dimensions, atlas layout and
textures live in grillikatos_atlas.py beside this file. Rebuild from the
repository root, textures first (system Python with scipy and Pillow), then
the tiers in Blender:

    python3 props/yard/grillikatos/grillikatos_atlas.py export
    blender --background --python props/yard/grillikatos/build.py

The Blender step builds the three tiers, exports them, renders preview.png
and the day-only variants.png, saves source.blend and writes the facts
sidecar. `-- facts` rewrites the sidecar alone against the files in export/.

LOD0 is the exact union of its closed solids (asset_build.union(), snapped
to SNAP), welded and limit-dissolved with UV seams kept. LOD1 and LOD2 are
closed solids joined into one mesh where they touch, as the catalog's bench
slats rest on their frames: a union there splits every face a post or a
wall meets and costs more than the solids themselves. No two of their
solids share a vertex (build_lod() checks), so the welded export stays
manifold; the contact faces are listed in notes.md.

    LOD0  four posts, the front beam, four rafters, the roof boards, the fascia
          round them, the back wall and the half-walls under their caps;
          the hearth with its fire opening a recess, the worktop slab, the
          stack open at the top (asset_build.open_stack()); the bench seat
          on three legs.
    LOD1  the roof one slab as deep as the fascia, the rafters painted on
          its underside; the four posts, the front beam, the walls to the
          caps' top, the hearth to the slab's top with the opening painted
          flat, the open stack, the bench seat on two legs.
    LOD2  LOD1 with the bench one box, its legs and the shadow under the
          seat painted on its front.

Pivot: on the ground at the centre of LOD0's plan bounds, which are the
roof's (asset_build's default). Front: the open side toward -Y.
"""

import functools
import importlib
import os
import sys

import bmesh
import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import grillikatos_atlas as L  # noqa: E402  (the dimensions and the atlas layout)
importlib.reload(L)            # an interactive session must not keep a stale layout

sys.path.insert(0, L.SCRIPTS)
import asset_build  # noqa: E402
import shell_build as SB  # noqa: E402

asset_build.check_toolchain()
ASSET = L.ASSET
LEVELS = (0, 1, 2)
A = asset_build.Asset(ASSET, HERE, L.VARIANTS, L.DEFAULT_VARIANT,
                      levels=LEVELS, night_lit=False)
BUILD = A
Builder = functools.partial(SB.Builder, L.ATLAS)


def patch(name):
    c = L.patch_centre(name)
    return lambda co: c


# ================================================================ solids
def hexa(B, x0, x1, y0, y1, zlo, zhi, uv):
    """A six-faced solid over the plan rectangle, its foot and head the
    planes zlo(x, y) and zhi(x, y) (a box, or one sheared with the roof).
    *uv*: face name ('yn', 'xp', 'yp', 'xn', 'top', 'bot') -> UV function."""
    def P(x, y, top):
        return (x, y, zhi(x, y) if top else zlo(x, y))
    B.face([P(x0, y0, 0), P(x1, y0, 0), P(x1, y0, 1), P(x0, y0, 1)], uv["yn"])
    B.face([P(x1, y0, 0), P(x1, y1, 0), P(x1, y1, 1), P(x1, y0, 1)], uv["xp"])
    B.face([P(x1, y1, 0), P(x0, y1, 0), P(x0, y1, 1), P(x1, y1, 1)], uv["yp"])
    B.face([P(x0, y1, 0), P(x0, y0, 0), P(x0, y0, 1), P(x0, y1, 1)], uv["xn"])
    B.face([P(x0, y0, 1), P(x1, y0, 1), P(x1, y1, 1), P(x0, y1, 1)], uv["top"])
    B.face([P(x0, y1, 0), P(x1, y1, 0), P(x1, y0, 0), P(x0, y0, 0)], uv["bot"])
    return B


def flat(z):
    return lambda x, y: z


def on_roof(dz):
    return lambda x, y: L.z_top(y) - dz


def post(xc, yc, ztop):
    h = L.POST / 2.0
    xa, ya = xc - h, yc - h
    uv = {"yn": lambda co: L.post_uv(0, co.x - xa, co.z),
          "xp": lambda co: L.post_uv(1, co.y - ya, co.z),
          "yp": lambda co: L.post_uv(2, xa + L.POST - co.x, co.z),
          "xn": lambda co: L.post_uv(3, ya + L.POST - co.y, co.z),
          "top": patch("trim"), "bot": patch("trim")}
    return hexa(Builder(), xc - h, xc + h, yc - h, yc + h, flat(0.0), flat(ztop), uv)


def slab_under(y):
    """LOD1 and LOD2's roof underside, the fascia's foot."""
    return L.z_top(y) - L.FASCIA_H


def posts(level):
    out = []
    for yc in L.POST_Y:
        if yc > 0 and level == 0:
            top = L.BACK_TOP                    # with the back wall, into the boards
        elif level == 0:
            top = L.beam_bottom(yc) + 0.02      # into the beam: the union joins them
        elif yc < 0:
            top = L.beam_bottom(yc)             # on the front beam
        else:                                   # no back beam: into the slab
            top = slab_under(yc - L.POST / 2.0) + 0.005
        for xc in (-L.POST_X, L.POST_X):
            out.append(post(xc, yc, top))
    return out


def beam(yc):
    yf, yb = yc - L.BEAM_W / 2.0, yc + L.BEAM_W / 2.0
    zt, zb = L.beam_top(yc), L.beam_bottom(yc)
    D, W = L.BEAM_D, L.BEAM_W
    uv = {"yn": lambda co: L.beam_uv(co.x, zt - co.z),
          "xp": patch("trim"), "xn": patch("trim"),
          "bot": lambda co: L.beam_uv(co.x, D + (co.y - yf)),
          "yp": lambda co: L.beam_uv(co.x, D + W + (co.z - zb)),
          "top": lambda co: L.beam_uv(co.x, 2 * D + W + (yb - co.y))}
    # the top runs 5 mm up into the sloping rafters over its full depth
    return hexa(Builder(), -L.BEAM_X, L.BEAM_X, yf, yb, flat(zb), flat(zt + 0.005), uv)


def rafter(xc):
    x0, x1 = xc - L.RAFTER_W / 2.0, xc + L.RAFTER_W / 2.0
    y0, y1 = L.ROOF_Y0 + L.FASCIA_T, L.ROOF_Y1 - L.FASCIA_T
    D, W = L.RAFTER_D, L.RAFTER_W
    uv = {"xn": lambda co: L.rafter_uv(co.y, L.z_board(co.y) - co.z),
          "bot": lambda co: L.rafter_uv(co.y, D + (co.x - x0)),
          "xp": lambda co: L.rafter_uv(co.y, D + W + (co.z - L.z_rafter(co.y))),
          "yn": patch("body"), "yp": patch("body"), "top": patch("body")}
    # the top 5 mm into the boards, so the union joins them
    return hexa(Builder(), x0, x1, y0, y1, on_roof(L.BOARD_T + L.RAFTER_D),
                on_roof(L.BOARD_T - 0.005), uv)


def roof_boards():
    """The felt on its boards, inside the fascia."""
    x0, x1 = -L.ROOF_X + L.FASCIA_T, L.ROOF_X - L.FASCIA_T
    y0, y1 = L.ROOF_Y0 + L.FASCIA_T, L.ROOF_Y1 - L.FASCIA_T
    uv = {"top": lambda co: L.roof_uv(co.x, co.y),
          "bot": lambda co: L.soffit_uv(co.x, co.y),
          "yn": patch("body"), "yp": patch("body"), "xn": patch("body"),
          "xp": patch("body")}
    return hexa(Builder(), x0, x1, y0, y1, on_roof(L.BOARD_T), on_roof(0.0), uv)


def fascia():
    """Four boards round the roof's edge, the felt turned over their tops."""
    T, X, Y0, Y1 = L.FASCIA_T, L.ROOF_X, L.ROOF_Y0, L.ROOF_Y1
    lo, hi = on_roof(L.FASCIA_H), on_roof(0.0)
    out = []
    for y0, y1, outer in ((Y0, Y0 + T, "yn"), (Y1 - T, Y1, "yp")):
        uv = {"yn": lambda co: L.fascia_uv(co.x + X, co.z, co.y),
              "yp": lambda co: L.fascia_uv(X - co.x, co.z, co.y),
              "xn": patch("trim"), "xp": patch("trim"),
              "top": patch("felt"), "bot": patch("trim")}
        out.append(hexa(Builder(), -X, X, y0, y1, lo, hi, uv))
    for x0, x1 in ((-X, -X + T), (X - T, X)):
        uv = {"xp": lambda co: L.fascia_uv(co.y - Y0, co.z, co.y),
              "xn": lambda co: L.fascia_uv(Y1 - co.y, co.z, co.y),
              "yn": patch("trim"), "yp": patch("trim"),
              "top": patch("felt"), "bot": patch("trim")}
        out.append(hexa(Builder(), x0, x1, Y0 + T, Y1 - T, lo, hi, uv))
    return out


def roof_slab():
    """LOD1 and LOD2: the roof one slab as deep as the fascia: felt on top,
    the soffit with its painted rafters under, the fascia round it."""
    X, Y0, Y1 = L.ROOF_X, L.ROOF_Y0, L.ROOF_Y1
    uv = {"top": lambda co: L.roof_uv(co.x, co.y),
          "bot": lambda co: L.soffit_uv(co.x, co.y),
          "yn": lambda co: L.fascia_uv(co.x + X, co.z, co.y),
          "yp": lambda co: L.fascia_uv(X - co.x, co.z, co.y),
          "xp": lambda co: L.fascia_uv(co.y - Y0, co.z, co.y),
          "xn": lambda co: L.fascia_uv(Y1 - co.y, co.z, co.y)}
    return hexa(Builder(), -X, X, Y0, Y1, on_roof(L.FASCIA_H), on_roof(0.0), uv)


def back_wall(level):
    x0, x1 = -L.PX0, L.PX0
    y0, y1 = L.WALL_IN, L.PYB[1] - L.INSET
    top = L.BACK_TOP if level == 0 else slab_under(y0) + 0.005
    uv = {"yn": lambda co: L.board_uv(co.x - x0, co.z),
          "yp": lambda co: L.board_uv(x1 - co.x, co.z),
          "xn": patch("body"), "xp": patch("body"),
          "top": patch("body"), "bot": patch("body")}
    return hexa(Builder(), x0, x1, y0, y1, flat(0.0), flat(top), uv)


def half_wall(side, top, capped):
    """A side half-wall between the posts: boarded both faces, to *top*;
    the top a cap board's middle when *capped* is False (LOD1+)."""
    x0, x1 = (L.WX0, L.WX1) if side > 0 else (-L.WX1, -L.WX0)
    y0, y1 = L.PYF[1], L.PYB[0]
    w_mid = L.CAP_T + L.CAP_W / 2.0
    uv = {"xp": lambda co: L.board_uv(co.y - y0, co.z),
          "xn": lambda co: L.board_uv(y1 - co.y, co.z),
          "yn": patch("body"), "yp": patch("body"), "bot": patch("body"),
          "top": patch("body") if capped else
          (lambda co: L.cap_uv(co.y - y0, w_mid + (co.x - (x0 + x1) / 2.0)))}
    return hexa(Builder(), x0, x1, y0, y1, flat(0.0), flat(top), uv)


def cap(side):
    xc = L.POST_X * side
    x0, x1 = xc - L.CAP_W / 2.0, xc + L.CAP_W / 2.0
    y0, y1 = L.PYF[1], L.PYB[0]
    z0, z1 = L.HALF_TOP, L.CAP_TOP
    T, W = L.CAP_T, L.CAP_W
    uv = {"xn": lambda co: L.cap_uv(co.y - y0, co.z - z0),
          "top": lambda co: L.cap_uv(co.y - y0, T + (co.x - x0)),
          "xp": lambda co: L.cap_uv(co.y - y0, T + W + (z1 - co.z)),
          "yn": patch("trim"), "yp": patch("trim"), "bot": patch("trim")}
    return hexa(Builder(), x0, x1, y0, y1, flat(z0 - 0.005), flat(z1), uv)


def hearth(level):
    """The brick hearth. LOD0: ten courses with the fire opening a recess
    FIRE_DEPTH deep, its floor the grate, under a separate slab. LOD1+: a
    box to the slab's top, the opening painted on its front."""
    x0, x1 = -L.HEARTH_X, L.HEARTH_X
    y0, y1 = L.HEARTH_Y
    top = L.HEARTH_TOP if level == 0 else L.SLAB_TOP
    B = Builder()
    fr = SB.Frame((x0, y0), (x1, y0))           # the front, outward -Y

    def front(co):
        return L.hearth_uv(1, fr.s_of(co), co.z)
    outline = SB.rect_poly((0.0, x1 - x0, 0.0, top))
    if level == 0:
        hole = SB.rect_poly((L.HEARTH_X - L.FIRE_X, L.HEARTH_X + L.FIRE_X) + L.FIRE_Z)
        SB.fill_region(B, fr, outline, [hole], front)
        soot = patch("soot")
        SB.recess(B, fr, hole, 0.0, -L.FIRE_DEPTH, soot,
                  [lambda co: L.grate_uv(co.x, co.y), soot, soot, soot])
    else:
        SB.fill_region(B, fr, outline, [], front, quad=True)
    B.face([(x0, y1, 0.0), (x0, y0, 0.0), (x0, y0, top), (x0, y1, top)],
           lambda co: L.hearth_uv(0, y1 - co.y, co.z))
    B.face([(x1, y0, 0.0), (x1, y1, 0.0), (x1, y1, top), (x1, y0, top)],
           lambda co: L.hearth_uv(2, co.y - y0, co.z))
    B.face([(x1, y1, 0.0), (x0, y1, 0.0), (x0, y1, top), (x1, y1, top)], patch("body"))
    B.face([(x0, y0, top), (x1, y0, top), (x1, y1, top), (x0, y1, top)],
           lambda co: L.slab_uv(co.x, co.y) if level else L.patch_centre("conc"))
    B.face([(x0, y1, 0.0), (x1, y1, 0.0), (x1, y0, 0.0), (x0, y0, 0.0)], patch("conc"))
    return B


def slab():
    o = L.SLAB_OVER
    x0, x1 = -L.HEARTH_X - o, L.HEARTH_X + o
    y0, y1 = L.HEARTH_Y[0] - o, L.HEARTH_Y[1]
    uv = {"top": lambda co: L.slab_uv(co.x, co.y),
          "yn": patch("conc"), "xp": patch("conc"), "xn": patch("conc"),
          "yp": patch("conc"), "bot": patch("conc")}
    return hexa(Builder(), x0, x1, y0, y1, flat(L.HEARTH_TOP - 0.005), flat(L.SLAB_TOP), uv)


SIDE = object()          # open_stack()'s side faces: mapped per face below


class StackFaces:
    """asset_build.open_stack() maps all four sides with one UV function,
    which sees only a vertex; the stack's brick wraps round it face by
    face. This stands in for the Builder and maps each side face by the
    face it is: the axis its corners share and on which side."""

    def __init__(self, B):
        self.B = B

    def face(self, cos, uvfn):
        if uvfn is not SIDE:
            return self.B.face(cos, uvfn)
        x0, x1, y0, y1 = -L.STACK_X, L.STACK_X, L.STACK_Y[0], L.STACK_Y[1]
        xs = {round(c[0], 6) for c in cos}
        ys = {round(c[1], 6) for c in cos}
        if len(ys) == 1:
            face, s = (0, lambda c: c[0] - x0) if abs(cos[0][1] - y0) < 1e-6 else \
                (2, lambda c: x1 - c[0])
        elif len(xs) == 1:
            face, s = (1, lambda c: c[1] - y0) if abs(cos[0][0] - x1) < 1e-6 else \
                (3, lambda c: y1 - c[1])
        else:
            raise ValueError("a stack side that is not axis-aligned")
        return self.B.face(cos, [L.stack_uv(face, s(c), c[2]) for c in cos])


def stack():
    B = Builder()
    asset_build.open_stack(StackFaces(B), -L.STACK_X, L.STACK_X, L.STACK_Y[0],
                           L.STACK_Y[1], L.SLAB_TOP, L.STACK_TOP, L.STACK_WALL,
                           L.FLUE_DEPTH, SIDE, patch("crown"), patch("soot"),
                           patch("conc"))
    return B


def seat(z0):
    x0, x1 = L.BENCH_X
    y0, y1 = L.BENCH_Y
    d, T = x1 - x0, L.SEAT_T
    uv = {"top": lambda co: L.bench_uv(co.y, co.x - x0),
          "xp": lambda co: L.bench_uv(co.y, d + (L.SEAT_TOP - co.z)),
          "bot": lambda co: L.bench_uv(co.y, d + T + (x1 - co.x)),
          "xn": lambda co: L.bench_uv(co.y, 2 * d + T + (co.z - z0)),
          "yn": patch("wood"), "yp": patch("wood")}
    return hexa(Builder(), x0, x1, y0, y1, flat(z0), flat(L.SEAT_TOP), uv)


def leg(yc, level):
    """A front leg under the seat: up into it for the union (LOD0), to its
    underside where the solids only touch (LOD1)."""
    x1 = L.BENCH_X[1]
    h = L.LEG / 2.0
    w = patch("wood")
    uv = {k: w for k in ("yn", "xp", "yp", "xn", "top", "bot")}
    top = L.SEAT_TOP - L.SEAT_T + (0.01 if level == 0 else 0.0)
    return hexa(Builder(), x1 - L.LEG, x1 - 0.004, yc - h, yc + h, flat(0.0), flat(top), uv)


def bench_box():
    """LOD2's bench: one box to the seat's top, its front the seat's edge
    over the painted shadow and legs (grillikatos_atlas.BENCH_FRONT_R)."""
    x0, x1 = L.BENCH_X
    y0, y1 = L.BENCH_Y
    w = patch("wood")
    # the end toward the open front the same strip, its leg at the front
    # corner where LOD1's first leg stands
    first = L.LEG_Y[0] - L.LEG / 2.0
    uv = {"top": lambda co: L.bench_uv(co.y, co.x - x0),
          "xp": lambda co: L.bench_front_uv(co.y, co.z),
          "yn": lambda co: L.bench_front_uv(first + (x1 - co.x), co.z),
          "yp": w, "xn": w, "bot": w}
    # 5 mm short of the back post, or its foot's corner would be the
    # half-wall's
    return hexa(Builder(), x0, x1, y0, y1 - 0.005, flat(0.0), flat(L.SEAT_TOP), uv)


def parts(level):
    """The tier's solids, in union order (the first is the base)."""
    out = [roof_boards() if level == 0 else roof_slab()]
    out += posts(level)
    if level == 0:
        out += fascia()
        out += [rafter(x) for x in L.RAFTER_X]
    out.append(beam(L.POST_Y[0]))
    out.append(back_wall(level))
    for side in (-1, 1):
        out.append(half_wall(side, L.HALF_TOP if level == 0 else L.CAP_TOP, level == 0))
        if level == 0:
            out.append(cap(side))
    out.append(hearth(level))
    if level == 0:
        out.append(slab())
    out.append(stack())
    if level == 0:
        out += [seat(L.SEAT_TOP - L.SEAT_T)] + [leg(y, 0) for y in L.LEG_Y]
    elif level == 1:
        out += [seat(L.SEAT_TOP - L.SEAT_T)] + [leg(y, 1) for y in (L.LEG_Y[0], L.LEG_Y[-1])]
    else:
        out.append(bench_box())
    return out


# ================================================================ tiers
def check_layout():
    """The atlas fits, and the shelter's parts keep their rules."""
    problems = list(L.check_layout())
    zf, zb = L.stack_roof_line()
    if L.STACK_TOP - zf < 0.8:
        problems.append("the stack stands %.2f m over the felt, under 0.8" % (L.STACK_TOP - zf))
    if L.STACK_TOP - L.FLUE_DEPTH <= zf + 0.03:
        problems.append("the flue's floor %.3f is not clear of the roof at %.3f"
                        % (L.STACK_TOP - L.FLUE_DEPTH, zf))
    inner = [x for x in L.RAFTER_X if abs(x) < 1.0]
    if any(abs(x) - L.RAFTER_W / 2.0 < L.STACK_X + 0.05 for x in inner):
        problems.append("a rafter runs within 0.05 m of the stack")
    if L.BENCH_X[1] > -L.HEARTH_X - 0.2:
        problems.append("the bench comes within 0.2 m of the hearth")
    if 2 * L.ROOF_X > 3.05 or L.ROOF_Y1 - L.ROOF_Y0 > 3.05:
        problems.append("the plan exceeds about 3 x 3 m")
    if L.beam_bottom(L.POST_Y[0]) < 1.95:
        problems.append("headroom under the front beam is %.2f m"
                        % L.beam_bottom(L.POST_Y[0]))
    if any(abs(x) + L.RAFTER_W / 2.0 > L.ROOF_X - L.FASCIA_T for x in L.RAFTER_X):
        problems.append("an end rafter runs into the side fascia")
    return problems


def build_lod(level):
    """One tier, checked closed. LOD0: the union of its solids, welded,
    normals out, coplanar faces dissolved where their UVs agree. LOD1 and
    LOD2: the solids joined, each closed, none sharing a vertex with
    another (a shared vertex would weld into an edge on four faces)."""
    name = "{}_LOD{}".format(ASSET, level)
    if level == 0:
        objs = [asset_build.to_object(B, "tmp_%s_%d" % (ASSET, i))
                for i, B in enumerate(parts(level))]
        obj = asset_build.union(objs[0], objs[1:], snap=asset_build.SNAP)
        obj.name, obj.data.name = name, name + "_mesh"
        bm = bmesh.new()
        bm.from_mesh(obj.data)
        bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=1e-5)
        bmesh.ops.dissolve_limit(bm, angle_limit=0.001, verts=bm.verts[:],
                                 edges=bm.edges[:], delimit={'UV', 'MATERIAL'})
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    else:
        bm = bmesh.new()
        for B in parts(level):
            bmesh.ops.recalc_face_normals(B.bm, faces=B.bm.faces[:])
            me = bpy.data.meshes.new("tmp")
            B.bm.to_mesh(me)
            B.bm.free()
            bm.from_mesh(me)
            bpy.data.meshes.remove(me)
        keys = {}
        for v in bm.verts:
            keys.setdefault(tuple(round(c, 4) for c in v.co), []).append(v)
        shared = [k for k, vs in keys.items() if len(vs) > 1]
        if shared:
            raise ValueError("%s LOD%d: %d vertices shared between solids, e.g. %s"
                             % (ASSET, level, len(shared), shared[0]))
        me = bpy.data.meshes.new(name + "_mesh")
        obj = bpy.data.objects.new(name, me)
    open_ = [e for e in bm.edges if len(e.link_faces) != 2]
    flat_ = [f for f in bm.faces if f.calc_area() < 1e-8]
    where = [tuple(round(c, 3) for c in x.verts[0].co) for x in open_ + flat_]
    bm.to_mesh(obj.data)
    bm.free()
    if open_ or flat_:
        raise ValueError("%s LOD%d: %d edges not on two faces, %d faces without "
                         "area, e.g. at %s" % (ASSET, level, len(open_), len(flat_),
                                               where[:4]))
    return obj


def build_all():
    return A.build_all(check_layout, build_lod)


def facts():
    """A yard piece: no doors, storeys or dwellings; the footprint is the
    ground-contact outline, the posts' outer faces."""
    x, yf, yb = L.PX1, L.PYF[0], L.PYB[1]
    return {"hero": False, "dwellings": 0, "storeys": [], "doors": [],
            "footprint": [(-x, yf), (x, yf), (x, yb), (-x, yb)]}


def render_views(out_dir, level=0, res=(1400, 1000)):
    """The six working views (shell_build.render_views()) with a 1.8 m
    figure before the open front, plus the aerial off the back and eye-level
    views into the shelter and at its back corner. Working views only."""
    return SB.render_views(A, out_dir, level, res, distance=40.0, views=(
        SB.AERIAL, SB.AERIAL_REAR,
        SB.look("eye_front", (0.6, -5.5, 1.6), (0.0, 0.3, 1.2), lens=30.0),
        SB.look("eye_corner", (4.2, -3.6, 1.6), (0.0, 0.0, 1.3), lens=30.0),
        SB.look("eye_back", (-3.8, 4.2, 1.6), (0.0, 0.0, 1.4), lens=30.0),
        SB.look("inside", (0.9, -1.0, 1.55), (-0.2, 0.9, 1.0), lens=24.0)),
        figures=[(2.1, -2.1)])


if __name__ == "__main__":
    A.main(build_all, facts)
