# SPDX-License-Identifier: GPL-3.0-or-later

"""Deterministic rebuild of liikenneasema_kahvio_lataus, all four LOD tiers.

    python3 facade_atlas.py export                 # the textures, first
    blender --background source.blend --python build.py

A contemporary Finnish roadside service station in one model: a food shop with
a cafe, clad in dark sheet cassettes with battens over its glazed front; a thin
canopy on four boxed columns over four pump islands; three charging bays beside
the shop with their posts and power cabinets.

The shop is one closed solid meshed directly: walls, recessed openings, the
sign's tray and the entrance's eave standing out of the front, parapet and
deck. The canopy and its columns are another. Everything else (islands, pumps,
payment posts, bins, guards, charging posts, cabinets, roof plant) is a closed
solid of its own that stands GAP clear of its neighbours, so nothing needs a
boolean. The wall ladder is the shared lean kit. Every number shared with the
atlas comes from facade_atlas.py.

Build frame: x as exported, y = -z (the street is at -Y).
"""

import functools
import importlib
import math
import os
import sys

import bmesh
from mathutils import Vector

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
from asset_build import to_object  # noqa: E402
from shell_build import InwardFrame, overlap, rect_poly  # noqa: E402

asset_build.check_toolchain()
BUILD = asset_build.Asset(L.ASSET, HERE, L.VARIANTS, L.DEFAULT_VARIANT, tint=L.LIT_FACTOR)
Builder = functools.partial(SB.Builder, L.ATLAS)
PPM = L.PPM
EPS = 1e-6
GAP = 0.02                       # what stands clear of what
FLAT_FROM = 3                    # from here the openings lie flush

# ----------------------------------------------------------------- the shop
X0, X1, Y0, Y1 = -4.5, 13.5, 4.0, 15.0
RING = [(X0, Y0), (X1, Y0), (X1, Y1), (X0, Y1)]
WALLS = {name: (RING[k], RING[(k + 1) % 4])
         for k, name in enumerate(("front", "right", "rear", "left"))}
W = L.OPENINGS["cafe"][0]
# along the front: cafe, entrance, shop
CAFE, SHOP = (0.60, 0.60 + W), (L.SHOP_X - 0.60 - W, L.SHOP_X - 0.60)
DOOR = (L.SHOP_X / 2.0 - L.OPENINGS["entrance"][0] / 2.0,
        L.SHOP_X / 2.0 + L.OPENINGS["entrance"][0] / 2.0)
SIDE_W = 2 * L.MODULE            # half a front's glazing round each corner
RIGHT_WIN = (0.60, 0.60 + SIDE_W)
LEFT_WIN = (L.SHOP_D - 0.60 - SIDE_W, L.SHOP_D - 0.60)
WRAP = 4.40                      # the battens run this far round each corner
SERVICE_S = X1 - 10.5            # the service door along the rear wall
LOUVRE_S, LOUVRE_Z = 8.0, 3.30
EAVE = (5.60, 12.40, 3.28, 3.46) # over the entrance: s0, s1, z0, z1
EAVE_OUT = 1.20
SIGN = (L.SHOP_X / 2.0 - L.SIGN_W / 2.0, L.SHOP_X / 2.0 + L.SIGN_W / 2.0, 3.54, 3.54 + L.SIGN_H)
SIGN_OUT = 0.12
PLANT = (6.0, 9.0, 11.2, 13.2, 1.20)           # roof plant: x0, x1, y0, y1, height
COWLS = ((2.2, 12.6, 0.22), (3.4, 12.6, 0.16), (11.4, 9.4, 0.22))
COWL_H = 0.75
HATCH = (-2.2, -1.3, 8.0, 8.9, 0.32)

# ------------------------------------------------------------------ canopy
CX0, CX1, CY0, CY1 = -5.5, 13.5, -15.0, -1.0
CXM, CYM = (CX0 + CX1) / 2.0, (CY0 + CY1) / 2.0
CDECK = L.CANOPY_Z - 0.14
ISLES = [(x, y) for y in (-4.15, -11.85) for x in (-0.5, 8.5)]
ISLE_CUT = 0.35                  # the island's corners cut off
AT = 1.30                        # pump and payment post, from the column's axis
BIN_AT, BIN = -1.95, (0.42, 0.42, 0.95)
GUARD_AT, GUARD_W, GUARD_H, GUARD_R = 2.28, 0.76, 0.75, 0.038

# ---------------------------------------------------------------- charging
POSTS = [(x, 10.0) for x in (-13.35, -10.35, -7.35)]
CAB = (-9.5 - L.CAB_W / 2.0, -9.5 + L.CAB_W / 2.0, 12.5 - L.CAB_D / 2.0, 12.5 + L.CAB_D / 2.0)
BAYS = [(-13.5 + 3.0 * k, -10.5 + 3.0 * k, 4.1, 9.6) for k in range(3)]

