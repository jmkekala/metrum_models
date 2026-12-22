# SPDX-License-Identifier: GPL-3.0-or-later

"""hatchback_small: the atlas's artwork, as data for scripts/car_atlas.py.

    python3 small_atlas.py export

writes export/hatchback_small_albedo_plain.png, _orm.png, _normal.png and
_emission.png, and glass_texels.png beside this file. The layout is
small_shape.py's and the painting car_atlas's: every body face of every
tier is rasterised into its projected island in its kind's material. This
file lists what is the small hatchback's own, drawn over that in each
island's metres: the shut lines, the handles, the seals, the bonnet and the
cowl, the mesh of its mouth, its wheel, and which
picture each lens takes.
"""

import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import small_shape as S  # noqa: E402
import car_atlas  # noqa: E402

SCRIPTS = S.SCRIPTS
CAR = S.CAR
ASSET = S.ASSET
VARIANTS = [("plain", True)]
DEFAULT_VARIANT = "plain"
# a seven-spoke wheel on a small rim, its nuts under the centre cap; the
# pillars' black-outs gloss black, like the glass; the grown trim and glass
# outlines filled whole
OPTS = dict(gb_s=(1.04, 3.62, 80), row_x=(0.0, 0.865, 40),
            grow_exact=True,
            rough={"pillar": (0.10, 0.0)},
            side_rim=(0.215, 0.045),
            wheel=dict(roll=0.281, rib=0.248, bead=(0.205, 0.213), lip=0.192, wall=0.181,
                       window=(0.066, 0.174), spoke=(0.013, 0.027, 0.108), spokes=7,
                       hub=0.054, cap=0.037, nut=(0.040, 0.005, 0.0)))

M = car_atlas.M
SEAM = car_atlas.SEAM
DOOR_FOOT = S.Z_MID["S1"] + 0.012   # the doors' lower edge, over the sill cover
# the doors' shut lines, s: the front door's front edge, the line between
# the doors, and the rear door's rear edge above the arch, nearly over the
# wheel's centre (build.py's facts() states the doors from these)
DOOR_S = (1.24, 2.28, 3.36)
_ARCH = (S.S_AXLE[1], S.WHEEL_R + S.ARCH_DZ)      # the rear arch's centre
_DOOR_R = S.ARCH_R + 0.035          # the rear door's edge round the arch
_ARCH_Z = _ARCH[1] + math.sqrt(_DOOR_R ** 2 - (_ARCH[0] - DOOR_S[2]) ** 2)
_ARCH_S = _ARCH[0] - math.sqrt(_DOOR_R ** 2 - (DOOR_FOOT + 0.035 - _ARCH[1]) ** 2)
# the bumper covers' joints on the flanks, level: from the front corner
# under the headlamp to the front arch, and from the rear arch to the tail
_JF = 0.615
_JR = S.CAP["rear"]["rows"]["S3"][0] - 0.008      # the height of the same joint across the tail


def _arch_s(axle, z, sign):
    return S.S_AXLE[axle] + sign * math.sqrt(S.ARCH_R ** 2 - (z - S.WHEEL_R - S.ARCH_DZ) ** 2)


_BELT = ("belt", -0.004)
_FRAME = ("glass_top", 0.034)
_COWL = (1.00, 0.045, 0.68)         # the cowl: s on the centre line, its bow, over this half-width
# the side glass's head along the mesh's own stations: (s, z) for the side,
# (x, s) for the top. The head seal is drawn on the glass's own faces, just
# under the edge: the roof's edge over it is seen edge-on by the side island
_ST = dict(CAR.key_stations())
_HEAD = [_ST[n]["GT"][1:] for n in ("HD", "H1", "B1", "B2", "C1")]
_HEAD_X = [_ST[n]["GT"][:2] for n in ("HD", "H1", "B1", "B2", "C1")]
_PANE = S.PANE_END                  # the rear door glass's rear edge: s at its foot and head
_REH = CAR.cap_x("rear", "SH", "RE")                 # the rear glass's lower corner
_GT4, _GT5 = (CAR.cap_x("rear", r, "GT") for r in ("S4", "S5"))   # the lamps' inner edges
GATE_X = 0.640                      # the tailgate's half-width at the bumper's top
_Z3, _Z4, _Z5, _ZH = (S.CAP["rear"]["rows"][r][0] for r in ("S3", "S4", "S5", "SH"))
_F3, _F4 = (S.CAP["front"]["rows"][r][0] for r in ("S3", "S4"))


def mouth(P):
    """The mouth's mesh: a dark grey frame round a diagonal lattice over
    darkness. No slats and no centre mark."""
    x, z = P.u, P.v
    g = P.mid() == M["intake"]
    gin = car_atlas.eroded(g, 2.2)
    P.put(g, mid=M["rim_dark"], height=0.004)
    P.put(gin, mid=M["intake"], height=-0.006)
    pitch, bar = 0.044, 0.010
    mesh = gin & ((np.mod(x + z, pitch) < bar) | (np.mod(x - z, pitch) < bar))
    P.put(mesh, mid=M["rim_dark"], height=-0.002)


