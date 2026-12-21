# SPDX-License-Identifier: GPL-3.0-or-later

"""Deterministic rebuild of elektroniikkatehdas_panel_hall, all four LOD tiers.

Headless, which builds, exports, and renders preview.png and variants.png:

    blender --background source.blend --python build.py

Regenerate the textures first (python3 facade_atlas.py export): the UVs index
into the atlas, and the renders read it.

A Finnish electronics plant (*elektroniikkatehdas*) of the 2010s-20s: a
production hall of smooth level sandwich panels, 30 x 18 m and 7.5 m high,
five bays by three; a two-storey office in dark profiled sheet, 12 x 9 m,
standing 3 m out of the hall's front at its left end, its right front corner
glazed at the ground round the entrance under an accent-coloured canopy; a
plant storey, condensers, exhausts and fans on the hall's flat roof; one
truck dock in a house of its own on the right-hand wall, nearer the rear,
with a steel stair to its side door, and a goods door at grade beside it.

Construction: closed solids unioned with Blender's exact boolean. The hall
is one L-shaped body, its walls split on the column lines so each bay
samples the atlas's bay, its deck sunk behind its own parapet; the office is
a box with the glazed corner cut out of it by a boolean difference; the
copings, the parapets, the dock house and the plant are solids set on or
against them. The wall ladder and its cage, and the dock stair's handrail,
are the shared lean kits, appended after the weld.

Every number the mesh and the atlas share is imported from facade_atlas.py.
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
import facade_atlas as L  # noqa: E402  (layout constants shared with the atlas)
importlib.reload(L)       # an interactive session must not keep a stale layout

ASSET = L.ASSET
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "scripts"))
import asset_build  # noqa: E402
import door_floor as DF  # noqa: E402
import handrails as HR  # noqa: E402
import model_facts  # noqa: E402
import roof_safety as RS  # noqa: E402
import shell_build as SB  # noqa: E402
from asset_build import difference, to_object, union  # noqa: E402
from shell_build import Frame  # noqa: E402

asset_build.check_toolchain()
BUILD = asset_build.Asset(ASSET, HERE, L.VARIANTS, L.DEFAULT_VARIANT,
                          tint=L.LIT_FACTOR)
Builder = functools.partial(SB.Builder, L.ATLAS)

PPM = L.PPM
EPS = 1e-6
HX, YO, YH, YB, YR, OX1, BAY = L.HX, L.YO, L.YH, L.YB, L.YR, L.OX1, L.BAY
SUNK = 0.05             # what stands on a deck runs this far into it
GAP = 0.002             # or, on LOD3, stands this far clear of it


# ----------------------------------------------------------------- tiers
def cut(level):
    """Openings are recessed to LOD2 and painted flat on LOD3; the glazed
    corner, a building corner taken away, stays cut on every tier."""
    return level < 3


def band_cut(level):
    """The hall's strip windows are painted in their bay, so from LOD2 they
    need no geometry: the bay carries their frame, sill and shade."""
    return level < 2


def fan_sides(level):
    return (10, 8, 6, 0)[level]


def small_kept(level):
    """The dock's bumpers and lip, the condensers' skids, the stair's posts:
    10-20 cm parts, under 2 px at LOD2's switch."""
    return level < 2


def far(level):
    """LOD3's simpler solids: the plant stands 2 mm clear of the deck as
    separate closed boxes, appended after the weld, so it cuts nothing; the
    dock's shelter is one box with the door on its face, the stair a plain
    sloping plate, the dark side door over it left to the dark sheet, and
    each side's louvres one face."""
    return level == 3


def patch(name):
    return SB.uv_patch(L.PATCHES[name])


# =============================================================== openings
class Opening:
    """One opening: its rectangle (s0, s1, z0, z1) on the wall, its reveal
    *depth* (0: always flush, art painted on the wall), and its closing
    face's *cells*, (s0, s1, z0, z1, uv) tiling it in a column or a row.
    *band*: already painted in the wall, so a flat tier leaves it out.
    *floor*: the door_floor.Floor under a door at grade."""

    def __init__(self, kind, s0, s1, z0, z1, depth, cells, reveal="reveal", sill="sill",
                 band=False, floor=None):
        self.kind, self.s0, self.s1, self.z0, self.z1 = kind, s0, s1, z0, z1
        self.depth, self.cells, self.band, self.floor = depth, cells, band, floor
        self.reveal, self.sill = reveal, sill
        self.scuts = sorted({round(v, 6) for q in cells for v in q[:2]})
        self.zcuts = sorted({round(v, 6) for q in cells for v in q[2:4]})

    @property
    def rect(self):
        return (self.s0, self.s1, self.z0, self.z1)


def region(rect, s0, z0, ppm=PPM):
    """A region laid on a wall with its lower-left corner at (s0, z0), as
    uv(fr) -> uv(co)."""
    x, y, _w, _h = rect
    return lambda fr: (lambda co: (x + (fr.s_of(co) - s0) * ppm, y + (co.z - z0) * ppm))


def ribbon(s0, lights, sill, level):
    """A ribbon of *lights* office lights, a face for every four; on LOD3
    six lights or fewer are one face, the region's four stretched over it."""
    if far(level) and lights <= 6:
        r, k = (s0, s0 + lights * L.O_LIGHT, sill, sill + L.O_WIN_H), min(1.0, 4.0 / lights)
        x, y, _w, _h = L.RIB
        return Opening("ribbon", *r, 0.0, [r + (lambda fr: (lambda co: (
            x + (fr.s_of(co) - s0) * PPM * k, y + (co.z - sill) * PPM)),)])
    cells, k = [], 0
    while k < lights:
        n = min(4, lights - k)
        a = s0 + k * L.O_LIGHT
        cells.append((a, a + n * L.O_LIGHT, sill, sill + L.O_WIN_H, region(L.RIB, a, sill)))
        k += n
    return Opening("ribbon", s0, s0 + lights * L.O_LIGHT, sill, sill + L.O_WIN_H, 0.12,
                   cells, reveal="oreveal")


def far_door(s0, w, z0, h):
    """The whole sectional door, painted small, over a w x h face."""
    x, y, rw, rh = L.FAR_DOOR
    return lambda fr: (lambda co: (x + (fr.s_of(co) - s0) / w * rw, y + (co.z - z0) / h * rh))


