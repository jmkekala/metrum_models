# SPDX-License-Identifier: GPL-3.0-or-later

"""Deterministic rebuild of merikontti_pino_kaksi, all four LOD tiers.

    blender --background source.blend --python build.py

builds, exports, renders preview.png and variants.png, and writes the facts
sidecar; `-- facts` and `-- variants` after it do one thing alone. Bake the
textures first (python3 scripts/merikontti.py export): the UVs index into the
atlas, and the renders read it.

Two 20-foot freight containers, one on the other; scripts/merikontti.py has
their measures, their solids and the atlas shared with merikontti_yksi.
"""

import importlib
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "scripts"))
import merikontti  # noqa: E402
importlib.reload(merikontti)    # an interactive session must not keep a stale layout

A = merikontti.piece_asset(HERE, "merikontti_pino_kaksi")

if __name__ == "__main__":
    A.main()
