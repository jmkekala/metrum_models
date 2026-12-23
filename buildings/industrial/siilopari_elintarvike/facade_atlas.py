# SPDX-License-Identifier: GPL-3.0-or-later

"""Texture set of siilopari_elintarvike, and the numbers its mesh shares.

    python3 facade_atlas.py export

writes export/: an albedo per colour, one ORM and one normal map. build.py
imports this module, so the layout and the silos' places are stated here
once.

Build frame: x along the front from its left end, 0..7.30; y from the front
plane back, 0..4.40; z up.

The sheet: one silo's shell unrolled, U once round it anticlockwise from its
right side and V up from the slab; the second silo is its mirror image. A
roof from above, the slab from above and its edge, the filter's housing, flat
cells, and the full rows the ladder and the rails take their paint from.
"""

import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "scripts"))
import atlas  # noqa: E402
import mill_kit as MK  # noqa: E402
import weathering  # noqa: E402

ASSET = "siilopari_elintarvike"
DEFAULT_VARIANT = "aluminium"
ATLAS, PPM, PAD = 1024, 64.0, 3

# ================================================================== the plan
XE, YE, SLAB = 7.30, 4.40, 0.20
RAD, CY, CX = 1.50, 1.95, (1.90, 5.40)
H = 11.50                                       # the roof's rim
LEDGE, TAN = 0.30, float(np.tan(np.radians(15.0)))      # the rim a railing stands on; the cone's slope
SKIRT = 2.45                                    # the skirt's top, over the ground
FILTER_R, FILTER_H = 0.30, 0.72

# ==================================================================== layout
AROUND, TALL = 2 * np.pi * RAD, H - SLAB
R = {"shell": (6, 6, AROUND * PPM, TALL * PPM, PPM), "roof": (622, 6, 3.1 * PPM, 3.1 * PPM, PPM),
     "filter": (622, 214, 2 * np.pi * FILTER_R * PPM, FILTER_H * PPM, PPM),
     "slab": (6, 738, XE * 56, YE * 56, 56.0), "slab_side": (424, 738, XE * PPM, SLAB * PPM, PPM)}
PATCHES = {n: (622 + 26 * i, 272, 20, 20) for i, n in enumerate(("clad", "cladd", "pipe", "steel", "grate", "rail", "dark",
                                                                 "conc"))}
PIPE_STRIP = (998.0, 1008.0)                    # the ladder's and the rails' paint, full rows

# ================================================================= materials
ID_PIPE = 1
SURFACE = {**MK.SURFACE, MK.ID_CLAD: (0.44, 0.15), ID_PIPE: (0.36, 0.55), MK.ID_RAIL: (0.50, 0.25)}
VARIANTS = {
    "aluminium": {"clad": (170, 174, 176), "edge": (146, 150, 152), "door": (150, 154, 156), "rail": (158, 162, 164)},
    "off_white": {"clad": (206, 205, 197), "edge": (180, 180, 173), "door": (176, 177, 172), "rail": (158, 162, 164)},
    "cream": {"clad": (203, 191, 161), "edge": (177, 165, 138), "door": (172, 161, 136), "rail": (158, 162, 164)},
}
FIXED = {**MK.FIXED, MK.ID_STEEL: (112, 116, 118), ID_PIPE: (164, 167, 168)}


def bled(r, e=PAD):
    x, y, w, h, _p = r
    return x - e, x + w + e, y - e, y + h + e


def at(deg):
    """U on the shell at a bearing: 0 the right side, 270 the front."""
    x, _y, w, _h, _p = R["shell"]
    return x + (deg % 360.0) / 360.0 * w


