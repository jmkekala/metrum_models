# SPDX-License-Identifier: GPL-3.0-or-later

"""Deterministic rebuild of puutavarakuivaamo_kolme_kammiota, all four LOD
tiers.

    blender --background source.blend --python build.py

builds, exports, renders preview.png and variants.png, and writes the facts
sidecar; `-- facts` and `-- variants` after it do one thing alone. Bake the
textures first (python3 facade_atlas.py export): the UVs index into the
atlas, and the renders read it.

A sawmill's drying kiln: three chambers side by side in one flat-roofed sheet
body, the fan level a step higher behind, two rows of vents on it; in front a
canopy on posts with loads of stickered boards waiting on rails; behind, a low
annex with the control room. Build frame: x along the front from its left
end, y back from the front plane, z up (facade_atlas.py); asset_build moves
the pivot to the plan's centre.

Construction. Disjoint closed solids in one mesh, GAP apart (mill_build). The
body and the annex are each one solid with its parapets and sunken decks. The
canopy, its slab and the annex's rear wall set the four sides of the plan on
every tier.
"""

import importlib
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import facade_atlas as L  # noqa: E402  (layout constants shared with the atlas)
importlib.reload(L)       # an interactive session must not keep a stale layout

sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "scripts"))
from mathutils import Vector  # noqa: E402

import asset_build  # noqa: E402
import door_floor as DF  # noqa: E402
import mill_build as MB  # noqa: E402
import model_facts  # noqa: E402
import roof_safety as RS  # noqa: E402
import shell_build as SB  # noqa: E402
from mill_build import GAP, Item  # noqa: E402
from shell_build import Frame  # noqa: E402

asset_build.check_toolchain()
BUILD = asset_build.Asset(L.ASSET, HERE, L.VARIANTS, L.DEFAULT_VARIANT, tint=L.LIT_FACTOR)
K = MB.Kit(L.ATLAS, L.R, L.PATCHES)
P = K.P

XE, YE = 15.2, 17.2                             # the plan's far sides
X0, X1 = 0.1, 15.1                              # the body's side walls
YF, YS, YB = 5.3, 8.3, 13.9                     # its front, the fan level's front, its rear
ZB, ZL, ZF = L.Z_BASE, 6.5, L.Z_TOP             # the sheet's foot, the two parapets' tops
RIM, SINK, FL, C = 0.22, 0.30, 0.25, 0.16       # a parapet's thickness, its deck's depth; flashings
AX0, AX1, AZ = 5.6, 14.3, 3.6                   # the annex: its sides, its parapet's top
CENTRES = [X0 + L.CHAMBER * (k + 0.5) for k in range(3)]
T = DF.T                                        # the canopy's slab


def cut(level):
    """Openings are recessed on the close tiers and painted flush after."""
    return level < 2


def flat(z):
    return lambda x, y: (x, y, z)


def on(name, ax, ay, dx, dy):
    """Region *name* laid with U from coordinate *ax* less *dx*, V from *ay*
    less *dy*."""
    x, y, _w, _h, p = L.R[name]
    return lambda co: (x + (co[ax] - dx) * p, y + (co[ay] - dy) * p)


# ================================================================= the walls
def bands(fr, u):
    """The concrete's and the sheet's UVs on wall *fr*, from *u* metres on."""
    return (lambda co: ((fr.s_of(co) + u) * L.PPM, L.CONC_Y0 + co.z * L.PPM),
            lambda co: ((fr.s_of(co) + u) * L.PPM, L.SHEET_Y0 + (co.z - ZB) * L.SHEET_P))


