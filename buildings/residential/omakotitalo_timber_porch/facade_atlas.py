# SPDX-License-Identifier: GPL-3.0-or-later

"""Albedo, ORM, normal and emission atlas for omakotitalo_timber_porch, and
the layout build.py maps into.

This describes one asset, so it lives beside build.py, which imports the
heights, opening sizes and region rects from here: the pixel layout and the
UVs are one set of numbers. Importing defines constants only (numpy alone);
painting needs scipy and Pillow and runs in system Python:

    python3 facade_atlas.py export      # writes every map into ./export

The atlas is a trim sheet, V up, in pixels:

    y    2 ..  406   WALL    concrete plinth and horizontal boarding, z 0 .. 6.31
    y  412 ..  480   GABLE   vertical boards over a white belt board, V at
                             32 px/m from the eave line
    y  486 ..  502   FASCIA  the eave board with its gutter
    y  508 ..  666   ROOF    standing-seam sheet, V at 32 px/m of slope; its own
                             colour 20 px on, so the ridge stays clean in the mips
    y  692 ..  716   SOFFIT  boarded eave underside, V stretched over the overhang
    y  722 ..  736   VERGE   barge board under the sheet's edge, V across it
    y  742 ..  751   TRIM    one corner board and the plinth under it, laid along U
    y  757 ..  901   unique  doors, tall windows, diagonal panel, chimney, railing
    y  907 .. 1010   unique  square windows, small window, half-round light;
                             the porch's and the bay's walls whole, for LOD3
    y 1012 .. 1020   unique  flat patches

WALL, GABLE, ROOF, FASCIA, SOFFIT, VERGE and TRIM span the full width and
tile in U. Every opening's region carries its casing as well as its glazing: a
tiling band cannot place a casing.

Painting produces a material-id map, a shade multiplier, an AO map and a
height map once; each variant is those coloured by its own palette, so the
variants differ in colour alone. Relief that answers the sun (board joints,
seams, casings, the gutter's roll) is height and reaches the renderer through
the normal map; shade carries tone, wear and occlusion.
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

ASSET = "omakotitalo_timber_porch"
ATLAS = 1024
PPM = 64.0

# ------------------------------------------------------- heights, metres
BOARD = 0.125            # one board of the horizontal boarding
Z_FLOOR = 0.45           # plinth top and ground floor
Z_UPPER = 3.55           # upper floor
Z_EAVE = 6.20            # the roof's underside meets the eave walls here
BELT = 0.1875            # the belt board at the foot of a gable
CORNER_W = 0.14          # corner boards

# -------------------------------------------------------------- openings
# kind -> (width, height, casing side, casing bottom, casing top), metres.
OPENINGS = {
    "door_front": (0.95, 2.10, 0.10, 0.0, 0.10),
    "door_glazed": (0.90, 2.10, 0.10, 0.0, 0.10),
    "porch_light": (0.42, 1.75, 0.07, 0.08, 0.10),   # beside the front door
    "porch_side": (1.00, 1.75, 0.07, 0.08, 0.10),
    "bay_light": (0.40, 1.50, 0.07, 0.10, 0.10),
    "win_living": (1.80, 1.50, 0.10, 0.10, 0.10),
    "win": (1.20, 1.20, 0.10, 0.10, 0.10),
    "win_b": (1.20, 1.20, 0.10, 0.10, 0.10),         # the same, another room
    "win_small": (0.60, 0.90, 0.10, 0.10, 0.10),
}
HALF_R, HALF_CASE = 0.50, 0.10          # the half-round gable light
REVEAL_DEPTH = {"door_front": 0.14, "porch_light": 0.07, "porch_side": 0.07}
REVEAL_DEFAULT = 0.10
# glazing: columns, and the heights of the horizontal bars over the sill
BARS = {
    "porch_light": (1, (0.58, 1.17)), "porch_side": (2, (0.58, 1.17)),
    "bay_light": (1, (1.02,)), "win_living": (2, (1.02,)),
    "win": (2, (0.60,)), "win_b": (2, (0.60,)), "win_small": (1, ()),
}
FRAME, BAR = 0.06, 0.045
# the diagonal-boarded panel between the two street windows, trim included
PANEL_W, PANEL_H, PANEL_TRIM = 2.00, 1.70, 0.10

# ----------------------------------------------------------------- bands
WALL_Y0, WALL_H = 2.0, 404.0
GAB_Y0, GAB_H, GAB_PPM = 412.0, 68.0, 32.0
TAN = 0.51                              # 27 degrees
SLOPE_F = math.sqrt(1.0 + TAN * TAN)    # slope length per metre of plan
ROOF_Y0, ROOF_H, ROOF_PPM = 508.0, 158.0, 32.0
ROOF_BLEED = 20.0
SEAM_PX = 32.0                          # a seam every 0.5 m
FASC_Y0, FASC_H = 486.0, 16.0           # = the roof slab's 0.25 m
GUTTER_PX = 8.0
PIPE_STRIP = (FASC_Y0 + FASC_H - 1 - GUTTER_PX / 2.0 - 2.5,
              FASC_Y0 + FASC_H - 1 - GUTTER_PX / 2.0 + 2.5)
SOF_Y0, SOF_H = 692.0, 24.0
VERGE_Y0, VERGE_H = 722.0, 14.0
TRIM_Y0, TRIM_H, TRIM_U0 = 742.0, CORNER_W * PPM, 64.0
UNI_A, UNI_B, UNI_C = 757.0, 907.0, 1012.0

ITEM_ORIGIN = {
    "door_front": (4.0, UNI_A), "door_glazed": (84.0, UNI_A),
    "porch_light": (162.0, UNI_A), "porch_side": (206.0, UNI_A),
    "bay_light": (288.0, UNI_A), "win_living": (330.0, UNI_A),
    "win": (4.0, UNI_B), "win_b": (102.0, UNI_B), "win_small": (200.0, UNI_B),
}
PANEL = (466.0, UNI_A, PANEL_W * PPM, PANEL_H * PPM)
CHIMNEY = (602.0, UNI_A, 62.0, 128.0)   # anchored at its top
RAIL_W, RAIL_H = 4.60, 1.30
RAIL = (672.0, UNI_A, RAIL_W * PPM, RAIL_H * PPM)
HALF_W, HALF_H = 2.0 * (HALF_R + HALF_CASE), HALF_R + 2.0 * HALF_CASE
HALF_LIGHT = (260.0, UNI_B, HALF_W * PPM, HALF_H * PPM)
PATCHES = {n: (6.0 + 16.0 * i, UNI_C, 8.0, 8.0) for i, n in enumerate(
    ("reveal", "blank", "tread", "cap", "barge", "flue", "deck", "soffit", "metal", "sill",
     "rail_in", "skirt"))}

# The walls of the porch and the bay: width and height as seen, corner boards,
# and openings (kind, centre along the wall, sill z). build.py builds them so,
# and the last tier takes each as one flat face from a copy at half density,
# made of the finished maps (far_walls()). A side wall's corner is at s = 0.
PORCH_W, PORCH_D, PORCH_H = 2.70, 1.40, 3.20
BAY_W, BAY_D, BAY_H = 2.60, 0.80, 3.20
_ls = (CORNER_W + (PORCH_W - 1.15) / 2.0) / 2.0     # midway between corner and door
_pz, _bz = Z_FLOOR + 0.35, Z_FLOOR + 0.60
WALLS = {
    "porch_front": (PORCH_W, PORCH_H, (True, True), (
        ("porch_light", _ls, _pz), ("door_front", PORCH_W / 2.0, Z_FLOOR),
        ("porch_light", PORCH_W - _ls, _pz))),
    "porch_side": (PORCH_D, PORCH_H, (True, False), (
        ("porch_side", (CORNER_W + PORCH_D) / 2.0, _pz),)),
    "bay_front": (BAY_W, BAY_H, (True, True), (("win_living", BAY_W / 2.0, _bz),)),
    "bay_side": (BAY_D, BAY_H, (True, False), (
        ("bay_light", (CORNER_W + BAY_D) / 2.0, _bz),)),
}
FAR_PPM = 32.0
FAR = {n: (x, UNI_B, WALLS[n][0] * FAR_PPM, WALLS[n][1] * FAR_PPM) for n, x in (
    ("porch_front", 346.0), ("porch_side", 442.0), ("bay_front", 496.0), ("bay_side", 590.0))}


def item_size_px(kind):
    w, h, cs, cb, ct = OPENINGS[kind]
    return (w + 2.0 * cs) * PPM, (h + cb + ct) * PPM


# ---------------------------------------------------------- material ids
(ID_BLANK, ID_PLINTH, ID_TIMBER, ID_ROOF, ID_TRIM, ID_SASH, ID_GLASS, ID_DOOR, ID_METAL,
 ID_SOFFIT, ID_RAIL, ID_HANDLE, ID_DECK, ID_GAP) = range(14)
SURFACE = {
    ID_BLANK: (0.95, 0.0), ID_PLINTH: (0.90, 0.0), ID_TIMBER: (0.62, 0.0),
    ID_ROOF: (0.46, 0.0), ID_TRIM: (0.50, 0.0), ID_SASH: (0.44, 0.0),
    ID_GLASS: (glazing.ROUGHNESS, 0.0), ID_DOOR: (0.42, 0.0), ID_METAL: (0.42, 0.0),
    ID_SOFFIT: (0.66, 0.0), ID_RAIL: (0.56, 0.0), ID_HANDLE: (0.32, 0.80),
    ID_DECK: (0.82, 0.0), ID_GAP: (0.90, 0.0),
}

# -------------------------------------------------------------- palettes
VARIANTS = {
    # pastel blue boarding, white joinery, red sheet roof
    "pastel_blue": {"timber": (146, 165, 178), "trim": (219, 217, 209), "sash": (222, 220, 213),
                    "roof": (128, 63, 53), "metal": (118, 58, 49), "door": (58, 79, 101),
                    "rail": (217, 215, 207), "soffit": (208, 206, 198)},
    # pale yellow boarding, white joinery, grey sheet roof
    "pale_yellow": {"timber": (213, 193, 140), "trim": (221, 218, 208), "sash": (223, 221, 212),
                    "roof": (94, 97, 99), "metal": (86, 89, 91), "door": (68, 90, 82),
                    "rail": (219, 216, 206), "soffit": (210, 206, 194)},
    # white boarding, blue-grey corner boards and joinery, blue-grey sheet roof
    "white": {"timber": (213, 212, 205), "trim": (105, 122, 136), "sash": (118, 134, 147),
              "roof": (82, 90, 99), "metal": (78, 87, 96), "door": (82, 101, 118),
              "rail": (110, 127, 141), "soffit": (200, 200, 194)},
    # grey-green boarding, white joinery, red sheet roof
    "grey_green": {"timber": (143, 155, 134), "trim": (217, 215, 205), "sash": (220, 218, 209),
                   "roof": (120, 61, 51), "metal": (111, 57, 48), "door": (98, 58, 49),
                   "rail": (215, 213, 203), "soffit": (206, 203, 192)},
}
DEFAULT_VARIANT = "pastel_blue"
FIXED = {ID_GLASS: glazing.BASE, ID_PLINTH: (148, 146, 140), ID_BLANK: (52, 52, 52),
         ID_HANDLE: (152, 148, 140), ID_DECK: (134, 122, 106), ID_GAP: (118, 117, 113)}

BAND_IDS = {
    "WALL": ((0, 408), {ID_PLINTH, ID_TIMBER, ID_METAL}),
    "GABLE": ((410, 482), {ID_TIMBER, ID_TRIM, ID_METAL}),
    "ROOF": ((506, 688), {ID_ROOF}),
    "FASCIA": ((484, 504), {ID_METAL, ID_TRIM}),
    "SOFFIT": ((690, 718), {ID_SOFFIT}),
    "VERGE": ((720, 738), {ID_ROOF, ID_TRIM}),
    "TRIM": ((740, 753), {ID_TRIM, ID_PLINTH}),
}

# ---------------------------------------------------------------- relief
JOINT_D, BATTEN_H, CASING_H, SILL_H, SASH_H = 0.010, 0.016, 0.022, 0.030, 0.012
GUTTER_R = 0.065
SEAM_H = 0.028


def m(v):
    return v * PPM


# ================================================================= bands
def boards(c, x0, x1, y0, y1, run, across, pitch, seed, ends=0.0):
    """Tongued boards over a rect: *across* and *run* map a sample (Y, X) to
    pixels across the boards and along them. A one-pixel V joint a board,
    each board its own tone, and butt joints every *ends* pixels or so."""
    sy, sx, Y, X = c.field(x0, x1, y0, y1)
    a, r = across(Y, X), run(Y, X)
    b = np.floor(a / pitch).astype(np.int64)
    d = a - b * pitch                               # 0 at a board's lower edge
    tone = 0.955 + 0.07 * atlas.hash_unit(b + 4096, seed)
    lit = np.clip(np.minimum(d, pitch - d) / 1.1, 0.0, 1.0)   # 0 in the joint
    c.mid[sy, sx] = ID_TIMBER
    shade = tone * (0.70 + 0.30 * lit)
    ao = 0.72 + 0.28 * lit
    height = -JOINT_D * (1.0 - lit)
    if ends:
        q = r / ends + atlas.hash_unit(b + 4096, seed + 1)
        k = np.floor(q).astype(np.int64)
        butt = (q - k) * ends < 1.0
        shade = shade * (0.985 + 0.03 * atlas.hash_unit(b + 4096, k % 4, seed + 2))
        shade = np.where(butt, shade * 0.84, shade)
    c.shade[sy, sx], c.ao[sy, sx], c.height[sy, sx] = shade, ao, height


def paint_wall(c):
    y0 = WALL_Y0
    yp = y0 + m(Z_FLOOR)
    boards(c, 0, ATLAS, yp, y0 + WALL_H + 2, lambda Y, X: X, lambda Y, X: Y - yp,
           m(BOARD), 31, ends=256.0)
    c.paint(0, ATLAS, y0 - 2, yp, ID_PLINTH, 1.0, 1.0, height=0.0)
    sy, sx, Y, _ = c.field(0, ATLAS, 0, yp)
    z = np.clip((Y - y0) / PPM / 0.22, 0.0, 1.0)
    c.shade[sy, sx] *= 0.84 + 0.16 * z ** 0.7
    c.ao[sy, sx] = np.minimum(c.ao[sy, sx], 0.84 + 0.16 * z)
    c.mul(0, ATLAS, yp - 2.0, yp, 0.74, ao=0.72)            # under the boarding's drip
    c.paint(0, ATLAS, yp, yp + 1.0, ID_TIMBER, 0.86, 0.9, height=0.012)


def paint_gable(c):
    """Vertical boards on a white belt board; nothing changes along a board,
    so the band runs at half density in V."""
    y0, h = GAB_Y0, GAB_H
    boards(c, 0, ATLAS, y0 - 2, y0 + h + 2, lambda Y, X: Y, lambda Y, X: X, m(BOARD), 11)
    top = y0 + BELT * GAB_PPM
    c.paint(0, ATLAS, y0 - 2, top, ID_TRIM, 1.0, 1.0, height=0.026)
    c.paint(0, ATLAS, y0 - 2, y0 + 0.75, None, 0.78, 0.80)
    c.paint(0, ATLAS, top - 0.75, top, ID_METAL, 1.0, 1.0, height=0.030)
    c.mul(0, ATLAS, top, top + 1, 0.80, ao=0.80)


def paint_roof(c):
    """Standing-seam sheet: a rolled seam every 0.5 m down the slope, faint
    cross welts, the ridge flashing over the top. V runs at ROOF_PPM, so
    heights that vary with V are scaled to keep their slopes physical."""
    y0, h = ROOF_Y0, ROOF_H
    k = ROOF_PPM / PPM
    c.paint(0, ATLAS, y0 - 2, y0 + h + 2, ID_ROOF, 1.0, 1.0, height=0.0)
    sy, sx, Y, X = c.field(0, ATLAS, y0 - 2, y0 + h + 2)
    b = np.floor(X / SEAM_PX).astype(np.int64)
    u = X - b * SEAM_PX
    tone = 0.95 + 0.09 * atlas.hash_unit(b, 23)
    seam = u < 2.4
    c.shade[sy, sx] = tone * np.where(seam, 1.05, np.where((u < 4.4) | (u > SEAM_PX - 1.5),
                                                             0.76, 1.0))
    c.ao[sy, sx] = np.where(seam, 1.0, np.where(u < 4.4, 0.80, 1.0))
    c.height[sy, sx] = np.where(seam, SEAM_H * np.clip(np.minimum(u, 2.4 - u) / 0.6, 0, 1),
                                0.002 * np.sin(np.pi * np.clip(u / SEAM_PX, 0, 1)))
    # a cross welt per sheet, at its own height
    w = y0 + h * (0.25 + 0.5 * atlas.hash_unit(b, 29))
    welt = (np.abs(Y - w) < 0.4) & ~seam
    c.shade[sy, sx] = np.where(welt, c.shade[sy, sx] * 0.84, c.shade[sy, sx])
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
    c.paint(0, ATLAS, top - 1, top + 2, ID_METAL, 0.78, height=0.0)
    c.ao[c.sl(0, ATLAS, g0 - 3, top + 2)] = 0.9
    for k, f in enumerate((0.92, 0.86, 0.78)):
        c.mul(0, ATLAS, g0 - 3 + k, g0 - 2 + k, f)
    sy, sx, _, X = c.field(0, ATLAS, g0 + 2, top - 1)
    hang = (X % 64.0) < 2.0
    c.shade[sy, sx] = np.where(hang, c.shade[sy, sx] * 0.82, c.shade[sy, sx])
    c.height[sy, sx] = np.where(hang, c.height[sy, sx] + 0.004, c.height[sy, sx])


def paint_soffit(c):
    """Boards along the eave, four across the overhang."""
    y0, h = SOF_Y0, SOF_H
    c.paint(0, ATLAS, y0 - 2, y0 + h + 2, ID_SOFFIT, 0.92, 0.80, height=0.0)
    sy, sx, Y, _ = c.field(0, ATLAS, y0 - 2, y0 + h + 2)
    v = np.clip((Y - y0) / h, 0.0, 1.0)
    joint = ((Y - y0) % (h / 4.0)) < 1.0
    c.shade[sy, sx] = np.where(joint, 0.76, 0.95) * (0.84 + 0.16 * v)
    c.ao[sy, sx] = np.where(joint, 0.62, 0.70 + 0.22 * v)
    c.height[sy, sx] = np.where(joint, -0.006, 0.0)


def paint_verge(c):
    """A gable's edge, V square to the slope: a wide board, a narrower one
    lapped over it, and the sheet's folded edge with its shadow line."""
    y0, h = VERGE_Y0, VERGE_H
    c.paint(0, ATLAS, y0 - 2, y0 + h + 2, ID_TRIM, 1.0, 1.0, height=0.0)
    c.paint(0, ATLAS, y0 - 2, y0 + 1, None, 0.84, 0.88)
    mid, top = y0 + 7.0, y0 + 11.5
    c.paint(0, ATLAS, mid, top, None, 1.03, 1.0, height=0.022)
    c.mul(0, ATLAS, mid - 1, mid, 0.76, ao=0.78)
    c.paint(0, ATLAS, top, y0 + h + 2, ID_ROOF, 1.0, 1.0, height=0.036)
    c.mul(0, ATLAS, top - 1, top, 0.68, ao=0.72)


