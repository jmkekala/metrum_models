# SPDX-License-Identifier: GPL-3.0-or-later

"""Deterministic rebuild of kirkko_render_side_tower, all four LOD tiers.

    python3 facade_atlas.py export                 # the textures, first
    blender --background source.blend --python build.py

A Finnish parish church of the 1930s-50s, a generic composite: a plain white
rendered nave under a steep standing-seam roof, a square tower beside its front
corner with a louvred bell stage and a small copper pyramid, and a low vestry
at the back on the tower's side.

Nave, tower and vestry are each a closed solid that shares a wall plane with
its neighbour; one exact union with the roofs, steps, pipes and the handrail
removes what they hide. The nave's roof is notched round the tower, and a sheet
saddle in the notch turns the slope's water past it. Every number shared with
the atlas comes from facade_atlas.py.
"""

import functools
import importlib
import math
import os
import sys

import bmesh
from mathutils import Vector, geometry

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import facade_atlas as L  # noqa: E402
importlib.reload(L)       # an interactive session must not keep a stale layout

sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "scripts"))
import asset_build  # noqa: E402
import downpipes as DP  # noqa: E402
import handrails as HR  # noqa: E402
import model_facts  # noqa: E402
import roof_safety as RS  # noqa: E402
import shell_build as SB  # noqa: E402
from asset_build import to_object, union  # noqa: E402
from shell_build import InwardFrame, overlap, rect_poly  # noqa: E402

asset_build.check_toolchain()
TINT = (1.0, 0.86, 0.66)         # the reference lit factor: lamps in a church
BUILD = asset_build.Asset(L.ASSET, HERE, L.VARIANTS, L.DEFAULT_VARIANT, tint=TINT)
Builder = functools.partial(SB.Builder, L.ATLAS)
PPM = L.PPM
EPS = 1e-6

# ------------------------------------------------------------------- massing
# The street gable faces -Y; the nave runs along Y, the tower stands at -X.
HX, HY = 6.0, 12.0
TOWER = 5.0
PROUD = 0.15                     # the tower's face before the gable's
TX0, TX1 = -HX - TOWER, -HX
TY0, TY1 = -HY - PROUD, -HY - PROUD + TOWER
VX0, VX1, VY0, VY1 = -11.0, -HX, 4.5, 11.5        # the vestry

Z_FLOOR = 0.45
Z_SOFFIT = 6.40                  # where the nave's soffit meets its walls
TAN = math.tan(math.radians(50.0))
OV = 0.30                        # eaves and verges alike
ROOF_T = L.FASC_H / PPM
Z_RIDGE = Z_SOFFIT + HX * TAN + ROOF_T
V_SOFFIT, V_TAN = 3.00, math.tan(math.radians(30.0))
INTO = L.Z_WALL - Z_SOFFIT       # how far walls run into a roof

Z_SHAFT = 19.0
LEDGE = (2.5 - L.BELFRY_W / 2.0, 22.5 - L.BELFRY_H)   # its set-back, its top
Z_BELFRY = 22.5
Z_COPPER = Z_BELFRY + 0.16       # the copper eave's upper edge
Z_TIP = 26.5
PYR = L.PYRAMID_B / 2.0
Z_CROSS, CROSS_ARM, CROSS_Z = 28.5, 0.55, 27.85       # top, half arm, arm's height
CROSS_HALF = (0.075, 0.075, 0.080, 0.090)             # half its bar, a tier

SADDLE = 0.50                    # the notch's saddle, its rise at the gable

STEP_D, STEP_H = 0.34, 0.15
LAND = 1.45                      # the main landing, out from the gable
MAIN_W = 4.60
MAIN_STEPS = [(-0.10, 0.0), (-0.10, 0.45), (LAND, 0.45), (LAND, 0.30), (LAND + STEP_D, 0.30),
              (LAND + STEP_D, 0.15), (LAND + 2 * STEP_D, 0.15), (LAND + 2 * STEP_D, 0.0)]
SIDE_LAND = 0.80
SIDE_STEPS = [(-0.10, 0.0), (-0.10, 0.30), (SIDE_LAND, 0.30), (SIDE_LAND, 0.15),
              (SIDE_LAND + STEP_D, 0.15), (SIDE_LAND + STEP_D, 0.0)]
SILL = 0.02                      # a stone threshold over its landing

WALLS = {
    "front": ((-HX, -HY), (HX, -HY)), "east": ((HX, -HY), (HX, HY)),
    "rear": ((HX, HY), (-HX, HY)), "west": ((-HX, HY), (-HX, -HY)),
    "t_front": ((TX0, TY0), (TX1, TY0)), "t_east": ((TX1, TY0), (TX1, TY1)),
    "t_rear": ((TX1, TY1), (TX0, TY1)), "t_west": ((TX0, TY1), (TX0, TY0)),
    "v_front": ((VX0, VY0), (VX1, VY0)), "v_east": ((VX1, VY0), (VX1, VY1)),
    "v_rear": ((VX1, VY1), (VX0, VY1)), "v_west": ((VX0, VY1), (VX0, VY0)),
}
# where each wall starts on the sheet, metres; the two street faces agree
U0 = {"front": 5.0, "t_front": 0.0, "east": 3.0, "rear": 9.0, "west": 1.0, "t_east": 7.0,
      "t_rear": 4.0, "t_west": 11.0, "v_front": 6.5, "v_east": 0.0, "v_rear": 2.0, "v_west": 13.0}

