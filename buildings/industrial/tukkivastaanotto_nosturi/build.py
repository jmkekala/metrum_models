# SPDX-License-Identifier: GPL-3.0-or-later

"""Deterministic rebuild of tukkivastaanotto_nosturi, all four LOD tiers.

    blender --background source.blend --python build.py

builds, exports, renders preview.png and variants.png, and writes the facts
sidecar; `-- facts` and `-- variants` after it do one thing alone. Bake the
textures first (python3 facade_atlas.py export): the UVs index into the
atlas, and the renders read it.

A mill's log intake, from left to right seen from the front: the debarking
house with its control room, the conveyor that climbs into it, a turntable
and a stepped feeder, and the log table, with a fixed crane on its pedestal
in front. Build frame: x along the front from its left end, y back from the
front plane, z up (facade_atlas.py); asset_build moves the pivot to the
plan's centre.

Construction. Disjoint closed solids in one mesh, GAP apart: nothing is
unioned, and roof_safety.append(check=True) refuses a tier where two of them
meet. The house's walls, parapet and roof are one solid, built face by face
(Shell). The front kerb, the outlet's rear face, the bark bay and the table's
end wall set the four sides of the plan on every tier.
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
import facade_atlas as L  # noqa: E402  (layout constants shared with the atlas)
importlib.reload(L)       # an interactive session must not keep a stale layout

sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "scripts"))
import asset_build  # noqa: E402
import door_floor as DF  # noqa: E402
import model_facts  # noqa: E402
import roof_safety as RS  # noqa: E402
import roundwood as RW  # noqa: E402
import shell_build as SB  # noqa: E402
from asset_build import to_object  # noqa: E402
from shell_build import Frame  # noqa: E402

asset_build.check_toolchain()
BUILD = asset_build.Asset(L.ASSET, HERE, L.VARIANTS, L.DEFAULT_VARIANT, tint=L.LIT_FACTOR)
Builder = functools.partial(SB.Builder, L.ATLAS, digits=5)
GAP = 0.002
PPM = L.PPM
X0, X1, Y0, Y1 = L.HX0, L.HX1, L.HY0, L.HY1
ZB, ZW, C = L.Z_BASE, L.Z_WALL, L.CORNER
XE, YE = 40.0, 10.8                             # the plan's far sides


def cut(level):
    """Openings are recessed on the close tiers and painted flush after."""
    return level < 2


# ================================================================ UV helpers
def P(name):
    return SB.uv_patch(L.PATCHES[name])


def reg(fr, name, s0, z0, flip=False):
    """Region *name* at its own density, its lower-left corner at (s0, z0)."""
    x, y, w, h, p = L.R[name]
    return SB.uv_region(fr, (x, y, w, h), s0, z0, p, flip)


def conc(fr, u0, z0=0.0):
    """The concrete band from its metre *u0*, V the height over *z0*."""
    return lambda co: ((fr.s_of(co) + u0) * PPM, L.CONC_Y0 + (co.z - z0) * PPM)


def sheet(fr, u0):
    return lambda co: ((fr.s_of(co) + u0) * PPM, L.SHEET_Y0 + (co.z - ZB) * L.SHEET_P)


def flat(name, ax, ay, dx=0.0, dy=0.0, sx=1.0, sy=1.0):
    """Region *name* laid flat: U from coordinate *ax* less *dx*, V from *ay*
    less *dy*."""
    x, y, _w, _h, p = L.R[name]
    return lambda co: (x + (co[ax] - dx) * p * sx, y + (co[ay] - dy) * p * sy)


# ============================================================ simple solids
def box(x0, x1, y0, y1, z0, z1, sides, top=None, bottom=None):
    return SB.box(Builder(), x0, x1, y0, y1, z0, z1, sides, top or sides, bottom or top or sides)


def extrude(ring, place, a0, a1, sides, end0, end1=None):
    """A solid with the section *ring* of (p, q), from a0 to a1:
    place(p, q, a) -> point. *sides*: one UV function, or one an edge."""
    B = Builder()
    sides = sides if isinstance(sides, list) else [sides] * len(ring)
    for ((p, q), (r, s)), fn in zip(SB.edges(ring), sides):
        B.face([place(p, q, a0), place(r, s, a0), place(r, s, a1), place(p, q, a1)], fn)
    SB.fill_planar(B, [ring], lambda p, q: place(p, q, a0), end0)
    SB.fill_planar(B, [ring], lambda p, q: place(p, q, a1), end1 or end0)
    return B


def bar(p, q, w, h, uv, up=(0.0, 0.0, 1.0), sides=4):
    """A straight member *w* wide and *h* deep from *p* to *q*; three-sided on
    request, its ridge up."""
    p, q = Vector(p), Vector(q)
    ax = (q - p).normalized()
    side = ax.cross(Vector(up)).normalized()
    top = side.cross(ax)
    sec = [(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)] if sides == 4 else \
        [(-w / 2, -h / 2), (w / 2, -h / 2), (0.0, h / 2)]
    return extrude(sec, lambda a, b, e: tuple((p, q)[e] + side * a + top * b), 0, 1, uv, uv)


def drum(cx, cy, rings, n, sides, top, phase=0.5):
    """An upright solid of *n* sides through the (radius, z) *rings*."""
    B = Builder()
    pts = [[(x, y, z) for x, y in SB.circle(cx, cy, r, n, phase)] for r, z in rings]
    for a, b in zip(pts, pts[1:]):
        for k in range(n):
            j = (k + 1) % n
            B.face([a[k], a[j], b[j], b[k]], sides)
    B.face(pts[-1], top)
    B.face(list(reversed(pts[0])), top)
    return B


def bark_uv(k, length=L.LOG_L):
    """Bark strip *k*: (t 0..1 down the log, a 0..1 round it) -> pixels."""
    x, y, _w, h, p = L.R["log%d" % (k % L.BARKS)]
    return lambda t, a: (x + 1.0 + t * (length * p - 2.0), y + 1.0 + a * (h - 2.0))


# ================================================================ the house
class Shell:
    """Planar faces that close into one solid: outlines on wall frames, with
    holes. Every corner of any face that lies on another's edge becomes a
    corner of that one too, so the faces meet on the same vertices."""

    def __init__(self):
        self.faces = []

    def add(self, place, outline, uv, holes=()):
        self.faces.append((place, SB.dedupe(list(outline)), [list(h) for h in holes], uv))

    def rect(self, place, s0, s1, z0, z1, uv, holes=()):
        self.add(place, SB.rect_poly((s0, s1, z0, z1)), uv, holes)

    def build(self, B):
        pts = {tuple(round(v, 6) for v in place(*q)) for place, o, holes, _u in self.faces
               for loop in [o] + holes for q in loop}
        pts = [Vector(p) for p in pts]

        def thread(place, loop):
            out = []
            for a, b in SB.edges(loop):
                pa, pb = Vector(place(*a)), Vector(place(*b))
                d = pb - pa
                on = []
                for p in pts:
                    t = (p - pa).dot(d) / d.length_squared
                    if 1e-5 < t < 1 - 1e-5 and (pa + d * t - p).length < 1e-5:
                        on.append(t)
                out += [a] + [(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t) for t in sorted(on)]
            return out
        for place, outline, holes, uv in self.faces:
            loops = [thread(place, h) for h in [outline] + holes]
            if not holes and len(loops[0]) == 4:
                B.face([place(*q) for q in loops[0]], uv)
            else:
                SB.fill_planar(B, loops, place, uv)
        return B


class Item:
    """An opening's picture on a wall: *hole*, casing included, and inside it
    the reveal *rect*, *depth* deep on the tiers that cut it."""

    def __init__(self, name, s, z, size, depth, foot=False, case=L.CASE, floor=None):
        w, h = size
        self.name, self.s, self.z, self.size, self.depth, self.floor = name, s, z, size, depth, floor
        self.rect = (s - w / 2, s + w / 2, z, z + h)
        self.hole = (s - w / 2 - case, s + w / 2 + case, z - (0.0 if foot else case), z + h + case)
        self.foot = foot

    def add(self, S, B, fr, level):
        a0, a1, b0, b1 = self.hole
        s0, s1, z0, z1 = self.rect
        fn = reg(fr, self.name, a0, b0)
        if not cut(level) or not self.depth:
            S.rect(fr.P, *self.hole, fn)
            return
        if self.foot:
            S.add(fr.P, [(a0, b0)] + DF.notch(self.rect) + [(a1, b0), (a1, b1), (a0, b1)], fn)
            DF.recess(B, fr, self.rect, 0.0, -self.depth, None, [P("reveal")] * 4, self.floor)
            z0 += DF.T
        else:
            S.rect(fr.P, *self.hole, fn, [SB.rect_poly(self.rect)])
            SB.recess(B, fr, SB.rect_poly(self.rect), 0.0, -self.depth, None,
                      [P("edge")] + [P("reveal")] * 3)
        B.face([fr.P(s, z, -self.depth) for s, z in SB.rect_poly((s0, s1, z0, z1))], fn)


FRONT = Frame((X0, Y0), (X1, Y0))
RIGHT = Frame((X1, Y0), (X1, Y1))
REAR = Frame((X1, Y1), (X0, Y1))
LEFT = Frame((X0, Y1), (X0, Y0))
SDOOR = Item("sdoor", L.SDOOR_X - X0, 0.0, L.SDOOR, L.SDOOR_D, True, 0.10, L.FLOORS["sdoor"])
ENTRY = Item("entry", L.ENTRY_X - X0, 0.0, L.ENTRY, L.ENTRY_D, True, floor=L.FLOORS["entry"])
CTRL = Item("ctrl", L.CTRL_X - X0, L.CTRL_Z, L.CTRL, L.WIN_D)
SIGN = Item("sign", L.SIGN_X - X0, L.SIGN_Z, L.SIGN, 0.0, case=0.0)
WIN_REAR = Item("win", X1 - 9.4, L.CTRL_Z, L.WIN, L.WIN_D)
WIN_RIGHT = Item("win", 8.0 - Y0, L.CTRL_Z, L.WIN, L.WIN_D)
WIN_LEFT = Item("win", Y1 - 3.0, L.CTRL_Z, L.WIN, L.WIN_D)
# wall -> (frame, where it starts on the concrete and the sheet, its items)
WALLS = {"front": (FRONT, 0.0, [SDOOR, ENTRY, CTRL, SIGN]), "right": (RIGHT, 10.5, [WIN_RIGHT]),
         "rear": (REAR, 4.0, [WIN_REAR]), "left": (LEFT, 13.0, [WIN_LEFT])}


def house(level):
    """Walls, parapet, roof and floor as one solid."""
    S, B = Shell(), Builder()
    for fr, u, items in WALLS.values():
        ln = fr.L
        for i in items:
            i.add(S, B, fr, level)
        low = sorted((i for i in items if i.foot), key=lambda i: i.s)
        line = [(0.0, 0.0)]
        for i in low:               # the concrete, round what stands on the ground
            a0, a1, _b0, b1 = i.hole
            line += [(a0, 0.0), (a0, min(b1, ZB)), (a1, min(b1, ZB)), (a1, 0.0)]
        high = [i for i in low if i.hole[3] > ZB]
        for a, b in zip([0.0] + [i.hole[1] for i in high], [i.hole[0] for i in high] + [ln]):
            part = [q for q in line + [(ln, 0.0)] if a - 1e-6 <= q[0] <= b + 1e-6]
            S.add(fr.P, part + [(b, ZB), (a, ZB)], conc(fr, u))
        S.rect(fr.P, 0.0, C, ZB, ZW, P("edge"))
        S.rect(fr.P, ln - C, ln, ZB, ZW, P("edge"))
        line = [(C, ZB)]
        for i in high:
            a0, a1, _b0, b1 = i.hole
            line += [(a0, ZB), (a0, b1), (a1, b1), (a1, ZB)]
        S.add(fr.P, line + [(ln - C, ZB), (ln - C, ZW), (C, ZW)], sheet(fr, u),
              [SB.rect_poly(i.hole) for i in items if not i.foot])
    # the parapet's coping, its inside and the deck, in two mirrored halves
    t, zd, ym = L.ROOF_IN, ZW - 0.45, (Y0 + Y1) / 2.0
    out, inn = [(X0, Y0), (X1, Y0), (X1, Y1), (X0, Y1)], \
        [(X0 + t, Y0 + t), (X1 - t, Y0 + t), (X1 - t, Y1 - t), (X0 + t, Y1 - t)]
    level_at = lambda z: (lambda x, y: (x, y, z))                       # noqa: E731
    for k in range(4):
        j = (k + 1) % 4
        S.add(level_at(ZW), [out[k], out[j], inn[j], inn[k]], P("edge"))
        fr = Frame(inn[j], inn[k])
        S.rect(fr.P, 0.0, fr.L, zd, ZW, P("reveal"))
    x, y, _w, _h, p = L.R["roof"]
    for a, b in ((Y0 + t, ym), (ym, Y1 - t)):
        S.rect(level_at(zd), X0 + t, X1 - t, a, b,
               lambda co: (x + (co[0] - X0 - t) * p, y + (ym - Y0 - t - abs(co[1] - ym)) * p))
    S.build(B)
    SB.close_solid(B, P("conc"), count=1)
    return B


BY0, BY1, BZ0, BZ1 = 1.2, 4.4, 3.45, 6.55       # the control room's bay
BG = (4.15, 5.55)                               # its glass


def bay(level):
    """The control room's bay on the right wall: glass leaning out over the
    table side, on three sides."""
    x = X1 + GAP
    a, b = x + 0.75, x + 1.10                   # its foot, and out at the glass's head
    sec = [(x, BZ0), (a, BZ0), (a, BG[0]), (b, BG[1]), (b, BZ1), (x, BZ1)]
    S, B = Shell(), Builder()
    rx, ry, rw, rh, rp = L.R["bay"]
    glass = lambda co: (rx + (co[1] - BY0) * rp,                        # noqa: E731
                        ry + (co[2] - BG[0]) / (BG[1] - BG[0]) * rh)
    for (p, q), fn in zip(SB.edges(sec), [P("soffit"), P("wall"), glass, P("edge"), P("steeld"),
                                          P("dark")]):
        if p == q:
            continue
        S.add(lambda u, y, p=p, q=q: (p[0] + (q[0] - p[0]) * u, y, p[1] + (q[1] - p[1]) * u),
              [(0.0, BY0), (0.0, BY1), (1.0, BY1), (1.0, BY0)], fn)
    ex, ey, _ew, _eh, ep = L.R["bayend"]
    end = lambda co: (ex + (x + 1.10 - co[0]) * ep, ey + (co[2] - BG[0]) * ep)      # noqa: E731
    for y in (BY0, BY1):
        pl = lambda u, z, y=y: (u, y, z)                                # noqa: E731
        S.add(pl, [(x, BZ0), (a, BZ0), (a, BG[0]), (x, BG[0])], P("wall"))
        S.add(pl, [(x, BG[0]), (a, BG[0]), (b, BG[1]), (x, BG[1])], end)
        S.add(pl, [(x, BG[1]), (b, BG[1]), (b, BZ1), (x, BZ1)], P("edge"))
    return S.build(B)


OPEN = (1.0, 5.0, 2.6, 5.2)                     # the wood's way out: x0, x1, z0, z1 on y = YE


def outlet():
    """The casing at the rear with the opening for the next model's inlet: a
    dark face on the plan's rear plane, closed."""
    y0, m = Y1 + GAP, 0.198
    x0, x1, z0, z1 = OPEN[0] - m, OPEN[1] + m, OPEN[2] - m, OPEN[3] + m
    S, B = Shell(), Builder()
    fr = Frame((x1, YE), (x0, YE))
    S.rect(fr.P, 0.0, x1 - x0, z0, z1, P("edge"), [SB.rect_poly((m, x1 - x0 - m, OPEN[2], OPEN[3]))])
    S.rect(fr.P, m, x1 - x0 - m, OPEN[2], OPEN[3], P("dark"))
    ring = [(x0, z0), (x1, z0), (x1, z1), (x0, z1)]
    for (a, b), fn in zip(SB.edges(ring), ("soffit", "wall", "edge", "wall")):
        S.add(lambda u, y, a=a, b=b: (a[0] + (b[0] - a[0]) * u, y, a[1] + (b[1] - a[1]) * u),
              [(0.0, y0), (1.0, y0), (1.0, YE), (0.0, YE)], P(fn))
    S.add(lambda u, z: (u, y0, z), ring, P("dark"))
    return S.build(B)


