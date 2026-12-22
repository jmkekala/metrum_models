# SPDX-License-Identifier: GPL-3.0-or-later

"""suotraktori: a peat works' tractor on twin tyres, all four tiers.

    python3 tractor_atlas.py export
    blender --background --python build.py

A four-wheel-drive field tractor of about 200 hp as a peat works runs it:
twin tyres front and rear, a short hood with slatted side panels and a plain
mesh nose, a block of front ballast, a high glazed cab between the rear
mudguards with four work lamps along the front of its roof and four along
the rear, an amber beacon, an upright exhaust at the right front post,
mirrors, steps and tanks under the doors, and at the back the lower links, a
top link and the drawbar the harvester wagon's eye sits on (TOW).

The sizes are tractor_atlas.py's (L), the solids, wheels and lamp pods
peat_machine.py's (PM) on scripts/timber_unit.py's Solid: every solid is
closed and keeps PM.G from its neighbours. The origin is on the ground at
the centre of the plan box; the body runs from y -2.90 (front) to +2.90.
"""

import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(HERE))),
                                "scripts"))
import asset_build  # noqa: E402
import model_facts  # noqa: E402
import timber_unit as TU  # noqa: E402
import vehicle_build as VB  # noqa: E402
import vehicle_ids as vi  # noqa: E402
import peat_machine as PM  # noqa: E402
import tractor_atlas as L  # noqa: E402

asset_build.check_toolchain()
ASSET = L.ASSET
V = VB.VehicleAsset(ASSET, HERE, [("plain", True)], "plain", "tractor",
                    preview_paint=(0.115, 0.185, 0.245))

S, G = L.S, PM.G
TOW = (0.0, 2.60, 0.50)
BELLY = (0.30, -2.40, 2.30, 0.60, 1.10)   # |x|, y from, to, z from, to
AXLE_END_F = 0.55                         # short of a front wheel turned 35 degrees
LINK_X = 0.39                             # the lower links, inside the rear tyres
DOOR = (L.CAB_Y[0], 1.02)                 # the door's opening along the body
EXHAUST = (-0.88, -0.04)
BEACON = (0.40, 1.60)
BEACON_H = 0.17
WORK_X = (0.22, 0.56)
LENS_D = 0.03

PAINT = S.k("paint", paint=True)
(DARK, DARK_TOP, TRIM, TRIM_TOP, STEEL, RUBBER, ROOF, CAST, CAST_TOP, FARGLASS, EXHAUST_K,
 TYRE) = (S.k(n) for n in ("dark", "dark_top", "trim", "trim_top", "steel", "rubber", "roof",
                           "cast", "cast_top", "farglass", "exhaust", "tyre"))
HOOD_SIDE = S.pic("hood_side", lambda co: co[1] - L.NOSE, lambda co: co[2] - L.HOOD_Z0, True)
HOOD_TOP = S.pic("hood_top", lambda co: co[1] - L.NOSE, lambda co: co[0] + L.HOOD_HW, True)
NOSE = S.pic("nose", lambda co: co[0] + L.HOOD_HW, lambda co: co[2] - L.HOOD_Z0, True)
ROOF_TOP = S.pic("roof_top", lambda co: co[0] + L.ROOF_HW + 0.02, lambda co: co[1] - L.ROOF_Y[0])
FAR_SIDE = S.pic("far_cab", lambda co: co[1] - 0.0, lambda co: co[2] - 1.962)
FAR_END = S.pic("far_cab", lambda co: co[0] + 1.0, lambda co: co[2] - 1.962)
FENDER = TU.K(paint=True)                 # the strip, by its own UVs
GLASS = {"ws": 32, "side": 33, "door": 33, "rear": 37}


def glass(name):
    return S.k("glass_" + name, surface=GLASS[name])


def pane(name, inset, upto=1.0):
    return (upto, glass(name), S.reg["glass_" + name], inset)


