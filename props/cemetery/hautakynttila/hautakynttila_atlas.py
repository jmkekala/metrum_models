# SPDX-License-Identifier: GPL-3.0-or-later

"""hautakynttila: the grave candle's dimensions, atlas and textures.

    python3 props/cemetery/hautakynttila/hautakynttila_atlas.py export

writes export/: the albedo, the ORM, the normal map and the emission mask.
build.py imports this module, so the numbers its mesh shares are stated here
once. Build frame: metres, z up, the axis at the origin, the foot at z = 0.

The sheet: one band as wide as the sheet that wraps once round the candle, V
its height from the foot to the lid's rim, so it has no seam; above it the
lid's top as a disc, and flat patches.
"""

import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
SCRIPTS = os.path.normpath(os.path.join(HERE, "..", "..", "..", "scripts"))
if SCRIPTS not in sys.path:
    sys.path.insert(0, SCRIPTS)
import atlas  # noqa: E402
import weathering  # noqa: E402

ASSET = "hautakynttila"
VARIANTS = ("white",)
DEFAULT_VARIANT = "white"

# ================================================================== geometry
R_FOOT, R_LID = 0.047, 0.052                    # the cover's and the lid's radius
Z_LID, Z_RIM, Z_TOP = 0.172, 0.232, 0.240       # the lid's lower edge, its shoulder, its crown
Z_WAX = 0.098                                   # the candle's top inside the cover
Z_FLAME = 0.118                                 # the flame's middle
Z_HOLES, R_HOLE, HOLES = 0.202, 0.0072, 12      # the lid's air holes

# ================================================================== the sheet
SIZE = 512
PPM = 1600.0                                    # rows per metre of height; round the lid 1567 px/m
BAND_Y = 6.0
BAND_H = Z_RIM * PPM
DISC_R = 52.0
DISC = (62.0, BAND_Y + BAND_H + 14.0 + DISC_R + 6.0)
PATCHES = {"under": (140.0, 420.0, 40.0, 40.0), "foot": (200.0, 420.0, 40.0, 40.0)}

ID_COVER, ID_WAX, ID_LID, ID_HOLE = 1, 2, 3, 4
COLOUR = {ID_COVER: (203, 199, 189), ID_WAX: (216, 207, 188), ID_LID: (126, 108, 78), ID_HOLE: (38, 33, 27)}
SURFACE = {ID_COVER: (0.40, 0.0), ID_WAX: (0.44, 0.0), ID_LID: (0.46, 0.75), ID_HOLE: (0.90, 0.0)}


def wrap(t, z):
    """Atlas pixels of the point *t* of the way round (0..1) at height *z*."""
    return t * SIZE, BAND_Y + z * PPM


def crown(co):
    """The lid's top from above."""
    k = DISC_R / R_LID
    return DISC[0] + co[0] * k, DISC[1] + co[1] * k


def row(z):
    return BAND_Y + z * PPM


# ================================================================== painting
def paint(ss=atlas.SS):
    c = atlas.Canvas(SIZE, ss, PPM)
    top = row(Z_RIM) + 6
    c.paint(0, SIZE, 0, row(Z_LID), ID_COVER, 1.0, 1.0, 0.0)
    sy, sx, Y, X = c.field(0, SIZE, 0, row(Z_LID))
    z = (Y - BAND_Y) / PPM
    # the candle seen through its milky cover, up to a soft wax line
    c.mid[sy, sx] = np.where(z < Z_WAX, ID_WAX, ID_COVER)
    c.shade[sy, sx] = 1.0 - 0.10 * np.exp(-((z - Z_WAX) / 0.0035) ** 2) \
        - 0.10 * atlas.smoothstep(Z_WAX, Z_LID, z)
    c.ao[sy, sx] = 1.0 - 0.35 * atlas.smoothstep(Z_LID - 0.012, Z_LID, z) - 0.25 * atlas.smoothstep(0.010, 0.0, z)
    # moulded rings at the foot and under the lid
    for mid, half in ((0.010, 0.004), (0.156, 0.0035)):
        c.height[sy, sx] += (0.0012 * np.clip(1.6 * (1.0 - np.abs(z - mid) / half), 0.0, 1.0)).astype(np.float32)
    # the lid: a rolled lower edge, a wall with round air holes, a rolled shoulder
    c.paint(0, SIZE, row(Z_LID), top, ID_LID, 1.0, 1.0, 0.0)
    for a, b, h in ((Z_LID, Z_LID + 0.009, 0.0020), (Z_RIM - 0.008, Z_RIM + 0.004, 0.0014)):
        sy, sx, Y, X = c.field(0, SIZE, row(a), min(row(b), top))
        u = np.clip((Y - row(a)) / (row(b) - row(a)), 0.0, 1.0)
        c.height[sy, sx] = (h * np.sin(np.pi * u) ** 0.6).astype(np.float32)
    c.mul(0, SIZE, row(Z_LID + 0.009), row(Z_LID + 0.0115), 0.72, ao=0.75)
    for k in range(HOLES):
        x, y = (k + 0.5) * SIZE / HOLES, row(Z_HOLES)
        r = R_HOLE * PPM
        c.disc(x, y, r + 1.6, height=0.0008, shade=1.08)
        c.disc(x, y, r, ID_HOLE, 1.0, 0.6, height=-0.0010)
    # the crown: a low pressed ring round a flat middle
    x, y = DISC
    c.disc(x, y, DISC_R + 6, ID_LID, 1.0, 1.0, height=0.0)
    c.disc(x, y, DISC_R * 0.80, shade=0.86, inner=DISC_R * 0.74, height=-0.0006)
    c.disc(x, y, DISC_R * 0.74, shade=1.03, height=0.0006)
    atlas.paint_patches(c, PATCHES, {"under": (ID_LID, 0.55, 0.5), "foot": (ID_WAX, 0.60, 0.5)}, bleed=4)
    lid = c.mid == ID_LID                       # brass gone dull in patches
    c.shade[lid] *= (1.0 + 0.09 * atlas.noise(c, 5, 16.0) + 0.05 * atlas.noise(c, 6, 3.0))[lid]
    milk = np.isin(c.mid, (ID_COVER, ID_WAX))
    c.shade[milk] *= (1.0 + 0.014 * atlas.noise(c, 7, 26.0))[milk]
    # one season outdoors: soil thrown up at the foot, rain marks under the lid
    w = weathering.Weather(c, clean=(ID_HOLE,), steel=())
    w.grime(0.03)
    w.add("D", 0, SIZE, 0, row(0.06), lambda Y, X, nz: 0.50 * np.exp(-np.maximum(Y - BAND_Y, 0) / (0.013 * PPM))
          * (0.6 + 0.4 * nz("blotch")), (ID_WAX,))
    w.add("D", 0, SIZE, row(0.05), row(Z_LID), lambda Y, X, nz: 0.13 * np.exp(-(row(Z_LID) - Y) / (0.030 * PPM))
          * (0.35 + 0.65 * nz("runs")), (ID_COVER, ID_WAX))
    w.add("D", 0, SIZE, row(Z_LID), top, lambda Y, X, nz: 0.12 * nz("blotch"), (ID_LID,))
    c.pad()
    return c


