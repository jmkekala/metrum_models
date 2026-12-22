# SPDX-License-Identifier: GPL-3.0-or-later

"""panel_van_large: the atlas's artwork, as data for scripts/car_atlas.py.

    python3 van_atlas.py export

writes export/panel_van_large_albedo_plain.png, _orm.png, _normal.png and
_emission.png, and glass_texels.png beside this file. The layout is
van_shape.py's and the painting car_atlas's: every body face of every tier
is rasterised into its projected island in its kind's material. This file
lists what is the van's own, drawn over that in each island's metres: the
pressed recesses of the load area's walls, the doors' shut lines (the
sliding door and its track on the right side only), the handles, the cab
window's seal, the roof's ribs, the grille's slats, the rear doors' split
and hinges, and which picture each lens takes.
"""

import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import van_shape as S  # noqa: E402
import car_atlas  # noqa: E402

SCRIPTS = S.SCRIPTS
CAR = S.CAR
ASSET = S.ASSET
VARIANTS = [("plain", True)]
DEFAULT_VARIANT = "plain"
# the wheel face: a silver steel wheel on a 16 inch rim, eight slots round
# its dish; the glass's printed bands in this atlas's texels
OPTS = dict(row_x=(0.0, 1.02, 40),
            grow_exact=True,
            side_rim=(0.205, 0.060),
            frit_px={32: (3.0, 6.0), 35: (2.4, 4.0)},
            wheel=dict(roll=0.336, rib=0.300, bead=(0.212, 0.221), lip=0.203, wall=0.190,
                       window=(0.128, 0.176), spoke=(0.026, 0.0, 0.05), spokes=8,
                       hub=0.080, cap=0.042, nut=(0.060, 0.008, 0.074)))

M = car_atlas.M
SEAM = car_atlas.SEAM
BODY = car_atlas.BODY
RIGHT = dict(only="side_r")
LEFT = dict(only="side_l")

MOULD_Z = S.Z_MID["S2"]             # the side moulding's upper edge
DOOR_FOOT = MOULD_Z + 0.016         # the doors' lower edge, over the moulding
WAIST = S.Z_MID["SW"]
# the shut lines along the body, s (build.py's facts() states the doors
# from these): the cab door, and on the right side the sliding door
CAB_DOOR = (1.30, 2.45)
SLIDE_DOOR = (2.45, 4.00)
DOOR_HEAD = 2.285                   # the sliding door's upper edge, under the roof's seam
TRACK = (4.03, 5.48, 1.335)         # the sliding door's track: from, to, height
# the three pressed recesses of each wall: s from, s to (on the right the
# first lies in the sliding door)
RECESSES = ((2.60, 3.86), (4.14, 4.90), (5.04, 5.70))
RECESS_Z = (1.47, 2.06)
RECESS_DEPTH = 0.010
# the cab window in the side's metres: the waist, the pillar's edge, the head
_ST = dict(CAR.key_stations())
_WIN = tuple(_ST[n][r][1:] for n, r in (("CW", "SW"), ("CW", "SG"), ("HD", "SG"), ("B1", "SG"),
                                        ("B1", "SW"), ("A1", "SW")))
_ARCH_ZC = S.WHEEL_R + S.ARCH_DZ
_ARCH_LIP = S.ARCH_R + 0.036
# the rear doors: their outer edges inboard of the lamps, the head under the roll
_LAMP_X = CAR.cap_x("rear", "S5", "GT")
REAR_DOOR_X = 0.775                 # the leaves' outer edges: a 1.55 m opening between the corner pillars
REAR_DOOR_Z = (S.CAP["rear"]["rows"]["S3"][0] + 0.012, 2.335)
_PANE = (S.CAP["rear"]["inner"]["R3"], S.CAP["rear"]["inner"]["RE"]["SW"], WAIST,
         S.Z_MID["SG"])
_BUMPER_X = S.CAP["front"]["inner"]["R1"] + 0.5 / S.PPM   # the grille's edge: the strip's inner end
_COWL = (0.83, 0.12, 0.79)          # the cowl: s on the centre line, its bow, over this half-width


def _arch_z(s, axle=0, r=_ARCH_LIP):
    return _ARCH_ZC + float(np.sqrt(max(r * r - (s - S.S_AXLE[axle]) ** 2, 0.0)))


def recesses(P):
    """The walls' pressed recesses, as relief alone: each a rounded
    rectangle sunk RECESS_DEPTH over a bevel 35 mm wide. On the right the
    first lies inside the sliding door."""
    c, s, z = P.c, P.u, P.v
    bevel, rad = 0.035, 0.070
    z0, z1 = RECESS_Z
    hh = c.height[P.sy, P.sx]
    body = np.isin(P.mid(), BODY)
    for s0, s1 in RECESSES:
        qx = np.abs(s - (s0 + s1) / 2.0) - ((s1 - s0) / 2.0 - rad)
        qy = np.abs(z - (z0 + z1) / 2.0) - ((z1 - z0) / 2.0 - rad)
        sdf = np.hypot(np.maximum(qx, 0), np.maximum(qy, 0)) \
            + np.minimum(np.maximum(qx, qy), 0) - rad
        t = np.clip(-sdf / bevel, 0, 1)
        hh[body] -= (RECESS_DEPTH * t * t * (3 - 2 * t))[body]
    c.height[P.sy, P.sx] = hh


