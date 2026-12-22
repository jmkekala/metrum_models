# SPDX-License-Identifier: GPL-3.0-or-later

"""Texture set of hakekasa_kuljetin, and the numbers its mesh shares.

    python3 facade_atlas.py export

writes export/: an albedo per colour, and one ORM, normal map and emission
mask for both of them. build.py imports this module, so the layout and the
pile's form are stated here once: the slab's picture has the chips that lie
scattered round the very foot the mesh has.

Build frame: x along the front from its left end, 0..30.8; y from the front
plane back, 0..17.8; z up.

The sheet: two bands the width of the atlas that wrap in U (the belt
galleries' casing with its windows, and the push wall's concrete, V their
height); over them the slab and the pile from above, each one picture; then
the houses' ribbed sheet, whose V hangs from the roof's edge, single pictures
and flat cells. The set's painters are scripts/mill_kit.py's.
"""

import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "scripts"))
import atlas  # noqa: E402
import mill_kit as MK  # noqa: E402
import weathering  # noqa: E402
from mill_kit import ATLAS, LIT_FACTOR, PAD, PPM, bled, size  # noqa: E402,F401

ASSET = "hakekasa_kuljetin"
DEFAULT_VARIANT = "white_grey"
VARIANTS = MK.PULP
XE, YE = 30.8, 17.8

# ================================================================== the pile
# An oblong cone: its crest runs from under the belt's head to the right,
# falling, and chips lie at one angle down from it on every side
CREST = ((10.0, 10.55, 6.9), (15.6, 10.3, 5.1))
TAN = 0.7813                                    # 38 degrees
SKIRT, SKIRT_Z = 0.95, 0.30                     # the trodden foot: its width past the cone, its thickness
WALL_FACE = 17.15                               # the push wall's face behind it
Z_WALL = 2.5


def wave(x, y, seed=0.0):
    """A smooth unevenness, about -1 to 1, the same for every tier."""
    return (0.42 * np.sin(1.25 * x + 0.7 * y + seed) + 0.30 * np.sin(2.3 * x - 1.7 * y + 2.1 * seed)
            + 0.38 * np.sin(0.55 * x + 1.55 * y + 0.7 * seed))


def cone(x, y):
    """The bare cone's height over the ground, negative outside its foot."""
    (ax, ay, az), (bx, by, bz) = CREST
    out = np.full(np.broadcast(x, y).shape, -99.0)
    for t in np.linspace(0.0, 1.0, 9):
        d = np.hypot(x - ax - (bx - ax) * t, y - ay - (by - ay) * t)
        out = np.maximum(out, az + (bz - az) * t - TAN * d)
    return out


def height(x, y):
    """The pile's surface over the ground; it ends where this is zero."""
    c = cone(x, y)
    rough = 0.30 * wave(x, y) * np.clip(c / 1.2, 0.0, 1.0) * np.clip((7.2 - c) / 1.5, 0.0, 1.0)
    width = SKIRT * (1.0 + 0.45 * wave(0.8 * x, 0.8 * y, 3.0))
    return np.maximum(c + rough, SKIRT_Z * (1.0 + c / TAN / width))


REFUSE = (26.6, 14.4, 1.9, 1.15)                # the heap of bark and splinters: middle, radius, height

# ==================================================================== houses
WIN, WIN_D, CASE = (1.2, 1.2), 0.12, 0.08
OPEN_X = (16.75, 20.85)                         # the wood's way in, on the plane y = 0
OPEN_Z = (2.55, 5.25)
HOUSE_X, HOUSE_Z = (16.4, 21.2), (1.7, 6.1)     # the house round it
CULVERT = (7.0, 10.0, 2.4)                      # the way out, on the plane x = XE: y, y, top
CASING_H = 1.35                                 # a gallery's side
PANE = (0.9, 0.5)                               # its windows, one every 4 m