def paint_trim(c):
    """One corner board along U from TRIM_U0, the ground: its free edge against
    the boarding at the top, the building's corner at the bottom. The first
    Z_FLOOR of it is the plinth it stands on, shaded as the wall band's."""
    y0, h = TRIM_Y0, TRIM_H
    c.paint(0, ATLAS, y0 - 2, y0 + h + 2, ID_TRIM, 1.0, 1.0, height=CASING_H)
    c.mul(0, ATLAS, y0 + h - 1.0, y0 + h + 2, 0.80, ao=0.82)
    u1 = TRIM_U0 + m(Z_FLOOR)
    c.paint(TRIM_U0 - 24, u1, y0 - 2, y0 + h + 2, ID_PLINTH, 1.0, 1.0, height=0.0)
    sy, sx, _, X = c.field(TRIM_U0 - 24, u1, y0 - 2, y0 + h + 2)
    z = np.clip((X - TRIM_U0) / PPM / 0.22, 0.0, 1.0)
    c.shade[sy, sx] = 0.84 + 0.16 * z ** 0.7
    c.ao[sy, sx] = 0.84 + 0.16 * z
    c.mul(u1 - 2.0, u1, y0 - 2, y0 + h + 2, 0.74, ao=0.72)


# ============================================================== openings
def glass_pane(c, x0, x1, y0, y1):
    c.paint(x0, x1, y0, y1, ID_GLASS, 1.0, 0.9, height=0.0)
    c.mul(x0, x1, y1 - 1, y1, 0.82, ao=0.8)


