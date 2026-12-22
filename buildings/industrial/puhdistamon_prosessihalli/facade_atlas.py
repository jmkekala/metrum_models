# SPDX-License-Identifier: GPL-3.0-or-later

"""Texture set of puhdistamon_prosessihalli, and the numbers its mesh shares.

    python3 facade_atlas.py export

writes export/: an albedo per colour, and one ORM, normal map and emission
mask for all of them. build.py imports this module, so the layout, the walls
and their openings are stated here once.

Build frame: x along the street front from its left end, 0..26; y from the
front plane back, 0..14; z up.

The sheet. Full-width bands that wrap along U every 16 m: the hall's wall (a
concrete foot and upright ribs, V the height from the ground), the tall
part's level ribs (one course of them, used twice up the wall), the roof felt
and the galvanised duct. Then single pictures, the shells of the silo and of
the odour cylinders lying on their sides, and flat patches. The painters are
scripts/mill_kit.py's where the set shares them.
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

ASSET = "puhdistamon_prosessihalli"
DEFAULT_VARIANT = "greyed_pine"
VARIANTS = dict(MK.WATER)
ID_SILO, ID_SCRUB, ID_SAFE = 1, 2, 3            # the silo's paint, the cylinders' plastic, the bollards
SURFACE = {ID_SILO: (0.42, 0.0), ID_SCRUB: (0.50, 0.0), ID_SAFE: (0.50, 0.0)}
FIXED = {ID_SILO: (204, 206, 203), ID_SCRUB: (126, 132, 135), ID_SAFE: (176, 142, 58)}

# ================================================================== the house
XT, XH, XN = 7.0, 23.55, 19.9                   # the tall part's right wall, the hall's, the court's
YT0, YT1 = 0.9, 13.7                            # the tall part's front and rear
YH0, YH1, YN = 1.2, 13.4, 8.2                   # the hall's, and the court cut from its rear right corner
H_HALL, H_TALL, COPING = 6.5, 9.0, 0.4
FOOT, Z_LINE = 0.6, 4.7                         # the concrete foot; the tall part's flashing, at its door's head
UPPER = 5.2                                     # the floor over the containers
CASE = 0.08
ENTRY, ENTRY_D = (1.0, 2.1), 0.20
VDOOR, CDOOR, GATE_D, GATE_CASE = (3.5, 4.0), (4.0, 4.5), 0.30, 0.20
WIN, WIN_D = (1.6, 1.2), 0.12
WIDE = (3.6, 1.2)
VENT, VENT_D = (2.0, 1.5), 0.12
SIZES = {"entry": ENTRY, "exit": ENTRY, "vdoor": VDOOR, "cdoor": CDOOR, "win": WIN, "wide": WIDE, "vent": VENT}
DEPTH = {"entry": ENTRY_D, "exit": ENTRY_D, "vdoor": GATE_D, "cdoor": GATE_D, "win": WIN_D, "wide": WIN_D,
         "vent": VENT_D}
CASES = {"vdoor": GATE_CASE, "cdoor": GATE_CASE}
DOORS = ("entry", "exit", "vdoor", "cdoor")
SILL, SILL_UP = 1.0, UPPER + 1.0

# wall -> (its plan ends, the band's metre at its start, [(picture, s, z)]):
# walked anticlockwise, s from the first end; an opening is centred on s
WALLS = {
    "tall_front": ((0.0, YT0), (XT, YT0), 0.0, [("cdoor", 3.5, 0.0), ("wide", 3.5, SILL_UP)]),
    "front": ((XT, YH0), (XH, YH0), 7.0, [("entry", 1.6, 0.0), ("win", 3.65, SILL), ("win", 5.65, SILL),
                                            ("vent", 7.85, 2.5), ("vent", 10.25, 2.5), ("vdoor", 14.0, 0.0)]),
    "right": ((XH, YH0), (XH, YN), 7.5, []),
    "court_front": ((XH, YN), (XN, YN), 14.5, []),
    "court_side": ((XN, YN), (XN, YH1), 2.0, []),
    "rear": ((XN, YH1), (XT, YH1), 7.0, [("win", 4.7, SILL), ("vent", 7.3, 2.5), ("vent", 9.8, 2.5),
                                           ("exit", 11.75, 0.0)]),
    "tall_rear": ((XT, YT1), (0.0, YT1), 4.0, [("vent", 2.2, 6.2), ("vent", 4.8, 6.2)]),
    "tall_left": ((0.0, YT1), (0.0, YT0), 11.0, [("vent", 3.0, 1.6), ("vent", 5.4, 1.6), ("wide", 8.6, SILL_UP)]),
}

# ==================================================================== layout
HALL_P, TALL_P, FELT_U, FELT_P = 42.0, 48.0, 20.0, 9.0
HALL_H = H_HALL - COPING
COURSE = Z_LINE - FOOT                          # one course of the tall part's sheet
HALL_Y0 = 6.0
TALL_Y0 = HALL_Y0 + np.ceil(HALL_H * HALL_P) + 9.0
FELT_Y0, FELT_H = TALL_Y0 + np.ceil(COURSE * TALL_P) + 9.0, 12.4
DUCT_Y0, DUCT_H = FELT_Y0 + np.ceil(FELT_H * FELT_P) + 9.0, 24.0
BANDS_TOP = DUCT_Y0 + DUCT_H
_Y = np.ceil(BANDS_TOP + 8.0)
_e = 2 * CASE
R, _ = MK.shelves([{"cdoor": size(CDOOR[0] + 2 * GATE_CASE, CDOOR[1] + GATE_CASE),
                    "vdoor": size(VDOOR[0] + 2 * GATE_CASE, VDOOR[1] + GATE_CASE)}], _Y)
_x = R["vdoor"][0] + np.ceil(R["vdoor"][2]) + 6.0
_r, _y = MK.shelves([{n: size(SIZES[n][0] + _e, SIZES[n][1] + (CASE if n in DOORS else _e))
                      for n in ("entry", "exit", "vent", "win")},
                     {"wide": size(WIDE[0] + _e, WIDE[1] + _e), "plant": size(2.0, 2.0, 40.0),
                      "fl_entry": size(ENTRY[0], ENTRY_D + DF.T)},
                     {"fl_cdoor": size(CDOOR[0], GATE_D + DF.T)}, {"fl_vdoor": size(VDOOR[0], GATE_D + DF.T)}], _Y, x=_x)
R.update(_r)
R["fl_exit"] = (R["fl_entry"][0], R["fl_entry"][1] + 26.0, *R["fl_entry"][2:])
_y1 = _Y + np.ceil(R["cdoor"][3]) + 6.0
SILO_Z, SILO_P, SCRUB_P, ROUND_V = (3.9, 7.6), 40.0, 44.0, 56.0     # the silo's shell and both kinds' half girth
SCRUB_Z = (0.12, 3.30)
R["silo"] = (6.0, _y1, (SILO_Z[1] - SILO_Z[0]) * SILO_P, ROUND_V, SILO_P)
R["scrub"] = (R["silo"][0] + np.ceil(R["silo"][2]) + 8.0, _y1, (SCRUB_Z[1] - SCRUB_Z[0]) * SCRUB_P, ROUND_V, SCRUB_P)
_x = R["scrub"][0] + np.ceil(R["scrub"][2]) + 8.0
PATCHES = MK.patch_row(("door", "dark", "steel", "steeld", "rail", "conc", "conct", "lamp", "cab"), _y1 + 2.0, x=_x)
PATCHES.update(MK.patch_row(("roof", "clad", "cladd", "silo", "silod", "scrub", "safe", "duct"), _y1 + 26.0, x=_x))
# the coping's and the reveals' patches are large: they keep their tone on coarse mips
PATCHES.update({n: (_x + 206.0 + 72 * i, _y1 + 4.0, 62.0, 42.0) for i, n in enumerate(("edge", "reveal", "soffit"))})
PATCH_SPEC = {**MK.PATCH_SPEC, "silo": (ID_SILO, 1.0, 1.0), "silod": (ID_SILO, 0.84, 0.85), "scrub": (ID_SCRUB, 1.0, 1.0),
              "safe": (ID_SAFE, 1.0, 1.0), "duct": (MK.ID_RAIL, 1.06, 1.0)}
FLOORS = {n: DF.Floor(R["fl_" + n][0], R["fl_" + n][1], SIZES[n][0], DEPTH[n]) for n in DOORS}


# ============================================================= band mappings
def hall_uv(off):
    """A wall from the ground up, in upright ribs over the foot."""
    return lambda s, z: ((s + off) * PPM, HALL_Y0 + z * HALL_P)


def tall_uv(off, z0):
    """The tall part's sheet over a line at *z0*."""
    return lambda s, z: ((s + off) * PPM, TALL_Y0 + (z - z0) * TALL_P)