EAST_Y = (-8.8, -4.4, 0.0, 4.4, 8.8)
WEST_Y = (-5.05, -1.20, 2.65)
NAVE_SILL, ROUND_Z = 1.50, 8.35
# (kind, s along the wall, sill z)
ITEMS = {
    "front": [("portal", HX, Z_FLOOR + SILL), ("round", HX, ROUND_Z)],
    "east": [("nave", y + HY, NAVE_SILL) for y in EAST_Y],
    "rear": [("round", HX, ROUND_Z)],
    "west": [("nave", HY - y, NAVE_SILL) for y in WEST_Y],
    "t_front": [("slit", TOWER / 2.0, z) for z in (3.10, 8.00, 12.90)],
    "t_rear": [("slit", TOWER / 2.0, z) for z in (8.00, 12.90)],
    "t_west": [("side_door", TOWER / 2.0, 0.30 + SILL)]
    + [("slit", TOWER / 2.0, z) for z in (8.00, 12.90)],
    "v_front": [("side_door", 2.5, 0.30 + SILL)],
    "v_west": [("vestry", 3.5, 1.35)],
}

MAIN = HR.Flight(-MAIN_W / 2.0, MAIN_W / 2.0, -HY, -1.0, MAIN_STEPS)

PIPES = [("east", 0.40), ("east", 2 * HY - 0.40), ("west", HY - 4.0 + 0.10),
         ("west", HY - TY1 - 0.45)]
V_PIPES = [("v_front", 0.40), ("v_rear", VX1 - VX0 - 0.40)]
FAR_PIPES = [DP.Pipe(*WALLS[w], s, lambda out: Z_SOFFIT - out * TAN - 0.22 - DP.BURY)
             for w, s in PIPES]
ALL_PIPES = [(w, DP.eave_pipe(*WALLS[w], s, Z_SOFFIT, TAN, OV)) for w, s in PIPES] + \
            [(w, DP.eave_pipe(*WALLS[w], s, V_SOFFIT, V_TAN, OV)) for w, s in V_PIPES]

# Snow guards: over the vestry's door, and along the nave's eave over its yard
Z_EDGE = Z_SOFFIT - OV * TAN + ROOF_T
V_EDGE = V_SOFFIT - OV * V_TAN + ROOF_T
EAVE_W = RS.Eave(*WALLS["west"], Z_SOFFIT, OV, Z_EDGE, TAN)
EAVE_V = RS.Eave(*WALLS["v_front"], V_SOFFIT, OV, V_EDGE, V_TAN)
GUARDS = [(EAVE_V, 0.9, 4.1), (EAVE_W, HY - VY0 + 0.4, HY - TY1 - 0.4)]

# ---------------------------------------------------------------------- tiers
# recess: casing on the wall, the opening set back; flush: one flat face
FLUSH_FROM = {"nave": 3, "portal": 3, "round": 3, "slit": 3, "vestry": 3, "side_door": 3,
              "belfry": 3}
ROUND_N = (20, 12, 12, 8)
# the last tier's pipes stop just under the soffit and are appended, not joined
PIPE_MODES = DP.MODES
RAILS = (True, True, True, False)
GUARD_MODES = ((RS.GUARD_V, "box", "prism"), (RS.GUARD_V, "prism", "tetra"),
               (RS.GUARD_V[1:], "prism", None), None)


# ================================================================ UV mappings
def patch(name):
    return SB.uv_patch(L.PATCHES[name])


def uv_wall(fr, name, z0, z1):
    """The rows a wall strip from height *z0* samples: BASE and one period of
    RENDER on it from the ground, then one period of RENDER to a strip. The
    last tier's strip up a gable or the shaft is taller than a period: it takes
    one period drawn up its height."""
    if z0 < EPS:
        return lambda co: ((fr.s_of(co) + U0[name]) * PPM, L.BASE_Y0 + co.z * PPM)
    k = PPM * min(1.0, L.STOREY / (z1 - z0))
    return lambda co: ((fr.s_of(co) + U0[name]) * PPM, L.REN_Y0 + (co.z - z0) * k)


def uv_stone(fn):
    """Dressed granite, *fn* giving (along, up) in metres within a course."""
    def f(co):
        u, v = fn(co)
        return (u * PPM, L.BASE_Y0 + v * PPM)
    return f


