# SPDX-License-Identifier: GPL-3.0-or-later

"""Albedo, ORM, normal and emission atlas for omakotitalo_barn_gable, and the
layout build.py maps into.

This describes one asset, so it lives beside build.py, which imports the
heights, opening sizes and region rects from here: the pixel layout and the
UVs are one set of numbers. Importing defines constants only (numpy alone);
painting needs scipy and Pillow and runs in system Python:

    python3 facade_atlas.py export      # writes every map into ./export

The atlas is a trim sheet, V up, in pixels:

    y    2 ..  278   WALL    concrete plinth and board-and-batten, z 0 .. 4.31
    y  284 ..  422   GABLE   the same boards over a flashed joint, V at 32 px/m
                             from the joint
    y  428 ..  597   ROOF    standing-seam sheet, V at 32 px/m of slope; its own
                             colour 20 px on, so the ridge stays clean in the mips
    y  622 ..  638   FASCIA  the eave board with its gutter
    y  644 ..  658   VERGE   barge board under the sheet's edge, V across it
    y  664 ..  744   LINING  warm timber of the entrance recess, V at 32 px/m
    y  750 ..  770   DECK    the terrace's boards, V squeezed over their length
    y  776 ..  920   unique  doors and tall windows
    y  926 .. 1012   unique  bedroom window, steel flue, flat patches

The bands span the full width and tile in U. Every opening's region carries
its casing as well as its glazing: a tiling band cannot place a casing.

Painting produces a material-id map, a shade multiplier, an AO map and a
height map once; each variant is those coloured by its own palette, so the
variants differ in colour alone. Relief that answers the sun (battens, seams,
casings, the gutter's roll) is height and reaches the renderer through the
normal map; shade carries tone, wear and occlusion.
"""

import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                "..", "..", "..", "scripts"))
import atlas  # noqa: E402
import glazing  # noqa: E402
import weathering  # noqa: E402

ASSET = "omakotitalo_barn_gable"
ATLAS = 1024
PPM = 64.0

# ------------------------------------------------------- heights, metres
Z_FLOOR = 0.30           # plinth top and ground floor
Z_JOINT = 3.30           # the flashed joint across each gable
Z_UPPER = 3.40           # upper floor
Z_EAVE = 4.20            # the roof's underside meets the eave walls here
BOARDS = 112             # board-and-batten bays round the atlas: 0.143 m each
BATTEN = 0.038           # a batten's width
RECESS_H = 2.50          # the entrance recess, over the ground floor

# -------------------------------------------------------------- openings
# kind -> (width, height, casing side, casing bottom, casing top), metres.
# Every head on the ground storey is 2.40 or 2.46 m up; the tall windows stand
# on the plinth with their casing.
_C = (0.08, 0.06, 0.08)
OPENINGS = {
    "win_a": (1.00, 2.10) + _C, "win_b": (1.00, 2.10) + _C,         # the street row
    "gable_e": (1.80, 2.10) + _C, "gable_w": (1.80, 2.10) + _C,
    "win_terrace": (1.80, 2.04) + _C,
    "door_front": (0.95, 2.10, 0.08, 0.0, 0.08),
    "side_light": (0.65, 2.04) + _C,                                # beside the front door
    "door_glazed": (1.00, 2.10, 0.08, 0.0, 0.08),
    "up_e": (1.60, 1.60) + _C, "up_w": (1.60, 1.60) + _C,
    "win_bed": (1.20, 1.20) + _C,
}
REVEAL_DEPTH = {"door_front": 0.10, "side_light": 0.08}
REVEAL_DEFAULT = 0.12
FRAME = 0.06

# ----------------------------------------------------------------- bands
WALL_Y0, WALL_H = 2.0, 276.0
GAB_Y0, GAB_H, GAB_PPM = 284.0, 138.0, 32.0
TAN = 0.84                              # 40 degrees
SLOPE_F = math.sqrt(1.0 + TAN * TAN)    # slope length per metre of plan
SLOPE_LEN = 4.05 * SLOPE_F              # build.py asserts it: half depth + eave
ROOF_Y0, ROOF_H = 428.0, 169.0
ROOF_PPM = ROOF_H / SLOPE_LEN
ROOF_BLEED = 20.0
SEAM_PX = 32.0                          # a seam every 0.5 m
FASC_Y0, FASC_H = 622.0, 16.0           # = the roof slab's 0.25 m
GUTTER_PX = 8.0
PIPE_STRIP = (FASC_Y0 + FASC_H - 1 - GUTTER_PX / 2.0 - 2.5,
              FASC_Y0 + FASC_H - 1 - GUTTER_PX / 2.0 + 2.5)
