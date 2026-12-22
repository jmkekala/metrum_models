# SPDX-License-Identifier: GPL-3.0-or-later

"""Deterministic rebuild of huoltamo_tasakatto_pesuhalli, all four LOD tiers.

    python3 facade_atlas.py export                 # the textures, first
    blender --background source.blend --python build.py

A small Finnish roadside filling station (*huoltamo*) of the late 1970s and
80s: a flat-roofed shop and cafe with a glazed front that turns its corner,
a taller one-bay wash hall at its left end, and in front of them a thin flat
canopy on four columns over two pump islands. The station's three lanes and
the way to the wash door are open: check_lanes() holds every tier to the
boxes facts() states.

The hall, the shop, the shop's roof slab with its overhanging fascia, the
chimney, the roof's vents and the wall ladder are one closed solid. The
canopy, its columns, the islands and what stands on them are a second, clear
of the first. The gas cage, the air and water cabinet and the hoses are
closed solids that touch nothing. On LOD3 every part is a solid of its own a
hair clear of the next, which costs less than the joins. Every number shared
with the atlas comes from facade_atlas.py.
"""

import functools
import importlib
import math
import os
import sys

import bmesh
import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import facade_atlas as L  # noqa: E402
importlib.reload(L)       # an interactive session must not keep a stale layout

sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "scripts"))
import asset_build  # noqa: E402
import door_floor as DF  # noqa: E402
import model_facts  # noqa: E402
import roof_safety as RS  # noqa: E402
import shell_build as SB  # noqa: E402
from asset_build import to_object, union  # noqa: E402
from shell_build import InwardFrame, overlap, rect_poly  # noqa: E402

asset_build.check_toolchain()
BUILD = asset_build.Asset(L.ASSET, HERE, L.VARIANTS, L.DEFAULT_VARIANT, tint=L.LIT_FACTOR)
Builder = functools.partial(SB.Builder, L.ATLAS)
PPM = L.PPM
EPS = 1e-6
GAP = 0.02                       # what stands clear of what
SUNK = 0.05                      # what is unioned runs this far in
FLAT_FROM = 3                    # from here openings lie flush and parts stand apart

# -------------------------------------------------- plan, build frame (front -Y)
HALL = (-9.0, -3.0, 3.25, 13.25)
SHOP = (-3.0, 7.0, 3.25, 11.25)
CANOPY = (-5.0, 9.0, -13.25, -0.25)
MID_Y = (CANOPY[2] + CANOPY[3]) / 2.0            # -6.75, where its two halves mirror
SLAB = (SHOP[0], SHOP[1] + L.FAS_OUT, SHOP[2] - L.FAS_OUT, SHOP[3] + L.FAS_OUT)
FOOTPRINT = [(-9.0, 3.25), (7.0, 3.25), (7.0, 11.25), (-3.0, 11.25), (-3.0, 13.25), (-9.0, 13.25)]
SHOP_DECK, HALL_DECK, CAN_DECK = 3.45, 4.42, 4.53

ISLANDS = [(-2.0, 6.0, y - 0.5, y + 0.5) for y in (-3.25, -10.25)]
COL_W = 0.25

FRONT_X = -2.45                  # the shop front's left end
DOOR_X = FRONT_X + L.DOOR_S + L.DOOR_FRAME / 2.0         # 0.5
RETURN_S = 0.20                  # the corner post
WASH_X = -6.0
SIGNS_X = {"huoltamo": 2.0, "kahvio": 2.0, "pesu": -7.0}      # their centres
CABINET_X = -2.725
CAGE_X, CAGE_Y = 5.9, SHOP[2] - GAP - L.CAGE[1] / 2.0

EAVE = RS.Eave((SHOP[1], SHOP[3]), (SHOP[0], SHOP[3]), L.SHOP_FAS[0], L.FAS_OUT, L.SHOP_FAS[1], 0.0)
LADDER = RS.WallLadder(EAVE, 7.5)

# doors and windows by wall: (id, region, s of the centre)
SHOP_WALLS = {"front": ((SHOP[0], SHOP[2]), (SHOP[1], SHOP[2])),
              "right": ((SHOP[1], SHOP[2]), (SHOP[1], SHOP[3])),
              "rear": ((SHOP[1], SHOP[3]), (SHOP[0], SHOP[3]))}
SHOP_ITEMS = {"right": [("wc", "service", 4.75), (None, "window", 6.70)],
              "rear": [("service", "service", 2.0), (None, "window", 4.70)]}
SIZES = {"service": L.SERVICE, "window": L.WINDOW, "wash": L.WASH}
DEPTHS = {"service": L.SERVICE_D, "window": L.WINDOW_D, "wash": L.WASH_D}

