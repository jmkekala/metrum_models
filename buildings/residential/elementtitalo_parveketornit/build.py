# SPDX-License-Identifier: GPL-3.0-or-later

"""Deterministic rebuild of elementtitalo_parveketornit, all four LOD tiers.

    python3 facade_atlas.py export                       # the textures first
    blender --background source.blend --python build.py  # build, export, render

A composite Finnish apartment block of 1992-2002 in large painted concrete
elements: a grooved ground storey, five coloured storeys and a white one set
back at both ends for terraces. On the street three white stair bays rise over
the flat roof between bay windows; on the yard nine towers of glazed balconies
stand on round posts, their steel caps over the roof's edge.

Each tier is one closed solid meshed directly, bay windows, stair bays and
balcony towers as steps of the outline, so nothing is buried and nothing needs
a boolean. Every wall is written element by element without regard to its
neighbours; element_facade.conform() gives neighbours the same corners. Posts
and the small roof equipment are loose closed solids. Every number shared with
the atlas comes from facade_atlas.py.
"""

import functools
import importlib
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import bmesh  # noqa: E402
import facade_atlas as L  # noqa: E402
importlib.reload(L)       # an interactive session must not keep a stale layout

sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "scripts"))
import asset_build  # noqa: E402
import door_floor as DF  # noqa: E402
import element_facade as EF  # noqa: E402
import model_facts  # noqa: E402
import shell_build as SB  # noqa: E402
from shell_build import InwardFrame, overlap  # noqa: E402

asset_build.check_toolchain()
TINT = (1.0, 0.88, 0.72)         # the reference lit factor, warm white
BUILD = asset_build.Asset(L.ASSET, HERE, L.VARIANTS, L.DEFAULT_VARIANT, tint=TINT)
Builder = functools.partial(SB.Builder, L.ATLAS)
PPM, EPS, GAP = L.PPM, 1e-6, 0.0015

# ------------------------------------------------------------------- massing
# Front (the street) faces -Y; the block runs along X.
HX, S = L.HX, L.STOREY
TX = HX - L.END_IN                                # 28.20, the top storey's ends
HS, HE, HT = L.STAIR_W / 2.0, L.ERK_W / 2.0, L.TOWER_W / 2.0
Y_F, Y_S, Y_E, Y_R, Y_T = L.Y_F, L.Y_S, L.Y_E, L.Y_R, L.Y_T
Z_W, Z_ROOF, Z_PAR = L.Z_WHITE, L.Z_ROOF, L.Z_WHITE + L.PARAPET      # 18, 21.6, 19.1
Z_LAST = Z_W + S                                  # 21.0: the stairs' glazing ends

STREET = InwardFrame((-HX, Y_F), (HX, Y_F))
BAYS = InwardFrame((-HX, Y_S), (HX, Y_S))         # the stair bays' fronts, s as STREET's
ERK = InwardFrame((-HX, Y_E), (HX, Y_E))
YARD = InwardFrame((HX, Y_R), (-HX, Y_R))
TOWER = InwardFrame((HX, Y_T), (-HX, Y_T))
EAST = InwardFrame((HX, Y_F), (HX, Y_R))
WEST = InwardFrame((-HX, Y_R), (-HX, Y_F))

RIM, Z_DECK = 0.30, 21.35                         # the roof's sheet edge and its felt
Y_PENT = -2.00                                    # the back of a stair bay over the roof
CAP_OUT = 0.10                                    # its cap, out to z 6.90
PAR_T, COPE = 0.15, 0.05                          # a terrace's parapet, its coping's edge
COPE_T = 0.08
T_CAP_OUT, T_CAP_BACK = 0.05, 0.12                # a tower's cap past its sides and back

HATCH = (1.00, 0.26)                              # its side, its height
VENT = (0.70, 0.70, 0.50)                         # a vent's cowl, low behind the edge
HATCH_AT = [(a + 3.0, 0.2) for a in L.STAIRS]
VENT_AT = [(-25.6, 1.0), (-14.6, 2.0), (-8.8, 0.4), (7.0, 2.0), (12.8, 0.4), (23.4, 2.4)]

# ---------------------------------------------------------------------- tiers
RECESS = {"street": (0.14, 0.14, 0.0, 0.0), "yard": (0.14, None, None, None),
          "cheek": (0.08, None, None, None), "gable": (0.14, 0.14, None, None),
          "strip": (0.12, 0.12, 0.0, 0.0)}        # None: a painted tile or elevation
INSET = (0.05, 0.09)                              # a tower's panels and glazing, LOD0
POST_SIDES = (10, 4, 3, 0)


# ================================================================ UV mappings
def patch(name):
    return SB.uv_patch(L.PATCHES[name])


def region(fr, name, s0, z0):
    return SB.uv_region(fr, L.REGIONS[name], s0, z0, PPM)


def tile(fr, name, s0, z0):
    return SB.uv_region(fr, L.TILES[name], s0, z0, L.PPF)


def far(fr, name, s0, z0=0.0):
    return SB.uv_region(fr, L.FAR[name], s0, z0, L.PPM3)


def rect(s, z, size):
    w, h = size
    return (s - w / 2.0, s + w / 2.0, z, z + h)


# ====================================================================== walls
def element(B, fr, s0, s1, z0, z1, name, joint=True, wins=(), depth=0.0, near=0.0):
    """One wall element of region *name* from s0 to s1, its joint on s0 or
    none, with *wins*, (rectangle, region), set back *depth* metres."""
    fn = region(fr, name, s0 if joint else s0 - 0.05, z0)
    EF.panel(B, fr, s0, s1, z0, z1, fn, [r for r, _n in wins], near)
    side = "reveal" if name == "wall" else "wreveal" if name == "white" else "lobby"
    for r, key in wins:
        EF.item(B, fr, r, depth, region(fr, key, r[0], r[2]),
                [patch("sill")] + [patch(side)] * 3, near)


