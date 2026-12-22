# SPDX-License-Identifier: GPL-3.0-or-later

"""Deterministic rebuild of rivitalo_varikas_lauta, all four LOD tiers.

    python3 facade_atlas.py export                       # the textures first
    blender --background source.blend --python build.py  # build, export, render

A composite Finnish terrace of the 2020s: six two-storey timber dwellings in
one long prism, each dwelling's upright boards in a colour of its own. One
asymmetric gable runs the whole length: a steep 1:1 slope up from the street
to a ridge near the front, then 1:6 down to the yard. On the street each
dwelling has a flat-roofed store box and, beside it, a slab over the entrance
that carries a small balcony; on the yard a decked terrace under a light
timber frame, with slatted screens between the neighbours.

The prism (walls with their openings, floor and lid) is one closed solid, and
the roof slab, stores, slabs and rails, landings, decks, screens, stacks,
pipes and roof ladder are unioned into it. What touches nothing (the entrance
posts, the terrace frame, the wall ladder, the snow guards) is appended after
the weld as closed solids of its own; on the far tiers that is nearly every
small part, 1.5 mm clear of the walls, so it costs no cut in them.

The walls sample one panel of the atlas a dwelling (facade_atlas.py). A wall
is therefore a grid of cells: columns at the party lines, on the gables at a
board joint, and rows at the plinth, the upper floor and, on the gables, the
eave. Every number the two files share is imported from facade_atlas.py.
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
BUILD = asset_build.Asset(L.ASSET, HERE, L.VARIANTS, L.DEFAULT_VARIANT, tint=L.LIT_FACTOR)
Builder = functools.partial(SB.Builder, L.ATLAS)
PPM, EPS, GAP = L.PPM, 1e-6, RS.LEAN_GAP
UNITS, UNIT_W = L.UNITS, L.UNIT_W

# ---------------------------------------------------------------- massing
HX = UNITS * UNIT_W / 2.0
Y_F, Y_R = -5.51, 4.69                       # street and yard wall planes
Y_RIDGE, Z_RIDGE = -4.00, 8.20               # the sheet's top at the ridge
TAN_F = (Z_RIDGE - 6.70) / (Y_RIDGE - Y_F)   # 1:1, from 6.70 over the street wall
TAN_R = (Z_RIDGE - 6.75) / (Y_R - Y_RIDGE)   # 1:6, to 6.75 over the yard wall
ROOF_T = L.FASC_H / PPM                      # the slab, vertically
EAVE, RAKE = 0.15, 0.05
WALL_INTO = 0.10                             # the walls run on up into the slab
Z_EAVE_ROW = 6.47                            # the gables' last row, inside the slab at both eaves
FRONT_MAX = 7.41                             # stores and screens: the plan's edges


def sheet_z(y):
    """The roof sheet's top at plan *y*."""
    return Z_RIDGE - ((Y_RIDGE - y) * TAN_F if y < Y_RIDGE else (y - Y_RIDGE) * TAN_R)


def soffit_z(y):
    return sheet_z(y) - ROOF_T


def wall_top(y):
    return soffit_z(y) + WALL_INTO


# The entrance: store, landing, the slab over it with the balcony's rail.
STORE_BURY = 0.10
SLAB_S = (L.STORE_S[1] - 0.10, 4.15)         # its end rests on the store
SLAB_Z = (L.STORE_H - 0.02, L.STORE_H - 0.02 + L.SLAB_T)
SLAB_Y = -7.39
RAIL_IN, RAIL_T = 0.02, 0.05
RAIL_TOP = SLAB_Z[1] + L.RAIL_H
FAR_LIFT = 0.03                              # LOD2 on: the slab clear of the store
LANDING_Y = -7.33
POST = 0.08

# The yard: deck, screens on the party lines, and the frame over the terrace.
DECK_S = (0.30, 5.00)                        # along each bay, seen from the yard
DECK_Y = Y_R + 2.40
SCREEN_T, SCREEN_H = 0.10, 1.75              # 14 slats
FRAME_Y = (6.96, 7.10)
FRAME_Z = (2.30, 2.50)
RAFTER = (0.05, 0.12)
RAFTER_END = 7.25

# One stack a dwelling, sheet-clad and open at the top, behind the ridge.
STACK_S, STACK = 2.20, (0.45, 0.30)          # s from the party line, half sizes
STACK_Y, STACK_TOP = -2.90, 9.05
FLUE_WALL, FLUE_DEPTH = 0.12, 0.80


def unit_x(k, s):
    """x of street coordinate *s* in dwelling *k* (0 at the -X end)."""
    return -HX + k * UNIT_W + s


# ------------------------------------------------------------------ walls
class Wall:
    """A wall as columns of cells: *cols* is (s0, s1, dwelling, panel px at
    s0), *items* (kind, s, sill z), *top* the wall's top as a function of s,
    *knees* the s where that top bends, *rows* the levels between cells."""

    def __init__(self, p0, p1, cols, items, top, rows, knees=()):
        self.p0, self.p1 = p0, p1
        self.fr = InwardFrame(p0, p1)
        self.cols, self.items, self.top, self.rows, self.knees = cols, items, top, rows, knees


