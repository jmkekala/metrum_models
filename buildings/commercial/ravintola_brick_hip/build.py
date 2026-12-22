# SPDX-License-Identifier: GPL-3.0-or-later

"""Deterministic rebuild of ravintola_brick_hip, all four LOD tiers.

    python3 facade_atlas.py export                 # the textures, first
    blender --background source.blend --python build.py

A Finnish sit-down restaurant of about 1980: one storey of facing brick under
a low hipped tile roof with deep level eaves. The front right corner is cut
back under the same roof as a covered terrace with a deck, two timber posts, a
planked rail and tables; big dining windows, a glazed entrance under a lit box
sign on the fascia, and at the rear the kitchen's door, bins, roof cowls and
extract housing with its safety kit.

The walls are one closed ring round an L; the roof is one solid with a level
underside, so the ring ends inside it and the terrace's ceiling is its soffit.
Deck, housing, cowls, hip caps, roof ladder, walkway and downpipes join by one
exact union. The wall ladder, posts, rail, tables, sign, menu case, bins and
snow guard are closed solids that touch nothing, appended after the weld.
Every number shared with the atlas comes from facade_atlas.py.
"""

import functools
import importlib
import os
import sys

import bmesh
from mathutils import Vector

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
TINT = (1.0, 0.86, 0.66)         # the reference lit factor: a dining room's warm white
BUILD = asset_build.Asset(L.ASSET, HERE, L.VARIANTS, L.DEFAULT_VARIANT, tint=TINT)
Builder = functools.partial(SB.Builder, L.ATLAS)
PPM = L.PPM
EPS = 1e-6
GAP = 2.0 * RS.LEAN_GAP          # what stands clear of what

# ------------------------------------------------------------------- massing
# The street faces -Y. The terrace is the cut corner at +X, -Y.
HX, HY = 8.00, 7.00
OV = 0.60
EX, EY = HX + OV, HY + OV        # the roof's edge
TX, TY = 2.00, -4.00             # the terrace's side wall and back wall
RIDGE = EX - EY                  # half the ridge's length, 1.00
Z_RIDGE = L.Z_EDGE + EY * L.TAN  # 5.733
RING = [(-HX, -HY), (TX, -HY), (TX, TY), (HX, TY), (HX, HY), (-HX, HY)]
WALLS = {
    "front": (RING[0], RING[1]), "terrace_side": (RING[1], RING[2]),
    "terrace_back": (RING[2], RING[3]), "east": (RING[3], RING[4]),
    "rear": (RING[4], RING[5]), "west": (RING[5], RING[0]),
}
DOOR_X = 0.60                    # the main leaf's axis
ENTRANCE_X = DOOR_X - L.LEAF_X + L.OPENINGS["entrance"][0] / 2.0
SERVICE_X = 1.40
LADDER_X = -4.50


def _items():
    """(kind, s, z) on each wall, s from its frame's start."""
    def at(name, plan):
        return InwardFrame(*WALLS[name]).s_at(plan)
    return {
        "front": [("win_a", at("front", -5.80), L.SILL), ("win_b", at("front", -2.70), L.SILL),
                  ("entrance", at("front", ENTRANCE_X), 0.0)],
        "terrace_side": [("terrace", at("terrace_side", -5.40), L.Z_DECK)],
        "terrace_back": [("win_b", at("terrace_back", 3.55), L.SILL),
                         ("win_a", at("terrace_back", 6.35), L.SILL)],
        "east": [("win_a", at("east", -1.90), L.SILL), ("win_b", at("east", 1.30), L.SILL)],
        "rear": [("service", at("rear", SERVICE_X), 0.0),
                 ("small", at("rear", -1.60), L.SILL_SMALL),
                 ("small", at("rear", -6.40), L.SILL_SMALL)],
        "west": [("win_b", at("west", -4.60), L.SILL), ("small", at("west", 0.60), L.SILL_SMALL),
                 ("small", at("west", 3.60), L.SILL_SMALL)],
    }


ITEMS = _items()

