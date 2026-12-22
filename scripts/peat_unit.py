# SPDX-License-Identifier: GPL-3.0-or-later

"""The peat train's shared half (CLAUDE.md, The peat train): what the peat
truck and its full trailer (vehicles/peat_truck/turve_auto,
vehicles/peat_trailer/turverekka) have in common, on scripts/timber_unit.py
(TU), whose sheet, wheels, bogies, frame rails and lamps they reuse.

The body is one tall, smooth, closed side-tipping box under a low tarpaulin:
a floor rail at its foot, thin corner posts, a yellow reflective line, rear
double doors on four locking bars. The driver's left side opens (it hangs
from a hinge line under the top rail); the right side is blank, and the
tipping rams stand under it.

A unit's sheet is TU's without the logs (TU.paint_shared(load=False)): its
body pictures take the freed regions. use() swaps them in TU.REG, so TU's
painters, K kinds and check_regions() see one sheet:

    python3 scripts/peat_unit.py export          # the trailer's PNGs

    import peat_unit as PU                       # a truck's own generator
    PU.use("turve_auto")
    PU.export(HERE, ASSET, extra=paint_cab, film=road_film, glass=(M_GLASS,),
              albedo_post=vehicle_glass)

It writes one albedo a variant (VARIANTS: plain, and helma_vihrea with a
muted green lower sweep on the box sides), the ORM, the normal map, the
emission, and glass_texels.png beside notes.md.

For a build.py, inside Blender, closed solids into a vehicle_build.Builder
(TU.Solid: each apart from its neighbours by TU.G):

    PU.body(B, level, y0, y1)        # the box under its tarpaulin, its pictures
    PU.hinge(B, y0, y1)              # the opening side's hinge tube (LOD0, LOD1)
    PU.door_bars(B, y1)              # the rear doors' locking bars (LOD0)
    PU.ram(B, y, level, top)         # a tipping ram on the right, hung on the frame (LOD0)
    PU.pivot(B, y)                   # a tipping pivot's outrigger on the left
    PU.side_guard(B, sgn, y0, y1, posts, level)   # under-run rails between the axles
    PU.cargo(y0, y1), PU.rear_door(y1)            # for facts()

numpy only at import; the solids run inside Blender, the painting in a
system Python with scipy and Pillow.
"""

import math
import os
import sys

import numpy as np

SCRIPTS = os.path.dirname(os.path.abspath(__file__))
if SCRIPTS not in sys.path:
    sys.path.insert(0, SCRIPTS)
import atlas  # noqa: E402
import timber_unit as TU  # noqa: E402
import vehicle_ids as vi  # noqa: E402

ROOT = os.path.dirname(SCRIPTS)
UNITS = {"turverekka": "vehicles/peat_trailer/turverekka"}    # written by this script
G = TU.G
PPM = TU.PPM
FPPM = TU.FPPM

# ---------------------------------------------------------------- the body
HW = 1.27                              # the box's half width
Z0, ZS, ZT = 1.27, 4.11, 4.18          # its underside, the sides' top, the tarpaulin's crown
LEDGE = 1.20                           # the tarpaulin's edge, |x|
H = ZS - Z0
HT = ZT - Z0
RAIL_H = 0.18                          # the dark floor rail's depth
POST = 0.07                            # a corner post's width
FLOOR = 1.36                           # the floor inside
WALL = 0.05                            # a wall's thickness
BAR_U = (0.42, 1.02, 1.52, 2.12)       # the locking bars across the rear picture
BAR_Z = (Z0 + 0.20, ZS - 0.12)
DOOR_HW = 1.19                         # the rear opening's half width
# The tarpaulin's edge and shoulders, per tier: (|x|, z) from the ledge in.
CROWN = (((LEDGE, ZS), (1.17, 4.145), (0.70, 4.172)), ((LEDGE, ZS), (1.17, 4.145)), (), ())
FRAME_TOP = 1.25                       # the tipping frame's top, under the box
RAM_X = -1.05                          # the rams stand under the right edge
RAM_R = (0.10, 0.06)                   # barrel, rod
RAM_Z = (0.60, 1.15)                   # the barrel's foot and gland

# ---------------------------------------------------------------- sheets
LOGS = ("stack_end", "stack_side", "stack_top", "far_side", "far_top", "far_end",
        "far_bogie", "far_rear", "far_dolly", "stanchion", "bunk",
        "bark0", "bark1", "bark2", "bark3")