def wall(S, B, fr, u, top, items, level, ends=(True, True)):
    """A wall *top* high on frame *fr*: foot, sheet, pale corners and the
    parapet's flashing, round its openings."""
    ln = fr.L
    conc, sheet = bands(fr, u)
    for i in items:
        i.add(K, S, B, fr, cut(level))
    a, b = C if ends[0] else 0.0, ln - (C if ends[1] else 0.0)
    low = sorted((i for i in items if i.foot), key=lambda i: i.s)
    stops = [0.0] + [q for i in low for q in i.hole[:2]] + [ln]
    line = [(a, ZB)]
    for p, q in zip(stops[::2], stops[1::2]):
        S.rect(fr.P, p, q, 0.0, ZB, conc)
    for i in low:
        a0, a1, _b0, b1 = i.hole
        line += [(a0, ZB), (a0, b1), (a1, b1), (a1, ZB)]
    if ends[0]:
        S.rect(fr.P, 0.0, a, ZB, top, P("edge"))
    if ends[1]:
        S.rect(fr.P, b, ln, ZB, top, P("edge"))
    S.rect(fr.P, a, b, top - FL, top, P("edge"))
    S.add(fr.P, line + [(b, ZB), (b, top - FL), (a, top - FL)], sheet,
          [SB.rect_poly(i.hole) for i in items if not i.foot])


def deck(S, x0, x1, y0, y1, top, region, open_rear=False, sink=SINK):
    """A deck sunk behind parapets round x0..x1, y0..y1; *open_rear* where a
    higher wall stands instead of the parapet at y1. Without a *sink* it is
    level with them, which are then paint alone."""
    zd = top - sink
    b = y1 if open_rear else y1 - RIM
    out = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    inn = [(x0 + RIM, y0 + RIM), (x1 - RIM, y0 + RIM), (x1 - RIM, b), (x0 + RIM, b)]
    for k in (0, 1, 2, 3):
        j = (k + 1) % 4
        if k == 2 and open_rear:
            continue
        S.add(flat(top), [out[k], out[j], inn[j], inn[k]], P("edge"))
        if sink:
            fr = Frame(inn[j], inn[k])
            S.rect(fr.P, 0.0, fr.L, zd, top, P("reveal"))
    S.rect(flat(zd), inn[0][0], inn[1][0], inn[0][1], b, on(region, 0, 1, inn[0][0], inn[0][1]))


def body(level):
    """The chambers under the fan level, as one solid."""
    S, B = MB.Shell(), K.builder()
    front = Frame((X0, YF), (X1, YF))
    for k in range(3):
        S.rect(front.P, k * L.CHAMBER, (k + 1) * L.CHAMBER, 0.0, L.BAY_H,
               K.region(front, "bay", k * L.CHAMBER, 0.0))
    ln = X1 - X0
    S.rect(front.P, 0.0, ln, L.BAY_H, ZL - FL, bands(front, 0.0)[1])
    S.rect(front.P, 0.0, ln, ZL - FL, ZL, P("edge"))
    # the sides, a step in their tops
    for x, sgn in ((X0, -1), (X1, 1)):
        fr = Frame((x, YB), (x, YF)) if sgn < 0 else Frame((x, YF), (x, YB))

        def s(y, sgn=sgn):
            return YB - y if sgn < 0 else y - YF
        conc, sheet = bands(fr, 7.0 if sgn < 0 else 3.4)
        S.rect(fr.P, 0.0, fr.L, 0.0, ZB, conc)
        e = P("edge")
        S.add(fr.P, [(s(YF), ZB), (s(YF + C), ZB), (s(YF + C), ZL), (s(YF), ZL)], e)
        S.add(fr.P, [(s(YB - C), ZB), (s(YB), ZB), (s(YB), ZF), (s(YB - C), ZF)], e)
        S.add(fr.P, [(s(YF + C), ZL - FL), (s(YB - C), ZL - FL), (s(YB - C), ZL), (s(YF + C), ZL)], e)
        c = C if level < 3 else 0.0             # the step's own flashing
        if c:
            S.add(fr.P, [(s(YS), ZL), (s(YS + c), ZL), (s(YS + c), ZF), (s(YS), ZF)], e)
        S.add(fr.P, [(s(YS + c), ZF - FL), (s(YB - C), ZF - FL), (s(YB - C), ZF), (s(YS + c), ZF)], e)
        S.add(fr.P, [(s(YS + c), ZL), (s(YB - C), ZL), (s(YB - C), ZF - FL), (s(YS + c), ZF - FL)], sheet)
        S.add(fr.P, [(s(YF + C), ZB), (s(YB - C), ZB), (s(YB - C), ZL - FL), (s(YF + C), ZL - FL)], sheet)
    wall(S, B, Frame((X1, YB), (X0, YB)), 2.0, ZF, [], level)
    # the fan level's front, down to the lower deck between its parapets
    fan = Frame((X0, YS), (X1, YS))
    sink = SINK if level < 3 else 0.0
    zd = ZL - sink
    sheet = bands(fan, 0.0)[1]
    lou = [Item("louvre", c - X0, 6.72, (1.6, 0.8), 0.0, 0.0) for c in CENTRES]
    for i in lou:
        i.add(K, S, B, fan, False)
    foot = [(RIM, zd), (ln - RIM, zd), (ln - RIM, ZL)] if sink else []
    c = C if level < 3 else 0.0
    S.add(fan.P, foot + [(ln - c, ZL), (ln - c, ZF - FL), (c, ZF - FL), (c, ZL)] + ([(RIM, ZL)] if sink else []),
          sheet, [SB.rect_poly(i.hole) for i in lou])
    S.rect(fan.P, c, ln - c, ZF - FL, ZF, P("edge"))
    if c:
        for a in (0.0, ln - c):
            S.rect(fan.P, a, a + c, ZL, ZF, P("edge"))
    deck(S, X0, X1, YF, YS, ZL, "low", True, sink)
    deck(S, X0, X1, YS, YB, ZF, "fan", sink=sink)
    S.build(B)
    SB.close_solid(B, P("conc"), count=1)
    return B


