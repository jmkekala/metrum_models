# SPDX-License-Identifier: GPL-3.0-or-later

"""Texture set of saha_peltihalli, and the numbers its mesh shares.

    python3 facade_atlas.py export

writes export/: an albedo per colour, and one ORM, normal map and emission
mask for all of them. build.py imports this module, so the layout and the
sizes of the openings are stated here once.

Build frame: x along the front from its left end, 0..38; y from the front
plane back, 0..17.2; z up. V runs up in every region.

The sheet: three bands the width of the atlas that wrap in U, 16 m or four
4 m modules round (the concrete foot; the ribbed sheet with its pale band, V
the height; the roof felt, V up the slope), and over them shelves of single
pictures. The painters are scripts/mill_kit.py's, as the whole mill's.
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

ASSET = "saha_peltihalli"
DEFAULT_VARIANT = "red_sheet"
VARIANTS = MK.SAWMILL

# ================================================================== the hall
MODULE = 4.0                                    # the sheet's panels
Z_BASE, Z_TOP = 1.0, 9.45                       # the sheet's foot, and past the gables' peak
BAND = (5.60, 6.30)                             # the pale band
CASE, CASE_D = 0.08, 0.10                       # casings: windows and doors, the goods door
GDOOR, GDOOR_D = (4.0, 4.2), 0.40
ENTRY, ENTRY_D = (1.0, 2.1), 0.25
EXIT, EXIT_D = (1.0, 2.1), 0.25
WIN, STRIP, WIN_D = (2.4, 1.2), (7.3, 1.2), 0.12
SIGN = (7.4, 1.95)
SLOPE = 8.07                                    # the roof, eave to ridge

# ==================================================================== layout
SHEET_P, ROOF_P = 40.0, 20.0
CONC_Y0 = 6.0
SHEET_Y0 = 82.0
SHEET_H = (Z_TOP - Z_BASE) * SHEET_P
ROOF_Y0 = SHEET_Y0 + SHEET_H + 12.0
ROOF_H = SLOPE * ROOF_P
RIDGE_PAD = 22.0                                # felt past the ridge, so no coarse mip draws a line there
_Y = ROOF_Y0 + ROOF_H + RIDGE_PAD + 10.0
_g = size(GDOOR[0] + 2 * CASE_D, GDOOR[1] + CASE_D)
R, _TOP = MK.shelves([{"gdoor": _g}], _Y)
_e2, _x = 2 * CASE, 6 + float(np.ceil(_g[0])) + 6
_r, _y = MK.shelves([
    {"strip": size(STRIP[0] + _e2, STRIP[1] + _e2), "win": size(WIN[0] + _e2, WIN[1] + _e2)},
    {"sign": size(*SIGN), "entry": size(ENTRY[0] + _e2, ENTRY[1] + CASE),
     "exit": size(EXIT[0] + _e2, EXIT[1] + CASE)}], _Y, x=_x)
R.update(_r)
_r, _TOP = MK.shelves([{"fl_gdoor": size(GDOOR[0], GDOOR_D + DF.T), "fl_entry": size(ENTRY[0], ENTRY_D + DF.T),
                        "fl_exit": size(EXIT[0], EXIT_D + DF.T), "fan": size(1.0, 0.6)}], max(_TOP, _y))
R.update(_r)
PATCHES = MK.patch_row(("edge", "wall", "dark", "steel", "steeld", "conc", "rail", "lamp", "reveal",
                        "soffit", "cab", "roof"), _TOP)
PIPE_STRIP = (_TOP + 30.0, _TOP + 40.0)         # gutters, pipes and the ladder, full rows
FLOORS = {n: DF.Floor(R["fl_" + n][0], R["fl_" + n][1], w[0], d) for n, w, d in
          (("gdoor", GDOOR, GDOOR_D), ("entry", ENTRY, ENTRY_D), ("exit", EXIT, EXIT_D))}


# ================================================================== painters
def paint_sheet(c):
    """The walls: ribbed sheet in 4 m panels, a drip at its foot and the pale
    band between its two fields."""
    def row(z):
        return SHEET_Y0 + (z - Z_BASE) * SHEET_P
    y0, y1 = SHEET_Y0, SHEET_Y0 + SHEET_H
    MK.ribs(c, 0, ATLAS, y0 - PAD, y1 + PAD)
    for i in range(4):                          # the panels' tones, and their joints
        x = i * MODULE * PPM
        c.mul(x, x + MODULE * PPM, y0 - PAD, y1 + PAD, 1.0 + 0.06 * (float(atlas.hash_unit(31, i)) - 0.5))
        for a, b in ((x, x + 3.5), (x + MODULE * PPM - 3.5, x + MODULE * PPM)):
            c.paint(a, b, y0 - PAD, y1 + PAD, MK.ID_WALL, 0.80, 0.9, height=0.045)
        for a, b in ((x + 3.5, x + 5.0), (x + MODULE * PPM - 5.0, x + MODULE * PPM - 3.5)):
            c.mul(a, b, y0 - PAD, y1 + PAD, 0.70, ao=0.75)
    c.paint(0, ATLAS, y0 - PAD, y0 + 0.12 * SHEET_P, MK.ID_EDGE, 0.92, 0.9, height=0.05)
    c.mul(0, ATLAS, y0 + 0.12 * SHEET_P, y0 + 0.18 * SHEET_P, 0.86, ao=0.9)
    c.paint(0, ATLAS, row(BAND[0]), row(BAND[1]), MK.ID_EDGE, 1.0, 1.0, height=0.045)
    c.mul(0, ATLAS, row(BAND[0]) - 2.5, row(BAND[0]), 0.72, ao=0.75)
    for i in range(16):
        c.mul(i * 64.0, i * 64.0 + 0.9, row(BAND[0]), row(BAND[1]), 0.80)


def paint_fan(c):
    """A roof fan's louvred side."""
    x, y, w, h, p = R["fan"]
    c.paint(*bled(R["fan"]), MK.ID_CAB, 0.92, 0.9, height=0.0)
    for i in range(4):
        z = y + 5 + i * 8.0
        c.paint(x - PAD, x + w + PAD, z, z + 3.5, MK.ID_DARK, 1.6, 0.6, height=-0.02)


