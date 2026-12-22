# SPDX-License-Identifier: GPL-3.0-or-later

"""Texture set of paperitehdas_tiili_pelti, and the numbers its mesh shares.

    python3 facade_atlas.py export

writes export/: an albedo per colour, and one ORM, normal map and emission
mask for all of them. build.py imports this module, so the layout, the five
houses' sizes and their openings are stated here once.

Build frame: x along the street front from its left end, y back from the
street, z up; the mill stands within 1..59 by 12.2..39.

The sheet. Six full-width bands that wrap along U: brick on a cast plinth (V
the height from the ground), profiled sheet between two flashings, the band
of louvres and windows (three bays of 6 m), roof felt, the office's ribbon of
windows (eight panes of 2 m) and the silver ducts (half their girth). Then a
shelf of pictures (doors, sign, silo) with the flat patches, and one of the
farthest tier's three whole fronts, the louvre, the tower's side and the
floor slabs. Brick is scripts/brickwork.py's; the painters that suit the mill
are scripts/mill_kit.py's.
"""

import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "scripts"))
import atlas  # noqa: E402
import brickwork  # noqa: E402
import door_floor as DF  # noqa: E402
import mill_kit as MK  # noqa: E402
import weathering  # noqa: E402
from mill_kit import ATLAS, LIT_FACTOR, PAD, PPM, bled, size  # noqa: E402,F401

ASSET = "paperitehdas_tiili_pelti"
DEFAULT_VARIANT = "yellow_brick"
ID_BRICK, ID_BRICK2, ID_MORTAR, ID_PALE, ID_SILO = range(1, 6)      # mill_kit's own start at 40
SILVER, LIGHT, DARK = (186, 190, 192), (222, 220, 212), (50, 49, 47)
# brick, its darker sixth, mortar; the sheet, its flashings, the leaves; the sign's letters
VARIANTS = {
    "yellow_brick": {"brick": (181, 153, 110), "brick2": (157, 127, 87), "mortar": (160, 150, 132),
                     "wall": (82, 65, 54), "edge": (62, 50, 43), "door": (96, 80, 68), "letter": LIGHT},
    "red_brick": {"brick": (128, 67, 52), "brick2": (102, 53, 43), "mortar": (146, 136, 124),
                  "wall": (86, 96, 106), "edge": (56, 64, 72), "door": (74, 84, 94), "letter": LIGHT},
    "brown_brick": {"brick": (104, 74, 58), "brick2": (80, 57, 46), "mortar": (132, 122, 110),
                    "wall": (172, 174, 170), "edge": (86, 89, 90), "door": (118, 122, 122), "letter": DARK},
    "grey_brick": {"brick": (163, 159, 150), "brick2": (143, 139, 130), "mortar": (142, 138, 130),
                   "wall": (55, 70, 60), "edge": (40, 51, 44), "door": (70, 86, 76), "letter": LIGHT},
}
for _p in VARIANTS.values():
    _p.update(sign=_p["wall"], rail=SILVER, clad=SILVER)
FIXED = {ID_PALE: (196, 197, 190), ID_SILO: (204, 202, 194)}
SURFACE = {ID_BRICK: (0.86, 0.0), ID_BRICK2: (0.84, 0.0), ID_MORTAR: (0.92, 0.0), ID_PALE: (0.50, 0.0),
           ID_SILO: (0.48, 0.0), MK.ID_CLAD: (0.40, 0.35)}
EMIT = {MK.ID_LETTER: (232, 224, 200)}          # the sign's letters, lit from within
HALL_GLOW = 0.42                                # the machine hall's windows, beside the office's