def bay_wall(p0, p1, order, layout, y):
    cols = [(i * UNIT_W, (i + 1) * UNIT_W, k, 0.0) for i, k in enumerate(order)]
    items = [(kind, i * UNIT_W + s, z) for i in range(UNITS) for kind, s, z in layout]
    return Wall(p0, p1, cols, items, lambda s: wall_top(y), (0.0, L.Z_FLOOR, L.Z_UPPER))


def gable_wall(x, p0, p1, k, window_s):
    """An end wall in two columns, split on a board joint; both columns show
    dwelling *k*'s panel, the second from a later joint."""
    y_of = (lambda s: p0[1] + s) if p1[1] > p0[1] else (lambda s: p0[1] - s)
    length = abs(p1[1] - p0[1])
    want = length * PPM / 2.0
    j = min(L.JOINTS, key=lambda v: abs(v - want))
    split = j / PPM
    rest = length * PPM - j
    u1 = max(v for v in L.JOINTS if v + rest <= L.PANEL_W)
    kind, z = L.GABLE_WINDOW
    knee = abs(Y_RIDGE - p0[1])
    return Wall(p0, p1, [(0.0, split, k, 0.0), (split, length, k, float(u1))],
                [(kind, window_s, z)], lambda s: wall_top(y_of(s)),
                (0.0, L.Z_FLOOR, L.Z_UPPER, Z_EAVE_ROW), (knee,))


GABLE_S = 3.60                               # the gable window, from the street corner
WALLS = {
    "front": bay_wall((-HX, Y_F), (HX, Y_F), range(UNITS), L.FRONT_UNIT, Y_F),
    "east": gable_wall(HX, (HX, Y_F), (HX, Y_R), UNITS - 1, GABLE_S),
    "rear": bay_wall((HX, Y_R), (-HX, Y_R), range(UNITS - 1, -1, -1), L.REAR_UNIT, Y_R),
    "west": gable_wall(-HX, (-HX, Y_R), (-HX, Y_F), 0, Y_R - Y_F - GABLE_S),
}

# ------------------------------------------------- rainwater and roof kit
PIPE_REAR = 0.16                             # beside the screen, seen from the yard
PIPE_SPOTS = ([("front", k * UNIT_W) for k in range(1, UNITS)]
              + [("rear", k * UNIT_W + PIPE_REAR) for k in range(1, UNITS)])


def _pipe(wall, s):
    y = Y_F if wall == "front" else Y_R
    sign = -1.0 if wall == "front" else 1.0
    return DP.Pipe(WALLS[wall].p0, WALLS[wall].p1, s, lambda out: soffit_z(y + sign * out))


PIPES = [_pipe(w, s) for w, s in PIPE_SPOTS]

EAVE_R = RS.Eave(WALLS["rear"].p0, WALLS["rear"].p1, soffit_z(Y_R), EAVE,
                 sheet_z(Y_R + EAVE), TAN_R)
EAVE_F = RS.Eave(WALLS["front"].p0, WALLS["front"].p1, soffit_z(Y_F), EAVE,
                 sheet_z(Y_F - EAVE), TAN_F)
LADDER_S = 2.0 * HX - 0.60                   # the yard's corner off the catalog view
WALL_LADDER = RS.WallLadder(EAVE_R, LADDER_S, foot=0.01, lean=True)
WALK_OUT = STACK_Y + STACK[1] + 0.08 + RS.WALK_W - Y_R     # its downslope edge
ROOF_LADDER = RS.RoofLadder(EAVE_R, LADDER_S, EAVE_R.roof_z(WALK_OUT))
WALKWAY = RS.Walkway(EAVE_R, HX - unit_x(UNITS - 1, STACK_S) - STACK[0],
                     LADDER_S + RS.HALF, WALK_OUT)
KIT_MODES = ((1, True), (3, False))           # LOD0 and LOD1; then the plank alone
GUARDS = [(EAVE_F, 0.05, 2.0 * HX - 0.05)]   # the whole street eave: a 1:1 slope
GUARD_MODES = ((RS.GUARD_V, "box", "prism"), (RS.GUARD_V, "prism", None),
               (((0.055, 0.180),), "prism", None), None)


def item_mode(level):
    """cut: recessed behind its reveal; flush: a flat quad in the wall; None:
    painted into LOD3's bays (the gable windows stay flush quads)."""
    return ("cut", "cut", "flush", "flush")[level]


# ------------------------------------------------------------ UV mappings
def uv_patch(name):
    return SB.uv_patch(L.PATCHES[name])


def uv_conc(along):
    return lambda co: (along(co) * PPM, L.CONC_Y0 + min(co.z, L.CONC_H / PPM) * PPM)


def uv_slats(along, across, a0, a1, rows=None):
    """Slats: U along them, V from *a0* at the band's foot. *rows* None keeps
    64 px/m; a number squeezes a0..a1 into that many slats."""
    k = PPM if rows is None else rows * L.SLAT * PPM / (a1 - a0)
    return lambda co: (along(co) * PPM, L.SLAT_Y0 + (across(co) - a0) * k)


def X(co):
    return co.x


def Y(co):
    return co.y


def Z(co):
    return co.z