# ==================================================================== checks
def check_regions():
    rects = {k: v[:4] for k, v in R.items()}
    rects.update({"patch_" + k: r for k, r in PATCHES.items()})
    bad = atlas.region_problems(rects, ATLAS, bands_top=ROOF_Y0 + ROOF_H)
    if CONC_Y0 + Z_BASE * PPM + 6 > SHEET_Y0:
        bad.append("the bands crowd one another")
    if bad:
        raise ValueError("atlas layout: " + "; ".join(bad))


# =================================================================== weather
def weather(c):
    """A works in daily use: a wet concrete foot, runs under the eave and the
    band, sawdust-brown grime on the goods door, a dirty roof."""
    M = MK
    w = weathering.Weather(c, clean=(M.ID_GLASS, M.ID_LAMP), steel=(M.ID_STEEL, M.ID_RAIL, M.ID_HANDLE))
    w.grime(0.05)
    w.fade((M.ID_WALL, M.ID_EDGE, M.ID_DOOR, M.ID_SIGN), 0.10, 0.02)
    w.wash((M.ID_WALL,), 0.014)
    w.plinth(0, ATLAS, CONC_Y0, CONC_Y0 + Z_BASE * PPM, (M.ID_CONC,))
    w.splash(0, ATLAS, SHEET_Y0, SHEET_Y0 + 1.6 * SHEET_P, (M.ID_WALL, M.ID_EDGE), 0.20, 0.4, 0.12, 0.6,
             ppm=SHEET_P)
    lo, hi = (SHEET_Y0 + (z - Z_BASE) * SHEET_P for z in BAND)
    w.runs(0, ATLAS, SHEET_Y0, lo, (M.ID_WALL,), 0.14, 50.0)
    w.runs(0, ATLAS, hi, SHEET_Y0 + SHEET_H, (M.ID_WALL,), 0.10, 70.0)
    w.roof(0, ATLAS, ROOF_Y0, ROOF_H, SLOPE, (M.ID_ROOF,))
    x, y, rw, rh, p = R["gdoor"]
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
    MK.concrete(c, CONC_Y0, Z_BASE * PPM, holes=(0.5,), joints=())
    paint_sheet(c)
    MK.felt(c, ROOF_Y0, ROOF_H + RIDGE_PAD)
    MK.section_door(c, R["gdoor"], *GDOOR, panels=7, lights=(0.15, 0.38, 0.62, 0.85), row=3)
    MK.steel_door(c, R["entry"], CASE)
    MK.steel_door(c, R["exit"], CASE, light=False)
    MK.window(c, R["win"], CASE, 3)
    MK.window(c, R["strip"], CASE, 8)
    MK.sign(c, R["sign"], "SAHA", 1.45, 0.24, 0.14, rim=0)
    paint_fan(c)
    for f in FLOORS.values():
        DF.paint(c, f, MK.ID_FLOOR, bleed=PAD)
    atlas.paint_patches(c, PATCHES, {n: MK.PATCH_SPEC[n] for n in PATCHES})
    c.paint(0, ATLAS, PIPE_STRIP[0] - 6, PIPE_STRIP[1] + 6, MK.ID_RAIL, 1.0, 1.0, height=0.0)
    MK.grain(c)
    weather(c)
    c.pad()
    return c


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "export":
        for q in MK.export(ASSET, os.path.join(HERE, "export"), paint(), VARIANTS):
            print(q)
    else:
        print(__doc__)
