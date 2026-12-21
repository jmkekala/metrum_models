# SPDX-License-Identifier: GPL-3.0-or-later

"""palju: the wood-fired hot tub's dimensions, atlas and textures.

The numbers build.py builds from and the pixels they are painted into live
here together. Write the textures, from the repository root, before the
Blender build reads them:

    python3 props/yard/palju/palju_atlas.py export

Build frame: metres, Z up, the stove on the tub's -X side, the step on its
-Y side, the origin on the ground at the middle of the plan bounds.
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

ASSET = "palju"

# ================================================================ geometry
R, H = 0.85, 1.10              # the tub, over the lip of its liner
LIP_H, LIP_OUT, RIM_W = 0.055, 0.016, 0.075
R_IN = R - RIM_W               # the liner's inside at the rim
WATER = H - 0.15
STOVE_W, STOVE_D, STOVE_H = 0.45, 0.60, 0.70    # across, away from the tub, high
STOVE_GAP = 0.11
FLUE_R, GUARD_R, GUARD_Z = 0.075, 0.095, 1.42   # the flue; its heat guard's top
CAP_R, FLUE_Z, CAP_Z = 0.14, 2.09, 2.20
STEP_W, TREAD, TREAD_T = 0.62, 0.24, 0.036
STEP_Z = (0.30, 0.60)          # the two treads' tops
NOSE = 0.02
STEP_D = 2 * TREAD - 0.03      # how far the step stands out of the tub
CX = (STOVE_D + STOVE_GAP) / 2.0        # the tub's middle in the plan bounds
CY = STEP_D / 2.0
STOVE_X = (CX - R - STOVE_GAP - STOVE_D, CX - R - STOVE_GAP)
FLUE_X = STOVE_X[0] + 0.36
GIRTH = 5.30                   # metres of staves round the tub: 53 of them

# ================================================================== atlas
ID_STAVE, ID_HOOP, ID_LINER, ID_WATER, ID_STOVE, ID_STEEL = 1, 2, 3, 4, 5, 6
ID_STEP, ID_DARK, ID_SKIRT = 7, 8, 9
CLEAN = (ID_DARK, ID_WATER)
SURFACE = {ID_STAVE: (0.80, 0.0), ID_HOOP: (0.42, 0.8), ID_LINER: (0.45, 0.0),
           ID_WATER: (0.06, 0.0), ID_STOVE: (0.62, 0.0), ID_STEEL: (0.40, 0.8),
           ID_STEP: (0.82, 0.0), ID_DARK: (0.95, 0.0), ID_SKIRT: (0.70, 0.0)}
VARIANTS = {
    "black": {ID_STAVE: (83, 82, 80), ID_STEP: (87, 86, 83)},
    "natural": {ID_STAVE: (163, 125, 86), ID_STEP: (158, 124, 88)},
}
DEFAULT_VARIANT = "black"
FIXED = {ID_HOOP: (168, 171, 172), ID_LINER: (112, 118, 124), ID_WATER: (44, 52, 55),
         ID_STOVE: (74, 76, 78), ID_STEEL: (158, 160, 160), ID_DARK: (36, 34, 33),
         ID_SKIRT: (66, 66, 67)}

SHEET = YT.Sheet(
    strips={"staves": (H, 0.0, ID_STAVE), "rim": (LIP_H + RIM_W, 0.0, ID_LINER),
            "liner": (H - WATER, 0.0, ID_LINER), "guard": (GUARD_Z - STOVE_H + 0.02, 0.0, ID_STEEL),
            "flue": (FLUE_Z - GUARD_Z, 0.0, ID_STEEL), "tread": (TREAD, TREAD_T, ID_STEP)},
    rects={"water": (2 * R_IN, 2 * R_IN), "stove_side": (STOVE_D, STOVE_H),
           "stove_door": (STOVE_W, STOVE_H), "stove_top": (STOVE_D, STOVE_W),
           "cheek": (STEP_D + 0.06, STEP_Z[1]), "riser": (STEP_W, STEP_Z[0])},
    patches=("steel", "dark", "end", "stove", "cap"))
m = SHEET.m


# ================================================================ painting
def staves(c):
    """Upright staves on a dark skirt, two steel hoops round them with their
    screw clasps."""
    n = c.size
    y, h = SHEET.rows["staves"]
    YT.boards(c, (0, y, n, h), ID_STAVE, 0.093, 0.007, along="v", seed=21, gap_depth=0.006,
              crown=0.004, tone=0.26, grain=0.10, knots=0.45, gap_ao=0.55)
    c.paint(0, n, y, y + m(0.055), mid=ID_SKIRT, shade=1.0, ao=0.9, height=-0.004)
    # the liner's lip over their heads, which the far tiers have painted only
    lip = y + m(H - LIP_H)
    c.mul(0, n, lip - 1.0, lip, 0.8, ao=0.75)
    YT.board(c, 0, n, lip, y + h, ID_LINER, h=0.012, axes="y")
    for z in (0.17, 0.84):
        a, b = y + m(z), y + m(z + 0.062)
        c.mul(0, n, a - 1.0, a, 0.75, ao=0.7)
        YT.board(c, 0, n, a, b, ID_HOOP, h=0.008, soft=0.5, axes="y")
        x = m(GIRTH * 0.62)
        c.paint(x - 3, x + 3, a - 0.6, b + 0.6, mid=ID_HOOP, shade=0.85, height=0.022)
        c.paint(x - 0.5, x + 0.5, a, b, mid=ID_DARK, shade=1.0, height=0.0)


def water(c):
    """Still water over the liner's bench: the bench paler than the well in
    the middle, both dark. No sky in it."""
    x, y, w, h = SHEET.rects["water"]
    sy, sx, Y, X = c.field(x, x + w, y, y + h)
    dx, dy = X - x - w / 2, Y - y - h / 2
    r = np.hypot(dx, dy) / (w / 2)
    # the well widens into a foot space on one side, away from the bench
    well = 0.52 + 0.20 * np.clip(np.cos(np.arctan2(dy, dx) - 2.2), 0.0, 1.0) ** 4
    bench = atlas.smoothstep(well, well + 0.10, r)
    c.mid[sy, sx] = ID_WATER
    c.shade[sy, sx] = ((0.80 + 0.34 * bench) * (1.0 + 0.03 * atlas.noise(c, 31, 12.0)[sy, sx])
                       ).astype(np.float32)
    c.ao[sy, sx] = (1.0 - 0.25 * atlas.smoothstep(0.86, 1.0, r)).astype(np.float32)
    c.height[sy, sx] = 0.0


def stove(c):
    for name in ("stove_side", "stove_door", "stove_top"):
        x, y, w, h = SHEET.rects[name]
        c.paint(x, x + w, y, y + h, mid=ID_STOVE, shade=1.0, ao=1.0)
        c.bevel(x, x + w, y, y + h, 0.004, 1.0)
        if name != "stove_top":                 # its short legs and the gap under it
            c.paint(x, x + w, y, y + m(0.05), mid=ID_DARK, shade=1.0, ao=0.6, height=-0.01)
            for a in (x, x + w - 3):
                c.paint(a, a + 3, y, y + m(0.05), mid=ID_STOVE, shade=0.9, ao=0.8, height=0.0)
    x, y, w, h = SHEET.rects["stove_door"]
    a, b = x + m(0.075), x + w - m(0.075)
    p, q = y + m(0.11), y + m(0.56)
    c.paint(a - 1, b + 1, p - 1, q + 1, ao=0.65, shade=0.8)
    YT.board(c, a, b, p, q, ID_STEEL, h=0.018, soft=0.6)
    for k in range(4):                          # the draught slots
        u = a + (k + 0.75) * (b - a) / 4.5
        c.paint(u, u + 1.6, p + m(0.05), p + m(0.11), mid=ID_DARK, shade=1.0, ao=0.5, height=0.0)
    c.stroke((b - m(0.03), y + m(0.36)), (b - m(0.03), y + m(0.45)), 1.8, mid=ID_DARK, shade=1.2,
             height=0.045)
    x, y, w, h = SHEET.rects["stove_top"]
    c.disc(x + m(FLUE_X - STOVE_X[0]), y + h / 2, m(GUARD_R + 0.035), mid=ID_STEEL, shade=0.85,
           height=0.008)


def flue(c):
    """The pierced guard round the pipe's foot, and the plain pipe over it."""
    n = c.size
    y, h = SHEET.rows["guard"]
    sy, sx, Y, X = c.field(0, n, y, y + h)
    c.mid[sy, sx] = ID_STEEL
    p = 2.0
    k = np.floor((Y - y) / p)
    d = np.hypot(np.mod(X + (k % 2) * p / 2, p) - p / 2, np.mod(Y - y, p) - p / 2)
    hole = (d < 0.55) & (Y > y + 2) & (Y < y + h - 2)
    c.shade[sy, sx] = np.where(hole, 0.45, 1.0).astype(np.float32)
    c.height[sy, sx] = 0.0
    c.ao[sy, sx] = np.where(hole, 0.7, 1.0).astype(np.float32)
    y, h = SHEET.rows["flue"]
    c.paint(0, n, y, y + h, mid=ID_STEEL, shade=1.0, ao=1.0, height=0.0)
    c.paint(0, n, y + h * 0.55, y + h * 0.55 + 1.4, shade=0.85, height=0.004)
    # heat tint and soot under the cap
    for i in range(6):
        c.mul(0, n, y + h - 1.5 * (6 - i), y + h - 1.5 * (5 - i), 1.0 - 0.09 * (i + 1))


