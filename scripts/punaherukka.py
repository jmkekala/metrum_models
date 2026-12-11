# SPDX-License-Identifier: GPL-3.0-or-later

"""The red currant family's atlases (CLAUDE.md, Vegetation): punaherukka and
punaherukka_nuori share one cutout atlas of cells and one opaque bark atlas,
painted here and written into each member's export/ under its own name.

    python3 scripts/punaherukka.py export [member ...]   # every member folder present
    python3 scripts/punaherukka.py coverage              # per-cell coverage per mip
    python3 scripts/punaherukka.py sheet OUT.png         # the cutout atlas on grey, to look at

Importing needs numpy alone: the members' build.py files read LAYOUT, the
card sizes and the palette's ids through vegetation.Layout inside Blender.
The painting imports scipy and Pillow, in system Python.

Cutout atlas, 1024, cells from the image's top left (rect_px [x, y, w, h]):
    shoot_a..d   256 x 256 at 640 texels/m (0.40 m): a leafy side shoot on a
                 twig from the card's bottom centre. a: an outer spray; b:
                 late summer, yellowing and leaf spot; c: drooping, some
                 leaves turned to show their pale undersides; d: a young
                 upright shoot, smaller fresh leaves on a red twig
    shoot_e      256 x 256: leaves seen from above, radiating from the
                 centre, for cards lying near level on the crown's top
    cluster_a..c 384 x 384 at 549 texels/m (0.70 m): LOD1's leaf masses,
                 several shoots on one card; c is a young bush's
    strig_a..f   128 x 192 at 800 texels/m (0.16 x 0.24 m): two to four
                 strigs from one point at the card's bottom centre (it
                 hangs, so the card's "up" points down)
    far          256 x 256: the whole bush from the side, the last tier's
    far_young    256 x 256: the same for punaherukka_nuori
Opaque atlas, 512: three bark bands at 256 texels/m along V (old grey-brown
peeling wood, middle-aged, young red-brown), each tiling in V over the full
height and in U over its content once round a stem, and a cut-end cell.
"""

import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import atlas  # noqa: E402

MEMBERS = ("punaherukka", "punaherukka_nuori")
VARIANTS = ("ripe",)
DEFAULT_VARIANT = "ripe"
CUTOFF = 0.5
CUTOUT_SIZE, OPAQUE_SIZE = 1024, 512
BARK_TPM = 256.0
PPM = 640.0                   # the cutout canvas's nominal density (normal map)

# id -> (role, material, (x, y, w, h) from the image's top left)
CELLS = {
    "shoot_a": ("leaf", "cutout", (0, 0, 256, 256)),
    "shoot_b": ("leaf", "cutout", (256, 0, 256, 256)),
    "shoot_c": ("leaf", "cutout", (512, 0, 256, 256)),
    "shoot_d": ("leaf", "cutout", (768, 0, 256, 256)),
    "cluster_a": ("leaf", "cutout", (0, 256, 384, 384)),
    "cluster_b": ("leaf", "cutout", (384, 256, 384, 384)),
    "far": ("far", "cutout", (768, 256, 256, 256)),
    "far_young": ("far", "cutout", (768, 512, 256, 256)),
    "strig_a": ("fruit", "cutout", (0, 640, 128, 192)),
    "strig_b": ("fruit", "cutout", (128, 640, 128, 192)),
    "strig_c": ("fruit", "cutout", (256, 640, 128, 192)),
    "strig_d": ("fruit", "cutout", (0, 832, 128, 192)),
    "strig_e": ("fruit", "cutout", (128, 832, 128, 192)),
    "strig_f": ("fruit", "cutout", (256, 832, 128, 192)),
    "cluster_c": ("leaf", "cutout", (384, 640, 384, 384)),
    "shoot_e": ("leaf", "cutout", (768, 768, 256, 256)),
    "cap": ("wood", "opaque", (484, 4, 24, 24)),
}
# texels per metre on each cutout cell: a card on it is w / tpm by h / tpm
CELL_TPM = {k: (640.0 if k.startswith("shoot") else 548.6 if k.startswith("cluster") else
                800.0 if k.startswith("strig") else None) for k in CELLS}
FAR_SIZE = {"far": (1.45, 1.35), "far_young": (0.80, 1.05)}   # m, the far card's
# opaque bark bands: name -> (x0, x1) of the content, U once round a stem
BANDS = {"bark_old": (8, 168), "bark_mid": (184, 328), "bark_young": (344, 472)}
BAND_RADIUS = {"bark_old": 0.010, "bark_mid": 0.007, "bark_young": 0.005}   # nominal, m
BAND_GUTTER = 8

LAYOUT = dict(cutout_size=CUTOUT_SIZE, opaque_size=OPAQUE_SIZE, cells=CELLS, bands=BANDS,
              bark_tpm=BARK_TPM)


def card_size(cell):
    """(width, height) in metres of a card showing the whole *cell*."""
    _r, _m, (_x, _y, w, h) = CELLS[cell]
    if cell in FAR_SIZE:
        return FAR_SIZE[cell]
    return w / CELL_TPM[cell], h / CELL_TPM[cell]


# ================================================================ palette
# cutout ids
LEAF0, LEAF_N = 10, 16        # top face, green .. late-summer yellow
UNDER0, UNDER_N = 30, 8       # pale grey-green underside .. yellowed
VEIN, VEIN_UNDER = 40, 41
SPOT, SPOT_HALO = 45, 46
PETIOLE, TWIG_YOUNG, TWIG_OLD, STALK = 50, 52, 53, 55
BERRY, BERRY_CORE, BERRY_PALE, CALYX = 60, 61, 62, 63
FAR_STEM = 70
# opaque ids
OLD0, OLD_N = 100, 6
OLD_PEEL, OLD_UNDER, OLD_ALGAE_UNUSED = 110, 111, 112
MID0, MID_N = 120, 6
YOUNG0, YOUNG_N = 130, 6
LENTICEL, CUT_WOOD, CUT_BARK = 140, 150, 151

GREEN, YELLOW = (56, 80, 36), (150, 140, 58)          # sRGB, top face
# The leaf's own colours, which an opt-in grade scales (berries, twigs and
# stems keep theirs)
LEAF_IDS = (tuple(range(LEAF0, LEAF0 + LEAF_N)) + tuple(range(UNDER0, UNDER0 + UNDER_N))
            + (VEIN, VEIN_UNDER, SPOT, SPOT_HALO))
