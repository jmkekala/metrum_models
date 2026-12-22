# SPDX-License-Identifier: GPL-3.0-or-later

"""Deterministic rebuild of lamellitalo_pulpettiportaat, all four LOD tiers.

    python3 facade_atlas.py export                       # the textures first
    blender --background source.blend --python build.py  # build, export, render

A composite Finnish apartment block of 1990-95: three stairs of brick with a
white rendered top storey, under a row of single-pitch roofs at three heights.
At each stair a white tower stands forward of the street wall and over the
roofs either side of it; the flank on its left is lower than the one on its
right. All nine roofs fall to the yard at 1:6, where six stacks of glazed
balconies stand on posts under light roofs of their own.

The walls are one closed solid with a stepped lid: nine sections in a row,
each lid buried in its roof slab, and between two sections only what of the
higher one's side shows over the lower roof, on a sheet flashing. The slabs,
canopies, balcony stacks, hatches and downpipes are unioned into it; posts and
vent housings touch nothing and are appended after the weld as closed solids.
Every number shared with the atlas comes from facade_atlas.py.
"""

import functools
import importlib
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import facade_atlas as L  # noqa: E402
importlib.reload(L)       # an interactive session must not keep a stale layout

sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "scripts"))
import asset_build  # noqa: E402
import door_floor as DF  # noqa: E402
import downpipes as DP  # noqa: E402
import element_facade as EF  # noqa: E402
import model_facts  # noqa: E402
import roof_safety as RS  # noqa: E402
import shell_build as SB  # noqa: E402
from shell_build import InwardFrame, overlap, rect_poly  # noqa: E402

asset_build.check_toolchain()
TINT = (1.0, 0.88, 0.72)         # the reference lit factor, warm white
BUILD = asset_build.Asset(L.ASSET, HERE, L.VARIANTS, L.DEFAULT_VARIANT, tint=TINT)
Builder = functools.partial(SB.Builder, L.ATLAS)
PPM, EPS, GAP = L.PPM, 1e-6, RS.LEAN_GAP

# ------------------------------------------------------------------- massing
# Front (the street) faces -Y. The roofs' heights are the sheet's top.
STAIRS = (-13.20, 0.0, 13.20)
HX = 1.5 * L.BAY_W                                # 19.80
Y_T, Y_F, Y_R = -5.60, -5.00, 5.20                # towers, street wall, yard wall
HT = L.TOWER_W / 2.0
TAN = 1.0 / 6.0
EAVE = 0.30                                       # both eaves, off their walls
VERGE = 0.30                                      # the two gable ends
Z_EDGE = {"left": 11.70, "tower": 13.20, "right": 12.30}      # at the street edge
OVER = {"left": 0.0, "tower": 0.15, "right": 0.12}      # over the lower neighbour
ROOF_T = L.FASC_H / PPM                           # the slabs, upright: 0.281
INTO = ROOF_T - 0.18                              # the walls run on into the slab


class Section:
    """One roof and the walls under it, from x0 to x1 and yf to the yard."""

    def __init__(self, kind, k, x0, x1):
        self.kind, self.k, self.x0, self.x1 = kind, k, x0, x1
        self.yf = Y_T if kind == "tower" else Y_F
        self.y0, self.y1 = self.yf - EAVE, Y_R + EAVE     # the slab's edges

    def sheet(self, y):
        return Z_EDGE[self.kind] - (y - self.y0) * TAN

    def soffit(self, y):
        return self.sheet(y) - ROOF_T

    def top(self, y):
        """The walls' top, inside the slab."""
        return self.soffit(y) + INTO


SECTIONS = [s for k, a in enumerate(STAIRS) for s in (
    Section("left", k, a - L.BAY_W / 2.0, a - HT), Section("tower", k, a - HT, a + HT),
    Section("right", k, a + HT, a + L.BAY_W / 2.0))]
TOWERS = [s for s in SECTIONS if s.kind == "tower"]

STREET = InwardFrame((-HX, Y_F), (HX, Y_F))
TOWER = InwardFrame((-HX, Y_T), (HX, Y_T))        # the towers' fronts, s as STREET's
YARD = InwardFrame((HX, Y_R), (-HX, Y_R))
EAST = InwardFrame((HX, Y_F), (HX, Y_R))
WEST = InwardFrame((-HX, Y_R), (-HX, Y_F))

# Where each wall is cut: (foot, band), a band sampled from its own first row
WALL_ROWS = ((0.0, "plinth"), (L.Z_PLINTH, "brick"), (L.Z_PLINTH + L.BRICK_P, "brick"),
             (L.Z_LINE, "render"), (L.Z_LINE + L.RENDER_P, "render"))
TOWER_ROWS = ((0.0, "plinth"), (L.Z_PLINTH, "brick")) + tuple(
    (L.Z_TOWER + n * L.RENDER_P, "render") for n in range(3))

