# SPDX-License-Identifier: GPL-3.0-or-later

"""Deterministic rebuild of puukerrostalo_harjarivi, all four LOD tiers.

    python3 facade_atlas.py export                       # the textures first
    blender --background source.blend --python build.py  # build, export, render

A composite Finnish timber apartment block of 2018-25: three gable-fronted
houses in a row, each boarded in its own colour, under dark seamed metal roofs
whose ridges stand off their houses' middles by turns to the left and right.
Between two houses the roofs meet in a level valley gutter with a downpipe at
either end. Each house has its street door in a deep timber niche, and on the
yard two full-height timber frames that hold three balconies each.

The walls are one closed solid, stepped in plan, its lid buried in the three
roof slabs; slabs, canopies, balcony stacks, walkways and downpipes are
unioned into it. Vent housings, hatches and solar panels touch nothing and
are appended after the weld as closed solids. Every number shared with the
atlas comes from facade_atlas.py.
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
AXES = (-13.20, 0.0, 13.20)
FRONTS = (-5.80, -5.40, -5.80)
HX, Y_R = 1.5 * L.HOUSE_W, 5.20                   # 19.80; the yard wall
Z_VALLEY, Z_RIDGE = 9.70, 12.70
RIDGE_OFF = (-1.80, 1.80, -1.80)
FLAT = 0.40                                       # half the valley gutter's width
EAVE = VERGE = 0.30                               # past the end walls and the gables
ROOF_T = L.FASC_H / PPM                           # the slabs, upright: 0.281
INTO = ROOF_T - 0.18                             # the walls run on into the slab
STRETCH = (L.Z_PLINTH, 12.60)                     # the far tiers' whole wall on one band


class House:
    """One house: its walls x0 to x1, its front plane and its roof's line."""

    def __init__(self, k):
        self.k, self.axis, self.yf = k, AXES[k], FRONTS[k]
        self.x0, self.x1 = self.axis - L.HOUSE_W / 2.0, self.axis + L.HOUSE_W / 2.0
        self.ridge = self.axis + RIDGE_OFF[k]
        self.y0, self.y1 = self.yf - VERGE, Y_R + VERGE       # the slab's edges
        rise = Z_RIDGE - Z_VALLEY
        self.tan0 = rise / (self.ridge - self.x0 - FLAT)      # rising toward +x
        self.tan1 = rise / (self.x1 - FLAT - self.ridge)
        # the roof's own ends: a neighbour's edge, or an eave past the end wall
        self.xs = self.x0 if k else self.x0 - EAVE
        self.xe = self.x1 if k < 2 else self.x1 + EAVE

    def sheet(self, x):
        z = Z_RIDGE - (self.ridge - x) * self.tan0 if x < self.ridge else \
            Z_RIDGE - (x - self.ridge) * self.tan1
        inner = (self.k and x < self.x0 + FLAT) or (self.k < 2 and x > self.x1 - FLAT)
        return Z_VALLEY if inner else z

    def soffit(self, x):
        return self.sheet(x) - ROOF_T

    def top(self, x):
        """The walls' top, inside the slab."""
        return self.soffit(x) + INTO

    def breaks(self, xa, xb, z=None):
        """Where the roof's line bends between xa and xb, both included, and
        where the walls' top crosses height *z*."""
        out = [xa, xb, self.ridge]
        out += [self.x0 + FLAT] if self.k else []
        out += [self.x1 - FLAT] if self.k < 2 else []
        if z is not None:
            d = Z_RIDGE - ROOF_T + INTO - z
            out += [self.ridge - d / self.tan0, self.ridge + d / self.tan1]
        return sorted(out)

    def long(self):
        """The long slope: (where it starts, its tangent, the way it falls)."""
        if self.ridge < self.axis:
            return self.x1 - FLAT, self.tan1, 1.0
        return self.x0 + FLAT, self.tan0, -1.0


HOUSES = [House(k) for k in range(3)]
STREET = [InwardFrame((h.x0, h.yf), (h.x1, h.yf)) for h in HOUSES]
YARD = [InwardFrame((h.x1, Y_R), (h.x0, Y_R)) for h in HOUSES]
WEST = InwardFrame((-HX, Y_R), (-HX, FRONTS[0]))
EAST = InwardFrame((HX, FRONTS[2]), (HX, Y_R))
YARD_ALL = ((HX, Y_R), (-HX, Y_R))                # the whole yard wall, for the pipes
NICHE = (L.HOUSE_W / 2.0 - L.NICHE_W / 2.0, L.HOUSE_W / 2.0 + L.NICHE_W / 2.0,
         0.0, L.NICHE_H)                          # on each house's street frame