def there_and_back(t):
    """Round a shell, 0..1, to a row of its half: no seam anywhere."""
    return 1.0 - abs(2.0 * t - 1.0)


def duct_uv(t, d):
    return d * PPM, DUCT_Y0 + there_and_back(t) * DUCT_H


# ================================================================== painters
def paint_hall(c):
    """Ribbed sheet over a cast foot with a drip between, its head in the
    coping's shade."""
    p, y0, y1 = HALL_P, HALL_Y0, HALL_Y0 + HALL_H * HALL_P
    k = y0 + FOOT * p
    MK.ribs(c, 0, ATLAS, k, y1 + PAD)
    c.paint(0, ATLAS, y0 - PAD, k, MK.ID_CONC, 1.0, 1.0, height=0.0)
    for i in range(4):
        x = i * 256.0
        c.mul(x, x + 256, y0 - PAD, k, 1.0 + 0.09 * (float(atlas.hash_unit(5, i)) - 0.5))
        c.mul(x, x + 1.2, y0 - PAD, k, 0.68, ao=0.75)
    c.paint(0, ATLAS, k, k + 2.4, MK.ID_EDGE, 1.0, 1.0, height=0.045)
    c.mul(0, ATLAS, k - 2.0, k, 0.68, ao=0.7)
    c.mul(0, ATLAS, y1 - 2.0, y1 + PAD, 0.74, ao=0.8)


