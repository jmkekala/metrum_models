# SPDX-License-Identifier: GPL-3.0-or-later

"""The low dry-stone granite churchyard wall of props/boundary/: one atlas,
the geometry, the tiers and the facts of every piece, which each piece's
build.py names.

The kit is two straight runs without piers, a squared granite block pier for
corners and free ends, and the two sides of an open gate: a hewn granite post
and one wrought-iron leaf swung back along the yard face. A piece's build.py
says only which piece it is:

    PIECE = kiviaita.Run(10.0)
    BUILD, build_all, facts = kiviaita.piece_asset(ASSET, HERE, PIECE)

Two steps rebuild a piece. The atlas (system Python with scipy and Pillow),
painted once and written into each piece's export/ under its own name:

    python3 scripts/kiviaita.py export props/boundary/kiviaita_*

then each piece in Blender, which only reads the PNGs:

    blender --background --python props/boundary/<piece>/build.py

Frame (the build frame; the export makes it glTF's +Y up, +Z front): metres,
Z up, the street face toward -Y, the pivot at the origin, on the ground and on
the wall's centre line. Blender (x, y, z) is glTF (x, z, -y).

The joint rule. A run of length L fills its joint planes x = -L/2 and +L/2
exactly and has no pier. At every joint plane the wall has one section
(the crown at H) and one picture: the stones that cross the plane
are the same in every window of the atlas, and each is its own mirror image
about the plane and about the wall's centre line. So any run continues any
other, turned by 180 degrees or not, and the joint falls in the middle of
whole stones. A corner, a T or a free end takes the block pier centred on the
joint point; it swallows wall ends from any side.

A gate piece has its pivot on the opening's edge plane and its post wholly on
the side away from the opening. The line's joint plane there is JOINT_D from
the pivot, inside the post, so a run ends in the post; the leaf lies along
the yard face beyond it.

The filler. An open gate takes 4.30 m of the line. The 0.70 m filler laid
between one gate piece's joint plane and the next run makes that 5.00 m. Only
its -X end carries the joint's picture, so that end meets the run and the +X
end goes into the post: unturned beside the left gate piece, turned by 180
degrees beside the right one.

The stones. A window is WIN (5 m) of wall unfolded: up the front, over the
top, down the back, V running on without a break, so a cap stone is one stone
on all three. The mesh's crown follows the same cap stones (CAPS), which is
why the picture and the geometry live in one file.

Imports numpy alone at the top, so Blender's Python can read the layout;
painting needs scipy and Pillow, the geometry bpy, each imported where used.
"""

import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import atlas  # noqa: E402
import weathering  # noqa: E402

ATLAS = 512
PPM = 64.0
PAD = 2
EPS = 1e-6

# ------------------------------------------------------------------ the wall
H = 0.90                    # the crown at every joint plane
HB = 0.30                   # half the wall's thickness at the ground
Z_SH, HS = 0.79, 0.25       # the shoulder: the foot of the cap course
HC = 0.19                   # half the crown's flat
BATTER = (HB - HS) / Z_SH   # the face's slope, on every tier
CROWN_MAX = 0.05            # the crown's undulation stays within H +- this
WIN = 5.0                   # one window of the atlas
EDGE_CAP = 0.44             # half the cap stone that crosses a joint plane

# the block pier: hewn granite in three courses under one flat cap
HP = 0.37
PIER_SHAFT = 0.95
PIER_CAP = 1.06             # the cap's arris; its top rises to PIER_H
PIER_H = 1.09
HPC = 0.40
PIER_COURSES = (0.36, 0.67)     # heights of the shaft's two bed joints
BED, BED_D = 0.022, 0.018       # a bed joint's height and depth, LOD0 only

# the gate: a hewn post and one leaf of plain iron bars on two pintles
POST_W = 0.42
POST_Y = 0.05               # the post's centre line, toward the yard
POST_SHAFT, POST_H = 1.36, 1.40
JOINT_D = 0.40              # the run's joint plane, from the opening's edge
GATE_W = 3.50               # the opening, between the two pieces' pivots
GATE_CELL = 5.00            # the line a gate takes with one filler beside it
LEAF_W = 1.70
LEAF_D = (0.06, 0.06 + LEAF_W)  # the leaf's two ends, from the opening's edge
LEAF_Y0 = 0.325             # the leaf's wall side: rails, then pickets
RAIL_T, RAIL_B = 0.014, 0.036   # a rail's depth and its height
STILE_B = 0.034             # a stile's width
RAILS = (0.17, 1.00)        # the rails' centre heights
PICKET_Z = (0.07, 1.15)
STILE_Z = (0.10, 1.07)
PICKET_W = 0.024
PICKET_GAP = 0.003          # the pickets stand clear of the rails
PICKETS = 9
LEAF_Y1 = LEAF_Y0 + RAIL_T + PICKET_GAP + 0.022
FLAT = 0.009                # a slim_bar's depth: a flat bar

# ---------------------------------------------------------------- the atlas
# V up, in pixels. Three windows, one above another, each WIN long and the
# whole section unfolded; the free column to their right holds the unique
# regions and the rows above them the iron.
T_SIDE = math.hypot(HB - HS, Z_SH)          # up the face, metres
T_CHAMFER = math.hypot(HS - HC, H - Z_SH)
T_HALF = T_SIDE + T_CHAMFER + HC            # ground to the wall's centre line
WIN_X = 12.0                                # a window's first column
WIN_W = WIN * PPM                           # 320 px
WIN_BLEED = 11                              # px painted past each joint plane
WIN_C = (78.0, 230.0, 382.0)                # v of the wall's centre line
WINDOWS = len(WIN_C)
FOOT_BLEED = 3
COL_X = 352
R = {                                       # x, y, w, h
    "pier_a": (COL_X, 8, 48, 61), "pier_b": (COL_X + 56, 8, 48, 61),
    "pier_top": (COL_X, 80, 52, 52), "pier_side": (COL_X + 60, 80, 52, 8),
    "post_a": (COL_X, 144, 27, 88), "post_b": (COL_X + 35, 144, 27, 88),
    "post_top": (COL_X + 70, 144, 27, 27),
    "end": (COL_X, 244, 40, 64),
    "iron": (16, 470, 116, 10), "bed": (160, 470, 12, 12), "blank": (184, 470, 12, 12),
}

ID_BLANK, ID_GAP = 0, 1
ID_S1, ID_S2, ID_S3, ID_S4, ID_S5 = 2, 3, 4, 5, 6      # the wall's stones
ID_HEWN, ID_HEWN2, ID_LICHEN, ID_LICHEN2, ID_MOSS, ID_IRON = 7, 8, 9, 10, 11, 12
STONES = (ID_S1, ID_S2, ID_S3, ID_S4, ID_S5)
GRANITE = STONES + (ID_HEWN, ID_HEWN2)

