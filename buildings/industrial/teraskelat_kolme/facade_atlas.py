# SPDX-License-Identifier: GPL-3.0-or-later

"""Texture set of teraskelat_kolme, and the coils its mesh shares.

    python3 facade_atlas.py export

writes export/: an albedo per state of the steel, one ORM and one normal map.
build.py imports this module, so the layout, the coils and their cradles are
stated here once.

Build frame: x along the front from its left end, 0..5.90; y from the front
plane back, 0..1.80; z up. A coil's axis runs front to rear.

The sheet: each coil's wound end at 160 texels/m, the rear end its mirror
image; under them each coil's outside unrolled at 96, once round in U, the
seam underneath; beside those the bore, the cradles and flat cells.
"""

import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "scripts"))
import atlas  # noqa: E402
import weathering  # noqa: E402

ASSET = "teraskelat_kolme"
DEFAULT_VARIANT = "mill_scale"
ATLAS, PPM, PAD = 1024, 96.0, 3

# ================================================================= the coils
XE, YE = 5.90, 1.80
BASE = 0.15                                     # the lowest lap over the ground
Y0, Y1 = 0.275, 1.525                           # the strip's two edges: 1.25 m wide
BORE = 0.305
# middle x, radius, the laps standing proud at the front (from, to, how far), the tail's
# bearing round the coil in degrees from the right, or none
COILS = ((0.90, 0.900, (0.56, 0.66, 0.030), None), (3.025, 0.900, (0.40, 0.47, 0.024), 28.0),
         (5.075, 0.825, (0.68, 0.75, 0.034), 150.0))
LEAN = 32.0                                     # where a chock holds a coil, degrees from its foot
CHOCK = (0.29, 0.73)                            # a chock's reach from the coil's middle
CROSS_Y, CROSS_W, CROSS_H = (0.34, 1.46), 0.16, 0.075   # the steel ties under them


def chock_top(r, x):
    """The height of a chock's sloping face at *x* from the coil's middle."""
    a = np.radians(LEAN)
    return BASE + r * (1 - np.cos(a)) + (x - r * np.sin(a)) * np.tan(a)


# ==================================================================== layout
END_P, END = 160.0, 1.84
WRAP = 2 * np.pi * 0.9
R = {"end%d" % i: (6 + 304 * i, 6, END * END_P, END * END_P, END_P) for i in range(3)}
for _i in range(3):
    R["wrap%d" % _i] = (6, 312 + 132 * _i, WRAP * PPM, 1.25 * PPM, PPM)
R["bore"] = (560, 312, 2 * np.pi * BORE * PPM, 1.25 * PPM, PPM)
R["chock"] = (560, 444, 1.8 * 96, 0.62 * 96, 96.0)      # its slope, seen square on, the length in U
R["chock_side"] = (742, 444, 1.8 * 96, 0.44 * 96, 96.0)
R["chock_end"] = (742, 498, 0.46 * 96, 0.44 * 96, 96.0)
R["tail"] = (560, 512, 1.25 * 96, 0.62 * 96, 96.0)
PATCHES = {"dark": (764, 312, 20, 20), "steel": (794, 312, 20, 20), "scale": (824, 312, 20, 20)}

# ================================================================= materials
ID_SCALE, ID_RUST, ID_EDGE, ID_STRAP, ID_TIMBER, ID_STEEL, ID_TAG, ID_DARK = range(1, 9)
SURFACE = {ID_SCALE: (0.46, 0.45), ID_RUST: (0.84, 0.0), ID_EDGE: (0.50, 0.45), ID_STRAP: (0.42, 0.6),
           ID_TIMBER: (0.90, 0.0), ID_STEEL: (0.62, 0.0), ID_TAG: (0.60, 0.0), ID_DARK: (0.92, 0.0)}
MILL = {ID_SCALE: (92, 98, 106), ID_RUST: (106, 82, 68), ID_EDGE: (104, 106, 110), ID_STRAP: (58, 61, 66),
        ID_TIMBER: (124, 112, 96), ID_STEEL: (150, 126, 70), ID_TAG: (206, 204, 196), ID_DARK: (34, 33, 33)}