# The street wall between its projections, by elements: (x0, x1, joint on x0);
# mirrored about each stair as far as the block goes.
def runs(cuts, joints):
    return [(a, b, a in joints) for a, b in cuts]


UPPER = runs(((-30.6, -28.1), (-25.1, -23.7),
              (-19.5, -18.1), (-15.1, -13.7), (-13.7, -7.9), (-7.9, -6.5), (-3.5, -2.1),
              (2.1, 3.5), (6.5, 7.9), (7.9, 13.7), (13.7, 15.1), (18.1, 19.5),
              (23.7, 25.1), (28.1, 30.6)), (-13.7, -7.9, 7.9, 13.7))
TOP = runs(((-28.2, -23.7), (-19.5, -13.7), (-13.7, -7.9), (-7.9, -2.1),
            (2.1, 7.9), (7.9, 13.7), (13.7, 19.5), (23.7, 28.2)), (-13.7, -7.9, 7.9, 13.7))
GROUND = runs(((-30.6, -28.1), (-28.1, -25.1), (-25.1, -23.7),
               (-19.5, -18.1), (-18.1, -15.1), (-15.1, -13.7), (-13.7, -10.8), (-10.8, -7.9),
               (-7.9, -6.5), (-6.5, -3.5), (-3.5, -2.1),
               (2.1, 3.5), (3.5, 6.5), (6.5, 7.9), (7.9, 10.8), (10.8, 13.7), (13.7, 15.1),
               (15.1, 18.1), (18.1, 19.5), (23.7, 25.1), (25.1, 28.1), (28.1, 30.6)),
              (-28.1, -25.1, -18.1, -15.1, -10.8, -6.5, -3.5, 3.5, 6.5, 10.8, 15.1, 18.1,
               25.1, 28.1))


def windows(xs, z, x0, x1, n):
    """The flats' windows on the street between x0 and x1 at floor *z*."""
    return [(rect(HX + x, z + L.SILL, L.WINDOW), L.pick(n, z, round(x * 10)))
            for x in xs if x0 < x < x1]


def far_street(x):
    """The painted elevation of the street wall's run that holds *x*."""
    if abs(x) < L.STAIRS[-1]:
        return far(STREET, "mid", HX + (2.1 if x > 0 else -19.5))
    return SB.uv_region(STREET, L.FAR["end"], 0.0 if x < 0 else 2.0 * HX - L.END_W, 0.0,
                        L.PPM3, flip=x > 0)


def street(B, level):
    """The street wall in its own plane, the bay windows and stair bays apart."""
    depth = RECESS["street"][level]
    if level == 3:
        for sgn in (-1.0, 1.0):                   # the end runs step at the terraces
            a, b, t = HX - L.END_W, HX, TX
            pts = [(a, 0.0), (b, 0.0), (b, Z_PAR), (t, Z_PAR), (t, Z_ROOF), (a, Z_ROOF)]
            pts = [(HX + sgn * x, z) for x, z in pts]
            B.face([STREET.P(s, z) for s, z in (pts if sgn > 0 else pts[::-1])],
                   far_street(sgn * HX))
            m0 = HX + sgn * 10.8 - L.MID_W / 2.0
            EF.panel(B, STREET, m0, m0 + L.MID_W, 0.0, Z_ROOF, far_street(sgn * 10.8))
        return
    for z in L.FLOORS[:-1]:
        for x0, x1, joint in UPPER:
            s0, s1 = HX + x0, HX + x1
            xs = L.street_columns(z)
            if level == 2 and any(x0 < x < x1 for x in xs):
                pair = x1 - x0 > 4.0
                at = s0 if pair else HX + next(x for x in xs if x0 < x < x1) - 1.5
                EF.panel(B, STREET, s0, s1, z, z + S, tile(STREET, "pair" if pair else "one",
                                                           at, z))
                continue
            if level == 2:                        # blank: its whole height at once
                if z == S:
                    EF.panel(B, STREET, s0, s1, S, Z_W, far_street((x0 + x1) / 2.0))
                continue
            element(B, STREET, s0, s1, z, z + S, "wall", joint, windows(xs, z, x0, x1, 1), depth)
    for x0, x1, joint in TOP:
        s0, s1, xs = HX + x0, HX + x1, L.street_columns(Z_W)
        mine = [x for x in xs if x0 < x < x1]
        if level == 2:
            key, at = ("wpair", s0) if len(mine) > 1 else ("wone", HX + mine[0] - L.EL_W / 2.0)
            EF.panel(B, STREET, s0, s1, Z_W, Z_ROOF, tile(STREET, key, at, Z_W))
        else:
            element(B, STREET, s0, s1, Z_W, Z_ROOF, "white", joint, windows(xs, Z_W, x0, x1, 1),
                    depth)
    for x0, x1 in ((-HX, -TX), (TX, HX)):         # the terraces' parapets
        element(B, STREET, HX + x0, HX + x1, Z_W, Z_PAR, "white", False)
    items = L.ground_items()
    done = set()
    for x0, x1, joint in GROUND:
        s0, s1 = HX + x0, HX + x1
        mine = [i for i in items if x0 < i[0] < x1]
        if level == 2 and mine:
            if mine[0][2] == L.STORE:
                EF.panel(B, STREET, s0, s1, 0.0, S, tile(STREET, "gone", s0, 0.0))
            elif x0 < 0 and x0 < -11.0 or 0 < x0 < 8.0:
                EF.panel(B, STREET, s0, s0 + L.EL_W, 0.0, S, tile(STREET, "gpair", s0, 0.0))
                done.add(x0)
            continue
        wins = [(rect(HX + x, z, size), "store" if size == L.STORE else L.pick(4, round(x)))
                for x, z, size in mine]
        element(B, STREET, s0, s1, 0.0, S, "ground", joint, wins, depth)


