# SPDX-License-Identifier: GPL-3.0-or-later

"""Deterministic rebuild of omakotitalo_brick_dormer, all four LOD tiers.

    python3 facade_atlas.py export                  # the textures, first
    blender --background source.blend --python build.py

A composite Finnish detached house of the mid 1980s, one and a half storeys:
red brick to the eaves, dark-stained boarding in the gables, a 40 degree roof
of concrete tiles with its ridge along the street. The front door stands in a
gabled brick vestibule, a boarded dormer looks out over the street beside it,
the east gable carries a small balcony under the oversailing roof, and at the
back the roof runs on down over a glazed sunroom with the back door.

The build frame is the exported one (Blender x, y = glTF x, -z): the front
faces -Y and the origin is the pivot, the centre of the plan bounds, which
the roof's rakes set in x (+-5.30) and the two flights of steps in y
(+-6.60).

Every part is a closed solid (four wall rings, the roof slabs, the balcony,
the chimney, steps, pipes and the roof kit), joined by one exact union.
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
X0, X1 = -4.80, 4.30             # the gables; the east one stands back under
Y_F, Y_R = -4.10, 4.30           # its rake, which roofs the balcony
RAKE = 5.30                      # both rakes: the plan's extent in x
EAVE_OV = 0.50
Y_RIDGE = (Y_F + Y_R) / 2.0
HALF = (Y_R - Y_F) / 2.0
ROOF_T = L.FASC_H / PPM          # the main slab's vertical thickness
SMALL_T = 0.22                   # the vestibule's and the dormer's
INTO = 0.10                      # walls run this far up into the slab over them
Z_APEX = L.Z_EAVE + HALF * TAN   # the ridge's underside
STEP_END = 6.60                  # both flights end here: the extent in y

# the gabled vestibule round the front door
VX0, VX1, VY = -2.60, 0.0, -5.30
V_EAVE = 2.70
V_TIMBER = L.Z_FLOOR + 30 * L.COURSE     # 2.656: its gable's boarding
V_ROOF_Y = -5.65
V_OV = 0.30
DOOR_X = (VX0 + VX1) / 2.0

# the street dormer, set back a course or two from the eave
DX, D_HALF, DY = 1.90, 1.20, -3.85
D_EAVE = 5.65
D_BACK = -0.70
D_OV = 0.30
D_FOOT = 4.47                    # where its front meets the tiles

# the glazed sunroom under the main roof's extended rear slope
SX0, SX1, SY = -1.10, 3.50, 5.80
S_OV = 0.30
EXT_COURSES = 5
Y_EDGE_R = Y_R + EAVE_OV
Y_EXT = Y_EDGE_R + EXT_COURSES * L.TILE_C / L.SLOPE_F     # 6.106

# the balcony on the east gable
BAL_Y = (-1.60, 1.80)            # L.RAIL_W wide
BAL_X = 5.24
BAL_Z = (3.16, 3.16 + L.RAIL_H)  # the railing's foot and top
DECK_Z = (3.22, 3.40)
RAIL_T = 0.06

# the chimney, just behind the ridge
CHIM = (-2.70, -1.75, 0.50, 1.15, 6.60, 8.65)
FLUE_WALL, FLUE_DEPTH = 0.13, 0.84

# the roof window over the stairs
RW_X, RW_Y = 1.75, 2.35          # its centre in plan
RW_PROUD = 0.07

# steps: (distance out from the wall, z); two 0.156 m risers
FRONT_STEP = [(-0.05, 0.0), (-0.05, L.Z_FLOOR), (0.95, L.Z_FLOOR), (0.95, L.Z_FLOOR / 2),
              (STEP_END + VY, L.Z_FLOOR / 2), (STEP_END + VY, 0.0)]
REAR_STEP = [(-0.05, 0.0), (-0.05, L.Z_FLOOR), (0.45, L.Z_FLOOR), (0.45, L.Z_FLOOR / 2),
             (STEP_END - SY, L.Z_FLOOR / 2), (STEP_END - SY, 0.0)]
# the last tier's: one slope to the same outer edge
FRONT_RAMP = [FRONT_STEP[0], FRONT_STEP[1], FRONT_STEP[2], FRONT_STEP[-1]]
REAR_RAMP = [REAR_STEP[0], REAR_STEP[1], REAR_STEP[2], REAR_STEP[-1]]
FRONT_STEP_W, REAR_STEP_W = 1.80, 1.40


def under(y):
    """The main roof's underside at *y*."""
    return Z_APEX - abs(y - Y_RIDGE) * TAN


