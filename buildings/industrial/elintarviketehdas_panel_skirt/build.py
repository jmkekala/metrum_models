# SPDX-License-Identifier: GPL-3.0-or-later

"""Deterministic rebuild of elintarviketehdas_panel_skirt, all four LOD tiers.

Headless, which builds, exports, and renders preview.png and variants.png:

    blender --background source.blend --python build.py

Regenerate the textures first (python3 facade_atlas.py export): the UVs index
into the atlas, and the renders read it.

A Finnish bakery factory (*leipomo*, a food plant) of the 1990s-2010s: a tall
light core of level sandwich panels, 32 x 24 m and 10.5 m high with one dark
band; round its front and right-hand side a low skirt 6 m deep in dark
upright sheet on a 1.2 m concrete base, its roof leaning against the core
and turning the corner on a hip; the staff entrance on the core's own wall at
the front left, behind a forecourt, under a canopy in the corner the skirt
makes; three truck docks in houses of their own on the right; two flour
silos behind them; a flat roof with air handlers, vents and dry coolers.

Construction: closed solids unioned with Blender's exact boolean. The core
is one solid with its parapet, coping and sunk deck; its walls are split
every second column line, so each face samples the atlas's bay or its pair
of bays. The skirt's walls, its roof, the dock houses, the canopy, the
stairs and the silos are solids set against it. The roof plant stands 2 mm
clear of the deck as separate closed solids and, like the lean ladders,
cages and handrails, is appended after the weld.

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
import downpipes as DP  # noqa: E402
import handrails as HR  # noqa: E402
import model_facts  # noqa: E402
import roof_safety as RS  # noqa: E402
import shell_build as SB  # noqa: E402
from asset_build import to_object, union  # noqa: E402
from shell_build import Frame  # noqa: E402

asset_build.check_toolchain()
BUILD = asset_build.Asset(ASSET, HERE, L.VARIANTS, L.DEFAULT_VARIANT, tint=L.LIT_FACTOR)
Builder = functools.partial(SB.Builder, L.ATLAS)

PPM = L.PPM
EPS = 1e-6
X0, X1, Y0, Y1, CX, CY, SX = L.X0, L.X1, L.Y0, L.Y1, L.CX, L.CY, L.SX
SUNK = 0.05             # what stands on something else runs this far into it
GAP = 0.002             # or, on the roof, stands this far clear of it


# ----------------------------------------------------------------- tiers
def cut(level):
    """Openings are recessed to LOD2 and painted flat on LOD3."""
    return level < 3


def small_kept(level):
    """The docks' bumpers and lips, the stairs' posts, the coolers' frames,
    the flashing over the skirt's roof: under 2 px at LOD2's switch."""
    return level < 2


def far(level):
    """LOD3's simpler solids: coping and wall in one lean, the docks'
    shelters boxes with the door on the face, the stairs sloping plates."""
    return level == 3


def silo_sides(level):
    return (16, 12, 8, 8)[level]


def patch(name):
    return SB.uv_patch(L.PATCHES[name])


# =============================================================== openings
class Opening:
    """One opening: its rectangle (s0, s1, z0, z1) on the wall, its reveal
    *depth* (0: always flush), and its closing face's *cells*, (s0, s1, z0,
    z1, uv) in a column or a row. *floor*: the door_floor.Floor under a door
    at grade."""

    def __init__(self, kind, s0, s1, z0, z1, depth, cells, reveal="reveal", sill="sill",
                 floor=None):
        self.kind, self.s0, self.s1, self.z0, self.z1 = kind, s0, s1, z0, z1
        self.depth, self.cells, self.floor = depth, cells, floor
        self.reveal, self.sill = reveal, sill
        self.scuts = sorted({round(v, 6) for q in cells for v in q[:2]})
        self.zcuts = sorted({round(v, 6) for q in cells for v in q[2:4]})

    @property
    def rect(self):
        return (self.s0, self.s1, self.z0, self.z1)


def region(rect, s0, z0, ppm=PPM):
    """A region laid on a wall with its lower-left corner at (s0, z0)."""
    return lambda fr: SB.uv_region(fr, rect, s0, z0, ppm)


def one(kind, s0, z0, w, h, rect, depth=0.0, ppm=PPM, **kw):
    """An opening closed by one face on one region."""
    r = (s0, s0 + w, z0, z0 + h)
    return Opening(kind, *r, depth, [r + (region(rect, s0, z0, ppm),)], **kw)


def dock_door(s):
    """The dock door: its plain sections, and the windowed one among them."""
    x, y, _w, rh = L.DOCK
    s0, sec, win = s - L.DD_W / 2.0, L.DD_H / L.DD_SECS, L.DD_WIN
    cells = []
    for j in range(L.DD_SECS):
        zz = L.Z_BASE + j * sec
        cells.append((s0, s0 + L.DD_W, zz, zz + sec, region(
            (x, y + (rh / 2.0 if j == win else 0.0), L.DD_W, sec), s0, zz)))
    return Opening("dock door", s0, s0 + L.DD_W, L.Z_BASE, L.Z_BASE + L.DD_H, L.DD_D, cells,
                   reveal="door_reveal", sill="galv")


def steel_door(s, z0, floor=None):
    return one("steel door", s - L.SD_W / 2.0, z0, L.SD_W, L.SD_H, L.SERVICE, L.SD_D,
               reveal="door_reveal", sill="galv", floor=floor)


# ================================================================== walls
class Wall:
    """A straight run of wall from plan point p0 to p1, walked anticlockwise
    seen from above: its zones (z0, z1, uv(fr)) from the ground up and its
    openings, none crossing a zone line."""

    def __init__(self, name, p0, p1, zones, items=()):
        self.name, self.fr, self.zones, self.items = name, Frame(p0, p1), zones, list(items)


def recessed(o, level):
    return o.depth > 0 and cut(level)


def build_wall(B, wall, level):
    fr = wall.fr
    for z0, z1, mk in wall.zones:
        here = [o for o in wall.items if o.z0 >= z0 - EPS and o.z1 <= z1 + EPS]
        foot, holes = [], []
        for o in sorted(here, key=lambda o: o.s0):
            deep = recessed(o, level)
            zs = [o.z0, o.z1] if deep else o.zcuts
            ss = [o.s0, o.s1] if deep else o.scuts
            if deep and o.floor is not None:
                zs = [o.z0, o.z0 + DF.T, o.z1]
            if o.z0 <= z0 + EPS:                        # stands on the zone's foot
                foot += ([(o.s0, z) for z in zs] + [(s, o.z1) for s in ss[1:-1]]
                         + [(o.s1, z) for z in reversed(zs)])
            else:
                holes.append([(s, o.z0) for s in ss] + [(o.s1, z) for z in zs[1:-1]]
                             + [(s, o.z1) for s in reversed(ss)]
                             + [(o.s0, z) for z in reversed(zs[1:-1])])
        # an opening that stands on the zone's head breaks that edge too
        head = [(s, z1) for o in sorted(wall.items, key=lambda o: -o.s0)
                if abs(o.z0 - z1) < EPS
                for s in ([o.s1, o.s0] if recessed(o, level) else reversed(o.scuts))]
        outline = SB.dedupe([(0.0, z0)] + foot + [(fr.L, z0), (fr.L, z1)] + head + [(0.0, z1)])
        SB.fill_region(B, fr, outline, holes, mk(fr))
    for o in wall.items:
        close(B, fr, o, level)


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
        for o in sorted((o for o in w.items if o.z0 < EPS), key=lambda o: o.s0):
            if recessed(o, level) and o.floor is None:
                raise ValueError("%s: a door at grade without a floor slab" % w.name)
            pts += [w.fr.P(o.s0, 0.0)[:2], w.fr.P(o.s1, 0.0)[:2]]
    return pts


def body(walls, level, top):
    """The walls closed by a ground face and a flat top at *top*."""
    B = Builder()
    for w in walls:
        build_wall(B, w, level)
    SB.fill_planar(B, [ground(walls, level)], lambda x, y: (x, y, 0.0), patch("blank"))
    SB.fill_planar(B, [[w.fr.P(0.0, 0.0)[:2] for w in walls]], lambda x, y: (x, y, top),
                   patch("roofdark"))
    return B


def uv_band(y0, z0, p, q, ppm=PPM):
    """A band that tiles in U along edge p -> q, V from height *z0*."""
    fr = Frame(p, q)
    return lambda co: (fr.s_of(co) * PPM, y0 + (co.z - z0) * ppm)


def extrude(loops, z0, z1, side, top, bottom):
    """A closed solid over plan *loops* (an outline and its holes)."""
    B = Builder()
    for li, loop in enumerate(loops):
        for k, (p, q) in enumerate(SB.edges(loop)):
            B.face([p + (z0,), q + (z0,), q + (z1,), p + (z1,)], side(li, k, p, q))
    SB.fill_planar(B, loops, lambda x, y: (x, y, z1), top)
    SB.fill_planar(B, loops, lambda x, y: (x, y, z0), bottom)
    return B


# =============================================================== the core
def uv_bays(pitch):
    """A wall face of one bay or two onto the atlas's pair, *pitch* a bay."""
    x, y, _w, _h = L.BAYS
    k = L.BAY_PX / pitch
    return lambda fr: (lambda co: (x + fr.s_of(co) * k, y + co.z * PPM))


