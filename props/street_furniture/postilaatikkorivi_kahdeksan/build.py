# SPDX-License-Identifier: GPL-3.0-or-later

"""Deterministic rebuild of postilaatikkorivi_kahdeksan, eight mailboxes in a
row on one stand of three posts and two rails.

Dimensions, atlas layout and textures live in postilaatikkorivi_atlas.py
beside this file; the kit is scripts/yard_timber.py. From the repository
root, textures first (system Python with scipy and Pillow):

    python3 props/street_furniture/postilaatikkorivi_kahdeksan/postilaatikkorivi_atlas.py export
    blender --background --python props/street_furniture/postilaatikkorivi_kahdeksan/build.py

Every part is a closed solid, the boxes one extruded section each:

    LOD0  the section with the lid's lip standing over the front, six corners
    LOD1  the lip run into the front as a slope, five corners
    LOD2  the boxes one long solid, the gaps between them painted

Posts and rails stay on every tier.

Pivot: on the ground at the middle of the posts' outline. Front: the lids
and name plates toward -Y. Street furniture: no facts sidecar.
"""

import importlib
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import postilaatikkorivi_atlas as L  # noqa: E402
importlib.reload(L)            # an interactive session must not keep a stale layout
import yard_timber as YT  # noqa: E402

SECTION0 = [(L.Y_BACK, L.Z_FOOT), (L.Y_FRONT, L.Z_FOOT), (L.Y_FRONT, L.Z_LIP),
            (L.Y_LIP, L.Z_LIP), (L.Y_LIP, L.Z_EDGE), (L.Y_BACK, L.Z_TOP)]
SECTION1 = [SECTION0[0], SECTION0[1], (L.Y_FRONT, L.Z_LIP - 0.03), SECTION0[4], SECTION0[5]]


def boxes(section, first, last):
    """Boxes *first* to *last* as one solid of the section *section*."""
    x0, x1 = L.box_x(first), L.box_x(last) + L.BOX_W
    S = L.SHEET
    along = lambda co: co[0] + L.ROW / 2                                 # noqa: E731
    front = S.rect_uv("fronts", along, lambda co: co[2] - L.Z_FOOT)
    lid = S.rect_uv("lids", along, lambda co: math.hypot(co[1] - L.Y_LIP, co[2] - L.Z_EDGE))
    back = S.rect_uv("backs", along, lambda co: co[2] - L.Z_FOOT)
    under = S.patch_uv("under")
    sides = []
    for (y0, z0), (y1, z1) in zip(section, section[1:] + section[:1]):
        if z0 == z1:
            sides.append(under)
        elif y0 == y1 == L.Y_BACK:
            sides.append(back)
        elif (y1, z1) == section[-1]:
            sides.append(lid)
        else:
            sides.append(front)
    ends = [S.rect_uv("side%d" % i, lambda co: co[1] - L.Y_LIP, lambda co: co[2] - L.Z_FOOT)
            for i in (first, last)]
    return K.extrude([(x0, y, z) for y, z in section], (x1 - x0, 0.0, 0.0), sides, *ends)


def parts(level):
    out = [K.board("post", (x, 0, 0), (x, 0, L.POST_Z), (0, -1, 0), end="metal") for x in L.POST_X]
    out += [K.board("rail", (L.POST_X[0], L.RAIL_Y, z), (L.POST_X[2], L.RAIL_Y, z), (0, -1, 0),
                    end="metal", u=0.0) for z in L.RAIL_Z]
    if level == 2:
        return out + [boxes(SECTION1, 0, L.BOXES - 1)]
    return out + [boxes((SECTION0, SECTION1)[level], i, i) for i in range(L.BOXES)]


P = YT.Prop(HERE, L, parts, None, pivot=(0.0, 0.0, 0.0))
K = P.kit

if __name__ == "__main__":
    P.asset.main(P.build_all)      # street furniture ships no sidecar
