# SPDX-License-Identifier: GPL-3.0-or-later

"""The steel in ulokehylly_terastangot, the rack's sizes, and its atlas.

    python3 facade_atlas.py export      # bakes the textures into export/
    python3 facade_atlas.py             # checks the layout

STOCK is what build.py and the atlas share: every bundle and loose length on
the rack as one section outline drawn along x. Build frame: x along the rack
from its middle, y from its middle plane (-Y the front), z up. A stock's own
numbers are (t, z): metres out from the middle plane on its side, and height
over what it lies on.

An outline follows the bars themselves, so each bar of a round bundle is a
ridge in the mesh. Its skin on the sheet is that outline unrolled, U along x
and V along the outline, painted bar by bar; its ends are one picture of the
cut bars, used at both. A farther tier keeps some of the outline's corners and
with them their places on the skin.
"""

import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "scripts"))
import atlas  # noqa: E402
import weathering  # noqa: E402
import yard_timber as YT  # noqa: E402

ASSET = "ulokehylly_terastangot"
ATLAS = 1024

# ==================================================================== rack
XE, YE, ZE = 3.0, 0.75, 2.5                     # half the length and the depth; the height
COLUMNS = (-2.5, -1.25, 0.0, 1.25, 2.5)
COL_B, COL_H, COL_TF, COL_TW = 0.05, 0.07, 0.010, 0.005     # an I section: halves, and its plates
FOOT_H, FOOT_W = 0.14, 0.10
ARMS = (0.78, 1.42, 2.06)                       # the arms' tops
ARM_W, ARM_ROOT, ARM_TIP, ARM_OUT = 0.05, 0.09, 0.045, 0.73
PIN = 0.05                                      # the stops at the tips
LEVELS = (FOOT_H,) + ARMS
EMPTY = ((-1, 3), (1, 2))                       # (side, level) left empty
GAP = 0.002

# ================================================================ material
(ID_FRAME, ID_DARK, ID_CUT, ID_MILL, ID_RUSTY, ID_PRIMER, ID_ZINC, ID_STRAP, ID_MARK) = range(1, 10)
SURFACE = {ID_FRAME: (0.52, 0.0), ID_DARK: (0.90, 0.0), ID_CUT: (0.45, 0.0), ID_MILL: (0.48, 0.0),
           ID_RUSTY: (0.78, 0.0), ID_PRIMER: (0.62, 0.0), ID_ZINC: (0.50, 0.0), ID_STRAP: (0.45, 0.0),
           ID_MARK: (0.60, 0.0)}
FIXED = {ID_DARK: (26, 26, 28), ID_CUT: (128, 127, 124), ID_MILL: (92, 95, 100), ID_RUSTY: (124, 94, 76),
         ID_PRIMER: (108, 62, 52), ID_ZINC: (146, 149, 148), ID_STRAP: (52, 54, 57), ID_MARK: (164, 134, 58)}
VARIANTS = {"blue_frame": {ID_FRAME: (56, 84, 116)}, "galvanised": {ID_FRAME: (138, 141, 139)}}
DEFAULT_VARIANT = "blue_frame"


