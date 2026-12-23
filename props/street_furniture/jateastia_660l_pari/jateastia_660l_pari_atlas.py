# SPDX-License-Identifier: GPL-3.0-or-later

"""jateastia_660l_pari: two wheeled waste containers' dimensions, atlas and
textures.

The numbers build.py builds from and the pixels they are painted into live
here together. Write the textures, from the repository root, before the
Blender build reads them:

    python3 props/street_furniture/jateastia_660l_pari/jateastia_660l_pari_atlas.py export

Build frame: metres, Z up, the lids' opening edges toward -Y, the origin on
the ground midway between the two containers.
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

ASSET = "jateastia_660l_pari"

# ================================================================ geometry
# one container, from its own middle
HX, HY = 0.6325, 0.3875        # plan half sizes: over the lifting pins, the lid's lip
GAP = 0.15                     # between the two
AT = (-(HX + GAP / 2.0), HX + GAP / 2.0)
Z_FOOT, Z_RIM, Z_EDGE = 0.20, 0.925, 0.985       # tub, its collar's foot and top
FOOT = (0.50, 0.265)           # half sizes at the foot, under the collar, of the collar
NECK = (0.585, 0.345)
RIM = (0.6125, 0.3725)
LEAN = 0.28                    # the lid's ends draw in this much per metre of height
LID = ((-0.3875, 1.005), (-0.3875, 1.030), (-0.31, 1.100), (-0.08, 1.158), (0.16, 1.165),
       (0.335, 1.075))         # its outline from the lip to the hinge, (y, z)
LID_FAR = ((-0.3875, 1.020), (-0.20, 1.145), (0.16, 1.165), (0.335, 1.075))
WHEEL_R, WHEEL_W, WHEEL_AT = 0.08, 0.045, (0.40, 0.19)
PIN = (0.955, 0.035)           # the lifting pins' height and size

# ================================================================== atlas
BODY, COVER, DARK, RUBBER, STEEL, PAPER, INK, HUB = range(1, 9)
CLEAN = (DARK, RUBBER)
SURFACE = {BODY: (0.58, 0.0), COVER: (0.55, 0.0), DARK: (0.92, 0.0), RUBBER: (0.85, 0.0),
           STEEL: (0.50, 0.0), PAPER: (0.60, 0.0), INK: (0.60, 0.0), HUB: (0.60, 0.0)}
VARIANTS = {"grey": {BODY: (88, 91, 93), COVER: (84, 112, 86)},
            "green": {BODY: (70, 98, 76), COVER: (108, 87, 69)}}
DEFAULT_VARIANT = "grey"
FIXED = {DARK: (26, 26, 27), RUBBER: (44, 44, 45), STEEL: (138, 140, 139),
         PAPER: (204, 203, 195), INK: (126, 126, 123), HUB: (112, 113, 112)}

TALL = Z_EDGE - Z_FOOT
SHEET = YT.Sheet(
    strips={},
    rects={"front": (2 * RIM[0], TALL), "back": (2 * RIM[0], TALL), "side": (2 * RIM[1], TALL),
           "lid": (2 * RIM[0], 2 * HY), "wheel": (0.18, 0.18)},
    patches=("under", "body", "cover", "steel", "tread", "dark"), size=256)
m = SHEET.m


# ================================================================ painting
def tub(c, name, panels, seed):
    """A moulded wall: a collar over panels set back between broad ribs."""
    x, y, w, h = SHEET.rects[name]
    c.paint(x, x + w, y, y + h, mid=BODY, shade=1.0, ao=1.0, height=0.0)
    sl = c.sl(x, x + w, y, y + h)
    c.shade[sl] *= 1.0 + 0.02 * atlas.noise(c, seed, 10.0)[sl]
    mid, neck = x + w / 2.0, y + m(Z_RIM - Z_FOOT)
    for a, b in panels:
        p = (mid + m(a), mid + m(b), y + m(0.09), neck - m(0.09))
        c.bevel(*p, h=-0.010, w=1.4)
        c.mul(*p, f=0.95)
        c.mul(p[0], p[1], p[3] - 1.2, p[3], 0.90, ao=0.85)
    c.mul(x, x + w, neck - m(0.05), neck, 0.84, ao=0.65)
    c.paint(x, x + w, neck, y + h, shade=1.05)
    c.bevel(x, x + w, neck, y + h, 0.012, 1.0, axes="y")


def bracket(c, name):
    """The push bar's bracket on the wall; the tiers without the bar keep it."""
    x, y, w, _ = SHEET.rects[name]
    mid, z = x + w / 2.0, y + m(0.875 - Z_FOOT)
    c.paint(mid - m(0.25), mid + m(0.25), z - 0.8, z + 0.8, mid=STEEL, shade=0.72, ao=0.75,
            height=0.004)


