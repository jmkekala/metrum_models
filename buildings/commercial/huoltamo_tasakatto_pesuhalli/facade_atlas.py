# SPDX-License-Identifier: GPL-3.0-or-later

"""Albedo, ORM, normal and emission atlas, and shared layout, for
huoltamo_tasakatto_pesuhalli.

Run standalone to bake the textures into export/:

    python3 facade_atlas.py export

build.py imports this module for every number the mesh and the atlas share,
so a change here cannot leave the UVs pointing at the wrong artwork.

1024 px at PPM = 64 texels a metre: 16 m to the sheet. Six bands run the full
width and tile in U:

    WALL    3.6 m of painted brick on a concrete base, V the height from grade
    FAS_S   the shop's fascia, 0.8 m of dark sheet, a joint a metre
    FAS_H   the wash hall's band, 1.0 m of the same
    FAS_C   the canopy's fascia, 0.65 m
    KERB    the pump islands' edge, 0.15 m
    METAL   plain fascia sheet: the wall ladder

Over them the unique regions, packed by pack(): the shop front,
one drawing 9.25 m long whose last two panes also serve the corner's return;
the wash door; half the canopy's soffit and half its roof, each mirrored
about the canopy's long middle line; the two other roofs; the three signs;
doors, window, pumps, cabinets; the hall's whole long side, small, for LOD3;
floor slabs and flat patches.

Rasterising is scripts/atlas.py's; brick is scripts/brickwork.py's; the
weathering is scripts/weathering.py's, placed by weather() below; glass is
scripts/glazing.py's.
"""

import os
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                "..", "..", "..", "scripts"))
import atlas  # noqa: E402
import brickwork  # noqa: E402
import door_floor as DF  # noqa: E402
import glazing  # noqa: E402
import lettering  # noqa: E402
import weathering  # noqa: E402

ASSET = "huoltamo_tasakatto_pesuhalli"
ATLAS = 1024
PPM = 64.0
PAD = 2
SOF_PPM = 32.0                  # the canopy's soffit
CAN_PPM = 24.0                  # the canopy's roof
ROOF_PPM = 20.0                 # the shop's and the hall's roofs
PUMP_PPM = 96.0
ISL_PPM = 40.0
FAR_PPM = 12.0                  # LOD3's hall side

# ------------------------------------------------------------ heights, m
Z_BASE = 20.0 / PPM             # 0.3125: the concrete base's top
GLASS_FOOT, GLASS_HEAD = 0.30, 2.70
SHOP_FAS = (2.80, 3.60)         # the shop's fascia: its soffit and its top
FAS_OUT = 0.60
HALL_BAND = 3.60                # the hall's band starts at the shop's roof line
Z_HALL = 4.60
CAN_Z = (4.00, 4.65)
KERB_H = 0.15

# ------------------------------------------------- openings (width, height)
DOOR_FRAME = 1.20               # the entrance in its frame
LEAF = (1.00, 2.10)
SERVICE = (1.10, 2.15)
WASH = (3.00, 3.00)
WINDOW = (1.50, 1.35)
WINDOW_SILL = 1.35              # its head on the shop front's
GLASS_D, SERVICE_D, WASH_D, WINDOW_D = 0.15, 0.15, 0.25, 0.12

# the shop front: two lights, the door, four lights
SMALL_LIGHT, WIDE_LIGHT = 1.175, 1.425
DOOR_S = 2 * SMALL_LIGHT        # the entrance's left side along it
CUTS = [(k * SMALL_LIGHT, (k + 1) * SMALL_LIGHT) for k in range(2)] + [
    (DOOR_S + DOOR_FRAME + k * WIDE_LIGHT, DOOR_S + DOOR_FRAME + (k + 1) * WIDE_LIGHT)
    for k in range(4)]
FRONT_L = CUTS[-1][1]           # 9.25
RETURN_L = 2 * WIDE_LIGHT       # the corner's return repeats the last two

CANOPY = (14.0, 13.0)
SHOP_TRAY = (10.60, 9.20)       # the shop's roof, overhangs included
HALL_TRAY = (6.0, 10.0)
PUMP = (0.90, 0.60, 1.70)
ISLAND = (8.0, 1.0)
CAGE = (1.20, 0.66, 1.50)
CABINET = (0.50, 0.28, 1.30)
BIN = (0.40, 0.40, 0.90)
BAR = (1.575, 0.30)             # a sign bar's face over a pump
# the canopy's furniture in half-canopy coordinates: u from its left end,
# v from its edge in to the middle line
COL_U = (3.4, 10.6)
COL_V = 3.0
LIGHTS = [(u, v) for v in (1.5, 4.9) for u in (2.5, 7.0, 11.5)]
LIGHT = (1.60, 0.30)

# signs: text, cap, stroke, tracking, region width, region height
SIGNS = {
    "huoltamo": ("HUOLTAMO", 0.42, 0.075, 0.30, 5.0, CAN_Z[1] - CAN_Z[0]),
    "kahvio": ("KAHVIO", 0.50, 0.090, 0.30, 4.0, SHOP_FAS[1] - SHOP_FAS[0]),
    "pesu": ("PESU", 0.52, 0.090, 0.28, 3.0, Z_HALL - HALL_BAND),
}

# ------------------------------------------------------------------- bands
WALL_Y0, WALL_PX = 4, 231
FAS_S_Y0, FAS_H_Y0, FAS_C_Y0, KERB_Y0, METAL_Y0 = 242, 300, 370, 418, 434
METAL_PX = 10
BANDS_TOP = METAL_Y0 + METAL_PX + PAD
PIPE_STRIP = (METAL_Y0 + 2, METAL_Y0 + 8)
FAS_BANDS = {"shop": (FAS_S_Y0, SHOP_FAS[1] - SHOP_FAS[0]),
             "hall": (FAS_H_Y0, Z_HALL - HALL_BAND),
             "canopy": (FAS_C_Y0, CAN_Z[1] - CAN_Z[0])}
TONE_COURSES = 42


# ----------------------------------------------------------- unique regions
def pack(sizes, y0, gap=6, edge=4):
    """Regions packed from row *y0* up, tallest first, each at the lowest
    then leftmost place left: name -> (w, h) px in, name -> (x, y, w, h) out,
    whole-pixel corners."""
    out, cells = {}, []
    for name in sorted(sizes, key=lambda n: (-sizes[n][1], -sizes[n][0], n)):
        w, h = sizes[name]
        cw, ch = int(np.ceil(w)) + gap, int(np.ceil(h)) + gap
        spots = [(y, x) for x in [edge] + [a + b for a, _, b, _ in cells]
                 for y in [y0] + [a + b for _, a, _, b in cells]
                 if x + w <= ATLAS - edge
                 and not any(x < a + d and a < x + cw and y < b + e and b < y + ch
                             for a, b, d, e in cells)]
        y, x = min(spots)
        cells.append((x, y, cw, ch))
        out[name] = (x, y, w, h)
    return out


