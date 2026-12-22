# SPDX-License-Identifier: GPL-3.0-or-later

"""turve_auto: a Finnish peat truck with a side-tipping box, all four tiers.

    python3 auto_atlas.py export
    blender --background --python build.py

The leading unit of the peat train (CLAUDE.md, The peat train): a three-axle
truck, one steered front axle and two driven twin axles, with a high-roof
cab under a roof deflector and a tall, smooth, closed box on a low tipping
frame: 7.50 m long, tarpaulin on top, double doors at the rear, the opening
side on the driver's left, the tipping rams under the right edge. The
dolly's eye is pinned at the tow point under the tail, (0, 4.60, 0.90).

The cab, its steered axle, front lamps and mirrors are scripts/truck_cab.py's
(TC); the twin wheels, the frame rails and the rear lamps are
scripts/timber_unit.py's (TU); the box, its rams and the side guards are
scripts/peat_unit.py's (PU); auto_atlas.py (A) paints the sheet. This file
keeps the truck's stations, the chassis, the deflector and what each tier
carries. Every solid is closed and apart from its neighbours by TU.G.

The origin is on the ground at the centre of the plan box; the body runs
from y -4.975 (front) to +4.975.
"""

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(HERE))),
                                "scripts"))
import asset_build  # noqa: E402
import model_facts  # noqa: E402
import timber_unit as TU  # noqa: E402
import truck_cab as TC  # noqa: E402
import peat_unit as PU  # noqa: E402
import vehicle_build as VB  # noqa: E402
import vehicle_ids as vi  # noqa: E402
import auto_atlas as A  # noqa: E402

asset_build.check_toolchain()
ASSET = A.ASSET
V = VB.VehicleAsset(ASSET, HERE, [(name, True) for name, _c in PU.VARIANTS], "plain",
                    "peat_truck", preview_paint=(0.200, 0.040, 0.034))

G = TU.G
side = TC.side
TOW = (0.0, 4.60, 0.90)
TAIL = 4.975
AXLES = A.AXLES
BODY = (TC.CAB_BACK + 0.12, TC.CAB_BACK + 0.12 + PU.LENGTH)   # the box: 7.50 m behind the cab
CHASSIS = (-2.67, 4.52, 0.80, 1.08)       # the dark chassis rails: y, z
SUB_Y = (-2.50, 4.828)                    # the painted tipping frame on them
SUB_Z = (1.082, PU.FRAME_TOP)
CROSS = (-2.30, -0.20, 1.20, 3.60, 4.75)
HANGER = (0.34, 0.44, 1.15, 3.59, 0.60)
TANK = A.TANK
LOCKER = (0.52, 1.19, -2.25, -1.55, 0.46, 1.04)   # the steel locker on the right
SIDE_RAIL = (-0.75, 1.10)                 # the under-run rails between the axles, y
SIDE_POSTS = (-0.55, 0.90)
RAMS = (-1.20, 0.20, 3.95)                # the tipping rams on the right, y
PIVOTS = (-1.20, 0.20, 3.95)              # the pivots' outriggers on the left
COUPLING = (0.328, 4.40, 4.52, 0.78, 1.078)       # the cross-member over the jaw
JAW = (0.09, 4.522, 4.548, 0.82, 0.98)
CARRIER = (1.21, 4.83, 4.873, 1.03, 1.21)
HOUSING = (4.875, TAIL, 1.02, 1.22)       # rear lamp housings: y, z; all above the drawbar
LENS_Z = (1.07, 1.17)
PLATE = (0.30, 4.875, 4.90, 1.05, 1.19)
FLAP = (0.66, 1.24, 3.60, 3.62, 0.14, 0.72)
# amber side markers: y, |x| of the lens, z, length, depth; under the floor rail
MARKERS = ((-2.84, 1.26, 0.95, 0.12, 0.008), (-0.30, 1.262, 1.24, 0.12, 0.018),
           (2.37, 1.262, 1.24, 0.12, 0.018), (4.78, 1.262, 1.24, 0.10, 0.018))