# ============================================================ elevations
# Each wall: plan ends (counter-clockwise from above, outward on the right),
# its top edge as (s, z) points, its boarding's foot (None: brick all the way
# up; 0: boarding from the plinth) and its openings (kind, s, sill z).
WIN_Z = L.Z_FLOOR + 0.90
UP_Z = L.Z_UPPER + 0.90
HEAD = 2.10
WIDE_X, SMALL_X, REAR_X = 1.90, -3.62, -2.60
SUN_Z = L.Z_FLOOR + HEAD - L.OPENINGS["sun"][1]
BDOOR_Y, BWIN_Y = -0.42, 0.68
BWIN_Z = L.Z_UPPER + HEAD - L.OPENINGS["win_small"][1]
SUN_S = (1.205, 3.815)           # on the sunroom's rear wall, from its east end
BACK_S = 2.51


def wall(p0, p1, top, timber=None, items=()):
    return dict(p0=p0, p1=p1, top=top, timber=timber, items=list(items))


T_EAVE = L.Z_EAVE + INTO
MAIN = {
    "front": wall((X0, Y_F), (X1, Y_F), [(0, T_EAVE), (X1 - X0, T_EAVE)], None, [
        ("win_small", SMALL_X - X0, L.Z_FLOOR + HEAD - 1.10),
        ("win_wide", WIDE_X - X0, WIN_Z)]),
    "east": wall((X1, Y_F), (X1, Y_R), [(0, T_EAVE), (HALF, Z_APEX + INTO), (2 * HALF, T_EAVE)],
                 L.Z_UPPER, [("win", Y_RIDGE - Y_F, WIN_Z),
                             ("door_glazed", BDOOR_Y - Y_F, L.Z_UPPER),
                             ("win_small", BWIN_Y - Y_F, BWIN_Z)]),
    "rear": wall((X1, Y_R), (X0, Y_R), [(0, T_EAVE), (X1 - X0, T_EAVE)], None, [
        ("win", X1 - REAR_X, WIN_Z)]),
    "west": wall((X0, Y_R), (X0, Y_F), [(0, T_EAVE), (HALF, Z_APEX + INTO), (2 * HALF, T_EAVE)],
                 L.Z_UPPER, [("win", Y_R - Y_RIDGE, WIN_Z), ("win", Y_R - Y_RIDGE, UP_Z)]),
}
_vw, _vt = VX1 - VX0, V_EAVE + INTO
_vp = V_EAVE + _vw / 2 * TAN + INTO
VB = Y_F + 0.10                  # the small rings' blind backs, inside the house
VEST = {
    "front": wall((VX0, VY), (VX1, VY), [(0, _vt), (_vw / 2, _vp), (_vw, _vt)], V_TIMBER,
                  [("door_front", _vw / 2, L.Z_FLOOR)]),
    "east": wall((VX1, VY), (VX1, VB), [(0, _vt), (VB - VY, _vt)], None),
    "rear": wall((VX1, VB), (VX0, VB), [(0, _vt), (_vw / 2, _vp), (_vw, _vt)], None),
    "west": wall((VX0, VB), (VX0, VY), [(0, _vt), (VB - VY, _vt)], None),
}
_dt, _dp = D_EAVE + INTO, D_EAVE + D_HALF * TAN + INTO
DORM = {
    "front": wall((DX - D_HALF, DY), (DX + D_HALF, DY),
                  [(0, _dt), (D_HALF, _dp), (2 * D_HALF, _dt)], 0,
                  [("win_dormer", D_HALF, D_FOOT + 0.23)]),
    "east": wall((DX + D_HALF, DY), (DX + D_HALF, D_BACK), [(0, _dt), (D_BACK - DY, _dt)], 0),
    "rear": wall((DX + D_HALF, D_BACK), (DX - D_HALF, D_BACK),
                 [(0, _dt), (D_HALF, _dp), (2 * D_HALF, _dt)], 0),
    "west": wall((DX - D_HALF, D_BACK), (DX - D_HALF, DY), [(0, _dt), (D_BACK - DY, _dt)], 0),
}
SB_Y = Y_R - 0.10
_st, _sb = under(SY) + INTO, under(SB_Y) + INTO
_sd = SY - SB_Y
_sw = SX1 - SX0
_side_s = 0.75                   # the side lights, centred between the walls
SUN = {
    "front": wall((SX0, SB_Y), (SX1, SB_Y), [(0, _sb), (_sw, _sb)], None),
    "east": wall((SX1, SB_Y), (SX1, SY), [(0, _sb), (_sd, _st)], L.Z_FLOOR,
                 [("sun", _sd - _side_s, SUN_Z)]),
    "rear": wall((SX1, SY), (SX0, SY), [(0, _st), (_sw, _st)], L.Z_FLOOR,
                 [("sun", SUN_S[0], SUN_Z), ("door_glazed", BACK_S, L.Z_FLOOR),
                  ("sun", SUN_S[1], SUN_Z)]),
    "west": wall((SX0, SY), (SX0, SB_Y), [(0, _st), (_sd, _sb)], L.Z_FLOOR,
                 [("sun", _side_s, SUN_Z)]),
}

