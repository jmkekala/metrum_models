# SPDX-License-Identifier: GPL-3.0-or-later

"""The scrap of romulokero_betoniharkko: every piece, where it lies, and the
heap under it.

numpy only. facade_atlas.py paints the heap from above out of what lies there,
and build.py makes the same pieces, so a tier that drops a piece still shows
it in the picture under it.

A piece is a closed prism: an outline in (s, w), extruded along its length.
pile() throws them one at a time on a coarse mound: each tries some places and
turns, lies along the slope there, comes down until it is CLEAR above
everything under it, and keeps the try that lies closest. Nothing touches, so
each stays a closed solid of its own.

Build frame: x along the front from its left end, y back from the front
plane, z up.
"""

import functools
import math

import numpy as np

X0, X1, Y0, Y1 = 0.80, 7.20, 0.10, 5.60         # the bay's inside, and how near the front a piece may come
CELL = 0.01
NX, NY = int(round((X1 - X0) / CELL)), int(round((Y1 - Y0) / CELL))
CLEAR = 0.004
MARGIN = 0.03                                   # from the walls
TOP = 2.28                                      # nothing stands above the walls


# =================================================================== outlines
def sheet(line, t):
    """An outline of thickness *t* under the open line of (s, w) points."""
    p = [np.array(q, float) for q in line]
    low = []
    for i, q in enumerate(p):
        d = [(b - a) / np.linalg.norm(b - a) for a, b in zip(p, p[1:])][max(i - 1, 0):i + 1]
        n = sum(np.array((e[1], -e[0])) for e in d)
        n /= np.linalg.norm(n)
        low.append(q + n * t / max(0.4, abs(float(n @ np.array((d[0][1], -d[0][0]))))))
    return p + low[::-1]


def bent(width, folds, t):
    """A plate *width* wide with *folds*, (share of the width, degrees)."""
    a, s, line = 0.0, 0.0, [(0.0, 0.0)]
    for f, turn in list(folds) + [(1.0, 0.0)]:
        ln = (f - s) * width
        line.append((line[-1][0] + ln * math.cos(a), line[-1][1] + ln * math.sin(a)))
        s, a = f, a + math.radians(turn)
    return sheet(line, t)


def angle(a, t):
    return [(0, 0), (a, 0), (a, t), (t, t), (t, a), (0, a)]


def channel(b, h, t):
    return [(0, 0), (b, 0), (b, h), (b - t, h), (b - t, t), (t, t), (t, h), (0, h)]


def beam(b, h, t):
    m0, m1 = (b - t) / 2, (b + t) / 2
    return [(0, 0), (b, 0), (b, t), (m1, t), (m1, h - t), (b, h - t), (b, h), (0, h), (0, h - t), (m0, h - t),
            (m0, t), (0, t)]


def ring(r, n):
    return [(r * math.cos((i + 0.5) * 2 * math.pi / n), r * math.sin((i + 0.5) * 2 * math.pi / n)) for i in range(n)]


class Piece:
    """*outline* (s, w), counter-clockwise or not, *length* along its own axis;
    *pic*, the picture on it; *flat*, a plate and not a section; *skew* slants
    its far end."""

    def __init__(self, kind, outline, length, pic, off, skew=0.0):
        o = np.array(outline, float)
        self.kind, self.length, self.pic, self.off = kind, length, pic, off
        o -= (o.min(axis=0) + o.max(axis=0)) / 2.0
        x, y = o[:, 0], o[:, 1]
        if np.sum(x * np.roll(y, -1) - y * np.roll(x, -1)) < 0:
            o = o[::-1]
        self.outline, n = o, len(o)
        half = length / 2.0
        end = np.where(o[:, 0:1] > 0, 1.0, -1.0) * skew
        lo = np.column_stack([np.full(n, -half), o])
        hi = np.column_stack([half + end[:, 0], o])
        self.local = np.vstack([lo, hi])
        self.world = None

    def quads(self):
        n = len(self.outline)
        return [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]

    def tris(self):
        return 2 * len(self.outline) + 2 * (len(self.outline) - 2)

    def size(self):
        o = self.outline
        return self.length * float(np.ptp(o[:, 0]) + 0.6 * np.ptp(o[:, 1]))


# ===================================================================== raster
def cells(x, y):
    return (x - X0) / CELL - 0.5, (y - Y0) / CELL - 0.5


