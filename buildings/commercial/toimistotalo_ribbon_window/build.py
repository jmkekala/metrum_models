# SPDX-License-Identifier: GPL-3.0-or-later

"""Deterministic rebuild of toimistotalo_ribbon_window, all four LOD tiers.

Run inside Blender:

    import runpy; ns = runpy.run_path(".../build.py"); ns["build_all"]()

or headless, which builds, exports, and renders preview.png and variants.png:

    blender --background source.blend --python build.py

Regenerate the textures first (python3 facade_atlas.py export): the UVs index
into the atlas, and the renders read it.

A small town-centre office (*toimistotalo*) of about 1985: four storeys, 24.0
x 14.4 m, precast panels faced with stack-bonded glazed tile. Three equal
storeys of ribbon windows stand on a dark glazed ground floor set back 0.9 m
behind piers, under a metal fascia. Off the front's centre a glazed stair
runs the full height between two strips of dark tile, over the entrance and
its small canopy. The gables are blank but for one window a floor; the rear
repeats the ribbons over a service door and two cooling units. On the flat
roof a plant room in dark sheet, fans, exhausts and a cooling unit, reached
by a caged wall ladder at the rear.

Construction: the body is one closed box, its walls split at the storeys, with
the parapet and the deck as part of it. The openings are cut out of it with
asset_build.difference(), one long recess to a ribbon, whose cutters carry the
glazing, the reveals and the floor slabs; the rest is unioned on. The ladder
and its cage are roof_safety's lean kit, separate solids appended after the
weld. LOD3 paints the windows flat into the walls instead of cutting them.

Every number the mesh and the atlas share is imported from facade_atlas.py
rather than written here a second time.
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
import model_facts  # noqa: E402
import roof_safety as RS  # noqa: E402
import shell_build as SB  # noqa: E402
from asset_build import difference, to_object, union  # noqa: E402
from shell_build import Frame, rect_poly  # noqa: E402

asset_build.check_toolchain()
BUILD = asset_build.Asset(ASSET, HERE, L.VARIANTS, L.DEFAULT_VARIANT, tint=L.LIT_FACTOR)
export_all = BUILD.export_all
render_preview, render_variants = BUILD.render_preview, BUILD.render_variants
Builder = functools.partial(SB.Builder, L.ATLAS)

PPM = L.PPM
EPS = 1e-6
HX, HY, LIGHT, BAY = L.HX, L.HY, L.LIGHT, L.BAY
SUNK = 0.05             # what stands on the deck or a wall runs this far into it
GAP = 0.002             # or, on LOD3, stands this far clear of the deck


def patch(name):
    return SB.uv_patch(L.PATCHES[name])


# ----------------------------------------------------------------- tiers
def cut(level):
    """The windows are recessed to LOD2 and painted flat on LOD3; the
    set-back ground floor and the service door stay cut on every tier."""
    return level < 3


def fan_sides(level):
    return (10, 8, 6, 0)[level]


def far(level):
    """LOD3's simpler solids: the gables one face each; the coping flush
    with the wall; the piers, the canopy's edge and the roof plant closed
    boxes of their own that touch nothing, so they cut nothing."""
    return level == 3


def small_kept(level):
    """The roof unit's skids and the yard units' pads: LOD0 and LOD1."""
    return level < 2


# ================================================================== walls
FRONT = Frame((-HX, -HY), (HX, -HY))
RIGHT = Frame((HX, -HY), (HX, HY))
REAR = Frame((HX, HY), (-HX, HY))
LEFT = Frame((-HX, HY), (-HX, -HY))
WALLS = {"front": FRONT, "right": RIGHT, "rear": REAR, "left": LEFT}

# Windows as (first light, lights, storey's foot, the band's own first light),
# lights counted along the wall from its start. Each storey starts elsewhere
# on the band's twelve lights, a multiple of three on, so its rooms differ and
# the opening lights stay in line.
GROUND = L.Z_PLINTH
FRONT_WIN = [(a, n, z, shift + a) for z, shift in zip(L.FLOORS_Z, (0, 3, 6))
             for a, n in ((1, 4), (9, 10))]
REAR_WIN = [(1, 17, z, shift + 1) for z, shift in zip(L.FLOORS_Z, (6, 9, 3))] + \
           [(1, 8, GROUND, 1), (15, 3, GROUND, 3)]
GABLE_WIN = [(5, 2, z, shift) for z, shift in zip((GROUND,) + L.FLOORS_Z, (2, 5, 8, 11))]
WINDOWS = {"front": FRONT_WIN, "right": GABLE_WIN, "rear": REAR_WIN, "left": GABLE_WIN}

ST0, ST1 = L.STAIR_S                                    # the stair bay
AC0, AC1 = ST0 - LIGHT, ST1 + LIGHT                     # and its dark tile
SERVICE_X = -3.6                                        # at the foot of the stair
SERVICE_S = HX - SERVICE_X


def win_rect(w):
    a, n, z, _first = w
    return (a * LIGHT, (a + n) * LIGHT, z + L.SILL, z + L.HEAD)


def uv_window(fr, w):
    a, _n, z, first = w
    du = (first - a) % 12 * LIGHT
    return lambda co: ((fr.s_of(co) + du) * PPM, L.WIN_Y0 + (co.z - z - L.SILL) * L.WIN_V)


def uv_stair(fr, k):
    x, y, _w, _h = L.STAIR
    return lambda co: (x + (fr.s_of(co) - ST0) * PPM, y + (co.z - L.FLOORS_Z[k]) * L.WALL_V)


# Zones up every wall: (z0, z1, the storey's foot the zone samples from). The
# top zone, over the last lintel string, takes the plain tile between sill
# and head, whose courses it lines up with.
ZONES = [(0.0, L.Z_PLINTH, None), (L.Z_PLINTH, L.FLOORS_Z[0], L.Z_PLINTH),
         (L.FLOORS_Z[0], L.FLOORS_Z[1], L.FLOORS_Z[0]),
         (L.FLOORS_Z[1], L.FLOORS_Z[2], L.FLOORS_Z[1]),
         (L.FLOORS_Z[2], L.Z_TOPZONE, L.FLOORS_Z[2]),
         (L.Z_TOPZONE, L.Z_WALL, L.Z_TOPZONE - 1.0)]


def zones(level):
    """ZONES, and on LOD3 the coping's face as one more, flush."""
    if not far(level):
        return ZONES
    zc = L.Z_TOP - L.COPE_H
    return ZONES[:-1] + [(ZONES[-1][0], zc, ZONES[-1][2]), (zc, L.Z_TOP, "cope")]


