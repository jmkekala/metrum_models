# SPDX-License-Identifier: GPL-3.0-or-later

"""Deterministic rebuild of lammitystolppa_kaksi_autoa, a car heating post
for two cars: a lockable socket box on a tube.

Dimensions, atlas layout and textures live in lammitystolppa_atlas.py beside
this file; the kit is scripts/yard_timber.py. From the repository root,
textures first (system Python with scipy and Pillow):

    python3 props/street_furniture/lammitystolppa_kaksi_autoa/lammitystolppa_atlas.py export
    blender --background --python props/street_furniture/lammitystolppa_kaksi_autoa/build.py

Two closed solids on every tier, the tube with its foot collar and the box:

    LOD0  a ten-sided tube, the door's curve in five corners
    LOD1  six-sided, the box the same
    LOD2  four-sided, the curve in three

Pivot: on the ground on the tube's axis. Front: the box's door toward -Y.
Street furniture: no facts sidecar.
"""

import functools
import importlib
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import lammitystolppa_atlas as L  # noqa: E402
importlib.reload(L)            # an interactive session must not keep a stale layout
import yard_timber as YT  # noqa: E402

SIDES = (10, 6, 4)
FAT = (1.0, 1.04, 1.18)        # the corner radius, so the tube keeps its width as sides go
KEEP = ((0, 1, 2, 3, 4, 5), (0, 1, 2, 3, 4, 5), (0, 2, 4, 5))         # the face's corners kept


def box(level):
    """The box: the face's kept corners, then the back's foot."""
    pts = [(L.FACE[i], L.RUN[i]) for i in KEEP[level]]
    S, h = L.SHEET, L.BOX_W / 2
    fx, fy, _, _ = S.rects["face"]
    ring = [(-h, y, z) for (y, z), _ in pts] + [(-h, L.BOX_D / 2, L.Z_FOOT)]
    sides = []
    for (_, s0), (_, s1) in zip(pts, pts[1:]):
        a, b, r = fy + S.m(s0), fy + S.m(s1), fx + S.m(L.BOX_W)
        sides.append([(fx, a), (fx, b), (r, b), (r, a)])
    sides += [S.rect_uv("back", lambda co: h - co[0], lambda co: co[2] - L.Z_FOOT), S.patch_uv("dark")]
    side = S.rect_uv("side", lambda co: co[1] + L.BOX_D / 2, lambda co: co[2] - L.Z_FOOT)
    return K.extrude(ring, (L.BOX_W, 0.0, 0.0), sides, side, side,
                     smooth=range(len(pts) - 2))


def post(level):
    """The foot collar and the tube, one solid turned about the pivot."""
    n, fat = SIDES[level], FAT[level]
    foot, rim, neck = [(r * fat, z) for r, z in L.COLLAR]
    rings = [foot, rim, neck] if level == 0 else [foot, neck]
    run, up = (L.SHEET.strips[name][0] for name in ("collar", "tube"))
    gaps = [("collar", 0.0, 0.014, 0.5, True), ("collar", 0.014, run, 0.5, True)][-(len(rings) - 1):]
    B = K.turned((0.0, 0.0), rings + [(neck[0], L.TUBE_TOP)], n,
                 gaps + [("tube", 0.0, up, 0.25, True)], "dark", "metal", phase=0.5)
    for e in B.bm.edges:                   # round about the axis, sharp at the rings
        e.smooth = abs(e.verts[0].co.z - e.verts[1].co.z) > 1e-6
    return B


def parts(level):
    return [post(level), box(level)]


P = YT.Prop(HERE, L, parts, None, pivot=(0.0, 0.0, 0.0))
K = P.kit
# variants.png frames a slender thing: a narrow column keeps its renders small
P.asset.render_variants = functools.partial(P.asset.render_variants, tile_w=300)

if __name__ == "__main__":
    P.asset.main(P.build_all)      # street furniture ships no sidecar