# ==================================================================== layout
CASE_Y0 = 6.0
CONC_Y0 = CASE_Y0 + CASING_H * PPM + 12.0
_Y = float(np.ceil(CONC_Y0 + Z_WALL * PPM + 10.0))
SLAB_P, PILE_P, PILE_X, PILE_Y = 17.0, 28.0, (0.1, 23.5), (0.3, 17.25)
R, _t0 = MK.shelves([{"slab": size(YE, XE, SLAB_P),
                      "pile": size(PILE_X[1] - PILE_X[0], PILE_Y[1] - PILE_Y[0], PILE_P)}], _Y)
SHEET_H, SHEET_P, FASCIA = 5.2, 34.0, 0.35      # the houses' sheet: U at 64 px/m, V at SHEET_P
_e = 2 * CASE
_x = 6.0
R["sheet"] = (_x, _t0, 6.4 * PPM, SHEET_H * SHEET_P, PPM)
_x += R["sheet"][2] + 8.0
_r, _t1 = MK.shelves([{"win": size(WIN[0] + _e, WIN[1] + _e), "louvre": size(1.6 + _e, 1.0 + _e),
                       "drive": size(1.4, 1.0)},
                      {"inlet": size(HOUSE_X[1] - HOUSE_X[0], HOUSE_Z[1] - HOUSE_Z[0], 14.0),
                       "mouth": size(CULVERT[1] - CULVERT[0], CULVERT[2], 24.0),
                       "refuse": size(4.0, 2.6, 28.0)}], _t0, x=_x)
R.update(_r)
PATCHES = MK.patch_row(("edge", "wall", "dark", "steel", "steeld", "conc", "conct", "rail", "lamp", "grate"),
                       R["pile"][1] + R["pile"][3] + 12, x=R["pile"][0] + 2)
PATCHES.update(MK.patch_row(("reveal", "soffit", "roof", "chips", "bark", "clad", "door"),
                            R["pile"][1] + R["pile"][3] + 12, x=R["pile"][0] + 226))
_TOP = _t0 + SHEET_H * SHEET_P
PIPE_STRIP = (_TOP + 11.0, _TOP + 19.0)         # the ladder's and the rails' paint, full rows

# ================================================================= materials
ID_CHIP, ID_FLECK, ID_REFUSE = 1, 2, 3
SURFACE = {ID_CHIP: (0.92, 0.0), ID_FLECK: (0.95, 0.0), ID_REFUSE: (0.95, 0.0)}
FIXED = {ID_CHIP: (202, 174, 130), ID_FLECK: (108, 78, 56), ID_REFUSE: (98, 80, 62)}


# ================================================================== painters
def paint_casing(c):
    """A belt gallery's side: ribbed sheet between two flashings, its joints
    and a small window every 4 m."""
    y0, h = CASE_Y0, CASING_H * PPM
    MK.ribs(c, 0, ATLAS, y0 - PAD, y0 + h + PAD)
    c.paint(0, ATLAS, y0 - PAD, y0 + 9.0, MK.ID_EDGE, 0.96, 0.95, height=0.05)
    c.paint(0, ATLAS, y0 + h - 6.0, y0 + h + PAD, MK.ID_EDGE, 1.0, 1.0, height=0.05)
    c.mul(0, ATLAS, y0 + h - 8.0, y0 + h - 6.0, 0.72, ao=0.75)
    w, q = PANE[0] * PPM / 2, PANE[1] * PPM
    for i in range(4):
        x = i * 256.0
        c.paint(x, x + 2.5, y0 + 9.0, y0 + h - 6.0, MK.ID_WALL, 0.78, 0.9, height=0.045)
        c.paint(x + 253.5, x + 256.0, y0 + 9.0, y0 + h - 6.0, MK.ID_WALL, 0.78, 0.9, height=0.045)
        m, lo = x + 128.0, y0 + 32.0
        c.paint(m - w - 5, m + w + 5, lo - 5, lo + q + 5, MK.ID_EDGE, 1.0, 1.0, height=0.05)
        c.mul(m - w - 1.5, m + w + 1.5, lo - 1.5, lo + q + 1.5, 0.78, ao=0.8)
        MK.pane(c, m - w, m + w, lo, lo + q)