def bark_bay(level):
    """The bark's chute down the left wall, into a bay between two walls."""
    x1, y0, y1 = X0 - GAP, 4.4, 9.0
    fr = Frame((0.0, y1), (0.0, y0))
    c = conc(fr, 3.0)
    x, y, _w, _h, p = L.R["bark"]
    top = lambda co: (x + 4 + co[0] * p * 1.8, y + 4 + (co[1] - y0) * p * 0.42)       # noqa: E731
    out = [box(0.0, x1, y0, y1, 0.0, 1.25 if level < 3 else 1.6, [P("conc"), P("conc"), P("conc"), c],
               P("conct") if level < 3 else top, P("conc"))]
    heap = [(y0 + 0.25, 1.25 + GAP), (y1 - 0.25, 1.25 + GAP), (7.2, 1.95), (6.2, 1.95)]
    if level < 3:
        out.append(extrude(heap, lambda q, z, a: (a, q, z), 0.06, x1 - 0.04, top, top))
    chute = flat("chute", 1, 2, 5.9, 0.0, 1.0, 1.4 / 3.0)
    s = lambda co: (chute(co)[0], chute((0, 0, (co[2] - 2.0) % 3.01))[1])   # noqa: E731
    sec = [(0.12, 2.05), (x1, 2.05), (x1, 5.0), (0.62, 5.0), (0.12, 4.3)]
    if level == 3:
        sec = sec[:3] + [(0.35, 5.0)]
    out.append(extrude(sec, lambda q, z, a: (q, a, z), 5.9, 7.5, s, P("steel")))
    return out