def bays(name, p0, p1, n, pitch, extra=None):
    """*n* bays from p0 to p1, a face for every two; extra: face index -> its
    openings."""
    ln = math.dist(p0, p1)
    out = []
    for i, k in enumerate(range(0, n, 2)):
        a, b = (tuple(p + (q - p) * min(ln, j * pitch) / ln for p, q in zip(p0, p1))
                for j in (k, min(n, k + 2)))
        out.append(Wall("%s %d" % (name, i + 1), a, b,
                        [(0.0, L.Z_TOP - L.COPE_H, uv_bays(pitch))], (extra or {}).get(i, [])))
    return out


def louvre(s):
    return one("louvre", s - L.LV_W / 2.0, L.LV_Z, L.LV_W, L.LV_H, L.LOUVRE, ppm=L.LPPM)


def core_walls(level):
    e = L.ENT_X - X0
    front = [one("ground ribbon", L.RIB_X - X0, L.O_SILL, L.O_N * L.O_LIGHT, L.O_WIN_H, L.RIB,
                 L.O_D, reveal="oreveal"),
             one("upper ribbon", L.RIB_X - X0, L.ZL + L.O_SILL, L.O_N * L.O_LIGHT, L.O_WIN_H,
                 L.RIB, L.O_D, reveal="oreveal"),
             one("entrance", e - L.ENT_W / 2.0, 0.0, L.ENT_W, L.ENT_H, L.ENT, L.ENT_D_,
                 reveal="oreveal", floor=L.FLOORS["entrance"]),
             one("sign", L.SIGN_X0 - X0, L.SIGN_Z0, L.SIGN_W, L.SIGN_H, L.SIGN)]
    rear = {}
    for what, x in [("exit", L.EXIT_X)] + [("louvre", v) for v in L.LOUVRES["rear"]]:
        i, s = divmod(CX - x, 2 * L.BAY_X)
        rear.setdefault(int(i), []).append(
            louvre(s) if what == "louvre" else steel_door(s, 0.0, L.FLOORS["service"]))
    left = {}
    grilles = [] if far(level) else [("louvre", v) for v in L.LOUVRES["left"]]
    for what, y in [("exit", L.EXIT_Y)] + grilles:
        i, s = divmod(Y1 - y, 2 * L.BAY_Y)
        left.setdefault(int(i), []).append(
            louvre(s) if what == "louvre" else steel_door(s, 0.0, L.FLOORS["service"]))
    return (bays("front", (X0, CY), (CX, CY), 5, L.BAY_X, {0: front})
            + bays("right", (CX, CY), (CX, Y1), 4, L.BAY_Y)
            + bays("rear", (CX, Y1), (X0, Y1), 5, L.BAY_X, rear)
            + bays("left", (X0, Y1), (X0, CY), 4, L.BAY_Y, left))


