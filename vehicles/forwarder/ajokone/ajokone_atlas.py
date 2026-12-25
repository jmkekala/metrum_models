# SPDX-License-Identifier: GPL-3.0-or-later

"""ajokone's shape numbers, atlas layout and texture generator.

    python3 ajokone_atlas.py export

The forwarder's side view is written in (s, h): s metres forward of the
origin (the build frame's y is -s), h metres up. The numbers the pictures are
drawn from are here beside them; build.py reads both. Wheels, bogies, the
bend, the cab's and the booms' painters are scripts/metsakone.py's (MK); the
logs are scripts/roundwood.py's, in the colours of the roadside stacks
(scripts/tienvarsipino.py), settled between the stanchions by
timber_unit.pack_section().

Writes export/ajokone_{albedo_plain,orm,normal,emission}.png and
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
import roundwood as RW  # noqa: E402
import tienvarsipino as TP  # noqa: E402  (the roadside stacks' colours and radii)
import timber_unit as TU  # noqa: E402  (pack_section(), unit())

ASSET = "ajokone"
G = MK.G
PAD = MK.PAD

# ================================================================ the shape
REAR, FRONT = -4.99, 4.99              # the longest log's end, the front lamps' faces
# the bend stands just behind the cab, the rear bogie under the logs
AXLES, JOINT = MK.axles(3.97, joint=1.20, rear=-1.63)       # 3.97, 2.53, -1.63, -3.07
BOGIE_F, BOGIE_R = (AXLES[0] + AXLES[1]) / 2.0, (AXLES[2] + AXLES[3]) / 2.0
BEAM_F = (1.57, 4.66)                  # the front frame's beam, s from, to
BEAM_R = (-4.50, 0.78)                 # the rear frame's
# the cab: (h, half width, front s, rear s) rings from the foot up: upright,
# wide and short, flared at the belt, glazed alike fore and aft
CAB = {"rings": ((1.46, 0.80, 3.14, 1.74), (1.76, 0.84, 3.18, 1.70),
                 (3.00, 0.78, 2.94, 1.80), (3.06, 0.76, 2.90, 1.84)),
       "post": 0.09, "fpost": 0.08, "roof": (3.062, 3.13), "roof_s": (2.98, 1.76),
       "door": (1.88, 2.80)}
PEDESTAL = (1.78, 3.12, 0.74)          # under the cab: s from, to, half width
PLATFORM = (0.76, 1.28, 1.50, 3.12, 1.38, 1.43)     # |x| from, to; s from, to; h from, to
# the engine hood before the cab, low and sloping to the nose: (s, top h,
# half width) from the cab forward
HOOD = ((3.22, 2.06, 0.86), (4.20, 1.94, 0.86), (4.78, 1.82, 0.85), (4.90, 1.74, 0.84))
HOOD_Z0, HOOD_SHOULDER, HOOD_TOP_IN = 1.40, 0.22, 0.20
HOOD_BED = (3.24, 4.658, 0.74)         # between the frame and the hood: s from, to; half width
NOSE = (4.67, 4.90, 0.84, 0.74)        # the block under the hood's nose: s from, to; half width; foot
BUMPER = (0.86, 0.76, 1.02)            # the bar before it: half width; h from, to
STACK = (-0.50, 3.60, 0.055, 2.72)     # x, s, radius, top
INTAKE = (0.50, 3.60)
# the rear half: the headboard, four bunks with their stanchions, the tail
HEADBOARD = (0.09, 0.15, 1.32, 1.38, 3.25)          # s from, to; half width; h from, to
BUNKS = (-0.45, -1.80, -3.15, -4.38)
BUNK_S, BUNK_H = 0.08, (1.38, 1.50)                 # a bunk's half length; h from, to
STANCHION = (1.30, 1.40, 0.055, 3.25)               # |x| from, to; half length; top
TAIL = (-4.60, 1.05, 0.95, 1.30)       # the tail bolster: its rear face; half width; h from, to
GUARD = -4.70                          # the rails over and under the rear lamps reach here
# the load: 5 m logs between the stanchions, from the headboard back past
# the frame's end
LOAD_HW, LOAD_Z0 = 1.29, BUNK_H[1] + G
LOAD_S = (REAR, 0.07)                  # its envelope: the longest log's ends
LOAD_TOP = 3.235
SEED = 23
CORE_IN, SIDE_IN = 0.15, 0.12          # the core stands back from the ends, and at LOD0 the sides
CARGO = ((-STANCHION[0], -HEADBOARD[0], BUNK_H[1]),
         (STANCHION[0], -(BUNKS[-1] - BUNK_S), STANCHION[3]))  # build frame: lo, hi


def heap(x):
    """The load's top over x: slightly rounded, uneven."""
    q = np.asarray(x, float) / LOAD_HW
    return LOAD_TOP - 0.19 * q * q + 0.02 * np.sin(4.3 * q + 0.7)