# The canopies: a thin sheet-clad plate over each niche.
CAN_HALF, CAN_Y = 1.50, -6.80
CAN_Z, CAN_T = 2.54, 0.14                         # the underside; level
BURY = 0.10

# The balcony stacks.
YB = Y_R + L.BALC_D                               # 6.80, the frames' front
BOARD_IN, BOARD_T = 0.07, 0.06                    # LOD0's slats behind the frame; thickness
BACK_Y = Y_R + 0.08                               # the balconies' back wall

# On each house's long slope, d metres up from its valley edge, level
HATCH = (6.50, 7.25, -1.55, -0.80, 0.18)          # d0, d1, y0, y1, height off the sheet
VENT = (6.50, 7.30, 2.40, 3.20, 0.62)             # the height over its upper edge
HOOD, HOOD_T = 0.08, 0.10
WALK_D, WALK_Y = 6.05, (-1.60, 3.25)              # its downslope edge; from, to
SOLAR_D, SOLAR_Y = 0.90, -4.70                    # the panels' lower corner
SOLAR_OFF, SOLAR_T = 0.05, 0.05                   # clear of the sheet; thickness
SOLAR_ROWS = 3
END_PIPE_Y = 4.60

# ---------------------------------------------------------------------- tiers
# ring: surround on the wall, the opening recessed in it; flush: a flat quad;
# far: painted in the house's elevation. LOD1 keeps the ring: a recess the
# surround's size shades the ochre, which then came back at the next switch.
ITEM_MODES = ("ring", "ring", "flush", "far")
APART = 2        # from this tier on canopies, stacks and pipes stand clear of the
                 # walls by a hair instead of being joined to them
PIPE_MODES = DP.MODES[:2] + ((3, False), (3, False))


# ================================================================ UV mappings
def patch(name):
    return SB.uv_patch(L.PATCHES[name])


def X(co):
    return co.x


def Y(co):
    return co.y


def uv_plinth(along):
    return lambda co: ((along(co) + 24.0) * PPM, L.PLINTH_Y0 + co.z * PPM)


def uv_boards(k, along, z0=None, into=0.0):
    """House *k*'s boards from *z0*; without it the whole wall's height on
    the one band, for the far tiers: boards look the same all the way up."""
    y = L.WALL_Y0[k]
    if z0 is None:
        a, b = STRETCH
        q = (L.WALL_H - 20.0) / (b - a)
        return lambda co: ((along(co) + 24.0) * PPM, y + 12.0 + (co.z - a) * q)
    return lambda co: ((along(co) + 24.0) * PPM, y + (into + co.z - z0) * PPM)


def uv_rect(rect, u, v, ppm=PPM):
    """Region *rect* laid by two functions giving metres from its corner."""
    x, y = rect[:2]
    return lambda co: (x + u(co) * ppm, y + v(co) * ppm)


def uv_timber(u, z0, z1):
    """The stacks' side boards, *z0* to *z1* on the region's whole height."""
    x, y, w, h = L.TIMBER
    return lambda co: (x + min(max(u(co), 0.0), L.BALC_D) * PPM,
                       y + (co.z - z0) / (z1 - z0) * h)


# ================================================================== openings
def rects(item):
    return SB.item_rects(L.OPENINGS[item[0]], item[1], item[2])


def add_window(B, fr, item, mode):
    """One window's faces on *fr*."""
    outer, inner = rects(item)
    fn = SB.uv_region(fr, L.ITEM_ORIGIN[item[0]] + (0, 0), outer[0], outer[2], PPM)
    rev, sill = patch("reveal"), patch("sill")
    if mode == "flush":
        B.face([fr.P(*p) for p in rect_poly(outer)], fn)
    else:
        SB.recess(B, fr, rect_poly(inner), 0.0, L.REVEAL, fn, [sill, rev, rev, rev])
        (ol, orr, ob, ot), (il, ir, ib, it) = outer, inner
        for pts in (((ol, ob), (il, ib), (il, it), (ol, ot)),
                    ((ir, ib), (orr, ob), (orr, ot), (ir, it)),
                    ((il, it), (ir, it), (orr, ot), (ol, ot)),
                    ((ol, ob), (orr, ob), (ir, ib), (il, ib))):
            B.face([fr.P(*p) for p in pts], fn)


