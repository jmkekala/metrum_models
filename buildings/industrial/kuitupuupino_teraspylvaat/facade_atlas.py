# SPDX-License-Identifier: GPL-3.0-or-later

"""The logs of kuitupuupino_teraspylvaat, and its albedo, ORM and normal atlas.

    python3 facade_atlas.py export      # bakes the textures into export/
    python3 facade_atlas.py             # checks the layout

STACK is what build.py and the atlas share: which logs lie where, how thick
and in what bark. The frame, the sheet's layout and the painting are
scripts/log_stack.py's. Pulp timber: spruce, pine and birch, 0.10-0.20 m
thick, in the mesh as in the picture.
"""

import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "scripts"))
import log_stack  # noqa: E402


def _crown(peak, a, shift):
    """One long crown right of the middle, falling away to the left."""
    return lambda x: 3.34 + 0.24 * np.exp(-((x - peak) / 3.4) ** 2) + shift \
        + 0.035 * np.sin(1.7 * x + a) + 0.02 * np.sin(3.9 * x + 2.0 * a)


STACK = log_stack.Stack(
    "kuitupuupino_teraspylvaat", "pulpwood",
    radii=(0.050, 0.100), small=1.0, even=True, seed=8,
    barks=("spruce", "birch", "pine", "spruce", "birch", "pine", "spruce", "birch", "spruce"),
    grade={"end": (206, 178, 134), "heart": (184, 146, 104)},
    row=((0.078, 0.020), (0.054, 0.020)),
    crest=(_crown(2.0, 0.4, 0.0), _crown(1.4, 1.9, 0.02)),
    over=(0.056, 0.022, 0.018),
    second=((27, 62, 61), (3, 9, 62)),              # the crown's, and a few at the left
    third=((0, 6, 20, 67),),
    proud=(42, (0.056, 0.040), 0.40),
    lean=(0.055, 0.040),
    seeds={"row": 131, "ends": (171, 183), "lean": (191, 197), "bark": 3008},
    end_sides=(6, 5), top_shade=0.87)

if __name__ == "__main__":
    STACK.run(HERE)
