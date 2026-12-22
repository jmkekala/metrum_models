# SPDX-License-Identifier: GPL-3.0-or-later

"""Deterministic rebuild of kasvihuone_lasi, the small glass greenhouse.

A 2.24 x 2.95 m gabled greenhouse: a slim metal frame on a low concrete
plinth, a sliding door in the front gable and one roof vent ajar. The glass
is opaque and dark. Dimensions, atlas layout and textures live in
kasvihuone_lasi_atlas.py beside this file; the kit is
scripts/yard_timber.py. From the repository root, textures first (system
Python with scipy and Pillow):

    python3 props/yard/kasvihuone_lasi/kasvihuone_lasi_atlas.py export
    blender --background --python props/yard/kasvihuone_lasi/build.py

`-- facts` rewrites the sidecar alone, `-- variants` the sheet alone.

One closed glass body stands in the plinth; the bars, gutters, ridge cap,
door and vent are closed solids on it. Every bar is painted under its solid,
so a tier that drops the solid keeps the frame.

    LOD0  every bar, corner post and rake, square
    LOD1  the bars of the long sides and the roof, three-sided
    LOD2  the frame painted alone

The door, the open vent, the gutters and the ridge cap stay on every tier.

Pivot: on the ground at the plinth's middle, which is the plan bounds'.
Front: the door gable toward -Y.
"""

import importlib
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import kasvihuone_lasi_atlas as L  # noqa: E402
importlib.reload(L)            # an interactive session must not keep a stale layout
import yard_timber as YT  # noqa: E402

S = L.SHEET
Z0 = L.PZ - 0.01               # how deep the glass stands in the plinth
SIN, COS = math.sin(L.PITCH), math.cos(L.PITCH)


def plinth():
    def fn(axis):
        return S.strip_uv("plinth", lambda co: co[axis] + 2.0, lambda co: co[2])
    return K.box(-L.PX, L.PX, -L.PY, L.PY, 0.0, L.PZ, [fn(0), fn(1), fn(0), fn(1)], "plinth",
                 "plinth")


def body():
    """The glass: two sides, two slopes, two gables."""
    gx, y0, y1 = L.GX, L.YF, L.YB
    ring = [(gx, Z0), (gx, L.ZE), (0.0, L.ZR), (-gx, L.ZE), (-gx, Z0)]

    def length(co):
        return co[1] - y0

    def up(co):
        return (gx - abs(co[0])) / COS
    side = S.rect_uv("side", length, lambda co: co[2] - L.PZ)
    gables = [S.rect_uv(name, lambda co, s=s: gx + s * co[0], lambda co: co[2] - L.PZ)
              for name, s in (("front", 1), ("back", -1))]
    return K.extrude([(x, y0, z) for x, z in ring], (0.0, y1 - y0, 0.0),
                     [side, S.rect_uv("roof_vent", length, up), S.rect_uv("roof", length, up),
                      side, K.patch("dark")], *gables)


def slim(level, a, b, out):
    """A glazing bar from *a* to *b* on the glass, which faces *out*."""
    w, p = L.BAR, L.PROUD
    sink = 0.004
    if level == 0:
        mid = tuple((p - sink) / 2 * c for c in out)
        return K.board("bar", tuple(map(sum, zip(a, mid))), tuple(map(sum, zip(b, mid))), out,
                       T=p + sink, end="frame")
    # three-sided, its flat face outward like the square bar's
    d = [q - r for q, r in zip(b, a)]
    n = math.sqrt(sum(c * c for c in d))
    d = [c / n for c in d]
    across = (out[1] * d[2] - out[2] * d[1], out[2] * d[0] - out[0] * d[2],
              out[0] * d[1] - out[1] * d[0])
    pts = [tuple(a[i] + s * w / 2 * across[i] + t * out[i] for i in range(3))
           for s, t in ((-1, p), (1, p), (0, -0.015))]
    fn = K.patch("frame")
    return K.extrude(pts, tuple(c * n for c in d), fn, fn, fn)


