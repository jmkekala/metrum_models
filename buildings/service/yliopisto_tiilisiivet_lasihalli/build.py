# SPDX-License-Identifier: GPL-3.0-or-later

"""Deterministic rebuild of yliopisto_tiilisiivet_lasihalli, all four LOD tiers.

    python3 facade_atlas.py export                 # the textures, first
    blender --background source.blend --python build.py

builds, exports, renders preview.png and variants.png, and writes the facts
sidecar; `-- facts` and `-- variants` after it do one thing alone.

A Finnish university building of about 2018, a composite: two wings of
red-brown brick under roofs that fall toward a glass hall between them, and a
metal volume hung in the hall's front over the way in. Build frame: x along
the street front from its left end, y back from the wings' front walls, z up
(facade_atlas.py); asset_build moves the pivot to the plan's centre.

Construction. Wings, hall and volume are one closed shell, laid face by face,
so no wall is buried where they meet; the walls go up in rows, a storey each,
because every storey samples the same band of brick. Canopies, mullion fins,
the lantern, the roof plant and the ladder are closed solids of their own, GAP
apart from it (mill_build).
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
import asset_build  # noqa: E402
import door_floor as DF  # noqa: E402
import mill_build as MB  # noqa: E402
import model_facts  # noqa: E402
import roof_safety as RS  # noqa: E402
import shell_build as SB  # noqa: E402
from mathutils import Vector  # noqa: E402
from mill_build import GAP, true_r  # noqa: E402
from shell_build import Frame, rect_poly  # noqa: E402

asset_build.check_toolchain()
BUILD = asset_build.Asset(L.ASSET, HERE, L.VARIANTS, L.DEFAULT_VARIANT, tint=L.LIT_FACTOR)
K = MB.Kit(L.ATLAS, L.R, L.PATCHES)
P = K.P
PAINT = RS.Paint(L.ATLAS, strip=L.PIPE_STRIP)
PPM, EPS = L.PPM, 1e-6

XA, XB, XC, LY = L.XA, L.XB, L.XC, L.LY
Y0, Y1 = L.HALL_Y
PROUD, RIM, SINK = 0.05, 0.40, 0.45             # a coping past its wall, its width inside, the felt under it
LIP, HALL_RIM, HALL_ROOF = 0.25, 0.40, 14.10    # the hall's roof edge past its glass, its width, its felt
WELL_Z = 14.0                                   # the plant wells' floors
BX0, BX1, BY0, BY1 = L.BOX
WELLS = {"left": (6.0, 17.0), "right": (7.0, 16.0)}     # each plant well, front to rear


def coping(x):
    """The raking tops: each wing's coping over plan coordinate *x*."""
    return L.LOW_L + L.TAN * (XA - x) if x < (XA + XB) / 2 else L.LOW_R + L.TAN * (x - XB)


def flat(level):
    """The narrow windows and the wide lights lie flush from this tier on."""
    return level >= 2


# ================================================================== the walls
def brick(fr):
    """The brick on wall *fr*, by the storey a point stands in; into a reveal
    it turns the corner."""
    def at(row):
        return lambda co: L.brick_uv(fr.s_of(co) + abs(fr.out_of(co)), co.z, row)
    return at


def far_wall(fr):
    """LOD3's whole wall over the foot: brick too far off to show a course."""
    x, y, w, h, _p = L.R["far_wall"]
    return lambda co: (x + fr.s_of(co) / LY * w, y + (co.z - L.FOOT) / 19.0 * h)


def squeezed(fr, z0, z1):
    """The brick on LOD1's cheek past a floor line, its courses stretched to
    fit the band."""
    k = (L.BRICK_H - 8.0) / (z1 - z0)
    return lambda co: ((fr.s_of(co) + abs(fr.out_of(co))) * PPM, L.BRICK_Y0 + 4.0 + (co.z - z0) * k)


def foot_uv(fr):
    return lambda co: ((fr.s_of(co) + abs(fr.out_of(co))) * PPM, L.FOOT_Y0 + co.z * PPM)