# ================================================================== painters
def paint_shell(c):
    """Welded sheets in courses, their upright welds staggered; the skirt
    under a flange, with its door, its louvre and its bolted foot; an
    inspection hatch and a level gauge's tapping."""
    x, y, w, h, p = R["shell"]
    a, b, y0, y1 = bled(R["shell"])
    c.paint(a, b, y0, y1, MK.ID_CLAD, 1.0, 1.0, height=0.0)
    q = (H - SKIRT) / 6.0
    levels = [0.0, SKIRT - SLAB] + [SKIRT - SLAB + q * (i + 1) for i in range(6)]
    for j, (z0, z1) in enumerate(zip(levels, levels[1:])):
        v0, v1 = y + z0 * p - (PAD if j == 0 else 0), y + z1 * p + (PAD if j == 6 else 0)
        for i in range(3):
            u0 = x + ((i + 0.5 * (j % 2) + 0.15) / 3.0) * w
            f = 1.0 + 0.055 * (float(atlas.hash_unit(17, i, j)) - 0.5)
            for s in (0.0, -w):
                c.mul(max(a, u0 + s), min(b, u0 + s + w / 3), v0, v1, f)
                if a < u0 + s < b:
                    c.paint(u0 + s - 0.6, u0 + s + 0.6, v0, v1, shade=0.86, ao=0.95, height=0.0025)
        if j:
            c.paint(a, b, v0 - 0.7, v0 + 0.7, shade=0.84, ao=0.95, height=0.003)
    v = y + (SKIRT - SLAB) * p                  # the flange the cone hangs from
    c.mul(a, b, v - 6.0, v - 2.0, 0.80, ao=0.80)
    c.paint(a, b, v - 2.0, v + 2.0, MK.ID_EDGE, 1.0, 1.0, height=0.02)
    c.paint(a, b, y0, y + 3.0, MK.ID_EDGE, 0.9, 0.9, height=0.02)       # the foot ring and its bolts
    for i in range(24):
        c.disc(x + (i + 0.5) / 24 * w, y + 1.6, 1.0, MK.ID_STEEL, 0.8, 0.9, height=0.03)
    v = y1 - PAD - 0.10 * p                     # the rim
    c.paint(a, b, v, y1, MK.ID_EDGE, 1.0, 1.0, height=0.015)
    c.mul(a, b, v - 1.6, v, 0.80, ao=0.85)
    u, dw, dh = at(232.0), 0.42 * p, 2.0 * p    # the skirt's door
    d0 = y + 0.06 * p
    c.mul(u - dw - 4, u + dw + 4, d0 - 1, d0 + dh + 4, 0.88, ao=0.85)
    c.paint(u - dw - 3, u + dw + 3, d0, d0 + dh + 3, MK.ID_EDGE, 1.0, 1.0, height=0.025)
    c.paint(u - dw - 0.8, u + dw + 0.8, d0, d0 + dh + 0.8, MK.ID_DARK, 1.2, 0.6, height=0.010)
    c.paint(u - dw, u + dw, d0 + 0.8, d0 + dh, MK.ID_DOOR, 1.0, 1.0, height=0.018)
    for k in range(6):                          # its louvre
        z = d0 + 0.30 * p + 4.0 * k
        c.paint(u - dw + 9, u + dw - 9, z, z + 1.8, MK.ID_DOOR, 0.55, 0.7, height=0.008)
    c.paint(u + dw - 6, u + dw - 3.5, d0 + 1.0 * p, d0 + 1.16 * p, MK.ID_HANDLE, 1.0, 0.9, height=0.04)
    for z in (0.35, 1.65):
        c.paint(u - dw - 2, u - dw + 2, d0 + z * p - 3, d0 + z * p + 3, MK.ID_HANDLE, 0.85, 0.9, height=0.03)
    u, v = at(306.0), y + (3.30 - SLAB) * p     # a round inspection hatch
    c.disc(u, v, 0.32 * p, MK.ID_EDGE, 0.80, 0.8)
    c.disc(u, v, 0.29 * p, MK.ID_EDGE, 1.0, 1.0, height=0.03)
    c.disc(u, v, 0.22 * p, MK.ID_CLAD, 0.96, 1.0, height=0.04)
    for k in range(8):
        t = k * np.pi / 4
        c.disc(u + 0.255 * p * np.cos(t), v + 0.255 * p * np.sin(t), 1.0, MK.ID_STEEL, 0.9, 0.9, height=0.04)
    for z in (4.6, 8.0, 10.6):                  # level probes
        u = at(250.0)
        c.disc(u, y + (z - SLAB) * p, 0.09 * p, MK.ID_STEEL, 0.9, 0.85, height=0.04)
    c.paint(at(250.0) - 0.7, at(250.0) + 0.7, y + (SKIRT + 0.05 - SLAB) * p, y + (10.5 - SLAB) * p, MK.ID_STEEL, 1.0, 0.95,
            height=0.02)                        # their cable's conduit
    c.paint(at(322.0), at(322.0) + 0.30 * p, y + 1.25 * p, y + 1.65 * p, MK.ID_CAB, 1.0, 1.0, height=0.05)     # a switch box
    c.mul(at(322.0), at(322.0) + 0.30 * p, y + 1.25 * p - 1.2, y + 1.25 * p, 0.75, ao=0.8)


