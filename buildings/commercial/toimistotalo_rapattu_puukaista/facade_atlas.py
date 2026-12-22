# SPDX-License-Identifier: GPL-3.0-or-later

"""Texture set of toimistotalo_rapattu_puukaista, and the numbers its mesh shares.

    python3 facade_atlas.py export

writes export/: an albedo per colour, and one ORM, normal map and emission
mask for all of them. build.py imports this module, so the layout, the walls
and their openings are stated here once.

Build frame: x along the street front from its left end, 0..19.2; y from the
front wall back, 0..10.8; z up.

The sheet. Two full-width bands that wrap along U every 16 m: the wall from
the ground to the coping (a concrete foot and render, V the height from the
ground) and the roof felt. Then single pictures: the wood field, the windows
and doors, the sign on its own stretch of render, and flat patches. The
painters are scripts/mill_kit.py's where it has them.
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

ASSET = "toimistotalo_rapattu_puukaista"
DEFAULT_VARIANT = "warm_white"
DARK = {"edge": (60, 63, 66), "door": (74, 78, 81), "rail": (60, 63, 66), "sign": (60, 63, 66),
        "letter": (44, 47, 50), "clad": (139, 144, 149), "board": (133, 108, 78)}
VARIANTS = {"warm_white": {"wall": (226, 222, 212), **DARK},
            "light_grey": {"wall": (196, 198, 197), **DARK},
            "sand": {"wall": (208, 190, 156), **DARK}}
SURFACE = {MK.ID_WALL: (0.90, 0.0)}             # fine render
EMIT = {MK.ID_LETTER: (188, 210, 232)}          # the sign's letters: white under the warm lit factor

# ================================================================== the house
LX, LY = 19.2, 10.8                             # its walls
FLOOR2, H, COPING = 3.6, 7.8, 0.15              # the upper floor, the coping's top and height
TOP = H - COPING                                # where the render and the wood end
FOOT = 0.3                                      # the concrete foot
WOOD = (5.4, 9.0)                               # the entrance bay's field of boards, from and to
ENTRY, ENTRY_D = (3.2, 3.0), 1.2                # the recess, clear; the glazed screen fills its back
LEAF = (0.10, 1.10, 2.2)                        # the screen's leaf: from, to, head
EXIT = (1.0, 2.1)
REVEAL = 0.15
SPLIT = 0.62                                    # a window's mullion, as a share of its width

# picture -> its size; one number a further copy, whose room differs
SIZES = {"low": (1.8, 2.2), "high": (1.8, 1.9), "wide_low": (2.4, 2.2), "wide_high": (2.4, 1.9),
         "stair": (2.0, 3.2), "entry": ENTRY, "exit": EXIT}
SILL_LOW, SILL_HIGH, SILL_STAIR = 0.5, FLOOR2 + 0.7, 3.7
_BAYS = (1.8, 4.2, 10.2, 12.6, 15.0, 17.4)      # the front's window axes
_REAR = (2.1, 5.1, 8.1, 11.1, 17.1)             # the rear's, in x: a 3 m rhythm, the ladder in its gap
LADDER_X = 14.1


def _pair(s, k, low="low", high="high"):
    return [("%s%d" % (low, k % 3), s, SILL_LOW), ("%s%d" % (high, (k + 1) % 3), s, SILL_HIGH)]


# wall -> (its plan ends, the band's metre at its start, [(picture, s, z)]):
# walked anticlockwise, s from the first end; an opening is centred on s
WALLS = {
    "front": ((0.0, 0.0), (LX, 0.0), 0.0,
              [o for k, x in enumerate(_BAYS) for o in _pair(x, k)]
              + [("entry", 7.2, 0.0), ("stair", 7.2, SILL_STAIR)]),
    "right": ((LX, 0.0), (LX, LY), 3.2, [("wide_low", 3.2, SILL_LOW), ("wide_high", 3.2, SILL_HIGH)]),
    "rear": ((LX, LY), (0.0, LY), 5.3,
             [o for k, x in enumerate(_REAR) for o in _pair(LX - x, k + 1) if not (x == 11.1 and o[2] < 3)]
             + [("exit", LX - 11.1, 0.0)]),
    "left": ((0.0, LY), (0.0, 0.0), 8.6, [("wide_low", LY - 3.2, SILL_LOW), ("wide_high", LY - 3.2, SILL_HIGH)]),
}
TEXT, CAP, STROKE, TRACK = "ISÄNNÖINTI", 0.46, 0.072, 0.20
SIGN = (9.2, 3.08, 4.0, 0.84)                   # its stretch of render: x, z, width, height
SIGN_X, SIGN_Z = 9.34, 3.22                     # the first letter's axis, over the window's edge; the baseline


def picture(name):
    """A picture's name without its copy's number."""
    return name.rstrip("012")


# ==================================================================== layout
WALL_P, FELT_P, FELT_HALF, WOOD_P = 50.0, 32.0, 5.15, 36.0
WALL_Y0 = 6.0
FELT_Y0 = WALL_Y0 + np.ceil(TOP * WALL_P) + 9.0
BANDS_TOP = FELT_Y0 + FELT_HALF * FELT_P + 1.0
_A = np.ceil(BANDS_TOP + 8.0)                   # the lower shelf
_B = _A + np.ceil(TOP * WOOD_P) + 6.0           # the upper one
PLANT_P, SIGN_PAD = 46.0, 14.0                  # the sign's render runs on that many px round it
R = {"wood": (6.0, _A, (WOOD[1] - WOOD[0]) * PPM, TOP * WOOD_P, PPM),
     "entry": (243.0, _A, *size(*ENTRY)),
     "soffit": (243.0, _A + 198.0, *size(ENTRY[0], ENTRY_D)),
     "stair": (454.0, _A, *size(*SIZES["stair"])),
     "plant": (454.0, _A + 211.0, *size(2.4, 1.4, PLANT_P)),
     "wide_low": (588.0, _A, *size(*SIZES["wide_low"])),
     "wide_high": (588.0, _A + 147.0, *size(*SIZES["wide_high"])),
     "low0": (748.0, _A, *size(*SIZES["low"])), "high0": (748.0, _A + 147.0, *size(*SIZES["high"])),
     "low1": (870.0, _A, *size(*SIZES["low"])), "high1": (870.0, _A + 147.0, *size(*SIZES["high"])),
     "low2": (76.0, _B, *size(*SIZES["low"])), "high2": (198.0, _B, *size(*SIZES["high"])),
     "exit": (6.0, _B, *size(*EXIT)),
     "sign": (750.0, _B + SIGN_PAD, *size(*SIGN[2:])),
     "fl_entry": (320.0, _B, *size(ENTRY[0], ENTRY_D + DF.T)),
     "fl_exit": (320.0, _B + 86.0, *size(EXIT[0], REVEAL + DF.T))}
PATCHES = {n: (534.0 + 64 * (i % 3), _B + 44 * (i // 3), 54.0, 34.0)
           for i, n in enumerate(("edge", "under", "upstand", "conc", "clad", "cab", "lamp", "reveal"))}
PATCH_SPEC = {**MK.PATCH_SPEC, "reveal": (MK.ID_WALL, 0.93, 0.88), "under": (MK.ID_EDGE, 0.80, 0.75),
              "upstand": (MK.ID_ROOF, 0.92, 0.85)}
PIPE_STRIP = (_B + 150.0, _B + 158.0)           # the ladder, full rows
FLOORS = {"entry": DF.Floor(*R["fl_entry"][:2], ENTRY[0], ENTRY_D, tread=sum(LEAF[:2]) / 2),
          "exit": DF.Floor(*R["fl_exit"][:2], EXIT[0], REVEAL)}


def wall_uv(off):
    """The wall from the ground to the coping."""
    return lambda s, z: ((s + off) * PPM, WALL_Y0 + z * WALL_P)


def wood_uv(s, z):
    """The field of boards, *s* metres from its left edge."""
    return R["wood"][0] + s * PPM, R["wood"][1] + z * WOOD_P


# ================================================================== painters
def paint_wall(c):
    """A cast foot and the render over it, its edge a drip."""
    p, y0, y1 = WALL_P, WALL_Y0, WALL_Y0 + TOP * WALL_P
    k = y0 + FOOT * p
    c.paint(0, ATLAS, k, y1 + PAD, MK.ID_WALL, 1.0, 1.0, height=0.02)
    c.paint(0, ATLAS, y0 - PAD, k, MK.ID_CONC, 1.0, 1.0, height=0.0)
    c.mul(0, ATLAS, k - 1.6, k, 0.70, ao=0.70)
    c.mul(0, ATLAS, y1 - 3.0, y1 + PAD, 0.90, ao=0.80)


def paint_wood(c):
    """One field of upright boards from a low metal foot to the coping, a
    shadow gap where it meets the render."""
    x, y, w, h, _p = R["wood"]
    MK.boards(c, x, x + w, y - PAD, y + h + PAD, seed=57, width=0.12, element=1000, tone=0.17)
    c.paint(x - PAD, x + 1.4, y - PAD, y + h + PAD, MK.ID_EDGE, 0.75, 0.70, height=-0.01)
    c.paint(x + w - 1.4, x + w + PAD, y - PAD, y + h + PAD, MK.ID_EDGE, 0.75, 0.70, height=-0.01)
    c.paint(x - PAD, x + w + PAD, y - PAD, y + 0.06 * WOOD_P, MK.ID_EDGE, 1.0, 0.9, height=0.01)
    c.mul(x, x + w, y + h - 2.5, y + h + PAD, 0.80, ao=0.80)


def paint_soffit(c):
    """The recess's ceiling: the same boards, in the shade."""
    x, y, w, h, _p = R["soffit"]
    MK.boards(c, x, x + w, y - PAD, y + h + PAD, seed=58, width=0.12, element=1000, tone=0.12)
    c.paint(x - PAD, x, y - PAD, y + h + PAD, MK.ID_BOARD, 0.8, 0.8, height=0.0)
    c.paint(x + w, x + w + PAD, y - PAD, y + h + PAD, MK.ID_BOARD, 0.8, 0.8, height=0.0)
    c.mul(x - PAD, x + w + PAD, y - PAD, y + h + PAD, 0.86, ao=0.85)


