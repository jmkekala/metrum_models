# SPDX-License-Identifier: GPL-3.0-or-later

"""vastapainotrukki: an electric counterbalance forklift, all four tiers.

    python3 trukki_atlas.py export
    blender --background --python build.py

A 2.5 tonne four-wheeled truck with an open cab (CLAUDE.md, Off-road
machines, The forklift). The body (part 0) is the frame, the battery hood,
the cowl with the dash, the counterweight with its wheel arches, the fixed
outer mast with the lift rams, the overhead guard on four legs, the seat,
the steering wheel and every lamp. The drive wheels (1, 2) are fixed; the
rear wheels (3, 4) steer 70 degrees either way inside the arches. The inner
mast (13) slides up in the outer one, and the fork carriage (14), with its
load backrest and the two forks, slides up in the inner mast.

Every solid is closed and apart from its neighbours by A.G; seen from above
no solid of the inner mast lies over one of the carriage or of the body, so
neither slide can run into anything (check_layout()).

The numbers and the pictures are trukki_atlas.py's (A), in the side view
(s forward, h up; the build frame's y is -s). The origin is on the ground at
the centre of the plan box: the forks' tips at s +1.80, the tail at -1.80.
"""

import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(HERE))),
                                "scripts"))
import asset_build  # noqa: E402
import model_facts as mf  # noqa: E402
import timber_unit as TU  # noqa: E402  (its closed solids and their check)
import vehicle_build as VB  # noqa: E402
import vehicle_ids as vi  # noqa: E402
import trukki_atlas as A  # noqa: E402

asset_build.check_toolchain()
ASSET = A.ASSET
V = VB.VehicleAsset(ASSET, HERE, [("plain", True)], "plain", "forklift",
                    preview_paint=(0.55, 0.33, 0.05))       # a muted yellow
G = A.G
JOINTS = {
    "mast": mf.slide(13, (0.0, -sum(A.IN_TIE_S) / 2.0, A.IN_H[1] - 0.05), A.LIFT_MAST),
    "carriage": mf.slide(14, (0.0, -sum(A.BAR_S) / 2.0, sum(A.BARS[1]) / 2.0), A.LIFT_CARRIAGE),
}


# ================================================================ mapping
def S(co):
    return -co[1]


def H(co):
    return co[2]


def X(co):
    return co[0]


def kp(name, paint=False, surface=0):
    return TU.K(rect=A.REG[name], paint=paint, surface=surface)


def kv(reg, fu, fv, paint=False):
    return TU.K(uv=lambda co: A.at(reg, fu(co), fv(co)), paint=paint)


(PAINT, FARPAINT, DARK, GUARD, MASTP, STEEL, RUBBER, VINYL, CHROME, HOUSING, TRIM) = (
    kp("paint", True), kp("far_paint", True), kp("dark"), kp("guard"), kp("mastp"), kp("steel"),
    kp("rubber"), kp("vinyl"), kp("chrome"), kp("housing"), kp("trim"))
SIDE, REARK, TOPK = kv("side", S, H, True), kv("rear", X, H, True), kv("top", X, S, True)
FLOORK, ROOFK, FARSIDE = kv("floor", X, S), kv("roof", X, S), kv("far_side", S, H)
DASHK = kv("dash", X, lambda co: (co[2] - A.DASH[0][1]) / (A.DASH[1][1] - A.DASH[0][1]) * A.DASH_LEN)
MAST_SIDE = kv("mast", lambda co: -co[1] - A.OUT_S[0], H)
MAST_FACE = kv("mast", lambda co: abs(co[0]) - A.IN_X[0], H)
CHAINK = kv("chain", lambda co: abs(co[0]) - A.CHAIN_X[0] + 0.005, H)
SEAT_TOP = kv("seat", X, lambda co: -co[1] + 0.72)
SEAT_FRONT = kv("seat", X, lambda co: co[2] - 1.08)
LAMP_PATCH = {3: "lens_red", 4: "lens_amber", 5: "lens_amber", 13: "lens_amber"}


def lens(lamp):
    return kp(LAMP_PATCH.get(lamp, "lens_white"), surface=lamp)


class Pick:
    """A face's K by the way it faces: side (x), front (forward), rear, top,
    bottom; *other* where one is not named."""

    def __init__(self, other, side=None, front=None, rear=None, top=None, bottom=None):
        self.k = {"side": side or other, "front": front or other, "rear": rear or other,
                  "top": top or other, "bottom": bottom or other}

    def __call__(self, n, cos=None):
        ax = int(np.argmax(np.abs(n)))
        if ax == 0:
            return self.k["side"]
        if ax == 1:
            return self.k["front" if n[1] < 0 else "rear"]
        return self.k["top" if n[2] > 0 else "bottom"]


