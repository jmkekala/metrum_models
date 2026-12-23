# SPDX-License-Identifier: GPL-3.0-or-later

"""hautausmaan_vesipiste: the churchyard water point's dimensions, atlas and
textures.

The numbers build.py builds from and the pixels they are painted into live
here together. Write the textures before the Blender build reads them:

    python3 props/cemetery/hautausmaan_vesipiste/hautausmaan_vesipiste_atlas.py export

Build frame: metres, z up, the side people come from toward -Y, x from the
middle of the whole, y = 0 near the rack's rail.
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

ASSET = "hautausmaan_vesipiste"

# ================================================================ geometry
HX = 1.05                                       # half the length over all
Y0, Y1 = -0.35, 0.25                            # the trough's front, the tap post's back
TROUGH = (-HX, -0.41, Y0, 0.11)                 # x0, x1, y0, y1
TROUGH_H, WALL, SUNK = 0.42, 0.075, 0.09        # its height, its rim, the water below it
TAP_W, TAP_H = 0.13, 1.14                       # the tap's post, square
TAP_X = (TROUGH[0] + TROUGH[1]) / 2
TAP_Z, TAP_Y = 0.88, -0.09                      # the tap over the trough's middle
RACK_W, RACK_H = 0.09, 1.165                    # the rack's posts, square
RACK_X = (-0.235, HX - RACK_W / 2)
RAIL_Y, RAIL_Z = 0.08, 1.10                     # the rail's middle
RAIL_W, RAIL_T = 0.11, 0.05
HOOK_Z = 1.005                                  # where a can's handle hangs
CAN_X = (0.000, 0.262, 0.520, 0.785)            # the cans along the rail
CAN_YAW = (4.0, -6.0, 3.0, -3.0)                # none hangs quite straight, degrees
CAN_SKIN = ("can_a", "can_b", "can_a", "can_a")
CAN_R0, CAN_R1, CAN_H = 0.098, 0.110, 0.265     # a can's foot, its rim, its height
TILT = 24.0                                     # a hung can leans its mouth forward, degrees

# ================================================================== atlas
ID_STONE, ID_TAR, ID_STEEL, ID_GREEN, ID_OLD, ID_DARK, ID_WATER, ID_IRON = range(1, 9)
ID_FAR, ID_FAR_OLD = 9, 10                      # the far tiers' cans: matt, as their one flat slope would flash
CLEAN = (ID_DARK, ID_WATER)
SURFACE = {ID_STONE: (0.86, 0.0), ID_TAR: (0.74, 0.0), ID_STEEL: (0.42, 0.8), ID_GREEN: (0.50, 0.0),
           ID_OLD: (0.58, 0.0), ID_DARK: (0.90, 0.0), ID_WATER: (0.08, 0.0), ID_IRON: (0.58, 0.45),
           ID_FAR: (0.92, 0.0), ID_FAR_OLD: (0.92, 0.0)}
VARIANTS = {"green": {ID_GREEN: (56, 96, 66), ID_OLD: (92, 122, 84),
                      ID_FAR: (56, 96, 66), ID_FAR_OLD: (92, 122, 84)}}
DEFAULT_VARIANT = "green"
FIXED = {ID_STONE: (124, 121, 116), ID_TAR: (58, 48, 40), ID_STEEL: (142, 134, 112), ID_DARK: (30, 34, 30),
         ID_WATER: (46, 52, 51), ID_IRON: (52, 50, 48)}
GIRTH = 0.68                                    # a can's skin, once round

SHEET = YT.Sheet(
    strips={"post": (TAP_W, TAP_W, ID_TAR), "rack": (RACK_W, RACK_W, ID_TAR), "rail": (RAIL_W, RAIL_T, ID_TAR)},
    rects={"front": (TROUGH[1] - TROUGH[0], TROUGH_H), "back": (TROUGH[1] - TROUGH[0], TROUGH_H),
           "end_l": (TROUGH[3] - TROUGH[2], TROUGH_H), "end_r": (TROUGH[3] - TROUGH[2], TROUGH_H),
           "top": (TROUGH[1] - TROUGH[0], TROUGH[3] - TROUGH[2]),
           "can_a": (GIRTH, CAN_H), "can_b": (GIRTH, CAN_H), "mouth_a": (0.24, 0.24), "mouth_b": (0.24, 0.24),
           "far_a": (0.24, 0.29), "far_b": (0.24, 0.29)},
    patches=("end", "cap", "stone", "wet", "can_a_arm", "can_b_arm", "can_a_foot", "can_b_foot", "steel", "iron"),
    ppm=128.0, gap=8)
m = SHEET.m


# ================================================================ painting
def stone(c, rect, seed, foot=True):
    """A face of the hewn granite trough: fine speckle, a cloudy tone, tool
    marks, its arrises worn round and pale."""
    x, y, w, h = rect
    sy, sx, Y, X = c.field(x - 3, x + w + 3, y - 3, y + h + 3)
    fine, mid, big = (atlas.noise(c, seed + k, r)[sy, sx] for k, r in ((0, 0.45), (1, 1.6), (2, 9.0)))
    d = np.minimum(np.minimum(X - x, x + w - X), np.minimum(Y - y, y + h - Y) if not foot else y + h - Y)
    worn = atlas.smoothstep(2.6, 0.2, d)
    c.mid[sy, sx] = ID_STONE
    c.shade[sy, sx] = 1.0 + 0.12 * fine + 0.02 * mid + 0.05 * big + 0.12 * worn
    c.height[sy, sx] = 0.0004 * mid + 0.0003 * fine - 0.006 * worn
    c.ao[sy, sx] = 1.0


def can(c, name, mid, seed):
    """A can's skin, unrolled from its back: the moulded band round it, the
    boss the spout grows from, the handle's foot, scuffs."""
    x, y, w, h = SHEET.rects[name]
    a, b = x - 3, x + w + 3
    c.paint(a, b, y - 3, y + h + 3, mid, 1.0, 1.0, 0.0)
    for z in (0.045, 0.205):
        c.bevel(a, b, y + m(z), y + m(z + 0.016), 0.003, 0.8, axes="y")
    c.paint(a, b, y + h - m(0.016), y + h + 3, mid, 1.10, 1.0, 0.004)
    c.mul(a, b, y + h - m(0.028), y + h - m(0.016), 0.80, ao=0.8)
    c.mul(a, b, y - 3, y + m(0.012), 0.75, ao=0.7)
    c.disc(x + w / 2, y + m(0.07), m(0.042), shade=0.80, ao=0.75)
    c.disc(x + w / 2, y + m(0.07), m(0.032), shade=1.0, height=0.004)
    sy, sx = c.sl(a, b, y - 3, y + h + 3)
    c.shade[sy, sx] *= 1.0 + 0.05 * atlas.noise(c, seed, 7.0)[sy, sx]
    scuff = atlas.noise(c, seed + 1, 2.6, 0.35)[sy, sx] > 2.1
    c.shade[sy, sx][scuff] *= 1.25


