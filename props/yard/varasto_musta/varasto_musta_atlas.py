# SPDX-License-Identifier: GPL-3.0-or-later

"""varasto_musta: the batten-clad shed's dimensions, atlas and textures.

The numbers build.py builds from and the pixels they are painted into live
here together. Write the textures, from the repository root, before the
Blender build reads them:

    python3 props/yard/varasto_musta/varasto_musta_atlas.py export

Build frame: metres, Z up, the door and the open wood bay toward -Y, the
origin on the ground at the middle of the body, which is also the plan
bounds' centre.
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

ASSET = "varasto_musta"

# ================================================================ geometry
HW, HD = 1.70, 0.95            # the body's half width and half depth
RX, RY = 1.90, 1.20            # the roof's
Z_FRONT, Z_BACK = 2.45, 2.15   # the roof sheet at its two edges
RT = 0.09                      # the roof's thickness, plumb
SPLIT = 0.12                   # the closed half ends here, the bay begins
Z_BASE = 0.08                  # sill beam and floor over the ground
DOOR_X, DOOR_W, DOOR_H = -0.79, 1.36, 2.00      # its middle, width, height
BACK_T = 0.05                  # the bay's back wall
POST = 0.10
SLAT_W, SLAT_T, SLAT_N = 0.145, 0.028, 7
SLAT_Z, SLAT_PITCH = 0.13, 0.262                # the lowest slat's foot
BEAM_W, BEAM_T = 0.14, 0.05                     # over the bay's mouth
LOG_X = (SPLIT + 0.03, 1.50)                    # the wood stack
LOG_Y = (-0.60, 0.86)
LOG_TOP = ((0.0, 1.60), (0.26, 1.66), (0.60, 1.62), (0.86, 1.47), (1.10, 1.24), (1.35, 1.17))
LOG_H = 1.70
PITCH = 0.09375                # one batten and its gap: 6 px


def z_top(y):
    return Z_FRONT + (Z_BACK - Z_FRONT) * (y + RY) / (2 * RY)


def z_under(y):
    return z_top(y) - RT


SLOPE = ((2 * RY) ** 2 + (Z_FRONT - Z_BACK) ** 2) ** 0.5

# ================================================================== atlas
ID_WALL, ID_DOOR, ID_SHEET, ID_SOFFIT, ID_STEEL, ID_BASE, ID_DARK = 1, 2, 3, 4, 5, 6, 7
ID_LOG, ID_BARK, ID_FLOOR = 8, 9, 10
CLEAN = (ID_DARK,)
SURFACE = {ID_WALL: (0.80, 0.0), ID_DOOR: (0.76, 0.0), ID_SHEET: (0.60, 0.0),
           ID_SOFFIT: (0.80, 0.0), ID_STEEL: (0.38, 0.8), ID_BASE: (0.92, 0.0),
           ID_DARK: (0.95, 0.0), ID_LOG: (0.86, 0.0), ID_BARK: (0.93, 0.0),
           ID_FLOOR: (0.88, 0.0)}
VARIANTS = {
    "black": {ID_WALL: (82, 80, 78), ID_DOOR: (89, 87, 85), ID_SHEET: (80, 83, 86)},
    "natural": {ID_WALL: (154, 123, 90), ID_DOOR: (162, 131, 98), ID_SHEET: (92, 95, 97)},
}
DEFAULT_VARIANT = "black"
FIXED = {ID_SOFFIT: (176, 150, 116), ID_STEEL: (150, 151, 150), ID_BASE: (128, 125, 118),
         ID_DARK: (40, 37, 35), ID_LOG: (214, 178, 128), ID_BARK: (112, 90, 70),
         ID_FLOOR: (134, 122, 106)}

SHEET = YT.Sheet(
    strips={"fascia": (RT, 0.0, ID_SHEET), "slat": (SLAT_W, SLAT_T, ID_WALL),
            "beam": (BEAM_W, BEAM_T, ID_WALL)},
    rects={"front": (HW + SPLIT, z_under(-HD)), "side": (2 * HD, z_under(-HD)),
           "back": (2 * HW, z_under(HD)), "roof": (2 * RX, SLOPE), "soffit": (RX, SLOPE),
           "logs": (LOG_X[1] - LOG_X[0], LOG_H - 0.02), "lengths": (LOG_Y[1] - LOG_Y[0], 1.6),
           "floor": (2 * HD - 0.06, HW - SPLIT)},
    patches=("end", "dark", "sill"))
m = SHEET.m


# ================================================================ painting
def battens(c, name, seed):
    """Upright battens over the sill, the pads and dark gap under it."""
    x, y, w, h = SHEET.rects[name]
    zb = m(Z_BASE)
    YT.boards(c, (x, y + zb, w, h - zb), ID_WALL, 0.070, PITCH - 0.070, along="v", seed=seed,
              gap_depth=0.020, crown=0.003, tone=0.15, grain=0.06, knots=0.2, gap_ao=0.55)
    c.paint(x, x + w, y, y + zb, mid=ID_DARK, shade=1.0, ao=0.6, height=-0.01)
    n = 3 if w < m(2.5) else 4
    for k in range(n):
        u = x + w * (0.03 + 0.94 * k / (n - 1.0))
        c.paint(max(x, u - m(0.13)), min(x + w, u + m(0.13)), y, y + zb, mid=ID_BASE,
                shade=0.95, ao=0.85, height=0.0)


def door(c):
    """Two leaves in the wall's own battens: a dark line round each and a
    long steel pull on either side of the meeting line."""
    x, y = SHEET.rects["front"][:2]
    x0 = x + m(DOOR_X - DOOR_W / 2 + HW)
    x1, y0, y1 = x0 + m(DOOR_W), y + m(Z_BASE), y + m(Z_BASE + DOOR_H)
    sl = c.sl(x0, x1, y0, y1)
    c.mid[sl] = ID_DOOR
    mid = (x0 + x1) / 2.0
    for a, b, p, q in ((x0 - 0.8, x0 + 0.4, y0, y1), (x1 - 0.4, x1 + 0.8, y0, y1),
                       (mid - 0.6, mid + 0.6, y0, y1), (x0, x1, y1 - 0.4, y1 + 0.9)):
        c.paint(a, b, p, q, mid=ID_DARK, shade=1.0, ao=0.5, height=-0.018)
    # ledges' screw heads, a line of them across each leaf
    for z in (0.22, 1.78):
        c.mul(x0 + 1, x1 - 1, y0 + m(z) - 0.4, y0 + m(z) + 0.4, 0.9)
    for d in (-1, 1):
        u = mid + d * m(0.062)
        c.paint(u - 1.6, u + 1.6, y0 + m(0.76), y0 + m(1.24), shade=0.85, ao=0.7)
        YT.board(c, u - 0.9, u + 0.9, y0 + m(0.78), y0 + m(1.22), ID_STEEL, h=0.035, soft=0.5)
    return mid, y0 + m(1.0)


def seams(c):
    """Folded sheet: a standing seam every 0.475 m, down the slope."""
    x, y, w, h = SHEET.rects["roof"]
    sy, sx, Y, X = c.field(x, x + w, y, y + h)
    p = w / 8.0
    k = np.floor((X - x) / p).astype(np.int64)
    d = np.abs(X - x - np.round((X - x) / p) * p)
    rib = np.clip(1.5 - d, 0.0, 1.0)
    c.mid[sy, sx] = ID_SHEET
    c.shade[sy, sx] = ((0.96 + 0.08 * atlas.hash_unit(k, 21)) * (1.0 + 0.10 * rib)
                       ).astype(np.float32)
    c.height[sy, sx] = (0.025 * rib).astype(np.float32)
    c.ao[sy, sx] = np.where((d > 1.3) & (d < 2.6), 0.85, 1.0).astype(np.float32)


def log_ends(c):
    """The stack's face: split and round ends, pale, bark on their rims and
    dark between them. A cell each of a jittered lattice."""
    x, y, w, h = SHEET.rects["logs"]
    sy, sx, Y, X = c.field(x, x + w, y, y + h)
    p, r = 7.2, 6.4                             # px between logs along a row, between rows
    row = np.floor((Y - y) / r).astype(np.int64)
    d1 = np.full(Y.shape, 1e9, np.float32)
    d2, near = d1.copy(), np.zeros(Y.shape, np.int64)
    rim = np.zeros(Y.shape, np.float32)
    for dr in (-1, 0, 1):
        q = row + dr
        off = 0.5 * (q % 2)
        col = np.floor((X - x) / p - off).astype(np.int64)
        for dc in (-1, 0, 1):
            j = col + dc
            cx = (j + off + 0.5 + 0.55 * (atlas.hash_unit(j, q, 31) - 0.5)) * p
            cy = (q + 0.5 + 0.45 * (atlas.hash_unit(j, q, 32) - 0.5)) * r
            # split logs: the cell stretched along a direction of its own
            a = 2 * np.pi * atlas.hash_unit(j, q, 33)
            s = 0.62 + 0.75 * atlas.hash_unit(j, q, 34)
            ex, ey = X - x - cx, Y - y - cy
            u, v = ex * np.cos(a) + ey * np.sin(a), -ex * np.sin(a) + ey * np.cos(a)
            d = np.hypot(u * s, v).astype(np.float32)
            closer = d < d1
            d2 = np.where(closer, d1, np.minimum(d2, d))
            rim = np.where(closer, u, rim)
            near = np.where(closer, j * 4096 + q, near)
            d1 = np.where(closer, d, d1)
    gap = d2 - d1
    c.mid[sy, sx] = np.where(gap < 0.75, ID_DARK, np.where(
        (gap < 2.6) & (rim > 0.3), ID_BARK, ID_LOG))
    tone = 0.66 + 0.44 * atlas.hash_unit(near, 35)
    c.shade[sy, sx] = (tone * (1.0 - 0.10 * np.clip(1.0 - d1 / 1.2, 0, 1))).astype(np.float32)
    c.height[sy, sx] = (0.02 * np.clip(gap / 2.0, 0.0, 1.0)
                        * (0.6 + 0.8 * atlas.hash_unit(near, 36))).astype(np.float32)
    c.ao[sy, sx] = (0.55 + 0.45 * np.clip(gap / 1.8, 0.0, 1.0)).astype(np.float32)


def log_lengths(c):
    """The stack from its side and from above: four ranks of 0.36 m logs,
    bark and split faces in turn."""
    x, y, w, h = SHEET.rects["lengths"]
    sy, sx, Y, X = c.field(x, x + w, y, y + h)
    p, rank = 6.0, w / 4.0
    i = np.floor((X - x) / rank).astype(np.int64)
    yy = Y - y + 3.0 * atlas.hash_unit(i, 41)
    k = np.floor(yy / p).astype(np.int64)
    t = np.abs(yy / p - k - 0.5) * 2.0
    e = np.minimum(X - x - i * rank, (i + 1) * rank - (X - x)) - 1.2 * atlas.hash_unit(i, k, 43)
    bark = atlas.hash_unit(i, k, 42) < 0.45
    hole = (t > 0.84) | (e < 0.5)
    c.mid[sy, sx] = np.where(hole, ID_DARK, np.where(bark, ID_BARK, ID_LOG))
    c.shade[sy, sx] = ((0.80 + 0.28 * atlas.hash_unit(i, k, 44))
                       * (1 + 0.06 * atlas.noise(c, 45, 9.0, 0.5)[sy, sx])).astype(np.float32)
    c.height[sy, sx] = (0.02 * np.sqrt(np.clip(1.0 - t ** 2, 0, 1))).astype(np.float32)
    c.ao[sy, sx] = np.where(hole, 0.5, 1.0 - 0.3 * t ** 2).astype(np.float32)


def paint(ss=atlas.SS):
    c = atlas.Canvas(SHEET.size, ss, SHEET.ppm)
    YT.strips(c, SHEET, plain=("fascia",), tone=0.06, grain=0.05, knots=0.2)
    y, h = SHEET.rows["fascia"]
    YT.board(c, 0, c.size, y, y + h, ID_SHEET, h=0.004, axes="y")
    for k, name in enumerate(("front", "side", "back")):
        battens(c, name, 51 + 7 * k)
    handle = door(c)
    seams(c)
    x, y, w, h = SHEET.rects["soffit"]
    YT.boards(c, (x, y, w, h), ID_SOFFIT, 0.095, 0.006, seed=71, gap_depth=0.003, gap_ao=0.8)
    for k in range(4):                          # rafters, mirrored about the middle
        u = x + m(0.02 + 0.60 * k)
        c.paint(u - 0.8, u + m(0.045) + 0.8, y, y + h, ao=0.7)
        YT.board(c, u, u + m(0.045), y, y + h, ID_SOFFIT, h=0.05, axes="x", shade=0.92)
    log_ends(c)
    log_lengths(c)
    x, y, w, h = SHEET.rects["floor"]
    YT.boards(c, (x, y, w, h), ID_FLOOR, 0.095, 0.012, along="v", seed=73, gap_mid=ID_DARK)
    atlas.paint_patches(c, SHEET.patches, {
        "end": (ID_WALL, 0.85, 0.95), "dark": (ID_DARK, 1.0, 0.6),
        "sill": (ID_FLOOR, 0.8, 0.85)})
    weather(c, handle)
    c.pad()
    return c


def weather(c, handle):
    """A few winters on: soil splashed on the battens' feet, stain bleached
    unevenly, dust under the eaves, bark litter on the bay's floor."""
    w = weathering.Weather(c, clean=(ID_DARK,), steel=(ID_STEEL, ID_SHEET))
    w.grime(0.03)
    w.fade((ID_WALL, ID_DOOR), amount=0.07, base=0.01)
    walls = (ID_WALL, ID_DOOR)
    for name in ("front", "side", "back"):
        x, y, rw, h = SHEET.rects[name]
        w.plinth(x, x + rw, y, y + m(Z_BASE), (ID_BASE,))
        w.splash(x, x + rw, y + m(Z_BASE), y + m(0.9), walls, amount=0.20, fall=0.14)
        w.shelter(x, x + rw, y + h - m(0.35), y + h - m(0.05), walls, amount=0.06)
    w.spot(handle[0], handle[1], m(0.09), (ID_DOOR,), amount=0.12)
    x, y, rw, h = SHEET.rects["roof"]
    w.roof(x, x + rw, y, h, SLOPE, (ID_SHEET,))
    x, y, rw, h = SHEET.rects["floor"]
    w.add("D", x, x + rw, y, y + h, lambda Y, X, nz: 0.12 + 0.25 * nz("speck")
          + 0.12 * nz("blotch"), (ID_FLOOR,))
    for name in ("logs", "lengths"):            # the oldest wood, at the foot, gone grey
        x, y, rw, h = SHEET.rects[name]
        w.add("F", x, x + rw, y, y + h, lambda Y, X, nz: 0.10 * nz("big"), (ID_LOG, ID_BARK))
        w.add("D", x, x + rw, y, y + h, lambda Y, X, nz: 0.06 + 0.10 * np.exp(
            -(Y - y) / m(0.25)), (ID_LOG, ID_BARK))
    YT.weather_strips(w, SHEET, sun=0.08, dirt=0.06)
    return w


def check_layout():
    out = SHEET.problems()
    if Z_BASE + DOOR_H + 0.10 > z_under(-HD):
        out.append("the door reaches the roof")
    if max(z for _, z in LOG_TOP) > z_under(LOG_Y[1]) - 0.2:
        out.append("the wood reaches the soffit")
    if SLAT_PITCH - SLAT_W < 0.08:
        out.append("the slats leave under 80 mm between them")
    if DOOR_X + DOOR_W / 2 > SPLIT - 0.1 or DOOR_X - DOOR_W / 2 < -HW + 0.1:
        out.append("the door leaves the closed half")
    return out


if __name__ == "__main__":
    YT.run(sys.modules[__name__], HERE)