# The canopies: a thin sheet-clad plate falling outward, on two slim posts.
CAN_HALF, CAN_Y = 1.50, -6.80
CAN_Z, CAN_FALL, CAN_T = 2.72, 0.10, 0.12         # the underside at the wall
POST_X, POST_Y, POST_R = 1.36, -6.66, 0.045
BURY = 0.10

# The balcony stacks.
YB = Y_R + L.BALC_D                               # the slabs' edge, 6.72
PLATE_Y, PLATE_OUT = 6.80, 0.10                   # their roof: its edge; past the sides
PLATE_Z, PLATE_FALL, PLATE_T = 9.58, 0.18, 0.12   # its top at the wall
LEG, LEG_IN = 0.08, 0.10                          # the steel posts beside the slabs, square,
                                                  # and in from their front edge
PIPE_X = 6.30                                     # a flank's downpipe, from the axis

# On each tower's roof, x from the axis: the hatch, the vent housing, a walkway.
HATCH = (-1.40, -0.65, -0.95, -0.20, 0.18)        # x0, x1, y0, y1, off the sheet
VENT = (0.40, 1.20, -1.00, -0.20, 0.62)
HOOD, HOOD_T = 0.08, 0.10
WALK_X, WALK_Y = (-1.45, 1.25), 0.24              # its downslope edge

# ---------------------------------------------------------------------- tiers
# ring: casing on the wall, the opening recessed in it; cut: one recess the
# casing's size; flush: a flat quad; far: painted in the bay's elevation.
ITEM_MODES = ("ring", "cut", "flush", "far")
APART = 2        # from this tier on canopies, stacks and pipes stand clear of the
                 # walls by a hair instead of being joined to them
POST_SIDES = (8, 4, 3, 3)
BALC_INSETS = ((0.0, 0.04, 0.09), (0.0, 0.05, 0.05), (0.0, 0.0, 0.0), None)
PIPE_MODES = DP.MODES[:2] + ((3, False), (0, False))


# ================================================================ UV mappings
def patch(name):
    return SB.uv_patch(L.PATCHES[name])


def X(co):
    return co.x


def Y(co):
    return co.y


def uv_band(along, band, z0):
    y0 = {"plinth": L.PLINTH_Y0, "brick": L.BRICK_Y0, "render": L.REN_Y0}[band]
    return lambda co: ((along(co) + 24.0) * PPM, y0 + (co.z - z0) * PPM)


def uv_far(side, along):
    x, y = L.FAR[side][:2]
    return lambda co: (x + along(co) * L.PPM3, y + co.z * L.PPM3)


# ================================================================== openings
def rects(item):
    return SB.item_rects(L.OPENINGS[item[0]], item[1], item[2])


def strip_rows(side):
    """WALL_ROWS with each storey's windows as one painted strip between."""
    out = [(z, band, z) for z, band in WALL_ROWS]
    for z in L.FLOORS:
        lo, hi = z + L.STRIP_Z[0], z + L.STRIP_Z[1]
        under = max(r for r in out if r[0] < lo and isinstance(r[1], str))
        out += [(lo, (side, under[1]), lo), (hi, under[1], under[2])]
    return sorted(out, key=lambda r: r[0])


def uv_strip(key, along, s0, z0):
    x, y = L.STRIPS[key][:2]
    return lambda co: (x + (along(co) - s0) * L.STRIP_PPM, y + (co.z - z0) * L.STRIP_PPM)


def add_item(B, fr, item, mode):
    """One opening's faces on *fr*."""
    kind = item[0]
    outer, inner = rects(item)
    fn = SB.uv_region(fr, L.ITEM_ORIGIN[kind] + (0, 0), outer[0], outer[2], PPM)
    depth = L.REVEAL_DEPTH.get(kind, L.REVEAL_DEFAULT)
    rev, sill = patch("reveal"), patch("sill")
    door = kind == "entrance"
    if mode == "flush":
        B.face([fr.P(*p) for p in rect_poly(outer)], fn)
    elif mode == "cut" and not door:
        SB.recess(B, fr, rect_poly(outer), 0.0, depth, fn, [sill, rev, rev, rev])
    else:                                         # the door keeps its slab in relief
        if door:
            DF.recess(B, fr, inner, 0.0, depth, fn, rev, L.FLOOR)
        else:
            SB.recess(B, fr, rect_poly(inner), 0.0, depth, fn, [sill, rev, rev, rev])
        (ol, orr, ob, ot), (il, ir, ib, it) = outer, inner
        for pts in (((ol, ob), (il, ib), (il, it), (ol, ot)),
                    ((ir, ib), (orr, ob), (orr, ot), (ir, it)),
                    ((il, it), (ir, it), (orr, ot), (ol, ot)),
                    ((ol, ob), (orr, ob), (ir, ib), (il, ib))):
            B.face([fr.P(*p) for p in pts], fn)