def add_niche(B, fr):
    """The door's niche: timber sides and lintel, the door on its back wall,
    and the concrete floor filling its whole plan."""
    s0, _s1, _z0, z1 = NICHE
    back = uv_rect(L.NICHE, lambda co: fr.s_of(co) - s0, lambda co: co.z)
    side = uv_rect(L.TIMBER, lambda co: -fr.out_of(co), lambda co: co.z * 2.0 / z1)
    DF.recess(B, fr, NICHE, 0.0, L.NICHE_D, back, [None, side, patch("canopy_under"), side],
              L.FLOOR)


def street_items(k):
    return [(kd, L.HOUSE_W / 2.0 + x, z) for kd, x, z in L.street_items(k)]


def yard_items(k):
    return [(kd, L.HOUSE_W / 2.0 - x, z) for kd, x, z in L.yard_items(k)]


def end_items(k):
    fr = EAST if k else WEST
    return [(kd, fr.s_at(y), z) for kd, y, z in L.end_items(k)]


# ===================================================================== walls
def clip(poly, z, keep_above):
    """The part of an (s, z) polygon over or under level *z*."""
    out = []
    for p, q in zip(poly, poly[1:] + poly[:1]):
        if (p[1] >= z - EPS) if keep_above else (p[1] <= z + EPS):
            out.append(p)
        if (p[1] - z) * (q[1] - z) < 0.0 and min(abs(p[1] - z), abs(q[1] - z)) > EPS:
            t = (z - p[1]) / (q[1] - p[1])
            out.append((p[0] + t * (q[0] - p[0]), z))
    return SB.dedupe(out)


def wall(B, fr, outline, rows, items, mode, niche=False):
    """One flat wall, an (s, z) *outline* that starts with its foot's two
    corners, cut at *rows*, (foot, UVs), round its windows and the niche."""
    for item in items:
        add_window(B, fr, item, mode)
    if niche:
        add_niche(B, fr)
    holes = [rects(i)[0] for i in items]
    s0, s1 = outline[0][0], outline[1][0]
    zmax = max(z for _s, z in outline)
    for n, (lo, fn) in enumerate(rows):
        hi = rows[n + 1][0] if n + 1 < len(rows) else 99.0
        if lo > zmax - EPS:
            break
        poly = clip(clip(outline, lo, True), hi, False)
        inside = [rect_poly(r) for r in holes if r[2] > lo and r[3] < hi]
        if niche and lo < NICHE[3]:
            a, b, _z0, z1 = NICHE
            if z1 > hi:                           # it splits the row
                EF.fill(B, fr, rect_poly((s0, a, lo, hi)), [], fn)
                poly = rect_poly((b, s1, lo, hi))
            else:
                i = poly.index((s0, lo))
                poly = poly[i:] + poly[:i]
                poly[1:1] = [(a, lo), (a, z1), (b, z1), (b, lo)]
        EF.fill(B, fr, poly, inside, fn)


def near_rows(k, along):
    return [(0.0, uv_plinth(along))] + [(z, uv_boards(k, along, z, d)) for z, d in L.ROWS]


def rows_for(level, k, along, far):
    """The wall's rows at a tier; *far* maps LOD3's painted elevation."""
    if level < 2:
        return near_rows(k, along)
    if level == 2:
        return [(0.0, uv_plinth(along)), (L.Z_PLINTH, uv_boards(k, along))]
    if far is None:                               # the steps between the fronts
        return [(0.0, uv_boards(k, along))]
    x, y = L.FAR[far][:2]
    s = {"street": lambda co: co.x - HOUSES[k].x0, "yard": lambda co: HOUSES[k].x1 - co.x,
         "end": lambda co: co.y - L.END_Y0}[far[0]]
    return [(0.0, lambda co: (x + s(co) * L.PPM3, y + co.z * L.PPM3)),
            (L.Z_FAR, uv_boards(k, along))]