PAINTED = Pick(PAINT, side=SIDE, rear=REARK, top=TOPK, bottom=DARK)
HOODK = Pick(PAINT, side=SIDE, top=TOPK, bottom=DARK)
MAST = Pick(MASTP, side=MAST_SIDE, front=MAST_FACE, rear=MAST_FACE)


# ================================================================ solids
def pt(x, s, h):
    return (x, -s, h)


def unit(v):
    v = np.asarray(v, float)
    return v / np.linalg.norm(v)


def normal(cos):
    p = np.asarray(cos, float)
    n = np.zeros(3)
    for i in range(len(p)):
        n += np.cross(p[i], p[(i + 1) % len(p)])
    return n


def finish(Sd, k, B):
    """Give solid *Sd* its faces' Ks, *k* a K or a pick(outward normal, cos),
    and emit it."""
    if not isinstance(k, TU.K):
        sg = 1.0 if Sd.volume() > 0 else -1.0
        Sd.faces = [(cos, k(sg * normal(cos), cos), uvs, sm) for cos, _k, uvs, sm in Sd.faces]
    else:
        Sd.faces = [(cos, k, uvs, sm) for cos, _k, uvs, sm in Sd.faces]
    return Sd.emit(B)


def loft(B, rings, k, smooth=False, clip=True):
    return finish(TU.loft(rings, DARK, smooth=smooth, clip=clip), k, B)


def arc(c, r, a0, a1, n):
    """n + 1 points round c from a0 to a1 degrees."""
    return [A.polar(c, r, a0 + (a1 - a0) * k / n) for k in range(n + 1)]


def strip(pts, w):
    """The outline of polyline *pts* with half width *w*, mitred, square ends."""
    p = [np.asarray(q, float) for q in pts]
    n = len(p)
    d = [unit(p[i + 1] - p[i]) for i in range(n - 1)]

    def left(v):
        return np.array((-v[1], v[0]))
    offs = []
    for i in range(n):
        if i in (0, n - 1):
            offs.append(left(d[min(i, n - 2)]) * w)
        else:
            m = unit(left(d[i - 1]) + left(d[i]))
            offs.append(m * w / float(m @ left(d[i])))
    return [tuple(p[i] + offs[i]) for i in range(n)] + [tuple(p[i] - offs[i]) for i in range(n)][::-1]


def prism_x(B, prof, x0, x1, k):
    """Side-view outline *prof* [(s, h)] between x0 and x1."""
    return loft(B, [[pt(x, s, h) for s, h in prof] for x in (x0, x1)], k)


def prism_z(B, plan, h0, h1, k, smooth=False):
    """Plan outline *plan* [(x, s)] between h0 and h1."""
    return loft(B, [[pt(x, s, h) for x, s in plan] for h in (h0, h1)], k, smooth)


def box(B, x0, x1, s0, s1, h0, h1, k):
    lo, hi = (min(x0, x1), -max(s0, s1), h0), (max(x0, x1), -min(s0, s1), h1)
    return finish(TU.box(lo, hi, DARK), k, B)


def tube(B, a, b, r, n, x, k):
    """A bar in the side plane from a to b (s, h), its axis at x."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    d = unit(b - a)
    nrm = (-d[1], d[0])
    ang = [2 * math.pi * (i + 0.5) / n for i in range(n)]
    rings = [[pt(x + r * math.cos(t), c[0] + r * math.sin(t) * nrm[0],
                 c[1] + r * math.sin(t) * nrm[1]) for t in ang] for c in (a, b)]
    return TU.loft(rings, k, k, k).emit(B)


def tube_x(B, c, r, n, x0, x1, k):
    ang = [2 * math.pi * (i + 0.5) / n for i in range(n)]
    rings = [[pt(x, c[0] + r * math.cos(t), c[1] + r * math.sin(t)) for t in ang]
             for x in (x0, x1)]
    return TU.loft(rings, k, k, k).emit(B)


def tube_z(B, x, s, r, n, h0, h1, kside, ktop=None, kbot=None):
    ang = [2 * math.pi * (i + 0.5) / n for i in range(n)]
    rings = [[pt(x + r * math.cos(t), s + r * math.sin(t), h) for t in ang] for h in (h0, h1)]
    return TU.loft(rings, kside, kbot or kside, ktop or kside).emit(B)


class FlipY:
    """A builder seen through y -> -y, so TU.lens_box(), whose lenses face
    the rear, makes a housing whose lenses face the front."""

    def __init__(self, B):
        self.B = B

    def face(self, cos, uvfn, surface=0, paint=False, smooth=False):
        return self.B.face([(c[0], -c[1], c[2]) for c in cos][::-1],
                           lambda co: uvfn((co[0], -co[1], co[2])), surface, paint, smooth)


def tetra(B, tri, apex, k):
    """A lens as one flat triangle, closed behind: LOD2's lamp faces."""
    S_ = TU.Solid()
    S_.add(tri, k)
    for i in range(3):
        S_.add([tri[i], apex, tri[(i + 1) % 3]], HOUSING)
    return S_.emit(B)


