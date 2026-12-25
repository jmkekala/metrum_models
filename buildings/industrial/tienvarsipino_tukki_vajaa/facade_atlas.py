# SPDX-License-Identifier: GPL-3.0-or-later

"""The logs of tienvarsipino_tukki_vajaa, and its albedo, ORM and normal atlas.

    python3 facade_atlas.py export      # bakes the textures into export/
    python3 facade_atlas.py             # checks the layout

STACK is what build.py and the atlas share: the same stack with less than half of its logs left.
scripts/tienvarsipino.py lays the logs, the sheet and the painting, which the
full and the low stack have in common.
"""

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "scripts"))
import tienvarsipino  # noqa: E402

STACK = tienvarsipino.Stack("tienvarsipino_tukki_vajaa", "low")

if __name__ == "__main__":
    STACK.run(HERE)
