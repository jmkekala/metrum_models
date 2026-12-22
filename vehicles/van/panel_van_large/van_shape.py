# SPDX-License-Identifier: GPL-3.0-or-later

"""panel_van_large: the van's shape as data for scripts/car_kit.py.

numpy only, so the texture generator (van_atlas.py, system Python) and
build.py (Blender) read one description. The kit lofts the body through the
stations below, lays the two end grids, cuts the cells into lamps, panes and
trim by the tables, and maps every face of every tier onto the atlas rects;
`CAR` is the result (car_kit.Car).

Build frame: metres, Z up, front toward -Y, +X the driver's left, origin on
the ground at the centre of the body's plan box. Along the van, s is
measured from the front bumper (y = s - L / 2).

The van: a large panel van, 5.95 x 2.05 x 2.60 m on a 3.66 m wheelbase and
0.35 m wheels. A wedge nose, the bonnet (29 degrees) and the windscreen (40)
nearly one line, a cap over the cab rising to a long flat high roof; blind
sides leaning in 6 degrees over the waist, an upright tail with two glazed
doors. Black bumpers and a black strip along the sides.

The rows, read for a box
------------------------
A car's side rows stop at its belt and its top rows are the glasshouse. A
van's side is one wall from the sill to the roof's shoulder and its tail is
as tall, so here the kit's side rows run all the way up:

    SB  sill foot             S4  0.92 (the tail lamps' foot)
    S1  sill lip, 0.33        S5  1.12 (the tail lamps' split)
    S2  strip foot, 0.60      SW  the waist, 1.40: the windows' sills
    S3  strip top, 0.75       SG  the windows' heads, 2.10
                              SH  the roof's shoulder, 2.37

so the tail's end grid is the whole rear face, bumper to roof, and the
blind side a plain grid. Toward the nose the upper rows run down the
A-pillar: SG is the door glass's front edge, SH the pillar's outer edge and
then the bonnet's side edge, and at the nose SW, SG and SH are the lamps'
heads and the bonnet's rolled leading edge. The top rows are what is left:
GB and GT round the roof's shoulder (and the pillar's crown), RE the
windscreen's side edge and the roof's flat, R1 to R3 across the screen and
the bonnet, RC the centre line.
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

ASSET = "panel_van_large"
BODY_CLASS = "van"
PPM = 96.0                          # 5.95 m of side on the 1024 atlas
SC = 1.5

# ================================================================ the scheme
ROWS = ("SB", "S1", "S2", "S3", "S4", "S5", "SW", "SG", "SH",
        "K1", "GB", "K2", "GT", "K3", "RE", "R1", "R2", "R3", "RC")
SIDE_ROWS = ROWS[:9]
TOP_ROWS = ROWS[9:]
CAP_ONLY = ("K1", "K2", "K3")
BELT_ROW = "SH"                     # the ends' top row: the roof's shoulder
CREASE_ROW = None
SILL = ("SB", "S1")
LOW = ("SB", "S1", "S2", "S3", "S4", "S5")      # the rows under the waist
# behind the cowl the wall is flat from the strip to the waist and from the
# waist to the shoulder: S4 and S5 end at the cowl, and SG is the cab's alone
SIDE_LOW = ("SB", "S1", "S2", "SW")

# ================================================================ dimensions
L = 5.95
HW = 1.025                          # half the width (2.05): the side strip's face
WHEEL_R, TYRE_W, TRACK = 0.35, 0.235, 1.72
S_AXLE = (1.00, 4.66)               # overhangs 1.00 / 1.29
ARCH_R, ARCH_DZ = 0.435, 0.010      # LOD1's five-sided arch clears a turned tyre
LINER_X = 0.52
ARCH_SIDES = {0: 14, 1: 5}
ARCH_OUT = 1.25
CORE = (2.3, 1.20)

# The section amidships: upright to the waist, the strip standing proud,
# leaning in 6.5 degrees over the waist to the roof's shoulder. In plan the
# cab narrows toward the nose from the door's front edge; the tail hardly.
# (SG and SH do not reach the nose as side rows: their "taper" is the
# bonnet's width at its leading edge.)
W_MID = dict(SB=0.985, S1=1.005, S2=1.025, S3=1.025, S4=1.021, S5=1.019, SW=1.012,
             SG=0.931, SH=0.900)
TAPER_F = dict(SB=0.085, S1=0.075, S2=0.058, S3=0.054, S4=0.050, S5=0.048, SW=0.046,
               SG=-0.040, SH=-0.066)
TAPER_R = dict(SB=0.020, S1=0.016, S2=0.010, S3=0.010, S4=0.010, S5=0.010, SW=0.010,
               SG=0.008, SH=0.006)
TAPER_S = ((0.25, 1.35), (5.20, 5.90))
Z_MID = dict(SB=0.240, S1=0.330, S2=0.520, S3=0.750, S4=0.920, S5=1.120, SW=1.400, SG=2.100)
Z_BLEND = dict(front=(0.45, 1.25), rear=(5.15, 5.80))
# the roof's shoulder (SH) and the roof's centre line, behind the header
SHOULDER = ((1.78, 2.140), (2.05, 2.262), (2.32, 2.345), (2.50, 2.372), (2.80, 2.380),
            (5.70, 2.366))
ROOF_C = ((1.65, 2.127), (1.85, 2.250), (2.10, 2.398), (2.30, 2.495), (2.45, 2.545),
          (2.62, 2.585), (2.80, 2.600), (4.20, 2.590), (5.70, 2.556))
BELT = ((0.0, 1.16), (0.62, 1.16), (1.00, 1.44), (1.78, 2.14)) + SHOULDER[1:] + ((5.95, 2.366),)
# round the shoulder: each row's step in from SH, and its share of the rise
# from the shoulder to the centre line
ROOF_ROWS = dict(GB=(0.028, 0.40), GT=(0.085, 0.70), RE=(0.200, 0.90))
ROOF_X2 = 0.40

# The ends, row by row: z on the centre line, z at the side, the setback
# from the bumper line at the centre, the bow across the face, the distance
# D from the bumper line at which the row reaches the body side, and the
# plan corner's superellipse exponent.
#
# The nose: a black bumper to 0.66 (an intake slot and the plate in it),
# leaning back over it the grille and the lamp blocks (0.80 to 1.05), and a
# bonnet lip rolling back to the leading edge at 1.105, 0.17 behind the
# bumper. The plan sweeps back round the lamps to the wings.
#
# The tail: a black bumper to 0.60, a step 0.04 deep, and over it the
# doors' upright face, leaning in 25 mm by the roof; tight plan corners.
_GRILLE_X, _LAMP_X0 = 0.50, 0.585       # the grille's edge and the lamps' inner edge
_A_GR = _GRILLE_X / _LAMP_X0            # the grille's share of a cell from the centre to the lamps
CAP = {
    "front": dict(
        rows=dict(SB=(0.215, 0.240, 0.100, 0.040, 0.42, 3.0),
                  S1=(0.300, 0.330, 0.035, 0.050, 0.40, 3.0),
                  S2=(0.455, 0.560, 0.000, 0.050, 0.38, 3.0),
                  S3=(0.660, 0.750, 0.020, 0.055, 0.38, 3.0),
                  S4=(0.770, 0.800, 0.050, 0.060, 0.42, 2.8),
                  S5=(0.930, 0.980, 0.080, 0.065, 0.46, 2.6),
                  SW=(1.050, 1.100, 0.110, 0.070, 0.52, 2.5),
                  SG=(1.082, 1.130, 0.135, 0.070, 0.56, 2.5),
                  SH=(1.105, 1.160, 0.170, 0.075, 0.62, 2.4)),
        inner=dict(RC=0.0, R3=0.27, R2=0.39, R1=_GRILLE_X, RE={r: _LAMP_X0 for r in SIDE_ROWS}),
        outer=dict(K3=14.0, GT=28.0, K2=43.0, GB=58.0, K1=74.0),
        rise=dict(S2=3.0, S3=3.0), rise_default=2.4),
    "rear": dict(
        rows=dict(SB=(0.270, 0.240, 0.070, 0.015, 0.160, 4.0),
                  S1=(0.350, 0.330, 0.020, 0.018, 0.150, 4.0),
                  S2=(0.600, 0.600, 0.000, 0.018, 0.140, 4.0),
                  S3=(0.635, 0.635, 0.040, 0.008, 0.135, 5.0),
                  S4=(0.920, 0.920, 0.041, 0.008, 0.135, 5.0),
                  S5=(1.120, 1.120, 0.042, 0.008, 0.135, 5.0),
                  SW=(1.400, 1.400, 0.045, 0.008, 0.135, 5.0),
                  SG=(2.100, 2.100, 0.056, 0.008, 0.130, 5.0),
                  SH=(2.430, 2.366, 0.065, 0.008, 0.125, 5.0)),
        # R3 the panes' inner edge, RE their outer edge; R1 and R2 stay off
        # the tail (stations() drops them)
        inner=dict(RC=0.0, R3=0.13, R2=0.31, R1=0.50, RE={r: 0.68 for r in SIDE_ROWS}),
        outer=dict(K3=30.0, GT=40.0, K2=52.0, GB=68.0, K1=80.0),        # K2 is not used
        rise=dict(), rise_default=2.0),
}
FLUSH = {}                          # S2 stands on both bumper lines, and every tier keeps it

PLATE_W, PLATE_H = 0.52, 0.11
# the rear plate is no centre-line plate: it stands on the left door (a
# rect rule below), so the kit's own rear plate is switched off
PLATE_Z = {"front": (0.490, 0.600), "rear": (-1.0, -0.9)}
PLATE_DEPTH = 0.012
PLATE_REST = {"front": "lip"}     # the front plate stands on the black bumper
REAR_PLATE = (0.140, 0.660, 0.715, 0.825)      # x0, x1, z0, z1 on the left door
REAR_HANDLE = (0.030, 0.078, 0.920, 1.120)     # the right door's handle recess: its cell's height

# ---------------------------------------------------------------- cap cells
DRL_2 = 0.802             # the same line on LOD2's one lamp row
DRL_B = 0.52              # the beams' share of the lamps' upper cells, under the daytime strip
INTAKE = (0.18, 0.82)
_LAMP_B = (0.2 / 0.48, 0.34 / 0.48)   # the rear lamps' joints in the cell from S4 to SW
_GRILLE = ("R3", "R2", "R1")        # the grille's cells: to the R1 column, x 0.50
_G35 = ("glass", 35)
_BUMPER_CO = ("K3", "GT", "K2", "GB", "K1", "SIDE")     # the cells from the lamps' inner edge out
CAP_CELLS = {
    "front": [
        # the black bumper: an intake slot across its foot, the plate over it
        dict(rows=("S1", "S2"), co=("R3", "R2", "R1"), inset=(0.0, 1.0) + INTAKE,
             kind="intake", rest="lip"),
        dict(rows=("S1", "S2"), cols=("RC", "RE"), levels=(1, 2),
             inset=(0.0, _A_GR) + INTAKE, kind="intake", rest="lip"),
        dict(rows=("S1", "S2"), kind="lip"),
        # the bumper's upper strip under the posts and the lamps, where its
        # top edge climbs round the corner under paint: a kind of its own on
        # a uniform patch (FLAT_KINDS), so the edge is the mesh's
        dict(rows=("S2", "S3"), cols=("R1", "RE"), levels=(0,), kind="bumper"),
        dict(rows=("S2", "S3"), co=_BUMPER_CO, levels=(0, 1), kind="bumper"),
        dict(rows=("S2", "S3"), kind="lip"),
        dict(rows=("SB", "S2"), kind="lip"),
        dict(rows=("S1", "S3"), kind="lip"),
        dict(rows=("SB", "S3"), kind="lip"),
        # the grille: a plain upright rectangle between two painted posts,
        # clear of the lamps
        dict(rows=("S3", "S4"), co=_GRILLE, kind="grille"),
        dict(rows=("S4", "S5"), co=_GRILLE, kind="grille"),
        dict(rows=("S5", "SW"), co=_GRILLE, kind="grille"),
        dict(rows=("S3", "S4"), cols=("RC", "RE"), inset=(0.0, _A_GR, 0.0, 1.0), kind="grille"),
        dict(rows=("S4", "S5"), cols=("RC", "RE"), inset=(0.0, _A_GR, 0.0, 1.0), kind="grille"),
        dict(rows=("S5", "SW"), cols=("RC", "RE"), inset=(0.0, _A_GR, 0.0, 1.0), kind="grille"),
        # the lamp blocks, from the inner end out: high beam, low beam, and
        # the indicator in the corner; one straight daytime strip over the
        # beams
        dict(rows=("S4", "S5"), co=("K3",), kind=("lamp", 8)),
        dict(rows=("S4", "S5"), co=("GT", "K2"), kind=("lamp", 7)),
        dict(rows=("S5", "SW"), co=("K3",), split_b=(DRL_B, ("lamp", 8), ("lamp", 9))),
        dict(rows=("S5", "SW"), co=("GT", "K2"), split_b=(DRL_B, ("lamp", 7), ("lamp", 9))),
        dict(rows=("S4", "S5"), co=("GB",), kind="ind"),
        dict(rows=("S5", "SW"), co=("GB",), kind="ind"),
        # LOD2: the lamps' two rows as one
        dict(rows=("S4", "SW"), cols=("RC", "RE"), kind="grille"),     # posts and all
        dict(rows=("S4", "SW"), co=("K3",), split_b=(DRL_2, ("lamp", 8), ("lamp", 9))),
        dict(rows=("S4", "SW"), co=("K2",), split_b=(DRL_2, ("lamp", 7), ("lamp", 9))),
        dict(rows=("S4", "SW"), co=("GB",), kind="ind"),
    ],
    "rear": [
        dict(rows=("S1", "S2"), kind="lip"),
        dict(rows=("S2", "S3"), kind="lip"),         # the step under the doors
        dict(rows=("SB", "S2"), kind="lip"),
        dict(rows=("S1", "S3"), kind="lip"),
        dict(rows=("SB", "S3"), kind="lip"),
        # the door panes, one a door
        dict(rows=("SW", "SG"), cols=("R3", "RE"), kind=_G35),
        # the plate on the left door, the handle's recess on the right one
        dict(rect=REAR_PLATE, kind="plate", levels=(0, 1)),
        dict(rect=REAR_HANDLE, kind="lip", other="lip", levels=(0,), other_levels=(0,)),
        # the lamps: narrow uprights by the corners, in three parts with
        # level joints: tail and brake, indicator, reverse
        dict(rows=("S5", "SW"), co=("GB",), split_b=(0.5, "ind", ("lamp", 3))),
        dict(rows=("S4", "S5"), co=("GB",), kind=("lamp", 6)),
        # LOD1 and LOD2: the three in one cell
        dict(rows=("S4", "SW"), co=("GB",),
             stack=((_LAMP_B[0], ("lamp", 6)), (_LAMP_B[1], "ind"), (1.0, ("lamp", 3)))),
    ],
}

# ================================================================ stations
# The windscreen in side view: 40 degrees, its base 0.83 behind the bumper
# on the centre line and swept 0.12 back at its side edges; the A-pillar's
# outer edge and the door glass's front edge run beside it.
BONNET_F = (0.33, 0.66, 0.924)      # the last is the bonnet's rear edge
SCREEN_BULGE = 0.018
SCREEN_N = (0.632, 0.775)           # the screen's normal in (s, z)


def _lerp(a, b, f):
    return tuple(p + (q - p) * f for p, q in zip(a, b))


def _low(car, s, rows=LOW + ("SW",)):
    return {r: (car.hw(r, s), s, car.z_side(r, s)) for r in rows}


def _shoulder_x(s):
    return W_MID["SH"] + 0.025 * (1.0 - K.smoothstep(1.78, 2.45, s))


def _sg_x(s):
    return W_MID["SG"] + 0.020 * (1.0 - K.smoothstep(1.80, 2.45, s))


def _roof(s, x2=True):
    """The roof's ring at s: the shoulder, the two rows round it, the
    flat's edge, the row on the flat (x2) and the centre line."""
    zs, zc = K.tab(SHOULDER, s), K.tab(ROOF_C, s)
    xs = _shoulder_x(s)
    d = {"SH": (xs, s, zs), "RC": (0.0, s, zc)}
    for r, (dx, c) in ROOF_ROWS.items():
        d[r] = (xs - dx, s, zs + (zc - zs) * c)
    if x2:
        d["R2"] = (ROOF_X2, s, zs + (zc - zs) * 0.975)
    return d


