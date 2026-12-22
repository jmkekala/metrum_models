# SPDX-License-Identifier: GPL-3.0-or-later

"""Texture set of puhdistamon_konttori, and the numbers its mesh shares.

    python3 facade_atlas.py export

writes export/: an albedo per colour, and one ORM, normal map and emission
mask for all of them. build.py imports this module, so the layout, the walls
and their openings are stated here once.

Build frame: x along the street front from its left end, 0..16; y from the
canopy's edge back, 0..9; z up.

The sheet. Two full-width bands that wrap along U every 16 m: the whole wall
(a concrete foot and two lifts of boards, V the height from the ground) and
the roof felt. Then single pictures, the control room's two faces among them,
and flat patches. The painters are scripts/mill_kit.py's where the set shares
them.
"""

import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "scripts"))
import atlas  # noqa: E402
import door_floor as DF  # noqa: E402
import lettering  # noqa: E402
import mill_kit as MK  # noqa: E402
import weathering  # noqa: E402
from mill_kit import ATLAS, LIT_FACTOR, PAD, PPM, bled, size  # noqa: E402,F401

ASSET = "puhdistamon_konttori"
DEFAULT_VARIANT = "greyed_pine"
VARIANTS = dict(MK.WATER)
EMIT = {MK.ID_LETTER: (176, 208, 232)}          # the sign's letters, a cool white

# ================================================================== the house
EDGE = 0.06                                     # the coping stands out this far all round
X0, XR = EDGE, EDGE + 15.125                    # its left and right walls
YF, YR = 0.90, 8.75                             # its front and rear walls
H, COPING, FLOOR2 = 7.0, 0.20, 3.2
Z1 = H - COPING                                 # the walls' top
FOOT = 0.45                                     # the concrete foot
# the control room, a box standing out over the front right corner
BX, XB = 9.30, 16.0 - EDGE                      # its left and right faces
BY, YB = 0.25, 4.45                             # its front and rear faces
ZB = 3.30                                       # its underside, where the boards' lifts meet too
GLASS_Z = (3.85, 5.95)                          # its glass, round the corner
GLASS_A, GLASS_D = 0.36, 0.18                   # from its ends, and back from its faces

CASE = 0.08
ENTRY, ENTRY_D, ENTRY_CASE = (2.6, 2.5), 1.1, 0.10   # the glazed screen, back in its porch
LEAF = (0.90, 1.95, 2.1)                        # its leaf: from, to, head
EXIT, EXIT_D = (1.0, 2.1), 0.20
WIN_D = 0.20
SIZES = {"entry": ENTRY, "exit": EXIT, "band": (8.0, 1.4), "band4": (4.0, 1.4), "wina": (2.0, 1.4),
         "winb": (2.0, 1.4), "stair": (1.2, 3.4)}
DEPTH = {"entry": ENTRY_D, "exit": EXIT_D}      # the others WIN_D
CASES = {"entry": ENTRY_CASE}
DOORS = ("entry", "exit")
SILL, SILL2 = 0.9, FLOOR2 + 0.9

# wall -> (its plan ends, the boards' metre at its start, [(picture, s, z)]):
# walked anticlockwise, s from the first end; an opening is centred on s
WALLS = {
    "front": ((X0, YF), (XR, YF), 0.0, [("entry", 6.94, 0.0), ("band4", 2.70, SILL), ("band4", 12.425, SILL),
                                         ("band", 4.70, SILL2)]),
    "right": ((XR, YF), (XR, YR), 15.125, [("band4", 4.70, SILL), ("wina", 5.70, SILL2)]),
    "rear": ((XR, YR), (X0, YR), 7.0, [("wina", 2.3, SILL), ("winb", 2.3, SILL2), ("exit", 6.7, 0.0),
                                        ("stair", 8.6, 1.5), ("winb", 12.4, SILL), ("wina", 12.4, SILL2)]),
    "left": ((X0, YR), (X0, YF), 6.125, [("wina", 3.925, SILL), ("winb", 3.925, SILL2)]),
}
TEXT, CAP, WEIGHT, TRACK = "PUHDISTAMO", 0.42, 0.07, 0.34