VARIANTS = {"mill_scale": MILL,
            "light_rust": {**MILL, ID_SCALE: (124, 92, 74), ID_RUST: (128, 86, 62), ID_EDGE: (122, 100, 84)}}


def bled(r, e=PAD):
    x, y, w, h, _p = r
    return x - e, x + w + e, y - e, y + h + e


# ================================================================== painters
STRAPS_IN = (40.0, 160.0, 278.0)                # the straps through the eye: bearing, degrees
STRAPS_ROUND = (0.28, 0.97)                     # those round the coil: metres from the front edge


def paint_end(c, i, blot):
    """A wound end: laps too fine to draw, so what the eye reads instead,
    bundles of them a shade apart and a little in or out, and a few open
    gaps; the straps over it."""
    x, y, w, h, p = R["end%d" % i]
    _cx, rad, (p0, p1, _o), _t = COILS[i]
    a, b, y0, y1 = bled(R["end%d" % i])
    sy, sx, Y, X = c.field(a, b, y0, y1)
    dx, dy = (X - x - w / 2) / p, (Y - y - h / 2) / p
    r, th = np.hypot(dx, dy), np.arctan2(dy, dx) / (2 * np.pi) % 1.0
    lap = r + 0.004 * np.sin(2 * np.pi * th + i)   # never quite true
    rs = np.random.RandomState(50 + i)
    tone, lift = np.zeros(r.shape, np.float32), np.zeros(r.shape, np.float32)
    for wide, amp in ((0.0065, 0.13), (0.017, 0.09), (0.055, 0.07)):
        k = (lap / wide).astype(int)
        t = rs.uniform(-1, 1, 400)
        tone += amp * t[k]
        lift += 0.0008 * amp / 0.1 * t[k]
    gap = np.zeros(r.shape, bool)
    for _ in range(9):
        q, wd, t0, ln = rs.uniform(BORE + 0.03, rad - 0.03), rs.uniform(0.004, 0.008), rs.rand(), rs.uniform(0.3, 0.9)
        gap |= (np.abs(lap - q) < wd / 2) & (((th - t0) % 1.0) < ln)
    n = blot[sy, sx]
    rust = n + 1.6 * np.clip((r - rad + 0.10) / 0.10, 0, 1) + 0.9 * np.clip(-dy / rad, 0, 1) + tone * 3 > 1.75
    c.mid[sy, sx] = np.where(rust, ID_RUST, ID_EDGE)
    c.shade[sy, sx] = (0.92 + tone) * np.where(gap, 0.35, 1.0)
    c.ao[sy, sx] = np.where(gap, 0.5, 1.0)
    c.height[sy, sx] = np.where(gap, -0.006, lift)
    for q, f in ((p0, 0.55), (p1, 0.55)):       # beside the proud laps
        near = np.abs(r - q) < 0.006
        c.shade[sy, sx] = np.where(near, c.shade[sy, sx] * f, c.shade[sy, sx])
    inner = r < BORE + 0.010
    c.shade[sy, sx] = np.where(inner, 0.62, c.shade[sy, sx])
    m = (x + w / 2, y + h / 2)
    for t in STRAPS_IN:
        u, v = np.cos(np.radians(t)), np.sin(np.radians(t))
        q0, q1 = (BORE - 0.02) * p, (rad + 0.02) * p
        s = [(m[0] + u * q, m[1] + v * q) for q in (q0, q1)]
        c.stroke(*s, 0.050 * p, None, None, 0.7)
        c.stroke(*s, 0.034 * p, ID_STRAP, 1.0, 1.0, height=0.004)
        q = (0.62 * rad) * p                    # its seal
        c.stroke((m[0] + u * q, m[1] + v * q), (m[0] + u * (q + 0.05 * p), m[1] + v * (q + 0.05 * p)), 0.044 * p,
                 ID_STRAP, 1.35, 1.0, height=0.007)


