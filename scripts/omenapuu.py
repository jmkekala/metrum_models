# SPDX-License-Identifier: GPL-3.0-or-later

"""The garden apple tree family (omenapuu, Malus domestica) of
vegetation/trees/: its two atlases, the tree's shape grammar and the tiers
of every member (CLAUDE.md, Vegetation). Each member's build.py states its
shape as plain numbers (SHAPE) and calls member_asset():

    omenapuu_vanha    a broad old yard tree, about 60 years old, roughly
                      pruned: a 1.0 m trunk to 3-4 main limbs, domed, the
                      outer limbs arching down under the fruit (default)
    omenapuu_kalteva  a leaning veteran: the trunk 15 degrees off plumb,
                      forked at 0.8 m, one limb lost to a cut stub, a
                      lopsided and gappier crown with more water sprouts
    omenapuu_nuori    a younger, tidier tree with a central leader and 4-5
                      scaffold limbs

Two steps rebuild the family. The textures (system Python with scipy and
Pillow), painted once and written byte-identical into each member's export/
under its name:

    python3 scripts/omenapuu.py export vegetation/trees/omenapuu_*

then each member in Blender, which only reads the PNGs:

    blender --background --python vegetation/trees/<member>/build.py

The atlases (LAYOUT, read by every build.py through vegetation.Layout):
    cutout  1024 RGBA cells: leaf sprays for LOD0's cards (leaf_a..c, and
            leaf_sprout for a water sprout), branch clusters for LOD1 and
            LOD2 (cluster_a, cluster_b), apples hanging from a spur for the
            crossed fruit pairs below LOD0 (fruit_pale, fruit_red) and the
            far-view cells of LOD3 (far_dome, far_lean, far_top); every
            cell clear for EDGE px inside its rect
    opaque  1024 RGB: four bark bands that tile in V at BARK_TPM, U once
            round a stem (old trunk bark, limb bark, branch bark, young
            shoot), and the cells for a tube's cut ends (cap; cut_stub, an
            old pruning cut) and LOD0's apple solids (apple_pale, apple_red)

Imports numpy alone at the top (and scripts/atlas.py, which does the same),
so Blender's Python can read the layout and the shape grammar; painting
needs scipy and Pillow and the tiers bpy, each imported where used.
"""

import math
import os
import sys

import numpy as np

SCRIPTS = os.path.dirname(os.path.abspath(__file__))
if SCRIPTS not in sys.path:
    sys.path.insert(0, SCRIPTS)
import atlas  # noqa: E402

FAMILY = "omenapuu"
VARIANTS = ["ripe"]
DEFAULT = "ripe"
CUTOFF = 0.5                   # alphaCutoff, from the mip review (notes.md)
SIZE = 1024
BARK_TPM = 256.0               # opaque atlas texels per metre along a stem
CUTOUT_PPM = 512.0             # the cutout canvas's metres for its height channel
EDGE = 4                       # clear texels inside every cutout cell's rect
FRUIT_CARD = 0.24              # a fruit cell's card, metres square

LAYOUT = dict(
    cutout_size=SIZE, opaque_size=SIZE, bark_tpm=BARK_TPM,
    # id -> (role, material, (x, y, w, h) px from the image's top left)
    cells={
        "leaf_a": ("leaf", "cutout", (8, 8, 320, 320)),
        "leaf_b": ("leaf", "cutout", (336, 8, 320, 320)),
        "leaf_c": ("leaf", "cutout", (664, 8, 320, 320)),
        "cluster_a": ("leaf", "cutout", (8, 336, 368, 368)),
        "cluster_b": ("leaf", "cutout", (384, 336, 368, 368)),
        "leaf_sprout": ("leaf", "cutout", (760, 336, 96, 360)),
        "fruit_pale": ("fruit", "cutout", (864, 336, 152, 152)),
        "fruit_red": ("fruit", "cutout", (864, 496, 152, 152)),
        "far_dome": ("far", "cutout", (8, 712, 352, 304)),
        "far_lean": ("far", "cutout", (368, 712, 352, 304)),
        "far_top": ("far", "cutout", (728, 712, 288, 288)),
        "cap": ("wood", "opaque", (600, 8, 120, 120)),
        "cut_stub": ("wood", "opaque", (736, 8, 120, 120)),
        "apple_pale": ("fruit", "opaque", (600, 144, 128, 64)),
        "apple_red": ("fruit", "opaque", (744, 144, 128, 64)),
    },
    # name -> (x0, x1) px: full-height columns, U once round a stem
    bands={
        "bark_trunk": (8, 296),
        "bark_limb": (312, 440),
        "bark_branch": (456, 520),
        "bark_shoot": (536, 568),
    },
)
BAND_GUTTER = 8                # periodic gutter beside each band, px

# ------------------------------------------------------------------ palette
# Cutout ids (sRGB). Apple leaves: dark, slightly glossy green above, pale
# grey-green and downy below; late summer brings a few yellowing leaves.
LEAF, LEAF_YOUNG, LEAF_UNDER, LEAF_YELLOW, LEAF_SPOT, TWIG = 10, 11, 12, 13, 14, 15
F_PALE, F_YELLOW, F_RED, F_STALK = 16, 17, 18, 19
FAR_LEAF, FAR_SHADE, FAR_WOOD, FAR_LIGHT = 20, 21, 22, 23
CUT_LUT = {
    LEAF: (46, 74, 30), LEAF_YOUNG: (70, 100, 38), LEAF_UNDER: (108, 126, 88),
    LEAF_YELLOW: (142, 132, 62), LEAF_SPOT: (96, 74, 46), TWIG: (92, 66, 52),
    F_PALE: (188, 192, 124), F_YELLOW: (192, 170, 88), F_RED: (148, 46, 36),
    F_STALK: (88, 70, 50),
    FAR_LEAF: (54, 73, 37), FAR_SHADE: (33, 46, 25), FAR_WOOD: (64, 58, 52),
    FAR_LIGHT: (69, 88, 46),
}
CUT_SURFACE = {             # id -> (roughness, metallic)
    LEAF: (0.62, 0.0), LEAF_YOUNG: (0.62, 0.0), LEAF_UNDER: (0.74, 0.0),
    LEAF_YELLOW: (0.66, 0.0), LEAF_SPOT: (0.75, 0.0), TWIG: (0.86, 0.0),
    F_PALE: (0.34, 0.0), F_YELLOW: (0.34, 0.0), F_RED: (0.36, 0.0), F_STALK: (0.8, 0.0),
    FAR_LEAF: (0.64, 0.0), FAR_SHADE: (0.7, 0.0), FAR_WOOD: (0.9, 0.0), FAR_LIGHT: (0.62, 0.0),
}
FLAT_CUT = (FAR_LEAF, FAR_SHADE, FAR_WOOD, FAR_LIGHT)
# The leaf's own colours, near and far, which an opt-in grade scales (fruit,
# twigs and the far trunk keep theirs)
LEAF_IDS = (LEAF, LEAF_YOUNG, LEAF_UNDER, LEAF_YELLOW, LEAF_SPOT, FAR_LEAF, FAR_SHADE, FAR_LIGHT)
# An opt-in leaf grade, a candidate look and not the catalog's:
# METRUM_LEAF_GRADE=bright in the environment of both rebuild steps. It
# scales the leaf colours in linear light, by "leaf" on the leaf and cluster
# cells and by "far" on the far cells, whose crown shading is painted in
# (LOD3's cards carry no COLOR_0 occlusion), so LOD3 keeps the near tiers'
# brightness; vegetation.py lifts the cards' occlusion floor with it. Unset,
# the textures are the catalog's, byte for byte.
LEAF_GRADES = {"bright": {"leaf": 2.2, "far": 2.75}}
LEAF_GRADE = os.environ.get("METRUM_LEAF_GRADE") or None
if LEAF_GRADE is not None and LEAF_GRADE not in LEAF_GRADES:
    raise ValueError("METRUM_LEAF_GRADE is %r, not %s"
                     % (LEAF_GRADE, " or ".join(LEAF_GRADES)))
# Opaque ids: old apple bark is dark grey to grey-brown, scaly and flaking,
# silvery where weathered, orange-brown under a fallen flake, spotted with
# lichen; young shoots reddish-brown with pale lenticels.
B_PLATE, B_DARK, B_SILVER, B_UNDER, B_LICHEN, B_CRACK = 1, 2, 3, 4, 5, 6
B_BRANCH, B_SHOOT, B_LENTICEL = 7, 8, 9
W_SAP, W_HEART, W_GREY, W_CALLUS = 30, 31, 32, 33
A_PALE, A_YELLOW, A_RED, A_CAVITY = 40, 41, 42, 43
OPQ_LUT = {
    B_PLATE: (84, 78, 71), B_DARK: (62, 57, 52), B_SILVER: (118, 116, 110),
    B_UNDER: (122, 88, 62), B_LICHEN: (128, 136, 112), B_CRACK: (36, 32, 29),
    B_BRANCH: (90, 82, 74), B_SHOOT: (100, 62, 50), B_LENTICEL: (150, 132, 112),
    W_SAP: (150, 130, 100), W_HEART: (112, 86, 64), W_GREY: (112, 108, 100),
    W_CALLUS: (82, 76, 68),
    A_PALE: (188, 192, 124), A_YELLOW: (192, 170, 88), A_RED: (148, 46, 36),
    A_CAVITY: (104, 98, 60),
}
OPQ_SURFACE = {
    B_PLATE: (0.9, 0.0), B_DARK: (0.92, 0.0), B_SILVER: (0.88, 0.0), B_UNDER: (0.86, 0.0),
    B_LICHEN: (0.94, 0.0), B_CRACK: (0.95, 0.0), B_BRANCH: (0.88, 0.0), B_SHOOT: (0.85, 0.0),
    B_LENTICEL: (0.88, 0.0), W_SAP: (0.88, 0.0), W_HEART: (0.9, 0.0), W_GREY: (0.92, 0.0),
    W_CALLUS: (0.9, 0.0), A_PALE: (0.34, 0.0), A_YELLOW: (0.34, 0.0), A_RED: (0.36, 0.0),
    A_CAVITY: (0.6, 0.0),
}


