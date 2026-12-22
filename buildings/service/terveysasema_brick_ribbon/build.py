# SPDX-License-Identifier: GPL-3.0-or-later

"""Deterministic rebuild of terveysasema_brick_ribbon, all four LOD tiers.

    python3 facade_atlas.py export                 # the textures, first
    blender --background source.blend --python build.py

A small Finnish health centre (*terveysasema*) of about 1985-95: two storeys
of facing brick on a 1.2 m module under a flat roof with a sheet coping.
Windows and dark sheet panels tie into ribbons. On the street a glass double
door stands level with the ground under a steel canopy on two posts, the
waiting room's tall glazing beside it and the sign in separate letters over
that. A stair with its own exit in the front right corner, the staff door at
the rear, a sheet-clad ventilation room and two cowls on the roof, and a wall
ladder up the rear.

The walls, the coping, the parapet's inside and the deck are one closed solid,
with the openings recessed in it (LOD3 paints the doors flush). Canopy, ventilation
room and cowls join it by one exact union; on LOD3 they are closed solids of
their own a hair clear of it. The canopy's posts and the wall ladder touch
nothing on any tier and are appended after the weld. Every number shared with
the atlas comes from facade_atlas.py.
"""

import functools
import importlib
import os
import sys

import bmesh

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
BUILD = asset_build.Asset(L.ASSET, HERE, L.VARIANTS, L.DEFAULT_VARIANT, tint=L.LIT_FACTOR)
Builder = functools.partial(SB.Builder, L.ATLAS)
PPM = L.PPM
EPS = 1e-6
GAP = 2.0 * RS.LEAN_GAP          # what stands clear of what
SUNK = 0.05                      # what is unioned runs this far in
FLAT_FROM = 3                    # from here the doors lie flush and nothing is unioned

# ------------------------------------------------------------------- massing
HX, HY, M = L.HX, L.HY, L.MODULE
RING = [(-HX, -HY), (HX, -HY), (HX, HY), (-HX, HY)]
WALLS = {name: (RING[k], RING[(k + 1) % 4])
         for k, name in enumerate(("front", "right", "rear", "left"))}
UPPER = L.FLOORS_Z[1] + L.SILL

# recesses on each wall: (s of the left edge, foot, cells from left to right)
P = "panel"
RIBBONS = {
    "front": [(1 * M, UPPER, ("win_a", P, "win_b", P, "win_c", P, "win_a", P, "win_b")),
              (3 * M, L.SILL_WAIT, ("waiting",)), (13 * M, L.SILL, ("win_c",))],
    "right": [(1 * M, L.SILL_STAIR, ("stair",)), (4 * M, L.SILL, ("win_b", P, "win_a")),
              (4 * M, UPPER, ("win_c", P, "win_b"))],
    "rear": [(1 * M, UPPER, ("win_b", P, "win_a", P, "win_c", P, "win_b", P, "win_a")),
             (4 * M, L.SILL, ("win_a", P, "win_c", P, "win_b", P, "win_a"))],
    "left": [(2 * M, UPPER, ("win_a", P, "win_b", P, "win_c")),
             (2 * M, L.SILL, ("win_c", P, "win_a", P, "win_b"))],
}
# doors on each wall: (id, region, s of the centre)
DOORS = {"front": [("main", "entrance", 11 * M)], "right": [("stair", "exit", 1.5 * M)],
         "rear": [("staff", "exit", 2 * M)], "left": []}
DOOR_X = -HX + 11 * M            # 3.0

CANOPY = (DOOR_X - L.CANOPY_W / 2.0, DOOR_X + L.CANOPY_W / 2.0, -HY - L.CANOPY_D, -HY)
POST_R, POST_IN = 0.065, 0.28
POSTS = [(x, CANOPY[2] + POST_IN) for x in (CANOPY[0] + POST_IN, CANOPY[1] - POST_IN)]