# the kitchen's plant on the rear slope
HOUSE = (-1.10, 3.60)            # the extract housing's centre
HOUSE_Z = (4.10, 5.58)
COWLS = ((0.60, 3.10), (2.00, 4.50), (3.30, 3.70))

# gutters' pipes, one near each corner of the walls
PIPES = [DP.eave_pipe(*WALLS[w], s if s > 0 else InwardFrame(*WALLS[w]).L + s,
                      L.Z_SOFFIT, 0.0, OV)
         for w, s in (("front", 0.30), ("east", 0.30), ("rear", 0.30), ("rear", -0.30))]

# the roof safety kit, at the rear
EAVE_R = RS.Eave(*WALLS["rear"], L.Z_SOFFIT, OV, L.Z_EDGE, L.TAN)
EAVE_F = RS.Eave((-HX, -HY), (HX, -HY), L.Z_SOFFIT, OV, L.Z_EDGE, L.TAN)
WALK_OUT = HOUSE[1] + L.HOUSE_W / 2.0 + 0.10 + RS.WALK_W - HY    # its downslope edge
LADDER = RS.WallLadder(EAVE_R, HX - LADDER_X, lean=True)
ROOF_LADDER = RS.RoofLadder(EAVE_R, HX - LADDER_X, EAVE_R.roof_z(WALK_OUT))
WALKWAY = RS.Walkway(EAVE_R, HX - HOUSE[0] - 0.5, HX - LADDER_X + RS.HALF, WALK_OUT)
# a snow guard along the whole street eave, over the entrance and the terrace
GUARD = (EAVE_F, 0.30, 2.0 * HX - 0.30)
GUARD_FAR = (((RS.GUARD_V[0][0], RS.GUARD_V[1][1]),), "prism", None)      # one lying bar
GUARD_MODES = ((RS.GUARD_V, "box", "prism"), (RS.GUARD_V, "prism", "tetra"), GUARD_FAR, GUARD_FAR)

# the terrace
POST = 0.18
POSTS = ((5.40, -6.80), (HX - 0.20, -6.80))
DECK_TOP = L.Z_DECK
RAIL_OUT = 0.04                  # the planks' faces inside the wall planes
PLANK_T = 0.035
RAIL_X0 = 3.25                   # the way in lies between it and the wall
STUB = 0.09                      # the rail's own short posts
TABLES = ((4.45, -5.55), (6.65, -5.55))

SIGN_X, SIGN_Z = DOOR_X, 2.75
SIGN_T = RS.EAVE_CLEAR + RS.RAIL_D                       # as far out as the wall ladder
MENU_AT = (1.62, 1.05)           # beside the door: centre x, foot
BINS = (2.75, 3.50)

FLAT_FROM = 2                    # windows and small doors lie flush
PLAIN_FROM = 3                   # the entrance too; the rail is a panel


# ================================================================ UV mappings
def patch(name):
    return SB.uv_patch(L.PATCHES[name])


def uv_wall(fr):
    """Height from the ground up V; a reveal's depth counts on along U, so it
    shows brick returns."""
    off = 16.0 * abs(fr.t.y)     # neighbours do not start on the same brick
    return lambda co: ((fr.s_of(co) + off - fr.out_of(co)) * PPM, L.WALL_Y0 + co.z * PPM)


# ====================================================================== walls
def rect_of(kind, s, z):
    w, h, _d = L.OPENINGS[kind]
    return (s - w / 2.0, s + w / 2.0, z, z + h)


def flush(kind, level):
    return level >= (PLAIN_FROM if kind == "entrance" else FLAT_FROM)


def build_item(B, fr, kind, s, z, level):
    """An opening's faces; returns its outline on the wall."""
    r = rect_of(kind, s, z)
    fn = SB.uv_region(fr, L.ITEMS[kind], r[0], z, PPM)
    if flush(kind, level):
        B.face([fr.P(*p) for p in rect_poly(r)], fn)
        return rect_poly(r)
    d = L.OPENINGS[kind][2]
    side = uv_wall(fr)
    cheeks = [patch("sill"), side, patch("head"), side]
    if kind in L.FLOORS:
        return DF.recess(B, fr, r, 0.0, d, fn, cheeks, L.FLOORS[kind])
    if kind == "terrace":
        cheeks[0] = patch("deck_edge")
    SB.recess(B, fr, rect_poly(r), 0.0, d, fn, cheeks)
    return rect_poly(r)


