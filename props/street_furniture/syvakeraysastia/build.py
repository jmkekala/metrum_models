# SPDX-License-Identifier: GPL-3.0-or-later

"""syvakeraysastia: one deep waste container.

Everything but which piece this is belongs to scripts/syvakerays.py: the
atlas, the containers' solids, every tier and the layout checks. Rebuild from
the repository root, textures first (system Python with scipy and Pillow),
then the tiers in Blender:

    python3 scripts/syvakerays.py export
    blender --background --python props/street_furniture/syvakeraysastia/build.py

Street furniture: no facts sidecar.
"""

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "scripts"))
import syvakerays  # noqa: E402

P = syvakerays.piece_asset(HERE, "syvakeraysastia")

if __name__ == "__main__":
    P.asset.main(P.build_all)