def keel(B, quad, apex, k):
    """A bar of the far tier: its seen face *quad* whole, closed behind by
    four faces to *apex*. Six triangles where a box takes twelve."""
    S_ = TU.Solid()
    S_.add(quad, DARK)
    for i in range(4):
        S_.add([quad[(i + 1) % 4], quad[i], apex], DARK)
    return finish(S_, k, B)


# ================================================================ lamps
# cells from the outside in: |x| from, to, lamp ("ind": 4 on the left, 5 on the right)
FRONT_POD = dict(x=(0.40, 0.56), s=(0.358, 0.40), h=(1.79, 1.89), band=(1.80, 1.88),
                 cells=((0.555, 0.515, "ind"), (0.505, 0.405, 7)))
REAR_POD = dict(x=(0.40, 0.56), s=(-1.172, -1.21), h=(1.71, 1.80), band=(1.72, 1.79),
                cells=((0.555, 0.51, "ind"), (0.50, 0.455, 3), (0.445, 0.405, 6)))


def pod(B, spec, sgn, level):
    """A lamp housing with its row of lenses on the face at spec["s"][1]."""
    back, face = spec["s"]
    front = face > back
    cells = []
    for xo, xi, lamp in spec["cells"]:
        k = lens((4 if sgn > 0 else 5) if lamp == "ind" else lamp)
        cells.append((min(sgn * xo, sgn * xi), max(sgn * xo, sgn * xi), k))
    if level == 2:
        (z0, z1), e = spec["band"], 0.002
        for xa, xb, k in cells:
            tetra(B, [pt(xa + e, face, z0 + e), pt(xb - e, face, z0 + e),
                      pt((xa + xb) / 2, face, z1 - e)],
                  pt((xa + xb) / 2, face + (-0.03 if front else 0.03), (z0 + z1) / 2), k)
        return
    x0, x1 = sorted((sgn * spec["x"][0], sgn * spec["x"][1]))
    if front:
        TU.lens_box(FlipY(B), x0, x1, back, face, *spec["h"], spec["band"], cells, HOUSING)
    else:
        TU.lens_box(B, x0, x1, -back, -face, *spec["h"], spec["band"], cells, HOUSING)


def beacon(B, level):
    s, r, z0, zl, z1 = A.BEACON
    if level == 2:
        return tetra(B, [pt(-r * 0.8, s - r * 0.6, z1), pt(r * 0.8, s - r * 0.6, z1),
                         pt(0.0, s + r * 0.8, z1)], pt(0.0, s, zl), lens(13))
    n = 8 if level == 0 else 4
    tube_z(B, 0.0, s, r + 0.008, n, z0, zl - G, HOUSING)
    tube_z(B, 0.0, s, r, n, zl, z1, lens(13), lens(13), HOUSING)


def lamps(B, level):
    for sgn in (1, -1):
        pod(B, FRONT_POD, sgn, level)
        pod(B, REAR_POD, sgn, level)
    beacon(B, level)


# ================================================================ the body
def frame(B, level):
    """The belly under the hood, the block between the drive wheels whose
    top is the floor, and the cowl's foot on it."""
    hw = A.CHASSIS_HW
    s0, s1, _w, h0, _h1 = A.HOOD
    if level == 2:
        # with the counterweight's foot as a tongue under it, between the wheels
        tail, top = A.CW_RINGS[0][2], A.CW_RINGS[0][0] - G
        prof = [(tail, A.CW_Z0), (s0, A.CW_Z0), (s0, A.BELLY), (A.NOSE, A.BELLY), (A.NOSE, A.FLOOR),
                (s1 + G, A.FLOOR), (s1 + G, h0 - G), (A.CW_FRONT - G, h0 - G), (A.CW_FRONT - G, top),
                (tail, top)]
        return prism_x(B, prof, -hw, hw, DARK)
    box(B, -hw, hw, s0, s1, A.BELLY, h0 - G, DARK)
    box(B, -hw, hw, s1 + G, A.NOSE, A.BELLY, A.FLOOR, Pick(DARK, top=FLOORK))
    box(B, -hw, hw, A.COWL[0], A.NOSE, A.FLOOR + G, A.COWL[3] - G, TRIM)
    s0, s1, w, h0, h1 = A.STEP        # a step either side, between the hood and the wheel
    for sgn in (1, -1):
        box(B, sgn * (hw + G), sgn * w, s0, s1, h0, h1, Pick(PAINT, side=SIDE, top=TRIM, bottom=DARK))


