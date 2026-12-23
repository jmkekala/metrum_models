# SPDX-License-Identifier: GPL-3.0-or-later

"""Texture set of romulokero_betoniharkko, and the blocks its mesh shares.

    python3 facade_atlas.py export

writes export/: an albedo per kind of scrap, one ORM and one normal map.
build.py imports this module, so the layout and the blocks are stated here
once; the scrap itself is scrap.py's.

Build frame: x along the front from its left end, 0..8.0; y from the front
plane back, 0..6.4; z up.

The sheet: every side of the walls as one picture, each block at its place,
at 64 texels/m; the heap from above at 80, painted from the pieces that lie
on it; the plates' pictures at 96 and the sections' at 80; and flat cells.
"""

import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "scripts"))
import atlas  # noqa: E402
import scrap as SC  # noqa: E402
import weathering  # noqa: E402

ASSET = "romulokero_betoniharkko"
DEFAULT_VARIANT = "rusty_scrap"
ATLAS, PPM, PAD = 1024, 64.0, 3

# ================================================================== the plan
XE, YE, T, COURSE = 8.0, 6.4, 0.8, 0.8
STARTS = {"left": (0.0, 1.6, 4.0), "right": (0.0, 1.6, 2.4)}    # where each course begins, from the front


def blocks():
    """(wall, course, x0, x1, y0, y1) of every block, 1.6 m long or half."""
    out = []
    for c in range(3):
        odd = c % 2 == 1
        for a in (np.arange(0.8, 7.0, 1.6) if odd else np.arange(0.0, 7.9, 1.6)):
            out.append(("rear", c, float(a), float(a) + 1.6, YE - T, YE))
        cuts = [0.0, 1.6, 3.2, 4.8, 6.4] if odd else [0.0, 0.8, 2.4, 4.0, 5.6]
        for wall, x in (("left", 0.0), ("right", XE - T)):
            out += [(wall, c, x, x + T, a, b) for a, b in zip(cuts, cuts[1:]) if a >= STARTS[wall][c] - 1e-6]
    return out


# ==================================================================== layout
R = {"rear_out": (6, 6, XE * PPM, 2.4 * PPM, PPM), "left_out": (526, 6, YE * PPM, 2.4 * PPM, PPM),
     "front_l": (944, 6, T * PPM, 2.4 * PPM, PPM),
     "right_out": (6, 168, YE * PPM, 2.4 * PPM, PPM), "rear_in": (424, 168, 6.4 * PPM, 2.4 * PPM, PPM),
     "front_r": (842, 168, T * PPM, 2.4 * PPM, PPM),
     "left_in": (6, 330, 5.6 * PPM, 2.4 * PPM, PPM), "right_in": (372, 330, 5.6 * PPM, 2.4 * PPM, PPM),
     "rear_top": (6, 492, XE * PPM, T * PPM, PPM), "side_top": (526, 492, 5.6 * PPM, T * PPM, PPM),
     "heap": (6, 556, 6.4 * 80, 5.6 * 80, 80.0)}