# An opt-in leaf grade, a candidate look and not the catalog's:
# METRUM_LEAF_GRADE=bright in the environment of both rebuild steps. It
# scales the leaf colours in linear light, by "leaf" on the leaf cells and by
# "far" on the far cells, whose crown shading is painted in (their crossed
# cards carry little COLOR_0 occlusion), so a far tier keeps the near tiers'
# brightness; vegetation.py lifts the cards' occlusion floor with it. Unset,
# the textures are the catalog's, byte for byte.
LEAF_GRADES = {"bright": {"leaf": 2.0, "far": 2.35}}
LEAF_GRADE = os.environ.get("METRUM_LEAF_GRADE") or None
if LEAF_GRADE is not None and LEAF_GRADE not in LEAF_GRADES:
    raise ValueError("METRUM_LEAF_GRADE is %r, not %s"
                     % (LEAF_GRADE, " or ".join(LEAF_GRADES)))
UNDER_GREEN, UNDER_YELLOW = (112, 128, 92), (160, 152, 92)


def _ramp(a, b, n):
    la, lb = atlas.srgb_to_linear(a), atlas.srgb_to_linear(b)
    out = []
    for i in range(n):
        t = (i / (n - 1)) ** 1.3
        out.append(tuple(float(v) for v in atlas.linear_to_srgb(la + (lb - la) * t)))
    return out


def lut_cutout(variant=DEFAULT_VARIANT):
    if variant not in VARIANTS:
        raise ValueError(variant)
    lut = np.zeros((256, 3), np.float32)
    lut[:] = (70, 90, 45)
    for i, col in enumerate(_ramp(GREEN, YELLOW, LEAF_N)):
        lut[LEAF0 + i] = col
    for i, col in enumerate(_ramp(UNDER_GREEN, UNDER_YELLOW, UNDER_N)):
        lut[UNDER0 + i] = col
    lut[VEIN] = (84, 106, 52)
    lut[VEIN_UNDER] = (138, 150, 112)
    lut[SPOT] = (92, 66, 40)
    lut[SPOT_HALO] = (128, 118, 56)
    lut[PETIOLE] = (124, 62, 46)
    lut[TWIG_YOUNG] = (112, 72, 52)
    lut[TWIG_OLD] = (100, 90, 80)
    lut[STALK] = (104, 96, 52)
    lut[BERRY] = (170, 26, 32)
    lut[BERRY_CORE] = (204, 50, 46)
    lut[BERRY_PALE] = (196, 74, 40)
    lut[CALYX] = (64, 40, 28)
    lut[FAR_STEM] = (96, 82, 68)
    return lut


SURFACE_CUTOUT = {i: (0.66, 0.0) for i in range(LEAF0, LEAF0 + LEAF_N)}
SURFACE_CUTOUT.update({i: (0.72, 0.0) for i in range(UNDER0, UNDER0 + UNDER_N)})
SURFACE_CUTOUT.update({VEIN: (0.60, 0.0), VEIN_UNDER: (0.70, 0.0), SPOT: (0.75, 0.0),
                       SPOT_HALO: (0.70, 0.0), PETIOLE: (0.58, 0.0), TWIG_YOUNG: (0.80, 0.0),
                       TWIG_OLD: (0.88, 0.0), STALK: (0.62, 0.0), BERRY: (0.34, 0.0),
                       BERRY_CORE: (0.32, 0.0), BERRY_PALE: (0.36, 0.0), CALYX: (0.80, 0.0),
                       FAR_STEM: (0.88, 0.0), atlas.UNPAINTED: (0.66, 0.0)})


def lut_opaque(variant=DEFAULT_VARIANT):
    if variant not in VARIANTS:
        raise ValueError(variant)
    lut = np.zeros((256, 3), np.float32)
    lut[:] = (100, 90, 80)
    for i, col in enumerate(_ramp((70, 62, 54), (112, 102, 90), OLD_N)):
        lut[OLD0 + i] = col
    lut[OLD_PEEL] = (128, 116, 100)
    lut[OLD_UNDER] = (104, 64, 48)
    for i, col in enumerate(_ramp((76, 58, 48), (108, 90, 76), MID_N)):
        lut[MID0 + i] = col
    for i, col in enumerate(_ramp((96, 54, 42), (100, 90, 56), YOUNG_N)):
        lut[YOUNG0 + i] = col
    lut[LENTICEL] = (150, 132, 110)
    lut[CUT_WOOD] = (168, 150, 112)
    lut[CUT_BARK] = (92, 78, 66)
    return lut


SURFACE_OPAQUE = {i: (0.92, 0.0) for i in range(OLD0, OLD0 + OLD_N)}
SURFACE_OPAQUE.update({i: (0.88, 0.0) for i in range(MID0, MID0 + MID_N)})
SURFACE_OPAQUE.update({i: (0.86, 0.0) for i in range(YOUNG0, YOUNG0 + YOUNG_N)})
SURFACE_OPAQUE.update({OLD_PEEL: (0.90, 0.0), OLD_UNDER: (0.86, 0.0), LENTICEL: (0.88, 0.0),
                       CUT_WOOD: (0.85, 0.0), CUT_BARK: (0.92, 0.0),
                       atlas.UNPAINTED: (0.90, 0.0)})


# ================================================================ layout
def problems():
    """What is wrong with the layout: cells off their atlas or overlapping,
    bands out of order."""
    out = []
    items = list(CELLS.items())
    for i, (a, (_r, ma, (ax, ay, aw, ah))) in enumerate(items):
        size = CUTOUT_SIZE if ma == "cutout" else OPAQUE_SIZE
        if ax < 0 or ay < 0 or ax + aw > size or ay + ah > size:
            out.append("cell %s runs off its atlas" % a)
        for b, (_r2, mb, (bx, by, bw, bh)) in items[i + 1:]:
            if ma == mb and ax < bx + bw and bx < ax + aw and ay < by + bh and by < ay + ah:
                out.append("cells %s and %s overlap" % (a, b))
    x = 0
    for name, (x0, x1) in BANDS.items():
        if x0 - BAND_GUTTER < x or x1 + BAND_GUTTER > OPAQUE_SIZE:
            out.append("band %s and its gutter overlap the one before" % name)
        x = x1 + BAND_GUTTER
    _r, _m, (cx, _cy, _cw, _ch) = CELLS["cap"]
    if cx < x:
        out.append("the cap cell overlaps the bands")
    return out


def canvas_rect(cell, size=CUTOUT_SIZE):
    """(x0, y0, w, h) of *cell* in canvas pixels (V up from the bottom)."""
    _r, _m, (x, y, w, h) = CELLS[cell]
    return x, size - y - h, w, h


