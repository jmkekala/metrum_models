# SPDX-License-Identifier: GPL-3.0-or-later

"""Texture set of lipeasailiot_nelikko, and the numbers its mesh shares.

    python3 facade_atlas.py export

writes export/: an albedo per colour, and one ORM, normal map and emission
mask for both of them. build.py imports this module, so the layout and the
tanks' places are stated here once.

Build frame: x along the front from its left end, 0..11.5; y from the front
plane back, 0..24.4; z up.

The sheet: three bands the width of the atlas that go once round what they
cover (the tanks' cladding, 12 m of it, hung from the roof's edge so that a
lower tank shows its upper part; the darker top of one tank; the bund's
concrete, which wraps every 16 m); over them the bund's floor and a tank's
roof from above, the pump shelter's sheet, and flat cells. The set's painters
are scripts/mill_kit.py's.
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

ASSET = "lipeasailiot_nelikko"
DEFAULT_VARIANT = "white_grey"
VARIANTS = MK.PULP

# ================================================================== the plan
XE, YE = 11.5, 24.4
# name -> middle x, y, radius, height of the shell, where its cladding starts round it
TANKS = {"low_left": (3.00, 3.40, 2.50, 9.0, 0.10), "low_right": (8.45, 4.65, 2.50, 9.0, 0.45),
         "tall_front": (7.15, 11.25, 3.75, 12.0, 0.70), "tall_rear": (7.15, 19.95, 3.75, 12.0, 0.25)}
BANDED, BAND_H = "tall_front", 3.6              # the tank with the darker top, and how far down it goes
BUND_T, BUND_H = 0.25, 0.90
SHELTER = (6.5, 10.0, 0.45, 1.70, 2.5)          # the pump shelter: x, x, y, y, its eave's height
RACK_X = (0.70, 1.95)                           # the pipe rack's legs, along the left side

# ==================================================================== layout
CLAD_H, CLAD_P, CLAD_Y0 = 12.0, 40.0, 6.0
DARK_Y0 = CLAD_Y0 + CLAD_H * CLAD_P + 11.0
CONC_Y0 = DARK_Y0 + BAND_H * CLAD_P + 11.0
_Y = float(np.ceil(CONC_Y0 + BUND_H * PPM + 10.0))
R, _t0 = MK.shelves([{"floor": size(YE, XE, 17.0), "roof": size(7.6, 7.6, 26.0),
                      "sheet": size(SHELTER[1] - SHELTER[0], 2.6)}], _Y)
_x = R["sheet"][0] + 4.0
PATCHES = MK.patch_row(("edge", "wall", "dark", "steel", "steeld", "conc", "conct", "rail"), R["sheet"][1] + 178, x=_x)
_x = R["sheet"][0] + R["sheet"][2] + 12.0
PATCHES.update(MK.patch_row(("lamp", "clad", "cladd", "grate", "cab"), R["sheet"][1] + 8, x=_x))
PIPE_STRIP = (_t0 + 8.0, _t0 + 18.0)            # the ladders' paint, full rows

# ================================================================= materials
ID_DARKCLAD = MK.ID_FOOT                        # the darker top is the set's painted foot colour


# ================================================================== painters
def paint_shell(c, y0, h, mid, seed):
    """Insulated cladding once round a tank: courses 1.2 m high, lapped and
    riveted, their upright joints staggered, and a flashing at the top."""
    y1, q = y0 + h * CLAD_P, 1.2 * CLAD_P
    c.paint(0, ATLAS, y0 - PAD, y1 + PAD, mid, 1.0, 1.0, height=0.0)
    n = int(round(h / 1.2))
    for j in range(n):
        a, b = y0 + j * q - (PAD if j == 0 else 0), y0 + (j + 1) * q + (PAD if j == n - 1 else 0)
        for i in range(16):
            x = i * 64.0 + (32.0 if j % 2 else 0.0)
            f = 1.0 + 0.075 * (float(atlas.hash_unit(seed, i, j)) - 0.5)
            for u0, u1 in ((x, min(x + 64, ATLAS)),) + (((0.0, x + 64 - ATLAS),) if x + 64 > ATLAS else ()):
                c.mul(u0, u1, a, b, f)
            c.paint(x, x + 1.1, a, b, shade=0.72 * f, ao=0.85, height=-0.006)
        if j:
            c.paint(0, ATLAS, a - 0.8, a + 0.6, shade=0.62, ao=0.75, height=-0.008)
            c.paint(0, ATLAS, a + 0.6, a + 3.0, shade=1.05, ao=1.0, height=0.008)
    k = y1 - 0.22 * CLAD_P
    c.paint(0, ATLAS, k, y1 + PAD, MK.ID_EDGE, 1.0, 1.0, height=0.03)
    c.mul(0, ATLAS, k - 2.0, k, 0.70, ao=0.75)


def paint_gauge(c):
    """What a shell carries besides: the level gauge's board, and the skirt
    under the lowest course."""
    y0 = CLAD_Y0
    x = 640.0
    c.paint(x, x + 9.0, y0 + 0.9 * CLAD_P, y0 + 11.5 * CLAD_P, MK.ID_CAB, 1.0, 1.0, height=0.05)
    for z in np.arange(1.4, 11.3, 0.5):
        c.mul(x + 1.5, x + (7.5 if abs(z % 1.0 - 0.4) < 0.01 else 5.0), y0 + z * CLAD_P, y0 + z * CLAD_P + 1.6, 0.35)
    c.mul(x + 9.0, x + 10.5, y0 + 0.9 * CLAD_P, y0 + 11.5 * CLAD_P, 0.75, ao=0.8)
    c.paint(0, ATLAS, y0 - PAD, y0 + 0.30 * CLAD_P, MK.ID_STEEL, 0.75, 0.8, height=-0.02)


def paint_roof(c):
    """A cone roof from above: sheets lapped along the radii, and a hatch."""
    x, y, w, h, p = R["roof"]
    c.paint(*bled(R["roof"]), MK.ID_CLAD, 0.96, 1.0, height=0.0)
    m, k = (x + w / 2, y + h / 2), 16
    sy, sx, Y, X = c.field(*bled(R["roof"]))
    dx, dy = np.broadcast_arrays(X - m[0], Y - m[1])
    a, r = (np.arctan2(dy, dx) / (2 * np.pi) * k) % k, np.hypot(dx, dy)
    tone = np.array([1.0 + 0.08 * (float(atlas.hash_unit(33, i)) - 0.5) for i in range(k)])
    c.shade[sy, sx] *= tone[np.minimum(a.astype(int), k - 1)]
    seam = np.minimum(a % 1.0, 1.0 - a % 1.0) * 2 * np.pi * r / k < 0.6
    c.shade[sy, sx] *= np.where(seam & (r > 6), 0.72, 1.0)
    c.height[sy, sx] += np.where(seam & (r > 6), 0.01, 0.0)
    c.shade[sy, sx] *= np.where(np.abs(r - 0.443 * w) < 0.7, 0.70, 1.0)     # the ledge's inner edge
    q = 0.32 * p
    hx, hy = m[0] + 1.9 * p, m[1] - 0.8 * p
    c.paint(hx - q, hx + q, hy - q, hy + q, MK.ID_EDGE, 0.95, 1.0, height=0.04)
    c.mul(hx - q, hx + q, hy - q, hy - q + 1.2, 0.6)
    c.mul(hx - q - 1.2, hx - q, hy - q, hy + q, 0.7)


def paint_floor(c):
    """The bund's floor from above, U along the depth: cast fields, a drain,
    damp round the tanks' feet, and dark stains where liquor has dripped."""
    x, y, w, h, p = R["floor"]
    c.paint(*bled(R["floor"]), MK.ID_CONC, 0.88, 0.95, height=0.0)
    for i in range(6):
        for j in range(2):
            c.mul(x + i * w / 6, x + (i + 1) * w / 6, y + j * h / 2, y + (j + 1) * h / 2,
                  1.0 + 0.10 * (float(atlas.hash_unit(51, i, j)) - 0.5))
        if i:
            c.mul(x + i * w / 6 - 0.5, x + i * w / 6 + 0.5, y - PAD, y + h + PAD, 0.70, ao=0.8)
    c.mul(x - PAD, x + w + PAD, y + h / 2 - 0.5, y + h / 2 + 0.5, 0.70, ao=0.8)
    sy, sx, Y, X = c.field(*bled(R["floor"]))
    d, u = np.broadcast_arrays((X - x) / p, (Y - y) / p)
    blot = atlas.noise(c, 52, 9.0)[sy, sx]
    near = np.full(d.shape, 9.0)
    for cx, cy, r, _h, _o in TANKS.values():
        near = np.minimum(near, np.abs(np.hypot(u - cx, d - cy) - r))
    c.shade[sy, sx] *= 1.0 - 0.28 * np.clip(1.0 - near / 0.7, 0.0, 1.0)
    c.ao[sy, sx] *= 1.0 - 0.30 * np.clip(1.0 - near / 0.9, 0.0, 1.0)
    for px, py, r in ((3.0, 11.2, 1.3), (2.9, 19.8, 1.1), (8.0, 1.2, 1.6), (1.3, 7.2, 0.9), (1.4, 23.2, 1.0)):
        k = np.clip(1.25 - np.hypot(u - px, d - py) / r + 0.35 * blot, 0.0, 1.0)
        c.shade[sy, sx] *= 1.0 - 0.34 * k


