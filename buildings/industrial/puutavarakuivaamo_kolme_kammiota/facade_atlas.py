# SPDX-License-Identifier: GPL-3.0-or-later

"""Texture set of puutavarakuivaamo_kolme_kammiota, and the numbers its mesh
shares.

    python3 facade_atlas.py export

writes export/: an albedo per colour, and one ORM, normal map and emission
mask for all of them. build.py imports this module, so the layout and the
sizes of the openings are stated here once.

Build frame: x along the front from its left end, 0..15.2; y from the front
plane back, 0..17.2; z up. V runs up in every region.

The sheet: two bands the width of the atlas that wrap in U (the concrete
foot; the ribbed sheet, V the height), and over them single pictures: a whole
chamber front with its lifting door, the stickered loads, the canopy's slab
with its rails, windows, the sign and the roofs. The painters are
scripts/mill_kit.py's, as the whole mill's, and scripts/sawn_timber.py's.
"""

import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "scripts"))
import atlas  # noqa: E402
import door_floor as DF  # noqa: E402
import mill_kit as MK  # noqa: E402
import sawn_timber as ST  # noqa: E402
import weathering  # noqa: E402
from mill_kit import ATLAS, LIT_FACTOR, PAD, PPM, bled, size  # noqa: E402,F401

ASSET = "puutavarakuivaamo_kolme_kammiota"
DEFAULT_VARIANT = "red_sheet"
VARIANTS = MK.SAWMILL

# ================================================================= the kiln
CHAMBER = 5.0                                   # three abreast
Z_BASE, Z_TOP = 0.4, 8.0                        # the sheet's foot, the fan level's top
BAY_H = 5.9                                     # a chamber front's picture, up to the canopy's roof
DOOR = (4.6, 4.6)                               # the lifting panel
RAIL = (4.86, 5.10)                             # the lifting rail's foot and top
CASE = 0.08
ENTRY, ENTRY_D = (1.0, 2.1), 0.25
WIN, WIN2, WIN_D = (1.2, 1.2), (1.8, 1.2), 0.12
SIGN, FASCIA_H = (6.4, 0.95), 0.95
FASCIA = (15.2 - SIGN[0]) / 2.0                 # the fascia's length each side of the sign
LOAD = (4.3, 1.5, 3.36)                         # boards' length, the load's depth, three packages high
PACK = LOAD[2] / 3.0
SLAB_BAY = (5.2, 5.3)

# =================================================================== layout
SHEET_P, SLAB_P, ROOF_P = 40.0, 40.0, 20.0
CONC_Y0, SHEET_Y0 = 6.0, 44.0
SHEET_H = (Z_TOP - Z_BASE) * SHEET_P
_Y = SHEET_Y0 + SHEET_H + 8.0
_b = size(CHAMBER, BAY_H)
R, _TOP = MK.shelves([{"bay": _b}], _Y)
_e2, _x = 2 * CASE, 6.0 + _b[0] + 6.0
_r, _y = MK.shelves([
    {"load0": size(LOAD[0], LOAD[2]), "load1": size(LOAD[0], LOAD[2]), "loadend": size(LOAD[1], LOAD[2])},
    {"slab": size(*SLAB_BAY, SLAB_P), "win2": size(WIN2[0] + _e2, WIN2[1] + _e2),
     "win": size(WIN[0] + _e2, WIN[1] + _e2), "entry": size(ENTRY[0] + _e2, ENTRY[1] + CASE),
     "vent": size(0.64, 1.3), "fl_entry": size(ENTRY[0], ENTRY_D + DF.T)}], _Y, x=_x)
R.update(_r)
x_, y_ = R["win2"][:2]
R["louvre"] = (x_, y_ + R["win2"][3] + 8.0, 1.6 * PPM, 0.8 * PPM, PPM)      # over the wide window
_r, _TOP = MK.shelves([
    {"sign": size(*SIGN), "fascia": size(FASCIA, FASCIA_H), "loadtop": (4.3 * 32, 1.5 * 32, 32.0)},
    {"fan": size(14.6, 5.2, ROOF_P), "low": size(14.6, 2.8, ROOF_P), "canopy": size(15.2, 5.15, ROOF_P)}],
    max(_TOP, _y))
R.update(_r)
PATCHES = MK.patch_row(("edge", "wall", "dark", "steel", "steeld", "conc", "rail", "lamp", "reveal",
                        "soffit", "cab", "roof", "galv", "galvd", "bearer"), _TOP)