# ============================================================ layout checks
def check_regions():
    """What is wrong with LAYOUT, as messages (none: sound): cells inside
    their atlas and apart, the opaque cells clear of the bands' gutters."""
    problems = []
    for material in ("cutout", "opaque"):
        rects = {k: r for k, (_role, m, r) in LAYOUT["cells"].items() if m == material}
        # cutout cells may touch (each is clear EDGE px inside), opaque ones keep a gap
        problems += atlas.region_problems(rects, SIZE, edge=0 if material == "cutout" else 2,
                                          gap=0 if material == "cutout" else 4)
    right = max(x1 for _x0, x1 in LAYOUT["bands"].values()) + BAND_GUTTER
    bands = sorted(LAYOUT["bands"].values())
    for (a0, a1), (b0, _b1) in zip(bands, bands[1:]):
        if a1 + BAND_GUTTER > b0 - BAND_GUTTER:
            problems.append("bands %s and %s leave no gutter" % ((a0, a1), (b0, _b1)))
    if bands[0][0] < BAND_GUTTER:
        problems.append("the first band leaves no gutter")
    for k, (_role, m, (x, _y, _w, _h)) in LAYOUT["cells"].items():
        if m == "opaque" and x < right + 4:
            problems.append("opaque cell %s lies in the bands' columns" % k)
    return problems


def cell_rect(cell):
    """(x0, x1, y0, y1) of *cell* in canvas pixels (V up from the bottom)."""
    _role, _m, (x, y, w, h) = LAYOUT["cells"][cell]
    return x, x + w, SIZE - y - h, SIZE - y


# ================================================================ painting
def _pnoise(shape, sy, sx, seed):
    """Unit-variance smooth noise on a grid of *shape* (rows, cols),
    periodic in both axes; sigmas in grid samples."""
    rows, cols = shape
    rs = np.random.RandomState(seed)
    white = rs.standard_normal((rows, cols))
    fy = np.fft.fftfreq(rows)[:, None]
    fx = np.fft.rfftfreq(cols)[None, :]
    g = np.exp(-2.0 * np.pi ** 2 * ((fx * sx) ** 2 + (fy * sy) ** 2))
    out = np.fft.irfft2(np.fft.rfft2(white) * g, s=(rows, cols))
    out -= out.mean()
    return (out / max(out.std(), 1e-12)).astype(np.float32)


def _voronoi(X, Y, w, h, n, k, seed, warp=None):
    """Periodic anisotropic Voronoi over a band w x h px: (d1, d2, cell)
    per sample, distances in px of the scaled space (y times k)."""
    from scipy.spatial import cKDTree
    rs = np.random.RandomState(seed)
    pts = np.stack([rs.uniform(0, w, n), rs.uniform(0, h * k, n)], axis=1)
    tiles, ids = [], []
    for ox in (-w, 0, w):
        for oy in (-h * k, 0, h * k):
            tiles.append(pts + (ox, oy))
            ids.append(np.arange(n))
    tree = cKDTree(np.concatenate(tiles))
    ids = np.concatenate(ids)
    q = np.stack([X.ravel(), (Y * k).ravel()], axis=1)
    if warp is not None:
        q = q + np.stack([warp[0].ravel(), warp[1].ravel() * k], axis=1)
    d, i = tree.query(q, k=2)
    return (d[:, 0].reshape(X.shape), d[:, 1].reshape(X.shape), ids[i[:, 0]].reshape(X.shape))


def _bark(c, w, band, style, seed):
    """One bark band, periodic in U over its width and in V over the
    canvas height."""
    x0, x1 = LAYOUT["bands"][band]
    sy, sx, Y, X = c.field(x0, x1, 0, SIZE)
    ss = c.ss
    lx = X - x0
    bw = float(x1 - x0)
    shape = Y.shape

    def pn(sigy, sigx, s):          # sigmas in px
        return _pnoise(shape, sigy * ss, sigx * ss, seed + s)
    mid = np.empty(shape, np.uint8)
    shade = np.ones(shape, np.float32)
    height = np.zeros(shape, np.float32)
    ao = np.ones(shape, np.float32)
    fine = pn(0.7, 0.7, 1)
    if style in ("trunk", "limb", "branch"):
        k, cell_px, crack = {"trunk": (0.30, 10.0, 1.7), "limb": (0.36, 7.5, 1.3),
                             "branch": (0.5, 5.0, 0.8)}[style]
        n = int(bw * SIZE * k / (cell_px * cell_px))
        warp = (1.4 * pn(5, 4, 2), 2.0 * pn(9, 4, 3))
        d1, d2, cid = _voronoi(lx, Y, bw, SIZE, n, k, seed, warp)
        gap = d2 - d1
        rs = np.random.RandomState(seed + 7)
        kind = rs.uniform(0, 1, n)
        tone = rs.uniform(0.92, 1.06, n).astype(np.float32)
        lift = rs.uniform(0.0, 1.0, n).astype(np.float32)
        # plate classes by share: grey-brown, darker, silver-grey, flaked
        if style == "trunk":
            cuts = (0.62, 0.86, 0.985)
        elif style == "limb":
            cuts = (0.62, 0.84, 0.98)
        else:
            cuts = (0.66, 0.80, 0.995)
        base_id = B_PLATE if style != "branch" else B_BRANCH
        pid = np.where(kind < cuts[0], base_id,
                       np.where(kind < cuts[1], B_DARK,
                                np.where(kind < cuts[2], B_SILVER, B_UNDER))).astype(np.uint8)
        mid[...] = pid[cid]
        t = tone[cid]
        # silver patches: weathered grey over broad areas, not only per plate
        silver = pn(28, 18, 4)
        mid[(silver > 1.5) & (mid != B_UNDER)] = B_SILVER
        edge = atlas.smoothstep(0.0, 3.0 * (cell_px / 11.0) + 0.5, gap)
        flaked = mid == B_UNDER
        plate_h = {"trunk": 0.007, "limb": 0.005, "branch": 0.0025}[style]
        # a plate curls up toward one side as it flakes
        curl = lift[cid] * atlas.smoothstep(0.0, cell_px * 0.8, d1) * 0.4
        height[...] = plate_h * (edge * (0.75 + curl) + 0.15 * fine)
        height[flaked] = plate_h * 0.25 * edge[flaked]
        shade[...] = t * (0.88 + 0.12 * edge) * (1.0 + 0.04 * fine)
        cracks = gap < crack
        mid[cracks] = B_CRACK
        height[cracks] = 0.0
        ao[...] = 0.65 + 0.35 * edge
        if style != "branch":
            lich = pn(3.0, 3.0, 5)
            spots = (lich > 2.1) & ~cracks & ~flaked
            mid[spots] = B_LICHEN
            height[spots] += 0.0008
    else:   # young shoot: smooth reddish-brown, lenticels, a grey bloom
        mid[...] = B_SHOOT
        streak = pn(14, 0.8, 2)
        shade[...] = 1.0 + 0.06 * streak + 0.04 * fine
        rs = np.random.RandomState(seed + 9)
        for _ in range(int(bw * SIZE / 260)):
            cx, cy = rs.uniform(0, bw), rs.uniform(0, SIZE)
            for ox in (-bw, 0.0, bw):
                e = ((lx - cx - ox) / 1.1) ** 2 + ((Y - cy) / 0.5) ** 2
                mid[e < 1.0] = B_LENTICEL
        bloom = pn(10, 6, 3)
        mid[(bloom > 1.4) & (mid == B_SHOOT)] = B_BRANCH
        height[...] = 0.0004 * fine
    c.mid[sy, sx] = mid
    c.shade[sy, sx] = shade
    c.height[sy, sx] = height
    c.ao[sy, sx] = ao
    if w is not None and style in ("trunk", "limb"):
        # moderate green algae and grime in patches, on the band's period
        film = np.clip(pn(40, 24, 11) - 0.6, 0, None) * 0.16
        grime = np.clip(pn(20, 30, 12), 0, None) * 0.05
        w.f["G"][sy, sx] += film * (mid != B_LICHEN)
        w.f["D"][sy, sx] += grime


def _gutter(c, band):
    """Carry each band's far edge into the gutter beside it, in every
    channel and weathering field, so a sample across the U wrap finds the
    band's own artwork."""
    x0, x1 = LAYOUT["bands"][band]
    s, g = c.ss, BAND_GUTTER
    a, b = x0 * s, x1 * s
    fields = tuple(c.weather.f.values()) if c.weather is not None else ()
    for arr in (c.mid, c.shade, c.ao, c.height) + fields:
        arr[:, a - g * s:a] = arr[:, b - g * s:b]
        arr[:, b:b + g * s] = arr[:, a:a + g * s]


def _cut_end(c, cell, stub, seed):
    """A sawn end on the cap cells: the circle of radius 0.45 the tube caps
    sample. *stub*: an old pruning cut, grey and checked, a callus roll
    round it."""
    x0, x1, y0, y1 = cell_rect(cell)
    cx, cy = (x0 + x1) / 2.0, (y0 + y1) / 2.0
    R = 0.45 * (x1 - x0)
    sy, sx, Y, X = c.field(x0, x1, y0, y1)
    d = np.hypot(X - cx, Y - cy) / R
    a = np.arctan2(Y - cy, X - cx)
    rs = np.random.RandomState(seed)
    rings = np.sin(d * 2 * np.pi * 9.0 + 0.6 * np.sin(a * 3 + 1.0))
    mid = np.where(d < 0.45, W_HEART, W_SAP).astype(np.uint8)
    shade = (1.0 + 0.05 * rings).astype(np.float32)
    height = np.zeros(d.shape, np.float32)
    if stub:
        mid[:] = W_GREY
        shade *= 0.9
    checks = np.zeros(d.shape, bool)
    for _ in range(7 if stub else 3):
        th = rs.uniform(-np.pi, np.pi)
        dth = np.abs((a - th + np.pi) % (2 * np.pi) - np.pi)
        checks |= (dth * d * R < (0.9 if stub else 0.5)) & (d > rs.uniform(0.1, 0.4)) & (d < 0.95)
    mid[checks] = B_CRACK
    height[checks] = -0.002
    rim0 = 0.8 if stub else 0.9
    rim = d >= rim0
    mid[rim] = W_CALLUS if stub else B_PLATE
    height[rim] = 0.004 * np.clip((d[rim] - rim0) * 6.0, 0, 1) if stub else 0.0
    c.mid[sy, sx] = mid
    c.shade[sy, sx] = shade
    c.height[sy, sx] = height