# ========================================================= pipes and kit
FRONT_P = ((X0, Y_F), (X1, Y_F))
REAR_P = ((X1, Y_R), (X0, Y_R))
SUN_P = ((SX1, SY), (SX0, SY))
PIPE_X = (-4.55, 4.05)
PIPES = ([DP.eave_pipe(*FRONT_P, x - X0, L.Z_EAVE, TAN, EAVE_OV) for x in PIPE_X]
         + [DP.eave_pipe(*REAR_P, X1 - x, L.Z_EAVE, TAN, EAVE_OV) for x in PIPE_X]
         + [DP.eave_pipe(*SUN_P, 0.25, under(SY), TAN, Y_EXT - SY)])
LADDER_X = -4.05
EAVE_REAR = RS.Eave(*REAR_P, L.Z_EAVE, EAVE_OV, under(Y_EDGE_R) + ROOF_T, TAN)
WALK_OUT = CHIM[3] + 0.08 + RS.WALK_W - Y_R          # its downslope edge
ROOF_KIT = [
    RS.WallLadder(EAVE_REAR, X1 - LADDER_X),
    RS.RoofLadder(EAVE_REAR, X1 - LADDER_X, EAVE_REAR.roof_z(WALK_OUT)),
    RS.Walkway(EAVE_REAR, X1 - CHIM[1], X1 - LADDER_X + RS.HALF, WALK_OUT),
]

# ============================================================== tiers
# ring: casing on the wall, the opening recessed inside it; cut: one recess
# the size of the casing; flush: a flat quad.
ITEM_MODES = ("ring", "cut", "cut", "flush")
KIT_MODES = RS.MODES
PIPE_MODES = DP.MODES
RAMP_FROM = 3
BLOCK_FROM = 3


# ================================================================== UVs
def patch(name):
    return SB.uv_patch(L.PATCHES[name])


def uv_wall(fr, off):
    return lambda co: ((fr.s_of(co) + off) * PPM, L.WALL_Y0 + co.z * PPM)


def uv_timber(fr, foot, off):
    return lambda co: ((fr.s_of(co) + off) * PPM, L.TIM_Y0 + (co.z - foot) * L.TIM_PPM)


def uv_item(fr, kind, s, z):
    return SB.uv_region(fr, L.ITEM_ORIGIN[kind] + (0, 0), s, z, PPM)


# ================================================================ walls
def item_rects(kind, s, z):
    return SB.item_rects(L.OPENINGS[kind], s, z)


def build_item(B, fr, kind, s, z, mode):
    """An opening's faces; returns the outline its wall region gives up."""
    (ol, orr, ob, ot), (il, ir, ib, it) = item_rects(kind, s, z)
    fn = uv_item(fr, kind, ol, ob)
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


