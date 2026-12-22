# SPDX-License-Identifier: GPL-3.0-or-later

"""van_small_glazed: the van's shape as data for scripts/car_kit.py.

numpy only, so the texture generator (van_small_atlas.py, system Python) and
build.py (Blender) read one description. The kit lofts the body through the
stations below, lays the two end grids, cuts the cells into lamps, panes and
trim by the tables, and maps every face of every tier onto the atlas rects;
`CAR` is the result (car_kit.Car).

Build frame: metres, Z up, front toward -Y, +X the driver's left, origin on
the ground at the centre of the body's plan box. Along the van, s is
measured from the front bumper (y = s - L / 2).

The van: a small glazed five-seat van, 4.45 x 1.79 x 1.83 m on a 2.75 m
wheelbase and 0.32 m wheels; class `car`. A short blunt nose (the bonnet 10
degrees, its leading edge 0.94 high), the windscreen at 31 degrees and over
it a tall roll up to a level roof 1.77 high; slab sides upright to the belt
and leaning in 14 degrees above it, three tall panes a side all the way
back; an upright tail (11 degrees) that is one lifting tailgate with one
large pane, between tall lamps on the corners. A sliding door a side behind
the front door. Unpainted black: the bumpers' lower halves (the S1 row, 0.48
and 0.47 at the ends, falling to the sill's 0.30 between the arches), a rub
strip on each door and two raised roof rails, which make up the height.
"""

import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))


def _scripts(d):
    while not os.path.isfile(os.path.join(d, "scripts", "asset_build.py")):
        parent = os.path.dirname(d)
        if parent == d:
            raise RuntimeError("no scripts/ above %s" % HERE)
        d = parent
    return os.path.join(d, "scripts")


SCRIPTS = _scripts(HERE)
if SCRIPTS not in sys.path:
    sys.path.insert(0, SCRIPTS)
import car_kit as K  # noqa: E402

ASSET = "van_small_glazed"
BODY_CLASS = "car"
PPM = 128.0
SC = 2

# ================================================================ dimensions
L = 4.45
HW = 0.895                          # half the width (1.79): the rub strips' faces
WHEEL_R, TYRE_W, TRACK = 0.32, 0.205, 1.54
S_AXLE = (0.91, 3.66)               # from the front bumper: 0.91 / 0.79 overhangs
ARCH_R, ARCH_DZ = 0.380, 0.015      # LOD1's five-sided arch clears a turned tyre
LINER_X = 0.46                      # the arch liner's inner wall
ARCH_SIDES = {0: 14, 1: 5}

# The section amidships: a slab, fullest at the S4 row, barrelled a little
# down to the sill and upright to the belt (SH); above it the panes lean in
# 14 degrees. In plan the nose tapers, the tail hardly, and the rows at arch
# height stand a little proud round the wheels.
W_MID = dict(SB=0.836, S1=0.866, S2=0.878, S3=0.886, S4=0.890, S5=0.884, SH=0.868)
# (at both ends the S4 row's width is its share between S3 and SH: see _share())
TAPER_F = dict(SB=0.030, S1=0.030, S2=0.022, S3=0.022, S4=0.0375, S5=0.040, SH=0.050)
TAPER_R = dict(SB=0.015, S1=0.012, S2=0.008, S3=0.008, S4=0.019, S5=0.022, SH=0.014)
TAPER_S = ((0.40, 1.60), (3.70, 4.30))
FLARE = dict(S1=0.006, S2=0.009, S3=0.007, S4=0.003)
FLARE_LEN = dict(S1=0.42, S2=0.42, S3=0.42, S4=0.32)
Z_MID = dict(SB=0.230, S1=0.300, S2=0.470, S3=0.620, S4=0.760)
SHOULDER = 0.130                    # the crease (S5) under the belt
Z_BLEND = dict(front=(0.40, 1.25), crease=0.95, rear=(4.03, 4.25))

