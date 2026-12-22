# SPDX-License-Identifier: GPL-3.0-or-later

"""The painting half of a mill's set: colours, materials and pictures that
its buildings share, so that they look as one firm's work.

    import mill_kit as MK
    R, top = MK.shelves([{"door": MK.size(4.2, 4.3)}], 600.0)
    MK.section_door(c, R["door"], 4.0, 4.2)
    MK.export(ASSET, out_dir, paint(), VARIANTS)

numpy only at import; scripts/mill_build.py is the half that runs inside
Blender. An asset's facade_atlas.py keeps its layout, its bands and its own
pictures, paints them on an atlas.Canvas and calls these for the rest.

SAWMILL names the colours of the sawmill set: wall (the ribbed sheet), edge
(flashings, casings, bands), sign and letter, door (leaves), rail (pipe rails,
gutters and ladders). PULP does the same for the pulp mill set, with two more:
clad (the smooth sheet round insulated vessels, towers and pipes; without it
the wall's colour) and foot (a building's painted foot; without it the edge's).
WATER dresses the water works and the wastewater plant, with board (the main
facades: boards, or flat cassettes in light_cassette); its foot is bare concrete.
PEAT dresses the peat works and the peat plant's fuel side, on bare concrete feet.
Steel, concrete, glass and roof felt keep one tone in every colour. Material
ids 40 up are the kit's; an asset's own stay below.

A region is (x, y, w, h, px per metre), V up. Every painter bleeds PAD pixels
past its region, in the region's own edge material.
"""

import os

import numpy as np

import atlas
import door_floor as DF
import glazing
import lettering

ATLAS, PPM, PAD = 1024, 64.0, 3
RIB = 0.25                                      # the sheet's rib to rib

SAWMILL = {
    "red_sheet": {"wall": (122, 52, 44), "edge": (212, 208, 198), "sign": (212, 208, 198),
                  "letter": (72, 38, 34), "door": (94, 100, 104), "rail": (206, 202, 192)},
    "dark_green_sheet": {"wall": (52, 74, 58), "edge": (212, 210, 200), "sign": (212, 210, 200),
                         "letter": (40, 56, 46), "door": (98, 104, 100), "rail": (206, 204, 194)},
    "grey_blue_sheet": {"wall": (92, 108, 122), "edge": (190, 194, 194), "sign": (198, 202, 202),
                        "letter": (54, 66, 78), "door": (70, 82, 94), "rail": (186, 190, 190)},
}
PULP = {
    "white_grey": {"wall": (214, 214, 208), "edge": (140, 146, 150), "sign": (140, 146, 150),
                   "letter": (228, 228, 222), "door": (120, 126, 130), "rail": (140, 146, 150),
                   "clad": (184, 187, 186), "foot": (122, 128, 132)},
    "sand_brown": {"wall": (190, 172, 142), "edge": (88, 68, 54), "sign": (88, 68, 54),
                   "letter": (214, 200, 172), "door": (100, 80, 64), "rail": (96, 76, 62),
                   "clad": (180, 170, 152), "foot": (88, 68, 54)},
}
WATER = {
    "greyed_pine": {"board": (141, 132, 118), "wall": (176, 180, 181), "edge": (74, 78, 80), "sign": (74, 78, 80),
                    "letter": (226, 226, 220), "door": (88, 93, 96), "rail": (150, 154, 156),
                    "clad": (92, 97, 100), "foot": (150, 149, 144)},
    "dark_boards": {"board": (68, 58, 50), "wall": (92, 96, 99), "edge": (52, 54, 56), "sign": (52, 54, 56),
                    "letter": (222, 222, 216), "door": (112, 117, 120), "rail": (150, 154, 156),
                    "clad": (70, 74, 77), "foot": (150, 149, 144)},
    "light_cassette": {"board": (190, 193, 192), "wall": (112, 126, 138), "edge": (84, 92, 99), "sign": (84, 92, 99),
                       "letter": (228, 229, 224), "door": (82, 92, 100), "rail": (150, 154, 156),
                       "clad": (112, 126, 138), "foot": (150, 149, 144)},
}
PEAT = {
    "light_grey": {"wall": (168, 174, 174), "edge": (92, 98, 102), "sign": (92, 98, 102), "letter": (222, 222, 216),
                   "door": (102, 110, 116), "rail": (150, 154, 156), "clad": (134, 110, 92), "foot": (150, 149, 144)},
    "faded_green": {"wall": (120, 135, 119), "edge": (76, 84, 80), "sign": (76, 84, 80), "letter": (222, 222, 216),
                    "door": (92, 100, 98), "rail": (150, 154, 156), "clad": (146, 150, 146), "foot": (150, 149, 144)},
    "dull_red": {"wall": (128, 68, 57), "edge": (72, 76, 78), "sign": (72, 76, 78), "letter": (222, 222, 216),
                 "door": (96, 102, 106), "rail": (150, 154, 156), "clad": (150, 150, 146), "foot": (150, 149, 144)},
}