def lip_edge(P):
    """The black trim carried one pixel up onto the paint over it, so the
    trim's faces find no half-light texel along a slanted upper edge (the
    bumpers' corners), and the doors' foot line meets the moulding."""
    from scipy import ndimage
    lip = P.mid() == M["lip"]
    grown = ndimage.binary_dilation(lip, structure=np.ones((3, 1), bool),
                                    iterations=car_atlas.atlas.SS)
    P.put(grown & ~lip, mid=M["lip"], on=BODY)


def window_seal(P):
    """The cab window's black rubber, round the glass's outline."""
    s, z = P.u, P.v
    m = np.zeros(s.shape, bool)
    for a, b in zip(_WIN, _WIN[1:] + _WIN[:1]):
        m |= car_atlas.seg_dist(s, z, a, b) < 0.016
    P.put(m, mid=M["seal"], height=0.003, on=BODY)


def handle(s0, s1, z, only=None):
    """A pull handle: a dark scoop and the grip across it."""
    def draw(P):
        if only is not None and P.isl != only:
            return
        s, v = P.u, P.v
        P.put(car_atlas.rrect(s, v, s0 - 0.014, s1 + 0.014, z - 0.036, z + 0.032, 0.022),
              mid=M["seal"], height=-0.010, ao=0.6, on=BODY)
        P.put(car_atlas.rrect(s, v, s0, s1, z - 0.004, z + 0.028, 0.012), mid=M["paint"],
              height=0.010)
    return draw


def grille(P):
    """The grille's plain slats in a dark grey frame: no mesh and no centre
    mark."""
    z = P.v
    g = P.mid() == M["grille"]
    gin = car_atlas.eroded(g, 2.0)
    P.put(g, mid=M["rim_dark"], height=0.003)
    P.put(gin, mid=M["grille"], height=-0.006)
    P.put(gin & (np.mod(z - 0.700, 0.047) < 0.019), mid=M["rim_dark"], height=0.004)


def tidy_intake(P):
    """The intake's outline before its picture is drawn: the slivers a
    fraction of a texel wide that the cells' grown outlines leave at their
    joints go to the side they stand in, so the frame's rails run straight."""
    from scipy import ndimage
    k = np.ones((1, car_atlas.atlas.SS), bool)
    g = P.mid() == M["intake"]
    P.put(g & ~ndimage.binary_opening(g, structure=k), mid=M["lip"])
    g = P.mid() == M["intake"]
    P.put(ndimage.binary_closing(g, structure=k) & ~g, mid=M["intake"], on=(M["lip"],))


def bumper_patch(P):
    """The upper strip's uniform patch at the level of the road film the
    bumper carries beside it in the island, so the strip's joints with the
    rest of the bumper do not show (sRGB 43 to 44 for the bare 40)."""
    x, y, w, h = S.R_BUMPER
    P.c.paint(x, x + w, y, y + h, shade=1.14)


def hinges(P):
    """The rear doors' hinges on the corner pillars: three a side."""
    x, z = P.u, P.v
    for zh in (0.80, 1.52, 2.22):
        P.put(car_atlas.rrect(x, z, REAR_DOOR_X - 0.012, REAR_DOOR_X + 0.040, zh - 0.045,
                              zh + 0.045, 0.010), mid=M["lip"], height=0.010, on=BODY)


