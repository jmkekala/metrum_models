# SPDX-License-Identifier: GPL-3.0-or-later

"""kiviaita_run_0_7m: the 0.70 m filler of the low dry-stone
granite churchyard wall, which makes an open gate up to a 5.00 m cell; the
start of the atlas's first window.

Everything but which piece this is belongs to scripts/kiviaita.py: the
shared atlas, the joint rule, the geometry of every tier, the layout checks
and the facts. Rebuild from the repository root, textures first (system
Python with scipy and Pillow), then the tiers in Blender:

    python3 scripts/kiviaita.py export props/boundary/kiviaita_run_0_7m
    blender --background --python props/boundary/kiviaita_run_0_7m/build.py

or, to rewrite only the facts sidecar against the files in export/:

    blender --background --python props/boundary/kiviaita_run_0_7m/build.py -- facts
"""

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "scripts"))
import kiviaita  # noqa: E402

ASSET = "kiviaita_run_0_7m"
PIECE = kiviaita.Filler(0.70, window=0)
BUILD, build_all, facts = kiviaita.piece_asset(ASSET, HERE, PIECE)

if __name__ == "__main__":
    BUILD.main(build_all, facts)
