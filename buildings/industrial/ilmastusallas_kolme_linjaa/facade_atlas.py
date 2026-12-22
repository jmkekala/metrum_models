# SPDX-License-Identifier: GPL-3.0-or-later

"""Texture set of ilmastusallas_kolme_linjaa, and the numbers its mesh shares.

    python3 facade_atlas.py export

writes export/: the albedo, ORM, normal map and emission mask. build.py
imports this module, so the plan and the layout are stated here once.

Build frame: the middle of the plan bounds at x = y = 0, z up from the
ground, the stair's side toward -y, the water running from -x to +x.

The sheet: four bands the width of the atlas that wrap in U (the wall outside,
its top, its wet inside, the walkways' grating); over them the three lanes'
water, each its own picture, the still first zone's, the stair's flight and
flat cells. The painters are scripts/basin_kit.py's and scripts/mill_kit.py's.
"""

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

ASSET = "ilmastusallas_kolme_linjaa"
VARIANTS = BK.VARIANTS
DEFAULT_VARIANT = "pale_concrete"

# ================================================================== the plan
N_RISE, GOING, STAIR_W = 11, 0.26, 0.90
STAIR_E = STAIR_W / 2 + 0.052                   # half the stair's whole width
X0, X1 = -15.0, 14.45                           # the coping's outer edges
Y0, Y1 = -7.5 + 2 * STAIR_E + 0.03, 7.06
COPE_W, LIP = 0.50, 0.10                        # the coping's width, and how far it stands out of the wall
IX0, IX1, IY0, IY1 = X0 + COPE_W, X1 - COPE_W, Y0 + COPE_W, Y1 - COPE_W     # inside the outer walls
T = 0.35                                        # the inner walls
H, COPE = 1.80, 0.20                            # the wall's height, its coping's
Z_WATER = H - 0.35
CROSS = -9.0                                    # the cross wall's middle, between the still zone and the lanes
LANE_W = (IY1 - IY0 - 2 * T) / 3
LANES = [(IY0 + i * (LANE_W + T), IY0 + i * (LANE_W + T) + LANE_W) for i in range(3)]
YD = [LANES[i][1] + T / 2 for i in (0, 1)]      # the middles of the two walls between them
LX0, LX1 = CROSS + T / 2, IX1                   # the lanes from end to end
SX0, SX1 = IX0, CROSS - T / 2                   # the still zone
WALK_W = 1.10

# ==================================================================== layout
WALL_Y0 = 6.0
COPE_Y0 = WALL_Y0 + H * PPM + 9.0
WET_Y0, WET_H = COPE_Y0 + COPE_W * PPM + 9.0, H - Z_WATER + 0.02
GRATE_Y0 = float(np.ceil(WET_Y0 + WET_H * PPM + 9.0))
BANDS = GRATE_Y0 + WALK_W * PPM
WP = 38.0                                       # the water's pixels a metre
R, _t = {}, float(np.ceil(BANDS + 9.0))
for _i in range(3):
    R["lane%d" % _i] = (6.0, _t + _i * (np.ceil(LANE_W * WP) + 7.0), (LX1 - LX0) * WP, LANE_W * WP, WP)
_x = 6.0 + float(np.ceil((LX1 - LX0) * WP)) + 8.0
R["flight"] = (_x, _t + 4.0, *size(STAIR_W, GOING * (N_RISE - 1)))
R["still"] = (6.0, _t + 3 * (np.ceil(LANE_W * WP) + 7.0), (IY1 - IY0) * WP, (SX1 - SX0) * WP, WP)     # U along y, V along -x
R["grate"] = (0.0, GRATE_Y0, float(ATLAS), WALK_W * PPM, PPM)
PATCHES = {}
for _i, _row in enumerate((("conc", "conct", "galv"), ("galvd", "dark", "steel"), ("cab", "rubber", "lamp"),
                           ("buoy", "inox"))):
    PATCHES.update(MK.patch_row(_row, R["flight"][1] + R["flight"][3] + 12.0 + 24.0 * _i, x=_x))

ID_INOX = 20                                    # the air pipes' stainless steel
SURFACE = {ID_INOX: (0.36, 0.55)}
# the still zone is the same water at rest: dark brown, not a settling basin's near-black
FIXED = {ID_INOX: (186, 189, 190), BK.ID_STILL: (62, 52, 41), BK.ID_FOAM: (184, 170, 144)}


# ================================================================== painters
def lane_mat(c, i, r):
    """Where foam gathers on lane *i*: along its walls, in its corners and in
    a mat before the outlet end, no two lanes alike."""
    x, y, w, h, p = r
    reach, corner, side, bank = ((2.0, 0.9, 0.55, 0.0), (3.6, 0.7, 0.35, 0.55), (1.3, 1.5, 0.75, 0.25))[i]
    sy, sx, _Y, _X = c.field(*MK.bled(r))
    a, b = (atlas.noise(c, 300 + 10 * k + i, m * p)[sy, sx] for k, m in enumerate((0.40, 1.10)))

    def mat(X, Y):
        u, v = (X - x) / p, (Y - y) / p         # from the cross wall, from the front wall
        d = np.minimum(v, h / p - v)            # from the nearer side wall
        out = w / p - u                         # from the outlet end
        skew = (v / (h / p) - 0.5) * (1.6, -2.2, 0.8)[i]
        end = atlas.smoothstep(reach * 1.25, reach * 0.35, out + skew + 0.55 * a + 0.35 * b)
        rim = side * np.exp(-np.maximum(d, 0.0) / (0.10 + 0.05 * np.clip(b, -1.5, 1.5))) * (0.55 + 0.45 * u / (w / p))
        nook = atlas.smoothstep(corner, 0.15 * corner, np.hypot(u, d) + 0.18 * a)
        drift = bank * atlas.smoothstep(0.7, 0.1, d + 0.30 * a) * atlas.smoothstep(0.2, 1.0, b)
        return 1.0 - (1.0 - 0.86 * end) * (1.0 - rim) * (1.0 - 0.75 * nook) * (1.0 - drift)
    return mat