class Hole:
    """One opening as this tier cuts it: its rect on the wall and the atlas
    region it shows."""

    def __init__(self, kind, region, s, z, size, level):
        self.kind, self.region, self.level = kind, region, level
        self.rect = (s, s + size[0], z, z + size[1])
        self.floor = L.FLOORS["exit"] if kind == "exit" else None
        self.cut = level < 1 if kind == "exit" else not region.startswith("far_")
        self.depth = L.EXIT_D if kind == "exit" else L.REVEAL

    def add(self, S, fr):
        s0, s1, z0, z1 = self.rect
        fn = K.region(fr, self.region, s0, z0)
        if not self.cut:
            S.rect(fr.P, *self.rect, fn)
            return
        d = self.depth
        zf = z0
        if self.floor:
            zf = z0 + DF.T
            slab = DF.uv(fr, self.floor, s0)
            S.rect(fr.P, s0, s1, z0, zf, slab)
        else:
            slab = P("edge")
        cuts = [zf] + [z for z in L.ROWS if zf + EPS < z < z1 - EPS] + [z1]
        one = self.level > 0 and not self.floor and len(cuts) > 2
        if one:
            cuts = [zf, z1]
        S.rect(lambda s, o: fr.P(s, zf, -o), s0, s1, 0.0, d, slab)
        S.rect(lambda s, o: fr.P(s, z1, -o), s0, s1, 0.0, d, brick(fr)(row_of(z1 - EPS)))
        for a, b in zip(cuts, cuts[1:]):
            r = row_of((a + b) / 2)
            uv = squeezed(fr, a, b) if one else foot_uv(fr) if r < 0 else brick(fr)(r)
            for s in (s0, s1):
                S.rect(lambda o, z, s=s: fr.P(s, z, -o), 0.0, d, a, b, uv)
        S.rect(lambda s, z: fr.P(s, z, -d), s0, s1, zf, z1, fn)


def row_of(z):
    """The storey of brick at height *z*; -1 in the concrete foot."""
    return sum(1 for q in L.ROWS if q <= z) - 1


def holes(name, level):
    """A wall's openings; a far tier takes each group whole, as one picture,
    and LOD1 so the narrow ground windows off the street front."""
    out, k = [], 0
    for what, s, n in L.WALLS[name][2]:
        if what == "exit":
            out.append(Hole("exit", "exit", s, 0.0, L.EXIT, level))
            continue
        _most, w, pitch, foot, high, _p = L.FAR[what]
        if flat(level) or level == 1 and what == "ground" and "front" not in name:
            out.append(Hole(what, "far_" + what, s, foot, (L.abreast(n, w, pitch), high), level))
            continue
        if what in L.STACKS:
            stack = [(kind, L.STOREYS[f] + L.SILL) for kind, f in L.STACKS[what]]
        else:
            stack = [("bay" if what == "bay" else "single", foot)]
        for kind, z in stack:
            for i in range(n):
                region = kind if kind in L.R else "%s%d" % (kind, k % L.COPIES[kind])
                out.append(Hole(kind, region, s + i * pitch, z, L.SIZES[kind], level))
                k += 1
            k += 1
    return out


def piece(S, fr, s0, s1, z0, z1, rects, uv, top=None):
    """Wall *fr* from s0 to s1 and z0 to z1, less *rects*, under the raking
    line *top*, (height at s0, at s1), where that is lower."""
    inside = sorted(r for r in rects if r[0] < s1 - EPS and r[1] > s0 + EPS and r[2] < z1 - EPS and r[3] > z0 + EPS)
    for r in inside:                            # one as tall as the row parts it
        if r[2] < z0 + EPS and r[3] > z1 - EPS:
            rest = [q for q in inside if q is not r]
            piece(S, fr, s0, r[0], z0, z1, rest, uv, top)
            piece(S, fr, r[1], s1, z0, z1, rest, uv, top)
            return
    line = [(s0, z0)]
    for a, b, _lo, hi in [r for r in inside if r[2] < z0 + EPS]:
        line += [(a, z0), (a, hi), (b, hi), (b, z0)]
    line.append((s1, z0))
    if top:
        h = lambda s: top[0] + (top[1] - top[0]) * (s - s0) / (s1 - s0)      # noqa: E731
        a, b = h(s0), h(s1)
        if max(a, b) <= z0 + EPS:
            return
        meet = lambda z: s0 + (z - a) * (s1 - s0) / (b - a)                  # noqa: E731
        if min(a, b) < z0 - EPS:                # the line leaves through the row's foot
            line = [(s0, z0), (meet(z0), z0)] if a > b else [(meet(z0), z0), (s1, z0)]
        if b >= z0 - EPS:
            line.append((s1, min(b, z1)))
        if (a > z1 + EPS) != (b > z1 + EPS):
            line.append((meet(z1), z1))
        if a >= z0 - EPS:
            line.append((s0, min(a, z1)))
    else:
        line.append((s1, z1))
        for a, b, lo, _hi in reversed([r for r in inside if r[3] > z1 - EPS]):
            line += [(b, z1), (b, lo), (a, lo), (a, z1)]
        line.append((s0, z1))
    whole = [rect_poly(r) for r in inside if r[2] > z0 + EPS and r[3] < z1 - EPS]
    S.add(fr.P, line, uv, whole)