def raster_tri(p, lo, hi, ox, oy, pad=0.75):
    """The least and the greatest height of a triangle over each cell it
    reaches, *pad* cells wider than it is, into the windows *lo* and *hi*."""
    cx, cy = cells(p[:, 0], p[:, 1])
    cx, cy, z = cx - ox, cy - oy, p[:, 2]
    a0, a1 = max(int(math.floor(cx.min() - pad)), 0), min(int(math.ceil(cx.max() + pad)), lo.shape[1] - 1)
    b0, b1 = max(int(math.floor(cy.min() - pad)), 0), min(int(math.ceil(cy.max() + pad)), lo.shape[0] - 1)
    if a1 < a0 or b1 < b0:
        return
    X, Y = np.arange(a0, a1 + 1)[None, :], np.arange(b0, b1 + 1)[:, None]
    area = (cx[1] - cx[0]) * (cy[2] - cy[0]) - (cx[2] - cx[0]) * (cy[1] - cy[0])
    if abs(area) < 1e-3:
        return
    inside, w = np.ones((b1 - b0 + 1, a1 - a0 + 1), bool), []
    for i in range(3):
        j, k = (i + 1) % 3, (i + 2) % 3
        e = ((cx[k] - cx[j]) * (Y - cy[j]) - (cy[k] - cy[j]) * (X - cx[j])) / area
        reach = pad * math.hypot(cx[k] - cx[j], cy[k] - cy[j]) / abs(area)
        inside &= e >= -reach
        w.append(e)
    zz = w[0] * z[0] + w[1] * z[1] + w[2] * z[2]
    # the slope across a cell
    gx = ((z[1] - z[0]) * (cy[2] - cy[0]) - (z[2] - z[0]) * (cy[1] - cy[0])) / area
    gy = ((z[2] - z[0]) * (cx[1] - cx[0]) - (z[1] - z[0]) * (cx[2] - cx[0])) / area
    s = 0.5 * (abs(gx) + abs(gy))
    q = slice(b0, b1 + 1), slice(a0, a1 + 1)
    lo[q] = np.where(inside, np.minimum(lo[q], np.clip(zz - s, z.min(), z.max())), lo[q])
    hi[q] = np.where(inside, np.maximum(hi[q], np.clip(zz + s, z.min(), z.max())), hi[q])


def raster(world, quads):
    """(row, column, lowest, highest) windows of a solid."""
    cx, cy = cells(world[:, 0], world[:, 1])
    ox, oy = int(math.floor(cx.min())) - 1, int(math.floor(cy.min())) - 1
    ex, ey = int(math.ceil(cx.max())) + 2, int(math.ceil(cy.max())) + 2
    lo, hi = np.full((ey - oy, ex - ox), np.inf), np.full((ey - oy, ex - ox), -np.inf)
    for a, b, c, d in quads:
        for t in ((a, b, c), (a, c, d)):
            raster_tri(world[list(t)], lo, hi, ox, oy)
        for p, q in ((a, b), (b, c), (c, d)):                       # steep faces have no plan: their edges
            m = int(np.linalg.norm(world[q] - world[p]) / 0.004) + 2
            pts = world[p] + (world[q] - world[p]) * np.linspace(0, 1, m)[:, None]
            u, v = cells(pts[:, 0], pts[:, 1])
            for i, j in ((np.floor(u), np.floor(v)), (np.floor(u) + 1, np.floor(v)),
                         (np.floor(u), np.floor(v) + 1), (np.floor(u) + 1, np.floor(v) + 1)):
                i, j = (i - ox).astype(int), (j - oy).astype(int)
                np.minimum.at(lo, (j, i), pts[:, 2])
                np.maximum.at(hi, (j, i), pts[:, 2])
    return oy, ox, lo, hi


