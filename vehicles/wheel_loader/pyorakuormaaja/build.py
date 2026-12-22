# SPDX-License-Identifier: GPL-3.0-or-later

"""pyorakuormaaja: the wheel loader of a peat works, all four tiers.

    python3 kuormaaja_atlas.py export
    blender --background --python build.py

A 20 tonne class articulated loader with a 9.5 m3 light-material bucket
(CLAUDE.md, Off-road machines). The body (part 0) is the rear half: frame,
counterweight, sloping hood, the high glazed cab with every lamp, and the
rear wheels (3, 4). The front frame (10) carries the front wheels (1, 2)
and the tower; the arms (11) turn about the tower's pivot and are drawn with
their whole linkage (lift rams, cross tube, bellcrank, tilt ram, bucket
link); the bucket (12) turns about the pin at the arms' tip.

Nothing telescopes, so every ram's foot lies where turning does not take it
off its mount: the lift rams' feet slide on the tower plates' round tops,
the tilt ram's between two centre lugs about the pivot, and the bucket
link's end between the bucket's centre pair of hinge ears, by the pin. Each solid is
closed and apart from its neighbours by A.G.

The numbers and the pictures are kuormaaja_atlas.py's (A), in the side view
(s forward, h up; the build frame's y is -s). The origin is on the ground at
the centre of the plan box: the bucket's edge at s +4.49, the tail at -4.49.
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
import kuormaaja_atlas as A  # noqa: E402

asset_build.check_toolchain()
ASSET = A.ASSET
V = VB.VehicleAsset(ASSET, HERE, [("plain", True)], "plain", "wheel_loader",
                    preview_paint=(0.50, 0.29, 0.05))       # a muted ochre
G = A.G
JOINTS = {
    "front_frame": mf.joint(10, (0.0, -A.JOINT_S, 0.90), -A.BEND, A.BEND),
    "arms": mf.joint(11, (0.0, -A.PIVOT[0], A.PIVOT[1]), *A.LIFT, axis=(-1, 0, 0)),
    "bucket": mf.joint(12, (0.0, -A.PIN[0], A.PIN[1]), *A.TILT, axis=(-1, 0, 0)),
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


PAINT, DARK, STEEL, RUBBER, CHROME, ROOFK, HOUSING, FARGLASS = (
    kp("paint", True), kp("dark"), kp("steel"), kp("rubber"), kp("chrome"), kp("roof"),
    kp("housing"), kp("far_glass"))
FARPAINT = kp("far_paint", True)
REAR_SIDE, FRONT_SIDE = kv("rear_side", S, H), kv("front_side", S, H)
ARM_SIDE = kv("arm_side", S, H, True)
TOWER_SIDE = kv("front_side", S, H, True)    # the painted plate over the frame's side
BUCKET_SIDE = kv("bucket_side", S, H)
LAMP_PATCH = {3: "lens_red", 4: "lens_amber", 5: "lens_amber", 13: "lens_amber"}


def lens(lamp):
    return kp(LAMP_PATCH.get(lamp, "lens_white"), surface=lamp)


# ================================================================ solids
def pt(x, s, h):
    return (x, -s, h)


def unit(v):
    v = np.asarray(v, float)
    return v / np.linalg.norm(v)


def arc(c, r, a0, a1, n):
    """n + 1 points round c from a0 to a1 degrees."""
    return [A.polar(c, r, a0 + (a1 - a0) * k / n) for k in range(n + 1)]


def strip(pts, ws, n_end=3):
    """The outline of polyline *pts* with half widths *ws*, mitred at its
    bends, its ends round through *n_end* points (0: square)."""
    p = [np.asarray(q, float) for q in pts]
    n = len(p)
    d = [unit(p[i + 1] - p[i]) for i in range(n - 1)]

    def left(v):
        return np.array((-v[1], v[0]))
    offs = []
    for i in range(n):
        if i in (0, n - 1):
            offs.append(left(d[min(i, n - 2)]) * ws[i])
        else:
            m = unit(left(d[i - 1]) + left(d[i]))
            offs.append(m * ws[i] / float(m @ left(d[i])))

    def end(c, v, w):
        a0 = math.atan2(v[1], v[0])
        return [tuple(c + w * np.array((math.cos(a0 - math.pi * k / (n_end + 1)),
                                        math.sin(a0 - math.pi * k / (n_end + 1)))))
                for k in range(1, n_end + 1)]
    up = [tuple(p[i] + offs[i]) for i in range(n)]
    low = [tuple(p[i] - offs[i]) for i in range(n)][::-1]
    return (up + end(p[-1], left(d[-1]), ws[-1]) + low + end(p[0], -left(d[0]), ws[0]))


def prism_x(B, prof, x0, x1, kcap, kedge=None):
    """Side-view outline *prof* [(s, h)] between x0 and x1."""
    rings = [[pt(x, s, h) for s, h in prof] for x in (x0, x1)]
    return TU.loft(rings, kedge or kcap, kcap, kcap, clip=True).emit(B)


def prism_z(B, plan, h0, h1, kside, kcap=None):
    """Plan outline *plan* [(x, s)] between h0 and h1."""
    rings = [[pt(x, s, h) for x, s in plan] for h in (h0, h1)]
    return TU.loft(rings, kside, kcap or kside, kcap or kside, clip=True).emit(B)


def box(B, x0, x1, s0, s1, h0, h1, k):
    """A box; in a dict *k*, "y0" is the front face, "y1" the rear, "x1" the left."""
    return TU.box((min(x0, x1), -max(s0, s1), h0), (max(x0, x1), -min(s0, s1), h1), k).emit(B)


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


# ================================================================ lamps
# cells from the outside in: |x| from, to, lamp ("ind": 4 on the left, 5 on the right)
FRONT_POD = dict(x=(0.72, 1.14), s=(-0.948, -0.86), h=(1.76, 1.98), band=(1.78, 1.96),
                 cells=((1.13, 1.03, "ind"), (1.02, 0.96, 9), (0.95, 0.85, 7), (0.84, 0.74, 8)))
REAR_POD = dict(x=(0.66, 1.00), s=(-4.36, -4.46), h=(1.252, 1.44), band=(1.27, 1.42),
                cells=((0.99, 0.89, "ind"), (0.88, 0.76, 3), (0.75, 0.67, 6)))
WORK = dict(x=(0.36, 0.60), h=(3.235, 3.335), front=(-0.898, -0.84), rear=(-2.422, -2.48))
BEACON = dict(s=-2.10, r=0.06, h=(A.ROOF[1] + G, 3.44))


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


def work_lamp(B, sgn, end, level):
    back, face = WORK[end]
    x0, x1 = sorted((sgn * WORK["x"][0], sgn * WORK["x"][1]))
    z0, z1 = WORK["h"]
    if level == 2:
        e = 0.002
        return tetra(B, [pt(x0 + e, face, z0 + e), pt(x1 - e, face, z0 + e),
                         pt((x0 + x1) / 2, face, z1 - e)],
                     pt((x0 + x1) / 2, (face + back) / 2, (z0 + z1) / 2), lens(16))
    return box(B, x0, x1, back, face, z0, z1,
               {"all": HOUSING, "y0" if end == "front" else "y1": lens(16)})


def beacon(B, level):
    s, r, (z0, z1) = BEACON["s"], BEACON["r"], BEACON["h"]
    if level == 2:
        return tetra(B, [pt(-r * 0.8, s - r * 0.6, z1), pt(r * 0.8, s - r * 0.6, z1),
                         pt(0.0, s + r * 0.8, z1)], pt(0.0, s, z0), lens(13))
    return tube_z(B, 0.0, s, r, 8 if level == 0 else 4, z0, z1, lens(13), lens(13), HOUSING)


def lamps(B, level):
    for sgn in (1, -1):
        pod(B, FRONT_POD, sgn, level)
        pod(B, REAR_POD, sgn, level)
        work_lamp(B, sgn, "front", level)
        work_lamp(B, sgn, "rear", level)
    beacon(B, level)


# ================================================================ the body
def cab_ring(k, simple=False):
    h, w, f, r = A.CAB[k]
    if simple:
        return [pt(w, f, h), pt(-w, f, h), pt(-w, r, h), pt(w, r, h)]
    wp = w - A.FPOST
    return [pt(w, f, h), pt(wp, f, h), pt(-wp, f, h), pt(-w, f, h),
            pt(-w, f - A.POST, h), pt(-w, r + A.POST, h), pt(-w, r, h),
            pt(-wp, r, h), pt(wp, r, h), pt(w, r, h),
            pt(w, r + A.POST, h), pt(w, f - A.POST, h)]


CAB_FRONT, CAB_REAR = kv("cab_front", X, H, True), kv("cab_rear", X, H, True)
CAB_L, CAB_R = kv("cab_side_l", S, H, True), kv("cab_side_r", S, H, True)
# a ring's edges: front (three), right (three), rear (three), left (three)
CAB_WALL = (CAB_FRONT,) * 3 + (CAB_R,) * 3 + (CAB_REAR,) * 3 + (CAB_L,) * 3
CAB_PANE = {1: ("glass_ws", 32), 4: ("glass_side", 33), 7: ("glass_rear", 37),
            10: ("glass_side", 33)}


def cab(B, level):
    """The cab: a base, the glazed band between four corner posts, a header,
    and the roof cap over it. LOD2: one solid, the band all glass."""
    Sd = TU.Solid()
    if level == 2:
        rings = [cab_ring(k, True) for k in range(3)]
        rings[0] = [(x, y, A.HOOD_Z0) for x, y, _z in rings[0]]      # down onto the frame
        (z0, z1), w = A.ROOF, A.CAB[0][1]
        rings.append([pt(w, -0.90, z1), pt(-w, -0.90, z1), pt(-w, -2.42, z1), pt(w, -2.42, z1)])
        def foot(co):                # the cab's foot stretched down to the frame
            return max(co[2], A.CAB[0][0])
        walls = (kv("cab_front", X, foot, True), kv("cab_side_r", S, foot, True),
                 kv("cab_rear", X, foot, True), kv("cab_side_l", S, foot, True))
        panes = (("glass_ws", 32), ("glass_side", 33), ("glass_rear", 37), ("glass_side", 33))
        for a in range(3):
            for i in range(4):
                k = walls[i] if a == 0 else kp(*panes[i][:1], surface=panes[i][1]) if a == 1 \
                    else ROOFK
                Sd.add([rings[a][i], rings[a][(i + 1) % 4], rings[a + 1][(i + 1) % 4],
                        rings[a + 1][i]], k)
        Sd.add(rings[0][::-1], DARK)
        Sd.add(rings[-1], ROOFK)
        return Sd.emit(B)
    rings = [cab_ring(k) for k in range(4)]
    for a in range(3):
        for i in range(12):
            j = (i + 1) % 12
            k = CAB_WALL[i] if a < 2 else ROOFK      # the header is the roof's
            if a == 1 and i in CAB_PANE:
                k = kp(CAB_PANE[i][0], surface=CAB_PANE[i][1])
            Sd.add([rings[a][i], rings[a][j], rings[a + 1][j], rings[a + 1][i]], k)
    TU.cap(Sd, rings[0][::-1], DARK, clip=True)
    TU.cap(Sd, rings[-1], ROOFK, clip=True)
    Sd.emit(B)
    (z0, z1), w = A.ROOF, A.CAB[0][1]
    low = [pt(w, -0.90, z0), pt(-w, -0.90, z0), pt(-w, -2.42, z0), pt(w, -2.42, z0)]
    top = [pt(w - 0.07, -0.97, z1), pt(-w + 0.07, -0.97, z1), pt(-w + 0.07, -2.35, z1),
           pt(w - 0.07, -2.35, z1)]
    TU.loft([low, top], ROOFK).emit(B)


def hood_top_at(s):
    (s0, z0), (s1, z1), (s2, z2) = A.HOOD
    if s >= s1:
        return z0 + (z1 - z0) * (s - s0) / (s1 - s0)
    return z1 + (z2 - z1) * (s - s1) / (s2 - s1)


def hood(B, level):
    side, top = kv("hood_side", S, H, True), kv("hood_top", X, S, True)
    w, wt, z0 = A.HOOD_W, A.HOOD_WT, A.HOOD_Z0
    stations = A.HOOD if level <= 1 else (A.HOOD[0], A.HOOD[-1])
    rings = []
    for s, zt in stations:
        zs = zt - A.HOOD_SHOULDER
        rings.append([pt(-w, s, z0), pt(w, s, z0), pt(w, s, zs), pt(wt, s, zt), pt(-wt, s, zt),
                      pt(-w, s, zs)])
    ks = (DARK, side, top, top, top, side)
    TU.loft(rings, lambda a, i: ks[i], PAINT, kv("hood_rear", X, H, True)).emit(B)


def fender(B, prof, sgn, k=PAINT):
    x0, x1 = A.FENDER_X
    prism_x(B, strip(prof, [0.03] * len(prof), 0), sgn * x0, sgn * x1, k)


REAR_FENDER = ((-1.58, 1.52), (-1.66, 1.69), (-3.44, 1.69), (-3.69, 1.31))
FRONT_FENDER = ((-0.16, 1.69), (1.22, 1.69), (1.40, 1.45))


def axle(B, s, n, k=DARK):
    for sgn in (1, -1):
        tube_x(B, (s, A.R_WHEEL), 0.20, n, sgn * (0.55 + G), sgn * (A.X_WHEEL - A.W_WHEEL / 2 - 0.02),
               k)


def hinge_block(B, n):
    """The body's half of the bend: a block round the axis, between the
    front frame's two plates."""
    r, js = 0.18, A.JOINT_S
    plan = [(r, A.CHASSIS[1] + G)] + [(r * math.cos(math.radians(a)), js + r * math.sin(math.radians(a)))
                                      for a in np.linspace(0, 180, n + 1)] + [(-r, A.CHASSIS[1] + G)]
    prism_z(B, plan, 0.70, 1.10, DARK)


