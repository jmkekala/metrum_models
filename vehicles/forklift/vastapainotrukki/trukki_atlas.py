# SPDX-License-Identifier: GPL-3.0-or-later

"""vastapainotrukki's shape numbers, atlas layout and texture generator.

    python3 trukki_atlas.py export

The truck's side view is written in (s, h): s metres forward of the origin
(the build frame's y is -s), h metres up. The numbers the pictures are drawn
from are here beside them; build.py reads both.

Writes export/vastapainotrukki_{albedo_plain,orm,normal,emission}.png and an
empty glass_texels.png beside notes.md (a forklift has no glass). numpy only
at import.
"""

import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(HERE))),
                                "scripts"))
import atlas  # noqa: E402
import timber_unit as TU  # noqa: E402  (its Painter; build.py uses its solids)
import vehicle_ids as vi  # noqa: E402

ASSET = "vastapainotrukki"
ATLAS = 1024
PAD = 2.0
G = 0.002                              # the gap that keeps solids apart

# ================================================================ the shape
REAR, TIP = -1.80, 1.80                # the counterweight's tail, the forks' tips
AXLE_F, AXLE_R = 0.27, -1.43           # wheelbase 1.70
R_F, W_F, X_F, RIM_F = 0.295, 0.225, 0.4825, 0.56      # the drive wheels
R_R, W_R, X_R, RIM_R = 0.230, 0.170, 0.480, 0.52       # the steering wheels
STEER = 70.0
# the body between the counterweight and the mast
CHASSIS_HW, BELLY, FLOOR, NOSE = 0.355, 0.13, 0.50, 0.37
HOOD = (-1.15, -0.14, 0.555, 0.30, 1.00)        # s from, to, half width, h from, to
HOOD_CHAMFER = 0.04
COWL = (0.14, NOSE, 0.52, 0.662, 1.12)          # s from, to, half width, h from, to
DASH = ((0.14, 0.90), (0.27, 1.12))             # the dash's slope, foot and head
DASH_LEN = math.hypot(DASH[1][0] - DASH[0][0], DASH[1][1] - DASH[0][1])
FENDER_R, FENDER_T, FENDER_A = 0.335, 0.010, (152.0, 28.0)    # round the drive wheel
FENDER_X = (CHASSIS_HW + G, 0.59)
STEP = (HOOD[1] + G, -0.045, 0.555, HOOD[3], FLOOR - G)     # s from, to, half width, h from, to
SHEAVE = (0.10, 0.535, 0.03, 0.015)    # a chain sheave at the inner mast's head: |x|, s, radius, half width
# the counterweight: rings (h, half width, tail s, corner radius) of its upper
# block; under it a spine between the arches and a lip behind them
CW_FRONT = HOOD[0] - G
CW_RINGS = ((0.50, 0.555, -1.765, 0.20), (0.60, 0.565, -1.790, 0.22),
            (0.74, 0.565, -1.800, 0.22), (0.86, 0.565, -1.800, 0.22),
            (0.94, 0.560, -1.785, 0.22), (1.00, 0.545, -1.745, 0.21),
            (1.03, 0.525, -1.700, 0.19), (1.04, 0.505, -1.660, 0.17))