# Each unit's body length, the front picture's density (the truck's front
# wall stands 0.12 m behind its cab) and its regions.
SHEETS = {
    "turve_auto": (7.50, 48.0, {
        "side_l": (4, 4, 484, 190), "side_r": (492, 4, 484, 190),
        "roof": (232, 274, 484, 167), "rear": (720, 274, 167, 192),
        "front": (890, 274, 126, 144)}),
    "turverekka": (12.70, 64.0, {
        "side_l": (4, 640, 817, 190), "side_r": (4, 832, 817, 190),
        "roof": (4, 4, 817, 167), "rear": (826, 4, 167, 192),
        "front": (826, 200, 167, 192),
        "far_bogie": (232, 274, 140, 40), "far_rear": (376, 274, 76, 40)}),
}
LENGTH, FRONT_PPM, REG = None, None, {}


def use(unit):
    """Make TU's sheet *unit*'s: the logs' regions out, its body's in."""
    global LENGTH, FRONT_PPM, REG
    LENGTH, FRONT_PPM, REG = SHEETS[unit]
    for name in LOGS:
        TU.REG.pop(name, None)
    TU.REG.update(REG)


(M_PANEL, M_POST, M_RAIL, M_YELLOW, M_RED, M_WHITE, M_TARP, M_SWEEP, M_FIT,
 M_HINGE) = range(110, 120)
PANEL = (222, 220, 212)
BASE = {M_PANEL: PANEL, M_POST: (132, 134, 135), M_RAIL: (52, 53, 55),
        M_YELLOW: (206, 164, 40), M_RED: (150, 36, 30), M_WHITE: (226, 226, 222),
        M_TARP: (164, 166, 163), M_SWEEP: PANEL, M_FIT: (118, 121, 123),
        M_HINGE: (96, 99, 102)}
SURFACE = {M_PANEL: (0.46, 0.0), M_POST: (0.50, 0.6), M_RAIL: (0.58, 0.2),
           M_YELLOW: (0.34, 0.0), M_RED: (0.34, 0.0), M_WHITE: (0.34, 0.0),
           M_TARP: (0.62, 0.0), M_SWEEP: (0.42, 0.0), M_FIT: (0.50, 0.7),
           M_HINGE: (0.52, 0.7)}
assert not set(BASE) & set(TU.BASE)
TU.BASE.update(BASE)
TU.SURFACE.update(SURFACE)
# name, and the colours it changes
VARIANTS = (("plain", {}), ("helma_vihrea", {M_SWEEP: (66, 98, 76)}))
PEAT = (113, 88, 66)                   # dry peat dust, as on the set's buildings
BODY_IDS = (M_PANEL, M_SWEEP, M_YELLOW, M_RED, M_WHITE, M_FIT, M_HINGE, M_POST, M_TARP,
            TU.M_GALV, TU.M_SEAL)
DIRTY_IDS = tuple(m for m in BODY_IDS if m != M_YELLOW)    # the tape is wiped now and then


def check_regions():
    return TU.check_regions()


# ================================================================ painting
def line(a, b, w):
    return np.abs(a - b) <= w / 2.0


