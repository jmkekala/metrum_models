# SPDX-License-Identifier: GPL-3.0-or-later

"""kivijalka_tiili_garage: the optional garage door in its cast surround, over its base of the facing brick
plinth storey kit (kivijalka_tiili).

Everything but which piece this is belongs to scripts/plinth_kit.py: the
kit's shared atlas, the solid, the checks and the facts. Rebuild from the
repository root, textures first (system Python with scipy and Pillow), then
the tier in Blender:

    python3 scripts/plinth_kit.py export props/plinth/kivijalka_tiili_*
    blender --background --python props/plinth/kivijalka_tiili_garage/build.py

or, to rewrite only the facts sidecar against the files in export/:

    blender --background --python props/plinth/kivijalka_tiili_garage/build.py -- facts
"""

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "scripts"))
import plinth_kit  # noqa: E402

ASSET = "kivijalka_tiili_garage"
BUILD, build_all, facts = plinth_kit.piece_asset(ASSET, HERE)

if __name__ == "__main__":
    BUILD.main(build_all, facts)
