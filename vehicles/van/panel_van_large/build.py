# SPDX-License-Identifier: GPL-3.0-or-later

"""panel_van_large: a generic large panel van, all four tiers.

    python3 van_atlas.py export
    blender --background --python build.py

The shape is van_shape.py's data and the artwork van_atlas.py's; the tiers,
the UVs and the build are scripts/car_kit.py's: its Build turns the face
lists into vehicle_build pieces (the body shell conformed, its wheel arches
cut by exact booleans whose cutter faces become the dark liners, creases
marked sharp; the mirrors as their own closed solids; the wheels as parts
with their origins at the wheel centres).
"""

import importlib
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import van_shape as S  # noqa: E402
importlib.reload(S)
import van_atlas as A  # noqa: E402
importlib.reload(A)
import car_kit  # noqa: E402
import model_facts  # noqa: E402

# white, sRGB 222, 222, 218, as the linear colour the previews multiply by
B = car_kit.Build(S.CAR, HERE, A.VARIANTS, A.DEFAULT_VARIANT,
                  preview_paint=(0.7305, 0.7305, 0.7011))
V = B.V

# the load box: from the bulkhead behind the seats to the rear doors, its
# floor over the axle, its width between the walls at the floor (above the
# waist they lean in) and its height under the roof's ribs on the centre line
CARGO_S = (2.40, 5.80)
CARGO_HW = 0.915
CARGO_Z = (0.60, 2.53)


def facts():
    """The load box, its door the rear pair. The doors from the shut lines
    the atlas draws: the cab doors on the plan box's sides, the one sliding
    door on the right side (a load door, without a twin on the left), and
    the rear doors as one opening between their outer edges, on the plan
    box's rear."""
    hl = S.L / 2.0
    c0, c1 = A.CAB_DOOR
    d0, d1 = A.SLIDE_DOOR
    rx = A.REAR_DOOR_X
    return {"cargo": model_facts.cargo_box((-CARGO_HW, CARGO_S[0] - hl, CARGO_Z[0]),
                                           (CARGO_HW, CARGO_S[1] - hl, CARGO_Z[1]),
                                           door="rear"),
            "doors": model_facts.side_doors("front", c0 - hl, c1 - hl)
            + model_facts.side_doors("cargo", d0 - hl, d1 - hl, sides=("right",))
            + [model_facts.rear_door(-rx, rx)]}


if __name__ == "__main__":
    B.main(facts)
