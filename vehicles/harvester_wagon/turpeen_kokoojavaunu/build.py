# SPDX-License-Identifier: GPL-3.0-or-later

"""turpeen_kokoojavaunu: a peat works' collector-type harvester wagon, all
four tiers.

    python3 wagon_atlas.py export
    blender --background --python build.py

A mechanical harvester wagon of about 45 m3 behind the works' tractor
(vehicles/tractor/suotraktori): a tall eight-sided body on a tandem bogie
of four wide tyres, a rear hatch hinged at the roof, a steep cleated
conveyor from a low pickup with flared blades up to the body's front, two
small gauge wheels behind the pickup, a hydraulic tank and cabinet on the
right, and a single drawbar to the eye (EYE) that sits on the tractor's tow
point. Lamps low on the rear bar, amber lamps on the sides, striped width
plates behind the rear tyres.

The sizes are wagon_atlas.py's (L), the solids, wheels and lamp pods
peat_machine.py's (PM, beside the tractor's build.py) on
scripts/timber_unit.py's Solid: every solid is closed and keeps PM.G from
its neighbours. The origin is on the ground midway between the two axles;
the eye is at y -7.45 (front), the hatch's rear face at +1.65. Only the four
tyres stand on the ground: pickup and gauge wheels clear it.
"""

import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(ROOT, "vehicles", "tractor", "suotraktori"))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
import asset_build  # noqa: E402
import model_facts  # noqa: E402
import timber_unit as TU  # noqa: E402
import vehicle_build as VB  # noqa: E402
import vehicle_ids as vi  # noqa: E402
import peat_machine as PM  # noqa: E402
import wagon_atlas as L  # noqa: E402

asset_build.check_toolchain()
ASSET = L.ASSET
V = VB.VehicleAsset(ASSET, HERE, [("plain", True)], "plain", "harvester_wagon",
                    preview_paint=(0.150, 0.185, 0.085))

S, G = L.S, PM.G
EYE = (0.0, L.EYE_Y, L.EYE_Z)
RAIL_X = (0.76, 0.88)                     # the frame's two rails
RAIL_Z = (1.14, L.SECTION[0][1] - 2 * G)
RAIL_Y0 = -4.60
DRAWBAR_Z = (0.45, 0.56)                  # over the tractor's drawbar, under its links
PICKUP_HW = 1.15                          # the mouth, 2.30 wide
PICKUP_Y = (-6.00, -5.05)
PICKUP_Z = (0.10, 0.72, 0.60)             # foot, the hood's top, the top under the conveyor
HOOD_LIP = (0.58, 0.14)                   # the hood's front face to this height, then sloped this far
WING_TIP = (1.28, -6.25)
COVER = (-4.40, 0.455, 0.06)              # the conveyor's cover: from y, over the centre line, deep
HEAD = (0.80, 2.90, 3.95)                 # the conveyor's head on the body: |x|, z from, to
BAR_Y, BAR_Z, BAR_HW = (1.40, 1.50), (1.02, 1.26), 1.27
TOP = 4.45                                # the roof rails
LENS_D = 0.022
SIDE_LAMPS = (-2.80, 1.05)                # along the body, on its sides' foot

PAINT = S.k("paint", paint=True)
(DARK, DARK_TOP, GALV, GALV_TOP, STEEL, RUBBER, TYRE, GREY, GREY_TOP, TRIM, RIM, PLATE,
 GAUGE) = (S.k(n) for n in ("dark", "dark_top", "galv", "galv_top", "steel", "rubber", "tyre",
                            "grey", "grey_top", "trim", "rim", "plate", "gauge"))
Z_LOW, Z_FOLD, Z_UP = L.SECTION[0][1], L.SECTION[1][1], L.SECTION[2][1]


