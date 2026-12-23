# SPDX-License-Identifier: GPL-3.0-or-later

r"""The loading yard pieces of props/shop_yard/: their shared atlas, their
solids, and the tiers, layout checks and facts of every piece. Each piece's
build.py names its piece:

    PIECE = "kuormalavapino"
    P = lastauspiha.piece_prop(HERE, PIECE)

    rullakkorivi_nelja  four loaded roll cages side by side
    kuormalavapino      ten empty pallets in a stack
    pahvipaalain        an upright cardboard baler

Two steps rebuild the family. The atlas (system Python with scipy and
Pillow), one for all, written into each piece's export/ under its name:

    python3 scripts/lastauspiha.py export \
        props/shop_yard/{rullakkorivi_nelja,kuormalavapino,pahvipaalain}

then each piece in Blender, which only reads the PNGs:

    blender --background --python props/shop_yard/<piece>/build.py

Frame (build frame): metres, Z up, the cages' open side and the baler's
doors toward -Y; the origin on the ground at the plan bounds' centre.

A cage is loaded, so there is nothing to see through: its bars are painted
over the load on three sides, and its tube frame, deck and castors are real.
A pallet is a deck on three runners, open at its ends. Imports numpy alone at
the top, so Blender's Python can read the layout.
"""

import math
import os
import sys
import types

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import atlas  # noqa: E402
import lettering  # noqa: E402
import weathering  # noqa: E402
import yard_timber as YT  # noqa: E402
from ostoskarryt import castor_wheel, sliver, wires  # noqa: E402

# ================================================================ geometry
# the cages
CAGE_W, CAGE_D, CAGE_H, CAGE_GAP = 0.70, 0.80, 1.68, 0.05
TUBE = 0.014
LOAD_X, LOAD_Y, LOAD_Z = 0.316, 0.360, 0.20   # half width, half depth, the deck's top
DECK_Z = 0.120                 # the castors' tops stand 5 mm into it
WHEEL_R = 0.0625
CASTOR = (0.285, 0.300)
CARDS = ((-0.316, -0.105, 1.47), (-0.098, 0.110, 1.26), (0.117, 0.316, 1.54))   # x0, x1, top
CRATE_H = 0.24
# what stands in each cage, from -X
LOADS = ("crates", "card", "mixed", "card_turned")
# the pallets
PAL_L, PAL_D, PAL_H = 1.20, 0.80, 0.144
PALLETS = 10
RUNNER = 0.100                 # a block's width, and three of them
DECK_T = 0.044                 # boards and the cross boards under them
# the baler
BX, BY0, BY1 = 0.715, -0.455, 0.550           # body: half width, front, back
B_SKID, B_TOP = 0.10, 1.76
HEAD = (0.60, -0.36, 0.44, 2.16)              # half width, front, back, top
RAM = (0.13, 0.045, 2.45)                     # the cylinder's radius, middle, top
DOOR = (0.60, 0.17, 0.98, 0.065)              # half width, foot, head, thickness
MOUTH = (0.50, 1.07, 1.60, 0.16)              # half width, sill, head, depth
B_HX = 0.775                                  # half the plan, the guide rails' outer face

# =============================================================== materials
(ZINC, RUBBER, CR_A, CR_B, CR_C, CARD, CARD_B, TAPE, DARK, PINE, BLOCK, BODY, DOORS, INK,
 FACE, WARN) = range(1, 17)
SURFACE = {ZINC: (0.44, 0.0), RUBBER: (0.80, 0.0), CR_A: (0.66, 0.0), CR_B: (0.66, 0.0),
           CR_C: (0.66, 0.0), CARD: (0.88, 0.0), CARD_B: (0.88, 0.0), TAPE: (0.45, 0.0),
           DARK: (0.92, 0.0), PINE: (0.86, 0.0), BLOCK: (0.88, 0.0), BODY: (0.52, 0.0),
           DOORS: (0.50, 0.0), INK: (0.55, 0.0), FACE: (0.50, 0.0), WARN: (0.50, 0.0)}
FIXED = {ZINC: (158, 161, 162), RUBBER: (58, 58, 59), CR_A: (92, 98, 104), CR_B: (74, 100, 82),
         CR_C: (118, 74, 64), CARD: (172, 143, 107), CARD_B: (160, 130, 95),
         TAPE: (186, 170, 140), DARK: (38, 37, 36), PINE: (154, 143, 125),
         BLOCK: (136, 121, 100), BODY: (72, 92, 80), DOORS: (150, 154, 152), INK: (44, 47, 48),
         FACE: (208, 207, 199), WARN: (190, 156, 60)}
# piece -> its one variant; the colours are the family's
PIECES = {"rullakkorivi_nelja": "galvanised", "kuormalavapino": "weathered_pine",
          "pahvipaalain": "green_grey"}

PPM = 128.0
Z0 = 0.13                      # where the cages' tall regions start
TALL = 1.42
R = {"crate_front": (0.64, TALL, 138), "crate_side": (0.73, TALL, 138),
     "card_front": (0.64, TALL, 138), "card_side": (0.73, TALL, 138),
     "crate_top": (0.64, 0.73, 96), "card_top": (0.64, 0.73, 96),
     "castor": (0.13, 0.13, 256), "carton": (0.60, 0.49, 128),
     "pal_side": (1.23, 0.288, 128), "pal_end": (0.83, 0.288, 128), "pal_top": (1.23, 0.83, 96),
     "pal_in": (1.23, 0.10, 64),
     "b_front": (1.44, 1.66, 88), "b_side": (1.01, 1.66, 88), "b_head": (1.21, 0.41, 88),
     "b_door": (1.21, 0.82, 88), "b_mouth": (1.01, 0.54, 88), "b_panel": (0.22, 0.34, 160)}
