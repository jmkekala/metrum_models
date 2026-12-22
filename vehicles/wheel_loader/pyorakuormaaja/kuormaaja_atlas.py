# SPDX-License-Identifier: GPL-3.0-or-later

"""pyorakuormaaja's shape numbers, atlas layout and texture generator.

    python3 kuormaaja_atlas.py export

The loader's side view is written in (s, h): s metres forward of the origin
(the build frame's y is -s), h metres up. The numbers the pictures are drawn
from are here beside them; build.py reads both.

Writes export/pyorakuormaaja_{albedo_plain,orm,normal,emission}.png and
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
import timber_unit as TU  # noqa: E402  (its Painter; build.py uses its solids)
import vehicle_ids as vi  # noqa: E402

ASSET = "pyorakuormaaja"
ATLAS = 1024
PAD = 2.0
G = 0.002                              # the gap that keeps solids apart

# ================================================================ the shape
REAR, TIP = -4.49, 4.49                # the counterweight's tail, the bucket's edge
AXLE_R, AXLE_F = -2.44, 0.76
JOINT_S = (AXLE_R + AXLE_F) / 2.0      # the bend's axis, midway between the axles
R_WHEEL, W_WHEEL, X_WHEEL = 0.81, 0.60, 1.035
RIM = 0.47                             # the rim's radius over the tyre's
HW = 1.70                              # the bucket's half width
PIVOT = (0.25, 2.35)                   # the arms' pivot on the front frame's tower
PIN = (1.98, 0.45)                     # the bucket's pin at the arms' tip
KNEE = (1.30, 1.45)
ARM_X = (0.56, 0.68)                   # an arm plate's faces
CHEEK_X = (0.40, 0.54)                 # a tower plate's faces
CHEEK_R = 0.48                         # its round top, about the pivot
LIFT = (0.0, 85.0)                     # the arms' joint, degrees, raising positive
TILT = (-120.0, 40.0)                  # the bucket's: dumping negative, curling positive
BEND = 40.0
# the linkage, all of it drawn with the arms
RAM_BASE = (0.36, -100.0)              # a lift ram's foot: radius and direction from the pivot
RAM_LUG = (1.15, 1.20)                 # its eye under the knee
TILT_BASE = (0.21, 40.0)               # the tilt ram's foot, likewise
CROSS = (1.22, 1.52)                   # the cross tube between the arms
CRANK_C, CRANK_T, CRANK_D = (1.36, 1.82), (1.22, 2.40), (1.56, 1.36)
LINK_END = (0.08, 105.0)               # the bucket link's end: radius and direction from the pin
EAR_R = 0.15                           # a hinge ear's round end, about the pin
# the bucket's outer skin from the edge round the back to the spill guard's top
BUCKET = ((4.49, 0.02), (2.50, 0.02), (2.28, 0.20), (2.28, 0.75), (2.40, 1.15),
          (2.58, 1.55), (2.78, 1.85), (2.98, 2.20))
BUCKET_T = 0.04
GUARD_FROM = 6                         # the skin point the spill guard starts at
BUCKET_SIDE = BUCKET + ((3.10, 2.18), (3.30, 1.72), (4.49, 0.10))
# the cab: (h, half width, front s, rear s) rings; posts between the panes
CAB = ((1.64, 0.78, -0.95, -2.35), (1.90, 0.78, -0.95, -2.35),
       (3.14, 0.72, -1.02, -2.33), (3.20, 0.72, -1.02, -2.33))
POST, FPOST = 0.11, 0.10
ROOF = (3.202, 3.38)
DOOR_S = (-2.26, -1.04)                # the left door's shut lines
# the hood: (s, top h) stations; its foot, half widths at the foot and the top
HOOD = ((-2.37, 2.50), (-3.60, 2.32), (-4.20, 2.10))
HOOD_Z0, HOOD_W, HOOD_WT, HOOD_SHOULDER = 1.252, 0.70, 0.54, 0.28
CHASSIS = (-3.738, -1.20, 0.55, 0.50, 1.25)     # s from, to, half width, h from, to
COUNTER = (0.70, 1.248)
FRAME = (-0.42, 1.42, 0.50, 0.55, 1.25)
FENDER_X = (0.80, 1.36)
FENDER_Z = (1.66, 1.72)


def polar(c, r, deg):
    a = math.radians(deg)
    return (c[0] + r * math.cos(a), c[1] + r * math.sin(a))


def skin_lengths(pts=BUCKET):
    out = [0.0]
    for a, b in zip(pts, pts[1:]):
        out.append(out[-1] + math.hypot(b[0] - a[0], b[1] - a[1]))
    return out


# ================================================================ regions
SCALE = 1.40                           # every picture's density over its base
# name: (u from, to, v from, to in metres, base texels per metre)
PICTURES = {
    "hood_side": (-4.30, -2.35, 1.24, 2.56, 80), "hood_top": (-0.80, 0.80, -4.30, -2.35, 64),
    "hood_rear": (-0.80, 0.80, 1.24, 2.30, 80),
    "cab_side_l": (-2.40, -0.90, 1.54, 3.22, 96), "cab_side_r": (-2.40, -0.90, 1.54, 3.22, 96),
    "cab_front": (-0.80, 0.80, 1.54, 3.22, 96), "cab_rear": (-0.80, 0.80, 1.54, 3.22, 96),
    "arm_side": (0.02, 2.16, 0.28, 2.58, 60),
    "rear_side": (-4.52, -0.60, 0.40, 1.80, 52), "front_side": (-0.46, 1.46, 0.40, 2.88, 52),
    "bucket_out": (-1.67, 1.67, 0.0, 4.50, 44), "bucket_in": (-1.67, 1.67, 0.0, 4.50, 44),
    "bucket_side": (2.20, 4.52, 0.0, 2.24, 56),
    "wheel": (-R_WHEEL, R_WHEEL, -R_WHEEL, R_WHEEL, 92),
    "far_side": (-4.52, 1.62, 0.0, 1.30, 28),
}
TREAD_PX = (300, 48)                   # U once round the tyre, V across it
PANES = {"glass_ws": (104, 100), "glass_side": (96, 100), "glass_rear": (104, 100)}
PATCHES = ("paint", "dark", "steel", "rubber", "chrome", "roof", "housing", "hole",
           "lens_red", "lens_amber", "lens_white", "far_glass", "far_paint")
PATCH_PX = 28


def _sizes():
    out = {}
    for name, (u0, u1, v0, v1, ppm) in PICTURES.items():
        p = ppm * (1.0 if name == "far_side" else SCALE)
        out[name] = (int(math.ceil((u1 - u0) * p + 2 * PAD)), int(math.ceil((v1 - v0) * p + 2 * PAD)))
    out["tread"] = TREAD_PX
    out.update(PANES)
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


REG = shelves(_sizes())


def ppm_of(reg):
    return PICTURES[reg][4] * (1.0 if reg == "far_side" else SCALE)


def at(reg, u, v):
    """Atlas pixels of the point (u, v) metres of picture *reg*."""
    x, y, _w, _h = REG[reg]
    u0, _u1, v0, _v1, _p = PICTURES[reg]
    p = ppm_of(reg)
    return (x + PAD + (u - u0) * p, y + PAD + (v - v0) * p)


def check_regions():
    return atlas.region_problems(REG, ATLAS, edge=2, gap=4)


# ================================================================ materials
(M_PAINT, M_FRAME, M_STEEL, M_BRIGHT, M_RUBBER, M_TYRE, M_RIM, M_HUB, M_CHROME, M_ROOF,
 M_HOUSING, M_HOLE, M_SEAL, M_GRILLE, M_PIN, M_FARGLASS, M_TRIM) = range(1, 18)
M_GLASS, M_RED, M_AMBER, M_WHITE = 100, 110, 111, 112
GREY = TU.GREY                         # the painted panels' base, 0.76 linear
PEAT = (113, 88, 66)                   # peat dust and splash
BASE = {
    M_PAINT: (GREY, GREY, GREY), M_FRAME: (62, 64, 66), M_STEEL: (92, 90, 86),
    M_BRIGHT: (150, 150, 146), M_RUBBER: (30, 30, 31), M_TYRE: (40, 40, 41),
    M_RIM: (158, 158, 152), M_HUB: (70, 71, 72), M_CHROME: (176, 180, 184),
    M_ROOF: (74, 76, 79), M_HOUSING: (48, 49, 51), M_HOLE: (24, 24, 25),
    M_SEAL: (22, 22, 23), M_GRILLE: (34, 35, 37), M_PIN: (84, 86, 88),
    M_FARGLASS: (50, 54, 58), M_TRIM: (44, 45, 47), M_GLASS: (54, 58, 62),
    M_RED: vi.LENS_UNLIT["red"], M_AMBER: vi.LENS_UNLIT["amber"],
    M_WHITE: vi.LENS_UNLIT["white"],
}
SURFACE = {  # roughness, metallic
    M_PAINT: (0.40, 0.0), M_FRAME: (0.58, 0.0), M_STEEL: (0.50, 0.75), M_BRIGHT: (0.34, 1.0),
    M_RUBBER: (0.86, 0.0), M_TYRE: (0.90, 0.0), M_RIM: (0.46, 0.0), M_HUB: (0.52, 0.5),
    M_CHROME: (0.22, 1.0), M_ROOF: (0.55, 0.0), M_HOUSING: (0.55, 0.0), M_HOLE: (0.9, 0.0),
    M_SEAL: (0.8, 0.0), M_GRILLE: (0.6, 0.0), M_PIN: (0.45, 0.8), M_FARGLASS: (0.2, 0.0),
    M_TRIM: (0.62, 0.0), M_GLASS: (0.08, 0.0), M_RED: (0.12, 0.0), M_AMBER: (0.12, 0.0),
    M_WHITE: (0.12, 0.0),
}
LENSES = {M_RED: "red", M_AMBER: "amber", M_WHITE: "white"}
GLASS_FALL = (0.80, 1.10)              # a pane's foot .. head
CABIN_LEVEL = 0.25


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


def box_line(u, v, u0, u1, v0, v1, w=0.012):
    """The outline of a rectangle, *w* wide."""
    out = (u > u0 - w / 2) & (u < u1 + w / 2) & (v > v0 - w / 2) & (v < v1 + w / 2)
    return out & ~((u > u0 + w / 2) & (u < u1 - w / 2) & (v > v0 + w / 2) & (v < v1 - w / 2))


def disc(u, v, c, r):
    return np.hypot(u - c[0], v - c[1]) < r


def side_pane(s, h, grow=0.0):
    """The cab's side pane in the side view, grown by *grow*."""
    (h0, _w0, f0, r0), (h1, _w1, f1, r1) = CAB[1], CAB[2]
    t = (h - h0) / (h1 - h0)
    return ((h > h0 - grow) & (h < h1 + grow) & (s < f0 + (f1 - f0) * t - POST + grow)
            & (s > r0 + (r1 - r0) * t + POST - grow))