for _i, _n in enumerate(SC.PLATES):
    R[_n] = (528 + 162 * (_i % 3), 556 + 114 * (_i // 3), SC.PLATE_MAX[0] * 96, SC.PLATE_MAX[1] * 96, 96.0)
for _i, _n in enumerate(SC.STRIPS):
    R[_n] = (528 + 248 * (_i % 2), 899 + 26 * (_i // 2), SC.STRIP_MAX * 80, 20, 80.0)
PATCHES = {"dark": (908, 176, 20, 20), "cut": (936, 176, 20, 20), "conc": (964, 176, 20, 20)}

# ================================================================= materials
(ID_RUST, ID_ORANGE, ID_BLACK, ID_GREY, ID_BRIGHT, ID_OCHRE, ID_BLUE, ID_PRIMER, ID_FINES, ID_CUT, ID_CONC,
 ID_DARK) = range(1, 13)
STEEL = (ID_RUST, ID_ORANGE, ID_BLACK, ID_GREY, ID_BRIGHT, ID_OCHRE, ID_BLUE, ID_PRIMER, ID_CUT)
SURFACE = {ID_RUST: (0.88, 0.0), ID_ORANGE: (0.90, 0.0), ID_BLACK: (0.70, 0.15), ID_GREY: (0.56, 0.35),
           ID_BRIGHT: (0.42, 0.55), ID_OCHRE: (0.62, 0.0), ID_BLUE: (0.60, 0.0), ID_PRIMER: (0.74, 0.0),
           ID_FINES: (0.92, 0.0), ID_CUT: (0.66, 0.2), ID_CONC: (0.90, 0.0), ID_DARK: (0.95, 0.0)}
RUSTY = {ID_RUST: (104, 74, 57), ID_ORANGE: (130, 90, 64), ID_BLACK: (80, 70, 65), ID_GREY: (118, 119, 118),
         ID_BRIGHT: (172, 172, 168), ID_OCHRE: (158, 128, 66), ID_BLUE: (78, 98, 118), ID_PRIMER: (120, 60, 50),
         ID_FINES: (72, 56, 46), ID_CUT: (92, 72, 60), ID_CONC: (162, 159, 151), ID_DARK: (38, 34, 32)}
VARIANTS = {"rusty_scrap": RUSTY,
            "mixed_bright": {**RUSTY, **{ID_RUST: (138, 134, 128), ID_ORANGE: (142, 104, 78), ID_BLACK: (96, 94, 92),
                                           ID_GREY: (146, 148, 148), ID_BRIGHT: (190, 190, 186), ID_PRIMER: (118, 74, 62),
                                           ID_FINES: (76, 70, 64), ID_CUT: (110, 104, 98)}}}
# picture -> (its material, what breaks through it, how much of that)
SKIN = {"rust_a": (ID_RUST, ID_ORANGE, 0.22), "rust_b": (ID_RUST, ID_BLACK, 0.35), "orange": (ID_ORANGE, ID_RUST, 0.30),
        "dark": (ID_BLACK, ID_RUST, 0.25), "grey_a": (ID_GREY, ID_RUST, 0.12), "grey_b": (ID_GREY, ID_ORANGE, 0.26),
        "bright": (ID_BRIGHT, ID_GREY, 0.18), "ochre": (ID_OCHRE, ID_RUST, 0.24), "blue": (ID_BLUE, ID_RUST, 0.22),
        "s_rust": (ID_RUST, ID_ORANGE, 0.25), "s_orange": (ID_ORANGE, ID_RUST, 0.3), "s_dark": (ID_BLACK, ID_RUST, 0.3),
        "s_grey": (ID_GREY, ID_RUST, 0.2), "s_bright": (ID_BRIGHT, ID_GREY, 0.2), "s_ochre": (ID_OCHRE, ID_RUST, 0.3),
        "s_primer": (ID_PRIMER, ID_RUST, 0.25), "s_rust_b": (ID_RUST, ID_BLACK, 0.3)}


def bled(r, e=PAD):
    x, y, w, h, _p = r
    return x - e, x + w + e, y - e, y + h + e


# ================================================================== painters
def paint_block(c, x0, x1, y0, y1, seed, top=False):
    """One block's face: its own tone, a worn arris, pores, a chip or two."""
    h = lambda *k: float(atlas.hash_unit(seed, *k))  # noqa: E731
    f = 1.0 + 0.24 * (h(1) - 0.5)
    sy, sx, Y, X = c.field(x0, x1, y0, y1)
    d = np.minimum(np.minimum(X - x0, x1 - X), np.minimum(Y - y0, y1 - Y))
    c.mid[sy, sx] = ID_CONC
    c.shade[sy, sx] = f * np.where(d < 0.55, 0.50, np.where(d < 1.6, 0.93, 1.0))
    c.ao[sy, sx] = np.where(d < 0.55, 0.6, 1.0)
    c.height[sy, sx] = -0.022 * np.clip(1.0 - d / 1.9, 0.0, 1.0)
    for i in range(int(3 * h(2))):              # chipped arrises
        q = h(3, i)
        px, py = (x0 + q * (x1 - x0), y1 if h(4, i) < 0.6 else y0) if h(5, i) < 0.7 else (x0 if h(4, i) < 0.5 else x1,
                                                                                         y0 + q * (y1 - y0))
        r = 1.6 + 3.2 * h(6, i)
        blob = np.hypot(X - px, (Y - py) * 1.3) + 1.2 * np.sin(1.7 * X + 9 * q) * np.cos(1.9 * Y)
        hit = blob < r
        c.shade[sy, sx] = np.where(hit, 0.80 * f, c.shade[sy, sx])
        c.height[sy, sx] = np.where(hit, -0.030, c.height[sy, sx])
    w = x1 - x0
    if top:                                     # the lifting loops' pockets
        for t in ((0.25, 0.75) if w > 60 or y1 - y0 > 60 else (0.5,)):
            px, py = (x0 + t * w, (y0 + y1) / 2) if w >= y1 - y0 else ((x0 + x1) / 2, y0 + t * (y1 - y0))
            c.disc(px, py, 4.2, ID_CONC, 0.62 * f, 0.6, height=-0.04)
            c.stroke((px - 2.4, py), (px + 2.4, py), 1.4, ID_RUST, 0.9, 0.7, height=0.0)
    else:                                       # a mould seam
        c.mul(x0 + 1, x1 - 1, (y0 + y1) / 2 - 0.4, (y0 + y1) / 2 + 0.4, 0.95)


def wall_pictures(c):
    """Each side, block by block, at the place build.py puts them."""
    for n in ("rear_out", "left_out", "front_l", "right_out", "rear_in", "front_r", "left_in", "right_in", "rear_top",
              "side_top"):
        c.paint(*bled(R[n]), ID_CONC, 0.9, 0.9, height=0.0)
    p = PPM

    def put(name, s0, s1, z0, z1, seed, top=False):
        x, y, w, h, _p = R[name]
        s0, s1 = max(s0, 0.0), min(s1, w / p)
        a, b = x + s0 * p - (PAD if s0 <= 0 else 0), x + s1 * p + (PAD if s1 >= w / p - 1e-6 else 0)
        paint_block(c, a, b, y + z0 * p, y + z1 * p, seed, top)
    full = dict(STARTS)
    try:
        STARTS.update(left=(0.0, 0.0, 0.0), right=(0.0, 0.0, 0.0))      # below the steps too, for the filter
        for i, (wall, k, x0, x1, y0, y1) in enumerate(blocks()):
            z0, z1 = k * COURSE, (k + 1) * COURSE
            if wall == "rear":
                put("rear_out", XE - x1, XE - x0, z0, z1, 100 + i)
                put("rear_in", x0 - T, x1 - T, z0, z1, 200 + i)
                if k == 0:
                    put("rear_top", x0, x1, 0.0, T, 300 + i, True)
            else:
                left = wall == "left"
                put(wall + "_out", *((YE - y1, YE - y0) if left else (y0, y1)), z0, z1, 400 + i)
                if y0 < 5.59:
                    put(wall + "_in", *((y0, y1) if left else (5.6 - y1, 5.6 - y0)), z0, z1, 500 + i)
                    if left and k == 0:
                        put("side_top", y0, y1, 0.0, T, 600 + i, True)
    finally:
        STARTS.update(full)
    for n in ("left_out", "right_out", "rear_out"):     # the end of the wall that runs through
        for k in range(3):
            run = (n == "rear_out") != (k % 2 == 1)
            if not run:
                for s in ((0.0, T), (XE - T, XE)) if n == "rear_out" else (((0.0, T),) if n == "left_out" else ((5.6, 6.4),)):
                    put(n, *s, k * COURSE, (k + 1) * COURSE, 700 + 10 * k + int(s[0]))
    for n in ("front_l", "front_r"):
        for k in range(3):
            put(n, 0.0, T, k * COURSE, (k + 1) * COURSE, 800 + 7 * k + (n == "front_r"))


def skin(c, name, seed, noise, fine):
    """A plate's or a section's surface: its scale and rust in patches, a few
    scratches and burnt holes."""
    x, y, w, h, p = R[name]
    mid, under, share = SKIN[name]
    a, b, y0, y1 = bled(R[name])
    sy, sx, Y, X = c.field(a, b, y0, y1)
    n = noise[sy, sx] + 0.45 * fine[sy, sx]
    cut = float(np.quantile(n, 1.0 - share))
    c.mid[sy, sx] = np.where(n > cut, under, mid)
    c.shade[sy, sx] = 1.0 + 0.09 * fine[sy, sx]
    c.height[sy, sx] = np.where(n > cut, -0.0012, 0.0) + 0.0005 * fine[sy, sx]
    rs = np.random.RandomState(seed)
    if name in SC.PLATES:
        for _ in range(7):
            u, v, t = rs.uniform(x, x + w), rs.uniform(y, y + h), rs.uniform(0, 3.14)
            ln = rs.uniform(10, 50)
            c.stroke((u, v), (u + ln * np.cos(t), v + ln * np.sin(t)), rs.uniform(0.4, 0.9), None,
                     rs.choice([0.72, 1.28]), clip=(a, y0, b - a, y1 - y0))
        for _ in range(rs.randint(0, 5)):
            u, v = rs.uniform(x + 8, x + w - 8), rs.uniform(y + 8, y + h - 8)
            c.disc(u, v, rs.uniform(1.8, 4.5), ID_DARK, 1.0, 0.6, height=-0.012)
        if name in ("rust_b", "grey_a"):        # a weld or a stiffener torn off
            v = y + rs.uniform(0.3, 0.7) * h
            c.paint(a, b, v - 1.2, v + 1.2, ID_ORANGE, 0.9, 0.9, height=0.004)
    else:
        for t in (0.0, h):                      # the arrises, worn
            c.mul(a, b, y + t - 0.8, y + t + 0.8, 1.12)


def paint_heap(c, noise, fine):
    """The heap from above: small scrap over fines, and on it every piece
    where scrap.pile() has it, lower ones darker in the gaps."""
    from scipy.ndimage import gaussian_filter
    x, y, w, h, p = R["heap"]
    a, b, y0, y1 = bled(R["heap"])
    c.paint(a, b, y0, y1, ID_FINES, 1.0, 0.75, height=-0.02)
    rs = np.random.RandomState(71)
    ids = (ID_RUST, ID_ORANGE, ID_BLACK, ID_GREY, ID_BRIGHT, ID_PRIMER, ID_OCHRE)
    pr = np.array((5, 3, 3.4, 3, 1.1, 0.7, 0.2))
    for _t in range(2200):
        u, v, th = rs.uniform(a, b), rs.uniform(y0, y1), rs.uniform(0, 3.1416)
        if rs.rand() < 0.4:
            ln, wd = rs.uniform(5, 18), rs.uniform(3, 9)
        else:
            ln, wd = rs.uniform(8, 34), rs.uniform(1.2, 3.0)
        ct, st, r = np.cos(th), np.sin(th), np.hypot(ln, wd) / 2 + 1.5
        sy, sx, Y, X = c.field(max(a, u - r), min(b, u + r), max(y0, v - r), min(y1, v + r))
        if Y.size == 0:
            continue
        s, q = np.abs((X - u) * ct + (Y - v) * st), np.abs((Y - v) * ct - (X - u) * st)
        halo, hit = (s <= ln / 2 + 1.0) & (q <= wd / 2 + 1.0), (s <= ln / 2) & (q <= wd / 2)
        c.shade[sy, sx] = np.where(hit, rs.uniform(0.80, 1.16), np.where(halo, c.shade[sy, sx] * 0.72, c.shade[sy, sx]))
        c.mid[sy, sx] = np.where(hit, ids[rs.choice(len(ids), p=pr / pr.sum())], c.mid[sy, sx])
        c.ao[sy, sx] = np.where(hit, 0.9, c.ao[sy, sx])
        c.height[sy, sx] = np.where(hit, rs.uniform(-0.012, 0.012), c.height[sy, sx])
    _base, lying, H, own = SC.pile()
    sy, sx, Y, X = c.field(a, b, y0, y1)
    i = np.clip(((X - x) / p / SC.CELL).astype(int), 0, SC.NX - 1)
    j = np.clip((((Y - y) / p - SC.Y0) / SC.CELL).astype(int), 0, SC.NY - 1)
    top = own[j, i]
    low = np.clip((gaussian_filter(H, 14.0) - H) / 0.16, 0.0, 1.0)[j, i]
    rel = np.clip(H - gaussian_filter(H, 5.0), -0.03, 0.03)[j, i]
    mids, tone = np.zeros(len(lying) + 1, np.uint8), np.ones(len(lying) + 1, np.float32)
    under, share = mids.copy(), np.zeros(len(lying) + 1, np.float32)
    n = noise[sy, sx] + 0.45 * fine[sy, sx]
    for q in lying:
        mids[q.index], under[q.index], share[q.index] = SKIN[q.pic]
        tone[q.index] = 0.93 + 0.14 * float(atlas.hash_unit(81, q.index))
    hit = top >= 0
    level = np.interp(1.0 - share, np.linspace(0, 1, 21), np.quantile(n, np.linspace(0, 1, 21)))
    c.mid[sy, sx] = np.where(hit, np.where(n > level[top], under[top], mids[top]), c.mid[sy, sx])
    c.shade[sy, sx] = np.where(hit, tone[top] * (1.0 + 0.06 * fine[sy, sx]), c.shade[sy, sx])
    c.height[sy, sx] = np.where(hit, rel, c.height[sy, sx])
    c.ao[sy, sx] = np.where(hit, 1.0, c.ao[sy, sx]) * (1.0 - 0.45 * low)
    edge = np.zeros(own.shape, bool)
    edge[:, 1:] |= own[:, 1:] != own[:, :-1]
    edge[1:, :] |= own[1:, :] != own[:-1, :]
    c.shade[sy, sx] *= (1.0 - 0.30 * low) * np.where(edge[j, i], 0.62, 1.0)


# ==================================================================== checks
def check_regions():
    rects = {k: v[:4] for k, v in R.items()}
    rects.update({"patch_" + k: r for k, r in PATCHES.items()})
    bad = atlas.region_problems(rects, ATLAS)
    if bad:
        raise ValueError("atlas layout: " + "; ".join(bad))


def weather(c):
    """Concrete in the rain beside scrap: a green foot outside, runs from the
    tops, and inside the rust the heap has splashed up."""
    w = weathering.Weather(c, clean=(ID_DARK,), steel=STEEL)
    w.grime(0.05)
    k = (ID_CONC,)
    for n in ("rear_out", "left_out", "right_out", "front_l", "front_r", "rear_in", "left_in", "right_in"):
        x, y, rw, rh, p = R[n]
        q = bled(R[n])
        w.runs(q[0], q[1], y, y + rh, k, 0.30, 60.0)
        w.runs(q[0], q[1], y, y + rh * 2 / 3, k, 0.12, 30.0)
        if n.endswith("_in"):
            back = {"rear_in": lambda X: 1.0, "left_in": lambda X, x=x, rw=rw: np.clip((X - x) / rw * 1.5, 0.15, 1.0),
                    "right_in": lambda X, x=x, rw=rw: np.clip((x + rw - X) / rw * 1.5, 0.15, 1.0)}[n]
            w.add("R", q[0], q[1], q[2], q[3], lambda Y, X, nz, y=y, p=p, back=back: back(X) * (
                0.62 * np.exp(-np.clip((Y - y) / p - 0.9 * back(X), 0, None) / 0.45) * (0.45 + 0.55 * nz("blotch"))
                + 0.30 * nz("speck")), k)
        else:
            w.add("G", q[0], q[1], q[2], q[3], lambda Y, X, nz, y=y, p=p: 0.34 * np.exp(
                -np.clip((Y - y) / p, 0, None) / 0.30) * nz("blotch"), k)
            w.splash(q[0], q[1], y, y + rh, k, 0.20, 0.25, 0.15, 0.5)
            if n.startswith("front"):
                w.add("R", q[0], q[1], q[2], q[3], lambda Y, X, nz: 0.10 * nz("blotch") + 0.12 * nz("speck"), k)
    for n in ("rear_top", "side_top"):
        w.add("G", *bled(R[n]), lambda Y, X, nz: 0.22 * nz("blotch") * nz("big"), k)
        w.add("D", *bled(R[n]), lambda Y, X, nz: 0.08 + 0.16 * nz("blotch"), k)
        w.add("R", *bled(R[n]), lambda Y, X, nz: 0.14 * nz("speck"), k)


# ================================================================== painting
def paint(ss=atlas.SS):
    check_regions()
    c = atlas.Canvas(ATLAS, ss, PPM)
    noise, fine = atlas.noise(c, 41, 7.0), atlas.noise(c, 42, 1.3)
    wall_pictures(c)
    m = c.mid == ID_CONC
    c.shade[m] *= (1.0 + 0.030 * fine + 0.022 * noise)[m]
    pores = atlas.noise(c, 43, 0.7) > 2.3
    c.shade[m & pores] *= 0.72
    c.height[m & pores] -= 0.004
    for i, n in enumerate(SC.PLATES + SC.STRIPS):
        skin(c, n, 900 + i, noise, fine)
    paint_heap(c, noise, fine)
    atlas.paint_patches(c, PATCHES, {"dark": (ID_DARK, 1.0, 0.5), "cut": (ID_CUT, 1.0, 0.9), "conc": (ID_CONC, 0.9, 0.9)})
    c.shade *= 1.0 + 0.018 * atlas.noise(c, 3, 40.0)
    weather(c)
    c.pad()
    return c


def export(out_dir):
    os.makedirs(out_dir, exist_ok=True)
    c = paint()
    cav = atlas.cavity(c, radius_px=1.5, depth_m=0.015)
    c.weather.dust(cav, (ID_CONC,), amount=0.12)
    rough = 0.05 * atlas.noise(c, 13, 6.0)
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