def body(level):
    """The walls as one closed solid, its lid buried in the roof."""
    B = Builder()
    for name, (p0, p1) in WALLS.items():
        fr = InwardFrame(p0, p1)
        foot, holes = [(0.0, 0.0)], []
        for kind, s, z in sorted(ITEMS[name], key=lambda it: it[1]):
            out = build_item(B, fr, kind, s, z, level)
            r = rect_of(kind, s, z)
            if z > EPS:
                holes.append(out)
            elif flush(kind, level):
                foot += [(r[0], 0.0), (r[0], r[3]), (r[1], r[3]), (r[1], 0.0)]
            else:
                foot += DF.notch(r)
        outline = foot + [(fr.L, 0.0), (fr.L, L.Z_WALL), (0.0, L.Z_WALL)]
        SB.fill_region(B, fr, outline, holes, uv_wall(fr))
    SB.close_solid(B, patch("blank"))
    return B


# ======================================================================= roof
def slope_z(x, y):
    """The roof's surface at a plan point."""
    return L.Z_EDGE + min(EX - abs(x), EY - abs(y)) * L.TAN


def roof():
    """The hipped roof as one solid: four tiled slopes, boarded fascias, and a
    level underside on a grid, so the eaves' and the terrace's boards have
    UVs of their own; what lies over the rooms goes with the union."""
    B = Builder()
    ze, zs = L.Z_EDGE, L.Z_SOFFIT
    xs = [-EX, -HX, TX, HX, EX]
    ys = [-EY, -HY, -6.0, -5.0, TY, HY, EY]
    a, b = (-RIDGE, 0.0, Z_RIDGE), (RIDGE, 0.0, Z_RIDGE)

    def slope(axis):
        def fn(co):
            d = (EY - abs(co.y)) if axis == "x" else (EX - abs(co.x))
            along = co.x if axis == "x" else co.y
            return ((along + 16.0) * PPM, L.ROOF_Y0 + d * L.SLOPE_F * L.ROOF_PPM)
        return fn
    c = [(-EX, -EY, ze), (EX, -EY, ze), (EX, EY, ze), (-EX, EY, ze)]
    B.face([c[0], c[1], b, a], slope("x"))
    B.face([c[1], c[2], b], slope("y"))
    B.face([c[2], c[3], a, b], slope("x"))
    B.face([c[3], c[0], a], slope("y"))

    def fascia(axis):
        return lambda co: (((co.x if axis == "x" else co.y) + 16.0) * PPM,
                           L.FASC_Y0 + (co.z - zs) * PPM)
    B.face([(x, -EY, zs) for x in xs] + [c[1], c[0]], fascia("x"))
    B.face([(EX, y, zs) for y in ys] + [c[2], c[1]], fascia("y"))
    B.face([(x, EY, zs) for x in reversed(xs)] + [c[3], c[2]], fascia("x"))
    B.face([(-EX, y, zs) for y in reversed(ys)] + [c[0], c[3]], fascia("y"))

    for x0, x1 in zip(xs, xs[1:]):
        for y0, y1 in zip(ys, ys[1:]):
            if (y0 >= HY or y1 <= -HY) or (y1 <= TY and x0 >= TX):
                fn = (lambda y0: lambda co: ((co.x + 16.0) * PPM,
                                             L.SOF_Y0 + (co.y - y0) * PPM))(y0)
            elif x0 >= HX or x1 <= -HX:
                fn = (lambda x0: lambda co: ((co.y + 16.0) * PPM,
                                             L.SOF_Y0 + (co.x - x0) * PPM))(x0)
            else:
                fn = patch("blank")
            B.face([(x0, y0, zs), (x0, y1, zs), (x1, y1, zs), (x1, y0, zs)], fn)
    return B