# the open ways, build frame: (id, mouth, direction, width, length, through)
LANES = [("lane_shop", (9.0, -0.5), (-1.0, 0.0), 4.5, 18.0, True),
         ("lane_middle", (9.0, -6.75), (-1.0, 0.0), 6.0, 18.0, True),
         ("lane_street", (9.0, -12.0), (-1.0, 0.0), 2.5, 18.0, True),
         ("wash_bay", (-6.0, -13.25), (0.0, 1.0), 3.0, 16.5, False)]
LANE_CLEAR = L.CAN_Z[0]


# ================================================================ UV mappings
def patch(name):
    return SB.uv_patch(L.PATCHES[name])


def uv_wall(fr):
    """Brick by position, so the hall's front runs on into the shop's; a
    reveal's depth counts on along U and shows brick returns."""
    return lambda co: ((co.x * fr.t.x + co.y * fr.t.y + 16.0 - fr.out_of(co)) * PPM,
                       L.WALL_Y0 + co.z * PPM)


def uv_band(name, z0, off=0.0):
    """A fascia band on a wall frame, its joints on whole metres of
    position plus *off*."""
    y0 = L.FAS_BANDS[name][0]
    return lambda fr: (lambda co: ((co.x * fr.t.x + co.y * fr.t.y + 16.0 + off) * PPM,
                                   y0 + (co.z - z0) * PPM))


def uv_plan(name, x0, y0, ppm):
    x, y, _w, _h = L.R[name]
    return lambda co: (x + (co.x - x0) * ppm, y + (co.y - y0) * ppm)


def uv_half(name, ppm):
    """Half the canopy in plan, V from either long edge in to the middle."""
    x, y, _w, _h = L.R[name]

    def f(near):
        return lambda co: (x + (co.x - CANOPY[0]) * ppm, y + (
            co.y - CANOPY[2] if near else CANOPY[3] - co.y) * ppm)
    return f


def uv_face(name, ppm, a0, axis, sgn=1.0, z0=0.0):
    """A region on an upright face: U along *axis* from a0, V up from z0."""
    x, y, _w, _h = L.R[name]
    return lambda co: (x + sgn * ((co.x if axis == "x" else co.y) - a0) * ppm,
                       y + (co.z - z0) * ppm)


# ====================================================================== walls
def item_rect(kind, s):
    w, h = SIZES[kind]
    z = L.WINDOW_SILL if kind == "window" else 0.0
    return (s - w / 2.0, s + w / 2.0, z, z + h)


def wall(B, fr, z1, items, flat, end=None):
    """One wall in brick from the ground to z1 with its doors and windows;
    *end* replaces its outline's last corner, the top at s = 0."""
    foot, holes = [(0.0, 0.0)], []
    for _id, kind, s in items:
        r = item_rect(kind, s)
        fn = SB.uv_region(fr, L.R[kind], r[0], r[2], PPM)
        if flat:
            B.face([fr.P(*p) for p in rect_poly(r)], fn)
        if kind == "window":
            if not flat:
                SB.recess(B, fr, rect_poly(r), 0.0, DEPTHS[kind], fn,
                          [patch("sill")] + [uv_wall(fr)] * 3)
            holes.append(rect_poly(r))
        elif flat:
            foot += [(r[0], 0.0), (r[0], r[3]), (r[1], r[3]), (r[1], 0.0)]
        else:
            cheek = patch("door") if kind == "wash" else uv_wall(fr)
            DF.recess(B, fr, r, 0.0, DEPTHS[kind], fn, [None, cheek, cheek, cheek], L.FLOORS[kind])
            foot += DF.notch(r)
    SB.fill_region(B, fr, foot + [(fr.L, 0.0), (fr.L, z1)] + (end or [(0.0, z1)]), holes,
                   uv_wall(fr))


def framing(B, fr, s0, s1, post, z1):
    """The metal round the glazing: the corner post beside it and the strip
    over it up into the roof slab. *post* is the post's two edges."""
    zf, zh, fn = L.GLASS_FOOT, L.GLASS_HEAD, patch("frame")
    B.face([fr.P(*p) for p in rect_poly(post + (zf, zh))], fn)
    a, b = min(s0, post[0]), max(s1, post[1])
    cuts = [post[1]] if post[0] < s0 else [post[0]]
    B.face([fr.P(a, zh)] + [fr.P(c, zh) for c in cuts] + [fr.P(b, zh), fr.P(b, z1), fr.P(a, z1)], fn)