def build_wall(B, w, foot, levels, mode, off, timber_ref=None):
    """One wall from *foot* up: brick, then boarding over it from its split.
    *levels* are the heights every corner of this ring carries, so two walls
    meet on the same vertices. An opening standing on the split is a notch
    in the boarding, and the brick below carries its corners."""
    fr = InwardFrame(w["p0"], w["p1"])
    split = w["timber"]
    brick = uv_wall(fr, off)
    if split is None:
        layers = [(foot, None, brick)]
    elif split <= foot + EPS:
        layers = [(foot, None, uv_timber(fr, foot if timber_ref is None else timber_ref, off))]
    else:
        layers = [(foot, split, brick), (split, None, uv_timber(fr, split, off))]
    prof = w["top"]
    ends = [(0.0, prof[0][1]), (fr.L, prof[-1][1])]
    placed = 0
    stand_up = []
    if len(layers) == 2:
        for kind, s, z in w["items"]:
            outer, inner = item_rects(kind, s, z)
            if abs(outer[2] - split) < EPS:
                stand_up.append((outer, inner, (kind, s, z)))
        stand_up.sort(key=lambda t: t[0][0])
    for k, (zlo, zhi, fn) in enumerate(layers):
        stand = stand_up if k == 1 else []
        out = [(0.0, zlo)]
        for outer, _inner, _it in stand:
            out += [(outer[0], zlo), (outer[0], outer[3]), (outer[1], outer[3]), (outer[1], zlo)]
        out += [(fr.L, zlo)]
        hi_r = ends[1][1] if zhi is None else zhi
        out += [(fr.L, z) for z in levels if zlo + EPS < z < hi_r - EPS]
        if zhi is None:
            out += [(s, z) for s, z in reversed(prof)]
        else:
            out += [(fr.L, zhi)]
            for outer, inner, _it in reversed(stand_up):
                mids = [inner[1], inner[0]] if mode == "ring" else []
                out += [(s, zhi) for s in [outer[1]] + mids + [outer[0]]]
            out += [(0.0, zhi)]
        hi_l = ends[0][1] if zhi is None else zhi
        out += [(0.0, z) for z in reversed(levels) if zlo + EPS < z < hi_l - EPS]
        holes = []
        for kind, s, z in w["items"]:
            r = item_rects(kind, s, z)[0]
            if any((kind, s, z) == t[2] for t in stand):
                build_item(B, fr, kind, s, z, mode)
                placed += 1
            elif r[2] > zlo + EPS and (zhi is None or r[3] < zhi - EPS):
                holes.append(build_item(B, fr, kind, s, z, mode))
                placed += 1
        fill_region(B, fr, out, holes, fn)
    if placed != len(w["items"]):
        raise ValueError("an opening straddles the brick and the boarding")


def ring(walls, foot, mode, lid=None, timber_ref=None):
    """A wall ring closed by a floor and a lid buried in its roof, split
    along *lid*, a gable's ridge."""
    B = Builder()
    levels = sorted({w["timber"] for w in walls.values()
                     if w["timber"] and w["timber"] > foot + EPS})
    for i, (name, w) in enumerate(walls.items()):
        ref = timber_ref.get(name) if timber_ref else None
        build_wall(B, w, foot, levels, mode, 16.0 + 3.5 * i, ref)
    SB.close_solid(B, patch("blank"), ridges=[lid] if lid else ())
    return B


# ================================================================ roofs
def slope_uv(edge, sign, axis="y"):
    """Tiles from an eave at *edge* up: V counts from the band's foot."""
    def fn(co):
        d = (co.y - edge) * sign * L.SLOPE_F
        return ((co.x + 16.0) * PPM, L.ROOF_Y0 + d * L.ROOF_PPM)
    return fn


def fascia_uv(z_bot):
    return lambda co: ((co.x + 16.0) * PPM, L.FASC_Y0 + (co.z - z_bot) * PPM)


def uv_verge(offset, across, up, t):
    """The barge board: U along the slope, V over the slab's thickness."""
    return ((offset + 16.0 + across * L.SLOPE_F) * PPM, L.VERGE_Y0 + up / t * L.VERGE_H)


def main_roof():
    """The main gable as one slab along X. Its underside is split at the wall
    faces, so the visible soffits have UVs of their own and the rest goes
    with the union."""
    B = Builder()
    yf, yr = Y_F - EAVE_OV, Y_EDGE_R
    ze, zr = under(yf), Z_APEX + ROOF_T
    xs = [-RAKE, X0, X1, RAKE]
    low = [(yr, under(yr)), (Y_R, L.Z_EAVE), (Y_RIDGE, Z_APEX), (Y_F, L.Z_EAVE), (yf, ze)]
    a, b = xs[0], xs[-1]
    B.face([(a, yf, ze + ROOF_T), (b, yf, ze + ROOF_T), (b, Y_RIDGE, zr), (a, Y_RIDGE, zr)],
           slope_uv(yf, 1.0))
    B.face([(b, yr, ze + ROOF_T), (a, yr, ze + ROOF_T), (a, Y_RIDGE, zr), (b, Y_RIDGE, zr)],
           slope_uv(yr, -1.0))
    B.face([(x, yf, ze) for x in xs] + [(b, yf, ze + ROOF_T), (a, yf, ze + ROOF_T)],
           fascia_uv(ze))
    B.face([(x, yr, ze) for x in reversed(xs)] + [(a, yr, ze + ROOF_T), (b, yr, ze + ROOF_T)],
           fascia_uv(ze))

    def eave_soffit(yw, sgn):
        return lambda co: ((co.x + 16.0) * PPM,
                           L.SOF_Y0 + (co.y - yw) * sgn / EAVE_OV * L.SOF_H)

    def rake_soffit(xw, xe):
        return lambda co: ((co.y + 16.0) * PPM, L.SOF_Y0 + (co.x - xw) / (xe - xw) * L.SOF_H)
    for i, (xa, xb) in enumerate(zip(xs, xs[1:])):
        fns = [eave_soffit(Y_R, 1.0), None, None, eave_soffit(Y_F, -1.0)]
        inner = [rake_soffit(X0, -RAKE), patch("blank"), rake_soffit(X1, RAKE)][i]
        for k, ((y0, z0), (y1, z1)) in enumerate(zip(low, low[1:])):
            B.face([(xa, y0, z0), (xb, y0, z0), (xb, y1, z1), (xa, y1, z1)], fns[k] or inner)
    def verge(co):
        return uv_verge(0.0, abs(co.y - Y_RIDGE), co.z - under(co.y), ROOF_T)
    for half in (low[:3] + [(Y_RIDGE, zr), (yr, ze + ROOF_T)],
                 low[2:] + [(yf, ze + ROOF_T), (Y_RIDGE, zr)]):
        B.face([(a, y, z) for y, z in half], verge)
        B.face([(b, y, z) for y, z in reversed(half)], verge)
    return B