def box_sides(x0, x1, y0, y1):
    """A projection's two cheeks as frames: the -X one (from the wall out),
    then the +X one (from its front back)."""
    lo, hi = min(y0, y1), max(y0, y1)
    return InwardFrame((x0, hi), (x0, lo)), InwardFrame((x1, lo), (x1, hi))


def bay_window(B, xc, level):
    """A column of bay windows from the first floor to the white storey."""
    x0, x1, z0, z1 = xc - HE, xc + HE, S, Z_W
    west, east = box_sides(x0, x1, Y_E, Y_F)
    w = west.L
    if level == 3:                                # clear of the wall by a hair
        back = Y_F - GAP
        EF.panel(B, ERK, HX + x0, HX + x1, z0, z1, far(ERK, "erk", HX + x0, z0))
        for fr in box_sides(x0, x1, Y_E, back):
            EF.panel(B, fr, 0.0, fr.L, z0, z1, far(fr, "erk_side", 0.0, z0))
        for z, name in ((z0, "soffit"), (z1, "bay_top")):
            ring = [(x0, Y_E, z), (x1, Y_E, z), (x1, back, z), (x0, back, z)]
            B.face(ring if name == "bay_top" else ring[::-1], patch(name))
        B.face([(x1, back, z0), (x0, back, z0), (x0, back, z1), (x1, back, z1)], patch("blank"))
        return
    if level == 2:
        for fr in (west, east):
            EF.panel(B, fr, 0.0, w, z0, z1, far(fr, "erk_side", 0.0, z0))
    for n, z in enumerate(L.FLOORS[:-1]):
        s0, s1 = HX + x0, HX + x1
        if level == 2:
            EF.panel(B, ERK, s0, s1, z, z + S, tile(ERK, "erk", s0, z))
        else:
            r = rect(HX + xc, z + L.SILL, L.ERK_WIN)
            key = "erk_" + "ab"[int(L.atlas.hash_int(5, n, round(xc))) % 2]
            element(B, ERK, s0, s1, z, z + S, "wall", False, [(r, key)],
                    RECESS["street"][level])
        for fr in (west, east) if level < 2 else ():
            if RECESS["cheek"][level] is None:
                EF.panel(B, fr, 0.0, w, z, z + S, tile(fr, "erk_side", 0.0, z))
            else:
                element(B, fr, 0.0, w, z, z + S, "wall", False,
                        [(rect(w / 2.0, z + L.SILL, L.SLOT), "slot")], RECESS["cheek"][level])
    for z, name in ((z0, "soffit"), (z1, "bay_top")):
        ring = [(x0, Y_E, z), (x1, Y_E, z), (x1, Y_F, z), (x0, Y_F, z)]
        B.face(ring if name == "bay_top" else ring[::-1], patch(name))


def cap(B, inner, outer, z0, z1):
    """A sheet cap over the rectangle *inner* (x0, x1, y0, y1): its underside
    round the walls, its edge along *outer*, its top."""
    def ring(r, z):
        x0, x1, y0, y1 = r
        return [(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)]
    a, b, t = ring(inner, z0), ring(outer, z0), ring(outer, z1)
    for k in range(4):
        m = (k + 1) % 4
        B.face([a[k], a[m], b[m], b[k]], patch("cap_under"))
        B.face([b[k], b[m], t[m], t[k]], patch("steel"))
    B.face(t, patch("steel_top"))


