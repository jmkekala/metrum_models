# SPDX-License-Identifier: GPL-3.0-or-later

"""Albedo, ORM, normal and emission atlas for rivitalo_pulpetti_rappaus, and
the layout build.py maps into.

This describes one asset, so it lives beside build.py, and it is the single
source of the numbers the two share: levels, opening sizes, elevations and
region rects. Importing it defines those only; paint() does the painting on a
scripts/atlas.py canvas.

    python3 facade_atlas.py export      # writes every map into ./export

One 1024 sheet at 64 px/m. The render is two full-width bands whose V is
height from the ground, so the splash at the wall's foot is real; the runs
under a window's sill cannot live in a band, so each street and gable window
carries an APRON of render with it, half a metre of wall under the sill.

    y    4 ..  196   GROUND   render, 0.15 to 3.15 m; tiles in U
    y  204 ..  412   UPPER    render, 3.15 to 6.40 m, mirrored above; tiles in U
    y  420 ..  480   LINING   the balconies' upright boards, V stretched; tiles in U
    y  488 ..  664   unique   the block's boards, doors, glazing, windows
    y  672 ..  760   SLAT     upright slats, 11 of 0.125 m; U runs along them
    y  768 ..  820   ROOF     standing seam sheet, V stretched up the slope
    y  828 ..  844   FASCIA   the street eave's fascia with its gutter
    y  852 ..  868   VERGE    the yard edge's fascia and the rakes
    y  876 ..  888   CONC     plinth, landing and terrace edges
    y  896 ..  998   far      painted elevations for LOD3; the balconies' window
                              and rail beside them
    y 1008 .. 1016   patches

GROUND, UPPER, LINING, SLAT, ROOF, FASCIA, VERGE and CONC tile in U.
"""

import os
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                "..", "..", "..", "scripts"))
import atlas  # noqa: E402
import glazing  # noqa: E402
import weathering  # noqa: E402

ASSET = "rivitalo_pulpetti_rappaus"
ATLAS = 1024
PPM = 64.0

# ----------------------------------------------------------------- levels
UNITS, UNIT_W = 4, 7.5
Z_FLOOR = 0.15               # ground floor, plinth top, landings and terraces
Z_UPPER = 3.15               # upper floor and balconies

# --------------------------------------------------------------- openings
# kind -> (width, height, frame at the sides, below, above), metres. The slim
# dark frame is painted on the recessed plane.
F = 0.0625
OPENINGS = {
    "door_front": (1.00, 2.10, F, 0.0, F),
    "door_store": (0.90, 2.10, F, 0.0, F),
    "glaz_a": (2.875, 2.1375, F, 0.0, F),       # 3.0 x 2.2, the yard's
    "glaz_b": (2.875, 2.1375, F, 0.0, F),       # the balcony's: another room
    "street": (1.675, 1.375, F, F, F),          # 1.8 x 1.5
    "up": (1.475, 1.375, F, F, F),              # 1.6 x 1.5
    "slit": (0.475, 1.375, F, F, F),            # 0.6 x 1.5
    "yard": (1.275, 1.275, F, F, F),            # 1.4 x 1.4
}
REVEAL = 0.14                # wall face to frame and glass
APRON = 0.50                 # the render each of these brings under its sill
APRONS = ("street", "up", "slit")
LEAF = (0.95, 2.10)          # the glazed sets' door leaf, at their left end

# ---------------------------------------------------------------- regions
GROUND_Y0, GROUND_H = 4.0, 192.0
UPPER_Y0, UPPER_H = 204.0, 208.0
Z_FOLD = Z_UPPER + UPPER_H / PPM                          # 6.40: UPPER runs back down above it
LINING_Y0, LINING_H = 420.0, 60.0
LINING_PX = 8.0                                           # 125 mm boards
UY = 488.0                                                # the unique row
BOARD_PX = 6.0                                            # 94 mm upright boards
BLOCK_H = 2.72
BLOCK = (4.0, UY, 20 * BOARD_PX, BLOCK_H * PPM)           # 1.875 m of the block
ITEM_ORIGIN = {}
_x = BLOCK[0] + BLOCK[2] + 8.0
for _k in ("door_front", "door_store", "glaz_a", "glaz_b", "street", "up", "slit"):
    # an apron's foot is at UY, its opening above it
    ITEM_ORIGIN[_k] = (_x, UY + (APRON * PPM if _k in APRONS else 0.0))
    _x += float(np.ceil((OPENINGS[_k][0] + 2.0 * OPENINGS[_k][2]) * PPM)) + 8.0

SLAT_Y0, SLAT, SLATS = 672.0, 0.125, 11
SLAT_H = SLAT * SLATS                                     # 1.375 m, 88 px
ROOF_Y0, ROOF_H = 768.0, 52.0
ROOF_IN = 6.0                # the sheet keeps this far inside its band: the slats are next to it
FASC_Y0, FASC_H = 828.0, 16.0                             # 0.25 m
GUTTER_PX = 9.0
PIPE_STRIP = (FASC_Y0 + FASC_H - 1 - GUTTER_PX / 2.0 - 2.5,
              FASC_Y0 + FASC_H - 1 - GUTTER_PX / 2.0 + 2.5)