def paint_side(P, reg, left):
    """A side of the box: u from its front end, v from its underside. The
    *left* one opens: a joint round the hanging side, hinge knuckles under
    the top rail, latches at its foot and a lifting arm at each end."""
    ln = LENGTH
    P.fill(reg, M_PANEL)

    def w(fn, **kw):
        P.where(reg, fn, **kw)

    def end(u):
        return np.minimum(u, ln - u)
    # the lower sweep (a variant's colour): a band whose top rises to the front
    w(lambda u, v: (v > RAIL_H + 0.075)
      & (v < 0.66 + 0.55 * np.clip(1.0 - u / 1.8, 0.0, 1.0) ** 2), mid=M_SWEEP)
    w(lambda u, v: line(v, 0.78 + 0.55 * np.clip(1.0 - u / 1.8, 0.0, 1.0) ** 2, 0.05),
      mid=M_SWEEP)
    # the floor rail, its flange lines
    w(lambda u, v: v < RAIL_H, mid=M_RAIL, height=0.006)
    w(lambda u, v: line(v, RAIL_H - 0.022, 0.008) | line(v, 0.03, 0.008), shade=0.80, ao=0.8)
    # the yellow reflective line along the foot, turning up at the corners
    w(lambda u, v: (v > RAIL_H + 0.014) & (v < RAIL_H + 0.064) & (np.mod(u, 1.20) > 0.02),
      mid=M_YELLOW)
    w(lambda u, v: (end(u) > POST + 0.014) & (end(u) < POST + 0.064) & (v > RAIL_H + 0.014)
      & (v < RAIL_H + 0.62), mid=M_YELLOW)
    # arrow-shaped grey fittings along the lower edge
    def arrow(u, v):
        a = np.mod(u - 0.95, 1.55) - 0.10
        b = np.abs(v - (RAIL_H + 0.17))
        return (a > -0.07) & (a < 0.12) & (b < 0.012 + 0.030 * np.clip(1.0 - (a + 0.07) / 0.19,
                                                                        0.0, 1.0))
    w(arrow, mid=M_FIT, add_h=0.004)
    # a line of rivets near the top
    w(lambda u, v: (np.hypot(np.mod(u, 0.20) - 0.10, v - (H - 0.24)) < 0.011)
      & (end(u) > POST + 0.05), mid=M_FIT, add_h=0.002)
    if left:
        zh = H - 0.135
        inner = lambda u: end(u) > POST + 0.035    # noqa: E731
        w(lambda u, v: line(end(u), POST + 0.035, 0.012) & (v > RAIL_H) & (v < zh),
          mid=TU.M_SEAL, add_h=-0.004, ao=0.6)
        w(lambda u, v: (line(v, zh, 0.014) | line(v, RAIL_H + 0.004, 0.010)) & inner(u),
          mid=TU.M_SEAL, add_h=-0.004, ao=0.6)
        w(lambda u, v: (np.abs(np.mod(u - 0.42, 0.75) - 0.07) < 0.07) & (np.abs(v - zh) < 0.04)
          & inner(u), mid=M_HINGE, height=0.008)
        w(lambda u, v: (np.abs(np.mod(u - 0.80, 1.50) - 0.05) < 0.05) & (v > RAIL_H - 0.07)
          & (v < RAIL_H + 0.12) & inner(u), mid=M_HINGE, height=0.010)
        w(lambda u, v: (end(u) > POST + 0.07) & (end(u) < POST + 0.14) & (v > 0.42 * H)
          & (v < zh - 0.03), mid=M_HINGE, height=0.010)
    # the corner posts, the top rail, the dark plates at the top corners
    w(lambda u, v: v > H - 0.085, mid=M_POST, height=0.004)
    w(lambda u, v: end(u) < POST, mid=M_POST, height=0.005)
    w(lambda u, v: (end(u) > POST) & (end(u) < POST + 0.30) & (v > H - 0.085 - 0.27)
      & (v < H - 0.085), mid=M_FIT, shade=0.62, height=0.003)
    # the tarpaulin's hem over the rail, scalloped between its hooks
    w(lambda u, v: v > H - 0.030 - 0.020 * np.abs(np.sin(np.pi * u / 0.45)), mid=M_TARP,
      height=0.008)


