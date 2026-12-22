# SPDX-License-Identifier: GPL-3.0-or-later

"""Texture set of turvetyomaan_polttoainesailio, and the numbers its mesh
shares.

    python3 facade_atlas.py export

writes export/: an albedo per colour, and one ORM, normal map and emission
mask for all of them. build.py imports this module, so the layout and the
plan are stated here once.

Build frame: x along the front from its left end, 0..XE; y from the front
edge of the pad back, 0..YE; z up, the pad's top at SLAB.

The sheet holds single regions only, each a picture of one part: the pad from
above, the tank's side unrolled from its underside to its top (both sides of
the tank show it, so the lettering reads from either), its dished end, the
bund's sides, the roof's two faces, the pump cabinet, the extinguisher box and
the posts. What stands on the pad has its V from the pad's top, so the peat
follows the height. The painters are scripts/mill_kit.py's where the set
shares them; peat is weathering.Weather's settled-dust field in peat's colour.
"""

import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "scripts"))
import atlas  # noqa: E402
import lettering  # noqa: E402
import mill_kit as MK  # noqa: E402
import weathering  # noqa: E402
from mill_kit import ATLAS, LIT_FACTOR, PAD, PPM, bled, size  # noqa: E402,F401

ASSET = "turvetyomaan_polttoainesailio"
DEFAULT_VARIANT = "light_grey"
# the set's colours, with the tank's own paint and its lettering
TANKS = {"light_grey": {"tank": (166, 135, 72), "text": (46, 44, 40)},
         "faded_green": {"tank": (92, 112, 86), "text": (212, 212, 202)},
         "dull_red": {"tank": (178, 180, 174), "text": (58, 60, 62)}}
VARIANTS = {n: {**MK.PEAT[n], **t} for n, t in TANKS.items()}
PEAT_DUST = (113, 88, 66)                       # dry peat; wet, the same under a deep shade
(ID_SHEET, ID_SAFE, ID_RED, ID_WHITE, ID_BLACK, ID_TANK, ID_TEXT, ID_PUMP, ID_BUND,
 ID_TRAY) = range(1, 11)                       # the bund's inside: the same paint, dull with old oil and dust
SURFACE = {ID_SHEET: (0.50, 0.0), ID_SAFE: (0.55, 0.0), ID_RED: (0.45, 0.0), ID_WHITE: (0.50, 0.0),
           ID_BLACK: (0.55, 0.0), ID_TANK: (0.46, 0.0), ID_TEXT: (0.50, 0.0), ID_PUMP: (0.48, 0.0),
           ID_BUND: (0.58, 0.15), ID_TRAY: (0.95, 0.0)}
FIXED = {ID_SAFE: (186, 148, 44), ID_RED: (150, 40, 32), ID_WHITE: (206, 204, 196), ID_BLACK: (38, 37, 36),
         ID_PUMP: (138, 72, 54), ID_BUND: (118, 124, 126),
         ID_TRAY: (112, 114, 112)}
PAINTED = {ID_SHEET: "edge", ID_TANK: "tank", ID_TEXT: "text"}

# ================================================================== the plan
XE, YE, SLAB = 5.96, 2.96, 0.12                 # the pad, which is the plan on every tier
BUND = (0.16, 4.06, 0.38, 2.58)                 # x0, x1, y0, y1
BUND_H, RIM = 0.65, 0.06
TANK = (0.51, 3.71, 1.48, 1.12, 0.80)           # x0, x1, the axis's y and z, the radius
LENGTH = TANK[1] - TANK[0]
SADDLES = (1.21, 3.01)
POST, POST_X, POST_Y = 0.08, (0.40, 4.28), (0.22, 2.74)
ROOF = (0.06, 4.90, 0.05, 2.91)                 # the sheet's plan
ROOF_Z, ROOF_T, FALL = 2.47, 0.07, 0.10         # its top at the front edge, thickness, slope to the rear
CABINET = (4.56, 5.26, 0.98, 1.53, 1.50)        # x0, x1, y0, y1, height
EXT = (4.13, 4.43, 0.02, 0.17, 0.92, 0.56)      # the extinguisher box: x0, x1, y0, y1, z, height
GUARDS = ((5.70, 0.26), (5.70, 1.48), (5.70, 2.70))
GUARD_R, GUARD_H = 0.07, 1.00