# ====================================================================== walls
def levels(top, level=0):
    """The heights a wall up to *top* is cut at: every period of the render,
    the first on BASE. The nave's walls are one strip; on the last tier so is
    all of the shaft or a gable above them."""
    out = [0.0, L.Z_WALL]
    while level < 3 and out[-1] + L.STOREY < top - 1e-3:
        out.append(out[-1] + L.STOREY)
    return (out if out[-1] < top - 1e-3 else out[:-1]) + [top]


def outline(kind, s, z, level):
    """(outer, inner) polygons of an opening, counter-clockwise."""
    if kind == "round":
        n = ROUND_N[level]
        r = L.ROUND_D / 2.0
        k = 1.0 / math.cos(math.pi / n)            # the polygon stands on the circle
        return (SB.circle(s, z, (r + L.ROUND_CASING) * k, n), SB.circle(s, z, r * k, n))
    w, h, cs, cb, ct, ap = L.OPENINGS[kind]
    return (rect_poly((s - w / 2 - cs, s + w / 2 + cs, z - cb - ap, z + h + ct)),
            rect_poly((s - w / 2, s + w / 2, z, z + h)))


def box_of(poly):
    return (min(p[0] for p in poly), max(p[0] for p in poly),
            min(p[1] for p in poly), max(p[1] for p in poly))


def with_cuts(poly, cuts):
    """*poly* with a corner wherever a horizontal cut crosses an upright side,
    so an opening meets both strips of wall beside it on their vertices."""
    out = []
    for (a, b), (c, d) in SB.edges(poly):
        out.append((a, b))
        if abs(a - c) < EPS:
            hits = [z for z in cuts if min(b, d) + EPS < z < max(b, d) - EPS]
            out += [(a, z) for z in sorted(hits, reverse=b > d)]
    return out


def fill(B, fr, poly, holes, uvfn, depth=0.0):
    """A wall region, an (s, z) outline with holes, as constrained Delaunay
    triangles: outlines here carry many collinear corners, which defeat a
    plain tessellator."""
    loops = [poly] + list(holes)
    pts = [Vector(p) for loop in loops for p in loop]
    faces, n = [], 0
    for loop in loops:
        faces.append(list(range(n, n + len(loop))))
        n += len(loop)
    verts, _edges, tris, *_ = geometry.delaunay_2d_cdt(pts, [], faces, 1, 1e-6)

    def inside(p, loop):
        hit = False
        for (ax, az), (bx, bz) in zip(loop, loop[1:] + loop[:1]):
            if (az > p[1]) != (bz > p[1]) and \
                    p[0] < ax + (p[1] - az) / (bz - az) * (bx - ax):
                hit = not hit
        return hit
    for t in tris:
        c = [sum(verts[i][k] for i in t) / 3.0 for k in (0, 1)]
        if inside(c, poly) and not any(inside(c, h) for h in holes):
            B.face([fr.P(verts[i][0], verts[i][1], depth) for i in t], uvfn)


def build_item(B, fr, kind, s, z, level, cuts):
    outer, inner = outline(kind, s, z, level)
    x0, _x1, z0, _z1 = box_of(outer)
    if kind == "round":
        x, y, w, _h = L.ROUND

        def fn(co):
            return (x + w / 2.0 + (fr.s_of(co) - s) * PPM, y + w / 2.0 + (co.z - z) * PPM)
    else:
        fn = SB.uv_region(fr, L.ITEM_ORIGIN[kind] + (0, 0), x0, z0, PPM)
    out = -L.PORTAL_OUT if kind == "portal" and level < 3 else 0.0
    edge = with_cuts(outer, cuts)
    if out:                                       # the surround's own thickness
        for a, b in SB.edges(edge):
            B.face([fr.P(*a), fr.P(*b), fr.P(*b, out), fr.P(*a, out)], patch("portal_reveal"))
    if level >= FLUSH_FROM[kind]:
        B.face([fr.P(*p, out) for p in edge], fn)
        return
    fill(B, fr, edge, [inner], fn, out)
    side = patch("portal_reveal" if kind == "portal" else "reveal")
    foot = patch("sill") if kind not in ("portal", "side_door") else patch("portal_reveal")
    n = len(inner)
    SB.recess(B, fr, inner, out, L.REVEAL[kind], fn,
              side if kind == "round" else [foot] + [side] * (n - 1))