def cap(p, q, half=0.13, rise=0.055, sink=0.05):
    """One run of ridge or hip tiles: a three-sided bar along p -> q, its
    lower corners under the tiles."""
    B = Builder()
    p, q = Vector(p), Vector(q)
    d = (q - p).normalized()
    side = Vector((d.y, -d.x, 0.0)).normalized()
    up = side.cross(d)
    sec = [side * -half - up * sink, side * half - up * sink, up * rise]
    ring0, ring1 = [tuple(p + s) for s in sec], [tuple(q + s) for s in sec]
    for k in range(3):
        n = (k + 1) % 3
        B.face([ring0[k], ring0[n], ring1[n], ring1[k]], patch("cap"))
    B.face(ring0[::-1], patch("cap"))
    B.face(ring1, patch("cap"))
    return B


def caps():
    out = [cap((-RIDGE - 0.08, 0.0, Z_RIDGE), (RIDGE + 0.08, 0.0, Z_RIDGE))]
    for sx in (-1, 1):
        for sy in (-1, 1):
            t = 0.02             # off the corner, so nothing passes the roof's edge
            foot = Vector((sx * EX, sy * EY, L.Z_EDGE))
            top = Vector((sx * RIDGE, 0.0, Z_RIDGE))
            out.append(cap(foot.lerp(top, t), top))
    return [(B, "tmp_cap%d" % i) for i, B in enumerate(out)]


def housing():
    """The kitchen's extract: a sheet housing with louvres, under a lid."""
    x, y = HOUSE
    r = L.HOUSE_W / 2.0
    hx, hy, _w, _h = L.HOUSE
    z0, z1 = HOUSE_Z

    def side(axis):
        return lambda co: (hx + ((co.x - x if axis == "x" else co.y - y) + r) * PPM,
                           L.HOUSE[1] + L.HOUSE[3] - (z1 - co.z) * PPM)
    lid = SB.box(Builder(), x - r - 0.05, x + r + 0.05, y - r - 0.05, y + r + 0.05, z1 - 0.02,
                 z1 + 0.07, patch("house_top"), patch("house_top"), patch("cowl"))
    return [(SB.box(Builder(), x - r, x + r, y - r, y + r, z0, z1,
                    [side("x"), side("y"), side("x"), side("y")], patch("blank"),
                    patch("blank")), "tmp_house"), (lid, "tmp_house_lid")]


def cowl(x, y, n):
    """A round cowl: a pipe under a wider cap."""
    z = slope_z(x, y)
    pipe = SB.prism(Builder(), SB.circle(x, y, 0.15, n), z - 0.25, z + 0.50, patch("cowl"),
                    patch("blank"), patch("blank"))
    top = SB.prism(Builder(), SB.circle(x, y, 0.27, n), z + 0.42, z + 0.62, patch("cowl"),
                   patch("cowl_top"), patch("cowl"))
    return [(pipe, "tmp_cowl"), (top, "tmp_cowl_cap")]


# ==================================================================== terrace
def box(x0, x1, y0, y1, z0, z1, side, top=None, bottom=None):
    s = patch(side) if isinstance(side, str) else side
    return SB.box(Builder(), x0, x1, y0, y1, z0, z1, s, patch(top or side), patch(bottom or side))


def deck():
    dx, dy, _w, _h = L.DECK
    q = L.DECK_PPM

    def top(co):
        return (dx + (co.x - TX) * q, dy + (co.y + HY) * q)
    B = Builder()
    return SB.box(B, TX - 0.10, HX, -HY, TY + 0.10, 0.0, DECK_TOP, patch("deck_edge"), top,
                  patch("blank"))