def body(level):
    """The walls and the lid as one closed solid."""
    B = Builder()
    mode = ITEM_MODES[level]
    near = level < 3
    cut = L.ROWS[-1][0] if level < 2 else None    # where the gables' rows end
    for h in HOUSES:
        k, w = h.k, L.HOUSE_W
        line = h.breaks(h.x0, h.x1)
        top = [(x - h.x0, h.top(x)) for x in line]
        wall(B, STREET[k], [(0.0, 0.0), (w, 0.0)] + top[::-1],
             rows_for(level, k, X, ("street", k)), street_items(k) if near else [], mode, near)
        wall(B, YARD[k], [(0.0, 0.0), (w, 0.0)] + [(w - s, z) for s, z in top],
             rows_for(level, k, X, ("yard", k)), yard_items(k) if near else [], mode)
        line = h.breaks(h.x0, h.x1, cut)
        for a, b in zip(line, line[1:]):
            B.face([(a, h.yf, h.top(a)), (b, h.yf, h.top(b)), (b, Y_R, h.top(b)),
                    (a, Y_R, h.top(a))], patch("blank"))
    for fr, k, x in ((WEST, 0, -HX), (EAST, 2, HX)):
        z = HOUSES[k].top(x)
        wall(B, fr, [(0.0, 0.0), (fr.L, 0.0), (fr.L, z), (0.0, z)],
             rows_for(level, k, Y, ("end", k)), end_items(k) if near else [], mode)
    # the outer houses stand forward of the middle one: a strip of their sides
    for k, x, y0, y1 in ((0, HOUSES[1].x0, FRONTS[0], FRONTS[1]),
                         (2, HOUSES[1].x1, FRONTS[1], FRONTS[2])):
        fr = InwardFrame((x, y0), (x, y1))
        z = HOUSES[k].top(x)
        wall(B, fr, [(0.0, 0.0), (fr.L, 0.0), (fr.L, z), (0.0, z)],
             rows_for(level, k, Y, None), [], mode)
    B.face([(x, y, 0.0) for x, y in reversed(footprint())], patch("blank"))
    EF.conform(B)
    bad = [e for e in B.bm.edges if len(e.link_faces) != 2]
    if bad:
        raise ValueError("LOD%d's walls are open at %d edges, e.g. %s" % (
            level, len(bad), [tuple(round(c, 3) for c in v.co) for v in bad[0].verts]))
    return B


def footprint():
    """The walls' outline, counter-clockwise from the street's left corner."""
    out = []
    for h in HOUSES:
        out += [(h.x0, h.yf), (h.x1, h.yf)]
    return out + [(HX, Y_R), (-HX, Y_R)]


# ======================================================================= roof
def slab(h):
    """A house's roof: two slopes and what it has of the level valleys, one
    solid from verge to verge, flush against its neighbour's."""
    B = Builder()
    line = h.breaks(h.xs, h.xe)
    y0, y1 = h.y0, h.y1

    def edge(co):
        return ((co.x + 24.0) * PPM, L.VERGE_Y0 + (co.z - h.soffit(co.x)) * PPM)

    def eave(x):
        return lambda co: ((co.y + 24.0) * PPM, L.FASC_Y0 + (co.z - h.soffit(x)) * PPM)
    for a, b in zip(line, line[1:]):
        za, zb = h.sheet(a), h.sheet(b)
        if abs(za - zb) < EPS:
            top = patch("valley")
        else:
            lo = min(za, zb)

            def top(co, lo=lo):
                return ((co.y + 24.0) * PPM,
                        L.ROOF_Y0 + L.ROOF_IN
                        + (co.z - lo) / (Z_RIDGE - lo) * (L.ROOF_H - L.ROOF_IN))
        ta, tb = za - ROOF_T, zb - ROOF_T
        B.face([(a, y0, za), (b, y0, zb), (b, y1, zb), (a, y1, za)], top)
        B.face([(a, y1, ta), (b, y1, tb), (b, y0, tb), (a, y0, ta)], patch("soffit"))
        B.face([(a, y0, ta), (b, y0, tb), (b, y0, zb), (a, y0, za)], edge)
        B.face([(b, y1, tb), (a, y1, ta), (a, y1, za), (b, y1, zb)], edge)
    for x, inner in ((h.xs, h.k > 0), (h.xe, h.k < 2)):
        z, zz = h.soffit(x), h.sheet(x)
        pts = [(x, y1, z), (x, y0, z), (x, y0, zz), (x, y1, zz)]
        B.face(pts if x < h.axis else pts[::-1], patch("valley") if inner else eave(x))
    return B


class Slope:
    """A house's long slope: d metres up from its valley or eave line, level."""

    def __init__(self, h):
        self.x, self.tan, self.way = h.long()
        ends = ((self.x, h.yf), (self.x, Y_R)) if self.way > 0 else ((self.x, Y_R), (self.x, h.yf))
        self.eave = RS.Eave(*ends, Z_VALLEY - ROOF_T, 0.0, Z_VALLEY, self.tan)

    def at(self, d, y, up=0.0):
        """The point *up* metres over the sheet, straight up."""
        return (self.x - self.way * d, y, Z_VALLEY + d * self.tan + up)

    def ring(self, d0, d1, y0, y1):
        """A rectangle's (d, y) corners, counter-clockwise seen from above."""
        out = [(d0, y0), (d1, y0), (d1, y1), (d0, y1)]
        return out[::-1] if self.way > 0 else out


