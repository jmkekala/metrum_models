# SPDX-License-Identifier: GPL-3.0-or-later

"""puutavara_auto's texture generator.

    python3 cab_atlas.py export

The timber combination's sheet (scripts/timber_unit.py, TU) with the cab's
regions (scripts/truck_cab.py, TC) and the truck's own in the block the
sheet leaves free (TU.FREE): the headboard, the crane's patch and the far
tier's chassis picture. The regions are added to TU.REG, so TU's painters, K
kinds and check_regions() see one sheet.

Writes export/puutavara_auto_{albedo_plain,orm,normal,emission}.png and
glass_texels.png beside notes.md. numpy only at import.
"""

import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(HERE))),
                                "scripts"))
import atlas  # noqa: E402
import timber_unit as TU  # noqa: E402
import truck_cab as TC  # noqa: E402

ASSET = "puutavara_auto"

HPPM = 48.0                            # the headboard
FAR_Y0 = TC.TIP                        # the far chassis picture's front end
HEAD_X0, HEAD_Z0 = -1.21, 1.52

# ================================================================ regions
REG = {
    "headboard": (882, 644, 122, 106),
    "far_truck": (4, 960, 282, 42),
    "crane": (706, 770, 28, 28),
}
TU.REG.update(REG)

M_CRANE = 104
BASE = {M_CRANE: (78, 83, 90)}
SURFACE = {M_CRANE: (0.46, 0.35)}
assert not set(BASE) & set(TU.BASE)
TU.BASE.update(BASE)
TU.SURFACE.update(SURFACE)


def check_regions():
    problems = TC.check_regions()
    fx, fy, fw, fh = TU.FREE
    for name, (x, y, w, h) in REG.items():
        if x < fx or y < fy or x + w > fx + fw or y + h > fy + fh:
            problems.append("region %s leaves the sheet's free block" % name)
    return problems


# ================================================================ painting
def paint_cab(P):
    TC.paint_cab(P)
    # the headboard: a galvanised frame, slats across it
    P.fill("headboard", TU.M_GALV)
    P.where("headboard", lambda u, v: (u > 0.10) & (u < 2.32) & (v > 0.10) & (v < 2.00)
            & (np.abs(u - 1.21) > 0.05) & (np.mod(v - 0.10, 0.19) > 0.075),
            mid=TU.M_HOLE, add_h=-0.03, ao=0.5, ppm=HPPM)
    P.fill("crane", M_CRANE)
    paint_far(P)


def paint_far(P, axles=(-3.575, 1.70, 3.04)):
    """The far tier's chassis from the side: the cab's dark foot, the
    tank, a front wheel and the two rear ones under their guards."""
    reg = "far_truck"
    P.fill(reg, TU.M_DARK, shade=0.55)

    def w(fn, **kw):
        P.where(reg, lambda u, v: fn(u + FAR_Y0, v), ppm=TU.FPPM, **kw)
    w(lambda y, z: (y < TC.CAB_BACK) & (z > TC.LOW_Z[0]), mid=TC.M_TRIM)
    w(lambda y, z: (y > -2.25) & (y < -0.95) & (z > 0.46) & (z < 1.04), mid=TU.M_ALU)
    for k, ya in enumerate(axles):
        d = lambda y, z, ya=ya: np.hypot(y - ya, z - TU.R_WHEEL)   # noqa: E731
        if k:
            w(lambda y, z, d=d: d(y, z) < TU.MUD_R[1], mid=TU.M_RUBBER)
        w(lambda y, z, d=d: d(y, z) < TU.R_WHEEL, mid=TU.M_TYRE)
        w(lambda y, z, d=d: d(y, z) < 0.29, mid=TU.M_RIM)
        w(lambda y, z, d=d: d(y, z) < 0.11, mid=TU.M_HUB)


def weather(c, lens=()):
    """TU's weather, the glass kept clean, and the cab's road film; a film
    on the chassis picture, the crane and the headboard."""
    w = _tu_weather(c, tuple(lens) + (TC.M_GLASS,))
    TC.road_film(w)
    for reg, amt in (("far_truck", 0.15), ("crane", 0.10), ("headboard", 0.08)):
        x, y, wd, h = REG[reg]
        w.add("D", x, x + wd, y, y + h, lambda Y_, X_, nz, amt=amt: amt * (
            0.5 + 0.5 * nz("blotch")))
    return w


_tu_weather = TU.weather


def export(ss=atlas.SS):
    problems = check_regions()
    if problems:
        raise SystemExit("\n".join(problems))
    TU.weather = weather
    try:
        out = TU.export(HERE, ASSET, extra=paint_cab, glass=(TC.M_GLASS,),
                        albedo_post=TC.vehicle_glass, ss=ss)
    finally:
        TU.weather = _tu_weather
    TC.lit_cabin(os.path.join(HERE, "export", ASSET + "_emission.png"), out[-1])
    return out


if __name__ == "__main__":
    if sys.argv[1:2] == ["export"]:
        for p in export(int(os.environ.get("TIMBER_SS", atlas.SS))):
            print(p)
    else:
        print(__doc__)
