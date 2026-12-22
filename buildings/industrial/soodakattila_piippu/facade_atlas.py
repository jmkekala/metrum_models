# SPDX-License-Identifier: GPL-3.0-or-later

"""Texture set of soodakattila_piippu, and the numbers its mesh shares.

    python3 facade_atlas.py export

writes export/: an albedo per colour, and one ORM, normal map and emission
mask for both of them. build.py imports this module, so the layout, the
boiler house's walls and their openings are stated here once.

Build frame: x along the front from its left end, 0..23; y from the front
plane back, 0..16.6; z up.

The sheet. The foot's band is an ordinary one, U along the wall and V the
height from the ground. The panels, the field's panels and the stack's
concrete lie on their side: U is the *height* and wraps every 14 panel
courses (8 lifts on the stack), V runs across, so that a strip of wall goes
up 25 m in one piece, its courses at 61 px/m, and a stack in one ring. V is
a strip 3 m wide on the walls and there and back round the stack, which
leaves no seam. Then the black top's cell with the flat patches beside it,
the felt, single pictures, and whole walls at 10 px/m for the two far tiers,
on their side as well. The painters are scripts/mill_kit.py's where the mill
shares them.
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

ASSET = "soodakattila_piippu"
DEFAULT_VARIANT = "white_grey"
# The mill's palette. There is no sign here, so its id paints the walls' middle field.
FIELD = {"white_grey": (146, 152, 155), "sand_brown": (143, 122, 96)}
VARIANTS = {n: {**p, "sign": FIELD[n]} for n, p in MK.PULP.items()}
ID_FIELD = MK.ID_SIGN
ID_SOOT, ID_CAST = 1, 2                         # the stack's black top; its concrete and the kerb's
SURFACE = {ID_SOOT: (0.84, 0.0), ID_CAST: MK.SURFACE[MK.ID_CONC], ID_FIELD: (0.52, 0.0)}
FIXED = {ID_SOOT: (46, 45, 44), ID_CAST: MK.FIXED[MK.ID_CONC]}

# ========================================================== the boiler house
H, H_SHAFT = 34.0, 37.0                         # the tops of its walls and of the stair shaft's
FOOT, COURSE, COPING = 8.0, 1.2, 0.4            # the painted foot, a panel's height, the flashing
KERB = 0.8                                      # concrete, under the foot's sheet
FIELD_TOP = FOOT + 17 * COURSE                  # the middle field's
FIELD_D = 0.30                                  # and how far it stands back
STRIP = 3.0                                     # a panel's length
CASE, CASE_D = 0.08, 0.10
SDOOR, SDOOR_D = (3.0, 3.0), 0.40
ENTRY, ENTRY_D = (1.0, 2.1), 0.25
WIN, WIN_D = (1.2, 1.2), 0.12
VENT = (2.4, 1.2)
ROOFD = (1.0, 2.1)                              # from the shaft onto the roof
FLOORS_Z = (0.0, 4.0)
UPPER = 5.0                                     # the first floor's sill


def course(k):
    """The foot of panel course *k*: a window takes the place of a panel."""
    return round(FOOT + k * COURSE, 6)


# wall -> (its plan ends, the foot band's metre at its start, its top, the strips' joints,
# the middle field, [(picture, s, z)]): walked anticlockwise, s from the first end; an
# opening is centred on s, within one strip
X1, XS, Y0, Y1, YS = 15.0, 12.0, 0.5, 15.5, 5.0
WALLS = {
    "front": ((0.0, Y0), (XS, Y0), 1.0, H, (0, 3, 6, 9, 12), (3.0, 9.0),
              [("sdoor", 4.4, 0.0), ("entry", 10.4, 0.0), ("win", 2.0, UPPER), ("win", 9.4, UPPER),
               ("win", 4.2, course(2)), ("vent", 7.5, course(6)), ("win", 7.9, course(13)),
               ("win", 1.4, course(9)), ("win", 10.6, course(15))]),
    "shaft": ((XS, 0.0), (X1, 0.0), 0.0, H_SHAFT, (0, 3), None,
              [("win", 1.5, course(3)), ("win", 1.5, course(12)), ("win", 1.5, course(19))]),
    "right": ((X1, 0.0), (X1, Y1), 0.0, H, (YS, 6.5, 9.5, 12.5, Y1), (6.5, 12.5),
              [("win", 8.2, UPPER), ("win", 8.0, course(14)), ("vent", 11.0, course(11)), ("win", 10.8, course(3)),
               ("win", 13.8, course(18))]),
    "rear": ((X1, Y1), (0.0, Y1), 2.0, H, (0, 3, 6, 9, 12, 15), (3.0, 12.0),
             [("win", 13.0, 1.2), ("win", 5.6, UPPER), ("win", 1.6, UPPER), ("vent", 9.6, UPPER),
              ("win", 4.2, course(3)), ("win", 10.8, course(8)), ("vent", 7.5, course(12)), ("win", 4.8, course(15)),
              ("win", 13.6, course(10)), ("win", 1.4, course(19))]),
    "left": ((0.0, Y1), (0.0, Y0), 0.0, H, (0, 3, 6, 9, 12, 15), (3.0, 12.0),
             [("win", 3.2, UPPER), ("vent", 11.4, UPPER), ("win", 10.2, course(1)), ("win", 7.8, course(6)),
              ("win", 4.4, course(11)), ("vent", 10.5, course(14)), ("win", 1.6, course(17)),
              ("win", 13.4, course(5))]),
}
SIZES = {"sdoor": SDOOR, "entry": ENTRY, "win": WIN, "vent": VENT}
DOORS = ("sdoor", "entry")


def length(name):
    (ax, ay), (bx, by) = WALLS[name][:2]
    return abs(bx - ax) + abs(by - ay)


def hole(name, s, z):
    """The rect a picture covers on its wall, its casing included."""
    w, h = SIZES[name]
    e = CASE_D if name == "sdoor" else CASE
    return (s - w / 2 - e, s + w / 2 + e, z - (0.0 if name in DOORS else e), z + h + e)


DOOR_LAMP, CANOPY = (4.0, 4.8, 3.42, 3.56), (9.5, 11.3, 2.48, 2.62)        # on the front: s, s, z, z

# =================================================================== the stack
Z_STACK, Z_BLACK = 56.0, 44.0
LIFT = 2.0                                      # the concrete's joints

# ==================================================================== layout
FOOT_P, STRIP_P, STACK_P, SOOT_P, FELT_P, FAR_P = 18.0, 28.0, 14.0, 7.0, 6.0, 10.0
UP = ATLAS / (14 * COURSE)                      # the panels' texels per metre of height
HALF_ROUND = 6.2                                # metres round half the stack
FOOT_Y0 = 6.0
WALL_Y0 = FOOT_Y0 + FOOT * FOOT_P + 10.0
FIELD_Y0 = WALL_Y0 + STRIP * STRIP_P + 10.0
STACK_Y0 = FIELD_Y0 + STRIP * STRIP_P + 10.0
SOOT_Y0 = np.ceil(STACK_Y0 + HALF_ROUND * STACK_P + 10.0)
SOOT_X0, SOOT_W, SOOT_H = 6.0, (Z_STACK - Z_BLACK) * PPM, HALF_ROUND * SOOT_P
FELT_Y0, FELT_H = np.ceil(SOOT_Y0 + SOOT_H + 11.0), 8.0
_Y = np.ceil(FELT_Y0 + FELT_H * FELT_P + 10.0)
_e = 2 * CASE
FAR = {"front": 15.0, "right": Y1, "rear": 15.0, "left": 15.0}     # the front's holds the shaft's too
_far, _top = MK.shelves([{"far_" + n: size(H_SHAFT if n in ("front", "right") else H, FAR[n], FAR_P) for n in q}
                         for q in (("front", "rear"), ("right", "left"))], _Y)
R = dict(_far)
_x = R["far_rear"][0] + R["far_rear"][2] + 6.0
R["sdoor"] = (_x, _Y, *size(SDOOR[0] + 2 * CASE_D, SDOOR[1] + CASE_D))
_q = np.ceil(_x + R["sdoor"][2]) + 6.0
R["entry"] = (_q, _Y, *size(ENTRY[0] + _e, ENTRY[1] + CASE))
R["roofd"] = (_q, _Y + 146.0, *size(ROOFD[0] + _e, ROOFD[1] + CASE))
_c = _Y + np.ceil(R["sdoor"][3]) + 6.0
R["fl_sdoor"] = (_x, _c, *size(SDOOR[0], SDOOR_D + DF.T))
R["fl_entry"] = (_x, _c + 34.0, *size(ENTRY[0], ENTRY_D + DF.T))
R["under"] = (_x + 76.0, _c + 34.0, *size(3.6, 1.7, FAR_P))
_r, _top2 = MK.shelves([{"win": size(WIN[0] + _e, WIN[1] + _e), "vent": size(VENT[0] + _e, VENT[1] + _e)}], _top)
R.update(_r)
PATCHES = MK.patch_row(("steel", "steeld", "rail", "clad", "grate", "conc", "conct", "dark", "reveal", "edge"),
                       SOOT_Y0 + 3, x=SOOT_X0 + SOOT_W + 14)
PATCHES.update(MK.patch_row(("soffit", "lamp", "beacon", "wall", "cab", "roof"), SOOT_Y0 + 26,
                            x=SOOT_X0 + SOOT_W + 14))
PATCH_SPEC = {**MK.PATCH_SPEC, "grate": (MK.ID_CAB, 0.52, 0.85)}       # the platforms' grating
PIPE_STRIP = (_top2 + 3.0, _top2 + 11.0)        # the ladders, full rows
FLOORS = {n: DF.Floor(R["fl_" + n][0], R["fl_" + n][1], w[0], d) for n, w, d in
          (("sdoor", SDOOR, SDOOR_D), ("entry", ENTRY, ENTRY_D))}


def there_and_back(t):
    """Round the stack, 0..1, to a row of its half: no seam anywhere."""
    return 1.0 - abs(2.0 * t - 1.0)


# ================================================================== painters
def paint_foot(c):
    """A concrete kerb and darker ribbed sheet over it, lapped once and
    flashed at the top, where the panels begin."""
    p, y0, y1 = FOOT_P, FOOT_Y0, FOOT_Y0 + FOOT * FOOT_P
    MK.ribs(c, 0, ATLAS, y0 - PAD, y1 + PAD, mid=MK.ID_FOOT)
    k = y0 + KERB * p
    c.paint(0, ATLAS, y0 - PAD, k, ID_CAST, 1.0, 1.0, height=0.05)
    for i in range(8):
        x = i * 128.0
        c.mul(x, x + 128, y0 - PAD, k, 1.0 + 0.10 * (float(atlas.hash_unit(5, i)) - 0.5))
        c.mul(x, x + 1.2, y0 - PAD, k, 0.66, ao=0.75)
    c.mul(0, ATLAS, k, k + 1.0, 0.70, ao=0.75)
    z = y0 + 4.4 * p
    c.mul(0, ATLAS, z - 0.9, z, 0.70, ao=0.75)
    c.paint(0, ATLAS, y1 - 0.25 * p, y1 + PAD, MK.ID_EDGE, 1.0, 1.0, height=0.05)
    c.mul(0, ATLAS, y1 - 0.25 * p - 1.2, y1 - 0.25 * p, 0.70, ao=0.75)


def paint_panels(c, y0, mid, seed):
    """A strip of insulated panels lying on its side: up the wall is +x. A
    lipped joint under each course and shallow grooves along it."""
    q, y1 = COURSE * UP, y0 + STRIP * STRIP_P
    c.paint(0, ATLAS, y0 - PAD, y1 + PAD, mid, 1.0, 1.0, height=0.0)
    for i in range(14):
        x = i * q
        c.mul(x, x + q, y0 - PAD, y1 + PAD, 1.0 + 0.05 * (float(atlas.hash_unit(seed, i)) - 0.5))
        for g in (0.25, 0.5, 0.75):
            c.paint(x + g * q - 0.6, x + g * q + 0.6, y0 - PAD, y1 + PAD, height=-0.003)
            c.mul(x + g * q - 0.6, x + g * q + 0.6, y0 - PAD, y1 + PAD, 0.95, ao=0.92)
        c.paint(x, x + 1.4, y0 - PAD, y1 + PAD, height=-0.018)
        c.mul(x, x + 1.4, y0 - PAD, y1 + PAD, 0.62, ao=0.72)
    for a, b in ((y0 - PAD, y0 + 0.7), (y1 - 0.7, y1 + PAD)):
        c.paint(0, ATLAS, a, b, height=-0.012)
        c.mul(0, ATLAS, a, b, 0.70, ao=0.8)


def paint_stack(c):
    """Slip-formed concrete lying on its side: a joint at every lift, each
    lift a shade apart; and the black top, its own cell."""
    y0, y1 = STACK_Y0, STACK_Y0 + HALF_ROUND * STACK_P
    c.paint(0, ATLAS, y0 - PAD, y1 + PAD, ID_CAST, 1.06, 1.0, height=0.0)
    for i in range(8):
        x = i * LIFT * PPM
        c.mul(x, x + 128, y0 - PAD, y1 + PAD, 1.0 + 0.10 * (float(atlas.hash_unit(31, i)) - 0.5))
        c.paint(x, x + 1.6, y0 - PAD, y1 + PAD, height=-0.012)
        c.mul(x, x + 1.6, y0 - PAD, y1 + PAD, 0.74, ao=0.8)
    x0, y0, x1, y1 = SOOT_X0, SOOT_Y0, SOOT_X0 + SOOT_W, SOOT_Y0 + SOOT_H
    c.paint(x0 - PAD, x1 + PAD, y0 - PAD, y1 + PAD, ID_SOOT, 1.0, 1.0, height=0.0)
    for i in range(6):
        x = x0 + i * LIFT * PPM
        c.mul(x, x + 128 + (PAD if i == 5 else 0), y0 - PAD, y1 + PAD,
              1.0 + 0.16 * (float(atlas.hash_unit(37, i)) - 0.5))
        c.mul(x, x + 1.6, y0 - PAD, y1 + PAD, 0.8, ao=0.8)


def pores(c):
    """The cast concrete's pores, round on the wall though these bands are
    coarser along V than along U."""
    for y0, h, p, seed in ((FOOT_Y0, KERB * FOOT_P, FOOT_P, 41), (STACK_Y0, HALF_ROUND * STACK_P, STACK_P, 42)):
        sy, sx = c.sl(0, ATLAS, y0 - PAD, y0 + h + PAD)
        n = atlas.noise(c, seed, 0.8 * PPM / p, 0.8)[sy, sx] * (c.mid[sy, sx] == ID_CAST)
        c.shade[sy, sx] *= 1.0 + 0.045 * n
        c.height[sy, sx] += 0.0005 * n


def paint_vent(c):
    """A cased louvre."""
    a, b, lo, hi = MK.casing(c, R["vent"], CASE)
    c.paint(a, b, lo, hi, MK.ID_DARK, 1.2, 0.6, height=-0.02)
    for i in range(9):
        z = lo + (i + 0.35) * (hi - lo) / 9
        c.paint(a, b, z, z + 4.6, MK.ID_EDGE, 0.80, 0.8, height=0.0)
    m = (a + b) / 2
    c.paint(m - 2.0, m + 2.0, lo, hi, MK.ID_EDGE, 1.0, 1.0, height=0.01)


def strip_uv(name, s0, k=0):
    """Atlas pixels of the panels over (s, z): strip *name* from *s0*, its
    courses shifted by *k*, so that two side by side are not twins."""
    y0 = {"wall": WALL_Y0, "field": FIELD_Y0}[name]
    return lambda s, z: ((z - FOOT + k * COURSE) * UP, y0 + (s - s0) * STRIP_P)


def shift(wall, i):
    """The courses strip *i* of *wall* is shifted by."""
    return (3 + 5 * i + 4 * sorted(WALLS).index(wall)) % 14


def paint_far(c):
    """The far tiers' walls, whole, sampled from the pictures above. A region
    lies on its side: picture()'s first coordinate is the height."""
    def laid(name, a0, b0):
        x, y, _w, _h, p = R[name]
        return lambda z, s: (x + (s - a0) * p, y + (z - b0) * p)

    def cell(name):
        x, y, w, h = PATCHES[name]
        return lambda z, s: (0 * z + x + w / 2, 0 * s + y + h / 2)

    def rows(n, d=0.0):
        _p0, _p1, off, top, joints, field, items = WALLS[n]
        ln = length(n)
        out = [((0.0, FOOT, d, d + ln), lambda z, s: ((s - d + off) * PPM, FOOT_Y0 + z * FOOT_P))]
        for i, (a, b) in enumerate(zip(joints, joints[1:])):
            fn = strip_uv("wall", a, shift(n, i))
            out.append(((FOOT, top, d + a, d + b), lambda z, s, fn=fn: fn(s - d, z)))
            if field and field[0] <= a < field[1]:
                fn = strip_uv("field", a, shift(n, i))
                out.append(((FOOT, FIELD_TOP, d + a, d + b), lambda z, s, fn=fn: fn(s - d, z)))
        out.append(((top - COPING, top, d + joints[0], d + ln), cell("edge")))
        for i in items:
            a0, a1, b0, b1 = hole(*i)
            out.append(((b0, b1, d + a0, d + a1), laid(i[0], d + a0, b0)))
        return out

    MK.picture(c, R["far_front"], rows("front") + rows("shaft", XS) +
               [((q[2], q[3], q[0], q[1]), cell(n)) for q, n in ((DOOR_LAMP, "lamp"), (CANOPY, "edge"))])
    a, b = 0.0, YS / 2                          # the shaft's side, in the right wall's plane
    side = [((FOOT, H_SHAFT, q, q + b), lambda z, s, q=q, i=i: strip_uv("wall", q, 6 + i)(s, z))
            for i, q in enumerate((a, b))] + [((H_SHAFT - COPING, H_SHAFT, 0.0, YS), cell("edge"))]
    MK.picture(c, R["far_right"], rows("right") + side)
    for n in ("rear", "left"):
        MK.picture(c, R["far_" + n], rows(n))
    x, y, w, h, p = R["under"]                  # upright: under the stack's platform, a lamp
    MK.picture(c, R["under"], [((0.0, 3.6, 0.0, 1.7), cell("steeld")), ((1.5, 2.1, 0.6, 0.85), cell("lamp"))])