def shop_front(B, fr, z1, flat):
    """The front: a brick pier by the hall, then glass on a low base to the
    corner post, one recess that comes down to the ground at the door."""
    f0, d0 = fr.s_at(FRONT_X), fr.s_at(FRONT_X + L.DOOR_S)
    f1, d1 = f0 + L.FRONT_L, d0 + L.DOOR_FRAME
    zf, zh, t = L.GLASS_FOOT, L.GLASS_HEAD, 0.0 if flat else DF.T
    uv, brick = SB.uv_region(fr, L.R["front"], f0, 0.0, PPM), uv_wall(fr)
    poly = [(d0, t), (d1, t), (d1, zf), (f1, zf), (f1, zh), (f0, zh), (f0, zf), (d0, zf)]
    left = [(0.0, 0.0), (d0, 0.0), (d0, t), (d0, zf), (f0, zf), (f0, zh), (f0, z1), (0.0, z1)]
    right = [(d1, 0.0), (fr.L, 0.0), (fr.L, zf), (f1, zf), (d1, zf), (d1, t)]
    for region in (left, right):
        SB.fill_region(B, fr, SB.dedupe(region), [], brick)
    framing(B, fr, f0, f1, (f1, fr.L), z1)
    if flat:
        B.face([fr.P(*p) for p in poly], uv)
        return
    fl = L.FLOORS["entrance"]
    slab, frame, sill = DF.uv(fr, fl, d0), patch("frame"), patch("sill")
    B.face([fr.P(d0, 0.0), fr.P(d1, 0.0), fr.P(d1, t), fr.P(d0, t)], slab)
    SB.recess(B, fr, poly, 0.0, L.GLASS_D, uv,
              [slab, frame, sill, frame, patch("soffit"), frame, sill, frame])


def corner_return(B, fr, z1, flat):
    """The glazing's return: the front's last two lights, mirrored about the
    corner. Returns the brick's outline from the wall's top round under it."""
    r = (RETURN_S, RETURN_S + L.RETURN_L, L.GLASS_FOOT, L.GLASS_HEAD)
    x, y, w, _h = L.R["front"]

    def uv(co):
        return x + w - (fr.s_of(co) - r[0]) * PPM, y + co.z * PPM
    if flat:
        B.face([fr.P(*p) for p in rect_poly(r)], uv)
    else:
        SB.recess(B, fr, rect_poly(r), 0.0, L.GLASS_D, uv,
                  [patch("sill"), patch("frame"), patch("soffit"), patch("frame")])
    framing(B, fr, r[0], r[1], (0.0, r[0]), z1)
    return [(r[1], z1), (r[1], r[3]), (r[1], r[2]), (r[0], r[2]), (0.0, r[2])]


def tray(B, x0, x1, y0, y1, zt, zd, inner, deck):
    """A roof's top: a coping round a deck sunk to *zd*; *inner* is the
    deck's rect."""
    a = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    ix0, ix1, iy0, iy1 = inner
    b = [(ix0, iy0), (ix1, iy0), (ix1, iy1), (ix0, iy1)]
    for k in range(4):
        n = (k + 1) % 4
        B.face([a[k] + (zt,), a[n] + (zt,), b[n] + (zt,), b[k] + (zt,)], patch("cope"))
        B.face([b[k] + (zt,), b[n] + (zt,), b[n] + (zd,), b[k] + (zd,)], patch("upstand"))
    B.face([p + (zd,) for p in b], deck)


def band(B, fr, name, z0, z1, off=0.0, sign=None):
    """A stretch of fascia, its sign a region of its own in it."""
    uv, holes = uv_band(name, z0, off)(fr), []
    if sign:
        w = L.SIGNS[sign][4]
        s = fr.s_at(SIGNS_X[sign]) - w / 2.0
        r = [(s, z0), (s + w, z0), (s + w, z1), (s, z1)]
        B.face([fr.P(*p) for p in r], SB.uv_region(fr, L.R["sign_" + sign], s, z0, PPM))
        for a, b in ((0.0, s), (s + w, fr.L)):
            B.face([fr.P(*p) for p in rect_poly((a, b, z0, z1))], uv)
        return [s, s + w]
    B.face([fr.P(*p) for p in rect_poly((0.0, fr.L, z0, z1))], uv)
    return holes