def sun_roof():
    """Five more courses of the rear slope over the sunroom, hung on the main
    slab's edge."""
    B = Builder()
    x0, x1 = SX0 - S_OV, SX1 + S_OV
    y0, y1 = Y_EDGE_R, Y_EXT
    zs = [(y0, under(y0)), (y1, under(y1))]
    (ya, za), (yb, zb) = zs
    t = ROOF_T

    def verge(co):
        return uv_verge(0.0, abs(co.y - Y_RIDGE), co.z - under(co.y), t)
    B.face([(x1, yb, zb + t), (x0, yb, zb + t), (x0, ya, za + t), (x1, ya, za + t)],
           slope_uv(yb, -1.0))
    B.face([(x0, yb, zb), (x1, yb, zb), (x1, ya, za), (x0, ya, za)], patch("soffit"))
    B.face([(x1, yb, zb), (x0, yb, zb), (x0, yb, zb + t), (x1, yb, zb + t)], fascia_uv(zb))
    B.face([(x0, ya, za), (x1, ya, za), (x1, ya, za + t), (x0, ya, za + t)], patch("blank"))
    B.face([(x0, yb, zb), (x0, ya, za), (x0, ya, za + t), (x0, yb, zb + t)], verge)
    B.face([(x1, ya, za), (x1, yb, zb), (x1, yb, zb + t), (x1, ya, za + t)], verge)
    return B


def small_gable(xc, half, z_eave, over, y0, y1):
    """A gable slab along Y over the vestibule or the dormer: tiles counted
    down from the ridge, so the ridge tiles sit on it, and plain fascias."""
    B = Builder()
    e = half + over
    za = z_eave + half * TAN
    zb = za - e * TAN
    t = SMALL_T
    sec = [(-e, zb), (0.0, za), (e, zb), (e, zb + t), (0.0, za + t), (-e, zb + t)]
    top = L.ROOF_Y0 + L.ROOF_H

    def tiles(co):
        return ((co.y + 16.0) * PPM, top - abs(co.x - xc) * L.SLOPE_F * L.ROOF_PPM)
    fns = [patch("soffit"), patch("soffit"), patch("barge"), tiles, tiles, patch("barge")]
    for k in range(6):
        (a, z0), (b, z1) = sec[k], sec[(k + 1) % 6]
        B.face([(xc + a, y1, z0), (xc + b, y1, z1), (xc + b, y0, z1), (xc + a, y0, z0)], fns[k])
    def verge(co):
        return uv_verge(co.y, abs(co.x - xc), co.z - (za - abs(co.x - xc) * TAN), t)
    for ids in ((0, 1, 4, 5), (1, 2, 3, 4)):
        B.face([(xc + sec[i][0], y0, sec[i][1]) for i in ids], verge)
        B.face([(xc + sec[i][0], y1, sec[i][1]) for i in reversed(ids)], verge)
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


