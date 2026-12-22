# SPDX-License-Identifier: GPL-3.0-or-later

"""Texture set of kaasukello_soihtu, and the numbers its mesh shares.

    python3 facade_atlas.py export

writes export/: the albedo, ORM, normal map and emission mask. build.py
imports this module, so the dome's sizes and the layout are stated here once.

Build frame: x along the front from its left end, y from the front plane back,
both 0..8.96; z up. V runs up in every region.

The sheet: three bands the width of the atlas that go twice round the dome (its
fabric from the clamping ring to near the crown, V along the meridian; the
clamping ring; the concrete ring); over them the crown from above, the flare's
shroud unrolled, its slab, the fronts of the blower and the control cabinet, and
flat cells. The set's painters are scripts/mill_kit.py's.
"""

import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "scripts"))
import atlas  # noqa: E402
import mill_kit as MK  # noqa: E402
import weathering  # noqa: E402
from mill_kit import ATLAS, LIT_FACTOR, PAD, PPM, bled, size  # noqa: E402,F401

ASSET = "kaasukello_soihtu"
DEFAULT_VARIANT = "pale_concrete"
VARIANTS = {"pale_concrete": MK.WATER["greyed_pine"]}   # the set's concrete and galvanised steel: one colour

# =================================================================== the dome
R_DOME, Z_MID = 4.0, 2.0                        # the sphere, and its middle's height
Z_RING, Z_CLAMP = 0.40, 0.50                    # tops of the concrete ring and of the clamping ring on it
R_RING, R_CLAMP = 3.95, 3.86
EL_FOOT = math.degrees(math.asin((Z_CLAMP - Z_MID) / R_DOME))
R_FOOT = R_DOME * math.cos(math.radians(EL_FOOT))
EL_CAP = 74.0                                   # above this the crown's picture
GORES, TURNS = 20, 2                            # strips of fabric; the bands' repeats round it

# ================================================================== the flare
R_FLARE, Z_SLAB, Z_FLARE = 0.30, 0.15, 5.50
SLAB = 1.90
BLOWER, CABINET = (0.90, 0.75), (0.60, 1.20)    # their fronts

# ==================================================================== layout
DOME_Y0 = 20.0
BLEED = 48                                      # the band runs on this far past the crown's edge: squeezed
                                                # to a quarter there, it is read from coarse mips early
DOME_H = math.radians(EL_CAP - EL_FOOT) * R_DOME
CLAMP_Y0 = float(math.ceil(DOME_Y0 + DOME_H * PPM + BLEED + 11.0))
CLAMP_H = (Z_CLAMP - Z_RING) + (R_CLAMP - R_FOOT)       # its edge, then its top
RING_Y0 = float(math.ceil(CLAMP_Y0 + CLAMP_H * PPM + 11.0))
_Y = float(math.ceil(RING_Y0 + Z_RING * PPM + 11.0))
R, _t = MK.shelves([{"flare": size(2 * math.pi * R_FLARE, Z_FLARE - Z_SLAB)}], _Y)
_x = R["flare"][0] + math.ceil(R["flare"][2]) + 8.0
CROWN = 2.36
_r, _y = MK.shelves([{"crown": size(CROWN, CROWN, 72.0), "slab": size(SLAB, SLAB), "blower": size(*BLOWER, 96.0),
                      "cabinet": size(*CABINET, 96.0)}], _Y, x=_x)
R.update(_r)
PATCHES = MK.patch_row(("conc", "conct", "rail", "steel", "steeld", "cab", "dark", "rubber", "lamp", "yellow", "stain",
                        "edge", "grate", "raild"), _y + 4, x=int(_x) + 4)
ID_FABRIC, ID_STAIN, ID_STRAW, ID_BLUE, ID_YELLOW = 1, 2, 3, 4, 5
SURFACE = {ID_FABRIC: (0.52, 0.0), ID_STAIN: (0.40, 0.35), ID_STRAW: (0.42, 0.35), ID_BLUE: (0.45, 0.30),
           ID_YELLOW: (0.50, 0.0)}
FIXED = {ID_FABRIC: (214, 214, 207), ID_STAIN: (158, 160, 158), ID_STRAW: (146, 128, 100), ID_BLUE: (92, 96, 108),
         ID_YELLOW: (198, 160, 48)}
PATCH_SPEC = {**MK.PATCH_SPEC, "rubber": (MK.ID_RUBBER, 1.0, 1.0), "yellow": (ID_YELLOW, 1.0, 1.0),
              "stain": (ID_STAIN, 1.0, 1.0), "grate": (MK.ID_RAIL, 0.55, 0.85),
              "raild": (MK.ID_RAIL, 0.66, 0.8)}