# ================================================================ painters
def _wrap(a):
    return (a + np.pi) % (2.0 * np.pi) - np.pi


class Leaf:
    """A palmate currant leaf's outline: three main lobes and two smaller
    basal ones (or three lobes, the basal ones faint), a cordate base, and a
    toothed margin; radius as a fraction of R by angle from the tip."""

    def __init__(self, rng, lobes=5):
        j = rng.uniform(-0.08, 0.08, 4)
        basal = 0.55 if lobes == 5 else 0.18
        self.lobes = [(0.0, 1.0), (0.95 + j[0], 0.84 + j[1] * 0.5), (-0.95 + j[1], 0.84 - j[0] * 0.5),
                      (1.85 + j[2], basal), (-1.85 + j[3], basal)]
        self.teeth = rng.randint(30, 42)
        self.tooth = rng.uniform(0.035, 0.055)
        self.width = rng.uniform(0.38, 0.46)

    def r(self, th):
        th = _wrap(th)
        r = 0.55
        for t0, a in self.lobes:
            r = r + a * 0.47 * np.exp(-(_wrap(th - t0) / self.width) ** 2)
        r = r * (1.0 - 0.8 * np.exp(-(_wrap(th - np.pi) / 0.36) ** 2))
        frac = (th / (2.0 * np.pi) * self.teeth) % 1.0
        return r * (1.0 + self.tooth * (1.0 - 2.0 * frac))

    def tips(self):
        return [(t0, float(self.r(np.array(t0)))) for t0, a in self.lobes if a > 0.3]


class Painter:
    """Draws on one cutout canvas: leaves, twigs, petioles, berries, each
    with its id, shade, AO and height, and a contact-occlusion halo on what
    lies under it."""

    def __init__(self, c, seed):
        self.c = c
        self.rng = np.random.RandomState(seed)
        self.nz = atlas.noise(c, seed + 7, 3.0)          # small tone noise, unit variance
        self.clip = None

    def cell(self, cell):
        """Clip everything drawn from now on to *cell*, 2 px inside it."""
        x0, y0, w, h = canvas_rect(cell)
        self.clip = (x0 + 2, x0 + w - 2, y0 + 2, y0 + h - 2)

    def _field(self, x0, x1, y0, y1):
        if self.clip is not None:
            cx0, cx1, cy0, cy1 = self.clip
            x0, x1, y0, y1 = max(x0, cx0), min(x1, cx1), max(y0, cy0), min(y1, cy1)
            if x1 <= x0 or y1 <= y0:
                x1, y1 = x0, y0
        return self.c.field(x0, x1, y0, y1)

    def _halo(self, sy, sx, mask, ao=0.80, shade=0.92):
        c = self.c
        under = mask & (c.mid[sy, sx] != atlas.UNPAINTED)
        c.ao[sy, sx][under] *= ao
        c.shade[sy, sx][under] *= shade

    def stroke(self, pts, w0, w1, mid, hs, shade=1.0, rel=0.6):
        """A tapering line through *pts* (canvas px), width *w0* to *w1*,
        rounded in height like a stem of that width."""
        c = self.c
        pts = [np.asarray(p, np.float32) for p in pts]
        n = len(pts) - 1
        for k in range(n):
            a, b = pts[k], pts[k + 1]
            wa = w0 + (w1 - w0) * k / n
            wb = w0 + (w1 - w0) * (k + 1) / n
            m = max(wa, wb) + 1.5
            sy, sx, Y, X = self._field(min(a[0], b[0]) - m, max(a[0], b[0]) + m,
                                       min(a[1], b[1]) - m, max(a[1], b[1]) + m)
            if Y.size == 0:
                continue
            d = b - a
            ll = max(float(d @ d), 1e-9)
            t = np.clip(((X - a[0]) * d[0] + (Y - a[1]) * d[1]) / ll, 0.0, 1.0)
            dist = np.hypot(X - (a[0] + t * d[0]), Y - (a[1] + t * d[1]))
            half = 0.5 * (wa + (wb - wa) * t)
            hit = dist <= half
            self._halo(sy, sx, (dist <= half + 1.2) & ~hit, 0.88, 0.96)
            q = np.clip(dist / np.maximum(half, 1e-3), 0, 1)
            c.mid[sy, sx][hit] = mid
            c.shade[sy, sx][hit] = (shade * (0.9 + 0.1 * np.sqrt(1 - q * q)))[hit]
            c.ao[sy, sx][hit] = 1.0
            c.height[sy, sx][hit] = (hs * rel * half / PPM * np.sqrt(1 - q * q))[hit]

    def leaf(self, o, R, ang, shape, hs, tone=1.0, yellow=0.0, under=False, spots=0, depth=1.0):
        """A leaf with its petiole's insertion at *o*, radius *R* px, its
        tip toward angle *ang* (canvas, radians), *yellow* 0..1 toward the
        margin, its underside showing when *under*, *spots* leaf spots, and
        AO *depth* (0.75 deep in the shoot .. 1 on top)."""
        c, rng = self.c, self.rng
        ox, oy = o
        pad = R * 1.25 + 2.0
        sy, sx, Y, X = self._field(ox - pad, ox + pad, oy - pad, oy + pad)
        if Y.size == 0:
            return
        dx, dy = X - ox, Y - oy
        d = np.hypot(dx, dy)
        th = np.arctan2(dy, dx) - ang
        rr = R * shape.r(th)
        inside = d <= rr
        self._halo(sy, sx, (d <= rr * 1.10 + 1.0) & ~inside)
        q = np.clip(d / np.maximum(rr, 1e-3), 0.0, 1.0)
        nz = self.nz[sy, sx]
        vein = np.zeros(Y.shape, np.float32)
        for t0, rt in shape.tips():
            a = ang + t0
            tip = np.array([ox + np.cos(a) * R * rt * 0.86, oy + np.sin(a) * R * rt * 0.86])
            dv = tip - np.array([ox, oy])
            ll = float(dv @ dv)
            t = np.clip((dx * dv[0] + dy * dv[1]) / ll, 0.0, 1.0)
            dist = np.hypot(dx - t * dv[0], dy - t * dv[1])
            wv = 0.55 * (1.0 - 0.55 * t) * max(R / 24.0, 0.5)
            vein = np.maximum(vein, np.clip(1.0 - dist / np.maximum(wv, 0.2), 0.0, 1.0))
        yl = np.clip(yellow * (0.25 + 1.0 * q ** 1.6) + 0.10 * nz, 0.0, 1.0)
        if under:
            ids = UNDER0 + np.round(yl * (UNDER_N - 1)).astype(np.int32)
            vid = VEIN_UNDER
        else:
            ids = LEAF0 + np.round(yl * (LEAF_N - 1)).astype(np.int32)
            vid = VEIN
        ids = np.where(vein > 0.5, vid, ids).astype(np.uint8)
        c.mid[sy, sx][inside] = ids[inside]
        sh = tone * (0.95 + 0.06 * (1.0 - q) + 0.025 * nz)
        c.shade[sy, sx][inside] = sh[inside]
        c.ao[sy, sx][inside] = depth
        hgt = hs * (0.0012 * (1.0 - q * q) - 0.0004 * vein * (1.0 if not under else -1.0))
        c.height[sy, sx][inside] = hgt[inside]
        for _k in range(spots):
            rad = R * rng.uniform(0.2, 0.7)
            a = ang + rng.uniform(-2.2, 2.2)
            sxp, syp = ox + np.cos(a) * rad, oy + np.sin(a) * rad
            r0 = max(R / 24.0, 0.4) * rng.uniform(0.6, 1.4)
            self.spot(sxp, syp, r0, inside_of=(ox, oy, R, ang, shape))

    def spot(self, x, y, r, inside_of):
        c = self.c
        ox, oy, R, ang, shape = inside_of
        sy, sx, Y, X = self._field(x - 2.2 * r - 1, x + 2.2 * r + 1, y - 2.2 * r - 1, y + 2.2 * r + 1)
        if Y.size == 0:
            return
        d = np.hypot(X - x, Y - y)
        own = np.hypot(X - ox, Y - oy) <= R * shape.r(np.arctan2(Y - oy, X - ox) - ang)
        halo = own & (d <= 1.6 * r) & (d > r)
        core = own & (d <= r)
        c.mid[sy, sx][halo] = SPOT_HALO
        c.mid[sy, sx][core] = SPOT

    def berry(self, x, y, r, hs, pale=False, depth=1.0, tone=1.0, tip=None):
        """A round berry of radius *r* px, its calyx remnant toward *tip*
        (an angle) when given."""
        c = self.c
        sy, sx, Y, X = self._field(x - r - 2, x + r + 2, y - r - 2, y + r + 2)
        if Y.size == 0:
            return
        d = np.hypot(X - x, Y - y)
        hit = d <= r
        self._halo(sy, sx, (d <= r * 1.18 + 0.8) & ~hit, 0.74, 0.88)
        q = np.clip(d / r, 0, 1)
        ids = np.where(q < 0.5, BERRY_CORE, BERRY_PALE if pale else BERRY).astype(np.uint8)
        c.mid[sy, sx][hit] = ids[hit]
        c.shade[sy, sx][hit] = (tone * (1.0 - 0.22 * q ** 3))[hit]
        c.ao[sy, sx][hit] = depth
        c.height[sy, sx][hit] = (hs * (r / PPM) * 0.8 * np.sqrt(1.0 - q * q))[hit]
        if tip is not None:
            cx, cy = x + np.cos(tip) * r * 0.78, y + np.sin(tip) * r * 0.78
            cal = (np.hypot(X - cx, Y - cy) <= max(0.45, r * 0.16)) & hit
            c.mid[sy, sx][cal] = CALYX