def _apple_cell(c, cell, red, seed):
    """An apple's skin on LOD0's sphere: U once round the fruit (it wraps),
    V from the calyx at the bottom to the stalk cavity at the top. *red*:
    yellow under red stripes and a flush over part of the round; else the
    pale green-yellow of a white summer apple with a faint blush."""
    x0, x1, y0, y1 = cell_rect(cell)
    sy, sx, Y, X = c.field(x0, x1, y0, y1)
    s = (X - x0) / (x1 - x0)
    t = (Y - y0) / (y1 - y0)
    shape = Y.shape
    n1 = _pnoise(shape, 6 * c.ss, 2 * c.ss, seed)
    mid = np.full(shape, A_YELLOW if red else A_PALE, np.uint8)
    shade = np.ones(shape, np.float32)
    if red:
        ph = 2 * np.pi * (s - 0.35)
        flush = 0.5 + 0.5 * np.cos(ph)                 # wraps with s
        stripes = 0.5 + 0.5 * np.sin(2 * np.pi * s * 23 + 1.5 * n1)
        red_m = (0.9 * flush + 0.55 * (stripes - 0.5) + 0.12 * n1) > 0.25
        mid[red_m] = A_RED
        shade[red_m] = 0.9 + 0.12 * stripes[red_m]
    else:
        blush = 0.5 + 0.5 * np.cos(2 * np.pi * (s - 0.3))
        shade *= 1.0 - 0.06 * blush + 0.03 * n1
    rs = np.random.RandomState(seed + 1)
    for _ in range(60):
        px, py = rs.uniform(0, 1), rs.uniform(0.15, 0.85)
        for ox in (-1, 0, 1):
            dots = ((s - px - ox) * (x1 - x0)) ** 2 + ((t - py) * (y1 - y0)) ** 2 < 0.5
            shade[dots] *= 1.12
    mid[t > 0.86] = A_CAVITY
    mid[t < 0.08] = A_CAVITY
    shade *= (0.85 + 0.15 * atlas.smoothstep(0.0, 0.25, t)).astype(np.float32)
    c.mid[sy, sx] = mid
    c.shade[sy, sx] = shade
    c.height[sy, sx] = 0.0


def paint_opaque(ss=atlas.SS):
    """The opaque atlas: albedo (sRGB floats), ORM and normal map."""
    import weathering
    c = atlas.Canvas(SIZE, ss, ppm=BARK_TPM)
    w = weathering.Weather(c)
    for i, (band, style) in enumerate((("bark_trunk", "trunk"), ("bark_limb", "limb"),
                                       ("bark_branch", "branch"), ("bark_shoot", "shoot"))):
        _bark(c, w, band, style, 1000 + 97 * i)
    _cut_end(c, "cap", False, 31)
    _cut_end(c, "cut_stub", True, 32)
    _apple_cell(c, "apple_pale", False, 41)
    _apple_cell(c, "apple_red", True, 42)
    for band in LAYOUT["bands"]:
        _gutter(c, band)
    c.pad()
    lut = np.zeros((256, 3), np.float32)
    for k, v in OPQ_LUT.items():
        lut[k] = v
    cav = atlas.cavity(c, radius_px=2.0, depth_m=0.006)
    albedo = atlas.albedo(c, lut, grime=0.25 * cav)
    orm = atlas.orm(c, OPQ_SURFACE, cavity_ao=0.4 * cav)
    normal = atlas.normal_map(c)
    return albedo, orm, normal