def stair_bay(B, a, level):
    """A stair's bay from the ground to its cap over the roof."""
    x0, x1 = a - HS, a + HS
    s0, s1, sm = HX + x0, HX + x1, HX + a
    door = rect(sm, 0.0, L.ENTRANCE)
    west, east = box_sides(x0, x1, Y_S, Y_F)
    zd = Z_ROOF if level > 1 else Z_DECK
    DF.recess(B, BAYS, door, 0.0, L.LOBBY, region(BAYS, "entrance", door[0], 0.0),
              [patch("lobby"), patch("lobby"), patch("lobby_soffit"), patch("lobby")], L.FLOOR)
    if level == 3:
        out = [(s0, 0.0)] + DF.notch(door) + [(s1, 0.0), (s1, L.Z_STAIR), (s0, L.Z_STAIR)]
        B.face([BAYS.P(*p) for p in out], far(BAYS, "stair", s0))
    else:
        r0, r1 = door[0], door[1]
        for p, q in ((s0, r0), (r1, s1)):
            element(B, BAYS, p, q, 0.0, S, "ground", False)
        element(B, BAYS, r0, r1, door[3], S, "ground", False)
        half, d = L.STRIP_W / 2.0, RECESS["strip"][level]
        for z in L.FLOORS:
            if level == 2:
                EF.panel(B, BAYS, s0, s1, z, z + S, tile(BAYS, "stair", s0, z))
                continue
            for p, q in ((s0, sm - half), (sm + half, s1)):
                element(B, BAYS, p, q, z, z + S, "white", False)
            EF.panel(B, BAYS, sm - half, sm + half, z, z + S,
                     region(BAYS, "strip", sm - half, z), (), d)
        if d:
            p, q, z0, z1 = sm - half, sm + half, S, Z_LAST
            for (sa, za), (sb, zb), name in (((p, z0), (q, z0), "sill"),
                                             ((q, z0), (q, z1), "strip_side"),
                                             ((q, z1), (p, z1), "strip_side"),
                                             ((p, z1), (p, z0), "strip_side")):
                B.face([BAYS.P(sa, za), BAYS.P(sb, zb), BAYS.P(sb, zb, d), BAYS.P(sa, za, d)],
                       patch(name))
        element(B, BAYS, s0, s1, Z_LAST, L.Z_STAIR, "white", True)
    # the cheeks: beside the wall, then over the roof back to the machine room's end
    for fr, x in ((west, x0), (east, x1)):
        side = InwardFrame((x, Y_PENT), (x, Y_S)) if fr is west else \
            InwardFrame((x, Y_S), (x, Y_PENT))

        def at(y, side=side):
            return side.s_at(y)
        if level > 1:
            u = 0.45                              # the painted bay's plain edge
            r = L.FAR["stair"]
            B.face([side.P(at(y), z) for y, z in
                    ((Y_S, 0.0), (Y_F, 0.0), (Y_F, zd), (Y_PENT, zd), (Y_PENT, L.Z_STAIR),
                     (Y_S, L.Z_STAIR))][::1 if fr is east else -1],
                   lambda co: (r[0] + u * L.PPM3, r[1] + co.z * L.PPM3))
            continue
        w = fr.L
        element(B, fr, 0.0, w, 0.0, S, "ground", False)
        for z in L.FLOORS:
            element(B, fr, 0.0, w, z, z + S, "white", False)
        rim = Y_F + RIM
        pts = [(Y_S, Z_LAST), (Y_F, Z_LAST), (Y_F, Z_ROOF), (rim, Z_ROOF), (rim, zd),
               (Y_PENT, zd), (Y_PENT, L.Z_STAIR), (Y_S, L.Z_STAIR)]
        pts = SB.dedupe([(at(y), z) for y, z in pts])
        B.face([side.P(*p) for p in (pts if fr is east else pts[::-1])],
               region(side, "white", 0.0, Z_LAST))
    back = InwardFrame((x1, Y_PENT), (x0, Y_PENT))
    EF.panel(B, back, 0.0, back.L, zd, L.Z_STAIR,
             patch("white") if level > 1 else region(back, "white", -0.05, zd - 0.05))
    o = CAP_OUT
    cap(B, (x0, x1, Y_S, Y_PENT), (x0 - o, x1 + o, Y_S - o, Y_PENT + o), L.Z_STAIR, L.Z_CAP)


# ======================================================================= yard
def yard_gaps():
    """The yard wall between the towers as (s0, s1, its windows' s, end)."""
    edges = [0.0] + [HX - x + e for x in reversed(L.TOWERS) for e in (-HT, HT)] + [2.0 * HX]
    out = []
    for n, (a, b) in enumerate(zip(edges[::2], edges[1::2])):
        end = -1 if n == 0 else 1 if n == len(L.TOWERS) else 0
        at = L.yard_end_s()
        out.append((a, b, {-1: at, 0: (a + b) / 2.0, 1: 2.0 * HX - at}[end], end))
    return out


def yard(B, level):
    for a, b, s, end in yard_gaps():
        t0, t1 = max(a, L.END_IN), min(b, 2.0 * HX - L.END_IN)      # the top storey's part
        if RECESS["yard"][level] is None and level > 1:
            fn = far(YARD, "yend" if end else "gap", a)
            if end > 0:
                fn = SB.uv_region(YARD, L.FAR["yend"], a, 0.0, L.PPM3, flip=True)
            pts = [(a, 0.0), (b, 0.0)]
            pts += [(b, Z_PAR), (t1, Z_PAR), (t1, Z_ROOF)] if end > 0 else [(b, Z_ROOF)]
            pts += [(t0, Z_ROOF), (t0, Z_PAR), (a, Z_PAR)] if end < 0 else [(a, Z_ROOF)]
            B.face([YARD.P(*p) for p in pts], fn)
            continue
        depth = RECESS["yard"][level]
        for z in L.FLOORS:
            top = z >= Z_W
            p, q, z1 = (t0, t1, Z_ROOF) if top else (a, b, z + S)
            if depth is None and not top:
                EF.panel(B, YARD, p, q, z, z1, tile(YARD, "one", s - 1.5, z))
                continue
            wins = [(rect(s, z + L.SILL, L.WINDOW), L.pick(2, z, round(s)))]
            if not p + 0.3 < s - L.WINDOW[0] / 2.0 < s + L.WINDOW[0] / 2.0 < q - 0.3:
                wins = []                         # the end terraces take its place
            element(B, YARD, p, q, z, z1, "white" if top else "wall", False, wins, depth or 0.0)
        for p, q in ((a, t0), (t1, b)):
            if q - p > EPS:
                element(B, YARD, p, q, Z_W, Z_PAR, "white", False)
        if depth is None:
            EF.panel(B, YARD, a, b, 0.0, S, tile(YARD, "gone", s - 1.5, 0.0))
            continue
        element(B, YARD, a, b, 0.0, S, "ground", False,
                [(rect(s, L.STORE_SILL, L.STORE), "store")], depth or 0.0)


