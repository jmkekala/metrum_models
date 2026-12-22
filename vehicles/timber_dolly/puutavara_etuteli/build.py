# SPDX-License-Identifier: GPL-3.0-or-later

"""puutavara_etuteli: the front bogie (dolly) of a Finnish timber trailer,
all four tiers.

    python3 ../../../scripts/timber_unit.py export
    blender --background --python build.py

Two axles of twin wheels 1.34 m apart under a short painted frame, the
turntable on it that the trailer body (vehicles/timber_trailer/
puutavara_peravaunu) rides on, round mudguards, an A-shaped drawbar to the
towing eye, and an amber marker lamp a side. The atlas, the wheels and the
lamps are scripts/timber_unit.py's (TU); this file keeps the dolly's own
stations and what each tier carries.

The origin is on the ground on the turntable's axis; the eye's tip is at
y -3.60 (front), the tow point over the turntable at z 1.25.
"""

import importlib
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(HERE))),
                                "scripts"))
import asset_build  # noqa: E402
import model_facts  # noqa: E402
import timber_unit as TU  # noqa: E402
import vehicle_build as VB  # noqa: E402
import vehicle_ids as vi  # noqa: E402
importlib.reload(TU)

asset_build.check_toolchain()
ASSET = "puutavara_etuteli"
V = VB.VehicleAsset(ASSET, HERE, [("plain", True)], "plain", "timber_dolly",
                    preview_paint=(0.050, 0.125, 0.240))

G = TU.G
EYE = (0.0, -3.60, 0.90)
TOW = (0.0, 0.0, 1.25)
AXLES = (-TU.AXLE_GAP / 2.0, TU.AXLE_GAP / 2.0)
RAIL_Y = (-1.15, 1.15)
RAIL_Z = (0.70, 0.70 + TU.RAIL_Z_H)
CROSS = (-1.10, 0.0, 1.10)
BASE = (0.50, RAIL_Z[1] + G, 1.10)        # the turntable's seat: half size, z from, to
RING = (0.55, 1.102, 1.244)               # the turntable: radius, z from, to
HANGER = (0.34, 0.44, 0.30, 0.58)         # a side: |x|, half length, z from
BAR_ROOT = (0.36, 0.44, 0.73, 0.87)       # a drawbar beam at the frame: |x|, z
BAR_TIP = (0.02, 0.09, 0.83, 0.97)        # and at the eye's block
BAR_Y = (RAIL_Y[0] - G, -3.30)
BLOCK = (0.10, -3.44, 0.82, 0.98)         # the eye's block: half width, front, z
EYE_RING = (-3.52, 0.078, 0.87, 0.93)     # the eye: centre y, radius, z
BRACE = (0.30, -2.30, -2.18, 0.70, 0.76)  # the plate under the beams
MARKER = (1.25, 0.0, 0.88)                # the lens: |x|, y, z
MARKER_ARM = (0.03, 0.86, 0.90)


def side(sgn, a, b):
    return tuple(sorted((sgn * a, sgn * b)))


def ring(cy, r, z, n, phase=0.0):
    return [(r * math.cos(phase + 2 * math.pi * k / n),
             cy + r * math.sin(phase + 2 * math.pi * k / n), z) for k in range(n)]


def rect_ring(y, xa, xb, za, zb):
    return [(xa, y, za), (xb, y, za), (xb, y, zb), (xa, y, zb)]


def wedge(B, z0, z1, y_root):
    """The drawbar as one painted triangle in plan, for the last tier."""
    tri = [(-BAR_ROOT[1], y_root), (BAR_ROOT[1], y_root), (0.0, EYE_RING[0] - EYE_RING[1])]
    TU.loft([[(x, y, z0) for x, y in tri], [(x, y, z1) for x, y in tri]], TU.PAINT).emit(B)


