# SPDX-License-Identifier: GPL-3.0-or-later

"""traktori_kokoojavaunu_pysakoity: the peat works' tractor and harvester
wagon, parked, coupled and straight.

    python3 build.py export
    blender --background --python build.py

A static copy of vehicles/tractor/suotraktori and
vehicles/harvester_wagon/turpeen_kokoojavaunu, the wagon's eye on the
tractor's tow; scripts/parked_copy.py makes it from the vehicles' exported
tiers and textures. Run both lines again when a vehicle has changed.
"""

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "scripts"))
import parked_copy as PC  # noqa: E402

# The far tiers are as fine as a building's ceilings let the two be together:
# the vehicles' own are for twice the distance, and the tractor's LOD3 is a box
# that reaches into the wagon's drawbar.
COPY = PC.Copy(HERE, "blue_green_paint", [
    PC.Unit("vehicles/tractor/suotraktori", tiers=(0, 1, 2, 2)),
    PC.Unit("vehicles/harvester_wagon/turpeen_kokoojavaunu", tiers=(0, 1, 1, 3))])

if __name__ == "__main__":
    COPY.main()
