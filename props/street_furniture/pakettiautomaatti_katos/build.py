# SPDX-License-Identifier: GPL-3.0-or-later

"""Deterministic rebuild of pakettiautomaatti_katos, an outdoor parcel locker
under a raking canopy.

Dimensions, atlas layout and textures live in pakettiautomaatti_katos_atlas.py
beside this file; the kit is scripts/yard_timber.py. From the repository root,
textures first (system Python with scipy and Pillow):

    python3 props/street_furniture/pakettiautomaatti_katos/pakettiautomaatti_katos_atlas.py export
    blender --background --python props/street_furniture/pakettiautomaatti_katos/build.py

The carcass is one closed solid; the control unit and its hood are two more,
their backs just inside the doors' plane.

    LOD0  the doors and the fascia set back in their frame, the plinth in
          from the body at the front and the ends, control unit and hood
    LOD1  the fascia flush, the plinth in at the front alone
    LOD2  the body's profile drawn across: doors flush, control unit
          painted under its hood

Every tier has the same plan bounds and the same flat back at y = 0.305.

Pivot: on the ground at the centre of the plinth, the ground contact. Front
toward -Y. Street furniture: no facts sidecar.
"""

import importlib
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import pakettiautomaatti_katos_atlas as L  # noqa: E402
importlib.reload(L)            # an interactive session must not keep a stale layout
import yard_timber as YT  # noqa: E402

S = L.SHEET
W, WP, D = L.HW, L.HWP, L.HW - L.CHEEK
YB, YF, YT_, YP = L.Y_BACK, L.Y_FRONT, L.Y_TIP, L.Y_PLINTH
FRONT = S.rect_uv("front", lambda co: co[0] + W, lambda co: co[2])
RAKED = S.rect_uv("fascia", lambda co: co[0] + W, lambda co: (co[2] - L.Z_HEAD)
                  * L.RAKE / (L.Z_TIP - L.Z_HEAD))
LIP = S.rect_uv("fascia", lambda co: co[0] + W, lambda co: L.RAKE + co[2] - L.Z_TIP)
SIDE = S.rect_uv("side", lambda co: co[1] - YT_, lambda co: co[2])
BACK = S.rect_uv("back", lambda co: W - co[0], lambda co: co[2])
ROOF = S.rect_uv("roof", lambda co: co[0] + W, lambda co: (co[1] - YT_) * L.ROOF / (YB - YT_))
REVEAL, SOFFIT, UNDER, UNIT, HOOD = (S.patch_uv(n) for n in
                                     ("reveal", "soffit", "under", "unit", "hood"))


def rake_y(z, out=0.0):
    """The fascia's y at height *z*, *out* metres behind the frame's face."""
    run = (YT_ - YF) / (L.Z_TIP - L.Z_HEAD)
    return YF + run * (z - L.Z_HEAD) + out * math.hypot(1.0, run)