(ID_CONC, ID_WALL, ID_EDGE, ID_DOOR, ID_GLASS, ID_LAMP, ID_SIGN, ID_LETTER, ID_STEEL, ID_ROOF,
 ID_DARK, ID_RAIL, ID_FLOOR, ID_CAB, ID_RUBBER, ID_HANDLE, ID_CLAD, ID_FOOT, ID_BEACON) = range(40, 59)
SURFACE = {ID_CONC: (0.88, 0.0), ID_WALL: (0.52, 0.0), ID_EDGE: (0.50, 0.0), ID_DOOR: (0.55, 0.0),
           ID_GLASS: (0.08, 0.0), ID_LAMP: (0.35, 0.0), ID_SIGN: (0.50, 0.0), ID_LETTER: (0.55, 0.0),
           ID_STEEL: (0.52, 0.35), ID_ROOF: (0.92, 0.0), ID_DARK: (0.90, 0.0), ID_RAIL: (0.50, 0.0),
           ID_FLOOR: DF.SURFACE, ID_CAB: (0.48, 0.0), ID_RUBBER: (0.85, 0.0), ID_HANDLE: (0.40, 0.8),
           ID_CLAD: (0.46, 0.15), ID_FOOT: (0.62, 0.0), ID_BEACON: (0.35, 0.0)}
FIXED = {ID_CONC: (150, 147, 140), ID_GLASS: (56, 60, 64), ID_LAMP: (206, 196, 172),
         ID_STEEL: (86, 101, 112), ID_ROOF: (78, 78, 78), ID_DARK: (34, 33, 32), ID_FLOOR: DF.COLOUR,
         ID_CAB: (186, 188, 184), ID_RUBBER: (40, 40, 41), ID_HANDLE: (150, 152, 152), ID_BEACON: (138, 38, 30)}
PAINTED = {ID_WALL: "wall", ID_EDGE: "edge", ID_SIGN: "sign", ID_LETTER: "letter", ID_DOOR: "door",
           ID_RAIL: "rail", ID_CLAD: "clad", ID_FOOT: "foot"}
FALLBACK = {"clad": "wall", "foot": "edge"}     # for a palette that does not name them
EMIT = {ID_GLASS: (255, 255, 255), ID_LAMP: (255, 206, 140), ID_BEACON: (255, 44, 26)}
LIT_FACTOR = (1.0, 0.86, 0.62)

# flat cells: name -> (id, shade, ao)
PATCH_SPEC = {
    "edge": (ID_EDGE, 1.0, 1.0), "wall": (ID_WALL, 0.94, 0.95), "door": (ID_DOOR, 1.0, 1.0),
    "dark": (ID_DARK, 1.0, 0.6), "steel": (ID_STEEL, 1.0, 1.0), "steeld": (ID_STEEL, 0.62, 0.8),
    "conc": (ID_CONC, 0.92, 0.9), "conct": (ID_CONC, 1.05, 1.0), "rail": (ID_RAIL, 1.0, 1.0),
    "lamp": (ID_LAMP, 1.0, 1.0), "reveal": (ID_EDGE, 0.86, 0.80), "soffit": (ID_EDGE, 0.80, 0.75),
    "cab": (ID_CAB, 1.0, 1.0), "roof": (ID_ROOF, 1.0, 1.0), "clad": (ID_CLAD, 0.97, 1.0),
    "cladd": (ID_CLAD, 0.70, 0.8), "beacon": (ID_BEACON, 1.0, 1.0),
}

# upright boards (boards()): the palette's "board", or its wall where it names none
ID_BOARD = 59
SURFACE[ID_BOARD], PAINTED[ID_BOARD], FALLBACK["board"] = (0.80, 0.0), "board", "wall"
PATCH_SPEC["board"] = (ID_BOARD, 0.96, 1.0)


# =================================================================== layout
def size(w, h, p=PPM):
    """A region's size from metres."""
    return (w * p, h * p, p)


