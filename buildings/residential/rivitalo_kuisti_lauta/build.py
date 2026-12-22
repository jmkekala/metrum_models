# SPDX-License-Identifier: GPL-3.0-or-later

"""Deterministic rebuild of rivitalo_kuisti_lauta, all four LOD tiers.

    python3 facade_atlas.py export                 # the textures, first
    blender --background source.blend --python build.py

A Finnish timber terrace of about 1990: four one-and-a-half-storey dwellings
under one steep roof of coloured sheet. Each has a gabled porch with the front
door in its face, a gabled dormer over it, a canted bay window beside it, and
on the yard side a wide shed dormer, a terrace, a store and a board screen.

Closed solids joined by Blender's exact boolean: the walls, the main roof, the
porches and dormers with their own roofs run into it, so every valley is the
two planes' own line; bay windows, steps, stores, terraces, screens, chimneys,
downpipes and the roof kit. From LOD2 the small solids by the walls stand
3 mm clear instead and cut nothing. Every number shared with the atlas is
imported from facade_atlas.py.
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
importlib.reload(L)

sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "scripts"))
import asset_build  # noqa: E402
import model_facts  # noqa: E402
from asset_build import to_object, union  # noqa: E402
import downpipes as DP  # noqa: E402
import roof_safety as RS  # noqa: E402
import shell_build as SB  # noqa: E402
from shell_build import InwardFrame, fill_region, overlap, rect_poly  # noqa: E402

asset_build.check_toolchain()
ASSET = L.ASSET
TINT = (1.0, 0.88, 0.72)         # the reference lit factor, warm white
BUILD = asset_build.Asset(ASSET, HERE, L.VARIANTS, L.DEFAULT_VARIANT, tint=TINT)
Builder = functools.partial(SB.Builder, L.ATLAS)
PPM = L.PPM
EPS = 1e-6

# ------------------------------------------------------------------- massing
# Front (the street) faces -Y; the main ridge runs along X.
TAN = L.TAN                       # 38 degrees, on every gabled roof
COS = 1.0 / math.sqrt(1.0 + TAN * TAN)
UNITS = 4
HX = UNITS * L.UNIT_W / 2.0
YF, YR = -5.70, 3.70
YC, HALF = (YF + YR) / 2.0, (YR - YF) / 2.0
Z_EAVE = L.Z_BELT                 # the soffit's height on the eave walls
EAVE, RAKE = 0.50, 0.45
ROOF_T = L.FASC_H / PPM           # the slab's vertical thickness
APEX = Z_EAVE + HALF * TAN        # the soffit's
RIDGE = APEX + ROOF_T
INTO = 0.12                       # how far walls run up into the roof over them
BARGE_T = 0.07                    # the barge boards' thickness, and how far
BARGE_DROP = (0.08, 0.08, 0.0, 0.0)          # they hang under the soffit
LEAN_GAP = 0.003                  # between separate solids and what they serve
UNIONED = 2                       # tiers below this union the small solids

# the porch: its face, its roof's overhangs, and the step in front of it
PORCH_Y = -7.12
PORCH_RAKE, PORCH_OV = 0.45, L.FAR_FACES["porch"][1]
PORCH_BACK = 1.62                 # its roof runs back this far, inside the main
STEP_W, STEP_OUT, STEP_Z = 1.80, 0.45, 0.15

# the dormers: both faces stand back from the walls, so the eave runs on
# under them and the porch's ridge ends before the street one
DORM_IN = 0.35
DORM_RAKE, DORM_OV = 0.28, L.FAR_FACES["dormer"][1]
DORM_BACK = 3.35                  # their roofs' ends, inside the main roof
DORM_DEEP = 2.80                  # and the walls', whose top meets it first
YDORM_S = 3.75                    # the yard dormer's centre, seen from the yard
YDORM_RAKE, YDORM_OV = 0.25, L.FAR_FACES["ydormer"][1]
YDORM_BACK, YDORM_DEEP = 2.95, 2.56
Z_BURIED = 4.20                   # the dormer walls' feet, inside the roof

# the bay window's small hipped roof
BAY_LIP, BAY_ROOF = 0.05, (2.48, 2.56, 2.78)
BAY_HIP = 0.38

# the yard: a store and a screen on every party line, a terrace beside them
YARD_Y = 7.57
STORE_S = (0.06, 1.66)
STORE_FALL, STORE_T, STORE_OV = 0.17, 0.12, 0.14
SCREEN_S, SCREEN_T, SCREEN_H = 0.11, 0.08, 1.80
SILL_DROP = 0.02
DECK_S, DECK_OUT, DECK_Z = (1.66, 5.95), 2.20, L.Z_FLOOR - SILL_DROP
YSTEP_W, YSTEP_OUT, YSTEP_Z = 1.40, 2.52, 0.14

# two chimneys on the party lines, on the yard slope against the ridge
CHIMNEYS = (-L.UNIT_W, L.UNIT_W)
CHIMNEY_W, CHIMNEY_D, CHIMNEY_UP = 0.90, 0.62, 1.00
FLUE_WALL, FLUE_DEPTH, CROWN = 0.12, 0.95, (0.04, 0.12)

FRONT = ((-HX, YF), (HX, YF))
REAR = ((HX, YR), (-HX, YR))
EAVES = {side: RS.Eave(*ends, Z_EAVE, EAVE, Z_EAVE - EAVE * TAN + ROOF_T, TAN)
         for side, ends in (("front", FRONT), ("rear", REAR))}


def soffit(y):
    return APEX - abs(y - YC) * TAN


def unit_x(k):
    """x of dwelling k's left party line seen from the street."""
    return -HX + k * L.UNIT_W


def yard_x(k, s):
    """x of a yard elevation's *s* in the k-th dwelling from the yard's left."""
    return HX - k * L.UNIT_W - s


# ---------------------------------------------------------------- rainwater
# One pipe at each party line and end in front, since the porches cut the
# gutter into five; behind, one a dwelling beside its party line.
PIPES = [("front", s) for s in (0.25, 7.5, 15.0, 22.5, 29.75)]
PIPES += [("rear", k * L.UNIT_W + 7.20) for k in range(UNITS)]
ENDS = {"front": FRONT, "rear": REAR}
DOWNPIPES = [DP.eave_pipe(*ENDS[side], s, Z_EAVE, TAN, EAVE) for side, s in PIPES]

# ----------------------------------------------------------------- roof kit
# The way up is on the yard eave just past the row's middle, between two
# dormers; the walkway below the ridge serves both chimneys.
KIT_S = L.UNIT_W + 6.55
WALK_OUT = (YC + 0.06 + CHIMNEY_D + 0.08 + RS.WALK_W) - YR
# its top bracket stays under the soffit, which falls 0.39 m to the eave's edge
WALL_LADDER = RS.WallLadder(EAVES["rear"], KIT_S, brackets=[0.6, 1.9, 3.2], lean=True)
ROOF_LADDER = RS.RoofLadder(EAVES["rear"], KIT_S, EAVES["rear"].roof_z(WALK_OUT))
WALKWAY = RS.Walkway(EAVES["rear"], HX - CHIMNEYS[1] - CHIMNEY_W / 2.0,
                     HX - CHIMNEYS[0] + CHIMNEY_W / 2.0, WALK_OUT)