# --------------------------------------------------------------- the cutout
class _Cut:
    """The cutout canvas and the shapes painted on it, with the leaf and
    fruit helpers the cells share."""

    def __init__(self, ss):
        self.c = atlas.Canvas(SIZE, ss, ppm=CUTOUT_PPM)

    def clip(self, cell):
        x0, x1, y0, y1 = cell_rect(cell)
        return x0 + EDGE, x1 - EDGE, y0 + EDGE, y1 - EDGE

    def _box(self, x0, x1, y0, y1, clip):
        cx0, cx1, cy0, cy1 = clip
        return max(x0, cx0), min(x1, cx1), max(y0, cy0), min(y1, cy1)

    def leaf(self, clip, bx, by, ang, length, width, lid, shade=1.0, ao=1.0, rs=None,
             fold=0.003, spot=0.0):
        """An apple leaf: ovate, short-pointed, finely toothed, on a short
        petiole from (bx, by) toward *ang*; folded along its midrib in the
        height channel, its midrib and veins drawn on its top side."""
        c = self.c
        r = length * 1.05
        x0, x1, y0, y1 = self._box(bx - r, bx + r, by - r, by + r, clip)
        if x1 <= x0 or y1 <= y0:
            return
        sy, sx, Y, X = c.field(x0, x1, y0, y1)
        if Y.size == 0:
            return
        ux, uy = math.cos(ang), math.sin(ang)
        dx, dy = X - bx, Y - by
        u = (dx * ux + dy * uy) / length
        v = (-dx * uy + dy * ux) / length
        pet = 0.14
        uu = np.clip((u - pet) / (1.0 - pet), 0.0, 1.0)
        prof = np.clip(np.sin(np.pi * uu ** 0.72), 0.0, 1.0) ** 0.9
        hw = 0.5 * width / length * prof * (1.0 + 0.035 * np.sin(uu * 70.0))
        blade = (u > pet) & (u < 1.0) & (np.abs(v) <= hw)
        petiole = (u >= 0.0) & (u <= pet + 0.03) & (np.abs(v) <= 0.55 / length)
        hit = blade | petiole
        if not hit.any():
            return
        rel = np.clip(np.abs(v) / np.maximum(hw, 1e-6), 0.0, 1.0)
        m = c.mid[sy, sx]
        sh = c.shade[sy, sx]
        hh = c.height[sy, sx]
        oo = c.ao[sy, sx]
        m[hit] = lid
        m[petiole & ~blade] = TWIG
        tone = np.full(Y.shape, shade, np.float32)
        if lid in (LEAF, LEAF_YOUNG, LEAF_YELLOW):
            midrib = blade & (np.abs(v) < 0.6 / length + 0.006)
            veins = blade & (np.abs(np.sin(np.pi * (uu * 7.0 - rel * 1.4))) < 0.12) & (rel < 0.85)
            tone[midrib] *= 1.18
            tone[veins] *= 1.07
        else:
            veins = blade & (np.abs(np.sin(np.pi * (uu * 7.0 - rel * 1.4))) < 0.14) & (rel < 0.85)
            tone[veins] *= 1.06
        tone *= (0.92 + 0.08 * (1.0 - uu)) * (1.0 - 0.06 * rel)
        sh[hit] = tone[hit]
        oo[hit] = ao
        h = fold * (1.0 - rel) * prof
        if rs is not None:
            # each leaf turned its own way: a flat card would mirror the sky as one sheet
            ta, tm = rs.uniform(0, 2 * np.pi), rs.uniform(0.3, 0.8)
            h = h + tm * (math.cos(ta) * dx + math.sin(ta) * dy) / c.ppm
        h = np.where(veins, h - 0.0004, h)
        hh[hit] = np.where(petiole & ~blade, 0.0015, h)[hit]
        if spot > 0 and rs is not None:
            for _ in range(rs.randint(1, 4)):
                su, sv = rs.uniform(0.35, 0.85), rs.uniform(-0.15, 0.15)
                rad = spot * rs.uniform(0.6, 1.2)
                sp = blade & ((u - su) ** 2 + (v - sv) ** 2 < rad * rad)
                m[sp] = LEAF_SPOT

    def twig(self, clip, pts, w0, w1, lid=TWIG, shade=1.0):
        """A tapering twig along *pts* (canvas px), w0 to w1 px wide."""
        n = len(pts) - 1
        for i in range(n):
            wi = w0 + (w1 - w0) * (i + 0.5) / n
            self.c.stroke(pts[i], pts[i + 1], wi, mid=lid, shade=shade, height=0.002 * wi / 3.0,
                          clip=(clip[0], clip[2], clip[1] - clip[0], clip[3] - clip[2]))

    def apple(self, clip, cx, cy, r, red, rs, shade=1.0):
        """An apple seen from the side: a disc domed in the height channel
        (its roundness is the normal map's), stripes and flush when *red*."""
        c = self.c
        x0, x1, y0, y1 = self._box(cx - r - 1, cx + r + 1, cy - r - 1, cy + r + 1, clip)
        sy, sx, Y, X = c.field(x0, x1, y0, y1)
        if Y.size == 0:
            return
        dx, dy = (X - cx) / r, (Y - cy) / (r * 0.94)
        d2 = dx * dx + dy * dy
        hit = d2 <= 1.0
        m, sh, hh, oo = c.mid[sy, sx], c.shade[sy, sx], c.height[sy, sx], c.ao[sy, sx]
        base = F_YELLOW if red else F_PALE
        mid = np.full(Y.shape, base, np.uint8)
        tone = np.full(Y.shape, shade, np.float32)
        if red:
            ph = rs.uniform(0, 2 * np.pi)
            lon = np.arcsin(np.clip(dx / np.sqrt(np.maximum(1 - dy * dy, 1e-6)), -1, 1))
            side = rs.uniform(0, 2 * np.pi)
            flush = np.clip(0.5 + 0.6 * (dx * math.cos(side) + dy * math.sin(side)), 0, 1)
            stripes = 0.5 + 0.5 * np.sin(lon * 16.0 + ph + 0.8 * np.sin(dy * 5.0))
            redm = stripes < 1.5 * flush - 0.15
            mid[redm] = F_RED
            tone[redm] *= 0.88 + 0.16 * stripes[redm]
        top = (dy > 0.72) & (np.abs(dx) < 0.18)
        mid[top] = F_STALK
        tone *= 0.88 + 0.12 * np.sqrt(np.clip(1.0 - d2, 0, 1))
        m[hit] = mid[hit]
        sh[hit] = tone[hit]
        oo[hit] = 1.0
        rad_m = r / CUTOUT_PPM
        hh[hit] = (rad_m * np.sqrt(np.clip(1.0 - d2, 0, 1)) * 0.6)[hit]

    # ------------------------------------------------------------- cells
    def spray(self, cell, seed, young=0.15, under=0.12, yellow=0.03, rosettes=False):
        """A leafy shoot rising from the cell's bottom centre (the card's
        base): a curving twig with side shoots, alternate leaves along all of
        them and a terminal rosette on each; *rosettes* puts most leaves in
        spur rosettes instead, as an old tree's fruiting wood carries them."""
        rs = np.random.RandomState(seed)
        clip = self.clip(cell)
        x0, x1, y0, y1 = cell_rect(cell)
        w, h = x1 - x0, y1 - y0
        L = 0.21 * h

        def shoot(p, ang, length, nseg, bend):
            pts = [p]
            for i in range(nseg):
                a = ang + bend * (i + 1) / nseg + rs.normal(0, 0.06)
                q = pts[-1]
                pts.append((q[0] + length / nseg * math.cos(a), q[1] + length / nseg * math.sin(a)))
            return pts

        def along(pts, t):
            n = len(pts) - 1
            k = min(int(t * n), n - 1)
            f = t * n - k
            p = (pts[k][0] + f * (pts[k + 1][0] - pts[k][0]), pts[k][1] + f * (pts[k + 1][1] - pts[k][1]))
            return p, math.atan2(pts[k + 1][1] - pts[k][1], pts[k + 1][0] - pts[k][0])
        main = shoot((x0 + w / 2.0, y0 + EDGE + 1.0), math.pi / 2 + rs.uniform(-0.25, 0.25),
                     0.80 * h, 8, rs.uniform(-0.3, 0.3))
        twigs = [(main, 4.2, 1.8)]
        leaves = []
        if not rosettes:
            for k, t in enumerate((0.16, 0.30, 0.44, 0.58, 0.72)):
                p, a = along(main, t)
                side = 1 if k % 2 else -1
                sh = shoot(p, a + side * rs.uniform(0.75, 1.05), (0.37 - 0.12 * t) * h
                           * rs.uniform(0.9, 1.08), 4, -side * 0.45)
                twigs.append((sh, 2.6, 1.2))
            for pts, _w0, _w1 in twigs:
                n = 9 if pts is main else 6
                for i in range(n):
                    t = 0.22 + 0.72 * i / max(n - 1, 1)
                    p, a = along(pts, t)
                    side = 1 if i % 2 else -1
                    leaves.append((p, a + side * rs.uniform(0.55, 1.0),
                                   L * rs.uniform(0.75, 1.0) * (1.0 if pts is main else 0.85)))
                p, a = along(pts, 1.0)
                for da in (-0.45, 0.0, 0.45):
                    leaves.append((p, a + da + rs.uniform(-0.12, 0.12), L * rs.uniform(0.6, 0.8)))
        else:
            for k, t in enumerate((0.18, 0.30, 0.42, 0.54, 0.66, 0.78, 0.9, 1.0)):
                p, a = along(main, t)
                if t < 1.0:
                    side = 1 if k % 2 else -1
                    sp = shoot(p, a + side * rs.uniform(0.9, 1.3), rs.uniform(0.10, 0.22) * h, 2,
                               0.0)
                    twigs.append((sp, 2.4, 1.8))
                    p = sp[-1]
                n = rs.randint(5, 7)
                for j in range(n):
                    leaves.append((p, a + (j - (n - 1) / 2.0) * rs.uniform(0.45, 0.58),
                                   L * rs.uniform(0.75, 1.0)))
        for pts, w0, w1 in twigs:
            self.twig(clip, pts, w0, w1)
        order = rs.permutation(len(leaves))
        for j, i in enumerate(order):
            (px, py), a, ln = leaves[i]
            r = rs.uniform(0, 1)
            lid = (LEAF_YELLOW if r < yellow else LEAF_UNDER if r < yellow + under
                   else LEAF_YOUNG if r < yellow + under + young else LEAF)
            depth = 0.84 + 0.16 * j / max(len(order) - 1, 1)
            self.leaf(clip, px, py, a, ln, ln * rs.uniform(0.5, 0.6), lid,
                      shade=depth * rs.uniform(0.92, 1.06), ao=0.8 + 0.2 * depth, rs=rs,
                      spot=0.04 if rs.uniform() < 0.18 else 0.0)

    def sprout(self, cell, seed):
        """A water sprout's leafy top: a straight upright reddish shoot with
        alternate leaves held up close to it."""
        rs = np.random.RandomState(seed)
        clip = self.clip(cell)
        x0, x1, y0, y1 = cell_rect(cell)
        w, h = x1 - x0, y1 - y0
        bx = x0 + w / 2.0
        pts = [(bx + 1.5 * math.sin(i * 0.9), y0 + EDGE + 1 + i * (h - 2 * EDGE - 14) / 8.0)
               for i in range(9)]
        self.twig(clip, pts, 4.0, 1.8)
        leaves = []
        for i in range(12):
            t = 0.12 + 0.84 * i / 11.0
            py = pts[0][1] + t * (pts[-1][1] - pts[0][1])
            side = 1 if i % 2 else -1
            a = math.pi / 2 - side * rs.uniform(0.35, 0.6)
            ln = 0.30 * w * 2.0 * (0.75 + 0.25 * math.sin(math.pi * t)) * rs.uniform(0.9, 1.05)
            leaves.append((bx, py, a, min(ln, 0.42 * h)))
        tx, ty = pts[-1]
        for a in (-0.25, 0.25):
            leaves.append((tx, ty - 6, math.pi / 2 + a, 0.42 * w))
        for j, (px, py, a, ln) in enumerate(leaves):
            r = rs.uniform()
            lid = LEAF_YOUNG if r < 0.35 else LEAF_UNDER if r < 0.5 else LEAF
            self.leaf(clip, px, py, a, ln, ln * 0.52, lid, shade=rs.uniform(0.92, 1.06),
                      ao=0.95, rs=rs)

    def cluster(self, cell, seed, droop=0.0):
        """A branch cluster for LOD1 and LOD2: a forked twig rising from the
        bottom centre and fifty or more smaller leaves round it in an
        irregular rounded clump, the leaves behind darker."""
        rs = np.random.RandomState(seed)
        clip = self.clip(cell)
        x0, x1, y0, y1 = cell_rect(cell)
        w, h = x1 - x0, y1 - y0
        cx, cy = x0 + w / 2.0, y0 + h * 0.55
        rx, ry = w * 0.46, h * 0.42
        main = [(cx, y0 + EDGE + 1), (cx + rs.uniform(-8, 8), y0 + h * 0.3),
                (cx + rs.uniform(-12, 12), y0 + h * 0.55)]
        branches = [main]
        for _ in range(6):
            sx0 = main[1] if rs.uniform() < 0.5 else main[2]
            a = rs.uniform(0.25, 2.9)
            ln = rs.uniform(0.25, 0.42) * w
            mid_pt = (sx0[0] + 0.5 * ln * math.cos(a), sx0[1] + 0.5 * ln * math.sin(a))
            end = (sx0[0] + ln * math.cos(a + rs.uniform(-0.2, 0.2)),
                   sx0[1] + ln * math.sin(a) - droop * ln * 0.3)
            branches.append([sx0, mid_pt, end])
        self.twig(clip, main, 6.0, 3.5)
        for b in branches[1:]:
            self.twig(clip, b, 3.0, 1.4)
        leaves = []
        for b in branches:
            for k in range(1, len(b)):
                for j in range(7):
                    f = rs.uniform(0, 1)
                    px = b[k - 1][0] + f * (b[k][0] - b[k - 1][0]) + rs.normal(0, 7)
                    py = b[k - 1][1] + f * (b[k][1] - b[k - 1][1]) + rs.normal(0, 7)
                    leaves.append((px, py))
        while len(leaves) < 260:
            a, r = rs.uniform(0, 2 * np.pi), math.sqrt(rs.uniform(0.04, 1.0))
            leaves.append((cx + rx * r * math.cos(a), cy + ry * r * math.sin(a)))
        L = 0.15 * w
        rng_order = rs.permutation(len(leaves))
        for j, i in enumerate(rng_order):
            px, py = leaves[i]
            e = ((px - cx) / rx) ** 2 + ((py - cy) / ry) ** 2
            if e > 0.92:
                continue
            a = math.atan2(py - cy, px - cx) + rs.uniform(-1.0, 1.0)
            layer = j / len(rng_order)
            r = rs.uniform()
            lid = (LEAF_YELLOW if r < 0.03 else LEAF_UNDER if r < 0.17
                   else LEAF_YOUNG if r < 0.30 and e > 0.4 else LEAF)
            depth = 0.70 + 0.30 * layer
            ln = L * rs.uniform(0.75, 1.1)
            self.leaf(clip, px - 0.4 * ln * math.cos(a), py - 0.4 * ln * math.sin(a), a, ln,
                      ln * rs.uniform(0.5, 0.6), lid, shade=depth * rs.uniform(0.92, 1.06),
                      ao=0.7 + 0.3 * layer, rs=rs, fold=0.002,
                      spot=0.04 if rs.uniform() < 0.15 else 0.0)

    def fruit(self, cell, red, seed):
        """Two or three apples hanging from a spur at the top of the cell,
        among a few leaves; the crossed pairs below LOD0 stand on it."""
        rs = np.random.RandomState(seed)
        clip = self.clip(cell)
        x0, x1, y0, y1 = cell_rect(cell)
        w, h = x1 - x0, y1 - y0
        sx0, sy0 = x0 + 0.52 * w, y0 + 0.70 * h
        spur = [(x0 + EDGE + 2, y0 + 0.80 * h), (x0 + 0.30 * w, y0 + 0.76 * h), (sx0, sy0)]
        R = 0.035 / FRUIT_CARD * w            # a 7 cm apple on the fruit card
        for a in (0.3, 0.95, 1.6, 2.25, 2.9):
            self.leaf(clip, sx0, sy0, a + rs.uniform(-0.15, 0.15), 0.36 * w, 0.19 * w,
                      LEAF if a != 0.95 else LEAF_UNDER, shade=rs.uniform(0.78, 0.95), ao=0.85,
                      rs=rs)
        self.twig(clip, spur, 5.0, 3.5)
        apples = [(sx0 - 0.17 * w, sy0 - 0.24 * h), (sx0 + 0.16 * w, sy0 - 0.27 * h),
                  (sx0 - 0.01 * w, sy0 - 0.50 * h)]
        for ax, ay in apples:
            self.twig(clip, [(sx0, sy0), (ax, ay + R * 0.85)], 1.8, 1.4, lid=F_STALK)
        for ax, ay in apples:
            self.apple(clip, ax, ay, R * rs.uniform(0.94, 1.04), red, rs,
                       shade=rs.uniform(0.92, 1.04))
        for a in (-0.5, 3.65):
            self.leaf(clip, sx0, sy0, a + rs.uniform(-0.15, 0.15), 0.34 * w, 0.18 * w,
                      LEAF_UNDER if a < 0 else LEAF, shade=1.0, ao=1.0, rs=rs)

    def far(self, cell, seed, lean=0.0, trunk_x=0.5, crown=(0.5, 0.62, 0.47, 0.36),
            density=1.0, top=False):
        """A far-view cell: the whole tree seen from the side at 2-12 px
        (or its crown from above, *top*): clumps of tiny leaves over a dome
        with sky between them, darker underneath and inside, the trunk and
        the lower limbs showing below. crown = (centre s, centre t, radius
        s, radius t) as fractions of the cell."""
        rs = np.random.RandomState(seed)
        clip = self.clip(cell)
        x0, x1, y0, y1 = cell_rect(cell)
        w, h = x1 - x0, y1 - y0
        c = self.c
        ccx, ccy = x0 + crown[0] * w, y0 + crown[1] * h
        crx, cry = crown[2] * w, crown[3] * h
        if not top:
            tb = (x0 + trunk_x * w, y0 + EDGE + 1)
            fork = (tb[0] + lean * 0.20 * h, y0 + 0.24 * h)
            self.twig(clip, [tb, fork], 0.07 * w, 0.05 * w, lid=FAR_WOOD)
            for k in range(4):
                a = math.pi / 2 + (k - 1.5) * 0.55 + lean * 0.6 + rs.uniform(-0.1, 0.1)
                end = (fork[0] + 0.30 * w * math.cos(a), fork[1] + 0.34 * h * math.sin(a))
                self.twig(clip, [fork, end], 0.035 * w, 0.012 * w, lid=FAR_WOOD)
        n_clumps = int(70 * density)
        for k in range(n_clumps):
            a = rs.uniform(0, 2 * np.pi)
            r = math.sqrt(rs.uniform(0.0, 1.0))
            px, py = ccx + crx * r * math.cos(a), ccy + cry * r * math.sin(a)
            if not top and py < ccy - 0.75 * cry:
                continue
            cr = (0.09 + 0.06 * rs.uniform()) * min(w, h)
            outer = r
            below = 0.5 - 0.5 * (py - ccy) / cry if not top else 1.0 - outer
            for j in range(int(46 * density)):
                q = rs.uniform(0, 2 * np.pi)
                rr = math.sqrt(rs.uniform()) * cr
                lx, ly = px + rr * math.cos(q), py + rr * math.sin(q)
                e = ((lx - ccx) / crx) ** 2 + ((ly - ccy) / cry) ** 2
                if e > 1.0:
                    continue
                lid = (FAR_SHADE if rs.uniform() < 0.25 + 0.45 * below * (1 - outer) else
                       FAR_LIGHT if rs.uniform() < 0.25 * outer else FAR_LEAF)
                ln = rs.uniform(2.6, 4.0)
                ang = rs.uniform(0, np.pi)
                ux, uy = math.cos(ang), math.sin(ang)

                def test(X, Y, lx=lx, ly=ly, ux=ux, uy=uy, ln=ln):
                    du = (X - lx) * ux + (Y - ly) * uy
                    dv = -(X - lx) * uy + (Y - ly) * ux
                    return (du / ln) ** 2 + (dv / (ln * 0.55)) ** 2 <= 1.0
                bx0, bx1, by0, by1 = self._box(lx - ln, lx + ln, ly - ln, ly + ln, clip)
                if bx1 > bx0 and by1 > by0:
                    c.shape(bx0, bx1, by0, by1, test, mid=lid,
                            shade=rs.uniform(0.85, 1.1) * (0.8 + 0.2 * outer), height=0.0)


