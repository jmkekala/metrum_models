# SPDX-License-Identifier: GPL-3.0-or-later

"""The logs of tukkipino_teraspylvaat, and its albedo, ORM and normal atlas.

    python3 facade_atlas.py export      # bakes the textures into export/
    python3 facade_atlas.py             # checks the layout

STACK is what build.py and the atlas share: which logs lie where, how thick
and in what bark. The frame, the sheet's layout and the painting are
scripts/log_stack.py's. Saw timber: spruce and pine, 0.18-0.35 m thick, the
logs the mesh models 0.18-0.24 m.
"""

import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "scripts"))
import log_stack  # noqa: E402


def _wave(a, b, c, shift):
    """Two low waves with a dip left of the middle."""
    return lambda x: 3.44 + 0.09 * np.sin(0.9 * x + a) + 0.05 * np.sin(2.3 * x + b) + shift \
        - c * np.exp(-((x + 1.2) / 1.0) ** 2)


STACK = log_stack.Stack(
    "tukkipino_teraspylvaat", "saw_logs",
    radii=(0.090, 0.175), small=0.90, seed=3,
    barks=("spruce", "pine", "spruce", "pine", "butt", "spruce", "pine", "spruce", "butt"),
    grade={},
    row=((0.104, 0.016), (0.090, 0.012)),
    crest=(_wave(0.6, 1.0, 0.10, 0.0), _wave(0.9, 2.0, 0.06, 0.02)),
    over=(0.092, 0.010, 0.008),
    second=((5, 17, 41), (30, 50, 42)),             # a mound each side of the dip
    third=((1, 4, 13, 51), (0, 3, 6, 57)),
    proud=(46, (0.092, 0.026), 0.42),
    lean=(0.092, 0.028),
    seeds={"row": 31, "ends": (71, 83), "lean": (91, 97), "bark": 17})

if __name__ == "__main__":
    STACK.run(HERE)
