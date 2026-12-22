# SPDX-License-Identifier: GPL-3.0-or-later

"""Texture set of tukkivastaanotto_nosturi, and the numbers its mesh shares.

    python3 facade_atlas.py export

writes export/: an albedo per colour, and one ORM, normal map and emission
mask for all of them. build.py imports this module, so the layout, the sizes
of the openings and the logs on the table are stated here once.

Build frame: x along the front from its left end, 0..40; y from the front
plane back, 0..10.8; z up. V runs up in every region.

The sheet: two bands the width of the atlas that wrap in U (the concrete, V
its height from the ground; the ribbed sheet over it), and above them shelves
of single pictures. The log ends and bark are scripts/roundwood.py's.
"""

import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "scripts"))
import atlas  # noqa: E402
import door_floor as DF  # noqa: E402
import glazing  # noqa: E402
import lettering  # noqa: E402
import roundwood as RW  # noqa: E402
import weathering  # noqa: E402

ASSET = "tukkivastaanotto_nosturi"
ATLAS, PPM, PAD = 1024, 64.0, 3
DEFAULT_VARIANT = "red_sheet"
VARIANTS = {
    # wall: the ribbed sheet; edge: flashings, casings and the control room's
    # frames; sign and letter: the painted sign; door: leaves; rail: pipe rails
    "red_sheet": {"wall": (122, 52, 44), "edge": (212, 208, 198), "sign": (212, 208, 198),
                  "letter": (72, 38, 34), "door": (94, 100, 104), "rail": (206, 202, 192)},
    "dark_green_sheet": {"wall": (52, 74, 58), "edge": (212, 210, 200), "sign": (212, 210, 200),
                         "letter": (40, 56, 46), "door": (98, 104, 100), "rail": (206, 204, 194)},
    "grey_blue_sheet": {"wall": (92, 108, 122), "edge": (190, 194, 194), "sign": (198, 202, 202),
                        "letter": (54, 66, 78), "door": (70, 82, 94), "rail": (186, 190, 190)},
    "white_grey": {"wall": (214, 214, 208), "edge": (140, 146, 150), "sign": (140, 146, 150),
                   "letter": (228, 228, 222), "door": (120, 126, 130), "rail": (140, 146, 150)},
    "sand_brown": {"wall": (190, 172, 142), "edge": (88, 68, 54), "sign": (88, 68, 54),
                   "letter": (214, 200, 172), "door": (100, 80, 64), "rail": (96, 76, 62)},
}

# ================================================================= the house
HX0, HX1, HY0, HY1 = 0.8, 11.2, 1.0, 10.4       # its walls
Z_BASE, Z_WALL = 2.8, 7.0                       # the concrete, and the parapet
CORNER = 0.16
CASE = 0.08                                     # a casing's width
SDOOR, SDOOR_X, SDOOR_D = (3.6, 3.6), 3.4, 0.40
ENTRY, ENTRY_X, ENTRY_D = (1.0, 2.1), 9.2, 0.25
CTRL, CTRL_X, CTRL_Z = (2.4, 1.2), 9.2, 4.2     # the control storey's front window
WIN, WIN_D = (1.2, 1.2), 0.12
SIGN, SIGN_X, SIGN_Z = (4.9, 0.9), 3.9, 5.25
Z_CTRL = 3.3                                    # the control storey's floor
BAY_L, BAY_H, BAY_W = 3.2, 1.40, 1.15           # the bay's glass: long side, height, ends

# ============================================================ the log table
TX0, TX1, TY0, TY1, TZ = 23.0, 39.7, 3.3, 9.1, 1.2
LOG_Y = (3.42, 8.98)                            # the logs' ends, front and rear
GROW = 1.10