def cross_pane(x, h, grow=0.0):
    """The windscreen and the rear pane, from the front or the back."""
    (h0, w0, _f0, _r0), (h1, w1, _f1, _r1) = CAB[1], CAB[2]
    t = (h - h0) / (h1 - h0)
    return (h > h0 - grow) & (h < h1 + grow) & (np.abs(x) < w0 + (w1 - w0) * t - FPOST + grow)


def paint_body(P):
    # the hood's side: louvres, a service door, the foot's seam
    P.fill("hood_side", M_PAINT)
    P.w("hood_side", lambda s, h: (s > -3.98) & (s < -3.28) & (h > 1.50) & (h < 2.02)
        & (np.mod(h - 1.50, 0.075) < 0.04), mid=M_HOLE, add_h=-0.012, ao=0.5)
    P.seam("hood_side", lambda s, h: box_line(s, h, -4.03, -3.23, 1.44, 2.08))
    P.seam("hood_side", lambda s, h: box_line(s, h, -3.12, -2.47, 1.40, 2.26))
    P.w("hood_side", lambda s, h: (np.abs(s + 3.05) < 0.035) & (np.abs(h - 1.82) < 0.02),
        mid=M_TRIM, add_h=0.006)
    P.seam("hood_side", lambda s, h: np.abs(h - 1.34) < 0.006)
    # its top: two joints across, the stack's and the intake's collars
    P.fill("hood_top", M_PAINT)
    for sj in (-3.15, -3.75):
        P.seam("hood_top", lambda x, s, sj=sj: np.abs(s - sj) < 0.006)
    for c in ((-0.34, -2.78), (0.34, -2.78)):
        P.w("hood_top", lambda x, s, c=c: disc(x, s, c, 0.13), mid=M_TRIM, add_h=0.004)
    # its rear: the radiator grille in a frame
    P.fill("hood_rear", M_PAINT)
    P.w("hood_rear", lambda x, h: (np.abs(x) < 0.60) & (h > 1.36) & (h < 2.04), mid=M_GRILLE,
        add_h=-0.01)
    P.w("hood_rear", lambda x, h: (np.abs(x) < 0.56) & (h > 1.40) & (h < 2.00)
        & (np.mod(h - 1.40, 0.075) < 0.035), shade=1.7, add_h=0.008)
    P.seam("hood_rear", lambda x, h: box_line(x, h, -0.62, 0.62, 1.34, 2.06))


