# SPDX-License-Identifier: GPL-3.0-or-later

"""The timber combination's shared half (CLAUDE.md, The timber combination):
what the truck, the dolly and the trailer body have in common.

One atlas sheet, painted once and written into each towed unit's export/
under that unit's name; the truck paints the same regions and its cab in the
block the sheet leaves free (FREE):

    python3 scripts/timber_unit.py export        # the dolly's and the trailer's PNGs

    import timber_unit as TU                     # a truck's own generator
    TU.export(HERE, ASSET, extra=paint_cab, base={...}, surface={...}, emit={...},
              glass=(M_GLASS,), albedo_post=vehicle_glass)

For a build.py, inside Blender, closed solids with their UVs and ids. Every
solid is collected as a Solid and emitted outward by its signed volume, into
one vehicle_build.Builder a piece; solids keep G apart and share no vertex:

    B = TU.new()
    TU.box(lo, hi, TU.PAINT).emit(B)             # K kinds: PAINT, DARK, GALV, ...
    TU.loft([ring0, ring1], TU.DARK).emit(B)     # a beam, a prism, a cylinder
    TU.frame_rail(B, x0, x1, y0, y1, z0, z1)     # a painted rail, the frame picture on its sides
    TU.bogie(B, pieces, level, axle_ys, first_part=1)   # twin wheels (parts on LOD0/1),
                                                 # axles, round mudguards
    TU.bunk(B, y, level)                         # a bunk with its pair of stanchions
    TU.spike(B, y, sgn)                          # LOD3's stanchion
    TU.lens_box(B, x0, x1, y0, y1, z0, z1, band, cells, TU.HOUSING)   # a rear lamp
                                                 # housing, a bar with its plate
    TU.rear_cells(sgn)                           # the cluster's cells: marker, indicator,
                                                 # tail and brake, reverse
    TU.marker(B, x, y, z, sgn, level)            # an amber side marker
    load = TU.Bundle(y0, y1, flip=False)         # one bundle of logs between y0 and y1
    load.build(B, level)                         # LOD0..LOD2, into the load piece's builder
    TU.far_load(B, y0, y1)                       # LOD3: one box, the far pictures (FAR_RUNS,
                                                 # FAR_POSTS: both bundles and their posts)
    TU.cargo(y0, y1)                             # the sidecar's space between the stanchions
    TU.check_solids(B, "what")                   # closed, wound one way, no shared vertex,
                                                 # outward by signed volume

The logs are one packed cross-section (section(): discs settled between the
stanchions under an uneven, heaped top), painted as sawn ends, bark from the
side and bark from above, and built from the same list: a core prism under a
skyline, the top logs, the logs against the stanchions (LOD0) and some proud
ends as prisms whose caps take their own discs from the end picture. LOAD_Z0, LOAD_HW, BUNK_* and STANCHION_TOP
place it on any unit's bunks.

numpy only at import; the solids run inside Blender (vehicle_build), the
painting in a system Python with scipy and Pillow.
"""

import math
import os
import sys

import numpy as np

SCRIPTS = os.path.dirname(os.path.abspath(__file__))
if SCRIPTS not in sys.path:
    sys.path.insert(0, SCRIPTS)
import atlas  # noqa: E402
import roundwood as RW  # noqa: E402
import vehicle_ids as vi  # noqa: E402

try:
    import vehicle_build as VB
except ImportError:                    # outside Blender: the painting half only
    VB = None

ROOT = os.path.dirname(SCRIPTS)
UNITS = {"puutavara_etuteli": "vehicles/timber_dolly/puutavara_etuteli",
         "puutavara_peravaunu": "vehicles/timber_trailer/puutavara_peravaunu"}

ATLAS = 1024
PPM = 64.0
PAD = 2.0
G = 0.002                              # the gap that keeps solids apart

# ---------------------------------------------------------------- running gear
R_WHEEL = 0.50
TWIN_W = 0.60                          # a twin pair: two 0.27 m tyres and the gap
WHEEL_X = 0.95                         # a twin pair's centre; its outer face at 1.25
AXLE_GAP = 1.34                        # between the axles of a group
HWID = 1.26                            # half width: the mudguards' outer edge
MUD_R = (0.545, 0.565)                 # the round mudguards, about the axle
MUD_A = (25.0, 155.0)                  # from, to: degrees over the top
MUD_X = (0.63, HWID)
MUD_REACH = MUD_R[1] * math.cos(math.radians(MUD_A[0]))   # along the body from the axle
AXLE_X = 0.63                          # the axle beam's end, 20 mm off the tyre
RAIL_X = (0.33, 0.45)                  # a frame rail's faces, either side

# ---------------------------------------------------------------- bunks, load
BUNK_Z = (1.522, 1.662)                # the bunk beam on a frame whose top is 1.52
BUNK_T = 0.11                          # a bunk's and a stanchion's depth along the body
BUNK_X = 1.235                         # the bunk's end, the stanchion's outer face at its foot
BUNK_CHAMFER = 0.08
STANCHION = (1.115, 1.160, 1.225)      # inner face at the foot and at the top, outer at the top
STANCHION_TOP = 4.18
LOAD_HW = 1.095                        # the logs' half width
LOAD_Z0 = 1.670
LOAD_TOP = 4.12                        # the heap's crown, under vehicle_ids.LOAD_TOP
CORE_IN = 0.40                         # a bundle's core ends this far inside its envelope
SIDE_IN = 0.17                         # LOD0's core stands this far behind the stanchions' plane
BUNDLE_MAX = 6.14                      # the longest bundle the pictures hold
SEED = 11

# ================================================================ atlas
EPPM = 100.0                           # the ends' picture
FPPM = 28.0                            # the far pictures
E_X0, E_Z0 = -1.13, 1.60               # the pictures' origin across and up
WPPM = 104.0                           # a wheel's face
TPPM = 66.6                            # its tread
FRAME_LEN = 12.60
FAR_LEN = 12.70
REG = {
    "stack_end": (4, 4, 232, 262), "stack_side": (244, 4, 400, 170),
    "stack_top": (244, 182, 400, 150),
    "far_side": (652, 4, 368, 80), "far_top": (652, 92, 368, 70), "far_end": (652, 170, 70, 78),
    "far_bogie": (652, 256, 132, 42), "far_rear": (792, 256, 76, 42),
    "far_dolly": (876, 256, 74, 36),
    "wheel": (4, 274, 108, 108), "tread": (4, 390, 216, 44),
    "mudguard": (120, 274, 84, 46), "flap": (120, 330, 84, 28),
    "stanchion": (4, 442, 172, 14), "bunk": (4, 460, 172, 14),
    "frame_side": (4, 480, 816, 20),
    "plate": (4 + 64 * 10, 578, 44, 14),
}
for _k in range(4):
    REG["bark%d" % _k] = (244, 340 + 30 * _k, 400, 26)
# Small patches each alone in a 32-texel block on a 64-texel grid, so the
# mips down to level 5 average one colour.
PATCHES = ("dark", "galv", "bunkdark", "rubber", "alu", "housing", "ring", "paint",
           "woodgap")
for _k, _n in enumerate(PATCHES):
    REG[_n] = (2 + 64 * _k, 514, 28, 28)
LENS_KINDS = ("tail_brake", "ind", "reverse", "mark_amber", "mark_red", "mark_white")
for _k, _n in enumerate(LENS_KINDS):
    REG["lens_" + _n] = (4 + 64 * _k, 578, 24, 24)
FREE = (0, 640, 1024, 384)             # the truck's own regions go here

