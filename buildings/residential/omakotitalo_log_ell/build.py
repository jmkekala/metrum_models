# SPDX-License-Identifier: GPL-3.0-or-later

"""Deterministic rebuild of omakotitalo_log_ell, all four LOD tiers.

    python3 facade_atlas.py export                  # the textures, first
    blender --background source.blend --python build.py

A composite Finnish log house of 2016: one storey of squared laminated logs
in an L, a wide body along the street and a lower-ridged wing behind its east
end, under one dark sheet roof at 1:3. The street front has a deep entrance
recess lined in warm timber; behind, in the corner of the L, a glazed door
opens on a deck under an extension of the main slope, and a sheet-cased stack
stands behind the ridge.

The build frame is the exported one (Blender x, y = glTF x, -z): the front
faces -Y and the origin is the pivot, the centre of the plan bounds, which
the roof sets in x (+-7.80), the entrance step and the wing's verge in y
(+-6.95).

The walls, roofs, step, deck, post, stack, downpipes, roof ladder and walkway
are closed solids joined by one exact union; the wall ladder, the snow guards
and the heat pump stand clear of everything and are appended as closed solids
of their own. Numbers shared with the atlas come from facade_atlas.py.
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
PPM, EPS = L.PPM, 1e-6
Z_FLOOR, Z_EAVE, TAN, ROOF_T = L.Z_FLOOR, L.Z_EAVE, L.TAN, L.ROOF_T

# =============================================================== massing
X0, X1, Y_F, Y_R = -7.40, 7.40, -6.05, 2.75      # the main body's walls
WX, Y_W = 0.40, 6.55             # the wing: x WX..X1, back to Y_W
EAVE, VERGE = 0.50, 0.40         # the roof past the walls: at eaves, at gables
OUT_E = VERGE                    # the wing's outer eave, in line with the verge
INTO = 0.10                      # walls run this far up into the slab
DEPTH = 0.16                     # window reveals
YM = (Y_F + Y_R) / 2.0           # the main ridge, -1.65
XW = (WX + X1) / 2.0             # the wing's, 3.90
HALF, W_HALF = (Y_R - Y_F) / 2.0, (X1 - WX) / 2.0
XA, XB = X0 - VERGE, X1 + VERGE
YE_F, YE_R, YE_W = Y_F - EAVE, Y_R + EAVE, Y_W + VERGE
XE_W = WX - EAVE                 # the wing's inner eave
Y_APEX = YM + HALF - W_HALF      # where the wing's ridge meets the main slope
Y_OUT = Y_APEX + XB - XW         # where the outer valley leaves the main verge
W_BACK = -0.55                   # the wing's blind back, inside the main body

# the entrance: a recess in the front wall, one 0.15 m step before it
RECESS = (-0.15, 2.25)
RECESS_D = 1.30
RECESS_Z = Z_FLOOR + L.RECESS_H
DOOR_X = 1.20
DOOR_DEPTH = 0.08
STEP = (-0.35, 2.45, -YE_W, Y_F + 0.05)

# behind: the main slope runs on over the terrace
TX0, TY = -4.00, 4.95            # its open side, and its low edge
POST, POST_IN = 0.14, 0.12
DECK_X = (-4.60, WX + 0.05)
DECK_STEP = 2.55                 # out from the wall to the deck's edge

STACK = (-4.45, -3.65, -0.95, -0.30, 5.90)       # x, x, y, y, top
STACK_WALL, FLUE_DEPTH = 0.10, 0.98
VENTS = ((-1.10, 0.10, 0.26, 0.46), (2.55, 3.90, 0.18, 0.36))    # x, y, side, height
PUMP_X, PUMP_Z = 6.35, 0.42      # the heat pump's centre and foot
PUMP_Y = (Y_W + 0.05, Y_W + 0.37)


def under(y):
    """The main roof's underside at *y*."""
    return Z_EAVE + (HALF - abs(y - YM)) * TAN


def under_w(x):
    """The wing roof's underside at *x*."""
    return Z_EAVE + (W_HALF - abs(x - XW)) * TAN


# ============================================================ elevations
# (kind, plan coordinate of its centre along the wall, flip); every head is
# on the log joint 2.25 m over the floor
def wall(p0, p1, apex, *items):
    """*apex*: the gable's peak, underside of the roof, or None at an eave."""
    return dict(p0=p0, p1=p1, apex=apex, items=list(items))