def paint_lanes(c):
    """Three lanes of the same water, none a copy of another."""
    for i in range(3):
        r = R["lane%d" % i]
        box = MK.bled(r)
        BK.water(c, box, BK.ID_AERATED, seed=61 + i, tone=0.035, patch=3.0, ppm=WP)
        sy, sx, _Y, X = c.field(*box)
        c.shade[sy, sx] *= (1.03, 0.96, 1.0)[i] * (0.95 + 0.07 * atlas.smoothstep(0.0, 9.0, (X - r[0]) / WP))
        BK.froth(c, box, lane_mat(c, i, r), seed=21 + i, ppm=WP, cell=(1.45, 1.75, 1.30)[i], thread=(0.10, 0.12, 0.085)[i])


def paint_still(c):
    """The first zone: the same water, stirred but not aerated. A little scum
    drifts against the cross wall."""
    r = R["still"]
    x, y, w, h, p = r
    BK.water(c, MK.bled(r), BK.ID_STILL, seed=71, tone=0.07, patch=2.6, ppm=p)
    lobes = atlas.noise(c, 320, 0.5 * p)
    sy, sx, _Y, _X = c.field(*MK.bled(r))
    lobes = lobes[sy, sx]

    def scum(X, Y):
        v = (Y - y) / p                         # from the cross wall
        d = np.minimum(X - x, x + w - X) / p
        return 0.55 * atlas.smoothstep(0.35, 0.05, v + 0.14 * lobes) * atlas.smoothstep(-0.2, 0.8, lobes) \
            + 0.45 * atlas.smoothstep(0.8, 0.1, np.hypot(v, d) + 0.12 * lobes)
    BK.flecks(c, MK.bled(r), scum, size=0.022 * p, clump=9.0, over=(BK.ID_STILL,), seed=63)


def paint_wall(c):
    """The wall outside: cast lengths, and the shade line under the coping."""
    MK.concrete(c, WALL_Y0, H * PPM, holes=(0.32, 1.12), joints=())
    y = WALL_Y0 + (H - COPE) * PPM
    c.mul(0, ATLAS, y - 2.0, y, 0.72, ao=0.72)
    c.mul(0, ATLAS, y - 5.0, y - 2.0, 0.90, ao=0.86)
    c.mul(0, ATLAS, y, WALL_Y0 + H * PPM + PAD, 1.05)


# ==================================================================== checks
def check_regions():
    rects = {k: v[:4] for k, v in R.items() if k != "grate"}
    rects.update({"patch_" + k: r for k, r in PATCHES.items()})
    bad = atlas.region_problems(rects, ATLAS, bands_top=BANDS)
    if bad:
        raise ValueError("atlas layout: " + "; ".join(bad))


# =================================================================== weather
def weather(c):
    """Splash and a green film at the wall's foot, runs from under the
    coping, a damp inside, dirt along the wall top: as on the round basin."""
    w = weathering.Weather(c, clean=BK.WATER + (BK.ID_FOAM, MK.ID_LAMP),
                           steel=(BK.ID_GALV, BK.ID_GRATE, MK.ID_STEEL, ID_INOX))
    conc = (MK.ID_CONC,)
    w.grime(0.05)
    top = WALL_Y0 + (H - COPE) * PPM
    w.plinth(0, ATLAS, WALL_Y0, WALL_Y0 + 0.5 * PPM, conc)
    w.splash(0, ATLAS, WALL_Y0, top, conc, 0.08, 0.35, 0.10, 0.4)
    w.runs(0, ATLAS, WALL_Y0, top, conc, 0.18, 26.0)
    w.runs(0, ATLAS, top, WALL_Y0 + H * PPM + PAD, conc, 0.14, 12.0, noise="short")
    w.wash(conc, 0.016)
    w.add("D", 0, ATLAS, COPE_Y0 - PAD, COPE_Y0 + COPE_W * PPM + PAD, lambda Y, X, nz: 0.02 + 0.12 * nz("blotch"),
          conc)
    BK.green(w, WET_Y0, 0.02)
    w.add("D", 0, ATLAS, GRATE_Y0 - PAD, BANDS + PAD, lambda Y, X, nz: 0.04 + 0.12 * nz("blotch"), (BK.ID_GRATE,))


# ================================================================== painting
def paint(ss=atlas.SS):
    """Paint once: ids, shade, AO and height."""
    check_regions()
    c = atlas.Canvas(ATLAS, ss, PPM)
    paint_wall(c)
    BK.coping(c, COPE_Y0, COPE_W * PPM)
    BK.wet_wall(c, WET_Y0, WET_H * PPM, 0.02)
    x, y, w, h, p = R["grate"]
    BK.grating(c, (x, y, w, h, p))
    paint_lanes(c)
    paint_still(c)
    BK.treads(c, R["flight"], N_RISE - 1)
    atlas.paint_patches(c, PATCHES, {n: dict(BK.PATCH_SPEC, inox=(ID_INOX, 1.0, 1.0))[n] for n in PATCHES})
    MK.grain(c)
    weather(c)
    c.pad()
    return c


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "export":
        for f in BK.export(ASSET, os.path.join(HERE, "export"), paint(), VARIANTS, SURFACE, FIXED,
                           flat=(BK.ID_STILL, BK.ID_RUNNING)):
            print(f)
    else:
        print(__doc__)