def sectional(kind, s, z0, w, h, n, win, rect, depth, level, floor=None):
    """A sectional door of *n* sections, the *win*-th windowed; on LOD3 one
    face, the whole door painted small."""
    x, y, _w, rh = rect
    s0, sec = s - w / 2.0, h / n
    if far(level):
        cells = [(s0, s0 + w, z0, z0 + h, far_door(s0, w, z0, h))]
    else:
        cells = []
        for z_a, z_b, windowed in ((0, win, False), (win, win + 1, True), (win + 1, n, False)):
            for j in range(z_a, z_b):
                zz = z0 + j * sec
                cells.append((s0, s0 + w, zz, zz + sec, region(
                    (x, y + (rh / 2.0 if windowed else 0.0), w, sec), s0, zz)))
    return Opening(kind, s0, s0 + w, z0, z0 + h, depth, cells, reveal="door_reveal",
                   sill="galv", floor=floor)


def steel_door(s, z0, floor=None):
    s0 = s - L.SD_W / 2.0
    return Opening("steel door", s0, s0 + L.SD_W, z0, z0 + L.SD_H, L.SD_D,
                   [(s0, s0 + L.SD_W, z0, z0 + L.SD_H, region(L.SERVICE, s0, z0))],
                   reveal="door_reveal", sill="galv", floor=floor)


# ================================================================== walls
class Wall:
    """A straight run of wall from plan point p0 to p1, walked anticlockwise
    seen from above: its zones (z0, z1, uv(fr)) from the ground up and its
    openings, none crossing a zone line. *notch* cuts rectangles out of its
    ends: an opening's art shared with the next wall along."""

    def __init__(self, name, p0, p1, zones, items=()):
        self.name, self.fr, self.zones, self.items = name, Frame(p0, p1), zones, list(items)


def shown(wall, level):
    return [o for o in wall.items if not (o.band and not band_cut(level))]


def recessed(o, level):
    return o.depth > 0 and cut(level)


def build_wall(B, wall, level):
    fr = wall.fr
    ops = shown(wall, level)
    for z0, z1, mk in wall.zones:
        here = [o for o in ops if o.z0 >= z0 - EPS and o.z1 <= z1 + EPS]
        foot, left, right, holes = [], [], [], []
        for o in sorted(here, key=lambda o: o.s0):
            deep = recessed(o, level)
            zs = [o.z0, o.z1] if deep else o.zcuts
            ss = [o.s0, o.s1] if deep else o.scuts
            if deep and o.floor is not None:
                zs = [o.z0, o.z0 + DF.T, o.z1]
            if o.z0 <= z0 + EPS:                        # stands on the zone's foot
                foot += ([(o.s0, z) for z in zs] + [(s, o.z1) for s in ss[1:-1]]
                         + [(o.s1, z) for z in reversed(zs)])
            elif o.s0 <= EPS:                           # runs off the wall's start
                left += ([(0.0, z1)] + [(0.0, o.z1)] + [(s, o.z1) for s in ss[1:]]
                         + [(s, o.z0) for s in reversed(ss)])
            elif o.s1 >= fr.L - EPS:                    # or off its end
                right += [(fr.L, o.z0)] + [(s, o.z0) for s in reversed(ss[:-1])] + \
                         [(s, o.z1) for s in ss]
            else:
                holes.append([(s, o.z0) for s in ss] + [(o.s1, z) for z in zs[1:-1]]
                             + [(s, o.z1) for s in reversed(ss)]
                             + [(o.s0, z) for z in reversed(zs[1:-1])])
        outline = SB.dedupe([(0.0, z0)] + foot + [(fr.L, z0)] + right + [(fr.L, z1)]
                            + (left or [(0.0, z1)]))
        SB.fill_region(B, fr, outline, holes, mk(fr))
    for o in ops:
        close(B, fr, o, level)
    return ops


def close(B, fr, o, level):
    """An opening's closing face and reveals, on its floor slab at grade."""
    deep = recessed(o, level)
    d = o.depth if deep else 0.0
    zf = o.z0 + (DF.T if deep and o.floor is not None else 0.0)
    for a, b, za, zb, uv in o.cells:
        za = max(za, zf)
        B.face([fr.P(a, za, -d), fr.P(b, za, -d), fr.P(b, zb, -d), fr.P(a, zb, -d)], uv(fr))
    if not deep:
        return
    inner = [(s, -d) for s in reversed(o.scuts)]
    if o.floor is not None:
        fn = DF.uv(fr, o.floor, o.s0, o.z0)
        B.face([fr.P(o.s0, o.z0), fr.P(o.s1, o.z0), fr.P(o.s1, zf), fr.P(o.s0, zf)], fn)
    else:
        fn = patch(o.sill)
    SB.fill_planar(B, [[(o.s0, 0.0), (o.s1, 0.0)] + inner], lambda s, w: fr.P(s, zf, w), fn)
    SB.fill_planar(B, [[(o.s0, 0.0), (o.s1, 0.0)] + inner], lambda s, w: fr.P(s, o.z1, w),
                   patch(o.reveal))
    back = [(z, -d) for z in reversed([zf] + [z for z in o.zcuts if z > zf + EPS])]
    for s in (o.s0, o.s1):
        SB.fill_planar(B, [[(zf, 0.0), (o.z1, 0.0)] + back],
                       lambda z, w, s=s: fr.P(s, z, w), patch(o.reveal))


def ground(walls, level):
    """The plan outline on the ground, a corner where each door at grade
    meets it."""
    pts = []
    for w in walls:
        pts.append(w.fr.P(0.0, 0.0)[:2])
        for o in sorted((o for o in shown(w, level) if o.z0 < EPS), key=lambda o: o.s0):
            if recessed(o, level) and o.floor is None:
                raise ValueError("%s: a door at grade without a floor slab" % w.name)
            pts += [w.fr.P(o.s0, 0.0)[:2], w.fr.P(o.s1, 0.0)[:2]]
    return pts


def uv_plan(co):
    return L.plan_px(co.x, co.y)


def body(walls, level, top):
    """The walls closed by a ground face and a flat top at *top*."""
    B = Builder()
    for w in walls:
        build_wall(B, w, level)
    SB.fill_planar(B, [ground(walls, level)], lambda x, y: (x, y, 0.0), patch("blank"))
    SB.fill_planar(B, [[w.fr.P(0.0, 0.0)[:2] for w in walls]], lambda x, y: (x, y, top), uv_plan)
    return B


# =============================================================== the hall
def uv_bay(rect):
    return region(rect, 0.0, 0.0)


