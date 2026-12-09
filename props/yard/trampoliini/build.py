# SPDX-License-Identifier: GPL-3.0-or-later

"""Deterministic rebuild of trampoliini, LOD0 and LOD1.

A 3.66 m round garden trampoline with its safety net: the bed (the black
mat in its padded spring cover) on four galvanised W-legs, eight poles and
the net between them. Dimensions, atlas layouts and textures live in
trampoliini_atlas.py beside this file. Rebuild from the repository root,
textures first (system Python with scipy and Pillow), then the tiers in
Blender:

    python3 props/yard/trampoliini/trampoliini_atlas.py export
    blender --background --python props/yard/trampoliini/build.py

The Blender step builds the two tiers, exports them, renders preview.png
and the day-only variants.png, saves source.blend and writes the facts
sidecar. `-- facts` rewrites the sidecar alone against the files in export/;
`-- views DIR` renders the working views of both tiers into DIR.

Every tier is a set of disjoint closed solids in one mesh, not a union: the
bed, the four legs and the net ring touch nothing (check_contacts()), the
poles 3.5 mm clear of the pad's edge and the net 1 mm over the pad.

    LOD0  the bed a 32-sided disc (its top and underside painted in plan,
          its side the pad's skirt); each W-leg one 8-sided tube from the
          top of one pole down to the ground, along it, over the W's middle
          and up the next pole, under a foam cap's dome; the net a closed
          wedge ring of eight runs whose two faces carry the cutout.
    LOD1  the bed 16-sided; each leg a 3-sided tube, a U along the ground
          with a flat top at the cap's crown; the same net.

No LOD2: the LOD1 is already the least that keeps the octagon of poles and
net on a bed with a vertex at every pole and on each axis; dropping the
legs' bases would save 16 of its 188 triangles (notes.md).

Pivot: on the ground at the bed's centre, the centre of LOD0's plan bounds
(asset_build's default). No authored front: the zip door lies in the run
facing -Y, beside its +X pole.
"""

import importlib
import math
import os
import sys

import bmesh
import bpy
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import trampoliini_atlas as L  # noqa: E402  (the dimensions and the atlas layouts)
importlib.reload(L)            # an interactive session must not keep a stale layout

sys.path.insert(0, L.SCRIPTS)
import asset_build  # noqa: E402
import shell_build as SB  # noqa: E402

asset_build.check_toolchain()
ASSET = L.ASSET
LEVELS = (0, 1)
A = asset_build.Asset(ASSET, HERE, L.VARIANTS, L.DEFAULT_VARIANT, levels=LEVELS,
                      night_lit=False, cutout=L.CUTOFF)
BUILD = A
CUT = 1                       # the cutout's material slot


class Solids:
    """One solid's faces in its own bmesh: each face's material slot and
    smoothing group, faces of one group shaded smooth, edges between groups
    or on a flat face sharp."""

    def __init__(self):
        self.B = SB.Builder(L.ATLAS, digits=5)
        self.group = {}

    def face(self, cos, uvs, mat=0, group=None):
        f = self.B.face(cos, uvs, smooth=group is not None)
        if f is None:
            raise ValueError("a degenerate face at %s" % (cos[0],))
        f.material_index = mat
        self.group[f] = group
        return f

    def finish(self):
        for e in self.B.bm.edges:
            g = {self.group.get(f) for f in e.link_faces}
            e.smooth = len(g) == 1 and None not in g
        return self


def patch(name):
    c = L.patch_centre(name)
    return lambda co: c


# ================================================================ the bed
def bed(level):
    """The bed: a disc of n sides from the skirt's foot to the pad's top,
    a vertex on each axis and at every pole."""
    S = Solids()
    n = L.BED_SIDES[level]
    th = [2.0 * math.pi * k / n for k in range(n + 1)]

    def p(t, z):
        return (L.R_BED * math.cos(t), L.R_BED * math.sin(t), z)
    S.face([p(t, L.Z_BED) for t in th[:-1]], lambda co: L.top_uv(co[0], co[1]))
    S.face([p(t, L.Z_SKIRT) for t in reversed(th[:-1])], lambda co: L.under_uv(co[0], co[1]))
    for k in range(n):
        a, b = th[k], th[k + 1]
        S.face([p(a, L.Z_SKIRT), p(b, L.Z_SKIRT), p(b, L.Z_BED), p(a, L.Z_BED)],
               [L.skirt_uv(a, L.Z_SKIRT), L.skirt_uv(b, L.Z_SKIRT),
                L.skirt_uv(b, L.Z_BED), L.skirt_uv(a, L.Z_BED)], group="skirt")
    return S.finish()


