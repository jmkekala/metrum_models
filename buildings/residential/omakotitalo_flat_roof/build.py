# SPDX-License-Identifier: GPL-3.0-or-later

"""Deterministic rebuild of omakotitalo_flat_roof, all four LOD tiers.

    python3 facade_atlas.py export                  # the textures, first
    blender --background source.blend --python build.py

A composite Finnish detached house of 1974: a two-storey brick block under a
flat felt roof with a deep dark edge, a one-storey brick volume in front of
its west end, and one low roof over that volume and the entrance beside it,
carried at its free corner by a brick fin. Windows are wide single panes, set
with dark boarded panels into one shallow recess: ribbons along the front, a
strip from plinth to roof edge in each side wall. Behind, a balcony between a
two-storey brick blade and a post roofs a paved terrace with the back door.

The build frame is the exported one (Blender x, y = glTF x, -z): the front
faces -Y and the origin is the pivot, the centre of the plan bounds, which
the main roof's edge sets in x (+-5.05), the low roof's edge in front and the
terrace's step behind in y (+-6.15).

The masonry, roofs, steps and deck are closed solids joined by one exact
union; the balcony's boards and posts and the wall ladder stand clear of
everything and are appended as closed solids of their own. Numbers shared
with the atlas come from facade_atlas.py.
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
import model_facts  # noqa: E402
import roof_safety as RS  # noqa: E402
import shell_build as SB  # noqa: E402
from asset_build import to_object, union  # noqa: E402
from shell_build import InwardFrame, fill_region, overlap, rect_poly  # noqa: E402

asset_build.check_toolchain()
TINT = (1.0, 0.88, 0.72)
BUILD = asset_build.Asset(L.ASSET, HERE, L.VARIANTS, L.DEFAULT_VARIANT, tint=TINT)
Builder = functools.partial(SB.Builder, L.ATLAS)
PPM, EPS = L.PPM, 1e-6
Z_FLOOR, Z_UPPER, Z_LOW, Z_TOP = L.Z_FLOOR, L.Z_UPPER, L.Z_LOW, L.Z_TOP

# =============================================================== massing
X0, X1, Y_F, Y_R = -4.70, 4.70, -3.90, 3.90      # the block's walls
OV = 0.35                        # both roofs past their walls
INTO = 0.10                      # walls run this far up into the slab over them
RIM_W, RIM_D = 0.24, 0.12        # the roof edge's sheet capping, over the felt
VX0, VX1, VY = X0, -2.60, -5.80  # the front volume, flush with the west wall
LOW = (VX0 - OV, -0.10, VY - OV, Y_F)            # the low roof, canopy included
FIN = (-0.60, -0.35, VY, -5.15)  # the brick fin under the canopy's free corner

# the entrance: landing and one step wrapped round it, two 0.156 m risers
LANDING = (VX1 - 0.05, -1.15, -5.45, Y_F + 0.05)
FRONT_STEP = (VX1 - 0.05, -0.80, -5.75, Y_F + 0.05)

# behind: terrace, its step, the balcony, the blade that carries its east end
TERRACE = (-0.30, 4.60, Y_R - 0.05, 5.75)
REAR_STEP = (0.60, 3.60, 5.70, 6.15)
BLADE_X, BLADE_Y = 4.45, 5.60
DECK = (0.20, BLADE_X + 0.10, Y_R - 0.05, 5.50)
DECK_Z = (3.10, 3.34)
POST = (0.24, 0.38, 5.30, 5.44)
RAIL_Z = 3.42                    # the lowest board's foot
RAIL_T = 0.035
RAIL_TOP = RAIL_Z + (L.BOARDS - 1) * L.BOARD_P + L.BOARD_H       # 4.36
GAP = 0.002                      # appended parts stop this short of the rest

CHIM = (0.90, 0.90 + L.CHIM_W, -0.55, 0.15, 6.40, 7.75)
FLUE_WALL, FLUE_DEPTH = 0.16, 1.05
VENTS = ((-2.10, 1.30, 0.26, 0.55), (-3.10, -1.00, 0.20, 0.40))      # x, y, side, height
FELT_Z = Z_TOP + L.FASCIA_T - RIM_D
DEPTH = 0.14                     # every recess


# ============================================================ elevations
# An opening is one recess holding a grid of units: (kind, a0, a1, z0, z1)
# with a the plan coordinate along the wall. "panel" is timber boarding.
def win(kind, a, z):
    w, h = L.UNITS[kind]
    return (kind, a - w / 2.0, a + w / 2.0, z, z + h)


def panel(a0, a1, z0, z1):
    return ("panel", a0, a1, z0, z1)


def strip(a, lower, upper):
    """A 2.4 m strip from the plinth to the roof edge: a window a storey,
    boarding under, between and over them."""
    h = 1.20
    return [panel(a - h, a + h, Z_FLOOR, Z_FLOOR + L.SILL), win(lower, a, Z_FLOOR + L.SILL),
            panel(a - h, a + h, Z_FLOOR + L.HEAD, Z_UPPER + L.SILL),
            win(upper, a, Z_UPPER + L.SILL),
            panel(a - h, a + h, Z_UPPER + L.HEAD, Z_TOP + INTO / 2.0)]


def door_and_window(z, kind):
    """The garden side of a storey: a glazed door beside a wide window with
    boarding under it."""
    return [("door_glazed", 0.65, 1.70, z, z + L.HEAD), win(kind, 2.90, z + L.SILL),
            panel(1.70, 4.10, z, z + L.SILL)]


DOOR_Y, BACK_X = -4.72, 1.175
UP, DN = Z_UPPER + L.SILL, Z_FLOOR + L.SILL
SMALL_H = L.UNITS["win_small"][1]
SMALL_DN, SMALL_UP = Z_FLOOR + L.HEAD - SMALL_H, Z_UPPER + L.HEAD - SMALL_H
LADDER_X = -4.05


def wall(p0, p1, *openings):
    return dict(p0=p0, p1=p1, openings=list(openings))


MAIN = {
    "front": wall((X0, Y_F), (X1, Y_F),
                  [win("win_a", -0.80, UP), panel(0.40, 1.70, UP, UP + L.WIN_H),
                   win("win_b", 2.90, UP)],
                  [panel(0.40, 1.70, DN, DN + L.WIN_H), win("win_c", 2.90, DN)],
                  [panel(-2.45, -0.35, Z_FLOOR, Z_LOW)]),
    "east": wall((X1, Y_F), (X1, Y_R), strip(-0.90, "win_b", "win_a")),
    "rear": wall((X1, Y_R), (X0, Y_R), door_and_window(Z_FLOOR, "win_a"),
                 door_and_window(Z_UPPER, "win_c"), [win("win_b", -1.90, UP)],
                 [win("win_small", -1.90, SMALL_DN)]),
    "west": wall((X0, Y_R), (X0, Y_F), strip(-1.60, "win_a", "win_c"),
                 [win("win_small", 2.20, SMALL_UP)]),
}
# the front volume's ring steps in where it enters the block, so its flush
# west wall abuts the block's instead of overlapping it
VB = Y_F + 0.10
FRONT = {
    "front": wall((VX0, VY), (VX1, VY), [win("win_small", (VX0 + VX1) / 2.0, SMALL_DN)]),
    "east": wall((VX1, VY), (VX1, VB), [win("door_front", DOOR_Y, Z_FLOOR)]),
    "rear": wall((VX1, VB), (VX0 + 0.1, VB)),
    "in": wall((VX0 + 0.1, VB), (VX0 + 0.1, Y_F)),
    "abut": wall((VX0 + 0.1, Y_F), (VX0, Y_F)),
    "west": wall((VX0, Y_F), (VX0, VY)),
}

# ============================================================ roof ladder
REAR_P = ((X1, Y_R), (X0, Y_R))
EAVE = RS.Eave(*REAR_P, Z_TOP, OV, Z_TOP + L.FASCIA_T, 0.0)
LADDER = RS.WallLadder(EAVE, X1 - LADDER_X, lean=True)

# ============================================================== tiers
FLUSH_FROM = 3                   # openings lose their recess
BOARDS_TO = 2                    # the balcony's separate boards; then one panel
POSTS_TO = 1                     # and the railing's posts


# ================================================================== UVs
def patch(name):
    return SB.uv_patch(L.PATCHES[name])


def uv_wall(fr):
    """Brick by world position, so flush walls of two solids share a bond; a
    reveal's depth counts on along U, so it shows brick returns."""
    a, b = fr.t.x, fr.t.y

    def fn(co):
        return ((co.x * a + co.y * b + 16.0 - fr.out_of(co)) * PPM, L.WALL_Y0 + co.z * PPM)
    return fn