def hood(B, level):
    s0, s1, hw, h0, h1 = A.HOOD
    c = A.HOOD_CHAMFER
    if level == 2:
        return box(B, -hw, hw, s0, s1, h0, h1, HOODK)
    sec = [(-hw, h0), (hw, h0), (hw, h1 - c), (hw - c, h1), (-hw + c, h1), (-hw, h1 - c)]
    loft(B, [[pt(x, s, h) for x, h in sec] for s in (s0, s1)], HOODK)


def cowl(B, level):
    s0, s1, hw, h0, h1 = A.COWL
    (sa, ha), (sb, hb) = A.DASH
    if level == 2:      # the dash's slope runs down to the foot
        return prism_x(B, [(s0, h0), (s1, h0), (s1, h1), (sb, hb)], -hw, hw,
                       Pick(PAINT, side=SIDE, top=TRIM, bottom=DARK))
    prof = [(s0, h0), (s1, h0), (s1, h1), (sb, hb), (sa, ha)]

    def pick(n, cos):
        if abs(n[0]) >= max(abs(n[1]), abs(n[2])):
            return SIDE
        if n[1] > 0 and n[2] > 0.2 * abs(n[1]):
            return DASHK
        return TRIM if n[2] > abs(n[1]) else DARK if n[2] < -abs(n[1]) else PAINT
    prism_x(B, prof, -hw, hw, pick)


def fender(B, sgn, level):
    """A round mudguard over a drive wheel."""
    a0, a1 = A.FENDER_A
    prof = strip(arc((A.AXLE_F, A.R_F), A.FENDER_R, a0, a1, (6, 4)[level]), A.FENDER_T)
    prism_x(B, prof, sgn * A.FENDER_X[0], sgn * A.FENDER_X[1], PAINT)


def cw_ring(k, n):
    """The counterweight's plan at ring *k*: the front edge, the sides, the
    round corners (*n* segments each) and the tail."""
    h, w, r, rc = A.CW_RINGS[k]
    left = [(w - rc + rc * math.cos(a), r + rc + rc * math.sin(a))
            for a in np.linspace(0.0, -math.pi / 2, n + 1)]
    plan = [(w, A.CW_FRONT)] + left + [(-x, s) for x, s in left[::-1]] + [(-w, A.CW_FRONT)]
    return [pt(x, s, h) for x, s in plan]


def lip_plan(n, m):
    """The counterweight's foot in plan: the spine between the arches and
    the lip behind them. The arches are round about each steering wheel's
    upright axis, *n* chords a quarter; the lip follows the tail's corners."""
    _h, w, r, rc = A.CW_RINGS[0]
    c = (A.X_R, A.AXLE_R)
    s_lip = c[1] - A.ARCH_R
    a_lip = math.degrees(math.asin((s_lip - (r + rc)) / rc))        # where the corner meets it
    half = [(A.SPINE, A.CW_FRONT)] + arc(c, A.ARCH_R, 180.0, 270.0, n)
    half += arc((w - rc, r + rc), rc, a_lip, -90.0, m)
    return half + [(-x, s) for x, s in half[::-1]]


def counterweight(B, level):
    if level == 2:
        _h, w, r, _rc = A.CW_RINGS[2]
        plan = [(w, A.CW_FRONT), (w, r + 0.18), (w - 0.16, r), (-w + 0.16, r), (-w, r + 0.18),
                (-w, A.CW_FRONT)]
        return prism_z(B, plan, A.CW_RINGS[0][0], A.CW_TOP, PAINTED)
    ks = range(len(A.CW_RINGS)) if level == 0 else (0, 2, 4, 6, 7)
    loft(B, [cw_ring(k, (7, 2)[level]) for k in ks], PAINTED, smooth=True)
    c = (A.X_R, A.AXLE_R)

    def pick(n, cos):
        mid = np.mean(np.asarray(cos, float), axis=0)
        in_arch = math.hypot(abs(mid[0]) - c[0], -mid[1] - c[1]) < A.ARCH_R + 0.012
        if abs(n[2]) > max(abs(n[0]), abs(n[1])) or in_arch:
            return DARK
        if abs(n[0]) > abs(n[1]):
            return DARK if abs(mid[0]) < 0.45 else SIDE
        return REARK if n[1] > 0 else DARK
    prism_z(B, lip_plan((6, 3)[level], (3, 1)[level]), A.CW_Z0, A.CW_RINGS[0][0] - G, pick)