CW_TOP = CW_RINGS[-1][0]
CW_Z0 = 0.26                           # the spine's and the lip's foot
SPINE = 0.205                          # the spine's half width
ARCH_R = 0.272                         # the arch, about the steering wheel's upright axis
# the mast: the fixed outer channels (body), the inner ones (part 13)
OUT_X, OUT_S, OUT_H = (0.28, 0.345), (0.44, 0.58), (0.10, 2.05)
IN_X, IN_S, IN_H = (0.20, 0.266), (0.46, 0.60), (0.12, 2.06)
OUT_TIE_S, IN_TIE_S = (0.40, 0.438), (0.462, 0.50)
RAM = (0.235, 0.41, 0.024, 0.242, 1.80)         # a lift ram: |x|, s, radius, h from, to
CHAIN_X, CHAIN_S, CHAIN_H = (0.085, 0.115), (0.504, 0.516), (0.56, 1.958)
LIFT_MAST, LIFT_CARRIAGE = 1.5, 1.5
# the fork carriage (part 14)
BAR_S, BAR_HW = (0.63, 0.688), 0.52
BARS = ((0.08, 0.18), (0.42, 0.54))    # the lower and the upper fork bar, h
BRACKET_X, BRACKET_S, BRACKET_H = (0.13, 0.185), (0.52, 0.628), (0.10, 0.60)
REST_S, REST_TOP = (0.645, 0.675), 1.24          # the load backrest
REST_BARS = ((0.48, 0.52), (0.14, 0.17))         # its uprights, |x|
FORK_X, FORK_W = 0.27, 0.125
FORK_FACE = 0.73
FORK = ((0.69, 0.015), (TIP, 0.015), (TIP, 0.027), (1.40, 0.055), (FORK_FACE, 0.055),
        (FORK_FACE, 0.56), (0.69, 0.56))
# the overhead guard: a leg, the roof's rail and a leg in one loop a side
GUARD_X = (0.44, 0.50)
GUARD_OUT = ((NOSE, COWL[4] + G), (0.348, 2.12), (-1.075, 2.12), (-1.32, CW_TOP + G))
GUARD_IN = ((-1.26, CW_TOP + G), (-1.04, 2.062), (0.29, 2.062), (0.31, COWL[4] + G))
ROOF = (2.062, 2.12)
CROSS = ((0.288, 0.346), (-1.062, -1.004))       # the front and the rear cross member, s
SLATS = 5
SLAT_W, SLAT_H = 0.05, (2.085, 2.115)
# the seat and the steering wheel
SEAT = ((-0.70, 1.002), (-0.27, 1.002), (-0.25, 1.055), (-0.29, 1.10), (-0.70, 1.10))
SEAT_BACK = ((-0.72, 1.102), (-0.60, 1.102), (-0.655, 1.45), (-0.69, 1.53), (-0.79, 1.53))
SEAT_HW = 0.24
WHEEL_C, WHEEL_R, WHEEL_T = (0.02, 1.20), 0.165, 0.014
WHEEL_AXIS = (-0.5, math.sqrt(0.75))             # toward the driver, 30 degrees off upright
BEACON = (-1.033, 0.045, ROOF[1] + G, 2.155, 2.22)     # s, radius, h from, the lens from, to


def slat_s():
    """The slats' centres between the cross members."""
    a, b = CROSS[1][1], CROSS[0][0]
    return [a + (b - a) * (k + 1) / (SLATS + 1) for k in range(SLATS)]


def polar(c, r, deg):
    a = math.radians(deg)
    return (c[0] + r * math.cos(a), c[1] + r * math.sin(a))


# ================================================================ regions
SCALE = 1.35                           # every picture's density over its base
# name: (u from, to, v from, to in metres, base texels per metre)
PICTURES = {
    "side": (-1.84, 0.62, 0.10, 1.16, 190), "rear": (-0.60, 0.60, 0.22, 1.10, 190),
    "top": (-0.60, 0.60, -1.84, -0.10, 150), "dash": (-0.54, 0.54, 0.0, 0.28, 200),
    "floor": (-0.38, 0.38, -0.16, 0.39, 150), "mast": (0.0, 0.17, 0.08, 2.08, 170),
    "chain": (0.0, 0.04, 0.50, 2.00, 220), "fork": (0.67, 1.82, -0.07, 0.07, 190),
    "bar": (-0.54, 0.54, 0.0, 0.13, 170),
    "wheel_f": (-R_F, R_F, -R_F, R_F, 200), "wheel_r": (-R_R, R_R, -R_R, R_R, 200),
    "seat": (-0.26, 0.26, 0.0, 0.50, 170), "roof": (-0.52, 0.52, -1.10, 0.37, 90),
    "far_side": (-1.82, 0.60, 0.0, 0.64, 64),
}
TREADS = {"tread_f": (300, 40), "tread_r": (240, 32)}
PATCHES = ("paint", "far_paint", "dark", "guard", "mastp", "steel", "bright", "rubber",
           "vinyl", "chrome", "housing", "hole", "trim", "lens_red", "lens_amber",
           "lens_white")