def _px(size, ppm=PPM):
    return size[0] * ppm, size[1] * ppm


SLABS = {"entrance": (DOOR_FRAME, GLASS_D), "service": (SERVICE[0], SERVICE_D),
         "wash": (WASH[0], WASH_D)}
PATCH_NAMES = ("blank", "frame", "cope", "upstand", "soffit", "sill", "column", "pump",
               "pump_top", "galv", "dark", "soot", "rim", "steel", "felt", "bar", "hose",
               "conc", "door", "bin_top")
R = pack(dict({
    "front": _px((FRONT_L, GLASS_HEAD)), "wash": _px(WASH), "window": _px(WINDOW),
    "service": _px(SERVICE), "soffit": _px((CANOPY[0], CANOPY[1] / 2.0), SOF_PPM),
    "can_top": _px((CANOPY[0], CANOPY[1] / 2.0), CAN_PPM),
    "shop_top": _px(SHOP_TRAY, ROOF_PPM), "hall_top": _px(HALL_TRAY, ROOF_PPM),
    "pump_f": _px((PUMP[0], PUMP[2]), PUMP_PPM), "pump_s": _px((PUMP[1], PUMP[2]), PUMP_PPM),
    "island": _px(ISLAND, ISL_PPM), "cage": _px((CAGE[0], CAGE[2])),
    "cabinet": _px((CABINET[0], CABINET[2])), "bin": _px((BIN[0], BIN[2])),
    "bar": _px(BAR), "far_side": _px((HALL_TRAY[1], Z_HALL), FAR_PPM),
    "vent": _px((0.8, 0.7))},
    **{"sign_" + k: _px(v[4:6]) for k, v in SIGNS.items()},
    **{"floor_" + k: _px((w, DF.T + d)) for k, (w, d) in SLABS.items()},
    **{"p_" + n: (16, 16) for n in PATCH_NAMES}), BANDS_TOP + 6)
PATCHES = {n: R["p_" + n] for n in PATCH_NAMES}
FLOORS = {k: DF.Floor(R["floor_" + k][0], R["floor_" + k][1], w, d,
                      tread=-1e3 if k == "wash" else None)
          for k, (w, d) in SLABS.items()}

# ----------------------------------------------------------- material ids
(ID_BLANK, ID_BASE, ID_BRICK, ID_BRICK2, ID_MORTAR, ID_FASCIA, ID_SEAM, ID_FRAME, ID_GLASS,
 ID_DOOR, ID_HANDLE, ID_DARK, ID_GALV, ID_COLUMN, ID_SOFFIT, ID_LENS, ID_FELT, ID_LAP,
 ID_GUTTER, ID_KERB, ID_PUMP, ID_PHEAD, ID_FLOOR, ID_LETTER, ID_BAR, ID_BARTRIM, ID_STEEL,
 ID_CASE, ID_SOOT, ID_TUBE, ID_PAPER, ID_G1, ID_G2, ID_G3, ID_G4, ID_LAMP, ID_SHELF,
 ID_RUBBER, ID_BOTTLE, ID_BIN) = range(40)
GOODS = (ID_G1, ID_G2, ID_G3, ID_G4)
ROOM = GOODS + (ID_TUBE, ID_PAPER, ID_LAMP, ID_SHELF)     # behind the glass

SURFACE = {
    ID_BLANK: (0.95, 0.0), ID_BASE: (0.90, 0.0), ID_BRICK: (0.80, 0.0), ID_BRICK2: (0.82, 0.0),
    ID_MORTAR: (0.92, 0.0), ID_FASCIA: (0.48, 0.0), ID_SEAM: (0.60, 0.0), ID_FRAME: (0.42, 0.0),
    ID_GLASS: (glazing.ROUGHNESS, 0.0), ID_DOOR: (0.50, 0.0), ID_HANDLE: (0.30, 0.85),
    ID_DARK: (0.85, 0.0), ID_GALV: (0.45, 0.60), ID_COLUMN: (0.48, 0.0),
    ID_SOFFIT: (0.55, 0.0), ID_LENS: (0.30, 0.0), ID_FELT: (0.93, 0.0), ID_LAP: (0.90, 0.0),
    ID_GUTTER: (0.55, 0.40), ID_KERB: (0.90, 0.0), ID_PUMP: (0.40, 0.0), ID_PHEAD: (0.42, 0.0),
    ID_FLOOR: DF.SURFACE, ID_LETTER: (0.35, 0.0), ID_BAR: (0.40, 0.0), ID_BARTRIM: (0.45, 0.0),
    ID_STEEL: (0.50, 0.30), ID_CASE: (0.48, 0.0), ID_SOOT: (0.96, 0.0), ID_RUBBER: (0.80, 0.0),
    ID_BOTTLE: (0.45, 0.0), ID_BIN: (0.55, 0.0),
}
SURFACE.update({i: (0.10, 0.0) for i in ROOM})

# ---------------------------------------------------------------- palettes
# One scheme a building: brick, the dark sheet of every fascia, frames and
# columns, pumps. No chain's pair of colours.
VARIANTS = {
    "brown_cream": {
        ID_BRICK: (203, 191, 164), ID_BRICK2: (194, 180, 152), ID_MORTAR: (176, 166, 144),
        ID_FASCIA: (76, 56, 44), ID_SEAM: (54, 41, 34), ID_FRAME: (184, 176, 158),
        ID_DOOR: (98, 74, 58), ID_COLUMN: (196, 187, 166), ID_LETTER: (236, 226, 202),
        ID_PUMP: (206, 199, 182), ID_PHEAD: (90, 66, 52), ID_BARTRIM: (90, 66, 52)},
    "burgundy_grey": {
        ID_BRICK: (186, 184, 177), ID_BRICK2: (176, 173, 166), ID_MORTAR: (160, 158, 152),
        ID_FASCIA: (82, 41, 45), ID_SEAM: (60, 32, 35), ID_FRAME: (178, 178, 174),
        ID_DOOR: (106, 104, 102), ID_COLUMN: (180, 179, 174), ID_LETTER: (232, 227, 216),
        ID_PUMP: (200, 199, 194), ID_PHEAD: (94, 48, 52), ID_BARTRIM: (94, 48, 52)},
    "olive_cream": {
        ID_BRICK: (201, 194, 168), ID_BRICK2: (190, 183, 156), ID_MORTAR: (174, 168, 146),
        ID_FASCIA: (78, 79, 52), ID_SEAM: (56, 57, 40), ID_FRAME: (182, 178, 158),
        ID_DOOR: (96, 95, 70), ID_COLUMN: (194, 189, 168), ID_LETTER: (234, 228, 204),
        ID_PUMP: (204, 200, 182), ID_PHEAD: (92, 92, 62), ID_BARTRIM: (92, 92, 62)},
    "graphite_white": {
        ID_BRICK: (209, 208, 202), ID_BRICK2: (199, 198, 192), ID_MORTAR: (180, 179, 174),
        ID_FASCIA: (58, 60, 63), ID_SEAM: (42, 44, 46), ID_FRAME: (190, 191, 189),
        ID_DOOR: (92, 95, 98), ID_COLUMN: (198, 198, 194), ID_LETTER: (232, 231, 226),
        ID_PUMP: (208, 208, 204), ID_PHEAD: (72, 75, 79), ID_BARTRIM: (72, 75, 79)},
}
DEFAULT_VARIANT = "brown_cream"