(M_PAINT, M_DARK, M_GALV, M_BUNK, M_RUBBER, M_TYRE, M_RIM, M_HUB, M_ALU, M_HOUSING,
 M_PLATE, M_PLATE_EDGE, M_HOLE, M_RING, M_SEAL, M_GALV_DARK, M_PIC_TAIL,
 M_PIC_AMBER) = range(1, 19)
M_LENS = {"tail_brake": 40, "ind": 41, "reverse": 42, "mark_amber": 43, "mark_red": 44,
          "mark_white": 45}
LENS_COLOUR = {"tail_brake": "red", "ind": "amber", "reverse": "white",
               "mark_amber": "amber", "mark_red": "red", "mark_white": "white"}
WOOD = RW.Wood(50)

# The painted frame's base, 0.76 linear: with the slots, the flange lines and
# the road film the panel field resolves to about 0.75.
GREY = 255.0 * (1.055 * 0.76 ** (1 / 2.4) - 0.055)
BASE = {
    M_PAINT: (GREY, GREY, GREY), M_DARK: (50, 51, 53), M_GALV: (150, 154, 157),
    M_BUNK: (38, 39, 41), M_RUBBER: (30, 30, 31), M_TYRE: (38, 38, 39),
    M_RIM: (168, 170, 170), M_HUB: (66, 67, 68), M_ALU: (172, 174, 175),
    M_HOUSING: (126, 129, 131), M_PLATE: (236, 236, 232), M_PLATE_EDGE: (40, 40, 42),
    M_HOLE: (26, 26, 27), M_RING: (58, 59, 61), M_SEAL: (22, 22, 23),
    M_GALV_DARK: (104, 107, 110), M_PIC_TAIL: (110, 28, 24), M_PIC_AMBER: (150, 92, 28),
}
LENS_UNLIT = {"tail_brake": (124, 26, 24), "ind": (196, 118, 34), "reverse": (178, 180, 180),
              "mark_amber": (184, 110, 30), "mark_red": (128, 26, 24),
              "mark_white": (180, 182, 182)}
for _n, _m in M_LENS.items():
    BASE[_m] = LENS_UNLIT[_n]
BASE.update(WOOD.colours())
SURFACE = {  # roughness, metallic
    M_PAINT: (0.38, 0.0), M_DARK: (0.62, 0.0), M_GALV: (0.48, 0.85), M_BUNK: (0.50, 0.0),
    M_RUBBER: (0.86, 0.0), M_TYRE: (0.90, 0.0), M_RIM: (0.42, 0.0), M_HUB: (0.50, 0.6),
    M_ALU: (0.42, 1.0), M_HOUSING: (0.50, 0.7), M_PLATE: (0.40, 0.0),
    M_PLATE_EDGE: (0.5, 0.0), M_HOLE: (0.9, 0.0), M_RING: (0.45, 0.7), M_SEAL: (0.8, 0.0),
    M_GALV_DARK: (0.55, 0.8), M_PIC_TAIL: (0.2, 0.0), M_PIC_AMBER: (0.2, 0.0),
}
for _m in M_LENS.values():
    SURFACE[_m] = (0.12, 0.0)
SURFACE.update(WOOD.surface())


def at(reg, u_m, v_m, ppm=PPM):
    """Atlas pixels of a point u_m, v_m metres into region *reg*."""
    x, y, _w, _h = REG[reg]
    return (x + PAD + u_m * ppm, y + PAD + v_m * ppm)


def check_regions():
    return atlas.region_problems(REG, ATLAS, edge=0, gap=2)


# ================================================================ the logs
def heap(x):
    """The load's top over x: heaped at the middle, uneven."""
    q = np.asarray(x, float) / LOAD_HW
    return LOAD_TOP - 0.30 * q * q + 0.045 * np.sin(4.3 * q + 0.7) - 0.02


def pack_section(seed=SEED, radii=(0.085, 0.165), fill=0.82, space=None):
    """Logs (x, z, r) of one cross-section: discs dropped between the
    stanchions and settled, each pair that overlaps pushed apart under a
    slow fall and then left to relax, in plain numpy so the build and the
    painter get one list (a centimetre of overlap is left in places).
    *space* (half width, floor, top(x)) is another load space than the
    timber units'."""
    if space is not None:
        return _pack(seed, radii, fill, *space)
    return _pack(seed, radii, fill, LOAD_HW, LOAD_Z0, heap)


def _pack(seed, radii, fill, LOAD_HW, LOAD_Z0, heap):
    rs = np.random.RandomState(seed)
    xs = np.linspace(-LOAD_HW, LOAD_HW, 200)
    left = fill * float(np.mean(heap(xs) - LOAD_Z0)) * 2.0 * LOAD_HW
    r = []
    while left > 0.0:
        q = radii[0] + (radii[1] - radii[0]) * rs.rand() ** 1.3
        r.append(q)
        left -= math.pi * q * q
    R = np.array(r)
    x = (2.0 * rs.rand(len(R)) - 1.0) * (LOAD_HW - R)
    z = LOAD_Z0 + R + (heap(x) - LOAD_Z0 - 2.0 * R) * rs.rand(len(R))
    P = np.stack([x, z], 1)
    for step in range(3000):
        d = P[None, :, :] - P[:, None, :]
        ln = np.maximum(np.hypot(d[..., 0], d[..., 1]), 1e-6)
        over = R[:, None] + R[None, :] - ln
        np.fill_diagonal(over, 0.0)
        push = np.where(over > 0.0, over / ln, 0.0)[..., None] * d
        P -= np.clip(0.25 * push.sum(axis=1), -0.05, 0.05)
        if step < 1500:
            P[:, 1] -= 0.001
        P[:, 0] = np.clip(P[:, 0], -LOAD_HW + R, LOAD_HW - R)
        P[:, 1] = np.maximum(np.minimum(P[:, 1], heap(P[:, 0]) - R), LOAD_Z0 + R)
    out = np.round(np.concatenate([P, R[:, None]], 1), 3)
    return out[np.argsort(out[:, 1], kind="stable")]


_SECTION = {}


def section(seed=SEED):
    """(logs, top): the cross-section's logs sorted upward, and the indices
    of those with nothing lying on them, left to right."""
    if seed not in _SECTION:
        logs = pack_section(seed)
        top = []
        for k, (x, z, r) in enumerate(logs):
            dx = np.abs(logs[:, 0] - x)
            over = (logs[:, 1] > z + 1e-6) & (dx < 0.6 * (logs[:, 2] + r))
            if not over.any():
                top.append(k)
        top.sort(key=lambda k: logs[k, 0])
        _SECTION[seed] = (logs, top)
    return _SECTION[seed]


def unit(*key):
    return float(atlas.hash_unit(*key))


def kind_of(k, seed=SEED):
    return "pine" if unit(seed, 77, k) < 0.3 else "spruce"


# ================================================================ painting
class Painter:
    """Region painting in metres on top of atlas.Canvas."""

    def __init__(self, c, reg=None):
        self.c, self.reg = c, reg or REG

    def field(self, reg, ppm=PPM):
        x, y, w, h = self.reg[reg]
        sy, sx, Y_, X_ = self.c.field(x, x + w, y, y + h)
        return sy, sx, (X_ - x - PAD) / ppm, (Y_ - y - PAD) / ppm

    def fill(self, reg, mid, height=0.0, shade=1.0):
        x, y, w, h = self.reg[reg]
        self.c.paint(x, x + w, y, y + h, mid=mid, shade=shade, ao=1.0, height=height)

    def where(self, reg, mask_fn, mid=None, shade=None, height=None, ao=None, add_h=None,
              ppm=PPM):
        sy, sx, u, v = self.field(reg, ppm)
        m = mask_fn(u, v)
        if not np.any(m):
            return
        c = self.c
        if mid is not None:
            c.mid[sy, sx][m] = mid
        if shade is not None:
            c.shade[sy, sx][m] *= shade
        if height is not None:
            c.height[sy, sx][m] = height
        if add_h is not None:
            hh = c.height[sy, sx]
            hh[m] += add_h
            c.height[sy, sx] = hh
        if ao is not None:
            c.ao[sy, sx][m] = np.minimum(c.ao[sy, sx][m], ao)