def uv_panel(fr, z):
    a, b = fr.t.x, fr.t.y
    return lambda co: ((co.x * a + co.y * b + 16.0) * PPM, L.TIM_Y0 + (co.z - z) * L.TIM_PPM)


def uv_boards(y0):
    """Boards running out from the wall: soffits and decks."""
    return lambda co: ((co.x + 16.0) * PPM, L.TIM_Y0 + abs(co.y - y0) * L.TIM_PPM)


def uv_pave(y0, sgn):
    return lambda co: ((co.x + 16.0) * PPM, L.PAVE_Y0 + (co.y - y0) * sgn * L.PAVE_PPM)


# ================================================================ walls
def spans(fr, opening):
    """An opening's units as (kind, s0, s1, z0, z1) on its wall's frame."""
    out = []
    for kind, a0, a1, z0, z1 in opening:
        s = sorted((fr.s_at(a0), fr.s_at(a1)))
        out.append((kind, s[0], s[1], z0, z1))
    return out


def extent(units):
    return (min(u[1] for u in units), max(u[2] for u in units),
            min(u[3] for u in units), max(u[4] for u in units))


def with_points(poly, pts):
    """*poly*, axis-aligned, with every one of *pts* on its edges as a corner."""
    out = []
    for (s0, z0), (s1, z1) in SB.edges(poly):
        lo, hi = (min(s0, s1), min(z0, z1)), (max(s0, s1), max(z0, z1))
        on = {(s0, z0)}
        for s, z in pts:
            level = abs(z0 - z1) < EPS and abs(z - z0) < EPS and lo[0] + EPS < s < hi[0] - EPS
            plumb = abs(s0 - s1) < EPS and abs(s - s0) < EPS and lo[1] + EPS < z < hi[1] - EPS
            if level or plumb:
                on.add((s, z))
        out += sorted(on, key=lambda p: abs(p[0] - s0) + abs(p[1] - z0))
    return out


