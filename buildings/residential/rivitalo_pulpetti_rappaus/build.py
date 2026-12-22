# SPDX-License-Identifier: GPL-3.0-or-later

"""Deterministic rebuild of rivitalo_pulpetti_rappaus, all four LOD tiers.

    python3 facade_atlas.py export                       # the textures first
    blender --background source.blend --python build.py  # build, export, render

A composite Finnish terrace of about 2018: four two-storey dwellings in one
light rendered box under one 1:8 single-pitch roof that rises from the street
to the yard. On the street each dwelling has a one-storey block of dark
upright boards with the front door and the store's door, under a thin canopy;
on the yard the box runs on two metres as a deep frame, a balcony over a
terrace for each dwelling, with dark rails and one tall slatted panel a bay.

The box with its openings and the frame's eight niches is one closed solid;
the roof slab, blocks, canopies, landings and downpipes are unioned into it.
What touches nothing (rails, slatted panels, screens, vent housings, the wall
ladder, the snow guards) is appended after the weld as closed solids of its
own, and on the far tiers the blocks, canopies, landings and pipes join them,
1.5 mm clear of the walls, so they cost no cut in them.

Every number the two files share is imported from facade_atlas.py.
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
BUILD = asset_build.Asset(L.ASSET, HERE, L.VARIANTS, L.DEFAULT_VARIANT, tint=L.LIT_FACTOR)
Builder = functools.partial(SB.Builder, L.ATLAS)
PPM, EPS, GAP = L.PPM, 1e-6, RS.LEAN_GAP
UNITS, UNIT_W = L.UNITS, L.UNIT_W

# ---------------------------------------------------------------- massing
HX = UNITS * UNIT_W / 2.0
Y_F, Y_R = -5.20, 4.00                       # street and yard wall planes
Y_O = Y_R + L.FRAME_D                        # the balcony frame's face
EAVE_S, EAVE_Y, RAKE = 0.20, 0.20, 0.15
Z_EDGE, TAN = 6.15, 1.0 / 8.0                # the sheet's top at the street edge; its rise
ROOF_T = L.FASC_H / PPM                      # the slab, vertically
WALL_INTO = 0.10                             # the walls run on up into the slab


def sheet_z(y):
    """The roof sheet's top at plan *y*: 6.15 at the street edge, 7.60 over the yard."""
    return Z_EDGE + (y - (Y_F - EAVE_S)) * TAN


def soffit_z(y):
    return sheet_z(y) - ROOF_T


def wall_top(y):
    return soffit_z(y) + WALL_INTO


# The entrance-and-store block, its canopy and landing.
Y_B = -7.02                                  # the block's front: the doors' plane
FRONT_MAX = 7.62                             # canopies and screens: the plan's edges
BURY = 0.10
CANOPY_S = (L.BLOCK_S[0] - 0.10, L.BLOCK_S[1] + 0.10)
CANOPY_T = 0.16
LANDING_S = (L.BLOCK_S[0] + 0.15, L.BLOCK_S[1] - 0.10)
LANDING_Y = -7.52

# The yard: rails in the upper niches, a panel a bay, screens on the party lines.
RAIL_Y = (Y_O - 0.14, Y_O - 0.09)
PANEL_T = 0.07
SCREEN_T, SCREEN_H = 0.10, 1.80

# One low vent housing a dwelling.
VENT_S, VENT_Y, VENT, VENT_H = 3.00, 0.60, 0.40, 0.50
HOOD, HOOD_T = 0.50, 0.12


def unit_x(k, s):
    """x of street coordinate *s* in dwelling *k* (0 at the -X end)."""
    return -HX + k * UNIT_W + s


def yard_x(i, s):
    """x of yard coordinate *s* in bay *i*, both counted from the +X end."""
    return HX - i * UNIT_W - s


def niche_s(i):
    """Bay *i*'s clear opening in the frame, along the bay."""
    return (L.FIN_END if i == 0 else L.FIN,
            UNIT_W - (L.FIN_END if i == UNITS - 1 else L.FIN))


# ------------------------------------------------------------------ walls
class Wall:
    """A wall: *items* are (kind, s, sill z), *top* its top as a function of
    s, *niches* the frame's (s0, s1, z0, z1, name, bay's s)."""

    def __init__(self, p0, p1, items, top, niches=()):
        self.p0, self.p1, self.fr = p0, p1, InwardFrame(p0, p1)
        self.items, self.top, self.niches = items, top, niches