# ==================================================================== the mound
class Field:
    """A closed mound: heights on a grid of (nx + 1) x (ny + 1) corners, its
    front edge ragged."""

    def __init__(self, nx, ny, seed, jitter=0.3):
        rs = np.random.RandomState(seed)
        self.nx, self.ny = nx, ny
        g = 0.02                                # clear of blocks that stand a little inward
        u = np.linspace(0, 1, nx + 1)
        xs, toe = X0 + g + (X1 - X0 - 2 * g) * u, toe_line(X0 + (X1 - X0) * u)
        P = np.zeros((ny + 1, nx + 1, 3))
        for j in range(ny + 1):
            v = (j / ny) ** 0.92
            P[j, :, 0] = xs
            P[j, :, 1] = toe + (Y1 - g - toe) * v
        jx, jy = rs.uniform(-jitter, jitter, (2, ny + 1, nx + 1))
        jx[:, [0, -1]] = 0
        jy[[0, -1], :] = 0
        jy[:, [0, -1]] = 0
        P[..., 0] += jx * (X1 - X0) / nx
        P[..., 1] += jy * (Y1 - 0.8) / ny
        self.P = P

    def triangles(self):
        out, n = [], self.nx + 1
        for j in range(self.ny):
            for i in range(self.nx):
                a, b, c, d = j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i
                out += [(a, b, c), (a, c, d)] if (i + j) % 2 else [(a, b, d), (b, c, d)]
        return out

    def heights(self):
        lo, hi = np.full((NY, NX), np.inf), np.full((NY, NX), -np.inf)
        P = self.P.reshape(-1, 3)
        for t in self.triangles():
            raster_tri(P[list(t)], lo, hi, 0, 0)
        return hi

    def sample(self, H, least=0.02):
        """Corner heights read from a height map."""
        for q in self.P.reshape(-1, 3):
            u, v = cells(q[0], q[1])
            i, j = min(max(int(round(u)), 0), NX - 1), min(max(int(round(v)), 0), NY - 1)
            q[2] = max(H[j, i], least)
        self.P[0, :, 2] = least

    def lower_under(self, ceiling, least=0.02, rounds=200):
        """Bring corners down until the mound is under *ceiling* everywhere;
        False when it cannot be."""
        P = self.P.reshape(-1, 3)
        tris = self.triangles()
        for _ in range(rounds):
            worst = 0.0
            for t in tris:
                p = P[list(t)]
                u, v = cells(p[:, 0], p[:, 1])
                ox, oy = max(int(u.min()) - 1, 0), max(int(v.min()) - 1, 0)
                ex, ey = min(int(u.max()) + 3, NX), min(int(v.max()) + 3, NY)
                lo, hi = np.full((ey - oy, ex - ox), np.inf), np.full((ey - oy, ex - ox), -np.inf)
                raster_tri(p, lo, hi, ox, oy)
                over = float(np.max(hi - ceiling[oy:ey, ox:ex]))
                if over > 0:
                    worst = max(worst, over)
                    P[list(t), 2] = np.maximum(P[list(t), 2] - 0.7 * over - 0.001, least)
            if worst <= 0:
                return True
        return False


def toe_line(x):
    return 0.72 + 0.16 * np.sin(2.1 * x + 0.4) + 0.10 * np.sin(5.3 * x) - 0.22 * np.exp(-((x - 3.4) / 1.1) ** 2)


def mound(seed=5):
    """The heap under the loose pieces: steep, uneven, highest off the middle."""
    f = Field(11, 9, seed)
    rs = np.random.RandomState(seed + 1)
    x, y = f.P[..., 0], f.P[..., 1]
    t = np.clip((y - toe_line(x)) / 3.0, 0.0, 1.0)
    u = (x - X0) / (X1 - X0)
    z = 1.42 * t ** 0.85 * (1.0 - 0.55 * np.abs(u - 0.42) ** 1.5) * (1.0 - 0.10 * np.clip((y - 4.4) / 1.2, 0, 1))
    z += rs.uniform(-0.13, 0.13, z.shape) * np.minimum(1.0, 3 * t)
    f.P[..., 2] = np.maximum(z, 0.02)
    f.P[0, :, 2] = 0.02
    return f


# ================================================================== the pieces
PLATES = ("rust_a", "rust_b", "orange", "dark", "grey_a", "grey_b", "bright", "ochre", "blue")
STRIPS = ("s_rust", "s_orange", "s_dark", "s_grey", "s_bright", "s_ochre", "s_primer", "s_rust_b")
PLATE_W = (0.26, 0.13, 0.16, 0.10, 0.12, 0.09, 0.07, 0.035, 0.035)
STRIP_W = (0.28, 0.20, 0.17, 0.16, 0.05, 0.04, 0.10, 0.10)
PLATE_MAX, STRIP_MAX = (1.60, 1.10), 3.0        # what a picture covers, in metres


