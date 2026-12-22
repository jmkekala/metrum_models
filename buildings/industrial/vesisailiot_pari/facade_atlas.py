# SPDX-License-Identifier: GPL-3.0-or-later

"""Texture set of vesisailiot_pari, and the numbers its mesh shares.

    python3 facade_atlas.py export

writes export/: an albedo per colour, and one ORM, normal map and emission
mask for all of them. build.py imports this module, so the plan and the layout
are stated here once.

Build frame: x to the right along the front, y back, z up; the origin midway
between the two tanks' middles. Each tank also has its own frame, u from its
middle toward its ladder and v to the left of that, in which its roof is
painted, so one picture serves both and they stand turned differently.

The sheet: the tanks' cast wall as a band three times round; over it at the
left a roof from above, at the right the valve house's boards, its front and
its rear wall whole for the last tier, the door, the louvre and the felt; on
top the roofs' edge flashing, three times round too, and the ladders' steel.
The painters are scripts/mill_kit.py's and scripts/basin_kit.py's.
"""

import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "scripts"))
import atlas  # noqa: E402
import basin_kit as BK  # noqa: E402
import door_floor as DF  # noqa: E402
import mill_kit as MK  # noqa: E402
import weathering  # noqa: E402
from mill_kit import ATLAS, LIT_FACTOR, PAD, PPM, bled, size  # noqa: E402,F401

ASSET = "vesisailiot_pari"
DEFAULT_VARIANT = "greyed_pine"
VARIANTS = MK.WATER

# ================================================================== the tanks
CX = 8.25                                       # the tanks' middles at x = -CX and +CX, y = 0
R_WALL, R_EDGE, R_SLAB = 6.50, 6.60, 6.70       # the wall, the roof's flashing, the slab under it all
Z_SLAB, Z_WALL, Z_EDGE = 0.20, 4.34, 4.60       # tops of the slab, of the bare wall, of the flashing
PEAK_R, Z_PEAK = 0.55, 4.96                     # the roof falls from its middle to the edge
RIM = 0.17                                      # how far in the flashing covers the roof
HATCH = (4.75, 0.0, 0.55)                       # on the roof, u, v and half its side
VENTS = ((0.0, 0.0), (-3.7, 1.05))              # u, v
MAT = (5.42, R_EDGE, -1.20, 1.20)               # the non-slip mat at the ladder's head: u, u, v, v

# ================================================================== the house
HX, HY0, HY1, H = 1.5, -4.4, -1.4, 2.8          # x from -HX to HX, y, its walls' top
HOUSE_FOOT, COPING, CASE = 0.25, 0.20, 0.08
ENTRY, ENTRY_D = (1.0, 2.1), 0.15
VENT = (0.8, 0.5)
CABINET = (2.12, 2.62, 0.85, 1.75)              # the switch cabinet on the front: s, s, z, z
# wall -> (its plan ends, the boards' metre at its start, [(picture, s, z)]):
# walked anticlockwise, s from the first end; an opening is centred on s
WALLS = {
    "front": ((-HX, HY0), (HX, HY0), 0.0, [("entry", 1.15, 0.0)]),
    "right": ((HX, HY0), (HX, HY1), 3.25, []),
    "rear": ((HX, HY1), (-HX, HY1), 1.5, [("vent", 1.5, 1.75)]),
    "left": ((-HX, HY1), (-HX, HY0), 3.0, []),
}
SIZES = {"entry": ENTRY, "vent": VENT}


def length(name):
    (ax, ay), (bx, by) = WALLS[name][:2]
    return abs(bx - ax) + abs(by - ay)


def hole(name, s, z):
    """The rect a picture covers on its wall, its casing included."""
    w, h = SIZES[name]
    return (s - w / 2 - CASE, s + w / 2 + CASE, z - (0.0 if name == "entry" else CASE), z + h + CASE)


# ==================================================================== layout
WRAPS = 3                                       # how often a band goes round a tank
WALL_Y0 = 6.0
ROOF_P = 44.0
_Y = float(np.ceil(WALL_Y0 + Z_WALL * PPM + 10.0))
_e = 2 * CASE
_d = 2 * R_EDGE + 0.06
R = {"roof": (6.0, _Y, _d * ROOF_P, _d * ROOF_P, ROOF_P)}
_x = 6.0 + float(np.ceil(_d * ROOF_P)) + 9.0
_r, _y = MK.shelves([{"boards": size(6.25, H)},
                     {"far_front": size(3.0, H), "far_rear": size(3.0, H)},
                     {"entry": size(ENTRY[0] + _e, ENTRY[1] + CASE), "felt": size(3.0, 3.0, 40.0),
                      "vent": size(VENT[0] + _e, VENT[1] + _e)}], _Y, x=_x)