MAIN = {
    "front": wall((X0, Y_F), (X1, Y_F), None, ("win_a", -5.55, False), ("win_big", -2.20, False),
                  ("win_b", 5.00, False)),
    "east": wall((X1, Y_F), (X1, Y_R), under(YM), ("win_g", YM, False)),
    "rear": wall((X1, Y_R), (X0, Y_R), None, ("door_slide", -1.75, False),
                 ("win_h", -5.35, False)),
    "west": wall((X0, Y_R), (X0, Y_F), under(YM), ("win_h", YM, True)),
}
WING = {
    "blind": wall((WX, W_BACK), (X1, W_BACK), under_w(XW)),
    "outer": wall((X1, W_BACK), (X1, Y_W), None, ("win_sauna", 4.65, False)),
    "gable": wall((X1, Y_W), (WX, Y_W), under_w(XW), ("win_g", XW, True)),
    "inner": wall((WX, Y_W), (WX, W_BACK), None, ("win_small", 3.85, False)),
}

# ========================================================= pipes and kit
FRONT_P, REAR_P = ((X0, Y_F), (X1, Y_F)), ((X1, Y_R), (X0, Y_R))
OUTER_P, INNER_P = ((X1, W_BACK), (X1, Y_W)), ((WX, Y_W), (WX, W_BACK))
TPIPE_Y = TY - 0.18              # the terrace gutter's, on the wing's wall
PIPES = [DP.eave_pipe(*FRONT_P, 0.25, Z_EAVE, TAN, EAVE),
         DP.eave_pipe(*FRONT_P, X1 - X0 - 0.25, Z_EAVE, TAN, EAVE),
         DP.eave_pipe(*REAR_P, X1 - X0 - 0.25, Z_EAVE, TAN, EAVE),
         DP.eave_pipe(*OUTER_P, Y_W - W_BACK - 0.25, Z_EAVE, TAN, OUT_E),
         DP.eave_pipe(*INNER_P, 0.25, Z_EAVE, TAN, EAVE),
         DP.slab_pipe(*INNER_P, Y_W - TPIPE_Y, under(TPIPE_Y))]
Z_EDGE = under(YE_R) + ROOF_T
FRONT_EAVE = RS.Eave(*FRONT_P, Z_EAVE, EAVE, Z_EDGE, TAN)
REAR_EAVE = RS.Eave(*REAR_P, Z_EAVE, EAVE, Z_EDGE, TAN)
LADDER_X = -6.65
LADDER = RS.WallLadder(REAR_EAVE, X1 - LADDER_X, lean=True)
WALK_OUT = STACK[3] + 0.08 + RS.WALK_W - Y_R         # the walkway's low edge
ROOF_KIT = [RS.RoofLadder(REAR_EAVE, X1 - LADDER_X, REAR_EAVE.roof_z(WALK_OUT)),
            RS.Walkway(REAR_EAVE, X1 - STACK[1], X1 - LADDER_X + RS.HALF, WALK_OUT)]
# snow guards: (eave, from, to, out from the wall), half a metre up from the
# edge: the street's, the terrace's, and the short one from it to the ladder
GUARDS = [(FRONT_EAVE, 0.12 - VERGE, X1 - X0 + VERGE - 0.12, 0.02),
          (REAR_EAVE, X1 + 0.25, X1 - TX0 - 0.12, TY - Y_R - 0.48),
          (REAR_EAVE, X1 - TX0 + 0.12, X1 - LADDER_X - RS.HALF - 0.08, 0.02)]

# ============================================================== tiers
# from here the front door lies flat in its recess and these openings, all
# but the street's and the terrace's, lose their reveals
FLUSH_FROM, FLUSH = 3, ("win_g", "win_h", "win_small", "win_sauna")
PIPES_KEPT, VENTS_KEPT = (6, 6, 6, 5), (2, 2, 2, 1)      # the terrace's pipe goes
GUARD_EVERY = (1, 2, None, None)     # the guards' brackets
GUARDS_KEPT = (3, 3, 3, 2)
GUARD_TUBES = ((0.055, 0.145), (0.055, 0.145), (0.055, 0.145), (0.110,))


# ================================================================== UVs
def patch(name):
    return SB.uv_patch(L.PATCHES[name])