def _niches():
    out = []
    for i in range(UNITS):
        o = i * UNIT_W
        a, b = niche_s(i)
        out += [(o + a, o + b, L.Z_FLOOR, L.HEAD_G, "back_g", o),
                (o + a, o + b, L.Z_UPPER, L.HEAD_U, "back_u", o)]
    return out


WALLS = {
    "front": Wall((-HX, Y_F), (HX, Y_F), [(k, i * UNIT_W + s, z) for i in range(UNITS)
                                          for k, s, z in L.FRONT_UNIT], lambda s: wall_top(Y_F)),
    "east": Wall((HX, Y_F), (HX, Y_O), [(k, L.GABLE_S, z) for k, z in L.GABLE_ITEMS],
                 lambda s: wall_top(Y_F + s)),
    "rear": Wall((HX, Y_O), (-HX, Y_O), [], lambda s: wall_top(Y_O), _niches()),
    "west": Wall((-HX, Y_O), (-HX, Y_F), [(k, Y_O - Y_F - L.GABLE_S, z)
                                          for k, z in L.GABLE_ITEMS],
                 lambda s: wall_top(Y_O - s)),
}
ROWS = (0.0, L.Z_FLOOR, L.Z_UPPER)           # plinth, ground storey, upper storey

# ------------------------------------------------- rainwater and roof kit
PIPE_SPOTS = [k * UNIT_W for k in range(1, UNITS)]           # on the party lines
PIPES = [DP.Pipe(WALLS["front"].p0, WALLS["front"].p1, s, lambda out: soffit_z(Y_F - out))
         for s in PIPE_SPOTS]
EAVE_F = RS.Eave(WALLS["front"].p0, WALLS["front"].p1, soffit_z(Y_F), EAVE_S, Z_EDGE, TAN)
# The wall ladder: the blank rear half of the gable off the catalog view, just
# far enough down the slope to stay under the 8 m that would need a cage. A
# cage would reach 0.9 m out, and move the pivot and so the doors by 0.4 m.
LADDER_Y = 1.00
RAKE_W = RS.Eave(WALLS["west"].p0, WALLS["west"].p1, soffit_z(LADDER_Y - RS.HALF), RAKE,
                 sheet_z(LADDER_Y), 0.0)
WALL_LADDER = RS.WallLadder(RAKE_W, Y_O - LADDER_Y, foot=0.01, lean=True)
KIT_MODES = ((1, True), (1, False), (2, False), (None, False))
GUARDS = [(EAVE_F, k * UNIT_W + CANOPY_S[0], k * UNIT_W + CANOPY_S[1]) for k in range(UNITS)]
GUARD_MODES = ((RS.GUARD_V, "box", "prism"), (RS.GUARD_V, "prism", None),
               (RS.GUARD_V, "prism", None), None)


# ------------------------------------------------------------ UV mappings
def uv_patch(name):
    return SB.uv_patch(L.PATCHES[name])


def uv_render(along, row):
    """The render at true height from the ground: *row* 1 the ground storey, 2
    the upper one, 3 the wall over Z_FOLD, which runs back down the band, so
    nothing jumps at the fold."""
    if row == 3:
        return lambda co: (along(co) * PPM, L.UPPER_Y0 + L.UPPER_H - (co.z - L.Z_FOLD) * PPM)
    y0, z0 = (L.GROUND_Y0, L.Z_FLOOR) if row == 1 else (L.UPPER_Y0, L.Z_UPPER)
    return lambda co: (along(co) * PPM, y0 + (co.z - z0) * PPM)


def uv_lining(along, z0, z1):
    """The balconies' upright boards, one length from *z0* to *z1*."""
    return lambda co: (along(co) * PPM, L.LINING_Y0 + (co.z - z0) / (z1 - z0) * L.LINING_H)


def uv_conc(along):
    return lambda co: (along(co) * PPM, L.CONC_Y0 + min(co.z, L.Z_FLOOR) / L.Z_FLOOR * L.CONC_H)


def uv_slats(along, across, a0, a1):
    """Eleven slats from *a0* to *a1*, running along *along*."""
    k = L.SLAT_H * PPM / (a1 - a0)
    return lambda co: (along(co) * PPM, L.SLAT_Y0 + (across(co) - a0) * k)