def paint_opening(c, kind):
    x0, y0 = ITEM_ORIGIN[kind]
    w, h, cs, cb, ct = OPENINGS[kind]
    rw, rh = item_size_px(kind)
    ox0, ox1 = x0 + m(cs), x0 + m(cs + w)
    oy0, oy1 = y0 + m(cb), y0 + m(cb + h)
    c.paint(x0 - 2, x0 + rw + 2, y0 - 2, y0 + rh + 2, ID_TRIM, 1.0, 1.0, height=0.0)
    c.bevel(x0, x0 + rw, y0, y0 + rh, CASING_H, 1.0)
    # the casing's outline: the joint against the wall, and at the opening
    for a, b in ((x0, x0 + 1), (x0 + rw - 1, x0 + rw)):
        c.mul(a, b, y0, y0 + rh, 0.82, ao=0.84)
    top = y0 + rh
    c.paint(x0 - 2, x0 + rw + 2, top - 1.5, top + 2, ID_METAL, 1.0, height=0.030)
    c.mul(x0 - 2, x0 + rw + 2, top - 2.5, top - 1.5, 0.82, ao=0.8)
    c.mul(ox0 - 1, ox1 + 1, oy1, oy1 + 1, 0.84, ao=0.80)
    if cb > 0:                                          # sheet-metal sill
        c.paint(x0 - 2, x0 + rw + 2, y0 - 2, oy0 - 3.5, ID_TRIM, 1.0)
        c.paint(x0 - 2, x0 + rw + 2, oy0 - 3.5, oy0 - 1, ID_METAL, 1.0, height=SILL_H)
        c.mul(x0 - 2, x0 + rw + 2, oy0 - 4.5, oy0 - 3.5, 0.76, ao=0.8)
        c.mul(x0 - 2, x0 + rw + 2, y0 - 2, y0 + 1, 0.80, ao=0.84)
    if kind.startswith("door"):
        paint_door(c, ox0, ox1, oy0, oy1, kind)
        return
    f = m(FRAME)
    c.paint(ox0, ox1, oy0, oy1, ID_SASH, 1.0, 1.0)
    c.bevel(ox0, ox1, oy0, oy1, SASH_H, 1.0)
    cols, rows = BARS[kind]
    b = m(BAR) / 2.0
    xs = [ox0 + f - b] + [ox0 + (ox1 - ox0) * k / cols for k in range(1, cols)] + [ox1 - f + b]
    ys = [oy0 + f - b] + [oy0 + m(z) for z in rows] + [oy1 - f + b]
    for xa, xb in zip(xs, xs[1:]):
        for ya, yb in zip(ys, ys[1:]):
            glass_pane(c, xa + b, xb - b, ya + b, yb - b)