# ============================================================ the five houses
# plan (x0, x1, y0, y1) and the top of the parapet
HALL, H_HALL = (1.0, 43.0, 22.2, 38.2), 13.0
WET, H_WET = (11.0, 21.0, 15.0, 28.2), 15.5     # its rear 6 m stand on the hall's roof
BOILER, H_BOILER = (1.0, 10.0, 13.0, 22.2), 8.5
OFFICE, H_OFFICE = (22.0, 42.0, 16.5, 22.2), 7.0
STORE, H_STORE = (43.0, 59.0, 18.6, 38.2), 8.0
Z_BRICK = 5.0                                   # the brick storey
PLINTH, FOOT = 0.625, 1.2                       # its cast plinth, eight courses; the store's concrete foot
BAND, BAY, PIER = (7.5, 10.0), 6.0, 0.6         # the hall's band of louvres and windows
MODULE = (BAY - PIER) / 4
BAR = 0.04                                      # what a part bay still shows of the next module: its pale frame
Z_WET = 10.25                                   # the lap in the wet end's sheet
Z_OFFICE = 46 * brickwork.COURSE                # where the brick band starts again, on a course
COPING = 0.25

DOCK, DOCK_D, DOCK_Z = (2.6, 2.8), 0.15, 1.2
ENTRY, ENTRY_D = (1.8, 2.1), 0.25
EXIT, EXIT_D = (1.0, 2.1), 0.20
VENT, VENT_D = (5.0, 2.2), 0.15
CASE = 0.08
DOCKS, STEP_DOOR = (4.0, 12.0), 6.9             # along the store's front, from its left end
UPPER, LOWER = (1.0, 19.0), (7.0, 19.0)         # the office's ribbons: along, whole panes of 2 m
PANE, RIBBON_H, SILLS = 2.0, 1.4, (0.9, 4.2)
SHELTER = (1.75, 0.38, 0.5, 4.5)                # half width, a cushion's, how far out, top
STAIR = (STEP_DOOR - 0.7, 1.4, 8, 0.28)         # the steps up to the store's door: from, landing, risers, going
PORCH = (2.5, 5.5, 1.2, 2.62, 2.80)             # the office's canopy: along, along, how far out, z, z
CANOPY = (1.5, 14.5, 2.05, 4.62, 4.90)          # along, along, how far out, z, z
SIGN, SIGN_S, SIGN_Z = (11.0, 1.5), 8.0, 5.55
TEXT = "PAPERITEHDAS"

# picture -> its size, its reveal's depth, whether it stands on the ground
OPEN = {"entry": (ENTRY, ENTRY_D, True), "exit": (EXIT, EXIT_D, True), "vent": (VENT, VENT_D, False),
        "dock": (DOCK, DOCK_D, False), "up": (EXIT, EXIT_D, False)}
PICTURE = {"up": "exit"}                        # the door up the steps shows the exit's


def rects(name, s, z):
    """An opening's reveal and its picture, casing included; a door's has none
    under it."""
    w, h = OPEN[name][0]
    lo = 0.0 if name in ("entry", "exit", "dock", "up") else CASE
    return ((s - w / 2, s + w / 2, z, z + h), (s - w / 2 - CASE, s + w / 2 + CASE, z - lo, z + h + CASE))


FRONTS = {                                      # the openings of the three fronts the farthest tier paints
    "office": [("entry", 4.0, 0.0)],
    "boiler": [("exit", 1.9, 0.0), ("vent", 5.0, 5.35)],
    "store": [("dock", s, DOCK_Z) for s in DOCKS] + [("up", STEP_DOOR, DOCK_Z)],
}
LAMPS = {"office": [(3.6, 4.4, 2.42, 2.56)], "boiler": [(1.6, 2.2, 2.42, 2.56)],
         "store": [(s - 0.5, s + 0.5, 4.53, 4.61) for s in DOCKS] + [(6.6, 7.2, 3.62, 3.76)]}