def uv_far(name, along, z0=0.0):
    x, y = L.FAR[name][:2]
    return lambda co: (x + along(co) * L.PPM3, y + (co.z - z0) * L.PPM3)


def X(co):
    return co.x


def Y(co):
    return co.y


def Z(co):
    return co.z


def box(xr, yr, zr, sides, top, bottom):
    return SB.box(Builder(), *xr, *yr, *zr, sides, top, bottom)


# ================================================================== walls
def frame_rect(item):
    return SB.item_rects(L.OPENINGS[item[0]], item[1], item[2])[0]


def hole_rect(item):
    """An opening with the apron of render under its sill, if it has one."""
    a, b, z0, z1 = frame_rect(item)
    return (a, b, z0 - (L.APRON if item[0] in L.APRONS else 0.0), z1)


def add_item(B, fr, item, near=0.0):
    """One opening's faces on *fr* at depth *near*; returns its outline."""
    r, hole = frame_rect(item), hole_rect(item)
    fn = SB.uv_region(fr, L.ITEM_ORIGIN[item[0]] + (0, 0), r[0], r[2], PPM)
    if hole != r:
        B.face([fr.P(s, z, near) for s, z in rect_poly((r[0], r[1], hole[2], r[2]))], fn)
    SB.recess(B, fr, rect_poly(r), near, near + L.REVEAL, fn, uv_patch("reveal"))
    # the outline carries the sill's two corners, where apron and reveal meet
    a, b, z0, z1 = hole
    return [(a, z0), (b, z0), (b, r[2]), (b, z1), (a, z1), (a, r[2])] if hole != r \
        else rect_poly(hole)


def add_niche(B, fr, n, level):
    """One of the frame's niches: floor, sides, ceiling, and the yard wall at
    its back with that storey's openings."""
    s0, s1, z0, z1, name, o = n
    d, up = L.FRAME_D, name == "back_u"

    side = uv_lining(lambda co: Y_O - co.y, z0, z1)
    if level == 3:
        # the rail is painted on the frame; behind it the floor falls away
        zf = L.RAIL_Z[1] if up else z0
        side = uv_patch("ceiling")
        floor = uv_patch("rail_edge" if up else "ceiling")
        B.face([fr.P(s0, zf), fr.P(s1, zf), fr.P(s1, z0, d), fr.P(s0, z0, d)], floor)
        B.face([fr.P(s1, zf), fr.P(s1, z1), fr.P(s1, z1, d), fr.P(s1, z0, d)], side)
        B.face([fr.P(s1, z1), fr.P(s0, z1), fr.P(s0, z1, d), fr.P(s1, z1, d)], side)
        B.face([fr.P(s0, z1), fr.P(s0, zf), fr.P(s0, z0, d), fr.P(s0, z1, d)], side)
        B.face([fr.P(s, z, d) for s, z in rect_poly((s0, s1, z0, z1))],
               uv_far(name, lambda co: fr.s_of(co) - o, z0))
        return (s0, s1, zf, z1)
    # a concrete balcony; the terrace is decked in the lining's boards
    floor = uv_patch("tread") if up else (
        lambda co: (co.x * PPM, L.LINING_Y0 + (co.y - Y_R) / L.FRAME_D * L.LINING_H))
    items = [(k, o + s, z) for k, s, z in L.BACK_UNIT[name]]
    out = [(s0, z0)]
    for r in sorted(hole_rect(i) for i in items if abs(hole_rect(i)[2] - z0) < EPS):
        out += [(r[0], z0), (r[0], r[3]), (r[1], r[3]), (r[1], z0)]
    out += [(s1, z0), (s1, z1), (s0, z1)]
    feet = [p for p in out if abs(p[1] - z0) < EPS]
    B.face([fr.P(s0, z0), fr.P(s1, z0)] + [fr.P(s, z, d) for s, z in reversed(feet)], floor)
    for (a, za), (b, zb), fn in (((s1, z0), (s1, z1), side), ((s1, z1), (s0, z1),
                                 uv_patch("ceiling")), ((s0, z1), (s0, z0), side)):
        B.face([fr.P(a, za), fr.P(b, zb), fr.P(b, zb, d), fr.P(a, za, d)], fn)
    holes = []
    for i in items:
        h = add_item(B, fr, i, d)
        if abs(hole_rect(i)[2] - z0) > EPS:
            holes.append(h)
    fill_region(B, fr, out, holes, uv_lining(fr.s_of, z0, z1), out=d)
    return (s0, s1, z0, z1)