def _heap(x0, x1, height, skew, seed):
    """The logs on the outside of a heap on the table, from its left foot to
    its right one: ((x, z, r) at the front, at the rear), and the outward
    direction at each. The heap's outline is a skewed arch with a wave on it."""
    t = np.linspace(0.0, 1.0, 1200)
    x = x0 + (x1 - x0) * t
    arch = np.clip(np.sin(np.pi * t ** skew), 0.0, None) ** 0.62
    wave = 0.10 * np.sin(5.3 * np.pi * t + seed) + 0.06 * np.sin(11.0 * np.pi * t + 2 * seed)
    z = TZ + 0.04 + arch * (height + wave * arch)
    s = np.concatenate([[0.0], np.cumsum(np.hypot(np.diff(x), np.diff(z)))])
    logs, normals = [], []
    at, k = 0.0, 0
    while True:
        r = 0.105 + 0.065 * float(atlas.hash_unit(seed, k))
        jit = [0.045 * (float(atlas.hash_unit(seed, k, 3 + e)) - 0.5) for e in (0, 1)]
        at += r
        while at + r * GROW < s[-1]:            # on until it clears the logs before it
            i = int(np.searchsorted(s, at))
            p, q = max(i - 9, 0), min(i + 9, 1199)
            d = np.hypot(x[q] - x[p], z[q] - z[p])
            n = (float(-(z[q] - z[p]) / d), float((x[q] - x[p]) / d))
            ends = []
            for e in (0, 1):
                re = r * (1.0, 0.92)[e]
                cz = z[i] - n[1] * (r - jit[e])
                ends.append((float(x[i] - n[0] * (r - jit[e])), float(max(cz, TZ + re * 1.16 + 0.01)), re))
            if all(np.hypot(g[e][0] - ends[e][0], g[e][1] - ends[e][1])
                   > 1.156 * (g[e][2] + ends[e][2]) + 0.012 for g in logs[-3:] for e in (0, 1)):
                break
            at += 0.01
        else:
            break
        logs.append(tuple(ends))
        normals.append(n)
        k += 1
    return logs, normals


HEAP_BOX = ((30.2, 39.5, 1.95, 0.92, 3), (23.5, 28.9, 1.25, 1.10, 8))
HEAPS = [_heap(*q) for q in HEAP_BOX]


def heap_line(h, e, inset):
    """The heap's outline under or over its outer logs: each one's centre
    moved along its outward direction by *inset* radii."""
    logs, normals = HEAPS[h]
    return [(q[e][0] + inset * q[e][2] * n[0], q[e][1] + inset * q[e][2] * n[1])
            for q, n in zip(logs, normals)]


def _proud(h):
    """Ends standing out of the heap's two faces: (x, z, r, how far)."""
    line = np.array(heap_line(h, 0, -2.4))
    out, x0, x1 = [], HEAP_BOX[h][0], HEAP_BOX[h][1]
    for k in range(120):
        r = 0.10 + 0.05 * float(atlas.hash_unit(71 + h, k))
        x = x0 + (x1 - x0) * float(atlas.hash_unit(72 + h, k))
        z = TZ + 1.9 * float(atlas.hash_unit(73 + h, k))
        i = np.argsort(line[:, 0])
        top = np.interp(x, line[i, 0], line[i, 1], left=0.0, right=0.0)
        if z - r < TZ + 0.05 or z + r > top or any(
                np.hypot(x - q[0], z - q[1]) < 0.75 for q in out):
            continue
        out.append((x, z, r, 0.05 + 0.09 * float(atlas.hash_unit(74 + h, k))))
    return out


PROUD = [_proud(h) for h in (0, 1)]
HEAP_TOP = [max(q[e][1] + q[e][2] for q in logs for e in (0, 1)) + 0.03 for logs, _n in HEAPS]

# ==================================================================== layout
CONC_Y0, SHEET_Y0, SHEET_P = 6.0, 193.0, 40.0
SHEET_H = (Z_WALL - Z_BASE) * SHEET_P
RIB = 0.25
LOG_L, BARKS = 5.2, 6
DECK_P, FIELD_P, ROOF_P = 28.0, 28.0, 26.0
ROOF_IN = 0.25                                  # the parapet's thickness


