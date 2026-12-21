# SPDX-License-Identifier: GPL-3.0-or-later

"""Deterministic rebuild of omakotitalo_timber_porch, all four LOD tiers.

    python3 facade_atlas.py export                  # the textures, first
    blender --background source.blend --python build.py

A composite Finnish detached house of the early 1990s: two full storeys of
pale horizontal boarding under a low-pitched sheet roof, its gable to the
street. The front door stands in a glazed porch that carries the upper
floor's balcony; beside it two windows and a diagonal-boarded panel make one
framed column up the gable, with a half-round light over them. A shallow bay
opens the living room to the side, and a boarded terrace with the back door
lies along the rear gable.

The build frame is the exported one (Blender x, y = glTF x, -z): the front
faces -Y and the origin is the pivot, the centre of the plan bounds, which
the wall ladder and the bay's roof set in x (+-4.78) and the front steps and
the terrace in y (+-6.70).

Every part is a closed solid (three wall rings, the roof slabs, the balcony,
the terrace, the chimney, steps, pipes and the roof kit), joined by one exact
union; the wall ladder and the handrails are lean solids appended after it.
Numbers shared with the atlas come from facade_atlas.py.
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
import handrails as HR  # noqa: E402
import model_facts  # noqa: E402
import roof_safety as RS  # noqa: E402
import shell_build as SB  # noqa: E402
from asset_build import to_object, union  # noqa: E402
from shell_build import InwardFrame, dedupe, fill_region, overlap, rect_poly  # noqa: E402

asset_build.check_toolchain()
TINT = (1.0, 0.88, 0.72)
BUILD = asset_build.Asset(L.ASSET, HERE, L.VARIANTS, L.DEFAULT_VARIANT, tint=TINT)
Builder = functools.partial(SB.Builder, L.ATLAS)
PPM, TAN, EPS = L.PPM, L.TAN, 1e-6
CB = L.CORNER_W

# =============================================================== massing
X0, X1 = -4.10, 3.70             # the eave walls, 0.2 m west of the pivot
Y_F, Y_R = -3.70, 5.20           # the gables
OV = 0.50                        # eaves and rakes alike
X_RIDGE = (X0 + X1) / 2.0
HALF = (X1 - X0) / 2.0
ROOF_T = L.FASC_H / PPM          # the slab's vertical thickness
INTO = 0.10                      # walls run this far up into the slab over them
Z_APEX = L.Z_EAVE + HALF * TAN   # the ridge's underside
X_END, Y_END = 4.78, 6.70        # the plan bounds, both ways

# the glazed porch round the front door, and the balcony on it
PX0, PX1, PY = -2.55, -2.55 + L.PORCH_W, Y_F - L.PORCH_D
P_TOP = 3.30                     # its walls end inside the balcony's floor
DOOR_X = (PX0 + PX1) / 2.0
BAL = (-2.70, 0.30, -5.55)       # x0, x1 and the front
BAL_Z = 3.20                     # the railing's foot
DECK_Z = (3.22, 3.47)
RAIL_T = 0.06

# the side bay of the living room, under its own short roof
BX, BY0, BY1 = X1 + L.BAY_D, -2.20, -2.20 + L.BAY_W
B_TOP = 2.80                     # its roof's underside at the bay's face
B_OV, B_T = 0.25, 0.18

# the terrace along the rear gable, its steps at the east end
TX0, TX1 = -2.70, 1.90
T_RAIL_Z = 0.05                  # the railing's foot: its top is 0.90 over the deck
T_RAIL_END = 1.79                # clear of the handrail's first post

# the chimney, on the ladder's side of the ridge
CHIM = (-1.75, -1.10, 1.60, 2.55, 7.20, 9.05)
FLUE_WALL, FLUE_DEPTH = 0.13, 1.00

# steps: (distance out, z); 0.15 m risers
FRONT_STEP = [(-0.05, 0.0), (-0.05, 0.45), (1.00, 0.45), (1.00, 0.30), (1.30, 0.30),
              (1.30, 0.15), (1.60, 0.15), (1.60, 0.0)]
REAR_STEP = [(-0.05, 0.0), (-0.05, 0.30), (0.30, 0.30), (0.30, 0.15), (0.60, 0.15), (0.60, 0.0)]
# the last tier's rear steps: one slope to the same outer edge
REAR_RAMP = [REAR_STEP[0], REAR_STEP[1], REAR_STEP[-1]]
FRONT_STEP_A = (DOOR_X - 0.95, DOOR_X + 0.95)
REAR_STEP_A = (5.45, 6.66)
FRONT_RAIL = HR.Flight(*FRONT_STEP_A, PY, -1.0, FRONT_STEP, lean=True)
REAR_RAIL = HR.Flight(*REAR_STEP_A, TX1, 1.0, REAR_STEP, axis="x", top=L.Z_FLOOR, inset=0.03,
                      lean=True)


def under(x):
    """The main roof's underside at *x*."""
    return Z_APEX - abs(x - X_RIDGE) * TAN