def box(xr, yr, zr, sides, top, bottom):
    return SB.box(Builder(), *xr, *yr, *zr, sides, top, bottom)


# ================================================================== walls
def rects_of(item):
    return SB.item_rects(L.OPENINGS[item[0]], item[1], item[2])


def add_item(B, fr, item, level):
    """One opening's faces; returns its outline on the wall."""
    kind, _s, _z = item
    r = rects_of(item)[0]
    fn = SB.uv_region(fr, L.ITEM_ORIGIN[kind] + (0, 0), r[0], r[2], PPM)
    if item_mode(level) == "flush":
        B.face([fr.P(s, z) for s, z in rect_poly(r)], fn)
    else:
        SB.recess(B, fr, rect_poly(r), 0.0, L.REVEAL, fn, uv_patch("reveal"))
    return rect_poly(r)


def build_wall(B, w, level):
    """Every cell of *w* round its openings. An opening on a cell's foot (a
    door) is a notch in that cell and two points on the edge below it."""
    fr = w.fr
    length = fr.L
    for item in w.items:
        add_item(B, fr, item, level)
    rects = [rects_of(i)[0] for i in w.items]
    for s0, s1, k, u0 in w.cols:
        px, py = L.PANELS[k][:2]
        for n, z0 in enumerate(w.rows):
            last = n == len(w.rows) - 1
            za, zb = (w.top(s0), w.top(s1)) if last else (w.rows[n + 1],) * 2
            mine = [r for r in rects if s0 < r[0] < s1 and z0 - EPS < r[2]
                    and (last or r[2] < za - EPS)]
            feet = sorted(r for r in mine if abs(r[2] - z0) < EPS)
            above = sorted(r for r in rects if s0 < r[0] < s1 and not last
                           and abs(r[2] - za) < EPS)
            out = [(s0, z0)]
            for r in feet:
                out += [(r[0], z0), (r[0], r[3]), (r[1], r[3]), (r[1], z0)]
            out.append((s1, z0))
            if last and abs(s1 - length) < EPS and z0 < Z_EAVE_ROW - EPS:
                out.append((s1, Z_EAVE_ROW))         # the gable's corner on it
            out.append((s1, zb))
            if last:
                out += [(q, w.top(q)) for q in w.knees if s0 < q < s1]
            for r in reversed(above):
                out += [(r[1], za), (r[0], za)]
            out.append((s0, za))
            if last and s0 < EPS and z0 < Z_EAVE_ROW - EPS:
                out.append((s0, Z_EAVE_ROW))
            if n == 0:
                fn = uv_conc(fr.s_of)
            else:
                v0 = py + (40.0 if abs(z0 - Z_EAVE_ROW) < EPS else 0.0)

                def fn(co, s0=s0, u0=u0, z0=z0, v0=v0):
                    return (px + u0 + (fr.s_of(co) - s0) * PPM, v0 + (co.z - z0) * PPM)
            holes = [rect_poly(r) for r in mine if r not in feet]
            fill_region(B, fr, out, holes, fn, quad=True)


def build_far_wall(B, w, side):
    """LOD3's walls. Street and yard: one painted quad a dwelling. A gable:
    one polygon round its window, the end dwelling's panel drawn over it."""
    fr = w.fr
    if side in L.BAYS:
        for s0, s1, k, _u in w.cols:
            x0, y0 = L.BAYS[side][k][:2]
            B.face([fr.P(s, z) for s, z in rect_poly((s0, s1, 0.0, w.top(s0)))],
                   lambda co: (x0 + (fr.s_of(co) - s0) * L.PPM3, y0 + co.z * L.PPM3))
        return
    x0, y0, pw, ph = L.PANELS[w.cols[0][2]]
    knee = w.knees[0]
    out = [(0.0, 0.0), (fr.L, 0.0), (fr.L, w.top(fr.L)), (knee, w.top(knee)), (0.0, w.top(0.0))]
    kv = (ph - 8.0) / w.top(knee)
    fill_region(B, fr, out, [add_item(B, fr, i, 3) for i in w.items], lambda co: (
        x0 + fr.s_of(co) / fr.L * pw, y0 + 6.0 + co.z * kv))


def body(level):
    B = Builder()
    for name, w in WALLS.items():
        if level == 3:
            build_far_wall(B, w, name)
        else:
            build_wall(B, w, level)
    apex = wall_top(Y_RIDGE)
    SB.close_solid(B, uv_patch("blank"),
                   ridges=[[(HX, Y_RIDGE, apex), (-HX, Y_RIDGE, apex)]])
    return B