def stations(car):
    """Every LOD0 station as (name, {row: (x, s, z)}) for the x >= 0 half,
    front to rear."""
    hw = car.hw
    st = []
    f0 = car.cap_station("front")
    # the cowl: the lower rows at the front axle, the waist at the door
    # glass's front corner, the pillar's foot and the screen's base
    cw = _low(car, 1.02, LOW)          # S3, S4 and S5 end here
    cw.update(SW=(hw("SW", 1.12), 1.12, 1.315), SG=(1.004, 1.185, 1.395),
              SH=(0.985, 1.00, 1.440), GB=(0.945, 0.990, 1.447), GT=(0.880, 0.975, 1.447),
              RE=(0.790, 0.950, 1.437), R1=(0.620, 0.900, 1.450), R2=(0.420, 0.862, 1.457),
              R3=(0.210, 0.838, 1.460), RC=(0.0, 0.830, 1.460))
    # the header: the glass's upper front corner, the pillar's head
    hd = _low(car, 1.80, SIDE_LOW)
    hd.update(SG=(_sg_x(1.86), 1.86, 2.100), SH=(_shoulder_x(1.78), 1.78, 2.140),
              GB=(0.892, 1.755, 2.158), GT=(0.832, 1.735, 2.156), RE=(0.720, 1.720, 2.118),
              R1=(0.570, 1.690, 2.123), R2=(0.390, 1.668, 2.126), R3=(0.200, 1.655, 2.127),
              RC=(0.0, 1.650, 2.127))
    st.append(("F0", f0))
    # the bonnet: straight in profile, a little full across its middle
    for k, f in enumerate(BONNET_F):
        d = {}
        for r in LOW:
            s = f0[r][1] + (cw[r][1] - f0[r][1]) * f
            d[r] = (hw(r, s), s, car.z_side(r, s))
        for r in ("SW", "SG", "SH", "GB", "GT", "RE", "R1", "R2", "R3", "RC"):
            x, s, z = _lerp(f0[r], cw[r], f)
            if r in ("RE", "R1", "R2", "R3", "RC"):
                z += 0.016 * math.sin(math.pi * f) * (1.0 - (x / 0.9) ** 2)
            d[r] = (x, s, z)
        st.append(("F%d" % (k + 1), d))
    st.append(("CW", cw))
    # across the screen, half-way up: the glass bows out along its normal
    a1 = _low(car, 1.45, SIDE_LOW)
    for r in ("SG", "SH", "GB", "GT", "RE", "R1", "R2", "R3", "RC"):
        x, s, z = _lerp(cw[r], hd[r], 0.5)
        if r in ("RE", "R1", "R2", "R3", "RC"):
            k = {"RE": 0.0, "R1": 0.7, "R2": 0.95}.get(r, 1.0)
            s, z = s - SCREEN_N[0] * SCREEN_BULGE * k, z + SCREEN_N[1] * SCREEN_BULGE * k
        d1 = (x, s, z)
        a1[r] = d1
    st.append(("A1", a1))
    st.append(("HD", hd))
    # the cab's cap, the door glass's rear edge, the door's shut line where
    # the roof bends flat, the roof's high point, the rear axle
    for name, s in (("C1", 2.06), ("B1", 2.32), ("B2", 2.45), ("P1", 2.80), ("M1", 4.66),
                    ("RT", 5.70)):
        d = _low(car, s, SIDE_LOW)
        if s < 2.5:
            d["SG"] = (_sg_x(s), s, Z_MID["SG"])
        d.update(_roof(s))
        st.append((name, d))
    # the roof's rear edge rolls down to the doors' head; the stop lamp is
    # the roll's last strip on the centre line
    r0 = car.cap_station("rear")
    for r in ("R1", "R2"):
        r0.pop(r)
    rl = _low(car, 5.765, SIDE_LOW)
    zc = CAP["rear"]["rows"]["SH"][0] + 0.070
    rl.update(SH=(W_MID["SH"] - 0.003, 5.785, r0["SH"][2] + 0.002),
              GB=(r0["GB"][0] - 0.004, 5.822, r0["GB"][2] + 0.040),
              GT=(r0["GT"][0] - 0.004, 5.846, r0["GT"][2] + 0.058),
              RE=(r0["RE"][0], 5.858, r0["RE"][2] + 0.066),
              R3=(r0["R3"][0], 5.862, zc - 0.001), RC=(0.0, 5.862, zc))
    st += [("RL", rl), ("R0", r0)]
    return st


