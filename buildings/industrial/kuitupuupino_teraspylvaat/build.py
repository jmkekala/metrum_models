# SPDX-License-Identifier: GPL-3.0-or-later

"""Deterministic rebuild of kuitupuupino_teraspylvaat, all four LOD tiers.

    blender --background source.blend --python build.py

builds, exports, renders preview.png and writes the facts sidecar; `-- facts`
after it writes the sidecar alone. Bake the textures first (python3
facade_atlas.py export): the UVs index into the atlas, and the renders read
it.

A load of pulpwood lying front to rear between three steel posts at each end,
on three low bearers: a mill's log pile. facade_atlas.py names the logs;
scripts/log_stack.py builds the frame, the load and the four tiers from them.
"""

import importlib
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "scripts"))
import log_stack  # noqa: E402
importlib.reload(log_stack)     # an interactive session must not keep a stale layout
import facade_atlas  # noqa: E402  (the logs shared with the atlas)
importlib.reload(facade_atlas)

KIT = log_stack.Kit(facade_atlas.STACK, HERE)
BUILD, build_all, facts = KIT.asset, KIT.build_all, KIT.facts

if __name__ == "__main__":
    BUILD.main(build_all, facts)
