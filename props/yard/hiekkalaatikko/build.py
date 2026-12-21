# SPDX-License-Identifier: GPL-3.0-or-later

"""Deterministic rebuild of hiekkalaatikko, the timber sandbox.

A square box with a seat ledge all round, heaped sand below the rim, a
slatted lid leaning on one side, a bucket and a spade. Dimensions, atlas
layout and textures live in hiekkalaatikko_atlas.py beside this file; the kit
is scripts/yard_timber.py. From the repository root, textures first (system
Python with scipy and Pillow):

    python3 props/yard/hiekkalaatikko/hiekkalaatikko_atlas.py export
    blender --background --python props/yard/hiekkalaatikko/build.py

`-- facts` rewrites the sidecar alone, `-- variants` the sheet alone.

The box, its ledge and the sand are one closed solid; the lid's boards, the
bucket, the spade and the sand cake are closed solids of their own.

    LOD0  the lid as six slats on two battens, a finely heaped sand
    LOD1  the lid one slab on its battens, the bucket and spade simpler
    LOD2  the lid without battens, the ledge's lip painted

Pivot: on the ground at the plan bounds' centre, the leaning lid included, so
off the box's middle toward it. No front.
"""

import importlib
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import hiekkalaatikko_atlas as L  # noqa: E402
importlib.reload(L)            # an interactive session must not keep a stale layout
import yard_timber as YT  # noqa: E402

S = L.SHEET
GRID = (6, 3, 2)               # the sand's cells a side, per tier


def turn(k, u, v):
    """The point (u, v), v outward, of side *k*: front, right, back, left."""
    return ((u, -v), (v, u), (-u, v), (-v, -u))[k]


def box_and_sand(level):
    """Sides, ledge, inner faces and the sand's surface, closed underneath."""
    B = K.new()
    r, ri, zt, t = L.R, L.R_IN, L.Z_TOP, L.LEDGE_T
    lip = 0.0 if level == 2 else L.LIP
    rs = r - lip
    n = GRID[level]
    for k in range(4):
        def at(u, v, z, k=k):
            return turn(k, u, v) + (z,)
        side = S.rects["side_a" if k % 2 == 0 else "side_b"]
        ledge = S.rects["ledge_a" if k % 2 == 0 else "ledge_b"]

        def along(rect, half):
            return lambda u: rect[0] + rect[2] * (u + half) / (2.0 * half)
        us, ul = along(side, rs), along(ledge, r)
        zb = zt - t
        B.face([at(-rs, rs, 0.0), at(rs, rs, 0.0), at(rs, rs, zb), at(-rs, rs, zb)],
               [(us(-rs), side[1]), (us(rs), side[1]), (us(rs), side[1] + side[3]),
                (us(-rs), side[1] + side[3])])
        if lip:
            B.face([at(-rs, rs, zb), at(rs, rs, zb), at(r, r, zb), at(-r, r, zb)],
                   K.patch("dark"))
        e = S.m(t)
        y0 = ledge[1]
        B.face([at(-r, r, zb), at(r, r, zb), at(r, r, zt), at(-r, r, zt)],
               [(ul(-r), y0), (ul(r), y0), (ul(r), y0 + e), (ul(-r), y0 + e)])
        B.face([at(-r, r, zt), at(r, r, zt), at(ri, ri, zt), at(-ri, ri, zt)],
               [(ul(-r), y0 + e), (ul(r), y0 + e), (ul(ri), y0 + ledge[3]),
                (ul(-ri), y0 + ledge[3])])
        # the inner face down to the sand's uneven edge
        inner = S.rects["inner"]
        ui = along(inner, ri)
        foot = [ri - 2.0 * ri * i / n for i in range(n + 1)]
        pts = [at(-ri, ri, zt), at(ri, ri, zt)] + [
            turn(k, u, ri) + (L.sand_z(*turn(k, u, ri)),) for u in foot]
        uu = [-ri, ri] + foot
        B.face(pts, [(ui(u), inner[1] + inner[3] - S.m(zt - p[2])) for u, p in zip(uu, pts)])
    B.face([(-rs, -rs, 0.0), (rs, -rs, 0.0), (rs, rs, 0.0), (-rs, rs, 0.0)], K.patch("dark"))
    top = S.rect_uv("sand", lambda co: co[0] + ri, lambda co: co[1] + ri)

    def p(i, j):
        # quantised as turn() gives the edge: the same numbers either way
        x, y = -ri + 2.0 * ri * i / n, -ri + 2.0 * ri * j / n
        return (x, y, L.sand_z(x, y))
    for i in range(n):
        for j in range(n):
            a, b, c, d = p(i, j), p(i + 1, j), p(i + 1, j + 1), p(i, j + 1)
            # the flatter diagonal
            if abs(a[2] - c[2]) < abs(b[2] - d[2]):
                tris = ((a, b, c), (a, c, d))
            else:
                tris = ((a, b, d), (b, c, d))
            for tri in tris:
                B.face(tri, top, smooth=True)
    return B