# ================================================================== the hall
def hall(level):
    flat = level >= FLAT_FROM
    x0, x1, y0, y1 = HALL
    z0, z1 = L.HALL_BAND, L.Z_HALL
    ring = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    B = Builder()
    s0 = s1 = None
    for k, (p, q) in enumerate(SB.edges(ring)):
        fr = InwardFrame(p, q)
        if k == 3 and flat:
            # the whole long side from its own small drawing
            x, y, _w, _h = L.R["far_side"]
            B.face([fr.P(*c) for c in rect_poly((0.0, fr.L, 0.0, z1))],
                   lambda co, fr=fr: (x + fr.s_of(co) * L.FAR_PPM, y + co.z * L.FAR_PPM))
            continue
        items = []
        if k == 0:
            items = [("wash", "wash", fr.s_at(WASH_X))]
        elif k == 3:
            items = [(None, "window", s) for s in L.HALL_WINDOWS]
        wall(B, fr, z0, items, flat)
        cut = band(B, fr, "hall", z0, z1, 0.5, "pesu" if k == 0 else None)
        if cut:
            s0, s1 = cut
    top = uv_plan("hall_top", x0, y0, L.ROOF_PPM)
    e = L.EDGE
    tray(B, x0, x1, y0, y1, z1, HALL_DECK, (x0 + e, x1 - e, y0 + e, y1 - e), top)
    seal(B)
    return B


def seal(B):
    """Close a solid: put every vertex that lies on another face's edge into
    that edge (a sign's corners on the coping), then cap the ground."""
    bm = B.bm
    for _ in range(4):
        rim = [e for e in bm.edges if len(e.link_faces) == 1]
        verts = {v for e in rim for v in e.verts}
        cuts = {}
        for e in rim:
            a, b = e.verts
            d = b.co - a.co
            for v in verts:
                if v in (a, b):
                    continue
                t = (v.co - a.co).dot(d) / d.length_squared
                if 1e-4 < t < 1.0 - 1e-4 and (a.co + d * t - v.co).length < 1e-5:
                    cuts.setdefault(e, []).append((t, v))
        if not cuts:
            break
        for e, on in cuts.items():
            t, v = min(on, key=lambda q: q[0])
            _e, nv = bmesh.utils.edge_split(e, e.verts[0], t)
            nv.co = v.co
        bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=1e-5)
    bm.verts.index_update()
    if any(len(e.link_faces) == 1 for e in bm.edges):
        SB.close_solid(B, patch("blank"), 1)


# ================================================================== the shop
def shop(level):
    """The shop's walls up into its roof slab. Its left end runs into the
    hall, or on LOD3 stands a hair clear of it."""
    flat = level >= FLAT_FROM
    x0 = SHOP[0] + (GAP if flat else -0.1)
    z1 = L.SHOP_FAS[0] + (-GAP if flat else SUNK)
    ring = [(x0, SHOP[2]), (SHOP[1], SHOP[2]), (SHOP[1], SHOP[3]), (x0, SHOP[3])]
    B = Builder()
    for name, (p, q) in zip(("front", "right", "rear", "left"), SB.edges(ring)):
        fr = InwardFrame(p, q)
        if name == "front":
            shop_front(B, fr, z1, flat)
        elif name == "right":
            wall(B, fr, z1, SHOP_ITEMS[name], flat, corner_return(B, fr, z1, flat))
        else:
            wall(B, fr, z1, SHOP_ITEMS.get(name, ()), flat)
    B.face([(x, y, z1) for x, y in ring], patch("blank"))
    seal(B)
    return B


def slab(level):
    """The shop's roof: a slab that overhangs three walls, the fascia on its
    edge with KAHVIO by the entrance, a sunk deck."""
    flat = level >= FLAT_FROM
    x0, x1, y0, y1 = SLAB
    x0 += GAP if flat else -0.1
    z0, z1 = L.SHOP_FAS
    ring = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    B = Builder()
    for k, (p, q) in enumerate(SB.edges(ring)):
        band(B, InwardFrame(p, q), "shop", z0, z1, 0.0, "kahvio" if k == 0 else None)
    top = uv_plan("shop_top", SLAB[0], y0, L.ROOF_PPM)
    e = L.EDGE
    tray(B, x0, x1, y0, y1, z1, SHOP_DECK, (x0 + 0.05, x1 - e, y0 + e, y1 - e), top)
    B.face([(x, y, z0) for x, y in reversed(ring)], patch("soffit"))
    seal(B)
    return B


