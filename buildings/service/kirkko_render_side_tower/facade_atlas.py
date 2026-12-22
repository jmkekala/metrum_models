# SPDX-License-Identifier: GPL-3.0-or-later

"""Albedo, ORM, normal and emission atlas for kirkko_render_side_tower, and
the layout build.py maps into.

build.py imports the levels, openings and region rects from here, so the pixel
layout and the UVs cannot drift apart. Importing this module only defines those
constants; the painting runs when paint() is called and is rasterised by
scripts/atlas.py (numpy and scipy; Pillow to save).

    python3 facade_atlas.py export      # writes every map into ./export

A trim sheet, rows from the bottom:

    y    3 ..  106   BASE    granite plinth and the render's foot, z 0 .. 1.61
    y  106 ..  420   RENDER  lime render, periodic in V every 4.91 m
    y  442 ..  648   ROOF    standing-seam sheet, periodic in V every 3.22 m
    y  660 ..  670   RIDGE   the ridge capping, one side of it
    y  676 ..  694   FASCIA  the eave board with its gutter
    y  704 .. 1022   unique  openings, belfry, portal, copper, patches

Every band spans the full width and tiles in U. BASE's top rows are RENDER's
last rows with the ground's dirt added, and RENDER stands on them, so a wall
runs from the ground to 6.52 m, the nave's whole height, on one strip, and from
there up RENDER repeats. The dark roof bands lie between the render and the
openings, and the pipe strip in the middle of the dark, so no coarse mip bleeds
white into a downpipe.
"""

import os
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                "..", "..", "..", "scripts"))
import atlas  # noqa: E402
import glazing  # noqa: E402
import weathering  # noqa: E402

ASSET = "kirkko_render_side_tower"
ATLAS = 1024
PPM = 64.0

# --------------------------------------------------------------- atlas bands
BASE_Y0, PLINTH_PX, FOOT_PX = 3, 39, 64                 # whole pixels
REN_Y0, REN_P, REN_PAD = 106, 314, 10             # REN_Y0: on BASE's top row
ROOF_Y0, ROOF_P, ROOF_PAD = 442, 206, 8
RIDGE_Y0, RIDGE_H = 660.0, 10.0
FASC_Y0, FASC_H = 676.0, 18.0
GUTTER_PX = 8.0
PIPE_STRIP = (FASC_Y0 + FASC_H - 1 - GUTTER_PX / 2.0 - 2.5,
              FASC_Y0 + FASC_H - 1 - GUTTER_PX / 2.0 + 2.5)
UNI = 704.0

# ------------------------------------------------------------ levels, metres
Z_PLINTH = PLINTH_PX / PPM                      # 0.61, the granite's top
Z_BASE = (PLINTH_PX + FOOT_PX) / PPM            # 1.61, BASE's top
STOREY = REN_P / PPM                            # 4.91, the render's period
Z_WALL = Z_BASE + STOREY                        # 6.52, the nave ring's top

# ------------------------------------------------------------------ openings
# kind -> (width, height, casing side, casing below, casing above, apron): the
# apron is a stretch of render under the sill that carries its rain runs
OPENINGS = {
    "nave": (1.20, 3.80, 0.10, 0.08, 0.10, 0.50),
    "slit": (0.36, 1.20, 0.08, 0.07, 0.08, 0.36),
    "vestry": (1.00, 1.20, 0.10, 0.08, 0.10, 0.36),
    "portal": (1.90, 3.05, 0.45, 0.17, 0.48, 0.0),
    "side_door": (1.10, 2.15, 0.10, 0.17, 0.10, 0.0),
}
REVEAL = {"nave": 0.34, "slit": 0.20, "vestry": 0.18, "portal": 0.42, "side_door": 0.22,
          "round": 0.30, "belfry": 0.26}
PORTAL_OUT = 0.16               # the stone surround stands proud of the render
LEAF_W, LEAF_H = 1.80, 2.40     # the main pair, clear
SIDE_W, SIDE_H = 1.00, 2.10
TRANSOM = 0.10                  # the bar between the pair and its lights
ROUND_D, ROUND_CASING = 1.60, 0.15
NAVE_LIGHTS = (4, 12)           # across, up

BELFRY_W, BELFRY_H = 4.76, 3.38          # one face, from the ledge to the soffit
SLOT_W, SLOT_H, SLOT_SILL = 0.60, 2.30, 0.46
SLOT_X = (-1.28, 0.0, 1.28)
PYRAMID_B, PYRAMID_S = 5.44, 4.70        # one copper face: base, slope length
COPPER_PPM = 32.0

ITEM_ORIGIN = {"nave": (6.0, UNI), "portal": (417.0, UNI), "side_door": (788.0, 840.0),
               "slit": (881.0, 840.0), "vestry": (922.0, UNI)}