def catalogue(seed=11):
    """What is thrown on, the heavy pieces among the plates."""
    rs = np.random.RandomState(seed)
    out = []

    def plate(ln, wd, folds, t=0.012, skew=0.0):
        k = PLATES[rs.choice(len(PLATES), p=np.array(PLATE_W) / sum(PLATE_W))]
        off = (rs.uniform(0, max(PLATE_MAX[0] - ln - skew, 0)), rs.uniform(0, max(PLATE_MAX[1] - wd - t, 0)))
        out.append(Piece("plate", bent(wd, folds, t), ln, k, off, skew))

    def section(kind, outline, ln, pic=None):
        k = pic or STRIPS[rs.choice(len(STRIPS), p=np.array(STRIP_W) / sum(STRIP_W))]
        out.append(Piece(kind, outline, ln, k, (rs.uniform(0, STRIP_MAX - ln), 0.0)))
    for i in range(190):
        r = rs.rand()
        big = 1.0 - 0.35 * i / 190
        if r < 0.24:
            plate(rs.uniform(0.7, 1.5) * big, rs.uniform(0.45, 1.0) * big, [], skew=rs.choice([0.0, 0.0, 0.12, -0.12]))
        elif r < 0.42:
            plate(rs.uniform(0.6, 1.3) * big, rs.uniform(0.5, 1.0) * big,
                  [(rs.uniform(0.3, 0.7), rs.choice([-1, 1]) * rs.uniform(18, 75))])
        elif r < 0.52:                          # curled
            k = rs.uniform(14, 30) * rs.choice([-1, 1])
            plate(rs.uniform(0.6, 1.1) * big, rs.uniform(0.7, 1.05) * big, [(0.25, k), (0.5, k), (0.75, k)])
        elif r < 0.66:
            section("angle", angle(rs.uniform(0.07, 0.13), 0.012), rs.uniform(0.9, 2.6))
        elif r < 0.75:
            section("channel", channel(rs.uniform(0.10, 0.18), rs.uniform(0.05, 0.08), 0.012), rs.uniform(0.8, 2.3))
        elif r < 0.81:
            section("beam", beam(rs.uniform(0.12, 0.18), rs.uniform(0.18, 0.26), 0.016), rs.uniform(0.7, 1.9))
        elif r < 0.90:
            section("pipe", ring(rs.uniform(0.035, 0.12), 8), rs.uniform(0.6, 2.3))
        elif r < 0.96:
            section("bar", ring(rs.uniform(0.015, 0.03), 4), rs.uniform(1.0, 2.8))
        else:
            section("block", [(0, 0), (0.22, 0), (0.22, 0.14), (0, 0.14)], rs.uniform(0.2, 0.4))
    return out


def turn(yaw, normal):
    """Axes of a piece lying on a slope: its length level-ish at *yaw*."""
    n = normal / np.linalg.norm(normal)
    a = np.array((math.cos(yaw), math.sin(yaw), 0.0))
    a -= n * float(a @ n)
    a /= np.linalg.norm(a)
    return np.column_stack([a, np.cross(n, a), n])


