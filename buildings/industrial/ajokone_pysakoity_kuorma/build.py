# SPDX-License-Identifier: GPL-3.0-or-later

"""ajokone_pysakoity_kuorma: the forwarder, parked with its load.

    python3 build.py export
    blender --background --python build.py

A static copy of vehicles/forwarder/ajokone with its logs, straight, its
crane folded and the closed grapple hanging behind the cab;
scripts/parked_copy.py makes it from the vehicle's exported tiers and
textures. Run both lines again when the vehicle has changed.
"""

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "scripts"))
import parked_copy as PC  # noqa: E402

VEHICLE = "vehicles/forwarder/ajokone"
LOAD = 9
MACHINE = tuple(p for p in range(20) if p != LOAD)
# A 10 m building goes to LOD2 at 40 m and to LOD3 at 80 m, where the
# vehicle's own LOD2 and LOD3 are too coarse, so the machine takes one tier
# finer from there. The logs go on by the vehicle's own tiers: machine and
# logs of its LOD1 together are over a building's LOD2 ceiling, and the logs'
# plainer solid is the same heap in the same pictures.
COPY = PC.Copy(HERE, "green_paint", [
    PC.Unit(VEHICLE, tiers=(0, 1, 1, 2), without=(LOAD,)),
    PC.Unit(VEHICLE, tiers=(0, 1, 2, 2), without=MACHINE)])

if __name__ == "__main__":
    COPY.main()