def on_slope(s, plan, under, over, sides, top, bottom):
    """A box standing on slope *s* over *plan* (d0, d1, y0, y1), from *under*
    to *over* the sheet; *over* may be a level height as ("z", height)."""
    B, ring = Builder(), s.ring(*plan)
    lo = [s.at(d, y, under) for d, y in ring]
    hi = [s.at(d, y)[:2] + (over[1],) if isinstance(over, tuple) else s.at(d, y, over)
          for d, y in ring]
    for n in range(4):
        m = (n + 1) % 4
        B.face([lo[n], lo[m], hi[m], hi[n]], sides)
    B.face(hi, top)
    B.face(lo[::-1], bottom)
    return B


def solar(h):
    """The house's panels, three rows of six in one thin slab parallel to the
    sheet and clear of it."""
    s, B = Slope(h), Builder()
    c = s.eave.cos
    n, u = L.PANEL_H * c, L.SOLAR_N * L.PANEL_W
    y0, y1 = SOLAR_Y, SOLAR_Y + u
    d1 = SOLAR_D + SOLAR_ROWS * n
    lo_h, hi_h = SOLAR_OFF / c, (SOLAR_OFF + SOLAR_T) / c
    edge, cells = patch("solar"), []
    for r in range(SOLAR_ROWS):
        def art(co, a=SOLAR_D + r * n):
            along = (co.y - y0) if s.way > 0 else (y1 - co.y)
            up = (s.way * (s.x - co.x) - a) / c
            return (L.SOLAR[0] + along * L.SOLAR_PPM, L.SOLAR[1] + up * L.SOLAR_PPM)
        cells.append((SOLAR_D + r * n, SOLAR_D + (r + 1) * n, art))
    for a, b, art in cells:
        B.face([s.at(d, y, hi_h) for d, y in s.ring(a, b, y0, y1)], art)
        for y, flip in ((y0, s.way > 0), (y1, s.way < 0)):
            pts = [s.at(a, y, lo_h), s.at(b, y, lo_h), s.at(b, y, hi_h), s.at(a, y, hi_h)]
            B.face(pts[::-1] if flip else pts, edge)
        B.face([s.at(d, y, lo_h) for d, y in s.ring(a, b, y0, y1)][::-1], edge)
    for d, flip in ((SOLAR_D, s.way < 0), (d1, s.way > 0)):
        pts = [s.at(d, y0, lo_h), s.at(d, y0, hi_h), s.at(d, y1, hi_h), s.at(d, y1, lo_h)]
        B.face(pts[::-1] if flip else pts, edge)
    return B


def roof_kit(h, level):
    """The vent housing and the panels, and up to LOD1 the housing's hood and
    the hatch, all clear of the sheet by a hair or more."""
    s = Slope(h)
    d0, d1, y0, y1, up = VENT
    zt = s.at(d1, y0)[2] + up
    out = [(on_slope(s, VENT[:4], GAP, ("z", zt), patch("vent"), patch("cap"), patch("blank")),
            "tmp_vent"), (solar(h), "tmp_solar")]
    if level < 2:
        xs = sorted(s.at(d, 0.0)[0] for d in (d0 - HOOD, d1 + HOOD))
        out.append((SB.box(Builder(), *xs, y0 - HOOD, y1 + HOOD, zt + GAP, zt + HOOD_T,
                           patch("canopy_edge"), patch("cap"), patch("soffit")), "tmp_hood"))
        out.append((on_slope(s, HATCH[:4], GAP, HATCH[4], patch("hatch"), patch("hatch"),
                             patch("blank")), "tmp_hatch"))
    return out


def walkways():
    out = []
    for h in HOUSES:
        e = Slope(h).eave
        ss = sorted((y - e.p0.y) * e.t.y for y in WALK_Y)
        out.append(RS.Walkway(e, *ss, -WALK_D))
    return out


# ================================================================ projections
def canopy(h, level):
    back = h.yf + BURY if level < APART else h.yf - GAP
    return SB.box(Builder(), h.axis - CAN_HALF, h.axis + CAN_HALF, CAN_Y, back, CAN_Z,
                  CAN_Z + CAN_T, patch("canopy_edge"), patch("canopy"), patch("canopy_under"))


def balcony_x():
    return [a + sgn * L.BALC_X for a in AXES for sgn in (-1.0, 1.0)]