PATCH_PX = 28


def _sizes():
    out = {}
    for name, (u0, u1, v0, v1, ppm) in PICTURES.items():
        p = ppm_of(name)
        out[name] = (int(math.ceil((u1 - u0) * p + 2 * PAD)), int(math.ceil((v1 - v0) * p + 2 * PAD)))
    out.update(TREADS)
    for name in PATCHES:
        out[name] = (PATCH_PX, PATCH_PX)
    return out


def shelves(sizes, gap=6, edge=3):
    """Shelf-pack name -> (w, h) onto the sheet, tallest first."""
    reg, x, y, row = {}, edge, edge, 0
    for name in sorted(sizes, key=lambda n: (-sizes[n][1], n)):
        w, h = sizes[name]
        if x + w + edge > ATLAS:
            x, y, row = edge, y + row + gap, 0
        reg[name] = (x, y, w, h)
        x, row = x + w + gap, max(row, h)
    return reg


def ppm_of(reg):
    return PICTURES[reg][4] * (1.0 if reg == "far_side" else SCALE)


REG = shelves(_sizes())


def at(reg, u, v):
    """Atlas pixels of the point (u, v) metres of picture *reg*."""
    x, y, _w, _h = REG[reg]
    u0, _u1, v0, _v1, _p = PICTURES[reg]
    p = ppm_of(reg)
    return (x + PAD + (u - u0) * p, y + PAD + (v - v0) * p)


def check_regions():
    return atlas.region_problems(REG, ATLAS, edge=2, gap=4)


# ================================================================ materials
(M_PAINT, M_FRAME, M_GUARD, M_MAST, M_STEEL, M_BRIGHT, M_RUBBER, M_TYRE, M_RIM, M_HUB,
 M_CHROME, M_VINYL, M_HOUSING, M_HOLE, M_TRIM, M_GRILLE, M_PIN, M_PLATE, M_DISPLAY,
 M_STOP, M_GREASE) = range(1, 22)
M_RED, M_AMBER, M_WHITE = 110, 111, 112
GREY = TU.GREY                         # the painted panels' base, 0.76 linear
DUST = (122, 112, 100)                 # yard dust
BASE = {
    M_PAINT: (GREY, GREY, GREY), M_FRAME: (58, 60, 62), M_GUARD: (50, 52, 55),
    M_MAST: (46, 47, 50), M_STEEL: (96, 94, 90), M_BRIGHT: (156, 156, 152),
    M_RUBBER: (30, 30, 31), M_TYRE: (38, 38, 39), M_RIM: (166, 166, 160),
    M_HUB: (72, 73, 74), M_CHROME: (176, 180, 184), M_VINYL: (30, 30, 32),
    M_HOUSING: (48, 49, 51), M_HOLE: (22, 22, 23), M_TRIM: (42, 43, 45),
    M_GRILLE: (34, 35, 37), M_PIN: (88, 90, 92), M_PLATE: (78, 80, 82),
    M_DISPLAY: (34, 40, 46), M_STOP: (142, 34, 28), M_GREASE: (32, 30, 28),
    M_RED: vi.LENS_UNLIT["red"], M_AMBER: vi.LENS_UNLIT["amber"],
    M_WHITE: vi.LENS_UNLIT["white"],
}
SURFACE = {  # roughness, metallic
    M_PAINT: (0.42, 0.0), M_FRAME: (0.58, 0.0), M_GUARD: (0.50, 0.0), M_MAST: (0.48, 0.0),
    M_STEEL: (0.48, 0.8), M_BRIGHT: (0.32, 1.0), M_RUBBER: (0.86, 0.0), M_TYRE: (0.90, 0.0),
    M_RIM: (0.48, 0.0), M_HUB: (0.52, 0.5), M_CHROME: (0.22, 1.0), M_VINYL: (0.62, 0.0),
    M_HOUSING: (0.55, 0.0), M_HOLE: (0.9, 0.0), M_TRIM: (0.62, 0.0), M_GRILLE: (0.6, 0.0),
    M_PIN: (0.45, 0.8), M_PLATE: (0.55, 0.6), M_DISPLAY: (0.18, 0.0), M_STOP: (0.4, 0.0),
    M_GREASE: (0.35, 0.3), M_RED: (0.12, 0.0), M_AMBER: (0.12, 0.0), M_WHITE: (0.12, 0.0),
}
LENSES = {M_RED: "red", M_AMBER: "amber", M_WHITE: "white"}