# =================================================================== roof
def roof():
    """The whole roof as one slab: the gable's section along the terrace."""
    B = Builder()
    ys, ye = Y_F - EAVE, Y_R + EAVE
    x0, x1 = -HX - RAKE, HX + RAKE
    sec = [(ys, soffit_z(ys)), (ys, sheet_z(ys)), (Y_RIDGE, Z_RIDGE), (ye, sheet_z(ye)),
           (ye, soffit_z(ye)), (Y_RIDGE, soffit_z(Y_RIDGE))]

    def slope(edge):
        run = Y_RIDGE - edge
        return lambda co: ((co.x + 16.0) * PPM, L.ROOF_Y0 + (co.y - edge) / run * L.ROOF_H)

    def fascia(edge):
        return lambda co: (co.x * PPM, L.FASC_Y0 + (co.z - soffit_z(edge)) * PPM)

    fns = [fascia(ys), slope(ys), slope(ye), fascia(ye), uv_patch("soffit"), uv_patch("soffit")]
    for k, fn in enumerate(fns):
        (a, za), (b, zb) = sec[k], sec[(k + 1) % 6]
        B.face([(x0, a, za), (x0, b, zb), (x1, b, zb), (x1, a, za)], fn)
    B.face([(x0, a, z) for a, z in sec], uv_patch("barge"))
    B.face([(x1, a, z) for a, z in reversed(sec)], uv_patch("barge"))
    return B


def stack(k, level):
    """A dwelling's stack. LOD3's stands clear of the sheet on its own, and
    its flue is a shaft tapering from the outer edge: still open and dark
    from above, for fourteen triangles."""
    x = unit_x(k, STACK_S)
    if level == 3:
        B = Builder()
        y0, y1 = STACK_Y - STACK[1], STACK_Y + STACK[1]
        ring = [(x - STACK[0], y0), (x + STACK[0], y0), (x + STACK[0], y1), (x - STACK[0], y1)]
        foot = [(a, b, sheet_z(b) + GAP) for a, b in ring]
        rim = [(a, b, STACK_TOP) for a, b in ring]
        low = (x, STACK_Y, STACK_TOP - FLUE_DEPTH / 2.0)
        for n in range(4):
            m = (n + 1) % 4
            B.face([foot[n], foot[m], rim[m], rim[n]], uv_patch("steel"))
            B.face([rim[n], rim[m], low], uv_patch("flue"))
        B.face(foot[::-1], uv_patch("blank"))
        return B
    return asset_build.open_stack(
        Builder(), x - STACK[0], x + STACK[0], STACK_Y - STACK[1], STACK_Y + STACK[1],
        soffit_z(STACK_Y + STACK[1]) + 0.06, STACK_TOP, FLUE_WALL, FLUE_DEPTH,
        uv_patch("steel"), uv_patch("cap"), uv_patch("flue"), uv_patch("blank"))


# =============================================================== entrance
def store_door(k):
    """The store's side wall over the landing, which carries its door."""
    x = unit_x(k, L.STORE_S[1])
    return (x, -FRONT_MAX), (x, Y_F)


def store(k, level):
    """The flat store box; its door is in the side beside the front door."""
    B = Builder()
    x0, x1 = unit_x(k, L.STORE_S[0]), unit_x(k, L.STORE_S[1])
    bury = STORE_BURY if level < 2 else -GAP          # LOD2 on: clear of the wall
    yf, yb, h = -FRONT_MAX, Y_F + bury, L.STORE_H
    sides = (((x0, yf), (x1, yf), 0.0), ((x1, yf), (x1, yb), 0.0), ((x0, yb), (x0, yf), bury))
    for n, (p0, p1, s0) in enumerate(sides):
        fr = InwardFrame(p0, p1)
        fn = SB.uv_region(fr, L.STORE, s0, 0.0, PPM)
        holes = []
        if n == 1 and level < 2:
            holes = [add_item(B, fr, ("door_store", L.STORE_OUT / 2.0, L.Z_FLOOR), level)]
        elif n == 1:
            fn = SB.uv_region(fr, L.STORE_FAR, s0, 0.0, L.FAR_PPM)
        fill_region(B, fr, rect_poly((0.0, fr.L, 0.0, h)), holes, fn, quad=True)
    ring = [(x0, yf), (x1, yf), (x1, yb), (x0, yb)]
    B.face([(x1, yb, 0.0), (x0, yb, 0.0), (x0, yb, h), (x1, yb, h)], uv_patch("blank"))
    B.face([(x, y, h) for x, y in ring], uv_patch("store_top"))
    B.face([(x, y, 0.0) for x, y in reversed(ring)], uv_patch("blank"))
    return B


def far_balcony(along, a0, a1):
    """The far tiers' balcony: slab edge and slats in one painted region."""
    x, y, w, h = L.BALC_FAR
    return lambda co: (x + (along(co) - a0) / (a1 - a0) * w,
                       y + (co.z - SLAB_Z[0]) / (RAIL_TOP - SLAB_Z[0]) * h)


def slab(k, level):
    """The slab over the entrance; on LOD3 slab and rail as one solid, clear
    of the wall, its open top a well falling to the balcony door's foot."""
    xr = (unit_x(k, SLAB_S[0]), unit_x(k, SLAB_S[1]))
    yr = (SLAB_Y, Y_F + (STORE_BURY if level < 3 else -GAP))
    boards = uv_slats(X, Y, *yr, rows=L.SLATS)
    if level < 3:
        return box(xr, yr, SLAB_Z, uv_patch("steel"), boards, boards)
    B = Builder()
    ring = [(xr[0], yr[0]), (xr[1], yr[0]), (xr[1], yr[1]), (xr[0], yr[1])]
    zb, low = SLAB_Z[0] + FAR_LIFT, (sum(xr) / 2.0, yr[1] - 0.10, SLAB_Z[1])
    for n, (a, b) in enumerate(SB.edges(ring)):
        B.face([(*a, zb), (*b, zb), (*b, RAIL_TOP), (*a, RAIL_TOP)],
               far_balcony(Y, *yr) if n % 2 else far_balcony(X, *xr))
        B.face([(*a, RAIL_TOP), (*b, RAIL_TOP), low], uv_patch("steel"))    # in shade
    B.face([(*p, zb) for p in ring[::-1]], boards)
    return B