def half_glass(c, cx, cy, r, bars):
    """A half-round light, *cy* its springing line, with radial bars."""
    c.shape(cx - r, cx + r, cy, cy + r, lambda X, Y: np.hypot(X - cx, Y - cy) <= r,
            ID_GLASS, 1.0, 0.9, 0.0)
    for deg in bars:
        a = math.radians(deg)
        c.stroke((cx, cy), (cx + r * math.cos(a), cy + r * math.sin(a)), m(BAR) * 0.9,
                 ID_SASH, 1.0, height=SASH_H, clip=(cx - r, cy, 2 * r, r + 1))


def paint_half(c):
    """The gable light: its region is all casing round the half circle, since
    the mesh cuts the outline to it."""
    x0, y0, w, h = HALF_LIGHT
    cx, cy = x0 + w / 2.0, y0 + m(HALF_CASE)
    c.paint(x0 - 2, x0 + w + 2, y0 - 2, y0 + h + 2, ID_TRIM, 1.0, 1.0, height=CASING_H)
    c.paint(x0 - 2, x0 + w + 2, cy - 3.5, cy - 1, ID_METAL, 1.0, height=SILL_H)
    c.mul(x0 - 2, x0 + w + 2, cy - 4.5, cy - 3.5, 0.76, ao=0.8)
    r = m(HALF_R)
    c.paint(x0 - 2, x0 + w + 2, cy - 1, cy, ID_TRIM, 0.95)
    # the sash's colour runs on under the mesh's chords, which cut inside the arc
    c.shape(cx - r - 1, cx + r + 1, cy, cy + r + 1, lambda X, Y: np.hypot(X - cx, Y - cy)
            <= r + 1, ID_SASH, 0.96, 0.9, CASING_H)
    half_glass(c, cx, cy + m(0.05), r - m(0.055), (90.0,))