VERGE_Y0, VERGE_H = 644.0, 14.0
LIN_Y0, LIN_H, LIN_PPM = 664.0, 80.0, 32.0
LIN_BOARDS = 144                        # the lining's boards: 0.111 m each
DECK_Y0, DECK_H, DECK_L = 750.0, 20.0, 2.40
DECK_BOARDS = 112                       # 0.143 m each
UNI_A, UNI_B = 776.0, 926.0


def item_size_px(kind):
    w, h, cs, cb, ct = OPENINGS[kind]
    return (w + 2.0 * cs) * PPM, (h + cb + ct) * PPM


ITEM_ORIGIN = {}
_x = 4.0
for _k in ("win_a", "win_b", "gable_e", "gable_w", "win_terrace", "door_front", "side_light",
           "door_glazed", "up_e", "up_w"):
    ITEM_ORIGIN[_k] = (_x, UNI_A)
    _x += math.ceil(item_size_px(_k)[0]) + 5.0
ITEM_ORIGIN["win_bed"] = (4.0, UNI_B)
FLUE = (100.0, UNI_B, 16.0, 86.0)       # anchored at its top, U once round half of it
PATCHES = {n: (130.0 + 16.0 * i, UNI_B, 8.0, 8.0) for i, n in enumerate(
    ("reveal", "blank", "tread", "barge", "soot", "soffit", "metal", "sill", "skirt", "rim",
     "lining"))}

# ---------------------------------------------------------- material ids
(ID_BLANK, ID_PLINTH, ID_BOARD, ID_ROOF, ID_TRIM, ID_SASH, ID_GLASS, ID_DOOR, ID_METAL,
 ID_LINING, ID_HANDLE, ID_DECK, ID_FLUE) = range(13)
SURFACE = {
    ID_BLANK: (0.95, 0.0), ID_PLINTH: (0.88, 0.0), ID_BOARD: (0.68, 0.0),
    ID_ROOF: (0.42, 0.0), ID_TRIM: (0.62, 0.0), ID_SASH: (0.40, 0.0),
    ID_GLASS: (glazing.ROUGHNESS, 0.0), ID_DOOR: (0.44, 0.0), ID_METAL: (0.40, 0.0),
    ID_LINING: (0.58, 0.0), ID_HANDLE: (0.30, 0.85), ID_DECK: (0.80, 0.0),
    ID_FLUE: (0.42, 0.0),
}

# -------------------------------------------------------------- palettes
# Trim is the wall's own colour throughout; frames, gutters and sheet are dark.
VARIANTS = {
    # black-stained boards, black sheet, natural spruce in the recess
    "black": {"board": (77, 77, 76), "trim": (77, 77, 76), "roof": (80, 82, 84),
              "sash": (82, 82, 82), "metal": (76, 77, 78), "door": (84, 85, 86),
              "lining": (172, 134, 98)},
    # dark grey boards, blacker sheet
    "dark_grey": {"board": (101, 103, 102), "trim": (98, 100, 99), "roof": (78, 81, 84),
                  "sash": (80, 81, 82), "metal": (76, 78, 80), "door": (78, 80, 82),
                  "lining": (170, 132, 96)},
    # traditional red-ochre boards under a black sheet
    "barn_red": {"board": (115, 53, 42), "trim": (110, 52, 41), "roof": (80, 81, 83),
                 "sash": (78, 77, 76), "metal": (76, 76, 77), "door": (80, 79, 78),
                 "lining": (182, 146, 108)},
    # brown-oiled boards, black sheet
    "natural_brown": {"board": (112, 90, 70), "trim": (106, 85, 67), "roof": (80, 80, 80),
                      "sash": (78, 76, 74), "metal": (76, 75, 74), "door": (80, 78, 76),
                      "lining": (188, 150, 110)},
}
DEFAULT_VARIANT = "black"
FIXED = {ID_GLASS: glazing.BASE, ID_PLINTH: (142, 141, 137), ID_BLANK: (52, 52, 52),
         ID_HANDLE: (158, 156, 150), ID_DECK: (152, 139, 122), ID_FLUE: (92, 94, 96)}

