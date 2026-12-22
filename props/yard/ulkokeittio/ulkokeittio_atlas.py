# SPDX-License-Identifier: GPL-3.0-or-later

"""ulkokeittio: the outdoor kitchen's dimensions, atlas and textures.

The numbers build.py builds from and the pixels they are painted into live
here together. Write the textures, from the repository root, before the
Blender build reads them:

    python3 props/yard/ulkokeittio/ulkokeittio_atlas.py export

Build frame: metres, Z up, the cook's side toward -Y, the screen along +Y,
the origin on the ground at the middle of the plan bounds.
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

ASSET = "ulkokeittio"

# ================================================================ geometry
HX, HY = 1.50, 0.375           # half the length and depth over all
CX = 1.045                     # the cabinets' half length
CY = (-0.345, 0.285)           # their front and back
TOP_X, TOP_Y = 1.065, (-0.375, 0.290)           # the worktop, over them
TOP_Z, TOP_T = 0.95, 0.04
SINK = (-0.86, -0.42, -0.24, 0.10)              # x0, x1, y0, y1
SINK_D = 0.17
GRILL_X, GRILL_W = 0.60, 0.78                   # the grill's middle and width
HOOD = ((-0.325, 0.946), (-0.325, 1.05), (-0.265, 1.21), (-0.13, 1.32), (0.05, 1.35),
        (0.20, 1.31), (0.20, 0.946))            # its section, y and z
PLANTER_W, PLANTER_H = 0.42, 0.60               # from each end inward
PLANTER_Y = (-0.355, 0.285)
SCREEN_H = 1.80
SLAT_W, SLAT_T, SLAT_N, SLAT_Z = 0.145, 0.024, 8, 0.10
SLAT_PITCH = (SCREEN_H - SLAT_Z - SLAT_W) / (SLAT_N - 1)
SLAT_Y = 0.297                 # the slats' front face
POST_W, POST_T = 0.07, HY - SLAT_Y - SLAT_T
POSTS = (-HX + 0.05, -0.49, 0.49, HX - 0.05)

# ================================================================== atlas
ID_TIMBER, ID_FRONT, ID_TOP, ID_STEEL, ID_DARK = 1, 2, 3, 4, 5
ID_LEAF, ID_SOIL, ID_BACK = 6, 7, 8
CLEAN = (ID_DARK,)
SURFACE = {ID_TIMBER: (0.80, 0.0), ID_FRONT: (0.58, 0.0), ID_TOP: (0.62, 0.0),
           ID_STEEL: (0.36, 0.8), ID_DARK: (0.92, 0.0), ID_LEAF: (0.72, 0.0),
           ID_SOIL: (0.95, 0.0), ID_BACK: (0.80, 0.0)}
VARIANTS = {
    "black": {ID_TIMBER: (82, 81, 79), ID_FRONT: (80, 81, 82)},
    "natural": {ID_TIMBER: (158, 127, 94), ID_FRONT: (84, 85, 86)},
}
DEFAULT_VARIANT = "black"
FIXED = {ID_TOP: (186, 182, 174), ID_STEEL: (156, 158, 159), ID_DARK: (36, 35, 34),
         ID_LEAF: (92, 112, 72), ID_SOIL: (74, 62, 52), ID_BACK: (78, 78, 77)}

SHEET = YT.Sheet(
    strips={"slat": (SLAT_W, SLAT_T, ID_TIMBER), "post": (POST_W, POST_T, ID_TIMBER),
            "edge": (TOP_T, 0.0, ID_TOP), "planter": (PLANTER_H, 0.0, ID_TIMBER),
            "leaves": (0.60, 0.0, ID_LEAF)},
    rects={"front": (2 * CX, TOP_Z - TOP_T), "top": (2 * TOP_X, TOP_Y[1] - TOP_Y[0]),
           "hood": (GRILL_W, 0.95), "hood_end": (0.525, 0.41),
           "soil": (PLANTER_W, PLANTER_Y[1] - PLANTER_Y[0]),
           "back": (2 * CX, TOP_Z - TOP_T)},
    patches=("end", "dark", "steel", "steel_dark", "back"))
m = SHEET.m


# ================================================================ painting
def front(c):
    """The cook's side: a pair of doors under the sink, three drawers, and
    the grill's knobs over its own doors; slim steel pulls, a dark plinth."""
    x, y, w, h = SHEET.rects["front"]

    def X_(v):
        return x + m(v + CX)

    def panel(x0, x1, z0, z1, pull, seed):
        a, b, p, q = X_(x0), X_(x1), y + m(z0), y + m(z1)
        c.paint(a, b, p, q, mid=ID_FRONT, shade=0.97 + 0.06 * atlas.hash_unit(seed), ao=1.0)
        c.bevel(a, b, p, q, 0.018, 0.8)
        if pull == "top":                       # a rail along the top edge
            r = (a + m(0.05), b - m(0.05), q - m(0.055), q - m(0.055) + 1.5)
        else:
            u = b - m(0.055) if pull == "right" else a + m(0.055) - 1.5
            r = (u, u + 1.5, q - m(0.30), q - m(0.06))
        c.mul(r[0] - 0.8, r[1] + 0.8, r[2] - 1.6, r[3] + 0.4, 0.8, ao=0.7)
        YT.board(c, *r, ID_STEEL, h=0.035, soft=0.4)
    c.paint(x, x + w, y, y + h, mid=ID_DARK, shade=1.0, ao=0.5, height=0.0)
    g, top = 0.012, TOP_Z - TOP_T - 0.02
    k0, k1, k2, k3 = -CX + 0.01, -0.25, 0.20, CX - 0.01
    zf = 0.10
    mid = (k0 + k1) / 2
    panel(k0, mid - g / 2, zf, top, "right", 21)
    panel(mid + g / 2, k1, zf, top, "left", 22)
    for i, (a, b) in enumerate(((zf, 0.40), (0.40 + g, 0.68), (0.68 + g, top))):
        panel(k1 + g, k2, a, b, "top", 23 + i)
    mid = (k2 + g + k3) / 2
    panel(k2 + g, mid - g / 2, zf, 0.70, "right", 27)
    panel(mid + g / 2, k3, zf, 0.70, "left", 28)
    a, b, p, q = X_(k2 + g), X_(k3), y + m(0.70 + g), y + m(top)
    YT.board(c, a, b, p, q, ID_STEEL, h=0.024, soft=0.8)
    for i in range(4):
        u = a + (i + 0.5) * (b - a) / 4.0
        c.disc(u, (p + q) / 2, 3.0, shade=0.75, ao=0.7)
        c.disc(u, (p + q) / 2, 2.1, mid=ID_DARK, shade=1.5, height=0.05)
        c.paint(u - 0.4, u + 0.4, (p + q) / 2, (p + q) / 2 + 2.0, mid=ID_STEEL, height=0.055)