# ==================================================================== layout
FINE, CLOSE = 96.0, 128.0                       # texels a metre of the equipment, of the pictures read near
HALF = math.pi * TANK[4]                        # from the tank's underside round one side to its top
HEAD = 2 * TANK[4] + 0.06
SLOPE = (ROOF[3] - ROOF[2]) * math.hypot(1.0, FALL)
_roof = size(ROOF[1] - ROOF[0], SLOPE)
R, _y1 = MK.shelves([
    {"tank": size(LENGTH, HALF, FINE), "head": size(HEAD, HEAD, FINE), "pad": size(XE, YE),
     "guard": size(2 * math.pi * GUARD_R, GUARD_H, FINE)},
    {"roof": _roof, "under": _roof, "front": size(CABINET[1] - CABINET[0], CABINET[4], CLOSE),
     "side": size(CABINET[3] - CABINET[2], CABINET[4], CLOSE), "box": size(EXT[1] - EXT[0], EXT[5], CLOSE)},
    {"bund": size(BUND[1] - BUND[0], BUND_H, FINE), "bund_end": size(BUND[3] - BUND[2], BUND_H, FINE),
     "inner": (24.0, BUND_H * FINE, FINE)},
    {"kerb": size(XE, SLAB), "leg": (170.0, 16.0, 72.0)}], 10.0, x=10.0, gap=12.0)
PATCHES = MK.patch_row(("edge", "edged", "dark", "floor", "rim", "saddle", "rail", "hose", "metal", "lamp", "red", "redd",
                        "pump", "tank", "yellow"), _y1 + 4.0, x=12, cell=24, pitch=38)
PATCH_SPEC = {**MK.PATCH_SPEC, "edged": (MK.ID_EDGE, 0.72, 0.75), "hose": (MK.ID_RUBBER, 1.0, 0.9),
              "metal": (MK.ID_HANDLE, 0.95, 1.0),
              "floor": (ID_TRAY, 0.34, 0.35), "rim": (ID_BUND, 1.05, 1.0), "saddle": (ID_BUND, 0.55, 0.6), "red": (ID_RED, 1.0, 1.0), "redd": (ID_RED, 0.80, 0.9),
              "pump": (ID_PUMP, 0.92, 1.0), "tank": (ID_TANK, 0.96, 1.0), "yellow": (ID_SAFE, 0.95, 1.0)}


# ================================================================== painters
def diamond(c, x, y, r, sign):
    """A hazard diamond of half width *r* pixels: a red border round a white
    field with a black flame or exclamation mark. No text."""
    for q, mid in ((r, ID_RED), (0.80 * r, ID_WHITE)):
        c.shape(x - r, x + r, y - r, y + r, lambda X, Y, q=q: np.abs(X - x) + np.abs(Y - y) <= q, mid, 1.0, 1.0, 0.0)
    if sign == "flame":
        def tongue(m, lo, w, h):
            """A drop, its foot at row *lo*, leaning a little to one side."""
            def test(X, Y):
                t = np.clip((Y - lo) / h, 0.0, 1.0)
                half = w * np.sqrt(np.clip(t / 0.28, 0, 1)) * (1.0 - np.clip((t - 0.28) / 0.72, 0, 1)) ** 0.75
                return (np.abs(X - m - 0.12 * w * np.sin(5.0 * t)) <= half) & (Y >= lo) & (Y <= lo + h)
            return test
        b = (x - r, x + r, y - r, y + r)
        c.shape(*b, tongue(x, y - 0.32 * r, 0.27 * r, 0.80 * r), ID_BLACK, 1.0)
        c.shape(*b, tongue(x + 0.02 * r, y - 0.28 * r, 0.12 * r, 0.32 * r), ID_WHITE, 1.0)
        c.paint(x - 0.30 * r, x + 0.30 * r, y - 0.44 * r, y - 0.37 * r, ID_BLACK, 1.0)
    else:
        c.stroke((x, y + 0.38 * r), (x, y - 0.06 * r), 0.17 * r, ID_BLACK, 1.0)
        c.disc(x, y - 0.33 * r, 0.10 * r, ID_BLACK, 1.0)


