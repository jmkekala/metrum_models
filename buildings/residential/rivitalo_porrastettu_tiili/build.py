# SPDX-License-Identifier: GPL-3.0-or-later

"""Deterministic rebuild of rivitalo_porrastettu_tiili, all four LOD tiers.

    python3 facade_atlas.py export                 # the textures, first
    blender --background source.blend --python build.py

A Finnish terrace of the 1990s: six two-storey dwellings in three pairs, the
middle pair standing 0.52 m further out on both sides and 0.3 m taller at the
eaves, so three separate gable roofs step along the row. Light brick, a white
boarded band under the eaves that widens into the white gables, white windows
with glazing bars, a small sheet canopy on two props at each front door, and
on the yard side a deck, a pergola and board screens for every dwelling.

Closed solids joined by Blender's exact boolean: three wall prisms, the outer
two running a little way into the middle one, whose end walls stand over the
lower roofs; three chevron roof slabs; canopies, landings, decks, chimneys,
downpipes and the roof kit. Thin timber (props, pergolas) is separate closed
solids that touch nothing, added after the union, and from LOD2 so are the
canopies, decks and screens, which then cut nothing in the walls. Every
number shared with the atlas is imported from facade_atlas.py.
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
# Front (the street) faces -Y; the ridges run along X.
TAN = 0.40                        # 1:2.5
COS = 1.0 / math.sqrt(1.0 + TAN * TAN)
EAVE, RAKE = 0.45, 0.35
ROOF_T = L.FASC_H / PPM           # the slab's vertical thickness
INTO = 0.12                       # how far the walls run up into the slab
LAP = 0.10                        # how far an outer pair runs into the middle
BARGE_T = 0.07                    # the barge boards' thickness, and how far
BARGE_DROP = (0.08, 0.08, 0.0, 0.0)          # they hang under the soffit
LEAN_GAP = 0.003                  # between separate solids and what they serve
UNIONED = 2                       # tiers below this union canopies and yards


class Pair:
    """Two dwellings under one roof: x0..x1, the street and yard faces, the
    soffit's height on the wall, and which end runs into the middle pair."""

    def __init__(self, name, x0, x1, yf, yr, z_eave, joins=0):
        self.name, self.x0, self.x1, self.yf, self.yr = name, x0, x1, yf, yr
        self.z, self.joins = z_eave, joins
        self.a = x0 - (LAP if joins < 0 else 0.0)       # as built
        self.b = x1 + (LAP if joins > 0 else 0.0)
        self.yc, self.half = (yf + yr) / 2.0, (yr - yf) / 2.0
        self.front = ((x0, yf), (x1, yf))
        self.rear = ((x1, yr), (x0, yr))
        self.apex = z_eave + self.half * TAN            # the soffit's
        self.ridge = self.apex + ROOF_T

    def soffit(self, y):
        return self.apex - abs(y - self.yc) * TAN

    def eave(self, side):
        return RS.Eave(*getattr(self, side), self.z, EAVE, self.z - EAVE * TAN + ROOF_T, TAN)


WEST = Pair("west", -18.0, -6.0, -5.25, 3.75, 5.90, joins=1)
MID = Pair("middle", -6.0, 6.0, -5.77, 4.23, 6.20)
EAST = Pair("east", 6.0, 18.0, -5.25, 3.75, 5.90, joins=-1)
PAIRS = (WEST, MID, EAST)
PAIR_W = 2.0 * L.UNIT_W

# The canopy over each front door: a sheet slab falling outward, its edge
# CANOPY_OUT off the wall, on two slim props that stand on the landing.
CANOPY_W, CANOPY_OUT, CANOPY_T = 1.70, 1.00, 0.10
CANOPY_Z, CANOPY_FALL = 2.92, 0.20                # its top at the wall
PROP, PROP_OUT, PROP_X = 0.07, 0.60, 0.74
SILL_DROP = 0.02                                  # landings under the doors' sills
LANDING_W = 1.90
LANDING = [(-0.05, 0.0), (-0.05, L.Z_FLOOR - SILL_DROP), (0.68, L.Z_FLOOR - SILL_DROP),
           (0.68, 0.14), (0.98, 0.14), (0.98, 0.0)]    # (out from the wall, z)

# The yard: a deck, its step, a pergola over it and a screen on every party
# line and at both ends, all reaching YARD_Y at most.
YARD_Y = 6.77
SCREEN_H, SCREEN_T, SCREEN_IN = 1.80, 0.08, 0.06
DECK_S, DECK_OUT, DECK_Z = (0.70, 4.90), 2.00, L.Z_FLOOR - SILL_DROP
STEP_W, STEP_OUT, STEP_Z = 1.40, 2.32, 0.14
PERG_BEAM_Z, PERG_BEAM_T, PERG_BEAM_H = 2.56, 0.08, 0.16   # its top, breadth, height
PERG_BEAM_OUT, PERG_RAFTER_H, PERG_RAFTER_W = 1.80, 0.12, 0.05
PERG_OUT = 2.05
PERG_POST = 0.10
RAFTERS = (8, 8, 4, 0)            # per tier; the last keeps the beam alone

