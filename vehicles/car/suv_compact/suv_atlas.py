# SPDX-License-Identifier: GPL-3.0-or-later

"""suv_compact: the atlas's artwork, as data for scripts/car_atlas.py.

    python3 suv_atlas.py export

writes export/suv_compact_albedo_plain.png, _orm.png, _normal.png and
_emission.png, and glass_texels.png beside this file. The layout is
suv_shape.py's and the painting car_atlas's: every body face of every tier
is rasterised into its projected island in its kind's material. This file
lists what is the SUV's own, drawn over that in each island's metres: the
arch bands' black, the shut lines, the handles, the seals, the bonnet and
the cowl, the slats of its grille, and which picture each lens takes.
"""

import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import suv_shape as S  # noqa: E402
import car_atlas  # noqa: E402

SCRIPTS = S.SCRIPTS
CAR = S.CAR
ASSET = S.ASSET
VARIANTS = [("plain", True)]
DEFAULT_VARIANT = "plain"
# the wheel face: five twin spokes (each spoke slotted down its middle) on
# a 17 inch rim; the pillars' black-outs gloss black, like the glass
# between them, so they do not turn grey under a low sun
OPTS = dict(gb_s=(1.16, 4.00, 80),
            grow_exact=True,
            wheel=dict(roll=0.320, rib=0.286, bead=(0.238, 0.246), lip=0.224, wall=0.212,
                       window=(0.080, 0.204), spoke=(0.030, 0.034, 0.124), spokes=5,
                       hub=0.068, cap=0.036, nut=(0.050, 0.0075, 0.064),
                       slot=(0.008, 0.100, 0.196)),
            rough={"pillar": (0.10, 0.0)})

M = car_atlas.M
SEAM = car_atlas.SEAM
CLAD_Z = S.Z_MID["S2"]              # the cladding's upper edge along the sills
DOOR_FOOT = CLAD_Z + 0.014          # the doors' lower edge, over the cladding
# the doors' shut lines, s: the front door's front edge, the line between
# the doors, and the rear door's rear edge above the arch (build.py's
# facts() states the doors from these)
DOOR_S = (1.33, 2.435, 3.42)
_ARCH_ZC = S.WHEEL_R + S.ARCH_DZ
_ARCH = (S.S_AXLE[1], _ARCH_ZC)                   # the rear arch's centre
_BAND = S.ARCH_BAND["r1"] + 0.004                 # the bands' black, to their chamfer's foot
_DOOR_R = _BAND + 0.022             # the rear door's edge round the arch band
_ARCH_Z = _ARCH[1] + math.sqrt(_DOOR_R ** 2 - (_ARCH[0] - DOOR_S[2]) ** 2)
_ARCH_S = _ARCH[0] - math.sqrt(_DOOR_R ** 2 - (DOOR_FOOT + 0.035 - _ARCH[1]) ** 2)
_DIV = (3.300, 3.276)               # the sliver's front edge: s at the belt and at the head
_JR = S.CAP["rear"]["rows"]["S3"][1]              # the rear bumper's joint on the flank


def _band_s(axle, z, sign):
    return S.S_AXLE[axle] + sign * math.sqrt(_BAND ** 2 - (z - _ARCH_ZC) ** 2)


_BELT = ("belt", -0.004)
_COWL = (1.12, 0.045, 0.70)         # the cowl: s on the centre line, its bow, over this half-width
_GT4 = CAR.cap_x("rear", "S4", "GT")                # the lamps' cut in two
GATE_X = 0.640                      # the tailgate's half-width at the bumper's top
_Z3 = S.CAP["rear"]["rows"]["S3"][0]
_Z4 = S.CAP["rear"]["rows"]["S4"][1] - 0.006      # the lamps' foot at the GT column


def arch_bands(P):
    """The arch bands' black: what the bands' own faces sample, and the far
    tiers' flat sides in their place. From just inside the arch's cut to the
    foot of the chamfer, flat and matt, over the kit's painted arch lip."""
    c, s, z = P.c, P.u, P.v
    for sa in S.S_AXLE:
        r = np.hypot(s - sa, z - _ARCH_ZC)
        m = (r >= S.ARCH_R - 0.012) & (r < _BAND) & (z > CLAD_Z - 0.02)
        P.put(m, mid=M["lip"], height=0.0)
        sh = c.shade[P.sy, P.sx]
        sh[m] = 1.0
        c.shade[P.sy, P.sx] = sh
        # the skin's shadowed edge under the chamfer
        P.put((r >= _BAND) & (r < _BAND + 0.008) & (z > CLAD_Z), shade=0.80, on=car_atlas.BODY)


def grille(P):
    """The grille's plain slats in a dark grey frame: no mesh and no centre
    mark."""
    z = P.v
    g = P.mid() == M["grille"]
    gin = car_atlas.eroded(g, 2.0)
    P.put(g, mid=M["rim_dark"], height=0.003)
    P.put(gin, mid=M["grille"], height=-0.006)
    P.put(gin & (np.mod(z - 0.783, 0.031) < 0.011), mid=M["rim_dark"], height=0.003)


