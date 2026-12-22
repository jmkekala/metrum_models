# SPDX-License-Identifier: GPL-3.0-or-later

"""Texture set of sellukeittamo_torni, and the numbers its mesh shares.

    python3 facade_atlas.py export

writes export/: an albedo per colour, and one ORM, normal map and emission
mask for both of them. build.py imports this module, so the layout, the
washing building's walls and their openings are stated here once.

Build frame: x along the front from its left end, 0..20.5; y from the front
plane back, 0..17.2; z up. V runs up in every region.

The sheet: three bands the width of the atlas that wrap in U (the washing
building's concrete elements, V the height from the ground; the vessels'
smooth cladding, 6 m of it, the height between two galleries; the roof
felt), a shelf of single pictures, and a shelf of whole walls at 13 px/m for
the farthest tier, sampled from the rest. The painters are
scripts/mill_kit.py's, as the whole mill's.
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

ASSET = "sellukeittamo_torni"
DEFAULT_VARIANT = "white_grey"
VARIANTS = MK.PULP

# ======================================================= the washing building
H = 10.6                                        # its walls' top
FOOT, ELEMENT, COPING = 1.0, 1.8, 0.35          # painted foot, element height, the top's flashing
CASE, CASE_D = 0.08, 0.10
SDOOR, SDOOR_D = (3.0, 3.0), 0.40
ENTRY, ENTRY_D = (1.0, 2.1), 0.25
EXIT, EXIT_D = (1.0, 2.1), 0.25
WIN, WIN_D = (1.2, 1.2), 0.12
VENT = (1.6, 1.0)
FLOORS_Z = (0.0, 3.5, 7.0)
LOW, MID, HIGH = 1.2, FLOORS_Z[1] + 0.9, FLOORS_Z[2] + 0.9      # sills

# wall -> (its plan ends, the band's metre at its start, [(picture, s, z)]):
# walked anticlockwise, s from the first end; an opening is centred on s
X0, X1, X2, Y0, Y1, Y2 = 0.8, 7.2, 20.3, 1.0, 11.4, 17.2
WALLS = {
    "front": ((X0, Y0), (X1, Y0), 3.9, [("sdoor", 2.05, 0.0), ("entry", 5.15, 0.0), ("win", 5.15, MID),
                                       ("win", 5.15, HIGH), ("win", 1.3, HIGH)]),
    "inner": ((X1, Y0), (X1, Y1), 1.0, [("win", 1.9, MID), ("win", 1.9, HIGH)]),
    "wing": ((X1, Y1), (X2, Y1), 0.0, [("win", 11.6, HIGH), ("win", 9.6, HIGH), ("vent", 11.4, MID)]),
    "end": ((X2, Y1), (X2, Y2), 1.0, [("exit", 3.6, 0.0), ("win", 3.6, MID), ("win", 1.4, HIGH)]),
    "rear": ((X2, Y2), (X0, Y2), 2.0, [("win", 1.6, HIGH), ("win", 3.6, HIGH), ("vent", 7.0, MID),
                                      ("win", 8.6, LOW), ("win", 13.4, MID), ("win", 13.4, HIGH),
                                      ("win", 17.6, MID), ("win", 15.6, HIGH)]),
    "left": ((X0, Y2), (X0, Y0), 1.0, [("win", 1.0, HIGH), ("win", 12.2, HIGH), ("win", 14.2, HIGH),
                                      ("win", 14.2, MID), ("vent", 12.0, MID)]),
}
SIZES = {"sdoor": SDOOR, "entry": ENTRY, "exit": EXIT, "win": WIN, "vent": VENT}
DOORS = ("sdoor", "entry", "exit")


def length(name):
    (ax, ay), (bx, by) = WALLS[name][:2]
    return abs(bx - ax) + abs(by - ay)


def hole(name, s, z):
    """The rect a picture covers on its wall, its casing included."""
    w, h = SIZES[name]
    e = CASE_D if name == "sdoor" else CASE
    return (s - w / 2 - e, s + w / 2 + e, z - (0.0 if name in DOORS else e), z + h + e)


DOOR_LAMP, CANOPY = (1.65, 2.45, 3.42, 3.56), (4.25, 6.05, 2.48, 2.62)     # on the front: s, s, z, z

# ================================================================ feeder house
HOUSE = (4.6, 3.6, 3.1)                         # length, depth, height
HOUSE_WIN = (1.2, 1.0)                          # a window's left edge and sill on each of its sides
FASCIA = 0.40

# ==================================================================== layout
WALL_P, CLAD_P, FELT_P, FAR_P = 28.0, 40.0, 8.0, 13.0
CLAD_H, SHEET_H, SHEET_P = 6.0, 6.0, 32.0
WALL_Y0 = 6.0
CLAD_Y0 = WALL_Y0 + H * WALL_P + 11.0
FELT_Y0 = CLAD_Y0 + CLAD_H * CLAD_P + 11.0
FELT_ROWS = 52.0
_Y = FELT_Y0 + FELT_ROWS + 11.0
_e = 2 * CASE
_shelf, _TOP = MK.shelves([{"sdoor": size(SDOOR[0] + 2 * CASE_D, SDOOR[1] + CASE_D),
                            "entry": size(ENTRY[0] + _e, ENTRY[1] + CASE),
                            "exit": size(EXIT[0] + _e, EXIT[1] + CASE)}], _Y)
R = dict(_shelf)
_x = R["exit"][0] + np.ceil(R["exit"][2]) + 6.0
R["sheet"] = (_x, _Y, HOUSE[0] * PPM, SHEET_H * SHEET_P, PPM)   # U at 64 px/m, V at SHEET_P
_x += np.ceil(R["sheet"][2]) + 6.0
_r, _y = MK.shelves([{"win": size(WIN[0] + _e, WIN[1] + _e), "vent": size(VENT[0] + _e, VENT[1] + _e),
                      "house": size(HOUSE[0], HOUSE[2], FAR_P), "under": size(3.6, 1.7, FAR_P)},
                     {"fl_sdoor": size(SDOOR[0], SDOOR_D + DF.T), "fl_entry": size(ENTRY[0], ENTRY_D + DF.T)},
                     {"fl_exit": size(EXIT[0], EXIT_D + DF.T)}], _Y, x=_x)
R.update(_r)
PATCHES = MK.patch_row(("steel", "steeld", "rail", "clad", "grate", "conc", "conct", "dark", "reveal", "edge",
                        "soffit"), _y, x=_x + 3)
R["tower"] = (R["under"][0] + 1.0, _Y + 29.0, 42.0, 165.0, 10.0)
R["culvert"] = (R["house"][0], _Y + 49.0, 36.0, 28.8, 12.0)     # the culvert's mouth on the farthest tier
PATCH_SPEC = {**MK.PATCH_SPEC, "grate": (MK.ID_CAB, 0.52, 0.85)}       # the platforms' grating
PATCHES.update(MK.patch_row(("lamp", "beacon", "wall", "cab"), _y - 23, x=_x + 80))
_r, _TOP = MK.shelves([{"far_" + n: size(length(n), H, FAR_P) for n in WALLS}], _TOP + 3)
R.update(_r)
PIPE_STRIP = (_TOP + 6.0, _TOP + 16.0)          # the ladders, full rows
FLOORS = {n: DF.Floor(R["fl_" + n][0], R["fl_" + n][1], w[0], d) for n, w, d in
          (("sdoor", SDOOR, SDOOR_D), ("entry", ENTRY, ENTRY_D), ("exit", EXIT, EXIT_D))}


# ================================================================== painters
def paint_wall(c):
    """Concrete elements 4 m long and 1.8 m high over a painted foot, a
    flashing along the top."""
    p, y0, y1 = WALL_P, WALL_Y0, WALL_Y0 + H * WALL_P
    c.paint(0, ATLAS, y0 - PAD, y1 + PAD, MK.ID_CONC, 1.0, 1.0, height=0.0)
    rows = [FOOT + ELEMENT * k for k in range(6)]
    for j, z in enumerate(rows):
        a, b = y0 + z * p, min(y0 + (z + ELEMENT) * p, y1 + PAD)
        for i in range(4):
            x = i * 256.0
            c.mul(x, x + 256, a, b, 1.20 + 0.13 * (float(atlas.hash_unit(5, i, j)) - 0.5))
            for u0, u1 in ((x, x + 1.0), (x + 255.0, x + 256)):
                c.paint(u0, u1, a, b, shade=0.62, ao=0.75, height=-0.015)
        c.paint(0, ATLAS, a - 0.5, a + 0.5, shade=0.62, ao=0.75, height=-0.015)
    c.paint(0, ATLAS, y0 - PAD, y0 + FOOT * p, MK.ID_FOOT, 1.0, 1.0, height=0.0)
    c.mul(0, ATLAS, y0 + FOOT * p - 0.8, y0 + FOOT * p, 0.75, ao=0.85)
    k = y1 - COPING * p
    c.paint(0, ATLAS, k, y1 + PAD, MK.ID_EDGE, 1.0, 1.0, height=0.04)
    c.mul(0, ATLAS, k - 2.0, k, 0.72, ao=0.75)
    for i in range(8):
        c.mul(i * 128.0, i * 128.0 + 1.0, k, y1 + PAD, 0.78)


def paint_clad(c):
    """The insulation's smooth sheets: courses 1.2 m high, lapped and riveted
    round the vessel, their upright joints staggered."""
    y0, y1 = CLAD_Y0, CLAD_Y0 + CLAD_H * CLAD_P
    c.paint(0, ATLAS, y0 - PAD, y1 + PAD, MK.ID_CLAD, 1.0, 1.0, height=0.0)
    q = 1.2 * CLAD_P
    for j in range(5):
        a, b = y0 + j * q, y0 + (j + 1) * q
        if j == 0:
            a -= PAD
        if j == 4:
            b += PAD
        for i in range(8):
            x = i * 128.0 + (64.0 if j % 2 else 0.0)
            f = 1.0 + 0.09 * (float(atlas.hash_unit(17, i, j)) - 0.5)
            for u0, u1 in ((x, min(x + 128, ATLAS)),) + (((0.0, x + 128 - ATLAS),) if x + 128 > ATLAS else ()):
                c.mul(u0, u1, a, b, f)
            c.paint(x, x + 1.2, a, b, shade=0.66 * f, ao=0.8, height=-0.006)
        if j:
            c.paint(0, ATLAS, a - 0.8, a + 0.6, shade=0.60, ao=0.75, height=-0.008)
            c.paint(0, ATLAS, a + 0.6, a + 3.2, shade=1.05, ao=1.0, height=0.008)


def paint_sheet(c):
    """The lift shaft's and the feeder house's ribbed sheet, a flashing at the
    top of its 6 m and a joint at its foot."""
    x, y, w, h, p = R["sheet"]
    MK.ribs(c, x - PAD, x + w + PAD, y - PAD, y + h + PAD, x_ref=x)
    k = y + h - FASCIA * SHEET_P
    c.mul(x - PAD, x + w + PAD, y - PAD, y + 1.2, 0.72, ao=0.8)
    c.mul(x - PAD, x + w + PAD, k - 2.0, k, 0.72, ao=0.75)
    c.paint(x - PAD, x + w + PAD, k, y + h + PAD, MK.ID_EDGE, 1.0, 1.0, height=0.05)


def paint_vent(c):
    """A cased louvre."""
    a, b, lo, hi = MK.casing(c, R["vent"], CASE)
    c.paint(a, b, lo, hi, MK.ID_DARK, 1.2, 0.6, height=-0.02)
    for i in range(7):
        z = lo + (i + 0.35) * (hi - lo) / 7
        c.paint(a, b, z, z + 5.0, MK.ID_EDGE, 0.80, 0.8, height=0.0)


def paint_far(c):
    """The farthest tier's walls, whole, sampled from the pictures above."""
    def laid(name, a0, b0):
        x, y, _w, _h, p = R[name]
        return lambda s, z: (x + (s - a0) * p, y + (z - b0) * p)
    def cell(name):
        x, y, w, h = PATCHES[name]
        return lambda s, z: (0 * s + x + w / 2, 0 * z + y + h / 2)
    MK.picture(c, R["under"], [((0.0, 3.6, 0.0, 1.7), cell("steeld")), ((1.5, 2.1, 0.6, 0.85), cell("lamp"))])
    MK.picture(c, R["culvert"], [((0.0, 3.0, 0.0, 2.4), cell("conct")), ((0.3, 2.7, 0.3, 2.1), cell("dark"))])
    MK.picture(c, R["tower"], [((0.0, 4.2, 0.0, 16.5),
                                lambda s, z: (100.0 + s * PPM, CLAD_Y0 + (z % CLAD_H) * CLAD_P))])
    for n, (_p0, _p1, off, items) in WALLS.items():
        rows = [((0.0, length(n), 0.0, H),
                 lambda s, z, off=off: ((s + off) * PPM, WALL_Y0 + z * WALL_P))]
        rows += [(hole(*i), laid(i[0], hole(*i)[0], hole(*i)[2])) for i in items]
        if n == "front":
            rows += [(DOOR_LAMP, cell("lamp")), (CANOPY, cell("edge"))]
        MK.picture(c, R["far_" + n], rows)
    x, y = R["sheet"][:2]
    a, b = HOUSE_WIN[0] - CASE, HOUSE_WIN[1] - CASE
    top = SHEET_H - HOUSE[2]
    MK.picture(c, R["house"], [((0.0, HOUSE[0], 0.0, HOUSE[2]),
                                lambda s, z: (x + s * PPM, y + (z + top) * SHEET_P)),
                               ((a, a + WIN[0] + _e, b, b + WIN[1] + _e), laid("win", a, b))])