SURFACE = {
    ID_BLANK: (0.95, 0.0), ID_GAP: (0.96, 0.0),
    ID_S1: (0.86, 0.0), ID_S2: (0.84, 0.0), ID_S3: (0.88, 0.0), ID_S4: (0.85, 0.0),
    ID_S5: (0.83, 0.0), ID_HEWN: (0.80, 0.0), ID_HEWN2: (0.82, 0.0),
    ID_LICHEN: (0.94, 0.0), ID_LICHEN2: (0.94, 0.0), ID_MOSS: (0.97, 0.0),
    ID_IRON: (0.52, 0.0),
}
VARIANTS = {
    "grey_granite": {"s1": (134, 133, 129), "s2": (121, 121, 119), "s3": (146, 144, 138),
                     "s4": (131, 125, 118), "s5": (110, 110, 110),
                     "hewn": (143, 142, 138), "hewn2": (132, 131, 128)},
    "red_granite": {"s1": (140, 127, 121), "s2": (125, 116, 112), "s3": (149, 139, 132),
                    "s4": (135, 118, 110), "s5": (112, 107, 105),
                    "hewn": (148, 134, 127), "hewn2": (137, 124, 117)},
}
DEFAULT_VARIANT = "grey_granite"
FIXED = {
    ID_BLANK: (52, 52, 50), ID_GAP: (56, 53, 48), ID_LICHEN: (154, 155, 146),
    ID_LICHEN2: (136, 133, 106), ID_MOSS: (76, 79, 54), ID_IRON: (40, 41, 43),
}

# relief, metres, relative to the face a region maps onto
GAP_D = 0.018               # the open joints, below the stones' edges
DOME = 0.015                # a stone's belly over its edges
TILT = 0.030                # how far a stone's face may lean, per metre x 2


def m(v):
    """Metres -> pixels."""
    return v * PPM


# =============================================================== the stones
def _rng(*seed):
    return np.random.RandomState(int(atlas.hash_int(*seed)) % (2 ** 31))


# Joints between a window's cap stones and the crown's height at each joint
# and on each stone (None: no station there), from the window's -X plane.
# Written out rather than drawn: the mesh and the painter share them.
CAPS = (
    (((0.44, 0.885), (1.28, 0.880), (1.93, 0.905), (2.94, 0.870), (3.62, 0.890), (4.56, 0.880)),
     (0.925, None, 0.945, 0.915, 0.930)),
    (((0.44, 0.880), (1.05, 0.895), (2.02, 0.875), (2.70, 0.890), (3.74, 0.875), (4.56, 0.885)),
     (None, 0.920, 0.940, 0.905, 0.935)),
    (((0.44, 0.885), (1.40, 0.870), (2.10, 0.890), (2.78, 0.905), (3.80, 0.880), (4.56, 0.875)),
     (0.930, 0.905, None, 0.940, 0.915)),
)


def stations(window):
    """[(s, crown height)] along *window* from its -X joint plane to its +X,
    both of which are at H."""
    joints, crests = CAPS[window]
    out = [(0.0, H)]
    for i, (s, z) in enumerate(joints):
        out.append((s, z))
        if i < len(crests) and crests[i] is not None:
            out.append(((s + joints[i + 1][0]) / 2.0, crests[i]))
    return out + [(WIN, H)]


def thin(line, n):
    """*line* with n segments: the interior stations whose loss moves the
    crown least are dropped one at a time."""
    line = list(line)
    while len(line) - 1 > n:
        def cost(i):
            (a, za), (b, zb), (c, zc) = line[i - 1:i + 2]
            return abs(zb - (za + (zc - za) * (b - a) / (c - a))) * (c - a)
        line.pop(min(range(1, len(line) - 1), key=cost))
    return line


# The stones that cross a joint plane, from the ground up the face: (course
# foot, course head, half length, id, tone). The same at both ends of every
# window, on both faces.
EDGE = ((0.0, 0.33, 0.37, ID_S1, 1.00), (0.33, 0.56, 0.24, ID_S4, 0.98),
        (0.56, 0.77, 0.33, ID_S2, 1.03))
CAP_FOOT = 0.77             # the cap course's foot, up the face from the ground


def _split(rng, a, b, lo, hi):
    """Break a..b into lengths of about lo..hi."""
    out = [a]
    while b - out[-1] > hi:
        rest = b - out[-1]
        w = rng.uniform(lo, hi)
        if rest - w < lo:
            w = rest / 2.0
        out.append(out[-1] + w)
    return out + [b]


def window_stones(window):
    """The stones of a window as rows (s, t, half length, half height, turn,
    id, tone, lean s, lean t, belly): s along the wall from the -X plane,
    t up the unfolded section from its centre line (front negative). Large
    stones low, some two courses high, flat ones on top, small wedges in the
    beds."""
    out = []
    rng = _rng(71, window)

    def stone(s0, s1, h0, h1, side, mid=None, tone=None, wild=1.0):
        t0, t1 = sorted((side * (T_HALF - h0), side * (T_HALF - h1)))
        if mid is None:
            # a big stone keeps to the common greys, or it is recognised when
            # the window comes round again
            big = h1 - h0 > 0.27
            mid = int(rng.choice(STONES, p=(0.42, 0.33, 0.18, 0.07, 0.0) if big
                                 else (0.32, 0.23, 0.16, 0.18, 0.11)))
        tone = tone if tone is not None else rng.uniform(0.94, 1.06)
        out.append(((s0 + s1) / 2, (t0 + t1) / 2, (s1 - s0) / 2, (t1 - t0) / 2,
                    math.radians(rng.uniform(-5, 5)) * wild, mid, tone,
                    rng.uniform(-TILT, TILT) * wild, rng.uniform(-TILT, TILT) * wild,
                    DOME * (1.0 if wild == 0 else rng.uniform(0.7, 1.3))))

    for side in (-1, 1):
        for h0, h1, e, mid, tone in EDGE:
            stone(-e, e, h0, h1, side, mid, tone, 0.0)
            stone(WIN - e, WIN + e, h0, h1, side, mid, tone, 0.0)
        lines = [_split(rng, e, WIN - e, lo, hi) for (_, _, e, _, _), (lo, hi)
                 in zip(EDGE, ((0.46, 0.92), (0.34, 0.74), (0.26, 0.62)))]
        low, mid_, high = lines
        used = set()
        for a, b in zip(low, low[1:]):              # the big ones
            top = 0.33 + rng.uniform(-0.05, 0.05)
            if rng.uniform() < 0.16:                # two flat stones instead
                cut = top * rng.uniform(0.42, 0.58)
                stone(a, b, 0.0, cut, side)
                stone(a, b, cut, top, side)
            else:
                stone(a, b, 0.0, top, side)
        for i, (a, b) in enumerate(zip(mid_, mid_[1:])):
            head = 0.56 + rng.uniform(-0.035, 0.035)
            if rng.uniform() < 0.30 and b - a < 0.66:    # up through the next course
                head = 0.77
                used.add((a, b))
            stone(a, b, 0.33, head, side)
        for a, b in zip(high, high[1:]):
            c = (a + b) / 2.0
            if any(u0 < c < u1 for u0, u1 in used):
                continue
            stone(a, b, 0.56, 0.77, side)
        for line, h in ((low, 0.33), (mid_, 0.56)):      # wedges in the beds
            for x in line[1:-1]:
                if rng.uniform() < 0.55:
                    w, hh = rng.uniform(0.05, 0.10), rng.uniform(0.022, 0.035)
                    stone(x - w, x + w, h - hh, h + hh, side)
    # the cap course: flat slabs through the wall, some of two halves
    cap_t = T_HALF - CAP_FOOT
    joints = [s for s, _ in CAPS[window][0]]
    ends = [(-EDGE_CAP, EDGE_CAP, ID_S3, 0.97, 0.0), (WIN - EDGE_CAP, WIN + EDGE_CAP, ID_S3, 0.97, 0.0)]
    ends += [(a, b, None, None, 0.5) for a, b in zip(joints, joints[1:])]
    for a, b, mid, tone, wild in ends:
        cut = rng.uniform(-0.09, 0.09)
        halves = [(-cap_t, cap_t)] if wild == 0.0 or rng.uniform() < 0.5 \
            else [(-cap_t, cut), (cut, cap_t)]
        for t0, t1 in halves:
            mm = mid if mid is not None else int(rng.choice(STONES, p=(0.34, 0.2, 0.26, 0.14, 0.06)))
            out.append(((a + b) / 2, (t0 + t1) / 2, (b - a) / 2, (t1 - t0) / 2,
                        math.radians(rng.uniform(-2, 2)) * wild, mm,
                        tone or rng.uniform(0.95, 1.08), 0.0, 0.0, DOME * 0.6))
    return out