def paint_cutout(ss=atlas.SS):
    """The cutout atlas: RGBA albedo (sRGB floats, straight alpha), ORM and
    normal map."""
    k = _Cut(ss)
    k.spray("leaf_a", 11)
    k.spray("leaf_b", 12, rosettes=True)
    k.spray("leaf_c", 13, yellow=0.10, under=0.16)
    k.sprout("leaf_sprout", 14)
    k.fruit("fruit_pale", False, 15)
    k.fruit("fruit_red", True, 16)
    k.cluster("cluster_a", 17)
    k.cluster("cluster_b", 18, droop=1.0)
    k.far("far_dome", 19, density=0.88)
    k.far("far_lean", 20, lean=0.6, trunk_x=0.38, crown=(0.55, 0.6, 0.43, 0.37), density=0.85)
    k.far("far_top", 21, crown=(0.5, 0.5, 0.47, 0.47), density=1.0, top=True)
    c = k.c
    ids = list(CUT_LUT)
    alpha = atlas.coverage(c, ids)
    c.pad()
    lut = np.zeros((256, 3), np.float32)
    for i, v in CUT_LUT.items():
        lut[i] = v
    gain = None
    if LEAF_GRADE is not None:
        g = LEAF_GRADES[LEAF_GRADE]
        gain = atlas.grade_gain(c, LEAF_IDS, {
            rect: g["far" if role == "far" else "leaf"]
            for _k, (role, m, rect) in LAYOUT["cells"].items()
            if m == "cutout" and role in ("leaf", "far")})
    rgb = atlas.albedo(c, lut, gain=gain)
    orm = atlas.orm(c, CUT_SURFACE)
    normal = atlas.normal_map(c, flat_ids=FLAT_CUT)
    return atlas.cutout(rgb, alpha), orm, normal


# ================================================================ the shape
# A member's SHAPE (its build.py) is plain numbers; Tree grows the skeleton,
# the leaf clumps, the water sprouts and the apples from it, deterministic
# per seed, in the build frame (metres, Z up, the trunk's base centre at the
# origin). Angles in degrees; a limb's "angle" is from the vertical.
Z = np.array([0.0, 0.0, 1.0])
LEAF_CELLS = ("leaf_a", "leaf_b", "leaf_c")
CLUSTER_CELLS = ("cluster_a", "cluster_b")
LEAF_CARD = (0.54, 0.64)       # LOD0 leaf card side, metres (320 px: 500-590 texels/m)
SPROUT_CARD = (0.18, 0.69)     # leaf_sprout's card (96 x 360 px: 520 texels/m)
CLUSTER_CARD = (0.68, 0.80)    # LOD1 cluster card side (368 px: 460-540 texels/m)
APPLE_R = 0.035                # a 7 cm apple
SWAY_LIMB_TIP, SWAY_SHOOT_TIP, SWAY_CARD_TOP = 0.40, 0.66, (0.62, 0.80)
HEADROOM = (0.4, 1.0, 1.85)    # nothing but trunk and limbs 0.4-1.0 m off the axis below 1.85 m


def _unit(v):
    v = np.asarray(v, float)
    n = np.linalg.norm(v)
    return v / n if n > 1e-12 else v


def _dir(angle, az):
    a, z = math.radians(angle), math.radians(az)
    return np.array([math.sin(a) * math.cos(z), math.sin(a) * math.sin(z), math.cos(a)])


def _angles(d):
    d = _unit(d)
    return math.degrees(math.acos(max(-1.0, min(1.0, d[2])))), math.degrees(math.atan2(d[1], d[0]))


def _in_headroom(pts):
    """Any of *pts* in the room a standing person needs round the trunk."""
    return any(HEADROOM[0] <= math.hypot(q[0], q[1]) < HEADROOM[1] and q[2] < HEADROOM[2]
               for q in pts)


class Branch:
    """A stem's centre line: points, radii, sway weight per point, its
    branch phase, kind (trunk, limb, lateral, sprout, stub) and parent."""

    def __init__(self, kind, pts, radii, phase, parent=None):
        self.kind, self.phase, self.parent = kind, float(phase), parent
        self.pts = np.array(pts, float)
        self.radii = np.array(radii, float)
        seg = np.linalg.norm(np.diff(self.pts, axis=0), axis=1)
        self.arc = np.concatenate([[0.0], np.cumsum(seg)])
        self.sway = np.zeros(len(self.pts))

    def at(self, t):
        """(point, radius, sway, tangent) at arc fraction t."""
        s = t * self.arc[-1]
        i = int(np.clip(np.searchsorted(self.arc, s) - 1, 0, len(self.pts) - 2))
        f = (s - self.arc[i]) / max(self.arc[i + 1] - self.arc[i], 1e-12)
        p = self.pts[i] + f * (self.pts[i + 1] - self.pts[i])
        r = self.radii[i] + f * (self.radii[i + 1] - self.radii[i])
        w = self.sway[i] + f * (self.sway[i + 1] - self.sway[i])
        return p, r, w, _unit(self.pts[i + 1] - self.pts[i])

    def scale(self, origin, sx, sz):
        d = self.pts - origin
        self.pts = origin + d * np.array([sx, sx, sz])
        seg = np.linalg.norm(np.diff(self.pts, axis=0), axis=1)
        self.arc = np.concatenate([[0.0], np.cumsum(seg)])


def _grow(p0, d0, length, angle1, n, rs, gnarl, power=1.4, twist=0.0):
    """Points along a stem from p0 setting off along d0, its angle from the
    vertical moving to angle1 by the tip (power shapes the bend), kinked
    by *gnarl* degrees a segment, as old apple wood zigzags."""
    a0, az = _angles(d0)
    pts = [np.array(p0, float)]
    ds = length / n
    ka, kz = 0.0, 0.0
    for i in range(n):
        t = (i + 0.5) / n
        ka = 0.55 * ka + rs.normal(0.0, gnarl)
        kz = 0.55 * kz + rs.normal(0.0, gnarl * 1.4)
        a = a0 + (angle1 - a0) * t ** power + ka
        pts.append(pts[-1] + _dir(a, az + twist * t + kz) * ds)
    return pts