def upper_grille(P):
    """The upper grille: a slim slot of upright fins over darkness in a
    dark grey rim. Fins two texels wide every five, one centred on the
    centre line and no wider than the rest: no slats, no lattice and no
    centre mark."""
    x, z = P.u, P.v
    g = P.mid() == M["grille"]
    gin = car_atlas.eroded(g, 1.5)
    t = 1.0 / S.PPM
    P.put(g, mid=M["rim_dark"], height=0.003)
    P.put(gin, mid=M["grille"], height=-0.006)
    P.put(gin & (np.mod(x + t, 5.0 * t) < 2.0 * t), mid=M["rim_dark"], height=0.002)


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
        ("handle", 1.895, 2.075),
        ("handle", 2.985, 3.165),
        # the doors' lower break, pressed a little deeper than the mesh has it
        ("press", "S3", 1.26, 2.92, dict(above=DOOR_FOOT + 0.01)),
        # the doors' frames: the shut line to the roof above the window seal,
        # down the C-pillar behind the glass's rear edge to the belt, and the
        # door gap carried up the B-pillar's black-out
        # (no frame line over the glass: the side island sees the roof's edge
        # there edge-on, and a line on it breaks into steps)
        ("seg", (_PANE[1] + 0.045, 1.372), (DOOR_S[2], 1.060), SEAM / 2.0),
        ("line_u", DOOR_S[1], ("belt",), _FRAME, dict(w=0.009, mid="rim_dark", on=("pillar",))),
        # window surround: black rubber above the glass and down the rear
        # door glass's rear edge
    ] + [("seg", (a[0], a[1] - 0.007), (b[0], b[1] - 0.007), 0.014,
          dict(mid="seal", on=("glass", "glass_dark")))
         for a, b in zip(_HEAD[:-1], _HEAD[1:])] + [
        ("seg", (_PANE[0] - 0.007, 1.078), (_PANE[1] - 0.007, 1.345), 0.014,
         dict(mid="seal", on=("glass", "glass_dark"))),
        # fuel flap on the right rear quarter, between the door and the lamp
        ("ring", 3.44, 3.58, 0.800, 0.910, 0.02, 0.012, dict(only="side_r")),
    ],
    "top": [
        # the bonnet's shut lines: its front edge behind the leading edge,
        # over the nose and the lamps' inner halves; each side line back
        # along the wing's top to the windscreen's base corner
        ("bonnet", 0.672, 0.672, ((0.50, 0.694), (0.74, 0.702), (0.90, 0.694)), _COWL),
        ("cowl", _COWL, dict(x=0.668, x_groove=0.688)),
        # the wipers parked along the cowl
        ("seg", (0.982, 0.05), (1.020, 0.62), 0.007,
         dict(mid="seal", height=0.008, on=None, clip=(None, None, None, 0.64))),
        # the waist seal at the glass's foot; the roof side's window surround
        ("band", ("gb", -0.010), ("gb", 0.008), 1.085, _PANE[0] + 0.008,
         dict(mid="seal", add_h=0.002)),
    ] + [("seg", (a[1], a[0] - 0.007), (b[1], b[0] - 0.007), 0.010, dict(mid="seal"))
         for a, b in zip(_HEAD_X[:-1], _HEAD_X[1:])] + [
        # the tailgate's hinge line across the roof, ahead of the spoiler
        ("line_u", 3.435, None, 0.565),
        # the roof's ditch inside each edge
        ("line_v", 0.545, 1.80, 3.41, dict(w=0.008, depth=0.0015, shade=0.8)),
    ],
    "front": [
        ("band", None, 0.274, dict(mid="lip", on=None)),      # the lip, and under it
        upper_grille,
        # the plate stands on the mouth: mesh round it
        ("rrect", -1.0, S.PLATE_W / 2.0 + 0.02, _F3 + 0.002, _F4 - 0.002, 0.003,
         dict(mid="intake")),
        mouth,
        ("plate",),
        # the lip's upper edge: a lighter chamfer
        ("band", 0.256, 0.274, dict(mid="rim_dark", height=0.004, on=("lip",))),
    ],
    "rear": [
        ("band", None, 0.309, dict(mid="lip", on=None)),
        # the tailgate's cut lines: along the bumper's top, up to the lamps'
        # feet, and from their heads in to the glass's lower corners (the
        # lamps' inner edges are its sides); the bumper's joint outboard
        ("line_v", _Z3 + 0.006, None, GATE_X),
        ("seg", (GATE_X, _Z3 + 0.006), (_GT4, _Z4 - 0.004), SEAM / 2.0),
        ("seg", (_GT5, _Z5 + 0.006), (_REH, _ZH + 0.004), SEAM / 2.0),
        ("line_v", _Z3 - 0.008, GATE_X, None),
        # the handle: a dark recess at the tailgate's foot
        ("rrect", -1.0, 0.17, 0.664, 0.694, 0.010, dict(mid="lip", height=-0.006, ao=0.6)),
        ("plate",),
    ],
}

# The lamp pictures: a reflector and a projector behind clear lenses, the
# indicator a bulb behind the clear end that sweeps up the wing, one daytime
# strip in the bumper; at the rear a clear reverse lamp, a ribbed amber
# cell and the barred tail and brake lamp stacked on the corner, and the
# tail lamp's light guide round it.
LENS_STYLE = {(7, "front"): "projector", (8, "front"): "reflector", (9, "front"): "strip",
              (4, "front"): "bulb", (1, "rear"): "guide", (3, "rear"): "bars",
              (4, "rear"): "indicator", (6, "rear"): "clear", (2, "rear"): "dots",
              (4, "mirror"): "plain"}
UNITS = {"front": (4, 7, 8, 9), "rear": (1, 3, 4, 6)}     # ids of one lamp unit (5 maps as 4)

if __name__ == "__main__":
    car_atlas.main(CAR, sys.modules[__name__], HERE, doc=__doc__)
