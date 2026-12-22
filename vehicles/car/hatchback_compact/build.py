# SPDX-License-Identifier: GPL-3.0-or-later

"""hatchback_compact: a generic compact five-door hatchback, all four tiers.

    python3 hatchback_atlas.py export
    blender --background --python build.py

The shape is hatchback_shape.py's data and the artwork hatchback_atlas.py's;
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
import hatchback_shape as S  # noqa: E402
importlib.reload(S)
import hatchback_atlas as A  # noqa: E402
importlib.reload(A)
import car_kit  # noqa: E402
import model_facts  # noqa: E402

# dark red, sRGB 128, 38, 36, as the linear colour the previews multiply by
B = car_kit.Build(S.CAR, HERE, A.VARIANTS, A.DEFAULT_VARIANT,
                  preview_paint=(0.2159, 0.0194, 0.0176))
V = B.V


def facts():
    """No load box. The doors from the shut lines the atlas draws: two a
    side on the door skin, which is the plan box's side, and the tailgate
    between its cut lines at the bumper, on the plan box's rear."""
    s0, s1, s2 = A.DOOR_S
    hl = S.L / 2.0
    gate = A.GATE_X
    return {"cargo": None,
            "doors": model_facts.side_doors("front", s0 - hl, s1 - hl)
            + model_facts.side_doors("rear", s1 - hl, s2 - hl)
            + [model_facts.rear_door(-gate, gate)]}


if __name__ == "__main__":
    B.main(facts)
