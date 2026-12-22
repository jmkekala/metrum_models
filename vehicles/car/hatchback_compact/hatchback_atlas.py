# SPDX-License-Identifier: GPL-3.0-or-later

"""hatchback_compact: the atlas's artwork, as data for scripts/car_atlas.py.

    python3 hatchback_atlas.py export

writes export/hatchback_compact_albedo_plain.png, _orm.png, _normal.png and
_emission.png, and glass_texels.png beside this file. The layout is
hatchback_shape.py's and the painting car_atlas's: every body face of every
tier is rasterised into its projected island in its kind's material. This
file lists what is the hatchback's own, drawn over that in each island's
metres: the shut lines, the handles, the seals, the bonnet and the cowl,
the mesh of its grille and intake, and which picture each lens takes.
"""

import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import hatchback_shape as S  # noqa: E402
import car_atlas  # noqa: E402

SCRIPTS = S.SCRIPTS
CAR = S.CAR
ASSET = S.ASSET
VARIANTS = [("plain", True)]
DEFAULT_VARIANT = "plain"
# the pillars' black-outs gloss black, like the glass; the grown trim and
# glass outlines filled whole
OPTS = dict(gb_s=(1.12, 3.90, 80), grow_exact=True, rough={"pillar": (0.10, 0.0)})

M = car_atlas.M
SEAM = car_atlas.SEAM
DOOR_FOOT = S.Z_MID["S1"] + 0.012   # the doors' lower edge, over the sill cover
# the doors' shut lines, s: the front door's front edge, the line between
# the doors, and the rear door's rear edge above the arch (build.py's
# facts() states the doors from these)
DOOR_S = (1.30, 2.42, 3.335)
_ARCH = (S.S_AXLE[1], S.WHEEL_R + S.ARCH_DZ)      # the rear arch's centre
_DOOR_R = 0.405                     # the rear door's edge round the arch
_ARCH_Z = _ARCH[1] + math.sqrt(_DOOR_R ** 2 - (_ARCH[0] - DOOR_S[2]) ** 2)
_ARCH_S = _ARCH[0] - math.sqrt(_DOOR_R ** 2 - (DOOR_FOOT + 0.035 - _ARCH[1]) ** 2)
# the bumper covers' joints on the flanks, level: from under the headlamp's
# tip to the front arch, and from the rear arch to the tail
_JF = CAR.cap_ze("front", "S5") - 0.020
_JR = S.CAP["rear"]["rows"]["S3"][0] - 0.008      # the height of the same joint across the tail


def _arch_s(axle, z, sign):
    return S.S_AXLE[axle] + sign * math.sqrt(S.ARCH_R ** 2 - (z - S.WHEEL_R - S.ARCH_DZ) ** 2)


_BELT = ("belt", -0.004)
_FRAME = ("glass_top", 0.034)
_COWL = (1.08, 0.045, 0.70)         # the cowl: s on the centre line, its bow, over this half-width
_REH = CAR.cap_x("rear", "SH", "RE")                 # the rear glass's lower corner
_GT4, _GT5 = (CAR.cap_x("rear", r, "GT") for r in ("S4", "S5"))   # the lamps' cut in two
GATE_X = 0.655                      # the tailgate's half-width at the bumper's top
_Z3, _Z4, _Z5, _ZH = (S.CAP["rear"]["rows"][r][0] for r in ("S3", "S4", "S5", "SH"))


# the side glass's head as the mesh has it: straight from station to
# station, from the A-pillar's top to the third pane's rear edge; the seal
# follows it
_ST = dict(CAR.key_stations())
_HEAD = [_ST[n]["GT"][1:] for n in ("HD", "B1", "B2", "C1", "C2", "D1")]
_HEAD_X = [_ST[n]["GT"][:2] for n in ("HD", "B1", "B2", "C1", "C2", "D1")]    # (x, s), for the top


def mesh(P, kind, frame, cell):
    """A honeycomb mesh over darkness in the cells of *kind*, inside a dark
    grey frame *frame* texels wide all round (the slanted ends too, so no
    hole is cut by an edge): rows of round holes *cell* apart, each row
    half a cell along from the last. No slats, no bars and no centre mark."""
    from scipy import ndimage
    import atlas
    x, z = P.u, P.v
    g = P.mid() == M[kind]
    gin = ndimage.binary_erosion(g, iterations=max(1, int(round(frame * atlas.SS))))
    pitch = cell * 0.866
    row = np.floor(z / pitch)
    odd = 0.5 * np.mod(row, 2.0)
    cx = (np.floor(x / cell - odd) + 0.5 + odd) * cell
    hole = np.hypot(x - cx, z - (row + 0.5) * pitch) < 0.37 * cell
    P.put(g, mid=M["rim_dark"], height=0.001)
    P.put(gin & hole, mid=M[kind], height=-0.002)


def grille(P):
    """The grille between the lamps: mesh from post to post."""
    mesh(P, "grille", 1.5, 0.036)