# ============================================================ elevations
# Each wall: plan ends (counter-clockwise from above, outward on the right),
# its top edge as (s, z) points, whether each end carries a corner board, a
# gable or not, its openings (kind, s, sill z), *stack*, openings that share
# their edges and leave one hole, and *far*, the atlas's copy of the whole wall
# with the wall end its s = 0 lies at.
F, U = L.Z_FLOOR, L.Z_UPPER
WIN_F, WIN_U = F + 0.90, U + 0.90
LIV_F, LIV_U = F + 0.60, U + 0.60
STREET_X = 1.85                  # the framed column beside the porch
PANEL_Z = LIV_F + 1.50 + 0.10    # on the living-room window's casing
SIDE_Y, BAY_Y = 3.20, (BY0 + BY1) / 2.0
W_Y = (-1.70, 1.30)
BACK_X, REAR_X = 1.05, -1.60
HALF_Z = 6.68


def wall(p0, p1, top, corners=(True, True), gable=False, items=(), stack=(), far=None):
    return dict(p0=p0, p1=p1, top=top, corners=corners, gable=gable, items=list(items),
                stack=list(stack), far=far)


def small_wall(name, p0, p1, top, end=0):
    """A wall of the porch or the bay as facade_atlas.WALLS lays it out,
    mirrored when its corner board is at *p1* (*end* 1)."""
    _w, _h, (c0, c1), items = L.WALLS[name]
    W = math.hypot(p1[0] - p0[0], p1[1] - p0[1])
    if end:
        c0, c1, items = c1, c0, [(k, W - s, z) for k, s, z in items]
    return wall(p0, p1, top, (c0, c1), items=items, far=(name, end))


T_EAVE = L.Z_EAVE + INTO
_gab = [(0, T_EAVE), (HALF, Z_APEX + INTO), (2 * HALF, T_EAVE)]
_ln = Y_R - Y_F
MAIN = {
    "front": wall((X0, Y_F), (X1, Y_F), _gab, gable=True, items=[
        ("door_glazed", DOOR_X - X0, U), ("half", X_RIDGE - X0, HALF_Z)], stack=[
        ("win_living", STREET_X - X0, LIV_F), ("panel", STREET_X - X0, PANEL_Z),
        ("win", STREET_X - X0, WIN_U)]),
    "east": wall((X1, Y_F), (X1, Y_R), [(0, T_EAVE), (_ln, T_EAVE)], items=[
        ("win_b", BAY_Y - Y_F, WIN_U), ("win", SIDE_Y - Y_F, WIN_U),
        ("win", SIDE_Y - Y_F, WIN_F)]),
    "rear": wall((X1, Y_R), (X0, Y_R), _gab, gable=True, items=[
        ("door_glazed", X1 - BACK_X, F), ("win_living", X1 - REAR_X, LIV_F),
        ("win_living", X1 - X_RIDGE, LIV_U), ("half", X1 - X_RIDGE, HALF_Z)]),
    "west": wall((X0, Y_R), (X0, Y_F), [(0, T_EAVE), (_ln, T_EAVE)], items=[
        ("win_b", Y_R - W_Y[0], WIN_F), ("win", Y_R - W_Y[0], WIN_U),
        ("win_b", Y_R - W_Y[1], WIN_U), ("win_small", Y_R - W_Y[1], F + 1.20)]),
}
PB = Y_F + 0.10                  # the small rings' blind backs, inside the house
_pw, _pd = PX1 - PX0, PB - PY
PORCH = {
    "front": small_wall("porch_front", (PX0, PY), (PX1, PY), [(0, P_TOP), (_pw, P_TOP)]),
    "east": small_wall("porch_side", (PX1, PY), (PX1, PB), [(0, P_TOP), (_pd, P_TOP)]),
    "rear": wall((PX1, PB), (PX0, PB), [(0, P_TOP), (_pw, P_TOP)], (False, False)),
    "west": small_wall("porch_side", (PX0, PB), (PX0, PY), [(0, P_TOP), (_pd, P_TOP)], 1),
}
BB = X1 - 0.10
_bw, _bd = BY1 - BY0, BX - BB
_b0, _b1 = B_TOP + 0.08, B_TOP + (BX - BB) * TAN + 0.08
BAY = {
    "east": small_wall("bay_front", (BX, BY0), (BX, BY1), [(0, _b0), (_bw, _b0)]),
    "north": small_wall("bay_side", (BX, BY1), (BB, BY1), [(0, _b0), (_bd, _b1)]),
    "west": wall((BB, BY1), (BB, BY0), [(0, _b1), (_bw, _b1)], (False, False)),
    "south": small_wall("bay_side", (BB, BY0), (BX, BY0), [(0, _b1), (_bd, _b0)], 1),
}