def uv_logs(fr, drop=0.0):
    """Courses by height, U by world position, so walls in one plane agree."""
    off = fr.p0.x * fr.t.x + fr.p0.y * fr.t.y + 32.0
    return lambda co: ((fr.s_of(co) + off) * PPM, L.WALL_Y0 + (co.z - drop) * PPM)


def uv_lining(fr):
    """The recess's timber: upright boards on its walls, U running round the
    corner; its depth across the boards along the ceiling."""
    return lambda co: ((fr.s_of(co) - fr.out_of(co) + 16.0) * PPM,
                       L.TIM_Y0 + (co.z - Z_FLOOR) * L.TIM_PPM)


def uv_ceiling(fr):
    return lambda co: ((fr.s_of(co) + 16.0) * PPM, L.TIM_Y0 - fr.out_of(co) * L.TIM_PPM)


def uv_terrace(co):
    return ((co.x + 16.0) * PPM, L.TIM_Y0 + (co.y - Y_R) * L.TIM_PPM)


def uv_unit(fr, kind, s0, z0, flip=False):
    return SB.uv_region(fr, L.ITEM_ORIGIN[kind] + L.item_size_px(kind), s0, z0, PPM, flip)


# ================================================================ walls
def spot(fr, item):
    """An opening's rect (s0, s1, z0, z1) on its wall's frame."""
    kind, a, _flip = item
    w, h = L.UNITS[kind]
    s = fr.s_at(a)
    return (s - w / 2.0, s + w / 2.0, L.HEAD - h, L.HEAD)


def build_window(B, fr, item, flush):
    r = spot(fr, item)
    outline = rect_poly(r)
    fn = uv_unit(fr, item[0], r[0], r[2], item[2])
    if flush:
        B.face([fr.P(s, z) for s, z in outline], fn)
        return outline
    door = item[0].startswith("door")
    side = patch("slat" if door else "reveal")
    SB.recess(B, fr, outline, 0.0, DEPTH, fn, [patch("tread" if door else "sill"), side, side, side])
    return outline


def build_recess(B, fr, flush):
    """The entrance: concrete floor, timber walls and ceiling, the door unit
    set a little deeper in its back wall. Kept on every tier."""
    s0, s1, z0, z1 = fr.s_at(RECESS[0]), fr.s_at(RECESS[1]), Z_FLOOR, RECESS_Z
    w, h = L.UNITS["door_front"]
    d0 = fr.s_at(DOOR_X) + L.DOOR_AXIS - w       # flipped: its side light on the left
    d1, zd, D = d0 + w, z0 + h, RECESS_D
    lining, tread = uv_lining(fr), patch("tread")
    B.face([fr.P(s0, z0), fr.P(s1, z0), fr.P(s1, z0, D), fr.P(d1, z0, D), fr.P(d0, z0, D),
            fr.P(s0, z0, D)], tread)
    B.face([fr.P(s1, z0), fr.P(s1, z1), fr.P(s1, z1, D), fr.P(s1, z0, D)], lining)
    B.face([fr.P(s1, z1), fr.P(s0, z1), fr.P(s0, z1, D), fr.P(s1, z1, D)], uv_ceiling(fr))
    B.face([fr.P(s0, z1), fr.P(s0, z0), fr.P(s0, z0, D), fr.P(s0, z1, D)], lining)
    fill_region(B, fr, [(s0, z0), (d0, z0), (d0, zd), (d1, zd), (d1, z0), (s1, z0), (s1, z1),
                        (s0, z1)], [], lining, out=D)
    door = rect_poly((d0, d1, z0, zd))
    fn = uv_unit(fr, "door_front", d0, z0, True)
    if flush:
        B.face([fr.P(s, z, D) for s, z in door], fn)
    else:
        side = patch("slat")
        SB.recess(B, fr, door, D, D + DOOR_DEPTH, fn, [tread, side, side, side])
    return rect_poly((s0, s1, z0, z1))


