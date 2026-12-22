# SPDX-License-Identifier: GPL-3.0-or-later

"""Texture set of turveauma_puoliksi_peitetty, and the layout its mesh shares.

    python3 peat_atlas.py export

writes export/: the brown_peat albedo, the ORM and the normal map. No glass and
no lamp, so no emission mask.

The sheet, from the bottom: COVER, the wet peat spread over the sheet, a band
the width of the atlas that wraps in U every 30 m, V from the pile's foot to its
crown; three strips of bare plastic that wrap in U every 21 m, V across them,
their edges peat like COVER's, so that a strip's torn edge is texture and its
mesh border does not show; MILLED, the open skin, V as COVER's; the dug FACE,
V down from its rim, with the slumped TOE under it, V out from the face's foot,
both with U along the cut; flat patches for lumps and roots.

Peat's three tones are material ids mixed sample by sample, so a tone fades
over like grain and not like paint.
"""

import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "scripts"))
import atlas  # noqa: E402
import auma_shape as A  # noqa: E402

ASSET = "turveauma_puoliksi_peitetty"
DEFAULT_VARIANT = "brown_peat"
ATLAS = 1024
P, PS = 34.0, 48.0                              # px per metre in plan: peat, strips
BLEED = 4

# ==================================================================== layout
SKIN_H = 10.3                                   # metres in plan from the foot to the crown line
COVER = (0.0, 6.0, 1024.0, SKIN_H * P)
STRIPS = {"A": (0.0, 366.0, 1024.0, 80.0), "B": (0.0, 454.0, 1024.0, 80.0), "C": (0.0, 542.0, 1024.0, 92.0)}
MILLED_X = (7.6, 19.7)                          # the pile's length it pictures, front; the rear reads it the other way
MILLED = (6.0, 644.0, (MILLED_X[1] - MILLED_X[0]) * P, SKIN_H * P)
CUT_Y = (-9.9, 9.9)                             # the cut's length, across the pile
_x = MILLED[0] + MILLED[2] + 12.0
CUT_P = (ATLAS - 6.0 - _x) / (CUT_Y[1] - CUT_Y[0])
TOE = (_x, 644.0, ATLAS - 6.0 - _x, 204.0)
TOE_P = 29.0                                    # down the toe
FACE = (_x, 860.0, ATLAS - 6.0 - _x, 134.0)
FACE_P = 34.0
PATCHES = {n: (8.0 + 40.0 * i, 1004.0, 28.0, 12.0) for i, n in enumerate(("root", "under", "clod"))}
# where peat covers a strip across, px: a piece of it can begin and end there
GAPS = {"A": (0.0, 372.0, 668.0, 1024.0), "B": (0.0, 262.0, 610.0, 1024.0)}

ID_DRY, ID_MID, ID_WET, ID_SHEET, ID_ROOT, ID_RUST = 1, 2, 3, 4, 5, 6
VARIANTS = {"brown_peat": {ID_DRY: (122, 94, 76), ID_MID: (88, 67, 55), ID_WET: (54, 42, 36),
                           ID_SHEET: (37, 38, 41), ID_ROOT: (168, 144, 114), ID_RUST: (138, 84, 48)}}
SURFACE = {ID_DRY: (0.96, 0.0), ID_MID: (0.94, 0.0), ID_WET: (0.84, 0.0), ID_SHEET: (0.44, 0.0),
           ID_ROOT: (0.85, 0.0), ID_RUST: (0.95, 0.0)}


