# SPDX-License-Identifier: GPL-3.0-or-later

"""turverekka: the body of a Finnish peat trailer, all four tiers.

    python3 ../../../scripts/peat_unit.py export
    blender --background --python build.py

The full trailer of the peat train (CLAUDE.md, The peat train): a tall,
smooth, closed side-tipping box, 12.70 m long, on a three-axle rear bogie of
twin wheels, its front riding on the timber dolly's turntable
(vehicles/timber_dolly/puutavara_etuteli) at the eye. Tarpaulin on top,
double doors at the rear, the opening side on the driver's left, the tipping
rams under the right edge, under-run rails and a locker between the dolly
and the bogie, a deep under-run beam with the lamps at the tail. The box,
its rams and the side rails are scripts/peat_unit.py's (PU), which also
paints the sheet; the wheels, the frame rails and the lamps are
scripts/timber_unit.py's (TU). This file keeps the trailer's stations and
what each tier carries.

The origin is on the ground at the centre of the rear axle group; the box
runs from y -9.80 (front) to +2.90, the eye is at (0, -8.70, 1.25).
"""

import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(HERE))),
                                "scripts"))
import asset_build  # noqa: E402
import model_facts  # noqa: E402
import timber_unit as TU  # noqa: E402
import peat_unit as PU  # noqa: E402
import vehicle_build as VB  # noqa: E402
import vehicle_ids as vi  # noqa: E402

asset_build.check_toolchain()
ASSET = "turverekka"
PU.use(ASSET)
V = VB.VehicleAsset(ASSET, HERE, [(name, True) for name, _c in PU.VARIANTS], "plain",
                    "peat_trailer", preview_paint=(0.200, 0.040, 0.034))

G = TU.G
side = PU.side
EYE = (0.0, -8.70, 1.25)
AXLES = (-TU.AXLE_GAP, 0.0, TU.AXLE_GAP)
BODY = (-9.80, -9.80 + PU.LENGTH)         # the box: 12.70 m, to y 2.90
SWEEP = 1.76                              # the dolly's reach about the eye, under the box
RAIL_Y = (-6.85, 2.798)                   # the painted frame behind the dolly's sweep
RAIL_Z = (PU.FRAME_TOP - TU.RAIL_Z_H, PU.FRAME_TOP)
CROSS = (-6.80, -5.20, -3.60, -2.10, 0.67, 2.30)  # cross-members, y
RING = (0.52, 1.256, 1.268)               # the turntable's upper ring: radius, z from, to
SUB = (0.34, 0.44, -1.95, 1.95, 0.62)     # the bogie's dark hangers a side: |x|, y, z from
SIDE_RAIL = (-6.80, -2.05)                # under-run rails, y
SIDE_POSTS = (-6.50, -4.45, -2.35)
LOCKER = (0.60, 1.19, -5.75, -4.70, 0.46, 1.00)   # the locker on the left: |x|, y, z
RAMS = (-6.30, -3.80, 2.25)               # the tipping rams on the right, y
PIVOTS = (-6.30, -3.80, 2.25)             # the pivots' outriggers on the left
CARRIER = (1.21, 2.60, 2.696, 0.90, 1.026)   # the lamp carrier: |x|, y, z
TAIL = (0.46, 2.80, 2.86, 1.16)           # the frame's painted end: |x|, y, z from
HOUSING = (2.70, 2.90, 0.95, 1.15)        # lamp housings: y, z; the lens band below
LENS_Z = (1.00, 1.10)
BAR = (1.20, 2.83, 2.93, 0.42, 0.62)      # the under-run beam: |x|, y, z
BAR_ARMS = (0.34, 0.44, 2.70, 2.828)      # its hangers from the frame: |x|, y
PLATE_HW = 0.26
FLAP = (1.20, 2.86, 2.88, 0.14, 0.418)
# amber side markers under the floor rail: y
MARKERS = (-9.60, -6.65, -3.70, -0.75, 2.20)
MARKER = (1.262, 1.24, 0.12)              # |x| of the lens, z, length


def ring(cx, cy, r, z, n):
    return [(cx + r * math.cos(2 * math.pi * k / n), cy + r * math.sin(2 * math.pi * k / n), z)
            for k in range(n)]