_LOGS = {}


def logs():
    """(logs (x, z, r) sorted upward, the indices of those with nothing on
    them from left to right, those against the stanchions)."""
    if not _LOGS:
        found = TU.pack_section(SEED, TP.RADII, 0.82, (LOAD_HW, LOAD_Z0, heap))
        top = []
        for k, (x, z, r) in enumerate(found):
            dx = np.abs(found[:, 0] - x)
            if not ((found[:, 1] > z + 1e-6) & (dx < 0.6 * (found[:, 2] + r))).any():
                top.append(k)
        top.sort(key=lambda k: found[k, 0])
        side = [k for k, (x, _z, r) in enumerate(found)
                if k not in top and abs(x) + r >= LOAD_HW - 0.03]
        _LOGS["all"] = (found, top, side)
    return _LOGS["all"]


def kind_of(k):
    return "pine" if TU.unit(SEED, 77, k) < 0.35 else "spruce"


# the crane, on the rear frame between the bend and the headboard, folded:
# the main boom lies back over the load space, the outer boom forward over
# it, and the closed grapple hangs from its tip behind the cab, over the bend
PILLAR_S, RING_TOP, RING_R = 0.70, 1.60, 0.30
PILLAR_W, COL_TOP = 0.20, 3.16         # the column's half depth at its foot; its top
P = (0.70, 3.44)                       # the main boom's pin on the pillar
M = (-2.30, 3.46)                      # the main boom's end
E = (-2.42, 3.76)                      # the outer boom's pin, on the main boom's fork
T = (JOINT, 3.84)                      # the grapple's pin at the outer boom's tip
MAIN_W, OUTER_W = (0.15, 0.12), (0.105, 0.09)       # half depths, root and end
MAIN_X, OUTER_X = 0.13, 0.10                        # half widths
FORK_X, FORK_R = (0.132, 0.165), 0.14  # the main boom's fork round E
CHEEK_X, CHEEK_R = (0.135, 0.20), 0.18 # the pillar's cheeks round P
RAM = ((0.47, 2.84), 0.45)             # the lift ram's foot; where along the boom it ends
RAM_R = 0.07
TELE, TIP_W, TIP_X = 2.00, (0.075, 0.07), 0.075     # the telescope's inner section
STICK, STICK_UP, STICK_R = (0.90, 2.00), 0.055, 0.04    # the outer boom's ram, on the main boom
# the grapple: link and rotator under the pin, the frame across the machine,
# one claw from the left between two from the right, closed
LINK_H = (3.50, 3.70)
FRAME = (0.27, 0.17, 3.34, 3.498)      # half width; half length; h from, to
CLAW = ((0.22, 3.335), (0.37, 3.10), (0.36, 2.86), (0.20, 2.68), (-0.06, 2.635))
CLAW_W = (0.045, 0.04, 0.035, 0.03, 0.02)
CLAW_S = ((-0.06, 0.06), ((-0.17, -0.075), (0.075, 0.17)))  # the left claw's s; the right's two
# joints: degrees from the pose as built (model_facts.joint()). The pillar
# slews either way until the folded grapple would come round to the
# headboard; the main boom lifts from where it lies (positive about +X: its
# end rises); the outer boom opens from its fold over the top (positive about
# -X: its tip rises and swings back, to in line with the main boom at 180,
# the most a joint may state); the grapple swings on its pin and hangs plumb
# when its angle is the lift less the fold. Lift and fold start at the pose
# as built
SLEW, LIFT, FOLD, TILT = (-100.0, 100.0), (0.0, 75.0), (0.0, 180.0), (-180.0, 75.0)