# The ends, row by row: z on the centre line, z at the side (None: the
# belt's), the setback from the bumper line at the centre, the bow across
# the face, the distance D from the bumper line at which the row reaches the
# body side, and the plan corner's superellipse exponent.
#
# The nose: unpainted black from the lip to 0.48 (S1, the bumper's foremost
# line; the intake is drawn in it), a painted bumper face upright to 0.615
# with the plate on it, a short shelf, and over it the lamps: tall, from
# 0.66 to the bonnet's leading edge at 0.94, 0.11 behind the bumper, their
# heads climbing round the corner with the wing. Between the lamps the nose
# is painted, with one grille slot in it (0.73 to 0.845).
#
# The tail: black to 0.47, a painted bumper to 0.60, a shelf 0.046 deep, and
# from 0.63 the tailgate, leaning forward 11 degrees to the glass's foot at
# 1.075; tight plan corners. The lamps stand on the shelf's level, beside
# the tailgate, as tall as it.
#
# The lamps' joints (S4 at both ends) are grid rows on LOD0 and LOD1; LOD2
# cuts one taller cell at the same share, so S4 stands at that share of the
# way from S3 to SH in everything: _share().
_BELT_F, _BELT_R = 0.9614, 1.0612    # the belt where SH meets the side: belt(0.42), belt(4.204)
DRL_B = 0.25                        # the daytime strip's share of the lamps' height
JOINT_B = 0.292                     # the tail lamps' joint, a share of their height


def _share(lo, hi, b):
    """A cap row at share b of the way from row *lo* to row *hi*."""
    return tuple(p + (q - p) * b for p, q in zip(lo, hi))


_F3, _FH = (0.660, 0.720, 0.030, 0.050, 0.37, 3.3), (0.940, _BELT_F, 0.110, 0.060, 0.42, 3.3)
_R3, _RH = (0.630, 0.630, 0.052, 0.026, 0.163, 3.6), (1.075, _BELT_R, 0.135, 0.026, 0.246, 3.6)
CAP = {
    "front": dict(
        rows=dict(SB=(0.205, 0.205, 0.090, 0.035, 0.40, 3.2),
                  S1=(0.480, 0.480, 0.000, 0.045, 0.37, 3.2),
                  S2=(0.615, 0.615, 0.006, 0.048, 0.37, 3.2),
                  S3=_F3,
                  S4=_share(_F3, _FH, DRL_B),
                  S5=(0.845, 0.890, 0.078, 0.056, 0.40, 3.3),
                  SH=_FH[:1] + (None,) + _FH[2:]),
        # inner columns: R2 just outside the plate, R1 the grille slot's end, RE the
        # lamps' inner ends, leaning in toward their heads
        inner=dict(RC=0.0, R3=0.14, R2=0.272,
                   R1=dict(SB=0.40, S1=0.40, S2=0.40, S3=0.40, S4=0.40, S5=0.39, SH=0.38),
                   RE=dict(SB=0.52, S1=0.54, S2=0.55, S3=0.56, S4=0.56 - 0.12 * DRL_B, S5=0.48,
                           SH=0.44)),
        outer=dict(K3=15.0, GT=30.0, K2=47.0, GB=64.0, K1=79.0),
        rise={}, rise_default=2.4),
    "rear": dict(
        rows=dict(SB=(0.260, 0.260, 0.070, 0.025, 0.240, 3.4),
                  S1=(0.470, 0.470, 0.000, 0.032, 0.200, 3.4),
                  S2=(0.600, 0.600, 0.006, 0.032, 0.200, 3.4),
                  S3=_R3,
                  S4=_share(_R3, _RH, JOINT_B),
                  S5=(0.930, 0.931, 0.108, 0.026, 0.219, 3.6),
                  SH=_RH[:1] + (None,) + _RH[2:]),
        # inner columns: R2 just outside the plate, RE the tailgate's shut line: the
        # lamps' inner edge, and over them the glass's lower corner
        inner=dict(RC=0.0, R3=0.13, R2=0.272, R1=0.45,
                   RE=dict(SB=0.60, S1=0.60, S2=0.60, S3=0.66, S4=0.66, S5=0.66, SH=0.66)),
        outer=dict(K3=15.0, GT=30.0, K2=47.0, GB=64.0, K1=79.0),
        rise={}, rise_default=4.0),
}
FLUSH = {}                          # S1 stands on both bumper lines, and every tier keeps it

