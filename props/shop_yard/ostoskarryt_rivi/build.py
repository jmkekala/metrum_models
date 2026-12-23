# SPDX-License-Identifier: GPL-3.0-or-later

"""ostoskarryt_rivi: six shopping trolleys nested in a loose row.

Everything but which piece this is belongs to scripts/ostoskarryt.py: the
atlas, the trolleys' solids, the geometry of every tier and the layout
checks. Rebuild from the repository root, textures first (system Python with
scipy and Pillow), then the tiers in Blender:

    python3 scripts/ostoskarryt.py export props/shop_yard/ostoskarryt_rivi
    blender --background --python props/shop_yard/ostoskarryt_rivi/build.py

`-- facts` rewrites the sidecar alone, `-- variants` the sheet alone.
"""

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "scripts"))
import ostoskarryt  # noqa: E402

PIECE = "ostoskarryt_rivi"
P = ostoskarryt.piece_prop(HERE, PIECE)

if __name__ == "__main__":
    P.main()
