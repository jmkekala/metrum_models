# SPDX-License-Identifier: GPL-3.0-or-later

"""Texture set of vesilaitos_lasinauha, and the numbers its mesh shares.

    python3 facade_atlas.py export

writes export/: an albedo per colour, and one ORM, normal map and emission
mask for all of them. build.py imports this module, so the layout, the walls
and their openings are stated here once.

Build frame: x along the street front from its left end, 0..42 with the silo;
y from the front plane back, 0..20; z up.

The sheet. Full-width bands that wrap along U every 16 m: the lower wall (a
concrete foot and boards, V the height from the ground), the upper wall's
boards, the glass band, the roof felt and the solar panels. Then single
pictures, the silo's shell lying on its side, and flat patches. The painters
are scripts/mill_kit.py's where the set shares them.
"""

import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "scripts"))
import atlas  # noqa: E402
import door_floor as DF  # noqa: E402
import mill_kit as MK  # noqa: E402
import weathering  # noqa: E402
from mill_kit import ATLAS, LIT_FACTOR, PAD, PPM, bled, size  # noqa: E402,F401

ASSET = "vesilaitos_lasinauha"
DEFAULT_VARIANT = "greyed_pine"
VARIANTS = dict(MK.WATER)
ID_SILO, ID_CELL = 1, 2                         # the silo's paint, the solar panels' glass
SURFACE = {ID_SILO: (0.42, 0.0), ID_CELL: (0.20, 0.0)}
FIXED = {ID_SILO: (214, 215, 211), ID_CELL: (30, 35, 46)}
EMIT = {MK.ID_LETTER: (176, 208, 232)}          # the sign's letters, a cool white

# ================================================================== the house
LX, YF, YR = 38.0, 0.9, 19.2                    # its length, its front and rear walls
H, COPING = 9.0, 0.3
FOOT, Z_BAND, Z_HEAD = 0.6, 3.2, 5.0            # the concrete foot; the glass band, whose lines run all round
HIGH = H - COPING - Z_HEAD                      # the boards over it
BAND_D, BAND_SIDE = 0.16, 5.16                  # the band's depth, its run round each front corner
LOW_Z, LOW_FRONT, LOW_SIDE = (1.0, 2.2), 6.0, 4.16   # the office's lower ribbon, round the left corner
CASE = 0.08
ENTRY, ENTRY_D, ENTRY_CASE = (3.6, 2.6), 1.2, 0.10   # the glazed screen, back in its porch
LEAF = (1.0, 2.0, 2.1)                          # its leaf: from, to, head
VDOOR, VDOOR_D, VDOOR_CASE = (3.5, 4.0), 0.30, 0.20
EXIT, EXIT_D = (1.0, 2.1), 0.20
WIN, WIN_D = (1.2, 1.2), 0.12
VENT, VENT_D = (2.4, 1.5), 0.12
SIZES = {"entry": ENTRY, "vdoor": VDOOR, "exit": EXIT, "win": WIN, "vent": VENT}
DEPTH = {"entry": ENTRY_D, "vdoor": VDOOR_D, "exit": EXIT_D, "win": WIN_D, "vent": VENT_D}
CASES = {"entry": ENTRY_CASE, "vdoor": VDOOR_CASE}
DOORS = ("entry", "vdoor", "exit")
ENTRY_X, VDOOR_X = 9.4, 34.0
SILL, VENT_Z = 1.0, 6.1

# wall -> (its plan ends, the boards' metre at its start, [(picture, s, z)]):
# walked anticlockwise, s from the first end; an opening is centred on s
WALLS = {
    "front": ((0.0, YF), (LX, YF), 0.0, [("entry", ENTRY_X, 0.0), ("vdoor", VDOOR_X, 0.0),
                                           ("vent", 25.0, 1.15), ("vent", 28.0, 1.15)]),
    "right": ((LX, YF), (LX, YR), 6.0, [("exit", 15.6, 0.0), ("vent", 15.6, VENT_Z)]),
    "rear": ((LX, YR), (0.0, YR), 8.3, [("exit", 6.0, 0.0), ("win", 9.0, SILL), ("win", 11.4, SILL),
                                         ("vent", 6.0, VENT_Z), ("vent", 10.2, VENT_Z),
                                         ("win", 26.0, SILL), ("win", 28.4, SILL), ("win", 30.8, SILL),
                                         ("vent", 28.4, VENT_Z)]),
    "left": ((0.0, YR), (0.0, YF), 14.3, [("win", 3.0, SILL), ("win", 5.4, SILL)]),
}
SIGN, SIGN_X, SIGN_Z, TEXT = (7.4, 1.2), 16.5, 1.4, "VESILAITOS"

