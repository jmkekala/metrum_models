# SPDX-License-Identifier: GPL-3.0-or-later

"""Deterministic rebuild of omakotitalo_render_timber, all four LOD tiers.

    python3 facade_atlas.py export                  # the textures, first
    blender --background source.blend --python build.py

A composite Finnish detached house of 2014 for a narrow lot: a plain rendered
two-storey volume, its low gable to the street under dark standing-seam sheet.
Heat-treated timber fills the panels between windows that stand over one
another, lines the entrance cut out of the street corner and clads the wall
behind the terrace, which runs the full width of the garden side under a flat
roof on slim posts.

The build frame is the exported one (Blender x, y = glTF x, -z): the front
faces -Y and the origin is the pivot, the centre of the plan bounds, which
the east eave and the wall ladder set in x (+-4.59), the front verge and the
terrace's step in y (+-6.65).

The walls, roof, stack, step, terrace and its roof, vents, downpipes and roof
ladder are closed solids joined by one exact union; the posts, the wall ladder
and the snow guards are lean solids that cut nothing, appended after the weld.
Numbers shared with the atlas come from facade_atlas.py.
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
PPM, TAN, EPS = L.PPM, L.TAN, 1e-6
Z_FLOOR, Z_UPPER, Z_JOINT = L.Z_FLOOR, L.Z_UPPER, L.Z_JOINT

# =============================================================== massing
X0, X1, Y_F, Y_R = -4.01, 4.19, -6.35, 4.45      # the walls
CX = (X0 + X1) / 2.0             # the ridge
HALF = (X1 - X0) / 2.0
EAVE, VERGE = 0.40, 0.30
INTO = 0.10                      # walls run this far up into the slab
Z_APEX = L.Z_EAVE + HALF * TAN   # the ridge's underside
T_EAVE = L.Z_EAVE + INTO

# the entrance, cut out of the street corner, one 0.15 m step before it
RX, RY = 1.69, Y_F + 1.50        # its inner wall and its back wall
R_Z = 2.70                       # its ceiling
DOOR_X = 2.60
DOOR_DEPTH = 0.08
POST = 0.12                      # square posts, here and on the terrace
STEP = (RX, X1, Y_F - VERGE, Y_F + 0.05)

# the terrace: a deck with a step along the garden, under a flat roof
DECK_STEP = L.DECK_D - 0.35      # out from the wall to the deck's edge
DECK_SIDE = 0.05                 # deck and roof stand this far past the walls
ROOF_SIDE = 0.10
CANOPY_OUT, CANOPY_Z = 2.05, (2.80, 3.02)
POST_X = (X0 + 0.10, 0.62, X1 - 0.10 - POST)
POST_Y = Y_R + DECK_STEP - 0.10 - POST

# the cased stack, on the west slope beside the roof ladder
STACK = (-0.66, 1.09)
STACK_TOP, STACK_DEPTH, STACK_WALL = 8.75, 0.90, 0.09
VENTS = ((1.20, 2.60, 0.24, 0.42), (-0.90, -2.40, 0.20, 0.36))   # x, y, side, height


def under(x):
    """The roof's underside at *x*."""
    return Z_APEX - abs(x - CX) * TAN


def sheet(x):
    return under(x) + L.ROOF_T


# ============================================================ elevations
# Windows over one another share one upright recess, the panel between them
# boarded: (lower unit, upper unit, plan coordinate along the wall, flip).
# Single units: (kind, plan coordinate, z of the foot, flip).
LOW_Z = 0.45                     # every head on the ground storey is at 2.55
PANEL_Z = LOW_Z + 2.10
UP_Z = Z_UPPER + 0.65
D_UNIT, D_PANEL = 0.18, 0.06     # window and panel, in from the render


def wall(p0, p1, strips=(), units=()):
    return dict(p0=p0, p1=p1, strips=list(strips), units=list(units))


