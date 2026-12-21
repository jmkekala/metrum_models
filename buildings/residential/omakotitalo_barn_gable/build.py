# SPDX-License-Identifier: GPL-3.0-or-later

"""Deterministic rebuild of omakotitalo_barn_gable, all four LOD tiers.

    python3 facade_atlas.py export                  # the textures, first
    blender --background source.blend --python build.py

A composite Finnish detached house of the late 2010s in the form of a barn:
one plain long volume under a 40 degree roof of dark standing-seam sheet, its
ridge along the street, eaves and verges cut almost flush. Dark upright boards
with battens, a row of four tall windows to the street, the front door in a
recess lined with warm timber, one large window a storey in each gable, a
terrace along the back and a slim steel flue.

The build frame is the exported one (Blender x, y = glTF x, -z): the front
faces -Y and the origin is the pivot, the centre of the plan bounds, which
the verges set in x (+-6.60), the landing before the door and the terrace's
step in y (+-5.60).

The house is one wall ring with the entrance recess cut into it, joined with
the roof slab, flue, landing, terrace, pipes, roof ladder and walkway by one
exact union. The wall ladder and the snow guards are lean solids that cut
nothing, appended after the weld. Numbers shared with the atlas come from
facade_atlas.py.
"""

import functools
import importlib
import math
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
import downpipes as DP  # noqa: E402
import model_facts  # noqa: E402
import roof_safety as RS  # noqa: E402
import shell_build as SB  # noqa: E402
from asset_build import to_object, union  # noqa: E402
from shell_build import InwardFrame, fill_region, overlap, rect_poly  # noqa: E402

asset_build.check_toolchain()
TINT = (1.0, 0.88, 0.72)
BUILD = asset_build.Asset(L.ASSET, HERE, L.VARIANTS, L.DEFAULT_VARIANT, tint=TINT)
Builder = functools.partial(SB.Builder, L.ATLAS)
PPM, TAN, EPS = L.PPM, L.TAN, 1e-6

# =============================================================== massing
X0, X1 = -6.50, 6.50             # the gables
Y_F, Y_R = -4.60, 3.20           # the eave walls: street, yard
Y_END = 5.60                     # the plan's extent in y, front and rear
VERGE_OV, EAVE_OV = 0.10, 0.15   # cut almost flush: the barn form's mark
RAKE = X1 + VERGE_OV
Y_RIDGE = (Y_F + Y_R) / 2.0
HALF = (Y_R - Y_F) / 2.0
ROOF_T = L.FASC_H / PPM          # the slab's vertical thickness
INTO = 0.10                      # walls run this far up into the slab
Z_APEX = L.Z_EAVE + HALF * TAN   # the ridge's underside
T_EAVE = L.Z_EAVE + INTO

# the entrance recess
RX0, RX1, R_DEPTH = 1.50, 4.50, 1.20
R_Z = (L.Z_FLOOR, L.Z_FLOOR + L.RECESS_H)
RY = Y_F + R_DEPTH               # its back wall
DOOR_X, LIGHT_X = 3.35, 2.10

# the landing before it, one riser up; the terrace, one step round its outer edge
LANDING = [(-0.05, 0.0), (-0.05, L.Z_FLOOR / 2), (Y_F + Y_END, L.Z_FLOOR / 2),
           (Y_F + Y_END, 0.0)]
DECK_X = (-5.30, 0.90)
DECK_END = Y_END - Y_R           # = L.DECK_L
STEP_W = 0.35
DECK = [(-0.05, 0.0), (-0.05, L.Z_FLOOR), (DECK_END - STEP_W, L.Z_FLOOR),
        (DECK_END - STEP_W, L.Z_FLOOR / 2), (DECK_END, L.Z_FLOOR / 2), (DECK_END, 0.0)]

# the steel flue, just behind the ridge
FLUE_X, FLUE_Y, FLUE_R, FLUE_IN = 0.60, Y_RIDGE + 0.40, 0.15, 0.115
FLUE_Z = (7.00, 8.60)
FLUE_DEPTH = 1.00
FLUE_SIDES = (10, 8, 6, 4)