def build_wall(B, w, level):
    """The three rows of *w* round its openings. An opening on a row's foot
    is a notch in that row and two points on the edge below it."""
    fr = w.fr
    outlines = [add_item(B, fr, i) for i in w.items]
    outlines += [rect_poly(add_niche(B, fr, n, level)) for n in w.niches]
    rects = [(min(p[0] for p in o), max(p[0] for p in o), min(p[1] for p in o),
              max(p[1] for p in o), o) for o in outlines]
    for n, z0 in enumerate(ROWS):
        last = n == len(ROWS) - 1
        za, zb = (w.top(0.0), w.top(fr.L)) if last else (ROWS[n + 1],) * 2
        feet = sorted(r for r in rects if abs(r[2] - z0) < EPS)
        above = sorted(r for r in rects if not last and abs(r[2] - za) < EPS)
        out = [(0.0, z0)]
        for r in feet:
            out += [(r[0], z0), (r[0], r[3]), (r[1], r[3]), (r[1], z0)]
        out += [(fr.L, z0), (fr.L, zb)]
        for r in reversed(above):
            out += [(r[1], za), (r[0], za)]
        out.append((0.0, za))
        fn = uv_conc(fr.s_of) if n == 0 else uv_render(fr.s_of, n)
        holes = [r[4] for r in rects if z0 + EPS < r[2] and (last or r[2] < za - EPS)]
        if last and max(za, zb) > L.Z_FOLD:
            # the wall over the fold is a face of its own, meeting it there
            f = L.Z_FOLD
            s = fr.L * (f - za) / (zb - za) if za != zb else None
            low, high = [], []
            for p, q in zip(out, out[1:] + out[:1]):
                (low if p[1] < f else high).append(p)
                if (p[1] < f) != (q[1] < f):
                    c = (p[0] if abs(p[0] - q[0]) < EPS else s, f)
                    low.append(c)
                    high.append(c)
            fill_region(B, fr, high, [], uv_render(fr.s_of, 3), quad=True)
            out = low
        fill_region(B, fr, out, holes, fn, quad=True)


def build_far_walls(B):
    """LOD3's walls: one painted quad a dwelling on the street, one polygon a
    gable, and the frame's bays, each round its two niches."""
    fr = WALLS["front"].fr
    for k in range(UNITS):
        s0 = k * UNIT_W
        B.face([fr.P(s, z) for s, z in rect_poly((s0, s0 + UNIT_W, 0.0, wall_top(Y_F)))],
               uv_far("front", lambda co: fr.s_of(co) - s0))
    for name in ("east", "west"):
        w = WALLS[name]
        B.face([w.fr.P(s, z) for s, z in ((0.0, 0.0), (w.fr.L, 0.0), (w.fr.L, w.top(w.fr.L)),
                                         (0.0, w.top(0.0)))],
               uv_far("gable", lambda co: co.y - Y_F))
    w = WALLS["rear"]
    for i in range(UNITS):
        o = i * UNIT_W
        holes = [rect_poly(add_niche(B, w.fr, n, 3)) for n in w.niches[2 * i:2 * i + 2]]
        fill_region(B, w.fr, rect_poly((o, o + UNIT_W, 0.0, wall_top(Y_O))), holes,
                    uv_far("rear", lambda co: w.fr.s_of(co) - o))


def body(level):
    B = Builder()
    if level == 3:
        build_far_walls(B)
    else:
        for w in WALLS.values():
            build_wall(B, w, level)
    SB.close_solid(B, uv_patch("blank"))
    return B


