# SPDX-License-Identifier: GPL-3.0-or-later

"""hakkuukone: an eight-wheeled forest harvester, all four tiers.

    python3 hakkuukone_atlas.py export
    blender --background --python build.py

A harvester of about 20 tonnes on two bogies (CLAUDE.md, Off-road machines).
The body (part 0) is the front half: its frame, the front bogie's housings,
the tall cab with the leaning windscreen and every front and roof lamp. The
rear half (15) turns about the bend and carries the rear bogie, the tanks,
the low hood and the rear lamps. The crane stands on the front frame before
the cab: the pillar (16) on its slewing ring, the main boom (17) folded back
over the cab, the outer boom (18) lying forward over it, and the head (19)
hanging from its tip before the nose, clear of the ground.

Each solid is closed and apart from its neighbours. Wheels, bogies, the
bend, the cab, the lamps and the booms are scripts/metsakone.py's (MK); the
numbers and the pictures are hakkuukone_atlas.py's (A), in the side view (s
forward, h up; the build frame's y is -s). The origin is on the ground at
the centre of the plan box: the head's knives at s +3.74, the bumper at -3.74.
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
import hakkuukone_atlas as A  # noqa: E402

asset_build.check_toolchain()
ASSET = A.ASSET
V = VB.VehicleAsset(ASSET, HERE, [("plain", True)], "plain", "harvester",
                    preview_paint=(0.16, 0.27, 0.10))       # a muted moss green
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
HEAD_SIDE, HEAD_FRONT = K.kv("head_side", S, H), K.kv("head_front", X, H)
TANK = K.kp("tank")

# ================================================================ lamps
# cells from the outside in: |x| from, to, lamp ("ind": 4 on the left, 5 on the right)
CAB0, CAB1 = A.CAB["rings"][:2]
FRONT_POD = dict(x=(0.34, 0.72), s=(CAB0[2] + G, 1.89), h=(1.45, 1.63), band=(1.47, 1.61),
                 cells=((0.71, 0.61, "ind"), (0.60, 0.54, 9), (0.53, 0.44, 7), (0.43, 0.35, 8)))
REAR_POD = dict(x=(0.60, 1.00), s=(A.HOOD[-1][0] - G, -3.69), h=(1.44, 1.64), band=(1.46, 1.62),
                cells=((0.99, 0.89, "ind"), (0.88, 0.74, 3), (0.73, 0.61, 6)))
ROOF_TOP = A.CAB["roof"][1]
WORK = dict(x=(0.36, 0.60), h=(ROOF_TOP + G, 3.17), front=(1.06, 1.12), rear=(0.36, 0.30))
BEACON = dict(x=-0.42, s=0.62, r=0.06, foot=ROOF_TOP + G, h=(3.13, 3.195))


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


def body(level):
    """Part 0: the front frame, the front bogie, the cab and its lamps."""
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
        # edge behind the front bogie, facing outward, and a grab handle on
        # the cab behind the door
        K.ladder(B, xb - 0.06, xb, 0.05, 0.32, 0.66, ha - G, (0.72, 0.94, 1.16), side=True)
        (h0, w0), (h1, w1) = CAB1[:2], A.CAB["rings"][2][:2]
        K.grab(B, 0.80, A.CAB["door"][0] - 0.06, 1.75, 2.55,
               lambda h: w0 + (w1 - w0) * (h - h0) / (h1 - h0))
    K.cab(B, A.CAB, level)
    front_lamps(B, level)
    return B


# ================================================================ the rear half
def hood(B, level, z0=A.HOOD_Z0):
    side, top = K.kv("hood_side", S, H, True), K.kv("hood_top", X, S, True)
    stations = (A.HOOD, A.HOOD[:2] + A.HOOD[3:], (A.HOOD[0], A.HOOD[2], A.HOOD[-1]))[min(level, 2)]
    rings = []
    for s, zt, w in stations:
        zs, wt = zt - A.HOOD_SHOULDER, w - A.HOOD_TOP_IN
        rings.append([pt(-w, s, z0), pt(w, s, z0), pt(w, s, zs), pt(wt, s, zt), pt(-wt, s, zt),
                      pt(-w, s, zs)])
    ks = (K.DARK, side, top, top, top, side)
    TU.loft(rings, lambda a, i: ks[i], K.PAINT, K.kv("hood_rear", X, H, True)).emit(B)


def tanks(B, level):
    sa, sb, xa, xb, ha, hb = A.TANK
    side = K.kv("tank_side", S, H)
    for sgn in (1, -1):
        if level:
            MK.box(B, sgn * xa, sgn * xb, sa, sb, ha, hb, {"all": TANK, "x0": side, "x1": side})
            continue
        ks = (K.DARK, side, TANK, TANK, TANK)
        sect = [(sgn * xa, ha), (sgn * xb, ha), (sgn * xb, hb - 0.16), (sgn * (xb - 0.16), hb),
                (sgn * xa, hb)]
        prism_s(B, sect, sa, sb, lambda a, i: ks[i], TANK, TANK)


def bumper(B):
    w, ha, hb = A.BUMPER
    MK.box(B, -w, w, A.REAR, A.BEAM_R[0] - G, ha, hb,
           {"all": K.DARK, "x0": FRAME_SIDE, "x1": FRAME_SIDE})


def rear_frame(level):
    """Part 15: the rear frame, the bend's plates, the rear bogie, the tanks,
    the hood with its stack, the bumper and the rear lamps."""
    B = K.new()
    s0, s1 = A.BEAM_R
    MK.box(B, -HW, HW, s0, s1, Z0, Z1, {"all": K.DARK, "x0": FRAME_SIDE, "x1": FRAME_SIDE})
    K.hinge_plates(B, A.JOINT, s1, level)
    K.bogie(B, A.BOGIE_R, level)
    da, db, dw, dz = A.DECK_R
    MK.box(B, -dw, dw, da, db, Z1 + G, dz, K.DARK)
    tanks(B, level)
    hood(B, level)
    x, s, r, top = A.STACK
    zs = A.hood_at(s)[0] + 0.006
    MK.tube_z(B, x, s, r, (8, 4)[level], zs, top, K.STEEL, K.HOLE)
    if level == 0:
        xi, si = A.INTAKE
        MK.tube_z(B, xi, si, 0.045, 6, zs, 2.62, K.DARK)
        MK.tube_z(B, xi, si, 0.11, 8, 2.62 + G, 2.76, K.DARK)
    bumper(B)
    rear_lamps(B, level)
    return B


# ================================================================ the crane
D_MAIN = MK.unit(np.subtract(A.M, A.P))
N_MAIN = np.array((-D_MAIN[1], D_MAIN[0]))       # across the main boom, toward the cab
L_MAIN = A.boom_len(A.P, A.M)


def along(u, v=0.0):
    """A point u along the main boom from P and v across it, toward the cab."""
    q = np.asarray(A.P, float) + u * D_MAIN + v * N_MAIN
    return (float(q[0]), float(q[1]))


D_OUT = MK.unit(np.subtract(A.T, A.E))
N_OUT = np.array((D_OUT[1], -D_OUT[0]))          # across the outer boom, toward the main boom


def out(u, v=0.0):
    """A point u along the outer boom from E and v across it, toward the
    main boom under it."""
    q = np.asarray(A.E, float) + u * D_OUT + v * N_OUT
    return (float(q[0]), float(q[1]))


def main_half(u):
    """The main boom's half depth u along it."""
    return A.MAIN_W[0] + (A.MAIN_W[1] - A.MAIN_W[0]) * u / L_MAIN