def worktop(c):
    """Pale honed concrete: fine speckle, a cloudy tone, a steel sink with
    its basin painted for the tiers that do not sink it, the grill's edge."""
    x, y, w, h = SHEET.rects["top"]
    sl = c.sl(x, x + w, y, y + h)
    c.mid[sl], c.ao[sl], c.height[sl] = ID_TOP, 1.0, 0.0
    c.shade[sl] = (1.0 + 0.03 * atlas.noise(c, 31, 11.0)[sl] + 0.025 * atlas.noise(c, 32, 0.6)[sl]
                   ).astype(np.float32)

    def R(x0, x1, y0, y1):
        return x + m(x0 + TOP_X), x + m(x1 + TOP_X), y + m(y0 - TOP_Y[0]), y + m(y1 - TOP_Y[0])
    a, b, p, q = R(*SINK)
    e = 1.4
    YT.board(c, a - e, b + e, p - e, q + e, ID_STEEL, h=0.003, soft=0.5)
    c.paint(a, b, p, q, mid=ID_STEEL, shade=0.62, ao=0.6, height=0.0)
    c.disc((a + b) / 2, (p + q) / 2, m(0.035), mid=ID_DARK, shade=1.0)
    a, b, p, q = R(GRILL_X - GRILL_W / 2 - 0.02, GRILL_X + GRILL_W / 2 + 0.02, -0.345, 0.22)
    c.paint(a, b, p, q, mid=ID_STEEL, shade=0.8, ao=0.8, height=0.0)


def hood(c):
    """The hood from its front lip over to its back, one brushed sheet with
    a thermometer and a long handle; its end."""
    x, y, w, h = SHEET.rects["hood"]
    sl = c.sl(x, x + w, y, y + h)
    c.mid[sl], c.ao[sl], c.height[sl] = ID_STEEL, 1.0, 0.0
    c.shade[sl] = (1.0 + 0.03 * atlas.noise(c, 41, 20.0, 0.5)[sl]).astype(np.float32)
    c.paint(x, x + w, y, y + 1.2, mid=ID_DARK, shade=1.0, ao=0.6)
    z = y + m(0.155)                            # the handle, solid on the near tier
    c.mul(x + m(0.06), x + w - m(0.06), z - 3.0, z - 0.6, 0.7, ao=0.7)
    YT.board(c, x + m(0.08), x + w - m(0.08), z - 0.8, z + 0.9, ID_STEEL, h=0.03, soft=0.6,
             shade=1.08)
    c.disc(x + w / 2, y + m(0.30), 2.8, mid=ID_DARK, shade=1.3, height=0.006)
    c.disc(x + w / 2, y + m(0.30), 2.0, mid=ID_TOP, shade=1.0, height=0.006)
    x, y, w, h = SHEET.rects["hood_end"]
    c.paint(x, x + w, y, y + h, mid=ID_STEEL, shade=0.94, ao=1.0, height=0.0)
    c.paint(x, x + w, y, y + 1.2, mid=ID_DARK, shade=1.0, ao=0.6)