def lights(c, r, panes, bar=0.0):
    """A picture all in the dark frame colour with *panes* of glass let into
    it, each (x0, x1, y0, y1) in metres from its lower-left corner."""
    x, y, _w, _h, p = r
    c.paint(*bled(r), MK.ID_DOOR, 1.0, 1.0, height=0.0)
    for a, b, lo, hi in panes:
        q = (x + a * p, x + b * p, y + lo * p, y + hi * p)
        c.mul(q[0] - 1.0, q[1] + 1.0, q[2] - 1.0, q[3] + 1.0, 0.62, ao=0.75)
        c.paint(*q, MK.ID_GLASS, 1.0, 0.95, height=-0.008)


def paint_window(c, name, frame=0.07, mullion=0.07, sash=0.015):
    """A wide fixed light and a narrow opening one, whose sash is a little
    heavier and stands a little proud."""
    r = R[name]
    w, h = r[2] / r[4], r[3] / r[4]
    m, f = SPLIT * w, frame
    a, b = m + mullion / 2 + sash, w - f - sash
    lights(c, r, [(f, m - mullion / 2, f, h - f), (a, b, f + sash, h - f - sash)])
    x, y, p = r[0], r[1], r[4]
    for q in (m + mullion / 2 - 0.012, w - f + 0.0):   # the sash's joints
        c.mul(x + q * p, x + q * p + 0.7, y + f * p, y + (h - f) * p, 0.6, ao=0.8)


