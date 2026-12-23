# SPDX-License-Identifier: GPL-3.0-or-later

"""pihavalaisin_hattu: the yard lamp's dimensions, atlas and textures.

The numbers build.py builds from and the pixels they are painted into live
here together. Write the textures, from the repository root, before the
Blender build reads them:

    python3 props/lighting/pihavalaisin_hattu/pihavalaisin_atlas.py export

Build frame: metres, Z up, the origin on the ground on the pole's axis.

The sheet: "lens", a band as wide as the sheet that wraps once round the
ribbed cone; strips for the cast holder and the hat's rim; the hat from above
and from below as discs; and "pole", U its height and V half its girth, laid
twice, mirrored, so that it has no seam and its hatch shows once, on -Y.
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

ASSET = "pihavalaisin_hattu"

# ================================================================ geometry
R_LOW, R_TOP = 0.054, 0.030                    # the stepped pole's two tubes
Z_STEP, Z_NECK, Z_POLE = 1.00, 1.05, 3.12      # the shoulder; the pole ends in the holder
HOLDER = ((0.038, 3.08), (0.078, 3.17), (0.086, 3.19))       # (radius, z)
LENS = (0.158, 3.40)                           # the cone's upper edge
RIM = ((0.290, 3.385), (0.290, 3.398))
CROWN = (0.160, 3.462)
Z_TOP = 3.50
LENS_RUN = math.dist(HOLDER[-1], LENS)

# ================================================================== atlas
ID_POLE, ID_HEAD, ID_LENS, ID_UNDER, ID_DARK = 1, 2, 3, 4, 5
SURFACE = {ID_POLE: (0.52, 0.0), ID_HEAD: (0.50, 0.0), ID_LENS: (0.34, 0.0),
           ID_UNDER: (0.60, 0.0), ID_DARK: (0.90, 0.0)}
FIXED = {ID_LENS: (204, 205, 197), ID_UNDER: (168, 168, 162), ID_DARK: (30, 31, 32)}
VARIANTS = {"zinc": {ID_POLE: (138, 141, 139), ID_HEAD: (118, 121, 120)},
            "black": {ID_POLE: (42, 43, 45), ID_HEAD: (42, 43, 45)}}
DEFAULT_VARIANT = "zinc"

PPM = 128.0
RIBS = 96                                      # round the cone
LENS_PX = 60.0                                 # the band's rows up the cone
SHEET = YT.Sheet(strips={"lens": (LENS_PX / PPM, 0.0, ID_LENS), "holder": (0.125, 0.0, ID_HEAD),
                         "rim": (0.030, 0.0, ID_HEAD)},
                 rects={"pole": (Z_POLE, math.pi * R_LOW), "hat": (0.58, 0.58),
                        "below": (0.58, 0.58)},
                 patches=("metal",), size=512, ppm=PPM)
m = SHEET.m
HATCH = (0.55, 0.85, 0.040)                    # z0, z1, half width


def _disc(c, name, mid):
    x, y, w, _ = SHEET.rects[name]
    r = m(RIM[0][0])
    c.paint(x - 2, x + w + 2, y - 2, y + w + 2, mid=mid, shade=1.0, ao=1.0, height=0.0)
    return x + r, y + r


def paint(ss=atlas.SS):
    c = atlas.Canvas(SHEET.size, ss, SHEET.ppm)
    n = c.size
    # the cone: moulded ribs, and the lamp and its fittings a shade behind them
    y0, h = SHEET.rows["lens"]
    sy, sx, Y, X = c.field(0, n, y0, y0 + h)
    v = np.clip((Y - y0) / LENS_PX, 0.0, 1.0)
    rib = 0.5 + 0.5 * np.cos(2 * math.pi * X * RIBS / n)
    c.mid[sy, sx] = ID_LENS
    c.shade[sy, sx] = ((0.80 + 0.20 * rib) * (1.0 - 0.20 * atlas.smoothstep(0.75, 1.0, v))
                       * (1.0 - 0.10 * np.exp(-((v - 0.45) / 0.22) ** 2))).astype(np.float32)
    c.ao[sy, sx] = (1.0 - 0.45 * atlas.smoothstep(0.70, 1.0, v)).astype(np.float32)
    c.height[sy, sx] = (0.0025 * rib).astype(np.float32)
    # two moulding lines round it
    for k in (0.33, 0.68):
        c.mul(0, n, y0 + k * LENS_PX - 0.5, y0 + k * LENS_PX + 0.5, 0.84)
    # the holder: V from its foot, a clamping ring at the top
    y0, h = SHEET.rows["holder"]
    c.paint(0, n, y0, y0 + h, mid=ID_HEAD, shade=1.0, ao=1.0)
    c.mul(0, n, y0 + m(0.092), y0 + m(0.092) + 1.0, 0.65, ao=0.6)
    c.mul(0, n, y0, y0 + 1.5, 0.75, ao=0.6)
    for k in (0.25, 0.75):                     # its clamping screws
        c.disc(k * n + 9, y0 + m(0.022), 1.3, mid=ID_DARK, height=0.002)
    y0, h = SHEET.rows["rim"]
    c.paint(0, n, y0, y0 + h, mid=ID_HEAD, shade=1.0, ao=1.0)
    # the hat from above: a pressed edge, three caps, the middle nut
    cx, cy = _disc(c, "hat", ID_HEAD)
    c.disc(cx, cy, m(0.262), shade=0.92, inner=m(0.246), height=0.0008)
    c.disc(cx, cy, m(0.246), shade=1.0, height=0.0016)
    for k in range(3):
        a = 2 * math.pi * (k / 3 + 0.08)
        c.disc(cx + m(0.115) * math.cos(a), cy + m(0.115) * math.sin(a), 1.7, shade=0.68)
        c.disc(cx + m(0.115) * math.cos(a), cy + m(0.115) * math.sin(a), 1.1, shade=1.1, height=0.005)
    c.disc(cx, cy, 2.2, shade=0.75)
    c.disc(cx, cy, 1.4, shade=1.1, height=0.006)
    # and from below, white, darker toward the cone
    cx, cy = _disc(c, "below", ID_UNDER)
    c.disc(cx, cy, m(0.175), shade=0.72, ao=0.55)
    c.disc(cx, cy, m(0.300), shade=0.80, inner=m(0.276), height=0.002)

    # the pole: U height, V from the back round to the front
    x, y, w, h = SHEET.rects["pole"]
    c.paint(x - 2, x + w + 2, y - 2, y + h + 2, mid=ID_POLE, shade=1.0, ao=1.0, height=0.0)
    sl = c.sl(x - 2, x + w + 2, y - 2, y + h + 2)
    c.shade[sl] *= (1.0 + 0.05 * atlas.noise(c, 31, 2.6, 2.2)[sl]).astype(np.float32)
    c.mul(x + m(Z_STEP) - 0.8, x + m(Z_STEP) + 0.6, y - 2, y + h + 2, 0.80, ao=0.8)
    c.mul(x + m(Z_NECK) - 0.6, x + m(Z_NECK) + 0.8, y - 2, y + h + 2, 0.78, ao=0.7)
    z0, z1, half = HATCH
    a, b, q = x + m(z0), x + m(z1), y + m(math.pi * R_LOW) - m(half)
    c.paint(a, b, q, y + h + 2, height=0.002)
    for r in ((a - 0.6, b + 0.6, q - 0.6, q + 0.5), (a - 0.6, a + 0.5, q, y + h + 2),
              (b - 0.5, b + 0.6, q, y + h + 2)):
        c.paint(*r, mid=ID_DARK, shade=1.6, ao=0.6, height=-0.002)
    c.disc(b - m(0.035), y + m(math.pi * R_LOW), 1.3, mid=ID_DARK, shade=1.0)
    atlas.paint_patches(c, SHEET.patches, {"metal": (ID_POLE, 0.8, 0.8)})

    we = weathering.Weather(c, clean=(ID_DARK,))
    we.grime(0.05)
    we.add("D", x - 2, x + w + 2, y - 2, y + h + 2, lambda Y, X, nz: 0.38 * np.exp(-np.maximum(X - x, 0) / m(0.14))
           * (0.5 + 0.5 * nz("blotch")), (ID_POLE,))
    we.add("R", x - 2, x + w + 2, y - 2, y + h + 2, lambda Y, X, nz: 0.30 * np.exp(-np.maximum(X - x, 0) / m(0.05))
           * nz("blotch"), (ID_POLE,))
    y0, h = SHEET.rows["lens"]                 # dust, and what has fallen to the cone's foot
    we.add("D", 0, n, y0, y0 + h, lambda Y, X, nz: 0.08 * nz("blotch") + 0.34 * np.exp(-(Y - y0) / 7.0)
           * (0.5 + 0.5 * nz("blotch")), (ID_LENS,))
    hx, hy, hw, _ = SHEET.rects["hat"]
    we.add("D", hx - 2, hx + hw + 2, hy - 2, hy + hw + 2, lambda Y, X, nz: 0.06 + 0.20 * nz("blotch"), (ID_HEAD,))
    we.add("G", hx - 2, hx + hw + 2, hy - 2, hy + hw + 2, lambda Y, X, nz: 0.10 * nz("big"), (ID_HEAD,))
    we.fade((ID_HEAD,), 0.10, 0.04)
    c.pad()
    return c


# The light, linear RGB: a warm white, its channels far enough apart that the
# mask reads as a lamp and never as a window's neutral grey.
WARM = np.array((1.0, 0.80, 0.55), np.float32)


def light(c):
    """The lit cone: brightest round the lamp in its middle, the ribs showing,
    fading a little to its foot and head; every other texel black."""
    n = c.size * c.ss
    ax = (np.arange(n) + 0.5) / c.ss
    Y, X = np.meshgrid(ax, ax, indexing="ij")
    y0, h = SHEET.rows["lens"]
    v = np.clip((Y - y0) / LENS_PX, 0.0, 1.0)
    rib = 0.5 + 0.5 * np.cos(2 * math.pi * X * RIBS / c.size)
    k = (0.42 + 0.58 * np.exp(-((v - 0.52) / 0.30) ** 2)) * (0.82 + 0.18 * rib)
    k = np.where(c.mid == ID_LENS, k, 0.0).astype(np.float32)
    return atlas.linear_to_srgb(atlas.box(k[..., None] * WARM, c.ss))


def check_layout():
    out = SHEET.problems()
    if not Z_STEP < Z_NECK < HOLDER[0][1] < Z_POLE < HOLDER[-1][1] < RIM[0][1] < LENS[1] < CROWN[1] < Z_TOP:
        out.append("the heights are out of order")
    if HATCH[2] > math.pi * R_LOW / 2:
        out.append("the hatch runs round the pole's side")
    return out


if __name__ == "__main__":
    if sys.argv[1:] == ["export"]:
        path = os.path.join(HERE, "export", ASSET + "_emission.png")
        os.makedirs(os.path.dirname(path), exist_ok=True)
        print(atlas.save(light(paint()), path))
    YT.run(sys.modules[__name__], HERE)