def shelves(rows, y, x=6.0, gap=6.0):
    """Regions laid shelf by shelf from (x, y) up: *rows* of {name: size()}.
    Returns them and the row the last shelf leaves free."""
    out = {}
    for items in rows:
        q = x
        for name, (w, h, p) in items.items():
            out[name] = (q, y, w, h, p)
            q += float(np.ceil(w)) + gap
        y += float(np.ceil(max(i[1] for i in items.values()))) + gap
    return out, y


def patch_row(names, y, x=6, cell=16, pitch=22):
    return {n: (x + pitch * i, y, cell, cell) for i, n in enumerate(names)}


def bled(r, e=PAD):
    x, y, w, h, _p = r
    return (x - e, x + w + e, y - e, y + h + e)


# ================================================================= painters
def concrete(c, y0, h, holes=(0.35, 1.05, 1.75, 2.45), joints=(1.4,), tone=0.09, seed=4):
    """A full-width band of cast wall, wrapping in U: board joints every 2 m,
    level *joints* and tie *holes* at those heights in metres."""
    c.paint(0, ATLAS, y0 - PAD, y0 + h + PAD, ID_CONC, 1.0, 1.0, height=0.0)
    for i in range(8):
        x = i * 128.0
        c.mul(x, x + 128, y0 - PAD, y0 + h + PAD, 1.0 + tone * (float(atlas.hash_unit(seed, i)) - 0.5))
        for a, b in ((x, x + 0.8), (x + 127.2, x + 128)):
            c.mul(a, b, y0 - PAD, y0 + h + PAD, 0.72, ao=0.8)
        for dx in (32, 96):
            for z in holes:
                c.disc(x + dx, y0 + z * PPM, 1.4, ID_CONC, 0.62, 0.7, height=-0.01)
    for z in joints:
        c.mul(0, ATLAS, y0 + z * PPM - 0.6, y0 + z * PPM + 0.6, 0.74, ao=0.8)


def ribs(c, x0, x1, y0, y1, x_ref=0.0, vertical=True, mid=ID_WALL):
    """Trapezoid sheet, a rib every RIB, over a rect."""
    sy, sx, Y, X = c.field(x0, x1, y0, y1)
    t = (((X - x_ref) if vertical else (Y - x_ref)) / (RIB * PPM)) % 1.0
    up = atlas.smoothstep(0.08, 0.20, t) * (1.0 - atlas.smoothstep(0.62, 0.74, t))
    c.mid[sy, sx] = mid
    c.shade[sy, sx] = 0.86 + 0.14 * up
    c.ao[sy, sx] = 0.84 + 0.16 * up
    c.height[sy, sx] = 0.035 * up


def boards(c, x0, x1, y0, y1, seed=31, width=0.125, element=16, tone=0.11):
    """Upright boards over a rect, *width* metres each, in the palette's
    "board" colour: fine sunk joints, every *element*-th a little wider, each
    board a shade of its own and its grain running up it. The joints are fine
    enough that a flat-cassette palette reads as narrow cassettes. Over the
    full sheet it wraps in U where the boards divide it."""
    sy, sx, Y, X = c.field(x0, x1, y0, y1)
    w = width * PPM
    n = np.floor((X - x0) / w).astype(int)
    f = (X - x0) - n * w
    d = np.minimum(f, w - f)
    m = atlas.hash_unit(seed, n).astype(np.float32)
    wide = np.where(f < w / 2, n, n + 1) % element == 0
    joint = d < np.where(wide, 0.85, 0.5)
    fibre = atlas.noise(c, seed + 1, 0.55, 26.0)[sy, sx]
    c.mid[sy, sx] = ID_BOARD
    c.shade[sy, sx] = (1.0 + tone * (m - 0.5) + 0.028 * fibre) * np.where(joint, 0.60, 1.0)
    c.ao[sy, sx] = np.where(joint, 0.72, 1.0)
    c.height[sy, sx] = np.where(joint, -0.010, 0.0)


def felt(c, y0, h, pitch=64.0):
    """Roof felt on a full-width band, V up the slope from the eave: its
    sheets' laps every *pitch* px, some a shade apart."""
    c.paint(0, ATLAS, y0 - PAD, y0 + h + PAD, ID_ROOF, 1.0, 1.0, height=0.0)
    for i in range(int(round(ATLAS / pitch))):
        q = i * pitch
        c.mul(q, q + pitch, y0 - PAD, y0 + h + PAD, 1.0 + 0.10 * (float(atlas.hash_unit(21, i)) - 0.5))
        c.mul(q, q + 1.0, y0 - PAD, y0 + h + PAD, 0.80)


