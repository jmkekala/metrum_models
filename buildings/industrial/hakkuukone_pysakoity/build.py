# SPDX-License-Identifier: GPL-3.0-or-later

"""hakkuukone_pysakoity: the forest harvester, parked.

    python3 build.py export
    blender --background --python build.py

A static copy of vehicles/harvester/hakkuukone, straight, its crane folded
and the head hanging before the nose; scripts/parked_copy.py makes it from
the vehicle's exported tiers and textures. Run both lines again when the
vehicle has changed.
"""

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "scripts"))
import parked_copy as PC  # noqa: E402

# A 7.5 m building goes to LOD2 at 30 m and to LOD3 at 60 m, where the
# vehicle's own LOD2 and LOD3 are too coarse, so the copy takes one tier finer
# from there.
COPY = PC.Copy(HERE, "green_paint", [
    PC.Unit("vehicles/harvester/hakkuukone", tiers=(0, 1, 1, 2))])

if __name__ == "__main__":
    COPY.main()