# ==================================================================== checks
def check_regions():
    rects = {k: v[:4] for k, v in R.items()}
    rects.update({"patch_" + k: r for k, r in PATCHES.items()})
    top = FELT_Y0 + FELT_H * FELT_P
    bad = atlas.region_problems({k: r for k, r in rects.items() if not k.startswith("patch_")}, ATLAS, bands_top=top)
    bad += atlas.region_problems({**{k: r for k, r in rects.items() if k.startswith("patch_")},
                                  "soot": (SOOT_X0, SOOT_Y0, SOOT_W, SOOT_H)}, ATLAS)
    if PIPE_STRIP[1] + 4 > ATLAS:
        bad.append("the ladders' strip runs off the sheet: %.0f" % PIPE_STRIP[1])
    for n, w in WALLS.items():
        for i in w[6]:
            a0, a1, b0, b1 = hole(*i)
            if b0 > FOOT and not any(a + 0.1 < a0 and a1 < b - 0.1 for a, b in zip(w[4], w[4][1:])):
                bad.append("%s: %s at %.1f, %.1f is not within a strip" % ((n,) + i))
            if (b0 < FOOT < b1) or (w[5] and w[5][0] <= i[1] <= w[5][1] and b0 < FIELD_TOP < b1):
                bad.append("%s: %s at %.1f, %.1f crosses a change of cladding" % ((n,) + i))
    if bad:
        raise ValueError("atlas layout: " + "; ".join(bad))