# the roof deflector: its side profile (y, z) on the cab's roof, and its half
# width at the front and at the back
DEFLECTOR = ((-4.02, TC.ROOF_Z + G), (-3.72, 3.955), (-3.30, 4.045), (-2.70, 4.10),
             (-2.70, TC.ROOF_Z + G))
DEFLECTOR_HW = (0.90, 1.12)
DEFLECTOR_TIER = ((0, 1, 2, 3, 4), (0, 1, 2, 3, 4), (0, 2, 3, 4), (0, 3, 4))


def deflector(level):
    """The roof deflector: a painted wedge rising from the roof's front to
    the box's height, wider toward the back."""
    prof = [DEFLECTOR[i] for i in DEFLECTOR_TIER[level]]
    ya, yb = DEFLECTOR[0][0], DEFLECTOR[3][0]
    wa, wb = DEFLECTOR_HW

    def hw(y):
        return wa + (wb - wa) * (y - ya) / (yb - ya)
    return TU.loft([[(sgn * hw(y), y, z) for y, z in prof] for sgn in (-1, 1)], TU.PAINT)


def chassis(B, level):
    """The dark chassis rails with the coupling's cross-member and jaw
    ahead of the tow point, the painted tipping frame, the tank and the
    locker, the rams and pivots, the under-run rails."""
    cy0, cy1, cz0, cz1 = CHASSIS
    hx, y0, y1, z0, z1 = COUPLING
    za, zb = SUB_Z
    if level == 2:
        TU.box((-TU.RAIL_X[1], cy0, cz0), (TU.RAIL_X[1], cy1, cz1), TU.DARK).emit(B)
        TU.frame_rail(B, -TU.RAIL_X[1], TU.RAIL_X[1], SUB_Y[0], CARRIER[2], za, zb)
    else:
        for sgn in (1, -1):
            xa, xb = side(sgn, *TU.RAIL_X)
            TU.box((xa, cy0, cz0), (xb, cy1, cz1), TU.DARK).emit(B)
            TU.frame_rail(B, xa, xb, SUB_Y[0], SUB_Y[1], za, zb)
            if level == 0:
                xa, xb = side(sgn, HANGER[0], HANGER[1])
                TU.box((xa, HANGER[2], HANGER[4]), (xb, HANGER[3], cz0 - G), TU.DARK).emit(B)
        xi = TU.RAIL_X[0] - G
        for y in (CROSS if level == 0 else CROSS[::4]):
            TU.box((-xi, y - 0.05, za + 0.03), (xi, y + 0.05, zb - 0.03), TU.PAINT).emit(B)
        TU.box((-hx, y0, z0), (hx, y1, z1), TU.DARK).emit(B)
        TU.box((-JAW[0], JAW[1], JAW[3]), (JAW[0], JAW[2], JAW[4]), TU.RING).emit(B)
        TU.box((-CARRIER[0], CARRIER[1], CARRIER[3]), (CARRIER[0], CARRIER[2], CARRIER[4]),
               TU.PAINT).emit(B)
    x0, x1, y0, y1, z0, z1 = TANK
    if level == 0:
        c = 0.10
        TU.loft([[(x0 + c, y, z0), (x1 - c, y, z0), (x1, y, z0 + c), (x1, y, z1 - c),
                  (x1 - c, y, z1), (x0 + c, y, z1), (x0, y, z1 - c), (x0, y, z0 + c)]
                 for y in (y0, y1)], TU.ALU).emit(B)
    else:
        TU.box((x0, y0, z0), (x1, y1, z1), TU.ALU).emit(B)
    x0, x1, y0, y1, z0, z1 = LOCKER
    TU.box((-x1, y0, z0), (-x0, y1, z1), TU.DARK).emit(B)
    for sgn in (1, -1):
        PU.side_guard(B, sgn, SIDE_RAIL[0], SIDE_RAIL[1], SIDE_POSTS, level)
    if level == 2:
        return
    for y in RAMS:
        PU.ram(B, y, level, cz1)
    if level == 0:
        for y in PIVOTS:
            PU.pivot(B, y)
    for sgn in (1, -1):
        xa, xb = side(sgn, FLAP[0], FLAP[1])
        TU.box((xa, FLAP[2], FLAP[4]), (xb, FLAP[3], FLAP[5]), TU.FLAP).emit(B)