def street_items(k, tower):
    s = HX + STAIRS[k]
    return [(kd, s + x, z) for kd, x, z in L.street_items(k)
            if (kd in ("stair", "entrance")) == tower]


def yard_items(k):
    return [(kd, HX - STAIRS[k] - x, z) for kd, x, z in L.yard_items(k)]


# ===================================================================== walls
def clip(poly, z, keep_above):
    """The part of an (s, z) polygon over or under level *z*."""
    out = []
    for p, q in zip(poly, poly[1:] + poly[:1]):
        if (p[1] >= z - EPS) if keep_above else (p[1] <= z + EPS):
            out.append(p)
        if (p[1] - z) * (q[1] - z) < -EPS * EPS and abs(p[1] - q[1]) > EPS:
            t = (z - p[1]) / (q[1] - p[1])
            out.append((p[0] + t * (q[0] - p[0]), z))
    return SB.dedupe(out)


def wall(B, fr, along, s0, s1, top0, top1, rows, items, mode):
    """One flat wall from s0 to s1, its top running from top0 to top1, cut at
    *rows*, (foot, band or strip key, the band's own zero), round its
    *items*. A street door is a notch in the rows it crosses."""
    for item in items:
        add_item(B, fr, item, mode)
    holes = [rects(i)[0] for i in items]
    whole = [(s0, 0.0), (s1, 0.0), (s1, top1), (s0, top0)]
    for n, (lo, band, *ref) in enumerate(rows):
        hi = rows[n + 1][0] if n + 1 < len(rows) else 99.0
        if lo > max(top0, top1) - EPS:
            break
        poly = clip(clip(whole, lo, True), hi, False)
        if isinstance(band, tuple):               # a strip, seen from the street
            fn = uv_strip(band, along, s0 - HX, lo)
        else:
            fn = uv_band(along, band, ref[0] if ref else lo)
        notch = [r for r in holes if r[2] < EPS and lo < r[3]]
        inside = [rect_poly(r) for r in holes if r[2] > lo and r[3] < hi]
        for a, b, _z0, z1 in notch:
            if z1 > hi:                           # it splits the row
                EF.fill(B, fr, rect_poly((s0, a, lo, hi)), [], fn)
                poly = rect_poly((b, s1, lo, hi))
            else:
                i = poly.index((s0, lo))
                poly = poly[i:] + poly[:i]
                poly[1:1] = [(a, lo), (a, z1), (b, z1), (b, lo)]
        EF.fill(B, fr, poly, inside, fn)


def far_walls(B):
    """LOD3's walls: the bays' painted elevations, one quad a section on the
    street, one stepped polygon a bay on the yard, one polygon a gable."""
    for s in SECTIONS:
        start = s.k * L.BAY_W
        fr = TOWER if s.kind == "tower" else STREET
        z = s.top(s.yf)
        B.face([fr.P(HX + x, zz) for x, zz in ((s.x0, 0.0), (s.x1, 0.0), (s.x1, z), (s.x0, z))],
               uv_far("street", lambda co: co.x + HX - start))
        if s.kind == "tower":
            u = (L.BAY_W - L.TOWER_W) / 2.0 + 0.12        # the tower's plain edge
            for x in (s.x0, s.x1):
                B.face([(x, Y_F, 0.0), (x, Y_T, 0.0), (x, Y_T, z), (x, Y_F, s.top(Y_F))],
                       uv_far("street", lambda co: u))
    for k in range(3):
        out = [((k - 1.5) * L.BAY_W + L.BAY_W, 0.0), ((k - 1.5) * L.BAY_W, 0.0)]
        for s in SECTIONS[3 * k:3 * k + 3]:
            out += [(s.x0, s.top(Y_R)), (s.x1, s.top(Y_R))]
        start = (2 - k) * L.BAY_W
        EF.fill(B, YARD, [(HX - x, z) for x, z in out], [],
                uv_far("yard", lambda co: HX - co.x - start))
    for fr, s in ((WEST, SECTIONS[0]), (EAST, SECTIONS[-1])):
        ya, yb = (Y_R, Y_F) if fr is WEST else (Y_F, Y_R)
        B.face([fr.P(*p) for p in ((0.0, 0.0), (fr.L, 0.0), (fr.L, s.top(yb)), (0.0, s.top(ya)))],
               uv_far("gable", lambda co: co.y - Y_F))