def paint_cab(P):
    h0, hr = CAB[0][0], CAB[3][0]
    for reg in ("cab_side_l", "cab_side_r"):
        P.fill(reg, M_PAINT)
        P.w(reg, lambda s, h: h < h0 + 0.07, mid=M_TRIM)
        P.w(reg, lambda s, h: side_pane(s, h, 0.035), mid=M_SEAL, add_h=0.002)
        P.seam(reg, lambda s, h: np.abs(h - CAB[2][0] - 0.03) < 0.005)
    # the left side is the door, shut lines between the posts; a handle and a grab rail
    a, b = DOOR_S
    P.seam("cab_side_l", lambda s, h: box_line(s, h, a, b, h0 + 0.10, CAB[2][0] + 0.045, 0.014))
    P.w("cab_side_l", lambda s, h: (s > a + 0.05) & (s < a + 0.19) & (np.abs(h - 1.78) < 0.02),
        mid=M_TRIM, add_h=0.012)
    P.w("cab_side_l", lambda s, h: (np.abs(s - b - 0.05) < 0.014) & (h > 2.0) & (h < 2.9),
        mid=M_TRIM, add_h=0.02)
    P.seam("cab_side_r", lambda s, h: box_line(s, h, -2.20, -1.10, h0 + 0.12, 1.84))
    for reg in ("cab_front", "cab_rear"):
        P.fill(reg, M_PAINT)
        P.w(reg, lambda x, h: h < h0 + 0.07, mid=M_TRIM)
        P.w(reg, lambda x, h: cross_pane(x, h, 0.035), mid=M_SEAL, add_h=0.002)
        P.seam(reg, lambda x, h: np.abs(h - CAB[2][0] - 0.03) < 0.005)
    P.w("cab_front", lambda x, h: (np.abs(h - 1.845) < 0.012)
        & (((x > -0.55) & (x < -0.05)) | ((x > 0.10) & (x < 0.60))), mid=M_SEAL, add_h=0.01)
    P.w("cab_rear", lambda x, h: (np.abs(x) < 0.40) & (h > 1.62) & (h < 1.84)
        & (np.mod(h - 1.62, 0.05) < 0.025), mid=M_HOLE, add_h=-0.008, ao=0.6)
    for reg in PANES:
        P.fill(reg, M_GLASS)
        x, y, wd, ht = REG[reg]
        sy, sx, Y_, _X = P.c.field(x, x + wd, y, y + ht)
        t = np.clip((Y_ - y - PAD) / max(ht - 2 * PAD, 1), 0, 1) ** 0.8
        P.c.shade[sy, sx] = GLASS_FALL[0] + (GLASS_FALL[1] - GLASS_FALL[0]) * t


