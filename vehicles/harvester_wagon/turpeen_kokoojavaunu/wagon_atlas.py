# SPDX-License-Identifier: GPL-3.0-or-later

"""turpeen_kokoojavaunu's texture generator and the sizes its pictures are
drawn to.

    python3 wagon_atlas.py export

One 1024 sheet (peat_machine.Sheet, PM, beside the tractor's build.py): the
body's roof, side, upper and lower folds and end band, the conveyor's belt,
a wheel from outside and its tread, a gauge wheel, the striped width plate
and flat patches. build.py reads the same sizes (L.*), so picture and mesh
cannot drift apart.

Writes export/turpeen_kokoojavaunu_{albedo_plain,orm,normal,emission}.png
and an empty glass_texels.png beside notes.md. numpy only at import.
"""

import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(HERE)), "tractor", "suotraktori"))
import peat_machine as PM  # noqa: E402
from peat_machine import atlas  # noqa: E402

ASSET = "turpeen_kokoojavaunu"

# ================================================================ sizes
EYE_Y, EYE_Z = -7.45, 0.50             # the drawbar's eye, the front end
REAR = 1.65                            # the hatch's rear face
AXLES = (-0.725, 0.725)
R, HW, X, RIM = 0.685, 0.35, 1.66, 0.36          # tyres: radius, half width, centre |x|
BODY_Y = (-3.05, 1.30)
BODY_LEN = BODY_Y[1] - BODY_Y[0]
# the body's section, half width and height: underside, lower fold, upper fold, roof
SECTION = ((1.40, 1.42), (1.98, 2.22), (1.98, 3.60), (1.15, 4.40))
HATCH0 = ((1.36, 1.46), (1.94, 2.24), (1.94, 3.58), (1.12, 4.36))     # the hatch at the body
HATCH1 = ((1.18, 1.64), (1.74, 2.34), (1.74, 3.48), (0.96, 4.18))     # its rear face
LOW_LEN = math.hypot(SECTION[1][0] - SECTION[0][0], SECTION[1][1] - SECTION[0][1])
UP_LEN = math.hypot(SECTION[2][0] - SECTION[3][0], SECTION[3][1] - SECTION[2][1])
SIDE_H = SECTION[2][1] - SECTION[1][1]
BAYS = 6
SLOPE = math.radians(50.0)             # the conveyor
CONV_Y = (-5.50, -3.46)                # the trough's ends
CONV_Z0 = 0.45 + 0.30 * math.tan(SLOPE)          # its centre line's height at the low end
CONV_HW, BELT_HW = 0.725, 0.675
CONV_LEN = (CONV_Y[1] - CONV_Y[0]) / math.cos(SLOPE)
GAUGE_R, GAUGE_Y, GAUGE_Z = 0.35, -4.25, 0.39    # the pickup's gauge wheels, off the ground
PLATE = (0.70, 0.32)

S = PM.Sheet()
S.picture("roof", BODY_LEN + 0.02, 2 * SECTION[3][0] + 0.02, 96)
S.picture("side", BODY_LEN + 0.02, SIDE_H + 0.02, 128)
S.picture("wheel", 2 * R + 0.03, 2 * R + 0.03, 128)
S.picture("upper", BODY_LEN + 0.02, UP_LEN + 0.02, 96)
S.picture("end", 2 * SECTION[1][0] + 0.02, SIDE_H + 0.02, 96)
S.picture("belt", CONV_LEN + 0.02, 2 * CONV_HW, 96)
S.picture("lower", BODY_LEN + 0.02, LOW_LEN + 0.02, 96)
S.picture("plate", PLATE[0], PLATE[1], 128)
S.picture("gauge", 2 * GAUGE_R + 0.02, 2 * GAUGE_R + 0.02, 96)
S.picture("tread", 4.3, 2 * HW, 80)
S.patch("paint", "dark", "dark_top", "galv", "galv_top", "steel", "rubber", "housing", "tyre",
        "grey", "grey_top", "trim", "rim")
S.lenses()

FLAT = {"paint": PM.M_PAINT, "dark": PM.M_DARK, "dark_top": PM.M_DARK, "galv": PM.M_GALV,
        "galv_top": PM.M_GALV, "steel": PM.M_STEEL, "rubber": PM.M_RUBBER,
        "housing": PM.M_HOUSING, "tyre": PM.M_TYRE, "grey": PM.M_GREY, "grey_top": PM.M_GREY,
        "trim": PM.M_TRIM, "rim": PM.M_RIM}
BAY = BODY_LEN / BAYS


# ================================================================ painting
def post(u, half=0.04):
    """The body's upright posts, on the bay lines along it."""
    return np.abs(np.mod(u + BAY / 2, BAY) - BAY / 2) < half