def sheets(k=1.0):
    """The body's kinds round its section, from the underside: the pictures
    by projection, u along the body scaled by *k*."""
    def along(co):
        return (co[1] - L.BODY_Y[0]) * k
    side = S.pic("side", along, lambda co: co[2] - Z_FOLD, True)
    upper = S.pic("upper", along, lambda co: (co[2] - Z_UP) * L.UP_LEN / (L.SECTION[3][1] - Z_UP))
    lower = S.pic("lower", along, lambda co: (co[2] - Z_LOW) * L.LOW_LEN / (Z_FOLD - Z_LOW))
    roof = S.pic("roof", along, lambda co: co[0] + L.SECTION[3][0] + 0.01)
    return (DARK, lower, side, upper, roof, upper, side, lower)


END = S.pic("end", lambda co: co[0] + L.SECTION[1][0], lambda co: co[2] - Z_FOLD, True)
BELT = S.pic("belt", lambda co: (co[1] - L.CONV_Y[0]) / math.cos(L.SLOPE),
             lambda co: co[0] + L.CONV_HW)


def ring(y, sec):
    (a, za), (b, zb), (c, zc), (d, zd) = sec
    return [(-a, y, za), (a, y, za), (b, y, zb), (c, y, zc), (d, y, zd), (-d, y, zd),
            (-c, y, zc), (-b, y, zb)]


def octa(r0, r1, kinds, cap0, cap1):
    """An eight-sided solid between two rings; each end in three bands:
    below the lower fold, between the folds, above the upper one."""
    sol = TU.Solid()
    for i in range(8):
        j = (i + 1) % 8
        sol.add([r0[i], r0[j], r1[j], r1[i]], kinds[i])
    for r, bands, rear in ((r0, cap0, False), (r1, cap1, True)):
        quads = ([r[0], r[1], r[2], r[7]], [r[7], r[2], r[3], r[6]], [r[6], r[3], r[4], r[5]])
        for q, k in zip(quads, bands):
            sol.add(q if rear else q[::-1], k)
    return sol


def side(sgn, a, b):
    return tuple(sorted((sgn * a, sgn * b)))


def conv_z(y):
    """The conveyor's centre line."""
    return L.CONV_Z0 + (y - L.CONV_Y[0]) * math.tan(L.SLOPE)


# ================================================================ body
def body(B, level):
    y0, y1 = L.BODY_Y
    ends = (DARK, END, GALV)
    octa(ring(y0, L.SECTION), ring(y1, L.SECTION), sheets(), ends, ends).emit(B)
    # the hatch, hinged at the roof
    kinds = (DARK, DARK, PAINT, GALV, GALV_TOP, GALV, PAINT, DARK)
    octa(ring(y1 + G, L.HATCH0), ring(L.REAR, L.HATCH1), kinds, (DARK, DARK, DARK), ends).emit(B)
    if level == 2:
        return
    hw, zr = L.SECTION[3]
    PM.dbox((-1.05, y1 - 0.12, zr + G), (1.05, y1, TOP), DARK, DARK_TOP).emit(B)
    for sgn in (1, -1):                  # the roof's edge rails, ledges for the dust
        xa, xb = side(sgn, hw - 0.08, hw)
        PM.dbox((xa, y0, zr + G), (xb, y1 - 0.12 - G, TOP), GALV, GALV_TOP).emit(B)
    if level == 0:
        for i in range(1, L.BAYS):
            y = y0 + L.BAY * i
            PM.dbox((G + 0.08 - hw, y - 0.03, zr + G), (hw - 0.08 - G, y + 0.03, TOP - 0.01),
                    GALV, GALV_TOP).emit(B)