# ================================================================ painting
class Painter(TU.Painter):
    """TU.Painter in a picture's own metres."""

    def __init__(self, c):
        super().__init__(c, REG)

    def w(self, reg, fn, **kw):
        u0, _u1, v0, _v1, _p = PICTURES[reg]
        self.where(reg, lambda u, v: fn(u + u0, v + v0), ppm=ppm_of(reg), **kw)

    def seam(self, reg, fn, depth=0.002, shade=0.60):
        self.w(reg, fn, shade=shade, add_h=-depth, ao=0.7)


def box_line(u, v, u0, u1, v0, v1, w=0.010):
    """The outline of a rectangle, *w* wide."""
    out = (u > u0 - w / 2) & (u < u1 + w / 2) & (v > v0 - w / 2) & (v < v1 + w / 2)
    return out & ~((u > u0 + w / 2) & (u < u1 - w / 2) & (v > v0 + w / 2) & (v < v1 - w / 2))


def rect(u, v, u0, u1, v0, v1):
    return (u > u0) & (u < u1) & (v > v0) & (v < v1)


def disc(u, v, c, r):
    return np.hypot(u - c[0], v - c[1]) < r


def paint_body(P):
    s0, s1, _hw, h0, h1 = HOOD
    # the side: the battery cover in its seam, louvres, a dark sill; the
    # counterweight's casting with its parting line; the cowl's side
    P.fill("side", M_PAINT)
    P.w("side", lambda s, h: (s > s0) & (s < s1) & (h < h0 + 0.05), mid=M_TRIM)
    P.seam("side", lambda s, h: box_line(s, h, s0 + 0.06, s1 - 0.07, h0 + 0.09, h1 - 0.08))
    P.w("side", lambda s, h: rect(s, h, s0 + 0.12, s0 + 0.40, 0.47, 0.67)
        & (np.mod(h - 0.47, 0.05) < 0.026), mid=M_HOLE, add_h=-0.01, ao=0.5)
    for sh in (s0 + 0.22, s1 - 0.26):
        P.w("side", lambda s, h, sh=sh: rect(s, h, sh, sh + 0.07, h1 - 0.095, h1 - 0.07),
            mid=M_TRIM, add_h=0.006)
    P.w("side", lambda s, h: rect(s, h, s1 - 0.22, s1 - 0.13, 0.60, 0.635), mid=M_TRIM,
        add_h=0.008)
    P.seam("side", lambda s, h: (s < CW_FRONT) & (np.abs(h - 0.88) < 0.004), shade=0.72)
    P.w("side", lambda s, h: disc(s, h, (-1.47, 0.955), 0.028), mid=M_TRIM, add_h=-0.006)
    P.seam("side", lambda s, h: (s > COWL[0]) & (np.abs(h - 0.72) < 0.004))
    # the rear: the counterweight's tail with a slatted recess and the tow pin's pocket
    P.fill("rear", M_PAINT)
    P.w("rear", lambda x, h: rect(x, h, -0.36, 0.36, 0.60, 0.80), mid=M_GRILLE, add_h=-0.014)
    P.w("rear", lambda x, h: rect(x, h, -0.34, 0.34, 0.615, 0.785)
        & (np.mod(h - 0.615, 0.043) < 0.02), shade=1.6, add_h=0.008)
    P.seam("rear", lambda x, h: box_line(x, h, -0.37, 0.37, 0.59, 0.81))
    P.seam("rear", lambda x, h: (np.abs(h - 0.88) < 0.004), shade=0.72)
    P.w("rear", lambda x, h: rect(x, h, -0.075, 0.075, 0.30, 0.47), mid=M_HOLE, add_h=-0.03,
        ao=0.4)
    P.w("rear", lambda x, h: rect(x, h, -0.018, 0.018, 0.30, 0.47), mid=M_PIN, add_h=-0.01)
    # scuffs along the tail's widest line, where it meets walls and pallets
    def scuff(u, h):
        return ((h > 0.66) & (h < 0.80) & (np.mod(h * 67.0 + 2.5 * np.sin(u * 23.0), 1.0) < 0.12)
                & (np.sin(u * 9.0 + h * 41.0) > 0.15))
    P.w("rear", lambda x, h: scuff(x, h) & (np.abs(x) > 0.38), shade=0.74, add_h=-0.001)
    P.w("side", lambda s, h: scuff(s, h) & (s < -1.42), shade=0.74, add_h=-0.001)
    P.w("side", lambda s, h: rect(s, h, STEP[0], STEP[1], STEP[4] - 0.03, STEP[4]), mid=M_TRIM)
    # the top: the hood's lid under the seat, the counterweight's plugs
    P.fill("top", M_PAINT)
    P.seam("top", lambda x, s: box_line(x, s, -0.49, 0.49, s0 + 0.035, s1 - 0.035))
    P.w("top", lambda x, s: rect(x, s, -0.26, 0.26, -0.74, -0.25), mid=M_TRIM, add_h=0.004)
    for xc in (-0.30, 0.30):
        P.w("top", lambda x, s, xc=xc: disc(x, s, (xc, -1.50), 0.032), mid=M_TRIM, add_h=-0.004)
    # the dash: dark, a display, a key, a stop button, a row of switches
    P.fill("dash", M_TRIM)
    P.w("dash", lambda x, v: rect(x, v, 0.13, 0.37, 0.085, 0.215), mid=M_HOLE, add_h=0.004)
    P.w("dash", lambda x, v: rect(x, v, 0.145, 0.355, 0.10, 0.20), mid=M_DISPLAY)
    P.w("dash", lambda x, v: disc(x, v, (-0.20, 0.15), 0.024), mid=M_PIN, add_h=0.004)
    P.w("dash", lambda x, v: disc(x, v, (-0.20, 0.15), 0.009), mid=M_HOLE)
    P.w("dash", lambda x, v: disc(x, v, (-0.34, 0.15), 0.03), mid=M_STOP, add_h=0.012)
    P.w("dash", lambda x, v: (np.abs(v - 0.045) < 0.012) & (np.abs(x) < 0.36)
        & (np.mod(x + 0.36, 0.06) < 0.034) & (np.abs(x) > 0.07), mid=M_HOLE, add_h=0.003)
    P.seam("dash", lambda x, v: (np.abs(v - 0.245) < 0.004))
    # the floor: tread plate, two pedals
    P.fill("floor", M_PLATE)
    P.w("floor", lambda x, s: (np.mod(x + s, 0.044) < 0.012) ^ (np.mod(x - s, 0.044) < 0.012),
        shade=1.22, add_h=0.002)
    for xa, xb in ((-0.12, -0.04), (-0.24, -0.16)):
        P.w("floor", lambda x, s, xa=xa, xb=xb: rect(x, s, xa, xb, 0.02, 0.125), mid=M_RUBBER,
            add_h=0.012)
        P.w("floor", lambda x, s, xa=xa, xb=xb: rect(x, s, xa, xb, 0.02, 0.125)
            & (np.mod(s, 0.02) < 0.008), shade=0.7, add_h=-0.003)