# ================================================================== pieces
class Run:
    """A straight run between its joint planes, no pier; *windows* are the
    atlas windows it shows, one per WIN metres."""

    kind = "run"

    def __init__(self, length, windows):
        self.length = float(length)
        self.windows = tuple(windows)
        if abs(len(self.windows) * WIN - self.length) > EPS:
            raise ValueError("a run is whole windows of %.1f m" % WIN)


class Filler(Run):
    """A short run that makes a gate up to a whole cell: the first *length*
    metres of one window. Its -X end is a joint plane like any other; at +X
    the picture is cut, for the gate post, though the section is the joint's.
    Turned by 180 degrees it serves the gate's other side."""

    def __init__(self, length, window):
        self.length = float(length)
        self.windows = (window,)

    def line(self):
        """The crown's stations: the joint plane, the window's own as far as
        they lie clear of the cut, and the cut, back at H."""
        near = [(s, z) for s, z in stations(self.windows[0]) if s < self.length - 0.2]
        return near + [(self.length, H)]


class Corner:
    """The block pier, centred on the joint point it closes; no front."""

    kind = "corner"


class Gate:
    """One side of the open gate; *side* "left" stands on the opening's -X
    edge (its post and leaf toward -X), "right" mirrors it."""

    kind = "gate"

    def __init__(self, side):
        if side not in ("left", "right"):
            raise ValueError("side is left or right, not %r" % side)
        self.side = side
        self.away = -1.0 if side == "left" else 1.0

    def x(self, d0, d1):
        """Plan x range of distances d0..d1 from the opening's edge."""
        a, b = self.away * d0, self.away * d1
        return min(a, b), max(a, b)


# ============================================================ layout checks
def check_layout(piece=None):
    """What the numbers must keep true for the joint rule and the atlas."""
    p = []
    for k in range(WINDOWS):
        line = stations(k)
        if any(b[0] - a[0] < 0.2 for a, b in zip(line, line[1:])):
            p.append("window %d: crown stations crowd each other" % k)
        if any(abs(z - H) > CROWN_MAX + EPS for _, z in line):
            p.append("window %d: the crown leaves H +- %.2f" % (k, CROWN_MAX))
        joints = CAPS[k][0]
        if abs(joints[0][0] - EDGE_CAP) > EPS or abs(joints[-1][0] - WIN + EDGE_CAP) > EPS:
            p.append("window %d: the cap stone at a joint plane is not EDGE_CAP" % k)
    if not HP > HB + 0.05 or not PIER_SHAFT > H + 0.03:
        p.append("the block pier does not swallow a wall end")
    if not JOINT_D < POST_W or not POST_SHAFT > H + 0.1:
        p.append("a run's end would not land inside the gate post")
    if not LEAF_Y0 > max(HB, POST_Y + POST_W / 2.0) + 0.01:
        p.append("the leaf does not clear the wall and the post")
    if LEAF_D[0] <= 0.0:
        p.append("the leaf enters the opening")
    if isinstance(piece, Filler):
        if abs(2 * JOINT_D + GATE_W + piece.length - GATE_CELL) > EPS:
            p.append("the filler does not make the gate up to its cell")
        if not EDGE_CAP + 0.2 < piece.length < WIN - EDGE_CAP:
            p.append("the filler cuts a cap stone at a joint plane")
    rects = dict(R)
    for k, c in enumerate(WIN_C):
        rects["window%d" % k] = (WIN_X - WIN_BLEED, c - m(T_HALF) - FOOT_BLEED,
                                 WIN_W + 2 * WIN_BLEED, 2 * (m(T_HALF) + FOOT_BLEED))
    p += atlas.region_problems(rects, ATLAS, edge=1, gap=3)
    for name, w, h in (("pier_a", 2 * HP, PIER_SHAFT), ("pier_top", 2 * HPC, 2 * HPC),
                       ("pier_side", 2 * HPC, PIER_CAP - PIER_SHAFT), ("post_a", POST_W, POST_SHAFT),
                       ("post_top", POST_W, POST_W), ("end", 2 * HB, H + CROWN_MAX),
                       ("iron", LEAF_W, RAIL_B)):
        if m(w) > R[name][2] + 0.01 or m(h) > R[name][3] + 0.01:
            p.append("%s overruns its region" % name)
    return p