def line(a, b, w):
    return np.abs(a - b) <= w / 2.0


def paint_ends(c, reg, ppm, seed=SEED):
    """The sawn ends of the section on dark, the region's origin at E_X0, E_Z0."""
    x, y, w, h = REG[reg]
    logs, top = section(seed)
    c.paint(x, x + w, y, y + h, WOOD.id["gap"], 1.0, 0.45, height=-0.04)
    clip = (x, x + w, y, y + h)
    for k, (lx, lz, r) in enumerate(logs):
        sunk = 0.0 if k in top else 0.9 * unit(seed, 5, k) ** 1.5
        WOOD.end(c, x + PAD + (lx - E_X0) * ppm, y + PAD + (lz - E_Z0) * ppm, r * 0.985, ppm,
                 seed * 4099 + k, clip, sunk=sunk)


def paint_bark(c, reg, ppm, view, runs, seed=SEED, posts=()):
    """The section's logs as bark seen from the side (*view* "side": up the
    region by z) or from above ("top": by x), along the region for each
    (u0_m, u1_m, flip) of *runs*, the nearest painted last. *posts* are
    stanchions (u_m) drawn over a far side picture."""
    x, y, w, h = REG[reg]
    logs, _top = section(seed)
    c.paint(x, x + w, y, y + h, WOOD.id["gap"], 0.8, 0.5, height=-0.05)
    order = np.argsort(logs[:, 0] if view == "side" else logs[:, 1], kind="stable")
    for n, (u0, u1, flip) in enumerate(runs):
        for k in order:
            lx, lz, r = logs[k]
            if view == "side":
                v0, deep = (lz - r - E_Z0) * ppm, LOAD_HW - (lx + r)
            else:
                v0, deep = ((-lx if flip else lx) - r - E_X0) * ppm, float(heap(lx)) - (lz + r)
            rect = (x + PAD + u0 * ppm, y + PAD + v0, (u1 - u0) * ppm, 2.0 * r * ppm)
            if rect[1] + rect[3] > y + h or rect[1] < y:
                continue
            # a log behind the outermost ones lies in their shade
            tone = 0.95 * (0.22 + 0.78 * math.exp(-max(deep, 0.0) / 0.09))
            WOOD.bark(c, rect, kind_of(k, seed), seed * 131 + 17 * n + int(k), along="x",
                      ppm=ppm, rounded=float(r), tone=tone,
                      bare=0.05 + 0.22 * unit(seed, 61, int(k)))
    for u in posts:
        px = x + PAD + u * ppm
        c.paint(px - 0.05 * ppm, px + 0.05 * ppm, y, y + h, M_GALV, 1.0, 1.0, height=0.0)


def paint_wheel(P):
    c = P.c
    x, y, w, h = REG["wheel"]
    cx, cy = x + w / 2.0, y + h / 2.0
    sy, sx, Y_, X_ = c.field(x, x + w, y, y + h)
    r = np.hypot(X_ - cx, Y_ - cy) / WPPM
    a = np.arctan2(Y_ - cy, X_ - cx)
    mid = np.full(r.shape, M_TYRE, np.uint8)
    hgt = np.zeros(r.shape, np.float32)
    shade = np.ones(r.shape, np.float32)
    rim = r < 0.29
    mid[rim] = M_RIM
    hgt[(r > 0.272) & (r < 0.29)] = 0.004
    hole = rim & (np.abs(r - 0.215) < 0.026) & (np.cos(10 * a) > 0.5)
    mid[hole] = M_SEAL
    hgt[hole] = -0.01
    na = np.mod(a + np.pi / 10, 2 * np.pi / 10) - np.pi / 10
    studs = np.hypot(r * np.cos(na) - 0.1475, r * np.sin(na)) < 0.016
    mid[studs] = M_HUB
    hgt[studs] = 0.008
    hub = r < 0.105
    mid[hub] = M_HUB
    shade[hub & (r < 0.05)] *= 0.8
    hgt[hub] = 0.004
    hgt[np.abs(r - 0.42) < 0.012] = 0.0015
    shade[(r > 0.29) & (r < 0.305)] *= 0.75
    c.mid[sy, sx], c.height[sy, sx], c.shade[sy, sx] = mid, hgt, shade
    P.fill("tread", M_TYRE)
    for g in (0.07, 0.135, 0.20, 0.40, 0.465, 0.53):
        P.where("tread", lambda u, v, g=g: line(v, g, 0.012), add_h=-0.008, shade=0.8, ppm=TPPM)
    P.where("tread", lambda u, v: line(v, TWIN_W / 2, 0.06), mid=M_SEAL, add_h=-0.03, ppm=TPPM)
    P.where("tread", lambda u, v: ((v < 0.04) | (v > TWIN_W - 0.04)
                                   | (np.abs(v - TWIN_W / 2) < 0.07))
            & (np.mod(u, 0.06) < 0.012), add_h=-0.006, shade=0.85, ppm=TPPM)


def paint_frame(P):
    """A painted rail's side: flanges top and bottom, a row of slots, a few
    doubler plates, drawn once for every rail of the combination."""
    P.fill("frame_side", M_PAINT)
    hgt = RAIL_Z_H
    P.where("frame_side", lambda u, v: (v < 0.016) | (v > hgt - 0.016), add_h=0.003)
    P.where("frame_side", lambda u, v: line(v, 0.020, 0.006) | line(v, hgt - 0.020, 0.006),
            shade=0.86, ao=0.8)
    P.where("frame_side", lambda u, v: (np.abs(np.mod(u, 0.80) - 0.40) < 0.075)
            & line(v, hgt / 2, 0.050), mid=M_HOLE, add_h=-0.008, ao=0.5)
    P.where("frame_side", lambda u, v: (np.abs(np.mod(u, 3.20) - 1.20) < 0.16)
            & (np.abs(np.mod(u, 3.20) - 1.20) > 0.15), shade=0.84, add_h=-0.001)
    P.where("frame_side", lambda u, v: (np.hypot(np.mod(u, 0.80) - 0.08, v - hgt / 2) < 0.012),
            mid=M_HUB, add_h=0.004)


RAIL_Z_H = 0.22                        # a rail's depth, the frame picture's height