def intake(P):
    """The low intake: the same mesh."""
    mesh(P, "intake", 1.8, 0.036)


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
        ("line_v", _JR, _arch_s(1, _JR, 1), None),      # round the corner, whose outer cells map here
        # handles, under the shoulder crease
        ("handle", 2.035, 2.215),
        ("handle", 2.945, 3.125),
        # the doors' lower break, pressed a little deeper than the mesh has it
        ("press", "S3", 1.32, 3.02, dict(above=DOOR_FOOT + 0.01)),
        # the doors' frames: the shut line to the roof above the window seal,
        # and the door gaps carried up the pillars' black-outs
        ("line_v", _FRAME, S.A_GT_TOP + 0.04, DOOR_S[2] + 0.01, dict(w=0.010, depth=0.003)),
        ("line_u", DOOR_S[1], ("belt",), _FRAME, dict(w=0.009, mid="rim_dark", on=("pillar",))),
        ("line_u", DOOR_S[2], ("belt",), _FRAME, dict(w=0.009, mid="rim_dark", on=("pillar",))),
        # window surround: black rubber along the glass's head from station
        # to station, and down the third pane's rear edge
    ] + [("seg", (a[0], a[1] + 0.003), (b[0], b[1] + 0.003), 0.015, dict(mid="seal"))
         for a, b in zip(_HEAD[:-1], _HEAD[1:])] + [
        ("seg", (3.662, 1.052), (3.602, 1.318), 0.010, dict(mid="seal")),
        # fuel flap on the right rear quarter
        ("ring", 3.63, 3.78, 0.815, 0.925, 0.02, 0.012, dict(only="side_r")),
    ],
    "top": [
        # the bonnet's shut lines: its front edge behind the leading edge,
        # over the grille and the lamps' inner halves; each side line back
        # along the wing's top to the windscreen's base corner
        ("bonnet", 0.700, 0.700, ((0.60, 0.722), (0.86, 0.730), (1.00, 0.722)), _COWL),
        ("cowl", _COWL),
        # the wipers parked along the cowl
        ("seg", (1.062, 0.05), (1.100, 0.64), 0.007,
         dict(mid="seal", height=0.008, on=None, clip=(None, None, None, 0.66))),
        # the waist seal at the glass's foot; the roof side's window surround
        ("band", ("gb", -0.010), ("gb", 0.008), 1.165, 3.672, dict(mid="seal", add_h=0.002)),
    ] + [("seg", (a[1], a[0] - 0.007), (b[1], b[0] - 0.007), 0.010, dict(mid="seal"))
         for a, b in zip(_HEAD_X[:-1], _HEAD_X[1:])] + [
        # the tailgate's hinge line across the roof, ahead of the spoiler
        ("line_u", 3.715, None, 0.585),
        # the roof's ditch inside each edge
        ("line_v", 0.560, 2.02, 3.70, dict(w=0.008, depth=0.0015, shade=0.8)),
    ],
    "front": [
        ("band", None, 0.279, dict(mid="lip", on=None)),      # the lip, and under it
        grille,
        intake,
        ("plate",),
        # the lip's upper edge: a lighter chamfer
        ("band", 0.261, 0.279, dict(mid="rim_dark", height=0.004, on=("lip",))),
    ],
    "rear": [
        ("band", None, 0.329, dict(mid="lip", on=None)),
        # the tailgate's cut lines: along the bumper's top, up to the lamps'
        # feet (where the lamps are cut in two), and from their heads in to
        # the glass's lower corners; the bumper's joint outboard of it
        ("line_v", _Z3 + 0.006, None, GATE_X),
        ("seg", (GATE_X, _Z3 + 0.006), (_GT4, _Z4 - 0.004), SEAM / 2.0),
        ("seg", (_GT5, _Z5 + 0.006), (_REH, _ZH + 0.004), SEAM / 2.0),
        ("line_v", _Z3 - 0.008, GATE_X, None),
        # the handle: a dark recess under a slim garnish, between the lamps
        ("rrect", -1.0, 0.22, 0.812, 0.832, 0.008, dict(mid="lip", height=-0.006, ao=0.6)),
        ("rrect", -1.0, 0.31, 0.832, 0.852, 0.008, dict(mid="handle", height=0.005)),
        ("plate",),
        # the bumper's black lower insert under the reflectors (faces of
        # their own), its ends rounded
        ("rrect", -1.0, 0.62, 0.300, 0.392, 0.040, dict(mid="lip", height=-0.002)),
    ],
}

# The lamp pictures: a projector and a reflector behind clear lenses over one
# ribbed amber indicator strip, the daytime lamp a light guide in the clear
# swept tip; at the
# rear, on the tailgate a clear reverse lamp under a ribbed fog lamp, on the
# quarter a ribbed amber cell under the barred tail and brake lamp, and the
# tail lamp's light guide round the corner.
LENS_STYLE = {(7, "front"): "projector", (8, "front"): "reflector", (9, "front"): "strip",
              (4, "front"): "indicator", (1, "rear"): "guide", (3, "rear"): "bars",
              (4, "rear"): "ribs", (6, "rear"): "clear", (11, "rear"): "ribs",
              (2, "rear"): "dots", (4, "mirror"): "plain"}
UNITS = {"front": (4, 7, 8, 9), "rear": (1, 3, 4, 6, 11)}     # ids of one lamp unit (5 maps as 4)

if __name__ == "__main__":
    car_atlas.main(CAR, sys.modules[__name__], HERE, doc=__doc__)