def rows(S, fr, s0, s1, z0, z1, rects=(), top=None, level=0):
    """The same in rows, a storey of brick each over the concrete foot; LOD3's
    wall is one piece over it."""
    if z0 < L.FOOT:
        piece(S, fr, s0, s1, z0, L.FOOT, rects, foot_uv(fr))
    if level == 3:
        piece(S, fr, s0, s1, max(z0, L.FOOT), z1, rects, far_wall(fr), top)
        return
    for r, a in enumerate(L.ROWS):
        b = L.ROWS[r + 1] if r + 1 < len(L.ROWS) else 99.0
        if a < z1 - EPS and b > z0 + EPS:
            rake = top if top and min(top) < b - EPS else None
            piece(S, fr, s0, s1, max(a, z0), min(b, z1), rects, brick(fr)(r), rake)


def facades(S, level):
    c = L.COPING
    for name, (p, q, _items) in L.WALLS.items():
        fr, cut = Frame(p, q), holes(name, level)
        ends = (coping(p[0]) - c, coping(q[0]) - c)
        level_top = abs(ends[0] - ends[1]) < EPS
        rows(S, fr, 0.0, fr.L, 0.0, max(ends), [h.rect for h in cut], None if level_top else ends, level)
        for h in cut:
            h.add(S, fr)
    for x in (XA, XB):                          # the wings' walls to the hall, round its section
        fr = Frame((x, 0.0), (x, LY)) if x == XA else Frame((x, LY), (x, 0.0))
        z0, z1 = L.HALL_EDGE
        over = ((Y0 - LIP + HALL_RIM, Y1 + LIP - HALL_RIM, HALL_ROOF, z1),) if level < 3 else ()
        for a, b, lo, hi in ((0.0, Y0, 0.0, z0), (0.0, Y0 - LIP, z0, z1), (Y1, LY, 0.0, z0), (Y1 + LIP, LY, z0, z1),
                             *over, (0.0, LY, z1, coping(x) - c)):
            s = (a, b) if x == XA else (LY - b, LY - a)
            rows(S, fr, *s, lo, hi, level=level)


# ================================================================== the roofs
def loop(S, ring, za, zb, uv):
    """Upright faces round a plan *ring* between two heights over it."""
    for (ax, ay), (bx, by) in SB.edges(ring):
        a0, b0, a1, b1 = za(ax), za(bx), zb(ax), zb(bx)
        S.add(lambda t, w, ax=ax, ay=ay, bx=bx, by=by, a0=a0, b0=b0, a1=a1, b1=b1: (
            ax + (bx - ax) * t, ay + (by - ay) * t,
            (a0 + (b0 - a0) * t) * (1 - w) + (a1 + (b1 - a1) * t) * w), rect_poly((0.0, 1.0, 0.0, 1.0)), uv)


def wing_roof(S, side, level):
    """The raking coping, the felt behind it and the plant well sunk in it;
    LOD3's felt lies level with the coping, in one piece, the wells drawn."""
    x0, x1 = (0.0, XA) if side == "left" else (XB, XC)
    walls = rect_poly((x0, x1, 0.0, LY))
    outer = rect_poly((x0 - PROUD, x1 + PROUD, -PROUD, LY + PROUD))
    inner = rect_poly((x0 + RIM, x1 - RIM, RIM, LY - RIM))
    # straight past the wall's end, over the hall too, where coping() turns
    f = (lambda x: L.LOW_L + L.TAN * (XA - x)) if side == "left" else (lambda x: L.LOW_R + L.TAN * (x - XB))
    under, roof = (lambda x: f(x) - L.COPING), (lambda x: f(x) - SINK)
    if level == 3:
        for (p, q), (g, h) in zip(SB.edges(walls), SB.edges(outer)):    # the coping leans out to its edge
            S.add(lambda t, w, p=p, q=q, g=g, h=h: tuple(
                (p[i] + (q[i] - p[i]) * t) * (1 - w) + (g[i] + (h[i] - g[i]) * t) * w for i in (0, 1)) + (
                (under(p[0]) + (under(q[0]) - under(p[0])) * t) * (1 - w)
                + (f(g[0]) + (f(h[0]) - f(g[0])) * t) * w,), rect_poly((0.0, 1.0, 0.0, 1.0)), P("edge"))
        a, b = well_x(side)
        y0, y1 = WELLS[side]
        S.add(lambda x, y: (x, y, f(x)), outer,
              lambda co: (co.y * PPM / 2, L.FELT_Y0 + 4 + (co.x - x0 + PROUD) * 4.0), [rect_poly((a, b, y0, y1))])
        u, v, pw, ph, _p = L.R["far_well"]      # the plant in its well, drawn flush
        S.rect(lambda x, y: (x, y, f(x)), a, b, y0, y1,
               lambda co: (u + (co.x - a) / (b - a) * pw, v + (co.y - y0) / (y1 - y0) * ph))
        return
    S.add(lambda x, y: (x, y, under(x)), outer, P("under"), [walls])
    loop(S, outer, under, f, P("edge"))
    S.add(lambda x, y: (x, y, f(x)), outer, P("edge"), [inner])
    loop(S, inner, roof, f, P("upstand"))
    low = x1 - RIM if side == "left" else x0 + RIM
    way = -1.0 if side == "left" else 1.0
    far = abs((x0 + RIM if side == "left" else x1 - RIM) - low)
    y0, y1 = WELLS[side]
    k = 0
    while k * L.FELT_H < far - EPS:
        a, b = low + way * k * L.FELT_H, low + way * min(far, (k + 1) * L.FELT_H)
        a, b = min(a, b), max(a, b)
        strip = lambda co, k=k: felt(co, low, k)                             # noqa: E731
        for q0, q1 in ((RIM, y0), (y1, LY - RIM)) if k == 2 else ((RIM, LY - RIM),):
            S.rect(lambda x, y: (x, y, roof(x)), a, b, q0, q1, strip)
        if k == 2:                              # the well
            ring = rect_poly((a, b, y0, y1))
            loop(S, ring, lambda x: WELL_Z, roof, P("upstand"))
            S.rect(lambda x, y: (x, y, WELL_Z), a, b, y0, y1, uv_level(a, y0))
        k += 1