def ring(walls, level):
    """One body's wall ring from the ground into its roof, split at the eave
    height, where the gables start over on the atlas's courses."""
    B = Builder()
    top = Z_EAVE + INTO
    ridge = []
    for name, w in walls.items():
        fr = InwardFrame(w["p0"], w["p1"])
        holes = [build_window(B, fr, i, level >= FLUSH_FROM and i[0] in FLUSH)
                 for i in w["items"]]
        if name == "front":
            holes.append(build_recess(B, fr, level >= FLUSH_FROM))
        if w["apex"] is None:
            out = [(0.0, 0.0), (fr.L, 0.0), (fr.L, Z_EAVE), (fr.L, top), (0.0, top), (0.0, Z_EAVE)]
            fill_region(B, fr, out, holes, uv_logs(fr))
        else:
            fill_region(B, fr, rect_poly((0.0, fr.L, 0.0, Z_EAVE)), holes, uv_logs(fr))
            peak = (fr.L / 2.0, w["apex"] + INTO)
            fill_region(B, fr, [(0.0, Z_EAVE), (fr.L, Z_EAVE), (fr.L, top), peak, (0.0, top)],
                        [], uv_logs(fr, L.GABLE_DROP))
            ridge.append(fr.P(*peak))
    SB.close_solid(B, patch("blank"), ridges=[tuple(ridge)])
    return B


# ================================================================= roof
def uv_fascia(z_of, along_y):
    return lambda co: (((co.y if along_y else co.x) + 16.0) * PPM,
                       L.FASC_Y0 + (co.z - z_of(co)) * PPM)


def uv_verge(z_of, along_y):
    """A gable's roof edge, V over the slab's upright thickness."""
    return lambda co: (((co.y if along_y else co.x) + 16.0) * PPM,
                       L.VERGE_Y0 + (co.z - z_of(co)) * PPM)


def uv_sheet(across, ridge, along):
    """Sheet from the ridge down: V counts from the band's top row."""
    top = L.ROOF_Y0 + L.ROOF_H
    return lambda co: ((getattr(co, along) + 16.0) * PPM,
                       top - abs(getattr(co, across) - ridge) * L.SLOPE_F * L.ROOF_PPM)


def uv_soffit(across, wall_at, out, along):
    return lambda co: ((getattr(co, along) + 16.0) * PPM,
                       L.SOF_Y0 + abs(getattr(co, across) - wall_at) / out * L.SOF_H)