def roof_window(foot=-0.06):
    """The roof window: a low box square to the rear slope, from *foot* off
    the tiles: sunk into them for the union, or just clear of them."""
    B = Builder()
    c, s = 1.0 / L.SLOPE_F, TAN / L.SLOPE_F
    z = under(RW_Y) + ROOF_T
    hw, hl = L.ROOFWIN_W / 2.0, L.ROOFWIN_L / 2.0
    rx, ry, rw, rh = L.ROOFWIN

    def P(a, v, n):                 # across, up the slope, off the tiles
        return (RW_X + a, RW_Y - v * c + n * s, z + v * s + n * c)
    corners = [(hw, -hl), (-hw, -hl), (-hw, hl), (hw, hl)]
    B.face([P(a, v, RW_PROUD) for a, v in corners],
           [(rx + rw / 2 - a * PPM, ry + rh / 2 + v * PPM) for a, v in corners])
    B.face([P(a, v, foot) for a, v in reversed(corners)], patch("blank"))
    for k in range(4):
        p, q = corners[k], corners[(k + 1) % 4]
        B.face([P(*p, foot), P(*q, foot), P(*q, RW_PROUD), P(*p, RW_PROUD)], patch("metal"))
    return B


# ================================================= balcony, joists, steps
def balcony_rail():
    """The railing: one U in plan, its ends buried in the gable."""
    y0, y1 = BAL_Y
    t, xb = RAIL_T, X1 - 0.05
    plan = [(xb, y0), (BAL_X, y0), (BAL_X, y1), (xb, y1), (xb, y1 - t), (BAL_X - t, y1 - t),
            (BAL_X - t, y0 + t), (xb, y0 + t)]
    rx, ry, _w, _h = L.RAIL

    def front(co):
        return (rx + (co.y - y0) * PPM, ry + (co.z - BAL_Z[0]) * PPM)

    def side(co):
        return (rx + (BAL_X - co.x) * PPM, ry + (co.z - BAL_Z[0]) * PPM)
    fns = [side, front, side, patch("blank"), side, front, side, patch("blank")]
    B = Builder()
    n = len(plan)
    z0, z1 = BAL_Z
    for k in range(n):
        (ax, ay), (bx, by) = plan[k], plan[(k + 1) % n]
        B.face([(ax, ay, z0), (bx, by, z0), (bx, by, z1), (ax, ay, z1)], fns[k])
    # the coping and the underside as three convex pieces each, on the ring's
    # own corners
    quads = [(0, 1, 6, 7), (1, 2, 5, 6), (2, 3, 4, 5)]
    for q in quads:
        B.face([plan[i] + (z1,) for i in q], patch("barge"))
        B.face([plan[i] + (z0,) for i in reversed(q)], patch("barge"))
    return B


def balcony_block():
    """The last tier's balcony: the railing's outline as one closed box, its
    top the deck's shaded boards."""
    y0, y1 = BAL_Y
    rx, ry, _w, _h = L.RAIL

    def front(co):
        return (rx + (co.y - y0) * PPM, ry + (co.z - BAL_Z[0]) * PPM)

    def side(co):
        return (rx + (BAL_X - co.x) * PPM, ry + (co.z - BAL_Z[0]) * PPM)
    return SB.box(Builder(), X1 - 0.05, BAL_X, y0, y1, *BAL_Z,
                  [side, front, side, patch("blank")], patch("deck"), patch("barge"))


def box(x0, x1, y0, y1, z0, z1, side, top, bottom):
    return SB.box(Builder(), x0, x1, y0, y1, z0, z1, patch(side), patch(top), patch(bottom))


def deck():
    return box(X1 - 0.05, BAL_X - RAIL_T / 2, BAL_Y[0] + RAIL_T / 2, BAL_Y[1] - RAIL_T / 2,
               *DECK_Z, "deck", "deck", "soffit")


def joists():
    """The two beams the balcony stands out on."""
    return [box(X1 - 0.05, BAL_X - 0.14, y - 0.06, y + 0.06, 2.98, DECK_Z[0] + 0.05,
                "barge", "barge", "barge") for y in (BAL_Y[0] + 0.45, BAL_Y[1] - 0.45)]


def steps(xc, width, wall_y, out, profile):
    B = Builder()
    a0, a1 = xc - width / 2.0, xc + width / 2.0

    def W(a, d, z):
        return (a, wall_y + out * d, z)

    def riser(co):
        return ((co.x + 16.0) * PPM, L.WALL_Y0 + co.z * PPM)

    def cheek(co):
        return ((co.y + 16.0) * PPM, L.WALL_Y0 + co.z * PPM)
    n = len(profile)
    for k in range(n):
        (d0, z0), (d1, z1) = profile[k], profile[(k + 1) % n]
        fn = patch("tread" if z0 > EPS else "blank") if abs(z1 - z0) < EPS else riser
        B.face([W(a0, d0, z0), W(a1, d0, z0), W(a1, d1, z1), W(a0, d1, z1)], fn)
    B.face([W(a0, d, z) for d, z in profile], cheek)
    B.face([W(a1, d, z) for d, z in reversed(profile)], cheek)
    return B


