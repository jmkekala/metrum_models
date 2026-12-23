# SPDX-License-Identifier: GPL-3.0-or-later

"""Deterministic rebuild of jalkapallomaali_verkko, a schoolyard football goal
with its net.

A free-standing white tube frame, 3.00 x 2.00 m in the clear: posts and
crossbar in one, a stay from each top corner level backward and then down to
a ground frame, and the net over the roof, the back and both sides.
Dimensions, atlas layout, net and textures live in
jalkapallomaali_verkko_atlas.py beside this file; the kit is
scripts/yard_timber.py. From the repository root, textures first (system
Python with scipy and Pillow):

    python3 props/yard/jalkapallomaali_verkko/jalkapallomaali_verkko_atlas.py export
    blender --background --python props/yard/jalkapallomaali_verkko/build.py

`-- facts` rewrites the sidecar alone.

Every part is a closed solid: three runs of tube whose ends lie inside one
another, and the net, a slab 3 mm thick whose edges lie inside the tubes. The
net takes the second material, an approved alpha cutout (CLAUDE.md, Cutouts).

    LOD0  twelve-sided posts and crossbar, eight-sided stays with a bend, the
          net's roof sagging in four spans
    LOD1  eight-sided posts and crossbar, four-sided stays and ground frame,
          the sag in two spans
    LOD2  square posts and crossbar, three-sided stays and ground frame

The whole frame and the whole net stay on every tier.

Pivot: on the ground at the plan bounds' centre. Front: the mouth, toward -Y.
"""

import importlib
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import jalkapallomaali_verkko_atlas as L  # noqa: E402
importlib.reload(L)            # an interactive session must not keep a stale layout
import yard_timber as YT  # noqa: E402

CUT = 1                        # the cutout's material slot


def tube(path, r, n, side):
    """A tube whose section reaches exactly *r* toward and across *side*, so
    that every tier has one outline; with three sides, *r* away from the
    path's inside."""
    if n == 3:
        return K.tube("tube", path, r, n=3, end="metal", phase=0.25, side=side)
    return K.tube("tube", path, r / math.cos(math.pi / n), n=n, end="metal", side=side)


def mouth(level):
    """Both posts and the crossbar."""
    n, x, z = (12, 8, 4)[level], L.POST_X, L.BAR_Z
    return K.tube("bar", [(-x, 0, 0), (-x, 0, z), (x, 0, z), (x, 0, 0)],
                  L.POST_R / math.cos(math.pi / n), n=n, end="metal", side=(0.0, 1.0, 0.0))


def ground(level):
    n, r, x = (8, 4, 3)[level], L.GROUND_R, L.POST_X
    z = r * math.cos(math.pi / 6) if n == 3 else r
    return tube([(-x, 0, z), (-x, L.DEPTH, z), (x, L.DEPTH, z), (x, 0, z)], r, n, (0.0, 0.0, 1.0))


def stay(level, x):
    top, foot = (L.STUB_Y, L.BAR_Z), (L.DEPTH, L.GROUND_R)
    path = [(0.0, L.BAR_Z), top, foot]
    if level == 0:
        d = math.dist(top, foot)
        path[1:2] = [(top[0] - 0.035, top[1]),
                     tuple(a + (b - a) * 0.035 / d for a, b in zip(top, foot))]
    return tube([(x, y, z) for y, z in path], L.STAY_R, (8, 4, 3)[level], (1.0, 0.0, 0.0))