def paint_entry(c):
    """The recess's glazed screen: the leaf at the left, a fixed light beside
    it, a transom line at the leaf's head and lights to the ceiling."""
    r = R["entry"]
    x, y, w, h, p = r
    W, HH = ENTRY
    l0, l1, head = LEAF
    lights(c, r, [(l0 + 0.10, l1 - 0.10, 0.22, head - 0.10), (l1 + 0.10, W - 0.08, 0.10, head),
                  (l0, l1, head + 0.10, HH - 0.08), (l1 + 0.10, W - 0.08, head + 0.10, HH - 0.08)])
    for q in (l0, l1):                          # the leaf's joints, its kick plate and its pull
        c.paint(x + q * p - 0.7, x + q * p + 0.7, y - PAD, y + head * p, MK.ID_DOOR, 0.45, 0.6, height=-0.01)
    c.paint(x + l0 * p, x + l1 * p, y + head * p - 0.7, y + head * p + 0.7, MK.ID_DOOR, 0.45, 0.6, height=-0.01)
    c.paint(x + l0 * p + 3, x + l1 * p - 3, y + 2, y + 0.18 * p, MK.ID_HANDLE, 0.8, 1.0, height=0.003)
    a = x + l1 * p
    c.paint(a - 5.6, a - 3.0, y + 0.75 * p, y + 1.55 * p, MK.ID_HANDLE, 1.1, 1.0, height=0.05)


