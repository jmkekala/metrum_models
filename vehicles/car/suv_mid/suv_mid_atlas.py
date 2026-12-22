# SPDX-License-Identifier: GPL-3.0-or-later

"""suv_mid: the atlas's artwork, as data for scripts/car_atlas.py.

    python3 suv_mid_atlas.py export

writes export/suv_mid_albedo_plain.png, _orm.png, _normal.png and
_emission.png, and glass_texels.png beside this file. The layout is
suv_mid_shape.py's and the painting car_atlas's: every body face of every
tier is rasterised into its projected island in its kind's material. This
file lists what is the SUV's own, drawn over that in each island's metres:
the arch bands' black on the arches' five sides, the shut lines (the rear
door's over the arch band), the handles, the seals, the bonnet and the
cowl, the box grille's fine mesh, the light skid panels in the bumpers'
black lips, the wheel's ten slim spokes, and which picture each lens takes.
"""

import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import suv_mid_shape as S  # noqa: E402
import car_atlas  # noqa: E402

SCRIPTS = S.SCRIPTS
CAR = S.CAR
ASSET = S.ASSET
VARIANTS = [("plain", True)]
DEFAULT_VARIANT = "plain"
# the wheel face: ten slim spokes on an 18 inch rim, a plain hub under a
# cap (no nuts showing); the pillars' black-outs gloss black, like the glass
# between them; the skid panels satin, not bright
OPTS = dict(gb_s=(1.20, 4.00, 80),
            grow_exact=True,
            wheel=dict(roll=0.340, rib=0.304, bead=(0.250, 0.258), lip=0.236, wall=0.224,
                       window=(0.086, 0.216), spoke=(0.0105, 0.0075, 0.130), spokes=10,
                       hub=0.072, cap=0.040, nut=(0.050, 0.0, 0.0)),
            rough={"pillar": (0.10, 0.0), "chrome": (0.50, 0.0)})

M = car_atlas.M
SEAM = car_atlas.SEAM
CLAD_Z = S.Z_MID["S1"]              # the black sill's upper edge
DOOR_FOOT = CLAD_Z + 0.012          # the doors' lower edge, over the sill
# the doors' shut lines, s: the front door's front edge, the line between
# the doors, and the rear door's rear edge above the arch (build.py's
# facts() states the doors from these)
DOOR_S = (1.40, 2.48, 3.46)
_ARCH_ZC = S.WHEEL_R + S.ARCH_DZ
_N = S.ARCH_SIDES[0]
_A0, _A1 = CAR.ARCH_ARC
_STEP = (_A1 - _A0) / _N
_BAND = S.ARCH_BAND["r1"] + 0.014                 # the bands' black: two texels past each edge
_BAND_IN = S.ARCH_BAND["r0"] - 0.018
_DOOR_R = _BAND + 0.020             # the rear door's edge round the arch band


def arch_r(ds, dz):
    """The radius of the arch-shaped outline (the arch's five sides, on its
    centre) through each point: ARCH_R on the arch's cut itself."""
    th = np.degrees(np.arctan2(dz, ds))
    th = np.where(th < -90.0, th + 360.0, th)
    k = np.clip(np.floor((th - _A0) / _STEP), 0, _N - 1)
    mid = _A0 + (k + 0.5) * _STEP
    return np.hypot(ds, dz) * np.cos(np.radians(th - mid)) / math.cos(math.radians(_STEP / 2.0))


def outline(axle, r):
    """The corners (s, z) of the arch-shaped outline of radius r, front to
    rear over the top."""
    return [(S.S_AXLE[axle] + ds, _ARCH_ZC + dz) for ds, dz in S.arch_ring(CAR, 0, r)][::-1]