# lanes, exported frame: id, mouth (x, z), direction (x, z), width, length, open
LANES = [("lane_a", (13.5, 0.8), (-1.0, 0.0), 5.50, 27.0, True),
         ("lane_b", (13.5, 8.0), (-1.0, 0.0), 6.50, 27.0, True),
         ("lane_c", (13.5, 13.725), (-1.0, 0.0), 2.55, 27.0, True),
         ("charging", (-9.5, 15.0), (0.0, -1.0), 8.00, 24.6, False)]
LANE_H = 4.80

LADDER_EAVE = RS.Eave(*WALLS["left"], L.Z_TOP, 0.0, L.Z_TOP, 0.0)
LADDER = RS.WallLadder(LADDER_EAVE, 1.0, lean=True)      # y 14, z -14 exported


# ================================================================ UV mappings
def patch(name):
    return SB.uv_patch(L.PATCHES[name])


def uv_wall(fr, off=0.0):
    return lambda co: ((fr.s_of(co) + off) * PPM, L.WALL_Y0 + co.z * PPM)


def uv_batten(fr, off=0.0):
    return lambda co: ((fr.s_of(co) + off) * PPM, L.BAT_Y0 + (co.z - L.Z_HEAD) * PPM)


def uv_plan(rect, x0, y0, ppm):
    return lambda co: (rect[0] + (co.x - x0) * ppm, rect[1] + (co.y - y0) * ppm)


def uv_face(rect, axis, a0, sign, z0, ppm=PPM):
    """An upright face: U along plan *axis* from a0 in direction *sign*."""
    k = 0 if axis == "x" else 1
    return lambda co: (rect[0] + (co[k] - a0) * sign * ppm, rect[1] + (co.z - z0) * ppm)


# ======================================================================= shop
def opening(B, fr, rect, kind, level, u_off=0.0):
    """A glazed opening on a sill: a shallow recess, flush on the last tier.
    *u_off* starts the glazing's picture that far in (half of one round a
    corner)."""
    x, y, w, h = L.ITEMS[kind]
    fn = SB.uv_region(fr, (x + u_off * PPM, y, w, h), rect[0], rect[2], PPM)
    if level >= FLAT_FROM:
        B.face([fr.P(*p) for p in rect_poly(rect)], fn)
    else:
        SB.recess(B, fr, rect_poly(rect), 0.0, L.GLASS_D, fn,
                  [patch("sill"), patch("frame"), patch("frame"), patch("frame")])


def door(B, fr, rect, kind, level):
    fn = SB.uv_region(fr, L.ITEMS[kind], rect[0], 0.0, PPM)
    if level >= FLAT_FROM:
        B.face([fr.P(*p) for p in rect_poly(rect)], fn)
        return [(rect[0], 0.0), (rect[0], rect[3]), (rect[1], rect[3]), (rect[1], 0.0)]
    DF.recess(B, fr, rect, 0.0, L.DOOR_D[kind], fn, patch("frame"), L.FLOORS[kind])
    return DF.notch(rect)


def tray(B, fr, rect, out, face, sides, level):
    """Something standing *out* of the wall within *rect*, part of the shell."""
    SB.recess(B, fr, rect_poly(rect), 0.0, -out, face, sides)
    return rect_poly(rect)


def front(B, level):
    fr = InwardFrame(*WALLS["front"])
    H, S = L.Z_HEAD, L.SILL
    foot = door(B, fr, (DOOR[0], DOOR[1], 0.0, H), "entrance", level)
    foot = foot[:-1] if level < FLAT_FROM else foot       # its last corner opens the right half
    mid = len(foot) // 2
    for (a, b), kind in ((CAFE, "cafe"), (SHOP, "shop")):
        opening(B, fr, (a, b, S, H), kind, level)
    fn = uv_wall(fr)
    zf = [(DOOR[0], DF.T)] if level < FLAT_FROM else []
    left = [(0.0, 0.0), (DOOR[0], 0.0)] + zf + [(DOOR[0], H), (CAFE[1], H), (CAFE[1], S),
                                              (CAFE[0], S), (CAFE[0], H), (0.0, H)]
    right = [(L.SHOP_X - s, z) for s, z in reversed(left)]
    for region in (left, right):
        SB.fill_region(B, fr, region, [], fn)
    # the battens' field: the sign's tray and the eave stand out of it
    holes = []
    far = level >= FLAT_FROM
    if far:
        B.face([fr.P(*p) for p in rect_poly(SIGN)], SB.uv_region(fr, L.SIGN, SIGN[0], SIGN[2], PPM))
        holes.append(rect_poly(SIGN))
    else:
        holes.append(tray(B, fr, SIGN, SIGN_OUT, SB.uv_region(fr, L.SIGN, SIGN[0], SIGN[2], PPM),
                          patch("sign_side"), level))
    # the eave borrows a strip of the canopy's soffit, three lights in it
    x, y, _w, _h = L.SOFFIT
    q = L.SOF_PPM
    v0 = L.LAMPS_V[1] - EAVE_OUT / 2.0
    under = lambda co: (x + (fr.s_of(co) - EAVE[0] + 1.1) * q,           # noqa: E731
                        y + (v0 + fr.out_of(co)) * q)
    holes.append(tray(B, fr, EAVE, EAVE_OUT, patch("trim"),
                      [under, patch("trim"), patch("eave_top"), patch("trim")], level))
    foot = [(0.0, H), (CAFE[0], H), (CAFE[1], H), (DOOR[0], H), (DOOR[1], H), (SHOP[0], H),
            (SHOP[1], H), (L.SHOP_X, H)]
    SB.fill_region(B, fr, foot + [(L.SHOP_X, L.Z_TOP), (0.0, L.Z_TOP)], holes, uv_batten(fr))