def leaves(c):
    """Herbs, close: leaf clumps from bright to shaded, wrapping round."""
    y0, h = SHEET.rows["leaves"]
    n = c.size
    sy, sx, Y, X = c.field(0, n, y0, y0 + h)
    a, b, d = (atlas.noise(c, s, r)[sy, sx] for s, r in ((51, 0.55), (52, 1.5), (53, 7.0)))
    v = 0.5 * a + 0.6 * b + 0.3 * d
    c.mid[sy, sx] = ID_LEAF
    c.shade[sy, sx] = np.clip(0.90 + 0.20 * v, 0.45, 1.30).astype(np.float32)
    c.height[sy, sx] = (0.012 * np.clip(v, -1.2, 1.5)).astype(np.float32)
    c.ao[sy, sx] = np.clip(0.88 + 0.16 * v, 0.55, 1.0).astype(np.float32)


def paint(ss=atlas.SS):
    c = atlas.Canvas(SHEET.size, ss, SHEET.ppm)
    YT.strips(c, SHEET, plain=("edge", "planter", "leaves"), knots=0.25)
    n = c.size
    y, h = SHEET.rows["edge"]
    c.paint(0, n, y, y + h, mid=ID_TOP, shade=0.98, ao=1.0, height=0.0)
    y, h = SHEET.rows["planter"]
    YT.boards(c, (0, y, n, h), ID_TIMBER, 0.1375, 0.012, seed=61, gap_mid=ID_DARK, gap_depth=0.014)
    front(c)
    x, y, w, h = SHEET.rects["back"]            # plain boards, seen between the slats
    YT.boards(c, (x, y, w, h), ID_BACK, 0.18, 0.006, seed=63, gap_depth=0.006, gap_ao=0.7)
    worktop(c)
    hood(c)
    x, y, w, h = SHEET.rects["soil"]
    c.paint(x, x + w, y, y + h, mid=ID_SOIL, shade=1.0, ao=0.7, height=-0.02)
    b = m(0.032)
    for r in ((x, x + b, y, y + h), (x + w - b, x + w, y, y + h), (x, x + w, y, y + b),
              (x, x + w, y + h - b, y + h)):
        YT.board(c, *r, ID_TIMBER, h=0.0, soft=0.4)
    leaves(c)
    atlas.paint_patches(c, SHEET.patches, {
        "end": (ID_TIMBER, 0.86, 0.95), "dark": (ID_DARK, 1.0, 0.6), "steel": (ID_STEEL, 1.0, 1.0),
        "steel_dark": (ID_STEEL, 0.62, 0.7), "back": (ID_BACK, 0.95, 0.9)})
    weather(c)
    c.pad()
    return c


def weather(c):
    """Two summers of cooking: soil at the foot, hand marks at the pulls, a
    ring or two on the worktop, heat-browned steel at the hood's lip."""
    w = weathering.Weather(c, clean=(ID_DARK,), steel=(ID_STEEL,))
    n = c.size
    w.grime(0.03)
    w.fade((ID_TIMBER, ID_BACK), amount=0.07, base=0.01)
    for name in ("front", "back"):
        x, y, rw, h = SHEET.rects[name]
        w.splash(x, x + rw, y, y + h, (ID_FRONT, ID_BACK), amount=0.20, fall=0.12, specks=0.15)
    y, h = SHEET.rows["planter"]
    w.splash(0, n, y, y + h, (ID_TIMBER,), amount=0.24, fall=0.08)
    w.runs(0, n, y, y + h, (ID_TIMBER,), 0.12, m(0.15))
    x, y, rw, h = SHEET.rects["top"]
    w.add("D", x, x + rw, y, y + h, lambda Y, X, nz: 0.09 * nz("blotch")
          + 0.10 * np.exp(-(y + h - Y) / m(0.06)), (ID_TOP,))
    sx, sy = x + m(TOP_X - 0.02), y + m(0.20)
    for dx, dy in ((0.0, 0.0), (0.21, 0.13)):   # glass rings
        w.add("D", sx + m(dx) - 5, sx + m(dx) + 5, sy + m(dy) - 5, sy + m(dy) + 5,
              lambda Y, X, nz, a=sx + m(dx), b=sy + m(dy): 0.12 * np.exp(
                  -((np.hypot(X - a, Y - b) - 2.6) / 0.5) ** 2), (ID_TOP,))
    x, y, rw, h = SHEET.rects["hood"]
    w.add("R", x, x + rw, y, y + h, lambda Y, X, nz: 0.14 * np.exp(-(Y - y) / m(0.05))
          * nz("blotch"), (ID_STEEL,))
    w.add("D", x, x + rw, y, y + h, lambda Y, X, nz: 0.08 * nz("blotch"), (ID_STEEL,))
    YT.weather_strips(w, SHEET, names=("slat", "post"), sun=0.09, dirt=0.06)
    return w


def check_layout():
    out = SHEET.problems()
    if SLAT_PITCH - SLAT_W < 0.06:
        out.append("the screen's slats leave under 60 mm between them")
    if TOP_X > HX - PLANTER_W - 0.005:
        out.append("the worktop runs into a planter")
    if SINK[1] > GRILL_X - GRILL_W / 2 - 0.2:
        out.append("no worktop left between the sink and the grill")
    if POST_T < 0.045:
        out.append("the screen's posts are too thin")
    return out


if __name__ == "__main__":
    YT.run(sys.modules[__name__], HERE)
