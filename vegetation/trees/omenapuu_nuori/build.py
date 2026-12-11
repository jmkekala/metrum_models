# SPDX-License-Identifier: GPL-3.0-or-later

"""omenapuu_nuori: a younger, tidier yard apple tree of a 1970s-80s
planting: a 0.9 m trunk about 17 cm across, a visible central leader and
four regular scaffold limbs, a rounder, denser crown not yet spread wide,
red-striped fruit.

Everything but this tree's shape belongs to scripts/omenapuu.py: the two
atlases, the shape grammar, the tiers and the wind data. Rebuild from the
repository root, textures first (system Python with scipy and Pillow), then
the tiers in Blender:

    python3 scripts/omenapuu.py export vegetation/trees/omenapuu_*
    blender --background --python vegetation/trees/omenapuu_nuori/build.py

or, to rewrite only the facts sidecar against the files in export/:

    blender --background --python vegetation/trees/omenapuu_nuori/build.py -- facts

Build frame: metres, Z up, the pivot on the ground at the trunk's base
centre; no front (the consumer yaws it). Limb azimuths in degrees from +X,
angles from the vertical.
"""

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "scripts"))
import omenapuu  # noqa: E402

ASSET = "omenapuu_nuori"
SHAPE = dict(
    seed=19, height=3.5, width=3.8, gnarl=4.5,
    trunk=dict(length=0.9, lean=2.0, lean_az=60.0, bend=1.5,
               r_low=0.085, r_top=0.074, flare=0.045),
    # the crown's envelope: centre height, radii (x, y, above and below the
    # centre), the lowest direction, the clump sites, the share left out
    crown=dict(z=2.0, rx=1.6, ry=1.55, rz_up=1.5, rz_down=1.6, uz_min=-0.45, base=1.55,
               sites=210, gap=0.04, depth=(0.74, 0.97)),
    limbs=[
        # the central leader
        dict(at=1.0, az=80.0, angle=4.0, angle1=12.0, r=0.060, reach=0.90, power=1.0),
        dict(at=0.82, az=10.0, angle=44.0, angle1=64.0, r=0.050, reach=0.92),
        dict(at=0.88, az=100.0, angle=47.0, angle1=66.0, r=0.046, reach=0.92),
        dict(at=0.94, az=190.0, angle=42.0, angle1=62.0, r=0.050, reach=0.92),
        dict(at=1.0, az=280.0, angle=48.0, angle1=68.0, r=0.044, reach=0.92),
    ],
    lateral=dict(per=2.4, r=0.030, droop=0.6),
    sprouts=1, cards=(5, 8),
    # five limbs to the fork leave LOD2 room for 30 cluster cards, not 35
    lod2_cards=30,
    # the dense young crown against the far cells: narrower far cards from
    # the side, the crown-from-above card the whole plan box
    far_scale=0.9, far_top=1.0,
    apples=dict(count=26, cultivar="red"),
)
# the far-view cell, its trunk's place across it, the first card's yaw,
# the crown-from-above card's height as a share of the tree's
FAR = ("far_dome", 0.5, 45.0, 0.64)

BUILD, build_all, TREE = omenapuu.member_asset(HERE, ASSET, SHAPE, FAR)

if __name__ == "__main__":
    BUILD.main(build_all)