# ============================================================== assembly
def back_x():
    return SX1 - BACK_S


def build_lod(level):
    mode = ITEM_MODES[level]
    base = to_object(ring(MAIN, 0.0, mode, [(X1, Y_RIDGE, Z_APEX + INTO),
                                            (X0, Y_RIDGE, Z_APEX + INTO)]), "tmp_body")
    solids = [
        (ring(VEST, 0.0, mode, [(DOOR_X, VY, _vp), (DOOR_X, VB, _vp)]), "tmp_vestibule"),
        (ring(SUN, 0.0, mode), "tmp_sunroom"),
        (ring(DORM, 4.0, mode, [(DX, DY, _dp), (DX, D_BACK, _dp)],
              {"front": D_FOOT, "east": 4.1, "west": 4.1, "rear": 4.1}), "tmp_dormer"),
        (main_roof(), "tmp_roof"),
        (sun_roof(), "tmp_sun_roof"),
        (small_gable(DOOR_X, _vw / 2, V_EAVE, V_OV, V_ROOF_Y, VB), "tmp_vest_roof"),
        (small_gable(DX, D_HALF, D_EAVE, D_OV, DY - D_OV, D_BACK), "tmp_dorm_roof"),
        (chimney(), "tmp_chimney"),
        (steps(DOOR_X, FRONT_STEP_W, VY, -1.0,
               FRONT_STEP if level < RAMP_FROM else FRONT_RAMP), "tmp_step_f"),
        (steps(back_x(), REAR_STEP_W, SY, 1.0,
               REAR_STEP if level < RAMP_FROM else REAR_RAMP), "tmp_step_r"),
    ]
    if level < BLOCK_FROM:
        solids += [(balcony_rail(), "tmp_rail"), (deck(), "tmp_deck")]
    else:
        solids.append((balcony_block(), "tmp_rail"))
    if level < 3:
        solids.append((roof_window(), "tmp_roofwin"))
    if level < 2:
        solids += [(b, "tmp_joist%d" % i) for i, b in enumerate(joists())]
    # the last tier leaves out the sunroom's pipe, one dark line on its boards
    solids += DP.solids(PIPES if level < 3 else PIPES[:4], *PIPE_MODES[level], L.PIPE_STRIP, L.ATLAS)
    solids += RS.solids(ROOF_KIT, level, RS.Paint(L.ATLAS, strip=L.PIPE_STRIP), modes=KIT_MODES)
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
    if level == 3:
        # the roof window is a dark spot 6 px wide at this switch, so it
        # stays, clear of the tiles so that it cuts none
        B = roof_window(foot=0.02)
        bmesh.ops.recalc_face_normals(B.bm, faces=B.bm.faces[:])
        RS.append(obj, [(B, "tmp_roofwin")], check=True)
    return obj