FIXED = {
    ID_BLANK: (52, 52, 52), ID_BASE: (98, 94, 88), ID_GLASS: glazing.BASE,
    ID_HANDLE: (168, 168, 166), ID_DARK: (34, 35, 36), ID_GALV: (150, 152, 151),
    ID_SOFFIT: (188, 186, 178), ID_LENS: (214, 217, 218), ID_FELT: (94, 93, 90),
    ID_LAP: (80, 79, 77), ID_GUTTER: (112, 113, 112), ID_KERB: (146, 143, 136),
    ID_FLOOR: DF.COLOUR, ID_BAR: (214, 208, 194), ID_STEEL: (128, 130, 129),
    ID_CASE: (188, 185, 176), ID_SOOT: (24, 23, 22), ID_TUBE: (138, 142, 142),
    ID_PAPER: (186, 178, 158), ID_G1: (150, 116, 66), ID_G2: (84, 100, 114),
    ID_G3: (118, 82, 60), ID_G4: (112, 118, 92), ID_LAMP: (150, 118, 82),
    ID_SHELF: (92, 88, 80), ID_RUBBER: (40, 40, 41), ID_BOTTLE: (150, 142, 120),
    ID_BIN: (72, 76, 74),
}

# Glazing neutral; everything else that shines is off neutral, which is how
# the validator tells it from glass.
EMIT = {
    ID_GLASS: (255, 255, 255), ID_LETTER: (255, 232, 196), ID_LENS: (222, 238, 255),
    ID_BAR: (250, 228, 190), ID_TUBE: (218, 236, 255), ID_PAPER: (255, 238, 204),
    ID_G1: (220, 172, 104), ID_G2: (128, 156, 184), ID_G3: (184, 128, 92),
    ID_G4: (170, 178, 132), ID_LAMP: (255, 206, 140), ID_SHELF: (150, 136, 112),
}
LIT_FACTOR = (1.0, 0.92, 0.80)

# ---------------------------------------------------------------- relief, m
FRAME_H, SEAM_H, LETTER_H, RIB_H = 0.03, -0.006, 0.05, 0.035
RIB = 0.25                      # the soffit's sheet, rib to rib

BAND_IDS = {
    "WALL": ((WALL_Y0 - 2, WALL_Y0 + WALL_PX + 2), {ID_BASE, ID_BRICK, ID_BRICK2, ID_MORTAR}),
    "FASCIA": ((FAS_S_Y0 - 2, FAS_C_Y0 + 44), {ID_FASCIA, ID_SEAM}),
    "KERB": ((KERB_Y0 - 2, KERB_Y0 + 12), {ID_KERB, ID_STEEL}),
    "METAL": ((METAL_Y0 - 2, METAL_Y0 + METAL_PX + 2), {ID_FASCIA}),
}


def m(v):
    return v * PPM


# ================================================================== bands
def paint_wall(c):
    """Painted brick on a concrete base, V the height from grade."""
    y0, base = WALL_Y0, WALL_Y0 + Z_BASE * PPM
    brickwork.paint(c, 0, ATLAS, base, y0 + WALL_PX + PAD, (ID_BRICK, ID_BRICK2, ID_MORTAR),
                    tone_courses=TONE_COURSES, seed=31, tone=(0.95, 0.09), joint_shade=0.97)
    c.paint(0, ATLAS, y0 - PAD, base, ID_BASE, 1.0, 1.0, height=0.0)
    c.mul(0, ATLAS, base - 1.2, base, 0.82, ao=0.78)


def fascia(c, x0, x1, y0, h, s0=0.0):
    """Dark sheet in one-metre cassettes: a fold at the top, a drip at the
    foot. *s0* is where the rect starts on the fascia, metres, so a sign's
    joints fall in line with its band's."""
    lo, hi = y0 - PAD, y0 + h + PAD
    c.paint(x0, x1, lo, hi, ID_FASCIA, 1.0, 1.0, height=0.0)
    sy, sx, _, X = c.field(x0, x1, lo, hi)
    s = (X - x0 - (PAD if s0 else 0)) / PPM + s0
    d = np.abs((s + 0.5) % 1.0 - 0.5) * PPM
    tone = 1.0 + 0.05 * (atlas.hash_unit(np.floor(s).astype(np.int64) % 16, 7) - 0.5)
    c.shade[sy, sx] = tone
    j = d < 0.75
    c.mid[sy, sx] = np.where(j, ID_SEAM, ID_FASCIA)
    c.ao[sy, sx] = np.where(j, 0.70, 1.0)
    c.height[sy, sx] = np.where(j, SEAM_H, 0.0)
    c.paint(x0, x1, y0 + h - 3.0, hi, ID_FASCIA, 1.10, 1.0, height=0.015)
    c.paint(x0, x1, lo, y0 + 2.0, ID_FASCIA, 0.92, 0.95, height=0.012)


def paint_bands(c):
    for y0, h in FAS_BANDS.values():
        fascia(c, 0, ATLAS, y0, m(h))
    y0, y1 = KERB_Y0, KERB_Y0 + m(KERB_H)
    c.paint(0, ATLAS, y0 - PAD, y1 + PAD, ID_KERB, 1.0, 1.0, height=0.0)
    c.paint(0, ATLAS, y1 - 2.6, y1 + PAD, ID_STEEL, 1.0, 1.0, height=0.004)
    for k in range(8):
        c.mul(k * 128.0, k * 128.0 + 1.0, y0 - PAD, y1 + PAD, 0.72, ao=0.7)
    c.paint(0, ATLAS, METAL_Y0 - PAD, METAL_Y0 + METAL_PX + PAD, ID_FASCIA, 1.0, 1.0, height=0.0)


# =============================================================== openings
def fill(c, name, mid, shade=1.0, ao=1.0, height=0.0):
    x, y, w, h = R[name]
    c.paint(x - PAD, x + w + PAD, y - PAD, y + h + PAD, mid, shade, ao, height=height)
    return x, y, w, h