class Tree:
    """A member's tree from its SHAPE: the trunk; the scaffold limbs, each
    grown out toward the crown's envelope (an ellipsoid, flatter below,
    standing for the outer shell of foliage); leaf clump sites spread over
    that shell, about 1 m deep, with gaps; a lateral from a limb to each
    group of sites, arching up at the top of the crown and hanging down
    under the fruit at its skirt; water sprouts on the limbs' upper sides;
    stubs; the apples. The crown is fitted to SHAPE's height and mean
    width."""

    def __init__(self, shape):
        self.shape = shape
        self.k = np.array([1.0, 1.0, 1.0])          # envelope scale: x, y, upper z
        self.build()
        for _ in range(4):              # fit the crown to the stated size
            lo, hi = self.card_box()
            wmean = 0.5 * ((hi[0] - lo[0]) + (hi[1] - lo[1]))
            C = shape["crown"]
            reach = hi[2] - (C["z"] + C["rz_up"] * self.k[2])
            want = shape["height"] - reach - C["z"]
            self.k[2] *= want / max(C["rz_up"] * self.k[2], 1e-6)
            self.k[:2] *= shape["width"] / wmean
            self.build()

    # ------------------------------------------------------------ envelope
    def envelope(self, u):
        """The envelope's distance from its centre along unit direction u,
        lopsided toward SHAPE's crown.lop azimuth."""
        C = self.shape["crown"]
        rx, ry = C["rx"] * self.k[0], C["ry"] * self.k[1]
        rz = C["rz_up"] * self.k[2] if u[2] > 0 else C["rz_down"]
        r = 1.0 / math.sqrt((u[0] / rx) ** 2 + (u[1] / ry) ** 2 + (u[2] / rz) ** 2)
        amount, az = C.get("lop", (0.0, 0.0))
        if amount:
            h = math.hypot(u[0], u[1])
            if h > 1e-6:
                c = (u[0] * math.cos(math.radians(az)) + u[1] * math.sin(math.radians(az))) / h
                r *= 1.0 + amount * c * h
        return r

    def ecentre(self):
        C = self.shape["crown"]
        dx, dy = C.get("offset", (0.0, 0.0))
        return np.array([dx * self.k[0], dy * self.k[1], C["z"]])

    # -------------------------------------------------------------- growth
    def build(self):
        S = self.shape
        rs = np.random.RandomState(S["seed"])
        T = S["trunk"]
        laz = math.radians(T.get("lean_az", 0.0))
        lean = math.radians(T.get("lean", 0.0))
        n = 6
        pts, radii = [], []
        for i in range(n + 1):
            t = i / n
            z = T["length"] * t
            # a lean that grows a little toward the top (bend), as old trunks sag
            a = lean + math.radians(T.get("bend", 0.0)) * t * t
            off = math.tan(lean) * z + math.tan(math.radians(T.get("bend", 0.0))) * z * t * t / 3.0
            pts.append(np.array([off * math.cos(laz), off * math.sin(laz), z]))
            flare = T["flare"] * math.exp(-z / 0.13)
            radii.append(T["r_low"] + (T["r_top"] - T["r_low"]) * t + flare)
            del a
        tip_dir = _unit(pts[-1] - pts[-2])
        pts.append(pts[-1] + tip_dir * 0.12)     # rounds off inside the limbs
        radii.append(0.45 * radii[-1])
        trunk = Branch("trunk", pts, radii, 0.0)
        trunk.sway = 0.02 * (trunk.pts[:, 2] / max(trunk.pts[-1, 2], 1e-6)) ** 2
        trunk.sway[0] = 0.0
        self.trunk_top = trunk.pts[-2].copy()
        self.branches = [trunk]
        E = self.ecentre()
        limbs = []
        for k, L in enumerate(S["limbs"]):
            t_at = min(L.get("at", 1.0), 1.0) * (len(pts) - 2) / (len(pts) - 1)
            p0, _r, w0, _tg = trunk.at(t_at)
            d0 = _dir(L["angle"], L["az"])
            phase = (S["seed"] * 0.137 + 0.618 * k) % 1.0
            if L.get("stub"):
                b = Branch("stub", [p0, p0 + d0 * L["length"]], [L["r"], L["r"] * 0.92], phase, trunk)
                b.sway = np.array([w0, w0 + 0.02])
                self.branches.append(b)
                continue
            # grow until the limb reaches its share of the envelope
            reach = L.get("reach", 0.80)
            nseg_max = 24
            q = _grow(p0, d0, 0.25 * nseg_max, L["angle1"], nseg_max, rs, S.get("gnarl", 6.0),
                      power=L.get("power", 1.3))
            cut = len(q)
            for i, p in enumerate(q[1:], 1):
                d = p - E
                if np.linalg.norm(d) >= reach * self.envelope(_unit(d)) and p[2] > p0[2] + 0.3:
                    cut = i + 1
                    break
            q = q[:max(cut, 4)]
            t = np.linspace(0.0, 1.0, len(q))
            r = L["r"] * (1.0 - 0.72 * t) ** 1.05
            b = Branch("limb", q, r, phase, trunk)
            b.spec = L
            b.sway = w0 + (SWAY_LIMB_TIP - w0) * t ** 1.6
            limbs.append(b)
        self.branches += limbs
        self.limbs = limbs
        self._sites(rs)
        self._laterals(rs, limbs)
        self._sprouts(rs, limbs)
        self._clumps()

    def _sites(self, rs):
        """Leaf clump sites over the envelope's shell, with gaps."""
        S, C = self.shape, self.shape["crown"]
        E = self.ecentre()
        n = C["sites"]
        cr = np.random.RandomState(S["seed"] + 2)
        sites = []
        for i in range(n):
            k = i + 0.5
            z = 1.0 - 2.0 * k / n
            r = math.sqrt(max(0.0, 1.0 - z * z))
            th = k * math.pi * (3.0 - math.sqrt(5.0))
            u = _unit(np.array([r * math.cos(th), r * math.sin(th), z]) + cr.normal(0, 0.10, 3))
            depth = cr.uniform(*C.get("depth", (0.76, 0.97)))
            drop = cr.uniform()
            if u[2] < C.get("uz_min", -0.5) or drop < C.get("gap", 0.0):
                continue
            p = E + u * depth * self.envelope(u)
            # a clump's cards reach about 0.6 m: keep its site clear of the headroom
            if (math.hypot(p[0], p[1]) < HEADROOM[1] + 0.45 and p[2] < HEADROOM[2] + 0.6) \
                    or p[2] < C.get("base", 1.2):
                continue
            sites.append(p)
        self.sites = np.array(sites)

    def _laterals(self, rs, limbs):
        """Group the sites, and grow a lateral from the best limb point to
        each group: its tip at the group's outermost site, arching up in the
        upper crown and hanging over at the skirt."""
        S = self.shape
        E = self.ecentre()
        per = S["lateral"].get("per", 2.2)
        m = max(len(limbs), int(round(len(self.sites) / per)))
        lab, cen = _kmeans(self.sites, m, S["seed"])
        self.site_lateral = [None] * len(self.sites)
        laterals = []
        for j in range(len(cen)):
            idx = np.flatnonzero(lab == j)
            if not len(idx):
                continue
            grp = self.sites[idx]
            far = np.argmax([np.linalg.norm(g - E) for g in grp])
            tip = grp[far]
            cands = []
            for b in limbs:
                for t in np.linspace(0.3, 1.0, 15):
                    p, r, w, D = b.at(t)
                    d = tip - p
                    L = np.linalg.norm(d)
                    if L < 0.35:
                        continue
                    # a lateral leaves its limb forward and outward, never back down it
                    cands.append((L - 0.6 * max(0.0, float(_unit(d) @ D)) * L, len(cands), b, t))
            q = None
            for _c, _i, b, t in sorted(cands)[:12]:
                q, p0, r_at, w0 = self._lateral_path(rs, b, t, tip, E)
                if not _in_headroom(q[1:]):
                    break
                q = None
            if q is None:
                continue
            tt = np.linspace(0.0, 1.0, len(q))
            r0 = min(0.62 * r_at, S["lateral"].get("r", 0.04))
            rr = r0 * (1.0 - 0.82 * tt) + 0.005 * tt
            c = Branch("lateral", q, rr, (b.phase + rs.uniform(-0.06, 0.06)) % 1.0, b)
            c.sway = w0 + (SWAY_SHOOT_TIP - w0) * tt ** 1.3
            laterals.append(c)
            for i in idx:
                self.site_lateral[i] = c
        self.branches += laterals
        self.laterals = laterals

    def _lateral_path(self, rs, b, t, tip, E):
        """A lateral's points from limb *b* at *t* to *tip*: a cubic arching
        up in the upper crown and hanging over at the skirt."""
        S = self.shape
        p0, r_at, w0, D = b.at(t)
        L = np.linalg.norm(tip - p0)
        hz = (tip - E)[2] / max(self.envelope(_unit(tip - E)), 1e-6)
        droop = S["lateral"].get("droop", 0.6) * float(np.clip(0.4 - hz, 0.0, 1.0))
        start = _unit(_unit(tip - p0) + D * 0.5 + Z * (0.6 * droop + 0.2))
        end = _unit((tip - p0) * np.array([1, 1, 0]) + Z * (0.35 - 1.6 * droop))
        P0, P1, P2, P3 = p0, p0 + start * L * 0.4, tip - end * L * 0.35, tip
        nseg = max(3, int(round(L / 0.45)))
        q = []
        for t_ in np.linspace(0.0, 1.0, nseg + 1):
            q.append(((1 - t_) ** 3) * P0 + 3 * ((1 - t_) ** 2) * t_ * P1
                     + 3 * (1 - t_) * t_ ** 2 * P2 + t_ ** 3 * P3)
        jit = np.random.RandomState(int(abs(tip[0] * 1000 + tip[1] * 100 + tip[2] * 10)) % 99991)
        for i in range(1, len(q) - 1):
            q[i] = q[i] + jit.normal(0, 0.035, 3)
        return q, p0, r_at, w0

    def _sprouts(self, rs, limbs):
        S = self.shape
        sprouts = []
        tries = 0
        while len(sprouts) < S.get("sprouts", 0) and tries < 40:
            tries += 1
            b = limbs[rs.randint(len(limbs))]
            t = rs.uniform(0.3, 0.75)
            p, r_at, w0, _D = b.at(t)
            ln = rs.uniform(0.55, 1.1)
            d0 = _unit(Z + np.array([rs.normal(0, 0.12), rs.normal(0, 0.12), 0]))
            q = [p + Z * r_at * 0.6 + d0 * ln * f for f in (0.0, 0.33, 0.66, 1.0)]
            if _in_headroom(q[1:]):
                continue
            c = Branch("sprout", q, [0.013, 0.009, 0.006, 0.0035], (b.phase + 0.1) % 1.0, b)
            c.sway = np.array([w0, w0 + 0.15, w0 + 0.3, min(0.6, w0 + 0.45)])
            sprouts.append(c)
        self.branches += sprouts
        self.sprouts = sprouts

    def _clumps(self):
        """Leaf cards round every site, the water sprouts' leafy tops, the
        apples."""
        S = self.shape
        cr = np.random.RandomState(S["seed"] + 1)
        self.centre = self.ecentre()
        self.clumps = []
        for i, p in enumerate(self.sites):
            lat = self.site_lateral[i]
            if lat is None:
                continue
            # the site's sway and phase from the nearest point of its lateral
            d = np.linalg.norm(lat.pts - p, axis=1)
            k = int(np.argmin(d))
            w = float(lat.sway[k])
            D = _unit(lat.pts[min(k + 1, len(lat.pts) - 1)] - lat.pts[max(k - 1, 0)])
            out = _unit(p - self.centre)
            cards = []
            n = cr.randint(*S.get("cards", (6, 9)))
            for _k in range(n):
                # sprays lie roughly along the shell, their faces turned out to
                # the light, so the crown reads full from every side and above
                rnd = _unit(cr.normal(size=3))
                tang = _unit(rnd - out * float(rnd @ out))
                up = _unit(tang + out * 0.45 + Z * 0.25 + D * 0.2)
                base = p + _unit(cr.normal(size=3)) * 0.17 - up * 0.22
                facing = _unit(out + _unit(cr.normal(size=3)) * 0.6)
                size = cr.uniform(*LEAF_CARD)
                cell = LEAF_CELLS[cr.randint(3)]
                cards.append((base, up, facing, size, cell))
            self.clumps.append(dict(p=p, out=out, sway=w, phase=lat.phase, cards=cards, D=D))
        self.sprout_cards = []
        for c in self.sprouts:
            p, _r, w, D = c.at(0.38)
            h = min(SPROUT_CARD[1], c.arc[-1] * 0.75)
            f = _unit(cr.normal(size=3))
            self.sprout_cards.append(dict(base=p, up=D, facing=f, w=SPROUT_CARD[0] * h / SPROUT_CARD[1],
                                          h=h, sway=w, phase=c.phase, top=c.sway[-1]))
        A = S["apples"]
        zs = np.array([c["p"][2] for c in self.clumps])
        zn = (zs - zs.min()) / max(zs.max() - zs.min(), 1e-6)
        rad = np.array([np.linalg.norm((c["p"] - self.centre)[:2]) for c in self.clumps])
        rn = rad / max(rad.max(), 1e-6)
        wgt = (1.25 - zn) * (0.3 + rn) ** 1.5
        wgt /= wgt.sum()
        self.apples = []
        for k in range(A["count"]):
            i = cr.choice(len(self.clumps), p=wgt)
            c = self.clumps[i]
            pos = (c["p"] + c["out"] * cr.uniform(0.02, 0.18) + _unit(cr.normal(size=3)) * 0.12
                   - Z * cr.uniform(0.06, 0.16))
            self.apples.append(dict(p=pos, clump=i, sway=min(0.8, c["sway"] + 0.05),
                                    phase=c["phase"]))

    # ------------------------------------------------------------ measure
    @staticmethod
    def corners(base, up, facing, w, h, anchor=0.5):
        u = _unit(up)
        f = np.asarray(facing, float)
        f = f - u * f.dot(u)
        if np.linalg.norm(f) < 1e-6:
            f = np.array([1.0, 0, 0]) if abs(u[0]) < 0.9 else np.array([0, 1.0, 0])
            f = f - u * f.dot(u)
        f = _unit(f)
        r = np.cross(u, f)
        bl = base - r * w * anchor
        br = base + r * w * (1.0 - anchor)
        return [bl, br, br + u * h, bl + u * h]

    def card_box(self):
        pts = []
        for c in self.clumps:
            for base, up, facing, size, _cell in c["cards"]:
                pts += self.corners(base, up, facing, size, size)
        return np.min(pts, axis=0), np.max(pts, axis=0)

    def problems(self):
        """The layout check: the crown's size against SHAPE, the headroom
        under it, the stem base on the pivot, the apples' count."""
        S = self.shape
        out = []
        lo, hi = self.card_box()
        if abs(hi[2] - S["height"]) > 0.08 * S["height"]:
            out.append("crown top %.2f m, not about %.2f" % (hi[2], S["height"]))
        wm = 0.5 * ((hi[0] - lo[0]) + (hi[1] - lo[1]))
        if abs(wm - S["width"]) > 0.08 * S["width"]:
            out.append("crown %.2f m across, not about %.2f" % (wm, S["width"]))
        for c in self.clumps:
            for base, up, facing, size, _cell in c["cards"]:
                for q in self.corners(base, up, facing, size, size):
                    if _in_headroom([q]):
                        out.append("a leaf card at %s is under the headroom" % np.round(q, 2))
                        break
        for b in self.branches:
            if b.kind in ("lateral", "sprout"):
                for q in b.pts[1:]:         # the first point lies on its limb
                    if _in_headroom([q]):
                        out.append("a %s at %s is under the headroom" % (b.kind, np.round(q, 2)))
                        break
            if b.kind != "trunk" and b.pts[:, 2].min() < 0.3:
                out.append("a %s reaches %.2f m above the ground" % (b.kind, b.pts[:, 2].min()))
        for a in self.apples:
            if a["p"][2] < 0.5:
                out.append("an apple hangs at %.2f m" % a["p"][2])
        return out

    def summary(self):
        lo, hi = self.card_box()
        kinds = {}
        for b in self.branches:
            kinds[b.kind] = kinds.get(b.kind, 0) + 1
        return dict(height=round(float(hi[2]), 3), width_x=round(float(hi[0] - lo[0]), 3),
                    width_y=round(float(hi[1] - lo[1]), 3), crown_base=round(float(lo[2]), 3),
                    branches=kinds, clumps=len(self.clumps),
                    cards=sum(len(c["cards"]) for c in self.clumps), apples=len(self.apples),
                    scale=tuple(round(float(v), 3) for v in self.k))


