# SPDX-License-Identifier: GPL-3.0-or-later

"""The numbers of pihavalomasto_kolme_valoa and its 512 atlas: albedos, ORM,
normal map and emission.

    python3 pihavalomasto_atlas.py export      # bakes the textures into export/
    python3 pihavalomasto_atlas.py             # checks the layout

The colours, the surfaces and the light's own colour are the car park poles',
read from scripts/pysakointivalaisin.py, so that the two kinds of lamp stand
in one zinc.

Build frame: metres, z up, the pole's axis at the origin, the ground at z = 0,
the lights toward -Y. A head's numbers are (a, t, h): metres out from the
crossbar's axis along the head's own plane, along the crossbar from the head's
middle, and square to the plane. The plane rises TILT toward the front.

The pole is unrolled in two halves side by side, V the height, with a ring in
the mesh where they meet; nothing on it repeats.
"""

import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "scripts"))
import atlas  # noqa: E402
import pysakointivalaisin as PV  # noqa: E402  (the car park poles)
import weathering  # noqa: E402
import yard_timber as YT  # noqa: E402

ASSET = "pihavalomasto_kolme_valoa"
ID_POLE, ID_HEAD, ID_CONC, ID_GLASS, ID_LED = PV.ID_POLE, PV.ID_HEAD, PV.ID_CONC, PV.ID_GLASS, PV.ID_LED
ID_LABEL, ID_DARK = PV.ID_LABEL, PV.ID_DARK
SURFACE, FIXED, VARIANTS = PV.SURFACE, PV.FIXED, PV.VARIANTS
DEFAULT_VARIANT, CLEAN = PV.DEFAULT_VARIANT, PV.CLEAN

# ================================================================ geometry
R_COLLAR, Z_COLLAR, CHAMFER = 0.30, 0.15, 0.02
R_FOOT, R_TOP = 0.084, 0.038                # the pole, 168 mm at the foot, 76 at the top
Z_BAR, BAR, BAR_X = 11.973, 0.05, 1.20      # the crossbar: its axis, half its section, half its length
Z_SEAM = 6.0                                # where the sheet's two halves of the pole meet
Z_SLEEVE, R_SLEEVE = 11.65, 0.056           # the saddle that carries the crossbar
TILT = math.radians(10.0)
HEADS = (-1.0, 0.0, 1.0)
A0, A1, HALF = 0.14, 0.74, 0.41             # a head's rear and front edge, half its width
H_LOW, H_MID, H_TOP = -0.05, 0.01, 0.05     # its underside, shoulder and crown
LENS = (0.19, 0.69, 0.35)                   # the glass: a from, a to, half its width
NECKS = (-0.15, 0.15)                       # its two brackets, t


def r_pole(z):
    """The pole's true radius at height z."""
    return R_FOOT + (R_TOP - R_FOOT) * (z - Z_COLLAR) / (Z_BAR - Z_COLLAR)


# ================================================================== atlas
HD = 128.0                                  # texels/m of the heads and the collar's top
GIRTH = 2 * math.pi * R_FOOT
_K = HD / 64.0
SHEET = YT.Sheet(strips={}, size=512, ppm=64.0, gap=6,
                 rects={"pole_low": (GIRTH, Z_SEAM), "pole_high": (GIRTH, Z_BAR - Z_SEAM),
                        "bar": (8 * BAR, 2 * BAR_X),
                        "collar_side": (2 * math.pi * R_COLLAR, Z_COLLAR),
                        "collar_top": (_K * 2 * R_COLLAR, _K * 2 * R_COLLAR),
                        "head_top": (_K * 2 * HALF, _K * (A1 - A0)),
                        "head_under": (_K * 2 * HALF, _K * (A1 - A0))},
                 patches=("head_side", "under", "cap", "neck"))
m = SHEET.m


def head_px(name, a, t):
    x, y, _, _ = SHEET.rects[name]
    return x + (t + HALF) * HD, y + (a - A0) * HD


def flood(c, name, mid, shade=1.0):
    x, y, w, h = SHEET.rects[name]
    c.paint(x - 3, x + w + 3, y - 3, y + h + 3, mid, shade, 1.0, 0.0)
    return x, y, w, h