def paint_shared(c, load=True):
    """Every region of the sheet the three units share. Without *load*
    (a peat unit: scripts/peat_unit.py) the stanchions, the bunks, the logs
    and the far pictures are left out, and their regions are the caller's."""
    P = Painter(c)
    for name, mid in (("dark", M_DARK), ("galv", M_GALV), ("bunkdark", M_BUNK),
                      ("rubber", M_RUBBER), ("alu", M_ALU), ("housing", M_HOUSING),
                      ("ring", M_RING), ("paint", M_PAINT), ("woodgap", WOOD.id["gap"])):
        P.fill(name, mid)
    for name, mid in M_LENS.items():
        P.fill("lens_" + name, mid)
        # the reflector's cells behind the lens, as faint relief
        P.where("lens_" + name, lambda u, v: (np.mod(u * PPM, 5.0) < 1.0)
                | (np.mod(v * PPM, 5.0) < 1.0), shade=0.90, add_h=-0.001)
        # and its dark surround: the cells of a cluster abut
        P.where("lens_" + name, lambda u, v: (np.minimum(u, 20.0 / PPM - u) < 1.6 / PPM)
                | (np.minimum(v, 20.0 / PPM - v) < 1.6 / PPM), shade=0.45, add_h=-0.002)
    P.fill("plate", M_PLATE_EDGE)
    x, y, w, h = REG["plate"]
    c.paint(x + 3, x + w - 3, y + 3, y + h - 3, mid=M_PLATE, shade=1.0, ao=1.0, height=0.001)
    paint_frame(P)
    paint_wheel(P)
    # mudguard: black plastic, three ribs round it
    P.fill("mudguard", M_RUBBER)
    for g in (0.12, 0.315, 0.51):
        P.where("mudguard", lambda u, v, g=g: line(v, g, 0.03), add_h=0.004, shade=1.08)
    P.fill("flap", M_RUBBER)
    P.where("flap", lambda u, v: np.mod(u, 0.30) < 0.012, add_h=-0.002, shade=0.85, ppm=32.0)
    if not load:
        return P
    # stanchion: galvanised, in a dark socket at its foot, a dark cap
    P.fill("stanchion", M_GALV)
    P.where("stanchion", lambda u, v: u < 0.30, mid=M_BUNK)
    P.where("stanchion", lambda u, v: line(u, 0.31, 0.02), mid=M_GALV_DARK, add_h=0.002)
    P.where("stanchion", lambda u, v: u > STANCHION_TOP - BUNK_Z[1] - 0.05, mid=M_BUNK)
    P.where("stanchion", lambda u, v: (u > 0.34) & (np.mod(u, 0.50) < 0.012), shade=0.90)
    P.fill("bunk", M_BUNK)
    P.where("bunk", lambda u, v: line(v, 0.02, 0.012), shade=1.25, add_h=0.002)
    # the logs
    paint_ends(c, "stack_end", EPPM)
    paint_bark(c, "stack_side", PPM, "side", [(0.0, BUNDLE_MAX + 0.02, False)])
    paint_bark(c, "stack_top", PPM, "top", [(0.0, BUNDLE_MAX + 0.02, False)])
    for k in range(4):
        x, y, w, h = REG["bark%d" % k]
        WOOD.bark(c, (x, y, w, h), "pine" if k == 3 else "spruce", SEED * 7 + k, along="x",
                  bleed=0, tone=0.95, bare=0.10 + 0.05 * k)
    paint_far(c)
    return P


# The far load: both of the trailer's bundles in one picture, and the posts
# in front of them; a truck's single bundle uses the first run of it.
FAR_RUNS = [(0.0, 6.06, False), (6.36, 12.46, True)]
FAR_POSTS = (0.91, 4.81, 7.51, 9.71, 11.86)


def paint_far(c):
    paint_ends(c, "far_end", FPPM)
    paint_bark(c, "far_side", FPPM, "side", FAR_RUNS, posts=FAR_POSTS)
    paint_bark(c, "far_top", FPPM, "top", FAR_RUNS)
    P = Painter(c)
    # the rear bogie from the side: three wheels under the mudguards, the bar
    for reg, axles, y0 in (("far_bogie", (-AXLE_GAP, 0.0, AXLE_GAP), -1.92),
                           ("far_dolly", (-AXLE_GAP / 2, AXLE_GAP / 2), -1.185)):
        P.fill(reg, M_DARK, shade=0.55)
        for ya in axles:
            P.where(reg, lambda u, v, ya=ya: np.hypot(u + y0 - ya, v - R_WHEEL) < MUD_R[1],
                    mid=M_RUBBER, ppm=FPPM)
            P.where(reg, lambda u, v, ya=ya: np.hypot(u + y0 - ya, v - R_WHEEL) < R_WHEEL,
                    mid=M_TYRE, ppm=FPPM)
            P.where(reg, lambda u, v, ya=ya: np.hypot(u + y0 - ya, v - R_WHEEL) < 0.29,
                    mid=M_RIM, ppm=FPPM)
            P.where(reg, lambda u, v, ya=ya: np.hypot(u + y0 - ya, v - R_WHEEL) < 0.11,
                    mid=M_HUB, ppm=FPPM)
    # the rear: the bar and its plate, the lamp housings, the flap
    P.fill("far_rear", M_DARK, shade=0.55)
    P.where("far_rear", lambda u, v: (v > 0.14) & (v < 0.50), mid=M_RUBBER, ppm=FPPM)
    P.where("far_rear", lambda u, v: (v > 0.50) & (v < 0.62), mid=M_ALU, ppm=FPPM)
    P.where("far_rear", lambda u, v: (v > 0.50) & (v < 0.62) & (np.abs(u - HWID) < 0.26),
            mid=M_PLATE, ppm=FPPM)
    P.where("far_rear", lambda u, v: (v > 0.95) & (v < 1.15) & (np.abs(u - HWID) > 0.54),
            mid=M_HOUSING, ppm=FPPM)
    P.where("far_rear", lambda u, v: (v > 0.99) & (v < 1.11) & (np.abs(u - HWID) > 0.78)
            & (np.abs(u - HWID) < 0.94), mid=M_PIC_TAIL, ppm=FPPM)
    P.where("far_rear", lambda u, v: (v > 0.99) & (v < 1.11) & (np.abs(u - HWID) > 0.96)
            & (np.abs(u - HWID) < 1.10), mid=M_PIC_AMBER, ppm=FPPM)


def weather(c, lens=()):
    import weathering
    lens = tuple(M_LENS.values()) + tuple(lens)
    w = weathering.Weather(c, clean=lens, steel=(M_PAINT, M_GALV, M_BUNK, M_ALU, M_HOUSING,
                                                 M_PLATE, M_RIM, M_RING, M_GALV_DARK))
    w.grime(0.03)
    for reg, amt in (("dark", 0.22), ("rubber", 0.28), ("mudguard", 0.26), ("flap", 0.32),
                     ("tread", 0.25), ("housing", 0.10), ("alu", 0.10), ("ring", 0.12),
                     ("bunk", 0.10), ("bunkdark", 0.10), ("far_bogie", 0.15),
                     ("far_dolly", 0.15), ("far_rear", 0.15)):
        x, y, wd, h = REG[reg]
        w.add("D", x, x + wd, y, y + h, lambda Y_, X_, nz, amt=amt: amt * (
            0.5 + 0.5 * nz("blotch")))
    x, y, wd, h = REG["wheel"]
    w.add("D", x, x + wd, y, y + h, lambda Y_, X_, nz: 0.16 * (0.5 + 0.5 * nz("blotch")),
          (M_TYRE, M_RIM, M_HUB))
    x, y, wd, h = REG["frame_side"]
    w.add("D", x, x + wd, y, y + h, lambda Y_, X_, nz: 0.035 * (0.5 + 0.5 * nz("blotch")),
          (M_PAINT,))
    # bark scuffed off onto the stanchions' inner faces, a little
    x, y, wd, h = REG["stanchion"]
    w.add("D", x, x + wd, y, y + h, lambda Y_, X_, nz: 0.07 * (0.4 + 0.6 * nz("blotch")),
          (M_GALV,))
    return w


def emission_table():
    return {mid: vi.LENS_LIT[LENS_COLOUR[name]] for name, mid in M_LENS.items()}