def uv_wall(fr, foot):
    if foot == "cope":
        return patch("cope")
    if foot is None:
        return lambda co: (fr.s_of(co) * PPM, L.PLN_Y0 + co.z * L.PLN_V)
    return lambda co: (fr.s_of(co) * PPM, L.WALL_Y0 + (co.z - foot) * L.WALL_V)


def uv_accent(fr, foot, s0):
    x, y, _w, _h = L.ACCENT
    return lambda co: (x + (fr.s_of(co) - s0) * PPM, y + (co.z - foot) * L.WALL_V)


def segments(name):
    """A wall's vertical strips, (s0, s1, whether dark tile): the front is
    split round the stair, a strip of dark tile to a light."""
    fr = WALLS[name]
    if name != "front":
        return [(0.0, fr.L, False)]
    n = int(round((AC1 - AC0) / LIGHT))
    dark = [(AC0 + k * LIGHT, AC0 + (k + 1) * LIGHT, True) for k in range(n)]
    return [(0.0, AC0, False)] + dark + [(AC1, fr.L, False)]


SIGN_RECT = (L.SIGN_S, L.SIGN_S + L.SIGN_W, L.SIGN_Z, L.SIGN_Z + L.SIGN_H)


def build_wall(B, name, level):
    fr = WALLS[name]
    if far(level) and name in ("left", "right"):
        # the whole gable is one small region, coping and windows in it
        x, y, _w, _h = L.FAR_GABLE
        zs = [0.0] + [z1 for _z0, z1, _f in zones(level)]
        SB.fill_region(B, fr, [(fr.L, z) for z in zs] + [(0.0, z) for z in reversed(zs)], [],
                       lambda co: (x + fr.s_of(co) * L.FPPM, y + co.z * L.FPPM))
        return
    flush = [] if cut(level) else [(win_rect(w), uv_window(fr, w)) for w in WINDOWS[name]]
    if name == "front":
        x, y, _w, _h = L.SIGN
        flush.append((SIGN_RECT, lambda co: (x + (fr.s_of(co) - L.SIGN_S) * PPM,
                                             y + (co.z - L.SIGN_Z) * PPM)))
    for s0, s1, strip in segments(name):
        for z0, z1, foot in zones(level):
            # on LOD3 the dark tile behind the fascia is left to the wall's
            dark = strip and not (far(level) and z1 <= L.FLOORS_Z[0] + EPS)
            stair = dark and ST0 - EPS < s0 and s1 < ST1 + EPS
            if stair and not cut(level) and foot in L.FLOORS_Z:
                # the glazed stair, flat: up to its head, dark tile over it
                k, zh = L.FLOORS_Z.index(foot), min(z1, L.STAIR_HEAD)
                parts = [(z0, zh, uv_stair(fr, k))]
                if zh < z1 - EPS:
                    parts.append((zh, z1, patch("accent")))
            else:
                tiled = dark and foot not in (None, "cope")
                parts = [(z0, z1, uv_wall(fr, foot) if not tiled else
                          patch("accent") if far(level) else uv_accent(fr, foot, s0))]
            for a, b, fn in parts:
                here = [(r, f) for r, f in flush
                        if r[0] > s0 - EPS and r[1] < s1 + EPS and r[2] > a - EPS and r[3] < b + EPS]
                outline, holes = strip_outline(name, level, s0, s1, a, b, [r for r, _f in here])
                SB.fill_region(B, fr, outline, holes, fn, quad=True)
                for r, f in here:
                    B.face([fr.P(s, z) for s, z in rect_poly(r)], f)