def _shelves():
    """The single pictures, shelf by shelf from the bands up: name ->
    (x, y, w, h, px per metre)."""
    def size(w, h, p=PPM):
        return (w * p, h * p, p)
    e2 = 2 * CASE
    col = {"sdoor": size(SDOOR[0] + 0.2, SDOOR[1] + 0.1)}
    sub1 = {"entry": size(ENTRY[0] + e2, ENTRY[1] + CASE),
            "roof": size(HX1 - HX0 - 2 * ROOF_IN, (HY1 - HY0) / 2.0 - ROOF_IN, ROOF_P),
            "cabside": size(1.30, 1.6), "cabfront": size(0.95, 1.6), "engine": size(1.5, 1.05),
            "field": size(2.8, 5.0, FIELD_P)}
    sub2 = {"bay": size(BAY_L, BAY_H), "bayend": size(BAY_W, BAY_H),
            "ctrl": size(CTRL[0] + e2, CTRL[1] + e2), "win": size(WIN[0] + e2, WIN[1] + e2),
            "deck": size(6.2, 3.1, DECK_P)}
    heaps = [size(b[1] - b[0], t - TZ) for b, t in zip(HEAP_BOX, HEAP_TOP)]
    rows = [{"heap0": heaps[0], "sign": size(*SIGN), "bark": (90.0, 90.0, 40.0)},
            {"heap1": heaps[1], "lattice": size(6.0, 0.9), "chute": size(1.6, 1.4),
             "hood": size(1.5, 1.4)},
            {"log%d" % i: (LOG_L * PPM, 44.0, PPM) for i in range(3)},
            {"log%d" % i: (LOG_L * PPM, 44.0, PPM) for i in range(3, 6)},
            {"fl_sdoor": size(SDOOR[0], SDOOR_D + DF.T), "fl_entry": size(ENTRY[0], ENTRY_D + DF.T),
             "boom": size(8.0, 0.44, 48.0)}]
    out, g = {}, 6.0

    def lay(items, x, y):
        for name, (w, h, p) in items.items():
            out[name] = (x, y, w, h, p)
            x += float(np.ceil(w)) + g
        return y + float(np.ceil(max(q[1] for q in items.values()))) + g
    y = SHEET_Y0 + SHEET_H + 8.0
    top = lay(col, g, y)
    x = g + float(np.ceil(col["sdoor"][0])) + g
    top = max(top, lay(sub2, x, lay(sub1, x, y)))
    for items in rows:
        top = lay(items, g, top)
    return out, top


R, _TOP = _shelves()
PATCH_NAMES = ("edge", "wall", "door", "dark", "steel", "steeld", "conc", "conct", "rail", "end",
               "lamp", "reveal", "soffit", "cab", "rubber")
PATCHES = {n: (6 + 22 * i, _TOP, 16, 16) for i, n in enumerate(PATCH_NAMES)}
STRIP_X = 6 + 22 * len(PATCHES) + 2
PIPE_STRIP = (_TOP + 3.0, _TOP + 13.0)          # the rails' and the ladder's paint, full rows
FLOORS = {"sdoor": DF.Floor(R["fl_sdoor"][0], R["fl_sdoor"][1], SDOOR[0], SDOOR_D),
          "entry": DF.Floor(R["fl_entry"][0], R["fl_entry"][1], ENTRY[0], ENTRY_D)}

# ================================================================ materials
WOOD = RW.Wood(0)
(ID_CONC, ID_WALL, ID_EDGE, ID_DOOR, ID_GLASS, ID_LAMP, ID_SIGN, ID_LETTER, ID_STEEL, ID_ROOF,
 ID_DARK, ID_RAIL, ID_FLOOR, ID_BARK, ID_CAB, ID_RUBBER, ID_HANDLE) = range(20, 37)
SURFACE = {**WOOD.surface(), ID_CONC: (0.88, 0.0), ID_WALL: (0.52, 0.0), ID_EDGE: (0.50, 0.0),
           ID_DOOR: (0.55, 0.0), ID_GLASS: (0.08, 0.0), ID_LAMP: (0.35, 0.0),
           ID_SIGN: (0.50, 0.0), ID_LETTER: (0.55, 0.0), ID_STEEL: (0.52, 0.35),
           ID_ROOF: (0.92, 0.0), ID_DARK: (0.90, 0.0), ID_RAIL: (0.50, 0.0),
           ID_FLOOR: DF.SURFACE, ID_BARK: (0.95, 0.0), ID_CAB: (0.48, 0.0),
           ID_RUBBER: (0.85, 0.0), ID_HANDLE: (0.40, 0.8)}
FIXED = {**WOOD.colours(), ID_CONC: (150, 147, 140), ID_GLASS: (56, 60, 64),
         ID_LAMP: (206, 196, 172), ID_STEEL: (86, 101, 112), ID_ROOF: (78, 78, 78),
         ID_DARK: (34, 33, 32), ID_FLOOR: DF.COLOUR, ID_BARK: (88, 62, 44),
         ID_CAB: (186, 188, 184), ID_RUBBER: (40, 40, 41), ID_HANDLE: (150, 152, 152)}
EMIT = {ID_GLASS: (255, 255, 255), ID_LAMP: (255, 206, 140)}
LIT_FACTOR = (1.0, 0.86, 0.62)


def bled(name, e=PAD):
    x, y, w, h, _p = R[name]
    return (x - e, x + w + e, y - e, y + h + e)