def tower(B, n, level):
    """A tower of six glazed balconies; on LOD3 its open foot is painted."""
    xc = L.TOWERS[n]
    s0, s1 = HX - xc - HT, HX - xc + HT
    x0, x1 = xc - HT, xc + HT
    if level == 3:
        z1 = L.Z_TOWER
        EF.panel(B, TOWER, s0, s1, 0.0, z1, far(TOWER, "tower", s0))
        r = L.FAR["tside"]
        for x, sgn in ((x0, -1), (x1, 1)):
            pts = [(x, Y_T, 0.0), (x, Y_T, z1), (x, Y_R, z1), (x, Y_R, 0.0)]
            B.face(pts if sgn > 0 else pts[::-1],
                   lambda co: (r[0] + (Y_T - co.y) * L.PPM3, r[1] + co.z * L.PPM3))
        crown(B, x0, x1, Y_T, z1, "steel_top")
        return
    # rows from the lowest slab up: (foot, head, inset, regions, their floor)
    e0, e1 = INSET if level == 0 else (0.0, 0.0)
    low, top = ("bal", "side"), ("bal_top", "side_top")
    rows = [(L.Z_SOFFIT, S, 0.0, low, 0.0)]
    for z in L.FLOORS[:-1]:
        rows += [(z, z + L.B_RAIL, e0, low, z), (z + L.B_RAIL, z + L.B_SLAB, e1, low, z),
                 (z + L.B_SLAB, z + S, 0.0, low, z)]
    head = Z_W + (L.TOP_CAP if level < 2 else L.TOP_H)
    rows += [(Z_W, Z_W + L.B_RAIL, e0, top, Z_W), (Z_W + L.B_RAIL, head, e1, top, Z_W)]
    if level:                                     # one plane a storey
        flat = [rows[0]]
        for r in rows[1:]:
            if flat[-1][4] == r[4]:
                flat[-1] = (flat[-1][0], r[1]) + r[2:]
            else:
                flat.append(r)
        rows = flat
    prev = None
    for z0, z1, e, keys, floor in rows:
        k = int(round(floor / S))
        x, y = L.REGIONS[keys[0]][:2]
        turn = L.atlas.hash_unit(9, n, k) < 0.5   # a front or its mirror

        def front(co, x=x, y=y, floor=floor, turn=turn):
            u = xc + HT - co.x
            return (x + (L.TOWER_W - u if turn else u) * PPM, y + (co.z - floor) * PPM)
        sx, sy = L.REGIONS[keys[1]][:2]

        def side(co, sx=sx, sy=sy, floor=floor):
            return (sx + (Y_T - co.y) * PPM, sy + (co.z - floor) * PPM)

        def ring(z, e=e):
            return [(x1 - e, Y_R, z), (x1 - e, Y_T - e, z), (x0 + e, Y_T - e, z), (x0 + e, Y_R, z)]
        lo, hi = ring(z0), ring(z1)
        for i, fn in enumerate((side, front, side)):
            B.face([lo[i], lo[i + 1], hi[i + 1], hi[i]], fn)
        if prev is not None and abs(prev[1] - e) > EPS:
            under = ring(z0, prev[1])
            name = "slab" if prev[1] < e else "under"
            for i in range(3):
                B.face([under[i], under[i + 1], lo[i + 1], lo[i]], patch(name))
        if e > EPS and z0 < Z_ROOF:               # the wall behind the inset's edge
            zz = min(z1, Z_ROOF)
            for p, q in ((s0, s0 + e), (s1 - e, s1)):
                cut = [z0, Z_PAR, zz] if z0 < Z_PAR < zz and terrace_side(p, q) else [z0, zz]
                for za, zb in zip(cut, cut[1:]):
                    if za >= Z_PAR - EPS and terrace_side(p, q):
                        continue
                    EF.panel(B, YARD, p, q, za, zb, patch("white" if z0 >= Z_W else "wall"))
        prev = (z1, e)
    e = prev[1]
    # beneath: the ground storey's wall and the lowest slab's underside
    sm = (s0 + s1) / 2.0
    for p, q in ((s0, sm), (sm, s1)) if level < 2 else ((s0, s1),):
        EF.panel(B, YARD, p, q, 0.0, L.Z_SOFFIT, region(YARD, "ground", p, 0.0) if level < 2
                 else patch("lobby"))
    B.face([(x0, Y_R, L.Z_SOFFIT), (x0, Y_T, L.Z_SOFFIT), (x1, Y_T, L.Z_SOFFIT),
            (x1, Y_R, L.Z_SOFFIT)], patch("under"))
    if level > 1:
        crown(B, x0, x1, Y_T, head, "steel_top")
        return
    B.face([(x0 + e, Y_R, Z_ROOF), (x1 - e, Y_R, Z_ROOF), (x1 - e, Y_R, head),
            (x0 + e, Y_R, head)][::-1], patch("tower_back"))
    cap(B, (x0 + e, x1 - e, Y_R, Y_T - e),
        (x0 - T_CAP_OUT, x1 + T_CAP_OUT, Y_R - T_CAP_BACK, Y_T), head, L.Z_TOWER)


def terrace_side(p, q):
    """Whether yard wall p .. q lies beyond the top storey's end."""
    return q < L.END_IN + EPS or p > 2.0 * HX - L.END_IN - EPS


def crown(B, x0, x1, yf, z, name):
    """A far tower's flat top and its back over the roof."""
    B.face([(x0, Y_R, z), (x1, Y_R, z), (x1, yf, z), (x0, yf, z)], patch(name))
    B.face([(x1, Y_R, Z_ROOF), (x0, Y_R, Z_ROOF), (x0, Y_R, z), (x1, Y_R, z)],
           patch("tower_back"))


