# SPDX-License-Identifier: GPL-3.0-or-later

"""suv_mid: the car's shape as data for scripts/car_kit.py.

numpy only, so the texture generator (suv_mid_atlas.py, system Python) and
build.py (Blender) read one description. The kit lofts the body through the
stations below, lays the two end grids, cuts the cells into lamps, panes and
trim by the tables, and maps every face of every tier onto the atlas rects;
`CAR` is the result (car_kit.Car).

Build frame: metres, Z up, front toward -Y, +X the driver's left, origin on
the ground at the centre of the body's plan box. Along the car, s is
measured from the front bumper (y = s - L / 2).

The car: a five-door mid-size SUV, 4.485 x 1.79 x 1.68 m on a 2.69 m
wheelbase and 0.36 m wheels. A square, upright nose: a tall box grille
between two upright daytime bars, level lamps under a high, nearly flat
bonnet (leading edge 0.995, cowl 1.13). The windscreen at 29 degrees, the
roof level from the front seats to the tail (1.62 falling to 1.59) and on
it two raised rails that stand clear of the roof, 1.68 high. A level belt,
three panes a side under a level head, the third ending in a broad D-pillar
that leans forward with the tail; the tailgate glass 26 degrees from
upright. Squared wheel arches, five straight sides with a flat top, each
under a thin black band (ARCH_BAND, solids of their own); the sills black
to z 0.38 and the bumpers' lips to 0.34 and 0.36, the lips the bumpers'
foremost lines.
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

ASSET = "suv_mid"
BODY_CLASS = "car"
PPM = 128.0
SC = 2

# ================================================================ dimensions
L = 4.485
HW = 0.895                          # half the width (1.79): the arch bands' faces
WHEEL_R, TYRE_W, TRACK = 0.36, 0.225, 1.55
S_AXLE = (0.90, 3.59)               # from the front bumper: 0.90 / 0.895 overhangs
# The arches are squared: five straight sides on a circle of 0.42, so each
# has a flat top 0.36 long over two chamfered corners and upright ends. The
# flats stand 0.380 from the centre; a tyre turned 35 degrees reaches 0.360
# toward the chamfers and 0.365 toward the ends, so both near tiers cut the
# same five sides and keep 15 mm.
ARCH_R, ARCH_DZ = 0.420, 0.020      # arch opening, its centre above the axle
LINER_X = 0.46                      # the arch liner's inner wall
ARCH_SIDES = {0: 5, 1: 5}

# The section amidships: fullest at the door's middle (S4), nearly upright
# down to the black sill (to S1, z 0.38), leaning in above the shoulder
# crease (S5) to the belt (SH). In plan the body tapers a little toward
# both ends, and the rows at arch height stand a little proud round the
# wheels, inside the arch bands' faces.
W_MID = dict(SB=0.836, S1=0.862, S2=0.872, S3=0.880, S4=0.885, S5=0.880, SH=0.850)
TAPER_F = dict(SB=0.026, S1=0.022, S2=0.010, S3=0.018, S4=0.014, S5=0.024, SH=0.034)
TAPER_R = dict(SB=0.015, S1=0.012, S2=0.008, S3=0.010, S4=0.020, S5=0.028, SH=0.036)
TAPER_S = ((0.45, 1.70), (3.30, 4.25))
FLARE = dict(S1=0.006, S2=0.008, S3=0.008, S4=0.003)
FLARE_LEN = dict(S1=0.42, S2=0.42, S3=0.42, S4=0.32)
Z_MID = dict(SB=0.280, S1=0.380, S2=0.520, S3=0.680, S4=0.870)
SHOULDER = 0.080                    # the crease (S5) under the belt
Z_BLEND = dict(front=(0.38, 1.20), crease=0.95, rear=(3.95, 4.17))

# The belt: 1.00 at the lamps' heads, 1.07 at the A-pillar's foot, and from
# there back all but level, to 1.12 at the tail.
BELT = ((0.30, 0.990), (0.46, 1.010), (0.70, 1.026), (0.90, 1.038), (1.16, 1.054),
        (1.40, 1.068), (2.00, 1.084), (2.50, 1.094), (3.50, 1.108), (4.10, 1.116),
        (4.485, 1.118))
# the bonnet's centre line: rolling up from its leading edge, then about 6
# degrees to the cowl
BONNET_C = ((0.118, 0.995), (0.158, 1.018), (0.24, 1.034), (0.45, 1.056), (0.75, 1.088),
            (1.08, 1.122), (1.16, 1.132))
BONNET_CROWN = 0.090

# The ends, row by row: z on the centre line, z at the side (None: the
# belt's), the setback from the bumper line at the centre, the bow across
# the face, the distance D from the bumper line at which the row reaches the
# body side, and the plan corner's superellipse exponent.
#
# The nose: a black lip to 0.34 (S1, the bumper's foremost line; the light
# skid panel is drawn on it), a painted bumper upright to 0.715 with the
# intake's slot in its foot and the plate over that; from 0.715 the grille,
# and from 0.815 the lamps beside it, leaning back 26 degrees to the
# bonnet's leading edge at 0.995, 0.118 behind the bumper. Square plan
# corners.
#
# The tail: a black lip to 0.36 (S1, foremost), a painted bumper to its top
# at 0.72, the tailgate leaning forward 18 degrees to the lamps, which stand
# from 0.955 to the glass's foot at 1.12, 0.15 ahead of the bumper line.
# The lamps' joint (S5) is a grid row on LOD0; the far tiers cut one taller
# cell at the same share, so S5 stands at that share of the way from S4 to
# SH in everything: _share().
# The plate's rows (S2, S3) share one plan (the same width at the nose, the
# same bow), and the column beside the plate stands where the plate's end
# is 0.8 of the way to it and both lie on the boolean's 0.1 mm grid in s:
# the strips over and under the plate then keep the plate's corners.
X_R2 = 0.325
X_BAR = (0.44, 0.49)                # the daytime bar's two edges, upright
X_GRILLE, X_INTAKE = 0.378, 0.368   # the grille's and the intake's ends
# the tail lamps' parts: the indicator's strip along the head from IND_B of
# the lamps' height, and the reverse lamp's strip at the tailgate part's
# foot, to REV_B of the height under the indicator
IND_B, REV_B = 0.70, 0.39
_RE4, _REH = 0.47, 0.60             # the lamps' inner ends at their feet and heads


def _share(lo, hi, b):
    """A cap row at share b of the way from row *lo* to row *hi*."""
    return tuple(p + (q - p) * b for p, q in zip(lo, hi))


_BELT_R = K.tab(BELT, L - 0.32)     # the belt where the tail's SH row meets the side
_R4, _RH = (0.955, 0.965, 0.094, 0.038, 0.29, 3.4), (1.120, _BELT_R, 0.150, 0.034, 0.32, 3.6)
CAP = {
    "front": dict(
        rows=dict(SB=(0.225, 0.225, 0.060, 0.035, 0.38, 3.4),
                  S1=(0.340, 0.340, 0.000, 0.040, 0.36, 3.4),
                  S2=(0.460, 0.460, 0.006, 0.0473, 0.36, 3.4),
                  S3=(0.640, 0.640, 0.006, 0.0473, 0.36, 3.4),
                  S4=(0.715, 0.735, 0.012, 0.046, 0.36, 3.4),
                  S5=(0.815, 0.850, 0.032, 0.050, 0.38, 3.4),
                  SH=(0.995, None, 0.118, 0.056, 0.40, 3.4)),
        # inner columns: R2 just outside the plate; R1 and RE the daytime
        # bar's two edges, upright, the grille reaching most of the way to it
        inner=dict(RC=0.0, R3=0.15, R2=X_R2, R1=X_BAR[0],
                   RE=dict.fromkeys(K.SIDE_ROWS, X_BAR[1])),
        outer=dict(K3=20.0, GT=38.0, K2=56.0, GB=72.0, K1=85.0),
        rise=dict(S4=3.0, S5=3.0), rise_default=2.2),
    "rear": dict(
        rows=dict(SB=(0.270, 0.270, 0.070, 0.030, 0.27, 3.3),
                  S1=(0.360, 0.360, 0.000, 0.036, 0.25, 3.3),
                  S2=(0.500, 0.495, 0.004, 0.040, 0.25, 3.3),
                  S3=(0.720, 0.715, 0.016, 0.040, 0.26, 3.3),
                  S4=_R4,
                  S5=_share(_R4, _RH, IND_B),
                  SH=_RH[:1] + (None,) + _RH[2:]),
        # inner columns: R2 just outside the plate, RE the lamps' inner ends,
        # one straight line leaning out to the glass's lower corners
        inner=dict(RC=0.0, R3=0.13, R2=0.275, R1=0.37,
                   RE=dict(SB=0.60, S1=0.60, S2=0.60, S3=0.60, S4=_RE4,
                           S5=_RE4 + (_REH - _RE4) * IND_B, SH=_REH)),
        outer=dict(K3=14.0, GT=28.0, K2=50.0, GB=64.0, K1=78.0),
        rise=dict(SH=5.0), rise_default=2.0),
}
FLUSH = {}                          # S1 stands on both bumper lines, and every tier keeps it
FLUSH_AS = {"front": "S1", "rear": "S1"}

PLATE_W, PLATE_H = 0.52, 0.11
PLATE_Z = {"front": (0.495, 0.605), "rear": (0.765, 0.875)}     # the rear one on the tailgate
PLATE_DEPTH = 0.012

# ---------------------------------------------------------------- cap cells
GRILLE_TOP = 0.84         # the grille's head under the bonnet's edge, a share of the lamp band
GRILLE_A = (X_GRILLE - X_R2) / (X_BAR[0] - X_R2)    # the grille's end in the cell from R2 out
INTAKE_A = (X_INTAKE - X_R2) / (X_BAR[0] - X_R2)
BAR_A = X_BAR[0] / X_BAR[1]         # the far tiers' cell from the centre line to RE: the bar's edge
INTAKE = (0.10, 0.84)     # the intake's slot in the bumper's foot, a share of its height
REFLECTOR = (0.400, 0.560, 0.560, 0.595)    # the bumper's red reflectors: x0, x1, z0, z1 (LOD0)
_IN, _OUT, _CORNER = ("K3", "GT"), ("K2", "GB"), ("K1", "SIDE")
CAP_CELLS = {
    "front": [
        # the intake: one slot in the painted bumper's foot
        dict(rows=("S1", "S2"), co=("R3", "R2"), inset=(0.0, 1.0) + INTAKE, kind="intake"),
        dict(rows=("S1", "S2"), co=("R1",), inset=(0.0, INTAKE_A) + INTAKE, kind="intake"),
        dict(rows=("S1", "S2"), cols=("RC", "RE"), inset=(0.0, X_INTAKE / X_BAR[1]) + INTAKE,
             kind="intake"),
        # the grille: a tall box, its lower half under the lamps' feet
        dict(rows=("S4", "S5"), co=("R3", "R2"), kind="grille"),
        dict(rows=("S4", "S5"), co=("R1",), split_a=(GRILLE_A, "grille", "paint")),
        dict(rows=("S4", "S5"), cols=("RC", "RE"), split_a=(X_GRILLE / X_BAR[1], "grille", "paint")),
        dict(hi="SH", co=("R3", "R2"), inset=(0.0, 1.0, 0.0, GRILLE_TOP), kind="grille"),
        dict(hi="SH", co=("R1",), inset=(0.0, GRILLE_A, 0.0, GRILLE_TOP), kind="grille"),
        # each lamp from the grille out: one upright daytime bar, the high
        # beam, the low beam, the indicator in the corner
        dict(hi="SH", co=("RE",), levels=(0,), kind=("lamp", 9)),
        dict(hi="SH", cols=("RC", "RE"), split_a=(BAR_A, "grille", ("lamp", 9))),
        dict(hi="SH", co=_IN, kind=("lamp", 8)),
        dict(hi="SH", co=_OUT, kind=("lamp", 7)),
        dict(hi="SH", co=_CORNER, kind="ind"),
    ],
    "rear": [
        # a slim red reflector in each end of the painted bumper (LOD0 only)
        dict(rect=REFLECTOR, kind="reflector", other="reflector", levels=(0,),
             other_levels=(0,)),
        # the lamps: level blocks in two parts, cut by the tailgate's shut
        # line (the GT column). Along the head of both parts the indicator's
        # strip; under it the tail and brake lamp, and at the tailgate
        # part's foot the reverse lamp's strip. Round the corner: the tail
        # lamp.
        dict(rows=("S4", "S5"), co=_IN, split_b=(REV_B, ("lamp", 6), ("lamp", 3))),
        dict(rows=("S4", "S5"), co=_OUT, kind=("lamp", 3)),
        dict(rows=("S4", "S5"), co=_CORNER, kind=("lamp", 1)),
        dict(rows=("S5", "SH"), co=_IN + _OUT, kind="ind"),
        dict(rows=("S5", "SH"), co=_CORNER, kind=("lamp", 1)),
        # the far tiers: one cell from the lamps' feet to their heads
        dict(rows=("S4", "SH"), co=("GT",),
             stack=((REV_B * IND_B, ("lamp", 6)), (IND_B, ("lamp", 3)), (1.0, "ind"))),
        dict(rows=("S4", "SH"), co=("GB",), stack=((IND_B, ("lamp", 3)), (1.0, "ind"))),
        dict(rows=("S4", "SH"), co=("SIDE",), kind=("lamp", 1)),
    ],
}

# ================================================================ profiles
# the roof: rolling up from the windscreen's head to 1.62, and all but level
# from there to its rear edge
ROOF_C = ((1.88, 1.531), (2.02, 1.576), (2.20, 1.604), (2.45, 1.618), (2.80, 1.620),
          (3.40, 1.614), (3.85, 1.602), (4.06, 1.592), (4.11, 1.588))
GT_Z = 1.500                        # the side glass's head behind the front door
_LEAN = 0.365                       # the panes' lean: x per metre of height (20 degrees)
A_GT_TOP_Z = 1.452
GLASS_TOP = ((2.02, 1.452), (2.16, 1.482), (2.36, 1.498), (2.50, GT_Z), (4.06, GT_Z))
ROOF_CROWN = dict(RE=-0.050, R1=-0.020, R2=-0.009, R3=-0.003, RC=0.0)
ROOF_X = dict(R1=0.50, R2=0.34, R3=0.17, RC=0.0)
ROOF_EDGE = ((1.88, 0.628), (2.30, 0.652), (3.85, 0.650), (4.06, 0.640))
ROOF_SPARE = ("R2", "R3")
ROOF_STATIONS = ("H1", "B1", "B2", "C1", "C2", "D1", "RL", "RK", "RG")
GT_X = 0.705                        # the side glass's head: the roof is 1.41 wide there
# The side glass's foot stands in the pane's own plane over the belt, so
# the painted strip under the waist seal continues the glass: the far tiers'
# panes, which run down to the belt, keep LOD0's normals.
GB_LIFT = 0.030
GB_X = (0.836, GB_LIFT * _LEAN)
SCREEN = dict(bulge=0.016, normal=(0.485, 0.875), bow=0.010,
              k={"GT": 0.0, "RE": 0.0, "R1": 0.75, "R2": 0.95, "R3": 1.0, "RC": 1.0})

# ================================================================ stations
BONNET_F = (0.24, 0.58, 0.955)
ROLL_F = 0.04
ROLL_SIDE = dict(SB=0.06, S1=0.06, S2=0.06, S3=0.06, S4=0.06, S5=0.06, SH=0.10)
# The A-pillar: a band of constant width beside the windscreen's side edge
# (RE from the cowl to the header, 29 degrees in side view); the side
# glass's front edge (GT) runs parallel to it, A_PILLAR behind.
A_PILLAR = 0.090
_RE0, _RE1 = (1.205, 1.097), (1.915, 1.495)
A_GT_BASE_Z = 1.105
A_GT_BASE = K.pillar_s(_RE0, _RE1, A_PILLAR, A_GT_BASE_Z)
A_GT_TOP = K.pillar_s(_RE0, _RE1, A_PILLAR, A_GT_TOP_Z)
# the pillars' edges, s: the B-pillar and the bar between the rear door's
# pane and the third one, both upright; the third pane's rear edge leans
# forward with the tail
PANES = dict(B1=2.355, B2=2.485, C1=3.365, C2=3.465)
D_FOOT, D_HEAD, D_S = 3.930, 3.790, 3.86
# the tail over the lamps: the glass's foot, its head and its upper corner,
# and round the corner the two rows that are the D-pillar's rounding
# (x, s, z); over the glass a short roll (RK) under the roof's rear edge
# (RL), the strip between RK and the glass carrying the stop lamp
GLASS_FOOT = (L - 0.150, 1.120)
GLASS_HEAD = (4.150, 1.505)
_RG = dict(GB=(0.726, 4.058, 1.428), GT=(0.672, 4.098, 1.462), RE=(0.590, 4.126, 1.486),
           R1=(0.500, 4.140, 1.498))
_RK = dict(RE=(0.616, 4.100, 1.518), R1=(0.500, 4.124, 1.546), RC=(0.0, 4.135, 1.560))
_RL = dict(RE=(0.640, 4.068, 1.540), R1=(0.500, 4.096, 1.571), RC=(0.0, 4.105, 1.588))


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
    cw = side_part(1.20)
    cw.update(GB=(min(0.828, hw("SH", 1.25) - 0.012), 1.25, belt(1.25) + 0.010),
              GT=(0.820, A_GT_BASE, A_GT_BASE_Z),
              RE=(0.695, 1.205, 1.097), R1=(0.52, 1.180, 1.115), R2=(0.35, 1.167, 1.126),
              R3=(0.175, 1.161, 1.131), RC=(0.0, 1.16, 1.132))
    hd = side_part(1.90)
    hd.update(GB=gb(1.90), GT=(GT_X + (GT_Z - A_GT_TOP_Z) * _LEAN, A_GT_TOP, A_GT_TOP_Z),
              RE=(0.628, 1.915, 1.495), R1=(0.50, 1.900, 1.512), R2=(0.34, 1.890, 1.523),
              R3=(0.17, 1.882, 1.529), RC=(0.0, 1.88, 1.531))
    st.append(("F0", f0))
    st.append(("FR", car.roll(f0, cw, ROLL_F, ROLL_SIDE)))
    for k, f in enumerate(BONNET_F):
        st.append(("F%d" % (k + 1), car.bonnet(f0, cw, f)))
    st.append(("CW", cw))
    st.append(("A1", car.screen(cw, hd, 1.0 / 3.0, 1.44, 0.22)))
    st.append(("HD", hd))
    # the roof's roll over the header, then the pillars
    for name, s in (("H1", 2.16),) + tuple(PANES.items()):
        d = side_part(s)
        d.update(GB=gb(s), GT=_gt(car, s))
        d.update(roof_part(s))
        st.append((name, d))
    # the third pane's rear edge, leaning forward
    d1 = side_part(D_S)
    d1.update(GB=(gb_x(D_FOOT), D_FOOT, belt(D_FOOT) + car.GB_LIFT),
              GT=_gt(car, D_S, D_HEAD - D_S))
    d1.update(roof_part(D_S))
    st.append(("D1", d1))
    # the roof's rear edge (RL), the roll's foot over the glass (RK: the
    # strip under it carries the stop lamp) and the glass's head (RG). The
    # glass rows run on down the tail; GB and GT climb the D-pillar from the
    # pane's rear edge to the tail's upper corner and come down it as the
    # corner's rounding, to the glass's foot.
    rg = side_part(4.130)
    rg.update(_RG, RC=(0.0,) + GLASS_HEAD)
    rl, rk = side_part(4.040), side_part(4.090)
    rl.update(_RL, GB=_lerp(d1["GB"], rg["GB"], 0.42), GT=_lerp(d1["GT"], rg["GT"], 0.62))
    rk.update(_RK, GB=_lerp(d1["GB"], rg["GB"], 0.72), GT=_lerp(d1["GT"], rg["GT"], 0.84))
    st += [("RL", rl), ("RK", rk), ("RG", rg)]
    st.append(("R0", car.cap_station("rear")))
    return st


# ================================================================ tube cells
TUBE_CELLS = [
    # the headlamp's end on the wing: the indicator's swept tip
    dict(hi="SH", seg0="F0", levels=(0, 1), cut="tip", kind="ind"),
]
COWL_SEG = ("F3", "CW")
# the bonnet's stations, and the tail's: the D-pillar's rear face beside the
# glass and the roll over it map by their own facing, not on the side
FLAT_STATIONS = ("F0", "FR", "F1", "F2", "F3", "RL", "RK", "RG")
_G33, _G34 = ("glass", 33), ("glass", 34)
_SIDE = {("CW", "A1"): "sail", ("A1", "HD"): _G33, ("HD", "H1"): _G33, ("H1", "B1"): _G33,
         ("B1", "B2"): "pillar", ("B2", "C1"): _G34, ("C1", "C2"): "pillar", ("C2", "D1"): _G34}
SIDE_GLASS = {0: _SIDE, 1: {**_SIDE, ("CW", "HD"): _G33, ("HD", "B1"): _G33},
              2: {("CW", "HD"): _G33, ("HD", "D1"): _G33}}
TOP_GLASS = {("CW", "A1"): ("glass", 32), ("A1", "HD"): ("glass", 32),
             ("CW", "HD"): ("glass", 32), ("RG", "R0"): ("glass", 35)}
# the high-mounted stop lamp in the strip over the tailgate's glass, 0.17
# either side of the centre line
STOP_LAMP = dict(seg=("RK", "RG"), kind=("lamp", 2), half=0.170,
                 a=((0.12, 0.88), (0.20, 0.80)))

# ================================================================ tiers
_CAP0 = (K.SIDE_ROWS, tuple(r for r in K.TOP_ROWS if r != "R3"))
_COLS = ("GB", "GT", "RE", "RC")
TIERS = {
    0: (None, [r for r in K.ROWS if r not in K.CAP_ONLY and r != "R3"],
        {"front": _CAP0, "rear": _CAP0}),
    1: (["F0", "CW", "HD", "B1", "B2", "C1", "C2", "D1", "RK", "RG", "R0"],
        ("SB", "S1", "S4", "SH", "GT", "RE", "RC"),
        {"front": (("SB", "S1", "S2", "S4", "S5", "SH"), _COLS),
         "rear": (("SB", "S1", "S3", "S4", "SH"), _COLS)}),
    # LOD2 keeps the third pane's rear edge and the glass's head, so the
    # D-pillar stays broad and the tail upright
    2: (["F0", "CW", "HD", "D1", "RG", "R0"], ("SB", "S1", "SH", "GT", "RC"),
        {"front": (("SB", "S1", "S5", "SH"), _COLS),
         "rear": (("SB", "S1", "S4", "SH"), _COLS)}),
}
_ENDS, _THIN = ("RC", "SIDE"), ("RC", "RE", "GT", "SIDE")
STRIP_COLS = {(2, "front", "SB"): _ENDS, (2, "rear", "SB"): _ENDS,
              (2, "front", "S1"): _ENDS, (2, "rear", "S1"): _ENDS,
              (1, "front", "SB"): _ENDS, (1, "rear", "SB"): _ENDS,
              (1, "front", "S1"): _THIN, (1, "front", "S2"): _THIN, (1, "rear", "S1"): _THIN}
WIDE_SILL = {2: HW}
CREASE = {0: ("F2", "D1")}

# The rear quarter's normals are authored (car_kit.smooth_normals()). Behind
# the third pane's rear edge (D1, s 3.79 at its head) the pillar turns into
# the tail on a few long faces that fan from the glass's corners and the
# spoiler's tip; their averaged normals swung from vertex to vertex and the
# highlight broke into a kinked vertical streak. The region in side view, (s, z):
# from 0.18 ahead of that edge to past the tail, from under the shoulder to
# over the roof's edge, fading in over 0.12; across the tail it ends between
# x 0.60 and 0.40, so the tailgate keeps its own normals. LOD1 has the same
# fans on fewer stations and takes the same rule.
_QUARTER = dict(poly=((3.62, 0.75), (4.90, 0.75), (4.90, 1.80), (3.62, 1.80)),
                fade=0.12, x=(0.40, 0.60), radius=0.30)
SMOOTH_NORMALS = {0: _QUARTER, 1: _QUARTER}

# LOD3: the side profile, extruded across the width. The long bonnet, the
# screen, the level roof (between the roof's and the rails' heights) and the
# tail; the lower strip is the lips' black and the wheels.
LOD3_PROFILE = [(0.0, 0.40, "paint"), (0.118, 0.995, "paint"), (1.16, 1.132, "lod3_glass"),
                (1.88, 1.531, "paint"), (2.40, 1.640, "paint"), (4.12, 1.615, "lod3_glass"),
                (4.335, 1.12, "paint"), (4.485, 0.42, "lod3_under"), (4.42, 0.27, "lod3_under"),
                (3.59, 0.0, "lod3_under"), (0.90, 0.0, "lod3_under")]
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
LENS_CELL = (128, 120)
LENS_MAX = (120, 112)
LENS_CELLS = [(640 + 128 * i, 384 + 120 * j) for j in range(5) for i in range(3)]
R_FOGLAMP = LENS_CELLS[-1][0] + 32, LENS_CELLS[-1][1] + 28, 64, 64
_TG = (GLASS_HEAD[0] - GLASS_FOOT[0], GLASS_HEAD[1] - GLASS_FOOT[1])
_TGN = math.hypot(*_TG)
PROJ = dict(front_z=0.17, rear_z=0.20, under=(1.1, 2.2), glass_side=(1.17, 1.02),
            glass_ws=((1.16, 1.132), (0.875, 0.485)),
            glass_tg=(GLASS_FOOT, (_TG[0] / _TGN, _TG[1] / _TGN)))

# ================================================================ wheels
# an 18 inch rim under a low sidewall
WHEEL_PROFILE = {
    0: [(-TYRE_W / 2, WHEEL_R), (0.090, WHEEL_R), (TYRE_W / 2, 0.330), (0.114, 0.252),
        (0.090, 0.072)],
    1: [(-TYRE_W / 2, WHEEL_R), (TYRE_W / 2, WHEEL_R)],
}
WHEEL_SIDES = {0: 16, 1: 8}
TREAD_SEGS = {0: (0, 2), 1: (0, 1)}
AXLE_SIDES = 3                      # LOD2's wheels: a three-sided bar, a corner down

# ================================================================ mirrors
MIRROR_C = (1.600, 1.190)                  # housing centre (s, z)
MIRROR_SECTION = {     # (ds, dz) round the housing, the mirror's face between last and first
    0: [(0.058, -0.050), (0.016, -0.066), (-0.036, -0.060), (-0.066, -0.030), (-0.072, 0.012),
        (-0.050, 0.048), (0.000, 0.064), (0.058, 0.060)],
    1: [(0.058, -0.052), (-0.004, -0.066), (-0.056, -0.044), (-0.072, 0.008),
        (-0.044, 0.054), (0.058, 0.062)],
}
_ARM = (1.605, 1.136)
MIRROR_LOFT = {   # x, scale, centre (s, z): a slim arm, then the housing, rounded at its end
    0: [(0.780, 0.30, _ARM), (0.846, 0.30, _ARM), (0.858, 0.80, MIRROR_C),
        (0.880, 0.98, MIRROR_C), (0.962, 1.0, MIRROR_C), (0.998, 0.84, MIRROR_C),
        (1.007, 0.52, MIRROR_C)],
    1: [(0.780, 0.80, MIRROR_C), (1.007, 0.46, MIRROR_C)],
}
MIRROR_GLASS_SEG = {0: (3, 4), 1: (0,)}

# ================================================================ extras
# The arch bands: thin black cladding round each wheel arch, a flat face on
# the body's full width (HW), 0.05 wide and chamfered back into the skin,
# with the arch's own five sides; its inner edge a few millimetres inside
# the arch's cut, on the cut's own corners, and its feet cut level on the
# sill's black. One closed wedge an arch, mapped on the side island, where
# the atlas paints the band's texels black for them and for the far tiers'
# flat sides: LOD1 keeps the wedge over the arch's flat top alone (it holds
# the plan box), LOD2 none.
ARCH_BAND = dict(r0=ARCH_R - 0.004, r1=ARCH_R + 0.050, x_in=0.850, foot=Z_MID["S1"] + 0.004,
                 arc={0: (-36.0, 216.0), 1: (60.0, 120.0)})


def arch_angles(car, level, lo=None, hi=None):
    """The arch's corners of *level*, degrees round its centre; those
    between lo and hi."""
    n = car.ARCH_SIDES[level]
    a0, a1 = car.ARCH_ARC
    out = [a0 + (a1 - a0) * k / n for k in range(n + 1)]
    return [a for a in out if (lo is None or a >= lo - 1.0) and (hi is None or a <= hi + 1.0)]


def arch_ring(car, level, r, foot=None, lo=None, hi=None):
    """The arch-shaped outline of radius r as (ds, dz) from the arch's
    centre, rear to front over the top, cut level at height *foot*."""
    zc = car.WHEEL_R + car.ARCH_DZ
    pts = [(r * math.cos(math.radians(a)), r * math.sin(math.radians(a)))
           for a in arch_angles(car, level, lo, hi)]
    if foot is None:
        return pts
    dz = foot - zc
    for end in (0, -1):
        step = 1 if end == 0 else -1
        while pts[end][1] < dz:
            (s0, z0), (s1, z1) = pts[end], pts[end + step]
            if z1 <= dz:
                del pts[end]
                continue
            f = (dz - z0) / (z1 - z0)
            pts[end] = (s0 + (s1 - s0) * f, dz)
    return pts


def arch_bands(car, level):
    """The four arch bands of *level* as face lists."""
    d = ARCH_BAND
    lo, hi = d["arc"][level]
    foot = d["foot"] if level == 0 else None
    zc = car.WHEEL_R + car.ARCH_DZ
    out = []
    for sc in car.S_AXLE:
        for sign in (1, -1):
            isl = "side_l" if sign > 0 else "side_r"

            def ring(r, x):
                return [car.P(sign * x, sc + ds, zc + dz)
                        for ds, dz in arch_ring(car, level, r, foot, lo, hi)]
            A, B, C = ring(d["r0"], car.HW), ring(d["r1"], car.HW), ring(d["r0"], d["x_in"])
            quads = [[A[0], B[0], C[0]], [A[-1], C[-1], B[-1]]]
            for k in range(len(A) - 1):
                quads += [[A[k], A[k + 1], B[k + 1], B[k]],      # the face
                          [B[k], B[k + 1], C[k + 1], C[k]],      # the chamfer, into the skin
                          [C[k], C[k + 1], A[k + 1], A[k]]]      # the edge inside the arch
            if sign < 0:
                quads = [q[::-1] for q in quads]
            out.append([K.Face(q, "lip", smooth=False, island=isl) for q in quads])
    return out


# raised roof rails: each a bar standing 0.05 clear of the roof between two
# feet sunk in it; with them the car is 1.68 high
RAIL_X = 0.545
RAIL_SECTION = {0: [(0.015, 0.0), (0.010, 0.034), (-0.010, 0.034), (-0.015, 0.0)],
                1: [(0.015, 0.0), (0.0, 0.034), (-0.015, 0.0)]}
RAIL_STATIONS = {0: [(2.26, -0.050), (2.40, 0.046), (3.84, 0.046), (3.98, -0.050)],
                 1: [(2.26, -0.050), (2.40, 0.046), (3.84, 0.046), (3.98, -0.050)]}
EXTRAS = {0: (arch_bands, "rails", "wiper", "fin"), 1: (arch_bands, "rails")}
WIPER = dict(x=(-0.05, 0.38), foot="R0", head="RG", at=0.12, off=0.014, half=(0.012, 0.007),
             pivot=0.035, reach=0.17)
FIN = dict(s=(3.80, 3.94), top=(3.928, 0.040), half=(0.022, 0.006))

CAR = K.Car(sys.modules[__name__])