def paint_tall(c):
    """A course of level ribs over a flashing, an upright joint every 4 m."""
    y0, y1 = TALL_Y0, TALL_Y0 + COURSE * TALL_P
    MK.ribs(c, 0, ATLAS, y0 - PAD, y1 + PAD, x_ref=y0, vertical=False)
    for i in range(4):
        x = i * 256.0
        c.mul(x, x + 256, y0 - PAD, y1 + PAD, 1.0 + 0.05 * (float(atlas.hash_unit(15, i)) - 0.5))
        c.paint(x, x + 5.0, y0 - PAD, y1 + PAD, MK.ID_WALL, 0.97, 1.0, height=0.04)
        for q in (x, x + 5.0):
            c.mul(q, q + 0.8, y0 - PAD, y1 + PAD, 0.72, ao=0.8)
    c.paint(0, ATLAS, y0 - PAD, y0 + 3.0, MK.ID_EDGE, 1.0, 1.0, height=0.05)
    c.mul(0, ATLAS, y0 + 3.0, y0 + 4.0, 0.80, ao=0.85)
    c.mul(0, ATLAS, y1 - 2.0, y1 + PAD, 0.72, ao=0.75)


def paint_duct(c):
    """Galvanised duct, along U: a flanged joint every 2 m, faint seams."""
    y0, y1 = DUCT_Y0, DUCT_Y0 + DUCT_H
    c.paint(0, ATLAS, y0 - PAD, y1 + PAD, MK.ID_RAIL, 1.04, 1.0, height=0.0)
    for i in range(32):
        x = i * 32.0
        c.mul(x, x + 32, y0 - PAD, y1 + PAD, 1.0 + 0.06 * (float(atlas.hash_unit(27, i)) - 0.5))
        c.mul(x, x + 0.8, y0 - PAD, y1 + PAD, 0.84)
    for i in range(8):
        x = i * 128.0
        c.paint(x, x + 4.0, y0 - PAD, y1 + PAD, MK.ID_RAIL, 0.86, 1.0, height=0.03)
        for q in (x - 1.0, x + 4.0):
            c.mul(max(q, 0.0), q + 1.0, y0 - PAD, y1 + PAD, 0.64, ao=0.75)