# ================================================================= painters
def paint_concrete(c):
    """Cast walls: board joints a panel's width apart, one level joint, tie
    holes. Wraps in U."""
    y0, h = CONC_Y0, Z_BASE * PPM
    c.paint(0, ATLAS, y0 - PAD, y0 + h + PAD, ID_CONC, 1.0, 1.0, height=0.0)
    for i in range(8):
        x = i * 128.0
        c.mul(x, x + 128, y0 - PAD, y0 + h + PAD, 1.0 + 0.09 * (float(atlas.hash_unit(4, i)) - 0.5))
        for a, b in ((x, x + 0.8), (x + 127.2, x + 128)):
            c.mul(a, b, y0 - PAD, y0 + h + PAD, 0.72, ao=0.8)
        for dx in (32, 96):
            for z in (0.35, 1.05, 1.75, 2.45):
                c.disc(x + dx, y0 + z * PPM, 1.4, ID_CONC, 0.62, 0.7, height=-0.01)
    for z in (1.4,):
        c.mul(0, ATLAS, y0 + z * PPM - 0.6, y0 + z * PPM + 0.6, 0.74, ao=0.8)


def ribs(c, x0, x1, y0, y1, x_ref, vertical=True):
    """Trapezoid sheet, a rib every RIB, over a rect."""
    sy, sx, Y, X = c.field(x0, x1, y0, y1)
    t = (((X - x_ref) if vertical else (Y - x_ref)) / (RIB * PPM)) % 1.0
    up = atlas.smoothstep(0.08, 0.20, t) * (1.0 - atlas.smoothstep(0.62, 0.74, t))
    c.mid[sy, sx] = ID_WALL
    c.shade[sy, sx] = 0.86 + 0.14 * up
    c.ao[sy, sx] = 0.84 + 0.16 * up
    c.height[sy, sx] = 0.035 * up


def paint_sheet(c):
    """The upper walls: ribbed sheet under a parapet flashing, over a drip."""
    y0, y1 = SHEET_Y0, SHEET_Y0 + SHEET_H
    ribs(c, 0, ATLAS, y0 - PAD, y1 + PAD, 0.0)
    c.mul(0, ATLAS, y1 - 0.30 * SHEET_P, y1 - 0.24 * SHEET_P, 0.70, ao=0.75)
    c.paint(0, ATLAS, y1 - 0.24 * SHEET_P, y1 + PAD, ID_EDGE, 1.0, 1.0, height=0.05)
    c.paint(0, ATLAS, y0 - PAD, y0 + 0.12 * SHEET_P, ID_EDGE, 0.92, 0.9, height=0.05)
    c.mul(0, ATLAS, y0 + 0.12 * SHEET_P, y0 + 0.18 * SHEET_P, 0.86, ao=0.9)


def casing(c, name, e=CASE, foot=False):
    """A casing round an opening; the opening's rect."""
    x, y, w, h, p = R[name]
    c.paint(*bled(name), ID_EDGE, 1.0, 1.0, height=0.02)
    b = (x + e * p, x + w - e * p, y + (0.0 if foot else e * p), y + h - e * p)
    c.mul(b[0] - 1, b[1] + 1, b[2] - 1, b[3] + 1, 0.80, ao=0.8)
    return b


def pane(c, x0, x1, y0, y1):
    c.paint(x0 - 1.2, x1 + 1.2, y0 - 1.2, y1 + 1.2, ID_RUBBER, 1.0, 0.85, height=0.004)
    c.paint(x0, x1, y0, y1, ID_GLASS, 1.0, 0.95, height=0.0)


def paint_windows(c):
    for name, n in (("ctrl", 3), ("win", 1)):
        a, b, lo, hi = casing(c, name)
        c.paint(a, b, lo, hi, ID_EDGE, 0.94, 0.95, height=0.0)
        w = (b - a) / n
        for i in range(n):
            pane(c, a + i * w + 4.5, a + (i + 1) * w - 4.5, lo + 4.5, hi - 4.5)
    # the bay: panes between slim frames, nothing but glass on its ends
    x, y, w, h, _p = R["bay"]
    c.paint(*bled("bay"), ID_EDGE, 0.96, 0.95, height=0.01)
    for i in range(4):
        pane(c, x + i * w / 4 + 4, x + (i + 1) * w / 4 - 4, y + 4.5, y + h - 4.5)
    x, y, w, h, _p = R["bayend"]
    c.paint(*bled("bayend"), ID_EDGE, 0.96, 0.95, height=0.01)
    pane(c, x + 5, x + w - 14, y + 4.5, y + h - 4.5)