def paint_tank(c):
    """The tank's side from its underside up, and its dished end: sheets
    welded end to end, a strap over each saddle, DIESEL and two diamonds."""
    x, y, w, h, p = R["tank"]
    c.paint(*bled(R["tank"]), ID_TANK, 1.0, 1.0, height=0.0)
    for i, s in enumerate((0.0, 1.10, 2.10, LENGTH)):
        q = x + s * p
        if i < 3:
            c.mul(q, x + w, y - PAD, y + h + PAD, 1.0 + 0.05 * (float(atlas.hash_unit(7, i)) - 0.5))
        c.paint(q - 1.4, q + 1.4, y - PAD, y + h + PAD, ID_TANK, 0.84, 0.9, height=0.004)
    for s in SADDLES:
        q = x + (s - TANK[0]) * p
        c.paint(q - 3.0, q + 3.0, y - PAD, y + h + PAD, ID_TANK, 0.70, 0.85, height=0.008)
        c.mul(q + 3.0, q + 4.0, y - PAD, y + h + PAD, 0.72, ao=0.75)
        c.mul(q - 4.0, q - 3.0, y - PAD, y + h + PAD, 0.72, ao=0.75)
    # what the bund and the roof keep from the sky
    sy, sx, Y, _X = c.field(x - PAD, x + w + PAD, y - PAD, y + h + PAD)
    t = np.clip((Y - y) / h, 0.0, 1.0)
    low = atlas.smoothstep(0.42, 0.10, t)
    c.shade[sy, sx] *= 1.0 - 0.22 * low
    c.ao[sy, sx] *= 1.0 - 0.45 * low
    m = 1.42 * p                                # the lettering's middle, a little over the tank's
    lettering.centred_text(c, "DIESEL", (x + 0.80 * p, y + m - 20, 1.50 * p, 40), 0.32 * p, 0.058 * p, ID_TEXT, 0.16,
                           shade=1.0)
    diamond(c, x + 0.36 * p, y + m, 0.20 * p, "flame")
    diamond(c, x + 2.84 * p, y + m, 0.20 * p, "mark")

    x, y, w, h, p = R["head"]
    a, b, r = x + w / 2, y + h / 2, TANK[4] * p
    c.paint(*bled(R["head"]), ID_TANK, 0.97, 1.0, height=0.0)
    c.disc(a, b, 0.86 * r, ID_TANK, 0.86, 0.9, inner=0.86 * r - 1.6)
    sy, sx, Y, _X = c.field(*bled(R["head"]))
    low = atlas.smoothstep(b - 0.05 * r, b - 0.70 * r, Y)
    c.shade[sy, sx] *= 1.0 - 0.22 * low
    c.ao[sy, sx] *= 1.0 - 0.45 * low
    diamond(c, a, b + 0.30 * r, 0.20 * p, "flame")


def paint_bund(c):
    """Welded sheet with upright stiffeners, a folded rim; its inside falls
    into shade."""
    for name, n in (("bund", 6), ("bund_end", 4)):
        x, y, w, h, p = R[name]
        c.paint(*bled(R[name]), ID_BUND, 1.0, 1.0, height=0.0)
        for i in range(n + 1):
            q = x + w * i / n
            c.mul(q - 5.0, q + 5.0, y - PAD, y + h, 0.80, ao=0.75)
            c.paint(q - 3.0, q + 3.0, y - PAD, y + h, ID_BUND, 1.05, 1.0, height=0.035)
        c.mul(x - PAD, x + w + PAD, y + h - 7.5, y + h - 5.5, 0.66, ao=0.7)
        c.paint(x - PAD, x + w + PAD, y + h - 5.5, y + h + PAD, ID_BUND, 1.10, 1.0, height=0.040)
    x, y, w, h, p = R["inner"]
    c.paint(*bled(R["inner"]), ID_TRAY, 1.0, 1.0, height=0.0)
    sy, sx, Y, _X = c.field(*bled(R["inner"]))
    t = np.clip((Y - y) / h, 0.0, 1.0)
    c.shade[sy, sx] = 0.32 + 0.45 * t ** 1.5
    c.ao[sy, sx] = 0.25 + 0.65 * t