def near_walls(B, level):
    mode = ITEM_MODES[level]
    for s in SECTIONS:
        a, b, tower = HX + s.x0, HX + s.x1, s.kind == "tower"
        items = [i for i in street_items(s.k, tower) if a < i[1] < b]
        z = s.top(s.yf)
        rows = TOWER_ROWS if tower else WALL_ROWS
        if level == 2 and not tower:
            rows, items = strip_rows(s.kind), []
        wall(B, TOWER if tower else STREET, X, a, b, z, z, rows, items, mode)
        if tower:
            for p0, p1 in (((s.x0, Y_F), (s.x0, Y_T)), ((s.x1, Y_T), (s.x1, Y_F))):
                fr = InwardFrame(p0, p1)
                wall(B, fr, Y, 0.0, fr.L, s.top(p0[1]), s.top(p1[1]), TOWER_ROWS, [], mode)
        z = s.top(Y_R)
        items = [i for i in yard_items(s.k) if HX - s.x1 < i[1] < HX - s.x0]
        wall(B, YARD, lambda co: -co.x, HX - s.x1, HX - s.x0, z, z, WALL_ROWS, items, mode)
    for fr, s, k in ((WEST, SECTIONS[0], 0), (EAST, SECTIONS[-1], 1)):
        ya, yb = (Y_R, Y_F) if fr is WEST else (Y_F, Y_R)
        wall(B, fr, Y, 0.0, fr.L, s.top(ya), s.top(yb), WALL_ROWS, L.gable_items(k), mode)


def body(level):
    """The walls, the lids and the steps between them as one closed solid."""
    B = Builder()
    far_walls(B) if level == 3 else near_walls(B, level)
    blank = patch("blank")
    for i, s in enumerate(SECTIONS):
        # the lid; its sides carry the corners the walls under them have
        west = [(s.x0, Y_R)] + ([(s.x0, Y_F)] if s.kind == "tower" else [])
        east = [(s.x1, Y_F)] if s.kind == "tower" else []
        if i == 0 and level < 3:                  # where the gable's row is cut
            z = WALL_ROWS[-1][0]
            west.append((s.x0, s.yf + (s.top(s.yf) - z) / TAN))
        lid = west + [(s.x0, s.yf), (s.x1, s.yf)] + east + [(s.x1, Y_R)]
        B.face([(x, y, s.top(y)) for x, y in lid], blank)
        if i == 0:
            continue
        lo, hi = sorted((SECTIONS[i - 1], s), key=lambda q: q.top(0.0))

        def strip(f0, f1, fn, x=s.x0):
            B.face([(x, Y_F, f0(Y_F)), (x, Y_R, f0(Y_R)), (x, Y_R, f1(Y_R)), (x, Y_F, f1(Y_F))],
                   fn)
        if level >= 2:
            sx, sy = L.STEP[0] + L.STEP[2] / 2.0, L.STEP[1]
            strip(lo.top, hi.top, lambda co, lo=lo: (
                sx, sy + (co.z - lo.sheet(co.y) - L.STEP_Z[0]) * L.STEP_PPM))
            continue

        def flash(y, lo=lo):
            return lo.sheet(y) + L.FLASH
        strip(lo.top, flash, patch("flash"))
        strip(flash, hi.top, lambda co, lo=lo: ((co.y + 24.0) * PPM, L.REN_Y0
                                               + (co.z - lo.sheet(co.y)) * PPM))
    foot = [(-HX, Y_F)]
    for s in TOWERS:
        foot += [(s.x0, Y_F), (s.x0, Y_T), (s.x1, Y_T), (s.x1, Y_F)]
    foot += [(HX, Y_F), (HX, Y_R), (-HX, Y_R)]
    B.face([(x, y, 0.0) for x, y in reversed(foot)], blank)
    EF.conform(B)
    n = sum(1 for e in B.bm.edges if len(e.link_faces) != 2)
    if n:
        e = next(e for e in B.bm.edges if len(e.link_faces) != 2)
        raise ValueError("LOD%d's walls are open at %d edges, e.g. %s" % (
            level, n, [tuple(round(c, 3) for c in v.co) for v in e.verts]))
    return B


# ======================================================================= roof
def slab(i):
    """Section *i*'s roof: one wedge from the street to the yard, past its
    walls at both eaves and over whatever is lower beside it, and flush
    against whatever is higher."""
    s, B = SECTIONS[i], Builder()

    def side(j, out):
        if not 0 <= j < len(SECTIONS):
            return VERGE
        if SECTIONS[j].top(0.0) > s.top(0.0):
            return 0.0
        return OVER[s.kind]
    x0, x1 = s.x0 - side(i - 1, -1), s.x1 + side(i + 1, 1)
    ya, yb = s.y0, s.y1
    lo = [(x0, ya, s.soffit(ya)), (x1, ya, s.soffit(ya)), (x1, yb, s.soffit(yb)),
          (x0, yb, s.soffit(yb))]
    hi = [(x, y, z + ROOF_T) for x, y, z in lo]

    def sheet(co):
        return ((co.x + 24.0) * PPM, L.ROOF_Y0 + (yb - co.y) / (yb - ya) * L.ROOF_H)

    def edge(along):
        return lambda co: ((along(co) + 24.0) * PPM,
                           L.VERGE_Y0 + (co.z - s.soffit(co.y)) * PPM)
    fascia = lambda co: ((24.0 - co.x) * PPM, L.FASC_Y0 + (co.z - s.soffit(yb)) * PPM)  # noqa: E731
    B.face(hi, sheet)
    B.face(lo[::-1], patch("soffit"))
    for n, fn in enumerate((edge(X), edge(Y), fascia, edge(Y))):
        m = (n + 1) % 4
        B.face([lo[n], lo[m], hi[m], hi[n]], fn)
    return B


