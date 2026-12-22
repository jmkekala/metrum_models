# SPDX-License-Identifier: GPL-3.0-or-later

"""puutavara_auto: a Finnish timber truck with a folded crane, all four tiers.

    python3 cab_atlas.py export
    blender --background --python build.py

The leading unit of the timber combination (CLAUDE.md, The timber
combination): a three-axle truck, one steered front axle and two driven
twin axles, with a high-roof cab, a headboard, two bunks with their
stanchion pairs, one bundle of saw logs as the load part, and a timber
crane folded upright at the tail (column, main boom up, outer boom down,
closed grapple), which is body and stays when the load is hidden. The
dolly's eye is pinned at the tow point under the tail, (0, 4.60, 0.90).

The atlas, the twin wheels, the bunks, the rear lamps and the logs are
scripts/timber_unit.py's (TU); the cab, its steered axle, front lamps and
mirrors are scripts/truck_cab.py's (TC); cab_atlas.py (L) paints the sheet.
This file keeps the truck's stations, the chassis, the crane and what each
tier carries. Every solid is closed and apart from its
neighbours by TU.G.

The origin is on the ground at the centre of the plan box; the body runs
from y -4.975 (front) to +4.975.
"""

import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(HERE))),
                                "scripts"))
import asset_build  # noqa: E402
import model_facts  # noqa: E402
import timber_unit as TU  # noqa: E402
import vehicle_build as VB  # noqa: E402
import vehicle_ids as vi  # noqa: E402
import truck_cab as TC  # noqa: E402
import cab_atlas as L  # noqa: E402

asset_build.check_toolchain()
ASSET = L.ASSET
V = VB.VehicleAsset(ASSET, HERE, [("plain", True)], "plain", "timber_truck",
                    preview_paint=(0.050, 0.125, 0.240))

G = TU.G
TOW = (0.0, 4.60, 0.90)
TAIL = 4.975
AXLES = (1.70, 1.70 + TU.AXLE_GAP)        # the driven pair
BUNDLE = (-2.35, 3.15)                    # the logs' envelope
BUNKS = tuple(BUNDLE[0] + p for p in TU.FAR_POSTS[:2])   # where the far picture has posts
HEADBOARD = (1.20, -2.56, -2.50, 1.522, 3.62)
CHASSIS = (-2.67, 4.52, 0.80, 1.08)       # the dark chassis rails: y, z
SUB_Y = (-2.60, 4.828)                    # the painted subframe on them
SUB_Z = ((1.082, 1.298), (1.30, 1.52))    # its two rails; the bunks stand on the upper
CROSS = (-2.40, -0.50, 1.00, 3.60, 4.75)
HANGER = (0.34, 0.44, 1.15, 3.59, 0.60)
TANK = (0.52, 1.20, -2.25, -0.95, 0.46, 1.04)     # x, y, z
BOX_R = (0.52, 1.18, -2.25, -1.55, 0.50, 1.04)    # the battery box on the right
TANK_R = (0.60, 1.15, -1.45, -0.95, 0.55, 1.00)
SIDE_RAIL = (1.20, 1.23, -0.75, 1.10)
SIDE_RAIL_Z = ((0.50, 0.60), (0.80, 0.90))
SIDE_POSTS = (-0.55, 0.90)
COUPLING = (0.328, 4.40, 4.52, 0.78, 1.078)       # the cross-member over the jaw
JAW = (0.09, 4.522, 4.548, 0.82, 0.98)
CARRIER = (1.21, 4.83, 4.873, 1.03, 1.21)
HOUSING = (4.875, TAIL, 1.02, 1.22)       # rear lamp housings: y, z; all above the drawbar
LENS_Z = (1.07, 1.17)
PLATE = (0.30, 4.875, 4.90, 1.05, 1.19)
FLAP = (0.66, 1.24, 3.60, 3.62, 0.14, 0.72)
# amber side markers: y, |x| of the lens, z, length, depth
MARKERS = ((-2.84, 1.26, 0.95, 0.12, 0.008), (SIDE_POSTS[0], 1.25, 0.85, 0.12, 0.018),
           (BUNKS[1], TU.BUNK_X + 0.02, 1.632, 0.10, 0.018), (4.94, 1.24, 1.12, 0.06, 0.018))