def pane(c, a0, a1, b0, b1, shade_px=4.0):
    c.paint(a0, a1, b0, b1, ID_GLASS, 1.0, 1.0, height=0.0)
    c.mul(a0, a1, b1 - shade_px, b1, 0.9, ao=0.82)


def shelves(c, x0, x1, y, rs, rows=(0.10, 0.52, 0.94)):
    """Goods on shelves behind a pane, blocks of muted colour."""
    for z in rows:
        b = y + m(z)
        c.paint(x0 + 3, x1 - 3, b - 1.5, b, ID_SHELF, 0.8, 1.0)
        x = x0 + 4
        while x < x1 - 9:
            w = rs.uniform(4.0, 9.0)
            n = rs.randint(1, 4)
            mid, h = GOODS[rs.randint(4)], m(rs.uniform(0.16, 0.30))
            for _ in range(n):
                if x + w > x1 - 4:
                    break
                c.paint(x, x + w - 0.8, b, b + h, mid, rs.uniform(0.75, 1.0), 1.0)
                x += w
            x += rs.uniform(0.5, 4.0)


def poster(c, x, y, w, h, mid):
    """A paper on the glass: a block of colour under a pale heading."""
    c.paint(x, x + w, y, y + h, ID_PAPER, 1.12, 1.0)
    c.paint(x + 2, x + w - 2, y + 0.14 * h, y + 0.66 * h, mid, 1.05, 1.0)
    c.paint(x + 3, x + w - 3, y + 0.76 * h, y + 0.90 * h, mid, 0.72, 1.0)


def paint_front(c):
    """The shop front from its left end: shelves of goods in the first three
    lights, the cafe with its pendant lamps in the last three, a strip light
    along every light's head, papers on the glass."""
    x, y, w, h = fill(c, "front", ID_FRAME, height=FRAME_H)
    rs = np.random.RandomState(5)
    foot, top, t = y + m(GLASS_FOOT + 0.07), y + h - m(0.07), 3.6
    zs = y + m(GLASS_FOOT)
    for k, (a, b) in enumerate(CUTS):
        x0 = x + m(a) + (4.5 if a == 0.0 else t)
        x1 = x + m(b) - (4.5 if k == len(CUTS) - 1 else t)
        pane(c, x0, x1, foot, top)
        c.paint(x0 + 4, x1 - 4, top - 13, top - 9, ID_TUBE, 1.12, 1.0)
        if k < 3:
            shelves(c, x0, x1, zs, rs)
        else:
            # the counter, its cups and bread under the lamps
            c.paint(x0, x1, zs + m(0.12), zs + m(0.72), ID_PAPER, 0.62, 1.0)
            for j in range(1, 4):
                q = x0 + j * (x1 - x0) / 4
                c.paint(q - 0.5, q + 0.5, zs + m(0.12), zs + m(0.68), ID_SHELF, 0.9, 1.0)
            c.paint(x0, x1, zs + m(0.72), zs + m(0.76), ID_SHELF, 0.8, 1.0)
            q = x0 + 6
            while q < x1 - 14:
                wide, mid = rs.uniform(5.0, 13.0), (ID_PAPER, ID_G1, ID_G3, ID_G4)[rs.randint(4)]
                c.paint(q, q + wide, zs + m(0.76), zs + m(0.76 + rs.uniform(0.09, 0.24)), mid, 0.9, 1.0)
                q += wide + rs.uniform(3.0, 10.0)
            for q in (0.30, 0.72):
                cx, cy = x0 + q * (x1 - x0), y + m(1.93)
                c.paint(cx - 0.5, cx + 0.5, cy, top - 14, ID_SHELF, 0.7, 1.0)
                c.disc(cx, cy, 9.0, ID_LAMP, 1.0, 1.0)
                c.paint(cx - 10, cx + 10, cy - 10, cy - 3.0, ID_GLASS, 1.0, 1.0)
    for a, z, pw, ph, mid in ((0.22, 1.40, 0.62, 0.86, ID_G1), (1.47, 1.26, 0.56, 0.74, ID_G2),
                              (3.83, 1.18, 0.60, 0.80, ID_G4), (6.72, 1.30, 0.50, 0.70, ID_G3)):
        poster(c, x + m(a), y + m(z), m(pw), m(ph), mid)
    # paper banners across the shop's glass, up under the strip lights
    for a, wide, mid in ((1.33, 0.86, ID_G1), (3.86, 0.96, ID_G2)):
        c.paint(x + m(a), x + m(a + wide), y + m(2.07), y + m(2.31), ID_PAPER, 1.1, 1.0)
        c.paint(x + m(a) + 2, x + m(a + wide) - 2, y + m(2.12), y + m(2.26), mid, 1.0, 1.0)
    # the entrance: a glazed leaf in its frame, a light over the transom rail
    d0, d1 = x + m(DOOR_S), x + m(DOOR_S + DOOR_FRAME)
    c.paint(d0, d1, y - PAD, y + h + PAD, ID_FRAME, 1.0, 1.0, height=FRAME_H)
    pane(c, d0 + 6.4, d1 - 6.4, y + m(LEAF[1]) + 4.5, top)
    c.paint(d0 + 10, d1 - 10, top - 13, top - 9, ID_TUBE, 1.12, 1.0)
    a0, a1, b1 = d0 + m(0.10), d1 - m(0.10), y + m(LEAF[1])
    c.paint(a0 - 1, a1 + 1, y - PAD, b1 + 1, ID_FRAME, 0.62, 0.6, height=0.0)
    c.paint(a0, a1, y - PAD, b1, ID_FRAME, 1.04, 1.0, height=0.045)
    pane(c, a0 + 5.5, a1 - 5.5, y + m(0.26), b1 - 5.5)
    c.paint(a0 + 3, a1 - 3, y + m(0.03), y + m(0.20), ID_HANDLE, 0.72, 0.95, height=0.045)
    c.paint(a0 + 4, a1 - 4, y + m(1.02), y + m(1.08), ID_HANDLE, 1.0, 0.9, height=0.07)
    c.paint(a0 + 20, a0 + 38, y + m(1.38), y + m(1.70), ID_PAPER, 1.05, 1.0)


