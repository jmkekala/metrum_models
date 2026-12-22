# SPDX-License-Identifier: GPL-3.0-or-later

"""sedan_compact: the car's shape as data for scripts/car_kit.py.

numpy only, so the texture generator (sedan_atlas.py, system Python) and
build.py (Blender) read one description. The kit lofts the body through the
stations below, lays the two end grids, cuts the cells into lamps, panes and
trim by the tables, and maps every face of every tier onto the atlas rects;
`CAR` is the result (car_kit.Car).

Build frame: metres, Z up, front toward -Y, +X the driver's left, origin on
the ground at the centre of the body's plan box. Along the car, s is
measured from the front bumper (y = s - L / 2).

The car: a four-door compact saloon, 4.485 x 1.78 x 1.44 m on a 2.68 m
wheelbase, in three boxes. A bonnet climbing to a cowl 1.10 behind the
bumper, a windscreen at 25 degrees, a roof highest over the front seats
that ends over the rear axle's front, a rear glass lying 23 degrees from
level down to a notch 3.90 behind the bumper, and a level boot deck 0.48
long at 1.07, ending in a low lip over a tail that leans forward from the
bumper. Two side panes a side: the rear door's glass ends on an edge that
leans forward to the roof, and behind it a broad painted pillar runs
unbroken from the roof down to the boot's shoulder, the rear glass set in
from the body side.
"""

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

ASSET = "sedan_compact"
BODY_CLASS = "car"
PPM = 128.0
SC = 2

# ================================================================ dimensions
L = 4.485
HW = 0.89                           # half the body width (1.78)
WHEEL_R, TYRE_W, TRACK = 0.32, 0.205, 1.53
S_AXLE = (0.845, 3.525)             # from the front bumper: 0.845 / 0.96 overhangs
ARCH_R, ARCH_DZ = 0.378, 0.015      # arch opening, its centre above the axle
LINER_X = 0.46                      # the arch liner's inner wall

# SD, the doors' extra row under the shoulder crease, from the cowl to the
# rear door's rear edge
DOOR_STATIONS = ("CW", "A1", "HD", "B1", "B2", "C1", "C2")
DOOR_DROP, DOOR_SWELL = 0.050, 0.006

# The section amidships: fullest under the shoulder crease (S5), barrelled
# down to the sill, leaning in above the crease to the belt (SH). In plan
# the body tapers toward both ends, at the tail the shoulder and the belt
# most (the boot is narrower than the cabin), and the rows at arch height
# stand proud round the wheels.
W_MID = dict(SB=0.819, S1=0.851, S2=0.841, S3=0.872, S4=0.880, S5=0.873, SH=0.831)
TAPER_F = dict(SB=0.026, S1=0.027, S2=-0.012, S3=0.004, S4=0.012, S5=0.024, SH=0.036)
TAPER_R = dict(SB=0.015, S1=0.012, S2=0.006, S3=0.008, S4=0.020, S5=0.034, SH=0.045)
TAPER_S = ((0.45, 1.70), (3.05, 4.20))
FLARE = dict(S1=0.008, S2=0.021, S3=0.022, S4=0.022, S5=0.010)
FLARE_LEN = dict(S1=0.42, S2=0.42, S3=0.42, S4=0.32, S5=0.32)
Z_MID = dict(SB=0.210, S1=0.305, S2=0.40, S3=0.60, S4=0.768)
SHOULDER = 0.075                    # the crease (S5) under the belt
Z_BLEND = dict(front=(0.38, 1.20), crease=0.90, rear=(3.70, 4.12))