# ================================================================= the annex
RIGHT, REAR = Frame((AX1, YB + GAP), (AX1, YE)), Frame((AX1, YE), (AX0, YE))
ENTRY = Item("entry", 0.80, 0.0, L.ENTRY, L.ENTRY_D, L.CASE, True, L.FLOORS["entry"])
WIN_R = Item("win", 2.35, 0.9, L.WIN, L.WIN_D, L.CASE)
WINS = [Item("win2", s, 0.9, L.WIN2, L.WIN_D, L.CASE) for s in (1.6, 4.35)]
VENT_R = Item("louvre", 7.2, 1.9, (1.6, 0.8), 0.0, 0.0)


def annex(level):
    """The control room and the heat plant, low behind the chambers."""
    S, B = MB.Shell(), K.builder()
    y0 = YB + GAP
    wall(S, B, RIGHT, 0.0, AZ, [ENTRY, WIN_R], level, (False, True))
    wall(S, B, REAR, 5.0, AZ, WINS + [VENT_R][:level < 3], level)
    wall(S, B, Frame((AX0, YE), (AX0, y0)), 3.0, AZ, [], level, (level < 3, False))
    fr = Frame((AX0, y0), (AX1, y0))            # against the body: a closure face
    S.rect(fr.P, 0.0, fr.L, 0.0, AZ, P("dark"))
    deck(S, AX0, AX1, y0, YE, AZ, "fan", sink=SINK if level < 3 else 0.0)
    S.build(B)
    SB.close_solid(B, P("conc"), count=1)
    return B


# ================================================================ the canopy
ZC, FT = 5.12, 0.16                             # the fascia's foot, its thickness
RF, RB, RT = 5.72, 5.92, 0.22                   # the roof's top, front and rear, its thickness
POSTS = (0.2, 5.1, 10.1, 15.0)
PY = 0.37                                       # the posts' line


def under(y):
    """The canopy roof's underside at depth *y*."""
    return RF - RT + (RB - RF) * (y - FT) / (YF - GAP - FT)