def paint_arms(P):
    """An arm plate from the side, lowered: pins at the pivot, the knee's
    cross tube, the ram's eye and the bucket's pin; worn edges."""
    P.fill("arm_side", M_PAINT)
    for c, r in ((PIVOT, 0.085), (PIN, 0.07), (RAM_LUG, 0.05), (CROSS, 0.06)):
        P.w("arm_side", lambda s, h, c=c, r=r: disc(s, h, c, r + 0.03), mid=M_TRIM, add_h=0.006)
        P.w("arm_side", lambda s, h, c=c, r=r: disc(s, h, c, r), mid=M_PIN, add_h=0.012)
    # the frames' sides: dark machine grey, plates and bolts
    P.fill("rear_side", M_FRAME)
    P.seam("rear_side", lambda s, h: np.abs(h - 0.98) < 0.006, shade=0.75)
    P.w("rear_side", lambda s, h: (np.abs(h - 1.12) < 0.016) & (np.mod(s, 0.22) < 0.032)
        & (s > CHASSIS[0]) & (s < CHASSIS[1]), mid=M_PIN, add_h=0.006)
    P.w("rear_side", lambda s, h: (s < CHASSIS[0]) & (np.abs(h - 0.97) < 0.045) & (s > -4.3),
        shade=0.8, add_h=-0.006)
    # the front frame's side, and over it the tower's plate, painted
    P.fill("front_side", M_FRAME)
    P.w("front_side", lambda s, h: h > 1.256, mid=M_PAINT)
    P.w("front_side", lambda s, h: disc(s, h, PIVOT, 0.19), mid=M_TRIM, add_h=0.006)
    P.w("front_side", lambda s, h: disc(s, h, PIVOT, 0.15), mid=M_PIN, add_h=0.008)
    P.w("front_side", lambda s, h: disc(s, h, PIVOT, 0.07), mid=M_TRIM, add_h=0.012)
    P.seam("front_side", lambda s, h: np.abs(h - 1.25) < 0.006, shade=0.75)
    P.w("front_side", lambda s, h: (np.abs(h - 0.92) < 0.016) & (np.mod(s, 0.22) < 0.032)
        & (h < 1.2), mid=M_PIN, add_h=0.006)