def build_wall(B, name, top, level, apex=None, base=0.0):
    """One elevation in strips as tall as their bands, each notched by the
    openings that cross its edges; *apex* tops it with a gable."""
    fr = InwardFrame(*WALLS[name])
    zs = levels(top if apex is None else apex, level)
    cuts = zs[1:-1]
    placed = []
    for item in ITEMS.get(name, ()):
        build_item(B, fr, *item, level, cuts)
        placed.append(with_cuts(outline(*item, level)[0], cuts))

    def span(z):
        """The wall's two ends at height *z*."""
        if apex is None or z <= top + EPS:
            return 0.0, fr.L
        k = (z - top) / (apex - top) * fr.L / 2.0
        return k, fr.L - k
    for lo, hi in zip(zs, zs[1:]):
        fn = uv_wall(fr, name, lo, hi)
        a0, a1 = span(lo)
        b0, b1 = span(hi)
        out = [(a0, lo)]
        boxes = [(box_of(p), p) for p in placed]
        for r, _p in sorted((b for b in boxes if b[0][2] < lo - EPS and b[0][3] > lo + EPS),
                            key=lambda b: b[0]):
            out += [(r[0], lo), (r[0], r[3]), (r[1], r[3]), (r[1], lo)]
        out.append((a1, lo))
        if apex is not None and lo < top - EPS and hi > top + EPS:
            out.append((fr.L, top))
        out.append((b1, hi))
        for r, _p in sorted((b for b in boxes if b[0][2] < hi - EPS and b[0][3] > hi + EPS),
                            key=lambda b: b[0], reverse=True):
            out += [(r[1], hi), (r[1], r[2]), (r[0], r[2]), (r[0], hi)]
        if b1 - b0 > EPS:
            out.append((b0, hi))
        if apex is not None and lo < top - EPS and hi > top + EPS:
            out.append((0.0, top))
        fill(B, fr, out, [p for r, p in boxes if r[2] > lo - EPS and r[3] < hi + EPS], fn)


def nave(level):
    B = Builder()
    apex = L.Z_WALL + HX * TAN
    for name in ("front", "rear"):
        build_wall(B, name, L.Z_WALL, level, apex)
    for name in ("east", "west"):
        build_wall(B, name, L.Z_WALL, level)
    SB.close_solid(B, patch("blank"), ridges=[((0.0, -HY, apex), (0.0, HY, apex))])
    return B


def vestry(level):
    """The low wing: its gable faces away from the nave, its inner end lies on
    the nave's wall."""
    B = Builder()
    top = V_SOFFIT + INTO
    apex = top + (VY1 - VY0) / 2.0 * V_TAN
    for name in ("v_east", "v_west"):
        build_wall(B, name, top, level, apex)
    for name in ("v_front", "v_rear"):
        build_wall(B, name, top, level)
    ym = (VY0 + VY1) / 2.0
    SB.close_solid(B, patch("blank"), ridges=[((VX0, ym, apex), (VX1, ym, apex))])
    return B


def tower(level):
    """Shaft, ledge, bell stage and copper pyramid as one closed solid."""
    B = Builder()
    names = ("t_front", "t_east", "t_rear", "t_west")
    for name in names:
        build_wall(B, name, Z_SHAFT, level)
    cx, cy = (TX0 + TX1) / 2.0, (TY0 + TY1) / 2.0

    def ring(h, z):
        return [(cx - h, cy - h, z), (cx + h, cy - h, z), (cx + h, cy + h, z), (cx - h, cy + h, z)]
    hb = L.BELFRY_W / 2.0
    shaft, ledge = ring(TOWER / 2.0, Z_SHAFT), ring(hb, LEDGE[1])
    under, eave = ring(hb, Z_BELFRY), ring(PYR, Z_BELFRY)
    lip = eave if level == 3 else ring(PYR, Z_COPPER)     # its edge is a pixel high there
    tip = (cx, cy, Z_TIP)
    x, y, w, h = L.BELFRY
    qx, qy, qw, _qh = L.COPPER
    run = math.hypot(PYR, Z_TIP - Z_COPPER)
    for k in range(4):
        j = (k + 1) % 4
        B.face([shaft[k], shaft[j], ledge[j], ledge[k]], patch("copper"))
        fr = InwardFrame(ledge[k][:2], ledge[j][:2])

        def fn(co, fr=fr):
            return (x + fr.s_of(co) * PPM, y + (co.z - LEDGE[1]) * PPM)
        face = [(0.0, LEDGE[1]), (fr.L, LEDGE[1]), (fr.L, Z_BELFRY), (0.0, Z_BELFRY)]
        if level >= FLUSH_FROM["belfry"]:
            B.face([fr.P(*p) for p in face], fn)
        else:
            z0 = LEDGE[1] + L.SLOT_SILL
            slots = [rect_poly((hb + s - L.SLOT_W / 2, hb + s + L.SLOT_W / 2, z0, z0 + L.SLOT_H))
                     for s in L.SLOT_X]
            fill(B, fr, face, slots, fn)
            for poly in slots:
                SB.recess(B, fr, poly, 0.0, L.REVEAL["belfry"], fn,
                          [patch("copper")] + [patch("reveal")] * 3)
        B.face([under[k], under[j], eave[j], eave[k]], patch("soffit"))
        B.face([eave[k], eave[j], lip[j], lip[k]], patch("copper_edge"))
        B.face([lip[k], lip[j], tip], [(qx, qy), (qx + qw, qy),
                                       (qx + qw / 2.0, qy + run * L.COPPER_PPM)])
    SB.close_solid(B, patch("blank"), count=1)
    return B


