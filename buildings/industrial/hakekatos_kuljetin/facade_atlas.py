# SPDX-License-Identifier: GPL-3.0-or-later

"""Texture set of hakekatos_kuljetin, and the numbers its mesh shares.

    python3 facade_atlas.py export

writes export/: an albedo per colour, and one ORM, normal map and emission
mask for all of them. build.py imports this module, so the layout, the bays
and the heaps' feet are stated here once.

Build frame: x along the front from its left end, 0..13; y from the front
edge of the slab back, 0..17; z up.

The sheet: three bands the width of the atlas that wrap in U (the concrete
walls, V their height; the boards over them; the conveyor's casing), and over
them the slab's top and the three heaps, each with U along the depth and V
along the front, and flat cells. The set's painters are scripts/mill_kit.py's.
"""

import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "scripts"))
import atlas  # noqa: E402
import mill_kit as MK  # noqa: E402
import weathering  # noqa: E402
from mill_kit import ATLAS, LIT_FACTOR, PAD, PPM, bled, size  # noqa: E402,F401

ASSET = "hakekatos_kuljetin"
DEFAULT_VARIANT = "red_sheet"
VARIANTS = MK.SAWMILL

# ================================================================== the bays
XE, YE = 13.0, 17.0
Z_CONC, Z_WALL = 3.0, 5.0                       # the concrete, and the boards over it
WALL_T, WALL_X0, WALL_X1 = 0.30, 0.10, 11.70    # the four walls: thickness, first and last faces
MOUTH, REAR = 5.6, (16.5, 16.8)                 # the walls' front ends, and the rear wall
PITCH = (WALL_X1 - WALL_X0 - WALL_T) / 3.0
BAYS = [(WALL_X0 + WALL_T + k * PITCH, WALL_X0 + (k + 1) * PITCH) for k in range(3)]
CASE_H = 1.4                                    # the conveyor's casing
# what lies in each bay, from the hall outward: name, height, where its crest
# runs, how far down the floor its foot lies, slope, seed
HEAPS = (("chips", 4.45, 12.7, 6.6, 3), ("sawdust", 4.05, 13.9, 8.2, 11), ("bark", 3.55, 13.0, 7.3, 23))

# ==================================================================== layout
CONC_Y0 = 6.0
BOARD_Y0, BOARD_H = CONC_Y0 + Z_CONC * PPM + 12.0, (Z_WALL - Z_CONC) * PPM
CASE_Y0 = BOARD_Y0 + BOARD_H + 12.0
_Y = CASE_Y0 + CASE_H * PPM + 10.0
SLAB_P, HEAP_P, HEAP_L = 26.0, 34.0, 11.0
R, _t0 = MK.shelves([{"slab": size(YE, XE, SLAB_P)}], _Y)
_r, _t1 = MK.shelves([{q[0]: size(HEAP_L, BAYS[0][1] - BAYS[0][0], HEAP_P)} for q in HEAPS], _Y,
                     x=6 + YE * SLAB_P + 8)
R.update(_r)
_r, _t2 = MK.shelves([{"head": size(1.5, 1.95)}, {"motor": size(0.9, 0.5)}], _Y,
                     x=6 + YE * SLAB_P + 8 + HEAP_L * HEAP_P + 8)
R.update(_r)
_TOP = max(_t0, _t1, _t2) + 4.0
PATCHES = MK.patch_row(("edge", "wall", "dark", "steel", "steeld", "conc", "conct", "rail", "lamp",
                        "boards", "chips_", "sawdust_", "bark_"), _TOP)
PIPE_STRIP = (_TOP + 30.0, _TOP + 40.0)         # the ladder's and the rails' paint, full rows

# ================================================================= materials
ID_BOARD, ID_CHIP, ID_DUST, ID_BARK = 1, 2, 3, 4
HEAP_ID = {"chips": ID_CHIP, "sawdust": ID_DUST, "bark": ID_BARK}
SURFACE = {ID_BOARD: (0.80, 0.0), ID_CHIP: (0.90, 0.0), ID_DUST: (0.95, 0.0), ID_BARK: (0.95, 0.0)}
FIXED = {ID_BOARD: (160, 132, 96), ID_CHIP: (208, 184, 144), ID_DUST: (200, 164, 100),
         ID_BARK: (104, 64, 45)}