def paint_roof(c):
    """The ribbed sheet from above, V from its low rear edge up, and from
    below, where the ribs run on between two purlins' shadows."""
    x, y, w, h, p = R["roof"]
    b = bled(R["roof"])
    MK.ribs(c, *b, x_ref=x, mid=ID_SHEET)
    for i in range(5):
        q = x + i * 64.0
        c.mul(q, min(q + 64, b[1]), b[2], b[3], 1.0 + 0.08 * (float(atlas.hash_unit(33, i)) - 0.5))
    for z in (0.12, 0.5, 0.88):                 # the screws' rows
        for i in range(int(w / 16)):
            c.disc(x + 16.0 * i + 13.0, y + z * h, 0.7, ID_SHEET, 0.62, 0.9)
    x, y, w, h, p = R["under"]
    b = bled(R["under"])
    MK.ribs(c, *b, x_ref=x, mid=MK.ID_EDGE)
    c.mul(*b, 0.72, ao=0.6)
    for z in (0.33, 0.67):
        c.paint(b[0], b[1], y + z * h - 3, y + z * h + 3, MK.ID_EDGE, 0.80, 0.7, height=0.05)
        c.mul(b[0], b[1], y + z * h - 5, y + z * h - 3, 0.7)


def paint_cabinet(c):
    """The pump cabinet: a dial window and keys over the door, the holster the
    nozzle hangs in, a diamond, and louvred sides."""
    x, y, w, h, p = R["front"]
    c.paint(*bled(R["front"]), ID_PUMP, 1.0, 1.0, height=0.0)
    c.paint(x - PAD, x + w + PAD, y - PAD, y + 0.09 * p, ID_BLACK, 1.0, 0.9, height=-0.01)
    a, b = x + 0.05 * p, x + 0.65 * p

    def panel(lo, hi):
        c.paint(a - 1.2, b + 1.2, y + lo * p - 1.2, y + hi * p + 1.2, ID_PUMP, 0.55, 0.7, height=-0.006)
        c.paint(a, b, y + lo * p, y + hi * p, ID_PUMP, 1.03, 1.0, height=0.004)
    panel(0.13, 0.92)
    c.paint(x + 0.04 * p, x + 0.66 * p, y + 1.10 * p, y + 1.44 * p, ID_BLACK, 1.25, 1.0, height=0.0)
    c.paint(x + 0.09 * p, x + 0.43 * p, y + 1.26 * p, y + 1.40 * p, ID_WHITE, 0.62, 0.9, height=-0.004)
    for i in range(5):                          # the counter's wheels
        q = x + (0.115 + 0.062 * i) * p
        c.paint(q, q + 0.045 * p, y + 1.285 * p, y + 1.375 * p, ID_BLACK, 1.0, 0.9, height=-0.006)
        c.paint(q + 2.0, q + 3.4, y + 1.305 * p, y + 1.355 * p, ID_WHITE, 0.95)
    for i in range(3):
        for j in range(3):
            c.paint(x + (0.485 + 0.055 * i) * p, x + (0.525 + 0.055 * i) * p, y + (1.26 + 0.05 * j) * p,
                    y + (1.295 + 0.05 * j) * p, ID_WHITE, 0.80, 1.0, height=0.004)
    c.disc(x + 0.17 * p, y + 1.175 * p, 0.035 * p, ID_RED, 1.0, 1.0, height=0.01)
    c.disc(x + 0.29 * p, y + 1.175 * p, 0.035 * p, ID_SAFE, 0.55, 1.0, height=0.01)
    c.rounded_rect(x + 0.40 * p, y + 0.95 * p, 0.25 * p, 0.22 * p, 4.0, ID_BLACK, 0.8, 0.6, height=-0.02)
    diamond(c, x + 0.33 * p, y + 0.66 * p, 0.125 * p, "flame")
    c.disc(x + 0.12 * p, y + 0.60 * p, 2.6, MK.ID_HANDLE, 0.8, 0.9, height=0.01)

    x, y, w, h, p = R["side"]
    c.paint(*bled(R["side"]), ID_PUMP, 0.96, 1.0, height=0.0)
    c.paint(x - PAD, x + w + PAD, y - PAD, y + 0.09 * p, ID_BLACK, 1.0, 0.9, height=-0.01)
    for i in range(7):
        q = y + (0.95 + 0.055 * i) * p
        c.paint(x + 0.12 * p, x + w - 0.12 * p, q, q + 3.2, ID_BLACK, 1.0, 0.7, height=-0.01)
    c.mul(x + 0.05 * p, x + w - 0.05 * p, y + 0.80 * p, y + 0.81 * p, 0.6, ao=0.75)