def body(level):
    """Part 0: the rear frame and all that stands on it."""
    B = TU.new()
    n = (8, 4)[level]
    s0, s1, hw, z0, z1 = A.CHASSIS
    box(B, -hw, hw, s0, s1, z0, z1, {"all": DARK, "x0": REAR_SIDE, "x1": REAR_SIDE})
    box(B, -0.30, 0.30, A.AXLE_R - 0.28, A.AXLE_R + 0.28, 0.43, z0 - G, DARK)
    axle(B, A.AXLE_R, n)
    # the counterweight under the hood's tail
    cw = [(1.18, s0 - G), (1.18, -4.30), (1.00, A.REAR), (-1.00, A.REAR), (-1.18, -4.30),
          (-1.18, s0 - G)]
    kc = (REAR_SIDE, REAR_SIDE, DARK, REAR_SIDE, REAR_SIDE, DARK)
    prism_z(B, cw, *A.COUNTER, lambda a, i: kc[i], DARK)
    hinge_block(B, (5, 3)[level])
    # the cab's pedestal, a tank on the right, the steps on the left
    box(B, -0.70, 0.70, -2.33, -1.22, z1 + G, A.CAB[0][0] - G,
        {"all": DARK, "x0": REAR_SIDE, "x1": REAR_SIDE})
    box(B, -1.25, -(hw + 0.02), -1.53, -1.24, 0.62, 1.46, PAINT)
    if level == 0:
        for sa, sb in ((-1.53, -1.505), (-1.265, -1.24)):
            box(B, hw + 0.02, 1.15, sa, sb, 0.50, 1.50, DARK)
        for zt in (0.50, 0.84, 1.18):
            box(B, hw + 0.03, 1.15, -1.503, -1.267, zt, zt + 0.04, RUBBER)
        box(B, hw + 0.03, 1.15, -1.503, -1.267, 1.50, 1.545, RUBBER)
        # a grab rail beside the steps
        for sa in (-1.49, -1.28):
            tube_z(B, 1.125, sa, 0.018, 4, 1.545 + G, 2.36, DARK)
        box(B, 1.107, 1.143, -1.49 - 0.018, -1.28 + 0.018, 2.36 + G, 2.396, DARK)
    else:
        box(B, hw + 0.02, 1.15, -1.53, -1.24, 0.50, 1.545, DARK)
    hood(B, level)
    # the stack on the right, the intake's bowl on the left
    zs = hood_top_at(-2.78) + 0.006
    tube_z(B, -0.34, -2.78, 0.055, (8, 4)[level], zs, 3.12, STEEL, kp("hole"))
    if level == 0:
        tube_z(B, 0.34, -2.78, 0.045, 6, zs, 2.74, DARK)
        tube_z(B, 0.34, -2.78, 0.12, 8, 2.74 + G, 2.90, DARK)
    for sgn in (1, -1):
        fender(B, REAR_FENDER, sgn)
    cab(B, level)
    lamps(B, level)
    return B