def paint_wrap(c, i, blot, fine):
    """The outer lap, U once round from the coil's foot, V front to rear:
    blue scale clouded along the strip, rust at both edges, the straps."""
    x, y, w, h, p = R["wrap%d" % i]
    a, b, y0, y1 = bled(R["wrap%d" % i])
    sy, sx, Y, X = c.field(a, b, y0, y1)
    u, v = (X - x) / w, (Y - y) / p
    n = blot[sy, sx] + 0.35 * fine[sy, sx]
    edge = np.minimum(v, 1.25 - v)
    foot = np.minimum(u, 1 - u)
    c.mid[sy, sx] = np.where(n + 2.1 * np.exp(-np.clip(edge, 0, None) / 0.05) + 1.1 * np.exp(-foot / 0.12) > 1.75,
                             ID_RUST, ID_SCALE)
    c.shade[sy, sx] = 1.0 + 0.05 * fine[sy, sx] + 0.05 * blot[sy, sx]
    c.height[sy, sx] = 0.0
    for q in STRAPS_ROUND:
        c.mul(a, b, y + q * p - 2.6, y + q * p + 2.6, 0.72, ao=0.75)
        c.paint(a, b, y + q * p - 1.7, y + q * p + 1.7, ID_STRAP, 1.0, 1.0, height=0.004)
        for t in (0.42,):
            c.paint(x + t * w, x + t * w + 6, y + q * p - 2.2, y + q * p + 2.2, ID_STRAP, 1.35, 1.0, height=0.007)
    for t in STRAPS_IN:                         # u of a bearing: from the foot, anticlockwise from the front
        q = x + ((t + 90.0) % 360.0) / 360.0 * w
        c.mul(q - 2.6, q + 2.6, y0, y1, 0.72, ao=0.75)
        c.paint(q - 1.7, q + 1.7, y0, y1, ID_STRAP, 1.0, 1.0, height=0.004)
    q = x + 0.60 * w                            # a blank tag
    c.paint(q, q + 15, y + 0.42 * p, y + 0.42 * p + 21, ID_TAG, 1.0, 1.0, height=0.001)
    for k in range(3):
        c.mul(q + 2, q + 12 - 3 * (k % 2), y + 0.42 * p + 5 + 5 * k, y + 0.42 * p + 6.2 + 5 * k, 0.55)
    tail = {0: 0.13}.get(i)                     # where the strip ends
    if tail:
        c.paint(x + tail * w - 0.7, x + tail * w + 0.7, y0, y1, ID_RUST, 0.45, 0.6, height=-0.006)


def paint_timber(c, name, boards, seed):
    """Greyed square timbers lying along U."""
    x, y, w, h, p = R[name]
    a, b, y0, y1 = bled(R[name])
    grain = atlas.noise(c, seed, 24.0, 0.5)
    sy, sx, Y, X = c.field(a, b, y0, y1)
    k = np.clip(((Y - y) / h * boards).astype(int), 0, boards - 1)
    d = np.abs((Y - y) / h * boards - np.round((Y - y) / h * boards)) * h / boards
    joint = (d < 0.7) & (Y > y + 3) & (Y < y + h - 3)
    c.mid[sy, sx] = ID_TIMBER
    c.shade[sy, sx] = (1.0 + 0.16 * (atlas.hash_unit(seed, k) - 0.5) + 0.045 * grain[sy, sx]) * np.where(joint, 0.45, 1.0)
    c.ao[sy, sx] = np.where(joint, 0.6, 1.0)
    c.height[sy, sx] = np.where(joint, -0.012, 0.0003 * grain[sy, sx])


def check_regions():
    rects = {k: v[:4] for k, v in R.items()}
    rects.update({"patch_" + k: r for k, r in PATCHES.items()})
    bad = atlas.region_problems(rects, ATLAS)
    if bad:
        raise ValueError("atlas layout: " + "; ".join(bad))


