# SPDX-License-Identifier: GPL-3.0-or-later

"""Texture set of selkeytysallas_pyorea, and the numbers its mesh shares.

    python3 facade_atlas.py export

writes export/: the albedo, ORM, normal map and emission mask. build.py
imports this module, so the plan and the layout are stated here once.

Build frame: the basin's middle at x = y = 0, z up from the ground. Bearings
are degrees from +x, anticlockwise from above.

The sheet: four bands the width of the atlas that go four times round what
they cover (the wall outside, its top, its wet inside, the overflow plate);
over them the water from above, one radius of it with the rings painted in
for the last tier, the stilling drum's top for the same; the bridge's grating, the stair's flight, the well's lid and flat cells. The
painters are scripts/basin_kit.py's and scripts/mill_kit.py's.
"""

import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "scripts"))
import atlas  # noqa: E402
import basin_kit as BK  # noqa: E402
import mill_kit as MK  # noqa: E402
import weathering  # noqa: E402
from mill_kit import ATLAS, LIT_FACTOR, PAD, PPM, size  # noqa: E402,F401

ASSET = "selkeytysallas_pyorea"
VARIANTS = BK.VARIANTS
DEFAULT_VARIANT = "pale_concrete"

# ================================================================== the plan
R_OUT, R_WALL, R_IN = 9.60, 9.50, 9.00          # the coping's edge, the wall under it, the inside
H, COPE = 1.50, 0.20                            # the wall's height, its coping's
Z_WATER, Z_RUN = H - 0.35, H - 0.55             # still water, and what runs off outside the overflow
WEIR = (8.50, 8.40, Z_WATER + 0.09)             # the overflow plate: outer and inner radius, its top
SCUM = (8.02, 7.93, Z_WATER + 0.13)             # the scum board, the inner ring
EDGE = (WEIR[0] + WEIR[1]) / 2
DRUM = (1.75, 0.07, Z_WATER + 0.28)             # the stilling drum: radius, thickness, top
COLUMN = 0.45
BRIDGE_AZ = -40.0                               # the bridge's bearing, the stair at its end
WELL_AZ = 135.0                                 # the sludge well's
TRACK = (0.20, 0.42)                            # where the wheels run, from the wall top's outer edge
SKIM_V = -0.55                                  # the skimmer board's place under the bridge
N_RISE = 8
GOING, STAIR_W = 0.26, 0.90
WELL = 1.40

# ==================================================================== layout
WALL_Y0, WALL_P = 6.0, PPM
COPE_Y0 = WALL_Y0 + H * WALL_P + 10.0
WET_Y0, WET_H = COPE_Y0 + 38.4 + 9.6, H - Z_RUN + 0.02
WEIR_Y0, WEIR_H = float(math.ceil(WET_Y0 + WET_H * PPM + 9.0)), 0.30
_Y = float(math.ceil(WEIR_Y0 + WEIR_H * PPM + 9.0))
SPAN = 2.0 * R_IN + 0.2
R, _t0 = MK.shelves([{"water": size(SPAN, SPAN, 31.0), "far": size(3.2, R_IN + 0.1, 20.0),
                      "drum": size(3.7, 3.7, 20.0), "well": size(WELL, WELL)}], _Y)
R.update(MK.shelves([{"grate": size(10.4, 1.0), "flight": size(STAIR_W, GOING * (N_RISE - 1))}], _t0)[0])
_x, _y = R["far"][0], R["far"][1] + R["far"][3] + 16.0
PATCHES = MK.patch_row(("conc", "conct", "galv", "galvd", "dark", "steel"), _y, x=_x)
PATCHES.update(MK.patch_row(("cab", "rubber", "lamp", "buoy"), _y + 24.0, x=_x))