def casing(c, r, e, foot=False):
    """A casing *e* metres wide round an opening; the opening's rect."""
    x, y, w, h, p = r
    c.paint(*bled(r), ID_EDGE, 1.0, 1.0, height=0.02)
    b = (x + e * p, x + w - e * p, y + (0.0 if foot else e * p), y + h - e * p)
    c.mul(b[0] - 1, b[1] + 1, b[2] - 1, b[3] + 1, 0.80, ao=0.8)
    return b


def pane(c, x0, x1, y0, y1):
    c.paint(x0 - 1.2, x1 + 1.2, y0 - 1.2, y1 + 1.2, ID_RUBBER, 1.0, 0.85, height=0.004)
    c.paint(x0, x1, y0, y1, ID_GLASS, 1.0, 0.95, height=0.0)


def window(c, r, e, n, frame=4.5):
    """A cased window of *n* panes side by side."""
    a, b, lo, hi = casing(c, r, e)
    c.paint(a, b, lo, hi, ID_EDGE, 0.94, 0.95, height=0.0)
    w = (b - a) / n
    for i in range(n):
        pane(c, a + i * w + frame, a + (i + 1) * w - frame, lo + frame, hi - frame)


def section_door(c, r, width, height, panels=6, lights=(0.22, 0.50, 0.78), row=3):
    """A sectional door's leaf in level panels, small *lights* in one *row*,
    the casing the rest of the region: V from the ground."""
    x, y, w, h, p = r
    c.paint(*bled(r), ID_EDGE, 1.0, 1.0, height=0.02)
    a, b = x + (w - width * p) / 2, x + (w + width * p) / 2
    lo, hi = y, y + height * p
    c.paint(a, b, lo - PAD, hi, ID_DOOR, 1.0, 1.0, height=0.0)
    s = (hi - lo) / panels
    for i in range(panels):
        z = lo + i * s
        c.mul(a, b, z, z + s, 1.0 + 0.07 * (float(atlas.hash_unit(9, i)) - 0.5))
        for q in (1, 2, 3):
            c.mul(a, b, z + s * q / 4 - 0.6, z + s * q / 4 + 0.6, 0.86)
        if i:
            c.paint(a, b, z - 0.8, z + 0.8, ID_DOOR, 0.56, 0.7, height=-0.01)
    for f in lights:
        m = a + f * (b - a)
        pane(c, m - 18, m + 18, lo + row * s + 9, lo + (row + 1) * s - 9)
    c.paint(a, b, lo - PAD, lo + 3.0, ID_RUBBER, 1.0, 0.85, height=0.0)
    for q in (a, b - 4):
        c.mul(q, q + 4, lo, hi, 0.80, ao=0.72)
    c.mul(a, b, hi - 5, hi, 0.76, ao=0.7)


def steel_door(c, r, e, light=True):
    """A cased steel leaf, with a tall light beside its handle or without."""
    a, b, lo, hi = casing(c, r, e, foot=True)
    p = r[4]
    c.paint(a, b, lo - PAD, hi, ID_DOOR, 1.0, 1.0, height=0.0)
    for q in ((a, a + 1.2), (b - 1.2, b)):
        c.mul(*q, lo, hi, 0.6, ao=0.7)
    c.mul(a, b, hi - 1.4, hi, 0.6, ao=0.7)
    if light:
        pane(c, a + 0.52 * p, b - 0.14 * p, lo + 0.95 * p, hi - 0.18 * p)
    c.paint(a + 3, b - 3, lo + 2, lo + 13, ID_HANDLE, 0.8, 1.0, height=0.003)
    x, z = a + 0.12 * p, lo + 1.02 * p
    c.paint(x - 1.5, x + 1.5, z - 5, z + 5, ID_HANDLE, 1.0, 0.9, height=0.01)
    c.stroke((x, z + 1), (x + 8, z + 1), 2.2, ID_HANDLE, 1.0, 0.9, height=0.04)


def sign(c, r, text, cap, weight, track=0.10, rim=1.4):
    """A painted board with its word: *cap* and *weight* in metres."""
    x, y, w, h, p = r
    c.paint(*bled(r), ID_SIGN, 1.0, 1.0, height=0.03)
    if rim:
        for q in ((x - PAD, x + w + PAD, y - PAD, y + rim), (x - PAD, x + w + PAD, y + h - rim, y + h + PAD),
                  (x - PAD, x + rim, y - PAD, y + h + PAD), (x + w - rim, x + w + PAD, y - PAD, y + h + PAD)):
            c.mul(*q, 0.80)
    lettering.centred_text(c, text, (x, y, w, h), cap * p, weight * p, ID_LETTER, track, height=0.034)