def strip_outline(name, level, s0, s1, a, b, rects):
    """A zone's outline and holes on the strip s0..s1. On a flat tier the
    front's ribbons end on the dark tile and the stair's head stands beside
    it: a ribbon that ends on the strip's edge notches the outline, and the
    strip across the edge carries its corners."""
    def side(s, up):
        zs = set()
        if name == "front" and not cut(level):
            if min(abs(s - AC0), abs(s - AC1)) < EPS:
                zs = {z + h for z in L.FLOORS_Z for h in (L.SILL, L.HEAD)}
            elif min(abs(s - ST0), abs(s - ST1)) < EPS:
                zs = {L.STAIR_HEAD}
        pts = [(s, z) for z in sorted(zs) if a + EPS < z < b - EPS]
        for r in rects:
            other = r[0] if abs(r[1] - s) < EPS else r[1] if abs(r[0] - s) < EPS else None
            if other is not None:
                k = next(i for i, p in enumerate(pts) if abs(p[1] - r[2]) < EPS)
                pts[k + 1:k + 1] = [(other, r[2]), (other, r[3])]
        return pts if up else pts[::-1]
    outline = [(s0, a), (s1, a)] + side(s1, True) + [(s1, b), (s0, b)] + side(s0, False)
    holes = [rect_poly(r) for r in rects if r[0] > s0 + EPS and r[1] < s1 - EPS]
    return outline, holes


def ring_of(x, y):
    return [(-x, -y), (x, -y), (x, y), (-x, y)]


def uv_plan(co):
    return L.plan_px(co.x, co.y)


def outline_ring():
    """The walls' plan outline, with the front's strips as corners on it."""
    pts = []
    for name in ("front", "right", "rear", "left"):
        fr = WALLS[name]
        pts += [fr.P(s0, 0.0)[:2] for s0, _s1, _d in segments(name)]
    return pts


def body(level):
    """The walls, the parapet's top and inside, the deck and the ground
    face, one closed solid."""
    B = Builder()
    for name in WALLS:
        build_wall(B, name, level)
    outer, inner = outline_ring(), ring_of(HX - L.PARAPET, HY - L.PARAPET)
    top = L.Z_TOP if far(level) else L.Z_WALL
    SB.fill_planar(B, [outer, list(reversed(inner))], lambda x, y: (x, y, top), patch("cope"))
    for p, q in SB.edges(inner):
        B.face([q + (L.Z_DECK,), p + (L.Z_DECK,), p + (top,), q + (top,)],
               patch("upstand"))
    B.face([p + (L.Z_DECK,) for p in inner], uv_plan)
    SB.fill_planar(B, [outer], lambda x, y: (x, y, 0.0), patch("blank"))
    return B


# =============================================================== openings
def cutter(fr, rect, depth, back, reveal, sill, scuts=(), zcuts=(), foot=None):
    """The solid an opening is cut out with: *rect* (s0, s1, z0, z1) on wall
    *fr*, *depth* into it and a little out in front. back(a, za) maps the
    closing face's cell from (a, za); the closing face is split at *scuts*
    and *zcuts*. *foot*, if given, maps the floor's cell from a (a slab),
    else the floor is the *sill* patch."""
    s0, s1, z0, z1 = rect
    out = 0.3
    ss, zs = [s0] + list(scuts) + [s1], [z0] + list(zcuts) + [z1]
    B = Builder()

    def face(pts, fn):
        B.face([fr.P(s, z, o) for s, z, o in pts], fn)
    for a, b in zip(ss, ss[1:]):
        for za, zb in zip(zs, zs[1:]):
            face([(a, za, -depth), (b, za, -depth), (b, zb, -depth), (a, zb, -depth)],
                 back(a, za))
        face([(a, z0, out), (b, z0, out), (b, z0, -depth), (a, z0, -depth)],
             foot(a) if foot else patch(sill))
        face([(a, z1, -depth), (b, z1, -depth), (b, z1, out), (a, z1, out)], patch(reveal[1]))
    for s in (s0, s1):
        face([(s, z0, out)] + [(s, z, -depth) for z in zs] + [(s, z1, out)], patch(reveal[0]))
    face([(s, z0, out) for s in ss] + [(s, z1, out) for s in reversed(ss)], patch("blank"))
    bmesh.ops.recalc_face_normals(B.bm, faces=B.bm.faces[:])
    return B


SET_CUTS = [k * BAY for k in (1, 2)] + [ST1 + k * BAY for k in (0, 1, 2, 3)]
SET_RECT = L.SET_S + (DF.T, L.SET_H)


def bay_start(a):
    """The bay line the set-back front's cell from *a* belongs to."""
    return max([0.0] + [s for s in SET_CUTS if s <= a + EPS])


def setback(level):
    """The ground floor's glazing, SET_D back for the whole front between
    the corner piers, on its slab: a bay of glazing to a bay, the entrance
    under the stair."""
    def back(a, _z):
        s = bay_start(a)
        k = ([0.0] + SET_CUTS).index(s)
        x, y, _w, _h = L.ENTRANCE if k == 2 else (L.GB1, L.GB2)[k % 2]
        return lambda co: (x + (FRONT.s_of(co) - s) * PPM, y + co.z * PPM)

    def foot(a):
        if far(level):                      # one bay's slab stretched along the front
            x, y, w, _h = L.FLOORS["bay"].rect
            return lambda co: (x + FRONT.s_of(co) / FRONT.L * w,
                               y + (co.z - FRONT.out_of(co)) * PPM)
        s = bay_start(a)
        return DF.uv(FRONT, L.FLOORS["stair" if abs(s - ST0) < EPS else "bay"], s)
    return cutter(FRONT, SET_RECT, L.SET_D, back, ("frame", "soffit"), None, SET_CUTS, foot=foot)