# ==================================================================== layout
BRICK_Y0, BRICK_H = 6.0, Z_BRICK * PPM
SHEET_Y0, SHEET_H = BRICK_Y0 + BRICK_H + 10.0, 108.0
BAND_Y0, BAND_P, BAND_U = SHEET_Y0 + SHEET_H + 10.0, 48.0, ATLAS / (3 * BAY)
FELT_Y0, FELT_H, FELT_U = BAND_Y0 + (BAND[1] - BAND[0]) * BAND_P + 10.0, 40.0, 12.8
RIBBON_Y0, RIBBON_P = FELT_Y0 + FELT_H + 10.0, 56.0
DUCT_Y0, DUCT_H = np.ceil(RIBBON_Y0 + RIBBON_H * RIBBON_P) + 10.0, 28.0
_y1 = DUCT_Y0 + DUCT_H + 9.0
FAR_P = 12.0
R, _y2 = MK.shelves([{
    "entry": size(ENTRY[0] + 2 * CASE, ENTRY[1] + CASE), "exit": size(EXIT[0] + 2 * CASE, EXIT[1] + CASE),
    "dock": size(DOCK[0] + 2 * CASE, DOCK[1] + CASE, 48.0), "silo": (40.0, 138.0, 11.5),
    "sign": size(*SIGN, 48.0)}], _y1)
PATCHES = MK.patch_row(("edge", "soffit", "reveal", "conc", "conct", "dark", "lamp", "clad", "cladd", "rail",
                        "rubber", "steel", "roof", "pale", "silo", "wall"), _y1 + 84.0, x=R["sign"][0] + 2)
PATCH_SPEC = {**{n: MK.PATCH_SPEC[n] for n in PATCHES if n in MK.PATCH_SPEC},
              "rubber": (MK.ID_RUBBER, 1.0, 1.0), "pale": (ID_PALE, 1.0, 1.0), "silo": (ID_SILO, 1.0, 1.0)}
_r, _y3 = MK.shelves([{
    "far_office": size(OFFICE[1] - OFFICE[0], H_OFFICE, FAR_P), "far_store": size(STORE[1] - STORE[0], H_STORE, FAR_P),
    "far_boiler": size(BOILER[1] - BOILER[0], H_BOILER, FAR_P),
    "vent": size(VENT[0] + 2 * CASE, VENT[1] + 2 * CASE, 32.0), "tower": size(4.6, 2.35, 26.0),
    "fl_entry": size(ENTRY[0], ENTRY_D + DF.T)}], _y2)
R.update(_r)
R["fl_exit"] = (R["fl_entry"][0], _y2 + 26.0, *size(EXIT[0], EXIT_D + DF.T))
FLOORS = {"entry": DF.Floor(*R["fl_entry"][:2], ENTRY[0], ENTRY_D, tread=0.5),
          "exit": DF.Floor(*R["fl_exit"][:2], EXIT[0], EXIT_D)}


# ============================================================= band mappings
def brick_uv(off, z0=0.0):
    """Brick from the ground, or from *z0* on up: again from the first course
    over the plinth."""
    lift = PLINTH if z0 else 0.0
    return lambda s, z: ((s + off) * PPM, BRICK_Y0 + (z - z0 + lift) * PPM)


def foot_uv(off):
    """The store's concrete foot, the plinth's rows drawn to its height."""
    return lambda s, z: ((s + off) * PPM, BRICK_Y0 + z / FOOT * PLINTH * PPM)


def sheet_uv(off, z0, z1):
    """One lift of profiled sheet from *z0* to *z1*, a flashing at each end."""
    return lambda s, z: ((s + off) * PPM, SHEET_Y0 + (z - z0) / (z1 - z0) * SHEET_H)


def band_uv(line):
    """The hall's band, a pier's middle at s = *line*."""
    return lambda s, z: ((s - line) * BAND_U, BAND_Y0 + (z - BAND[0]) * BAND_P)


def ribbon_uv(s0, z0):
    return lambda s, z: ((s - s0) * PPM, RIBBON_Y0 + (z - z0) * RIBBON_P)


def there_and_back(t):
    """Round a pipe, 0..1, to a row of its half: no seam anywhere."""
    return 1.0 - abs(2.0 * t - 1.0)