# =================================================================== stock
def _round_run(order, r, k):
    """The outline round touching bars of radius *r*, their centres *order*
    anticlockwise: a crease where two touch, *k* points round each bar."""
    pts, n = [], len(order)
    for i, (cx, cz) in enumerate(order):
        (px, pz), (qx, qz) = order[i - 1], order[(i + 1) % n]
        a0 = math.atan2(pz - cz, px - cx)
        a1 = a0 + (math.atan2(qz - cz, qx - cx) - a0) % (2 * math.pi)
        pts.append(((cx + px) / 2, (cz + pz) / 2, "c"))
        e = r * (1.0 + 0.6 * (1.0 / math.cos((a1 - a0) / (k + 1) / 2) - 1.0))   # as wide as the round bar
        for j in range(k):
            a = a0 + (a1 - a0) * (j + 1) / (k + 1)
            pts.append((cx + e * math.cos(a), max(cz + e * math.sin(a), 0.0), "m" if j == k // 2 else "a"))
    return pts


def _ring(cx, cz, r, n):
    """One round bar, a corner at its foot so that it rests on it."""
    return [(cx + r * math.sin(2 * math.pi * i / n), cz - r * math.cos(2 * math.pi * i / n),
             "a" if i % 2 and n > 6 else "m") for i in range(n)]


def _rect(t0, t1, z0, z1):
    return [(t0, z0, "m"), (t1, z0, "m"), (t1, z1, "m"), (t0, z1, "m")]


class Stock:
    """One closed solid on the rack.

    side     -1 the front, +1 the rear; *level*, what it lies on
    outline  (t, z, tag) anticlockwise with t to the right: "c" a crease
             between two bars, "m" a corner every near tier keeps, "a" the rest
    bars     what its ends show: (shape, t, z, size, ...)
    div      per outline edge, how many bars or layers its face shows
    tiers    the tiers that have it; *skin* and *end*, another stock's to share
    """

    def __init__(self, name, side, level, x0, x1, mat, outline, bars=(), div=None, straps=(),
                 tiers=(0, 1, 2, 3), skin=None, end=None, mark=None, dz=0.0):
        self.name, self.side, self.level, self.x0, self.x1 = name, side, level, x0, x1
        self.mat, self.bars, self.straps, self.tiers, self.mark = mat, bars, straps, tiers, mark
        self.outline = [(t, z + GAP + dz, g) for t, z, g in outline]
        self.div = div or [1] * len(outline)
        self.skin, self.end, self.dz = skin or name, end or name, dz
        self.v = [0.0]
        for a, b in zip(self.outline, self.outline[1:] + self.outline[:1]):
            self.v.append(self.v[-1] + math.dist(a[:2], b[:2]))

    def box(self):
        t, z = [p[0] for p in self.outline], [p[1] for p in self.outline]
        return min(t), max(t), min(z), max(z)

    def corners(self, tier):
        """The indices of the outline's corners that *tier* keeps."""
        o = self.outline
        if tier == 0 or len(o) == 4:
            return list(range(len(o)))
        if tier == 1 or (tier == 2 and self.fat):
            return [i for i, p in enumerate(o) if p[2] in "mc"]
        dirs = 8 if tier == 2 or (self.fat and len(self.bars) > 1) else 6
        got = set()
        for k in range(dirs):
            a = 2 * math.pi * (k + 0.5) / dirs
            got.add(max(range(len(o)), key=lambda i: (round(o[i][0] * math.cos(a) + o[i][1] * math.sin(a), 6), -i)))
        return sorted(got)

    @property
    def fat(self):
        """Bars wide enough to be ridges on LOD2 too."""
        return any(b[0] in ("pipe", "round") and b[3] >= 0.04 for b in self.bars) or self.name == "angles"


def _hexagon(n, t, r):
    """Bars in a hexagon of *n* a side, resting on a flat: all the centres,
    and the outer ones anticlockwise."""
    d, every, outer = 2 * r, [], []
    for j in range(-(n - 1), n):
        m = 2 * n - 1 - abs(j)
        for i in range(m):
            p = (t + (i - (m - 1) / 2) * d, r + (j + n - 1) * d * math.sqrt(3) / 2)
            every.append(p)
            if abs(j) == n - 1 or i in (0, m - 1):
                outer.append(p)
    cz = r + (n - 1) * d * math.sqrt(3) / 2
    outer.sort(key=lambda p: math.atan2(p[1] - cz, p[0] - t))
    return every, outer


def _bundle(n, t, r, k, kind="round"):
    every, outer = _hexagon(n, t, r)
    return _round_run(outer, r, k), [(kind, a, b, r) for a, b in every]


def _tubes(t0, a, nx, nz, w):
    """Square tubes *a* wide side by side, *nz* high."""
    bars = [("tube", t0 + (i + 0.5) * a, (j + 0.5) * a, a / 2, w) for j in range(nz) for i in range(nx)]
    return _rect(t0, t0 + nx * a, 0.0, nz * a), bars, [nx, nz, nx, nz]


def _pyramid(t0, r, n):
    d = 2 * r
    low = [(t0 + r + i * d, r) for i in range(n)]
    top = [(t0 + 2 * r + i * d, r + d * math.sqrt(3) / 2) for i in range(n - 1)]
    return _round_run(low + top[::-1], r, 5), [("pipe", a, b, r) for a, b in low + top]


ANGLE_W, ANGLE_N, ANGLE_P = 0.0495, 5, 0.0105   # half an angle's width, a nest's number and pitch


def _angles(t0, n):
    """Equal angles nested like roofs, *n* nests side by side."""
    w, h = ANGLE_W, ANGLE_N * ANGLE_P
    low, up = [], []
    for i in range(n):
        c = t0 + (2 * i + 1) * w
        low += [(c - w, 0.0, "m"), (c, w - 0.010, "m")]
        up += [(c - w, h, "m"), (c, h + w, "m")]
    end = t0 + 2 * n * w
    return low + [(end, 0.0, "m"), (end, h, "m")] + up[::-1], [("angles", t0, 0.0, n)]


def _stock():
    out = []

    def add(name, side, level, x0, x1, mat, made, **kw):
        outline, bars, div = (tuple(made) + (None,))[:3]
        out.append(Stock(name, side, level, x0, x1, mat, outline, bars, div, **kw))
    bands = (-1.9, -0.6, 0.6, 1.9)
    # the front
    add("tubes_low", -1, 0, -XE, XE, ID_MILL, _tubes(0.13, 0.10, 5, 1, 0.008), straps=())
    add("tubes_top", -1, 0, -2.93, 2.88, ID_MILL, _tubes(0.155, 0.10, 4, 1, 0.008), dz=0.102)
    add("bars_50", -1, 1, -2.96, 2.90, ID_RUSTY, _bundle(3, 0.235, 0.025, 3), straps=bands)
    add("bars_32", -1, 1, -2.84, 2.97, ID_MILL, _bundle(4, 0.545, 0.016, 2), straps=bands, mark=ID_MARK)
    add("pipes", -1, 2, -2.95, 2.88, ID_PRIMER, _pyramid(0.11, 0.054, 4))
    add("pipe_loose", -1, 2, -2.70, 2.98, ID_PRIMER,
        (_ring(0.617, 0.054, 0.054, 12), [("pipe", 0.617, 0.054, 0.054)]))
    # the rear
    for a, t0, w, n, x0, x1 in (("flats_a", 0.12, 0.20, 3, -2.95, 2.95), ("flats_b", 0.36, 0.15, 2, -2.90, 2.97)):
        h = 0.045
        whole = [("flats", t0, 0.0, w, n * h + (n - 1) * GAP)]
        for i in range(n):
            s = (0.0, 0.006, -0.005)[i]
            add("%s%d" % (a, i), 1, 0, x0 + 0.03 * i, x1 - 0.045 * i, ID_MILL,
                (_rect(t0 + s, t0 + w + s, 0.0, h), whole if i == 0 else (), [1, 4, 1, 4]), straps=bands,
                tiers=(0, 1), skin=a + "0", end=a, dz=i * (h + GAP))
        add(a, 1, 0, x0, x1 - 0.045, ID_MILL, (_rect(t0, t0 + w, 0.0, n * h + (n - 1) * GAP), whole),
            tiers=(2, 3), skin=a + "0")
    add("bar_70", 1, 0, -1.40, 2.92, ID_RUSTY, (_ring(0.60, 0.035, 0.035, 10), [("round", 0.60, 0.035, 0.035)]),
        tiers=(0, 1, 2))
    add("angles", 1, 1, -2.92, 2.94, ID_RUSTY, _angles(0.12, 4))
    add("tube_50", 1, 1, -2.97, 1.10, ID_ZINC, _tubes(0.555, 0.05, 1, 1, 0.005), tiers=(0, 1))
    add("bar_32", 1, 1, -2.10, 2.80, ID_MILL, (_ring(0.650, 0.016, 0.016, 6), [("round", 0.650, 0.016, 0.016)]),
        tiers=(0, 1))
    add("tubes_50", 1, 3, -2.98, 2.92, ID_ZINC, _tubes(0.11, 0.05, 6, 3, 0.005), straps=bands)
    add("pipes_48", 1, 3, -2.86, 2.96, ID_PRIMER, _bundle(2, 0.515, 0.024, 3, "pipe"), straps=bands)
    add("pipe_48", 1, 3, -1.90, 2.70, ID_ZINC, (_ring(0.640, 0.024, 0.024, 8), [("pipe", 0.640, 0.024, 0.024)]),
        tiers=(0, 1))
    return out


STOCK = _stock()
BY = {s.name: s for s in STOCK}

# =================================================================== layout
PU, PV, PE, PF = 64.0, 128.0, 192.0, 128.0      # texels/m: a skin along and round, the ends, the frame
EDGE, SEP = 6, 7
SKIN_W = 2 * XE * PU


def _layout():
    R, col = {}, [EDGE, EDGE]
    skins = sorted((s for s in STOCK if s.skin == s.name), key=lambda s: -s.v[-1])
    for s in skins:
        i = 0 if col[0] <= col[1] else 1
        h = math.ceil(s.v[-1] * PV)
        R["skin_" + s.name] = (EDGE + i * (SKIN_W + SEP), col[i], SKIN_W, h, PV)
        col[i] += h + SEP
    x0 = EDGE + 2 * (SKIN_W + SEP)
    items = [("flange", 2 * COL_B * PF, ZE * PF, PF), ("web", 2 * COL_H * PF, ZE * PF, PF),
             ("foot", 2 * YE * PF, (FOOT_H + PIN) * PF, PF),
             ("arm", (ARM_OUT - COL_H) * PF, (ARM_ROOT + PIN) * PF, PF)]
    for s in STOCK:
        if s.end == s.name:
            t0, t1, z0, z1 = s.box()
            items.append(("end_" + s.name, (t1 - t0) * PE, (z1 - z0) * PE, PE))
    items = [(n, math.ceil(w), math.ceil(h), p) for n, w, h, p in items]
    shelves, y = [], EDGE
    for n, w, h, p in sorted(items, key=lambda i: (-i[2], -i[1])):
        for q in shelves:
            if q[0] + w + EDGE <= ATLAS and h <= q[2]:
                break
        else:
            q = [x0, y, h]
            shelves.append(q)
            y += h + SEP
        R[n] = (q[0], q[1], w, h, p)
        q[0] += w + SEP
    P = {n: (x0 + i * 18, y, 10, 10) for i, n in enumerate(("steel", "edge", "tie", "dark"))}
    return R, P, max(col + [y + 10])


R, PATCHES, USED = _layout()


def end_px(name, t, z):
    """Pixels of a point (t, z) on stock *name*'s end picture."""
    x, y, _w, _h, p = R["end_" + name]
    t0, _t1, z0, _z1 = BY[name].box()
    return x + (t - t0) * p, y + (z - z0) * p


# ================================================================= painting
def paint_skin(c, s):
    """An outline unrolled: every edge a face of one bar, or of several."""
    x, y, w, h, p = R["skin_" + s.name]
    n = len(s.outline)
    seed = 40 + 13 * STOCK.index(s)
    streak = atlas.noise(c, seed, 60.0, 0.5)
    bar = -1
    for i in range(n):
        a, b = s.outline[i], s.outline[(i + 1) % n]
        lo = y + s.v[i] * p - (3 if i == 0 else 0)
        hi = y + s.v[i + 1] * p + (4 if i == n - 1 else 0)
        sy, sx, Y, X = c.field(x - 3, x + w + 3, lo, hi)
        if Y.size == 0:
            continue
        m = s.div[i]
        if a[2] == "c" or m > 1 or len(s.outline) < 13:
            bar += 1
        f = np.clip((Y - y - s.v[i] * p) / ((s.v[i + 1] - s.v[i]) * p), 0.0, 0.9999) * m
        k = np.floor(f).astype(np.int64)
        tone = atlas.hash_unit(k, bar if m == 1 else 100 + i, seed)
        shade = 0.84 + 0.30 * tone + 0.05 * streak[sy, sx]
        # the crease between two bars, and the dark a bar's own side falls into
        width = (s.v[i + 1] - s.v[i]) * p / m
        g = np.minimum(f - k, 1.0 - (f - k)) * width
        if m == 1:
            g = np.full(Y.shape, 9.0)
            if a[2] == "c":
                g = np.minimum(g, Y - (y + s.v[i] * p))
            if b[2] == "c":
                g = np.minimum(g, (y + s.v[i + 1] * p) - Y)
        g = np.clip(g / 0.9, 0.0, 1.0)
        nz = (a[0] - b[0]) / max(math.dist(a[:2], b[:2]), 1e-9)     # the face's outward normal, up
        under = 0.62 if nz < -0.5 else 1.0
        c.mid[sy, sx] = s.mat
        c.shade[sy, sx] = (shade * (0.42 + 0.58 * g) * (0.75 + 0.25 * under)).astype(np.float32)
        c.ao[sy, sx] = ((0.45 + 0.55 * g) * under).astype(np.float32)
        c.height[sy, sx] = (0.0025 * g).astype(np.float32)
    for q in s.straps:
        u = x + (q + XE) * PU
        c.paint(u - 1.1, u + 1.1, y - 3, y + h + 3, ID_STRAP, 1.0, 1.0, 0.0025)


def paint_end(c, s):
    x, y, w, h, p = R["end_" + s.name]
    lift = GAP + s.dz
    c.paint(x - 3, x + w + 3, y - 3, y + h + 3, ID_DARK, 1.0, 0.5, 0.0)
    seed = 700 + STOCK.index(s)
    cut = s.mark or ID_CUT
    for i, b in enumerate(s.bars):
        tone = 0.80 + 0.32 * float(atlas.hash_unit(i, seed))
        if b[0] in ("round", "pipe"):
            u, v = end_px(s.name, b[1], b[2] + lift)
            c.disc(u, v, b[3] * p + 0.3, s.mat, 0.70, 0.9)
            c.disc(u, v, b[3] * p - 0.5, cut, tone, 1.0)
            if b[0] == "pipe":
                c.disc(u, v, (b[3] - 0.0065) * p, ID_DARK, 1.5, 0.45)
                c.disc(u, v + 0.10 * b[3] * p, (b[3] - 0.0165) * p, ID_DARK, 0.7, 0.3)
        elif b[0] == "tube":
            (u, v), a = end_px(s.name, b[1], b[2] + lift), b[3] * p
            c.rounded_rect(u - a + 0.45, v - a + 0.45, 2 * a - 0.9, 2 * a - 0.9, 0.18 * a, cut, tone, 1.0)
            a -= b[4] * p + 0.3
            c.rounded_rect(u - a, v - a, 2 * a, 2 * a, 0.12 * a, ID_DARK, 1.5, 0.45)
            c.rounded_rect(u - 0.8 * a, v - 0.7 * a, 1.6 * a, 1.6 * a, 0.12 * a, ID_DARK, 0.7, 0.3)
        elif b[0] == "flats":
            sy, sx, Y, X = c.field(x - 3, x + w + 3, y - 3, y + h + 3)
            f = np.clip((Y - y) / p, 0.0, h / p) / (0.047 / 4)
            k = np.floor(f).astype(np.int64)
            gap = (f - k) < 0.22
            c.mid[sy, sx] = np.where(gap, ID_DARK, cut)
            c.shade[sy, sx] = np.where(gap, 1.0, 0.78 + 0.34 * atlas.hash_unit(k, seed)).astype(np.float32)
            c.ao[sy, sx] = np.where(gap, 0.5, 1.0).astype(np.float32)
        else:                                   # angles: nested roofs
            sy, sx, Y, X = c.field(x - 3, x + w + 3, y - 3, y + h + 3)
            t = np.clip((X - x) / p, 0.0, w / p - 1e-6)
            nest = np.floor(t / (2 * ANGLE_W)).astype(np.int64)
            f = ((Y - y) / p - (ANGLE_W - np.abs(t - (2 * nest + 1) * ANGLE_W)) + 0.010) / ANGLE_P
            f = f * ANGLE_N / (ANGLE_N + 0.010 / ANGLE_P)
            k = np.floor(f).astype(np.int64)
            gap = ((f - k) < 0.26) | (np.abs(t - np.round(t / (2 * ANGLE_W)) * 2 * ANGLE_W) < 0.003)
            c.mid[sy, sx] = np.where(gap, ID_DARK, cut)
            c.shade[sy, sx] = np.where(gap, 1.0, 0.78 + 0.34 * atlas.hash_unit(k, nest, seed)).astype(np.float32)
            c.ao[sy, sx] = np.where(gap, 0.5, 1.0).astype(np.float32)


def paint_frame(c):
    def flood(name, shade=1.0):
        x, y, w, h, p = R[name]
        c.paint(x - 3, x + w + 3, y - 3, y + h + 3, ID_FRAME, shade, 1.0, 0.0)
        return x, y, w, h, p
    x, y, w, h, p = flood("flange")
    z = 0.24
    while z < ZE - 0.04:                        # the punched rows the arms are hung in
        for u in (0.25, 0.75):
            c.disc(x + u * w, y + z * p, 0.0085 * p, ID_DARK, 1.0, 0.5, height=-0.004)
        z += 0.08
    for z in ARMS:                              # an arm's end plate and its bolts
        a, b = y + (z - ARM_ROOT - 0.035) * p, y + (z + 0.030) * p
        c.paint(x - 3, x + w + 3, a - 0.8, b + 0.8, ID_FRAME, 0.62, 0.7, 0.0)
        c.paint(x - 3, x + w + 3, a, b, ID_FRAME, 1.04, 1.0, 0.006)
        for u in (0.18, 0.82):
            for v in (a + 1.8, b - 1.8):
                c.disc(x + u * w, v, 0.9, ID_STRAP, 1.5, 1.0, height=0.010)
    x, y, w, h, p = flood("web", 0.90)          # the hollow of the section
    c.ao[c.sl(x - 3, x + w + 3, y - 3, y + h + 3)] = 0.75
    for e in (x - 3, x + w - 1.3):
        c.paint(e, e + 4.3, y - 3, y + h + 3, ID_FRAME, 1.0, 1.0, 0.004)
    x, y, w, h, p = flood("foot")
    c.paint(x - 3, x + w + 3, y + 1.6, y + FOOT_H * p - 1.6, ID_FRAME, 0.86, 0.85, -0.006)
    x, y, w, h, p = flood("arm")
    c.mul(x - 3, x + 2.0, y - 3, y + h + 3, 0.75, ao=0.8)
    atlas.paint_patches(c, PATCHES, {"steel": (ID_FRAME, 1.0, 1.0), "edge": (ID_FRAME, 0.95, 0.9),
                                     "tie": (ID_FRAME, 0.92, 0.95), "dark": (ID_FRAME, 0.55, 0.5)}, bleed=3)
    paint = c.mid == ID_FRAME
    c.shade[paint] *= (1.0 + 0.030 * atlas.noise(c, 21, 9.0, 7.0) + 0.025 * atlas.noise(c, 22, 1.6))[paint]


def weather(c):
    """Moderate: dust on what lies face up, rust in patches on the bare
    steel and at the frame's knocked places, splash at the feet."""
    bare = (ID_MILL, ID_RUSTY)
    w = weathering.Weather(c, steel=tuple(SURFACE))
    w.grime(0.04)
    for s in STOCK:
        if s.skin != s.name:
            continue
        x, y, rw, rh, p = R["skin_" + s.name]
        lo = {ID_MILL: 0.05, ID_RUSTY: 0.10}.get(s.mat, 0.0)
        w.add("R", x - 3, x + rw + 3, y - 3, y + rh + 4,
              lambda Y, X, nz, lo=lo: lo + 2.2 * lo * nz("blotch") + 0.10 * nz("speck"), bare)
        n = len(s.outline)
        for i in range(n):
            a, b = s.outline[i], s.outline[(i + 1) % n]
            if a[0] - b[0] > 0.5 * math.dist(a[:2], b[:2]):
                w.add("D", x - 3, x + rw + 3, y + s.v[i] * p, y + s.v[i + 1] * p,
                      lambda Y, X, nz: 0.08 + 0.12 * nz("blotch"))
    for name in ("flange", "web"):
        x, y, rw, rh, p = R[name]
        w.splash(x - 3, x + rw + 3, y + FOOT_H * p, y + rh, (ID_FRAME,), amount=0.28, fall=0.20, ppm=p)
        w.add("R", x - 3, x + rw + 3, y - 3, y + rh + 3,
              lambda Y, X, nz: 0.30 * nz("speck") + 0.05 * nz("blotch"), (ID_FRAME,))
    for name in ("foot", "arm"):
        x, y, rw, rh, p = R[name]
        w.add("R", x - 3, x + rw + 3, y - 3, y + rh + 3,
              lambda Y, X, nz: 0.45 * nz("speck") + 0.08 * nz("blotch"), (ID_FRAME,))
        if name == "foot":
            w.add("D", x - 3, x + rw + 3, y - 3, y + rh + 3, lambda Y, X, nz: 0.12 + 0.20 * nz("blotch"),
                  (ID_FRAME,))


def paint(ss=atlas.SS):
    c = atlas.Canvas(ATLAS, ss, PV)
    for s in STOCK:
        if s.skin == s.name:
            paint_skin(c, s)
        if s.end == s.name:
            paint_end(c, s)
    paint_frame(c)
    weather(c)
    c.pad()
    return c


def check_layout():
    rects = {k: v[:4] for k, v in R.items()}
    rects.update({"patch_" + k: v for k, v in PATCHES.items()})
    bad = atlas.region_problems(rects, ATLAS, edge=4, gap=SEP - 1)
    for s in STOCK:
        t0, t1, _z0, z1 = s.box()
        if t0 < COL_H + 0.02 or t1 > ARM_OUT - 0.03:
            bad.append("%s runs past its arms: %.3f..%.3f" % (s.name, t0, t1))
        if (s.side, s.level) in EMPTY:
            bad.append("%s lies on a level that is to stay empty" % s.name)
        if s.level < 3 and LEVELS[s.level] + z1 > LEVELS[s.level + 1] - ARM_ROOT - 0.10:
            bad.append("%s leaves no gap under the next arms" % s.name)
    for k in range(4):
        near = [s for s in STOCK if k in s.tiers]
        if min(s.x0 for s in near) != -XE or max(s.x1 for s in near) != XE:
            bad.append("LOD%d does not reach the plan's ends" % k)
    return bad


if __name__ == "__main__":
    YT.run(sys.modules[__name__], HERE) if sys.argv[1:] == ["export"] else \
        print(check_layout() or "layout ok: %d of %d rows" % (USED, ATLAS))