def rail(k):
    """The balcony's slatted rail on three sides, its ends in the wall."""
    x0, x1 = unit_x(k, SLAB_S[0]) + RAIL_IN, unit_x(k, SLAB_S[1]) - RAIL_IN
    y0, yb, t = SLAB_Y + RAIL_IN, Y_F + STORE_BURY, RAIL_T
    ring = [(x0, yb), (x0, y0), (x1, y0), (x1, yb), (x1 - t, yb), (x1 - t, y0 + t),
            (x0 + t, y0 + t), (x0 + t, yb)]
    lx = uv_slats(X, Z, SLAB_Z[1], RAIL_TOP)
    ly = uv_slats(Y, Z, SLAB_Z[1], RAIL_TOP)
    return SB.prism(Builder(), ring, SLAB_Z[1] - 0.02, RAIL_TOP,
                    [ly, lx, ly, ly, ly, lx, ly, ly], uv_patch("steel"), uv_patch("blank"))


def tray(k):
    """LOD2's slab and rail: one solid open at the top, clear of the wall."""
    B = Builder()
    x0, x1 = unit_x(k, SLAB_S[0]), unit_x(k, SLAB_S[1])
    y0, yb, t = SLAB_Y, Y_F - GAP, RAIL_T
    zb, zd, zt = SLAB_Z[0] + FAR_LIFT, SLAB_Z[1], RAIL_TOP
    outer = [(x0, yb), (x0, y0), (x1, y0), (x1, yb)]
    inner = [(x1 - t, yb), (x1 - t, y0 + t), (x0 + t, y0 + t), (x0 + t, yb)]
    ox, oy = far_balcony(X, x0, x1), far_balcony(Y, y0, yb)
    lx = uv_slats(X, Z, zd, zt)
    ly = uv_slats(Y, Z, zd, zt)
    boards = uv_slats(X, Y, y0, yb, rows=L.SLATS)
    for ring, z, fns in ((outer, zb, (oy, ox, oy)), (inner, zd, (ly, lx, ly))):
        for (a, b), fn in zip(zip(ring, ring[1:]), fns):
            B.face([(*a, z), (*b, z), (*b, zt), (*a, zt)], fn)
    B.face([(*p, zt) for p in outer + inner], uv_patch("steel"))
    B.face([(*p, zd) for p in inner[::-1]], boards)
    B.face([(*p, zb) for p in outer[::-1]], boards)
    B.face([(x1, yb, zb), (x0, yb, zb), (x0, yb, zt), (x0 + t, yb, zt), (x0 + t, yb, zd),
            (x1 - t, yb, zd), (x1 - t, yb, zt), (x1, yb, zt)], uv_patch("blank"))
    return B


def landing(k, level):
    """One riser up to the front door and the store's."""
    if level >= 2:
        return wedge(unit_x(k, L.STORE_S[1]) + GAP, unit_x(k, SLAB_S[1]), Y_F - GAP, LANDING_Y,
                     L.Z_FLOOR, uv_patch("tread"), uv_conc(X))
    return box((unit_x(k, SLAB_S[0]), unit_x(k, SLAB_S[1])), (LANDING_Y, Y_F + STORE_BURY),
               (0.0, L.Z_FLOOR), [uv_conc(X), uv_conc(Y)] * 2, uv_patch("tread"),
               uv_patch("blank"))


def wedge(x0, x1, y_wall, y_out, z, top, front):
    """A far tier's low platform: its top and outer edge at full size, its
    underside rising to the wall. Eight triangles, clear of everything."""
    B = Builder()
    a, b = (x0, y_wall, z), (x1, y_wall, z)
    c, d = (x1, y_out, z), (x0, y_out, z)
    e, f = (x1, y_out, 0.0), (x0, y_out, 0.0)
    hidden = uv_patch("blank")
    for pts, fn in (((a, b, c, d), top), ((d, c, e, f), front), ((f, e, b, a), hidden),
                    ((a, d, f), front), ((b, e, c), front)):
        B.face(pts, fn)
    return B


def upright(xr, yr, zr, name, level):
    """A post touching nothing: square to LOD1, then three-sided, and on
    LOD3 a tall sliver of four faces, a pixel wide where it is seen."""
    t = uv_patch(name)
    (x0, x1), (y0, y1), xm = xr, yr, sum(xr) / 2.0
    if level < 2:
        return box(xr, yr, zr, t, t, t)
    if level == 2:
        return SB.prism(Builder(), [(x0, y0), (x1, y0), (xm, y1)], *zr, t, t, t)
    B = Builder()
    a, b, c, d = (x0, y0, zr[0]), (x1, y0, zr[0]), (x1, y1, zr[1]), (x0, y1, zr[1])
    for f in ((a, b, c), (a, c, d), (a, d, b), (b, d, c)):
        B.face(f, t)
    return B


