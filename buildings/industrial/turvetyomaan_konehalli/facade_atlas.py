# SPDX-License-Identifier: GPL-3.0-or-later

"""Texture set of turvetyomaan_konehalli, and the numbers its mesh shares.

    python3 facade_atlas.py export

writes export/: an albedo per colour, and one ORM, normal map and emission
mask for all of them. build.py imports this module, so the layout, the walls
and their openings are stated here once.

Build frame: x along the front from its left end, 0..XE; y from the front
plane back, 0..YE; z up.

The sheet. Two full-width bands that wrap along U every 16 m: the wall from
the ground up (a cast foot, then upright ribs to the gable's peak, so that the
peat dust may follow the height), and the roof sheet from the eave to the
ridge. Then single pictures and flat patches. The painters are
scripts/mill_kit.py's where the set shares them.

Peat dust is weathering.Weather's settled-dust field (coal()) in peat's
colour instead of coal's; the wet foot is the same field over a darker shade.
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

ASSET = "turvetyomaan_konehalli"
DEFAULT_VARIANT = "light_grey"
VARIANTS = dict(MK.PEAT)
PEAT_DUST = (113, 88, 66)                       # dry peat; wet, the same under a deep shade
ID_SHEET, ID_SAFE = 1, 2                        # the roof's sheet, the bumper posts' paint
SURFACE = {ID_SHEET: (0.50, 0.0), ID_SAFE: (0.55, 0.0)}
FIXED = {ID_SAFE: (170, 136, 58)}
PAINTED = {ID_SHEET: "edge"}                    # the roof in the trim's colour

# ================================================================== the house
XE, YE = 23.96, 11.96                           # the plan, gutters and rakes included
X0, X1, Y0, Y1 = 0.30, 23.66, 0.50, 11.46       # the outer walls
YM = YE / 2.0
RIDGE, TAN, T_ROOF = 6.35, 1.0 / 7.0, 0.22      # the ridge's top, the slope, the slab's upright thickness
GUTTER = 0.12                                   # a gutter's width, outside the roof's edge
FOOT, CORNER = 0.40, 0.16                       # the concrete foot, the corner flashings
CASE, CASE_D = 0.08, 0.12
BIG, MID = (5.5, 5.0), (4.5, 4.5)
ENTRY = (1.0, 2.1)
BAND, STRIP, VENT = (3.0, 1.1), (2.4, 0.9), (1.4, 0.9)
GATE_D, ENTRY_D, WIN_D = 0.30, 0.15, 0.10
SIZES = {"big": BIG, "mid": MID, "entry": ENTRY, "exit": ENTRY, "band": BAND, "strip": STRIP, "vent": VENT}
DEPTH = {"big": GATE_D, "mid": GATE_D, "entry": ENTRY_D, "exit": ENTRY_D, "band": WIN_D, "strip": WIN_D, "vent": WIN_D}
CASES = {"big": CASE_D, "mid": CASE_D}
DOORS = ("big", "mid", "entry", "exit")

# wall -> (its plan ends, the band's metre at its start, [(picture, plan x or y, z)]),
# walked anticlockwise
WALLS = {
    "front": ((X0, Y0), (X1, Y0), 0.3, [("big", 4.75, 0.0), ("mid", 12.25, 0.0), ("entry", 17.10, 0.0),
                                       ("band", 20.45, 1.0)]),
    "right": ((X1, Y0), (X1, Y1), 7.7, [("vent", YM, 4.55)]),
    "rear": ((X1, Y1), (X0, Y1), 2.6, [("exit", 19.10, 0.0), ("strip", 14.90, 3.1), ("strip", 9.70, 3.1),
                                      ("strip", 4.50, 3.1)]),
    "left": ((X0, Y1), (X0, Y0), 13.0, [("vent", YM, 4.55)]),
}

# ==================================================================== layout
WALL_H, WALL_Y0 = 6.16, 6.0                     # the wall's band, to over the gable's peak
SLOPE, ROOF_P = 5.92, 26.0                      # the roof's band, eave to ridge
ROOF_Y0 = WALL_Y0 + np.ceil(WALL_H * PPM) + 9.0
BANDS_TOP = ROOF_Y0 + np.ceil(SLOPE * ROOF_P)
_Y = BANDS_TOP + 8.0
_e = 2 * CASE
CORNER_P = 48.0
R, _top = MK.shelves([{"big": size(BIG[0] + 2 * CASE_D, BIG[1] + CASE_D), "mid": size(MID[0] + 2 * CASE_D, MID[1] + CASE_D),
                       "corner": (16.0, WALL_H * CORNER_P, CORNER_P)}], _Y)
_r, _ = MK.shelves([{**{n: size(ENTRY[0] + _e, ENTRY[1] + CASE) for n in ("entry", "exit")},
                     "vent": size(VENT[0] + _e, VENT[1] + _e)},
                    {"band": size(BAND[0] + _e, BAND[1] + _e), "cabinet": size(0.6, 0.9, 96.0)},
                    {"strip": size(STRIP[0] + _e, STRIP[1] + _e), "reel": size(0.60, 0.60, 90.0),
                     "post": (16.0, 64.0, 64.0)}], _Y, x=R["corner"][0] + 24.0)
R.update(_r)
_f, _y1 = MK.shelves([{"fl_" + n: size(SIZES[n][0], DEPTH[n] + DF.T) for n in DOORS}], _top)
R.update(_f)
PATCHES = MK.patch_row(("dark", "steel", "steeld", "rail", "raild", "conc", "lamp", "cab", "safe", "hose", "eave"), _y1 + 2.0)
# the large ones keep their tone on coarse mips
PATCHES.update({n: (260.0 + 72 * i, _y1 + 2.0, 62.0, 42.0) for i, n in enumerate(("edge", "reveal", "soffit", "verge"))})
PATCH_SPEC = {**MK.PATCH_SPEC, "safe": (ID_SAFE, 1.0, 1.0), "hose": (MK.ID_RUBBER, 1.15, 0.9),
              "raild": (MK.ID_RAIL, 0.55, 0.6), "verge": (ID_SHEET, 1.0, 1.0), "eave": (ID_SHEET, 0.92, 1.0)}
FLOORS = {n: DF.Floor(R["fl_" + n][0], R["fl_" + n][1], SIZES[n][0], DEPTH[n]) for n in DOORS}


# ================================================================== painters
def paint_wall(c):
    """A cast foot, a drip over it, and upright ribs in sheets a metre wide."""
    p, y0, y1 = PPM, WALL_Y0, WALL_Y0 + WALL_H * PPM
    k = y0 + FOOT * p
    MK.ribs(c, 0, ATLAS, k, y1 + PAD)
    for i in range(16):
        x = i * 64.0
        c.mul(x, x + 64, k, y1 + PAD, 1.0 + 0.06 * (float(atlas.hash_unit(15, i)) - 0.5))
        c.mul(x + 1.0, x + 1.8, k, y1 + PAD, 0.84, ao=0.9)
    c.paint(0, ATLAS, y0 - PAD, k, MK.ID_CONC, 1.0, 1.0, height=0.0)
    for i in range(4):
        x = i * 256.0
        c.mul(x, x + 256, y0 - PAD, k, 1.0 + 0.09 * (float(atlas.hash_unit(5, i)) - 0.5))
        c.mul(x, x + 1.2, y0 - PAD, k, 0.68, ao=0.75)
    c.paint(0, ATLAS, k, k + 2.6, MK.ID_EDGE, 1.0, 1.0, height=0.045)
    c.mul(0, ATLAS, k - 2.0, k, 0.68, ao=0.7)


def paint_corner(c):
    """A corner flashing over the foot, as tall as the wall's band."""
    x, y, w, h, p = R["corner"]
    c.paint(*bled(R["corner"]), MK.ID_EDGE, 1.0, 1.0, height=0.0)
    c.paint(x - PAD, x + w + PAD, y - PAD, y + FOOT * p, MK.ID_CONC, 1.0, 1.0, height=0.0)
    c.mul(x - PAD, x + w + PAD, y + FOOT * p - 1.6, y + FOOT * p, 0.68, ao=0.7)