def cross(level):
    """A plain Latin cross in the plane of the street front."""
    B = Builder()
    h = CROSS_HALF[level]
    cx, cy = (TX0 + TX1) / 2.0, (TY0 + TY1) / 2.0
    z0 = Z_TIP - 0.45
    a, zb, zt = CROSS_ARM, CROSS_Z - h, CROSS_Z + h
    sec = [(-h, z0), (h, z0), (h, zb), (a, zb), (a, zt), (h, zt), (h, Z_CROSS), (-h, Z_CROSS),
           (-h, zt), (-a, zt), (-a, zb), (-h, zb)]
    fn = patch("cross")
    for (xa, za), (xb, zb_) in SB.edges(sec):
        B.face([(cx + xa, cy - h, za), (cx + xb, cy - h, zb_), (cx + xb, cy + h, zb_),
                (cx + xa, cy + h, za)], fn)
    for y in (cy - h, cy + h):
        for part in ([0, 1, 2, 11], [11, 2, 5, 8], [2, 3, 4, 5], [10, 11, 8, 9], [8, 5, 6, 7]):
            B.face([(cx + sec[i][0], y, sec[i][1]) for i in part], fn)
    return B


# ======================================================================= roofs
class Slope:
    """The chevron both roofs are: soffit at the wall *z0*, half span *half*,
    pitch *tan*; V runs up from the eave a period at a time, then the ridge."""

    def __init__(self, z0, half, tan, level):
        self.z0, self.half, self.tan, self.level = z0, half, tan, level
        self.k = math.sqrt(1.0 + tan * tan)
        self.edge = half + OV
        self.length = self.edge * self.k
        step, n = L.ROOF_P / PPM, 0
        self.lines = []                           # distances from the ridge, in plan
        if level == 3:                            # one face a slope, one period drawn up it
            return
        ridge = L.RIDGE_H / PPM
        while step * (n + 1) < self.length - ridge - 1e-3:
            n += 1
            self.lines.append(self.edge - step * n / self.k)
        self.lines.append(ridge / self.k)

    def under(self, d):
        """The underside *d* from the ridge, in plan."""
        return self.z0 + (self.half - abs(d)) * self.tan

    def top(self, d):
        return self.under(d) + ROOF_T

    def strips(self):
        """(outer d, inner d, first row) of each course band, eave to ridge."""
        ds = [self.edge] + self.lines + [0.0]
        return [(a, b, L.RIDGE_Y0 if i and i == len(ds) - 2 else L.ROOF_Y0)
                for i, (a, b) in enumerate(zip(ds, ds[1:]))]

    def uv(self, a, row, along, sgn):
        ppm = PPM if self.lines else L.ROOF_P / self.length
        return lambda co: ((along(co) * sgn + 24.0) * PPM,
                           row + (a - abs(self.d(co))) * self.k * ppm)


def barge(sl):
    """The verge's board on the fascia's plain rows, U along the slope."""
    return lambda co: ((abs(sl.d(co)) * sl.k + 4.0) * PPM,
                       L.FASC_Y0 + 0.5 + (co.z - sl.under(sl.d(co))) / ROOF_T * 7.5)


def gable_end(B, sl, P, west=None):
    """The slab's end, a corner on it wherever the slopes' bands are cut.
    P(d, z) places a point; *west* stops the lower half short, at the tower."""
    for sgn in (-1.0, 1.0):
        e = west if west is not None and sgn < 0 else sl.edge
        ds = [e] + [d for d in sl.lines if d < e - EPS]
        B.face([P(0.0, sl.under(0.0)), P(sgn * e, sl.under(e))]
               + [P(sgn * d, sl.top(d)) for d in ds] + [P(0.0, sl.top(0.0))], barge(sl))


def nave_roof(level):
    """Along Y, notched at the tower: before TY1 the west slope starts on the
    tower's wall instead of at the eave."""
    B = Builder()
    sl = Slope(Z_SOFFIT, HX, TAN, level)
    sl.d = lambda co: co[0]
    y0, y1, yt, e = -HY - OV, HY + OV, TY1, sl.edge
    along = lambda co: co[1]  # noqa: E731
    for a, b, row in sl.strips():
        B.face([(a, y0, sl.top(a)), (a, y1, sl.top(a)), (b, y1, sl.top(b)), (b, y0, sl.top(b))],
               sl.uv(a, row, along, 1.0))
        fn = sl.uv(a, row, along, -1.0)
        if a > HX:
            B.face([(-a, y1, sl.top(a)), (-a, yt, sl.top(a)), (-HX, yt, sl.top(HX)),
                    (-HX, y0, sl.top(HX)), (-b, y0, sl.top(b)), (-b, y1, sl.top(b))], fn)
        else:
            B.face([(-a, y1, sl.top(a)), (-a, y0, sl.top(a)), (-b, y0, sl.top(b)),
                    (-b, y1, sl.top(b))], fn)
    ze, zu, zh = sl.under(e), sl.under(0.0), sl.under(HX)
    B.face([(e, y0, ze), (0.0, y0, zu), (0.0, y1, zu), (e, y1, ze)], patch("verge_soffit"))
    B.face([(-e, y1, ze), (0.0, y1, zu), (0.0, y0, zu), (-HX, y0, zh), (-HX, yt, zh),
            (-e, yt, ze)], patch("verge_soffit"))

    def fascia(co):
        return ((co.y + 24.0) * PPM, L.FASC_Y0 + (co.z - ze) * PPM)
    B.face([(e, y0, ze), (e, y1, ze), (e, y1, ze + ROOF_T), (e, y0, ze + ROOF_T)], fascia)
    B.face([(-e, yt, ze), (-e, y1, ze), (-e, y1, ze + ROOF_T), (-e, yt, ze + ROOF_T)], fascia)
    # the notch's two faces, on the tower's walls
    B.face([(-HX, y0, zh), (-HX, yt, zh), (-HX, yt, zh + ROOF_T), (-HX, y0, zh + ROOF_T)],
           patch("metal"))
    B.face([(-HX, yt, zh), (-e, yt, ze), (-e, yt, ze + ROOF_T), (-HX, yt, zh + ROOF_T)],
           patch("metal"))
    gable_end(B, sl, lambda d, z: (d, y0, z), west=HX)
    gable_end(B, sl, lambda d, z: (d, y1, z))
    return B