# ================================================================== painters
def ribs(c, x0, x1, y0, y1, p, x_ref=0.0):
    """The profiled sheet at *p* px a metre: a broad trapezoid every 0.25 m."""
    sy, sx, Y, X = c.field(x0, x1, y0, y1)
    t = ((X - x_ref) / (MK.RIB * p)) % 1.0
    up = atlas.smoothstep(0.06, 0.20, t) * (1.0 - atlas.smoothstep(0.56, 0.70, t))
    c.mid[sy, sx] = MK.ID_WALL
    c.shade[sy, sx], c.ao[sy, sx] = 0.80 + 0.20 * up, 0.80 + 0.20 * up
    c.height[sy, sx] = 0.040 * up


def paint_brick(c):
    y0, y1, p = BRICK_Y0, BRICK_Y0 + BRICK_H, BRICK_Y0 + PLINTH * PPM
    brickwork.paint(c, 0, ATLAS, p, y1 + PAD, (ID_BRICK, ID_BRICK2, ID_MORTAR), tone_courses=48, seed=31,
                    tone=(0.88, 0.22))
    c.paint(0, ATLAS, y0 - PAD, p, MK.ID_CONC, 1.0, 1.0, height=0.03)
    for i in range(8):
        x = i * 128.0
        c.mul(x, x + 128, y0 - PAD, p, 1.0 + 0.10 * (float(atlas.hash_unit(5, i)) - 0.5))
        c.mul(x, x + 1.2, y0 - PAD, p, 0.70, ao=0.75)
    c.mul(0, ATLAS, p, p + 1.2, 0.72, ao=0.75)


def paint_sheet(c):
    y0, y1 = SHEET_Y0, SHEET_Y0 + SHEET_H
    ribs(c, 0, ATLAS, y0 - PAD, y1, PPM)
    for i in range(16):                         # the sheets' own tones
        c.mul(i * 64.0, (i + 1) * 64.0, y0, y1, 1.0 + 0.05 * (float(atlas.hash_unit(8, i)) - 0.5))
    c.paint(0, ATLAS, y0 - PAD, y0 + 3.0, MK.ID_EDGE, 1.0, 1.0)     # flat: a lift's foot may be drawn far out
    c.paint(0, ATLAS, y1 - 6.0, y1 + PAD, MK.ID_EDGE, 1.0, 1.0, height=0.05)
    c.mul(0, ATLAS, y1 - 8.0, y1 - 6.0, 0.72, ao=0.75)


def louvre(c, a, b, lo, hi, n, mid, shade=0.92):
    """Blades over a dark gap."""
    c.paint(a, b, lo, hi, MK.ID_DARK, 1.2, 0.6, height=-0.02)
    q = (hi - lo) / n
    for i in range(n):
        z = lo + i * q
        c.paint(a, b, z + 0.24 * q, z + q, mid, shade, 0.85, height=0.0)


BAYS = ("LLWL", "WLLW", "LWLL")                 # louvres and windows in the band's three bays


def paint_band(c):
    """Dark piers and, between them, a pale row of louvres and windows."""
    u, y0, y1 = BAND_U, BAND_Y0, BAND_Y0 + (BAND[1] - BAND[0]) * BAND_P
    e = 0.10 * BAND_P
    c.paint(0, ATLAS, y0 - PAD, y1 + PAD, MK.ID_EDGE, 0.92, 1.0, height=0.03)
    for a, b in ((y0 - PAD, y0 + e), (y1 - e, y1 + PAD)):
        c.paint(0, ATLAS, a, b, MK.ID_EDGE, 1.0, 1.0, height=0.04)
    for k, bay in enumerate(BAYS):
        x0 = (k * BAY + PIER / 2) * u
        c.paint(x0, x0 + 4 * MODULE * u, y0 + e, y1 - e, ID_PALE, 1.0, 1.0, height=0.0)
        for i, kind in enumerate(bay):
            a, b, lo, hi = x0 + i * MODULE * u + 3.0, x0 + (i + 1) * MODULE * u - 3.0, y0 + e + 3.5, y1 - e - 3.5
            if kind == "L":
                louvre(c, a, b, lo, hi, 9, ID_PALE)
            else:
                m = lo + 0.62 * (hi - lo)
                MK.pane(c, a, b, lo, m - 1.5)
                MK.pane(c, a, b, m + 1.5, hi)


