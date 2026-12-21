# SPDX-License-Identifier: GPL-3.0-or-later

"""terassi_kaide: the railed yard deck's dimensions, atlas and textures.

The numbers build.py builds from and the pixels they are painted into live
here together. Write the textures, from the repository root, before the
Blender build reads them:

    python3 props/yard/terassi_kaide/terassi_kaide_atlas.py export

Build frame: metres, Z up, the open front and its step toward -Y, the
origin on the ground at the middle of the deck.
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

ASSET = "terassi_kaide"

# ================================================================ geometry
DX, DY = 1.80, 1.50            # the deck's half width and half depth
Z_DECK, DECK_T = 0.30, 0.028
LIP = 0.03                     # the deck boards' overhang over the skirt
STEP_X, STEP_D, STEP_Z = 1.20, 0.32, 0.15
RAIL_TOP = Z_DECK + 0.90
RAIL_W, RAIL_T = 0.145, 0.028  # three broad boards, on the posts' outside
RAILS = (0.395, 0.625, 0.855)  # their lower edges over the ground
CAP_W, CAP_T = 0.12, 0.035     # the handrail, laid flat on the posts
POST = 0.09
POST_IN = RAIL_T + POST / 2.0  # a post's axis inside the deck's edge
POSTS_BACK = (-DX + POST_IN, -0.60, 0.58, DX - 0.05)
POSTS_SIDE = (-DY + 0.05, 0.02)
SEAT_Z, SEAT_T = Z_DECK + 0.45, 0.035
SEAT_W, SEAT_GAP, SEAT_N = 0.13, 0.012, 3
SEAT_Y1 = DY - RAIL_T - POST - 0.006            # just clear of the posts
SEAT_Y0 = SEAT_Y1 - SEAT_N * SEAT_W - (SEAT_N - 1) * SEAT_GAP
SEAT_X = (-DX + RAIL_T + POST + 0.02, DX - 0.02)
LEGS = (SEAT_X[0] + 0.25, 0.05, SEAT_X[1] - 0.25)
LEG_W, LEG_T = 0.095, 0.045

# ================================================================== atlas
ID_DECK, ID_RAIL, ID_SKIRT, ID_SEAT, ID_DARK, ID_WORN = 1, 2, 3, 4, 5, 6
CLEAN = (ID_DARK,)
SURFACE = {ID_DECK: (0.88, 0.0), ID_RAIL: (0.80, 0.0), ID_SKIRT: (0.84, 0.0),
           ID_SEAT: (0.80, 0.0), ID_DARK: (0.95, 0.0), ID_WORN: (0.92, 0.0)}
VARIANTS = {
    "brown": {ID_DECK: (122, 102, 83), ID_RAIL: (95, 69, 51), ID_SKIRT: (90, 67, 51),
              ID_SEAT: (104, 77, 58), ID_WORN: (134, 118, 101)},
    "grey": {ID_DECK: (138, 134, 126), ID_RAIL: (124, 121, 114), ID_SKIRT: (116, 112, 105),
             ID_SEAT: (132, 128, 120), ID_WORN: (150, 145, 136)},
}
DEFAULT_VARIANT = "brown"
FIXED = {ID_DARK: (40, 36, 32)}

SHEET = YT.Sheet(
    strips={"rail": (RAIL_W, RAIL_T, ID_RAIL), "cap": (CAP_W, CAP_T, ID_RAIL),
            "post": (POST, POST, ID_RAIL), "seat": (SEAT_W, SEAT_T, ID_SEAT),
            "leg": (LEG_W, LEG_T, ID_SEAT), "edge": (DECK_T, 0.0, ID_DECK)},
    rects={"deck": (2 * DX, 2 * DY), "skirt_x": (2 * DX, Z_DECK), "skirt_y": (2 * DY, Z_DECK),
           "tread": (2 * STEP_X, STEP_D + 0.03), "riser": (2 * STEP_X, STEP_Z),
           "bench": (SEAT_X[1] - SEAT_X[0], SEAT_Y1 - SEAT_Y0),
           "bench_front": (SEAT_X[1] - SEAT_X[0], SEAT_Z - Z_DECK)},
    patches=("end", "dark", "end_seat"))
m = SHEET.m


def skirt(c, name, boards, seed):
    """Boards along the foot, *boards* (z0, z1) in metres, over the dark
    under the deck; the deck boards' own edge along the top."""
    x, y, w, h = SHEET.rects[name]
    c.paint(x, x + w, y, y + h, mid=ID_DARK, shade=1.0, ao=0.6, height=-0.012)
    for k, (z0, z1) in enumerate(boards):
        YT.board(c, x, x + w, y + m(z0), y + m(z1), ID_SKIRT, h=0.004, axes="y",
                 shade=0.97 + 0.05 * (k % 2), seed=seed + k)