def paint_vent(c):
    """A cased louvre in two bays."""
    a, b, lo, hi = MK.casing(c, R["vent"], CASE)
    c.paint(a, b, lo, hi, MK.ID_DARK, 1.2, 0.6, height=-0.02)
    for i in range(10):
        z = lo + (i + 0.35) * (hi - lo) / 10
        c.paint(a, b, z, z + 5.4, MK.ID_EDGE, 0.80, 0.8, height=0.0)
    c.paint((a + b) / 2 - 2, (a + b) / 2 + 2, lo, hi, MK.ID_EDGE, 1.0, 1.0, height=0.01)


def paint_plant(c):
    """Two metres of the plant box: louvres between posts, over a skirt."""
    x, y, w, h, p = R["plant"]
    c.paint(*bled(R["plant"]), MK.ID_CLAD, 1.0, 1.0, height=0.0)
    a, b, lo, hi = x + 2.0, x + w - 2.0, y + 0.55 * p, y + h - 0.16 * p
    c.paint(a, b, lo, hi, MK.ID_DARK, 1.2, 0.6, height=-0.03)
    for i in range(7):
        z = lo + (i + 0.3) * (hi - lo) / 7
        c.paint(a, b, z, z + 4.4, MK.ID_CLAD, 0.80, 0.8, height=0.0)
    for q in (x - PAD, x + w - 0.6):
        c.mul(q, q + PAD + 0.6, y - PAD, lo, 0.72, ao=0.8)


def paint_silo(c):
    """The silo's painted shell on its side, up is +x: ring joints and a
    stiffener where the hopper starts."""
    x, y, w, h, p = R["silo"]
    c.paint(*bled(R["silo"]), ID_SILO, 1.0, 1.0, height=0.0)
    for i in (1, 2):
        q = x + i * 1.25 * p
        c.mul(q, x + w + PAD, y - PAD, y + h + PAD, 1.0 + 0.05 * (float(atlas.hash_unit(23, i)) - 0.5))
        c.paint(q - 0.7, q + 0.7, y - PAD, y + h + PAD, shade=0.80, ao=0.85, height=-0.004)
    for q in (x + 1.0, x + w - 5.0):
        c.paint(q, q + 4.0, y - PAD, y + h + PAD, shade=0.90, ao=1.0, height=0.03)
        c.mul(q - 1.2, q, y - PAD, y + h + PAD, 0.76, ao=0.8)


def paint_scrub(c):
    """An odour cylinder's wound plastic shell on its side: hoops, a level
    joint, and on each side a filling hatch and a sampling nozzle."""
    x, y, w, h, p = R["scrub"]
    c.paint(*bled(R["scrub"]), ID_SCRUB, 1.0, 1.0, height=0.0)
    for z in (0.10, 0.85, 1.60, 2.35, 3.00):
        q = x + z * p
        c.paint(q, q + 3.0, y - PAD, y + h + PAD, ID_SCRUB, 0.86, 1.0, height=0.025)
        c.mul(q - 1.0, q, y - PAD, y + h + PAD, 0.72, ao=0.8)
    m = y + 0.5 * h                             # stretched round the shell: about 0.7 m by 0.6 m
    a, b = x + 1.02 * p, x + 1.50 * p
    c.paint(a, b, m - 8.0, m + 8.0, MK.ID_EDGE, 1.0, 0.9, height=0.03)
    c.paint(a + 2.5, b - 2.5, m - 6.0, m + 6.0, ID_SCRUB, 0.92, 0.9, height=0.02)


# ==================================================================== checks
def length(name):
    (ax, ay), (bx, by) = WALLS[name][:2]
    return abs(bx - ax) + abs(by - ay)


def check_regions():
    rects = {k: v[:4] for k, v in R.items()}
    rects.update({"patch_" + k: r for k, r in PATCHES.items()})
    bad = atlas.region_problems(rects, ATLAS, bands_top=BANDS_TOP)
    if bad:
        raise ValueError("atlas layout: " + "; ".join(bad))