# =============================================== the conveyor and the feeder
CY0, CY1 = 4.65, 5.95                           # the conveyor's sides
CYM = (CY0 + CY1) / 2.0
CA, CB = (17.70, 2.55), (11.92, 4.40)           # its bed's low and high ends (x, z)
CS = (CB[1] - CA[1]) / (CB[0] - CA[0])
CH = 0.72                                       # the lattice's depth
TT = (19.30, CYM, 1.45, 2.32)                   # the turntable: x, y, radius, top


def bed(x):
    return CA[1] + (x - CA[0]) * CS


def hood(level):
    """The conveyor's hood on the right wall, a dark mouth toward the table;
    far away the conveyor's end fills the mouth, so the box is plain."""
    x0, x1, y0, y1, z0, z1 = X1 + GAP, CB[0] - 0.02, CY0 - 0.18, CY1 + 0.18, 3.50, 5.55
    if level == 3:
        w = P("wall")
        return box(x0, x1, y0, y1, z0, z1, w, P("edge"), P("soffit"))
    S, B = Shell(), Builder()
    fr = Frame((x1, y0), (x1, y1))
    m = (0.18, y1 - y0 - 0.18, 3.64, 5.20)
    S.rect(fr.P, 0.0, y1 - y0, z0, z1, P("wall"), [SB.rect_poly(m)])
    S.rect(fr.P, *m, P("dark"))
    ring = [(y0, z0), (y1, z0), (y1, z1), (y0, z1)]
    side = flat("hood", 0, 2, x0, z0, 1.0, 1.4 / (z1 - z0))
    for (a, b), fn in zip(SB.edges(ring), (P("soffit"), side, P("edge"), side)):
        S.add(lambda u, x, a=a, b=b: (x, a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u),
              [(0.0, x0), (1.0, x0), (1.0, x1), (0.0, x1)], fn)
    S.add(lambda q, z: (x0, q, z), ring, P("dark"))
    return S.build(B)


