# SPDX-License-Identifier: GPL-3.0-or-later

"""hautarivi_1: a row of five mixed graves: low black, old upright, low grey, red
and split dark granite.

Everything but which piece this is belongs to scripts/hautakivet.py: the
atlas, the stones and plantings, the geometry of every tier, the layout
checks and the facts. Rebuild from the repository root, textures first
(system Python with scipy and Pillow), then the tiers in Blender:

    python3 scripts/hautakivet.py export props/cemetery/hautarivi_1
    blender --background --python props/cemetery/hautarivi_1/build.py

or, to rewrite only the facts sidecar against the files in export/:

    blender --background --python props/cemetery/hautarivi_1/build.py -- facts
"""

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "scripts"))
import hautakivet  # noqa: E402

PIECE = "hautarivi_1"
BUILD, build_all, facts = hautakivet.piece_asset(HERE, PIECE)

if __name__ == "__main__":
    BUILD.main(build_all, facts)
