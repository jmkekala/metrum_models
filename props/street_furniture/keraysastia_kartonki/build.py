# SPDX-License-Identifier: GPL-3.0-or-later

"""keraysastia_kartonki: a collection container for cardboard, two wide slots.

Everything but which piece this is belongs to scripts/kierratyspiste.py: the
atlas, the containers' solids, the geometry of every tier and the layout
checks. Rebuild from the repository root, textures first (system Python with
scipy and Pillow), then the tiers in Blender:

    python3 scripts/kierratyspiste.py export props/street_furniture/keraysastia_kartonki
    blender --background --python props/street_furniture/keraysastia_kartonki/build.py

Street furniture: no facts sidecar.
"""

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "scripts"))
import kierratyspiste  # noqa: E402

PIECE = "keraysastia_kartonki"
BUILD, build_all = kierratyspiste.piece_asset(HERE, PIECE)

if __name__ == "__main__":
    BUILD.main(build_all)