def conveyor(level):
    x, y, _w, _h, p = L.R["lattice"]
    lat = lambda co: (x + (CA[0] - co[0]) * p, y + (co[2] - bed(co[0]) + CH) / 0.9 * 0.9 * p)  # noqa
    st, dk = P("steel"), P("steeld")
    sec = [(CA[0], CA[1] - CH), (CA[0], CA[1]), CB, (CB[0], CB[1] - CH)]
    out = [hood(level), extrude(sec, lambda q, z, a: (q, a, z), CY0, CY1, [st, dk, dk, dk], lat)]
    r = 0.17
    a, b = (12.15, 17.35) if level < 3 else (12.4, 17.2)
    lift = r / math.cos(math.pi / (7, 6, 4, 4)[level]) + 0.03
    out.append(RW.log(Builder(), (b, CYM, bed(b) + lift), (a, CYM, bed(a) + lift), r, r * 0.9,
                      (7, 6, 4, 4)[level], bark_uv(1), P("end"), P("end")))
    if cut(level):                              # the trough's side boards, and a second log
        for y0 in (CY0, CY1 - 0.08):
            sec = [(CA[0], CA[1] + GAP), (CA[0], CA[1] + 0.30), (CB[0], CB[1] + 0.30),
                   (CB[0], CB[1] + GAP)]
            out.append(extrude(sec, lambda q, z, a: (q, a, z), y0, y0 + 0.08, st, st))
    # trestles: two legs and a cross beam each, one panel a frame far away
    for tx, w in ((13.7, 0.20), (16.6, 0.20)):
        zt = min(bed(tx - 0.12), bed(tx + 0.12)) - CH - GAP
        if level == 3:
            out.append(box(tx - 0.12, tx + 0.12, CY0 + 0.1, CY1 - 0.1, 0.0, zt, st))
            continue
        out += [box(tx - w / 2, tx + w / 2, q - w / 2, q + w / 2, 0.0, zt, st)
                for q in (CY0 + 0.12, CY1 - 0.12)]
        out.append(box(tx - 0.08, tx + 0.08, CY0 + 0.12 + w / 2 + GAP, CY1 - 0.12 - w / 2 - GAP,
                       zt * 0.45, zt * 0.45 + 0.18, st))
    return out


FX0, FX1, FY0, FY1 = 20.95, 23.0 - GAP, 3.3, 9.1    # the stepped feeder
STEPS = [(22.45, 1.35), (21.95, 1.80), (21.45, 2.25), (FX0, 2.65)]


def feeder(level):
    """The steps that lift the logs one at a time off the table, and the
    turntable that points them at the house."""
    st, dk = P("steel"), P("steeld")
    if level < 3:
        ring = [(FX0, 0.0), (FX1, 0.0)]
        at = FX1
        for sx, sz in STEPS:
            ring += [(at, sz), (sx, sz)]
            at = sx
        ring = SB.dedupe(ring)
        n = len(ring)
        sides = [dk, st] + [P("steel") if k % 2 else dk for k in range(n - 3)] + [dk]
    else:
        # a ramp up to the logs' middles, painted as logs lying side by side
        fx, fy, _w, _h, fp = L.R["field"]
        ramp = lambda co: (fx + 2 + (FX1 - co[0]) * fp * 1.2, fy + 2 + (co[1] - FY0) * fp * 0.82)  # noqa
        ring, sides = [(FX0, 0.0), (FX1, 0.0), (FX1, 1.45), (FX0, 2.80)], [dk, st, ramp, dk]
    fr = Frame((FX0, FY0), (FX1, FY0))
    out = [extrude(ring, lambda q, z, a: (q, a, z), FY0, FY1, sides, conc(fr, 5.0))]
    if level < 3:
        for k, (sx, sz) in enumerate(STEPS):
            r = (0.15, 0.13, 0.17, 0.14)[k]
            n = (7, 5, 4)[level]
            y0 = 3.45 + 0.12 * (k % 2)
            out.append(RW.log(Builder(), (sx + 0.24, y0, sz + r / math.cos(math.pi / n) + 0.01),
                              (sx + 0.24, y0 + 5.2, sz + r / math.cos(math.pi / n) + 0.01), r, r * 0.92,
                              n, bark_uv(k + 2), P("end"), P("end")))
    x, y, r, z = TT
    n = (12, 8, 6, 4)[level]
    if level < 3:
        out.append(drum(x, y, [(0.95, 0.0), (0.95, z - 0.34)], n, P("conc"), dk))
        out.append(drum(x, y, [(r, z - 0.34 + GAP), (r, z)], n, st, dk))
    else:
        out.append(drum(x, y, [(1.2, 0.0), (r, z)], n, dk, st))
    rl, a = 0.18, math.radians(74.0)
    n = (7, 6, 4, 3)[level]
    zl = z + rl / math.cos(math.pi / n) + 0.02
    d = (math.cos(a) * 2.55, math.sin(a) * 2.55)
    out.append(RW.log(Builder(), (x - d[0], y - d[1], zl), (x + d[0], y + d[1], zl), rl, rl * 0.9, n,
                      bark_uv(0), P("end"), P("end")))
    return out


