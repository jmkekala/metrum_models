# SPDX-License-Identifier: GPL-3.0-or-later

"""kiviaita_run_5m: a 5 m run of the low dry-stone granite
churchyard wall, the atlas's third window.

Everything but which piece this is belongs to scripts/kiviaita.py: the
shared atlas, the joint rule, the geometry of every tier, the layout checks
and the facts. Rebuild from the repository root, textures first (system
Python with scipy and Pillow), then the tiers in Blender:

    python3 scripts/kiviaita.py export props/boundary/kiviaita_run_5m
    blender --background --python props/boundary/kiviaita_run_5m/build.py

or, to rewrite only the facts sidecar against the files in export/:

    blender --background --python props/boundary/kiviaita_run_5m/build.py -- facts
"""

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "scripts"))
import kiviaita  # noqa: E402

ASSET = "kiviaita_run_5m"
PIECE = kiviaita.Run(5.0, windows=(2,))
BUILD, build_all, facts = kiviaita.piece_asset(ASSET, HERE, PIECE)

if __name__ == "__main__":
    BUILD.main(build_all, facts)