# ================================================================ checks
def check_layout():
    p = []
    if abs((HALF + EAVE_OV) * L.SLOPE_F - L.SLOPE_LEN) > 1e-6:
        p.append("the main slope is not the atlas's %.3f m" % L.SLOPE_LEN)
    if (Z_APEX + INTO - L.Z_UPPER) * L.TIM_PPM > L.TIM_H:
        p.append("the gable outgrows the boarding band")
    if T_EAVE * PPM > L.WALL_H:
        p.append("the eave walls outgrow the brick band")
    if abs(BAL_Y[1] - BAL_Y[0] - L.RAIL_W) > EPS:
        p.append("the railing region is not the balcony's width")
    if RAKE < BAL_X + 0.03:
        p.append("the balcony reaches past the rake, which sets the plan's extent")
    # the openings: clear of corners, tops and each other
    for rname, walls, vis in (("main", MAIN, INTO), ("vestibule", VEST, INTO),
                              ("sunroom", SUN, INTO), ("dormer", DORM, INTO)):
        for name, w in walls.items():
            fr = InwardFrame(w["p0"], w["p1"])
            rects = [(k, item_rects(k, s, z)[0]) for k, s, z in w["items"]]
            for k, r in rects:
                if r[0] < 0.04 or r[1] > fr.L - 0.04:
                    p.append("%s %s: %s runs into a corner" % (rname, name, k))
                if r[3] > min(top_at(w["top"], r[0]), top_at(w["top"], r[1])) - vis - 0.03:
                    p.append("%s %s: %s is under the roof" % (rname, name, k))
            for i in range(len(rects)):
                for j in range(i + 1, len(rects)):
                    if overlap(rects[i][1], rects[j][1], 0.035):
                        p.append("%s %s: %s and %s overlap"
                                 % (rname, name, rects[i][0], rects[j][0]))
    sun_rear = item_rects("sun", SUN_S[0], SUN_Z)[0]
    # the small roofs end inside the main roof
    if not under(D_BACK) < D_EAVE + D_HALF * TAN + SMALL_T < under(D_BACK) + ROOF_T:
        p.append("the dormer's ridge does not end inside the main slab")
    if _vp - INTO + SMALL_T > under(VB) + ROOF_T:
        p.append("the vestibule's ridge comes out through the main roof")
    # pipes and the wall ladder against openings and roofs
    fspans = [(k,) + item_rects(k, s, z)[0][:2] for k, s, z in MAIN["front"]["items"]]
    fspans.append(("vestibule roof", VX0 - V_OV - X0, VX1 + V_OV - X0, 0.1))
    rspans = [(k,) + item_rects(k, s, z)[0][:2] for k, s, z in MAIN["rear"]["items"]]
    rspans.append(("sunroom roof", X1 - SX1 - S_OV, X1 - SX0 + S_OV, 0.1))
    lad = ROOF_KIT[0]
    for i, pipe in enumerate(PIPES[:4]):
        p += DP.problems(pipe, "pipe %d" % i, fspans if i < 2 else rspans)
    p += DP.problems(PIPES[4], "the sunroom's pipe", [("glazing",) + sun_rear[:2]])
    p += RS.problems(lad, "the wall ladder", rspans + [
        ("pipe", q.s - DP.A, q.s + DP.A) for q in PIPES[2:4]])
    if CHIM[5] - FLUE_DEPTH < Z_APEX + ROOF_T + 0.01:
        p.append("the flue's floor is down in the roof")
    if not 2.0 <= L.OPENINGS["door_front"][1] <= 2.4:
        p.append("the front door leaf is outside 2.0-2.4 m")
    return p


def build_all():
    return BUILD.build_all(check_layout, build_lod)


# ================================================================= facts
def facts():
    """The sidecar's per-asset half, in the build frame. The footprint is the
    outer wall at ground level, vestibule and sunroom included. The ground
    storey counts the house and the vestibule, not the unheated sunroom;
    the upper storey the strip with 1.6 m or more under the roof."""
    upper = model_facts.roof_clear_width(2 * HALF, L.Z_UPPER, L.Z_EAVE, TAN)
    e, v, s = MAIN["east"], VEST["front"], SUN["rear"]
    return {
        "hero": False,
        "dwellings": 1,
        "footprint": [(X0, Y_F), (VX0, Y_F), (VX0, VY), (VX1, VY), (VX1, Y_F), (X1, Y_F),
                      (X1, Y_R), (SX1, Y_R), (SX1, SY), (SX0, SY), (SX0, Y_R), (X0, Y_R)],
        "storeys": [(L.Z_FLOOR, (X1 - X0) * 2 * HALF + (VX1 - VX0) * (Y_F - VY)),
                    (L.Z_UPPER, (X1 - X0) * upper)],
        "doors": [
            model_facts.wall_door("front", "entrance", v["p0"], v["p1"], _vw / 2, L.Z_FLOOR,
                                  *L.OPENINGS["door_front"][:2], main=True),
            model_facts.wall_door("back", "service", s["p0"], s["p1"], BACK_S, L.Z_FLOOR,
                                  *L.OPENINGS["door_glazed"][:2]),
            model_facts.wall_door("balcony", "balcony", e["p0"], e["p1"], BDOOR_Y - Y_F,
                                  L.Z_UPPER, *L.OPENINGS["door_glazed"][:2]),
        ],
    }


# ============================================================== previews
def render_views(out_dir, level=0, res=(1400, 1000)):
    """Working views only, into review/: six standard ones, the rear aerial,
    and two from eye level."""
    return SB.render_views(BUILD, out_dir, level, res, views=(
        SB.AERIAL, SB.AERIAL_REAR, SB.look("street", (6.0, -17.0, 1.7), (0.3, 0.0, 3.4), 32.0),
        SB.look("street_w", (-9.0, -14.0, 1.7), (-0.5, 0.0, 3.4), 32.0),
        SB.look("yard", (8.0, 15.0, 1.7), (0.3, 0.0, 3.2), 32.0)),
        figures=((-0.2, -7.2),))


if __name__ == "__main__":
    BUILD.main(build_all, facts)