def paint_rear(P, reg="rear"):
    """The rear: u across from the driver's left, v from the underside. Two
    doors in a steel frame, two locking bars a door with their keepers and
    handles, five hinges a side, red and white round the frame."""
    wd = 2.0 * HW
    P.fill(reg, M_POST, height=0.006)

    def w(fn, **kw):
        P.where(reg, fn, **kw)
    v0, v1 = RAIL_H + 0.01, H - 0.10
    door = lambda v: (v > v0) & (v < v1)           # noqa: E731
    w(lambda u, v: (v > H - 0.03) & (v < HT + 0.1), mid=M_TARP, height=0.008)
    w(lambda u, v: v < RAIL_H, mid=M_RAIL, height=0.008)
    # red and white round the frame
    w(lambda u, v: (np.minimum(u, wd - u) < 0.055) & (v > RAIL_H) & (v < H - 0.10),
      mid=M_WHITE)
    w(lambda u, v: (np.minimum(u, wd - u) < 0.055) & (v > RAIL_H) & (v < H - 0.10)
      & (np.mod(v, 0.40) < 0.20), mid=M_RED)
    w(lambda u, v: (v > H - 0.085) & (v < H - 0.035), mid=M_WHITE)
    w(lambda u, v: (v > H - 0.085) & (v < H - 0.035) & (np.mod(u + 0.07, 0.40) < 0.20),
      mid=M_RED)
    for u0, u1 in ((0.075, HW - 0.008), (HW + 0.008, wd - 0.075)):
        w(lambda u, v, u0=u0, u1=u1: (u > u0) & (u < u1) & door(v), mid=M_PANEL, height=0.0)
    w(lambda u, v: line(u, HW, 0.016) & door(v), mid=TU.M_SEAL, height=-0.004, ao=0.6)
    for k, ub in enumerate(BAR_U):
        sg = 1.0 if k % 2 == 0 else -1.0          # the handle points to the door's middle
        w(lambda u, v, ub=ub: line(u, ub, 0.036) & door(v), mid=TU.M_GALV, height=0.014)
        for vk in (v0 + 0.05, 0.95, 1.75, v1 - 0.05):
            w(lambda u, v, ub=ub, vk=vk: line(u, ub, 0.10) & line(v, vk, 0.06), mid=M_FIT,
              height=0.018)
        w(lambda u, v, ub=ub, sg=sg: line(v, 0.52, 0.035) & ((u - ub) * sg > 0.0)
          & ((u - ub) * sg < 0.30), mid=TU.M_GALV, height=0.020)
        w(lambda u, v, ub=ub, sg=sg: line(v, 0.52, 0.09) & line((u - ub) * sg, 0.27, 0.07),
          mid=M_FIT, height=0.024)
    w(lambda u, v: (np.abs(np.minimum(u, wd - u) - 0.075) < 0.06)
      & (np.abs(np.mod(v - 0.33, 0.52) - 0.045) < 0.045) & (v > 0.30) & (v < v1),
      mid=M_FIT, height=0.012)


def paint_front(P, reg="front"):
    """The front wall: u across, v from the underside. Plain, the hoses'
    couplings in a cluster high up and two lower down."""
    wd, ppm = 2.0 * HW, FRONT_PPM
    P.fill(reg, M_PANEL)

    def w(fn, **kw):
        P.where(reg, fn, ppm=ppm, **kw)
    w(lambda u, v: (np.minimum(u, wd - u) < POST) | ((v > H - 0.085) & (v < H)), mid=M_POST,
      height=0.005)
    w(lambda u, v: v > H - 0.03, mid=M_TARP, height=0.008)
    w(lambda u, v: v < RAIL_H, mid=M_RAIL, height=0.006)
    w(lambda u, v: (np.abs(u - HW) < 0.30) & (v > 2.22) & (v < 2.50), mid=M_FIT, shade=0.7,
      height=0.006)
    for du in (-0.20, -0.07, 0.07, 0.20):
        w(lambda u, v, du=du: np.hypot(u - HW - du, v - 2.36) < 0.045, mid=M_HINGE,
          height=0.03)
    for du in (-0.45, 0.45):
        w(lambda u, v, du=du: np.hypot(u - HW - du, v - 0.50) < 0.05, mid=M_HINGE, height=0.03)
        w(lambda u, v, du=du: np.hypot(u - HW - du, v - 0.50) < 0.022, mid=TU.M_SEAL)


def paint_roof(P, reg="roof"):
    """The tarpaulin from above: u along the body, v across. It lies over
    bows, a little slack between them, laced to the ledge rails."""
    wd = 2.0 * HW
    P.fill(reg, M_TARP)
    P.where(reg, lambda u, v: np.minimum(v, wd - v) < HW - LEDGE, mid=M_POST, height=0.0)
    sy, sx, u, v = P.field(reg)
    on = (np.minimum(v, wd - v) >= HW - LEDGE) & (u >= 0.0) & (u <= LENGTH)
    bow = np.exp(-((np.mod(u - 0.38, 0.92) - 0.46) / 0.045) ** 2)
    c = P.c
    hh = c.height[sy, sx]
    hh[on] += (0.004 + 0.010 * bow + 0.004 * np.exp(-((v - HW) / 0.05) ** 2))[on]
    c.height[sy, sx] = hh
    sh = c.shade[sy, sx]
    sh[on] *= (0.90 + 0.10 * bow)[on]
    c.shade[sy, sx] = sh
    # the lacing along both edges
    P.where(reg, lambda u, v: (np.abs(np.minimum(v, wd - v) - (HW - LEDGE) - 0.035) < 0.012)
            & (np.mod(u, 0.15) < 0.05), mid=TU.M_SEAL)