def picture(c, r, layers):
    """A far tier's whole wall as one small region *r*, sampled from what the
    canvas already holds, so that it needs no cut round its openings. Each of
    *layers*, in order, is ((s0, s1, z0, z1), fn): over that part of the wall,
    in metres from the region's lower-left corner, fn(s, z) gives the atlas
    pixels (x, y) shown there. Flat: the relief would be steeper than it is at
    the smaller scale. Call it after weathering and grain, before pad()."""
    x, y, w, h, p = r
    sy, sx, Y, X = c.field(*bled(r))
    s, z = np.clip((X - x) / p, 0.0, w / p - 1e-4), np.clip((Y - y) / p, 0.0, h / p - 1e-4)
    n = c.mid.shape[0]
    fields = [c.mid, c.shade, c.ao] + (list(c.weather.f.values()) if c.weather else [])
    out = [a[sy, sx].copy() for a in fields]
    for (s0, s1, z0, z1), fn in layers:
        hit = (s >= s0) & (s < s1) & (z >= z0) & (z < z1)
        u, v = fn(s[hit], z[hit])
        ix = np.floor(np.asarray(u) * c.ss).astype(int) % n
        iy = np.clip(np.floor(np.asarray(v) * c.ss).astype(int), 0, n - 1)
        for a, o in zip(fields, out):
            o[hit] = a[iy, ix]
    for a, o in zip(fields, out):
        a[sy, sx] = o
    c.height[sy, sx] = 0.0


# ================================================================== finish
def grain(c, mineral=(ID_CONC, ID_ROOF)):
    """The uneven tone of every surface, and pores in the mineral ones."""
    c.shade *= 1.0 + 0.018 * atlas.noise(c, 3, 40.0) + 0.010 * atlas.noise(c, 4, 8.0)
    m = np.isin(c.mid, mineral)
    pores = atlas.noise(c, 9, 0.8)
    c.shade[m] *= 1.0 + 0.045 * pores[m]
    c.height[m] += 0.0005 * pores[m]
    DF.grain(c, ID_FLOOR, pores)


def lut(palette, fixed, painted={}):
    t = np.zeros((256, 3), np.float32)
    for i, col in {**FIXED, **fixed}.items():
        t[i] = col
    for i, k in {**PAINTED, **painted}.items():
        t[i] = palette[k] if k in palette else palette[FALLBACK[k]]
    return t


def export(asset, out_dir, c, variants, surface={}, fixed={}, dusty=(ID_WALL, ID_DOOR, ID_EDGE, ID_STEEL),
           painted={}, emit={}):
    """The texture set from the painted and padded canvas *c*: ORM, normal
    map, emission and an albedo per colour. *surface* and *fixed* add an
    asset's own materials of one tone, *painted* those that take a name
    of its variants' palettes, *emit* what else it lights and in what colour,
    such as a sign's letters. Every pane of the mask is the lit room behind
    it, neutral grey; a lamp is an even warm white."""
    os.makedirs(out_dir, exist_ok=True)
    cav = atlas.cavity(c, radius_px=1.5, depth_m=0.012)
    c.weather.dust(cav, dusty, amount=0.10)
    rough = 0.04 * atlas.noise(c, 13, 20.0)
    rough[np.isin(c.mid, (ID_GLASS, ID_LAMP, ID_BEACON))] = 0.0
    path = os.path.join(out_dir, asset)
    glass = atlas.coverage(c, ID_GLASS)
    mask = atlas.emission_colours(c, {**EMIT, **emit})
    if (glass > 0).any():
        mask = glazing.night_rooms(glass > 0, mask)
    out = [atlas.save(atlas.orm(c, {**SURFACE, **surface}, rough, 0.4 * cav), path + "_orm.png"),
           atlas.save(atlas.normal_map(c, flat_ids=(ID_GLASS,)), path + "_normal.png"),
           atlas.save(mask, path + "_emission.png")]
    for v, palette in variants.items():
        rgb = atlas.albedo(c, lut(palette, fixed, painted), grime=0.12 * cav)
        if (glass > 0).any():
            rgb = glazing.rooms(glass >= 0.5, rgb)
        out.append(atlas.save(rgb, "%s_albedo_%s.png" % (path, v)))
    return out