def frame(B, level):
    y0, y1 = RAIL_Y
    z0, z1 = RAIL_Z
    if level >= 2:
        # one slab: the rails, the cross-members and the painted end
        TU.frame_rail(B, -TU.RAIL_X[1], TU.RAIL_X[1], y0, y1, z0, z1, y_ref=y0)
        return
    for sgn in (1, -1):
        xa, xb = side(sgn, *TU.RAIL_X)
        TU.frame_rail(B, xa, xb, y0, y1, z0, z1)
        if level == 0:
            xa, xb = side(sgn, SUB[0], SUB[1])
            TU.box((xa, SUB[2], SUB[4]), (xb, SUB[3], z0 - G), TU.DARK).emit(B)
            xa, xb = side(sgn, BAR_ARMS[0], BAR_ARMS[1])
            TU.box((xa, BAR_ARMS[2], BAR[3]), (xb, BAR_ARMS[3], z0 - G), TU.DARK).emit(B)
    if level == 0:
        # between the rails and under the box: LOD1 does without them
        xi = TU.RAIL_X[0] - G
        for y in CROSS:
            TU.box((-xi, y - 0.05, z0 + 0.04), (xi, y + 0.05, z1 - 0.04), TU.PAINT).emit(B)
        r, za, zb = RING
        TU.loft([ring(EYE[0], EYE[1], r, za, 16), ring(EYE[0], EYE[1], r, zb, 16)],
                TU.RING).emit(B)
        TU.box((-TAIL[0], TAIL[1], TAIL[3]), (TAIL[0], TAIL[2], z1), TU.PAINT).emit(B)
        TU.box((-CARRIER[0], CARRIER[1], CARRIER[3]), (CARRIER[0], CARRIER[2], CARRIER[4]),
               TU.PAINT).emit(B)


def rear(B, level):
    for sgn in (1, -1):
        cells = TU.rear_cells(sgn)
        if level <= 1:
            xa, xb = side(sgn, *TU.REAR_HOUSING)
            TU.lens_box(B, xa, xb, HOUSING[0], HOUSING[1], HOUSING[2], HOUSING[3], LENS_Z,
                        cells, TU.HOUSING)
        else:
            TU.lens_box(B, min(c[0] for c in cells), max(c[1] for c in cells), HOUSING[0],
                        HOUSING[1], LENS_Z[0], LENS_Z[1], LENS_Z, cells, TU.HOUSING)
    if level <= 1:
        TU.lens_box(B, -BAR[0], BAR[0], BAR[1], BAR[2], BAR[3], BAR[4],
                    (BAR[3] + 0.03, BAR[4] - 0.03), [(-PLATE_HW, PLATE_HW, TU.PLATE)], TU.ALU)
    else:
        TU.box((-BAR[0], BAR[1], BAR[3]), (BAR[0], BAR[2], BAR[4]), TU.ALU).emit(B)
    TU.box((-FLAP[0], FLAP[1], FLAP[3]), (FLAP[0], FLAP[2], FLAP[4]), TU.FLAP).emit(B)


def fittings(B, level):
    """Between the dolly's sweep and the bogie: under-run rails both sides,
    the locker on the left, the rams on the right and the pivots on the
    left. The hoses' couplings on the front wall are painted: a box there
    would move one tier's plan box."""
    for sgn in (1, -1):
        PU.side_guard(B, sgn, SIDE_RAIL[0], SIDE_RAIL[1], SIDE_POSTS if level == 0 else (),
                      level)
    if level == 2:
        return
    x0, x1, y0, y1, z0, z1 = LOCKER
    TU.box((x0, y0, z0), (x1, y1, z1), TU.ALU).emit(B)
    for y in RAMS:
        PU.ram(B, y, level, RAIL_Z[0] + 0.06)
    if level == 0:
        for y in PIVOTS:
            PU.pivot(B, y)