# ============================================================ the tiers
KEEPS = (
    "trunk, every limb, lateral, water sprout and stub; every leaf card pair; the apples as "
    "geometry",
    "trunk, limbs and laterals of 3 cm radius and more; branch-cluster cards over the same "
    "crown; the apples in fruit cells on crossed pairs; a card for each water sprout",
    "trunk and main limbs; about 40 large branch-cluster cards",
    "crossed pairs on the far-view cell, a crown-from-above pair",
)
SIDES = {0: {"trunk": 10, "limb": 6, "stub": 6, "lateral": 3, "sprout": 3},
         1: {"trunk": 7, "limb": 5, "stub": 5, "lateral": 4},
         2: {"trunk": 5, "limb": 3, "stub": 3}}
BANDS = {"trunk": "bark_trunk", "limb": "bark_limb", "stub": "bark_limb",
         "lateral": "bark_branch", "sprout": "bark_shoot"}
LOD1_MIN_R = 0.03
LOD2_CARDS = 35                # LOD2's cluster cards; a member's SHAPE may set lod2_cards
FLUTTER = (0.15, 1.0)


def _cut(b, rmin):
    """b's points and radii up to where its radius falls under rmin."""
    pts, rr, sw = list(b.pts), list(b.radii), list(b.sway)
    for i in range(1, len(rr)):
        if rr[i] < rmin:
            f = (rr[i - 1] - rmin) / max(rr[i - 1] - rr[i], 1e-9)
            p = pts[i - 1] + f * (pts[i] - pts[i - 1])
            w = sw[i - 1] + f * (sw[i] - sw[i - 1])
            return pts[:i] + [p], rr[:i] + [rmin], sw[:i] + [w]
    return pts, rr, sw


def _resample(pts, rr, sw, n):
    pts = np.array(pts)
    seg = np.linalg.norm(np.diff(pts, axis=0), axis=1)
    arc = np.concatenate([[0.0], np.cumsum(seg)])
    s = np.linspace(0, arc[-1], n + 1)
    P = np.stack([np.interp(s, arc, pts[:, k]) for k in range(3)], axis=1)
    return P, np.interp(s, arc, rr), np.interp(s, arc, sw)


def _kmeans(pts, k, seed):
    rs = np.random.RandomState(seed)
    pts = np.asarray(pts)
    k = min(k, len(pts))
    cen = pts[rs.choice(len(pts), k, replace=False)]
    for _ in range(30):
        lab = np.argmin(((pts[:, None] - cen[None]) ** 2).sum(-1), axis=1)
        for j in range(k):
            if (lab == j).any():
                cen[j] = pts[lab == j].mean(axis=0)
    return lab, cen


def far_width(plan, anchor, yaws, growth=0.10, margin=0.02, origin=(0.0, 0.0)):
    """The widest far card whose crossed copies at *yaws* (radians) about
    *origin* (the pivot by default) stay inside LOD0's plan box *plan*
    grown by *growth*."""
    (lo, hi) = plan
    c, half = (lo + hi) / 2.0, (hi - lo) / 2.0 * (1.0 + growth) - margin
    c = c - np.asarray(origin, float)
    best = 1e9
    for y in yaws:
        # a far card faces (-sin y, cos y): its width runs along up x facing,
        # (-cos y, -sin y), from -anchor to 1 - anchor of the width
        d = np.array([-math.cos(y), -math.sin(y)])
        for e in (-anchor, 1.0 - anchor):
            for i in range(2):
                if abs(d[i] * e) < 1e-9:
                    continue
                lim = (c[i] + half[i]) if d[i] * e > 0 else (c[i] - half[i])
                best = min(best, lim / (d[i] * e))
    return best