def chips(c, sy, sx, seed, fleck):
    """Loose wood chips over samples: a grain of single chips, clumps, broad
    unevenness, and flecks of bark, *fleck* their share (a number or a field)."""
    one, two = atlas.noise(c, seed, 1.0)[sy, sx], atlas.noise(c, seed + 1, 1.9, 1.2)[sy, sx]
    clump, broad = atlas.noise(c, seed + 2, 7.0)[sy, sx], atlas.noise(c, seed + 3, 46.0, 30.0)[sy, sx]
    n = 0.105 * one + 0.065 * two + 0.030 * clump + 0.040 * broad
    pick = atlas.noise(c, seed + 4, 0.85, 0.7)[sy, sx] + 0.35 * clump
    mark = pick > 2.55 - 9.0 * fleck
    return n, mark


def lay(c, sy, sx, on, n, mark, tone=1.0):
    c.mid[sy, sx] = np.where(on, np.where(mark, ID_FLECK, ID_CHIP), c.mid[sy, sx])
    c.shade[sy, sx] = np.where(on, np.clip(1.0 + n, 0.5, 1.35) * tone, c.shade[sy, sx])
    c.ao[sy, sx] = np.where(on, 1.0, c.ao[sy, sx])
    c.height[sy, sx] = np.where(on, 0.035 * n, c.height[sy, sx])


def metres(c, name, x0, y0):
    """Region *name*'s samples with the metres right and up of its corner."""
    x, y, _w, _h, p = R[name]
    sy, sx, Y, X = c.field(*bled(R[name]))
    a, b = np.broadcast_arrays((X - x) / p + x0, (Y - y) / p + y0)
    return sy, sx, a, b


def paint_pile(c):
    """The pile from above: chips, browner and full of bark where the loader
    has trodden the foot, paler where the belt drops them."""
    sy, sx, x, y = metres(c, "pile", PILE_X[0], PILE_Y[0])
    z = cone(x, y)
    foot = 1.0 - atlas.smoothstep(-0.2, 1.7, z + 0.5 * wave(1.7 * x, 1.7 * y, 5.0))
    n, mark = chips(c, sy, sx, 60, 0.035 + 0.060 * foot)
    slide = 0.045 * np.sin(5.2 * np.arctan2(y - CREST[0][1], x - 12.8) * 3.0 + 1.6 * wave(x, y, 2.0)) \
        * np.clip(z / 2.0, 0.0, 1.0)
    fresh = 0.07 * atlas.smoothstep(4.6, 6.6, z)
    lay(c, sy, sx, np.full(x.shape, True), n + slide, mark, 1.0 + fresh - 0.17 * foot)


def paint_refuse(c):
    sy, sx, _x, _y = metres(c, "refuse", 0.0, 0.0)
    n, mark = chips(c, sy, sx, 80, 0.0)
    c.mid[sy, sx] = np.where(mark, ID_CHIP, ID_REFUSE)
    c.shade[sy, sx] = np.clip(1.0 + 1.7 * n, 0.45, 1.4)
    c.height[sy, sx] = 0.04 * n