def vestry_roof(level):
    """Along X, from its verge into the nave's wall."""
    B = Builder()
    ym = (VY0 + VY1) / 2.0
    sl = Slope(V_SOFFIT, (VY1 - VY0) / 2.0, V_TAN, level)
    sl.d = lambda co: co[1] - ym
    x0, x1, e = VX0 - OV, VX1 + 0.12, sl.edge
    for sgn in (-1.0, 1.0):
        for a, b, row in sl.strips():
            B.face([(x0, ym + sgn * a, sl.top(a)), (x1, ym + sgn * a, sl.top(a)),
                    (x1, ym + sgn * b, sl.top(b)), (x0, ym + sgn * b, sl.top(b))],
                   sl.uv(a, row, lambda co: co[0], -sgn))
        ze = sl.under(e)
        B.face([(x0, ym + sgn * e, ze), (x1, ym + sgn * e, ze), (x1, ym, sl.under(0.0)),
                (x0, ym, sl.under(0.0))], patch("verge_soffit"))
        B.face([(x0, ym + sgn * e, ze), (x1, ym + sgn * e, ze), (x1, ym + sgn * e, ze + ROOF_T),
                (x0, ym + sgn * e, ze + ROOF_T)],
               lambda co, ze=ze: ((co.x + 24.0) * PPM, L.FASC_Y0 + (co.z - ze) * PPM))
    gable_end(B, sl, lambda d, z: (x0, ym + d, z))
    gable_end(B, sl, lambda d, z: (x1, ym + d, z))
    return B


def saddle():
    """The sheet saddle between the slope and the tower: level across, falling
    from the gable to the tower's back corner, where the gutter starts."""
    B = Builder()
    fn = patch("metal")
    zt = Z_SOFFIT + ROOF_T

    def sec(y, h):
        return [(-HX - 0.10, y, zt - 0.20), (-HX + h / TAN + 0.08, y, zt + h),
                (-HX - 0.10, y, zt + h)]
    a, b = sec(-HY, SADDLE), sec(TY1 - 0.04, 0.03)
    for k in range(3):
        j = (k + 1) % 3
        B.face([a[k], a[j], b[j], b[k]], fn)
    B.face(a, fn)
    B.face(b[::-1], fn)
    return B