def boom_len(a, b):
    return math.hypot(b[0] - a[0], b[1] - a[1])


def hood_at(s):
    """(top h, half width) of the hood at s."""
    for (s0, z0, w0), (s1, z1, w1) in zip(HOOD, HOOD[1:]):
        if s0 <= s <= s1:
            t = (s - s0) / (s1 - s0)
            return z0 + (z1 - z0) * t, w0 + (w1 - w0) * t
    raise ValueError("s %r is not on the hood" % s)


# ================================================================ regions
BARKS = 4                              # the open logs' bark strips; the last is pine
LS = (LOAD_S[0] - 0.03, LOAD_S[1] + 0.03)
PICTURES = dict(MK.cab_pictures(CAB))
PICTURES.update({
    "hood_side": (3.16, 4.96, 1.36, 2.12, 64), "hood_top": (-0.92, 0.92, 3.16, 4.96, 52),
    "hood_front": (-0.90, 0.90, 1.36, 1.80, 60),
    "frame_side": (-4.76, 5.02, 0.60, 1.42, 40),
    "headboard": (-1.36, 1.36, 1.34, 3.29, 44),
    "pillar_side": (0.34, 1.06, 1.30, 3.66, 56),
    "boom_main": (-0.20, 3.20, -0.50, 0.20, 60), "boom_outer": (-0.15, 3.80, -0.15, 0.15, 60),
    "grapple": (-0.44, 0.44, 2.58, 3.52, 80),
    "load_end": (-LOAD_HW - 0.02, LOAD_HW + 0.02, 1.48, 3.28, 56),
    # the logs from the driver's left (a) and right (b), and from above
    "load_side_a": (LS[0], LS[1], 1.48, 3.28, 32), "load_side_b": (LS[0], LS[1], 1.48, 3.28, 32),
    "load_top": (LS[0], LS[1], -1.31, 1.31, 30),
    "far_side": (-5.00, 5.00, 0.0, 1.40, 28),
})
BARK_L = 0.50                          # a bark strip's length: the ends that stand out are short
PICTURES.update({"bark%d" % i: (0.0, BARK_L, 0.0, 0.40, 56) for i in range(BARKS)})
SHEET = MK.Sheet(PICTURES, scale=1.75)
REG, at = SHEET.reg, SHEET.at
WOOD = RW.Wood(40)                     # ids 40..46, clear of the machine's
WOOD_BASE = dict(WOOD.colours())
WOOD_BASE.update({WOOD.id[k]: v for k, v in TP.GRADE.items()})


def check_regions():
    return SHEET.check()


# ================================================================ painting
def paint_hood(P_):
    """The hood: louvres and a service door a side, joints across the top,
    the stack's and the intake's collars, the grille in the nose."""
    P_.fill("hood_side", MK.M_PAINT)
    P_.w("hood_side", lambda s, h: (s > 4.05) & (s < 4.70) & (h > 1.50) & (h < 1.74)
         & (np.mod(h - 1.50, 0.06) < 0.03), mid=MK.M_HOLE, add_h=-0.012, ao=0.5)
    P_.seam("hood_side", lambda s, h: MK.box_line(s, h, 3.98, 4.76, 1.46, 1.78))
    P_.seam("hood_side", lambda s, h: MK.box_line(s, h, 3.30, 3.90, 1.46, 1.84))
    P_.w("hood_side", lambda s, h: (np.abs(s - 3.82) < 0.035) & (np.abs(h - 1.66) < 0.02),
         mid=MK.M_TRIM, add_h=0.006)
    P_.seam("hood_side", lambda s, h: np.abs(h - 1.44) < 0.006)
    P_.fill("hood_top", MK.M_PAINT)
    for sj in (3.94, 4.74):
        P_.seam("hood_top", lambda x, s, sj=sj: np.abs(s - sj) < 0.006)
    for c in ((STACK[0], STACK[1]), INTAKE):
        P_.w("hood_top", lambda x, s, c=c: MK.disc(x, s, c, 0.12), mid=MK.M_TRIM, add_h=0.004)
    P_.w("hood_top", lambda x, s: (np.abs(x) < 0.50) & (s > 4.04) & (s < 4.66)
         & (np.mod(s - 4.04, 0.07) < 0.035), mid=MK.M_HOLE, add_h=-0.01, ao=0.6)
    P_.fill("hood_front", MK.M_PAINT)
    P_.w("hood_front", lambda x, h: (np.abs(x) < 0.66) & (h > 1.45) & (h < 1.70), mid=MK.M_GRILLE,
         add_h=-0.01)
    P_.w("hood_front", lambda x, h: (np.abs(x) < 0.63) & (h > 1.47) & (h < 1.68)
         & (np.mod(h - 1.47, 0.05) < 0.025), shade=1.7, add_h=0.008)
    P_.seam("hood_front", lambda x, h: MK.box_line(x, h, -0.68, 0.68, 1.43, 1.72))