# ================================================================== painters
def paint_boards(c):
    """Boards 0.2 m high on edge, weathered, in steel posts 3.2 m apart."""
    y0, h, n = BOARD_Y0, BOARD_H, 10
    c.paint(0, ATLAS, y0 - PAD, y0 + h + PAD, ID_BOARD, 1.0, 1.0, height=0.0)
    s, bay = h / n, ATLAS / 5.0
    for i in range(n):
        lo, hi = y0 + i * s - (PAD if i == 0 else 0), y0 + (i + 1) * s + (PAD if i == n - 1 else 0)
        for k in range(5):
            c.mul(k * bay, (k + 1) * bay, lo, hi, 1.0 + 0.24 * (float(atlas.hash_unit(41, i, k)) - 0.5))
        if i:
            c.paint(0, ATLAS, lo - 0.6, lo + 0.6, ID_BOARD, 0.50, 0.7, height=-0.015)
    sl = c.sl(0, ATLAS, y0 - PAD, y0 + h + PAD)
    c.shade[sl] *= 1.0 + 0.07 * atlas.noise(c, 42, 30.0, 0.9)[sl]
    for k in range(5):
        x = k * bay
        c.paint(x, x + 9.0, y0 - PAD, y0 + h + PAD, MK.ID_STEEL, 1.0, 1.0, height=0.08)
        c.mul(x + 9.0, x + 11.0, y0 - PAD, y0 + h + PAD, 0.70, ao=0.7)
        c.mul(x + 3.5, x + 5.5, y0 - PAD, y0 + h + PAD, 0.86)
    c.paint(0, ATLAS, y0 + h - 6.0, y0 + h + PAD, MK.ID_STEEL, 1.05, 1.0, height=0.08)


def paint_casing(c):
    """The conveyor's casing: ribbed sheet between two flashings, a hatch in
    every third metre."""
    y0, h = CASE_Y0, CASE_H * PPM
    MK.ribs(c, 0, ATLAS, y0 - PAD, y0 + h + PAD)
    c.paint(0, ATLAS, y0 - PAD, y0 + 7.0, MK.ID_EDGE, 0.96, 0.95, height=0.05)
    c.paint(0, ATLAS, y0 + h - 7.0, y0 + h + PAD, MK.ID_EDGE, 1.0, 1.0, height=0.05)
    c.mul(0, ATLAS, y0 + h - 9.0, y0 + h - 7.0, 0.72, ao=0.75)
    for i in range(4):
        x = i * 256.0
        for a, b in ((x, x + 2.5), (x + 253.5, x + 256.0)):
            c.paint(a, b, y0 + 7.0, y0 + h - 7.0, MK.ID_WALL, 0.80, 0.9, height=0.045)
        c.paint(x + 104, x + 152, y0 + 20, y0 + h - 20, MK.ID_WALL, 1.02, 1.0, height=0.05)
        for r in ((x + 103, x + 105, y0 + 20, y0 + h - 20), (x + 151, x + 153, y0 + 20, y0 + h - 20),
                  (x + 103, x + 153, y0 + 19, y0 + 21), (x + 103, x + 153, y0 + h - 21, y0 + h - 19)):
            c.mul(*r, 0.60, ao=0.7)


def loose(c, rect, kind, seed):
    """Chips, sawdust or bark over a rect: grain, clumps and runs."""
    sl = c.sl(*rect)
    c.mid[sl] = HEAP_ID[kind]
    fine, clump = {"chips": (0.9, 7.0), "sawdust": (0.6, 14.0), "bark": (1.4, 5.0)}[kind]
    a, b = {"chips": (0.13, 0.05), "sawdust": (0.05, 0.05), "bark": (0.22, 0.10)}[kind]
    n = a * atlas.noise(c, seed, fine)[sl] + b * atlas.noise(c, seed + 1, clump)[sl] \
        + 0.04 * atlas.noise(c, seed + 2, 60.0, 9.0)[sl]
    c.shade[sl] = np.clip(1.0 + n, 0.45, 1.35)
    c.ao[sl] = 1.0
    c.height[sl] = 0.05 * n