# ========================================================= pipes and kit
EAST_P = ((X1, Y_F), (X1, Y_R))
WEST_P = ((X0, Y_R), (X0, Y_F))
PIPE_Y = (-3.42, 4.92)
PIPES = ([DP.eave_pipe(*EAST_P, y - Y_F, L.Z_EAVE, TAN, OV) for y in PIPE_Y]
         + [DP.eave_pipe(*WEST_P, Y_R - y, L.Z_EAVE, TAN, OV) for y in PIPE_Y])
LADDER_Y = 3.90
EAVE_W = RS.Eave(*WEST_P, L.Z_EAVE, OV, under(X0 - OV) + ROOF_T, TAN)
WALK_OUT = X0 - CHIM[0] + 0.08 + RS.WALK_W           # its downslope edge
# its brackets end under the sloping soffit's lower edge, not only its foot
LADDER = RS.WallLadder(EAVE_W, Y_R - LADDER_Y, lean=True,
                       brackets=[0.60 + 1.70 * k for k in range(4)])
ROOF_KIT = [
    RS.RoofLadder(EAVE_W, Y_R - LADDER_Y, EAVE_W.roof_z(WALK_OUT)),
    RS.Walkway(EAVE_W, Y_R - CHIM[2], Y_R - LADDER_Y + RS.HALF, WALK_OUT),
]

# ============================================================== tiers
# ring: casing on the wall, the opening recessed inside it; cut: one recess
# the size of the casing; flush: a flat face.
ITEM_MODES = ("ring", "cut", "cut", "flush")
ARC = (8, 6, 6, 3)               # sides of the half-round light
KIT_MODES = RS.MODES
# four sides to the last: three make the pipe wider, and red on pale it shows
PIPE_MODES = DP.MODES[:3] + ((4, False),)
# a tier longer than the default: their loss showed at LOD2's 54 m switch
HANDRAIL_MODES = (True, True, True, False)
FAR = 3      # from here: the rear steps as one slope, soffits one colour, the porch's and
             # the bay's walls one face each, and the pipes lean


# ================================================================== UVs
def patch(name):
    return SB.uv_patch(L.PATCHES[name])


def uv_wall(fr, off):
    return lambda co: ((fr.s_of(co) + off) * PPM, L.WALL_Y0 + co.z * PPM)


def uv_gable(fr, off):
    return lambda co: ((fr.s_of(co) + off) * PPM, L.GAB_Y0 + (co.z - L.Z_EAVE) * L.GAB_PPM)


def uv_corner(fr, s_out, sgn):
    """A corner board: its length along U, V in from the building's corner."""
    return lambda co: (L.TRIM_U0 + co.z * PPM, L.TRIM_Y0 + (fr.s_of(co) - s_out) * sgn * PPM)


def region_of(kind):
    if kind == "panel":
        return L.PANEL
    if kind == "half":
        return L.HALF_LIGHT
    return L.ITEM_ORIGIN[kind] + (0, 0)


# ================================================================ walls
def item_rects(kind, s, z):
    if kind == "panel":
        r = (s - L.PANEL_W / 2, s + L.PANEL_W / 2, z, z + L.PANEL_H)
        return r, r
    if kind == "half":
        r, c = L.HALF_R, L.HALF_CASE
        return (s - r - c, s + r + c, z - c, z + r + c), (s - r, s + r, z, z + r)
    return SB.item_rects(L.OPENINGS[kind], s, z)


def arc(s, z, r, n):
    return [(s + r * math.cos(math.pi * k / n), z + r * math.sin(math.pi * k / n))
            for k in range(n + 1)]


def build_half(B, fr, s, z, mode, n, fn):
    r, c = L.HALF_R, L.HALF_CASE
    outer = [(s - r - c, z - c), (s + r + c, z - c)] + arc(s, z, r + c, n)
    rev = patch("reveal")
    if mode == "flush":
        B.face([fr.P(*p) for p in outer], fn)
        return outer
    if mode == "cut":
        SB.recess(B, fr, outer, 0.0, L.REVEAL_DEFAULT, fn, [patch("sill")] + [rev] * (n + 2))
        return outer
    oa, ia = outer[2:], arc(s, z, r, n)
    for k in range(n):
        B.face([fr.P(*oa[k]), fr.P(*oa[k + 1]), fr.P(*ia[k + 1]), fr.P(*ia[k])], fn)
    B.face([fr.P(*outer[0]), fr.P(*outer[1]), fr.P(*ia[0]), fr.P(*ia[-1])], fn)
    B.face([fr.P(*outer[1]), fr.P(*oa[0]), fr.P(*ia[0])], fn)
    B.face([fr.P(*oa[-1]), fr.P(*outer[0]), fr.P(*ia[-1])], fn)
    SB.recess(B, fr, ia, 0.0, L.REVEAL_DEFAULT, fn, [rev] * n + [patch("sill")])
    return outer