def paint_frames(P_):
    """Both frames from the side: dark machine grey, a flange line, bolts,
    the tail; the pillar's side with its slewing ring and the pin; the
    headboard's grille of flat bars in its frame."""
    reg = "frame_side"
    P_.fill(reg, MK.M_FRAME)
    P_.seam(reg, lambda s, h: np.abs(h - 1.04) < 0.006, shade=0.75)
    P_.w(reg, lambda s, h: (np.abs(h - 1.18) < 0.016) & (np.mod(s, 0.24) < 0.032)
         & (s > BEAM_R[0]) & (s < BEAM_F[1]), mid=MK.M_PIN, add_h=0.006)
    P_.w(reg, lambda s, h: (s < BEAM_R[0]) & (np.abs(h - 1.125) < 0.09), shade=0.8, add_h=-0.006)
    P_.w(reg, lambda s, h: (s > 4.30) & (np.abs(h - 0.95) < 0.07) & (np.abs(s - 4.48) < 0.07),
         mid=MK.M_PIN, add_h=0.01)
    reg = "pillar_side"
    P_.fill(reg, MK.M_BOOM)
    P_.w(reg, lambda s, h: h < RING_TOP + 0.03, mid=MK.M_TRIM)
    P_.w(reg, lambda s, h: (h < RING_TOP + 0.03) & (h > RING_TOP - 0.10)
         & (np.mod(s, 0.07) < 0.02), mid=MK.M_PIN, add_h=0.006)
    P_.w(reg, lambda s, h: MK.disc(s, h, P, 0.11), mid=MK.M_TRIM, add_h=0.006)
    P_.w(reg, lambda s, h: MK.disc(s, h, P, 0.075), mid=MK.M_PIN, add_h=0.012)
    P_.seam(reg, lambda s, h: np.abs(h - COL_TOP) < 0.006, shade=0.75)
    P_.w(reg, lambda s, h: (np.abs(s - PILLAR_S - 0.06) < 0.04) & (h > 1.80) & (h < 3.00),
         mid=MK.M_HOSE, add_h=0.01)
    reg = "headboard"
    _s0, _s1, hw, h0, h1 = HEADBOARD
    P_.fill(reg, MK.M_FRAME)
    P_.w(reg, lambda x, h: (np.abs(x) < hw - 0.09) & (h > h0 + 0.09) & (h < h1 - 0.09)
         & (np.mod(x + 0.08, 0.16) > 0.045) & (np.mod(h - h0, 0.16) > 0.045)
         & (np.abs(np.abs(x) - 0.44) > 0.035), mid=MK.M_HOLE, add_h=-0.02, ao=0.55)
    P_.w(reg, lambda x, h: MK.box_line(x, h, -hw + 0.045, hw - 0.045, h0 + 0.045, h1 - 0.045,
                                       0.09), shade=1.12, add_h=0.01)


def paint_crane(P_):
    lm, lo = boom_len(P, M), boom_len(E, T)
    d = ((M[0] - P[0]) / lm, (M[1] - P[1]) / lm)
    e = (E[0] - P[0], E[1] - P[1])           # the outer boom's pin in the main boom's picture
    ue, ve = e[0] * d[0] + e[1] * d[1], e[1] * d[0] - e[0] * d[1]
    MK.paint_boom(P_, "boom_main", lm, pins=((0.0, 0.0, 0.075), (ue, ve, 0.06)),
                  welds=(0.45, lm - 0.50), hose=False)
    MK.paint_boom(P_, "boom_outer", lo, pins=((0.0, 0.0, 0.06), (lo, 0.0, 0.05)),
                  welds=(0.50,), inner=TELE)