def felt(co, low, k):
    """Strip *k* of a wing's felt: mirrored on its neighbours, so that a
    corner on their common edge reads the same from either."""
    f = abs(co.x - low) - k * L.FELT_H
    return co.y * PPM / 2, L.FELT_Y0 + (f if k % 2 == 0 else L.FELT_H - f) * L.FELT_P


def uv_level(x0, y0):
    return lambda co: ((co.y - y0) * PPM / 2 + 90, L.FELT_Y0 + (co.x - x0) * L.FELT_P)


# =================================================================== the hall
def glass(S, fr, a, b, storey, z0=None):
    """The curtain wall's modules a to b on one storey; mirrored pictures from
    one four modules' run to the next."""
    lo, hi = L.STOREYS[storey], L.STOREYS[storey + 1]
    name, run = ("hallg", 2) if storey == 0 else ("hall", 4)
    x, y, w, _h, p = L.R[name]
    m = L.MODULE
    while a < b:
        k = a // run
        e = min(b, (k + 1) * run)
        turn = (k + storey) % 2
        s0 = k * run * m
        S.rect(fr.P, a * m, e * m, lo if z0 is None else z0, hi,
               lambda co, s0=s0, turn=turn: (x + (w - (fr.s_of(co) - s0) * p if turn else (fr.s_of(co) - s0) * p),
                                             y + (co.z - lo) * p))
        a = e


def doorway(S, fr, level):
    """The way in at modules 2 to 6 or 3 to 7: *fr* starts at its left side.
    On LOD3 it lies flush with the glass."""
    w, h = L.ENTRY
    x, y, rw, rh, p = L.R["entry"]
    if level == 3:
        k = rh / L.STOREYS[1]
        S.rect(fr.P, 0.0, w, 0.0, L.STOREYS[1], lambda co: (x + fr.s_of(co) / w * rw, y + co.z * k))
        return
    d, f, side = L.ENTRY_D, L.FLOORS["entry"], P("frame")
    slab = DF.uv(fr, f, 0.0)
    S.rect(fr.P, 0.0, w, 0.0, DF.T, slab)
    S.rect(lambda s, o: fr.P(s, DF.T, -o), 0.0, w, 0.0, d, slab)
    S.rect(lambda s, o: fr.P(s, h, -o), 0.0, w, 0.0, d, side)
    for s in (0.0, w):
        S.rect(lambda o, z, s=s: fr.P(s, z, -o), 0.0, d, DF.T, h, side)
    for a, turn in ((0.0, False), (w / 2, True)):
        S.rect(lambda s, z: fr.P(s, z, -d), a, a + w / 2, DF.T, h,
               lambda co, a=a, turn=turn: (x + (rw - (fr.s_of(co) - a) * p if turn else (fr.s_of(co) - a) * p),
                                           y + co.z * p))
    S.rect(fr.P, 0.0, w, h, L.STOREYS[1], side)     # the metal band the canopy hangs on


def cassette_uv(fr, s0, z0):
    """Cassettes counted from (s0, z0), two by three to the picture."""
    x, y, _w, _h, p = L.R["clad"]
    return lambda i, j: (lambda co: (x + (fr.s_of(co) - s0 - i * 2 * L.MODULE) * p,
                                     y + (co.z - z0 - j * L.STOREY) * p))