def _bezier(p0, p1, p2, n):
    t = np.linspace(0.0, 1.0, n)[:, None]
    p0, p1, p2 = (np.asarray(p, np.float64) for p in (p0, p1, p2))
    return (1 - t) ** 2 * p0 + 2 * (1 - t) * t * p1 + t * t * p2


def paint_shoot(P, cell, seed, style):
    """A side shoot across *cell*: a twig from the bottom centre curving up,
    leaves alternating on petioles, the deepest first."""
    P.cell(cell)
    rng = np.random.RandomState(seed)
    x0, y0, w, h = canvas_rect(cell)
    k = CELL_TPM[cell] / PPM
    hs = 1.0 * k
    s = w / 256.0
    young = style == "young"
    bend = rng.uniform(-0.18, 0.18) * w
    p0 = (x0 + w * 0.5, y0 + 3)
    p2 = (x0 + w * 0.5 + bend * 0.9, y0 + h * (0.80 if young else 0.70))
    p1 = (x0 + w * 0.5 - bend * 0.2, y0 + h * 0.45)
    twig = _bezier(p0, p1, p2, 12)
    # a slight zigzag at the nodes, as a currant shoot grows
    perp = np.array([1.0, 0.0])
    twig[1:-1] += perp * rng.uniform(-1.0, 1.0, (10, 1)) * 2.0 * s
    P.stroke(twig, (3.4 if not young else 2.6) * s, 1.2 * s,
             TWIG_YOUNG if young or style != "outer" else TWIG_OLD, hs)
    n = rng.randint(12, 15) if not young else rng.randint(12, 15)
    leaves = []
    drop = style == "droop"
    # older shoots carry spurs: two or three leaves from one node
    fs = []
    if young:
        fs = [0.16 + 0.80 * i / (n - 1) + rng.uniform(-0.02, 0.02) for i in range(n)]
    else:
        nodes = rng.randint(7, 9)
        for k in range(nodes):
            f = 0.18 + 0.78 * k / (nodes - 1) + rng.uniform(-0.03, 0.03)
            fs += [min(f, 0.97)] * (1 if k == nodes - 1 else int(rng.choice([1, 2, 2, 3])))
    n = len(fs)
    for i in range(n):
        f = fs[i]
        j = min(int(f * 11), 10)
        tx, ty = twig[j] + (twig[j + 1] - twig[j]) * (f * 11 - j)
        tang = twig[j + 1] - twig[j]
        up = float(np.arctan2(tang[1], tang[0]))
        side = 1 if i % 2 else -1
        R = (rng.uniform(23, 29) if not young else rng.uniform(17, 22)) * s * (1.08 - 0.28 * f)
        # petioles stand out from the twig, the blade carrying on their line
        pa = up + side * (rng.uniform(1.05, 1.5) if not young else rng.uniform(0.8, 1.3))
        if drop:
            pa = up + side * rng.uniform(1.25, 2.0)
        pet = R * (rng.uniform(0.9, 2.2) if not young else rng.uniform(0.9, 1.5))
        if i and fs[i] == fs[i - 1]:
            side = -side if rng.uniform() < 0.5 else side
            pa = up + side * rng.uniform(0.2, 1.6)
        ox = tx + np.cos(pa) * pet
        oy = ty + np.sin(pa) * pet
        ox = float(np.clip(ox, x0 + R * 1.02 + 3, x0 + w - R * 1.02 - 3))
        oy = float(np.clip(oy, y0 + R * 0.9 + 3, y0 + h - R * 1.05 - 3))
        oy = max(oy, y0 + 0.16 * h + R * 0.5)
        ang = np.arctan2(oy - ty, ox - tx) + rng.uniform(-0.25, 0.25)
        if drop:
            ang -= side * rng.uniform(0.2, 0.6)
        leaves.append((rng.uniform(), (tx, ty), (ox, oy), R, ang))
    if not young:
        tip = twig[-1]
        R = rng.uniform(17, 22) * s
        leaves.append((2.0, tuple(tip), (float(tip[0]), float(min(tip[1] + R * 0.9, y0 + h - R - 3))),
                       R, np.pi / 2 + rng.uniform(-0.3, 0.3)))
    leaves.sort(key=lambda e: e[0])
    for order, (_z, base, o, R, ang) in enumerate(leaves):
        depth = 0.80 + 0.20 * order / max(len(leaves) - 1, 1)
        under = (style == "droop" and rng.uniform() < 0.40) or (rng.uniform() < 0.06)
        yellow = {"autumn": rng.uniform(0.08, 0.6), "young": rng.uniform(0.0, 0.08)}.get(
            style, rng.uniform(0.0, 0.30))
        spots = {"autumn": rng.randint(0, 4)}.get(style, rng.randint(0, 2) * (rng.uniform() < 0.30))
        if young:
            spots = 0
        mid = (base[0] * 0.5 + o[0] * 0.5, base[1] * 0.5 + o[1] * 0.5 + 2 * s)
        P.stroke([base, mid, o], 1.5 * s, 1.1 * s, PETIOLE, hs, rel=0.5)
        tone = rng.uniform(0.88, 1.05) * (1.04 if young else 1.0)
        P.leaf(o, R, ang, Leaf(rng, 5 if rng.uniform() < 0.7 else 3), hs, tone, yellow, under,
               spots, depth)


