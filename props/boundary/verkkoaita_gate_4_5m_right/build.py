# SPDX-License-Identifier: GPL-3.0-or-later

"""verkkoaita_gate_4_5m_right: the chain-link fence's cantilever sliding gate for a 4.50 m
clear opening, parked open; it stands on the opening's +X edge, its leaf
slid back toward +X along the yard side of the fence line.

Everything but which piece this is belongs to scripts/verkkoaita.py: the
textures, the joint rule, the geometry of every tier, the layout checks
and the facts. Rebuild from the repository root, textures first (system
Python with scipy and Pillow), then the tiers in Blender:

    python3 scripts/verkkoaita.py export props/boundary/verkkoaita_gate_4_5m_right
    blender --background --python props/boundary/verkkoaita_gate_4_5m_right/build.py

or, to rewrite only the facts sidecar against the files in export/:

    blender --background --python props/boundary/verkkoaita_gate_4_5m_right/build.py -- facts
"""

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "scripts"))
import verkkoaita  # noqa: E402

ROLE = "gate_4_5m_right"
BUILD, build_all, facts = verkkoaita.piece_asset(HERE, ROLE)

if __name__ == "__main__":
    BUILD.main(build_all, facts)