def roof():
    """Both gables as one closed slab that follows the higher of the two,
    built face by face: the valleys are its own edges, above and below. Its
    underside is split at the walls, so the soffits have UVs of their own."""
    B = Builder()
    mh, wh = (lambda x, y: under(y)), (lambda x, y: under_w(x))
    mz, wz = (lambda co: under(co.y)), (lambda co: under_w(co.x))
    apex = (XW, Y_APEX)

    def sheet(plan, h, fn):
        SB.fill_planar(B, [plan], lambda x, y: (x, y, h(x, y) + ROOF_T), fn)

    def below(plan, h, fn):
        plan = list(reversed(plan))
        SB.fill_planar(B, [plan], lambda x, y: (x, y, h(x, y)), fn)

    def edge(pts, h, fn):
        """A vertical face over the plan run *pts*, walked with the outside
        on its right."""
        B.face([(x, y, h(x, y)) for x, y in pts]
               + [(x, y, h(x, y) + ROOF_T) for x, y in (pts[-1], pts[0])], fn)
    sheet([(XA, YE_F), (XB, YE_F), (XB, YM), (XA, YM)], mh, uv_sheet("y", YM, "x"))
    sheet([(XA, YM), (XB, YM), (XB, Y_OUT), apex, (XE_W, YE_R), (XA, YE_R)], mh,
          uv_sheet("y", YM, "x"))
    sheet([apex, (XB, Y_OUT), (XB, YE_W), (XW, YE_W)], wh, uv_sheet("x", XW, "y"))
    sheet([apex, (XW, YE_W), (XE_W, YE_W), (XE_W, YE_R)], wh, uv_sheet("x", XW, "y"))

    edge([(XA, YE_F), (X0, YE_F), (X1, YE_F), (XB, YE_F)], mh, uv_fascia(mz, False))
    edge([(XB, YE_F), (XB, Y_F), (XB, YM)], mh, uv_verge(mz, True))
    edge([(XB, YM), (XB, Y_OUT)], mh, uv_verge(mz, True))
    edge([(XB, Y_OUT), (XB, Y_W), (XB, YE_W)], wh, uv_fascia(wz, True))
    edge([(XB, YE_W), (XW, YE_W)], wh, uv_verge(wz, False))
    edge([(XW, YE_W), (XE_W, YE_W)], wh, uv_verge(wz, False))
    edge([(XE_W, YE_W), (XE_W, Y_W), (XE_W, YE_R)], wh, uv_fascia(wz, True))
    edge([(XE_W, YE_R), (TX0, YE_R), (XA, YE_R)], mh, uv_fascia(mz, False))
    edge([(XA, YE_R), (XA, Y_R), (XA, YM)], mh, uv_verge(mz, True))
    edge([(XA, YM), (XA, Y_F), (XA, YE_F)], mh, uv_verge(mz, True))

    blank = patch("blank")
    below([(XA, YE_F), (X0, YE_F), (X1, YE_F), (XB, YE_F), (XB, Y_F), (X1, Y_F), (X0, Y_F),
           (XA, Y_F)], mh, uv_soffit("y", Y_F, EAVE, "x"))
    west, east = uv_soffit("x", X0, VERGE, "y"), uv_soffit("x", X1, VERGE, "y")
    below([(XA, Y_F), (X0, Y_F), (X0, YM), (XA, YM)], mh, west)
    below([(XA, YM), (X0, YM), (X0, Y_R), (XA, Y_R)], mh, west)
    below([(X1, Y_F), (XB, Y_F), (XB, YM), (X1, YM)], mh, east)
    below([(X1, YM), (XB, YM), (XB, Y_OUT), (X1, Y_R)], mh, east)
    below([(X0, Y_F), (X1, Y_F), (X1, YM), (X0, YM)], mh, blank)
    below([(X0, YM), (X1, YM), (X1, Y_R), apex, (WX, Y_R), (TX0, Y_R), (X0, Y_R)], mh, blank)
    below([(XA, Y_R), (X0, Y_R), (TX0, Y_R), (TX0, YE_R), (XA, YE_R)], mh,
          uv_soffit("y", Y_R, EAVE, "x"))
    below([(TX0, Y_R), (WX, Y_R), (XE_W, YE_R), (TX0, YE_R)], mh, uv_terrace)
    below([(X1, Y_R), (XB, Y_OUT), (XB, Y_W), (X1, Y_W)], wh, uv_soffit("x", X1, OUT_E, "y"))
    below([(WX, Y_R), (WX, Y_W), (XE_W, Y_W), (XE_W, YE_R)], wh, uv_soffit("x", WX, EAVE, "y"))
    end = uv_soffit("y", Y_W, VERGE, "x")
    below([(XW, Y_W), (X1, Y_W), (XB, Y_W), (XB, YE_W), (XW, YE_W)], wh, end)
    below([(XE_W, Y_W), (WX, Y_W), (XW, Y_W), (XW, YE_W), (XE_W, YE_W)], wh, end)
    below([apex, (X1, Y_R), (X1, Y_W), (XW, Y_W)], wh, blank)
    below([(WX, Y_R), apex, (XW, Y_W), (WX, Y_W)], wh, blank)
    return B


def terrace_roof():
    """The main slope's run past its eave over the terrace, hung on the
    slab's edge, its far end in the wing's wall and its underside boarded."""
    B = Builder()
    x0, x1, ya, yb = TX0, WX + 0.05, YE_R, TY
    za, zb, t = under(ya), under(yb), ROOF_T
    def mz(co):
        return under(co.y)
    B.face([(x0, ya, za + t), (x1, ya, za + t), (x1, yb, zb + t), (x0, yb, zb + t)],
           uv_sheet("y", YM, "x"))
    B.face([(x0, yb, zb), (x1, yb, zb), (x1, ya, za), (x0, ya, za)], uv_terrace)
    B.face([(x1, yb, zb), (x0, yb, zb), (x0, yb, zb + t), (x1, yb, zb + t)], uv_fascia(mz, False))
    B.face([(x0, ya, za), (x1, ya, za), (x1, ya, za + t), (x0, ya, za + t)], patch("blank"))
    B.face([(x0, yb, zb), (x0, ya, za), (x0, ya, za + t), (x0, yb, zb + t)], uv_verge(mz, True))
    B.face([(x1, ya, za), (x1, yb, zb), (x1, yb, zb + t), (x1, ya, za + t)], uv_verge(mz, True))
    return B