# ================================================================ the legs
def sub(a, b):
    return Vector(a) - Vector(b)


def leg(i, level, lift=0.0):
    """W-leg i: one tube along w_profile() in the vertical plane through
    its two poles, its section mitred at every bend. *lift* lowers every
    point below the sleeve by that much, to set the lowest corner on the
    ground. Returns the Solids."""
    ka, kb = L.leg_angles()[i]
    pa = Vector((L.R_M * math.cos(L.pole_angle(ka)), L.R_M * math.sin(L.pole_angle(ka)), 0.0))
    pb = Vector((L.R_M * math.cos(L.pole_angle(kb)), L.R_M * math.sin(L.pole_angle(kb)), 0.0))
    mid = (pa + pb) / 2.0
    e = (pb - pa).normalized()
    side = Vector((e.y, -e.x, 0.0))
    if side.dot(mid) < 0.0:
        side = -side
    prof = [(s, z - lift if z < L.Z_SLEEVE else z) for s, z in L.w_profile(level)]
    P = [mid + e * s + Vector((0.0, 0.0, z)) for s, z in prof]
    d = [(P[j + 1] - P[j]).normalized() for j in range(len(P) - 1)]
    nrm = [side.cross(dj).normalized() for dj in d]
    n = L.MEMBER_SIDES[level]
    a0 = math.pi / n if n % 2 == 0 else -math.pi / 2.0
    ang = [a0 + 2.0 * math.pi * j / n for j in range(n)]
    rings = []
    for j, pt in enumerate(P):
        if j == 0:
            nv, k = nrm[0], 1.0
        elif j == len(P) - 1:
            nv, k = nrm[-1], 1.0
        else:
            nv = (nrm[j - 1] + nrm[j]).normalized()
            k = 1.0 / nv.dot(nrm[j])
        rings.append([pt + side * (L.R_TUBE * math.cos(a)) + nv * (L.R_TUBE * k * math.sin(a))
                      for a in ang])
    S = Solids()
    g = "leg%d" % i
    for j in range(len(P) - 1):
        vertical = abs(d[j].z) > 0.999
        for q in range(n):
            q1 = (q + 1) % n
            quad = [rings[j][q], rings[j][q1], rings[j + 1][q1], rings[j + 1][q]]
            ts = (q / n, (q + 1) / n, (q + 1) / n, q / n)
            if vertical:
                uv = [L.member_uv(v.z, t) for v, t in zip(quad, ts)]
            else:
                uv = [L.base_uv((v - mid).dot(e), t) for v, t in zip(quad, ts)]
            S.face([tuple(v) for v in quad], uv, group=g)
    for j, up in ((0, -1.0), (len(P) - 1, 1.0)):
        ring = rings[j] if up > 0 else list(reversed(rings[j]))
        if level == 0:                      # the foam cap's dome
            apex = P[j] + Vector((0.0, 0.0, L.Z_DOME - L.Z_M_TOP))
            for q in range(n):
                S.face([tuple(ring[q]), tuple(ring[(q + 1) % n]), tuple(apex)],
                       patch("cap"), group=g + "dome")
        else:
            S.face([tuple(v) for v in ring], patch("cap"))
    return S.finish()


def legs(level):
    out = []
    for i in range(4):
        S = leg(i, level)
        low = min(v.co.z for v in S.B.bm.verts)
        S.B.bm.free()
        out.append(leg(i, level, lift=low))
    return out


# ================================================================ the net
def net():
    """The net: a closed wedge ring of eight runs, its corners inside the
    poles, 2 * HT thick at its foot and closing to an edge at its top. Its
    outer and inner faces carry the run's cutout panel (the door's on
    DOOR_RUN), mapped by position, so the panel reads the same from either
    side; the foot samples a clear texel."""
    S = Solids()
    k = L.HT / math.cos(math.pi / L.POLES)

    def corner(j, r, z):
        a = L.pole_angle(j)
        return (r * math.cos(a), r * math.sin(a), z)
    hole = (L.HOLE_UV[0], L.HOLE_UV[1])
    for j in range(L.POLES):
        panel = 1 if j == L.DOOR_RUN else 0
        ob = [corner(j, L.R_NC + k, L.Z_NET0), corner(j + 1, L.R_NC + k, L.Z_NET0)]
        ib = [corner(j, L.R_NC - k, L.Z_NET0), corner(j + 1, L.R_NC - k, L.Z_NET0)]
        tp = [corner(j, L.R_NC, L.Z_NET1), corner(j + 1, L.R_NC, L.Z_NET1)]
        uv0 = [L.net_uv(panel, 0.0, L.Z_NET0), L.net_uv(panel, 1.0, L.Z_NET0)]
        uv1 = [L.net_uv(panel, 0.0, L.Z_NET1), L.net_uv(panel, 1.0, L.Z_NET1)]
        S.face([ob[0], ob[1], tp[1], tp[0]], [uv0[0], uv0[1], uv1[1], uv1[0]], CUT)
        S.face([ib[1], ib[0], tp[0], tp[1]], [uv0[1], uv0[0], uv1[0], uv1[1]], CUT)
        S.face([ob[1], ob[0], ib[0], ib[1]], [hole] * 4, CUT)
    return S.finish()