def post(k, level):
    """The slab's one steel post, at its free corner."""
    x = unit_x(k, SLAB_S[1]) - 0.02
    top = SLAB_Z[0] + (0.0 if level < 2 else FAR_LIFT)
    return upright((x - POST, x), (LANDING_Y + 0.02, LANDING_Y + 0.02 + POST),
                   (L.Z_FLOOR + GAP, top - GAP), "steel", level)


# =================================================================== yard
def deck(k, level):
    """Dwelling *k*'s terrace deck, its boards along the wall."""
    x0, x1 = -unit_x(k, 0.0) - DECK_S[1], -unit_x(k, 0.0) - DECK_S[0]
    ya, yb, z = Y_R - 0.10, DECK_Y, L.Z_FLOOR
    t = uv_patch("timber")
    if level >= 2:
        return wedge(x0, x1, Y_R + GAP, yb, z, uv_slats(X, Y, ya, yb, rows=L.SLATS), t)
    B = Builder()
    ym = yb - 10 * L.SLAT
    ring = [(x0, ya), (x1, ya), (x1, ym), (x1, yb), (x0, yb), (x0, ym)]
    for a, b in SB.edges(ring):
        B.face([(*a, 0.0), (*b, 0.0), (*b, z), (*a, z)], t)
    for lo, hi in ((ya, ym), (ym, yb)):
        B.face([(x0, lo, z), (x1, lo, z), (x1, hi, z), (x0, hi, z)], uv_slats(X, Y, lo, hi))
    B.face([(x, y, 0.0) for x, y in reversed(ring)], uv_patch("blank"))
    return B


def screen_x(i):
    """Screen *i*'s centre: on its party line, the end ones just inside."""
    return min(max(-HX + i * UNIT_W, -HX + 0.06), HX - 0.06)


def screen(i, level):
    """A slatted privacy screen, opaque, from the wall out past the deck."""
    x, h = screen_x(i), SCREEN_H
    xr = (x - SCREEN_T / 2.0, x + SCREEN_T / 2.0)
    yr = (Y_R + (-0.10 if level < 2 else GAP), FRONT_MAX)
    end, cap = uv_patch("timber"), uv_patch("timber")
    if level >= 2:
        s = uv_slats(Y, Z, 0.0, h, rows=L.SLATS)
        if level == 2:
            return box(xr, yr, (0.0, h), [end, s, end, s], cap, uv_patch("blank"))
        # LOD3: a wedge, its thickness gone at the far end
        return SB.prism(Builder(), [(xr[0], yr[0]), (xr[1], yr[0]), (x, yr[1])], 0.0, h,
                        [end, s, s], cap, uv_patch("blank"))
    B = Builder()
    ring = [(xr[0], yr[0]), (xr[1], yr[0]), (xr[1], yr[1]), (xr[0], yr[1])]
    for n, (a, b) in enumerate(SB.edges(ring)):
        for z0, z1 in ((0.0, h / 2.0), (h / 2.0, h)):
            B.face([(*a, z0), (*b, z0), (*b, z1), (*a, z1)],
                   uv_slats(Y, Z, z0, z1) if n % 2 else end)
    B.face([(x_, y, h) for x_, y in ring], cap)
    B.face([(x_, y, 0.0) for x_, y in reversed(ring)], uv_patch("blank"))
    return B


def terrace_frame(level):
    """The light timber frame: one beam the terrace's length on a post over
    each screen, and rafters a metre apart back to the wall; on LOD2 every
    other one, as a sliver of four faces."""
    t = uv_patch("timber")
    ends = HX - 0.01
    out = [box((-ends, ends), FRAME_Y, FRAME_Z, t, t, t)]
    for i in range(UNITS + 1):
        x = screen_x(i)
        out.append(upright((x - 0.05, x + 0.05), (FRAME_Y[0] + 0.02, FRAME_Y[1] - 0.02),
                           (SCREEN_H + GAP, FRAME_Z[0] - GAP), "timber", level))
    z0, z1 = FRAME_Z[1] + GAP, FRAME_Z[1] + GAP + RAFTER[1]
    if level == 2:
        for i in range(2, UNITS * 6, 2):
            B, x = Builder(), -HX + i
            a, b = (x - 0.04, Y_R + GAP, z1), (x + 0.04, Y_R + GAP, z1)
            c, d = (x, RAFTER_END, z0), (x, RAFTER_END, z1)
            for f in ((a, b, c), (a, c, d), (a, d, b), (b, d, c)):
                B.face(f, t)
            out.append(B)
    for i in range(UNITS * 6 + 1 if level < 2 else 0):
        x, w = min(max(-HX + i, -HX + 0.06), HX - 0.06), RAFTER[0] / 2.0
        out.append(box((x - w, x + w), (Y_R + GAP, RAFTER_END),
                       (z0, z1), t, t, t))
    return [(b, "tmp_frame%d" % n) for n, b in enumerate(out)]


