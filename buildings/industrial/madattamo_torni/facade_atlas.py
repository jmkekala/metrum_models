# SPDX-License-Identifier: GPL-3.0-or-later

"""Texture set of madattamo_torni, and the numbers its mesh shares.

    python3 facade_atlas.py export

writes export/: an albedo per colour, and one ORM, normal map and emission
mask for all of them. build.py imports this module, so the layout, the
vessel's sizes, the house's walls and their openings are stated here once.

Build frame: x along the front from its left end, 0..14; y from the front
plane back, 0..13; z up. V runs up in every region.

The sheet: three bands the width of the atlas that wrap in U (the vessel's
cladding from its foot to its eave, twice round it; the house's wall from the
ground to its coping; the vessel's concrete foot, twice round); over them the
vessel's roof from above, single pictures, two whole walls of the house for
the far tiers, and flat cells. The set's painters are scripts/mill_kit.py's.
"""

import math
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

ASSET = "madattamo_torni"
DEFAULT_VARIANT = "greyed_pine"
VARIANTS = MK.WATER

# ================================================================= the vessel
CX, CY = 5.56, 7.30
R_VESSEL, R_FOOT, R_TRIM = 5.47, 5.38, 5.53     # cladding, concrete foot, eave flashing
Z_FOOT, Z_CLAD, Z_EAVE = 0.50, 9.90, 10.15      # tops of the foot, the cladding, the flashing
PEAK_R, Z_PEAK = 0.25, 10.78

# ================================================================== the house
H = 3.2                                         # its walls' top
HOUSE_FOOT, COPING = 0.40, 0.22
HX0, HX1, HY0, HY1 = 9.0, 14.0, 0.12, 4.0
JOINT = 5.56                                    # the cut corner's distance from the vessel's middle
CASE = 0.08
ENTRY, ENTRY_D = (1.0, 2.1), 0.20
WIN, WIN_D = (1.2, 1.2), 0.12
VENT = (1.0, 0.8)


def _cut():
    """Where the vessel's joint cuts the rear and the left wall."""
    dx, dy = HX0 - CX, HY1 - CY
    n = math.hypot(dx, dy)
    dx, dy = dx / n, dy / n
    return (CX + (JOINT - dy * (HY1 - CY)) / dx, HY1), (HX0, CY + (JOINT - dx * (HX0 - CX)) / dy)


CUT = _cut()
# wall -> (its plan ends, the band's metre at its start, [(picture, s, z)]):
# walked anticlockwise, s from the first end; an opening is centred on s
WALLS = {
    "front": ((HX0, HY0), (HX1, HY0), 0.0, [("entry", 1.25, 0.0), ("win", 3.45, 0.90)]),
    "right": ((HX1, HY0), (HX1, HY1), 5.0, [("vent", 2.35, 1.60)]),
    "rear": ((HX1, HY1), CUT[0], 9.0, []),
    "cut": (CUT[0], CUT[1], 13.0, []),
    "left": (CUT[1], (HX0, HY0), 13.0, []),
}
SIZES = {"entry": ENTRY, "win": WIN, "vent": VENT}
DOORS = ("entry",)


def length(name):
    (ax, ay), (bx, by) = WALLS[name][:2]
    return math.hypot(bx - ax, by - ay)


def hole(name, s, z):
    """The rect a picture covers on its wall, its casing included."""
    w, h = SIZES[name]
    return (s - w / 2 - CASE, s + w / 2 + CASE, z - (0.0 if name in DOORS else CASE), z + h + CASE)


# ================================================================== the stair
TREAD_M, STAIR_W = 0.2534, 0.85                 # going at the middle of a tread, width