# ================================================================= painting
class Patch:
    """A block of samples painted on its own and laid on the canvas: a
    window, with everything random on it forced to one symmetric field near
    the joint planes, or a plain region (ends=False)."""

    def __init__(self, c, x0, x1, y0, y1, seed, ends=False):
        self.c, self.seed, self.ends = c, seed, ends
        self.sy, self.sx, self.Y, self.X = c.field(x0, x1, y0, y1)
        self.shape = self.Y.shape
        self.mid = np.zeros(self.shape, np.uint8)
        self.shade = np.ones(self.shape, np.float32)
        self.ao = np.ones(self.shape, np.float32)
        self.height = np.zeros(self.shape, np.float32)
        if ends:
            s = (self.X - WIN_X) / PPM
            self.to_end = np.minimum(np.abs(s), np.abs(WIN - s))
            self.own = atlas.smoothstep(0.04, 0.42, np.minimum(s, WIN - s))

    def noise(self, seed, sx, sy=None):
        """Unit noise of sx x sy pixels; on a window the joint planes' own
        field near them: mirrored about the plane and the centre line."""
        from scipy.ndimage import gaussian_filter
        sy = sx if sy is None else sy
        ss = self.c.ss
        a = _rng(seed, self.seed).standard_normal(self.shape).astype(np.float32)
        a = gaussian_filter(a, (sy * ss, sx * ss), mode="wrap")
        a /= max(float(a.std()), 1e-9)
        if not self.ends:
            return a
        n = int(m(1.0) * ss)
        e = _rng(seed, 9999).standard_normal((self.shape[0], 2 * n)).astype(np.float32)
        e = gaussian_filter(e, (sy * ss, sx * ss), mode="wrap")
        e = e + e[::-1]
        e = e + e[:, ::-1]
        e = e[:, n:] / max(float(e.std()), 1e-9)
        i = np.clip((self.to_end * PPM * ss).astype(np.int64), 0, n - 1)
        rows = np.arange(self.shape[0])[:, None]
        w = self.own
        return (a * w + e[rows, i] * (1.0 - w)) / np.sqrt(w * w + (1.0 - w) ** 2)

    def lay(self):
        for name in ("mid", "shade", "ao", "height"):
            getattr(self.c, name)[self.sy, self.sx] = getattr(self, name)

    def weather(self, field, value):
        self.c.weather.f[field][self.sy, self.sx] += value


def lay_stones(p, S, T, stones, joint=0.007, corner=0.016, power=7.0):
    """Paint *stones* over patch *p*, whose samples lie at (S, T) metres:
    every sample goes to the stone it is nearest to by a rounded-block
    measure, the joints are cut out between them, and each stone gets its
    tone, its belly and its lean. Returns (stone mask, distance in from the
    stone's edge in metres)."""
    from scipy.ndimage import distance_transform_edt
    warp = 0.013
    w = p.own if p.ends else 1.0
    Sw = S + warp * w * p.noise(21, 7.0)
    Tw = T + warp * 0.7 * w * p.noise(22, 9.0)
    if p.ends:                                  # the beds wander, but not at a joint plane
        Tw = Tw + 0.017 * w * p.noise(26, 34.0, 60.0) + 0.009 * w * p.noise(27, 12.0, 30.0)
    best = np.full(S.shape, np.inf, np.float32)
    label = np.zeros(S.shape, np.int32)
    for i, (s, t, a, b, turn, *_rest) in enumerate(stones):
        ds, dt = Sw - s, Tw - t
        cs, sn = math.cos(turn), math.sin(turn)
        u, v = np.abs(cs * ds + sn * dt), np.abs(cs * dt - sn * ds)
        # metres outside (or inside) the block, so a small wedge stays small
        d = ((u / a) ** power + (v / b) ** power) ** (1.0 / power)
        f = (d - 1.0) * min(a, b)
        hit = f < best
        best[hit], label[hit] = f[hit], i
    # distance to the nearest sample of another stone
    edge = np.zeros(S.shape, bool)
    for ax in (0, 1):
        d = np.diff(label, axis=ax) != 0
        lo = [slice(None)] * 2
        hi = [slice(None)] * 2
        lo[ax], hi[ax] = slice(0, -1), slice(1, None)
        edge[tuple(lo)] |= d
        edge[tuple(hi)] |= d
    mpp = 1.0 / (PPM * p.c.ss)
    dist = distance_transform_edt(~edge) * mpp
    half = joint * (1.0 + 0.5 * np.clip(p.noise(23, 5.0), -1.2, 1.8))
    # round the corners: shrink each stone by *corner*, then grow it back
    core = dist > half + corner
    dcore, idx = distance_transform_edt(~core, return_indices=True)
    dcore *= mpp
    same = label[idx[0], idx[1]] == label
    small = np.array([min(st[2], st[3]) < 0.06 for st in stones])[label]
    solid = np.where(small, dist > half * 0.8, (dcore < corner) & same & (dist > half * 0.6))
    inside = distance_transform_edt(solid) * mpp
    table = np.array([(st[5], st[6], st[7], st[8], st[9], st[0], st[1]) for st in stones], np.float64)
    st = table[label]
    p.mid[...] = np.where(solid, st[..., 0], ID_GAP).astype(np.uint8)
    belly = st[..., 4] * (1.0 - np.exp(-inside / 0.022))
    lean = 2.0 * (st[..., 2] * (S - st[..., 5]) + st[..., 3] * (T - st[..., 6]))
    p.height[...] = np.where(solid, belly + lean + 0.0022 * p.noise(24, 3.2)
                             + 0.0007 * p.noise(25, 0.9), -GAP_D)
    p.shade[...] = np.where(solid, st[..., 1] * (0.80 + 0.20 * atlas.smoothstep(0.0, 0.035, inside)),
                            0.92)
    p.ao[...] = np.where(solid, 0.72 + 0.28 * atlas.smoothstep(0.0, 0.045, inside), 0.42)
    return solid, inside


def granite_grain(p, solid, amount=1.0):
    """Granite's speckle and its slow change of tone."""
    f = 1.0 + amount * (0.055 * p.noise(31, 0.45) + 0.045 * p.noise(32, 2.2)
                        + 0.035 * p.noise(33, 9.0))
    p.shade[solid] *= np.clip(f, 0.7, 1.35)[solid]


def grow(p, solid, inside, upward):
    """Lichen on the stones and moss in the joints. *upward* is 0..1, how far
    a sample's face looks at the sky: the top carries most of it."""
    bare = 6.0 * (1.0 - p.own)                  # little at a joint plane: it would repeat
    crust = -bare + p.noise(41, 1.3) + 1.1 * p.noise(42, 11.0) + 0.9 * upward
    p.mid[solid & (crust > 2.75)] = ID_LICHEN
    gold = -bare + p.noise(43, 1.1) + 1.2 * p.noise(44, 14.0) + 0.5 * upward
    p.mid[solid & (gold > 3.25)] = ID_LICHEN2
    moss = -bare + 0.6 * p.noise(45, 1.6) + 1.1 * p.noise(46, 9.0) + 0.7 * upward
    low = inside < 0.022
    p.mid[(moss > 1.55) & low] = ID_MOSS
    green = p.mid == ID_MOSS
    p.shade[green] = 0.95 + 0.10 * p.noise(47, 0.8)[green]
    p.height[green] = np.maximum(p.height[green], -0.006) + 0.002
    p.ao[green] = np.maximum(p.ao[green], 0.70)


