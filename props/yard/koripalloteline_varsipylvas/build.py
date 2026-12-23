# SPDX-License-Identifier: GPL-3.0-or-later

"""Deterministic rebuild of koripalloteline_varsipylvas, a schoolyard
basketball hoop.

One steel post on a bolted foot plate carries a plain backboard 1.2 m in
front of it on an arm, a brace and two stays, with a bare ring at 3.05 m.
Dimensions, atlas layout and textures live in
koripalloteline_varsipylvas_atlas.py beside this file; the kit is
scripts/yard_timber.py. From the repository root, textures first (system
Python with scipy and Pillow):

    python3 props/yard/koripalloteline_varsipylvas/koripalloteline_varsipylvas_atlas.py export
    blender --background --python props/yard/koripalloteline_varsipylvas/build.py

`-- facts` rewrites the sidecar alone, `-- variants` the sheet alone.

Every part is a closed solid; the tubes' ends lie inside what carries them.

    LOD0  eight-sided post, gussets on its foot plate, six-sided tubes, the
          steel frame behind the board, a ring of eighteen sides and its struts
    LOD1  six-sided post, four-sided arm and brace, a ring of twelve sides; the
          frame behind the board painted, the gussets and struts gone
    LOD2  square post, three-sided tubes, a ring of eight sides

The post, plate, arm, brace, both stays, the board and the ring stay on
every tier.

Pivot: on the ground at the plan bounds' centre, between post and ring.
Front: the board's face toward -Y.
"""

import importlib
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import koripalloteline_varsipylvas_atlas as L  # noqa: E402
importlib.reload(L)            # an interactive session must not keep a stale layout
import yard_timber as YT  # noqa: E402

S = L.SHEET
END_Y = L.BOARD_T - 0.008      # a stay or the arm ends inside the board


def post(level):
    n = (8, 6, 4)[level]
    r = (L.POST_R / math.cos(math.pi / 8), L.POST_R * 1.08, L.POST_R * 1.30)[level]
    return K.tube("post", [(0, L.POST_Y, L.PLATE_T - 0.004), (0, L.POST_Y, L.POST_Z)], r, n=n,
                  end="metal")


def tube(level, a, b, r, far=4):
    """A straight tube: six sides, then *far*, then three."""
    n = (6, far, 3)[level]
    return K.tube("tube", [a, b], r * {6: 1.0, 4: 1.15, 3: 1.2}[n], n=n, end="metal",
                  phase=0.25 if n == 3 else 0.5)


def foot(level):
    h, y = L.PLATE / 2, L.POST_Y
    top = S.rect_uv("plate", lambda co: co[0] + h, lambda co: co[1] - y + h)
    out = [K.box(-h, h, y - h, y + h, 0.0, L.PLATE_T, "metal", top, "metal")]
    if level == 0:
        for k in range(4):
            c, s = math.cos(k * math.pi / 2), math.sin(k * math.pi / 2)

            def at(d, t, z):
                return (d * c - t * s, y + d * s + t * c, z)
            t = L.GUSSET_T / 2
            r0, r1, z0 = L.POST_R - 0.006, L.POST_R + L.GUSSET, L.PLATE_T - 0.003
            tri = [at(r0, -t, z0), at(r1, -t, z0), at(r0, -t, L.GUSSET_Z)]
            vec = YT._add(at(0, t, 0), YT._mul(at(0, -t, 0), -1.0))
            fn = K.patch("metal")
            out.append(K.extrude(tri, vec, fn, fn, fn))
    return out


def board(level):
    x, (z0, z1) = L.BOARD_X, L.BOARD_Z
    front = S.rect_uv("board", lambda co: co[0] + x, lambda co: co[2] - z0)
    rear = S.rect_uv("board_rear", lambda co: x - co[0], lambda co: co[2] - z0)
    ring = [(-x, 0.0, z0), (x, 0.0, z0), (x, 0.0, z1), (-x, 0.0, z1)]
    out = [K.extrude(ring, (0.0, L.BOARD_T, 0.0), K.patch("edge"), front, rear)]
    if level == 0:
        f, y = L.FRAME, L.BOARD_T + L.FRAME / 2 - 0.002
        for z in L.FRAME_Z:
            out.append(K.board("bar", (-L.FRAME_X - f / 2, y, z), (L.FRAME_X + f / 2, y, z),
                               (0, 1, 0), W=f, T=f, end="metal"))
        for sx in (-1, 1):
            # a hair thinner, so that its faces do not lie in the rails'
            out.append(K.board("bar", (sx * L.FRAME_X, y, L.FRAME_Z[0]),
                               (sx * L.FRAME_X, y, L.FRAME_Z[1]), (0, 1, 0), W=f - 0.003,
                               T=f - 0.003, end="metal"))
    return out


def ring(level):
    n = (18, 12, 8)[level]
    k = 4 if level == 0 else 3
    r = L.RING_R if level == 0 else L.RING_R * 1.15
    # a corner points at -Y, the section's first one outward: the rim's outer
    # edge, and so the plan bounds, are the same on every tier
    rp = L.RING_OUT - r / math.cos(math.pi / n)
    z = L.RING_Z - (r if k == 4 else r * math.sin(math.pi / 3))
    path = [(rp * math.sin(2 * math.pi * i / n), L.RING_Y - rp * math.cos(2 * math.pi * i / n), z)
            for i in range(n)]
    a = math.pi / n
    out = [K.tube("ring", path, r, n=k, closed=True, phase=0.0,
                  side=(math.sin(a), -math.cos(a), 0.0))]
    # the mount: a stub from the board to the rim, and on LOD0 two struts
    y, h = S.rows["ring"]

    def red(co):
        return 8.0, y + h / 2.0
    y1 = L.RING_Y + rp * math.cos(math.pi / n if n % 2 else 0.0)
    out.append(K.box(-0.06, 0.06, y1, 0.004, L.RING_Z - 0.055, L.RING_Z - 0.004, red, red, red))
    if level == 0:
        for sx in (-1, 1):
            a = math.radians(50)
            out.append(K.tube("ring", [(sx * 0.05, -0.006, L.RING_Z - 0.045), (
                sx * rp * math.sin(a), L.RING_Y + rp * math.cos(a), z)], 0.008, n=3, end="metal"))
    return out


def parts(level):
    y, r = L.POST_Y, L.ARM_R
    out = [post(level)] + foot(level) + board(level) + ring(level)
    out.append(tube(level, (0, y, L.ARM_Z), (0, END_Y, L.ARM_Z), r))
    out.append(tube(level, (0, y, L.BRACE_Z), (0, L.BRACE_Y, L.ARM_Z), L.BRACE_R))
    sx, sz = L.STAY_TO
    out += [tube(level, (s * 0.02, y, L.STAY_Z), (s * sx, END_Y, sz), L.STAY_R, far=3)
            for s in (-1, 1)]
    return out


def footprint():
    h, y = L.PLATE / 2, L.POST_Y
    return [(-h, y - h), (h, y - h), (h, y + h), (-h, y + h)]


P = YT.Prop(HERE, L, parts, footprint)
K = P.kit

if __name__ == "__main__":
    P.main()