# ==================================================================== layout
LOW_P, HIGH_P, FELT_U, FELT_P = 54.0, 50.0, 20.0, 9.0
SOLAR, SOLAR_W, SOLAR_P = 1.6, 1.1, 40.0        # a panel's length and width
LOW_Y0 = 6.0                                    # 0 .. Z_BAND
HIGH_Y0 = LOW_Y0 + np.ceil(Z_BAND * LOW_P) + 9.0
BAND_Y0 = HIGH_Y0 + np.ceil(HIGH * HIGH_P) + 9.0
BAND_H = (Z_HEAD - Z_BAND) * PPM
FELT_Y0, FELT_H = BAND_Y0 + np.ceil(BAND_H) + 10.0, 9.3
SOLAR_Y0 = FELT_Y0 + np.ceil(FELT_H * FELT_P) + 9.0
BANDS_TOP = SOLAR_Y0 + SOLAR_W * SOLAR_P + 1.0
_Y = np.ceil(BANDS_TOP + 9.0)
_e = 2 * CASE
R = {"vdoor": (6.0, _Y, *size(VDOOR[0] + 2 * VDOOR_CASE, VDOOR[1] + VDOOR_CASE)),
     "entry": (262.0, _Y, *size(ENTRY[0] + 2 * ENTRY_CASE, ENTRY[1] + ENTRY_CASE)),
     "win": (262.0, _Y + 180.0, *size(WIN[0] + _e, WIN[1] + _e)),
     "plant": (356.0, _Y + 180.0, *size(2.0, 2.4, 36.0)),
     "sign": (512.0, _Y, *size(*SIGN)),
     "ribbon": (512.0, _Y + 84.0, *size(6.0, LOW_Z[1] - LOW_Z[0])),
     "exit": (930.0, _Y + 84.0, *size(EXIT[0] + _e, EXIT[1] + CASE)),
     "fl_entry": (512.0, _Y + 168.0, *size(ENTRY[0], ENTRY_D + DF.T)),
     "vent": (749.0, _Y + 168.0, *size(VENT[0] + _e, VENT[1] + _e)),
     "fl_exit": (436.0, _Y + 180.0, *size(EXIT[0], EXIT_D + DF.T))}
SILO_H, SILO_P, SILO_V = 8.7, 34.0, 56.0        # the silo's shell lies on its side, half its girth across
_y1 = _Y + 276.0
R["silo"] = (6.0, _y1, SILO_H * SILO_P, SILO_V, SILO_P)
R["fl_vdoor"] = (310.0, _y1, *size(VDOOR[0], VDOOR_D + DF.T))
PATCHES = MK.patch_row(("door", "dark", "steel", "steeld", "rail", "conc", "conct", "lamp"),
                       _y1 + 32.0, x=312)
PATCHES.update(MK.patch_row(("cab", "roof", "clad", "cladd", "board", "silo", "cell"), _y1 + 32.0, x=312 + 22 * 8))
# the coping's and the reveals' patches are large: they keep their tone on coarse mips
PATCHES.update({n: (740.0 + 72 * i, _y1 + 6.0, 62.0, 42.0) for i, n in enumerate(("edge", "reveal", "soffit"))})
PATCH_SPEC = {**MK.PATCH_SPEC, "silo": (ID_SILO, 1.0, 1.0), "cell": (ID_CELL, 0.9, 0.8)}
PIPE_STRIP = (_y1 + 66.0, _y1 + 74.0)           # the ladder, full rows
FLOORS = {n: DF.Floor(R["fl_" + n][0], R["fl_" + n][1], SIZES[n][0], DEPTH[n],
                      **({"tread": sum(LEAF[:2]) / 2} if n == "entry" else {})) for n in DOORS}


def length(name):
    (ax, ay), (bx, by) = WALLS[name][:2]
    return abs(bx - ax) + abs(by - ay)


# ============================================================= band mappings
def low_uv(off):
    """The wall from the ground to the band's sill line."""
    return lambda s, z: ((s + off) * PPM, LOW_Y0 + z * LOW_P)


def high_uv(off, z0):
    """The boards over a line at *z0*: the band's head, or its sill where the
    band has ended."""
    return lambda s, z: ((s + off) * PPM, HIGH_Y0 + (z - z0) * HIGH_P)