# One chimney a pair, on the party line, on the yard slope against the ridge.
CHIMNEY_W, CHIMNEY_D, CHIMNEY_UP = 0.90, 0.62, 1.00
FLUE_WALL, FLUE_DEPTH, CROWN = 0.12, 0.95, (0.04, 0.12)
FLASH = (0.03, 0.13)              # upstand of a lower roof on the wall over it

# ---------------------------------------------------------------- rainwater
# Street and yard: the outer pairs' pipes at the row's ends; the middle pair's
# on its party line in front and at its corner behind.
PIPE_END = 0.32
PIPES = [("west", "front", PIPE_END), ("middle", "front", L.UNIT_W),
         ("east", "front", PAIR_W - PIPE_END), ("east", "rear", PIPE_END),
         ("middle", "rear", PIPE_END), ("west", "rear", PAIR_W - PIPE_END)]
BY_NAME = {p.name: p for p in PAIRS}
DOWNPIPES = [DP.eave_pipe(*getattr(BY_NAME[n], side), s, BY_NAME[n].z, TAN, EAVE)
             for n, side, s in PIPES]

# ----------------------------------------------------------------- roof kit
# One way up, on the middle pair's yard eave beside its party line. The roof
# ladder ends at a walkway just below the chimney; it runs to both ends of the
# middle roof, and one on each lower roof goes on from there to its chimney.
KIT_X = 0.42
KIT_S = MID.x1 - KIT_X


def walk_out(p):
    """The walkway's downslope edge, off the yard wall's face: its upslope
    edge just clear of the chimney."""
    return (p.yc + 0.06 + CHIMNEY_D + 0.08 + RS.WALK_W) - p.yr


def yard_s(p, x):
    return p.x1 - x


WALL_LADDER = RS.WallLadder(MID.eave("rear"), KIT_S, lean=True)
ROOF_LADDER = RS.RoofLadder(MID.eave("rear"), KIT_S, MID.eave("rear").roof_z(walk_out(MID)))
WALKWAYS = [
    RS.Walkway(MID.eave("rear"), yard_s(MID, 6.20), yard_s(MID, -6.20), walk_out(MID)),
    RS.Walkway(WEST.eave("rear"), yard_s(WEST, -6.50), yard_s(WEST, -12.0 - CHIMNEY_W / 2.0),
               walk_out(WEST)),
    RS.Walkway(EAST.eave("rear"), yard_s(EAST, 6.50), yard_s(EAST, 12.0 + CHIMNEY_W / 2.0),
               walk_out(EAST)),
]
KIT_MODES = ((1, True), (2, False), (4, False), (None, False))

GUARD_UP, GUARD_HALF = 0.40, 1.20
GUARDS = [(p.eave("front"), k * L.UNIT_W + L.DOOR_SET_S - GUARD_HALF,
           k * L.UNIT_W + L.DOOR_SET_S + GUARD_HALF) for p in PAIRS for k in (0, 1)]
GUARD_MODES = ((RS.GUARD_V, "box", "prism"), (RS.GUARD_V, "prism", None),
               (((0.055, 0.180),), "prism", None), None)

# ---------------------------------------------------------------------- tiers
# "ring", the casing on the wall and the opening recessed inside it; "cut",
# one recess the casing's size; "flush", a quad. From LOD2 the street and yard
# walls are one painted bay a dwelling, so only the gable windows are flush.
ITEM_MODES = ("ring", "cut", "flush", "flush")
PAINTED_FROM = 2


# ================================================================ UV mappings
def uv_patch(name):
    return SB.uv_patch(L.PATCHES[name])


def uv_wall(fr):
    return lambda co: (L.WALL_U0 + fr.s_of(co) * PPM, L.WALL_Y0 + co.z * PPM)


def uv_gable(fr, apex):
    """True scale across the boards, stretched along them."""
    return lambda co: ((fr.s_of(co) + 1.0) * PPM, L.GB_Y0
                       + (co.z - L.Z_TRIM) / (apex + INTO - L.Z_TRIM) * L.GB_H)


def uv_bay(fr, side, s0):
    x0, y0 = L.BAYS[side]
    return lambda co: (x0 + (fr.s_of(co) - s0) * L.BAY_PPM, y0 + co.z * L.BAY_PPM)


def uv_item(fr, kind, s_left, z_bot):
    x0, y0 = L.ITEM_ORIGIN[kind]
    return SB.uv_region(fr, (x0, y0, 0, 0), s_left, z_bot, PPM)


def uv_plinth(x0, y0):
    """The plinth's rows on the faces of a step near (x0, y0), whichever way
    they face."""
    return lambda co: (L.WALL_U0 + (co.x - x0 + co.y - y0 + 2.0) * PPM,
                       L.WALL_Y0 + co.z * PPM)


def uv_deck_edge(co):
    """A deck board on edge, laid level."""
    dx, dy, dw, _dh = L.DECK
    return (dx + dw / 2.0, dy + 4.0 + co.z * PPM)


# ====================================================================== walls
def item_rects(kind, s, z):
    return SB.item_rects(L.OPENINGS[kind], s, z)