# the crane, on the centre line behind the load
CRANE_Y = 4.15
BEAM = (1.22, 3.98, 4.32, 1.524, 1.74)
LEG = (1.06, 1.22, 4.03, 4.27, 0.66, 1.522)
PAD = (1.02, 1.24, 3.99, 4.31, 0.60, 0.658)
SLEW = (0.26, 1.742, 2.02)
COLUMN = (0.14, 4.02, 4.28, 2.022, 2.60)
HEAD = (0.15, 3.98, 4.32, 2.602, 2.80)
MAIN = ((4.13, 2.84), (4.42, 3.98), (0.13, 0.11), 0.11)     # from, to (y, z), half depths, |x|
KNUCKLE = (0.14, 4.30, 4.80, 4.016, 4.13)
OUTER = ((4.68, 3.985), (4.80, 2.30), (0.10, 0.085), 0.09)
LINK = (0.06, 4.74, 4.86, 2.07, 2.29)
YOKE = (0.24, 4.67, 4.93, 1.99, 2.068)
TINE = ((0.19, 1.96), (0.37, 1.72), (0.06, 1.44))           # a tine in (x, z), closed
TINE_Y = (4.69, 4.91)
CYL = ((4.00, 2.04), (4.18, 2.886), (4.30, 3.45), 0.215)    # foot, gland, eye (y, z); |x|
FAR_APEX = ((4.50, 4.10), (4.72, 4.10))  # LOD2's boom tops, without the knuckle
CRANE_TOP = KNUCKLE[4]

CR = TU.K("crane")
side = TC.side


def unit(v):
    v = np.asarray(v, float)
    return v / np.linalg.norm(v)


# ================================================================ chassis
def octagon(x0, x1, z0, z1, c, y):
    return [(x0 + c, y, z0), (x1 - c, y, z0), (x1, y, z0 + c), (x1, y, z1 - c),
            (x1 - c, y, z1), (x0 + c, y, z1), (x0, y, z1 - c), (x0, y, z0 + c)]