SERVICE_RECT = (SERVICE_S - L.SD_W / 2.0, SERVICE_S + L.SD_W / 2.0, DF.T, L.SD_H)


def service_door():
    x, y, _w, _h = L.SERVICE
    s0 = SERVICE_RECT[0]
    return cutter(REAR, SERVICE_RECT, L.SD_D,
                  lambda a, z: (lambda co: (x + (REAR.s_of(co) - s0) * PPM, y + co.z * PPM)),
                  ("reveal", "reveal"), None, foot=lambda a: DF.uv(REAR, L.FLOORS["service"], s0))


def cutters(level):
    out = [setback(level), service_door()]
    if not cut(level):
        return out
    out.append(cutter(FRONT, (ST0, ST1, L.FLOORS_Z[0], L.STAIR_HEAD), L.STAIR_D,
                      lambda a, z: uv_stair(FRONT, L.FLOORS_Z.index(z)),
                      ("stair_reveal", "stair_reveal"), "fascia", zcuts=L.FLOORS_Z[1:]))
    for name, fr in WALLS.items():
        for w in WINDOWS[name]:
            out.append(cutter(fr, win_rect(w), L.WIN_D, lambda a, z, fr=fr, w=w: uv_window(fr, w),
                              ("reveal", "reveal"), "sill"))
    return out


# =============================================================== the front
PIERS = [BAY, 2 * BAY, ST1, ST1 + BAY, ST1 + 2 * BAY, ST1 + 3 * BAY]
PIERS = [s for s in PIERS if s < 2 * HX - EPS]
PIER_W, PIER_D, PIER_IN = 0.5, 0.4, 0.04


def pier(s):
    """A free-standing pier on a bay line, its face just behind the wall's,
    in the wall's own plinth and tile, its strings in line with the corner's."""
    x0, x1 = s - HX - PIER_W / 2.0, s - HX + PIER_W / 2.0
    y0 = -HY + PIER_IN
    ring = [(x0, y0), (x1, y0), (x1, y0 + PIER_D), (x0, y0 + PIER_D)]
    B = Builder()
    for z0, z1, foot in ((0.01, L.Z_PLINTH, None), (L.Z_PLINTH, L.SET_H + SUNK, L.Z_PLINTH)):
        run = 0.0
        for p, q in SB.edges(ring):
            fr = Frame(p, q)
            fn = uv_wall(fr, foot)
            # a tile and a bit in from the bay's joint
            du = (0.2 + run) * PPM
            B.face([p + (z0,), q + (z0,), q + (z1,), p + (z1,)],
                   lambda co, fn=fn, du=du: (fn(co)[0] + du, fn(co)[1]))
            run += fr.L
    B.face([p + (L.SET_H + SUNK,) for p in ring], patch("blank"))
    B.face([p + (0.01,) for p in reversed(ring)], patch("blank"))
    return B


def far_pier(s):
    """LOD3's: a box of its own between the slab and the soffit, just behind
    the fascia."""
    x0, x1 = s - HX - PIER_W / 2.0, s - HX + PIER_W / 2.0
    y0, z0, z1 = -HY + SUNK + 0.01, DF.T + GAP, L.SET_H - GAP
    k = 2.55 / (z1 - z0)                    # up to the band under the lintel string
    ring = [(x0, y0), (x1, y0), (x1, y0 + PIER_D), (x0, y0 + PIER_D)]
    sides = [lambda co, fr=Frame(p, q): ((0.2 + fr.s_of(co)) * PPM,
                                         L.WALL_Y0 + (co.z - z0) * k * L.WALL_V)
             for p, q in SB.edges(ring)]
    return SB.prism(Builder(), ring, z0, z1, sides, patch("blank"), patch("blank"))


FASCIA_RETURN = LIGHT


def fascia():
    """The metal band over the ground floor, returned one light round each
    corner."""
    z0, z1 = L.FASCIA_Z
    o, yb = L.FASCIA_OUT, -HY + FASCIA_RETURN
    ring = [(-HX - o, -HY - o), (HX + o, -HY - o), (HX + o, yb), (HX - SUNK, yb),
            (HX - SUNK, -HY + SUNK), (-HX + SUNK, -HY + SUNK), (-HX + SUNK, yb), (-HX - o, yb)]
    B = Builder()
    for k, (p, q) in enumerate(SB.edges(ring)):
        fr = Frame(p, q)
        du = {0: -o, 1: 0.0, 7: BAY - FASCIA_RETURN - o}.get(k)
        fn = patch("fascia") if du is None else (lambda co, fr=fr, du=du: (
            (fr.s_of(co) + du) * PPM, L.FAS_Y0 + (co.z - z0) * L.FAS_V))
        B.face([p + (z0,), q + (z0,), q + (z1,), p + (z1,)], fn)
    SB.fill_planar(B, [ring], lambda x, y: (x, y, z1), patch("canopy"))
    SB.fill_planar(B, [ring], lambda x, y: (x, y, z0), patch("fascia"))
    return B