def export(here, asset, extra=None, base=None, surface=None, emit=None, glass=(),
           albedo_post=None, ss=atlas.SS):
    """Paint the sheet and write *asset*'s albedo_plain, ORM, normal map and
    emission into *here*/export, and glass_texels.png beside notes.md.
    *extra(P)* paints a unit's own regions (a truck's cab, in FREE); *base*,
    *surface* and *emit* add its material ids; *glass* names its glass ids,
    which *albedo_post(mask, rgb)* then paints."""
    out_dir = os.path.join(here, "export")
    os.makedirs(out_dir, exist_ok=True)
    c = atlas.Canvas(size=ATLAS, ss=ss, ppm=PPM)
    P = paint_shared(c)
    if extra is not None:
        extra(P)
    w = weather(c)
    c.pad()
    cav = atlas.cavity(c, radius_px=1.5, depth_m=0.006)
    lut = np.zeros((256, 3), np.float32)
    for mid, col in dict(BASE, **(base or {})).items():
        lut[mid] = col
    mask = (atlas.coverage(c, list(glass)) >= 0.5) if glass else np.zeros((ATLAS, ATLAS), bool)
    path = os.path.join(out_dir, asset)
    out = []
    rough = 0.03 * atlas.noise(c, 31, 12.0)
    out.append(atlas.save(atlas.orm(c, dict(SURFACE, **(surface or {})), rough, 0.5 * cav),
                          path + "_orm.png"))
    out.append(atlas.save(atlas.normal_map(c, flat_ids=tuple(glass)), path + "_normal.png"))
    em = atlas.emission_colours(c, dict(emission_table(), **(emit or {})))
    out.append(atlas.save(em, path + "_emission.png"))
    rgb = atlas.albedo(c, lut, grime=0.25 * cav)
    if albedo_post is not None:
        rgb = albedo_post(mask, rgb)
    out.append(atlas.save(rgb, path + "_albedo_plain.png"))
    out.append(vi.save_glass_texels(mask, os.path.join(here, vi.GLASS_TEXELS)))
    del w
    return out


# ================================================================ solids
class K:
    """How a face is mapped and tagged: onto a patch (a region's name or a
    rect) by its own planar extent, or through uv(co) -> atlas pixels."""

    def __init__(self, rect=None, uv=None, surface=0, paint=False):
        self.rect = REG[rect] if isinstance(rect, str) else rect
        self.uv, self.surface, self.paint = uv, surface, paint


DARK, GALV, BUNKDARK, RUBBER, ALU, HOUSING, RING, WOODGAP = (
    K(n) for n in ("dark", "galv", "bunkdark", "rubber", "alu", "housing", "ring", "woodgap"))
PAINT = K("paint", paint=True)
PLATE = K("plate")
FLAP = K("flap")


def lens(lamp, colour=None):
    name = {3: "tail_brake", 4: "ind", 5: "ind", 6: "reverse"}.get(lamp) or "mark_" + colour
    return K("lens_" + name, surface=lamp)


def new():
    return VB.Builder(ATLAS)


class Solid:
    """One closed solid, face by face; emit() turns it outward by its
    signed volume, so no caller keeps track of winding."""

    def __init__(self):
        self.faces = []

    def add(self, cos, k, uvs=None, smooth=False):
        self.faces.append(([tuple(float(a) for a in co) for co in cos], k, uvs, smooth))
        return self

    def volume(self):
        v = 0.0
        for cos, _k, _u, _s in self.faces:
            p0 = np.array(cos[0])
            for i in range(1, len(cos) - 1):
                v += float(np.dot(p0, np.cross(cos[i], cos[i + 1])))
        return v / 6.0

    def emit(self, B):
        vol = self.volume()
        if abs(vol) < 1e-9:
            raise ValueError("a solid of no volume")
        for cos, k, uvs, smooth in self.faces:
            if vol < 0.0:
                cos, uvs = cos[::-1], (uvs[::-1] if uvs is not None else None)
            if uvs is not None:
                d = dict(zip(cos, uvs))
                B.face(cos, lambda co, d=d: d[tuple(co)], surface=k.surface, paint=k.paint,
                       smooth=smooth)
            elif k.uv is not None:
                B.face(cos, k.uv, surface=k.surface, paint=k.paint, smooth=smooth)
            else:
                VB.patch_face(B, cos, k.rect, surface=k.surface, paint=k.paint, smooth=smooth)
        return B


def ear_clip(p):
    """Triangles (i, j, k) of the simple polygon *p* (n, 2), in its own
    orientation."""
    p = np.asarray(p, float)
    n = len(p)
    area = sum(p[i, 0] * p[(i + 1) % n, 1] - p[(i + 1) % n, 0] * p[i, 1] for i in range(n))
    sg = 1.0 if area > 0 else -1.0

    def cr(a, b, c):
        return ((b[0] - a[0]) * (c[1] - b[1]) - (b[1] - a[1]) * (c[0] - b[0])) * sg

    idx, tris = list(range(n)), []
    while len(idx) > 3:
        for a in range(len(idx)):
            i, j, k = idx[a - 1], idx[a], idx[(a + 1) % len(idx)]
            if cr(p[i], p[j], p[k]) <= 1e-10:
                continue
            if any(m not in (i, j, k) and cr(p[i], p[j], p[m]) >= -1e-12
                   and cr(p[j], p[k], p[m]) >= -1e-12 and cr(p[k], p[i], p[m]) >= -1e-12
                   for m in idx):
                continue
            tris.append((i, j, k))
            idx.pop(a)
            break
        else:
            raise ValueError("polygon does not triangulate")
    tris.append(tuple(idx))
    return tris


def cap(S, ring, k, clip=False):
    """Close *ring* (3D, planar) as one face, or ear-clipped where concave."""
    if not clip:
        return S.add(ring, k)
    pts = np.array(ring, float)
    nrm = np.zeros(3)
    for i in range(len(pts)):
        nrm += np.cross(pts[i], pts[(i + 1) % len(pts)])
    keep = [a for a in range(3) if a != int(np.argmax(np.abs(nrm)))]
    for i, j, m in ear_clip(pts[:, keep]):
        S.add([ring[i], ring[j], ring[m]], k)
    return S


def loft(rings, kside, kcap0=None, kcap1=None, smooth=False, clip=False):
    """A closed solid through *rings* (equal counts): quads between
    neighbours, the first and last ring capped. *kside* is a K or
    kside(ring index, edge index)."""
    S = Solid()
    n = len(rings[0])
    for a in range(len(rings) - 1):
        r0, r1 = rings[a], rings[a + 1]
        for i in range(n):
            j = (i + 1) % n
            S.add([r0[i], r0[j], r1[j], r1[i]], kside(a, i) if callable(kside) else kside,
                  smooth=smooth)
    base = kside if isinstance(kside, K) else None
    cap(S, list(rings[0])[::-1], kcap0 or base, clip)
    cap(S, list(rings[-1]), kcap1 or kcap0 or base, clip)
    return S


FACES = ("x0", "x1", "y0", "y1", "z0", "z1")


def box(lo, hi, k):
    """An axis-aligned box; *k* a K, or a dict keyed by face with "all"."""
    (x0, y0, z0), (x1, y1, z1) = lo, hi
    quads = {"x0": [(x0, y0, z0), (x0, y0, z1), (x0, y1, z1), (x0, y1, z0)],
             "x1": [(x1, y0, z0), (x1, y1, z0), (x1, y1, z1), (x1, y0, z1)],
             "y0": [(x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1)],
             "y1": [(x0, y1, z0), (x0, y1, z1), (x1, y1, z1), (x1, y1, z0)],
             "z0": [(x0, y0, z0), (x0, y1, z0), (x1, y1, z0), (x1, y0, z0)],
             "z1": [(x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)]}
    S = Solid()
    for f in FACES:
        S.add(quads[f], k if isinstance(k, K) else k.get(f, k.get("all")))
    return S


def frame_uv(y_ref, z0):
    """The frame picture on a rail's side, y_ref at its left end."""
    return K(uv=lambda co: at("frame_side", co[1] - y_ref, co[2] - z0), paint=True)


