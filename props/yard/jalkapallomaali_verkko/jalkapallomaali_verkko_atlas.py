# SPDX-License-Identifier: GPL-3.0-or-later

"""jalkapallomaali_verkko: the schoolyard football goal's dimensions, atlas,
net and textures.

The numbers build.py builds from and the pixels they are painted into live
here together. Write the textures, from the repository root, before the
Blender build reads them:

    python3 props/yard/jalkapallomaali_verkko/jalkapallomaali_verkko_atlas.py export
    python3 props/yard/jalkapallomaali_verkko/jalkapallomaali_verkko_atlas.py coverage

Two texture sets: the frame's opaque 512 atlas at 64 texels/m, and the net's
512 cutout tile (CLAUDE.md, Texture Requirements, Cutouts), an even square
mesh that repeats in U and V.

Build frame: metres, Z up, the mouth toward -Y with the posts on y = 0, the
origin on the ground midway between them.
"""

import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
SCRIPTS = os.path.normpath(os.path.join(HERE, "..", "..", "..", "scripts"))
if SCRIPTS not in sys.path:
    sys.path.insert(0, SCRIPTS)
import atlas  # noqa: E402
import weathering  # noqa: E402
import yard_timber as YT  # noqa: E402

ASSET = "jalkapallomaali_verkko"

# ================================================================ geometry
OPEN_W, OPEN_H = 3.00, 2.00               # inside the posts, under the crossbar
POST_R = 0.040
POST_X, BAR_Z = OPEN_W / 2 + POST_R, OPEN_H + POST_R
STUB_Y = 0.42                             # the stays run level this far, then slope down
DEPTH = 0.96                              # the rear ground bar's axis
STAY_R, GROUND_R = 0.024, 0.030
NET_T = 0.0015                            # half the net slab's thickness
SAG = 0.055                               # the net's roof between the stays, at mid-width

# =============================================================== the frame
ID_WHITE, ID_SCUFF = 1, 2
SURFACE = {ID_WHITE: (0.48, 0.0), ID_SCUFF: (0.70, 0.0)}
VARIANTS = {"white": {ID_WHITE: (206, 207, 201)}}
DEFAULT_VARIANT = "white"
FIXED = {ID_SCUFF: (178, 178, 172)}

# the posts and crossbar are one length of "bar", from the ground at one foot
# (U = 0) round to the other
BAR_LENGTH = 2 * BAR_Z + 2 * POST_X
SHEET = YT.Sheet(strips={"bar": (0.25, 0.0, ID_WHITE), "tube": (0.17, 0.0, ID_WHITE)},
                 rects={}, patches=("metal",))
m = SHEET.m

# ================================================================= the net
NET = 512                                 # the tile, as large as the atlas
CELL_PX, CELL_M = 32, 0.110               # one mesh
NET_PPM = CELL_PX / CELL_M                # 290.9 texels/m
# A cord 2.6 texels wide, 8.9 mm where a real one is about 4 mm. It lies
# inside one column of the mip 2 and mip 3 grids (OFFSET_PX), so those mips
# keep it whole. Its width swells and thins by DITHER, an ordered pattern
# over DITHER_PX cells: past mip 4, where a texel is wider than half a mesh
# and the alpha is only the cords' density, that keeps some of the net on
# either side of the cutoff, where an even mesh would go out all at once.
CORD_PX, OFFSET_PX = 2.6, 1.5
DITHER, DITHER_PX = 0.4, 64
CUTOFF = 0.163                            # from coverage_report(): just over the mean alpha
ID_CORD = 1
NET_SURFACE = {ID_CORD: (0.85, 0.0)}
NET_COLOUR = {ID_CORD: (204, 204, 196)}
HOLE_UV = (OFFSET_PX + CELL_PX / 2.0,) * 2    # the middle of a mesh: alpha 0


def bayer(n):
    """The n x n ordered-dither matrix, n a power of two, -0.5..0.5."""
    b = np.zeros((1, 1))
    while b.shape[0] < n:
        b = np.block([[4 * b, 4 * b + 2], [4 * b + 3, 4 * b + 1]])
    return (b + 0.5) / b.size - 0.5


def cord_width(Y, X):
    """The cords' width in texels: the dither's levels at the DITHER_PX
    cells' centres, interpolated and wrapping, so that no cord steps."""
    n = NET // DITHER_PX
    b = bayer(n)
    v, u = Y / DITHER_PX - 0.5, X / DITHER_PX - 0.5
    j, i = np.floor(v).astype(int), np.floor(u).astype(int)
    fv, fu = v - j, u - i
    d = ((b[j % n, i % n] * (1 - fu) + b[j % n, (i + 1) % n] * fu) * (1 - fv)
         + (b[(j + 1) % n, i % n] * (1 - fu) + b[(j + 1) % n, (i + 1) % n] * fu) * fv)
    return CORD_PX * (1.0 + 2.0 * DITHER * d)