# ============================================================ elevations
# Each wall: plan ends (counter-clockwise from above, outward on the right),
# its top edge as (s, z) points, whether it is a gable, and its openings
# (kind, s, sill z).
SILL = L.Z_FLOOR + 0.06          # a tall window stands on the plinth by its casing
ROW_X, ROW_PITCH = -2.50, 1.35   # the street row's centre and spacing
YARD_X = (-4.00, -2.20, -0.40)   # window, terrace door, window
BED_X = 4.40
UP_Z = L.Z_UPPER + 0.50


def wall(p0, p1, top, gable=False, items=()):
    return dict(p0=p0, p1=p1, top=top, gable=gable, items=list(items))


LONG = X1 - X0
WALLS = {
    "front": wall((X0, Y_F), (X1, Y_F), [(0, T_EAVE), (LONG, T_EAVE)], items=[
        (kind, ROW_X + (k - 1.5) * ROW_PITCH - X0, SILL)
        for k, kind in enumerate(("win_a", "win_b", "win_b", "win_a"))]),
    "east": wall((X1, Y_F), (X1, Y_R), [(0, T_EAVE), (HALF, Z_APEX + INTO), (2 * HALF, T_EAVE)],
                 True, [("gable_e", HALF, SILL), ("up_e", HALF, UP_Z)]),
    "rear": wall((X1, Y_R), (X0, Y_R), [(0, T_EAVE), (LONG, T_EAVE)], items=[
        ("win_bed", X1 - BED_X, L.Z_FLOOR + 2.10 - L.OPENINGS["win_bed"][1]),
        ("win_terrace", X1 - YARD_X[2], SILL), ("door_glazed", X1 - YARD_X[1], L.Z_FLOOR),
        ("win_terrace", X1 - YARD_X[0], SILL)]),
    "west": wall((X0, Y_R), (X0, Y_F), [(0, T_EAVE), (HALF, Z_APEX + INTO), (2 * HALF, T_EAVE)],
                 True, [("gable_w", HALF, SILL), ("up_w", HALF, UP_Z)]),
}
RECESS_WALL = ((RX0, RY), (RX1, RY))
RECESS_ITEMS = [("side_light", LIGHT_X - RX0, SILL), ("door_front", DOOR_X - RX0, L.Z_FLOOR)]

# ================================================ pipes, roof kit, snow guards
FRONT_P = ((X0, Y_F), (X1, Y_F))
REAR_P = ((X1, Y_R), (X0, Y_R))
PIPE_IN = 0.30                   # from each corner


def under(y):
    """The roof's underside at *y*."""
    return Z_APEX - abs(y - Y_RIDGE) * TAN


# the overhang is too shallow for a swan-neck: the pipes run straight up
PIPES = [DP.Pipe(*p, s, lambda out: L.Z_EAVE - out * TAN)
         for p in (FRONT_P, REAR_P) for s in (PIPE_IN, LONG - PIPE_IN)]
Z_EDGE = under(Y_R + EAVE_OV) + ROOF_T
EAVE_F = RS.Eave(*FRONT_P, L.Z_EAVE, EAVE_OV, Z_EDGE, TAN)
EAVE_R = RS.Eave(*REAR_P, L.Z_EAVE, EAVE_OV, Z_EDGE, TAN)
LADDER_X = 1.90
LADDER_S = X1 - LADDER_X
LADDER = RS.WallLadder(EAVE_R, LADDER_S, lean=True)
WALK_OUT = FLUE_Y + FLUE_R + 0.08 + RS.WALK_W - Y_R          # its downslope edge
ROOF_KIT = [
    RS.RoofLadder(EAVE_R, LADDER_S, EAVE_R.roof_z(WALK_OUT)),
    RS.Walkway(EAVE_R, X1 - FLUE_X + FLUE_R, LADDER_S + RS.HALF, WALK_OUT),
]
KIT_MODES = RS.MODES
PIPE_MODES = DP.MODES[:3] + (DP.MODES[2],)     # three sides came out dearer than four
# snow guards: two bars on brackets along each eave, up the slope from its edge
GUARD_UP, GUARD_END, GUARD_BAR = 0.45, 0.35, 0.035
GUARD_V = ((0.055, 0.090), (0.145, 0.180))      # the bars, off the sheet
GUARDS = [(EAVE_F, GUARD_END, LONG - GUARD_END),
          (EAVE_R, GUARD_END, LADDER_S - RS.HALF - 0.15),
          (EAVE_R, LADDER_S + RS.HALF + 0.15, LONG - GUARD_END)]