def paint_roof(c):
    """The cone from above: radial welds, the rim's ledge, a hatch."""
    x, y, w, h, p = R["roof"]
    a, b, y0, y1 = bled(R["roof"])
    c.paint(a, b, y0, y1, MK.ID_CLAD, 0.98, 1.0, height=0.0)
    m = (x + w / 2, y + h / 2)
    sy, sx, Y, X = c.field(a, b, y0, y1)
    dx, dy = X - m[0], Y - m[1]
    r, t = np.hypot(dx, dy), (np.arctan2(dy, dx) / (2 * np.pi) * 8.0) % 8.0
    tone = np.array([1.0 + 0.06 * (float(atlas.hash_unit(33, i)) - 0.5) for i in range(8)])
    c.shade[sy, sx] *= tone[np.minimum(t.astype(int), 7)]
    seam = (np.minimum(t % 1.0, 1.0 - t % 1.0) * 2 * np.pi * r / 8 < 0.6) & (r < (RAD - LEDGE) * p)
    c.shade[sy, sx] *= np.where(seam, 0.84, 1.0)
    c.height[sy, sx] += np.where(seam, 0.0025, 0.0)
    c.shade[sy, sx] *= np.where(np.abs(r - (RAD - LEDGE) * p) < 0.8, 0.80, 1.0)
    u, v = m[0] + 0.70 * p, m[1] - 0.10 * p     # the hatch
    c.disc(u, v, 0.31 * p, None, 0.80, 0.8)
    c.disc(u, v, 0.28 * p, MK.ID_EDGE, 1.0, 1.0, height=0.05)
    c.stroke((u - 6, v), (u + 6, v), 2.0, MK.ID_STEEL, 1.0, 0.9, height=0.07)


def paint_slab(c):
    """A cast plate: a sawn joint between the silos, damp round their feet,
    a little spilt flour swept thin below the couplings."""
    x, y, w, h, p = R["slab"]
    a, b, y0, y1 = bled(R["slab"])
    c.paint(a, b, y0, y1, MK.ID_CONC, 1.0, 1.0, height=0.0)
    c.paint(x + w / 2 - 0.5, x + w / 2 + 0.5, y0, y1, MK.ID_CONC, 0.66, 0.8, height=-0.006)
    sy, sx, Y, X = c.field(a, b, y0, y1)
    u, v = (X - x) / p, (Y - y) / p
    near = np.minimum(*[np.abs(np.hypot(u - q, v - CY) - RAD) for q in CX])
    c.shade[sy, sx] *= 1.0 - 0.24 * np.exp(-near / 0.10)
    c.ao[sy, sx] *= 1.0 - 0.35 * np.exp(-near / 0.16)
    under = np.minimum(*[np.hypot(u - q, v - CY) for q in CX]) < RAD - 0.05
    c.shade[sy, sx] = np.where(under, 0.6, c.shade[sy, sx])
    for q in CX:
        c.shade[sy, sx] *= 1.0 + 0.16 * np.exp(-(((u - q) / 0.34) ** 2 + ((v - 0.14) / 0.16) ** 2))
    x, y, w, h, p = R["slab_side"]
    c.paint(*bled(R["slab_side"]), MK.ID_CONC, 0.95, 0.95, height=0.0)


def paint_filter(c):
    x, y, w, h, p = R["filter"]
    a, b, y0, y1 = bled(R["filter"])
    c.paint(a, b, y0, y1, ID_PIPE, 1.0, 1.0, height=0.0)
    for z in (0.10, 0.52):                      # its clamp rings
        c.mul(a, b, y + z * p - 2.4, y + z * p, 0.72, ao=0.8)
        c.paint(a, b, y + z * p, y + z * p + 2.6, ID_PIPE, 1.10, 1.0, height=0.015)


# ==================================================================== checks
def check_regions():
    rects = {k: v[:4] for k, v in R.items()}
    rects.update({"patch_" + k: r for k, r in PATCHES.items()})
    bad = atlas.region_problems(rects, ATLAS)
    if max(r[1] + r[3] for r in rects.values()) + 8 > PIPE_STRIP[0]:
        bad.append("the ladder's strip meets a region")
    if bad:
        raise ValueError("atlas layout: " + "; ".join(bad))