def paint_sheet(c):
    x, y, w, h, _p = R["sheet"]
    MK.ribs(c, x - PAD, x + w + PAD, y - PAD, y + h + PAD, x_ref=x)
    c.paint(x - PAD, x + w + PAD, y - PAD, y + 5.0, MK.ID_EDGE, 0.9, 0.9, height=0.04)


# ==================================================================== checks
def check_regions():
    rects = {k: v[:4] for k, v in R.items()}
    rects.update({"patch_" + k: r for k, r in PATCHES.items()})
    bad = atlas.region_problems(rects, ATLAS, bands_top=CONC_Y0 + BUND_H * PPM)
    if PIPE_STRIP[1] + 6 > ATLAS:
        bad.append("the ladders' strip leaves the sheet")
    if bad:
        raise ValueError("atlas layout: " + "; ".join(bad))


# =================================================================== weather
def weather(c):
    """Runs from the roofs' edges, a splashed foot, rust at the skirt, wet
    concrete."""
    M = MK
    w = weathering.Weather(c, clean=(M.ID_LAMP, M.ID_CAB), steel=(M.ID_STEEL, M.ID_RAIL, M.ID_CLAD))
    w.grime(0.05)
    w.fade((M.ID_WALL, M.ID_EDGE, M.ID_CLAD, M.ID_FOOT), 0.08, 0.02)
    w.wash((M.ID_CLAD, M.ID_FOOT), 0.014)
    for y0, h in ((CLAD_Y0, CLAD_H), (DARK_Y0, BAND_H)):
        w.runs(0, ATLAS, y0, y0 + (h - 0.22) * CLAD_P, (M.ID_CLAD, M.ID_FOOT), 0.30, 150.0)
        for j in range(1, int(round(h / 1.2))):
            w.runs(0, ATLAS, y0, y0 + j * 1.2 * CLAD_P, (M.ID_CLAD, M.ID_FOOT), 0.05, 16.0)
    w.splash(0, ATLAS, CLAD_Y0, CLAD_Y0 + 1.8 * CLAD_P, (M.ID_CLAD, M.ID_STEEL), 0.22, 0.4, 0.12, 0.6, ppm=CLAD_P)
    w.plinth(0, ATLAS, CONC_Y0, CONC_Y0 + BUND_H * PPM, (M.ID_CONC,))
    w.splash(0, ATLAS, CONC_Y0, CONC_Y0 + BUND_H * PPM, (M.ID_CONC,), 0.12, 0.45, 0.22, 0.6)
    w.add("D", *bled(R["floor"]), lambda Y, X, nz: 0.10 + 0.20 * nz("blotch"), (M.ID_CONC,))
    w.add("D", *bled(R["roof"]), lambda Y, X, nz: 0.05 + 0.16 * nz("blotch"), (M.ID_CLAD,))
    x, y, rw, rh, _p = R["sheet"]
    w.runs(x - PAD, x + rw + PAD, y, y + rh + PAD, (M.ID_WALL,), 0.16, 60.0)