def stack():
    """The sheet-cased stack, open at the top round a sooted flue."""
    x0, x1, y0, y1, zt = STACK
    cx, cy, cw, ch = L.CASE

    def side(along_y, mid):
        def fn(co):
            return (cx + cw / 2.0 + ((co.y if along_y else co.x) - mid) * PPM,
                    cy + ch - (zt - co.z) * PPM)
        return fn
    a, b = side(False, (x0 + x1) / 2.0), side(True, (y0 + y1) / 2.0)
    zb = under(y1) + ROOF_T - 0.12
    B = Builder()
    o, w = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], STACK_WALL
    i = [(x0 + w, y0 + w), (x1 - w, y0 + w), (x1 - w, y1 - w), (x0 + w, y1 - w)]
    zf = zt - FLUE_DEPTH
    for (p, q), (r, s), fn in zip(SB.edges(o), SB.edges(i), (a, b, a, b)):
        B.face([p + (zb,), q + (zb,), q + (zt,), p + (zt,)], fn)
        B.face([p + (zt,), q + (zt,), s + (zt,), r + (zt,)], patch("cap"))
        B.face([s + (zf,), r + (zf,), r + (zt,), s + (zt,)], patch("soot"))
    B.face([p + (zf,) for p in i], patch("soot"))
    B.face([p + (zb,) for p in reversed(o)], patch("blank"))
    return B


# ================================================= steps, deck, small parts
def box(r, z0, z1, side, top, bottom="blank"):
    return SB.box(Builder(), *r, z0, z1, patch(side), patch(top), patch(bottom))


def front_step():
    x0, x1, ya, yb = STEP
    plan = [(x0, ya), (x1, ya), (x1, yb), (x0, yb)]
    sides = [uv_logs(InwardFrame(p, q)) for p, q in SB.edges(plan)]
    return SB.prism(Builder(), plan, 0.0, Z_FLOOR / 2.0, sides, patch("tread"), patch("blank"))


def deck():
    """The deck and the step along its garden side, one profile along x."""
    B = Builder()
    x0, x1 = DECK_X
    ya, yb, yc = Y_R - 0.05, Y_R + DECK_STEP, Y_R + L.DECK_D
    z1, z2 = Z_FLOOR, Z_FLOOR / 2.0
    prof = [(ya, 0.0), (ya, z1), (yb, z1), (yb, z2), (yc, z2), (yc, 0.0)]

    def planks(co):
        return ((co.x + 16.0) * PPM, L.DECK_Y0 + max(0.0, co.y - Y_R) * L.DECK_PPM)
    for (p, zp), (q, zq) in SB.edges(prof):
        fn = planks if zp == zq and zp > 0.0 else patch("deck")
        B.face([(x0, p, zp), (x1, p, zp), (x1, q, zq), (x0, q, zq)], fn)
    B.face([(x0, y, z) for y, z in prof], patch("deck"))
    B.face([(x1, y, z) for y, z in reversed(prof)], patch("deck"))
    return B


def post():
    x, y = TX0 + POST_IN, TY - POST_IN
    return box((x, x + POST, y - POST, y), Z_FLOOR - 0.05, under(y - POST) + 0.05, "post", "post")


def vents():
    out = []
    for x, y, w, h in VENTS:
        z = max(under(y), under_w(x) if XE_W < x < XB and y > Y_APEX + abs(x - XW) else 0.0) + ROOF_T
        out.append(box((x - w / 2, x + w / 2, y - w / 2, y + w / 2), z - 0.14, z + h, "vent", "cap"))
    return out


def heat_pump():
    """The outdoor unit, hung clear of the wing's gable."""
    w, h = L.HEAT_PUMP
    fr = SB.Frame((PUMP_X + w / 2, PUMP_Y[1]), (PUMP_X - w / 2, PUMP_Y[1]))
    front = SB.uv_region(fr, L.PUMP, 0.0, PUMP_Z, PPM)
    p = patch("pump")
    return SB.box(Builder(), PUMP_X - w / 2, PUMP_X + w / 2, *PUMP_Y, PUMP_Z, PUMP_Z + h,
                  [p, p, front, p], p, p)