GUARD_BRACKET = 1.0              # their spacing: every second seam
# bars, their form, brackets' form, per tier
GUARD_MODES = ((GUARD_V, "box", "prism"), (GUARD_V, "prism", "tetra"),
               (GUARD_V, "prism", None), (((0.055, 0.180),), "prism", None))

# ============================================================== tiers
# ring: casing on the wall, the opening recessed inside it; cut: one recess
# the size of the casing; flush: a flat quad, which no tier needs here.
ITEM_MODES = ("ring", "ring", "cut", "cut")


# ================================================================== UVs
def patch(name):
    return SB.uv_patch(L.PATCHES[name])


def uv_wall(fr, off):
    return lambda co: ((fr.s_of(co) + off) * PPM, L.WALL_Y0 + co.z * PPM)


def uv_gable(fr, off):
    return lambda co: ((fr.s_of(co) + off) * PPM, L.GAB_Y0 + (co.z - L.Z_JOINT) * L.GAB_PPM)


def uv_lining(across, off=0.0):
    """The recess's boards on an upright face, U from *across* (co -> metres)."""
    return lambda co: ((across(co) + off) * PPM, L.LIN_Y0 + (co.z - R_Z[0]) * L.LIN_PPM)


# ================================================================ walls
def item_rects(kind, s, z):
    return SB.item_rects(L.OPENINGS[kind], s, z)


def build_item(B, fr, kind, s, z, mode):
    """An opening's faces; returns the outline its wall region gives up,
    counter-clockwise from its lower left corner."""
    (ol, orr, ob, ot), (il, ir, ib, it) = item_rects(kind, s, z)
    fn = SB.uv_region(fr, L.ITEM_ORIGIN[kind] + (0, 0), ol, ob, PPM)
    o = rect_poly((ol, orr, ob, ot))
    depth = L.REVEAL_DEPTH.get(kind, L.REVEAL_DEFAULT)
    if mode == "flush":
        B.face([fr.P(*p) for p in o], fn)
        return o
    door = kind.startswith("door")
    rev = patch("reveal")
    cheeks = [patch("tread" if door else "sill"), rev, rev, rev]
    if mode == "cut":
        SB.recess(B, fr, o, 0.0, depth, fn, cheeks)
        return o
    i = rect_poly((il, ir, ib, it))
    for k in range(4):
        B.face([fr.P(*o[k]), fr.P(*o[(k + 1) % 4]), fr.P(*i[(k + 1) % 4]), fr.P(*i[k])], fn)
    SB.recess(B, fr, i, 0.0, depth, fn, cheeks)
    if door:
        return [(ol, ob), (il, ib), (ir, ib), (orr, ob), (orr, ot), (ol, ot)]
    return o


def top_at(prof, s):
    for (sa, za), (sb, zb) in zip(prof, prof[1:]):
        if s <= sb + EPS:
            return za + (zb - za) * (s - sa) / (sb - sa)
    return prof[-1][1]