def paint(ss=atlas.SS):
    c = atlas.Canvas(SHEET.size, ss, SHEET.ppm)
    YT.strips(c, SHEET)
    x, y, w, h = SHEET.rects["deck"]
    # boards along the deck, nailed to joists every 0.6 m
    YT.boards(c, (x, y, w, h), ID_DECK, 0.120, 0.0050, seed=31, gap_mid=ID_DARK, tone=0.16,
              screws=[0.05 + 0.5833 * k for k in range(7)])
    x, y, w, h = SHEET.rects["tread"]
    YT.boards(c, (x, y, w, h), ID_DECK, 0.1125, 0.006, seed=33, gap_mid=ID_DARK, tone=0.16,
              screws=(0.06, 1.2, 2.34))
    x, y, w, h = SHEET.rects["bench"]
    YT.boards(c, (x, y, w, h), ID_SEAT, SEAT_W, SEAT_GAP, seed=35, gap_mid=ID_DARK)
    # LOD2's bench stands on one box: its front shows the legs
    x, y, w, h = SHEET.rects["bench_front"]
    c.paint(x, x + w, y, y + h, mid=ID_DARK, shade=1.0, ao=0.5, height=0.0)
    for u in LEGS:
        a = x + m(u - SEAT_X[0])
        c.paint(a, a + m(LEG_T + 0.02), y, y + h, mid=ID_SEAT, shade=0.7, ao=0.6)
    for k, name in enumerate(("skirt_x", "skirt_y")):
        skirt(c, name, ((0.012, 0.125), (0.140, Z_DECK - DECK_T - 0.004)), 41 + 7 * k)
        x, y, w, h = SHEET.rects[name]
        c.paint(x, x + w, y + h - m(DECK_T), y + h, mid=ID_DECK, shade=0.95, ao=1.0, height=0.004)
    skirt(c, "riser", ((0.010, STEP_Z - DECK_T - 0.003),), 57)
    x, y, w, h = SHEET.rects["riser"]
    c.paint(x, x + w, y + h - m(DECK_T), y + h, mid=ID_DECK, shade=0.95, ao=1.0, height=0.004)
    # stain worn off where people walk and sit
    x, y, w, h = SHEET.rects["deck"]
    YT.wear(c, x, x + w, y, y + h, (ID_DECK,), ID_WORN, amount=0.35, seed=901)
    x, y, w, h = SHEET.rects["tread"]
    YT.wear(c, x, x + w, y, y + h, (ID_DECK,), ID_WORN, amount=0.45, seed=903)
    for name, k in (("cap", 0.5), ("seat", 0.4), ("rail", 0.25)):
        a, b = SHEET.faces(name)[0]
        YT.wear(c, 0, c.size, a, b, (ID_RAIL, ID_SEAT), ID_WORN, amount=k, seed=905, edge=0.03)
    atlas.paint_patches(c, SHEET.patches, {
        "end": (ID_RAIL, 0.85, 0.95), "end_seat": (ID_SEAT, 0.85, 0.9),
        "dark": (ID_DARK, 1.0, 0.6)})
    weather(c)
    c.pad()
    return c


def weather(c):
    """Rain and boots: a worn path in from the step, dirt and a green film
    in the corner under the bench, soil on the skirt, the rail's top
    bleached."""
    w = weathering.Weather(c, clean=(ID_DARK,))
    w.grime(0.03)
    x, y, rw, h = SHEET.rects["deck"]
    w.add("F", x, x + rw, y, y + h, lambda Y, X, nz: 0.05 + 0.14 * np.exp(
        -((X - x - rw * 0.55) / m(0.8)) ** 2) * np.clip(1.2 - (Y - y) / h, 0.0, 1.0)
        * (0.6 + 0.4 * nz("blotch")), (ID_DECK, ID_WORN))
    w.add("D", x, x + rw, y, y + h, lambda Y, X, nz: (0.05 + 0.10 * atlas.smoothstep(
        y + 0.70 * h, y + 0.95 * h, Y) + 0.08 * np.exp(-(X - x) / m(0.2)))
        * (0.5 + 0.5 * nz("blotch")), (ID_DECK, ID_WORN))
    w.add("G", x, x + rw, y, y + h, lambda Y, X, nz: 0.16 * atlas.smoothstep(
        y + 0.70 * h, y + 0.95 * h, Y) * nz("blotch"), (ID_DECK, ID_WORN))
    x, y, rw, h = SHEET.rects["tread"]
    w.add("F", x, x + rw, y, y + h, lambda Y, X, nz: 0.12 * nz("big"), (ID_DECK, ID_WORN))
    w.add("D", x, x + rw, y, y + h, lambda Y, X, nz: 0.08 + 0.08 * nz("blotch"),
          (ID_DECK, ID_WORN))
    for name in ("skirt_x", "skirt_y", "riser"):
        x, y, rw, h = SHEET.rects[name]
        w.splash(x, x + rw, y, y + h, (ID_SKIRT,), amount=0.30, fall=0.08, specks=0.22,
                 speck_fall=0.12)
        w.add("G", x, x + rw, y, y + h, lambda Y, X, nz: 0.14 * np.exp(-(Y - y) / m(0.06))
              * nz("blotch"), (ID_SKIRT,))
    x, y, rw, h = SHEET.rects["bench"]
    w.add("F", x, x + rw, y, y + h, lambda Y, X, nz: 0.12 * (0.5 + 0.5 * nz("big")), (ID_SEAT,))
    YT.weather_strips(w, SHEET, sun=0.13, dirt=0.05)
    return w


def check_layout():
    out = SHEET.problems()
    if RAILS[-1] + RAIL_W > RAIL_TOP - CAP_T - 0.05 or RAILS[0] < Z_DECK + 0.05:
        out.append("the rail boards leave no gap under the handrail or over the deck")
    if min(b - a - RAIL_W for a, b in zip(RAILS, RAILS[1:])) < 0.06:
        out.append("a gap between two rail boards is under 60 mm")
    if DY + STEP_D + DY >= 4.0:
        out.append("the plan reaches 4 m")
    return out


if __name__ == "__main__":
    YT.run(sys.modules[__name__], HERE)