# ==================================================================== checks
def check_regions():
    rects = {k: v[:4] for k, v in R.items()}
    rects.update({"patch_" + k: r for k, r in PATCHES.items()})
    bad = atlas.region_problems(rects, ATLAS, bands_top=FELT_Y0 + FELT_ROWS)
    if PIPE_STRIP[1] + 6 > ATLAS:
        bad.append("the ladders' strip runs off the sheet")
    if bad:
        raise ValueError("atlas layout: " + "; ".join(bad))


# =================================================================== weather
def weather(c):
    """An old wet process: a splashed foot, runs under the coping and under
    every gallery, brown grime on the service door."""
    M, w = MK, weathering.Weather(c, clean=(MK.ID_GLASS, MK.ID_LAMP, MK.ID_BEACON),
                                  steel=(MK.ID_STEEL, MK.ID_RAIL, MK.ID_HANDLE, MK.ID_CLAD))
    w.grime(0.05)
    w.fade((M.ID_WALL, M.ID_EDGE, M.ID_DOOR, M.ID_CLAD, M.ID_FOOT), 0.08, 0.02)
    w.wash((M.ID_WALL, M.ID_CLAD), 0.014)
    y1 = WALL_Y0 + H * WALL_P
    w.splash(0, ATLAS, WALL_Y0, WALL_Y0 + 2.0 * WALL_P, (M.ID_FOOT, M.ID_CONC), 0.26, 0.4, 0.15, 0.6, ppm=WALL_P)
    w.runs(0, ATLAS, WALL_Y0, y1 - COPING * WALL_P, (M.ID_CONC,), 0.15, 70.0)
    w.runs(0, ATLAS, CLAD_Y0, CLAD_Y0 + CLAD_H * CLAD_P + PAD, (M.ID_CLAD,), 0.26, 60.0)
    for j in (1, 2, 3, 4):
        w.runs(0, ATLAS, CLAD_Y0, CLAD_Y0 + j * 1.2 * CLAD_P, (M.ID_CLAD,), 0.05, 16.0)
    x, y, rw, rh, _p = R["sheet"]
    w.runs(x - PAD, x + rw + PAD, y - PAD, y + rh - FASCIA * SHEET_P, (M.ID_WALL,), 0.12, 60.0)
    x, y, rw, rh, p = R["sdoor"]
    w.splash(x - PAD, x + rw + PAD, y, y + 1.5 * p, (M.ID_DOOR, M.ID_EDGE), 0.30, 0.45, 0.2, 0.6)
    for n in ("entry", "exit"):
        x, y, rw, rh, p = R[n]
        w.door(x, x + rw, y, y + rh, (M.ID_DOOR, M.ID_EDGE), ppm=p)
    for f in FLOORS.values():
        DF.weather(w, f, M.ID_FLOOR, bleed=PAD)