ROUND = (788.0, UNI, (ROUND_D + 2 * ROUND_CASING) * PPM, (ROUND_D + 2 * ROUND_CASING) * PPM)
BELFRY = (104.0, UNI, BELFRY_W * PPM, BELFRY_H * PPM)
COPPER = (605.0, UNI, PYRAMID_B * COPPER_PPM, PYRAMID_S * COPPER_PPM)
PAVE = (922.0, 830.0, 96.0, 96.0)        # a 1.5 m bay of the landing
PATCHES = {name: (108.0 + 18.0 * i, 950.0, 8.0, 8.0) for i, name in enumerate((
    "reveal", "soffit", "verge_soffit"))}
PATCHES.update({name: (609.0 + 18.0 * (i % 8), 886.0 + 18.0 * (i // 8), 8.0, 8.0)
                for i, name in enumerate((
                    "copper", "copper_edge", "cross", "sill", "metal", "blank", "guard",
                    "portal_reveal"))})


def item_size_px(kind):
    w, h, cs, cb, ct, ap = OPENINGS[kind]
    return (w + 2.0 * cs) * PPM, (h + cb + ct + ap) * PPM


# -------------------------------------------------------------- material ids
(ID_BLANK, ID_STONE, ID_RENDER, ID_SMOOTH, ID_ROOF, ID_METAL, ID_SASH, ID_GLASS, ID_DOOR,
 ID_COPPER, ID_LOUVRE, ID_GAP, ID_HANDLE, ID_CROSS, ID_PORTAL) = range(15)
SURFACE = {
    ID_BLANK: (0.95, 0.0), ID_STONE: (0.82, 0.0), ID_RENDER: (0.92, 0.0),
    ID_SMOOTH: (0.84, 0.0), ID_ROOF: (0.64, 0.0), ID_METAL: (0.48, 0.0),
    ID_SASH: (0.50, 0.0), ID_GLASS: (0.08, 0.0), ID_DOOR: (0.52, 0.0),
    ID_COPPER: (0.66, 0.0), ID_LOUVRE: (0.72, 0.0), ID_GAP: (0.95, 0.0),
    ID_HANDLE: (0.34, 0.80), ID_CROSS: (0.50, 0.30), ID_PORTAL: (0.74, 0.0),
}

# ------------------------------------------------------------------ palettes
PATINA = (99, 125, 111)
VARIANTS = {
    "white": {"wall": (224, 221, 211), "smooth": (232, 229, 220), "roof": (76, 62, 52),
              "metal": (72, 60, 51), "door": (98, 66, 42)},
    "cream": {"wall": (218, 203, 168), "smooth": (230, 222, 202), "roof": (52, 52, 53),
              "metal": (52, 52, 53), "door": (86, 58, 40)},
    "pale_apricot": {"wall": (214, 180, 147), "smooth": (229, 214, 194),
                     "roof": (112, 63, 49), "metal": (104, 60, 48), "door": (78, 56, 42)},
    "light_grey": {"wall": (166, 167, 163), "smooth": (214, 213, 206), "roof": PATINA,
                   "metal": (96, 122, 108), "door": (84, 62, 46)},
}
DEFAULT_VARIANT = "white"
FIXED = {
    ID_GLASS: glazing.BASE, ID_STONE: (136, 134, 130), ID_SASH: (176, 176, 167),
    ID_COPPER: PATINA, ID_LOUVRE: (62, 56, 49), ID_GAP: (26, 25, 24),
    ID_HANDLE: (150, 134, 100), ID_CROSS: (62, 58, 50), ID_PORTAL: (150, 148, 143),
    ID_BLANK: (52, 52, 52),
}
BAND_IDS = {
    "BASE": ((0, 42), {ID_STONE}),
    "RENDER": ((42, 432), {ID_RENDER}),
    "ROOF": ((433, 657), {ID_ROOF}),
    "RIDGE": ((658, 672), {ID_ROOF}),
    "FASCIA": ((674, 696), {ID_METAL}),
}

# --------------------------------------------------------------- relief, metres
ROUGH = 0.0016                  # the lime render's hand-floated relief, one sigma
CASING_H, SILL_H, SASH_H = 0.012, 0.040, 0.022
GUTTER_R = 0.070
SEAMS = 27                      # standing seams round the 16 m sheet: 0.59 m
SEAM_H, SEAM_W = 0.028, 2.4
BAR_PX = 1.7                    # a glazing bar, 27 mm


def m(v):
    """Metres -> pixels."""
    return v * PPM


# =================================================================== bands
def paint_base(c):
    """Two courses of dressed granite; the render's foot over them is copied
    from RENDER by copy_foot() once that band is closed."""
    y0, top = BASE_Y0, BASE_Y0 + PLINTH_PX
    c.paint(0, ATLAS, y0 - 3, top, ID_STONE, 1.0, 1.0, height=0.0)
    sy, sx, Y, X = c.field(0, ATLAS, y0 - 3, top)
    split = y0 + 21.0
    k = (Y >= split).astype(np.int64)
    n = 16                                        # blocks round the sheet, 1 m
    p = ATLAS / n
    x = X / p + 0.5 * k
    i = np.floor(x).astype(np.int64) % n
    # block widths vary by moving each joint a little
    jit = 0.22 * (atlas.hash_unit(3, k, i) - 0.5)
    f = (x - np.floor(x) - jit) * p
    lo = np.where(k == 0, y0 - 3.0, split)
    hi = np.where(k == 0, split, float(top))
    joint = (np.abs(f) < 0.55) | (Y - lo < 0.5 * (k > 0)) | (hi - Y < 0.5)
    left = np.where(f < 0, i - 1, i) % n
    tone = 1.0 + 0.20 * (atlas.hash_unit(4, k, left) - 0.5)
    d = np.minimum(np.abs(f), np.minimum(Y - lo + 3.0 * (k == 0), hi - Y))
    c.shade[sy, sx] = np.where(joint, 0.70, tone)
    c.ao[sy, sx] = np.where(joint, 0.70, 1.0)
    c.height[sy, sx] = 0.012 * np.clip(d / 1.6, 0.0, 1.0)


def paint_render(c):
    c.paint(0, ATLAS, REN_Y0 - FOOT_PX, REN_Y0 + REN_P + REN_PAD, ID_RENDER, 1.0, 1.0, height=0.0)


def render_grain(c):
    """Lime render on every sample of ID_RENDER, bands and regions alike: a
    fine float grain, and the slow unevenness of a hand-worked wall."""
    on = c.mid == ID_RENDER
    fine = 0.70 * atlas.noise(c, 21, 0.9) + 0.50 * atlas.noise(c, 22, 2.6)
    c.height[on] += ROUGH * fine[on]
    slow = atlas.noise(c, 24, 30.0)
    trowel = atlas.noise(c, 25, 10.0, 12.0)
    c.shade[on] *= (1.0 + 0.012 * fine + 0.017 * slow + 0.012 * trowel)[on]
    c.height[on] += 0.0016 * trowel[on]


def close_band(c, y0, p, n, pad):
    """Make a band periodic in V: its last *n* rows fade into its first rows
    mirrored, in every channel and weathering field, then its gutters."""
    s = c.ss
    k, lo, hi = n * s, y0 * s, (y0 + p) * s
    w = atlas.smoothstep(0.0, 1.0, (np.arange(k) + 0.5) / k)[:, None].astype(np.float32)
    for a in (c.shade, c.ao, c.height) + tuple(c.weather.f.values()):
        a[hi - k:hi] = a[hi - k:hi] * (1.0 - w) + a[lo:lo + k][::-1] * w
    atlas.pad_periodic(c, y0, p, pad)


def copy_foot(c):
    """The render's foot: RENDER's last FOOT_PX rows, so the wall is unbroken
    where it passes from one band to the other."""
    s = c.ss
    a, n = (BASE_Y0 + PLINTH_PX) * s, FOOT_PX * s
    b = (REN_Y0 + REN_P) * s
    for arr in (c.mid, c.shade, c.ao, c.height) + tuple(c.weather.f.values()):
        arr[a:a + n] = arr[b - n:b]
    # the drip where the render stops over the granite
    c.mul(0, ATLAS, BASE_Y0 + PLINTH_PX - 1.0, BASE_Y0 + PLINTH_PX, 0.72, ao=0.70)


def paint_roof(c):
    """Standing-seam sheet: a folded seam every 0.59 m, one cross welt a tray
    in each period, stepped from tray to tray."""
    a, b = ROOF_Y0 - ROOF_PAD, ROOF_Y0 + ROOF_P + ROOF_PAD
    c.paint(0, ATLAS, a, b, ID_ROOF, 1.0, 1.0, height=0.0)
    sy, sx, Y, X = c.field(0, ATLAS, ROOF_Y0, ROOF_Y0 + ROOF_P)
    p = ATLAS / SEAMS
    k = np.floor(X / p).astype(np.int64) % SEAMS
    f = X - np.floor(X / p) * p
    d = np.minimum(f, p - f)
    welt = 30.0 + 140.0 * atlas.hash_unit(41, k)
    e = np.abs(Y - ROOF_Y0 - welt)
    shade = 1.0 + 0.09 * (atlas.hash_unit(42, k, (Y - ROOF_Y0 > welt).astype(np.int64)) - 0.5)
    shade = np.where(e < 0.8, shade * 0.82, shade)
    side = atlas.smoothstep(SEAM_W + 2.5, SEAM_W * 0.5, d)
    c.shade[sy, sx] = shade * (1.0 - 0.20 * side)
    c.ao[sy, sx] = 1.0 - 0.20 * side
    c.height[sy, sx] = SEAM_H * atlas.smoothstep(SEAM_W * 0.75, SEAM_W * 0.25, d) + \
        0.004 * (e < 1.2)


def paint_ridge(c):
    y0, h = RIDGE_Y0, RIDGE_H
    c.paint(0, ATLAS, y0 - 2, y0 + h + 2, ID_ROOF, 0.94, 1.0, height=0.03)
    c.paint(0, ATLAS, y0 - 2, y0 + 1, ID_ROOF, 0.66, 0.75, height=0.0)
    for k in range(8):
        c.mul(k * 128.0 + 40.0, k * 128.0 + 40.9, y0, y0 + h + 2, 0.78, ao=0.85)


def paint_fascia(c):
    """The eave's edge: a sheet-clad board with a half-round gutter on it."""
    y0, top = FASC_Y0, FASC_Y0 + FASC_H
    c.paint(0, ATLAS, y0 - 2, top + 2, ID_METAL, 0.94, 1.0, height=0.0)
    c.paint(0, ATLAS, y0 - 2, y0 + 1, ID_METAL, 0.76, 0.8)
    g0 = top - 1 - GUTTER_PX
    sy, sx, Y, X = c.field(0, ATLAS, g0, top - 1)
    u = 2.0 * (Y - g0) / GUTTER_PX - 1.0
    c.height[sy, sx] = GUTTER_R * np.sqrt(np.clip(1.0 - u * u, 0.0, 1.0))
    hang = (X % 64.0) < 2.0
    c.shade[sy, sx] = np.where(hang, 0.80, 1.0)
    c.paint(0, ATLAS, g0 - 1, g0 + 1, ID_METAL, 0.72, 0.75)
    c.paint(0, ATLAS, top - 1, top + 2, ID_METAL, 0.80, height=0.0)


# ================================================================ openings
def _lights(c, x0, x1, y0, y1, nx, ny, frame, bar=BAR_PX, strong=()):
    """A sash of *nx* x *ny* small lights: a frame, then bars; *strong* are the
    horizontal bars, counted from the foot, that divide its casements."""
    c.paint(x0, x1, y0, y1, ID_SASH, 1.0, 1.0)
    c.bevel(x0, x1, y0, y1, SASH_H, 1.0)
    a0, a1, b0, b1 = x0 + frame, x1 - frame, y0 + frame, y1 - frame
    c.paint(a0, a1, b0, b1, ID_GLASS, 1.0, 0.92, height=0.0)
    c.mul(a0, a1, b1 - 1.2, b1, 0.80, ao=0.78)
    for i in range(1, nx):
        w = bar * (1.7 if nx % 2 == 0 and i == nx // 2 else 1.0)
        x = a0 + (a1 - a0) * i / nx
        c.paint(x - w / 2, x + w / 2, b0, b1, ID_SASH, 0.96, 0.95, height=0.6 * SASH_H)
    for j in range(1, ny):
        w = bar * (1.9 if j in strong else 1.0)
        y = b0 + (b1 - b0) * j / ny
        c.paint(a0, a1, y - w / 2, y + w / 2, ID_SASH, 0.96, 0.95, height=0.6 * SASH_H)


def _boards(c, x0, x1, y0, y1, n, h=0.0):
    """Upright tongued boards."""
    c.paint(x0, x1, y0, y1, ID_DOOR, 1.0, 1.0, height=h)
    for k in range(n):
        a, b = x0 + (x1 - x0) * k / n, x0 + (x1 - x0) * (k + 1) / n
        c.mul(a, b, y0, y1, 1.0 + 0.10 * (float(atlas.hash_unit(51, k, n)) - 0.5))
        if k:
            c.paint(a - 0.4, a + 0.4, y0, y1, ID_DOOR, 0.66, 0.8, height=h - 0.006)


def paint_portal(c, x0, y0, ox0, ox1, oy0, oy1, rw, rh):
    """Dressed stone jambs and lintel round the pair and its transom lights."""
    c.paint(x0 - 2, x0 + rw + 2, y0 - 2, y0 + rh + 2, ID_PORTAL, 1.0, 1.0, height=0.0)
    rows = [y0 + rh - m(0.48) - k * m(0.62) for k in range(6)]
    for k, y in enumerate(rows):
        for side, (a, b) in enumerate(((x0 - 2, ox0), (ox1, x0 + rw + 2))):
            c.mul(a, b, y - m(0.62), y, 1.0 + 0.13 * (float(atlas.hash_unit(61, k, side)) - 0.5))
            c.mul(a, b, y - 0.5, y + 0.4, 0.70, ao=0.75)
            c.lift(a, b, y - 0.7, y + 0.6, -0.006)
    for k, x in enumerate((ox0 + m(0.55), ox1 - m(0.55))):
        c.mul(x - 0.45, x + 0.45, oy1, y0 + rh + 2, 0.70, ao=0.75)
        c.lift(x - 0.6, x + 0.6, oy1, y0 + rh + 2, -0.006)
    # a plain fillet round the opening
    for a, b, p, q in ((ox0 - m(0.07), ox0, oy0, oy1 + m(0.07)), (ox1, ox1 + m(0.07), oy0, oy1 + m(0.07)),
                       (ox0, ox1, oy1, oy1 + m(0.07))):
        c.mul(a, b, p, q, 0.90, ao=0.88)
        c.lift(a, b, p, q, -0.012)
    # the frame, the transom lights, the pair
    c.paint(ox0, ox1, oy0, oy1, ID_DOOR, 0.86, 0.9, height=0.0)
    head = oy0 + m(LEAF_H)
    fr = (ox1 - ox0 - m(LEAF_W)) / 2.0
    _lights(c, ox0 + fr, ox1 - fr, head + m(TRANSOM), oy1 - fr, 6, 1, 1.6)
    c.paint(ox0, ox1, head, head + m(TRANSOM), ID_DOOR, 0.96, 1.0, height=0.020)
    c.mul(ox0, ox1, head - 1.0, head, 0.60, ao=0.7)
    mid = (ox0 + ox1) / 2.0
    for a, b, s in ((ox0 + fr, mid, 1), (mid, ox1 - fr, -1)):
        _boards(c, a, b, oy0, head - 1.0, 5)
        # four square panels to a leaf, raised and bordered
        pw = (b - a) - 2 * m(0.13)
        ph = (head - oy0 - m(0.30) - 3 * m(0.09)) / 4.0
        for r in range(4):
            y = oy0 + m(0.20) + r * (ph + m(0.09))
            c.mul(a + m(0.13) - 1.0, a + m(0.13) + pw + 1.0, y - 1.0, y + ph + 1.0, 0.62, ao=0.75)
            c.paint(a + m(0.13), a + m(0.13) + pw, y, y + ph, ID_DOOR, 1.05, 1.0)
            c.bevel(a + m(0.13), a + m(0.13) + pw, y, y + ph, 0.022, 3.0)
        x = mid - s * m(0.075)
        c.paint(x - 0.9, x + 0.9, oy0 + m(0.98), oy0 + m(1.30), ID_HANDLE, 1.0, 1.0, height=0.045)
        c.paint(a + 1.0, b - 1.0, oy0 + 1, oy0 + m(0.14), ID_HANDLE, 0.60, 0.9, height=0.012)
    c.mul(mid - 0.5, mid + 0.5, oy0, head, 0.45, ao=0.6)
    c.mul(ox0, ox1, oy1 - 1.4, oy1, 0.75, ao=0.75)


def paint_opening(c, kind):
    """One opening's region: an apron of render, its casing and sheet sill, and
    what closes it."""
    x0, y0 = ITEM_ORIGIN[kind]
    w, h, cs, cb, ct, ap = OPENINGS[kind]
    rw, rh = item_size_px(kind)
    ox0, ox1 = x0 + m(cs), x0 + m(cs + w)
    oy0, oy1 = y0 + m(ap + cb), y0 + m(ap + cb + h)
    if kind == "portal":
        paint_portal(c, x0, y0, ox0, ox1, oy0, oy1, rw, rh)
        return
    c.paint(x0 - 2, x0 + rw + 2, y0 - 2, y0 + rh + 2, ID_RENDER, 1.0, 1.0, height=0.0)
    y1 = y0 + m(ap)
    c.paint(x0 - 2, x0 + rw + 2, y1, y0 + rh + 2, ID_SMOOTH, 1.0, 1.0)
    c.bevel(x0, x0 + rw, y1, y0 + rh, CASING_H, 0.8)
    c.mul(x0 - 2, x0 + 0.6, y1, y0 + rh + 2, 0.90, ao=0.9)
    c.mul(x0 + rw - 0.6, x0 + rw + 2, y1, y0 + rh + 2, 0.90, ao=0.9)
    if kind == "side_door":
        c.paint(x0 - 2, x0 + rw + 2, y0 - 2, oy0, ID_STONE, 0.96, 0.95, height=0.0)
        c.paint(ox0, ox1, oy0, oy1, ID_DOOR, 0.86, 0.9, height=0.0)
        a, b = ox0 + m((w - SIDE_W) / 2.0), ox1 - m((w - SIDE_W) / 2.0)
        top = oy0 + m(SIDE_H)
        _boards(c, a, b, oy0, top, 7, 0.012)
        for y in (oy0 + m(0.32), oy0 + m(1.72)):        # iron strap hinges
            c.paint(a + 1, a + m(0.72), y, y + 2.4, ID_CROSS, 1.0, 0.95, height=0.020)
        c.paint(b - m(0.13), b - m(0.07), oy0 + m(0.92), oy0 + m(1.12), ID_HANDLE, 0.9, 1.0,
                height=0.03)
        c.mul(a - 0.5, a + 0.3, oy0, top, 0.55, ao=0.7)
        c.mul(b - 0.3, b + 0.5, oy0, top, 0.55, ao=0.7)
        c.mul(ox0, ox1, oy1 - 1.2, oy1, 0.70, ao=0.72)
        return
    c.paint(x0 - 2, x0 + rw + 2, y1, oy0, ID_METAL, 1.0, 1.0)
    c.bevel(x0, x0 + rw, y1, oy0, SILL_H, 1.0)
    c.mul(x0 - 2, x0 + rw + 2, y1 - 1.6, y1, 0.74, ao=0.70)
    if kind == "nave":
        _lights(c, ox0, ox1, oy0, oy1, *NAVE_LIGHTS, 2.6, strong=(4, 8))
    elif kind == "slit":
        _lights(c, ox0, ox1, oy0, oy1, 1, 4, 2.0)
    else:
        _lights(c, ox0, ox1, oy0, oy1, 4, 4, 2.6)


def paint_round(c):
    """The gable's round window: a smooth ring, and small square lights."""
    x, y, w, _h = ROUND
    cx, cy, r = x + w / 2.0, y + w / 2.0, m(ROUND_D / 2.0)
    c.paint(x - 2, x + w + 2, y - 2, y + w + 2, ID_RENDER, 1.0, 1.0, height=0.0)
    c.disc(cx, cy, r + m(ROUND_CASING), ID_SMOOTH, 1.0, 1.0, height=CASING_H)
    c.disc(cx, cy, r + m(ROUND_CASING) + 0.6, shade=0.88, inner=r + m(ROUND_CASING) - 0.3)
    c.disc(cx, cy, r + 1.0, ID_SASH, 1.0, 1.0, height=SASH_H)
    c.disc(cx, cy, r - 2.8, ID_GLASS, 1.0, 0.92, height=0.0)
    q = r - 2.8

    def bars(X, Y):
        dx, dy = X - cx, Y - cy
        p = 2.0 * r / 6.0
        near = lambda d: np.abs(d - p * np.round(d / p))  # noqa: E731
        main = (np.abs(dx) < 1.4) | (np.abs(dy) < 1.4)
        return ((near(dx) < BAR_PX / 2) | (near(dy) < BAR_PX / 2) | main) & \
            (np.hypot(dx, dy) < q)
    c.shape(x, x + w, y, y + w, bars, ID_SASH, 0.96, 0.95, height=0.6 * SASH_H)


def paint_belfry(c):
    """One face of the bell stage: render, and three slots of dark louvres on
    sheet sills. The near tiers recess the slots; the far ones use it whole."""
    x, y, w, h = BELFRY
    c.paint(x - 2, x + w + 2, y - 2, y + h + 2, ID_RENDER, 1.0, 1.0, height=0.0)
    for s in SLOT_X:
        a, b = x + w / 2.0 + m(s - SLOT_W / 2.0), x + w / 2.0 + m(s + SLOT_W / 2.0)
        lo, hi = y + m(SLOT_SILL), y + m(SLOT_SILL + SLOT_H)
        c.paint(a - m(0.07), b + m(0.07), lo - m(0.09), hi + m(0.07), ID_SMOOTH, 1.0, 1.0)
        c.bevel(a - m(0.07), b + m(0.07), lo - m(0.09), hi + m(0.07), CASING_H, 0.8)
        c.paint(a - m(0.09), b + m(0.09), lo - m(0.10), lo, ID_COPPER, 0.92, 1.0, height=0.035)
        c.mul(a - m(0.09), b + m(0.09), lo - m(0.10) - 1.2, lo - m(0.10), 0.74, ao=0.7)
        c.paint(a, b, lo, hi, ID_GAP, 1.0, 0.5, height=-0.02)
        n = 13
        p = (hi - lo) / n
        for k in range(n):
            v = lo + k * p
            tone = 0.94 + 0.12 * float(atlas.hash_unit(71, k, int(a)))
            c.paint(a + 1.2, b - 1.2, v + 0.42 * p, v + p, ID_LOUVRE, tone * 0.80, 0.80, height=0.0)
            c.paint(a + 1.2, b - 1.2, v + 0.42 * p, v + 0.62 * p, ID_LOUVRE, tone, 0.95, height=0.02)
        c.mul(a, b, hi - 2.5, hi, 0.70, ao=0.6)


def paint_copper(c):
    """One face of the pyramid, seams running up it, at half density."""
    x, y, w, h = COPPER
    c.paint(x - 2, x + w + 2, y - 2, y + h + 2, ID_COPPER, 1.0, 1.0, height=0.0)
    n = 9
    p = w / n
    sy, sx, Y, X = c.field(x, x + w, y, y + h)
    k = np.floor((X - x) / p).astype(np.int64)
    f = X - x - k * p
    d = np.minimum(f, p - f)
    welt = h * (0.15 + 0.45 * atlas.hash_unit(81, k))
    e = np.abs(Y - y - welt)
    shade = 1.0 + 0.12 * (atlas.hash_unit(82, k, (Y - y > welt).astype(np.int64)) - 0.5)
    seam = atlas.smoothstep(1.8, 0.6, d)
    # the hips' welts, where two faces meet
    hip = np.abs(np.abs(X - x - w / 2.0) - (w / 2.0) * (1.0 - (Y - y) / h))
    seam = np.maximum(seam, atlas.smoothstep(2.4, 1.0, hip))
    c.shade[sy, sx] = np.where(e < 0.6, 0.84, 1.0) * shade * (1.0 - 0.18 * seam)
    c.height[sy, sx] = 0.014 * seam


def paint_pave(c):
    """Granite slabs of the landing, 0.75 m."""
    x, y, w, h = PAVE
    c.paint(x - 2, x + w + 2, y - 2, y + h + 2, ID_STONE, 1.04, 1.0, height=0.0)
    for i in range(2):
        for j in range(2):
            c.mul(x + i * w / 2 - 2 * (i == 0), x + (i + 1) * w / 2 + 2 * i,
                  y + j * h / 2 - 2 * (j == 0), y + (j + 1) * h / 2 + 2 * j,
                  1.0 + 0.14 * (float(atlas.hash_unit(91, i, j)) - 0.5))
    c.mul(x + w / 2 - 0.5, x + w / 2 + 0.5, y - 2, y + h + 2, 0.72, ao=0.8)
    c.mul(x - 2, x + w + 2, y + h / 2 - 0.5, y + h / 2 + 0.5, 0.72, ao=0.8)
    c.mul(x - 2, x + 0.5, y - 2, y + h + 2, 0.72, ao=0.8)


def paint_patches(c):
    atlas.paint_patches(c, PATCHES, {
        "reveal": (ID_RENDER, 0.90, 0.80), "soffit": (ID_SMOOTH, 0.84, 0.74),
        "verge_soffit": (ID_SMOOTH, 0.80, 0.70),
        "copper": (ID_COPPER, 0.96, 1.0), "copper_edge": (ID_COPPER, 0.80, 0.95),
        "cross": (ID_CROSS, 1.0, 1.0), "sill": (ID_METAL, 1.0, 0.9),
        "metal": (ID_METAL, 1.05, 0.95), "blank": (ID_BLANK, 1.0, 0.5),
        "guard": (ID_ROOF, 0.80, 0.95), "portal_reveal": (ID_PORTAL, 0.86, 0.80)}, bleed=4)


# ================================================================== checks
def check_regions():
    rects = {k: ITEM_ORIGIN[k] + item_size_px(k) for k in OPENINGS}
    rects.update(PATCHES)
    rects.update({"round": ROUND, "belfry": BELFRY, "copper_face": COPPER, "pave": PAVE})
    bad = atlas.region_problems(rects, ATLAS, bands_top=FASC_Y0 + FASC_H)
    if bad:
        raise ValueError("atlas layout: " + "; ".join(bad))


def weather_walls(w):
    """The weather that repeats with the bands or follows an opening; the
    ground's own goes on in weather_foot(), after the foot is copied."""
    w.grime()
    w.fade((ID_RENDER, ID_DOOR), amount=0.07)
    w.wash((ID_RENDER,), amount=0.020)
    w.add("D", 0, ATLAS, ROOF_Y0 - ROOF_PAD, ROOF_Y0 + ROOF_P + ROOF_PAD,
          lambda Y, X, nz: 0.09 * atlas.smoothstep(0.0, 1.5, nz("long")) + 0.03 * nz("big"),
          (ID_ROOF,))
    w.add("F", 0, ATLAS, ROOF_Y0 - ROOF_PAD, ROOF_Y0 + ROOF_P + ROOF_PAD,
          lambda Y, X, nz: 0.05 + 0.05 * nz("big"), (ID_ROOF,))
    g0 = FASC_Y0 + FASC_H - 1 - GUTTER_PX
    w.add("D", 0, ATLAS, g0, g0 + 4, lambda Y, X, nz: 0.06 + 0.08 * nz("blotch"), (ID_METAL,))
    for kind, (wd, h, cs, cb, ct, ap) in OPENINGS.items():
        x0, yb = ITEM_ORIGIN[kind]
        rw, rh = item_size_px(kind)
        ox0, ox1 = x0 + m(cs), x0 + m(cs + wd)
        oy0, oy1 = yb + m(ap + cb), yb + m(ap + cb + h)
        if ap:
            top = yb + m(ap)
            w.window(x0, top, rw, rh - m(ap), oy0, oy1, 2.6, (ID_SMOOTH, ID_METAL), (ID_SASH,))
            # rain leaves a sill at its two ends first
            w.runs(x0, x0 + rw, yb - 2, top, (ID_RENDER,), 0.34, fall=m(0.15), lo=0.0, hi=1.8)
            for cx in (x0 + 3.0, x0 + rw - 3.0):
                w.add("D", x0 - 2, x0 + rw + 2, yb - 2, top, lambda Y, X, nz, cx=cx, top=top:
                      0.30 * np.exp(-((X - cx) / 2.6) ** 2 - (top - Y) / m(0.16)), (ID_RENDER,))
        elif kind == "portal":
            w.splash(x0 - 2, x0 + rw + 2, yb + m(0.15), yb + rh, (ID_PORTAL,), amount=0.16)
            w.runs(x0 - 2, x0 + rw + 2, yb + rh - m(0.48), yb + rh + 2, (ID_PORTAL,), 0.18,
                   fall=12.0)
            for x in (-0.5, 0.5):
                w.spot((ox0 + ox1) / 2.0 + x * m(0.15), oy0 + m(1.1), 5.0, (ID_DOOR,), 0.12)
            w.splash(ox0, ox1, oy0, oy1, (ID_DOOR,), amount=0.14, fall=0.15, specks=0.0)
        else:
            w.door(ox0, ox1, oy0, oy1, (ID_DOOR,), handle=(ox1 - m(0.15), oy0 + m(1.0)))
            w.splash(x0 - 2, x0 + rw + 2, oy0, oy0 + m(0.8), (ID_SMOOTH,), amount=0.16)
    # the bell stage: dust under the copper eave, runs under the slots' sills
    x, y, bw, bh = BELFRY
    w.shelter(x - 2, x + bw + 2, y + bh - m(0.55), y + bh, (ID_RENDER,), amount=0.12, top=y + bh + 2)
    w.runs(x - 2, x + bw + 2, y + bh - m(0.9), y + bh + 2, (ID_RENDER,), 0.10, fall=m(0.30))
    for s in SLOT_X:
        a, b = x + bw / 2.0 + m(s - SLOT_W / 2 - 0.09), x + bw / 2.0 + m(s + SLOT_W / 2 + 0.09)
        for field, k in (("D", 0.20), ("G", 0.16)):
            w.runs(a, b, y - 2, y + m(SLOT_SILL - 0.10), (ID_RENDER,), k, fall=m(0.20),
                   lo=-0.4, hi=1.6)
    w.add("D", *_box(COPPER), lambda Y, X, nz: 0.10 * nz("blotch") + 0.10 * atlas.smoothstep(
        0.2, 1.6, nz("runs")), (ID_COPPER,))
    w.add("D", *_box(PAVE), lambda Y, X, nz: 0.06 + 0.12 * nz("blotch"), (ID_STONE,))


def _box(rect):
    x, y, w, h = rect
    return x - 2, x + w + 2, y - 2, y + h + 2


def weather_foot(w):
    """What the ground throws up: over the granite, and fading up the render."""
    y0, y1 = BASE_Y0, BASE_Y0 + PLINTH_PX
    w.plinth(0, ATLAS, y0, y1, (ID_STONE,))
    w.splash(0, ATLAS, y1, y1 + FOOT_PX - 6, (ID_RENDER,), amount=0.28, fall=0.16, specks=0.20,
             speck_fall=0.20)
    w.add("G", 0, ATLAS, y1, y1 + 30, lambda Y, X, nz: 0.12 * np.exp(-(Y - y1) / 5.0)
          * nz("big"), (ID_RENDER,))


# ================================================================ resolving
def paint(ss=atlas.SS):
    """Paint once: ids, shade, AO and height. Colour comes later, per variant."""
    check_regions()
    c = atlas.Canvas(ATLAS, ss, PPM)
    for fn in (paint_base, paint_render, paint_roof, paint_ridge, paint_fascia):
        fn(c)
    c.check_bands(BAND_IDS)
    for kind in OPENINGS:
        paint_opening(c, kind)
    paint_round(c)
    paint_belfry(c)
    paint_copper(c)
    paint_pave(c)
    paint_patches(c)
    render_grain(c)

    c.shade *= 1.0 + 0.010 * atlas.noise(c, 4, 8.0)
    wood = c.mid == ID_DOOR
    c.shade[wood] *= 1.0 + 0.07 * atlas.noise(c, 10, 0.35, 60.0)[wood]
    stone = np.isin(c.mid, (ID_STONE, ID_PORTAL))
    speck = atlas.noise(c, 9, 0.6)
    c.shade[stone] *= 1.0 + 0.055 * speck[stone]
    c.height[stone] += 0.0008 * speck[stone]
    old = c.mid == ID_COPPER
    c.shade[old] *= 1.0 + 0.05 * atlas.noise(c, 12, 5.0, 12.0)[old]
    w = weathering.Weather(c, clean=(ID_GLASS,), steel=(ID_ROOF, ID_METAL, ID_COPPER))
    weather_walls(w)
    close_band(c, REN_Y0, REN_P, 40, REN_PAD)
    close_band(c, ROOF_Y0, ROOF_P, 24, ROOF_PAD)
    copy_foot(c)
    weather_foot(w)
    c.pad()
    return c


def lut(variant):
    pal = VARIANTS[variant]
    t = np.zeros((256, 3), np.float32)
    for i, col in FIXED.items():
        t[i] = col
    for i, key in ((ID_RENDER, "wall"), (ID_SMOOTH, "smooth"), (ID_ROOF, "roof"),
                   (ID_METAL, "metal"), (ID_DOOR, "door")):
        t[i] = pal[key]
    return t


def export(out_dir, ss=atlas.SS):
    os.makedirs(out_dir, exist_ok=True)
    c = paint(ss)
    cav = atlas.cavity(c, radius_px=1.5, depth_m=0.012)
    cav[c.mid == ID_RENDER] *= 0.35       # a rendered wall is all small hollows
    c.weather.dust(cav, (ID_RENDER, ID_STONE, ID_PORTAL, ID_ROOF), 0.10)
    rough = 0.04 * atlas.noise(c, 13, 20.0)
    rough[c.mid == ID_ROOF] *= 0.2        # patches of sheen mottle a sheet roof against the sun
    path = os.path.join(out_dir, ASSET)
    written = [
        atlas.save(atlas.orm(c, SURFACE, rough, 0.5 * cav), path + "_orm.png"),
        atlas.save(atlas.normal_map(c, flat_ids=(ID_GLASS,)), path + "_normal.png"),
        atlas.save(glazing.night_rooms(atlas.coverage(c, ID_GLASS) > 0,
                                       atlas.emission(c, ID_GLASS)), path + "_emission.png")]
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