VERGE_Y0 = 852.0
CONC_Y0, CONC_H = 876.0, 12.0

# ------------------------------------------------ the balcony frame's places
FRAME_D = 2.00               # depth of the balconies and terraces
FIN, FIN_END = 0.15, 0.25    # half a party fin, and an end wall's whole one
HEAD_G, HEAD_U = 2.85, 6.15  # the niches' heads
RAIL_Z = (3.20, 4.20)
PANEL_S = (6.10, 7.35)       # the slatted panel, along each bay seen from the yard
PANEL_Z = (0.30, 6.30)

# ------------------------------------------------------------ far elevations
PPM3 = 13.0
FAR_Y = 896.0
FAR_H = {"front": 6.03, "rear": 7.43, "gable": 7.43, "back_g": HEAD_G - Z_FLOOR,
         "back_u": HEAD_U - Z_UPPER}
FAR_W = {"front": UNIT_W, "rear": UNIT_W, "gable": 11.2, "back_g": UNIT_W, "back_u": UNIT_W}
FAR = {}
_x = 4.0
for _k in ("front", "rear", "gable"):
    FAR[_k] = (_x, FAR_Y, FAR_W[_k] * PPM3, FAR_H[_k] * PPM3)
    _x += float(np.ceil(FAR[_k][2])) + 7.0
FAR["back_g"] = (_x, FAR_Y, UNIT_W * PPM3, FAR_H["back_g"] * PPM3)
FAR["back_u"] = (_x, FAR_Y + 45.0, UNIT_W * PPM3, FAR_H["back_u"] * PPM3)
_x += UNIT_W * PPM3 + 7.5
FAR_PPM = 32.0               # the block's front with its doors, for LOD3
BLOCK_W = 3.20
BLOCK_FAR = (_x, FAR_Y, BLOCK_W * FAR_PPM, BLOCK_H * FAR_PPM)
_x += float(np.ceil(BLOCK_FAR[2])) + 8.0
ITEM_ORIGIN["yard"] = (_x, FAR_Y)
_x += float(np.ceil((OPENINGS["yard"][0] + 2.0 * F) * PPM)) + 8.0
RAIL = (_x, FAR_Y, ATLAS - 5.0 - _x, 64.0)                # one bay's rail, end to end
RAIL_FIELDS = 6
PATCHES = {n: (8.0 + 16.0 * i, 1008.0, 8.0, 8.0) for i, n in enumerate(
    ("frame", "soffit", "reveal", "blank", "tread", "cap", "ceiling", "steel", "slat",
     "block", "rail_edge"))}

# ------------------------------------------------------------- elevations
# One dwelling's openings, (kind, s along the bay seen from outside, sill z).
DOOR_S, STORE_S = 3.84, 2.30                              # hard limit: see build.py
BLOCK_S = (1.40, 1.40 + BLOCK_W)
FRONT_UNIT = [("street", 6.00, 0.75), ("up", 6.00, 3.75), ("slit", 3.00, 3.75)]
BLOCK_ITEMS = [("door_store", STORE_S - BLOCK_S[0], Z_FLOOR),
               ("door_front", DOOR_S - BLOCK_S[0], Z_FLOOR)]
GLAZ_S = 2.30
BACK_UNIT = {"back_g": [("glaz_a", GLAZ_S, Z_FLOOR), ("yard", 5.05, 0.90)],
             "back_u": [("glaz_b", GLAZ_S, Z_UPPER), ("yard", 5.05, 3.90)]}
GABLE_ITEMS = [("up", 0.75), ("up", 3.75)]                # one a storey on each end
GABLE_S = 2.90                                            # from the street corner


def leaf_s():
    """The glazed set's door leaf, centre along the bay seen from the yard."""
    return GLAZ_S - OPENINGS["glaz_a"][0] / 2.0 + LEAF[0] / 2.0


def item_size_px(kind):
    w, h, cs, cb, ct = OPENINGS[kind]
    return (w + 2.0 * cs) * PPM, (h + cb + ct) * PPM


# ----------------------------------------------------------- material ids
(ID_RENDER, ID_FRAME, ID_GLASS, ID_CONC, ID_METAL, ID_ROOF, ID_DOOR, ID_BLOCK, ID_SLAT,
 ID_GAP, ID_CAP, ID_BLANK, ID_HANDLE, ID_RAIL, ID_LINING) = range(15)