def paint_box(c):
    """The fire extinguisher's box: its lid's edge, a catch and a white plate
    with the extinguisher's outline."""
    x, y, w, h, p = R["box"]
    c.paint(*bled(R["box"]), ID_RED, 0.72, 0.9, height=0.0)
    c.paint(x + 2, x + w - 2, y + 2, y + h - 2, ID_RED, 1.0, 1.0, height=0.008)
    c.paint(x + 6, x + w - 6, y + 14, y + h - 9, ID_WHITE, 1.0, 1.0, height=0.008)
    m, z = x + w / 2, y + 18
    c.rounded_rect(m - 5.5, z, 11.0, 27.0, 3.5, ID_RED, 1.0)
    c.paint(m - 2.0, m + 2.0, z + 26, z + 32, ID_RED, 1.0)
    c.stroke((m - 5, z + 33), (m + 6, z + 33), 2.2, ID_RED, 1.0)
    c.stroke((m + 6, z + 33), (m + 9, z + 22), 1.8, ID_RED, 1.0)
    c.paint(m - 4, m + 4, y + 5, y + 9, MK.ID_HANDLE, 0.8, 1.0, height=0.014)


def paint_guard(c):
    """A bumper post: black and yellow bands, the paint knocked off here and
    there."""
    x, y, w, h, p = R["guard"]
    c.paint(*bled(R["guard"]), ID_SAFE, 1.0, 1.0, height=0.0)
    for z in (0.20, 0.60):                      # wide bands: they hold on the coarse mips
        c.paint(x - PAD, x + w + PAD, y + z * p, y + (z + 0.20) * p, ID_BLACK, 1.0, 1.0, height=0.0)
    for i, z in enumerate((0.36, 0.47, 0.55, 0.62, 0.74)):
        q = x + w * float(atlas.hash_unit(41, i))
        c.paint(max(x, q - 2.5), q + 1.5, y + z * p, y + z * p + 2.0, MK.ID_HANDLE, 0.45, 1.0, height=0.0)


def paint_leg(c):
    """A roof post, U from the pad up."""
    x, y, w, h, p = R["leg"]
    c.paint(*bled(R["leg"]), MK.ID_EDGE, 1.0, 1.0, height=0.0)


STANDS = {"bund": BUND, "cabinet": CABINET[:4]}


def outside(name, X, Y):
    """How far the pad's points (metres) lie outside what stands there."""
    x0, x1, y0, y1 = STANDS[name]
    return np.hypot(np.maximum(np.maximum(x0 - X, X - x1), 0.0), np.maximum(np.maximum(y0 - Y, Y - y1), 0.0))


def paint_pad(c):
    """The pad from above: cast concrete with one joint, base plates under
    the posts, shade round what stands on it, oil where the nozzle drips."""
    x, y, w, h, p = R["pad"]
    b = bled(R["pad"])
    c.paint(*b, MK.ID_CONC, 1.0, 1.0, height=0.0)
    c.mul(x + w / 2, b[1], b[2], b[3], 1.03)
    c.mul(x + w / 2 - 0.7, x + w / 2 + 0.7, b[2], b[3], 0.66, ao=0.75)
    sy, sx, Y, X = c.field(*b)
    X, Y = (X - x) / p, (Y - y) / p
    for name in STANDS:
        d = outside(name, X, Y)
        c.shade[sy, sx] *= 1.0 - 0.30 * np.exp(-d / 0.07)
        c.ao[sy, sx] *= 1.0 - 0.55 * np.exp(-d / 0.16)
    n = atlas.noise(c, 61, 9.0)[sy, sx]
    for a, q, r, k in ((4.92, 0.70, 0.30, 0.52), (5.28, 0.52, 0.17, 0.42), (4.52, 0.42, 0.13, 0.34), (4.25, 1.9, 0.16, 0.30)):
        d = np.hypot(X - a, 1.25 * (Y - q)) / r + 0.22 * n
        c.shade[sy, sx] *= 1.0 - k * atlas.smoothstep(1.15, 0.55, d)
    for a in POST_X:
        for q in POST_Y:
            c.paint(x + (a - 0.09) * p, x + (a + 0.09) * p, y + (q - 0.09) * p, y + (q + 0.09) * p, MK.ID_EDGE, 0.80, 0.8,
                    height=0.01)
    x, y, w, h, p = R["kerb"]
    c.paint(*bled(R["kerb"]), MK.ID_CONC, 0.94, 0.9, height=0.0)
    c.mul(x + w / 2 - 0.7, x + w / 2 + 0.7, y - PAD, y + h + PAD, 0.66, ao=0.75)