def hall(S, level):
    front, rear = Frame((XA, Y0), (XB, Y0)), Frame((XB, Y1), (XA, Y1))
    m = L.MODULE
    for fr, door in ((front, 3), (rear, 2)):
        for a, b in ((0, door), (door + 4, 8)):
            glass(S, fr, a, b, 0)
        doorway(S, Frame(fr.xy(door * m), fr.xy((door + 4) * m)), level)
    glass(S, front, 0, 8, 1)
    for k in (2, 3):
        glass(S, front, 0, 3, k)
        glass(S, front, 7, 8, k)
    for k in (1, 2, 3):
        if level < 3:
            glass(S, rear, 0, 8, k)
            continue
        x, y, _w, _h, p = L.R["hall"]           # one picture over the width, its panes wider
        S.rect(rear.P, 0.0, rear.L, L.STOREYS[k], L.STOREYS[k + 1], lambda co, x=x, y=y, z=L.STOREYS[k]: (
            x + rear.s_of(co) * p / 2, y + (co.z - z) * p))
    # the roof edge, parted by the metal volume at the front
    z0, z1 = L.HALL_EDGE
    for y, d, spans in ((Y0, -1.0, ((XA, BX0), (BX1, XB))), (Y1, 1.0, ((XA, XB),))):
        o, i = y + d * LIP, y + d * (LIP - HALL_RIM)
        for a, b in spans:
            S.rect(lambda x, q: (x, q, z0), a, b, *sorted((y, o)), P("under"))
            S.rect(lambda x, z, o=o: (x, o, z), a, b, z0, z1, P("edge"))
            if level == 3:
                continue
            S.rect(lambda x, q: (x, q, z1), a, b, *sorted((o, i)), P("edge"))
            S.rect(lambda x, z, i=i: (x, i, z), a, b, HALL_ROOF, z1, P("upstand"))
    if level == 3:                              # the felt out to the edge, level with it
        far = lambda co: (co.x * PPM / 2, L.FELT_Y0 + 4 + (co.y - Y0 + LIP) * 4.0)      # noqa: E731
        for xa, xb, a, b in ((XA, BX0, Y0 - LIP, BY1), (BX1, XB, Y0 - LIP, BY1), (XA, XB, BY1, Y1 + LIP)):
            S.rect(lambda x, y: (x, y, z1), xa, xb, a, b, far)
        return
    y0, y1 = Y0 - LIP + HALL_RIM, Y1 + LIP - HALL_RIM
    cuts = [y0, BY1]
    while cuts[-1] + L.FELT_H < y1:
        cuts.append(cuts[-1] + L.FELT_H)
    for k, (a, b) in enumerate(zip(cuts, cuts[1:] + [y1])):
        for xa, xb in ((XA, BX0), (BX1, XB)) if k == 0 else ((XA, XB),):
            S.rect(lambda x, y: (x, y, HALL_ROOF), xa, xb, a, b,
                   lambda co, k=k, a=a, b=b: (co.x * PPM / 2, L.FELT_Y0 + (
                       co.y - a if k % 2 else b - co.y) * L.FELT_P))


def volume(S, level):
    """The metal volume in the hall's front, its foot over the way in."""
    z0, z1 = L.BOX_Z
    split = z1 - L.CASSETTE
    fr = Frame((BX0, BY0), (BX1, BY0))
    uv = cassette_uv(fr, 0.0, z0)
    x, y, w, h, _p = L.R["clad"]
    if level == 3:                              # the picture once over the whole, its cassettes coarser
        S.rect(fr.P, 0.0, fr.L, z0, split,
               lambda co, x=x, y=y: (x + fr.s_of(co) / fr.L * w, y + (co.z - z0) / (split - z0) * h))
    for i in range(2) if level < 3 else ():
        for j in range(2):
            S.rect(fr.P, 2 * i * L.MODULE, 2 * (i + 1) * L.MODULE, z0 + j * L.STOREY, z0 + (j + 1) * L.STOREY,
                   uv(i, j))
    S.rect(fr.P, 0.0, fr.L, split, z1, K.region(fr, "sign", 0.0, split))
    e0, e1 = L.HALL_EDGE
    rim, roof = (Y0 - LIP + HALL_RIM, HALL_ROOF) if level < 3 else (BY1, e1)
    for x in (BX0, BX1):                        # its cheeks, round the glass and the roof edge
        if level == 3:
            side = Frame((x, 0.0), (x, 1.0))
            S.rect(side.P, BY0, Y0 - LIP, z0, z1, P("cladp"))
            S.rect(side.P, Y0 - LIP, Y0, z0, e0, P("cladp"))
            S.rect(side.P, Y0 - LIP, BY1, e1, z1, P("cladp"))
            continue
        side = Frame((x, 0.0), (x, 1.0))
        uv = cassette_uv(side, BY0, z0)
        S.rect(side.P, BY0, Y0 - LIP, z0, z0 + L.STOREY, uv(0, 0))
        S.rect(side.P, Y0 - LIP, Y0, z0, z0 + L.STOREY, uv(0, 0))
        S.rect(side.P, BY0, Y0 - LIP, z0 + L.STOREY, z1, P("cladp"))
        S.rect(side.P, Y0 - LIP, Y0, z0 + L.STOREY, e0, P("cladp"))
        S.rect(side.P, Y0 - LIP, rim, e1, z1, P("cladp"))
        S.rect(side.P, rim, BY1, HALL_ROOF, z1, P("cladp"))
    S.rect(lambda x, y: (x, y, z1), BX0, BX1, BY0, BY1, P("upstand"))
    S.rect(lambda x, z: (x, BY1, z), BX0, BX1, roof, z1, P("cladp"))
    under = soffit_uv(BX0, BY0)
    if level == 3:
        S.rect(lambda x, y: (x, y, z0), BX0, BX1, BY0, Y0, lambda co: under(0)(
            Vector((BX0 + (co.x - BX0) / 2, co.y, co.z))))
        return
    for i in range(2):
        a = BX0 + 2 * i * L.MODULE
        S.rect(lambda x, y: (x, y, z0), a, a + 2 * L.MODULE, BY0, Y0, under(i))