# (roughness, metallic). Painted steel is dielectric: the paint is what the
# light sees. The rail's dark glass is rougher than a pane, so it takes no
# sharp sky and does not read as a window.
SURFACE = {
    ID_RENDER: (0.88, 0.0), ID_FRAME: (0.42, 0.0), ID_GLASS: (0.08, 0.0),
    ID_CONC: (0.90, 0.0), ID_METAL: (0.45, 0.0), ID_ROOF: (0.56, 0.0), ID_DOOR: (0.50, 0.0),
    ID_BLOCK: (0.78, 0.0), ID_SLAT: (0.76, 0.0), ID_GAP: (0.95, 0.0), ID_CAP: (0.55, 0.0),
    ID_BLANK: (0.95, 0.0), ID_HANDLE: (0.35, 0.80), ID_RAIL: (0.44, 0.0),
    ID_LINING: (0.74, 0.0),
}

# --------------------------------------------------------------- palettes
VARIANTS = {
    "white_render": {"render": (212, 208, 199), "block": (82, 63, 51), "slat": (112, 74, 60),
                     "lining": (152, 130, 104), "door": (146, 112, 78), "roof": (62, 64, 67)},
    "warm_grey_render": {"render": (165, 158, 148), "block": (150, 120, 88),
                         "slat": (146, 115, 83), "lining": (160, 134, 104),
                         "door": (84, 88, 90), "roof": (58, 59, 61)},
    "sand_render": {"render": (198, 180, 149), "block": (58, 56, 54), "slat": (112, 78, 58),
                    "lining": (142, 117, 90), "door": (138, 100, 66), "roof": (56, 56, 57)},
    "green_grey_render": {"render": (166, 174, 160), "block": (106, 68, 55),
                          "slat": (112, 72, 58), "lining": (152, 131, 106),
                          "door": (76, 82, 80), "roof": (60, 62, 62)},
}
DEFAULT_VARIANT = "white_render"
LIT_FACTOR = (1.0, 0.88, 0.72)       # the previews' reference; the export's is zero
FIXED = {
    ID_FRAME: (68, 72, 75), ID_GLASS: glazing.BASE, ID_CONC: (142, 140, 134),
    ID_GAP: (50, 45, 41), ID_CAP: (66, 67, 69), ID_BLANK: (52, 52, 52),
    ID_HANDLE: (150, 146, 138), ID_RAIL: (70, 75, 77),
}

BAND_IDS = {
    "GROUND": ((GROUND_Y0 - 2, GROUND_Y0 + GROUND_H + 2), {ID_RENDER}),
    "UPPER": ((UPPER_Y0 - 2, UPPER_Y0 + UPPER_H + 2), {ID_RENDER}),
    "LINING": ((LINING_Y0 - 2, LINING_Y0 + LINING_H + 2), {ID_LINING}),
    "SLAT": ((SLAT_Y0 - 2, SLAT_Y0 + 90), {ID_SLAT, ID_GAP}),
    "ROOF": ((ROOF_Y0 - 2, ROOF_Y0 + ROOF_H + 2), {ID_ROOF}),
    "FASCIA": ((FASC_Y0 - 2, FASC_Y0 + FASC_H + 2), {ID_METAL}),
    "VERGE": ((VERGE_Y0 - 2, VERGE_Y0 + FASC_H + 2), {ID_METAL}),
    "CONC": ((CONC_Y0 - 2, CONC_Y0 + CONC_H + 2), {ID_CONC}),
}

# ----------------------------------------------------------------- relief
BOARD_H = 0.018      # the block's boards over their gaps
SLAT_T = 0.025       # a slat, proud of the dark gap behind it
SEAM_H = 0.025       # the roof sheet's standing seams
SASH_H = 0.012       # frames, proud of the glass
SILL_H = 0.025       # the sheet sill's drip edge over the render
GUTTER_R = 0.060


def m(v):
    """Metres -> pixels."""
    return v * PPM


def regions():
    """Every region that is not a full-width band, for the overlap check."""
    r = {"block": BLOCK, "block_far": BLOCK_FAR, "rail": RAIL}
    for k in OPENINGS:
        (x, y), (w, h) = ITEM_ORIGIN[k], item_size_px(k)
        a = APRON * PPM if k in APRONS else 0.0
        r[k] = (x, y - a, w, h + a)
    r.update({"far_" + k: p for k, p in FAR.items()})
    r.update({"patch_" + k: p for k, p in PATCHES.items()})
    return r


def check_regions():
    bad = atlas.region_problems(regions(), ATLAS)
    for name, (x, y, w, h) in regions().items():
        for band, ((r0, r1), _ids) in BAND_IDS.items():
            if y - 2 < r1 and r0 < y + h + 2:
                bad.append("%s meets the %s band" % (name, band))
    if bad:
        raise ValueError("atlas layout:\n  " + "\n  ".join(bad))


# =============================================================== painting
def paint_boards(c, x0, x1, y0, y1, mid, tone=1.0, x_ref=None, board=BOARD_PX, seed=31):
    """Upright boards *board* px wide with narrow dark gaps."""
    sy, sx, Y, X = c.field(x0, x1, y0, y1)
    u = X - (x0 if x_ref is None else x_ref)
    i = np.floor(u / board).astype(np.int64)
    d = u - i * board
    gap = d < (1.1 if board >= 4 else 0.6)
    t = tone * (1.0 + 0.16 * (atlas.hash_unit(seed, i % 97) - 0.5))
    c.mid[sy, sx] = mid
    c.shade[sy, sx] = np.where(gap, 0.52 * tone, t)
    c.ao[sy, sx] = np.where(gap, 0.66, 1.0)
    c.height[sy, sx] = np.where(gap, 0.0, BOARD_H)