def build_wall(B, w, mode, off, extra=()):
    """One wall from the ground: the wall band, and on a gable the gable band
    over its joint. Every corner carries a vertex at the joint's height, so
    the walls meet on the same vertices."""
    fr = InwardFrame(w["p0"], w["p1"])
    zj, prof = L.Z_JOINT, w["top"]
    lo = [(0.0, 0.0), (fr.L, 0.0), (fr.L, zj)]
    if w["gable"]:
        layers = [(lo + [(0.0, zj)], 0.0, zj, uv_wall(fr, off)),
                  ([(0.0, zj), (fr.L, zj)] + list(reversed(prof)), zj, 99.0, uv_gable(fr, off))]
    else:
        layers = [(lo + list(reversed(prof)) + [(0.0, zj)], 0.0, 99.0, uv_wall(fr, off))]
    placed = 0
    for outline, za, zb, fn in layers:
        holes = list(extra)
        for kind, s, z in w["items"]:
            if za < z < zb:
                holes.append(build_item(B, fr, kind, s, z, mode))
                placed += 1
        fill_region(B, fr, outline, holes, fn)
    if placed != len(w["items"]):
        raise ValueError("an opening straddles the gable's joint")


def entrance(B, mode):
    """The recess, lined with boards, round the front door and its side
    light. Its floor and its back wall share the openings' foot corners."""
    fr = InwardFrame(*RECESS_WALL)
    z0, z1 = R_Z
    foot, floor = [], []
    for kind, s, z in RECESS_ITEMS:
        hole = build_item(B, fr, kind, s, z, mode)
        low = [p for p in hole if abs(p[1] - z0) < EPS]     # left to right, on the floor
        rest = [p for p in hole if abs(p[1] - z0) >= EPS]   # then back over the top
        foot += [low[0]] + list(reversed(rest)) + [low[-1]]
        floor += [s for s, _z in low]
    outline = [(0.0, z0)] + foot + [(fr.L, z0), (fr.L, z1), (0.0, z1)]
    fill_region(B, fr, outline, [], uv_lining(lambda co: co.x + 16.0))
    for x, sg in ((RX0, 1.0), (RX1, -1.0)):
        B.face([(x, Y_F, z0), (x, RY, z0), (x, RY, z1), (x, Y_F, z1)],
               uv_lining(lambda co, sg=sg: co.y * sg + 16.0))
    B.face([(RX0, Y_F, z1), (RX1, Y_F, z1), (RX1, RY, z1), (RX0, RY, z1)],
           lambda co: ((co.x + 16.0) * PPM, L.LIN_Y0 + 14.0 + (co.y - Y_F) * L.LIN_PPM))
    B.face([(RX0, Y_F, z0), (RX1, Y_F, z0), (RX1, RY, z0)]
           + [(RX0 + s, RY, z0) for s in reversed(floor)] + [(RX0, RY, z0)], patch("tread"))


def body(mode):
    """The house's one wall ring, closed by a floor and a lid in the roof."""
    B = Builder()
    mouth = rect_poly((RX0 - X0, RX1 - X0) + R_Z)
    for i, (name, w) in enumerate(WALLS.items()):
        build_wall(B, w, mode, 3.0 * i, [mouth] if name == "front" else [])
    entrance(B, mode)
    SB.close_solid(B, patch("blank"), ridges=[((X1, Y_RIDGE, Z_APEX + INTO),
                                               (X0, Y_RIDGE, Z_APEX + INTO))])
    return B


# ================================================================= roof
def roof():
    """The gable as one slab along X: sheet, gutter boards, verges, and an
    underside in the wall's colour, all but its narrow edges buried."""
    B = Builder()
    yf, yr = Y_F - EAVE_OV, Y_R + EAVE_OV
    ze, zr, t = under(yf), Z_APEX + ROOF_T, ROOF_T
    a, b = -RAKE, RAKE

    def sheet(edge, sign):
        return lambda co: ((co.x + 16.0) * PPM,
                           L.ROOF_Y0 + (co.y - edge) * sign * L.SLOPE_F * L.ROOF_PPM)

    def fascia(co):
        return ((co.x + 16.0) * PPM, L.FASC_Y0 + (co.z - ze) * PPM)

    def verge(co):
        return ((16.0 + abs(co.y - Y_RIDGE) * L.SLOPE_F) * PPM,
                L.VERGE_Y0 + (co.z - under(co.y)) / t * L.VERGE_H)
    B.face([(a, yf, ze + t), (b, yf, ze + t), (b, Y_RIDGE, zr), (a, Y_RIDGE, zr)], sheet(yf, 1.0))
    B.face([(b, yr, ze + t), (a, yr, ze + t), (a, Y_RIDGE, zr), (b, Y_RIDGE, zr)],
           sheet(yr, -1.0))
    B.face([(a, yf, ze), (b, yf, ze), (b, yf, ze + t), (a, yf, ze + t)], fascia)
    B.face([(b, yr, ze), (a, yr, ze), (a, yr, ze + t), (b, yr, ze + t)], fascia)
    for y in (yf, yr):
        B.face([(a, y, ze), (b, y, ze), (b, Y_RIDGE, Z_APEX), (a, Y_RIDGE, Z_APEX)],
               patch("soffit"))
        for x in (a, b):
            B.face([(x, y, ze), (x, Y_RIDGE, Z_APEX), (x, Y_RIDGE, zr), (x, y, ze + t)], verge)
    return B