def paint_mast(P):
    """A mast channel's face, its rollers' greasy track down the middle; a
    leaf chain; a fork from above, scoured toward its tip; a fork bar."""
    P.fill("mast", M_MAST)
    P.w("mast", lambda u, h: (u > 0.055) & (u < 0.115), mid=M_GREASE)
    P.w("mast", lambda u, h: (u > 0.068) & (u < 0.102), mid=M_STEEL, shade=0.8)
    P.w("mast", lambda u, h: ((u < 0.012) | (u > 0.158))
        & (np.mod(h * 7.3 + 3.0 * np.sin(h * 31.0), 1.0) < 0.22), mid=M_STEEL, shade=1.15)
    P.fill("chain", M_PIN)
    P.w("chain", lambda u, h: np.mod(h, 0.026) < 0.005, mid=M_GREASE, add_h=-0.003)
    P.w("chain", lambda u, h: (np.abs(u - 0.02) < 0.003) & (np.mod(h, 0.052) < 0.026),
        mid=M_GREASE, add_h=-0.002)
    P.fill("fork", M_STEEL)
    P.w("fork", lambda s, v: (s > 0.76) & (np.abs(v) < 0.052), mid=M_BRIGHT,
        shade=0.80)
    P.w("fork", lambda s, v: (s > 1.10) & (np.abs(v) < 0.055), mid=M_BRIGHT)
    P.w("fork", lambda s, v: (np.mod(v * 150.0 + 2.0 * np.sin(s * 9.0), 1.0) < 0.3) & (s > 0.76),
        shade=0.93)
    P.fill("bar", M_MAST)
    P.w("bar", lambda x, v: (v > 0.105) & (np.mod(x + 0.54, 0.08) < 0.02), mid=M_HOLE,
        add_h=-0.01)
    P.w("bar", lambda x, v: (v > 0.10) & (np.mod(x + 0.54, 0.08) >= 0.02), mid=M_STEEL,
        shade=1.1)
    P.w("bar", lambda x, v: v < 0.012, mid=M_STEEL)