# ==================================================================== layout
WALL_P, FELT_U, FELT_P = 58.0, 20.0, 9.0
WALL_Y0 = 6.0                                   # 0 .. Z1
FELT_Y0, FELT_H = WALL_Y0 + np.ceil(Z1 * WALL_P) + 9.0, 8.6
BANDS_TOP = FELT_Y0 + FELT_H * FELT_P + 1.0
_Y = np.ceil(BANDS_TOP + 8.0)
BOX_H = Z1 - ZB
R, _y1 = MK.shelves([
    {"boxf": size(XB - BX, BOX_H), "boxs": size(YB - BY, BOX_H),
     "stair": size(SIZES["stair"][0] + 2 * CASE, SIZES["stair"][1] + 2 * CASE),
     "entry": size(ENTRY[0] + 2 * ENTRY_CASE, ENTRY[1] + ENTRY_CASE)},
    {"band": size(8.0 + 2 * CASE, 1.4 + 2 * CASE), "wina": size(2.0 + 2 * CASE, 1.4 + 2 * CASE),
     "winb": size(2.0 + 2 * CASE, 1.4 + 2 * CASE), "exit": size(EXIT[0] + 2 * CASE, EXIT[1] + CASE),
     "plant": size(2.0, 1.25, 36.0)},
    {"fl_entry": size(ENTRY[0], ENTRY_D + DF.T), "band4": size(4.0 + 2 * CASE, 1.4 + 2 * CASE)}], _Y)
R["fl_exit"] = (R["wina"][0], R["wina"][1] + 110.0, *size(EXIT[0], EXIT_D + DF.T))
_r3 = R["band4"][1]
# the trim's, the box's and the soffits' patches are large: they keep their tone on coarse mips
PATCHES = {n: (454.0 + 72 * i, _r3, 62.0, 44.0) for i, n in enumerate(("edge", "reveal", "soffit", "clad", "board"))}
PATCHES.update(MK.patch_row(("door", "dark", "steel", "steeld", "rail", "conc", "conct", "lamp"), _r3 + 54.0, x=454))
PATCHES.update(MK.patch_row(("cab", "roof", "cladd"), _r3 + 54.0, x=454 + 22 * 8))
PIPE_STRIP = (_y1 + 4.0, _y1 + 12.0)            # the ladder, full rows
FLOORS = {n: DF.Floor(R["fl_" + n][0], R["fl_" + n][1], SIZES[n][0], DEPTH[n],
                      **({"tread": sum(LEAF[:2]) / 2} if n == "entry" else {})) for n in DOORS}


def wall_uv(off):
    """The whole wall, from the ground to the coping."""
    return lambda s, z: ((s + off) * PPM, WALL_Y0 + z * WALL_P)


# ================================================================== painters
def paint_wall(c):
    """A cast foot, the boards standing proud of it over a dark drip, in two
    lifts with a flashing between them; their tops in the coping's shade."""
    p, y0, y1, ym = WALL_P, WALL_Y0, WALL_Y0 + Z1 * WALL_P, WALL_Y0 + ZB * WALL_P
    k = y0 + FOOT * p
    MK.boards(c, 0, ATLAS, k, ym, seed=83)
    MK.boards(c, 0, ATLAS, ym, y1 + PAD, seed=97)
    c.lift(0, ATLAS, k, y1 + PAD, 0.05)
    c.paint(0, ATLAS, y0 - PAD, k, MK.ID_CONC, 1.0, 1.0, height=0.0)
    for i in range(4):
        x = i * 256.0
        c.mul(x, x + 256, y0 - PAD, k, 1.0 + 0.09 * (float(atlas.hash_unit(6, i)) - 0.5))
        c.mul(x, x + 1.2, y0 - PAD, k, 0.68, ao=0.75)
    c.mul(0, ATLAS, k - 3.0, k, 0.62, ao=0.65)
    c.mul(0, ATLAS, k, k + 1.0, 0.80, ao=0.9)
    c.paint(0, ATLAS, ym - 1.6, ym + 1.6, MK.ID_EDGE, 1.0, 1.0, height=0.06)
    c.mul(0, ATLAS, ym - 3.4, ym - 1.6, 0.72, ao=0.8)
    c.mul(0, ATLAS, y1 - 3.0, y1 + PAD, 0.74, ao=0.8)


def frames(c, x0, x1, y0, y1, n, group, bar=4.5, post=8.0, thin=3.2):
    """*n* lights in dark frames, a thin mullion between them and a wide post
    after every *group*, wide enough for glazing.py to light what lies
    between two posts as one room."""
    c.paint(x0, x1, y0, y1, MK.ID_DOOR, 1.0, 1.0, height=0.02)
    s = (x1 - x0) / n
    for i in range(n):
        a = x0 + i * s + (post if i % group == 0 else thin) / 2
        b = x0 + (i + 1) * s - (post if (i + 1) % group == 0 else thin) / 2
        c.mul(a - 1.0, b + 1.0, y0 + bar - 1.0, y1 - bar + 1.0, 0.66, ao=0.75)
        c.paint(a, b, y0 + bar, y1 - bar, MK.ID_GLASS, 1.0, 0.95, height=0.0)