# ================================================================== painters
class Peat:
    """The painter's shared noise and its random picks over one canvas."""

    def __init__(self, c):
        self.c, self.kept = c, {}
        self.pick = np.random.RandomState(5).random_sample(c.mid.shape).astype(np.float32)

    def n(self, seed, sx, sy=None):
        """atlas.noise(), kept; a soft one is made a sample a pixel and
        interpolated, which it cannot be told from and takes a tenth the time."""
        k = (seed, sx, sy)
        if k not in self.kept:
            c = self.c
            if min(sx, sy or sx) < 2.0:
                self.kept[k] = atlas.noise(c, seed, sx, sy)
            else:
                small = atlas.Canvas(c.size, 1, c.ppm)
                at = (np.arange(c.size * c.ss) + 0.5) / c.ss - 0.5
                i, f = np.floor(at).astype(int), (at - np.floor(at)).astype(np.float32)
                g = atlas.noise(small, seed, sx, sy)
                g = g[i % c.size] * (1 - f)[:, None] + g[(i + 1) % c.size] * f[:, None]
                self.kept[k] = g[:, i % c.size] * (1 - f) + g[:, (i + 1) % c.size] * f
        return self.kept[k]

    def clods(self, sl, cell, seed, share):
        """Lumps of peat: domes 0 to 1 strewn about, one a *cell* px square,
        wrapping in U."""
        _sy, _sx, Y, X = sl
        out, ss = np.zeros(X.shape, np.float32), self.c.ss
        rs = np.random.RandomState(seed)
        x0, y0, full = X[0, 0], Y[0, 0], X.shape[1] == ATLAS * ss
        w, h = X.shape[1] / ss, X.shape[0] / ss
        for _k in range(int(share * w * h / cell ** 2)):
            cx, cy, r = rs.uniform(0, w), rs.uniform(0, h), cell * (0.20 + 0.45 * rs.random_sample() ** 1.8)
            q, a, up = rs.uniform(0.75, 1.3), rs.uniform(0, np.pi), rs.uniform(0.6, 1.0)
            for o in (-w, 0.0, w) if full else (0.0,):
                i0, i1 = max(int((cx + o - 1.3 * r) * ss), 0), min(int((cx + o + 1.3 * r) * ss) + 1, X.shape[1])
                j0, j1 = max(int((cy - 1.3 * r) * ss), 0), min(int((cy + 1.3 * r) * ss) + 1, X.shape[0])
                if i0 >= i1 or j0 >= j1:
                    continue
                dx, dy = X[j0:j1, i0:i1] - x0 - cx - o, Y[j0:j1, i0:i1] - y0 - cy
                u, v = dx * np.cos(a) + dy * np.sin(a), dy * np.cos(a) - dx * np.sin(a)
                d = up * np.sqrt(np.clip(1.0 - (u * u * q + v * v / q) / (r * r), 0.0, 1.0))
                out[j0:j1, i0:i1] = np.maximum(out[j0:j1, i0:i1], d)
        return out

    def ground(self, sl, seed, wet, dry, clod, relief, stretch=1.0, p=P):
        """Peat over the samples *sl* (rows, cols, Y, X): *wet* and *dry* are
        the shares of the dark and the pale tone (numbers or fields)."""
        c = self.c
        sy, sx, _Y, _X = sl
        fine, mid = self.n(seed, 0.55)[sy, sx], self.n(seed + 1, 1.5, 1.5 * stretch)[sy, sx]
        lump, broad = self.n(seed + 2, 4.5, 4.5 * stretch)[sy, sx], self.n(seed + 3, 22.0, 26.0)[sy, sx]
        big = self.clods(sl, 11.0, seed, clod)
        small = self.clods(sl, 4.6, seed + 7, min(1.4 * clod, 0.9))
        h = 0.006 * mid + 0.009 * lump + 0.052 * big + 0.026 * small
        lift = 1.2 * big + 0.6 * small + 0.30 * mid + 0.35 * lump      # crests dry out, hollows stay wet
        w = np.clip(wet + 0.10 * broad - 0.13 * lift + 0.05 * fine, 0.0, 1.0)
        d = np.clip(dry - 0.05 * broad + 0.14 * lift + 0.04 * fine, 0.0, 1.0)
        r = self.pick[sy, sx]
        ids = np.where(r < w, ID_WET, np.where(r > 1.0 - d, ID_DRY, ID_MID))
        speck = self.n(seed + 5, 0.7)[sy, sx]
        ids = np.where(speck > 3.05, ID_ROOT, np.where(speck < -3.1, ID_RUST, ids))
        c.mid[sy, sx] = ids
        c.shade[sy, sx] = np.clip(1.0 + 0.11 * fine + 0.10 * mid + 0.05 * lump, 0.55, 1.5)
        c.ao[sy, sx] = np.clip(0.94 + 0.05 * lift, 0.7, 1.0)
        c.height[sy, sx] = relief * h * p / c.ppm
        return h

    def roots(self, rect, seed, n, p, wrap=False):
        """Pale splinters of root lying about."""
        x, y, w, h = rect
        rs = np.random.RandomState(seed)
        for _k in range(n):
            a, l = rs.uniform(0, np.pi), rs.uniform(0.10, 0.42) * p
            cx, cy = x + rs.uniform(0.02, 0.98) * w, y + rs.uniform(0.03, 0.9) * h
            u, v = np.cos(a) * l / 2, np.sin(a) * l / 2
            if not wrap and not (x + l < cx < x + w - l):
                continue
            self.c.stroke((cx - u, cy - v), (cx + u, cy + v), rs.uniform(0.7, 1.5), ID_ROOT, rs.uniform(0.7, 1.05),
                          clip=(x, y, w, h), height=0.03)