# The ends, row by row: z on the centre line, z at the side (None: the
# belt's), the setback from the bumper line at the centre, the bow across
# the face, the distance D from the bumper line at which the row reaches the
# body side, and the plan corner's superellipse exponent.
#
# The nose: the bumper fullest at 0.555 over one wide intake (0.265 to
# 0.405) and the plate; a short shelf, then the lamps, slim and swept:
# their feet climb from 0.625 at the centre line round the corner
# to the shoulder crease, under the bonnet's leading edge 0.12 behind the
# bumper. Between the lamps the nose is painted, and a grille that narrows
# toward its foot is let into it.
#
# The tail: the bumper fullest at 0.50, its top (the boot lid's foot) at
# 0.625; the lid leans forward to the lamps' feet at 0.845 and their heads
# at 1.015, and stands nearly upright from there to its lip at 1.068, 0.098
# ahead of the bumper line: the boot deck's trailing edge. Lamps' feet and
# heads stay level round the corner; the head runs on as the shoulder crease.
CAP = {
    "front": dict(
        rows=dict(SB=(0.180, 0.180, 0.100, 0.035, 0.38, 3.4),
                  S1=(0.265, 0.265, 0.040, 0.040, 0.37, 3.6),
                  S2=(0.405, 0.400, 0.004, 0.045, 0.36, 3.8),
                  S3=(0.555, 0.550, 0.000, 0.045, 0.36, 3.8),
                  S4=(0.590, 0.665, 0.022, 0.050, 0.38, 3.6),
                  S5=(0.625, 0.725, 0.062, 0.060, 0.42, 3.2),
                  SH=(0.785, None, 0.118, 0.070, 0.44, 3.2)),
        # inner columns: R1 the grille's slanted end, RE the lamps' inner ends
        # and, lower down, the intake's ends
        inner=dict(RC=0.0, R3=0.14, R2=0.272,
                   R1=dict(SB=0.40, S1=0.40, S2=0.40, S3=0.36, S4=0.33, S5=0.335, SH=0.41),
                   RE=dict(SB=0.50, S1=0.52, S2=0.52, S3=0.50, S4=0.48, S5=0.47, SH=0.455)),
        outer=dict(K3=20.0, GT=38.0, K2=54.0, GB=68.0, K1=80.0),
        rise=dict(S4=3.0, S5=2.4), rise_default=2.2),
    "rear": dict(
        rows=dict(SB=(0.245, 0.245, 0.060, 0.030, 0.29, 3.0),
                  S1=(0.325, 0.325, 0.016, 0.040, 0.29, 3.0),
                  S2=(0.500, 0.500, 0.000, 0.045, 0.30, 3.0),
                  S3=(0.625, 0.630, 0.018, 0.045, 0.31, 3.0),
                  S4=(0.845, 0.855, 0.050, 0.045, 0.33, 3.0),
                  S5=(1.015, 1.000, 0.088, 0.040, 0.36, 3.2),
                  SH=(1.068, None, 0.098, 0.030, 0.40, 4.0)),
        # inner columns: R1 the lamps' inner ends on the lid, RE the lid's
        # shut line (through the lamps, and in to the bumper's top)
        inner=dict(RC=0.0, R3=0.13, R2=0.272, R1=0.40,
                   RE=dict(SB=0.575, S1=0.575, S2=0.575, S3=0.52, S4=0.56, S5=0.56, SH=0.60)),
        outer=dict(K3=12.0, GT=24.0, K2=48.0, GB=62.0, K1=77.0),
        rise={}, rise_default=2.0),
}
FLUSH = {(2, "front"): "S1", (2, "rear"): "S1"}
FLUSH_AS = {"front": "S3", "rear": "S2"}

PLATE_W, PLATE_H = 0.52, 0.11
PLATE_Z = {"front": (0.428, 0.538), "rear": (0.858, 0.968)}     # the rear one on the lid
PLATE_DEPTH = 0.012

