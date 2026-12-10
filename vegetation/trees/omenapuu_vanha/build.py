# SPDX-License-Identifier: GPL-3.0-or-later

"""omenapuu_vanha: a broad old Finnish yard apple tree, about sixty years
old on seedling rootstock, kept roughly pruned: a 1.0 m trunk forking into
four main limbs, no leader, a domed crown wider than tall whose outer
limbs arch down under the fruit, a few water sprouts. The family's default
member.

Everything but this tree's shape belongs to scripts/omenapuu.py: the two
atlases, the shape grammar, the tiers and the wind data. Rebuild from the
repository root, textures first (system Python with scipy and Pillow), then
the tiers in Blender:

    python3 scripts/omenapuu.py export vegetation/trees/omenapuu_*
    blender --background --python vegetation/trees/omenapuu_vanha/build.py

or, to rewrite only the facts sidecar against the files in export/:

    blender --background --python vegetation/trees/omenapuu_vanha/build.py -- facts

Build frame: metres, Z up, the pivot on the ground at the trunk's base
centre; no front (the consumer yaws it). Limb azimuths in degrees from +X,
angles from the vertical.
"""

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "scripts"))
import omenapuu  # noqa: E402

ASSET = "omenapuu_vanha"
SHAPE = dict(
    seed=41, height=4.3, width=5.0, gnarl=7.0,
    trunk=dict(length=1.0, lean=4.0, lean_az=200.0, bend=4.0,
               r_low=0.150, r_top=0.140, flare=0.075),
    # the crown's envelope: centre height, radii (x, y, above and below the
    # centre), the lowest direction, the clump sites, the share left out
    crown=dict(z=2.5, rx=2.1, ry=2.1, rz_up=1.5, rz_down=1.6, uz_min=-0.55, base=1.75,
               sites=125, gap=0.08, depth=(0.72, 0.97)),
    limbs=[
        dict(at=0.95, az=20.0, angle=44.0, angle1=72.0, r=0.092),
        dict(at=1.0, az=112.0, angle=54.0, angle1=80.0, r=0.084),
        dict(at=0.9, az=205.0, angle=40.0, angle1=68.0, r=0.096),
        dict(at=1.0, az=292.0, angle=58.0, angle1=82.0, r=0.070),
    ],
    lateral=dict(per=2.8, r=0.042, droop=0.9),
    sprouts=4, cards=(5, 8),
    apples=dict(count=32, cultivar="red"),
)
# the far-view cell, its trunk's place across it, the first card's yaw,
# the crown-from-above card's height as a share of the tree's
FAR = ("far_dome", 0.5, 20.0, 0.62)

BUILD, build_all, TREE = omenapuu.member_asset(HERE, ASSET, SHAPE, FAR)

if __name__ == "__main__":
    BUILD.main(build_all)