SHEET = YT.Sheet({"tube": (0.06, 0.0, ZINC), "rail": (0.06, 0.0, BODY)},
                 {k: (w * d / PPM, h * d / PPM) for k, (w, h, d) in R.items()},
                 ("zinc", "dark", "deck", "wood", "body", "doors", "ink"),
                 size=512, ppm=PPM, gap=4)


def at(name, u, v):
    """Metres in a region to atlas pixels."""
    x, y, _, _ = SHEET.rects[name]
    d = R[name][2]
    return x + u * d, y + v * d


def rect_field(c, name):
    x, y, w, h = SHEET.rects[name]
    sy, sx, Y, X = c.field(x - 2, x + w + 2, y - 2, y + h + 2)
    d = R[name][2]
    return sy, sx, (X - x) / d, (Y - y) / d


# ================================================================ painting
def put(c, sl, mid, shade, ao, height):
    c.mid[sl], c.shade[sl], c.ao[sl], c.height[sl] = mid, shade, ao, height


def crates(c, name, wide):
    """A stack of plastic crates: a rim, ribs and a hand hole on each."""
    sy, sx, u, v = rect_field(c, name)
    z = v + Z0 - LOAD_Z
    k = np.floor(z / CRATE_H).astype(int)
    q = z - k * CRATE_H
    x = u - wide / 2.0
    across = np.abs(x)
    split = np.zeros(u.shape, bool)
    if name.endswith("side"):                # two crates deep
        split = across < 0.004
        across = np.abs(across - LOAD_Y / 2.0)
        half = LOAD_Y / 2.0
    else:
        half = LOAD_X
    ids = np.array([CR_A, CR_B, CR_A, CR_C, CR_A, CR_B, CR_A, CR_A])
    mid = ids[np.clip(k, 0, 7)]
    gap = (q < 0.006) | split | (across > half - 0.004)
    rim = q > CRATE_H - 0.045
    rib = ~rim & (wires(x, 0.075, 0.010) | (np.abs(q - 0.012) < 0.006))
    hole = (across < 0.055) & (np.abs(q - 0.165) < 0.016)
    shade = np.where(rim, 1.08, np.where(rib, 1.0, 0.80)) * (
        0.94 + 0.12 * atlas.hash_unit(k, 7))
    h = np.where(rim, 0.012, np.where(rib, 0.008, 0.0))
    mid = np.where(gap | hole, DARK, mid)
    put(c, (sy, sx), mid, np.where(gap | hole, 1.0, shade), np.where(gap | hole, 0.4, 1.0),
        np.where(gap | hole, -0.006, h))


def cards(c, name):
    """Flattened cardboard on edge: from the front the sheets' edges, from the
    side the outermost sheet with its folds and flaps."""
    sy, sx, u, v = rect_field(c, name)
    n = atlas.noise(c, 41, 0.5, 30.0)[sy, sx]
    if name == "card_front":
        # sheets of 7 mm, a little out of true, each stopping short of the
        # next one somewhere along its height
        w = 0.007
        x = (u + 0.006 * np.sin(v * 2.1 + 9.0 * u)) / w
        k = np.floor(x).astype(int)
        tone = atlas.hash_unit(k, 3)
        back = np.abs(v - 1.4 * atlas.hash_unit(k, 5)) < 0.22 * atlas.hash_unit(k, 6)
        dark = (x % 1.0 < 0.22) & (atlas.hash_unit(k, 8) > 0.6)
        put(c, (sy, sx), np.where(tone > 0.45, CARD, CARD_B),
            np.where(dark, 0.50, np.where(back, 0.78, 0.92 + 0.08 * tone)),
            np.where(dark | back, 0.7, 1.0), np.where(dark | back, -0.003, 0.0))
        for z in (0.36, 0.92):               # strapped twice
            band = np.abs(v - z) < 0.008
            c.mid[sy, sx][band] = TAPE
            c.shade[sy, sx][band] = 0.95
            c.height[sy, sx][band] = 0.002
        return
    fold = (np.abs(v - 0.42) < 0.004) | (np.abs(v - 1.02) < 0.004) | (np.abs(u - 0.27) < 0.004)
    put(c, (sy, sx), np.where(v > 1.02, CARD_B, CARD), np.where(fold, 0.72, 0.97 + 0.03 * n), 1.0,
        np.where(fold, -0.002, 0.0))
    tape = np.abs(u - 0.50) < 0.024
    tape &= (v > 0.42) & (v < 1.02)
    c.mid[sy, sx][tape] = TAPE


def bars(c, name):
    """The cage's wire over the load: upright rods, three rails, the deck."""
    sy, sx, u, v = rect_field(c, name)
    rod = wires(u - R[name][0] / 2.0, 0.052, 0.0075, 0.5)
    rail = np.zeros(u.shape, bool)
    for z in (0.55, 1.00, 1.45):
        rail |= np.abs(v + Z0 - z) < 0.008
    shadow = wires(u - R[name][0] / 2.0 - 0.006, 0.052, 0.012, 0.5) & ~rod
    c.shade[sy, sx] *= np.where(shadow, 0.74, 0.92)
    hit = rod | rail
    c.mid[sy, sx][hit] = ZINC
    c.shade[sy, sx][hit] = np.where(rail, 1.02, 0.96)[hit]
    c.ao[sy, sx][hit] = 1.0
    c.height[sy, sx][hit] = 0.004


