# SPDX-License-Identifier: GPL-3.0-or-later

"""pyorakuormaaja_pysakoity: the peat works' wheel loader, parked.

    python3 build.py export
    blender --background --python build.py

A static copy of vehicles/wheel_loader/pyorakuormaaja, straight, with its
bucket set down; scripts/parked_copy.py makes it from the vehicle's exported
tiers and textures. Run both lines again when the vehicle has changed.
"""

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "scripts"))
import parked_copy as PC  # noqa: E402

# The vehicle carries its bucket 20 mm over the ground. A 9 m building goes to
# LOD2 at 36 m and to LOD3 at 72 m, where the vehicle's own LOD2 and LOD3 are
# too coarse, so the copy takes one tier finer from there.
COPY = PC.Copy(HERE, "yellow_paint", [
    PC.Unit("vehicles/wheel_loader/pyorakuormaaja", tiers=(0, 1, 1, 2), ground=0.025)])

if __name__ == "__main__":
    COPY.main()