def build_lod(level):
    B, pieces = TU.new(), []
    y0, y1 = RAIL_Y
    z0, z1 = RAIL_Z
    yg = AXLES[1] + TU.MUD_REACH
    if level <= 1:
        for sgn in (1, -1):
            xa, xb = side(sgn, *TU.RAIL_X)
            TU.frame_rail(B, xa, xb, y0, y1, z0, z1)
            if level == 0:
                xa, xb = side(sgn, HANGER[0], HANGER[1])
                TU.box((xa, -HANGER[2], HANGER[3]), (xb, HANGER[2], z0 - G), TU.DARK).emit(B)
                aa, ab = side(sgn, TU.RAIL_X[1] + G, MARKER[0] - 0.018 - G)
                TU.box((aa, -MARKER_ARM[0], MARKER_ARM[1]), (ab, MARKER_ARM[0], MARKER_ARM[2]),
                       TU.DARK).emit(B)
            # the drawbar's beam on this side
            ra, rb = side(sgn, BAR_ROOT[0], BAR_ROOT[1])
            ta, tb = side(sgn, BAR_TIP[0], BAR_TIP[1])
            TU.loft([rect_ring(BAR_Y[0], ra, rb, BAR_ROOT[2], BAR_ROOT[3]),
                     rect_ring(BAR_Y[1], ta, tb, BAR_TIP[2], BAR_TIP[3])], TU.PAINT).emit(B)
            TU.marker(B, MARKER[0], MARKER[1], MARKER[2], sgn, level)
        xi = TU.RAIL_X[0] - G
        for y in (CROSS if level == 0 else CROSS[::2]):
            TU.box((-xi, y - 0.05, z0 + 0.03), (xi, y + 0.05, z1 - 0.03), TU.PAINT).emit(B)
        TU.box((-BASE[0], -BASE[0], BASE[1]), (BASE[0], BASE[0], BASE[2]), TU.PAINT).emit(B)
        n = (16, 8)[level]
        TU.loft([ring(0.0, RING[0], RING[1], n), ring(0.0, RING[0], RING[2], n)], TU.RING).emit(B)
        TU.box((-BLOCK[0], BLOCK[1], BLOCK[2]), (BLOCK[0], BAR_Y[1] - G, BLOCK[3]),
               TU.PAINT).emit(B)
        n = (8, 4)[level]
        TU.loft([ring(EYE_RING[0], EYE_RING[1], EYE_RING[2], n, -math.pi / 2),
                 ring(EYE_RING[0], EYE_RING[1], EYE_RING[3], n, -math.pi / 2)], TU.RING).emit(B)
        if level == 0:
            TU.box((-BRACE[0], BRACE[1], BRACE[3]), (BRACE[0], BRACE[2], BRACE[4]),
                   TU.PAINT).emit(B)
        TU.bogie(B, pieces, level, AXLES)
    elif level == 2:
        # the frame where it shows, between the two axles' prisms
        yf = AXLES[1] - TU.R_WHEEL * math.cos(math.pi / 6) - 0.005
        TU.frame_rail(B, -TU.RAIL_X[1], TU.RAIL_X[1], -yf, yf, z0, z1)
        TU.box((-BASE[0], -BASE[0], BASE[1]), (BASE[0], BASE[0], RING[2]),
               {"all": TU.PAINT, "z1": TU.RING}).emit(B)
        # the drawbar's two beams as three-sided prisms to the eye's tip:
        # a filled triangle would close the A at this tier's near switch
        tip = EYE_RING[0] - EYE_RING[1]
        for sgn in (1, -1):
            ra, rb = side(sgn, BAR_ROOT[0], BAR_ROOT[1])
            ta, tb = side(sgn, 0.005, BAR_TIP[1])
            TU.loft([[(ra, BAR_Y[0], BAR_ROOT[3]), (rb, BAR_Y[0], BAR_ROOT[3]),
                      ((ra + rb) / 2, BAR_Y[0], BAR_ROOT[2])],
                     [(ta, tip, BAR_TIP[3]), (tb, tip, BAR_TIP[3]),
                      ((ta + tb) / 2, tip, BAR_TIP[2])]], TU.PAINT).emit(B)
        for sgn in (1, -1):
            TU.marker(B, MARKER[0], MARKER[1], MARKER[2], sgn, level)
        TU.bogie(B, pieces, level, AXLES)
    else:
        pic = TU.K(uv=lambda co: TU.at("far_dolly", co[1] + 1.185, co[2], TU.FPPM))
        TU.box((-TU.HWID, -yg, 0.0), (TU.HWID, yg, 2 * TU.R_WHEEL + 0.065),
               {"all": TU.DARK, "x0": pic, "x1": pic}).emit(B)
        wedge(B, BAR_ROOT[2] + 0.03, BAR_TIP[3] - 0.03, -yg - G)
    problems = TU.check_solids(B, "LOD%d body" % level)
    if problems:
        raise ValueError("\n".join(problems))
    return [VB.Piece("body", B)] + pieces


def check_layout():
    problems = TU.check_regions()
    z0, z1 = vi.CLASSES["timber_dolly"]["z"]
    tip = EYE_RING[0] - EYE_RING[1]
    if -tip > z1 + 1e-9 or -tip < z1 - 0.01:
        problems.append("the eye's tip is not at the box's front, z %.2f" % z1)
    if -(AXLES[1] + TU.MUD_REACH) < z0 + 0.01:
        problems.append("a mudguard reaches past the box's rear")
    if RING[2] > TOW[2] - 0.005 or RING[2] > vi.CLASSES["timber_dolly"]["box"][2]:
        problems.append("the turntable stands over the tow point's plane")
    if abs((EYE_RING[2] + EYE_RING[3]) / 2 - EYE[2]) > 1e-9 or abs(sum(AXLES)) > 1e-9:
        problems.append("the eye is not at its height, or the axles not about the turntable")
    # the marker's arm passes between the mudguards
    if math.hypot(AXLES[1] - MARKER_ARM[0], MARKER_ARM[1] - TU.R_WHEEL) < TU.MUD_R[1] + 0.02:
        problems.append("the marker's arm meets a mudguard")
    return problems


def build_all():
    return V.build_all(check_layout, build_lod)


def facts():
    """No load space and no doors; the eye's tip and the turntable."""
    return {"cargo": None, "doors": [], "coupling": model_facts.coupling(eye=EYE, tow=TOW)}


if __name__ == "__main__":
    V.main(build_all, facts)
