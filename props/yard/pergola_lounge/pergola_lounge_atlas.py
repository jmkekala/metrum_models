# SPDX-License-Identifier: GPL-3.0-or-later

"""pergola_lounge: the slatted pergola's dimensions, atlas and textures.

The numbers build.py builds from and the pixels they are painted into live
here together. Write the textures, from the repository root, before the
Blender build reads them:

    python3 props/yard/pergola_lounge/pergola_lounge_atlas.py export

Build frame: metres, Z up, the open side toward -Y, the sofa's corner at
-X +Y, the origin on the ground at the middle of the deck.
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

ASSET = "pergola_lounge"

# ================================================================ geometry
D = 1.75                       # the deck's half side
Z_DECK, DECK_T, LIP = 0.20, 0.028, 0.03
F = 1.45                       # the frame's half side, over its posts
POST = 0.12
Z_TOP = Z_DECK + 2.45          # the slats' top
SLAT_H, SLAT_W, SLAT_Y = 0.12, 0.045, 1.60      # high, wide, half length
SLAT_N = (8, 8, 6)             # per tier; the far tier's are as much wider and deeper
SLAT_X = 1.29                  # the outermost slats' middles
BEAM_H, BEAM_T = 0.15, 0.07
Z_BEAM = Z_TOP - SLAT_H + 0.02                  # the beams' top
# the sofa: an L along the back and the -X side, one cushion module deep
MOD = 0.78
SX, SY = -1.29, 1.29           # its outer corner
RUN = 3 * MOD                  # both runs, from that corner
BASE_Z, SEAT_Z, PANEL_Z, BACK_Z = 0.27, 0.41, 0.60, 0.74        # over the deck
PANEL_T, BACK_T = 0.05, 0.17
TABLE = (0.02, -0.02, 0.36, 0.30)               # its middle, half side, height

# ================================================================== atlas
ID_FRAME, ID_DECK, ID_CUSHION, ID_DARK, ID_WORN = 1, 2, 3, 4, 5
CLEAN = (ID_DARK,)
SURFACE = {ID_FRAME: (0.78, 0.0), ID_DECK: (0.88, 0.0), ID_CUSHION: (0.95, 0.0),
           ID_DARK: (0.95, 0.0), ID_WORN: (0.92, 0.0)}
VARIANTS = {
    "black": {ID_FRAME: (81, 80, 78), ID_DECK: (142, 131, 116), ID_CUSHION: (142, 142, 140),
              ID_WORN: (152, 143, 130)},
    "brown": {ID_FRAME: (109, 83, 62), ID_DECK: (130, 104, 80), ID_CUSHION: (158, 154, 146),
              ID_WORN: (142, 122, 101)},
}
DEFAULT_VARIANT = "black"
FIXED = {ID_DARK: (38, 35, 33)}

SHEET = YT.Sheet(
    strips={"post": (POST, POST, ID_FRAME), "beam": (BEAM_H, BEAM_T, ID_FRAME),
            "slat": (SLAT_H, SLAT_W, ID_FRAME), "skirt": (Z_DECK, 0.0, ID_DECK),
            "seat": (SEAT_Z, 0.0, ID_CUSHION), "back": (BACK_Z - SEAT_Z + 0.02, 0.0, ID_CUSHION),
            "panel": (BACK_Z, 0.0, ID_FRAME)},
    rects={"deck": (2 * D, 2 * D), "sofa": (RUN, RUN), "table": (2 * TABLE[2], 2 * TABLE[2]),
           "table_side": (2 * TABLE[2], TABLE[3])},
    patches=("end", "dark", "cushion"))
m = SHEET.m


# ================================================================ painting
def cushion(c, x0, x1, y0, y1, seed, axes="xy", puff=0.02):
    """One upholstered cushion: a soft rise, piped edges, a sag in it."""
    sy, sx, Y, X = c.field(x0, x1, y0, y1)
    if Y.size == 0:
        return
    d = np.full(Y.shape, 99.0, np.float32)
    if "x" in axes:
        d = np.minimum(d, np.minimum(X - x0, x1 - X))
    if "y" in axes:
        d = np.minimum(d, np.minimum(Y - y0, y1 - Y))
    n = atlas.noise(c, seed, 14.0)[sy, sx]
    c.mid[sy, sx] = ID_CUSHION
    c.height[sy, sx] = (puff * np.clip(d / 4.0, 0.0, 1.0) ** 0.5 + 0.002 * n).astype(np.float32)
    seam = d < 0.6
    c.shade[sy, sx] = ((0.97 + 0.06 * atlas.hash_unit(seed)) * (1.0 + 0.02 * n)
                       * np.where(seam, 0.70, 1.0)).astype(np.float32)
    c.ao[sy, sx] = np.where(seam, 0.6, 1.0).astype(np.float32)


def sofa(c):
    """The sofa from above, its corner at the rect's upper left; its front,
    whose cushions part at the same modules from that corner; and its
    boarded back."""
    n = c.size
    x, y, w, h = SHEET.rects["sofa"]
    c.paint(x, x + w, y, y + h, mid=ID_CUSHION, shade=1.0, ao=1.0, height=0.0)
    p, t, b = m(MOD), m(PANEL_T), m(PANEL_T + BACK_T)
    top = y + h
    for k in range(3):                          # the back run, then the side run
        a = x + k * p
        cushion(c, max(a, x + b) if k == 0 else a, a + p, top - p, top - b, 31 + k)
        cushion(c, max(a, x + t) if k == 0 else a, a + p, top - b, top - t, 41 + k, puff=0.012)
        if k:
            q = top - k * p
            cushion(c, x + b, x + p, q - p, q, 51 + k)
            cushion(c, x + t, x + b, q - p, q, 61 + k, puff=0.012)
    for r in ((x, x + w, top - t, top), (x, x + t, y, top)):
        YT.board(c, *r, ID_FRAME, h=0.0, seed=71)
    ys, hs = SHEET.rows["seat"]
    yb, hb = SHEET.rows["back"]
    step = m(BASE_Z)
    c.paint(0, n, ys, ys + step, mid=ID_DARK, shade=1.0, ao=0.5, height=-0.02)
    for k, (z0, z1) in enumerate(((0.05, 0.15), (0.162, BASE_Z))):
        YT.board(c, 0, n, ys + m(z0), ys + m(z1), ID_FRAME, h=0.004, axes="y", seed=73 + k)
    k = 0
    while k * p < n:
        cushion(c, k * p, min(n, k * p + p), ys + step, ys + hs, 81 + k, puff=0.012)
        cushion(c, k * p, min(n, k * p + p), yb, yb + hb, 91 + k, puff=0.02)
        k += 1
    y0, h0 = SHEET.rows["panel"]
    c.paint(0, n, y0, y0 + h0, mid=ID_CUSHION, shade=0.95, ao=0.9, height=0.0)
    c.paint(0, n, y0, y0 + m(PANEL_Z), mid=ID_DARK, shade=1.0, ao=0.5, height=-0.012)
    for k in range(5):
        z = 0.03 + k * 0.1165
        YT.board(c, 0, n, y0 + m(z), y0 + m(z + 0.10), ID_FRAME, h=0.004, axes="y", seed=101 + k)


def paint(ss=atlas.SS):
    c = atlas.Canvas(SHEET.size, ss, SHEET.ppm)
    YT.strips(c, SHEET, plain=("skirt", "seat", "back", "panel"), knots=0.25)
    n = c.size
    x, y, w, h = SHEET.rects["deck"]
    YT.boards(c, (x, y, w, h), ID_DECK, 0.1202, 0.005, seed=21, gap_mid=ID_DARK, tone=0.14,
              screws=[0.05 + 0.5667 * k for k in range(7)])
    YT.wear(c, x, x + w, y, y + h, (ID_DECK,), ID_WORN, amount=0.30, seed=901)
    y, h = SHEET.rows["skirt"]
    c.paint(0, n, y, y + h, mid=ID_DARK, shade=1.0, ao=0.6, height=-0.012)
    YT.board(c, 0, n, y + m(0.035), y + m(Z_DECK - DECK_T) - 0.4, ID_DECK, h=0.004, axes="y",
             shade=0.84, seed=23)
    c.paint(0, n, y + h - m(DECK_T), y + h, mid=ID_DECK, shade=0.90, ao=1.0, height=0.004)
    sofa(c)
    x, y, w, h = SHEET.rects["table"]
    YT.boards(c, (x, y, w, h), ID_FRAME, 0.0935, 0.010, seed=111, gap_mid=ID_DARK)
    x, y, w, h = SHEET.rects["table_side"]
    c.paint(x, x + w, y, y + h, mid=ID_DARK, shade=1.0, ao=0.5, height=-0.02)
    YT.board(c, x, x + w, y + h - m(0.045), y + h, ID_FRAME, h=0.004, axes="y", seed=113)
    for a in (x, x + w - m(0.07)):
        YT.board(c, a, a + m(0.07), y, y + h - m(0.045), ID_FRAME, h=0.0, axes="x", shade=0.95)
    atlas.paint_patches(c, SHEET.patches, {
        "end": (ID_FRAME, 0.88, 0.95), "dark": (ID_DARK, 1.0, 0.6),
        "cushion": (ID_CUSHION, 0.92, 0.85)})
    weather(c)
    c.pad()
    return c


def weather(c):
    """A few summers on: a path worn in from the open corner, dirt under the
    sofa's edge, soil on the skirt, the cushions a little dusty."""
    w = weathering.Weather(c, clean=(ID_DARK,))
    w.grime(0.03)
    x, y, rw, h = SHEET.rects["deck"]
    boards = (ID_DECK, ID_WORN)
    w.add("F", x, x + rw, y, y + h, lambda Y, X, nz: 0.05 + 0.13 * np.exp(-(
        ((X - x - rw * 0.66) / m(0.9)) ** 2 + ((Y - y - h * 0.22) / m(0.9)) ** 2))
        * (0.6 + 0.4 * nz("blotch")), boards)
    w.add("D", x, x + rw, y, y + h, lambda Y, X, nz: (0.05 + 0.10 * np.exp(
        -np.minimum(X - x, y + h - Y) / m(0.35))) * (0.5 + 0.5 * nz("blotch")), boards)
    w.add("G", x, x + rw, y, y + h, lambda Y, X, nz: 0.12 * np.exp(
        -np.minimum(X - x, y + h - Y) / m(0.2)) * nz("blotch"), boards)
    n = c.size
    y, h = SHEET.rows["skirt"]
    w.splash(0, n, y, y + h, (ID_DECK,), amount=0.28, fall=0.07, specks=0.2, speck_fall=0.1)
    x, y, rw, h = SHEET.rects["sofa"]
    w.add("D", x, x + rw, y, y + h, lambda Y, X, nz: 0.06 * nz("blotch"), (ID_CUSHION,))
    w.add("F", x, x + rw, y, y + h, lambda Y, X, nz: 0.06 * nz("big"), (ID_CUSHION,))
    YT.weather_strips(w, SHEET, names=("post", "beam", "slat"), sun=0.10, dirt=0.05)
    return w


def check_layout():
    out = SHEET.problems()
    if RUN > F - POST + 1.29:
        out.append("the sofa runs past the frame's posts")
    pitch = 2 * SLAT_X / (SLAT_N[0] - 1)
    if pitch - SLAT_W < 0.2:
        out.append("the slats stand closer than 0.2 m")
    if Z_BEAM - BEAM_H - Z_DECK < 2.1:
        out.append("under 2.1 m of headroom over the deck")
    return out


if __name__ == "__main__":
    YT.run(sys.modules[__name__], HERE)