def inset(d):
    """The core's plan moved out by *d*."""
    return [(X0 - d, CY - d), (CX + d, CY - d), (CX + d, Y1 + d), (X0 - d, Y1 + d)]


def core(level):
    """The core: walls, coping, parapet and the deck sunk behind it, in one
    solid. On LOD3 the coping leans out from the wall's face."""
    B = Builder()
    walls = core_walls(level)
    for w in walls:
        build_wall(B, w, level)
    SB.fill_planar(B, [ground(walls, level)], lambda x, y: (x, y, 0.0), patch("blank"))
    zc, zt = L.Z_TOP - L.COPE_H, L.Z_TOP
    ring, out, inn = inset(0.0), inset(L.COPE_OUT), inset(-L.PARAPET)
    splits = [w.fr.P(0.0, 0.0)[:2] for w in walls]
    cope = [uv_band(L.COPE_Y0 + 1, zc, p, q) for p, q in SB.edges(out)]
    if far(level):
        for k, ((a, b), (c, d)) in enumerate(zip(SB.edges(ring), SB.edges(out))):
            on = [p for p in splits if math.dist(a, p) + math.dist(p, b) < math.dist(a, b) + 1e-6]
            on = sorted(set(on + [a, b]), key=lambda p: math.dist(a, p))
            B.face([p + (zc,) for p in on] + [d + (zt,), c + (zt,)], cope[k])
    else:
        SB.fill_planar(B, [out, list(reversed(splits))], lambda x, y: (x, y, zc), patch("soffit"))
        for k, (p, q) in enumerate(SB.edges(out)):
            B.face([p + (zc,), q + (zc,), q + (zt,), p + (zt,)], cope[k])
    SB.fill_planar(B, [out, list(reversed(inn))], lambda x, y: (x, y, zt), patch("cope"))
    for p, q in SB.edges(inn):
        B.face([p + (L.Z_DECK,), q + (L.Z_DECK,), q + (zt,), p + (zt,)], patch("upstand"))
    B.face([p + (L.Z_DECK,) for p in inn], lambda co: L.plan_px(co.x, co.y))
    return B


# ============================================================== the skirt
def sheet_zones(top):
    """The concrete base and the dark sheet over it, up to *top*."""
    return [(0.0, L.Z_BASE, lambda fr: (lambda co: (fr.s_of(co) * PPM, L.BASE_Y0 + co.z * PPM))),
            (L.Z_BASE, top, lambda fr: (lambda co: (
                fr.s_of(co) * PPM, L.SHEET_Y0 + (co.z - L.Z_BASE) * L.SHEET_PPM)))]


SKIRT = [(SX, Y0), (X1, Y0), (X1, Y1), (CX, Y1), (CX, CY), (SX, CY)]


def plate_y(i):
    """The number plate of dock *i*, on the skirt's wall before its house."""
    return L.DOCKS[i] - L.DW / 2.0 - 0.75


def skirt_walls(level):
    plates = [one("plate %d" % (i + 1), plate_y(i) - L.PLATE / 2.0 - Y0, L.PLATE_Z, L.PLATE,
                  L.PLATE, L.PLATES[i], ppm=L.LPPM) for i in range(len(L.DOCKS) if not far(level) else 0)]
    names = ("skirt front", "skirt right", "skirt rear", "skirt inside right",
             "skirt inside front", "skirt left")
    return [Wall(n, p, q, sheet_zones(L.Z_EAVE), plates if k == 1 else [])
            for k, (n, (p, q)) in enumerate(zip(names, SB.edges(SKIRT)))]


def skirt_roof():
    """The skirt's roof as one wedge on its walls: a flat soffit EAVE_OUT
    beyond them, the gutter's face, two slopes against the core meeting on a
    hip, and the triangular ends."""
    e, v = L.EAVE_OUT, L.VERGE
    z0, ze, zr = L.Z_EAVE, L.Z_EAVE + L.FASCIA, L.Z_RIDGE
    a, b, c = (SX - v, Y0 - e), (X1 + e, Y0 - e), (X1 + e, Y1 + v)
    d, k, f = (CX, Y1 + v), (CX, CY), (SX - v, CY)
    B = Builder()
    for p, q in ((a, b), (b, c)):
        B.face([p + (z0,), q + (z0,), q + (ze,), p + (ze,)], uv_band(L.COPE_Y0 + 1, z0, p, q))

    def end(p, q):
        return uv_band(L.SHEET_Y0 + 24, z0, p, q, L.SHEET_PPM)
    B.face([c + (z0,), d + (z0,), d + (zr,), c + (ze,)], end(c, d))
    B.face([f + (z0,), a + (z0,), a + (ze,), f + (zr,)], end(f, a))
    B.face([d + (z0,), k + (z0,), k + (zr,), d + (zr,)], patch("sheet"))
    B.face([k + (z0,), f + (z0,), f + (zr,), k + (zr,)], patch("sheet"))
    run = CY - (Y0 - e)
    up = L.ROOF_PX / run
    B.face([a + (ze,), b + (ze,), k + (zr,), f + (zr,)],
           lambda co: ((co.x - SX) * PPM, L.ROOF_Y0 + (co.y - (Y0 - e)) * up))
    B.face([b + (ze,), c + (ze,), d + (zr,), k + (zr,)],
           lambda co: ((co.y - Y0) * PPM, L.ROOF_Y0 + (X1 + e - co.x) * up))
    SB.fill_planar(B, [[a, b, c, d, k, f]], lambda x, y: (x, y, z0), patch("soffit"))
    return B