PLATE_W, PLATE_H = 0.52, 0.11
PLATE_Z = {"front": (0.493, 0.603), "rear": (0.785, 0.895)}     # the rear one on the tailgate
PLATE_DEPTH = 0.012

# ---------------------------------------------------------------- cap cells
REFLECTOR = (0.640, 0.800, 0.505, 0.545)    # the bumper's red reflectors: x0, x1, z0, z1 (LOD0)
_IN, _OUT, _CORNER = ("K3", "GT"), ("K2", "GB"), ("K1", "SIDE")
_SLOT = ("R2", "R1")
CAP_CELLS = {
    "front": [
        # the grille: one slim slot in the painted nose, clear of the lamps
        dict(rows=("S4", "S5"), co=_SLOT, kind="grille"),
        dict(rows=("S4", "SH"), cols=("RC", "RE"), inset=(0.0, 0.78, 0.0, 0.5), kind="grille"),
        # LOD2: the slot as a band of the nose's middle cell, 3 quads for 5
        dict(rows=("S3", "SH"), cols=("RC", "RE"),
             stack=((DRL_B, "paint"), (0.625, "grille"), (1.0, "paint"))),
        # the lamps, tall: one straight daytime strip along the foot; over it
        # the high beam inboard and the low beam outboard; the indicator up
        # the corner, carried back onto the wing by the tube's first cell
        dict(rows=("S3", "S4"), co=_IN + _OUT, kind=("lamp", 9)),
        dict(rows=("S3", "S4"), co=_CORNER, kind="ind"),
        dict(rows=("S4", "S5"), co=_IN, kind=("lamp", 8)),
        dict(rows=("S5", "SH"), co=_IN, kind=("lamp", 8)),
        dict(rows=("S4", "S5"), co=_OUT, kind=("lamp", 7)),
        dict(rows=("S5", "SH"), co=_OUT, kind=("lamp", 7)),
        dict(rows=("S4", "S5"), co=_CORNER, kind="ind"),
        dict(rows=("S5", "SH"), co=_CORNER, kind="ind"),
        # the far tiers: the beams' two rows as one
        dict(rows=("S4", "SH"), co=("GT",), kind=("lamp", 8)),
        dict(rows=("S4", "SH"), co=("GB",), kind=("lamp", 7)),
        dict(rows=("S4", "SH"), co=("SIDE",), kind="ind"),
        dict(rows=("S3", "SH"), co=("GT",), split_b=(DRL_B, ("lamp", 9), ("lamp", 8))),
        dict(rows=("S3", "SH"), co=("GB",), split_b=(DRL_B, ("lamp", 9), ("lamp", 7))),
        dict(rows=("S3", "SH"), co=("SIDE",), kind="ind"),
    ],
    "rear": [
        # a red reflector in each end of the painted bumper (LOD0 only)
        dict(rect=REFLECTOR, kind="reflector", other="reflector", levels=(0,),
             other_levels=(0,)),
        # the lamps, tall and upright beside the tailgate, in two parts with a
        # level joint (the S4 row): the tail and brake lamp over the reverse
        # lamp (inboard) and the indicator; round the corner, the full
        # height, the tail lamp
        dict(rows=("S3", "S4"), co=_IN, kind=("lamp", 6)),
        dict(rows=("S3", "S4"), co=_OUT, kind="ind"),
        dict(rows=("S3", "S4"), co=_CORNER, kind=("lamp", 1)),
        dict(rows=("S4", "S5"), co=_IN + _OUT, kind=("lamp", 3)),
        dict(rows=("S5", "SH"), co=_IN + _OUT, kind=("lamp", 3)),
        dict(rows=("S4", "S5"), co=_CORNER, kind=("lamp", 1)),
        dict(rows=("S5", "SH"), co=_CORNER, kind=("lamp", 1)),
        # the far tiers
        dict(rows=("S4", "SH"), co=("GT", "GB"), kind=("lamp", 3)),
        dict(rows=("S4", "SH"), co=("SIDE",), kind=("lamp", 1)),
        dict(rows=("S3", "SH"), co=("GT",), split_b=(JOINT_B, ("lamp", 6), ("lamp", 3))),
        dict(rows=("S3", "SH"), co=("GB",), split_b=(JOINT_B, "ind", ("lamp", 3))),
        dict(rows=("S3", "SH"), co=("SIDE",), kind=("lamp", 1)),
    ],
}