def build_opening(B, fr, units, flush):
    """One recess: brick returns at its sides, a sheet sill, and its units
    side by side on the closing plane. Returns the hole it takes."""
    corners = [p for _k, a, b, c, d in units for p in rect_poly((a, b, c, d))]
    outline = with_points(rect_poly(extent(units)), corners)
    d = 0.0 if flush else DEPTH
    if not flush:
        brick, cheeks = uv_wall(fr), []
        door = any(u[0].startswith("door") for u in units)
        for (s0, z0), (s1, z1) in SB.edges(outline):
            if abs(z0 - z1) > EPS:
                cheeks.append(brick)
            else:
                cheeks.append(patch(("tread" if door else "sill") if s1 > s0 else "head"))
        SB.recess(B, fr, outline, 0.0, d, None, cheeks)
    for kind, a, b, z0, z1 in units:
        fn = (uv_panel(fr, z0) if kind == "panel"
              else SB.uv_region(fr, L.ITEM_ORIGIN[kind] + (0, 0), a, z0, PPM))
        B.face([fr.P(s, z, d) for s, z in with_points(rect_poly((a, b, z0, z1)), corners)], fn)
    return outline


def ring(walls, z_top, flush):
    """A wall ring from the ground up into the slab over it, floor and lid."""
    B = Builder()
    for w in walls.values():
        fr = InwardFrame(w["p0"], w["p1"])
        holes = [build_opening(B, fr, spans(fr, o), flush) for o in w["openings"]]
        fill_region(B, fr, rect_poly((0.0, fr.L, 0.0, z_top)), holes, uv_wall(fr), quad=True)
    SB.close_solid(B, patch("blank"))
    return B