def canopy(level):
    """The roof with its fascia and the sign, as one solid; the slab; posts
    and beams."""
    S, B = MB.Shell(), K.builder()
    yb, zt = YF - GAP, ZC + L.FASCIA_H
    front = Frame((0.0, 0.0), (XE, 0.0))
    a, b = L.FASCIA, XE - L.FASCIA
    S.rect(front.P, 0.0, a, ZC, zt, K.region(front, "fascia", 0.0, ZC))
    S.rect(front.P, a, b, ZC, zt, K.region(front, "sign", a, ZC))
    S.rect(front.P, b, XE, ZC, zt, K.region(front, "fascia", b, ZC))
    ring = [(0.0, ZC), (FT, ZC), (FT, RF - RT), (yb, RB - RT), (yb, RB), (FT, RF), (FT, zt), (0.0, zt)]
    top = on("canopy", 0, 1, 0.0, FT)
    e, so, dk = P("edge"), P("soffit"), P("steeld")
    fns = [so, dk, dk, P("dark"), top, P("reveal"), e]
    for (p, q), fn in zip(list(zip(ring, ring[1:])), fns):
        S.add(lambda x, t, p=p, q=q: (x, p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t),
              [(0.0, 0.0), (XE, 0.0), (XE, 1.0), (0.0, 1.0)], fn)
    for x in (0.0, XE):
        S.add(lambda y, z, x=x: (x, y, z), ring, e)
    out = [S.build(B)]
    # the slab, a picture a chamber
    S, B = MB.Shell(), K.builder()
    if level < 3:
        stops = (0.0, X0 + L.CHAMBER, X0 + 2 * L.CHAMBER, XE)
        for k in range(3):
            S.rect(flat(T), stops[k], stops[k + 1], 0.0, yb,
                   on("slab", 0, 1, CENTRES[k] - L.SLAB_BAY[0] / 2.0, 0.0))
    else:                                       # the slab between two rails, drawn out
        sx, sy, sw, _sh, sp = L.R["slab"]
        S.rect(flat(T), 0.0, XE, 0.0, yb, lambda co: (sx + sw * (0.29 + 0.42 * co[0] / XE), sy + co[1] * sp))
    cs = [(0.0, 0.0), (XE, 0.0), (XE, yb), (0.0, yb)]
    for p, q in SB.edges(cs):
        fr = Frame(p, q)
        S.rect(fr.P, 0.0, fr.L, 0.0, T, P("conc"))
    S.add(flat(0.0), cs, P("conc"))
    out.append(S.build(B))
    st = P("steel")
    h, w = 0.24, 0.11
    for x in POSTS:
        zp = under(PY - w) - GAP
        if level < 3:                           # a beam from the post back to the wall
            zp = under(FT + 0.03) - 0.012 - h
            out.append(K.bar((x, FT + 0.03, zp + h / 2), (x, YF - 0.03, under(YF - 0.03) - 0.012 - h / 2),
                             0.14, h, st))
            zp -= 0.004
        if level < 3:
            out.append(K.box(x - w, x + w, PY - w, PY + w, T + GAP, zp, st))
        else:                                   # three-sided, flat to the front
            ring = [(x - w, PY - w), (x + w, PY - w), (x, PY + w)]
            out.append(K.extrude(ring, lambda p, q, z: (p, q, z), T + GAP, zp, st, st))
    if level < 3:                               # the lifting rail and its carriage
        out.append(K.box(0.3, XE - 0.3, YF - 0.24, YF - GAP, L.RAIL[0], L.RAIL[1], st, P("steeld")))
    if cut(level):
        out.append(K.box(CENTRES[1] - 0.7, CENTRES[1] + 0.7, YF - 0.34, YF - 0.06, L.RAIL[1] + GAP,
                         L.RAIL[1] + 0.26, P("steel"), P("steeld")))
    for x in CENTRES:                           # a lamp under the fascia before each chamber
        z = ZC - GAP
        if level < 3:
            s = [P("lamp"), P("edge"), P("lamp"), P("edge")]
            out.append(K.box(x - 0.5, x + 0.5, 0.015, 0.215, z - 0.13, z, s, P("edge"), P("lamp")))
        else:
            out.append(K.extrude([(0.015, z), (0.115, z - 0.17), (0.215, z)], lambda q, zz, u: (u, q, zz),
                                 x - 0.5, x + 0.5, P("lamp"), P("edge")))
    return out


# =========================================================== timber and vents
# the loads: chamber, the front of the load, the picture on its long side
LOADS = ((0, 0.85, "load0"), (0, 2.75, "load1"), (2, 1.55, "load1"))
TROLLEY = 0.32