# ---------------------------------------------------------------- cap cells
DRL_B = 0.74              # the beams' share of the lamp's height, under the daytime strip
GRILLE = (0.10, 0.90)     # the grille's share of the band between the lamps
LID_A = 0.48              # the lid lamp: the reverse lamp's share of its width, from the inside
REFLECTOR = (0.430, 0.560, 0.405, 0.437)    # the bumper's red reflectors: x0, x1, z0, z1 (LOD0)
CAP_CELLS = {
    "front": [
        # the intake: one wide opening
        dict(rows=("S1", "S2"), co=("R2", "R1", "RE"), kind="intake"),
        # the band under the bonnet's edge: the grille in the painted nose,
        # a painted post either side, then each lamp from its inner end out:
        # high beam, low beam, the indicator in the swept tip; one straight
        # daytime strip along the head of both beams
        dict(hi="SH", co=("R2", "R1"), inset=(0.0, 1.0) + GRILLE, kind="grille"),
        dict(hi="SH", co=("RE",), kind="paint"),
        dict(hi="SH", co=("K3", "GT"), split_b=(DRL_B, ("lamp", 8), ("lamp", 9))),
        dict(hi="SH", co=("K2", "GB"), split_b=(DRL_B, ("lamp", 7), ("lamp", 9))),
        dict(hi="SH", co=("K1", "SIDE"), kind="ind"),
    ],
    "rear": [
        # a red reflector low in each corner of the bumper (LOD0 only)
        dict(rect=REFLECTOR, kind="reflector", other="reflector", levels=(0,),
             other_levels=(0,)),
        # wide two-part lamps, one band. On the lid (from R1 out to the RE
        # column, its shut line) the reverse lamp and the indicator; on the
        # wing the tail and brake lamp; and the tail lamp round the corner.
        # Every cut is on a column or a share of one cell every tier keeps,
        # so the far tiers carry the same lenses exactly.
        dict(rows=("S4", "S5"), cols=("R1", "RE"), split_a=(LID_A, ("lamp", 6), "ind")),
        dict(rows=("S4", "S5"), co=("K3", "GT", "K2", "GB"), kind=("lamp", 3)),
        dict(rows=("S4", "S5"), co=("K1", "SIDE"), kind=("lamp", 1)),
    ],
}

# ================================================================ profiles
# The belt: 0.93 at the A-pillar's foot, 1.02 at the rear door's rear edge,
# and on, almost level, as the boot's shoulder to the tail.
BELT = ((0.30, 0.800), (0.46, 0.816), (0.62, 0.830), (0.86, 0.853), (1.00, 0.876),
        (1.12, 0.897), (1.30, 0.917), (1.45, 0.928), (3.40, 1.022), (3.80, 1.036),
        (4.15, 1.042), (4.45, 1.038))
# the bonnet's centre line: rolling up from its leading edge, then about 13
# degrees to the cowl
BONNET_C = ((0.118, 0.785), (0.170, 0.811), (0.25, 0.836), (0.40, 0.871), (0.70, 0.934),
            (0.95, 0.981), (1.10, 1.000))
BONNET_CROWN = 0.100
# the roof: 1.44 over the front seats, falling to the rear glass's head
ROOF_C = ((1.95, 1.388), (2.25, 1.428), (2.46, 1.440), (2.75, 1.436), (3.00, 1.413),
          (3.16, 1.390), (3.27, 1.362))
A_GT_TOP_Z = 1.322
GLASS_TOP = ((2.07, 1.322), (2.35, 1.336), (2.80, 1.333), (3.10, 1.312), (3.31, 1.290),
             (3.40, 1.278))
ROOF_CROWN = dict(RE=-0.050, R1=-0.022, R2=-0.010, R3=-0.003, RC=0.0)
ROOF_X = dict(R1=0.50, R2=0.34, R3=0.17, RC=0.0)
ROOF_EDGE = ((1.95, 0.615), (2.80, 0.615), (3.10, 0.604), (3.30, 0.585))
ROOF_SPARE = ("R2", "R3")
ROOF_STATIONS = ("B1", "B2", "C1", "C2", "RG", "GF", "DK")
GT_X = 0.648                        # the side glass's head: 22 degrees of tumblehome
# The side glass's foot stands in the pane's own plane over the belt, so
# the painted strip under the waist seal continues the glass: the far tiers'
# panes, which run down to the belt, keep LOD0's normals.
GB_X = (0.828, 0.020)
GB_LIFT = 0.040
DECK_LIFT = 0.012                   # behind the cabin the row is the boot's shoulder
SCREEN = dict(bulge=0.016, normal=(0.415, 0.910), bow=0.010,
              k={"GT": 0.0, "RE": 0.0, "R1": 0.75, "R2": 0.95, "R3": 1.0, "RC": 1.0})