def deck_strip(c, name):
    """The steel deck's edge at the foot of a tall region."""
    sy, sx, u, v = rect_field(c, name)
    hit = v < LOAD_Z - Z0
    put(c, (sy, sx), np.where(hit, ZINC, c.mid[sy, sx]),
        np.where(hit, 0.80, c.shade[sy, sx]), np.where(hit, 0.9, c.ao[sy, sx]),
        np.where(hit, 0.0, c.height[sy, sx]))


def paint_cages(c):
    crates(c, "crate_front", 0.64)
    crates(c, "crate_side", 0.73)
    cards(c, "card_front")
    cards(c, "card_side")
    for name in ("crate_side", "card_side"):
        bars(c, name)
    # a closed carton: its seam, the tape over it, a printed square
    sy, sx, u, v = rect_field(c, "carton")
    seam = (np.abs(v - 0.33) < 0.003) | (np.abs(v - 0.006) < 0.004)
    tape = (np.abs(u - 0.30) < 0.026) & (v < 0.33)
    put(c, (sy, sx), np.where(tape, TAPE, CARD), np.where(seam, 0.62, np.where(tape, 0.95, 1.0)),
        np.where(seam, 0.7, 1.0), np.where(seam, -0.002, 0.0))
    a, b = at("carton", 0.42, 0.10)
    c.paint(a, a + 0.11 * R["carton"][2], b, b + 0.09 * R["carton"][2], mid=FACE, shade=0.92)
    c.paint(a + 2, a + 0.08 * R["carton"][2], b + 3, b + 4.2, mid=INK, shade=1.4)
    for name in ("crate_front", "crate_side", "card_front", "card_side"):
        deck_strip(c, name)
    # two open crates from above, empty
    sy, sx, u, v = rect_field(c, "crate_top")
    q = np.minimum(np.abs(np.abs(v - 0.365) - LOAD_Y / 2), 1.0)
    rim = (q > LOAD_Y / 2 - 0.020) | (np.abs(u - 0.32) > LOAD_X - 0.020)
    floor = wires(u, 0.05, 0.010) | wires(v, 0.05, 0.010)
    put(c, (sy, sx), CR_A, np.where(rim, 1.05, np.where(floor, 0.42, 0.26)),
        np.where(rim, 1.0, 0.5), np.where(rim, 0.006, 0.0))
    sy, sx, u, v = rect_field(c, "card_top")
    k = np.floor(u / 0.0125).astype(int)
    tone = atlas.hash_unit(k, 3)
    dark = (u / 0.0125) % 1.0 < 0.2
    put(c, (sy, sx), np.where(dark, DARK, np.where(tone > 0.55, CARD, CARD_B)),
        np.where(dark, 1.4, 0.75 + 0.35 * tone), np.where(dark, 0.6, 1.0),
        np.where(dark, -0.004, 0.0))
    x, y, w, h = SHEET.rects["castor"]
    d = R["castor"][2]
    c.paint(x - 2, x + w + 2, y - 2, y + h + 2, mid=RUBBER, shade=1.0, ao=1.0, height=0.0)
    for r, mid, s in ((0.036, ZINC, 0.75), (0.026, ZINC, 0.45), (0.010, ZINC, 0.9)):
        c.disc(x + w / 2.0, y + h / 2.0, r * d, mid=mid, shade=s)