# ==================================================================== layout
CLAD_P, ROOF_P, FAR_P = 40.0, 24.0, 28.0
CLAD_H = Z_CLAD - Z_FOOT
CLAD_Y0 = 6.0
WALL_Y0 = CLAD_Y0 + CLAD_H * CLAD_P + 11.0
FOOT_Y0 = float(np.ceil(WALL_Y0 + H * PPM + 11.0))
_Y = float(np.ceil(FOOT_Y0 + Z_FOOT * PPM + 11.0))
_e = 2 * CASE
R, _t = MK.shelves([{"roof": size(11.2, 11.2, ROOF_P)}], _Y)
_x = R["roof"][0] + np.ceil(R["roof"][2]) + 8.0
_r, _y = MK.shelves([{"entry": size(ENTRY[0] + _e, ENTRY[1] + CASE), "win": size(WIN[0] + _e, WIN[1] + _e),
                      "vent": size(VENT[0] + _e, VENT[1] + _e), "far_front": size(length("front"), H, FAR_P),
                      "far_right": size(length("right"), H, FAR_P),
                      "deck": size(HX1 - HX0, HY1 - HY0, 22.0)},
                     {"stair": size(12 * TREAD_M, STAIR_W, 48.0), "fl_entry": size(ENTRY[0], ENTRY_D + DF.T)}], _Y, x=_x)
R.update(_r)
PATCHES = MK.patch_row(("edge", "clad", "cladd", "steel", "steeld", "conc", "conct", "rail", "lamp", "reveal", "grate",
                        "dark", "cab", "wall", "soffit"), _y + 4, x=_x + 4)
PATCH_SPEC = {**MK.PATCH_SPEC, "grate": (MK.ID_RAIL, 0.55, 0.85)}      # galvanised grating
FLOORS = {"entry": DF.Floor(R["fl_entry"][0], R["fl_entry"][1], ENTRY[0], ENTRY_D)}

BAYS = 32                                       # the cladding's upright bays on the band, half the way round
JOINTS = (3.15, 6.30)                           # its level joints, metres over the foot


# ================================================================== painters
def paint_clad(c):
    """Smooth sheet in upright bays about 0.54 m wide between standing seams,
    two level joints and a drip at the foot."""
    y0, y1 = CLAD_Y0, CLAD_Y0 + CLAD_H * CLAD_P
    c.paint(0, ATLAS, y0 - PAD, y1 + PAD, MK.ID_CLAD, 1.0, 1.0, height=0.0)
    w = ATLAS / BAYS
    rows = [y0 - PAD] + [y0 + z * CLAD_P for z in JOINTS] + [y1 + PAD]
    for i in range(BAYS):
        x = i * w
        for j, (a, b) in enumerate(zip(rows, rows[1:])):
            c.mul(x, x + w, a, b, 1.0 + 0.10 * (float(atlas.hash_unit(17, i, j)) - 0.5))
        c.mul(x + 1.6, x + 3.4, y0 - PAD, y1 + PAD, 0.80, ao=0.85)
        c.paint(x, x + 1.6, y0 - PAD, y1 + PAD, shade=1.10, ao=1.0, height=0.025)
    for z in rows[1:-1]:
        c.paint(0, ATLAS, z - 0.9, z + 0.5, shade=0.58, ao=0.75, height=-0.006)
        c.paint(0, ATLAS, z + 0.5, z + 2.4, shade=1.06, ao=1.0, height=0.008)
    c.paint(0, ATLAS, y0 - PAD, y0 + 0.07 * CLAD_P, MK.ID_EDGE, 1.0, 0.9, height=0.02)
    c.mul(0, ATLAS, y1 - 2.4, y1 + PAD, 0.72, ao=0.75)


def paint_wall(c):
    """The house's ribbed sheet over a concrete foot, a flashing on top."""
    y0, y1 = WALL_Y0, WALL_Y0 + H * PPM
    MK.ribs(c, 0, ATLAS, y0 - PAD, y1 + PAD)
    f, k = y0 + HOUSE_FOOT * PPM, y1 - COPING * PPM
    c.paint(0, ATLAS, y0 - PAD, f, MK.ID_CONC, 1.0, 1.0, height=0.0)
    for i in range(8):
        c.mul(i * 128.0, i * 128.0 + 1.0, y0 - PAD, f, 0.74, ao=0.8)
    c.paint(0, ATLAS, f, f + 3.0, MK.ID_EDGE, 1.0, 1.0, height=0.045)
    c.mul(0, ATLAS, f - 2.0, f, 0.70, ao=0.75)
    c.paint(0, ATLAS, k, y1 + PAD, MK.ID_EDGE, 1.0, 1.0, height=0.05)
    c.mul(0, ATLAS, k - 2.4, k, 0.70, ao=0.75)
    for i in range(8):
        c.mul(i * 128.0, i * 128.0 + 1.0, k, y1 + PAD, 0.78)