def lid(level):
    """Leaning on the ledge's outer arris, its lowest slat on the ground."""
    ct, st = math.cos(L.LEAN), math.sin(L.LEAN)
    up, out = (-ct, 0.0, st), (st, 0.0, ct)
    tb, ts = L.BATTEN_T, L.SLAT_T
    x0 = L.R + (L.Z_TOP + tb * ct) / math.tan(L.LEAN) + 0.002
    foot = (x0, 0.0, -tb * ct)           # the battens' underside, produced to the slats' foot

    def at(s, d, y):
        return tuple(foot[i] + s * up[i] + d * out[i] + (y if i == 1 else 0.0) for i in range(3))
    h = L.LID_L / 2
    solids = []
    if level == 0:
        for k in range(L.SLATS):
            s = L.SLAT_W / 2 + k * (L.SLAT_W + L.SLAT_GAP)
            solids.append(K.board("slat", at(s, tb + ts / 2, -h), at(s, tb + ts / 2, h), out))
    else:
        face = S.rect_uv("lid", lambda co: co[1] + h, lambda co: sum(
            (co[i] - foot[i]) * up[i] for i in range(3)))
        ring = [at(0.0, tb + ts, -h), at(0.0, tb + ts, h), at(L.LID_D, tb + ts, h),
                at(L.LID_D, tb + ts, -h)]
        solids.append(K.extrude(ring, tuple(-ts * v for v in out), K.patch("end"), face, face))
    if level < 2:
        for y in (-L.BATTEN_Y, L.BATTEN_Y):
            d = tb / 2 + 0.001
            solids.append(K.board("batten", at(0.07, d, y), at(L.LID_D - 0.03, d, y),
                                  tuple(-v for v in out)))
    return solids


def ring(cx, cy, z, r, n, phase=0.0):
    return [(cx + r * math.cos(2 * math.pi * (i + phase) / n),
             cy + r * math.sin(2 * math.pi * (i + phase) / n), z) for i in range(n)]


def bucket(level):
    n = (10, 6, 5)[level]
    cx, cy = L.BUCKET_AT
    z0 = L.sand_z(cx, cy) - 0.012
    z1 = z0 + L.BUCKET_H
    x, y, w, h = S.rects["bucket"]
    B = K.new()
    lo, hi = ring(cx, cy, z0, L.BUCKET_R0, n), ring(cx, cy, z1, L.BUCKET_R1, n)
    v1 = y + S.m(L.BUCKET_H)
    for i in range(n):
        j = (i + 1) % n
        u0, u1 = x + w * i / n, x + w * (i + 1) / n
        B.face([lo[i], lo[j], hi[j], hi[i]], [(u0, y), (u1, y), (u1, v1), (u0, v1)], smooth=True)
    B.face(lo, K.patch("dark"))
    if level == 2:
        B.face(hi, K.patch("bucket_in"))
        return B
    inner = ring(cx, cy, z0 + 0.05, L.BUCKET_R0 - 0.004, n)
    for i in range(n):
        j = (i + 1) % n
        B.face([hi[i], hi[j], inner[j], inner[i]], K.patch("bucket_in"), smooth=True)
    B.face(inner, K.patch("bucket_in"))
    return B


def cake(level):
    """A bucketful of sand turned out beside it."""
    n = (10, 6, 5)[level]
    cx, cy = L.CAKE_AT
    z0 = L.sand_z(cx, cy) - 0.02
    fn = K.patch("cake")
    return K.loft([ring(cx, cy, z0, 0.092, n, 0.3), ring(cx, cy, z0 + 0.135, 0.068, n, 0.3)],
                  [fn], fn, fn, smooth=False)


def spade(level):
    """A child's spade standing in the heap."""
    a = (-0.36, 0.02, L.sand_z(-0.36, 0.02) - 0.03)
    d = (-0.17, 0.05, 0.98)

    def at(s, side=0.0):
        return (a[0] + s * d[0], a[1] + s * d[1] + side, a[2] + s * d[2])
    blade = [at(0.0, -0.045), at(0.0, 0.045), at(0.16, 0.05), at(0.19, 0.0), at(0.16, -0.05)]
    out = [K.extrude(blade, (0.014, 0.0, 0.0024), K.patch("spade"), K.patch("spade"),
                     K.patch("spade"))]
    q = at(0.17)
    q = (q[0] + 0.007, q[1], q[2])
    r = at(0.52)
    out.append(K.tube("shaft", [q, r], 0.013, n=(5, 3, 3)[level], end="shaft_end"))
    if level < 2:
        out.append(K.tube("shaft", [at(0.515, -0.055), at(0.515, 0.055)], 0.012,
                          n=(5, 3)[level], end="shaft_end"))
    return out


def parts(level):
    return [box_and_sand(level)] + lid(level) + [bucket(level), cake(level)] + spade(level)


def footprint():
    r = L.R - L.LIP
    return [(-r, -r), (r, -r), (r, r), (-r, r)]


P = YT.Prop(HERE, L, parts, footprint)
K = P.kit

if __name__ == "__main__":
    P.main()