def paint_slab(c):
    """The yard from above, U along the depth and V along the front: cast
    fields, the loader's tracks, and chips strewn round the foot, under the
    galleries and where the culvert comes out of the pile."""
    sy, sx, y, x = metres(c, "slab", 0.0, 0.0)
    X, Y, w, h, p = R["slab"]
    c.paint(*bled(R["slab"]), MK.ID_CONC, 0.92, 1.0, height=0.0)
    for i in range(4):
        for j in range(7):
            c.mul(X + i * w / 4, X + (i + 1) * w / 4, Y + j * h / 7, Y + (j + 1) * h / 7,
                  1.0 + 0.10 * (float(atlas.hash_unit(51, i, j)) - 0.5))
    for i in range(1, 4):
        c.mul(X + i * w / 4 - 0.5, X + i * w / 4 + 0.5, Y - PAD, Y + h + PAD, 0.70, ao=0.8)
    for j in range(1, 7):
        c.mul(X - PAD, X + w + PAD, Y + j * h / 7 - 0.5, Y + j * h / 7 + 0.5, 0.70, ao=0.8)
    blot, fine = atlas.noise(c, 52, 11.0)[sy, sx], atlas.noise(c, 53, 0.9)[sy, sx]
    track = np.zeros(x.shape)
    for r0, (mx, my) in ((3.4, (26.4, 13.4)), (5.3, (26.8, 14.6)), (10.6, (15.5, 9.4)), (12.4, (15.8, 9.0))):
        r = np.hypot(x - mx, y - my) + 0.18 * wave(0.4 * x, 0.4 * y, r0)
        for s in (-0.95, 0.95):                 # a loader turning between the pile and the refuse
            track = np.maximum(track, np.clip(1.0 - np.abs(r - r0 - s) / 0.34, 0.0, 1.0))
    c.shade[sy, sx] *= 1.0 - 0.17 * track * (0.7 + 0.3 * np.tanh(blot))
    away = -cone(x, y) / TAN - SKIRT            # metres outside the foot
    thick = 1.05 - away / 1.5
    under = 1.0 - np.abs(y - 5.3 - (27.5 - x) * 0.2955) / 1.3
    thick = np.maximum(thick, np.where(x < 27.5, 0.62 * under, 0.0))
    thick = np.maximum(thick, np.where(x > 16.0, 0.60 - np.abs(np.abs(y - 8.5) - 1.5) / 1.1, 0.0))
    ax, ay, ar, _h = REFUSE
    near = np.hypot(x - ax, y - ay)
    thick = np.maximum(thick, 0.9 - (near - ar) / 1.0)
    on = 0.30 * blot + 0.95 * fine < 4.4 * (thick - 0.58)
    n, mark = chips(c, sy, sx, 70, 0.10)
    lay(c, sy, sx, on, n, mark | (near < ar + 0.8), 0.86)


def paint_sheet(c):
    """The houses' ribbed sheet, a flashing at the top of its 5.2 m."""
    x, y, w, h, _p = R["sheet"]
    MK.ribs(c, x - PAD, x + w + PAD, y - PAD, y + h + PAD, x_ref=x)
    k = y + h - FASCIA * SHEET_P
    c.mul(x - PAD, x + w + PAD, k - 2.0, k, 0.72, ao=0.75)
    c.paint(x - PAD, x + w + PAD, k, y + h + PAD, MK.ID_EDGE, 1.0, 1.0, height=0.05)


def paint_louvre(c):
    a, b, lo, hi = MK.casing(c, R["louvre"], CASE)
    c.paint(a, b, lo, hi, MK.ID_DARK, 1.2, 0.6, height=-0.02)
    for i in range(7):
        z = lo + (i + 0.35) * (hi - lo) / 7
        c.paint(a, b, z, z + 5.0, MK.ID_EDGE, 0.80, 0.8, height=0.0)


def paint_drive(c):
    """The belt drive's motor and gear, from the side."""
    x, y, w, h, _p = R["drive"]
    c.paint(*bled(R["drive"]), MK.ID_STEEL, 0.90, 0.95, height=0.0)
    for i in range(9):
        c.mul(x + 6 + i * 5, x + 8 + i * 5, y + 10, y + h - 8, 0.60, ao=0.7)
    c.mul(x + 54, x + 56, y - PAD, y + h + PAD, 0.55, ao=0.7)
    c.disc(x + 71, y + h / 2, 11, MK.ID_STEEL, 0.70, 0.8, height=0.02)
    c.disc(x + 71, y + h / 2, 4, MK.ID_DARK, 1.5, 0.8, height=0.03)


def paint_mouths(c):
    """The two shared planes: the wood's way in within the house's front, and
    the chips' way out in the culvert's end."""
    x, y, _w, _h, p = R["inlet"]
    c.paint(*bled(R["inlet"]), MK.ID_WALL, 0.94, 0.95, height=0.0)
    a, b = x + (OPEN_X[0] - HOUSE_X[0]) * p, x + (OPEN_X[1] - HOUSE_X[0]) * p
    lo, hi = y + (OPEN_Z[0] - HOUSE_Z[0]) * p, y + (OPEN_Z[1] - HOUSE_Z[0]) * p
    c.paint(a - 3, b + 3, lo - 3, hi + 3, MK.ID_EDGE, 1.0, 1.0)
    c.paint(a, b, lo, hi, MK.ID_DARK, 1.0, 0.6)
    x, y, w, h, p = R["mouth"]
    c.paint(*bled(R["mouth"]), MK.ID_CONC, 1.05, 1.0, height=0.0)
    c.paint(x + 0.3 * p, x + w - 0.3 * p, y + 0.3 * p, y + h - 0.3 * p, MK.ID_DARK, 1.0, 0.6)