def paint_slab(c):
    """The floor from above: cast fields, tyre marks to the bays, and what
    the loader has spilled, one colour before each mouth."""
    x, y, w, h, p = R["slab"]
    c.paint(*bled(R["slab"]), MK.ID_CONC, 0.92, 1.0, height=0.0)
    for i in range(4):
        for j in range(3):
            c.mul(x + i * w / 4, x + (i + 1) * w / 4, y + j * h / 3, y + (j + 1) * h / 3,
                  1.0 + 0.10 * (float(atlas.hash_unit(51, i, j)) - 0.5))
    for i in range(1, 4):
        c.mul(x + i * w / 4 - 0.6, x + i * w / 4 + 0.6, y - PAD, y + h + PAD, 0.66, ao=0.8)
    for j in (1, 2):
        c.mul(x - PAD, x + w + PAD, y + j * h / 3 - 0.6, y + j * h / 3 + 0.6, 0.66, ao=0.8)
    sy, sx, Y, X = c.field(*bled(R["slab"]))
    m, q = np.broadcast_to((X - x) / p, Y.shape) if X.shape != Y.shape else (X - x) / p, (Y - y) / p
    blot, fine = atlas.noise(c, 52, 9.0)[sy, sx], atlas.noise(c, 53, 1.1)[sy, sx]
    for (a, b) in BAYS:                         # wheels, from the front edge into the bay
        for s in (-1.0, 1.0):
            d = np.abs(q - (a + b) / 2 - s * 0.95 - 0.12 * np.sin(m * 0.9 + a))
            c.shade[sy, sx] *= 1.0 - 0.20 * np.clip(1.0 - d / 0.32, 0.0, 1.0) * (0.7 + 0.3 * np.tanh(blot))
    mid, shade, height = c.mid[sy, sx], c.shade[sy, sx], c.height[sy, sx]
    for (kind, _z, _yc, toe, seed), (a, b) in zip(HEAPS, BAYS):
        off = np.maximum(np.abs(q - (a + b) / 2) - (b - a) / 2 * np.where(m < MOUTH, 0.75, 1.0), 0.0)
        thick = atlas.smoothstep(1.2, toe + 0.4, m) - 0.9 * off
        thick = np.where(m > MOUTH, np.where(off > 0, -9.0, thick), thick)
        on = (0.35 * blot + 0.90 * fine < 4.6 * (thick - 0.52)) & (m < REAR[0])
        mid = np.where(on, HEAP_ID[kind], mid)
        shade = np.where(on, 0.94 + (0.05 if kind == "sawdust" else 0.12) * fine, shade)
        height = np.where(on, 0.01, height)
    c.mid[sy, sx], c.shade[sy, sx], c.height[sy, sx] = mid, shade, height


def paint_head(c):
    """The drive head's side and the motor."""
    x, y, w, h, p = R["head"]
    c.paint(*bled(R["head"]), MK.ID_STEEL, 1.0, 1.0, height=0.0)
    for r in ((x - PAD, x + 5, y - PAD, y + h + PAD), (x + w - 5, x + w + PAD, y - PAD, y + h + PAD),
              (x - PAD, x + w + PAD, y - PAD, y + 5), (x - PAD, x + w + PAD, y + h - 5, y + h + PAD)):
        c.paint(*r, MK.ID_STEEL, 1.10, 1.0, height=0.03)
    c.disc(x + 0.55 * w, y + 0.62 * h, 20, MK.ID_STEEL, 0.72, 0.8, height=0.02)
    c.disc(x + 0.55 * w, y + 0.62 * h, 7, MK.ID_DARK, 1.5, 0.8, height=0.03)
    c.mul(x + 8, x + w - 8, y + 30, y + 32, 0.55, ao=0.7)
    x, y, w, h, p = R["motor"]
    c.paint(*bled(R["motor"]), MK.ID_STEEL, 0.80, 0.9, height=0.0)
    for i in range(9):
        c.mul(x + 6 + i * 5, x + 8 + i * 5, y - PAD, y + h + PAD, 0.60, ao=0.7)