def paint_pallets(c):
    """Two pallets' height of each face, so the far tier takes them in pairs."""
    for name, length in (("pal_side", PAL_L), ("pal_end", PAL_D)):
        sy, sx, u, v = rect_field(c, name)
        k = np.floor(v / PAL_H).astype(int)
        z = v - k * PAL_H
        x = u - R[name][0] / 2.0
        side = name == "pal_side"
        block = (np.abs(x) < 0.0725) | (np.abs(np.abs(x) - (length / 2 - 0.05)) < 0.0505)
        top = z > PAL_H - 0.022
        cross = (z > PAL_H - 0.044) & ~top
        foot = z < 0.022
        if side:
            wood = top | foot | (block & ~top & ~foot) | (cross & block)
        else:
            wood = top | cross | block
        seam = (np.abs(z - (PAL_H - 0.022)) < 0.0018) | (np.abs(z - (PAL_H - 0.044)) < 0.0018) | (
            np.abs(z - 0.022) < 0.0018) | (z < 0.003)
        grain = atlas.noise(c, 51 + side, 9.0, 0.5)[sy, sx]
        blk = wood & ~top & ~foot & ~(cross & (not side))
        ends = top & (not side) & (np.abs((x / 0.16) % 1.0) < 0.05)
        shade = (0.90 + 0.20 * atlas.hash_unit(k, 11)) * (1.0 + 0.06 * grain)
        put(c, (sy, sx), np.where(~wood, DARK, np.where(blk, BLOCK, PINE)),
            np.where(~wood, 0.8, shade * np.where(seam | ends, 0.6, 1.0)),
            np.where(wood, np.where(seam, 0.7, 1.0), 0.35), np.where(wood, 0.0, -0.004))
        # daylight from the open ends lies on the boards at an opening's foot
        lit = ~wood & (z < 0.062)
        c.mid[sy, sx][lit] = BLOCK
        c.shade[sy, sx] = np.where(lit, 0.10 + 0.20 * np.clip((0.062 - z) / 0.04, 0, 1),
                                   c.shade[sy, sx])
    # the deck from above: five boards along it, gaps between
    sy, sx, u, v = rect_field(c, "pal_top")
    y = v - 0.415
    board = np.zeros(u.shape, bool)
    k = np.zeros(u.shape, int)
    for i, (m, w) in enumerate(((-0.3275, 0.145), (-0.177, 0.100), (0.0, 0.145), (0.177, 0.100),
                                (0.3275, 0.145))):
        hit = np.abs(y - m) < w / 2 + (0.02 if i in (0, 4) else 0.0) * (np.abs(y) > 0.39)
        board |= hit
        k = np.where(hit, i, k)
    x = u - 0.615
    cross = (np.abs(x) < 0.0725) | (np.abs(np.abs(x) - 0.5275) < 0.0725)
    grain = atlas.noise(c, 53, 14.0, 0.5)[sy, sx]
    nail = (np.hypot((np.abs(x) - 0.5275 + 0.03), 0.0) < 0.004) & (np.abs((v / 0.05) % 1 - 0.5) < 0.1)
    shade = (0.92 + 0.18 * atlas.hash_unit(k, 17)) * (1.0 + 0.07 * grain) * np.where(nail, 0.6, 1.0)
    put(c, (sy, sx), np.where(board, PINE, np.where(cross, BLOCK, DARK)),
        np.where(board, shade, np.where(cross, 0.62, 0.8)), np.where(board, 1.0, 0.5),
        np.where(board, 0.0, -0.008))
    # a runner's side between its blocks, in the dark under the deck
    sy, sx, u, v = rect_field(c, "pal_in")
    x = u - 0.615
    block = (np.abs(x) < 0.0725) | (np.abs(np.abs(x) - 0.55) < 0.0505) | (v < 0.022)
    put(c, (sy, sx), np.where(block, BLOCK, DARK), np.where(block, 0.9, 0.8),
        np.where(block, 0.8, 0.35), 0.0)


def panel(c, name, mid, x0, x1, y0, y1, h=0.010, shade=1.0):
    """A raised plate on a region, in metres from its corner."""
    a, b = at(name, x0, y0)
    e, f = at(name, x1, y1)
    c.paint(a, e, b, f, mid=mid, shade=shade, ao=1.0)
    c.bevel(a, e, b, f, h, 0.8)


def scraps(c, sl, u, v):
    """The feed opening's back: broken-down boxes thrown in any way up, in the
    dark; *u* and *v* metres from its lower left corner."""
    put(c, sl, np.full(u.shape, DARK), np.full(u.shape, 0.9), np.full(u.shape, 0.4),
        np.zeros(u.shape))
    for q in range(26):
        hu = [float(atlas.hash_unit(q, j)) for j in range(6)]
        x0, y0 = 1.01 * hu[0], 0.20 - 0.24 * q / 26.0 + 0.05 * hu[1]
        t, half_w, half_h = (hu[2] - 0.5) * 1.3, 0.09 + 0.12 * hu[3], 0.035 + 0.06 * hu[4]
        a = (u - x0) * math.cos(t) + (v - y0) * math.sin(t)
        b = (v - y0) * math.cos(t) - (u - x0) * math.sin(t)
        hit = (np.abs(a) < half_w) & (np.abs(b) < half_h)
        c.mid[sl][hit] = CARD if hu[5] > 0.4 else CARD_B
        c.shade[sl][hit] = 0.45 + 0.45 * hu[5]
        c.shade[sl][hit & (b > half_h - 0.010)] = 1.05
        c.ao[sl][hit] = 0.7