# =================================================================== weather
def dust(w, name, ids, amount, reach, wet=0.35):
    """Peat at the foot of region *name*, whose V is the height from the pad:
    thick at the foot, thinning over about 2 * *reach* metres with a ragged
    upper edge, a damp layer deepening the shade under it."""
    x, y, rw, rh, p = R[name]

    def dry(Y, X, nz):
        z = np.clip((Y - y) / p, 0.0, None) * (1.20 - 0.4 * nz("big"))
        return (amount * np.exp(-(z / reach) ** 2.2) * (0.72 + 0.28 * nz("blotch"))
                + 0.22 * nz("speck") * np.exp(-z / (0.8 * reach)))
    w.coal(*bled(R[name]), dry, ids, dark=0.0)
    w.coal(*bled(R[name]), lambda Y, X, nz: wet * np.exp(-np.clip((Y - y) / p, 0.0, None) / 0.07)
           * (0.5 + 0.5 * nz("blotch")), ids, dark=0.60)


def lie(w, name, ids, amount, top=True, reach=0.05):
    """Peat lying on region *name*'s ledges: along its *top* or its foot."""
    x, y, rw, rh, p = R[name]
    q = y + rh if top else y
    w.coal(*bled(R[name]), lambda Y, X, nz: amount * np.exp(-np.abs(Y - q) / (reach * p)) * (0.4 + 0.6 * nz("blotch")),
           ids, dark=0.05)