# ============================================================ gables and roof
GABLE_CUTS = (0.0, 3.0, 8.0, L.GABLE_W)


def gable(B, sgn, level):
    """An end wall up to its terrace's parapet, the terrace, and the top
    storey's end wall behind it."""
    fr = EAST if sgn > 0 else WEST
    end = InwardFrame((sgn * TX, fr.p0.y), (sgn * TX, fr.p0.y + fr.L * fr.t.y))
    depth, mid = RECESS["gable"][level], fr.L / 2.0
    ends = [(rect(mid - 1.0, Z_W + 0.10, L.TDOOR), "tdoor"),
            (rect(mid + 0.8, Z_W + L.SILL, L.WINDOW), "win_a")]
    if depth is None:
        EF.panel(B, fr, 0.0, fr.L, 0.0, Z_PAR, far(fr, "gable", 0.0))
        z = Z_PAR if level == 3 else Z_W
        if level == 3:
            EF.panel(B, end, 0.0, end.L, z, Z_ROOF, far(end, "gable", 0.0))
        else:
            t = PAR_T
            B.face([end.P(*p) for p in SB.dedupe([
                (0.0, Z_PAR), (t, Z_PAR), (t, z), (end.L - t, z), (end.L - t, Z_PAR),
                (end.L, Z_PAR), (end.L, Z_ROOF), (0.0, Z_ROOF)])], far(end, "gable", 0.0))
    else:
        for n, (a, b) in enumerate(zip(GABLE_CUTS, GABLE_CUTS[1:])):
            for z in L.FLOORS[:-1]:
                wins = [(rect(mid, z + L.SILL, L.WINDOW), L.pick(3, z, sgn))] if n == 1 else []
                element(B, fr, a, b, z, z + S, "wall", n > 0, wins, depth)
            element(B, fr, a, b, Z_W, Z_PAR, "white", n > 0)
            t = PAR_T
            if n == 1:
                element(B, end, a, b, Z_W, Z_ROOF, "white", True, ends, depth)
                continue
            pts = [(0.0, Z_PAR), (t, Z_PAR), (t, Z_W), (b, Z_W), (b, Z_ROOF), (0.0, Z_ROOF)] \
                if n == 0 else [(a, Z_W), (b - t, Z_W), (b - t, Z_PAR), (b, Z_PAR), (b, Z_ROOF),
                                (a, Z_ROOF)]
            B.face([end.P(*p) for p in pts], region(end, "white", a if n else -0.05, Z_W))
        w = L.GABLE_W / 3.0
        for k in range(3):
            wins = [(rect(mid, L.STORE_SILL, L.STORE), "store")] if k == 1 else []
            element(B, fr, k * w, (k + 1) * w, 0.0, S, "ground", k > 0, wins, depth)
    # the terrace itself, x from the end wall out
    xa, xb, ya, yb = sgn * TX, sgn * HX, Y_F, Y_R

    def up(x0, x1, y0, y1, z, name):
        x0, x1 = min(x0, x1), max(x0, x1)
        B.face([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], patch(name))
    if level == 3:
        up(xa, xb, ya, yb, Z_PAR, "well")
        return
    t = PAR_T
    xi = xb - sgn * t
    up(xa, xi, ya + t, yb - t, Z_W, "deck")
    up(xi, xb, ya, yb, Z_PAR, "coping")
    up(xa, xi, ya, ya + t, Z_PAR, "coping")
    up(xa, xi, yb - t, yb, Z_PAR, "coping")
    for p, q in (((xa, ya + t), (xi, ya + t)), ((xi, ya + t), (xi, yb - t)),
                 ((xi, yb - t), (xa, yb - t))):
        f = InwardFrame(q, p) if sgn > 0 else InwardFrame(p, q)
        EF.panel(B, f, 0.0, f.L, Z_W, Z_PAR, patch("inner"))


def copings():
    """The terraces' sheet copings, a hair over the parapets."""
    out = []
    o, t = COPE, PAR_T + 0.02
    for sgn in (-1.0, 1.0):
        x0, x1 = TX + GAP, HX
        ring = [(x0, Y_F - o), (x1 + o, Y_F - o), (x1 + o, Y_R + o), (x0, Y_R + o),
                (x0, Y_R - t), (x1 - t, Y_R - t), (x1 - t, Y_F + t), (x0, Y_F + t)]
        if sgn < 0:
            ring = [(-x, y) for x, y in reversed(ring)]
        # the yard's leg stops at the last tower
        out.append((SB.prism(Builder(), ring, Z_PAR + GAP, Z_PAR + COPE_T, patch("coping"),
                             patch("coping"), patch("cap_under")), "tmp_coping"))
    return out