def frame_rail(B, x0, x1, y0, y1, z0, z1, y_ref=None):
    """A painted rail along the body: the frame picture on both sides."""
    side = frame_uv(y0 if y_ref is None else y_ref, z0)
    return box((x0, y0, z0), (x1, y1, z1), {"all": PAINT, "x0": side, "x1": side}).emit(B)


# ---------------------------------------------------------------- wheels
def wheel(level, outward):
    """A twin pair as one revolved closed solid about its own centre, axis
    along X: LOD0 16 sides with the groove between the tyres and the outer
    wheel's dished rim, LOD1 8 sides."""
    R, hw = R_WHEEL, TWIN_W / 2.0
    if level == 0:
        sides = 16
        prof = [(-hw, R), (-0.03, R), (0.0, R - 0.04), (0.03, R), (hw, R), (hw, 0.29),
                (hw - 0.065, 0.27)]
    else:
        sides = 8
        prof = [(-hw, R), (hw, R), (hw, 0.29), (hw - 0.065, 0.27)]
    tx, ty, tw, th = VB.patch_uv(REG["tread"])
    dx, dy, dw, dh = REG["wheel"]
    dcx, dcy = dx + dw / 2.0, dy + dh / 2.0
    ang = [-math.pi / 2 + 2 * math.pi * k / sides for k in range(sides)]

    def pt(i, k):
        x, r = prof[i]
        return (x * outward, r * math.cos(ang[k]), r * math.sin(ang[k]))

    disc = K(uv=lambda co: (dcx + co[1] * WPPM * outward, dcy + co[2] * WPPM))
    S = Solid()
    for i in range(len(prof) - 1):
        tread = prof[i][1] >= R - 0.05 and prof[i + 1][1] >= R - 0.05
        for k in range(sides):
            k1 = (k + 1) % sides
            cos = [pt(i, k), pt(i + 1, k), pt(i + 1, k1), pt(i, k1)]
            if tread:
                v0, v1 = (ty + th * (prof[j][0] + hw) / (2 * hw) for j in (i, i + 1))
                u0, u1 = tx + tw * k / sides, tx + tw * (k + 1) / sides
                S.add(cos, DARK, uvs=[(u0, v0), (u0, v1), (u1, v1), (u1, v0)], smooth=True)
            else:
                S.add(cos, disc, smooth=prof[i][1] != prof[i + 1][1] and prof[i][0] != prof[i + 1][0])
    S.add([pt(0, k) for k in reversed(range(sides))], disc)
    S.add([pt(len(prof) - 1, k) for k in range(sides)], disc)
    return S.emit(new())


def mudguard(B, sgn, ya, level):
    """A round mudguard over one twin pair, a closed arc. LOD1's three
    chords stand 20 mm further out at their two inner corners, so the
    coarser arc keeps the wheel's clearance without moving its ends."""
    n = (6, 3)[level]
    x0, x1 = sorted((sgn * MUD_X[0], sgn * MUD_X[1]))
    ru, rv, rw, rh = VB.patch_uv(REG["mudguard"])
    rings, uvs = [], []
    for i in range(n + 1):
        a = math.radians(MUD_A[0] + (MUD_A[1] - MUD_A[0]) * i / n)
        c, s = math.cos(a), math.sin(a)
        r0, r1 = (q + (0.02 if level == 1 and 0 < i < n else 0.0) for q in MUD_R)
        rings.append([(x0, ya + r0 * c, R_WHEEL + r0 * s), (x1, ya + r0 * c, R_WHEEL + r0 * s),
                      (x1, ya + r1 * c, R_WHEEL + r1 * s), (x0, ya + r1 * c, R_WHEEL + r1 * s)])
        uvs.append(ru + rw * i / n)
    S = Solid()
    for i in range(n):
        a, b = rings[i], rings[i + 1]
        for j in range(4):
            m = (j + 1) % 4
            if j in (0, 2):                       # the inner and outer skins: across the strip
                uv = [(uvs[i], rv if j == 0 else rv + rh), (uvs[i], rv + rh if j == 0 else rv),
                      (uvs[i + 1], rv + rh if j == 0 else rv), (uvs[i + 1], rv if j == 0 else rv + rh)]
                S.add([a[j], a[m], b[m], b[j]], RUBBER, uvs=uv, smooth=True)
            else:
                S.add([a[j], a[m], b[m], b[j]], RUBBER)
    S.add(rings[0][::-1], RUBBER)
    S.add(rings[-1], RUBBER)
    return S.emit(B)


def bogie(B, pieces, level, axle_ys, first_part=1):
    """The running gear of one axle group into body builder *B*: on LOD0
    and LOD1 a twin wheel part a side (appended to *pieces*, the front axle
    first, left before right), an axle beam and round mudguards; on LOD2
    each axle's wheels as one hexagonal prism of the body and a flat guard
    a side."""
    part = first_part
    for ya in axle_ys:
        if level <= 1:
            for sgn in (1, -1):
                pieces.append(VB.Piece("wheel", wheel(level, sgn), part=part,
                                       centre=(sgn * WHEEL_X, ya, R_WHEEL), twin=True))
                part += 1
                mudguard(B, sgn, ya, level)
            box((-AXLE_X, ya - 0.07, 0.43), (AXLE_X, ya + 0.07, 0.57), DARK).emit(B)
        else:
            ring = [(0.0, ya + R_WHEEL * math.cos(a), R_WHEEL + R_WHEEL * math.sin(a))
                    for a in (-math.pi / 2 + math.pi * k / 3 for k in range(6))]
            dx, dy, dw, dh = REG["wheel"]
            disc = K(uv=lambda co, ya=ya: (dx + dw / 2.0 + (co[1] - ya) * WPPM,
                                           dy + dh / 2.0 + (co[2] - R_WHEEL) * WPPM))
            xo = WHEEL_X + TWIN_W / 2.0
            loft([[(-xo,) + p[1:] for p in ring], [(xo,) + p[1:] for p in ring]],
                 K("tread"), disc, disc).emit(B)
    if level == 2:
        y0, y1 = axle_ys[0] - MUD_REACH, axle_ys[-1] + MUD_REACH
        for sgn in (1, -1):
            x0, x1 = sorted((sgn * MUD_X[0], sgn * MUD_X[1]))
            box((x0, y0, 2 * R_WHEEL + 0.03), (x1, y1, 2 * R_WHEEL + 0.065), RUBBER).emit(B)
    return part


# ---------------------------------------------------------------- bunks
def stanchion_uv(co):
    return at("stanchion", co[2] - BUNK_Z[1], 0.078)


STANCHION_K = K(uv=stanchion_uv)
BUNK_K = K("bunk")


def bunk(B, y, level):
    """A bunk across the frame with its pair of stanchions, one closed
    extruded U: the beam's lower corners cut off (LOD0), the stanchions
    leaning out a little and tapering."""
    z0, z1 = BUNK_Z
    xi, xti, xto = STANCHION
    xb, c, zt = BUNK_X, BUNK_CHAMFER, STANCHION_TOP
    low = ([(-xb, z0 + c), (-xb + c, z0), (xb - c, z0), (xb, z0 + c)] if level == 0
           else [(-xb, z0), (xb, z0)])
    outline = low + [(xb, z1), (xto, zt), (xti, zt), (xi, z1), (-xi, z1), (-xti, zt),
                     (-xto, zt), (-xb, z1)]
    nl = len(low)
    parts = [low + [(xb, z1), (xi, z1), (-xi, z1), (-xb, z1)],
             [(xi, z1), (xb, z1), (xto, zt), (xti, zt)],
             [(-xb, z1), (-xi, z1), (-xti, zt), (-xto, zt)]]
    ya, yb = y - BUNK_T / 2.0, y + BUNK_T / 2.0
    S = Solid()
    n = len(outline)
    for i in range(n):
        p, q = outline[i], outline[(i + 1) % n]
        k = STANCHION_K if (nl <= i < nl + 3 or nl + 4 <= i < nl + 7) else BUNK_K
        S.add([(p[0], ya, p[1]), (q[0], ya, q[1]), (q[0], yb, q[1]), (p[0], yb, p[1])], k)
    rot = 1 if level == 0 else 0          # fan the beam's end from a lower corner:
    parts[0] = parts[0][rot:] + parts[0][:rot]   # its top edge has points in line
    for m, part in enumerate(parts):
        k = BUNK_K if m == 0 else STANCHION_K
        for i in range(1, len(part) - 1):
            tri = [part[0], part[i], part[i + 1]]
            S.add([(p[0], ya, p[1]) for p in tri][::-1], k)
            S.add([(p[0], yb, p[1]) for p in tri], k)
    return S.emit(B)