def paint_seat(P):
    P.fill("seat", M_VINYL)
    P.w("seat", lambda x, v: (np.abs(np.abs(x) - 0.15) < 0.005) | (np.mod(v, 0.115) < 0.006),
        shade=0.72, add_h=-0.005)
    P.w("seat", lambda x, v: (np.abs(x) < 0.145) & (np.mod(v, 0.115) > 0.02), shade=1.12,
        add_h=0.004)
    # the far tiers' roof: the guard's frame and slats over dark gaps
    P.fill("roof", M_HOLE)
    P.w("roof", lambda x, s: (np.abs(x) > GUARD_X[0] - 0.01) | (s > CROSS[0][0])
        | (s < CROSS[1][1]), mid=M_GUARD)
    for sc in slat_s():
        P.w("roof", lambda x, s, sc=sc: np.abs(s - sc) < SLAT_W / 2 + 0.012, mid=M_GUARD)


def paint_wheel(P, face, tread, radius, rim, studs, blocks):
    """A wheel's face: a deep-walled industrial tyre, a small dished rim with
    its nuts; and the tread, U once round, in staggered blocks."""
    c, ppm = P.c, ppm_of(face)
    x, y, wd, ht = REG[face]
    cx, cy = x + wd / 2.0, y + ht / 2.0
    sy, sx, Y_, X_ = c.field(x, x + wd, y, y + ht)
    r = np.hypot(X_ - cx, Y_ - cy) / ppm / radius          # 0..1 of the radius
    a = np.arctan2(Y_ - cy, X_ - cx)
    mid = np.full(r.shape, M_TYRE, np.uint8)
    hgt = np.zeros(r.shape, np.float32)
    shade = np.ones(r.shape, np.float32)
    lug = (r > 0.86) & (np.cos(blocks * a) > 0.1)
    hgt[lug] = 0.008
    shade[(r > 0.86) & ~lug] *= 0.76
    hgt[np.abs(r - 0.74) < 0.012] = 0.003
    shade[np.abs(r - 0.74) < 0.012] *= 1.15
    inner = r < rim
    mid[inner] = M_RIM
    hgt[(r > rim - 0.045) & inner] = 0.006
    shade[(r > rim) & (r < rim + 0.03)] *= 0.7
    na = np.mod(a + np.pi / studs, 2 * np.pi / studs) - np.pi / studs
    nuts = np.hypot(r * np.cos(na) - 0.27, r * np.sin(na)) < 0.035
    mid[nuts] = M_HUB
    hgt[nuts] = 0.01
    hub = r < 0.15
    mid[hub] = M_HUB
    hgt[hub] = 0.012
    shade[r < 0.06] *= 0.75
    c.mid[sy, sx], c.height[sy, sx], c.shade[sy, sx] = mid, hgt, shade
    P.fill(tread, M_TYRE)
    x, y, wd, ht = REG[tread]
    sy, sx, Y_, X_ = c.field(x, x + wd, y, y + ht)
    u = (X_ - x - PAD) / (wd - 2 * PAD) * blocks
    v = (Y_ - y - PAD) / (ht - 2 * PAD)
    block = (np.mod(u + np.where(v > 0.5, 0.5, 0.0), 1.0) < 0.62) & (np.abs(v - 0.5) > 0.05)
    c.height[sy, sx] = np.where(block, 0.008, 0.0)
    c.shade[sy, sx] = np.where(block, 1.0, 0.70)