# ==================================================================== checks
def check_regions():
    rects = {k: v[:4] for k, v in R.items()}
    rects.update({"patch_" + k: r for k, r in PATCHES.items()})
    bad = atlas.region_problems(rects, ATLAS, bands_top=CASE_Y0 + CASE_H * PPM)
    if PIPE_STRIP[1] + 6 > ATLAS:
        bad.append("the pipe strip leaves the sheet")
    if bad:
        raise ValueError("atlas layout: " + "; ".join(bad))


# =================================================================== weather
def weather(c):
    """Wet concrete feet, runs off the boards, dust on the casing, some rust."""
    M = MK
    w = weathering.Weather(c, clean=(M.ID_LAMP, ID_CHIP, ID_DUST, ID_BARK), steel=(M.ID_STEEL, M.ID_RAIL))
    w.grime(0.05)
    w.fade((M.ID_WALL, M.ID_EDGE, ID_BOARD), 0.10, 0.02)
    w.plinth(0, ATLAS, CONC_Y0, CONC_Y0 + Z_CONC * PPM, (M.ID_CONC,))
    w.splash(0, ATLAS, CONC_Y0, CONC_Y0 + 1.6 * PPM, (M.ID_CONC,), 0.30, 0.45, 0.22, 0.6)
    w.runs(0, ATLAS, BOARD_Y0, BOARD_Y0 + BOARD_H - 6, (ID_BOARD,), 0.20, 60.0)
    w.runs(0, ATLAS, CASE_Y0 + 7, CASE_Y0 + CASE_H * PPM - 7, (M.ID_WALL,), 0.14, 40.0)
    w.add("D", *bled(R["slab"]), lambda Y, X, nz: 0.06 + 0.16 * nz("blotch"), (M.ID_CONC,))
    for n in ("head", "motor"):
        w.add("R", *bled(R[n]), lambda Y, X, nz: 0.12 * nz("speck"), (M.ID_STEEL,))
    w.add("R", 0, ATLAS, BOARD_Y0, BOARD_Y0 + BOARD_H, lambda Y, X, nz: 0.14 * nz("speck"), (M.ID_STEEL,))


# ================================================================== painting
def paint(ss=atlas.SS):
    """Paint once: ids, shade, AO and height. Colour comes later, per variant."""
    check_regions()
    c = atlas.Canvas(ATLAS, ss, PPM)
    MK.concrete(c, CONC_Y0, Z_CONC * PPM, holes=(0.4, 1.1, 1.9, 2.6), joints=(1.5,))
    paint_boards(c)
    paint_casing(c)
    paint_slab(c)
    for k, q in enumerate(HEAPS):
        loose(c, bled(R[q[0]]), q[0], 60 + 5 * k)
    paint_head(c)
    spec = dict(MK.PATCH_SPEC, boards=(ID_BOARD, 0.95, 0.95), chips_=(ID_CHIP, 0.9, 1.0),
                sawdust_=(ID_DUST, 0.9, 1.0), bark_=(ID_BARK, 0.9, 1.0))
    atlas.paint_patches(c, PATCHES, {n: spec[n] for n in PATCHES})
    c.paint(0, ATLAS, PIPE_STRIP[0] - 6, PIPE_STRIP[1] + 6, MK.ID_RAIL, 1.0, 1.0, height=0.0)
    MK.grain(c)
    weather(c)
    c.pad()
    return c


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "export":
        for f in MK.export(ASSET, os.path.join(HERE, "export"), paint(), VARIANTS, SURFACE, FIXED):
            print(f)
    else:
        print(__doc__)