def roof(B, level):
    """The felt inside the sheet edge, round the stair bays. The far tiers'
    lie at one height."""
    near = level < 2
    zd = Z_DECK if near else Z_ROOF
    x, y0, y1 = TX - RIM, Y_F + RIM, Y_R - RIM
    # the front edge from the left, stepping round each bay
    front = [(-x, y0)]
    for a in L.STAIRS:
        front += [(a - HS, y0), (a - HS, Y_PENT), (a + HS, Y_PENT), (a + HS, y0)]
    front += [(x, y0)]
    edge = patch("rim")

    def flat(xa, xb, ya, yb):
        B.face([(xa, ya, Z_ROOF), (xb, ya, Z_ROOF), (xb, yb, Z_ROOF), (xa, yb, Z_ROOF)], edge)
    ends = [-TX] + [a + d for a in L.STAIRS for d in (-HS, HS)] + [TX]
    for xa, xb in zip(ends[::2], ends[1::2]):
        flat(xa, xb, Y_F, y0)
    flat(-TX, TX, y1, Y_R)
    for s in (-1.0, 1.0):
        flat(*sorted((s * TX, s * x)), y0, y1)
    if not near:                                  # one face, in one row of the band
        mid = L.ROOF_Y0 + L.ROOF_H / 2.0
        B.face([(px, py, zd) for px, py in front + [(x, y1), (-x, y1)]],
               lambda co: ((co.x + 32.0) * PPM, mid))
        return
    # V repeats every 2 m: strips no deeper than the band, cut where the bays end
    cuts = [y0, Y_F + 2.0, Y_PENT, Y_PENT + 2.0, Y_PENT + 4.0, y1]
    ends[0], ends[-1] = -x, x
    for a, b in zip(cuts, cuts[1:]):
        for p, q in zip(ends[::2], ends[1::2]) if b <= Y_PENT + EPS else ((-x, x),):
            B.face([(p, a, zd), (q, a, zd), (q, b, zd), (p, b, zd)],
                   lambda co, a=a: ((co.x + 32.0) * PPM, L.ROOF_Y0 + (co.y - a) * L.ROOF_PPV))
    rises = [((b, y0), (a, y0)) for a, b in zip(ends[::2], ends[1::2])]
    rises += [((-x, y1), (x, y1)), ((-x, y0), (-x, y1)), ((x, y1), (x, y0))]
    for (ax, ay), (bx, by) in rises:
        B.face([(ax, ay, zd), (bx, by, zd), (bx, by, Z_ROOF), (ax, ay, Z_ROOF)], edge)


def body(level):
    B = Builder()
    street(B, level)
    for a in L.STAIRS:
        stair_bay(B, a, level)
    if level < 3:
        for x in L.ERKERS:
            bay_window(B, x, level)
    yard(B, level)
    for n in range(len(L.TOWERS)):
        tower(B, n, level)
    for sgn in (-1.0, 1.0):
        gable(B, sgn, level)
    roof(B, level)
    EF.conform(B)
    (rim,) = SB.rim_loops(B, 1)                   # the floor, and nothing else, is open
    if any(abs(v.co.z) > EPS for v in rim):
        raise ValueError("LOD%d: a wall is missing over the ground" % level)
    SB.cap(B, rim, patch("blank"))
    return B


# ================================================================ loose solids
def posts(level):
    n, out = POST_SIDES[level], []
    if not n:
        return out
    fn = patch("post")
    for xc in L.TOWERS:
        for sgn in (-1.0, 1.0):
            ring = SB.circle(xc + sgn * (HT - L.POST_IN), Y_T - L.POST_IN, L.POST_R, n,
                             0.75 if n == 3 else 0.5)
            out.append((SB.prism(Builder(), ring, 0.0, L.Z_SOFFIT - GAP, fn, fn, patch("blank")),
                        "tmp_post"))
    return out


def roof_kit(level):
    if level > 1:
        return []
    out = []
    z = Z_DECK + GAP
    h, t = HATCH
    for x, y in HATCH_AT:
        out.append((SB.box(Builder(), x - h / 2, x + h / 2, y - h / 2, y + h / 2, z, z + t,
                           patch("vent"), patch("hatch"), patch("blank")), "tmp_hatch"))
    w, d, t = VENT
    for x, y in VENT_AT:
        out.append((SB.box(Builder(), x - w / 2, x + w / 2, y - d / 2, y + d / 2, z, z + t,
                           patch("vent"), patch("vent_top"), patch("blank")), "tmp_vent"))
    return out


def build_lod(level):
    loose = posts(level) + roof_kit(level)
    if level < 2:
        loose += copings()
    if level == 3:
        for x in L.ERKERS:
            B = Builder()
            bay_window(B, x, level)
            loose.append((B, "tmp_bay"))
    return split_long(EF.assemble(L.ASSET, level, body(level), [], loose))


def split_long(obj):
    """Triangulate the walls that have corners in line on their edges: the
    exporter's own split leaves triangles without area among them."""
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    long = [f for f in bm.faces if len(f.verts) > 4 and any(
        abs(lp.calc_angle() - math.pi) < 1e-4 for lp in f.loops)]
    bmesh.ops.triangulate(bm, faces=long, ngon_method="BEAUTY")
    flat = [f for f in bm.faces if f.calc_area() < 1e-5]
    if flat:
        raise ValueError("%s: %d triangles without area" % (obj.name, len(flat)))
    bm.to_mesh(obj.data)
    bm.free()
    return obj


# ===================================================================== checks
# The block whose plot this one takes over: its plan and its street doors, in
# the exported frame, relative to the pivot.
OLD_BOUNDS = (30.65, 6.925)
OLD_DOORS = [(-21.60, 6.875), (0.0, 6.875), (21.60, 6.875)]
DOOR_TOL = 0.30