KIT_MODES = ((1, True), (2, False), (4, False), (None, False))

# a snow guard over each entrance, on the strip between porch and dormer
GUARD_UP, GUARD_HALF = 0.85, 1.85
GUARDS = [(EAVES["front"], k * L.UNIT_W + L.DOOR_S - GUARD_HALF,
           k * L.UNIT_W + L.DOOR_S + GUARD_HALF) for k in range(UNITS)]
GUARD_MODES = ((RS.GUARD_V, "box", "prism"), (RS.GUARD_V, "prism", None),
               (((0.055, 0.180),), "prism", None), None)

# ---------------------------------------------------------------------- tiers
# "ring", the casing on the wall and the opening recessed inside it; "cut",
# one recess the casing's size; None, painted: from LOD2 every wall samples a
# sheet with its openings drawn in.
ITEM_MODES = ("ring", "ring", None, None)
BAY_MODES = ("ring", "cut", None, None)
BAY_REVEAL = 0.06


# ================================================================ UV mappings
def uv_patch(name):
    return SB.uv_patch(L.PATCHES[name])


def uv_sheet(fr, rect, foot):
    """A painted-whole sheet laid on frame *fr* from its s = 0 and z = *foot*."""
    return SB.uv_region(fr, rect, 0.0, foot, PPM)


def uv_depth(fr, rect, foot):
    """The same on a side wall, U the depth behind *fr*."""
    return lambda co: (rect[0] - fr.out_of(co) * PPM, rect[1] + (co.z - foot) * PPM)


def uv_wall(fr, u0, s0=0.0, scale=1.0):
    return lambda co: (L.WALL_U0 + u0 + (fr.s_of(co) - s0) * PPM * scale,
                       L.WALL_Y0 + co.z * PPM)


def uv_item(fr, kind, s, z):
    r = item_rects(kind, s, z)[0]
    return SB.uv_region(fr, L.ITEM_ORIGIN[kind] + (0, 0), r[0], r[2], PPM)


def uv_far(fr, rect, s0=0.0):
    return SB.uv_region(fr, rect, s0, 0.0, L.FAR_PPM)


def uv_edge(co):
    """A deck board on edge, laid level."""
    dx, dy, dw, _dh = L.DECK
    return (dx + dw / 2.0, dy + 4.0 + co.z * PPM)


# =================================================================== openings
def item_rects(kind, s, z):
    return SB.item_rects(L.OPENINGS[kind], s, z)


def build_item(B, fr, kind, s, z, mode, fn, depth=L.REVEAL_DEPTH):
    """Faces for one opening, mapped by *fn*; returns the hole it needs in its
    wall region, or None where the wall's sheet carries it."""
    if mode is None:
        return None
    (ol, orr, ob, ot), (il, ir, ib, it) = item_rects(kind, s, z)
    rev = uv_patch("reveal")
    cheeks = [uv_patch("tread" if kind.startswith("door") else "sill"), rev, rev, rev]
    o = rect_poly((ol, orr, ob, ot))
    if mode == "cut":
        SB.recess(B, fr, o, 0.0, depth, fn, cheeks)
        return o
    i = rect_poly((il, ir, ib, it))
    for k in range(4):
        B.face([fr.P(*o[k]), fr.P(*o[(k + 1) % 4]), fr.P(*i[(k + 1) % 4]), fr.P(*i[k])], fn)
    SB.recess(B, fr, i, 0.0, depth, fn, cheeks)
    if abs(ob - ib) < EPS:
        # a door has no bottom casing: the hole carries the leaf's corners too
        return [(ol, ob), (il, ib), (ir, ib), (orr, ob), (orr, ot), (ol, ot)]
    return o


def panel(B, fr, outline, item, fn):
    """A wall face, one polygon, or round the hole *item* where there is one."""
    if item is None:
        B.face([fr.P(*q) for q in outline], fn)
    else:
        fill_region(B, fr, outline, [item], fn)


# ====================================================================== walls
def body(level):
    """The row's walls as a closed prism, its lid buried in the roof slab."""
    B = Builder()
    top, far = Z_EAVE + INTO, level >= 2
    cw = L.CORNER_W
    for side, unit in (("front", L.FRONT_UNIT), ("rear", L.REAR_UNIT)):
        fr = InwardFrame(*ENDS[side])
        for k in range(UNITS):
            a, b = k * L.UNIT_W, (k + 1) * L.UNIT_W
            if far:
                # a bay's sheet ends in white strips, the corner boards and
                # the pipes of the last tier; LOD2 lays its own wall there
                cuts = [a, b]
                if level == 2:
                    cuts = [a, a + (cw if k == 0 else L.FAR_EDGE),
                            b - (cw if k == UNITS - 1 else L.FAR_EDGE), b]
                    first = uv_wall(fr, 0.0 if k == 0 else 72.0, a)
                    last = uv_wall(fr, L.WALL_W if k == UNITS - 1 else 72.0, b)
                    B.face([fr.P(*q) for q in rect_poly((cuts[0], cuts[1], 0.0, top))], first)
                    B.face([fr.P(*q) for q in rect_poly((cuts[2], cuts[3], 0.0, top))], last)
                    cuts = cuts[1:3]
                B.face([fr.P(*q) for q in rect_poly((*cuts, 0.0, top))],
                       uv_far(fr, L.BAYS[side], a))
                continue
            out = [(a, 0.0), (b, 0.0)]
            out += [(b, L.Z_BELT)] if k == UNITS - 1 else []
            out += [(b, top), (a, top)]
            out += [(a, L.Z_BELT)] if k == 0 else []
            holes = [build_item(B, fr, kind, a + s, z, ITEM_MODES[level],
                                uv_item(fr, kind, a + s, z)) for kind, s, z in unit]
            fill_region(B, fr, out, holes, uv_wall(fr, L.WALL_UNIT[k], a))
    for x, q0, q1 in ((HX, YF, YR), (-HX, YR, YF)):
        fr = InwardFrame((x, q0), (x, q1))
        d = fr.L
        peak = [(d, top), (d / 2.0, APEX + INTO), (0.0, top)]
        if far:
            B.face([fr.P(*q) for q in [(0.0, 0.0), (d, 0.0)] + peak], uv_far(fr, L.GABLE))
            continue
        fn = uv_wall(fr, 0.0, scale=L.WALL_W / (d * PPM))
        up = lambda co, fr=fr, d=d: (  # noqa: E731
            L.WALL_U0 + fr.s_of(co) * L.WALL_W / d,
            L.GB_Y0 + (co.z - L.Z_BELT) / (APEX + INTO - L.Z_BELT) * L.GB_H)
        holes = [build_item(B, fr, kind, d / 2.0, z, ITEM_MODES[level],
                            uv_item(fr, kind, d / 2.0, z)) for kind, z in L.GABLE_ITEMS]
        fill_region(B, fr, rect_poly((0.0, d, 0.0, L.Z_BELT)), holes[:1], fn)
        fill_region(B, fr, [(0.0, L.Z_BELT), (d, L.Z_BELT)] + peak, holes[1:], up)
    z = APEX + INTO
    SB.close_solid(B, uv_patch("blank"), ridges=[[(-HX, YC, z), (HX, YC, z)]])
    return B