def chassis(B, level):
    """The dark chassis rails with the coupling's cross-member and jaw
    ahead of the tow point, the painted subframe, the tanks and the
    under-run rails."""
    cy0, cy1, cz0, cz1 = CHASSIS
    hx, y0, y1, z0, z1 = COUPLING
    if level == 2:
        TU.box((-TU.RAIL_X[1], cy0, cz0), (TU.RAIL_X[1], cy1, cz1), TU.DARK).emit(B)
        # the subframe's two rails as one slab, the frame picture over its height
        za, zb = SUB_Z[0][0], SUB_Z[1][1]
        pic = TU.K(uv=lambda co: TU.at("frame_side", co[1] - SUB_Y[0],
                                       (co[2] - za) * TU.RAIL_Z_H / (zb - za)), paint=True)
        TU.box((-TU.RAIL_X[1], SUB_Y[0], za), (TU.RAIL_X[1], CARRIER[2], zb),
               {"all": TU.PAINT, "x0": pic, "x1": pic}).emit(B)
    else:
        for sgn in (1, -1):
            xa, xb = side(sgn, *TU.RAIL_X)
            TU.box((xa, cy0, cz0), (xb, cy1, cz1), TU.DARK).emit(B)
            for za, zb in SUB_Z:
                TU.frame_rail(B, xa, xb, SUB_Y[0], SUB_Y[1], za, zb)
            if level == 0:
                xa, xb = side(sgn, HANGER[0], HANGER[1])
                TU.box((xa, HANGER[2], HANGER[4]), (xb, HANGER[3], cz0 - G), TU.DARK).emit(B)
        xi = TU.RAIL_X[0] - G
        za, zb = SUB_Z[1]
        for y in (CROSS if level == 0 else CROSS[::4]):
            TU.box((-xi, y - 0.05, za + 0.04), (xi, y + 0.05, zb - 0.04), TU.PAINT).emit(B)
        TU.box((-hx, y0, z0), (hx, y1, z1), TU.DARK).emit(B)
        TU.box((-JAW[0], JAW[1], JAW[3]), (JAW[0], JAW[2], JAW[4]), TU.RING).emit(B)
        TU.box((-CARRIER[0], CARRIER[1], CARRIER[3]), (CARRIER[0], CARRIER[2], CARRIER[4]),
               TU.PAINT).emit(B)
    # the tank on the left, the battery box and a smaller tank on the right
    x0, x1, y0, y1, z0, z1 = TANK
    if level == 0:
        TU.loft([octagon(x0, x1, z0, z1, 0.10, y) for y in (y0, y1)], TU.ALU).emit(B)
        x0, x1, y0, y1, z0, z1 = TANK_R
        TU.loft([octagon(-x1, -x0, z0, z1, 0.10, y) for y in (y0, y1)], TU.ALU).emit(B)
    else:
        TU.box((x0, y0, z0), (x1, y1, z1), TU.ALU).emit(B)
    x0, x1, y0, y1, z0, z1 = BOX_R
    TU.box((-x1, y0, z0), (-x0, y1 if level == 0 else TANK[3], z1), TU.DARK).emit(B)
    if level == 2:
        return
    xa_, xb_, y0, y1 = SIDE_RAIL
    for sgn in (1, -1):
        xa, xb = side(sgn, xa_, xb_)
        for za, zb in SIDE_RAIL_Z:
            TU.box((xa, y0, za), (xb, y1, zb), TU.ALU).emit(B)
        for y in SIDE_POSTS:
            pa, pb = side(sgn, 1.14, xa_ - G)
            TU.box((pa, y - 0.035, SIDE_RAIL_Z[0][0]), (pb, y + 0.035, 0.98), TU.DARK).emit(B)
            if level == 0:
                aa, ab = side(sgn, TU.RAIL_X[1] + G, xa_ - G)
                TU.box((aa, y - 0.035, 0.982), (ab, y + 0.035, cz1 - G), TU.DARK).emit(B)
        xa, xb = side(sgn, FLAP[0], FLAP[1])
        TU.box((xa, FLAP[2], FLAP[4]), (xb, FLAP[3], FLAP[5]), TU.FLAP).emit(B)


def rear(B, level):
    """The lamp housings on the frame's end, over the drawbar's sweep, and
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


def headboard(B):
    hx, y0, y1, z0, z1 = HEADBOARD
    pic = TU.K(uv=lambda co: TU.at("headboard", co[0] - L.HEAD_X0, co[2] - L.HEAD_Z0, L.HPPM))
    TU.box((-hx, y0, z0), (hx, y1, z1), {"all": TU.GALV, "y0": pic, "y1": pic}).emit(B)


# ================================================================ the crane
def ribbon(points, half, a0, a1, k, plane="yz"):
    """A bar bent through *points* of a plane, *half* thick either side of
    them (one figure, or one a point), from a0 to a1 across the plane: a
    boom in "yz" (across x), a grapple's tine in "xz" (across y)."""
    pts = [np.asarray(p, float) for p in points]
    hs = list(half) if isinstance(half, (list, tuple)) else [half] * len(pts)
    rings = []
    for i, p in enumerate(pts):
        d0 = unit(p - pts[i - 1]) if i else unit(pts[1] - p)
        d1 = unit(pts[i + 1] - p) if i < len(pts) - 1 else d0
        d = unit(d0 + d1)
        nrm = np.array((-d[1], d[0])) * hs[i] / max(float(np.dot(d, d0)), 0.5)
        a, b = p - nrm, p + nrm
        if plane == "yz":
            rings.append([(a0, a[0], a[1]), (a0, b[0], b[1]), (a1, b[0], b[1]), (a1, a[0], a[1])])
        else:
            rings.append([(a[0], a0, a[1]), (b[0], a0, b[1]), (b[0], a1, b[1]), (a[0], a1, a[1])])
    return TU.loft(rings, k)


