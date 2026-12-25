# SPDX-License-Identifier: GPL-3.0-or-later

"""ajokone: an eight-wheeled forwarder with its load, all four tiers.

    python3 ajokone_atlas.py export
    blender --background --python build.py

A forwarder of the 14 tonne class on two bogies (CLAUDE.md, Off-road
machines). The body (part 0) is the front half: its frame, the front bogie's
housings, the low sloping engine hood in the nose, the upright cab behind it
and every front and roof lamp. The rear half (15) turns about the bend just
behind the cab and carries the rear bogie, the headboard, four bunks with
their stanchions, the tail with the rear lamps, and the logs (the load, part
9). The crane stands on the rear frame before the headboard: the pillar (16)
on its slewing ring, the main boom (17) lying back over the load space, the
outer boom (18) folded forward over it, and the closed grapple (19) hanging
plumb from its tip behind the cab, over the bend: the one pose stands with
the logs and without them.

Each solid is closed and apart from its neighbours. Wheels, bogies, the
bend, the cab, the lamps and the booms are scripts/metsakone.py's (MK); the
numbers and the pictures are ajokone_atlas.py's (A), in the side view (s
forward, h up; the build frame's y is -s). The origin is on the ground at
the centre of the plan box: the front lamps at s +4.99, the longest log's
end at -4.99.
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
import metsakone as MK  # noqa: E402
import model_facts as mf  # noqa: E402
import timber_unit as TU  # noqa: E402  (its closed solids and their check)
import vehicle_build as VB  # noqa: E402
import vehicle_ids as vi  # noqa: E402
import ajokone_atlas as A  # noqa: E402

asset_build.check_toolchain()
ASSET = A.ASSET
V = VB.VehicleAsset(ASSET, HERE, [("plain", True)], "plain", "forwarder",
                    preview_paint=(0.16, 0.27, 0.10))       # the harvester's moss green
G = A.G
K = MK.Kit(A.SHEET)
S, H, X, pt = MK.S, MK.H, MK.X, MK.pt
HW, (Z0, Z1) = MK.FRAME_HW, MK.FRAME_Z
JOINT_H = 0.98
JOINTS = {
    "rear_frame": mf.joint(15, (0.0, -A.JOINT, JOINT_H), -MK.BEND, MK.BEND),
    "crane_pillar": mf.joint(16, (0.0, -A.PILLAR_S, A.RING_TOP), *A.SLEW),
    "main_boom": mf.joint(17, (0.0, -A.P[0], A.P[1]), *A.LIFT),
    "outer_boom": mf.joint(18, (0.0, -A.E[0], A.E[1]), *A.FOLD, axis=(-1, 0, 0)),
    "head": mf.joint(19, (0.0, -A.T[0], A.T[1]), *A.TILT, axis=(-1, 0, 0)),
}
FRAME_SIDE = K.kv("frame_side", S, H)
PILLAR_SIDE = K.kv("pillar_side", S, H)
GRAPPLE = K.kv("grapple", X, H)

# ================================================================ lamps
# cells from the outside in: |x| from, to, lamp ("ind": 4 on the left, 5 on the right)
CAB0, CAB1 = A.CAB["rings"][:2]
FRONT_POD = dict(x=(0.40, 0.78), s=(A.NOSE[1] + G, A.FRONT), h=(1.14, 1.32), band=(1.16, 1.30),
                 cells=((0.77, 0.67, "ind"), (0.66, 0.60, 9), (0.59, 0.50, 7), (0.49, 0.41, 8)))
REAR_POD = dict(x=(0.60, 1.00), s=(A.TAIL[0] - G, -4.66), h=(1.03, 1.23), band=(1.05, 1.21),
                cells=((0.99, 0.89, "ind"), (0.88, 0.74, 3), (0.73, 0.61, 6)))
ROOF_TOP = A.CAB["roof"][1]
RF, RR = A.CAB["roof_s"]
WORK = dict(x=(0.36, 0.60), h=(ROOF_TOP + G, ROOF_TOP + 0.10), front=(RF - 0.13, RF - 0.07),
            rear=(RR + 0.13, RR + 0.07))
BEACON = dict(x=-0.42, s=2.40, r=0.06, foot=ROOF_TOP + G, h=(ROOF_TOP + 0.06, ROOF_TOP + 0.125))


def front_lamps(B, level):
    for sgn in (1, -1):
        K.pod(B, FRONT_POD, sgn, level)
        K.work_lamp(B, WORK, sgn, "front", level)
        K.work_lamp(B, WORK, sgn, "rear", level)
    K.beacon(B, BEACON, level)


def rear_lamps(B, level):
    for sgn in (1, -1):
        K.pod(B, REAR_POD, sgn, level)


# ================================================================ the body
def prism_s(B, sect, s0, s1, kside, kcap0=None, kcap1=None):
    """Cross-section *sect* [(x, h)] between s0 and s1."""
    rings = [[pt(x, s, h) for x, h in sect] for s in (s0, s1)]
    return TU.loft(rings, kside, kcap0, kcap1, clip=True).emit(B)


def hood(B, level, z0=A.HOOD_Z0):
    """The engine hood before the cab: shoulders along it, the grille in
    its nose."""
    side, top = K.kv("hood_side", S, H, True), K.kv("hood_top", X, S, True)
    stations = (A.HOOD, A.HOOD[:2] + A.HOOD[3:], (A.HOOD[0], A.HOOD[-1]))[min(level, 2)]
    rings = []
    for s, zt, w in stations:
        zs, wt = zt - A.HOOD_SHOULDER, w - A.HOOD_TOP_IN
        rings.append([pt(-w, s, z0), pt(w, s, z0), pt(w, s, zs), pt(wt, s, zt), pt(-wt, s, zt),
                      pt(-w, s, zs)])
    ks = (K.DARK, side, top, top, top, side)
    TU.loft(rings, lambda a, i: ks[i], K.PAINT, K.kv("hood_front", X, H, True)).emit(B)


def nose(B, level, z0=A.HOOD_Z0):
    """The block under the hood's nose with the bar before it."""
    s0, s1, w, foot = A.NOSE
    MK.box(B, -w, w, s0, s1, foot, z0 - G, {"all": K.DARK, "x0": FRAME_SIDE,
                                                  "x1": FRAME_SIDE})
    if level == 0:
        bw, b0, b1 = A.BUMPER
        MK.box(B, -bw, bw, s1 + G, A.FRONT, b0, b1, K.DARK)


