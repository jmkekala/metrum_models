# SPDX-License-Identifier: GPL-3.0-or-later

"""Deterministic rebuild of pyorateline_kaaret, a galvanised bicycle rack for
eight bicycles, empty.

Eight tube hoops, high and low by turns, on two square rails that lie on the
ground: a wheel stands between the rails, beside its hoop. Dimensions, atlas
layout and textures live in pyorateline_kaaret_atlas.py beside this file; the
kit is scripts/yard_timber.py. From the repository root, textures first
(system Python with scipy and Pillow):

    python3 props/street_furniture/pyorateline_kaaret/pyorateline_kaaret_atlas.py export
    blender --background --python props/street_furniture/pyorateline_kaaret/build.py

Every part is a closed solid; the hoops' feet lie inside the rails.

    LOD0  six-sided hoops, their corners bent in two steps
    LOD1  three-sided hoops, their corners square

Every hoop and both rails stay on both tiers. No LOD2: a hoop of 20
triangles is the fewest that keeps its legs and top from every direction.

The run repeats end to end every 4.000 m: its rails end flat on the planes
x = -2 and x = 2, and the hoops keep their 0.5 m pitch across the joint.

Pivot: on the ground at the middle of the rails' outline. No front. Street
furniture: no facts sidecar.
"""

import importlib
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import pyorateline_kaaret_atlas as L  # noqa: E402
importlib.reload(L)            # an interactive session must not keep a stale layout
import yard_timber as YT  # noqa: E402


def hoop(level, i):
    x, top = L.hoop_x(i), L.HOOP_Z[i % 2]
    r, n, phase = ((L.HOOP_R, 6, 0.5), (L.HOOP_R * 1.12, 3, 0.25))[level]
    foot, corner = (-L.RAIL_Y, L.RAIL / 2), (-L.HOOP_TOP_Y, top - r)
    half = [foot, corner]
    if level == 0:
        d = math.dist(foot, corner)
        half = [foot, tuple(c + (f - c) * L.BEND / d for f, c in zip(foot, corner)),
                None, (corner[0] + L.BEND, corner[1])]
        (y0, z0), (y1, z1) = half[1], half[3]
        # the bend's middle, on the arc between its ends
        half[2] = ((y0 + y1) / 4 + corner[0] / 2, (z0 + z1) / 4 + corner[1] / 2)
    path = half + [(-y, z) for y, z in reversed(half)]
    return K.tube("tube", [(x, y, z) for y, z in path], r, n=n, end="metal", phase=phase,
                  side=(1.0, 0.0, 0.0))


def parts(level):
    h, z = L.LENGTH / 2, L.RAIL / 2
    out = [K.board("rail", (-h, y, z), (h, y, z), (0, 0, 1), end="metal", u=0.0)
           for y in (-L.RAIL_Y, L.RAIL_Y)]
    return out + [hoop(level, i) for i in range(L.BIKES)]


def footprint():
    x, y = L.LENGTH / 2, L.RAIL_Y + L.RAIL / 2
    return [(-x, -y), (x, -y), (x, y), (-x, y)]


P = YT.Prop(HERE, L, parts, footprint, levels=(0, 1))
K = P.kit

if __name__ == "__main__":
    P.asset.main(P.build_all)      # street furniture ships no sidecar