def bled(r):
    x, y, w, h = r
    return (0.0, float(ATLAS)) + (y - BLEED, y + h + BLEED) if w >= ATLAS else (x - BLEED, x + w + BLEED, y - BLEED, y + h + BLEED)


def paint_cover(q):
    """Wet peat spread over the sheet and gone dry in places; heavier, darker
    and full of clods along the foot, with runs down the slope."""
    sl = q.c.field(*bled(COVER))
    sy, sx, Y, X = sl
    v = (Y - COVER[1]) / P                      # metres from the foot
    foot = 1.0 - atlas.smoothstep(0.4, 2.2, v + 0.35 * q.n(31, 14.0)[sy, sx])
    runs = q.n(32, 2.6, 34.0)[sy, sx] * atlas.smoothstep(8.5, 5.5, v)
    q.ground(sl, 30, 0.42 + 0.26 * foot + 0.10 * runs, 0.11 - 0.08 * foot - 0.05 * runs, 0.30, 0.8)
    q.roots(COVER, 3, 60, P, wrap=True)


def paint_milled(q):
    """Milled peat as it was tipped: fine, dry and warm, run down in rills,
    the coarser bits rolled to the foot."""
    sl = q.c.field(*bled(MILLED))
    sy, sx, Y, X = sl
    v = (Y - MILLED[1]) / P
    foot = 1.0 - atlas.smoothstep(0.1, 1.5, v + 0.3 * q.n(41, 12.0)[sy, sx])
    rill = q.n(42, 1.8, 26.0)[sy, sx] * atlas.smoothstep(9.0, 6.0, v)
    q.ground(sl, 40, 0.07 + 0.16 * foot + 0.06 * rill, 0.47 - 0.15 * foot - 0.08 * rill, 0.16, 0.8, 1.6)
    q.roots(MILLED, 4, 34, P)


def cut_y(X):
    """Metres across the pile of the cut's samples."""
    return CUT_Y[0] + (X - FACE[0]) / CUT_P