def soffit_uv(x0, y0):
    """Boards and lamps, 3.25 m of them after another from (x0, y0)."""
    x, y, _w, _h, p = L.R["soffit"]
    return lambda i: (lambda co: (x + (co.x - x0 - 2 * i * L.MODULE) * p, y + abs(co.y - y0) * p))


def body(level):
    """The whole building as one solid."""
    S, B = MB.Shell(), K.builder()
    facades(S, level)
    for side in ("left", "right"):
        wing_roof(S, side, level)
    hall(S, level)
    volume(S, level)
    S.build(B)
    SB.close_solid(B, P("conc"), count=1)
    B.bm.normal_update()
    return B


# ================================================================== fittings
CANOPY_Z = (3.12, 3.40)
CANOPIES = ((XA + 3 * L.MODULE, Y0, -1.0, 2.0), (XA + 2 * L.MODULE, Y1, 1.0, 1.2))     # x, glass, way out, depth
FIN = (0.07, 0.16)                              # a mullion fin's width and depth
LANTERN = (26.4, 29.68, 11.0, 20.75, 0.75)      # x, x, y, y, height


def canopies(level):
    """Two flat metal canopies on the band over the doors, boards under them."""
    out = []
    z0, z1 = CANOPY_Z
    for x, y, d, deep in CANOPIES[:2 if level < 3 else 1]:
        S = MB.Shell()
        a, b = x, x + L.ENTRY[0]
        near, far = y + d * GAP, y + d * deep
        lo, hi = sorted((near, far))
        uv = soffit_uv(a, far)
        if level == 0:
            for i in range(2):
                S.rect(lambda p, q: (p, q, z0), a + 2 * i * L.MODULE, a + 2 * (i + 1) * L.MODULE, lo, hi, uv(i))
        else:                                   # one picture of the boards, stretched
            S.rect(lambda p, q: (p, q, z0), a, b, lo, hi, lambda co, uv=uv, a=a: uv(0)(
                Vector((a + (co.x - a) / 2, co.y, co.z))))
        S.rect(lambda p, q: (p, q, z1), a, b, lo, hi, P("edge"))
        for (p, q), (r, s) in SB.edges(rect_poly((a, b, lo, hi))):
            S.add(lambda t, z, p=p, q=q, r=r, s=s: (p + (r - p) * t, q + (s - q) * t, z),
                  rect_poly((0.0, 1.0, z0, z1)), P("edge"))
        out.append(S.build(K.builder()))
    return out


def fins(level):
    """Upright metal fins on the hall's mullions, which give the glass its
    depth seen aslant; LOD3 has them in the texture only."""
    if level > 2:
        return []
    out, (w, d), m = [], FIN, L.MODULE

    def fin(x, y, way, z0, z1):
        """A bar; three-sided past LOD0, its arris outward."""
        near, tip = y + way * GAP, y + way * d
        if level == 0:
            return K.box(x - w / 2, x + w / 2, *sorted((near, tip)), z0, z1, P("frame"))
        ring = [(x - w / 2, near), (x, tip), (x + w / 2, near)]
        S = MB.Shell()
        for (ax, ay), (bx, by) in SB.edges(ring):
            S.add(lambda t, z, ax=ax, ay=ay, bx=bx, by=by: (ax + (bx - ax) * t, ay + (by - ay) * t, z),
                  rect_poly((0.0, 1.0, z0, z1)), P("frame"))
        for z in (z0, z1):
            S.add(lambda p, q, z=z: (p, q, z), ring, P("frame"))
        return S.build(K.builder())
    z1, box = L.HALL_EDGE[0] - GAP, L.BOX_Z[0] - GAP
    for y, way, door in ((Y0, -1.0, 3), (Y1, 1.0, 2)):
        for k in range(1, 8):
            x = XA + k * m
            z0 = CANOPY_Z[1] + 0.02 if door <= k <= door + 4 else 0.02
            top = z1
            if way < 0 and 3 <= k <= 7:
                top = box
                if k in (3, 7):                 # beside the volume, not under its cheek
                    x += -w if k == 3 else w
            out.append(fin(x, y, way, z0, top))
    return out