CANOPY_X = (L.STAIR_X - 1.5, L.STAIR_X + 1.5)
CANOPY_OUT = 0.24               # past the wall's face: the plan's limit


def canopy(level):
    """A thin metal canopy from the entrance's glazing out past the piers;
    on LOD3 only its edge in front of them, which touches nothing."""
    z0, z1 = L.CANOPY_Z
    e = patch("canopy_edge")
    return SB.box(Builder(), *CANOPY_X, -HY - CANOPY_OUT, 
                  -HY + (PIER_IN - 0.02 if far(level) else L.SET_D + SUNK), z0, z1,
                  [e, e, patch("blank"), e], patch("canopy"), patch("soffit"))


def coping():
    """The thin metal coping: a ring over the parapet, just proud of the
    tile, flush with the parapet's inside."""
    z0, z1 = L.Z_TOP - L.COPE_H, L.Z_TOP
    outer, inner = ring_of(HX + L.COPE_OUT, HY + L.COPE_OUT), \
        ring_of(HX - L.PARAPET, HY - L.PARAPET)
    B = Builder()
    for p, q in SB.edges(outer):
        fr = Frame(p, q)
        B.face([p + (z0,), q + (z0,), q + (z1,), p + (z1,)],
               lambda co, fr=fr: (fr.s_of(co) * PPM, L.COPE_Y0 + (co.z - z0) * L.COPE_PX / L.COPE_H))
    for p, q in SB.edges(inner):
        B.face([q + (z0,), p + (z0,), p + (z1,), q + (z1,)], patch("upstand"))
    for (p, q), (r, s) in zip(SB.edges(outer), SB.edges(inner)):
        B.face([p + (z1,), q + (z1,), s + (z1,), r + (z1,)], patch("cope"))
        B.face([q + (z0,), p + (z0,), r + (z0,), s + (z0,)], patch("cope"))
    return B


# =============================================================== the rear
UNITS_X = (0.1, 0.1 - L.UNIT_GAP)


def yard_unit(x, level):
    """A cooling unit on its concrete pad against the rear wall."""
    w, d, h = L.UNIT
    pad = 0.12 if small_kept(level) else 0.0
    x0, x1, y0 = x - w / 2.0, x + w / 2.0, HY + (0.10 if small_kept(level) else -SUNK)
    fx, fy, _w, _h = L.UNIT_F
    u = patch("unit")
    front = lambda co: (fx + (x1 - co.x) * PPM, fy + (co.z - 0.12) * PPM)     # noqa: E731
    out = [SB.box(Builder(), x0, x1, y0, HY + 0.10 + d, max(0.0, pad - 0.01), 0.12 + h,
                  [u, u, front, u], u, patch("dark"))]
    if pad:
        g = patch("conc")
        out.append(SB.box(Builder(), x0 - 0.08, x1 + 0.08, HY - SUNK, HY + 0.18 + d, 0.0, pad,
                          g, g, patch("blank")))
    return out


def far_units():
    """LOD3's: the pair as one box clear of the wall and the ground, the
    two units and the gap between them painted small."""
    w, d, h = L.UNIT
    x0, x1 = min(UNITS_X) - w / 2.0, max(UNITS_X) + w / 2.0
    fx, fy, fw, fh = L.FAR_UNITS
    u = patch("unit")
    return SB.box(Builder(), x0, x1, HY + 0.10, HY + 0.10 + d, 0.02, 0.12 + h,
                  [u, u, lambda co: (fx + (x1 - co.x) / (x1 - x0) * fw,
                                     fy + max(0.0, co.z - 0.12) / h * fh), u], u, patch("dark"))