def paint_window(c, k):
    y0, y1 = WIN_C[k] - m(T_HALF) - FOOT_BLEED, WIN_C[k] + m(T_HALF) + FOOT_BLEED
    p = Patch(c, WIN_X - WIN_BLEED, WIN_X + WIN_W + WIN_BLEED, y0, y1, 100 + k, ends=True)
    S, T = (p.X - WIN_X) / PPM, (p.Y - WIN_C[k]) / PPM
    solid, inside = lay_stones(p, S, T, window_stones(k))
    granite_grain(p, solid)
    h = T_HALF - np.abs(T)                      # up the face from the ground
    top = atlas.smoothstep(T_SIDE - 0.02, T_SIDE + T_CHAMFER, h)
    grow(p, solid, inside, top)
    p.shade *= 0.84 + 0.16 * np.clip(h / 0.16, 0.0, 1.0) ** 0.7
    p.ao *= 0.80 + 0.20 * np.clip(h / 0.16, 0.0, 1.0)
    p.lay()
    unit = atlas.smoothstep(-1.5, 1.5, p.noise(51, 22.0))
    speck = atlas.smoothstep(1.3, 2.2, p.noise(52, 1.2))
    foot = np.clip(h, 0.0, None)
    p.weather("D", 0.03 + 0.05 * unit + 0.24 * np.exp(-foot / 0.12) * (0.6 + 0.4 * unit)
              + 0.16 * speck * np.exp(-foot / 0.28) + 0.05 * top * unit)
    p.weather("G", 0.22 * np.exp(-foot / 0.10) * unit
              + 0.06 * atlas.smoothstep(0.6, 1.8, p.noise(53, 12.0)))
    return p


def paint_end(c):
    """A wall's end, seen beside the gate post: stones across the section."""
    x, y, w, h = R["end"]
    p = Patch(c, x - PAD, x + w + PAD, y - PAD, y + h + PAD, 131)
    S, T = (p.X - x - w / 2.0) / PPM, (p.Y - y) / PPM
    rng = _rng(131)
    stones = []
    for z0, z1, cuts in ((0.0, 0.33, (-0.34, 0.05, 0.34)), (0.33, 0.56, (-0.34, -0.08, 0.34)),
                         (0.56, 0.77, (-0.34, 0.09, 0.34)), (0.77, 1.02, (-0.34, 0.34))):
        for a, b in zip(cuts, cuts[1:]):
            stones.append(((a + b) / 2, (z0 + z1) / 2, (b - a) / 2, (z1 - z0) / 2, 0.0,
                           int(rng.choice(STONES[:4])), rng.uniform(0.94, 1.04), 0.0, 0.0, DOME))
    solid, inside = lay_stones(p, S, T, stones)
    granite_grain(p, solid)
    p.shade *= 0.84 + 0.16 * np.clip(T / 0.16, 0.0, 1.0) ** 0.7
    p.lay()
    p.weather("D", 0.05 + 0.24 * np.exp(-np.clip(T, 0.0, None) / 0.12))


def paint_hewn(c, name, blocks, seed, mids, foot=True, tooled=0.0009,
               margin=True):
    """A hewn granite face: squared *blocks* (x0, x1, y0, y1 in metres from
    the region's corner), pitted by the point chisel, arrises worn, a tooled
    margin round each unless *margin* is off."""
    x, y, w, h = R[name]
    p = Patch(c, x - PAD, x + w + PAD, y - PAD, y + h + PAD, seed)
    S, T = (p.X - x) / PPM, (p.Y - y) / PPM
    p.mid[...] = ID_GAP
    p.height[...] = -0.010
    p.ao[...] = 0.55
    W, HH = w / PPM, h / PPM
    pits = p.noise(61, 1.0)
    chip = 0.0025 * p.noise(62, 2.0)
    for i, (x0, x1, y0, y1) in enumerate(blocks):
        # a block at the region's edge runs on into the bleed
        a0, a1 = (x0 if x0 > EPS else -1.0), (x1 if x1 < W - 0.02 else W + 1.0)
        b0, b1 = (y0 if y0 > EPS else -1.0), (y1 if y1 < HH - 0.02 else HH + 1.0)
        d = np.minimum(np.minimum(S - a0, a1 - S), np.minimum(T - b0, b1 - T)) + chip
        hit = d > 0.009
        rim = np.clip((d - 0.009) / 0.012, 0.0, 1.0)
        # the margin follows the true arrises, region edge or not
        true = np.minimum(np.minimum(S - x0, x1 - S), np.minimum(T - y0, y1 - T))
        field = atlas.smoothstep(0.030, 0.045, true) if margin else np.ones_like(true)
        p.mid[hit] = mids[i % len(mids)]
        tone = _rng(seed, i).uniform(0.95, 1.05)
        p.shade[hit] = (tone * (0.86 + 0.14 * rim) * (1.03 - 0.05 * field))[hit]
        p.ao[hit] = (0.78 + 0.22 * rim)[hit]
        p.height[hit] = (0.008 * np.sqrt(rim) + field * (0.004 + tooled * pits))[hit]
    solid = p.mid != ID_GAP
    granite_grain(p, solid, 0.85)
    crust = p.noise(63, 1.2) + 1.1 * p.noise(64, 10.0)
    p.mid[solid & (crust > 3.0)] = ID_LICHEN
    if foot:
        p.shade *= 0.86 + 0.14 * np.clip(T / 0.14, 0.0, 1.0) ** 0.7
    p.lay()
    unit = atlas.smoothstep(-1.5, 1.5, p.noise(65, 20.0))
    dirt = 0.03 + 0.06 * unit
    if foot:
        z = np.clip(T, 0.0, None)
        runs = atlas.smoothstep(0.3, 1.5, p.noise(66, 0.8, 24.0))
        dirt = dirt + 0.24 * np.exp(-z / 0.12) * (0.6 + 0.4 * unit) \
            + 0.12 * runs * np.exp(-np.clip(HH - T, 0.0, None) / 0.35)
        p.weather("G", 0.20 * np.exp(-z / 0.10) * unit)
    p.weather("D", dirt)


def paint_unique(c):
    a, b = PIER_COURSES
    w, top = 2 * HP, R["pier_a"][3] / PPM
    hewn = (ID_HEWN, ID_HEWN2)
    paint_hewn(c, "pier_a", [(0, w, 0, a), (0, 0.42, a, b), (0.42, w, a, b), (0, w, b, top)],
               141, hewn)
    paint_hewn(c, "pier_b", [(0, 0.40, 0, a), (0.40, w, 0, a), (0, w, a, b), (0, 0.33, b, top),
                             (0.33, w, b, top)], 142, hewn)
    x, y, w, h = R["pier_top"]
    paint_hewn(c, "pier_top", [(0, w / PPM, 0, h / PPM)], 143, (ID_HEWN,), foot=False)
    x, y, w, h = R["pier_side"]
    paint_hewn(c, "pier_side", [(0, w / PPM, 0, h / PPM)], 144, (ID_HEWN,), foot=False,
               margin=False)
    for name, seed in (("post_a", 145), ("post_b", 146)):
        x, y, w, h = R[name]
        paint_hewn(c, name, [(0, w / PPM, 0, h / PPM)], seed, (ID_HEWN,), tooled=0.0012)
    x, y, w, h = R["post_top"]
    paint_hewn(c, "post_top", [(0, w / PPM, 0, h / PPM)], 147, (ID_HEWN,), foot=False)
    # half drill holes down one arris of the post, where the block was split
    x, y, w, h = R["post_b"]
    for i in range(7):
        yy = y + 14 + 10.5 * i
        c.paint(x + 0.4, x + 1.8, yy, yy + 5.5, None, None, 0.8, height=-0.006)
        c.mul(x + 0.4, x + 1.8, yy, yy + 5.5, 0.80)
    atlas.paint_patches(c, R, {"iron": (ID_IRON, 1.0, 1.0), "bed": (ID_GAP, 1.0, 0.45),
                               "blank": (ID_BLANK, 1.0, 1.0)})