# ================================================================== painting
def paint(ss=atlas.SS):
    """Paint once: ids, shade, AO and height. Colour comes later, per variant."""
    check_regions()
    c = atlas.Canvas(ATLAS, ss, PPM)
    paint_shell(c, CLAD_Y0, CLAD_H, MK.ID_CLAD, 17)
    paint_gauge(c)
    paint_shell(c, DARK_Y0, BAND_H, ID_DARKCLAD, 18)
    MK.concrete(c, CONC_Y0, BUND_H * PPM, holes=(0.45,), joints=())
    paint_floor(c)
    paint_roof(c)
    paint_sheet(c)
    spec = dict(MK.PATCH_SPEC, grate=(MK.ID_CAB, 0.52, 0.85))
    atlas.paint_patches(c, PATCHES, {n: spec[n] for n in PATCHES})
    c.paint(0, ATLAS, PIPE_STRIP[0] - 6, PIPE_STRIP[1] + 6, MK.ID_RAIL, 1.0, 1.0, height=0.0)
    MK.grain(c)
    weather(c)
    c.pad()
    return c


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "export":
        for f in MK.export(ASSET, os.path.join(HERE, "export"), paint(), VARIANTS,
                           dusty=(MK.ID_WALL, MK.ID_EDGE, MK.ID_STEEL, MK.ID_CLAD, MK.ID_FOOT)):
            print(f)
    else:
        print(__doc__)