def roof_things(level):
    """The open brick chimney and the two vents, out of the decks (on LOD3 a
    hair over them)."""
    flat = level >= FLAT_FROM
    out = []
    a0, a1, b0, b1 = L.SHOP_FEET["chimney"]
    zb = SHOP_DECK + (GAP if flat else -SUNK)

    def side(co):
        return ((co.x + co.y + 16.0) * PPM, L.WALL_Y0 + (co.z - SHOP_DECK + 0.6) * PPM)
    B = Builder()
    asset_build.open_stack(B, SLAB[0] + a0, SLAB[0] + a1, SLAB[2] + b0, SLAB[2] + b1, zb, CHIMNEY_TOP,
                           0.17, 1.0, side, patch("rim"), patch("soot"), patch("blank"))
    out.append(B)
    for at, feet, deck in ((SLAB, L.SHOP_FEET["vent"], SHOP_DECK),
                           (HALL, L.HALL_FEET["vent"], HALL_DECK)):
        a0, a1, b0, b1 = feet
        x0, x1, y0, y1 = at[0] + a0, at[0] + a1, at[2] + b0, at[2] + b1
        z = deck + (GAP if flat else -SUNK)
        fx = uv_face("vent", PPM, x0, "x", z0=deck)
        fy = uv_face("vent", PPM, y0, "y", z0=deck)
        out.append(SB.box(Builder(), x0, x1, y0, y1, z, deck + 0.7, [fx, fy, fx, fy], patch("galv"),
                          patch("blank")))
    return out


CHIMNEY_TOP = 5.60


# ================================================================ the canopy
def canopy():
    """The thin slab: one fascia round it with HUOLTAMO toward the street,
    the ribbed soffit with its lights and the felt roof, each drawn once for
    both halves."""
    x0, x1, y0, y1 = CANOPY
    z0, z1 = L.CAN_Z
    B = Builder()
    ring = [(x0, y0), (x1, y0), (x1, MID_Y), (x1, y1), (x0, y1), (x0, MID_Y)]
    for k, (p, q) in enumerate(SB.edges(ring)):
        band(B, InwardFrame(p, q), "canopy", z0, z1, 0.5, "huoltamo" if k == 0 else None)
    soffit, top = uv_half("soffit", L.SOF_PPM), uv_half("can_top", L.CAN_PPM)
    e, zd = L.EDGE, CAN_DECK
    for near, (a, b) in ((True, (y0, MID_Y)), (False, (MID_Y, y1))):
        B.face([(x0, b, z0), (x1, b, z0), (x1, a, z0), (x0, a, z0)], soffit(near))
        c, d = (a + e, b) if near else (a, b - e)
        B.face([(x0 + e, c, zd), (x1 - e, c, zd), (x1 - e, d, zd), (x0 + e, d, zd)], top(near))
    inner = [(x0 + e, y0 + e), (x1 - e, y0 + e), (x1 - e, MID_Y), (x1 - e, y1 - e),
             (x0 + e, y1 - e), (x0 + e, MID_Y)]
    for (a, b), (c, d) in zip(SB.edges(ring), SB.edges(inner)):
        B.face([a + (z1,), b + (z1,), d + (z1,), c + (z1,)], patch("cope"))
        B.face([c + (z1,), d + (z1,), d + (zd,), c + (zd,)], patch("upstand"))
    seal(B)
    return B


def pump(x, y, level):
    """A two-sided pump: a head overhanging its cabinet, one plain box from
    LOD2."""
    w, d, h = L.PUMP
    z0, q = L.KERB_H + (GAP if level >= FLAT_FROM else -SUNK), L.PUMP_PPM
    zt, zs = L.KERB_H + h, L.KERB_H + 1.13
    x0, x1 = x - w / 2.0, x + w / 2.0
    fx = uv_face("pump_f", q, x0, "x", z0=L.KERB_H)
    fy = uv_face("pump_s", q, y - d / 2.0, "y", z0=L.KERB_H)
    fb = uv_face("pump_f", q, x1, "x", -1.0, L.KERB_H)
    if level >= 2:
        return SB.box(Builder(), x0, x1, y - d / 2.0, y + d / 2.0, z0, zt, [fx, fy, fb, fy],
                      patch("pump_top"), patch("blank"))
    a, b = d / 2.0, d / 2.0 - 0.05
    prof = [(-b, z0), (b, z0), (b, zs), (a, zs), (a, zt), (-a, zt), (-a, zs), (-b, zs)]
    fns = [patch("blank"), fb, patch("dark"), fb, patch("pump_top"), fx, patch("dark"), fx]
    B = Builder()
    for ((p, z), (r, v)), fn in zip(SB.edges(prof), fns):
        B.face([(x0, y + p, z), (x0, y + r, v), (x1, y + r, v), (x1, y + p, z)], fn)
    B.face([(x1, y + p, z) for p, z in prof], fy)
    B.face([(x0, y + p, z) for p, z in reversed(prof)], fy)
    return B


