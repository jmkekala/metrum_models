# SPDX-License-Identifier: GPL-3.0-or-later

"""sedan_compact: the atlas's artwork, as data for scripts/car_atlas.py.

    python3 sedan_atlas.py export

writes export/sedan_compact_albedo_plain.png, _orm.png, _normal.png and
_emission.png, and glass_texels.png beside this file. The layout is
sedan_shape.py's and the painting car_atlas's: every body face of every
tier is rasterised into its projected island in its kind's material. This
file lists what is the saloon's own, drawn over that in each island's
metres: the shut lines of four doors, a bonnet and a boot lid, the handles,
the seals, the cowl, the grille's bright frame and slats, the wheel's seven
spokes, and which picture each lens takes.
"""

import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import sedan_shape as S  # noqa: E402
import car_atlas  # noqa: E402

SCRIPTS = S.SCRIPTS
CAR = S.CAR
ASSET = S.ASSET
VARIANTS = [("plain", True)]
DEFAULT_VARIANT = "plain"
# the wheel face: seven spokes that widen toward a 16 inch rim, a plain hub
# under a small cap (no nuts showing)
OPTS = dict(gb_s=(1.14, 4.00, 80),
            wheel=dict(roll=0.300, rib=0.264, bead=(0.215, 0.223), lip=0.203, wall=0.192,
                       window=(0.074, 0.184), spoke=(0.017, 0.030, 0.110), spokes=7,
                       hub=0.066, cap=0.028, nut=(0.046, 0.0, 0.0)))

M = car_atlas.M
SEAM = car_atlas.SEAM
DOOR_FOOT = S.Z_MID["S1"] + 0.012   # the doors' lower edge, over the sill cover
# the doors' shut lines, s: the front door's front edge, the line between
# the doors, and the rear door's rear edge above the arch (build.py's
# facts() states the doors from these)
DOOR_S = (1.32, 2.43, 3.37)
_ARCH = (S.S_AXLE[1], S.WHEEL_R + S.ARCH_DZ)      # the rear arch's centre
_DOOR_R = 0.413                     # the rear door's edge round the arch
_ARCH_Z = _ARCH[1] + math.sqrt(_DOOR_R ** 2 - (_ARCH[0] - DOOR_S[2]) ** 2)
_ARCH_S = _ARCH[0] - math.sqrt(_DOOR_R ** 2 - (DOOR_FOOT + 0.035 - _ARCH[1]) ** 2)
# the bumper covers' joints on the flanks, level: from under the headlamp's
# tip to the front arch, and from the rear arch to the tail
_JF = CAR.cap_ze("front", "S5") - 0.020
_JR = 0.655


def _arch_s(axle, z, sign):
    return S.S_AXLE[axle] + sign * math.sqrt(S.ARCH_R ** 2 - (z - S.WHEEL_R - S.ARCH_DZ) ** 2)


_BELT = ("belt", -0.004)
_SEAL = (("belt", S.GB_LIFT - 0.016), ("belt", S.GB_LIFT + 0.010))   # the waist seal
_FRAME = ("glass_top", 0.012)
_COWL = (1.10, 0.045, 0.70)         # the cowl: s on the centre line, its bow, over this half-width
(_SF, _LIFT), _SLIVER_HEAD = S.SLIVER
_SLIVER_FOOT = (_SF, CAR.belt(_SF) + _LIFT)
_C2 = (3.385, CAR.glass_top(3.385))               # the sliver's front upper corner
# the rear door's glass has a straight head between the B- and the C-pillar,
# which the seal follows
_B2, _C1 = ((s, CAR.glass_top(s)) for s in (2.46, 3.315))
# the boot lid: its shut line's half-width on the deck, through the lamps
# and at the bumper's top (build.py's facts() states the lid from LID_X)
_Z3, _Z4, _Z5, _ZH = (S.CAP["rear"]["rows"][r][0] for r in ("S3", "S4", "S5", "SH"))
_RE = S.CAP["rear"]["inner"]["RE"]
LID_X = _RE["S3"]
_DECK = S.GLASS_FOOT[0] + 0.032     # the lid's front edge, behind the stop lamp's band


def grille(P):
    """The grille: plain dark slats over darkness inside a slim bright
    frame, whatever the cells' outline; no mesh and no centre mark."""
    z = P.v
    g = P.mid() == M["grille"]
    gin = car_atlas.eroded(g, 2.2)
    P.put(g, mid=M["chrome"], height=0.003)
    P.put(gin, mid=M["grille"], height=-0.006)
    P.put(gin & (np.mod(z - 0.6465, 0.029) < 0.012), mid=M["rim_dark"], height=0.002)