def paint_face(q):
    """The fresh cut: dark and moist, in the faint level layers it was laid
    in, scored by the bucket, a dry crust at the rim."""
    sl = q.c.field(*bled(FACE))
    sy, sx, Y, X = sl
    c = q.c
    down = (FACE[1] + FACE[3] - Y) / FACE_P
    h = q.ground(sl, 50, 0.78, -0.05, 0.30, 0.9, 1.0, FACE_P)
    _k, t = A._bucket(cut_y(X))
    edge = np.abs(2.0 * t - 1.0)
    layer = 0.7 * q.n(51, 24.0, 1.6)[sy, sx] + 0.9 * q.n(52, 40.0, 5.0)[sy, sx]
    tooth = np.sin(2 * np.pi * (t * 9.0 + 0.18 * np.sin(1.4 * down) + 0.10 * q.n(53, 9.0, 40.0)[sy, sx]))
    score = np.clip(tooth, 0.0, 1.0) ** 3 * np.clip(0.55 + 0.5 * q.n(54, 10.0, 22.0)[sy, sx], 0.0, 1.0)
    c.height[sy, sx] = (0.7 * h - 0.034 * score + 0.004 * layer) * FACE_P / c.ppm
    c.shade[sy, sx] *= np.clip(1.0 + 0.05 * layer - 0.16 * score + 0.10 * edge, 0.6, 1.4)
    crust = atlas.smoothstep(0.42, 0.05, down + 0.10 * q.n(55, 7.0)[sy, sx])
    fell = atlas.smoothstep(0.35, 1.2, q.n(56, 9.0, 30.0)[sy, sx]) * atlas.smoothstep(2.6, 0.3, down)
    r = q.pick[sy, sx][:, ::-1]
    c.mid[sy, sx] = np.where(r < 0.75 * crust, ID_DRY, np.where(r < 0.8 * crust + 0.45 * fell, ID_MID, c.mid[sy, sx]))


def paint_toe(q):
    """Broken peat run down from the cut: clods, darkest under the face, dried
    and trodden where it runs out."""
    sl = q.c.field(*bled(TOE))
    sy, sx, Y, X = sl
    out = (TOE[1] + TOE[3] - Y) / TOE_P
    y = cut_y(X)
    far = atlas.smoothstep(1.8, 5.2, out + 0.6 * q.n(61, 16.0)[sy, sx] + 0.35 * np.clip(np.abs(y) - 5.0, 0.0, 4.0))
    runs = q.n(62, 3.0, 20.0)[sy, sx]
    q.ground(sl, 60, 0.66 - 0.40 * far + 0.08 * runs, 0.02 + 0.20 * far, 0.55, 1.1)
    q.roots(TOE, 6, 40, TOE_P)


def paint_strip(q, name):
    """Bare black sheet across a strip, folded and dusty, peat over its torn
    edges and, at GAPS, right across it."""
    c = q.c
    x, y, w, h = STRIPS[name]
    sl = c.field(*bled(STRIPS[name]))
    sy, sx, Y, X = sl
    k = {"A": 70, "B": 80, "C": 90}[name]
    foot = {"A": 0.0, "B": 0.05, "C": 0.05}[name]
    base = q.ground(sl, 30, 0.46 + foot, 0.09, 0.30, 0.8, p=PS)      # COVER's own peat
    t = (Y - y) / h

    def line(seed, *scales):                    # a wandering edge: one row of noise at each scale
        return sum(a * q.n(seed + i, s)[7][None, sx] for i, (a, s) in enumerate(scales))
    lo = 0.25 + line(k, (0.075, 36.0), (0.055, 12.0), (0.025, 3.0))
    hi = 0.75 + line(k + 3, (0.075, 30.0), (0.055, 10.0), (0.025, 3.0))
    if name == "C":
        lo, hi = lo + 0.03, np.full(lo.shape, 0.93) + 0.35 * (hi - 0.77)
    rag = 0.022 * q.n(k + 6, 2.2)[sy, sx] + 0.012 * q.n(k + 7, 0.9)[sy, sx]
    inside = np.minimum(t - lo, hi - t) + rag   # share of the strip's width inside the sheet's edge
    for g in GAPS.get(name, ()):
        d = np.abs(X - g) / (26.0 if name == "A" else 22.0)
        inside = np.minimum(inside, 0.55 * (d - 1.0) + 2.5 * rag)
    slid = q.n(k + 8, 15.0, 9.0)[sy, sx] + 0.5 * q.n(k + 9, 4.0)[sy, sx]
    inside = np.minimum(inside, 0.16 * (1.75 - slid))   # tongues of peat left lying on it
    on = inside > 0.0
    # folds: long creases along it, and pulled ones across
    a, b = q.n(k + 10, 34.0, 4.0)[sy, sx], q.n(k + 11, 5.0, 13.0)[sy, sx]
    warp = q.n(k + 12, 12.0)[sy, sx]
    m = 1.6 if name == "C" else 1.0
    fold = m * (1.0 - np.minimum(np.abs(a + 0.4 * warp) * 1.4, 1.0)) ** 2 + 0.8 * (1.0 - np.minimum(np.abs(b) * 1.5, 1.0)) ** 2
    soft = q.n(k + 13, 3.2, 2.2)[sy, sx]
    dust = np.clip(0.13 + 0.16 * q.n(k + 14, 9.0)[sy, sx] + 0.10 * q.n(k + 15, 1.6)[sy, sx] - 0.16 * fold
                   + 0.55 * atlas.smoothstep(0.05, 0.0, inside), 0.0, 0.85)
    crumb = q.n(k + 16, 0.8)[sy, sx] > 2.3
    r = q.pick[sy, sx][::-1]
    ids = np.where((r < dust) | crumb, np.where(r < 0.35 * dust, ID_DRY, ID_MID), ID_SHEET)
    c.mid[sy, sx] = np.where(on, ids, c.mid[sy, sx])
    c.shade[sy, sx] = np.where(on, np.clip(1.0 + 0.10 * fold + 0.05 * soft, 0.7, 1.4), c.shade[sy, sx])
    c.ao[sy, sx] = np.where(on, 0.80 + 0.20 * atlas.smoothstep(0.0, 0.08, inside), c.ao[sy, sx])
    c.height[sy, sx] = np.where(on, (-0.035 + 0.017 * fold + 0.004 * soft + 0.012 * crumb), base) * PS / c.ppm