def stack(xc, level):
    """Three balconies in one full-height timber frame, a closed solid from
    the ground to the frame's top. On LOD0 the slatted fronts stand back in
    the frame, on LOD1 flush with it, and behind them each balcony has its
    floor; on LOD2 the front is one painted face and its open part a
    recess at the rail's height; on LOD3 that is painted too."""
    B, half = Builder(), L.BALC_W / 2.0
    y0 = Y_R - BURY if level < APART else Y_R + GAP
    x0, x1, zt = xc - half, xc + half, L.Z_STACK
    a, b = x0 + L.POST_W, x1 - L.POST_W
    frame = patch("frame")
    far = uv_rect(L.STACK_FAR, lambda co: x1 - co.x, lambda co: co.z, L.STACK_PPM)

    def depth(co):
        return YB - co.y

    def across(co):                               # from the viewer's left
        return x1 - co.x

    def quad(xa, xb, za, zb, fn, y=YB):           # facing the yard
        B.face([(xb, y, za), (xa, y, za), (xa, y, zb), (xb, y, zb)], fn)

    def level_quad(ya, yb, z, fn, up=True):
        pts = [(a, ya, z), (b, ya, z), (b, yb, z), (a, yb, z)]
        B.face(pts if up else pts[::-1], fn)

    def sides(za, zb):
        fn = uv_timber(depth, za, zb)
        B.face([(x1, y0, za), (x1, YB, za), (x1, YB, zb), (x1, y0, zb)], fn)
        B.face([(x0, YB, za), (x0, y0, za), (x0, y0, zb), (x0, YB, zb)], fn)
    if level == 3:
        quad(x0, x1, 0.0, zt, far)
        sides(0.0, zt)
    elif level == 2:
        fr, p = InwardFrame((x1, YB), (x0, YB)), L.POST_W
        EF.fill(B, fr, rect_poly((0.0, fr.L, 0.0, zt)),
                [rect_poly((p, fr.L - p, z + L.RAIL, z + L.BACK_H)) for z in L.FLOORS], far)
        for z in L.FLOORS:
            storey(level, z, a, b, x0, x1, quad, level_quad, across, B, frame)
        sides(0.0, zt)
    else:
        for z in L.FLOORS:
            storey(level, z, a, b, x0, x1, quad, level_quad, across, B, frame)
        quad(x0, x1, zt - L.BEAM, zt, uv_rect(L.FRONT, across, lambda co: co.z - zt + L.BEAM))
        cuts = (0.0, L.FLOORS[1], L.FLOORS[2], zt)
        for za, zb in zip(cuts, cuts[1:]):
            sides(za, zb)
    B.face([(x0, y0, zt), (x1, y0, zt), (x1, YB, zt), (x0, YB, zt)], patch("lid"))
    B.face([(x0, YB, 0.0), (x1, YB, 0.0), (x1, y0, 0.0), (x0, y0, 0.0)], patch("base"))
    B.face([(x0, y0, 0.0), (x1, y0, 0.0), (x1, y0, zt), (x0, y0, zt)], patch("blank"))
    EF.conform(B)
    if any(len(e.link_faces) != 2 for e in B.bm.edges):
        raise ValueError("LOD%d's balcony stack is open" % level)
    return B


def storey(level, z, a, b, x0, x1, quad, level_quad, across, B, frame):
    """One balcony of stack(), floor at *z*, between the posts at a and b."""
    rail, head = z + L.RAIL, z + L.BACK_H
    foot = max(0.0, z - L.BEAM)
    front = uv_rect(L.FRONT, across, lambda co: co.z - z + L.BEAM)
    back = uv_rect(L.BACK, lambda co: b - co.x, lambda co: co.z - z, L.BACK_PPM)
    side = uv_timber(lambda co: YB - co.y, z, head)
    top = patch("rail")
    if level == 0:
        quad(x0, x1, foot, z, front)
        for p, q in ((x0, a), (b, x1)):
            quad(p, q, z, head, frame)
        yo = YB - BOARD_IN
        level_quad(yo, YB, z, frame)
        quad(a, b, z, rail, front, yo)
        cheek = [(YB, z), (YB, head), (BACK_Y, head), (BACK_Y, z), (yo - BOARD_T, z),
                 (yo - BOARD_T, rail), (yo, rail), (yo, z)]
    elif level == 1:
        quad(x0, x1, foot, rail, front)
        for p, q in ((x0, a), (b, x1)):
            quad(p, q, rail, head, frame)
        yo = YB
        cheek = [(YB, rail), (YB, head), (BACK_Y, head), (BACK_Y, z), (yo - BOARD_T, z),
                 (yo - BOARD_T, rail)]
    if level < 2:
        yi = yo - BOARD_T
        level_quad(yi, yo, rail, top)
        B.face([(a, yi, z), (b, yi, z), (b, yi, rail), (a, yi, rail)], frame)
        level_quad(BACK_Y, yi, z, patch("deck"))
        quad(a, b, z, head, back, BACK_Y)
    else:
        cheek = [(YB, rail), (YB, head), (BACK_Y, head), (BACK_Y, rail)]
        level_quad(BACK_Y, YB, rail, patch("deck"))
        quad(a, b, rail, head, back, BACK_Y)
    level_quad(BACK_Y, YB, head, patch("ceiling"), up=False)
    # the frame's inner sides: at a facing +X, at b facing -X
    SB.fill_planar(B, [cheek], lambda y, zz: (a, y, zz), side)
    SB.fill_planar(B, [cheek], lambda y, zz: (b, y, zz), side)