# ================================================================ stations
BONNET_F = (0.20, 0.47, 0.70, 0.955)
ROLL_F = 0.04
ROLL_SIDE = dict(SB=0.06, S1=0.06, S2=0.06, S3=0.06, S4=0.06, S5=0.06, SH=0.10)
# The A-pillar: a band of constant width beside the windscreen's side edge
# (RE from the cowl to the header, 25 degrees in side view); the side
# glass's front edge (GT) runs parallel to it, A_PILLAR behind.
A_PILLAR = 0.08
_RE0, _RE1 = (1.145, 0.965), (1.985, 1.353)
A_GT_BASE = K.pillar_s(_RE0, _RE1, A_PILLAR, 0.948)
A_GT_TOP = K.pillar_s(_RE0, _RE1, A_PILLAR, A_GT_TOP_Z)
# the rear glass: its head on the roof's end, its foot over the notch; the
# boot lid's front edge stands RISER under the foot, a slim upright band
# that carries the stop lamp
GLASS_HEAD = (3.27, 1.362)
GLASS_FOOT = (3.90, 1.103)
RISER = 0.028
DECK_Z = GLASS_FOOT[1] - RISER      # 1.075 on the centre line
# the rear door glass's rear edge: s at its foot (the belt) and at its head.
# The head stands 0.225 ahead of the rear glass's upper corner in side view,
# the painted pillar's narrowest width; the foot is 0.58 ahead of the rear
# glass's foot
PANE_END = (3.315, 3.07)
# the pillar's ring at the roof's end: its foot (s, lift over the belt) and
# its point on the crease that runs down beside the rear glass
QUARTER = ((3.53, 0.034), (3.49, 1.200))
QUARTER_X = 0.672
CREST_S = 3.26                      # where the C2 ring crosses the pillar's crest


