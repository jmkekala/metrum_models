# SPDX-License-Identifier: GPL-3.0-or-later

"""hakkuukone's shape numbers, atlas layout and texture generator.

    python3 hakkuukone_atlas.py export

The harvester's side view is written in (s, h): s metres forward of the
origin (the build frame's y is -s), h metres up. The numbers the pictures are
drawn from are here beside them; build.py reads both. Wheels, bogies, the
bend, the cab's and the booms' painters are scripts/metsakone.py's (MK).

Writes export/hakkuukone_{albedo_plain,orm,normal,emission}.png and
glass_texels.png beside notes.md. numpy only at import.
"""

import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(HERE))),
                                "scripts"))
import atlas  # noqa: E402
import metsakone as MK  # noqa: E402

ASSET = "hakkuukone"
G = MK.G

# ================================================================ the shape
REAR, FRONT = -3.74, 3.74              # the rear bumper, the head's knives
AXLES, JOINT = MK.axles(2.49)          # 2.49, 1.05, -1.51, -2.95; the bend at -0.23
BOGIE_F, BOGIE_R = (AXLES[0] + AXLES[1]) / 2.0, (AXLES[2] + AXLES[3]) / 2.0
BEAM_F = (0.14, 2.98)                  # the front frame's beam, s from, to
BEAM_R = (-3.60, -0.65)                # the rear frame's
# the cab: (h, half width, front s, rear s) rings from the foot up; the
# windscreen leans back from the belt to the header
CAB = {"rings": ((1.44, 0.74, 1.80, 0.20), (1.66, 0.74, 1.80, 0.20),
                 (2.94, 0.68, 1.16, 0.26), (3.00, 0.68, 1.13, 0.26)),
       "post": 0.10, "fpost": 0.09, "roof": (3.002, 3.07), "roof_s": (1.19, 0.22),
       "door": (0.36, 1.30)}
PEDESTAL = (0.24, 1.76, 0.60)          # under the cab: s from, to, half width
PLATFORM = (0.76, 1.22, 0.04, 1.74, 1.38, 1.43)     # |x| from, to; s from, to; h from, to
# the rear half: tanks, then the hood; (s, top h, half width at the foot)
TANK = (-1.42, -0.98, 0.20, 1.10, 1.40, 2.00)       # s from, to; |x| from, to; h from, to
DECK_R = (-3.58, -1.00, 0.74, 1.398)                # s from, to; half width; top
HOOD = ((-1.44, 2.32, 1.10), (-1.95, 2.42, 1.10), (-2.90, 2.38, 1.10), (-3.40, 2.20, 1.08),
        (-3.60, 1.96, 1.04))