# The light, linear RGB: never neutral, which is what tells a luminous
# fixture from a window's grey mask.
FLAME, GLOW, DEEP = np.array((1.0, 0.80, 0.40)), np.array((1.0, 0.50, 0.145)), np.array((0.62, 0.185, 0.028))


def light(c):
    """The lit candle on the band: the flame's soft shape three times round,
    so that one faces any viewer, and one -Y; the cover glowing round it; the wax warm
    below, fading to the foot; the lid's holes."""
    n = SIZE * c.ss
    ys, xs = (np.arange(n) + 0.5) / c.ss, (np.arange(n) + 0.5) / c.ss
    Y, X = np.meshgrid(ys, xs, indexing="ij")
    z = (Y - BAND_Y) / PPM
    s = ((X / SIZE * 3.0 + 0.25) % 1.0 - 0.5) / 3.0 * 2.0 * math.pi * R_FOOT  # metres from the nearest flame's axis
    below, above = np.exp(-np.maximum(Z_FLAME - z, 0) / 0.050), np.exp(-(np.maximum(z - Z_FLAME, 0) / 0.050) ** 2)
    glow = below * above * (0.80 + 0.20 * np.exp(-(s / 0.020) ** 2))
    warm = atlas.smoothstep(0.15, 0.75, glow)[..., None]
    rgb = (DEEP * (1 - warm) + GLOW * warm) * (0.16 + 0.68 * glow)[..., None]
    rgb *= (1.0 - 0.18 * np.exp(-((z - Z_WAX) / 0.0025) ** 2))[..., None]
    u = np.clip((z - (Z_FLAME - 0.016)) / 0.042, 0.0, 1.0)      # a teardrop, widest a third of the way up
    half = 0.0085 * np.sin(np.pi * u ** 0.62) ** 0.9 + 1e-5
    f = atlas.smoothstep(1.35, 0.35, np.abs(s) / half)[..., None] * ((u > 0) & (u < 1))[..., None]
    rgb = rgb * (1 - f) + FLAME * f
    hole = c.mid == ID_HOLE
    out = np.where(np.isin(c.mid, (ID_COVER, ID_WAX))[..., None], rgb, 0.0)
    out = np.where(hole[..., None], GLOW * 0.60, out)
    out[Y > row(Z_RIM) + 6] = 0.0
    x, y, w, h = PATCHES["foot"]
    out[(Y > y - 8) & (X > x - 12) & (X < x + w + 12)] = 0.0
    return atlas.linear_to_srgb(atlas.box(out.astype(np.float32), c.ss))


def check_layout():
    rects = {"patch_" + k: r for k, r in PATCHES.items()}
    rects["crown"] = (DISC[0] - DISC_R, DISC[1] - DISC_R, 2 * DISC_R, 2 * DISC_R)
    bad = atlas.region_problems(rects, SIZE, bands_top=row(Z_RIM) + 6)
    if not Z_WAX < Z_FLAME < Z_LID < Z_HOLES - R_HOLE < Z_HOLES + R_HOLE < Z_RIM < Z_TOP:
        bad.append("the candle's heights are out of order")
    return bad


def export(out_dir):
    bad = check_layout()
    if bad:
        raise ValueError("atlas layout: " + "; ".join(bad))
    c = paint()
    os.makedirs(out_dir, exist_ok=True)
    cav = atlas.cavity(c, radius_px=2.0, depth_m=0.004)
    c.weather.dust(cav, (ID_LID, ID_COVER, ID_WAX), amount=0.10)
    lut = np.zeros((256, 3), np.float32)
    for i, col in COLOUR.items():
        lut[i] = col
    path = os.path.join(out_dir, ASSET)
    return [atlas.save(atlas.albedo(c, lut, grime=0.15 * cav), "%s_albedo_%s.png" % (path, DEFAULT_VARIANT)),
            atlas.save(atlas.orm(c, SURFACE, 0.03 * atlas.noise(c, 13, 20.0), 0.4 * cav), path + "_orm.png"),
            atlas.save(atlas.normal_map(c, soften_px=1.0), path + "_normal.png"),
            atlas.save(light(c), path + "_emission.png")]


if __name__ == "__main__":
    if sys.argv[1:] == ["export"]:
        for p in export(os.path.join(HERE, "export")):
            print(p)
    else:
        print(__doc__)