# =================================================================== weather
def weather(c):
    """Dirt by noise alone wherever a strip wraps; a splashed foot; soot
    running down from the black top."""
    M, w = MK, weathering.Weather(c, clean=(MK.ID_GLASS, MK.ID_LAMP, MK.ID_BEACON),
                                  steel=(MK.ID_STEEL, MK.ID_RAIL, MK.ID_HANDLE, MK.ID_CLAD))
    w.grime(0.05)
    w.fade((M.ID_WALL, ID_FIELD, M.ID_EDGE, M.ID_DOOR, M.ID_CLAD, M.ID_FOOT), 0.08, 0.02)
    y1 = FOOT_Y0 + FOOT * FOOT_P
    w.splash(0, ATLAS, FOOT_Y0, FOOT_Y0 + 2.0 * FOOT_P, (M.ID_FOOT, ID_CAST), 0.26, 0.4, 0.15, 0.6, ppm=FOOT_P)
    w.wash((M.ID_FOOT,), 0.014)
    w.runs(0, ATLAS, FOOT_Y0, y1, (M.ID_FOOT,), 0.18, 60.0)
    # rain runs on what lies on its side: along U, period and all
    runs = atlas.smoothstep(0.2, 1.6, atlas.noise(c, 51, 70.0, 1.6))
    long = atlas.smoothstep(0.1, 1.8, atlas.noise(c, 52, 160.0, 3.5))

    def lying(y0, h, ids, joint, amount, base, x0=0.0, x1=ATLAS):
        """Runs under every joint, *joint* px apart, over faint long ones."""
        sy, sx = c.sl(x0 - (PAD if x0 else 0), x1 + (PAD if x1 < ATLAS else 0), y0 - PAD, y0 + h + PAD)

        def f(Y, X, nz):
            down = joint - np.mod(X - x0, joint)            # under the joint above
            return amount * runs[sy, sx] * np.exp(-down / (0.45 * joint)) + base * long[sy, sx]
        w.add("D", x0 - (PAD if x0 else 0), x1 + (PAD if x1 < ATLAS else 0), y0 - PAD, y0 + h + PAD, f, ids)
    lying(WALL_Y0, STRIP * STRIP_P, (M.ID_WALL,), COURSE * UP, 0.09, 0.07)
    lying(FIELD_Y0, STRIP * STRIP_P, (ID_FIELD,), COURSE * UP, 0.08, 0.07)
    lying(STACK_Y0, HALF_ROUND * STACK_P, (ID_CAST,), LIFT * PPM, 0.24, 0.18)
    lying(SOOT_Y0, SOOT_H, (ID_SOOT,), LIFT * PPM, 0.10, 0.10, SOOT_X0, SOOT_X0 + SOOT_W)
    x, y, rw, rh, p = R["sdoor"]
    w.splash(x - PAD, x + rw + PAD, y, y + 1.5 * p, (M.ID_DOOR, M.ID_EDGE), 0.30, 0.45, 0.2, 0.6)
    for n in ("entry", "roofd"):
        x, y, rw, rh, p = R[n]
        w.door(x, x + rw, y, y + rh, (M.ID_DOOR, M.ID_EDGE), ppm=p)
    for f in FLOORS.values():
        DF.weather(w, f, M.ID_FLOOR, bleed=PAD)


