# SPDX-License-Identifier: GPL-3.0-or-later

"""Deterministic rebuild of ulkokeittio, the outdoor kitchen.

A 3 m run: dark cabinets under a pale worktop with a sink and a hooded
grill, a planter at each end and a slatted screen behind. Dimensions, atlas
layout and textures live in ulkokeittio_atlas.py beside this file; the kit
is scripts/yard_timber.py. From the repository root, textures first (system
Python with scipy and Pillow):

    python3 props/yard/ulkokeittio/ulkokeittio_atlas.py export
    blender --background --python props/yard/ulkokeittio/build.py

`-- facts` rewrites the sidecar alone, `-- variants` the sheet alone.

Every part is a closed solid, standing on the ground or running a few
millimetres into its neighbour.

    LOD0  the sink sunk, its tap, the hood's handle, round herbs
    LOD1  sink and handle painted, no tap, three-sided slats and posts
    LOD2  the herbs plainer

The screen's eight slats with the gaps between them, the pale worktop, the
hood and the planters stay on every tier.

Pivot: on the ground at the plan bounds' centre. Front: the cook's side
toward -Y.
"""

import importlib
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import ulkokeittio_atlas as L  # noqa: E402
importlib.reload(L)            # an interactive session must not keep a stale layout
import shell_build as SB  # noqa: E402
import yard_timber as YT  # noqa: E402

S = L.SHEET


def counter(level):
    cx, (y0, y1), zt = L.CX, L.CY, L.TOP_Z - L.TOP_T
    front = S.rect_uv("front", lambda co: co[0] + cx, lambda co: co[2])
    back = S.rect_uv("back", lambda co: cx - co[0], lambda co: co[2])
    plain = K.patch("back")
    tx, (t0, t1) = L.TOP_X, L.TOP_Y
    out = [K.box(-cx, cx, y0, y1, 0.0, zt + 0.004, [front, plain, back, plain], "dark", "dark")]
    top = S.rect_uv("top", lambda co: co[0] + tx, lambda co: co[1] - t0)
    edge = S.strip_uv("edge", lambda co: co[0] + co[1] + 3.0, lambda co: co[2] - zt)
    if level:
        out.append(K.box(-tx, tx, t0, t1, zt, L.TOP_Z, edge, top, "dark"))
        return out
    # the slab with the basin let into it, one solid
    B = K.new()
    ring = [(-tx, t0), (tx, t0), (tx, t1), (-tx, t1)]
    a, b, p, q = L.SINK
    hole = [(a, p), (b, p), (b, q), (a, q)]
    SB.fill_planar(B, [ring, hole], lambda x, y: (x, y, L.TOP_Z), top)
    SB.fill_planar(B, [ring, hole], lambda x, y: (x, y, zt), K.patch("dark"))
    for k in range(4):
        (xa, ya), (xb, yb) = ring[k], ring[(k + 1) % 4]
        B.face([(xa, ya, zt), (xb, yb, zt), (xb, yb, L.TOP_Z), (xa, ya, L.TOP_Z)], edge)
        (xa, ya), (xb, yb) = hole[k], hole[(k + 1) % 4]
        B.face([(xa, ya, zt), (xb, yb, zt), (xb, yb, L.TOP_Z), (xa, ya, L.TOP_Z)],
               K.patch("steel_dark"))
    out[0] = cabinet_with_basin(front, back, plain, zt, hole)
    out.append(B)
    return out


