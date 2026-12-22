# SPDX-License-Identifier: GPL-3.0-or-later

"""suv_compact: the car's shape as data for scripts/car_kit.py.

numpy only, so the texture generator (suv_atlas.py, system Python) and
build.py (Blender) read one description. The kit lofts the body through the
stations below, lays the two end grids, cuts the cells into lamps, panes and
trim by the tables, and maps every face of every tier onto the atlas rects;
`CAR` is the result (car_kit.Car).

Build frame: metres, Z up, front toward -Y, +X the driver's left, origin on
the ground at the centre of the body's plan box. Along the car, s is
measured from the front bumper (y = s - L / 2).

The car: a five-door compact SUV, 4.40 x 1.79 x 1.61 m on a 2.65 m
wheelbase and 0.34 m wheels. A bluff nose with slim lamps high under the
bonnet's edge, the cowl 1.13 high, a windscreen at 26 degrees, the roof
highest over the front seats and falling 0.13 to a short spoiler, a
tailgate glass 48 degrees from upright. Two side panes and a sliver under
a belt that kicks up behind the rear door. Unpainted black cladding runs
round the whole car as one lower band, to z 0.45, and round each arch as a
proud band (ARCH_BAND, solids of their own).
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

ASSET = "suv_compact"
BODY_CLASS = "car"
PPM = 128.0
SC = 2

# ================================================================ dimensions
L = 4.40
HW = 0.895                          # half the width (1.79): the arch bands' faces
WHEEL_R, TYRE_W, TRACK = 0.34, 0.215, 1.56
S_AXLE = (0.87, 3.52)               # from the front bumper: 0.87 / 0.88 overhangs
ARCH_R, ARCH_DZ = 0.396, 0.015      # arch opening, its centre above the axle
LINER_X = 0.47                      # the arch liner's inner wall
ARCH_SIDES = {0: 14, 1: 5}

# The cladding: the sill and the bumpers' feet are black up to the S2 row
# (z 0.45), on every tier; the kit's sill pair is SB-S2, which the far
# tiers keep as one strip.
SILL = ("SB", "S2")

# The section amidships: fullest at the door's middle (S4), barrelled down
# to the cladding, leaning in above the shoulder crease (S5) to the belt
# (SH). In plan the body tapers toward both ends, the belt most at the tail
# (the kicked belt climbs the glasshouse's own lean), and the rows at arch
# height stand a little proud round the wheels, inside the arch bands' faces.
W_MID = dict(SB=0.836, S1=0.862, S2=0.866, S3=0.876, S4=0.882, S5=0.877, SH=0.838)
TAPER_F = dict(SB=0.026, S1=0.022, S2=0.006, S3=0.004, S4=0.012, S5=0.024, SH=0.036)
TAPER_R = dict(SB=0.015, S1=0.012, S2=0.006, S3=0.008, S4=0.020, S5=0.036, SH=0.135)
TAPER_S = ((0.45, 1.70), (3.00, 3.90))
FLARE = dict(S1=0.008, S2=0.011, S3=0.009, S4=0.005)
FLARE_LEN = dict(S1=0.42, S2=0.42, S3=0.42, S4=0.32)
Z_MID = dict(SB=0.270, S1=0.345, S2=0.450, S3=0.660, S4=0.850)
SHOULDER = 0.085                    # the crease (S5) under the belt
Z_BLEND = dict(front=(0.38, 1.20), crease=0.92, rear=(3.62, 3.98))

# The ends, row by row: z on the centre line, z at the side (None: the
# belt's), the setback from the bumper line at the centre, the bow across
# the face, the distance D from the bumper line at which the row reaches the
# body side, and the plan corner's superellipse exponent.
#
# The nose: black from the lip to 0.45 (an intake slot and the fog lamps
# are in it), a bumper face standing upright to 0.61 (its middle the
# intake's upper half, with the plate on it), rolling back to 0.76 and
# 0.80; over that the slim grille and beside it the lamps (0.80 to 0.95),
# leaning back to the bonnet's leading edge, 0.15 behind the bumper. The
# lamps' feet climb round the corner to the shoulder crease. Rounded plan
# corners (exponents 3.0 to 3.2).
#
# The tail: black to 0.47, a painted bumper to the tailgate's foot at 0.70,
# the tailgate leaning forward 17 degrees to the lamps' feet at 1.075; the
# lamps' lower strip to 1.125 and their upper strip to the glass's foot
# (1.17 on the centre line, 0.205 ahead of the bumper line), which climbs
# round the corner to the kicked belt.
CAP = {
    "front": dict(
        rows=dict(SB=(0.215, 0.215, 0.105, 0.035, 0.38, 3.2),
                  S1=(0.300, 0.300, 0.042, 0.040, 0.37, 3.2),
                  S2=(0.450, 0.450, 0.000, 0.045, 0.36, 3.2),
                  S3=(0.610, 0.605, 0.000, 0.045, 0.36, 3.2),
                  S4=(0.760, 0.790, 0.026, 0.050, 0.38, 3.1),
                  S5=(0.800, 0.850, 0.054, 0.055, 0.40, 3.0),
                  SH=(0.950, None, 0.150, 0.060, 0.405, 3.0)),
        # inner columns: the intake's and the grille's ends are one slanted
        # line a side (RE), leaning in toward the lamps' heads
        inner=dict(RC=0.0, R3=0.14, R2=0.27,
                   R1=dict(SB=0.40, S1=0.42, S2=0.42, S3=0.41, S4=0.40, S5=0.385, SH=0.345),
                   RE=dict(SB=0.50, S1=0.56, S2=0.55, S3=0.52, S4=0.47, S5=0.445, SH=0.405)),
        outer=dict(K3=20.0, GT=38.0, K2=54.0, GB=68.0, K1=80.0),
        rise=dict(S4=3.0, S5=3.0), rise_default=2.2),
    "rear": dict(
        rows=dict(SB=(0.270, 0.270, 0.070, 0.030, 0.28, 3.0),
                  S1=(0.345, 0.345, 0.020, 0.040, 0.28, 3.0),
                  S2=(0.470, 0.450, 0.000, 0.045, 0.29, 3.0),
                  S3=(0.700, 0.690, 0.012, 0.045, 0.30, 3.0),
                  S4=(1.075, 1.095, 0.125, 0.045, 0.33, 3.0),
                  S5=(1.125, 1.150, 0.160, 0.040, 0.37, 3.2),
                  SH=(1.170, None, 0.205, 0.030, 0.39, 4.0)),
        inner=dict(RC=0.0, R3=0.13, R2=0.275, R1=0.37,
                   RE=dict(SB=0.575, S1=0.575, S2=0.575, S3=0.575, S4=0.430, S5=0.430, SH=0.570)),
        outer=dict(K3=14.0, GT=28.0, K2=50.0, GB=64.0, K1=78.0),
        rise=dict(SH=5.0), rise_default=2.0),
}
FLUSH = {}                          # S2 stands on both bumper lines, and every tier keeps it

PLATE_W, PLATE_H = 0.52, 0.11
PLATE_Z = {"front": (0.478, 0.588), "rear": (0.795, 0.905)}     # the rear one on the tailgate
PLATE_DEPTH = 0.012

# ---------------------------------------------------------------- cap cells
DRL_B = 0.66              # the daytime strip over the high beam: the beam's share below it
GRILLE_TOP = 0.86         # the grille's head under the bonnet's edge, a share of the lamp band
INTAKE = (0.16, 0.84)     # the intake's slot in the black bumper foot, a share of its height
FOG = (0.12, 0.88, 0.30, 0.94)      # the fog lamp in the cladding's corner cell
REFLECTOR = (0.400, 0.560, 0.515, 0.550)    # the bumper's red reflectors: x0, x1, z0, z1 (LOD0)
CAP_CELLS = {
    "front": [
        # the black foot: one intake slot, and over it the intake's upper
        # half round the plate, both ending on one slanted line (the RE
        # column, under the lamps' inner ends); a round fog lamp in each
        # corner
        dict(rows=("S1", "S2"), co=("R3", "R2", "R1", "RE"), inset=(0.0, 1.0) + INTAKE,
             kind="intake", rest="lip"),
        dict(rows=("S1", "S2"), cols=("K3", "GT"), inset=FOG, kind="foglamp", rest="pod"),
        dict(rows=("SB", "S1"), kind="lip"),
        dict(rows=("S1", "S2"), kind="lip"),
        dict(rows=("SB", "S2"), kind="lip"),
        dict(rows=("S2", "S3"), co=("R3", "R2", "R1", "RE"), kind="intake"),
        # the grille: a slim band from lamp to lamp
        dict(hi="SH", cols=("RC", "RE"), levels=(2,), kind="grille"),
        dict(hi="SH", co=("R3", "R2", "R1", "RE"), inset=(0.0, 1.0, 0.0, GRILLE_TOP),
             kind="grille"),
        # each lamp from its inner end out: the high beam under one straight
        # daytime strip, the low beam, the indicator in the swept tip
        dict(hi="SH", co=("K3", "GT"), split_b=(DRL_B, ("lamp", 8), ("lamp", 9))),
        dict(hi="SH", co=("K2", "GB"), kind=("lamp", 7)),
        dict(hi="SH", co=("K1", "SIDE"), kind="ind"),
    ],
    "rear": [
        dict(rows=("SB", "S1"), kind="lip"),
        dict(rows=("S1", "S2"), kind="lip"),
        dict(rows=("SB", "S2"), kind="lip"),
        # a slim red reflector in each end of the painted bumper (LOD0 only)
        dict(rect=REFLECTOR, kind="reflector", other="reflector", levels=(0,),
             other_levels=(0,)),
        # the lamps stand under the glass, in two strips that are rows and
        # three parts that are column groups, so the far tiers' wider cells
        # carry the same lenses. The upper strip: the tail and brake lamp,
        # across the tailgate's shut line (the GT column) to the corner. The
        # slim lower strip: the reverse lamp on the tailgate, the indicator
        # on the quarter. Round the corner, both strips: the tail lamp.
        dict(hi="SH", co=("K3", "GT"), kind=("lamp", 3)),
        dict(hi="SH", co=("K2", "GB"), kind=("lamp", 3)),
        dict(hi="SH", co=("K1", "SIDE"), kind=("lamp", 1)),
        dict(rows=("S4", "S5"), co=("K3", "GT"), kind=("lamp", 6)),
        dict(rows=("S4", "S5"), co=("K2", "GB"), kind="ind"),
        dict(rows=("S4", "S5"), co=("K1", "SIDE"), kind=("lamp", 1)),
    ],
}

# ================================================================ profiles
# The belt: 1.05 at the A-pillar's foot, 1.13 at the rear door's glass, and
# kicked up 0.14 behind it, under the sliver of a third pane.
BELT = ((0.30, 0.936), (0.46, 0.958), (0.62, 0.975), (0.87, 0.998), (1.12, 1.025),
        (1.35, 1.052), (2.40, 1.092), (3.22, 1.128), (3.31, 1.136), (3.57, 1.272),
        (3.80, 1.294), (4.01, 1.288), (4.25, 1.262))
# the bonnet's centre line: rolling up from its leading edge, then about 10
# degrees to the cowl
BONNET_C = ((0.150, 0.950), (0.190, 0.976), (0.27, 0.997), (0.45, 1.024), (0.75, 1.068),
            (1.05, 1.112), (1.12, 1.130))
BONNET_CROWN = 0.095
ROOF_C = ((1.93, 1.533), (2.18, 1.584), (2.40, 1.603), (2.58, 1.606), (2.85, 1.600),
          (3.25, 1.566), (3.62, 1.520), (3.95, 1.472))
A_GT_TOP_Z = 1.464
GLASS_TOP = ((2.00, 1.464), (2.35, 1.482), (2.80, 1.478), (3.24, 1.452), (3.56, 1.418))
ROOF_CROWN = dict(RE=-0.050, R1=-0.022, R2=-0.010, R3=-0.003, RC=0.0)
ROOF_X = dict(R1=0.50, R2=0.34, R3=0.17, RC=0.0)
ROOF_EDGE = ((1.93, 0.618), (2.90, 0.618), (3.62, 0.606), (3.95, 0.584))
ROOF_SPARE = ("R2", "R3")
ROOF_STATIONS = ("B1", "B2", "C1", "C2", "D1", "RL", "RK", "RG")
GT_X = 0.648                        # the side glass's head: 23 degrees of tumblehome
GB_X = (0.828, 0.022)
SCREEN = dict(bulge=0.016, normal=(0.445, 0.895), bow=0.010,
              k={"GT": 0.0, "RE": 0.0, "R1": 0.75, "R2": 0.95, "R3": 1.0, "RC": 1.0})

# ================================================================ stations
BONNET_F = (0.24, 0.58, 0.955)
ROLL_F = 0.04
ROLL_SIDE = dict(SB=0.06, S1=0.06, S2=0.06, S3=0.06, S4=0.06, S5=0.06, SH=0.10)
# The A-pillar: a band of constant width beside the windscreen's side edge
# (RE from the cowl to the header, 25 degrees in side view); the side
# glass's front edge (GT) runs parallel to it, A_PILLAR behind.
A_PILLAR = 0.085
_RE0, _RE1 = (1.165, 1.095), (1.965, 1.497)
A_GT_BASE_Z = 1.082
A_GT_BASE = K.pillar_s(_RE0, _RE1, A_PILLAR, A_GT_BASE_Z)
A_GT_TOP = K.pillar_s(_RE0, _RE1, A_PILLAR, A_GT_TOP_Z)
# the spoiler: the roof runs 0.045 past the glass's head and ends in an
# upright edge 24 mm tall, which carries the stop lamp
SPOILER_S, SPOILER_DROP = 3.95, 0.024
GLASS_HEAD = (3.905, 1.432)
# the shoulder crease does not kick with the belt: from the rear door's
# glass it runs on straight into the tail lamps' heads
CREASE_S0 = 3.22


def _side(car, s):
    """The side rows at s, the crease kept off the belt's kick."""
    d = car.side_part(s)
    if s > CREASE_S0:
        z0 = car.belt(CREASE_S0) - SHOULDER
        s1, z1 = car.cap_s_side("rear", "S5"), car.cap_ze("rear", "S5")
        m0 = 0.040                              # the belt's own slope along the doors
        t = min((s - CREASE_S0) / (s1 - CREASE_S0), 1.0)
        z = z0 + m0 * (s - CREASE_S0) + (z1 - z0 - m0 * (s1 - CREASE_S0)) * t * t
        d["S5"] = (d["S5"][0], s, z)
    return d