def step(c):
    """The step's boarded cheeks and the risers' boards."""
    for name, seed in (("cheek", 61), ("riser", 67)):
        x, y, w, h = SHEET.rects[name]
        YT.boards(c, (x, y, w, h), ID_STEP, 0.092, 0.008, seed=seed, gap_depth=0.012,
                  gap_mid=ID_DARK, tone=0.14)
    x, y, w, h = SHEET.rects["riser"]
    c.paint(x, x + w, y + h - m(TREAD_T) - 1.5, y + h, shade=0.75, ao=0.6)
    x, y, w, h = SHEET.rects["cheek"]           # a post at each end of a cheek
    for a in (x, x + m(TREAD - 0.01)):
        YT.board(c, a, a + m(0.065), y, y + (h if a > x else m(STEP_Z[0])), ID_STEP, h=0.02,
                 axes="x", seed=69)


def paint(ss=atlas.SS):
    c = atlas.Canvas(SHEET.size, ss, SHEET.ppm)
    YT.strip(c, SHEET, "tread", seed=41, tone=0.10, grain=0.07)
    a, b = SHEET.faces("tread")[0]              # two boards to a tread
    c.paint(0, c.size, (a + b) / 2 - 0.4, (a + b) / 2 + 0.4, mid=ID_DARK, shade=1.0, ao=0.6,
            height=-0.008)
    staves(c)
    for name in ("rim", "liner"):
        y, h = SHEET.rows[name]
        c.paint(0, c.size, y, y + h, mid=ID_LINER, shade=1.0, ao=1.0, height=0.0)
    y, h = SHEET.rows["rim"]
    c.bevel(0, c.size, y, y + m(LIP_H), 0.006, 1.2, axes="y")
    y, h = SHEET.rows["liner"]                  # the waterline: a wet, darker band
    c.mul(0, c.size, y, y + m(0.035), 0.72, ao=0.8)
    water(c)
    stove(c)
    flue(c)
    step(c)
    atlas.paint_patches(c, SHEET.patches, {
        "steel": (ID_STEEL, 0.95, 0.95), "dark": (ID_DARK, 1.0, 0.6),
        "end": (ID_STEP, 0.85, 0.9), "stove": (ID_STOVE, 0.95, 0.9), "cap": (ID_STEEL, 0.9, 1.0)})
    weather(c)
    c.pad()
    return c