def paint_roof(c):
    """The vessel's shallow cone from above: sheets between radial seams, the
    flashing round it and two inspection hatches."""
    x, y, w, h, p = R["roof"]
    c.paint(*bled(R["roof"]), MK.ID_CLAD, 0.98, 1.0, height=0.0)
    m, k = (x + w / 2, y + h / 2), 32
    sy, sx, Y, X = c.field(*bled(R["roof"]))
    dx, dy = np.broadcast_arrays(X - m[0], Y - m[1])
    a, r = (np.arctan2(dy, dx) / (2 * np.pi) * k) % k, np.hypot(dx, dy)
    tone = np.array([1.0 + 0.09 * (float(atlas.hash_unit(33, i)) - 0.5) for i in range(k)])
    c.shade[sy, sx] *= tone[np.minimum(a.astype(int), k - 1)]
    seam = np.minimum(a % 1.0, 1.0 - a % 1.0) * 2 * np.pi * r / k
    on = (seam < 0.55) & (r > 1.6 * p)
    c.shade[sy, sx] *= np.where(on, 1.12, np.where((seam < 1.3) & (r > 1.6 * p), 0.84, 1.0))
    c.height[sy, sx] += np.where(on, 0.025, 0.0)
    c.mid[sy, sx] = np.where(r > (R_TRIM - 0.18) * p, MK.ID_EDGE, c.mid[sy, sx])
    for az, d in ((130.0, 3.6), (250.0, 3.6)):
        hx, hy = m[0] + d * p * math.cos(math.radians(az)), m[1] + d * p * math.sin(math.radians(az))
        c.disc(hx, hy, 0.46 * p, MK.ID_CLAD, 0.60, 0.7, height=0.0)
        c.disc(hx, hy, 0.38 * p, MK.ID_CAB, 0.86, 1.0, height=0.05)


def paint_deck(c):
    """The house's flat roof, U along the front."""
    x, y, w, h, p = R["deck"]
    c.paint(*bled(R["deck"]), MK.ID_ROOF, 1.0, 1.0, height=0.0)
    for i in range(5):
        c.mul(x + i * p, x + (i + 1) * p, y - PAD, y + h + PAD, 1.0 + 0.10 * (float(atlas.hash_unit(21, i)) - 0.5))
        c.mul(x + i * p, x + i * p + 0.8, y - PAD, y + h + PAD, 0.80)


def paint_vent(c):
    """A cased louvre."""
    a, b, lo, hi = MK.casing(c, R["vent"], CASE)
    c.paint(a, b, lo, hi, MK.ID_DARK, 1.2, 0.6, height=-0.02)
    for i in range(6):
        z = lo + (i + 0.35) * (hi - lo) / 6
        c.paint(a, b, z, z + 5.0, MK.ID_EDGE, 0.86, 0.8, height=0.0)


def paint_stair(c):
    """The far tiers' flight from above: grating treads with bright nosings,
    dark between them, a stringer along each side. U along the flight."""
    x, y, w, h, p = R["stair"]
    c.paint(*bled(R["stair"]), MK.ID_RAIL, 0.44, 0.75, height=0.0)
    for i in range(13):
        q = x + i * TREAD_M * p
        c.mul(q - 1.6, q, y - PAD, y + h + PAD, 0.55)
        c.mul(q, q + 1.6, y - PAD, y + h + PAD, 1.7)
    for a, b in ((y - PAD, y + 0.06 * p), (y + h - 0.06 * p, y + h + PAD)):
        c.paint(x - PAD, x + w + PAD, a, b, MK.ID_RAIL, 1.0, 1.0, height=0.0)


def paint_far(c):
    """The house's front and right wall whole, for the far tiers."""
    def laid(name, a0, b0):
        x, y, _w, _h, p = R[name]
        return lambda s, z: (x + (s - a0) * p, y + (z - b0) * p)
    for n in ("front", "right"):
        _p0, _p1, off, items = WALLS[n]
        rows = [((0.0, length(n), 0.0, H), lambda s, z, off=off: ((s + off) * PPM, WALL_Y0 + z * PPM))]
        rows += [(hole(*i), laid(i[0], hole(*i)[0], hole(*i)[2])) for i in items]
        MK.picture(c, R["far_" + n], rows)