def masonry(plan, z1, top="cap"):
    """A plain prism of brick on the ground."""
    sides = [uv_wall(InwardFrame(p, q)) for p, q in SB.edges(plan)]
    return SB.prism(Builder(), plan, 0.0, z1, sides, patch(top), patch("blank"))


def fin():
    x0, x1, y0, y1 = FIN
    return masonry([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], Z_LOW + INTO)


def blade():
    a = X1 - 0.10
    return masonry([(BLADE_X, Y_R - 0.1), (a, Y_R - 0.1), (a, Y_R), (X1, Y_R), (X1, BLADE_Y),
                    (BLADE_X, BLADE_Y)], RAIL_TOP + 0.04)


# ================================================================ roofs
def slab(rect, z, wall_rect=None):
    """A flat roof as one closed solid: boarded fascia, a sheet-capped rim,
    the felt RIM_D below it. Over *wall_rect* the underside has soffits
    mitred round the walls; without it, boards run out from the back."""
    x0, x1, y0, y1 = rect
    B = Builder()
    zt = z + L.FASCIA_T
    zf = zt - RIM_D
    o = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    i = [(x0 + RIM_W, y0 + RIM_W), (x1 - RIM_W, y0 + RIM_W),
         (x1 - RIM_W, y1 - RIM_W), (x0 + RIM_W, y1 - RIM_W)]
    ym = (y0 + y1) / 2.0
    for k in range(4):
        a, b = o[k], o[(k + 1) % 4]
        fr = InwardFrame(a, b)
        tx, ty = fr.t.x, fr.t.y

        def edge(co, tx=tx, ty=ty):
            return ((co.x * tx + co.y * ty + 16.0) * PPM, L.FASC_Y0 + (co.z - z) * PPM)
        B.face([a + (z,), b + (z,), b + (zt,), a + (zt,)], edge)
        c, d = i[k], i[(k + 1) % 4]
        B.face([a + (zt,), b + (zt,), d + (zt,), c + (zt,)], patch("cap"))
        mid = [((c[0], ym, zf))] if wall_rect and k % 2 else []
        B.face([d + (zf,)] + mid + [c + (zf,), c + (zt,), d + (zt,)], patch("cap"))

    # the roof's edge at the band's head, so a coarse mip mixes the capping's
    # colour in beside the capping, not along the middle of the roof
    def felt(edge_y):
        return lambda co: ((co.x + 16.0) * PPM,
                           L.ROOF_Y0 + L.ROOF_H - abs(co.y - edge_y) * L.ROOF_PPM)
    if wall_rect is None:
        B.face([p + (zf,) for p in i], felt(i[0][1]))
        B.face([p + (z,) for p in reversed(o)], uv_boards(y1))
        return B
    ml, mr = (i[0][0], ym), (i[1][0], ym)
    B.face([p + (zf,) for p in (i[0], i[1], mr, ml)], felt(i[0][1]))
    B.face([p + (zf,) for p in (ml, mr, i[2], i[3])], felt(i[2][1]))
    wx0, wx1, wy0, wy1 = wall_rect
    w = [(wx0, wy0), (wx1, wy0), (wx1, wy1), (wx0, wy1)]
    for k in range(4):
        fr = InwardFrame(w[k], w[(k + 1) % 4])

        def eave(co, fr=fr):
            return ((fr.s_of(co) + 16.0) * PPM, L.SOF_Y0 + fr.out_of(co) / OV * L.SOF_H)
        B.face([o[(k + 1) % 4] + (z,), o[k] + (z,), w[k] + (z,), w[(k + 1) % 4] + (z,)], eave)
    B.face([p + (z,) for p in reversed(w)], patch("blank"))
    return B