def paint_roof(c):
    """The roof's sheet, ribs down the slope; a lap half way up, the ridge's
    flashing at the top."""
    y0, y1, p = ROOF_Y0, ROOF_Y0 + SLOPE * ROOF_P, ROOF_P
    MK.ribs(c, 0, ATLAS, y0 - PAD, y1 + PAD, mid=ID_SHEET)
    for i in range(16):
        x = i * 64.0
        c.mul(x, x + 64, y0 - PAD, y1 + PAD, 1.0 + 0.09 * (float(atlas.hash_unit(33, i)) - 0.5))
    q = y0 + 3.1 * p
    c.mul(0, ATLAS, q - 1.0, q, 0.78, ao=0.85)
    c.paint(0, ATLAS, y1 - 0.22 * p, y1 + PAD, ID_SHEET, 1.02, 1.0, height=0.04)
    c.mul(0, ATLAS, y1 - 0.22 * p - 1.2, y1 - 0.22 * p, 0.70, ao=0.8)


def paint_vent(c):
    """A cased louvre."""
    a, b, lo, hi = MK.casing(c, R["vent"], CASE)
    c.paint(a, b, lo, hi, MK.ID_DARK, 1.2, 0.6, height=-0.02)
    for i in range(7):
        z = lo + (i + 0.35) * (hi - lo) / 7
        c.paint(a, b, z, z + 4.8, MK.ID_EDGE, 0.80, 0.8, height=0.0)