def mirror(sgn, level):
    M = TU.new()
    w = A.CAB[2][1]
    if level == 0:
        box(M, sgn * (w + 0.03), sgn * 1.00, -1.09, -1.06, 2.93, 2.96, HOUSING)
    box(M, sgn * 0.98, sgn * 1.20, -1.058, -1.02, 2.62, 3.00, HOUSING)
    return M


# ================================================================ the front frame
def cheek_profile(n):
    return ([(-0.22, A.FRAME[4] + G)] + arc(A.PIVOT, A.CHEEK_R, 190.0, 10.0, n)
            + [(0.90, A.FRAME[4] + G)])


def front_frame(level):
    """Part 10: the front frame, the tower the arms turn on, the axle, the
    bend's two plates and the front mudguards."""
    B = TU.new()
    n = (8, 4)[level]
    s0, s1, hw, z0, z1 = A.FRAME
    prof = [(s0, z0), (s1 - 0.12, z0), (s1, z0 + 0.15), (s1, z1 - 0.25), (s1 - 0.12, z1), (s0, z1)]
    prism_x(B, prof, -hw, hw, FRONT_SIDE, DARK)
    box(B, -0.30, 0.30, A.AXLE_F - 0.26, A.AXLE_F + 0.26, 0.45, z0 - G, DARK)
    for sgn in (1, -1):
        tube_x(B, (A.AXLE_F, A.R_WHEEL), 0.20, n, sgn * (hw + G),
               sgn * (A.X_WHEEL - A.W_WHEEL / 2 - 0.02), DARK)
        prism_x(B, cheek_profile((6, 3)[level]), sgn * A.CHEEK_X[0], sgn * A.CHEEK_X[1],
                TOWER_SIDE, PAINT)        # the tower's plates are painted, its core dark
        # the pivot's tube and a lug for the tilt ram's foot, either side of it
        tube_x(B, A.PIVOT, 0.11, n, sgn * 0.132, sgn * (A.CHEEK_X[0] - G), DARK)
        prism_x(B, arc(A.PIVOT, 0.30, 0.0, 360.0 - 360.0 / n, n - 1), sgn * 0.085, sgn * 0.13,
                DARK)
        fender(B, FRONT_FENDER, sgn)
        if level == 0:
            box(B, sgn * (A.CHEEK_X[1] + G), sgn * (A.FENDER_X[0] - G), -0.10, 0.10, 1.58, 1.655,
                DARK)
    prism_x(B, [(-0.15, z1 + G), (0.75, z1 + G), (0.42, 1.90), (-0.02, 1.90)],
            -(A.CHEEK_X[0] - G), A.CHEEK_X[0] - G, DARK)
    # the bend: a plate over and one under the body's block, round the axis
    r, js, m = 0.28, A.JOINT_S, (5, 3)[level]
    plan = [(r, s0 - G)] + [(r * math.cos(math.radians(a)), js - r * math.sin(math.radians(a)))
                            for a in np.linspace(0, 180, m + 1)] + [(-r, s0 - G)]
    for za, zb in ((1.12, 1.24), (0.56, 0.68)):
        prism_z(B, plan, za, zb, DARK)
    return B