def bays(name, p0, p1, n, kinds, extra=None):
    """*n* bays of the hall's wall from p0 to p1, 'A' blank or 'B' with the
    strip window; extra: bay index -> its further openings."""
    out = []
    for k in range(n):
        a = tuple(p + (q - p) * k / n for p, q in zip(p0, p1))
        b = tuple(p + (q - p) * (k + 1) / n for p, q in zip(p0, p1))
        rect = L.BAY_B if kinds[k] == "B" else L.BAY_A
        items = []
        if kinds[k] == "B":
            r = (L.HWIN_S0, L.HWIN_S1, L.HWIN_Z0, L.HWIN_Z1)
            items.append(Opening("strip window", *r, L.HWIN_D, [r + (uv_bay(rect),)], band=True))
        items += (extra or {}).get(k, [])
        out.append(Wall("%s bay %d" % (name, k + 1), a, b, [(0.0, L.Z_DECK, uv_bay(rect))], items))
    return out


def sign_part(bay):
    """The sign's background on the hall's front bay *bay*, over the joint of
    bays 1 and 2 (counted from 0): one art, a face each side of the joint."""
    s0 = L.SIGN_X0 - OX1 - bay * BAY
    a, b = max(0.0, s0), min(BAY, s0 + L.SIGN_W)
    r = (a, b, L.SIGN_Z0, L.SIGN_Z0 + L.SIGN_H)
    return Opening("sign", *r, 0.0, [r + (region(L.SIGN, s0, L.SIGN_Z0),)])