def paint_slats(c):
    """Slats along U with dark gaps, 11 to the band, butted every 4 m."""
    y0, p = SLAT_Y0, m(SLAT)
    sy, sx, Y, X = c.field(0, ATLAS, y0 - 3, y0 + SLATS * p + 3)
    v = np.clip(Y - y0, 0.0, SLATS * p - 1e-3)
    i = np.floor(v / p).astype(np.int64)
    d = v - i * p
    gap = d < 2.4
    run = np.floor((X + 97.0 * i) / 256.0).astype(np.int64) % 4
    tone = 1.0 + 0.15 * (atlas.hash_unit(71, i, run) - 0.5)
    c.mid[sy, sx] = np.where(gap, ID_GAP, ID_SLAT)
    c.shade[sy, sx] = np.where(gap, 1.0, tone)
    c.ao[sy, sx] = np.where(gap, 0.55, 1.0)
    c.height[sy, sx] = np.where(gap, 0.0, SLAT_T)


def paint_roof(c):
    """Standing seam sheet: a seam every 0.5 m down the slope. V is
    stretched, so nothing else crosses it."""
    y0, h = ROOF_Y0, ROOF_H
    sy, sx, Y, X = c.field(0, ATLAS, y0 - 3, y0 + h + 3)
    dx = (X - 16.0) % 32.0
    dx = np.minimum(dx, 32.0 - dx)
    tray = np.floor((X - 16.0) / 32.0).astype(np.int64) % 32
    shade = 1.0 + 0.06 * (atlas.hash_unit(5, tray) - 0.5)
    foot = (dx >= 1.1) & (dx < 2.2)
    v = Y - y0
    shade = np.where(foot, shade * 0.88, shade) * np.where(v < 1.5, 0.85, 1.0)
    c.mid[sy, sx] = ID_ROOF
    c.shade[sy, sx] = shade
    c.height[sy, sx] = SEAM_H * np.clip((1.6 - dx) / 0.8, 0.0, 1.0)
    c.ao[sy, sx] = np.where(foot, 0.85, 1.0)


def paint_fascia(c):
    """The street's sheet fascia with a half-round gutter across its top."""
    y0, top = FASC_Y0, FASC_Y0 + FASC_H
    c.paint(0, ATLAS, y0 - 3, top + 3, ID_METAL, 0.96, 1.0, height=0.0)
    c.paint(0, ATLAS, y0 - 3, y0 + 1, shade=0.84)
    g0 = top - 1 - GUTTER_PX
    sy, sx, Y, X = c.field(0, ATLAS, g0, top - 1)
    u = 2.0 * (Y - g0) / GUTTER_PX - 1.0
    c.height[sy, sx] = GUTTER_R * np.sqrt(np.clip(1.0 - u * u, 0.0, 1.0))
    c.shade[sy, sx] = np.where((X % 64.0) < 2.0, 0.84, 1.0)
    c.mul(0, ATLAS, g0 - 2, g0 + 1, 0.82, ao=0.8)
    c.paint(0, ATLAS, top - 1, top + 3, shade=0.84, height=0.0)


def paint_verge(c):
    """The yard edge and the rakes: a folded sheet fascia in 2 m lengths, a
    cover flashing lapped over its top third, a drip fold at its foot."""
    y0, top = VERGE_Y0, VERGE_Y0 + FASC_H
    c.paint(0, ATLAS, y0 - 3, top + 3, ID_METAL, 0.94, 1.0, height=0.0)
    c.paint(0, ATLAS, top - 6, top + 3, shade=1.04, height=0.012)
    c.mul(0, ATLAS, top - 7, top - 6, 0.78, ao=0.8)
    c.paint(0, ATLAS, y0 - 3, y0 + 1.5, shade=1.0, height=0.010)
    for k in range(8):
        c.mul(k * 128 + 40, k * 128 + 41, y0 - 3, top + 3, 0.80, ao=0.85)


def frame(c, x0, x1, y0, y1, f):
    """A slim frame round one pane, *f* px wide."""
    c.paint(x0, x1, y0, y1, ID_FRAME, 1.0, 1.0)
    c.bevel(x0, x1, y0, y1, SASH_H, 1.0)
    c.paint(x0 + f, x1 - f, y0 + f, y1 - f, ID_GLASS, 1.0, 0.92, height=0.0)
    c.mul(x0 + f, x1 - f, y1 - f - 1, y1 - f, 0.85, ao=0.8)


def handle(c, x, y0):
    c.paint(x - 0.8, x + 0.8, y0 + m(0.94), y0 + m(1.10), ID_HANDLE, 1.0, height=0.025)