def paint_top(P, cell, seed):
    """Leaves seen from above: petioles radiating from the centre, the tips
    outward, the inner ones on top."""
    P.cell(cell)
    rng = np.random.RandomState(seed)
    x0, y0, w, h = canvas_rect(cell)
    hs = CELL_TPM[cell] / PPM
    cx, cy = x0 + w / 2, y0 + h / 2
    entries = []
    for i in range(11):
        a = 2 * np.pi * i / 11 + rng.uniform(-0.2, 0.2)
        rad = rng.uniform(55, 88) if i % 2 else rng.uniform(28, 48)
        R = rng.uniform(19, 25)
        rad = min(rad, w / 2 - R * 1.05 - 4)
        entries.append((-rad, a, rad, R))
    entries.sort()
    for order, (_k, a, rad, R) in enumerate(entries):
        o = (cx + np.cos(a) * (rad - R * 0.4), cy + np.sin(a) * (rad - R * 0.4))
        P.stroke([(cx, cy), o], 1.5, 1.1, PETIOLE, hs, rel=0.5)
        P.leaf(o, R, a, Leaf(rng, 5), hs, rng.uniform(0.9, 1.05), rng.uniform(0.0, 0.25),
               False, rng.randint(0, 3), 0.82 + 0.18 * order / 10)
    P.stroke([(cx - 3, cy - 2), (cx + 2, cy + 3)], 3.0, 2.0, TWIG_YOUNG, hs)


def paint_cluster(P, cell, seed, young=False):
    """LOD1's leaf mass: three or four shoots fanning from the bottom centre
    with leaves round them, filling the cell's upper four fifths."""
    P.cell(cell)
    rng = np.random.RandomState(seed)
    x0, y0, w, h = canvas_rect(cell)
    hs = CELL_TPM[cell] / PPM
    s = w / 384.0
    n_sh = 4 if not young else 3
    twigs = []
    for i in range(n_sh):
        a = np.pi / 2 + (i - (n_sh - 1) / 2) * (0.42 if not young else 0.30) + rng.uniform(-0.08, 0.08)
        L = h * rng.uniform(0.62, 0.78)
        p0 = (x0 + w / 2 + (i - 1.5) * 4 * s, y0 + 3)
        p2 = (x0 + w / 2 + np.cos(a) * L, y0 + 3 + np.sin(a) * L)
        p1 = (p0[0] + (p2[0] - p0[0]) * 0.3, p0[1] + (p2[1] - p0[1]) * 0.6)
        twigs.append(_bezier(p0, p1, p2, 10))
    for tw in twigs:
        P.stroke(tw, 3.2 * s, 1.2 * s, TWIG_YOUNG if young else TWIG_OLD, hs)
    leaves = []
    for tw in twigs:
        R = rng.uniform(17, 22) * s
        tip = tw[-1]
        leaves.append((rng.uniform(0.6, 1.0), tuple(tw[-2]),
                       (float(np.clip(tip[0], x0 + R + 3, x0 + w - R - 3)),
                        float(np.clip(tip[1], y0 + R + 3, y0 + h - R - 3))), R,
                       float(np.arctan2(tip[1] - tw[-2][1], tip[0] - tw[-2][0]))))
        m = rng.randint(9, 12)
        for i in range(m):
            f = 0.18 + 0.78 * i / (m - 1)
            j = min(int(f * 9), 8)
            tx, ty = tw[j]
            side = 1 if (i % 2) else -1
            R = (rng.uniform(21, 27) if not young else rng.uniform(16, 21)) * s
            seg = tw[min(j + 1, 9)] - tw[j]
            base_ang = np.arctan2(seg[1], seg[0])
            ang = base_ang + side * rng.uniform(0.6, 1.3)
            pet = R * rng.uniform(0.9, 1.4)
            ox = float(np.clip(tx + np.cos(ang) * pet, x0 + R * 1.05 + 3, x0 + w - R * 1.05 - 3))
            oy = float(np.clip(ty + np.sin(ang) * pet, y0 + 0.16 * h + R, y0 + h - R * 1.05 - 3))
            leaves.append((rng.uniform(), (tx, ty), (ox, oy), R, ang))
    leaves.sort(key=lambda e: e[0])
    for order, (_z, base, o, R, ang) in enumerate(leaves):
        P.stroke([base, o], 1.5 * s, 1.1 * s, PETIOLE, hs, rel=0.5)
        under = rng.uniform() < 0.12
        P.leaf(o, R, ang, Leaf(rng, 5 if rng.uniform() < 0.7 else 3), hs, rng.uniform(0.86, 1.04),
               rng.uniform(0.0, 0.08 if young else 0.35), under,
               0 if young else rng.randint(0, 2) * (rng.uniform() < 0.35),
               0.74 + 0.26 * order / max(len(leaves) - 1, 1))