# -------------------------------------------- the platform along the feeder
PX0, PX1, PY0, PY1, PZ = 18.2, 23.0, 2.45, 3.24, 2.0
SX1, SN = 25.0, 8                               # its stair's foot, and the risers


def platform(level):
    """A gallery on legs in front of the feeder, its stair and its railing."""
    st, dk, ra = P("steel"), P("steeld"), P("rail")
    if level == 3:
        return [box(PX0, PX1, PY0, PY1, PZ - 0.24, PZ, st, dk)]
    out = [box(PX0, PX1, PY0, PY1, PZ - 0.16, PZ, st, dk)]
    out += [box(q - 0.08, q + 0.08, PY0 + 0.06, PY0 + 0.22, 0.0, PZ - 0.16 - GAP, st)
            for q in (PX0 + 0.3, (PX0 + PX1) / 2.0, PX1 - 0.3)]
    r, go = PZ / SN, (SX1 - PX1 - GAP) / (SN - 1)
    x = PX1 + GAP
    if level == 0:
        ring = [(x, PZ - r - 0.30), (x, PZ - r)]
        for k in range(1, SN):
            ring += [(x + k * go, PZ - k * r), (x + k * go, PZ - (k + 1) * r)]
        ring = ring[:-1] + [(SX1, 0.0), (SX1 - 0.40, 0.0)]
    else:
        ring = [(x, PZ - r - 0.30), (x, PZ - r), (SX1, 0.0), (SX1 - 0.40, 0.0)]
    out.append(extrude(ring, lambda q, z, a: (q, a, z), PY0 + 0.06, PY1 - 0.04, st, st))
    if not cut(level):
        return out
    w, n, y = 0.05, (4, 3)[level], PY0 + 0.05
    g = GAP
    for q in [PX0 + 0.03 + (PX1 - PX0 - 0.06) * k / 4 for k in range(5)][::(1, 2)[level]]:
        out.append(bar((q, y, PZ + g), (q, y, PZ + 1.1 - w - g), w, w, ra, (0, 1, 0), n))
    out.append(bar((PX0, y, PZ + 1.1 - w / 2), (PX1, y, PZ + 1.1 - w / 2), w, w, ra))
    if level == 0:
        for a, b in zip(range(4), range(1, 5)):
            s = [PX0 + 0.03 + (PX1 - PX0 - 0.06) * k / 4 for k in (a, b)]
            out.append(bar((s[0] + 0.03, y, PZ + 0.55), (s[1] - 0.03, y, PZ + 0.55), 0.04, 0.04, ra,
                           sides=3))
    slope = -PZ / (SX1 - x)
    foot = SX1 - 0.12
    rail = lambda q: PZ - r + 0.95 + (q - x) * slope + r * 0.5          # noqa: E731
    out.append(bar((x + 0.04, y + 0.03, rail(x + 0.04)), (foot + 0.1, y + 0.03, rail(foot + 0.1)), w, w, ra))
    out.append(bar((foot, y - 0.04, 0.0), (foot, y - 0.04, rail(foot) - 0.06), w, w, ra, (0, 1, 0), n))
    return out


# ============================================================ the log table
def table(level):
    """Concrete with a steel edge and a deck of chains; its end wall."""
    c, t = P("conc"), P("conct")
    x0, x1, y0, y1, z = L.TX0, L.TX1 - GAP, L.TY0, L.TY1, L.TZ
    dx, dy, _w, _h, p = L.R["deck"]
    k = 6.2 / (x1 - x0)
    deck = lambda co: (dx + (co[0] - x0) * p * k, dy + (co[1] - y0) / (y1 - y0) * 3.1 * p)  # noqa: E731
    fr, bk = Frame((x0, y0), (x1, y0)), Frame((x1, y1), (x0, y1))
    end = Frame((L.TX1, L.TY0 - 0.2), (L.TX1, L.TY1 + 0.2))
    out = []
    if level < 3:                               # the steel edge stands out over the wall
        out.append(box(x0, x1, y0 + 0.14, y1 - 0.14, 0.0, z - 0.26, [conc(fr, 2.0), c, conc(bk, 7.0), c], c))
        out.append(box(x0, x1, y0, y1, z - 0.26 + GAP, z, P("steel"), deck, P("steeld")))
    else:
        out.append(box(x0, x1, y0, y1, 0.0, z, [conc(fr, 2.0), c, conc(bk, 7.0), c], deck, c))
    out.append(box(L.TX1, XE, L.TY0 - 0.2, L.TY1 + 0.2, 0.0, 2.6, [c, conc(end, 1.0), c, conc(end, 6.0)], t, c))
    return out


def heap_uv(h):
    x, y, _w, _hh, p = L.R["heap%d" % h]
    return lambda dx=0.0, dz=0.0: (lambda co: (x + (co[0] - L.HEAP_BOX[h][0] + dx) * p,
                                               y + (co[2] - L.TZ + dz) * p))


