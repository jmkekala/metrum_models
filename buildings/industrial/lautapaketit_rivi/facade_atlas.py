# SPDX-License-Identifier: GPL-3.0-or-later

"""The packages of lautapaketit_rivi, and its albedo, ORM and normal atlas.

    python3 facade_atlas.py export      # bakes the textures into export/
    python3 facade_atlas.py             # checks the layout

STACKS is what build.py and the atlas share: which package lies where, how
high, wrapped or bare, and how far its ends stand back. Build frame: x along
the front from its left end, 0..12.4; y from the front plane back, 0..4.8;
z up.

The front, the rear and the plan are one picture each at their true places,
so no package repeats; the long sides are four strips, two bare and two
wrapped. The boards and the film are painted by scripts/sawn_timber.py.
"""

import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "scripts"))
import atlas  # noqa: E402
import mill_kit as MK  # noqa: E402
import sawn_timber as ST  # noqa: E402
import weathering  # noqa: E402

ASSET = "lautapaketit_rivi"
DEFAULT_VARIANT = "pale_boards"
VARIANTS = {"pale_boards": {}}
ATLAS, PPM, PAD = 1024, 64.0, 3

XE, YE = 12.4, 4.8
BEARER, FOOT = 0.10, 0.09                       # the ground's bearers; those between two packages
PACK = 1.05                                     # a package's height; one on top may be lower
PITCH = PACK + FOOT