def paint_wash(c):
    """The sectional door: five sections, a row of lights in the middle one."""
    x, y, w, h = fill(c, "wash", ID_DOOR)
    sec = h / 5.0
    for k in range(5):
        c.bevel(x, x + w, y + k * sec, y + (k + 1) * sec, 0.012, 1.5, axes="y")
        c.mul(x, x + w, y + k * sec - 0.6, y + k * sec + 0.7, 0.62, ao=0.62)
        for j in range(3 if k != 2 else 0):
            c.mul(x + 4, x + w - 4, y + (k + 0.25 * (j + 1)) * sec, y + (k + 0.25 * (j + 1)) * sec + 0.6,
                  0.90)
    n, gap = 4, 8.0
    lw = (w - (n + 1) * gap) / n
    for k in range(n):
        a = x + gap + k * (lw + gap)
        c.paint(a - 2, a + lw + 2, y + 2 * sec + 5, y + 3 * sec - 5, ID_RUBBER, 1.6, 0.9, height=0.02)
        pane(c, a, a + lw, y + 2 * sec + 7, y + 3 * sec - 7, 2.0)
    c.paint(x - PAD, x + w + PAD, y - PAD, y + 3, ID_RUBBER, 1.0, 0.8, height=0.0)
    c.paint(x + w / 2 - 7, x + w / 2 + 7, y + sec + 12, y + sec + 15, ID_HANDLE, 1.0, 0.9, height=0.03)


def paint_service(c):
    x, y, w, h = fill(c, "service", ID_FRAME, 0.92, 0.95, height=0.02)
    f = m((SERVICE[0] - LEAF[0]) / 2.0)
    c.paint(x + f - 1, x + w - f + 1, y - PAD, y + m(LEAF[1]) + 1, ID_DOOR, 0.6, 0.65, height=0.0)
    c.paint(x + f, x + w - f, y - PAD, y + m(LEAF[1]), ID_DOOR, 1.0, 1.0, height=0.01)
    c.paint(x + f + 3, x + w - f - 3, y + 2, y + 15, ID_HANDLE, 0.72, 0.95, height=0.012)
    c.paint(x + 9, x + 12, y + m(0.96), y + m(1.12), ID_HANDLE, 1.0, 0.9, height=0.04)


def paint_window(c):
    x, y, w, h = fill(c, "window", ID_FRAME, height=FRAME_H)
    c.paint(x - PAD, x + w + PAD, y - PAD, y + 2.5, ID_GALV, 1.0, 0.95, height=0.045)
    xm = x + w / 2.0
    pane(c, x + 4, xm - 3.6, y + 6, y + h - 4)
    pane(c, xm + 3.6, x + w - 4, y + 6, y + h - 4)


def paint_far_side(c):
    """The hall's long side at FAR_PPM for LOD3: base, brick, three windows,
    the dark band. The joints are averaged into the brick's shade."""
    x, y, w, h = fill(c, "far_side", ID_BRICK, 0.985, 0.98)
    f = FAR_PPM
    c.paint(x - PAD, x + w + PAD, y - PAD, y + Z_BASE * f, ID_BASE)
    c.paint(x - PAD, x + w + PAD, y + HALL_BAND * f, y + h + PAD, ID_FASCIA)
    for s in HALL_WINDOWS:
        a = x + s * f
        x0, x1 = a - WINDOW[0] / 2 * f, a + WINDOW[0] / 2 * f
        y0, y1 = y + WINDOW_SILL * f, y + (WINDOW_SILL + WINDOW[1]) * f
        c.paint(x0, x1, y0, y1, ID_FRAME)
        pane(c, x0 + 1.0, a - 0.6, y0 + 1.2, y1 - 1.0, 0.5)
        pane(c, a + 0.6, x1 - 1.0, y0 + 1.2, y1 - 1.0, 0.5)


HALL_WINDOWS = (2.0, 5.0, 8.0)  # along the hall's long outer side


# ================================================================== signs
def paint_signs(c):
    for k, (word, cap, wt, track, wide, high) in SIGNS.items():
        x, y, w, h = R["sign_" + k]
        fascia(c, x - PAD, x + w + PAD, y, h, s0=1.0)
        cap, wt = m(cap), m(wt)
        rect = (x + 0.8, y - 0.8, w, h)
        lettering.centred_text(c, word, rect, cap, wt + 1.2, None, track, ao=0.70)
        lettering.centred_text(c, word, (x, y, w, h), cap, wt, ID_LETTER, track, shade=1.0,
                               ao=1.0, height=LETTER_H)
    # a pump's sign bar: a pale lit face between dark rails, the same both ways
    x, y, w, h = fill(c, "bar", ID_BARTRIM)
    c.paint(x + 3, x + w - 3, y + 3.2, y + h - 3.2, ID_BAR, 1.0, 1.0, height=0.006)


# ================================================================= canopy
def paint_soffit(c):
    """Half the soffit: ribbed sheet, the beam over the columns, the lights."""
    x, y, w, h = fill(c, "soffit", ID_SOFFIT)
    q = SOF_PPM
    sy, sx, Y, X = c.field(x - PAD, x + w + PAD, y - PAD, y + h + PAD)
    t = ((X - x) / q / RIB) % 1.0
    prof = np.clip((np.abs(t - 0.5) - 0.16) / 0.12, 0.0, 1.0)
    c.height[sy, sx] = RIB_H * prof * (PPM / q) * 0.5
    c.shade[sy, sx] = 0.84 + 0.18 * prof
    c.ao[sy, sx] = 0.76 + 0.24 * prof
    b = y + COL_V * q
    c.paint(x - PAD, x + w + PAD, b - 5, b + 5, ID_SOFFIT, 0.90, 0.95, height=0.03)
    for s in (-5, 4):
        c.mul(x - PAD, x + w + PAD, b + s, b + s + 1, 0.7, ao=0.7)
    for u in COL_U:
        c.mul(x + u * q - 8, x + u * q + 8, b - 5, b + 5, 0.86, ao=0.75)
    lw, lh = LIGHT[0] * q / 2, LIGHT[1] * q / 2
    for u, v in LIGHTS:
        cx, cy = x + u * q, y + v * q
        c.paint(cx - lw - 1.5, cx + lw + 1.5, cy - lh - 1.5, cy + lh + 1.5, ID_STEEL, 0.9, 0.9,
                height=0.03)
        c.paint(cx - lw, cx + lw, cy - lh, cy + lh, ID_LENS, 1.0, 1.0, height=0.03)
    c.mul(x - PAD, x + w + PAD, y - PAD, y + 3, 0.86, ao=0.8)


def felt(c, name, ppm, across=False):
    """Bitumen felt in one-metre sheets; returns the field in metres."""
    x, y, w, h = fill(c, name, ID_FELT)
    sy, sx, Y, X = c.field(x - PAD, x + w + PAD, y - PAD, y + h + PAD)
    u, v = (X - x) / ppm, (Y - y) / ppm
    a, b = (u, v) if across else (v, u)
    row = np.floor(a).astype(np.int64)
    lap = ((a - row) < 0.08) | (((b + 2.7 * (row % 3)) % 7.0) < 0.08)
    c.mid[sy, sx] = np.where(lap, ID_LAP, ID_FELT)
    c.shade[sy, sx] = 1.0 + 0.09 * (atlas.hash_unit(row, 3) - 0.5)
    return sy, sx, u, v