def flashing():
    """The upstand where the skirt's roof meets the core, 0.15 m high."""
    t, v = 0.04, L.VERGE
    ring = [(SX - v, CY - t), (CX + t, CY - t), (CX + t, Y1), (CX, Y1), (CX, CY), (SX - v, CY)]
    return extrude([ring], L.Z_RIDGE - 0.03, L.Z_RIDGE + 0.15,
                   lambda li, k, p, q: patch("cope"), patch("cope"), patch("cope"))


def pipe(p0, p1, s):
    return DP.eave_pipe(p0, p1, s, L.Z_EAVE, 0.0, L.EAVE_OUT)


FRONT, RIGHT = ((SX, Y0), (X1, Y0)), ((X1, Y0), (X1, Y1))
PIPES_F = [pipe(*FRONT, s) for s in (0.5, 13.0, 25.5)]
PIPES_R = [pipe(*RIGHT, s) for s in (8.0, 14.6, 29.6)]


# ============================================================== the docks
STAIR_N, STAIR_GO, STAIR_LAND = 7, 0.27, 1.05       # risers, going, landing
STAIR = (X1, X1 + 1.5)                              # against the skirt's wall


def dock_house(i, level):
    cy = L.DOCKS[i]
    y0, y1 = cy - L.DW / 2.0, cy + L.DW / 2.0
    top = L.Z_EAVE if far(level) else L.DZ_WALL
    z = sheet_zones(top)
    s = L.SIDE_X - X1
    lo = [steel_door(s, L.Z_BASE)] if i == 0 and not far(level) else []
    hi = [steel_door(L.DX1 - X1 - s, L.Z_BASE)] if i == len(L.DOCKS) - 1 and not far(level) else []
    door = [] if far(level) else [dock_door(L.DW / 2.0)]    # LOD3's: the shelter's front
    walls = [Wall("dock %d front side" % (i + 1), (X1, y0), (L.DX1, y0), z, lo),
             Wall("dock %d face" % (i + 1), (L.DX1, y0), (L.DX1, y1), z, door),
             Wall("dock %d rear side" % (i + 1), (L.DX1, y1), (X1, y1), z, hi),
             Wall("dock %d inside" % (i + 1), (X1, y1), (X1, y0), z)]
    if far(level):
        return [body(walls, level, top)]
    o = 0.06
    ring = [(X1, y0 - o), (L.DX1 + o, y0 - o), (L.DX1 + o, y1 + o), (X1, y1 + o)]
    slab = extrude([ring], L.DZ_WALL, L.Z_EAVE,
                   lambda li, k, p, q: uv_band(L.COPE_Y0 + 1, L.DZ_WALL, p, q),
                   patch("roofdark"), patch("soffit"))
    return [body(walls, level, top), slab]


def dock_fittings(i, level):
    """The shelter's black pads round the door; bumpers and the leveller's
    lip under it."""
    proj, jw, hh = L.SHELTER
    xf, c, w = L.DX1, L.DOCKS[i], L.DD_W / 2.0
    zb, zt = L.Z_BASE - 0.1, L.Z_BASE + L.DD_H
    ztop = zt + hh
    rub = patch("rubber")
    if far(level):                      # one box, the door painted on its front
        y0, y1 = c - w - jw, c + w + jw
        front = SB.uv_region(Frame((xf, y0), (xf, y1)), L.FAR_DOOR, 0.0, zb, 16.0)
        return [SB.box(Builder(), xf + GAP, xf + proj, y0, y1, zb, ztop,
                       [rub, front, rub, rub], rub, rub)]
    ring = [(c - w - jw, zb), (c - w, zb), (c - w, zt), (c + w, zt), (c + w, zb),
            (c + w + jw, zb), (c + w + jw, ztop), (c - w - jw, ztop)]
    B = Builder()
    for p, q in SB.edges(ring):
        B.face([(xf,) + p, (xf,) + q, (xf + proj,) + q, (xf + proj,) + p], rub)
    SB.fill_planar(B, [ring], lambda y, z: (xf + proj, y, z), rub)
    SB.fill_planar(B, [ring], lambda y, z: (xf, y, z), rub)
    out = [B]
    if small_kept(level):
        for dy in (-1, 1):
            yy = c + dy * (w - 0.25)
            out.append(SB.box(Builder(), xf, xf + 0.16, yy - 0.13, yy + 0.13, 0.55, 1.05,
                              rub, rub, rub))
        g = patch("foot")
        out.append(SB.box(Builder(), xf, xf + 0.18, c - 0.95, c + 0.95, L.Z_BASE - 0.08,
                          L.Z_BASE, g, patch("galv"), g))
    return out