def paint(ss=atlas.SS):
    c = atlas.Canvas(SHEET.size, ss, SHEET.ppm)
    paint_pole(c)
    paint_collar(c)
    paint_head(c)
    atlas.paint_patches(c, SHEET.patches, {
        "head_side": (ID_HEAD, 0.94, 0.95), "under": (ID_CONC, 0.5, 0.4),
        "cap": (ID_POLE, 0.92, 1.0), "neck": (ID_POLE, 0.90, 0.9)}, bleed=2)
    zinc = c.mid == ID_POLE                 # the spangle gone dull, in patches
    c.shade[zinc] *= (1.0 + 0.035 * atlas.noise(c, 21, 9.0, 7.0)
                      + 0.030 * atlas.noise(c, 22, 1.6, 1.6))[zinc]
    conc = c.mid == ID_CONC
    c.shade[conc] *= (1.0 + 0.05 * atlas.noise(c, 23, 3.0) + 0.04 * atlas.noise(c, 24, 0.8))[conc]
    weather(c)
    c.pad()
    return c


def paint_pole(c):
    """The service hatch toward +Y with a number plate over it, a seam where
    the two lengths of pole slip together, the saddle's lower edge."""
    x, y, w, h = flood(c, "pole_low", ID_POLE)
    c.mul(x - 3, x + w + 3, y, y + m(Z_COLLAR + 0.05), 0.88, ao=0.75)
    q = x + 0.25 * w                        # the +Y side
    z0, z1, half = 0.70, 1.20, 0.048
    c.rounded_rect(q - m(half + .014), y + m(z0 - .014), m(2 * half + .028), m(z1 - z0 + .028),
                   m(0.022), ID_POLE, 0.60, 0.7, -0.002)
    c.rounded_rect(q - m(half), y + m(z0), m(2 * half), m(z1 - z0), m(0.016), ID_POLE, 1.04, 1.0,
                   0.001)
    for z in (z0 + 0.05, z1 - 0.05):
        c.disc(q, y + m(z), 0.7, ID_DARK, 1.0, 0.8)
    c.paint(q - m(0.045), q + m(0.045), y + m(1.80), y + m(1.92), ID_LABEL, 1.0, 1.0, 0.001)
    c.paint(q - m(0.028), q + m(0.028), y + m(1.84), y + m(1.88), ID_DARK, 1.6, 1.0, 0.001)
    z = 5.60                                # the slip joint: the upper length over the lower
    c.paint(x - 3, x + w + 3, y + m(z), y + h + 3, height=0.002)
    c.mul(x - 3, x + w + 3, y + m(z) - 1.0, y + m(z), 0.72, ao=0.75)
    x, y, w, h = flood(c, "pole_high", ID_POLE)
    c.paint(x - 3, x + w + 3, y - 3, y + h + 3, height=0.002)
    e = y + m(Z_SLEEVE - Z_SEAM)
    c.mul(x - 3, x + w + 3, e - 1.0, e, 0.80, ao=0.8)
    x, y, w, h = flood(c, "bar", ID_POLE)
    for t in HEADS:                         # the clamps of each head's brackets
        for n in NECKS:
            v = y + m(BAR_X + t + n)
            c.paint(x - 3, x + w + 3, v - m(0.035), v + m(0.035), ID_POLE, 0.84, 0.9, 0.002)
    c.paint(x - 3, x + w + 3, y + m(BAR_X - 0.07), y + m(BAR_X + 0.07), ID_POLE, 0.88, 0.9, 0.002)


def paint_collar(c):
    """The concrete footing's head and, on its top, the pole's base plate
    with four anchor bolts. Its top is drawn at HD, heights doubled."""
    x, y, w, h = flood(c, "collar_side", ID_CONC, 0.96)
    c.mul(x - 3, x + w + 3, y - 3, y + 1.5, 0.85, ao=0.8)
    x, y, w, h = flood(c, "collar_top", ID_CONC)
    cx, cy, p = x + w / 2, y + h / 2, HD
    c.rounded_rect(cx - 0.190 * p, cy - 0.190 * p, 0.38 * p, 0.38 * p, 0.03 * p, ID_CONC, 0.72, 0.7)
    c.rounded_rect(cx - 0.180 * p, cy - 0.180 * p, 0.36 * p, 0.36 * p, 0.02 * p, ID_POLE, 0.95, 1.0,
                   0.030)
    for i in (-1, 1):
        for j in (-1, 1):
            c.disc(cx + i * 0.135 * p, cy + j * 0.135 * p, 0.033 * p, ID_POLE, 0.70, 0.75, height=0.03)
            c.disc(cx + i * 0.135 * p, cy + j * 0.135 * p, 0.022 * p, ID_POLE, 1.02, 1.0, height=0.05)
    c.disc(cx, cy, (R_FOOT + 0.015) * p, ID_POLE, 0.70, 0.65)