def near(c, sy, sx, d, reach=0.35, deep=0.74):
    """Darken the felt toward what stands on it, *d* metres away."""
    c.shade[sy, sx] *= deep + (1.0 - deep) * np.clip(d / reach, 0.0, 1.0)


# the roofs' furniture, plan rects in each tray's own metres (from its
# front-left corner): build.py checks them against its solids
SHOP_FEET = {"chimney": (3.00, 3.80, 5.40, 6.20), "vent": (7.40, 8.20, 5.60, 6.30)}
HALL_FEET = {"vent": (2.60, 3.40, 6.00, 6.70)}
SHOP_DRAINS = ((2.0, 3.0), (8.6, 3.0))
HALL_DRAINS = ((3.0, 2.6),)
EDGE = 0.25                     # the parapets' and the canopy's rim


def drain(c, name, ppm, u, v):
    x, y, _w, _h = R[name]
    c.disc(x + u * ppm, y + v * ppm, 0.30 * ppm, ID_LAP, 0.90, 0.85)
    c.disc(x + u * ppm, y + v * ppm, 0.12 * ppm, ID_DARK, 1.0, 0.6)


def paint_roofs(c):
    for name, tray, feet, drains in (("shop_top", SHOP_TRAY, SHOP_FEET, SHOP_DRAINS),
                                     ("hall_top", HALL_TRAY, HALL_FEET, HALL_DRAINS)):
        sy, sx, u, v = felt(c, name, ROOF_PPM, across=name == "hall_top")
        e = np.minimum(tray[0] - u, np.minimum(v, tray[1] - v))
        near(c, sy, sx, np.minimum(e - EDGE, u - (EDGE if name == "hall_top" else 0.0)))
        for a0, a1, b0, b1 in feet.values():
            near(c, sy, sx, np.maximum(np.maximum(a0 - u, u - a1), np.maximum(b0 - v, v - b1)))
        for q in drains:
            drain(c, name, ROOF_PPM, *q)
    # half the canopy: sheets falling to a sheet-lined gutter down its middle
    sy, sx, u, v = felt(c, "can_top", CAN_PPM, across=True)
    e = np.minimum(np.minimum(u, CANOPY[0] - u), v)
    near(c, sy, sx, e - EDGE)
    mid = CANOPY[1] / 2.0
    g = mid - v < 0.28
    c.mid[sy, sx] = np.where(g, ID_GUTTER, c.mid[sy, sx])
    c.shade[sy, sx] = np.where(g, 0.86, c.shade[sy, sx])
    c.shade[sy, sx] *= np.where(np.abs(mid - v - 0.28) < 0.05, 0.70, 1.0)
    for a in COL_U:
        drain(c, "can_top", CAN_PPM, a, mid)


# ================================================== pumps and what stands out
def paint_pump(c):
    """A generic two-sided pump: a steel cabinet, a nozzle in its holster at
    each end, a dark head with a blank display. No prices, no name."""
    x, y, w, h = fill(c, "pump_f", ID_PUMP)
    q = PUMP_PPM
    c.paint(x - PAD, x + w + PAD, y - PAD, y + 0.10 * q, ID_RUBBER, 1.1, 0.8)
    for s in (0.0, 1.0):                    # the end posts beside the panel
        a = x + 0.17 * q if s == 0.0 else x + w - 0.17 * q
        c.mul(a - 0.6, a + 0.6, y + 0.10 * q, y + 1.10 * q, 0.62, ao=0.65)
    c.paint(x + 0.21 * q, x + w - 0.21 * q, y + 0.18 * q, y + 0.80 * q, ID_PUMP, 0.95, 1.0, height=0.004)
    c.mul(x + 0.21 * q, x + w - 0.21 * q, y + 0.48 * q, y + 0.49 * q, 0.75, ao=0.8)
    c.paint(x + 0.24 * q, x + w - 0.24 * q, y + 0.88 * q, y + 1.02 * q, ID_CASE, 1.05, 1.0, height=0.004)
    c.paint(x - PAD, x + w + PAD, y + 1.10 * q, y + 1.15 * q, ID_RUBBER, 1.2, 0.7, height=0.0)
    c.paint(x - PAD, x + w + PAD, y + 1.15 * q, y + h + PAD, ID_PHEAD, 1.0, 1.0, height=0.01)
    c.paint(x + 0.10 * q, x + w - 0.10 * q, y + 1.23 * q, y + 1.56 * q, ID_CASE, 0.95, 1.0, height=0.015)
    for z in (1.27, 1.42):
        c.paint(x + 0.16 * q, x + w - 0.30 * q, y + z * q, y + (z + 0.10) * q, ID_DARK, 1.2, 0.8,
                height=0.005)
        c.paint(x + w - 0.25 * q, x + w - 0.16 * q, y + (z + 0.02) * q, y + (z + 0.08) * q, ID_DARK,
                1.8, 0.9, height=0.012)
    # the end: a holster with its nozzle over the cabinet's louvres
    x, y, w, h = fill(c, "pump_s", ID_PUMP)
    c.paint(x - PAD, x + w + PAD, y - PAD, y + 0.10 * q, ID_RUBBER, 1.1, 0.8)
    for k in range(5):
        z = 0.24 + 0.05 * k
        c.paint(x + 0.18 * q, x + w - 0.18 * q, y + z * q, y + (z + 0.02) * q, ID_DARK, 1.2, 0.7)
    c.paint(x + 0.20 * q, x + w - 0.20 * q, y + 0.68 * q, y + 1.06 * q, ID_DARK, 1.2, 0.7)
    c.stroke((x + 0.30 * q, y + 0.74 * q), (x + 0.30 * q, y + 1.00 * q), 5.0, ID_RUBBER, 1.7, 0.9,
             height=0.03)
    c.stroke((x + 0.30 * q, y + 0.99 * q), (x + 0.36 * q, y + 0.88 * q), 3.0, ID_HANDLE, 1.0, 0.9,
             height=0.04)
    c.paint(x - PAD, x + w + PAD, y + 1.10 * q, y + 1.15 * q, ID_RUBBER, 1.2, 0.7)
    c.paint(x - PAD, x + w + PAD, y + 1.15 * q, y + h + PAD, ID_PHEAD, 0.97, 1.0, height=0.01)


# along an island from its left end: pumps' and columns' centres, the bin's
ISL_PUMPS, ISL_COLS, ISL_BIN = (1.4, 6.6), (0.4, 7.6), 4.0