def sloped_box(xr, yr, under, thick, sides, top, bottom):
    """A box in plan whose top and bottom follow *under*(y)."""
    B = Builder()
    ring = [(xr[0], yr[0]), (xr[1], yr[0]), (xr[1], yr[1]), (xr[0], yr[1])]
    lo = [(x, y, under(y)) for x, y in ring]
    hi = [(x, y, z + thick) for x, y, z in lo]
    for n in range(4):
        m = (n + 1) % 4
        B.face([lo[n], lo[m], hi[m], hi[n]], sides)
    B.face(hi, top)
    B.face(lo[::-1], bottom)
    return B


def roof_kit(s, level):
    """A tower's vent housing, and up to LOD1 its hood and the hatch, clear
    of the sheet by a hair."""
    a, out = STAIRS[s.k], []
    if level < 2:
        x0, x1, y0, y1, h = HATCH
        fn = patch("hatch")
        out.append((sloped_box((a + x0, a + x1), (y0, y1), lambda y: s.sheet(y) + GAP, h, fn,
                               fn, patch("blank")), "tmp_hatch"))
    x0, x1, y0, y1, h = VENT
    zt = s.sheet(y0) + h
    B = Builder()
    ring = [(a + x0, y0), (a + x1, y0), (a + x1, y1), (a + x0, y1)]
    for n in range(4):
        p, q = ring[n], ring[(n + 1) % 4]
        B.face([(*p, s.sheet(p[1]) + GAP), (*q, s.sheet(q[1]) + GAP), (*q, zt), (*p, zt)],
               patch("vent"))
    B.face([(*p, zt) for p in ring], patch("cap"))
    B.face([(*p, s.sheet(p[1]) + GAP) for p in ring[::-1]], patch("blank"))
    out.append((B, "tmp_vent"))
    if level < 2:
        out.append((SB.box(Builder(), a + x0 - HOOD, a + x1 + HOOD, y0 - HOOD, y1 + HOOD,
                           zt + GAP, zt + HOOD_T, patch("flash"), patch("cap"), patch("soffit")),
                    "tmp_hood"))
    return out


def walkways():
    out = []
    for s in TOWERS:
        e = RS.Eave((HX, Y_R), (-HX, Y_R), s.soffit(Y_R), EAVE, s.sheet(s.y1), TAN)
        out.append(RS.Walkway(e, HX - STAIRS[s.k] - WALK_X[1], HX - STAIRS[s.k] - WALK_X[0],
                              WALK_Y - Y_R))
    return out


# ================================================================ projections
def can_under(y):
    return CAN_Z - (Y_T - y) * CAN_FALL / (Y_T - CAN_Y)


def canopy(a, level):
    back = Y_T + BURY if level < APART else Y_T - GAP
    return sloped_box((a - CAN_HALF, a + CAN_HALF), (CAN_Y, back), can_under, CAN_T,
                      patch("canopy_edge"), patch("canopy"), patch("canopy_under"))


def post(x, y, half, z1, sides):
    """A post from the ground to just under *z1*, touching nothing."""
    ring = SB.circle(x, y, half, sides) if sides != 4 else \
        [(x - half, y - half), (x + half, y - half), (x + half, y + half), (x - half, y + half)]
    fn = patch("post")
    return SB.prism(Builder(), ring, 0.0, z1 - GAP, fn, fn, patch("blank"))


def posts(level):
    n, out = POST_SIDES[level], []
    if not n:
        return out
    for a in STAIRS:
        for sgn in (-1.0, 1.0):
            out.append((post(a + sgn * POST_X, POST_Y, POST_R, can_under(POST_Y - POST_R), n),
                        "tmp_post"))
    if level > 2:
        return out                  # the far stack's one box has its legs painted
    # the stacks' own, beside the slabs' front corners up to their roof
    y, r = YB - LEG_IN - LEG / 2.0, LEG / 2.0
    for xc in balcony_x():
        for sgn in (-1.0, 1.0):
            out.append((post(xc + sgn * (L.BALC_W / 2.0 + GAP + r), y, r,
                             plate_top(y + r) - PLATE_T, min(n, 4)), "tmp_leg"))
    return out