PLANT = (-5.40, 0.60, 0.00, 4.00)        # the ventilation room, set back 7.2 m from the street
PLANT_LIP = 0.06
COWLS = ((3.60, 1.40), (5.60, 3.20))
COWL_R, COWL_CAP_R, COWL_H = 0.24, 0.38, 0.85

EAVE = RS.Eave(*WALLS["rear"], L.Z_WALL, L.COPE_OUT, L.Z_TOP, 0.0)
LADDER = RS.WallLadder(EAVE, 16 * M, lean=True)          # on the blank pier at the -X end


# ================================================================ UV mappings
def patch(name):
    return SB.uv_patch(L.PATCHES[name])


def uv_wall(fr):
    """Height from the ground up V; a reveal's depth counts on along U, so it
    shows brick returns."""
    off = 16.0 * abs(fr.t.y)     # neighbours do not start on the same brick
    return lambda co: ((fr.s_of(co) + off - fr.out_of(co)) * PPM, L.WALL_Y0 + co.z * PPM)


def uv_run(y0, z0, ppm, along=None):
    """A band that runs round a box: U along the face, V up from z0."""
    def side(axis):
        return lambda co: (((co.x if axis == "x" else co.y) + 16.0) * ppm, y0 + (co.z - z0) * ppm)
    return [side("x"), side("y"), side("x"), side("y")]


# ====================================================================== walls
def ribbon_rect(s0, z0, cells):
    return (s0, s0 + sum(L.OPENINGS[k][0] for k in cells), z0, z0 + L.OPENINGS[cells[0]][1])


def door_rect(kind, s):
    w, h = L.OPENINGS[kind]
    return (s - w / 2.0, s + w / 2.0, 0.0, h)


SIGN_RECT = (L.SIGN_S, L.SIGN_S + L.SIGN_W, L.SIGN_Z, L.SIGN_Z + L.SIGN_H)


def ribbon(B, fr, s0, z0, cells):
    """One recess to a run of windows and panels, its closing face a cell to
    each; returns its outline on the wall."""
    _a, s1, _b, z1 = ribbon_rect(s0, z0, cells)
    d = L.RIBBON_D
    cuts = [s0]
    for k in cells:
        a, b = cuts[-1], cuts[-1] + L.OPENINGS[k][0]
        B.face([fr.P(a, z0, d), fr.P(b, z0, d), fr.P(b, z1, d), fr.P(a, z1, d)],
               SB.uv_region(fr, L.ITEMS[k], a, z0, PPM))
        cuts.append(b)
    side = uv_wall(fr)
    B.face([fr.P(s0, z0), fr.P(s1, z0)] + [fr.P(s, z0, d) for s in reversed(cuts)], patch("sill"))
    B.face([fr.P(s1, z1), fr.P(s0, z1)] + [fr.P(s, z1, d) for s in cuts], patch("head"))
    B.face([fr.P(s1, z0), fr.P(s1, z1), fr.P(s1, z1, d), fr.P(s1, z0, d)], side)
    B.face([fr.P(s0, z1), fr.P(s0, z0), fr.P(s0, z0, d), fr.P(s0, z1, d)], side)
    return rect_poly((s0, s1, z0, z1))