def rear(B, level):
    """The lamp housings under the box's tail, over the drawbar's sweep, and
    the plate between them."""
    y0, y1, z0, z1 = HOUSING
    for sgn in (1, -1):
        cells = TU.rear_cells(sgn)
        if level <= 1:
            xa, xb = side(sgn, *TU.REAR_HOUSING)
            TU.lens_box(B, xa, xb, y0, y1, z0, z1, LENS_Z, cells, TU.HOUSING)
        else:
            TU.lens_box(B, min(c[0] for c in cells), max(c[1] for c in cells), y0, y1,
                        LENS_Z[0], LENS_Z[1], LENS_Z, cells, TU.HOUSING)
    if level <= 1:
        hx, y0, y1, z0, z1 = PLATE
        TU.lens_box(B, -hx, hx, y0, y1, z0, z1, (z0, z1), [(-0.26, 0.26, TU.PLATE)], TU.ALU)


# ================================================================ tiers
def build_lod(level):
    B, pieces = TU.new(), []
    out = []
    if level <= 2:
        C = TU.new()
        TC.cab_shell(level).emit(C)
        TC.cab_foot(level).emit(C)
        deflector(level).emit(C)
        problems = TU.check_solids(C, "LOD%d cab" % level)
        TC.front_lamps(B, level)
        TC.cab_under(B, level)
        TC.front_axle(B, pieces, level)
        chassis(B, level)
        rear(B, level)
        TU.bogie(B, pieces, level, AXLES, first_part=3)
        PU.body(B, level, *BODY)
        if level <= 1:
            PU.hinge(B, *BODY)
            for y, x, z, ln, depth in MARKERS:
                for sgn in (1, -1):
                    TU.marker(B, x, y, z, sgn, level, size=(ln, 0.05), depth=depth)
        if level == 0:
            PU.door_bars(B, BODY[1])
        out.append(VB.Piece("body", TC.soften(C, "cab") if level <= 1 else C))
    else:
        # a dark chassis block with its wheels painted on, the cab's outline
        # with its deflector, and the box
        problems = []
        pic = TU.K(uv=lambda co: TU.at("far_truck", co[1] - TC.TIP, co[2], TU.FPPM))
        TU.box((-TU.HWID, TC.TIP, 0.0), (TU.HWID, TAIL, PU.Z0 - G),
               {"all": TU.DARK, "x0": pic, "x1": pic}).emit(B)
        TC.cab_far(PU.Z0).emit(B)
        deflector(level).emit(B)
        PU.body(B, level, *BODY)
    problems += TU.check_solids(B, "LOD%d body" % level)
    for p in pieces:
        if p.steer:                       # TU's twin wheels are turned outward by to_object()
            problems += TU.check_solids(p.src, "LOD%d wheel %d" % (level, p.part))
    if level <= 1:
        for sgn in (1, -1):
            M = TC.mirror(sgn, level)
            problems += TU.check_solids(M, "LOD%d mirror" % level)
            out.append(VB.Piece("mirror", M))
    if problems:
        raise ValueError("\n".join(problems))
    return out + [VB.Piece("body", B)] + pieces