def load(k, y, pic, level):
    """Three packages of stickered boards on a rail trolley."""
    ln, dp, h = L.LOAD
    x0, x1, y1 = CENTRES[k] - ln / 2, CENTRES[k] + ln / 2, y + dp
    z = T + TROLLEY + GAP
    front, rear = Frame((x0, y), (x1, y)), Frame((x1, y1), (x0, y1))
    right, left = Frame((x1, y), (x1, y1)), Frame((x0, y1), (x0, y))
    other = "load1" if pic == "load0" else "load0"
    fns = [K.region(front, pic, 0.0, z), K.region(right, "loadend", 0.0, z),
           K.region(rear, other, 0.0, z), K.region(left, "loadend", 0.0, z)]
    top = on("loadtop", 0, 1, x0, y)
    if level == 3:                              # two in a row are one block
        if (k, y) != min(q[:2] for q in LOADS if q[0] == k):
            return []
        y1 = max(q[1] for q in LOADS if q[0] == k) + dp
        lo, k = T + GAP, h / (h + z - T - GAP)  # drawn down over the trolley

        def drawn(fn):
            return lambda co: fn(Vector((co[0], co[1], z + (co[2] - lo) * k)))
        ex, ey, ew, _eh, ep = L.R["loadend"]
        fns[1] = fns[3] = lambda co: (ex + (co[1] - y) / (y1 - y) * ew, ey + (co[2] - z) * ep)
        fns = [drawn(fn) for fn in fns]
        top = P("bearer")
        return [K.box(x0, x1, y, y1, T + GAP, z + h, fns, top, P("dark"))]
    out = [K.box(x0 + 0.15, x1 - 0.15, y + 0.1, y1 - 0.1, T + GAP, z - GAP, P("steeld"))]
    if level:
        return out + [K.box(x0, x1, y, y1, z, z + h, fns, top, P("dark"))]
    for i in range(3):                          # one a little askew on the other
        u = [0.07 * (float(L.atlas.hash_unit(61, k, int(y * 10), i, j)) - 0.5) for j in (0, 1)]
        z0 = z + i * L.PACK
        out.append(K.box(x0 + u[0], x1 + u[0], y + u[1], y1 + u[1], z0 + (GAP if i else 0.0), z0 + L.PACK,
                         fns, top, P("dark")))
    return out


VENT_X = [c + d for c in CENTRES for d in (-1.25, 1.25)]
VENT_Y = (9.75, 12.45)
VENT_H, CAP = 1.3, 9.42                         # a shaft's height over the deck, its cap's top


def vents(level):
    out = []
    zd = ZF - (SINK if level < 3 else 0.0) + GAP
    x, y, w, h, _p = L.R["vent"]
    g = P("galv")
    for cy in VENT_Y:
        for cx in VENT_X:
            half = 0.32 if level < 3 else 0.41
            z1 = zd + VENT_H if level < 3 else 9.30
            sides = []
            for ax, sgn in ((0, 1), (1, 1), (0, -1), (1, -1)):      # U along each side in turn
                c = (cx, cy)[ax]
                sides.append(lambda co, ax=ax, c=c, sgn=sgn: (
                    x + 0.5 + (0.5 + sgn * (co[ax] - c) / (2 * half)) * (w - 1.0),
                    y + h - 0.5 - (z1 - co[2]) / VENT_H * (h - 1.0)))
            out.append(K.box(cx - half, cx + half, cy - half, cy + half, zd, z1, sides, g, g))
            if level < 3:
                r = 2 ** 0.5
                rings = [(0.50 * r, z1 + GAP), (0.50 * r, z1 + 0.12), (0.22 * r, CAP)] if level < 2 else \
                    [(0.50 * r, z1 + GAP), (0.30 * r, CAP)]
                out.append(K.drum(cx, cy, rings, 4, g, g))
    return out


# =============================================================== small things
def fittings(level):
    """The entrance's canopy and lamp, and the heating pipes from the annex up
    the body's rear wall."""
    out = []
    a, b, z = YB + 0.05, YB + 1.75, 2.42
    x = AX1 + GAP
    if level < 3:
        ring = [(x, z), (15.05, z), (15.05, z + 0.12), (x, z + 0.24)]
        out.append(K.extrude(ring, lambda q, zz, y: (q, y, zz), a, b,
                             [P("soffit"), P("edge"), P("steeld"), P("dark")], P("edge")))
        out.append(K.box(x, x + 0.14, YB + 0.55, YB + 1.05, z + 0.32, z + 0.46,
                         [P("edge"), P("lamp"), P("edge"), P("edge")], P("edge"), P("lamp")))
        n = (8, 6, 4)[level]
        zd = AZ - SINK + GAP
        for q in (6.6, 7.2):
            y = YB + 0.46
            out.append(K.drum(q, y, [(0.18, zd), (0.18, 6.9)], n, P("galv"), P("galvd")))
            out.append(K.box(q - 0.24, q + 0.24, YB + GAP, y + 0.24, 6.9 + GAP, 7.36, P("galv")))
    else:                                       # the two pipes as one three-sided casing
        y = YB + GAP
        out.append(K.extrude([(6.42, y), (6.9, YB + 0.62), (7.38, y)], lambda p, q, zz: (p, q, zz),
                             AZ + GAP, 7.36, P("galv"), P("galv")))
    return out