# the outer boom's ram: its foot on the main boom, its rod's end under the
# outer boom, there u along and v across the outer boom
STICK_A, STICK_B = along(A.STICK[0], -A.STICK_V), along(A.STICK[1], -A.STICK_V)
STICK_UV = (float(np.subtract(STICK_B, A.E) @ D_OUT), float(np.subtract(STICK_B, A.E) @ N_OUT))


def pin_heads(B, c, r, x, level):
    """A pin's two heads outside its lugs at |x|, LOD0 alone."""
    if level == 0:
        for sgn in (1, -1):
            MK.tube_x(B, c, r, 6, sgn * (x + G), sgn * (x + 0.02), K.CHROME)


def crane_pillar(level):
    """Part 16: the slewing ring, the column and its cheeks round the main
    boom's pin, the lugs of the lift ram's foot."""
    B = K.new()
    MK.tube_z(B, 0.0, A.PILLAR_S, 0.36, (10, 6)[level], Z1 + G, A.RING_TOP, K.DARK)
    s, w = A.PILLAR_S, A.PILLAR_W
    col = [(s - w, A.RING_TOP + G), (s + w, A.RING_TOP + G), (s + w - 0.03, 2.20),
           (s - w + 0.03, 2.20)]
    MK.prism_x(B, col, -A.CHEEK_X[1], A.CHEEK_X[1], PILLAR_SIDE, K.BOOM)
    cheek = [(s - w + 0.04, 2.20 + G)] + MK.arc(A.P, A.CHEEK_R, 180.0, 0.0, (6, 3)[level]) \
        + [(s + w - 0.04, 2.20 + G)]
    (fs, fh), _t = A.RAM
    x0 = A.RAM_R + 0.015
    for sgn in (1, -1):
        MK.prism_x(B, cheek, sgn * A.CHEEK_X[0], sgn * A.CHEEK_X[1], PILLAR_SIDE, K.BOOM)
        if level == 0:
            MK.prism_x(B, [(s - w - 0.004, fh - 0.14), (s - w - 0.004, fh + 0.14),
                           (fs - 0.03, fh + 0.10), (fs - 0.08, fh), (fs - 0.03, fh - 0.10)],
                       sgn * x0, sgn * (x0 + 0.035), K.BOOM)
            MK.tube_x(B, A.P, 0.05, 6, sgn * (A.CHEEK_X[1] + G), sgn * (A.CHEEK_X[1] + 0.03),
                      K.CHROME)
    pin_heads(B, (fs, fh), 0.035, x0 + 0.035, level)
    return B