# =================================================================== weather
def weather(c):
    """A splashed foot, faint runs under the copings and the flashings, dust
    on the roofs and the ducts; glass and lamps clean."""
    M = MK
    w = weathering.Weather(c, clean=(M.ID_GLASS, M.ID_LAMP),
                           steel=(M.ID_STEEL, M.ID_RAIL, M.ID_HANDLE, M.ID_CLAD, ID_SILO, ID_SCRUB, ID_SAFE))
    w.grime(0.04)
    w.fade((M.ID_WALL, M.ID_EDGE, M.ID_DOOR, M.ID_CLAD, ID_SCRUB), 0.07, 0.02)
    w.wash((M.ID_WALL,), 0.012)
    y0, p = HALL_Y0, HALL_P
    w.plinth(0, ATLAS, y0, y0 + FOOT * p, (M.ID_CONC,), ppm=p)
    w.splash(0, ATLAS, y0 + FOOT * p, y0 + 1.5 * p, (M.ID_WALL,), 0.14, 0.35, 0.10, 0.5, ppm=p)
    w.runs(0, ATLAS, y0, y0 + HALL_H * p + PAD, (M.ID_WALL,), 0.13, 60.0)
    w.runs(0, ATLAS, TALL_Y0, TALL_Y0 + COURSE * TALL_P + PAD, (M.ID_WALL,), 0.10, 50.0)
    for n in DOORS:
        x, y, rw, rh, p = R[n]
        if n in ("vdoor", "cdoor"):             # the containers' door the dirtier
            w.splash(x - PAD, x + rw + PAD, y, y + 1.4 * p, (M.ID_DOOR, M.ID_EDGE), 0.34 if n == "cdoor" else 0.26,
                     0.4, 0.2, 0.6)
        else:
            w.door(x, x + rw, y, y + rh, (M.ID_DOOR, M.ID_EDGE), ppm=p)
    for n, i in (("silo", ID_SILO), ("scrub", ID_SCRUB)):
        x, y, rw, rh, p = R[n]
        w.add("D", x - PAD, x + rw + PAD, y - PAD, y + rh + PAD, lambda Y, X, nz, x=x, rw=rw, p=p: 0.05 * nz("big")
              + 0.12 * np.exp(-(X - x + PAD) / (0.5 * p)) + 0.10 * nz("blotch") * np.exp(-(x + rw - X) / (1.0 * p)), (i,))
    w.add("D", 0, ATLAS, DUCT_Y0 - PAD, DUCT_Y0 + DUCT_H + PAD, lambda Y, X, nz: 0.12 * nz("blotch"), (M.ID_RAIL,))
    for f in FLOORS.values():
        DF.weather(w, f, M.ID_FLOOR, bleed=PAD)


# ================================================================== painting
def paint(ss=atlas.SS):
    """Paint once: ids, shade, AO and height. Colour comes later, per variant."""
    check_regions()
    c = atlas.Canvas(ATLAS, ss, PPM)
    paint_hall(c)
    paint_tall(c)
    MK.felt(c, FELT_Y0, FELT_H * FELT_P)
    paint_duct(c)
    MK.section_door(c, R["cdoor"], *CDOOR, panels=9, lights=(0.2, 0.5, 0.8), row=3)
    MK.section_door(c, R["vdoor"], *VDOOR, panels=8, lights=(0.2, 0.5, 0.8), row=3)
    MK.steel_door(c, R["entry"], CASE)
    MK.steel_door(c, R["exit"], CASE, light=False)
    MK.window(c, R["win"], CASE, 2)
    MK.window(c, R["wide"], CASE, 3)
    paint_vent(c)
    paint_plant(c)
    paint_silo(c)
    paint_scrub(c)
    for f in FLOORS.values():
        DF.paint(c, f, MK.ID_FLOOR, bleed=PAD)
    atlas.paint_patches(c, PATCHES, {n: PATCH_SPEC[n] for n in PATCHES})
    MK.grain(c)
    weather(c)
    c.pad()
    return c


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "export":
        for q in MK.export(ASSET, os.path.join(HERE, "export"), paint(), VARIANTS, SURFACE, FIXED,
                           dusty=(MK.ID_WALL, MK.ID_DOOR, MK.ID_EDGE, MK.ID_STEEL, MK.ID_CLAD)):
            print(q)
    else:
        print(__doc__)