R.update(_r)
_px = R["vent"][0] + 2.0
_py = R["vent"][1] + R["vent"][3] + 12.0
R["fl_entry"] = (R["vent"][0] + R["vent"][2] + 8.0, R["vent"][1], *size(ENTRY[0], ENTRY_D + DF.T))
PATCHES = {}
for _i, _row in enumerate((("conc", "conct", "galv", "galvd", "dark", "cab"),
                           ("edge", "reveal", "soffit", "lamp", "steel", "rubber"))):
    PATCHES.update(MK.patch_row(_row, _py + 24.0 * _i, x=_px))
BANDS_TOP = WALL_Y0 + Z_WALL * PPM
FLASH_H = Z_EDGE - Z_WALL
FLASH_Y0 = _Y + float(np.ceil(_d * ROOF_P)) + 14.0
PIPE_STRIP = (FLASH_Y0 + FLASH_H * PPM + 16.0, FLASH_Y0 + FLASH_H * PPM + 28.0)
FLOOR = DF.Floor(R["fl_entry"][0], R["fl_entry"][1], ENTRY[0], ENTRY_D)


# ================================================================== painters
def paint_wall(c):
    """The cast wall: formwork 1.7 m wide in three lifts, its tie holes, and
    the shade under the roof's edge."""
    h = Z_WALL * PPM
    MK.concrete(c, WALL_Y0, h, holes=(0.40, 1.10, 1.85, 2.55, 3.30, 4.00), joints=(1.45, 2.90), tone=0.075)
    for i in range(3):                          # each lift a pour of its own
        a, b = WALL_Y0 + 1.45 * i * PPM, WALL_Y0 + 1.45 * (i + 1) * PPM
        c.mul(0, ATLAS, a if i else a - PAD, b if i < 2 else WALL_Y0 + h + PAD, (0.985, 1.015, 0.995)[i])
    for a, b, f, ao in ((2.0, 0.0, 0.74, 0.72), (5.0, 2.0, 0.90, 0.86)):
        c.mul(0, ATLAS, WALL_Y0 + h - a, WALL_Y0 + h - b + (PAD if b == 0.0 else 0.0), f, ao=ao)
    y = WALL_Y0 + Z_SLAB * PPM                  # behind the slab but on the last tier, which has it painted, sunlit
    c.paint(0, ATLAS, WALL_Y0 - PAD, y, MK.ID_CONC, 1.30, 1.0, height=0.0)
    c.mul(0, ATLAS, y, y + 1.6, 0.80, ao=0.8)


def paint_roof(c):
    """A tank's roof from above, u to the right: cast fields round a middle
    one, the dark flashing round its edge, and a non-slip mat between the
    ladder and the hatch. Nothing dark runs further in: a bar across the roof
    makes an open basin with its scraper bridge of it."""
    x, y, w, h, p = R["roof"]
    mx, my = x + w / 2, y + h / 2
    c.paint(*bled(R["roof"]), MK.ID_CONC, 1.05, 1.0, height=0.0)
    sy, sx, Y, X = c.field(*bled(R["roof"]))
    dx, dy = np.broadcast_arrays((X - mx) / p, (Y - my) / p)
    r, k = np.hypot(dx, dy), 12
    a = (np.arctan2(dy, dx) / (2.0 * np.pi) * k + 0.5) % k
    tone = np.array([1.0 + 0.06 * (float(atlas.hash_unit(37, i)) - 0.5) for i in range(k)])
    out = r > 2.6
    c.shade[sy, sx] *= np.where(out, tone[np.minimum(a.astype(int), k - 1)], 1.015)
    seam = np.minimum(a % 1.0, 1.0 - a % 1.0) * 2.0 * np.pi * r / k
    joint = (out & (seam < 0.013)) | (np.abs(r - 2.6) < 0.015)
    c.shade[sy, sx] *= np.where(joint, 0.70, 1.0)
    c.ao[sy, sx] *= np.where(joint, 0.8, 1.0)
    c.height[sy, sx] += np.where(joint, -0.006, 0.0)
    u0, u1, v0, v1 = MAT
    q = (mx + u0 * p, mx + u1 * p, my + v0 * p, my + v1 * p)
    c.paint(*q, MK.ID_ROOF, 1.30, 1.0, height=0.008)
    for v in (-0.4, 0.4):
        c.mul(q[0], q[1], my + v * p - 0.4, my + v * p + 0.4, 0.78)
    e = (HATCH[2] + 0.05) * p                   # the shade at the hatch's and the vents' feet
    c.mul(mx + HATCH[0] * p - e, mx + HATCH[0] * p + e, my - e, my + e, 0.72, ao=0.75)
    for u, v in VENTS:
        c.disc(mx + u * p, my + v * p, 0.30 * p, MK.ID_CONC, 0.72, 0.75, height=0.0)
    edge = r > R_EDGE - RIM
    c.mid[sy, sx] = np.where(edge, MK.ID_EDGE, c.mid[sy, sx])
    c.shade[sy, sx] = np.where(edge, 1.0, np.where(r > R_EDGE - RIM - 0.03, 0.80, 1.0) * c.shade[sy, sx])
    c.height[sy, sx] = np.where(edge, 0.012, c.height[sy, sx])