def net(level):
    """The net as one closed slab: an open box (roof, back and sides, no
    mouth, no floor) twice, L.NET_T either side of its surface, joined round
    its rim. Both skins carry the tile at the same place, in metres along
    each panel; the rim, inside the tubes, samples a hole."""
    spans, rows = ((4, 2), (2, 2), (2, 1))[level]
    X, Z, g = L.POST_X, L.BAR_Z, L.GROUND_R
    slope = math.dist((L.STUB_Y, Z), (L.DEPTH, g))
    P = {}
    for i in range(spans + 1):
        t = i / spans
        sag = L.SAG * (1.0 - (2.0 * t - 1.0) ** 2)
        x = -X + 2.0 * X * t
        P[i, 0] = (x, 0.0, Z)
        for j in range(rows + 1):
            k = j / rows
            # the roof hangs between the stays; the back slackens with it
            P[i, 1 + j] = (x, L.STUB_Y + (L.DEPTH - L.STUB_Y) * k - 0.5 * sag * (1.0 - k),
                           Z + (g - Z) * k - sag * (1.0 - k))
    P["a"], P["b"] = (-X, 0.0, g), (X, 0.0, g)
    s = [0.0] + [L.STUB_Y + slope * j / rows for j in range(rows + 1)]
    m = L.NET_PPM

    def flat(key):
        return (P[key][0] + X) * m, -s[key[1]] * m

    def side(key):
        return P[key][1] * m, P[key][2] * m
    tris = []
    for i in range(spans):
        for j in range(rows + 1):
            a, b, c, d = (i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)
            tris += [((a, b, c), flat), ((a, c, d), flat)]
    for i, low in ((0, "a"), (spans, "b")):
        edge = [(i, j) for j in range(rows + 2)]
        for p, q in zip(edge, edge[1:]):
            tris.append(((low, p, q) if i == 0 else (low, q, p), side))

    def normal(tri):
        a, b, c = (P[k] for k in tri)
        return YT._unit(YT._cross(YT._add(b, YT._mul(a, -1.0)), YT._add(c, YT._mul(a, -1.0))))
    away = {}
    for tri, _ in tris:
        for k in tri:
            away.setdefault(k, []).append(normal(tri))

    def skin(k, sign):
        """Vertex *k* moved off the surface: by the mean of the panels'
        directions there, far enough to clear each."""
        ns = []
        for n in away[k]:
            if all(YT._dot(n, o) < 0.98 for o in ns):
                ns.append(n)
        u = YT._unit(YT._add(*ns)) if len(ns) > 1 else ns[0]
        reach = L.NET_T / max(0.4, min(YT._dot(u, n) for n in ns))
        return YT._add(P[k], YT._mul(u, sign * reach))
    B = K.SB.Builder(L.SHEET.size, digits=5)

    def face(cos, uvs):
        f = B.face(cos, uvs)
        if f is None:
            raise ValueError("a net face without area at %s" % (cos[0],))
        f.material_index = CUT
    count = {}
    for tri, uv in tris:
        uvs = [uv(k) for k in tri]
        face([skin(k, 1.0) for k in tri], uvs)
        face([skin(k, -1.0) for k in reversed(tri)], uvs[::-1])
        for p, q in zip(tri, tri[1:] + tri[:1]):
            count.setdefault(frozenset((p, q)), []).append((p, q))
    for uses in count.values():
        if len(uses) == 1:
            p, q = uses[0]
            face([skin(q, 1.0), skin(p, 1.0), skin(p, -1.0), skin(q, -1.0)], [L.HOLE_UV] * 4)
    return B


def parts(level):
    return [mouth(level), ground(level), stay(level, -L.POST_X), stay(level, L.POST_X), net(level)]


def footprint():
    """The ground frame's outline, the posts' feet included."""
    x, y0, y1 = L.POST_X + L.POST_R, -L.POST_R, L.DEPTH + L.GROUND_R
    return [(-x, y0), (x, y0), (x, y1), (-x, y1)]


P = YT.Prop(HERE, L, parts, footprint)
# the kit's asset has one material: the net needs the approved cutout's too
P.asset = P.AB.Asset(L.ASSET, HERE, L.VARIANTS, L.DEFAULT_VARIANT, levels=(0, 1, 2),
                     night_lit=False, cutout=L.CUTOFF)
K = P.kit

if __name__ == "__main__":
    P.main()