SLIDE_X, REAR_X = -1.65, 2.20
WALLS = {
    "front": wall((X0, Y_F), (X1, Y_F), [("win_street", "up_street", -1.20, False)]),
    "east": wall((X1, Y_F), (X1, Y_R), [("side_a", "up_side_a", -2.90, False),
                                        ("side_b", "up_side_b", 2.40, True)]),
    "rear": wall((X1, Y_R), (X0, Y_R), [], [
        ("door_slide", SLIDE_X, Z_FLOOR, True), ("win_rear", REAR_X, Z_FLOOR, False),
        ("up_rear", CX, UP_Z, False)]),
    "west": wall((X0, Y_R), (X0, Y_F), [("side_a", "up_side_a", -0.80, True),
                                        ("side_b", "up_side_b", -4.20, False)]),
}

# ================================================ pipes, roof kit, snow guards
EAST_P, WEST_P = ((X1, Y_F), (X1, Y_R)), ((X0, Y_R), (X0, Y_F))
LONG = Y_R - Y_F
PIPE_IN = 0.30                   # from each corner; at the entrance from its back wall
PIPES = [DP.eave_pipe(*p, s, L.Z_EAVE, TAN, EAVE) for p, s in (
    (EAST_P, RY - Y_F + PIPE_IN), (EAST_P, LONG - PIPE_IN),
    (WEST_P, PIPE_IN), (WEST_P, LONG - PIPE_IN))]
Z_EDGE = sheet(X1 + EAVE)
EAVE_E = RS.Eave(*EAST_P, L.Z_EAVE, EAVE, Z_EDGE, TAN)
EAVE_W = RS.Eave(*WEST_P, L.Z_EAVE, EAVE, Z_EDGE, TAN)
LADDER_Y = 1.70
LADDER_S = Y_R - LADDER_Y
LADDER = RS.WallLadder(EAVE_W, LADDER_S, lean=True)
ROOF_LADDER = RS.RoofLadder(EAVE_W, LADDER_S, sheet(STACK[0]))
# snow guards: two bars on brackets along each eave, up the slope from its edge
GUARD_UP, GUARD_END, GUARD_BAR = 0.50, -0.15, 0.035
GUARD_V = ((0.055, 0.090), (0.145, 0.180))      # the bars, off the sheet
GUARDS = [(EAVE_E, GUARD_END, LONG - GUARD_END),
          (EAVE_W, GUARD_END, LADDER_S - RS.HALF - 0.12),
          (EAVE_W, LADDER_S + RS.HALF + 0.12, LONG - GUARD_END)]
GUARD_BRACKET = 1.0              # their spacing: every second seam
# bars, their form, brackets' form, per tier
GUARD_MODES = ((GUARD_V, "box", "prism"), (GUARD_V, "prism", "tetra"),
               (GUARD_V, "prism", None), (((0.055, 0.180),), "prism", None))

# ============================================================== tiers
# the upright window recesses, on the street front and on the sides
STRIP_MODES = (("deep", "deep"), ("deep", "deep"), ("flat", "flat"), ("flat", "flush"))
UPPER_FLUSH_FROM = 3             # the rear gable's window loses its reveal
DOOR_FLUSH_FROM = 2              # the front door lies flat in its recess
VENTS_TO = 2


# ================================================================== UVs
def patch(name):
    return SB.uv_patch(L.PATCHES[name])


def uv_low(fr):
    return lambda co: ((fr.s_of(co) + 16.0) * PPM, L.WALL_Y0 + co.z * PPM)


def uv_up(fr):
    return lambda co: ((fr.s_of(co) + 16.0) * PPM, L.UP_Y0 + (co.z - Z_JOINT) * L.UP_PPM)


def uv_boards(across, along):
    """The timber: *across* the boards runs along U, *along* them back down V."""
    return lambda co: (across(co) * PPM + 16.0 * PPM,
                       L.TIM_Y0 + L.TIM_H - along(co) * L.TIM_PPM)


def uv_unit(fr, kind, s0, z0, flip=False):
    return SB.uv_region(fr, L.ITEM_ORIGIN[kind] + L.item_size_px(kind), s0, z0, PPM, flip)