BAND_IDS = {
    "WALL": ((0, 280), {ID_PLINTH, ID_BOARD, ID_METAL}),
    "GABLE": ((282, 424), {ID_BOARD, ID_METAL}),
    "ROOF": ((426, 618), {ID_ROOF}),
    "FASCIA": ((620, 640), {ID_METAL, ID_TRIM}),
    "VERGE": ((642, 660), {ID_ROOF, ID_TRIM}),
    "LINING": ((662, 746), {ID_LINING}),
    "DECK": ((748, 772), {ID_DECK}),
}

# ---------------------------------------------------------------- relief
BATTEN_H, CASING_H, SILL_H, SASH_H = 0.018, 0.022, 0.030, 0.014
GUTTER_R = 0.060
SEAM_H = 0.030


def m(v):
    return v * PPM


# ================================================================= bands
def boarding(c, y0, y1, seed):
    """Upright boards with battens over their joints, a bay every 0.143 m;
    nothing changes along a board but its tone, bay by bay."""
    c.paint(0, ATLAS, y0, y1, ID_BOARD, 1.0, 1.0)
    sy, sx, _, X = c.field(0, ATLAS, y0, y1)
    p = ATLAS / float(BOARDS)
    b = np.floor(X / p).astype(np.int64)
    d = X - b * p
    w = m(BATTEN)
    tone = np.where(d < w, 0.98 + 0.10 * atlas.hash_unit(b, seed + 1),
                    0.91 + 0.16 * atlas.hash_unit(b, seed))
    beside = np.where((d >= w) & (d < w + 1.0), 0.70, np.where(d > p - 0.8, 0.84, 1.0))
    c.shade[sy, sx] = tone * beside
    c.ao[sy, sx] = np.where(d < w, 1.0, 0.74 + 0.26 * np.clip(
        np.minimum(d - w, p - d) / 1.8, 0.0, 1.0))
    c.height[sy, sx] = BATTEN_H * np.clip(np.minimum(d, w - d) / 0.5, 0.0, 1.0)


def paint_wall(c):
    y0 = WALL_Y0
    yp = y0 + m(Z_FLOOR)
    boarding(c, yp, y0 + WALL_H + 2, 31)
    c.paint(0, ATLAS, y0 - 2, yp, ID_PLINTH, 1.0, 1.0, height=0.0)
    sy, sx, Y, _ = c.field(0, ATLAS, 0, yp)
    z = np.clip((Y - y0) / PPM / 0.18, 0.0, 1.0)
    c.shade[sy, sx] *= 0.86 + 0.14 * z ** 0.7
    c.ao[sy, sx] = np.minimum(c.ao[sy, sx], 0.84 + 0.16 * z)
    c.mul(0, ATLAS, yp - 2.0, yp, 0.72, ao=0.72)            # in the boarding's shadow
    c.paint(0, ATLAS, yp, yp + 1.0, ID_BOARD, 0.84, 0.9, height=0.020)


def paint_gable(c):
    """The gable over its joint: a folded drip flashing, then the boards."""
    y0, h = GAB_Y0, GAB_H
    boarding(c, y0 - 2, y0 + h + 2, 67)
    c.paint(0, ATLAS, y0 - 2, y0 + 1.6, ID_METAL, 1.0, 0.95, height=0.030)
    c.paint(0, ATLAS, y0 - 2, y0 + 0.5, None, 0.70, 0.75)
    c.mul(0, ATLAS, y0 + 1.6, y0 + 2.6, 0.80, ao=0.80)