def body(level):
    """Walls, coping, the parapet's inside, the deck and the ground face, one
    closed solid."""
    B = Builder()
    flat = level >= FLAT_FROM
    for name, (p0, p1) in WALLS.items():
        fr = InwardFrame(p0, p1)
        foot = [(0.0, 0.0)]
        for _id, kind, s in DOORS[name]:
            r = door_rect(kind, s)
            fn = SB.uv_region(fr, L.ITEMS[kind], r[0], 0.0, PPM)
            if flat:
                B.face([fr.P(*p) for p in rect_poly(r)], fn)
                foot += [(r[0], 0.0), (r[0], r[3]), (r[1], r[3]), (r[1], 0.0)]
            else:
                cheek = patch("frame") if kind == "entrance" else uv_wall(fr)
                DF.recess(B, fr, r, 0.0, L.DOOR_D[kind], fn,
                          [patch("sill"), cheek, patch("head"), cheek], L.FLOORS[kind])
                foot += DF.notch(r)
        holes = [ribbon(B, fr, s0, z0, cells) for s0, z0, cells in RIBBONS[name]]
        if name == "front":
            B.face([fr.P(*p) for p in rect_poly(SIGN_RECT)],
                   SB.uv_region(fr, L.SIGN, L.SIGN_S, L.SIGN_Z, PPM))
            holes.append(rect_poly(SIGN_RECT))
        SB.fill_region(B, fr, foot + [(fr.L, 0.0), (fr.L, L.Z_WALL), (0.0, L.Z_WALL)], holes,
                       uv_wall(fr))

    def ring(o, z):
        x, y = HX + o, HY + o
        return [(-x, -y, z), (x, -y, z), (x, y, z), (-x, y, z)]
    rings = [ring(0.0, L.Z_WALL), ring(L.COPE_OUT, L.Z_WALL), ring(L.COPE_OUT, L.Z_TOP),
             ring(-L.PARAPET, L.Z_TOP)]
    cope = uv_run(L.COPE_Y0, L.Z_WALL, PPM)
    for lower, upper, fns in zip(rings, rings[1:], ([patch("cope")] * 4, cope, [patch("cope")] * 4)):
        for k in range(4):
            n = (k + 1) % 4
            B.face([lower[k], lower[n], upper[n], upper[k]], fns[k])
    # the deck in two halves, laid the other way about from its middle line
    ix, iy, zt, zd = HX - L.PARAPET, HY - L.PARAPET, L.Z_TOP, L.Z_DECK
    up = patch("upstand")
    for s in (-1.0, 1.0):
        B.face([(-ix, s * iy, zt), (ix, s * iy, zt), (ix, s * iy, zd), (-ix, s * iy, zd)][::int(-s)], up)
        B.face([(s * ix, -iy, zt), (s * ix, iy, zt), (s * ix, iy, zd), (s * ix, 0.0, zd),
                (s * ix, -iy, zd)][::int(s)], up)
        # half a sheet apart in U, so the two never weld into one face
        B.face([(-ix, 0.0, zd), (ix, 0.0, zd), (ix, s * iy, zd), (-ix, s * iy, zd)][::int(s)],
               lambda co, s=s: ((co.x + 16.0) * L.FELT_PPM + (s + 1.0) * L.ATLAS / 4.0,
                                L.FELT_Y0 + abs(co.y) * L.FELT_PPM))
    SB.close_solid(B, patch("blank"), 1)
    return B


# ===================================================================== canopy
def canopy(level):
    """A flat steel canopy, its channel painted on the edge."""
    x0, x1, y0, y1 = CANOPY
    y1 += -GAP if level >= FLAT_FROM else SUNK
    z0, z1 = L.CANOPY_Z
    sx, sy, _w, _h = L.SOFFIT
    q = L.SOF_PPM
    return SB.box(Builder(), x0, x1, y0, y1, z0, z1, uv_run(L.CAN_Y0, z0, PPM),
                  patch("canopy_top"), lambda co: (sx + (co.x - x0) * q, sy + (co.y - y0) * q))


def posts(level):
    n = (12, 8, 6, 3)[level]
    e = patch("post")
    return [SB.prism(Builder(), SB.circle(x, y, POST_R * (1.0 if n > 4 else 1.3), n), 0.0,
                     L.CANOPY_Z[0] - GAP, e, e, e) for x, y in POSTS]