# ================================================================ tube cells
_G33 = ("glass", 33)
TUBE_CELLS = [
    # the black moulding along the whole side, from the sill to the bumpers'
    # line, and the front bumper's taller corner as far as the arch
    dict(rows=("S1", "S2"), kind="lip"),
    dict(rows=("SB", "S2"), kind="lip"),             # LOD2
    dict(rows=("S2", "S3"), seg0="F0", kind="lip"),
    dict(rows=("S2", "S3"), seg0="F1", kind="lip"),
    # the cab's door glass
    dict(rows=("SW", "SG"), seg=("CW", "A1"), kind=_G33),
    dict(rows=("SW", "SG"), seg=("A1", "HD"), kind=_G33),
    dict(rows=("SW", "SG"), seg=("HD", "C1"), kind=_G33),
    dict(rows=("SW", "SG"), seg=("C1", "B1"), kind=_G33),
    dict(rows=("SW", "SG"), seg=("CW", "HD"), kind=_G33),
    dict(rows=("SW", "SG"), seg=("HD", "B1"), kind=_G33),
    dict(rows=("SW", "SG"), seg=("HD", "B2"), kind=_G33),       # LOD2: to the shut line
    # LOD2: the screen from pillar to pillar
    dict(rows=("SH", "RC"), seg=("CW", "HD"), levels=(2,), kind=("glass", 32)),
]
COWL_SEG = ("F3", "CW")
FLAT_STATIONS = ("F0", "F1", "F2", "F3")
SIDE_GLASS = {0: {}, 1: {}, 2: {}}
_G32 = ("glass", 32)
TOP_GLASS = {("CW", "A1"): _G32, ("A1", "HD"): _G32, ("CW", "HD"): _G32}
# the high-mounted stop lamp: the roll's last strip, 0.13 either side of the
# centre line (the R3 row there)
STOP_LAMP = dict(seg=("RL", "R0"), kind=("lamp", 2), half=0.13, a=((0.0, 1.0), (0.0, 1.0)))
GLASS_ISLAND = {32: "glass_ws", 33: "glass_side", 35: "glass_tg"}