def snow_guards(level):
    """Two tubes along each long eave on upright brackets, every one a
    three-sided bar clear of the sheet and of the others."""
    every = GUARD_EVERY[level]
    M = RS.Mesh(RS.Paint(L.ATLAS, strip=L.PIPE_STRIP))
    for e, a, b, out in GUARDS[:GUARDS_KEPT[level]]:
        def across(t, u, v, e=e, out=out):       # along the eave, up the slope, off it
            p = e.point(t, out, e.roof_z(out)) + e.up * u + e.off * v
            return (p.x, p.y, p.z)
        for v in GUARD_TUBES[level]:
            RS.bar(M, across, a, b, 0.035, 0.0, v, v + 0.035, "prism", tuple(e.t))
        if every is None:
            continue
        n = max(1, int(round((b - a - 0.2) / 1.2)))
        for k in range(0, n + 1, every):
            s = a + 0.1 + (b - a - 0.2) * k / n
            RS.bar(M, lambda t, u, v, s=s, f=across: f(s + u, v, t), 0.004, 0.19, -0.015, 0.015,
                   0.04, 0.10, "prism", tuple(e.off))
    return [(M, "tmp_guard")]


def last_kit():
    """The roof ladder's bare rails and the walkway's plank as a three-sided
    bar, clear of the sheet, for the last tier: dark lines on a sunlit roof.
    They sample the middle of the roof band, since the gutter's few rows take
    up the pale trim beside them in the mips this tier is seen at."""
    ladder, walk = ROOF_KIT
    paint = RS.Paint(L.ATLAS, patch=(L.SEAM_PX * 0.5, L.ROOF_Y0 + L.ROOF_H / 2.0))
    M = RS.Mesh(paint)
    RS.bar(M, lambda t, u, v: tuple(REAR_EAVE.point(t, u, v)), walk.s0, walk.s1,
           walk.out_lo - 0.02, walk.out_hi - 0.02, walk.z_top - RS.WALK_T, walk.z_top,
           "prism", tuple(REAR_EAVE.t))
    bmesh.ops.recalc_face_normals(M.bm, faces=M.bm.faces[:])
    return [(ladder.solid(paint, None, False), "tmp_rails"), (M, "tmp_plank")]


# ============================================================== assembly
def build_lod(level):
    base = to_object(ring(MAIN, level), "tmp_body")
    solids = [(ring(WING, level), "tmp_wing"), (roof(), "tmp_roof"),
              (terrace_roof(), "tmp_terrace"), (stack(), "tmp_stack"),
              (front_step(), "tmp_step"), (deck(), "tmp_deck"), (post(), "tmp_post")]
    solids += [(b, "tmp_vent%d" % i) for i, b in enumerate(vents()[:VENTS_KEPT[level]])]
    solids += DP.solids(PIPES[:PIPES_KEPT[level]], *DP.MODES[level], L.PIPE_STRIP, L.ATLAS)
    kit = RS.Paint(L.ATLAS, strip=L.PIPE_STRIP)
    solids += RS.solids(ROOF_KIT, level, kit)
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
    loose = [(heat_pump(), "tmp_pump")] + snow_guards(level)
    for B, _n in loose:
        bmesh.ops.recalc_face_normals(B.bm, faces=B.bm.faces[:])
    if level == 3:
        loose += last_kit()
    # the last tier keeps the wall ladder's bare rails, seen over the eave
    RS.append(obj, loose + RS.solids([LADDER], level, kit, extents=True), check=True)
    return obj