# =================================================================== roof
def roof():
    """The whole roof as one slab, one wedge from the street to the yard."""
    B = Builder()
    ys, ye, x0, x1 = Y_F - EAVE_S, Y_O + EAVE_Y, -HX - RAKE, HX + RAKE
    s0, s1, t0, t1 = soffit_z(ys), soffit_z(ye), sheet_z(ys), sheet_z(ye)

    def sheet(co):
        return ((co.x + 16.0) * PPM, L.ROOF_Y0 + L.ROOF_IN
                + (co.y - ys) / (ye - ys) * (L.ROOF_H - 2.0 * L.ROOF_IN))

    def rake(co):
        return (co.y * PPM, L.VERGE_Y0 + (co.z - soffit_z(co.y)) * PPM)

    B.face([(x0, ys, s0), (x1, ys, s0), (x1, ys, t0), (x0, ys, t0)],
           lambda co: (co.x * PPM, L.FASC_Y0 + (co.z - s0) * PPM))
    B.face([(x1, ye, s1), (x0, ye, s1), (x0, ye, t1), (x1, ye, t1)],
           lambda co: (co.x * PPM, L.VERGE_Y0 + (co.z - s1) * PPM))
    B.face([(x0, ys, t0), (x1, ys, t0), (x1, ye, t1), (x0, ye, t1)], sheet)
    B.face([(x0, ye, s1), (x1, ye, s1), (x1, ys, s0), (x0, ys, s0)], uv_patch("soffit"))
    B.face([(x1, ys, s0), (x1, ye, s1), (x1, ye, t1), (x1, ys, t0)], rake)
    B.face([(x0, ye, s1), (x0, ys, s0), (x0, ys, t0), (x0, ye, t1)], rake)
    return B


def vent(k, level):
    """A dwelling's low sheet housing, clear of the roof sheet, and its hood."""
    x, s, c = unit_x(k, VENT_S), uv_patch("steel"), uv_patch("cap")
    top = sheet_z(VENT_Y) + VENT_H
    B = Builder()
    ring = [(x - VENT, VENT_Y - VENT), (x + VENT, VENT_Y - VENT), (x + VENT, VENT_Y + VENT),
            (x - VENT, VENT_Y + VENT)]
    foot = [(a, b, sheet_z(b) + GAP) for a, b in ring]
    for n in range(4):
        m = (n + 1) % 4
        B.face([foot[n], foot[m], (*ring[m], top), (*ring[n], top)], s)
    B.face([(*p, top) for p in ring], c)
    B.face(foot[::-1], uv_patch("blank"))
    if level == 3:
        return [B]
    return [B, box((x - HOOD, x + HOOD), (VENT_Y - HOOD, VENT_Y + HOOD),
                   (top + GAP, top + HOOD_T), s, c, uv_patch("soffit"))]


# =============================================================== entrance
def block(k, level):
    """The dark box with the front door and the store's door in its front."""
    B = Builder()
    x0, x1 = unit_x(k, L.BLOCK_S[0]), unit_x(k, L.BLOCK_S[1])
    yb = Y_F + (BURY if level < 2 else -GAP)
    h = L.BLOCK_H + (0.02 if level < 2 else -GAP)
    bx, by, bw, _bh = L.BLOCK
    # the front's halves meet on a board joint, off the vertex cache's rounding ties
    half = round(17 * L.BOARD_PX / PPM, 3)
    for n, (p0, p1) in enumerate((((x0, Y_B), (x1, Y_B)), ((x1, Y_B), (x1, yb)),
                                  ((x0, yb), (x0, Y_B)))):
        fr = InwardFrame(p0, p1)
        if n:                                         # a side
            off = bw - fr.L * PPM if n == 2 else 0.0
            B.face([fr.P(s, z) for s, z in rect_poly((0.0, fr.L, 0.0, h))],
                   lambda co: (bx + off + fr.s_of(co) * PPM, by + co.z * PPM))
            continue
        if level == 3:
            fx, fy = L.BLOCK_FAR[:2]
            B.face([fr.P(s, z) for s, z in rect_poly((0.0, fr.L, 0.0, h))],
                   lambda co: (fx + fr.s_of(co) * L.FAR_PPM, fy + co.z * L.FAR_PPM))
            continue
        for item, (a, b) in zip(L.BLOCK_ITEMS, ((0.0, half), (half, fr.L))):
            hole = add_item(B, fr, item)
            fill_region(B, fr, rect_poly((a, b, 0.0, h)), [hole],
                        lambda co: (bx + (fr.s_of(co) - a) * PPM, by + co.z * PPM))
    ring = [(x0, Y_B), (x0 + half, Y_B), (x1, Y_B), (x1, yb), (x0, yb)]
    if level == 3:
        del ring[1]
    B.face([(x1, yb, 0.0), (x0, yb, 0.0), (x0, yb, h), (x1, yb, h)], uv_patch("blank"))
    B.face([(*p, h) for p in ring], uv_patch("cap"))
    B.face([(*p, 0.0) for p in ring[::-1]], uv_patch("blank"))
    return B


