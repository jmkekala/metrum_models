# SPDX-License-Identifier: GPL-3.0-or-later

"""hatchback_compact: the car's shape as data for scripts/car_kit.py.

numpy only, so the texture generator (hatchback_atlas.py, system Python) and
build.py (Blender) read one description. The kit lofts the body through the
stations below, lays the two end grids, cuts the cells into lamps, panes and
trim by the tables, and maps every face of every tier onto the atlas rects;
`CAR` is the result (car_kit.Car).

Build frame: metres, Z up, front toward -Y, +X the driver's left, origin on
the ground at the centre of the body's plan box. Along the car, s is
measured from the front bumper (y = s - L / 2).

The car: a five-door compact hatchback, 4.30 x 1.79 x 1.46 m on a 2.62 m
wheelbase. A short bonnet climbing to a cowl 1.08 behind the bumper, a
windscreen at 25 degrees, the roof highest over the front seats and falling
0.09 to a lip spoiler, a tailgate glass at 37 degrees from upright over a
tail that ends 0.80 behind the rear axle. Three side panes, the third short
and blunt, under a glass line that falls as the belt rises.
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

ASSET = "hatchback_compact"
BODY_CLASS = "car"
PPM = 128.0
SC = 2

# ================================================================ dimensions
L = 4.30
HW = 0.895                          # half the body width (1.79)
WHEEL_R, TYRE_W, TRACK = 0.32, 0.205, 1.54
S_AXLE = (0.88, 3.50)               # from the front bumper: 0.88 / 0.80 overhangs
ARCH_R, ARCH_DZ = 0.37, 0.015       # arch opening, its centre above the axle
LINER_X = 0.465                     # the arch liner's inner wall

# SD, the doors' extra row under the shoulder crease, from the cowl to the
# third pane's rear edge
DOOR_STATIONS = ("CW", "A1", "HD", "B1", "B2", "C1", "C2", "D1")
DOOR_DROP, DOOR_SWELL = 0.050, 0.006

# The section amidships: fullest under the shoulder crease (S5), barrelled
# down to the sill, leaning in above the crease to the belt (SH). In plan
# the body tapers toward both ends, at the tail the shoulder and the belt
# most (the glasshouse narrows to the tailgate), and the rows at arch height
# stand proud round the wheels.
W_MID = dict(SB=0.824, S1=0.856, S2=0.846, S3=0.877, S4=0.885, S5=0.878, SH=0.836)
TAPER_F = dict(SB=0.026, S1=0.027, S2=-0.012, S3=0.004, S4=0.012, S5=0.024, SH=0.036)
TAPER_R = dict(SB=0.015, S1=0.012, S2=0.006, S3=0.008, S4=0.020, S5=0.036, SH=0.050)
TAPER_S = ((0.45, 1.70), (2.90, 4.05))
FLARE = dict(S1=0.008, S2=0.021, S3=0.022, S4=0.022, S5=0.010)
FLARE_LEN = dict(S1=0.42, S2=0.42, S3=0.42, S4=0.32, S5=0.32)
Z_MID = dict(SB=0.215, S1=0.312, S2=0.40, S3=0.60, S4=0.768)
SHOULDER = 0.075                    # the crease (S5) under the belt
Z_BLEND = dict(front=(0.38, 1.20), crease=0.90, rear=(3.58, 3.90))

# The ends, row by row: z on the centre line, z at the side (None: the
# belt's), the setback from the bumper line at the centre, the bow across
# the face, the distance D from the bumper line at which the row reaches the
# body side, and the plan corner's superellipse exponent.
#
# The nose: the bumper fullest at 0.57 over one low intake (0.275 to 0.44),
# a trapezium widest at its foot, and the plate; a short shelf, then the
# lamps (0.61 to 0.78) leaning back to the bonnet's leading edge, 0.13
# behind the bumper. Between the lamps a mesh grille fills the band's
# height from post to post, so lamps and grille read as one dark band
# under the bonnet's edge. The lamps' inner ends lean in toward their
# heads, and their feet climb round the corner to the shoulder crease.
#
# The tail: the bumper fullest at 0.50, its top (the tailgate's foot) at
# 0.625; the tailgate leans forward about 19 degrees to the lamps' heads at
# 0.97 and turns in under the glass, whose foot is 0.195 ahead of the bumper
# line. The lamps' feet and heads stay level round the corner: straight
# edges, the head running on as the shoulder crease.
CAP = {
    "front": dict(
        rows=dict(SB=(0.185, 0.185, 0.100, 0.035, 0.38, 3.4),
                  S1=(0.275, 0.275, 0.040, 0.040, 0.37, 3.6),
                  S2=(0.440, 0.432, 0.004, 0.045, 0.36, 3.8),
                  S3=(0.570, 0.560, 0.000, 0.045, 0.36, 3.8),
                  S4=(0.592, 0.645, 0.016, 0.050, 0.38, 3.6),
                  S5=(0.612, 0.685, 0.050, 0.055, 0.40, 3.4),
                  SH=(0.780, None, 0.130, 0.075, 0.46, 3.0)),
        inner=dict(RC=0.0, R3=0.14, R2=0.29,
                   R1=dict(SB=0.40, S1=0.42, S2=0.42, S3=0.40, S4=0.38, S5=0.36, SH=0.36),
                   RE=dict(SB=0.50, S1=0.58, S2=0.50, S3=0.50, S4=0.48, S5=0.46, SH=0.42)),
        outer=dict(K3=20.0, GT=38.0, K2=54.0, GB=68.0, K1=80.0),
        rise=dict(S4=3.0, S5=3.0), rise_default=2.2),
    "rear": dict(
        rows=dict(SB=(0.245, 0.245, 0.060, 0.030, 0.28, 3.0),
                  S1=(0.325, 0.325, 0.016, 0.040, 0.28, 3.0),
                  S2=(0.500, 0.500, 0.000, 0.045, 0.29, 3.0),
                  S3=(0.625, 0.630, 0.022, 0.045, 0.30, 3.0),
                  S4=(0.790, 0.800, 0.066, 0.045, 0.33, 3.0),
                  S5=(0.970, 0.972, 0.140, 0.040, 0.37, 3.2),
                  SH=(1.015, None, 0.195, 0.030, 0.39, 4.0)),
        inner=dict(RC=0.0, R3=0.13, R2=0.272, R1=0.40,
                   RE=dict(SB=0.575, S1=0.575, S2=0.575, S3=0.575, S4=0.500, S5=0.505, SH=0.600)),
        outer=dict(K3=12.0, GT=24.0, K2=48.0, GB=62.0, K1=77.0),
        rise={}, rise_default=2.0),
}
FLUSH = {(2, "front"): "S1", (2, "rear"): "S1"}
FLUSH_AS = {"front": "S3", "rear": "S2"}

PLATE_W, PLATE_H = 0.52, 0.11
PLATE_Z = {"front": (0.452, 0.562), "rear": (0.672, 0.782)}     # the rear one on the tailgate
PLATE_DEPTH = 0.012

# ---------------------------------------------------------------- cap cells
IND_B = 0.24              # the indicator strip's share of the lamp's height, from its foot
# the grille: its share of the band between the lamps' feet and the bonnet's
# edge, and of LOD0's cell next to each lamp, which leaves a painted post
# beside the lamp (LOD1's one wide cell runs to the lamp: the post is under
# a pixel there)
GRILLE_B = (0.10, 0.88)
GRILLE_A = 0.62
LOWER_B = 0.40            # the tail lamps' lower band (reverse, indicator), a share of their height
REFLECTOR = (0.430, 0.560, 0.405, 0.437)    # the bumper's red reflectors: x0, x1, z0, z1 (LOD0)
CAP_CELLS = {
    "front": [
        # the intake: one low opening out to its slanted ends (the RE column)
        dict(rows=("S1", "S2"), co=("R3", "R2", "R1", "RE"), kind="intake"),
        # the band under the bonnet's edge: the grille from post to post
        # (LOD2 reads it from the island), then each lamp from its inner
        # end out: low beam, high beam, and the daytime lamp in the swept
        # tip; the indicator a slim strip along the foot of both beams
        dict(hi="SH", co=("R3", "R2", "R1"), levels=(0,), inset=(0.0, 1.0) + GRILLE_B,
             kind="grille"),
        dict(hi="SH", cols=("R1", "RE"), levels=(0,), inset=(0.0, GRILLE_A) + GRILLE_B,
             kind="grille"),
        dict(hi="SH", cols=("RC", "RE"), levels=(1,),
             stack=((GRILLE_B[0], "paint"), (GRILLE_B[1], "grille"), (1.0, "paint"))),
        dict(hi="SH", co=("RE",), kind="paint"),
        dict(hi="SH", co=("K3", "GT"), split_b=(IND_B, "ind", ("lamp", 7))),
        dict(hi="SH", co=("K2", "GB"), split_b=(IND_B, "ind", ("lamp", 8))),
        dict(hi="SH", co=("K1", "SIDE"), kind=("lamp", 9)),
    ],
    "rear": [
        # a red reflector low in each corner of the bumper (LOD0 only)
        dict(rect=REFLECTOR, kind="reflector", other="reflector", levels=(0,),
             other_levels=(0,)),
        # two-part lamps in two bands. On the tailgate (out to the GT
        # column, its shut line) the reverse lamp under a fog lamp; on the
        # quarter the indicator under the tail and brake lamp; and the tail
        # lamp round the corner. Every cut is on a column or runs between
        # two, so the far tiers' wider cells carry the same lenses exactly.
        dict(rows=("S4", "S5"), co=("K3", "GT"), split_b=(LOWER_B, ("lamp", 6), ("lamp", 11))),
        dict(rows=("S4", "S5"), co=("K2", "GB"), split_b=(LOWER_B, "ind", ("lamp", 3))),
        dict(rows=("S4", "S5"), co=("K1", "SIDE"), kind=("lamp", 1)),
    ],
}

# ================================================================ profiles
BELT = ((0.30, 0.795), (0.46, 0.812), (0.62, 0.826), (0.86, 0.850), (1.00, 0.874),
        (1.12, 0.895), (1.30, 0.915), (1.45, 0.925), (3.55, 1.035), (3.85, 1.045),
        (4.05, 1.040))
# the bonnet's centre line: rolling up from its leading edge, then about 13
# degrees to the cowl
BONNET_C = ((0.130, 0.780), (0.170, 0.806), (0.25, 0.832), (0.40, 0.868), (0.70, 0.932),
            (0.95, 0.980), (1.08, 1.000))
BONNET_CROWN = 0.100
ROOF_C = ((1.92, 1.405), (2.31, 1.448), (2.43, 1.455), (2.85, 1.455), (3.26, 1.432),
          (3.62, 1.396), (3.905, 1.365))
A_GT_TOP_Z = 1.345
GLASS_TOP = ((2.05, 1.340), (2.33, 1.360), (2.80, 1.362), (3.30, 1.338), (3.62, 1.303))
ROOF_CROWN = dict(RE=-0.050, R1=-0.022, R2=-0.010, R3=-0.003, RC=0.0)
ROOF_X = dict(R1=0.50, R2=0.34, R3=0.17, RC=0.0)
ROOF_EDGE = ((1.92, 0.622), (2.90, 0.622), (3.62, 0.612), (3.905, 0.588))
ROOF_SPARE = ("R2", "R3")
ROOF_STATIONS = ("B1", "B2", "C1", "C2", "D1", "RL", "RK", "RG")
GT_X = 0.650                        # the side glass's head: 20 degrees of tumblehome
GB_X = (0.828, 0.022)
SCREEN = dict(bulge=0.016, normal=(0.423, 0.906), bow=0.010,
              k={"GT": 0.0, "RE": 0.0, "R1": 0.75, "R2": 0.95, "R3": 1.0, "RC": 1.0})

# ================================================================ stations
BONNET_F = (0.20, 0.47, 0.70, 0.955)
ROLL_F = 0.04
ROLL_SIDE = dict(SB=0.06, S1=0.06, S2=0.06, S3=0.06, S4=0.06, S5=0.06, SH=0.10)
# The A-pillar: a band of constant width beside the windscreen's side edge
# (RE from the cowl to the header, 25 degrees in side view); the side
# glass's front edge (GT) runs parallel to it, A_PILLAR behind.
A_PILLAR = 0.08
_RE0, _RE1 = (1.125, 0.965), (1.955, 1.370)
A_GT_BASE = K.pillar_s(_RE0, _RE1, A_PILLAR, 0.945)
A_GT_TOP = K.pillar_s(_RE0, _RE1, A_PILLAR, A_GT_TOP_Z)
# the spoiler: the roof runs 0.04 past the glass's head and ends in an
# upright edge 24 mm tall, which carries the stop lamp
SPOILER_S, SPOILER_DROP = 3.905, 0.024
GLASS_HEAD = (3.865, 1.327)


def stations(car):
    """Every LOD0 station as (name, {row: (x, s, z)}) for the x >= 0 half,
    front to rear."""
    hw, belt, gb, gt, gb_x = car.hw, car.belt, car.gb, car.gt, car.gb_x
    side_part, roof_part = car.side_part, car.roof_part
    st = []
    f0 = car.cap_station("front")
    cw = side_part(1.12)
    cw.update(GB=(min(0.832, hw("SH", 1.16) - 0.012), 1.16, belt(1.16) + 0.010),
              GT=(0.800, A_GT_BASE, 0.945),
              RE=(0.690, 1.125, 0.965), R1=(0.52, 1.10, 0.983), R2=(0.35, 1.087, 0.994),
              R3=(0.175, 1.081, 0.999), RC=(0.0, 1.08, 1.000))
    hd = side_part(1.92)
    hd.update(GB=gb(1.92), GT=(GT_X, A_GT_TOP, A_GT_TOP_Z), RE=(0.622, 1.955, 1.370),
              R1=(0.50, 1.94, 1.387), R2=(0.34, 1.93, 1.397), R3=(0.17, 1.922, 1.403),
              RC=(0.0, 1.92, 1.405))
    st.append(("F0", f0))
    st.append(("FR", car.roll(f0, cw, ROLL_F, ROLL_SIDE)))
    for k, f in enumerate(BONNET_F):
        st.append(("F%d" % (k + 1), car.bonnet(f0, cw, f)))
    st.append(("CW", cw))
    st.append(("A1", car.screen(cw, hd, 1.0 / 3.0, 1.36, 0.18)))
    st.append(("HD", hd))
    for name, sg, st_ in (("B1", 2.31, 2.31), ("B2", 2.43, 2.43),
                          ("C1", 3.26, 3.28), ("C2", 3.38, 3.37)):
        d = side_part(sg)
        d.update(GB=gb(sg), GT=gt(st_))
        d.update(roof_part(st_))
        st.append((name, d))
    # the third pane's blunt rear edge, leaning forward with the tailgate
    d1 = side_part(3.62)
    d1.update(GB=(gb_x(3.66) - 0.002, 3.66, belt(3.66) + 0.012), GT=gt(3.60, 0.640))
    d1.update(roof_part(3.62))
    st.append(("D1", d1))
    # the spoiler's upper edge, its lower edge, and the glass's head under
    # it. The edge is straight from the centre line to each tip (RE on the
    # line through R1), so the stop lamp in it is the same face on LOD1.
    zs = car.roof_z(SPOILER_S, "RC")
    rl = side_part(3.72)
    rl.update(GB=(gb_x(3.75) - 0.004, 3.75, belt(3.75) + 0.011), GT=(0.636, 3.73, 1.292),
              RE=(0.588, 3.885, zs - 0.0223), R1=(0.475, 3.900, zs - 0.018),
              RC=(0.0, SPOILER_S, zs))
    zk = zs - SPOILER_DROP
    rk = side_part(3.77)
    rk.update(GB=(gb_x(3.81) - 0.005, 3.81, belt(3.81) + 0.011), GT=(0.632, 3.80, 1.280),
              RE=(0.585, 3.888, zk - 0.0209), R1=(0.475, 3.903, zk - 0.017),
              RC=(0.0, SPOILER_S + 0.003, zk))
    gs, gz = GLASS_HEAD
    rg = side_part(3.82)
    rg.update(GB=(gb_x(3.87) - 0.006, 3.87, belt(3.87) + 0.011), GT=(0.628, 3.86, 1.266),
              RE=(0.565, gs + 0.007, gz - 0.035), R1=(0.46, gs + 0.003, gz - 0.015),
              RC=(0.0, gs, gz))
    st += [("RL", rl), ("RK", rk), ("RG", rg)]
    st.append(("R0", car.cap_station("rear")))
    return st


# ================================================================ tube cells
TUBE_CELLS = [
    # the tail lamp's wrap runs out to a point on the shoulder crease
    dict(rows=("S4", "S5"), seg=("RG", "R0"), cut="taper", kind=("lamp", 1)),
    # the headlamp's end on the wing, the daytime lamp's
    dict(hi="SH", seg=("F0", "FR"), levels=(0, 1), kind=("lamp", 9)),
    dict(hi="SH", seg0="F0", levels=(0, 1), cut="tip", kind=("lamp", 9)),
    # under the spoiler's edge, down to the glass: black
    dict(rows=("RE", "R1"), seg=("RK", "RG"), kind="sail"),
    dict(rows=("R1", "RC"), seg=("RK", "RG"), kind="sail"),
    dict(rows=("RE", "RC"), seg=("RK", "RG"), kind="sail"),
]
COWL_SEG = ("F4", "CW")
FLAT_STATIONS = ("F0", "FR", "F1", "F2", "F3", "F4")
# the rear pillar's rounding turns from the side to the tail in one face a
# row: above the belt, a painted face its island sees at under half its
# area lies on the plain paint patch
SQUEEZED = (0.5, 1.0)
_G33, _G34 = ("glass", 33), ("glass", 34)
_SIDE = {("CW", "A1"): "sail", ("A1", "HD"): _G33, ("HD", "B1"): _G33, ("B1", "B2"): "pillar",
         ("B2", "C1"): _G34, ("C1", "C2"): "pillar", ("C2", "D1"): _G34}
SIDE_GLASS = {0: _SIDE, 1: {**_SIDE, ("CW", "HD"): _G33},
              2: {("CW", "HD"): _G33, ("HD", "D1"): _G33}}
TOP_GLASS = {("CW", "A1"): ("glass", 32), ("A1", "HD"): ("glass", 32),
             ("CW", "HD"): ("glass", 32), ("RG", "R0"): ("glass", 35)}
# the high-mounted stop lamp in the spoiler's edge, 0.15 either side of the
# centre line
STOP_LAMP = dict(seg=("RL", "RK"), kind=("lamp", 2), half=0.150,
                 a=((0.06, 0.94), (0.14, 0.86)))

# ================================================================ tiers
_CAP0 = (K.SIDE_ROWS, tuple(r for r in K.TOP_ROWS if r != "R3"))
_COLS = ("GB", "GT", "RE", "RC")
TIERS = {
    0: (None, [r for r in K.ROWS if r not in K.CAP_ONLY and r != "R3"],
        {"front": _CAP0, "rear": _CAP0}),
    1: (["F0", "F2", "CW", "HD", "B1", "B2", "C1", "C2", "D1", "RL", "RK", "RG", "R0"],
        ("S1", "S4", "S5", "SH", "GT", "RE", "RC"),
        {"front": (("S1", "S3", "S4", "S5", "SH"), _COLS),
         "rear": (("S1", "S2", "S3", "S4", "S5", "SH"), _COLS)}),
    2: (["F0", "CW", "HD", "D1", "RG", "R0"], ("S1", "SH", "GT", "RC"),
        {"front": (("S1", "S5", "SH"), _COLS),
         "rear": (("S1", "S4", "S5", "SH"), _COLS)}),
}
STRIP_COLS = {(2, "front", "S1"): ("RC", "RE", "SIDE"),
              (2, "rear", "S1"): ("RC", "RE", "SIDE")}
WIDE_SILL = {2: HW}
CREASE = {0: ("F3", "D1"), 1: ("CW", "D1")}

# LOD3: the side profile, extruded across the width. The roof's one point
# stands over the front seats, so the roof still falls to the tail, and the
# tail still ends close behind the wheel.
LOD3_PROFILE = [(0.0, 0.55, "paint"), (0.13, 0.78, "paint"), (1.08, 1.00, "lod3_glass"),
                (2.40, 1.452, "paint"), (3.88, 1.365, "lod3_glass"), (4.105, 1.015, "paint"),
                (4.30, 0.50, "paint"), (4.25, 0.25, "lod3_under"), (3.50, 0.0, "lod3_under"),
                (0.88, 0.0, "lod3_under"), (0.06, 0.20, "paint")]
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
R_GLASS_TG = (416, 752, 200, 68)
R_FRONT = (640, 32, 124, 96)
R_REAR = (640, 160, 124, 164)
R_UNDER = (128, 832, 56, 56)
R_PLATE = (880, 304, 80, 24)
R_WHEEL_FACE = (800, 32, 192, 192)
R_WHEEL_INNER = (384, 832, 48, 48)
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
PROJ = dict(front_z=0.15, rear_z=0.18, under=(1.1, 2.2), glass_side=(1.10, 0.88),
            glass_ws=((1.08, 1.00), (0.907, 0.421)),
            glass_tg=((4.105, 1.015), (-0.610, 0.793)))

# ================================================================ wheels
WHEEL_PROFILE = {
    0: [(-TYRE_W / 2, WHEEL_R), (0.080, WHEEL_R), (TYRE_W / 2, 0.292), (0.1045, 0.226),
        (0.066, 0.208), (0.090, 0.064)],
    1: [(-TYRE_W / 2, WHEEL_R), (TYRE_W / 2, WHEEL_R)],
}
WHEEL_SIDES = {0: 16, 1: 8}
TREAD_SEGS = {0: (0, 2), 1: (0, 1)}

# ================================================================ mirrors
MIRROR_C = (1.50, 1.030)                   # housing centre (s, z)
MIRROR_SECTION = {     # (ds, dz) round the housing, the mirror's face between last and first
    0: [(0.052, -0.046), (0.014, -0.060), (-0.032, -0.052), (-0.060, -0.022), (-0.064, 0.012),
        (-0.044, 0.042), (0.000, 0.056), (0.052, 0.052)],
    1: [(0.052, -0.048), (-0.004, -0.060), (-0.050, -0.038), (-0.064, 0.008),
        (-0.038, 0.048), (0.052, 0.054)],
}
_ARM = (1.505, 0.982)
MIRROR_LOFT = {   # x, scale, centre (s, z): a slim arm, then the housing, rounded at its end
    0: [(0.780, 0.30, _ARM), (0.846, 0.30, _ARM), (0.858, 0.80, MIRROR_C),
        (0.880, 0.98, MIRROR_C), (0.960, 1.0, MIRROR_C), (0.996, 0.84, MIRROR_C),
        (1.005, 0.52, MIRROR_C)],
    1: [(0.780, 0.80, MIRROR_C), (1.005, 0.46, MIRROR_C)],
}
MIRROR_GLASS_SEG = {0: (3, 4), 1: (0,)}

# ================================================================ extras
EXTRAS = {0: ("wiper", "tailpipe", "fin")}
WIPER = dict(x=(-0.05, 0.36), foot="R0", head="RG", at=0.12, off=0.014, half=(0.012, 0.007),
             pivot=0.035, reach=0.17)
TAILPIPE = dict(x=-0.46, z=0.226, r=0.025, s=(4.10, 4.21, 4.257), sides=6)
FIN = dict(s=(3.56, 3.70), top=(3.688, 0.038), half=(0.022, 0.006))
AXLE_SIDES = 4                      # LOD2's wheels: a square bar a corner down

CAR = K.Car(sys.modules[__name__])