# ======================================================================= roof
def roof_slab(level):
    """The main roof as a chevron slab along X, divided at the party lines,
    where the sheet's drawing starts again. Its last BARGE_T at each end is
    the barge board, hanging BARGE_DROP under the soffit."""
    B = Builder()
    pe = HALF + EAVE
    sec = [(-pe, 0), (0.0, 0), (pe, 0), (pe, 1), (0.0, 1), (-pe, 1)]
    drop = BARGE_DROP[level]
    xa, xb = -HX - RAKE, HX + RAKE
    st = [(xa, 0.0)] + [(unit_x(k), 0.0) for k in range(1, UNITS)] + [(xb, 0.0)]
    if drop:
        st = [(xa, drop), (xa + BARGE_T, drop), (xa + BARGE_T, 0.0)] + st[1:-1] \
            + [(xb - BARGE_T, 0.0), (xb - BARGE_T, drop), (xb, drop)]

    def P(q, up, station):
        x, d = station
        return (x, YC + q, APEX - abs(q) * TAN + (ROOF_T if up else -d))

    def slope(x0):
        return lambda co: (L.ROOF_U0 + (co.x - x0) * PPM,
                           L.ROOF_Y0 + (pe - abs(co.y - YC)) / pe * L.ROOF_H)

    def fascia(co):
        return ((co.x + 20.0) * PPM, L.FASC_Y0 + max(0.0, co.z - Z_EAVE + EAVE * TAN) * PPM)

    def under(co):
        return ((co.x + 20.0) * PPM, L.SOF_Y0 + L.SOF_H * (0.5 + 0.08 * (co.y - YC)))

    def barge(co):
        q = abs(co.y - YC)
        return ((q / COS + 4.0) * PPM, L.BARGE_Y0
                + (co.z - (APEX - q * TAN) + drop) / (ROOF_T + drop) * L.BARGE_H)

    beam = uv_patch("beam")
    for i, (s0, s1) in enumerate(zip(st, st[1:])):
        board = s0[1] > 0.0 or s1[1] > 0.0
        mid = (s0[0] + s1[0]) / 2.0
        x0 = unit_x(min(UNITS - 1, max(0, int((mid + HX) // L.UNIT_W))))
        fns = [under, under, fascia, slope(x0), slope(x0), fascia]
        for k in range(6):
            a, b = sec[k], sec[(k + 1) % 6]
            ring = [P(*a, s0), P(*b, s0), P(*b, s1), P(*a, s1)]
            if k in (2, 5) and s0[1] > 0.0 and s1[1] > 0.0:
                # the board's inner station carries the soffit's corner
                first = i == 0
                ring.insert(3 if first else 1, P(a[0], 0, ((s1 if first else s0)[0], 0.0)))
            B.face(ring, beam if board and k < 2 else fns[k])
    for s in (st[0], st[-1]):
        for half in ([(-pe, 0), (0.0, 0), (0.0, 1), (-pe, 1)],
                     [(0.0, 0), (pe, 0), (pe, 1), (0.0, 1)]):
            B.face([P(q, up, s) for q, up in half], barge)
    return B


# ==================================================== porches and dormers
def loft(B, fr, sec, d0, d1, sides, front=None, back=None):
    """The (s, z) section *sec*, counter-clockwise from outside, run from
    depth d0 to d1 behind *fr*; an end left None is the caller's."""
    for k, ((a, za), (b, zb)) in enumerate(SB.edges(sec)):
        B.face([fr.P(a, za, d1), fr.P(b, zb, d1), fr.P(b, zb, d0), fr.P(a, za, d0)], sides[k])
    if front:
        B.face([fr.P(*q, d0) for q in sec], front)
    if back:
        B.face([fr.P(*q, d1) for q in reversed(sec)], back)
    return B


def gable_walls(fr, eave, z0, depth, up, sheet, foot, side, item, level):
    """A small gabled wing's walls, closed: its face on *sheet*, its sides on
    *side*, *up* over the soffit line."""
    B = Builder()
    w = fr.L
    blank = uv_patch("blank")
    sec = [(0.0, z0), (w, z0), (w, eave + up), (w / 2.0, eave + w / 2.0 * TAN + up),
           (0.0, eave + up)]
    fn = uv_sheet(fr, sheet, foot)
    hole = build_item(B, fr, *item, ITEM_MODES[level], fn)
    panel(B, fr, sec, hole, fn)
    cheek = uv_depth(fr, side, foot)
    return loft(B, fr, sec, 0.0, depth, [blank, cheek, blank, blank, cheek], back=blank)


def far_wing(fr, name, foot, z0, top, rake, back, side, slope):
    """The last tier's porch or dormer as one solid: walls and roof together,
    the walls leaning out from their foot at *z0* so that the roof keeps its
    eaves and its rake. *top* is the roof's outline from the right eave to
    the left as (s, z, z at the back); the face shows a far sheet."""
    B = Builder()
    w, zt = fr.L, max(z for _s, z, _b in top)
    blank = uv_patch("blank")
    _sheet, ov, _fall = L.FAR_FACES[name]
    face = SB.uv_region(fr, L.FAR_FACE[name], -ov, foot, L.FAR_PPM)
    ring = [(0.0, z0, z0), (w, z0, z0)] + list(top)

    def front(s, z, _b):
        return fr.P(s, z, -rake * (z - z0) / (zt - z0))
    B.face([front(*q) for q in ring], face)
    B.face([fr.P(s, b, back) for s, _z, b in reversed(ring)], blank)
    cheek = uv_depth(fr, side, foot)
    for k, (p, q) in enumerate(SB.edges(ring)):
        fn = blank if k == 0 else cheek if k in (1, len(ring) - 1) else slope
        B.face([fr.P(p[0], p[2], back), fr.P(q[0], q[2], back), front(*q), front(*p)], fn)
    return B


def far_gable(fr, name, foot, z0, eave, over, rake, back, side):
    c, t = fr.L / 2.0, L.SMALL_T
    ze, za = eave - over * TAN + t, eave + c * TAN + t
    return far_wing(fr, name, foot, z0, [(fr.L + over, ze, ze), (c, za, za), (-over, ze, ze)],
                    rake, back, side, uv_small_roof(fr, -rake))


def uv_small_roof(fr, d0):
    """A small gable's sheet: its ridge on the drawn ridge cap, U along it."""
    return lambda co: (L.ROOF_U0 + (-fr.out_of(co) - d0) * PPM, L.ROOF_Y0 + L.ROOF_H
                       - abs(fr.s_of(co) - fr.L / 2.0) / COS * PPM)


def gable_roof(fr, eave, rake, over, back):
    """The chevron slab over a small gable, from *rake* before its face to
    *back* behind it."""
    B = Builder()
    c, pe, t = fr.L / 2.0, fr.L / 2.0 + over, L.SMALL_T

    def z(q, up):
        return eave + (c - abs(q)) * TAN + (t if up else 0.0)

    def barge(co):
        q = abs(fr.s_of(co) - c)
        return ((q / COS + 4.0) * PPM, L.BARGE_Y0 + (co.z - z(q, 0)) / t * L.BARGE_H)

    def edge(co):
        return ((5.0 - fr.out_of(co)) * PPM, L.BARGE_Y0 + (co.z - z(pe, 0)) / t * L.BARGE_H)

    def under(co):
        return ((5.0 - fr.out_of(co)) * PPM,
                L.SOF_Y0 + L.SOF_H * (0.5 + 0.2 * (fr.s_of(co) - c)))
    slope = uv_small_roof(fr, -rake)
    sec = [(-pe, 0), (0.0, 0), (pe, 0), (pe, 1), (0.0, 1), (-pe, 1)]
    loft(B, fr, [(c + q, z(q, up)) for q, up in sec], -rake, back,
         [under, under, edge, slope, slope, edge])
    for half in ([0, 1, 4, 5], [1, 2, 3, 4]):
        pts = [(c + sec[i][0], z(*sec[i])) for i in half]
        B.face([fr.P(*q, -rake) for q in pts], barge)
        B.face([fr.P(*q, back) for q in reversed(pts)], uv_patch("blank"))
    return B


def porch_frame(k):
    xc = unit_x(k) + L.DOOR_S
    return InwardFrame((xc - L.PORCH_W / 2.0, PORCH_Y), (xc + L.PORCH_W / 2.0, PORCH_Y))


def dormer_frame(k):
    xc = unit_x(k) + L.DOOR_S
    y = YF + DORM_IN
    return InwardFrame((xc - L.DORM_W / 2.0, y), (xc + L.DORM_W / 2.0, y))


def yard_dormer_frame(k):
    xc = yard_x(k, YDORM_S)
    y = YR - DORM_IN
    return InwardFrame((xc + L.YDORM_W / 2.0, y), (xc - L.YDORM_W / 2.0, y))


def porch(k, level):
    fr = porch_frame(k)
    if level == 3:
        return [far_gable(fr, "porch", 0.0, 0.0, L.PORCH_EAVE, PORCH_OV, PORCH_RAKE,
                          PORCH_BACK, L.PSIDE)]
    return [gable_walls(fr, L.PORCH_EAVE, 0.0, YF - PORCH_Y + 0.10, 0.08, L.PORCH, 0.0,
                        L.PSIDE, ("door_front", L.PORCH_W / 2.0, L.Z_FLOOR), level),
            gable_roof(fr, L.PORCH_EAVE, PORCH_RAKE, PORCH_OV, PORCH_BACK)]


def dormer(k, level):
    fr = dormer_frame(k)
    item = ("win_dormer", L.DORM_W / 2.0, L.DORM_SILL)
    if level == 3:
        return [far_gable(fr, "dormer", L.Z_DORM, Z_BURIED, L.DORM_EAVE, DORM_OV, DORM_RAKE,
                          DORM_BACK, L.CHEEK)]
    return [gable_walls(fr, L.DORM_EAVE, Z_BURIED, DORM_DEEP, 0.08, L.DORM, L.Z_DORM, L.CHEEK,
                        item, level),
            gable_roof(fr, L.DORM_EAVE, DORM_RAKE, DORM_OV, DORM_BACK)]


def yard_dormer(k, level):
    """The yard's wide dormer under a low shed roof that dies into the main
    slope; on the last tier one solid."""
    fr = yard_dormer_frame(k)
    w, zs, t = fr.L, L.YDORM_EAVE, L.YDORM_TAN
    blank = uv_patch("blank")
    fn, cheek = uv_sheet(fr, L.YDORM, L.Z_DORM), uv_depth(fr, L.CHEEK, L.Z_DORM)

    def slope(co):
        return (L.ROOF_U0 + fr.s_of(co) * PPM,
                L.ROOF_Y0 + 4.0 + (YDORM_RAKE - fr.out_of(co)) * PPM)

    if level == 3:
        z0, z1 = zs - t * YDORM_RAKE + L.SMALL_T, zs + t * YDORM_BACK + L.SMALL_T
        return [far_wing(fr, "ydormer", L.Z_DORM, Z_BURIED,
                         [(w + YDORM_OV, z0, z1), (-YDORM_OV, z0, z1)], YDORM_RAKE, YDORM_BACK,
                         L.CHEEK, slope)]
    W, up, back = Builder(), 0.08, YDORM_DEEP
    zb = zs + up + t * back
    hole = build_item(W, fr, "win_ydormer", w / 2.0, L.DORM_SILL, ITEM_MODES[level], fn)
    panel(W, fr, rect_poly((0.0, w, Z_BURIED, zs + up)), hole, fn)
    for s in (0.0, w):
        W.face([fr.P(s, Z_BURIED, back), fr.P(s, Z_BURIED), fr.P(s, zs + up), fr.P(s, zb, back)],
               cheek)
    for ring in (((zs + up, 0.0), (zb, back)), ((Z_BURIED, 0.0), (Z_BURIED, back)),
                 ((Z_BURIED, back), (zb, back))):
        (za, da), (zc, dc) = ring
        W.face([fr.P(0.0, za, da), fr.P(w, za, da), fr.P(w, zc, dc), fr.P(0.0, zc, dc)], blank)
    B = Builder()
    o = YDORM_OV

    def z(d, up):
        return zs + t * d + (L.SMALL_T if up else 0.0)

    def front(co):
        return ((fr.s_of(co) + 2.0) * PPM, L.BARGE_Y0 + (co.z - z(-YDORM_RAKE, 0))
                / L.SMALL_T * L.BARGE_H)

    def side(co):
        d = -fr.out_of(co)
        return ((d + 4.0) * PPM, L.BARGE_Y0 + (co.z - z(d, 0)) / L.SMALL_T * L.BARGE_H)

    def under(co):
        return ((fr.s_of(co) + 2.0) * PPM, L.SOF_Y0 + L.SOF_H * 0.5)
    d0, d1 = -YDORM_RAKE, YDORM_BACK
    c = [(-o, d0), (w + o, d0), (w + o, d1), (-o, d1)]
    lo = [fr.P(s, z(d, 0), d) for s, d in c]
    hi = [fr.P(s, z(d, 1), d) for s, d in c]
    B.face(hi, slope)
    B.face(lo[::-1], under)
    for k, f in enumerate((front, side, blank, side)):
        j = (k + 1) % 4
        B.face([lo[k], lo[j], hi[j], hi[k]], f)
    return [W, B]


# ============================================================== small solids
def extrude(fr, s0, s1, profile, fns, ends):
    """A (distance out, z) *profile* off *fr*, up the wall side and down the
    far side, extruded from s0 to s1. *ends*: one UV function or two."""
    B = Builder()
    first, last = ends if isinstance(ends, tuple) else (ends, ends)
    for k, (q, r) in enumerate(SB.edges(profile)):
        B.face([fr.P(s0, q[1], -q[0]), fr.P(s0, r[1], -r[0]), fr.P(s1, r[1], -r[0]),
                fr.P(s1, q[1], -q[0])], fns[k])
    B.face([fr.P(s0, z, -d) for d, z in reversed(profile)], first)
    B.face([fr.P(s1, z, -d) for d, z in profile], last)
    return B


def plank(a, b, c, d, lift, fn):
    """The board a, b, c, d (counter-clockwise from its face) as a nearly
    flat tetrahedron, a and c moved by the vector *lift*: the whole board
    from its front and from its back for four triangles."""
    a, c = (tuple(p + o for p, o in zip(q, lift)) for q in (a, c))
    a, b, c, d = (tuple(q) for q in (a, b, c, d))
    B = Builder()
    for tri in ((a, b, c), (c, d, a), (b, a, d), (d, c, b)):
        B.face(tri, fn)
    return B


def bay_window(k, level):
    """The canted bay window, hung on the street wall under a hipped lid of
    the roof's sheet; from LOD2 one solid, its lid flush."""
    fr = InwardFrame(*FRONT)
    sc = k * L.UNIT_W + L.BAY_S
    hw, hf, out = L.BAY_W / 2.0, L.BAY_FRONT / 2.0, L.BAY_OUT
    z0, z1 = L.BAY_Z
    blank, sill = uv_patch("blank"), uv_patch("sill")

    def lid(co):
        return (L.ROOF_U0 + (fr.s_of(co) - sc + 2.0) * PPM,
                L.ROOF_Y0 + 4.0 + (out + BAY_LIP - fr.out_of(co)) / COS * PPM)
    B = Builder()
    joined = level < UNIONED
    b = -0.05 if joined else LEAN_GAP
    plan = [(sc - hw, 0.0 if joined else b), (sc - hf, out), (sc + hf, out),
            (sc + hw, 0.0 if joined else b)]
    for (sa, oa), (sb, ob), name in zip(plan, plan[1:], ("bay_side", "bay_front", "bay_side")):
        p0, p1 = fr.P(sa, 0.0, -oa)[:2], fr.P(sb, 0.0, -ob)[:2]
        f = InwardFrame(p0, p1)
        rect, kind, s, z, foot = L.BAKED[name]
        fn = uv_sheet(f, rect, foot)
        hole = build_item(B, f, kind, s, z, BAY_MODES[level], fn, BAY_REVEAL)
        panel(B, f, rect_poly((0.0, f.L, z0, z1)), hole, fn)
    if not joined:
        top = [fr.P(s, z1, -o) for s, o in plan]
        low = [fr.P(s, z0, -o) for s, o in plan]
        t0, t1 = (fr.P(sc + e * (hw - BAY_HIP), BAY_ROOF[2], -b) for e in (-1, 1))
        B.face(low[::-1], sill)
        B.face([low[3], low[0], top[0], t0, t1, top[3]], blank)
        B.face([top[1], top[2], t1, t0], lid)
        B.face([top[0], top[1], t0], lid)
        B.face([top[2], top[3], t1], lid)
        return [B]
    full = [(plan[0][0], b)] + plan + [(plan[3][0], b)]
    for (sa, oa), (sb, ob) in ((full[0], full[1]), (full[4], full[5]), (full[5], full[0])):
        B.face([fr.P(sa, z0, -oa), fr.P(sb, z0, -ob), fr.P(sb, z1, -ob), fr.P(sa, z1, -oa)], blank)
    B.face([fr.P(s, z1, -o) for s, o in full], blank)
    B.face([fr.P(s, z0, -o) for s, o in reversed(full)], sill)
    R = Builder()
    g = BAY_LIP
    ring = [(sc - hw - g, b), (sc - hw - g, 0.0), (sc - hf - g / 2, out + g),
            (sc + hf + g / 2, out + g), (sc + hw + g, 0.0), (sc + hw + g, b)]
    zl, ze, zt = BAY_ROOF
    lo = [fr.P(s, zl, -o) for s, o in ring]
    hi = [fr.P(s, ze, -o) for s, o in ring]
    t0, t1 = (fr.P(sc + e * (hw - BAY_HIP), zt, -b) for e in (-1, 1))
    beam = uv_patch("beam")
    R.face(lo[::-1], beam)
    for i in range(5):
        R.face([lo[i], lo[i + 1], hi[i + 1], hi[i]], beam)
    R.face([lo[5], lo[0], hi[0], t0, t1, hi[5]], blank)
    R.face([hi[2], hi[3], t1, t0], lid)
    for tri in ([hi[0], hi[1], t0], [hi[1], hi[2], t0], [hi[3], hi[4], t1], [hi[4], hi[5], t1]):
        R.face(tri, lid)
    return [B, R]


def step(k, level):
    """The front step, one 0.15 m riser under the threshold."""
    fr = porch_frame(k)
    b = -0.05 if level < UNIONED else LEAN_GAP
    c, tread = fr.L / 2.0, uv_patch("tread")
    side = uv_wall(fr, 100.0)
    return extrude(fr, c - STEP_W / 2.0, c + STEP_W / 2.0,
                   [(b, 0.0), (b, STEP_Z), (STEP_OUT, STEP_Z), (STEP_OUT, 0.0)],
                   [uv_patch("blank"), tread, side, uv_patch("blank")], side)


def store_top(out, up=0.0):
    return L.STORE_TOP - STORE_FALL * out + up


def store(k, level):
    """The store on the party line: a lean-to on the yard wall, its door in
    the side that faces the terrace."""
    fr = InwardFrame(*REAR)
    s0, s1 = (k * L.UNIT_W + s for s in STORE_S)
    joined = level < UNIONED
    b, o = (-0.05 if joined else LEAN_GAP), L.STORE_OUT
    up = 0.06 if joined else STORE_T
    blank = uv_patch("blank")

    def lid(co):
        return (L.ROOF_U0 + (fr.s_of(co) - s0 + 1.0) * PPM,
                L.ROOF_Y0 + 4.0 + (o + STORE_OV - fr.out_of(co)) * PPM)
    B = Builder()
    side = InwardFrame(fr.P(s1, 0.0, -o)[:2], fr.P(s1, 0.0, -b)[:2])
    fn = uv_sheet(side, L.STORE, 0.0)
    _r, kind, s, z, _f = L.BAKED["store"]
    hole = build_item(B, side, kind, s, z, ITEM_MODES[level], fn)
    panel(B, side, [(0.0, 0.0), (side.L, 0.0), (side.L, store_top(b, up)),
                    (0.0, store_top(o, up))], hole, fn)
    # the garden face ends in a corner board where the door's side starts
    B.face([fr.P(s0, 0.0, -o), fr.P(s1, 0.0, -o), fr.P(s1, store_top(o, up), -o),
            fr.P(s0, store_top(o, up), -o)], uv_wall(fr, L.WALL_W, s1))
    far = InwardFrame(fr.P(s0, 0.0, -b)[:2], fr.P(s0, 0.0, -o)[:2])
    B.face([fr.P(s0, 0.0, -b), fr.P(s0, 0.0, -o), fr.P(s0, store_top(o, up), -o),
            fr.P(s0, store_top(b, up), -b)], uv_wall(far, 60.0))
    B.face([fr.P(s1, 0.0, -b), fr.P(s0, 0.0, -b), fr.P(s0, store_top(b, up), -b),
            fr.P(s1, store_top(b, up), -b)], blank)
    B.face([fr.P(s0, store_top(o, up), -o), fr.P(s1, store_top(o, up), -o),
            fr.P(s1, store_top(b, up), -b), fr.P(s0, store_top(b, up), -b)],
           blank if joined else lid)
    B.face([fr.P(s0, 0.0, -b), fr.P(s1, 0.0, -b), fr.P(s1, 0.0, -o), fr.P(s0, 0.0, -o)], blank)
    if not joined:
        return [B]
    oo, t = o + STORE_OV, STORE_T
    beam = uv_patch("beam")
    g0, g1 = s0 - 0.04, s1 + STORE_OV
    return [B, extrude(fr, g0, g1, [(b, store_top(b)), (b, store_top(b, t)),
                                    (oo, store_top(oo, t)), (oo, store_top(oo))],
                       [blank, lid, beam, beam], beam)]


def uv_deck(fr, s0):
    dx, dy, dw, dh = L.DECK
    w = DECK_S[1] - DECK_S[0]
    return lambda co: (dx + (fr.s_of(co) - s0) / w * dw,
                       dy + (fr.out_of(co) + 0.05) / 2.6 * dh)


def deck(k, level):
    fr = InwardFrame(*REAR)
    joined = level < UNIONED
    s0, s1 = (k * L.UNIT_W + s for s in DECK_S)
    b = -0.05 if joined else LEAN_GAP
    boards = uv_deck(fr, s0)
    s0 += -0.05 if joined else LEAN_GAP
    if level == 3:
        z = DECK_Z - 0.05
        return [plank(fr.P(s0, z, -DECK_OUT), fr.P(s1, z, -DECK_OUT), fr.P(s1, z, -b),
                      fr.P(s0, z, -b), (0.0, 0.0, 0.05), boards)]
    blank = uv_patch("blank")
    out = [extrude(fr, s0, s1, [(b, 0.0), (b, DECK_Z), (DECK_OUT, DECK_Z), (DECK_OUT, 0.0)],
                   [blank, boards, uv_edge, blank], uv_edge)]
    if joined:
        sc = k * L.UNIT_W + L.REAR_UNIT[0][1]
        d = DECK_OUT - 0.05
        out.append(extrude(fr, sc - YSTEP_W / 2.0, sc + YSTEP_W / 2.0,
                           [(d, 0.0), (d, YSTEP_Z), (YSTEP_OUT, YSTEP_Z), (YSTEP_OUT, 0.0)],
                           [blank, boards, uv_edge, blank], uv_edge))
    return out


def screens():
    """(s, distance out it starts at) for each: beyond every store, and whole
    at the row's far end."""
    return [(k * L.UNIT_W + SCREEN_S, L.STORE_OUT) for k in range(UNITS)] \
        + [(UNITS * L.UNIT_W - SCREEN_S, 0.0)]


def screen(s, d0, level):
    """A board screen out to YARD_Y."""
    fr = InwardFrame(*REAR)
    d0 += -0.05 if level < UNIONED else LEAN_GAP
    d1, r = YARD_Y - YR, SCREEN_T / 2.0

    def boards(co):
        # the long one shows its boards at the drawing's pitch, twice over
        x, y, w, _h = L.SCREEN
        u = (d1 - fr.out_of(co)) / (d1 - d0)
        return (x + u * (w - 1.0), y + co.z * PPM)
    cap = uv_patch("timber")
    plan = [(s + r, d0), (s + r, d1), (s - r, d1), (s - r, d0)]
    if level == 3:
        return plank(fr.P(s - r, 0.0, -d0), fr.P(s - r, 0.0, -d1), fr.P(s - r, SCREEN_H, -d1),
                     fr.P(s - r, SCREEN_H, -d0), tuple(2.0 * r * c for c in fr.t), boards)
    ring = [fr.P(a, 0.0, -d)[:2] for a, d in plan][::-1]
    return SB.prism(Builder(), ring, 0.0, SCREEN_H, boards, cap, cap)


def chimney(xc, level):
    """A brick stack, open round its flue, with a sheet crown to LOD2; from
    there the flue narrows to a point."""
    x0, x1 = xc - CHIMNEY_W / 2.0, xc + CHIMNEY_W / 2.0
    y0 = YC + 0.06
    y1, zt = y0 + CHIMNEY_D, RIDGE + CHIMNEY_UP
    zb = soffit(y1) + 0.10
    bx, by, bw, bh = L.BRICK

    def brick(along_x):
        def f(co):
            u = (co.x - x0 if along_x else co.y - y0) * PPM
            return (bx + 1.0 + u, by + bh - 6.0 - (zt - co.z) * PPM)
        return f
    crown, soot = uv_patch("crown"), uv_patch("flue")
    B = Builder()
    g, h = CROWN
    w = FLUE_WALL

    def ring(d, z):
        return [(x0 - d, y0 - d, z), (x1 + d, y0 - d, z), (x1 + d, y1 + d, z), (x0 - d, y1 + d, z)]
    rings = [(ring(0, zb), None), (ring(0, zt - h), "brick"), (ring(g, zt - h), crown),
             (ring(g, zt), crown), (ring(-w, zt), crown), (ring(-w, zt - FLUE_DEPTH), soot)]
    if level == 2:
        rings = rings[:5]
    if level == 3:
        rings = [rings[0], (ring(0, zt), "brick"), rings[4]]
    B.face(rings[0][0][::-1], uv_patch("blank"))
    if level == 3:
        # a three-sided flue in the same rim
        (rim, _), (hole, _) = rings[1:]
        a, b, c, d = hole
        e = tuple((p + q) / 2.0 for p, q in zip(c, d))
        rings[2] = ([a, b, e], None)
        for tri in ([0, 1, "b"], [0, "b", "a"], [1, 2, "b"], [2, "e", "b"], [2, 3, "e"],
                    [3, "a", "e"], [3, 0, "a"]):
            B.face([rim[i] if isinstance(i, int) else {"a": a, "b": b, "e": e}[i] for i in tri],
                   crown)
    for (lo, _), (hi, fn) in zip(rings, rings[1:2] if level == 3 else rings[1:]):
        for k in range(4):
            j = (k + 1) % 4
            B.face([lo[k], lo[j], hi[j], hi[k]], brick(k % 2 == 0) if fn == "brick" else fn)
    if level > 1:
        foot = (xc, (y0 + y1) / 2.0, zt - FLUE_DEPTH)
        for k in range(len(rings[-1][0])):
            B.face([rings[-1][0][k], rings[-1][0][(k + 1) % len(rings[-1][0])], foot], soot)
    else:
        B.face(rings[-1][0], soot)
    return B


def far_pipes():
    """The downpipes past LOD1: straight, three-sided, and separate from the
    soffit they hang under, whose lowest point over them is 0.19 m out."""
    return [DP.solid(DP.Pipe(*ENDS[side], s, lambda _o: Z_EAVE - 0.19 * TAN - DP.BURY - 0.01),
                     3, False, L.PIPE_STRIP, L.ATLAS) for side, s in PIPES]


def far_walk():
    """The walkway on the last tier, as a plank."""
    y0, y1 = L.PIPE_STRIP
    w = WALKWAY
    return plank(*[w.eave.point(s, o, w.z_top - RS.WALK_T) for s, o in (
        (w.s0, w.out_lo), (w.s1, w.out_lo), (w.s1, w.out_hi), (w.s0, w.out_hi))],
        (0.0, 0.0, RS.WALK_T), SB.uv_patch((0.0, y0, 64.0, y1 - y0)))


# =================================================================== assembly
def build_lod(level):
    joined, loose = [roof_slab(level)], []
    joined += [chimney(x, level) for x in CHIMNEYS]
    near = joined if level < UNIONED else loose
    for k in range(UNITS):
        joined += porch(k, level) + dormer(k, level) + yard_dormer(k, level)
        near += store(k, level) + deck(k, level)
        if level < 3:
            near += bay_window(k, level) + [step(k, level)]
    near += [screen(s, d, level) for s, d in screens()]

    paint = RS.Paint(L.ATLAS, strip=L.PIPE_STRIP)
    for B in joined:
        bmesh.ops.recalc_face_normals(B.bm, faces=B.bm.faces[:])
    parts = [(B, "tmp_part%d" % i) for i, B in enumerate(joined)]
    if level < 2:
        parts += DP.solids(DOWNPIPES, *DP.MODES[level], L.PIPE_STRIP, L.ATLAS)
    elif level == 2:
        loose += far_pipes()
    else:
        loose.append(far_walk())
    for B in loose:                     # these keep the winding they have here
        bmesh.ops.recalc_face_normals(B.bm, faces=B.bm.faces[:])
    # without its brackets and posts the roof's kit stands clear of the sheet
    roof_kit = RS.solids([ROOF_LADDER, WALKWAY], level, paint, modes=KIT_MODES)
    parts += roof_kit if level == 0 else []
    obj = union(to_object(body(level), "tmp_body"),
                [to_object(B, name) for B, name in parts], snap=asset_build.SNAP)
    obj.name = "{}_LOD{}".format(ASSET, level)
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
    pieces = [(B, "part%d" % i) for i, B in enumerate(loose)]
    pieces += RS.solids([WALL_LADDER], level, paint, modes=KIT_MODES)
    if level:
        # append() keeps each solid's winding, and the roof ladder's bars
        # leave theirs to the union
        for M, _name in roof_kit:
            bmesh.ops.recalc_face_normals(M.bm, faces=M.bm.faces[:])
        pieces += roof_kit
    x, y, w, h = L.PATCHES["flash"]
    pieces += RS.snow_guards(GUARDS, GUARD_MODES[level],
                             RS.Paint(L.ATLAS, patch=(x + w / 2.0, y + h / 2.0)), GUARD_UP)
    return RS.append(obj, pieces, check=True)


# ===================================================================== checks
# What this row stands in for on its plots: every front door within DOOR_TOL
# of these exported (x, z), and the plan bounds inside PLAN, about the pivot.
DOOR_AT = [(-11.16 + 7.5 * k, 7.12) for k in range(UNITS)]
DOOR_TOL = 0.30
PLAN = (15.69, 7.72)


def plan_box():
    """The plan bounds the parts give, (x0, x1, y0, y1) in the build frame."""
    x1 = HX + RAKE
    front = max(-PORCH_Y + max(PORCH_RAKE, STEP_OUT), -YF + EAVE)
    back = max(YARD_Y, YR + max(YSTEP_OUT, L.STORE_OUT + STORE_OV,
                                EAVE + RS.EAVE_CLEAR + RS.RAIL_D))
    return -x1, x1, -front, back


def door_offsets():
    """Each front door's (dx, dz) from DOOR_AT, about the pivot."""
    x0, x1, y0, y1 = plan_box()
    px, py = (x0 + x1) / 2.0, (y0 + y1) / 2.0
    return [(unit_x(k) + L.DOOR_S - px - tx, -(PORCH_Y - py) - tz)
            for k, (tx, tz) in enumerate(DOOR_AT)]


def roof_top(d):
    """The main sheet's height *d* behind either eave wall's face."""
    return Z_EAVE + d * TAN + ROOF_T


def check_layout():
    """The constraints that are invisible in the numbers and plain once
    rendered; a list of what is wrong."""
    bad = []
    x0, x1, y0, y1 = plan_box()
    if (x1 - x0) / 2.0 > PLAN[0] or (y1 - y0) / 2.0 > PLAN[1]:
        bad.append("the plan %.3f x %.3f leaves its limit" % (x1 - x0, y1 - y0))
    for i, (dx, dz) in enumerate(door_offsets()):
        if max(abs(dx), abs(dz)) > DOOR_TOL:
            bad.append("front door %d is off by (%.3f, %.3f)" % (i + 1, dx, dz))
    if abs((HALF + EAVE) / COS * PPM - L.ROOF_H) > 1:
        bad.append("the slope does not fit the roof sheet")
    # a dormer's walls end inside the main roof, or they leave a sealed pocket
    for name, ridge, y in (
            ("street", L.DORM_EAVE + L.DORM_W / 2.0 * TAN + 0.08, YF + DORM_IN + DORM_DEEP),
            ("yard", L.YDORM_EAVE + 0.08 + L.YDORM_TAN * YDORM_DEEP,
             YR - DORM_IN - YDORM_DEEP)):
        if ridge > soffit(y) + ROOF_T:
            bad.append("the %s dormers' walls stop short of the main roof" % name)
    # porch and dormer: two forms, with a strip of the main roof between them
    ridge = L.PORCH_EAVE + L.PORCH_W / 2.0 * TAN + L.SMALL_T
    meet = (ridge - roof_top(0.0)) / TAN
    if not 0.0 < meet < DORM_IN - 0.20:
        bad.append("the porch's ridge ends %.2f m behind the wall" % meet)
    casing = L.DORM_SILL - L.OPENINGS["win_dormer"][3]
    if casing < roof_top(DORM_IN) + 0.03 or casing < ridge + 0.20:
        bad.append("a dormer's sill sits in the roof under it")
    if L.DORM_SILL - L.Z_STOREY > 1.4:
        bad.append("a dormer's sill is over 1.4 m")
    if PORCH_Y + PORCH_BACK < YF or ridge > roof_top(PORCH_Y + PORCH_BACK - YF):
        bad.append("the porch roof's end shows over the main roof")
    for name, eave, w, back, run in (
            ("street", L.DORM_EAVE, L.DORM_W / 2.0 * TAN, DORM_BACK, 0.0),
            ("yard", L.YDORM_EAVE, 0.0, YDORM_BACK, L.YDORM_TAN)):
        top = eave + w + L.SMALL_T + run * back
        if top > roof_top(DORM_IN + back) - 0.02:
            bad.append("the %s dormer roof's end shows over the main roof" % name)
        if top > RIDGE - 0.5:
            bad.append("the %s dormer reaches the main ridge" % name)
    if DORM_IN + YDORM_BACK > -WALK_OUT - RS.WALK_W:
        bad.append("a yard dormer reaches the walkway")
    if not roof_top(DORM_IN) - ROOF_T < Z_BURIED + 0.05 < roof_top(DORM_IN):
        bad.append("the dormer walls' feet are not inside the roof")
    under = L.PORCH_EAVE - PORCH_OV * TAN
    if BAY_ROOF[2] > under and L.BAY_S + L.BAY_W / 2.0 + BAY_LIP > \
            L.DOOR_S - L.PORCH_W / 2.0 - PORCH_OV:
        bad.append("the bay window's lid meets the porch roof")
    if store_top(-0.05, STORE_T) > Z_EAVE - EAVE * TAN:
        bad.append("the store's roof meets the eave")
    floor = RIDGE + CHIMNEY_UP - FLUE_DEPTH
    if floor < RIDGE - (0.06 + FLUE_WALL) * TAN + 0.05:
        bad.append("the flues' floor is down in the roof")
    # openings: clear of each other, the party lines and the belt
    porch_s = (L.DOOR_S - L.PORCH_W / 2.0, L.DOOR_S + L.PORCH_W / 2.0)
    bay_s = (L.BAY_S - L.BAY_W / 2.0, L.BAY_S + L.BAY_W / 2.0)
    solids = {"front": [("porch",) + porch_s, ("bay window",) + bay_s],
              "rear": [("store",) + STORE_S]}
    for side, unit in (("front", L.FRONT_UNIT), ("rear", L.REAR_UNIT)):
        rects = [(k, item_rects(k, s, z)[0]) for k, s, z in unit]
        rects += [(n, (a, b, 0.0, 3.0)) for n, a, b in solids[side]]
        for i, (ka, a) in enumerate(rects):
            if ka != "store" and (a[0] < 0.4 or a[1] > L.UNIT_W - 0.4):
                bad.append("%s: %s at %.2f crowds a party line" % (side, ka, a[0]))
            for kb, b in rects[i + 1:]:
                if overlap(a, b, 0.15):
                    bad.append("%s: %s and %s crowd" % (side, ka, kb))
    for k, s, z in L.REAR_UNIT:
        r = item_rects(k, s, z)[0]
        if r[0] < DECK_S[0] or r[1] > DECK_S[1]:
            bad.append("the terrace misses the %s" % k)
    # pipes and the ladder, along each wall
    walls = {side: [] for side in ENDS}
    for k in range(UNITS):
        for side, unit in (("front", L.FRONT_UNIT), ("rear", L.REAR_UNIT)):
            a = k * L.UNIT_W
            walls[side] += [(i,) + tuple(a + q for q in item_rects(i, s, z)[0][:2])
                            for i, s, z in unit]
            walls[side] += [(n, a + p, a + q, 0.20) for n, p, q in solids[side]]
        walls["rear"].append(("terrace", a + DECK_S[0], a + DECK_S[1], 0.10))
    walls["rear"] += [("screen", s - SCREEN_T / 2.0, s + SCREEN_T / 2.0, 0.10)
                      for s, _d in screens()]
    for (side, s), pipe in zip(PIPES, DOWNPIPES):
        bad += DP.problems(pipe, "the %s downpipe at %.2f" % (side, s), walls[side])
    pipes = [("downpipe", s - DP.A, s + DP.A) for side, s in PIPES if side == "rear"]
    dormers = [("dormer", k * L.UNIT_W + YDORM_S - L.YDORM_W / 2.0 - YDORM_OV,
                k * L.UNIT_W + YDORM_S + L.YDORM_W / 2.0 + YDORM_OV) for k in range(UNITS)]
    bad += RS.problems(WALL_LADDER, "the wall ladder", walls["rear"] + pipes + dormers)
    return bad


def build_all():
    stats = BUILD.build_all(check_layout, build_lod)
    stats["door_offsets"] = [tuple(round(v, 4) for v in d) for d in door_offsets()]
    return stats


# ====================================================================== facts
HEADROOM = 1.6


def upper_area():
    """The upper floor's area where the roof is HEADROOM or more over it: a
    strip along the ridge, and what the dormers add between their faces and
    that strip's edge. Both dormers' ceilings are higher than that whole."""
    edge = (L.Z_STOREY + HEADROOM - Z_EAVE) / TAN
    return (2.0 * HX * (YR - YF - 2.0 * edge)
            + UNITS * (L.DORM_W + L.YDORM_W) * (edge - DORM_IN))


def facts():
    """The sidecar's per-asset half, in the build frame. The footprint is the
    walls at the ground, porches and stores included; the hung bay windows,
    steps, terraces and screens are left out, and the stores are no storey's
    floor."""
    doors, outline = [], [(-HX, YR), (-HX, YF)]
    for k in range(UNITS):
        fr = porch_frame(k)
        a, b = fr.P(0.0, 0.0)[:2], fr.P(fr.L, 0.0)[:2]
        outline += [(a[0], YF), a, b, (b[0], YF)]
        doors.append(model_facts.wall_door(
            "unit_%d" % (k + 1), "entrance", a, b, fr.L / 2.0, L.Z_FLOOR,
            *L.OPENINGS["door_front"][:2], main=k == 2))
    outline += [(HX, YF), (HX, YR)]
    y1 = YR + L.STORE_OUT
    stores = []
    for j in range(UNITS):                  # from the yard's left, so unit 4 first
        k = UNITS - j
        x0, x1 = (yard_x(j, s) for s in STORE_S)
        outline += [(x0, YR), (x0, y1), (x1, y1), (x1, YR)]
        doors.insert(UNITS, model_facts.wall_door(
            "unit_%d_yard" % k, "service", *REAR, j * L.UNIT_W + L.REAR_UNIT[0][1], L.Z_FLOOR,
            *L.OPENINGS["door_yard"][:2]))
        stores.insert(0, model_facts.wall_door(
            "unit_%d_store" % k, "store", (x1, y1), (x1, YR), L.STORE_OUT - L.STORE_DOOR,
            L.Z_FLOOR, *L.OPENINGS["door_store"][:2]))
    ground = 2.0 * HX * (YR - YF) + UNITS * L.PORCH_W * (YF - PORCH_Y)
    return {
        "hero": False,
        "dwellings": UNITS,
        "footprint": outline,
        "storeys": [(L.Z_FLOOR, ground), (L.Z_STOREY, upper_area())],
        "doors": doors + stores,
    }


def render_views(out_dir, level=0, res=(1600, 1000)):
    """The working views CLAUDE.md asks for before export, and more at eye
    level and at the joins; not committed."""
    return SB.render_views(BUILD, out_dir, level, res, figures=((1.6, -8.4), (-8.4, 8.6)), views=(
        SB.AERIAL, SB.AERIAL_REAR,
        SB.look("eye_front", (11.0, -19.0, 1.7), (0.5, -5.0, 3.4)),
        SB.look("eye_yard", (-10.0, 18.0, 1.7), (-1.0, 3.0, 3.0)),
        SB.look("entrance", (8.4, -13.0, 1.7), (3.4, -6.0, 2.9)),
        SB.look("valley", (8.0, -13.0, 8.5), (3.6, -5.6, 4.6)),
        SB.look("yard_near", (-5.0, 14.0, 5.0), (0.0, 3.9, 2.4))))


if __name__ == "__main__":
    BUILD.main(build_all, facts)