def hexa(lo, hi, z0, z1, sides, bottom, top):
    """A solid between rectangle *lo* (x0, x1, y0, y1) at z0 and *hi* at
    z1. *sides* (front, left, rear, right): a K, or panes [(upto, glass K,
    rect, inset), ...] along the side's foot, each a pane in a frame."""
    (ax0, ax1, ay0, ay1), (bx0, bx1, by0, by1) = lo, hi
    p = [(ax0, ay0, z0), (ax1, ay0, z0), (ax1, ay1, z0), (ax0, ay1, z0),
         (bx0, by0, z1), (bx1, by0, z1), (bx1, by1, z1), (bx0, by1, z1)]
    sol = TU.Solid()
    foot, head = [], []                 # the rings, with the posts' ends between panes
    for i, spec in enumerate(sides):
        cuts = [] if isinstance(spec, TU.K) else [c[0] for c in spec if c[0] < 1.0]
        for ring, a, b in ((foot, p[i], p[(i + 1) % 4]), (head, p[4 + i], p[4 + (i + 1) % 4])):
            ring.append(a)
            ring += [tuple(a[k] + (b[k] - a[k]) * c for k in range(3)) for c in cuts]
    sol.add(foot[::-1], bottom)
    sol.add(head, top)
    for i, spec in enumerate(sides):
        rest = (p[i], p[(i + 1) % 4], p[4 + (i + 1) % 4], p[4 + i])
        if isinstance(spec, TU.K):
            sol.add(list(rest), spec)
            continue
        done = 0.0
        for upto, kg, rect, inset in spec:
            if upto < 1.0:
                first, rest = PM.split(rest, (upto - done) / (1.0 - done))
            else:
                first = rest
            if kg is None:
                sol.add(list(first), TRIM)
            else:
                PM.paned(sol, first, TRIM, kg, rect, inset)
            done = upto
    return sol


def side(sgn, a, b):
    return tuple(sorted((sgn * a, sgn * b)))


# ================================================================ body
def hood(B, level):
    sh, z0 = L.SHOULDER, L.HOOD_Z0
    st = (L.HOOD, (L.HOOD[0], L.HOOD[1], L.HOOD[3]), (L.HOOD[0], L.HOOD[3]))[level]
    rings = []
    for y, hw, top in st:
        if level <= 1:
            rings.append([(-hw, y, z0), (hw, y, z0), (hw, y, top - sh), (hw - sh, y, top),
                          (sh - hw, y, top), (-hw, y, top - sh)])
        else:
            rings.append([(-hw, y, z0), (hw, y, z0), (hw, y, top), (-hw, y, top)])
    kinds = (DARK, HOOD_SIDE, HOOD_TOP, HOOD_TOP, HOOD_TOP, HOOD_SIDE) if level <= 1 else \
        (DARK, HOOD_SIDE, HOOD_TOP, HOOD_SIDE)
    TU.loft(rings, lambda a, i: kinds[i], NOSE, DARK).emit(B)


def chassis(B, level):
    hw, y0, y1, z0, z1 = BELLY
    PM.dbox((-hw, y0, z0), (hw, y1, z1), DARK).emit(B)
    # the front ballast: a block of plates, its face chamfered
    prof = ((L.TIP + 0.10, 0.76), (-2.52, 0.76), (-2.52, 1.20), (L.TIP + 0.06, 1.20),
            (L.TIP, 1.12), (L.TIP, 0.86))
    TU.loft([[(x, y, z) for y, z in prof] for x in (-0.38, 0.38)],
            lambda a, i: CAST_TOP if i == 2 else CAST, CAST, CAST).emit(B)
    PM.dbox((-0.07, y1 + G, 0.37), (0.07, 2.68, 0.43), DARK).emit(B)        # the drawbar
    if level == 2:
        # the lower links as one slab, to the plan box's rear
        PM.dbox((-LINK_X - 0.035, y1 + G, 0.665), (LINK_X + 0.035, L.TAIL, 0.735), DARK).emit(B)
        return
    PM.dbox((-0.16, -2.518, 0.82), (0.16, y0 - G, 1.08), DARK).emit(B)
    PM.dbox((-0.07, 2.10, 0.37), (0.07, y1, z0 - G), DARK).emit(B)          # its hanger
    PM.dbox((-0.22, 1.902, z1 + G), (0.22, y1 - G, 1.50), DARK, DARK_TOP).emit(B)
    PM.beam([(0.0, y1 + G, 1.30), (0.0, 2.66, 1.20)], 0.06, 0.06, STEEL).emit(B)
    for sgn in (1, -1):
        xa, xb = side(sgn, hw + G, AXLE_END_F)
        PM.dbox((xa, L.AXLE_F - 0.08, 0.63), (xb, L.AXLE_F + 0.08, 0.86), DARK).emit(B)
        xa, xb = side(sgn, hw + G, 0.42)
        PM.dbox((xa, L.AXLE_R - 0.16, 0.80), (xb, L.AXLE_R + 0.16, z1 - G), DARK).emit(B)
        PM.beam([(sgn * LINK_X, 2.05, 0.80), (sgn * LINK_X, L.TAIL, 0.70)], 0.07, 0.07, DARK,
                DARK_TOP).emit(B)
        # tanks under the doors, the steps on their back plate
        xa, xb = side(sgn, 0.32, L.CAB_HW)
        PM.dbox((xa, -0.45, 0.62), (xb, 0.44, z1 - G), TRIM, TRIM_TOP).emit(B)
        xa, xb = side(sgn, 0.80, 1.14)
        for z in (0.50, 0.80, 1.10):
            PM.dbox((xa, 0.10, z), (xb, 0.42, z + 0.04), STEEL, DARK_TOP).emit(B)
        if level == 0:
            xa, xb = side(sgn, L.CAB_HW + G, 0.80 - G)
            PM.dbox((xa, 0.10, 0.50), (xb, 0.42, L.CAB_Z[0] - G), DARK).emit(B)
            PM.beam([(sgn * (LINK_X - 0.01), 2.15, 1.42), (sgn * (LINK_X - 0.01), 2.55, 0.84)],
                    0.05, 0.05, STEEL).emit(B)