def carcass(level):
    B = K.new()

    def across(pts, uv, w=W):
        """A face between two (y, z) points over the width *w* either side."""
        (y0, z0), (y1, z1) = pts
        B.face([(-w, y0, z0), (w, y0, z0), (w, y1, z1), (-w, y1, z1)], uv)
    # LOD0's plinth stands in at the ends too, LOD1's and LOD2's do not
    p = WP if level == 0 else W
    ends = [(YF, L.Z_PLINTH), (YF, L.Z_HEAD), (YT_, L.Z_TIP), (YT_, L.Z_EDGE), (YB, L.Z_REAR)]
    ends += [(YB, L.Z_PLINTH)] if level == 0 else [(YB, 0.0), (YP, 0.0), (YP, L.Z_PLINTH)]
    for x in (-W, W):
        B.face([(x, y, z) for y, z in ends], SIDE)
    across([(YB, 0.0), (YP, 0.0)], UNDER, p)
    across([(YP, 0.0), (YP, L.Z_PLINTH)], FRONT, p)
    across([(YT_, L.Z_EDGE), (YB, L.Z_REAR)], ROOF)
    if level == 0:
        for x in (-p, p):
            B.face([(x, YP, 0), (x, YB, 0), (x, YB, L.Z_PLINTH), (x, YP, L.Z_PLINTH)], SIDE)
        z = L.Z_PLINTH
        B.face([(-W, YB, z), (-p, YB, z), (-p, YP, z), (p, YP, z), (p, YB, z), (W, YB, z),
                (W, YF, z), (-W, YF, z)], UNDER)
        B.face([(-p, YB, 0), (p, YB, 0), (p, YB, z), (W, YB, z), (W, YB, L.Z_REAR),
                (-W, YB, L.Z_REAR), (-W, YB, z), (-p, YB, z)], BACK)
    else:
        across([(YB, 0.0), (YB, L.Z_REAR)], BACK)
        across([(YP, L.Z_PLINTH), (YF, L.Z_PLINTH)], UNDER)
    if level == 2:
        across([(YF, L.Z_PLINTH), (YF, L.Z_HEAD)], FRONT)
        across([(YF, L.Z_HEAD), (YT_, L.Z_TIP)], RAKED)
        across([(YT_, L.Z_TIP), (YT_, L.Z_EDGE)], LIP)
        return B
    # the frame, and the doors behind it
    B.face([(-W, YF, L.Z_PLINTH), (W, YF, L.Z_PLINTH), (W, YF, L.Z_HEAD), (D, YF, L.Z_HEAD),
            (D, YF, L.Z_SILL), (-D, YF, L.Z_SILL), (-D, YF, L.Z_HEAD), (-W, YF, L.Z_HEAD)], FRONT)
    across([(YF, L.Z_SILL), (L.Y_DOOR, L.Z_SILL)], REVEAL, D)
    across([(L.Y_DOOR, L.Z_SILL), (L.Y_DOOR, L.Z_HEAD)], FRONT, D)
    if level == 1:
        across([(L.Y_DOOR, L.Z_HEAD), (YF, L.Z_HEAD)], SOFFIT, D)
        for x in (-D, D):
            B.face([(x, YF, L.Z_SILL), (x, YF, L.Z_HEAD), (x, L.Y_DOOR, L.Z_HEAD),
                    (x, L.Y_DOOR, L.Z_SILL)], REVEAL)
        B.face([(-W, YF, L.Z_HEAD), (-D, YF, L.Z_HEAD), (D, YF, L.Z_HEAD), (W, YF, L.Z_HEAD),
                (W, YT_, L.Z_TIP), (-W, YT_, L.Z_TIP)], RAKED)
        across([(YT_, L.Z_TIP), (YT_, L.Z_EDGE)], LIP)
        return B
    foot, head = rake_y(L.Z_HEAD, L.SET), rake_y(L.Z_TIP, L.SET)
    across([(L.Y_DOOR, L.Z_HEAD), (foot, L.Z_HEAD)], SOFFIT, D)
    across([(foot, L.Z_HEAD), (head, L.Z_TIP)], RAKED, D)
    across([(head, L.Z_TIP), (YT_, L.Z_TIP)], SOFFIT, D)
    for s in (-1, 1):
        x = s * D
        B.face([(x, YF, L.Z_SILL), (x, YF, L.Z_HEAD), (x, YT_, L.Z_TIP), (x, head, L.Z_TIP),
                (x, foot, L.Z_HEAD), (x, L.Y_DOOR, L.Z_HEAD), (x, L.Y_DOOR, L.Z_SILL)], REVEAL)
        B.face([(x, YF, L.Z_HEAD), (s * W, YF, L.Z_HEAD), (s * W, YT_, L.Z_TIP),
                (x, YT_, L.Z_TIP)], RAKED)
    B.face([(-W, YT_, L.Z_TIP), (-D, YT_, L.Z_TIP), (D, YT_, L.Z_TIP), (W, YT_, L.Z_TIP),
            (W, YT_, L.Z_EDGE), (-W, YT_, L.Z_EDGE)], LIP)
    return B


def wedge(x0, x1, z0, z1, out0, out1, front, rest, inside=0.010):
    """A box on the doors, *out0* proud of them at its foot, *out1* at its
    head, its back *inside* them."""
    y = L.Y_DOOR + inside
    B = K.new()
    near = [(x0, L.Y_DOOR - out0, z0), (x1, L.Y_DOOR - out0, z0),
            (x1, L.Y_DOOR - out1, z1), (x0, L.Y_DOOR - out1, z1)]
    far = [(x, y, z) for x, _, z in near]
    B.face(near, front)
    B.face(far, rest)
    for i in range(4):
        j = (i + 1) % 4
        B.face([near[i], far[i], far[j], near[j]], rest)
    return B


def hood(y):
    """The control unit's rain hood on the plane *y*: its top falls toward
    the front, its foot laps the housing's head."""
    z, tip = L.H_Z - 0.004, L.Y_DOOR - L.H_OUT
    B, x0, x1 = K.new(), L.CX - L.H_HW, L.CX + L.H_HW
    ring = [(y + 0.010, z), (tip, z), (tip, z + 0.018), (y + 0.010, z + 0.050)]
    for x in (x0, x1):
        B.face([(x, a, b) for a, b in ring], HOOD)
    for (a, b), (c, d) in zip(ring, ring[1:] + ring[:1]):
        B.face([(x0, a, b), (x1, a, b), (x1, c, d), (x0, c, d)], SOFFIT if b == d == z else HOOD)
    return B


def parts(level):
    if level == 2:
        return [carcass(level), hood(YF)]
    return [carcass(level), hood(L.Y_DOOR),
            wedge(L.CX - L.C_HW, L.CX + L.C_HW, L.CZ0, L.CZ1, *L.C_OUT, FRONT, UNIT)]


def footprint():
    return [(-WP, YP), (WP, YP), (WP, YB), (-WP, YB)]


P = YT.Prop(HERE, L, parts, footprint, pivot=(0.0, 0.0, 0.0))
K = P.kit

if __name__ == "__main__":
    P.asset.main(P.build_all)      # street furniture ships no sidecar