# ================================================================== painters
def paint_water(c):
    """The basin from above: near-black water, a little browner in the
    channel behind the overflow, scum caught against the scum board and by
    the skimmer, the stilling drum's own water in the middle."""
    x, y, w, h, p = R["water"]
    box, mx, my = MK.bled(R["water"]), x + w / 2, y + h / 2
    BK.water(c, box, BK.ID_STILL, tone=0.05, patch=2.4, ppm=p)
    sy, sx, Y, X = c.field(*box)
    r = np.hypot(X - mx, Y - my) / p
    c.mid[sy, sx] = np.where(r > EDGE, BK.ID_RUNNING, c.mid[sy, sx])
    c.shade[sy, sx] *= still(r)
    a = math.radians(BRIDGE_AZ)

    def scum(X, Y):
        dx, dy = (X - mx) / p, (Y - my) / p
        r = np.hypot(dx, dy)
        u, v = dx * math.cos(a) + dy * math.sin(a), dy * math.cos(a) - dx * math.sin(a)
        turn = (np.degrees(np.arctan2(v, u)) + 360.0) % 360.0       # behind the skimmer it is clean
        rim = np.where(r < SCUM[1], 0.30 * np.exp(-np.maximum(SCUM[1] - r, 0.0) / 0.07) * (turn / 360.0) ** 2, 0.0)
        ahead = SKIM_V - 0.02 - v
        board = np.where((ahead > 0) & (u > DRUM[0] + 0.1) & (r < SCUM[1]),
                         0.46 * np.exp(-np.maximum(ahead, 0.0) / 0.11) * atlas.smoothstep(1.5, 7.5, u), 0.0)
        return np.where(r > DRUM[0], rim + board, 0.0)
    BK.flecks(c, box, scum, size=0.022 * p, clump=9.0)


def still(r):
    """The still water's shade *r* metres out: browner toward the overflow
    and in the drum."""
    return np.where(r < EDGE, 1.0 + 0.16 * atlas.smoothstep(6.0, 8.0, r), 1.0) * np.where(r < DRUM[0], 1.12, 1.0)


def paint_far(c):
    """The last tier's water: one radius of it as an upright strip, V from
    the middle out, with the two plates painted on, wider and paler to stand
    for their lit sides. The mesh takes it at one U all round, so that only
    the way across the rings sets the mip: seen from the side as a plan, the
    two would run into one haze. And the drum's top from above."""
    x, y, w, h, p = R["far"]
    x0, x1 = x - PAD, x + w + PAD
    c.paint(x0, x1, y - PAD, y + h + PAD, BK.ID_STILL, 1.0, 1.0, height=0.0)
    sy, sx, Y, _X = c.field(x0, x1, y - PAD, y + h + PAD)
    c.shade[sy, sx] *= still((Y - y) / p)
    c.paint(x0, x1, y + EDGE * p, y + h + PAD, BK.ID_RUNNING, 1.0, 1.0)
    for r0, r1, _z in (WEIR, SCUM):
        c.paint(x0, x1, y + (r1 - 0.02) * p, y + (r0 + 0.02) * p, BK.ID_GALV, 1.25, 1.0)
    x, y, w, h, p = R["drum"]
    c.paint(*MK.bled(R["drum"]), BK.ID_GALV, 1.25, 1.0, height=0.0)
    c.disc(x + w / 2, y + h / 2, (DRUM[0] - 0.14) * p, BK.ID_STILL, 1.12, 1.0)
    c.disc(x + w / 2, y + h / 2, COLUMN * p, MK.ID_CONC, 0.9, 1.0)


def paint_wall(c):
    """The wall outside: cast lengths, and the shade line under the coping."""
    MK.concrete(c, WALL_Y0, H * WALL_P, holes=(0.32, 0.98), joints=())
    y = WALL_Y0 + (H - COPE) * WALL_P
    c.mul(0, ATLAS, y - 2.0, y, 0.72, ao=0.72)
    c.mul(0, ATLAS, y - 5.0, y - 2.0, 0.90, ao=0.86)
    c.mul(0, ATLAS, y, WALL_Y0 + H * WALL_P + PAD, 1.05)