def paint_cabinet(c):
    """The cable box's door: a folded edge, hinges, a turn lock and a plate."""
    x, y, w, h, p = R["cabinet"]
    c.paint(*bled(R["cabinet"]), MK.ID_CAB, 0.90, 1.0, height=0.0)
    c.paint(x + 3, x + w - 3, y + 3, y + h - 3, MK.ID_CAB, 0.62, 0.75, height=-0.005)
    c.paint(x + 4, x + w - 4, y + 4, y + h - 4, MK.ID_CAB, 0.94, 1.0, height=0.004)
    for f in (0.2, 0.8):
        c.paint(x + 1.5, x + 5.5, y + f * h - 5, y + f * h + 5, MK.ID_HANDLE, 0.8, 1.0, height=0.01)
    c.disc(x + w - 11, y + 0.5 * h, 3.0, MK.ID_HANDLE, 0.7, 0.9, height=0.01)
    c.paint(x + 0.3 * w, x + 0.7 * w, y + 0.74 * h, y + 0.84 * h, MK.ID_DARK, 1.6, 1.0, height=0.004)


def paint_reel(c):
    """The hose reel from its front: the hose's turns, a flange and a hub."""
    x, y, w, h, _p = R["reel"]
    m, n = x + w / 2, y + h / 2
    c.paint(*bled(R["reel"]), MK.ID_RUBBER, 1.2, 0.9, height=0.0)
    for i in range(5):
        r = w / 2 - 1.0 - 3.4 * i
        c.disc(m, n, r, MK.ID_RUBBER, 0.75, 0.6, height=-0.006)
        c.disc(m, n, r - 0.9, MK.ID_RUBBER, 2.1, 1.0, height=0.0)
    c.disc(m, n, 10.5, MK.ID_RAIL, 0.62, 0.7, height=0.0)
    c.disc(m, n, 9.0, MK.ID_RAIL, 0.92, 1.0, height=0.004)
    c.disc(m, n, 2.6, MK.ID_HANDLE, 0.9, 1.0, height=0.012)