def fork_profile(n):
    """The main boom's fork plate from the side: from the boom's end up
    round the outer boom's pin."""
    return ([along(L_MAIN - 0.55, 0.10), along(L_MAIN - 0.55, -0.15)]
            + MK.arc(A.E, A.FORK_R, 10.0, 210.0, n) + [along(L_MAIN, 0.10)])


def ram_end():
    """The lift ram's head, under the main boom."""
    _foot, t = A.RAM
    return t * L_MAIN, main_half(t * L_MAIN)


def main_boom(level):
    """Part 17: the main boom with the fork of the outer boom's pin, the lift
    ram under it and the outer boom's ram on it, each with the lugs of the
    end it has on this boom."""
    B = K.new()
    K.boom(B, A.P, A.M, *A.MAIN_W, A.MAIN_X, "boom_main", level)
    side = K.boom_k("boom_main", A.P, A.M)
    u, half = ram_end()
    u0 = A.STICK[0]
    h0 = main_half(u0)
    x0 = A.STICK_R + 0.012
    for sgn in (1, -1):
        MK.prism_x(B, fork_profile((6, 3)[level]), sgn * A.FORK_X[0], sgn * A.FORK_X[1], side,
                   K.BOOM)
        if level == 0:
            MK.tube_x(B, A.E, 0.045, 6, sgn * (A.FORK_X[1] + G), sgn * (A.FORK_X[1] + 0.025),
                      K.CHROME)
            K.lug(B, along(u - 0.12, half + 0.004), along(u + 0.12, half + 0.004),
                  along(u, half + 0.11), sgn * 0.05, sgn * 0.085)
            K.lug(B, along(u0 - 0.12, -h0 - 0.004), along(u0 + 0.12, -h0 - 0.004),
                  along(u0, -A.STICK_V - 0.06), sgn * x0, sgn * (x0 + 0.03))
    pin_heads(B, along(u, half + 0.045), 0.03, 0.085, level)
    pin_heads(B, STICK_A, 0.03, x0 + 0.03, level)
    K.ram(B, A.RAM[0], along(u, half + 0.045), 0.0, level, r=A.RAM_R)
    if level:           # LOD1: barrel and rod as one bar
        MK.tube(B, STICK_A, STICK_B, 0.8 * A.STICK_R, 4, 0.0, K.BOOM)
    else:
        K.ram(B, STICK_A, STICK_B, 0.0, level, r=A.STICK_R)
    return B


def outer_boom(level):
    """Part 18: the outer boom, telescopic: the outer section from its pin on
    the fork, the inner section on from it to the head's pin, and under it
    the lugs of its ram's rod end."""
    B = K.new()
    K.boom(B, A.E, out(A.TELE), *A.OUTER_W, A.OUTER_X, "boom_outer", level, ends=(True, False))
    K.boom(B, out(A.TELE + G), A.T, *A.TIP_W, A.TIP_X, "boom_outer", level, ends=(False, True),
           origin=A.E)
    uo, vo = STICK_UV
    half = A.OUTER_W[0] + (A.OUTER_W[1] - A.OUTER_W[0]) * uo / A.TELE
    for sgn in (1, -1) if level == 0 else ():
        K.lug(B, out(uo - 0.13, half + 0.004), out(uo + 0.13, half + 0.004), out(uo, vo + 0.05),
              sgn * 0.045, sgn * 0.075)
    pin_heads(B, STICK_B, 0.03, 0.075, level)
    return B


