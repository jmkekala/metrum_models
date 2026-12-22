# SPDX-License-Identifier: GPL-3.0-or-later

"""Texture set of sellun_kuivaushalli, and the numbers its mesh shares.

    python3 facade_atlas.py export

writes export/: an albedo per colour, and one ORM, normal map and emission
mask for both of them. build.py imports this module, so the layout, the two
halls' walls and their openings are stated here once.

Build frame: x along the street front from its left end, 0..23.5; y from the
front plane back, 0..31.6; z up.

The sheet. Four full-width bands that wrap along U every 16 m: the foot (a
concrete kerb and dark ribbed sheet, V the height from the ground), the
panels (four courses of 1.2 m), the panels of the darker fields (three) and
the roof felt. Then the sign, single pictures, flat patches and, for the
farthest tier, whole walls at 10 px/m. The painters are scripts/mill_kit.py's
where the mill shares them.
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

ASSET = "sellun_kuivaushalli"
DEFAULT_VARIANT = "white_grey"
ID_FIELD = 1                                    # the darker panels set back in the long walls
FIELD = {"white_grey": (146, 152, 155), "sand_brown": (143, 122, 96)}
VARIANTS = {n: {**p, "field": FIELD[n]} for n, p in MK.PULP.items()}
SURFACE = {ID_FIELD: (0.52, 0.0)}
EMIT = {MK.ID_LETTER: (226, 206, 168)}          # the sign's letters, lit from within, a warm white

# ============================================================== the two halls
# plan: the bale store in front, the machine hall behind it and, at the right,
# a little wider, which leaves the ladder its place
X0, XS, X1, YF, YM, Y1 = 0.3, 22.4, 23.5, 0.6, 12.0, 31.6
H_STORE, H_HALL = 8.2, 12.2
FOOT, KERB, COURSE, COPING = 3.4, 0.5, 1.2, 0.4  # the dark foot, its kerb, a panel's height, the flashing
FIELD_TOP, FIELD_D = FOOT + 6 * COURSE, 0.30
Z_UPPER = 7.8                                   # where the picture of the wall over the store begins
CASE, CASE_D = 0.08, 0.10
LDOOR, LDOOR_D = (3.0, 3.2), 0.30
ENTRY, ENTRY_D = (1.0, 2.1), 0.25
EXIT, EXIT_D = (1.0, 2.1), 0.20
WIN, WIN_D = (1.2, 1.2), 0.12
VENT, VENT_D = (3.0, 1.9), 0.12
LOW = 1.0                                       # the office windows' sill
HIGH = FOOT + COURSE                            # the high windows'
VENT_Z = 8.3
SIZES = {"ldoor": LDOOR, "entry": ENTRY, "exit": EXIT, "win": WIN, "vent": VENT}
DOORS = ("ldoor", "entry", "exit")
LOADING = (10.0, 14.4, 18.8)                    # the loading doors' centres along the front

# wall -> (its plan ends, the bands' metre at its start, its top, the ends of
# its darker field or None, [(picture, s, z)]): walked anticlockwise, s from
# the first end; an opening is centred on s
WALLS = {
    "front": ((X0, YF), (XS, YF), 0.0, H_STORE, None,
              [("win", 1.5, LOW), ("entry", 3.5, 0.0), ("win", 5.5, LOW)] + [("ldoor", s, 0.0) for s in LOADING]),
    "sright": ((XS, YF), (XS, YM), 0.6, H_STORE, None,
               [("exit", 2.2, 0.0), ("win", 4.8, HIGH), ("win", 7.4, HIGH)]),
    "jog": ((XS, YM), (X1, YM), 0.4, H_HALL, None, []),
    "right": ((X1, YM), (X1, Y1), 1.0, H_HALL, (3.0, 16.6),
              [("vent", 5.4, VENT_Z), ("vent", 9.8, VENT_Z), ("vent", 14.2, VENT_Z),
               ("win", 7.6, HIGH), ("win", 12.0, HIGH)]),
    "rear": ((X1, Y1), (X0, Y1), 1.0, H_HALL, (3.0, 20.2),
             [("exit", 1.6, 0.0), ("vent", 6.0, VENT_Z), ("vent", 17.2, VENT_Z),
              ("win", 9.8, HIGH), ("win", 13.4, HIGH)]),
    "left": ((X0, Y1), (X0, YM), 1.0, H_HALL, (3.0, 16.6),
             [("vent", 5.4, VENT_Z), ("vent", 9.8, VENT_Z), ("vent", 14.2, VENT_Z)]),
    "sleft": ((X0, YM), (X0, YF), 1.4, H_STORE, None, []),
    "upper": ((X0, YM), (XS, YM), 0.0, H_HALL, None,
              [("win", 3.4, 9.0), ("win", 6.2, 9.0), ("vent", 13.6, 8.7)]),
}


def length(name):
    (ax, ay), (bx, by) = WALLS[name][:2]
    return abs(bx - ax) + abs(by - ay)


def hole(name, s, z):
    """The rect a picture covers on its wall, its casing included."""
    w, h = SIZES[name]
    e = CASE_D if name == "ldoor" else CASE
    return (s - w / 2 - e, s + w / 2 + e, z - (0.0 if name in DOORS else e), z + h + e)


# on the front: s, s, z, z; and the lamp over the side door
LAMPS = [(s - 0.4, s + 0.4, 3.62, 3.78) for s in LOADING]
CANOPY = (2.2, 4.8, 2.56, 2.70)
SIDE_LAMP = (1.9, 2.5, 2.40, 2.54)
SIGN, SIGN_S, SIGN_Z = (11.4, 1.6), 14.4, 4.95
TEXT = "SELLUTEHDAS"

# ==================================================================== layout
FOOT_P, WALL_P, FELT_U, FELT_P, FAR_P = 40.0, 40.0, 20.0, 4.5, 10.0
FOOT_Y0 = 6.0
WALL_Y0 = FOOT_Y0 + FOOT * FOOT_P + 10.0        # four courses
FIELD_Y0 = WALL_Y0 + 4 * COURSE * WALL_P + 10.0  # three
FELT_Y0, FELT_H = FIELD_Y0 + 3 * COURSE * WALL_P + 14.0, 11.4
_Y = np.ceil(FELT_Y0 + FELT_H * FELT_P + 13.0)
_e = 2 * CASE
R, _top = MK.shelves([{"sign": size(*SIGN), "ldoor": size(LDOOR[0] + 2 * CASE_D, LDOOR[1] + CASE_D)}], _Y)
_y1 = _Y + np.ceil(R["sign"][3]) + 6.0
_r, _y2 = MK.shelves([{"entry": size(ENTRY[0] + _e, ENTRY[1] + CASE), "exit": size(EXIT[0] + _e, EXIT[1] + CASE),
                       "win": size(WIN[0] + _e, WIN[1] + _e), "vent": size(VENT[0] + _e, VENT[1] + _e),
                       "hood": size(2.4, 1.05)}], _y1)
R.update(_r)
PATCHES = MK.patch_row(("steel", "steeld", "rail", "clad", "conc", "dark", "reveal", "edge", "soffit", "lamp",
                        "wall", "cab"), _y1 + 78.0, x=R["hood"][0] + 2)
PATCHES.update(MK.patch_row(("roof", "rubber", "cladd", "field"), _y1 + 100.0, x=R["hood"][0] + 2))
PATCH_SPEC = {**MK.PATCH_SPEC, "rubber": (MK.ID_RUBBER, 1.0, 1.0), "field": (ID_FIELD, 1.0, 1.0)}
_y3 = max(_y2, _top)
_r, _y4 = MK.shelves([{"far_" + n: size(length(n), H_HALL, FAR_P) for n in ("rear", "right", "left")}], _y3)
R.update(_r)
_x = R["far_left"][0] + np.ceil(R["far_left"][2]) + 6.0
_q = _x + np.ceil(length("front") * FAR_P) + 6.0
R["far_front"] = (_x, _y3, *size(length("front"), H_STORE, FAR_P))
R["far_sright"] = (_q, _y3, *size(length("sright"), H_STORE, FAR_P))
R["far_upper"] = (_x, _y3 + 88.0, *size(length("upper"), H_HALL - Z_UPPER, FAR_P))
DUCT_H, DUCT_P = 3.6, 17.0                      # a duct lies on its side, half its girth across
HALF_ROUND = 2.3
_r, _ = MK.shelves([{"duct": (DUCT_H * PPM, HALF_ROUND * DUCT_P, PPM), "fl_ldoor": size(LDOOR[0], LDOOR_D + DF.T),
                     "fl_entry": size(ENTRY[0], ENTRY_D + DF.T), "fl_exit": size(EXIT[0], EXIT_D + DF.T)}], _y4)
R.update(_r)
PIPE_STRIP = (_y4 + 48.0, _y4 + 56.0)           # the ladders, full rows
FLOORS = {n: DF.Floor(R["fl_" + n][0], R["fl_" + n][1], w[0], d) for n, w, d in
          (("ldoor", LDOOR, LDOOR_D), ("entry", ENTRY, ENTRY_D), ("exit", EXIT, EXIT_D))}


# ============================================================= band mappings
def foot_uv(off):
    return lambda s, z: ((s + off) * PPM, FOOT_Y0 + z * FOOT_P)


def panel_uv(name, off, z0, shift=0):
    """Atlas pixels of the panels over (s, z): band *name*, its lowest course
    from *z0*, *shift* panels along, so that two pieces one over the other
    are not twins while their joints stay in line."""
    y0 = {"wall": WALL_Y0, "field": FIELD_Y0}[name]
    return lambda s, z: ((s + off + 4.0 * shift) * PPM, y0 + (z - z0) * WALL_P)


def pieces(name):
    """The panels of wall *name*: [((s0, s1, z0, z1), mapping)] outside its
    field, and the same of the field."""
    off, top, fld = WALLS[name][2:5]
    ln, k = length(name), top - COPING
    if name == "upper":                         # from the store's roof, a course lower
        return [((0.0, ln, Z_UPPER, k), panel_uv("wall", off, FOOT + 3 * COURSE, 1))], []
    mid = FOOT + 4 * COURSE
    low, high = panel_uv("wall", off, FOOT), panel_uv("wall", off, mid, 2)
    if not fld:
        return [((0.0, ln, FOOT, min(mid, k)), low)] + ([((0.0, ln, mid, k), high)] if k > mid else []), []
    out = []
    for a, b in ((0.0, fld[0]), (fld[1], ln)):
        out += [((a, b, FOOT, mid), low), ((a, b, mid, k), high)]
    out.append(((*fld, FIELD_TOP, k), high))
    half = FOOT + 3 * COURSE
    return out, [((*fld, FOOT, half), panel_uv("field", off, FOOT)),
                 ((*fld, half, FIELD_TOP), panel_uv("field", off, half, 2))]


# ================================================================== painters
def paint_foot(c):
    """A cast kerb, dark ribbed sheet over it and a flashing at its top."""
    p, y0, y1 = FOOT_P, FOOT_Y0, FOOT_Y0 + FOOT * FOOT_P
    MK.ribs(c, 0, ATLAS, y0 - PAD, y1 + PAD, mid=MK.ID_FOOT)
    k = y0 + KERB * p
    c.paint(0, ATLAS, y0 - PAD, k, MK.ID_CONC, 1.0, 1.0, height=0.05)
    for i in range(8):
        x = i * 128.0
        c.mul(x, x + 128, y0 - PAD, k, 1.0 + 0.10 * (float(atlas.hash_unit(5, i)) - 0.5))
        c.mul(x, x + 1.2, y0 - PAD, k, 0.66, ao=0.75)
    c.mul(0, ATLAS, k, k + 1.2, 0.70, ao=0.75)
    f = y1 - 0.12 * p
    c.paint(0, ATLAS, f, y1 + PAD, MK.ID_EDGE, 1.0, 1.0, height=0.05)
    c.mul(0, ATLAS, f - 1.4, f, 0.70, ao=0.75)


def paint_panels(c, y0, courses, mid, seed):
    """Insulated panels 4 m long: a lipped joint under each course, shallow
    grooves along it, and an upright joint at every panel's end."""
    q, y1 = COURSE * WALL_P, y0 + courses * COURSE * WALL_P
    c.paint(0, ATLAS, y0 - PAD, y1 + PAD, mid, 1.0, 1.0, height=0.0)
    for j in range(courses):
        a = y0 + j * q
        lo, hi = a - (0 if j else PAD), a + q + (PAD if j == courses - 1 else 0)
        for i in range(4):
            c.mul(i * 256.0, (i + 1) * 256.0, lo, hi, 1.0 + 0.055 * (float(atlas.hash_unit(seed, i, j)) - 0.5))
        for g in (0.25, 0.5, 0.75):
            c.paint(0, ATLAS, a + g * q - 0.5, a + g * q + 0.5, height=-0.003)
            c.mul(0, ATLAS, a + g * q - 0.5, a + g * q + 0.5, 0.95, ao=0.92)
        c.paint(0, ATLAS, lo, a + 1.2, height=-0.018)
        c.mul(0, ATLAS, lo, a + 1.2, 0.62, ao=0.72)
    for i in range(5):
        x = i * 256.0
        a, b = max(x - 0.8, 0.0), min(x + 0.8, ATLAS)
        c.paint(a, b, y0 - PAD, y1 + PAD, height=-0.012)
        c.mul(a, b, y0 - PAD, y1 + PAD, 0.70, ao=0.8)