HOOD_Z0, HOOD_SHOULDER, HOOD_TOP_IN = 1.40, 0.30, 0.30
BUMPER = (0.74, 0.95, 1.32)            # half width (between the tyres), h from, to
STACK = (-0.45, -1.90, 0.055, 2.86)    # x, s, radius, top
INTAKE = (0.45, -1.90)
# the crane, on the front frame before the cab, folded: the main boom leans
# back over the cab, the outer boom lies forward over it, the head hangs
# before the nose
PILLAR_S, DECK = 2.55, MK.FRAME_Z[1]
P = (2.55, 2.42)                       # the main boom's pin on the pillar
M = (0.977, 3.393)                     # the main boom's end
E = (0.72, 3.76)                       # the outer boom's pin, on the main boom's fork
T = (3.32, 3.03)                       # the head's pin at the outer boom's tip
MAIN_W, OUTER_W = (0.17, 0.14), (0.12, 0.105)       # half depths, root and end
MAIN_X, OUTER_X = 0.14, 0.11                        # half widths
FORK_X, FORK_R = (0.142, 0.175), 0.14  # the main boom's fork round E
CHEEK_X, CHEEK_R = (0.145, 0.22), 0.19 # the pillar's cheeks round P
PILLAR_W = 0.22                        # the column's half depth at its foot
RING_TOP = 1.42                        # the slewing ring's top
RAM = ((2.24, 1.74), 0.42)             # the lift ram's foot; where along the boom it ends
RAM_R = 0.075
# the outer boom is telescopic: its inner section comes out TELE from the pin
TELE, TIP_W, TIP_X = 1.80, (0.085, 0.075), 0.08
# the outer boom's ram, in the wedge between the folded booms: from lugs on
# the main boom's upper face (u along it) to lugs under the outer boom,
# STICK_V over the main boom's centre line, parallel to it
STICK, STICK_V, STICK_R = (0.32, 1.25), 0.245, 0.055
# the head hangs lying from its tilt yoke, turned across the machine: its
# long axis along x, the saw box toward the driver's left, the stem's opening
# downward, the two feed rollers standing either side of it under the frame
HEAD_X, HEAD_HW, HEAD_H = (-0.72, 0.358), 0.20, (1.86, 2.16)    # the frame
COVER = (-0.76, 0.34, 0.19, 2.38)      # the painted cover: x from, to; half width; top
ROLLER = (-0.10, 0.22, 0.20, 0.17, 1.46, 1.78)      # x; s either side; tip, root radius; h
TEETH = 12
STEM = (T[0], 1.64)                    # the stem's centre in the head's end view
KNIFE_R, KNIFE_X = (0.26, 0.20), ((-0.66, -0.60), (0.26, 0.32))
SAW = (0.36, 0.56, 0.26, 1.50, 2.16)   # the saw box: x from, to; half width; h from, to
SAW_BAR = ((T[0] + 0.18, 1.45), (T[0] - 0.10, 1.435), (0.45, 0.47))  # root, tip (s, h); x
YOKE = (0.10, 0.205, 0.265, 2.44, 2.558, 2.02)      # half width; legs' s; bar's h; pin's h
# joints: degrees from the pose as built (model_facts.joint()). The pillar
# slews either way; the main boom, folded 58 degrees back of upright, swings
# up and forward (positive about +X); the outer boom opens from its fold of
# 20 degrees (positive about -X: its tip rises); the head swings on the pin
# it hangs from, and hangs as built when its angle is the lift less the fold.
# Lift and fold start at the pose as built, the crane's folded end
SLEW, LIFT, FOLD, TILT = (-120.0, 120.0), (0.0, 115.0), (0.0, 140.0), (-140.0, 115.0)


def boom_len(a, b):
    return math.hypot(b[0] - a[0], b[1] - a[1])


def hood_at(s):
    """(top h, half width) of the hood at s."""
    for (s0, z0, w0), (s1, z1, w1) in zip(HOOD, HOOD[1:]):
        if s1 <= s <= s0:
            t = (s - s0) / (s1 - s0)
            return z0 + (z1 - z0) * t, w0 + (w1 - w0) * t
    raise ValueError("s %r is not on the hood" % s)


# ================================================================ regions
PICTURES = dict(MK.cab_pictures(CAB))
PICTURES.update({
    "hood_side": (-3.66, -1.38, 1.36, 2.48, 64), "hood_top": (-1.16, 1.16, -3.66, -1.38, 52),
    "hood_rear": (-1.16, 1.16, 1.36, 2.40, 56), "tank_side": (-1.46, -0.94, 1.36, 2.04, 64),
    "frame_side": (-3.80, 3.04, 0.60, 1.36, 52),
    "pillar_side": (2.20, 2.90, 1.30, 2.66, 64),
    "boom_main": (-0.20, 2.45, -0.34, 0.20, 64), "boom_outer": (-0.15, 2.85, -0.16, 0.16, 64),
    "head_side": (2.88, 3.78, 1.34, 2.60, 80), "head_front": (-0.80, 0.62, 1.34, 2.44, 80),
    "roller": (-0.21, 0.21, -0.21, 0.21, 100),
    "far_side": (-3.76, 3.30, 0.0, 1.40, 28),
})
SHEET = MK.Sheet(PICTURES, scale=1.5, patches=("tank",))
REG, at = SHEET.reg, SHEET.at


def check_regions():
    return SHEET.check()