def paint(ss=atlas.SS):
    """Paint once: ids, shade, AO and height; colour comes per variant."""
    problems = check_layout()
    if problems:
        raise ValueError("atlas layout: " + "; ".join(problems))
    c = atlas.Canvas(ATLAS, ss, PPM)
    w = weathering.Weather(c, steel=(ID_IRON,))
    for k in range(WINDOWS):
        paint_window(c, k)
    paint_end(c)
    paint_unique(c)
    x, y, wd, h = R["iron"]
    c.shade[c.mid == ID_IRON] *= (1.0 + 0.05 * atlas.noise(c, 5, 3.0))[c.mid == ID_IRON]
    w.add("R", x - PAD, x + wd + PAD, y - PAD, y + h + PAD,
          lambda Y, X, nz: 0.10 * nz("speck") + 0.05 * nz("blotch"), (ID_IRON,))
    c.pad()
    return c


def lut(variant):
    pal = VARIANTS[variant]
    t = np.zeros((256, 3), np.float32)
    for i, col in FIXED.items():
        t[i] = col
    for key, i in (("s1", ID_S1), ("s2", ID_S2), ("s3", ID_S3), ("s4", ID_S4), ("s5", ID_S5),
                   ("hewn", ID_HEWN), ("hewn2", ID_HEWN2)):
        t[i] = pal[key]
    return t


def export(asset_dirs, ss=atlas.SS):
    """Paint once; write each piece's albedo per variant, ORM and normal map
    into its export/, named for the piece. No emission: the wall is unlit."""
    c = paint(ss)
    cav = atlas.cavity(c, radius_px=1.5, depth_m=0.025)
    maps = {"orm": atlas.orm(c, SURFACE, None, 0.4 * cav), "normal": atlas.normal_map(c)}
    for v in VARIANTS:
        maps["albedo_" + v] = atlas.albedo(c, lut(v), grime=0.18 * cav)
    written = []
    for d in asset_dirs:
        name = os.path.basename(os.path.normpath(d))
        out = os.path.join(d, "export")
        os.makedirs(out, exist_ok=True)
        for key, arr in maps.items():
            written.append(atlas.save(arr, os.path.join(out, "%s_%s.png" % (name, key))))
    return written


# ================================================================ geometry
# Everything below runs inside Blender only. A tier is closed solids that
# share no vertex and cut nothing; assemble() checks each.
CROWN_SEGMENTS = {0: 11, 1: 6, 2: 4, 3: 2}      # per window


def builder():
    import shell_build
    return shell_build.Builder(ATLAS, digits=5)


def patch(name):
    x, y, w, h = R[name]
    return lambda co: (x + w / 2.0, y + h / 2.0)


def region(name, u, v):
    """Region *name* with u(co), v(co) in metres from its lower left corner."""
    x, y, _, _ = R[name]
    return lambda co: (x + m(u(co)), y + m(v(co)))


def section(z):
    """The wall's section where its crown is at *z*: (y, z, t) up the front,
    over the top and down the back, t the unfolded V in metres from the
    centre line. The shoulder slides on the battered face with the crown."""
    zs = Z_SH + 0.7 * (z - H)
    ys = HB - BATTER * zs
    ts = T_HALF - math.hypot(HB - ys, zs)
    front = [(-HB, 0.0, -T_HALF), (-ys, zs, -ts), (-HC, z, -HC)]
    return front + [(-y, zz, -t) for y, zz, t in reversed(front)]


def run_solid(piece, level):
    """A run as one solid. Each face below the shoulder is one plane from end
    to end, so its foot needs vertices only where the window changes."""
    B = builder()
    x0 = -piece.length / 2.0
    blank = patch("blank")
    foot = [x0 + WIN * i for i in range(len(piece.windows) + 1)]
    for i, k in enumerate(piece.windows):
        a = foot[i]
        line = thin(stations(k), CROWN_SEGMENTS[level])
        rows = [[((a + s, y, z), (WIN_X + m(s), WIN_C[k] + m(t))) for y, z, t in section(zc)]
                for s, zc in line]

        def face(corners):
            B.face([co for co, _ in corners], [uv for _, uv in corners])
        first, last = rows[0], rows[-1]
        face([first[0], last[0]] + [r[1] for r in reversed(rows)])      # front
        face([last[5], first[5]] + [r[4] for r in rows])                # back
        for r, q in zip(rows, rows[1:]):
            for j in (1, 2, 3):
                face([r[j], q[j], q[j + 1], r[j + 1]])
    ring = [(x, -HB, 0.0) for x in foot] + [(x, HB, 0.0) for x in reversed(foot)]
    B.face(list(reversed(ring)), blank)
    for x, s in ((foot[0], -1.0), (foot[-1], 1.0)):
        cos = [(x, y, z) for y, z, _ in section(H)]
        B.face(cos if s > 0 else list(reversed(cos)),
               region("end", lambda co, s=s: HB + s * co.y + 0.0125, lambda co: co.z))
    return B


def filler_solid(piece):
    """The filler as one solid, run_solid()'s faces over its few stations;
    the same on every tier, 28 triangles being the least that keeps the dip
    at its cap joint."""
    B = builder()
    x0, k = -piece.length / 2.0, piece.windows[0]
    blank = patch("blank")
    rows = [[((x0 + s, y, z), (WIN_X + m(s), WIN_C[k] + m(t))) for y, z, t in section(zc)]
            for s, zc in piece.line()]

    def face(corners):
        B.face([co for co, _ in corners], [uv for _, uv in corners])
    first, last = rows[0], rows[-1]
    face([first[0], last[0]] + [r[1] for r in reversed(rows)])          # front
    face([last[5], first[5]] + [r[4] for r in rows])                    # back
    for r, q in zip(rows, rows[1:]):
        for j in (1, 2, 3):
            face([r[j], q[j], q[j + 1], r[j + 1]])
    B.face([first[0][0], first[5][0], last[5][0], last[0][0]], blank)
    for row, s in ((first, -1.0), (last, 1.0)):
        cos = [co for co, _ in row]
        B.face(cos if s > 0 else list(reversed(cos)),
               region("end", lambda co, s=s: HB + s * co.y + 0.0125, lambda co: co.z))
    return B


SQUARE = ((-1, -1), (1, -1), (1, 1), (-1, 1))