def balcony_x():
    return [a + sgn * L.BALC_X for a in STAIRS for sgn in (-1.0, 1.0)]


def plate_top(y):
    return PLATE_Z - (y - Y_R) * PLATE_FALL / (PLATE_Y - Y_R)


def plate(xc, level):
    """A stack's own light roof, falling to the yard."""
    h = L.BALC_W / 2.0 + PLATE_OUT
    back = Y_R - BURY if level < APART else Y_R + GAP
    return sloped_box((xc - h, xc + h), (back, PLATE_Y), lambda y: plate_top(y) - PLATE_T,
                      PLATE_T, patch("canopy_edge"), patch("canopy"), patch("soffit"))


def stack(n, level):
    """Three glazed balconies over each other as one closed solid: at each
    storey the slab's edge, the boarded panel set back from it and the
    glazing set back from that; its back is buried in the wall, its top in
    its roof. On LOD2 it stands clear of both; on LOD3 it is one painted box
    from the ground to the roof's top, as far out as the roof."""
    B, xc = Builder(), balcony_x()[n]
    hw, back, edge = L.BALC_W / 2.0, Y_R - BURY if level < APART else Y_R + GAP, YB
    lid = {2: PLATE_T + GAP, 3: 0.0}.get(level, PLATE_T / 2.0)
    if level == 3:
        hw, edge = hw + PLATE_OUT / 2.0, PLATE_Y

    def top(y):
        return plate_top(y) - lid

    if level == 3:
        sx, sy = L.STACK_FAR[:2]
        q = L.STACK_PPM

        def tall(co):                             # the roof's slope is left out
            return sy + (L.Z_STACK * q if co.z > 1.0 else 0.0)
        segs = [(0.0, None, 0.0,
                 lambda co: (sx + (xc + hw - co.x) / (2.0 * hw) * L.BALC_W * q, tall(co)),
                 lambda co: (sx + (L.BALC_W + (edge - co.y) / (edge - back) * L.BALC_D) * q,
                             tall(co)))]
    else:
        segs = []
        d = BALC_INSETS[level]
        slab_top, rail = L.ROWS[0], L.ROWS[1]
        for f, z in enumerate(L.FLOORS):
            zb = z - L.BALC_DROP - L.BALC_SLAB
            fx, fy = L.BALC_FRONTS["ab"[(n + f) % 2]][:2]
            gx, gy = L.BALC_SIDE[:2]

            def v(co, f=f, zb=zb):
                h = co.z - zb
                if f < 2 or h <= rail + EPS:
                    return h * PPM
                # the top one's glazing is a little lower: fit it under the roof
                see = plate_top(max(co.y, Y_R)) - PLATE_T - zb
                return (rail + (h - rail) / (see - rail) * (L.STOREY - rail)) * PPM

            def front(co, fx=fx, fy=fy, v=v):
                return (fx + (xc + hw - co.x) * PPM, fy + v(co))

            def side(co, gx=gx, gy=gy, v=v):
                return (gx + min(YB - co.y, L.BALC_D) * PPM, gy + v(co))
            cuts = [(zb, zb + slab_top, d[0]), (zb + slab_top, zb + rail, d[1]),
                    (zb + rail, zb + L.STOREY if f < 2 else None, d[2])]
            # neighbours at one depth are one face, unless the top one's scale differs
            merged = []
            for c in cuts:
                if merged and merged[-1][2] == c[2] and not (f == 2 and c[1] is None):
                    merged[-1] = (merged[-1][0], c[1], c[2])
                else:
                    merged.append(c)
            segs += [(a, b, e, front, side) for a, b, e in merged]

    def ring(z, e):
        """(x, y, z) at the back, the front's two corners, the back again."""
        pts = [(xc - hw + e, back), (xc - hw + e, edge - e), (xc + hw - e, edge - e),
               (xc + hw - e, back)]
        return [(x, y, top(y) if z is None else z) for x, y in pts]
    ledge, prev, rear = patch("slab"), None, []
    for a, b, e, front, side in segs:
        r0, r1 = ring(a, e), ring(b, e)
        if prev is not None and abs(prev[1] - e) > EPS:
            for k in range(3):
                B.face([prev[0][k], prev[0][k + 1], r0[k + 1], r0[k]], ledge)
        for k, fn in enumerate((side, front, side)):
            B.face([r0[k], r0[k + 1], r1[k + 1], r1[k]], fn)
        rear += [(r0[0], r0[3]), (r1[0], r1[3])]
        prev = (r1, e)
    B.face(ring(segs[0][0], segs[0][2]), patch("under"))
    B.face(ring(None, segs[-1][2]), patch("canopy" if level == 3 else "blank"))
    B.face([p for p, _q in rear] + [q for _p, q in reversed(rear)], patch("blank"))
    return B