def uv_edge(z_of, t, along_y):
    """A roof edge on the verge band, V over its thickness *t* whatever the
    slope; *z_of* is its foot at each corner."""
    return lambda co: (((co.y if along_y else co.x) + 16.0) * PPM,
                       L.VERGE_Y0 + (co.z - z_of(co.x)) / t * L.VERGE_H)


# ================================================================ walls
def strip_span(fr, st):
    w = L.UNITS[st[0]][0]
    s = fr.s_at(st[2])
    return s - w / 2.0, s + w / 2.0


def unit_rect(fr, item):
    kind, a, z, _flip = item
    w, h = L.UNITS[kind]
    s = fr.s_at(a)
    return (s - w / 2.0, s + w / 2.0, z, z + h)


def build_unit(B, fr, item, flush):
    r = unit_rect(fr, item)
    outline = rect_poly(r)
    fn = uv_unit(fr, item[0], r[0], r[2], item[3])
    if flush:
        B.face([fr.P(s, z) for s, z in outline], fn)
        return outline
    boarded = fr.n.y > 0.5 and item[2] < Z_JOINT          # behind the terrace
    side = patch("timber" if boarded else "reveal")
    foot = patch("tread" if item[0].startswith("door") else "sill")
    SB.recess(B, fr, outline, 0.0, D_UNIT, fn, [foot, side, side, side])
    return outline


def build_strip(B, fr, st, mode):
    """Two windows and the boarded panel between them in one upright recess:
    the panel shallower than the windows ("deep") or in their plane ("flat"),
    or all three on the wall's face ("flush"). Its sides carry a vertex at the
    wall's joint, which it runs across."""
    lo, up, _a, flip = st
    s0, s1 = strip_span(fr, st)
    z0, za, zb, z1 = LOW_Z, PANEL_Z, UP_Z, UP_Z + L.UNITS[up][1]
    flat = mode != "deep"
    D = 0.0 if mode == "flush" else D_UNIT
    d = D if flat else D_PANEL
    P = fr.P
    side = patch("reveal")
    B.face([P(s0, z0, D), P(s1, z0, D), P(s1, za, D), P(s0, za, D)],
           uv_unit(fr, lo, s0, z0, flip))
    zj = [Z_JOINT] if mode == "flush" else []
    B.face([P(s0, za, d), P(s1, za, d)] + [P(s1, z, d) for z in zj]
           + [P(s1, zb, d), P(s0, zb, d)] + [P(s0, z, d) for z in zj],
           uv_boards(lambda co: co.z, lambda co: fr.s_of(co) - s0 + 1.0))
    B.face([P(s0, zb, D), P(s1, zb, D), P(s1, z1, D), P(s0, z1, D)],
           uv_unit(fr, up, s0, zb, flip))
    if mode == "flush":
        return
    B.face([P(s0, z0), P(s1, z0), P(s1, z0, D), P(s0, z0, D)], patch("sill"))
    B.face([P(s1, z1), P(s0, z1), P(s0, z1, D), P(s1, z1, D)], side)
    if not flat:
        B.face([P(s1, za, d), P(s0, za, d), P(s0, za, D), P(s1, za, D)], patch("timber"))
        B.face([P(s0, zb, d), P(s1, zb, d), P(s1, zb, D), P(s0, zb, D)], patch("sill"))
    for s, turn in ((s1, 1), (s0, -1)):
        prof = [(z0, 0.0), (Z_JOINT, 0.0), (z1, 0.0), (z1, D), (zb, D)]
        prof += [] if flat else [(zb, d), (za, d)]
        prof += [(za, D), (z0, D)]
        B.face([P(s, z, q) for z, q in prof[::turn]], side)