def side(B, name, level):
    """A side wall: a window round the front corner under the same battens,
    then cassettes to the rear."""
    fr = InwardFrame(*WALLS[name])
    D, H, T = L.SHOP_D, L.Z_HEAD, L.Z_TOP
    right = name == "right"
    a, b = RIGHT_WIN if right else LEFT_WIN
    rect = (a, b, L.SILL, H)
    opening(B, fr, rect, "shop" if right else "cafe", level, 0.0 if right else W - SIDE_W)
    off = 2.0 if right else 5.0            # battens meet the front's on the corner's pitch
    if right:
        wrap = (0.0, WRAP)
        low = [(0.0, 0.0), (D, 0.0), (D, T), (WRAP, T), (WRAP, H), (b, H), (b, L.SILL),
               (a, L.SILL), (a, H), (0.0, H)]
        top = [(0.0, H), (a, H), (b, H), (WRAP, H), (WRAP, T), (0.0, T)]
    else:
        wrap = (D - WRAP, D)
        low = [(0.0, 0.0), (D, 0.0), (D, H), (b, H), (b, L.SILL), (a, L.SILL), (a, H),
               (wrap[0], H), (wrap[0], T), (0.0, T)]
        top = [(wrap[0], H), (a, H), (b, H), (D, H), (D, T), (wrap[0], T)]
    SB.fill_region(B, fr, low, [], uv_wall(fr, 3.0 if right else 7.0))
    SB.fill_region(B, fr, top, [], uv_batten(fr, off))


def rear(B, level):
    fr = InwardFrame(*WALLS["rear"])
    w, h = L.OPENINGS["service"]
    foot = door(B, fr, (SERVICE_S - w / 2.0, SERVICE_S + w / 2.0, 0.0, h), "service", level)
    lv = (LOUVRE_S, LOUVRE_S + L.LOUVRE_W, LOUVRE_Z, LOUVRE_Z + L.LOUVRE_H)
    holes = []
    if level < FLAT_FROM:
        holes = [rect_poly(lv)]
        B.face([fr.P(*p) for p in holes[0]], SB.uv_region(fr, L.LOUVRE, lv[0], lv[2], PPM))
    SB.fill_region(B, fr, [(0.0, 0.0)] + foot + [(L.SHOP_X, 0.0), (L.SHOP_X, L.Z_TOP),
                                                 (0.0, L.Z_TOP)],
                   holes, uv_wall(fr, 11.0))


def shop(level):
    B = Builder()
    front(B, level)
    for name in ("right", "left"):
        side(B, name, level)
    rear(B, level)
    p, T, Z = L.PARAPET, L.Z_TOP, L.Z_DECK
    inner = [(X0 + p, Y0 + p), (X1 - p, Y0 + p), (X1 - p, Y1 - p), (X0 + p, Y1 - p)]
    cope, up = patch("cope"), patch("upstand")
    # the coping meets the walls' own corners along the top
    outer = {"right": [(X1, Y0), (X1, Y0 + WRAP), (X1, Y1)],
             "left": [(X0, Y1), (X0, Y0 + WRAP), (X0, Y0)],
             "front": [(X0, Y0), (X1, Y0)], "rear": [(X1, Y1), (X0, Y1)]}
    for k, name in enumerate(("front", "right", "rear", "left")):
        a, b = inner[k], inner[(k + 1) % 4]
        B.face([(x, y, T) for x, y in outer[name]] + [(b[0], b[1], T), (a[0], a[1], T)], cope)
        B.face([(a[0], a[1], T), (b[0], b[1], T), (b[0], b[1], Z), (a[0], a[1], Z)], up)
    B.face([(x, y, Z) for x, y in inner], uv_plan(L.ROOF, X0 + p, Y0 + p, L.ROOF_PPM))
    SB.close_solid(B, patch("blank"), 1)
    return B