# ==================================================================== checks
def check_regions():
    rects = {k: v[:4] for k, v in R.items()}
    rects.update({"patch_" + k: r for k, r in PATCHES.items()})
    bad = atlas.region_problems(rects, ATLAS, bands_top=CONC_Y0 + Z_WALL * PPM)
    if PIPE_STRIP[1] + 6 > ATLAS or _t1 - 6 > PIPE_STRIP[0] - 8:
        bad.append("the pipe strip leaves the sheet or meets a picture")
    if bad:
        raise ValueError("atlas layout: " + "; ".join(bad))


# =================================================================== weather
def weather(c):
    """Wet concrete, runs under the flashings, wood dust on the casings, some
    rust on the steel."""
    M = MK
    w = weathering.Weather(c, clean=(M.ID_LAMP, M.ID_GLASS, ID_CHIP, ID_FLECK, ID_REFUSE),
                           steel=(M.ID_STEEL, M.ID_RAIL))
    w.grime(0.05)
    w.fade((M.ID_WALL, M.ID_EDGE), 0.08, 0.02)
    w.wash((M.ID_WALL,), 0.014)
    w.plinth(0, ATLAS, CONC_Y0, CONC_Y0 + Z_WALL * PPM, (M.ID_CONC,))
    w.splash(0, ATLAS, CONC_Y0, CONC_Y0 + 1.6 * PPM, (M.ID_CONC,), 0.30, 0.45, 0.22, 0.6)
    w.runs(0, ATLAS, CASE_Y0 + 9, CASE_Y0 + CASING_H * PPM - 6, (M.ID_WALL,), 0.16, 40.0)
    x, y, rw, rh, _p = R["sheet"]
    w.runs(x - PAD, x + rw + PAD, y - PAD, y + rh - FASCIA * SHEET_P, (M.ID_WALL,), 0.16, 60.0)
    w.add("D", *bled(R["slab"]), lambda Y, X, nz: 0.06 + 0.16 * nz("blotch"), (M.ID_CONC,))
    w.add("R", *bled(R["drive"]), lambda Y, X, nz: 0.12 * nz("speck"), (M.ID_STEEL,))


# ================================================================== painting
def paint(ss=atlas.SS):
    """Paint once: ids, shade, AO and height. Colour comes later, per variant."""
    check_regions()
    c = atlas.Canvas(ATLAS, ss, PPM)
    paint_casing(c)
    MK.concrete(c, CONC_Y0, Z_WALL * PPM, holes=(0.4, 1.1, 1.9), joints=(1.5,))
    paint_slab(c)
    paint_pile(c)
    paint_refuse(c)
    paint_sheet(c)
    MK.window(c, R["win"], CASE, 2)
    paint_louvre(c)
    paint_drive(c)
    paint_mouths(c)
    spec = dict(MK.PATCH_SPEC, chips=(ID_CHIP, 0.92, 1.0), bark=(ID_REFUSE, 0.9, 1.0), grate=(MK.ID_CAB, 0.52, 0.85))
    atlas.paint_patches(c, PATCHES, {n: spec[n] for n in PATCHES})
    c.paint(0, ATLAS, PIPE_STRIP[0] - 6, PIPE_STRIP[1] + 6, MK.ID_RAIL, 1.0, 1.0, height=0.0)
    MK.grain(c)
    weather(c)
    c.pad()
    return c


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "export":
        for f in MK.export(ASSET, os.path.join(HERE, "export"), paint(), VARIANTS, SURFACE, FIXED):
            print(f)
    else:
        print(__doc__)