def canopy(k, level):
    """The block's thin roof plate, run out over the two doors."""
    return box((unit_x(k, CANOPY_S[0]), unit_x(k, CANOPY_S[1])),
               (-FRONT_MAX, Y_F + (BURY if level < 2 else -GAP)),
               (L.BLOCK_H, L.BLOCK_H + CANOPY_T), uv_patch("steel"), uv_patch("cap"),
               uv_patch("soffit"))


def landing(k, level):
    """One riser up to both doors."""
    xr = (unit_x(k, LANDING_S[0]), unit_x(k, LANDING_S[1]))
    if level < 2:
        return box(xr, (LANDING_Y, Y_B + 0.05), (0.0, L.Z_FLOOR), [uv_conc(X), uv_conc(Y)] * 2,
                   uv_patch("tread"), uv_patch("blank"))
    # a far tier's: top and front edge at full size, its underside rising to
    # the block; eight triangles, clear of everything
    B, y, z = Builder(), Y_B - GAP, L.Z_FLOOR
    a, b, c, d = (xr[0], y, z), (xr[1], y, z), (xr[1], LANDING_Y, z), (xr[0], LANDING_Y, z)
    e, f = (xr[1], LANDING_Y, 0.0), (xr[0], LANDING_Y, 0.0)
    front, hidden = uv_conc(X), uv_patch("blank")
    for pts, fn in (((a, b, c, d), uv_patch("tread")), ((d, c, e, f), front),
                    ((f, e, b, a), hidden), ((a, d, f), front), ((b, e, c), front)):
        B.face(pts, fn)
    return B


# =================================================================== yard
def rail(i):
    """Bay *i*'s balcony rail: one dark opaque sheet between the fins."""
    a, b = niche_s(i)
    x0, x1 = yard_x(i, b) + GAP, yard_x(i, a) - GAP
    rx, ry, rw, rh = L.RAIL
    z0, z1 = L.RAIL_Z

    def face(co):
        return (rx + (x1 - co.x) / (x1 - x0) * rw, ry + (co.z - z0) / (z1 - z0) * rh)
    e = uv_patch("rail_edge")
    return box((x0, x1), RAIL_Y, L.RAIL_Z, [face, e, face, e], e, e)


def panel(i):
    """Bay *i*'s slatted panel, two storeys tall, hung on the frame's face."""
    xr = (yard_x(i, L.PANEL_S[1]), yard_x(i, L.PANEL_S[0]))
    s, e = uv_slats(Z, X, *xr), uv_patch("slat")
    return box(xr, (Y_O + GAP, Y_O + PANEL_T), L.PANEL_Z, [s, e, s, e], e, e)


def screen(i, level):
    """A slatted privacy screen, opaque, from the frame out to the plan's
    edge: on its party line, the end ones just inside."""
    x = min(max(-HX + i * UNIT_W, -HX + 0.06), HX - 0.06)
    xr, yr = (x - SCREEN_T / 2.0, x + SCREEN_T / 2.0), (Y_O + GAP, FRONT_MAX)
    s, e = uv_slats(Z, Y, *yr), uv_patch("slat")
    if level == 3:                  # a wedge, its thickness gone at the far end
        return SB.prism(Builder(), [(xr[0], yr[0]), (xr[1], yr[0]), (x, yr[1])], 0.0, SCREEN_H,
                        [e, s, s], e, uv_patch("blank"))
    return box(xr, yr, (0.0, SCREEN_H), [e, s, e, s], e, uv_patch("blank"))


def far_pipes():
    """The far tiers' downpipes: straight, three-sided, their tops just under
    the soffit rather than in it, so they cut nothing."""
    out = []
    for n, s in enumerate(PIPE_SPOTS):
        top = PIPES[n].under(DP.OUT + 2.0 * DP.A)
        short = DP.Pipe(WALLS["front"].p0, WALLS["front"].p1, s,
                        lambda out: top - DP.BURY - GAP)
        out.append((DP.solid(short, 3, False, L.PIPE_STRIP, L.ATLAS), "tmp_pipe%d" % n))
    return out