def far_pipes():
    """LOD2's downpipes: straight, three-sided, their tops just under the
    soffit rather than in it, so they cut nothing."""
    out = []
    for n, ((w, s), pipe) in enumerate(zip(PIPE_SPOTS, PIPES)):
        top = min(pipe.under(0.0), pipe.under(DP.OUT + 2.0 * DP.A))
        short = DP.Pipe(WALLS[w].p0, WALLS[w].p1, s, lambda out: top - DP.BURY - GAP)
        out.append((DP.solid(short, 3, False, L.PIPE_STRIP, L.ATLAS), "tmp_pipe%d" % n))
    return out


# =============================================================== assembly
def build_lod(level):
    base = to_object(body(level), "tmp_body")
    paint = RS.Paint(L.ATLAS, strip=L.PIPE_STRIP)
    parts, loose = [(roof(), "tmp_roof")], terrace_frame(level)
    # what stands clear of the wall on the far tiers costs no cut in it
    near2 = parts if level < 2 else loose
    near3 = parts if level < 3 else loose
    for k in range(UNITS):
        near2.append((store(k, level), "tmp_store%d" % k))
        near3.append((stack(k, level), "tmp_stack%d" % k))
        if level == 2:
            loose.append((tray(k), "tmp_slab%d" % k))
        else:
            near2.append((slab(k, level), "tmp_slab%d" % k))
        if level < 2:
            parts.append((rail(k), "tmp_rail%d" % k))
        near2.append((landing(k, level), "tmp_landing%d" % k))
        if level < 3:
            near2.append((deck(k, level), "tmp_deck%d" % k))
            loose.append((post(k, level), "tmp_post%d" % k))
    near2 += [(screen(i, level), "tmp_screen%d" % i) for i in range(UNITS + 1)]
    if level < 2:
        parts += DP.solids(PIPES, *DP.MODES[level], L.PIPE_STRIP, L.ATLAS)
    elif level == 2:
        loose += far_pipes()
    if level < 2:
        parts += RS.solids([ROOF_LADDER, WALKWAY], level, paint, modes=KIT_MODES)
    obj = union(base, [to_object(B, n) for B, n in parts], snap=asset_build.SNAP)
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
    for B, _name in loose:
        bmesh.ops.recalc_face_normals(B.bm, faces=B.bm.faces[:])
    if level < 2:
        loose += RS.solids([WALL_LADDER], level, paint, modes=KIT_MODES)
    else:                       # the walkway's dark line stays: its plank alone
        loose += [(M, "tmp_walkway") for M in WALKWAY.solid(paint, 1, False)]
    loose += RS.snow_guards(GUARDS, GUARD_MODES[level], paint)
    RS.append(obj, loose, check=True)
    return obj


# ================================================================= checks
# The plot this terrace takes over from an older one: its plan bounds and the
# street doors' places, in the build frame (exported z = -y).
OLD_BOUNDS = (18.39, 7.5625)
OLD_DOORS = [(x, -5.5125) for x in (-14.61, -8.61, -2.61, 3.39, 9.39, 15.39)]
DOOR_TOL = 0.30


def limit_problems(doors, half):
    """Street *doors* (x, y), relative to the pivot, against the old ones,
    and the plan's *half* sizes against the old bounds; prints the
    differences."""
    bad = []
    for n, ((x, y), (ox, oy)) in enumerate(zip(doors, OLD_DOORS)):
        print("LIMIT unit_%d door dx %+.4f dz %+.4f (at most %.2f)"
              % (n + 1, x - ox, oy - y, DOOR_TOL))
        if max(abs(x - ox), abs(y - oy)) > DOOR_TOL:
            bad.append("unit_%d's door is off its old place" % (n + 1))
    print("LIMIT half plan %.4f x %.4f within %.4f x %.4f" % (half + OLD_BOUNDS))
    if half[0] > OLD_BOUNDS[0] or half[1] > OLD_BOUNDS[1]:
        bad.append("the plan leaves the old bounds")
    return bad