def bars(level):
    out = []
    for k in range(1, L.BAYS):
        y = L.YF + L.bay(k)
        for s in (-1, 1):
            out.append(slim(level, (s * L.GX, y, Z0), (s * L.GX, y, L.ZE - 0.02), (s, 0, 0)))
            out.append(slim(level, (s * L.GX, y, L.ZE), (s * 0.02, y, L.ZR - 0.02 * SIN / COS),
                            (s * SIN, 0, COS)))
    if level:
        return out
    q = L.BAR / 2
    for s in (-1, 1):
        for y, e in ((L.YF, -1), (L.YB, 1)):
            # a square post on the corner, a rake up from it
            x, yc = s * (L.GX + L.PROUD - q), y + e * (L.PROUD - q)
            out.append(K.board("bar", (x, yc, Z0 + 0.003), (x, yc, L.ZE + 0.004), (0, e, 0),
                               W=L.BAR, T=L.BAR, end="frame"))
            r = (L.PROUD - q) / COS
            ry = y + e * (L.PROUD - q - 0.001)
            out.append(K.board("bar", (s * L.GX, ry, L.ZE + r), (s * 0.004, ry, L.ZR + r - 0.004
                                                                * SIN / COS), (0, e, 0),
                               cuts=((1, 0, 0), (1, 0, 0)), W=L.BAR, T=L.BAR, end="frame"))
    return out


def gutters():
    """A square gutter along each eave, flush with the plinth."""
    out = []
    for s in (-1, 1):
        x0, x1 = sorted((s * (L.GX - 0.01), s * L.PX))
        y0, y1 = L.YF - L.PROUD - 0.004, L.YB + L.PROUD + 0.004
        z0, z1 = L.EAVE - 0.07, L.EAVE
        face = S.strip_uv("gutter", lambda co: co[1] + 2.0, lambda co: co[2] - z0)
        top = S.strip_uv("gutter", lambda co: co[1] + 2.0, lambda co: 0.07 + 0.045)
        out.append(K.box(x0, x1, y0, y1, z0, z1, [K.patch("frame"), face, K.patch("frame"), face],
                         top, "frame"))
    return out


def ridge():
    """The ridge cap, a flat-sided hood over the slopes' upper ends."""
    w, y0, y1 = 0.075, L.YF - L.PROUD - 0.006, L.YB + L.PROUD + 0.006
    foot = L.ZR - w * SIN / COS + 0.012
    v = S.strip_uv("ridge", lambda co: co[1] + 2.0, lambda co: 0.08 + co[0])
    poly = [(-w, y0, foot), (w, y0, foot), (0.0, y0, L.RIDGE)]
    return K.extrude(poly, (0.0, y1 - y0, 0.0), [K.patch("frame"), v, v], K.patch("frame"),
                     K.patch("frame"))


def door():
    h = L.DOOR_W / 2
    face = S.rect_uv("door", lambda co: co[0] + h, lambda co: co[2] - L.PZ)
    f = K.patch("frame")
    return K.box(-h, h, -L.PY, L.YF + 0.004, L.PZ - 0.004, L.DOOR_Z, [face, f, f, f], f, f)


def vent():
    """The +X slope's vent, hinged under the ridge cap and propped open."""
    a = L.PITCH - L.VENT_OPEN
    y0, y1 = L.YF + L.bay(L.VENT_BAY) - 0.012, L.YF + L.bay(L.VENT_BAY + 1) + 0.012
    x0 = 0.045
    z0 = L.ZR - x0 * SIN / COS + 0.020
    d, n = (math.cos(a), -math.sin(a)), (math.sin(a), math.cos(a))
    p = [(x0, z0), (x0 + L.VENT_L * d[0], z0 + L.VENT_L * d[1])]
    p += [(q[0] + L.VENT_T * n[0], q[1] + L.VENT_T * n[1]) for q in reversed(p)]
    top = S.rect_uv("vent", lambda co: (co[1] - y0) * (L.L_ / L.BAYS) / (y1 - y0),
                    lambda co: L.VENT_L - (co[0] - x0 - L.VENT_T * n[0]) / d[0])
    f = K.patch("frame")
    return K.extrude([(x, y0, z) for x, z in p], (0.0, y1 - y0, 0.0), [K.patch("glass"), f, top, f],
                     f, f)


def parts(level):
    out = [plinth(), body(), ridge(), door(), vent()] + gutters()
    return out + (bars(level) if level < 2 else [])


FOOTPRINT = [(-L.PX, -L.PY), (L.PX, -L.PY), (L.PX, L.PY), (-L.PX, L.PY)]
P = YT.Prop(HERE, L, parts, FOOTPRINT)
K = P.kit

if __name__ == "__main__":
    P.main()
