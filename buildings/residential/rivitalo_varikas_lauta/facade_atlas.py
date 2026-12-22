# SPDX-License-Identifier: GPL-3.0-or-later

"""Albedo, ORM, normal and emission atlas for rivitalo_varikas_lauta, and the
layout build.py maps into.

This describes one asset, so it lives beside build.py, and it is the single
source of the numbers the two share: levels, opening sizes, elevations and
region rects. Importing it defines those only; paint() does the painting on a
scripts/atlas.py canvas.

    python3 facade_atlas.py export      # writes every map into ./export

Six dwellings, each in its own colour, on one 1024 sheet at 64 px/m. A
full-width tiling band per colour would need six bands a storey tall, 1300
rows. Instead each dwelling has a PANEL of its own: one bay wide (6.0 m, 384
px) and one storey tall (216 px), so two stand side by side and three pairs
fill 664 rows. A dwelling's ground and upper storeys, street and yard, and
the end gables in pieces under 6 m wide, all sample its panel. The 232 px
beside the panels hold the openings.

    x    4 ..  780, y    4 ..  672   PANELS  six colours of vertical boarding
    x  788 .. 1020, y    4 ..  672   unique  openings, the store's boarding
    y  680 ..  768   SLAT     horizontal slats, 11 of 0.125 m: rails, screens
    y  776 ..  856   ROOF     standing seam sheet, V stretched up the slopes
    y  864 ..  880   FASCIA   eave fascia with its gutter
    y  888 ..  906   CONC     plinth and landing edges
    y  914 ..  999   BAYS     LOD3: a painted street and yard bay per dwelling
    y 1008 .. 1016   patches

SLAT, ROOF, FASCIA and CONC span the full width and tile in U.

Each panel is its own material id, so every variant gives every dwelling any
colour on one geometry, one UV set, one ORM and one normal map. The panel
serves both storeys, so nothing on it follows height from the ground; its
weather is noise.
"""

import os
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                "..", "..", "..", "scripts"))
import atlas  # noqa: E402
import glazing  # noqa: E402
import weathering  # noqa: E402

ASSET = "rivitalo_varikas_lauta"
ATLAS = 1024
PPM = 64.0

# ----------------------------------------------------------------- levels
UNITS, UNIT_W = 6, 6.0
Z_FLOOR = 0.15               # ground floor, plinth top, landings and decks
Z_UPPER = 3.15               # upper floor: the flashing between the storeys
STOREY_V = 3.375             # the panel's height, one storey and what of the
                             # wall above it shows under the soffit

# --------------------------------------------------------------- openings
# kind -> (width, height, frame at the sides, below, above), metres. The slim
# dark frame is painted on the recessed plane.
F = 0.0625
OPENINGS = {
    "door_front": (1.00, 2.10, F, 0.0, F),
    "door_glz": (0.95, 2.10, F, 0.0, F),        # yard and balcony doors
    "door_glz_b": (0.95, 2.10, F, 0.0, F),      # the balcony's: another room
    "door_store": (0.90, 2.00, 0.05, 0.0, 0.05),
    "tall_a": (0.90, 1.90, F, F, F),
    "tall_b": (0.90, 1.90, F, F, F),
    "street": (1.20, 1.40, F, F, F),
    "wide": (1.80, 1.60, F, F, F),
}
REVEAL = 0.12                # wall face to frame and glass

