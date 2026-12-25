# SPDX-License-Identifier: GPL-3.0-or-later

"""ajokone_pysakoity_tyhja: the forwarder, parked without a load.

    python3 build.py export
    blender --background --python build.py

A static copy of vehicles/forwarder/ajokone without its logs (part 9),
straight, its crane folded and the closed grapple hanging behind the cab;
scripts/parked_copy.py makes it from the vehicle's exported tiers and
textures. Run both lines again when the vehicle has changed.
"""

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "scripts"))
import parked_copy as PC  # noqa: E402

# A 10 m building goes to LOD2 at 40 m and to LOD3 at 80 m, where the
# vehicle's own LOD2 and LOD3 are too coarse, so the copy takes one tier finer
# from there.
COPY = PC.Copy(HERE, "green_paint", [
    PC.Unit("vehicles/forwarder/ajokone", tiers=(0, 1, 1, 2), without=(9,))])

if __name__ == "__main__":
    COPY.main()