def stations(car):
    """Every LOD0 station as (name, {row: (x, s, z)}) for the x >= 0 half,
    front to rear."""
    hw, belt, gb, gt, gb_x = car.hw, car.belt, car.gb, car.gt, car.gb_x
    side_part, roof_part = car.side_part, car.roof_part
    st = []
    f0 = car.cap_station("front")
    cw = side_part(1.14)
    cw.update(GB=(min(0.832, hw("SH", 1.18) - 0.012), 1.18, belt(1.18) + 0.010),
              GT=(0.795, A_GT_BASE, 0.948),
              RE=(0.685, 1.145, 0.965), R1=(0.52, 1.12, 0.983), R2=(0.35, 1.107, 0.994),
              R3=(0.175, 1.101, 0.999), RC=(0.0, 1.10, 1.000))
    hd = side_part(1.95)
    hd.update(GB=gb(1.95), GT=(GT_X, A_GT_TOP, A_GT_TOP_Z), RE=(0.615, 1.985, 1.353),
              R1=(0.50, 1.97, 1.370), R2=(0.34, 1.96, 1.380), R3=(0.17, 1.952, 1.386),
              RC=(0.0, 1.95, 1.388))
    st.append(("F0", f0))
    st.append(("FR", car.roll(f0, cw, ROLL_F, ROLL_SIDE)))
    for k, f in enumerate(BONNET_F):
        st.append(("F%d" % (k + 1), car.bonnet(f0, cw, f)))
    st.append(("CW", cw))
    st.append(("A1", car.screen(cw, hd, 1.0 / 3.0, 1.38, 0.18)))
    st.append(("HD", hd))
    # the B-pillar; the rear door glass's rear edge (C1), its ring leaning
    # forward to the roof, and a ring through the painted pillar behind it
    for name, sg, s_gt, x_gt, s_roof in (("B1", 2.34, 2.34, None, 2.34),
                                         ("B2", 2.46, 2.46, None, 2.46),
                                         ("C1", PANE_END[0], PANE_END[1], 0.650, 3.08),
                                         ("C2", 3.39, CREST_S, 0.660, 3.16)):
        d = side_part(sg)
        d.update(GB=gb(sg), GT=gt(s_gt, x_gt))
        d.update(roof_part(s_roof))
        st.append((name, d))
    # the roof's end: the rear glass's head, and the pillar's ring under it
    (sf, lift), (sh, zh) = QUARTER
    # the pillar's crest, the crease between its outer face and the flank
    # beside the rear glass, runs straight in side view from the pane's
    # upper rear corner (C1) to that ring, and C2 crosses it: with C2's
    # point on the glass's head line instead, the pillar's top folded inward
    c1, c2 = st[-2][1], st[-1][1]
    k = (CREST_S - c1["GT"][1]) / (sh - c1["GT"][1])
    c2["GT"] = tuple(a + (b - a) * k for a, b in zip(c1["GT"], (QUARTER_X, sh, zh)))
    gs, gz = GLASS_HEAD
    rg = side_part(sf)
    rg.update(GB=(gb_x(sf) - 0.002, sf, belt(sf) + lift), GT=(QUARTER_X, sh, zh),
              RE=(0.585, gs + 0.025, gz - 0.050), R1=(0.48, gs + 0.010, gz - 0.022),
              RC=(0.0, gs, gz))
    st.append(("RG", rg))
    # the rear glass's foot, and RISER under it the boot deck's front edge
    fs, fz = GLASS_FOOT
    gf = side_part(fs - 0.06)
    gf.update(GB=(gb_x(fs - 0.06), fs - 0.06, belt(fs - 0.06) + DECK_LIFT), GT=(0.722, fs - 0.050, fz - 0.021),
              RE=(0.622, fs - 0.007, fz - 0.011), R1=(0.50, fs - 0.004, fz - 0.005),
              RC=(0.0, fs, fz))
    dk = side_part(fs)
    dk.update(GB=(gb_x(fs), fs, belt(fs) + DECK_LIFT), GT=(0.726, fs + 0.005, DECK_Z - 0.007),
              RE=(0.624, fs + 0.005, DECK_Z - 0.005), R1=(0.50, fs + 0.006, DECK_Z - 0.003),
              RC=(0.0, fs + 0.007, DECK_Z))
    st += [("GF", gf), ("DK", dk)]
    st.append(("R0", car.cap_station("rear")))
    return st


# ================================================================ tube cells
TUBE_CELLS = [
    # the tail lamp's wrap runs out to a point on the shoulder crease
    dict(rows=("S4", "S5"), seg=("DK", "R0"), cut="taper", kind=("lamp", 1)),
    # the headlamp's end on the wing, the indicator's
    dict(hi="SH", seg=("F0", "FR"), levels=(0, 1), kind="ind"),
    dict(hi="SH", seg0="F0", levels=(0, 1), cut="tip", kind="ind"),
]
COWL_SEG = ("F4", "CW")
FLAT_STATIONS = ("F0", "FR", "F1", "F2", "F3", "F4", "C2", "RG", "GF", "DK")
# the bonnet's and the deck's, and the shoulder beside the rear glass, from
# C2: the pillar's top between C2 and RG lies edge-on to the side island
# (its corners all but in line there), so it maps by its own slope, to the top
_G33, _G34 = ("glass", 33), ("glass", 34)
_SIDE = {("CW", "A1"): "sail", ("A1", "HD"): _G33, ("HD", "B1"): _G33, ("B1", "B2"): "pillar",
         ("B2", "C1"): _G34}