# ================================================================ checks
def check_layout():
    p = []
    if abs(TY - YM - L.ROOF_RUN) > EPS:
        p.append("the longest slope is not the atlas's %.2f m" % L.ROOF_RUN)
    if max(L.RECESS_H, RECESS_D, TY - Y_R) * L.TIM_PPM > L.TIM_H + EPS:
        p.append("the timber band is outgrown")
    if max(under(YM), under_w(XW)) + INTO - L.GABLE_DROP > Z_EAVE:
        p.append("a gable outgrows the courses it repeats")
    if not Y_APEX < W_BACK < Y_APEX + INTO / TAN:
        p.append("the wing's blind back shows, or leaves a void under the valleys")
    for name, w in list(MAIN.items()) + list(WING.items()):
        fr = InwardFrame(w["p0"], w["p1"])
        rects = [(i[0], spot(fr, i)) for i in w["items"]]
        if name == "front":
            rects.append(("recess", (fr.s_at(RECESS[0]), fr.s_at(RECESS[1]), Z_FLOOR, RECESS_Z)))
        for k, r in rects:
            if r[0] < 0.30 or r[1] > fr.L - 0.30:
                p.append("%s: %s runs into a corner" % (name, k))
            if r[3] > Z_EAVE - 0.15 or r[2] < Z_FLOOR - EPS:
                p.append("%s: %s leaves the logs" % (name, k))
        for i in range(len(rects)):
            for j in range(i + 1, len(rects)):
                if overlap(rects[i][1], rects[j][1], 0.25):
                    p.append("%s: %s and %s crowd each other" % (name, rects[i][0], rects[j][0]))
    d0 = DOOR_X + L.DOOR_AXIS - L.UNITS["door_front"][0]
    if d0 < RECESS[0] + 0.1 or d0 + L.UNITS["door_front"][0] > RECESS[1] - 0.1:
        p.append("the front door does not fit its recess")

    def spans(walls, name):
        fr = InwardFrame(walls[name]["p0"], walls[name]["p1"])
        return [(i[0],) + spot(fr, i)[:2] for i in walls[name]["items"]]
    front, rear = spans(MAIN, "front"), spans(MAIN, "rear")
    front.append(("recess", RECESS[0] - X0, RECESS[1] - X0))
    rear.append(("terrace roof", X1 - WX, X1 - TX0))
    for i, (q, avoid) in enumerate(zip(PIPES, (front, front, rear, spans(WING, "outer"),
                                               spans(WING, "inner"), spans(WING, "inner")))):
        p += DP.problems(q, "downpipe %d" % i, avoid)
    p += RS.problems(LADDER, "the wall ladder", rear + [
        ("pipe", PIPES[2].s - DP.A, PIPES[2].s + DP.A)])
    if STACK[4] - FLUE_DEPTH < under(STACK[2]) + ROOF_T + 0.01:
        p.append("the flue's floor is down in the roof")
    if not all(2.0 <= h <= 2.4 for _w, h in L.LEAF.values()):
        p.append("a door leaf is outside 2.0-2.4 m")
    if under(TY) - Z_FLOOR < 2.2:
        p.append("under 2.2 m to pass below the terrace's edge")
    return p


def build_all():
    return BUILD.build_all(check_layout, build_lod)


# ================================================================= facts
def facts():
    """The sidecar's per-asset half, in the build frame. The footprint steps
    in at the entrance recess, whose back wall holds the front door."""
    yd = Y_F + RECESS_D
    ra, rb = RECESS
    r = MAIN["rear"]
    slide = next(i for i in r["items"] if i[0] == "door_slide")
    s = X1 - slide[1] - L.UNITS["door_slide"][0] / 2.0 + L.SLIDE_AXIS
    area = (X1 - X0) * (Y_R - Y_F) + (X1 - WX) * (Y_W - Y_R) - (rb - ra) * RECESS_D
    return {
        "hero": False,
        "dwellings": 1,
        "footprint": [(X0, Y_F), (ra, Y_F), (ra, yd), (rb, yd), (rb, Y_F), (X1, Y_F),
                      (X1, Y_W), (WX, Y_W), (WX, Y_R), (X0, Y_R)],
        "storeys": [(Z_FLOOR, area)],
        "doors": [
            model_facts.wall_door("front", "entrance", (ra, yd), (rb, yd), DOOR_X - ra, Z_FLOOR,
                                  *L.LEAF["door_front"], main=True),
            model_facts.wall_door("back", "service", r["p0"], r["p1"], s, Z_FLOOR,
                                  *L.LEAF["door_slide"]),
        ],
    }


# ============================================================== previews
def render_views(out_dir, level=0, res=(1400, 1000)):
    """Working views only, into review/: six standard ones, the rear aerials,
    and five from eye level."""
    return SB.render_views(BUILD, out_dir, level, res, views=(
        SB.AERIAL, SB.AERIAL_REAR, SB.orbit("aerial_rear_e", (1.0, 1.0, SB.SQRT2)),
        SB.look("street", (9.5, -21.0, 1.7), (0.0, 0.0, 2.4), 30.0),
        SB.look("street_w", (-14.0, -17.0, 1.7), (-0.5, 0.0, 2.4), 30.0),
        SB.look("yard", (-10.0, 15.5, 1.7), (0.0, 0.5, 2.2), 30.0),
        SB.look("yard_e", (15.0, 14.0, 1.7), (2.0, 0.5, 2.2), 30.0),
        SB.look("terrace", (-6.5, 10.5, 1.7), (-0.8, 3.5, 1.7), 32.0),
        SB.look("entry", (3.6, -12.0, 1.7), (0.8, -5.5, 1.6), 36.0)),
        figures=((-0.4, -7.4), (-1.6, 6.4)))


if __name__ == "__main__":
    BUILD.main(build_all, facts)