def paint_bucket(P):
    """The bucket's skin unrolled from its edge (v = 0) round the back to the
    spill guard's top, outside and inside; and a side plate."""
    lens = skin_lengths()
    v_guard, v_top = lens[GUARD_FROM], lens[-1]
    for reg in ("bucket_out", "bucket_in"):
        P.fill(reg, M_STEEL)
        # the cutting edge: a bolted wear strip, polished at the lip
        P.w(reg, lambda x, v: v < 0.22, mid=M_BRIGHT, add_h=0.008)
        P.w(reg, lambda x, v: v < 0.22, shade=0.86)
        P.w(reg, lambda x, v: v < 0.045, shade=1.25)
        P.seam(reg, lambda x, v: np.abs(v - 0.225) < 0.006, shade=0.7)
        # the spill guard: an expanded-metal screen in a frame, painted shut
        P.w(reg, lambda x, v: (v > v_guard + 0.05) & (v < v_top - 0.05) & (np.abs(x) < 1.60)
            & (np.abs(np.mod(x + (v - v_guard), 0.11) - 0.055) > 0.018)
            & (np.abs(np.mod(x - (v - v_guard), 0.11) - 0.055) > 0.018),
            mid=M_HOLE, add_h=-0.01, ao=0.6)
        P.seam(reg, lambda x, v: np.abs(v - v_guard) < 0.008, shade=0.7)
    # outside: wear ribs under the floor, a stiffener across the back
    for xr in (-1.25, -0.62, 0.0, 0.62, 1.25):
        P.w("bucket_out", lambda x, v, xr=xr: (np.abs(x - xr) < 0.05) & (v > 0.26) & (v < lens[1]),
            mid=M_BRIGHT, shade=0.8, add_h=0.012)
    P.w("bucket_out", lambda x, v: np.abs(v - lens[4]) < 0.05, shade=0.85, add_h=0.02)
    # inside: scoured bright where the load slides, toward the edge
    P.w("bucket_in", lambda x, v: (v > 0.22) & (v < lens[1] - 0.1), shade=1.12)
    P.fill("bucket_side", M_STEEL)
    (s1, h1), (s2, h2) = BUCKET_SIDE[-2], BUCKET_SIDE[-1]
    P.w("bucket_side", lambda s, h: np.abs((s - s1) * (h2 - h1) - (h - h1) * (s2 - s1))
        / math.hypot(s2 - s1, h2 - h1) < 0.09, mid=M_BRIGHT, shade=0.85, add_h=0.008)
    P.w("bucket_side", lambda s, h: h < 0.12, mid=M_BRIGHT, shade=0.85, add_h=0.008)
    P.seam("bucket_side", lambda s, h: np.abs(h - 1.0 - 0.35 * (s - 2.4)) < 0.007, shade=0.75)