def paint_door(c, x0, x1, y0, y1, kind):
    c.paint(x0, x1, y0, y1, ID_DOOR if kind == "door_front" else ID_SASH, 1.0, 1.0, height=0.0)
    if kind == "door_front":
        # a painted panel door, a half-round light over two tall panels
        cx, g = (x0 + x1) / 2.0, m(0.29)
        gy = y0 + m(1.52)
        c.shape(cx - g - 2, cx + g + 2, gy - 2, gy + g + 2, lambda X, Y: (np.hypot(
            X - cx, np.maximum(Y - gy, 0.0)) <= g + 2), ID_DOOR, 1.10, 1.0, SASH_H)
        half_glass(c, cx, gy, g, (90.0,))
        for a in (x0 + m(0.13), cx + m(0.045)):
            b = a + m(0.30)
            for ya, yb in ((y0 + m(0.22), y0 + m(0.80)), (y0 + m(0.92), y0 + m(1.40))):
                c.paint(a, b, ya, yb, None, 0.80, 0.85, height=-0.006)
                c.paint(a + 2, b - 2, ya + 2, yb - 2, None, 1.02, 1.0, height=0.003)
        c.mul(x0, x1, y1 - 1, y1, 0.72, ao=0.75)
        c.mul(x0, x0 + 1, y0, y1, 0.78, ao=0.8)
        c.mul(x1 - 1, x1, y0, y1, 0.78, ao=0.8)
    else:
        f = m(0.10)
        c.bevel(x0, x1, y0, y1, SASH_H, 1.0)
        glass_pane(c, x0 + f, x1 - f, y0 + m(0.62), y0 + m(1.60))
        glass_pane(c, x0 + f, x1 - f, y0 + m(1.65), y1 - f)
        c.paint(x0 + f, x1 - f, y0 + m(0.12), y0 + m(0.52), None, 0.86, 0.88, height=0.0)
        c.paint(x0 + f + 2, x1 - f - 2, y0 + m(0.12) + 2, y0 + m(0.52) - 2, None, 1.0, 1.0,
                height=0.010)
    hx = x1 - m(0.07)
    c.paint(hx - 1.5, hx + 0.5, y0 + m(0.95), y0 + m(1.12), ID_HANDLE, 0.9, height=0.018)
    c.paint(hx - 5, hx, y0 + m(1.05), y0 + m(1.05) + 1.5, ID_HANDLE, 1.0, height=0.035)
    c.paint(x0, x1, y0, y0 + 1.5, None, 0.78, 0.7)