# =============================================================== the roof
def plant_room(level):
    """The plant room: profiled sheet, louvres and a door painted in it, a
    plain cap."""
    x0, x1, y0, y1 = L.PLANT
    zb, zt = L.Z_DECK - SUNK, L.PLANT_Z - 0.14
    ring = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    lz = L.Z_DECK + 1.15
    B = Builder()
    for k, (p, q) in enumerate(SB.edges(ring)):
        fr = Frame(p, q)
        n = (2, 1, 2, 0)[k]
        gap = (fr.L - n * L.LV_W) / (n + 1)
        items = [((s, s + L.LV_W, lz, lz + L.LV_H), L.LOUVRE, L.RPPM)
                 for s in (gap + j * (L.LV_W + gap) for j in range(n))]
        if k == 3:                              # its door, toward the ladder
            items = [((1.0, 1.0 + L.SD_W, L.Z_DECK, L.Z_DECK + L.SD_H), L.SERVICE, PPM)]
            zf = L.Z_DECK
        else:
            zf = zb
        x, y, _w, _h = L.SHEET
        sheet = lambda co, fr=fr: (x + fr.s_of(co) * L.SPPM,                    # noqa: E731
                                   y + max(0.0, co.z - L.Z_DECK) * L.SPPM)
        if k == 3:
            B.face([p + (zb,), q + (zb,), q + (zf,), fr.P(1.0 + L.SD_W, zf), fr.P(1.0, zf),
                    p + (zf,)], sheet)
            outline = [(0.0, zf)] + [(1.0, zf), (1.0, zf + L.SD_H), (1.0 + L.SD_W, zf + L.SD_H),
                                     (1.0 + L.SD_W, zf)] + [(fr.L, zf), (fr.L, zt), (0.0, zt)]
            SB.fill_region(B, fr, outline, [], sheet)
        else:
            nb = [(0.0, zb), (fr.L, zb)]
            # the door's side splits its two corners at the deck
            nb += [(fr.L, L.Z_DECK)] if k == 2 else []
            nb += [(fr.L, zt), (0.0, zt)] + ([(0.0, L.Z_DECK)] if k == 0 else [])
            SB.fill_region(B, fr, nb, [rect_poly(r) for r, _q, _p in items], sheet)
        for r, (rx, ry, _w, _h), ppm in items:
            B.face([fr.P(s, z) for s, z in rect_poly(r)],
                   lambda co, fr=fr, r=r, rx=rx, ry=ry, ppm=ppm: (
                       rx + (fr.s_of(co) - r[0]) * ppm, ry + (co.z - r[2]) * ppm))
    B.face([p + (zb,) for p in reversed(ring)], patch("blank"))
    B.face([p + (zt,) for p in ring], patch("blank"))
    o = 0.05
    c = patch("cope")
    cap = SB.box(Builder(), x0 - o, x1 + o, y0 - o, y1 + o, zt - 0.02, L.PLANT_Z, c,
                 patch("felt"), c)
    return [B, cap]


def far_plant_room():
    """LOD3's: one plain box clear of the deck, the front's two louvres
    painted in it."""
    x0, x1, y0, y1 = L.PLANT
    x, y, _w, _h = L.SHEET
    lx, ly, _w, _h = L.LOUVRE
    zb, zt, lz = L.Z_DECK + GAP, L.PLANT_Z, L.Z_DECK + 1.15
    ring = [(x0 - 0.05, y0 - 0.05), (x1 + 0.05, y0 - 0.05), (x1 + 0.05, y1 + 0.05),
            (x0 - 0.05, y1 + 0.05)]
    B = Builder()
    for k, (p, q) in enumerate(SB.edges(ring)):
        fr = Frame(p, q)
        gap = (fr.L - 2 * L.LV_W) / 3.0
        rects = [(s, s + L.LV_W, lz, lz + L.LV_H) for s in (gap, 2 * gap + L.LV_W)] if k == 0 else []
        SB.fill_region(B, fr, rect_poly((0.0, fr.L, zb, zt)), [rect_poly(r) for r in rects],
                       lambda co, fr=fr: (x + fr.s_of(co) * L.SPPM * 9.6 / 9.7,
                                          y + (co.z - L.Z_DECK) * L.SPPM), quad=True)
        for r in rects:
            B.face([fr.P(s, z) for s, z in rect_poly(r)], lambda co, fr=fr, r=r: (
                lx + (fr.s_of(co) - r[0]) * L.RPPM, ly + (co.z - r[2]) * L.RPPM))
    B.face([p + (zb,) for p in reversed(ring)], patch("blank"))
    B.face([p + (zt,) for p in ring], patch("felt"))
    return B


def uv_side(rect, z0, ppm):
    x, y, _w, _h = rect

    def mk(p, q):
        fr = Frame(p, q)
        return lambda co: (x + fr.s_of(co) * ppm, y + (co.z - z0) * ppm)
    return mk


def uv_top(rect, cx, cy, ppm):
    x, y, w, h = rect
    return lambda co: (x + w / 2.0 + (co.x - cx) * ppm, y + h / 2.0 + (co.y - cy) * ppm)


def boxed(cx, cy, w, d, z0, z1, long_, end, top, bottom="dark"):
    ring = [(cx - w / 2, cy - d / 2), (cx + w / 2, cy - d / 2), (cx + w / 2, cy + d / 2),
            (cx - w / 2, cy + d / 2)]
    sides = [(long_ if k % 2 == 0 else end)(p, q) for k, (p, q) in enumerate(SB.edges(ring))]
    return SB.prism(Builder(), ring, z0, z1, sides, top, patch(bottom))


def cooler(level):
    cx, cy = L.COOLER
    w, d, h = L.CD
    lift = 0.2 if small_kept(level) else (GAP if level == 3 else -SUNK)
    z = L.Z_DECK
    out = [boxed(cx, cy, w, d, z + lift, z + h, uv_side(L.COND_S, z, L.RPPM),
                 uv_side(L.COND_E, z, L.RPPM), uv_top(L.COND_T, cx, cy, L.RPPM))]
    if small_kept(level):
        g = patch("dark")
        for xx in (cx - 0.7, cx + 0.7):
            out.append(SB.box(Builder(), xx - 0.06, xx + 0.06, cy - d / 2 + 0.06, cy + d / 2 - 0.06,
                              z - SUNK, z + lift + 0.02, g, g, g))
    return out


