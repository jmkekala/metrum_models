# SPDX-License-Identifier: GPL-3.0-or-later

"""estate_compact: the atlas's artwork, as data for scripts/car_atlas.py.

    python3 estate_atlas.py export

writes export/estate_compact_albedo_plain.png, _orm.png, _normal.png and
_emission.png, and glass_texels.png beside this file. The layout is
estate_shape.py's and the painting car_atlas's: every body face of every
tier is rasterised into its projected island in its kind's material, so
the atlas and the mesh cannot drift apart. This file lists what is the
estate's own, drawn over that in each island's metres: the shut lines, the
handles, the mouldings and seals, the bonnet and the cowl, and which
picture each lamp's lens takes.
"""

import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import estate_shape as S  # noqa: E402
import car_atlas  # noqa: E402

SCRIPTS = S.SCRIPTS
CAR = S.CAR
ASSET = S.ASSET
VARIANTS = [("plain", True)]
DEFAULT_VARIANT = "plain"

# the B- and C-pillars' black-outs are gloss black tape, as dark and as
# glossy as the glass beside them, not a satin that shines light grey
OPTS = dict(rough={"pillar": (0.10, 0.0)})

SEAM = car_atlas.SEAM
DOOR_FOOT = S.Z_MID["S1"] + 0.012   # the doors' lower edge, over the sill cover
# the doors' shut lines, s: the front door's front edge, the line between
# the doors, and the rear door's rear edge above the arch (build.py's
# facts() states the doors from these)
DOOR_S = (1.305, 2.44, 3.20)
STRIP_Z = (0.462, 0.500)        # the side mouldings and the bumpers' rub strips
STRIP_FRONT_S, STRIP_REAR_S = 0.47, 3.90      # where the strips end short of the arches
STRIP_X = 0.50                  # and where they start on the bumpers' faces
# the front bumper cover's joint on the wing: s from under the headlamp's
# tip to the arch's edge, and its height
_JZ = CAR.cap_ze("front", "S5") - 0.020
BUMPER_JOINT = (CAR.cap_d("front", "S5") - 0.01,
                S.S_AXLE[0] - math.sqrt(S.ARCH_R ** 2 - (_JZ - S.WHEEL_R - S.ARCH_DZ) ** 2), _JZ)
_BELT = ("belt", -0.004)        # a shut line's head, just under the belt
_FRAME = ("glass_top", 0.034)   # the door frames' top, over the window seal
_STRIP = dict(mid="lip", height=0.005)
_COWL = (1.27, 0.045, 0.70)     # the cowl: s on the centre line, its bow, over this half-width
# the rear cap's cluster columns and rows: the tailgate's cut lines follow them
_RE4, _RE5, _REH = (CAR.cap_x("rear", r, "RE") for r in ("S4", "S5", "SH"))
_Z4, _Z5, _ZH = (S.CAP["rear"]["rows"][r][0] for r in ("S4", "S5", "SH"))