def paint_panel(c):
    """The diagonal panel: boards falling both ways from its middle rail, in
    white frames shared with the windows over and under it."""
    x0, y0, w, h = PANEL
    c.paint(x0 - 2, x0 + w + 2, y0 - 2, y0 + h + 2, ID_TRIM, 1.0, 1.0, height=CASING_H)
    t = m(PANEL_TRIM)
    cx = x0 + w / 2.0
    s2 = math.sqrt(0.5)
    ya, yb = y0 + m(0.05), y0 + h - m(0.08)
    for a, b, sg in ((x0 + t, cx - t / 2.0, 1.0), (cx + t / 2.0, x0 + w - t, -1.0)):
        boards(c, a, b, ya, yb, lambda Y, X, sg=sg: ((X - cx) * sg + Y - y0) * s2,
               lambda Y, X, sg=sg: ((Y - y0) - (X - cx) * sg) * s2 + 512.0, m(BOARD), 57)
        for e0, e1, f0, f1 in ((a, a + 1, ya, yb), (b - 1, b, ya, yb), (a, b, yb - 1, yb),
                               (a, b, ya, ya + 1)):
            c.mul(e0, e1, f0, f1, 0.82, ao=0.82)
    for a, b in ((x0, x0 + 1), (x0 + w - 1, x0 + w)):
        c.mul(a, b, y0, y0 + h, 0.82, ao=0.84)


def paint_rail(c):
    """The balcony's and the terrace's railing: upright white boards with
    narrow gaps under a wide top rail. An opaque approximation."""
    x0, y0, w, h = RAIL
    c.paint(x0 - 2, x0 + w + 2, y0 - 2, y0 + h + 2, ID_RAIL, 1.0, 1.0, height=0.020)
    b = y0 + h - m(0.09)
    c.paint(x0 - 2, x0 + w + 2, y0 - 2, b, ID_GAP, 1.0, 0.60, height=0.0)
    p = m(0.125)
    for i, xx in enumerate(np.arange(x0 - 2 * p, x0 + w + 2 * p, p)):
        a0, a1 = max(xx + 0.7, x0 - 2), min(xx + p - 0.7, x0 + w + 2)
        if a1 <= a0:
            continue
        tone = 0.96 + 0.06 * float(atlas.hash_unit(np.int64(i), 5))
        c.paint(a0, a1, y0 - 2, b, ID_RAIL, tone, 0.95, height=0.020)
        c.mul(a0, a1, b - 2, b, 0.78, ao=0.8)
    ym = y0 + m(0.30)                                   # the rail behind them, nailed through
    c.mul(x0 - 2, x0 + w + 2, ym, ym + 0.7, 0.90)