GOODS_S = L.GD_Y - (YH + BAY)           # along the right-hand wall's second bay
EXIT_BAY = int((HX - L.EXIT_X) // BAY)  # the rear wall runs from +X to -X
EXIT_S = (HX - L.EXIT_X) - EXIT_BAY * BAY


def hall_walls(level):
    goods = sectional("goods door", GOODS_S, 0.0, L.GD_W, L.GD_H, L.GD_SECS, L.GD_WIN,
                      L.GOODS, L.GD_D, level, floor=L.FLOORS["goods"])
    return (bays("front", (OX1, YH), (HX, YH), 3, "BBA", {1: [sign_part(1)], 2: [sign_part(2)]})
            + bays("right", (HX, YH), (HX, YR), 3, "AAA", {1: [goods]})
            + bays("rear", (HX, YR), (-HX, YR), 5, "AAAAA",
                   {EXIT_BAY: [steel_door(EXIT_S, 0.0, L.FLOORS["service"])]})
            + bays("left", (-HX, YR), (-HX, YB), 2, "BB")
            + bays("over office", (-HX, YB), (OX1, YB), 1 if far(level) else 2, "AA")
            + bays("over office side", (OX1, YB), (OX1, YH), 1, "A"))


HALL = [(OX1, YH), (HX, YH), (HX, YR), (-HX, YR), (-HX, YB), (OX1, YB)]


def offset(ring, d):
    """The axis-aligned plan *ring* (anticlockwise) moved out by *d*."""
    out = []
    n = len(ring)
    for k in range(n):
        (ax, ay), (bx, by), (cx, cy) = ring[k - 1], ring[k], ring[(k + 1) % n]
        x, y = bx, by
        for (px, py), (qx, qy) in (((ax, ay), (bx, by)), ((bx, by), (cx, cy))):
            ln = math.hypot(qx - px, qy - py)
            x += (qy - py) / ln * d
            y -= (qx - px) / ln * d
        out.append((x, y))
    return out


def extrude(loops, z0, z1, side, top, bottom):
    """A closed solid over plan *loops* (an outline and its holes)."""
    B = Builder()
    for li, loop in enumerate(loops):
        for k, (p, q) in enumerate(SB.edges(loop)):
            B.face([p + (z0,), q + (z0,), q + (z1,), p + (z1,)], side(li, k, p, q))
    SB.fill_planar(B, loops, lambda x, y: (x, y, z1), top)
    SB.fill_planar(B, loops, lambda x, y: (x, y, z0), bottom)
    return B


def uv_band(y0, z0, p, q):
    """A band that tiles in U along edge p -> q, V from height *z0*."""
    fr = Frame(p, q)
    return lambda co: (fr.s_of(co) * PPM, y0 + (co.z - z0) * PPM)


def cope_side(z0, inside=lambda li, k: False):
    """The coping's folded face outside, the upstand's felt *inside*."""
    return lambda li, k, p, q: (patch("upstand") if inside(li, k)
                                else uv_band(L.COPE_Y0 + 2, z0, p, q))


def far_rim(foot, top, hole, zb, z0, z1, wall, inside=(), ends=()):
    """LOD3's parapet and coping in one solid from *zb* to *z1*: over *z0*
    its outer sides lean from the wall plane (*foot*) out to the coping's
    edge (*top*). wall(p, q) gives a side's faces below *z0*, as (from, to,
    uv); *inside* and *ends* name the foot's edges that are not outer."""
    B = Builder()
    lean = cope_side(z0)
    for k, ((a, b), (c, d)) in enumerate(zip(SB.edges(foot), SB.edges(top))):
        if k in inside or k in ends:
            up = [b + (z0,)] * (b != d) + [d + (z1,), c + (z1,)] + [a + (z0,)] * (a != c)
            B.face([a + (zb,), b + (zb,)] + up, patch("upstand" if k in inside else "blank"))
            continue
        parts = wall(a, b)
        for p, q, uv in parts:
            B.face([p + (zb,), q + (zb,), q + (z0,), p + (z0,)], uv)
        B.face([p + (z0,) for p, _q, _uv in parts] + [b + (z0,), d + (z1,), c + (z1,)],
               lean(0, k, c, d))
    for p, q in SB.edges(hole):
        B.face([p + (zb,), q + (zb,), q + (z1,), p + (z1,)], patch("upstand"))
    base = SB.dedupe([p for a, b in SB.edges(foot)
                      for p in [a] + [v[0] for v in (wall(a, b) or [])[1:]]])
    SB.fill_planar(B, [top] + ([hole] if hole else []), lambda x, y: (x, y, z1), patch("cope"))
    SB.fill_planar(B, [base] + ([hole] if hole else []), lambda x, y: (x, y, zb), patch("blank"))
    return B


def hall_rim(level):
    """The hall's parapet and its coping."""
    if not far(level):
        return [hall_parapet(level), hall_coping()]
    walls = hall_walls(level)

    def wall(a, b):
        run = Frame(a, b)
        out = []
        for w in walls:
            p, q = w.fr.P(0.0, 0.0)[:2], w.fr.P(w.fr.L, 0.0)[:2]
            if all(math.dist(a, v) + math.dist(v, b) < run.L + 1e-4 for v in (p, q)):
                out.append((p, q, w.zones[-1][2](w.fr)))
        return out
    return [far_rim(HALL, offset(HALL, L.COPE_OUT), list(reversed(offset(HALL, -L.PARAPET))),
                    L.Z_DECK - SUNK, L.Z_TOP - L.COPE_H, L.Z_TOP, wall)]


def hall_parapet(level):
    """The walls over the deck, bay by bay on the column lines like the walls
    below, and the parapet's inside."""
    walls = hall_walls(level)
    outer = [w.fr.P(0.0, 0.0)[:2] for w in walls]
    inner = list(reversed(offset(HALL, -L.PARAPET)))

    def side(li, k, p, q):
        # the wall's own bay again, so the two merge into one face
        return walls[k].zones[-1][2](Frame(p, q)) if li == 0 else patch("upstand")
    return extrude([outer, inner], L.Z_DECK - SUNK, L.Z_TOP - 0.06, side, patch("cope"),
                   patch("blank"))


def hall_coping():
    """The folded steel over the parapet, COPE_OUT proud of the panels."""
    z0 = L.Z_TOP - L.COPE_H
    return extrude([offset(HALL, L.COPE_OUT), list(reversed(offset(HALL, -L.PARAPET)))],
                   z0, L.Z_TOP, cope_side(z0, lambda li, k: li == 1), patch("cope"),
                   patch("cope"))


# ============================================================= the office
def office_sheet(fr, level):
    """The upper storey's sheet, up into the parapet."""
    k, z0 = 1.0, L.ZL
    if far(level):
        k, z0 = (L.OZ_TOP - L.ZL) / (L.OZ_TOP - L.Z_PLINTH), L.Z_PLINTH
    return lambda co: (fr.s_of(co) * PPM, L.OFF_Y0 + (co.z - z0) * PPM * k)


def sheet_zones(level):
    """Plinth, lower storey, upper storey: the sheet starts from its foot
    flashing on each. On LOD3 the sheet is one zone, the upper storey's rows
    stretched over both: its ribs are upright, so only the flashing goes."""
    top, base = L.OZ_DECK, L.Z_PLINTH
    if far(level):
        return [(0.0, base, lambda fr: (lambda co: (fr.s_of(co) * PPM, L.PLN_Y0 + co.z * PPM))),
                (base, top, lambda fr: office_sheet(fr, level))]
    return [(0.0, base, lambda fr: (lambda co: (fr.s_of(co) * PPM, L.PLN_Y0 + co.z * PPM))),
            (base, L.ZL, lambda fr: (lambda co: (fr.s_of(co) * PPM,
                                                 L.OFF_Y0 + (co.z - base) * PPM))),
            (L.ZL, top, lambda fr: office_sheet(fr, level))]


def office_walls(level):
    lo, hi = L.O_SILL, L.ZL + L.O_SILL
    z = sheet_zones(level)
    west = (YB - YO - 6 * L.O_LIGHT) / 2.0
    return [Wall("office front", (-HX, YO), (OX1, YO), z,
                 [ribbon(1.25, 4, lo, level), ribbon(1.25, 8, hi, level)]),
            Wall("office right", (OX1, YO), (OX1, YH), z, [ribbon(0.3125, 2, hi, level)]),
            Wall("office inside right", (OX1, YH), (OX1, YB), z),
            Wall("office back", (OX1, YB), (-HX, YB), z),
            Wall("office left", (-HX, YB), (-HX, YO), z,
                 [ribbon(west, 6, lo, level), ribbon(west, 6, hi, level)])]


def corner_cut():
    """The solid taken out of the office's right front corner: CUT_D deep on
    both faces, from its floor slab's top to CUT_H. Its inner faces become
    the door module, a glazing module on the front and one on the return,
    the jambs, the soffit, and the slab's top on the slab's own region."""
    e = 0.5                                     # past the walls, in the air
    xl, xc, xr = L.CUT_X0, OX1 - L.CUT_D, OX1 + e
    yf, yc, yb = YO - e, YO + L.CUT_D, L.CUT_Y1
    xm = L.CUT_X0 + L.ENT_W
    z0, z1 = DF.T, L.CUT_H
    B = Builder()
    front, side = Frame((xl, YO), (OX1, YO)), Frame((OX1, YO), (OX1, YH))

    def wall(p, q, fn):
        B.face([p + (z0,), q + (z0,), q + (z1,), p + (z1,)], fn)
    void = patch("oreveal")
    wall((xl, yf), (xr, yf), void)
    wall((xr, yf), (xr, yc), void)
    wall((xr, yc), (xr, yb), void)
    wall((xr, yb), (xc, yb), void)
    wall((xc, yb), (xc, yc), region(L.ENT_G, L.CUT_D, 0.0)(side))
    wall((xc, yc), (xm, yc), region(L.ENT_G, L.ENT_W, 0.0)(front))
    wall((xm, yc), (xl, yc), region(L.ENT_D, 0.0, 0.0)(front))
    wall((xl, yc), (xl, yf), void)
    f = L.FLOORS["entrance"]
    runs = [([(xl, yf), (xr, yf), (xr, yc), (xc, yc), (xm, yc), (xl, yc)], DF.uv(front, f, 0.0)),
            ([(xc, yc), (xr, yc), (xr, yb), (xc, yb)], DF.uv(side, f, 0.0))]
    for ring, fn in runs:
        SB.fill_planar(B, [ring], lambda x, y: (x, y, z0), fn)
        SB.fill_planar(B, [ring], lambda x, y: (x, y, z1), void)
    return B


def office_ring(d_out, d_in):
    """The office's three free walls as a U in plan, *d_out* proud of their
    faces and *d_in* deep, dying into the hall's walls. The right-hand leg
    runs on past the hall's corner, against its side: ending at the corner,
    the two solids would share an edge and nothing more."""
    yh = YH + L.PARAPET
    return [(-HX - d_out, YB), (-HX - d_out, YO - d_out), (OX1 + d_out, YO - d_out),
            (OX1 + d_out, yh), (OX1 - d_in, yh), (OX1 - d_in, YO + d_in),
            (-HX + d_in, YO + d_in), (-HX + d_in, YB)]


def office_rim(level):
    """The office's parapet and its coping."""
    z0 = L.OZ_TOP - L.COPE_H
    fr = {0: Frame((-HX, YB), (-HX, YO)), 1: Frame((-HX, YO), (OX1, YO)),
          2: Frame((OX1, YO), (OX1, YH))}

    def sheet(k):
        return office_sheet(fr[k], level)

    def side(li, k, p, q):
        return sheet(k) if k in fr else patch("upstand")
    ring = office_ring(0.0, L.PARAPET)
    if far(level):
        of = {ring[k]: k for k in fr}
        return [far_rim(ring, office_ring(L.COPE_OUT, L.PARAPET), [], L.OZ_DECK - SUNK, z0,
                        L.OZ_TOP, lambda a, b: [(a, b, sheet(of[a]))] if a in of else [],
                        inside=(4, 5, 6), ends=(3, 7))]
    return [extrude([ring], L.OZ_DECK - SUNK, L.OZ_TOP - 0.06, side, patch("cope"),
                    patch("blank")),
            extrude([office_ring(L.COPE_OUT, L.PARAPET)], z0, L.OZ_TOP,
                    cope_side(z0, lambda li, k: 4 <= k <= 6), patch("cope"), patch("cope"))]


def canopy():
    """The entrance's canopy: a deep accent-coloured slab from left of the
    door to the building's corner, and the blade it comes down on."""
    x0, x1, proj = L.CANOPY
    z0, z1 = L.CUT_H, L.CUT_H + L.CANOPY_T
    a, edge = patch("accent"), patch("accent_edge")
    slab = SB.box(Builder(), x0, x1, YO - proj, YO, z0, z1, [edge, a, a, a], patch("accent"),
                  patch("accent_soffit"))
    blade = SB.box(Builder(), x0, x0 + L.CANOPY_BLADE, YO - proj, YO, 0.0, z0 + 0.1,
                   [edge, a, a, a], a, patch("blank"))
    return [slab, blade]


# =============================================================== the dock
DOCK_S = (L.DY1 - L.DY0) / 2.0
STAIR_W = 1.3
STAIR_N, STAIR_GO, STAIR_LAND = 7, 0.27, 1.0        # risers, going, landing


def dock_house(level):
    base = L.Z_BASE
    zones = [(0.0, base, lambda fr: (lambda co: (L.DBASE[0] + fr.s_of(co) * L.BPPM,
                                                 L.DBASE[1] + co.z * L.BPPM))),
             (base, L.DZ_WALL, lambda fr: (lambda co: (fr.s_of(co) * PPM,
                                                       L.OFF_Y0 + (co.z - base) * PPM)))]
    door = sectional("dock door", DOCK_S, L.Z_DOCK, L.DD_W, L.DD_H, L.DD_SECS, L.DD_WIN,
                     L.DOCK, L.DD_D, level)
    if far(level):
        door = None                     # on the shelter's face (dock_fittings())
    walls = [Wall("dock side", (L.DX0, L.DY0), (L.DX1, L.DY0), zones,
                  [] if far(level) else [steel_door(L.SIDE_X - L.DX0, L.Z_DOCK)]),
             Wall("dock face", (L.DX1, L.DY0), (L.DX1, L.DY1), zones, [door] if door else []),
             Wall("dock back", (L.DX1, L.DY1), (L.DX0, L.DY1), zones),
             Wall("dock inside", (L.DX0, L.DY1), (L.DX0, L.DY0), zones)]
    return body(walls, level, L.DZ_WALL)


DOCK_ROOF = (L.DX0, L.DX1 + 1.0, L.DY0 - 0.05, L.DY1 + 0.05)
SHELTER = (0.45, 0.40, 0.17)            # out from the face, jamb pads' width, head's height


def dock_fittings(level):
    """The house's roof slab, which runs 1 m out over the dock with an
    accent fascia; the shelter's pads round the door; bumpers and the
    leveller's lip under it."""
    x0, x1, y0, y1 = DOCK_ROOF
    acc = patch("accent")
    out = [SB.box(Builder(), x0, x1, y0, y1, L.DZ_WALL, L.DZ_TOP, acc, uv_plan,
                  patch("oreveal"))]
    proj, jw, hh = SHELTER
    xf = L.DX1
    c = (L.DY0 + L.DY1) / 2.0
    w = L.DD_W / 2.0
    zt = L.Z_DOCK + L.DD_H
    rub, side = patch("rubber"), patch("accent")
    if far(level):
        B = Builder()
        zb = L.Z_DOCK - 0.1
        o = Opening("dock door", jw, jw + 2 * w, zb, zt, 0.0,
                    [(jw, jw + 2 * w, zb, zt, far_door(jw, 2 * w, zb, zt - zb))])
        ends = [(xf, c - w - jw), (xf + proj, c - w - jw), (xf + proj, c + w + jw),
                (xf, c + w + jw)]
        for k, (p, q) in enumerate(SB.edges(ends)):
            build_wall(B, Wall("shelter %d" % k, p, q, [(zb, L.DZ_WALL, lambda f, k=k: (
                rub if k == 1 else side if k < 3 else patch("blank")))], [o] if k == 1 else []),
                level)
        foot = [ends[0], ends[1], (xf + proj, c - w), (xf + proj, c + w), ends[2], ends[3]]
        SB.fill_planar(B, [foot], lambda a, b: (a, b, zb), rub)
        SB.fill_planar(B, [ends], lambda a, b: (a, b, L.DZ_WALL), rub)
        return out + [B]
    # a U on its feet round the door, extruded out from the face
    ring = [(c - w - jw, L.Z_DOCK - 0.1), (c - w, L.Z_DOCK - 0.1), (c - w, zt), (c + w, zt),
            (c + w, L.Z_DOCK - 0.1), (c + w + jw, L.Z_DOCK - 0.1), (c + w + jw, L.DZ_WALL),
            (c - w - jw, L.DZ_WALL)]
    B = Builder()
    for k, (p, q) in enumerate(SB.edges(ring)):
        B.face([(xf, p[0], p[1]), (xf, q[0], q[1]), (xf + proj, q[0], q[1]),
                (xf + proj, p[0], p[1])], side if k in (5, 7) else rub)
    SB.fill_planar(B, [ring], lambda y, z: (xf + proj, y, z), rub)
    SB.fill_planar(B, [ring], lambda y, z: (xf, y, z), patch("blank"))
    out.append(B)
    if small_kept(level):
        for dy in (-1, 1):
            yy = c + dy * (w - 0.18)
            out.append(SB.box(Builder(), xf, xf + 0.14, yy - 0.12, yy + 0.12, 0.62, 1.06,
                              rub, rub, rub))
        g = patch("galv")
        out.append(SB.box(Builder(), xf, xf + 0.16, c - 1.0, c + 1.0, L.Z_DOCK - 0.07,
                          L.Z_DOCK, g, g, g))
    return out


def stair_profile():
    """The stair in (out from the house, z): its landing at the door's sill,
    its treads, and the sloped underside it is a thin steel flight by."""
    r = L.Z_DOCK / STAIR_N
    pts = [(0.0, L.Z_DOCK), (STAIR_LAND, L.Z_DOCK)]
    d = STAIR_LAND
    for k in range(1, STAIR_N):
        pts += [(d, L.Z_DOCK - k * r), (d + STAIR_GO, L.Z_DOCK - k * r)]
        d += STAIR_GO
    return pts + [(d, 0.0)], d


def stair(level):
    top, run = stair_profile()
    if far(level):
        top = top[:2] + [(run, 0.0)]
    x0, x1 = L.SIDE_X - STAIR_W / 2.0, L.SIDE_X + STAIR_W / 2.0
    prof = top + [(run - 0.25, 0.0), (STAIR_LAND - 0.12, L.Z_DOCK - 0.22), (0.0, L.Z_DOCK - 0.22)]
    if far(level):
        prof = top + [(0.0, L.Z_BASE)]         # off the wall at its zone line
    g = patch("galv")
    under = patch("condfoot")
    B = Builder()
    for (da, za), (db, zb) in SB.edges(prof):
        riser = abs(da - db) < EPS and da > EPS
        B.face([(x0, L.DY0 - da, za), (x1, L.DY0 - da, za), (x1, L.DY0 - db, zb),
                (x0, L.DY0 - db, zb)], under if riser else g)
    for x in (x0, x1):
        SB.fill_planar(B, [prof], lambda d, z, x=x: (x, L.DY0 - d, z), g)
    out = [B]
    if small_kept(level):
        for x in (x0 + 0.05, x1 - 0.05):
            y = L.DY0 - STAIR_LAND + 0.18
            out.append(SB.box(Builder(), x - 0.04, x + 0.04, y - 0.04, y + 0.04, 0.0,
                              L.Z_DOCK - 0.2, g, g, g))
    return out


# =============================================================== the roof
def plant_storey(level):
    x0, x1, y0, y1 = L.PLANT
    zb = L.Z_DECK + (GAP if far(level) else -SUNK)
    zt = L.PZ_TOP if far(level) else L.PZ_WALL

    def louvres(length, n):
        gap = (length - n * L.LV_W) / (n + 1)
        out = []
        for k in range(n):
            s = gap + k * (L.LV_W + gap)
            r = (s, s + L.LV_W, L.LV_Z, L.LV_Z + L.LV_H)
            out.append(Opening("louvre", *r, 0.0, [r + (region(L.LOUVRE, s, L.LV_Z, L.LPPM),)]))
        return out
    zones = [(zb, zt, lambda fr: (lambda co: (fr.s_of(co) * PPM,
                                                     L.OFF_Y0 + (co.z - L.Z_DECK) * PPM)))]
    if far(level):
        # the louvres run the whole of each side, between two strips of sheet
        x, y, w, _h = L.LOUVRE
        z1, z2 = L.LV_Z, L.LV_Z + L.LV_H
        zones = [(zb, z1, zones[0][2]), (z1, z2, lambda fr: (lambda co: (
            x + fr.s_of(co) / fr.L * w, y + (co.z - z1) * L.LPPM))), (z2, zt, zones[0][2])]
    ring = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    B = Builder()
    for k, (p, q) in enumerate(SB.edges(ring)):
        build_wall(B, Wall("plant %d" % k, p, q, zones,
                           [] if far(level) else louvres(math.dist(p, q), (3, 1, 2, 1)[k])),
                   level)
    SB.fill_planar(B, [ring], lambda x, y: (x, y, zb), patch("blank"))
    SB.fill_planar(B, [ring], lambda x, y: (x, y, zt), uv_plan)
    if far(level):
        return [B]
    cap = extrude([offset(ring, L.COPE_OUT)], L.PZ_WALL, L.PZ_TOP, cope_side(L.PZ_WALL),
                  uv_plan, patch("cope"))
    return [B, cap]


def uv_side(rect, z0, ppm):
    """The four sides of a box, each on *rect* from its own left edge."""
    x, y, _w, _h = rect

    def mk(p, q):
        fr = Frame(p, q)
        return lambda co: (x + fr.s_of(co) * ppm, y + (co.z - z0) * ppm)
    return mk


def uv_top(rect, cx, cy, ppm):
    x, y, w, h = rect
    return lambda co: (x + w / 2.0 + (co.x - cx) * ppm, y + h / 2.0 + (co.y - cy) * ppm)


def condenser(cx, cy, level):
    """A condenser on its frame: up close a box on two skids with daylight
    under it, further out one box to the deck, the frame painted dark."""
    x0, x1 = cx - L.CD_L / 2.0, cx + L.CD_L / 2.0
    y0, y1 = cy - L.CD_W / 2.0, cy + L.CD_W / 2.0
    open_ = small_kept(level)
    z0 = L.Z_DECK + (L.CD_Z0 if open_ else -SUNK)
    long_, end = (uv_side(r, L.Z_DECK, L.SPPM) for r in (L.COND_S, L.COND_E))
    ring = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    sides = [(long_ if k % 2 == 0 else end)(p, q) for k, (p, q) in enumerate(SB.edges(ring))]
    out = [SB.prism(Builder(), ring, z0, L.Z_DECK + L.CD_Z1, sides,
                    uv_top(L.COND_T, cx, cy, L.SPPM), patch("condfoot"))]
    if open_:
        f = patch("condfoot")
        for xx in (x0 + 0.3, x1 - 0.3):
            out.append(SB.box(Builder(), xx - 0.06, xx + 0.06, y0 + 0.06, y1 - 0.06,
                              L.Z_DECK - SUNK, L.Z_DECK + L.CD_Z0 + 0.02, f, f, f))
    return out


def condenser_row(y):
    """A row of condensers as one box, the gaps between them painted."""
    xs = [cx for cx, cy in L.CONDS if cy == y]
    x0, x1 = min(xs) - L.CD_L / 2.0, max(xs) + L.CD_L / 2.0
    y0, y1 = y - L.CD_W / 2.0, y + L.CD_W / 2.0
    ring = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    row, end = uv_side(L.COND_RS, L.Z_DECK, L.RPPM), uv_side(L.COND_E, L.Z_DECK, L.SPPM)
    return SB.prism(Builder(), ring, L.Z_DECK + GAP, L.Z_DECK + L.CD_Z1,
                    [(row if k % 2 == 0 else end)(p, q) for k, (p, q) in enumerate(SB.edges(ring))],
                    uv_top(L.COND_RT, (x0 + x1) / 2.0, y, L.RPPM), patch("condfoot"))


def cowl(cx, cy, level):
    """A square exhaust: its shaft, and the wider louvred cowl over it; on
    LOD3 the cowl's box alone, down to the deck."""
    side = uv_side(L.COWL_S, L.Z_DECK, L.SPPM)
    z = L.Z_DECK

    def cube(h, z0, z1, bottom):
        ring = [(cx - h, cy - h), (cx + h, cy - h), (cx + h, cy + h), (cx - h, cy + h)]
        return SB.prism(Builder(), ring, z0, z1, [side(p, q) for p, q in SB.edges(ring)],
                        uv_top(L.COWL_T, cx, cy, L.SPPM), patch(bottom))
    if level == 3:
        return [cube(L.CW_C, z + GAP, z + L.CW_H1, "blank")]
    return [cube(L.CW_B, z - SUNK, z + L.CW_H, "blank"),
            cube(L.CW_C, z + L.CW_H0, z + L.CW_H1, "condfoot")]


def fan(cx, cy, n):
    """A round roof fan: its drum and the wider cap over it."""
    x, y, w, _h = L.FAN_S
    z0, z1 = L.Z_DECK - SUNK, L.Z_DECK + L.FAN_H
    drum = SB.circle(cx, cy, L.FAN_R, n)
    cap = SB.circle(cx, cy, L.FAN_CAP_R, n)

    def around(k, p, q):
        fr = Frame(p, q)
        return lambda co: (x + (k + fr.s_of(co) / fr.L) * w / n, y + (co.z - L.Z_DECK) * L.SPPM)
    top = uv_top(L.FAN_T, cx, cy, 30.0)
    return [SB.prism(Builder(), drum, z0, z1,
                     [around(k, p, q) for k, (p, q) in enumerate(SB.edges(drum))],
                     patch("duct"), patch("blank")),
            SB.prism(Builder(), cap, z1 - 0.04, z1 + L.FAN_CAP_H, patch("cond"), top,
                     patch("condfoot"))]


def duct():
    """The insulated duct from the plant storey to the two exhausts."""
    x0, x1, y0, y1 = L.DUCT
    z0, z1 = L.DUCT_Z
    g = patch("duct")
    return SB.box(Builder(), x0, x1 + 0.1, y0, y1, z0, z1, g, patch("cond"), patch("condfoot"))


# ----------------------------------------------------------------- the kit
# The wall ladder and its cage at the back, on the column line two bays from
# the left; the stair's handrail on the right going up, the yard's side.
EAVE = RS.Eave((HX, YR), (-HX, YR), L.Z_TOP - L.COPE_H, L.COPE_OUT, L.Z_TOP, 0.0)
LADDER_S = 3.5 * BAY
WALL_LADDER = RS.WallLadder(EAVE, LADDER_S, lean=True)
CAGE = RS.Cage(WALL_LADDER)
PAINT = RS.Paint(L.ATLAS, strip=L.PIPE_STRIP)


def _flight():
    top, _run = stair_profile()
    return HR.Flight(L.SIDE_X - STAIR_W / 2.0, L.SIDE_X + STAIR_W / 2.0, L.DY0, -1.0,
                     [(0.0, 0.0)] + top, lean=True)


FLIGHT = _flight()


def kit(level):
    """roof_safety's tiers with extents: the bare rails and the cage's back
    strap, which set the plan's rear extent, stay on LOD3."""
    return (RS.solids([WALL_LADDER, CAGE], level, PAINT, extents=True)
            + HR.solids([FLIGHT], level, PAINT))


# =============================================================== assembly
def build_lod(level):
    office = difference(to_object(body(office_walls(level), level, L.OZ_DECK), "tmp_office"),
                        [to_object(corner_cut(), "tmp_cut")], snap=asset_build.SNAP)
    solids = hall_rim(level) + office_rim(level) + [dock_house(level)] + canopy()
    solids += dock_fittings(level) + stair(level)
    plant = plant_storey(level)
    if far(level):
        plant += [condenser_row(y) for y in sorted({y for _x, y in L.CONDS})]
    else:
        for x, y in L.CONDS:
            plant += condenser(x, y, level)
    for x, y in L.COWLS:
        plant += cowl(x, y, level)
    if not far(level):
        solids, plant = solids + plant, []
    if level < 3:
        solids.append(duct())
        for x, y in L.FANS:
            solids += fan(x, y, fan_sides(level))
    parts = [office] + [to_object(B, "tmp_%d" % i) for i, B in enumerate(solids)]
    base = to_object(body(hall_walls(level), level, L.Z_DECK), "tmp_hall")
    obj = union(base, parts, snap=asset_build.SNAP)
    obj.name = "{}_LOD{}".format(ASSET, level)
    obj.data.name = obj.name + "_mesh"

    bm = bmesh.new()
    bm.from_mesh(obj.data)
    bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=1e-4)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    # recover the coplanar cuts of the boolean; UV seams and every edge stay
    bmesh.ops.dissolve_limit(bm, angle_limit=0.001, verts=bm.verts[:], edges=bm.edges[:],
                             delimit={'UV', 'MATERIAL'})
    bm.to_mesh(obj.data)
    bm.free()
    for B in plant:
        bmesh.ops.recalc_face_normals(B.bm, faces=B.bm.faces[:])
    RS.append(obj, kit(level) + [(B, "plant") for B in plant], check=True)
    return obj