# ======================================================================= steps
def steps(name, s, width, profile, level):
    """A flight across *width* at *s* on a wall, out by *profile*; on the last
    tier its landing and a ramp of the same extent."""
    B = Builder()
    fr = SB.Frame(*WALLS[name])
    if level == 3:
        profile = profile[:3] + profile[-1:]
    a0, a1 = s - width / 2.0, s + width / 2.0
    P = fr.P
    px, py, pw, _ph = L.PAVE
    for (d0, z0), (d1, z1) in SB.edges(profile):
        if abs(z1 - z0) < EPS and z0 > EPS:                   # a tread
            if d1 - d0 > 0.5:                                 # a landing, slab by slab
                n = max(1, int(round(width / 1.5))) if level < 3 else 1
                for i in range(n):
                    b0, b1 = a0 + width * i / n, a0 + width * (i + 1) / n
                    B.face([P(b0, z0, d0), P(b0, z0, d1), P(b1, z0, d1), P(b1, z0, d0)],
                           lambda co, b0=b0, n=n: (
                               px + (fr.s_of(co) - b0) * pw / (width / n),
                               py + max(0.0, fr.out_of(co)) * PPM))
            else:
                B.face([P(a0, z0, d0), P(a0, z0, d1), P(a1, z0, d1), P(a1, z0, d0)],
                       uv_stone(lambda co, d0=d0: (fr.s_of(co) + 2.0,
                                                   0.30 + 0.7 * (fr.out_of(co) - d0))))
        elif z0 > z1:                                         # a riser, or the ramp
            B.face([P(a0, z0, d0), P(a0, z1, d1), P(a1, z1, d1), P(a1, z0, d0)],
                   uv_stone(lambda co: (fr.s_of(co) + 5.0, co.z)))
        else:                                                 # the back and the foot
            B.face([P(a0, z0, d0), P(a1, z0, d0), P(a1, z1, d1), P(a0, z1, d1)], patch("blank"))
    # the landing's front and back edges carry the slabs' joints
    n = max(1, int(round(width / 1.5))) if level < 3 else 1
    for a in (a0, a1):
        SB.fill_planar(B, [profile], lambda d, z, a=a: P(a, z, d),
                       uv_stone(lambda co: (fr.out_of(co) + 9.35, co.z)))
    if n > 1:
        joints = [a0 + width * i / n for i in range(1, n)]
        for e in [e for e in B.bm.edges if e.calc_length() > width - 1e-3
                  and any(abs(v.co.z - profile[1][1]) < EPS for v in e.verts)]:
            z = e.verts[0].co.z
            d = fr.out_of(e.verts[0].co)
            if d > profile[2][0] + EPS:
                continue
            for f in list(e.link_faces):
                vs = [loop.vert.co.copy() for loop in f.loops]
                uvs = {tuple(loop.vert.co): tuple(loop[B.uv].uv) for loop in f.loops}
                B.bm.faces.remove(f)
                pts, uv = [], []
                for i, co in enumerate(vs):
                    nx = vs[(i + 1) % len(vs)]
                    pts.append(tuple(co))
                    uv.append(Vector(uvs[tuple(co)]) * L.ATLAS)
                    if abs(co.z - z) < EPS and abs(nx.z - z) < EPS and (nx - co).length > width - 1e-3:
                        k = sorted(joints, reverse=fr.s_of(co) > fr.s_of(nx))
                        for q in k:
                            t = abs(q - fr.s_of(co)) / width
                            pts.append(P(q, z, d))
                            uv.append((Vector(uvs[tuple(co)]) * (1 - t)
                                       + Vector(uvs[tuple(nx)]) * t) * L.ATLAS)
                B.face(pts, uv)
            if e.is_valid and not e.link_faces:
                B.bm.edges.remove(e)
    return B


# =================================================================== assembly
def build_lod(level):
    paint = RS.Paint(L.ATLAS, strip=L.PIPE_STRIP)
    parts = [(tower(level), "tmp_tower"), (vestry(level), "tmp_vestry"),
             (nave_roof(level), "tmp_roof"), (vestry_roof(level), "tmp_vestry_roof"),
             (cross(level), "tmp_cross"),
             (steps("front", HX, MAIN_W, MAIN_STEPS, level), "tmp_steps"),
             (steps("t_west", TOWER / 2.0, 1.80, SIDE_STEPS, level), "tmp_steps_t"),
             (steps("v_front", 2.5, 1.80, SIDE_STEPS, level), "tmp_steps_v")]
    pipes = DP.solids(FAR_PIPES if level == 3 else [p for _w, p in ALL_PIPES],
                      *PIPE_MODES[level], L.PIPE_STRIP, L.ATLAS)
    if level < 3:
        parts += [(saddle(), "tmp_saddle")] + pipes
    if RAILS[level]:
        parts += HR.solids([MAIN], 0, paint)
    obj = union(to_object(nave(level), "tmp_nave"),
                [to_object(B, name) for B, name in parts], snap=asset_build.SNAP)
    obj.name = "{}_LOD{}".format(L.ASSET, level)
    obj.data.name = obj.name + "_mesh"
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=1e-4)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    # merge the coplanar splits the regions and the boolean left; UV seams stay
    bmesh.ops.dissolve_limit(bm, angle_limit=0.001, verts=bm.verts[:],
                             edges=bm.edges[:], delimit={'UV', 'MATERIAL'})
    bm.to_mesh(obj.data)
    bm.free()
    guard = RS.Paint(L.ATLAS, patch=SB.patch_centre(L.PATCHES["guard"]))
    loose = RS.snow_guards(GUARDS, GUARD_MODES[level], guard, 0.40)
    if level == 3:
        for B, _name in pipes:
            bmesh.ops.recalc_face_normals(B.bm, faces=B.bm.faces[:])
        loose = loose + pipes
    if loose:
        RS.append(obj, loose, check=True)
    return obj