def build_item(B, fr, kind, s, z, mode, n):
    """An opening's faces; returns the outline its wall region gives up."""
    (ol, orr, ob, ot), (il, ir, ib, it) = item_rects(kind, s, z)
    fn = SB.uv_region(fr, region_of(kind), ol, ob, PPM)
    if kind == "half":
        return build_half(B, fr, s, z, mode, n, fn)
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


def build_stack(B, fr, stack, mode, n):
    """Openings standing on each other, bottom to top, the panel among them:
    each meets the next along a shared edge and the wall gives up one hole."""
    rects = [item_rects(*it)[0] for it in stack]
    for (kind, s, z), r, over in zip(stack, rects, rects[1:] + [None]):
        if kind == "panel":
            fn = SB.uv_region(fr, L.PANEL, r[0], r[2], PPM)
            B.face([fr.P(*p) for p in dedupe(
                [(r[0], r[2]), (r[1], r[2]), (r[1], r[3]), (over[1], r[3]), (over[0], r[3]),
                 (r[0], r[3])])], fn)
        else:
            build_item(B, fr, kind, s, z, mode, n)
    right = [p for r in rects for p in ((r[1], r[2]), (r[1], r[3]))]
    left = [p for r in reversed(rects) for p in ((r[0], r[3]), (r[0], r[2]))]
    return dedupe(right + left)


def top_at(prof, s):
    for (sa, za), (sb, zb) in zip(prof, prof[1:]):
        if s <= sb + EPS:
            return za + (zb - za) * (s - sa) / (sb - sa)
    return prof[-1][1]


def build_wall(B, w, levels, mode, n, off):
    """One wall: the boarding with the plinth painted under it, a corner board
    at each free end, and a gable's own boarding over the eave line. *levels*
    are the heights every corner of the ring carries, so two walls meet on
    the same vertices. On the flush tier a wall with a *far* copy is one face."""
    fr = InwardFrame(w["p0"], w["p1"])
    prof, W = w["top"], fr.L
    if w["far"] and mode == "flush":
        name, end = w["far"]
        x, y, _w, _h = L.FAR[name]
        B.face([fr.P(0.0, 0.0), fr.P(W, 0.0)] + [fr.P(*p) for p in prof[::-1]],
               lambda co: (x + (W - fr.s_of(co) if end else fr.s_of(co)) * L.FAR_PPM,
                           y + co.z * L.FAR_PPM))
        return
    c0 = CB if w["corners"][0] else 0.0
    c1 = W - CB if w["corners"][1] else W
    flat = [(0.0, L.Z_EAVE), (W, L.Z_EAVE)] if w["gable"] else prof
    holes = [(w["gable"] and it[2] > L.Z_EAVE, build_item(B, fr, *it, mode, n))
             for it in w["items"]]
    if w["stack"]:
        holes.append((False, build_stack(B, fr, w["stack"], mode, n)))

    def side(s):                    # an end's own points between ground and top
        return [(s, z) for z in levels if z < top_at(flat, s) - EPS]
    out = [(c0, 0.0), (c1, 0.0)] + (side(W) if c1 == W else [])
    out += [(c1, top_at(flat, c1)), (c0, top_at(flat, c0))]
    out += side(0.0)[::-1] if c0 == 0.0 else []
    fill_region(B, fr, dedupe(out), [p for up, p in holes if not up], uv_wall(fr, off))
    if c0 > 0.0:
        fill_region(B, fr, [(0.0, 0.0), (c0, 0.0), (c0, top_at(flat, c0)), (0.0, flat[0][1])]
                    + side(0.0)[::-1], [], uv_corner(fr, 0.0, 1.0))
    if c1 < W:
        fill_region(B, fr, [(c1, 0.0), (W, 0.0)] + side(W) + [(W, flat[-1][1]),
                    (c1, top_at(flat, c1))], [], uv_corner(fr, W, -1.0))
    if w["gable"]:
        fill_region(B, fr, dedupe([(0.0, L.Z_EAVE), (c0, L.Z_EAVE), (c1, L.Z_EAVE),
                                   (W, L.Z_EAVE)] + prof[::-1]),
                    [p for up, p in holes if up], uv_gable(fr, off))


def ring(walls, mode, n, off, lid=None):
    """A wall ring closed by a floor and a lid buried in its roof, split
    along *lid*, a gable's ridge."""
    B = Builder()
    levels = [L.Z_EAVE] if any(w["gable"] for w in walls.values()) else []
    for i, w in enumerate(walls.values()):
        build_wall(B, w, levels, mode, n, off + 3.5 * i)
    SB.close_solid(B, patch("blank"), ridges=[lid] if lid else ())
    return B


# ================================================================ roofs
def uv_eave_board(z_bot, t):
    return lambda co: ((co.y + 16.0) * PPM, L.FASC_Y0 + (co.z - z_bot) / t * L.FASC_H)


def uv_verge(across, up, t):
    """The barge board: U along the slope, V over the slab's thickness."""
    return ((16.0 + across * L.SLOPE_F) * PPM, L.VERGE_Y0 + up / t * L.VERGE_H)