def paint_wheel(P):
    """A wheel's face: the tyre's wall with its shoulder lugs, the rim and the
    hub; and the tread, U once round, staggered blocks."""
    c, ppm = P.c, ppm_of("wheel")
    x, y, wd, ht = REG["wheel"]
    cx, cy = x + wd / 2.0, y + ht / 2.0
    sy, sx, Y_, X_ = c.field(x, x + wd, y, y + ht)
    r = np.hypot(X_ - cx, Y_ - cy) / ppm
    a = np.arctan2(Y_ - cy, X_ - cx)
    rr = RIM * R_WHEEL
    mid = np.full(r.shape, M_TYRE, np.uint8)
    hgt = np.zeros(r.shape, np.float32)
    shade = np.ones(r.shape, np.float32)
    lug = (r > 0.66) & (np.cos(26 * a + 4.0 * (r - 0.66)) > 0.15)
    hgt[lug] = 0.014
    shade[(r > 0.66) & ~lug] *= 0.78
    hgt[np.abs(r - 0.56) < 0.012] = 0.003
    rim = r < rr
    mid[rim] = M_RIM
    hgt[(r > rr - 0.03) & rim] = 0.006
    shade[(r > rr) & (r < rr + 0.02)] *= 0.7
    na = np.mod(a + np.pi / 16, 2 * np.pi / 16) - np.pi / 16
    studs = np.hypot(r * np.cos(na) - 0.285, r * np.sin(na)) < 0.02
    mid[studs] = M_HUB
    hgt[studs] = 0.01
    hub = r < 0.19
    mid[hub] = M_HUB
    hgt[hub] = 0.01
    nb = np.mod(a + np.pi / 12, 2 * np.pi / 12) - np.pi / 12
    bolts = np.hypot(r * np.cos(nb) - 0.145, r * np.sin(nb)) < 0.014
    shade[bolts] *= 1.5
    shade[r < 0.075] *= 0.75
    c.mid[sy, sx], c.height[sy, sx], c.shade[sy, sx] = mid, hgt, shade
    P.fill("tread", M_TYRE)
    x, y, wd, ht = REG["tread"]
    sy, sx, Y_, X_ = c.field(x, x + wd, y, y + ht)
    u = (X_ - x - PAD) / (wd - 2 * PAD) * 26.0           # 26 blocks round
    v = (Y_ - y - PAD) / (ht - 2 * PAD)
    block = (np.mod(u + np.where(v > 0.5, 0.5, 0.0) + 0.6 * np.abs(v - 0.5), 1.0) < 0.6) \
        & (np.abs(v - 0.5) > 0.03)
    c.height[sy, sx] = np.where(block, 0.02, 0.0)
    c.shade[sy, sx] = np.where(block, 1.0, 0.68)


def paint_far(P):
    """The far tier's undercarriage from the side: the tyres, the frames
    between them, shadow under them."""
    reg = "far_side"
    P.fill(reg, M_HOLE)
    P.w(reg, lambda s, h: (h > 0.50) & (h < 1.25) & (s > CHASSIS[0]) & (s < FRAME[1]), mid=M_FRAME)
    P.w(reg, lambda s, h: (h > COUNTER[0]) & (s <= CHASSIS[0]), mid=M_FRAME)
    for sa in (AXLE_R, AXLE_F):
        d = lambda s, h, sa=sa: np.hypot(s - sa, h - R_WHEEL)   # noqa: E731
        P.w(reg, lambda s, h, d=d: d(s, h) < R_WHEEL, mid=M_TYRE)
        P.w(reg, lambda s, h, d=d: d(s, h) < RIM * R_WHEEL, mid=M_RIM)
        P.w(reg, lambda s, h, d=d: d(s, h) < 0.19, mid=M_HUB)


def paint_all(c):
    P = Painter(c)
    paint_body(P)
    paint_cab(P)
    paint_arms(P)
    paint_bucket(P)
    paint_wheel(P)
    paint_far(P)
    for name, mid in (("paint", M_PAINT), ("dark", M_FRAME), ("steel", M_STEEL),
                      ("rubber", M_RUBBER), ("chrome", M_CHROME), ("roof", M_ROOF),
                      ("housing", M_HOUSING), ("hole", M_HOLE), ("lens_red", M_RED),
                      ("lens_amber", M_AMBER), ("lens_white", M_WHITE),
                      ("far_glass", M_FARGLASS), ("far_paint", M_PAINT)):
        P.fill(name, mid)
    # the far tiers' paint stands for panels with their seams and trim
    x, y, wd, ht = REG["far_paint"]
    sy, sx, _Y, _X = c.field(x, x + wd, y, y + ht)
    c.shade[sy, sx] = 0.93
    return P