def build_item(B, fr, kind, s, z, level):
    """Faces for one opening; returns the hole it needs in its wall region."""
    mode = ITEM_MODES[level]
    (ol, orr, ob, ot), (il, ir, ib, it) = item_rects(kind, s, z)
    fn = uv_item(fr, kind, ol, ob)
    rev = uv_patch("reveal")
    cheeks = [uv_patch("tread" if kind.startswith("door") else "sill"), rev, rev, rev]
    o = rect_poly((ol, orr, ob, ot))
    if mode == "flush":
        B.face([fr.P(*p) for p in o], fn)
        return o
    if mode == "cut":
        SB.recess(B, fr, o, 0.0, L.REVEAL_DEPTH, fn, cheeks)
        return o
    i = rect_poly((il, ir, ib, it))
    for k in range(4):
        B.face([fr.P(*o[k]), fr.P(*o[(k + 1) % 4]), fr.P(*i[(k + 1) % 4]), fr.P(*i[k])], fn)
    SB.recess(B, fr, i, 0.0, L.REVEAL_DEPTH, fn, cheeks)
    if abs(ob - ib) < EPS:
        # a door has no bottom casing: the hole carries the leaf's corners too
        return [(ol, ob), (il, ib), (ir, ib), (orr, ob), (orr, ot), (ol, ot)]
    return o


def row_items(unit):
    return [(kind, k * L.UNIT_W + s, z) for k in (0, 1) for kind, s, z in unit]


ITEMS = {"front": row_items(L.FRONT_UNIT), "rear": row_items(L.REAR_UNIT)}


def body(p, level):
    """One pair's walls as a closed prism, its lid buried in the roof slab."""
    B = Builder()
    top = p.z + INTO
    for side in ("front", "rear"):
        fr = InwardFrame(*getattr(p, side))
        ends = [fr.s_at(x) for x in (p.a, p.b)]
        s0, s1 = min(ends), max(ends)
        if level >= PAINTED_FROM:
            m = L.UNIT_W
            for lo, hi, base in ((s0, m, 0.0), (m, s1, m)):
                pts = [(lo, 0.0), (hi, 0.0)]
                pts += [(hi, L.Z_TRIM)] if hi > m else []
                pts += [(hi, top), (lo, top)]
                pts += [(lo, L.Z_TRIM)] if lo < m else []
                B.face([fr.P(*q) for q in pts], uv_bay(fr, side, base))
            continue
        outline = [(s0, 0.0), (s1, 0.0), (s1, L.Z_TRIM), (s1, top), (s0, top), (s0, L.Z_TRIM)]
        holes = [build_item(B, fr, *it, level) for it in ITEMS[side]]
        fill_region(B, fr, outline, holes, uv_wall(fr))
    for x, q0, q1, buried in ((p.b, p.yf, p.yr, p.joins > 0), (p.a, p.yr, p.yf, p.joins < 0)):
        fr = InwardFrame((x, q0), (x, q1))
        d = fr.L
        holes = [] if buried or p is MID else [
            build_item(B, fr, kind, d / 2.0, z, level) for kind, z in L.GABLE_ITEMS]
        low, up = (uv_patch("blank"),) * 2 if buried else (uv_wall(fr), uv_gable(fr, p.apex))
        fill_region(B, fr, rect_poly((0.0, d, 0.0, L.Z_TRIM)), holes, low)
        B.face([fr.P(*q) for q in ((0.0, L.Z_TRIM), (d, L.Z_TRIM), (d, top),
                                   (d / 2.0, p.apex + INTO), (0.0, top))], up)
    z = p.apex + INTO
    SB.close_solid(B, uv_patch("blank"), ridges=[[(p.a, p.yc, z), (p.b, p.yc, z)]])
    return B