PIPE_STRIP = (_TOP + 28.0, _TOP + 38.0)         # the ladder's paint, full rows
FLOORS = {"entry": DF.Floor(R["fl_entry"][0], R["fl_entry"][1], ENTRY[0], ENTRY_D)}

ID_GALV = 57                                    # galvanised sheet: vents, canopy roof, chamber doors
SURFACE = {**ST.SURFACE, ID_GALV: (0.48, 0.45)}
FIXED = {**ST.FIXED, ID_GALV: (156, 160, 160)}


# ================================================================== painters
def paint_sheet(c):
    """The walls: ribbed sheet in 4 m panels over a drip."""
    y0, y1 = SHEET_Y0, SHEET_Y0 + SHEET_H
    MK.ribs(c, 0, ATLAS, y0 - PAD, y1 + PAD)
    for i in range(4):
        x = i * 256.0
        c.mul(x, x + 256, y0 - PAD, y1 + PAD, 1.0 + 0.06 * (float(atlas.hash_unit(31, i)) - 0.5))
    c.paint(0, ATLAS, y0 - PAD, y0 + 0.12 * SHEET_P, MK.ID_EDGE, 0.92, 0.9, height=0.05)
    c.mul(0, ATLAS, y0 + 0.12 * SHEET_P, y0 + 0.18 * SHEET_P, 0.86, ao=0.9)


def paint_bay(c):
    """A chamber's front from the slab to the canopy's roof: the concrete
    foot, sheet, a pale frame, the lifting panel with its stiffeners and
    seals, and over it the lifting rail with its two carriages."""
    r = R["bay"]
    x, y, w, h, p = r
    M = MK
    x0, x1, y0, y1 = bled(r)
    M.ribs(c, x0, x1, y0, y1, x)
    c.paint(x0, x1, y0, y + Z_BASE * p, M.ID_CONC, 0.95, 0.95, height=0.02)
    a, b, hi = x + (w - DOOR[0] * p) / 2, x + (w + DOOR[0] * p) / 2, y + DOOR[1] * p
    f = 0.12 * p
    c.paint(a - f, b + f, y0, hi + f, M.ID_EDGE, 0.96, 1.0, height=0.05)
    c.paint(a - 2, b + 2, y0, hi + 2, M.ID_RUBBER, 1.0, 0.8, height=0.05)
    c.paint(a, b, y0, hi, ID_GALV, 0.95, 1.0, height=0.09)
    for i in range(4):                          # its four sandwich panels side by side
        q0, q1 = a + i * (b - a) / 4, a + (i + 1) * (b - a) / 4
        c.mul(q0, q1, y0, hi, 1.0 + 0.10 * (float(atlas.hash_unit(5, i)) - 0.5))
        if i:
            c.paint(q0 - 0.9, q0 + 0.9, y0, hi, ID_GALV, 0.55, 0.7, height=0.08)
    for z in (0.10, 1.25, 2.40, 3.55, 4.42):    # stiffeners across
        c.mul(a, b, y + z * p - 3.0, y + z * p, 0.70, ao=0.75)
        c.paint(a + 3, b - 3, y + z * p, y + (z + 0.11) * p, ID_GALV, 1.06, 1.0, height=0.15)
    for q in (0.26, 0.74):                      # the lifting eyes and their posts
        m = a + q * (b - a)
        c.paint(m - 4, m + 4, y + 3.55 * p, hi + 0.30 * p, M.ID_STEEL, 0.9, 0.95, height=0.17)
    for z in (0.75, 2.0, 3.2):                  # clamps at the jambs
        for q in (a - 5, b - 3):
            c.paint(q, q + 8, y + z * p, y + (z + 0.16) * p, M.ID_STEEL, 0.75, 0.9, height=0.16)
    c.mul(x0, x1, y + RAIL[0] * p - 7, y + RAIL[0] * p, 0.62, ao=0.65)
    c.paint(x0, x1, y + RAIL[0] * p, y + RAIL[1] * p, M.ID_STEEL, 1.0, 1.0, height=0.16)
    c.mul(x0, x1, y + RAIL[1] * p - 2, y + RAIL[1] * p, 0.8)
    c.mul(x0, x1, y1 - 10, y1, 0.75, ao=0.65)   # under the roof


def paint_slab(c):
    """The canopy's floor, one chamber's width: a cast slab with two rails,
    worn between them, sawdust and bark in the corners."""
    r = R["slab"]
    x, y, w, h, p = r
    c.paint(*bled(r), MK.ID_CONC, 0.96, 1.0, height=0.0)
    for d in (-1.35, 1.35):
        q = x + w / 2 + d * p
        c.paint(q - 0.10 * p, q + 0.10 * p, y - PAD, y + h + PAD, MK.ID_CONC, 0.62, 0.75, height=-0.01)
        c.paint(q - 0.035 * p, q + 0.035 * p, y - PAD, y + h + PAD, MK.ID_STEEL, 0.95, 1.0, height=0.0)
    c.mul(x - PAD, x + w + PAD, y + h * 0.5 - 0.5, y + h * 0.5 + 0.5, 0.75)