def build_tier(tree, level, layout, crown, plan0, name, far):
    """One tier of *tree* as a Blender object (scripts/vegetation.py)."""
    import vegetation as V
    P = V.Plant(layout)
    S = tree.shape
    cult = "red" if S["apples"]["cultivar"] == "red" else "pale"
    if level <= 2:
        for b in tree.branches:
            sides = SIDES[level].get(b.kind)
            if sides is None:
                continue
            pts, rr, sw = list(b.pts), list(b.radii), list(b.sway)
            if level == 1 and b.kind in ("limb", "lateral"):
                if b.radii[0] < LOD1_MIN_R:
                    continue
                pts, rr, sw = _cut(b, LOD1_MIN_R)
                n = max(1, min(len(pts) - 1, 5 if b.kind == "limb" else 2))
                pts, rr, sw = _resample(pts, rr, sw, n)
            if level == 2 and b.kind == "limb":
                pts, rr, sw = _cut(b, 0.035)
                pts, rr, sw = _resample(pts, rr, sw, 3)
            if level == 2 and b.kind == "trunk":
                pts, rr, sw = list(b.pts[[0, 2, -1]]), list(b.radii[[0, 2, -1]]), \
                    list(b.sway[[0, 2, -1]])
            P.tube([tuple(p) for p in pts], [float(r) for r in rr], sides, BANDS[b.kind], b.phase,
                   [float(w) for w in sw], cap="cut_stub" if b.kind == "stub" else "cap")
    if level == 0:
        for c in tree.clumps:
            for base, up, facing, size, cell in c["cards"]:
                top = min(SWAY_CARD_TOP[1], max(SWAY_CARD_TOP[0], c["sway"] + 0.18))
                P.card(tuple(base), tuple(up), tuple(facing), size, size, cell, c["phase"],
                       sway=(c["sway"], top), flutter=FLUTTER)
        for s in tree.sprout_cards:
            P.card(tuple(s["base"]), tuple(s["up"]), tuple(s["facing"]), s["w"], s["h"],
                   "leaf_sprout", s["phase"], sway=(s["sway"], s["top"]), flutter=FLUTTER)
        for a in tree.apples:
            P.sphere(tuple(a["p"]), APPLE_R, "apple_" + cult, a["phase"], a["sway"],
                     segments=4, rings=3, squash=0.92)
    elif level == 1:
        rs = np.random.RandomState(S["seed"] + 11)
        for c in tree.clumps:
            n = 2 if len(c["cards"]) >= 6 else 1
            for k in range(n):
                size = rs.uniform(*CLUSTER_CARD)
                rnd = _unit(rs.normal(size=3))
                tang = _unit(rnd - c["out"] * float(rnd @ c["out"]))
                up = _unit(tang + c["out"] * 0.4 + Z * 0.3)
                base = c["p"] - up * size * 0.45 + _unit(rs.normal(size=3)) * 0.08
                top = min(SWAY_CARD_TOP[1], max(SWAY_CARD_TOP[0], c["sway"] + 0.18))
                facing = _unit(c["out"] + _unit(rs.normal(size=3)) * 0.6)
                P.card(tuple(base), tuple(up), tuple(facing), size, size,
                       CLUSTER_CELLS[rs.randint(2)], c["phase"], sway=(c["sway"], top),
                       flutter=(0.1, 0.8))
        groups = {}
        for a in tree.apples:
            groups.setdefault(a["clump"], []).append(a)
        for i, apples in sorted(groups.items()):
            p = np.mean([a["p"] for a in apples], axis=0)
            P.crossed(tuple(p - Z * FRUIT_CARD * 0.55), (0, 0, 1), tuple(_unit(rs.normal(size=3))),
                      FRUIT_CARD, FRUIT_CARD, "fruit_" + cult, apples[0]["phase"],
                      sway=(apples[0]["sway"], apples[0]["sway"]), flutter=(0.0, 0.0))
        for s in tree.sprout_cards:
            P.card(tuple(s["base"] - s["up"] * s["h"] * 0.35), tuple(s["up"]), tuple(s["facing"]),
                   s["w"], s["h"], "leaf_sprout", s["phase"], sway=(s["sway"], s["top"]),
                   flutter=FLUTTER)
    elif level == 2:
        rs = np.random.RandomState(S["seed"] + 12)
        cen_pts = np.array([c["p"] for c in tree.clumps])
        lab, cen = _kmeans(cen_pts, S.get("lod2_cards", LOD2_CARDS), S["seed"])
        for j, q in enumerate(cen):
            members = [tree.clumps[i] for i in np.flatnonzero(lab == j)]
            if not members:
                continue
            spread = max(np.linalg.norm(m["p"] - q) for m in members)
            size = float(np.clip(1.1 + 0.9 * spread, 1.15, 1.6))
            out = _unit(q - tree.centre)
            up = _unit(out * 0.5 + Z * 0.7 + _unit(rs.normal(size=3)) * 0.25)
            sw = float(np.mean([m["sway"] for m in members]))
            facing = _unit(np.cross(up, Z) * rs.uniform(-1, 1) + out)
            lo, hi = np.array(plan0[0]), np.array(plan0[1])
            c, half = (lo + hi) / 2.0, (hi - lo) / 2.0 * 1.08
            for _ in range(20):          # within LOD0's plan bounds grown (vegetation.PLAN_GROWTH)
                base = q - up * size * 0.45
                xy = np.array(Tree.corners(base, up, facing, size, size))[:, :2]
                if (np.abs(xy - c) <= half).all():
                    break
                size *= 0.95
            P.card(tuple(base), tuple(up), tuple(facing), size, size, CLUSTER_CELLS[j % 2],
                   members[0]["phase"], sway=(sw, 0.68), flutter=(0.1, 0.5))
    else:
        # the trunk to the fork keeps the opaque material on the last tier
        b = tree.branches[0]
        P.tube([tuple(b.pts[0]), tuple(b.pts[-2])], [float(b.radii[1]), float(b.radii[-2])], 3,
               "bark_trunk", 0.0, [0.0, float(b.sway[-2])])
        cell, anchor, yaw0, top_z = far[:4]
        lo, hi = plan0
        # the far cards stand on the pivot, or (a leaning tree, far[4] ==
        # "crown") on the centre of LOD0's plan box, under its crown
        o = (0.0, 0.0)
        if len(far) > 4 and far[4] == "crown":
            o = ((lo[0] + hi[0]) / 2.0, (lo[1] + hi[1]) / 2.0)
        yaws = [yaw0 + math.pi * k / 3.0 for k in range(3)]
        # a member's SHAPE may narrow the far cards (far_scale) and size the
        # crown-from-above card (far_top, its share of LOD0's plan box)
        W = far_width((np.array(lo[:2]), np.array(hi[:2])), anchor, yaws, origin=o) \
            * S.get("far_scale", 1.0)
        H = tree.summary()["height"]
        for y in yaws:
            P.card((o[0], o[1], 0.0), (0, 0, 1), (-math.sin(y), math.cos(y), 0.0), W, H, cell,
                   0.0, sway=(0.0, 0.45), flutter=(0.0, 0.0), anchor=anchor)
        c = (np.array(lo) + np.array(hi)) / 2.0
        top = S.get("far_top", 0.92)
        wx, wy = (hi[0] - lo[0]) * top, (hi[1] - lo[1]) * top
        P.card((c[0], c[1] - wy / 2.0, top_z), (0, 1, 0), (0, 0, 1), wx, wy, "far_top", 0.0,
               sway=(0.3, 0.3), flutter=(0.0, 0.0))
    return P.finish("%s_LOD%d" % (name, level), crown)


def member_asset(here, name, shape, far):
    """(PlantAsset, build_all, tree) for a member: *shape* its SHAPE,
    *far* = (far cell, the anchor across the cell over the point the far
    cards stand on, the first far card's yaw in degrees, the
    crown-from-above card's height as a share of the tree's[, "crown" to
    stand them on the centre of LOD0's plan box instead of the pivot])."""
    import vegetation as V
    layout = V.Layout(**LAYOUT)
    A = V.PlantAsset(name, here, V.TREE, VARIANTS, DEFAULT, layout, keeps=KEEPS, cutoff=CUTOFF)
    tree = Tree(shape)
    state = {}

    def check_layout():
        return check_regions() + tree.problems()

    def build_lod(level):
        crown = A.crown
        if level == 0:
            obj = build_tier(tree, 0, layout, None, None, name, None)
            me = obj.data
            xs = [v.co.x for v in me.vertices]
            ys = [v.co.y for v in me.vertices]
            state["plan"] = ((min(xs), min(ys)), (max(xs), max(ys)))
            return obj
        if level == 3:
            lo, hi = A.crown.centre - A.crown.radii, A.crown.centre + A.crown.radii
            crown = V.Crown((A.crown.centre.x, A.crown.centre.y, -50.0), A.crown.radii)
            h = tree.summary()["height"]
            farspec = (far[0], far[1], math.radians(far[2]), far[3] * h) + tuple(far[4:])
            return build_tier(tree, 3, layout, crown, state["plan"], name, farspec)
        return build_tier(tree, level, layout, crown, state["plan"], name, None)

    def build_all():
        return A.build_all(check_layout, build_lod)
    return A, build_all, tree


# ================================================================== export
def export(member_dirs, ss=atlas.SS):
    """Paint both atlases once and write them, byte-identical, into each
    member's export/ under its name."""
    problems = check_regions()
    if problems:
        raise ValueError("layout:\n  " + "\n  ".join(problems))
    import tempfile
    import shutil
    opq = paint_opaque(ss)
    cut = paint_cutout(ss)
    tmp = tempfile.mkdtemp()
    files = {}
    for key, arr in (("albedo_%s" % DEFAULT, opq[0]), ("orm", opq[1]), ("normal", opq[2]),
                     ("cutout_albedo_%s" % DEFAULT, cut[0]), ("cutout_orm", cut[1]),
                     ("cutout_normal", cut[2])):
        files[key] = atlas.save(arr, os.path.join(tmp, key + ".png"))
    written = []
    for d in member_dirs:
        name = os.path.basename(os.path.normpath(d))
        out = os.path.join(d, "export")
        os.makedirs(out, exist_ok=True)
        for key, src in files.items():
            dst = os.path.join(out, "%s_%s.png" % (name, key))
            shutil.copyfile(src, dst)
            written.append(dst)
    shutil.rmtree(tmp)
    return written


if __name__ == "__main__":
    if len(sys.argv) > 2 and sys.argv[1] == "export":
        for path in export(sys.argv[2:]):
            print(path)
    else:
        print(__doc__)