def limit_problems(piv, half):
    """The plan's *half* sizes and the street doors about pivot *piv* against
    the old block's; prints the differences."""
    bad = []
    for a, (ox, oz) in zip(L.STAIRS, OLD_DOORS):
        dx, dz = a - piv[0] - ox, -(Y_S - piv[1]) - oz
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
    p = limit_problems((0.0, 0.0), (HX + COPE, max(CAP_OUT - Y_S, Y_T)))
    if abs(CAP_OUT - Y_S - Y_T) > EPS:
        p.append("the stair caps and the towers differ in reach: the pivot leaves the middle")
    if len(L.TOWERS) * len(L.FLOORS) != 54:
        p.append("%d balconies for 54 dwellings" % (len(L.TOWERS) * len(L.FLOORS)))
    if L.TOWERS[-1] + HT + T_CAP_OUT > TX - 0.3:
        p.append("the last tower runs onto a terrace")
    for name, table, widest in (("upper", UPPER, L.EL_W), ("top", TOP, L.EL_W),
                                ("ground", GROUND, L.GR_W)):
        for a, b, _j in table:
            if b - a > widest + EPS:
                p.append("%s: the element at %.2f is wider than its region" % (name, a))
            for q in table:
                if (-b, -a) == q[:2]:
                    break
            else:
                p.append("%s: the element at %.2f has no mirror" % (name, a))
    rs = []
    for z in L.FLOORS:
        table = TOP if z >= Z_W else UPPER
        for x in L.street_columns(z):
            r = rect(x, z + L.SILL, L.WINDOW)
            rs.append(r)
            if not any(a + 0.2 < r[0] and r[1] < b - 0.2 for a, b, _j in table):
                p.append("a street window at %.2f, floor %.1f, crosses its element" % (x, z))
    for x, z, size in L.ground_items():
        r = rect(x, z, size)
        if not any(a + 0.2 < r[0] and r[1] < b - 0.2 for a, b, _j in GROUND):
            p.append("a ground window at %.2f crosses its element" % x)
    for n, a in enumerate(rs):
        if any(overlap(a, b, 0.05) for b in rs[n + 1:]):
            p.append("two street windows overlap at %.2f" % a[0])
    for x in L.ERKERS:
        if min(abs(x - a) for a in L.STAIRS) < HE + HS + 0.5 or abs(x) + HE > TX:
            p.append("the bay window at %.2f crowds a stair bay or a terrace" % x)
    for a, b, s, _end in yard_gaps():
        if s - L.WINDOW[0] / 2.0 < a + 0.3 or s + L.WINDOW[0] / 2.0 > b - 0.3:
            p.append("a yard window at %.2f crowds a tower or a corner" % s)
    kit = [(x, y, HATCH[0]) for x, y in HATCH_AT] + [(x, y, VENT[0]) for x, y in VENT_AT]
    for x, y, w in kit:
        if y - w / 2 < Y_PENT + 0.3 or y + w / 2 > Y_R - RIM - 0.3 or abs(x) > TX - 1.0:
            p.append("roof equipment at %.1f, %.1f is off the open roof" % (x, y))
    p += DF.problems(L.FLOOR, "a street door", rect(HX, 0.0, L.ENTRANCE), L.LOBBY)
    return p


def build_all():
    return BUILD.build_all(check_layout, build_lod)


# ====================================================================== facts
def facts():
    """The sidecar's per-asset half, in the build frame. The footprint is the
    walls at the ground, stair bays included; bay windows and balcony towers
    stand over it. The bay windows count in their floors' areas, balconies and
    terraces in none."""
    lo, hi = asset_build.plan_box(BUILD.lod(0))
    bad = limit_problems(BUILD.pivot, [max(abs(lo[i]), abs(hi[i])) for i in (0, 1)])
    if bad:
        raise ValueError("; ".join(bad))
    foot = [(-HX, Y_F)]
    for a in L.STAIRS:
        foot += [(a - HS, Y_F), (a - HS, Y_S), (a + HS, Y_S), (a + HS, Y_F)]
    foot += [(HX, Y_F), (HX, Y_R), (-HX, Y_R)]
    bays = len(L.STAIRS) * L.STAIR_W * (Y_F - Y_S)
    base = 2.0 * HX * L.GABLE_W + bays
    typical = base + len(L.ERKERS) * L.ERK_W * (Y_F - Y_E)
    top = 2.0 * TX * L.GABLE_W + bays
    ids = ("stair_a", "stair_b", "stair_c")       # from the viewer's left
    return {
        "hero": False, "dwellings": 9 * len(L.FLOORS), "footprint": foot,
        "storeys": [(0.0, base)] + [(z, top if z >= Z_W else typical) for z in L.FLOORS],
        "doors": [model_facts.wall_door(ids[i], "entrance", (-HX, Y_S), (HX, Y_S), HX + a, 0.0,
                                        L.LEAF_W, L.LEAF_H, main=(i == 1))
                  for i, a in enumerate(L.STAIRS)],
    }


def render_views(out_dir, level=0, res=(1600, 1000)):
    """The working views CLAUDE.md asks for before export, and more at eye
    level; not committed."""
    return SB.render_views(BUILD, out_dir, level, res, figures=((2.2, -8.2), (-3.2, 8.6)), views=(
        SB.AERIAL, SB.AERIAL_REAR,
        SB.look("eye_front", (16.0, -36.0, 1.7), (-4.0, -6.0, 10.0), 26.0),
        SB.look("eye_rear", (-24.0, 36.0, 1.7), (-2.0, 6.0, 10.0), 26.0),
        SB.look("entrance", (5.0, -18.0, 1.7), (0.4, -6.0, 3.6)),
        SB.look("balconies", (-10.0, 27.0, 9.0), (-1.5, 6.0, 9.0)),
        SB.look("top_yard", (44.0, 34.0, 34.0), (20.0, 0.0, 18.0), 40.0),
        SB.look("top_street", (46.0, -30.0, 32.0), (21.0, -3.0, 17.5), 40.0)))


if __name__ == "__main__":
    BUILD.main(build_all, facts)
