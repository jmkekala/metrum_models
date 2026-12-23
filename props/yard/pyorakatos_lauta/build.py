# SPDX-License-Identifier: GPL-3.0-or-later

"""Deterministic rebuild of pyorakatos_lauta, a housing company's bicycle
shelter: a thin roof on six steel posts, a low board wall along the back and
a rack of six hoops, its long front open.

Dimensions, atlas layout and textures live in pyorakatos_lauta_atlas.py
beside this file, what it shares with the waste shelter in
scripts/pihakatos.py; the kit is scripts/yard_timber.py. From the repository
root, textures first (system Python with scipy and Pillow):

    python3 props/yard/pyorakatos_lauta/pyorakatos_lauta_atlas.py export
    blender --background --python props/yard/pyorakatos_lauta/build.py

`-- facts` rewrites the sidecar alone, `-- variants` the sheet alone.

    LOD0  square posts, both beams, round hoops with bent corners
    LOD1  three-sided posts, rails and hoops, the beams painted
    LOD2  rails and hoops of crossed slivers, four triangles a member

Pivot: on the ground at the plan bounds' centre. Front: the open long side
toward -Y.
"""

import importlib
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import pyorakatos_lauta_atlas as L  # noqa: E402
importlib.reload(L)            # an interactive session must not keep a stale layout
import pihakatos as PK  # noqa: E402
import yard_timber as YT  # noqa: E402

S = L.SHEET


def bar(poly, vec):
    return PK.prism(K, "steel", poly, vec)


def roof():
    run = L.SLOPE / (2 * L.RY)

    def up(co):                                 # from the low edge, along the slope
        return (L.RY - co[1]) * run
    return PK.roof_slab(K, L.RX, L.RY, L.under, L.top,
                        S.rect_uv("roof", lambda co: co[0] + L.RX, up),
                        S.strip_uv("soffit", lambda co: co[0] + 4.5, up), split=False)


def wall():
    """Boards toward the bicycles, their timbers toward the back."""
    x, y0, (z0, z1) = L.WALL_X, L.WALL_Y, L.WALL

    def face(name):
        return S.strip_uv(name, lambda co: co[0] + x, lambda co: co[2] - z0)
    cap = K.patch("cap")
    ring = [(-x, y0, z0), (x, y0, z0), (x, y0, z1), (-x, y0, z1)]
    return K.extrude(ring, (0.0, L.WALL_T, 0.0), [K.patch("dark"), cap, cap, cap],
                     face("boards"), face("inner"))


def posts(level):
    a, out = L.POST, []
    for x in L.POST_X:
        for y in L.POST_Y:
            s = 1 if y > 0 else -1
            poly = PK.square(x, y, 0.0, a)
            if level:                           # its flat face outward, a ridge inside
                poly = [(x - a / 2, y + s * a / 2, 0.0), (x + a / 2, y + s * a / 2, 0.0),
                        (x, y - s * a / 2, 0.0)]
            out.append(bar(poly, (0.0, 0.0, L.under(y) + 0.04)))
    return out


def beams():
    t, h = L.BEAM
    x, out = L.RX - 0.06, []
    for y in L.POST_Y:
        z = L.under(y) + 0.008
        poly = [(-x, y - t / 2, z - h), (-x, y + t / 2, z - h), (-x, y + t / 2, z),
                (-x, y - t / 2, z)]
        out.append(bar(poly, (2 * x, 0.0, 0.0)))
    return out


def end_rails(level):
    t, h = L.END_RAIL
    y0, y1 = (y - math.copysign(L.POST / 2 - 0.01, y) for y in L.POST_Y)
    out = []
    for s in (-1, 1):
        for z in L.END_RAILS:
            x = s * L.POST_X[2]
            if level == 2:
                out.append(PK.sliver(K, "end", (x, y0, z), (x, y1, z), (0.0, 0.0, h * 0.6),
                                     (t * 0.6, 0.0, h * 0.4)))
                continue
            poly = [(x - t / 2, y0, z - h / 2), (x + t / 2, y0, z - h / 2),
                    (x + t / 2, y0, z + h / 2), (x - t / 2, y0, z + h / 2)]
            if level:
                o = x + s * t / 2
                poly = [(o, y0, z - h / 2), (o, y0, z + h / 2), (o - s * t, y0, z)]
            out.append(bar(poly, (0.0, y1 - y0, 0.0)))
    return out


def hoop(x, level):
    """A bicycle hoop across the wall: a round tube with two bends, or further
    away three-sided, each leg's inner edge running out at its foot, which
    keeps its full width from the front and saves the foot's faces, and last
    three slivers."""
    r, b = L.HOOP_R, L.HOOP_BEND
    y0, y1 = L.HOOP_Y - L.HOOP_W / 2 + r, L.HOOP_Y + L.HOOP_W / 2 - r
    z = L.HOOP_H - r
    if level == 0:
        path = [(x, y0, 0.0)]
        for cy, a0 in ((y0 + b, 180.0), (y1 - b, 90.0)):
            for k in range(3):
                a = math.radians(a0 - 45.0 * k)
                path.append((x, cy + b * math.cos(a), z - b + b * math.sin(a)))
        return [K.tube("steel", path + [(x, y1, 0.0)], r, n=6, side=(1.0, 0.0, 0.0))]
    o, q = 0.7 * r, r                           # the flat's place outside, the ridge's inside
    if level == 2:
        e = 1.3 * r
        return [PK.sliver(K, "end", (x, y, 0.0), (x, y, z), (e, 0.0, 0.0), (0.0, e, 0.0))
                for y in (y0, y1)] + [
            PK.sliver(K, "end", (x, y0 - e, z), (x, y1 + e, z), (e, 0.0, 0.0), (0.0, 0.0, e))]
    legs = []
    for y, s in ((y0, -1), (y1, 1)):
        foot = [(x - r, y + s * o, 0.0), (x + r, y + s * o, 0.0), (x + r, y + s * o, 0.0)]
        head = [(x - r, y + s * o, z + o), (x + r, y + s * o, z + o), (x, y - s * q, z - q)]
        legs.append((foot, head))
    uv = S.strip_uv("steel", lambda co: co[1] + co[2] + x, lambda co: 0.05 + 1.4 * (co[0] - x))
    return [K.loft([legs[0][0], legs[0][1], legs[1][1], legs[1][0]], [uv] * 3)]


def parts(level):
    out = [roof(), wall()] + posts(level) + end_rails(level)
    for x in L.HOOP_X:
        out += hoop(x, level)
    return out + (beams() if level == 0 else [])


def footprint():
    x, y = L.POST_X[2] + L.POST / 2, L.POST_Y[1] + L.POST / 2
    return [(-x, -y), (x, -y), (x, y), (-x, y)]


P = YT.Prop(HERE, L, parts, footprint)
K = P.kit

if __name__ == "__main__":
    P.main()