def prism(cx, cy, r, z0, z1, n, k):
    return TU.loft([[(cx + r * math.cos(2 * math.pi * i / n), cy + r * math.sin(2 * math.pi * i / n),
                      z) for i in range(n)] for z in (z0, z1)], k)


def tri_bar(p0, p1, half, hx, k):
    """A boom as a three-sided bar from p0 to p1 (y, z): its back the full
    depth, its front an edge."""
    p0, p1 = np.asarray(p0, float), np.asarray(p1, float)
    d = unit(p1 - p0)
    nrm = np.array((-d[1], d[0]))
    return TU.loft([[(-hx, q[0] + nrm[0] * h, q[1] + nrm[1] * h),
                     (hx, q[0] + nrm[0] * h, q[1] + nrm[1] * h),
                     (0.0, q[0] - nrm[0] * h, q[1] - nrm[1] * h)]
                    for q, h in ((p0, half[0]), (p1, half[1]))], k)


def crane(B, level):
    """The timber crane folded upright at the tail: a stabiliser beam with
    its legs raised, the slewing column, the main boom up to the knuckle,
    the outer boom down behind it and the closed grapple under its tip."""
    hx, y0, y1, z0, z1 = BEAM
    TU.box((-hx, y0, z0), (hx, y1, z1), CR).emit(B)
    if level <= 1:
        for sgn in (1, -1):
            xa, xb = side(sgn, LEG[0], LEG[1])
            TU.box((xa, LEG[2], LEG[4]), (xb, LEG[3], LEG[5]), CR).emit(B)
            if level == 0:
                xa, xb = side(sgn, PAD[0], PAD[1])
                TU.box((xa, PAD[2], PAD[4]), (xb, PAD[3], PAD[5]), TU.ALU).emit(B)
        prism(0.0, CRANE_Y, SLEW[0], SLEW[1], SLEW[2], (8, 6)[level], CR).emit(B)
        hx, y0, y1, z0, z1 = COLUMN
        TU.box((-hx, y0, z0), (hx, y1, z1), CR).emit(B)
        hx, y0, y1, z0, z1 = HEAD
        TU.box((-hx, y0, z0), (hx, y1, z1), CR).emit(B)
    else:
        hx, y0, y1, _z0, z1 = HEAD
        TU.box((-hx, y0, SLEW[1]), (hx, y1, z1), CR).emit(B)
    p0, p1, half, hx = MAIN
    q0, q1, qhalf, qx = OUTER
    if level <= 1:
        ribbon([p0, p1], half, -hx, hx, CR).emit(B)
        kx, y0, y1, z0, z1 = KNUCKLE
        TU.box((-kx, y0, z0), (kx, y1, z1), TU.DARK).emit(B)
        ribbon([q0, q1], qhalf, -qx, qx, CR).emit(B)
    else:
        # the two booms as three-sided bars that meet under the knuckle's top
        tri_bar(p0, FAR_APEX[0], half, hx, CR).emit(B)
        tri_bar(q1, FAR_APEX[1], qhalf[::-1], qx, CR).emit(B)
    hx, y0, y1, z0, z1 = YOKE
    if level == 2:
        # the grapple as one closed claw under the boom's tip
        TU.box((-TINE[1][0], TINE_Y[0], TINE[2][1]), (TINE[1][0], TINE_Y[1], LINK[4]),
               TU.RING).emit(B)
        return
    TU.box((-LINK[0], LINK[1], LINK[3]), (LINK[0], LINK[2], LINK[4]), TU.DARK).emit(B)
    TU.box((-hx, y0, z0), (hx, y1, z1), TU.RING).emit(B)
    for sgn in (1, -1):
        ribbon([(sgn * x, z) for x, z in TINE], (0.035, 0.035, 0.025), TINE_Y[0], TINE_Y[1],
               TU.RING, plane="xz").emit(B)
        foot, gland, eye, cx = CYL
        if level == 0:
            ribbon([foot, gland], 0.045, sgn * cx - 0.045, sgn * cx + 0.045, TU.DARK).emit(B)
            rod = tuple(np.asarray(gland) + 0.004 * unit(np.subtract(eye, gland)))
            ribbon([rod, eye], 0.022, sgn * cx - 0.022, sgn * cx + 0.022, TU.ALU).emit(B)
        else:
            ribbon([foot, eye], 0.04, sgn * cx - 0.04, sgn * cx + 0.04, TU.DARK).emit(B)
    if level == 0:
        # the operator's seat beside the column's head
        TU.box((0.28, 3.97, 2.50), (0.70, 4.33, 2.55), CR).emit(B)
        TU.box((0.32, 3.99, 2.552), (0.66, 4.25, 2.63), TU.RUBBER).emit(B)
        TU.box((0.32, 4.262, 2.552), (0.66, 4.33, 3.02), TU.RUBBER).emit(B)


