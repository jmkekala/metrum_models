# SPDX-License-Identifier: GPL-3.0-or-later

"""puutavara_peravaunu: the body of a Finnish timber trailer, all four tiers.

    python3 ../../../scripts/timber_unit.py export
    blender --background --python build.py

A slim painted ladder frame on a three-axle rear bogie of twin wheels, its
front riding on the dolly's turntable (vehicles/timber_dolly/
puutavara_etuteli) at the eye, five bunks with their stanchion pairs, side
under-run rails, a rear bar with lamp clusters, plate and flap, and two
bundles of saw logs end to end as the load part. The atlas, the wheels, the
bunks, the lamps and the logs are scripts/timber_unit.py's (TU); this file
keeps the trailer's stations and what each tier carries.

The origin is on the ground at the centre of the rear axle group; the body
runs from y -9.86 (front) to +2.60, the eye is at (0, -8.70, 1.25).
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
ASSET = "puutavara_peravaunu"
V = VB.VehicleAsset(ASSET, HERE, [("plain", True)], "plain", "timber_trailer",
                    preview_paint=(0.050, 0.125, 0.240))

G = TU.G
EYE = (0.0, -8.70, 1.25)
AXLES = (-TU.AXLE_GAP, 0.0, TU.AXLE_GAP)
RAIL_Y = (-9.78, 2.30)
RAIL_Z = (1.30, 1.30 + TU.RAIL_Z_H)       # the frame's top carries the bunks
CROSS = (-9.73, -8.05, -6.60, -5.05, -3.60, -2.10, 0.67, 2.24)   # cross-members, y
CROSS_LOD1 = (-9.73, -3.60)
RING = (0.52, 1.256, 1.298)               # the turntable's upper ring: radius, z from, to
BUNKS = (-8.95, -5.05, -2.35, -0.15, 2.00)
BUNDLES = ((-9.86, -3.80, False), (-3.50, 2.60, True))
SUB = (0.34, 0.44, -1.95, 1.95, 0.62)     # the bogie's dark hangers a side: |x|, y, z from
SUB_RAIL = (-2.10, 2.10, 1.10)            # the painted rail under the frame over the bogie
SIDE_RAIL = (1.20, 1.23, -6.60, -2.10)    # under-run rails: |x|, y
SIDE_RAIL_Z = ((0.50, 0.60), (0.80, 0.90))
SIDE_POSTS = (-6.30, -4.35, -2.40)
CARRIER = (1.21, 2.20, 2.316, 0.98, 1.128)   # the lamp carrier: |x|, y, z
TAIL = (0.46, 2.302, 2.42, 1.20)          # the frame's painted end: |x|, y, z from
HOUSING = (2.32, 2.42, 0.95, 1.15)        # lamp housings: y, z; the lens band below
LENS_Z = (1.00, 1.10)
BAR = (1.20, 2.40, 2.50, 0.50, 0.62)      # under-run bar: |x|, y, z
PLATE_HW = 0.26
FLAP = (1.20, 2.44, 2.46, 0.14, 0.498)
# amber side markers: (y, |x| of the lens, z, length)
MARKERS = ((BUNKS[0], TU.BUNK_X + 0.02, 1.632, 0.10), (-6.30, 1.25, 0.85, 0.12),
           (-3.30, 1.25, 0.85, 0.12), (BUNKS[3], TU.BUNK_X + 0.02, 1.632, 0.10),
           (2.37, 1.24, 1.05, 0.08))
LOD3_SPIKES = (BUNKS[0], BUNKS[2], BUNKS[4])


def side(sgn, a, b):
    return tuple(sorted((sgn * a, sgn * b)))


def ring(cx, cy, r, z, n):
    return [(cx + r * math.cos(2 * math.pi * k / n), cy + r * math.sin(2 * math.pi * k / n), z)
            for k in range(n)]


def frame(B, level):
    y0, y1 = RAIL_Y
    z0, z1 = RAIL_Z
    if level >= 2:
        # one slab: the rails, the cross-members and the painted end
        TU.frame_rail(B, -TU.RAIL_X[1], TU.RAIL_X[1], y0, TAIL[2], z0, z1, y_ref=y0)
        # and the bogie's rails as a block, so no daylight shows over the wheels
        TU.frame_rail(B, -TU.RAIL_X[1] + 0.01, TU.RAIL_X[1] - 0.01, SUB_RAIL[0], SUB_RAIL[1],
                      2 * TU.R_WHEEL + 0.068, z0 - G)
        return
    for sgn in (1, -1):
        xa, xb = side(sgn, *TU.RAIL_X)
        TU.frame_rail(B, xa, xb, y0, y1, z0, z1)
        TU.frame_rail(B, xa, xb, SUB_RAIL[0], SUB_RAIL[1], SUB_RAIL[2], z0 - G)
        xa, xb = side(sgn, SUB[0], SUB[1])
        TU.box((xa, SUB[2], SUB[4]), (xb, SUB[3], SUB_RAIL[2] - G), TU.DARK).emit(B)
        if level == 0:
            TU.box((xa, CARRIER[1], CARRIER[4] + G), (xb, y1 - G, z0 - G), TU.DARK).emit(B)
            TU.box((xa, 2.25, BAR[4] + G), (xb, BAR[1] - G, CARRIER[3] - G), TU.DARK).emit(B)
    xi = TU.RAIL_X[0] - G
    for y in (CROSS if level == 0 else CROSS_LOD1):
        TU.box((-xi, y - 0.05, z0 + 0.04), (xi, y + 0.05, z1 - 0.04), TU.PAINT).emit(B)
    r, za, zb = RING
    n = (16, 8)[level]
    TU.loft([ring(EYE[0], EYE[1], r, za, n), ring(EYE[0], EYE[1], r, zb, n)], TU.RING).emit(B)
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
        TU.lens_box(B, -BAR[0], BAR[0], BAR[1], BAR[2], BAR[3], BAR[4], (BAR[3], BAR[4]),
                    [(-PLATE_HW, PLATE_HW, TU.PLATE)], TU.ALU)
    else:
        TU.box((-BAR[0], BAR[1], BAR[3]), (BAR[0], BAR[2], BAR[4]), TU.ALU).emit(B)
    TU.box((-FLAP[0], FLAP[1], FLAP[3]), (FLAP[0], FLAP[2], FLAP[4]), TU.FLAP).emit(B)


def side_rails(B, level):
    xa_, xb_, y0, y1 = SIDE_RAIL
    for sgn in (1, -1):
        xa, xb = side(sgn, xa_, xb_)
        if level == 2:
            TU.box((xa, y0, SIDE_RAIL_Z[0][0]), (xb, y1, SIDE_RAIL_Z[1][1]), TU.ALU).emit(B)
            continue
        for za, zb in SIDE_RAIL_Z:
            TU.box((xa, y0, za), (xb, y1, zb), TU.ALU).emit(B)
        for y in SIDE_POSTS:
            pa, pb = side(sgn, 1.14, xa_ - G)
            if level == 1:
                # a three-sided post
                tri = [(pb if sgn > 0 else pa, y - 0.035), (pb if sgn > 0 else pa, y + 0.035),
                       (pa if sgn > 0 else pb, y)]
                TU.loft([[(px, py, SIDE_RAIL_Z[0][0]) for px, py in tri],
                         [(px, py, RAIL_Z[0] - G) for px, py in tri]], TU.DARK).emit(B)
                continue
            TU.box((pa, y - 0.035, SIDE_RAIL_Z[0][0]), (pb, y + 0.035, 1.20), TU.DARK).emit(B)
            if level == 0:
                aa, ab = side(sgn, TU.RAIL_X[1] + G, xa_ - G)
                TU.box((aa, y - 0.035, 1.202), (ab, y + 0.035, RAIL_Z[0] - G), TU.DARK).emit(B)


def bundles():
    return [TU.Bundle(y0, y1, flip, tag=k) for k, (y0, y1, flip) in enumerate(BUNDLES)]


def build_lod(level):
    B, pieces = TU.new(), []
    L = TU.new()
    if level <= 2:
        frame(B, level)
        rear(B, level)
        side_rails(B, level)
        TU.bogie(B, pieces, level, AXLES)
        for y in BUNKS:
            if level <= 1:
                TU.bunk(B, y, level)
            else:
                # a plain beam and a pointed post a side
                TU.box((-TU.BUNK_X, y - TU.BUNK_T / 2, TU.BUNK_Z[0]),
                       (TU.BUNK_X, y + TU.BUNK_T / 2, TU.BUNK_Z[1]), TU.BUNK_K).emit(B)
                for sgn in (1, -1):
                    TU.spike(B, y, sgn)
        if level <= 1:
            for y, x, z, ln in MARKERS:
                for sgn in (1, -1):
                    TU.marker(B, x, y, z, sgn, level, size=(ln, 0.05))
        for b in bundles():
            b.build(L, level)
    else:
        # a dark bogie block under a deck painted on its sides, three pairs
        # of pointed posts, and the load as one box
        yb = AXLES[0] - TU.MUD_REACH
        pic = TU.K(uv=lambda co: TU.at("far_bogie", co[1] + 1.92, co[2], TU.FPPM))
        back = TU.K(uv=lambda co: TU.at("far_rear", co[0] + TU.HWID, co[2], TU.FPPM))
        TU.box((-TU.HWID, yb, 0.0), (TU.HWID, BAR[2], RAIL_Z[0] - G),
               {"all": TU.DARK, "x0": pic, "x1": pic, "y1": back}).emit(B)
        TU.box((-TU.BUNK_X, RAIL_Y[0], RAIL_Z[0]), (TU.BUNK_X, TAIL[2], TU.BUNK_Z[1]),
               {"all": TU.PAINT, "z0": TU.BUNKDARK, "z1": TU.BUNKDARK}).emit(B)
        for y in LOD3_SPIKES:
            for sgn in (1, -1):
                TU.spike(B, y, sgn)
        TU.far_load(L, BUNDLES[0][0], BUNDLES[-1][1])
    problems = TU.check_solids(B, "LOD%d body" % level) + TU.check_solids(L, "LOD%d load" % level)
    if problems:
        raise ValueError("\n".join(problems))
    return [VB.Piece("body", B)] + pieces + [VB.Piece("load", L)]


def check_layout():
    problems = TU.check_regions()
    z0, z1 = vi.CLASSES["timber_trailer"]["z"]
    if -BUNDLES[0][0] > z1 - 0.03 or -BUNDLES[-1][1] < z0 + 0.03:
        problems.append("the load leaves the class box along the body")
    if TU.STANCHION_TOP > vi.LOAD_TOP - 0.01 or float(TU.heap(0.0)) + 0.05 > vi.LOAD_TOP:
        problems.append("stanchions or logs over %.2f m" % vi.LOAD_TOP)
    if abs(sum(AXLES)) > 1e-9:
        problems.append("the origin is not the centre of the axle group")
    if RING[1] < EYE[2] + 0.005 or RAIL_Z[0] < RING[2]:
        problems.append("the turntable's upper ring is not over the eye's plane")
    # nothing of the body below the eye's plane within the dolly's sweep
    sweep = math.hypot(1.20, TU.HWID)
    if SIDE_RAIL[2] < EYE[1] + sweep + 0.1 or AXLES[0] - TU.MUD_REACH < EYE[1] + sweep + 0.1:
        problems.append("a side rail or the bogie stands inside the dolly's sweep")
    if TU.BUNK_Z[0] < RAIL_Z[1] + G - 1e-9:
        problems.append("the bunks sink into the frame")
    if BUNKS[0] - TU.BUNK_T / 2 < BUNDLES[0][0] or BUNKS[-1] + TU.BUNK_T / 2 > BUNDLES[-1][1]:
        problems.append("a bunk stands beyond the load")
    for y0, y1, _f in BUNDLES:
        if sum(1 for b in BUNKS if y0 + 0.4 < b < y1 - 0.4) < 2:
            problems.append("a bundle lies on fewer than two bunks")
    ys = [m[0] for m in MARKERS]
    if max(b - a for a, b in zip(ys, ys[1:])) > 3.2:
        problems.append("side markers more than 3.2 m apart")
    return problems


def build_all():
    return V.build_all(check_layout, build_lod)


def facts():
    """The space between the stanchions from the first bunk to the last;
    no doors; the eye over the dolly's turntable."""
    return {"cargo": TU.cargo(BUNKS[0] - TU.BUNK_T / 2, BUNKS[-1] + TU.BUNK_T / 2),
            "doors": [], "coupling": model_facts.coupling(eye=EYE)}


if __name__ == "__main__":
    V.main(build_all, facts)