def paint_strigs(P, cell, seed):
    """Two to four strigs from one point at the cell's bottom centre (the
    card hangs: they point down on the bush), berries largest at the base."""
    P.cell(cell)
    rng = np.random.RandomState(seed)
    x0, y0, w, h = canvas_rect(cell)
    hs = CELL_TPM[cell] / PPM
    n = rng.randint(2, 5)
    ax, ay = x0 + w / 2, y0 + 3
    for i in range(n):
        spread = (i - (n - 1) / 2) * 0.20 + rng.uniform(-0.06, 0.06)
        a = np.pi / 2 + spread
        L = rng.uniform(64, 120) * min(1.0, (h - 12) / 120.0)
        stalk = _bezier((ax, ay), (ax + np.cos(a) * L * 0.6, ay + np.sin(a) * L * 0.35),
                        (ax + np.cos(a) * L * 0.85 + rng.uniform(-6, 6), ay + np.sin(a) * L), 14)
        stalk[:, 0] = np.clip(stalk[:, 0], x0 + 8, x0 + w - 8)
        P.stroke(stalk, 1.4, 0.8, STALK, hs, rel=0.5)
        nb = rng.randint(8, 21)
        berries = []
        for b in range(nb):
            f = 0.24 + 0.76 * b / max(nb - 1, 1)
            j = min(int(f * 13), 12)
            p = stalk[j] + (stalk[j + 1] - stalk[j]) * (f * 13 - j)
            tang = stalk[j + 1] - stalk[j]
            tang = tang / max(np.linalg.norm(tang), 1e-6)
            nrm = np.array([-tang[1], tang[0]])
            r = rng.uniform(4.0, 4.8) * (1.0 - 0.28 * f)        # 10..7 mm at 800 t/m
            off = (1 if b % 2 else -1) * r * rng.uniform(0.45, 0.85)
            c = p + nrm * off + tang * rng.uniform(-1, 1)
            c[0] = np.clip(c[0], x0 + r + 3, x0 + w - r - 3)
            c[1] = np.clip(c[1], y0 + r + 3, y0 + h - r - 3)
            berries.append((rng.uniform(), p, c, r))
        berries.sort(key=lambda e: e[0])
        for order, (_z, p, c, r) in enumerate(berries):
            P.stroke([p, c], 0.8, 0.7, STALK, hs, rel=0.4)
            P.berry(float(c[0]), float(c[1]), r, hs, pale=rng.uniform() < 0.04,
                    depth=0.80 + 0.2 * order / max(len(berries) - 1, 1),
                    tone=rng.uniform(0.86, 1.06), tip=np.pi / 2 + rng.uniform(-0.5, 0.5))


# The far cells are calibrated against the near tiers' renders (notes.md,
# Texture set). profile: per height band from the ground, as fractions of
# the cell (t, the band's top; half-width; the fill a side view of the near
# tiers shows there), measured from ortho renders of LOD0 at eight yaws.
# The cards cross, so a side view sees about CROSS_LAYERS of them over one
# another: each card's own fill is 1 - (1 - fill) ** (1 / CROSS_LAYERS).
CROSS_LAYERS = 2.5
FAR = {
    "far": dict(
        profile=[(0.10, 0.07, 0.42), (0.20, 0.09, 0.40), (0.30, 0.12, 0.38), (0.40, 0.27, 0.66),
                 (0.50, 0.31, 0.86), (0.60, 0.45, 0.84), (0.70, 0.44, 0.84), (0.78, 0.36, 0.57),
                 (0.88, 0.14, 0.35), (0.96, 0.10, 0.05)],
        R=(3.6, 5.4), foot=0.30, stems=6, berries=24, depth=(0.47, 0.81), seed_tone=0.0),
    "far_young": dict(
        profile=[(0.10, 0.06, 0.40), (0.20, 0.07, 0.38), (0.30, 0.10, 0.40), (0.45, 0.26, 0.60),
                 (0.60, 0.40, 0.70), (0.75, 0.42, 0.66), (0.88, 0.32, 0.45), (0.985, 0.16, 0.12)],
        R=(3.0, 4.6), foot=0.30, stems=4, berries=0, depth=(0.62, 1.0), seed_tone=0.0),
}


def far_row(p, t):
    """(half-width, fill) of the far bush at height fraction *t*."""
    for top, hw, fill in p["profile"]:
        if t <= top:
            return hw, fill
    return 0.0, 0.0


def paint_far(P, cell, seed):
    """The whole bush from the side at the last tier's size: the bare foot's
    stems, then the crown as many small leaves, band by band until each
    card's own fill gives the side view the near tiers show, darker within,
    and red strigs low on the outer crown."""
    P.cell(cell)
    rng = np.random.RandomState(seed)
    p = FAR[cell]
    c = P.c
    x0, y0, w, h = canvas_rect(cell)
    hs = 0.3
    cx = x0 + w / 2
    for i in range(p["stems"]):
        u = (i + 0.5) / p["stems"] - 0.5
        top_t = p["foot"] + rng.uniform(0.04, 0.12)
        hw, _f = far_row(p, p["foot"] * 0.95)
        q0 = (cx + u * 2 * hw * w * 0.55, y0 + 2)
        q2 = (cx + u * 2 * hw * w * 1.1, y0 + top_t * h)
        P.stroke(_bezier(q0, ((q0[0] * 0.7 + q2[0] * 0.3), (q0[1] + q2[1]) / 2), q2, 8),
                 1.6, 1.0, FAR_STEM, hs)
    lo, hi = p["depth"]
    bottom = 0.0
    for top, hw, fill in p["profile"]:
        if top <= p["foot"] * 0.9 or hw <= 0:
            bottom = top
            continue
        want = 1.0 - (1.0 - fill) ** (1.0 / CROSS_LAYERS)
        ya, yb = y0 + bottom * h, y0 + top * h
        xa, xb = cx - hw * w, cx + hw * w
        sy, sx = c.sl(xa, xb, ya, yb)
        Y, X = c.coords(sy, sx)
        # the envelope: an ellipse-ish band, softer at its sides
        env = np.abs(X - cx) <= hw * w
        for _k in range(4000):
            if _k % 8 == 0:
                got = (c.mid[sy, sx][env] != atlas.UNPAINTED).mean() if env.any() else 1.0
                if got >= want:
                    break
            t = rng.uniform(bottom, top)
            s = rng.uniform(-1.0, 1.0)
            R = rng.uniform(*p["R"])
            x = float(np.clip(cx + s * hw * w, x0 + R + 3, x0 + w - R - 3))
            y = float(np.clip(y0 + t * h, y0 + R + 3, y0 + h - R - 3))
            rim = abs(s) ** 1.5 * 0.55 + 0.45 * t
            depth = lo + (hi - lo) * min(1.0, rim)
            P.leaf((x, y), R, rng.uniform(0, 2 * np.pi), Leaf(rng, 5), hs,
                   depth * rng.uniform(0.92, 1.06), rng.uniform(0.0, 0.3), rng.uniform() < 0.07, 0,
                   max(lo, depth))
        bottom = top
    for _b in range(p["berries"]):
        t = rng.uniform(0.34, 0.66)
        hw, _f = far_row(p, t)
        s = rng.uniform(0.35, 1.0) * (1 if rng.uniform() < 0.5 else -1)
        x, y = cx + s * hw * w, y0 + t * h
        for q in range(rng.randint(2, 5)):              # a strig: a short hanging row
            P.berry(float(x + rng.uniform(-0.8, 0.8)), float(y - q * 2.6), rng.uniform(1.3, 1.9),
                    hs, depth=0.9, tone=0.95)