def paint_loads(c):
    """Three packages of stickered boards on one another: two long sides, the
    ends, and the top layer."""
    for k, name in enumerate(("load0", "load1", "loadend")):
        x, y, w, _h, p = R[name]
        for i in range(3):
            q = (x, y + i * PACK * p, w, PACK * p, p)
            if name == "loadend":
                ST.ends(c, q, 11, 14, 0.024, 40 + i, foot=0.075, back=0.16)
            else:
                ST.edges(c, q, 14, 0.024, 10 * k + 7 * i + 3, stickers=0.58, foot=0.075)
    ST.top(c, R["loadtop"], 11, 23)


def paint_louvre(c, name, n, mid=MK.ID_EDGE):
    x, y, w, h, p = R[name]
    c.paint(*bled(R[name]), mid, 1.0, 1.0, height=0.03)
    f = 0.07 * p
    s = (h - 2 * f) / n
    for i in range(n):
        z = y + f + i * s
        c.paint(x + f, x + w - f, z, z + s, mid, 0.86, 0.9, height=0.0)
        c.paint(x + f, x + w - f, z, z + 0.45 * s, MK.ID_DARK, 1.3, 0.5, height=-0.03)


def paint_vent(c):
    """A vent's side: plain sheet, a flange, and a louvred head."""
    r = R["vent"]
    x, y, w, h, p = r
    c.paint(*bled(r), ID_GALV, 1.0, 1.0, height=0.0)
    c.paint(x - PAD, x + w + PAD, y - PAD, y + 0.10 * p, ID_GALV, 0.75, 0.8, height=0.02)
    c.mul(x - PAD, x + w + PAD, y + 0.62 * p, y + 0.64 * p, 0.6, ao=0.7)
    for i in range(4):
        z = y + (0.76 + 0.125 * i) * p
        c.paint(x + 4, x + w - 4, z, z + 0.07 * p, MK.ID_DARK, 1.2, 0.5, height=-0.03)


def paint_fascia(c):
    """The canopy's pale fascia: sheet lengths with a joint every 2.2 m, a
    folded edge at the top and a drip at the foot."""
    r = R["fascia"]
    x, y, w, h, p = r
    c.paint(*bled(r), MK.ID_EDGE, 1.0, 1.0, height=0.0)
    c.mul(x + w / 2 - 0.6, x + w / 2 + 0.6, y - PAD, y + h + PAD, 0.72, ao=0.8)
    for name in ("fascia", "sign"):
        x, y, w, h, p = R[name]
        for a, b, s in ((y - PAD, y + 3.0, 0.90), (y + 3.0, y + 4.0, 0.72), (y + h - 5.0, y + h - 4.0, 0.76)):
            c.mul(x - PAD, x + w + PAD, a, b, s, ao=0.9)


def paint_roofs(c):
    for name in ("fan", "low"):
        x, y, w, h, p = R[name]
        c.paint(*bled(R[name]), MK.ID_ROOF, 1.0, 1.0, height=0.0)
        for i in range(1, 15):
            c.mul(x + i * p - 0.4, x + i * p + 0.4, y - PAD, y + h + PAD, 0.84)
        for q in ((x - PAD, x + 4, y - PAD, y + h + PAD), (x + w - 4, x + w + PAD, y - PAD, y + h + PAD),
                  (x - PAD, x + w + PAD, y - PAD, y + 4), (x - PAD, x + w + PAD, y + h - 4, y + h + PAD)):
            c.mul(*q, 0.86, ao=0.75)            # under the parapet
    MK.ribs(c, *bled(R["canopy"]), R["canopy"][0], mid=ID_GALV)
    sy, sx, _Y1, X = c.field(*bled(R["canopy"]))        # its ribs at the roofs' density
    t = ((X - R["canopy"][0]) / (MK.RIB * ROOF_P)) % 1.0
    up = atlas.smoothstep(0.08, 0.25, t) * (1.0 - atlas.smoothstep(0.55, 0.72, t))
    c.shade[sy, sx], c.ao[sy, sx], c.height[sy, sx] = 0.80 + 0.12 * up, 0.86 + 0.14 * up, 0.03 * up