def forecourt(level):
    """What stands on the islands, islands included: per island the kerbed
    slab, two columns up into the canopy, two pumps, a sign bar from each
    column out over its pump, a bin."""
    flat = level >= FLAT_FROM
    out = []
    kerb = L.KERB_H
    for x0, x1, y0, y1 in ISLANDS:
        y = (y0 + y1) / 2.0

        def side(co):
            return ((co.x + co.y + 32.0) * PPM, L.KERB_Y0 + co.z * PPM)
        out.append(SB.box(Builder(), x0, x1, y0, y1, 0.0, kerb, side,
                          uv_plan("island", x0, y0, L.ISL_PPM), patch("blank")))
        h = COL_W / 2.0
        for c in L.ISL_COLS:
            out.append(SB.box(Builder(), x0 + c - h, x0 + c + h, y - h, y + h,
                              kerb + (GAP if flat else -SUNK), L.CAN_Z[0] + (-GAP if flat else SUNK),
                              patch("column"), patch("column"), patch("column")))
        for c in L.ISL_PUMPS:
            out.append(pump(x0 + c, y, level))
        w, t = L.BAR[0], 0.14
        for c, s in zip(L.ISL_COLS, (1.0, -1.0)):
            a = x0 + c + s * h
            b0, b1 = sorted((a + s * (GAP if flat else -SUNK), a + s * w))
            face = uv_face("bar", PPM, min(a, a + s * w), "x", z0=BAR_Z[0])
            p = patch("bar")
            out.append(SB.box(Builder(), b0, b1, y - t, y + t, *BAR_Z, [face, p, face, p], p, p))
        a, b, hb = L.BIN
        fx = uv_face("bin", PPM, x0 + L.ISL_BIN - a / 2, "x", z0=kerb)
        fy = uv_face("bin", PPM, y - b / 2, "y", z0=kerb)
        out.append(SB.box(Builder(), x0 + L.ISL_BIN - a / 2, x0 + L.ISL_BIN + a / 2, y - b / 2, y + b / 2,
                          kerb + (GAP if flat else -SUNK), kerb + hb, [fx, fy, fx, fy], patch("bin_top"),
                          patch("blank")))
    return out


BAR_Z = (2.60, 2.90)


def hose(x, y, sgn, level):
    """A hose hanging in a loop off a pump's end: a swept tube, closed, clear
    of the cabinet."""
    n, r = ((6, 0.022), (3, 0.028))[level]
    ring = ((math.cos(a), math.sin(a)) for a in [2 * math.pi * k / 3 + 0.5 for k in range(3)])
    ring = [(r * a, r * b) for a, b in ring]
    path = [(0.24 * math.cos(a) * (1.0 if k else 0.9), 0.62 + 0.44 * math.sin(a) * (0.75 if a > 0 else 1.0))
            for k, a in enumerate([math.radians(150.0 + 240.0 * i / n) for i in range(n + 1)])]
    B = Builder()
    rows = []
    for i, (p, z) in enumerate(path):
        a, b = path[max(0, i - 1)], path[min(n, i + 1)]
        d = math.hypot(b[0] - a[0], b[1] - a[1])
        ny, nz = -(b[1] - a[1]) / d, (b[0] - a[0]) / d
        rows.append([(x + sgn * (0.055 + u), y + p + ny * v, L.KERB_H + z + nz * v) for u, v in ring])
    f = patch("hose")
    for lo, hi in zip(rows, rows[1:]):
        for k in range(3):
            j = (k + 1) % 3
            B.face([lo[k], lo[j], hi[j], hi[k]], f)
    B.face(rows[0][::-1], f)
    B.face(rows[-1], f)
    return B


def loose(level):
    """The gas cage, the air and water cabinet and the pumps' hoses."""
    w, d, h = L.CAGE
    x0, y0 = CAGE_X - w / 2.0, CAGE_Y - d / 2.0
    fx, fy = uv_face("cage", PPM, x0, "x"), uv_face("cage", PPM, y0, "y")
    out = [SB.box(Builder(), x0, x0 + w, y0, y0 + d, 0.0, h, [fx, fy, fx, fy], patch("steel"),
                  patch("blank"))]
    w, d, h = L.CABINET
    x0, y1 = CABINET_X - w / 2.0, SHOP[2] - GAP
    out.append(SB.box(Builder(), x0, x0 + w, y1 - d, y1, 0.0, h,
                      [uv_face("cabinet", PPM, x0, "x")] + [patch("pump")] * 3, patch("pump_top"),
                      patch("blank")))
    if level < 2:
        for x0, _x1, y0, y1 in ISLANDS:
            for c in L.ISL_PUMPS:
                for s in (1.0, -1.0):
                    out.append(hose(x0 + c + s * L.PUMP[0] / 2.0, (y0 + y1) / 2.0, s, level))
    return out