CORE = ((1.36, 0.94), (1.48, 1.10))     # LOD0's solid under the outer logs: radii below each, and between
FACE = 0.17                     # the heap's flat face behind its outer logs' ends


def heap(h, level):
    """One heap: a solid with the painted ends front and rear. LOD0 lays the
    outer logs singly round it; from LOD1 its outline runs over them."""
    logs, normals = L.HEAPS[h]
    uv = heap_uv(h)
    y0, y1 = L.LOG_Y
    f = FACE if level == 0 else 0.06
    zf = L.TZ + GAP
    ids = [int(L.atlas.hash_int(17 + h, k)) % L.BARKS for k in range(len(logs))]
    ends, tags = [], []
    for e in (0, 1):
        if level == 0:
            low, line = L.heap_line(h, e, -CORE[h][0]), []
            for k, (x, z) in enumerate(low):
                if k:                           # up between two logs: no light shows under them
                    (px, pz, pr), (qx, qz, qr) = logs[k - 1][e], logs[k][e]
                    n = [(normals[k - 1][i] + normals[k][i]) * CORE[h][1] / 2 * max(pr, qr) for i in (0, 1)]
                    line.append(((px + qx) / 2 - n[0], max((pz + qz) / 2 - n[1], zf + 0.02)))
                line.append((x, max(z, zf + 0.012)))
            line = [(line[0][0], zf)] + line[1:-1] + [(line[-1][0], zf)]
            tags = [None] * len(line)
        elif level < 3:
            line, tags = [], []
            for k, (q, n) in enumerate(zip(logs, normals)):
                x, z, r = q[e]
                if k:
                    (px, pz, pr), pn = logs[k - 1][e], normals[k - 1]
                    m = ((n[0] + pn[0]) / 2, (n[1] + pn[1]) / 2)
                    line.append(((x + px) / 2 + 0.40 * r * m[0], (z + pz) / 2 + 0.40 * r * m[1]))
                    tags.append(k)
                for a in ((-0.62, 0.62) if level == 1 else (0.0,)):
                    ca, sa = math.cos(a), math.sin(a)       # turned toward the next log for a > 0
                    d = (n[0] * ca + n[1] * sa, n[1] * ca - n[0] * sa)
                    line.append((x + r * d[0], z + r * d[1]))
                    tags.append(k)
            line = [(line[0][0] - 0.02, zf)] + line + [(line[-1][0] + 0.02, zf)]
            tags = [0] + tags + [len(logs) - 1]
        else:
            line = L.heap_line(h, e, 0.7)
            step = 5 if h == 0 else 4
            line = [(line[0][0] - 0.05, zf)] + line[1:-1:step] + [(line[-1][0] + 0.05, zf)]
            tags = [None] * len(line)
        ends.append([(x, z if 0 < k < len(line) - 1 else zf) for k, (x, z) in enumerate(line)])
    B = Builder()
    fx, fy, fw, fh, fp = L.R["field"]
    ya, yb = y0 + f, y1 - f
    m = len(ends[0])
    for i in range(m):                          # over the heap from left to right, then the foot
        j = (i + 1) % m
        (ax, az), (bx, bz), (cx, cz), (dx, dz) = ends[0][i], ends[0][j], ends[1][j], ends[1][i]
        quad = [(bx, ya, bz), (ax, ya, az), (dx, yb, dz), (cx, yb, cz)]
        if j == 0 or level == 0:
            fn = P("dark")
        elif level < 3:
            strip = bark_uv(ids[tags[j] if tags[j] is not None else 0])
            t = i % 3
            fn = [strip(0.03, 0.30 + 0.12 * t), strip(0.03, 0.18 + 0.12 * t),
                  strip(0.97, 0.18 + 0.12 * t), strip(0.97, 0.30 + 0.12 * t)]
        else:
            w = min(math.hypot(bx - ax, bz - az) * fp, fw - 2)
            o = fx + 1 + (i * 29.0) % max(fw - 2 - w, 1.0)
            fn = [(o + w, fy + 1), (o, fy + 1), (o, fy + fh - 1), (o + w, fy + fh - 1)]
        B.face(quad, fn)
    for e, y in ((0, ya), (1, yb)):
        SB.fill_planar(B, [ends[e]], lambda x, z, y=y: (x, y, z), uv())
    out = [B]
    if level == 0:
        for k, (a, b) in enumerate(logs):
            d0 = 0.10 * float(L.atlas.hash_unit(5 + h, k)) ** 2
            d1 = 0.10 * float(L.atlas.hash_unit(6 + h, k)) ** 2
            out.append(RW.log(Builder(), (a[0], y0 + d0, a[1]), (b[0], y1 - d1, b[1]), a[2], b[2], 6,
                              bark_uv(ids[k]), uv(), uv(a[0] - b[0], a[1] - b[1]),
                              phase=0.5))
    if cut(level):
        for k, (x, z, r, d) in enumerate(L.PROUD[h]):
            n, near = (7, 5)[level], f - GAP
            far = max(FACE - d, 0.0) if level == 0 else -0.04
            out.append(RW.log(Builder(), (x, y0 + far, z), (x, y0 + near, z), r, r, n,
                              bark_uv(k, 0.4), uv(), P("dark")))
            out.append(RW.log(Builder(), (x, y1 - near, z), (x, y1 - far, z), r, r, n,
                              bark_uv(k + 1, 0.4), P("dark"), uv()))
    return out


# ================================================================ the crane
KX, KY = 27.5, 1.75                             # its pedestal
YAW = math.radians(24.0)
E1, E2 = (math.cos(YAW), math.sin(YAW)), (-math.sin(YAW), math.cos(YAW))
ARM = 0.30                                      # the boom's plane beside the axis
SPINE = [(0.35, 4.05), (3.35, 8.10), (7.35, 5.45)]      # pivot, elbow, tip: (reach, z)
BOOM_W = 0.36


def K(a, b, z):
    """The crane's own frame: *a* along the boom, *b* to its left."""
    return (KX + E1[0] * a + E2[0] * b, KY + E1[1] * a + E2[1] * b, z)