def paint_ribbon(c):
    """The office's windows, a pane every 2 m, a vent sash at every second's
    side."""
    y0, y1 = RIBBON_Y0, RIBBON_Y0 + RIBBON_H * RIBBON_P
    c.paint(0, ATLAS, y0 - PAD, y1 + PAD, ID_PALE, 0.96, 1.0, height=0.0)
    for i in range(8):
        x = i * PANE * PPM
        if i % 2:
            MK.pane(c, x + 4, x + 86, y0 + 5, y1 - 5)
            MK.pane(c, x + 94, x + 124, y0 + 8, y1 - 8)
        else:
            MK.pane(c, x + 4, x + 124, y0 + 5, y1 - 5)


def paint_entry(c):
    """A glazed leaf and the light beside it."""
    a, b, lo, hi = MK.casing(c, R["entry"], CASE, foot=True)
    m = a + 1.0 * PPM
    c.paint(a, b, lo - PAD, hi, MK.ID_DOOR, 1.0, 1.0, height=0.0)
    c.mul(m - 0.8, m + 0.8, lo, hi, 0.55, ao=0.7)
    MK.pane(c, a + 8, m - 8, lo + 16, hi - 9)
    MK.pane(c, m + 6, b - 6, lo + 8, hi - 8)
    c.stroke((a + 11, lo + 60), (a + 11, lo + 80), 2.4, MK.ID_HANDLE, 1.0, 0.9, height=0.04)


def paint_sign(c):
    """The word straight on the store's sheet, letter by letter, in step with
    the ribs round it."""
    x, y, w, h, p = R["sign"]
    ribs(c, *bled(R["sign"]), p, x - (SIGN_S - SIGN[0] / 2) % MK.RIB * p)
    MK.lettering.centred_text(c, TEXT, (x, y, w, h), 1.0 * p, 0.18 * p, MK.ID_LETTER, 0.15, shade=1.0, ao=1.0,
                              height=0.12)


def paint_vent(c):
    a, b, lo, hi = MK.casing(c, R["vent"], CASE)
    louvre(c, a, b, lo, hi, 11, MK.ID_EDGE, 1.10)
    for f in (0.25, 0.5, 0.75):
        m = a + f * (b - a)
        c.paint(m - 1.5, m + 1.5, lo, hi, MK.ID_EDGE, 1.0, 1.0, height=0.01)


def paint_tower(c):
    """The heat recovery tower's side: silver panels, a louvre low in it."""
    x, y, w, h, p = R["tower"]
    c.paint(*bled(R["tower"]), MK.ID_CLAD, 0.96, 1.0, height=0.0)
    for i in range(1, 4):
        c.paint(x + i * w / 4 - 0.7, x + i * w / 4 + 0.7, y - PAD, y + h + PAD, shade=0.66, ao=0.8, height=-0.01)
    c.mul(x - PAD, x + w + PAD, y + 0.56 * h, y + 0.56 * h + 1.4, 0.66, ao=0.8)
    louvre(c, x + w / 4 + 5, x + 3 * w / 4 - 5, y + 7, y + 0.56 * h - 5, 5, MK.ID_CLAD, 0.80)


def paint_ducts(c):
    """Insulated ducts, a lap every metre along U; pale on top, V 0 to 1."""
    y0, y1 = DUCT_Y0, DUCT_Y0 + DUCT_H
    c.paint(0, ATLAS, y0 - PAD, y1 + PAD, MK.ID_CLAD, 1.0, 1.0, height=0.0)
    for i in range(16):
        q = i * PPM
        c.mul(q, q + PPM, y0 - PAD, y1 + PAD, 1.0 + 0.10 * (float(atlas.hash_unit(23, i)) - 0.5))
        c.paint(q, q + 1.6, y0 - PAD, y1 + PAD, shade=0.60, ao=0.75, height=-0.008)
        c.paint(q + 1.6, q + 4.6, y0 - PAD, y1 + PAD, shade=1.05, ao=1.0, height=0.008)
    x, y, w, h, p = R["silo"]                   # and the silos' shell, half its girth, a lap every 2 m
    c.paint(*bled(R["silo"]), ID_SILO, 1.0, 1.0, height=0.0)
    for i in range(1, 6):
        q = y + 2.0 * i * p
        c.paint(x - PAD, x + w + PAD, q - 0.8, q + 0.8, shade=0.74, ao=0.8, height=-0.006)