def block(cx, cy, rings, apex, side, top):
    """A square block on (cx, cy): *rings* (half width, z) from the foot up
    and a low pyramid to *apex*; side(k, z0, z1, u) gives the UV function of
    side k's band, u(co) being metres along it from its left arris."""
    B = builder()

    def P(h, z, k):
        return (cx + SQUARE[k % 4][0] * h, cy + SQUARE[k % 4][1] * h, z)
    wide = rings[0][0]
    for (h0, z0), (h1, z1) in zip(rings, rings[1:]):
        for k in range(4):
            tx = SQUARE[(k + 1) % 4][0] - SQUARE[k][0]
            ty = SQUARE[(k + 1) % 4][1] - SQUARE[k][1]

            def u(co, tx=tx / 2.0, ty=ty / 2.0, half=max(h0, wide)):
                return half + (co.x - cx) * tx + (co.y - cy) * ty
            B.face([P(h0, z0, k), P(h0, z0, k + 1), P(h1, z1, k + 1), P(h1, z1, k)],
                   side(k, z0, z1, u))
    h, z = rings[-1]
    if apex is None:
        B.face([P(h, z, k) for k in range(4)], top)
    else:
        for k in range(4):
            B.face([P(h, z, k), P(h, z, k + 1), (cx, cy, apex)], top)
    h, z = rings[0]
    B.face([P(h, z, k) for k in reversed(range(4))], patch("blank"))
    return B


def corner_solid(level):
    """LOD0: the courses set apart by open beds, the cap's overhang, its low
    top. The other tiers close the beds and keep the cap, whose shadow line
    is seen well past the last switch of so small a piece."""
    if level == 0:
        rings = [(HP, 0.0)]
        for z in PIER_COURSES:
            rings += [(HP, z - BED / 2), (HP - BED_D, z - BED / 2), (HP - BED_D, z + BED / 2),
                      (HP, z + BED / 2)]
        rings += [(HP, PIER_SHAFT), (HPC, PIER_SHAFT), (HPC, PIER_CAP)]
    else:
        rings = [(HP, 0.0), (HP, PIER_SHAFT), (HPC, PIER_SHAFT), (HPC, PIER_CAP)]

    def side(k, z0, z1, u):
        name = "pier_a" if k % 2 == 0 else "pier_b"
        if z0 >= PIER_SHAFT - EPS and z1 > z0 + EPS:
            return region("pier_side", u, lambda co: co.z - PIER_SHAFT)
        if abs(z1 - z0) < EPS or z1 - z0 < BED + EPS:
            return patch("bed")
        return region(name, u, lambda co: co.z)
    top = region("pier_top", lambda co: HPC + co.x, lambda co: HPC + co.y)
    return block(0.0, 0.0, rings, PIER_H, side, top)


def iron(axis):
    """A bar's UV: along the iron strip by its own length, across at the
    strip's middle; the paint has no direction to keep."""
    x, y, w, h = R["iron"]
    return lambda co: (x + 1.0 + (abs(co[axis]) * PPM) % (w - 2.0), y + h / 2.0)


def bar_box(x0, x1, y0, y1, z0, z1, axis):
    B = builder()
    ring = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    for k in range(4):
        a, b = ring[k], ring[(k + 1) % 4]
        B.face([a + (z0,), b + (z0,), b + (z1,), a + (z1,)], iron(axis))
    B.face([p + (z1,) for p in ring], iron(axis))
    B.face([p + (z0,) for p in reversed(ring)], iron(axis))
    return B


def picket(x, w, y0, y1, z0, z1, tip):
    """An upright three-sided bar, an arris to the yard, drawn to a point."""
    B = builder()
    tri = [(x - w / 2, y0), (x + w / 2, y0), (x, y1)]
    zt = z1 - tip
    for k in range(3):
        a, b = tri[k], tri[(k + 1) % 3]
        B.face([a + (z0,), b + (z0,), b + (zt,), a + (zt,)], iron(2))
        B.face([a + (zt,), b + (zt,), (x, (y0 + y1) / 2, z1)], iron(2))
    B.face([p + (z0,) for p in reversed(tri)], iron(2))
    return B


def prism_bar(p0, p1, w, y0, y1):
    """A three-sided bar from p0 to p1 (x, z), upright or level."""
    B = builder()
    (xa, za), (xb, zb) = p0, p1
    level = abs(za - zb) < EPS
    axis = 0 if level else 2
    off = [(-w / 2, y0), (w / 2, y0), (0.0, y1)]

    def at(x, z, o):
        return (x, o[1], z + o[0]) if level else (x + o[0], o[1], z)
    A, C = [at(xa, za, o) for o in off], [at(xb, zb, o) for o in off]
    for k in range(3):
        B.face([A[k], A[(k + 1) % 3], C[(k + 1) % 3], C[k]], iron(axis))
    B.face(list(reversed(A)), iron(axis))
    B.face(C, iron(axis))
    return B


def slim_bar(p0, p1, w, y0, y1):
    """The leanest closed bar, four triangles: its two ends are the two
    diagonals of its section, so it shows its full width *w* along its whole
    length from the front, the back and the side."""
    B = builder()
    (xa, za), (xb, zb) = p0, p1
    level = abs(za - zb) < EPS
    h = w / 2

    def at(x, z, o, y):
        return (x, y, z + o) if level else (x + o, y, z)
    q = [at(xa, za, -h, y0), at(xa, za, h, y1), at(xb, zb, h, y0), at(xb, zb, -h, y1)]
    for tri in ((0, 1, 2), (0, 3, 1), (0, 2, 3), (1, 3, 2)):
        B.face([q[i] for i in tri], iron(0 if level else 2))
    return B


# per tier: uprights between the stiles, and an upright's width
FAR_PICKETS = {2: (PICKETS, 0.026), 3: (5, 0.036)}