def stair_profile():
    """A stair in (out from the house, z): its landing at the door's sill and
    its treads."""
    r = L.Z_BASE / STAIR_N
    pts, d = [(0.0, L.Z_BASE), (STAIR_LAND, L.Z_BASE)], STAIR_LAND
    for k in range(1, STAIR_N):
        pts += [(d, L.Z_BASE - k * r), (d + STAIR_GO, L.Z_BASE - k * r)]
        d += STAIR_GO
    return pts + [(d, 0.0)], d


# (the house's wall, outward) of the two stairs: before dock 1, behind dock 3
STAIRS = [(L.DOCKS[0] - L.DW / 2.0, -1.0), (L.DOCKS[-1] + L.DW / 2.0, 1.0)]


def stair(wall, out, level):
    top, run = stair_profile()
    zu = L.Z_BASE - 0.22
    if far(level):
        prof = [(GAP, L.Z_BASE), (STAIR_LAND, L.Z_BASE), (run, 0.0), (GAP, 0.7)]
    else:
        prof = top + [(run - 0.25, 0.0), (STAIR_LAND - 0.12, zu), (0.0, zu)]
    x0, x1 = STAIR[0] + (GAP if far(level) else 0.0), STAIR[1]
    g, dark, slope = patch("galv"), patch("foot"), patch("slope")
    B = Builder()
    for (da, za), (db, zb) in SB.edges(prof):
        riser = abs(da - db) < EPS and da > EPS
        ramp = far(level) and db > da and za > zb       # the treads as one slope
        B.face([(x0, wall + out * da, za), (x1, wall + out * da, za),
                (x1, wall + out * db, zb), (x0, wall + out * db, zb)],
               slope if ramp else dark if riser else g)
    for x in (x0, x1):
        SB.fill_planar(B, [prof], lambda d, z, x=x: (x, wall + out * d, z), g)
    parts = [B]
    if small_kept(level):
        y = wall + out * (STAIR_LAND - 0.15)
        parts.append(SB.box(Builder(), x1 - 0.10, x1 - 0.02, y - 0.04, y + 0.04, 0.0, zu + 0.05,
                            g, g, g))
    return parts


def _flight(k):
    wall, out = STAIRS[k]
    top, _run = stair_profile()
    # behind dock 3 the climber's right hand is against the skirt's wall
    return HR.Flight(*STAIR, wall, out, [(0.0, 0.0)] + top, lean=True,
                     side="right" if k == 0 else "left")


FLIGHTS = [_flight(k) for k in range(2)]


# ====================================================== canopy and silos
def canopy(level):
    """The entrance's canopy in the corner of the core and the skirt, a slab
    on one post."""
    x0, x1, proj = L.CANOPY
    z0, z1 = L.CANOPY_Z
    y0, g = CY - proj, GAP if far(level) else 0.0
    ring = [(x0, y0), (x1 - g, y0), (x1 - g, CY - g), (x0, CY - g)]
    slab = extrude([ring], z0, z1, lambda li, k, p, q: uv_band(L.COPE_Y0 - 2, z0, p, q),
                   patch("roofdark"), patch("soffit"))
    c = patch("canopy")
    post = SB.box(Builder(), x0 + 0.12, x0 + 0.26, y0 + 0.12, y0 + 0.26, 0.0,
                  z0 - g if g else z0 + SUNK, c, c, c)
    return [slab, post]


def silo(cy, level, foot):
    """A silo: the shell from *foot* on its steel skirt to SILO_Z, a low cone
    over it, drawn to a point on LOD3. Its flats stand SILO_R from the axis
    on every tier."""
    n = silo_sides(level)
    x, y, w, _h = L.SILO
    r = L.SILO_R / math.cos(math.pi / n)
    cx = L.SILO_X
    lo, hi = SB.circle(cx, cy, r, n), SB.circle(cx, cy, L.SILO_CAP, n)
    zb, zs, zt = foot, L.SILO_Z, L.SILO_TOP
    B = Builder()
    for k in range(n):
        j = (k + 1) % n
        us = [x + w * (1.0 - abs(1.0 - 2.0 * v / n)) for v in (k, k + 1)]
        vz = [y + (z - L.PAD_H) / (zs - L.PAD_H) * L.SILO[3] for z in (zb, zs)]
        B.face([lo[k] + (zb,), lo[j] + (zb,), lo[j] + (zs,), lo[k] + (zs,)],
               [(us[0], vz[0]), (us[1], vz[0]), (us[1], vz[1]), (us[0], vz[1])], smooth=True)
        rim = [lo[k] + (zs,), lo[j] + (zs,)]
        if far(level):
            B.face(rim + [(cx, cy, zt + 0.15)], patch("silo"), smooth=True)
        else:
            B.face(rim + [hi[j] + (zt,), hi[k] + (zt,)], patch("silo"), smooth=True)
    if not far(level):
        B.face([p + (zt,) for p in hi], patch("silo"))
    B.face([p + (zb,) for p in reversed(lo)], patch("blank"))
    return B


def silos(level):
    x0, x1, y0, y1 = L.PAD_RECT
    c = patch("conc")
    apart = GAP if far(level) else 0.0
    out = [SB.box(Builder(), x0 + apart, x1, y0, y1, 0.0, L.PAD_H, c, c, patch("blank"))]
    out += [silo(cy, level, L.PAD_H + (GAP if far(level) else -SUNK)) for cy in L.SILO_Y]
    if not small_kept(level):
        return out
    # the service walk from one silo's top to the other's
    g = patch("galv")
    out.append(SB.box(Builder(), L.SILO_X - 0.35, L.SILO_X + 0.35, L.SILO_Y[0], L.SILO_Y[1],
                      L.SILO_Z - 0.02, L.SILO_Z + 0.08, g, g, patch("foot")))
    return out