def paint_chimney(c):
    """Sheet-clad, in the roof's colour: standing joints and a drip cap."""
    x0, y0, w, h = CHIMNEY
    top = y0 + h
    c.paint(x0 - 2, x0 + w + 2, y0 - 2, top + 2, ID_ROOF, 0.97, 1.0, height=0.0)
    for xx in (x0 + w / 2.0 - 10.5, x0 + w / 2.0 + 10.5):
        c.paint(xx - 0.8, xx + 0.8, y0 - 2, top, None, 1.06, 1.0, height=0.012)
        c.mul(xx + 0.8, xx + 2.0, y0 - 2, top, 0.82, ao=0.85)
    c.paint(x0 - 2, x0 + w + 2, top - 6, top + 2, ID_METAL, 1.0, 1.0, height=0.04)
    c.mul(x0 - 2, x0 + w + 2, top - 8, top - 6, 0.70, ao=0.72)


# ================================================================ sheet
def check_regions():
    rects = {k: ITEM_ORIGIN[k] + item_size_px(k) for k in OPENINGS}
    rects.update(chimney=CHIMNEY, rail=RAIL, panel=PANEL, half=HALF_LIGHT)
    rects.update(PATCHES)
    rects.update({"far " + n: r for n, r in FAR.items()})
    bad = atlas.region_problems(rects, ATLAS, bands_top=TRIM_Y0 + TRIM_H)
    if bad:
        raise ValueError("atlas layout: " + "; ".join(bad))


def weather(c):
    """Where the weather goes; scripts/weathering.py says what it looks like.
    WALL's V is height from the ground on every wall that samples it. The
    roof band is sampled again from its foot by the bay's short roof."""
    w = weathering.Weather(c, clean=(ID_GLASS,), steel=(ID_METAL, ID_ROOF))
    w.grime()
    w.fade((ID_TIMBER, ID_TRIM, ID_SASH, ID_DOOR, ID_RAIL, ID_SOFFIT), amount=0.07)
    w.wash((ID_TIMBER,))
    yf = WALL_Y0 + m(Z_FLOOR)
    w.plinth(0, ATLAS, WALL_Y0, yf, (ID_PLINTH,))
    def soil(Y, X, nz):                 # the same soil on the corner's plinth, along U
        return 0.30 * np.exp(-np.clip(X - TRIM_U0, 0.0, None) / m(0.12)) \
            * (0.7 + 0.3 * nz("blotch"))
    w.add("D", TRIM_U0 - 24, TRIM_U0 + m(Z_FLOOR), TRIM_Y0 - 2, TRIM_Y0 + TRIM_H + 2, soil,
          (ID_PLINTH,))
    w.splash(0, ATLAS, yf, WALL_Y0 + m(1.4), (ID_TIMBER,), amount=0.13, specks=0.10)
    w.shelter(0, ATLAS, WALL_Y0 + m(5.6), WALL_Y0 + m(6.1), (ID_TIMBER,), amount=0.06,
              top=WALL_Y0 + WALL_H + 2)
    w.roof(0, ATLAS, ROOF_Y0, ROOF_H, ROOF_H / ROOF_PPM, (ID_ROOF,))
    g0 = FASC_Y0 + FASC_H - 9.0
    w.runs(0, ATLAS, FASC_Y0 - 2, g0, (ID_TRIM,), 0.14, fall=6.0, lo=0.4, hi=1.6)
    w.add("D", 0, ATLAS, g0, g0 + 4, lambda Y, X, nz: 0.06 + 0.10 * nz("blotch"), (ID_METAL,))
    x0, y0, cw, ch = CHIMNEY
    w.runs(x0 - 2, x0 + cw + 2, y0, y0 + ch - 8, (ID_ROOF,), 0.18, fall=30.0)
    x0, y0, rw, rh = RAIL
    w.runs(x0 - 2, x0 + rw + 2, y0 - 2, y0 + rh - m(0.09), (ID_RAIL,), 0.12, fall=24.0)
    for kind, (wd, h, cs, cb, ct) in OPENINGS.items():
        x0, yb = ITEM_ORIGIN[kind]
        rw, rh = item_size_px(kind)
        ox0, ox1 = x0 + m(cs), x0 + m(cs + wd)
        oy0, oy1 = yb + m(cb), yb + m(cb + h)
        if kind.startswith("door"):
            w.door(ox0, ox1, oy0, oy1, (ID_DOOR, ID_SASH), handle=(ox1 - m(0.07), oy0 + m(1.05)))
        else:
            w.window(x0, yb, rw, rh, oy0, oy1, m(FRAME), (ID_TRIM, ID_METAL), (ID_SASH,))
    return w