def paint_sdoor(c):
    """The service door: a sectional leaf in five panels, two small lights."""
    x, y, w, h, p = R["sdoor"]
    c.paint(*bled("sdoor"), ID_EDGE, 1.0, 1.0, height=0.02)
    a, b, lo, hi = x + 0.1 * p, x + w - 0.1 * p, y, y + SDOOR[1] * p
    c.paint(a, b, lo - PAD, hi, ID_DOOR, 1.0, 1.0, height=0.0)
    n, s = 6, (hi - lo) / 6.0
    for i in range(n):
        z = lo + i * s
        c.mul(a, b, z, z + s, 1.0 + 0.07 * (float(atlas.hash_unit(9, i)) - 0.5))
        for q in (1, 2, 3):
            c.mul(a, b, z + s * q / 4 - 0.6, z + s * q / 4 + 0.6, 0.86)
        if i:
            c.paint(a, b, z - 0.8, z + 0.8, ID_DOOR, 0.56, 0.7, height=-0.01)
    for f in (0.22, 0.50, 0.78):
        m = a + f * (b - a)
        pane(c, m - 18, m + 18, lo + 3 * s + 9, lo + 4 * s - 9)
    c.paint(a, b, lo - PAD, lo + 3.0, ID_RUBBER, 1.0, 0.85, height=0.0)
    for q in (a, b - 4):
        c.mul(q, q + 4, lo, hi, 0.80, ao=0.72)
    c.mul(a, b, hi - 5, hi, 0.76, ao=0.7)


def paint_entry(c):
    """The entrance: a steel leaf with a tall light beside the handle."""
    a, b, lo, hi = casing(c, "entry", foot=True)
    p = R["entry"][4]
    c.paint(a, b, lo - PAD, hi, ID_DOOR, 1.0, 1.0, height=0.0)
    for q in ((a, a + 1.2), (b - 1.2, b)):
        c.mul(*q, lo, hi, 0.6, ao=0.7)
    c.mul(a, b, hi - 1.4, hi, 0.6, ao=0.7)
    pane(c, a + 0.52 * p, b - 0.14 * p, lo + 0.95 * p, hi - 0.18 * p)
    c.paint(a + 3, b - 3, lo + 2, lo + 13, ID_HANDLE, 0.8, 1.0, height=0.003)
    x, z = a + 0.12 * p, lo + 1.02 * p
    c.paint(x - 1.5, x + 1.5, z - 5, z + 5, ID_HANDLE, 1.0, 0.9, height=0.01)
    c.stroke((x, z + 1), (x + 8, z + 1), 2.2, ID_HANDLE, 1.0, 0.9, height=0.04)


def paint_sign(c):
    x, y, w, h, p = R["sign"]
    c.paint(*bled("sign"), ID_SIGN, 1.0, 1.0, height=0.03)
    for r in ((x - PAD, x + w + PAD, y - PAD, y + 1.4), (x - PAD, x + w + PAD, y + h - 1.4, y + h + PAD),
              (x - PAD, x + 1.4, y - PAD, y + h + PAD), (x + w - 1.4, x + w + PAD, y - PAD, y + h + PAD)):
        c.mul(*r, 0.80)
    lettering.centred_text(c, "KUORIMO", (x, y, w, h), 0.56 * p, 0.105 * p, ID_LETTER, 0.10,
                           height=0.034)


def paint_crane(c):
    """The cab's faces, the machine house and the boom."""
    for name, back in (("cabside", 0.34), ("cabfront", 0.0)):
        x, y, w, h, p = R[name]
        c.paint(*bled(name), ID_CAB, 1.0, 1.0, height=0.01)
        c.mul(x - PAD, x + w + PAD, y - PAD, y + 4, 0.75, ao=0.8)
        pane(c, x + 5 + back * p * 0.9, x + w - 5, y + (0.62 if back else 0.40) * p, y + h - 0.16 * p)
        if back:                                        # the door's shut line
            c.mul(x + 0.36 * p, x + 0.38 * p, y + 4, y + h - 5, 0.55, ao=0.6)
            c.paint(x + 0.42 * p, x + 0.56 * p, y + 0.50 * p, y + 0.53 * p, ID_HANDLE, 0.8, 0.9,
                    height=0.02)
    x, y, w, h, p = R["engine"]
    c.paint(*bled("engine"), ID_STEEL, 1.0, 1.0, height=0.0)
    for i in range(9):
        z = y + 0.30 * p + i * 4.2
        c.paint(x + 0.18 * p, x + 0.82 * p, z, z + 2.0, ID_DARK, 1.2, 0.5, height=-0.01)
    c.mul(x + 0.98 * p, x + 1.0 * p, y + 3, y + h - 3, 0.55, ao=0.6)
    c.mul(x - PAD, x + w + PAD, y - PAD, y + 3, 0.7, ao=0.8)
    x, y, w, h, p = R["boom"]
    c.paint(*bled("boom"), ID_STEEL, 1.0, 1.0, height=0.0)
    for k in range(9):
        q = x + (k + 0.5) * w / 9
        c.mul(q - 0.8, q + 0.8, y - PAD, y + h + PAD, 0.80, ao=0.9)
    for r in ((y - PAD, y + 1.6), (y + h - 1.6, y + h + PAD)):
        c.mul(x - PAD, x + w + PAD, *r, 0.78, ao=0.9)