def paint_baler(c):
    for name in ("b_front", "b_side", "b_head", "b_door", "b_mouth", "b_panel"):
        x, y, w, h = SHEET.rects[name]
        mid = DOORS if name in ("b_door", "b_panel") else BODY
        c.paint(x - 2, x + w + 2, y - 2, y + h + 2, mid=mid, shade=1.0, ao=1.0, height=0.0)
    # the chamber's side: channels round it and two across
    for z in (0.0, 0.52, 1.04, 1.58):
        panel(c, "b_side", BODY, 0.0, 1.01, z, z + 0.08, 0.030, 1.03)
    for u in (0.0, 0.465, 0.93):
        panel(c, "b_side", BODY, u, u + 0.08, 0.0, 1.66, 0.030, 1.03)
    # the front: posts beside the doors, a beam over them
    for u in (0.0, 1.36):
        panel(c, "b_front", BODY, u, u + 0.08, 0.0, 1.66, 0.020, 1.03)
    panel(c, "b_front", BODY, 0.0, 1.44, 1.53, 1.66, 0.020, 1.03)
    sy, sx, u, v = rect_field(c, "b_front")
    in_door = (np.abs(u - 0.72) < 0.64) & (v < 0.92)
    c.shade[sy, sx] *= np.where(in_door, 0.80, 1.0)
    # far tier: the feed opening, painted where the near tiers cut it
    a, b = at("b_front", 0.72 - MOUTH[0], MOUTH[1] - B_SKID)
    e, f = at("b_front", 0.72 + MOUTH[0], MOUTH[2] - B_SKID)
    sy, sx, Y, X = c.field(a, e, b, f)
    d = R["b_front"][2]
    scraps(c, (sy, sx), (X - a) / d, (Y - b) / d)
    # the sign over the opening
    x, y, w, h = SHEET.rects["b_head"]
    d = R["b_head"][2]
    for u in (0.0, 1.13):
        panel(c, "b_head", BODY, u, u + 0.08, 0.0, 0.41, 0.015, 1.03)
    c.paint(x + 0.33 * d, x + 0.88 * d, y + 0.11 * d, y + 0.29 * d, mid=FACE, shade=1.0,
            height=0.002)
    lettering.centred_text(c, "PAHVI", (x + 0.33 * d, y + 0.11 * d, 0.55 * d, 0.18 * d),
                           0.095 * d, 1.7, INK, 0.16, shade=1.0)
    # the lower door: a frame, two ribs, the hinges, the latch wheel, a warning strip
    for z in (0.03, 0.28, 0.52, 0.735):
        panel(c, "b_door", DOORS, 0.03, 1.18, z, z + 0.055, 0.020, 1.04)
    for u in (0.03, 1.125):
        panel(c, "b_door", DOORS, u, u + 0.055, 0.03, 0.79, 0.020, 1.04)
    for z in (0.12, 0.62):
        panel(c, "b_door", INK, 0.0, 0.10, z, z + 0.09, 0.020)
    cx, cy = at("b_door", 1.03, 0.43)
    d = R["b_door"][2]
    c.disc(cx, cy, 0.092 * d, mid=INK, shade=1.0, inner=0.070 * d, height=0.025)
    for q in range(3):
        t = 2 * math.pi * q / 3 + math.pi / 2
        c.stroke((cx, cy), (cx + 0.080 * d * math.cos(t), cy + 0.080 * d * math.sin(t)), 1.6,
                 mid=INK, shade=1.0, height=0.025)
    x, y, w, h = SHEET.rects["b_door"]
    sy, sx, Y, X = c.field(x + 0.12 * d, x + 0.86 * d, y + 0.590 * d, y + 0.635 * d)
    strip = ((X + Y) / (0.07 * d)) % 1.0 < 0.5
    c.mid[sy, sx] = np.where(strip, WARN, INK)
    c.shade[sy, sx] = 0.95
    # the feed opening
    sy, sx, u, v = rect_field(c, "b_mouth")
    scraps(c, (sy, sx), u, v)
    # the control box: a small dark display, buttons and the stop
    x, y, w, h = SHEET.rects["b_panel"]
    d = R["b_panel"][2]
    c.bevel(x, x + w, y, y + h, 0.004, 1.0)
    c.paint(x + 0.05 * d, x + 0.17 * d, y + 0.22 * d, y + 0.29 * d, mid=INK, shade=0.8)
    for q, (mid, s) in enumerate(((BODY, 1.2), (INK, 1.0), (FACE, 0.9))):
        c.disc(x + (0.06 + 0.05 * q) * d, y + 0.165 * d, 0.014 * d, mid=mid, shade=s, height=0.008)
    c.disc(x + 0.11 * d, y + 0.075 * d, 0.036 * d, mid=WARN, shade=1.0, height=0.004)
    c.disc(x + 0.11 * d, y + 0.075 * d, 0.024 * d, mid=CR_C, shade=1.1, height=0.015)


def paint(ss=atlas.SS):
    c = atlas.Canvas(SHEET.size, ss, SHEET.ppm)
    for k, name in enumerate(SHEET.strips):
        YT.strip(c, SHEET, name, 5 + k, tone=0.0, grain=0.03, knots=0.0, arris=0.0)
    paint_cages(c)
    paint_pallets(c)
    paint_baler(c)
    atlas.paint_patches(c, SHEET.patches, {
        "zinc": (ZINC, 1.0, 1.0), "dark": (DARK, 0.9, 0.5), "deck": (ZINC, 0.55, 0.7),
        "wood": (BLOCK, 0.55, 0.6), "body": (BODY, 1.0, 1.0), "doors": (DOORS, 1.0, 1.0),
        "ink": (INK, 1.0, 1.0)})
    weather(c)
    c.pad()
    return c


def weather(c):
    """A working yard: dust everywhere, rust on the zinc, grey wood, the
    baler's paint splashed at its foot and chalked."""
    w = weathering.Weather(c, clean=(DARK,), steel=(ZINC,))
    n = SHEET.size
    w.grime(0.04)
    w.fade((BODY, DOORS), amount=0.10, base=0.02)
    w.add("D", 0, n, 0, n, lambda Y, X, nz: 0.05 + 0.12 * nz("blotch"),
          (ZINC, CR_A, CR_B, CR_C, CARD, CARD_B, RUBBER))
    w.add("R", 0, n, 0, n, lambda Y, X, nz: 0.12 * nz("speck") + 0.05 * nz("big") ** 2, (ZINC,))
    w.add("D", 0, n, 0, n, lambda Y, X, nz: 0.08 + 0.22 * nz("blotch"), (PINE, BLOCK))
    for name in ("b_front", "b_side", "b_door"):
        x, y, rw, h = SHEET.rects[name]
        d = R[name][2]
        w.splash(x, x + rw, y, y + 0.7 * d, (BODY, DOORS), amount=0.22, fall=0.13)
        w.runs(x, x + rw, y, y + h, (BODY, DOORS), 0.16, 0.4 * d)
        w.add("R", x, x + rw, y, y + 0.3 * d, lambda Y, X, nz, y=y, d=d: 0.55 * nz("speck")
              * np.exp(-(Y - y) / (0.07 * d)), (BODY, DOORS))