def weather(c):
    """A used machine of a peat works: brown peat dust and splash, thick in
    the bucket, on the tyres and the frames' feet, a thin film on the paint
    (the painted panels stay neutral grey). Glass and lenses stay clean."""
    import weathering
    w = weathering.Weather(c, clean=(M_GLASS,) + tuple(LENSES),
                           steel=(M_PAINT, M_STEEL, M_BRIGHT, M_CHROME, M_PIN, M_RIM),
                           coal_dust=PEAT)
    w.grime(0.02)

    def dust(reg, base, vary, foot=0.0, fall=40.0, ids=None):
        x, y, wd, h = REG[reg]
        w.coal(x, x + wd, y, y + h, lambda Y_, X_, nz: (base + vary * nz("blotch")
               + foot * np.exp(-(Y_ - y) / fall)) * (0.75 + 0.5 * nz("big")), ids, dark=0.0)
    for reg in ("hood_side", "cab_side_l", "cab_side_r", "cab_front", "cab_rear", "hood_rear"):
        dust(reg, 0.015, 0.03, 0.05, 30.0, (M_PAINT,))
        dust(reg, 0.10, 0.12, 0.0, 30.0, (M_TRIM, M_GRILLE, M_HOLE, M_SEAL))
    for reg in ("hood_top", "paint", "far_paint"):
        dust(reg, 0.03, 0.03, 0.0, 30.0, (M_PAINT,))
    dust("arm_side", 0.03, 0.04)
    dust("rear_side", 0.16, 0.20, 0.45, 26.0)
    dust("front_side", 0.16, 0.20, 0.45, 26.0, (M_FRAME, M_PIN, M_TRIM))
    dust("front_side", 0.03, 0.04, 0.0, 30.0, (M_PAINT,))
    dust("bucket_out", 0.18, 0.26)
    dust("bucket_in", 0.42, 0.40)
    dust("bucket_side", 0.20, 0.25, 0.25, 30.0)
    dust("wheel", 0.22, 0.22)
    dust("tread", 0.34, 0.22)
    dust("far_side", 0.25, 0.10)
    for reg, amt in (("dark", 0.22), ("steel", 0.25), ("rubber", 0.24), ("roof", 0.10),
                     ("housing", 0.10), ("hole", 0.10), ("chrome", 0.03), ("far_glass", 0.04)):
        dust(reg, amt, 0.5 * amt)
    return w


def lit_cabin(path, mask_path):
    """The dim, neutral lit cabin on the glass texels of the emission (rows
    as the PNG's, turned V up for glazing and back)."""
    import glazing
    from PIL import Image
    em = np.flipud(np.asarray(Image.open(path).convert("RGB"), np.float32))
    mask = np.flipud(vi.load_glass_texels(mask_path))
    cabin = glazing.night_rooms(mask, np.where(mask[..., None], 255.0, 0.0)) * CABIN_LEVEL
    return atlas.save(np.where(mask[..., None], cabin, em), path)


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
    mask = atlas.coverage(c, [M_GLASS]) >= 0.5
    path = os.path.join(out_dir, ASSET)
    out = [atlas.save(atlas.orm(c, SURFACE, 0.03 * atlas.noise(c, 31, 12.0), 0.5 * cav),
                      path + "_orm.png"),
           atlas.save(atlas.normal_map(c, flat_ids=(M_GLASS,)), path + "_normal.png"),
           atlas.save(atlas.emission_colours(c, {m: vi.LENS_LIT[w] for m, w in LENSES.items()}),
                      path + "_emission.png"),
           atlas.save(atlas.albedo(c, lut, grime=0.25 * cav), path + "_albedo_plain.png"),
           vi.save_glass_texels(mask, os.path.join(HERE, vi.GLASS_TEXELS))]
    lit_cabin(path + "_emission.png", out[-1])
    return out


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