@functools.lru_cache(maxsize=1)
def pile(seed=29, tries=12):
    """(mound, pieces as they lie, the whole heap's height map, the index of
    the piece on top in each cell or -1)."""
    rs = np.random.RandomState(seed)
    base = mound()
    H = np.maximum(base.heights(), 0.006)
    own = np.full((NY, NX), -1, np.int16)
    count = np.zeros((NY, NX), np.float32)
    lying = []
    k = np.ones(31) / 31.0

    def smooth(a):
        a = np.apply_along_axis(lambda r: np.convolve(np.pad(r, 15, "edge"), k, "valid"), 1, a)
        return np.apply_along_axis(lambda r: np.convolve(np.pad(r, 15, "edge"), k, "valid"), 0, a)
    for n, q in enumerate(catalogue()):
        if n % 6 == 0:
            S = smooth(H)
            gy, gx = np.gradient(S, CELL)
        best, left = None, tries
        for _ in range(8 * tries):
            if not left:
                break
            spots = [(rs.uniform(X0 + 0.2, X1 - 0.2), Y0 + 0.25 + (Y1 - Y0 - 0.45) * rs.rand() ** 0.85) for _ in range(5)]
            ij = [(int((y - Y0) / CELL), int((x - X0) / CELL)) for x, y in spots]
            w = [count[j, i] + rs.uniform(0, 0.5) for j, i in ij]
            (x, y), (j, i) = spots[int(np.argmin(w))], ij[int(np.argmin(w))]
            tilt = rs.normal(0, 0.16, 2)
            R = turn(rs.uniform(0, 2 * math.pi), np.array((-gx[j, i] + tilt[0], -gy[j, i] + tilt[1], 1.0)))
            if q.kind == "plate" and rs.rand() < 0.5:
                R = R @ np.diag((1.0, -1.0, -1.0))
            W = q.local @ R.T + np.array((x, y, 0.0))
            if W[:, 0].min() < X0 + MARGIN or W[:, 0].max() > X1 - MARGIN or W[:, 1].min() < Y0 + MARGIN or \
                    W[:, 1].max() > Y1 - MARGIN:
                continue
            oy, ox, lo, hi = raster(W, q.quads())
            a, b = slice(oy, oy + lo.shape[0]), slice(ox, ox + lo.shape[1])
            if oy < 0 or ox < 0 or a.stop > NY or b.stop > NX:
                continue
            hit = np.isfinite(lo)
            gap = np.where(hit, lo - H[a, b], np.inf)
            dz = CLEAR - float(gap.min())
            if W[:, 2].max() + dz > TOP:
                continue
            left -= 1
            score = float(np.mean(gap[hit]) + dz)
            if best is None or score < best[0]:
                best = (score, W + np.array((0, 0, dz)), a, b, hit, hi + dz, lo + dz)
        if best is None or best[0] > 0.26:
            continue
        _s, q.world, a, b, hit, hi, lo = best
        q.a, q.b, q.hit, q.lo, q.hi = a, b, hit, lo, hi
        q.index = len(lying)
        lying.append(q)
        H[a, b] = np.where(hit, np.maximum(H[a, b], hi), H[a, b])
        own[a, b] = np.where(hit, q.index, own[a, b])
        count[a, b] += hit
    for q in lying:                             # how much of it shows from above
        q.seen = int(np.count_nonzero(own == q.index))
    return base, lying, H, own


def tier(keep, nx, ny, seed):
    """A far tier: the *keep* pieces that show most, and a coarser mound
    through the tops of the rest, under all of those."""
    base, lying, _H, _own = pile()
    order = sorted(lying, key=lambda q: -(q.seen * CELL * CELL + 0.25 * q.size() * (q.seen > 400)))
    kept = order[:keep]
    names = {q.index for q in kept}
    H = np.maximum(base.heights(), 0.02)
    for q in lying:
        if q.index not in names:
            H[q.a, q.b] = np.where(q.hit, np.maximum(H[q.a, q.b], q.hi), H[q.a, q.b])
    f = Field(nx, ny, seed, 0.18)
    f.P[..., 2] = 0.0
    under = np.isfinite(f.heights())            # the mound's own plan
    while True:
        ceiling = np.full((NY, NX), np.inf)
        for q in kept:
            ceiling[q.a, q.b] = np.where(q.hit, np.minimum(ceiling[q.a, q.b], q.lo - CLEAR), ceiling[q.a, q.b])
        # too low over the mound's edge to have any of it underneath
        low = [q for q in kept if float(np.min(np.where(q.hit & under[q.a, q.b], q.lo, np.inf))) < 0.026]
        if not low:
            break
        kept = [q for q in kept if q not in low]
    f.sample(H)
    if not f.lower_under(ceiling):
        raise ValueError("the mound of %d x %d does not go under its pieces" % (nx, ny))
    return f, kept


if __name__ == "__main__":
    import time
    t0 = time.time()
    b_, l_, H_, o_ = pile()
    print(len(l_), "pieces", sum(q.tris() for q in l_), "triangles", "top %.2f" % H_.max(),
          "bare %.2f" % float(np.mean(o_ < 0)), "%.1f s" % (time.time() - t0))
    for a_ in ((72, 15, 13, 3), (22, 9, 8, 4), (0, 7, 5, 5)):
        f_, k_ = tier(*a_)
        print(a_, len(k_), "pieces", sum(q.tris() for q in k_), "%.1f s" % (time.time() - t0))