def exhaust(cx, cy, level):
    z, w = L.Z_DECK, L.EXH_W
    side = uv_side(L.EXH_S, z, L.RPPM)
    return boxed(cx, cy, w, w, z + (GAP if level == 3 else -SUNK), z + L.EXH_H, side, side,
                 uv_top(L.EXH_T, cx, cy, L.RPPM))


def fan(cx, cy, n):
    """A round roof fan: its drum and the wider cap over it."""
    x, y, w, _h = L.FAN_S
    z0, z1 = L.Z_DECK - SUNK, L.Z_DECK + L.FAN_H
    drum = SB.circle(cx, cy, L.FAN_R, n)
    cap = SB.circle(cx, cy, L.FAN_CAP_R, n)

    def around(k, p, q):
        fr = Frame(p, q)
        return lambda co: (x + (k + fr.s_of(co) / fr.L) * w / n, y + (co.z - L.Z_DECK) * L.RPPM)
    return [SB.prism(Builder(), drum, z0, z1,
                     [around(k, p, q) for k, (p, q) in enumerate(SB.edges(drum))],
                     patch("galv"), patch("blank")),
            SB.prism(Builder(), cap, z1 - 0.04, z1 + 0.14, patch("galv"),
                     uv_top(L.FAN_T, cx, cy, L.RPPM), patch("dark"))]


# ----------------------------------------------------------------- the kit
# The wall ladder and its cage at the rear's left-hand corner, on the one pier
# of that wall wide enough, away from the entrance and the street.
EAVE = RS.Eave((HX, HY), (-HX, HY), L.Z_TOP - L.COPE_H, L.COPE_OUT, L.Z_TOP, 0.0)
WALL_LADDER = RS.WallLadder(EAVE, 2 * HX - LIGHT, lean=True)
CAGE = RS.Cage(WALL_LADDER)
PAINT = RS.Paint(L.ATLAS, strip=L.PIPE_STRIP)


def kit(level):
    """roof_safety's tiers with extents: the bare rails and the cage's back
    strap, which set the plan's rear extent, stay on LOD3."""
    return RS.solids([WALL_LADDER, CAGE], level, PAINT, extents=True)


# =============================================================== assembly
def build_lod(level):
    base = difference(to_object(body(level), "tmp_body"),
                      [to_object(B, "tmp_cut%d" % i) for i, B in enumerate(cutters(level))],
                      snap=asset_build.SNAP)
    solids = [fascia()]
    plant = cooler(level) + [exhaust(x, y, level) for x, y in L.EXHAUSTS]
    if level < 3:
        solids += [coping(), canopy(level)] + [pier(s) for s in PIERS]
        for x in UNITS_X:
            solids += yard_unit(x, level)
        solids += plant_room(level) + plant
        for x, y in L.FANS:
            solids += fan(x, y, fan_sides(level))
        plant = []
    else:
        plant += [far_plant_room(), far_units(), canopy(level)] + [far_pier(s) for s in PIERS]
    obj = union(base, [to_object(B, "tmp_%d" % i) for i, B in enumerate(solids)],
                snap=asset_build.SNAP)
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
    RS.append(obj, kit(level) + [(B, "loose") for B in plant], check=True)
    return obj