def paint_opening(c, kind):
    x0, y0 = ITEM_ORIGIN[kind]
    w, h, cs, cb, ct = OPENINGS[kind]
    rw, rh = item_size_px(kind)
    ox0, ox1 = x0 + m(cs), x0 + m(cs + w)
    oy0, oy1 = y0 + m(cb), y0 + m(cb + h)
    foot = y0 if kind in APRONS else y0 - 2
    c.paint(x0 - 2, x0 + rw + 2, foot, y0 + rh + 2, ID_FRAME, 1.0, 1.0, height=0.0)
    if kind in ("street", "up", "slit", "yard"):
        frame(c, x0, x0 + rw, y0, y0 + rh, m(F))       # one undivided light
    elif kind.startswith("glaz"):
        xl = ox0 + m(LEAF[0])                          # the leaf, then two fixed lights
        frame(c, xl, xl + (x0 + rw - xl) * 0.5 + 1.5, y0, y0 + rh, m(F))
        frame(c, xl + (x0 + rw - xl) * 0.5 - 1.5, x0 + rw, y0, y0 + rh, m(F))
        frame(c, ox0, xl, oy0, oy0 + m(LEAF[1]), m(0.095))
        c.paint(ox0, xl, oy0, oy0 + m(0.15), ID_FRAME, 1.0, 1.0, height=SASH_H)
        c.paint(xl, x0 + rw, y0 - 2, y0 + m(0.09), ID_FRAME, 1.0, 1.0, height=SASH_H)
        c.mul(ox0 - 0.8, ox0, oy0, oy0 + m(LEAF[1]), 0.6, ao=0.7)
        c.mul(xl - 0.4, xl + 0.6, oy0, oy0 + m(LEAF[1]), 0.6, ao=0.7)
        handle(c, xl - m(0.05), oy0)
    elif kind == "door_front":
        # a wood-toned leaf in three wide boards, a tall light on the lock side
        c.paint(ox0, ox1, oy0, oy1, ID_DOOR, 1.0, 1.0, height=0.006)
        for k in (1, 2, 3, 4):
            x = ox0 + k * m(0.14)
            c.mul(x, x + 1, oy0, oy1, 0.82, ao=0.86)
            c.lift(x, x + 1, oy0, oy1, -0.004)
        gx0, gx1 = ox1 - m(0.36), ox1 - m(0.18)
        c.paint(gx0 - 1.5, gx1 + 1.5, oy0 + m(0.28), oy1 - m(0.14), ID_FRAME, 1.0, 0.95,
                height=0.012)
        c.paint(gx0, gx1, oy0 + m(0.30), oy1 - m(0.16), ID_GLASS, 1.0, 0.9, height=0.0)
        handle(c, ox1 - m(0.08), oy0)
        c.mul(ox0, ox1, oy0, oy0 + 2, 0.82, ao=0.75)
    else:                                    # the store's door, boarded as its wall
        paint_boards(c, ox0, ox1, oy0, oy1, ID_BLOCK, 0.92, seed=37)
        for a in ((ox0, ox0 + 1.5), (ox1 - 1.5, ox1)):
            c.mul(a[0], a[1], oy0, oy1, 0.70, ao=0.7)
        handle(c, ox1 - m(0.10), oy0)
    c.mul(x0 - 2, x0 + rw + 2, y0 + rh - 1, y0 + rh + 2, 0.88, ao=0.75)
    if kind in APRONS:
        # the wall under the window: render, and the sheet sill's drip edge
        c.paint(x0 - 2, x0 + rw + 2, y0 - m(APRON) - 2, y0, ID_RENDER, 1.0, 1.0, height=0.0)
        c.paint(x0 - 2, x0 + rw + 2, y0 - 2.2, y0, ID_METAL, 1.0, 1.0, height=SILL_H)
        c.mul(x0 - 2, x0 + rw + 2, y0 - 3.4, y0 - 2.2, 0.86, ao=0.8)


def paint_block(c):
    """The block's boards from the ground up: a concrete foot, upright
    boards, darker under the canopy."""
    x0, y0, w, h = BLOCK
    paint_boards(c, x0 - 2, x0 + w + 2, y0 + m(Z_FLOOR), y0 + h + 2, ID_BLOCK, x_ref=x0)
    c.paint(x0 - 2, x0 + w + 2, y0 - 2, y0 + m(Z_FLOOR), ID_CONC, 0.92, 0.9, height=0.0)
    c.mul(x0 - 2, x0 + w + 2, y0 + h - 4, y0 + h + 2, 0.86, ao=0.8)