def paint_grapple(P_):
    """The grapple from the machine's front: the frame with its ram and the
    claws' pins, the claws' worn steel with bright edges."""
    reg = "grapple"
    hw, _hs, f0, f1 = FRAME
    P_.fill(reg, MK.M_STEEL)
    P_.w(reg, lambda x, h: h > f0 - 0.004, mid=MK.M_BOOM)
    P_.w(reg, lambda x, h: (np.abs(x) < 0.17) & (np.abs(h - (f0 + f1) / 2) < 0.035),
         mid=MK.M_CHROME, add_h=0.01)
    P_.w(reg, lambda x, h: (np.abs(x) < 0.06) & (np.abs(h - (f0 + f1) / 2) < 0.05),
         mid=MK.M_TRIM, add_h=0.014)
    for sg in (-1, 1):
        c = (sg * CLAW[0][0], CLAW[0][1])
        P_.w(reg, lambda x, h, c=c: MK.disc(x, h, c, 0.05), mid=MK.M_TRIM, add_h=0.006)
        P_.w(reg, lambda x, h, c=c: MK.disc(x, h, c, 0.03), mid=MK.M_PIN, add_h=0.012)
    P_.w(reg, lambda x, h: (h < f0 - 0.06) & (np.mod(x * 0.7 + h, 0.21) < 0.02), shade=0.82)
    P_.w(reg, lambda x, h: (h < 2.78), mid=MK.M_BRIGHT, shade=0.8)


def paint_load(P_):
    """The logs: the sawn ends of the section (one picture for both ends,
    which see the same logs), the bark of the outermost logs from either
    side and of the topmost from above, and bark strips for the ends that
    stand out of the faces."""
    c, wood = P_.c, WOOD
    found, top, _side = logs()
    x, y, w, h = P_.reg["load_end"]
    ppm = SHEET.ppm("load_end")
    u0, _u1, v0, _v1, _p = PICTURES["load_end"]
    c.paint(x, x + w, y, y + h, wood.id["gap"], 1.0, 0.45, height=-0.04)
    for k, (lx, lz, r) in enumerate(found):
        sunk = 0.0 if k in top else 0.9 * TU.unit(SEED, 5, k) ** 1.5
        wood.end(c, x + PAD + (lx - u0) * ppm, y + PAD + (lz - v0) * ppm, r * 0.985, ppm,
                 SEED * 4099 + k, (x, x + w, y, y + h), sunk=sunk)
    for reg, view in (("load_side_a", 1.0), ("load_side_b", -1.0), ("load_top", 0.0)):
        x, y, w, h = P_.reg[reg]
        ppm = SHEET.ppm(reg)
        _u0, _u1, v0, _v1, _p = PICTURES[reg]
        c.paint(x, x + w, y, y + h, wood.id["gap"], 0.8, 0.5, height=-0.05)
        order = np.argsort(view * found[:, 0] if view else found[:, 1], kind="stable")
        for k in order:
            lx, lz, r = found[k]
            if view:
                lo, deep = lz - r, LOAD_HW - (view * lx + r)
            else:
                lo, deep = lx - r, float(heap(lx)) - (lz + r)
            rect = (x, y + PAD + (lo - v0) * ppm, w, 2.0 * r * ppm)
            if rect[1] < y or rect[1] + rect[3] > y + h:
                continue
            tone = 0.95 * (0.22 + 0.78 * math.exp(-max(deep, 0.0) / 0.09))
            wood.bark(c, rect, kind_of(int(k)), SEED * 131 + int(k), along="x", ppm=ppm,
                      rounded=float(r), tone=tone, bare=0.05 + 0.22 * TU.unit(SEED, 61, int(k)))
    for i in range(BARKS):
        wood.bark(c, P_.reg["bark%d" % i], "pine" if i == BARKS - 1 else "spruce", 700 + i,
                  along="x", ppm=SHEET.ppm("bark0"), bare=0.08 + 0.20 * TU.unit(SEED, 50, i))