def mouth(c, name, mid):
    """A can from above: its rim round the dark inside."""
    x, y, w, h = SHEET.rects[name]
    c.paint(x - 3, x + w + 3, y - 3, y + h + 3, mid, 1.08, 1.0, 0.0)
    c.disc(x + w / 2, y + h / 2, m(CAN_R1 - 0.004), ID_DARK, 1.0, 0.5)


def far(c, name, mid):
    """A far tier's can over its front rim, up to the handle's top: the rim,
    the dark mouth and the handle standing before it."""
    x, y, w, h = SHEET.rects[name]
    c.paint(x - 3, x + w + 3, y - 3, y + h + 3, mid, 0.72, 1.0, 0.0)
    c.paint(x - 3, x + w + 3, y + m(0.018), y + m(0.155), ID_DARK, 1.0, 0.5)
    c.paint(x + w / 2 - m(0.017), x + w / 2 + m(0.017), y, y + h, mid, 0.74, 1.0)


def paint(ss=atlas.SS):
    c = atlas.Canvas(SHEET.size, ss, SHEET.ppm)
    YT.strips(c, SHEET, seed=300, knots=0.2, grain=0.09)
    for k, name in enumerate(("front", "back", "end_l", "end_r")):
        stone(c, SHEET.rects[name], 400 + 10 * k)
    x, y, w, h = SHEET.rects["top"]
    stone(c, (x, y, w, h), 450, foot=False)
    e = m(WALL)
    c.paint(x + e, x + w - e, y + e, y + h - e, ID_WATER, 1.0, 1.0, 0.0)
    for q in ((x + e, x + w - e, y + h - e - 2.2, y + h - e), (x + e, x + e + 1.4, y + e, y + h - e)):
        c.mul(*q, 0.72, ao=0.7)                 # the wall's foot, wet and dark
    can(c, "can_a", ID_GREEN, 500)
    can(c, "can_b", ID_OLD, 510)
    mouth(c, "mouth_a", ID_GREEN)
    mouth(c, "mouth_b", ID_OLD)
    far(c, "far_a", ID_FAR)
    far(c, "far_b", ID_FAR_OLD)
    atlas.paint_patches(c, SHEET.patches, {
        "end": (ID_TAR, 0.90, 0.95), "cap": (ID_STEEL, 0.80, 1.0), "stone": (ID_STONE, 0.62, 0.6),
        "wet": (ID_STONE, 0.50, 0.55), "can_a_arm": (ID_GREEN, 1.04, 1.0), "can_b_arm": (ID_OLD, 1.02, 1.0),
        "can_a_foot": (ID_GREEN, 0.72, 0.8), "can_b_foot": (ID_OLD, 0.72, 0.8),
        "steel": (ID_STEEL, 1.0, 1.0), "iron": (ID_IRON, 1.0, 0.9)}, bleed=3)
    weather(c)
    c.pad()
    return c