def cab(B, level):
    y0, y1 = L.CAB_Y
    hw = L.CAB_HW
    zf, zw, zr = L.CAB_Z
    thw, ty0, ty1 = L.CAB_TOP
    if level == 2:
        PM.dbox((-0.42, L.DOOR_Y1 + G, L.HOOD_Z0), (0.42, 1.90, zw - G), DARK).emit(B)
    else:
        # the floor over the gearbox, the narrow cab between the rear wheels
        PM.dbox((-0.42, y0, L.HOOD_Z0), (0.42, 1.90, zf - G), DARK).emit(B)
        PM.dbox((-0.42, L.DOOR_Y1 + G, zf), (0.42, 1.90, zw - G), TRIM).emit(B)
    low = (-hw, hw, y0, L.DOOR_Y1)
    if level <= 1:
        door = [pane("door", (0.05, 0.05, 0.09, 0.03))]
        # the screen's lower corners, either side of the hood
        cut = (hw - 0.47) / (2 * hw)
        low_ws = [pane("ws", (0.04, 0.03, 0.22, 0.03), cut), (1.0 - cut, None, None, None),
                  pane("ws", (0.03, 0.04, 0.22, 0.03))]
        hexa(low, low, zf, zw - G, [low_ws, door, TRIM, door], DARK, TRIM).emit(B)
        p = 0.06
        left = [pane("side", (p, p / 2, 0.05, p), 0.52), pane("side", (p / 2, p, 0.05, p))]
        right = [pane("side", (p, p / 2, 0.05, p), 0.48), pane("side", (p / 2, p, 0.05, p))]
        hexa((-hw, hw, y0, y1), (-thw, thw, ty0, ty1), zw, zr,
             [[pane("ws", (p, p, 0.05, p))], left, [pane("rear", (p, p, 0.05, p))], right],
             TRIM, TRIM).emit(B)
    else:
        # the panes as whole faces: no posts at this distance
        hexa(low, low, zf, zw - G, [TRIM, FARGLASS, TRIM, FARGLASS], DARK, TRIM).emit(B)
        hexa((-hw, hw, y0, y1), (-thw, thw, ty0, ty1), zw, zr,
             [glass("ws"), glass("side"), glass("rear"), glass("side")], TRIM, TRIM).emit(B)


def roof(B, level):
    hw, (y0, y1), z = L.ROOF_HW, L.ROOF_Y, L.ROOF_Z
    if level == 2:
        return TU.box((-hw, y0, z[0]), (hw, y1, z[3]), {"all": ROOF, "z1": ROOF_TOP}).emit(B)

    def rect(w, a, b, zz):
        return [(-w, a, zz), (w, a, zz), (w, b, zz), (-w, b, zz)]
    rings = [rect(0.74, 0.22, 1.90, z[0]), rect(hw, y0, y1, z[1]), rect(hw, y0, y1, z[2]),
             rect(0.66, 0.32, 1.84, z[3])]
    TU.loft(rings, lambda a, i: ROOF_TOP if a == 2 else ROOF, ROOF, ROOF_TOP).emit(B)