# ==================================================================== checks
def check_regions():
    rects = {k: v[:4] for k, v in R.items()}
    rects.update({"patch_" + k: r for k, r in PATCHES.items()})
    bad = atlas.region_problems(rects, ATLAS, bands_top=SHEET_Y0 + SHEET_H)
    if CONC_Y0 + Z_BASE * PPM + 6 > SHEET_Y0:
        bad.append("the bands crowd one another")
    if bad:
        raise ValueError("atlas layout: " + "; ".join(bad))


# =================================================================== weather
def weather(c):
    """A works in daily use: a wet foot, runs under the parapets and the
    fascia's edge, dust and tyre dirt at the chamber doors and on the slab."""
    M = MK
    w = weathering.Weather(c, clean=(M.ID_GLASS, M.ID_LAMP),
                           steel=(M.ID_STEEL, M.ID_RAIL, M.ID_HANDLE, ID_GALV))
    w.grime(0.05)
    w.fade((M.ID_WALL, M.ID_EDGE, M.ID_DOOR, M.ID_SIGN), 0.10, 0.02)
    w.wash((M.ID_WALL,), 0.014)
    w.plinth(0, ATLAS, CONC_Y0, CONC_Y0 + Z_BASE * PPM, (M.ID_CONC,))
    w.splash(0, ATLAS, SHEET_Y0, SHEET_Y0 + 1.6 * SHEET_P, (M.ID_WALL, M.ID_EDGE), 0.20, 0.4, 0.12, 0.6,
             ppm=SHEET_P)
    x, y, rw, rh, p = R["bay"]
    ids = (ID_GALV, M.ID_EDGE, M.ID_CONC, M.ID_WALL)
    w.splash(x - PAD, x + rw + PAD, y, y + 2.4 * p, ids, 0.34, 0.55, 0.2, 0.7)
    w.runs(x - PAD, x + rw + PAD, y, y + DOOR[1] * p, (ID_GALV,), 0.16, 90.0)
    w.runs(*bled(R["fascia"]), (M.ID_EDGE,), 0.10, 30.0)
    w.add("D", *bled(R["slab"]), lambda Y, X, nz: 0.10 + 0.20 * nz("blotch") + 0.10 * nz("speck"), (M.ID_CONC,))
    for n in ("fan", "low", "canopy"):
        w.add("D", *bled(R[n]), lambda Y, X, nz: 0.06 + 0.16 * nz("blotch") * nz("big"), (M.ID_ROOF, ID_GALV))
    w.add("D", *bled(R["vent"]), lambda Y, X, nz: 0.05 + 0.14 * nz("blotch"), (ID_GALV,))
    x, y, rw, rh, p = R["entry"]
    w.door(x, x + rw, y, y + rh, (M.ID_DOOR, M.ID_EDGE), ppm=p)
    for f in FLOORS.values():
        DF.weather(w, f, M.ID_FLOOR, bleed=PAD)


# ================================================================== painting
def paint(ss=atlas.SS):
    """Paint once: ids, shade, AO and height. Colour comes later, per variant."""
    check_regions()
    c = atlas.Canvas(ATLAS, ss, PPM)
    MK.concrete(c, CONC_Y0, Z_BASE * PPM, holes=(), joints=())
    paint_sheet(c)
    paint_bay(c)
    paint_slab(c)
    paint_loads(c)
    MK.steel_door(c, R["entry"], CASE)
    MK.window(c, R["win"], CASE, 1)
    MK.window(c, R["win2"], CASE, 2)
    paint_louvre(c, "louvre", 7)
    paint_vent(c)
    MK.sign(c, R["sign"], "KUIVAAMO", 0.70, 0.122, 0.11, rim=0)
    paint_fascia(c)
    paint_roofs(c)
    for f in FLOORS.values():
        DF.paint(c, f, MK.ID_FLOOR, bleed=PAD)
    spec = {**MK.PATCH_SPEC, "galv": (ID_GALV, 1.0, 1.0), "galvd": (ID_GALV, 0.66, 0.8),
            "bearer": (ST.ID_BEARER, 0.7, 0.8)}
    atlas.paint_patches(c, PATCHES, {n: spec[n] for n in PATCHES})
    c.paint(0, ATLAS, PIPE_STRIP[0] - 5, PIPE_STRIP[1] + 5, MK.ID_RAIL, 1.0, 1.0, height=0.0)
    MK.grain(c)
    weather(c)
    c.pad()
    return c


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "export":
        for q in MK.export(ASSET, os.path.join(HERE, "export"), paint(), VARIANTS, SURFACE, FIXED):
            print(q)
    else:
        check_regions()
        print(__doc__)