def outline_s(axle, r, z, rear):
    """s where the level z meets that outline, behind the axle or ahead of it."""
    pts = outline(axle, r)
    pts = pts[len(pts) // 2:] if rear else pts[:len(pts) // 2]
    for (s0, z0), (s1, z1) in zip(pts[:-1], pts[1:]):
        if min(z0, z1) <= z <= max(z0, z1) and z0 != z1:
            return s0 + (s1 - s0) * (z - z0) / (z1 - z0)
    raise ValueError("no outline at z %.3f" % z)


# the rear door's edge: down from the belt to the outline round the rear
# arch band, forward along it and down to the door's foot
_DOOR_PTS = [p for p in outline(1, _DOOR_R) if p[0] < DOOR_S[2] and p[1] > DOOR_FOOT]
_DOOR_TOP = max(z for _s, z in outline(1, _DOOR_R))
_DOOR_END = outline_s(1, _DOOR_R, DOOR_FOOT, False)
_DOOR_PTS = [(_DOOR_END, DOOR_FOOT)] + _DOOR_PTS + [(DOOR_S[2], _DOOR_TOP)]
_JR = S.CAP["rear"]["rows"]["S3"][1]              # the rear bumper's joint on the flank
_JF = 0.700                                       # the front bumper's joint at the arch band

_BELT = ("belt", -0.004)
_SEAL = (("belt", S.GB_LIFT - 0.016), ("belt", S.GB_LIFT + 0.010))   # the waist seal
_COWL = (1.16, 0.045, 0.70)         # the cowl: s on the centre line, its bow, over this half-width
# the side glass's head, station by station (the seal runs between them),
# and the third pane's rear edge
_HEAD = [(S.A_GT_TOP, S.A_GT_TOP_Z), (2.16, CAR.glass_top(2.16))] \
    + [(s, CAR.glass_top(s)) for s in S.PANES.values()] + [(S.D_HEAD, S.GT_Z)]
_D_FOOT = (S.D_FOOT, CAR.belt(S.D_FOOT) + S.GB_LIFT)
GATE_X = CAR.cap_x("rear", "S4", "GT")            # the tailgate's half-width: the lamps' cut
_Z1F = S.CAP["front"]["rows"]["S1"][0]            # the black lips' upper edges
_Z1R = S.CAP["rear"]["rows"]["S1"][0]
_Z3R = S.CAP["rear"]["rows"]["S3"][0]
_Z4R = S.CAP["rear"]["rows"]["S4"][0]


def arch_bands(P):
    """The arch bands' black: what the bands' own faces sample, and the far
    tiers' flat sides in their place. Flat and matt from two texels inside
    the bands' inner edge (their edge faces sample that line) to two texels
    past their outer edge, in place of the kit's round arch lip."""
    c, s, z = P.c, P.u, P.v
    for sa in S.S_AXLE:
        r = arch_r(s - sa, z - _ARCH_ZC)
        rc = np.hypot(s - sa, z - _ARCH_ZC)
        m = (r >= _BAND_IN) & (r < _BAND) & (z > CLAD_Z - 0.02)
        P.put(m, mid=M["lip"], height=0.0)
        # the round lip's roll, where it lies outside the band: flat paint
        flat = m | ((rc >= S.ARCH_R) & (rc < S.ARCH_R + 0.036) & (r >= _BAND))
        for ch in (c.shade, c.height):
            a = ch[P.sy, P.sx]
            a[flat] = 1.0 if ch is c.shade else 0.0
            ch[P.sy, P.sx] = a


def grille(P):
    """The box grille: a fine mesh of upright and level bars, dark grey
    over darkness, in a dark grey frame; no centre mark. The bars are one
    texel wide on the texel grid (five texels apart across, four up), so
    the mesh neither wavers nor beats."""
    x, z = P.u, P.v
    g = P.mid() == M["grille"]
    gin = car_atlas.eroded(g, 2.2)
    P.put(g, mid=M["rim_dark"], height=0.003)
    P.put(gin, mid=M["grille"], height=-0.006)
    ss = P.c.ss
    tx = max(abs(float(x[0, 1] - x[0, 0])), abs(float(x[1, 0] - x[0, 0]))) * ss
    tz = max(abs(float(z[0, 1] - z[0, 0])), abs(float(z[1, 0] - z[0, 0]))) * ss
    kx = np.floor((x - float(x.min())) / tx + 0.125)
    kz = np.floor((z - float(z.min())) / tz + 0.125)
    mesh = gin & ((np.mod(kx, 5) == 2) | (np.mod(kz, 4) == 1))
    P.put(mesh, mid=M["rim_dark"], height=0.002, shade=0.62)


def skid(z0, z1, half, slots):
    """A light skid panel on a bumper's black lip: a satin plate from the
    centre line to *half*, with dark slots."""
    def draw(P):
        x, z = P.u, P.v
        plate = car_atlas.rrect(x, z, -1.0, half, z0, z1, 0.014)
        P.put(plate, mid=M["chrome"], height=0.004, on=(M["lip"], M["intake"], M["rim_dark"]))
        for xs in slots:
            P.put(car_atlas.rrect(x, z, xs - 0.045, xs + 0.045, z0 + 0.018, z1 - 0.018, 0.008)
                  & plate, mid=M["lip"], height=-0.002)
    return draw


ART = {
    "side": [
        arch_bands,
        # door cut lines; the rear door's runs over the arch band
        ("line_u", DOOR_S[0], DOOR_FOOT, _BELT),
        ("line_u", DOOR_S[1], DOOR_FOOT, _BELT),
        ("line_u", DOOR_S[2], _DOOR_TOP - 0.004, _BELT),
    ] + [("seg", a, b, SEAM / 2.0) for a, b in zip(_DOOR_PTS[:-1], _DOOR_PTS[1:])] + [
        ("line_v", DOOR_FOOT, DOOR_S[0], _DOOR_END),
        # the bumper covers' joints: from the headlamp's tip down to the
        # front arch band, and level from the rear arch band to the tail
        ("seg", (CAR.cap_d("front", "S5") + 0.02, CAR.cap_ze("front", "S5") - 0.012),
         (outline_s(0, _BAND, _JF, False), _JF), SEAM / 2.0),
        ("line_v", _JR, outline_s(1, _BAND, _JR, True), S.L - 0.20),
        # handles, under the shoulder crease
        ("handle", 2.110, 2.300),
        ("handle", 3.080, 3.270),
        # the doors' lower break, pressed a little deeper than the mesh has it
        ("press", "S2", 1.44, 3.06, dict(above=DOOR_FOOT + 0.01)),
        # the door gaps carried up the pillars' black-outs
        ("line_u", DOOR_S[1], ("belt",), ("glass_top",),
         dict(w=0.009, mid="rim_dark", on=("pillar",))),
        ("line_u", DOOR_S[2], ("belt",), ("glass_top",),
         dict(w=0.009, mid="rim_dark", on=("pillar",))),
        # window surround: the waist seal on the strip under the glass (the
        # far tiers' pillars, which reach the belt, are black rubber under
        # it), black rubber along the glass's head from station to station
        # and down the third pane's leaning rear edge
        ("band", ("belt", -0.014), _SEAL[0], 1.25, S.D_FOOT + 0.01,
         dict(mid="seal", on=("pillar", "sail"))),
        ("band", _SEAL[0], _SEAL[1], 1.25, S.D_FOOT + 0.01,
         dict(mid="seal", add_h=0.002, on=("paint", "pillar", "sail"))),
    ] + [("seg", (a[0], a[1] + 0.006), (b[0], b[1] + 0.006), 0.011, dict(mid="seal"))
         for a, b in zip(_HEAD[:-1], _HEAD[1:])] + [
        ("seg", _D_FOOT, (S.D_HEAD, S.GT_Z + 0.006), 0.011, dict(mid="seal")),
        # fuel flap on the right rear quarter, behind the arch's crown
        ("ring", 3.93, 4.08, 0.850, 0.960, 0.02, 0.012, dict(only="side_r")),
    ],
    "top": [
        # the bonnet's shut lines: its front edge behind the leading edge,
        # over the grille and the lamps; each side line back along the
        # wing's top to the windscreen's base corner
        ("bonnet", 0.705, 0.705, ((0.60, 0.728), (0.92, 0.738), (1.10, 0.730)), _COWL),
        ("cowl", _COWL),
        # the wipers parked along the cowl
        ("seg", (1.142, 0.05), (1.180, 0.62), 0.007,
         dict(mid="seal", height=0.008, on=None, clip=(None, None, None, 0.64))),
        # the tailgate's hinge line across the roof
        ("line_u", 4.035, None, 0.60),
    ],
    "front": [
        ("band", None, ("row", "S1", 0.003), dict(mid="lip")),       # the black lip's edge
        grille,
        ("intake", dict(frame=2.2, pitch=0.040, phase=0.318, bar=0.009)),
        skid(0.240, 0.334, 0.42, (0.11, 0.30)),
        ("plate",),
        # no joint is drawn under the lamps: the bumper cover meets the
        # grille's foot and the lamps' feet, and its joint is the flank's,
        # from the headlamp's tip down to the arch band
        # the painted bumper's lower edge: a shadow line over the black
        ("band", _Z1F + 0.003, _Z1F + 0.012, dict(shade=0.80)),
    ],
    "rear": [
        ("band", None, ("row", "S1", 0.003), dict(mid="lip")),
        skid(0.282, 0.356, 0.44, (0.12, 0.32)),
        # the tailgate's shut lines: along the bumper's top, up to the
        # lamps' cut, and beside the glass from the lamps' heads
        ("line_v", _Z3R + 0.006, None, GATE_X),
        ("line_u", GATE_X, _Z3R + 0.006, _Z4R + 0.012),
        ("seg", (0.652, 1.128), (0.632, 1.470), SEAM / 2.0),
        # the handle: a dark recess over the plate
        ("rrect", -1.0, 0.24, 0.886, 0.914, 0.010, dict(mid="lip", height=-0.006, ao=0.6)),
        ("plate",),
        ("band", _Z1R + 0.003, _Z1R + 0.012, dict(shade=0.80)),
    ],
}

# The lamp pictures: two projectors behind clear lenses beside the daytime
# bar, the indicator a ribbed amber corner; at the rear the indicator's
# strip over the ribbed tail and brake lamp, a clear reverse lamp, and
# round the corner the barred tail lamp.
LENS_STYLE = {(7, "front"): "projector", (8, "front"): "projector", (9, "front"): "strip",
              (4, "front"): "indicator", (1, "rear"): "bars", (3, "rear"): "ribs",
              (4, "rear"): "indicator", (6, "rear"): "clear", (2, "rear"): "dots",
              (4, "mirror"): "plain"}
UNITS = {"front": (4, 7, 8, 9), "rear": (1, 3, 4, 6)}     # ids of one lamp unit (5 maps as 4)

if __name__ == "__main__":
    car_atlas.main(CAR, sys.modules[__name__], HERE, doc=__doc__)