# ================================================================== downpipes
def pipes(short=False):
    """(pipe, name): one at each end of each valley, one on each end wall.
    *short* ones stop a hair under the soffit they would run into."""
    m = HOUSES[1]
    under = Z_VALLEY - ROOF_T
    out = [(STREET[1], (m.x0, m.yf), (m.x1, m.yf), s, lambda o: under, "street valley")
           for s in (DP.CORNER, L.HOUSE_W - DP.CORNER)]
    out += [(None, *YARD_ALL, HX - x, lambda o: under, "yard valley") for x in (m.x0, m.x1)]
    made = []
    for _fr, p0, p1, s, fn, name in out:
        made.append((DP.Pipe(p0, p1, s, (lambda o: under - DP.BURY - GAP) if short else fn),
                     name))
    for fr, k, x in ((WEST, 0, -HX), (EAST, 2, HX)):
        h = HOUSES[k]
        ends = ((x, Y_R), (x, h.yf)) if k == 0 else ((x, h.yf), (x, Y_R))
        tan = h.tan1 if k else h.tan0
        s = fr.s_at(END_PIPE_Y)
        if short:
            z = h.soffit(x) - (DP.OUT + 2.0 * DP.A) * tan - DP.BURY - GAP
            made.append((DP.Pipe(*ends, s, lambda o, z=z: z), "end"))
        else:
            made.append((DP.eave_pipe(*ends, s, h.soffit(x), tan, EAVE), "end"))
    return made