def paint_roof(c):
    """Standing-seam sheet: a seam every 0.5 m down the slope, faint cross
    welts, the ridge flashing over the top. V runs at ROOF_PPM, so heights
    that vary with V are scaled to keep their slopes physical."""
    y0, h = ROOF_Y0, ROOF_H
    k = ROOF_PPM / PPM
    c.paint(0, ATLAS, y0 - 2, y0 + h + 2, ID_ROOF, 1.0, 1.0, height=0.0)
    sy, sx, Y, X = c.field(0, ATLAS, y0 - 2, y0 + h + 2)
    b = np.floor(X / SEAM_PX).astype(np.int64)
    u = X - b * SEAM_PX
    tone = 0.96 + 0.08 * atlas.hash_unit(b, 23)
    seam = u < 2.4
    c.shade[sy, sx] = tone * np.where(seam, 1.10, np.where((u < 4.4) | (u > SEAM_PX - 1.5),
                                                           0.76, 1.0))
    c.ao[sy, sx] = np.where(seam, 1.0, np.where(u < 4.4, 0.80, 1.0))
    c.height[sy, sx] = np.where(seam, SEAM_H * np.clip(np.minimum(u, 2.4 - u) / 0.6, 0, 1),
                                0.002 * np.sin(np.pi * np.clip(u / SEAM_PX, 0, 1)))
    c.paint(0, ATLAS, y0 - 2, y0 + 1.2, None, 0.84, 0.9)
    r0 = y0 + h - 0.16 * ROOF_PPM
    c.paint(0, ATLAS, r0, y0 + h + ROOF_BLEED, ID_ROOF, 1.03, 1.0, height=0.03 * k)
    c.mul(0, ATLAS, r0 - 1.0, r0, 0.70, ao=0.72)


def paint_fascia(c):
    y0, h = FASC_Y0, FASC_H
    top = y0 + h
    c.paint(0, ATLAS, y0 - 2, top + 2, ID_TRIM, 1.0, 1.0, height=0.0)
    c.paint(0, ATLAS, y0 - 2, y0 + 1, ID_TRIM, 0.84, 0.85)
    g0 = top - 1 - GUTTER_PX
    c.paint(0, ATLAS, g0, top - 1, ID_METAL, 1.0)
    sy, sx, Y, _ = c.field(0, ATLAS, g0, top - 1)
    u = 2.0 * (Y - g0) / GUTTER_PX - 1.0
    c.height[sy, sx] = GUTTER_R * np.sqrt(np.clip(1.0 - u * u, 0.0, 1.0))
    c.paint(0, ATLAS, g0, g0 + 1, ID_METAL, 0.80)
    c.paint(0, ATLAS, top - 1, top + 2, ID_METAL, 0.80, height=0.0)
    c.ao[c.sl(0, ATLAS, g0 - 3, top + 2)] = 0.9
    for k, f in enumerate((0.92, 0.86, 0.78)):
        c.mul(0, ATLAS, g0 - 3 + k, g0 - 2 + k, f)
    sy, sx, _, X = c.field(0, ATLAS, g0 + 2, top - 1)
    hang = (X % 64.0) < 2.0
    c.shade[sy, sx] = np.where(hang, c.shade[sy, sx] * 0.84, c.shade[sy, sx])
    c.height[sy, sx] = np.where(hang, c.height[sy, sx] + 0.004, c.height[sy, sx])


def paint_verge(c):
    """A gable's edge, V square to the slope: one plain board in the wall's
    colour under the sheet's folded edge."""
    y0, h = VERGE_Y0, VERGE_H
    c.paint(0, ATLAS, y0 - 2, y0 + h + 2, ID_TRIM, 1.0, 1.0, height=0.0)
    c.paint(0, ATLAS, y0 - 2, y0 + 1, None, 0.84, 0.88)
    top = y0 + 9.5
    c.paint(0, ATLAS, top, y0 + h + 2, ID_ROOF, 1.04, 1.0, height=0.030)
    c.mul(0, ATLAS, top - 1, top, 0.66, ao=0.70)


def paint_lining(c):
    """The recess's lining: narrow upright boards with fine shadow gaps, each
    its own tone, V up from the recess's floor and darkening under its soffit."""
    y0, h = LIN_Y0, LIN_H
    c.paint(0, ATLAS, y0 - 2, y0 + h + 2, ID_LINING, 1.0, 1.0, height=0.0)
    sy, sx, Y, X = c.field(0, ATLAS, y0 - 2, y0 + h + 2)
    p = ATLAS / float(LIN_BOARDS)
    b = np.floor(X / p).astype(np.int64)
    d = X - b * p
    gap = d < 0.9
    tone = 0.90 + 0.19 * atlas.hash_unit(b, 47)
    z = (Y - y0) / LIN_PPM
    top = np.clip((RECESS_H - z) / 0.5, 0.0, 1.0)
    foot = np.clip(z / 0.25, 0.0, 1.0)
    c.shade[sy, sx] = tone * np.where(gap, 0.58, 1.0) * (0.90 + 0.10 * top)
    c.ao[sy, sx] = np.where(gap, 0.62, 1.0) * (0.70 + 0.30 * top) * (0.86 + 0.14 * foot)
    c.height[sy, sx] = np.where(gap, -0.008, 0.0)