ART = {
    "side": [
        recesses,
        lip_edge,
        # the moulding stands proud of the skin, its upper edge shadowed
        ("band", ("row", "S1", 0.006), MOULD_Z - 0.004, None, None,
         dict(add_h=0.006, on=("lip",))),
        ("line_v", MOULD_Z + 0.005, None, None, dict(w=0.008, shade=0.55, depth=0.002)),
        # the cab door: its front edge from the arch up to the waist and on
        # to the window's corner, its foot over the moulding, its rear edge
        # (the sliding door's front edge on the right) up to the roof's seam
        ("line_u", CAB_DOOR[0], _arch_z(CAB_DOOR[0]) - 0.004, _WIN[0][1] + 0.020),
        ("seg", (CAB_DOOR[0], _WIN[0][1] + 0.020), (_WIN[0][0] + 0.02, _WIN[0][1] - 0.004),
         SEAM / 2.0),
        ("line_v", DOOR_FOOT, 1.0 + (_ARCH_LIP ** 2 - (DOOR_FOOT - _ARCH_ZC) ** 2) ** 0.5,
         CAB_DOOR[1]),
        ("line_u", CAB_DOOR[1], DOOR_FOOT, ("belt", -0.040)),
        # the roof's seam along the shoulder, from the header to the tail
        ("line_v", ("belt", -0.040), 1.86, 5.80, dict(w=0.010)),
        # the sliding door, on the right side only: its foot, rear edge and
        # head, and the track it runs back on, under the recesses
        ("line_v", DOOR_FOOT, SLIDE_DOOR[0], SLIDE_DOOR[1], RIGHT),
        ("line_u", SLIDE_DOOR[1], DOOR_FOOT, DOOR_HEAD, RIGHT),
        ("line_v", DOOR_HEAD, SLIDE_DOOR[0], SLIDE_DOOR[1], RIGHT),
        ("rrect", TRACK[0], TRACK[1], TRACK[2] - 0.013, TRACK[2] + 0.013, 0.012,
         dict(mid="seal", height=-0.008, ao=0.6, only="side_r")),
        # the left wall is one panel behind the cab: its joint with the
        # tail's corner pillar, as on the right
        ("line_u", 5.795, DOOR_FOOT, ("belt", -0.040)),
        # a pressed line along the wall under the waist
        ("band", 1.050, 1.068, 1.46, 5.76, dict(add_h=-0.003)),
        window_seal,
        handle(2.215, 2.385, 1.235),
        handle(2.560, 2.730, 1.235, only="side_r"),
        # the filler flap behind the cab door, on the left
        ("ring", 2.535, 2.705, 0.965, 1.135, 0.022, 0.012, LEFT),
    ],
    "top": [
        # the bonnet's shut lines and the black cowl with its wipers
        ("bonnet", 0.800, 0.840, ((0.55, 0.822),), _COWL, dict(lead=0.030, back=0.050)),
        ("cowl", _COWL, dict(back=0.050, x=0.78, x_groove=0.80)),
        ("seg", (0.806, 0.05), (0.872, 0.60), 0.007,
         dict(mid="seal", height=0.008, on=None, clip=(None, None, None, 0.64))),
        # the cab roof's joint with the load area's, and the roof's ribs
        ("line_u", 2.47, None, 0.86),
        ("rrect", 2.95, 5.55, -1.0, 0.035, 0.030, dict(add_h=0.007)),
        ("rrect", 2.95, 5.55, 0.265, 0.335, 0.030, dict(add_h=0.007)),
        ("rrect", 2.95, 5.55, 0.565, 0.635, 0.030, dict(add_h=0.007)),
    ],
    "front": [
        grille,
        tidy_intake,
        ("intake",),
        ("plate",),
        # the bumper's upper strip under the posts and the lamps is faces on
        # a uniform patch on LOD0 and LOD1 (van_shape's "bumper"), so this
        # island is paint there and the painted faces over the strip find no
        # dark texel along its climbing edge. LOD2 has no such strip: its
        # painted face reads the bumper from here, a texel under the edge
        ("band", ("row", "S2", -0.012), ("row", "S3", -1.0 / S.PPM), _BUMPER_X, None,
         dict(mid="lip")),
        ("band", ("row", "S3", -1.0 / S.PPM), ("row", "S3", 0.030), _BUMPER_X, None,
         dict(mid="paint", on=("lip",))),
        bumper_patch,
    ],
    "rear": [
        # the doors: the split down the middle, their outer edges inboard
        # of the lamps, the head under the roof's roll, the foot over the step
        ("line_u", 0.0, REAR_DOOR_Z[0], REAR_DOOR_Z[1]),
        ("line_u", REAR_DOOR_X, REAR_DOOR_Z[0], REAR_DOOR_Z[1]),
        ("line_v", REAR_DOOR_Z[0], None, REAR_DOOR_X),
        ("line_v", REAR_DOOR_Z[1], None, REAR_DOOR_X),
        hinges,
        # the panes' rubber
        ("ring", _PANE[0] - 0.016, _PANE[1] + 0.016, _PANE[2] - 0.016, _PANE[3] + 0.016,
         0.030, 0.016, dict(mid="seal", w=0.018)),
    ],
}

# The lamp pictures: at the front a projector and a fluted reflector behind
# clear lenses under one straight daytime strip, the indicator a ribbed
# amber cell in the corner; at the rear three plain cells one over another.
LENS_STYLE = {(7, "front"): "projector", (8, "front"): "reflector", (9, "front"): "strip",
              (4, "front"): "ribs", (3, "rear"): "bars", (4, "rear"): "indicator",
              (6, "rear"): "clear", (2, "rear"): "dots"}
UNITS = {"front": (4, 7, 8, 9), "rear": (3, 4, 6)}        # ids of one lamp unit (5 maps as 4)

if __name__ == "__main__":
    car_atlas.main(CAR, sys.modules[__name__], HERE, doc=__doc__)