def chimney():
    """The stack, open at the top round a sooted flue; each side centred on
    the atlas's chimney region, anchored at its head."""
    x0, x1, y0, y1, zb, zt = CHIM
    cx, cy, cw, ch = L.CHIMNEY
    xm, ym = (x0 + x1) / 2.0, (y0 + y1) / 2.0

    def side(co):                    # the street and garden sides
        return (cx + cw / 2.0 + (co.x - xm) * PPM, cy + ch - (zt - co.z) * PPM)

    def side_y(co):                  # the two ends, set once the stack is made
        return (cx + cw / 2.0 + (co.y - ym) * PPM, cy + ch - (zt - co.z) * PPM)
    B = Builder()
    asset_build.open_stack(B, x0, x1, y0, y1, zb, zt, FLUE_WALL, FLUE_DEPTH, side,
                           patch("cap"), patch("flue"), patch("blank"))
    for f in B.bm.faces:
        xs = [v.co.x for v in f.verts]
        zs = [v.co.z for v in f.verts]
        if max(xs) - min(xs) < EPS and min(zs) < zb + EPS:
            B.set_uv(f, side_y)
    return B


# ================================================= steps, terrace, balcony
def box(r, z0, z1, side, top, bottom="blank"):
    def fn(u):
        return patch(u) if isinstance(u, str) else u
    return SB.box(Builder(), *r, z0, z1, fn(side), fn(top), fn(bottom))


def paved(r, z1, y0, sgn):
    """A concrete step or landing: cast sides, slabs on top from the wall."""
    x0, x1, ya, yb = r
    plan = [(x0, ya), (x1, ya), (x1, yb), (x0, yb)]
    sides = [uv_wall(InwardFrame(p, q)) for p, q in SB.edges(plan)]
    return SB.prism(Builder(), plan, 0.0, z1, sides, uv_pave(y0, sgn), patch("blank"))


def deck():
    def side(co):
        return ((co.x + co.y + 16.0) * PPM, L.FASC_Y0 + (co.z - DECK_Z[0]) * PPM)
    return box(DECK, *DECK_Z, side, uv_boards(DECK[2]), uv_boards(DECK[2]))


def post():
    return box(POST, Z_FLOOR - 0.05, DECK_Z[0] + 0.05, "bark", "bark", "bark")


def rail_board(z0, z1, v_mid):
    """One board, or the whole panel, round the balcony's front and west
    side as an L in plan, clear of the wall and the blade."""
    B = Builder()
    xa, xb, y0, y1 = DECK[0], BLADE_X - GAP, Y_R + GAP, DECK[3]
    t = RAIL_T
    plan = [(xa, y0), (xa + t, y0), (xa + t, y1 - t), (xb, y1 - t), (xb, y1), (xa, y1)]

    def along(co):
        return ((co.x + co.y + 16.0) * PPM, L.RAIL_Y0 + (co.z - RAIL_Z) * PPM)

    def flat(co):
        return ((co.x + co.y + 16.0) * PPM, v_mid)
    n = len(plan)
    for k in range(n):
        (ax, ay), (bx, by) = plan[k], plan[(k + 1) % n]
        B.face([(ax, ay, z0), (bx, by, z0), (bx, by, z1), (ax, ay, z1)], along)
    for q in ((0, 1, 2, 5), (2, 3, 4, 5)):
        B.face([plan[i] + (z1,) for i in q], flat)
        B.face([plan[i] + (z0,) for i in reversed(q)], flat)
    return B