def paint_cutout():
    """The cutout canvas, painted and padded, and its alpha (coverage)."""
    c = atlas.Canvas(size=CUTOUT_SIZE, ss=atlas.SS, ppm=PPM)
    P = Painter(c, 11)
    paint_shoot(P, "shoot_a", 101, "outer")
    paint_shoot(P, "shoot_b", 102, "autumn")
    paint_shoot(P, "shoot_c", 103, "droop")
    paint_shoot(P, "shoot_d", 104, "young")
    paint_top(P, "shoot_e", 105)
    paint_cluster(P, "cluster_a", 201)
    paint_cluster(P, "cluster_b", 202)
    paint_cluster(P, "cluster_c", 203, young=True)
    for i, k in enumerate("abcdef"):
        paint_strigs(P, "strig_" + k, 301 + i)
    paint_far(P, "far", 401)
    paint_far(P, "far_young", 402)
    check_cells(c)
    alpha = atlas.box((c.mid != atlas.UNPAINTED).astype(np.float32), c.ss)
    c.pad()
    return c, alpha


def check_cells(c):
    """Every painted sample lies inside a cutout cell, 2 px or more from its
    edge (a cell's per-cell mips never take another's texels)."""
    painted = c.mid != atlas.UNPAINTED
    inner = np.zeros_like(painted)
    for k, (_r, m, _rect) in CELLS.items():
        if m != "cutout":
            continue
        x0, y0, w, h = canvas_rect(k)
        sy, sx = c.sl(x0 + 2, x0 + w - 2, y0 + 2, y0 + h - 2)
        inner[sy, sx] = True
    stray = painted & ~inner
    if stray.any():
        ys, xs = np.nonzero(stray)
        raise ValueError("%d samples painted outside the cells, e.g. at px (%.1f, %.1f)"
                         % (len(ys), xs[0] / c.ss, ys[0] / c.ss))


# ================================================================== bark
def _periodic_noise(rows, cols, sx, sy, seed):
    """Unit-variance noise on a (rows, cols) grid, periodic in both axes,
    blurred sx by sy samples."""
    rs = np.random.RandomState(seed)
    white = rs.standard_normal((rows, cols))
    fy = np.fft.fftfreq(rows)[:, None]
    fx = np.fft.rfftfreq(cols)[None, :]
    g = np.exp(-2.0 * np.pi ** 2 * ((fx * sx) ** 2 + (fy * sy) ** 2))
    out = np.fft.irfft2(np.fft.rfft2(white) * g, s=(rows, cols))
    out -= out.mean()
    return (out / max(out.std(), 1e-12)).astype(np.float32)


def paint_opaque():
    """The bark canvas: three bands, each periodic in U over its content
    and in V over the sheet, carried into its gutters, and the cut-end
    cell. Returns the canvas and, per band, metres per sample along U (the
    normal map's anisotropy)."""
    c = atlas.Canvas(size=OPAQUE_SIZE, ss=atlas.SS, ppm=BARK_TPM)
    n = OPAQUE_SIZE * c.ss
    du = {}
    for bi, (name, (x0, x1)) in enumerate(BANDS.items()):
        cols = int(round((x1 - x0) * c.ss))
        u_m = 2.0 * np.pi * BAND_RADIUS[name] / cols            # metres per sample in U
        v_m = 1.0 / (BARK_TPM * c.ss)
        du[name] = u_m
        # noise sigmas in samples, from metres
        def nz(seed, su, sv):
            return _periodic_noise(n, cols, su / u_m, sv / v_m, seed + 17 * bi)
        tone = nz(1, 0.004, 0.05)
        fine = nz(2, 0.0012, 0.008)
        if name == "bark_old":
            strips = nz(3, 0.0025, 0.12)                        # long peeling strips
            peel = strips > 0.9
            lift = np.clip((strips - 0.9) / 0.5, 0, 1)
            under = (strips > 0.55) & ~peel
            ids = OLD0 + np.clip(np.round((tone * 0.35 + 0.5) * (OLD_N - 1)), 0, OLD_N - 1)
            ids = np.where(peel, OLD_PEEL, np.where(under, OLD_UNDER, ids))
            height = 0.0008 * fine + 0.0012 * lift - 0.0006 * under
            shade = 0.94 + 0.06 * fine
        else:
            base = MID0 if name == "bark_mid" else YOUNG0
            nn = MID_N if name == "bark_mid" else YOUNG_N
            ids = base + np.clip(np.round((tone * 0.3 + 0.5) * (nn - 1)), 0, nn - 1)
            # lenticels: short horizontal dashes (long in U, as U is stretched)
            len_noise = nz(4, 0.0016, 0.0008)
            lent = len_noise > 2.3
            ids = np.where(lent, LENTICEL, ids)
            height = 0.0004 * fine + 0.0003 * lent
            shade = 0.95 + 0.05 * fine
        sl = slice(int(round(x0 * c.ss)), int(round(x0 * c.ss)) + cols)
        c.mid[:, sl] = ids.astype(np.uint8)
        c.height[:, sl] = height
        c.shade[:, sl] = shade
        c.ao[:, sl] = 1.0
        g = BAND_GUTTER * c.ss
        a, b = sl.start, sl.stop
        for arr in (c.mid, c.height, c.shade, c.ao):
            arr[:, a - g:a] = arr[:, b - g:b]
            arr[:, b:b + g] = arr[:, a:a + g]
    # the cut end: pale wood within a bark ring
    x0, y0, w, h = canvas_rect("cap", OPAQUE_SIZE)
    cx, cy, r = x0 + w / 2, y0 + h / 2, w / 2

    def ring(X, Y):
        return np.hypot(X - cx, Y - cy) <= r + 2
    c.shape(x0 - 2, x0 + w + 2, y0 - 2, y0 + h + 2, ring, mid=CUT_BARK, shade=1.0, ao=1.0, height=0.0)
    c.disc(cx, cy, r * 0.72, mid=CUT_WOOD, shade=1.0, height=0.0)
    import weathering
    wt = weathering.Weather(c)
    wt.grime(0.03)
    wt.add("G", 0, OPAQUE_SIZE, 0, OPAQUE_SIZE,
           lambda Y, X, nzf: 0.10 * nzf("blotch"), list(range(OLD0, OLD0 + OLD_N)) + [OLD_PEEL])
    c.pad()
    return c, du