def lantern(level):
    """A raised roof light over the hall, its glass the curtain wall's."""
    x0, x1, y0, y1, h = LANTERN
    z0, z1 = (HALL_ROOF if level < 3 else L.HALL_EDGE[1]) + GAP, HALL_ROOF + h
    x, y, w, rh, p = L.R["hall"]
    n = 4 * L.MODULE
    S = MB.Shell()
    if level == 0:
        for a, b in ((y0, y0 + n), (y0 + n, y1)):
            S.rect(lambda q, r: (q, r, z1), x0, x1, a, b, lambda co, a=a: (x + (co.y - a) * p, y + (co.x - x0) * p))
    else:
        S.rect(lambda q, r: (q, r, z1), x0, x1, y0, y1,
               lambda co: (x + (co.y - y0) * p * n / (y1 - y0), y + (co.x - x0) * p))
    S.rect(lambda q, r: (q, r, z0), x0, x1, y0, y1, P("conc"))
    for (ax, ay), (bx, by) in SB.edges(rect_poly((x0, x1, y0, y1))):
        S.add(lambda t, z, ax=ax, ay=ay, bx=bx, by=by: (ax + (bx - ax) * t, ay + (by - ay) * t, z),
              rect_poly((0.0, 1.0, z0, z1)), P("frame"))
    return S.build(K.builder())


# ================================================================== the wells
def well_x(side):
    low, way = (XA - RIM, -1.0) if side == "left" else (XB + RIM, 1.0)
    return tuple(sorted((low + way * 2 * L.FELT_H, low + way * 3 * L.FELT_H)))


UNIT = (2.6, 1.6)                               # an air handling unit's width and height


def unit(x0, y0, n, level):
    """An air handling unit of *n* louvred bays, 2.4 m each, along y; one bay
    drawn out over the length below LOD0."""
    deep, n = 2.4 * n, n if level == 0 else 1
    bay = deep / n
    u, v, _w, _h, p = L.R["plant"]
    w, h = UNIT
    q = 1.4 / h                                 # the picture stretched to the height
    x1, y1, z0, z1 = x0 + w, y0 + deep, WELL_Z + GAP, WELL_Z + h
    S = MB.Shell()
    for a, b in (((x1, y0), (x1, y1)), ((x0, y1), (x0, y0))):
        fr = Frame(a, b)
        for i in range(n):
            S.rect(fr.P, bay * i, bay * (i + 1), z0, z1,
                   lambda co, fr=fr, i=i: (u + (fr.s_of(co) - bay * i) * p * 2.4 / bay, v + (co.z - WELL_Z) * q * p))
    for y in (y0, y1):
        S.rect(lambda x, z, y=y: (x, y, z), x0, x1, z0, z1, P("cab"))
    for z, fn in ((z0, "conc"), (z1, "cab")):
        S.rect(lambda x, y, z=z: (x, y, z), x0, x1, y0, y1, P(fn))
    return S.build(K.builder())


def plant(level):
    out = []
    if level == 3:                              # drawn on the roof (wing_roof)
        return out
    n = (12, 4, 4)[level]
    for side, bays in (("left", 3), ("right", 2)):
        x0, x1 = well_x(side)
        y0, y1 = WELLS[side]
        out.append(unit(x0 + 0.8, y0 + 1.2, bays, level))
        for i in range(3 if side == "left" else 2):
            r, x, y = true_r(0.38, n), x1 - 1.1, y0 + 2.0 + 2.6 * i
            out.append(K.drum(x, y, [(r, WELL_Z + GAP), (r, WELL_Z + 1.5)], n, P("cab"), P("under")))
    return out


# =================================================================== the ladder
def _ladder():
    """On the right wing's rear wall, over the coping where it stands."""
    p, q, _items = L.WALLS["right_rear"]
    z = coping(XC - (L.LADDER_S - RS.HALF))
    return RS.WallLadder(RS.Eave(p, q, z - L.COPING, PROUD, z, 0.0), L.LADDER_S, foot=0.9, lean=True)