def paint(ss=atlas.SS):
    """Paint once: ids, shade, AO and height. Colour comes later, per variant."""
    check_regions()
    c = atlas.Canvas(ATLAS, ss, PPM)
    for fn in (paint_wall, paint_gable, paint_roof, paint_fascia, paint_soffit, paint_verge,
               paint_trim):
        fn(c)
    for kind in OPENINGS:
        paint_opening(c, kind)
    for fn in (paint_half, paint_panel, paint_rail, paint_chimney):
        fn(c)
    atlas.paint_patches(c, PATCHES, {
        "reveal": (ID_TRIM, 0.80, 0.65), "blank": (ID_BLANK, 1.0, 0.5),
        "tread": (ID_PLINTH, 1.02, 1.0), "cap": (ID_METAL, 0.95, 0.95),
        "barge": (ID_TRIM, 1.0, 1.0), "flue": (ID_BLANK, 0.45, 0.35),
        "deck": (ID_DECK, 1.0, 0.9), "soffit": (ID_SOFFIT, 0.90, 0.78),
        "metal": (ID_METAL, 1.0, 1.0), "sill": (ID_METAL, 0.92, 0.9),
        "rail_in": (ID_RAIL, 0.88, 0.82), "skirt": (ID_DECK, 0.80, 0.75)})
    c.check_bands(BAND_IDS)

    wear = 0.022 * atlas.noise(c, 3, 40.0) + 0.012 * atlas.noise(c, 4, 8.0)
    c.shade *= 1.0 + wear
    wood = c.mid == ID_TIMBER
    grain = atlas.noise(c, 10, 40.0, 0.35)
    c.shade[wood] *= 1.0 + 0.016 * grain[wood]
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
    for i, key in ((ID_TIMBER, "timber"), (ID_ROOF, "roof"), (ID_TRIM, "trim"),
                   (ID_SASH, "sash"), (ID_DOOR, "door"), (ID_METAL, "metal"),
                   (ID_SOFFIT, "soffit"), (ID_RAIL, "rail")):
        t[i] = pal[key]
    return t


def far_walls(img, mode):
    """Fill the FAR regions of a finished map, *img* (V up, 0-255), each a
    half-density copy of its wall as the nearer tiers show it: boarding and
    plinth, corner boards, openings. Copied from the resolved map, so every
    pane keeps its own room by day and by night. *mode*: "srgb" averages in
    linear light, "normal" turns the corner boards' vectors with them,
    "linear" neither."""
    n = 4                                           # samples a pixel, each way
    lin = atlas.srgb_to_linear(img) if mode == "srgb" else np.asarray(img, np.float32) / 255.0
    for name, (x0, y0, w, h) in FAR.items():
        W, H, corners, items = WALLS[name]
        ix0, ix1, iy0, iy1 = int(x0) - 3, int(math.ceil(x0 + w)) + 3, int(y0) - 3, \
            int(math.ceil(y0 + h)) + 3
        gx = ix0 + (np.arange((ix1 - ix0) * n) + 0.5) / n
        gy = iy0 + (np.arange((iy1 - iy0) * n) + 0.5) / n
        s = np.clip((gx - x0) / FAR_PPM, 0.0, W - 1e-4)
        z = np.clip((gy - y0) / FAR_PPM, 0.0, H - 1e-4)
        Z, S = np.meshgrid(z, s, indexing="ij")

        def take(u, v):
            return lin[np.floor(v).astype(int) % ATLAS, np.floor(u).astype(int) % ATLAS]
        out = take(S * PPM + 16.0 * x0, WALL_Y0 + Z * PPM)
        for on, d, sg in ((corners[0], S, 1.0), (corners[1], W - S, -1.0)):
            if on:
                hit = d < CORNER_W
                strip = take(TRIM_U0 + Z * PPM, TRIM_Y0 + d * PPM)
                if mode == "normal":
                    a = strip - 0.5
                    strip = np.stack([a[..., 1] * sg, a[..., 0], a[..., 2]], axis=-1) + 0.5
                out[hit] = strip[hit]
        for kind, sc, sill in items:
            wd, ht, cs, cb, ct = OPENINGS[kind]
            u, v = S - (sc - wd / 2.0 - cs), Z - (sill - cb)
            hit = (u >= 0) & (u < wd + 2 * cs) & (v >= 0) & (v < ht + cb + ct)
            ox, oy = ITEM_ORIGIN[kind]
            out[hit] = take(ox + u * PPM, oy + v * PPM)[hit]
        px = atlas.box(out, n)
        if mode == "normal":
            a = px - 0.5
            px = a / np.maximum(np.linalg.norm(a, axis=-1, keepdims=True), 1e-6) * 0.5 + 0.5
        img[iy0:iy1, ix0:ix1] = atlas.linear_to_srgb(px) if mode == "srgb" else px * 255.0
    return img


def export(out_dir, ss=atlas.SS, variants=None):
    c = paint(ss)
    cav = atlas.cavity(c, radius_px=1.5, depth_m=0.012)
    c.weather.dust(cav, (ID_TIMBER,), amount=0.12)
    rough = 0.04 * atlas.noise(c, 13, 20.0)
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, ASSET)
    glass_any = atlas.coverage(c, ID_GLASS) > 0
    written = [atlas.save(far_walls(atlas.orm(c, SURFACE, rough, 0.5 * cav), "linear"),
                          path + "_orm.png"),
               atlas.save(far_walls(atlas.normal_map(c, flat_ids=(ID_GLASS,)), "normal"),
                          path + "_normal.png"),
               atlas.save(far_walls(glazing.night_rooms(glass_any, atlas.emission(c, ID_GLASS)),
                                    "srgb"), path + "_emission.png")]
    glass = atlas.coverage(c, ID_GLASS) >= 0.5
    for v in variants or VARIANTS:
        rgb = glazing.rooms(glass, atlas.albedo(c, lut(v), grime=0.22 * cav))
        written.append(atlas.save(far_walls(rgb, "srgb"), "%s_albedo_%s.png" % (path, v)))
    return written


if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    if len(sys.argv) > 1 and sys.argv[1] == "export":
        for p in export(os.path.join(here, "export")):
            print(p)
    else:
        print(__doc__)
