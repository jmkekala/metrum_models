# SPDX-License-Identifier: GPL-3.0-or-later

"""ruumisauto: the hearse's shape as data for scripts/car_kit.py.

numpy only, so the texture generator (ruumisauto_atlas.py, system Python)
and build.py (Blender) read one description. The kit lofts the body through
the stations below, lays the two end grids, cuts the cells into lamps, panes
and trim by the tables, and maps every face of every tier onto the atlas
rects; `CAR` is the result (car_kit.Car).

Build frame: metres, Z up, front toward -Y, +X the driver's left, origin on
the ground at the centre of the body's plan box. Along the car, s is
measured from the front bumper (y = s - L / 2).

The hearse: a long estate, 5.80 x 1.90 x 1.88 m on a 3.80 m wheelbase and
0.335 m wheels. A large saloon's nose, bonnet and windscreen (27 degrees)
with one door a side; behind the header the roof sweeps up to a tall
load body with a rounded shoulder, which a broad painted pillar joins to
the door. One long pane a side over the load space, its upper corners cut,
and a tail leaning forward 21 degrees with the hatch's glass between two
slim lamps that run up the corners.

The rows are the kit's: SB to SH up the side (SH the belt, S5 the shoulder
crease), GB and GT the side glass's foot and head, RE the roof's edge, R1
to RC over the roof. The strip between the belt and the glass's foot is
the one bright trim line: cells of their own kind on a uniform patch.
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

ASSET = "ruumisauto"
BODY_CLASS = "van"
PPM = 100.0                         # 5.80 m of side on the 1024 atlas
SC = 1.5

# ================================================================ dimensions
L = 5.80
HW = 0.95                           # half the body width (1.90)
WHEEL_R, TYRE_W, TRACK = 0.335, 0.235, 1.63
S_AXLE = (0.95, 4.75)               # from the front bumper: 0.95 / 1.05 overhangs
ARCH_R, ARCH_DZ = 0.415, 0.012      # arch opening, its centre above the axle
LINER_X = 0.50                      # the arch liner's inner wall
ARCH_SIDES = {0: 16, 1: 6}
CORE = (2.2, 0.90)

# The section amidships: a slab side, fullest at S4 over the arches' tops,
# tucked a little above the sill and leaning in from the crease to the belt.
W_MID = dict(SB=0.880, S1=0.908, S2=0.904, S3=0.930, S4=0.940, S5=0.934, SH=0.896)
TAPER_F = dict(SB=0.030, S1=0.030, S2=-0.006, S3=0.006, S4=0.014, S5=0.026, SH=0.040)
TAPER_R = dict(SB=0.018, S1=0.014, S2=0.008, S3=0.008, S4=0.016, S5=0.024, SH=0.026)
TAPER_S = ((0.45, 1.90), (4.90, 5.60))
FLARE = dict(S1=0.008, S2=0.020, S3=0.020, S4=0.012, S5=0.008)
FLARE_LEN = dict(S1=0.44, S2=0.44, S3=0.44, S4=0.34, S5=0.34)
Z_MID = dict(SB=0.200, S1=0.290, S2=0.380, S3=0.580, S4=0.800)
SHOULDER = 0.075                    # the crease (S5) under the belt
Z_BLEND = dict(front=(0.40, 1.30), crease=0.95, rear=(5.15, 5.48))

# The ends, row by row: z on the centre line, z at the side (None: the
# belt's), the setback from the bumper line at the centre, the bow across
# the face, the distance D from the bumper line at which the row reaches the
# body side, and the plan corner's superellipse exponent.
#
# The nose: a black lip to 0.275, a wide low intake to 0.435 with a slim
# daytime strip either side of it, the painted bumper bar with the plate to
# 0.565 (the foremost line), and over it the grille, a tall upright
# rectangle that stands on the bar and reaches the bonnet's leading edge at
# 0.80. The
# lamps are slim: 0.69 to 0.80 beside the grille's upper half, leaning back
# 38 degrees and sweeping round the corner onto the wing.
#
# The tail: a black lip to 0.33, the bumper to 0.60 with a slim lamp strip
# in each corner (reverse inboard, indicator outboard), a ledge 0.046 deep,
# and from 0.64 the hatch's panel, leaning forward to the glass's foot at
# 1.10. The tail lamps are not in this grid: they run up the corners beside
# the glass (TUBE_CELLS).
CAP = {
    "front": dict(
        rows=dict(SB=(0.185, 0.185, 0.105, 0.035, 0.40, 3.4),
                  S1=(0.275, 0.275, 0.045, 0.040, 0.38, 3.6),
                  S2=(0.435, 0.445, 0.004, 0.045, 0.37, 3.8),
                  S3=(0.565, 0.588, 0.000, 0.045, 0.37, 3.8),
                  S4=(0.640, 0.655, 0.026, 0.050, 0.39, 3.6),
                  S5=(0.690, 0.700, 0.062, 0.055, 0.41, 3.4),
                  SH=(0.800, None, 0.130, 0.070, 0.44, 3.2)),
        # inner columns: R2 just outside the plate, R1 the grille's edge
        # (upright, so its frame and slats lie along the texels) and under
        # it the intake's, RE the lamps' inner ends
        inner=dict(RC=0.0, R3=0.13, R2=0.272,
                   R1=dict(SB=0.40, S1=0.40, S2=0.40, S3=0.36, S4=0.36, S5=0.36, SH=0.36),
                   RE=dict(SB=0.50, S1=0.50, S2=0.50, S3=0.45, S4=0.45, S5=0.45, SH=0.45)),
        # outer columns: degrees, x = xRE + (W - xRE) sin(angle)
        outer=dict(K3=20.0, GT=38.0, K2=54.0, GB=68.0, K1=80.0),
        rise=dict(S4=3.0, S5=3.0), rise_default=2.4),
    "rear": dict(
        rows=dict(SB=(0.240, 0.240, 0.065, 0.028, 0.280, 3.2),
                  S1=(0.330, 0.330, 0.020, 0.034, 0.270, 3.2),
                  S2=(0.470, 0.470, 0.000, 0.036, 0.265, 3.2),
                  S3=(0.600, 0.600, 0.004, 0.036, 0.265, 3.2),
                  S4=(0.640, 0.640, 0.050, 0.030, 0.270, 3.4),
                  S5=(0.950, 0.945, 0.082, 0.030, 0.285, 3.6),
                  SH=(1.100, None, 0.105, 0.030, 0.300, 3.6)),
        # inner columns: R2 just outside the plate, RE the hatch's shut line:
        # the glass's lower corner, and over it the tail lamps' inner edge.
        # RE runs straight from the belt down to S1, so LOD2's one tall cell
        # there has the bumper lamps' edges.
        inner=dict(RC=0.0, R3=0.13, R2=0.272, R1=0.46,
                   RE=dict(SB=0.60, S1=0.60, S2=0.618, S3=0.635, S4=0.64, S5=0.68, SH=0.70)),
        outer=dict(K3=15.0, GT=30.0, K2=47.0, GB=64.0, K1=79.0),
        rise={}, rise_default=4.0),
}
# A tier whose cap keeps no row on the bumper's foremost line stands one of
# its rows there instead, so every tier has the plan box.
FLUSH = {(2, "front"): "S1", (2, "rear"): "S1"}
FLUSH_AS = {"front": "S3", "rear": "S2"}

PLATE_W, PLATE_H = 0.52, 0.11
PLATE_Z = {"front": (0.445, 0.555), "rear": (0.760, 0.870)}
PLATE_DEPTH = 0.012

# ---------------------------------------------------------------- cap cells
DRL_B = (0.26, 0.60)      # the daytime strip's share of the bumper bar's height
REAR_B = (0.24, 0.70)     # the bumper lamps' share of the bumper's height
# LOD2 keeps the daytime strip and the reverse lamp as bands of its one tall
# cell there, inside the LOD0 lenses
DRL_B2 = (0.49, 0.555)
REAR_B2 = (0.262, 0.308)
_GRILLE = ("R3", "R2", "R1")
_IN, _OUT, _CORNER = ("K3", "GT"), ("K2", "GB"), ("K1", "SIDE")
_A_GR = 0.80              # the far tiers: the grille's and the intake's share of the cell from the centre to RE


def _band(b, kind):
    return ((b[0], "paint"), (b[1], kind), (1.0, "paint"))


CAP_CELLS = {
    "front": [
        # the lower intake, between the lip and the bumper bar
        dict(rows=("S1", "S2"), co=_GRILLE, kind="intake"),
        dict(rows=("S1", "S2"), cols=("RC", "RE"), levels=(1,), split_a=(_A_GR, "intake", "paint")),
        # the daytime strips: slim blades in the bumper bar's corners
        dict(rows=("S2", "S3"), co=_IN, stack=_band(DRL_B, ("lamp", 9))),
        dict(rows=("S1", "S5"), cols=("RE", "GT"), levels=(2,), stack=_band(DRL_B2, ("lamp", 9))),
        # the grille: upright on the bumper bar, three rows of cells
        dict(rows=("S3", "S4"), co=_GRILLE, kind="grille"),
        dict(rows=("S4", "S5"), co=_GRILLE, kind="grille"),
        dict(rows=("S5", "SH"), co=_GRILLE, kind="grille"),
        dict(rows=("S3", "S4"), cols=("RC", "RE"), levels=(1,), split_a=(_A_GR, "grille", "paint")),
        dict(rows=("S4", "S5"), cols=("RC", "RE"), levels=(1,), split_a=(_A_GR, "grille", "paint")),
        dict(rows=("S5", "SH"), cols=("RC", "RE"), levels=(1, 2),
             split_a=(_A_GR, "grille", "paint")),
        # LOD2: the grille's lower rows over the bumper bar in one cell; the
        # intake, a texel or two at its distances, is left to the paint
        dict(rows=("S1", "S5"), cols=("RC", "RE"), levels=(2,),
             split_b=(0.699, "paint", "grille")),
        # the lamps, slim, from the inner end out: high beam, low beam, and
        # the indicator in the swept tip
        dict(hi="SH", co=_IN, kind=("lamp", 8)),
        dict(hi="SH", co=_OUT, kind=("lamp", 7)),
        dict(hi="SH", co=_CORNER, kind="ind"),
    ],
    "rear": [
        # the bumper's lamp strips: reverse inboard, the indicator outboard
        dict(rows=("S2", "S3"), co=_IN, stack=_band(REAR_B, ("lamp", 6))),
        dict(rows=("S1", "SH"), cols=("RE", "GT"), levels=(2,), stack=_band(REAR_B2, ("lamp", 6))),
        dict(rows=("S2", "S3"), co=_OUT, stack=_band(REAR_B, "ind")),
    ],
}

# ================================================================ profiles
# The belt: 0.80 at the lamps' heads, 0.97 at the A-pillar's foot, and from
# the door back rising a little to 1.02 at the tail.
BELT = ((0.30, 0.800), (0.62, 0.835), (0.95, 0.880), (1.25, 0.935), (1.50, 0.966),
        (1.90, 0.988), (2.60, 1.000), (5.20, 1.020), (5.50, 1.022), (5.80, 1.020))
# the bonnet's centre line: rolling up from its leading edge, then about 10
# degrees to the cowl
BONNET_C = ((0.130, 0.800), (0.170, 0.824), (0.25, 0.846), (0.40, 0.870), (0.75, 0.932),
            (1.10, 0.992), (1.40, 1.038))
BONNET_CROWN = 0.085                # z falls by this times x squared
# The roof's centre line: from the windscreen's head it carries the screen's
# slope on and turns level in one convex sweep to the load body's height,
# 1.87, then falls a little to the hatch's hinge.
ROOF_C = ((2.23, 1.450), (2.38, 1.528), (2.55, 1.610), (2.75, 1.694), (2.95, 1.762),
          (3.15, 1.812), (3.40, 1.848), (3.75, 1.866), (4.20, 1.870), (4.70, 1.862),
          (5.10, 1.848), (5.30, 1.838))
ROOF_RISE = (2.23, 3.05)            # over this run the shoulder grows from the car's to the body's
# each row's drop under the centre line: at the header, and over the load body
ROOF_DROP = dict(RE=(0.032, 0.085), R1=(0.016, 0.030), R2=(0.006, 0.011), R3=(0.002, 0.003),
                 RC=(0.0, 0.0))
ROOF_CROWN = {r: -d[1] for r, d in ROOF_DROP.items()}       # for the fin's foot (roof_z())
ROOF_X = dict(R1=(0.52, 0.50), R2=(0.35, 0.34), R3=(0.175, 0.17), RC=(0.0, 0.0))
ROOF_EDGE = ((2.265, 0.660), (3.05, 0.680), (5.20, 0.672))
ROOF_SPARE = ("R2", "R3")
ROOF_STATIONS = ("H1", "B1", "B2", "B3", "C1", "X1", "D0", "D1", "RL", "RK", "RG")
# The side glass: the door's pane leans in 20 degrees, the load body's 8.5;
# the heads' heights along the car (the door's, the climb across the broad
# pillar, the load pane's with its cut corners).
GT_DOOR, GT_BODY = 1.400, 1.630
LEAN = (0.36, 0.15)                 # x per metre of height: the door's pane, the load body's
LEAN_S = (2.62, 3.00)
A_GT_TOP_Z = 1.385
CUT = 0.075                         # the load pane's corners: cut this deep
GB_X = (0.880, 0.012)
GB_LIFT = 0.024
SCREEN = dict(bulge=0.016, normal=(0.454, 0.891), bow=0.010,
              k={"GT": 0.0, "RE": 0.0, "R1": 0.75, "R2": 0.95, "R3": 1.0, "RC": 1.0})

# ================================================================ stations
BONNET_F = (0.20, 0.46, 0.72, 0.962)      # the bonnet stations, leading edge to cowl
ROLL_F = 0.035
ROLL_SIDE = dict(SB=0.06, S1=0.06, S2=0.06, S3=0.06, S4=0.06, S5=0.06, SH=0.10)
# The A-pillar: a band of constant width beside the windscreen's side edge
# (RE from the cowl to the header, 27 degrees in side view); the side
# glass's front edge (GT) runs parallel to it, A_PILLAR behind.
A_PILLAR = 0.085
_RE0, _RE1 = (1.455, 1.005), (2.265, 1.418)
A_GT_BASE_Z = 1.000
A_GT_BASE = K.pillar_s(_RE0, _RE1, A_PILLAR, A_GT_BASE_Z)
A_GT_TOP = K.pillar_s(_RE0, _RE1, A_PILLAR, A_GT_TOP_Z)
# the panes' edges, s: the door pane's rear edge, the load pane's front
# edge and the end of its front corner's cut; its rear corner's cut and its
# rear edge, which leans forward with the tail (foot and head)
PANES = dict(B1=2.62, B2=3.00, B3=3.12)
D_CUT, D_HEAD, D_FOOT = 4.96, 5.10, 5.27
D_S = D_FOOT              # the station's own s: the belt and the trim line end square under the pane's foot
GLASS_TOP = ((A_GT_TOP, A_GT_TOP_Z), (PANES["B1"], GT_DOOR), (PANES["B2"], GT_BODY - CUT),
             (PANES["B3"], GT_BODY), (4.00, GT_BODY + 0.015), (D_CUT, GT_BODY),
             (D_HEAD, GT_BODY - CUT))
# the tail over the bumper: the glass's foot, its head and its upper
# corner, and round the corner the rows that are the D-pillar's rounding
# (x, s, z); over the glass a short roll (RK) under the roof's rear edge
# (RL), the strip between RK and the glass carrying the stop lamp
GLASS_FOOT = (L - 0.105, 1.100)
GLASS_HEAD = (5.455, 1.720)
_RG = dict(GT=(0.690, 5.402, 1.686), RE=(0.605, 5.430, 1.706), R1=(0.500, 5.446, 1.715))
_RK = dict(RE=(0.632, 5.378, 1.742), R1=(0.500, 5.402, 1.776), RC=(0.0, 5.415, 1.795))
_RL = dict(RE=(0.656, 5.312, 1.772), R1=(0.500, 5.338, 1.812), RC=(0.0, 5.348, 1.838))


def _lerp(a, b, f):
    return tuple(p + (q - p) * f for p, q in zip(a, b))


def _gt(car, s, at=None):
    """The side glass's head at s (its point at *at*), in the pane's plane:
    the door's, the load body's, and across the broad pillar from one to the
    other."""
    z = car.glass_top(s)
    lean = LEAN[0] + (LEAN[1] - LEAN[0]) * K.smoothstep(LEAN_S[0], LEAN_S[1], s)
    foot = car.gb(s)
    return (foot[0] - (z - foot[2]) * lean, s if at is None else at, z)


def _roof(car, s):
    """The roof's rows at s: the edge and the rows over the roof, the
    shoulder deepening as the roof climbs from the header to the load body."""
    k = K.smoothstep(ROOF_RISE[0], ROOF_RISE[1], s)
    zc = K.tab(ROOF_C, s)
    out = {}
    for r, (d0, d1) in ROOF_DROP.items():
        x = K.tab(ROOF_EDGE, s) if r == "RE" else ROOF_X[r][0] + (ROOF_X[r][1] - ROOF_X[r][0]) * k
        out[r] = (x, s, zc - (d0 + (d1 - d0) * k))
    return out


def stations(car):
    """Every LOD0 station as (name, {row: (x, s, z)}) for the x >= 0 half,
    front to rear."""
    hw, belt, gb, gb_x = car.hw, car.belt, car.gb, car.gb_x
    side_part = car.side_part
    st = []
    f0 = car.cap_station("front")           # F0: the front cap's boundary
    cw = side_part(1.42)
    cw.update(GB=(min(0.866, hw("SH", 1.50) - 0.012), 1.50, belt(1.50) + 0.010),
              GT=(0.852, A_GT_BASE, A_GT_BASE_Z),
              RE=(0.740,) + _RE0, R1=(0.55, 1.425, 1.022), R2=(0.37, 1.410, 1.032),
              R3=(0.185, 1.403, 1.037), RC=(0.0, 1.400, 1.038))
    hd = side_part(2.22)
    hd.update(GB=gb(2.22), GT=_gt(car, A_GT_TOP),
              RE=(0.660,) + _RE1, R1=(0.52, 2.250, 1.434), R2=(0.35, 2.240, 1.444),
              R3=(0.175, 2.232, 1.448), RC=(0.0, 2.230, 1.450))
    st.append(("F0", f0))
    st.append(("FR", car.roll(f0, cw, ROLL_F, ROLL_SIDE)))
    for k, f in enumerate(BONNET_F):
        st.append(("F%d" % (k + 1), car.bonnet(f0, cw, f)))
    st.append(("CW", cw))
    st.append(("A1", car.screen(cw, hd, 1.0 / 3.0, 1.72, 0.22)))
    st.append(("HD", hd))
    # the roof's climb over the door (H1), the broad pillar's two edges, the
    # load pane with its cut corners, and the rear axle
    for name, s in (("H1", 2.46),) + tuple(PANES.items()) + (("C1", 4.10), ("X1", S_AXLE[1]),
                                                             ("D0", D_CUT)):
        d = side_part(s)
        d.update(GB=gb(s), GT=_gt(car, s))
        d.update(_roof(car, s))
        st.append((name, d))
    # the load pane's rear edge
    d1 = side_part(D_S)
    d1.update(GB=(gb_x(D_FOOT), D_FOOT, belt(D_FOOT) + car.GB_LIFT), GT=_gt(car, D_HEAD))
    d1.update(_roof(car, D_S))
    st.append(("D1", d1))
    # the roof's rear edge (RL), the roll's foot over the glass (RK: the
    # strip under it carries the stop lamp) and the glass's head (RG). The
    # glass rows run on down the tail. GB keeps to the belt, so the D-pillar's
    # side is one even band between it and GT, which climbs from the pane's
    # upper rear corner to the tail's upper corner; from there GT comes down
    # the tail as the lamp's outer edge, and the face between it and GB is
    # the corner's turn. No face of the pillar fans from a point on the belt.
    rg = side_part(5.46)
    rg.update(_RG, GB=gb(5.46), RC=(0.0,) + GLASS_HEAD)
    rl, rk = side_part(5.34), side_part(5.40)
    rl.update(_RL, GB=gb(5.34), GT=_lerp(d1["GT"], rg["GT"], 0.45))
    rk.update(_RK, GB=gb(5.40), GT=_lerp(d1["GT"], rg["GT"], 0.80))
    st += [("RL", rl), ("RK", rk), ("RG", rg)]
    st.append(("R0", car.cap_station("rear")))
    return st


# ================================================================ tube cells
_G33, _G38 = ("glass", 33), ("glass", 38)
# the stations the bright trim line runs along, under both panes and the
# broad pillar between them
_TRIM = ("A1", "HD", "H1", "B1", "B2", "B3", "C1", "X1", "D0", "D1")
TUBE_CELLS = [
    # the tail lamps: slim blades up the corners, beside the hatch's glass
    dict(rows=("GT", "RE"), seg=("RG", "R0"), kind=("lamp", 3)),
    # the headlamp's end on the wing, the indicator's: LOD0's first side
    # cell whole (its rear edge raked with the roll station). LOD1 has no
    # roll station and keeps the indicator on the cap's corner cell alone:
    # a tip cut from its long first side cell lies on the chord to the cowl,
    # about 2 mm off LOD0's lens.
    dict(hi="SH", seg=("F0", "FR"), levels=(0,), kind="ind"),
] + [dict(rows=("SH", "GB"), seg=seg, levels=(0,), kind="trim")
     for seg in zip(_TRIM[:-1], _TRIM[1:])]
COWL_SEG = ("F4", "CW")                 # the cowl panel under the wipers
# the bonnet's stations, and the tail's: the D-pillar's rear face beside the
# glass and the roll over it map by their own facing, not on the side
FLAT_STATIONS = ("F0", "FR", "F1", "F2", "F3", "F4", "RL", "RK", "RG")
_SIDE = {("CW", "A1"): "sail", ("A1", "HD"): _G33, ("HD", "H1"): _G33, ("H1", "B1"): _G33,
         ("B2", "B3"): _G38, ("B3", "C1"): _G38, ("C1", "X1"): _G38, ("X1", "D0"): _G38,
         ("D0", "D1"): _G38}
SIDE_GLASS = {0: _SIDE,
              1: {("CW", "HD"): _G33, ("HD", "B1"): _G33, ("B2", "B3"): _G38, ("B3", "X1"): _G38,
                  ("X1", "D0"): _G38, ("D0", "D1"): _G38},
              # LOD2: the two panes as two bands, tagged 33, the pillar between kept
              2: {("CW", "HD"): _G33, ("HD", "B1"): _G33, ("B2", "D1"): _G33}}
TOP_GLASS = {("CW", "A1"): ("glass", 32), ("A1", "HD"): ("glass", 32),
             ("CW", "HD"): ("glass", 32), ("RG", "R0"): ("glass", 35)}
GLASS_ISLAND = {32: "glass_ws", 33: "glass_side", 38: "glass_side", 35: "glass_tg"}
# the high-mounted stop lamp in the strip over the hatch's glass, 0.20
# either side of the centre line
STOP_LAMP = dict(seg=("RK", "RG"), kind=("lamp", 2), half=0.200,
                 a=((0.14, 0.86), (0.22, 0.78)))

# ================================================================ tiers
# (R3 is computed but no tier keeps it)
_CAP0 = (K.SIDE_ROWS, tuple(r for r in K.TOP_ROWS if r != "R3"))
_COLS = ("GB", "GT", "RE", "RC")
TIERS = {   # level: stations (None: all), tube rows, per end the cap's rows and columns
    0: (None, [r for r in K.ROWS if r not in K.CAP_ONLY and r != "R3"],
        {"front": _CAP0, "rear": _CAP0}),
    1: (["F0", "CW", "HD", "B1", "B2", "B3", "X1", "D0", "D1", "RL", "RK", "RG",
         "R0"],
        ("SB", "S1", "S4", "S5", "SH", "GT", "RE", "RC"),
        {"front": (("SB", "S1", "S2", "S3", "S4", "S5", "SH"), _COLS),
         "rear": (("SB", "S1", "S2", "S3", "S4", "S5", "SH"), _COLS)}),
    # LOD2's sides start at the sill's top (S1): its painted faces never
    # sample the black sill, and the wheel prisms show more under them. It
    # keeps the roof's edge row for the tail lamps' strip beside the glass,
    # and pays for it with the rear corner's outer column and the bumper's
    # ledge: its tail is one strip from the bumper's foot to the belt.
    2: (["F0", "CW", "HD", "B1", "B2", "D1", "RG", "R0"], ("S1", "SH", "GT", "RE", "RC"),
        {"front": (("S1", "S5", "SH"), _COLS), "rear": (("S1", "SH"), ("GT", "RE", "RC"))}),
}
_ENDS = ("RC", "SIDE")
_LAMP = ("RC", "RE", "GT", "SIDE")      # LOD2's foot strips keep the bumper lamps' cell
STRIP_COLS = {(2, "front", "S1"): _LAMP, (2, "rear", "S1"): _LAMP,
              (1, "front", "SB"): _ENDS, (1, "rear", "SB"): _ENDS}
WIDE_SILL = {2: HW}       # LOD2 keeps no widest row: its sill carries the width
CREASE = {0: ("F3", "D1"), 1: ("CW", "D1")}   # the shoulder crease sharpens behind the front arch

# The rear quarter's normals are authored (car_kit.smooth_normals()): behind
# the load pane's rear edge the pillar turns into the tail on a few long
# faces that fan from the pane's corners. The region in side view, (s, z):
# from 0.2 ahead of that edge to past the tail, from under the shoulder to
# over the roof's edge; across the tail it ends between x 0.62 and 0.45, so
# the hatch keeps its own normals.
_QUARTER = dict(poly=((4.80, 0.80), (6.20, 0.80), (6.20, 2.05), (4.80, 2.05)),
                fade=0.12, x=(0.45, 0.62), radius=0.30)
SMOOTH_NORMALS = {0: _QUARTER, 1: _QUARTER}

# LOD3: the side profile, extruded across the width. The long bonnet, the
# screen, the roof's climb, the long level roof and the leaning tail; the
# lower strip is the lips' black and the wheels.
LOD3_PROFILE = [(0.0, 0.50, "paint"), (0.13, 0.80, "paint"), (1.40, 1.038, "lod3_glass"),
                (2.23, 1.450, "paint"), (3.20, 1.850, "paint"), (5.36, 1.830, "lod3_glass"),
                (5.695, 1.10, "paint"), (5.80, 0.50, "lod3_under"), (5.74, 0.25, "lod3_under"),
                (4.75, 0.0, "lod3_under"), (0.95, 0.0, "lod3_under")]
LOD3_SIDES = [((2, 3, 5, 6), "lod3_glass"), ((7, 8, 9, 10, 0), "lod3_under"),
              ((0, 1, 2, 6, 7), "paint"), ((3, 4, 5), "paint")]

# ================================================================ atlas layout
# rects (x, y, w, h) in atlas pixels, V up
R_SIDE_L = (16, 16, 584, 192)
R_SIDE_R = (16, 216, 584, 192)
R_TOP = (16, 416, 584, 100)
R_GLASS_SIDE = (16, 528, 400, 76)
R_GLASS_BAND = (16, 612, 400, 76)
R_GLASS_WS = (432, 528, 160, 100)
R_GLASS_TG = (432, 640, 152, 76)
R_FRONT = (616, 16, 100, 76)
R_REAR = (616, 104, 100, 172)
R_WHEEL_FACE = (736, 16, 176, 176)
R_TREAD = (736, 204, 248, 40)
R_UNDER = (16, 720, 56, 56)
R_SAIL = (96, 720, 32, 32)          # the mirror's sail patch: uniform, so its edge is the mesh's
R_RAIL = (144, 720, 32, 32)
R_FLAT_PAINT = (192, 720, 32, 32)
R_MIRROR_GLASS = (240, 720, 24, 24)
R_REFLECTOR = (288, 720, 24, 24)
R_WHEEL_INNER = (336, 720, 48, 48)
R_TRIM = (400, 736, 32, 32)         # the bright trim line's uniform patch
FLAT_KINDS = {"sail": ("R_SAIL", "sail"), "trim": ("R_TRIM", "chrome")}
# LOD3's uniform 64-texel blocks, so no mip mixes paint with glass or under-body
R_L3_PAINT = (16, 816, 64, 64)
R_L3_GLASS = (96, 816, 64, 64)
R_L3_UNDER = (176, 816, 64, 64)
R_PLATE = (320, 880, 80, 24)
# lenses, each in its own cell of a coarse grid; the tail's blade is 0.63 m
# tall, so the cells are taller than the kit's
LENS_PPM = 170.0
LENS_CELL = (128, 136)
LENS_MAX = (122, 130)
LENS_CELLS = [(616 + 128 * i, 288 + 136 * j) for j in range(4) for i in range(3)]
R_FOGLAMP = LENS_CELLS[-1][0] + 32, LENS_CELLS[-1][1] + 36, 64, 64
_TG = (GLASS_HEAD[0] - GLASS_FOOT[0], GLASS_HEAD[1] - GLASS_FOOT[1])
_TGN = math.hypot(*_TG)
PROJ = dict(front_z=0.15, rear_z=0.20, under=(1.1, 2.2), glass_side=(1.42, 0.96),
            glass_ws=((1.400, 1.038), (0.891, 0.454)),
            glass_tg=(GLASS_FOOT, (_TG[0] / _TGN, _TG[1] / _TGN)))

# ================================================================ wheels
# profile (x outward from the wheel's centre plane, radius), inner side
# first: a low tyre on a large rim, its lip 2 mm proud, a dish 36 mm deep
# and the spoke face rising to the hub
WHEEL_PROFILE = {
    0: [(-TYRE_W / 2, WHEEL_R), (0.092, WHEEL_R), (TYRE_W / 2, 0.308), (0.1195, 0.246),
        (0.084, 0.228), (0.106, 0.070)],
    1: [(-TYRE_W / 2, WHEEL_R), (TYRE_W / 2, WHEEL_R)],
}
WHEEL_SIDES = {0: 16, 1: 8}
TREAD_SEGS = {0: (0, 2), 1: (0, 1)}       # profile segments mapped to the tread strip
AXLE_SIDES = 5

# ================================================================ mirrors
MIRROR_C = (1.640, 1.062)                  # housing centre (s, z)
MIRROR_SECTION = {     # (ds, dz) round the housing, the mirror's face between last and first
    0: [(0.054, -0.052), (0.012, -0.066), (-0.036, -0.056), (-0.062, -0.022), (-0.064, 0.016),
        (-0.042, 0.050), (0.004, 0.064), (0.054, 0.060)],
    1: [(0.054, -0.054), (-0.004, -0.066), (-0.050, -0.040), (-0.066, 0.010),
        (-0.038, 0.056), (0.054, 0.062)],
}
_ARM = (1.652, 1.022)
MIRROR_LOFT = {   # x, scale, centre (s, z): a slim arm, then the housing, rounded at its end
    0: [(0.850, 0.30, _ARM), (0.902, 0.30, _ARM), (0.914, 0.80, MIRROR_C),
        (0.936, 0.98, MIRROR_C), (1.024, 1.0, MIRROR_C), (1.062, 0.84, MIRROR_C),
        (1.074, 0.52, MIRROR_C)],
    1: [(0.850, 0.80, MIRROR_C), (1.074, 0.46, MIRROR_C)],
}
MIRROR_GLASS_SEG = {0: (3, 4), 1: (0,)}            # the loft segment whose rear face is glass

# ================================================================ extras
# the aerial's fin on the roof's end, ahead of the hatch's hinge
EXTRAS = {0: ("fin",)}
FIN = dict(s=(5.02, 5.18), top=(5.165, 0.036), half=(0.022, 0.006))

CAR = K.Car(sys.modules[__name__])