# ================================================================ profiles
# The belt: 0.92 at the lamps' heads, 1.03 at the A-pillar's foot, and from
# the front door back nearly level at 1.05 to 1.06.
BELT = ((0.30, 0.950), (0.46, 0.965), (0.70, 0.984), (0.91, 0.998), (1.10, 1.012),
        (1.35, 1.030), (1.90, 1.046), (2.40, 1.054), (3.40, 1.060), (4.10, 1.062),
        (4.45, 1.060))
# the bonnet's centre line: rolling up from its leading edge, then about 10
# degrees to the cowl
BONNET_C = ((0.110, 0.940), (0.150, 0.962), (0.24, 0.980), (0.45, 1.006), (0.75, 1.052),
            (0.98, 1.090), (1.05, 1.100))
BONNET_CROWN = 0.090
# the roof: rolling up from the windscreen's head to 1.77, and level from
# there to the tailgate's hinge
ROOF_C = ((1.85, 1.570), (1.95, 1.628), (2.10, 1.700), (2.28, 1.752), (2.45, 1.768),
          (2.80, 1.770), (3.60, 1.766), (4.06, 1.756), (4.13, 1.748))
GT_Z = 1.600                        # the side glass's head behind the front door
_LEAN = 0.267                       # the panes' lean: x per metre of height (14.9 degrees)
A_GT_TOP_Z = 1.487
GLASS_TOP = ((2.00, 1.487), (2.12, 1.560), (2.28, 1.596), (2.45, GT_Z), (4.06, GT_Z))
ROOF_CROWN = dict(RE=-0.045, R1=-0.016, R2=-0.007, R3=-0.002, RC=0.0)
ROOF_X = dict(R1=0.50, R2=0.34, R3=0.17, RC=0.0)
ROOF_EDGE = ((1.87, 0.640), (2.30, 0.668), (4.06, 0.668))
ROOF_SPARE = ("R2", "R3")
ROOF_STATIONS = ("H1", "B1", "B2", "C1", "C2", "D1", "RL", "RK", "RG")
GT_X = 0.722                        # the side glass's head: the roof is 1.44 wide there
# The side glass's foot stands in the pane's own plane over the belt, so
# the painted strip under the waist seal continues the glass: the far tiers'
# panes, which run down to the belt, keep LOD0's normals.
GB_X = (0.862, 0.010)
GB_LIFT = 0.040
SCREEN = dict(bulge=0.016, normal=(0.513, 0.858), bow=0.010,
              k={"GT": 0.0, "RE": 0.0, "R1": 0.75, "R2": 0.95, "R3": 1.0, "RC": 1.0})