# LOD2's band ends on the same leaning edge: its stations take C1, the
# pane's rear edge, in place of RG, so its rear glass starts on C1's ring,
# 0.19 ahead of the roof's end on the centre line
SIDE_GLASS = {0: _SIDE, 1: {**_SIDE, ("CW", "HD"): _G33},
              2: {("CW", "HD"): _G33, ("HD", "C1"): _G33}}
TOP_GLASS = {("CW", "A1"): ("glass", 32), ("A1", "HD"): ("glass", 32),
             ("CW", "HD"): ("glass", 32), ("RG", "GF"): ("glass", 35),
             ("C1", "DK"): ("glass", 35)}
# the high-mounted stop lamp at the rear glass's foot, in the lid's upright
# front edge, 0.15 either side of the centre line
STOP_LAMP = dict(seg=("GF", "DK"), kind=("lamp", 2), half=0.150,
                 a=((0.10, 0.90), (0.16, 0.84)))

# ================================================================ tiers
_CAP0 = (K.SIDE_ROWS, tuple(r for r in K.TOP_ROWS if r != "R3"))
_COLS = ("GB", "GT", "RE", "R1", "RC")
TIERS = {
    0: (None, [r for r in K.ROWS if r not in K.CAP_ONLY and r != "R3"],
        {"front": _CAP0, "rear": _CAP0}),
    1: (["F0", "F2", "CW", "HD", "B1", "B2", "C1", "C2", "RG", "GF", "DK", "R0"],
        ("S1", "S4", "S5", "SH", "GT", "RE", "RC"),
        {"front": (("S1", "S3", "S4", "S5", "SH"), ("GB", "GT", "RE", "RC")),
         "rear": (("S1", "S2", "S3", "S4", "S5", "SH"), _COLS)}),
    2: (["F0", "CW", "HD", "C1", "DK", "R0"], ("S1", "SH", "GT", "RC"),
        {"front": (("S1", "S5", "SH"), ("GB", "GT", "RE", "RC")),
         "rear": (("S1", "S4", "S5", "SH"), _COLS)}),
}
STRIP_COLS = {(2, "front", "S1"): ("RC", "RE", "SIDE"),
              (2, "rear", "S1"): ("RC", "RE", "SIDE")}
WIDE_SILL = {2: HW}
CREASE = {0: ("F3", "DK"), 1: ("CW", "DK")}

# LOD3: the side profile, extruded across the width, in three boxes: the
# roof's two points stand over the cabin, the rear glass falls to the notch
# and the deck runs level to the tail.
LOD3_PROFILE = [(0.0, 0.55, "paint"), (0.13, 0.785, "paint"), (1.10, 1.00, "lod3_glass"),
                (2.10, 1.435, "paint"), (3.27, 1.365, "lod3_glass"), (3.90, 1.075, "paint"),
                (4.39, 1.065, "paint"), (4.485, 0.50, "lod3_under"), (3.525, 0.0, "lod3_under"),
                (0.845, 0.0, "lod3_under"), (0.06, 0.20, "paint")]
LOD3_SIDES = [((2, 3, 4, 5), "lod3_glass"), ((7, 8, 9, 10), "lod3_under"),
              ((0, 1, 2, 5, 6, 7, 10), "paint")]