# ================================================================ the arms
ARM_W = (0.17, 0.19, 0.13)


def arm_profile(n_end, lug=True):
    """An arm plate from the side: pivot, knee, pin; the lift ram's eye
    hangs under the knee."""
    out = strip([A.PIVOT, A.KNEE, A.PIN], ARM_W, n_end)
    if not lug:
        return out
    k = 3 + n_end + 1                      # the knee's point on the lower edge
    low = np.array(out[k])
    d1, d2 = unit(np.subtract(A.KNEE, A.PIVOT)), unit(np.subtract(A.PIN, A.KNEE))
    c = np.array(A.RAM_LUG)
    bump = [tuple(low + 0.10 * d2), tuple(c + (0.06, -0.04)), tuple(c + (0.0, -0.07)),
            tuple(c + (-0.06, -0.03)), tuple(low - 0.16 * d1)]
    return out[:k] + bump + out[k + 1:]


def arms(level):
    """Part 11: the two arm plates and the whole linkage, drawn as it stands
    with the bucket low."""
    B = TU.new()
    n = (8, 4)[level]
    edge = PAINT
    for sgn in (1, -1):
        prism_x(B, arm_profile((3, 1)[level]), sgn * A.ARM_X[0], sgn * A.ARM_X[1], ARM_SIDE, edge)
        # the lift ram under the arm: its foot on the tower plate's round top
        xr = sgn * sum(A.ARM_X) / 2.0
        a, b = np.array(A.polar(A.PIVOT, *A.RAM_BASE)), np.array(A.RAM_LUG)
        d = unit(b - a)
        mid, tip = a + 0.58 * (b - a), b - 0.13 * d
        tube(B, a, mid, 0.065, n, xr, DARK)
        tube(B, mid + G * d, tip, 0.038, n, xr, CHROME)
    tube_x(B, A.CROSS, 0.10, n, -(A.ARM_X[0] - G), A.ARM_X[0] - G, PAINT)
    # the bellcrank on its bracket over the cross tube
    if level == 0:
        c = A.CRANK_C
        br = arc(A.CROSS, 0.108, 100.0, 20.0, 2) + [(c[0] + 0.07, c[1]), (c[0] - 0.02, c[1] + 0.08),
                                                    (c[0] - 0.08, c[1])]
        for sgn in (1, -1):
            prism_x(B, br, sgn * 0.055, sgn * 0.095, PAINT)
    prism_x(B, strip([A.CRANK_T, A.CRANK_C, A.CRANK_D], (0.06, 0.08, 0.06), (3, 1)[level]),
            -0.045, 0.045, PAINT)
    # the tilt ram from between the tower's lugs to the bellcrank's head
    a, b = np.array(A.polar(A.PIVOT, *A.TILT_BASE)), np.array(A.CRANK_T)
    d = unit(b - a)
    mid, tip = a + 0.55 * (b - a), b - 0.085 * d
    tube(B, a, mid, 0.07, n, 0.0, DARK)
    tube(B, mid + G * d, tip, 0.036, n, 0.0, CHROME)
    # the bucket link from the bellcrank's foot to between the bucket's ears
    a, b = np.array(A.CRANK_D), np.array(A.polar(A.PIN, *A.LINK_END))
    d = unit(b - a)
    prism_x(B, strip([a + 0.085 * d, b], (0.045, 0.045), (2, 1)[level]), -0.04, 0.04, PAINT)
    return B