def kbox(a0, a1, b0, b1, z0, z1, sides, top):
    """A box in the crane's frame; *sides* as shell_build.box()'s: right,
    front, left, back."""
    ring = [K(a0, b0, 0)[:2], K(a1, b0, 0)[:2], K(a1, b1, 0)[:2], K(a0, b1, 0)[:2]]
    return SB.prism(Builder(), ring, z0, z1, sides, top, top)


def outline(spine, half):
    """A bent plate round *spine*, *half* wide each side at its points."""
    up, dn = [], []
    for k, (r, z) in enumerate(spine):
        d = []
        for a, b in ((k - 1, k), (k, k + 1)):
            if 0 <= a and b < len(spine):
                q = Vector((spine[b][0] - spine[a][0], spine[b][1] - spine[a][1]))
                d.append(q.normalized())
        t = (d[0] + d[-1]).normalized()
        n = Vector((-t.y, t.x)) * half[k] / max(t.dot(d[0]), 0.3)
        up.append((r + n.x, z + n.y))
        dn.append((r - n.x, z - n.y))
    return dn + up[::-1]


def crane(level):
    st, dk, cb = P("steel"), P("steeld"), P("cab")
    b = 1.05
    fr = Frame((KX - b, KY - b), (KX + b, KY - b))
    out = [box(KX - b, KX + b, KY - b, KY + b, 0.0, 0.70, conc(fr, 9.0), P("conct"), P("conc"))]
    n = (10, 8, 6, 4)[level]
    if level < 3:
        out.append(drum(KX, KY, [(0.72, 0.70 + GAP), (0.46, 1.25), (0.46, 3.30)], n, st, dk))
        out.append(drum(KX, KY, [(0.74, 3.30 + GAP), (0.74, 3.52)], n, dk, dk))
        z = 3.52 + GAP
    else:
        out.append(drum(KX, KY, [(0.55, 0.70 + GAP), (0.55, 3.762)], n, st, dk))
        z = 3.762 + GAP
    if level < 3:
        out.append(kbox(-1.55, 1.35, -0.86, 0.80, z, z + 0.24, st, dk))
        z += 0.24 + GAP
    x, y, w, h, p = L.R["engine"]

    def on(name, a_of, flip=False):
        """A crane face's picture: U along it, V from the platform up."""
        rx, ry, rw, _rh, rp = L.R[name]
        return lambda co: (rx + ((rw - a_of(co) * rp) if flip else a_of(co) * rp), ry + (co[2] - z) * rp)
    along = lambda co: (co[0] - KX) * E1[0] + (co[1] - KY) * E1[1]      # noqa: E731
    left = lambda co: (co[0] - KX) * E2[0] + (co[1] - KY) * E2[1]       # noqa: E731
    out.append(kbox(-1.52, -0.05, -0.83, 0.77, z, z + 1.05, [on("engine", lambda q: along(q) + 1.52), st,
                    on("engine", lambda q: along(q) + 1.52), on("engine", lambda q: left(q) + 0.80)], dk))
    c0, c1, d0, d1 = 0.02, 1.32, -0.83, 0.10
    out.append(kbox(c0, c1, d0, d1, z, z + 1.6, [
        on("cabside", lambda q: along(q) - c0), on("cabfront", lambda q: left(q) - d0),
        on("cabside", lambda q: along(q) - c0), on("cabfront", lambda q: left(q) - d0)], cb))
    # the boom: one bent plate box, the grab on its tip
    x, y, w, h, p = L.R["boom"]
    base = z + 0.14
    spine = [(SPINE[0][0], base + 0.05)] + SPINE[1:]
    ring = outline(spine, (0.14, 0.27, 0.13))
    along_b = lambda co: (x + min(max(along(co), 0.0) * 1.05, 7.9) * p,  # noqa: E731
                          y + h * (0.5 + 0.45 * math.sin(co[2] * 1.7)))
    aw = BOOM_W / 2.0
    B0 = ARM + 0.20
    out.append(extrude(ring, lambda r, zz, a: K(r, a, zz), B0 - aw, B0 + aw, along_b, along_b))
    grab_top = SPINE[-1][1] - 0.118
    tx = SPINE[-1][0] - 0.14
    hz = grab_z()
    if level < 3:
        s = 0.16
        m1, m2 = Vector(spine[0]).lerp(Vector(spine[1]), 0.58), Vector(spine[0]).lerp(Vector(spine[1]), 0.76)
        q2 = Vector(spine[1]).lerp(Vector(spine[2]), 0.40)
        ram = [((1.28, base + 0.02), (m1.x + 0.20, m1.y - 0.32))]
        if cut(level):
            ram.append(((m2.x + 0.38, m2.y - 0.14), (q2.x - 0.10, q2.y - 0.30)))
        for a, c in ram:
            out.append(bar(K(a[0], B0, a[1]), K(c[0], B0, c[1]), s, s, P("steeld")))
        out.append(bar(K(tx, B0, grab_top), K(tx, B0, hz + 1.02), s, s, st, (1, 0, 0)))
    else:
        out.append(bar(K(tx, B0, grab_top), K(tx, B0, hz + 1.02), 0.2, 0.2, st, (1, 0, 0)))
    # the grab, shut on the heap: two jaws, one shape far away
    if cut(level):
        for s in (-1.0, 1.0):
            ring = [(0.02, 1.0), (0.34, 0.92), (0.58, 0.55), (0.40, 0.12), (0.04, 0.0), (0.22, 0.34),
                    (0.20, 0.62), (0.02, 0.72)]
            ring = [(tx + s * a, hz + zz) for a, zz in ring]
            out.append(extrude(ring if s > 0 else ring[::-1], lambda r, zz, a: K(r, a, zz),
                               B0 - 0.30, B0 + 0.30, dk, dk))
    else:
        ring = [(tx - 0.05, hz), (tx + 0.05, hz), (tx + 0.55, hz + 0.45), (tx + 0.32, hz + 1.0),
                (tx - 0.32, hz + 1.0), (tx - 0.55, hz + 0.45)]
        out.append(extrude(ring, lambda r, zz, a: K(r, a, zz), B0 - 0.3, B0 + 0.3, dk, dk))
    return out