def flue(n):
    """A round steel flue, open at the top round a sooted bore."""
    B = Builder()
    z0, z1 = FLUE_Z
    zf = z1 - FLUE_DEPTH
    outer, inner = (SB.circle(FLUE_X, FLUE_Y, r, n) for r in (FLUE_R, FLUE_IN))
    fx, fy, fw, fh = L.FLUE
    for k in range(n):
        k1 = (k + 1) % n
        (ax, ay), (bx, by) = outer[k], outer[k1]
        u = [fx + fw * abs(1.0 - 2.0 * j / n) for j in (k, k + 1)]
        v = [fy + fh - (z1 - z) * PPM for z in (max(z0, z1 - fh / PPM), z1)]
        B.face([(ax, ay, z0), (bx, by, z0), (bx, by, z1), (ax, ay, z1)],
               [(u[0], v[0]), (u[1], v[0]), (u[1], v[1]), (u[0], v[1])])
        (cx, cy), (dx, dy) = inner[k], inner[k1]
        B.face([(ax, ay, z1), (bx, by, z1), (dx, dy, z1), (cx, cy, z1)], patch("rim"))
        B.face([(dx, dy, zf), (cx, cy, zf), (cx, cy, z1), (dx, dy, z1)], patch("soot"))
    B.face([(x, y, zf) for x, y in inner], patch("soot"))
    B.face([(x, y, z0) for x, y in reversed(outer)], patch("blank"))
    return B


def flight(x0, x1, wall_y, out, profile, top, side):
    """A solid of *profile*, (distance out from the wall, z) points, between
    *x0* and *x1*: the landing and the terrace."""
    B = Builder()

    def W(x, d, z):
        return (x, wall_y + out * d, z)
    n = len(profile)
    for k in range(n):
        (d0, z0), (d1, z1) = profile[k], profile[(k + 1) % n]
        fn = side if abs(z1 - z0) > EPS else (top if z0 > EPS else patch("blank"))
        B.face([W(x0, d0, z0), W(x1, d0, z0), W(x1, d1, z1), W(x0, d1, z1)], fn)
    B.face([W(x0, d, z) for d, z in profile], side)
    B.face([W(x1, d, z) for d, z in reversed(profile)], side)
    return B


def landing():
    def concrete(co):
        return ((co.x + co.y + 32.0) * PPM, L.WALL_Y0 + co.z * PPM * 0.85)
    return flight(RX0, RX1, Y_F, -1.0, LANDING, patch("tread"), concrete)


def terrace():
    def boards(co):
        return ((co.x + 16.0) * PPM, L.DECK_Y0 + (co.y - Y_R) / L.DECK_L * L.DECK_H)
    return flight(*DECK_X, Y_R, 1.0, DECK, boards, patch("skirt"))