def slope_uv(edge, sign):
    """Sheet from an eave at x *edge* up: V counts from the band's foot."""
    def fn(co):
        d = (co.x - edge) * sign * L.SLOPE_F
        return ((co.y + 16.0) * PPM, L.ROOF_Y0 + d * L.ROOF_PPM)
    return fn


def main_roof(plain):
    """The main gable as one slab along Y. Its underside is split at the wall
    faces, so the visible soffits have UVs of their own and the rest goes
    with the union; *plain* gives them all one flat colour."""
    B = Builder()
    xw, xe = X0 - OV, X1 + OV
    ze, zr = under(xw), Z_APEX + ROOF_T
    ys = [Y_F - OV, Y_F, Y_R, Y_R + OV]
    low = [(xw, ze), (X0, L.Z_EAVE), (X_RIDGE, Z_APEX), (X1, L.Z_EAVE), (xe, ze)]
    a, b = ys[0], ys[-1]
    B.face([(xw, b, ze + ROOF_T), (xw, a, ze + ROOF_T), (X_RIDGE, a, zr), (X_RIDGE, b, zr)],
           slope_uv(xw, 1.0))
    B.face([(xe, a, ze + ROOF_T), (xe, b, ze + ROOF_T), (X_RIDGE, b, zr), (X_RIDGE, a, zr)],
           slope_uv(xe, -1.0))
    B.face([(xw, y, ze) for y in reversed(ys)] + [(xw, a, ze + ROOF_T), (xw, b, ze + ROOF_T)],
           uv_eave_board(ze, ROOF_T))
    B.face([(xe, y, ze) for y in ys] + [(xe, b, ze + ROOF_T), (xe, a, ze + ROOF_T)],
           uv_eave_board(ze, ROOF_T))

    def eave_soffit(x_wall, sgn):
        return lambda co: ((co.y + 16.0) * PPM,
                           L.SOF_Y0 + (co.x - x_wall) * sgn / OV * L.SOF_H)

    def rake_soffit(y_wall, sgn):
        return lambda co: ((co.x + 16.0) * PPM,
                           L.SOF_Y0 + (co.y - y_wall) * sgn / OV * L.SOF_H)
    for i, (ya, yb) in enumerate(zip(ys, ys[1:])):
        fns = [eave_soffit(X0, -1.0), None, None, eave_soffit(X1, 1.0)]
        inner = [rake_soffit(Y_F, -1.0), patch("blank"), rake_soffit(Y_R, 1.0)][i]
        for k, ((x0, z0), (x1, z1)) in enumerate(zip(low, low[1:])):
            B.face([(x0, yb, z0), (x1, yb, z1), (x1, ya, z1), (x0, ya, z0)],
                   patch("soffit") if plain else fns[k] or inner)

    def verge(co):
        return uv_verge(abs(co.x - X_RIDGE), co.z - under(co.x), ROOF_T)
    for half in (low[:3] + [(X_RIDGE, zr), (xw, ze + ROOF_T)],
                 low[2:] + [(xe, ze + ROOF_T), (X_RIDGE, zr)]):
        B.face([(x, a, z) for x, z in half], verge)
        B.face([(x, b, z) for x, z in reversed(half)], verge)
    return B


def bay_roof():
    """The bay's short slope of the same sheet, its gutter at the bounds."""
    B = Builder()
    y0, y1 = BY0 - B_OV, BY1 + B_OV
    xa, xb = X1 - 0.05, X_END
    za, zb = (B_TOP + (BX - x) * TAN for x in (xa, xb))
    t = B_T

    def verge(co):
        return uv_verge(xb - co.x, co.z - (B_TOP + (BX - co.x) * TAN), t)
    B.face([(xb, y0, zb + t), (xb, y1, zb + t), (xa, y1, za + t), (xa, y0, za + t)],
           slope_uv(xb, -1.0))
    B.face([(xb, y1, zb), (xb, y0, zb), (xa, y0, za), (xa, y1, za)], patch("soffit"))
    B.face([(xb, y0, zb), (xb, y1, zb), (xb, y1, zb + t), (xb, y0, zb + t)], uv_eave_board(zb, t))
    B.face([(xa, y1, za), (xa, y0, za), (xa, y0, za + t), (xa, y1, za + t)], patch("blank"))
    B.face([(xa, y0, za), (xb, y0, zb), (xb, y0, zb + t), (xa, y0, za + t)], verge)
    B.face([(xb, y1, zb), (xa, y1, za), (xa, y1, za + t), (xb, y1, zb + t)], verge)
    return B