def stack(B, level):
    x, s, r, top = A.STACK
    zs = A.hood_at(s)[0] + 0.006
    MK.tube_z(B, x, s, r, (8, 4, 4)[level], zs, top, K.STEEL, K.HOLE)
    if level == 0:
        xi, si = A.INTAKE
        MK.tube_z(B, xi, si, 0.045, 6, zs, zs + 0.30, K.DARK)
        MK.tube_z(B, xi, si, 0.11, 8, zs + 0.30 + G, zs + 0.44, K.DARK)


def body(level):
    """Part 0: the front frame, the front bogie, the hood, the cab and its
    lamps."""
    B = K.new()
    s0, s1 = A.BEAM_F
    MK.prism_x(B, [(s0, Z0), (s1 - 0.14, Z0), (s1, Z0 + 0.17), (s1, Z1), (s0, Z1)], -HW, HW,
               FRAME_SIDE, K.DARK)
    K.hinge_block(B, A.JOINT, s0, level)
    K.bogie(B, A.BOGIE_F, level)
    a, b, w = A.PEDESTAL
    MK.box(B, -w, w, a, b, Z1 + G, CAB0[0] - G, K.DARK)
    xa, xb, sa, sb, ha, hb = A.PLATFORM
    for sgn in (1, -1):
        MK.box(B, sgn * xa, sgn * xb, sa, sb, ha, hb, {"all": K.DARK, "z1": K.RUBBER})
    if level == 0:
        # the way up to the left door: a ladder hanging from the walkway's
        # end behind the front bogie, facing outward, and a grab handle on
        # the cab behind the door
        K.ladder(B, xb - 0.06, xb, sa + 0.02, sa + 0.30, 0.62, ha - G, (0.70, 0.93, 1.16),
                 side=True)
        (h0, w0), (h1, w1) = CAB1[:2], A.CAB["rings"][2][:2]
        K.grab(B, 0.91, A.CAB["door"][0] - 0.07, 1.86, 2.62,
               lambda h: w0 + (w1 - w0) * (h - h0) / (h1 - h0))
    K.cab(B, A.CAB, level)
    z0 = A.HOOD_Z0 if level == 0 else Z1 + G        # LOD1's hood stands on the frame
    if level == 0:
        a, b, w = A.HOOD_BED
        MK.box(B, -w, w, a, b, Z1 + G, z0 - G, K.DARK)
    hood(B, level, z0)
    nose(B, level, z0)
    stack(B, level)
    front_lamps(B, level)
    return B


# ================================================================ the rear half
def headboard(B, level):
    s0, s1, hw, h0, h1 = A.HEADBOARD
    k = K.kv("headboard", X, H)
    if level:                   # down to the frame, without its saddle
        h0 = Z1 + G
    else:
        MK.box(B, -HW, HW, s0, s1, Z1 + G, h0 - G, K.DARK)
    MK.box(B, -hw, hw, s0, s1, h0, h1, {"all": K.DARK, "y0": k, "y1": k})