def spike(B, y, sgn):
    """LOD3's stanchion: four triangles from a foot over the bunk's end to
    the stanchion's top."""
    xi, _xti, xto = STANCHION
    z1 = BUNK_Z[1] + G
    foot = [(sgn * xi, y, z1), (sgn * BUNK_X, y - 0.10, z1), (sgn * BUNK_X, y + 0.10, z1)]
    top = (sgn * xto, y, STANCHION_TOP)
    S = Solid().add(foot, GALV)
    for i in range(3):
        S.add([foot[(i + 1) % 3], foot[i], top], GALV)
    return S.emit(B)


def cargo(y0, y1):
    """The space between the stanchions from station y0 to y1, for facts()."""
    import model_facts
    return model_facts.cargo_box((-STANCHION[0] + 0.015, y0, BUNK_Z[1] + 0.008),
                                 (STANCHION[0] - 0.015, y1, STANCHION_TOP), door=None)


# ---------------------------------------------------------------- lamps
def fan(S, pts, k):
    for i in range(1, len(pts) - 1):
        S.add([pts[0], pts[i], pts[i + 1]], k)


def lens_box(B, x0, x1, y0, y1, z0, z1, band, cells, base):
    """A box whose rear face (y1) carries *cells* (xa, xb, K) in a row
    across the *band* (z from, to): a lamp housing with its lenses, a bar
    with its plate. The faces round the row carry the row's corners, so
    nothing is left as a T-junction."""
    zb0, zb1 = band
    xs = sorted({x0, x1} | {c[0] for c in cells} | {c[1] for c in cells})
    mid = xs[1:-1]
    S = Solid()
    S.add([(x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1)], base)       # front
    lo_edge = [(x, y1, z0) for x in mid] if zb0 <= z0 + 1e-9 else []
    hi_edge = [(x, y1, z1) for x in mid] if zb1 >= z1 - 1e-9 else []
    fan(S, [(x0, y0, z0), (x0, y1, z0)] + lo_edge + [(x1, y1, z0), (x1, y0, z0)], base)
    fan(S, [(x1, y0, z1), (x1, y1, z1)] + hi_edge[::-1] + [(x0, y1, z1), (x0, y0, z1)], base)
    zs = [z for z in (zb0, zb1) if z0 + 1e-9 < z < z1 - 1e-9]
    fan(S, [(x0, y0, z1), (x0, y1, z1)] + [(x0, y1, z) for z in zs[::-1]]
        + [(x0, y1, z0), (x0, y0, z0)], base)
    fan(S, [(x1, y0, z0), (x1, y1, z0)] + [(x1, y1, z) for z in zs]
        + [(x1, y1, z1), (x1, y0, z1)], base)
    if zb0 > z0 + 1e-9:
        fan(S, [(x0, y1, z0), (x0, y1, zb0)] + [(x, y1, zb0) for x in mid]
            + [(x1, y1, zb0), (x1, y1, z0)], base)
    if zb1 < z1 - 1e-9:
        fan(S, [(x1, y1, z1), (x1, y1, zb1)] + [(x, y1, zb1) for x in mid[::-1]]
            + [(x0, y1, zb1), (x0, y1, z1)], base)
    for xa, xb in zip(xs, xs[1:]):
        k = next((c[2] for c in cells if abs(min(c[0], c[1]) - xa) < 1e-9), base)
        S.add([(xa, y1, zb0), (xa, y1, zb1), (xb, y1, zb1), (xb, y1, zb0)], k)
    return S.emit(B)


# The rear cluster, from the outside in: |x| from, to, and the lamp.
REAR_CELLS = ((1.20, 1.12, 15), (1.12, 0.96, "ind"), (0.96, 0.78, 3), (0.78, 0.64, 6))
REAR_HOUSING = (0.56, 1.22)            # |x|


def rear_cells(sgn):
    out = []
    for xo, xi, lamp in REAR_CELLS:
        k = (lens(15, "red") if lamp == 15 else
             lens(4 if sgn > 0 else 5) if lamp == "ind" else lens(lamp))
        out.append((min(sgn * xo, sgn * xi), max(sgn * xo, sgn * xi), k))
    return out


def marker(B, x, y, z, sgn, level, colour="amber", size=(0.12, 0.05), depth=0.018):
    """A side marker lamp, its lens the outer face at |x|: a small box on
    LOD0, a wedge on LOD1 and LOD2."""
    xo, xi = sgn * x, sgn * (x - depth)
    hy, hz = size[0] / 2.0, size[1] / 2.0
    k = lens(15, colour)
    if level == 0:
        return box((min(xo, xi), y - hy, z - hz), (max(xo, xi), y + hy, z + hz),
                   {"all": HOUSING, "x1" if sgn > 0 else "x0": k}).emit(B)
    lo = [(xo, y - hy, z - hz), (xo, y + hy, z - hz), (xi, y, z - hz)]
    hi = [(p[0], p[1], z + hz) for p in lo]
    return loft([lo, hi], lambda a, i: k if i == 0 else HOUSING, HOUSING, HOUSING).emit(B)


