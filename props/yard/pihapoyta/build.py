# SPDX-License-Identifier: GPL-3.0-or-later

"""Deterministic rebuild of pihapoyta, the timber picnic table.

A table and its two benches on a pair of A-frames, 1.80 x 1.50 m. Dimensions,
atlas layout and textures live in pihapoyta_atlas.py beside this file; the
kit is scripts/yard_timber.py. From the repository root, textures first
(system Python with scipy and Pillow):

    python3 props/yard/pihapoyta/pihapoyta_atlas.py export
    blender --background --python props/yard/pihapoyta/build.py

`-- facts` rewrites the sidecar alone, `-- variants` the sheet alone.

Every board is a closed solid. The legs stand in one plane of each frame and
the bearers are bolted to their inside, so no two share a face.

    LOD0  every board, leg, bearer and brace
    LOD1  the top and each seat one slab, its gaps painted
    LOD2  the braces gone

The gap between the top and the benches is open on every tier.

Pivot: on the ground at the plan bounds' centre. No front.
"""

import importlib
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import pihapoyta_atlas as L  # noqa: E402
importlib.reload(L)            # an interactive session must not keep a stale layout
import yard_timber as YT  # noqa: E402

S = L.SHEET
Z_UNDER = L.Z_TOP - L.BOARD_T          # the top boards' underside
Z_SEAT_UNDER = L.Z_SEAT - L.BOARD_T
SINK = 0.003                           # a bearer's way into the boards on it


def slab(name, y0, y1, z):
    """Boards side by side as one solid, painted gaps on top."""
    top = S.rect_uv(name, lambda co: co[0] + L.LX, lambda co: co[1] - y0)
    edge = S.strip_uv("seat", lambda co: co[0] + co[1], lambda co: L.BOARD_W + co[2] - z
                      + L.BOARD_T)
    return K.box(-L.LX, L.LX, y0, y1, z - L.BOARD_T, z, [edge, "end", edge, "end"], top, "under")


def boards(level):
    out = []
    rows = [(-L.TOP_D / 2, L.TOP_N, L.TOP_GAP, L.Z_TOP, ("top_a", "top_b"), "slab_top"),
            (-L.LY, L.SEAT_N, L.SEAT_GAP, L.Z_SEAT, ("seat", "top_b"), "slab_seat"),
            (L.LY - L.SEAT_D, L.SEAT_N, L.SEAT_GAP, L.Z_SEAT, ("top_a", "seat"), "slab_seat")]
    for y0, n, gap, z, names, rect in rows:
        if level > 0:
            out.append(slab(rect, y0, y0 + n * L.BOARD_W + (n - 1) * gap, z))
            continue
        for k in range(n):
            y = y0 + L.BOARD_W / 2 + k * (L.BOARD_W + gap)
            zc = z - L.BOARD_T / 2
            out.append(K.board(names[k % 2], (-L.LX, y, zc), (L.LX, y, zc), (0, 0, 1)))
    return out


def frame(level, s):
    """The A-frame at x = s * FRAME_X: legs outside, bearers inside."""
    x = s * L.FRAME_X
    xb = x - s * (L.LEG_T - 0.002)     # the bearers' plane
    w = L.LEG_W
    out = []
    for q in (-1, 1):
        # cut level at the ground and just into the top's bearer height
        out.append(K.board("leg", (x, q * L.LEG_FOOT_Y, 0.0), (x, q * L.LEG_TOP_Y, Z_UNDER + SINK),
                           (s, 0, 0), cuts=((0, 0, 1), (0, 0, 1)), end="end_leg"))
    zt = Z_UNDER - w / 2 + SINK - 0.0005
    out.append(K.board("bearer", (xb, -L.TOP_D / 2 + 0.03, zt), (xb, L.TOP_D / 2 - 0.03, zt),
                       (s, 0, 0), end="end_leg"))
    zs = Z_SEAT_UNDER - w / 2 + SINK
    out.append(K.board("bearer", (xb, -L.LY + 0.03, zs), (xb, L.LY - 0.03, zs), (s, 0, 0),
                       end="end_leg"))
    if level < 2:
        # from the seat bearer's middle up to the top's centre
        a = (x - s * 2 * (L.LEG_T - 0.002), 0.0, zs - 0.02)
        b = (s * 0.14, 0.0, Z_UNDER + SINK)
        out.append(K.board("bearer", a, b, (0, 1, 0), W=0.07, cuts=((1, 0, 0), (0, 0, 1)),
                           end="end_leg"))
    return out


def parts(level):
    return boards(level) + frame(level, -1) + frame(level, 1)


def footprint():
    """The hull of the four feet."""
    x, y = L.FRAME_X + L.LEG_T / 2, L.LEG_FOOT_Y + 0.055
    return [(-x, -y), (x, -y), (x, y), (-x, y)]


P = YT.Prop(HERE, L, parts, footprint)
K = P.kit

if __name__ == "__main__":
    P.main()