LADDER = RS.WallLadder(RS.Eave((X1, YB), (X0, YB), ZF, 0.0, ZF, 0.0), X1 - 2.6, lean=True)
CAGED = RS.Cage(LADDER)
PAINT = RS.Paint(L.ATLAS, strip=L.PIPE_STRIP)


# ================================================================== assembly
def build_lod(level):
    parts = [body(level), annex(level)] + canopy(level) + [B for q in LOADS for B in load(*q, level)] \
        + vents(level) + fittings(level)
    if os.environ.get("TRIS"):
        print("TRIS", level, [sum(len(f.verts) - 2 for f in B.bm.faces) for B in parts])
    return MB.assemble("%s_LOD%d" % (L.ASSET, level), parts, RS.solids([LADDER, CAGED], level, PAINT))


# ==================================================================== checks
def check_layout():
    """What has to agree before any geometry is worth looking at."""
    bad = []
    for name, fr, items in (("right", RIGHT, [ENTRY, WIN_R]), ("rear", REAR, WINS + [VENT_R])):
        for i, o in enumerate(items):
            if o.hole[0] < 0.02 or o.hole[1] > fr.L - C or o.hole[3] > AZ - FL - 0.05:
                bad.append("%s: %s leaves its wall" % (name, o.name))
            if o.floor:
                bad += DF.problems(o.floor, o.name, o.rect, o.depth)
            bad += ["%s: %s and %s are within 0.10 m" % (name, o.name, q.name)
                    for q in items[i + 1:] if SB.overlap(o.hole, q.hole, 0.10)]
    for k, y, _pic in LOADS:
        if y < PY + 0.25 or y + L.LOAD[1] > YF - 0.4:
            bad.append("the load before chamber %d stands in its posts or its door" % k)
    if T + TROLLEY + L.LOAD[2] > under(PY) - 0.6:
        bad.append("a load is as high as the beams")
    rear = [("annex", X1 - AX1, X1 - AX0)]
    bad += RS.problems(LADDER, "the wall ladder", rear) + RS.problems(CAGED, "its cage", rear)
    return bad


def build_all():
    """Build every tier; the tier bookkeeping is asset_build's."""
    return BUILD.build_all(check_layout, build_lod)


# ===================================================================== facts
def facts():
    """The facts sidecar's per-asset half, in the build frame. The footprint
    is the body's and the annex's outer walls; the canopy stands before them,
    within the bounds. One storey: the chambers and the annex. Of the three
    lifting panels only the middle one is stated, as a goods door: before the
    others stand loads, so nothing drives up to them."""
    t = 0.2
    area = (X1 - X0 - 4 * t) * (YB - YF - 2 * t) + (AX1 - AX0 - 2 * t) * (YE - YB - t)
    return {
        "hero": False, "dwellings": 0,
        "footprint": [(X0, YF), (X1, YF), (X1, YB), (AX1, YB), (AX1, YE), (AX0, YE), (AX0, YB), (X0, YB)],
        "storeys": [(0.0, area)],
        "doors": [model_facts.wall_door("control", "entrance", (AX1, YB), (AX1, YE), ENTRY.s + GAP, 0.0,
                                        *L.ENTRY, True),
                  model_facts.wall_door("chamber_2", "vehicle", (X0, YF), (X1, YF), CENTRES[1] - X0, 0.0,
                                        *L.DOOR, floor=T, storey=0)],
        "passages": [],
    }


if __name__ == "__main__":
    BUILD.main(build_all, facts)