def rail(level):
    """Planks on short posts along the street and the terrace's end, real gaps
    between them; one panel a side with the gaps painted on the last tier."""
    yo, xo = -HY + RAIL_OUT, HX - RAIL_OUT
    t = PLANK_T
    ye = TY - GAP                                       # its end at the back wall
    out = []

    def uv(axis):
        return lambda co: (((co.x if axis == "x" else co.y) + 16.0) * PPM,
                           L.RAIL_Y0 + (co.z - DECK_TOP) * PPM)
    fns = [uv("x"), uv("y"), uv("x"), uv("y")]
    if level >= PLAIN_FROM:
        z0, z1 = DECK_TOP + L.PLANKS[0][0], DECK_TOP + L.RAIL_CAP[1]
        return [(box(RAIL_X0, xo, yo, yo + t, z0, z1, fns, "timber_top", "timber_under"), "tmp_rail_f"),
                (box(xo - t, xo, yo + t + GAP, ye, z0, z1, fns, "timber_top", "timber_under"), "tmp_rail_e")]
    for a, b in L.PLANKS:
        z0, z1 = DECK_TOP + a, DECK_TOP + b
        out += [box(RAIL_X0, xo, yo, yo + t, z0, z1, fns, "timber_top", "timber_under"),
                box(xo - t, xo, yo + t + GAP, ye, z0, z1, fns, "timber_top", "timber_under")]
    z0, z1 = (DECK_TOP + v for v in L.RAIL_CAP)
    a, b = 0.03, 0.065                                  # the cap, clear of the posts
    out += [box(RAIL_X0, xo + a, yo - a, yo + b, z0, z1, "timber_top", None, "timber_under"),
            box(xo - b, xo + a, yo + b + GAP, ye, z0, z1, "timber_top", None, "timber_under")]
    if level < FLAT_FROM:
        z0, z1 = DECK_TOP + GAP, z0 - GAP
        a, b = yo + t + GAP, yo + t + GAP + STUB
        out += [box(RAIL_X0, RAIL_X0 + STUB, a, b, z0, z1, "post"),
                box(xo - t - GAP - STUB, xo - t - GAP, ye - STUB, ye, z0, z1, "post")]
    return [(B, "tmp_rail%d" % i) for i, B in enumerate(out)]


def posts():
    r = POST / 2.0
    return [(box(x - r, x + r, y - r, y + r, DECK_TOP + GAP, L.Z_SOFFIT - GAP, "post"),
             "tmp_post") for x, y in POSTS]


def table(x, y, level):
    """A plank table on two trestles between two benches."""
    tx, ty, _w, _h = L.TABLE
    hw, hd = L.TABLE_W / 2.0, L.TABLE_D / 2.0

    def top(co):
        return (tx + (co.x - x + hw) * PPM, ty + (abs(co.y - y) % L.TABLE_D) * PPM)

    def board(y0, y1, z):
        return SB.box(Builder(), x - hw, x + hw, y0, y1, DECK_TOP + z - 0.05, DECK_TOP + z,
                      patch("timber"), lambda co: (tx + (co.x - x + hw) * PPM,
                                                   ty + (co.y - y0) * PPM), patch("table_under"))
    out = [board(y - hd, y + hd, 0.74), board(y - hd - 0.42, y - hd - 0.12, 0.45),
           board(y + hd + 0.12, y + hd + 0.42, 0.45)]
    for side in (-1, 1):
        xc = x + side * (hw - 0.25)
        z0, z1 = DECK_TOP + GAP, DECK_TOP + 0.69 - GAP
        out.append(box(xc - 0.04, xc + 0.04, y - 0.30, y + 0.30, z0, z1, "timber_under"))
        if level < FLAT_FROM:
            for q in (y - hd - 0.27, y + hd + 0.27):
                out.append(box(xc - 0.04, xc + 0.04, q - 0.10, q + 0.10, z0,
                               DECK_TOP + 0.40 - GAP, "timber_under"))
    return [(B, "tmp_table") for B in out]


# =================================================================== fittings
def sign():
    x0 = SIGN_X - L.SIGN_W / 2.0
    sx, sy, _w, _h = L.SIGN
    e = patch("sign_edge")

    def face(co):
        return (sx + (co.x - x0) * L.SIGN_PPM, sy + (co.z - SIGN_Z) * L.SIGN_PPM)
    return (SB.box(Builder(), x0, x0 + L.SIGN_W, -EY - SIGN_T, -EY - GAP, SIGN_Z,
                   SIGN_Z + L.SIGN_H, [face, e, e, e], e, e), "tmp_sign")