def paint_post(c):
    """A bumper post from the ground up, its paint knocked off at bumper height."""
    x, y, w, h, p = R["post"]
    c.paint(*bled(R["post"]), ID_SAFE, 1.0, 1.0, height=0.0)
    for i, z in enumerate((0.52, 0.60, 0.67)):
        q = x + w * float(atlas.hash_unit(41, i))
        c.paint(max(x, q - 4), q + 2, y + z * p, y + z * p + 2.2, MK.ID_STEEL, 0.62, 1.0, height=0.0)


# =================================================================== weather
def dust(w, x0, x1, y, y1, p, ids, amount, reach=0.55, wet=0.45):
    """Peat on what stands on the ground at row *y*: thick and damp at the
    foot, thinning over about 2 * *reach* metres with a ragged upper edge.
    Two layers, dry and wet, so that the damp one deepens the shade."""
    def dry(Y, X, nz):
        z = np.clip((Y - y) / p, 0.0, None) * (1.20 - 0.4 * nz("big"))
        return (amount * np.exp(-(z / reach) ** 2.8) * (0.80 + 0.20 * nz("blotch"))
                + 0.25 * nz("speck") * np.exp(-z / (0.8 * reach)))
    w.coal(x0, x1, y - PAD, y1, dry, ids, dark=0.0)
    w.coal(x0, x1, y - PAD, min(y1, y + 0.7 * p), lambda Y, X, nz: wet * np.exp(
        -np.clip((Y - y) / p, 0.0, None) / 0.13) * (0.5 + 0.5 * nz("blotch")), ids, dark=0.60)


def weather(c):
    """Peat on the lowest metre of the walls and the doors, on the sills and
    thinly on the roof; runs under the eaves; glass and lamps clean."""
    M = MK
    w = weathering.Weather(c, clean=(M.ID_GLASS, M.ID_LAMP), coal_dust=PEAT_DUST,
                           steel=(M.ID_STEEL, M.ID_RAIL, M.ID_HANDLE, ID_SHEET, ID_SAFE))
    w.grime(0.05)
    w.fade((M.ID_WALL, M.ID_EDGE, M.ID_DOOR, ID_SHEET, ID_SAFE), 0.10, 0.03)
    w.wash((M.ID_WALL,), 0.014)
    y0, p = WALL_Y0, PPM
    w.runs(0, ATLAS, y0, y0 + WALL_H * p + PAD, (M.ID_WALL,), 0.12, 130.0, noise="long")
    dust(w, 0, ATLAS, y0, y0 + 2.2 * p, p, (M.ID_CONC, M.ID_WALL, M.ID_EDGE), 0.82, 1.05)
    w.add("R", 0, ATLAS, y0 + FOOT * p, y0 + FOOT * p + 16, lambda Y, X, nz: 0.30 * atlas.smoothstep(
        0.8, 1.8, nz("runs")) * np.exp(-(Y - y0 - FOOT * p) / 5.0), (M.ID_WALL, M.ID_EDGE))
    x, y, rw, rh, p = R["corner"]
    dust(w, x - PAD, x + rw + PAD, y, y + 2.2 * p, p, (M.ID_CONC, M.ID_EDGE), 0.76, 1.05)
    for n in DOORS:
        x, y, rw, rh, p = R[n]
        gate = n in ("big", "mid")
        ids = (M.ID_DOOR, M.ID_EDGE, M.ID_RUBBER, M.ID_HANDLE)
        dust(w, x - PAD, x + rw + PAD, y, y + 2.2 * p, p, ids, 0.60 if gate else 0.50, 0.70 if gate else 0.45)
        if gate:                                # what lies on the joints between the panels
            w.add("D", x, x + rw, y, y + rh, lambda Y, X, nz: 0.10 * atlas.smoothstep(0.3, 1.5, nz("runs")), (M.ID_DOOR,))
        else:
            w.spot(x + 0.20 * p, y + 1.02 * p, 0.10 * p, (M.ID_DOOR,))
    for n in ("band", "strip", "vent", "cabinet", "reel"):  # a sill, a ledge
        x, y, rw, rh, p = R[n]
        w.coal(x - PAD, x + rw + PAD, y - PAD, y + rh, lambda Y, X, nz, y=y, p=p: 0.42 * np.exp(
            -np.clip(Y - y, 0.0, None) / (0.09 * p)) * (0.4 + 0.6 * nz("blotch")),
            (M.ID_EDGE, M.ID_CAB, M.ID_RUBBER), dark=0.10)
    x, y, rw, rh, p = R["post"]
    dust(w, x - PAD, x + rw + PAD, y, y + rh + PAD, p, (ID_SAFE, M.ID_STEEL), 0.80, 0.45)
    y0, y1 = ROOF_Y0, ROOF_Y0 + SLOPE * ROOF_P
    w.roof(0, ATLAS, y0, y1 - y0, SLOPE, (ID_SHEET,))
    w.coal(0, ATLAS, y0 - PAD, y1 + PAD, lambda Y, X, nz: 0.05 + 0.06 * nz("big")
           + 0.12 * np.exp(-np.clip(Y - y0, 0.0, None) / (0.5 * ROOF_P)) * nz("blotch"), (ID_SHEET,), dark=0.0)
    for n in ("verge", "eave", "raild"):
        x, y, rw, rh = PATCHES[n]
        w.coal(x - PAD, x + rw + PAD, y - PAD, y + rh + PAD, 0.12 if n != "raild" else 0.5, dark=0.0)
    for n, f in FLOORS.items():
        DF.weather(w, f, M.ID_FLOOR, bleed=PAD)
        x, y, rw, rh = f.rect
        w.coal(x - PAD, x + rw + PAD, y - PAD, y + rh + PAD, lambda Y, X, nz: 0.35 + 0.25 * nz("blotch"),
               (M.ID_FLOOR,), dark=0.25)