def chimney():
    """The stack, open at the top round a sooted flue; each side centred on
    the atlas's chimney region, anchored at its head."""
    x0, x1, y0, y1, zb, zt = CHIM
    cx, cy, cw, ch = L.CHIMNEY
    w = FLUE_WALL
    B = Builder()
    ringp = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    flue = [(x0 + w, y0 + w), (x1 - w, y0 + w), (x1 - w, y1 - w), (x0 + w, y1 - w)]
    zf = zt - FLUE_DEPTH
    for k in range(4):
        (ax, ay), (bx, by) = ringp[k], ringp[(k + 1) % 4]
        ln = math.hypot(bx - ax, by - ay)

        def side(co, ax=ax, ay=ay, ln=ln):
            return (cx + (cw - ln * PPM) / 2.0 + math.hypot(co.x - ax, co.y - ay) * PPM,
                    cy + ch - (zt - co.z) * PPM)
        B.face([(ax, ay, zb), (bx, by, zb), (bx, by, zt), (ax, ay, zt)], side)
        (fx, fy), (gx, gy) = flue[k], flue[(k + 1) % 4]
        B.face([(ax, ay, zt), (bx, by, zt), (gx, gy, zt), (fx, fy, zt)], patch("cap"))
        B.face([(gx, gy, zf), (fx, fy, zf), (fx, fy, zt), (gx, gy, zt)], patch("flue"))
    B.face([(x, y, zf) for x, y in flue], patch("flue"))
    B.face([(x, y, zb) for x, y in reversed(ringp)], patch("blank"))
    return B


# ============================================= balcony, terrace and steps
def uv_rail(z_foot):
    """The railing on faces across x or y, V from its foot."""
    rx, ry, _w, _h = L.RAIL

    def along_x(co):
        return (rx + (co.x - BAL[0]) * PPM, ry + (co.z - z_foot) * PPM)

    def along_y(co):
        return (rx + (Y_END - abs(co.y)) * PPM, ry + (co.z - z_foot) * PPM)
    return along_x, along_y


def railing(plan, fns, quads, z0, z1):
    """A boarded railing over a plan ring, its coping and underside as the
    convex *quads* on the ring's own corners."""
    B = Builder()
    n = len(plan)
    for k in range(n):
        (ax, ay), (bx, by) = plan[k], plan[(k + 1) % n]
        B.face([(ax, ay, z0), (bx, by, z0), (bx, by, z1), (ax, ay, z1)], fns[k])
    for q in quads:
        B.face([plan[i] + (z1,) for i in q], patch("rail_in"))
        B.face([plan[i] + (z0,) for i in reversed(q)], patch("rail_in"))
    return B


def balcony_rail():
    """One U in plan, its ends buried in the gable."""
    x0, x1, yf = BAL
    t, yb = RAIL_T, Y_F + 0.05
    plan = [(x0, yb), (x0, yf), (x1, yf), (x1, yb), (x1 - t, yb), (x1 - t, yf + t),
            (x0 + t, yf + t), (x0 + t, yb)]
    ax, ay = uv_rail(BAL_Z)
    inside, blank = patch("rail_in"), patch("blank")
    return railing(plan, [ay, ax, ay, blank, inside, inside, inside, blank],
                   [(0, 1, 6, 7), (1, 2, 5, 6), (2, 3, 4, 5)], BAL_Z, BAL_Z + L.RAIL_H)


def terrace_rail(far):
    """An L: the terrace's west end and its outer edge, stopping short of
    the handrail at the steps; on the *far* tier, which has none, run on to
    the steps and down to the ground, so the deck's own edge is covered."""
    x0, x1, y0, y1, t = TX0, TX1 if far else T_RAIL_END, Y_R - 0.05, Y_END, RAIL_T
    plan = [(x0, y0), (x0 + t, y0), (x0 + t, y1 - t), (x1, y1 - t), (x1, y1), (x0, y1)]
    ax, ay = uv_rail(T_RAIL_Z)
    inside = patch("rail_in")
    return railing(plan, [patch("blank"), inside, inside, inside, ax, ay],
                   [(0, 1, 2, 5), (2, 3, 4, 5)], 0.0 if far else T_RAIL_Z, T_RAIL_Z + L.RAIL_H)


def box(x0, x1, y0, y1, z0, z1, side, top, bottom):
    return SB.box(Builder(), x0, x1, y0, y1, z0, z1, patch(side), patch(top), patch(bottom))


def balcony_deck():
    x0, x1, yf = BAL
    h = RAIL_T / 2
    return box(x0 + h, x1 - h, yf + h, Y_F + 0.05, *DECK_Z, "deck", "deck", "soffit")


def terrace():
    return box(TX0 + 0.04, TX1, Y_R - 0.05, Y_END - 0.04, 0.0, L.Z_FLOOR, "skirt", "deck", "blank")