def menu_case():
    x, z = MENU_AT
    mx, my, w, _h = L.MENU
    e = patch("menu_edge")

    def face(co):
        return (mx + (co.x - x) * PPM + w / 2.0, my + (co.z - z) * PPM)
    r = L.MENU_W / 2.0
    return (SB.box(Builder(), x - r, x + r, -HY - 0.07, -HY - GAP, z, z + L.MENU_H,
                   [face, e, e, e], e, e), "tmp_menu")


def bin_at(x):
    """A wheeled bin under the eave by the kitchen door: a taper, its lid
    sloping to the front."""
    bx, by, w, h = L.BIN
    r = L.BIN_W / 2.0
    y0, y1 = HY + 0.03, HY + OV - 0.03
    z0, z1 = GAP * 2, L.BIN_H
    B = Builder()
    ring0 = [(x - 0.8 * r, y0 + 0.04, z0), (x + 0.8 * r, y0 + 0.04, z0),
             (x + 0.8 * r, y1 - 0.08, z0), (x - 0.8 * r, y1 - 0.08, z0)]
    ring1 = [(x - r, y0, z1 + 0.06), (x + r, y0, z1 + 0.06), (x + r, y1, z1 - 0.04),
             (x - r, y1, z1 - 0.04)]

    def front(co):
        return (bx + (x + r - co.x) * PPM, by + co.z * PPM)
    fns = [patch("bin_side"), patch("bin_side"), front, patch("bin_side")]
    for k in range(4):
        n = (k + 1) % 4
        B.face([ring0[k], ring0[n], ring1[n], ring1[k]], fns[k])
    B.face(ring1, patch("bin_top"))
    B.face(ring0[::-1], patch("blank"))
    return (B, "tmp_bin")


# =================================================================== assembly
COWL_SIDES = (8, 6, 4, 4)
PIPE_MODES = DP.MODES


def build_lod(level):
    strip = RS.Paint(L.ATLAS, strip=L.PIPE_STRIP)
    parts = [(roof(), "tmp_roof"), (deck(), "tmp_deck")] + housing()
    if level < PLAIN_FROM:
        parts += caps()
    for x, y in COWLS:
        parts += cowl(x, y, COWL_SIDES[level])
    parts += DP.solids(PIPES, *PIPE_MODES[level], L.PIPE_STRIP, L.ATLAS)
    parts += RS.solids([ROOF_LADDER, WALKWAY], level, strip)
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
    loose = rail(level) + posts() + [sign()]
    if level < PLAIN_FROM:
        loose += [t for at in TABLES for t in table(*at, level)]
    loose += [bin_at(x) for x in BINS] + [menu_case()]
    for B, _name in loose:
        bmesh.ops.recalc_face_normals(B.bm, faces=B.bm.faces[:])
    loose += RS.solids([LADDER], level, strip, extents=True)
    loose += RS.snow_guards([GUARD], GUARD_MODES[level],
                            RS.Paint(L.ATLAS, patch=SB.patch_centre(L.PATCHES["guard"])))
    RS.append(obj, loose, check=True)
    return obj


