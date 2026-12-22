# SPDX-License-Identifier: GPL-3.0-or-later

"""sedan_compact: a generic compact four-door saloon, all four tiers.

    python3 sedan_atlas.py export
    blender --background --python build.py

The shape is sedan_shape.py's data and the artwork sedan_atlas.py's;
the tiers, the UVs and the build are scripts/car_kit.py's: its Build turns
the face lists into vehicle_build pieces (the body shell conformed, its
wheel arches cut by exact booleans whose cutter faces become the dark
liners, creases marked sharp; the mirrors and the other extras as their own
closed solids; the wheels as parts with their origins at the wheel centres).
"""

import importlib
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import sedan_shape as S  # noqa: E402
importlib.reload(S)
import sedan_atlas as A  # noqa: E402
importlib.reload(A)
import car_kit  # noqa: E402
import model_facts  # noqa: E402

# silver, sRGB 168, 171, 174, as the linear colour the previews multiply by
B = car_kit.Build(S.CAR, HERE, A.VARIANTS, A.DEFAULT_VARIANT,
                  preview_paint=(0.3916, 0.4073, 0.4233))
V = B.V


def facts():
    """No load box. The doors from the shut lines the atlas draws: two a
    side on the door skin, which is the plan box's side, and the boot lid
    between its cut lines at the bumper, on the plan box's rear."""
    s0, s1, s2 = A.DOOR_S
    hl = S.L / 2.0
    lid = A.LID_X
    return {"cargo": None,
            "doors": model_facts.side_doors("front", s0 - hl, s1 - hl)
            + model_facts.side_doors("rear", s1 - hl, s2 - hl)
            + [model_facts.rear_door(-lid, lid)]}


if __name__ == "__main__":
    B.main(facts)