def paint_flashing(c):
    """The roofs' edge, a joint every 1.7 m, a drip along its foot."""
    y0, y1 = FLASH_Y0, FLASH_Y0 + FLASH_H * PPM
    c.paint(0, ATLAS, y0 - 7, y1 + 7, MK.ID_EDGE, 1.0, 1.0, height=0.0)
    c.mul(0, ATLAS, y0 - 7, y0 + 1.6, 0.80)
    for i in range(8):
        c.mul(i * 128.0, i * 128.0 + 1.0, y0 - 7, y1 + 7, 0.72, ao=0.85)


def paint_boards(c):
    """The valve house's boards over a cast foot, a dark coping on top."""
    x, y, w, h, p = R["boards"]
    x0, x1, k, t = x - PAD, x + w + PAD, y + HOUSE_FOOT * p, y + h - COPING * p
    MK.boards(c, x, x + w, k, y + h + PAD, seed=31)
    for a, b, q in ((x0, x, x), (x + w, x1, x + w - 1)):      # carried into the gutters
        c.paint(a, b, k, y + h + PAD, MK.ID_BOARD, 1.0, 1.0, height=0.0)
    c.lift(x0, x1, k, y + h + PAD, 0.04)
    c.paint(x0, x1, y - PAD, k, MK.ID_CONC, 0.92, 1.0, height=0.0)
    c.mul(x0, x1, k - 2.6, k, 0.64, ao=0.68)
    c.paint(x0, x1, t, y + h + PAD, MK.ID_EDGE, 1.0, 1.0, height=0.06)
    c.mul(x0, x1, t - 2.2, t, 0.70, ao=0.75)


def paint_vent(c):
    """A cased louvre."""
    a, b, lo, hi = MK.casing(c, R["vent"], CASE)
    c.paint(a, b, lo, hi, MK.ID_DARK, 1.2, 0.6, height=-0.02)
    for i in range(5):
        z = lo + (i + 0.3) * (hi - lo) / 5
        c.paint(a, b, z, z + 4.0, MK.ID_EDGE, 0.86, 0.8, height=0.0)


def paint_felt(c):
    """The house's roof from above."""
    x, y, w, h, p = R["felt"]
    c.paint(*bled(R["felt"]), MK.ID_ROOF, 1.0, 1.0, height=0.0)
    for i in range(3):
        c.mul(x + i * p, x + (i + 1) * p, y - PAD, y + h + PAD, 1.0 + 0.10 * (float(atlas.hash_unit(21, i)) - 0.5))
        c.mul(x + i * p, x + i * p + 0.8, y - PAD, y + h + PAD, 0.80)
    e = 0.17 * p                                # the coping, which only the last tier takes from here
    for q in ((x - PAD, x + w + PAD, y - PAD, y + e), (x - PAD, x + w + PAD, y + h - e, y + h + PAD),
              (x - PAD, x + e, y - PAD, y + h + PAD), (x + w - e, x + w + PAD, y - PAD, y + h + PAD)):
        c.paint(*q, MK.ID_EDGE, 1.0, 1.0, height=0.0)


def paint_far(c):
    """The house's front and rear wall whole, for the last tier."""
    def laid(name, a0, b0):
        x, y, _w, _h, p = R[name]
        return lambda s, z: (x + (s - a0) * p, y + (z - b0) * p)
    for n in ("front", "rear"):
        _p0, _p1, off, items = WALLS[n]
        rows = [((0.0, length(n), 0.0, H), laid("boards", -off, 0.0))]
        rows += [(hole(*i), laid(i[0], hole(*i)[0], hole(*i)[2])) for i in items]
        if n == "front":                        # what stands on it nearer by
            x, y, w, h = PATCHES["cab"]
            rows.append((CABINET, lambda s, z: (x + w / 2 + 0.0 * s, y + h / 2 + 0.0 * z)))
        MK.picture(c, R["far_" + n], rows)