# ================================================================ painting
def paint_hood(P_):
    """The hood: louvres and a service door a side, joints across the top,
    the stack's and the intake's collars, a grille at the tail; the tanks'
    sides with their straps and caps."""
    P_.fill("hood_side", MK.M_PAINT)
    P_.w("hood_side", lambda s, h: (s > -3.30) & (s < -2.55) & (h > 1.52) & (h < 2.00)
         & (np.mod(h - 1.52, 0.07) < 0.036), mid=MK.M_HOLE, add_h=-0.012, ao=0.5)
    P_.seam("hood_side", lambda s, h: MK.box_line(s, h, -3.36, -2.49, 1.46, 2.06))
    P_.seam("hood_side", lambda s, h: MK.box_line(s, h, -2.40, -1.56, 1.46, 2.10))
    P_.w("hood_side", lambda s, h: (np.abs(s + 2.32) < 0.035) & (np.abs(h - 1.80) < 0.02),
         mid=MK.M_TRIM, add_h=0.006)
    P_.seam("hood_side", lambda s, h: np.abs(h - 1.44) < 0.006)
    P_.fill("hood_top", MK.M_PAINT)
    for sj in (-2.45, -3.38):
        P_.seam("hood_top", lambda x, s, sj=sj: np.abs(s - sj) < 0.006)
    for c in ((STACK[0], STACK[1]), INTAKE):
        P_.w("hood_top", lambda x, s, c=c: MK.disc(x, s, c, 0.12), mid=MK.M_TRIM, add_h=0.004)
    P_.w("hood_top", lambda x, s: (np.abs(x) < 0.55) & (s > -3.30) & (s < -2.60)
         & (np.mod(s + 3.30, 0.07) < 0.035), mid=MK.M_HOLE, add_h=-0.01, ao=0.6)
    P_.fill("hood_rear", MK.M_PAINT)
    P_.w("hood_rear", lambda x, h: (np.abs(x) < 0.52) & (h > 1.50) & (h < 1.90), mid=MK.M_GRILLE,
         add_h=-0.01)
    P_.w("hood_rear", lambda x, h: (np.abs(x) < 0.49) & (h > 1.53) & (h < 1.87)
         & (np.mod(h - 1.53, 0.06) < 0.03), shade=1.7, add_h=0.008)
    P_.seam("hood_rear", lambda x, h: MK.box_line(x, h, -0.54, 0.54, 1.48, 1.92))
    P_.fill("tank_side", MK.M_TANK)
    for sj in (-1.32, -1.08):
        P_.w("tank_side", lambda s, h, sj=sj: np.abs(s - sj) < 0.022, mid=MK.M_TRIM, add_h=0.005)
    P_.w("tank_side", lambda s, h: MK.disc(s, h, (-1.20, 1.86), 0.045), mid=MK.M_PIN, add_h=0.012)
    P_.seam("tank_side", lambda s, h: np.abs(h - 1.46) < 0.005, shade=0.8)


def paint_frames(P_):
    """Both frames from the side: dark machine grey, a flange line, bolts,
    the bumper's bar; the pillar's side with its slewing ring and the pin."""
    reg = "frame_side"
    P_.fill(reg, MK.M_FRAME)
    P_.seam(reg, lambda s, h: np.abs(h - 1.04) < 0.006, shade=0.75)
    P_.w(reg, lambda s, h: (np.abs(h - 1.18) < 0.016) & (np.mod(s, 0.24) < 0.032)
         & (s > BEAM_R[0]) & (s < BEAM_F[1]), mid=MK.M_PIN, add_h=0.006)
    P_.w(reg, lambda s, h: (s < BEAM_R[0]) & (np.abs(h - 1.15) < 0.05), shade=0.8, add_h=-0.006)
    P_.w(reg, lambda s, h: (s > 2.70) & (np.abs(h - 0.95) < 0.07) & (np.abs(s - 2.84) < 0.07),
         mid=MK.M_PIN, add_h=0.01)
    reg = "pillar_side"
    P_.fill(reg, MK.M_BOOM)
    P_.w(reg, lambda s, h: h < 1.45, mid=MK.M_TRIM)
    P_.w(reg, lambda s, h: (h < 1.45) & (np.mod(s, 0.07) < 0.02), mid=MK.M_PIN, add_h=0.006)
    P_.w(reg, lambda s, h: MK.disc(s, h, P, 0.11), mid=MK.M_TRIM, add_h=0.006)
    P_.w(reg, lambda s, h: MK.disc(s, h, P, 0.075), mid=MK.M_PIN, add_h=0.012)
    P_.seam(reg, lambda s, h: np.abs(h - 2.20) < 0.006, shade=0.75)
    P_.w(reg, lambda s, h: (np.abs(s - PILLAR_S) < 0.05) & (h > 1.55) & (h < 2.05),
         mid=MK.M_HOSE, add_h=0.01)