# ===================================================================== canopy
def canopy(level):
    """The slab with its folded edge and shallow roof, and its four columns
    standing out of the soffit: one closed solid."""
    B = Builder()
    f = L.FOLD
    box = [(CX0, CY0), (CX1, CY0), (CX1, CY1), (CX0, CY1)]

    def ring(d, z):
        return [(CX0 + d, CY0 + d, z), (CX1 - d, CY0 + d, z), (CX1 - d, CY1 - d, z),
                (CX0 + d, CY1 - d, z)]
    lo, foot, top = ring(f, L.SOFFIT_Z), ring(0.0, L.FASCIA_Z), ring(0.0, L.CANOPY_Z)
    rim = ring(L.RIM, L.CANOPY_Z)
    deck = ring(L.RIM, CDECK) if level < FLAT_FROM else rim
    # the soffit's middles, on its edges and centre
    mid = [(CXM, lo[0][1], L.SOFFIT_Z), (lo[1][0], CYM, L.SOFFIT_Z),
           (CXM, lo[2][1], L.SOFFIT_Z), (lo[0][0], CYM, L.SOFFIT_Z)]
    for k, (p, q) in enumerate(SB.edges(box)):
        n = (k + 1) % 4
        fr = InwardFrame(p, q)
        B.face([foot[k], foot[n], top[n], top[k]],
               lambda co, fr=fr: (fr.s_of(co) * PPM + 90.0, L.FAS_Y0 + (co.z - L.FASCIA_Z) * PPM))
        B.face([lo[k], mid[k], lo[n], foot[n], foot[k]], patch("fold"))
        B.face([top[k], top[n], rim[n], rim[k]], patch("rim"))
        if level < FLAT_FROM:
            B.face([rim[k], rim[n], deck[n], deck[k]], patch("rim_in"))
    B.face(deck, uv_plan(L.CAN_TOP, CX0 + L.RIM, CY0 + L.RIM, L.ROOF_PPM))
    # a quarter of the soffit is painted and mirrored about both middles
    x, y, _w, _h = L.SOFFIT
    q = L.SOF_PPM
    under = lambda co: (x + abs(co.x - CXM) * q, y + abs(co.y - CYM) * q)   # noqa: E731
    hx, hy = L.COL_W / 2.0, L.COL_D / 2.0
    cols = []
    for i, (cx, cy) in enumerate(ISLES):
        ex = lo[0][0] if cx < CXM else lo[1][0]
        ey = lo[0][1] if cy < CYM else lo[2][1]
        outline = [(ex, ey), (CXM, ey), (CXM, CYM), (ex, CYM)]
        hole = [(cx - hx, cy - hy), (cx + hx, cy - hy), (cx + hx, cy + hy), (cx - hx, cy + hy)]
        if level >= FLAT_FROM:           # the last tier's columns are boxes of their own
            B.face([(a, b, L.SOFFIT_Z) for a, b in outline], under)
            column(cols, i, hole, L.SOFFIT_Z - GAP, level)
            continue
        SB.fill_planar(B, [outline, hole], lambda a, b: (a, b, L.SOFFIT_Z), under)
        column(B, i, hole, L.SOFFIT_Z, level)
    return [B] + cols


def column(B, i, ring, top, level):
    """Island *i*'s column under *top*, its foot GAP over the island: into the
    canopy's own solid, or, given a list, a closed box added to that."""
    own = isinstance(B, list)
    if own:
        B.append(Builder())
        B = B[-1]
        B.face([(a, b, top) for a, b in ring], patch("blank"))
    z0 = L.ISLE_H + GAP
    for p, r in SB.edges(ring):
        fr = InwardFrame(p, r)
        if fr.L < L.COL_D + EPS:        # the fascia's sheet on end
            fn = lambda co, fr=fr: ((co.z + 3.0) * PPM,                # noqa: E731
                                    L.FAS_Y0 + (fr.s_of(co) + 0.19) * PPM)
        else:                           # the broad faces carry a dark inlay
            fn = lambda co, fr=fr: (L.INLAY[0] + fr.s_of(co) * PPM,    # noqa: E731
                                    L.INLAY[1] + L.INLAY[3] / 2.0)
        holes = []
        if fr.L > L.COL_D + EPS and level < 2:
            s0, zp = fr.L / 2.0 - L.PLATE / 2.0, 2.55
            holes = [rect_poly((s0, s0 + L.PLATE, zp, zp + L.PLATE))]
            B.face([fr.P(*c) for c in holes[0]], SB.uv_region(fr, L.PLATES[i], s0, zp, PPM))
        SB.fill_region(B, fr, rect_poly((0.0, fr.L, z0, top)), holes, fn, quad=True)
    B.face([(a, b, z0) for a, b in reversed(ring)], patch("blank"))


# =========================================================== small solids
def box(x0, x1, y0, y1, z0, z1, sides, top, bottom="blank"):
    pick = lambda f: patch(f) if isinstance(f, str) else f                 # noqa: E731
    sides = [pick(f) for f in sides] if isinstance(sides, (list, tuple)) else pick(sides)
    return SB.box(Builder(), x0, x1, y0, y1, z0, z1, sides, pick(top), pick(bottom))


