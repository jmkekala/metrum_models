# SPDX-License-Identifier: GPL-3.0-or-later

"""Deterministic rebuild of leikkimokki, the child's playhouse, every tier.

A gable-front playhouse for the back yard: a 1.8 x 1.8 m cabin, its roof
carried 0.8 m forward over an open veranda on two posts. Dimensions, atlas
layout and textures live in leikkimokki_atlas.py beside this file. Rebuild
from the repository root, textures first (system Python with scipy and
Pillow), then the tiers in Blender:

    python3 props/yard/leikkimokki/leikkimokki_atlas.py export
    blender --background --python props/yard/leikkimokki/build.py

The Blender step builds the tiers, exports them, renders preview.png and
variants.png (day only: the playhouse is not night-lit), saves source.blend
and writes the facts sidecar. `-- facts` rewrites the sidecar alone,
`-- variants` the sheet alone (asset_build.Asset.main()).

The cabin and the roof are one closed solid stitched by hand (house()): the
walls' tops are the edges of the roof's underside, so the two share their
vertices and no boolean cuts between them. The rest is unioned into it
with the exact boolean (asset_build.union(), snap=SNAP), then welded,
coplanar faces on one mapping merged, and triangulated:

    LOD0  the house with the door and both windows recessed, on the floor
          frame 0.13 m over the ground; the veranda deck; two L-shaped
          railings, each a side panel and a front panel as one prism; two
          side frames, each a post on a railing's corner and the plate
          over it to the cabin as one prism, up into the roof at the eave
          (nothing crosses the veranda's open front); the step; six
          foundation blocks
    LOD1  as LOD0, the walls, deck and railings taken to the ground with the
          gap under the floor and the blocks in it painted on them
    LOD2  as LOD1, the door and the windows painted flat on the walls

Pivot: on the ground at the centre of LOD0's plan bounds, roof and step
included (CLAUDE.md, Props, Yard pieces; asset_build's default), 0.05 m
behind the build origin at the floor's centre. Front: the veranda and the
door toward -Y.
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
import leikkimokki_atlas as L  # noqa: E402  (the dimensions and the atlas layout)
importlib.reload(L)            # an interactive session must not keep a stale layout

sys.path.insert(0, L.SCRIPTS)
import asset_build  # noqa: E402
import shell_build as SB  # noqa: E402

asset_build.check_toolchain()
ASSET = L.ASSET
LEVELS = (0, 1, 2)
A = asset_build.Asset(ASSET, HERE, L.VARIANTS, L.DEFAULT_VARIANT,
                      levels=LEVELS, night_lit=False)
Builder = functools.partial(SB.Builder, L.ATLAS)


def patch(name):
    return SB.uv_patch(L.PATCHES[name])


def base_z(level):
    """The walls' foot: the floor frame's underside on LOD0, whose blocks
    are modelled; the ground from LOD1, whose gap is painted."""
    return L.Z_BASE if level == 0 else 0.0


# ================================================================ solids
WALLS = (("front", (-L.HW, L.Y_CAB), (L.HW, L.Y_CAB)),
         ("east", (L.HW, L.Y_CAB), (L.HW, L.Y_BACK)),
         ("back", (L.HW, L.Y_BACK), (-L.HW, L.Y_BACK)),
         ("west", (-L.HW, L.Y_BACK), (-L.HW, L.Y_CAB)))


def openings(face):
    """The (s0, s1, z0, z1) openings of wall *face*, s along its Frame."""
    if face == "front":
        return [(L.HW - L.DOOR_W / 2, L.HW + L.DOOR_W / 2, L.DOOR_Z0, L.DOOR_Z0 + L.DOOR_H)]
    if face in ("east", "west"):
        s = L.WIN_Y - L.Y_CAB
        return [(s - L.WIN_W / 2, s + L.WIN_W / 2, L.WIN_Z0, L.WIN_Z0 + L.WIN_H)]
    return []


def house(level):
    """The cabin and the roof as one closed solid.

    The roof is a chevron prism along Y (felt slopes, plumb fascias at the
    eaves, barge boards at the rakes) whose underside is open over the
    cabin: each slope's soffit is the U-shaped region outside the cabin's
    plan, and the cabin's walls rise to exactly its edges, the side walls
    to the eave line and the gables to the ridge. With LOD0 and LOD1 the
    door and the windows are holes lined by their reveals and closed set
    back, on the walls' own UVs; on LOD2 the walls are whole and the
    artwork painted in the holes shows flat."""
    B = Builder()
    rx, y0, y1 = L.RX, L.RY0, L.RY1
    zu = L.z_under
    prof = [(-rx, zu(rx)), (-rx, L.z_top(rx)), (0.0, L.Z_RIDGE),
            (rx, L.z_top(rx)), (rx, zu(rx)), (0.0, zu(0.0))]
    # fascia, felt, felt, fascia: the profile's first four edges along Y
    uvs = [L.fascia_uv, L.roof_uv(L.ROOF_R), L.roof_uv(L.ROOF_R), L.fascia_uv]
    for k, uv in enumerate(uvs):
        (ax, az), (bx, bz) = prof[k], prof[k + 1]
        B.face([(ax, y0, az), (ax, y1, az), (bx, y1, bz), (bx, y0, bz)], uv)
    SB.fill_planar(B, [prof], lambda x, z: (x, y0, z), L.rake_uv(True))
    SB.fill_planar(B, [prof], lambda x, z: (x, y1, z), L.rake_uv(False))
    soffit = L.roof_uv(L.SOFFIT_R)
    for sx in (-1.0, 1.0):
        plan = [(rx, y0), (rx, y1), (0.0, y1), (0.0, L.Y_BACK), (L.HW, L.Y_BACK),
                (L.HW, L.Y_CAB), (0.0, L.Y_CAB), (0.0, y0)]
        SB.fill_planar(B, [[(sx * x, y) for x, y in plan]],
                       lambda x, y: (x, y, zu(abs(x))), soffit)

    recessed = level < 2
    w, z0 = 2 * L.HW, base_z(level)
    for face, p0, p1 in WALLS:
        fr = SB.Frame(p0, p1)
        uv = L.wall_uv(face)
        if face in ("front", "back"):
            outline = [(0.0, z0), (w, z0), (w, L.Z_EAVE), (L.HW, L.Z_APEX), (0.0, L.Z_EAVE)]
        else:
            outline = [(0.0, z0), (w, z0), (w, L.Z_EAVE), (0.0, L.Z_EAVE)]
        holes = [SB.rect_poly(r) for r in openings(face)] if recessed else []
        SB.fill_region(B, fr, outline, holes, uv)
        for r in (openings(face) if recessed else []):
            depth = L.DOOR_DEPTH if face == "front" else L.WIN_DEPTH
            # cheeks: sill (the door's threshold board), right, head, left
            sill = patch("sill") if face == "front" else patch("reveal")
            SB.recess(B, fr, SB.rect_poly(r), 0.0, -depth, uv,
                      [sill, patch("reveal"), patch("reveal"), patch("reveal")])
    B.face([(-L.HW, L.Y_CAB, z0), (L.HW, L.Y_CAB, z0), (L.HW, L.Y_BACK, z0),
            (-L.HW, L.Y_BACK, z0)], patch("under"))
    return B


def box(x0, x1, y0, y1, z0, z1, sides, top, bottom):
    B = Builder()
    SB.box(B, x0, x1, y0, y1, z0, z1, sides, top, bottom)
    return B


def deck(level):
    """The veranda's floor frame and deck: the plan between the railings
    and the cabin's front wall, out to the front in the opening, so it
    meets everything round it face to face and overlaps nothing. Its front
    shows in the opening; every other side is against a railing or the
    cabin."""
    t, o, yf = L.RAIL_T, L.OPEN_X, L.Y_FRONT
    x = L.DECK_X
    ring = [(-o, yf), (o, yf), (o, yf + t), (x, yf + t), (x, L.Y_CAB), (-x, L.Y_CAB),
            (-x, yf + t), (-o, yf + t)]
    cap = patch("cap")
    sides = [L.band_uv("front_out")] + [cap] * 7
    B = Builder()
    SB.prism(B, ring, base_z(level), L.Z_FLOOR, sides, L.deck_uv, patch("under"))
    return B


def railings(level):
    """One L-shaped prism a side: the side panel from the cabin's front
    wall to the front corner and the front panel from there to the
    opening, one stud frame clad both sides, as thick as the post that
    stands on its corner. Outer faces flush with the walls."""
    t, o = L.RAIL_T, L.OPEN_X
    hw, yf, yc = L.HW, L.Y_FRONT, L.Y_CAB
    cap = patch("cap")
    east = ([(o, yf), (hw, yf), (hw, yc), (hw - t, yc), (hw - t, yf + t), (o, yf + t)],
            ["front_out", "east_out", None, "east_in", "front_in", None])
    west = ([(-hw, yf), (-o, yf), (-o, yf + t), (-hw + t, yf + t), (-hw + t, yc), (-hw, yc)],
            ["front_out", None, "front_in", "west_in", None, "west_out"])
    out = []
    for ring, faces in (east, west):
        B = Builder()
        SB.prism(B, ring, base_z(level), L.RAIL_Z1,
                 [L.band_uv(f) if f else cap for f in faces], cap, patch("under"))
        out.append(B)
    return out


def side_frames():
    """The veranda's two side frames, each one prism along X: the post on
    the railing's corner and the plate over it from the veranda's front to
    the cabin's front wall, which it meets face to face, its outer face
    flush with the side wall and its top in the roof over its outer edge.
    Nothing crosses the veranda's front: the gable stays open under the
    barge boards, clear in front of the door. The outer and inner faces
    sample one picture, the ends the posts' columns, the plate's underside
    and top its rows."""
    yf, yp, yc = L.Y_FRONT, L.POST_Y1, L.Y_CAB
    z0, zp, z1 = L.RAIL_Z1, L.PLATE_Z0, L.PLATE_Z1
    # the L in (y, z), counter-clockwise seen from +X
    ring = [(yf, z0), (yp, z0), (yp, zp), (yc, zp), (yc, z1), (yf, z1)]
    out = []
    for sx in (-1.0, 1.0):
        xa, xb = sorted((sx * L.POST_X0, sx * L.HW))
        B = Builder()
        for x in (xa, xb):
            SB.fill_planar(B, [ring], lambda y, z, x=x: (x, y, z), L.frame_uv)

        def quad(p, q, uv):
            """The side between ring points p and q, across the frame."""
            B.face([(xa, p[0], p[1]), (xb, p[0], p[1]),
                    (xb, q[0], q[1]), (xa, q[0], q[1])], uv)
        across = (lambda co: co[0] - xa) if sx > 0 else (lambda co: xb - co[0])
        quad(ring[0], ring[1], patch("under"))                               # foot
        quad(ring[1], ring[2], L.post_uv(2, across))                         # post back
        quad(ring[2], ring[3], L.plate_uv("bottom", across))                 # underside
        quad(ring[3], ring[4], patch("under"))                               # on the wall
        quad(ring[4], ring[5], L.plate_uv("top", across))                    # top
        quad(ring[5], ring[0], L.post_uv(0, across))                         # front end
        out.append(B)
    return out


def step():
    side = patch("sill")
    return box(-L.STEP_X, L.STEP_X, L.STEP_Y0, L.STEP_Y1, 0.0, L.STEP_Z,
               [L.step_uv("front"), side, side, side], L.step_uv("top"), patch("under"))


def blocks():
    out = []
    b = L.BLOCK
    for cx, cy in L.BLOCKS:
        sides = [L.block_uv(lambda co, cx=cx: co[0] - cx + b),
                 L.block_uv(lambda co, cy=cy: co[1] - cy + b),
                 L.block_uv(lambda co, cx=cx: cx + b - co[0]),
                 L.block_uv(lambda co, cy=cy: cy + b - co[1])]
        out.append(box(cx - b, cx + b, cy - b, cy + b, 0.0, L.BLOCK_Z, sides,
                       patch("conc"), patch("conc")))
    return out


def parts(level):
    return ([house(level), deck(level), step()] + railings(level) + side_frames()
            + (blocks() if level == 0 else []))


# ================================================================ tiers
def check_layout():
    """The atlas fits, and the parts stand where the brief has them."""
    problems = list(L.check_layout())
    if not L.z_under(L.HW) < L.PLATE_Z1 < L.z_top(L.HW):
        problems.append("the plates' tops are not inside the roof at the walls' line")
    if L.PLATE_Z0 >= L.Z_EAVE:
        problems.append("the plates do not show under the eave line")
    if L.PLATE_Z1 > L.z_under(L.HW - L.POST) + 0.05:
        problems.append("the plates stand high over the soffit at their inner edge")
    if L.STEP_Z >= L.Z_BASE or L.STEP_Y1 >= L.Y_FRONT:
        problems.append("the step touches the deck")
    if L.OPEN_X < L.STEP_X - 0.1 or L.OPEN_X > L.STEP_X:
        problems.append("the opening and the step do not line up")
    if abs(L.DECK_X - (L.HW - L.RAIL_T)) > 1e-9 or L.DECK_Y0 != L.Y_FRONT:
        problems.append("the deck does not meet the railings face to face")
    span_x, span_y = 2 * L.RX, L.RY1 - L.STEP_Y0
    if span_x > 2.5 or span_y > 3.0 + 1e-9:
        problems.append("plan %.2f x %.2f m exceeds 2.5 x 3.0" % (span_x, span_y))
    for cx, cy in L.BLOCKS:
        if abs(cx) + L.BLOCK > L.HW or cy - L.BLOCK < L.Y_FRONT \
                or cy + L.BLOCK > L.Y_BACK:
            problems.append("a block at (%.2f, %.2f) stands out from under the floor"
                            % (cx, cy))
    return problems


def weld_uvs(bm, tol=1e-5):
    """Give a vertex's corners one UV wherever theirs differ by less than
    *tol* (atlas units): the boolean interpolates the UVs of the vertices it
    adds face by face, and a difference in the last bits reads as a seam to
    dissolve_limit's UV delimit, which then keeps the cut pieces of one face
    apart."""
    uv = bm.loops.layers.uv.active
    for v in bm.verts:
        seen = []
        for loop in v.link_loops:
            co = loop[uv].uv
            for ref in seen:
                if abs(co.x - ref.x) < tol and abs(co.y - ref.y) < tol:
                    loop[uv].uv = ref
                    break
            else:
                seen.append(co.copy())


def dissolve_straight(bm, tol=5e-4):
    """Dissolve the corners that lie on a straight edge: a vertex on two
    edges only, within *tol* of the line through its neighbours. The exact
    boolean leaves them where an internal edge of a triangulated face crossed
    a cut, and each costs a triangle on either side."""
    while True:
        drop = []
        for v in bm.verts:
            if len(v.link_edges) != 2:
                continue
            a, b = (e.other_vert(v).co for e in v.link_edges)
            d = b - a
            if d.length < 1e-9:
                continue
            if (v.co - a).cross(d).length / d.length < tol:
                drop.append(v)
        if not drop:
            return
        bmesh.ops.dissolve_verts(bm, verts=drop[:1])


def build_lod(level):
    """One tier as an unlinked object: the closed solids unioned, welded,
    coplanar faces that share a mapping merged, triangulated and checked
    closed."""
    objs = [asset_build.to_object(B, "tmp_%s_%d" % (ASSET, i))
            for i, B in enumerate(parts(level))]
    obj = asset_build.union(objs[0], objs[1:], snap=asset_build.SNAP)
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=1e-5)
    bmesh.ops.dissolve_degenerate(bm, dist=1e-6, edges=bm.edges[:])
    weld_uvs(bm)
    bmesh.ops.dissolve_limit(bm, angle_limit=1e-3, verts=bm.verts[:], edges=bm.edges[:],
                             delimit={'UV'})
    dissolve_straight(bm)
    bmesh.ops.triangulate(bm, faces=bm.faces[:], quad_method='BEAUTY',
                          ngon_method='EAR_CLIP')
    bmesh.ops.dissolve_degenerate(bm, dist=1e-6, edges=bm.edges[:])
    flat = [f for f in bm.faces if f.calc_area() < 1e-8]
    open_ = [e for e in bm.edges if len(e.link_faces) != 2]
    if flat or open_:
        raise ValueError("%s LOD%d: %d zero-area faces, %d edges not on two faces"
                         % (ASSET, level, len(flat), len(open_)))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    name = "{}_LOD{}".format(ASSET, level)
    me = bpy.data.meshes.new(name + "_mesh")
    bm.to_mesh(me)
    bm.free()
    old = obj.data
    bpy.data.objects.remove(obj, do_unlink=True)
    bpy.data.meshes.remove(old)
    return bpy.data.objects.new(name, me)


def build_all():
    return A.build_all(check_layout, build_lod)


def facts():
    """No storeys, dwellings or doors: a playhouse is a yard piece, and its
    child-scale door is no door a consumer may scale by (CLAUDE.md, Props,
    Yard pieces). The footprint is the ground-contact outline: the floor's
    plan, which LOD1-2 take to the ground, and the step before it."""
    hw, yf, sx = L.HW, L.Y_FRONT, L.STEP_X
    return {"hero": False, "dwellings": 0, "storeys": [], "doors": [],
            "footprint": [(-hw, yf), (-sx, yf), (-sx, L.STEP_Y0), (sx, L.STEP_Y0),
                          (sx, yf), (hw, yf), (hw, L.Y_BACK), (-hw, L.Y_BACK)]}


if __name__ == "__main__":
    A.main(build_all, facts)