def railing(level):
    """The balcony's railing as solids of its own, each clear of the rest."""
    if level > BOARDS_TO:
        return [rail_board(RAIL_Z, RAIL_TOP, L.RAIL_Y0 + 6.0)]
    out = []
    for k in range(L.BOARDS):
        z = RAIL_Z + k * L.BOARD_P
        out.append(rail_board(z, z + L.BOARD_H, L.RAIL_Y0 + (k * L.BOARD_P + 0.1) * PPM))
    if level <= POSTS_TO:
        zr = (DECK_Z[1] + GAP, RAIL_TOP - 0.02)
        yb = DECK[3] - RAIL_T - GAP
        xi = DECK[0] + RAIL_T + GAP
        for r in [(xi, xi + 0.06, yb - 0.06, yb), (1.62, 1.68, yb - 0.06, yb),
                  (3.00, 3.06, yb - 0.06, yb), (BLADE_X - 0.10, BLADE_X - 0.04, yb - 0.06, yb),
                  (xi, xi + 0.06, 4.35, 4.41)]:
            out.append(box(r, *zr, "vent", "vent", "vent"))
    return out


def vents():
    return [box((x - w / 2, x + w / 2, y - w / 2, y + w / 2), FELT_Z - 0.05, FELT_Z + h,
                "vent", "cap") for x, y, w, h in VENTS]


# ============================================================== assembly
def build_lod(level):
    flush = level >= FLUSH_FROM
    base = to_object(ring(MAIN, Z_TOP + INTO, flush), "tmp_body")
    solids = [
        (ring(FRONT, Z_LOW + INTO, flush), "tmp_front"),
        (slab((X0 - OV, X1 + OV, Y_F - OV, Y_R + OV), Z_TOP, (X0, X1, Y_F, Y_R)), "tmp_roof"),
        (slab(LOW, Z_LOW), "tmp_low_roof"),
        (fin(), "tmp_fin"), (blade(), "tmp_blade"), (chimney(), "tmp_chimney"),
        (paved(LANDING, Z_FLOOR, Y_F, -1.0), "tmp_landing"),
        (paved(FRONT_STEP, Z_FLOOR / 2.0, Y_F, -1.0), "tmp_step_f"),
        (paved(TERRACE, Z_FLOOR, Y_R, 1.0), "tmp_terrace"),
        (paved(REAR_STEP, Z_FLOOR / 2.0, 5.25, 1.0), "tmp_step_r"),
        (deck(), "tmp_deck"), (post(), "tmp_post"),
    ] + [(b, "tmp_vent%d" % i) for i, b in enumerate(vents())]
    obj = union(base, [to_object(B, n) for B, n in solids], snap=asset_build.SNAP)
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
    loose = [(B, "tmp_rail%d" % i) for i, B in enumerate(railing(level))]
    for B, _n in loose:
        bmesh.ops.recalc_face_normals(B.bm, faces=B.bm.faces[:])
    # the last tier keeps the ladder's bare rails: over the roof edge and
    # beside the wall they were missed at its switch
    kit = RS.solids([LADDER], level, RS.Paint(L.ATLAS, strip=L.PIPE_STRIP), extents=True)
    RS.append(obj, loose + kit, check=True)
    return obj