def paint_far(P, reg, y_ref, axles, guards=True, blocks=()):
    """A far tier's chassis from the side on dark: *axles* (y) as wheels,
    under round guards with *guards*, and *blocks* (y0, y1, z0, z1, mid)."""
    P.fill(reg, TU.M_DARK, shade=0.55)

    def w(fn, **kw):
        P.where(reg, lambda u, v: fn(u + y_ref, v), ppm=FPPM, **kw)
    for y0, y1, z0, z1, mid in blocks:
        w(lambda y, z, a=(y0, y1, z0, z1): (y > a[0]) & (y < a[1]) & (z > a[2]) & (z < a[3]),
          mid=mid)
    for k, ya in enumerate(axles):
        d = lambda y, z, ya=ya: np.hypot(y - ya, z - TU.R_WHEEL)   # noqa: E731
        if guards is True or (guards and k in guards):
            w(lambda y, z, d=d: d(y, z) < TU.MUD_R[1], mid=TU.M_RUBBER)
        w(lambda y, z, d=d: d(y, z) < TU.R_WHEEL, mid=TU.M_TYRE)
        w(lambda y, z, d=d: d(y, z) < 0.29, mid=TU.M_RIM)
        w(lambda y, z, d=d: d(y, z) < 0.11, mid=TU.M_HUB)


def paint_far_rear(P, reg, bar=(0.42, 0.62), lamps=(0.99, 1.11)):
    """A far tier's tail from behind: the flap, the under-run bar with its
    plate, the lamp clusters."""
    hw = TU.HWID
    P.fill(reg, TU.M_DARK, shade=0.55)

    def w(fn, **kw):
        P.where(reg, fn, ppm=FPPM, **kw)
    w(lambda u, v: (v > 0.14) & (v < bar[0]), mid=TU.M_RUBBER)
    w(lambda u, v: (v > bar[0]) & (v < bar[1]), mid=TU.M_ALU)
    w(lambda u, v: (v > bar[0] + 0.03) & (v < bar[1] - 0.03) & (np.abs(u - hw) < 0.26),
      mid=TU.M_PLATE)
    w(lambda u, v: (v > lamps[0] - 0.04) & (v < lamps[1] + 0.04) & (np.abs(u - hw) > 0.54),
      mid=TU.M_HOUSING)
    w(lambda u, v: (v > lamps[0]) & (v < lamps[1]) & (np.abs(u - hw) > 0.78)
      & (np.abs(u - hw) < 0.94), mid=TU.M_PIC_TAIL)
    w(lambda u, v: (v > lamps[0]) & (v < lamps[1]) & (np.abs(u - hw) > 0.96)
      & (np.abs(u - hw) < 1.10), mid=TU.M_PIC_AMBER)


def paint_body(P):
    paint_side(P, "side_l", True)
    paint_side(P, "side_r", False)
    paint_rear(P)
    paint_front(P)
    paint_roof(P)