def bunks(B, level):
    """The bunks across the frame, over the tyres, a stanchion at each end."""
    xi, xo, hl, top = A.STANCHION
    z0, z1 = A.BUNK_H
    for s in A.BUNKS:
        a, b = s - A.BUNK_S, s + A.BUNK_S
        if level == 2:              # a beam and two posts, each of three sides
            MK.prism_x(B, [(a, z0), (b, z0), (s, z1)], -xo, xo, K.DARK)
            for sgn in (1, -1):
                MK.prism_z(B, [(sgn * xi, s - hl), (sgn * xi, s + hl), (sgn * xo, s)], z1 + G,
                           top, K.DARK)
            continue
        MK.box(B, -xo, xo, a, b, z0, z1, {"all": K.DARK, "z1": K.STEEL})
        if level == 0:
            MK.box(B, -HW, HW, a, b, Z1 + G, z0 - G, K.DARK)
        for sgn in (1, -1):
            MK.box(B, sgn * xi, sgn * xo, s - hl, s + hl, z1 + G, top, K.DARK)


def tail(B, level):
    """The tail bolster; the rear lamps stand on it between two rails that
    reach past their faces. The upper rail stays down to LOD2, so that every
    tier ends where LOD0 does when the load is hidden."""
    face, w, h0, h1 = A.TAIL
    MK.box(B, -w, w, face, A.BEAM_R[0] - G, h0, h1,
           {"all": K.DARK, "x0": FRAME_SIDE, "x1": FRAME_SIDE})
    for ha, hb in ((h1 - 0.05, h1), (h0, h0 + 0.05))[:2 if level == 0 else 1 if level < 3 else 0]:
        MK.box(B, -w, w, A.GUARD, face - G, ha, hb, K.STEEL)


def rear_frame(level):
    """Part 15: the rear frame, the bend's plates, the rear bogie, the
    headboard, the bunks, the tail and the rear lamps."""
    B = K.new()
    s0, s1 = A.BEAM_R
    MK.box(B, -HW, HW, s0, s1, Z0, Z1, {"all": K.DARK, "x0": FRAME_SIDE, "x1": FRAME_SIDE})
    K.hinge_plates(B, A.JOINT, s1, level)
    K.bogie(B, A.BOGIE_R, level)
    headboard(B, level)
    bunks(B, level)
    tail(B, level)
    rear_lamps(B, level)
    return B


# ================================================================ the load
LOGS, TOP, SIDE = A.logs()
END_K, TOP_K = K.kv("load_end", X, H), K.kv("load_top", S, X)
SIDE_K = {1: K.kv("load_side_a", S, H), -1: K.kv("load_side_b", S, H)}
LOG_L = 5.0
SHIFT = A.LOAD_S[1] - A.LOAD_S[0] - LOG_L          # the logs' ends lie within this
CORE = A.LOAD_S[0] + SHIFT + A.CORE_IN        # LOD0's solid ends here, inside the rear face
# points round each outer log, as fractions of its radius: LOD0, LOD1
TOP_AT = ((-0.93, -0.66, -0.34, 0.0, 0.34, 0.66, 0.93), (-0.85, 0.0, 0.85))
SIDE_AT = ((-0.82, -0.36, 0.36, 0.82), (-0.7, 0.7))