LADDER = _ladder()
CAGE = RS.Cage(LADDER)
KIT = [LADDER, CAGE]
KIT_MODES = ((1, True), (4, False), (4, False), (None, False))


# ================================================================== assembly
def build_lod(level):
    groups = {"body": [body(level)], "canopies": canopies(level), "fins": fins(level), "lantern": [lantern(level)],
              "plant": plant(level)}
    kit = RS.solids(KIT, level, PAINT, extents=True, modes=KIT_MODES)
    if os.environ.get("TRIS"):
        print("TRIS", level, {k: sum(len(f.verts) - 2 for B in v for f in B.bm.faces) for k, v in groups.items()},
              "ladder", sum(len(f.verts) - 2 for M, _n in kit for f in M.bm.faces))
    return MB.assemble("%s_LOD%d" % (L.ASSET, level), [B for v in groups.values() for B in v], kit)


# ==================================================================== checks
def check_layout():
    """What has to agree before any geometry is worth looking at."""
    bad = []
    for name, (p, q, _items) in L.WALLS.items():
        fr, items = Frame(p, q), holes(name, 0)
        for i, o in enumerate(items):
            if o.floor:
                bad += DF.problems(o.floor, name + "'s exit", o.rect, o.depth)
            bad += ["%s: %s at %.2f and %s at %.2f are within 0.45 m" % (name, o.kind, o.rect[0], r.kind, r.rect[0])
                    for r in items[i + 1:] if SB.overlap(o.rect, r.rect, 0.45)]
            if o.rect[0] < 0.7 or o.rect[1] > fr.L - 0.7:
                bad.append("%s: %s at %.2f is too near a corner" % (name, o.kind, o.rect[0]))
    p, q, _items = L.WALLS["right_rear"]
    spans = [(h.kind, h.rect[0], h.rect[1]) for h in holes("right_rear", 0)]
    bad += RS.problems(LADDER, "the ladder", spans) + RS.problems(CAGE, "the cage", spans)
    if L.TAN > 0.125:
        bad.append("the roofs are steeper than 1:8 and need a roof ladder and a walkway")
    for side in WELLS:
        x0, x1 = well_x(side)
        low = min(coping(x0), coping(x1)) - SINK
        if low < WELL_Z + UNIT[1] + 0.2:
            bad.append("the %s well does not hide its plant: its rim is at %.2f" % (side, low))
    if max(L.HALL_EDGE[1], L.BOX_Z[1]) > min(L.LOW_L, L.LOW_R) - L.COPING + 0.3:
        bad.append("the hall stands over the wings")
    return bad


def build_all():
    """Build every tier; the tier bookkeeping is asset_build's."""
    return BUILD.build_all(check_layout, build_lod)


# ===================================================================== facts
def facts():
    """The facts sidecar's per-asset half, in the build frame. The floor areas
    are gross, to the outer walls' faces."""
    wings = (XA + XC - XB) * LY
    middle = (XB - XA) * (Y1 - Y0)
    box = (BX1 - BX0) * (Y0 - BY0)
    lobby = 2 * L.ENTRY[0] * L.ENTRY_D
    area = [wings + middle - lobby, wings + middle, wings + middle + box, wings + middle + box]
    a, b, head = L.PAIR
    half, m = L.ENTRY[0] / 2, (a + b) / 2

    def door(door_id, kind, p, q, s, size, main=False):
        return model_facts.wall_door(door_id, kind, p, q, s, 0.0, *size, main)
    front, rear = ((XA, Y0), (XB, Y0)), ((XB, Y1), (XA, Y1))
    pair = (b - a, head)
    f0, r0 = 3 * L.MODULE, 2 * L.MODULE
    out = [door("entrance", "entrance", *front, f0 + m, pair, True),
           door("entrance_right", "entrance", *front, f0 + 2 * half - m, pair),
           door("rear_left", "entrance", *rear, r0 + m, pair),
           door("rear_right", "entrance", *rear, r0 + 2 * half - m, pair)]
    for name in ("left_end", "right_end"):
        p, q, items = L.WALLS[name]
        s = next(i[1] for i in items if i[0] == "exit")
        out.append(door("exit_" + name[:-4], "service", p, q, s + L.EXIT[0] / 2, L.EXIT))
    return {
        "hero": False, "dwellings": 0,
        "footprint": [(0.0, 0.0), (XA, 0.0), (XA, Y0), (XB, Y0), (XB, 0.0), (XC, 0.0),
                      (XC, LY), (XB, LY), (XB, Y1), (XA, Y1), (XA, LY), (0.0, LY)],
        "storeys": list(zip(L.STOREYS, area)),
        "doors": out,
        "passages": [],
    }


if __name__ == "__main__":
    BUILD.main(build_all, facts)
