# SPDX-License-Identifier: GPL-3.0-or-later

"""estate_compact: the car's shape as data for scripts/car_kit.py.

numpy only, so the texture generator (estate_atlas.py, system Python) and
build.py (Blender) read one description. The kit lofts the body through
the stations below, lays the two end grids, cuts the cells into lamps,
panes and trim by the tables, and maps every face of every tier onto the
atlas rects; `CAR` is the result (car_kit.Car): CAR.tier(level) gives the
face lists.

Build frame: metres, Z up, front toward -Y, +X the driver's left, origin on
the ground at the centre of the body's plan box. Along the car, s is
measured from the front bumper (y = s - L / 2).

The rows round the section are the kit's: SB to SH up the side (SH the
belt, S5 the shoulder crease), GB to RC over the glass and the roof; the
two ends are grids ("caps") whose rows are the side rows and whose columns
are the top rows, laid round the plan corner. Each cap row is one smooth
plan curve (bowed across the face, a superellipse round the corner) at its
own setback, so the nose leans back and rounds in plan, and the side rows
taper in plan toward both ends and flare round the arches.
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

ASSET = "estate_compact"
BODY_CLASS = "car"
PPM = 128.0
SC = 2                              # the layout below was drawn at 512: scaled to 1024

# ================================================================ dimensions
L = 4.48
HW = 0.895                          # half the body width (1.79)
WHEEL_R, TYRE_W, TRACK = 0.32, 0.205, 1.54
S_AXLE = (0.86, 3.51)               # from the front bumper: 0.86 / 0.97 overhangs
ARCH_R, ARCH_DZ = 0.37, 0.015       # arch opening, its centre above the axle
LINER_X = 0.465                     # the arch liner's inner wall

# SD is a row of the doors and the rear quarter only: the stations from the
# cowl to the D-pillar carry it, just under the shoulder crease, where the
# skin swells before it rolls in to the crease. Elsewhere it ends as a
# point of the cells beside it.
DOOR_STATIONS = ("CW", "A1", "HD", "B1", "B2", "C1", "C2", "X1", "D1")
DOOR_DROP, DOOR_SWELL = 0.045, 0.006      # SD under the crease, and proud of the S4-S5 chord

# The section amidships: the door skin fullest under the shoulder crease
# (S5), barrelled 0.04 down to the sill and leaning in above the crease to
# the belt (SH). In plan the body tapers toward both ends, the shoulder rows
# most, and the rows at arch height stand proud round the wheels, where the
# body reaches its full width.
W_MID = dict(SB=0.826, S1=0.857, S2=0.846, S3=0.877, S4=0.884, S5=0.878, SH=0.838)
# (the nose keeps its own widths whatever the doors' section: the lamps' and
# the fog lamps' cells are laid out on them; a negative taper is a row wider
# at the nose than amidships)
TAPER_F = dict(SB=0.026, S1=0.027, S2=-0.017, S3=0.001, S4=0.0084, S5=0.02, SH=0.034)
TAPER_R = dict(SB=0.015, S1=0.012, S2=0.006, S3=0.006, S4=0.016, S5=0.030, SH=0.040)
TAPER_S = ((0.45, 1.80), (3.00, 4.30))    # where the front and the rear taper run, s
# (S4 runs just over the arches' tops and is not cut away there: it is
# the row that carries the full width. The rows the arches cut flare over
# a longer run, so their lips stand proud at the arches' sides too.)
FLARE = dict(S1=0.008, S2=0.021, S3=0.022, S4=0.018, S5=0.010)
FLARE_LEN = dict(S1=0.42, S2=0.42, S3=0.42, S4=0.32, S5=0.32)
Z_MID = dict(SB=0.23, S1=0.325, S2=0.40, S3=0.60, S4=0.78)
SHOULDER = 0.065                    # the crease (S5) under the belt
# where a side row leaves its height at the nose for the one amidships (the
# crease sooner: by the front axle, clear of the row over the arch), and
# where it leaves that for the tail's
Z_BLEND = dict(front=(0.38, 1.25), crease=0.90, rear=(3.80, 4.12))

# The ends, row by row: z on the centre line, z at the side (None: the
# belt's), the setback from the bumper line at the centre, the bow across
# the face, the distance D from the bumper line at which the row reaches
# the body side, and the plan corner's superellipse exponent (2 a
# quarter ellipse, more a squarer corner).
#
# The nose: a lip tucked 0.10 under, the bumper fullest at 0.515 (S3), its
# top rolling back to a shelf (S4 to S5) under the lamps and the grille,
# which lean back about 30 degrees to the bonnet's leading edge (SH), 0.15
# behind the bumper and 0.26 above it. Every row bows across the face and
# sweeps round the corner, the upper ones further, so the lamps lie on a
# surface that turns back along the wing; their foot (S5) climbs toward the
# side, where it runs on as the shoulder crease.
CAP = {
    "front": dict(
        rows=dict(SB=(0.190, 0.190, 0.105, 0.035, 0.38, 3.4),
                  S1=(0.270, 0.270, 0.046, 0.040, 0.37, 3.6),
                  S2=(0.400, 0.410, 0.006, 0.045, 0.36, 3.8),
                  S3=(0.530, 0.540, 0.000, 0.045, 0.36, 3.8),
                  S4=(0.595, 0.655, 0.022, 0.050, 0.38, 3.6),
                  S5=(0.622, 0.700, 0.062, 0.055, 0.40, 3.4),
                  SH=(0.800, None, 0.125, 0.070, 0.46, 3.0)),
        # inner columns: x, the same on every row or row by row (the grille
        # an inverted trapezoid, the lamps' inner edges parallel to it)
        inner=dict(RC=0.0, R3=0.13, R2=0.272,
                   R1=dict(SB=0.34, S1=0.34, S2=0.37, S3=0.36, S4=0.32, S5=0.305, SH=0.385),
                   RE=dict(SB=0.42, S1=0.42, S2=0.50, S3=0.46, S4=0.39, S5=0.355, SH=0.435)),
        # outer columns: degrees, x = xRE + (W - xRE) sin(angle)
        outer=dict(K3=20.0, GT=38.0, K2=54.0, GB=68.0, K1=80.0),
        # how late a row climbs to its side height: the lamps' foot stays
        # level under the inner cells and climbs round the corner
        rise=dict(S4=3.0, S5=3.0), rise_default=2.2),
    "rear": dict(
        rows=dict(SB=(0.250, 0.250, 0.060, 0.030, 0.29, 3.0),
                  S1=(0.330, 0.330, 0.018, 0.040, 0.29, 3.0),
                  S2=(0.520, 0.520, 0.000, 0.045, 0.30, 3.0),
                  S3=(0.640, 0.640, 0.040, 0.045, 0.32, 3.0),
                  S4=(0.800, 0.850, 0.106, 0.045, 0.36, 3.0),
                  S5=(0.975, 1.000, 0.190, 0.040, 0.40, 3.2),
                  SH=(1.050, None, 0.290, 0.030, 0.43, 4.0)),
        inner=dict(RC=0.0, R3=0.12, R2=0.272, R1=0.42,
                   RE=dict(SB=0.575, S1=0.575, S2=0.575, S3=0.575, S4=0.575, S5=0.600, SH=0.625)),
        outer=dict(K3=11.0, GT=21.0, K2=48.0, GB=62.0, K1=77.0),
        rise={}, rise_default=2.0),
}
# A tier whose cap keeps no row on the bumper's foremost line stands one of
# its rows there instead, so every tier has the plan box: (level, end) ->
# that row, which takes the plan of the end's foremost row (FLUSH_AS).
FLUSH = {(2, "front"): "S1", (2, "rear"): "S1"}
FLUSH_AS = {"front": "S3", "rear": "S2"}

PLATE_W, PLATE_H = 0.52, 0.11
PLATE_Z = {"front": (0.408, 0.518), "rear": (0.665, 0.775)}
PLATE_DEPTH = 0.012       # LOD0: how far the plates sit back in their recesses

# ---------------------------------------------------------------- cap cells
DRL_B = 0.26              # the daytime strip's share of the lamp's height, from its foot
GRILLE_A = 0.87           # LOD1: the grille's outer edge inside its wider cell
FOG = (0.445, 0.555, 0.381, 0.452)      # the rear fog lamp: x0, x1, z0, z1 (LOD0)
CAP_CELLS = {
    "front": [
        # a round fog lamp in the bumper's pod, its own atlas patch, beside
        # the lower intake
        dict(rows=("S1", "S2"), cols=("K3", "GT"), inset=(0.10, 0.90, 0.14, 0.86),
             kind="foglamp", rest="pod"),
        dict(rows=("S1", "S2"), co=("R3", "R2", "R1", "RE"), kind="intake"),
        # the band under the bonnet's edge: the grille between the lamps, a
        # painted post either side of it, then each lamp from its inner end
        # out: high beam, low beam, the indicator in the swept tip; the
        # daytime strip along the foot of the high beam
        dict(hi="SH", co=("R3", "R2", "R1"), kind="grille"),
        dict(hi="SH", co=("RE",), levels=(2,), kind="grille"),
        dict(hi="SH", cols=("RC", "RE"), levels=(1,), split_a=(GRILLE_A, "grille", "paint")),
        dict(hi="SH", co=("RE",), kind="paint"),
        dict(hi="SH", co=("K3", "GT"), split_b=(DRL_B, ("lamp", 9), ("lamp", 8))),
        dict(hi="SH", co=("K2", "GB"), kind=("lamp", 7)),
        dict(hi="SH", co=("K1", "SIDE"), kind="ind"),
    ],
    "rear": [
        # the rear fog lamp on the left; a red reflector in its place on the
        # right (LOD0 only: the coarser tiers leave it to the texture)
        dict(rect=FOG, kind=("lamp", 11), other="reflector", other_levels=(0,), shrink=0.18),
        # the clusters on the quarters: reverse under the indicator, the
        # tail and brake lamp, the tail lamp round the corner
        dict(rows=("S4", "S5"), co=("K3", "GT"), split_b=(0.46, ("lamp", 6), "ind")),
        dict(rows=("S4", "S5"), co=("K2", "GB"), kind=("lamp", 3)),
        dict(rows=("S4", "S5"), co=("K1", "SIDE"), kind=("lamp", 1)),
    ],
}

# ================================================================ profiles
BELT = ((0.30, 0.80), (0.62, 0.818), (0.86, 0.842), (1.08, 0.872), (1.30, 0.903),
        (1.40, 0.92), (3.88, 1.065), (4.00, 1.062), (4.10, 1.05))
# the bonnet's centre line: rolling up from its leading edge, then about 10
# degrees to the cowl
BONNET_C = ((0.125, 0.800), (0.165, 0.823), (0.24, 0.842), (0.36, 0.860), (0.70, 0.916),
            (1.00, 0.965), (1.27, 1.010))
BONNET_CROWN = 0.100                # z falls by this times x squared
ROOF_C = ((2.05, 1.400), (2.40, 1.432), (2.80, 1.446), (3.20, 1.446), (3.60, 1.432),
          (3.99, 1.395))
GLASS_TOP = ((1.99, 1.345), (2.40, 1.360), (3.00, 1.362), (3.80, 1.335))
ROOF_CROWN = dict(RE=-0.048, R1=-0.022, R2=-0.010, R3=-0.003, RC=0.0)
ROOF_X = dict(R1=0.52, R2=0.35, R3=0.17, RC=0.0)
ROOF_EDGE = ((2.05, 0.655), (3.0, 0.645), (3.99, 0.632))
# behind the windscreen's header the roof keeps its edge, the row under the
# rails and the centre line: its crown is 22 mm over half a metre
ROOF_SPARE = ("R2", "R3")
ROOF_STATIONS = ("B1", "B2", "M1", "C1", "C2", "X1", "D1", "RF", "RL", "RG")

# ================================================================ stations
BONNET_F = (0.20, 0.47, 0.70, 0.962)      # the bonnet stations, leading edge to cowl
# FR, the roll station just behind the leading edge: the bonnet's lip turns
# up over 4 cm instead of meeting the lamps at a corner. Its side rows stand
# further back and rake, so the first side cell under the belt is the
# headlamp's blunt end on the wing.
ROLL_F = 0.035
ROLL_SIDE = dict(SB=0.06, S1=0.06, S2=0.06, S3=0.06, S4=0.06, S5=0.06, SH=0.10)
# The A-pillar: a band of constant width beside the windscreen's side edge
# (RE from the cowl to the header, about 27 degrees in side view); the side
# glass's front edge (GT) runs parallel to it, A_PILLAR behind, from the
# mirror patch at its foot to the glass top.
A_PILLAR = 0.08
_RE0, _RE1 = (1.315, 0.975), (2.085, 1.368)
A_GT_BASE = K.pillar_s(_RE0, _RE1, A_PILLAR, 0.94)
A_GT_TOP = K.pillar_s(_RE0, _RE1, A_PILLAR, 1.345)


def stations(car):
    """Every LOD0 station as (name, {row: (x, s, z)}) for the x >= 0 half,
    front to rear."""
    hw, belt, gb, gt, gb_x, roof_z = car.hw, car.belt, car.gb, car.gt, car.gb_x, car.roof_z
    side_part, roof_part = car.side_part, car.roof_part
    st = []
    f0 = car.cap_station("front")           # F0: the front cap's boundary
    cw = side_part(1.30)
    cw.update(GB=(min(0.832, hw("SH", 1.34) - 0.012), 1.34, belt(1.34) + 0.010),
              GT=(0.815, A_GT_BASE, 0.94),
              RE=(0.70, 1.315, 0.975), R1=(0.525, 1.29, 0.993), R2=(0.35, 1.277, 1.004),
              R3=(0.175, 1.271, 1.009), RC=(0.0, 1.27, 1.010))
    hd = side_part(2.00)
    hd.update(GB=gb(2.00), GT=(0.685, A_GT_TOP, 1.345), RE=(0.655, 2.085, 1.368),
              R1=(0.51, 2.07, 1.383), R2=(0.34, 2.06, 1.392), R3=(0.17, 2.052, 1.398),
              RC=(0.0, 2.05, 1.400))
    st.append(("F0", f0))
    st.append(("FR", car.roll(f0, cw, ROLL_F, ROLL_SIDE)))
    for k, f in enumerate(BONNET_F):
        st.append(("F%d" % (k + 1), car.bonnet(f0, cw, f)))
    st.append(("CW", cw))
    st.append(("A1", car.screen(cw, hd, 1.0 / 3.0, 1.53, 0.18)))
    st.append(("HD", hd))
    for name, sg, st_ in (("B1", 2.39, 2.39), ("B2", 2.49, 2.49),
                          ("C1", 3.12, 3.15), ("C2", 3.28, 3.25), ("X1", S_AXLE[1], 3.51)):
        d = side_part(sg)
        d.update(GB=gb(sg), GT=gt(st_))
        d.update(roof_part(st_))
        st.append((name, d))
    d1 = side_part(3.88)
    d1.update(GB=gb(3.88), GT=gt(3.865, 0.678))
    d1.update(roof_part(3.875))
    st.append(("D1", d1))
    rf = side_part(3.92)
    rf.update(GB=(gb_x(3.92) - 0.002, 3.92, belt(3.92) + 0.011), GT=(0.676, 3.95, 1.322),
              RE=(0.632, 3.98, 1.350))
    rf.update({r: (ROOF_X[r], 3.99, roof_z(3.99, r)) for r in ("R1", "R2", "R3", "RC")})
    rl = side_part(3.96)
    rl.update(GB=(gb_x(3.95) - 0.004, 3.95, belt(3.95) + 0.011), GT=(0.672, 3.975, 1.308),
              RE=(0.612, 4.020, 1.343))
    rl.update({r: (ROOF_X[r] * 0.97, 4.046, 1.376 + 0.85 * ROOF_CROWN[r])
               for r in ("R1", "R2", "R3", "RC")})
    rg = side_part(4.00)
    rg.update(GB=(gb_x(3.98) - 0.006, 3.98, belt(3.98) + 0.011), GT=(0.668, 3.995, 1.292),
              RE=(0.585, 4.014, 1.322))
    rg.update({r: (ROOF_X[r] * 0.94, 4.018, 1.346 + 0.7 * ROOF_CROWN[r])
               for r in ("R1", "R2", "R3", "RC")})
    st += [("RF", rf), ("RL", rl), ("RG", rg)]
    st.append(("R0", car.cap_station("rear")))
    return st


# ================================================================ tube cells
TUBE_CELLS = [
    # the tail lamp's wrap runs out to a point on the shoulder crease
    dict(rows=("S4", "S5"), seg=("RG", "R0"), cut="taper", kind=("lamp", 1)),
    # the headlamp's end on the wing, the indicator's: LOD0's first side
    # cell whole (its rear edge raked with the roll station), LOD1's cut
    # to the same point of the shoulder line
    dict(hi="SH", seg=("F0", "FR"), levels=(0, 1), kind="ind"),
    dict(hi="SH", seg0="F0", levels=(0, 1), cut="tip", kind="ind"),
]
COWL_SEG = ("F4", "CW")                 # the cowl panel under the wipers
FLAT_STATIONS = ("F0", "FR", "F1", "F2", "F3", "F4")      # the bonnet's
_G33, _G34 = ("glass", 33), ("glass", 34)
_SIDE = {("CW", "A1"): "sail", ("A1", "HD"): _G33, ("HD", "B1"): _G33, ("B1", "B2"): "pillar",
         ("B2", "M1"): _G34, ("B2", "C1"): _G34, ("M1", "C1"): _G34, ("C1", "C2"): "pillar",
         ("C2", "D1"): _G34, ("C2", "X1"): _G34, ("X1", "D1"): _G34}
SIDE_GLASS = {0: _SIDE, 1: {**_SIDE, ("CW", "HD"): _G33},
              2: {("CW", "HD"): _G33, ("HD", "RG"): _G33}}
TOP_GLASS = {("CW", "A1"): ("glass", 32), ("A1", "HD"): ("glass", 32),
             ("CW", "HD"): ("glass", 32), ("RG", "R0"): ("glass", 35)}
# the high-mounted stop lamp at the roof's end: the cell beside the centre
# line, 0.15 either side of it, and how much of the cell's length per tier
STOP_LAMP = dict(seg=("RL", "RG"), kind=("lamp", 2), half=0.150,
                 a=((0.12, 0.88), (0.22, 0.78)))

# ================================================================ tiers
# (R3 is computed but no tier keeps it: the bonnet's soft centre and the
# ends' bow are carried by R2 and the centre line)
_CAP0 = (K.SIDE_ROWS, tuple(r for r in K.TOP_ROWS if r != "R3"))
TIERS = {   # level: stations (None: all), tube rows, per end the cap's rows and columns
    0: (None, [r for r in K.ROWS if r not in K.CAP_ONLY and r != "R3"],
        {"front": _CAP0, "rear": _CAP0}),
    1: (["F0", "FR", "F2", "CW", "HD", "B1", "B2", "C1", "C2", "D1", "RL", "RG", "R0"],
        ("S1", "S4", "S5", "SH", "GT", "RE", "RC"),
        {"front": (("S1", "S3", "S4", "S5", "SH"), ("GB", "GT", "RE", "RC")),
         "rear": (("S1", "S2", "S3", "S4", "S5", "SH"), ("GB", "GT", "RE", "RC"))}),
    # LOD2's sides start at the sill's top (S1): its painted faces never
    # sample the black sill, and the wheel prisms show more under them
    2: (["F0", "CW", "HD", "RG", "R0"], ("S1", "SH", "GT", "RC"),
        {"front": (("S1", "S5", "SH"), ("GB", "GT", "RE", "RC")),
         "rear": (("S1", "S4", "S5", "SH"), ("GB", "GT", "RE", "RC"))}),
}
# a cap strip that keeps fewer columns than the tier's (its cells become
# polygons over the row points the neighbouring strips need)
STRIP_COLS = {(2, "front", "S1"): ("RC", "RE", "GB", "SIDE"),
              (2, "rear", "S1"): ("RC", "RE", "SIDE")}
WIDE_SILL = {2: HW}       # LOD2 keeps no widest row: its sill carries the width
CREASE = {0: ("F3", "D1"), 1: ("CW", "D1")}   # the shoulder crease sharpens behind the front arch

# LOD3: the side profile, extruded across the width (s, z, kind of the
# perimeter face that starts at the point). Each side is three polygons cut
# along existing profile points: the glasshouse (cowl, header, roof end,
# glass foot), the lower strip (chin, the wheel contacts, the tail's foot)
# and the painted body between.
LOD3_PROFILE = [(0.0, 0.53, "paint"), (0.125, 0.80, "paint"), (1.27, 1.01, "lod3_glass"),
                (2.05, 1.40, "paint"), (3.99, 1.395, "lod3_glass"), (4.19, 1.05, "paint"),
                (4.48, 0.52, "paint"), (4.43, 0.25, "lod3_under"), (3.51, 0.0, "lod3_under"),
                (0.86, 0.0, "lod3_under"), (0.06, 0.20, "paint")]
LOD3_SIDES = [((2, 3, 4, 5), "lod3_glass"), ((7, 8, 9, 10), "lod3_under"),
              ((0, 1, 2, 5, 6, 7, 10), "paint")]

# ================================================================ atlas layout
# rects (x, y, w, h) in atlas pixels, V up
R_SIDE_L = (32, 32, 580, 192)
R_SIDE_R = (32, 232, 580, 192)
R_TOP = (32, 448, 580, 120)
R_GLASS_SIDE = (32, 608, 364, 72)
R_GLASS_BAND = (32, 704, 364, 72)
R_GLASS_WS = (416, 608, 192, 120)
R_GLASS_TG = (416, 768, 168, 52)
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
R_SAIL = (64, 832, 32, 32)          # the mirror's sail patch: uniform, so its edge is the mesh's
R_TREAD = (772, 240, 248, 40)
# LOD3's uniform 64-texel blocks, so no mip mixes paint with glass or under-body
R_L3_PAINT = (448, 896, 64, 64)
R_L3_GLASS = (512, 896, 64, 64)
R_L3_UNDER = (576, 896, 64, 64)
# lenses, each in its own cell of a coarse grid, so that a minified atlas
# does not bleed one lens into another or into paint (the paint islands end
# on 32-texel boundaries, with a free block before any dark or coloured
# patch). The lamps carry the car's face in a small area: their rects are
# painted at LENS_PPM, 1.75 times the body's density, in 192 x 96 cells.
LENS_PPM = 224.0
LENS_CELLS = [(640 + 192 * i, 384 + 96 * j) for j in range(6) for i in range(2)]
R_FOGLAMP = LENS_CELLS[-1][0] + 64, LENS_CELLS[-1][1] + 16, 64, 64
# the projections: the ends' and the side glass's origins (z; s, z), the
# under-body's x offset and span, and the windscreen's and the tailgate
# glass's planes as an origin (s, z) and the in-plane axis in (s, z)
PROJ = dict(front_z=0.15, rear_z=0.18, under=(1.1, 2.2), glass_side=(1.25, 0.88),
            glass_ws=((1.27, 1.01), (0.894, 0.447)),
            glass_tg=((4.20, 1.05), (-0.499, 0.866)))

# ================================================================ wheels
# profile (x outward from the wheel's centre plane, radius), inner side first
WHEEL_PROFILE = {
    # tread from the inner face, the outer shoulder, the sidewall down to a
    # rim lip standing 2 mm proud, the dish's wall 38 mm deep, and the spoke
    # face rising as a cone to the hub, 24 mm proud of the dish's floor
    0: [(-TYRE_W / 2, WHEEL_R), (0.080, WHEEL_R), (TYRE_W / 2, 0.292), (0.1045, 0.226),
        (0.066, 0.208), (0.090, 0.064)],
    1: [(-TYRE_W / 2, WHEEL_R), (TYRE_W / 2, WHEEL_R)],
}
WHEEL_SIDES = {0: 16, 1: 8}
TREAD_SEGS = {0: (0, 2), 1: (0, 1)}       # profile segments mapped to the tread strip

# ================================================================ mirrors
MIRROR_C = (1.465, 1.025)                  # housing centre (s, z)
MIRROR_SECTION = {     # (ds, dz) round the housing, the mirror's face between last and first
    0: [(0.050, -0.050), (0.010, -0.064), (-0.034, -0.054), (-0.058, -0.022), (-0.060, 0.014),
        (-0.040, 0.046), (0.004, 0.060), (0.050, 0.056)],
    1: [(0.050, -0.052), (-0.005, -0.064), (-0.048, -0.040), (-0.062, 0.008),
        (-0.036, 0.052), (0.050, 0.058)],
}
_ARM = (1.475, 0.986)
MIRROR_LOFT = {   # x, scale, centre (s, z): a slim arm, then the housing, rounded at its end
    0: [(0.800, 0.30, _ARM), (0.846, 0.30, _ARM), (0.858, 0.80, MIRROR_C),
        (0.880, 0.98, MIRROR_C), (0.960, 1.0, MIRROR_C), (0.998, 0.84, MIRROR_C),
        (1.010, 0.52, MIRROR_C)],
    1: [(0.800, 0.80, MIRROR_C), (1.010, 0.46, MIRROR_C)],
}
MIRROR_GLASS_SEG = {0: (3, 4), 1: (0,)}            # the loft segment whose rear face is glass

# ================================================================ extras
# the separate closed solids of each tier, besides the mirrors and wheels
EXTRAS = {0: ("rails", "wiper", "tailpipe", "fin"), 1: ("rails",)}
RAIL_X = 0.525                             # over the roof row R1, at x 0.52
RAIL_SECTION = {0: [(0.017, 0.0), (0.012, 0.032), (-0.012, 0.032), (-0.017, 0.0)],
                1: [(0.017, 0.0), (0.0, 0.032), (-0.017, 0.0)]}
RAIL_STATIONS = {0: [(2.26, -0.014), (2.34, 0.010), (3.10, 0.012), (3.86, 0.010),
                     (3.94, -0.014)],
                 1: [(2.26, -0.014), (3.10, 0.012), (3.94, -0.014)]}
# the rear wiper: its blade parked along the glass's foot (x from, to), at
# 0.13 of the glass's height and 14 mm off it, a bar 24 x 14 mm; its arm
# and pivot are printed on the glass (estate_atlas.py)
WIPER = dict(x=(-0.05, 0.37), foot="R0", head="RG", at=0.13, off=0.014, half=(0.012, 0.007),
             pivot=0.035, reach=0.17)
# the exhaust under the rear bumper, on the right
TAILPIPE = dict(x=-0.46, z=0.229, r=0.026, s=(4.10, 4.355, 4.447), sides=6)
# the aerial's fin on the roof's rear centre line, lower than the rails
FIN = dict(s=(3.72, 3.87), top=(3.855, 0.045), half=(0.022, 0.006))

CAR = K.Car(sys.modules[__name__])