def frame(B, level):
    y1 = L.BODY_Y[1] - 0.02
    for sgn in (1, -1):
        xa, xb = side(sgn, *RAIL_X)
        PM.dbox((xa, RAIL_Y0, RAIL_Z[0]), (xb, y1, RAIL_Z[1]), DARK).emit(B)
        if level == 2:
            continue
        # the bogie: a walking beam inside the two tyres, hung from the rail
        xa, xb = side(sgn, 1.18, 1.29)
        PM.dbox((xa, -0.95, 0.585), (xb, 0.95, 0.785), DARK, DARK_TOP).emit(B)
        xa, xb = side(sgn, *RAIL_X)
        PM.dbox((xa, -0.15, 0.76 + G), (xb, 0.15, RAIL_Z[0] - G), DARK).emit(B)
        PM.dbox((xa, y1 + G, RAIL_Z[0]), (xb, BAR_Y[0] - G, BAR_Z[1]), DARK).emit(B)
        # the conveyor's leg on the rail
        xa, xb = side(sgn, 0.76, 0.84)
        PM.dbox((xa, -4.04, RAIL_Z[1] + G), (xb, -3.96, 2.50), DARK).emit(B)
    if level <= 1:
        x = RAIL_X[0] - G
        PM.dbox((-1.18 + G, -0.10, 0.64), (1.18 - G, 0.10, 0.76), DARK).emit(B)
        PM.dbox((-x, RAIL_Y0, RAIL_Z[0]), (x, RAIL_Y0 + 0.12, 1.30), DARK, DARK_TOP).emit(B)
        PM.dbox((-x, y1 - 0.12, RAIL_Z[0]), (x, y1, 1.30), DARK).emit(B)
    if level == 0:
        PM.dbox((-x, -4.03, 2.26), (x, -3.97, 2.34), DARK).emit(B)
    # the rear bar under the hatch, and the width plates behind the tyres
    PM.dbox((-BAR_HW, BAR_Y[0], BAR_Z[0]), (BAR_HW, BAR_Y[1], BAR_Z[1]), DARK, DARK_TOP).emit(B)
    for sgn in (1, -1):
        xa, xb = side(sgn, BAR_HW + G, 1.98)
        TU.box((xa, 1.46, 0.98), (xb, 1.49, 1.30), {"all": TRIM, "y0": PLATE, "y1": PLATE}).emit(B)


def conveyor(B, level):
    (y0, y1), hw = L.CONV_Y, L.CONV_HW
    PM.beam([(0.0, y0, conv_z(y0)), (0.0, y1, conv_z(y1))], 2 * hw, 0.40, GALV, BELT).emit(B)
    if level <= 1:
        for sgn in (1, -1):              # the trough's side boards
            x, dz = sgn * (hw - 0.025), 0.312
            PM.beam([(x, y0, conv_z(y0) + dz), (x, y1, conv_z(y1) + dz)], 0.05, 0.22, GALV,
                    GALV_TOP).emit(B)
        ya, dz, h = COVER                # the covered upper run
        PM.beam([(0.0, ya, conv_z(ya) + dz), (0.0, y1, conv_z(y1) + dz)], 2 * hw, h, GALV,
                GALV_TOP).emit(B)
    hx, z0, z1 = HEAD
    PM.dbox((-hx, y1 + G, z0), (hx, L.BODY_Y[0] - G, z1), GALV, GALV_TOP).emit(B)