def paint_windows(c):
    """The two bands, a room every 2 m, and the ordinary windows, two lights
    each: all in one casing and one frame."""
    for name, n, group in (("band", 8, 2), ("band4", 4, 2), ("wina", 2, 2), ("winb", 2, 2)):
        a, b, lo, hi = MK.casing(c, R[name], CASE)
        frames(c, a, b, lo, hi, n, group)


def paint_stair(c):
    """The stair's tall window: a transom at the upper floor and one a leaf's
    height over the lower landing."""
    a, b, lo, hi = MK.casing(c, R["stair"], CASE)
    c.paint(a, b, lo, hi, MK.ID_DOOR, 1.0, 1.0, height=0.02)
    q = [lo, lo + 1.15 * PPM, lo + 2.30 * PPM, hi]
    for y0, y1 in zip(q, q[1:]):
        y0, y1 = y0 + (4.5 if y0 == lo else 1.6), y1 - (4.5 if y1 == hi else 1.6)
        c.mul(a + 3.5, b - 3.5, y0 - 1, y1 + 1, 0.66, ao=0.75)
        c.paint(a + 4.5, b - 4.5, y0, y1, MK.ID_GLASS, 1.0, 0.95, height=0.0)


def paint_box(c, name):
    """A face of the control room: smooth sheet with a joint under every
    mullion, and its glass running out to the corner they share."""
    x, y, w, h, p = R[name]
    front = name == "boxf"
    c.paint(*bled(R[name]), MK.ID_CLAD, 1.0, 1.0, height=0.0)
    g0, g1 = y + (GLASS_Z[0] - ZB) * p, y + (GLASS_Z[1] - ZB) * p
    a, b = (x + GLASS_A * p, x + w) if front else (x, x + w - GLASS_A * p)
    n = 5 if front else 3
    e = 0.07 * p
    out = (a - e, x + w + PAD) if front else (x - PAD, b + e)
    c.mul(out[0] - 1.5, out[1] + 1.5, g0 - e - 2.0, g1 + e + 1.5, 0.80, ao=0.85)
    c.paint(*out, g0 - e, g1 + e, MK.ID_EDGE, 1.0, 1.0, height=0.025)
    for i in range(0 if front else 1, n + (0 if front else 1)):
        q = a + i * (b - a) / n                 # the sheets' joints, under the glass; over it on the side only
        for lo, hi in ((y - PAD, g0 - e),) + (() if front else ((g1 + e, y + h + PAD),)):
            c.paint(q - 0.6, q + 0.6, lo, hi, shade=0.62, ao=0.75, height=-0.012)
    c.mul(x - PAD, x + w + PAD, y - PAD, y + 2.0, 0.80, ao=0.85)
    c.mul(x - PAD, x + w + PAD, y + h - 2.5, y + h + PAD, 0.76, ao=0.8)
    frames(c, a, b, g0, g1, n, n, post=9.0, thin=4.0)
    c.paint(*((b - 1, b + PAD) if front else (a - PAD, a + 1)), g0 - 1, g1 + 1, MK.ID_DOOR, 1.0, 1.0, height=0.02)
    if front:
        lettering.centred_text(c, TEXT, (x, g1 + e, w, y + h - g1 - e), CAP * p, WEIGHT * p, MK.ID_LETTER, TRACK,
                               height=0.03)


def paint_entry(c):
    """The porch's glazed screen: a leaf between fixed lights, a transom line
    over it at the leaf's head, lights to the porch's ceiling above."""
    G, F = MK.ID_GLASS, MK.ID_DOOR
    a, b, lo, hi = MK.casing(c, R["entry"], ENTRY_CASE, foot=True)
    p = R["entry"][4]
    c.paint(a, b, lo - PAD, hi, F, 1.0, 1.0, height=0.02)
    l0, l1, head = a + LEAF[0] * p, a + LEAF[1] * p, lo + LEAF[2] * p
    for x0, x1 in ((a, l0), (l1, b)):
        c.paint(x0 + 3, x1 - 3, lo + 7, head - 2.5, G, 1.0, 0.92, height=0.0)
    for x0, x1 in ((a, l0), (l0, l1), (l1, b)):
        c.paint(x0 + 3, x1 - 3, head + 3.5, hi - 4, G, 1.0, 0.90, height=0.0)
    for q in ((l0 - 0.8, l0 + 0.8), (l1 - 0.8, l1 + 0.8)):  # the leaf's joints, its frame and its pull
        c.paint(*q, lo, head, F, 0.45, 0.6, height=0.0)
    c.paint(l0, l1, head - 0.8, head + 0.8, F, 0.45, 0.6, height=0.0)
    c.paint(l0 + 8, l1 - 8, lo + 15, head - 8, G, 1.0, 0.92, height=0.0)
    c.paint(l0 + 3, l1 - 3, lo + 2, lo + 12, MK.ID_HANDLE, 0.8, 1.0, height=0.022)
    c.paint(l1 - 6.5, l1 - 3.5, lo + 0.7 * p, lo + 1.5 * p, MK.ID_HANDLE, 1.1, 1.0, height=0.05)


