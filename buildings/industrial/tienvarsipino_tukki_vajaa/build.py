# SPDX-License-Identifier: GPL-3.0-or-later

"""Deterministic rebuild of tienvarsipino_tukki_vajaa, all four LOD tiers.

    blender --background source.blend --python build.py

builds, exports, renders preview.png and writes the facts sidecar; `-- facts`
after it writes the sidecar alone. Bake the textures first (python3
facade_atlas.py export): the UVs index into the atlas, and the renders read
it.

A roadside stack of saw logs on two bearer logs, without posts:
the same stack with less than half of its logs left.
facade_atlas.py names the size; scripts/tienvarsipino.py lays the logs and
builds the four tiers from them.
"""

import importlib
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "scripts"))
import tienvarsipino  # noqa: E402
importlib.reload(tienvarsipino)     # an interactive session must not keep a stale layout
import facade_atlas  # noqa: E402  (the logs shared with the atlas)
importlib.reload(facade_atlas)

KIT = tienvarsipino.Kit(facade_atlas.STACK, HERE)
BUILD, build_all, facts = KIT.asset, KIT.build_all, KIT.facts

if __name__ == "__main__":
    BUILD.main(build_all, facts)
