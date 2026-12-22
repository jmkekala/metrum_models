# SPDX-License-Identifier: GPL-3.0-or-later

"""turve_auto's texture generator.

    python3 auto_atlas.py export

The peat train's sheet (scripts/peat_unit.py, PU, on scripts/timber_unit.py,
TU) with the truck's box pictures, the cab's regions (scripts/truck_cab.py,
TC) and the far tier's chassis picture.

Writes export/turve_auto_{albedo_plain,albedo_helma_vihrea,orm,normal,
emission}.png and glass_texels.png beside notes.md. numpy only at import.
"""

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(HERE))),
                                "scripts"))
import atlas  # noqa: E402
import timber_unit as TU  # noqa: E402
import truck_cab as TC  # noqa: E402
import peat_unit as PU  # noqa: E402

ASSET = "turve_auto"
PU.use(ASSET)

AXLES = (1.70, 1.70 + TU.AXLE_GAP)     # the driven pair, y
TANK = (0.52, 1.20, -2.25, -0.95, 0.46, 1.04)     # the fuel tank on the left: x, y, z
FRONT_DIRT = 0.10                      # the front wall keeps cleaner behind the cab
REG = {"far_truck": (4, 960, 286, 42)}
TU.REG.update(REG)


def check_regions():
    problems = TC.check_regions()
    fx, fy, fw, fh = TU.FREE
    for name, (x, y, w, h) in REG.items():
        if x < fx or y < fy or x + w > fx + fw or y + h > fy + fh:
            problems.append("region %s leaves the sheet's free block" % name)
    return problems


def paint(P):
    """The cab, and the far tier's chassis from the side: the cab's dark
    foot, the tank, a front wheel and the two rear ones under their guards."""
    TC.paint_cab(P)
    PU.paint_far(P, "far_truck", TC.TIP, (TC.FRONT_AXLE,) + AXLES, guards=(1, 2),
                 blocks=((TC.TIP, TC.CAB_BACK, TC.LOW_Z[0], 1.30, TC.M_TRIM),
                         (TANK[2], TANK[3], TANK[4], TANK[5], TU.M_ALU)))


def export(ss=atlas.SS):
    problems = check_regions()
    if problems:
        raise SystemExit("\n".join(problems))
    out = PU.export(HERE, ASSET, extra=paint, film=TC.road_film, glass=(TC.M_GLASS,),
                    albedo_post=TC.vehicle_glass, front=FRONT_DIRT, ss=ss)
    TC.lit_cabin(os.path.join(HERE, "export", ASSET + "_emission.png"), out[-1])
    return out


if __name__ == "__main__":
    if sys.argv[1:2] == ["export"]:
        for p in export(int(os.environ.get("TIMBER_SS", atlas.SS))):
            print(p)
    else:
        print(__doc__)
