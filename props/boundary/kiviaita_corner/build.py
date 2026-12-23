# SPDX-License-Identifier: GPL-3.0-or-later

"""kiviaita_corner: the squared granite block pier that closes a corner,
a T or a free end of the dry-stone churchyard wall.

Everything but which piece this is belongs to scripts/kiviaita.py: the
shared atlas, the joint rule, the geometry of every tier, the layout checks
and the facts. Rebuild from the repository root, textures first (system
Python with scipy and Pillow), then the tiers in Blender:

    python3 scripts/kiviaita.py export props/boundary/kiviaita_corner
    blender --background --python props/boundary/kiviaita_corner/build.py

or, to rewrite only the facts sidecar against the files in export/:

    blender --background --python props/boundary/kiviaita_corner/build.py -- facts
"""

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "scripts"))
import kiviaita  # noqa: E402

ASSET = "kiviaita_corner"
PIECE = kiviaita.Corner()
BUILD, build_all, facts = kiviaita.piece_asset(ASSET, HERE, PIECE)

if __name__ == "__main__":
    BUILD.main(build_all, facts)