# ================================================================= checks
def check_layout():
    """Numbers that have to agree before any geometry is worth looking at."""
    bad = []
    walls = hall_walls(0) + office_walls(0)
    for w in walls:
        rects = [(o.kind,) + o.rect for o in w.items]
        for i, a in enumerate(rects):
            if a[0] != "sign" and (a[1] < 0.3 or a[2] > w.fr.L - 0.3):
                bad.append("%s: the %s is within 0.3 m of its end" % (w.name, a[0]))
            for b in rects[i + 1:]:
                if SB.overlap(a[1:], b[1:], 0.3):
                    bad.append("%s: the %s and the %s are within 0.3 m" % (w.name, a[0], b[0]))
        for o in w.items:
            if not any(o.z0 >= z0 - EPS and o.z1 <= z1 + EPS for z0, z1, _ in w.zones):
                bad.append("%s: the %s crosses a zone line" % (w.name, o.kind))
            if o.floor is not None:
                bad += DF.problems(o.floor, "%s's %s" % (w.name, o.kind), o.rect, o.depth)
    if not 3.0 <= L.ZL <= 3.3 + 0.02:
        bad.append("the office's storey is outside 3.0-3.3 m")
    if not 2.0 <= L.LEAF_H <= 2.4 or not 2.0 <= L.SD_H - L.SD_FRAME <= 2.4:
        bad.append("a leaf is outside 2.0-2.4 m")
    if L.CUT_H - L.LEAF_H < 0.3:
        bad.append("the entrance has no transom over its leaves")
    if L.CANOPY[0] + L.CANOPY_BLADE > L.CUT_X0:
        bad.append("the canopy's blade stands in front of the entrance")
    if L.CANOPY[0] < -HX + 1.25 + 4 * L.O_LIGHT + 0.3:
        bad.append("the canopy crowds the ground-floor ribbon")
    if L.CUT_H + L.CANOPY_T > L.ZL + L.O_SILL - 0.3:
        bad.append("the canopy crowds the upper ribbon")
    # the roof: every piece clear of the parapets, the others and the outlets
    pieces = [(x, y, L.CD_L / 2, L.CD_W / 2, "condenser") for x, y in L.CONDS]
    pieces += [(x, y, L.CW_C, L.CW_C, "exhaust") for x, y in L.COWLS]
    pieces += [(x, y, L.FAN_CAP_R, L.FAN_CAP_R, "fan") for x, y in L.FANS]
    x0, x1, y0, y1 = L.PLANT
    pieces.append(((x0 + x1) / 2, (y0 + y1) / 2, (x1 - x0) / 2, (y1 - y0) / 2, "plant storey"))
    for i, (x, y, rx, ry, what) in enumerate(pieces):
        lo = YB if x - rx < OX1 else YH
        if x - rx < -HX + 0.9 or x + rx > HX - 0.9 or y - ry < lo + 0.9 or y + ry > YR - 0.9:
            bad.append("the %s at (%.1f, %.1f) crowds the parapet" % (what, x, y))
        for qx, qy, qrx, qry, other in pieces[i + 1:]:
            if abs(x - qx) < rx + qrx + 0.5 and abs(y - qy) < ry + qry + 0.5:
                bad.append("the %s at (%.1f, %.1f) crowds the %s" % (what, x, y, other))
        for ox, oy in L.OUTLETS:
            if abs(x - ox) < rx + 0.3 and abs(y - oy) < ry + 0.3:
                bad.append("the %s at (%.1f, %.1f) stands on an outlet" % (what, x, y))
    # the yard side: the stair's foot clear of the goods door
    foot = L.DY0 - stair_profile()[1]
    if foot - (L.GD_Y + L.GD_W / 2.0) < 0.8:
        bad.append("the dock stair's foot is within 0.8 m of the goods door")
    exit_s = HX - L.EXIT_X
    avoid = [("exit door", exit_s - L.SD_W / 2.0, exit_s + L.SD_W / 2.0)]
    bad += RS.problems(WALL_LADDER, "the wall ladder", avoid)
    bad += RS.problems(CAGE, "the ladder's cage", avoid)
    bad += HR.problems(FLIGHT, "the dock stair's handrail", door_w=L.SD_W - 2 * L.SD_FRAME)
    # the plot's limit, canopy, stair and cage included
    depth = (YR + CAGE.o + RS.CAGE_R + 0.05) - (YO - L.CANOPY[2])
    width = DOCK_ROOF[1] + HX + L.COPE_OUT
    if width > 34.0 or depth > 23.0:
        bad.append("the plan is %.2f x %.2f m, over 34 x 23" % (width, depth))
    return bad