def paint_island(c):
    x, y, w, h = fill(c, "island", ID_KERB)
    q = ISL_PPM
    e = 0.05 * q
    for a0, a1, b0, b1 in ((x - PAD, x + w + PAD, y - PAD, y + e), (x - PAD, x + w + PAD, y + h - e, y + h + PAD),
                           (x - PAD, x + e, y, y + h), (x + w - e, x + w + PAD, y, y + h)):
        c.paint(a0, a1, b0, b1, ID_STEEL, 1.0, 1.0, height=0.004)
    for k in range(1, 4):
        c.mul(x + k * w / 4 - 0.5, x + k * w / 4 + 0.5, y, y + h, 0.72, ao=0.75)
    sy, sx, Y, X = c.field(x, x + w, y, y + h)
    u, v = (X - x) / q, np.abs((Y - y) / q - ISLAND[1] / 2.0)
    for cx, hw, hd in [(p, PUMP[0] / 2, 0.25) for p in ISL_PUMPS] + \
            [(p, 0.125, 0.125) for p in ISL_COLS] + [(ISL_BIN, 0.2, 0.2)]:
        near(c, sy, sx, np.maximum(np.abs(u - cx) - hw, v - hd), 0.25, 0.62)


def paint_things(c):
    # the gas cage: bottles behind steel mesh, all opaque
    x, y, w, h = fill(c, "cage", ID_DARK, 1.25, 0.6)
    for row in (0.06, 0.78):
        for k in range(4):
            cx, b = x + m(0.18 + 0.28 * k), y + m(row)
            c.paint(cx - 7, cx + 7, b, b + m(0.50), ID_BOTTLE, 0.82, 0.75, height=0.0)
            c.paint(cx - 4, cx + 4, b + m(0.50), b + m(0.58), ID_BOTTLE, 0.62, 0.7)
    sy, sx, Y, X = c.field(x, x + w, y, y + h)
    wire = (((X - x) % 5.0) < 0.9) | (((Y - y) % 5.0) < 0.9)
    c.mid[sy, sx] = np.where(wire, ID_STEEL, c.mid[sy, sx])
    c.shade[sy, sx] = np.where(wire, 1.05, c.shade[sy, sx])
    c.height[sy, sx] = np.where(wire, 0.004, 0.0)
    for a0, a1, b0, b1 in ((x - PAD, x + w + PAD, y - PAD, y + 4), (x - PAD, x + w + PAD, y + h - 4, y + h + PAD),
                           (x - PAD, x + 3, y, y + h), (x + w - 3, x + w + PAD, y, y + h),
                           (x + w / 2 - 1.5, x + w / 2 + 1.5, y, y + h), (x, x + w, y + h / 2 - 1.5, y + h / 2 + 1.5)):
        c.paint(a0, a1, b0, b1, ID_STEEL, 1.0, 1.0, height=0.02)
    # the air and water cabinet: a gauge, two coiled hoses
    x, y, w, h = fill(c, "cabinet", ID_CASE)
    c.paint(x - PAD, x + w + PAD, y - PAD, y + 5, ID_RUBBER, 1.2, 0.8)
    c.paint(x - PAD, x + w + PAD, y + h - 14, y + h + PAD, ID_PHEAD, 1.0, 1.0, height=0.005)
    c.disc(x + w / 2, y + h - 24, 5.0, ID_DARK, 1.0, 0.8)
    c.disc(x + w / 2, y + h - 24, 3.8, ID_CASE, 1.1, 1.0)
    for cy in (17.0, 37.0):
        for r in (8.0, 5.4):
            c.disc(x + w / 2, y + cy, r, ID_RUBBER, 1.2, 0.75, inner=r - 1.7, height=0.03)
    x, y, w, h = fill(c, "bin", ID_BIN)
    c.paint(x - PAD, x + w + PAD, y + h - 16, y + h - 7, ID_DARK, 0.8, 0.6)
    c.paint(x - PAD, x + w + PAD, y + h - 6, y + h + PAD, ID_BIN, 1.3, 1.0, height=0.01)
    c.paint(x + 4, x + w - 4, y + 10, y + 32, ID_BIN, 1.18, 1.0, height=0.004)
    x, y, w, h = fill(c, "vent", ID_GALV)
    sy, sx, Y, X = c.field(x + 4, x + w - 4, y + 12, y + h - 5)
    t = ((Y - y) / 5.0) % 1.0
    c.mid[sy, sx] = np.where(t > 0.4, ID_GALV, ID_DARK)
    c.shade[sy, sx] = np.where(t > 0.4, 0.8 + 0.25 * t, 1.0)


def paint_patches(c):
    atlas.paint_patches(c, PATCHES, {
        "blank": (ID_BLANK, 1.0, 1.0), "frame": (ID_FRAME, 0.95, 0.85),
        "cope": (ID_FASCIA, 1.12, 1.0), "upstand": (ID_LAP, 0.95, 0.85),
        "soffit": (ID_SOFFIT, 0.86, 0.70), "sill": (ID_GALV, 1.0, 0.92),
        "column": (ID_COLUMN, 1.0, 1.0), "pump": (ID_PUMP, 1.0, 1.0),
        "pump_top": (ID_PHEAD, 1.08, 1.0), "galv": (ID_GALV, 1.0, 1.0),
        "dark": (ID_DARK, 1.0, 0.8), "soot": (ID_SOOT, 1.0, 0.5), "rim": (ID_KERB, 0.95, 1.0),
        "steel": (ID_STEEL, 1.0, 1.0), "felt": (ID_FELT, 1.0, 1.0),
        "bar": (ID_BARTRIM, 1.0, 1.0), "hose": (ID_RUBBER, 1.0, 1.0),
        "conc": (ID_KERB, 1.0, 1.0), "door": (ID_FRAME, 0.85, 0.75),
        "bin_top": (ID_BIN, 1.2, 1.0)})


# ================================================================= checks
def check_regions():
    bad = atlas.region_problems(R, ATLAS, bands_top=BANDS_TOP)
    for k, (word, cap, wt, track, wide, high) in SIGNS.items():
        got = lettering.text_width(word, cap, track, wt) + wt
        if got > wide - 0.4 or cap + wt > high - 0.12:
            bad.append("%s is %.2f m wide on a %.2f x %.2f m sign" % (word, got, wide, high))
        if abs(wide - round(wide)) > 1e-6:
            bad.append("the %s sign is off the fascia's joints" % k)
    if bad:
        raise ValueError("atlas layout: " + "; ".join(bad))