def weather(c):
    """Used every summer day and wiped down: a green film and splashed soil at
    the trough's foot, lichen on its rim, sun-bleached cans and timber."""
    w = weathering.Weather(c, clean=CLEAN, steel=(ID_STEEL, ID_IRON))
    w.grime(0.03)
    for name in ("front", "back", "end_l", "end_r"):
        x, y, rw, h = SHEET.rects[name]
        w.splash(x - 3, x + rw + 3, y, y + h, (ID_STONE,), amount=0.30, fall=0.07, specks=0.15)
        w.add("G", x - 3, x + rw + 3, y - 3, y + h + 3, lambda Y, X, nz, y=y, h=h:
              0.40 * np.exp(-np.maximum(Y - y, 0) / m(0.07)) * nz("big")
              + 0.22 * np.exp(-(y + h - Y) / m(0.06)) * nz("blotch"), (ID_STONE,))
        w.runs(x - 3, x + rw + 3, y + h - m(0.25), y + h, (ID_STONE,), 0.22, fall=m(0.09))
    x, y, rw, h = SHEET.rects["top"]
    w.add("G", x - 3, x + rw + 3, y - 3, y + h + 3, lambda Y, X, nz: 0.26 * nz("blotch"), (ID_STONE,))
    w.add("F", x - 3, x + rw + 3, y - 3, y + h + 3, lambda Y, X, nz: 0.30 * (nz("big") > 0.7), (ID_STONE,))
    for name in ("can_a", "can_b"):
        x, y, rw, h = SHEET.rects[name]
        w.add("D", x - 3, x + rw + 3, y - 3, y + h + 3, lambda Y, X, nz, y=y:
              0.26 * np.exp(-np.maximum(Y - y, 0) / m(0.04)) * nz("big") + 0.05 * nz("blotch"),
              (ID_GREEN, ID_OLD))
        w.add("F", x - 3, x + rw + 3, y - 3, y + h + 3, lambda Y, X, nz: 0.10 * nz("big"), (ID_GREEN, ID_OLD))
    YT.weather_strips(w, SHEET, sun=0.12, dirt=0.06)
    return w


def check_layout():
    out = SHEET.problems()
    if TROUGH[1] > RACK_X[0] - RACK_W / 2 - 0.05:
        out.append("the trough runs into the rack")
    if min(b - a for a, b in zip(CAN_X, CAN_X[1:])) < 2 * CAN_R1 + 0.02:
        out.append("two cans touch")
    if CAN_X[0] - CAN_R1 < RACK_X[0] + RACK_W / 2 + 0.02 or CAN_X[-1] + CAN_R1 > RACK_X[1] - RACK_W / 2 - 0.02:
        out.append("a can touches a post")
    if not SUNK < TROUGH_H - 0.1:
        out.append("the trough has no floor")
    return out


if __name__ == "__main__":
    YT.run(sys.modules[__name__], HERE)