def check_layout():
    out = SHEET.problems()
    if abs(4 * CAGE_W + 3 * CAGE_GAP - 2.95) > 1e-9:
        out.append("the four cages are not 2.95 m long")
    if LOAD_X + 2 * TUBE > CAGE_W / 2.0 + 1e-9 or max(t for _, _, t in CARDS) > Z0 + TALL:
        out.append("a load leaves its cage or its picture")
    if DOOR[2] > MOUTH[1] or MOUTH[2] > B_TOP - 0.1:
        out.append("the baler's door and feed opening meet")
    return out


def layout_module(piece):
    """What yard_timber's export() and Prop read of an asset's atlas module."""
    return types.SimpleNamespace(
        ASSET=piece, SHEET=SHEET, VARIANTS={PIECES[piece]: {}}, DEFAULT_VARIANT=PIECES[piece],
        FIXED=FIXED, SURFACE=SURFACE, CLEAN=(DARK, ZINC), paint=paint, check_layout=check_layout)


def export(asset_dirs):
    """The family's maps, into each piece's export/ under its name."""
    written = []
    for d in asset_dirs:
        piece = os.path.basename(os.path.normpath(d))
        if piece not in PIECES:
            raise ValueError("%s is not one of %s" % (d, ", ".join(PIECES)))
        written += YT.export(layout_module(piece), os.path.join(d, "export"))
    return written


# ================================================================ geometry
# Inside Blender only: closed solids, joined without a boolean by
# yard_timber.Prop, which checks each tier closed and triangulates it.
def uv(name, f):
    """A UV function on region *name*: *f(x, y, z)* gives metres in it."""
    return lambda co: at(name, *f(co[0], co[1], co[2]))


# ------------------------------------------------------------ the roll cages
def load_box(K, cx, x0, x1, y0, y1, z0, tops, kind, carton=False):
    """A block of the load: *tops* its height at x0 and at x1. The open front
    without bars, the other sides with them; *carton* a closed box, its front taped."""
    front = uv(kind + "_front", lambda x, y, z: (0.32 + x - cx, z - Z0))
    if carton:
        front = uv("carton", lambda x, y, z: (0.30 + (x - cx - (x0 + x1) / 2) * 0.56 / (x1 - x0),
                                              z - z0))
    side = uv(kind + "_side", lambda x, y, z: (0.365 + y, z - Z0))
    back = uv(kind + "_side", lambda x, y, z: (0.365 + x - cx, z - Z0))
    top = uv(kind + "_top", lambda x, y, z: (0.32 + x - cx, 0.365 + y))
    ring = [(cx + x0, z0), (cx + x1, z0), (cx + x1, tops[1]), (cx + x0, tops[0])]
    return K.extrude([(x, y0, z) for x, z in ring], (0.0, y1 - y0, 0.0),
                     [K.patch("deck"), side, top, side], front, back)


def load(K, cx, kind, level):
    X, Y = LOAD_X, LOAD_Y
    z0 = LOAD_Z - 0.002 if level == 0 else DECK_Z
    if kind == "crates":
        top = LOAD_Z + 5 * CRATE_H
        return [load_box(K, cx, -X, X, -Y, Y, z0, (top, top), "crate")]
    if kind == "mixed":
        mid = LOAD_Z + 3 * CRATE_H
        out = [load_box(K, cx, -X, X, -Y, Y, z0, (mid, mid), "crate")]
        out.append(load_box(K, cx, -0.29, 0.25, -0.30, 0.345, mid - 0.004, (1.33, 1.33),
                            "card", True))
        if level == 0:
            out.append(load_box(K, cx, -0.20, 0.27, -0.24, 0.30, 1.326, (1.52, 1.52), "card",
                                True))
        return out
    s = -1 if kind == "card_turned" else 1
    if level == 0:
        return [load_box(K, cx, min(s * a, s * b), max(s * a, s * b), -Y + 0.02 * i, Y - 0.012 * i,
                         z0 - 0.001 * i, (t, t), "card") for i, (a, b, t) in enumerate(CARDS)]
    tops = (CARDS[0][2] - 0.03, CARDS[2][2] - 0.06)
    return [load_box(K, cx, -X, X, -Y, Y, z0, tops[::s], "card")]