# =============================================================== the roof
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


def unit(cx, cy, lx, ly, z0, z1, side, end, top, bottom):
    """A box on the roof: *side* on its long sides, *end* on the short."""
    ring = [(cx - lx / 2, cy - ly / 2), (cx + lx / 2, cy - ly / 2),
            (cx + lx / 2, cy + ly / 2), (cx - lx / 2, cy + ly / 2)]
    return SB.prism(Builder(), ring, z0, z1,
                    [(side, end)[k % 2](p, q) for k, (p, q) in enumerate(SB.edges(ring))],
                    top, bottom)


def vent(cx, cy, level):
    """A smoke vent: a dark upstand and its shallow pale lid, flat from
    LOD2."""
    a, b = L.VENT_W / 2.0, L.VENT_TW / 2.0
    z0, z1, z2 = L.Z_DECK + GAP, L.Z_DECK + L.VENT_H, L.Z_DECK + L.VENT_T

    def sq(h):
        return [(cx - h, cy - h), (cx + h, cy - h), (cx + h, cy + h), (cx - h, cy + h)]
    lo, hi = sq(a), sq(b)
    x, y, w, h = L.VENT_R
    lid = uv_top(L.VENT_R, cx, cy, w / L.VENT_W)
    if not small_kept(level):
        d = patch("roofdark")
        return SB.prism(Builder(), lo, z0, 0.5 * (z1 + z2), d, lid, d)
    B = Builder()
    for (p, q), (s, t) in zip(SB.edges(lo), SB.edges(hi)):
        B.face([p + (z0,), q + (z0,), q + (z1,), p + (z1,)], patch("roofdark"))
        B.face([p + (z1,), q + (z1,), t + (z2,), s + (z2,)], lid)
    B.face([p + (z2,) for p in hi], lid)
    B.face([p + (z0,) for p in reversed(lo)], patch("blank"))
    return B


def plant(level):
    """Everything on the core's deck, as closed solids that touch nothing."""
    z, out = L.Z_DECK, []
    foot = patch("foot")
    for cx, cy in L.COOLERS:
        side, end = (uv_side(r, z + L.CL_Z0, L.CPPM) for r in (L.COOL_S, L.COOL_E))
        zb = z + (GAP if far(level) else L.CL_Z0)
        out.append(unit(cx, cy, L.CL_L, L.CL_W, zb, z + L.CL_Z1, side, end,
                        uv_top(L.COOL_T, cx, cy, L.CPPM), foot))
        if small_kept(level):
            for dx in (-1.7, 0.0, 1.7):
                out.append(SB.box(Builder(), cx + dx - 0.07, cx + dx + 0.07, cy - 0.9, cy + 0.9,
                                  z + GAP, z + L.CL_Z0 - GAP, foot, foot, foot))
        elif not far(level):
            out.append(SB.box(Builder(), cx - 1.9, cx + 1.9, cy - 0.8, cy + 0.8,
                              z + GAP, z + L.CL_Z0 - GAP, foot, foot, foot))
    for cx, cy in L.AHUS:
        side, end = (uv_side(r, z, L.SPPM) for r in (L.AHU_S, L.AHU_E))
        out.append(unit(cx, cy, L.AH_L, L.AH_W, z + GAP, z + L.AH_H, side, end,
                        uv_top(L.AHU_T, cx, cy, 20.0), foot))
    if far(level):                      # the vents and the duct are in the deck's art
        return out
    x0, x1, y0, y1, dz0, dz1 = L.DUCT
    d = patch("duct")
    out.append(SB.box(Builder(), x0 + GAP, x1 - GAP, y0, y1, z + dz0, z + dz1, d, d, foot))
    out += [vent(cx, cy, level) for cx, cy in L.VENTS]
    return out


# ----------------------------------------------------------------- the kit
# The core's wall ladder and cage at the back; the silos' on the rear side
# of the second one, which stands on the pad, clear of everything.
EAVE = RS.Eave((CX, Y1), (X0, Y1), L.Z_TOP - L.COPE_H, L.COPE_OUT, L.Z_TOP, 0.0)
LADDER_S = 23.4
WALL_LADDER = RS.WallLadder(EAVE, LADDER_S, lean=True)
CAGE = RS.Cage(WALL_LADDER)
_ys = L.SILO_Y[1] + L.SILO_R
SILO_EAVE = RS.Eave((L.SILO_X + 1.2, _ys), (L.SILO_X - 1.2, _ys), L.SILO_Z, 0.06, L.SILO_Z, 0.0)
SILO_LADDER = RS.WallLadder(SILO_EAVE, 1.2, foot=L.PAD_H + GAP, lean=True)
SILO_CAGE = RS.Cage(SILO_LADDER)
PAINT = RS.Paint(L.ATLAS, strip=L.PIPE_STRIP)
PAINT_GALV = RS.Paint(L.ATLAS, patch=L.PATCHES["galv"])


def kit(level):
    """The core ladder's bare rails and the cage's back strap, which set the
    plan's rear extent, stay on LOD3; the silos' go."""
    return (RS.solids([WALL_LADDER, CAGE], level, PAINT, extents=True)
            + RS.solids([SILO_LADDER, SILO_CAGE], level, PAINT_GALV)
            + HR.solids(FLIGHTS, level, PAINT_GALV))