# ================================================================ the bucket
EAR_ARC = (110.0, 254.0)     # a hinge ear's round end about the pin, between its tangents


def ear_profile(n):
    """A hinge ear from the side: its foot on the bucket's back, tapering to
    a round end about the pin."""
    back = A.BUCKET[2][0] - G
    return [(back, 0.72)] + arc(A.PIN, A.EAR_R, *EAR_ARC, n) + [(back, 0.21)]


def bucket_shell(pts=A.BUCKET):
    """The skin's section: the outer points, then the inner ones back."""
    p = [np.asarray(q, float) for q in pts]
    n = len(p)
    d = [unit(p[i + 1] - p[i]) for i in range(n - 1)]

    def right(v):
        return np.array((v[1], -v[0]))
    inner = []
    for i in range(n):
        t = 0.014 if i == 0 else A.BUCKET_T
        if i in (0, n - 1):
            inner.append(tuple(p[i] + right(d[min(i, n - 2)]) * t))
        else:
            m = unit(right(d[i - 1]) + right(d[i]))
            inner.append(tuple(p[i] + m * t / float(m @ right(d[i]))))
    return [tuple(q) for q in pts], inner


def bucket(level):
    """Part 12: the light-material bucket: its skin with the spill guard,
    two side plates and the hinge ears on its back."""
    B = TU.new()
    if level == 0:
        pts = A.BUCKET
        lens_ = A.skin_lengths()
    else:
        keep = (0, 1, 3, 6, 7)
        pts = tuple(A.BUCKET[i] for i in keep)
        full = A.skin_lengths()
        lens_ = [full[i] for i in keep]
    outer, inner = bucket_shell(pts)
    n = len(outer)
    ring = outer + inner[::-1]
    vmap = {}
    for i in range(n):
        vmap[(round(outer[i][0], 5), round(outer[i][1], 5))] = lens_[i]
        vmap[(round(inner[i][0], 5), round(inner[i][1], 5))] = lens_[i]

    def skin(reg):
        return TU.K(uv=lambda co: A.at(reg, co[0], vmap[(round(-co[1], 5), round(co[2], 5))]))
    k_out, k_in = skin("bucket_out"), skin("bucket_in")
    xs = A.HW - 0.04 - G

    def kside(a, i):
        return k_out if i < n - 1 else STEEL if i in (n - 1, 2 * n - 1) else k_in
    TU.loft([[pt(x, s, h) for s, h in ring] for x in (-xs, xs)], kside, STEEL, STEEL,
            clip=True).emit(B)
    side = A.BUCKET_SIDE if level == 0 else tuple(A.BUCKET_SIDE[i] for i in (0, 1, 3, 6, 7, 8, 9, 10))
    for sgn in (1, -1):
        prism_x(B, side, sgn * (A.HW - 0.04), sgn * A.HW, BUCKET_SIDE, STEEL)
    # the hinge: a pair of tapered ears round each arm's tip and a pair on
    # the centre line round the link's end; the pins' heads on each pair
    n = (6, 2)[level]
    for sgn in (1, -1):
        for xa, xb in ((0.50, 0.54), (0.70, 0.74), (0.06, 0.12)):
            prism_x(B, ear_profile(n), sgn * xa, sgn * xb, STEEL)
        if level == 0:
            tube_x(B, A.PIN, 0.055, 6, sgn * (0.74 + G), sgn * 0.77, CHROME)
            tube_x(B, A.PIN, 0.055, 6, sgn * (0.50 - G), sgn * 0.47, CHROME)
            tube_x(B, A.PIN, 0.045, 6, sgn * (0.12 + G), sgn * 0.15, CHROME)
    return B