# ================================================================ stations
BONNET_F = (0.24, 0.58, 0.955)
ROLL_F = 0.04
ROLL_SIDE = dict(SB=0.06, S1=0.06, S2=0.06, S3=0.06, S4=0.06, S5=0.06, SH=0.10)
# The A-pillar: a band of constant width beside the windscreen's side edge
# (RE from the cowl to the header, 31 degrees in side view); the side
# glass's front edge (GT) runs parallel to it, A_PILLAR behind.
A_PILLAR = 0.095
_RE0, _RE1 = (1.100, 1.065), (1.885, 1.535)
A_GT_BASE_Z = 1.062
A_GT_BASE = K.pillar_s(_RE0, _RE1, A_PILLAR, A_GT_BASE_Z)
A_GT_TOP = K.pillar_s(_RE0, _RE1, A_PILLAR, A_GT_TOP_Z)
# the pillars' edges, s: the B-pillar (upright), the bar between the sliding
# door's pane and the third one, and the third pane's rear edge, which leans
# forward with the tail
PANES = dict(B1=2.275, B2=2.445, C1=3.330, C2=3.430)
D_FOOT, D_HEAD = 4.080, 4.030
# the tail over the lamps: the glass's head and its upper corner, and round
# the corner the two rows that are the D-pillar's rounding (x, s, z)
GLASS_HEAD = (4.207, 1.655)
GLASS_FOOT = (L - 0.135, 1.075)
_RG = dict(GB=(0.724, 4.128, 1.595), GT=(0.682, 4.160, 1.625), RE=(0.600, 4.185, 1.640),
           R1=(0.500, 4.197, 1.652))
_RK = dict(RE=(0.622, 4.158, 1.676), R1=(0.500, 4.178, 1.696), RC=(0.0, 4.188, 1.708))
_RL = dict(RE=(0.645, 4.095, 1.706), R1=(0.500, 4.122, 1.733), RC=(0.0, 4.130, 1.748))


def _gt(car, s, ds=0.0):
    """The side glass's head at s (its point at s + ds), in the panes' plane."""
    z = car.glass_top(s)
    return (GT_X + (GT_Z - z) * _LEAN, s + ds, z)


def _lerp(a, b, f):
    return tuple(p + (q - p) * f for p, q in zip(a, b))


def stations(car):
    """Every LOD0 station as (name, {row: (x, s, z)}) for the x >= 0 half,
    front to rear."""
    hw, belt, gb, gb_x = car.hw, car.belt, car.gb, car.gb_x
    side_part, roof_part = car.side_part, car.roof_part
    st = []
    f0 = car.cap_station("front")
    cw = side_part(1.09)
    cw.update(GB=(min(0.848, hw("SH", 1.14) - 0.010), 1.14, belt(1.14) + 0.010),
              GT=(0.836, A_GT_BASE, A_GT_BASE_Z),
              RE=(0.700, 1.100, 1.065), R1=(0.52, 1.072, 1.083), R2=(0.35, 1.058, 1.094),
              R3=(0.175, 1.052, 1.099), RC=(0.0, 1.05, 1.100))
    hd = side_part(1.87)
    hd.update(GB=gb(1.87), GT=(GT_X + (GT_Z - A_GT_TOP_Z) * _LEAN, A_GT_TOP, A_GT_TOP_Z),
              RE=(0.640, 1.885, 1.535), R1=(0.50, 1.870, 1.552), R2=(0.34, 1.860, 1.563),
              R3=(0.17, 1.852, 1.568), RC=(0.0, 1.85, 1.570))
    st.append(("F0", f0))
    st.append(("FR", car.roll(f0, cw, ROLL_F, ROLL_SIDE)))
    for k, f in enumerate(BONNET_F):
        st.append(("F%d" % (k + 1), car.bonnet(f0, cw, f)))
    st.append(("CW", cw))
    st.append(("A1", car.screen(cw, hd, 1.0 / 3.0, 1.46, 0.28)))
    st.append(("HD", hd))
    # the roof's roll over the header, then the pillars
    for name, s in (("H1", 2.12),) + tuple(PANES.items()):
        d = side_part(s)
        d.update(GB=gb(s), GT=_gt(car, s))
        d.update(roof_part(s))
        st.append((name, d))
    # the third pane's rear edge
    d1 = side_part(4.06)
    d1.update(GB=(gb_x(D_FOOT), D_FOOT, belt(D_FOOT) + car.GB_LIFT), GT=_gt(car, 4.06, D_HEAD - 4.06))
    d1.update(roof_part(4.06))
    st.append(("D1", d1))
    # the roof's rear edge (RL), the roll's foot over the glass (RK: the
    # strip under it carries the stop lamp) and the glass's head (RG). The
    # glass rows run on down the tail; GB and GT climb the D-pillar from the
    # pane's rear edge to the tail's upper corner and come down it as the
    # corner's rounding, to the lamps' heads.
    rg = side_part(4.165)
    rg.update(_RG, RC=(0.0,) + GLASS_HEAD)
    rl, rk = side_part(4.110), side_part(4.140)
    rl.update(_RL, GB=_lerp(d1["GB"], rg["GB"], 0.40), GT=_lerp(d1["GT"], rg["GT"], 0.45))
    rk.update(_RK, GB=_lerp(d1["GB"], rg["GB"], 0.72), GT=_lerp(d1["GT"], rg["GT"], 0.80))
    st += [("RL", rl), ("RK", rk), ("RG", rg)]
    st.append(("R0", car.cap_station("rear")))
    return st