# ======================================================================= roof
def plant(level):
    """The ventilation room: ribbed sheet, two louvres to the street, one to
    the +X end, a door toward the ladder, a sheet cap."""
    x0, x1, y0, y1 = PLANT
    far = level >= FLAT_FROM
    z0, z1 = L.Z_DECK + (GAP if far else -SUNK), L.Z_DECK + L.PLANT_H
    if far:
        z1 -= 0.14 + GAP                 # the cap stands clear over it
    ring = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    sheet = uv_run(L.SHEET_Y0, L.Z_DECK, L.SHEET_PPM)
    lz = L.Z_DECK + 0.75
    B = Builder()
    for k, (p, q) in enumerate(SB.edges(ring)):
        fr = InwardFrame(p, q)
        if k == 0:
            mids, rect, w, h, z = (fr.L * 0.27, fr.L * 0.73), L.LOUVRE, L.LV_W, L.LV_H, lz
        elif k == 1:
            mids, rect, w, h, z = (fr.L / 2.0,), L.LOUVRE, L.LV_W, L.LV_H, lz
        elif k == 3:
            mids, rect, w, h, z = (0.9,), L.HATCH, L.HATCH_W, L.HATCH_H, L.Z_DECK + 0.08
        else:
            mids = ()
        if far and k:
            mids = ()
        holes = [(s - w / 2.0, s + w / 2.0, z, z + h) for s in mids]
        SB.fill_region(B, fr, rect_poly((0.0, fr.L, z0, z1)), [rect_poly(r) for r in holes],
                       sheet[k], quad=True)
        for r in holes:
            B.face([fr.P(*c) for c in rect_poly(r)], SB.uv_region(fr, rect, r[0], z, L.SHEET_PPM))
    B.face([(x, y, z1) for x, y in ring], patch("plant_top"))
    B.face([(x, y, z0) for x, y in reversed(ring)], patch("blank"))
    o, c, z1 = PLANT_LIP, patch("plant_cap"), L.Z_DECK + L.PLANT_H
    return [B, SB.box(Builder(), x0 - o, x1 + o, y0 - o, y1 + o, z1 - 0.14, z1 + 0.04, c,
                      patch("plant_top"), c)]


def cowl(x, y, level):
    """A round cowl: a pipe under a wider cap; on the last tier the two stand
    a hair apart."""
    z, n = L.Z_DECK, (10, 8, 6, 4)[level]
    foot, top = (GAP, -0.10 - GAP) if level >= FLAT_FROM else (-SUNK, 0.0)
    pipe = SB.circle(x, y, COWL_R, n) if n > 4 else SB.circle(x, y, 1.2 * COWL_R, 3)
    return [SB.prism(Builder(), pipe, z + foot, z + COWL_H + top,
                     patch("cowl"), patch("blank"), patch("blank")),
            SB.prism(Builder(), SB.circle(x, y, COWL_CAP_R, n), z + COWL_H - 0.10,
                     z + COWL_H + 0.18, patch("cowl"), patch("cowl_top"), patch("cowl"))]


# =================================================================== assembly
def build_lod(level):
    joined = [canopy(level)] + plant(level)
    for at in COWLS:
        joined += cowl(*at, level)
    loose = posts(level)
    obj = to_object(body(level), "tmp_body")
    if level < FLAT_FROM:
        obj = union(obj, [to_object(B, "tmp_%d" % i) for i, B in enumerate(joined)],
                    snap=asset_build.SNAP)
    else:
        loose += joined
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
    for B in loose:
        bmesh.ops.recalc_face_normals(B.bm, faces=B.bm.faces[:])
    ladder = RS.solids([LADDER], level, RS.Paint(L.ATLAS, strip=L.PIPE_STRIP), extents=True)
    RS.append(obj, [(B, "tmp_loose") for B in loose] + ladder, check=True)
    return obj