# ---------------------------------------------------------------- the load
class Bundle:
    """One bundle of logs lying from *y0* to *y1* (its envelope: the
    longest log's ends), on bunks whose top is BUNK_Z[1]; *flip* mirrors
    the section and turns the bark pictures end for end, so two bundles
    are not twins."""

    def __init__(self, y0, y1, flip=False, seed=SEED, tag=0):
        if y1 - y0 > BUNDLE_MAX:
            raise ValueError("a bundle longer than the pictures hold")
        self.y0, self.y1, self.flip, self.seed, self.tag = y0, y1, flip, seed, tag
        self.logs, self.top = section(seed)
        self.sx = -1.0 if flip else 1.0
        # the logs against the stanchions, which LOD0 also builds whole
        self.side = [k for k, (x, _z, r) in enumerate(self.logs)
                     if k not in self.top and abs(x) + r >= LOAD_HW - 0.03]

    # where a corner samples the three pictures
    def end_uv(self, co):
        return at("stack_end", self.sx * co[0] - E_X0, co[2] - E_Z0, EPPM)

    def side_uv(self, co):
        return at("stack_side", (self.y1 - co[1]) if self.flip else (co[1] - self.y0),
                  co[2] - E_Z0)

    def top_uv(self, co):
        return at("stack_top", (self.y1 - co[1]) if self.flip else (co[1] - self.y0),
                  self.sx * co[0] - E_X0)

    def proud(self, k, end, level):
        """How far log *k* stands out of the core's end face, 0 for flush."""
        if k == self.top[len(self.top) // 2]:
            return self.core_in(level)                # the longest log: the envelope
        u = unit(self.seed, 31 + end + 2 * self.tag, k)
        if k in self.top or (level == 0 and k in self.side):
            return self.core_in(level) * (0.15 + 0.75 * u)
        n = (14, 3, 0)[level]
        ranked = sorted((j for j in range(len(self.logs))
                         if j not in self.top and j not in self.side),
                        key=lambda j: unit(self.seed, 53 + end + 2 * self.tag, j))
        return self.core_in(level) * (0.12 + 0.8 * u) if k in ranked[:n] else 0.0

    def core_in(self, level):
        return (CORE_IN, CORE_IN, 0.0)[level]

    def half(self, level):
        """The core's half width: on LOD0 it stands back behind the logs
        built whole against the stanchions, which would lie inside it."""
        return LOAD_HW - (SIDE_IN if level == 0 else 0.0)

    def skyline(self, level):
        """The core's top edge, left to right: under the top logs on LOD0
        and LOD1, over them on LOD2."""
        tops = [self.logs[k] for k in self.top]
        if level == 0:
            pts = [(self.sx * x, z - 0.35 * r) for x, z, r in tops]
        elif level == 1:
            pts = [(self.sx * x, z - 0.35 * r) for x, z, r in tops[1:-1:2]]
        else:
            pts = [(self.sx * x, float(heap(x)) - 0.03) for x in (-0.55, 0.45)]
        pts.sort()
        hw = self.half(level)
        zl = min(pts[0][1], float(heap(LOAD_HW)) - 0.12)
        zr = min(pts[-1][1], float(heap(LOAD_HW)) - 0.12)
        return [(-hw, zl)] + [p for p in pts if abs(p[0]) < hw - 0.05] + [(hw, zr)]

    def build(self, B, level):
        sky = self.skyline(level)
        hw = self.half(level)
        outline = [(-hw, LOAD_Z0), (hw, LOAD_Z0)] + sky[::-1]
        ci = self.core_in(level)
        ya, yb = self.y0 + ci, self.y1 - ci
        n = len(outline)
        end_k, side_k, top_k = K(uv=self.end_uv), K(uv=self.side_uv), K(uv=self.top_uv)

        def kside(_a, i):
            return side_k if i in (1, n - 1) else top_k
        loft([[(p[0], ya, p[1]) for p in outline], [(p[0], yb, p[1]) for p in outline]],
             kside, end_k, end_k, clip=True).emit(B)
        if level == 2:
            return B
        sides = ((8, 6), (4, 4))[level]
        tops = set(self.top if level == 0 else self.top[::2] + [self.top[len(self.top) // 2]])
        for k, (x, z, r) in enumerate(self.logs):
            is_top, is_side = k in self.top, level == 0 and k in self.side
            if is_top and k not in tops:
                continue
            p0, p1 = self.proud(k, 0, level), self.proud(k, 1, level)
            nn = sides[0] if is_top else 6 if is_side else sides[1]
            spans = [(ya - p0, yb + p1)] if is_top or is_side else \
                [s for s in ((ya - p0, ya - G) if p0 else None,
                             (yb + G, yb + p1) if p1 else None) if s]
            for s0, s1 in spans:
                self.log(B, self.sx * x, z, r, s0, s1, nn, k, grow=not is_side)
        return B

    def log(self, B, x, z, r, s0, s1, n, k, grow=True):
        """One log as an n-sided prism, set against its disc from outside
        so the end picture's disc fits its cap (*grow*), or inside it where
        it lies against a stanchion."""
        g = r / math.cos(math.pi / n) if grow else r
        ring = [(x + g * math.sin(a), z - g * math.cos(a))
                for a in (2.0 * math.pi * (i + 0.5) / n for i in range(n))]
        bx, by, bw, bh = REG["bark%d" % (3 if kind_of(k, self.seed) == "pine" else k % 3)]
        off = 0.3 * unit(self.seed, 91, k)
        u0 = bx + PAD + (off + s0 - self.y0) * (bw - 2 * PAD) / (BUNDLE_MAX + 0.4)
        u1 = bx + PAD + (off + s1 - self.y0) * (bw - 2 * PAD) / (BUNDLE_MAX + 0.4)
        S = Solid()
        for i in range(n):
            j = (i + 1) % n
            v0, v1 = by + 1 + (bh - 2) * i / n, by + 1 + (bh - 2) * (i + 1) / n
            S.add([(ring[i][0], s0, ring[i][1]), (ring[j][0], s0, ring[j][1]),
                   (ring[j][0], s1, ring[j][1]), (ring[i][0], s1, ring[i][1])], WOODGAP,
                  uvs=[(u0, v0), (u0, v1), (u1, v1), (u1, v0)], smooth=True)
        end_k = K(uv=self.end_uv)
        S.add([(p[0], s0, p[1]) for p in ring][::-1], end_k)
        S.add([(p[0], s1, p[1]) for p in ring], end_k)
        return S.emit(B)


def far_load(B, y0, y1, top=3.98):
    """LOD3's load: one box from y0 to y1 with the far pictures, whose
    runs and posts are FAR_RUNS and FAR_POSTS from y0."""
    side = K(uv=lambda co: at("far_side", co[1] - y0, co[2] - E_Z0, FPPM))
    up = K(uv=lambda co: at("far_top", co[1] - y0, co[0] - E_X0, FPPM))
    end = K(uv=lambda co: at("far_end", co[0] - E_X0, co[2] - E_Z0, FPPM))
    return box((-LOAD_HW, y0, LOAD_Z0), (LOAD_HW, y1, top),
               {"x0": side, "x1": side, "y0": end, "y1": end, "z0": up, "z1": up}).emit(B)


# ---------------------------------------------------------------- checks
def check_solids(B, what="piece"):
    """Problems of builder *B*: an edge not on two faces, two faces wound
    against each other, a vertex shared by two solids, a solid facing
    inward (by its signed volume)."""
    bm = B.bm
    bad = []
    n_open = sum(1 for e in bm.edges if len(e.link_faces) != 2)
    if n_open:
        bad.append("%s: %d edges not on two faces" % (what, n_open))
    n_turn = sum(1 for e in bm.edges if len(e.link_faces) == 2 and not e.is_contiguous)
    if n_turn:
        bad.append("%s: %d edges between faces wound against each other" % (what, n_turn))
    n_vert = sum(1 for v in bm.verts if not v.is_manifold)
    if n_vert:
        bad.append("%s: %d vertices shared by two solids" % (what, n_vert))
    bm.verts.index_update()
    label = [-1] * len(bm.verts)
    nsol = 0
    for v in bm.verts:
        if label[v.index] >= 0:
            continue
        stack = [v]
        label[v.index] = nsol
        while stack:
            w = stack.pop()
            for e in w.link_edges:
                o = e.other_vert(w)
                if label[o.index] < 0:
                    label[o.index] = nsol
                    stack.append(o)
        nsol += 1
    vol = [0.0] * nsol
    for a, b, c in bm.calc_loop_triangles():
        vol[label[a.vert.index]] += a.vert.co.dot(b.vert.co.cross(c.vert.co)) / 6.0
    inward = [k for k in range(nsol) if vol[k] <= 0.0]
    if inward:
        bad.append("%s: %d of %d solids face inward or have no volume" % (what, len(inward), nsol))
    return bad


if __name__ == "__main__":
    if sys.argv[1:2] == ["export"]:
        problems = check_regions()
        if problems:
            raise SystemExit("\n".join(problems))
        for name, rel in UNITS.items():
            if sys.argv[2:] and name not in sys.argv[2:]:
                continue
            for p in export(os.path.join(ROOT, rel), name,
                            ss=int(os.environ.get("TIMBER_SS", atlas.SS))):
                print(p)
    elif sys.argv[1:2] == ["section"]:
        logs, top = section()
        print(len(logs), "logs,", len(top), "on top; highest %.3f" % (logs[:, 1] + logs[:, 2]).max())
    else:
        print(__doc__)