# ================================================================ tube cells
TUBE_CELLS = [
    # the headlamp's head on the wing, the indicator's
    dict(hi="SH", seg=("F0", "FR"), levels=(0, 1), kind="ind"),
]
COWL_SEG = ("F3", "CW")
# the bonnet's stations, and the tail's: the D-pillar's rear face beside the
# glass and the roll over it map by their own facing, not on the side
FLAT_STATIONS = ("F0", "FR", "F1", "F2", "F3", "RL", "RK", "RG")
_G33, _G34 = ("glass", 33), ("glass", 34)
_SIDE = {("CW", "A1"): "sail", ("A1", "HD"): _G33, ("HD", "H1"): _G33, ("H1", "B1"): _G33,
         ("B1", "B2"): "pillar", ("B2", "C1"): _G34, ("C1", "C2"): "pillar", ("C2", "D1"): _G34}
SIDE_GLASS = {0: _SIDE, 1: {**_SIDE, ("CW", "HD"): _G33},
              2: {("CW", "HD"): _G33, ("HD", "B2"): _G33, ("B2", "RL"): _G33}}
TOP_GLASS = {("CW", "A1"): ("glass", 32), ("A1", "HD"): ("glass", 32),
             ("CW", "HD"): ("glass", 32), ("RG", "R0"): ("glass", 35),
             ("RL", "R0"): ("glass", 35)}       # LOD2: the tail from the roof's edge down
# the high-mounted stop lamp in the strip over the tailgate's glass, 0.17
# either side of the centre line
STOP_LAMP = dict(seg=("RK", "RG"), kind=("lamp", 2), half=0.170,
                 a=((0.12, 0.88), (0.20, 0.80)))

# ================================================================ tiers
_CAP0 = (K.SIDE_ROWS, tuple(r for r in K.TOP_ROWS if r != "R3"))
_COLS = ("GB", "GT", "RE", "RC")
_CAP1 = ("SB", "S1", "S3", "S4", "SH")
_CAP2 = ("SB", "S1", "S3", "SH")
TIERS = {
    0: (None, [r for r in K.ROWS if r not in K.CAP_ONLY and r != "R3"],
        {"front": _CAP0, "rear": _CAP0}),
    1: (["F0", "CW", "HD", "H1", "B1", "B2", "C1", "C2", "D1", "RL", "RK", "RG", "R0"],
        ("SB", "S1", "S4", "SH", "GT", "RE", "RC"),
        {"front": (_CAP1, _COLS), "rear": (_CAP1, _COLS)}),
    # LOD2 keeps the roll over the screen (B2) and the roof's rear edge (RL),
    # so the roof stays level and the tail upright
    2: (["F0", "CW", "HD", "B2", "RL", "R0"], ("SB", "S1", "SH", "GT", "RC"),
        {"front": (_CAP2, _COLS), "rear": (_CAP2, _COLS)}),
}
_ENDS = ("RC", "SIDE")
STRIP_COLS = {(2, "front", "SB"): _ENDS, (2, "rear", "SB"): _ENDS,
              (2, "front", "S1"): _ENDS, (2, "rear", "S1"): _ENDS,
              (1, "front", "SB"): _ENDS, (1, "rear", "SB"): _ENDS}