# ===================================================================== checks
def check_layout():
    """The constraints that are invisible in the numbers and plain once
    rendered; a list of what is wrong."""
    p = []
    rects = {name: [("the recess at %.1f" % r[0],) + ribbon_rect(*r) for r in RIBBONS[name]]
             + [("the %s door" % i,) + door_rect(k, s) for i, k, s in DOORS[name]]
             for name in WALLS}
    rects["front"].append(("the sign",) + SIGN_RECT)
    for name, items in rects.items():
        length = InwardFrame(*WALLS[name]).L
        for i, a in enumerate(items):
            if a[1] < 1.0 or a[2] > length - 1.0:
                p.append("%s: %s crowds a corner" % (name, a[0]))
            if a[4] > L.Z_WALL - 0.3:
                p.append("%s: %s reaches the coping" % (name, a[0]))
            for b in items[i + 1:]:
                if overlap(a[1:], b[1:], 0.25):
                    p.append("%s: %s and %s crowd each other" % (name, a[0], b[0]))
        for _id, kind, s in DOORS[name]:
            p += DF.problems(L.FLOORS[kind], "the %s" % kind, door_rect(kind, s), L.DOOR_D[kind])
    for name, items in RIBBONS.items():
        for s0, _z, cells in items:
            if len({L.OPENINGS[k][1] for k in cells}) > 1 or abs(s0 / M - round(s0 / M)) > EPS:
                p.append("%s: a ribbon is off the module or its cells differ in height" % name)
    s0, s1 = CANOPY[0] + HX, CANOPY[1] + HX
    for what, a, b, z0, z1 in rects["front"]:
        if a < s1 - EPS and b > s0 + EPS and z0 < L.CANOPY_Z[1] + 0.05 and z1 > L.CANOPY_Z[0] - 0.05:
            p.append("the canopy cuts %s" % what)
    door = door_rect("entrance", 11 * M)
    if any(door[0] - 0.2 < x + HX < door[1] + 0.2 for x, _y in POSTS):
        p.append("a post stands before the door")
    p += RS.problems(LADDER, "the wall ladder", [r[:3] for r in rects["rear"]])
    if L.Z_TOP > 8.0:
        p.append("a wall ladder this tall needs a cage")
    x0, x1, y0, y1 = PLANT
    for x, y in COWLS:
        if x0 - 1.0 < x < x1 + 1.0 and y0 - 1.0 < y < y1 + 1.0:
            p.append("a cowl crowds the ventilation room")
        if abs(x) > HX - 1.5 or abs(y) > HY - 1.5:
            p.append("a cowl crowds the parapet")
    return p


def build_all():
    return BUILD.build_all(check_layout, build_lod)


# ====================================================================== facts
def facts():
    """The sidecar's per-asset half, in the build frame. The footprint is the
    walls; the canopy, its posts and the ladder stand outside it."""
    area = 4.0 * HX * HY
    leaf = {"entrance": (2 * L.LEAF_W, L.LEAF_H), "exit": L.EXIT_LEAF}
    kinds = {"main": "entrance", "stair": "service", "staff": "service"}
    return {
        "hero": False, "dwellings": 0, "footprint": RING,
        "storeys": [(z, area) for z in L.FLOORS_Z],
        "doors": [model_facts.wall_door(i, kinds[i], *WALLS[name], s, 0.0, *leaf[k],
                                        main=i == "main")
                  for name in ("front", "right", "rear") for i, k, s in DOORS[name]],
    }


def render_views(out_dir, level=0, res=(1600, 1000)):
    """The working views CLAUDE.md asks for before export, and more at eye
    level; not committed."""
    return SB.render_views(BUILD, out_dir, level, res, figures=((5.6, -10.6), (9.2, 8.6)), views=(
        SB.AERIAL, SB.AERIAL_REAR,
        SB.look("street", (15.0, -26.0, 1.7), (0.5, -4.0, 3.6), 32.0),
        SB.look("street_w", (-17.0, -22.0, 1.7), (-0.5, -4.0, 3.6), 32.0),
        SB.look("entrance", (-1.6, -17.0, 1.7), (2.2, -8.0, 2.3), 32.0),
        SB.look("exit", (19.0, -15.0, 1.7), (9.0, -4.0, 3.0), 32.0),
        SB.look("yard", (-10.0, 24.0, 1.7), (0.0, 5.0, 3.6), 32.0)))


if __name__ == "__main__":
    BUILD.main(build_all, facts)