# =================================================================== assembly
def outward(B):
    """A loose solid's faces wound outward."""
    bmesh.ops.recalc_face_normals(B.bm, faces=B.bm.faces[:])
    if B.bm.calc_volume(signed=True) < 0.0:
        bmesh.ops.reverse_faces(B.bm, faces=B.bm.faces[:])
    return B


def build_lod(level):
    house = [hall(level), shop(level), slab(level)] + roof_things(level)
    court = [canopy()] + forecourt(level)
    apart = loose(level)
    # LOD3 keeps the ladder's bare rails, which its switch would show going
    kit = RS.solids([LADDER], level, RS.Paint(L.ATLAS, strip=L.PIPE_STRIP),
                    extents=level >= FLAT_FROM)
    bm = bmesh.new()
    if level >= FLAT_FROM:
        apart += house + court + [M for M, _n in kit]
    else:
        for name, solids in (("house", house), ("court", court)):
            obs = [to_object(B, "tmp_%s_%d" % (name, i)) for i, B in enumerate(solids)]
            if name == "house":
                obs += [to_object(M, "tmp_" + n) for M, n in kit]
            obj = union(obs[0], obs[1:], snap=asset_build.SNAP)
            bm.from_mesh(obj.data)
            bpy.data.objects.remove(obj)
        bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=1e-4)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
        # The canopy's halves mirror about its middle line with equal UVs on
        # it, which the cleanup would take for one face: a seam holds it.
        for e in bm.edges:
            if all(abs(v.co.y - MID_Y) < 1e-4 and v.co.z > 3.9 for v in e.verts):
                e.seam = True
        # merge the coplanar splits the regions and the boolean left; UV seams stay
        bmesh.ops.dissolve_limit(bm, angle_limit=0.001, verts=bm.verts[:], edges=bm.edges[:],
                                 delimit={'UV', 'MATERIAL', 'SEAM'})
        for e in bm.edges:
            e.seam = False
    name = "{}_LOD{}".format(L.ASSET, level)
    me = bpy.data.meshes.new(name + "_mesh")
    bm.to_mesh(me)
    bm.free()
    if not me.uv_layers:
        me.uv_layers.new(name="UVMap")
    obj = bpy.data.objects.new(name, me)
    RS.append(obj, [(outward(B), "part %d" % i) for i, B in enumerate(apart)],
              check=level < FLAT_FROM)
    bad = check_lanes(obj)
    if bad:
        raise ValueError("%s: %s" % (name, "; ".join(bad)))
    return obj


# ===================================================================== checks
def check_lanes(obj):
    """What of *obj* enters a lane's box, from the ground to LANE_CLEAR: each
    triangle clipped against the box, 1 mm in from its sides."""
    me = obj.data
    me.calc_loop_triangles()
    pts = [tuple(v.co) for v in me.vertices]
    bad = []
    for lane, (mx, my), (dx, dy), width, length, _through in LANES:
        ax, ay = mx - dy * width / 2.0, my + dx * width / 2.0
        bx, by = mx + dy * width / 2.0 + dx * length, my - dx * width / 2.0 + dy * length
        lo = (min(ax, bx) + 1e-3, min(ay, by) + 1e-3, 1e-3)
        hi = (max(ax, bx) - 1e-3, max(ay, by) - 1e-3, LANE_CLEAR - 1e-3)
        for t in me.loop_triangles:
            poly = [pts[i] for i in t.vertices]
            for k in range(3):
                for sgn, lim in ((1.0, lo[k]), (-1.0, -hi[k])):
                    out = []
                    for p, q in zip(poly, poly[1:] + poly[:1]):
                        a, b = sgn * p[k] - lim, sgn * q[k] - lim
                        if a >= 0.0:
                            out.append(p)
                        if (a >= 0.0) != (b >= 0.0):
                            f = a / (a - b)
                            out.append(tuple(u + (v - u) * f for u, v in zip(p, q)))
                    poly = out
                    if not poly:
                        break
                if not poly:
                    break
            if poly:
                bad.append("a face enters %s near (%.2f, %.2f, %.2f)" % ((lane,) + poly[0]))
                break
    return bad