def paint_rail(c):
    """The balcony's rail: dark opaque glass in six fields between steel
    posts, a handrail over them and a channel at their foot."""
    x0, y0, w, h = RAIL
    c.paint(x0 - 2, x0 + w + 2, y0 - 2, y0 + h + 2, ID_RAIL, 1.0, 1.0, height=0.0)
    f = w / RAIL_FIELDS
    for k in range(RAIL_FIELDS):             # each sheet a shade of its own
        c.mul(x0 + k * f, x0 + (k + 1) * f, y0, y0 + h, 0.94 + 0.12 * atlas.hash_unit(19, k))
    for k in range(RAIL_FIELDS + 1):
        x = min(max(x0 + k * f, x0 + 1), x0 + w - 1)
        c.paint(x - 1.0, x + 1.0, y0 - 2, y0 + h, ID_METAL, 1.25, 1.0, height=0.02)
    c.paint(x0 - 2, x0 + w + 2, y0 + h - 4, y0 + h + 2, ID_METAL, 1.25, 1.0, height=0.03)
    c.paint(x0 - 2, x0 + w + 2, y0 - 2, y0 + 4, ID_METAL, 1.1, 1.0, height=0.02)


def far_rect(x0, y0, q, kind, s, z, z0):
    ow, oh, cs, cb, ct = OPENINGS[kind]
    return (x0 + (s - ow / 2 - cs) * q, x0 + (s + ow / 2 + cs) * q,
            y0 + (z - cb - z0) * q, y0 + (z + oh + ct - z0) * q)


def far_items():
    """far_opening()'s arguments for every opening of LOD3's elevations."""
    out = [(*FAR["front"][:2], PPM3, k, s, z, 0.0) for k, s, z in FRONT_UNIT]
    out += [(*FAR["gable"][:2], PPM3, k, GABLE_S, z, 0.0) for k, z in GABLE_ITEMS]
    out += [(*FAR[n][:2], PPM3, k, s, z, Z_FLOOR if n == "back_g" else Z_UPPER)
            for n, items in BACK_UNIT.items() for k, s, z in items]
    return out + [(*BLOCK_FAR[:2], FAR_PPM, k, s, z, 0.0) for k, s, z in BLOCK_ITEMS]


def match_far(img, glass):
    """Scale the glass of each far opening to its near one's mean level (linear
    light), so no room turns brighter or darker where LOD3 takes over."""
    def mean(sel):
        return ((img[sel] / 255.0) ** 2.2).mean()
    for item in far_items():
        kind, (l, r, b, t) = item[3], far_rect(*item)
        (x, y), (w, h) = ITEM_ORIGIN[kind], item_size_px(kind)
        near, far = np.zeros_like(glass), np.zeros_like(glass)
        near[int(y):int(y + h), int(x):int(x + w)] = True
        far[int(b):int(np.ceil(t)), int(l):int(np.ceil(r))] = True
        near, far = near & glass, far & glass
        if far.any():
            img[far] = np.clip(img[far] * (mean(near) / mean(far)) ** (1.0 / 2.2), 0.0, 255.0)
    return img


def far_opening(c, x0, y0, q, kind, s, z, z0):
    """One opening of a far elevation whose origin (0, z0) is at (x0, y0)."""
    ow = OPENINGS[kind][0]
    l, r, b, t = far_rect(x0, y0, q, kind, s, z, z0)
    if kind == "door_store":
        c.paint(l, r, b, t, ID_BLOCK, 0.72, 0.9)
        return
    if kind == "door_front":
        c.paint(l, r, b, t, ID_FRAME, 1.0, 0.95)
        c.paint(l + F * q, r - F * q, b, t - F * q, ID_DOOR, 0.97, 0.95)
        gx = r - F * q - 0.36 * q
        c.paint(gx, gx + 0.18 * q, b + 0.30 * q, t - 0.22 * q, ID_GLASS, 1.0, 0.9)
        return
    f = max(F * q, 0.9)
    c.paint(l, r, b, t, ID_FRAME, 1.0, 0.95)
    c.paint(l + f, r - f, b + f, t - f, ID_GLASS, 1.0, 0.92)
    if kind.startswith("glaz"):
        for a in (LEAF[0] + F, (LEAF[0] + ow) / 2.0 + F):
            c.paint(l + a * q - 0.5, l + a * q + 0.5, b, t, ID_FRAME, 1.0, 0.95)


def paint_far(c):
    """LOD3's flat elevations: a street bay, a yard bay of the frame
    with its rail, the gable, the niches' back walls and the block's front."""
    q = PPM3
    for name, (x0, y0, w, h) in FAR.items():
        back = name.startswith("back")
        c.paint(x0 - 3, x0 + w + 3, y0 - 2, y0 + h + 2, ID_LINING if back else ID_RENDER,
                0.89 if back else 0.985, 0.95, height=0.0)
        if name in ("front", "rear", "gable"):
            c.paint(x0 - 3, x0 + w + 3, y0 - 2, y0 + Z_FLOOR * q, ID_CONC, 0.95, 0.9)
    x0, y0, w, _h = FAR["rear"]
    c.paint(x0 + FIN * q, x0 + w - FIN * q, y0 + RAIL_Z[0] * q, y0 + RAIL_Z[1] * q, ID_RAIL,
            0.88, 0.90)
    c.paint(x0 + FIN * q, x0 + w - FIN * q, y0 + RAIL_Z[1] * q - 0.9, y0 + RAIL_Z[1] * q,
            ID_METAL, 1.25, 0.95)
    x0, y0, w, h = BLOCK_FAR
    p = FAR_PPM
    paint_boards(c, x0 - 2, x0 + w + 2, y0 + Z_FLOOR * p, y0 + h + 2, ID_BLOCK, 0.97, x_ref=x0,
                 board=BOARD_PX / 2.0)
    c.paint(x0 - 2, x0 + w + 2, y0 - 2, y0 + Z_FLOOR * p, ID_CONC, 0.92, 0.9, height=0.0)
    for item in far_items():
        far_opening(c, *item)