def entrance(B, flush):
    """The corner recess: concrete floor, boarded walls and ceiling, the door
    unit in its back wall. Kept on every tier."""
    z0, z1 = Z_FLOOR, R_Z
    w, h = L.UNITS["door_front"]
    x0 = DOOR_X - L.DOOR_AXIS
    x1, zd = x0 + w, z0 + h
    B.face([(RX, Y_F, z0), (X1, Y_F, z0), (X1, RY, z0), (x1, RY, z0), (x0, RY, z0),
            (RX, RY, z0)], patch("tread"))
    B.face([(RX, Y_F, z1), (RX, RY, z1), (X1, RY, z1), (X1, Y_F, z1)],
           uv_boards(lambda co: co.y, lambda co: co.x - RX))
    B.face([(RX, Y_F, z0), (RX, RY, z0), (RX, RY, z1), (RX, Y_F, z1)],
           uv_boards(lambda co: co.z, lambda co: co.y - Y_F + 3.0))
    fr = InwardFrame((RX, RY), (X1, RY))
    a, b = x0 - RX, x1 - RX
    fill_region(B, fr, [(0.0, z0), (a, z0), (a, zd), (b, zd), (b, z0), (fr.L, z0), (fr.L, z1),
                        (0.0, z1)], [], uv_boards(lambda co: co.z, lambda co: co.x - RX + 4.5))
    door = rect_poly((a, b, z0, zd))
    fn = uv_unit(fr, "door_front", a, z0)
    if flush:
        B.face([fr.P(s, z) for s, z in door], fn)
    else:
        side = patch("timber")
        SB.recess(B, fr, door, 0.0, DOOR_DEPTH, fn, [patch("tread"), side, side, side])


def house(level):
    """The wall ring from the ground into the roof, in two layers that meet
    at the wall bands' joint, the entrance notched out of its corner."""
    B = Builder()
    rd = RY - Y_F
    for name, w in WALLS.items():
        fr = InwardFrame(w["p0"], w["p1"])
        ln = fr.L
        low, up = [], []
        for item in w["units"]:
            upper = item[2] > Z_JOINT
            (up if upper else low).append(
                build_unit(B, fr, item, upper and level >= UPPER_FLUSH_FROM))
        right, left = [(ln, 0.0), (ln, Z_JOINT)], [(0.0, Z_JOINT), (0.0, 0.0)]
        if name == "front":
            s = RX - X0
            right[1:1] = [(ln, Z_FLOOR), (s, Z_FLOOR), (s, R_Z), (ln, R_Z)]
        if name == "east":
            left[1:1] = [(0.0, R_Z), (rd, R_Z), (rd, Z_FLOOR), (0.0, Z_FLOOR)]
        head, foot = [], []
        for st in sorted(w["strips"], key=lambda q: fr.s_at(q[2])):
            mode = STRIP_MODES[level][name != "front"]
            build_strip(B, fr, st, mode)
            s0, s1 = strip_span(fr, st)
            z1 = UP_Z + L.UNITS[st[1]][1]
            # flush faces meet the wall at the panel's corners too
            lo = [PANEL_Z] if mode == "flush" else []
            hi = [UP_Z] if mode == "flush" else []
            head = [(s1, z) for z in [Z_JOINT] + lo + [LOW_Z]] + \
                [(s0, z) for z in [LOW_Z] + lo + [Z_JOINT]] + head
            foot += [(s0, z) for z in [Z_JOINT] + hi + [z1]] + \
                [(s1, z) for z in [z1] + hi + [Z_JOINT]]
        lower = uv_low(fr)
        if name == "rear":              # boarded behind the terrace, end to end
            lower = uv_boards(lambda co: co.z, lambda co, fr=fr: fr.s_of(co))
        fill_region(B, fr, right + head + left, low, lower)
        top = [(ln, T_EAVE), (0.0, T_EAVE)]
        if name in ("front", "rear"):
            top.insert(1, (HALF, Z_APEX + INTO))
        fill_region(B, fr, [(0.0, Z_JOINT)] + foot + [(ln, Z_JOINT)] + top, up, uv_up(fr))
    entrance(B, level >= DOOR_FLUSH_FROM)
    SB.close_solid(B, patch("blank"), ridges=[((CX, Y_F, Z_APEX + INTO),
                                               (CX, Y_R, Z_APEX + INTO))])
    return B


