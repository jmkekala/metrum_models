# SPDX-License-Identifier: GPL-3.0-or-later

"""van_small_glazed: the atlas's artwork, as data for scripts/car_atlas.py.

    python3 van_small_atlas.py export

writes export/van_small_glazed_albedo_plain.png, _orm.png, _normal.png and
_emission.png, and glass_texels.png beside this file. The layout is
van_small_shape.py's and the painting car_atlas's: every body face of every
tier is rasterised into its projected island in its kind's material. This
file lists what is the van's own, drawn over that in each island's metres:
the shut lines of two front doors, two sliding doors with their tracks on
the rear quarters, a bonnet and a tailgate, the handles, the seals, the
cowl, the intake in the black bumper, the grille slot's mesh, the wheel's
six broad spokes, and which picture each lens takes.
"""

import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import van_small_shape as S  # noqa: E402
import car_atlas  # noqa: E402

SCRIPTS = S.SCRIPTS
CAR = S.CAR
ASSET = S.ASSET
VARIANTS = [("plain", True)]
DEFAULT_VARIANT = "plain"
# the wheel face: six broad spokes on a 15 inch rim, a plain hub under a
# large cap (no nuts showing); the pillars' black-outs gloss black, like the
# glass between them, so the panes read as one band
OPTS = dict(gb_s=(1.09, 4.10, 80),
            grow_exact=True,
            wheel=dict(roll=0.300, rib=0.262, bead=(0.205, 0.213), lip=0.193, wall=0.182,
                       window=(0.088, 0.172), spoke=(0.030, 0.050, 0.110), spokes=6,
                       hub=0.074, cap=0.040, nut=(0.050, 0.0, 0.0)),
            rough={"pillar": (0.10, 0.0)})

M = car_atlas.M
SEAM = car_atlas.SEAM
DOOR_FOOT = S.Z_MID["S1"] + 0.012   # the doors' lower edge, over the sill cover
# the doors' shut lines, s: the front door's front edge, the line between
# the front door and the sliding door, and the sliding door's rear edge
# above the arch (build.py's facts() states the doors from these)
DOOR_S = (1.33, 2.42, 3.38)
_ARCH_ZC = S.WHEEL_R + S.ARCH_DZ
_ARCH = (S.S_AXLE[1], _ARCH_ZC)                   # the rear arch's centre
_DOOR_R = S.ARCH_R + 0.035          # the sliding door's edge round the arch
_ARCH_Z = _ARCH[1] + math.sqrt(_DOOR_R ** 2 - (_ARCH[0] - DOOR_S[2]) ** 2)
_ARCH_S = _ARCH[0] - math.sqrt(_DOOR_R ** 2 - (DOOR_FOOT + 0.035 - _ARCH[1]) ** 2)
# the sliding doors' tracks: a dark channel along each rear quarter, under
# the belt, from the door's rear edge almost to the tail lamp
TRACK_Z, TRACK_S = 0.992, (DOOR_S[2] + 0.02, 4.150)
# the bumper covers' joints on the flanks, level
_JF, _JR = S.CAP["front"]["rows"]["S3"][1], S.CAP["rear"]["rows"]["S3"][1]
GATE_X = S.CAP["rear"]["inner"]["RE"]["S4"]       # the tailgate's half-width: the lamps' inner edge


def _arch_s(axle, z, sign):
    """s where the level z meets an arch's lip (the arch's crown above it)."""
    return S.S_AXLE[axle] + sign * math.sqrt(max(S.ARCH_R ** 2 - (z - _ARCH_ZC) ** 2, 0.0))


_BELT = ("belt", -0.004)
_SEAL = (("belt", S.GB_LIFT - 0.016), ("belt", S.GB_LIFT + 0.010))   # the waist seal
_COWL = (1.05, 0.045, 0.70)         # the cowl: s on the centre line, its bow, over this half-width
# the side glass's head, station by station (the seal runs between them),
# and the third pane's rear edge
_HEAD = [(S.A_GT_TOP, S.A_GT_TOP_Z), (2.12, CAR.glass_top(2.12))] \
    + [(s, CAR.glass_top(s)) for s in S.PANES.values()] + [(S.D_HEAD, S.GT_Z)]
_D_FOOT = (S.D_FOOT, CAR.belt(S.D_FOOT) + S.GB_LIFT)
_Z1F = S.CAP["front"]["rows"]["S1"][0]            # the black's upper edge at the nose


def grille(P):
    """The grille slot: a diamond mesh over darkness in a dark grey frame;
    no slats and no centre mark."""
    x, z = P.u, P.v
    g = P.mid() == M["grille"]
    gin = car_atlas.eroded(g, 2.0)
    P.put(g, mid=M["rim_dark"], height=0.003)
    P.put(gin, mid=M["grille"], height=-0.006)
    mesh = gin & ((np.mod(x + z, 0.044) < 0.011) | (np.mod(x - z, 0.044) < 0.011))
    P.put(mesh, mid=M["rim_dark"], height=0.002)