def weather(c):
    """Where the weather goes. GROUND's V is height from the ground: splash
    there. The wall over a sheltered spot varies, so the bands carry no runs;
    those hang under the sills, in the aprons."""
    w = weathering.Weather(c, clean=(ID_GLASS,), steel=(ID_ROOF, ID_METAL, ID_CAP, ID_FRAME,
                                                       ID_RAIL))
    w.grime(0.028)
    w.wash((ID_RENDER,), amount=0.007)
    w.wash((ID_BLOCK,), amount=0.014)
    w.fade((ID_DOOR, ID_BLOCK, ID_LINING), amount=0.07, base=0.02)
    # the render dirties in broad soft patches, a little more in rain streaks
    for y0, h in ((GROUND_Y0, GROUND_H), (UPPER_Y0, UPPER_H)):
        w.add("D", 0, ATLAS, y0 - 2, y0 + h + 2, lambda Y, X, nz: 0.05 * nz("big")
              + 0.018 * atlas.smoothstep(0.4, 1.9, nz("runs")), (ID_RENDER,))
    w.splash(0, ATLAS, GROUND_Y0 - 2, GROUND_Y0 + GROUND_H, (ID_RENDER,), amount=0.20, fall=0.22,
             specks=0.14)
    w.add("G", 0, ATLAS, GROUND_Y0 - 2, GROUND_Y0 + 40, lambda Y, X, nz: 0.07 * np.exp(
        -np.clip(Y - GROUND_Y0, 0.0, None) / 9.0) * nz("blotch"), (ID_RENDER,))
    w.plinth(0, ATLAS, CONC_Y0, CONC_Y0 + m(Z_FLOOR), (ID_CONC,))
    w.add("F", 0, ATLAS, SLAT_Y0, SLAT_Y0 + 88, lambda Y, X, nz: 0.03 + 0.13 * nz("big"),
          (ID_SLAT,))
    w.roof(0, ATLAS, ROOF_Y0, ROOF_H, 11.6, (ID_ROOF,))
    x0, y0, bw, bh = BLOCK
    w.plinth(x0 - 2, x0 + bw + 2, y0, y0 + m(Z_FLOOR), (ID_CONC,))
    w.splash(x0 - 2, x0 + bw + 2, y0 + m(Z_FLOOR), y0 + bh, (ID_BLOCK,), amount=0.18)
    for kind, (wd, h, cs, cb, ct) in OPENINGS.items():
        ax, ay = ITEM_ORIGIN[kind]
        rw, rh = item_size_px(kind)
        if kind.startswith("door"):
            w.door(ax + m(cs), ax + m(cs + wd), ay, ay + m(h), (ID_DOOR, ID_FRAME, ID_BLOCK),
                   handle=(ax + m(cs + wd - 0.1), ay + m(1.0)))
            continue
        w.add("D", ax - 2, ax + rw + 2, ay - 2, ay + m(F), lambda Y, X, nz: 0.10
              + 0.12 * atlas.smoothstep(0.2, 1.4, nz("short")), (ID_FRAME, ID_METAL))
        if kind in APRONS:
            # light runs from the sill, most at its two ends, gone by the
            # apron's edges so they meet the band's plain render
            def drip(Y, X, nz, ax=ax, ay=ay, rw=rw):
                fall = np.exp(-(ay - Y) / 13.0) * atlas.smoothstep(ay - m(APRON), ay - 14.0, Y)
                e = np.minimum(X - ax, ax + rw - X)
                side = atlas.smoothstep(0.0, 3.0, e)
                ends = np.exp(-((e - 4.5) / 2.2) ** 2)
                return fall * side * (0.30 * atlas.smoothstep(0.1, 1.3, nz("runs"))
                                      + 0.30 * ends * (0.6 + 0.4 * nz("blotch")))
            w.add("D", ax, ax + rw, ay - m(APRON), ay - 2.2, drip, (ID_RENDER,))
    return w