def paint_plant(c):
    """Half the plant box's length: a louvre in smooth grey sheet."""
    x, y, w, h, p = R["plant"]
    c.paint(*bled(R["plant"]), MK.ID_CLAD, 1.0, 1.0, height=0.0)
    for q in (x - PAD, x + w - 0.5):
        c.mul(q, q + PAD + 0.5, y - PAD, y + h + PAD, 0.70, ao=0.8)
    a, b, lo, hi = x + 0.30 * p, x + w - 0.30 * p, y + 0.62 * p, y + h - 0.16 * p
    c.paint(a - 1.2, b + 1.2, lo - 1.2, hi + 1.2, MK.ID_CLAD, 0.86, 1.0, height=0.01)
    c.paint(a, b, lo, hi, MK.ID_DARK, 1.3, 0.6, height=-0.02)
    for i in range(6):
        z = lo + (i + 0.35) * (hi - lo) / 6
        c.paint(a, b, z, z + 2.9, MK.ID_CLAD, 0.74, 0.8, height=0.0)


def paint_sign(c):
    """The word's letters standing on the render: its stretch of the band is
    copied first, weather and all, so that no edge shows round it. After
    weathering and grain."""
    r = R["sign"]
    x, y, w, h, p = r
    band = wall_uv(WALLS["front"][2])
    e, m = SIGN_PAD, SIGN_PAD / p               # with a wide border, so that coarse mips show no frame
    MK.picture(c, (x - e, y - e, w + 2 * e, h + 2 * e, p),
               [((0.0, SIGN[2] + 2 * m, 0.0, SIGN[3] + 2 * m), lambda s, z: band(s + SIGN[0] - m, z + SIGN[1] - m))])
    at = (x + (SIGN_X - SIGN[0]) * p, y + (SIGN_Z - SIGN[1]) * p)
    lettering.text(c, TEXT, at[0] + 0.5, at[1] - 1.4, CAP * p, (STROKE + 0.012) * p, MK.ID_WALL, TRACK - 0.026,
                   shade=0.86, ao=0.80)         # the shade they keep on the wall under them
    lettering.text(c, TEXT, *at, CAP * p, STROKE * p, MK.ID_LETTER, TRACK, shade=1.0, ao=1.0, height=0.04)


# ==================================================================== checks
def check_regions():
    rects = {k: v[:4] for k, v in R.items()}
    x, y, w, h = rects["sign"]
    rects["sign"] = (x - SIGN_PAD, y - SIGN_PAD, w + 2 * SIGN_PAD, h + 2 * SIGN_PAD)
    rects.update({"patch_" + k: r for k, r in PATCHES.items()})
    bad = atlas.region_problems(rects, ATLAS, bands_top=BANDS_TOP)
    if PIPE_STRIP[1] + 4 > ATLAS or PIPE_STRIP[0] - 3 < max(y + h for _x, y, _w, h in rects.values()) + PAD:
        bad.append("the ladder's strip does not fit: %.0f to %.0f" % PIPE_STRIP)
    end = SIGN_X + STROKE / 2 + lettering.text_width(TEXT, CAP, TRACK, STROKE)
    if end > SIGN[0] + SIGN[2] - 0.05 or SIGN_Z + 1.24 * CAP + STROKE > SIGN[1] + SIGN[3]:
        bad.append("the sign's word, to x %.2f, leaves its region" % end)
    if bad:
        raise ValueError("atlas layout: " + "; ".join(bad))