def fender(B, sgn, level):
    """A rear mudguard over the inner tyre: a closed arc whose chords stay
    L.FENDER_R from the axle on every tier; a flat guard on LOD2."""
    x0, x1 = side(sgn, *L.FENDER_X)
    if level == 2:
        return TU.box((x0, 0.56, 2.00), (x1, 2.44, 2.04), PAINT).emit(B)
    n = (8, 4)[level]
    a0, a1 = (math.radians(a) for a in L.FENDER_A)
    da = (a1 - a0) / n
    r0 = L.FENDER_R / math.cos(da / 2.0)
    fx, fy, fw, fh = S.inner("fender")
    rings, us = [], []
    for i in range(n + 1):
        c, s = math.cos(a0 + da * i), math.sin(a0 + da * i)
        rings.append([(x, L.AXLE_R + r * c, L.RR + r * s)
                      for x, r in ((x0, r0), (x1, r0), (x1, r0 + L.FENDER_T), (x0, r0 + L.FENDER_T))])
        us.append(fx + fw * i / n)
    sol = TU.Solid()
    for i in range(n):
        a, b = rings[i], rings[i + 1]
        for j in range(4):
            m = (j + 1) % 4
            if j in (0, 2):
                va, vb = (fy, fy + fh) if j == 0 else (fy + fh, fy)
                sol.add([a[j], a[m], b[m], b[j]], FENDER, smooth=True,
                        uvs=[(us[i], va), (us[i], vb), (us[i + 1], vb), (us[i + 1], va)])
            else:
                sol.add([a[j], a[m], b[m], b[j]], PAINT)
    sol.add(rings[0][::-1], PAINT)
    sol.add(rings[-1], PAINT)
    return sol.emit(B)


def lamps(B, level):
    d = LENS_D
    yn, yc = L.NOSE - G - d, L.CAB_Y[0] - G - d
    for sgn in (1, -1):
        x = sgn * 0.285
        PM.lamp(B, S, 9, "white", (x, yn, 1.545), "-y", 0.11, 0.03, level, d)
        PM.lamp(B, S, 7, "white", (x, yn, 1.470), "-y", 0.11, 0.085, level, d)
        PM.lamp(B, S, 8, "white", (x, yn, 1.375), "-y", 0.11, 0.085, level, d)
        ind = 4 if sgn > 0 else 5
        PM.lamp(B, S, ind, "amber", (sgn * 0.64, yc, 1.96), "-y", 0.10, 0.07, level, d)
        for x in WORK_X:
            PM.lamp(B, S, 16, "white", (sgn * x, L.ROOF_Y[0] - G - d, 3.005), "-y", 0.16, 0.09,
                    level, d)
            PM.lamp(B, S, 16, "white", (sgn * x, L.ROOF_Y[1] + G + d, 3.005), "+y", 0.16, 0.09,
                    level, d)
        # the cluster behind the mudguard's end: deep enough to meet it
        deep = (0.11, 0.078, 0.04)[level]
        for x, lamp, colour in ((0.61, 3, "red"), (0.752, ind, "amber"), (0.894, 6, "white")):
            PM.lamp(B, S, lamp, colour, (sgn * x, 2.60, 1.40), "+y", 0.14, 0.12, level, deep)
    PM.beacon(B, S, BEACON + (L.ROOF_Z[3] + G,), 0.07, BEACON_H, level)


def exhaust(B, level):
    x, y = EXHAUST
    if level == 2:
        return PM.tube(2, (x, y, 1.96), 1.10, 0.06, 4, EXHAUST_K).emit(B)
    n = (8, 6)[level]
    PM.tube(2, (x, y, 1.96), 0.56, 0.075, n, EXHAUST_K, smooth=True).emit(B)
    PM.tube(2, (x, y, 2.52 + G), 0.55, 0.04, n, EXHAUST_K, smooth=True).emit(B)


def mirror(sgn, level):
    """A mirror a side: a head on an arm from the door's front post."""
    M = PM.new()
    xa, xb = side(sgn, 0.92, 1.10)
    TU.box((xa, 0.10, 2.28), (xb, 0.13, 2.60), {"all": TRIM, "y1": STEEL}).emit(M)
    if level == 0:
        xa, xb = side(sgn, 0.74, 1.08)
        TU.box((xa, 0.10, 2.60 + G), (xb, 0.13, 2.632), TRIM).emit(M)
    return M


def wheels(pieces, level):
    part = 0
    for y, x, r, hw, rim, dish, disc, tread, steer in (
            (L.AXLE_F, L.XF, L.RF, L.HWF, L.RIM_F, L.DISH_F, "wheel_f", "tread_f", True),
            (L.AXLE_R, L.XR, L.RR, L.HWR, L.RIM_R, L.DISH_R, "wheel_r", "tread_r", False)):
        for sgn in (1, -1):
            part += 1
            c = (sgn * x, y, r)
            if level <= 1:
                W = PM.wheel(S, level, sgn, r, hw, rim, disc, tread, gap=L.GAP, dish=dish)
                pieces.append(VB.Piece("wheel", W, part=part, centre=c, steer=steer, twin=True))
            else:
                W = PM.wheel(S, level, sgn, r, hw, rim, disc, tread, merged=True)
                pieces.append(VB.Piece("body", PM.placed(W, c)))