def paint_far(P):
    """The far tier's foot from the side: the tyres, the frame between them,
    the counterweight's skirt, shadow under them."""
    reg = "far_side"
    P.fill(reg, M_HOLE)
    P.w(reg, lambda s, h: (h > BELLY) & (s > HOOD[0]) & (s < NOSE), mid=M_FRAME)
    P.w(reg, lambda s, h: (h > HOOD[3]) & (s > HOOD[0]) & (s < HOOD[1]), mid=M_GUARD)
    P.w(reg, lambda s, h: (h > 0.50) & (s <= HOOD[0]), mid=M_GUARD)
    for sa, rad, rim in ((AXLE_R, R_R, RIM_R), (AXLE_F, R_F, RIM_F)):
        d = lambda s, h, sa=sa, rad=rad: np.hypot(s - sa, h - rad)   # noqa: E731
        P.w(reg, lambda s, h, d=d, rad=rad: d(s, h) < rad, mid=M_TYRE)
        P.w(reg, lambda s, h, d=d, rad=rad, rim=rim: d(s, h) < rim * rad, mid=M_RIM)


FLAT = (("paint", M_PAINT), ("far_paint", M_PAINT), ("dark", M_FRAME), ("guard", M_GUARD),
        ("mastp", M_MAST), ("steel", M_STEEL), ("bright", M_BRIGHT), ("rubber", M_RUBBER),
        ("vinyl", M_VINYL), ("chrome", M_CHROME), ("housing", M_HOUSING), ("hole", M_HOLE),
        ("trim", M_TRIM), ("lens_red", M_RED), ("lens_amber", M_AMBER),
        ("lens_white", M_WHITE))


def paint_all(c):
    P = Painter(c)
    paint_body(P)
    paint_mast(P)
    paint_seat(P)
    paint_wheel(P, "wheel_f", "tread_f", R_F, RIM_F, 6, 22)
    paint_wheel(P, "wheel_r", "tread_r", R_R, RIM_R, 5, 18)
    paint_far(P)
    for name, mid in FLAT:
        P.fill(name, mid)
    # the far tiers' paint stands for panels with their seams and trim
    x, y, wd, ht = REG["far_paint"]
    sy, sx, _Y, _X = c.field(x, x + wd, y, y + ht)
    c.shade[sy, sx] = 0.95
    return P