# ===================================================================== checks
def check_layout():
    """The constraints that are invisible in the numbers and plain once
    rendered; a list of what is wrong."""
    p = []
    if abs(L.RUN - EY) > EPS:
        p.append("the slope is not the atlas's run")
    if abs(SIGN_T - (LADDER.standoff + RS.RAIL_D - OV)) > EPS:
        p.append("sign and wall ladder do not balance: the pivot leaves the walls' centre")
    for name, items in ITEMS.items():
        fr = InwardFrame(*WALLS[name])
        rs = [(k, rect_of(k, s, z)) for k, s, z in items]
        for i, (ka, a) in enumerate(rs):
            if a[0] < 0.30 or a[1] > fr.L - 0.30:
                p.append("%s: %s crowds a corner" % (name, ka))
            if a[3] > L.Z_SOFFIT - 0.05:
                p.append("%s: %s reaches the soffit" % (name, ka))
            for kb, b in rs[i + 1:]:
                if overlap(a, b, 0.25):
                    p.append("%s: %s and %s crowd each other" % (name, ka, kb))
        for kind, s, z in items:
            if kind in L.FLOORS:
                p += DF.problems(L.FLOORS[kind], "%s door" % kind, rect_of(kind, s, z),
                                 L.OPENINGS[kind][2])

    def spans(name):
        return [(k,) + rect_of(k, s, z)[:2] for k, s, z in ITEMS[name]]
    fr = InwardFrame(*WALLS["rear"])
    kitchen = spans("rear") + [("bin", fr.s_at(x) - L.BIN_W / 2.0, fr.s_at(x) + L.BIN_W / 2.0)
                               for x in BINS]
    for pipe, name in zip(PIPES, ("front", "east", "rear", "rear")):
        p += DP.problems(pipe, "a pipe on the %s wall" % name,
                         kitchen if name == "rear" else spans(name))
    p += RS.problems(LADDER, "the wall ladder", kitchen)
    for x, y in COWLS + (HOUSE,):
        if EX - abs(x) < EY - abs(y) + 0.45 or y < 0.6:
            p.append("the plant at %.1f, %.1f is not on the rear slope" % (x, y))
    if HOUSE_Z[0] < L.Z_SOFFIT or HOUSE_Z[0] > slope_z(HOUSE[0], HOUSE[1] + 0.5) - 0.05:
        p.append("the housing's foot is not inside the roof")
    x, r = MENU_AT[0], L.MENU_W / 2.0
    if x + r > TX - 0.05 or x - r < ENTRANCE_X + L.OPENINGS["entrance"][0] / 2.0 + 0.05:
        p.append("the menu case is not on the pier beside the door")
    return p


def build_all():
    return BUILD.build_all(check_layout, build_lod)


# ====================================================================== facts
def facts():
    """The sidecar's per-asset half, in the build frame. The footprint is the
    wall ring, so the covered terrace is out of it; its floor area too."""
    area = abs(sum(a[0] * b[1] - b[0] * a[1]
                   for a, b in zip(RING, RING[1:] + RING[:1]))) / 2.0

    def door(name, kind, wall, item, leaf, main=False, ds=0.0):
        s, z = next((s, z) for k, s, z in ITEMS[wall] if k == item)
        return model_facts.wall_door(name, kind, *WALLS[wall], s + ds, z, *leaf, main=main)
    return {
        "hero": False, "dwellings": 0, "footprint": RING, "storeys": [(0.0, area)],
        "doors": [
            door("main", "entrance", "front", "entrance", (L.LEAF_W, L.LEAF_H), True,
                 DOOR_X - ENTRANCE_X),
            door("terrace", "entrance", "terrace_side", "terrace", L.TERRACE_LEAF),
            door("kitchen", "service", "rear", "service", L.SERVICE_LEAF)],
    }


def render_views(out_dir, level=0, res=(1600, 1000)):
    """The working views CLAUDE.md asks for before export, and more at eye
    level; not committed."""
    return SB.render_views(BUILD, out_dir, level, res, figures=((0.0, -9.0), (2.4, 8.6)), views=(
        SB.AERIAL, SB.AERIAL_REAR,
        SB.look("street", (9.0, -22.0, 1.7), (0.5, -4.0, 2.6), 32.0),
        SB.look("street_w", (-14.0, -17.0, 1.7), (-1.0, -3.0, 2.6), 32.0),
        SB.look("terrace", (11.5, -13.0, 1.7), (4.0, -5.0, 1.9), 32.0),
        SB.look("entrance", (-0.6, -13.5, 1.7), (0.8, -7.0, 2.0), 32.0),
        SB.look("yard", (-8.0, 19.0, 1.7), (0.0, 5.0, 2.6), 32.0)))


if __name__ == "__main__":
    BUILD.main(build_all, facts)