def paint_net(ss=atlas.SS):
    """The net's canvas and its alpha, taken before pad() fills the holes
    with the nearest cord's colour."""
    c = atlas.Canvas(NET, ss, NET_PPM)
    sy, sx, Y, X = c.field(0, NET, 0, NET)

    def off(q):
        t = (q - OFFSET_PX) / CELL_PX
        return np.abs(t - np.round(t)) * CELL_PX
    du, dv, w = off(X), off(Y), cord_width(Y, X)
    knot = np.hypot(du, dv) <= 0.8 * w
    cord = (du <= w / 2) | (dv <= w / 2) | knot
    c.mid[sy, sx] = np.where(cord, ID_CORD, atlas.UNPAINTED)
    twist = 0.95 + 0.05 * np.sin((X + Y) * 2.0 * np.pi / 4.0)
    c.shade[sy, sx] = np.where(knot, 0.90, twist).astype(np.float32)
    c.ao[sy, sx] = 0.95
    alpha = atlas.coverage(c, (ID_CORD,))
    c.pad()
    return c, alpha


def coverage_report(levels=6, cutoffs=(0.15, CUTOFF, 0.20, 0.25, 0.33, 0.5)):
    """The share of the net the alpha test keeps at each mip of a
    box-filtered chain, sampled bilinearly, per cutoff."""
    import verkkoaita
    alpha = paint_net()[1]
    rows = ["mean alpha %.4f" % alpha.mean()]
    for cut in cutoffs:
        a, kept = alpha, []
        for lv in range(levels + 1):
            kept.append("%d:%.0f%%" % (lv, 100.0 * (verkkoaita.bilinear(a) >= cut).mean()))
            a = a.reshape(a.shape[0] // 2, 2, -1, 2).mean(axis=(1, 3))
        rows.append("cutoff %.3f  %s" % (cut, " ".join(kept)))
    return rows


# ================================================================ painting
def paint(ss=atlas.SS):
    c = atlas.Canvas(SHEET.size, ss, SHEET.ppm)
    n = c.size
    for k, name in enumerate(SHEET.strips):
        y0, h = SHEET.rows[name]
        c.paint(0, n, y0, y0 + h, mid=ID_WHITE, shade=1.0, ao=1.0)
        sl = c.sl(0, n, y0, y0 + h)
        c.shade[sl] *= (1.0 + 0.02 * atlas.noise(c, 41 + k, 3.0, 2.0)[sl]).astype(np.float32)
        # the ball's and the boots' scuffs
        rub = atlas.noise(c, 51 + k, 5.0, 1.2)[sl]
        c.mid[sl][rub > 2.3] = ID_SCUFF
    atlas.paint_patches(c, SHEET.patches, {"metal": (ID_WHITE, 0.9, 1.0)})
    weather(c)
    c.pad()
    return c


def weather(c):
    """Lightly worn: a little dirt all over, more at both posts' feet and on
    the tubes that lie in the grass and gravel, a trace of rust."""
    w = weathering.Weather(c)
    w.grime(0.02)
    n = c.size
    for name, dirt in (("bar", 0.05), ("tube", 0.10)):
        y0, h = SHEET.rows[name]
        w.add("D", 0, n, y0, y0 + h, lambda Y, X, nz, d=dirt: d * (0.4 + 0.6 * nz("blotch")),
              (ID_WHITE,))
        w.add("R", 0, n, y0, y0 + h, lambda Y, X, nz: 0.12 * np.clip(nz("blotch") - 0.65, 0, 1),
              (ID_WHITE,))
    y0, h = SHEET.rows["bar"]
    for u0, u1, foot in ((0, m(0.45), 0.0), (m(BAR_LENGTH - 0.45), m(BAR_LENGTH), m(BAR_LENGTH))):
        w.add("D", u0, u1, y0, y0 + h, lambda Y, X, nz, f=foot: 0.30 * np.clip(
            1 - np.abs(X - f) / m(0.45), 0, 1) * (0.4 + 0.6 * nz("blotch")), (ID_WHITE,))
    return w


def check_layout():
    out = SHEET.problems()
    if m(BAR_LENGTH) > SHEET.size:
        out.append("the posts and crossbar outrun their strip")
    if NET != SHEET.size:
        out.append("the net's tile is not the atlas's size, which build.py's UVs assume")
    if NET % CELL_PX or NET % DITHER_PX:
        out.append("the mesh does not tile")
    if not 0.0 <= OFFSET_PX - CORD_PX / 2 and OFFSET_PX + CORD_PX / 2 <= 4.0:
        out.append("a cord leaves its mip 2 column")
    return out


def export(out_dir):
    """The frame's maps (yard_timber.export()), then the net's."""
    out = YT.export(sys.modules[__name__], out_dir)
    c, alpha = paint_net()
    t = np.zeros((256, 3), np.float32)
    for i, col in NET_COLOUR.items():
        t[i] = col
    maps = {"cutout_albedo_" + v: atlas.cutout(atlas.albedo(c, t), alpha) for v in VARIANTS}
    maps["cutout_orm"] = atlas.orm(c, NET_SURFACE)
    return out + [atlas.save(arr, os.path.join(out_dir, "%s_%s.png" % (ASSET, key)))
                  for key, arr in maps.items()]


if __name__ == "__main__":
    if sys.argv[1:] == ["export"]:
        for p in export(os.path.join(HERE, "export")):
            print(p)
    elif sys.argv[1:] == ["coverage"]:
        print("\n".join(coverage_report()))
    else:
        YT.run(sys.modules[__name__], HERE)