# =============================================================== assembly
def build_lod(level):
    solids = [body(skirt_walls(level), level, L.Z_EAVE), skirt_roof()]
    loose = canopy(level) + silos(level)
    if not far(level):
        solids.append(flashing())
    for i in range(len(L.DOCKS)):
        solids += dock_house(i, level)
        loose += dock_fittings(i, level)
    for wall, out in STAIRS:
        loose += stair(wall, out, level)
    if not far(level):                  # on LOD3 these stand 2 mm clear instead
        solids, loose = solids + loose, []
    pipes = ((8, True), (4, True), (3, False), (0, False))[level]
    parts = [to_object(B, "tmp_%d" % i) for i, B in enumerate(solids)]
    parts += [to_object(B, "tmp_pipe%d" % i) for i, (B, _n) in enumerate(
        DP.solids(PIPES_F + PIPES_R, *pipes, L.PIPE_STRIP, L.ATLAS))]
    obj = union(to_object(core(level), "tmp_core"), parts, snap=asset_build.SNAP)
    obj.name = "{}_LOD{}".format(ASSET, level)
    obj.data.name = obj.name + "_mesh"

    bm = bmesh.new()
    bm.from_mesh(obj.data)
    bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=1e-4)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    # recover the coplanar cuts of the boolean; UV seams and every edge stay
    bmesh.ops.dissolve_limit(bm, angle_limit=0.001, verts=bm.verts[:], edges=bm.edges[:],
                             delimit={'UV', 'MATERIAL'})
    # the silos shade round, their rims stay sharp
    for e in bm.edges:
        fs = e.link_faces
        if len(fs) == 2 and fs[0].smooth and fs[1].smooth and abs(
                fs[0].normal.z - fs[1].normal.z) > 0.3:
            e.smooth = False
    bm.to_mesh(obj.data)
    bm.free()
    roof = plant(level) + loose
    for B in roof:
        bmesh.ops.recalc_face_normals(B.bm, faces=B.bm.faces[:])
    RS.append(obj, kit(level) + [(B, "plant%d" % i) for i, B in enumerate(roof)], check=True)
    return obj


# ================================================================= checks
def check_layout():
    """Numbers that have to agree before any geometry is worth looking at."""
    bad = []
    for w in core_walls(0) + skirt_walls(0):
        rects = [(o.kind,) + o.rect for o in w.items]
        for i, a in enumerate(rects):
            if a[1] < 0.2 or a[2] > w.fr.L - 0.2:
                bad.append("%s: the %s is within 0.2 m of its end" % (w.name, a[0]))
            for b in rects[i + 1:]:
                if SB.overlap(a[1:], b[1:], 0.3):
                    bad.append("%s: the %s and the %s are within 0.3 m" % (w.name, a[0], b[0]))
            pitch = L.BAY_X if w.name[:4] in ("fron", "rear") else L.BAY_Y
            if not w.name.startswith("skirt") and a[1] < pitch - 0.05 and a[2] > pitch + 0.05:
                bad.append("%s: the %s crosses a cover strip" % (w.name, a[0]))
        for o in w.items:
            if not any(o.z0 >= z0 - EPS and o.z1 <= z1 + EPS for z0, z1, _ in w.zones):
                bad.append("%s: the %s crosses a zone line" % (w.name, o.kind))
            if o.floor is not None:
                bad += DF.problems(o.floor, "%s's %s" % (w.name, o.kind), o.rect, o.depth)
    if not 3.0 <= L.ZL <= 3.3:
        bad.append("the offices' storey is outside 3.0-3.3 m")
    if not 2.0 <= L.LEAF_H <= 2.4 or not 2.0 <= L.SD_H - L.SD_FRAME <= 2.4:
        bad.append("a leaf is outside 2.0-2.4 m")
    if L.CANOPY_Z[0] < L.ENT_H or L.CANOPY[0] < L.RIB_X + L.O_N * L.O_LIGHT + 0.3:
        bad.append("the canopy crowds the entrance or the ribbons")
    if L.CANOPY[0] > L.ENT_X - L.ENT_W / 2.0 - 0.3:
        bad.append("the canopy does not cover the entrance")
    # the core's roof: every piece clear of the parapet, the others, the outlets
    pieces = [(x, y, L.CL_L / 2, L.CL_W / 2, "cooler") for x, y in L.COOLERS]
    pieces += [(x, y, L.AH_L / 2, L.AH_W / 2, "air handler") for x, y in L.AHUS]
    pieces += [(x, y, L.VENT_W / 2, L.VENT_W / 2, "vent") for x, y in L.VENTS]
    for i, (x, y, rx, ry, what) in enumerate(pieces):
        if x - rx < X0 + 1.3 or x + rx > CX - 1.3 or y - ry < CY + 1.3 or y + ry > Y1 - 1.3:
            bad.append("the %s at (%.1f, %.1f) crowds the parapet" % (what, x, y))
        for qx, qy, qrx, qry, other in pieces[i + 1:]:
            if abs(x - qx) < rx + qrx + 0.5 and abs(y - qy) < ry + qry + 0.5:
                bad.append("the %s at (%.1f, %.1f) crowds the %s" % (what, x, y, other))
        for ox, oy in L.OUTLETS:
            if abs(x - ox) < rx + 0.3 and abs(y - oy) < ry + 0.3:
                bad.append("the %s at (%.1f, %.1f) stands on an outlet" % (what, x, y))
    # the right-hand side, along y: stairs, houses, plates, pipes, the pad
    run = stair_profile()[1]
    houses = [("dock %d" % (i + 1), cy - L.DW / 2 - 0.06 - Y0, cy + L.DW / 2 + 0.06 - Y0)
              for i, cy in enumerate(L.DOCKS)]
    side = houses + [("front stair", STAIRS[0][0] - run - Y0, STAIRS[0][0] - Y0),
                     ("rear stair", STAIRS[1][0] - Y0, STAIRS[1][0] + run - Y0),
                     ("silos' pad", L.PAD_RECT[2] - Y0, L.PAD_RECT[3] - Y0)]
    if side[3][1] < 0.3 or side[5][1] - side[4][2] < 0.8:
        bad.append("a dock stair's foot has no room")
    plates = [("plate %d" % (i + 1), plate_y(i) - L.PLATE / 2 - Y0, plate_y(i) + L.PLATE / 2 - Y0)
              for i in range(len(L.DOCKS))]
    for i, p in enumerate(PIPES_F):
        bad += DP.problems(p, "front downpipe %d" % (i + 1), [])
    for i, p in enumerate(PIPES_R):
        bad += DP.problems(p, "right downpipe %d" % (i + 1), side + plates)
    if L.DZ_WALL < L.Z_BASE + L.DD_H + L.SHELTER[2] - EPS:
        bad.append("the shelter is higher than its house")
    exits = [("exit", CX - L.EXIT_X - L.SD_W / 2, CX - L.EXIT_X + L.SD_W / 2)]
    exits += [("louvre", CX - x - L.LV_W / 2, CX - x + L.LV_W / 2) for x in L.LOUVRES["rear"]]
    bad += RS.problems(WALL_LADDER, "the wall ladder", exits)
    bad += RS.problems(CAGE, "the ladder's cage", exits)
    bad += RS.problems(SILO_LADDER, "the silos' ladder", [])
    bad += RS.problems(SILO_CAGE, "the silos' cage", [])
    for k, f in enumerate(FLIGHTS):
        bad += HR.problems(f, "stair %d's handrail" % (k + 1), door_w=L.SD_W - 2 * L.SD_FRAME,
                           door_c=L.SIDE_X)
    return bad