def stations(car):
    """Every LOD0 station as (name, {row: (x, s, z)}) for the x >= 0 half,
    front to rear."""
    hw, belt, gb, gt, gb_x = car.hw, car.belt, car.gb, car.gt, car.gb_x
    roof_part = car.roof_part
    st = []
    f0 = car.cap_station("front")
    cw = car.side_part(1.16)
    cw.update(GB=(min(0.832, hw("SH", 1.20) - 0.012), 1.20, belt(1.20) + 0.010),
              GT=(0.800, A_GT_BASE, A_GT_BASE_Z),
              RE=(0.690, 1.165, 1.095), R1=(0.52, 1.140, 1.113), R2=(0.35, 1.127, 1.124),
              R3=(0.175, 1.121, 1.129), RC=(0.0, 1.12, 1.130))
    hd = car.side_part(1.93)
    hd.update(GB=gb(1.93), GT=(GT_X, A_GT_TOP, A_GT_TOP_Z), RE=(0.618, 1.965, 1.497),
              R1=(0.50, 1.950, 1.514), R2=(0.34, 1.940, 1.525), R3=(0.17, 1.932, 1.531),
              RC=(0.0, 1.93, 1.533))
    st.append(("F0", f0))
    st.append(("FR", car.roll(f0, cw, ROLL_F, ROLL_SIDE)))
    for k, f in enumerate(BONNET_F):
        st.append(("F%d" % (k + 1), car.bonnet(f0, cw, f)))
    st.append(("CW", cw))
    st.append(("A1", car.screen(cw, hd, 1.0 / 3.0, 1.40, 0.18)))
    st.append(("HD", hd))
    # the B-pillar, upright; the slim bar between the rear door's glass and
    # the sliver, leaning forward a little
    for name, sg, st_ in (("B1", 2.34, 2.34), ("B2", 2.46, 2.46),
                          ("C1", 3.255, 3.235), ("C2", 3.295, 3.270)):
        d = _side(car, sg)
        d.update(GB=gb(sg), GT=gt(st_))
        d.update(roof_part(st_))
        st.append((name, d))
    # the sliver's blunt rear end, where the kicked belt has all but met
    # the glass's head
    d1 = _side(car, 3.56)
    d1.update(GB=(gb_x(3.575) - 0.002, 3.575, belt(3.575) + 0.012), GT=gt(3.555, 0.640))
    d1.update(roof_part(3.56))
    st.append(("D1", d1))
    # behind it the quarter's panel lines run to the rear glass's foot
    r0 = car.cap_station("rear")

    def run(row, p, s):
        (x0, s0, z0), (x1, s1, z1) = p, r0[row]
        f = (s - s0) / (s1 - s0)
        return (x0 + (x1 - x0) * f, s, z0 + (z1 - z0) * f)
    # the spoiler's upper edge, its lower edge, and the glass's head under
    # it. The edge is straight from the centre line to each tip (RE on the
    # line through R1), so the stop lamp in it is the same face on LOD1.
    zs = car.roof_z(SPOILER_S, "RC")
    rl = _side(car, 3.77)
    rl.update(GB=(gb_x(3.79) - 0.004, 3.79, belt(3.79) + 0.011), GT=run("GT", d1["GT"], 3.77),
              RE=(0.584, 3.930, zs - 0.0223), R1=(0.475, 3.945, zs - 0.018),
              RC=(0.0, SPOILER_S, zs))
    zk = zs - SPOILER_DROP
    rk = _side(car, 3.82)
    rk.update(GB=(gb_x(3.85) - 0.005, 3.85, belt(3.85) + 0.011), GT=run("GT", d1["GT"], 3.84),
              RE=(0.581, 3.933, zk - 0.0209), R1=(0.475, 3.948, zk - 0.017),
              RC=(0.0, SPOILER_S + 0.003, zk))
    gs, gz = GLASS_HEAD
    rg = _side(car, 3.87)
    rg.update(GB=(gb_x(3.91) - 0.006, 3.91, belt(3.91) + 0.011), GT=run("GT", d1["GT"], 3.90),
              RE=(0.562, gs + 0.007, gz - 0.035), R1=(0.46, gs + 0.003, gz - 0.015),
              RC=(0.0, gs, gz))
    st += [("RL", rl), ("RK", rk), ("RG", rg)]
    st.append(("R0", r0))
    return st