def tube(points, r, n, fn, cap=None):
    """A closed tube along *points* in one plane, mitred: rings of n corners
    square to the bisector at each point."""
    B = Builder(digits=5)
    P = [Vector(p) for p in points]
    dirs = [(b - a).normalized() for a, b in zip(P, P[1:])]
    side = None
    for a, b in zip(dirs, dirs[1:]):
        if a.cross(b).length > 1e-4:
            side = a.cross(b).normalized()
            break
    side = side or dirs[0].orthogonal().normalized()
    rings = []
    for k, p in enumerate(P):
        d0, d1 = dirs[max(k - 1, 0)], dirs[min(k, len(dirs) - 1)]
        t = (d0 + d1).normalized()
        up = t.cross(side).normalized() / max(0.35, t.dot(d0))
        rings.append([tuple(p + side * r * math.cos(a) + up * r * math.sin(a))
                      for a in [2.0 * math.pi * (i + 0.5) / n for i in range(n)]])
    for a, b in zip(rings, rings[1:]):
        for i in range(n):
            j = (i + 1) % n
            B.face([a[i], a[j], b[j], b[i]], fn, smooth=False)
    B.face(rings[0][::-1], cap or fn)
    B.face(rings[-1], cap or fn)
    return B


def island(cx, cy, level):
    hx, hy, c = L.ISLE_X / 2.0, L.ISLE_D / 2.0, ISLE_CUT
    if level >= FLAT_FROM:
        return box(cx - hx, cx + hx, cy - hy, cy + hy, 0.0, L.ISLE_H, "kerb", "kerb")
    ring = [(-hx + c, -hy), (hx - c, -hy), (hx, -hy + c), (hx, hy - c), (hx - c, hy),
            (-hx + c, hy), (-hx, hy - c), (-hx, -hy + c)]
    x, y, _w, _h = L.ISLE
    B = Builder()
    ring = [(cx + a, cy + b) for a, b in ring]
    for p, q in SB.edges(ring):
        B.face([(p[0], p[1], 0.0), (q[0], q[1], 0.0), (q[0], q[1], L.ISLE_H),
                (p[0], p[1], L.ISLE_H)], patch("kerb"))
    # the top in two halves, one picture mirrored about the column
    for s in (-1.0, 1.0):
        half = [p for p in ring if (p[0] - cx) * s > 0.0]
        k = next(i for i in range(len(half)) if half[i - 1][1] * s > half[i][1] * s
                 and abs(half[i][1] - cy) > hy - EPS and abs(half[i - 1][1] - cy) > hy - EPS)
        half = half[k:] + half[:k]
        cut = [(cx, cy + s * hy), (cx, cy - s * hy)]
        B.face([(a, b, L.ISLE_H) for a, b in half + cut],
               lambda co: (x + abs(co.x - cx) * PPM, y + (co.y - cy + hy) * PPM))
    # the sides meet the middle cut on shared corners
    bm = B.bm
    for yy in (cy - hy, cy + hy):
        v = B.cache[B.key((cx, yy, L.ISLE_H))]
        e = [e for e in bm.edges if v not in e.verts and len(e.link_faces) == 1
             and all(abs(w.co.y - yy) < 1e-5 and abs(w.co.z - L.ISLE_H) < 1e-5 for w in e.verts)]
        for old in e:
            f = old.link_faces[0]
            cos = [tuple(lp.vert.co) for lp in f.loops]
            i = next(i for i in range(len(cos)) if {f.loops[i].vert, f.loops[(i + 1) % len(cos)].vert}
                     == set(old.verts))
            bm.faces.remove(f)
            B.face(cos[:i + 1] + [(cx, yy, L.ISLE_H)] + cos[i + 1:], patch("kerb"))
            if not old.link_faces:
                bm.edges.remove(old)
    B.face([(a, b, 0.0) for a, b in reversed(ring)], patch("blank"))
    return B


def pump(cx, cy, level):
    """The tower toward the column, the lower cabinet beside it, one closed
    solid; on the near tiers its hoses and nozzles, each solid its own."""
    x0, z0, d = cx + AT - L.PUMP_W / 2.0, L.ISLE_H + GAP, L.PUMP_D / 2.0
    w, t, h, low = L.PUMP_W, L.TOWER_W, L.PUMP_H, L.PUMP_LOW
    prof = [(0.0, 0.0), (w, 0.0), (w, low), (t, low), (t, h), (0.0, h)]
    B = Builder()
    px, py, _w, _h = L.PUMP
    ex, ey, _w, _h = L.PUMP_END
    for y in (cy - d, cy + d):
        B.face([(x0 + a, y, z0 + z) for a, z in prof],
               lambda co: (px + (co.x - x0) * PPM, py + (co.z - z0) * PPM))
    for k, ((a, za), (b, zb)) in enumerate(SB.edges(prof)):
        fn = {0: patch("blank"), 2: patch("dark"), 4: patch("dark")}.get(
            k, lambda co: (ex + (co.y - cy + d) * PPM, ey + (co.z - z0) * PPM))
        B.face([(x0 + a, cy - d, z0 + za), (x0 + b, cy - d, z0 + zb),
                (x0 + b, cy + d, z0 + zb), (x0 + a, cy + d, z0 + za)], fn)
    out = [B]
    if level < 2:
        for s in (-1.0, 1.0):
            for k in range(L.HOSES):
                x = x0 + (2.0 + (k + 0.5) * (t * PPM - 3.2) / L.HOSES) / PPM
                f = lambda o: cy + s * (d + o)                              # noqa: E731
                if level == 0:
                    r = 0.017
                    path = [(x, f(0.045), z0 + 1.84), (x, f(0.13), z0 + 1.70), (x, f(0.16), z0 + 1.20),
                            (x, f(0.16), z0 + 0.62), (x, f(0.12), z0 + 0.42),
                            (x, f(0.07), z0 + 0.46), (x, f(0.055), z0 + 0.80)]
                    out.append(tube(path, r, 5, patch("hose")))
                    out.append(box(x - 0.028, x + 0.028, *sorted((f(0.025), f(0.105))),
                                   z0 + 0.84, z0 + 1.14, "hose", "steel", "hose"))
                else:
                    path = [(x, f(0.055), z0 + 1.84), (x, f(0.15), z0 + 1.20),
                            (x, f(0.12), z0 + 0.44), (x, f(0.055), z0 + 0.95)]
                    out.append(tube(path, 0.021, 3, patch("hose")))
    return out