def paint_plant(c):
    """The conveyor's lattice side, the hood, the bark chute, the table's
    deck with its chains, the roof."""
    x, y, w, h, p = R["lattice"]
    c.paint(*bled("lattice"), ID_DARK, 1.35, 0.6, height=-0.03)
    n = 6
    clip = (x - PAD, y - PAD, w + 2 * PAD, h + 2 * PAD)
    for i in range(n):
        a, b = x + i * w / n, x + (i + 1) * w / n
        lo, hi = (y + 5, y + h - 9) if i % 2 else (y + h - 9, y + 5)
        c.stroke((a, lo), (b, hi), 6.0, ID_STEEL, 0.92, 0.95, clip=clip, height=0.0)
    for i in range(n + 1):
        q = x + i * w / n
        c.paint(max(q - 4, x - PAD), min(q + 4, x + w + PAD), y - PAD, y + h + PAD, ID_STEEL, 1.0, 1.0,
                height=0.02)
    c.paint(x - PAD, x + w + PAD, y - PAD, y + 9, ID_STEEL, 0.96, 1.0, height=0.03)
    c.paint(x - PAD, x + w + PAD, y + h - 16, y + h + PAD, ID_STEEL, 1.04, 1.0, height=0.03)
    for name in ("hood", "chute"):
        x, y, w, h, p = R[name]
        ribs(c, *bled(name), x)
        if name == "hood":
            c.paint(x - PAD, x + w + PAD, y + h - 9, y + h + PAD, ID_EDGE, 1.0, 1.0, height=0.05)
        else:
            c.paint(*bled(name), ID_STEEL, 1.0, 1.0, height=0.0)
            for f in (0.02, 0.5, 0.98):
                q = y + f * h
                c.paint(x - PAD, x + w + PAD, q - 2.5, q + 2.5, ID_STEEL, 1.12, 1.0, height=0.03)
                c.mul(x - PAD, x + w + PAD, q - 4.5, q - 2.5, 0.75, ao=0.8)
    x, y, w, h, p = R["bark"]
    c.paint(*bled("bark"), ID_BARK, 1.0, 0.95, height=0.0)
    sl = c.sl(*bled("bark"))
    n = atlas.noise(c, 31, 1.4, 0.9)[sl] + 0.8 * atlas.noise(c, 32, 4.0)[sl]
    c.shade[sl] = 1.0 + 0.22 * n
    c.height[sl] = 0.02 * n
    x, y, w, h, p = R["deck"]
    c.paint(*bled("deck"), ID_STEEL, 0.62, 0.8, height=0.0)
    for i in range(5):                                      # U runs along the table
        q = y + (i + 0.5) * h / 5
        c.paint(x - PAD, x + w + PAD, q - 5.0, q + 5.0, ID_STEEL, 1.05, 1.0, height=0.08)
        c.paint(x - PAD, x + w + PAD, q - 1.8, q + 1.8, ID_DARK, 1.6, 0.8, height=0.06)
    sl = c.sl(*bled("deck"))                                # bark litter between them
    litter = (atlas.noise(c, 33, 2.2)[sl] > 0.75) & (c.mid[sl] == ID_STEEL)
    c.mid[sl] = np.where(litter, ID_BARK, c.mid[sl])
    c.paint(*bled("roof"), ID_ROOF, 1.0, 1.0, height=0.0)
    x, y, w, h, p = R["roof"]
    for i in range(1, 10):
        q = x + i * p
        c.mul(q - 0.4, q + 0.4, y - PAD, y + h + PAD, 0.86)
    c.mul(x - PAD, x + w + PAD, y - PAD, y + 7, 0.85, ao=0.75)      # under the parapet


