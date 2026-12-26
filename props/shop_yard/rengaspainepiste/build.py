# SPDX-License-Identifier: GPL-3.0-or-later

"""Deterministic rebuild of rengaspainepiste, the tyre air station.

A sheet steel column on a concrete foot: a raked head with a display and
three keys, a sign, a black hose in loose loops on one side and a water can
on the other. Dimensions, atlas layout and textures live in
rengaspainepiste_atlas.py beside this file; the kit is
scripts/yard_timber.py. From the repository root, textures first (system
Python with scipy and Pillow):

    python3 props/shop_yard/rengaspainepiste/rengaspainepiste_atlas.py export
    blender --background --python props/shop_yard/rengaspainepiste/build.py

`-- facts` rewrites the sidecar alone, `-- variants` the sheet alone.

Every part is a closed solid, standing on the foot or running a few
millimetres into its neighbour.

    LOD0  round upright edges, the display's housing, the whole hose
    LOD1  cut edges, a three-sided hose of the same course, a plainer can
    LOD2  one thick strand round the loops' outline and up to the holster, the can a box

Pivot: on the ground at the plan bounds' centre, which the foot sets on
every tier. Front: the display and the sign toward -Y.
"""

import importlib
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import rengaspainepiste_atlas as L  # noqa: E402
importlib.reload(L)            # an interactive session must not keep a stale layout
import yard_timber as YT  # noqa: E402


def uv(name, f):
    """A UV function on region *name*: *f(x, y, z)* gives metres in it."""
    return lambda co: L.at(name, *f(co[0], co[1], co[2]))


def foot(level):
    x, y, k = L.FX, L.FY, L.FOOT_CUT
    ring = [(-x, -y), (x, -y), (x, y), (-x, y)]
    if level == 0:
        ring = [(-x + k, -y), (x - k, -y), (x, -y + k), (x, y - k), (x - k, y), (-x + k, y),
                (-x, y - k), (-x, -y + k)]
    side = L.SHEET.strip_uv("curb", lambda co: co[0] + co[1] + 1.0, lambda co: co[2])
    top = uv("foot", lambda a, b, z: (a + x, b + y))
    return K.extrude([(a, b, 0.0) for a, b in ring], (0.0, 0.0, L.FZ), side, K.patch("conc"), top)


def outline(level):
    """The column's plan from the front's left end round, with the picture of
    the face that follows each point."""
    n = (2, 1, 1)[level]
    r = (L.CORNER, 0.042, 0.042)[level]
    pts, faces = [], []
    for (sx, sy), a0, names in (((1, -1), -90, ("front", "side")), ((1, 1), 0, ("side", "back")),
                                ((-1, 1), 90, ("back", "side")), ((-1, -1), 180, ("side", "front"))):
        if level == 2 and sy > 0:
            pts.append((sx * L.CX, sy * L.CY))
            faces.append((names[1], False))
            continue
        for q in range(n + 1):
            a = math.radians(a0 + 90.0 * q / n)
            pts.append((sx * (L.CX - r) + r * math.cos(a), sy * (L.CY - r) + r * math.sin(a)))
            if q == n:
                faces.append((names[1], False))
            elif n == 1:
                faces.append(("front" if sy < 0 else "back", False))
            else:
                faces.append((names[q], True))
    return pts, faces


def column(level):
    pts, faces = outline(level)
    pics = {"front": uv("front", lambda x, y, z: (x + L.CX, z - L.FZ)),
            "back": uv("back", lambda x, y, z: (L.CX - x, z - L.FZ)),
            "side": uv("side", lambda x, y, z: (y + L.CY, z - L.FZ))}

    def ring(z, inset=0.0):
        """The plan at *z*, its front leaning back over the rake."""
        d = L.lean(z)
        k = (2 * L.CY - d) / (2 * L.CY)
        fx, fy = (L.CX - inset) / L.CX, (L.CY - inset) / L.CY
        return [(x * fx, L.CY - (L.CY - y * fy) * k, z) for x, y in pts]
    zs = [(L.FZ - 0.004, 0.0), (L.RAKE_Z, 0.0)]
    zs += [(L.TOP - L.CROWN, 0.0), (L.TOP, L.CROWN)] if level == 0 else [(L.TOP, 0.004)]
    rings = [ring(z, i) for z, i in zs]
    B = K.new()
    n = len(pts)
    for r0, r1 in zip(rings, rings[1:]):
        for k in range(n):
            j = (k + 1) % n
            name, smooth = faces[k]
            B.face([r0[k], r0[j], r1[j], r1[k]], pics[name], smooth=smooth)
    B.face(rings[0], K.patch("dark"))
    B.face(rings[-1], uv("top", lambda x, y, z: (x + L.CX, y + L.CY)))
    return B


def display():
    """The housing, standing 14 mm off the raked face."""
    hw, z0, z1 = L.DISPLAY
    pic = uv("front", lambda x, y, z: (x + L.CX, z - L.FZ))
    ring = [(x, -L.CY + L.lean(z) + 0.004, z) for x, z in ((-hw, z0), (hw, z0), (hw, z1), (-hw, z1))]
    return K.extrude(ring, (0.0, -0.018, 0.0), K.patch("fascia"), K.patch("fascia"), pic)