# ======================================================================= roof
def roof_slab(p, level):
    """One pair's roof as a chevron slab along X. At a free end its last
    BARGE_T is the barge board, hanging BARGE_DROP under the soffit; an end
    that joins the middle pair stops inside that pair's wall."""
    B = Builder()
    pe = p.half + EAVE
    sec = [(-pe, 0), (0.0, 0), (pe, 0), (pe, 1), (0.0, 1), (-pe, 1)]
    drop = BARGE_DROP[level]
    xa = p.a if p.joins < 0 else p.x0 - RAKE
    xb = p.b if p.joins > 0 else p.x1 + RAKE
    st = [(xa, 0.0), (xb, 0.0)]
    if drop and p.joins >= 0:
        st = [(xa, drop), (xa + BARGE_T, drop), (xa + BARGE_T, 0.0)] + st[1:]
    if drop and p.joins <= 0:
        st = st[:-1] + [(xb - BARGE_T, 0.0), (xb - BARGE_T, drop), (xb, drop)]

    def P(q, up, station):
        x, d = station
        return (x, p.yc + q, p.apex - abs(q) * TAN + (ROOF_T if up else -d))

    def slope(co):
        # V from the eave; the outer pairs' shorter slope fills the same rows
        return (L.ROOF_U0 + (co.x - (p.x0 - RAKE)) * PPM,
                L.ROOF_Y0 + (pe - abs(co.y - p.yc)) / pe * L.ROOF_H)

    def fascia(co):
        return ((co.x + 20.0) * PPM, L.FASC_Y0 + max(0.0, co.z - p.z + EAVE * TAN) * PPM)

    def soffit(co):
        return ((co.x + 20.0) * PPM, L.SOF_Y0 + L.SOF_H * (0.5 + 0.08 * (co.y - p.yc)))

    def barge(co):
        q = co.y - p.yc
        return ((abs(q) / COS + 4.0) * PPM, L.BARGE_Y0
                + (co.z - (p.apex - abs(q) * TAN) + drop) / (ROOF_T + drop) * L.BARGE_H)

    fns = [soffit, soffit, fascia, slope, slope, fascia]
    beam = uv_patch("beam")
    for i, (s0, s1) in enumerate(zip(st, st[1:])):
        board = s0[1] > 0.0 or s1[1] > 0.0
        for k in range(6):
            a, b = sec[k], sec[(k + 1) % 6]
            ring = [P(*a, s0), P(*b, s0), P(*b, s1), P(*a, s1)]
            if k in (2, 5) and s0[1] > 0.0 and s1[1] > 0.0:
                # the board's inner station carries the soffit's corner
                inner_last = i == 0
                corner = P(a[0], 0, ((s1 if inner_last else s0)[0], 0.0))
                ring.insert(3 if inner_last else 1, corner)
            B.face(ring, beam if board and k < 2 else fns[k])
    for s in (st[0], st[-1]):
        for half in ([(-pe, 0), (0.0, 0), (0.0, 1), (-pe, 1)],
                     [(0.0, 0), (pe, 0), (pe, 1), (0.0, 1)]):
            B.face([P(q, up, s) for q, up in half], barge)
    return B


def flashing(p):
    """The upstand where a lower roof meets the middle pair's wall."""
    B = Builder()
    pe = p.half + EAVE - 0.02
    x0, x1 = ((MID.x0 - FLASH[0], MID.x0 + 0.05) if p.joins > 0
              else (MID.x1 - 0.05, MID.x1 + FLASH[0]))
    lo, hi = p.ridge - 0.06, p.ridge + FLASH[1]
    sec = [(-pe, lo), (0.0, lo), (pe, lo), (pe, hi), (0.0, hi), (-pe, hi)]
    pts = [(p.yc + q, z - abs(q) * TAN) for q, z in sec]
    fn = uv_patch("flash")
    for k in range(6):
        (ya, za), (yb, zb) = pts[k], pts[(k + 1) % 6]
        B.face([(x0, ya, za), (x0, yb, zb), (x1, yb, zb), (x1, ya, za)], fn)
    for x in (x0, x1):
        for half in ((0, 1, 4, 5), (1, 2, 3, 4)):
            B.face([(x, *pts[i]) for i in half], fn)
    return B


def chimney(p, level):
    """A brick stack, open round its flue, with a sheet crown to LOD1; past
    it the flue narrows to a point."""
    xc = (p.x0 + p.x1) / 2.0
    x0, x1 = xc - CHIMNEY_W / 2.0, xc + CHIMNEY_W / 2.0
    y0 = p.yc + 0.06
    y1, zt = y0 + CHIMNEY_D, p.ridge + CHIMNEY_UP
    zb = p.soffit(y1) + 0.10

    def brick(co):
        # courses count down from the crown, on the wall's rows under the band
        return (L.WALL_U0 + (co.x - x0 + co.y - y0 + 1.0) * PPM,
                L.WALL_Y0 + (L.Z_BAND - 0.08 - (zt - co.z)) * PPM)

    crown, soot = uv_patch("crown"), uv_patch("flue")
    B = Builder()
    g, h = CROWN

    def ring(d, z):
        return [(x0 - d, y0 - d, z), (x1 + d, y0 - d, z), (x1 + d, y1 + d, z),
                (x0 - d, y1 + d, z)]
    w = FLUE_WALL
    rings = [(ring(0, zb), None), (ring(0, zt - h), brick), (ring(g, zt - h), crown),
             (ring(g, zt), crown), (ring(-w, zt), crown), (ring(-w, zt - FLUE_DEPTH), soot)]
    if level > 1:
        rings = [rings[0], (ring(0, zt), brick), rings[4]]
    B.face(rings[0][0][::-1], uv_patch("blank"))
    for (lo, _), (hi, fn) in zip(rings, rings[1:]):
        for k in range(4):
            j = (k + 1) % 4
            B.face([lo[k], lo[j], hi[j], hi[k]], fn)
    if level > 1:
        foot = (xc, (y0 + y1) / 2.0, zt - FLUE_DEPTH)
        for k in range(4):
            B.face([rings[-1][0][k], rings[-1][0][(k + 1) % 4], foot], soot)
    else:
        B.face(rings[-1][0], soot)
    return B


