# SPDX-License-Identifier: GPL-3.0-or-later

"""Deterministic rebuild of laituri_straight, a plank dock on timber piles.

A 7.0 x 1.2 m walkway of heavy planks laid across three stringers, on four
pairs of round timber piles joined by cross-beams; the end pair rises over the
deck. Dimensions, atlas layout and textures live in laituri_straight_atlas.py
beside this file; the kits are scripts/laituri.py and scripts/yard_timber.py.
From the repository root, textures first (system Python with scipy and Pillow):

    python3 props/shore/laituri_straight/laituri_straight_atlas.py export
    blender --background --python props/shore/laituri_straight/build.py

`-- facts` rewrites the sidecar alone, `-- variants` the sheet alone.

Every part is a closed solid, running a few millimetres into its neighbour.

    LOD0  the planks as one slab, three stringers, four cross-beams, piles
          eight-sided
    LOD1  the outer stringers, the cross-beams, piles five-sided
    LOD2  the stringers one solid under the planks, the two outer cross-beams,
          piles three-sided
    LOD3  one solid whose sides slope in under the planks' ends, stringers
          painted; each pile and the outermost cross-beam four triangles

Pivot: on the shore line at the middle of the root. The dock runs toward +Y;
nothing lies behind y = 0.
"""

import importlib
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import laituri_straight_atlas as L  # noqa: E402
importlib.reload(L)            # an interactive session must not keep a stale layout
import laituri as KIT  # noqa: E402

D = L.D
RING = KIT.rect(-L.HALF, L.HALF, 0.0, L.LENGTH)


def parts(level):
    out = [D.deck(RING, far=(D.lip, 0.03) if level == 3 else None)]
    piles = range(len(D.piles))
    y0, y1 = 0.02, L.LENGTH - 0.04
    if level < 2:
        for x in L.STRINGER_X if level == 0 else L.STRINGER_X[::2]:
            out.append(D.beam((x, y0), (x, y1), (1 if x > 0 else -1, 0, 0)))
    elif level == 2:
        x = L.HALF - D.lip
        out.append(D.tray(KIT.rect(-x, x, y0, y1)))
    z = D.zf - L.FRAME[0] / 2.0 + 0.012
    for y in (L.PILE_Y, L.PILE_Y, L.PILE_Y[2:], L.PILE_Y[3:])[level]:
        y -= L.PILE_R + L.FRAME[1] / 2.0 - 0.008        # bolted to the piles' landward side
        x = L.HALF - 0.005
        out.append(D.sliver(-x, x, y, z) if level == 3 else
                   D.beam((-x, y), (x, y), (0, 1, 0), z=z))
    if level < 2:
        for i in piles:
            rises = D.piles[i][2] > L.Z_DECK
            out.append(D.pile(i, (8, 5)[level], chamfer=0.015 if rises and level == 0 else 0.0))
        return out
    for i in piles:
        # a flat side outward, so the corners stay inside the deck's ends
        phase = 0.5 if D.piles[i][0] > 0 else 0.0
        out.append(D.pile(i, 3, r=0.080, phase=phase) if level == 2
                   else D.spike(i, 0.088, phase=phase))
    return out


P = KIT.prop(HERE, L, D, parts, RING)

if __name__ == "__main__":
    P.main()