def outer_mast(B, level):
    (x0, x1), (s0, s1), (h0, h1) = A.OUT_X, A.OUT_S, A.OUT_H
    t0, t1 = A.OUT_TIE_S
    if level == 2:
        # an upright a side, the inner channel in it
        # (a wedge in plan: its front and its outer side whole)
        for sgn in (1, -1):
            plan = [(sgn * x1, s0), (sgn * x1, A.IN_S[1]), (sgn * A.IN_X[0], A.IN_S[1])]
            prism_z(B, plan, h0, A.IN_H[1], MAST)
        xi, sf, top = A.IN_X[0] - G, A.IN_S[1], A.IN_H[1]      # the head tie between them
        keel(B, [pt(-xi, sf, top - 0.12), pt(xi, sf, top - 0.12), pt(xi, sf, top), pt(-xi, sf, top)],
             pt(0.0, s0 + 0.02, top - 0.06), MASTP)
        return
    for sgn in (1, -1):
        box(B, sgn * x0, sgn * x1, s0, s1, h0, h1, MAST)
        if level == 0:      # a lift ram, and a tilt ram's rod from the cowl to the channel
            x, s, r, z0, z1 = A.RAM
            tube_z(B, sgn * x, s, r, 8, z0, z1, MASTP, CHROME)
            tube(B, (A.NOSE + G, 0.80), (s0 - G, 0.80), 0.02, 6, sgn * (x0 + x1) / 2, CHROME)
    box(B, -x1, x1, t0, t1, h1 - 0.12, h1, MASTP)
    box(B, -x1, x1, t0, t1, 0.12, 0.24, MASTP)


def guard_loop(B, sgn, level):
    """A leg, the roof's rail and a leg; on the far tier the legs taper to
    their feet."""
    prof = list(A.GUARD_OUT) + list(A.GUARD_IN[1:3] if level == 2 else A.GUARD_IN)
    prism_x(B, prof, sgn * A.GUARD_X[0], sgn * A.GUARD_X[1], GUARD)


def guard(B, level):
    for sgn in (1, -1):
        guard_loop(B, sgn, level)
    xi = A.GUARD_X[0] - G
    if level == 2:
        # open, as the roof is: the cross members and two wider slats that
        # cover what the five do, each flat on top and keeled below
        (f0, f1), (r0, r1) = A.CROSS
        w = A.SLATS * A.SLAT_W / 2.0
        mid = [(r1 + (f0 - r1) * (k + 1) / 3.0) for k in range(2)]
        top = A.ROOF[1] - 0.006
        for sa, sb in [(r0, r1), (f0, f1)] + [(c - w / 2, c + w / 2) for c in mid]:
            keel(B, [pt(-xi, sa, top), pt(xi, sa, top), pt(xi, sb, top), pt(-xi, sb, top)],
                 pt(0.0, (sa + sb) / 2, top - 0.05), GUARD)
        return
    for sa, sb in A.CROSS:
        box(B, -xi, xi, sa, sb, *A.ROOF, GUARD)
    for sc in A.slat_s():
        box(B, -xi, xi, sc - A.SLAT_W / 2, sc + A.SLAT_W / 2, *A.SLAT_H, GUARD)


def seat(B, level):
    if level == 2:      # the back alone, a wedge down to the hood
        b = A.SEAT_BACK
        prof = [(b[0][0], A.SEAT[0][1]), (b[1][0], A.SEAT[0][1]), ((b[3][0] + b[4][0]) / 2, b[4][1])]
        return prism_x(B, prof, -A.SEAT_HW, A.SEAT_HW, VINYL)
    prism_x(B, A.SEAT, -A.SEAT_HW, A.SEAT_HW, Pick(VINYL, top=SEAT_TOP))
    prism_x(B, A.SEAT_BACK, -A.SEAT_HW + 0.01, A.SEAT_HW - 0.01, Pick(VINYL, front=SEAT_FRONT))