# ----------------------------------------------------------------- panels
PANEL_W, PANEL_H = UNIT_W * PPM, STOREY_V * PPM          # 384 x 216
PANELS = [(4.0 + 392.0 * (k % 2), 4.0 + 226.0 * (k // 2), PANEL_W, PANEL_H)
          for k in range(UNITS)]
# Boards of three widths, 6, 9 and 12 px (94, 141 and 188 mm), in one shuffled
# order for every panel; JOINTS are the joints' px from the panel's left edge.
_WIDTHS = (12, 9, 6, 12, 9, 12, 6, 9)                    # 75 px


def _joints():
    out, x, k = [0], 0, 0
    while x < PANEL_W:
        # the order steps by three every turn, so no 75 px beat shows
        w = _WIDTHS[(k * 3 + k // 8) % 8]
        if PANEL_W - x - w < 6:                          # the last board fits
            w = int(PANEL_W - x)
        x += w
        out.append(x)
        k += 1
    return out


JOINTS = _joints()

# ---------------------------------------------------------------- regions
UX = 788.0
ITEM_ORIGIN = {
    "door_front": (UX, 4.0), "door_glz": (UX + 80.0, 4.0), "door_store": (UX + 156.0, 4.0),
    "tall_a": (UX, 152.0), "tall_b": (UX + 74.0, 152.0), "street": (UX + 147.0, 152.0),
    "wide": (UX, 292.0), "door_glz_b": (UX + 132.0, 292.0),
}
STORE_W, STORE_OUT, STORE_H = 1.90, 1.90, 2.75
STORE = (UX, 442.0, STORE_W * PPM, STORE_H * PPM)        # any wall of the store
# the far tiers' store side with its door painted in, and the balcony with
# its slab, at half and three eighths of the density
FAR_PPM = 32.0
STORE_FAR = (UX + 134.0, 442.0, STORE_OUT * FAR_PPM, STORE_H * FAR_PPM)
RAIL_H, SLAB_T = 1.00, 0.30
BALC_W = 1.60
BALC_FAR = (UX + 134.0, 442.0 + 98.0, BALC_W * FAR_PPM, (RAIL_H + SLAB_T) * FAR_PPM)

SLAT_Y0, SLAT, SLATS = 680.0, 0.125, 11
SLAT_H = SLAT * SLATS                                     # 1.375 m, 88 px
ROOF_Y0, ROOF_H = 776.0, 80.0
FASC_Y0, FASC_H = 864.0, 16.0                             # 0.25 m
GUTTER_PX = 9.0
PIPE_STRIP = (FASC_Y0 + FASC_H - 1 - GUTTER_PX / 2.0 - 2.5,
              FASC_Y0 + FASC_H - 1 - GUTTER_PX / 2.0 + 2.5)
CONC_Y0, CONC_H = 888.0, 18.0
PATCHES = {n: (8.0 + 16.0 * i, 1008.0, 8.0, 8.0) for i, n in enumerate(
    ("frame", "soffit", "reveal", "blank", "tread", "cap", "barge", "flue", "timber",
     "store_top", "steel"))}

# ------------------------------------------------------------ LOD3 bays
PPM3 = 13.0
BAY_H = 6.55                 # build.py asserts it against the wall's top
BAYS = {side: [(4.0 + 85.0 * (k + UNITS * j), 914.0, UNIT_W * PPM3, BAY_H * PPM3)
               for k in range(UNITS)] for j, side in enumerate(("front", "rear"))}

# ------------------------------------------------------------- elevations
# One dwelling's openings, (kind, s along the bay seen from outside, sill z).
DOOR_S = 3.39                                            # a hard limit: see build.py
STORE_S = (0.75, 0.75 + STORE_W)
FRONT_UNIT = [
    ("door_front", DOOR_S, Z_FLOOR), ("street", 4.90, 0.85),
    ("tall_a", 1.50, 3.35), ("door_glz_b", DOOR_S, Z_UPPER),
]
REAR_UNIT = [
    ("wide", 1.90, 0.65), ("door_glz", 4.30, Z_FLOOR),
    ("tall_b", 1.90, 3.35), ("tall_a", 4.30, 3.35),
]
GABLE_WINDOW = ("tall_b", 3.35)      # one, upstairs, on each blank end


def item_size_px(kind):
    w, h, cs, cb, ct = OPENINGS[kind]
    return (w + 2.0 * cs) * PPM, (h + cb + ct) * PPM


# ----------------------------------------------------------- material ids
ID_BOARD = tuple(range(UNITS))
(ID_FRAME, ID_GLASS, ID_CONC, ID_METAL, ID_ROOF, ID_DOOR, ID_STORE, ID_TIMBER, ID_GAP,
 ID_CAP, ID_BLANK, ID_HANDLE) = range(UNITS, UNITS + 12)
# (roughness, metallic). The painted steel is dielectric: the paint is what
# the light sees. Only the door handles are bare metal.
SURFACE = {i: (0.74, 0.0) for i in ID_BOARD}
SURFACE.update({
    ID_FRAME: (0.42, 0.0), ID_GLASS: (0.08, 0.0), ID_CONC: (0.90, 0.0),
    ID_METAL: (0.45, 0.0), ID_ROOF: (0.56, 0.0), ID_DOOR: (0.48, 0.0),
    ID_STORE: (0.78, 0.0), ID_TIMBER: (0.80, 0.0), ID_GAP: (0.95, 0.0),
    ID_CAP: (0.50, 0.0), ID_BLANK: (0.95, 0.0), ID_HANDLE: (0.35, 0.80),
})

# --------------------------------------------------------------- palettes
# "boards" runs from dwelling 1 (the -X end) to 6. Muted factory paints:
# nothing brighter than an ochre, and roof, gutters and frames always dark.
VARIANTS = {
    "petrol_tones": {
        "boards": ((56, 84, 91), (98, 124, 127), (68, 101, 109), (130, 146, 145),
                   (56, 84, 91), (86, 115, 122)),
        "roof": (58, 60, 63), "door": (132, 102, 72),
        "store": (150, 128, 100), "timber": (164, 142, 112)},
    "green_tones": {
        "boards": ((74, 92, 72), (116, 130, 100), (92, 112, 88), (148, 152, 124),
                   (74, 92, 72), (108, 122, 98)),
        "roof": (60, 61, 60), "door": (116, 88, 64),
        "store": (138, 114, 88), "timber": (160, 138, 108)},
    "mixed": {
        "boards": ((126, 66, 54), (126, 138, 116), (166, 131, 82), (126, 66, 54),
                   (166, 131, 82), (126, 138, 116)),
        "roof": (60, 59, 59), "door": (78, 92, 98),
        "store": (104, 98, 90), "timber": (160, 142, 116)},
    "greys": {
        "boards": ((94, 96, 97), (152, 152, 148), (120, 122, 121), (162, 128, 80),
                   (94, 96, 97), (146, 146, 142)),
        "roof": (54, 56, 58), "door": (134, 106, 74),
        "store": (144, 126, 104), "timber": (166, 148, 122)},
}
DEFAULT_VARIANT = "petrol_tones"
LIT_FACTOR = (1.0, 0.88, 0.72)       # the previews' reference; the export's is zero
FIXED = {
    ID_FRAME: (68, 72, 75), ID_GLASS: glazing.BASE, ID_CONC: (142, 140, 134),
    ID_GAP: (54, 50, 45), ID_CAP: (62, 64, 66), ID_BLANK: (52, 52, 52),
    ID_HANDLE: (150, 146, 138),
}

BAND_IDS = {
    "SLAT": ((SLAT_Y0 - 3, SLAT_Y0 + 91), {ID_TIMBER, ID_GAP}),
    "ROOF": ((ROOF_Y0 - 2, ROOF_Y0 + ROOF_H + 2), {ID_ROOF}),
    "FASCIA": ((FASC_Y0 - 2, FASC_Y0 + FASC_H + 2), {ID_METAL}),
    "CONC": ((CONC_Y0 - 2, CONC_Y0 + CONC_H + 2), {ID_CONC}),
}

# ----------------------------------------------------------------- relief
CLAD_H = 0.012       # the boards over the flashing's plane
JOINT_D = 0.006      # the groove between two boards
SLAT_T = 0.021       # a slat, proud of the dark gap behind it
SEAM_H = 0.025       # the roof sheet's standing seams
SASH_H = 0.012       # frames, proud of the glass
GUTTER_R = 0.060


def m(v):
    """Metres -> pixels."""
    return v * PPM


def regions():
    """Every region that is not a full-width band, for the overlap check."""
    r = {"panel%d" % k: p for k, p in enumerate(PANELS)}
    r.update({k: ITEM_ORIGIN[k] + item_size_px(k) for k in OPENINGS})
    r.update({"store": STORE, "store_far": STORE_FAR, "balc_far": BALC_FAR})
    for side, rects in BAYS.items():
        r.update({"%s%d" % (side, k): p for k, p in enumerate(rects)})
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
def paint_panel(c, k):
    """Dwelling *k*'s boarding: vertical boards of three widths, grooved
    joints, and the dark flashing the boards of a storey stand on."""
    x0, y0, w, h = PANELS[k]
    sy, sx, Y, X = c.field(x0 - 3, x0 + w + 3, y0 - 3, y0 + h + 3)
    u = np.clip(X - x0, 0.0, w - 1e-3)
    j = np.asarray(JOINTS, np.float32)
    i = np.searchsorted(j, u, side="right") - 1
    d = np.minimum(u - j[i], j[i + 1] - u)
    v = np.clip(1.0 - d / 1.1, 0.0, 1.0)
    tone = 1.0 + 0.075 * (atlas.hash_unit(31 + k, i) - 0.5)
    c.mid[sy, sx] = ID_BOARD[k]
    c.shade[sy, sx] = tone * (1.0 - 0.26 * v)
    c.ao[sy, sx] = 1.0 - 0.24 * v
    c.height[sy, sx] = CLAD_H - JOINT_D * v
    f = m(0.035)
    c.paint(x0 - 3, x0 + w + 3, y0 - 3, y0 + f, ID_METAL, 1.0, 1.0, height=0.004)
    c.mul(x0 - 3, x0 + w + 3, y0 + f, y0 + f + 1, 0.80, ao=0.78)


def paint_slats(c):
    """Horizontal slats with dark gaps, 11 to the band, butted every 4 m."""
    y0, p = SLAT_Y0, m(SLAT)
    sy, sx, Y, X = c.field(0, ATLAS, y0 - 3, y0 + SLATS * p + 3)
    v = np.clip(Y - y0, 0.0, SLATS * p - 1e-3)
    i = np.floor(v / p).astype(np.int64)
    d = v - i * p
    gap = d < 1.6
    end = (X + 97.0 * i) % 256.0                          # a joint every 4 m
    run = np.floor((X + 97.0 * i) / 256.0).astype(np.int64) % 4
    tone = 1.0 + 0.13 * (atlas.hash_unit(71, i, run) - 0.5)
    c.mid[sy, sx] = np.where(gap, ID_GAP, ID_TIMBER)
    c.shade[sy, sx] = np.where(gap, 1.0, tone * np.where(end < 1.0, 0.78, 1.0))
    c.ao[sy, sx] = np.where(gap, 0.6, 1.0)
    c.height[sy, sx] = np.where(gap, 0.0, SLAT_T)


def paint_roof(c):
    """Standing seam sheet: a seam every 0.5 m down the slope, a ridge
    flashing at the top. V is stretched, so nothing else crosses it."""
    y0, h = ROOF_Y0, ROOF_H
    sy, sx, Y, X = c.field(0, ATLAS, y0 - 3, y0 + h + 3)
    dx = np.abs((X - 16.0) % 32.0 - 0.0)
    dx = np.minimum(dx, 32.0 - dx)
    tray = np.floor((X - 16.0) / 32.0).astype(np.int64) % 32
    shade = 1.0 + 0.05 * (atlas.hash_unit(5, tray) - 0.5)
    foot = (dx >= 1.1) & (dx < 2.2)
    shade = np.where(foot, shade * 0.88, shade)
    height = SEAM_H * np.clip((1.6 - dx) / 0.8, 0.0, 1.0)
    v = Y - y0
    height = np.where(v >= h - 5, 0.006, height)
    shade = np.where((v >= h - 6) & (v < h - 5), shade * 0.82, shade)
    shade = np.where(v < 1.5, shade * 0.85, shade)
    c.mid[sy, sx] = ID_ROOF
    c.shade[sy, sx], c.height[sy, sx] = shade, height
    c.ao[sy, sx] = np.where(foot, 0.85, 1.0)


def paint_fascia(c):
    """A sheet-metal fascia with a half-round gutter across its top."""
    y0, top = FASC_Y0, FASC_Y0 + FASC_H
    c.paint(0, ATLAS, y0 - 3, top + 3, ID_METAL, 0.96, 1.0, height=0.0)
    c.paint(0, ATLAS, y0 - 3, y0 + 1, shade=0.84)
    g0 = top - 1 - GUTTER_PX
    sy, sx, Y, X = c.field(0, ATLAS, g0, top - 1)
    u = 2.0 * (Y - g0) / GUTTER_PX - 1.0
    c.height[sy, sx] = GUTTER_R * np.sqrt(np.clip(1.0 - u * u, 0.0, 1.0))
    hang = (X % 64.0) < 2.0
    c.shade[sy, sx] = np.where(hang, 0.84, 1.0)
    c.mul(0, ATLAS, g0 - 2, g0 + 1, 0.82, ao=0.8)
    c.paint(0, ATLAS, top - 1, top + 3, shade=0.84, height=0.0)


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
    c.paint(x0 - 2, x0 + rw + 2, y0 - 2, y0 + rh + 2, ID_FRAME, 1.0, 1.0, height=0.0)
    if kind == "wide":                       # a fixed light and an opening one
        xm = ox0 + 0.64 * (ox1 - ox0)
        frame(c, x0, xm + 1.5, y0, y0 + rh, m(F))
        frame(c, xm - 1.5, x0 + rw, y0, y0 + rh, m(F))
    elif cb > 0.0:
        frame(c, x0, x0 + rw, y0, y0 + rh, m(F))
    elif kind.startswith("door_glz"):
        frame(c, ox0, ox1, oy0, oy1, m(0.095))
        c.paint(ox0, ox1, oy0, oy0 + m(0.16), ID_FRAME, 1.0, 1.0, height=SASH_H)
        handle(c, ox1 - m(0.05), oy0)
    elif kind == "door_front":
        # a smooth leaf with one tall slit of glass at the lock side
        c.paint(ox0, ox1, oy0, oy1, ID_DOOR, 1.0, 1.0, height=0.006)
        for k in range(1, 7):                             # shallow grooves
            y = oy0 + k * m(0.30)
            c.mul(ox0, ox1, y, y + 1, 0.84, ao=0.86)
            c.lift(ox0, ox1, y, y + 1, -0.004)
        gx0, gx1 = ox1 - m(0.36), ox1 - m(0.20)
        c.paint(gx0 - 1.5, gx1 + 1.5, oy0 + m(0.34), oy1 - m(0.18), ID_FRAME, 1.0, 0.95,
                height=0.012)
        c.paint(gx0, gx1, oy0 + m(0.36), oy1 - m(0.20), ID_GLASS, 1.0, 0.9, height=0.0)
        handle(c, ox1 - m(0.09), oy0)
        c.mul(ox0, ox1, oy0, oy0 + 2, 0.82, ao=0.75)
    else:                                    # the store's door, slatted as its wall
        paint_slat_rect(c, ox0, ox1, oy0, oy1, ID_STORE, oy0, 0.88)
        for a in ((ox0, ox0 + 1.5), (ox1 - 1.5, ox1)):
            c.mul(a[0], a[1], oy0, oy1, 0.72, ao=0.7)
        handle(c, ox1 - m(0.10), oy0)
    for a0, a1, b0, b1 in ((x0 - 2, x0 + rw + 2, y0 + rh - 1, y0 + rh + 2),):
        c.mul(a0, a1, b0, b1, 0.88, ao=0.75)


def paint_slat_rect(c, x0, x1, y0, y1, mid, y_ref, tone=1.0, ppm=PPM):
    """Tight horizontal cladding of 0.125 m boards over a rect."""
    p = 0.125 * ppm
    sy, sx, Y, X = c.field(x0, x1, y0, y1)
    i = np.floor((Y - y_ref) / p).astype(np.int64)
    d = (Y - y_ref) - i * p
    gap = d < (1.2 if ppm == PPM else 0.7)
    t = tone * (1.0 + 0.12 * (atlas.hash_unit(91, i) - 0.5))
    c.mid[sy, sx] = mid
    c.shade[sy, sx] = np.where(gap, 0.50, t)
    c.ao[sy, sx] = np.where(gap, 0.68, 1.0)
    c.height[sy, sx] = np.where(gap, 0.0, 0.012)


def paint_store_wall(c, rect, ppm, door=False):
    """A store wall: concrete foot, horizontal boarding, dark roof edge."""
    x0, y0, w, h = rect
    p = ppm
    c.paint(x0 - 2, x0 + w + 2, y0 - 2, y0 + 0.15 * p, ID_CONC, 0.92, 0.9, height=0.0)
    paint_slat_rect(c, x0 - 2, x0 + w + 2, y0 + 0.15 * p, y0 + h + 2, ID_STORE,
                    y0 + 0.15 * p, ppm=p)
    c.paint(x0 - 2, x0 + w + 2, y0 + h - 0.14 * p, y0 + h + 2, ID_METAL, 1.0, 1.0, height=0.02)
    c.mul(x0 - 2, x0 + w + 2, y0 + h - 0.16 * p, y0 + h - 0.14 * p, 0.7, ao=0.75)
    if door:
        dw, dh = OPENINGS["door_store"][:2]
        a, b = x0 + w / 2 - dw / 2 * p, x0 + w / 2 + dw / 2 * p
        c.paint(a - 1.6, b + 1.6, y0 + 0.15 * p, y0 + (0.15 + dh) * p + 1.6, ID_FRAME, 1.0, 0.9)
        paint_slat_rect(c, a, b, y0 + 0.15 * p, y0 + (0.15 + dh) * p, ID_STORE,
                        y0 + 0.15 * p, 0.80, ppm=p)


def paint_balcony_far(c):
    """The slab's dark edge and the slatted rail over it, for LOD3's box."""
    x0, y0, w, h = BALC_FAR
    s = SLAB_T * FAR_PPM
    paint_slat_rect(c, x0 - 2, x0 + w + 2, y0 + s, y0 + h + 2, ID_TIMBER, y0 + s, ppm=FAR_PPM)
    c.paint(x0 - 2, x0 + w + 2, y0 - 2, y0 + s, ID_METAL, 1.0, 1.0, height=0.0)


def paint_bay(c, rect, k, items):
    """One dwelling's street or yard elevation at PPM3, flat: its colour, the
    openings where build.py cuts them on the nearer tiers, the storey
    flashing, and the party lines' downpipes as dark edges."""
    x0, y0, w, h = rect
    q = PPM3
    # the panel's mean: its joints and flashing averaged into the boards
    c.paint(x0 - 3, x0 + w + 3, y0 - 3, y0 + h + 3, ID_BOARD[k], 0.95, 0.95, height=0.0)
    c.paint(x0 - 3, x0 + w + 3, y0 - 3, y0 + Z_FLOOR * q, ID_CONC, 0.95, 0.9)
    c.mul(x0 - 3, x0 + w + 3, y0 + Z_UPPER * q, y0 + Z_UPPER * q + 0.5, 0.70)
    for a, b in ((x0 - 3, x0 + 0.08 * q), (x0 + w - 0.08 * q, x0 + w + 3)):
        c.paint(a, b, y0 + Z_FLOOR * q, y0 + h + 3, ID_METAL, 1.0)
    for kind, s, z in items:
        ow, oh, cs, cb, ct = OPENINGS[kind]
        l, r = x0 + (s - ow / 2 - cs) * q, x0 + (s + ow / 2 + cs) * q
        b, t = y0 + (z - cb) * q, y0 + (z + oh + ct) * q
        if kind == "door_front":
            c.paint(l, r, b, t, ID_DOOR, 0.97, 0.95)
            continue
        c.paint(l, r, b, t, ID_FRAME, 1.0, 0.95)
        c.paint(l + 0.9, r - 0.9, b + 0.9, t - 0.9, ID_GLASS, 1.0, 0.92)


def weather(c):
    """Where the weather goes: noise on the panels, which both storeys
    sample; height only on the plinth and the store's own wall."""
    w = weathering.Weather(c, clean=(ID_GLASS,), steel=(ID_ROOF, ID_METAL, ID_CAP, ID_FRAME))
    w.grime(0.03)
    w.fade(ID_BOARD + (ID_DOOR,), amount=0.08, base=0.02)
    w.wash(ID_BOARD + (ID_STORE, ID_TIMBER))
    w.plinth(0, ATLAS, CONC_Y0, CONC_Y0 + m(Z_FLOOR), (ID_CONC,))
    # the timber silvers in patches
    w.add("F", 0, ATLAS, 0, ATLAS, lambda Y, X, nz: 0.05 + 0.16 * nz("big"),
          (ID_TIMBER, ID_STORE))
    # the sheet: long faint runs and a dustier eave
    w.roof(0, ATLAS, ROOF_Y0, ROOF_H, 8.96, (ID_ROOF,))
    x0, y0, sw, sh = STORE
    w.plinth(x0 - 2, x0 + sw + 2, y0, y0 + m(0.15), (ID_CONC,))
    w.splash(x0 - 2, x0 + sw + 2, y0 + m(0.15), y0 + sh, (ID_STORE,), amount=0.16)
    w.runs(x0 - 2, x0 + sw + 2, y0 + m(0.15), y0 + sh - m(0.14), (ID_STORE,), 0.10, fall=m(0.4))
    for kind, (wd, h, cs, cb, ct) in OPENINGS.items():
        ax, ay = ITEM_ORIGIN[kind]
        rw, rh = item_size_px(kind)
        if kind.startswith("door"):
            w.door(ax + m(cs), ax + m(cs + wd), ay, ay + m(h), (ID_DOOR, ID_FRAME, ID_STORE),
                   handle=(ax + m(cs + wd - 0.1), ay + m(1.0)))
        else:
            w.add("D", ax - 2, ax + rw + 2, ay - 2, ay + m(F), lambda Y, X, nz: 0.10
                  + 0.12 * atlas.smoothstep(0.2, 1.4, nz("short")), (ID_FRAME,))
    return w


def paint(ss=atlas.SS):
    """Paint once: ids, shade, AO and height. Colour comes later, per variant."""
    check_regions()
    c = atlas.Canvas(ATLAS, ss, PPM)
    for k in range(UNITS):
        paint_panel(c, k)
    paint_slats(c)
    paint_roof(c)
    paint_fascia(c)
    c.paint(0, ATLAS, CONC_Y0 - 3, CONC_Y0 + CONC_H + 3, ID_CONC, 1.0, 1.0, height=0.0)
    for kind in OPENINGS:
        paint_opening(c, kind)
    paint_store_wall(c, STORE, PPM)
    paint_store_wall(c, STORE_FAR, FAR_PPM, door=True)
    paint_balcony_far(c)
    for side, items in (("front", FRONT_UNIT), ("rear", REAR_UNIT)):
        for k in range(UNITS):
            paint_bay(c, BAYS[side][k], k, items)
    atlas.paint_patches(c, PATCHES, {
        "frame": (ID_FRAME, 1.0, 1.0), "soffit": (ID_METAL, 0.92, 0.85),
        "reveal": (ID_FRAME, 0.84, 0.7), "blank": (ID_BLANK, 1.0, 0.5),
        "tread": (ID_CONC, 1.0, 1.0), "cap": (ID_CAP, 1.0, 1.0),
        "barge": (ID_METAL, 1.0, 1.0), "flue": (ID_BLANK, 0.45, 0.35),
        "timber": (ID_TIMBER, 0.98, 1.0), "store_top": (ID_CAP, 0.92, 1.0),
        "steel": (ID_METAL, 1.0, 1.0)})
    c.check_bands(BAND_IDS)

    c.shade *= 1.0 + 0.022 * atlas.noise(c, 3, 40.0) + 0.012 * atlas.noise(c, 4, 8.0)
    up = np.isin(c.mid, ID_BOARD)
    grain = atlas.noise(c, 5, 0.35, 50.0)                 # along the upright boards
    c.shade[up] *= 1.0 + 0.022 * grain[up]
    c.height[up] += 0.0003 * grain[up]
    lying = np.isin(c.mid, (ID_STORE, ID_TIMBER))
    grain = atlas.noise(c, 6, 50.0, 0.35)                 # and along the slats
    c.shade[lying] *= 1.0 + 0.035 * grain[lying]
    c.height[lying] += 0.0004 * grain[lying]
    cast = c.mid == ID_CONC
    pores = atlas.noise(c, 9, 0.8)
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
    for i, col in zip(ID_BOARD, pal["boards"]):
        t[i] = col
    t[ID_ROOF] = pal["roof"]
    t[ID_METAL] = np.array(pal["roof"], np.float32) + 4.0
    t[ID_DOOR], t[ID_STORE], t[ID_TIMBER] = pal["door"], pal["store"], pal["timber"]
    return t


def export(out_dir, ss=atlas.SS):
    c = paint(ss)
    cav = atlas.cavity(c, radius_px=1.5, depth_m=0.012)
    c.weather.dust(cav, ID_BOARD + (ID_STORE, ID_TIMBER), amount=0.12)
    rough = 0.04 * atlas.noise(c, 13, 20.0)
    rough[c.mid == ID_ROOF] *= 0.25          # stretched down the slope it reads as bands
    path = os.path.join(out_dir, ASSET)
    written = [atlas.save(atlas.orm(c, SURFACE, rough, 0.5 * cav), path + "_orm.png"),
               atlas.save(atlas.normal_map(c, flat_ids=(ID_GLASS,)), path + "_normal.png"),
               atlas.save(glazing.night_rooms(atlas.coverage(c, ID_GLASS) > 0,
                                              atlas.emission(c, ID_GLASS)),
                          path + "_emission.png")]
    glass = atlas.coverage(c, ID_GLASS) >= 0.5
    for v in VARIANTS:
        rgb = glazing.rooms(glass, atlas.albedo(c, lut(v), grime=0.25 * cav))
        written.append(atlas.save(rgb, "%s_albedo_%s.png" % (path, v)))
    return written


if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    if len(sys.argv) > 1 and sys.argv[1] == "export":
        for p in export(os.path.join(here, "export")):
            print(p)
    else:
        print(__doc__)