# =============================================================== assembly
def build_lod(level):
    base = to_object(body(level), "tmp_body")
    paint = RS.Paint(L.ATLAS, strip=L.PIPE_STRIP)
    parts, loose = [(roof(), "tmp_roof")], []
    # what stands clear of the wall on the far tiers costs no cut in it
    near = parts if level < 2 else loose
    for k in range(UNITS):
        near += [(block(k, level), "tmp_block%d" % k), (canopy(k, level), "tmp_canopy%d" % k),
                 (landing(k, level), "tmp_landing%d" % k)]
        loose += [(B, "tmp_vent%d" % k) for B in vent(k, level)]
        loose.append((panel(k), "tmp_panel%d" % k))
        if level < 3:
            loose.append((rail(k), "tmp_rail%d" % k))
    loose += [(screen(i, level), "tmp_screen%d" % i) for i in range(UNITS + 1)]
    if level < 2:
        parts += DP.solids(PIPES, *DP.MODES[level], L.PIPE_STRIP, L.ATLAS)
    else:
        loose += far_pipes()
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
    # the ladder sets the plan's -X edge, so its rails stay on every tier
    loose += RS.solids([WALL_LADDER], level, paint, extents=True, modes=KIT_MODES)
    loose += RS.snow_guards(GUARDS, GUARD_MODES[level], paint)
    RS.append(obj, loose, check=True)
    return obj


# ================================================================= checks
# The plot this terrace takes over from an older one: its plan bounds and the
# street doors' places, in the exported frame (x, z), relative to the pivot.
OLD_BOUNDS = (15.69, 7.72)
OLD_DOORS = [(x, 7.12) for x in (-11.16, -3.66, 3.84, 11.34)]
DOOR_TOL = 0.30


def limit_problems(doors, half):
    """Street *doors* (exported x, z, relative to the pivot) against the old
    ones, and the plan's *half* sizes against the old bounds; prints the
    differences."""
    bad = []
    for n, ((x, z), (ox, oz)) in enumerate(zip(doors, OLD_DOORS)):
        print("LIMIT unit_%d door x %.4f z %.4f: dx %+.4f dz %+.4f (at most %.2f)"
              % (n + 1, x, z, x - ox, z - oz, DOOR_TOL))
        if max(abs(x - ox), abs(z - oz)) > DOOR_TOL:
            bad.append("unit_%d's door is off its old place" % (n + 1))
    print("LIMIT half plan %.4f x %.4f within %.4f x %.4f" % (tuple(half) + OLD_BOUNDS))
    if half[0] > OLD_BOUNDS[0] or half[1] > OLD_BOUNDS[1]:
        bad.append("the plan leaves the old bounds")
    return bad


def plan_limits():
    """The plan as designed: (pivot x, y), (half width, half depth)."""
    x0 = -HX - WALL_LADDER.standoff - RS.RAIL_D
    x1, y0, y1 = HX + RAKE, -FRONT_MAX, FRONT_MAX
    return ((x0 + x1) / 2.0, (y0 + y1) / 2.0), ((x1 - x0) / 2.0, (y1 - y0) / 2.0)


def exported_doors(piv):
    return [(unit_x(k, L.DOOR_S) - piv[0], -(Y_B - piv[1])) for k in range(UNITS)]