def steering(B, level):
    """The column from the dash, the hub, and the wheel: a real ring on
    three spokes, or one flat disc."""
    c, ax = np.array(A.WHEEL_C), np.array(A.WHEEL_AXIS)
    n = (8, 4)[level]
    tube(B, c - 0.27 * ax, c - (0.02 + G) * ax, 0.028, n, 0.0, TRIM)
    if level == 1:
        return tube(B, c - 0.02 * ax, c + 0.012 * ax, A.WHEEL_R, 6, 0.0, TRIM)
    tube(B, c - 0.02 * ax, c + 0.012 * ax, 0.04, n, 0.0, TRIM)
    c3, a3 = np.array(pt(0.0, *c)), np.array((0.0, -ax[0], ax[1]))
    e1 = np.array((1.0, 0.0, 0.0))
    e2 = np.cross(a3, e1)
    N, M, R, r = 14, 5, A.WHEEL_R, A.WHEEL_T
    ring = [[tuple(c3 + (R + r * math.cos(2 * math.pi * j / M))
                   * (math.cos(2 * math.pi * i / N) * e1 + math.sin(2 * math.pi * i / N) * e2)
                   + r * math.sin(2 * math.pi * j / M) * a3) for j in range(M)] for i in range(N)]
    Sd = TU.Solid()
    for i in range(N):
        for j in range(M):
            Sd.add([ring[i][j], ring[(i + 1) % N][j], ring[(i + 1) % N][(j + 1) % M],
                    ring[i][(j + 1) % M]], TRIM, smooth=True)
    Sd.emit(B)
    for deg in (90.0, 210.0, 330.0):
        d = math.cos(math.radians(deg)) * e1 + math.sin(math.radians(deg)) * e2
        p = np.cross(a3, d)
        rings = [[tuple(c3 + t * d + u * 0.012 * p + v * 0.006 * a3)
                  for u, v in ((1, 1), (-1, 1), (-1, -1), (1, -1))]
                 for t in (0.04 + G, R - r - G)]
        TU.loft(rings, TRIM).emit(B)


def handle(B):
    """A grab rail on the left front leg, behind it."""
    x = sum(A.GUARD_X) / 2.0
    tube(B, (0.262, 1.33), (0.256, 1.67), 0.012, 6, x, GUARD)
    for h, s_leg in ((1.36, 0.3049), (1.64, 0.2990)):
        tube(B, (0.262 + 0.012 + G, h), (s_leg - 0.004, h), 0.008, 4, x, GUARD)


def levers(B):
    for x in (-0.22, -0.28, -0.34):
        tube(B, (0.315, A.COWL[4] + 0.006), (0.275, 1.25), 0.008, 4, x, TRIM)
        tube(B, (0.275 - 0.0006, 1.252), (0.267, 1.278), 0.014, 4, x, VINYL)


def body(level):
    """Part 0: everything that neither turns nor slides."""
    B = TU.new()
    frame(B, level)
    hood(B, level)
    cowl(B, level)
    for sgn in (1, -1):
        fender(B, sgn, level)
    counterweight(B, level)
    outer_mast(B, level)
    guard(B, level)
    seat(B, level)
    steering(B, level)
    if level == 0:
        levers(B)
        handle(B)
    lamps(B, level)
    return B


# ================================================================ the lift
def mast(level):
    """Part 13: the inner mast: two channels, the ties between their backs
    and, drawn on two strips, the lift chains."""
    B = TU.new()
    (x0, x1), (s0, s1), (h0, h1) = A.IN_X, A.IN_S, A.IN_H
    for sgn in (1, -1):
        box(B, sgn * x0, sgn * x1, s0, s1, h0, h1, MAST)
        if level == 0:
            box(B, sgn * A.CHAIN_X[0], sgn * A.CHAIN_X[1], *A.CHAIN_S, *A.CHAIN_H,
                Pick(MASTP, front=CHAINK, rear=CHAINK))
            x, sc, r, w = A.SHEAVE
            tube_x(B, (sc, h1 - 0.05), r, 8, sgn * (x - w), sgn * (x + w), STEEL)
    ties = ((h1 - 0.10, h1), (h0 + 0.02, h0 + 0.12)) + (((1.00, 1.08),) if level == 0 else ())
    for za, zb in ties:
        box(B, -(x0 - G), x0 - G, *A.IN_TIE_S, za, zb, MASTP)
    return B


def fork(B, sgn, level):
    if level == 2:          # the blade alone, a wedge
        prof = [A.FORK[0], A.FORK[1], (A.FORK[0][0], A.FORK[4][1])]
    else:
        prof = list(A.FORK)
    xc = sgn * A.FORK_X
    top = kv("fork", S, lambda co: co[0] - xc)
    prism_x(B, prof, xc - A.FORK_W / 2, xc + A.FORK_W / 2, Pick(STEEL, top=top))