# ===================================================================== checks
def check_layout():
    """The constraints that are invisible in the numbers and plain once
    rendered; a list of what is wrong."""
    p = []
    if not 0.05 < INTO < ROOF_T - 0.05:
        p.append("the walls run through a roof or stop short of it")
    if abs(math.hypot(PYR, Z_TIP - Z_COPPER) - L.PYRAMID_S) > 0.02:
        p.append("the copper region is not the pyramid's slope")
    if not 2.0 <= L.LEAF_H <= 2.4:
        p.append("the main leaf leaves the door band")
    top = V_SOFFIT + (VY1 - VY0) / 2.0 * V_TAN + ROOF_T
    if top > Z_SOFFIT - OV * TAN - 0.3:
        p.append("the vestry's ridge crowds the nave's eave")
    if abs(Z_FLOOR - MAIN_STEPS[1][1]) > EPS:
        p.append("the landing is not at the floor")
    portal = box_of(outline("portal", HX, Z_FLOOR + SILL, 0)[0])
    if MAIN_W / 2.0 < portal[1] - HX + 0.3:
        p.append("the landing is narrower than the portal")

    spans = {}
    for name, items in ITEMS.items():
        fr = InwardFrame(*WALLS[name])
        rs = [(k, box_of(outline(k, s, z, 0)[0])) for k, s, z in items]
        spans[name] = [(k, r[0], r[1]) for k, r in rs]
        cuts = levels(99.0)
        for i, (ka, a) in enumerate(rs):
            if a[0] < 0.3 or a[1] > fr.L - 0.3:
                p.append("%s: %s at %.2f crowds a corner" % (name, ka, a[0]))
            if ka == "round" and any(a[2] - 0.05 < c < a[3] + 0.05 for c in cuts):
                p.append("%s: a wall strip's edge crosses the round window" % name)
            for kb, b in rs[i + 1:]:
                if overlap(a, b, 0.03):
                    p.append("%s: %s and %s overlap" % (name, ka, kb))
    spans["west"] += [("vestry", HY - VY1, HY - VY0 + OV, 0.12),
                      ("tower", HY - TY1, 2 * HY, 0.25)]
    for name, y in (("west", w) for w in WEST_Y):
        if y - 0.7 < TY1 + 0.3 or y + 0.7 > VY0 - 0.3:
            p.append("a west window crowds the tower or the vestry")
    spans["v_front"].append(("steps", 2.5 - 0.9, 2.5 + 0.9))
    for w, pipe in ALL_PIPES:
        p += DP.problems(pipe, "the %s downpipe at %.2f" % (w, pipe.s), spans.get(w, []))
    p += HR.problems(MAIN, "the main handrail", door_w=L.OPENINGS["portal"][0]
                     + 2 * L.OPENINGS["portal"][2])
    return p


def build_all():
    return BUILD.build_all(check_layout, build_lod)


# ====================================================================== facts
def facts():
    """The sidecar's per-asset half, in the build frame: one floor, the nave
    with the tower's base and the vestry."""
    area = 4.0 * HX * HY + TOWER * TOWER + (VX1 - VX0) * (VY1 - VY0)
    return {
        "hero": False,
        "dwellings": 0,
        "footprint": [(-HX, -HY), (HX, -HY), (HX, HY), (-HX, HY), (-HX, VY1), (VX0, VY1),
                      (VX0, VY0), (-HX, VY0), (-HX, TY1), (TX0, TY1), (TX0, TY0), (TX1, TY0)],
        "storeys": [(Z_FLOOR, area)],
        "doors": [
            model_facts.wall_door("main", "entrance", *WALLS["front"], HX, Z_FLOOR + SILL,
                                  L.LEAF_W, L.LEAF_H, main=True),
            model_facts.wall_door("tower", "service", *WALLS["t_west"], TOWER / 2.0, 0.30 + SILL,
                                  L.SIDE_W, L.SIDE_H),
            model_facts.wall_door("vestry", "entrance", *WALLS["v_front"], 2.5, 0.30 + SILL,
                                  L.SIDE_W, L.SIDE_H)],
    }


def render_views(out_dir, level=0, res=(1400, 1000)):
    """The working views CLAUDE.md asks for before export, and more at eye
    level; not committed."""
    return SB.render_views(BUILD, out_dir, level, res, figures=((1.9, -15.2), (-9.6, 2.4)),
                           views=(
        SB.AERIAL, SB.AERIAL_REAR, SB.orbit("aerial_west", (-1.0, -0.7, 0.9)),
        SB.look("eye_front", (11.0, -34.0, 1.7), (-3.0, -8.0, 10.0), 24.0),
        SB.look("eye_yard", (-26.0, -20.0, 1.7), (-6.0, 0.0, 7.0), 24.0),
        SB.look("portal", (5.2, -21.0, 1.7), (0.0, -12.0, 3.4), 35.0),
        SB.look("windows", (15.0, -6.0, 1.7), (6.0, 0.5, 3.2), 28.0),
        SB.look("yard", (-14.5, -3.0, 1.7), (-7.0, 4.0, 2.4), 26.0),
        SB.look("tower_door", (-19.0, -13.5, 1.7), (-11.0, -9.4, 2.6), 30.0),
        SB.look("notch", (-13.0, 6.0, 15.0), (-6.0, -8.0, 7.0), 40.0),
        SB.look("belfry", (-20.0, -26.0, 24.0), (-8.5, -9.6, 22.5), 50.0)))


if __name__ == "__main__":
    BUILD.main(build_all, facts)