ART = {
    "side": [
        arch_bands,
        # door cut lines; the rear door's follows the arch band, and above
        # the belt its frame runs up the sliver's front edge
        ("line_u", DOOR_S[0], DOOR_FOOT, _BELT),
        ("line_u", DOOR_S[1], DOOR_FOOT, _BELT),
        ("line_u", DOOR_S[2], _ARCH_Z - 0.004, _BELT),
        ("arc", _ARCH, _DOOR_R, dict(clip=(None, DOOR_S[2] + 0.005, DOOR_FOOT + 0.035,
                                           _ARCH_Z + 0.004))),
        ("line_u", _ARCH_S, DOOR_FOOT, DOOR_FOOT + 0.04),
        ("line_v", DOOR_FOOT, DOOR_S[0], _ARCH_S),
        ("line_v", _BELT, _DIV[0], DOOR_S[2]),
        # the bumper covers' joints: from the headlamp's tip down to the
        # front arch band, and level from the rear arch band to the tail
        ("seg", (CAR.cap_d("front", "S5") + 0.02, CAR.cap_ze("front", "S5") - 0.012),
         (_band_s(0, 0.700, -1), 0.700), SEAM / 2.0),
        ("line_v", _JR, _band_s(1, _JR, 1), 4.105),
        # handles, under the shoulder crease
        ("handle", 2.060, 2.245),
        ("handle", 3.010, 3.195),
        # the doors' lower break, pressed a little deeper than the mesh has it
        ("press", "S3", 1.36, 3.04, dict(above=DOOR_FOOT + 0.01)),
        # the door gap carried up the B-pillar's black-out
        ("line_u", DOOR_S[1], ("belt",), ("glass_top",),
         dict(w=0.009, mid="rim_dark", on=("pillar",))),
        # window surround: black rubber above the glass and down the
        # sliver's blunt rear end
        ("band", ("glass_top", -0.01), ("glass_top", 0.018), S.A_GT_TOP - 0.02, 3.565,
         dict(mid="seal")),
        ("seg", (3.580, 1.292), (3.558, 1.414), 0.010, dict(mid="seal")),
        # fuel flap on the right rear quarter, over the arch band
        ("ring", 3.70, 3.85, 0.880, 0.990, 0.02, 0.012, dict(only="side_r")),
    ],
    "top": [
        # the bonnet's shut lines: its front edge behind the leading edge,
        # over the grille and the lamps' inner halves; each side line back
        # along the wing's top to the windscreen's base corner
        ("bonnet", 0.700, 0.700, ((0.62, 0.726), (0.90, 0.736), (1.04, 0.726)), _COWL),
        ("cowl", _COWL),
        # the wipers parked along the cowl
        ("seg", (1.102, 0.05), (1.140, 0.64), 0.007,
         dict(mid="seal", height=0.008, on=None, clip=(None, None, None, 0.66))),
        # the waist seal at the glass's foot; the roof side's window surround
        ("band", ("gb", -0.010), ("gb", 0.008), 1.205, 3.585, dict(mid="seal", add_h=0.002)),
        ("band", S.GT_X - 0.016, S.GT_X + 0.003, S.A_GT_TOP - 0.02, 3.565, dict(mid="seal")),
        # the tailgate's hinge line across the roof, ahead of the spoiler
        ("line_u", 3.760, None, 0.580),
    ],
    "front": [
        ("band", None, ("row", "S2", 0.003), dict(mid="lip")),       # the black foot's edge
        grille,
        # the plate stands on the intake: black round it
        ("rrect", -1.0, S.PLATE_W / 2.0 + 0.02, S.CAP["front"]["rows"]["S2"][0] + 0.002,
         S.CAP["front"]["rows"]["S3"][0] - 0.002, 0.003, dict(mid="intake")),
        ("intake",),
        ("plate",),
    ],
    "rear": [
        ("band", None, ("row", "S2", 0.003), dict(mid="lip")),
        # the tailgate's cut lines: along the bumper's top and up to the
        # lamps' feet, where the lamps are cut in two under the glass's
        # corners; the bumper's joint outboard of it
        ("line_v", _Z3 + 0.006, None, GATE_X),
        ("seg", (GATE_X, _Z3 + 0.006), (_GT4, _Z4 - 0.004), SEAM / 2.0),
        ("line_v", _Z3 - 0.008, GATE_X, None),
        # the handle: a dark recess over the plate
        ("rrect", -1.0, 0.25, 0.916, 0.948, 0.010, dict(mid="lip", height=-0.006, ao=0.6)),
        ("plate",),
    ],
}

# The lamp pictures: a reflector under the daytime strip and a projector
# behind clear lenses, the indicator a ribbed amber tip; at the rear, on the
# tailgate and the quarter the barred tail and brake lamp over a clear
# reverse lamp and the amber indicator, and round the corner the ribbed
# tail lamp.
LENS_STYLE = {(7, "front"): "projector", (8, "front"): "reflector", (9, "front"): "strip",
              (4, "front"): "ribs", (1, "rear"): "ribs", (3, "rear"): "bars",
              (4, "rear"): "indicator", (6, "rear"): "clear", (2, "rear"): "dots",
              (4, "mirror"): "plain"}
UNITS = {"front": (4, 7, 8, 9), "rear": (1, 3, 4, 6)}     # ids of one lamp unit (5 maps as 4)

if __name__ == "__main__":
    car_atlas.main(CAR, sys.modules[__name__], HERE, doc=__doc__)