# ================================================================== painting
def paint(ss=atlas.SS):
    """Paint once: ids, shade, AO and height. Colour comes later, per variant."""
    check_regions()
    c = atlas.Canvas(ATLAS, ss, PPM)
    paint_foot(c)
    paint_panels(c, WALL_Y0, MK.ID_WALL, 11)
    paint_panels(c, FIELD_Y0, ID_FIELD, 12)
    paint_stack(c)
    MK.felt(c, FELT_Y0, FELT_H * FELT_P)
    MK.section_door(c, R["sdoor"], *SDOOR, panels=5, lights=(0.2, 0.5, 0.8), row=3)
    MK.steel_door(c, R["entry"], CASE)
    MK.steel_door(c, R["roofd"], CASE, light=False)
    MK.window(c, R["win"], CASE, 2)
    paint_vent(c)
    for f in FLOORS.values():
        DF.paint(c, f, MK.ID_FLOOR, bleed=PAD)
    atlas.paint_patches(c, PATCHES, {n: PATCH_SPEC[n] for n in PATCHES})
    c.paint(0, ATLAS, PIPE_STRIP[0] - 3, PIPE_STRIP[1] + 4, MK.ID_RAIL, 1.0, 1.0, height=0.0)
    MK.grain(c)
    pores(c)
    weather(c)
    paint_far(c)
    c.pad()
    return c


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "export":
        for q in MK.export(ASSET, os.path.join(HERE, "export"), paint(), VARIANTS, SURFACE, FIXED,
                           dusty=(MK.ID_WALL, ID_FIELD, MK.ID_DOOR, MK.ID_EDGE, MK.ID_STEEL, MK.ID_CLAD, MK.ID_FOOT)):
            print(q)
    else:
        print(__doc__)