def paint_wood(c):
    """The heaps' two faces share one picture a heap, painted from the front;
    the bark strips; a field of logs side by side for the far tier."""
    for h, (logs, _n) in enumerate(HEAPS):
        x, y, w, hh, p = R["heap%d" % h]
        x0, x1 = HEAP_BOX[h][:2]
        line = np.array(heap_line(h, 0, -1.25))
        i = np.argsort(line[:, 0])
        fixed = [q[0] for q in logs] + [q[:3] for q in PROUD[h]]
        def under(q):
            return np.interp(q, line[i, 0], line[i, 1], left=TZ, right=TZ)
        # the outer logs lie over the area pack() fills, so they do not count
        area = float(np.mean(under(np.linspace(x0, x1, 400)) - TZ)) * (x1 - x0)
        over = sum(np.pi * q[0][2] ** 2 for q in logs) / area
        rows = RW.pack(fixed, (0.08, 0.165), x0 + 0.05, x1 - 0.05, TZ + 0.02, under, seed=(26, 31)[h],
                       fill=1.02 + over)
        print("heap%d: %d logs" % (h, len(rows)))
        WOOD.stack(c, (x, y, w, hh), p, x0, TZ, rows, seed=25 + h, bleed=PAD)
    for k in range(BARKS):
        x, y, w, h, p = R["log%d" % k]
        WOOD.bark(c, (x, y, w, h), ("spruce", "pine", "spruce", "pine", "spruce", "pine")[k],
                  seed=80 + k, along="x", ppm=p, bleed=PAD)
    x, y, w, h, p = R["field"]
    q, k = x, 0
    while q < x + w - 1:
        d = min((0.22 + 0.10 * float(atlas.hash_unit(91, k))) * p, x + w - q)
        WOOD.bark(c, (q, y, d, h), "pine" if atlas.hash_unit(92, k) < 0.4 else "spruce", seed=100 + k,
                  along="y", ppm=p, bleed=0, rounded=d / p / 2.0)
        q, k = q + d, k + 1


PATCH_SPEC = {
    "edge": (ID_EDGE, 1.0, 1.0), "wall": (ID_WALL, 0.94, 0.95), "door": (ID_DOOR, 1.0, 1.0),
    "dark": (ID_DARK, 1.0, 0.6), "steel": (ID_STEEL, 1.0, 1.0), "steeld": (ID_STEEL, 0.62, 0.8),
    "conc": (ID_CONC, 0.92, 0.9), "conct": (ID_CONC, 1.05, 1.0), "rail": (ID_RAIL, 1.0, 1.0),
    "end": (WOOD.id["end"], 0.95, 1.0), "lamp": (ID_LAMP, 1.0, 1.0),
    "reveal": (ID_EDGE, 0.86, 0.80), "soffit": (ID_EDGE, 0.80, 0.75), "cab": (ID_CAB, 1.0, 1.0),
    "rubber": (ID_RUBBER, 1.0, 0.9),
}


# ================================================================== checks
def check_regions():
    rects = {k: v[:4] for k, v in R.items()}
    rects.update({"patch_" + k: r for k, r in PATCHES.items()})
    bad = atlas.region_problems(rects, ATLAS, bands_top=SHEET_Y0 + SHEET_H)
    if CONC_Y0 + Z_BASE * PPM + 6 > SHEET_Y0:
        bad.append("the bands crowd one another")
    if bad:
        raise ValueError("atlas layout: " + "; ".join(bad))