def paint_deck(c):
    """The terrace: boards running out from the house, U across them."""
    y0, h = DECK_Y0, DECK_H
    c.paint(0, ATLAS, y0 - 2, y0 + h + 2, ID_DECK, 1.0, 1.0, height=0.0)
    sy, sx, _, X = c.field(0, ATLAS, y0 - 2, y0 + h + 2)
    p = ATLAS / float(DECK_BOARDS)
    b = np.floor(X / p).astype(np.int64)
    d = X - b * p
    gap = d < 0.9
    c.shade[sy, sx] = (0.91 + 0.16 * atlas.hash_unit(b, 53)) * np.where(gap, 0.50, 1.0)
    c.ao[sy, sx] = np.where(gap, 0.55, 0.98)
    c.height[sy, sx] = np.where(gap, -0.010, 0.0)


# ============================================================== openings
def glass_pane(c, x0, x1, y0, y1):
    c.paint(x0, x1, y0, y1, ID_GLASS, 1.0, 0.9, height=0.0)
    c.mul(x0, x1, y1 - 1, y1, 0.82, ao=0.8)


def paint_opening(c, kind):
    """A slim casing in the wall's colour, a dark frame, one undivided pane."""
    x0, y0 = ITEM_ORIGIN[kind]
    w, h, cs, cb, ct = OPENINGS[kind]
    rw, rh = item_size_px(kind)
    ox0, ox1 = x0 + m(cs), x0 + m(cs + w)
    oy0, oy1 = y0 + m(cb), y0 + m(cb + h)
    c.paint(x0 - 2, x0 + rw + 2, y0 - 2, y0 + rh + 2, ID_TRIM, 1.0, 1.0, height=0.0)
    c.bevel(x0, x0 + rw, y0, y0 + rh, CASING_H, 1.0)
    for a, b in ((x0, x0 + 1), (x0 + rw - 1, x0 + rw)):     # the joint against the wall
        c.mul(a, b, y0, y0 + rh, 0.80, ao=0.84)
    top = y0 + rh
    c.paint(x0 - 2, x0 + rw + 2, top - 1.5, top + 2, ID_METAL, 1.0, height=0.030)
    c.mul(x0 - 2, x0 + rw + 2, top - 2.5, top - 1.5, 0.80, ao=0.8)
    c.mul(ox0 - 1, ox1 + 1, oy1, oy1 + 1, 0.82, ao=0.80)
    if cb > 0:                                          # sheet-metal sill
        c.paint(x0 - 2, x0 + rw + 2, y0 - 2, oy0 - 0.5, ID_METAL, 1.0, height=SILL_H)
        c.mul(x0 - 2, x0 + rw + 2, y0 - 2, y0 + 1, 0.76, ao=0.8)
    if kind.startswith("door"):
        paint_door(c, ox0, ox1, oy0, oy1, kind)
        return
    f = m(FRAME)
    c.paint(ox0, ox1, oy0, oy1, ID_SASH, 1.0, 1.0)
    c.bevel(ox0, ox1, oy0, oy1, SASH_H, 1.0)
    glass_pane(c, ox0 + f, ox1 - f, oy0 + f, oy1 - f)