# ================================================================= roof
def roof():
    """The gable as one slab along Y, its underside split at the walls so the
    soffits have UVs of their own."""
    B = Builder()
    t = L.ROOF_T
    xs = (X0 - EAVE, X0, CX, X1, X1 + EAVE)
    ys = (Y_F - VERGE, Y_F, Y_R, Y_R + VERGE)
    a, b, ya, yb = xs[0], xs[-1], ys[0], ys[-1]

    def slope(co):
        return ((co.y + 16.0) * PPM,
                L.ROOF_Y0 + (HALF + EAVE - abs(co.x - CX)) * L.SLOPE_F * L.ROOF_PPM)

    def gutter(co):
        return ((co.y + 16.0) * PPM, L.FASC_Y0 + (co.z - under(a)) * PPM)

    def rake(co):
        return ((16.0 + abs(co.x - CX) * L.SLOPE_F) * PPM,
                L.VERGE_Y0 + (co.z - under(co.x)) / t * L.VERGE_H)
    B.face([(b, ya, sheet(b)), (b, yb, sheet(b)), (CX, yb, sheet(CX)), (CX, ya, sheet(CX))],
           slope)
    B.face([(a, yb, sheet(a)), (a, ya, sheet(a)), (CX, ya, sheet(CX)), (CX, yb, sheet(CX))],
           slope)
    B.face([(b, y, under(b)) for y in ys] + [(b, yb, sheet(b)), (b, ya, sheet(b))], gutter)
    B.face([(a, y, under(a)) for y in reversed(ys)] + [(a, ya, sheet(a)), (a, yb, sheet(a))],
           gutter)
    for lo, hi in ((0, 2), (2, 4)):             # each gable edge in its two halves
        run = xs[lo:hi + 1]
        p, q = run[0], run[-1]
        B.face([(x, ya, under(x)) for x in run] + [(q, ya, sheet(q)), (p, ya, sheet(p))], rake)
        B.face([(x, yb, under(x)) for x in reversed(run)]
               + [(p, yb, sheet(p)), (q, yb, sheet(q))], rake)

    def soffit(along_y, wall_at, out):
        def fn(co):
            along, d = (co.y, co.x) if along_y else (co.x, co.y)
            return ((along + 16.0) * PPM, L.SOF_Y0 + (d - wall_at) / out * L.SOF_H)
        return fn
    cols = {0: soffit(True, X0, -EAVE), 3: soffit(True, X1, EAVE)}
    rows = {0: soffit(False, Y_F, -VERGE), 2: soffit(False, Y_R, VERGE)}
    for i in range(4):
        for k in range(3):
            fn = cols.get(i) or rows.get(k) or patch("blank")
            x, x2, y, y2 = xs[i], xs[i + 1], ys[k], ys[k + 1]
            B.face([(x, y2, under(x)), (x2, y2, under(x2)), (x2, y, under(x2)),
                    (x, y, under(x))], fn)
    return B


def stack():
    x, y = STACK
    h = L.STACK_W / 2.0
    rx, ry, _w, rh = L.STACK

    def casing(co):                     # two faces to the region, U round the corner
        return (rx + (co.x - x + co.y - y + 2.0 * h) * PPM,
                ry + rh - min((STACK_TOP - co.z) * PPM, rh))
    return asset_build.open_stack(Builder(), x - h, x + h, y - h, y + h, STACK_TOP - 1.30,
                                  STACK_TOP, STACK_WALL, STACK_DEPTH, casing, patch("cap"),
                                  patch("soot"), patch("blank"))


# ================================================== step, terrace, small parts
def box(r, z0, z1, side, top, bottom="blank"):
    return SB.box(Builder(), *r, z0, z1, patch(side), patch(top), patch(bottom))


def front_step():
    x0, x1, ya, yb = STEP
    plan = [(x0, ya), (x1, ya), (x1, yb), (x0, yb)]
    sides = [uv_low(InwardFrame(p, q)) for p, q in SB.edges(plan)]
    return SB.prism(Builder(), plan, 0.0, Z_FLOOR / 2.0, sides, patch("tread"), patch("blank"))


def deck():
    """The deck and the step along its garden side, one profile along x."""
    B = Builder()
    x0, x1 = X0 - DECK_SIDE, X1 + DECK_SIDE
    ya, yb, yc = Y_R - 0.02, Y_R + DECK_STEP, Y_R + L.DECK_D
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


