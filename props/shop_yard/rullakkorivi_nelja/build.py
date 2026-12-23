# SPDX-License-Identifier: GPL-3.0-or-later

"""rullakkorivi_nelja: four loaded roll cages side by side.

Everything but which piece this is belongs to scripts/lastauspiha.py: the
atlas, the solids, the geometry of every tier and the layout
checks. Rebuild from the repository root, textures first (system Python with
scipy and Pillow), then the tiers in Blender:

    python3 scripts/lastauspiha.py export props/shop_yard/rullakkorivi_nelja
    blender --background --python props/shop_yard/rullakkorivi_nelja/build.py

`-- facts` rewrites the sidecar alone, `-- variants` the sheet alone.
"""

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "scripts"))
import lastauspiha  # noqa: E402

PIECE = "rullakkorivi_nelja"
P = lastauspiha.piece_prop(HERE, PIECE)

if __name__ == "__main__":
    P.main()