# ================================================================== painting
def paint(ss=atlas.SS):
    """Paint once: ids, shade, AO and height. Colour comes later, per variant."""
    check_regions()
    c = atlas.Canvas(ATLAS, ss, PPM)
    paint_wall(c)
    paint_clad(c)
    MK.felt(c, FELT_Y0, FELT_ROWS)
    MK.section_door(c, R["sdoor"], *SDOOR, panels=5, lights=(0.2, 0.5, 0.8), row=3)
    MK.steel_door(c, R["entry"], CASE)
    MK.steel_door(c, R["exit"], CASE, light=False)
    MK.window(c, R["win"], CASE, 2)
    paint_vent(c)
    paint_sheet(c)
    for f in FLOORS.values():
        DF.paint(c, f, MK.ID_FLOOR, bleed=PAD)
    atlas.paint_patches(c, PATCHES, {n: PATCH_SPEC[n] for n in PATCHES})
    c.paint(0, ATLAS, PIPE_STRIP[0] - 6, PIPE_STRIP[1] + 6, MK.ID_RAIL, 1.0, 1.0, height=0.0)
    MK.grain(c)
    weather(c)
    paint_far(c)
    c.pad()
    return c


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "export":
        for q in MK.export(ASSET, os.path.join(HERE, "export"), paint(), VARIANTS,
                           dusty=(MK.ID_WALL, MK.ID_DOOR, MK.ID_EDGE, MK.ID_STEEL, MK.ID_CLAD, MK.ID_FOOT)):
            print(q)
    else:
        print(__doc__)