# ================================================================ tiers
_TUBE0 = [r for r in ROWS if r not in CAP_ONLY]
_CAP_F0 = (SIDE_ROWS, TOP_ROWS)
_CAP_R0 = (SIDE_ROWS, tuple(r for r in TOP_ROWS if r not in ("R1", "R2", "K2")))
_COLS_F1 = ("GB", "K2", "GT", "K3", "RE", "R3", "RC")
_NO_R3 = ("RC", "RE", "K3", "GT", "K2", "GB", "SIDE")
_COLS_F2 = ("GB", "K2", "K3", "RE", "RC")
_COLS_R1 = ("GB", "GT", "RE", "R3", "RC")
TIERS = {
    0: (None, _TUBE0, {"front": _CAP_F0, "rear": _CAP_R0}),
    1: (["F0", "CW", "HD", "B2", "M1", "RT", "RL", "R0"],
        ("SB", "S1", "S2", "S3", "SW", "SG", "SH", "GT", "RE", "R3", "RC"),
        {"front": (("SB", "S1", "S2", "S3", "S4", "S5", "SW", "SG", "SH"), _COLS_F1),
         "rear": (("SB", "S1", "S2", "S3", "S4", "SW", "SG", "SH"), _COLS_R1)}),
    # LOD2: the screen runs pillar to pillar, and the ends' top edges are
    # straight from the centre line to the corner (the nose's by one point)
    2: (["F0", "CW", "HD", "B2", "R0"], ("SB", "S2", "SW", "SG", "SH", "RC"),
        {"front": (("SB", "S2", "S4", "SW", "SG", "SH"), _COLS_F2),
         "rear": (("SB", "S2", "S4", "SW", "SG", "SH"), _COLS_R1)}),
}
_ENDS = ("RC", "SIDE")
_LAMP_R = ("RC", "GT", "GB", "SIDE")
_PANE_R = ("RC", "R3", "RE", "SIDE")
STRIP_COLS = {(2, "front", "SB"): _ENDS, (2, "front", "S2"): _ENDS,
              (2, "front", "SW"): _ENDS, (2, "front", "SG"): ("RC", "RE", "SIDE"),
              (2, "rear", "SB"): _ENDS, (2, "rear", "S2"): _ENDS,
              (2, "rear", "S4"): _LAMP_R, (2, "rear", "SW"): _PANE_R, (2, "rear", "SG"): _ENDS,
              # LOD1: the bumpers' strips need no columns
              (1, "front", "S1"): _NO_R3, (1, "front", "S2"): _NO_R3, (1, "front", "S3"): _NO_R3,
              (1, "front", "S4"): _NO_R3, (1, "front", "S5"): _NO_R3, (1, "front", "SW"): _NO_R3,
              (1, "front", "SB"): _ENDS, (1, "rear", "SB"): _ENDS, (1, "rear", "S1"): _ENDS,
              (1, "rear", "S2"): _ENDS, (1, "rear", "S3"): _LAMP_R, (1, "rear", "S4"): _LAMP_R}