# ================================================================ tiers
def wheel(level, sgn):
    return VB.wheel_solid(A.ATLAS, A.R_WHEEL, A.W_WHEEL, (18, 8, 6)[level], A.REG["tread"],
                          A.REG["wheel"], outward=sgn, rim=A.RIM if level <= 1 else None,
                          dish=0.10)


def far_body(level):
    """LOD2 and LOD3: everything is body."""
    B = TU.new()
    s0, s1, hw, z0, z1 = A.CHASSIS
    f0, f1, fhw, fz0, fz1 = A.FRAME
    tower = [(-0.22, fz1 + G), (0.90, fz1 + G), (0.25, 2.72)]
    b_out = (A.BUCKET[0], A.BUCKET[1], (2.28, 0.45), A.BUCKET[7])
    b_side = b_out + (A.BUCKET_SIDE[9],)
    if level == 2:
        box(B, -hw, hw, s0, s1, z0, z1, {"all": DARK, "x0": REAR_SIDE, "x1": REAR_SIDE})
        box(B, -1.18, 1.18, A.REAR, s0 - G, *A.COUNTER, {"all": DARK, "x0": REAR_SIDE,
                                                         "x1": REAR_SIDE})
        hood(B, level)
        cab(B, level)
        lamps(B, level)
        prism_x(B, [(f0, fz0), (f1, fz0), (f1, fz1), (f0, fz1)], -fhw, fhw, FRONT_SIDE, DARK)
        prism_x(B, tower, -A.CHEEK_X[1], A.CHEEK_X[1], PAINT)
        for sgn in (1, -1):
            prism_x(B, arm_profile(0, False), sgn * A.ARM_X[0], sgn * A.ARM_X[1], ARM_SIDE, PAINT)
            # the mudguards over all four wheels, a flat top on a wedge each
            for (sa, h), (sb, _h) in ((REAR_FENDER[2], REAR_FENDER[1]), FRONT_FENDER[:2]):
                prism_x(B, [(sa, h + 0.02), ((sa + sb) / 2, h - 0.03), (sb, h + 0.02)],
                        sgn * A.FENDER_X[0], sgn * A.FENDER_X[1], PAINT)
        outer, inner = bucket_shell(b_out)
        xs = A.HW - 0.04 - G
        TU.loft([[pt(x, s, h) for s, h in outer + inner[::-1]] for x in (-xs, xs)], STEEL, STEEL,
                STEEL, clip=True).emit(B)
        for sgn in (1, -1):
            prism_x(B, b_side, sgn * (A.HW - 0.04), sgn * A.HW, BUCKET_SIDE, STEEL)
        return B
    # LOD3: the undercarriage with its wheels drawn on it, the hood, the cab,
    # the tower and the arms as a wedge each, the bucket as a prism
    far = kv("far_side", S, H)
    xw = A.X_WHEEL + A.W_WHEEL / 2
    prism_x(B, [(-3.25, 0.0), (1.57, 0.0), (1.57, 1.25), (A.REAR, 1.25), (A.REAR, 0.70)],
            -xw, xw, far, DARK)
    (h0, zt0), (h2, zt2) = A.HOOD[0], A.HOOD[-1]
    prism_x(B, [(h2, 1.25 + G), (h2, zt2), (h0, zt0), (h0, 1.25 + G)], -A.HOOD_W, A.HOOD_W, FARPAINT)
    box(B, -A.CAB[0][1], A.CAB[0][1], A.CAB[0][3], A.CAB[0][2], 1.25 + G, A.ROOF[1], FARGLASS)
    prism_x(B, [(-0.22, 1.25 + G), (0.90, 1.25 + G), (0.20, 2.20)],
            -A.CHEEK_X[1], A.CHEEK_X[1], FARPAINT, DARK)
    prism_x(B, [(1.05, 1.25 + G), (2.00, 1.25 + G), (0.10, 2.52)],
            -A.ARM_X[1], A.ARM_X[1], FARPAINT)
    x, y, _w, _h = A.REG["bucket_in"]           # the peat-brown middle of the skin's picture
    prism_x(B, [A.BUCKET[0], (2.40, 0.02), A.BUCKET[7], A.BUCKET_SIDE[9]], -A.HW, A.HW,
            BUCKET_SIDE, TU.K(rect=(x + 60, y + 100, 90, 80)))
    return B