ART = {
    "side": [
        # door cut lines; the sliding door's rear edge follows the arch
        ("line_u", DOOR_S[0], DOOR_FOOT, _BELT),
        ("line_u", DOOR_S[1], DOOR_FOOT, _BELT),
        ("line_u", DOOR_S[2], _ARCH_Z - 0.004, _BELT),
        ("arc", _ARCH, _DOOR_R, dict(clip=(None, DOOR_S[2] + 0.005, DOOR_FOOT + 0.035,
                                           _ARCH_Z + 0.004))),
        ("line_u", _ARCH_S, DOOR_FOOT, DOOR_FOOT + 0.04),
        ("line_v", DOOR_FOOT, DOOR_S[0], _ARCH_S),
        # the sliding door's track on the rear quarter
        ("line_v", TRACK_Z, TRACK_S[0], TRACK_S[1], dict(w=0.022, depth=0.003, shade=0.06)),
        # the bumper covers' joints
        ("line_v", _JF, CAR.cap_d("front", "S3") - 0.01, _arch_s(0, _JF, -1)),
        ("line_v", _JR, _arch_s(1, _JR, 1), S.L - 0.165),
        # handles: the front door's at its rear edge, the sliding door's at
        # its front edge, side by side at the B-pillar
        ("handle", 2.175, 2.355, dict(drop=0.045)),
        ("handle", 2.485, 2.665, dict(drop=0.045)),
        # the doors' lower break, pressed a little deeper than the mesh has it
        ("press", "S2", 1.36, 3.22, dict(above=DOOR_FOOT + 0.01)),
        # the door gaps carried up the pillars' black-outs
        ("line_u", DOOR_S[1], ("belt",), ("glass_top",),
         dict(w=0.009, mid="rim_dark", on=("pillar",))),
        ("line_u", DOOR_S[2], ("belt",), ("glass_top",),
         dict(w=0.009, mid="rim_dark", on=("pillar",))),
        # window surround: the waist seal on the strip under the glass (the
        # far tiers' pillars, which reach the belt, are black rubber under
        # it: they are unpainted faces, and a light foot would show as a
        # speck under a dark paint), black rubber along the glass's head
        # from station to station and down the third pane's rear edge
        ("band", ("belt", -0.014), _SEAL[0], 1.14, S.D_FOOT + 0.01,
         dict(mid="seal", on=("pillar", "sail"))),
        ("band", _SEAL[0], _SEAL[1], 1.14, S.D_FOOT + 0.01,
         dict(mid="seal", add_h=0.002, on=("paint", "pillar", "sail"))),
    ] + [("seg", (a[0], a[1] + 0.006), (b[0], b[1] + 0.006), 0.011, dict(mid="seal"))
         for a, b in zip(_HEAD[:-1], _HEAD[1:])] + [
        ("seg", _D_FOOT, (S.D_HEAD, S.GT_Z + 0.006), 0.011, dict(mid="seal")),
        # fuel flap on the right rear quarter, behind the arch's crown
        ("ring", 3.87, 4.02, 0.790, 0.900, 0.02, 0.012, dict(only="side_r")),
    ],
    "top": [
        # the bonnet's shut lines: its front edge behind the leading edge,
        # over the grille and the lamps' inner halves; each side line back
        # along the wing's top to the windscreen's base corner
        ("bonnet", 0.700, 0.700, ((0.55, 0.722), (0.85, 0.732), (1.00, 0.724)), _COWL),
        ("cowl", _COWL),
        # the wipers parked along the cowl
        ("seg", (1.032, 0.05), (1.068, 0.60), 0.007,
         dict(mid="seal", height=0.008, on=None, clip=(None, None, None, 0.62))),
        # the roof's ditch inside each edge, and the tailgate's hinge line
        ("line_v", 0.610, 2.20, 4.06, dict(w=0.010, depth=0.002, shade=0.7)),
        ("line_u", 4.075, None, 0.61),
    ],
    "front": [
        ("band", None, ("row", "S1", 0.003), dict(mid="lip")),       # the black's edge
        grille,
        # one wide intake in the black bumper, a blanked recess either side
        ("rrect", -1.0, 0.50, 0.265, 0.430, 0.030, dict(mid="intake", on=None)),
        ("intake", dict(frame=2.2, pitch=0.042, phase=0.268, bar=0.009)),
        ("rrect", 0.585, 0.765, 0.300, 0.405, 0.030,
         dict(mid="rim_dark", height=-0.004, on=("lip",))),
        ("plate",),
        # the painted bumper's lower edge: a shadow line over the black
        ("band", _Z1F + 0.003, _Z1F + 0.012, dict(shade=0.80)),
    ],
    "rear": [
        ("band", None, ("row", "S1", 0.003), dict(mid="lip")),
        # the tailgate's shut lines beside the glass, up from the lamps'
        # heads; under the lamps its foot is the shelf's edge
        ("seg", (GATE_X + 0.014, 1.066), (0.618, 1.650), SEAM / 2.0),
        ("line_v", S.CAP["rear"]["rows"]["S3"][0] + 0.004, None, GATE_X),
        # the handle: a dark recess over the plate
        ("rrect", -1.0, 0.21, 0.918, 0.950, 0.010, dict(mid="lip", height=-0.006, ao=0.6)),
        ("plate",),
        # the bumper's step plate: a ribbed black insert on its top face
        ("rrect", -1.0, 0.52, 0.565, 0.597, 0.008, dict(mid="lip", height=0.002)),
    ],
}

# The lamp pictures: two plain reflectors behind clear lenses over the
# daytime strip, the indicator an amber bulb in the clear corner; at the
# rear the ribbed tail and brake lamp over a clear reverse lamp and the
# indicator's bulb, and the barred tail lamp round the corner.
LENS_STYLE = {(7, "front"): "reflector", (8, "front"): "reflector", (9, "front"): "strip",
              (4, "front"): "bulb", (1, "rear"): "bars", (3, "rear"): "ribs",
              (4, "rear"): "bulb", (6, "rear"): "clear", (2, "rear"): "dots",
              (4, "mirror"): "plain"}
UNITS = {"front": (4, 7, 8, 9), "rear": (1, 3, 4, 6)}     # ids of one lamp unit (5 maps as 4)

if __name__ == "__main__":
    car_atlas.main(CAR, sys.modules[__name__], HERE, doc=__doc__)