def check_layout():
    """What is invisible in the numbers and obvious once rendered."""
    piv, half = plan_limits()
    bad = limit_problems(exported_doors(piv), half)
    if not max(wall_top(Y_F), L.HEAD_U) < L.Z_FOLD < wall_top(Y_O):
        bad.append("the render's fold meets the street wall's top or the balconies")
    if wall_top(Y_O) - L.Z_FOLD > L.Z_FOLD - L.Z_UPPER:
        bad.append("the wall outgrows the upper render band")
    if wall_top(Y_F) > L.FAR_H["front"] or wall_top(Y_O) > L.FAR_H["rear"]:
        bad.append("LOD3's elevations are lower than their walls")
    if TAN > 0.125 + EPS:
        bad.append("the roof is steeper than 1:8 and needs a roof ladder")
    if WALL_LADDER.length > RS.CAGE_LADDER:
        bad.append("the wall ladder needs a cage")
    for name, w in WALLS.items():
        rects = [(i[0], hole_rect(i)) for i in w.items]
        for kind, (a, b, z0, z1) in rects:
            if a < 0.3 or b > w.fr.L - 0.3:
                bad.append("%s: %s is at the corner" % (name, kind))
            for z in ROWS:
                if z0 - EPS < z < z1:
                    bad.append("%s: %s crosses the row at %.2f" % (name, kind, z))
            if z1 > min(w.top(a), w.top(b)) - WALL_INTO - 0.05:
                bad.append("%s: %s runs into the soffit" % (name, kind))
        for i, (ka, a) in enumerate(rects):
            bad += ["%s: %s and %s overlap" % (name, ka, kb)
                    for kb, b in rects[i + 1:] if overlap(a, b, 0.05)]
    for name, items in L.BACK_UNIT.items():
        for i in items:
            a, b, z0, z1 = hole_rect(i)
            if a < L.FIN_END + 0.10 or b > L.PANEL_S[0] - 0.10:
                bad.append("%s: %s meets a fin or the slatted panel" % (name, i[0]))
            if z1 > (L.HEAD_G if name == "back_g" else L.HEAD_U) - 0.10:
                bad.append("%s: %s meets the ceiling" % (name, i[0]))
    # nothing of the street wall behind a block or its canopy
    for kind, s, z in L.FRONT_UNIT:
        a, b, z0, _z1 = hole_rect((kind, s, z))
        if z0 < L.BLOCK_H + CANOPY_T + 0.10 and a < CANOPY_S[1] + 0.10 and b > CANOPY_S[0]:
            bad.append("front: %s is behind the block" % kind)
    for s, pipe in zip(PIPE_SPOTS, PIPES):
        avoid = [(i[0],) + frame_rect(i)[:2] for i in WALLS["front"].items]
        avoid += [("canopy", k * UNIT_W + CANOPY_S[0], k * UNIT_W + CANOPY_S[1])
                  for k in range(UNITS)]
        bad += DP.problems(pipe, "the pipe at %.2f" % s, avoid)
    avoid = [(i[0],) + frame_rect(i)[:2] for i in WALLS["west"].items]
    avoid.append(("balcony frame", 0.0, L.FRAME_D))
    bad += RS.problems(WALL_LADDER, "the wall ladder", avoid)
    return bad


def build_all():
    return BUILD.build_all(check_layout, build_lod)


# ================================================================== facts
def facts():
    """The sidecar's per-asset half. The footprint is the box to its yard
    wall and the four blocks; the balcony frame, open to the yard, is left
    out with the canopies, landings, screens and the ladder. The blocks count
    into the ground storey."""
    piv = BUILD.pivot
    lo, hi = asset_build.plan_box(BUILD.lod(0))
    bad = limit_problems(exported_doors(piv),
                         [max(abs(lo[i]), abs(hi[i])) for i in (0, 1)])
    if bad:
        raise ValueError("; ".join(bad))
    footprint = [(-HX, Y_R), (-HX, Y_F)]
    for k in range(UNITS):
        x0, x1 = unit_x(k, L.BLOCK_S[0]), unit_x(k, L.BLOCK_S[1])
        footprint += [(x0, Y_F), (x0, Y_B), (x1, Y_B), (x1, Y_F)]
    footprint += [(HX, Y_F), (HX, Y_R)]

    street, yard = ((-HX, Y_B), (HX, Y_B)), ((HX, Y_R), (-HX, Y_R))

    def door(name, kind, wall, s, z, size, **kw):
        return model_facts.wall_door(name, kind, *wall, s, z, *size, **kw)

    front, store = L.OPENINGS["door_front"][:2], L.OPENINGS["door_store"][:2]
    doors = [door("unit_%d" % (k + 1), "entrance", street, k * UNIT_W + L.DOOR_S, L.Z_FLOOR,
                  front, main=k == 2) for k in range(UNITS)]
    for name, kind, z in (("back", "service", L.Z_FLOOR), ("balcony", "balcony", L.Z_UPPER)):
        doors += [door("unit_%d_%s" % (k + 1, name), kind, yard,
                       (UNITS - 1 - k) * UNIT_W + L.leaf_s(), z, L.LEAF) for k in range(UNITS)]
    doors += [door("store_%d" % (k + 1), "store", street, k * UNIT_W + L.STORE_S, L.Z_FLOOR,
                   store) for k in range(UNITS)]
    plate = 2.0 * HX * (Y_R - Y_F)
    return {"hero": False, "dwellings": UNITS, "footprint": footprint,
            "storeys": [(L.Z_FLOOR, plate + UNITS * L.BLOCK_W * (Y_F - Y_B)),
                        (L.Z_UPPER, plate)], "doors": doors}


def render_views(out_dir, level=0, res=(1600, 900), **kw):
    """The six working views (shell_build.render_views()), never committed."""
    return SB.render_views(BUILD, out_dir, level, res, **kw)


if __name__ == "__main__":
    BUILD.main(build_all, facts)