# ================================================================ the head
C_HEAD = A.T[0]
LINK_H = (2.56, 2.80)                 # the rotator under the link
# the hoses, on the driver's right: from the boom's tip in a loop down to the
# valves under the cover
HOSE = ((3.10, 3.10), (3.46, 3.14), (3.62, 2.98), (3.58, 2.76), (3.46, 2.58), (3.42, 2.41))
KNIFE_ARC = (35.0, -72.0)             # a knife round the stem, degrees from the level


def cover(B, level):
    """The head's cover on the frame's back, painted as the machine is."""
    xa, xb, hw, top = A.COVER
    base = A.HEAD_H[1] + G
    if level:
        return MK.box(B, xa, xb, C_HEAD - hw, C_HEAD + hw, base, top, K.PAINT)
    sect = [(xa, base), (xb, base), (xb, top - 0.05), (xb - 0.06, top), (xa + 0.14, top),
            (xa, top - 0.12)]
    return prism_s(B, sect, C_HEAD - hw, C_HEAD + hw, K.PAINT, K.PAINT, K.PAINT)


def yoke(B, level):
    """The tilt yoke: the bar under the rotator and a leg down either long
    side of the frame, round the tilt pin."""
    hw, sa, sb, ha, hb, hp = A.YOKE
    MK.box(B, -hw, hw, C_HEAD - sb, C_HEAD + sb, ha, hb,
           {"all": K.BOOM, "x0": HEAD_SIDE, "x1": HEAD_SIDE})
    sect = [(-hw, ha - G), (hw, ha - G)] + MK.arc((0.0, hp), hw, 0.0, -180.0, (4, 1)[level])
    for sgn in (1, -1):
        s0, s1 = sorted((C_HEAD + sgn * sa, C_HEAD + sgn * sb))
        prism_s(B, sect, s0, s1, K.BOOM, HEAD_FRONT, HEAD_FRONT)
        if level == 0:
            a, b = sorted((C_HEAD + sgn * (sb + G), C_HEAD + sgn * (sb + 0.025)))
            MK.tube_s(B, 0.0, hp, 0.05, 6, a, b, K.CHROME)


def roller(B, sgn, level):
    """A feed roller beside the stem's opening: a toothed drum on its end
    under the frame, its axis across the stem."""
    xc, sr, rt, rr, h0, h1 = A.ROLLER
    sc = C_HEAD + sgn * sr
    if level:
        ring = [(rt, 30.0 + 60.0 * k) for k in range(6)]
    else:
        ring = [((rt, rr)[k % 2], 180.0 * k / A.TEETH) for k in range(2 * A.TEETH)]
    plan = [MK.polar((xc, sc), r, a) for r, a in ring]
    rings = [[pt(x, s, h) for x, s in plan] for h in (h0, h1)]
    face = K.kv("roller", lambda co: X(co) - xc, lambda co: S(co) - sc)
    TU.loft(rings, K.STEEL, face, K.STEEL, clip=True).emit(B)
    if level == 0:
        MK.tube_z(B, xc, sc, 0.08, 6, h1 + G, A.HEAD_H[0] - G, K.DARK)


def knife(B, xa, xb, sgn, level):
    """A delimbing knife: a curved blade from under the frame down round
    the stem, to a point under it."""
    (c, hc), (ro, ri), (a0, a1) = A.STEM, A.KNIFE_R, KNIFE_ARC
    n = (4, 1)[level]
    ang = [a0 + (a1 - a0) * k / n for k in range(n + 1)]
    prof = [MK.polar((0.0, hc), ro, a) for a in ang] \
        + [MK.polar((0.0, hc), ri, a) for a in ang[-2::-1]]
    if level == 0:
        top = A.HEAD_H[0] - G
        prof = [(prof[0][0], top)] + prof + [(prof[-1][0], top)]
    MK.prism_x(B, [(c + sgn * s, h) for s, h in prof], xa, xb, K.STEEL)


def saw_box(B):
    xa, xb, hw, h0, h1 = A.SAW
    MK.box(B, xa, xb, C_HEAD - hw, C_HEAD + hw, h0, h1,
           {"all": K.STEEL, "x0": HEAD_SIDE, "x1": HEAD_SIDE, "y0": HEAD_FRONT, "y1": HEAD_FRONT})