WIDE_SILL = {2: HW}
CREASE = {0: ("F2", "D1")}

# LOD3: the side profile, extruded across the width. The short nose, the
# screen and the roll over it, the level roof and the upright tail; the
# lower strip is the bumpers' black and the wheels.
LOD3_PROFILE = [(0.0, 0.48, "paint"), (0.12, 0.94, "paint"), (1.05, 1.10, "lod3_glass"),
                (1.85, 1.57, "paint"), (2.35, 1.770, "paint"), (4.15, 1.752, "lod3_glass"),
                (4.315, 1.075, "paint"), (4.45, 0.47, "lod3_under"), (4.38, 0.26, "lod3_under"),
                (3.66, 0.0, "lod3_under"), (0.91, 0.0, "lod3_under")]
LOD3_SIDES = [((2, 3, 4, 5, 6), "lod3_glass"), ((7, 8, 9, 10, 0), "lod3_under"),
              ((0, 1, 2, 6, 7), "paint")]

# ================================================================ atlas layout
# rects (x, y, w, h) in atlas pixels, V up
R_SIDE_L = (32, 32, 580, 224)
R_SIDE_R = (32, 264, 580, 224)
R_TOP = (32, 500, 580, 120)
R_GLASS_SIDE = (32, 632, 396, 84)
R_GLASS_BAND = (32, 724, 396, 84)
R_GLASS_WS = (32, 816, 224, 134)
R_GLASS_TG = (432, 632, 204, 96)
R_FRONT = (640, 32, 124, 108)
R_REAR = (640, 152, 124, 204)
R_PLATE = (880, 304, 80, 24)
R_WHEEL_FACE = (800, 32, 192, 192)
R_TREAD = (772, 240, 248, 40)
R_SAIL = (272, 872, 32, 32)
R_UNDER = (312, 872, 56, 56)
R_RAIL = (376, 872, 32, 32)
R_MIRROR_GLASS = (416, 872, 24, 24)
R_FLAT_PAINT = (448, 872, 32, 32)
R_REFLECTOR = (488, 872, 24, 24)
R_WHEEL_INNER = (520, 872, 48, 48)
R_L3_PAINT = (448, 944, 64, 64)
R_L3_GLASS = (512, 944, 64, 64)
R_L3_UNDER = (576, 944, 64, 64)
LENS_PPM = 224.0
# (the tail's corner lens is 0.45 m tall: the cells are taller than the kit's)
LENS_CELL = (128, 120)
LENS_MAX = (120, 112)
LENS_CELLS = [(640 + 128 * i, 384 + 120 * j) for j in range(5) for i in range(3)]
R_FOGLAMP = LENS_CELLS[-1][0] + 32, LENS_CELLS[-1][1] + 28, 64, 64
_TG = (GLASS_HEAD[0] - GLASS_FOOT[0], GLASS_HEAD[1] - GLASS_FOOT[1])
_TGN = math.hypot(*_TG)
PROJ = dict(front_z=0.17, rear_z=0.20, under=(1.1, 2.2), glass_side=(1.07, 1.00),
            glass_ws=((1.05, 1.10), (0.858, 0.513)),
            glass_tg=(GLASS_FOOT, (_TG[0] / _TGN, _TG[1] / _TGN)))

# ================================================================ wheels
# a 15 inch rim under a tall sidewall
WHEEL_PROFILE = {
    0: [(-TYRE_W / 2, WHEEL_R), (0.078, WHEEL_R), (TYRE_W / 2, 0.292), (0.1035, 0.205),
        (0.082, 0.193), (0.094, 0.066)],
    1: [(-TYRE_W / 2, WHEEL_R), (TYRE_W / 2, WHEEL_R)],
}
WHEEL_SIDES = {0: 16, 1: 8}
TREAD_SEGS = {0: (0, 2), 1: (0, 1)}
AXLE_SIDES = 3                      # LOD2's wheels: a three-sided bar, a corner down