# =================================================================== weather
def weather(c):
    """A splashed foot, thin runs under the coping, the render and the boards
    unevenly dulled; the glass, the letters and the lamps clean."""
    M, w = MK, weathering.Weather(c, clean=(MK.ID_GLASS, MK.ID_LAMP, MK.ID_LETTER),
                                  steel=(MK.ID_RAIL, MK.ID_HANDLE, MK.ID_CLAD, MK.ID_STEEL))
    w.grime(0.04)
    w.fade((M.ID_EDGE, M.ID_DOOR, M.ID_CLAD), 0.06, 0.01)
    w.fade((M.ID_BOARD,), 0.16, 0.10)               # the oil wearing off, unevenly
    w.add("D", 0, ATLAS, 0, ATLAS, lambda Y, X, nz: 0.05 * nz("big") + 0.03 * nz("blotch"), (M.ID_WALL,))
    p, y0, y1 = WALL_P, WALL_Y0, WALL_Y0 + TOP * WALL_P
    w.plinth(0, ATLAS, y0, y0 + FOOT * p, (M.ID_CONC,), ppm=p)
    w.splash(0, ATLAS, y0 + FOOT * p, y0 + 1.5 * p, (M.ID_WALL,), 0.16, 0.28, 0.10, 0.4, ppm=p)
    w.wash((M.ID_WALL, M.ID_BOARD), 0.012)
    w.runs(0, ATLAS, y0, y1 + PAD, (M.ID_WALL,), 0.12, 34.0)
    x, y, rw, rh, _p = R["wood"]
    w.splash(x, x + rw, y, y + 1.4 * WOOD_P, (M.ID_BOARD,), 0.18, 0.35, 0.10, 0.4, ppm=WOOD_P)
    w.runs(x, x + rw, y, y + rh + PAD, (M.ID_BOARD,), 0.14, 30.0)
    for n in ("entry", "exit"):
        x, y, rw, rh, p = R[n]
        w.door(x, x + rw, y, y + rh, (M.ID_DOOR, M.ID_HANDLE), ppm=p)
    for f in FLOORS.values():
        DF.weather(w, f, M.ID_FLOOR, bleed=PAD)


# ================================================================== painting
def paint(ss=atlas.SS):
    """Paint once: ids, shade, AO and height. Colour comes later, per variant."""
    check_regions()
    c = atlas.Canvas(ATLAS, ss, PPM)
    paint_wall(c)
    MK.felt(c, FELT_Y0, FELT_HALF * FELT_P)
    paint_wood(c)
    paint_soffit(c)
    for n in R:
        if picture(n) in ("low", "high", "wide_low", "wide_high", "stair"):
            paint_window(c, n)
    paint_entry(c)
    MK.steel_door(c, R["exit"], 0.0)
    paint_plant(c)
    for f in FLOORS.values():
        DF.paint(c, f, MK.ID_FLOOR, bleed=PAD)
    atlas.paint_patches(c, PATCHES, {n: PATCH_SPEC[n] for n in PATCHES})
    c.paint(0, ATLAS, PIPE_STRIP[0] - 3, PIPE_STRIP[1] + 4, MK.ID_RAIL, 1.0, 1.0, height=0.0)
    MK.grain(c)
    fine = c.mid == MK.ID_WALL                  # the render's own fine grain
    pores = atlas.noise(c, 71, 0.6)[fine]
    c.shade[fine] *= 1.0 + 0.022 * pores
    c.height[fine] += 0.0004 * pores
    weather(c)
    paint_sign(c)
    c.pad()
    return c


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "export":
        for q in MK.export(ASSET, os.path.join(HERE, "export"), paint(), VARIANTS, SURFACE,
                           dusty=(MK.ID_BOARD, MK.ID_DOOR, MK.ID_EDGE, MK.ID_CLAD), emit=EMIT):
            print(q)
    else:
        print(__doc__)