# ============================================================== small solids
def extrude(x0, x1, wall, sign, profile, fns, ends):
    """A (distance out, z) *profile* extruded from x0 to x1 off a wall at
    y = *wall*, *sign* -1 for the street and +1 for the yard, wound outward.
    The profile runs up the wall side and down the far side."""
    B = Builder()
    n = len(profile)
    a, b = (x0, x1) if sign < 0 else (x1, x0)

    def P(x, d, z):
        return (x, wall + sign * d, z)
    for k in range(n):
        q, r = profile[k], profile[(k + 1) % n]
        B.face([P(a, *q), P(a, *r), P(b, *r), P(b, *q)], fns[k])
    B.face([P(a, *q) for q in reversed(profile)], ends)
    B.face([P(b, *q) for q in profile], ends)
    return B


def bar(x0, x1, y0, y1, z0, z1, fn, top=None):
    fn = uv_patch(fn) if isinstance(fn, str) else fn
    return SB.box(Builder(), x0, x1, y0, y1, z0, z1, fn, top or fn, fn)


def plank(a, b, c, d, lift, fn):
    """The board a, b, c, d (counter-clockwise from its face) as a nearly
    flat tetrahedron, a and c raised by *lift*: the whole board from its
    front for four triangles."""
    a, c = ((q[0], q[1], q[2] + lift) for q in (a, c))
    a, b, c, d = (tuple(q) for q in (a, b, c, d))
    B = Builder()
    for tri in ((a, b, c), (c, d, a), (b, a, d), (d, c, b)):
        B.face(tri, fn)
    return B


def upright(x, y, r, z0, z1, fn, level):
    """A post 2*r wide; three-sided from LOD2."""
    ring = ([(x - r, y - r), (x + r, y - r), (x + r, y + r), (x - r, y + r)] if level < 2
            else [(x - r, y - r), (x + r, y - r), (x, y + r)])
    fn = uv_patch(fn)
    return SB.prism(Builder(), ring, z0, z1, fn, fn, fn)


def canopy(p, xc, level):
    x0, x1 = xc - CANOPY_W / 2.0, xc + CANOPY_W / 2.0
    back = -0.06 if level < UNIONED else LEAN_GAP

    def top(d):
        return CANOPY_Z - CANOPY_FALL * d

    def sheet(co):
        cx, cy, cw, ch = L.CANOPY
        return (cx + (co.x - x0) / CANOPY_W * cw,
                cy + (co.y - p.yf + CANOPY_OUT) / (CANOPY_OUT + 0.06) * ch)
    prof = [(back, top(back) - CANOPY_T), (back, top(back)), (CANOPY_OUT, top(CANOPY_OUT)),
            (CANOPY_OUT, top(CANOPY_OUT) - CANOPY_T)]
    edge = uv_patch("canopy")
    fns = [uv_patch("blank"), sheet, edge, uv_patch("canopy_under")]
    if level == 3:                      # a wedge, thin at the wall
        prof, fns = prof[1:], fns[1:]
    return extrude(x0, x1, p.yf, -1, prof, fns, edge)


def props(p, xc, level):
    """The canopy's two props, standing clear between landing and soffit."""
    z0 = LANDING[1][1] + LEAN_GAP
    z1 = CANOPY_Z - CANOPY_T - CANOPY_FALL * (PROP_OUT + PROP / 2.0) - LEAN_GAP
    y = p.yf - PROP_OUT
    r = PROP / 2.0
    return [upright(xc + sx * PROP_X, y, r, z0, z1, "beam", level) for sx in (-1, 1)]


def landing(p, xc, level):
    prof = list(LANDING)
    if level >= UNIONED:
        prof[0], prof[1] = (LEAN_GAP, 0.0), (LEAN_GAP, prof[1][1])
    tread, side = uv_patch("tread"), uv_plinth(xc - LANDING_W / 2.0, p.yf)
    return extrude(xc - LANDING_W / 2.0, xc + LANDING_W / 2.0, p.yf, -1, prof,
                   [uv_patch("blank"), tread, side, tread, side, uv_patch("blank")], side)


def uv_deck(x0, x1, y0):
    dx, dy, dw, dh = L.DECK
    return lambda co: (dx + (co.x - x0) / (x1 - x0) * dw, dy + (co.y - y0) / 2.05 * dh)


def deck(p, x0, x1, level):
    back = -0.05 if level < UNIONED else LEAN_GAP
    boards = uv_deck(x0, x1, p.yr - 0.05)
    if level == 3:
        ya, yb, z = p.yr + back, p.yr + DECK_OUT, DECK_Z - 0.05
        return plank((x0, ya, z), (x1, ya, z), (x1, yb, z), (x0, yb, z), 0.05, boards)
    return extrude(x0, x1, p.yr, 1, [(back, 0.0), (back, DECK_Z), (DECK_OUT, DECK_Z),
                                     (DECK_OUT, 0.0)],
                   [uv_patch("blank"), boards, uv_deck_edge, uv_patch("blank")], uv_deck_edge)