POLY_KINDS = True
WIDE_SILL = {2: HW}

# LOD3: the side profile, extruded across the width. The wedge of the nose
# and the screen, the cab's cap, the long roof and the upright tail; the
# lower strip is the bumpers', the strip's and the wheels' dark band.
LOD3_PROFILE = [(0.0, 0.54, "paint"), (0.17, 1.105, "paint"), (0.83, 1.46, "lod3_glass"),
                (1.65, 2.127, "paint"), (2.47, 2.560, "paint"), (5.84, 2.540, "paint"),
                (5.95, 0.54, "lod3_under"), (5.90, 0.26, "lod3_under"),
                (4.66, 0.0, "lod3_under"), (1.00, 0.0, "lod3_under"), (0.06, 0.26, "lod3_under")]
LOD3_SIDES = [((6, 7, 8, 9, 10, 0), "lod3_under"), ((0, 1, 2, 3, 4, 5, 6), "paint")]

# ================================================================ atlas layout
# rects (x, y, w, h) in atlas pixels, V up
R_SIDE_L = (16, 16, 576, 254)
R_SIDE_R = (16, 286, 576, 254)
R_TOP = (16, 556, 576, 104)
R_GLASS_WS = (16, 680, 168, 112)
R_GLASS_SIDE = (200, 680, 124, 78)
R_GLASS_BAND = (340, 680, 124, 78)
R_GLASS_TG = (480, 680, 144, 74)
R_FRONT = (608, 16, 104, 244)
R_REAR = (720, 16, 104, 244)
R_WHEEL_FACE = (836, 16, 176, 176)
R_TREAD = (836, 204, 176, 40)
LENS_PPM = 224.0
LENS_CELL = (128, 96)
LENS_MAX = (120, 86)
LENS_CELLS = [(624 + 128 * i, 276 + 96 * j) for j in range(4) for i in range(3)]
R_FOGLAMP = LENS_CELLS[-1][0] + 32, LENS_CELLS[-1][1] + 16, 64, 64
R_PLATE = (672, 720, 80, 24)
R_UNDER = (16, 816, 56, 56)
R_SAIL = (96, 816, 32, 32)
R_RAIL = (144, 816, 32, 32)
R_FLAT_PAINT = (192, 816, 32, 32)
R_MIRROR_GLASS = (240, 816, 24, 24)
R_BUMPER = (400, 816, 32, 32)       # the nose bumper's upper strip beside the grille: uniform
FLAT_KINDS = {"sail": ("R_SAIL", "sail"), "bumper": ("R_BUMPER", "lip")}
R_REFLECTOR = (288, 816, 24, 24)
R_WHEEL_INNER = (336, 816, 48, 48)
R_L3_PAINT = (16, 912, 64, 64)
R_L3_GLASS = (96, 912, 64, 64)
R_L3_UNDER = (176, 912, 64, 64)
PROJ = dict(front_z=0.17, rear_z=0.20, under=(1.1, 2.2), glass_side=(1.12, 1.35),
            glass_ws=((0.83, 1.46), (0.775, 0.632)), glass_tg=((5.90, 1.38), (0.0, 1.0)))