def paint_far(c):
    """The farthest tier's three fronts, whole, sampled from the pictures."""
    def cell(name):
        x, y, w, h = PATCHES[name]
        return lambda s, z: (0 * s + x + w / 2, 0 * z + y + h / 2)

    def laid(name, s, z):
        x, y, _w, _h, p = R[PICTURE.get(name, name)]
        a, b = rects(name, s, z)[1][0::2]
        return lambda s_, z_: (x + (s_ - a) * p, y + (z_ - b) * p)

    def brick(ln, split, top):
        return [((0.0, ln, 0.0, split), brick_uv(0.0)), ((0.0, ln, split, top - COPING), brick_uv(0.0, split)),
                ((0.0, ln, top - COPING, top), cell("edge"))]
    ln = {"office": OFFICE[1] - OFFICE[0], "boiler": BOILER[1] - BOILER[0], "store": STORE[1] - STORE[0]}
    rows = {"office": brick(ln["office"], Z_OFFICE, H_OFFICE)
            + [((a, b, z, z + RIBBON_H), ribbon_uv(a, z)) for (a, b), z in zip((LOWER, UPPER), SILLS)],
            "boiler": brick(ln["boiler"], Z_BRICK, H_BOILER),
            "store": [((0.0, ln["store"], 0.0, FOOT), foot_uv(0.0)),
                      ((0.0, ln["store"], FOOT, H_STORE), sheet_uv(0.0, FOOT, H_STORE))]}
    w, sign = SHELTER, SIGN_S - SIGN[0] / 2
    x, y, _w, _h, p = R["sign"]
    rows["store"].append(((sign, sign + SIGN[0], SIGN_Z, SIGN_Z + SIGN[1]),
                          lambda s, z: (x + (s - sign) * p, y + (z - SIGN_Z) * p)))
    rows["store"] += [((s - w[0], s + w[0], DOCK_Z, w[3]), cell("rubber")) for s in DOCKS]
    a, go, n, g = STAIR                         # the steps, the canopy: flat on this tier
    steps = [(a, a + go, 0.0, DOCK_Z)] + [(a + go + k * g, a + go + (k + 1) * g, 0.0, DOCK_Z * (1 - (k + 1) / n))
                                          for k in range(n - 1)]
    late = {"store": [(q, cell("conct")) for q in steps], "office": [((*PORCH[:2], *PORCH[3:]), cell("edge"))]}
    for n, group in rows.items():
        for name, s, z in FRONTS[n]:
            group.append((rects(name, s, z)[0 if name == "dock" else 1], laid(name, s, z)))
        group += [(q, cell("lamp")) for q in LAMPS[n]] + late.get(n, [])
        MK.picture(c, R["far_" + n], group)


# ==================================================================== checks
def check_regions():
    all_ = {k: v[:4] for k, v in R.items()}
    all_.update({"patch_" + k: r for k, r in PATCHES.items()})
    bad = atlas.region_problems(all_, ATLAS, bands_top=DUCT_Y0 + DUCT_H)
    if bad:
        raise ValueError("atlas layout: " + "; ".join(bad))


