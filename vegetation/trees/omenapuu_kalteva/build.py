# SPDX-License-Identifier: GPL-3.0-or-later

"""omenapuu_kalteva: an old yard apple tree whose trunk leans about 15
degrees and forks at 0.8 m; one main limb was sawn off long ago and left
as a stub, so the crown is lopsided and gappier, drawn out over the lean,
and the cut has thrown more water sprouts. Pale Valkea kuulas-type fruit.

Everything but this tree's shape belongs to scripts/omenapuu.py: the two
atlases, the shape grammar, the tiers and the wind data. Rebuild from the
repository root, textures first (system Python with scipy and Pillow), then
the tiers in Blender:

    python3 scripts/omenapuu.py export vegetation/trees/omenapuu_*
    blender --background --python vegetation/trees/omenapuu_kalteva/build.py

or, to rewrite only the facts sidecar against the files in export/:

    blender --background --python vegetation/trees/omenapuu_kalteva/build.py -- facts

Build frame: metres, Z up, the pivot on the ground at the trunk's base
centre; no front (the consumer yaws it). Limb azimuths in degrees from +X,
angles from the vertical.
"""

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "scripts"))
import omenapuu  # noqa: E402

ASSET = "omenapuu_kalteva"
LEAN_AZ = 235.0
SHAPE = dict(
    seed=73, height=4.0, width=5.0, gnarl=8.0,
    trunk=dict(length=0.8, lean=15.0, lean_az=LEAN_AZ, bend=5.0,
               r_low=0.140, r_top=0.128, flare=0.070),
    # the crown's envelope: centre height, radii (x, y, above and below the
    # centre), drawn out over the lean (offset, lop), the lowest direction,
    # the clump sites, the share left out
    crown=dict(z=2.2, rx=2.0, ry=2.0, rz_up=1.4, rz_down=1.8, uz_min=-0.6, base=1.5,
               offset=(-0.46, -0.66), lop=(0.40, LEAN_AZ),
               sites=165, gap=0.22, depth=(0.70, 0.97)),
    limbs=[
        dict(at=1.0, az=LEAN_AZ, angle=34.0, angle1=70.0, r=0.094, reach=0.92),
        dict(at=1.0, az=55.0, angle=46.0, angle1=78.0, r=0.086, reach=1.0),
        dict(at=0.9, az=145.0, angle=56.0, angle1=84.0, r=0.062, reach=1.0),
        # the old saw cut: a short stub toward the lost side
        dict(at=0.85, az=330.0, angle=48.0, r=0.078, stub=True, length=0.32),
    ],
    lateral=dict(per=3.5, r=0.040, droop=1.0),
    sprouts=7, cards=(5, 8),
    apples=dict(count=26, cultivar="pale"),
)
# the far-view cell, centred (0.5) on the crown's centre, where the far
# cards stand ("crown"): far_lean's trunk would split into three leaning
# ones across the crossed cards, so the dome's one vertical trunk stands
# under the crown, and the tier's opaque trunk keeps the lean at the pivot;
# the first card's yaw; the crown-from-above card's height as a share of
# the tree's
FAR = ("far_dome", 0.5, LEAN_AZ, 0.62, "crown")

BUILD, build_all, TREE = omenapuu.member_asset(HERE, ASSET, SHAPE, FAR)

if __name__ == "__main__":
    BUILD.main(build_all)