class Package:
    """One package: its box, whether it is wrapped, and its boards' grid."""

    def __init__(self, x0, x1, level, h, wrap, front, rear, skew, k):
        self.x0, self.x1, self.level, self.wrap, self.k = x0, x1, level, wrap, k
        self.y0, self.y1 = front, YE - rear
        self.z0 = BEARER + level * PITCH            # over what it stands on, its own bearers included
        self.foot = FOOT if level else 0.0
        self.z1 = self.z0 + h
        self.z0 -= self.foot
        self.skew = skew                            # degrees, on LOD0
        self.layers = max(int(round(h / (0.050, 0.044, 0.063)[k % 3])), 4)
        self.cols = (8, 10, 7, 9)[(k * 5 // 2) % 4]


# a stack: width, the gap after it, and its packages from the ground up:
# (height, wrapped, front end stands back by, rear end stands back by)
_ROWS = (
    (1.15, 0.06, ((PACK, 1, 0.00, 0.12), (PACK, 1, 0.06, 0.02), (1.05, 1, 0.02, 0.15))),
    (1.13, 0.07, ((PACK, 1, 0.05, 0.05), (PACK, 0, 0.10, 0.00), (0.82, 1, 0.00, 0.30))),
    (1.16, 0.05, ((PACK, 0, 0.03, 0.10), (1.05, 0, 0.14, 0.05))),
    (1.11, 0.28, ((PACK, 0, 0.08, 0.02), (0.74, 0, 0.02, 0.42))),
    (1.17, 0.06, ((PACK, 1, 0.02, 0.06), (PACK, 1, 0.09, 0.03), (1.10, 1, 0.05, 0.08))),
    (1.14, 0.06, ((PACK, 0, 0.10, 0.00), (1.08, 1, 0.03, 0.20))),
    (1.16, 0.26, ((PACK, 1, 0.04, 0.09), (PACK, 0, 0.00, 0.12), (0.95, 0, 0.12, 0.04))),
    (1.12, 0.06, ((PACK, 0, 0.06, 0.04), (PACK, 0, 0.02, 0.08), (0.63, 0, 0.35, 0.02))),
    (1.16, 0.06, ((PACK, 1, 0.00, 0.10), (1.05, 1, 0.07, 0.00))),
    (0.0, 0.0, ((PACK, 0, 0.09, 0.03), (0.90, 1, 0.04, 0.16))),
)
_SKEW = (0.0, 0.35, -0.3, 0.45, -0.4, 0.25, -0.2, 0.4)


def _stacks():
    out, x, k = [], 0.0, 0
    for i, (w, gap, packs) in enumerate(_ROWS):
        x1 = x + w if w else XE                     # the last fills the row
        col = []
        for j, (h, wrap, front, rear) in enumerate(packs):
            # the two stacks that end the row keep square, on the plan's sides
            skew = 0.0 if i in (0, len(_ROWS) - 1) or 0.0 in (front, rear) else _SKEW[k % 8]
            col.append(Package(x, x1, j, h, bool(wrap), front, rear, skew, k))
            k += 1
        out.append(col)
        x = x1 + gap
    return out


STACKS = _stacks()
GROUPS = ((0, 3), (4, 6), (7, 9))               # the stacks that share their bearers
TOP = max(p.z1 for col in STACKS for p in col)

# =================================================================== layout
FW, FH = XE * PPM, 3.52 * PPM
_a, _b, _c = 6.0, 6.0 + FH + 8.0, 6.0 + 2 * (FH + 8.0)
R = {"front": (6.0, _a, FW, FH, PPM), "rear": (6.0, _b, FW, FH, PPM), "plan": (6.0, _c, FW, YE * PPM, PPM)}
SIDE_H = 1.10 + FOOT
_d = _c + YE * PPM + 8.0
for _i, _n in enumerate(("bare0", "wrap0", "bare1", "wrap1")):
    R[_n] = (6.0 + (_i % 3) * (YE * PPM + 8.0), _d + (_i // 3) * (SIDE_H * PPM + 8.0), YE * PPM, SIDE_H * PPM, PPM)
PATCHES = {n: (820 + 30 * i, 10, 20, 20) for i, n in enumerate(("bearer", "dark", "wood", "film"))}


# ================================================================= painting
def paint_ends(c, name):
    """Every package's end at its place; behind them the dark between."""
    x, y, w, h, p = R[name]
    front = name == "front"
    c.paint(x - PAD, x + w + PAD, y - PAD, y + h + PAD, ST.ID_GAP, 1.0, 0.5, height=-0.05)
    for col in STACKS:
        for q in col:
            u = q.x0 if front else XE - q.x1
            r = (x + u * p, y + q.z0 * p, (q.x1 - q.x0) * p, (q.z1 - q.z0) * p, p)
            seed = 200 + q.k * 7 + (0 if front else 3)
            ST.ends(c, r, q.cols, q.layers, 0.004, seed, foot=q.foot, back=0.09, bleed=0.5)
            if q.wrap:
                ST.hood(c, r, 40 + q.k * 6 + (0 if front else 3), foot=q.foot, bleed=0.5)
            else:                               # a bare one's sides turn away
                c.mul(r[0], r[0] + 1.0, r[1], r[1] + r[3], 0.85)
                c.mul(r[0] + r[2] - 1.0, r[0] + r[2], r[1], r[1] + r[3], 0.85)


def paint_plan(c):
    """The row from above: the top package of every stack."""
    x, y, w, h, p = R["plan"]
    c.paint(x - PAD, x + w + PAD, y - PAD, y + h + PAD, ST.ID_GAP, 1.0, 0.5, height=-0.05)
    for col in STACKS:
        q = col[-1]
        r = (x + q.x0 * p, y, (q.x1 - q.x0) * p, h, p)
        if q.wrap:
            ST.film(c, r, 300 + q.k * 5, along="y", straps=(0.17, 0.5, 0.83), bleed=0.5)
        else:
            ST.top(c, r, q.cols, 330 + q.k, along="y", bleed=0.5)
            for t in (0.17, 0.5, 0.83):
                c.paint(r[0], r[0] + r[2], r[1] + t * h - 0.8, r[1] + t * h + 0.8, ST.ID_STRAP, 1.0, 0.9)


def paint_sides(c):
    straps = (0.17, 0.5, 0.83)
    for i in (0, 1):
        r = R["bare%d" % i]
        x, y, w, h, p = r
        ST.edges(c, r, (22, 19)[i], 0.004, 60 + 9 * i, foot=FOOT)
        for t in straps:
            c.paint(x + t * w - 0.8, x + t * w + 0.8, y + FOOT * p, y + h + PAD, ST.ID_STRAP, 1.0, 0.9, height=0.0)
        ST.film(c, R["wrap%d" % i], 400 + 11 * i, foot=FOOT, straps=straps)


def check_regions():
    rects = {k: v[:4] for k, v in R.items()}
    rects.update({"patch_" + k: r for k, r in PATCHES.items()})
    bad = atlas.region_problems(rects, ATLAS)
    if TOP * PPM > FH or TOP > 3.6:
        bad.append("a stack is %.2f m high" % TOP)
    if bad:
        raise ValueError("atlas layout: " + "; ".join(bad))


def weather(c):
    """A few weeks on a yard: dust on the film's top and along the boards,
    splashes at the foot, no more."""
    w = weathering.Weather(c)
    w.grime(0.05)
    w.add("D", *MK.bled(R["plan"]), lambda Y, X, nz: 0.05 + 0.12 * nz("blotch") * nz("big"), (ST.ID_FILM, ST.ID_FACE))
    for n in ("front", "rear"):
        x, y, rw, rh, p = R[n]
        w.splash(x, x + rw, y + BEARER * p, y + 1.6 * p, (ST.ID_END, ST.ID_FILM), 0.16, 0.3, 0.10, 0.4)
    for n in ("bare0", "bare1", "wrap0", "wrap1"):
        w.wash((ST.ID_FILM,), 0.006)
        w.add("D", *MK.bled(R[n]), lambda Y, X, nz: 0.03 + 0.08 * nz("blotch"), (ST.ID_EDGE, ST.ID_FILM))
    return w


def paint(ss=atlas.SS):
    check_regions()
    c = atlas.Canvas(ATLAS, ss, PPM)
    paint_ends(c, "front")
    paint_ends(c, "rear")
    paint_plan(c)
    paint_sides(c)
    atlas.paint_patches(c, PATCHES, {"bearer": (ST.ID_BEARER, 0.82, 0.85), "dark": (ST.ID_GAP, 1.0, 0.5),
                                     "wood": (ST.ID_EDGE, 0.9, 0.95), "film": (ST.ID_FILM, 1.0, 1.0)})
    c.shade *= 1.0 + 0.018 * atlas.noise(c, 3, 40.0) + 0.012 * atlas.noise(c, 4, 6.0)
    weather(c)
    c.pad()
    return c


def export(out_dir):
    os.makedirs(out_dir, exist_ok=True)
    c = paint()
    cav = atlas.cavity(c, radius_px=1.5, depth_m=0.012)
    c.weather.dust(cav, ST.BOARDS, amount=0.08)
    rough = 0.04 * atlas.noise(c, 13, 20.0)
    lut = np.zeros((256, 3), np.float32)
    for i, col in ST.FIXED.items():
        lut[i] = col
    path = os.path.join(out_dir, ASSET)
    return [atlas.save(atlas.orm(c, ST.SURFACE, rough, 0.4 * cav), path + "_orm.png"),
            atlas.save(atlas.normal_map(c), path + "_normal.png"),
            atlas.save(atlas.albedo(c, lut, grime=0.10 * cav), "%s_albedo_%s.png" % (path, DEFAULT_VARIANT))]


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "export":
        for q_ in export(os.path.join(HERE, "export")):
            print(q_)
    else:
        check_regions()
        print(__doc__)