def pickup(B, level):
    hw, (y0, y1), (z0, z1, z2) = PICKUP_HW, PICKUP_Y, PICKUP_Z
    ym = L.CONV_Y[0]
    # the hood over the pickup drum, and the lower box the conveyor rises from
    if level == 2:
        PM.dbox((-hw, y0, z0), (hw, ym - G, z1), DARK, DARK_TOP).emit(B)
    else:
        prof = ((y0, z0), (ym - G, z0), (ym - G, z1), (y0 + HOOD_LIP[1], z1), (y0, HOOD_LIP[0]))
        TU.loft([[(x, y, z) for y, z in prof] for x in (-hw, hw)],
                lambda a, i: DARK_TOP if i in (2, 3) else DARK, DARK, DARK).emit(B)
    PM.dbox((-hw, ym + G, z0), (hw, y1, z2), DARK, DARK_TOP).emit(B)
    # the drawbar, a single beam to the eye
    zc, h = sum(DRAWBAR_Z) / 2.0, DRAWBAR_Z[1] - DRAWBAR_Z[0]
    PM.beam([(0.0, L.EYE_Y, zc), (0.0, y0 - G, zc)], 0.12, h, DARK, DARK_TOP).emit(B)
    if level == 2:
        return
    for sgn in (1, -1):
        # the flared blades of the mouth
        PM.beam([(sgn * 1.12, y0 - G, 0.33), (sgn * WING_TIP[0], WING_TIP[1], 0.33)], 0.04, 0.50,
                STEEL).emit(B)
        PM.beam([(sgn * 0.12, -6.90, zc), (sgn * 0.95, y0 - G, zc)], 0.08, h, DARK,
                DARK_TOP).emit(B)
        # the frame's struts down to the pickup
        PM.beam([(sgn * 0.82, RAIL_Y0 - G, 1.22), (sgn * 0.82, -5.30, 0.67)], 0.10, 0.12, DARK,
                DARK_TOP).emit(B)
        # a gauge wheel on its arm: body, clear of the ground
        PM.beam([(sgn * 0.98, y1 + G, 0.40), (sgn * 0.98, L.GAUGE_Y + 0.06, 0.40)], 0.06, 0.08,
                DARK).emit(B)
        xa, xb = side(sgn, 1.02, 1.24)
        PM.tube(0, (xa, L.GAUGE_Y, L.GAUGE_Z), xb - xa, L.GAUGE_R, (12, 8)[level], TYRE, GAUGE,
                GAUGE, smooth=True).emit(B)
    # the parking jack beside the drawbar, clear of the tractor's links
    PM.dbox((-0.16, -6.72, 0.16), (-0.06 - 2 * G, -6.64, 0.80), DARK, DARK_TOP).emit(B)
    if level == 0:
        PM.dbox((-1.10, -6.10, 0.06), (1.10, y0 - G, 0.20), STEEL).emit(B)


def tank(B, level):
    """The hydraulic tank and the cabinet on it, on the right."""
    y0, y1 = -4.25, -3.45
    PM.dbox((-1.50, y0, 1.302), (-0.90, y1, 1.80), GREY, GREY_TOP).emit(B)
    PM.dbox((-1.48, y0 + 0.02, 1.80 + G), (-0.92, -3.75, 2.42),
            PAINT, S.k("dark_top")).emit(B)
    if level <= 1:
        PM.dbox((-1.50, y0, 1.20), (-RAIL_X[1] - G, y1, 1.30), DARK).emit(B)
    if level == 0:
        PM.tube(2, (-1.20, -3.60, 1.80 + G), 0.08, 0.06, 8, TRIM).emit(B)


def lamps(B, level):
    d = LENS_D
    y = BAR_Y[1] + G + d
    z = sum(BAR_Z) / 2.0
    xs = L.SECTION[1][0] + G + d
    for sgn in (1, -1):
        ind = 4 if sgn > 0 else 5
        PM.lamp(B, S, 3, "red", (sgn * 1.14, y, z), "+y", 0.16, 0.12, level, d)
        PM.lamp(B, S, ind, "amber", (sgn * 0.95, y, z), "+y", 0.14, 0.12, level, d)
        for ys in SIDE_LAMPS:
            PM.lamp(B, S, ind, "amber", (sgn * xs, ys, Z_FOLD + 0.12), "+x" if sgn > 0 else "-x",
                    0.14, 0.07, level, d)


def wheels(pieces, level):
    part = 0
    for y in L.AXLES:
        for sgn in (1, -1):
            part += 1
            c = (sgn * L.X, y, L.R)
            if level <= 1:
                W = PM.wheel(S, level, sgn, L.R, L.HW, L.RIM, "wheel", "tread", dish=0.10)
                pieces.append(VB.Piece("wheel", W, part=part, centre=c, steer=False))
            else:
                W = PM.wheel(S, level, sgn, L.R, L.HW, L.RIM, "wheel", "tread", merged=True)
                pieces.append(VB.Piece("body", PM.placed(W, c)))