def paint_vent(c):
    """A cased louvre in three bays."""
    a, b, lo, hi = MK.casing(c, R["vent"], CASE)
    c.paint(a, b, lo, hi, MK.ID_DARK, 1.2, 0.6, height=-0.02)
    for i in range(12):
        z = lo + (i + 0.35) * (hi - lo) / 12
        c.paint(a, b, z, z + 5.4, MK.ID_EDGE, 0.78, 0.8, height=0.0)
    for f in (1 / 3, 2 / 3):
        m = a + f * (b - a)
        c.paint(m - 2.0, m + 2.0, lo, hi, MK.ID_EDGE, 1.0, 1.0, height=0.01)


def paint_hood(c):
    """A roof hood's side: plain sheet over a band of louvres."""
    x, y, w, h, p = R["hood"]
    c.paint(*bled(R["hood"]), MK.ID_CLAD, 1.0, 1.0, height=0.0)
    a, b, lo, hi = x + 0.12 * p, x + w - 0.12 * p, y + 0.28 * p, y + h - 0.12 * p
    c.paint(a, b, lo, hi, MK.ID_DARK, 1.2, 0.6, height=-0.02)
    for i in range(6):
        z = lo + (i + 0.35) * (hi - lo) / 6
        c.paint(a, b, z, z + 4.0, MK.ID_CLAD, 0.74, 0.8, height=0.0)
    m = (a + b) / 2
    c.paint(m - 2.5, m + 2.5, lo, hi, MK.ID_CLAD, 0.95, 1.0, height=0.0)


