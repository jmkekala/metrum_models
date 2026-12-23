# SPDX-License-Identifier: GPL-3.0-or-later

"""Deterministic rebuild of jateastia_660l_pari, two 660 litre wheeled waste
containers side by side, their lids closed.

Dimensions, atlas layout and textures live in jateastia_660l_pari_atlas.py
beside this file; the kit is scripts/yard_timber.py. From the repository
root, textures first (system Python with scipy and Pillow):

    python3 props/street_furniture/jateastia_660l_pari/jateastia_660l_pari_atlas.py export
    blender --background --python props/street_furniture/jateastia_660l_pari/build.py

`-- variants` rewrites the variant sheet alone. Tub and lid are one closed
solid; castors, lifting pins and handles are solids of their own.

    LOD0  eight-sided wheels in their forks, collar, pins, push handles
    LOD1  five-sided wheels, the collar flush, no forks, pins or handles
    LOD2  a tapered box with the lid's slopes, each castor four triangles

Pivot: on the ground midway between the containers, the middle of the eight
wheels. Front: the lids' lips toward -Y. Street furniture: no facts sidecar.
"""

import importlib
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import jateastia_660l_pari_atlas as L  # noqa: E402
importlib.reload(L)            # an interactive session must not keep a stale layout
import yard_timber as YT  # noqa: E402

S = L.SHEET


def ring(half, z):
    x, y = half
    return [(-x, -y, z), (x, -y, z), (x, y, z), (-x, y, z)]


def wall(name, axis, turn=1.0, wide=1.0):
    """A wall's region: its middle on the axis, its rows by height."""
    half = S.rects[name][2] / S.ppm / 2.0
    return S.rect_uv(name, lambda co: half + turn * co[axis] / wide,
                     lambda co: min(max(co[2] - L.Z_FOOT, 0.004), L.TALL - 0.004))


def shell(rings, lid, wide=1.0):
    """Tub and lid as one solid: *rings* stitched upward, then the lid's
    outline over the last one, its ends leaning in."""
    B = K.new()
    side = wall("side", 1, 1.0, wide)
    walls = (wall("front", 0, 1.0, wide), side, wall("back", 0, -1.0, wide), side)
    for k, (a, b) in enumerate(zip(rings, rings[1:])):
        ledge = abs(a[0][2] - b[0][2]) < 1e-9
        for i in range(4):
            j = (i + 1) % 4
            B.face([a[i], a[j], b[j], b[i]], K.patch("under") if ledge else walls[i])
    B.face(rings[0], K.patch("under"))
    top = rings[-1]
    x, z0, h = top[1][0], top[0][2], S.rects["lid"][3] / S.ppm
    half = S.rects["lid"][2] / S.ppm / 2.0
    cover = S.rect_uv("lid", lambda co: half + co[0] / wide * 0.99,
                      lambda co: h / 2.0 + co[1] * 0.99)
    line = [(top[0][1], z0)] + list(lid) + [(top[2][1], z0)]

    def at(s, p):
        return (s * (x - L.LEAN * (p[1] - z0)), p[0], p[1])
    for k, (p, q) in enumerate(zip(line, line[1:])):
        lip = abs(p[0] - q[0]) < 0.02           # upright: seen from above it has no depth
        B.face([at(-1, p), at(1, p), at(1, q), at(-1, q)],
               K.patch("cover") if lip else cover, smooth=k > 1)
    for s in (-1, 1):
        B.face([at(s, p) for p in line], K.patch("cover"))
    return B


def wheel(x, y, n):
    """A closed wheel, a flat on the ground."""
    r = L.WHEEL_R
    z = r * math.cos(math.pi / n)
    pts = [(x - L.WHEEL_W / 2, y + r * math.sin(a), z - r * math.cos(a))
           for a in ((k + 0.5) * 2 * math.pi / n for k in range(n))]
    half = S.rects["wheel"][2] / S.ppm / 2.0
    disc = S.rect_uv("wheel", lambda co: half + co[1] - y, lambda co: half + co[2] - z)
    return K.extrude(pts, (L.WHEEL_W, 0.0, 0.0), K.patch("tread"), disc, disc)


def castor(x, y):
    """A castor far away: the tetrahedron on its box's alternate corners,
    which covers the box's outline from the front, the side and above."""
    a, b, h, uv = 0.035, 0.07, L.Z_FOOT - 0.015, K.patch("tread")
    p = [(x - a, y - b, 0.0), (x + a, y + b, 0.0), (x + a, y - b, h), (x - a, y + b, h)]
    B = K.new()
    for q in range(4):
        B.face([p[i] for i in range(4) if i != q], uv)
    return B


