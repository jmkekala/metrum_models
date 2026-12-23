# SPDX-License-Identifier: GPL-3.0-or-later

"""ruumisauto: a generic long estate hearse, all four tiers.

    python3 ruumisauto_atlas.py export
    blender --background --python build.py

The shape is ruumisauto_shape.py's data and the artwork ruumisauto_atlas.py's;
the tiers, the UVs and the build are scripts/car_kit.py's: its Build turns
the face lists into vehicle_build pieces (the body shell conformed, its
wheel arches cut by exact booleans whose cutter faces become the dark
liners, creases marked sharp; the mirrors and the aerial's fin as their own
closed solids; the wheels as parts with their origins at the wheel centres).
"""

import importlib
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import ruumisauto_shape as S  # noqa: E402
importlib.reload(S)
import ruumisauto_atlas as A  # noqa: E402
importlib.reload(A)
import car_kit  # noqa: E402
import model_facts  # noqa: E402

# near black, sRGB 30, 30, 32, as the linear colour the previews multiply by
B = car_kit.Build(S.CAR, HERE, A.VARIANTS, A.DEFAULT_VARIANT,
                  preview_paint=(0.0130, 0.0130, 0.0144))
V = B.V

# the load space behind the front seats: from the broad pillar to the
# hatch, between the side trims, from the deck to under the roof lining
CARGO_S = (2.95, 5.55)
CARGO_HW = 0.74
CARGO_Z = (0.66, 1.68)


def facts():
    """Class van: the load space, its door the hatch. The doors from the
    shut lines the atlas draws: one front door a side on the door skin,
    which is the plan box's side, and the lifting hatch between its shut
    lines, on the plan box's rear."""
    s0, s1 = A.DOOR_S
    hl = S.L / 2.0
    gate = A.HATCH_X
    return {"cargo": model_facts.cargo_box((-CARGO_HW, CARGO_S[0] - hl, CARGO_Z[0]),
                                           (CARGO_HW, CARGO_S[1] - hl, CARGO_Z[1]),
                                           door="rear"),
            "doors": model_facts.side_doors("front", s0 - hl, s1 - hl)
            + [model_facts.rear_door(-gate, gate)]}


if __name__ == "__main__":
    B.main(facts)