ART = {
    "side": [
        # door cut lines; the rear door's follows the arch
        ("line_u", DOOR_S[0], DOOR_FOOT, _BELT),
        ("line_u", DOOR_S[1], DOOR_FOOT, _BELT),
        ("line_u", DOOR_S[2], _ARCH_Z - 0.004, _BELT),
        ("arc", _ARCH, _DOOR_R, dict(clip=(None, DOOR_S[2] + 0.005, DOOR_FOOT + 0.035,
                                           _ARCH_Z + 0.004))),
        ("line_u", _ARCH_S, DOOR_FOOT, DOOR_FOOT + 0.04),
        ("line_v", DOOR_FOOT, DOOR_S[0], _ARCH_S),
        # the bumper covers' joints
        ("line_v", _JF, CAR.cap_d("front", "S5") - 0.01, _arch_s(0, _JF, -1)),
        ("line_v", _JR, _arch_s(1, _JR, 1), S.L - 0.29),
        # handles, under the shoulder crease
        ("handle", 2.045, 2.225),
        ("handle", 2.985, 3.165),
        # the doors' lower break, pressed a little deeper than the mesh has it
        ("press", "S3", 1.34, 3.05, dict(above=DOOR_FOOT + 0.01)),
        # the door gaps carried up the pillars' black-outs
        ("line_u", DOOR_S[1], ("belt",), _FRAME, dict(w=0.009, mid="rim_dark", on=("pillar",))),
        ("line_u", DOOR_S[2], ("belt",), _FRAME, dict(w=0.009, mid="rim_dark", on=("pillar",))),
        # window surround: the waist seal on the strip under the glass,
        # black rubber above the glass and round the sliver's rear end
        # (LOD1's pillars, which reach the belt, are painted over under it)
        ("band", ("belt", -0.014), _SEAL[0], 1.20, _SF + 0.01,
         dict(mid="paint", on=("pillar", "sail"))),
        ("band", _SEAL[0], _SEAL[1], 1.20, _SF + 0.01,
         dict(mid="seal", add_h=0.002, on=("paint", "pillar", "sail"))),
        ("band", ("glass_top", -0.01), ("glass_top", 0.012), S.A_GT_TOP - 0.02, _B2[0],
         dict(mid="seal")),
        ("seg", (_B2[0], _B2[1] + 0.005), (_C1[0], _C1[1] + 0.005), 0.016, dict(mid="seal")),
        ("seg", (_C1[0], _C1[1] + 0.005), (_C2[0], _C2[1] + 0.005), 0.016, dict(mid="seal")),
        ("seg", _C2, _SLIVER_HEAD, 0.011, dict(mid="seal")),
        ("seg", _SLIVER_FOOT, _SLIVER_HEAD, 0.011, dict(mid="seal")),
        # fuel flap on the right rear quarter, behind the arch's crown
        ("ring", 3.72, 3.87, 0.800, 0.910, 0.02, 0.012, dict(only="side_r")),
    ],
    "top": [
        # the bonnet's shut lines: its front edge behind the leading edge,
        # over the grille and the lamps' inner halves; each side line back
        # along the wing's top to the windscreen's base corner
        ("bonnet", 0.700, 0.700, ((0.60, 0.722), (0.88, 0.730), (1.02, 0.722)), _COWL),
        ("cowl", _COWL),
        # the wipers parked along the cowl
        ("seg", (1.082, 0.05), (1.114, 0.55), 0.007,
         dict(mid="seal", height=0.008, on=None, clip=(None, None, None, 0.56))),
        # the boot lid: its front edge across under the rear glass, and each
        # side line back along the deck to the lip
        ("line_u", _DECK, None, _RE["SH"] + SEAM / 2.0),
        ("line_v", _RE["SH"], _DECK, None),
        # the roof's ditch inside each edge
        ("line_v", 0.552, 2.05, 3.20, dict(w=0.008, depth=0.0015, shade=0.8)),
    ],
    "front": [
        ("band", None, 0.269, dict(mid="lip", on=None)),      # the lip, and under it
        grille,
        ("intake", dict(frame=2.2, pitch=0.046, phase=0.288, bar=0.009)),
        ("plate",),
        # the lip's upper edge: a lighter chamfer
        ("band", 0.251, 0.269, dict(mid="rim_dark", height=0.004, on=("lip",))),
    ],
    "rear": [
        ("band", None, 0.329, dict(mid="lip", on=None)),
        # the boot lid's cut lines: along the bumper's top, up to the lamps'
        # feet, and from their heads to the deck's side lines (the lamps
        # are cut in two on the same line); the bumper's joint outboard
        ("line_v", _Z3 + 0.006, None, LID_X),
        ("seg", (LID_X, _Z3 + 0.006), (_RE["S4"], _Z4 - 0.004), SEAM / 2.0),
        ("seg", (_RE["S5"], _Z5 + 0.004), (_RE["SH"], _ZH + 0.004), SEAM / 2.0),
        ("line_v", _Z3 - 0.008, LID_X, None),
        # over the plate, between the lamps: a slim garnish, the lid's
        # handle a dark recess under it
        ("rrect", -1.0, 0.30, 0.984, 1.006, 0.008, dict(mid="handle", height=0.005)),
        ("rrect", -1.0, 0.20, 0.974, 0.985, 0.005, dict(mid="lip", height=-0.006, ao=0.6)),
        ("plate",),
        # the bumper's black lower insert under the reflectors (faces of
        # their own), and its upper edge run on as the bumper's lower break
        ("rrect", -1.0, 0.62, 0.300, 0.392, 0.014, dict(mid="lip", height=-0.002)),
        ("line_v", 0.392, 0.62, 0.84),
    ],
}

# The lamp pictures: a reflector (high beam, inboard) and a projector (low
# beam) behind clear lenses under one daytime strip, the swept tip an amber
# indicator cell; at the rear, on the lid a clear reverse lamp beside a plain
# amber cell, on the wing the tail and brake lamp's light guide, and the
# barred tail lamp round the corner.
LENS_STYLE = {(7, "front"): "projector", (8, "front"): "reflector", (9, "front"): "strip",
              (4, "front"): "indicator", (1, "rear"): "bars", (3, "rear"): "guide",
              (4, "rear"): "indicator", (6, "rear"): "clear", (2, "rear"): "dots",
              (4, "mirror"): "plain"}
UNITS = {"front": (4, 7, 8, 9), "rear": (1, 3, 4, 6)}     # ids of one lamp unit (5 maps as 4)

if __name__ == "__main__":
    car_atlas.main(CAR, sys.modules[__name__], HERE, doc=__doc__)