def steps(a, wall_at, outward, profile, axis, tread, stone):
    B = Builder()
    a0, a1 = a

    def W(s, d, z):
        return (s, wall_at + outward * d, z) if axis == "y" else (wall_at + outward * d, s, z)

    def concrete(co):
        return ((co.x + co.y + 16.0) * PPM, L.WALL_Y0 + co.z * PPM * 0.85)
    side = concrete if stone else patch("skirt")
    n = len(profile)
    for k in range(n):
        (d0, z0), (d1, z1) = profile[k], profile[(k + 1) % n]
        fn = patch(tread if z0 > EPS else "blank") if abs(z1 - z0) < EPS else side
        B.face([W(a0, d0, z0), W(a1, d0, z0), W(a1, d1, z1), W(a0, d1, z1)], fn)
    B.face([W(a0, d, z) for d, z in profile], side)
    B.face([W(a1, d, z) for d, z in reversed(profile)], side)
    return B


# ============================================================== assembly
def lean_pipes(level):
    """The last tier's straight pipes as solids that end just under the
    soffit rather than in it, so they cut nothing: 12 triangles each."""
    top = L.Z_EAVE - (DP.OUT + 2 * DP.A) * TAN - DP.BURY - 0.005
    pipes = [DP.Pipe(q.p0, q.p0 + q.t * q.length, q.s, lambda out: top) for q in PIPES]
    out = DP.solids(pipes, *PIPE_MODES[level], L.PIPE_STRIP, L.ATLAS)
    for S, _name in out:
        bmesh.ops.recalc_face_normals(S.bm, faces=S.bm.faces[:])
    return out


def build_lod(level):
    mode, n = ITEM_MODES[level], ARC[level]
    base = to_object(ring(MAIN, mode, n, 16.0, [(X_RIDGE, Y_F, Z_APEX + INTO),
                                                (X_RIDGE, Y_R, Z_APEX + INTO)]), "tmp_body")
    far = level >= FAR
    solids = [
        (ring(PORCH, mode, n, 20.0), "tmp_porch"),
        (ring(BAY, mode, n, 25.0), "tmp_bay"),
        (main_roof(far), "tmp_roof"),
        (bay_roof(), "tmp_bay_roof"),
        (chimney(), "tmp_chimney"),
        (terrace(), "tmp_terrace"),
        (terrace_rail(far), "tmp_terrace_rail"),
        (steps(FRONT_STEP_A, PY, -1.0, FRONT_STEP, "y", "tread", True),
         "tmp_step_f"),
        (steps(REAR_STEP_A, TX1, 1.0, REAR_RAMP if far else REAR_STEP, "x", "deck", False),
         "tmp_step_r"),
        (balcony_rail(), "tmp_rail"),
        (balcony_deck(), "tmp_deck"),
    ]
    paint = RS.Paint(L.ATLAS, strip=L.PIPE_STRIP)
    if not far:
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
    # the ladder sets the plan's extent, so its bare rails stay on the last tier
    lean = lean_pipes(level) if far else []
    RS.append(obj, RS.solids([LADDER], level, paint, extents=True, modes=KIT_MODES)
              + HR.solids([FRONT_RAIL, REAR_RAIL], level, paint, HANDRAIL_MODES) + lean, check=True)
    return obj