def dome_v(el):
    """The fabric band's row at *el* degrees over the sphere's middle."""
    return DOME_Y0 + math.radians(el - EL_FOOT) * R_DOME * PPM


# ================================================================== painters
SEAM = 0.045                                    # half a welded seam's width, metres
TONE = [1.0 + 0.030 * (float(atlas.hash_unit(51, i)) - 0.5) for i in range(GORES // TURNS)]


def fabric(c, sy, sx, turn, r):
    """Coated fabric in strips from the crown down, over the samples (sy, sx):
    *turn*, the share of the way round, *r*, metres from the upright axis. Each
    strip fills out a little between its welded seams."""
    g = (turn * GORES) % (GORES // TURNS)
    i, f = g.astype(int) % len(TONE), g % 1.0
    wide = 2 * math.pi * np.maximum(r, 0.05) / GORES
    d = np.minimum(f, 1.0 - f) * wide           # metres from the nearest seam
    on = 1.0 - atlas.smoothstep(SEAM - 0.008, SEAM + 0.008, d)
    by = atlas.smoothstep(SEAM, SEAM + 0.01, d) * (1.0 - atlas.smoothstep(SEAM + 0.01, SEAM + 0.05, d))
    c.mid[sy, sx] = ID_FABRIC
    c.shade[sy, sx] = np.array(TONE)[i] * (1.0 - 0.085 * on - 0.045 * by)
    c.ao[sy, sx] = 1.0 - 0.12 * by
    c.height[sy, sx] = 0.012 * np.sin(np.pi * f) * np.minimum(wide / 1.2, 1.0) + 0.004 * on


def paint_dome(c):
    y0, y1 = DOME_Y0, DOME_Y0 + DOME_H * PPM
    sy, sx, Y, X = c.field(0, ATLAS, y0 - PAD, y1 + BLEED)
    el = np.radians(EL_FOOT) + (Y - y0) / PPM / R_DOME
    fabric(c, sy, sx, X / ATLAS / TURNS, R_DOME * np.cos(el))
    c.mul(0, ATLAS, y0 - PAD, y0 + 0.05 * PPM, 0.72, ao=0.6)        # its hem in the clamp
    x, y, w, h, p = R["crown"]
    sy, sx, Y, X = c.field(*bled(R["crown"]))
    dx, dy = X - x - w / 2, Y - y - h / 2
    r = np.hypot(dx, dy) / p
    fabric(c, sy, sx, (np.arctan2(dy, dx) / (2 * np.pi)) % 1.0, r)
    top = r < 0.50                              # the round piece the strips run into
    c.shade[sy, sx] = np.where(top, np.where(r > 0.50 - 2 * SEAM, 0.92, 0.985), c.shade[sy, sx])
    c.height[sy, sx] = np.where(top, 0.004, c.height[sy, sx])


def paint_clamp(c):
    """The flat steel ring that holds the fabric down: its edge, then its top
    with a row of anchor bolts, in ten lengths to a repeat."""
    y0, k = CLAMP_Y0, CLAMP_Y0 + (Z_CLAMP - Z_RING) * PPM
    y1 = CLAMP_Y0 + CLAMP_H * PPM
    c.paint(0, ATLAS, y0 - PAD, y1 + PAD, MK.ID_RAIL, 1.0, 1.0, height=0.0)
    c.mul(0, ATLAS, y0 - PAD, y0 + 1.2, 0.72, ao=0.75)
    c.mul(0, ATLAS, k - 0.6, k + 0.6, 1.10)
    for i in range(10):
        x = (i + 0.5) * ATLAS / 10
        c.mul(x - 0.8, x + 0.8, y0 - PAD, y1 + PAD, 0.55, ao=0.7)
    m = (k + y1) / 2
    for i in range(40):
        x = (i + 0.5) * ATLAS / 40
        c.disc(x, m + 0.6, 3.6, MK.ID_RAIL, 0.62, 0.7, height=0.0)
        c.disc(x, m, 2.5, MK.ID_HANDLE, 0.80, 1.0, height=0.02)


def paint_flare(c):
    """The shroud unrolled, V from the slab: a band of air slots, plates between
    welded hoops, and the colours that heat leaves toward the mouth."""
    x, y, w, h, p = R["flare"]

    def row(z):
        return y + (z - Z_SLAB) * p
    c.paint(*bled(R["flare"]), ID_STAIN, 1.0, 1.0, height=0.0)
    sy, sx, Y, X = c.field(*bled(R["flare"]))
    z = Z_SLAB + (Y - y) / p + 0.10 * np.sin((X - x) / w * 2 * np.pi + 1.0) + 0.05 * np.sin((X - x) / w * 6 * np.pi)
    m = c.ss                     # an ordered dither: the samples of one pixel mix the colours smoothly
    dice = ((np.arange(sy.start, sy.stop)[:, None] % m) * m + np.arange(sx.start, sx.stop)[None, :] % m + 0.5) / m ** 2
    straw = atlas.smoothstep(3.55, 4.15, z)
    blue = atlas.smoothstep(4.15, 4.75, z)
    c.mid[sy, sx] = np.where(dice < 0.80 * blue, ID_BLUE, np.where(dice < 0.70 * straw, ID_STRAW, ID_STAIN))
    c.shade[sy, sx] = 1.0 - 0.10 * atlas.smoothstep(4.9, 5.5, z)
    for q in (1.06, 2.40, 3.75):                # flanged hoops
        c.paint(x - PAD, x + w + PAD, row(q) - 2.6, row(q) + 2.6, shade=1.06, ao=1.0, height=0.02)
        c.mul(x - PAD, x + w + PAD, row(q) - 4.2, row(q) - 2.6, 0.66, ao=0.75)
        c.mul(x - PAD, x + w + PAD, row(q) - 0.4, row(q) + 0.4, 0.70)
    c.mul(x + w * 0.5 - 0.5, x + w * 0.5 + 0.5, row(1.1), row(Z_FLARE), 0.80)
    for i in range(8):                          # the air slots at its foot
        a = x + (i + 0.18) * w / 8
        b = x + (i + 0.82) * w / 8
        for j in range(5):
            q = row(0.36 + 0.115 * j)
            c.paint(a, b, q, q + 4.0, MK.ID_DARK, 1.0, 0.6, height=-0.01)
            c.mul(a, b, q + 4.0, q + 5.4, 1.12)


def paint_fronts(c):
    x, y, w, h, p = R["blower"]                 # a grey cabinet: air grille, seam, plate
    c.paint(*bled(R["blower"]), MK.ID_CAB, 1.0, 1.0, height=0.0)
    c.mul(x + 0.52 * w, x + 0.52 * w + 1.2, y - PAD, y + h + PAD, 0.55, ao=0.7)
    c.paint(x + 0.08 * w, x + 0.45 * w, y + 0.18 * h, y + 0.82 * h, MK.ID_DARK, 1.2, 0.6, height=-0.01)
    for i in range(9):
        q = y + (0.18 + 0.64 * (i + 0.35) / 9) * h
        c.paint(x + 0.08 * w, x + 0.45 * w, q, q + 3.0, MK.ID_CAB, 0.80, 0.85, height=0.0)
    c.paint(x + 0.88 * w, x + 0.92 * w, y + 0.42 * h, y + 0.58 * h, MK.ID_RUBBER, 1.0, 1.0, height=0.01)
    c.paint(x + 0.62 * w, x + 0.80 * w, y + 0.66 * h, y + 0.78 * h, MK.ID_HANDLE, 0.9, 1.0, height=0.002)
    x, y, w, h, p = R["cabinet"]                # a steel cabinet: door, handle, warning sign, dials
    c.paint(*bled(R["cabinet"]), MK.ID_CAB, 0.94, 1.0, height=0.0)
    c.paint(x + 4, x + w - 4, y + 9, y + h - 5, MK.ID_CAB, 0.62, 0.75, height=0.0)
    c.paint(x + 5, x + w - 5, y + 10, y + h - 6, MK.ID_CAB, 1.0, 1.0, height=0.012)
    c.paint(x + w - 12, x + w - 9, y + 0.44 * h, y + 0.56 * h, MK.ID_RUBBER, 1.0, 1.0, height=0.03)
    for i in range(3):
        c.disc(x + 14 + 11 * i, y + 0.86 * h, 3.0, (MK.ID_DARK, MK.ID_DARK, ID_YELLOW)[i], 1.0, 1.0, height=0.02)
    cx, lo, s = x + 0.44 * w, y + 0.62 * h, 17.0

    def tri(k):
        return lambda X, Y: ((Y > lo + k) & (np.abs(X - cx) < (lo + s - 1.6 * k - Y) * 0.60))
    c.shape(cx - 14, cx + 14, lo - 1, lo + s + 1, tri(0.0), MK.ID_DARK, 1.0, 1.0, 0.014)
    c.shape(cx - 14, cx + 14, lo - 1, lo + s + 1, tri(1.6), ID_YELLOW, 1.0, 1.0, 0.014)
    for i in range(4):
        c.paint(x + 0.25 * w, x + 0.65 * w, y + 18 + 5 * i, y + 20 + 5 * i, MK.ID_DARK, 1.3, 0.6, height=0.0)


def paint_slab(c):
    x, y, w, h, p = R["slab"]
    c.paint(*bled(R["slab"]), MK.ID_CONC, 1.04, 1.0, height=0.0)
    c.disc(x + w / 2, y + h / 2, 0.52 * p, MK.ID_CONC, 0.90, 0.85)
    c.mul(x + w / 2 - 0.5, x + w / 2 + 0.5, y - PAD, y + h + PAD, 0.80)


# ==================================================================== checks
def check_regions():
    rects = {k: v[:4] for k, v in R.items()}
    rects.update({"patch_" + k: r for k, r in PATCHES.items()})
    bad = atlas.region_problems(rects, ATLAS, bands_top=RING_Y0 + Z_RING * PPM)
    if bad:
        raise ValueError("atlas layout: " + "; ".join(bad))


# =================================================================== weather
def weather(c):
    """A few years outdoors: a grey film on the fabric where the rain is slow,
    faint runs down it that end where it turns under, a little green in the
    shade below, a splashed concrete ring."""
    M, y0, y1 = MK, DOME_Y0, DOME_Y0 + DOME_H * PPM
    w = weathering.Weather(c, clean=(M.ID_LAMP,), steel=(M.ID_STEEL, M.ID_RAIL, M.ID_HANDLE, ID_FABRIC, ID_STAIN,
                                                         ID_STRAW, ID_BLUE))
    w.grime(0.035)
    fab, mid = (ID_FABRIC,), dome_v(0.0)

    def film(Y, X, nz):
        el = (Y - mid) / PPM / R_DOME
        return 0.10 * atlas.smoothstep(0.35, 1.25, el) * (0.5 + 0.5 * nz("blotch"))
    w.add("D", 0, ATLAS, y0 - PAD, y1 + BLEED, film, fab)
    w.runs(0, ATLAS, mid - 10, y1 + BLEED, fab, 0.16, 280.0, noise="long")
    w.wash(fab, 0.010)
    w.add("G", 0, ATLAS, y0 - PAD, mid, lambda Y, X, nz: 0.13 * atlas.smoothstep(mid - 6, y0 + 20, Y)
          * (0.35 + 0.65 * nz("blotch")), fab)
    w.splash(0, ATLAS, y0, y0 + 0.7 * PPM, fab, 0.16, 0.25, 0.10, 0.4)
    w.add("D", *bled(R["crown"]), lambda Y, X, nz: 0.10 * (0.5 + 0.5 * nz("blotch")) + 0.03, fab)
    w.splash(0, ATLAS, RING_Y0, RING_Y0 + Z_RING * PPM, (M.ID_CONC,), 0.18, 0.35, 0.18, 0.5)
    w.add("D", 0, ATLAS, CLAMP_Y0 - PAD, CLAMP_Y0 + CLAMP_H * PPM + PAD, lambda Y, X, nz: 0.10 * nz("blotch"),
          (M.ID_RAIL,))
    x, y, rw, rh, p = R["flare"]
    w.runs(x - PAD, x + rw + PAD, y, y + rh, (ID_STAIN, ID_STRAW), 0.10, 120.0)
    w.splash(x - PAD, x + rw + PAD, y, y + 0.8 * p, (ID_STAIN,), 0.14, 0.25, 0.10, 0.4)
    w.add("D", *bled(R["slab"]), lambda Y, X, nz: 0.06 + 0.16 * nz("blotch"), (M.ID_CONC,))
    for n in ("blower", "cabinet"):
        x, y, rw, rh, p = R[n]
        w.splash(x - PAD, x + rw + PAD, y, y + rh, (M.ID_CAB,), 0.20, 0.15, 0.10, 0.25, ppm=p)


# ================================================================== painting
def paint(ss=atlas.SS):
    """Paint once: ids, shade, AO and height. Colour comes later."""
    check_regions()
    c = atlas.Canvas(ATLAS, ss, PPM)
    paint_dome(c)
    paint_clamp(c)
    MK.concrete(c, RING_Y0, Z_RING * PPM, holes=(), joints=())
    paint_flare(c)
    paint_slab(c)
    paint_fronts(c)
    atlas.paint_patches(c, PATCHES, {n: PATCH_SPEC[n] for n in PATCHES})
    MK.grain(c)
    weather(c)
    c.pad()
    return c


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "export":
        for q in MK.export(ASSET, os.path.join(HERE, "export"), paint(), VARIANTS, surface=SURFACE, fixed=FIXED,
                           dusty=(MK.ID_CAB, MK.ID_RAIL, MK.ID_CONC)):
            print(q)
    else:
        print(__doc__)