def weather(c, clean=(), front=0.55):
    """A working peat train's dirt. Road film on the running gear. On the
    box: streaks down the sides from the top edge, splash along the foot and
    toward the tail, the rear doors almost evenly grey-brown, the front wall
    by *front*; rust on the floor rail; and peat dust on the doors, along
    the opening side's foot and on the tarpaulin's edges."""
    import weathering
    sm = atlas.smoothstep
    w = weathering.Weather(c, clean=tuple(TU.M_LENS.values()) + tuple(clean), coal_dust=PEAT,
                           steel=(TU.M_PAINT, TU.M_GALV, TU.M_BUNK, TU.M_ALU, TU.M_HOUSING,
                                  TU.M_PLATE, TU.M_RIM, TU.M_RING, TU.M_GALV_DARK, M_POST,
                                  M_RAIL, M_FIT, M_HINGE))
    w.grime(0.04)
    for reg, amt in (("dark", 0.26), ("rubber", 0.30), ("mudguard", 0.30), ("flap", 0.34),
                     ("tread", 0.25), ("housing", 0.12), ("alu", 0.16), ("ring", 0.12),
                     ("galv", 0.12)):
        x, y, wd, h = TU.REG[reg]
        w.add("D", x, x + wd, y, y + h, lambda Y_, X_, nz, amt=amt: amt * (
            0.5 + 0.5 * nz("blotch")))
    x, y, wd, h = TU.REG["wheel"]
    w.add("D", x, x + wd, y, y + h, lambda Y_, X_, nz: 0.20 * (0.5 + 0.5 * nz("blotch")),
          (TU.M_TYRE, TU.M_RIM, TU.M_HUB))
    x, y, wd, h = TU.REG["frame_side"]
    w.add("D", x, x + wd, y, y + h, lambda Y_, X_, nz: 0.06 * (0.5 + 0.5 * nz("blotch")),
          (TU.M_PAINT,))
    for reg in ("side_l", "side_r"):
        x, y, wd, h = TU.REG[reg]
        top = y + TU.PAD + (H - 0.085) * PPM
        tail = x + TU.PAD + LENGTH * PPM

        def film(Y_, X_, nz, y=y, top=top, tail=tail):
            # a smooth panel: no even stripes (they would read as a curtain's
            # folds), but a film that thickens downward in broad patches, a
            # dark edge under the rail and a few long runs from it
            down = np.clip(top - Y_, 0.0, None)
            low = np.clip(1.0 - (Y_ - y) / (H * PPM), 0.0, 1.0)
            big = nz("big")
            return (0.05 + 0.06 * big
                    + 0.16 * np.exp(-down / 12.0)
                    + 0.50 * sm(0.9, 2.1, nz("long")) * np.exp(-down / 150.0) * (0.3 + 0.7 * big)
                    + 0.14 * sm(0.5, 1.8, nz("wash")) * np.exp(-down / 80.0) * big
                    + 0.42 * low ** 1.6 * (0.30 + 0.70 * big)
                    + 0.22 * np.exp(-(Y_ - y) / 26.0) * (0.45 + 0.55 * nz("blotch"))
                    + 0.22 * np.exp(-(tail - X_) / 50.0) * (0.4 + 0.6 * big))
        w.add("D", x, x + wd, y, y + h, film, DIRTY_IDS)
        w.add("D", x, x + wd, y, y + h, lambda Y_, X_, nz: 0.10 + 0.12 * nz("blotch"),
              (M_YELLOW,))
        w.add("D", x, x + wd, y, y + h, lambda Y_, X_, nz: 0.30 + 0.20 * nz("blotch"),
              (M_RAIL,))
        w.add("R", x, x + wd, y, y + h, lambda Y_, X_, nz, x=x, tail=tail: (
            0.10 * nz("blotch") + 0.45 * nz("speck")
            + 0.30 * np.exp(-np.minimum(X_ - x, tail - X_) / 10.0)), (M_RAIL,))
        w.add("R", x, x + wd, y, y + h, lambda Y_, X_, nz: 0.10 * nz("blotch")
              + 0.30 * nz("speck"), (M_POST,))
    x, y, wd, h = TU.REG["side_l"]
    w.coal(x, x + wd, y, y + h, lambda Y_, X_, nz, y=y: 0.34 * np.exp(-(Y_ - y) / 20.0) * (
        0.35 + 0.65 * nz("blotch")), BODY_IDS + (M_RAIL,), dark=0.08)
    x, y, wd, h = TU.REG["rear"]
    w.add("D", x, x + wd, y, y + h, lambda Y_, X_, nz, y=y: (
        0.42 + 0.16 * nz("blotch") + 0.10 * sm(0.3, 1.5, nz("runs"))
        + 0.14 * np.exp(-(Y_ - y) / 40.0)), BODY_IDS)
    w.add("D", x, x + wd, y, y + h, 0.34, (M_RAIL,))
    w.add("R", x, x + wd, y, y + h, lambda Y_, X_, nz: 0.10 * nz("blotch") + 0.35 * nz("speck"),
          (M_RAIL, M_POST))
    w.coal(x, x + wd, y, y + h, lambda Y_, X_, nz, y=y: (
        0.12 + 0.14 * nz("big") + 0.22 * np.exp(-(Y_ - y) / 36.0)), BODY_IDS + (M_RAIL,),
        dark=0.08)
    x, y, wd, h = TU.REG["front"]
    w.add("D", x, x + wd, y, y + h, lambda Y_, X_, nz, y=y: front * (
        0.75 + 0.5 * nz("blotch") + 0.6 * np.exp(-(Y_ - y) / 34.0)), BODY_IDS + (M_RAIL,))
    x, y, wd, h = TU.REG["roof"]
    mid = y + TU.PAD + HW * PPM
    w.add("D", x, x + wd, y, y + h, lambda Y_, X_, nz: 0.08 + 0.10 * nz("big"))
    w.coal(x, x + wd, y, y + h, lambda Y_, X_, nz, mid=mid: (
        0.06 + 0.10 * nz("blotch")
        + 0.30 * np.exp(-(LEDGE * PPM - np.abs(Y_ - mid)) / 9.0)), dark=0.08)
    for reg in ("far_truck", "far_bogie", "far_rear"):
        if reg in TU.REG:
            x, y, wd, h = TU.REG[reg]
            w.add("D", x, x + wd, y, y + h, lambda Y_, X_, nz: 0.18 * (0.5 + 0.5 * nz("blotch")))
    return w