def yard_step(p, xc, level):
    """The deck's step toward the garden, in front of the yard door."""
    d0 = DECK_OUT - 0.05 if level < UNIONED else DECK_OUT + LEAN_GAP
    return bar(xc - STEP_W / 2.0, xc + STEP_W / 2.0, p.yr + d0, p.yr + STEP_OUT, 0.0, STEP_Z,
               uv_deck_edge, uv_deck(xc - 2.1, xc + 2.1, p.yr + DECK_OUT - 0.05))


def screen(x, y0, level):
    """A board screen from the yard wall to YARD_Y; on the last tier it
    narrows to an edge at the wall."""
    y0 += -0.05 if level < UNIONED else LEAN_GAP
    r = SCREEN_T / 2.0

    def boards(co):
        sx, sy, sw, sh = L.SCREEN
        return (sx + (YARD_Y - co.y) / 3.03 * (sw - 1.0), sy + co.z * PPM)
    cap = uv_patch("timber")
    if level == 3:
        return SB.prism(Builder(), [(x, y0), (x + r, YARD_Y), (x - r, YARD_Y)], 0.0, SCREEN_H,
                        boards, cap, cap)
    return bar(x - r, x + r, y0, YARD_Y, 0.0, SCREEN_H, boards, cap)


def screens():
    """(x, the wall it starts from) for each screen."""
    ends = [(-18.0 + SCREEN_IN, WEST.yr), (18.0 - SCREEN_IN, EAST.yr)]
    return ends + [(x, WEST.yr) for x in (-12.0, 12.0)] + [(x, MID.yr) for x in (-6.0, 0.0, 6.0)]


def pergola(p, x0, x1, level):
    """Two posts, a beam and rafters, no solid touching another; posts and
    rafters three-sided on LOD2, and on the last tier the beam alone."""
    g = LEAN_GAP
    zb = PERG_BEAM_Z
    zr = zb + g
    if level == 3:
        # leaning back, so it shows its whole height from behind and above
        y, h, fn = p.yr + PERG_BEAM_OUT, PERG_BEAM_H / 2.0, uv_patch("timber")
        return [plank((x0, y + h, zb - 2 * h), (x1, y + h, zb - 2 * h),
                      (x1, y - h, zb), (x0, y - h, zb), PERG_BEAM_T / 2.0, fn)]
    yb = p.yr + PERG_BEAM_OUT
    h = PERG_BEAM_T / 2.0
    out = [bar(x0, x1, yb - h, yb + h, zb - PERG_BEAM_H, zb, "timber")]
    r = PERG_POST / 2.0
    for x in (x0 + 0.20, x1 - 0.20):
        out.append(upright(x, yb, r, DECK_Z + g, zb - PERG_BEAM_H - g, "timber", level))
    n = RAFTERS[level]
    w = PERG_RAFTER_W / 2.0
    for k in range(n):
        x = x0 + 0.10 + (x1 - x0 - 0.20) * k / (n - 1)
        ya, yc, zt = p.yr + g, p.yr + PERG_OUT, zr + PERG_RAFTER_H
        if level < 2:
            out.append(bar(x - w, x + w, ya, yc, zr, zt, "timber"))
            continue
        B, fn = Builder(), uv_patch("timber")
        sec = [(x, zr), (x + w, zt), (x - w, zt)]
        B.face([(a, ya, z) for a, z in sec], fn)
        B.face([(a, yc, z) for a, z in reversed(sec)], fn)
        for (a, za), (b, zc) in SB.edges(sec):
            B.face([(a, ya, za), (a, yc, za), (b, yc, zc), (b, ya, zc)], fn)
        out.append(B)
    return out


def far_pipes(level):
    """The downpipes past LOD1: straight, three-sided, and separate from the
    soffit they hang under, whose lowest point over them is 0.19 m out."""
    out = []
    for name, side, s in PIPES:
        p = BY_NAME[name]
        pipe = DP.Pipe(*getattr(p, side), s,
                       lambda _o, z=p.z: z - 0.19 * TAN - DP.BURY - 0.01)
        out.append(DP.solid(pipe, 3, False, L.PIPE_STRIP, L.ATLAS))
    return out


def far_walks():
    """The walkways on the last tier, as planks."""
    y0, y1 = L.PIPE_STRIP
    fn = SB.uv_patch((0.0, y0, 64.0, y1 - y0))
    return [plank(*[w.eave.point(s, o, w.z_top - RS.WALK_T) for s, o in (
        (w.s0, w.out_lo), (w.s1, w.out_lo), (w.s1, w.out_hi), (w.s0, w.out_hi))],
        RS.WALK_T, fn) for w in WALKWAYS]


def dwellings():
    """(pair, index in it, x of its left party line) for units 1 to 6."""
    return [(p, k, p.x0 + k * L.UNIT_W) for p in PAIRS for k in (0, 1)]


def yard_x(x_left, s):
    """x of a yard elevation's *s*, which runs toward -X."""
    return x_left + L.UNIT_W - s