def sticker(c):
    """A plate of sorting instructions, its lines too fine to be words."""
    x, y, w, _ = SHEET.rects["front"]
    x0, y0 = x + w / 2.0 - m(0.13), y + m(0.27)
    x1, y1 = x0 + m(0.26), y0 + m(0.32)
    c.paint(x0, x1, y0, y1, mid=PAPER, shade=1.0, ao=1.0, height=0.0)
    c.paint(x0 + 1, x1 - 1, y1 - m(0.10), y1 - 1, mid=COVER)
    for k in range(5):
        row = y1 - m(0.13) - 2.1 * k
        c.paint(x0 + 2, x0 + 2 + (x1 - x0 - 4) * (0.6 + 0.4 * atlas.hash_unit(k, 7)), row - 0.8,
                row, mid=INK)


def cover(c):
    """The lid from above: two broad ribs, the grip in its lip, the hinge."""
    x, y, w, h = SHEET.rects["lid"]
    c.paint(x, x + w, y, y + h, mid=COVER, shade=1.0, ao=1.0, height=0.0)
    sl = c.sl(x, x + w, y, y + h)
    c.shade[sl] *= 1.0 + 0.02 * atlas.noise(c, 31, 10.0)[sl]
    mid = x + w / 2.0
    for u in (-0.36, 0.0, 0.36):
        c.bevel(mid + m(u - 0.12), mid + m(u + 0.12), y + m(0.13), y + m(0.66), 0.012, 1.6)
        c.mul(mid + m(u - 0.14), mid + m(u - 0.12), y + m(0.13), y + m(0.66), 0.93, ao=0.9)
        c.mul(mid + m(u + 0.12), mid + m(u + 0.14), y + m(0.13), y + m(0.66), 0.93, ao=0.9)
    for u in (-0.33, 0.33):
        c.paint(mid + m(u - 0.09), mid + m(u + 0.09), y + m(0.025), y + m(0.06), mid=DARK,
                shade=1.6, ao=0.6, height=-0.012)
    for u in (-0.45, 0.45):
        c.paint(mid + m(u - 0.05), mid + m(u + 0.05), y + m(0.715), y + h, mid=BODY, shade=0.95,
                ao=0.85, height=0.010)


def wheel(c):
    x, y, w, h = SHEET.rects["wheel"]
    cx, cy = x + w / 2.0, y + h / 2.0
    c.paint(x, x + w, y, y + h, mid=RUBBER, shade=0.95, ao=0.9)
    c.disc(cx, cy, m(0.050), mid=HUB, shade=0.95, height=0.006)
    c.disc(cx, cy, m(0.018), mid=DARK, shade=1.4, height=0.010)


def paint(ss=atlas.SS):
    c = atlas.Canvas(SHEET.size, ss, SHEET.ppm)
    three = [(-0.46, -0.19), (-0.14, 0.14), (0.19, 0.46)]
    tub(c, "front", [(-0.46, -0.21), (0.21, 0.46)], 11)
    tub(c, "back", three, 12)
    tub(c, "side", [(-0.24, -0.03), (0.03, 0.24)], 13)
    bracket(c, "front")
    bracket(c, "back")
    sticker(c)
    cover(c)
    wheel(c)
    atlas.paint_patches(c, SHEET.patches, {
        "under": (BODY, 0.45, 0.5), "body": (BODY, 1.05, 1.0), "cover": (COVER, 0.97, 1.0),
        "steel": (STEEL, 0.95, 0.9), "tread": (RUBBER, 1.0, 0.8), "dark": (DARK, 1.6, 0.5)})
    weather(c)
    c.pad()
    return c


def weather(c):
    """Moulded plastic some years in a yard: chalked, splashed at the foot,
    runs from under the collar, dust on the lid."""
    w = weathering.Weather(c, clean=(DARK,), steel=(STEEL, HUB))
    both = (BODY, COVER)
    w.grime(0.05)
    w.fade(both, amount=0.12, base=0.03)
    for name in ("front", "back", "side"):
        x, y, rw, h = SHEET.rects[name]
        w.splash(x, x + rw, y, y + h, (BODY, PAPER), amount=0.26, fall=0.13)
        w.runs(x, x + rw, y, y + m(Z_RIM - Z_FOOT), (BODY,), 0.18, m(0.30))
    x, y, rw, h = SHEET.rects["lid"]
    w.add("D", x, x + rw, y, y + h, lambda Y, X, nz: 0.05 + 0.14 * nz("blotch")
          + 0.12 * nz("speck"), both)
    for u in (-0.33, 0.33):
        w.spot(x + rw / 2.0 + m(u), y + m(0.09), m(0.09), both, amount=0.14)
    return w


def check_layout():
    out = SHEET.problems()
    if abs(2 * (AT[1] + HX) - 2.68) > 1e-9:
        out.append("the pair is not 2.68 m long")
    if max(z for _, z in LID) != max(z for _, z in LID_FAR):
        out.append("the lid's height differs between tiers")
    if WHEEL_AT[0] + 0.05 > FOOT[0] or WHEEL_AT[1] + WHEEL_R > HY:
        out.append("the wheels stand outside the tub")
    return out


if __name__ == "__main__":
    YT.run(sys.modules[__name__], HERE)