# ================================================================ tube cells
TUBE_CELLS = [
    # the cladding: the sill, black to the S2 row
    dict(rows=("SB", "S1"), kind="lip"),
    dict(rows=("S1", "S2"), kind="lip"),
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
_G33, _G34 = ("glass", 33), ("glass", 34)
SIDE_GLASS = {
    0: {("CW", "A1"): "sail", ("A1", "HD"): _G33, ("HD", "B1"): _G33, ("B1", "B2"): "pillar",
        ("B2", "C1"): _G34, ("C1", "C2"): "pillar", ("C2", "D1"): _G34},
    1: {("CW", "HD"): _G33, ("HD", "B1"): _G33, ("B1", "B2"): "pillar", ("B2", "C1"): _G34,
        ("C1", "D1"): _G34},
    2: {("CW", "HD"): _G33, ("HD", "D1"): _G33},
}
TOP_GLASS = {("CW", "A1"): ("glass", 32), ("A1", "HD"): ("glass", 32),
             ("CW", "HD"): ("glass", 32), ("RG", "R0"): ("glass", 35)}
# the high-mounted stop lamp in the spoiler's edge, 0.17 either side of the
# centre line
STOP_LAMP = dict(seg=("RL", "RK"), kind=("lamp", 2), half=0.170,
                 a=((0.06, 0.94), (0.14, 0.86)))

# ================================================================ tiers
_CAP0 = (K.SIDE_ROWS, tuple(r for r in K.TOP_ROWS if r != "R3"))
_COLS = ("GB", "GT", "RE", "RC")
_CAP1 = ("SB", "S2", "S3", "S4", "S5", "SH")
TIERS = {
    0: (None, [r for r in K.ROWS if r not in K.CAP_ONLY and r != "R3"],
        {"front": _CAP0, "rear": _CAP0}),
    1: (["F0", "CW", "HD", "B1", "B2", "C1", "D1", "RL", "RK", "RG", "R0"],
        ("SB", "S2", "S5", "SH", "GT", "RE", "RC"),
        {"front": (("SB", "S2", "S3", "S5", "SH"), _COLS), "rear": (_CAP1, _COLS)}),
    2: (["F0", "CW", "HD", "D1", "RG", "R0"], ("SB", "S2", "SH", "GT", "RC"),
        {"front": (("SB", "S2", "S5", "SH"), _COLS),
         "rear": (("SB", "S2", "S4", "S5", "SH"), _COLS)}),
}
STRIP_COLS = {(2, "front", "SB"): ("RC", "SIDE"),
              (2, "rear", "SB"): ("RC", "SIDE"),
              (2, "front", "S2"): ("RC", "SIDE"),
              (2, "rear", "S2"): ("RC", "RE", "SIDE")}
WIDE_SILL = {2: HW}
CREASE = {0: ("F2", "D1"), 1: ("CW", "D1")}

# The rear quarter's normals are authored (car_kit.smooth_normals()). Behind
# the sliver's blunt end (D1, s 3.56) the pillar turns into
# the tail on a few long faces that fan from the glass's corners and the
# spoiler's tip; their averaged normals swung from vertex to vertex and the
# highlight broke into a starburst. The region in side view, (s, z):
# from 0.18 ahead of that edge to past the tail, from under the shoulder to
# over the roof's edge, fading in over 0.12; across the tail it ends between
# x 0.60 and 0.40, so the tailgate keeps its own normals. LOD1 has the same
# fans on fewer stations and takes the same rule.
_QUARTER = dict(poly=((3.38, 0.78), (4.90, 0.78), (4.90, 1.80), (3.38, 1.80)),
                fade=0.12, x=(0.40, 0.60), radius=0.30)
SMOOTH_NORMALS = {0: _QUARTER, 1: _QUARTER}

# LOD3: the side profile, extruded across the width. The lower strip is the
# cladding's band, to z 0.45; the roof's high point stands over the front
# seats, so the roof still falls to the raked tail.
LOD3_PROFILE = [(0.0, 0.45, "paint"), (0.15, 0.95, "paint"), (1.12, 1.13, "lod3_glass"),
                (1.93, 1.530, "paint"), (2.55, 1.600, "paint"), (3.93, 1.470, "lod3_glass"),
                (4.195, 1.17, "paint"), (4.40, 0.47, "lod3_under"), (4.33, 0.26, "lod3_under"),
                (3.52, 0.0, "lod3_under"), (0.87, 0.0, "lod3_under")]
LOD3_SIDES = [((2, 3, 4, 5, 6), "lod3_glass"), ((7, 8, 9, 10, 0), "lod3_under"),
              ((0, 1, 2, 6, 7), "paint")]

# ================================================================ atlas layout
# rects (x, y, w, h) in atlas pixels, V up
R_SIDE_L = (32, 32, 580, 204)
R_SIDE_R = (32, 244, 580, 204)
R_TOP = (32, 464, 580, 120)
R_GLASS_SIDE = (32, 608, 364, 72)
R_GLASS_BAND = (32, 704, 364, 72)
R_GLASS_WS = (416, 608, 192, 128)
R_GLASS_TG = (416, 752, 200, 68)
R_FRONT = (640, 32, 124, 108)
R_REAR = (640, 164, 124, 160)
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
PROJ = dict(front_z=0.17, rear_z=0.22, under=(1.1, 2.2), glass_side=(1.14, 1.00),
            glass_ws=((1.12, 1.13), (0.895, 0.445)),
            glass_tg=((4.195, 1.17), (-0.742, 0.670)))

# ================================================================ wheels
WHEEL_PROFILE = {
    0: [(-TYRE_W / 2, WHEEL_R), (0.085, WHEEL_R), (TYRE_W / 2, 0.312), (0.109, 0.238),
        (0.086, 0.068)],
    1: [(-TYRE_W / 2, WHEEL_R), (TYRE_W / 2, WHEEL_R)],
}
WHEEL_SIDES = {0: 16, 1: 8}
TREAD_SEGS = {0: (0, 2), 1: (0, 1)}

# ================================================================ mirrors
MIRROR_C = (1.555, 1.172)                  # housing centre (s, z)
MIRROR_SECTION = {     # (ds, dz) round the housing, the mirror's face between last and first
    0: [(0.054, -0.052), (0.014, -0.066), (-0.034, -0.058), (-0.062, -0.026), (-0.066, 0.012),
        (-0.046, 0.046), (0.000, 0.062), (0.054, 0.058)],
    1: [(0.054, -0.054), (-0.004, -0.066), (-0.052, -0.042), (-0.066, 0.008),
        (-0.040, 0.052), (0.054, 0.060)],
}
_ARM = (1.560, 1.118)
MIRROR_LOFT = {   # x, scale, centre (s, z): a slim arm, then the housing, rounded at its end
    0: [(0.780, 0.30, _ARM), (0.846, 0.30, _ARM), (0.858, 0.80, MIRROR_C),
        (0.880, 0.98, MIRROR_C), (0.960, 1.0, MIRROR_C), (0.996, 0.84, MIRROR_C),
        (1.005, 0.52, MIRROR_C)],
    1: [(0.780, 0.80, MIRROR_C), (1.005, 0.46, MIRROR_C)],
}
MIRROR_GLASS_SEG = {0: (3, 4), 1: (0,)}

# ================================================================ extras
# The arch bands: black cladding round each wheel arch, a flat face on the
# body's full width (HW), 0.059 wide and chamfered back into the skin; its
# inner edge a few millimetres inside the arch's cut, on the cut's own
# corners. One closed wedge an arch, mapped on the side island, where the
# atlas paints the band's texels black for them and for the far tiers'
# flat sides: LOD1 keeps the wedge over the arch's top alone (it holds the
# plan box), LOD2 none.
ARCH_BAND = dict(r0=ARCH_R - 0.004, r1=0.451, x_in=0.848,
                 arc={0: (0.0, 180.0), 1: (60.0, 120.0)})


def arch_bands(car, level):
    """The four arch bands of *level* as face lists."""
    d = ARCH_BAND
    n = car.ARCH_SIDES[level]
    a0, a1 = car.ARCH_ARC
    lo, hi = d["arc"][level]
    angles = [a0 + (a1 - a0) * k / n for k in range(n + 1)]
    angles = [math.radians(a) for a in angles if lo - 1.0 <= a <= hi + 1.0]
    zc = car.WHEEL_R + car.ARCH_DZ
    out = []
    for sc in car.S_AXLE:
        for sign in (1, -1):
            isl = "side_l" if sign > 0 else "side_r"

            def ring(r, x):
                return [car.P(sign * x, sc + r * math.cos(a), zc + r * math.sin(a))
                        for a in angles]
            A, B, C = ring(d["r0"], car.HW), ring(d["r1"], car.HW), ring(d["r0"], d["x_in"])
            quads = [[A[0], B[0], C[0]], [A[-1], C[-1], B[-1]]]
            for k in range(len(angles) - 1):
                quads += [[A[k], A[k + 1], B[k + 1], B[k]],      # the face
                          [B[k], B[k + 1], C[k + 1], C[k]],      # the chamfer, into the skin
                          [C[k], C[k + 1], A[k + 1], A[k]]]      # the edge inside the arch
            if sign < 0:
                quads = [q[::-1] for q in quads]
            out.append([K.Face(q, "lip", smooth=False, island=isl) for q in quads])
    return out


# low flush rails, their feet sunk in the roof and their ends run down into it
RAIL_X = 0.522
RAIL_SECTION = {0: [(0.013, 0.0), (0.008, 0.036), (-0.008, 0.036), (-0.013, 0.0)],
                }
RAIL_STATIONS = {0: [(2.16, -0.046), (2.27, -0.024), (3.00, -0.030), (3.66, -0.024),
                     (3.77, -0.046)],
                 }
EXTRAS = {0: (arch_bands, "rails", "wiper", "fin"), 1: (arch_bands,)}
WIPER = dict(x=(-0.05, 0.36), foot="R0", head="RG", at=0.12, off=0.014, half=(0.012, 0.007),
             pivot=0.035, reach=0.17)
FIN = dict(s=(3.52, 3.66), top=(3.648, 0.038), half=(0.022, 0.006))
AXLE_SIDES = 4                      # LOD2's wheels: a square bar a corner down

CAR = K.Car(sys.modules[__name__])
