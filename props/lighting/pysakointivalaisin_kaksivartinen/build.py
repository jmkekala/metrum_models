# SPDX-License-Identifier: GPL-3.0-or-later

"""pysakointivalaisin_kaksivartinen: a car park light pole with two opposite arms.

Everything but which piece this is belongs to scripts/pysakointivalaisin.py:
the atlas, the geometry of every tier and the layout checks. Rebuild from the
repository root, textures first (system Python with scipy and Pillow), then
the tiers in Blender:

    python3 scripts/pysakointivalaisin.py export props/lighting/pysakointivalaisin_kaksivartinen
    blender --background --python props/lighting/pysakointivalaisin_kaksivartinen/build.py

`-- variants` after it renders the day and night sheet alone. A lamp ships
no facts sidecar.
"""

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "scripts"))
import pysakointivalaisin  # noqa: E402

BUILD, build_all = pysakointivalaisin.piece_asset(HERE, "pysakointivalaisin_kaksivartinen")

if __name__ == "__main__":
    BUILD.main(build_all)