def weather(c):
    """Peat on the pad and the foot of all that stands on it, thinly on the
    tank's back, the roof and the cabinet; the lamp stays clean."""
    M = MK
    w = weathering.Weather(c, clean=(M.ID_LAMP,), coal_dust=PEAT_DUST,
                           steel=(M.ID_STEEL, M.ID_RAIL, M.ID_HANDLE, ID_SHEET, ID_SAFE, ID_BUND))
    w.grime(0.05)
    w.fade((ID_TANK, ID_PUMP, ID_RED, M.ID_EDGE, ID_SHEET, ID_SAFE), 0.10, 0.03)

    x, y, rw, rh, p = R["pad"]                  # thick at the edges and against what stands there, worn between

    def pad(Y, X, nz):
        X, Y = (X - x) / p, (Y - y) / p
        edge = np.minimum(np.minimum(X, XE - X), np.minimum(Y, YE - Y))
        near = np.minimum(outside("bund", X, Y), outside("cabinet", X, Y))
        path = np.exp(-(np.hypot((X - 4.95) / 0.75, (Y - 0.45) / 0.55)) ** 2)
        v = 0.30 + 0.30 * nz("blotch") + 0.35 * np.exp(-edge / 0.16) + 0.38 * np.exp(-near / 0.10)
        return np.clip(v, 0.0, 0.92) * (1.0 - 0.62 * path) * (0.75 + 0.35 * nz("big"))
    w.coal(*bled(R["pad"]), pad, (M.ID_CONC, M.ID_EDGE), dark=0.10)
    dust(w, "kerb", (M.ID_CONC,), 0.90, 0.20, 0.7)

    for n in ("bund", "bund_end"):
        dust(w, n, (ID_BUND,), 0.80, 0.30, 0.5)
        x, y, rw, rh, p = R[n]
        w.runs(x - PAD, x + rw + PAD, y, y + rh - 5, (ID_BUND,), 0.16, 26.0)
        w.add("R", x, x + rw, y, y + rh - 5, lambda Y, X, nz, t=y + rh - 5: 0.30 * atlas.smoothstep(
            1.0, 2.0, nz("runs")) * np.exp(-(t - Y) / 14.0), (ID_BUND,))
        lie(w, n, (ID_BUND,), 0.35)
    w.coal(*bled(R["inner"]), lambda Y, X, nz: 0.18 + 0.2 * nz("blotch"), dark=0.0)

    x, y, rw, rh, p = R["tank"]                 # streaks from the fillers, dust where the sheet lies back
    paint = (ID_TANK,)
    w.runs(x - PAD, x + rw + PAD, y, y + rh + PAD, paint, 0.26, 110.0, noise="long")
    w.wash(paint, 0.014)
    w.coal(*bled(R["tank"]), lambda Y, X, nz: 0.40 * atlas.smoothstep(0.66, 0.98, (Y - y) / rh)
           * (0.55 + 0.45 * nz("blotch")) + 0.22 * nz("blotch") * atlas.smoothstep(0.55, 0.25, (Y - y) / rh), paint, dark=0.0)
    m = x + 1.60 * p                            # diesel run down from the filler
    w.add("D", m - 16, m + 16, y + 0.45 * rh, y + rh, lambda Y, X, nz: 0.34 * np.exp(-((X - m) / 7.0) ** 2)
          * atlas.smoothstep(-0.6, 1.0, nz("runs")) * atlas.smoothstep(0.45, 0.9, (Y - y) / rh), paint)
    w.coal(*bled(R["head"]), lambda Y, X, nz: 0.06 + 0.10 * nz("blotch"), paint, dark=0.0)

    for n in ("front", "side"):
        dust(w, n, (ID_PUMP, ID_BLACK), 0.66, 0.34)
        lie(w, n, (ID_PUMP,), 0.25)
    x, y, rw, rh, p = R["front"]
    w.spot(x + 0.50 * p, y + 0.93 * p, 0.13 * p, (ID_PUMP,), 0.30)
    w.runs(x + 0.36 * p, x + rw, y + 0.10 * p, y + 0.95 * p, (ID_PUMP,), 0.35, 40.0)
    lie(w, "box", (ID_RED,), 0.40)
    lie(w, "box", (ID_RED,), 0.30, top=False)
    dust(w, "guard", (ID_SAFE, ID_BLACK, M.ID_HANDLE), 0.78, 0.30)
    x, y, rw, rh, p = R["leg"]
    w.coal(*bled(R["leg"]), lambda Y, X, nz: 0.80 * np.exp(-(np.clip((X - x) / p, 0, None) / 0.38) ** 2)
           * (0.7 + 0.3 * nz("blotch")), (M.ID_EDGE,), dark=0.05)

    x, y, rw, rh, p = R["roof"]
    w.roof(x - PAD, x + rw + PAD, y, rh, SLOPE, (ID_SHEET,))
    w.coal(*bled(R["roof"]), lambda Y, X, nz: 0.07 + 0.12 * nz("big") + 0.26 * np.exp(
        -np.clip(Y - y, 0.0, None) / (0.35 * p)) * nz("blotch"), (ID_SHEET,), dark=0.0)
    for n, v in (("edge", 0.10), ("pump", 0.45), ("redd", 0.45), ("rim", 0.35), ("floor", 0.45), ("saddle", 0.25), ("rail", 0.15), ("tank", 0.30), ("yellow", 0.25)):
        x, y, rw, rh = PATCHES[n]
        w.coal(x - PAD, x + rw + PAD, y - PAD, y + rh + PAD, v, dark=0.0)


# ==================================================================== checks
def check_regions():
    rects = {k: v[:4] for k, v in R.items()}
    rects.update({"patch_" + k: r for k, r in PATCHES.items()})
    bad = atlas.region_problems(rects, ATLAS)
    if bad:
        raise ValueError("atlas layout: " + "; ".join(bad))


# ================================================================== painting
def paint(ss=atlas.SS):
    """Paint once: ids, shade, AO and height. Colour comes later, per variant."""
    check_regions()
    c = atlas.Canvas(ATLAS, ss, PPM)
    for fn in (paint_pad, paint_tank, paint_bund, paint_roof, paint_cabinet, paint_box, paint_guard, paint_leg):
        fn(c)
    atlas.paint_patches(c, PATCHES, {n: PATCH_SPEC[n] for n in PATCHES})
    MK.grain(c)
    weather(c)
    c.pad()
    return c


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "export":
        for q in MK.export(ASSET, os.path.join(HERE, "export"), paint(), VARIANTS, SURFACE, FIXED, painted=PAINTED,
                           dusty=(MK.ID_EDGE, ID_SHEET, ID_TANK, ID_BUND, ID_PUMP)):
            print(q)
    else:
        print(__doc__)
