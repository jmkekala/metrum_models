# SPDX-License-Identifier: GPL-3.0-or-later

"""tuuletusteline: the rug airing and washing-line frame's dimensions, atlas
and textures.

The numbers build.py builds from and the pixels they are painted into live
here together. Write the textures, from the repository root, before the
Blender build reads them:

    python3 props/yard/tuuletusteline/tuuletusteline_atlas.py export

Build frame: metres, Z up, the lines along Y between two hoops that stand
across X, the origin on the ground midway between them.
"""

import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
SCRIPTS = os.path.normpath(os.path.join(HERE, "..", "..", "..", "scripts"))
if SCRIPTS not in sys.path:
    sys.path.insert(0, SCRIPTS)
import atlas  # noqa: E402
import weathering  # noqa: E402
import yard_timber as YT  # noqa: E402

ASSET = "tuuletusteline"

# ================================================================ geometry
HX, HOOP_Y, HOOP_Z = 1.00, 1.80, 1.80     # outside half width, plane, top
TUBE, BAR, CORD = 0.024, 0.017, 0.003     # radii
CORNER = 0.16                             # the hoop's bend, on its axis
BAR_Z = 1.50                              # the second crossbar
TRAY_Z, TRAY_D, TRAY_X = 0.78, 0.30, 0.70 # the shelf outside the -Y hoop
SLAT_W, SLAT_T, SLATS = 0.062, 0.018, 4
LINES = (-0.80, -0.40, 0.0, 0.40, 0.80)
SAG = 0.05

# rugs: middle in x, width, the hoop's y, the tails under the bar (-Y, +Y)
RUGS = {"rug_a": (0.42, 0.72, HOOP_Y, 0.98, 0.84), "rug_b": (-0.40, 0.66, -HOOP_Y, 0.66, 0.76)}
RUG_T, RUG_R, RUG_HEM = 0.013, 0.043, 0.056  # thickness, outer radius on the bar, half width below
RUG_ARC = math.pi * RUG_R

SHEET_X, SHEET_Y, SHEET_H = -0.40, (-0.95, 0.75), 0.88
SHEET_WAVE = 0.055

# ================================================================== atlas
ID_TUBE, ID_SLAT, ID_SHEET, ID_BAND, ID_CORD, ID_DARK = 1, 2, 3, 4, 5, 6
ID_CREAM, ID_RED, ID_BLUE, ID_COAL, ID_OCHRE, ID_MOSS = 7, 8, 9, 10, 11, 12
RUG_IDS = (ID_CREAM, ID_RED, ID_BLUE, ID_COAL, ID_OCHRE, ID_MOSS)
CLEAN = RUG_IDS + (ID_SHEET, ID_BAND)
SURFACE = {ID_TUBE: (0.55, 0.0), ID_SLAT: (0.86, 0.0), ID_SHEET: (0.86, 0.0),
           ID_BAND: (0.86, 0.0), ID_CORD: (0.60, 0.0), ID_DARK: (0.95, 0.0)}
SURFACE.update({i: (0.95, 0.0) for i in RUG_IDS})
VARIANTS = {"galvanised": {ID_TUBE: (138, 141, 139)}, "green": {ID_TUBE: (56, 78, 62)}}
DEFAULT_VARIANT = "galvanised"
FIXED = {ID_SLAT: (140, 124, 104), ID_SHEET: (204, 202, 194), ID_BAND: (132, 152, 172),
         ID_CORD: (176, 178, 172), ID_DARK: (44, 42, 38), ID_CREAM: (184, 174, 152),
         ID_RED: (130, 64, 56), ID_BLUE: (78, 92, 111), ID_COAL: (66, 62, 62),
         ID_OCHRE: (164, 130, 78), ID_MOSS: (96, 110, 86)}

# a rug's stripes across it: (id, share), repeated mirrored along its length
STRIPES = {"rug_a": ((ID_CREAM, 3), (ID_RED, 2), (ID_CREAM, 1), (ID_BLUE, 4), (ID_COAL, 1),
                     (ID_CREAM, 2), (ID_RED, 1), (ID_BLUE, 1)),
           "rug_b": ((ID_MOSS, 3), (ID_CREAM, 1), (ID_OCHRE, 2), (ID_COAL, 1), (ID_CREAM, 3),
                     (ID_OCHRE, 1), (ID_MOSS, 1))}


def rug_len(name):
    return RUGS[name][3] + RUGS[name][4] + RUG_ARC


SHEET = YT.Sheet(
    strips={"tube": (0.15, 0.0, ID_TUBE), "slat": (SLAT_W, SLAT_T, ID_SLAT)},
    rects={"rug_a": (rug_len("rug_a"), RUGS["rug_a"][1]),
           "rug_b": (rug_len("rug_b"), RUGS["rug_b"][1]),
           "sheet": (SHEET_Y[1] - SHEET_Y[0], SHEET_H), "tray": (2 * TRAY_X, TRAY_D)},
    patches=("end", "dark", "cord", "metal", "hem_a", "hem_b", "hem_sheet"))
