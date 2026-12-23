# SPDX-License-Identifier: GPL-3.0-or-later

"""vastapainotrukki_pysakoity: the works yard's forklift, parked.

    python3 build.py export
    blender --background --python build.py

A static copy of vehicles/forklift/vastapainotrukki, straight, its forks set
down and its seat empty; scripts/parked_copy.py makes it from the vehicle's
exported tiers and textures. Run both lines again when the vehicle has changed.
"""

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "scripts"))
import parked_copy as PC  # noqa: E402

# The vehicle carries its forks 15 mm over the ground. A 3.6 m building goes to
# LOD1 at about 6 m, to LOD2 at 14 m and to LOD3 at 29 m, where the vehicle's
# own tiers, made for 30, 100 and 400 m, are too coarse: the copy keeps the
# vehicle's finest tier for its first two and takes one tier finer after them.
COPY = PC.Copy(HERE, "yellow_paint", [
    PC.Unit("vehicles/forklift/vastapainotrukki", tiers=(0, 0, 1, 2), ground=0.02)])

if __name__ == "__main__":
    COPY.main()