# ================================================================== painters
def paint_low(c):
    """A cast foot, the boards standing proud of it over a dark drip, and a
    flashing at the band's sill line."""
    p, y0, y1 = LOW_P, LOW_Y0, LOW_Y0 + Z_BAND * LOW_P
    k = y0 + FOOT * p
    MK.boards(c, 0, ATLAS, k, y1 + PAD, seed=31)
    c.lift(0, ATLAS, k, y1 + PAD, 0.05)
    c.paint(0, ATLAS, y0 - PAD, k, MK.ID_CONC, 1.0, 1.0, height=0.0)
    for i in range(4):
        x = i * 256.0
        c.mul(x, x + 256, y0 - PAD, k, 1.0 + 0.09 * (float(atlas.hash_unit(5, i)) - 0.5))
        c.mul(x, x + 1.2, y0 - PAD, k, 0.68, ao=0.75)
    c.mul(0, ATLAS, k - 3.0, k, 0.62, ao=0.65)
    c.mul(0, ATLAS, k, k + 1.0, 0.80, ao=0.9)
    c.paint(0, ATLAS, y1 - 2.4, y1 + PAD, MK.ID_EDGE, 1.0, 1.0, height=0.06)
    c.mul(0, ATLAS, y1 - 4.0, y1 - 2.4, 0.72, ao=0.8)


def paint_high(c):
    """The boards over a flashing, their tops in the coping's shade."""
    y0, y1 = HIGH_Y0, HIGH_Y0 + HIGH * HIGH_P
    MK.boards(c, 0, ATLAS, y0 - PAD, y1 + PAD, seed=47)
    c.paint(0, ATLAS, y0 - PAD, y0 + 2.4, MK.ID_EDGE, 1.0, 1.0, height=0.01)
    c.mul(0, ATLAS, y0 + 2.4, y0 + 3.4, 0.78, ao=0.85)
    c.mul(0, ATLAS, y1 - 2.0, y1 + PAD, 0.74, ao=0.8)


def frames(c, x0, x1, y0, y1, bay, sub, bar=4.0, post=7.0, thin=3.0):
    """Glazing in dark frames: a post at every *bay* px, a thin mullion at
    every *sub* between them. Posts are wide enough for glazing.py to light
    each bay as a room of its own."""
    c.paint(x0, x1, y0, y1, MK.ID_DOOR, 1.0, 1.0, height=0.02)
    n = int(round((x1 - x0) / sub))
    k = int(round(bay / sub))
    for i in range(n):
        a = x0 + i * sub + (post if i % k == 0 else thin) / 2
        b = x0 + (i + 1) * sub - (post if (i + 1) % k == 0 else thin) / 2
        c.mul(a - 1.0, b + 1.0, y0 + bar - 1.0, y1 - bar + 1.0, 0.66, ao=0.75)
        c.paint(a, b, y0 + bar, y1 - bar, MK.ID_GLASS, 1.0, 0.95, height=0.0)


def paint_band(c):
    y0, y1 = BAND_Y0, BAND_Y0 + BAND_H
    c.paint(0, ATLAS, y0 - PAD, y1 + PAD, MK.ID_DOOR, 1.0, 1.0, height=0.02)
    frames(c, 0, ATLAS, y0, y1, 4 * PPM, PPM)


def paint_ribbon(c):
    x, y, w, h, _p = R["ribbon"]
    c.paint(*bled(R["ribbon"]), MK.ID_DOOR, 1.0, 1.0, height=0.02)
    frames(c, x, x + w, y, y + h, 2 * PPM, PPM)


def paint_window(c):
    """Two lights in the band's frames, in a flashed casing."""
    a, b, lo, hi = MK.casing(c, R["win"], CASE)
    frames(c, a, b, lo, hi, b - a, (b - a) / 2)


def paint_entry(c):
    """The porch's glazed screen: a leaf between fixed lights, a transom line
    over it at the leaf's head, lights to the porch's ceiling above."""
    G, F = MK.ID_GLASS, MK.ID_DOOR
    a, b, lo, hi = MK.casing(c, R["entry"], ENTRY_CASE, foot=True)
    p = R["entry"][4]
    c.paint(a, b, lo - PAD, hi, F, 1.0, 1.0, height=0.02)
    l0, l1, head = a + LEAF[0] * p, a + LEAF[1] * p, lo + LEAF[2] * p
    stops = [(a, l0), (l1, l1 + 0.8 * p), (l1 + 0.8 * p, b)]
    for x0, x1 in stops:
        c.paint(x0 + 3, x1 - 3, lo + 7, head - 2.5, G, 1.0, 0.92, height=0.0)
    for x0, x1 in stops + [(l0, l1)]:
        c.paint(x0 + 3, x1 - 3, head + 3.5, hi - 5, G, 1.0, 0.90, height=0.0)
    for q in ((l0 - 0.8, l0 + 0.8), (l1 - 0.8, l1 + 0.8)):  # the leaf's joints, its frame and its pull
        c.paint(*q, lo, head, F, 0.45, 0.6, height=0.0)
    c.paint(l0, l1, head - 0.8, head + 0.8, F, 0.45, 0.6, height=0.0)
    c.paint(l0 + 8, l1 - 8, lo + 15, head - 8, G, 1.0, 0.92, height=0.0)
    c.paint(l0 + 3, l1 - 3, lo + 2, lo + 12, MK.ID_HANDLE, 0.8, 1.0, height=0.022)
    c.paint(l1 - 6.5, l1 - 3.5, lo + 0.7 * p, lo + 1.5 * p, MK.ID_HANDLE, 1.1, 1.0, height=0.05)