# ==================================================================== checks
def check_regions():
    rects = {k: v[:4] for k, v in R.items()}
    rects.update({"patch_" + k: r for k, r in PATCHES.items()})
    bad = atlas.region_problems(rects, ATLAS, bands_top=BANDS_TOP)
    if bad:
        raise ValueError("atlas layout: " + "; ".join(bad))


# ================================================================== painting
def paint(ss=atlas.SS):
    """Paint once: ids, shade, AO and height. Colour comes later, per variant."""
    check_regions()
    c = atlas.Canvas(ATLAS, ss, PPM)
    paint_wall(c)
    paint_roof(c)
    paint_corner(c)
    MK.section_door(c, R["big"], *BIG, panels=10, lights=(0.12, 0.31, 0.50, 0.69, 0.88), row=3)
    MK.section_door(c, R["mid"], *MID, panels=9, lights=(0.14, 0.38, 0.62, 0.86), row=3)
    MK.steel_door(c, R["entry"], CASE)
    MK.steel_door(c, R["exit"], CASE, light=False)
    MK.window(c, R["band"], CASE, 3)
    MK.window(c, R["strip"], CASE, 2)
    paint_vent(c)
    paint_cabinet(c)
    paint_reel(c)
    paint_post(c)
    for f in FLOORS.values():
        DF.paint(c, f, MK.ID_FLOOR, bleed=PAD)
    atlas.paint_patches(c, PATCHES, {n: PATCH_SPEC[n] for n in PATCHES})
    MK.grain(c)
    weather(c)
    c.pad()
    return c


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "export":
        for q in MK.export(ASSET, os.path.join(HERE, "export"), paint(), VARIANTS, SURFACE, FIXED, painted=PAINTED,
                           dusty=(MK.ID_WALL, MK.ID_DOOR, MK.ID_EDGE, MK.ID_STEEL, ID_SHEET)):
            print(q)
    else:
        print(__doc__)
