# SPDX-License-Identifier: GPL-3.0-or-later

"""Albedo, ORM, normal and emission atlas for lamellitalo_peltikerros, and the
layout build.py maps into.

build.py imports the levels, openings, elevations and region rects from here,
so the pixel layout and the UVs cannot drift apart. Importing this module only
defines those constants; the painting runs when paint() is called and is
rasterised by scripts/atlas.py (numpy and scipy; Pillow to save).

    python3 facade_atlas.py export      # writes every map into ./export

A trim sheet, rows from the bottom:

    y    4 ..  230   RENDER  the two rendered storeys, z 0 .. 7.05: concrete
                             base, smooth render, the parapet's capping
    y  240 ..  346   METAL   standing-seam wall of the top storey, z from 6.10
    y  356 ..  456   ROOF    standing-seam roof, V up from the yard eave
    y  466 ..  480   FASCIA  the yard eave's edge with its gutter
    y  490 ..  504   EDGE    the other roof edges and the canopies' edge
    y  514 .. 1021   unique  openings, balcony glazing, niche, the far tier's
                             elevations, flat patches

Every band spans the full width and tiles in U at 64 texels/m. In V they take
32, 24 and 10.5 texels/m: smooth render and sheet that only changes across its
seams lose nothing by it, each band covers its whole height without repeating,
and the weather can follow the height from the ground.

The last tier's elevations (FAR) are not painted a second time. far_walls()
lays each one out from the finished maps, bands and openings where LOD2 has
them, and averages it down to PPM3, so the last switch keeps every colour,
roughness and lit pane at its level. LOD3 still builds the niches and the open
loggias as recesses, and lays the loggias' back walls on the "lower" one.
"""

import os
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                "..", "..", "..", "scripts"))
import atlas  # noqa: E402
import door_floor as DF  # noqa: E402
import glazing  # noqa: E402
import weathering  # noqa: E402

ASSET = "lamellitalo_peltikerros"
ATLAS = 1024
PPM = 64.0                      # along U everywhere, and in the unique regions

# ------------------------------------------------------------ levels, metres
FLOORS = (0.15, 3.15, 6.15)
Z_BASE = 0.30                   # the concrete base's top
Z_DECK = 6.15                   # the terrace, and the metal's foot elsewhere
Z_PAR = 7.05                    # the street parapet's top
CAP_T = 0.09                    # its capping's edge

# ---------------------------------------------------------------------- plan
HX = 19.80
DEPTH = 10.00                   # the rendered storeys, street to yard
SETBACK = 1.20                  # the top storey stands back this far
DOOR_X = (-10.95, 10.65)        # the stair doors, 21.60 m apart
MID = (DOOR_X[0] + DOOR_X[1]) / 2.0                 # -0.15, the facade's axis
NICHE_W, NICHE_H, NICHE_D = 2.60, 2.55, 1.00
LEAF_W, LEAF_H = 1.00, 2.10     # the street door's leaf, centred in its niche
POST = 0.30                     # the wall left standing at each corner loggia
LOG_X, LOG_D, LOG_H = 15.90, 1.50, 2.50     # an open loggia: inner side, depth, height
RAIL_H, RAIL_IN, RAIL_T = 1.05, 0.04, 0.05  # its dark front
STACK_X, STACK_W, STACK_D = (-6.00, 6.00), 4.20, 1.50       # the yard's balconies
STACK_TOP = 8.75                # their glazing's head; a lid over it
BALC_SLAB = 0.20                # a slab's edge, 0.15 under the floor and 0.05 over

# ------------------------------------------------------------------ openings
# kind -> (width, height, surround side, below, above), metres
S = 0.06
OPENINGS = {
    "win_a": (1.00, 1.80, S, S, S), "win_b": (1.00, 1.80, S, S, S),
    "win_c": (1.00, 1.80, S, S, S),
    "wide_a": (1.60, 1.80, S, S, S), "wide_b": (1.60, 1.80, S, S, S),
    "terr_a": (1.00, 2.30, S, S, S), "terr_b": (1.00, 2.30, S, S, S),
    "glz": (4.00, 2.00, S, S, S), "glzr": (1.60, 2.00, S, S, S),
    "entrance": (NICHE_W, NICHE_H, 0.0, 0.0, 0.0),
    "lodge": (2.40, 2.20, S, S, S),
}
REVEAL_DEPTH = {"entrance": NICHE_D, "glz": 0.12, "glzr": 0.12, "lodge": 0.08}
REVEAL_DEFAULT = 0.16
SILL = {"win": 0.60, "wide": 0.60, "terr": 0.10, "glz": 0.50, "glzr": 0.50, "lodge": 0.10}


# ---------------------------------------------------------------- elevations
# Street windows as offsets from the facade's axis: a floor's row is the row
# under it moved 1.2 m, so no window stands over another but the stairs'.
STREET = (
    (-14.1, -7.5, -5.1, -1.5, 0.9, 4.5, 6.9, 14.1),
    (-12.9, -10.8, -6.3, -3.9, -0.3, 2.1, 5.7, 8.1, 10.8, 12.9),
    (-17.4, -14.1, -11.7, -7.5, -5.1, -1.5, 0.9, 4.5, 6.9, 11.1, 14.1, 17.4),
)
DIVIDERS = (-9.6, -0.3, 9.0)    # screens between the terraces, the same offsets
GLZ_X = 17.50                   # a yard loggia's glazing, 0.30 m off its corner
YARD_SHIFT = (0.0, 0.40, 0.0)   # the yard's windows by floor
SIDE_S = (4.60, 5.40, 4.60)     # the gable's one window a floor, from the street
SIDE_GLZ = DEPTH - POST - 0.80  # the yard loggia's return