def cabinet_with_basin(front, back, plain, zt, hole):
    """The cabinets, their top sunk under the worktop's hole for the basin,
    a little wider than the hole so that no two solids share an edge."""
    cx, (y0, y1) = L.CX, L.CY
    z1, zb = zt + 0.004, L.TOP_Z - L.SINK_D
    g = 0.002
    (a, p), (b, q) = hole[0], hole[2]
    basin = [(a - g, p - g), (b + g, p - g), (b + g, q + g), (a - g, q + g)]
    ring = [(-cx, y0), (cx, y0), (cx, y1), (-cx, y1)]
    B = K.new()
    for k, fn in enumerate((front, plain, back, plain)):
        (xa, ya), (xb, yb) = ring[k], ring[(k + 1) % 4]
        B.face([(xa, ya, 0.0), (xb, yb, 0.0), (xb, yb, z1), (xa, ya, z1)], fn)
    B.face([(x, y, 0.0) for x, y in ring], K.patch("dark"))
    SB.fill_planar(B, [ring, basin], lambda x, y: (x, y, z1), K.patch("dark"))
    for k in range(4):
        (xa, ya), (xb, yb) = basin[k], basin[(k + 1) % 4]
        B.face([(xa, ya, zb), (xb, yb, zb), (xb, yb, z1), (xa, ya, z1)], K.patch("steel_dark"))
    floor = S.rect_uv("top", lambda co: co[0] + L.TOP_X, lambda co: co[1] - L.TOP_Y[0])
    B.face([(x, y, zb) for x, y in basin], floor)
    return B


def grill(level):
    """The hood, and on the near tier the bar of its handle."""
    prof = [L.HOOD[i] for i in ((0, 2, 3, 5, 6) if level else range(len(L.HOOD)))]
    x0, w = L.GRILL_X - L.GRILL_W / 2, L.GRILL_W
    run, girth = [0.0], 0.0
    for (ya, za), (yb, zb) in zip(prof, prof[1:]):
        girth += math.hypot(yb - ya, zb - za)
        run.append(girth)
    x, y, _, h = S.rects["hood"]
    sides = []
    for k in range(len(prof)):
        if k == len(prof) - 1:
            sides.append(K.patch("dark"))
            continue
        (ya, za), (yb, zb) = prof[k], prof[k + 1]
        d = math.hypot(yb - ya, zb - za)

        def fn(co, ya=ya, za=za, yb=yb, zb=zb, d=d, r=run[k]):
            s = r + ((co[1] - ya) * (yb - ya) + (co[2] - za) * (zb - za)) / d
            return x + S.m(co[0] - x0), y + h * s / girth
        sides.append(fn)
    end = S.rect_uv("hood_end", lambda co: co[1] - L.HOOD[0][0], lambda co: co[2] - L.HOOD[0][1])
    out = [K.extrude([(x0, a, z) for a, z in prof], (w, 0.0, 0.0), sides, end, end,
                     smooth=range(0, len(prof) - 2))]
    if level == 0:
        yb, z = -0.335, 1.085
        out.append(K.tube("post", [(x0 + 0.08, yb, z), (x0 + w - 0.08, yb, z)], 0.014, n=5,
                          end="steel"))
        steel(out[-1])
        a, b, p, q = L.SINK
        xm, yt = (a + b) / 2, q + 0.07
        out.append(K.tube("post", [(xm, yt, L.TOP_Z - 0.01), (xm, yt, 1.20), (xm, yt - 0.05, 1.25),
                                   (xm, yt - 0.16, 1.23)], 0.013, n=4, end="steel"))
        steel(out[-1])
    return out


def steel(B):
    """Put a whole solid on the steel patch."""
    u, v = K.patch("steel")(None)
    uv = B.bm.loops.layers.uv.active
    for f in B.bm.faces:
        for loop in f.loops:
            loop[uv].uv = (u / S.size, v / S.size)


