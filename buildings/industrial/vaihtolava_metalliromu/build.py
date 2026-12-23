# SPDX-License-Identifier: GPL-3.0-or-later

"""Deterministic rebuild of vaihtolava_metalliromu, all four LOD tiers.

    blender --background source.blend --python build.py

builds, exports, renders preview.png and variants.png, and writes the facts
sidecar; `-- facts` and `-- variants` after it do one thing alone. Bake the
textures first (python3 scripts/vaihtolava.py export): the UVs index into the
atlas, and the renders read it.

A hook-lift skip full of scrap metal; scripts/vaihtolava.py has its measures,
its solids and the atlas it shares with vaihtolava_sekajate.
"""

import importlib
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "scripts"))
import vaihtolava  # noqa: E402
importlib.reload(vaihtolava)    # an interactive session must not keep a stale layout

A = vaihtolava.piece_asset(HERE, "vaihtolava_metalliromu")

if __name__ == "__main__":
    A.main()