# ================================================================ checks
def check_layout():
    problems = A.check_regions()
    length, width, height = vi.CLASSES["peat_truck"]["box"]
    if abs(TC.TIP + TAIL) > 1e-9 or TAIL - TC.TIP > length - 0.03 or TAIL - TC.TIP < length - 0.10:
        problems.append("the body is not centred on the origin and 9.90 to 9.97 m long")
    if PU.ZT > height or PU.ZT < height - 0.05 or 2 * PU.HW > width or 2 * PU.HW < width - 0.05:
        problems.append("the box is not the class's height and width, or just under")
    if BODY[0] < TC.CAB_BACK + 0.10 or BODY[1] + 0.028 > TAIL or DEFLECTOR[3][0] > BODY[0] - 0.10:
        problems.append("the box meets the cab or the deflector, or passes the tail")
    if DEFLECTOR[3][1] > PU.ZS or DEFLECTOR[0][0] < TC.BAR[2] + 0.03 or \
            DEFLECTOR_HW[1] > TC.RINGS[-1][2]:
        problems.append("the deflector stands over the box's sides, in the lamp bar or "
                        "past the roof")
    if SUB_Z[1] > PU.Z0 - 0.01 or 2 * TU.R_WHEEL + TU.MUD_R[1] - TU.R_WHEEL > SUB_Z[1]:
        problems.append("the tipping frame or a mudguard reaches the box's underside")
    # the drawbar turns about the tow point in the band z 0.72 to 0.99: its
    # ring reaches 0.04 m ahead of the point, and nothing of the truck
    # behind that may stand in the band
    band = (0.72, 0.99)
    if JAW[2] > TOW[1] - 0.05 or COUPLING[2] > TOW[1] - 0.05 or CHASSIS[1] > TOW[1] - 0.05:
        problems.append("the jaw, the cross-member or a chassis rail reaches the eye's sweep")
    if min(HOUSING[2], CARRIER[3], PLATE[3], SUB_Z[0], PU.Z0) < band[1] + 0.01:
        problems.append("the tail stands in the drawbar's band, under z %.2f" % (band[1] + 0.01))
    if max(HOUSING[3], CARRIER[4], PLATE[4]) > PU.Z0 - 0.01:
        problems.append("the tail's lamps reach the box's underside")
    if abs((JAW[3] + JAW[4]) / 2 - TOW[2]) > 1e-9 or TOW != tuple(
            vi.to_build(vi.COUPLING["peat_truck"]["tow"])):
        problems.append("the jaw is not at the class's tow point")
    problems += TC.check_cab()
    if any(abs(y - a) < TU.MUD_REACH + 0.12 for y in RAMS for a in AXLES) or \
            any(abs(y - q) < 0.16 for y in RAMS for q in SIDE_POSTS) or \
            RAMS[0] - 0.12 < LOCKER[3]:
        problems.append("a ram stands in a wheel, its guard, a post or the locker")
    if RAMS[-1] + 0.1 > COUPLING[1] or RAMS[-1] - 0.1 < FLAP[3]:
        problems.append("the last ram meets the flap or the coupling's cross-member")
    if AXLES[1] + TU.MUD_REACH > FLAP[2] - 0.02 or SIDE_RAIL[1] > AXLES[0] - TU.MUD_REACH - 0.02 \
            or SIDE_RAIL[0] < max(TANK[3], LOCKER[3]) + 0.05:
        problems.append("the rear guards reach the flap, or the side rails the guards")
    ys = [m[0] for m in MARKERS]
    if ys[0] - TC.TIP > 3.0 or max(b - a_ for a_, b in zip(ys, ys[1:])) > 3.2:
        problems.append("side markers more than 3.2 m apart")
    return problems


def build_all():
    return V.build_all(check_layout, build_lod)


def facts():
    """The inside of the box, its door the rear one; the two cab doors
    between the shut lines the atlas draws, on the cab's side, and the rear
    doors; the tow point under the tail."""
    return {"cargo": PU.cargo(*BODY),
            "doors": model_facts.side_doors("front", TC.DOOR[0], TC.DOOR[1], TC.CAB_HW)
            + [PU.rear_door(BODY[1])],
            "coupling": model_facts.coupling(tow=TOW)}


if __name__ == "__main__":
    V.main(build_all, facts)