def build_all():
    """Build every tier; the tier bookkeeping is asset_build's."""
    return BUILD.build_all(check_layout, build_lod)


# ================================================================== facts
def facts():
    """The geometry facts sidecar's per-asset half (scripts/model_facts.py),
    in the build frame. The footprint is the outer wall faces: the core, the
    skirt and the three dock houses; the eaves, the canopy, the shelters, the
    stairs, the silos and the caged ladder stand outside it. Two storeys: the
    ground, with the dispatch floor in the skirt and the dock houses, which
    lies 1.2 m up, counted into its area; and the offices' upper floor, 6 m
    deep behind the front wall's left end. The docks' doors open onto the
    dispatch floor, which is no storey of its own, so they state none."""
    front, rear = ((X0, CY), (CX, CY)), ((CX, Y1), (X0, Y1))
    left = ((X0, Y1), (X0, CY))
    leaf = (L.SD_W - 2 * L.SD_FRAME, L.SD_H - L.SD_FRAME)
    door = model_facts.wall_door
    outline = [(SX, Y0), (X1, Y0)]
    doors = [door("entrance", "entrance", *front,
                  L.ENT_X + L.ENT_W / 2.0 - 5.0 / PPM - L.LEAF_W / 2.0 - X0, 0.0,
                  L.LEAF_W, L.LEAF_H, main=True)]
    for i, cy in enumerate(L.DOCKS):
        y0, y1 = cy - L.DW / 2.0, cy + L.DW / 2.0
        outline += [(X1, y0), (L.DX1, y0), (L.DX1, y1), (X1, y1)]
        doors.append(door("dock_%d" % (i + 1), "vehicle", (L.DX1, y0), (L.DX1, y1), L.DW / 2.0,
                          L.Z_BASE, L.DD_W, L.DD_H, storey=None))
    outline += [(X1, Y1), (X0, Y1), (X0, CY), (SX, CY)]
    lo, hi = STAIRS[0][0], STAIRS[1][0]
    doors += [
        door("dock_1_side", "service", (X1, lo), (L.DX1, lo), L.SIDE_X - X1, L.Z_BASE, *leaf,
             storey=None),
        door("dock_3_side", "service", (L.DX1, hi), (X1, hi), L.DX1 - L.SIDE_X, L.Z_BASE, *leaf,
             storey=None),
        door("exit_rear", "service", *rear, CX - L.EXIT_X, 0.0, *leaf),
        door("exit_left", "service", *left, Y1 - L.EXIT_Y, 0.0, *leaf)]
    area = ((CX - X0) * (Y1 - CY) + (X1 - SX) * (CY - Y0) + (X1 - CX) * (Y1 - CY)
            + len(L.DOCKS) * L.DW * (L.DX1 - X1))
    return {"hero": False, "dwellings": 0, "footprint": outline,
            "storeys": [(0.0, area), (L.ZL, (SX - X0) * 6.0)], "doors": doors}


# =============================================================== previews
def render_views(out_dir, level=0, res=(1400, 1000)):
    """The six working views, an aerial off the rear corner and eye views at
    the entrance, the docks and from the street. Not committed."""
    return SB.render_views(BUILD, out_dir, level, res, distance=80.0, views=(
        SB.AERIAL, SB.AERIAL_REAR,
        SB.look("eye_entrance", (-15.0, -29.0, 1.7), (-10.0, CY, 3.6)),
        SB.look("eye_dock", (35.0, -22.0, 1.7), (X1, -4.0, 3.0)),
        SB.look("street", (42.0, -44.0, 9.0), (3.0, 0.0, 4.0))),
        figures=[(-9.0, CY - 1.4), (X1 + 5.0, -6.0), (X1 + 0.8, -14.6), (4.0, Y0 - 1.5)])


if __name__ == "__main__":
    BUILD.main(build_all, facts)