def export(here, asset, extra=None, film=None, glass=(), albedo_post=None, front=0.55,
           ss=atlas.SS):
    """Paint the sheet use() chose and write *asset*'s albedo a variant, ORM,
    normal map and emission into *here*/export, and glass_texels.png beside
    notes.md. *extra(P)* paints a unit's own regions (a truck's cab);
    *film(w)* adds its weather; *glass* names its glass ids, which
    *albedo_post(mask, rgb)* then paints; *front* is the front wall's dirt."""
    out_dir = os.path.join(here, "export")
    os.makedirs(out_dir, exist_ok=True)
    c = atlas.Canvas(size=TU.ATLAS, ss=ss, ppm=PPM)
    P = TU.paint_shared(c, load=False)
    paint_body(P)
    if extra is not None:
        extra(P)
    w = weather(c, glass, front)
    if film is not None:
        film(w)
    c.pad()
    cav = atlas.cavity(c, radius_px=1.5, depth_m=0.006)
    mask = (atlas.coverage(c, list(glass)) >= 0.5) if glass else np.zeros(
        (TU.ATLAS, TU.ATLAS), bool)
    path = os.path.join(out_dir, asset)
    out = []
    rough = 0.03 * atlas.noise(c, 31, 12.0)
    out.append(atlas.save(atlas.orm(c, TU.SURFACE, rough, 0.5 * cav), path + "_orm.png"))
    out.append(atlas.save(atlas.normal_map(c, flat_ids=tuple(glass)), path + "_normal.png"))
    out.append(atlas.save(atlas.emission_colours(c, TU.emission_table()),
                          path + "_emission.png"))
    for name, colours in VARIANTS:
        lut = np.zeros((256, 3), np.float32)
        for mid, col in TU.BASE.items():
            lut[mid] = col
        for mid, col in colours.items():
            lut[mid] = col
        rgb = atlas.albedo(c, lut, grime=0.25 * cav)
        if albedo_post is not None:
            rgb = albedo_post(mask, rgb)
        out.append(atlas.save(rgb, "%s_albedo_%s.png" % (path, name)))
    out.append(vi.save_glass_texels(mask, os.path.join(here, vi.GLASS_TEXELS)))
    del w
    return out


def paint_trailer(P):
    """The trailer's far pictures: its rear bogie from the side, its tail."""
    paint_far(P, "far_bogie", -TU.AXLE_GAP - TU.MUD_REACH, (-TU.AXLE_GAP, 0.0, TU.AXLE_GAP))
    paint_far_rear(P, "far_rear")


# ================================================================ solids
def side(sgn, a, b):
    return tuple(sorted((sgn * a, sgn * b)))


def section(level):
    """The box's cross-section (x, z), counter-clockwise from the lower
    right corner seen from behind: the tarpaulin rises from a ledge inside
    each top edge to its crown (LOD0, LOD1), or straight from the edges."""
    crown = CROWN[level]
    return ([(-HW, Z0), (HW, Z0), (HW, ZS)] + [(x, z) for x, z in crown] + [(0.0, ZT)]
            + [(-x, z) for x, z in reversed(crown)] + [(-HW, ZS)])


def body(B, level, y0, y1):
    """The box from *y0* (its front wall) to *y1* (its doors) as one closed
    solid under its pictures."""
    sec = section(level)
    n = len(sec)
    left = TU.K(uv=lambda co: TU.at("side_l", co[1] - y0, co[2] - Z0))
    right = TU.K(uv=lambda co: TU.at("side_r", co[1] - y0, co[2] - Z0))
    roof = TU.K(uv=lambda co: TU.at("roof", co[1] - y0, co[0] + HW))
    front = TU.K(uv=lambda co: TU.at("front", co[0] + HW, co[2] - Z0, FRONT_PPM))
    rear = TU.K(uv=lambda co: TU.at("rear", HW - co[0], co[2] - Z0))

    def kside(_a, i):
        return TU.DARK if i == 0 else left if i == 1 else right if i == n - 1 else roof
    rings = [[(x, y, z) for x, z in sec] for y in (y0, y1)]
    return TU.loft(rings, kside, front, rear, clip=True).emit(B)


