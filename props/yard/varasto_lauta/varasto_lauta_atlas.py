# SPDX-License-Identifier: GPL-3.0-or-later

"""varasto_lauta: the boarded garden shed's dimensions, atlas and textures.

The numbers build.py builds from and the pixels they are painted into live
here together. Write the textures, from the repository root, before the
Blender build reads them:

    python3 props/yard/varasto_lauta/varasto_lauta_atlas.py export

Build frame: metres, Z up, the door gable toward -Y, the origin on the ground
at the middle of the body, which is also the plan bounds' centre.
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
import glazing  # noqa: E402
import weathering  # noqa: E402
import yard_timber as YT  # noqa: E402

ASSET = "varasto_lauta"

# ================================================================ geometry
HW, HD = 1.20, 1.50            # the body's half width and half depth
RX, RY = 1.50, 1.80            # the roof's: 0.30 m over every wall
PITCH = math.radians(27.0)
TAN, COS = math.tan(PITCH), math.cos(PITCH)
ZR = 2.77                      # the tiles' surface at the ridge
RT = 0.08                      # the roof's thickness, plumb
RIDGE_UP = 0.04                # the ridge tile over that
BARGE_W, BARGE_T = 0.15, 0.028 # barge boards, square to the slope
BARGE_UP = 0.02                # their top edge over the tiles
Z_BASE = 0.08                  # the sill beam and its stones; the door's foot
DOOR_W, DOOR_H, DOOR_DEPTH = 1.50, 2.00, 0.05
WIN_W, WIN_H, WIN_Z, WIN_Y, WIN_DEPTH = 0.60, 0.50, 1.15, 0.15, 0.05
CASING, CORNER = 0.09, 0.12    # painted boards round openings, at corners
RAMP_D, RAMP_Z = 0.28, 0.075   # the plank ramp before the door


def z_top(x):
    return ZR - abs(x) * TAN


def z_under(x):
    return z_top(x) - RT


Z_WALL = z_under(HW)           # 2.079, the walls' tops at the eaves
Z_APEX = z_under(0.0)
SLOPE = RX / COS

# ================================================================== atlas
ID_WALL, ID_TRIM, ID_DOOR, ID_TILE, ID_GLASS, ID_METAL = 1, 2, 3, 4, 5, 6
ID_WOOD, ID_BASE, ID_DARK, ID_PLANK = 7, 8, 9, 10
GLASS = ID_GLASS
SURFACE = {ID_WALL: (0.84, 0.0), ID_TRIM: (0.64, 0.0), ID_DOOR: (0.62, 0.0),
           ID_TILE: (0.82, 0.0), ID_GLASS: (glazing.ROUGHNESS, 0.0), ID_METAL: (0.52, 0.0),
           ID_WOOD: (0.82, 0.0), ID_BASE: (0.92, 0.0), ID_DARK: (0.95, 0.0),
           ID_PLANK: (0.88, 0.0)}
VARIANTS = {
    "red": {ID_WALL: (126, 54, 44), ID_TRIM: (212, 208, 198), ID_DOOR: (178, 173, 160),
            ID_TILE: (108, 72, 60)},
    "brown": {ID_WALL: (92, 64, 47), ID_TRIM: (208, 202, 190), ID_DOOR: (112, 80, 57),
              ID_TILE: (74, 68, 64)},
}
DEFAULT_VARIANT = "red"
FIXED = {ID_GLASS: glazing.BASE, ID_METAL: (46, 45, 44), ID_WOOD: (150, 126, 98),
         ID_BASE: (128, 125, 118), ID_DARK: (44, 40, 37), ID_PLANK: (124, 112, 96)}

SHEET = YT.Sheet(
    strips={"barge": (BARGE_W, BARGE_T, ID_TRIM), "ridge": (0.29, 0.0, ID_TILE),
            "fascia": (RT, 0.0, ID_TRIM)},
    rects={"front": (2 * HW, Z_APEX), "back": (2 * HW, Z_APEX),
           "east": (2 * HD, Z_WALL), "west": (2 * HD, Z_WALL),
           "roof": (2 * RY, SLOPE), "soffit": (2 * RY, SLOPE),
           "ramp": (DOOR_W, RAMP_D + 0.02)},
    patches=("end", "dark", "reveal", "plank"))
m = SHEET.m


def hole(rect, s0, s1, z0, z1):
    x, y = SHEET.rects[rect][:2]
    return x + m(s0), x + m(s1), y + m(z0), y + m(z1)


def door_hole():
    return hole("front", HW - DOOR_W / 2, HW + DOOR_W / 2, Z_BASE, Z_BASE + DOOR_H)


def window_hole():
    s = WIN_Y + HD
    return hole("east", s - WIN_W / 2, s + WIN_W / 2, WIN_Z, WIN_Z + WIN_H)


# ================================================================ painting
def wall(c, name, seed):
    """Horizontal tongue-and-groove boards over the sill, white corner
    boards, the stones and dark gap under the sill."""
    x, y, w, h = SHEET.rects[name]
    zb = m(Z_BASE)
    YT.boards(c, (x, y + zb, w, h - zb), ID_WALL, 0.108, 0.012, seed=seed, gap_depth=0.008,
              tone=0.10, grain=0.045, gap_ao=0.7)
    top = y + min(h, m(Z_WALL))
    for a, b in ((x, x + m(CORNER)), (x + w - m(CORNER), x + w)):
        YT.board(c, a, b, y + zb, top, ID_TRIM, seed=seed + 5)
    c.paint(x, x + w, y, y + zb, mid=ID_DARK, shade=1.0, ao=0.6, height=-0.01)
    for k in range(4):
        u = x + w * (0.02 + 0.96 * k / 3.0)
        c.paint(max(x, u - m(0.14)), min(x + w, u + m(0.14)), y, y + zb, mid=ID_BASE,
                shade=0.95, ao=0.85, height=0.0)


def casing(c, box, sill=False):
    x0, x1, y0, y1 = box
    k = m(CASING)
    YT.board(c, x0 - k, x0, y0, y1 + k, ID_TRIM, seed=41)
    YT.board(c, x1, x1 + k, y0, y1 + k, ID_TRIM, seed=42)
    YT.board(c, x0 - k, x1 + k, y1, y1 + k, ID_TRIM, h=0.024, seed=43)
    if sill:
        YT.board(c, x0 - k, x1 + k, y0 - k * 0.7, y0, ID_TRIM, h=0.032, seed=44)


def door(c):
    """A pair of ledged leaves: chevron boarding meeting in a V on the
    middle, framed; strap hinges at the jambs, a pull and a hasp."""
    x0, x1, y0, y1 = door_hole()
    mid = (x0 + x1) / 2.0
    sy, sx, Y, X = c.field(x0, x1, y0, y1)
    pitch = m(0.098)
    # rows of boards falling from the meeting stiles toward the jambs
    q = (Y - y0 + np.abs(X - mid)) / math.sqrt(2.0)
    k = np.floor(q / pitch).astype(np.int64)
    t = q - k * pitch
    side = (X > mid).astype(np.int64)
    groove = np.clip((0.55 - np.minimum(t, pitch - t)) / 0.4, 0.0, 1.0)
    c.mid[sy, sx] = ID_DOOR
    c.shade[sy, sx] = (0.93 + 0.12 * atlas.hash_unit(k, side, 51)) * (1.0 - 0.18 * groove)
    c.height[sy, sx] = -0.006 * groove
    c.ao[sy, sx] = 1.0 - 0.3 * groove
    fr = m(0.085)
    for a, b in ((x0, mid - 0.4), (mid + 0.4, x1)):
        for r in ((a, a + fr, y0, y1), (b - fr, b, y0, y1), (a, b, y0, y0 + fr * 1.2),
                  (a, b, y1 - fr, y1)):
            YT.board(c, *r, ID_DOOR, h=0.016, shade=1.02, seed=53)
    c.paint(mid - 0.4, mid + 0.4, y0, y1, mid=ID_DARK, shade=1.0, ao=0.5, height=-0.01)
    for jamb, d in ((x0, 1), (x1, -1)):
        for z in (0.24, 1.72):
            c.stroke((jamb + d * 0.8, y0 + m(z)), (jamb + d * m(0.42), y0 + m(z)), m(0.034),
                     mid=ID_METAL, shade=1.0, height=0.022)
    c.stroke((mid + m(0.055), y0 + m(0.94)), (mid + m(0.055), y0 + m(1.10)), m(0.03),
             mid=ID_METAL, shade=1.1, height=0.04)
    c.rounded_rect(mid - m(0.05), y0 + m(1.19), m(0.13), m(0.045), 0.6, mid=ID_METAL,
                   shade=1.2, height=0.03)
    return mid, y0 + m(1.05)


def window(c):
    x0, x1, y0, y1 = window_hole()
    f, bar = m(0.045), m(0.032)
    c.paint(x0, x1, y0, y1, mid=ID_TRIM, shade=0.98, ao=0.9, height=0.012)
    c.paint(x0 + f, x1 - f, y0 + f, y1 - f, mid=ID_GLASS, shade=1.0, ao=0.95, height=0.0)
    cx, cy = (x0 + x1) / 2.0, (y0 + y1) / 2.0
    YT.board(c, cx - bar / 2, cx + bar / 2, y0 + f, y1 - f, ID_TRIM, h=0.012, soft=0.4)
    YT.board(c, x0 + f, x1 - f, cy - bar / 2, cy + bar / 2, ID_TRIM, h=0.012, soft=0.4)


def vent(c, name):
    x, y = SHEET.rects[name][:2]
    cx, cy = x + m(HW), y + m(2.42)
    w, h = m(0.12), m(0.10)
    YT.board(c, cx - w - 2, cx + w + 2, cy - h - 2, cy + h + 2, ID_TRIM, h=0.018)
    c.paint(cx - w, cx + w, cy - h, cy + h, mid=ID_DARK, shade=1.0, ao=0.6, height=0.0)
    for k in range(4):
        a = cy - h + (k + 0.4) * h / 2.0
        YT.board(c, cx - w, cx + w, a, a + h * 0.28, ID_TRIM, h=0.01, soft=0.3, axes="y",
                 shade=0.9)


def tiles(c, x, y, w, h):
    """Interlocking concrete tiles, U along the ridge, V up the slope: a
    roll and a pan every 0.25 m, courses of 0.335 m, each lapping the one
    below."""
    sy, sx, Y, X = c.field(x, x + w, y, y + h)
    tw, tc = m(0.25), m(SLOPE / 5.0)
    a, b = (X - x) / tw, (Y - y) / tc
    ku, kv = np.floor(a).astype(np.int64), np.floor(b).astype(np.int64)
    t = b - kv
    roll = 0.5 + 0.5 * np.cos(2.0 * np.pi * a)
    roll = roll ** 1.5
    c.mid[sy, sx] = ID_TILE
    c.height[sy, sx] = (0.028 * roll + 0.020 * (1.0 - t)).astype(np.float32)
    n = atlas.noise(c, 61, 1.0)[sy, sx]
    c.shade[sy, sx] = ((0.92 + 0.16 * atlas.hash_unit(ku, kv, 62)) * (1.0 + 0.04 * n)
                       * (0.93 + 0.07 * roll)).astype(np.float32)
    lap = np.clip((t - 0.90) / 0.08, 0.0, 1.0)
    c.ao[sy, sx] = ((1.0 - 0.35 * lap) * (0.82 + 0.18 * roll)).astype(np.float32)
    c.shade[sy, sx] *= (1.0 - 0.22 * lap).astype(np.float32)


def paint(ss=atlas.SS):
    c = atlas.Canvas(SHEET.size, ss, SHEET.ppm)
    YT.strips(c, SHEET, plain=("ridge", "fascia"), tone=0.04, grain=0.03, knots=0.12)
    n = c.size
    y, h = SHEET.rows["fascia"]
    YT.board(c, 0, n, y, y + h, ID_TRIM, h=0.004, axes="y", seed=31)
    c.paint(0, n, y + h - 1.6, y + h, mid=ID_TILE, shade=0.9, ao=0.9, height=0.004)
    y, h = SHEET.rows["ridge"]
    sy, sx, Y, X = c.field(0, n, y, y + h)
    c.mid[sy, sx] = ID_TILE
    t = np.mod(X, m(0.40)) / m(0.40)              # ridge tiles, 20 round the strip
    c.shade[sy, sx] = (0.94 + 0.12 * atlas.hash_unit(np.floor(X / m(0.40)).astype(np.int64), 63)
                       ) * np.where(t < 0.04, 0.75, 1.0)
    c.height[sy, sx] = (0.015 * np.clip(t * 12.0, 0.0, 1.0)).astype(np.float32)
    for k, name in enumerate(("front", "back", "east", "west")):
        wall(c, name, 21 + 7 * k)
    casing(c, door_hole())
    handle = door(c)
    casing(c, window_hole(), sill=True)
    window(c)
    vent(c, "front")
    vent(c, "back")
    tiles(c, *SHEET.rects["roof"])
    x, y, w, h = SHEET.rects["soffit"]
    YT.boards(c, (x, y, w, h), ID_WOOD, 0.095, 0.006, seed=71, gap_depth=0.003, gap_ao=0.8)
    x, y, w, h = SHEET.rects["ramp"]
    YT.boards(c, (x, y, w, h), ID_PLANK, 0.094, 0.008, seed=73, gap_mid=ID_DARK)
    atlas.paint_patches(c, SHEET.patches, {
        "end": (ID_TRIM, 0.92, 0.95), "dark": (ID_DARK, 1.0, 0.6),
        "reveal": (ID_TRIM, 0.92, 0.85), "plank": (ID_PLANK, 0.85, 0.85)})
    weather(c, handle)
    c.pad()
    return c


def weather(c, handle):
    """A painted shed some fifteen summers on: soil splashed up the feet of
    the walls, chalked paint, dust under the eaves, runs under the sill, a
    roof dirtier toward its eaves."""
    w = weathering.Weather(c, clean=(ID_GLASS,), steel=(ID_METAL,))
    w.grime(0.03)
    w.fade((ID_WALL, ID_TRIM, ID_DOOR), amount=0.09, base=0.02)
    painted = (ID_WALL, ID_TRIM)
    for name in ("front", "back", "east", "west"):
        x, y, rw, h = SHEET.rects[name]
        w.plinth(x, x + rw, y, y + m(Z_BASE), (ID_BASE,))
        w.splash(x, x + rw, y + m(Z_BASE), y + m(0.9), painted, amount=0.22, fall=0.16)
        if name in ("east", "west"):
            w.shelter(x, x + rw, y + h - m(0.35), y + h - m(0.05), painted, amount=0.08)
    x0, x1, y0, y1 = window_hole()
    sill = y0 - 0.7 * m(CASING)
    w.runs(x0 - m(CASING), x1 + m(CASING), sill - m(0.5), sill, (ID_WALL,), 0.15, m(0.2))
    w.window(x0 - m(CASING), sill, m(WIN_W + 2 * CASING), m(WIN_H + 1.7 * CASING), y0, y1,
             m(0.045), (ID_TRIM,), (ID_TRIM,))
    x0, x1, y0, y1 = door_hole()
    w.door(x0, x1, y0, y1, (ID_DOOR,), handle=handle)
    x, y, rw, h = SHEET.rects["roof"]
    w.roof(x, x + rw, y, h, SLOPE, (ID_TILE,))
    w.add("G", x, x + rw, y, y + h, lambda Y, X, nz: 0.10 * atlas.smoothstep(
        0.45, 0.95, nz("blotch")) * np.exp(-(Y - y) / m(0.6)), (ID_TILE,))
    x, y, rw, h = SHEET.rects["ramp"]
    w.add("F", x, x + rw, y, y + h, lambda Y, X, nz: 0.16 * np.exp(
        -((X - x - rw / 2) / m(0.35)) ** 2), (ID_PLANK,))
    w.add("D", x, x + rw, y, y + h, lambda Y, X, nz: 0.10 + 0.10 * nz("blotch"), (ID_PLANK,))
    YT.weather_strips(w, SHEET, sun=0.08, dirt=0.06)
    return w


def check_layout():
    out = SHEET.problems()
    gable = z_under(DOOR_W / 2 + CASING)
    if Z_BASE + DOOR_H + CASING > gable:
        out.append("the door's head casing reaches the roof (%.3f)" % gable)
    if WIN_Z + WIN_H + CASING > Z_WALL - 0.1:
        out.append("the window reaches the eave")
    return out


if __name__ == "__main__":
    YT.run(sys.modules[__name__], HERE)