def bark_normals(c, du):
    """The bark's normal map: slopes from height over the true sample
    spacing, metres per sample in U per band (a stem's circumference over
    the band's width) and 1 / (BARK_TPM * SS) in V."""
    from scipy.ndimage import gaussian_filter
    h = gaussian_filter(c.height, sigma=0.35 * c.ss, mode="wrap")
    v_m = 1.0 / (BARK_TPM * c.ss)
    u_m = np.full(h.shape[1], 1.0 / (BARK_TPM * c.ss), np.float32)
    for name, (x0, x1) in BANDS.items():
        a = int(round((x0 - BAND_GUTTER) * c.ss))
        b = int(round((x1 + BAND_GUTTER) * c.ss))
        u_m[a:b] = du[name]
    dx = (np.roll(h, -1, axis=1) - np.roll(h, 1, axis=1)) / (2.0 * u_m[None, :])
    dy = (np.roll(h, -1, axis=0) - np.roll(h, 1, axis=0)) / (2.0 * v_m)
    nrm = np.stack([-dx, -dy, np.ones_like(h)], axis=-1)
    nrm /= np.linalg.norm(nrm, axis=-1, keepdims=True)
    nrm[c.padded] = (0.0, 0.0, 1.0)
    nrm = atlas.box(nrm, c.ss)
    nrm /= np.maximum(np.linalg.norm(nrm, axis=-1, keepdims=True), 1e-6)
    return (nrm * 0.5 + 0.5) * 255.0


# ================================================================== export
def leaf_gain(c):
    """The opt-in leaf grade's per-sample gain on the cutout canvas, or None
    (LEAF_GRADES)."""
    if LEAF_GRADE is None:
        return None
    g = LEAF_GRADES[LEAF_GRADE]
    rects = {rect: g["far" if role == "far" else "leaf"]
             for _k, (role, m, rect) in CELLS.items() if m == "cutout" and role in ("leaf", "far")}
    return atlas.grade_gain(c, LEAF_IDS, rects)


def bake():
    """{file suffix: array} for every PNG of the family, named per member
    by export()."""
    bad = problems()
    if bad:
        raise ValueError("layout: " + "; ".join(bad))
    out = {}
    c, alpha = paint_cutout()
    gain = leaf_gain(c)
    for v in VARIANTS:
        out["_cutout_albedo_%s.png" % v] = atlas.cutout(atlas.albedo(c, lut_cutout(v), gain=gain),
                                                        alpha)
    out["_cutout_orm.png"] = atlas.orm(c, SURFACE_CUTOUT)
    out["_cutout_normal.png"] = atlas.normal_map(c)
    o, du = paint_opaque()
    for v in VARIANTS:
        out["_albedo_%s.png" % v] = atlas.albedo(o, lut_opaque(v))
    out["_orm.png"] = atlas.orm(o, SURFACE_OPAQUE)
    out["_normal.png"] = bark_normals(o, du)
    return out


def export(members=None):
    members = members or [m for m in MEMBERS
                          if os.path.isdir(os.path.join(ROOT, "vegetation", "shrubs", m))]
    for m in members:
        if m not in MEMBERS:
            raise ValueError("%s is not a member: %s" % (m, ", ".join(MEMBERS)))
    maps = bake()
    for m in members:
        edir = os.path.join(ROOT, "vegetation", "shrubs", m, "export")
        os.makedirs(edir, exist_ok=True)
        for suffix, arr in maps.items():
            print(atlas.save(arr, os.path.join(edir, m + suffix)))


def coverage_report(path=None, mips=6):
    """Each cutout cell's alpha-tested coverage per mip, each cell
    box-filtered on its own as the consumer's per-cell mips do."""
    from PIL import Image
    if path is None:
        path = os.path.join(ROOT, "vegetation", "shrubs", MEMBERS[0], "export",
                            MEMBERS[0] + "_cutout_albedo_%s.png" % DEFAULT_VARIANT)
    a = np.asarray(Image.open(path).convert("RGBA"), np.float64)[..., 3] / 255.0
    rows = []
    for k, (_r, m, (x, y, w, h)) in CELLS.items():
        if m != "cutout":
            continue
        block = a[y:y + h, x:x + w]
        cov = []
        for level in range(mips + 1):
            b = 2 ** level
            hh, ww = h // b, w // b
            mm = block[:hh * b, :ww * b].reshape(hh, b, ww, b).mean(axis=(1, 3))
            cov.append(float((mm >= CUTOFF).mean()))
        rows.append((k, w, h, float(block.mean()), cov))
        print("%-10s %4dx%-4d alpha mean %.3f  kept per mip %s"
              % (k, w, h, block.mean(), " ".join("%.3f" % v for v in cov)))
    return rows


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "export"
    if cmd == "export":
        export(sys.argv[2:])
    elif cmd == "coverage":
        coverage_report(sys.argv[2] if len(sys.argv) > 2 else None)
    elif cmd == "sheet":
        from PIL import Image
        maps = bake()
        rgba = atlas.to_u8(maps["_cutout_albedo_%s.png" % DEFAULT_VARIANT])
        grey = np.full(rgba.shape[:2] + (3,), 150.0)
        al = rgba[..., 3:4] / 255.0
        sheet = rgba[..., :3] * al + grey * (1 - al)
        Image.fromarray(np.flipud(atlas.to_u8(sheet)), "RGB").save(sys.argv[2])
        print(sys.argv[2])
    else:
        raise SystemExit(__doc__)