def cage(K, cx, kind, level, inner):
    """One cage at *cx*; *inner* one with a neighbour on both sides."""
    out = load(K, cx, kind, level)
    x, y = CAGE_W / 2.0 - TUBE, CAGE_D / 2.0 - TUBE
    zt = CAGE_H - TUBE
    y0, h = SHEET.rows["tube"]

    def metal(co):
        return ((co[1] + co[2]) * PPM, y0 + h * 0.5)
    if level == 0:
        for s in (-1, 1):
            out.append(K.tube("tube", [(cx + s * x, -y, 0.142), (cx + s * x, -y, zt),
                                       (cx + s * x, y, zt), (cx + s * x, y, 0.142)],
                              TUBE, n=4, end="zinc", side=(1.0, 0.0, 0.0), phase=0.0))
        for z in (zt - 0.02, 0.62):
            out.append(K.tube("tube", [(cx - x, y, z), (cx + x, y, z)], 0.010, n=3, end="zinc"))
        for s in (-1, 1):
            out.append(K.tube("tube", [(cx + s * x, -y, 1.45), (cx + s * x, y, 1.45)], 0.009, n=3,
                              end="zinc"))
        out.append(K.box(cx - CAGE_W / 2 + 0.010, cx + CAGE_W / 2 - 0.010, -CAGE_D / 2 + 0.010,
                         CAGE_D / 2 - 0.010, DECK_Z, LOAD_Z, metal, "deck", "deck"))
        for sx in (-1, 1):
            for sy in (-1, 1):
                at_ = (cx + sx * CASTOR[0], sy * CASTOR[1], WHEEL_R)
                out.append(castor_wheel(K, at_, WHEEL_R, 0.026, 6, uv(
                    "castor", lambda a, b, z, m=at_[1]: (0.065 + b - m, 0.065 + z - WHEEL_R))))
        return out
    # the frame as slivers whose outer edges keep the tubes' outline
    X, Y = CAGE_W / 2.0, CAGE_D / 2.0
    foot = DECK_Z if level == 1 else 0.0
    for sx in (-1, 1):
        for sy in (-1, 1):
            out.append(sliver(K, (cx + sx * x, sy * (Y - 0.022), foot), (0.0, 0.022, 0.0),
                              (cx + sx * (X - 0.018), sy * y, CAGE_H), (0.018, 0.0, 0.0), metal))
            if level == 1 and not (inner and sy > 0):
                a = (cx + sx * CASTOR[0], sy * CASTOR[1], 0.0)
                out.append(sliver(K, a, (0.0, 0.050, 0.0), YT._add(a, (0.0, 0.0, 0.15)),
                                  (0.030, 0.0, 0.0), K.patch("ink")))
        if level == 1 and (not inner or sx < 0):
            out.append(sliver(K, (cx + sx * x, -y, zt), (0.0, 0.0, TUBE), (cx + sx * x, y, zt),
                              (0.013, 0.0, 0.0), metal))
    return out


def cages(K, level):
    out = []
    for i, kind in enumerate(LOADS):
        out += cage(K, (i - 1.5) * (CAGE_W + CAGE_GAP), kind, level, 0 < i < 3)
    return out


# ------------------------------------------------------------ the pallet stack
def pallet_offsets():
    """Each pallet's shift on the one below it, a few millimetres either way."""
    out = []
    for k in range(PALLETS):
        out.append((round(0.020 * (float(atlas.hash_unit(k, 5)) - 0.5), 4),
                    round(0.020 * (float(atlas.hash_unit(k, 9)) - 0.5), 4)))
    return out


def pallet_faces(z, dx, dy, turn=1):
    """UV functions of a pallet's (or a pair's) side, end and top; *turn* -1
    lays the pallet the other way round, so neighbours' grain differs."""
    return (uv("pal_side", lambda x, y, q: (0.615 + turn * (x - dx), q - z)),
            uv("pal_end", lambda x, y, q: (0.415 + y - dy, q - z)),
            uv("pal_top", lambda x, y, q: (0.615 + x - dx, 0.415 + y - dy)))


def pallets(K, level):
    out = []
    off = pallet_offsets()
    L, D = PAL_L / 2.0, PAL_D / 2.0
    if level == 2:
        for k in range(0, PALLETS, 2):
            z = k * PAL_H
            (ax, ay), (bx, by) = off[k], off[k + 1]
            side, end, top = pallet_faces(z, (ax + bx) / 2, (ay + by) / 2, 1 if k % 4 < 2 else -1)
            out.append(K.box(min(ax, bx) - L, max(ax, bx) + L, min(ay, by) - D, max(ay, by) + D,
                             z, z + 2 * PAL_H - 0.002 * (k < PALLETS - 2), [side, end, side, end],
                             top, "wood"))
        return out
    for k, (dx, dy) in enumerate(off):
        z = k * PAL_H
        side, end, top = pallet_faces(z - PAL_H * (k % 2), dx, dy, 1 if k % 4 < 2 else -1)
        if level == 1:
            out.append(K.box(dx - L, dx + L, dy - D, dy + D, z, z + PAL_H - 0.002 * (k < 9),
                             [side, end, side, end], top, "wood"))
            continue
        zd = z + PAL_H - DECK_T
        out.append(K.box(dx - L, dx + L, dy - D, dy + D, zd,
                         z + PAL_H - 0.001 * (k < PALLETS - 1),
                         [side, end, side, end], top, "wood"))
        inside = uv("pal_in", lambda x, y, q, z=z, dx=dx: (0.615 + x - dx, q - z))
        for m in (-1, 0, 1):
            y = dy + m * (D - RUNNER / 2.0 - 0.002)
            out.append(K.box(dx - L + 0.002, dx + L - 0.002, y - RUNNER / 2, y + RUNNER / 2, z,
                             zd + 0.004, [side if m < 0 else inside, end,
                                          side if m > 0 else inside, end], "wood", "wood"))
    return out