def weather(c):
    """Used every weekend: splashes down the staves under the rim, soil at
    the foot, soot and heat round the stove's door, a worn step."""
    w = weathering.Weather(c, clean=(ID_DARK, ID_WATER), steel=(ID_HOOP, ID_STEEL))
    n = c.size
    w.grime(0.03)
    w.fade((ID_STAVE, ID_STEP), amount=0.09, base=0.01)
    y, h = SHEET.rows["staves"]
    w.splash(0, n, y, y + m(0.6), (ID_STAVE, ID_SKIRT), amount=0.24, fall=0.10, specks=0.18,
             speck_fall=0.16)
    w.runs(0, n, y + m(0.4), y + m(H - LIP_H), (ID_STAVE,), 0.16, m(0.25))
    y, h = SHEET.rows["rim"]
    w.add("D", 0, n, y, y + h, lambda Y, X, nz: 0.08 * nz("blotch"), (ID_LINER,))
    for name in ("stove_side", "stove_door"):
        x, y, rw, h = SHEET.rects[name]
        w.splash(x, x + rw, y, y + h, (ID_STOVE, ID_STEEL), amount=0.22, fall=0.08, specks=0.15)
        w.add("R", x, x + rw, y, y + h, lambda Y, X, nz: 0.10 * atlas.smoothstep(
            0.6, 1.0, nz("blotch")) * np.exp(-(Y - y) / m(0.2)), (ID_STOVE,))
    for name in ("cheek", "riser"):
        x, y, rw, h = SHEET.rects[name]
        w.splash(x, x + rw, y, y + h, (ID_STEP,), amount=0.24, fall=0.09)
    YT.weather_strips(w, SHEET, names=("tread",), sun=0.16, dirt=0.08)
    return w


def check_layout():
    out = SHEET.problems()
    if 2 * math.pi * R > SHEET.size / SHEET.ppm:
        out.append("the staves go round the sheet")
    if H - STEP_Z[1] < 0.35:
        out.append("the step's top tread stands too near the rim")
    if STOVE_H + 0.15 > H:
        out.append("the stove reaches the tub's rim")
    return out


if __name__ == "__main__":
    YT.run(sys.modules[__name__], HERE)