def gate_solids(g, level):
    """The post, two pintles and the leaf: rails and stiles in one plane on
    the wall's side, the pickets riveted before them on the yard's, each its
    own solid. LOD1 has blunt pickets and flat rails; from LOD2 every bar is a
    slim_bar(), and LOD3 has fewer, wider uprights."""
    hw = POST_W / 2.0
    cx = g.away * hw

    def side(k, z0, z1, u):
        return region("post_a" if k % 2 == 0 else "post_b", u, lambda co: co.z)
    top = region("post_top", lambda co: hw + co.x - cx, lambda co: hw + co.y - POST_Y)
    parts = [block(cx, POST_Y, [(hw, 0.0), (hw, POST_SHAFT if level < 3 else POST_H - 0.02)],
                   POST_H if level < 3 else None, side, top)]
    d0, d1 = LEAF_D
    ym = LEAF_Y0 + RAIL_T                       # the rails' yard side
    py0 = ym + PICKET_GAP
    inner = (d0 + STILE_B, d1 - STILE_B)
    n = PICKETS if level < 2 else FAR_PICKETS[level][0]
    step = (d1 - d0) / (n + 1)
    at = [d0 + step * (i + 1) for i in range(n)]
    if level == 0:
        for z in RAILS:
            x0, x1 = g.x(inner[0] + 0.002, inner[1] - 0.002)
            parts.append(bar_box(x0, x1, LEAF_Y0, ym, z - RAIL_B / 2, z + RAIL_B / 2, 0))
        for d in (d0, inner[1]):
            x0, x1 = g.x(d, d + STILE_B)
            parts.append(bar_box(x0, x1, LEAF_Y0 - 0.008, LEAF_Y1, STILE_Z[0], STILE_Z[1], 2))
        for d in at:
            parts.append(picket(g.away * d, PICKET_W, py0, LEAF_Y1, PICKET_Z[0], PICKET_Z[1], 0.07))
    elif level == 1:
        for z in RAILS:
            x0, x1 = g.x(d0 + 0.02, d1 - 0.02)
            parts.append(slim_bar((x0, z), (x1, z), RAIL_B, ym - FLAT, ym))
        for d in (d0 + STILE_B / 2, d1 - STILE_B / 2):
            parts.append(prism_bar((g.away * d, STILE_Z[0]), (g.away * d, STILE_Z[1]), STILE_B,
                                   py0, LEAF_Y1))
        for d in at:
            parts.append(prism_bar((g.away * d, PICKET_Z[0]), (g.away * d, PICKET_Z[1]),
                                   PICKET_W, py0, LEAF_Y1))
    else:
        w = FAR_PICKETS[level][1]
        for z in RAILS:
            x0, x1 = g.x(d0 + 0.005, d1 - 0.005)
            parts.append(slim_bar((x0, z), (x1, z), RAIL_B, ym - FLAT, ym))
        for d in (d0 + STILE_B / 2, d1 - STILE_B / 2):
            parts.append(slim_bar((g.away * d, STILE_Z[0]), (g.away * d, STILE_Z[1]), STILE_B,
                                  py0, LEAF_Y1))
        for d in at:
            parts.append(slim_bar((g.away * d, PICKET_Z[0]), (g.away * d, PICKET_Z[1]), w,
                                  py0, py0 + FLAT))
    if level <= 1:                              # the pintles, let into the post
        for z in RAILS:
            parts.append(pintle(g.away * (d0 + STILE_B / 2), z - 0.05, level))
    return parts


def pintle(x, z, level):
    """An L-hook's arm from the post to the hinge stile, three-sided, or
    four triangles on LOD1. It stops short of both, so no two solids meet."""
    B = builder()
    ya, yb = POST_Y + POST_W / 2.0 + 0.001, LEAF_Y0 - 0.009
    if level:
        q = [(x - 0.013, ya, z), (x + 0.013, ya, z + 0.026), (x + 0.013, yb, z),
             (x - 0.013, yb, z + 0.026)]
        for tri in ((0, 1, 2), (0, 3, 1), (0, 2, 3), (1, 3, 2)):
            B.face([q[i] for i in tri], iron(1))
        return B
    tri = [(x - 0.014, z), (x + 0.014, z), (x, z + 0.026)]
    A, C = [(a, ya, b) for a, b in tri], [(a, yb, b) for a, b in tri]
    for k in range(3):
        B.face([A[k], A[(k + 1) % 3], C[(k + 1) % 3], C[k]], iron(1))
    B.face(list(reversed(A)), iron(1))
    B.face(C, iron(1))
    return B


def solids(piece, level):
    if isinstance(piece, Filler):
        return [filler_solid(piece)]
    if isinstance(piece, Run):
        return [run_solid(piece, level)]
    if isinstance(piece, Corner):
        return [corner_solid(level)]
    return gate_solids(piece, level)


def build_lod(name, piece, level):
    """One tier as an unlinked object: every solid closed, faced outward and
    triangulated, then joined; no two share a vertex or cut one another."""
    import bmesh
    import bpy
    from mathutils.bvhtree import BVHTree
    from asset_build import to_object
    objs = [to_object(B, "tmp_%s_%d" % (name, i)) for i, B in enumerate(solids(piece, level))]
    out = bmesh.new()
    trees = []
    for i, o in enumerate(objs):
        bm = bmesh.new()
        bm.from_mesh(o.data)
        bmesh.ops.triangulate(bm, faces=bm.faces[:], quad_method='BEAUTY', ngon_method='BEAUTY')
        if any(f.calc_area() < 1e-8 for f in bm.faces):
            raise ValueError("%s LOD%d: solid %d has a zero-area face" % (name, level, i))
        if bm.calc_volume(signed=True) <= 0.0:
            raise ValueError("%s LOD%d: solid %d faces inward" % (name, level, i))
        tree = BVHTree.FromBMesh(bm)
        for j, other in enumerate(trees):
            if tree.overlap(other):
                raise ValueError("%s LOD%d: solids %d and %d meet" % (name, level, j, i))
        trees.append(tree)
        bm.to_mesh(o.data)
        bm.free()
        out.from_mesh(o.data)
    obj = objs[0]
    out.to_mesh(obj.data)
    out.free()
    for o in objs[1:]:
        d = o.data
        bpy.data.objects.remove(o, do_unlink=True)
        bpy.data.meshes.remove(d)
    obj.name = "{}_LOD{}".format(name, level)
    obj.data.name = obj.name + "_mesh"
    return obj


# ==================================================================== facts
def outline(piece):
    """The piece's plan outline at ground level, build frame; a gate piece's
    post alone, the leaf being no wall."""
    if isinstance(piece, Run):
        x0, x1, y0, y1 = -piece.length / 2.0, piece.length / 2.0, -HB, HB
    elif isinstance(piece, Corner):
        x0, x1, y0, y1 = -HP, HP, -HP, HP
    else:
        x0, x1 = piece.x(0.0, POST_W)
        y0, y1 = POST_Y - POST_W / 2.0, POST_Y + POST_W / 2.0
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def facts(piece):
    """The facts sidecar's per-piece half (scripts/model_facts.py): no
    storeys, no dwellings, no doors (an opening is a gap between pieces)."""
    return {"hero": False, "dwellings": 0, "footprint": outline(piece),
            "storeys": [], "doors": []}


# ==================================================================== asset
def piece_asset(name, here, piece):
    """(Asset, build_all, facts) for one piece; the pivot is authored at
    the origin (asset_build.Asset's pivot=), not the plan's centre."""
    import asset_build
    asset_build.check_toolchain()
    A = asset_build.Asset(name, here, VARIANTS, DEFAULT_VARIANT, night_lit=False,
                          pivot=(0.0, 0.0, 0.0))

    def build_all():
        return A.build_all(lambda: check_layout(piece),
                           lambda level: build_lod(name, piece, level))
    return A, build_all, (lambda: facts(piece))


if __name__ == "__main__":
    if len(sys.argv) > 2 and sys.argv[1] == "export":
        for path in export(sys.argv[2:]):
            print(path)
    else:
        print(__doc__)
