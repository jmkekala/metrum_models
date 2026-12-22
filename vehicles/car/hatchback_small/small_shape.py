# SPDX-License-Identifier: GPL-3.0-or-later

"""hatchback_small: the car's shape as data for scripts/car_kit.py.

numpy only, so the texture generator (small_atlas.py, system Python) and
build.py (Blender) read one description. The kit lofts the body through the
stations below, lays the two end grids, cuts the cells into lamps, panes and
trim by the tables, and maps every face of every tier onto the atlas rects;
`CAR` is the result (car_kit.Car).

Build frame: metres, Z up, front toward -Y, +X the driver's left, origin on
the ground at the centre of the body's plan box. Along the car, s is
measured from the front bumper (y = s - L / 2).

The car: a five-door small (B-segment) hatchback, 4.00 x 1.74 x 1.48 m on a
2.55 m wheelbase, so a wheel stands at each corner: 0.82 ahead of the front
axle and only 0.63 behind the rear one. A short, steep bonnet climbing to a
cowl 1.00 behind the bumper, a windscreen at 30 degrees, a roof that stays
high (its highest point over the front seats, 0.09 lower at the spoiler,
which stands over the rear wheel's rear edge), a tailgate glass at 40
degrees from upright over a tail that stands almost over the rear wheel.
Two side panes a side and a thick painted C-pillar behind them.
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

ASSET = "hatchback_small"
BODY_CLASS = "car"
PPM = 128.0
SC = 2

# ================================================================ dimensions
L = 4.00
HW = 0.870                          # half the body width (1.74)
WHEEL_R, TYRE_W, TRACK = 0.30, 0.185, 1.48
S_AXLE = (0.82, 3.37)               # from the front bumper: 0.82 / 0.63 overhangs
ARCH_R, ARCH_DZ = 0.358, 0.015      # arch opening, its centre above the axle
LINER_X = 0.465                     # the arch liner's inner wall

# SD, the doors' extra row under the shoulder crease, from the cowl to the
# rear door's glass
DOOR_STATIONS = ("CW", "A1", "HD", "H1", "B1", "B2", "C1")
DOOR_DROP, DOOR_SWELL = 0.050, 0.006

# The section amidships: fullest under the shoulder crease (S5), barrelled
# down to the sill, leaning in above the crease to the belt (SH). In plan
# the body tapers toward both ends, at the tail the shoulder and the belt
# most (the glasshouse narrows to the tailgate), and the rows at arch height
# stand proud round the wheels: the width is the shoulders', not the roof's.
W_MID = dict(SB=0.800, S1=0.831, S2=0.822, S3=0.852, S4=0.860, S5=0.854, SH=0.812)
TAPER_F = dict(SB=0.026, S1=0.027, S2=-0.010, S3=0.004, S4=0.012, S5=0.024, SH=0.036)
TAPER_R = dict(SB=0.015, S1=0.012, S2=0.006, S3=0.008, S4=0.018, S5=0.034, SH=0.050)
TAPER_S = ((0.42, 1.55), (2.75, 3.72))
FLARE = dict(S1=0.008, S2=0.020, S3=0.022, S4=0.022, S5=0.010)
FLARE_LEN = dict(S1=0.40, S2=0.40, S3=0.40, S4=0.30, S5=0.30)
Z_MID = dict(SB=0.210, S1=0.305, S2=0.40, S3=0.60, S4=0.775)
SHOULDER = 0.075                    # the crease (S5) under the belt
Z_BLEND = dict(front=(0.34, 1.10), crease=0.84, rear=(3.22, 3.62))

# The ends, row by row: z on the centre line, z at the side (None: the
# belt's), the setback from the bumper line at the centre, the bow across
# the face, the distance D from the bumper line at which the row reaches the
# body side, and the plan corner's superellipse exponent.
#
# The nose: one upright-ended mouth from the lip (0.27) to 0.54, with the
# plate on its upper half; the slim band S2-S3 (0.372 to 0.410) carries a
# straight daytime strip beside each end of the mouth. A painted bar over
# the mouth, then the lamps, leaning back to the bonnet's leading edge,
# 0.12 behind the bumper: tall at their inner ends (0.585 to 0.80), their
# feet climbing round the corner to a tip on the wing (0.76 to 0.87), where
# the shoulder crease starts. Between the lamps the painted nose carries a
# slim upper grille: one slot 0.84 wide and 75 mm tall, 30 mm under the
# bonnet's edge, its ends leaning with the lamps' inner ends.
#
# The tail: square corners close behind the rear wheels (the rows reach the
# sides 0.22 to 0.25 ahead of the bumper line). The bumper's face from the
# lip (0.305) to 0.50 carries the plate; its top, the tailgate's foot, is at
# 0.625. The tailgate leans forward about 15 degrees between the lamps'
# feet (0.74) and heads (1.00) and turns in under the glass, whose foot is
# 0.165 ahead of the bumper line. The lamps stand upright on the corners,
# outside the tailgate, their heads running on as the shoulder crease.
CAP = {
    "front": dict(
        rows=dict(SB=(0.180, 0.180, 0.110, 0.035, 0.34, 3.4),
                  S1=(0.270, 0.270, 0.046, 0.040, 0.33, 3.6),
                  S2=(0.372, 0.372, 0.007, 0.045, 0.32, 3.8),
                  S3=(0.410, 0.412, 0.000, 0.045, 0.32, 3.8),
                  S4=(0.540, 0.565, 0.004, 0.045, 0.32, 3.8),
                  S5=(0.585, 0.760, 0.030, 0.050, 0.36, 3.5),
                  SH=(0.800, None, 0.120, 0.070, 0.42, 3.0)),
        inner=dict(RC=0.0, R3=0.13, R2=0.26, R1=0.37,
                   RE=dict(SB=0.46, S1=0.46, S2=0.46, S3=0.46, S4=0.46, S5=0.50, SH=0.47)),
        outer=dict(K3=20.0, GT=38.0, K2=54.0, GB=68.0, K1=80.0),
        rise=dict(S4=3.0, S5=3.0, SH=1.4), rise_default=2.2),
    "rear": dict(
        rows=dict(SB=(0.235, 0.235, 0.068, 0.030, 0.22, 3.2),
                  S1=(0.305, 0.305, 0.022, 0.040, 0.22, 3.2),
                  S2=(0.500, 0.500, 0.000, 0.045, 0.23, 3.2),
                  S3=(0.625, 0.630, 0.012, 0.045, 0.25, 3.2),
                  S4=(0.740, 0.755, 0.050, 0.045, 0.30, 3.0),
                  S5=(1.000, 0.995, 0.120, 0.040, 0.34, 3.2),
                  SH=(1.052, None, 0.165, 0.030, 0.36, 4.0)),
        inner=dict(RC=0.0, R3=0.13, R2=0.272, R1=0.40,
                   RE=dict(SB=0.56, S1=0.56, S2=0.56, S3=0.56, S4=0.56, S5=0.56, SH=0.585)),
        outer=dict(K3=12.0, GT=24.0, K2=44.0, GB=62.0, K1=77.0),
        rise={}, rise_default=2.0),
}
FLUSH = {(2, "front"): "S1", (2, "rear"): "S1"}
FLUSH_AS = {"front": "S3", "rear": "S2"}

PLATE_W, PLATE_H = 0.52, 0.11
PLATE_Z = {"front": (0.420, 0.530), "rear": (0.350, 0.460)}     # the rear one in the bumper
PLATE_DEPTH = 0.012
PLATE_REST = {"front": "intake"}    # the front plate stands on the mouth

# ---------------------------------------------------------------- cap cells
REFLECTOR = (0.624, 0.660, 0.520, 0.605)    # the bumper's upright red reflectors (LOD0)
_MOUTH = ("R3", "R2", "R1", "RE")
# the upper grille: its share of the band between the lamps' feet and the
# bonnet's edge, and of the cell next to each lamp (LOD0: from the R1
# column; LOD1: from the centre line), which leaves a painted post
GRILLE_B = (0.52, 0.87)
GRILLE_A = {0: 0.50, 1: 0.88}
CAP_CELLS = {
    "front": [
        # the mouth, three rows of it, out to its slanted ends (the RE column)
        dict(rows=("S1", "S2"), co=_MOUTH, kind="intake"),
        dict(rows=("S2", "S3"), co=_MOUTH, kind="intake"),
        dict(rows=("S3", "S4"), co=_MOUTH, kind="intake"),
        # the daytime strip beside each end of the mouth: whole cells of the
        # slim band, so every tier that keeps the band has the same lens
        dict(rows=("S2", "S3"), co=("K3", "GT"), kind=("lamp", 9)),
        # the band under the bonnet's edge: the slim upper grille in the
        # painted nose (LOD2 reads it from the island), then each lamp
        # from its tall inner end out: low beam, high beam, the indicator
        # round the corner and up the wing
        dict(hi="SH", co=("R2", "R1"), levels=(0,), inset=(0.0, 1.0) + GRILLE_B, kind="grille"),
        dict(hi="SH", cols=("R1", "RE"), levels=(0,), inset=(0.0, GRILLE_A[0]) + GRILLE_B,
             kind="grille"),
        dict(hi="SH", cols=("RC", "RE"), levels=(1,), inset=(0.0, GRILLE_A[1]) + GRILLE_B,
             kind="grille"),
        dict(hi="SH", co=("K3", "GT"), kind=("lamp", 7)),
        dict(hi="SH", co=("K2", "GB"), kind=("lamp", 8)),
        dict(hi="SH", co=("K1", "SIDE"), kind="ind"),
    ],
    "rear": [
        # an upright red reflector in each end of the bumper's top (LOD0 only)
        dict(rect=REFLECTOR, kind="reflector", other="reflector", levels=(0,),
             other_levels=(0,)),
        # upright lamps on the corners, outside the tailgate's shut line (the
        # GT column): a stack of reverse lamp, indicator and tail and brake
        # lamp, cut level, and the tail lamp round the corner. Every cut is
        # a share of a cell between two columns every tier keeps.
        dict(rows=("S4", "S5"), co=("K2", "GB"),
             stack=((0.20, ("lamp", 6)), (0.46, "ind"), (1.0, ("lamp", 3)))),
        dict(rows=("S4", "S5"), co=("K1", "SIDE"), kind=("lamp", 1)),
    ],
}

# ================================================================ profiles
BELT = ((0.26, 0.838), (0.42, 0.866), (0.58, 0.888), (0.82, 0.916), (1.00, 0.938),
        (1.15, 0.952), (1.30, 0.962), (2.24, 1.006), (3.30, 1.064), (3.60, 1.076),
        (3.80, 1.072))
# the bonnet's centre line: rolling up from its leading edge, then about 12
# degrees to the cowl
BONNET_C = ((0.120, 0.800), (0.160, 0.828), (0.24, 0.854), (0.40, 0.888), (0.65, 0.934),
            (0.88, 0.974), (1.00, 0.990))
BONNET_CROWN = 0.100
ROOF_C = ((1.70, 1.397), (1.93, 1.449), (2.17, 1.474), (2.40, 1.480), (2.80, 1.474),
          (3.15, 1.449), (3.42, 1.416), (3.62, 1.386))
A_GT_TOP_Z = 1.335
# (its knots on the stations and on the straight lines between them, so
# the painted seal follows the mesh's edge)
GLASS_TOP = ((1.85, 1.335), (2.00, 1.356), (2.17, 1.368), (2.29, 1.370), (2.775, 1.354),
             (3.26, 1.338))
ROOF_CROWN = dict(RE=-0.050, R1=-0.022, R2=-0.010, R3=-0.003, RC=0.0)
ROOF_X = dict(R1=0.48, R2=0.33, R3=0.165, RC=0.0)
ROOF_EDGE = ((1.70, 0.602), (2.80, 0.604), (3.30, 0.596), (3.62, 0.572))
ROOF_SPARE = ("R2", "R3")
ROOF_STATIONS = ("H1", "B1", "B2", "C1", "RL", "RK", "RG")
GT_X = 0.640                        # the side glass's head: 22 degrees of tumblehome
GB_X = (0.803, 0.022)
SCREEN = dict(bulge=0.016, normal=(0.500, 0.866), bow=0.010,
              k={"GT": 0.0, "RE": 0.0, "R1": 0.75, "R2": 0.95, "R3": 1.0, "RC": 1.0})

# ================================================================ stations
BONNET_F = (0.34, 0.66, 0.955)
ROLL_F = 0.04
# the roll station's side rows: the belt's well behind the others, so the
# lamp's head sweeps back along the wing
ROLL_SIDE = dict(SB=0.05, S1=0.05, S2=0.05, S3=0.05, S4=0.06, S5=0.07, SH=0.13)
# The A-pillar: a band of constant width beside the windscreen's side edge
# (RE from the cowl to the header, 30 degrees in side view); the side
# glass's front edge (GT) runs parallel to it, A_PILLAR behind.
A_PILLAR = 0.08
_RE0, _RE1 = (1.045, 0.955), (1.735, 1.360)
A_GT_BASE_Z = 0.966
A_GT_BASE = K.pillar_s(_RE0, _RE1, A_PILLAR, A_GT_BASE_Z)
A_GT_TOP = K.pillar_s(_RE0, _RE1, A_PILLAR, A_GT_TOP_Z)
# the rear door's glass ends in a straight edge leaning forward with the
# tailgate: its foot (s at the belt) and its head
PANE_END = (3.34, 3.26)
# the spoiler: the roof runs 0.04 past the glass's head and ends in an
# upright edge 24 mm tall, which carries the stop lamp
SPOILER_S, SPOILER_DROP = 3.62, 0.024
GLASS_HEAD = (3.58, 1.348)


def stations(car):
    """Every LOD0 station as (name, {row: (x, s, z)}) for the x >= 0 half,
    front to rear."""
    hw, belt, gb, gt, gb_x = car.hw, car.belt, car.gb, car.gt, car.gb_x
    side_part, roof_part = car.side_part, car.roof_part
    st = []
    f0 = car.cap_station("front")
    cw = side_part(1.04)
    cw.update(GB=(min(0.807, hw("SH", 1.08) - 0.012), 1.08, belt(1.08) + 0.010),
              GT=(0.775, A_GT_BASE, A_GT_BASE_Z),
              RE=(0.668, 1.045, 0.966), R1=(0.50, 1.020, 0.975), R2=(0.34, 1.007, 0.984),
              R3=(0.17, 1.001, 0.989), RC=(0.0, 1.00, 0.990))
    hd = side_part(1.70)
    hd.update(GB=gb(1.70), GT=(GT_X, A_GT_TOP, A_GT_TOP_Z), RE=(0.602, 1.735, 1.360),
              R1=(0.48, 1.720, 1.377), R2=(0.33, 1.710, 1.387), R3=(0.165, 1.702, 1.393),
              RC=(0.0, 1.70, 1.395))
    st.append(("F0", f0))
    st.append(("FR", car.roll(f0, cw, ROLL_F, ROLL_SIDE)))
    for k, f in enumerate(BONNET_F):
        st.append(("F%d" % (k + 1), car.bonnet(f0, cw, f)))
    st.append(("CW", cw))
    st.append(("A1", car.screen(cw, hd, 1.0 / 3.0, 1.27, 0.18)))
    st.append(("HD", hd))
    # a station over the front seats, where the roof turns level; then the
    # B-pillar, upright
    for name, s, sr in (("H1", 2.00, 1.95), ("B1", 2.17, 2.17), ("B2", 2.29, 2.29)):
        d = side_part(s)
        d.update(GB=gb(s), GT=gt(s))
        d.update(roof_part(sr))
        st.append((name, d))
    # the rear door's glass ends; behind it the C-pillar is painted
    sg, sh = PANE_END
    c1 = side_part(sg - 0.04)
    c1.update(GB=(gb_x(sg) - 0.002, sg, belt(sg) + 0.012), GT=gt(sh))
    c1.update(roof_part(sh))
    st.append(("C1", c1))
    # the spoiler's upper edge, its lower edge, and the glass's head under
    # it. The edge is straight from the centre line to each tip (RE on the
    # line through R1), so the stop lamp in it is the same face on LOD1.
    zs = car.roof_z(SPOILER_S, "RC")
    rl = side_part(3.44)
    rl.update(GB=(gb_x(3.46) - 0.004, 3.46, belt(3.46) + 0.011), GT=(0.632, 3.42, 1.318),
              RE=(0.572, SPOILER_S - 0.020, zs - 0.0223), R1=(0.46, SPOILER_S - 0.005, zs - 0.018),
              RC=(0.0, SPOILER_S, zs))
    zk = zs - SPOILER_DROP
    rk = side_part(3.49)
    rk.update(GB=(gb_x(3.51) - 0.005, 3.51, belt(3.51) + 0.011), GT=(0.626, 3.48, 1.300),
              RE=(0.569, SPOILER_S - 0.017, zk - 0.0209), R1=(0.46, SPOILER_S - 0.002, zk - 0.017),
              RC=(0.0, SPOILER_S + 0.003, zk))
    gs, gz = GLASS_HEAD
    rg = side_part(3.54)
    rg.update(GB=(gb_x(3.56) - 0.006, 3.56, belt(3.56) + 0.011), GT=(0.620, 3.54, 1.280),
              RE=(0.550, gs + 0.007, gz - 0.035), R1=(0.445, gs + 0.003, gz - 0.015),
              RC=(0.0, gs, gz))
    st += [("RL", rl), ("RK", rk), ("RG", rg)]
    st.append(("R0", car.cap_station("rear")))
    return st


# ================================================================ tube cells
TUBE_CELLS = [
    # the headlamp's end on the wing, the indicator's
    dict(hi="SH", seg=("F0", "FR"), levels=(0, 1), kind="ind"),
    dict(hi="SH", seg0="F0", levels=(0, 1), cut="tip", kind="ind"),
    # under the spoiler's edge, down to the glass: black
    dict(rows=("RE", "R1"), seg=("RK", "RG"), kind="sail"),
    dict(rows=("R1", "RC"), seg=("RK", "RG"), kind="sail"),
    dict(rows=("RE", "RC"), seg=("RK", "RG"), kind="sail"),
]
COWL_SEG = ("F3", "CW")
FLAT_STATIONS = ("F0", "FR", "F1", "F2", "F3")
# above the belt, a painted face that the side island sees at under half its
# area (the rear pillar's rounding) lies on the plain paint patch
SQUEEZED = (0.5, 1.0)
_G33, _G34 = ("glass", 33), ("glass", 34)
_SIDE = {("CW", "A1"): "sail", ("A1", "HD"): _G33, ("HD", "H1"): _G33, ("H1", "B1"): _G33,
         ("HD", "B1"): _G33, ("B1", "B2"): "pillar", ("B2", "C1"): _G34}
SIDE_GLASS = {0: _SIDE, 1: {**_SIDE, ("CW", "HD"): _G33},
              2: {("CW", "HD"): _G33, ("HD", "C1"): _G33}}
TOP_GLASS = {("CW", "A1"): ("glass", 32), ("A1", "HD"): ("glass", 32),
             ("CW", "HD"): ("glass", 32), ("RG", "R0"): ("glass", 35)}
# the high-mounted stop lamp in the spoiler's edge, 0.14 either side of the
# centre line
STOP_LAMP = dict(seg=("RL", "RK"), kind=("lamp", 2), half=0.140,
                 a=((0.06, 0.94), (0.14, 0.86)))

# ================================================================ tiers
_CAP0 = (K.SIDE_ROWS, tuple(r for r in K.TOP_ROWS if r != "R3"))
_COLS = ("GB", "GT", "RE", "RC")
_CAP1 = ("S1", "S2", "S3", "S4", "S5", "SH")
TIERS = {
    0: (None, [r for r in K.ROWS if r not in K.CAP_ONLY and r != "R3"],
        {"front": _CAP0, "rear": _CAP0}),
    1: (["F0", "F2", "CW", "HD", "B1", "B2", "C1", "RL", "RK", "RG", "R0"],
        ("S1", "S4", "S5", "SH", "GB", "GT", "RE", "RC"),
        {"front": (_CAP1, _COLS), "rear": (_CAP1, _COLS)}),
    2: (["F0", "CW", "HD", "C1", "RG", "R0"], ("S1", "SH", "GT", "RC"),
        {"front": (("S1", "S5", "SH"), _COLS),
         "rear": (("S1", "S4", "S5", "SH"), _COLS)}),
}
STRIP_COLS = {(2, "front", "S1"): ("RC", "RE", "SIDE"),
              (2, "rear", "S1"): ("RC", "RE", "SIDE")}
WIDE_SILL = {2: HW}
CREASE = {0: ("F2", "R0"), 1: ("CW", "R0")}

# The rear quarter's normals are authored (car_kit.smooth_normals()). Behind
# the rear door glass's rear edge (C1, s 3.26 at its head) the pillar turns
# into the tail on a few long faces that fan from the glass's corners and
# the spoiler's tip; their averaged normals swung from vertex to vertex and
# the highlight broke into a crumple over the shoulder. The region in side
# view, (s, z): over the belt from 0.16 ahead of that edge, under it only
# from s 3.40 (the door's shoulder keeps its own normals, so its highlight
# runs unbroken to the shut line), to past the tail and over the roof's
# edge, fading in over 0.12; across the tail it ends between x 0.60 and
# 0.40, so the tailgate keeps its own normals. LOD1 has the same fans on
# fewer stations and takes the same rule.
_QUARTER = dict(poly=((3.10, 1.80), (3.10, 1.12), (3.40, 1.02), (3.40, 0.62), (4.90, 0.62),
                      (4.90, 1.80)),
                fade=0.12, x=(0.40, 0.60), radius=0.30)
SMOOTH_NORMALS = {0: _QUARTER, 1: _QUARTER}

# LOD3: the side profile, extruded across the width. The roof's one point
# stands over the front seats and the roof stays high to the tail, which
# ends close behind the wheel.
LOD3_PROFILE = [(0.0, 0.50, "paint"), (0.12, 0.80, "paint"), (1.00, 0.99, "lod3_glass"),
                (2.30, 1.478, "paint"), (3.60, 1.388, "lod3_glass"), (3.835, 1.052, "paint"),
                (4.00, 0.50, "paint"), (3.96, 0.25, "lod3_under"), (3.37, 0.0, "lod3_under"),
                (0.82, 0.0, "lod3_under"), (0.06, 0.20, "paint")]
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
PROJ = dict(front_z=0.15, rear_z=0.18, under=(1.1, 2.2), glass_side=(1.02, 0.90),
            glass_ws=((1.00, 0.99), (0.866, 0.500)),
            glass_tg=((3.835, 1.052), (-0.652, 0.758)))

# ================================================================ wheels
# small wheels: 0.30 over a 0.185 tyre, a tall sidewall round a 15 inch rim
WHEEL_PROFILE = {
    0: [(-TYRE_W / 2, WHEEL_R), (0.071, WHEEL_R), (TYRE_W / 2, 0.273), (0.0945, 0.205),
        (0.060, 0.188), (0.082, 0.056)],
    1: [(-TYRE_W / 2, WHEEL_R), (TYRE_W / 2, WHEEL_R)],
}
WHEEL_SIDES = {0: 16, 1: 8}
TREAD_SEGS = {0: (0, 2), 1: (0, 1)}

# ================================================================ mirrors
MIRROR_C = (1.42, 1.045)                   # housing centre (s, z)
MIRROR_SECTION = {     # (ds, dz) round the housing, the mirror's face between last and first
    0: [(0.050, -0.044), (0.014, -0.058), (-0.030, -0.050), (-0.058, -0.022), (-0.062, 0.012),
        (-0.042, 0.040), (0.000, 0.054), (0.050, 0.050)],
    1: [(0.050, -0.046), (-0.004, -0.058), (-0.048, -0.036), (-0.062, 0.008),
        (-0.036, 0.046), (0.050, 0.052)],
}
_ARM = (1.425, 0.998)
MIRROR_LOFT = {   # x, scale, centre (s, z): a slim arm, then the housing, rounded at its end
    0: [(0.755, 0.30, _ARM), (0.821, 0.30, _ARM), (0.833, 0.80, MIRROR_C),
        (0.855, 0.98, MIRROR_C), (0.935, 1.0, MIRROR_C), (0.971, 0.84, MIRROR_C),
        (0.980, 0.52, MIRROR_C)],
    1: [(0.755, 0.80, MIRROR_C), (0.980, 0.46, MIRROR_C)],
}
MIRROR_GLASS_SEG = {0: (3, 4), 1: (0,)}

# ================================================================ extras
EXTRAS = {0: ("wiper", "fin")}
WIPER = dict(x=(-0.04, 0.32), foot="R0", head="RG", at=0.12, off=0.014, half=(0.012, 0.007),
             pivot=0.035, reach=0.17)
FIN = dict(s=(3.30, 3.42), top=(3.410, 0.036), half=(0.020, 0.006))
AXLE_SIDES = 4                      # LOD2's wheels: a square bar a corner down

CAR = K.Car(sys.modules[__name__])