# ================================================================ mirrors
# upright housings, tall for their reach (0.113 a side)
MIRROR_C = (1.455, 1.140)                  # housing centre (s, z)
MIRROR_SECTION = {     # (ds, dz) round the housing, the mirror's face between last and first
    0: [(0.050, -0.076), (0.012, -0.090), (-0.030, -0.080), (-0.054, -0.040), (-0.058, 0.020),
        (-0.040, 0.070), (0.000, 0.088), (0.050, 0.082)],
    1: [(0.050, -0.078), (-0.004, -0.090), (-0.046, -0.055), (-0.058, 0.015),
        (-0.036, 0.074), (0.050, 0.084)],
}
_ARM = (1.425, 1.092)
MIRROR_LOFT = {   # x, scale, centre (s, z): a slim arm, then the housing, rounded at its end
    0: [(0.800, 0.30, _ARM), (0.862, 0.30, _ARM), (0.874, 0.80, MIRROR_C),
        (0.892, 0.98, MIRROR_C), (0.962, 1.0, MIRROR_C), (0.999, 0.84, MIRROR_C),
        (1.008, 0.52, MIRROR_C)],
    1: [(0.800, 0.80, MIRROR_C), (1.008, 0.46, MIRROR_C)],
}
MIRROR_GLASS_SEG = {0: (3, 4), 1: (0,)}

# ================================================================ extras
# The rub strips: an unpainted moulding on each door, standing proud to the
# body's full width (HW), each a closed bar of its own on the kit's dark
# patch, so no painted face carries black. LOD1 has one bar a side.
RUB_Z = (0.505, 0.615)
RUB_S = {0: ((1.40, 1.86, 2.385), (2.455, 2.85, 3.235)), 1: ((1.40, 2.32, 3.235),)}
RUB_IN = 0.030                      # the bar's back, inside the skin


def rub_strips(car, level):
    """The rub strips of *level* as face lists: bars through RUB_S, their
    outer faces on the body's full width and chamfered at both ends."""
    out = []
    z0, z1 = RUB_Z
    for sign in (1, -1):
        for ss in RUB_S[level]:
            secs = []
            for k, s in enumerate(ss):
                end = k in (0, len(ss) - 1)
                xo = car.HW - (0.008 if end else 0.0)
                xi = car.HW - RUB_IN
                dz = 0.008 if end else 0.0
                secs.append([car.P(sign * xi, s, z0 + dz), car.P(sign * xo, s, z0 + dz),
                             car.P(sign * xo, s, z1 - dz), car.P(sign * xi, s, z1 - dz)])
            quads = [secs[0][::-1], secs[-1]]
            for a, b in zip(secs[:-1], secs[1:]):
                quads += [[a[k], b[k], b[(k + 1) % 4], a[(k + 1) % 4]] for k in range(4)]
            if sign < 0:
                quads = [q[::-1] for q in quads]
            out.append([K.Face(q, "rail", smooth=False, island="rail") for q in quads])
    return out


# raised roof rails on sunk feet: with them the van is 1.83 high
RAIL_X = 0.560
RAIL_SECTION = {0: [(0.014, 0.0), (0.009, 0.036), (-0.009, 0.036), (-0.014, 0.0)],
                1: [(0.014, 0.0), (0.0, 0.036), (-0.014, 0.0)]}
RAIL_STATIONS = {0: [(2.46, -0.050), (2.56, 0.038), (3.86, 0.038), (3.96, -0.050)],
                 1: [(2.46, -0.050), (2.56, 0.038), (3.86, 0.038), (3.96, -0.050)]}
EXTRAS = {0: (rub_strips, "rails", "wiper"), 1: (rub_strips, "rails")}
WIPER = dict(x=(-0.05, 0.40), foot="R0", head="RG", at=0.10, off=0.014, half=(0.012, 0.007),
             pivot=0.035, reach=0.17)

CAR = K.Car(sys.modules[__name__])