def far(B):
    """LOD3: the wheels as two dark slabs, the hood, the cab over the rear
    slab and the links' block, which keeps the plan box."""
    TU.box((-L.XF - L.HWF, L.AXLE_F - L.RF, 0.0), (L.XF + L.HWF, L.AXLE_F + L.RF, 1.10),
           TYRE).emit(B)
    TU.box((-L.XR - L.HWR, L.AXLE_R - L.RR, 0.0), (L.XR + L.HWR, L.AXLE_R + L.RR, 1.96),
           TYRE).emit(B)
    k = (L.HOOD_END - L.NOSE) / (L.HOOD_END - L.TIP)     # the hood's pictures, to the tip
    far_side = S.pic("hood_side", lambda co: (co[1] - L.TIP) * k, lambda co: co[2] - L.HOOD_Z0, True)
    far_top = S.pic("hood_top", lambda co: (co[1] - L.TIP) * k, lambda co: co[0] + L.HOOD_HW, True)
    TU.box((-0.44, L.TIP, L.HOOD_Z0), (0.44, L.HOOD_END, 1.92),
           {"all": PAINT, "x0": far_side, "x1": far_side, "z1": far_top, "z0": DARK}).emit(B)
    TU.box((-L.CAB_HW, L.CAB_Y[0], 1.962), (L.CAB_HW, L.CAB_Y[1], L.ROOF_Z[3]),
           {"all": FAR_SIDE, "y0": FAR_END, "y1": FAR_END, "z0": DARK, "z1": ROOF}).emit(B)
    TU.box((-0.44, L.AXLE_R + L.RR + G, 0.37), (0.44, L.TAIL, 0.74), DARK).emit(B)


def build_lod(level):
    B, pieces = PM.new(), []
    if level == 3:
        far(B)
    else:
        hood(B, level)
        chassis(B, level)
        cab(B, level)
        roof(B, level)
        for sgn in (1, -1):
            fender(B, sgn, level)
        lamps(B, level)
        exhaust(B, level)
        wheels(pieces, level)
        if level <= 1:
            pieces += [VB.Piece("mirror", mirror(sgn, level)) for sgn in (1, -1)]
    problems = PM.check(B, "LOD%d body" % level)
    if problems:
        raise ValueError("\n".join(problems))
    return [VB.Piece("body", B)] + pieces


def check_layout():
    problems = S.problems()
    spec = vi.CLASSES["tractor"]
    if 2 * (L.XR + L.HWR) > spec["box"][1] or 2 * (L.XF + L.HWF) > spec["box"][1]:
        problems.append("the twin tyres are wider than the class box")
    if abs(L.TIP + L.TAIL) > 1e-9 or L.TAIL - L.TIP > spec["box"][0]:
        problems.append("the body is not centred on the origin or is longer than the box")
    if L.ROOF_Z[3] + G + BEACON_H > spec["box"][2]:
        problems.append("the beacon stands over the class box")
    # a front twin turned 35 degrees about its centre, against the hood and the belly
    c, s = math.cos(math.radians(vi.STEER_DEG)), math.sin(math.radians(vi.STEER_DEG))
    for z, half, what in ((L.HOOD_Z0, max(h[1] for h in L.HOOD), "hood"),
                          (L.RF, BELLY[0], "belly")):
        chord = math.sqrt(max(L.RF ** 2 - (z - L.RF) ** 2, 0.0))
        if L.XF - (L.HWF * c + chord * s) < half + 0.02:
            problems.append("a turned front tyre comes within 20 mm of the %s" % what)
    if L.XR - L.HWR < 0.42 + 0.015 or LINK_X + 0.035 > L.XR - L.HWR - 0.012:
        problems.append("the cab's foot or a lower link is too near a rear tyre")
    da = math.radians(L.FENDER_A[1] - L.FENDER_A[0]) / 4
    if L.RR + L.FENDER_R / math.cos(da / 2) + L.FENDER_T > L.CAB_Z[1] - 0.004:
        problems.append("LOD1's mudguard reaches the cab's waist")
    if TOW != vi.to_build(vi.COUPLING["tractor"]["tow"]):
        problems.append("the tow point is not the class's")
    return problems


def build_all():
    return V.build_all(check_layout, build_lod)


def facts():
    """Both cab doors, on the cab's side over the wheels; no cargo; the tow
    point on the drawbar."""
    return {"cargo": None,
            "doors": model_facts.side_doors("front", DOOR[0], DOOR[1], x=L.CAB_HW),
            "coupling": model_facts.coupling(tow=TOW)}


if __name__ == "__main__":
    V.main(build_all, facts)