def pipe_spots():
    """(section, s along the yard wall): each roof's own downpipe."""
    out = []
    for s in SECTIONS:
        x = STAIRS[s.k] + {"left": -PIPE_X, "tower": 0.0, "right": PIPE_X}[s.kind]
        out.append((s, HX - x))
    return out


PIPES = [DP.eave_pipe((HX, Y_R), (-HX, Y_R), at, s.soffit(Y_R), TAN, EAVE)
         for s, at in pipe_spots()]
SHORT_PIPES = [DP.Pipe((HX, Y_R), (-HX, Y_R), at, lambda out, s=s: s.soffit(Y_R + DP.OUT
                                                                           + 2.0 * DP.A)
                       - DP.BURY - GAP) for s, at in pipe_spots()]


# =================================================================== assembly
def build_lod(level):
    paint = RS.Paint(L.ATLAS, strip=L.PIPE_STRIP)
    parts = [(slab(i), "tmp_slab%d" % i) for i in range(len(SECTIONS))]
    loose = [p for s in TOWERS for p in roof_kit(s, level)] + posts(level)
    near = parts if level < APART else loose
    near += [(canopy(a, level), "tmp_canopy") for a in STAIRS]
    near += [(stack(n, level), "tmp_stack%d" % n) for n in range(6)]
    if level < 3:
        near += [(plate(xc, level), "tmp_plate") for xc in balcony_x()]
    pipes = DP.solids(PIPES if level < APART else SHORT_PIPES, *PIPE_MODES[level], L.PIPE_STRIP,
                      L.ATLAS)
    if level < APART:
        parts += pipes + RS.solids(walkways(), level, paint)
    else:
        loose += pipes
    return EF.assemble(L.ASSET, level, body(level), parts, loose)


# ===================================================================== checks
# The block whose plot this one takes over: its plan and its street doors, in
# the exported frame, relative to the pivot.
OLD_BOUNDS = (20.10, 6.80)
OLD_DOORS = [(-13.20, 5.60), (0.0, 5.60), (13.20, 5.60)]
DOOR_TOL = 0.30


def limit_problems(piv, half):
    """The plan's *half* sizes and the street doors about pivot *piv* against
    the old block's; prints the differences."""
    bad = []
    for a, (ox, oz) in zip(STAIRS, OLD_DOORS):
        dx, dz = a - piv[0] - ox, -(Y_T - piv[1]) - oz
        print("LIMIT door at x %.2f: dx %+.4f dz %+.4f (at most %.2f)" % (ox, dx, dz, DOOR_TOL))
        if max(abs(dx), abs(dz)) > DOOR_TOL:
            bad.append("the door at x %.2f is off its old place" % ox)
    print("LIMIT half plan %.4f x %.4f within %.4f x %.4f" % (tuple(half) + OLD_BOUNDS))
    if half[0] > OLD_BOUNDS[0] + 1e-4 or half[1] > OLD_BOUNDS[1] + 1e-4:
        bad.append("the plan leaves the old bounds")
    return bad