# ------------------------------------------------------------------ the baler
def baler(K, level):
    out = []
    zf = B_SKID
    front = uv("b_front", lambda x, y, z: (0.72 + x, z - zf))
    side = uv("b_side", lambda x, y, z: (y - BY0, z - zf))
    body = K.patch("body")
    hx, hy0, hy1, hz = HEAD
    # the chamber, the feed opening cut into its front
    if level < 2:
        B = K.new()
        mx, m0, m1, deep = MOUTH
        F = [(-BX, BY0, zf), (BX, BY0, zf), (BX, BY0, B_TOP), (-BX, BY0, B_TOP)]
        G = [(x, BY1, z) for x, _, z in F]
        M = [(-mx, BY0, m0), (mx, BY0, m0), (mx, BY0, m1), (-mx, BY0, m1)]
        N = [(x, BY0 + deep, z) for x, _, z in M]
        dark = K.patch("dark")
        for i in range(4):
            j = (i + 1) % 4
            B.face([F[i], F[j], M[j], M[i]], front)
            B.face([M[i], M[j], N[j], N[i]], body if i == 0 else dark)
            B.face([F[i], F[j], G[j], G[i]], (K.patch("dark"), side, body, side)[i])
        B.face(N, uv("b_mouth", lambda x, y, z: (0.505 + x, z - m0)))
        B.face(G, front_back())
        out.append(B)
    else:
        out.append(K.box(-0.62, 0.62, -0.53, BY1 - 0.006, 0.0, zf + 0.004, K.patch("dark"), "dark",
                         "dark"))
        out.append(K.box(-BX, BX, BY0, BY1, zf, B_TOP, [front, side, front_back(), side], body,
                         body))
    head = uv("b_head", lambda x, y, z: (0.605 + x, z - B_TOP))
    flank = uv("b_head", lambda x, y, z: (1.0 + 0.20 * (y - 0.04), z - B_TOP))
    plain = uv("b_side", lambda x, y, z: (0.505 + 0.70 * x, 1.12 + z - B_TOP))
    out.append(K.box(-hx, hx, hy0, hy1, B_TOP - 0.006, hz, [head, flank, plain, flank], body, body))
    r, ry, rz = RAM
    out.append(K.tube("tube", [(0.0, ry, hz - 0.006), (0.0, ry, rz)], r, n=(12, 8, 6)[level],
                      end="zinc"))
    dx, d0, d1, dt = DOOR
    door = uv("b_door", lambda x, y, z: (0.605 + x, z - d0 + 0.003))
    out.append(K.box(-dx, dx, -0.55 + 0.028, BY0 + 0.004, d0, d1,
                     [door, K.patch("doors"), K.patch("doors"), K.patch("doors")], "doors", "doors"))
    # the control box on the right of the front, and the guide rails that set the width
    art = uv("b_panel", lambda x, y, z: (x - 0.545, z - 1.18))
    out.append(K.box(0.545, 0.765, -0.55, BY0 + 0.004, 1.18, 1.52,
                     [art, K.patch("doors"), K.patch("doors"), K.patch("doors")], "doors",
                     "doors"))
    for s in (-1, 1):
        a, b = sorted((s * (BX - 0.004), s * B_HX))
        out.append(K.box(a, b, 0.02, 0.10, 0.30, 1.90, body, body, body))
        if level < 2:
            a, b = sorted((s * 0.50, s * 0.62))
            out.append(K.box(a, b, -0.53, BY1 - 0.006, 0.0, B_SKID + 0.004, K.patch("ink"), "ink",
                             "ink"))
    if level == 0:
        # the shutter's grip, the latch bar, the ram's hoses and its collar
        out.append(K.box(-0.30, 0.30, BY0 - 0.045, BY0 + 0.004, 1.612, 1.648, "ink", "ink", "ink"))
        out.append(K.box(dx - 0.05, dx + 0.05, -0.55, -0.55 + 0.060, 0.52, 0.70, "ink", "ink",
                         "ink"))
        for x in (-0.07, 0.07):
            out.append(K.tube("rail", [(x, ry + r - 0.02, rz - 0.10), (x * 1.6, ry + r + 0.10, rz - 0.13),
                                       (x * 2.0, ry + r + 0.12, hz - 0.03)], 0.016, n=4, end="ink"))
        out.append(K.box(-r - 0.03, r + 0.03, ry - r - 0.03, ry + r + 0.03, hz - 0.004, hz + 0.035,
                         "body", "body", "body"))
    return out


def front_back():
    """The chamber's back: the plain part of the side's picture."""
    return uv("b_side", lambda x, y, z: (0.505 + 0.70 * x, z - B_SKID))


# ===================================================================== asset
SOLIDS = {"rullakkorivi_nelja": cages, "kuormalavapino": pallets, "pahvipaalain": baler}


def footprint(piece):
    """The rectangle round what touches the ground."""
    if piece == "rullakkorivi_nelja":
        x = 1.5 * (CAGE_W + CAGE_GAP) + CASTOR[0] + 0.026
        y = CASTOR[1] + 0.02
        x0, x1, y0, y1 = -x, x, -y, y
    elif piece == "kuormalavapino":
        dx, dy = pallet_offsets()[0]
        x0, x1, y0, y1 = dx - PAL_L / 2, dx + PAL_L / 2, dy - PAL_D / 2, dy + PAL_D / 2
    else:
        x0, x1, y0, y1 = -0.62, 0.62, -0.53, BY1 - 0.006
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def piece_prop(here, piece):
    P = YT.Prop(here, layout_module(piece), lambda level: SOLIDS[piece](P.kit, level),
                footprint(piece))
    return P


if __name__ == "__main__":
    if len(sys.argv) > 2 and sys.argv[1] == "export":
        for path in export(sys.argv[2:]):
            print(path)
    elif sys.argv[1:] == ["check"]:
        print(check_layout() or "layout ok: %d of %d rows" % (SHEET.used, SHEET.size))
    else:
        print(__doc__)