def hinge(B, y0, y1):
    """The opening side's hinge tube on the left ledge."""
    return TU.box((LEDGE + 0.007, y0 + 0.06, ZS + G), (HW - G, y1 - 0.06, ZS + 0.052),
                  TU.GALV).emit(B)


def door_bars(B, y1, depth=0.028):
    """The rear doors' four locking bars, standing proud of the doors."""
    for u in BAR_U:
        x = HW - u
        TU.box((x - 0.018, y1 + G, BAR_Z[0]), (x + 0.018, y1 + depth, BAR_Z[1]), TU.GALV).emit(B)


def prism(cx, cy, r, z0, z1, n, k):
    ph = math.pi / n
    return TU.loft([[(cx + r * math.cos(2 * math.pi * i / n + ph),
                      cy + r * math.sin(2 * math.pi * i / n + ph), z) for i in range(n)]
                    for z in (z0, z1)], k)


def ram(B, y, level, top):
    """A tipping ram on the right, upright under the box's edge: barrel and
    rod, on an outrigger from the frame rail up to *top* (LOD0)."""
    if level == 0:
        prism(RAM_X, y, RAM_R[0], RAM_Z[0], RAM_Z[1], 8, TU.HOUSING).emit(B)
        prism(RAM_X, y, RAM_R[1], RAM_Z[1] + G, Z0 - 2 * G, 8, TU.ALU).emit(B)
        TU.box((RAM_X + RAM_R[0] + 0.005, y - 0.05, RAM_Z[0] + 0.06),
               (-TU.RAIL_X[1] - G, y + 0.05, top), TU.DARK).emit(B)


def pivot(B, y):
    """A tipping pivot on the left: an outrigger from the frame rail to the
    box's edge (LOD0)."""
    return TU.box((TU.RAIL_X[1] + G, y - 0.05, 1.10), (1.20, y + 0.05, FRAME_TOP),
                  TU.DARK).emit(B)


def side_guard(B, sgn, y0, y1, posts, level, x=(1.20, 1.23), zs=((0.50, 0.60), (0.80, 0.90))):
    """Under-run rails along one side between the axle groups: two
    aluminium rails on posts hung from the box (LOD0), on three-sided posts
    or none (LOD1, by *posts*), one slab (LOD2)."""
    xa, xb = side(sgn, *x)
    if level == 2:
        return TU.box((xa, y0, zs[0][0]), (xb, y1, zs[1][1]), TU.ALU).emit(B)
    for za, zb in zs:
        TU.box((xa, y0, za), (xb, y1, zb), TU.ALU).emit(B)
    pa, pb = side(sgn, 1.14, x[0] - G)
    for y in posts:
        if level == 0:
            TU.box((pa, y - 0.035, zs[0][0]), (pb, y + 0.035, Z0 - G), TU.DARK).emit(B)
        else:
            tri = [(pb if sgn > 0 else pa, y - 0.035), (pb if sgn > 0 else pa, y + 0.035),
                   (pa if sgn > 0 else pb, y)]
            TU.loft([[(px, py, zs[0][0]) for px, py in tri],
                     [(px, py, Z0 - G) for px, py in tri]], TU.DARK).emit(B)
    return B


def cargo(y0, y1):
    """The inside of the box from its front wall *y0* to its doors *y1*, for
    facts(): its door the rear one."""
    import model_facts
    return model_facts.cargo_box((-HW + WALL, y0 + WALL, FLOOR), (HW - WALL, y1 - WALL, ZS),
                                 door="rear")


def rear_door(y1):
    import model_facts
    return model_facts.rear_door(-DOOR_HW, DOOR_HW, y=y1)


if __name__ == "__main__":
    if sys.argv[1:2] == ["export"]:
        for name, rel in UNITS.items():
            if sys.argv[2:] and name not in sys.argv[2:]:
                continue
            use(name)
            problems = check_regions()
            if problems:
                raise SystemExit("\n".join(problems))
            for p in export(os.path.join(ROOT, rel), name, extra=paint_trailer,
                            ss=int(os.environ.get("TIMBER_SS", atlas.SS))):
                print(p)
    else:
        print(__doc__)
