# SPDX-License-Identifier: GPL-3.0-or-later

"""pyorateline_kaaret: the bicycle rack's dimensions, atlas and textures.

The numbers build.py builds from and the pixels they are painted into live
here together. Write the textures, from the repository root, before the
Blender build reads them:

    python3 props/street_furniture/pyorateline_kaaret/pyorateline_kaaret_atlas.py export

Build frame: metres, Z up, the run along X, the bicycles along Y, the origin
on the ground at the run's middle.
"""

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

ASSET = "pyorateline_kaaret"

# ================================================================ geometry
LENGTH, BIKES = 4.00, 8                   # one run, repeated end to end at this pitch
PITCH = LENGTH / BIKES
RAIL, RAIL_Y = 0.040, 0.24                # square tube on the ground; its axis
HOOP_R = 0.0135                           # 27 mm tube
HOOP_Z = (0.80, 0.62)                     # tops, by turns: handlebars clear each other
HOOP_TOP_Y = 0.16                         # half width at the top, where the lines meet
BEND = 0.055                              # cut off either side of that corner

# ================================================================== atlas
ID_ZINC = 1
SURFACE = {ID_ZINC: (0.55, 0.0)}
VARIANTS = {"galvanised": {ID_ZINC: (138, 141, 139)}}
DEFAULT_VARIANT = "galvanised"
FIXED = {}

# 256 px is 4 m: a rail's strip runs its whole length once and meets itself
# at the next run
SHEET = YT.Sheet(strips={"tube": (0.10, 0.0, ID_ZINC), "rail": (RAIL, RAIL, ID_ZINC)},
                 rects={}, patches=("metal",), size=256)
m = SHEET.m


def hoop_x(i):
    return -LENGTH / 2 + (i + 0.5) * PITCH


def paint(ss=atlas.SS):
    c = atlas.Canvas(SHEET.size, ss, SHEET.ppm)
    n = c.size
    for k, name in enumerate(SHEET.strips):
        y0, h = SHEET.rows[name]
        c.paint(0, n, y0, y0 + h, mid=ID_ZINC, shade=1.0, ao=1.0)
        sl = c.sl(0, n, y0, y0 + h)
        c.shade[sl] *= (1.0 + 0.045 * atlas.noise(c, 31 + k, 1.5, 1.5)[sl]).astype(np.float32)
    # weld shadow on the rail's top round each hoop's foot, and its bolts
    a, b = SHEET.faces("rail")[0]
    for i in range(BIKES):
        x = m(hoop_x(i) + LENGTH / 2)
        c.mul(x - 1.6, x + 1.6, a, b, 0.88, ao=0.8)
    for i in range(0, BIKES, 2):
        x = m(hoop_x(i) + PITCH / 2 + LENGTH / 2)
        c.paint(x - 0.8, x + 0.8, (a + b) / 2 - 0.8, (a + b) / 2 + 0.8, mid=ID_ZINC, shade=0.90,
                height=0.004)
    atlas.paint_patches(c, SHEET.patches, {"metal": (ID_ZINC, 0.9, 1.0)})
    w = weathering.Weather(c)
    w.grime(0.02)
    for name, dirt in (("tube", 0.06), ("rail", 0.20)):
        y0, h = SHEET.rows[name]
        w.add("D", 0, n, y0, y0 + h, lambda Y, X, nz, d=dirt: d * (0.4 + 0.6 * nz("blotch")),
              (ID_ZINC,))
        w.add("R", 0, n, y0, y0 + h, lambda Y, X, nz: 0.10 * np.clip(nz("blotch") - 0.6, 0, 1),
              (ID_ZINC,))
    c.pad()
    return c


def check_layout():
    out = SHEET.problems()
    if abs(m(LENGTH) - SHEET.size) > 1e-6:
        out.append("the rail's strip does not run the sheet once")
    if hoop_x(0) - HOOP_R < -LENGTH / 2:
        out.append("a hoop leaves the run")
    return out


if __name__ == "__main__":
    YT.run(sys.modules[__name__], HERE)