def paint_head(c):
    """A head from above and from below at HD, heights doubled."""
    flood(c, "head_top", ID_HEAD)
    flood(c, "head_under", ID_HEAD)

    def rect(name, a0, a1, t0, t1, *spec):
        (xa, ya), (xb, yb) = head_px(name, a0, t0), head_px(name, a1, t1)
        c.paint(xa, xb, ya, yb, *spec)
    for k in range(15):                     # cooling fins fore and aft, the driver's lid behind
        t = -0.33 + 0.0440 * k
        rect("head_top", 0.33, 0.68, t, t + 0.020, ID_HEAD, 0.68, 0.7, -0.014)
    rect("head_top", 0.19, 0.29, -0.21, 0.21, ID_HEAD, 0.72, 0.75, 0.0)
    rect("head_top", 0.20, 0.28, -0.20, 0.20, ID_HEAD, 1.06, 1.0, 0.008)
    a0, a1, t = LENS
    rect("head_under", a0 - 0.010, a1 + 0.010, -t - 0.010, t + 0.010, ID_HEAD, 0.72, 0.8, 0.0)
    rect("head_under", a0, a1, -t, t, ID_GLASS, 1.0, 1.0, 0.0)
    for i in range(8):                      # the rows of light sources behind the glass
        for j in range(12):
            q = head_px("head_under", a0 + (i + 0.5) * (a1 - a0) / 8, -t + (j + 0.5) * 2 * t / 12)
            c.disc(*q, 2.0, ID_LED)


def weather(c):
    """Moderate: splash up the pole's foot, runs under the saddle and the
    slip joint, soil on the footing, a faint rust at the hatch and bolts."""
    w = weathering.Weather(c, clean=CLEAN, steel=(ID_POLE, ID_HEAD))
    w.grime(0.03)
    x, y, rw, rh = SHEET.rects["pole_low"]
    w.splash(x - 3, x + rw + 3, y + m(Z_COLLAR), y + rh, (ID_POLE,), amount=0.35, fall=0.25)
    w.runs(x - 3, x + rw + 3, y + m(3.2), y + m(5.60), (ID_POLE,), 0.12, m(0.8))
    q = x + 0.25 * rw
    w.add("R", q - m(.06), q + m(.06), y + m(0.48), y + m(0.69), lambda Y, X, nz: 0.12 * nz("blotch")
          * np.clip((Y - y - m(0.48)) / m(0.21), 0, 1), (ID_POLE,))
    x, y, rw, rh = SHEET.rects["pole_high"]
    w.runs(x - 3, x + rw + 3, y + m(2.5), y + m(Z_SLEEVE - Z_SEAM), (ID_POLE,), 0.14, m(1.0))
    for name in ("collar_side", "collar_top"):
        x, y, rw, rh = SHEET.rects[name]
        w.add("D", x - 3, x + rw + 3, y - 3, y + rh + 3,
              lambda Y, X, nz: 0.14 + 0.18 * nz("blotch") + 0.15 * nz("speck"), (ID_CONC,))
        w.add("G", x - 3, x + rw + 3, y - 3, y + rh + 3, lambda Y, X, nz: 0.12 * nz("big"), (ID_CONC,))
    w.add("R", x, x + rw, y, y + rh, lambda Y, X, nz: 0.12 * nz("blotch"), (ID_POLE,))
    x, y, rw, rh = SHEET.rects["head_top"]
    w.add("D", x - 3, x + rw + 3, y - 3, y + rh + 3,
          lambda Y, X, nz: 0.10 + 0.16 * nz("blotch"), (ID_HEAD,))


def check_layout():
    out = SHEET.problems()
    a0, a1, t = LENS
    if not (A0 + 0.03 < a0 < a1 < A1 - 0.03 and t < HALF - 0.03):
        out.append("the lens leaves the head's underside")
    if HEADS[1] - HEADS[0] - 2 * HALF < 0.12:
        out.append("two heads are too close")
    if max(HEADS) + max(NECKS) + 0.03 > BAR_X:
        out.append("a bracket leaves the crossbar")
    lens = Z_BAR + (a0 + a1) / 2 * math.sin(TILT) + H_LOW * math.cos(TILT)
    if abs(lens - 12.0) > 0.005:
        out.append("the light is at %.3f m" % lens)
    return out


if __name__ == "__main__":
    if sys.argv[1:] == ["export"]:
        L = sys.modules[__name__]
        out = os.path.join(HERE, "export")
        written = YT.export(L, out)
        written.append(atlas.save(PV.light(paint()), os.path.join(out, ASSET + "_emission.png")))
        print("\n".join(written))
    else:
        print(check_layout() or "layout ok: %d of %d rows" % (SHEET.used, SHEET.size))