def kind_of(k):
    return k.split("_")[0]


def lower_items():
    """(kind, x, z, turned over) on the rendered street wall."""
    out = [("entrance", x, 0.0, False) for x in DOOR_X]
    for f in (0, 1):
        for i, d in enumerate(STREET[f]):
            out.append((("win_a", "win_b", "win_c")[(i * 2 + f) % 3], MID + d,
                        FLOORS[f] + SILL["win"], (i // 2 + f) % 2 == 1))
    return out


def upper_items():
    """The set-back wall's terrace doors."""
    return [(("terr_a", "terr_b")[(i * 2 + i // 3) % 2], MID + d, FLOORS[2] + SILL["terr"],
             i % 2 == 1) for i, d in enumerate(STREET[2])]


def rear_items():
    out = []
    for f, z in enumerate(FLOORS):
        d = YARD_SHIFT[f]
        out += [("glz", x, z + SILL["glz"], x < 0) for x in (GLZ_X, -GLZ_X)]
        for i, x in enumerate((13.0, 10.2, 2.4, -2.4, -10.2, -13.0)):
            kind = ("win_a", "win_c")[(i + f) % 2] if abs(x) > 12.0 else \
                ("wide_a", "wide_b")[(i + f + (x < 0)) % 2]
            out.append((kind, x + d, z + SILL["win"], (i + f) % 3 == 0))
    return out


def side_items():
    """(kind, metres from the street corner, z, turned over): one gable as
    seen from its own outside with the street on the left; the other is its
    mirror image."""
    out = []
    for f, z in enumerate(FLOORS):
        out.append((("wide_b", "wide_a")[f % 2], SIDE_S[f], z + SILL["wide"], False))
        out.append(("glzr", SIDE_GLZ, z + SILL["glz"], False))
    return out


# --------------------------------------------------------------- atlas bands
REN_Y0, REN_V = 4.0, 32.0
REN_H = Z_PAR * REN_V
MET_Y0, MET_V, MET_Z0, MET_ZH = 240.0, 24.0, 6.10, 4.40
MET_H = MET_ZH * MET_V
ROOF_Y0, ROOF_H = 356.0, 100.0
ROOF_RUN, ROOF_FALL = 9.50, 1.00
SLOPE = float(np.hypot(ROOF_RUN, ROOF_FALL))
EDGE_T = 0.22
FASC_Y0, EDGE_Y0, EDGE_H = 466.0, 490.0, EDGE_T * PPM
GUTTER_PX = 8.0
PIPE_STRIP = (FASC_Y0 + EDGE_H - 1 - GUTTER_PX / 2.0 - 2.5,
              FASC_Y0 + EDGE_H - 1 - GUTTER_PX / 2.0 + 2.5)
BANDS_TOP = EDGE_Y0 + EDGE_H
SEAM = 32.0                     # a seam each 0.5 m

ROW_A, ROW_B, ROW_C = 514.0, 714.0, 878.0
FRONT = (6.0, ROW_A, STACK_W * PPM, 3.0 * PPM)         # one balcony, slab to slab
FSIDE = (282.0, ROW_A, STACK_D * PPM, 3.0 * PPM)       # its side
OAK = (728.0, ROW_A, NICHE_D * PPM, NICHE_H * PPM)     # the niche's side
ITEM_ORIGIN = {
    "entrance": (386.0, ROW_A), "lodge": (560.0, ROW_A), "glzr": (907.0, ROW_B),
    "glz": (6.0, ROW_B), "win_a": (278.0, ROW_B), "win_b": (357.0, ROW_B),
    "win_c": (436.0, ROW_B), "wide_a": (515.0, ROW_B), "wide_b": (633.0, ROW_B),
    "terr_a": (751.0, ROW_B), "terr_b": (829.0, ROW_B),
}
PPM3 = 11.0
FAR = {                         # name -> (x, y, w, h) px: whole elevations
    "lower": (6.0, ROW_C, 2.0 * HX * PPM3, Z_PAR * PPM3),
    "upper": (6.0, 965.0, 2.0 * HX * PPM3, 4.30 * PPM3),
    "rear": (450.0, ROW_C, 2.0 * HX * PPM3, 9.75 * PPM3),
    "side": (895.0, ROW_C, DEPTH * PPM3, 10.50 * PPM3),
}
FAR_Z0 = {"upper": Z_DECK}
FAR_BLEED = 3
FLOOR = DF.Floor(801.0, ROW_A, NICHE_W, NICHE_D)
PATCHES = {name: (801.0 + 20.0 * (i % 11), 592.0 + 20.0 * (i // 11), 12.0, 12.0)
           for i, name in enumerate((
               "steel", "sill", "soffit", "slab", "rail", "ceiling", "pave", "deck", "cap",
               "blank", "sheet", "vent", "oak", "canopy", "inner", "hatch"))}


def item_size_px(kind):
    w, h, cs, cb, ct = OPENINGS[kind]
    return (w + 2.0 * cs) * PPM, (h + cb + ct) * PPM


# -------------------------------------------------------------- material ids
ID_BLANK, ID_BASE, ID_RENDER, ID_METAL, ID_ROOF, ID_EDGE = 0, 1, 2, 3, 4, 5
ID_FRAME, ID_GLASS, ID_ROOM, ID_BALC, ID_PANEL, ID_CONC = 6, 7, 8, 9, 10, 11
ID_OAK, ID_HANDLE, ID_GAP, ID_FLOOR, ID_LIGHT = 12, 13, 14, 15, 16
SURFACE = {
    ID_BLANK: (0.95, 0.0), ID_BASE: (0.88, 0.0), ID_RENDER: (0.90, 0.0),
    ID_METAL: (0.62, 0.0), ID_ROOF: (0.64, 0.0), ID_EDGE: (0.56, 0.0),
    ID_FRAME: (0.50, 0.0), ID_GLASS: (0.08, 0.0), ID_ROOM: (0.11, 0.0),
    ID_BALC: (0.12, 0.0), ID_PANEL: (0.55, 0.0), ID_CONC: (0.86, 0.0),
    ID_OAK: (0.72, 0.0), ID_HANDLE: (0.32, 0.80), ID_GAP: (0.95, 0.0),
    ID_FLOOR: DF.SURFACE, ID_LIGHT: (0.85, 0.0),
}

# ------------------------------------------------------------------ palettes
VARIANTS = {
    "rust": {"wall": (138, 78, 56), "metal": (76, 80, 84), "oak": (168, 122, 78)},
    "ochre": {"wall": (179, 138, 82), "metal": (80, 78, 76), "oak": (150, 104, 66)},
    "sand": {"wall": (186, 170, 142), "metal": (84, 78, 72), "oak": (160, 116, 74)},
    "warm_grey": {"wall": (138, 131, 121), "metal": (70, 73, 77), "oak": (172, 124, 78)},
}
DEFAULT_VARIANT = "rust"
FIXED = {
    ID_GLASS: glazing.BASE, ID_ROOM: glazing.BASE, ID_BASE: (140, 136, 129),
    ID_FRAME: (78, 80, 82), ID_BALC: (45, 50, 53), ID_CONC: (158, 154, 146),
    ID_HANDLE: (160, 156, 146), ID_BLANK: (52, 52, 52), ID_GAP: (34, 32, 30),
    ID_FLOOR: DF.COLOUR, ID_LIGHT: (196, 191, 181),
}
BAND_IDS = {
    "RENDER": ((0, 235), {ID_BASE, ID_RENDER, ID_EDGE}),
    "METAL": ((236, 351), {ID_METAL, ID_EDGE}),
    "ROOF": ((352, 460), {ID_ROOF}),
    "FASCIA": ((462, 484), {ID_EDGE}),
    "EDGE": ((486, 508), {ID_EDGE}),
}
NIGHT_BEHIND = 0.60             # a room seen through its balcony's glazing

# --------------------------------------------------------------- relief, metres
SEAM_H, SURROUND_H, SASH_H = 0.025, 0.020, 0.012
SASH_W = 0.055
GUTTER_R = 0.065


def m(v):
    """Metres -> pixels."""
    return v * PPM


# =================================================================== bands
def paint_render(c):
    """Concrete base, two storeys of smooth float-finished render, and the
    parapet's sheet capping."""
    top = REN_Y0 + REN_H
    c.paint(0, ATLAS, REN_Y0 - 3, top + 3, ID_RENDER, 1.0, 1.0, height=0.0)
    sy, sx = c.sl(0, ATLAS, REN_Y0 - 3, top + 3)
    c.height[sy, sx] = 0.0003 * atlas.noise(c, 22, 0.9, 0.6)[sy, sx]
    c.shade[sy, sx] = 1.0 + 0.012 * atlas.noise(c, 21, 0.8, 0.5)[sy, sx] \
        + 0.026 * atlas.noise(c, 24, 34.0, 17.0)[sy, sx]
    streak = atlas.smoothstep(1.1, 2.8, atlas.noise(c, 25, 2.6, 16.0)[sy, sx])
    c.shade[sy, sx] *= 1.0 - 0.05 * streak
    b = REN_Y0 + Z_BASE * REN_V
    c.paint(0, ATLAS, REN_Y0 - 3, b, ID_BASE, 1.0, 1.0, height=-0.015)
    c.mul(0, ATLAS, b - 0.8, b, 0.80, ao=0.82)
    k = top - CAP_T * REN_V
    c.paint(0, ATLAS, k, top + 3, ID_EDGE, 1.0, 1.0, height=0.030)
    c.mul(0, ATLAS, k - 1.0, k, 0.80, ao=0.82)


def _seams(c, y0, y1, mid, seed):
    """Standing seams every 0.5 m, each tray with its own tone."""
    c.paint(0, ATLAS, y0 - 3, y1 + 3, mid, 1.0, 1.0, height=0.0)
    sy, sx, _Y, X = c.field(0, ATLAS, y0 - 3, y1 + 3)
    k = np.floor(X / SEAM).astype(np.int64)
    d = np.abs(X - (k + 0.5) * SEAM)
    rib = np.clip(1.6 - d, 0.0, 1.0)
    c.height[sy, sx] = SEAM_H * rib + 0.0012 * atlas.noise(c, seed, 9.0, 20.0)[sy, sx]
    tone = 1.0 + 0.11 * (atlas.hash_unit(seed, k) - 0.5)
    c.shade[sy, sx] = tone * np.where(rib > 0.0, 1.14, np.where(d < 2.8, 0.72, 1.0))
    c.ao[sy, sx] = np.where((d < 2.6) & (rib <= 0.0), 0.86, 1.0)


def paint_metal(c):
    """The top storey's wall sheet, with the drip flashing at its foot."""
    y0, y1 = MET_Y0, MET_Y0 + MET_H
    _seams(c, y0, y1, ID_METAL, 41)
    f = y0 + (Z_DECK + 0.10 - MET_Z0) * MET_V
    c.paint(0, ATLAS, y0 - 3, f, ID_EDGE, 1.0, 1.0, height=0.022)
    c.mul(0, ATLAS, f, f + 1.0, 0.82, ao=0.85)


def paint_roof(c):
    _seams(c, ROOF_Y0, ROOF_Y0 + ROOF_H, ID_ROOF, 43)


def paint_edges(c):
    """The yard eave with a half-round gutter on it, and the plain folded
    edge the roof shows on its other sides."""
    y0, top = FASC_Y0, FASC_Y0 + EDGE_H
    c.paint(0, ATLAS, y0 - 3, top + 3, ID_EDGE, 0.94, 1.0, height=0.0)
    g0 = top - 1 - GUTTER_PX
    c.paint(0, ATLAS, g0, top + 3, ID_EDGE, 1.0)
    sy, sx, Y, X = c.field(0, ATLAS, g0, top - 1)
    u = 2.0 * (Y - g0) / GUTTER_PX - 1.0
    c.height[sy, sx] = GUTTER_R * np.sqrt(np.clip(1.0 - u * u, 0.0, 1.0))
    c.shade[sy, sx] = np.where((X % 64.0) < 2.0, 0.84, 1.0)
    c.paint(0, ATLAS, g0, g0 + 1, ID_EDGE, 0.80)
    c.paint(0, ATLAS, top - 1, top + 3, ID_EDGE, 0.86, height=0.0)
    y0, top = EDGE_Y0, EDGE_Y0 + EDGE_H
    c.paint(0, ATLAS, y0 - 3, top + 3, ID_EDGE, 1.0, 1.0, height=0.0)
    c.bevel(0, ATLAS, y0 + 6.0, top + 3, 0.025, 0.8, axes="y")
    c.mul(0, ATLAS, y0 + 5.0, y0 + 6.0, 0.80, ao=0.84)
    c.mul(0, ATLAS, y0 - 3, y0 + 1.0, 0.86, ao=0.88)


# ================================================================ openings
def _sash(c, x0, x1, y0, y1, mid=ID_GLASS, f=m(SASH_W)):
    """One dark sash and its pane."""
    c.paint(x0, x1, y0, y1, ID_FRAME, 1.0, 1.0)
    c.bevel(x0, x1, y0, y1, SASH_H, 1.0)
    c.paint(x0 + f, x1 - f, y0 + f, y1 - f, mid, 1.0, 0.9, height=0.0)
    if mid == ID_GLASS:
        c.mul(x0 + f, x1 - f, y1 - f - 1, y1 - f, 0.82, ao=0.8)


def _casing(c, x0, y0, kind):
    """The region's dark sheet surround and its drip sill; returns the
    opening inside it."""
    w, h, cs, cb, _ct = OPENINGS[kind]
    rw, rh = item_size_px(kind)
    c.paint(x0 - 3, x0 + rw + 3, y0 - 3, y0 + rh + 3, ID_FRAME, 1.10, 1.0, height=0.0)
    c.bevel(x0, x0 + rw, y0, y0 + rh, SURROUND_H, 0.8)
    ox0, ox1 = x0 + m(cs), x0 + m(cs + w)
    oy0, oy1 = y0 + m(cb), y0 + m(cb + h)
    c.paint(x0 - 3, x0 + rw + 3, y0 - 3, oy0, ID_FRAME, 1.18, 1.0)
    c.mul(ox0, ox1, oy1, oy1 + 1, 0.86, ao=0.80)
    return ox0, ox1, oy0, oy1


def _balcony_glass(c, x0, x1, y0, y1, panes, rooms):
    """Balcony glazing: panes a hand's breadth apart in tone between thin
    dark frames; *rooms* are the windows of the flat seen behind them, as
    (x0, x1, y0, y1)."""
    c.paint(x0, x1, y0, y1, ID_BALC, 1.0, 0.95, height=0.0)
    for a, b, p, q in rooms:
        c.paint(a - 2.0, b + 2.0, p, q + 2.0, ID_BALC, 1.28, 0.95)
        c.paint(a, b, p, q, ID_ROOM, 1.0, 0.95)
    w = (x1 - x0) / panes
    sy, sx, _Y, X = c.field(x0, x1, y0, y1)
    k = np.floor((X - x0) / w).astype(np.int64)
    c.shade[sy, sx] *= 1.0 + 0.24 * (atlas.hash_unit(51, k, int(x0)) - 0.5)
    for i in range(panes + 1):
        x = x0 + w * i
        a, b = max(x0, x - 1.3), min(x1, x + 1.3)
        c.paint(a, b, y0, y1, ID_FRAME, 1.0, 1.0, height=0.010)
    c.paint(x0, x1, y0, y0 + 2.0, ID_FRAME, 1.0, 1.0, height=0.012)
    c.paint(x0, x1, y1 - 2.0, y1, ID_FRAME, 1.0, 1.0, height=0.012)


def _panels(c, x0, x1, y0, y1, n):
    """A balcony's opaque lower front: dark sheet panels, open joints."""
    c.paint(x0, x1, y0, y1, ID_PANEL, 1.0, 1.0, height=0.0)
    for i in range(1, n):
        x = x0 + (x1 - x0) * i / n
        c.paint(x - 0.8, x + 0.8, y0, y1, ID_GAP, 1.2, 0.6, height=-0.010)
    c.paint(x0, x1, y1 - 3.0, y1, ID_FRAME, 1.12, 1.0, height=0.020)
    c.mul(x0, x1, y1 - 4.0, y1 - 3.0, 0.80, ao=0.82)


def paint_glazing(c, kind):
    """A yard loggia closed by its glazing, flush in the wall."""
    x0, y0 = ITEM_ORIGIN[kind]
    a, b, p, q = _casing(c, x0, y0, kind)
    rail = p + m(RAIL_H - SILL["glz"])
    n = int(round((b - a) / m(0.80)))
    _panels(c, a, b, p, rail, n)
    rooms = [(a + m(0.55), a + m(1.35), rail, q - m(0.22)),
             (a + m(1.50), a + m(3.10), rail, q - m(0.22))] if kind == "glz" else []
    _balcony_glass(c, a, b, rail, q, n, rooms)


def paint_balcony(c, rect, panes, rooms):
    """One storey of a projecting balcony: the slab's pale edge, dark panels,
    the glazing, and the head under the next slab."""
    x, y, w, h = rect
    c.paint(x - 3, x + w + 3, y - 3, y + h + 3, ID_FRAME, 0.90, 0.9, height=0.0)
    z = [y + m(v) for v in (0.0, BALC_SLAB, 0.15 + RAIL_H, 2.75)]
    c.paint(x - 3, x + w + 3, z[0] - 3, z[1], ID_CONC, 1.0, 1.0, height=0.0)
    _panels(c, x, x + w, z[1], z[2], panes)
    c.mul(x, x + w, z[1], z[1] + 1.5, 0.72, ao=0.75)
    _balcony_glass(c, x, x + w, z[2], z[3], panes, [
        (x + m(a), x + m(b), z[2], z[3] - m(0.18)) for a, b in rooms])
    for a, b in ((x - 3, x + 3.0), (x + w - 3.0, x + w + 3)):
        c.paint(a, b, z[1], y + h + 3, ID_FRAME, 1.05, 1.0, height=0.012)


def _slats(c, x0, x1, y0, y1, mid=ID_OAK):
    """Upright oak boards, 0.10 m, a shadow gap between each two."""
    c.paint(x0, x1, y0, y1, mid, 1.0, 1.0, height=0.0)
    sy, sx, _Y, X = c.field(x0, x1, y0, y1)
    p = m(0.10)
    k = np.floor((X - x0) / p).astype(np.int64)
    d = (X - x0) - k * p
    gap = d < 1.1
    c.shade[sy, sx] = np.where(gap, 0.50, 1.0 + 0.16 * (atlas.hash_unit(61, k) - 0.5))
    c.ao[sy, sx] = np.where(gap, 0.60, 1.0)
    c.height[sy, sx] = np.where(gap, -0.015, 0.0)


def paint_entrance(c):
    """The niche's back wall: oak boards, the leaf in the middle, a side light
    on its right and a light over both."""
    x0, y0 = ITEM_ORIGIN["entrance"]
    w, h = m(NICHE_W), m(NICHE_H)
    _slats(c, x0 - 3, x0 + w + 3, y0 - 3, y0 + h + 3)
    g = y0 + m(DF.T)
    lx0 = x0 + (w - m(LEAF_W)) / 2.0
    lx1, head = lx0 + m(LEAF_W), g + m(LEAF_H)
    fx0, fx1, ftop = lx0 - m(0.06), lx1 + m(0.62), g + m(2.48)
    c.paint(fx0, fx1, g, ftop, ID_FRAME, 1.0, 1.0, height=0.015)
    for a, b, p, q in ((lx1 + m(0.06), fx1 - m(0.06), g + m(0.12), head),
                       (lx0, fx1 - m(0.06), head + m(0.06), ftop - m(0.06))):
        c.paint(a, b, p, q, ID_GLASS, 1.0, 0.9, height=0.0)
        c.mul(a, b, q - 1, q, 0.82, ao=0.8)
    c.paint(lx0, lx1, g, head, ID_OAK, 0.92, 1.0)
    c.bevel(lx0, lx1, g, head, 0.030, 1.0)
    for a, b, p, q in ((lx0 - 0.6, lx0 + 0.3, g, head), (lx1 - 0.3, lx1 + 0.6, g, head),
                       (lx0, lx1, head - 0.4, head + 0.6)):
        c.mul(a, b, p, q, 0.55, ao=0.7)
    c.paint(lx0 + m(0.18), lx1 - m(0.30), g + m(0.32), head - m(0.18), ID_GLASS, 1.0, 0.9,
            height=0.0)
    c.paint(lx0 + 2, lx1 - 2, g + 1, g + m(0.16), ID_HANDLE, 0.70, 0.95, height=0.034)
    c.paint(lx1 - m(0.15), lx1 - m(0.11), g + m(0.70), g + m(1.50), ID_HANDLE, 1.0, 1.0,
            height=0.070)
    c.paint(x0 + m(0.34), x0 + m(0.52), g + m(1.15), g + m(1.50), ID_HANDLE, 0.75, 1.0,
            height=0.02)                          # the bell panel
    c.mul(x0 - 3, x0 + w + 3, y0 + h - 5, y0 + h + 3, 0.86, ao=0.70)


def paint_opening(c, kind):
    if kind == "entrance":
        return paint_entrance(c)
    if kind.startswith("glz"):
        return paint_glazing(c, kind)
    x0, y0 = ITEM_ORIGIN[kind]
    a, b, p, q = _casing(c, x0, y0, kind)
    if kind == "win_b":                           # a fixed light under a vent
        _sash(c, a, b, p + (q - p) * 0.70, q)
        _sash(c, a, b, p, p + (q - p) * 0.70)
    elif kind.startswith("wide"):
        k = a + (b - a) * (0.30 if kind == "wide_a" else 0.70)
        _sash(c, a, k, p, q)
        _sash(c, k, b, p, q)
    elif kind == "lodge":
        k = a + m(0.90)
        _sash(c, a, k, p, q, f=m(0.08))
        _sash(c, k, b, p + m(0.45), q)
        c.paint(k, b, p, p + m(0.45), ID_FRAME, 0.95, 1.0, height=0.008)
    else:
        _sash(c, a, b, p, q)
    if kind.startswith("terr"):
        c.paint(b - m(0.05), b - m(0.02), p + m(0.95), p + m(1.10), ID_HANDLE, 0.9, 1.0,
                height=0.03)
    return None


def paint_patches(c):
    atlas.paint_patches(c, PATCHES, {
        "steel": (ID_FRAME, 1.04, 0.80), "sill": (ID_FRAME, 1.14, 0.90),
        "soffit": (ID_EDGE, 0.92, 0.72), "slab": (ID_CONC, 0.94, 0.80),
        "rail": (ID_FRAME, 1.12, 1.0), "ceiling": (ID_LIGHT, 0.88, 0.62),
        "pave": (ID_CONC, 0.72, 0.62), "deck": (ID_CONC, 0.80, 0.80),
        "cap": (ID_EDGE, 1.06, 1.0), "blank": (ID_BLANK, 1.0, 0.5), "sheet": (ID_EDGE, 1.0, 0.95),
        "vent": (ID_EDGE, 0.86, 0.95), "oak": (ID_OAK, 0.80, 0.62),
        "canopy": (ID_EDGE, 0.90, 0.70), "inner": (ID_PANEL, 0.90, 0.70),
        "hatch": (ID_EDGE, 1.10, 1.0)}, bleed=3)


# ================================================================== checks
def check_regions():
    rects = {k: ITEM_ORIGIN[k] + item_size_px(k) for k in OPENINGS}
    rects.update(PATCHES)
    rects.update({"far_" + k: r for k, r in FAR.items()})
    rects.update({"front": FRONT, "fside": FSIDE, "oak": OAK, "floor": FLOOR.rect})
    bad = atlas.region_problems(rects, ATLAS, bands_top=BANDS_TOP, gap=6)
    ends = [REN_Y0 + REN_H, MET_Y0 + MET_H, ROOF_Y0 + ROOF_H, FASC_Y0 + EDGE_H]
    if any(b - a < 7.0 for a, b in zip(ends, (MET_Y0, ROOF_Y0, FASC_Y0, EDGE_Y0))):
        bad.append("two bands stand closer than their gutters")
    if bad:
        raise ValueError("atlas layout: " + "; ".join(bad))


def weather(c):
    """Where the weather goes; scripts/weathering.py says what it looks like.
    Every wall band's V is height, so what the ground and the capping do to a
    wall is laid at its own height."""
    w = weathering.Weather(c, clean=(ID_GLASS, ID_ROOM, ID_BALC))
    w.grime(0.025)
    w.fade((ID_RENDER, ID_METAL, ID_OAK), amount=0.06)
    w.wash((ID_RENDER, ID_METAL), amount=0.008)
    b, top = REN_Y0 + Z_BASE * REN_V, REN_Y0 + REN_H
    w.plinth(0, ATLAS, REN_Y0, b, (ID_BASE,), ppm=REN_V)
    w.splash(0, ATLAS, b, b + 24, (ID_RENDER,), amount=0.12, specks=0.10, ppm=REN_V)
    w.runs(0, ATLAS, top - 40, top - CAP_T * REN_V, (ID_RENDER,), 0.16, fall=12.0)
    w.roof(0, ATLAS, ROOF_Y0, ROOF_H, SLOPE, (ID_ROOF,))
    for x, y, rw, _rh in (FRONT, FSIDE):
        w.runs(x - 3, x + rw + 3, y - 3, y + m(BALC_SLAB), (ID_CONC,), 0.24, fall=8.0)
    for kind, (wd, h, cs, cb, _ct) in OPENINGS.items():
        x0, yb = ITEM_ORIGIN[kind]
        rw, rh = item_size_px(kind)
        ox0, ox1 = x0 + m(cs), x0 + m(cs + wd)
        oy0, oy1 = yb + m(cb), yb + m(cb + h)
        if kind == "entrance":
            w.door(ox0, ox1, oy0, oy1, (ID_OAK, ID_FRAME),
                   handle=((ox0 + ox1) / 2.0 + m(0.37), oy0 + m(1.10)))
        else:
            w.window(x0, yb, rw, rh, oy0, oy1, m(0.05), (ID_FRAME,), (ID_FRAME,))
    x, y, rw, rh = OAK
    w.splash(x - 3, x + rw + 3, y, y + rh, (ID_OAK,), amount=0.14)
    DF.weather(w, FLOOR, ID_FLOOR)
    return w


# ================================================================ resolving
def paint(ss=atlas.SS):
    """Paint once: ids, shade, AO and height. Colour comes later, per variant."""
    check_regions()
    c = atlas.Canvas(ATLAS, ss, PPM)
    for fn in (paint_render, paint_metal, paint_roof, paint_edges):
        fn(c)
    c.check_bands(BAND_IDS)
    for kind in OPENINGS:
        paint_opening(c, kind)
    paint_balcony(c, FRONT, 5, ((0.40, 1.25), (1.90, 3.60)))
    paint_balcony(c, FSIDE, 2, ())
    x, y, w, h = OAK
    _slats(c, x - 3, x + w + 3, y - 3, y + h + 3)
    c.mul(x - 3, x + w + 3, y + h - 5, y + h + 3, 0.86, ao=0.70)
    for x, y, w, h in FAR.values():               # claimed; far_walls() fills them
        c.paint(x - FAR_BLEED, x + w + FAR_BLEED, y - FAR_BLEED, y + h + FAR_BLEED,
                ID_BLANK, 1.0, 1.0, height=0.0)
    DF.paint(c, FLOOR, ID_FLOOR)
    paint_patches(c)

    c.shade *= 1.0 + 0.016 * atlas.noise(c, 3, 40.0) + 0.010 * atlas.noise(c, 4, 8.0)
    oak = c.mid == ID_OAK
    c.shade[oak] *= 1.0 + 0.08 * atlas.noise(c, 10, 0.35, 60.0)[oak]
    pores = atlas.noise(c, 9, 0.8)
    mineral = np.isin(c.mid, (ID_CONC, ID_BASE))
    c.shade[mineral] *= 1.0 + 0.025 * pores[mineral]
    DF.grain(c, ID_FLOOR, pores)
    weather(c)
    c.pad()
    return c


# ============================================================ the far walls
def _far_layout(name):
    """(rect, atlas x, atlas y, px per metre along s, up z, gain, turned over)
    for each piece of one far elevation, back to front; metres from its lower
    left as seen from outside, z over the ground. The gain is the lasting
    occlusion inside the recesses that LOD2 still models."""
    wd = FAR[name][2] / PPM3
    out = []

    def render(s0, s1, z0, z1, gain=1.0):
        out.append(((s0, s1, z0, z1), 40.0 + s0 * PPM, REN_Y0 + z0 * REN_V, PPM, REN_V,
                    gain, False))

    def metal(s0, s1, z0, z1):
        out.append(((s0, s1, z0, z1), 40.0 + s0 * PPM, MET_Y0 + (z0 - MET_Z0) * MET_V, PPM,
                    MET_V, 1.0, False))

    def item(kind, s, z, flip=False, gain=1.0):
        ow, oh, cs, cb, ct = OPENINGS[kind]
        r = (s - ow / 2.0 - cs, s + ow / 2.0 + cs, z - cb, z + oh + ct)
        out.append((r,) + ITEM_ORIGIN[kind] + (PPM, PPM, gain, flip))

    def loggia(s0, s1, zf):
        """A gable opening's room and front, which only back the mips up."""
        render(s0, s1, zf, zf + LOG_H, 0.42)
        x, y, _w, _h = FRONT
        out.append(((s0, s1, zf, zf + RAIL_H), x, y + m(BALC_SLAB), PPM,
                    (RAIL_H - 0.05) * PPM / RAIL_H, 0.95, False))
    metal(-1.0, wd + 1.0, MET_Z0, MET_Z0 + MET_ZH)
    if name in ("lower", "side", "rear"):
        render(-1.0, wd + 1.0, -1.0, Z_PAR)
    if name == "upper":
        for kind, x, z, flip in upper_items():
            item(kind, x + HX, z, flip)
    elif name == "lower":
        for kind, x, z, flip in lower_items():
            item(kind, x + HX, z, flip, 0.62 if kind == "entrance" else 1.0)
        for zf in FLOORS[:2]:                    # the open loggias' back walls
            for s in ((HX - LOG_X) - 1.75, HX + LOG_X + 1.75):
                item("lodge", s, zf + SILL["lodge"])
    elif name == "rear":
        metal(-1.0, wd + 1.0, Z_DECK, MET_Z0 + MET_ZH)
        for kind, x, z, flip in rear_items():
            item(kind, HX - x, z, flip)
    else:
        metal(SETBACK, wd + 1.0, Z_DECK, MET_Z0 + MET_ZH)
        for kind, s, z, flip in side_items():
            item(kind, s, z, flip)
        for zf in FLOORS[:2]:
            loggia(POST, LOG_D, zf)
    return out


def far_walls(a, kind):
    """Fill FAR in the finished map *a* (V-up, 0-255): "albedo" and "emission"
    averaged in linear light, "orm" as it is."""
    n = 8
    light = kind in ("albedo", "emission")
    src = atlas.srgb_to_linear(a) if light else np.asarray(a, np.float32)
    for name, (x, y, w, h) in FAR.items():
        x0, x1 = int(np.floor(x - FAR_BLEED)), int(np.ceil(x + w + FAR_BLEED))
        y0, y1 = int(np.floor(y - FAR_BLEED)), min(ATLAS, int(np.ceil(y + h + FAR_BLEED)))
        px = x0 + (np.arange((x1 - x0) * n) + 0.5) / n
        py = y0 + (np.arange((y1 - y0) * n) + 0.5) / n
        s, z = np.meshgrid(np.clip((px - x) / PPM3, 0.002, w / PPM3 - 0.002),
                           np.clip((py - y) / PPM3, 0.002, h / PPM3 - 0.002)
                           + FAR_Z0.get(name, 0.0))
        val = np.zeros(s.shape + (3,), np.float32)
        for (s0, s1, z0, z1), ax, ay, pu, pv, gain, flip in _far_layout(name):
            hit = (s >= s0) & (s < s1) & (z >= z0) & (z < z1)
            ds = (s1 - s[hit]) if flip else (s[hit] - s0)
            u = np.floor(ax + ds * pu).astype(int) % ATLAS
            v = np.clip(np.floor(ay + (z[hit] - z0) * pv).astype(int), 0, ATLAS - 1)
            got = src[v, u]
            if kind == "orm":
                got = got * np.array([0.35 + 0.65 * gain, 1.0, 1.0], np.float32)
            elif kind == "albedo":
                got = got * gain
            val[hit] = got
        val = val.reshape(y1 - y0, n, x1 - x0, n, 3).mean(axis=(1, 3))
        a[y0:y1, x0:x1] = atlas.linear_to_srgb(val) if light else val
    return a


def lut(variant):
    pal = VARIANTS[variant]
    t = np.zeros((256, 3), np.float32)
    for i, col in FIXED.items():
        t[i] = col
    metal = np.asarray(pal["metal"], np.float32)
    t[ID_RENDER], t[ID_OAK] = pal["wall"], pal["oak"]
    t[ID_METAL], t[ID_ROOF], t[ID_EDGE], t[ID_PANEL] = metal, metal * 1.04, metal, metal * 1.16
    return t


def export(out_dir, ss=atlas.SS):
    os.makedirs(out_dir, exist_ok=True)
    c = paint(ss)
    cav = atlas.cavity(c, radius_px=1.5, depth_m=0.012)
    c.weather.dust(cav, (ID_BASE, ID_ROOF, ID_METAL), 0.08)
    rough = 0.04 * atlas.noise(c, 13, 20.0)
    path = os.path.join(out_dir, ASSET)
    merge = 4                   # a window's sashes show one room
    panes = (ID_GLASS, ID_ROOM)
    night = glazing.night_rooms(atlas.coverage(c, panes) > 0, atlas.emission(c, panes), merge)
    behind = atlas.coverage(c, ID_ROOM)[..., None]
    night *= 1.0 - (1.0 - NIGHT_BEHIND) * behind
    night = np.maximum(night, 255.0 * glazing.NIGHT_MIN * behind)
    written = [
        atlas.save(far_walls(atlas.orm(c, SURFACE, rough, 0.5 * cav), "orm"),
                   path + "_orm.png"),
        atlas.save(atlas.normal_map(c, flat_ids=(ID_GLASS, ID_ROOM, ID_BALC)),
                   path + "_normal.png"),
        atlas.save(far_walls(night, "emission"), path + "_emission.png")]
    glass = atlas.coverage(c, panes) >= 0.5
    for v in VARIANTS:
        rgb = glazing.rooms(glass, atlas.albedo(c, lut(v), grime=0.22 * cav), merge=merge)
        written.append(atlas.save(far_walls(rgb, "albedo"), "%s_albedo_%s.png" % (path, v)))
    return written


if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    if len(sys.argv) > 1 and sys.argv[1] == "export":
        for p in export(os.path.join(here, "export")):
            print(p)
    else:
        print(__doc__)