# ================================================================ checks
def check_layout():
    p = []
    if (Z_TOP + INTO) * PPM > L.WALL_H:
        p.append("the walls outgrow the brick band")
    if ((Y_R - Y_F) / 2.0 + OV - RIM_W) * L.ROOF_PPM > L.ROOF_H:
        p.append("half the roof outgrows the felt band")
    if (LOW[3] - LOW[2]) * L.TIM_PPM > L.TIM_H + EPS:
        p.append("the canopy's boards outgrow the timber band")
    if (TERRACE[3] - Y_R) * L.PAVE_PPM > L.PAVE_H:
        p.append("the terrace outgrows the paving band")
    if abs(L.FASC_H / PPM - L.FASCIA_T) > EPS:
        p.append("the fascia band is not the roof edge's height")
    for rname, walls, top in (("main", MAIN, Z_TOP), ("front volume", FRONT, Z_LOW)):
        for name, w in walls.items():
            fr = InwardFrame(w["p0"], w["p1"])
            boxes = []
            for o in w["openings"]:
                units = spans(fr, o)
                e = extent(units)
                boxes.append(e)
                area = sum((b - a) * (d - c) for _k, a, b, c, d in units)
                if abs(area - (e[1] - e[0]) * (e[3] - e[2])) > 1e-6:
                    p.append("%s %s: an opening's units do not fill it" % (rname, name))
                if e[0] < 0.25 or e[1] > fr.L - 0.25:
                    p.append("%s %s: an opening runs into a corner" % (rname, name))
                if e[3] > top + INTO / 2.0 + EPS:
                    p.append("%s %s: an opening leaves the wall" % (rname, name))
                for kind, _a, _b, c, d in units:
                    if kind == "panel" and (d - c) * L.TIM_PPM > L.TIM_H:
                        p.append("%s %s: a panel outgrows the timber band" % (rname, name))
            for i in range(len(boxes)):
                for j in range(i + 1, len(boxes)):
                    if overlap(boxes[i], boxes[j], 0.12):
                        p.append("%s %s: two openings crowd each other" % (rname, name))
    rear = InwardFrame(*REAR_P)
    p += RS.problems(LADDER, "the wall ladder", [
        ("opening",) + extent(spans(rear, o))[:2] for o in MAIN["rear"]["openings"]])
    if CHIM[5] - FLUE_DEPTH < FELT_Z + 0.01:
        p.append("the flue's floor is down in the roof")
    if not all(2.0 <= h <= 2.4 for _w, h in L.LEAF.values()):
        p.append("a door leaf is outside 2.0-2.4 m")
    if Z_LOW + L.FASCIA_T > UP - 0.5:
        p.append("the low roof crowds the upper windows")
    return p


def build_all():
    return BUILD.build_all(check_layout, build_lod)


# ================================================================= facts
def facts():
    """The sidecar's per-asset half, in the build frame. The footprint is the
    block and the front volume; the fin, the blade and the terrace are
    outside it."""
    f, r = FRONT["east"], MAIN["rear"]
    block = (X1 - X0) * (Y_R - Y_F)
    return {
        "hero": False,
        "dwellings": 1,
        "footprint": [(VX0, VY), (VX1, VY), (VX1, Y_F), (X1, Y_F), (X1, Y_R), (X0, Y_R)],
        "storeys": [(Z_FLOOR, block + (VX1 - VX0) * (Y_F - VY)), (Z_UPPER, block)],
        "doors": [
            model_facts.wall_door("front", "entrance", f["p0"], f["p1"], DOOR_Y - VY, Z_FLOOR,
                                  *L.LEAF["door_front"], main=True),
            model_facts.wall_door("back", "service", r["p0"], r["p1"], X1 - BACK_X, Z_FLOOR,
                                  *L.LEAF["door_glazed"]),
            model_facts.wall_door("balcony", "balcony", r["p0"], r["p1"], X1 - BACK_X, Z_UPPER,
                                  *L.LEAF["door_glazed"]),
        ],
    }


# ============================================================== previews
def render_views(out_dir, level=0, res=(1400, 1000)):
    """Working views only, into review/: six standard ones, the rear aerial,
    and five from eye level."""
    return SB.render_views(BUILD, out_dir, level, res, views=(
        SB.AERIAL, SB.AERIAL_REAR, SB.look("street", (6.5, -16.0, 1.7), (0.0, 0.0, 3.1), 32.0),
        SB.look("street_w", (-9.5, -13.5, 1.7), (-0.5, 0.0, 3.1), 32.0),
        SB.look("yard", (-7.5, 15.0, 1.7), (0.3, 0.0, 3.1), 32.0),
        SB.look("yard_e", (12.0, 12.0, 1.7), (0.5, 0.5, 3.1), 32.0),
        SB.look("entry", (1.8, -11.5, 1.7), (-1.9, -4.5, 1.9), 40.0)),
        figures=((-1.6, -6.8), (-1.2, 7.2)))


if __name__ == "__main__":
    BUILD.main(build_all, facts)