# ==================================================================== checks
def check_regions():
    rects = {k: v[:4] for k, v in R.items()}
    rects.update({"patch_" + k: r for k, r in PATCHES.items()})
    bad = atlas.region_problems(rects, ATLAS, bands_top=BANDS_TOP)
    if max(y + h for _x, y, _w, h in rects.values()) + PAD > FLASH_Y0 - 7 or PIPE_STRIP[1] + 6 > ATLAS:
        bad.append("the top bands do not fit: %.0f to %.0f" % (FLASH_Y0, PIPE_STRIP[1]))
    if bad:
        raise ValueError("atlas layout: " + "; ".join(bad))


# =================================================================== weather
def weather(c):
    """Kept clean, but it stands out in the open: runs under the roof's edge,
    a splashed foot with a little green, dust on the roof, silvered boards."""
    M = MK
    w = weathering.Weather(c, clean=(M.ID_LAMP,), steel=(BK.ID_GALV, M.ID_STEEL, M.ID_HANDLE))
    conc, top = (M.ID_CONC,), WALL_Y0 + Z_WALL * PPM
    w.grime(0.04)
    w.fade((M.ID_EDGE, M.ID_DOOR), 0.07, 0.02)
    w.fade((M.ID_BOARD,), 0.16, 0.30)
    w.wash(conc + (M.ID_BOARD,), 0.016)
    w.runs(0, ATLAS, WALL_Y0, top, conc, 0.17, 70.0)
    w.runs(0, ATLAS, WALL_Y0, WALL_Y0 + 2.90 * PPM, conc, 0.05, 30.0)
    w.splash(0, ATLAS, WALL_Y0 + Z_SLAB * PPM, WALL_Y0 + 1.2 * PPM, conc, 0.12, 0.35, 0.14, 0.45)
    w.add("D", *bled(R["roof"]), lambda Y, X, nz: 0.03 + 0.10 * nz("blotch"), conc + (M.ID_ROOF,))
    w.add("G", *bled(R["roof"]), lambda Y, X, nz: 0.07 * nz("big"), conc)
    x, y, rw, rh, p = R["boards"]
    w.splash(x - PAD, x + rw + PAD, y - PAD, y + 1.1 * p, (M.ID_BOARD, M.ID_CONC), 0.12, 0.35, 0.12, 0.45)
    w.runs(x - PAD, x + rw + PAD, y, y + (H - COPING) * p, (M.ID_BOARD,), 0.11, 50.0)
    w.add("D", *bled(R["felt"]), lambda Y, X, nz: 0.04 + 0.10 * nz("blotch"), (M.ID_ROOF,))
    x, y, rw, rh, p = R["entry"]
    w.door(x, x + rw, y, y + rh, (M.ID_DOOR, M.ID_EDGE), ppm=p)
    DF.weather(w, FLOOR, M.ID_FLOOR, bleed=PAD)


# ================================================================== painting
def paint(ss=atlas.SS):
    """Paint once: ids, shade, AO and height. Colour comes later, per variant."""
    check_regions()
    c = atlas.Canvas(ATLAS, ss, PPM)
    paint_wall(c)
    paint_roof(c)
    paint_boards(c)
    MK.steel_door(c, R["entry"], CASE, light=False)
    paint_vent(c)
    paint_felt(c)
    DF.paint(c, FLOOR, MK.ID_FLOOR, bleed=PAD)
    paint_flashing(c)
    c.paint(0, ATLAS, PIPE_STRIP[0] - 6, PIPE_STRIP[1] + 6, BK.ID_GALV, 1.0, 1.0, height=0.0)
    spec = {**MK.PATCH_SPEC, **BK.PATCH_SPEC}
    atlas.paint_patches(c, PATCHES, {n: spec[n] for n in PATCHES})
    MK.grain(c)
    weather(c)
    paint_far(c)
    c.pad()
    return c


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "export":
        for f in BK.export(ASSET, os.path.join(HERE, "export"), paint(), VARIANTS,
                           dusty=(MK.ID_CONC, MK.ID_BOARD, MK.ID_EDGE, MK.ID_DOOR, BK.ID_GALV, MK.ID_STEEL, MK.ID_CAB)):
            print(f)
    else:
        print(__doc__)