def check_layout():
    """The constraints that are invisible in the numbers and plain once
    rendered; a list of what is wrong."""
    p = []
    rects = {n: [(k, item_rect(k, s)) for _i, k, s in SHOP_ITEMS.get(n, ())] for n in SHOP_WALLS}
    rects["right"].append(("the return", (RETURN_S, RETURN_S + L.RETURN_L, L.GLASS_FOOT, L.GLASS_HEAD)))
    for name, items in rects.items():
        length = InwardFrame(*SHOP_WALLS[name]).L
        for i, (what, r) in enumerate(items):
            if r[1] > length - 0.5 or (r[0] < 0.5 and what != "the return"):
                p.append("%s: %s crowds a corner" % (name, what))
            if r[3] > L.SHOP_FAS[0] - 0.05:
                p.append("%s: %s reaches the fascia" % (name, what))
            for other, q in items[i + 1:]:
                if overlap(r, q, 0.3):
                    p.append("%s: %s and %s crowd each other" % (name, what, other))
    for kind in ("service", "wash"):
        p += DF.problems(L.FLOORS[kind], "the %s door" % kind, item_rect(kind, 5.0), DEPTHS[kind])
    if abs(DOOR_X - 0.5) > EPS or RETURN_S <= L.GLASS_D:
        p.append("the entrance or the corner post is off its place")
    if abs(FRONT_X + L.FRONT_L + RETURN_S - SHOP[1]) > EPS:
        p.append("the shop front does not end at the corner post")
    p += RS.problems(LADDER, "the wall ladder", [(k, r[0], r[1]) for k, r in rects["rear"]])
    if (SLAB[1] - SLAB[0], SLAB[3] - SLAB[2]) != tuple(round(v, 6) for v in L.SHOP_TRAY) and \
            max(abs(SLAB[1] - SLAB[0] - L.SHOP_TRAY[0]), abs(SLAB[3] - SLAB[2] - L.SHOP_TRAY[1])) > EPS:
        p.append("the shop's roof is not its drawing's size")
    for u in L.ISL_COLS:
        if min(abs(ISLANDS[0][0] + u - CANOPY[0] - c) for c in L.COL_U) > EPS:
            p.append("a column stands off the soffit's beam")
    if abs(ISLANDS[1][2] + 0.5 - CANOPY[2] - L.COL_V) > EPS:
        p.append("the columns stand off the soffit's beam")
    if CHIMNEY_TOP - 1.0 < SHOP_DECK + 0.1:
        p.append("the chimney's flue reaches the roof")
    if min(CABINET_X - L.CABINET[0] / 2 - WASH_X - L.WASH[0] / 2,
           FRONT_X - CABINET_X - L.CABINET[0] / 2) < 0.0:
        p.append("the air cabinet stands before the wash door or the glass")
    return p


def build_all():
    return BUILD.build_all(check_layout, build_lod)


# ====================================================================== facts
def facts():
    """The sidecar's per-asset half, in the build frame. The footprint is the
    walls of the shop with the hall; the islands and what stands apart are
    listed in notes.md."""
    front, right, rear = (SHOP_WALLS[k] for k in ("front", "right", "rear"))
    door = model_facts.wall_door
    return {
        "hero": False, "dwellings": 0, "footprint": FOOTPRINT,
        "storeys": [(0.0, 140.0)],
        "doors": [
            door("entrance", "entrance", *front, DOOR_X - SHOP[0], 0.0, *L.LEAF, main=True),
            door("wash", "vehicle", (HALL[0], HALL[2]), (HALL[1], HALL[2]), WASH_X - HALL[0], 0.0,
                 *L.WASH),
            door("wc", "service", *right, SHOP_ITEMS["right"][0][2], 0.0, *L.LEAF),
            door("service", "service", *rear, SHOP_ITEMS["rear"][0][2], 0.0, *L.LEAF)],
        "passages": [model_facts.lane_passage(i, at, d, w, n, LANE_CLEAR, through=t)
                     for i, at, d, w, n, t in LANES],
    }


def render_views(out_dir, level=0, res=(1600, 1000)):
    """The working views CLAUDE.md asks for before export, and more at eye
    level; not committed."""
    return SB.render_views(BUILD, out_dir, level, res, figures=((1.6, 2.2), (3.2, -10.2)), views=(
        SB.AERIAL, SB.AERIAL_REAR,
        SB.look("street", (3.0, -34.0, 1.7), (1.0, 0.0, 2.6), 32.0),
        SB.look("street_e", (17.0, -27.0, 1.7), (1.0, 0.0, 2.6), 32.0),
        SB.look("street_w", (-19.0, -25.0, 1.7), (0.0, 0.0, 2.6), 32.0),
        SB.look("driver", (10.5, -6.2, 1.25), (0.0, -3.0, 2.6), 24.0),
        SB.look("shop", (3.5, -6.6, 1.7), (1.6, 3.0, 2.0), 26.0),
        SB.look("yard", (12.0, 22.0, 1.7), (0.0, 9.0, 2.2), 32.0)))


if __name__ == "__main__":
    BUILD.main(build_all, facts)