def paint_body(P):
    """The body's sheets, u from its front: the painted side (v up from the
    lower fold) with its posts and rails, the galvanised upper fold (v up
    the slope) and roof (v across), the dark lower fold."""
    for reg, mid, h in (("side", PM.M_PAINT, SIDE_H), ("upper", PM.M_GALV, UP_LEN),
                        ("lower", PM.M_DARK, LOW_LEN), ("roof", PM.M_GALV, 2 * SECTION[3][0])):
        P.fill(reg, mid)
        PM.where(P, S, reg, lambda u, v: post(u, 0.055) & ~post(u), shade=0.80, ao=0.75)
        PM.where(P, S, reg, lambda u, v: post(u), add_h=0.03)
        PM.where(P, S, reg, lambda u, v, h=h: (v < 0.06) | (v > h - 0.06), add_h=0.02)
    PM.seam(P, S, "side", lambda u, v: np.abs(v - SIDE_H / 2) < 0.005, depth=0.001, shade=0.8)
    PM.seam(P, S, "roof", lambda u, v: np.abs(v - SECTION[3][0]) < 0.006)
    # an end's band between the folds, u across from the right edge
    reg, hw = "end", SECTION[1][0]
    P.fill(reg, PM.M_PAINT)
    for x in (-hw + 0.05, -0.80, 0.80, hw - 0.05):
        PM.where(P, S, reg, lambda u, v, x=x: np.abs(u - hw - x) < 0.04, add_h=0.03)
        PM.where(P, S, reg, lambda u, v, x=x: (np.abs(u - hw - x) < 0.055)
                 & (np.abs(u - hw - x) >= 0.04), shade=0.80, ao=0.75)
    PM.where(P, S, reg, lambda u, v: (v < 0.06) | (v > SIDE_H - 0.06), add_h=0.02)
    PM.seam(P, S, reg, lambda u, v: np.abs(v - SIDE_H / 2) < 0.005, depth=0.001, shade=0.8)


def paint_parts(P):
    """The belt with its cleats between the trough's edges (u up the slope,
    v across), the width plate's stripes, a gauge wheel from outside."""
    reg = "belt"
    P.fill(reg, PM.M_GALV)
    on = lambda u, v: np.abs(v - CONV_HW) < BELT_HW  # noqa: E731
    PM.where(P, S, reg, on, mid=PM.M_BELT, add_h=-0.01)
    PM.where(P, S, reg, lambda u, v: on(u, v) & (np.mod(u, 0.32) < 0.05), add_h=0.04, shade=1.25)
    reg = "plate"
    P.fill(reg, PM.M_WHITE)
    PM.where(P, S, reg, lambda u, v: (np.mod(u + v, 0.20) < 0.10) & (u > 0.02)
             & (u < PLATE[0] - 0.02) & (v > 0.02) & (v < PLATE[1] - 0.02), mid=PM.M_RED)
    reg, c = "gauge", GAUGE_R + 0.01
    P.fill(reg, PM.M_TYRE)
    PM.where(P, S, reg, lambda u, v: np.hypot(u - c, v - c) < 0.20, mid=PM.M_RIM, add_h=-0.01)
    PM.where(P, S, reg, lambda u, v: np.hypot(u - c, v - c) < 0.07, mid=PM.M_HUB, add_h=0.006)


def paint(P):
    PM.paint_flat(P, S, FLAT)
    PM.paint_wheel(P, S, "wheel", "tread", R, RIM, ((0.0, 2 * HW),))
    paint_body(P)
    paint_parts(P)


def weather(w):
    """Peat on what is not painted: thickest on the roof and every ledge,
    on the belt and the tyres, a film elsewhere."""
    for name, amount, ids in (
            ("roof", 0.78, None), ("upper", 0.50, None), ("lower", 0.16, None),
            ("belt", 0.60, (PM.M_BELT,)), ("belt", 0.35, (PM.M_GALV,)),
            ("tread", 0.42, None), ("wheel", 0.30, (PM.M_TYRE,)),
            ("wheel", 0.16, (PM.M_RIM, PM.M_HUB, PM.M_STEEL)), ("gauge", 0.30, None),
            ("tyre", 0.36, None), ("rim", 0.16, None), ("dark", 0.18, None),
            ("dark_top", 0.65, None), ("galv", 0.14, None), ("galv_top", 0.78, None),
            ("grey", 0.12, None), ("grey_top", 0.60, None), ("steel", 0.14, None),
            ("rubber", 0.2, None), ("trim", 0.08, None), ("plate", 0.10, None)):
        PM.dust(w, S, name, amount, ids)


def export(ss=atlas.SS):
    return PM.export(S, HERE, ASSET, paint, weather, ss=ss)


if __name__ == "__main__":
    if sys.argv[1:2] == ["export"]:
        for p in export(int(os.environ.get("PEAT_SS", atlas.SS))):
            print(p)
    else:
        print(__doc__)
        print("\n".join(S.problems()) or "layout fits")