def paint_crane(P_):
    lm, lo = boom_len(P, M), boom_len(E, T)
    d = ((M[0] - P[0]) / lm, (M[1] - P[1]) / lm)
    e = (E[0] - P[0], E[1] - P[1])           # the outer boom's pin in the main boom's picture
    ue, ve = e[0] * d[0] + e[1] * d[1], e[1] * d[0] - e[0] * d[1]
    MK.paint_boom(P_, "boom_main", lm, pins=((0.0, 0.0, 0.075), (ue, ve, 0.06)),
                  welds=(0.45, lm - 0.30))
    MK.paint_boom(P_, "boom_outer", lo, pins=((0.0, 0.0, 0.06), (lo, 0.0, 0.05)),
                  welds=(0.50,), inner=TELE)


def paint_head(P_):
    """The head from its end (the machine's side view: the yoke's bar, the
    frame's end, the saw box's face with its slots) and from its long side
    (the machine's front view: the frame with its valves and hoses, the
    tilt pin, the yoke's leg, the saw box's edge); a feed roller's end."""
    c = T[0]
    x0, x1, hw, s_lo, s_hi = SAW
    P_.fill("head_side", MK.M_BOOM)
    P_.w("head_side", lambda s, h: (np.abs(s - c) < hw + 0.02) & (h > s_lo - 0.02)
         & (h < s_hi + 0.02), mid=MK.M_STEEL)
    for k in range(3):
        P_.w("head_side", lambda s, h, k=k: (np.abs(s - c + 0.05) < 0.13)
             & (np.abs(h - 1.62 - 0.11 * k) < 0.022), mid=MK.M_HOLE, add_h=-0.01, ao=0.6)
    P_.w("head_side", lambda s, h: MK.disc(s, h, (c + 0.18, 1.96), 0.07), mid=MK.M_TRIM,
         add_h=0.006)
    P_.w("head_side", lambda s, h: MK.disc(s, h, (c + 0.18, 1.96), 0.04), mid=MK.M_PIN,
         add_h=0.012)
    P_.w("head_side", lambda s, h: MK.box_line(s, h, c - hw + 0.02, c + hw - 0.02, s_lo + 0.02,
                                               s_hi - 0.02, 0.012)
         & (np.mod(s + h, 0.10) < 0.03), mid=MK.M_PIN, add_h=0.006)
    for sg in (-1, 1):
        P_.w("head_side", lambda s, h, sg=sg: MK.disc(s, h, (c + sg * 0.235, 2.50), 0.04),
             mid=MK.M_PIN, add_h=0.01)
    P_.fill("head_front", MK.M_BOOM)
    P_.w("head_front", lambda x, h: x > x0 - 0.002, mid=MK.M_STEEL)
    P_.w("head_front", lambda x, h: (x > -0.62) & (x < -0.22) & (h > 1.92) & (h < 2.10),
         mid=MK.M_TRIM, add_h=0.012)
    P_.w("head_front", lambda x, h: (x > -0.60) & (x < -0.24) & (h > 1.94) & (h < 2.08)
         & (np.mod(x, 0.09) < 0.035), mid=MK.M_PIN, add_h=0.016)
    for hh in (1.91, 1.95):
        P_.w("head_front", lambda x, h, hh=hh: (x > 0.12) & (x < 0.34) & (np.abs(h - hh) < 0.012),
             mid=MK.M_HOSE, add_h=0.012)
    P_.w("head_front", lambda x, h: MK.disc(x, h, (0.0, YOKE[5]), 0.085), mid=MK.M_TRIM,
         add_h=0.006)
    P_.w("head_front", lambda x, h: MK.disc(x, h, (0.0, YOKE[5]), 0.05), mid=MK.M_PIN,
         add_h=0.012)
    P_.seam("head_front", lambda x, h: (np.abs(h - 2.16) < 0.005) & (x < x0), shade=0.7)
    reg = "roller"
    P_.fill(reg, MK.M_STEEL)
    r_ = lambda x, h: np.hypot(x, h)                           # noqa: E731
    P_.w(reg, lambda x, h: r_(x, h) < 0.07, mid=MK.M_PIN, add_h=0.01)
    P_.w(reg, lambda x, h: (r_(x, h) > 0.115)
         & (np.cos(TEETH * np.arctan2(x, h)) > 0.2), mid=MK.M_BRIGHT, add_h=0.012)
    P_.w(reg, lambda x, h: np.abs(r_(x, h) - 0.09) < 0.008, shade=0.7)