def paint_weir(c):
    """The overflow plate, notched along its top."""
    y1 = WEIR_Y0 + WEIR_H * PPM
    c.paint(0, ATLAS, WEIR_Y0 - PAD, y1 + PAD, BK.ID_GALV, 0.95, 1.0, height=0.0)
    for i in range(ATLAS // 16):
        m = 16.0 * i + 8.0
        c.shape(m - 5, m + 5, y1 - 5, y1 + PAD, lambda X, Y, m=m: Y - (y1 - 5) > 1.15 * np.abs(X - m),
                MK.ID_DARK, 1.0, 0.8)
    c.mul(0, ATLAS, WEIR_Y0 - PAD, WEIR_Y0 + 0.07 * PPM, 0.66)


def paint_well(c):
    """The sludge well's top: concrete round a steel hatch in two leaves."""
    x, y, w, h, p = R["well"]
    c.paint(*MK.bled(R["well"]), MK.ID_CONC, 1.03, 1.0, height=0.0)
    e = 0.24 * p
    c.mul(x + e - 1.5, x + w - e + 1.5, y + e - 1.5, y + h - e + 1.5, 0.6, ao=0.7)
    c.paint(x + e, x + w - e, y + e, y + h - e, BK.ID_GALV, 0.84, 1.0, height=0.012)
    c.mul(x + w / 2 - 0.7, x + w / 2 + 0.7, y + e, y + h - e, 0.55, ao=0.7)
    for s in (-0.12, 0.12):
        c.paint(x + w / 2 + s * p - 1.2, x + w / 2 + s * p + 1.2, y + h / 2 - 5, y + h / 2 + 5, MK.ID_DARK, 1.0, 0.8)


# ==================================================================== checks
def check_regions():
    rects = {k: v[:4] for k, v in R.items()}
    rects.update({"patch_" + k: r for k, r in PATCHES.items()})
    bad = atlas.region_problems(rects, ATLAS, bands_top=WEIR_Y0 + WEIR_H * PPM)
    if bad:
        raise ValueError("atlas layout: " + "; ".join(bad))


# =================================================================== weather
def weather(c):
    """Splash and a green film at the wall's foot, runs from under the
    coping, a damp inside, dirt along the wall top."""
    w = weathering.Weather(c, clean=BK.WATER + (BK.ID_FOAM, MK.ID_LAMP),
                           steel=(BK.ID_GALV, BK.ID_GRATE, MK.ID_STEEL))
    conc = (MK.ID_CONC,)
    w.grime(0.05)
    top = WALL_Y0 + (H - COPE) * WALL_P
    w.plinth(0, ATLAS, WALL_Y0, WALL_Y0 + 0.5 * WALL_P, conc)
    w.splash(0, ATLAS, WALL_Y0, top, conc, 0.08, 0.35, 0.10, 0.4)
    w.runs(0, ATLAS, WALL_Y0, top, conc, 0.18, 26.0)
    w.runs(0, ATLAS, top, WALL_Y0 + H * WALL_P + PAD, conc, 0.14, 12.0, noise="short")
    w.wash(conc, 0.016)
    w.add("D", 0, ATLAS, COPE_Y0 - PAD, COPE_Y0 + 38.4 + PAD, lambda Y, X, nz: 0.02 + 0.12 * nz("blotch"), conc)
    BK.green(w, WET_Y0, 0.10)
    w.add("G", 0, ATLAS, WEIR_Y0 - PAD, WEIR_Y0 + 0.12 * PPM, 0.30, (BK.ID_GALV,))
    w.add("D", *MK.bled(R["grate"]), lambda Y, X, nz: 0.04 + 0.12 * nz("blotch"), (BK.ID_GRATE,))
    w.add("D", *MK.bled(R["well"]), lambda Y, X, nz: 0.06 + 0.16 * nz("blotch"))


# ================================================================== painting
def paint(ss=atlas.SS):
    """Paint once: ids, shade, AO and height."""
    check_regions()
    c = atlas.Canvas(ATLAS, ss, PPM)
    paint_wall(c)
    BK.coping(c, COPE_Y0, 38.4, TRACK)
    BK.wet_wall(c, WET_Y0, WET_H * PPM, 0.10)
    paint_weir(c)
    paint_water(c)
    paint_far(c)
    paint_well(c)
    BK.grating(c, R["grate"])
    BK.treads(c, R["flight"], N_RISE - 1)
    atlas.paint_patches(c, PATCHES, {n: BK.PATCH_SPEC[n] for n in PATCHES})
    MK.grain(c)
    weather(c)
    c.pad()
    return c


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "export":
        for f in BK.export(ASSET, os.path.join(HERE, "export"), paint(), VARIANTS):
            print(f)
    else:
        print(__doc__)