def far(B):
    """LOD3: the eight-sided body to the hatch's rear, the tyres as one
    slab, the conveyor and pickup as a wedge and the drawbar, which keeps
    the plan box."""
    y0 = L.BODY_Y[0]
    ends = (DARK, END, GALV)
    octa(ring(y0, L.SECTION), ring(L.REAR, L.SECTION), sheets(L.BODY_LEN / (L.REAR - y0)),
         ends, ends).emit(B)
    TU.box((-L.X - L.HW, L.AXLES[0] - L.R, 0.0), (L.X + L.HW, L.AXLES[1] + L.R, 2 * L.R),
           TYRE).emit(B)
    hw, ya, yb = L.CONV_HW, WING_TIP[1], y0 - G
    tri = [[(x, ya, 0.10), (x, yb, 0.10), (x, yb, 3.66)] for x in (-hw, hw)]
    TU.loft(tri, lambda a, i: GALV_TOP if i == 2 else DARK, DARK, DARK).emit(B)
    TU.box((-0.06, L.EYE_Y, DRAWBAR_Z[0]), (0.06, ya - G, DRAWBAR_Z[1]), DARK).emit(B)


def build_lod(level):
    B, pieces = PM.new(), []
    if level == 3:
        far(B)
    else:
        body(B, level)
        frame(B, level)
        conveyor(B, level)
        pickup(B, level)
        tank(B, level)
        lamps(B, level)
        wheels(pieces, level)
    problems = PM.check(B, "LOD%d body" % level)
    if problems:
        raise ValueError("\n".join(problems))
    return [VB.Piece("body", B)] + pieces


def check_layout():
    problems = S.problems()
    spec = vi.CLASSES["harvester_wagon"]
    if EYE != vi.to_build(vi.COUPLING["harvester_wagon"]["eye"]):
        problems.append("the eye is not the class's")
    if 2 * (L.X + L.HW) > spec["box"][1] or L.SECTION[1][0] + G + LENS_D > L.X + L.HW:
        problems.append("the tyres are wider than the class box, or a side lamp than the tyres")
    if L.REAR > -spec["z"][0] or -L.EYE_Y > spec["z"][1] or TOP > spec["box"][2]:
        problems.append("the wagon leaves the class box")
    if abs(sum(L.AXLES)) > 1e-9:
        problems.append("the origin is not midway between the axles")
    if L.X - L.HW < 1.29 + 0.015 or 2 * L.R > Z_LOW - 0.03:
        problems.append("a tyre is too near the bogie beam or the body's underside")
    tow = vi.COUPLING["tractor"]["tow"]
    if DRAWBAR_Z[0] < tow[1] - 0.07 + 0.015 or DRAWBAR_Z[1] > 0.665 - 0.015:
        problems.append("the drawbar does not pass between the tractor's drawbar and links")
    y1 = L.CONV_Y[1]
    if conv_z(y1) - 0.20 < HEAD[1] or conv_z(y1) + COVER[1] + COVER[2] / 2 > HEAD[2]:
        problems.append("the conveyor's end is not inside its head")
    if conv_z(L.CONV_Y[0]) - 0.20 < PICKUP_Z[2] + G:
        problems.append("the conveyor's foot is in the pickup")
    if L.GAUGE_Z - L.GAUGE_R < 0.03 or PICKUP_Z[0] < 0.05:
        problems.append("the pickup or a gauge wheel does not clear the ground")
    return problems


def build_all():
    return V.build_all(check_layout, build_lod)


def facts():
    """No cargo box and no doors; the eye on the drawbar's tip."""
    return {"cargo": None, "doors": [], "coupling": model_facts.coupling(eye=EYE)}


if __name__ == "__main__":
    V.main(build_all, facts)