m = SHEET.m


def rug(c, name, seed):
    """Rag weave: weft stripes across the rug, each pick its own shade, and
    a knotted fringe at both ends."""
    x, y, w, h = SHEET.rects[name]
    sy, sx, Y, X = c.field(x, x + w, y, y + h)
    u = (X - x) / c.ppm
    total = w / c.ppm
    pick = np.floor(u / 0.016).astype(np.int64)
    # the stripes, their edges on whole picks, mirrored about the middle
    table = STRIPES[name]
    unit = 0.032
    period = sum(n for _, n in table)
    k = np.floor(np.abs(u - total / 2) / unit).astype(np.int64) % period
    ids = np.concatenate([[i] * n for i, n in table])
    c.mid[sy, sx] = ids[k]
    s = 0.90 + 0.20 * atlas.hash_unit(pick, seed)
    s = s * (1.0 + 0.05 * atlas.noise(c, seed + 1, 0.5, 2.5)[sy, sx])
    c.shade[sy, sx] = s.astype(np.float32)
    rib = np.abs((u / 0.032) % 1.0 - 0.5) * 2.0
    c.height[sy, sx] = (0.0025 * (1.0 - rib ** 2)).astype(np.float32)
    end = np.minimum(u, total - u)
    fringe = end < 0.05
    c.mid[sy, sx][fringe] = ID_CREAM
    gaps = fringe & (((Y - y) / c.ppm / 0.03) % 1.0 < 0.4)
    c.shade[sy, sx][gaps] *= 0.6


def paint(ss=atlas.SS):
    c = atlas.Canvas(SHEET.size, ss, SHEET.ppm)
    YT.strips(c, SHEET, plain=("tube",))
    y0, h = SHEET.rows["tube"]
    sy, sx, Y, X = c.field(0, c.size, y0, y0 + h)
    c.paint(0, c.size, y0, y0 + h, mid=ID_TUBE, shade=1.0, ao=1.0)
    # zinc's mottle, or paint a little uneven: faint in both
    c.shade[sy, sx] *= (1.0 + 0.035 * atlas.noise(c, 21, 2.0, 2.0)[sy, sx]).astype(np.float32)
    rug(c, "rug_a", 31)
    rug(c, "rug_b", 41)
    x, y, w, hh = SHEET.rects["sheet"]
    c.paint(x, x + w, y, y + hh, mid=ID_SHEET, shade=1.0, ao=1.0)
    for z in (0.07, 0.125):
        c.paint(x, x + w, y + m(z), y + m(z + 0.032), mid=ID_BAND)
    c.shade[c.sl(x, x + w, y, y + hh)] *= 1.0 + 0.012 * atlas.noise(c, 51, 4.0, 14.0)[
        c.sl(x, x + w, y, y + hh)]
    YT.boards(c, SHEET.rects["tray"], ID_SLAT, SLAT_W, (TRAY_D - SLATS * SLAT_W) / (SLATS - 1),
              seed=61, gap_mid=ID_DARK, gap_depth=0.002, gap_ao=0.9)
    atlas.paint_patches(c, SHEET.patches, {
        "end": (ID_SLAT, 0.8, 0.95), "dark": (ID_DARK, 1.0, 0.7), "cord": (ID_CORD, 1.0, 1.0),
        "metal": (ID_TUBE, 0.9, 1.0), "hem_a": (ID_BLUE, 0.85, 0.9),
        "hem_b": (ID_MOSS, 0.85, 0.9), "hem_sheet": (ID_SHEET, 0.95, 0.95)})
    weather(c)
    c.pad()
    return c


def weather(c):
    """The frame stands out all year: dirt and a trace of rust on the tubes,
    the shelf's slats greyed. The textiles are clean: they were just hung."""
    w = weathering.Weather(c, clean=CLEAN + (ID_CORD, ID_DARK))
    w.grime(0.02)
    y0, h = SHEET.rows["tube"]
    w.add("D", 0, c.size, y0, y0 + h, lambda Y, X, nz: 0.06 * (0.4 + 0.6 * nz("blotch")),
          (ID_TUBE,))
    w.add("R", 0, c.size, y0, y0 + h, lambda Y, X, nz: 0.10 * np.clip(nz("blotch") - 0.6, 0, 1),
          (ID_TUBE,))
    YT.weather_strips(w, SHEET, names=("slat",), sun=0.12, dirt=0.06)
    return w


def check_layout():
    out = SHEET.problems()
    if HOOP_Y + RUG_HEM + HOOP_Y + TRAY_D >= 4.0:
        out.append("the plan reaches 4 m")
    if HOOP_Z - RUGS["rug_b"][3] < TRAY_Z + 0.1:
        out.append("the rug over the shelf lies on it")
    if HOOP_Z - SAG - SHEET_H < 0.5:
        out.append("the sheet hangs near the ground")
    return out


if __name__ == "__main__":
    YT.run(sys.modules[__name__], HERE)