def planters(level):
    """A boarded box at each end, a clump of herbs standing out of it."""
    out = []
    y0, y1 = L.PLANTER_Y
    ym, w = (y0 + y1) / 2, L.PLANTER_W
    board = S.strip_uv("planter", lambda co: co[0] + co[1] + 3.0, lambda co: co[2])
    for s, height in ((-1, 0.90), (1, 0.82)):
        x0, x1 = sorted((s * L.HX, s * (L.HX - w)))
        soil = S.rect_uv("soil", lambda co: co[0] - x0, lambda co: co[1] - y0)
        out.append(K.box(x0, x1, y0, y1, 0.0, L.PLANTER_H, board, soil, "dark"))
        n = (7, 4, 4)[level]
        z0 = L.PLANTER_H - 0.012
        dz = height - z0
        rows = [(0.96, 0.0), (1.0, 0.40), (0.78, 0.80), (0.38, 1.0)]
        rows = (rows, [rows[0], (0.98, 0.45), (0.55, 1.0)], [(0.98, 0.0), (0.68, 0.95)])[level]
        xm, rx, ry = (x0 + x1) / 2, w / 2 - 0.02, (y1 - y0) / 2 - 0.035
        wide = 1.0 if level == 0 else 1.12      # four corners: out to the round's outline
        rings = []
        for i, (r, t) in enumerate(rows):
            ring = []
            for k in range(n):
                a = 2 * math.pi * (k + 0.5) / n
                j = 1.0 if level else 0.82 + 0.30 * float(YT.atlas.hash_unit(i, k, s + 5))
                ring.append((xm + min(1.0, r * j) * rx * wide * math.cos(a),
                             ym + min(1.0, r * j) * ry * wide * math.sin(a), z0 + dz * t))
            rings.append(ring)
        y, h = S.rows["leaves"]

        def fn(co, xm=xm, s=s):
            a = math.atan2(co[1] - ym, (co[0] - xm) * ry / rx)
            return S.m(4.0 + s * 1.7 + 0.26 * a), y + S.m(0.03 + co[2] - z0)

        def seam(co, f=fn):                     # the side the angle's cut runs through
            u, v = f(co)
            return (u + S.m(0.26 * 2 * math.pi) if co[1] < ym else u), v
        gaps = []
        for i in range(len(rings) - 1):
            row = []
            for k in range(n):
                pts = (rings[i][k], rings[i][(k + 1) % n])
                cut = all(p[0] < xm for p in pts) and (pts[0][1] - ym) * (pts[1][1] - ym) <= 0
                row.append(seam if cut else fn)
            gaps.append(row)
        flat = S.strip_uv("leaves", lambda co: co[0] + 5.0, lambda co: 0.3 + co[1] - ym)
        out.append(K.loft(rings, gaps, K.patch("dark"), flat, smooth=True))
    return out


def screen(level):
    out = []
    t = L.SLAT_T
    for k in range(L.SLAT_N):
        z = L.SLAT_Z + k * L.SLAT_PITCH + L.SLAT_W / 2
        if level == 0:
            y = L.SLAT_Y + t / 2
            out.append(K.board("slat", (-L.HX, y, z), (L.HX, y, z), (0, -1, 0)))
            continue
        # a flat wedge, its broad face to the cook
        h = L.SLAT_W / 2
        face = S.strip_uv("slat", lambda co: co[0] + 0.9 * k + 2.0, lambda co: co[2] - z + h)
        poly = [(-L.HX, L.SLAT_Y, z - h), (-L.HX, L.SLAT_Y, z + h), (-L.HX, L.SLAT_Y + 0.015, z)]
        out.append(K.extrude(poly, (2 * L.HX, 0.0, 0.0), face, K.patch("end"), K.patch("end")))
    y0 = L.SLAT_Y + (t - 0.003 if level == 0 else 0.004)
    top = L.SCREEN_H - 0.006
    for x in L.POSTS:
        if level == 0:
            y = (y0 + L.HY) / 2
            out.append(K.board("post", (x, y, 0.0), (x, y, top), (0, 1, 0), T=L.HY - y0))
            continue
        # three-sided, the broad face to the back
        h = L.POST_W / 2
        side = S.strip_uv("post", lambda co: co[2], lambda co: co[0] - x + h)
        poly = [(x - h, L.HY, 0.0), (x + h, L.HY, 0.0), (x, y0, 0.0)]
        out.append(K.extrude(poly, (0.0, 0.0, top), side, K.patch("dark"), K.patch("end")))
    return out


def parts(level):
    return counter(level) + grill(level) + planters(level) + screen(level)


FOOTPRINT = [(-L.HX, L.PLANTER_Y[0]), (L.HX, L.PLANTER_Y[0]), (L.HX, L.HY), (-L.HX, L.HY)]
P = YT.Prop(HERE, L, parts, FOOTPRINT)
K = P.kit

if __name__ == "__main__":
    P.main()