def build_lod(level):
    problems, pieces = [], []

    def add(role, B, **kw):
        problems.extend(TU.check_solids(B, "LOD%d %s" % (level, role)))
        pieces.append(VB.Piece(role, B, **kw))
    if level >= 2:
        add("body", far_body(level))
        if level == 2:
            for s in (A.AXLE_F, A.AXLE_R):
                for sgn in (1, -1):
                    W = wheel(level, sgn)
                    c = (sgn * A.X_WHEEL, -s, A.R_WHEEL)
                    for v in W.bm.verts:
                        v.co = [a + b for a, b in zip(v.co, c)]
                    pieces.append(VB.Piece("body", W))
    else:
        add("body", body(level))
        for sgn in (1, -1):
            add("mirror", mirror(sgn, level))
        add("front_frame", front_frame(level), joint=JOINTS["front_frame"])
        add("arms", arms(level), joint=JOINTS["arms"])
        add("bucket", bucket(level), joint=JOINTS["bucket"])
        part = 0
        for s in (A.AXLE_F, A.AXLE_R):
            for sgn in (1, -1):
                part += 1
                pieces.append(VB.Piece("wheel", wheel(level, sgn), part=part,
                                       centre=(sgn * A.X_WHEEL, -s, A.R_WHEEL)))
    if problems:
        raise ValueError("\n".join(problems))
    return pieces