def build_all():
    """Build every tier; the tier bookkeeping is asset_build's."""
    return BUILD.build_all(check_layout, build_lod)


# ================================================================== facts
def facts():
    """The geometry facts sidecar's per-asset half (scripts/model_facts.py),
    in the build frame. The footprint is the outer wall faces: the hall, the
    office 3 m in front of it and the dock house beside it; the canopy, the
    dock's roof and shelter, the stair and the caged ladder stand outside
    it. Two storeys: the ground, the dock house's 1.2 m platform included in
    its area as part of it, and the office's upper floor. The plant storey
    is machinery, not an occupied floor. The dock's two doors open onto the
    platform, 1.2 m up, which is no storey of its own, so they state none."""
    front = ((-HX, YO), (OX1, YO))
    right = ((HX, YH), (HX, YR))
    rear = ((HX, YR), (-HX, YR))
    d_side = ((L.DX0, L.DY0), (L.DX1, L.DY0))
    d_face = ((L.DX1, L.DY0), (L.DX1, L.DY1))
    leaf = (L.SD_W - 2 * L.SD_FRAME, L.SD_H - L.SD_FRAME)
    door = model_facts.wall_door
    house = (L.DX1 - L.DX0) * (L.DY1 - L.DY0)
    return {
        "hero": False,
        "dwellings": 0,
        "footprint": [(-HX, YO), (OX1, YO), (OX1, YH), (HX, YH), (HX, L.DY0), (L.DX1, L.DY0),
                      (L.DX1, L.DY1), (HX, L.DY1), (HX, YR), (-HX, YR)],
        "storeys": [(0.0, 2 * HX * (YR - YH) + (OX1 + HX) * (YH - YO) + house),
                    (L.ZL, (OX1 + HX) * (YB - YO))],
        "doors": [
            door("entrance", "entrance", *front, L.CUT_X0 + L.ENT_W / 2.0 + HX, 0.0,
                 2 * L.LEAF_PX / PPM, L.LEAF_H, main=True),
            door("goods", "vehicle", *right, L.GD_Y - YH, 0.0, L.GD_W, L.GD_H),
            door("dock", "vehicle", *d_face, DOCK_S, L.Z_DOCK, L.DD_W, L.DD_H, storey=None),
            door("dock_side", "service", *d_side, L.SIDE_X - L.DX0, L.Z_DOCK, *leaf, storey=None),
            door("exit", "service", *rear, HX - L.EXIT_X, 0.0, *leaf),
        ],
    }


# =============================================================== previews
def render_views(out_dir, level=0, res=(1400, 1000)):
    """The six working views, an aerial off the rear corner and eye views at
    the entrance, the dock and from the street. Not committed."""
    return SB.render_views(BUILD, out_dir, level, res, distance=60.0, views=(
        SB.AERIAL, SB.AERIAL_REAR,
        SB.look("eye_entrance", (3.5, -23.0, 1.7), (-6.0, YO, 2.6)),
        SB.look("eye_dock", (30.0, -5.0, 1.7), (HX, 5.0, 2.8)),
        SB.look("street", (22.0, -42.0, 6.0), (0.0, 0.0, 3.5))),
        figures=[(-6.5, YO - 1.8), (HX + 1.0, 1.0), (19.5, 5.2)])


if __name__ == "__main__":
    BUILD.main(build_all, facts)