# ==================================================================== checks
def check_regions():
    rects = {k: v[:4] for k, v in R.items()}
    rects.update({"patch_" + k: r for k, r in PATCHES.items()})
    bad = atlas.region_problems(rects, ATLAS, bands_top=FOOT_Y0 + Z_FOOT * PPM)
    if bad:
        raise ValueError("atlas layout: " + "; ".join(bad))


# =================================================================== weather
def weather(c):
    """A plant a few years old: faint runs from the eave and the coping, a
    splashed foot, dust on the roofs."""
    M = MK
    w = weathering.Weather(c, clean=(M.ID_GLASS, M.ID_LAMP), steel=(M.ID_STEEL, M.ID_RAIL, M.ID_HANDLE, M.ID_CLAD))
    w.grime(0.04)
    w.fade((M.ID_WALL, M.ID_EDGE, M.ID_DOOR, M.ID_CLAD), 0.06, 0.02)
    w.wash((M.ID_WALL, M.ID_CLAD), 0.012)
    w.runs(0, ATLAS, CLAD_Y0, CLAD_Y0 + CLAD_H * CLAD_P + PAD, (M.ID_CLAD,), 0.22, 150.0)
    for z in JOINTS:
        w.runs(0, ATLAS, CLAD_Y0, CLAD_Y0 + z * CLAD_P, (M.ID_CLAD,), 0.06, 24.0)
    w.splash(0, ATLAS, CLAD_Y0, CLAD_Y0 + 1.5 * CLAD_P, (M.ID_CLAD,), 0.16, 0.4, 0.10, 0.6, ppm=CLAD_P)
    w.runs(0, ATLAS, WALL_Y0, WALL_Y0 + (H - COPING) * PPM, (M.ID_WALL,), 0.12, 60.0)
    w.splash(0, ATLAS, WALL_Y0, WALL_Y0 + 1.0 * PPM, (M.ID_WALL, M.ID_CONC), 0.18, 0.4, 0.14, 0.6)
    w.splash(0, ATLAS, FOOT_Y0, FOOT_Y0 + Z_FOOT * PPM, (M.ID_CONC,), 0.16, 0.45, 0.18, 0.6)
    w.add("D", *bled(R["roof"]), lambda Y, X, nz: 0.05 + 0.14 * nz("blotch"), (M.ID_CLAD,))
    w.add("D", *bled(R["deck"]), lambda Y, X, nz: 0.08 + 0.18 * nz("blotch"), (M.ID_ROOF,))
    x, y, rw, rh, p = R["entry"]
    w.door(x, x + rw, y, y + rh, (M.ID_DOOR, M.ID_EDGE), ppm=p)
    for f in FLOORS.values():
        DF.weather(w, f, M.ID_FLOOR, bleed=PAD)


# ================================================================== painting
def paint(ss=atlas.SS):
    """Paint once: ids, shade, AO and height. Colour comes later, per variant."""
    check_regions()
    c = atlas.Canvas(ATLAS, ss, PPM)
    paint_clad(c)
    paint_wall(c)
    MK.concrete(c, FOOT_Y0, Z_FOOT * PPM, holes=(), joints=())
    paint_roof(c)
    paint_deck(c)
    MK.steel_door(c, R["entry"], CASE)
    MK.window(c, R["win"], CASE, 2)
    paint_vent(c)
    paint_stair(c)
    for f in FLOORS.values():
        DF.paint(c, f, MK.ID_FLOOR, bleed=PAD)
    atlas.paint_patches(c, PATCHES, {n: PATCH_SPEC[n] for n in PATCHES})
    MK.grain(c)
    weather(c)
    paint_far(c)
    c.pad()
    return c


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "export":
        for q in MK.export(ASSET, os.path.join(HERE, "export"), paint(), VARIANTS,
                           dusty=(MK.ID_WALL, MK.ID_DOOR, MK.ID_EDGE, MK.ID_STEEL, MK.ID_CLAD)):
            print(q)
    else:
        print(__doc__)
