# SPDX-License-Identifier: GPL-3.0-or-later

"""Deterministic rebuild of laituri_t_head, a T-shaped dock on steel pipes.

A 1.2 m walkway out to a 3.0 x 2.2 m head: deck boards on a framed underside,
the head on four galvanised pipes with dark caps, the walkway hung between it
and the shore, and a steel bathing ladder on the lake edge. Dimensions, atlas
layout and textures live in laituri_t_head_atlas.py beside this file; the kits
are scripts/laituri.py and scripts/yard_timber.py. From the repository root,
textures first (system Python with scipy and Pillow):

    python3 props/shore/laituri_t_head/laituri_t_head_atlas.py export
    blender --background --python props/shore/laituri_t_head/build.py

`-- facts` rewrites the sidecar alone, `-- variants` the sheet alone.

Every part is a closed solid, running a few millimetres into its neighbour;
the walkway and the head stand an open joint apart.

    LOD0  both decks' boards as slabs over framed timbers, pipes
          eight-sided, the ladder's hoops and five steps
    LOD1  each frame one solid, pipes five-sided, the hoops three-sided,
          four steps
    LOD2  pipes three-sided, the hoops square, no steps
    LOD3  each deck one solid with its frame painted; each pipe and each
          ladder rail four triangles

Pivot: on the shore line at the middle of the root. The dock runs toward +Y;
nothing lies behind y = 0.
"""

import importlib
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import laituri_t_head_atlas as L  # noqa: E402
importlib.reload(L)            # an interactive session must not keep a stale layout
import laituri as KIT  # noqa: E402

D = L.D
DECKS = ((-L.WALK, L.WALK, 0.0, L.Y_HEAD - L.JOINT), (-L.HEAD, L.HEAD, L.Y_HEAD, L.LENGTH))


def ladder(level):
    d = L.RAIL_D
    at = (L.LADDER_X, L.LENGTH, 1, L.LADDER_W)
    top, z0 = L.Z_DECK + L.HOOP, L.LADDER_FOOT
    if level == 3:
        return D.rail_spikes(*at, d, z0, top, r=L.RAIL_R)
    foot = (-0.24, L.Z_DECK - 0.006)
    if level == 0:
        r = 0.09
        path = [foot, (-0.24, top - r), (-0.24 + 0.3 * r, top - 0.3 * r), (-0.24 + r, top),
                (d - r, top), (d - 0.3 * r, top - 0.3 * r), (d, top - r), (d, z0)]
        return D.ladder(*at, path, L.TREADS, n=6, r=L.RAIL_R)
    path = [foot, (-0.24, top - 0.07), (-0.17, top), (d - 0.07, top), (d, top - 0.07), (d, z0)]
    if level == 2:
        path = [foot, (-0.20, top), (d - 0.02, top), (d, z0)]
    # three-sided bars, a flat side outward on the treads' outer plane
    return D.ladder(*at, path, L.TREADS[:4] if level == 1 else (), n=3, r=L.RAIL_R)


def parts(level):
    out = []
    for deck, joists in zip(DECKS, ((0.0,), (-0.55, 0.55))):
        ring = KIT.rect(*deck)
        x0, x1, y0, y1 = deck
        out.append(D.deck(ring, far=(L.LIP, L.LIP) if level == 3 else None))
        if level == 0:
            out += D.framing(*deck, joists)
        elif level < 3:
            i = L.LIP
            out.append(D.tray(KIT.rect(x0 + i, x1 - i, y0 + i, y1 - i)))
    for i in range(len(D.piles)):
        phase = 0.5 if D.piles[i][0] > 0 else 0.0       # a flat side outward
        out.append(D.pile(i, 8, chamfer=0.012) if level == 0 else
                   D.pile(i, 5) if level == 1 else
                   D.pile(i, 3, r=0.062, phase=phase) if level == 2 else
                   D.spike(i, 0.068, phase=phase))
    return out + ladder(level)


FOOTPRINT = [(-L.WALK, 0.0), (L.WALK, 0.0), (L.WALK, L.Y_HEAD), (L.HEAD, L.Y_HEAD),
             (L.HEAD, L.LENGTH), (-L.HEAD, L.LENGTH), (-L.HEAD, L.Y_HEAD), (-L.WALK, L.Y_HEAD)]
P = KIT.prop(HERE, L, D, parts, FOOTPRINT)

if __name__ == "__main__":
    P.main()