def check_layout():
    """The constraints that are invisible in the numbers and plain once
    rendered; a list of what is wrong."""
    p = limit_problems((0.0, 0.0), (HX + VERGE, max(-CAN_Y, PLATE_Y)))
    if abs(CAN_Y + PLATE_Y) > EPS:
        p.append("canopies and balcony roofs differ in reach: the pivot leaves the middle")
    if not INTO < ROOF_T - 0.05:
        p.append("the walls run through the roof")
    for s in SECTIONS:
        rows = TOWER_ROWS if s.kind == "tower" else WALL_ROWS
        if (s.top(s.yf) - rows[-1][0]) * PPM > L.REN_H + L.REN_TOP - 2:
            p.append("a %s wall outgrows the render band" % s.kind)
    for a, b in zip(SECTIONS, SECTIONS[1:]):
        lo, hi = sorted((a, b), key=lambda q: q.top(0.0))
        if hi.soffit(0.0) - lo.sheet(0.0) < L.FLASH + 0.10:
            p.append("no wall shows between the %s and %s roofs" % (lo.kind, hi.kind))
    if CAN_Z - CAN_FALL < rects(("entrance", 0.0, 0.0))[0][3] or \
            CAN_Z + CAN_T > min(L.Z_TOWER, rects(("stair", 0.0, L.STAIR_SILLS[0]))[0][2]) - 0.1:
        p.append("a canopy does not fit between its door and the tower's render")
    low = SECTIONS[0]
    if plate_top(low.y1) > low.soffit(low.y1) - 0.02:
        p.append("a balcony roof meets the eave over it")

    walls = {"street": (STREET, [i for k in range(3) for i in street_items(k, False)], WALL_ROWS),
             "tower": (TOWER, [i for k in range(3) for i in street_items(k, True)], TOWER_ROWS),
             "yard": (YARD, [i for k in range(3) for i in yard_items(k)], WALL_ROWS),
             "gable": (EAST, L.gable_items(0), WALL_ROWS)}
    spans = []
    for name, (fr, items, rows) in walls.items():
        rs = [(i[0], rects(i)[0]) for i in items]
        for n, (ka, a) in enumerate(rs):
            if a[0] < 0.3 or a[1] > fr.L - 0.3:
                p.append("%s: %s at %.2f crowds a corner" % (name, ka, a[0]))
            for z, _band in rows[1:]:
                if ka != "entrance" and a[2] - 0.02 < z < a[3] + 0.02:
                    p.append("%s: %s crosses the row at %.2f" % (name, ka, z))
            for kb, b in rs[n + 1:]:
                if overlap(a, b, 0.05):
                    p.append("%s: %s and %s overlap at %.2f" % (name, ka, kb, a[0]))
            for s in TOWERS:
                w0, w1 = HX + s.x0, HX + s.x1
                if name == "street" and a[0] < w1 + 0.1 and a[1] > w0 - 0.1:
                    p.append("street: %s at %.2f runs into a tower" % (ka, a[0]))
        if name == "yard":
            spans = [(k, a[0], a[1]) for k, a in rs]
    stacks = [("balcony", HX - x - L.BALC_W / 2.0 - PLATE_OUT, HX - x + L.BALC_W / 2.0
               + PLATE_OUT, 0.15) for x in balcony_x()]
    for k, a, b in spans:
        if any(a < q[2] + 0.05 and q[1] < b + 0.05 for q in stacks):
            p.append("yard: %s at %.2f runs into a balcony" % (k, a))
    for pipe in PIPES:
        p += DP.problems(pipe, "the downpipe at %.2f" % pipe.s, spans + stacks)
    if max(-HATCH[0], VENT[1] + HOOD, -WALK_X[0], WALK_X[1]) > HT:
        p.append("the roof kit leaves its tower")
    p += DF.problems(L.FLOOR, "a street door", rects(("entrance", 0.0, 0.0))[1],
                     L.REVEAL_DEPTH["entrance"])
    return p


def build_all():
    return BUILD.build_all(check_layout, build_lod)


# ====================================================================== facts
def facts():
    """The sidecar's per-asset half, in the build frame. The street doors
    stand at grade, four risers under the lowest storey, so they open to no
    listed storey."""
    lo, hi = asset_build.plan_box(BUILD.lod(0))
    bad = limit_problems(BUILD.pivot, [max(abs(lo[i]), abs(hi[i])) for i in (0, 1)])
    if bad:
        raise ValueError("; ".join(bad))
    foot = [(-HX, Y_F)]
    for s in TOWERS:
        foot += [(s.x0, Y_F), (s.x0, Y_T), (s.x1, Y_T), (s.x1, Y_F)]
    foot += [(HX, Y_F), (HX, Y_R), (-HX, Y_R)]
    area = 2.0 * HX * (Y_R - Y_F) + 3.0 * L.TOWER_W * (Y_F - Y_T)
    ids = ("stair_a", "stair_b", "stair_c")       # from the viewer's left
    return {
        "hero": False, "dwellings": 6 * len(L.FLOORS), "footprint": foot,
        "storeys": [(z, area) for z in L.FLOORS],
        "doors": [model_facts.wall_door(ids[i], "entrance", (-HX, Y_T), (HX, Y_T), HX + a, 0.0,
                                        L.LEAF_W, L.LEAF_H, main=(i == 1))
                  for i, a in enumerate(STAIRS)],
    }


def render_views(out_dir, level=0, res=(1600, 1000)):
    """The working views CLAUDE.md asks for before export, and more at eye
    level; not committed."""
    return SB.render_views(BUILD, out_dir, level, res, figures=((1.9, -7.6), (0.0, 8.6)),
                           views=(
        SB.AERIAL, SB.AERIAL_REAR,
        SB.look("eye_front", (11.0, -24.0, 1.7), (-3.0, -5.6, 5.5), 28.0),
        SB.look("eye_rear", (-11.0, 24.0, 1.7), (3.0, 5.6, 5.0), 28.0),
        SB.look("entrance", (3.6, -13.6, 1.7), (0.2, -5.6, 3.0)),
        SB.look("balconies", (-1.0, 17.0, 4.5), (4.6, 5.6, 4.6)),
        SB.look("steps", (3.0, -13.0, 19.0), (-2.0, 0.0, 11.5), 40.0)))


if __name__ == "__main__":
    BUILD.main(build_all, facts)