def paint_vent(c):
    """A cased louvre in two bays."""
    a, b, lo, hi = MK.casing(c, R["vent"], CASE)
    c.paint(a, b, lo, hi, MK.ID_DARK, 1.2, 0.6, height=-0.02)
    for i in range(10):
        z = lo + (i + 0.35) * (hi - lo) / 10
        c.paint(a, b, z, z + 5.4, MK.ID_EDGE, 0.80, 0.8, height=0.0)
    c.paint((a + b) / 2 - 2, (a + b) / 2 + 2, lo, hi, MK.ID_EDGE, 1.0, 1.0, height=0.01)


def paint_plant(c):
    """Two metres of the plant room: louvres between posts, over a skirt."""
    x, y, w, h, p = R["plant"]
    c.paint(*bled(R["plant"]), MK.ID_CLAD, 1.0, 1.0, height=0.0)
    a, b, lo, hi = x + 2.0, x + w - 2.0, y + 0.60 * p, y + h - 0.16 * p
    c.paint(a, b, lo, hi, MK.ID_DARK, 1.2, 0.6, height=-0.03)
    for i in range(9):
        z = lo + (i + 0.3) * (hi - lo) / 9
        c.paint(a, b, z, z + 4.2, MK.ID_CLAD, 0.80, 0.8, height=0.0)
    for q in (x - PAD, x + w - 0.6):
        c.mul(q, q + PAD + 0.6, y - PAD, lo, 0.72, ao=0.8)


def paint_solar(c):
    """A row of dark solar panels, their cells and busbars faint."""
    y0, h = SOLAR_Y0, SOLAR_W * SOLAR_P
    c.paint(0, ATLAS, y0 - PAD, y0 + h + PAD, MK.ID_RAIL, 0.62, 1.0, height=0.0)
    m = SOLAR * PPM
    for i in range(10):
        a, b = i * m + 1.3, (i + 1) * m - 1.3
        t = 1.0 + 0.16 * (float(atlas.hash_unit(61, i)) - 0.5)
        c.paint(a, b, y0 + 1.3, y0 + h - 1.3, ID_CELL, t, 1.0, height=0.0)
        for k in range(1, 10):
            c.mul(a + k * (b - a) / 10 - 0.25, a + k * (b - a) / 10 + 0.25, y0 + 1.3, y0 + h - 1.3, 1.5)
        for k in range(1, 6):
            q = y0 + 1.3 + k * (h - 2.6) / 6
            c.mul(a, b, q - 0.25, q + 0.25, 1.5)


def there_and_back(t):
    """Round the silo, 0..1, to a row of its half: no seam anywhere."""
    return 1.0 - abs(2.0 * t - 1.0)


def paint_silo(c):
    """The silo's painted shell on its side, up is +x: a ring joint every
    2.2 m and a stiffener where the skirt ends."""
    x, y, w, h, p = R["silo"]
    c.paint(*bled(R["silo"]), ID_SILO, 1.0, 1.0, height=0.0)
    for i in range(1, 4):
        q = x + i * 2.2 * p
        c.mul(q, x + w + PAD, y - PAD, y + h + PAD, 1.0 + 0.04 * (float(atlas.hash_unit(23, i)) - 0.5))
        c.paint(q - 0.7, q + 0.7, y - PAD, y + h + PAD, shade=0.80, ao=0.85, height=-0.004)
    q = x + 1.5 * p
    c.paint(q, q + 3.0, y - PAD, y + h + PAD, shade=0.92, ao=1.0, height=0.03)
    c.mul(q - 1.5, q, y - PAD, y + h + PAD, 0.76, ao=0.8)


