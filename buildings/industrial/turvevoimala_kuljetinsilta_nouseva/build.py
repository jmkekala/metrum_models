# SPDX-License-Identifier: GPL-3.0-or-later

"""turvevoimala_kuljetinsilta_nouseva: the sloping conveyor gallery of a peat plant's
fuel side, 30 m in plan and rising 8.6 m to +X.

Everything but which piece this is belongs to scripts/turve_silta.py: the
textures, the docking numbers, the geometry of every tier, the layout checks
and the facts. Rebuild from the repository root, textures first (system Python
with scipy and Pillow; one run writes both galleries' sets), then the tiers:

    python3 scripts/turve_silta.py export
    blender --background --python buildings/industrial/turvevoimala_kuljetinsilta_nouseva/build.py

`-- facts` or `-- variants` after it does one thing alone.
"""

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "scripts"))
import turve_silta  # noqa: E402

BUILD, build_all, facts = turve_silta.piece_asset(HERE, "nouseva")

if __name__ == "__main__":
    BUILD.main(build_all, facts)