def carriage(level):
    """Part 14: the two fork bars, the plates between them, the roller
    brackets that reach in between the inner channels, the load backrest and
    the forks."""
    B = TU.new()
    s0, s1 = A.BAR_S
    for za, zb in A.BARS:
        bar = kv("bar", X, lambda co, za=za: (co[2] - za) * 0.125 / (zb - za))
        box(B, -A.BAR_HW, A.BAR_HW, s0, s1, za, zb, Pick(MASTP, front=bar))
    r0, r1 = A.REST_S
    top = A.REST_TOP
    for sgn in (1, -1):
        if level == 0:
            box(B, sgn * 0.30, sgn * 0.36, s0, s1, A.BARS[0][1] + G, A.BARS[1][0] - G, MASTP)
            box(B, sgn * A.BRACKET_X[0], sgn * A.BRACKET_X[1], *A.BRACKET_S, *A.BRACKET_H, MASTP)
        for xa, xb in A.REST_BARS[:(2, 1)[level]]:
            box(B, sgn * xa, sgn * xb, r0, r1, A.BARS[1][1] + G, top - 0.04 - G, MASTP)
        fork(B, sgn, level)
    box(B, -A.BAR_HW, A.BAR_HW, r0, r1, top - 0.04, top, MASTP)
    return B


# ================================================================ tiers
WHEELS = (("f", A.AXLE_F, A.X_F, A.R_F, A.W_F, A.RIM_F, (20, 10, 6)),
          ("r", A.AXLE_R, A.X_R, A.R_R, A.W_R, A.RIM_R, (16, 10, 5)))


def wheel(level, kind, sgn):
    _k, _s, _x, r, w, rim, sides = next(q for q in WHEELS if q[0] == kind)
    return VB.wheel_solid(A.ATLAS, r, w, sides[level], A.REG["tread_" + kind],
                          A.REG["wheel_" + kind], outward=sgn,
                          rim=rim if level <= 1 else None, dish=0.035)


def far_body(level):
    """LOD2 and LOD3: everything is body."""
    B = TU.new()
    if level == 2:
        frame(B, level)
        hood(B, level)
        cowl(B, level)
        counterweight(B, level)
        outer_mast(B, level)
        guard(B, level)
        seat(B, level)
        lamps(B, level)
        s0, s1 = A.BAR_S
        for za, zb in A.BARS:
            keel(B, [pt(-A.BAR_HW, s1, za), pt(A.BAR_HW, s1, za), pt(A.BAR_HW, s1, zb),
                     pt(-A.BAR_HW, s1, zb)], pt(0.0, s0, (za + zb) / 2), MASTP)
        for sgn in (1, -1):
            fork(B, sgn, level)
        return B
    # LOD3: the foot with its wheels drawn on it, the hood and the
    # counterweight as one block, the mast with the carriage as a slab, the
    # forks as one, and the guard's roof
    hw = A.X_F + A.W_F / 2
    nose = A.AXLE_F + A.R_F + 0.001
    box(B, -hw, hw, A.REAR, nose, 0.0, 0.62, Pick(DARK, side=FARSIDE))
    box(B, -A.HOOD[2], A.HOOD[2], A.REAR, A.HOOD[1], 0.62 + G, 1.02, FARPAINT)
    box(B, -A.OUT_X[1], A.OUT_X[1], nose + G, A.FORK[0][0], A.BARS[0][0], A.IN_H[1], MASTP)
    box(B, -(A.FORK_X + A.FORK_W / 2), A.FORK_X + A.FORK_W / 2, A.FORK[0][0] + G, A.TIP,
        A.FORK[0][1], A.FORK[4][1], STEEL)
    box(B, -A.GUARD_X[1], A.GUARD_X[1], A.GUARD_OUT[2][0], A.GUARD_OUT[1][0], *A.ROOF,
        Pick(GUARD, top=ROOFK, bottom=ROOFK))
    return B


def build_lod(level):
    problems, pieces = [], []

    def add(role, B, **kw):
        problems.extend(TU.check_solids(B, "LOD%d %s" % (level, role)))
        pieces.append(VB.Piece(role, B, **kw))
    if level >= 2:
        add("body", far_body(level))
        if level == 2:
            for kind, s, x, r, _w, _rim, _n in WHEELS:
                for sgn in (1, -1):
                    W = wheel(level, kind, sgn)
                    c = (sgn * x, -s, r)
                    for v in W.bm.verts:
                        v.co = [a + b for a, b in zip(v.co, c)]
                    pieces.append(VB.Piece("body", W))
    else:
        add("body", body(level))
        add("mast", mast(level), joint=JOINTS["mast"])
        add("carriage", carriage(level), joint=JOINTS["carriage"])
        part = 0
        for kind, s, x, r, _w, _rim, _n in WHEELS:
            for sgn in (1, -1):
                part += 1
                pieces.append(VB.Piece("wheel", wheel(level, kind, sgn), part=part,
                                       centre=(sgn * x, -s, r), steer=(kind == "r")))
    if problems:
        raise ValueError("\n".join(problems))
    return pieces