def payment(cx, cy):
    x, z0 = cx - AT, L.ISLE_H + GAP
    hw, hd = L.PAY_W / 2.0, L.PAY_D / 2.0
    return box(x - hw, x + hw, cy - hd, cy + hd, z0, z0 + L.PAY_H,
               [uv_face(L.PAY, "x", x - hw, 1.0, z0), "dark",
                uv_face(L.PAY, "x", x + hw, -1.0, z0), "dark"], "body")


def bin_(cx, cy, level):
    w, d, h = BIN
    x, z0 = cx + BIN_AT, L.ISLE_H + GAP
    if level >= 2:
        return [box(x - w / 2, x + w / 2, cy - d / 2, cy + d / 2, z0, z0 + h, "dark", "steel")]
    lid = 0.16
    return [box(x - w / 2, x + w / 2, cy - d / 2, cy + d / 2, z0, z0 + h - lid - 0.05, "dark",
                "blank"),
            box(x - w / 2, x + w / 2, cy - d / 2, cy + d / 2, z0 + h - lid - 0.03, z0 + h,
                "steel", "steel")]


def guards(cx, cy, level):
    """A bent steel tube at each end of the island."""
    n = (8, 4, 3)[level]
    z0, h, w, c = L.ISLE_H + GAP, GUARD_H, GUARD_W / 2.0, 0.10
    out = []
    for s in (-1.0, 1.0):
        x = cx + s * GUARD_AT
        path = [(x, cy - w, z0), (x, cy - w, z0 + h - c), (x, cy - w + c, z0 + h),
                (x, cy + w - c, z0 + h), (x, cy + w, z0 + h - c), (x, cy + w, z0)]
        if level:
            path = [(x, cy - w, z0), (x, cy - w, z0 + h), (x, cy + w, z0 + h), (x, cy + w, z0)]
        out.append(tube(path, GUARD_R, n, patch("steel"), patch("blank")))
    return out


def charging_post(x, y, level):
    """A slim post, its corners cut, under a wider cap; the cable hangs from
    under the cap down its front to the socket."""
    hw = L.POST_W / 2.0
    face = uv_face(L.POST, "x", x - hw, 1.0, 0.0)
    if level >= FLAT_FROM:
        return [box(x - hw, x + hw, y - hw, y + hw, 0.0, L.POST_H,
                    [face, "body", "body", "body"], "dark")]
    b, c, z = hw - 0.03, 0.05 if level == 0 else 0.0, L.POST_H - 0.17
    ring = SB.dedupe([(x - b + c, y - b), (x + b - c, y - b), (x + b, y - b + c), (x + b, y + b - c),
                      (x + b - c, y + b), (x - b + c, y + b), (x - b, y + b - c), (x - b, y - b + c)])
    body = patch("body")
    out = [SB.prism(Builder(), ring, 0.0, z - GAP, [face] + [body] * (len(ring) - 1), body,
                    patch("blank")),
           box(x - hw, x + hw, y - hw, y + hw, z, L.POST_H, "dark", "dark", "steel")]
    f = lambda o: y - b - o                                                 # noqa: E731
    if level == 2:                       # the cable goes, the dark cap stays
        return out
    if level == 0:
        path = [(x + 0.07, f(0.05), 1.10), (x + 0.07, f(0.13), 0.95), (x + 0.07, f(0.15), 0.55),
                (x + 0.03, f(0.15), 0.34), (x - 0.03, f(0.15), 0.34), (x - 0.09, f(0.15), 0.55),
                (x - 0.09, f(0.12), 1.50), (x - 0.09, f(0.05), 1.82)]
        out.append(cable(path, 0.020, 6))
    else:
        path = [(x + 0.07, f(0.05), 1.10), (x + 0.07, f(0.15), 0.45), (x - 0.09, f(0.15), 0.45),
                (x - 0.09, f(0.05), 1.82)]
        out.append(cable(path, 0.022, 3))
    return out