def handle(y):
    """A push bar under the collar, bent back into the wall at its ends."""
    s = -1 if y < 0 else 1
    z, inner = 0.875, s * (L.NECK[1] - 0.012)
    path = [(-0.24, inner, z), (-0.24, y, z), (0.24, y, z), (0.24, inner, z)]
    return bar(path, 0.012, "steel")


def bar(path, r, patch):
    """A square bar along level *path*, mitred at its two bends."""
    x0, x1 = path[1][0], path[2][0]
    (_, a, z), (_, y, _) = path[0], path[1]
    s = 1 if y > a else -1
    outer = [(x0 - r, a), (x0 - r, y + s * r), (x1 + r, y + s * r), (x1 + r, a)]
    inner = [(x1 - r, a), (x1 - r, y - s * r), (x0 + r, y - s * r), (x0 + r, a)]
    B, uv = K.new(), K.patch(patch)
    lo = [(px, py, z - r) for px, py in outer + inner]
    hi = [(px, py, z + r) for px, py in outer + inner]
    n = len(lo)
    for k in range(n):
        j = (k + 1) % n
        B.face([lo[k], lo[j], hi[j], hi[k]], uv)
    for face in (lo, hi):                       # three quads: two legs and the bar
        for q in ((0, 1, 6, 7), (1, 2, 5, 6), (2, 3, 4, 5)):
            B.face([face[i] for i in q], uv)
    return B


def container(level):
    wx, wy = L.WHEEL_AT
    if level == 2:
        full = (L.HX, L.HY)
        k = L.HX / L.RIM[0]
        lid = [(L.LID_FAR[1][0], L.LID_FAR[1][1]), (L.LID_FAR[2][0], L.LID_FAR[2][1])]
        return [shell([ring(L.FOOT, L.Z_FOOT - 0.02), ring(full, L.Z_EDGE)], lid, k)] + [
            castor(sx * wx, sy * wy) for sx in (-1, 1) for sy in (-1, 1)]
    if level == 1:
        full = (L.HX, L.HY)
        out = [shell([ring(L.FOOT, L.Z_FOOT - 0.02), ring(full, L.Z_RIM), ring(full, L.Z_EDGE)],
                     L.LID_FAR, L.HX / L.RIM[0])]
        return out + [wheel(sx * wx, sy * wy, 5) for sx in (-1, 1) for sy in (-1, 1)]
    out = [shell([ring(L.FOOT, L.Z_FOOT), ring(L.NECK, L.Z_RIM), ring(L.RIM, L.Z_RIM),
                  ring(L.RIM, L.Z_EDGE)], L.LID)]
    for sx in (-1, 1):
        for sy in (-1, 1):
            x, y = sx * wx, sy * wy
            out.append(wheel(x, y, 8))
            f = 0.036
            out.append(K.loft([[(x - f, y - 0.03, 0.075), (x + f, y - 0.03, 0.075),
                                (x + f, y + 0.03, 0.075), (x - f, y + 0.03, 0.075)],
                               [(x - f, y - 0.055, L.Z_FOOT + 0.004),
                                (x + f, y - 0.055, L.Z_FOOT + 0.004),
                                (x + f, y + 0.055, L.Z_FOOT + 0.004),
                                (x - f, y + 0.055, L.Z_FOOT + 0.004)]],
                              [K.patch("steel")], K.patch("dark"), K.patch("steel")))
        z, p = L.PIN[0], L.PIN[1] / 2.0
        a, b = sorted((sx * (L.RIM[0] - 0.004), sx * L.HX))
        out.append(K.box(a, b, -p, p, z - p, z + p, "steel", "steel", "steel"))
    return out + [handle(s * (L.HY - 0.012)) for s in (-1, 1)]


def parts(level):
    out = []
    for x in L.AT:
        for B in container(level):
            for v in B.bm.verts:
                v.co.x += x
            out.append(B)
    return out


def footprint():
    x, y = L.AT[1] + L.WHEEL_AT[0] + L.WHEEL_W / 2, L.WHEEL_AT[1]
    return [(-x, -y), (x, -y), (x, y), (-x, y)]


P = YT.Prop(HERE, L, parts, footprint)
K = P.kit

if __name__ == "__main__":
    P.asset.main(P.build_all)      # street furniture ships no sidecar