def weather(c):
    """A truck in daily use on a works yard: grey dust thin on the paint and
    thicker toward the ground, on the tyres and the floor; the forks and the
    lenses stay clean. The painted panels stay neutral grey."""
    import weathering
    w = weathering.Weather(c, clean=tuple(LENSES) + (M_BRIGHT, M_DISPLAY),
                           steel=(M_PAINT, M_STEEL, M_BRIGHT, M_CHROME, M_PIN, M_RIM, M_PLATE),
                           coal_dust=DUST)
    w.grime(0.02)

    def dust(reg, base, vary, foot=0.0, fall=40.0, ids=None):
        x, y, wd, h = REG[reg]
        w.coal(x, x + wd, y, y + h, lambda Y_, X_, nz: (base + vary * nz("blotch")
               + foot * np.exp(-(Y_ - y) / fall)) * (0.75 + 0.5 * nz("big")), ids, dark=0.0)
    for reg in ("side", "rear"):
        dust(reg, 0.012, 0.025, 0.07, 46.0, (M_PAINT,))
        dust(reg, 0.08, 0.10, 0.10, 46.0, (M_TRIM, M_GRILLE, M_HOLE, M_PIN))
    for reg in ("top", "paint", "far_paint"):
        dust(reg, 0.02, 0.03, 0.0, 30.0, (M_PAINT,))
    dust("top", 0.10, 0.10, 0.0, 30.0, (M_TRIM,))
    dust("floor", 0.26, 0.30)
    dust("dash", 0.06, 0.08)
    dust("seat", 0.05, 0.08)
    dust("mast", 0.05, 0.08, 0.20, 40.0)
    dust("bar", 0.06, 0.08)
    dust("fork", 0.05, 0.10, 0.0, 30.0, (M_STEEL,))
    for reg in ("wheel_f", "wheel_r"):
        dust(reg, 0.16, 0.18)
    for reg in ("tread_f", "tread_r"):
        dust(reg, 0.26, 0.20)
    dust("far_side", 0.16, 0.08)
    dust("roof", 0.06, 0.06)
    for reg, amt in (("dark", 0.14), ("guard", 0.06), ("mastp", 0.06), ("steel", 0.10),
                     ("rubber", 0.16), ("vinyl", 0.05), ("housing", 0.08), ("hole", 0.08),
                     ("trim", 0.08), ("chrome", 0.02)):
        dust(reg, amt, 0.5 * amt)
    return w


def export(ss=atlas.SS):
    problems = check_regions()
    if problems:
        raise SystemExit("\n".join(problems))
    out_dir = os.path.join(HERE, "export")
    os.makedirs(out_dir, exist_ok=True)
    c = atlas.Canvas(size=ATLAS, ss=ss, ppm=96.0)
    paint_all(c)
    weather(c)
    c.pad()
    cav = atlas.cavity(c, radius_px=1.5, depth_m=0.006)
    lut = np.zeros((256, 3), np.float32)
    for mid, col in BASE.items():
        lut[mid] = col
    path = os.path.join(out_dir, ASSET)
    return [atlas.save(atlas.orm(c, SURFACE, 0.03 * atlas.noise(c, 31, 12.0), 0.5 * cav),
                       path + "_orm.png"),
            atlas.save(atlas.normal_map(c), path + "_normal.png"),
            atlas.save(atlas.emission_colours(c, {m: vi.LENS_LIT[w] for m, w in LENSES.items()}),
                       path + "_emission.png"),
            atlas.save(atlas.albedo(c, lut, grime=0.25 * cav), path + "_albedo_plain.png"),
            vi.save_glass_texels(np.zeros((ATLAS, ATLAS), bool),
                                 os.path.join(HERE, vi.GLASS_TEXELS))]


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