def cable(points, r, n):
    """A tube along a path that leaves one plane: each ring is carried on
    from the last, so it never twists."""
    B = Builder(digits=5)
    P = [Vector(p) for p in points]
    dirs = [(b - a).normalized() for a, b in zip(P, P[1:])]
    side = dirs[0].orthogonal().normalized()
    rings, fn = [], patch("hose")
    for k, p in enumerate(P):
        d0, d1 = dirs[max(k - 1, 0)], dirs[min(k, len(dirs) - 1)]
        t = (d0 + d1).normalized()
        side = (side - t * side.dot(t)).normalized()
        up = t.cross(side)
        rings.append([tuple(p + (side * math.cos(a) + up * math.sin(a)) * r * 1.1)
                      for a in [2.0 * math.pi * i / n for i in range(n)]])
    for a, b in zip(rings, rings[1:]):
        for i in range(n):
            j = (i + 1) % n
            for tri in ((a[i], a[j], b[j]), (a[i], b[j], b[i])):
                B.face(list(tri), fn)
    B.face(rings[0][::-1], fn)
    B.face(rings[-1], fn)
    return B


def cabinets():
    """The three power cabinets as one block, the word over their doors on
    both long sides."""
    x0, x1, y0, y1 = CAB
    cab = patch("cabinet")
    return SB.prism(Builder(), [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], 0.0, L.CAB_H,
                    [uv_face(L.CABINET, "x", x0, 1.0, 0.0), cab,
                     uv_face(L.CABINET, "x", x1, -1.0, 0.0), cab],
                    patch("sign_side"), patch("blank"))


def roof_things(level):
    x0, x1, y0, y1, h = PLANT
    z = L.Z_DECK + GAP
    lx, ly, lw, lh = L.LOUVRE
    grille = [lambda co, a=a, k=k, w=w: (lx + 3 + (co[k] - a) / w * (lw - 6),
                                        ly + (co.z - z) / (h - GAP) * lh)
              for a, k, w in ((x0, 0, x1 - x0), (y0, 1, y1 - y0), (x0, 0, x1 - x0), (y0, 1, y1 - y0))]
    out = [box(x0, x1, y0, y1, z, L.Z_DECK + h, grille, "plant_top")]
    if level < 3:
        n = (10, 8, 5)[level]
        for x, y, r in COWLS:
            out.append(SB.prism(Builder(), SB.circle(x, y, r, n), z, z + COWL_H - 0.16,
                                patch("steel"), patch("blank"), patch("blank")))
            out.append(SB.prism(Builder(), SB.circle(x, y, 1.45 * r, n), z + COWL_H - 0.14,
                                z + COWL_H + 0.04, patch("steel"), patch("plant_top"),
                                patch("steel")))
        a, b, c, d, hh = HATCH
        out.append(box(a, b, c, d, z, z + hh, "steel", "cabinet"))
    return out


# =================================================================== assembly
def parts(level):
    """Every solid but the shop, (name, builder)."""
    out = [("canopy", B) for B in canopy(level)] + [("cabinets", cabinets())]
    for i, (cx, cy) in enumerate(ISLES):
        group = [island(cx, cy, level)] + pump(cx, cy, level) + [payment(cx, cy)]
        group += bin_(cx, cy, level)
        if level < 3:
            group += guards(cx, cy, level)
        out += [("island%d" % (i + 1), B) for B in group]
    for i, at in enumerate(POSTS):
        out += [("post%d" % (i + 1), B) for B in charging_post(*at, level)]
    return out + [("roof", B) for B in roof_things(level)]


def build_lod(level):
    obj = to_object(shop(level), "tmp_shop")
    obj.name = "{}_LOD{}".format(L.ASSET, level)
    obj.data.name = obj.name + "_mesh"
    loose = []
    for name, B in parts(level):
        bm = B.bm
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
        bad = [e for e in bm.edges if len(e.link_faces) != 2]
        if bad:
            raise ValueError("%s is open at %s" % (name, bad[0].verts[0].co))
        if bm.calc_volume(signed=True) <= 0.0:
            raise ValueError("%s is inside out" % name)
        loose.append((B, "tmp_" + name))
    ladder = RS.solids([LADDER], level, RS.Paint(L.ATLAS, patch=SB.patch_centre(L.PATCHES["steel"])),
                       extents=True)
    RS.append(obj, loose + ladder, check=True)
    return obj


# ===================================================================== checks
def lane_boxes():
    """Each lane and bay as a build-frame box (name, x0, x1, y0, y1, height)."""
    out = []
    for name, (x, z), (dx, dz), w, length, _open in LANES:
        ex, ez = x + dx * length, z + dz * length
        hx, hz = abs(dz) * w / 2.0, abs(dx) * w / 2.0
        out.append((name, min(x, ex) - hx, max(x, ex) + hx, -max(z, ez) - hz, -min(z, ez) + hz,
                    LANE_H))
    return out + [("bay%d" % (k + 1),) + b + (LANE_H,) for k, b in enumerate(BAYS)]