def grab_z():
    """How low the shut grab comes: just over the heap under it."""
    x = K(SPINE[-1][0] - 0.14, ARM + 0.20, 0)[0]
    return max(q[e][1] + 1.17 * q[e][2] for q in L.HEAPS[0][0] for e in (0, 1)
               if abs(q[e][0] - x) < 0.95) + 0.02


# ============================================================= small things
KERB = (12.6, XE, 0.0, 0.30, 0.22)
CANOPY = (L.ENTRY_X - 0.85, L.ENTRY_X + 0.85, Y0 - 0.75, 2.45)


def fittings(level):
    x0, x1, y0, y1, z = KERB
    out = [box(x0, x1, y0, y1, 0.0, z, conc(Frame((x0, y0), (x1, y0)), 0.0), P("conct"), P("conc"))]
    a, b, y, z = CANOPY
    yb = Y0 - GAP
    if level < 3:
        out.append(extrude([(y, z), (yb, z), (yb, z + 0.24), (y, z + 0.12)],
                           lambda q, zz, u: (u, q, zz), a, b, [P("soffit"), P("dark"), P("steeld"), P("edge")],
                           P("edge")))
        s = L.SDOOR_X                           # the lamp over the service door
        out.append(box(s - 0.35, s + 0.35, yb - 0.20, yb, 4.02, 4.18, [P("lamp"), P("edge"), P("edge"),
                       P("edge")], P("edge"), P("lamp")))
    else:
        s = L.SDOOR_X
        out.append(extrude([(yb - 0.18, 4.02), (yb, 4.02), (yb, 4.20)], lambda q, zz, u: (u, q, zz),
                           s - 0.35, s + 0.35, P("lamp"), P("edge")))
    return out


LADDER = RS.WallLadder(RS.Eave((X1, Y1), (X0, Y1), ZW, 0.0, ZW, 0.0), X1 - 7.2, lean=True)
PAINT = RS.Paint(L.ATLAS, strip=L.PIPE_STRIP)


# ================================================================= assembly
def build_lod(level):
    parts = [house(level), bay(level), outlet()] + bark_bay(level) + conveyor(level) + feeder(level) \
        + platform(level) + table(level) + heap(0, level) + heap(1, level) + crane(level) \
        + fittings(level)
    for i, B in enumerate(parts):
        bm = B.bm
        bmesh.ops.triangulate(bm, faces=bm.faces[:], quad_method='BEAUTY', ngon_method='BEAUTY')
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
        if any(len(e.link_faces) != 2 for e in bm.edges):
            raise ValueError("LOD%d: solid %d is open" % (level, i))
        if bm.calc_volume(signed=True) <= 0.0:
            raise ValueError("LOD%d: solid %d faces inward" % (level, i))
        for f in bm.faces:
            f.smooth = False
            if f.calc_area() < 1e-8:
                raise ValueError("LOD%d: solid %d has a zero-area triangle" % (level, i))
    if os.environ.get("TRIS"):
        print("TRIS", level, [len(B.bm.faces) for B in parts])
    obj = to_object(parts[0], "%s_LOD%d" % (L.ASSET, level))
    obj.data.name = obj.name + "_mesh"
    kit = RS.solids([LADDER], level, PAINT)
    RS.append(obj, [(B, "solid%d" % i) for i, B in enumerate(parts[1:], 1)] + kit, check=True)
    return obj


# =================================================================== checks
def check_layout():
    """What has to agree before any geometry is worth looking at."""
    bad = []
    for name, (fr, _u, items) in WALLS.items():
        for i, o in enumerate(items):
            if o.hole[0] < C or o.hole[1] > fr.L - C or o.hole[3] > ZW - 0.3:
                bad.append("%s: %s leaves its wall" % (name, o.name))
            if o.floor:
                bad += DF.problems(o.floor, o.name, o.rect, o.depth)
            bad += ["%s: %s and %s are within 0.15 m" % (name, o.name, q.name)
                    for q in items[i + 1:] if SB.overlap(o.hole, q.hole, 0.15)]
    o = WIN_REAR
    bad += RS.problems(LADDER, "the wall ladder", [
        ("window", o.hole[0], o.hole[1]), ("outlet", X1 - OPEN[1] - 0.2, X1 - OPEN[0] + 0.2)])
    if LADDER.length > RS.CAGE_LADDER:
        bad.append("the wall ladder needs a cage")
    for a, b in ((-1.55, -0.86), (-1.55, 0.80), (1.35, -0.86)):
        if K(a, b, 0)[1] < 0.05:
            bad.append("the crane's house reaches past the front plane")
    if max(z for _r, z in SPINE) + 0.40 > 8.6:
        bad.append("the crane is over 8.6 m")
    return bad


def build_all():
    """Build every tier; the tier bookkeeping is asset_build's."""
    return BUILD.build_all(check_layout, build_lod)


# ==================================================================== facts
def facts():
    """The facts sidecar's per-asset half, in the build frame. The footprint
    is the debarking house's outer wall: the only walls with rooms behind
    them. Two storeys: the debarking floor, and the control storey over its
    right-hand part, with the bay. The table, the crane, the conveyor and the
    outlet are plant outside the walls, within the bounds."""
    def door(door_id, kind, item, main=False):
        return model_facts.wall_door(door_id, kind, FRONT.xy(0)[:2], FRONT.xy(FRONT.L)[:2], item.s, 0.0,
                                     *item.size, main)
    t = 0.2
    ctrl = (X1 - t - 7.0) * (Y1 - Y0 - 2 * t) + (BY1 - BY0) * 0.8
    return {
        "hero": False, "dwellings": 0,
        "footprint": [(X0, Y0), (X1, Y0), (X1, Y1), (X0, Y1)],
        "storeys": [(0.0, (X1 - X0 - 2 * t) * (Y1 - Y0 - 2 * t)), (L.Z_CTRL, ctrl)],
        "doors": [door("office", "entrance", ENTRY, True), door("service", "vehicle", SDOOR)],
        "passages": [],
    }


if __name__ == "__main__":
    BUILD.main(build_all, facts)