# ==================================================================== checks
def check_regions():
    rects = {"milled": MILLED, "toe": TOE, "face": FACE}
    rects.update({"patch_" + k: v for k, v in PATCHES.items()})
    bad = atlas.region_problems(rects, ATLAS, bands_top=STRIPS["C"][1] + STRIPS["C"][3])
    rows = [COVER] + [STRIPS[k] for k in "ABC"]
    bad += ["two bands meet at row %d" % b[1] for a, b in zip(rows, rows[1:]) if a[1] + a[3] + 6 > b[1]]
    if bad:
        raise ValueError("atlas layout: " + "; ".join(bad))


# ================================================================== painting
def paint(ss=atlas.SS):
    check_regions()
    c = atlas.Canvas(ATLAS, ss, 64.0)
    q = Peat(c)
    paint_cover(q)
    for name in STRIPS:
        paint_strip(q, name)
    paint_milled(q)
    paint_toe(q)
    paint_face(q)
    atlas.paint_patches(c, PATCHES, {"root": (ID_ROOT, 0.92, 1.0), "under": (ID_WET, 0.8, 0.6), "clod": (ID_WET, 1.0, 0.95)})
    c.pad()
    return c


def export(out_dir=os.path.join(HERE, "export")):
    os.makedirs(out_dir, exist_ok=True)
    c = paint()
    path = os.path.join(out_dir, ASSET)
    cav = atlas.cavity(c, radius_px=1.6, depth_m=0.02)
    rough = 0.03 * atlas.noise(c, 13, 14.0) + 0.03 * atlas.noise(c, 14, 1.2)
    out = [atlas.save(atlas.orm(c, SURFACE, rough, 0.45 * cav), path + "_orm.png"),
           atlas.save(atlas.normal_map(c, soften_px=0.45), path + "_normal.png")]
    for v, colours in VARIANTS.items():
        lut = np.zeros((256, 3), np.float32)
        for i, rgb in colours.items():
            lut[i] = rgb
        out.append(atlas.save(atlas.albedo(c, lut, grime=0.22 * cav), "%s_albedo_%s.png" % (path, v)))
    return out


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "export":
        for f in export():
            print(f)
    else:
        print(__doc__)