def there_and_back(t):
    """Round a duct, 0..1, to a row of its half: no seam anywhere."""
    return 1.0 - abs(2.0 * t - 1.0)


def paint_duct(c):
    """Insulated duct lying on its side, up is +x: lapped every metre."""
    x, y, w, h, p = R["duct"]
    c.paint(*bled(R["duct"]), MK.ID_CLAD, 1.0, 1.0, height=0.0)
    for i in range(1, 4):
        q = x + i * p
        c.mul(q, x + w + PAD, y - PAD, y + h + PAD, 1.0 + 0.10 * (float(atlas.hash_unit(23, i)) - 0.5))
        c.paint(q - 1.4, q, y - PAD, y + h + PAD, shade=0.62, ao=0.75, height=-0.008)
        c.paint(q, q + 3.0, y - PAD, y + h + PAD, shade=1.05, ao=1.0, height=0.008)


def paint_far(c):
    """The farthest tier's walls, whole, sampled from the pictures above."""
    def laid(name, a0, b0):
        x, y, _w, _h, p = R[name]
        return lambda s, z: (x + (s - a0) * p, y + (z - b0) * p)

    def cell(name):
        x, y, w, h = PATCHES[name]
        return lambda s, z: (0 * s + x + w / 2, 0 * z + y + h / 2)

    for n in ("rear", "right", "left", "front", "sright", "upper"):
        _p0, _p1, off, top, _fld, items = WALLS[n]
        ln, base = length(n), Z_UPPER if n == "upper" else 0.0
        rows = [((0.0, ln, 0.0, FOOT), foot_uv(off))] if not base else []
        for group in pieces(n):
            rows += group
        rows.append(((0.0, ln, top - COPING, top), cell("edge")))
        rows += [(hole(*i), laid(i[0], hole(*i)[0], hole(*i)[2])) for i in items]
        rows += [(q, cell("lamp")) for q in {"front": LAMPS, "sright": [SIDE_LAMP]}.get(n, [])]
        MK.picture(c, R["far_" + n], [((a, b, lo - base, hi - base), lambda s, z, fn=fn: fn(s, z + base))
                                      for (a, b, lo, hi), fn in rows])