def head(level):
    """Part 19: the head, hanging at rest from the outer boom's tip: link and
    rotator, the tilt yoke, and in it the frame lying across the machine with
    the stem's opening downward: the painted cover on its back, a feed roller
    either side of the opening, the curved delimbing knives at both ends, the
    saw box with its bar at the butt end, on the driver's left."""
    B = K.new()
    ts = C_HEAD
    x0, x1 = A.TIP_X + 0.005, A.TIP_X + 0.035
    link = [(ts - 0.06, LINK_H[1] + G)] + (MK.arc(A.T, 0.07, 180.0, 0.0, 4) if level == 0 else
                                           [(ts - 0.06, A.T[1] + 0.06), (ts + 0.06, A.T[1] + 0.06)]) \
        + [(ts + 0.06, LINK_H[1] + G)]
    for sgn in (1, -1):
        MK.prism_x(B, link, sgn * x0, sgn * x1, K.BOOM)
    if level == 0:
        MK.prism_x(B, MK.strip(HOSE, [0.035] * len(HOSE), 0), -A.TIP_X - 0.15, -A.TIP_X - 0.05,
                   K.RUBBER)
    pin_heads(B, A.T, 0.04, x1, level)
    MK.tube_z(B, 0.0, ts, 0.11, (8, 4)[level], LINK_H[0], LINK_H[1] - G, K.DARK)
    yoke(B, level)
    (xa, xb), hw, (h0, h1) = A.HEAD_X, A.HEAD_HW, A.HEAD_H
    MK.box(B, xa, xb, ts - hw, ts + hw, h0, h1,
           {"all": K.BOOM, "y0": HEAD_FRONT, "y1": HEAD_FRONT})
    cover(B, level)
    for sgn in (1, -1):
        roller(B, sgn, level)
        for ka, kb in A.KNIFE_X:
            knife(B, ka, kb, sgn, level)
    saw_box(B)
    if level == 0:
        root, tip, (ba, bb) = A.SAW_BAR
        MK.prism_x(B, MK.strip([root, tip], (0.04, 0.03), (0, 2)), ba, bb, K.CHROME)
    return B


def far_head(B):
    """LOD2's head: the frame with its cover, the saw box, the two rollers
    as one block, the link as a bar."""
    ts = C_HEAD
    (xa, xb), hw, (h0, h1) = A.HEAD_X, A.HEAD_HW, A.HEAD_H
    MK.box(B, -0.10, 0.10, ts - 0.06, ts + 0.06, A.COVER[3] + G, 2.94, K.BOOM)
    MK.box(B, xa, xb, ts - hw, ts + hw, h0, h1,
           {"all": K.BOOM, "y0": HEAD_FRONT, "y1": HEAD_FRONT})
    cover(B, 2)
    saw_box(B)
    xc, sr, rt, _rr, r0, r1 = A.ROLLER
    MK.box(B, xc - rt, xc + rt, ts - sr - rt, A.FRONT, r0, r1, K.STEEL)