def check_layout():
    """What is invisible in the numbers and obvious once rendered."""
    bad = limit_problems([(unit_x(k, L.DOOR_S), Y_F) for k in range(UNITS)],
                         (HX + RAKE, FRONT_MAX))
    if abs(L.BAY_H - max(wall_top(Y_F), 0)) > EPS and L.BAY_H < wall_top(Y_F) - EPS:
        bad.append("LOD3's street bay is lower than its wall")
    if max(soffit_z(Y_F), soffit_z(Y_R)) - L.Z_UPPER > L.STOREY_V + EPS:
        bad.append("the upper storey outgrows its panel")
    if (wall_top(Y_RIDGE) - Z_EAVE_ROW) * PPM + 40.0 > L.PANEL_H:
        bad.append("the gable's top row outgrows its panel")
    for name, w in WALLS.items():
        rects = [(i[0], rects_of(i)[0]) for i in w.items]
        for kind, (a, b, z0, z1) in rects:
            col = [c for c in w.cols if c[0] + 0.05 < a and b < c[1] - 0.05]
            if not col:
                bad.append("%s: %s at %.2f crosses a column" % (name, kind, a))
            for z in w.rows:
                if z0 + EPS < z < z1:
                    bad.append("%s: %s crosses the row at %.2f" % (name, kind, z))
            if z1 > min(w.top(a), w.top(b)) - WALL_INTO - 0.05:
                bad.append("%s: %s runs into the soffit" % (name, kind))
        for i, (ka, a) in enumerate(rects):
            bad += ["%s: %s and %s overlap" % (name, ka, kb)
                    for kb, b in rects[i + 1:] if overlap(a, b, 0.05)]
    for (wall, s), pipe in zip(PIPE_SPOTS, PIPES):
        avoid = [(i[0],) + rects_of(i)[0][:2] for i in WALLS[wall].items]
        for i in range(UNITS):
            o = i * UNIT_W
            if wall == "front":
                avoid += [("store", o + L.STORE_S[0], o + L.STORE_S[1]),
                          ("slab", o + SLAB_S[0], o + SLAB_S[1])]
            else:
                avoid += [("deck", o + DECK_S[0], o + DECK_S[1], DP.A + 0.05),
                          ("screen", o - SCREEN_T / 2.0, o + SCREEN_T / 2.0, DP.A + 0.03)]
        bad += DP.problems(pipe, "the %s pipe at %.2f" % (wall, s), avoid)
    avoid = [(i[0],) + rects_of(i)[0][:2] for i in WALLS["rear"].items]
    avoid += [("deck", i * UNIT_W + DECK_S[0], i * UNIT_W + DECK_S[1], 0.05)
              for i in range(UNITS)]
    bad += RS.problems(WALL_LADDER, "the wall ladder", avoid)
    if STACK_TOP - FLUE_DEPTH < sheet_z(STACK_Y - STACK[1]) + 0.05:
        bad.append("a flue's floor is down in the roof")
    bal = next(i for i in L.FRONT_UNIT if i[0] == "door_glz_b")
    r = rects_of(bal)[0]
    if r[0] < SLAB_S[0] + RAIL_IN + RAIL_T + 0.05 or r[1] > SLAB_S[1] - RAIL_IN - RAIL_T - 0.05:
        bad.append("the balcony's rail meets its door")
    if not 0.0 < r[2] - SLAB_Z[1] < 0.20:
        bad.append("the balcony's deck is not a step under its door")
    if SLAB_Z[0] - L.Z_FLOOR < 2.40:
        bad.append("the slab is low over the landing")
    return bad


def build_all():
    return BUILD.build_all(check_layout, build_lod)


# ================================================================== facts
def facts():
    """The sidecar's per-asset half. The footprint is the prism and the six
    stores; decks, screens, landings and the ladder are left out. Both
    storeys are the whole plate: the upper floor has 3.3 m at either eave."""
    piv = BUILD.pivot
    bad = limit_problems([(unit_x(k, L.DOOR_S) - piv[0], Y_F - piv[1]) for k in range(UNITS)],
                         asset_half())
    if bad:
        raise ValueError("; ".join(bad))
    footprint = [(-HX, Y_R), (-HX, Y_F)]
    for k in range(UNITS):
        x0, x1 = unit_x(k, L.STORE_S[0]), unit_x(k, L.STORE_S[1])
        footprint += [(x0, Y_F), (x0, -FRONT_MAX), (x1, -FRONT_MAX), (x1, Y_F)]
    footprint += [(HX, Y_F), (HX, Y_R)]

    def door(name, kind, opening, p0, p1, s, z, **kw):
        return model_facts.wall_door(name, kind, p0, p1, s, z, *L.OPENINGS[opening][:2], **kw)

    front, rear = WALLS["front"], WALLS["rear"]
    s_yard = next(s for kind, s, _z in L.REAR_UNIT if kind == "door_glz")
    doors = [door("unit_%d" % (k + 1), "entrance", "door_front", front.p0, front.p1,
                  k * UNIT_W + L.DOOR_S, L.Z_FLOOR, main=k == UNITS // 2) for k in range(UNITS)]
    doors += [door("unit_%d_back" % (k + 1), "service", "door_glz", rear.p0, rear.p1,
                   (UNITS - 1 - k) * UNIT_W + s_yard, L.Z_FLOOR) for k in range(UNITS)]
    doors += [door("unit_%d_balcony" % (k + 1), "balcony", "door_glz_b", front.p0, front.p1,
                   k * UNIT_W + L.DOOR_S, L.Z_UPPER) for k in range(UNITS)]
    doors += [door("store_%d" % (k + 1), "store", "door_store", *store_door(k),
                   L.STORE_OUT / 2.0, L.Z_FLOOR) for k in range(UNITS)]
    plate = 2.0 * HX * (Y_R - Y_F)
    return {"hero": False, "dwellings": UNITS, "footprint": footprint,
            "storeys": [(L.Z_FLOOR, plate), (L.Z_UPPER, plate)], "doors": doors}


def asset_half():
    lo, hi = asset_build.plan_box(BUILD.lod(0))
    return tuple(max(abs(lo[i]), abs(hi[i])) for i in (0, 1))


def render_views(out_dir, level=0, res=(1600, 900), **kw):
    """The six working views (shell_build.render_views()), never committed."""
    return SB.render_views(BUILD, out_dir, level, res, **kw)


if __name__ == "__main__":
    BUILD.main(build_all, facts)