# ==================================================================== checks
def check_regions():
    rects = {k: v[:4] for k, v in R.items()}
    rects.update({"patch_" + k: r for k, r in PATCHES.items()})
    bad = atlas.region_problems(rects, ATLAS, bands_top=FELT_Y0 + FELT_H * FELT_P)
    if PIPE_STRIP[1] + 4 > ATLAS or PIPE_STRIP[0] - 3 < max(y + h for _x, y, _w, h in rects.values()) + PAD:
        bad.append("the ladders' strip does not fit: %.0f to %.0f" % PIPE_STRIP)
    for n, w in WALLS.items():
        for i in w[5]:
            a0, a1, b0, b1 = hole(*i)
            if (b0 < FOOT < b1) or (w[4] and b0 > FOOT and not w[4][0] < a0 < a1 < w[4][1]):
                bad.append("%s: %s at %.1f, %.1f crosses a change of cladding" % ((n,) + i))
    if bad:
        raise ValueError("atlas layout: " + "; ".join(bad))


# =================================================================== weather
def weather(c):
    """A splashed foot, runs under the joints, dirt by noise alone on the
    bands that lie one over the other; soot at the ducts' mouths."""
    M, w = MK, weathering.Weather(c, clean=(MK.ID_GLASS, MK.ID_LAMP, MK.ID_LETTER),
                                  steel=(MK.ID_STEEL, MK.ID_RAIL, MK.ID_HANDLE, MK.ID_CLAD))
    w.grime(0.05)
    w.fade((M.ID_WALL, ID_FIELD, M.ID_EDGE, M.ID_DOOR, M.ID_CLAD, M.ID_FOOT, M.ID_SIGN), 0.08, 0.02)
    w.splash(0, ATLAS, FOOT_Y0, FOOT_Y0 + 1.6 * FOOT_P, (M.ID_FOOT, M.ID_CONC), 0.26, 0.4, 0.15, 0.6, ppm=FOOT_P)
    w.wash((M.ID_FOOT,), 0.014)
    w.runs(0, ATLAS, FOOT_Y0, FOOT_Y0 + FOOT * FOOT_P, (M.ID_FOOT,), 0.18, 50.0)
    for y0, n, i in ((WALL_Y0, 4, M.ID_WALL), (FIELD_Y0, 3, ID_FIELD)):
        for j in range(1, n + 1):
            w.runs(0, ATLAS, y0, y0 + j * COURSE * WALL_P, (i,), 0.07, 20.0)
        w.runs(0, ATLAS, y0, y0 + n * COURSE * WALL_P + PAD, (i,), 0.12, 90.0)
    x, y, rw, rh, p = R["ldoor"]
    w.splash(x - PAD, x + rw + PAD, y, y + 1.5 * p, (M.ID_DOOR, M.ID_EDGE), 0.30, 0.45, 0.2, 0.6)
    for n in ("entry", "exit"):
        x, y, rw, rh, p = R[n]
        w.door(x, x + rw, y, y + rh, (M.ID_DOOR, M.ID_EDGE), ppm=p)
    x, y, rw, rh, p = R["duct"]
    w.add("D", x + rw - 0.9 * p, x + rw + PAD, y - PAD, y + rh + PAD,
          lambda Y, X, nz: 0.30 * np.clip((X - (x + rw - 0.9 * p)) / (0.9 * p), 0.0, 1.0) ** 1.5, (M.ID_CLAD,))
    for f in FLOORS.values():
        DF.weather(w, f, M.ID_FLOOR, bleed=PAD)