# ================================================================= weather
def weather(c):
    """A works in daily use: wet concrete feet, runs under the parapet and
    the drip, bark dirt on the table and the plant, light rust on steel."""
    w = weathering.Weather(c, clean=(ID_GLASS, ID_LAMP), steel=(ID_STEEL, ID_RAIL, ID_HANDLE))
    w.grime(0.05)
    w.fade((ID_WALL, ID_EDGE, ID_DOOR, ID_SIGN, ID_STEEL), 0.10, 0.02)
    w.wash((ID_WALL,), 0.014)
    y0 = CONC_Y0
    w.plinth(0, ATLAS, y0, y0 + Z_BASE * PPM, (ID_CONC,))
    w.splash(0, ATLAS, y0, y0 + 1.2 * PPM, (ID_CONC,), 0.30, 0.35, 0.22, 0.5)
    y1 = SHEET_Y0 + SHEET_H
    w.runs(0, ATLAS, SHEET_Y0, y1 - 0.24 * SHEET_P, (ID_WALL,), 0.14, 60.0)
    x, y, rw, rh, p = R["entry"]
    w.door(x, x + rw, y, y + rh, (ID_DOOR, ID_EDGE), ppm=p)
    w.splash(*bled("sdoor")[:2], y, y + 1.5 * p, (ID_DOOR, ID_EDGE), 0.30, 0.45, 0.2, 0.6)
    for name in ("lattice", "chute", "engine", "boom", "deck"):
        w.add("D", *bled(name), lambda Y, X, nz: 0.06 + 0.16 * nz("blotch"), (ID_STEEL,))
        w.add("R", *bled(name), lambda Y, X, nz: 0.12 * nz("speck"), (ID_STEEL,))
    w.add("D", *bled("roof"), lambda Y, X, nz: 0.06 + 0.16 * nz("blotch") * nz("big"), (ID_ROOF,))
    for f in FLOORS.values():
        DF.weather(w, f, ID_FLOOR, bleed=PAD)
    return w


# ================================================================ painting
def paint(ss=atlas.SS):
    """Paint once: ids, shade, AO and height. Colour comes later, per variant."""
    check_regions()
    c = atlas.Canvas(ATLAS, ss, PPM)
    paint_concrete(c)
    paint_sheet(c)
    paint_sdoor(c)
    paint_entry(c)
    paint_windows(c)
    paint_sign(c)
    paint_crane(c)
    paint_plant(c)
    paint_wood(c)
    for f in FLOORS.values():
        DF.paint(c, f, ID_FLOOR, bleed=PAD)
    atlas.paint_patches(c, PATCHES, PATCH_SPEC)
    c.paint(STRIP_X, ATLAS, PIPE_STRIP[0] - 3, PIPE_STRIP[1] + 3, ID_RAIL, 1.0, 1.0, height=0.0)
    c.shade *= 1.0 + 0.018 * atlas.noise(c, 3, 40.0) + 0.010 * atlas.noise(c, 4, 8.0)
    mineral = np.isin(c.mid, (ID_CONC, ID_ROOF))
    pores = atlas.noise(c, 9, 0.8)
    c.shade[mineral] *= 1.0 + 0.045 * pores[mineral]
    c.height[mineral] += 0.0005 * pores[mineral]
    DF.grain(c, ID_FLOOR, pores)
    weather(c)
    c.pad()
    return c


# ================================================================== export
def lut(variant):
    pal = VARIANTS[variant]
    t = np.zeros((256, 3), np.float32)
    for i, col in FIXED.items():
        t[i] = col
    for i, k in ((ID_WALL, "wall"), (ID_EDGE, "edge"), (ID_SIGN, "sign"), (ID_LETTER, "letter"),
                 (ID_DOOR, "door"), (ID_RAIL, "rail")):
        t[i] = pal[k]
    return t


def export(out_dir, ss=atlas.SS):
    """Every pane of the mask is the lit room behind it, neutral grey; the
    lamp over the service door an even warm white."""
    os.makedirs(out_dir, exist_ok=True)
    c = paint(ss)
    cav = atlas.cavity(c, radius_px=1.5, depth_m=0.012)
    c.weather.dust(cav, (ID_WALL, ID_DOOR, ID_EDGE, ID_STEEL), amount=0.10)
    rough = 0.04 * atlas.noise(c, 13, 20.0)
    rough[np.isin(c.mid, (ID_GLASS, ID_LAMP))] = 0.0
    path = os.path.join(out_dir, ASSET)
    glass = atlas.coverage(c, ID_GLASS)
    emit = glazing.night_rooms(glass > 0, atlas.emission_colours(c, EMIT))
    out = [atlas.save(atlas.orm(c, SURFACE, rough, 0.4 * cav), path + "_orm.png"),
           atlas.save(atlas.normal_map(c, flat_ids=(ID_GLASS,)), path + "_normal.png"),
           atlas.save(emit, path + "_emission.png")]
    for v in VARIANTS:
        rgb = glazing.rooms(glass >= 0.5, atlas.albedo(c, lut(v), grime=0.12 * cav))
        out.append(atlas.save(rgb, "%s_albedo_%s.png" % (path, v)))
    return out


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "export":
        for p in export(os.path.join(HERE, "export")):
            print(p)
    else:
        print(__doc__)