def weather(c):
    w = weathering.Weather(c, clean=(ID_DARK,), steel=(ID_SCALE, ID_EDGE, ID_STRAP, ID_STEEL))
    w.grime(0.06)
    for i in range(3):
        x, y, rw, rh, p = R["wrap%d" % i]
        w.add("D", *bled(R["wrap%d" % i]), lambda Y, X, nz, x=x, rw=rw: 0.22 * nz("blotch") * np.exp(
            -((X - x) / rw - 0.5) ** 2 / 0.012), (ID_SCALE, ID_RUST))       # dust on top
        w.add("R", *bled(R["wrap%d" % i]), lambda Y, X, nz: 0.30 * nz("blotch") * nz("big"), (ID_SCALE,))
        q = bled(R["end%d" % i])
        w.add("R", *q, lambda Y, X, nz: 0.07 * nz("blotch") + 0.22 * atlas.smoothstep(0.4, 1.6, nz("runs")), (ID_EDGE,))
    for n in ("chock", "chock_side", "chock_end"):
        w.add("R", *bled(R[n]), lambda Y, X, nz: 0.22 * nz("blotch") * nz("big"), (ID_TIMBER,))
        w.add("D", *bled(R[n]), lambda Y, X, nz: 0.10 * nz("blotch"), (ID_TIMBER,))


def paint(ss=atlas.SS):
    check_regions()
    c = atlas.Canvas(ATLAS, ss, PPM)
    blot, fine = atlas.noise(c, 31, 16.0, 9.0), atlas.noise(c, 32, 5.0, 1.4)
    for i in range(3):
        paint_end(c, i, blot)
        paint_wrap(c, i, blot, fine)
    x, y, w, h, p = R["bore"]
    a, b, y0, y1 = bled(R["bore"])
    sy, sx, Y, X = c.field(a, b, y0, y1)
    c.mid[sy, sx] = np.where(blot[sy, sx] > 0.7, ID_RUST, ID_SCALE)
    deep = np.minimum(Y - y, y + h - Y) / p
    c.shade[sy, sx] = 0.85 - 0.30 * atlas.smoothstep(0.0, 0.5, deep)
    c.ao[sy, sx] = 0.9 - 0.55 * atlas.smoothstep(0.0, 0.5, deep)
    c.height[sy, sx] = 0.0
    a, b, y0, y1 = bled(R["tail"])
    sy, sx, Y, X = c.field(a, b, y0, y1)
    c.mid[sy, sx] = np.where(blot[sy, sx] > 0.6, ID_RUST, ID_SCALE)
    c.shade[sy, sx] = 1.0 + 0.05 * fine[sy, sx]
    c.height[sy, sx] = 0.0
    paint_timber(c, "chock", 3, 61)
    paint_timber(c, "chock_side", 3, 62)
    paint_timber(c, "chock_end", 3, 63)
    atlas.paint_patches(c, PATCHES, {"dark": (ID_DARK, 1.0, 0.5), "steel": (ID_STEEL, 0.9, 0.9),
                                     "scale": (ID_SCALE, 0.9, 0.9)})
    c.shade *= 1.0 + 0.018 * atlas.noise(c, 3, 40.0)
    weather(c)
    c.pad()
    return c


def export(out_dir):
    os.makedirs(out_dir, exist_ok=True)
    c = paint()
    cav = atlas.cavity(c, radius_px=1.5, depth_m=0.012)
    rough = 0.05 * atlas.noise(c, 13, 14.0)
    path = os.path.join(out_dir, ASSET)
    out = [atlas.save(atlas.orm(c, SURFACE, rough, 0.4 * cav), path + "_orm.png"),
           atlas.save(atlas.normal_map(c), path + "_normal.png")]
    for v, palette in VARIANTS.items():
        lut = np.zeros((256, 3), np.float32)
        for i, col in palette.items():
            lut[i] = col
        out.append(atlas.save(atlas.albedo(c, lut, grime=0.10 * cav), "%s_albedo_%s.png" % (path, v)))
    return out


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "export":
        for f_ in export(os.path.join(HERE, "export")):
            print(f_)
    else:
        check_regions()
        print(__doc__)