def weather(c):
    """A food works washes its silos: thin runs from the rim and the flange,
    a splashed foot, green on the slab's shaded edge."""
    M = MK
    w = weathering.Weather(c, clean=(M.ID_CAB,), steel=(M.ID_STEEL, M.ID_RAIL, M.ID_CLAD, M.ID_EDGE, ID_PIPE))
    w.grime(0.04)
    skin = (M.ID_CLAD, M.ID_EDGE, M.ID_DOOR)
    w.fade(skin, 0.06, 0.02)
    a, b, y0, y1 = bled(R["shell"])
    x, y, rw, rh, p = R["shell"]
    w.runs(a, b, y + (SKIRT - SLAB) * p, y + rh, skin, 0.24, 210.0)
    w.runs(a, b, y, y + (SKIRT - SLAB) * p, skin, 0.20, 50.0)
    w.splash(a, b, y, y + 1.6 * p, skin, 0.20, 0.35, 0.10, 0.5)
    w.add("G", a, b, y0, y + 1.0 * p, lambda Y, X, nz: 0.10 * np.exp(-np.clip(Y - y, 0, None) / 14.0) * nz("blotch"), skin)
    w.add("D", *bled(R["roof"]), lambda Y, X, nz: 0.05 + 0.14 * nz("blotch"), (M.ID_CLAD,))
    w.add("D", *bled(R["slab"]), lambda Y, X, nz: 0.08 + 0.16 * nz("blotch"), (M.ID_CONC,))
    x, y, rw, rh, p = R["slab_side"]
    w.add("G", *bled(R["slab_side"]), lambda Y, X, nz: 0.26 * nz("blotch"), (M.ID_CONC,))
    w.add("D", *bled(R["slab_side"]), lambda Y, X, nz: 0.18 * np.exp(-np.clip(Y - y, 0, None) / 6.0), (M.ID_CONC,))


def paint(ss=atlas.SS):
    check_regions()
    c = atlas.Canvas(ATLAS, ss, PPM)
    paint_shell(c)
    paint_roof(c)
    paint_slab(c)
    paint_filter(c)
    spec = dict(MK.PATCH_SPEC, grate=(MK.ID_CAB, 0.52, 0.85), pipe=(ID_PIPE, 1.0, 1.0))
    atlas.paint_patches(c, PATCHES, {n: spec[n] for n in PATCHES})
    c.paint(0, ATLAS, PIPE_STRIP[0] - 5, PIPE_STRIP[1] + 6, MK.ID_RAIL, 1.0, 1.0, height=0.0)
    MK.grain(c)
    weather(c)
    # the shell's two ends are one line: each gutter is the other end
    x, y, w, h, _p = R["shell"]
    n, s = int(round(w * c.ss)), c.ss
    i0, rows = x * s, slice((y - PAD) * s, int((y + h + PAD) * s))
    for f in [c.mid, c.shade, c.ao, c.height] + list(c.weather.f.values()):
        f[rows, i0 - PAD * s:i0] = f[rows, i0 + n - PAD * s:i0 + n]
        f[rows, i0 + n:i0 + n + PAD * s] = f[rows, i0:i0 + PAD * s]
    c.pad()
    return c


def export(out_dir):
    os.makedirs(out_dir, exist_ok=True)
    c = paint()
    cav = atlas.cavity(c, radius_px=1.5, depth_m=0.012)
    c.weather.dust(cav, (MK.ID_CLAD, MK.ID_EDGE, MK.ID_DOOR), amount=0.10)
    rough = 0.05 * atlas.noise(c, 13, 18.0)
    path = os.path.join(out_dir, ASSET)
    out = [atlas.save(atlas.orm(c, SURFACE, rough, 0.4 * cav), path + "_orm.png"),
           atlas.save(atlas.normal_map(c), path + "_normal.png")]
    for v, palette in VARIANTS.items():
        full = {"wall": palette["clad"], "sign": palette["edge"], "letter": palette["edge"], **palette}
        out.append(atlas.save(atlas.albedo(c, MK.lut(full, FIXED), grime=0.10 * cav), "%s_albedo_%s.png" % (path, v)))
    return out


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "export":
        for f_ in export(os.path.join(HERE, "export")):
            print(f_)
    else:
        check_regions()
        print(__doc__)