def crane_far():
    """The far tier's crane: its outline from the side as a three-sided
    plate on the deck."""
    prof = [(BEAM[1], TU.BUNK_Z[1] + G), (TINE_Y[1], TU.BUNK_Z[1] + G), (4.50, CRANE_TOP)]
    return TU.loft([[(x, y, z) for y, z in prof] for x in (-0.25, 0.25)], CR)


# ================================================================ tiers
def build_lod(level):
    B, pieces, Lb = TU.new(), [], TU.new()
    out = []
    if level <= 2:
        C = TU.new()
        TC.cab_shell(level).emit(C)
        TC.cab_foot(level).emit(C)
        problems = TU.check_solids(C, "LOD%d cab" % level)
        TC.front_lamps(B, level)
        TC.cab_under(B, level)
        TC.front_axle(B, pieces, level)
        chassis(B, level)
        rear(B, level)
        headboard(B)
        TU.bogie(B, pieces, level, AXLES, first_part=3)
        for y in BUNKS:
            if level <= 1:
                TU.bunk(B, y, level)
            else:
                TU.box((-TU.BUNK_X, y - TU.BUNK_T / 2, TU.BUNK_Z[0]),
                       (TU.BUNK_X, y + TU.BUNK_T / 2, TU.BUNK_Z[1]), TU.BUNK_K).emit(B)
                for sgn in (1, -1):
                    TU.spike(B, y, sgn)
        if level <= 1:
            for y, x, z, ln, depth in MARKERS:
                for sgn in (1, -1):
                    TU.marker(B, x, y, z, sgn, level, size=(ln, 0.05), depth=depth)
        crane(B, level)
        TU.Bundle(BUNDLE[0], BUNDLE[1]).build(Lb, level)
        out.append(VB.Piece("body", TC.soften(C, "cab") if level <= 1 else C))
    else:
        # a dark chassis block with its wheels painted on, a deck painted on
        # its sides, the cab's outline, two pairs of pointed posts, the
        # crane's outline and the load as one box
        problems = []
        pic = TU.K(uv=lambda co: TU.at("far_truck", co[1] - L.FAR_Y0, co[2], TU.FPPM))
        back = TU.K(uv=lambda co: TU.at("far_rear", co[0] + TU.HWID, co[2], TU.FPPM))
        TU.box((-TU.HWID, L.FAR_Y0, 0.0), (TU.HWID, TAIL, SUB_Z[0][1]),
               {"all": TU.DARK, "x0": pic, "x1": pic, "y1": back}).emit(B)
        TU.box((-TU.BUNK_X, TC.CAB_BACK + G, SUB_Z[1][0]), (TU.BUNK_X, TAIL, TU.BUNK_Z[1]),
               {"all": TU.PAINT, "z0": TU.BUNKDARK, "z1": TU.BUNKDARK}).emit(B)
        TC.cab_far(SUB_Z[1][0]).emit(B)
        for y in BUNKS:
            for sgn in (1, -1):
                TU.spike(B, y, sgn)
        crane_far().emit(B)
        TU.far_load(Lb, BUNDLE[0], BUNDLE[1])
    problems += TU.check_solids(B, "LOD%d body" % level) + TU.check_solids(Lb, "LOD%d load" % level)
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
    return out + [VB.Piece("body", B)] + pieces + [VB.Piece("load", Lb)]