def canopy():
    """The terrace's flat roof, boarded underneath."""
    x0, x1, y0, y1 = X0 - ROOF_SIDE, X1 + ROOF_SIDE, Y_R - 0.02, Y_R + CANOPY_OUT
    z0, z1 = CANOPY_Z

    def top(co):
        return ((co.x + 16.0) * PPM, L.ROOF_Y0 + 4.0 + (y1 - co.y) * L.ROOF_PPM)
    foot = functools.partial(uv_edge, lambda _x: z0, z1 - z0)
    return SB.box(Builder(), x0, x1, y0, y1, z0, z1,
                  [foot(False), foot(True), foot(False), foot(True)], top,
                  uv_boards(lambda co: co.y, lambda co: co.x - x0))


def posts():
    """The terrace's posts and the entrance's, a hair clear of floor and
    ceiling: cut into them each cost 20 triangles instead of 12."""
    g = RS.LEAN_GAP
    a, b = X1 - 0.08 - POST, Y_F + 0.08
    spots = [(x, POST_Y, CANOPY_Z[0]) for x in POST_X] + [(a, b, R_Z)]
    return [(box((x, x + POST, y, y + POST), Z_FLOOR + g, z - g, "frame", "frame", "frame"),
             "tmp_post") for x, y, z in spots]


def vents():
    return [box((x - w / 2, x + w / 2, y - w / 2, y + w / 2), sheet(x) - 0.12, sheet(x) + h,
                "vent", "cap") for x, y, w, h in VENTS]


def snow_guards(level, paint):
    """The guards as lean solids: bars, and brackets on their upslope side,
    RS.LEAN_GAP clear of the sheet and of each other."""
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
    base = to_object(house(level), "tmp_body")
    kit = RS.Paint(L.ATLAS, strip=L.PIPE_STRIP)
    solids = [(roof(), "tmp_roof"), (stack(), "tmp_stack"), (front_step(), "tmp_step"),
              (deck(), "tmp_deck"), (canopy(), "tmp_canopy")]
    if level <= VENTS_TO:
        solids += [(b, "tmp_vent%d" % i) for i, b in enumerate(vents())]
    solids += DP.solids(PIPES, *DP.MODES[level], L.PIPE_STRIP, L.ATLAS)
    solids += RS.solids([ROOF_LADDER], level, kit)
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
    # the ladder sets the west bound: the last tier keeps its bare rails
    RS.append(obj, posts() + RS.solids([LADDER], level, kit, extents=True)
              + snow_guards(level, kit), check=True)
    return obj