def paint_far(P_):
    """The far tier's undercarriage from the side: eight tyres' worth of
    four, the frames and the bogie housings between them, shadow under."""
    reg = "far_side"
    P_.fill(reg, MK.M_HOLE)
    z0, z1 = MK.FRAME_Z
    P_.w(reg, lambda s, h: (h > z0) & (h < z1) & (s > BEAM_R[0]) & (s < BEAM_F[1]),
         mid=MK.M_FRAME)
    P_.w(reg, lambda s, h: (h > BUMPER[1]) & (s <= BEAM_R[0]), mid=MK.M_FRAME)
    for sa in AXLES:
        d = lambda s, h, sa=sa: np.hypot(s - sa, h - MK.R_WHEEL)   # noqa: E731
        P_.w(reg, lambda s, h, d=d: d(s, h) < MK.R_WHEEL, mid=MK.M_TYRE)
        P_.w(reg, lambda s, h, d=d: d(s, h) < MK.RIM * MK.R_WHEEL, mid=MK.M_RIM)
        P_.w(reg, lambda s, h, d=d: d(s, h) < 0.17, mid=MK.M_HUB)


def paint_all(P_):
    paint_hood(P_)
    MK.paint_cab(P_, CAB)
    paint_frames(P_)
    paint_crane(P_)
    paint_head(P_)
    MK.paint_wheel(P_)
    MK.paint_bogie(P_)
    paint_far(P_)
    MK.paint_patches(P_, {"tank": MK.M_TANK}, far=0.83)
    return P_


def weather(c):
    """A machine in use in the forest: light soil on the tyres, the bogies
    and the frames' feet, a thin film on the paint, the head a little more."""
    paint = (MK.M_PAINT,)
    plan = [(reg, 0.012, 0.025, 0.04, paint)
            for reg in ("hood_side", "cab_side_l", "cab_side_r", "cab_front", "cab_rear",
                        "hood_rear")]
    plan += [(reg, 0.08, 0.10, 0.0, (MK.M_TRIM, MK.M_GRILLE, MK.M_HOLE, MK.M_SEAL))
             for reg in ("hood_side", "cab_side_l", "cab_side_r", "cab_front", "cab_rear",
                         "hood_rear")]
    plan += [("hood_top", 0.02, 0.03, 0.0, paint), ("paint", 0.02, 0.02, 0.0, paint),
             ("far_paint", 0.02, 0.02, 0.0, paint),
             ("tank_side", 0.06, 0.08, 0.10, None), ("frame_side", 0.07, 0.09, 0.22, None),
             ("bogie_side", 0.09, 0.10, 0.20, None), ("pillar_side", 0.04, 0.05, 0.06, None),
             ("boom_main", 0.03, 0.04, 0.0, None), ("boom_outer", 0.03, 0.04, 0.0, None),
             ("head_side", 0.05, 0.06, 0.08, None), ("head_front", 0.05, 0.06, 0.08, None),
             ("roller", 0.04, 0.05, 0.0, None), ("wheel", 0.05, 0.06, 0.0, None),
             ("tread", 0.06, 0.07, 0.0, None), ("far_side", 0.08, 0.05, 0.0, None)]
    patches = [("dark", 0.08), ("steel", 0.05), ("rubber", 0.08), ("roof", 0.06),
               ("housing", 0.06), ("hole", 0.08), ("chrome", 0.02), ("boom", 0.05),
               ("tank", 0.06), ("far_glass", 0.03)]
    return MK.dirt(c, SHEET, plan, patches)


def export(ss=None):
    return MK.export(HERE, ASSET, SHEET, paint_all, weather, ss)


if __name__ == "__main__":
    if sys.argv[1:2] == ["export"]:
        for p in export(int(os.environ.get("ATLAS_SS", atlas.SS))):
            print(p)
    elif sys.argv[1:2] == ["regions"]:
        for name, r in sorted(REG.items(), key=lambda kv: (kv[1][1], kv[1][0])):
            print("%-12s %s" % (name, r))
        print(check_regions() or "regions sound")
    else:
        print(__doc__)