def paint_door(c, x0, x1, y0, y1, kind):
    if kind == "door_front":
        # a flush leaf, faint level grooves, a tall narrow light at the lock side
        c.paint(x0, x1, y0, y1, ID_DOOR, 1.0, 1.0, height=0.0)
        for zz in (0.42, 0.84, 1.26, 1.68):
            c.mul(x0 + 1, x1 - 1, y0 + m(zz), y0 + m(zz) + 1, 0.74, ao=0.85)
            c.lift(x0 + 1, x1 - 1, y0 + m(zz), y0 + m(zz) + 1, -0.004)
        gx0, gx1 = x1 - m(0.34), x1 - m(0.17)
        gy0, gy1 = y0 + m(0.24), y1 - m(0.18)
        c.paint(gx0 - 1.5, gx1 + 1.5, gy0 - 1.5, gy1 + 1.5, ID_SASH, 1.0, 0.9, height=0.0)
        glass_pane(c, gx0, gx1, gy0, gy1)
        hx = x1 - m(0.08)
        c.paint(hx - 1.0, hx + 1.0, y0 + m(0.70), y0 + m(1.45), ID_HANDLE, 1.0, height=0.045)
        for a, b in ((x0, x0 + 1), (x1 - 1, x1)):
            c.mul(a, b, y0, y1, 0.74, ao=0.8)
        c.mul(x0, x1, y1 - 1, y1, 0.70, ao=0.75)
    else:
        f = m(0.09)
        c.paint(x0, x1, y0, y1, ID_SASH, 1.0, 1.0, height=0.0)
        c.bevel(x0, x1, y0, y1, SASH_H, 1.0)
        glass_pane(c, x0 + f, x1 - f, y0 + m(0.14), y1 - f)
        hx = x1 - m(0.045)
        c.paint(hx - 0.8, hx + 0.8, y0 + m(0.98), y0 + m(1.14), ID_HANDLE, 0.9, height=0.018)
        c.paint(hx - 5, hx, y0 + m(1.08), y0 + m(1.08) + 1.3, ID_HANDLE, 1.0, height=0.035)
    c.paint(x0, x1, y0, y0 + 1.5, None, 0.78, 0.7)


def paint_flue(c):
    """The steel flue, in the roof kit's dark coat: two socket joints and a
    collar at its mouth."""
    x0, y0, w, h = FLUE
    top = y0 + h
    c.paint(x0 - 2, x0 + w + 2, y0 - 2, top + 2, ID_FLUE, 1.0, 1.0, height=0.0)
    for y in (top - 3.0, top - m(0.62)):
        c.paint(x0 - 2, x0 + w + 2, y, y + 3.0, None, 1.10, 1.0, height=0.012)
        c.mul(x0 - 2, x0 + w + 2, y - 1.0, y, 0.72, ao=0.78)


# ================================================================ sheet
def check_regions():
    rects = {k: ITEM_ORIGIN[k] + item_size_px(k) for k in OPENINGS}
    rects.update(flue=FLUE)
    rects.update(PATCHES)
    bad = atlas.region_problems(rects, ATLAS, bands_top=DECK_Y0 + DECK_H)
    if bad:
        raise ValueError("atlas layout: " + "; ".join(bad))


def weather(c):
    """Where the weather goes, all of it light: the house is a few years old.
    scripts/weathering.py says what it looks like. WALL's V is height from
    the ground on every wall that samples it."""
    w = weathering.Weather(c, clean=(ID_GLASS,), steel=(ID_METAL, ID_ROOF, ID_FLUE))
    w.grime(amount=0.022)
    w.fade((ID_BOARD, ID_TRIM), amount=0.05, base=0.01)
    w.wash((ID_BOARD,), amount=0.014)
    yf = WALL_Y0 + m(Z_FLOOR)
    w.plinth(0, ATLAS, WALL_Y0, yf, (ID_PLINTH,))
    w.splash(0, ATLAS, yf, WALL_Y0 + m(1.2), (ID_BOARD,), amount=0.09, specks=0.06)
    w.add("D", 0, ATLAS, ROOF_Y0 - 2, ROOF_Y0 + ROOF_H + 2, lambda Y, X, nz: 0.07
          * atlas.smoothstep(0.0, 1.5, nz("long")) + 0.08 * np.exp(
              -np.clip(Y - ROOF_Y0, 0.0, None) / (0.3 * ROOF_PPM)), (ID_ROOF,))
    g0 = FASC_Y0 + FASC_H - 9.0
    w.add("D", 0, ATLAS, g0, g0 + 4, lambda Y, X, nz: 0.04 + 0.06 * nz("blotch"), (ID_METAL,))
    w.add("D", 0, ATLAS, DECK_Y0 - 2, DECK_Y0 + DECK_H + 2,
          lambda Y, X, nz: 0.06 + 0.10 * nz("blotch"), (ID_DECK,))
    x0, y0, rw, rh = FLUE
    w.runs(x0 - 2, x0 + rw + 2, y0, y0 + rh - 3, (ID_FLUE,), 0.12, fall=20.0)
    for kind, (wd, h, cs, cb, ct) in OPENINGS.items():
        x0, yb = ITEM_ORIGIN[kind]
        rw, rh = item_size_px(kind)
        ox0, ox1 = x0 + m(cs), x0 + m(cs + wd)
        oy0, oy1 = yb + m(cb), yb + m(cb + h)
        if kind.startswith("door"):
            w.door(ox0, ox1, oy0, oy1, (ID_DOOR, ID_SASH))
        else:
            w.window(x0, yb, rw, rh, oy0, oy1, m(FRAME), (ID_TRIM, ID_METAL), (ID_SASH,))
    return w