# ================================================================ weather
def weather(c):
    """Where the weather goes; scripts/weathering.py says what it looks like."""
    brick = (ID_BRICK, ID_BRICK2, ID_MORTAR)
    steel = (ID_FASCIA, ID_SEAM, ID_DOOR, ID_HANDLE, ID_GALV, ID_COLUMN, ID_SOFFIT, ID_FELT,
             ID_LAP, ID_GUTTER, ID_PUMP, ID_PHEAD, ID_STEEL, ID_CASE, ID_BARTRIM)
    w = weathering.Weather(c, clean=(ID_GLASS, ID_LETTER, ID_LENS, ID_BAR) + ROOM, steel=steel)
    w.grime()
    w.fade((ID_FASCIA, ID_DOOR, ID_PHEAD, ID_FRAME), amount=0.07)
    w.wash(brick)
    base = WALL_Y0 + Z_BASE * PPM
    w.plinth(0, ATLAS, WALL_Y0, base, (ID_BASE,))
    w.splash(0, ATLAS, base, WALL_Y0 + WALL_PX, brick, amount=0.16)
    w.shelter(0, ATLAS, WALL_Y0 + m(2.3), WALL_Y0 + m(2.8), brick, amount=0.08,
              top=WALL_Y0 + WALL_PX + PAD)
    for y0, h in FAS_BANDS.values():
        w.runs(0, ATLAS, y0, y0 + m(h), (ID_FASCIA, ID_SEAM), 0.12, fall=16.0)
    w.add("D", 0, ATLAS, KERB_Y0 - PAD, KERB_Y0 + 12, lambda Y, X, nz: 0.14 + 0.18 * nz("blotch"),
          (ID_KERB, ID_STEEL))

    def rect(name):
        x, y, rw, rh = R[name]
        return x, x + rw, y, y + rh
    x0, x1, y0, y1 = rect("wash")
    w.splash(x0, x1, y0, y1, (ID_DOOR,), amount=0.24, fall=0.35)
    x0, x1, y0, y1 = rect("service")
    w.door(x0, x1, y0, y1, (ID_DOOR,), handle=(x0 + 10, y0 + m(1.05)))
    x0, x1, y0, y1 = rect("front")
    w.splash(x0, x1, y0, y1, (ID_FRAME,), amount=0.10)
    for n in ("can_top", "shop_top", "hall_top"):
        x0, x1, y0, y1 = rect(n)
        w.add("D", x0 - PAD, x1 + PAD, y0 - PAD, y1 + PAD,
              lambda Y, X, nz: 0.05 + 0.13 * nz("blotch"), (ID_FELT, ID_LAP, ID_GUTTER))
    x0, x1, y0, y1 = rect("can_top")
    for u in COL_U:
        w.spot(x0 + u * CAN_PPM, y1, 16.0, (ID_FELT, ID_LAP, ID_GUTTER), amount=0.25)
    for n, ds in (("shop_top", SHOP_DRAINS), ("hall_top", HALL_DRAINS)):
        for u, v in ds:
            w.spot(R[n][0] + u * ROOF_PPM, R[n][1] + v * ROOF_PPM, 14.0, (ID_FELT, ID_LAP), amount=0.25)
    x0, x1, y0, y1 = rect("island")
    for u in ISL_PUMPS:
        w.spot(x0 + u * ISL_PPM, (y0 + y1) / 2, 26.0, (ID_KERB,), amount=0.30)
    for n in ("pump_f", "pump_s", "cabinet"):
        x0, x1, y0, y1 = rect(n)
        w.splash(x0, x1, y0, y1, (ID_PUMP, ID_CASE), amount=0.22, fall=0.25)
    for f in FLOORS.values():
        DF.weather(w, f, ID_FLOOR, bleed=PAD)
    return w


# ================================================================ painting
def paint(ss=atlas.SS):
    """Paint once: ids, shade, AO and height. Colour comes later, per variant."""
    check_regions()
    c = atlas.Canvas(ATLAS, ss, PPM)
    paint_wall(c)
    paint_bands(c)
    c.check_bands(BAND_IDS)
    paint_front(c)
    paint_wash(c)
    paint_service(c)
    paint_window(c)
    paint_far_side(c)
    paint_signs(c)
    paint_soffit(c)
    paint_roofs(c)
    paint_pump(c)
    paint_island(c)
    paint_things(c)
    for f in FLOORS.values():
        DF.paint(c, f, ID_FLOOR, bleed=PAD)
    paint_patches(c)

    plain = ~np.isin(c.mid, ROOM + (ID_GLASS, ID_LENS, ID_LETTER))
    c.shade[plain] *= (1.0 + 0.015 * atlas.noise(c, 3, 40.0) + 0.010 * atlas.noise(c, 4, 8.0))[plain]
    pores = atlas.noise(c, 9, 0.8)
    cast = np.isin(c.mid, (ID_BASE, ID_KERB))
    c.shade[cast] *= 1.0 + 0.05 * pores[cast]
    c.height[cast] += 0.0004 * pores[cast]
    roof = np.isin(c.mid, (ID_FELT, ID_LAP))
    c.shade[roof] *= 1.0 + 0.05 * atlas.noise(c, 6, 4.0)[roof]
    DF.grain(c, ID_FLOOR, pores)
    weather(c)
    c.pad()
    return c


def lut(variant):
    t = np.zeros((256, 3), np.float32)
    for table in (FIXED, VARIANTS[variant]):
        for i, col in table.items():
            t[i] = col
    return t


def export(out_dir, ss=atlas.SS):
    """The glazing in the emission map is neutral grey, each pane the lit
    room behind it; letters, lights, sign bars and what stands in the room
    share the mask in their own warm or cool colours."""
    os.makedirs(out_dir, exist_ok=True)
    c = paint(ss)
    cav = atlas.cavity(c, radius_px=1.5, depth_m=0.012)
    c.weather.dust(cav, (ID_BRICK, ID_BRICK2, ID_MORTAR, ID_FASCIA), amount=0.12)
    rough = 0.04 * atlas.noise(c, 13, 20.0)
    path = os.path.join(out_dir, ASSET)
    glass = atlas.coverage(c, ID_GLASS)
    flat = (ID_GLASS, ID_LENS) + ROOM
    written = [atlas.save(atlas.orm(c, SURFACE, rough, 0.5 * cav), path + "_orm.png"),
               atlas.save(atlas.normal_map(c, flat_ids=flat), path + "_normal.png"),
               atlas.save(glazing.night_rooms(glass > 0, atlas.emission_colours(c, EMIT)),
                          path + "_emission.png")]
    for v in VARIANTS:
        rgb = glazing.rooms(glass >= 0.5, atlas.albedo(c, lut(v), grime=0.20 * cav))
        written.append(atlas.save(rgb, "%s_albedo_%s.png" % (path, v)))
    return written


if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    if len(sys.argv) > 1 and sys.argv[1] == "export":
        for p in export(os.path.join(here, "export")):
            print(p)
    else:
        print(__doc__)