# ================================================================ checks
def check_layout():
    p = []
    if abs((HALF + OV) * L.SLOPE_F * L.ROOF_PPM - L.ROOF_H) > 0.6:
        p.append("the main slope is not the atlas's roof band")
    if (Z_APEX + INTO - L.Z_EAVE) * L.GAB_PPM > L.GAB_H:
        p.append("the gable outgrows its boarding band")
    if T_EAVE * PPM > L.WALL_H:
        p.append("the eave walls outgrow the wall band")
    if TX1 - TX0 > L.RAIL_W + EPS or BAL[1] - BAL[0] > L.RAIL_W:
        p.append("a railing is longer than its region")
    if abs(LADDER.standoff + RS.RAIL_D - (X0 + X_END)) > EPS:
        p.append("the wall ladder and the bay's roof do not balance about the pivot")
    if abs(PY - FRONT_STEP[-1][0] + Y_END) > EPS:
        p.append("the front steps and the terrace do not balance about the pivot")
    # the openings: clear of corner boards, tops and each other
    for rname, walls, vis in (("main", MAIN, INTO), ("porch", PORCH, P_TOP - BAL_Z),
                              ("bay", BAY, 0.08)):
        for name, w in walls.items():
            fr = InwardFrame(w["p0"], w["p1"])
            rects = [(k, item_rects(k, s, z)[0]) for k, s, z in w["items"]]
            stack = [(k, item_rects(k, s, z)[0]) for k, s, z in w["stack"]]
            for (ka, ra), (kb, rb) in zip(stack, stack[1:]):
                if abs(ra[3] - rb[2]) > EPS:
                    p.append("%s %s: %s does not stand on %s" % (rname, name, kb, ka))
            rects += stack
            lo = (CB if w["corners"][0] else 0.0) + 0.025
            hi = fr.L - (CB if w["corners"][1] else 0.0) - 0.025
            for k, r in rects:
                if r[0] < lo or r[1] > hi:
                    p.append("%s %s: %s runs into a corner" % (rname, name, k))
                if r[3] > min(top_at(w["top"], r[0]), top_at(w["top"], r[1])) - vis - 0.03:
                    p.append("%s %s: %s is under the roof" % (rname, name, k))
                if w["gable"] and r[2] < L.Z_EAVE + L.BELT < r[3]:
                    p.append("%s %s: %s cuts the belt board" % (rname, name, k))
            for i in range(len(rects)):
                for j in range(i + 1, len(rects)):
                    if rects[i] in stack and rects[j] in stack:
                        continue
                    if overlap(rects[i][1], rects[j][1], 0.035):
                        p.append("%s %s: %s and %s overlap"
                                 % (rname, name, rects[i][0], rects[j][0]))
    # what stands against the walls: the porch's balcony, the bay's roof
    fr = InwardFrame(MAIN["front"]["p0"], MAIN["front"]["p1"])
    street = item_rects(*MAIN["front"]["stack"][0])[0]
    if street[0] < BAL[1] - X0 + 0.10:
        p.append("the balcony crowds the street windows")
    if B_TOP + (BX - X1) * TAN + B_T > WIN_U - 0.10 - 0.15:
        p.append("the bay's roof reaches the window over it")
    if B_TOP - (X_END - BX) * TAN < LIV_F + 1.60 + EPS:
        p.append("the bay's eave hangs over its window's casing")
    # pipes and the wall ladder against openings and the bay
    espans = [(k,) + item_rects(k, s, z)[0][:2] for k, s, z in MAIN["east"]["items"]]
    espans.append(("bay's roof", BY0 - B_OV - Y_F, BY1 + B_OV - Y_F, 0.1))
    wspans = [(k,) + item_rects(k, s, z)[0][:2] for k, s, z in MAIN["west"]["items"]]
    for i, pipe in enumerate(PIPES):
        p += DP.problems(pipe, "pipe %d" % i, espans if i < 2 else wspans)
    p += RS.problems(LADDER, "the wall ladder", wspans + [
        ("pipe", q.s - DP.A, q.s + DP.A) for q in PIPES[2:]])
    p += HR.problems(FRONT_RAIL, "the front handrail", L.OPENINGS["door_front"][0])
    p += HR.problems(REAR_RAIL, "the terrace's handrail")
    if T_RAIL_Z + L.RAIL_H - L.Z_FLOOR - HR.HEIGHT > EPS:
        p.append("the terrace's railing does not meet its handrail's height")
    if CHIM[5] - FLUE_DEPTH < under(CHIM[1]) + ROOF_T + 0.01:
        p.append("the flue's floor is down in the roof")
    if not 2.0 <= L.OPENINGS["door_front"][1] <= 2.4:
        p.append("the front door leaf is outside 2.0-2.4 m")
    return p


def build_all():
    return BUILD.build_all(check_layout, build_lod)


# ================================================================= facts
def facts():
    """The sidecar's per-asset half, in the build frame. The footprint is the
    outer wall at ground level, porch and bay included, as they are in the
    ground storey's area; the terrace is outside it."""
    m, v = MAIN, PORCH["front"]
    house = (X1 - X0) * (Y_R - Y_F)

    def door(name, kind, w, s, z, spec, **kw):
        return model_facts.wall_door(name, kind, w["p0"], w["p1"], s, z,
                                     *L.OPENINGS[spec][:2], **kw)
    return {
        "hero": False,
        "dwellings": 1,
        "footprint": [(X0, Y_F), (PX0, Y_F), (PX0, PY), (PX1, PY), (PX1, Y_F), (X1, Y_F),
                      (X1, BY0), (BX, BY0), (BX, BY1), (X1, BY1), (X1, Y_R), (X0, Y_R)],
        "storeys": [(L.Z_FLOOR, house + _pw * L.PORCH_D + _bw * (BX - X1)), (L.Z_UPPER, house)],
        "doors": [
            door("front", "entrance", v, _pw / 2, L.Z_FLOOR, "door_front", main=True),
            door("back", "service", m["rear"], X1 - BACK_X, L.Z_FLOOR, "door_glazed"),
            door("balcony", "balcony", m["front"], DOOR_X - X0, L.Z_UPPER, "door_glazed"),
        ],
    }


# ============================================================== previews
def render_views(out_dir, level=0, res=(1400, 1000)):
    """Working views only, into review/: six standard ones, the rear aerial,
    and three from eye level."""
    return SB.render_views(BUILD, out_dir, level, res, views=(
        SB.AERIAL, SB.AERIAL_REAR, SB.look("street", (6.5, -17.0, 1.7), (0.2, 0.0, 3.9), 32.0),
        SB.look("street_w", (-9.0, -14.0, 1.7), (-0.4, 0.0, 3.9), 32.0),
        SB.look("yard", (8.0, 15.0, 1.7), (0.2, 0.0, 3.6), 32.0)),
        figures=((0.4, -7.0),))


if __name__ == "__main__":
    BUILD.main(build_all, facts)