# ================================================================ checks
def check_layout():
    p = []
    if (Z_APEX + INTO - Z_JOINT) * L.UP_PPM > L.UP_H + EPS:
        p.append("the gables outgrow the upper band")
    if abs(HALF + EAVE - L.ROOF_RUN) > EPS:
        p.append("the slope is not the atlas's roof band")
    if X1 - X0 + 2 * ROOF_SIDE > L.TIM_L:
        p.append("the terrace's boards outgrow the timber band")
    if abs(X1 + EAVE + (X0 - LADDER.standoff - RS.RAIL_D)) > 1e-3 or \
            abs(Y_F - VERGE + Y_R + L.DECK_D) > 1e-3:
        p.append("the origin is not the plan bounds' centre")
    spans = {}
    for name, w in WALLS.items():
        fr = InwardFrame(w["p0"], w["p1"])
        rects = [(i[0], unit_rect(fr, i)) for i in w["units"]]
        rects += [(st[0], strip_span(fr, st) + (LOW_Z, UP_Z + L.UNITS[st[1]][1]))
                  for st in w["strips"]]
        if name in ("front", "east"):
            s = (RX - X0, fr.L) if name == "front" else (0.0, RY - Y_F)
            rects.append(("entrance", s + (Z_FLOOR, R_Z)))
        spans[name] = [(k,) + r[:2] for k, r in rects]
        for k, r in rects:
            if k != "entrance" and (r[0] < 0.30 or r[1] > fr.L - 0.30):
                p.append("%s: %s runs into a corner" % (name, k))
            if r[3] > min(under(fr.P(s, 0.0)[0]) for s in r[:2]) - 0.15:
                p.append("%s: %s is under the roof" % (name, k))
        for i in range(len(rects)):
            for j in range(i + 1, len(rects)):
                if overlap(rects[i][1], rects[j][1], 0.25):
                    p.append("%s: %s and %s crowd each other" % (name, rects[i][0], rects[j][0]))
    x0 = DOOR_X - L.DOOR_AXIS
    if x0 < RX + 0.1 or x0 + L.UNITS["door_front"][0] > X1 - 0.1:
        p.append("the front door does not fit its recess")
    for x in POST_X:
        for k, a, _z, _f in WALLS["rear"]["units"][:2]:
            if abs(x + POST / 2 - a) < L.UNITS[k][0] / 2:
                p.append("a terrace post stands before %s" % k)
    for i, q in enumerate(PIPES):
        p += DP.problems(q, "downpipe %d" % i, spans["east" if i < 2 else "west"])
    p += RS.problems(LADDER, "the wall ladder", spans["west"] + [
        ("pipe", q.s - DP.A, q.s + DP.A) for q in PIPES[2:]])
    h = L.STACK_W / 2.0
    if STACK_TOP - STACK_DEPTH < sheet(STACK[0] + h) + 0.01:
        p.append("the stack's floor is down in the roof")
    if not 0.03 < LADDER_Y - RS.HALF - (STACK[1] + h) < 0.5:
        p.append("the stack is not beside the roof ladder, within reach")
    if not all(2.0 <= q <= 2.4 for _w, q in L.LEAF.values()):
        p.append("a door leaf is outside 2.0-2.4 m")
    return p


def build_all():
    return BUILD.build_all(check_layout, build_lod)


# ================================================================= facts
def facts():
    """The sidecar's per-asset half, in the build frame. The footprint leaves
    out the entrance, whose back wall holds the front door; the upper storey
    runs over it."""
    block = (X1 - X0) * (Y_R - Y_F)
    r = WALLS["rear"]
    kind, x, _z, _flip = r["units"][0]
    s = X1 - x + L.UNITS[kind][0] / 2.0 - L.SLIDE_AXIS          # flipped
    return {
        "hero": False,
        "dwellings": 1,
        "footprint": [(X0, Y_F), (RX, Y_F), (RX, RY), (X1, RY), (X1, Y_R), (X0, Y_R)],
        "storeys": [(Z_FLOOR, block - (X1 - RX) * (RY - Y_F)), (Z_UPPER, block)],
        "doors": [
            model_facts.wall_door("front", "entrance", (RX, RY), (X1, RY), DOOR_X - RX, Z_FLOOR,
                                  *L.LEAF["door_front"], main=True),
            model_facts.wall_door("terrace", "service", r["p0"], r["p1"], s, Z_FLOOR,
                                  *L.LEAF["door_slide"]),
        ],
    }


# ============================================================== previews
def render_views(out_dir, level=0, res=(1400, 1000)):
    """Working views only, into review/: six standard ones, the rear aerial,
    and five from eye level."""
    return SB.render_views(BUILD, out_dir, level, res, views=(
        SB.AERIAL, SB.AERIAL_REAR, SB.look("street", (11.0, -19.0, 1.7), (0.0, 0.0, 3.6), 32.0),
        SB.look("street_w", (-11.0, -19.0, 1.7), (0.0, 0.0, 3.6), 32.0),
        SB.look("yard", (-10.0, 17.0, 1.7), (0.0, 0.0, 3.4), 32.0),
        SB.look("yard_e", (13.0, 14.0, 1.7), (0.5, 0.5, 3.4), 32.0),
        SB.look("entry", (6.6, -11.5, 1.7), (2.4, -5.0, 1.8), 40.0)),
        figures=((3.2, -7.4), (-1.0, 7.6)))


if __name__ == "__main__":
    BUILD.main(build_all, facts)