# =================================================================== assembly
def build_lod(level):
    joined, loose = [], []
    for p in PAIRS:
        joined += [roof_slab(p, level), chimney(p, level)]
        if p.joins and level < 2:
            joined.append(flashing(p))
    attached = joined if level < UNIONED else loose
    for p, _k, x in dwellings():
        xc = x + L.DOOR_SET_S
        attached.append(canopy(p, xc, level))
        x0, x1 = yard_x(x, DECK_S[1]), yard_x(x, DECK_S[0])
        attached.append(deck(p, x0, x1, level))
        if level < 3:
            attached.append(landing(p, xc, level))
            loose += props(p, xc, level)
        if level < 2:
            attached.append(yard_step(p, yard_x(x, L.REAR_UNIT[0][1]), level))
        loose += pergola(p, x0, x1, level)
    attached += [screen(x, y0, level) for x, y0 in screens()]

    paint = RS.Paint(L.ATLAS, strip=L.PIPE_STRIP)
    parts = [(B, "tmp_part%d" % i) for i, B in enumerate(joined)]
    parts += [(body(p, level), "tmp_" + p.name) for p in (WEST, EAST)]
    if level < 2:
        parts += DP.solids(DOWNPIPES, *DP.MODES[level], L.PIPE_STRIP, L.ATLAS)
    else:
        loose += far_pipes(level) + (far_walks() if level == 3 else [])
    # without its brackets and posts the roof's kit stands clear of the sheet
    roof_kit = RS.solids([ROOF_LADDER] + WALKWAYS, level, paint, modes=KIT_MODES)
    parts += roof_kit if level == 0 else []
    obj = union(to_object(body(MID, level), "tmp_body"),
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
    for B in loose:
        bmesh.ops.recalc_face_normals(B.bm, faces=B.bm.faces[:])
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
DOOR_AT = [(-14.61 + 6.0 * k, 5.5125) for k in range(6)]
DOOR_TOL = 0.30
PLAN = (18.39, 7.5625)


def plan_box():
    """The plan bounds the parts give, (x0, x1, y0, y1) in the build frame."""
    x1 = 18.0 + RAKE
    front = max(-p.yf + max(CANOPY_OUT, LANDING[-1][0], EAVE) for p in PAIRS)
    back = max([YARD_Y, MID.yr + RS.EAVE_CLEAR + EAVE + RS.RAIL_D]
               + [p.yr + max(PERG_OUT, STEP_OUT) for p in PAIRS])
    return -x1, x1, -front, back


def door_offsets():
    """Each front door's (dx, dz) from DOOR_AT, about the pivot."""
    x0, x1, y0, y1 = plan_box()
    px, py = (x0 + x1) / 2.0, (y0 + y1) / 2.0
    return [(x + L.DOOR_S - px - tx, -(p.yf - py) - tz)
            for (p, _k, x), (tx, tz) in zip(dwellings(), DOOR_AT)]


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
    if (MID.half + EAVE) / COS * PPM > L.ROOF_H + 1:
        bad.append("the slope outgrows the roof sheet")
    if MID.z > L.Z_WALL + EPS:
        bad.append("the walls outgrow their sheet")
    # the joins: a lower roof dies into the middle pair's end wall, whole
    for p in (WEST, EAST):
        for y in (p.yf - EAVE, p.yr + EAVE):
            if not MID.yf < y < MID.yr:
                bad.append("the %s eave passes the middle pair's wall" % p.name)
        for y in (p.yf - EAVE, p.yc, p.yr + EAVE):
            gap = MID.soffit(y) - BARGE_DROP[0] - (p.soffit(y) + ROOF_T)
            if gap < 0.10:
                bad.append("%.2f m between the %s roof and the rake over it" % (gap, p.name))
    for p in PAIRS:
        roof = p.soffit(p.yc + 0.06 + FLUE_WALL) + ROOF_T
        if p.ridge + CHIMNEY_UP - FLUE_DEPTH < roof + 0.05:
            bad.append("the %s flue's floor is down in the roof" % p.name)
    # openings: clear of each other, the corners and the white band
    for side, items in ITEMS.items():
        rects = [(k, item_rects(k, s, z)[0]) for k, s, z in items]
        for i, (ka, a) in enumerate(rects):
            if a[0] < 0.3 or a[1] > PAIR_W - 0.3 or a[3] > L.Z_BAND + EPS:
                bad.append("%s: %s at %.2f is off the brick" % (side, ka, a[0]))
            if ka.startswith("win") and (a[2] + 0.08 - L.Z_FLOOR) % 3.0 > 1.4:
                bad.append("%s: %s has a sill over 1.4 m" % (side, ka))
            for kb, b in rects[i + 1:]:
                if overlap(a, b, 0.10):
                    bad.append("%s: %s and %s overlap" % (side, ka, kb))
    # canopies over their doors, with headroom, under the upper windows
    cw = item_rects("door_front", 0.0, 0.0)[0]
    under = CANOPY_Z - CANOPY_T - CANOPY_FALL * CANOPY_OUT
    if CANOPY_W < cw[1] - cw[0] or under - L.Z_FLOOR < cw[3] - 0.10:
        bad.append("the canopy does not cover its door")
    if under - LANDING[1][1] < 2.2 or PROP_OUT + PROP / 2.0 > LANDING[2][0]:
        bad.append("the canopy or its props miss the landing")
    if CANOPY_Z + 0.05 > L.SILL_UP - 0.08:
        bad.append("the canopy reaches the upper window")
    if PERG_BEAM_Z - PERG_BEAM_H - DECK_Z < 2.1:
        bad.append("the pergola's beam is below head height")
    if PERG_BEAM_Z < max(item_rects(k, s, z)[0][3] for k, s, z in L.REAR_UNIT[:2]) + 0.03:
        bad.append("the pergola's rafters meet the casings under them")
    for k, s, z in L.REAR_UNIT[:2]:
        r = item_rects(k, s, z)[0]
        if r[0] < DECK_S[0] or r[1] > DECK_S[1]:
            bad.append("the deck misses the %s" % k)
    # pipes and the ladder, along each wall
    spans = {side: [(k,) + item_rects(k, s, z)[0][:2] for k, s, z in items]
             for side, items in ITEMS.items()}
    canopies = [("canopy", k * 6.0 + L.DOOR_SET_S - LANDING_W / 2.0,
                 k * 6.0 + L.DOOR_SET_S + LANDING_W / 2.0, 0.1) for k in (0, 1)]
    decks = [("deck", k * 6.0 + DECK_S[0], k * 6.0 + DECK_S[1], 0.1) for k in (0, 1)]
    r = SCREEN_T / 2.0
    walls = [("screen", a - r, a + r, 0.1) for a in (SCREEN_IN, 6.0, PAIR_W - SCREEN_IN)]
    for (name, side, s), pipe in zip(PIPES, DOWNPIPES):
        avoid = spans[side] + (canopies if side == "front" else decks + walls)
        bad += DP.problems(pipe, "the %s %s downpipe" % (name, side), avoid)
    pipe = [("downpipe", PIPE_END - DP.A, PIPE_END + DP.A)]
    bad += RS.problems(WALL_LADDER, "the wall ladder", spans["rear"] + decks + walls + pipe)
    for p, w in zip((MID, WEST, EAST), WALKWAYS):
        if not 0.0 < p.yr + w.out_hi - (p.yc + 0.06 + CHIMNEY_D + CROWN[0]) < 0.15:
            bad.append("the %s walkway is not just below its chimney" % p.name)
    return bad


def build_all():
    stats = BUILD.build_all(check_layout, build_lod)
    stats["door_offsets"] = [tuple(round(v, 4) for v in d) for d in door_offsets()]
    return stats


# ====================================================================== facts
def facts():
    """The sidecar's per-asset half, in the build frame. The footprint is the
    brick walls of the three pairs; canopies, landings, decks, pergolas and
    screens are left out. Both storeys are the whole plate: the upper one has
    2.6 m to the eave at the least."""
    doors = []
    units = dwellings()
    for i, (p, k, _x) in enumerate(units):
        doors.append(model_facts.wall_door(
            "unit_%d" % (i + 1), "entrance", *p.front, k * L.UNIT_W + L.DOOR_S, L.Z_FLOOR,
            L.LEAF_W, L.OPENINGS["door_front"][1], main=i == 3))
    for i, (p, k, _x) in enumerate(units):
        doors.append(model_facts.wall_door(
            "unit_%d_yard" % (i + 1), "service", *p.rear,
            (1 - k) * L.UNIT_W + L.REAR_UNIT[0][1], L.Z_FLOOR, *L.OPENINGS["door_back"][:2]))
    plate = sum((p.x1 - p.x0) * (p.yr - p.yf) for p in PAIRS)
    return {
        "hero": False,
        "dwellings": len(units),
        "footprint": [(WEST.x0, WEST.yr), (WEST.x0, WEST.yf), (MID.x0, WEST.yf),
                      (MID.x0, MID.yf), (MID.x1, MID.yf), (MID.x1, EAST.yf),
                      (EAST.x1, EAST.yf), (EAST.x1, EAST.yr), (MID.x1, EAST.yr),
                      (MID.x1, MID.yr), (MID.x0, MID.yr), (MID.x0, WEST.yr)],
        "storeys": [(L.Z_FLOOR, plate), (L.Z_STOREY, plate)],
        "doors": doors,
    }


def render_views(out_dir, level=0, res=(1600, 1000)):
    """The working views CLAUDE.md asks for before export, and more at eye
    level and at the joins; not committed."""
    return SB.render_views(BUILD, out_dir, level, res, figures=((1.2, -7.6), (-8.0, 7.6)), views=(
        SB.AERIAL, SB.AERIAL_REAR,
        SB.look("eye_front", (13.0, -19.0, 1.7), (1.0, -4.0, 3.6)),
        SB.look("eye_yard", (-12.0, 17.0, 1.7), (-1.0, 3.0, 3.0)),
        SB.look("entrance", (6.6, -11.0, 1.7), (3.2, -5.6, 2.0)),
        SB.look("join", (12.5, -13.0, 9.5), (5.5, -3.0, 6.4)),
        SB.look("yard_near", (-4.8, 12.5, 4.5), (0.5, 3.8, 2.2))))


if __name__ == "__main__":
    BUILD.main(build_all, facts)