def log_span(k):
    """Log k's (rear, front) ends: 5 m, shifted along the load; the longest
    reach is the envelope's, one log at each of its ends."""
    d = SHIFT * (1.0 if k == TOP[len(TOP) // 2] else 0.0 if k == TOP[0]
                 else TU.unit(A.SEED, 31, k))
    return A.LOAD_S[1] - d - LOG_L, A.LOAD_S[1] - d


def reach(at, sgn=0):
    """How far the logs reach: their top over x = *at*, or with *sgn* their
    side (sgn x) at the height *at*; and the log that is outermost there."""
    a, b = (LOGS[:, 1], sgn * LOGS[:, 0]) if sgn else (LOGS[:, 0], LOGS[:, 1])
    d = LOGS[:, 2] ** 2 - (at - a) ** 2
    e = np.where(d > 0, b + np.sqrt(np.maximum(d, 0.0)), -np.inf)
    k = int(np.argmax(e))
    return float(e[k]), k


def outer(fractions, sgn=0):
    """The points of the logs' outline over the top (or with *sgn* up a
    side): round each log that is outermost there, at *fractions* of its
    radius from its middle. [(where, reach, log)], ascending."""
    a = LOGS[:, 1] if sgn else LOGS[:, 0]
    out = []
    for at, own in sorted((a[k] + f * LOGS[k, 2], k) for k in range(len(LOGS))
                          for f in fractions):
        e, k = reach(at, sgn)
        if k == own and (not out or at - out[-1][0] > 0.02):
            out.append((at, e, k))
    return out


def outline(level):
    """The load's section from the bottom left round by the right, with each
    edge's picture, and the logs on it: the logs' own outline, so the top and
    the sides have the relief of round logs and nothing lies behind another
    face. On LOD2 six corners."""
    if level == 2:
        hw, edge = A.LOAD_HW, float(A.heap(A.LOAD_HW)) - 0.12
        sky = [(x, float(A.heap(x)) - 0.03) for x in (0.45, -0.55)]
        pts = [(-hw, A.LOAD_Z0), (hw, A.LOAD_Z0), (hw, edge)] + sky + [(-hw, edge)]
        return pts, [TOP_K, SIDE_K[1], TOP_K, TOP_K, TOP_K, SIDE_K[-1]], set()
    x, z, r = LOGS.T
    corner, sides, seen = {}, {}, set()
    for sgn in (1, -1):
        c = corner[sgn] = int(np.argmax(sgn * x + z + r * math.sqrt(2.0)))
        up = [(e, h, k) for h, e, k in outer(SIDE_AT[level], sgn)
              if A.LOAD_Z0 + 0.03 < h < z[c] - 0.02]
        up.append((reach(z[c], sgn)[0], z[c], c))
        sides[sgn] = [(sgn * e, h) for e, h, _k in up]
        seen.update(k for _e, _h, k in up)
    cr, cl = corner[1], corner[-1]
    over = [(at, e) for at, e, _k in outer(TOP_AT[level]) if x[cl] + 0.02 < at < x[cr] - 0.02]
    seen.update(k for at, _e, k in outer(TOP_AT[level]) if x[cl] <= at <= x[cr])
    q = math.sqrt(0.5)
    foot = A.LOAD_HW - 0.05
    pts = [(-foot, A.LOAD_Z0), (foot, A.LOAD_Z0)] + sides[1]
    ks = [TOP_K] + [SIDE_K[1]] * (len(sides[1]) + 1)
    pts += [(x[cr] + q * r[cr], z[cr] + q * r[cr]), (x[cr], reach(x[cr])[0])] + over[::-1]
    pts += [(x[cl], reach(x[cl])[0]), (x[cl] - q * r[cl], z[cl] + q * r[cl])]
    ks += [TOP_K] * (len(over) + 3)
    pts += sides[-1][::-1]
    ks += [SIDE_K[-1]] * (len(sides[-1]) + 1)
    return [(float(a), float(b)) for a, b in pts], ks, seen


def log_end(B, k, s0, s1, n, grow):
    """An end of log k from s0 to s1, standing out of the load's face, as an
    n-sided prism: set round its disc from outside, so the end picture's
    disc fits its cap (*grow*), or inside it, as the outer logs are, which
    nothing may pass; bark from its own strip."""
    x, z, r = LOGS[k]
    g = r / math.cos(math.pi / n) if grow else r
    ring = [(x + g * math.sin(a), z - g * math.cos(a))
            for a in (2.0 * math.pi * (i + 0.5) / n for i in range(n))]
    strip = (A.BARKS - 1) if A.kind_of(k) == "pine" else k % (A.BARKS - 1)
    bx, by, bw, bh = A.REG["bark%d" % strip]
    u0 = bx + A.PAD
    u1 = u0 + (bw - 2 * A.PAD) * min(1.0, (s1 - s0) / A.BARK_L)
    Sd = TU.Solid()
    for i in range(n):
        j = (i + 1) % n
        v0, v1 = by + 1 + (bh - 2) * i / n, by + 1 + (bh - 2) * (i + 1) / n
        Sd.add([pt(ring[i][0], s0, ring[i][1]), pt(ring[j][0], s0, ring[j][1]),
                pt(ring[j][0], s1, ring[j][1]), pt(ring[i][0], s1, ring[i][1])], K.DARK,
               uvs=[(u0, v0), (u0, v1), (u1, v1), (u1, v0)], smooth=True)
    Sd.add([pt(p[0], s0, p[1]) for p in ring][::-1], END_K)
    Sd.add([pt(p[0], s1, p[1]) for p in ring], END_K)
    return Sd.emit(B)


def load(level):
    """Part 9: the logs, pushed up to the headboard. One solid through the
    section along the logs' own outline, the sawn ends' picture on its
    faces; out of its rear face stand the ends of the outer logs and of some
    inner ones, each as far as its log reaches (LOD0; from LOD1 the solid
    runs the load's whole length). A plain box on LOD3."""
    B = K.new()
    if level == 3:
        MK.box(B, -A.LOAD_HW, A.LOAD_HW, A.LOAD_S[0], A.LOAD_S[1], A.LOAD_Z0, A.LOAD_TOP - 0.08,
               {"all": TOP_K, "x0": SIDE_K[-1], "x1": SIDE_K[1], "y0": END_K, "y1": END_K})
        return B
    pts, ks, seen = outline(level)
    sa, sb = (A.LOAD_S[0] if level else CORE), A.LOAD_S[1]
    rings = [[pt(x, s, h) for x, h in pts] for s in (sa, sb)]
    TU.loft(rings, lambda _a, i: ks[i], END_K, END_K, clip=True).emit(B)
    if level:
        return B
    inner = sorted((k for k in range(len(LOGS)) if k not in seen),
                   key=lambda k: TU.unit(A.SEED, 53, k))
    for k, grow in [(k, True) for k in inner[:12]] + [(k, False) for k in sorted(seen)]:
        log_end(B, k, log_span(k)[0], sa - G, 8 if k in TOP else 6, grow)
    return B


# ================================================================ the crane
D_MAIN = MK.unit(np.subtract(A.M, A.P))
N_MAIN = np.array((D_MAIN[1], -D_MAIN[0]))       # across the main boom, upward
L_MAIN = A.boom_len(A.P, A.M)
D_OUT = MK.unit(np.subtract(A.T, A.E))
N_OUT = np.array((-D_OUT[1], D_OUT[0]))          # across the outer boom, upward


def along(u, v=0.0):
    """A point u along the main boom from P and v over it."""
    q = np.asarray(A.P, float) + u * D_MAIN + v * N_MAIN
    return (float(q[0]), float(q[1]))


def out(u, v=0.0):
    """A point u along the outer boom from E and v over it."""
    q = np.asarray(A.E, float) + u * D_OUT + v * N_OUT
    return (float(q[0]), float(q[1]))


def main_half(u):
    """The main boom's half depth u along it."""
    return A.MAIN_W[0] + (A.MAIN_W[1] - A.MAIN_W[0]) * u / L_MAIN


def col_rear(h):
    """The pillar's column's rear face at h."""
    return A.PILLAR_S - A.PILLAR_W + 0.05 * (h - A.RING_TOP) / (A.COL_TOP - A.RING_TOP)


# the outer boom's ram, between the folded booms: from lugs on the main
# boom's upper face to lugs under the outer boom
STICK_A, STICK_B = (along(u, main_half(u) + A.STICK_UP) for u in A.STICK)
STICK_UV = (float(np.subtract(STICK_B, A.E) @ D_OUT), float(np.subtract(STICK_B, A.E) @ N_OUT))
RAM_U = A.RAM[1]
RAM_END = along(RAM_U, -main_half(RAM_U) - 0.045)       # the lift ram's head, under the boom


def pin_heads(B, c, r, x, level):
    """A pin's two heads outside its lugs at |x|, LOD0 alone."""
    if level == 0:
        for sgn in (1, -1):
            MK.tube_x(B, c, r, 6, sgn * (x + G), sgn * (x + 0.02), K.CHROME)


def crane_pillar(level):
    """Part 16: the slewing ring, the tall column and its cheeks round the
    main boom's pin, the lugs of the lift ram's foot on its rear face and the
    lift ram itself. The ram is rigid, and on the boom it would swing its
    foot through the headboard as the boom lifts; on the pillar it stays
    before the headboard at every slew."""
    B = K.new()
    MK.tube_z(B, 0.0, A.PILLAR_S, A.RING_R, (10, 6)[level], Z1 + G, A.RING_TOP, K.DARK)
    s, w = A.PILLAR_S, A.PILLAR_W
    col = [(s - w, A.RING_TOP + G), (s + w, A.RING_TOP + G), (s + w - 0.05, A.COL_TOP),
           (s - w + 0.05, A.COL_TOP)]
    MK.prism_x(B, col, -A.CHEEK_X[1], A.CHEEK_X[1], PILLAR_SIDE, K.BOOM)
    cheek = [(s - w + 0.06, A.COL_TOP + G)] + MK.arc(A.P, A.CHEEK_R, 180.0, 0.0, (6, 1)[level]) \
        + [(s + w - 0.06, A.COL_TOP + G)]
    fs, fh = A.RAM[0]
    x0 = A.RAM_R + 0.015
    for sgn in (1, -1):
        MK.prism_x(B, cheek, sgn * A.CHEEK_X[0], sgn * A.CHEEK_X[1], PILLAR_SIDE, K.BOOM)
        if level == 0:
            MK.prism_x(B, [(col_rear(fh - 0.14) - 0.004, fh - 0.14),
                           (col_rear(fh + 0.14) - 0.004, fh + 0.14),
                           (fs - 0.03, fh + 0.10), (fs - 0.08, fh), (fs - 0.03, fh - 0.10)],
                       sgn * x0, sgn * (x0 + 0.035), K.BOOM)
            MK.tube_x(B, A.P, 0.05, 6, sgn * (A.CHEEK_X[1] + G), sgn * (A.CHEEK_X[1] + 0.03),
                      K.CHROME)
    pin_heads(B, (fs, fh), 0.035, x0 + 0.035, level)
    K.ram(B, A.RAM[0], RAM_END, 0.0, level, r=A.RAM_R)
    return B


def fork_profile(n):
    """The main boom's fork plate from the side: from the boom's end up
    round the outer boom's pin."""
    return ([along(L_MAIN - 0.50, -0.10), along(L_MAIN + 0.04, -0.10)]
            + MK.arc(A.E, A.FORK_R, 250.0, 20.0, n) + [along(L_MAIN - 0.50, 0.10)])


def main_boom(level):
    """Part 17: the main boom with the fork of the outer boom's pin, the lugs
    of the lift ram's head under its root, and the outer boom's ram on it
    with the lugs of its foot."""
    B = K.new()
    K.boom(B, A.P, A.M, *A.MAIN_W, A.MAIN_X, "boom_main", level)
    side = K.boom_k("boom_main", A.P, A.M)
    half = main_half(RAM_U)
    u0 = A.STICK[0]
    h0 = main_half(u0)
    x0 = A.STICK_R + 0.012
    for sgn in (1, -1):
        MK.prism_x(B, fork_profile((6, 1)[level]), sgn * A.FORK_X[0], sgn * A.FORK_X[1], side,
                   K.BOOM)
        if level == 0:
            MK.tube_x(B, A.E, 0.045, 6, sgn * (A.FORK_X[1] + G), sgn * (A.FORK_X[1] + 0.025),
                      K.CHROME)
            K.lug(B, along(RAM_U - 0.12, -half - 0.004), along(RAM_U + 0.12, -half - 0.004),
                  along(RAM_U, -half - 0.11), sgn * 0.05, sgn * 0.085)
            K.lug(B, along(u0 - 0.12, h0 + 0.004), along(u0 + 0.12, h0 + 0.004),
                  along(u0, h0 + A.STICK_UP + 0.045), sgn * x0, sgn * (x0 + 0.03))
    pin_heads(B, RAM_END, 0.03, 0.085, level)
    pin_heads(B, STICK_A, 0.03, x0 + 0.03, level)
    if level == 0:      # the outer boom's ram, between the booms: LOD0 alone
        K.ram(B, STICK_A, STICK_B, 0.0, level, r=A.STICK_R)
    return B


def outer_boom(level):
    """Part 18: the outer boom, telescopic: the outer section from its pin on
    the fork, the inner section on from it to the grapple's pin, and under it
    the lugs of its ram's rod end."""
    B = K.new()
    if level:           # LOD1: one boom, without the telescope's step
        K.boom(B, A.E, A.T, A.OUTER_W[0], A.TIP_W[1], A.OUTER_X, "boom_outer", level)
        return B
    K.boom(B, A.E, out(A.TELE), *A.OUTER_W, A.OUTER_X, "boom_outer", level, ends=(True, False))
    K.boom(B, out(A.TELE + G), A.T, *A.TIP_W, A.TIP_X, "boom_outer", level, ends=(False, True),
           origin=A.E)
    uo, vo = STICK_UV
    half = A.OUTER_W[0] + (A.OUTER_W[1] - A.OUTER_W[0]) * uo / A.TELE
    for sgn in (1, -1) if level == 0 else ():
        K.lug(B, out(uo - 0.13, -half - 0.004), out(uo + 0.13, -half - 0.004),
              out(uo, vo - 0.045), sgn * 0.05, sgn * 0.08)
    pin_heads(B, STICK_B, 0.03, 0.08, level)
    return B


def claw(B, sgn, sa, sb, level):
    """One claw of the grapple from the frame's side round to its tip past
    the middle: a curved bar, seen from the machine's front."""
    pts = [(sgn * x, h) for x, h in A.CLAW]
    ws = list(A.CLAW_W)
    if level:
        pts, ws = pts[::2], ws[::2]
    ts = A.T[0]
    prism_s(B, MK.strip(pts, ws, 0), ts + sa, ts + sb, K.STEEL, GRAPPLE, GRAPPLE)


def grapple(level):
    """Part 19: the grapple, closed, hanging plumb from the outer boom's
    tip: link and rotator, the frame across the machine, and the claws
    closed under it, one from the left between two from the right."""
    B = K.new()
    ts = A.T[0]
    x0, x1 = A.TIP_X + 0.005, A.TIP_X + 0.035
    link = [(ts - 0.06, A.LINK_H[1] + G)] + (MK.arc(A.T, 0.07, 180.0, 0.0, 4) if level == 0 else
                                             [(ts - 0.06, A.T[1] + 0.06), (ts + 0.06, A.T[1] + 0.06)]) \
        + [(ts + 0.06, A.LINK_H[1] + G)]
    for sgn in (1, -1):
        MK.prism_x(B, link, sgn * x0, sgn * x1, K.BOOM)
    pin_heads(B, A.T, 0.04, x1, level)
    MK.tube_z(B, 0.0, ts, 0.11, (8, 4)[level], A.LINK_H[0], A.LINK_H[1] - G, K.DARK)
    hw, hs, f0, f1 = A.FRAME
    MK.box(B, -hw, hw, ts - hs, ts + hs, f0, f1, {"all": K.BOOM, "y0": GRAPPLE, "y1": GRAPPLE})
    claw(B, 1, *A.CLAW_S[0], level)
    for sa, sb in A.CLAW_S[1] if level == 0 else A.CLAW_S[1][:1]:
        # LOD1: the two right claws as one, as wide as both
        claw(B, -1, sa, sb if level == 0 else A.CLAW_S[1][1][1], level)
    return B


# ================================================================ tiers
def far_body(level):
    """LOD2 and LOD3: everything but the load is body."""
    B = K.new()
    xw = MK.X_WHEEL + MK.W_WHEEL / 2
    hb0, hb1, hbw, hbz0, hbz1 = A.HEADBOARD
    if level == 2:
        # one beam through the bend: two would leave the machine in two halves
        MK.box(B, -HW, HW, A.BEAM_R[0], A.BEAM_F[1], Z0, Z1,
               {"all": K.DARK, "x0": FRAME_SIDE, "x1": FRAME_SIDE})
        K.cab(B, A.CAB, 2, foot=Z1 + G)
        front_lamps(B, 2)
        hood(B, 2, Z1 + G)
        nose(B, 2, Z1 + G)
        k = K.kv("headboard", X, H)
        MK.box(B, -hbw, hbw, hb0, hb1, Z1 + G, hbz1, {"all": K.DARK, "y0": k, "y1": k})
        bunks(B, 2)
        rear_lamps(B, 2)
        # the rail over the rear lamps, back to the frame's end: the tier
        # ends where LOD0 does when the load is hidden
        MK.box(B, -A.TAIL[1], A.TAIL[1], A.GUARD, A.BEAM_R[0] - G, A.TAIL[3] - 0.05, A.TAIL[3],
               K.STEEL)
        s = A.PILLAR_S
        MK.prism_x(B, [(s - 0.20, Z1 + G), (s + 0.20, Z1 + G), (s + 0.15, A.P[1] + 0.10),
                       (s - 0.15, A.P[1] + 0.10)], -A.CHEEK_X[1], A.CHEEK_X[1], PILLAR_SIDE,
                   K.BOOM)
        K.boom(B, along(0.24), A.M, *A.MAIN_W, A.MAIN_X, "boom_main", 2, origin=A.P)
        K.boom(B, A.E, A.T, A.OUTER_W[0], A.TIP_W[1], A.OUTER_X, "boom_outer", 2)
        hw, hs, _f0, f1 = A.FRAME
        ts = A.T[0]
        MK.box(B, -hw, hw, ts - hs, ts + hs, A.CLAW[-1][1], f1,
               {"all": K.STEEL, "y0": GRAPPLE, "y1": GRAPPLE})
        return B
    # LOD3: the undercarriage with its wheels drawn on it, the hood, the cab,
    # the headboard, the pillar and the folded booms as one bar
    far = K.kv("far_side", S, H)
    MK.prism_x(B, [(A.AXLES[3] - MK.R_WHEEL, 0.0), (A.FRONT, 0.0), (A.FRONT, Z1),
                   (A.AXLES[3] - MK.R_WHEEL, Z1)], -xw, xw, far, K.DARK)
    w = A.HOOD[0][2]
    MK.prism_x(B, [(A.HOOD[0][0], Z1 + G), (A.NOSE[1], Z1 + G), (A.NOSE[1], A.HOOD[-1][1]),
                   (A.HOOD[0][0], A.HOOD[0][1])], -w, w, K.FARPAINT)
    MK.prism_x(B, [(CAB0[3], Z1 + G), (CAB0[2], Z1 + G), (A.CAB["rings"][2][2], ROOF_TOP),
                   (A.CAB["rings"][2][3], ROOF_TOP)], -CAB1[1], CAB1[1], K.FAR_GLASS)
    MK.box(B, -hbw, hbw, hb0, hb1, Z1 + G, hbz1, K.DARK)
    s = A.PILLAR_S
    MK.prism_z(B, [(-0.16, s + 0.18), (0.16, s + 0.18), (0.0, s - 0.18)], Z1 + G, A.P[1] - 0.16,
               K.BOOM)
    MK.prism_x(B, [(A.E[0], A.P[1] - 0.14), (A.T[0] + 0.07, A.P[1] - 0.14),
                   (A.T[0] + 0.07, A.T[1] + 0.07), (A.E[0], A.E[1] + 0.10)], -0.12, 0.12, K.BOOM)
    return B


def build_lod(level):
    problems, pieces = [], []

    def add(role, B, **kw):
        problems.extend(TU.check_solids(B, "LOD%d %s" % (level, role)))
        pieces.append(VB.Piece(role, B, **kw))
    if level >= 2:
        add("body", far_body(level))
        if level == 2:
            for s in A.AXLES:
                for sgn in (1, -1):
                    pieces.append(VB.Piece("body", K.far_wheel(s, sgn)))
    else:
        add("body", body(level))
        add("rear_frame", rear_frame(level), joint=JOINTS["rear_frame"])
        add("crane_pillar", crane_pillar(level), joint=JOINTS["crane_pillar"])
        add("main_boom", main_boom(level), joint=JOINTS["main_boom"])
        add("outer_boom", outer_boom(level), joint=JOINTS["outer_boom"])
        add("head", grapple(level), joint=JOINTS["head"])
        part = 0
        for s in A.AXLES:
            for sgn in (1, -1):
                part += 1
                pieces.append(VB.Piece("wheel", K.wheel(level, sgn), part=part,
                                       centre=(sgn * MK.X_WHEEL, -s, MK.R_WHEEL)))
    add("load", load(level))
    if problems:
        raise ValueError("\n".join(problems))
    return pieces


def check_layout():
    problems = A.check_regions()
    length, width, height = vi.CLASSES["forwarder"]["box"]
    if abs(A.REAR + A.FRONT) > 1e-9 or not length - 0.10 <= A.FRONT - A.REAR <= length:
        problems.append("the forwarder is %.3f m long about s %.3f"
                        % (A.FRONT - A.REAR, (A.FRONT + A.REAR) / 2))
    top = max(A.E[1] + A.FORK_R, A.T[1] + 0.07)
    if 2 * (MK.X_WHEEL + MK.W_WHEEL / 2) > width or not height - 0.10 <= top <= height:
        problems.append("the tyres or the crane (top %.3f) leave the class box" % top)
    if not A.AXLES[1] - MK.R_WHEEL > A.JOINT > A.AXLES[2] + MK.R_WHEEL:
        problems.append("the bend is not between the bogies")
    span = sorted(log_span(k) for k in range(len(LOGS)))
    if abs(span[0][0] - A.LOAD_S[0]) > 1e-9 or abs(span[-1][1] - A.LOAD_S[1]) > 1e-9 \
            or A.LOAD_S[1] > A.HEADBOARD[0] - 0.01:
        problems.append("the logs do not fill their envelope behind the headboard")
    high = float((LOGS[:, 1] + LOGS[:, 2]).max())
    low = min(along(u, -main_half(u))[1] for u in (0.0, L_MAIN))
    if high > low - 0.02 or high > A.STANCHION[3] + 0.10:
        problems.append("the logs' top %.3f is not under the main boom's foot %.3f" % (high, low))
    if low < A.CARGO[1][2] + 0.02 or low < A.HEADBOARD[4] + 0.02:
        problems.append("the main boom lies in the load space or on the headboard")
    hw, hs = A.CLAW[1][0] + A.CLAW_W[1], A.FRAME[1]
    swing = math.hypot(hw, hs + abs(A.T[0] - A.JOINT))
    if A.JOINT + swing > min(r[3] for r in A.CAB["rings"][1:]) - 0.03:
        problems.append("the grapple swings into the cab's rear wall when the machine bends")
    if A.T[0] - hs < A.PILLAR_S + A.PILLAR_W + 0.03 or A.CLAW[-1][1] < A.RING_TOP + 0.3:
        problems.append("the grapple hangs on the pillar")
    return problems


def facts():
    """The cargo is the space between the stanchions, over the bunks and
    behind the headboard, with no door; the left cab door between the shut
    lines the atlas draws, on the cab's side."""
    a, b = A.CAB["door"]
    return {"cargo": mf.cargo_box(A.CARGO[0], A.CARGO[1], door=None),
            "doors": mf.side_doors("front", -b, -a, x=A.CAB["rings"][1][1], sides=("left",))}


def build_all():
    return V.build_all(check_layout, build_lod)


if __name__ == "__main__":
    V.main(build_all, facts)