# ==================================================================== checks
def check_regions():
    rects = {k: v[:4] for k, v in R.items()}
    rects.update({"patch_" + k: r for k, r in PATCHES.items()})
    bad = atlas.region_problems(rects, ATLAS, bands_top=BANDS_TOP)
    if PIPE_STRIP[1] + 4 > ATLAS or PIPE_STRIP[0] - 3 < max(y + h for _x, y, _w, h in rects.values()) + PAD:
        bad.append("the ladder's strip does not fit: %.0f to %.0f" % PIPE_STRIP)
    if bad:
        raise ValueError("atlas layout: " + "; ".join(bad))


# =================================================================== weather
def weather(c):
    """A splashed foot, runs under the flashings and the coping, the boards
    unevenly greyed; the glass, the sign's letters and the lamps clean."""
    M, w = MK, weathering.Weather(c, clean=(MK.ID_GLASS, MK.ID_LAMP, MK.ID_LETTER),
                                  steel=(MK.ID_STEEL, MK.ID_RAIL, MK.ID_HANDLE, MK.ID_CLAD, ID_SILO, ID_CELL))
    w.grime(0.05)
    w.fade((M.ID_WALL, M.ID_EDGE, M.ID_DOOR, M.ID_CLAD, M.ID_SIGN), 0.08, 0.02)
    w.fade((M.ID_BOARD,), 0.16, 0.30)               # silvered by the weather, unevenly
    w.plinth(0, ATLAS, LOW_Y0, LOW_Y0 + FOOT * LOW_P, (M.ID_CONC,), ppm=LOW_P)
    w.splash(0, ATLAS, LOW_Y0 + FOOT * LOW_P, LOW_Y0 + 1.6 * LOW_P, (M.ID_BOARD,), 0.12, 0.3, 0.10, 0.4, ppm=LOW_P)
    w.wash((M.ID_BOARD,), 0.020)
    w.runs(0, ATLAS, LOW_Y0, LOW_Y0 + Z_BAND * LOW_P, (M.ID_BOARD,), 0.10, 40.0)
    w.runs(0, ATLAS, HIGH_Y0, HIGH_Y0 + HIGH * HIGH_P + PAD, (M.ID_BOARD,), 0.13, 60.0)
    for n in ("vdoor", "exit", "entry"):
        x, y, rw, rh, p = R[n]
        if n == "vdoor":
            w.splash(x - PAD, x + rw + PAD, y, y + 1.4 * p, (M.ID_DOOR, M.ID_EDGE), 0.26, 0.4, 0.2, 0.6)
        else:
            w.door(x, x + rw, y, y + rh, (M.ID_DOOR, M.ID_EDGE), ppm=p)
    x, y, rw, rh, p = R["silo"]
    w.add("D", x - PAD, x + rw + PAD, y - PAD, y + rh + PAD, lambda Y, X, nz: 0.05 * nz("big")
          + 0.16 * np.exp(-(X - x + PAD) / (0.5 * p)) + 0.10 * nz("blotch") * np.exp(-(x + rw - X) / (1.2 * p)),
          (ID_SILO,))
    for f in FLOORS.values():
        DF.weather(w, f, M.ID_FLOOR, bleed=PAD)


# ================================================================== painting
def paint(ss=atlas.SS):
    """Paint once: ids, shade, AO and height. Colour comes later, per variant."""
    check_regions()
    c = atlas.Canvas(ATLAS, ss, PPM)
    paint_low(c)
    paint_high(c)
    paint_band(c)
    MK.felt(c, FELT_Y0, FELT_H * FELT_P)
    paint_solar(c)
    MK.sign(c, R["sign"], TEXT, 0.72, 0.105, track=0.20)
    MK.section_door(c, R["vdoor"], *VDOOR, panels=8, lights=(0.2, 0.5, 0.8), row=3)
    MK.steel_door(c, R["exit"], CASE, light=False)
    paint_ribbon(c)
    paint_window(c)
    paint_entry(c)
    paint_vent(c)
    paint_plant(c)
    paint_silo(c)
    for f in FLOORS.values():
        DF.paint(c, f, MK.ID_FLOOR, bleed=PAD)
    atlas.paint_patches(c, PATCHES, {n: PATCH_SPEC[n] for n in PATCHES})
    c.paint(0, ATLAS, PIPE_STRIP[0] - 3, PIPE_STRIP[1] + 4, MK.ID_RAIL, 1.0, 1.0, height=0.0)
    MK.grain(c)
    weather(c)
    c.pad()
    return c


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "export":
        for q in MK.export(ASSET, os.path.join(HERE, "export"), paint(), VARIANTS, SURFACE, FIXED,
                           dusty=(MK.ID_BOARD, MK.ID_WALL, MK.ID_DOOR, MK.ID_EDGE, MK.ID_STEEL, MK.ID_CLAD), emit=EMIT):
            print(q)
    else:
        print(__doc__)