def loop_normal():
    """The normal of the loops' plane, to lay the hose's section out from."""
    return (math.cos(L.YAW), -math.sin(L.YAW), 0.0)


def hose(level):
    x1, y0, y1, z0, z1 = L.HOLSTER
    ym = (y0 + y1) / 2
    if level == 2:
        # one thick strand round the bundle's outline, then up to the holster
        path = [L.hang((0.094, 0.310, -0.003), a) for a in (190, 270, 330, 390, 460, 525)]
        return [K.tube("hose", path + [(0.242, ym, z1 + 0.02)], 0.021, n=3, end="rubber",
                       side=loop_normal())]
    path = L.hose_path((14, 6)[level], gland=level == 0)
    if level:                                   # on through the holster, for the chuck
        path[-1] = (path[-1][0], ym, z1 + 0.06)
    out = [K.tube("hose", path, (L.HOSE_R, 0.0135)[level], n=(4, 3)[level], end="rubber",
                  side=loop_normal() if level else None)]
    out.append(K.box(L.CX - 0.004, x1, y0, y1, z0, z1, K.patch("dark"), "dark", "dark"))
    if level == 0:
        hx, hy, hz = L.HOOK
        z = hz - 0.012
        out.append(K.tube("steel", [(L.CX - 0.004, hy, z), (hx + 0.036, hy, z),
                                    (hx + 0.044, hy, z + 0.045)], 0.009, n=4, end="zinc"))
        gy, gz = L.GLAND[1:]                    # the gland, then the chuck, its nose to the front
        out.append(K.box(L.CX - 0.004, L.CX + 0.012, gy - 0.019, gy + 0.019, gz - 0.019,
                         gz + 0.019, "dark", "dark", "dark"))
        out.append(K.tube("steel", [(0.238, ym, z1 - 0.01), (0.238, ym, z1 + 0.055),
                                    (0.238, ym - 0.055, z1 + 0.085)], 0.013, n=5, end="dark"))
    return out


def can(level):
    """A small watering can, hung by its handle: the body a little wider at
    the foot, the spout to the front, the handle over the top and down
    behind."""
    x, hx, hy, z0, z1 = L.CAN
    ym = L.CAN_Y
    pic = uv("can", lambda a, b, z: (0.18 + (b - ym) + 0.3 * (a - x), z - z0))
    if level:
        ring = [(-1, -1), (1, -1), (1, 1), (-1, 1)]
    else:
        k, q = 0.35, 0.60
        ring = [(-k, -1), (k, -1), (1, -q), (1, q), (k, 1), (-k, 1), (-1, q), (-1, -q)]
    rings = [[(x + a * hx * s, ym + b * hy * s, z) for a, b in ring] for z, s in ((z0, 1.0), (z1, 0.84))]
    out = [K.loft(rings, [pic], K.patch("can"), K.patch("can"))]
    if level == 2:
        return out
    out.append(K.tube("can", [(x, ym - hy + 0.014, z0 + 0.035), (x, ym - 0.200, z1 + 0.035)],
                      (0.012, 0.014)[level], n=(5, 3)[level], end="can"))
    if level == 0:
        arch = [(x, ym - 0.045, z1 - 0.012), (x, ym - 0.030, z1 + 0.052), (x, ym + 0.022, z1 + 0.060),
                (x, ym + 0.080, z1 + 0.020), (x, ym + 0.102, z1 - 0.045), (x, ym + 0.064, z1 - 0.095)]
        out.append(K.tube("steel", [(-L.CX + 0.004, ym - 0.004, z1 + 0.040),
                                    (x - 0.006, ym - 0.004, z1 + 0.040),
                                    (x - 0.026, ym - 0.004, z1 + 0.070)], 0.008, n=4, end="zinc"))
    else:
        arch = [(x, ym - 0.045, z1 - 0.012), (x, ym + 0.012, z1 + 0.062), (x, ym + 0.098, z1 - 0.070)]
    out.append(K.tube("can", arch, (0.0075, 0.010)[level], n=(4, 3)[level], end="can"))
    return out


def parts(level):
    out = [foot(level), column(level)]
    if level == 0:
        out.append(display())
    return out + hose(level) + can(level)


FOOTPRINT = [(-L.FX + L.FOOT_CUT, -L.FY), (L.FX - L.FOOT_CUT, -L.FY), (L.FX, -L.FY + L.FOOT_CUT),
             (L.FX, L.FY - L.FOOT_CUT), (L.FX - L.FOOT_CUT, L.FY), (-L.FX + L.FOOT_CUT, L.FY),
             (-L.FX, L.FY - L.FOOT_CUT), (-L.FX, -L.FY + L.FOOT_CUT)]
P = YT.Prop(HERE, L, parts, FOOTPRINT)
K = P.kit

if __name__ == "__main__":
    P.main()