def snow_guards(level, paint):
    """The guards as lean solids: bars, and brackets on their upslope side,
    RS.LEAN_GAP clear of the sheet and of each other."""
    if GUARD_MODES[level] is None:
        return []
    bars, form, bracket = GUARD_MODES[level]
    M = RS.Mesh(paint)
    g = RS.LEAN_GAP
    for e, s0, s1 in GUARDS:
        out = e.eave_out - GUARD_UP * e.cos
        foot = e.point(0.0, out, e.roof_z(out))

        def P(s, u, v, e=e, foot=foot):
            return tuple(foot + e.t * s + e.up * u + e.off * v)
        for v0, v1 in bars:
            RS.bar(M, P, s0, s1, GUARD_BAR, 0.0, v0, v1, form, e.t)
        if bracket is None:
            continue
        n = max(1, int(round((s1 - s0 - 0.5) / GUARD_BRACKET)))
        for k in range(n + 1):
            s = s0 + 0.25 + (s1 - s0 - 0.5) * k / n
            RS.bar(M, lambda v, a, u, s=s, P=P: P(s + a, u, v), g, GUARD_V[-1][1],
                   -0.02, 0.02, GUARD_BAR + g + 0.05, GUARD_BAR + g, bracket, e.off)
    return [(RS._finish(M), "tmp_snow_guard")]


# ============================================================== assembly
def build_lod(level):
    base = to_object(body(ITEM_MODES[level]), "tmp_body")
    paint = RS.Paint(L.ATLAS, strip=L.PIPE_STRIP)
    solids = [(roof(), "tmp_roof"), (flue(FLUE_SIDES[level]), "tmp_flue"),
              (landing(), "tmp_landing"), (terrace(), "tmp_terrace")]
    solids += DP.solids(PIPES, *PIPE_MODES[level], L.PIPE_STRIP, L.ATLAS)
    solids += RS.solids(ROOF_KIT, level, paint, modes=KIT_MODES)
    obj = union(base, [to_object(B, nm) for B, nm in solids], snap=asset_build.SNAP)
    obj.name = "{}_LOD{}".format(L.ASSET, level)
    obj.data.name = obj.name + "_mesh"
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=1e-4)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    bmesh.ops.dissolve_limit(bm, angle_limit=0.001, verts=bm.verts[:], edges=bm.edges[:],
                             delimit={'UV', 'MATERIAL'})
    bm.to_mesh(obj.data)
    bm.free()
    lean = RS.solids([LADDER], level, paint, extents=True, modes=KIT_MODES)
    lean += snow_guards(level, paint)
    if KIT_MODES[level][0] is None:
        # beside the ladder's bare rails the walkway's plank stays: from
        # behind, it and its shadow by the flue outlast the rungs
        lean += [(M, "tmp_plank") for M in ROOF_KIT[1].solid(paint, None, False)]
    RS.append(obj, lean, check=True)
    return obj


