# SPDX-License-Identifier: GPL-3.0-or-later

"""lauta_aita_panel_half: a half bay of the board fence, 1.00 m
between its joint axes, no post.

Everything but which piece this is belongs to scripts/lauta_aita.py: the
atlas, the joint rule, the geometry of every tier, the layout checks and
the facts. Rebuild from the repository root, textures first (system Python
with scipy and Pillow), then the tiers in Blender:

    python3 scripts/lauta_aita.py export props/boundary/lauta_aita_panel_half
    blender --background --python props/boundary/lauta_aita_panel_half/build.py

or, to rewrite only the facts sidecar against the files in export/:

    blender --background --python props/boundary/lauta_aita_panel_half/build.py -- facts
"""

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "scripts"))
import lauta_aita  # noqa: E402

ROLE = "panel_half"
BUILD, build_all, facts = lauta_aita.piece_asset(HERE, ROLE)

if __name__ == "__main__":
    BUILD.main(build_all, facts)
