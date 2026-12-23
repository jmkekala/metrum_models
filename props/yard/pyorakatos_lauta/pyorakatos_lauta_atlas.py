# SPDX-License-Identifier: GPL-3.0-or-later

"""pyorakatos_lauta: the open bicycle shelter's dimensions, atlas and
textures.

The numbers build.py builds from and the pixels they are painted into live
here together; the boards, roof and colours it shares with the waste shelter
are scripts/pihakatos.py's. Write the textures, from the repository root,
before the Blender build reads them:

    python3 props/yard/pyorakatos_lauta/pyorakatos_lauta_atlas.py export

Build frame: metres, Z up, the open long side toward -Y, the origin on the
ground at the plan bounds' centre.
"""

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SCRIPTS = os.path.normpath(os.path.join(HERE, "..", "..", "..", "scripts"))
if SCRIPTS not in sys.path:
    sys.path.insert(0, SCRIPTS)
import atlas  # noqa: E402
import pihakatos as PK  # noqa: E402
import yard_timber as YT  # noqa: E402

ASSET = "pyorakatos_lauta"

# ================================================================ geometry
RX, RY = 3.00, 1.10            # the roof's half sizes
Z_FRONT, Z_BACK = 2.30, 2.10   # the roof sheet at its two edges
RT = 0.10                      # the roof's thickness, plumb
POST = 0.08                    # square steel tube
POST_X, POST_Y = (-2.80, 0.0, 2.80), (-0.92, 0.92)
BEAM = (0.05, 0.10)            # along the posts' heads, width and height
WALL = (0.25, 1.45)            # the board wall's foot and top: daylight under and over it
WALL_X, WALL_T = PK.span(46) / 2.0, 0.04
WALL_Y = POST_Y[1] - POST / 2.0 - WALL_T + 0.004          # its front face
RAILS = (0.20, 1.00)           # its lengthwise timbers, over its foot
END_RAILS, END_RAIL = (0.40, 0.80), (0.03, 0.05)          # across the short ends
HOOP_X = tuple(-2.25 + 0.90 * k for k in range(6))
HOOP_Y, HOOP_W, HOOP_H = 0.02, 0.75, 0.80                 # middle, width, height
HOOP_R, HOOP_BEND = 0.024, 0.14


def top(y):
    return Z_FRONT + (Z_BACK - Z_FRONT) * (y + RY) / (2 * RY)


def under(y):
    return top(y) - RT


SLOPE = ((2 * RY) ** 2 + (Z_FRONT - Z_BACK) ** 2) ** 0.5
WALL_H = WALL[1] - WALL[0]

# ================================================================== atlas
CLEAN, SURFACE, FIXED = PK.CLEAN, PK.SURFACE, PK.FIXED
VARIANTS, DEFAULT_VARIANT = PK.VARIANTS, PK.DEFAULT_VARIANT
SHEET = YT.Sheet(
    strips={"boards": (WALL_H, 0.0, PK.BOARD), "inner": (WALL_H, 0.0, PK.BOARD),
            "fascia": (RT, 0.0, PK.TRIM), "steel": (0.10, 0.0, PK.STEEL),
            "soffit": (SLOPE, 0.0, PK.SOFFIT)},
    rects={"roof": (2 * RX, SLOPE)}, patches=("cap", "dark", "end"))
m = SHEET.m


def paint(ss=atlas.SS):
    c = atlas.Canvas(SHEET.size, ss, SHEET.ppm)
    n = c.size
    PK.wall_band(c, SHEET, "boards", RAILS, seed=61)
    PK.wall_band(c, SHEET, "inner", RAILS, inner=True, seed=61)
    PK.fascia(c, SHEET, "fascia")
    y, h = SHEET.rows["steel"]
    c.paint(0, n, y, y + h, mid=PK.STEEL, shade=1.0, ao=1.0, height=0.0)
    sl = c.sl(0, n, y, y + h)                   # the zinc's faint mottle
    c.shade[sl] *= 1.0 + 0.035 * atlas.noise(c, 33, 4.0, 2.0)[sl]
    y, h = SHEET.rows["soffit"]
    PK.soffit(c, SHEET, (0, y, n, h), 1.0, mid=PK.STEEL, plates=[
        (RY - p - 0.05, RY - p + 0.05) for p in POST_Y])
    PK.roof(c, SHEET.rects["roof"], 12)
    atlas.paint_patches(c, SHEET.patches, {
        "cap": (PK.TRIM, 0.95, 1.0), "dark": (PK.TRIM, 0.6, 0.6), "end": (PK.STEEL, 0.85, 0.9)})
    w = PK.weather(c, SHEET, "boards", "inner", SHEET.rects["roof"], SLOPE, foot=None)
    y, h = SHEET.rows["steel"]
    w.add("D", 0, n, y, y + h, lambda Y, X, nz: 0.10 * nz("blotch") + 0.06 * nz("speck"),
          (PK.STEEL,))
    c.pad()
    return c


def check_layout():
    out = SHEET.problems()
    if under(WALL_Y) - WALL[1] < 0.40 or WALL[0] < 0.20:
        out.append("too little daylight over or under the board wall")
    if HOOP_Y + HOOP_W / 2 + 0.30 > WALL_Y:
        out.append("a hoop stands under 0.30 m from the board wall")
    for x in HOOP_X:
        if min(abs(x - p) for p in POST_X) < 0.40:
            out.append("a hoop at x %.2f stands too near a post" % x)
    return out


if __name__ == "__main__":
    YT.run(sys.modules[__name__], HERE)