# ================================================================ the tiers
def parts(level):
    return [bed(level)] + legs(level) + [net()]


def check_layout():
    """The layout fits; the pieces keep clear of one another (also
    checked on the built tiers by check_contacts())."""
    return list(L.check_layout())


def check_contacts(level, solids):
    """No two solids share a vertex: welded, they would share an edge four
    faces round and the export would not be manifold."""
    seen = {}
    for i, S in enumerate(solids):
        for v in S.B.bm.verts:
            key = tuple(round(c, 4) for c in v.co)
            j = seen.setdefault(key, i)
            if j != i:
                raise ValueError("%s LOD%d: solids %d and %d share a vertex at %s"
                                 % (ASSET, level, j, i, key))


def build_lod(level):
    """One tier as an unlinked object: its solids joined into one mesh,
    triangulated, checked closed, its faces' material slots kept."""
    solids = parts(level)
    check_contacts(level, solids)
    bm = bmesh.new()
    for S in solids:
        bmesh.ops.recalc_face_normals(S.B.bm, faces=S.B.bm.faces[:])
        obj = asset_build.to_object(S.B, "tmp_%s" % ASSET)
        bm.from_mesh(obj.data)
        me = obj.data
        bpy.data.objects.remove(obj, do_unlink=True)
        bpy.data.meshes.remove(me)
    bmesh.ops.triangulate(bm, faces=bm.faces[:], quad_method='BEAUTY', ngon_method='BEAUTY')
    flat = [f for f in bm.faces if f.calc_area() < 1e-9]
    open_ = [e for e in bm.edges if len(e.link_faces) != 2]
    low = min(v.co.z for v in bm.verts)
    if flat or open_ or abs(low) > 1e-6:
        raise ValueError("%s LOD%d: %d zero-area faces, %d edges not on two faces, "
                         "lowest point %.6f" % (ASSET, level, len(flat), len(open_), low))
    name = "{}_LOD{}".format(ASSET, level)
    me = bpy.data.meshes.new(name + "_mesh")
    bm.to_mesh(me)
    bm.free()
    return bpy.data.objects.new(name, me)


def build_all():
    return A.build_all(check_layout, build_lod)


def facts():
    """A yard piece: no doors, storeys or dwellings; the footprint is the
    ground-contact outline, the octagon through the eight poles' feet,
    which the W-legs stand on."""
    return {"hero": False, "dwellings": 0, "storeys": [], "doors": [],
            "footprint": [(L.R_M * math.cos(L.pole_angle(k)), L.R_M * math.sin(L.pole_angle(k)))
                          for k in range(L.POLES)]}


def render_views(out_dir, level=0, res=(1400, 1000)):
    """The six working views (shell_build.render_views()) with a 1.8 m
    figure beside the trampoline, plus eye-level views from outside, by
    the door and from inside the net. Working views only."""
    return SB.render_views(A, out_dir, level, res, distance=40.0, views=(
        SB.AERIAL, SB.AERIAL_REAR,
        SB.look("eye_front", (0.3, -7.0, 1.6), (0.0, 0.0, 1.3), lens=30.0),
        SB.look("eye_door", (1.6, -3.4, 1.5), (0.6, -1.6, 1.4), lens=28.0),
        SB.look("eye_side", (7.0, 1.5, 1.6), (0.0, 0.0, 1.0), lens=30.0),
        SB.look("low", (4.0, -4.2, 0.5), (0.0, 0.0, 0.6), lens=28.0),
        SB.look("inside", (-0.6, 0.5, 2.4), (1.2, -1.0, 1.4), lens=24.0)),
        figures=[(-1.2, -2.6)])


if __name__ == "__main__":
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    if argv[:1] == ["views"]:
        print(build_all())
        if not bpy.data.filepath:
            A._clear_factory_scene()
        for lv in LEVELS:
            print(render_views(os.path.join(argv[1], "L%d" % lv), lv))
    else:
        A.main(build_all, facts)