# ================================================================ wheels
WHEEL_PROFILE = {
    0: [(-TYRE_W / 2, WHEEL_R), (0.090, WHEEL_R), (TYRE_W / 2, 0.322), (0.112, 0.226),
        (0.082, 0.078)],
    1: [(-TYRE_W / 2, WHEEL_R), (TYRE_W / 2, WHEEL_R)],
}
WHEEL_SIDES = {0: 16, 1: 8}
TREAD_SEGS = {0: (0, 2), 1: (0, 1)}
AXLE_SIDES = 4

# ================================================================ mirrors
# Tall black mirrors on two arms, the housing's plan (x, s) from its inner
# rear corner round by the outer end and the bulged front; the mirror's
# face is the rear side, in two parts (the main glass over the wide-angle
# one, a bar of the housing between).
MIRROR_PLAN = {
    0: [(1.105, 1.425), (1.212, 1.425), (1.215, 1.385), (1.186, 1.326), (1.132, 1.306),
        (1.105, 1.334)],
    1: [(1.105, 1.425), (1.214, 1.425), (1.196, 1.316), (1.105, 1.316)],
}
MIRROR_Z = {0: (1.325, 1.445, 1.468, 1.675), 1: (1.325, 1.675)}
MIRROR_ARMS = {0: (1.355, 1.630), 1: (1.360,)}       # each arm's height
MIRROR_ARM = dict(x=(0.960, 1.112), s=(1.340, 1.386), half=0.016)