# ================================================================ atlas layout
# rects (x, y, w, h) in atlas pixels, V up
R_SIDE_L = (32, 32, 580, 192)
R_SIDE_R = (32, 232, 580, 192)
R_TOP = (32, 448, 580, 120)
R_GLASS_SIDE = (32, 608, 364, 72)
R_GLASS_BAND = (32, 704, 364, 72)
R_GLASS_WS = (416, 608, 192, 128)
R_GLASS_TG = (416, 744, 200, 120)        # LOD2's longer pane too
R_FRONT = (640, 32, 124, 96)
R_REAR = (640, 160, 124, 164)
R_UNDER = (128, 832, 56, 56)
R_PLATE = (880, 304, 80, 24)
R_WHEEL_FACE = (800, 32, 192, 192)
R_WHEEL_INNER = (352, 896, 48, 48)
R_FLAT_PAINT = (288, 832, 32, 32)
R_MIRROR_GLASS = (256, 832, 24, 24)
R_RAIL = (192, 832, 32, 32)
R_REFLECTOR = (352, 832, 24, 24)
R_SAIL = (64, 832, 32, 32)
R_TREAD = (772, 240, 248, 40)
R_L3_PAINT = (448, 896, 64, 64)
R_L3_GLASS = (512, 896, 64, 64)
R_L3_UNDER = (576, 896, 64, 64)
LENS_PPM = 224.0
LENS_CELLS = [(640 + 192 * i, 384 + 96 * j) for j in range(6) for i in range(2)]
R_FOGLAMP = LENS_CELLS[-1][0] + 64, LENS_CELLS[-1][1] + 16, 64, 64
_TG = (GLASS_HEAD[0] - GLASS_FOOT[0], GLASS_HEAD[1] - GLASS_FOOT[1])
_TGN = (_TG[0] ** 2 + _TG[1] ** 2) ** 0.5
PROJ = dict(front_z=0.15, rear_z=0.18, under=(1.1, 2.2), glass_side=(1.10, 0.88),
            glass_ws=((1.10, 1.00), (0.910, 0.415)),
            glass_tg=(GLASS_FOOT, (_TG[0] / _TGN, _TG[1] / _TGN)))

# ================================================================ wheels
# a 16 inch rim under a tall sidewall, its face nearly flat
WHEEL_PROFILE = {
    0: [(-TYRE_W / 2, WHEEL_R), (0.078, WHEEL_R), (TYRE_W / 2, 0.290), (0.1035, 0.215),
        (0.080, 0.203), (0.092, 0.066)],
    1: [(-TYRE_W / 2, WHEEL_R), (TYRE_W / 2, WHEEL_R)],
}
WHEEL_SIDES = {0: 16, 1: 8}
TREAD_SEGS = {0: (0, 2), 1: (0, 1)}

# ================================================================ mirrors
MIRROR_C = (1.53, 1.025)                   # housing centre (s, z)
MIRROR_SECTION = {     # (ds, dz) round the housing, the mirror's face between last and first
    0: [(0.052, -0.046), (0.014, -0.060), (-0.032, -0.052), (-0.060, -0.022), (-0.064, 0.012),
        (-0.044, 0.042), (0.000, 0.056), (0.052, 0.052)],
    1: [(0.052, -0.048), (-0.004, -0.060), (-0.050, -0.038), (-0.064, 0.008),
        (-0.038, 0.048), (0.052, 0.054)],
}
_ARM = (1.535, 0.978)
MIRROR_LOFT = {   # x, scale, centre (s, z): a slim arm, then the housing, rounded at its end
    0: [(0.775, 0.30, _ARM), (0.841, 0.30, _ARM), (0.853, 0.80, MIRROR_C),
        (0.875, 0.98, MIRROR_C), (0.955, 1.0, MIRROR_C), (0.991, 0.84, MIRROR_C),
        (1.000, 0.52, MIRROR_C)],
    1: [(0.775, 0.80, MIRROR_C), (1.000, 0.46, MIRROR_C)],
}
MIRROR_GLASS_SEG = {0: (3, 4), 1: (0,)}

# ================================================================ extras
EXTRAS = {0: ("tailpipe", "fin")}
TAILPIPE = dict(x=-0.46, z=0.226, r=0.025, s=(4.26, 4.39, 4.442), sides=6)
FIN = dict(s=(3.02, 3.16), top=(3.148, 0.038), half=(0.022, 0.006))
AXLE_SIDES = 4                      # LOD2's wheels: a square bar a corner down

CAR = K.Car(sys.modules[__name__])