def paint(ss=atlas.SS):
    """Paint once: ids, shade, AO and height. Colour comes later, per variant."""
    check_regions()
    c = atlas.Canvas(ATLAS, ss, PPM)
    for fn in (paint_wall, paint_gable, paint_roof, paint_fascia, paint_verge, paint_lining,
               paint_deck):
        fn(c)
    for kind in OPENINGS:
        paint_opening(c, kind)
    paint_flue(c)
    atlas.paint_patches(c, PATCHES, {
        "reveal": (ID_TRIM, 0.90, 0.72), "blank": (ID_BLANK, 1.0, 0.5),
        "tread": (ID_PLINTH, 1.03, 1.0), "barge": (ID_TRIM, 1.0, 1.0),
        "soot": (ID_BLANK, 0.45, 0.35), "soffit": (ID_TRIM, 0.90, 0.75),
        "metal": (ID_METAL, 1.0, 1.0), "sill": (ID_METAL, 0.95, 0.9),
        "skirt": (ID_DECK, 0.80, 0.80), "rim": (ID_FLUE, 1.05, 1.0),
        "lining": (ID_LINING, 0.92, 0.70)})
    c.check_bands(BAND_IDS)

    wear = 0.018 * atlas.noise(c, 3, 40.0) + 0.012 * atlas.noise(c, 4, 8.0)
    c.shade *= 1.0 + wear
    grain = atlas.noise(c, 10, 0.35, 40.0) + 0.7 * atlas.noise(c, 12, 1.0, 14.0)
    for mid, k in ((ID_BOARD, 0.045), (ID_LINING, 0.035), (ID_DECK, 0.040)):
        wood = c.mid == mid
        c.shade[wood] *= 1.0 + k * grain[wood]
    mineral = c.mid == ID_PLINTH
    pores = atlas.noise(c, 9, 0.8)
    c.shade[mineral] *= 1.0 + 0.030 * pores[mineral]
    c.height[mineral] += 0.0004 * pores[mineral]
    weather(c)
    c.pad()
    return c


def lut(variant):
    pal = VARIANTS[variant]
    t = np.zeros((256, 3), np.float32)
    for i, col in FIXED.items():
        t[i] = col
    for i, key in ((ID_BOARD, "board"), (ID_ROOF, "roof"), (ID_TRIM, "trim"),
                   (ID_SASH, "sash"), (ID_DOOR, "door"), (ID_METAL, "metal"),
                   (ID_LINING, "lining")):
        t[i] = pal[key]
    return t


def export(out_dir, ss=atlas.SS, variants=None):
    c = paint(ss)
    cav = atlas.cavity(c, radius_px=1.5, depth_m=0.012)
    c.weather.dust(cav, (ID_BOARD,), amount=0.06)
    rough = 0.04 * atlas.noise(c, 13, 20.0)
    rough[c.mid == ID_ROOF] *= 0.25     # more shows as stains in the sheet's sheen
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, ASSET)
    glass_any = atlas.coverage(c, ID_GLASS) > 0
    written = [atlas.save(atlas.orm(c, SURFACE, rough, 0.5 * cav), path + "_orm.png"),
               atlas.save(atlas.normal_map(c, flat_ids=(ID_GLASS,)), path + "_normal.png"),
               atlas.save(glazing.night_rooms(glass_any, atlas.emission(c, ID_GLASS)),
                          path + "_emission.png")]
    glass = atlas.coverage(c, ID_GLASS) >= 0.5
    for v in variants or VARIANTS:
        rgb = glazing.rooms(glass, atlas.albedo(c, lut(v), grime=0.20 * cav))
        written.append(atlas.save(rgb, "%s_albedo_%s.png" % (path, v)))
    return written


if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    if len(sys.argv) > 1 and sys.argv[1] == "export":
        for p in export(os.path.join(here, "export")):
            print(p)
    else:
        print(__doc__)