# ================================================================== painting
def paint(ss=atlas.SS):
    """Paint once: ids, shade, AO and height. Colour comes later, per variant."""
    check_regions()
    c = atlas.Canvas(ATLAS, ss, PPM)
    paint_foot(c)
    paint_panels(c, WALL_Y0, 4, MK.ID_WALL, 11)
    paint_panels(c, FIELD_Y0, 3, ID_FIELD, 12)
    MK.felt(c, FELT_Y0, FELT_H * FELT_P)
    MK.sign(c, R["sign"], TEXT, 1.0, 0.17, track=0.18)
    MK.section_door(c, R["ldoor"], *LDOOR, panels=6, lights=(0.2, 0.5, 0.8), row=3)
    MK.steel_door(c, R["entry"], CASE)
    MK.steel_door(c, R["exit"], CASE, light=False)
    MK.window(c, R["win"], CASE, 2)
    paint_vent(c)
    paint_hood(c)
    paint_duct(c)
    for f in FLOORS.values():
        DF.paint(c, f, MK.ID_FLOOR, bleed=PAD)
    atlas.paint_patches(c, PATCHES, {n: PATCH_SPEC[n] for n in PATCHES})
    c.paint(0, ATLAS, PIPE_STRIP[0] - 3, PIPE_STRIP[1] + 4, MK.ID_RAIL, 1.0, 1.0, height=0.0)
    MK.grain(c)
    weather(c)
    paint_far(c)
    c.pad()
    return c


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "export":
        for q in MK.export(ASSET, os.path.join(HERE, "export"), paint(), VARIANTS, SURFACE,
                           dusty=(MK.ID_WALL, ID_FIELD, MK.ID_DOOR, MK.ID_EDGE, MK.ID_STEEL, MK.ID_CLAD, MK.ID_FOOT),
                           painted={ID_FIELD: "field"}, emit=EMIT):
            print(q)
    else:
        print(__doc__)