def paint(ss=atlas.SS):
    """Paint once: ids, shade, AO and height. Colour comes later, per variant."""
    check_regions()
    c = atlas.Canvas(ATLAS, ss, PPM)
    for y0, h in ((GROUND_Y0, GROUND_H), (UPPER_Y0, UPPER_H)):
        c.paint(0, ATLAS, y0 - 3, y0 + h + 3, ID_RENDER, 1.0, 1.0, height=0.0)
    paint_boards(c, 0, ATLAS, LINING_Y0 - 3, LINING_Y0 + LINING_H + 3, ID_LINING,
                 board=LINING_PX, seed=43)
    paint_slats(c)
    paint_roof(c)
    paint_fascia(c)
    paint_verge(c)
    c.paint(0, ATLAS, CONC_Y0 - 3, CONC_Y0 + CONC_H + 3, ID_CONC, 1.0, 1.0, height=0.0)
    paint_block(c)
    for kind in OPENINGS:
        paint_opening(c, kind)
    paint_rail(c)
    paint_far(c)
    atlas.paint_patches(c, PATCHES, {
        "frame": (ID_FRAME, 1.0, 1.0), "soffit": (ID_METAL, 0.95, 0.85),
        "reveal": (ID_FRAME, 0.90, 0.75), "blank": (ID_BLANK, 1.0, 0.5),
        "tread": (ID_CONC, 1.0, 1.0), "cap": (ID_CAP, 1.0, 1.0),
        "ceiling": (ID_LINING, 0.92, 0.85), "steel": (ID_METAL, 1.0, 1.0),
        "slat": (ID_SLAT, 0.96, 1.0), "block": (ID_BLOCK, 0.92, 0.95),
        "rail_edge": (ID_METAL, 1.25, 1.0)})
    c.check_bands(BAND_IDS)

    c.shade *= 1.0 + 0.016 * atlas.noise(c, 3, 40.0) + 0.010 * atlas.noise(c, 4, 8.0)
    skin = c.mid == ID_RENDER
    # a fine float finish: grain at one and three pixels, a soft trowel cloud
    grain = 0.7 * atlas.noise(c, 5, 0.6) + 0.5 * atlas.noise(c, 7, 2.2)
    cloud = atlas.noise(c, 8, 22.0, 14.0)
    c.shade[skin] *= 1.0 + 0.022 * grain[skin] + 0.014 * cloud[skin]
    sy, sx, _Y, _X = c.field(0, ATLAS, FAR_Y - 4, FAR_Y + 104)
    skin[sy, sx] = False                     # at 13 px/m the grain reads as lumps
    c.height[skin] += 0.0009 * grain[skin]
    up = np.isin(c.mid, (ID_BLOCK, ID_LINING))
    g = atlas.noise(c, 9, 0.35, 50.0)                     # along the upright boards
    c.shade[up] *= 1.0 + 0.04 * g[up]
    c.height[up] += 0.0004 * g[up]
    lying = c.mid == ID_SLAT
    g = atlas.noise(c, 6, 50.0, 0.35)                     # and along the slats
    c.shade[lying] *= 1.0 + 0.045 * g[lying]
    c.height[lying] += 0.0004 * g[lying]
    cast = c.mid == ID_CONC
    pores = atlas.noise(c, 10, 0.8)
    c.shade[cast] *= 1.0 + 0.04 * pores[cast]
    c.height[cast] += 0.0005 * pores[cast]
    weather(c)
    c.pad()
    return c


def lut(variant):
    pal = VARIANTS[variant]
    t = np.zeros((256, 3), np.float32)
    for i, col in FIXED.items():
        t[i] = col
    t[ID_RENDER], t[ID_BLOCK], t[ID_SLAT] = pal["render"], pal["block"], pal["slat"]
    t[ID_DOOR], t[ID_ROOF], t[ID_LINING] = pal["door"], pal["roof"], pal["lining"]
    t[ID_METAL] = np.array(pal["roof"], np.float32) + 4.0
    return t


def export(out_dir, ss=atlas.SS):
    os.makedirs(out_dir, exist_ok=True)
    c = paint(ss)
    cav = atlas.cavity(c, radius_px=1.5, depth_m=0.012)
    c.weather.dust(cav, (ID_BLOCK, ID_SLAT), amount=0.12)
    rough = 0.04 * atlas.noise(c, 13, 20.0)
    rough[c.mid == ID_ROOF] *= 0.25          # stretched up the slope it reads as bands
    path = os.path.join(out_dir, ASSET)
    pane = atlas.coverage(c, ID_GLASS) > 0
    lit = match_far(glazing.night_rooms(pane, atlas.emission(c, ID_GLASS)), pane)
    written = [atlas.save(atlas.orm(c, SURFACE, rough, 0.5 * cav), path + "_orm.png"),
               atlas.save(atlas.normal_map(c, flat_ids=(ID_GLASS,)), path + "_normal.png"),
               atlas.save(lit, path + "_emission.png")]
    glass = atlas.coverage(c, ID_GLASS) >= 0.5
    for v in VARIANTS:
        rgb = match_far(glazing.rooms(glass, atlas.albedo(c, lut(v), grime=0.25 * cav)), glass)
        written.append(atlas.save(rgb, "%s_albedo_%s.png" % (path, v)))
    return written


if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    if len(sys.argv) > 1 and sys.argv[1] == "export":
        for p in export(os.path.join(here, "export")):
            print(p)
    else:
        print(__doc__)