def paint_far(P_):
    """The far tier's undercarriage from the side: eight tyres' worth of
    four, the frames and the bogie housings between them, shadow under."""
    reg = "far_side"
    P_.fill(reg, MK.M_HOLE)
    z0, z1 = MK.FRAME_Z
    P_.w(reg, lambda s, h: (h > z0) & (h < z1) & (s > BEAM_R[0]) & (s < BEAM_F[1]),
         mid=MK.M_FRAME)
    P_.w(reg, lambda s, h: (h > NOSE[3]) & (s >= NOSE[0]), mid=MK.M_FRAME)
    for sa in AXLES:
        d = lambda s, h, sa=sa: np.hypot(s - sa, h - MK.R_WHEEL)   # noqa: E731
        P_.w(reg, lambda s, h, d=d: d(s, h) < MK.R_WHEEL, mid=MK.M_TYRE)
        P_.w(reg, lambda s, h, d=d: d(s, h) < MK.RIM * MK.R_WHEEL, mid=MK.M_RIM)
        P_.w(reg, lambda s, h, d=d: d(s, h) < 0.17, mid=MK.M_HUB)


FAR_PAINT = 0.78                       # the far tiers' paint against LOD0's panels


def paint_all(P_):
    paint_hood(P_)
    MK.paint_cab(P_, CAB)
    paint_frames(P_)
    paint_crane(P_)
    paint_grapple(P_)
    paint_load(P_)
    MK.paint_wheel(P_)
    MK.paint_bogie(P_)
    paint_far(P_)
    MK.paint_patches(P_, far=FAR_PAINT)
    return P_


def weather(c):
    """A machine in use in the forest: light soil on the tyres, the bogies
    and the frames' feet, a thin film on the paint; the logs are fresh."""
    paint = (MK.M_PAINT,)
    walls = ("hood_side", "cab_side_l", "cab_side_r", "cab_front", "cab_rear", "hood_front")
    plan = [(reg, 0.012, 0.025, 0.04, paint) for reg in walls]
    plan += [(reg, 0.08, 0.10, 0.0, (MK.M_TRIM, MK.M_GRILLE, MK.M_HOLE, MK.M_SEAL))
             for reg in walls]
    plan += [("hood_top", 0.02, 0.03, 0.0, paint), ("paint", 0.02, 0.02, 0.0, paint),
             ("far_paint", 0.02, 0.02, 0.0, paint),
             ("frame_side", 0.07, 0.09, 0.22, None), ("headboard", 0.06, 0.07, 0.08, None),
             ("bogie_side", 0.09, 0.10, 0.20, None), ("pillar_side", 0.04, 0.05, 0.06, None),
             ("boom_main", 0.03, 0.04, 0.0, None), ("boom_outer", 0.03, 0.04, 0.0, None),
             ("grapple", 0.05, 0.06, 0.0, None), ("wheel", 0.05, 0.06, 0.0, None),
             ("tread", 0.06, 0.07, 0.0, None), ("far_side", 0.08, 0.05, 0.0, None)]
    patches = [("dark", 0.08), ("steel", 0.05), ("rubber", 0.08), ("roof", 0.06),
               ("housing", 0.06), ("hole", 0.08), ("chrome", 0.02), ("boom", 0.05),
               ("far_glass", 0.03)]
    return MK.dirt(c, SHEET, plan, patches)


def export(ss=None):
    return MK.export(HERE, ASSET, SHEET, paint_all, weather, ss, base=WOOD_BASE,
                     surface=WOOD.surface())


if __name__ == "__main__":
    if sys.argv[1:2] == ["export"]:
        for p in export(int(os.environ.get("ATLAS_SS", atlas.SS))):
            print(p)
    elif sys.argv[1:2] == ["regions"]:
        for name, r in sorted(REG.items(), key=lambda kv: (kv[1][1], kv[1][0])):
            print("%-12s %s" % (name, r))
        print(check_regions() or "regions sound")
        found, top, side = logs()
        print("%d logs, %d on top, %d at the sides; top %.3f" % (
            len(found), len(top), len(side), float((found[:, 1] + found[:, 2]).max())))
    else:
        print(__doc__)
