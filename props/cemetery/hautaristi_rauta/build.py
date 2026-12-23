# SPDX-License-Identifier: GPL-3.0-or-later

"""hautaristi_rauta: one grave with a wrought iron cross on a granite block.

Everything but which piece this is belongs to scripts/hautakivet.py: the
atlas, the stones and plantings, the geometry of every tier, the layout
checks and the facts. Rebuild from the repository root, textures first
(system Python with scipy and Pillow), then the tiers in Blender:

    python3 scripts/hautakivet.py export props/cemetery/hautaristi_rauta
    blender --background --python props/cemetery/hautaristi_rauta/build.py

or, to rewrite only the facts sidecar against the files in export/:

    blender --background --python props/cemetery/hautaristi_rauta/build.py -- facts
"""

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "scripts"))
import hautakivet  # noqa: E402

PIECE = "hautaristi_rauta"
BUILD, build_all, facts = hautakivet.piece_asset(HERE, PIECE)

if __name__ == "__main__":
    BUILD.main(build_all, facts)