# ================================================================ tiers
def far_body(level):
    """LOD2 and LOD3: everything is body."""
    B = K.new()
    xw = MK.X_WHEEL + MK.W_WHEEL / 2
    if level == 2:
        # one beam through the bend: two would leave the machine in two halves
        MK.box(B, -HW, HW, A.BEAM_R[0], A.BEAM_F[1], Z0, Z1,
               {"all": K.DARK, "x0": FRAME_SIDE, "x1": FRAME_SIDE})
        K.cab(B, A.CAB, 2, foot=Z1 + G)
        front_lamps(B, 2)
        sa, sb, _xa, xb, _ha, hb = A.TANK
        side = K.kv("tank_side", S, lambda co: max(H(co), 1.38))
        MK.box(B, -xb, xb, sa, sb, Z1 + G, hb, {"all": TANK, "x0": side, "x1": side})
        hood(B, 2, Z1 + G)
        # the stack, on this tier's hood: a line between its first two stations
        x, s, r, top = A.STACK
        (s0, z0, _w0), (s1, z1, _w1) = A.HOOD[0], A.HOOD[2]
        MK.tube_z(B, x, s, r, 4, z0 + (z1 - z0) * (s - s0) / (s1 - s0) + 0.006, top, K.STEEL)
        bumper(B)
        rear_lamps(B, 2)
        s = A.PILLAR_S
        MK.prism_x(B, [(s - 0.18, Z1 + G), (s + 0.18, Z1 + G), (s + 0.14, 2.56), (s - 0.14, 2.56)],
                   -A.CHEEK_X[1], A.CHEEK_X[1], PILLAR_SIDE, K.BOOM)
        K.boom(B, A.P, A.M, *A.MAIN_W, A.MAIN_X, "boom_main", 2)
        K.boom(B, A.E, A.T, A.OUTER_W[0], A.TIP_W[1], A.OUTER_X, "boom_outer", 2)
        far_head(B)
        return B
    # LOD3: the undercarriage with its wheels drawn on it, the hood with the
    # tanks, the cab, the folded crane as one bent bar, the head
    far = K.kv("far_side", S, H)
    MK.prism_x(B, [(A.AXLES[3] - MK.R_WHEEL, 0.0), (A.AXLES[0] + MK.R_WHEEL, 0.0),
                   (A.AXLES[0] + MK.R_WHEEL, Z1), (A.AXLES[3] - MK.R_WHEEL, Z1)], -xw, xw, far,
               K.DARK)
    w = A.HOOD[0][2]
    MK.prism_x(B, [(A.REAR, Z1 + G), (A.TANK[1], Z1 + G), (A.TANK[1], 2.28), (A.HOOD[-1][0], 2.02)],
               -w, w, K.FARPAINT)
    MK.prism_x(B, [(CAB0[3], Z1 + G), (CAB0[2], Z1 + G), (1.04, ROOF_TOP), (CAB0[3] + 0.02, ROOF_TOP)],
               -CAB0[1], CAB0[1], K.FAR_GLASS)
    MK.prism_x(B, [(2.50, Z1 + G), (2.80, Z1 + G), (0.90, 3.74), (0.62, 3.64)], -0.13, 0.13, K.BOOM)
    MK.prism_x(B, [(0.95, A.E[1] + 0.10), (0.95, A.E[1] - 0.14), (A.T[0], A.T[1])], -0.10, 0.10,
               K.BOOM)
    MK.box(B, A.COVER[0], A.SAW[1], C_HEAD - A.ROLLER[1] - A.ROLLER[2], A.FRONT, A.ROLLER[4],
           A.COVER[3], K.BOOM)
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
        add("head", head(level), joint=JOINTS["head"])
        part = 0
        for s in A.AXLES:
            for sgn in (1, -1):
                part += 1
                pieces.append(VB.Piece("wheel", K.wheel(level, sgn), part=part,
                                       centre=(sgn * MK.X_WHEEL, -s, MK.R_WHEEL)))
    if problems:
        raise ValueError("\n".join(problems))
    return pieces


def check_layout():
    problems = A.check_regions()
    length, width, height = vi.CLASSES["harvester"]["box"]
    if abs(A.REAR + A.FRONT) > 1e-9 or not length - 0.10 <= A.FRONT - A.REAR <= length:
        problems.append("the harvester is %.3f m long about s %.3f"
                        % (A.FRONT - A.REAR, (A.FRONT + A.REAR) / 2))
    top = A.E[1] + A.FORK_R
    if 2 * (MK.X_WHEEL + MK.W_WHEEL / 2) > width or top > height:
        problems.append("the tyres or the crane leave the class box")
    if abs(A.JOINT - (A.AXLES[0] + A.AXLES[3]) / 2) > 1e-9:
        problems.append("the bend is not midway between the first and the last axle")
    if abs(C_HEAD + A.ROLLER[1] + A.ROLLER[2] - A.FRONT) > 1e-9:
        problems.append("the feed rollers do not end the plan box")
    low = min(A.STEM[1] + A.KNIFE_R[0] * math.sin(math.radians(KNIFE_ARC[1])),
              A.SAW_BAR[1][1] - 0.03)
    if low < 2 * MK.R_WHEEL + 0.03 or A.ROLLER[4] < A.RING_TOP + 0.03:
        problems.append("the head hangs %.2f m up: it must pass over the tyres and the ring" % low)
    return problems


def facts():
    """No cargo; the left cab door between the shut lines the atlas draws,
    on the cab's side."""
    a, b = A.CAB["door"]
    return {"cargo": None,
            "doors": mf.side_doors("front", -b, -a, x=A.CAB["rings"][1][1], sides=("left",))}


def build_all():
    return V.build_all(check_layout, build_lod)


if __name__ == "__main__":
    V.main(build_all, facts)