def check_layout():
    problems = A.check_regions()
    length, width, height = vi.CLASSES["wheel_loader"]["box"]
    if abs(A.REAR + A.TIP) > 1e-9 or not length - 0.10 <= A.TIP - A.REAR <= length:
        problems.append("the loader is %.3f m long about s %.3f" % (A.TIP - A.REAR,
                                                                    (A.TIP + A.REAR) / 2))
    if 2 * A.HW > width or BEACON["h"][1] > height:
        problems.append("the bucket or the beacon leaves the class box")
    if abs(A.JOINT_S - (A.AXLE_F + A.AXLE_R) / 2) > 1e-9:
        problems.append("the bend is not midway between the axles")
    if A.X_WHEEL - A.W_WHEEL / 2 - A.ARM_X[1] < 0.03:
        problems.append("the arms rub the front tyres")
    if A.RAM_BASE[0] + 0.07 > A.CHEEK_R or A.LINK_END[0] + 0.05 > A.EAR_R:
        problems.append("a ram's foot leaves its mount")
    return problems


def facts():
    """No cargo; the left cab door between the shut lines the atlas draws,
    on the cab's side."""
    return {"cargo": None,
            "doors": mf.side_doors("front", -A.DOOR_S[1], -A.DOOR_S[0], x=A.CAB[1][1],
                                   sides=("left",))}


def build_all():
    return V.build_all(check_layout, build_lod)


if __name__ == "__main__":
    V.main(build_all, facts)
