# SPDX-License-Identifier: GPL-3.0-or-later

"""Deterministic rebuild of kiipeilyteline_tikkaat_seina, a schoolyard
climbing frame.

Six round timber posts on steel shoes carry two steel rails: monkey bars
over the long bay, a leaning ladder at the -X end, a small climbing wall in
the short bay's front and three horizontal bars behind it. Dimensions,
atlas layout and textures live in kiipeilyteline_tikkaat_seina_atlas.py
beside this file; the kit is scripts/yard_timber.py. From the repository
root, textures first (system Python with scipy and Pillow):

    python3 props/yard/kiipeilyteline_tikkaat_seina/kiipeilyteline_tikkaat_seina_atlas.py export
    blender --background --python props/yard/kiipeilyteline_tikkaat_seina/build.py

`-- facts` rewrites the sidecar alone, `-- variants` the sheet alone.

Every part is a closed solid; the bars' ends lie inside what carries them.

    LOD0  eight-sided posts on their shoes, six-sided bars, modelled holds
    LOD1  three-sided posts and bars, shoes and holds painted

Every post, rail, rung and bar and the wall stay on both tiers. No LOD2:
three sides are the fewest that keep a bar's width from every direction, so
a further tier could only drop bars, and their loss shows at its switch.

Pivot: on the ground at the plan bounds' centre. Front: the wall's face
toward -Y.
"""

import importlib
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import kiipeilyteline_tikkaat_seina_atlas as L  # noqa: E402
importlib.reload(L)            # an interactive session must not keep a stale layout
import yard_timber as YT  # noqa: E402

S = L.SHEET


def post(level, x, sy):
    y = sy * L.POST_Y
    if level == 0:
        # the post's own length of strip starts above the painted shoe
        B = K.tube("post", [(x, y, L.SHOE_Z), (x, y, L.POST_Z)], L.POST_R / math.cos(math.pi / 8),
                   n=8, end="cap")
        uv = B.bm.loops.layers.uv.active
        for f in B.bm.faces:
            if len(f.verts) == 4:
                for loop in f.loops:
                    loop[uv].uv.x += S.m(L.SHOE_Z) / S.size
        shoe = K.tube("steel", [(x, y, 0.0), (x, y, L.SHOE_Z + 0.01)], L.SHOE_R, n=6, end="metal")
        return [B, shoe]
    # three sides, one corner out on the frame's diagonal, where it reaches
    # the round post's square: the plan bounds hold
    out = (1.0 if x > 0 else -1.0, float(sy), 0.0)
    return [K.tube("post", [(x, y, 0.0), (x, y, L.POST_Z)], L.POST_R * math.sqrt(2.0), n=3,
                   end="cap", phase=0.0, side=out)]


def bar(level, a, b, r=L.BAR_R):
    if level:
        return K.tube("steel", [a, b], r * 1.12, n=3, end="metal", phase=0.25)
    return K.tube("steel", [a, b], r, n=6, end="metal")


def stringer(level, sy):
    """One side of the ladder, cut level with the ground."""
    a = (L.LADDER_X[0], sy * L.STRING_Y, 0.0)
    b = (L.LADDER_X[1], sy * L.STRING_Y, L.LADDER_Z)
    if level == 0:
        return K.board("stringer", a, b, (0.0, sy, 0.0), cuts=((0, 0, 1), (0, 0, 1)))
    # its outer face and the middle of its inner one
    lean = math.hypot(b[0] - a[0], b[2]) / b[2]
    w, t = L.STRING_W * lean / 2.0, sy * L.STRING_T / 2.0
    rings = [[(p[0] - w, p[1] + t, p[2]), (p[0] + w, p[1] + t, p[2]), (p[0], p[1] - t, p[2])]
             for p in (a, b)]
    y0 = S.rows["stringer"][0]
    v = [y0, y0 + S.m(L.STRING_W), y0 + S.m(L.STRING_W + L.STRING_T)]
    vs = ((v[0], v[1]), (v[1], v[2]), (v[2], v[1]))
    n = S.m(math.dist(a, b))
    u0 = S.m(K.start(a, b))
    B = K.new()
    for i in range(3):
        j = (i + 1) % 3
        B.face([rings[0][i], rings[0][j], rings[1][j], rings[1][i]],
               [(u0, vs[i][0]), (u0, vs[i][1]), (u0 + n, vs[i][1]), (u0 + n, vs[i][0])])
    for ring in rings:
        B.face(ring, K.patch("end"))
    return B


def wall():
    (x0, x1), (z0, z1) = L.WALL_X, L.WALL_Z
    y = L.WALL_Y
    front = S.rect_uv("wall", lambda co: co[0] - x0, lambda co: co[2] - z0)
    rear = S.rect_uv("wall_rear", lambda co: x1 - co[0], lambda co: co[2] - z0)
    ring = [(x0, y - L.WALL_T / 2, z0), (x1, y - L.WALL_T / 2, z0),
            (x1, y - L.WALL_T / 2, z1), (x0, y - L.WALL_T / 2, z1)]
    return K.extrude(ring, (0.0, L.WALL_T, 0.0), K.patch("edge"), front, rear)


def hold(x, z, size, turn, col):
    """A blunt four-sided lump, its base just inside the wall."""
    y = L.WALL_Y - L.WALL_T / 2
    base = L.hold_ring(x, z, size, turn)
    tip = [(x + 0.55 * (a - x), z + 0.016 + 0.55 * (b - z)) for a, b in base]
    fn = K.patch("hold_" + col)
    return K.loft([[(a, y + 0.004, b) for a, b in base], [(a, y - L.HOLD_OUT, b) for a, b in tip]],
                  [fn], fn, fn)


def ladder_x(z):
    a, b = L.LADDER_X
    return a + (b - a) * z / L.LADDER_Z


def parts(level):
    out = []
    for x in L.POST_X:
        for sy in (-1, 1):
            out += post(level, x, sy)
    for sy in (-1, 1):
        out.append(bar(level, (L.POST_X[0], sy * L.POST_Y, L.RAIL_Z),
                       (L.POST_X[2], sy * L.POST_Y, L.RAIL_Z), L.RAIL_R))
        out.append(stringer(level, sy))
    y = L.POST_Y
    out += [bar(level, (x, -y, L.RAIL_Z), (x, y, L.RAIL_Z)) for x in L.OVERHEAD]
    y = L.STRING_Y
    out += [bar(level, (ladder_x(z), -y, z), (ladder_x(z), y, z)) for z in L.RUNGS]
    out += [bar(level, (L.POST_X[1], L.POST_Y, z), (L.POST_X[2], L.POST_Y, z))
            for z in L.REAR_BARS]
    out.append(wall())
    if level == 0:
        out += [hold(*h) for h in L.HOLDS]
    return out


def footprint():
    """The hull of the shoes and the ladder's feet."""
    x0, x1 = L.LADDER_X[0] - L.STRING_W / 2, L.POST_X[2] + L.SHOE_R
    ys, yp = L.STRING_Y + L.STRING_T / 2, L.POST_Y + L.SHOE_R
    xm = L.POST_X[0] - L.SHOE_R
    return [(x0, -ys), (xm, -yp), (x1, -yp), (x1, yp), (xm, yp), (x0, ys)]


P = YT.Prop(HERE, L, parts, footprint, levels=(0, 1))
K = P.kit

if __name__ == "__main__":
    P.main()