# ================================================================ checks
def check_layout():
    p = []
    if abs((HALF + EAVE_OV) * L.SLOPE_F - L.SLOPE_LEN) > EPS:
        p.append("the slope is not the atlas's roof band")
    if (Z_APEX + INTO - L.Z_JOINT) * L.GAB_PPM > L.GAB_H:
        p.append("the gable outgrows its band")
    if T_EAVE * PPM > L.WALL_H:
        p.append("the eave walls outgrow the wall band")
    if abs(DECK_END - L.DECK_L) > EPS:
        p.append("the terrace is not the atlas's deck band's depth")
    # the openings: clear of corners, tops, the joint and each other
    walls = [(n, w, INTO, [("recess", (RX0 - X0, RX1 - X0) + R_Z)] if n == "front" else [])
             for n, w in WALLS.items()]
    walls.append(("recess", dict(p0=RECESS_WALL[0], p1=RECESS_WALL[1], gable=False,
                                 top=[(0, R_Z[1]), (RX1 - RX0, R_Z[1])], items=RECESS_ITEMS),
                  0.0, []))
    for name, w, vis, more in walls:
        fr = InwardFrame(w["p0"], w["p1"])
        rects = [(k, item_rects(k, s, z)[0]) for k, s, z in w["items"]]
        for k, r in rects:
            if r[0] < 0.10 or r[1] > fr.L - 0.10:
                p.append("%s: %s runs into a corner" % (name, k))
            if r[3] > min(top_at(w["top"], r[0]), top_at(w["top"], r[1])) - vis - 0.10:
                p.append("%s: %s is under the roof" % (name, k))
            if w["gable"] and r[2] < L.Z_JOINT + 0.05 and r[3] > L.Z_JOINT - 0.05:
                p.append("%s: %s cuts the joint" % (name, k))
        rects += more
        for i in range(len(rects)):
            for j in range(i + 1, len(rects)):
                if overlap(rects[i][1], rects[j][1], 0.10):
                    p.append("%s: %s and %s overlap" % (name, rects[i][0], rects[j][0]))
    # pipes and the wall ladder against openings, recess and terrace
    fspans = [(k,) + item_rects(k, s, z)[0][:2] for k, s, z in WALLS["front"]["items"]]
    fspans.append(("recess", RX0 - X0, RX1 - X0))
    rspans = [(k,) + item_rects(k, s, z)[0][:2] for k, s, z in WALLS["rear"]["items"]]
    rspans.append(("terrace", X1 - DECK_X[1], X1 - DECK_X[0]))
    for i, pipe in enumerate(PIPES):
        p += DP.problems(pipe, "pipe %d" % i, fspans if i < 2 else rspans)
    p += RS.problems(LADDER, "the wall ladder", rspans + [
        ("pipe", q.s - DP.A, q.s + DP.A) for q in PIPES[2:]])
    if FLUE_Z[1] - FLUE_DEPTH < under(FLUE_Y - FLUE_R) + ROOF_T + 0.01:
        p.append("the flue's floor is down in the roof")
    for k in ("door_front", "door_glazed"):
        if not 2.0 <= L.OPENINGS[k][1] <= 2.4:
            p.append("%s's leaf is outside 2.0-2.4 m" % k)
    return p


def build_all():
    return BUILD.build_all(check_layout, build_lod)


# ================================================================= facts
def facts():
    """The sidecar's per-asset half, in the build frame. The footprint is the
    outer wall with the entrance recess left out of it, as it is out of the
    ground storey's area; the landing and the terrace lie outside. The upper
    storey is the strip with 1.6 m or more under the roof."""
    r = WALLS["rear"]
    clear = model_facts.roof_clear_width(2 * HALF, L.Z_UPPER, L.Z_EAVE, TAN)
    return {
        "hero": False,
        "dwellings": 1,
        "footprint": [(X0, Y_F), (RX0, Y_F), (RX0, RY), (RX1, RY), (RX1, Y_F), (X1, Y_F),
                      (X1, Y_R), (X0, Y_R)],
        "storeys": [(L.Z_FLOOR, LONG * 2 * HALF - (RX1 - RX0) * R_DEPTH),
                    (L.Z_UPPER, LONG * clear)],
        "doors": [
            model_facts.wall_door("front", "entrance", *RECESS_WALL, DOOR_X - RX0, L.Z_FLOOR,
                                  *L.OPENINGS["door_front"][:2], main=True),
            model_facts.wall_door("terrace", "service", r["p0"], r["p1"], X1 - YARD_X[1],
                                  L.Z_FLOOR, *L.OPENINGS["door_glazed"][:2]),
        ],
    }


# ============================================================== previews
def render_views(out_dir, level=0, res=(1400, 1000)):
    """Working views only, into review/: six standard ones, the rear aerial,
    three from eye level and the entrance."""
    return SB.render_views(BUILD, out_dir, level, res, views=(
        SB.AERIAL, SB.AERIAL_REAR, SB.look("street", (9.0, -17.0, 1.7), (0.3, 0.0, 3.4), 30.0),
        SB.look("street_w", (-12.0, -14.0, 1.7), (-0.4, 0.0, 3.4), 30.0),
        SB.look("yard", (-9.0, 16.0, 1.7), (0.0, 0.0, 3.2), 30.0),
        SB.look("door", (1.0, -11.5, 1.7), (2.6, -4.0, 1.7), 35.0)),
        figures=((5.4, -6.0),))


if __name__ == "__main__":
    BUILD.main(build_all, facts)