# =================================================================== assembly
def build_lod(level):
    paint = RS.Paint(L.ATLAS, strip=L.PIPE_STRIP)
    parts = [(slab(h), "tmp_slab%d" % h.k) for h in HOUSES]
    loose = [p for h in HOUSES for p in roof_kit(h, level)]
    near = parts if level < APART else loose
    near += [(canopy(h, level), "tmp_canopy") for h in HOUSES]
    near += [(stack(x, level), "tmp_stack%d" % n) for n, x in enumerate(balcony_x())]
    near += DP.solids([p for p, _n in pipes(level >= APART)], *PIPE_MODES[level], L.PIPE_STRIP,
                      L.ATLAS)
    if level < APART:
        parts += RS.solids(walkways(), level, paint)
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
    for h, (ox, oz) in zip(HOUSES, OLD_DOORS):
        dx, dz = h.axis - piv[0] - ox, -(h.yf - piv[1]) - oz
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
    p = limit_problems((0.0, 0.0), (HX + EAVE, max(-CAN_Y, YB)))
    if abs(CAN_Y + YB) > EPS:
        p.append("canopies and balconies differ in reach: the pivot leaves the middle")
    if not 0.02 < INTO < ROOF_T - 0.05:
        p.append("the walls run through the roof")
    if NICHE[3] + 0.05 > CAN_Z or CAN_Z + CAN_T > L.FLOORS[1] + L.SILL - 0.3:
        p.append("a canopy does not fit between its niche and the windows over it")
    if NICHE[3] > L.ROWS[1][0] - 0.02:
        p.append("the niche crosses the row over the ground storey's windows")
    spans = {}
    for k in range(3):
        for name, fr, items in (("street %d" % k, STREET[k], street_items(k)),
                                ("yard %d" % k, YARD[k], yard_items(k)),
                                ("end %d" % k, EAST if k else WEST,
                                 end_items(k) if k != 1 else [])):
            rs = [(i[0], rects(i)[0]) for i in items]
            spans[name] = [(kd, r[0], r[1]) for kd, r in rs]
            rs += [("niche", NICHE)] if name.startswith("street") else []
            for n, (ka, a) in enumerate(rs):
                if a[0] < 0.3 or a[1] > fr.L - 0.3:
                    p.append("%s: %s at %.2f crowds a corner" % (name, ka, a[0]))
                for z, _d in L.ROWS:
                    if ka != "niche" and a[2] - 0.02 < z < a[3] + 0.02:
                        p.append("%s: %s crosses the row at %.2f" % (name, ka, z))
                for kb, b in rs[n + 1:]:
                    if overlap(a, b, 0.05):
                        p.append("%s: %s and %s overlap at %.2f" % (name, ka, kb, a[0]))
    stacks = [("balcony", HX - x - L.BALC_W / 2.0, HX - x + L.BALC_W / 2.0)
              for x in balcony_x()]
    yard = [(kd, HX - HOUSES[k].x1 + a, HX - HOUSES[k].x1 + b)
            for k in range(3) for kd, a, b in spans["yard %d" % k]]
    for kd, a, b in yard:
        if any(a < s1 + 0.10 and s0 < b + 0.10 for _n, s0, s1 in stacks):
            p.append("yard: %s at %.2f runs into a balcony" % (kd, a))
    niche = [("niche", NICHE[0], NICHE[1])]
    made = pipes()
    for n, (pipe, name) in enumerate(made):
        avoid = {0: spans["street 1"] + niche, 1: spans["street 1"] + niche, 2: yard + stacks,
                 3: yard + stacks, 4: spans["end 0"], 5: spans["end 2"]}[n]
        p += DP.problems(pipe, "the %s downpipe %d" % (name, n), avoid)
        if n < 2 and pipe.top(DP.OUT) > Z_VALLEY - 0.05:
            p.append("a valley pipe comes through its gutter")
    for x in balcony_x():
        h = HOUSES[balcony_x().index(x) // 2]
        if min(h.soffit(x - L.BALC_W / 2.0), h.soffit(x + L.BALC_W / 2.0)) < L.Z_STACK + 0.1:
            p.append("a balcony frame meets the roof over it")
    for h in HOUSES:
        s = Slope(h)
        run = abs(h.ridge - s.x)
        if SOLAR_D + SOLAR_ROWS * L.PANEL_H * s.eave.cos > WALK_D - 0.05:
            p.append("house %d's panels run into its walkway" % h.k)
        if WALK_D + RS.WALK_W > min(HATCH[0], VENT[0] - HOOD) or VENT[1] + HOOD > run:
            p.append("house %d's roof kit does not fit under its ridge" % h.k)
        if SOLAR_Y < h.yf or SOLAR_Y + L.SOLAR_N * L.PANEL_W > Y_R:
            p.append("house %d's panels leave the walls" % h.k)
    p += DF.problems(L.FLOOR, "a street niche", NICHE, L.NICHE_D)
    return p


def build_all():
    return BUILD.build_all(check_layout, build_lod)


# ====================================================================== facts
def facts():
    """The sidecar's per-asset half, in the build frame. A street door's
    threshold is stated on its house's front plane, at the niche's mouth; the
    leaf stands 1.20 m behind it, on the same floor."""
    lo, hi = asset_build.plan_box(BUILD.lod(0))
    bad = limit_problems(BUILD.pivot, [max(abs(lo[i]), abs(hi[i])) for i in (0, 1)])
    if bad:
        raise ValueError("; ".join(bad))
    area = sum(L.HOUSE_W * (Y_R - h.yf) for h in HOUSES)
    ids = ("stair_a", "stair_b", "stair_c")       # from the viewer's left
    return {
        "hero": False, "dwellings": 6 * len(L.FLOORS), "footprint": footprint(),
        "storeys": [(z, area - (0.0 if n else 3.0 * L.NICHE_W * L.NICHE_D))
                    for n, z in enumerate(L.FLOORS)],
        "doors": [model_facts.wall_door(ids[h.k], "entrance", (h.x0, h.yf), (h.x1, h.yf),
                                        L.HOUSE_W / 2.0, 0.0, L.LEAF_W, L.LEAF_H,
                                        main=(h.k == 1)) for h in HOUSES],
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
        SB.look("balconies", (-1.0, 17.0, 7.5), (4.6, 5.6, 4.6)),
        SB.look("valley", (-1.0, -12.0, 13.0), (-6.6, -5.0, 9.4), 40.0),
        SB.look("valley_rear", (1.0, 12.0, 13.0), (6.6, 5.0, 9.4), 40.0)))


if __name__ == "__main__":
    BUILD.main(build_all, facts)