def build_lod(level):
    B, pieces = TU.new(), []
    PU.body(B, level, *BODY)
    if level <= 2:
        frame(B, level)
        rear(B, level)
        fittings(B, level)
        TU.bogie(B, pieces, level, AXLES)
        if level <= 1:
            PU.hinge(B, *BODY)
            x, z, ln = MARKER
            for y in MARKERS:
                for sgn in (1, -1):
                    TU.marker(B, x, y, z, sgn, level, size=(ln, 0.05))
        if level == 0:
            PU.door_bars(B, BODY[1])
    else:
        # a dark bogie block, its wheels painted on its sides and the tail's
        # lamps and beam on its end, the frame as one slab, under the box
        yb = AXLES[0] - TU.MUD_REACH
        pic = TU.K(uv=lambda co: TU.at("far_bogie", co[1] - yb, co[2], TU.FPPM))
        back = TU.K(uv=lambda co: TU.at("far_rear", TU.HWID - co[0], co[2], TU.FPPM))
        TU.box((-TU.HWID, yb, 0.0), (TU.HWID, BAR[2], RAIL_Z[0] - G),
               {"all": TU.DARK, "x0": pic, "x1": pic, "y1": back}).emit(B)
        TU.frame_rail(B, -TU.RAIL_X[1], TU.RAIL_X[1], RAIL_Y[0], RAIL_Y[1], RAIL_Z[0], RAIL_Z[1],
                      y_ref=RAIL_Y[0])
    problems = TU.check_solids(B, "LOD%d body" % level)
    if problems:
        raise ValueError("\n".join(problems))
    return [VB.Piece("body", B)] + pieces


def check_layout():
    problems = PU.check_regions()
    z0, z1 = vi.CLASSES["peat_trailer"]["z"]
    _length, width, height = vi.CLASSES["peat_trailer"]["box"]
    if -BODY[0] > z1 - 0.03 or -max(BODY[1] + 0.028, BAR[2]) < z0 + 0.03:
        problems.append("the box or the beam leaves the class box along the body")
    if PU.ZT > height or PU.ZT < height - 0.05 or 2 * PU.HW > width or 2 * PU.HW < width - 0.05:
        problems.append("the box is not the class's height and width, or just under")
    if abs(sum(AXLES)) > 1e-9:
        problems.append("the origin is not the centre of the axle group")
    if EYE != tuple(vi.to_build(vi.COUPLING["peat_trailer"]["eye"])):
        problems.append("the eye is not the class's")
    if RING[1] < EYE[2] + 0.005 or RING[2] > PU.Z0 - G + 1e-9:
        problems.append("the turntable's upper ring is not between the eye's plane and the box")
    # nothing of the body below the eye's plane within the dolly's sweep
    low = min(RAIL_Y[0], SIDE_RAIL[0], LOCKER[2], min(RAMS) - 0.1, min(PIVOTS) - 0.05,
              AXLES[0] - TU.MUD_REACH)
    if low < EYE[1] + SWEEP + 0.05:
        problems.append("the frame, a rail, the locker or a ram stands inside the dolly's sweep")
    if MARKER[1] - 0.025 < 1.10:
        problems.append("a marker hangs into the dolly's guards")
    if any(abs(y - a) < TU.MUD_REACH + 0.12 for y in RAMS + PIVOTS for a in AXLES) or \
            any(abs(y - q) < 0.16 for y in RAMS for q in SIDE_POSTS):
        problems.append("a ram or a pivot stands in a wheel or its guard")
    if SIDE_RAIL[1] > AXLES[0] - TU.MUD_REACH - 0.02 or FLAP[1] < AXLES[-1] + TU.MUD_REACH + 0.02:
        problems.append("a side rail or the flap reaches the bogie's guards")
    if max(HOUSING[3], CARRIER[4]) > PU.Z0 - 0.01 or HOUSING[1] > BODY[1] + 0.03:
        problems.append("the tail's lamps reach the box's underside or stand past its doors")
    ys = list(MARKERS)
    if max(b - a for a, b in zip(ys, ys[1:])) > 3.2:
        problems.append("side markers more than 3.2 m apart")
    return problems


def build_all():
    return V.build_all(check_layout, build_lod)


def facts():
    """The inside of the box, its door the rear one, which is the only
    door; the eye over the dolly's turntable."""
    return {"cargo": PU.cargo(*BODY), "doors": [PU.rear_door(BODY[1])],
            "coupling": model_facts.coupling(eye=EYE)}


if __name__ == "__main__":
    V.main(build_all, facts)