def mirror(car, level, sign):
    """One mirror: the housing, a prism on MIRROR_PLAN from band to band of
    MIRROR_Z, and its arms, boxes run into the door and the housing."""
    plan = [(sign * x, s) for x, s in MIRROR_PLAN[level]]
    n = len(plan)
    area = sum(plan[k][0] * plan[(k + 1) % n][1] - plan[(k + 1) % n][0] * plan[k][1]
               for k in range(n))
    order = list(range(n)) if area > 0 else list(range(n))[::-1]
    zs = MIRROR_Z[level]
    faces = []

    def black(pts):
        return K.Face(pts, "rail", smooth=False, island="rail")
    for i in range(len(order)):
        a, b = order[i], order[(i + 1) % n]
        back = {a, b} == {0, 1}
        for j, (z0, z1) in enumerate(zip(zs[:-1], zs[1:])):
            q = [car.P(plan[a][0], plan[a][1], z0), car.P(plan[b][0], plan[b][1], z0),
                 car.P(plan[b][0], plan[b][1], z1), car.P(plan[a][0], plan[a][1], z1)]
            if back and (len(zs) == 2 or j != 1):
                faces.append(K.Face(q, "mirror_glass", smooth=False, island="mirror"))
            else:
                faces.append(black(q))
    faces.append(black([car.P(plan[k][0], plan[k][1], zs[-1]) for k in order]))
    faces.append(black([car.P(plan[k][0], plan[k][1], zs[0]) for k in order[::-1]]))
    d = MIRROR_ARM
    xm, hx = sign * (d["x"][0] + d["x"][1]) / 2.0, (d["x"][1] - d["x"][0]) / 2.0
    sm, hs = (d["s"][0] + d["s"][1]) / 2.0, (d["s"][1] - d["s"][0]) / 2.0
    for z in MIRROR_ARMS[level]:
        faces += K.box(car.P(xm, sm, z), (1, 0, 0), hx, (0, 1, 0), hs, (0, 0, 1), d["half"],
                       "rail", "rail")
    return faces


MIRROR_SOLID = mirror

CAR = K.Car(sys.modules[__name__])