ART = {
    "side": [
        # door cut lines; the rear door's follows the arch
        ("line_u", DOOR_S[0], DOOR_FOOT, _BELT),
        ("line_u", DOOR_S[1], DOOR_FOOT, _BELT),
        ("line_u", DOOR_S[2], 0.585, _BELT),
        ("arc", (3.51, 0.335), 0.40, dict(clip=(None, 3.205, DOOR_FOOT + 0.035, 0.59))),
        ("line_u", 3.11, DOOR_FOOT, DOOR_FOOT + 0.04),
        ("line_v", DOOR_FOOT, 1.305, 3.11),
        # bumper breaks: the front cover's joint, level from under the lamp's
        # swept tip back to the arch (along the texel rows, so it stays crisp)
        ("line_v", BUMPER_JOINT[2], BUMPER_JOINT[0], BUMPER_JOINT[1]),
        ("line_v", 0.63, 3.70, 4.45),
        # the tailgate's edge
        ("line_u", 4.115, 0.995, _BELT),
        # handles: each a grip across a scallop dished into the door, just
        # under the shoulder crease
        ("handle", 2.040, 2.220),
        ("handle", 3.000, 3.170),
        # the doors' lower break, pressed a little deeper than the mesh has
        # it: below the line the skin sits 4 mm in, over a 3 cm turn; it
        # fades out at the doors' ends, short of the arches
        ("press", "S3", 1.32, 3.08, dict(above=DOOR_FOOT + 0.01)),
        # the doors' frames: the shut line to the roof above the window seal,
        # and the door gaps carried up the B- and C-pillars' black-outs
        ("line_v", _FRAME, S.A_GT_TOP + 0.04, 3.215, dict(w=0.010, depth=0.003)),
        ("line_u", 2.44, ("belt",), _FRAME, dict(w=0.009, mid="rim_dark", on=("pillar",))),
        ("line_u", 3.205, ("belt",), _FRAME, dict(w=0.009, mid="rim_dark", on=("pillar",))),
        # side moulding along the doors, and the bumpers' rub strips at its
        # height: one dark line round the car, broken by the arches
        ("rrect", 1.37, 3.08, STRIP_Z[0], STRIP_Z[1], 0.018,
         dict(mid="lip", height=0.006, on=("paint", "gap"))),
        ("rrect", -1.0, STRIP_FRONT_S, STRIP_Z[0], STRIP_Z[1], 0.015, _STRIP),
        ("rrect", STRIP_REAR_S, 6.0, STRIP_Z[0], STRIP_Z[1], 0.015, _STRIP),
        # (the door's painted skin runs up to the glass; the waist seal is on
        # the shoulder, in the top island; the flank's character line is the
        # mesh's own crease, row S5)
        # window surround: black rubber above the glass and up the D-pillar
        ("band", ("glass_top", -0.01), ("glass_top", 0.018), S.A_GT_TOP - 0.02, 3.875,
         dict(mid="seal")),
        ("seg", (3.88, 1.075), (3.865, 1.335), 0.010, dict(mid="seal")),
        # fuel flap on the right rear quarter
        ("ring", 3.73, 3.89, 0.83, 0.94, 0.02, 0.012, dict(only="side_r")),
    ],
    "top": [
        # bonnet shut lines. The bonnet spans nearly the car's width: its front
        # edge runs just behind the leading edge, over the grille and along the
        # lamps' tops to the middle of the low beam; from there each side line
        # runs back along the wing's top, nearly parallel to the car's length
        # (about 0.09-0.10 inboard of the wing's crest), and curves in over the
        # last 0.15 to the windscreen's base corner just inboard of the
        # A-pillar's foot, where it meets the bonnet's rear edge. Only a narrow
        # strip of wing shows outboard of it.
        ("bonnet", 0.705, 0.705, ((0.90, 0.722), (1.10, 0.730), (1.20, 0.723)), _COWL),
        ("cowl", _COWL),
        # wipers parked along the cowl: arm and blade
        ("seg", (1.252, 0.05), (1.29, 0.64), 0.007,
         dict(mid="seal", height=0.008, on=None, clip=(None, None, None, 0.66))),
        # the waist seal at the glass foot: 18 mm of rubber on the painted
        # shoulder; the roof side's window surround
        ("band", ("gb", -0.010), ("gb", 0.008), 1.335, 3.89, dict(mid="seal", add_h=0.002)),
        ("band", 0.668, 0.686, S.A_GT_TOP - 0.02, 3.875, dict(mid="seal")),
        # the tailgate's hinge line across the roof end
        ("line_u", 3.965, None, 0.60),
        # the roof's drip channel either side of the rails
        ("line_v", 0.632, 2.1, 3.9, dict(w=0.008, depth=0.0015, shade=0.8)),
    ],
    "front": [
        ("band", None, 0.274, dict(mid="lip", on=None)),      # the lip, and under it
        ("grille",),
        # (the fog lamps' pods beside the intake are faces of their own kind,
        # and the lamps faces on their own patch, R_FOGLAMP)
        ("intake",),
        ("plate",),
        # the lip's upper edge: a lighter chamfer, the break between bumper and splitter
        ("band", 0.256, 0.274, dict(mid="rim_dark", height=0.004, on=("lip",))),
        # the bumper's rub strips on its corners, at the side mouldings' height
        ("rrect", STRIP_X, 2.0, STRIP_Z[0], STRIP_Z[1], 0.015, _STRIP),
    ],
    "rear": [
        ("band", None, 0.334, dict(mid="lip", on=None)),
        # the tailgate's cut lines: along the bumper, up beside the clusters'
        # inner edges (the clusters sit on the quarters) and on to the glass's
        # lower corners; the bumper's joint to the quarter outboard of it
        ("line_u", _RE4, 0.64, _Z4 - 0.004),
        ("seg", (_RE5, _Z5 + 0.012), (_REH, _ZH + 0.004), SEAM / 2.0),
        ("line_v", 0.642, None, _RE4),
        ("line_v", 0.628, _RE4, None),
        # the handle: a dark recess under a raised garnish, above the plate
        ("rrect", -1.0, 0.24, 0.790, 0.812, 0.008, dict(mid="lip", height=-0.006, ao=0.6)),
        ("rrect", -1.0, 0.30, 0.812, 0.838, 0.008, dict(mid="handle", height=0.006)),
        ("plate",),
        # the clusters' housing edge on the body: inner edge, top and foot
        ("seg", (_RE4, _Z4), (_RE5, _Z5), 0.006, dict(mid="seal")),
        ("band", ("row", "S5"), ("row", "S5", 0.010), _RE5 - 0.004, None, dict(mid="seal")),
        ("band", ("row", "S4", -0.010), ("row", "S4"), _RE4 - 0.004, None, dict(mid="seal")),
        # (the right-hand red reflector mirroring the fog lamp is its own face)
        # the bumper's rub strips on its corners, and its lower diffuser line
        ("rrect", 0.60, 2.0, STRIP_Z[0], STRIP_Z[1], 0.015, _STRIP),
        ("line_v", 0.345, None, 0.8),
    ],
}

# The lamp pictures: pale lenses with soft reflector shading, the amber end
# cell, ribbed red clusters.
LENS_STYLE = {(7, "front"): "projector", (8, "front"): "reflector", (9, "front"): "strip",
              (4, "front"): "indicator", (1, "rear"): "bars", (3, "rear"): "guide",
              (4, "rear"): "ribs", (6, "rear"): "clear", (2, "rear"): "dots",
              (11, "rear"): "ribs", (4, "mirror"): "plain"}
UNITS = {"front": (4, 7, 8, 9), "rear": (1, 3, 4, 6)}     # ids of one lamp unit (5 maps as 4)

if __name__ == "__main__":
    car_atlas.main(CAR, sys.modules[__name__], HERE, doc=__doc__)