# ================================================================ checks
def check_layout():
    problems = L.check_regions()
    length, _width, height = vi.CLASSES["timber_truck"]["box"]
    if abs(TC.TIP + TAIL) > 1e-9 or TAIL - TC.TIP > length - 0.03 or TAIL - TC.TIP < length - 0.10:
        problems.append("the body is not centred on the origin and 9.90 to 9.97 m long")
    if max(CRANE_TOP, TU.STANCHION_TOP, float(TU.heap(0.0)) + 0.05, TC.BAR[4]) > height - 0.01:
        problems.append("crane, stanchions, logs or cab over %.2f m" % height)
    if abs(BUNDLE[1] - BUNDLE[0] - 5.5) > 0.05 or BUNDLE[1] - BUNDLE[0] > TU.FAR_RUNS[0][1]:
        problems.append("the bundle is not about 5.5 m, or longer than the far picture's run")
    if BUNDLE[0] < HEADBOARD[2] + 0.05 or BUNDLE[1] > BEAM[1] - 0.5 or \
            BUNDLE[1] > CYL[0][0] - 0.5:
        problems.append("the logs do not clear the headboard or the crane")
    if sum(1 for b in BUNKS if BUNDLE[0] + 0.4 < b < BUNDLE[1] - 0.4) < 2:
        problems.append("the bundle lies on fewer than two bunks")
    if TU.BUNK_Z[0] < SUB_Z[1][1] + G - 1e-9 or BEAM[3] < SUB_Z[1][1] + G - 1e-9:
        problems.append("the bunks or the crane sink into the subframe")
    # the drawbar turns about the tow point in the band z 0.72 to 0.99: its
    # ring reaches 0.04 m ahead of the point, and nothing of the truck
    # behind that may stand in the band
    band = (0.72, 0.99)
    if JAW[2] > TOW[1] - 0.05 or COUPLING[2] > TOW[1] - 0.05 or CHASSIS[1] > TOW[1] - 0.05:
        problems.append("the jaw, the cross-member or a chassis rail reaches the eye's sweep")
    if min(HOUSING[2], CARRIER[3], PLATE[3], SUB_Z[0][0]) < band[1] + 0.01:
        problems.append("the tail stands in the drawbar's band, under z %.2f" % (band[1] + 0.01))
    if abs((JAW[3] + JAW[4]) / 2 - TOW[2]) > 1e-9 or TOW != tuple(
            vi.to_build(vi.COUPLING["timber_truck"]["tow"])):
        problems.append("the jaw is not at the class's tow point")
    if max(LEG[3], PAD[3]) > TOW[1] - 0.05 and min(LEG[4], PAD[4]) < band[1]:
        problems.append("a stabiliser leg stands in the drawbar's sweep")
    problems += TC.check_cab()
    if AXLES[1] + TU.MUD_REACH > min(FLAP[2], LEG[2]) - 0.02:
        problems.append("the rear guards reach the flap or the crane's leg")
    ys = [m[0] for m in MARKERS]
    if ys[0] - TC.TIP > 3.0 or max(b - a_ for a_, b in zip(ys, ys[1:])) > 3.2:
        problems.append("side markers more than 3.2 m apart")
    return problems


def build_all():
    return V.build_all(check_layout, build_lod)


def facts():
    """The space between the stanchions from the first bunk to the second;
    the two cab doors between the shut lines the atlas draws, on the cab's
    side; the tow point under the tail."""
    return {"cargo": TU.cargo(BUNKS[0] - TU.BUNK_T / 2, BUNKS[-1] + TU.BUNK_T / 2),
            "doors": model_facts.side_doors("front", TC.DOOR[0], TC.DOOR[1], TC.CAB_HW),
            "coupling": model_facts.coupling(tow=TOW)}


if __name__ == "__main__":
    V.main(build_all, facts)