def footprints():
    """What each sliding part and the body's parts near them cover from
    above, (name, |x| from, to, s from, to): the slides are straight up, so
    two that do not overlap here never meet."""
    inner = [("inner channel", *A.IN_X, *A.IN_S), ("inner tie", 0.0, A.IN_X[0] - G, *A.IN_TIE_S),
             ("chain", *A.CHAIN_X, *A.CHAIN_S),
             ("sheave", A.SHEAVE[0] - A.SHEAVE[3], A.SHEAVE[0] + A.SHEAVE[3],
              A.SHEAVE[1] - A.SHEAVE[2], A.SHEAVE[1] + A.SHEAVE[2])]
    fork = [("fork bar", 0.0, A.BAR_HW, *A.BAR_S), ("bracket", *A.BRACKET_X, *A.BRACKET_S),
            ("backrest", 0.0, A.BAR_HW, *A.REST_S),
            ("fork", A.FORK_X - A.FORK_W / 2, A.FORK_X + A.FORK_W / 2, A.FORK[0][0], A.TIP)]
    x, s, r, _z0, _z1 = A.RAM
    fixed = [("outer channel", *A.OUT_X, *A.OUT_S), ("outer tie", 0.0, A.OUT_X[1], *A.OUT_TIE_S),
             ("lift ram", x - r, x + r, s - r, s + r), ("cowl", 0.0, A.COWL[2], A.COWL[0], A.NOSE),
             ("guard", 0.0, A.GUARD_X[1], A.GUARD_OUT[2][0], A.NOSE),
             ("front lamps", *FRONT_POD["x"], *FRONT_POD["s"]),
             ("mudguard", *A.FENDER_X, -0.1, A.AXLE_F + A.FENDER_R + A.FENDER_T),
             ("drive wheel", A.X_F - A.W_F / 2, A.X_F + A.W_F / 2, A.AXLE_F - A.R_F,
              A.AXLE_F + A.R_F)]
    return inner, fork, fixed


def gap(a, b):
    """The plan distance between two footprints (0: they overlap)."""
    dx = max(a[1] - b[2], b[1] - a[2], 0.0)
    ds = max(a[3] - b[4], b[3] - a[4], 0.0)
    return math.hypot(dx, ds)


def check_layout():
    problems = A.check_regions()
    length, width, height = vi.CLASSES["forklift"]["box"]
    if abs(A.REAR + A.TIP) > 1e-9 or not length - 0.10 <= A.TIP - A.REAR <= length:
        problems.append("the truck is %.3f m long about s %.3f" % (A.TIP - A.REAR,
                                                                    (A.TIP + A.REAR) / 2))
    if 2 * (A.X_F + A.W_F / 2) > width or A.BEACON[4] > height:
        problems.append("the drive wheels or the beacon leave the class box")
    if min(A.CW_RINGS, key=lambda q: q[2])[2] != A.REAR:
        problems.append("the counterweight's tail is not at the plan box's end")
    inner, fork, fixed = footprints()
    for a in inner + fork:
        for b in fixed:
            if gap(a, b) < vi.CLEARANCE + 0.002:
                problems.append("the %s passes %.1f mm from the %s" % (a[0], gap(a, b) * 1000, b[0]))
    for a in inner:
        for b in fork:
            if gap(a, b) < 0.004:
                problems.append("the %s runs through the %s" % (b[0], a[0]))
    # a steering wheel turned sweeps a disc about its upright axis
    sweep = math.hypot(A.R_R, A.W_R / 2)
    if A.ARCH_R * math.cos(math.radians(15.0)) - sweep < vi.CLEARANCE + 0.003:
        problems.append("the arch is too tight for a wheel turned %g degrees" % A.STEER)
    if A.X_R - sweep - A.SPINE < vi.CLEARANCE + 0.003 or \
            A.AXLE_R + sweep > A.HOOD[0] - vi.CLEARANCE - 0.003:
        problems.append("a turned steering wheel reaches the spine or the hood")
    if A.R_R * 2 > A.CW_RINGS[0][0] - vi.CLEARANCE:
        problems.append("the arch's roof is on the steering wheel")
    if A.FENDER_R - A.FENDER_T - A.R_F < vi.CLEARANCE + 0.003:
        problems.append("a mudguard is on its wheel")
    return problems


def facts():
    """No cargo and no doors: the cab is open."""
    return {"cargo": None, "doors": []}


def build_all():
    return V.build_all(check_layout, build_lod)


if __name__ == "__main__":
    V.main(build_all, facts)
