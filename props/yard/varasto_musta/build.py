# SPDX-License-Identifier: GPL-3.0-or-later

"""Deterministic rebuild of varasto_musta, the batten-clad shed with an open
wood bay.

A 3.4 x 1.9 m shed under a thin single-pitch roof: a closed half with a
double door and an open half stacked with firewood. Dimensions, atlas layout
and textures live in varasto_musta_atlas.py beside this file; the kit is
scripts/yard_timber.py. From the repository root, textures first (system
Python with scipy and Pillow):

    python3 props/yard/varasto_musta/varasto_musta_atlas.py export
    blender --background --python props/yard/varasto_musta/build.py

`-- facts` rewrites the sidecar alone, `-- variants` the sheet alone.

The closed half, the bay's back wall and floor and the roof are one union;
the posts, the slats of the open end, the beam and the wood are solids of
their own.

    LOD0  the slats, two posts, the beam, the stack's uneven top
    LOD1  slats three-sided, their flat faces out
    LOD2  the stack's top a plain step, no beam

The slats, the posts and the pale wood stay on every tier.

Pivot: on the ground at the plan bounds' centre, the roof's and the body's.
Front: the door and the bay toward -Y.
"""

import importlib
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import varasto_musta_atlas as L  # noqa: E402
importlib.reload(L)            # an interactive session must not keep a stale layout
import yard_timber as YT  # noqa: E402

S = L.SHEET


def over(co):
    return co[2]


FRONT = S.rect_uv("front", lambda co: co[0] + L.HW, over)
SIDE = S.rect_uv("side", lambda co: co[1] + L.HD, over)
BACK = S.rect_uv("back", lambda co: L.HW - co[0], over)


def slab(x0, x1, y0, y1, front, east, back, west):
    """A wall piece from the ground up into the roof."""
    B, up = K.new(), 0.03
    z0, z1 = L.z_under(y0) + up, L.z_under(y1) + up
    dark = K.patch("dark")
    B.face([(x0, y0, 0.0), (x1, y0, 0.0), (x1, y0, z0), (x0, y0, z0)], front)
    B.face([(x1, y0, 0.0), (x1, y1, 0.0), (x1, y1, z1), (x1, y0, z0)], east)
    B.face([(x1, y1, 0.0), (x0, y1, 0.0), (x0, y1, z1), (x1, y1, z1)], back)
    B.face([(x0, y1, 0.0), (x0, y0, 0.0), (x0, y0, z0), (x0, y1, z1)], west)
    B.face([(x0, y0, 0.0), (x1, y0, 0.0), (x1, y1, 0.0), (x0, y1, 0.0)], dark)
    B.face([(x0, y0, z0), (x1, y0, z0), (x1, y1, z1), (x0, y1, z1)], dark)
    return B


def shell():
    hw, hd = L.HW, L.HD
    end = hw - L.SLAT_T - 0.002
    closed = slab(-hw, L.SPLIT, -hd, hd, FRONT, SIDE, BACK, SIDE)
    back = slab(0.0, end, hd - L.BACK_T, hd, BACK, K.patch("end"), BACK, K.patch("dark"))
    top = S.rect_uv("floor", lambda co: co[1] + hd - 0.03, lambda co: co[0] - L.SPLIT)
    floor = K.box(0.0, end, -hd + 0.03, hd - 0.02, 0.0, L.Z_BASE, "sill", top, "dark")
    ys, zs = (-L.RY, L.RY), (L.Z_FRONT, L.Z_BACK)
    run = L.SLOPE / (2 * L.RY)

    def up(co):                                 # from the low edge, along the slope
        return (L.RY - co[1]) * run
    sheet = S.rect_uv("roof", lambda co: co[0] + L.RX, up)
    fascia = S.strip_uv("fascia", lambda co: co[0] + co[1] + 4.0,
                        lambda co: co[2] - L.z_under(co[1]))
    roof = []
    for sx in (-1, 1):                          # two halves: the soffit is mirrored
        soffit = S.rect_uv("soffit", lambda co: abs(co[0]), up)
        x0, x1 = min(0, sx * L.RX), max(0, sx * L.RX)
        poly = [(x0, ys[0], zs[0] - L.RT), (x0, ys[1], zs[1] - L.RT), (x0, ys[1], zs[1]),
                (x0, ys[0], zs[0])]
        roof.append(K.extrude(poly, (x1 - x0, 0.0, 0.0), [soffit, fascia, sheet, fascia],
                              fascia, fascia))
    return [closed, back, floor] + roof


def open_end(level):
    """The slats of the bay's end, on the outside of its posts."""
    x = L.HW - L.SLAT_T / 2.0
    out = []
    for k in range(L.SLAT_N):
        z = L.SLAT_Z + k * L.SLAT_PITCH + L.SLAT_W / 2.0
        a, b = (x, -L.HD, z), (x, L.HD, z)
        if level == 0:
            out.append(K.board("slat", a, b, (1, 0, 0)))
            continue
        # a wedge: the flat outer face, its back a ridge
        face = S.strip_uv("slat", lambda co: co[1] + 1.3 * k, lambda co: co[2] - z + L.SLAT_W / 2)
        h = L.SLAT_W / 2.0
        poly = [(L.HW, -L.HD, z - h), (L.HW, -L.HD, z + h), (L.HW - L.SLAT_T, -L.HD, z)]
        out.append(K.extrude(poly, (0.0, 2 * L.HD, 0.0), face, K.patch("end"), K.patch("end")))
    px = L.HW - L.SLAT_T - L.POST / 2.0 + 0.003
    for y in (-L.HD + L.POST / 2 + 0.004, 0.06):
        out.append(K.board("beam", (px, y, L.Z_BASE - 0.02), (px, y, L.z_under(y) + 0.02),
                           (0, -1, 0), W=L.POST, T=L.POST))
    if level < 2:
        y = -L.HD + L.POST / 2.0 + 0.012
        z = L.z_under(y) - L.BEAM_W / 2.0 + 0.012
        out.append(K.board("beam", (L.SPLIT - 0.01, y, z), (px - L.POST / 2 + 0.01, y, z),
                           (0, -1, 0)))
    return out


def wood(level):
    """The stack: its face the logs' ends, its flank and top their lengths."""
    (x0, x1), (y0, y1) = L.LOG_X, L.LOG_Y
    z0 = L.Z_BASE - 0.01
    ends = S.rect_uv("logs", lambda co: co[0] - x0, lambda co: co[2] - z0)
    flank = S.rect_uv("lengths", lambda co: co[1] - y0, lambda co: co[2] - z0)
    top = S.rect_uv("lengths", lambda co: co[1] - y0, lambda co: 0.08 + co[0] - x0)
    prof = L.LOG_TOP if level < 2 else (L.LOG_TOP[0], L.LOG_TOP[2], L.LOG_TOP[5])
    line = [(x0 + s, z) for s, z in reversed(prof)]
    ring = [(x0, z0), (x1, z0)] + line
    n = len(ring)
    sides = [K.patch("dark"), flank] + [top] * (n - 3) + [flank]
    return K.extrude([(x, y0, z) for x, z in ring], (0.0, y1 - y0, 0.0), sides, ends, ends)


def parts(level):
    return [YT.Fuse(shell())] + open_end(level) + [wood(level)]


FOOTPRINT = [(-L.HW, -L.HD), (L.HW, -L.HD), (L.HW, L.HD), (-L.HW, L.HD)]
P = YT.Prop(HERE, L, parts, FOOTPRINT)
K = P.kit

if __name__ == "__main__":
    P.main()