# =================================================================== weather
def weather(c):
    """A splashed plinth, runs under the flashings, dirt by noise alone where
    a band is drawn at several heights."""
    M = MK
    w = weathering.Weather(c, clean=(M.ID_GLASS, M.ID_LAMP, M.ID_LETTER),
                           steel=(M.ID_STEEL, M.ID_RAIL, M.ID_HANDLE, M.ID_CLAD, ID_PALE, ID_SILO))
    w.grime(0.05)
    w.fade((M.ID_WALL, M.ID_EDGE, M.ID_DOOR, M.ID_CLAD, ID_SILO, ID_PALE), 0.09, 0.02)
    w.splash(0, ATLAS, BRICK_Y0, BRICK_Y0 + 1.6 * PPM, (M.ID_CONC, ID_BRICK, ID_BRICK2, ID_MORTAR), 0.26, 0.3, 0.15,
             0.45)
    w.bloom(0, ATLAS, BRICK_Y0 + PLINTH * PPM, BRICK_Y0 + BRICK_H, (ID_BRICK, ID_BRICK2), 0.10)
    w.wash((ID_BRICK, ID_BRICK2, ID_MORTAR, M.ID_WALL), 0.012)
    w.runs(0, ATLAS, BRICK_Y0, BRICK_Y0 + BRICK_H + PAD, (ID_BRICK, ID_BRICK2, ID_MORTAR), 0.14, 60.0)
    w.runs(0, ATLAS, SHEET_Y0, SHEET_Y0 + SHEET_H, (M.ID_WALL,), 0.16, 45.0)
    w.runs(0, ATLAS, BAND_Y0, BAND_Y0 + 2.5 * BAND_P, (ID_PALE,), 0.20, 60.0)
    w.runs(0, ATLAS, DUCT_Y0, DUCT_Y0 + DUCT_H, (M.ID_CLAD,), 0.14, 14.0)
    x, y, rw, rh, p = R["silo"]
    w.runs(x - PAD, x + rw + PAD, y, y + rh, (ID_SILO,), 0.22, 60.0)
    for n in ("entry", "exit", "dock"):
        x, y, rw, rh, p = R[n]
        w.door(x, x + rw, y, y + rh, (M.ID_DOOR, M.ID_EDGE), ppm=p)
    for f in FLOORS.values():
        DF.weather(w, f, M.ID_FLOOR, bleed=PAD)


# ================================================================== painting
def paint(ss=atlas.SS):
    """Paint once: ids, shade, AO and height. Colour comes later, per variant."""
    check_regions()
    c = atlas.Canvas(ATLAS, ss, PPM)
    paint_brick(c)
    paint_sheet(c)
    paint_band(c)
    MK.felt(c, FELT_Y0, FELT_H)
    paint_ribbon(c)
    paint_ducts(c)
    paint_entry(c)
    MK.steel_door(c, R["exit"], CASE)
    MK.section_door(c, R["dock"], *DOCK, panels=5, lights=(0.5,), row=3)
    paint_sign(c)
    paint_vent(c)
    paint_tower(c)
    for f in FLOORS.values():
        DF.paint(c, f, MK.ID_FLOOR, bleed=PAD)
    atlas.paint_patches(c, PATCHES, PATCH_SPEC)
    MK.grain(c, (MK.ID_CONC, MK.ID_ROOF, ID_BRICK, ID_BRICK2, ID_MORTAR))
    weather(c)
    paint_far(c)
    c.pad()
    return c


def export(out_dir):
    """The set, by mill_kit; then the hall's windows dimmed in the mask, as a
    machine hall is beside an office."""
    out = MK.export(ASSET, out_dir, paint(), VARIANTS, SURFACE, FIXED,
                    dusty=(MK.ID_WALL, MK.ID_DOOR, MK.ID_EDGE, MK.ID_CLAD, ID_PALE, ID_BRICK, ID_BRICK2),
                    painted={ID_BRICK: "brick", ID_BRICK2: "brick2", ID_MORTAR: "mortar"}, emit=EMIT)
    from PIL import Image
    path = next(p for p in out if p.endswith("_emission.png"))
    with Image.open(path) as im:
        mask = np.flipud(np.asarray(im, np.float32)).copy()
    mask[int(BAND_Y0) - 5:int(BAND_Y0 + 2.5 * BAND_P) + 5] *= HALL_GLOW
    atlas.save(mask, path)
    return out


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "export":
        for q in export(os.path.join(HERE, "export")):
            print(q)
    else:
        print(__doc__)