def paint_plant(c):
    """Two metres of the plant box: louvres between posts, over a skirt."""
    x, y, w, h, p = R["plant"]
    c.paint(*bled(R["plant"]), MK.ID_CLAD, 1.0, 1.0, height=0.0)
    a, b, lo, hi = x + 2.0, x + w - 2.0, y + 0.25 * p, y + h - 0.10 * p
    c.paint(a, b, lo, hi, MK.ID_DARK, 1.2, 0.6, height=-0.03)
    for i in range(7):
        z = lo + (i + 0.3) * (hi - lo) / 7
        c.paint(a, b, z, z + 2.9, MK.ID_CLAD, 0.82, 0.8, height=0.0)
    for q in (x - PAD, x + w - 0.6):
        c.mul(q, q + PAD + 0.6, y - PAD, lo, 0.72, ao=0.8)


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
    """A splashed foot, runs under the flashing and the coping, the boards
    unevenly greyed; the glass, the sign's letters and the lamps clean."""
    M, w = MK, weathering.Weather(c, clean=(MK.ID_GLASS, MK.ID_LAMP, MK.ID_LETTER),
                                  steel=(MK.ID_STEEL, MK.ID_RAIL, MK.ID_HANDLE, MK.ID_CLAD))
    p, y0, ym, y1 = WALL_P, WALL_Y0, WALL_Y0 + ZB * WALL_P, WALL_Y0 + Z1 * WALL_P
    w.grime(0.05)
    w.fade((M.ID_WALL, M.ID_EDGE, M.ID_DOOR, M.ID_CLAD), 0.08, 0.02)
    w.fade((M.ID_BOARD,), 0.16, 0.30)               # silvered by the weather, unevenly
    w.plinth(0, ATLAS, y0, y0 + FOOT * p, (M.ID_CONC,), ppm=p)
    w.splash(0, ATLAS, y0 + FOOT * p, y0 + 1.4 * p, (M.ID_BOARD,), 0.12, 0.3, 0.10, 0.4, ppm=p)
    w.wash((M.ID_BOARD,), 0.020)
    w.runs(0, ATLAS, y0, ym, (M.ID_BOARD,), 0.10, 40.0)
    w.runs(0, ATLAS, ym, y1 + PAD, (M.ID_BOARD,), 0.13, 60.0)
    for n in DOORS:
        x, y, rw, rh, q = R[n]
        w.door(x, x + rw, y, y + rh, (M.ID_DOOR, M.ID_EDGE), ppm=q)
    for f in FLOORS.values():
        DF.weather(w, f, M.ID_FLOOR, bleed=PAD)


# ================================================================== painting
def paint(ss=atlas.SS):
    """Paint once: ids, shade, AO and height. Colour comes later, per variant."""
    check_regions()
    c = atlas.Canvas(ATLAS, ss, PPM)
    paint_wall(c)
    MK.felt(c, FELT_Y0, FELT_H * FELT_P)
    paint_box(c, "boxf")
    paint_box(c, "boxs")
    paint_windows(c)
    paint_stair(c)
    paint_entry(c)
    MK.steel_door(c, R["exit"], CASE)
    paint_plant(c)
    for f in FLOORS.values():
        DF.paint(c, f, MK.ID_FLOOR, bleed=PAD)
    atlas.paint_patches(c, PATCHES, {n: MK.PATCH_SPEC[n] for n in PATCHES})
    c.paint(0, ATLAS, PIPE_STRIP[0] - 3, PIPE_STRIP[1] + 4, MK.ID_RAIL, 1.0, 1.0, height=0.0)
    MK.grain(c)
    weather(c)
    c.pad()
    return c


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "export":
        for q in MK.export(ASSET, os.path.join(HERE, "export"), paint(), VARIANTS,
                           dusty=(MK.ID_BOARD, MK.ID_DOOR, MK.ID_EDGE, MK.ID_STEEL, MK.ID_CLAD), emit=EMIT):
            print(q)
    else:
        print(__doc__)