def lanes_clear(obj):
    """What of *obj* enters a lane or bay below its height, tested as
    triangles against each box."""
    me = obj.data
    me.calc_loop_triangles()
    e, bad = 1e-4, []
    for name, x0, x1, y0, y1, h in lane_boxes():
        lo, hi = (x0 + e, y0 + e, -1.0), (x1 - e, y1 - e, h - e)
        for t in me.loop_triangles:
            poly = [tuple(me.vertices[i].co) for i in t.vertices]
            for k in range(3):                         # clip the triangle to the box
                for lim, s in ((lo[k], 1.0), (hi[k], -1.0)):
                    cut = []
                    for a, b in zip(poly, poly[1:] + poly[:1]):
                        da, db = (a[k] - lim) * s, (b[k] - lim) * s
                        if da >= 0.0:
                            cut.append(a)
                        if da * db < 0.0:
                            f = da / (da - db)
                            cut.append(tuple(p + (q - p) * f for p, q in zip(a, b)))
                    poly = cut
            if poly:
                bad.append("%s: %s enters %s at (%.2f, %.2f, %.2f)" % (obj.name, "a face", name,
                                                                      *poly[0]))
                break
    return bad


def check_layout():
    """The constraints that are invisible in the numbers and plain once
    rendered; a list of what is wrong."""
    p = []
    w, h = L.OPENINGS["service"]
    p += DF.problems(L.FLOORS["entrance"], "the entrance", (*DOOR, 0.0, L.Z_HEAD),
                     L.DOOR_D["entrance"])
    svc = (SERVICE_S - w / 2.0, SERVICE_S + w / 2.0, 0.0, h)
    p += DF.problems(L.FLOORS["service"], "the service door", svc, L.DOOR_D["service"])
    if overlap(SIGN, EAVE, 0.05) or SIGN[3] > L.Z_TOP - L.FLASH - 0.01:
        p.append("the sign has no room between the eave and the flashing")
    p += RS.problems(LADDER, "the wall ladder", [("side window", *LEFT_WIN)])
    x0, x1, y0, y1, _h = PLANT
    for x, y, r in COWLS:
        if x0 - 0.6 < x < x1 + 0.6 and y0 - 0.6 < y < y1 + 0.6:
            p.append("a cowl crowds the roof plant")
    for cx, cy in ISLES:
        for (_n, a, b, c, d, _h) in lane_boxes()[:3]:
            if c + EPS < cy + L.ISLE_D / 2.0 and cy - L.ISLE_D / 2.0 < d - EPS:
                p.append("an island stands in a lane")
        if abs(abs(cx - CXM) - L.COL_U) > EPS or abs(abs(cy - CYM) - L.COL_V) > EPS:
            p.append("a column is off the painted soffit's")
    return p


def build_all():
    out = BUILD.build_all(check_layout, build_lod)
    bad = [b for level in range(4) for b in lanes_clear(BUILD.lod(level))]
    if bad:
        raise ValueError("a lane is not clear:\n  " + "\n  ".join(bad))
    return out


# ====================================================================== facts
def facts():
    """The sidecar's per-asset half, in the build frame. The footprint is the
    shop's walls: the canopy, the islands and the charging posts stand
    outside it, their outlines in notes.md."""
    door = model_facts.wall_door
    return {
        "hero": False, "dwellings": 0, "footprint": RING,
        "storeys": [(0.0, L.SHOP_X * L.SHOP_D)],
        "doors": [door("main", "entrance", *WALLS["front"], L.SHOP_X / 2.0, 0.0, *L.LEAF,
                       main=True),
                  door("service", "service", *WALLS["rear"], SERVICE_S, 0.0, *L.SERVICE_LEAF)],
        "passages": [model_facts.lane_passage(i, (x, -z), (dx, -dz), w, length, LANE_H, through)
                     for i, (x, z), (dx, dz), w, length, through in LANES],
    }


def render_views(out_dir, level=0, res=(1600, 1000)):
    """The working views CLAUDE.md asks for before export, and more at eye
    level; not committed."""
    return SB.render_views(BUILD, out_dir, level, res, figures=((3.0, 2.4), (-8.9, 8.4), (1.2, -10.7)),
                           views=(
        SB.AERIAL, SB.AERIAL_REAR,
        SB.look("street", (4.5, -34.0, 1.7), (4.0, 0.0, 2.9), 30.0),
        SB.look("street_w", (-19.0, -27.0, 1.7), (0.0, 0.0, 2.6), 30.0),
        SB.look("street_e", (24.0, -26.0, 1.7), (4.0, 0.0, 2.6), 30.0),
        SB.look("shop", (4.5, -7.5, 1.6), (4.5, 4.0, 2.5), 22.0),
        SB.look("driver", (12.0, -8.4, 1.25), (-0.5, -6.0, 3.0), 22.0),
        SB.look("pump", (3.6, -8.2, 1.6), (0.4, -11.6, 1.2), 30.0),
        SB.look("charging", (-9.0, -4.0, 1.7), (-9.0, 11.0, 1.7), 30.0),
        SB.look("rear_w", (-16.0, 24.0, 1.7), (2.0, 10.0, 2.6), 30.0)))


if __name__ == "__main__":
    BUILD.main(build_all, facts)