# ================================================================= checks
def check_layout():
    """Numbers that have to agree before any geometry is worth looking at."""
    bad = []
    rects = {name: [("window",) + win_rect(w) for w in ws] for name, ws in WINDOWS.items()}
    rects["front"] += [("stair", ST0, ST1, L.FLOORS_Z[0], L.STAIR_HEAD), ("sign",) + SIGN_RECT,
                       ("set-back front",) + SET_RECT]
    rects["rear"].append(("service door",) + SERVICE_RECT)
    for name, items in rects.items():
        for i, a in enumerate(items):
            if a[0] in ("window", "service door") and (a[1] < 0.9 or a[2] > WALLS[name].L - 0.9):
                bad.append("%s: a %s is within 0.9 m of a corner" % (name, a[0]))
            for b in items[i + 1:]:
                if SB.overlap(a[1:], b[1:], 0.25):
                    bad.append("%s: the %s and the %s are within 0.25 m" % (name, a[0], b[0]))
    for z0, z1 in zip(L.FLOORS_Z, L.FLOORS_Z[1:] + (L.Z_DECK,)):
        if abs(z1 - z0 - L.STOREY) > EPS:
            bad.append("an upper storey is not %.1f m" % L.STOREY)
    if L.Z_PLINTH + L.SILL > 1.4:
        bad.append("the ground floor's sills are over 1.4 m")
    if not 2.0 <= L.LEAF_H <= 2.4 or not 2.0 <= L.SD_H - L.SD_FRAME <= 2.4:
        bad.append("a leaf is outside 2.0-2.4 m")
    if L.CANOPY_Z[0] - L.LEAF_H < 0.3:
        bad.append("the entrance has no transom light under the canopy")
    if ST1 - ST0 - PIER_W < 2 * L.LEAF_W:
        bad.append("the piers stand in front of the entrance's leaves")
    bad += DF.problems(L.FLOORS["service"], "the service door", (SERVICE_RECT[0], SERVICE_RECT[1],
                                                                0.0, SERVICE_RECT[3]), L.SD_D)
    bad += DF.problems(L.FLOORS["stair"], "the entrance", (ST0, ST1, 0.0, L.SET_H), L.SET_D)
    bad += DF.problems(L.FLOORS["bay"], "a set-back bay", (0.0, BAY, 0.0, L.SET_H), L.SET_D)
    # the roof: every piece clear of the parapet, the others and the outlets
    x0, x1, y0, y1 = L.PLANT
    pieces = [((x0 + x1) / 2, (y0 + y1) / 2, (x1 - x0) / 2, (y1 - y0) / 2, "plant room"),
              L.COOLER + (L.CD[0] / 2, L.CD[1] / 2, "cooling unit")]
    pieces += [p + (L.EXH_W / 2, L.EXH_W / 2, "exhaust") for p in L.EXHAUSTS]
    pieces += [p + (L.FAN_CAP_R, L.FAN_CAP_R, "fan") for p in L.FANS]
    for i, (x, y, rx, ry, what) in enumerate(pieces):
        if abs(x) + rx > HX - 1.2 or abs(y) + ry > HY - 1.2:
            bad.append("the %s at (%.1f, %.1f) crowds the parapet" % (what, x, y))
        for qx, qy, qrx, qry, other in pieces[i + 1:]:
            if abs(x - qx) < rx + qrx + 0.5 and abs(y - qy) < ry + qry + 0.5:
                bad.append("the %s at (%.1f, %.1f) crowds the %s" % (what, x, y, other))
        for ox, oy in L.OUTLETS:
            if abs(x - ox) < rx + 0.3 and abs(y - oy) < ry + 0.3:
                bad.append("the %s at (%.1f, %.1f) stands on an outlet" % (what, x, y))
    # the rear: the ladder and the yard units clear of the openings
    avoid = [(k, s0, s1) for k, s0, s1, _a, _b in rects["rear"]]
    avoid += [("yard unit", HX - x - 0.6, HX - x + 0.6) for x in UNITS_X]
    bad += RS.problems(WALL_LADDER, "the wall ladder", avoid)
    bad += RS.problems(CAGE, "the ladder's cage", avoid)
    for x in UNITS_X:
        s = HX - x
        for k, s0, s1, za, _zb in rects["rear"]:
            if za < 1.0 + L.Z_PLINTH and s0 - 0.6 < s < s1 + 0.6:
                bad.append("the yard unit at %.1f stands before the %s" % (x, k))
    depth = (HY + CAGE.o + RS.CAGE_R + 0.05) + HY + CANOPY_OUT
    if depth > 15.5 or 2 * (HX + L.FASCIA_OUT) > 25.0:
        bad.append("the plan is %.2f m deep, over 15.5" % depth)
    return bad


def build_all():
    """Build every tier; the tier bookkeeping is asset_build's."""
    return BUILD.build_all(check_layout, build_lod)


# ================================================================== facts
def facts():
    """The geometry facts sidecar's per-asset half (scripts/model_facts.py),
    in the build frame. The footprint is the outer wall faces, 24.0 x 14.4 m,
    the set-back front counted to the piers' line; the fascia, the canopy, the
    yard units and the caged ladder stand outside it. Four storeys, the
    ground one without the 0.9 m in front of its glazing. The plant room is
    machinery, not an occupied floor."""
    area = 4 * HX * HY
    ground = area - (L.SET_S[1] - L.SET_S[0]) * L.SET_D
    door = model_facts.wall_door
    return {
        "hero": False,
        "dwellings": 0,
        "footprint": ring_of(HX, HY),
        "storeys": [(0.0, ground)] + [(z, area) for z in L.FLOORS_Z],
        "doors": [
            door("entrance", "entrance", (-HX, -HY), (HX, -HY), (ST0 + ST1) / 2.0, 0.0,
                 2 * L.LEAF_W, L.LEAF_H, main=True),
            door("service", "service", (HX, HY), (-HX, HY), SERVICE_S, 0.0,
                 L.SD_W - 2 * L.SD_FRAME, L.SD_H - L.SD_FRAME)],
    }


# =============================================================== previews
def render_views(out_dir, level=0, res=(1400, 1000)):
    """The six working views, an aerial off the rear corner and eye views at
    the entrance, the rear and from the street. Not committed."""
    return SB.render_views(BUILD, out_dir, level, res, distance=60.0, views=(
        SB.AERIAL, SB.AERIAL_REAR,
        SB.look("eye_entrance", (1.5, -17.0, 1.7), (L.STAIR_X, -HY, 2.4)),
        SB.look("eye_rear", (-14.0, 24.0, 1.7), (-2.5, HY, 4.0)),
        SB.look("sign", (14.0, -30.0, 1.7), (7.0, -HY, 11.0), lens=60.0),
        SB.look("street", (22.0, -36.0, 1.7), (0.0, 0.0, 6.6))),
        figures=[(L.STAIR_X + 1.6, -HY - 1.2), (SERVICE_X - 1.2, HY + 1.0)])


if __name__ == "__main__":
    BUILD.main(build_all, facts)
