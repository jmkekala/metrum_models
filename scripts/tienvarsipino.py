# SPDX-License-Identifier: GPL-3.0-or-later

"""Roadside log stacks: softwood saw logs lying front to rear on two long
bearer logs, with no posts, so both ends slope as loose round logs settle.
The logs, the atlas, the four tiers, the layout checks and the facts of the
full stack and of the same stack nearly used up; an asset names its size.

    # facade_atlas.py
    import tienvarsipino
    STACK = tienvarsipino.Stack("tienvarsipino_tukki_taysi", "full")
    if __name__ == "__main__":
        STACK.run(HERE)                 # python3 facade_atlas.py export

    # build.py, inside Blender
    K = tienvarsipino.Kit(facade_atlas.STACK, HERE)
    BUILD, build_all, facts = K.asset, K.build_all, K.facts

Build frame: x along the stack, the front (the road) toward -y, the plan's
centre at the origin. Both sizes have the plan bounds 6.30 x 5.10 m on every
tier, the same bearers and the same atlas, so one can replace the other in
place.

The logs. settle() drops them one by one, each into the lowest free notch
between two others inside a sloping envelope, so every log rests on two. The
low stack is the full one with logs taken off from above: a log stays only
where it is under the low stack's top and both logs it rests on stay. So every
log of the low stack is the full one's, in its place and with its own ends.
The rear is the same logs' other ends: butt for top, so other radii, laid
again (rear()), and painted with other rings and cracks.

outline() rolls a ball over the stack from foot to foot: the logs it touches,
in order, are the open ones, which the mesh models.

Construction. Disjoint closed solids in one mesh; nothing is unioned and
nothing touches, checked by roof_safety.clashes() on every tier.

    bearers   two logs along x (LOD0, LOD1 six- and five-sided, LOD2 square;
              LOD3 has their outline as the core's foot)
    logs      LOD0: every open log, six-sided, its ends a little uneven
    core      LOD0: under the open logs, front and rear painted with the ends;
              from LOD1 its edge is the stack's outline, two points a log,
              then thinned to the corners that carry most area (thin())
    ends      LOD0, LOD1: a few ends standing out of the front and the rear

Under the logs, between the bearers, the gap is real down to LOD2: the front
bearer lies 0.35 m behind the log ends and closes the view under them.

The sheet: FRONT and REAR, the full stack's faces at 64 px/m, of which the low
stack shows the lower part; SKIN, each stack's open logs from outside, unrolled
from foot to foot along u, for the tiers from LOD1; BARK, twelve logs' bark for
the single logs, 5.1 m along u and once round in v; flat patches.

Importing needs numpy alone; Kit runs inside Blender. The wood is painted by
scripts/roundwood.py, the atlas rasterised by scripts/atlas.py.
"""

import functools
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import atlas  # noqa: E402
import roundwood as RW  # noqa: E402
import weathering  # noqa: E402

ATLAS = 1024
PPM = 64.0
PAD = 3
VARIANT = "spruce_pine"

# ---------------------------------------------------------------- the stack
LX, LY = 6.30, 5.10                     # the plan bounds, on every tier
BEAR = 0.20                             # a bearer's height
BEAR_Y = 2.10                           # and its distance from the middle
Z_LOG = BEAR + 0.006                    # the lowest logs' underside
TOE = 2.98                              # the lowest row's half width
SLOPE = math.radians(56.0)              # the ends' lean, logs in steps along it
RADII = (0.092, 0.157)                  # a log at its front end, metres
TAPER = 0.007                           # half of what its rear end differs by
SPACE = 1.065                           # room between two logs' axes over their radii
POLY = 1.045                            # a modelled log's corners over its radius
SEED = 12
TOPS = {"full": lambda x: 2.92 - 0.10 * x * x / 1.7 + 0.05 * np.sin(2.6 * x + 0.7),
        "low": lambda x: 1.00 + 0.12 * np.sin(2.3 * x + 0.9) + 0.07 * np.sin(5.1 * x)}
ENDS = {"full": 3, "low": 2}            # ends standing out of a face
THIN = {"full": {2: 30, 3: 14}, "low": {2: 22, 3: 12}}     # points on the outline
FACE = {0: 2.42, 1: 2.50, 2: LY / 2.0, 3: LY / 2.0}

# ---------------------------------------------------------------- materials
WOOD = RW.Wood(0)
SURFACE = WOOD.surface()
FIXED = WOOD.colours()
GRADE = {"end": (216, 182, 132), "heart": (190, 143, 98), "bast": (160, 130, 97),
         "orange": (136, 101, 75), "bark": (107, 92, 78)}
STRIPS = 12                             # even: spruce, odd: pine
BARK_L = 5.1


# ================================================================= the logs
def settle():
    """The full stack's logs: front (x, z, r) rows, and which two each rests
    on (-1, -1 on the bearers), in the order they were laid."""
    rs = np.random.RandomState(SEED)

    def draw():
        return RADII[0] + (RADII[1] - RADII[0]) * rs.rand()
    logs, under = [], []
    row = []
    while 2.0 * SPACE * (sum(row) + RADII[0]) < 2.0 * TOE:
        row.append(draw())
    f = 2.0 * TOE / (2.0 * SPACE * sum(row))
    x = -TOE
    for r in row:
        r *= f
        logs.append((x + SPACE * r, Z_LOG + POLY * r, r))
        under.append((-1, -1))
        x += 2.0 * SPACE * r
    top = TOPS["full"]
    misses = 0
    while misses < 25:
        r = draw() if misses < 12 else RADII[0] + 0.02 * rs.rand()
        L = np.array(logs)
        n = len(L)
        i, j = np.triu_indices(n, 1)
        a, b = L[i], L[j]
        d = np.hypot(b[:, 0] - a[:, 0], b[:, 1] - a[:, 1])
        A, C = SPACE * (a[:, 2] + r) + 1e-4, SPACE * (b[:, 2] + r) + 1e-4
        near = d < A + C
        i, j, a, b, d, A, C = (q[near] for q in (i, j, a, b, d, A, C))
        t = (A * A - C * C + d * d) / (2.0 * d)
        h = np.sqrt(np.maximum(A * A - t * t, 0.0))
        dx, dz = (b[:, 0] - a[:, 0]) / d, (b[:, 1] - a[:, 1]) / d
        s = np.where(dx >= 0.0, 1.0, -1.0)
        px, pz = a[:, 0] + dx * t - s * dz * h, a[:, 1] + dz * t + s * dx * h
        lo, hi = np.minimum(a[:, 0], b[:, 0]), np.maximum(a[:, 0], b[:, 0])
        # not on a slope steeper than a round log stays on
        ok = (px > lo + 0.30 * r) & (px < hi - 0.30 * r)
        edge = TOE - (pz - Z_LOG) / math.tan(SLOPE) + 0.05 * np.sin(4.1 * pz + 2.0 * np.sign(px))
        ok &= (np.abs(px) + 0.6 * r < edge) & (pz + r < top(px))
        for k in np.flatnonzero(ok):
            if np.any(np.hypot(L[:, 0] - px[k], L[:, 1] - pz[k])
                      < SPACE * (L[:, 2] + r) - 1e-6):
                ok[k] = False
        if not ok.any():
            misses += 1
            continue
        misses = 0
        q = np.flatnonzero(ok)
        k = q[np.argmin(pz[q] + 0.05 * rs.rand(len(q)))]
        logs.append((float(px[k]), float(pz[k]), r))
        under.append((int(i[k]), int(j[k])))
    return np.array(logs), under


def rear(front, under):
    """The same logs at the rear, laid in the same order on the same two each,
    but with other radii, as butts and tops lie mixed; then pushed apart where
    that leaves two overlapping. The rows, so the ends' slopes, shift a
    little."""
    rs = np.random.RandomState(SEED + 1)
    butt = rs.rand(len(front)) < 0.5            # the butt is at the front
    R = front[:, 2] - np.where(butt, 2.0, -2.0) * TAPER * rs.uniform(0.4, 1.0, len(front))
    R = np.maximum(R, 0.080)
    P = front[:, :2].copy()
    low = [k for k, u in enumerate(under) if u[0] < 0]
    x = -SPACE * float(np.sum(R[low]))
    for k in low:
        P[k] = (x + SPACE * R[k], Z_LOG + POLY * R[k])
        x += 2.0 * SPACE * R[k]
    for k, (i, j) in enumerate(under):
        if i < 0:
            continue
        if P[i][0] > P[j][0]:
            i, j = j, i
        A, C = SPACE * (R[i] + R[k]) + 1e-4, SPACE * (R[j] + R[k]) + 1e-4
        (dx, dz) = P[j] - P[i]
        d = min(math.hypot(dx, dz), A + C - 1e-6)
        dx, dz = (P[j] - P[i]) / math.hypot(dx, dz)
        t = (A * A - C * C + d * d) / (2.0 * d)
        h = math.sqrt(max(A * A - t * t, 0.0))
        P[k] = (P[i][0] + dx * t - dz * h, P[i][1] + dz * t + dx * h)
    # clear at the rear, and on the way there: two straight logs that turn
    # about each other come nearest between their ends
    i, j = np.triu_indices(len(P), 1)
    D, S0 = front[j, :2] - front[i, :2], front[i, 2] + front[j, 2]
    for _ in range(4000):
        clear = True
        for t, room in ((1.0, SPACE), (0.75, POLY + 0.008), (0.5, POLY + 0.008),
                        (0.25, POLY + 0.008)):
            d = (1.0 - t) * D + t * (P[j] - P[i])
            ln = np.hypot(d[:, 0], d[:, 1])
            over = room * ((1.0 - t) * S0 + t * (R[i] + R[j])) - ln
            hit = over > 1e-5
            if hit.any():
                clear = False
                push = 0.5 * d[hit] / ln[hit][:, None] * over[hit][:, None]
                np.add.at(P, i[hit], -push)
                np.add.at(P, j[hit], push)
        P[:, 1] = np.maximum(P[:, 1], Z_LOG + POLY * R)
        if clear:
            break
    else:
        raise ValueError("the rear does not come clear")
    return np.concatenate([P, R[:, None]], 1), butt


def outline(logs, ball=0.07):
    """The open logs from the left foot to the right one, as (index, from, to):
    the arc of each that a ball rolled over the stack can touch, as angles
    from the crown, clockwise."""
    low = np.flatnonzero(logs[:, 1] < Z_LOG + POLY * logs[:, 2] + 1e-6)
    k, last = low[np.argmin(logs[low, 0])], low[np.argmax(logs[low, 0])]
    at, out = -0.55 * math.pi, []
    while True:
        x, z, r = logs[k]
        if k == last:
            out.append((int(k), at, 0.55 * math.pi))
            return out
        A, C = r + ball, logs[:, 2] + ball
        dx, dz = logs[:, 0] - x, logs[:, 1] - z
        d = np.hypot(dx, dz)
        best = None
        for j in np.flatnonzero((d > 0.0) & (d < A + C)):
            t = (A * A - C[j] ** 2 + d[j] ** 2) / (2.0 * d[j])
            turn = math.atan2(dx[j], dz[j]) - math.acos(max(-1.0, min(1.0, t / A)))
            step = (turn - at) % (2.0 * math.pi)
            if step < 2.0 * math.pi - 1e-6 and (best is None or step < best[0]):
                best = (step, int(j), turn)
        step, j, _turn = best
        out.append((int(k), at, at + step))
        cx, cz = x + A * math.sin(at + step), z + A * math.cos(at + step)
        k, at = j, math.atan2(cx - logs[j, 0], cz - logs[j, 1])
        if len(out) > len(logs):
            raise ValueError("the outline does not reach the right foot")


def thin(lines, n, slope=2.5):
    """Which *n* points of the outline to keep, for the front and the rear at
    once: drop the one that spans the least area, again and again. An area on
    the sloping ends counts *slope* times, so that their steps outlast the
    top's."""
    keep = list(range(len(lines[0])))
    while len(keep) > n:
        def area(m):
            a, b, c = keep[m - 1], keep[m], keep[m + 1]
            top = max(q[1] for q in lines[0])
            w = slope if lines[0][b][1] < 0.85 * top and abs(lines[0][b][0]) > 0.9 else 1.0
            return w * sum(abs((L[b][0] - L[a][0]) * (L[c][1] - L[a][1])
                               - (L[c][0] - L[a][0]) * (L[b][1] - L[a][1])) for L in lines)
        keep.pop(min(range(1, len(keep) - 1), key=area))
    return keep


@functools.lru_cache(maxsize=None)
def family():
    """The full stack's logs front and rear, the butts, and each size's log
    indices and open logs."""
    front, under = settle()
    back, butt = rear(front, under)
    have = set()
    for k, (x, z, r) in enumerate(front):
        if z + r < TOPS["low"](x) and all(u < 0 or u in have for u in under[k]):
            have.add(k)
    sizes = {}
    for size, ids in (("full", list(range(len(front)))), ("low", sorted(have))):
        sizes[size] = (ids, [(ids[k], a, b) for k, a, b in outline(front[ids])])
    return (front, back), butt, sizes


def _u(*k):
    return float(atlas.hash_unit(SEED, *k))


def strip_of(k):
    """The bark strip log *k* wears: even strips are spruce, odd ones pine."""
    return 2 * int(_u(k, 1) * STRIPS / 2) + (1 if _u(k, 2) < 0.42 else 0)


def end_seed(k, e):
    """A seed for roundwood's painter whose end suits log *k*: heartwood on
    pine alone, and hardly a grey one, as the wood is fresh."""
    pine, grey = strip_of(k) % 2 == 1, _u(k, 3 + e) < 0.05
    for s in range(1000 * k + 500 * e, 1000 * k + 500 * e + 500):
        if ((float(atlas.hash_unit(s, 7)) < 0.50) == pine
                and (float(atlas.hash_unit(s, 3)) < 0.22) == grey):
            return s
    raise ValueError("no seed for log %d" % k)


class Stack:
    """One size of the stack ("full" or "low"): its logs, and its texture
    generator."""

    def __init__(self, name, size):
        self.name, self.size = name, size
        self.logs, self.butt, sizes = family()
        self.ids, self.open = sizes[size]
        self.along = self._along(self.open)
        self.proud = tuple(self._proud(e) for e in (0, 1))

    def _along(self, line):
        """Where each open log's crown lies along the unrolled skin, metres."""
        F, B = self.logs
        s = [F[line[0][0]][2] * 1.2]
        for (a, _p, _q), (b, _r, _t) in zip(line, line[1:]):
            s.append(s[-1] + 0.5 * sum(math.hypot(L[b][0] - L[a][0], L[b][1] - L[a][1])
                                       for L in (F, B)))
        return s

    def skin_length(self):
        return self.along[-1] + 1.2 * self.logs[0][self.open[-1][0]][2]

    def _proud(self, e):
        """Inner logs whose end stands out of face *e*: (log, out of the plan's
        middle), the first at the plan's edge."""
        L = self.logs[e]
        edge = {k for k, _a, _b in self.open}
        inner = sorted((k for k in self.ids if k not in edge), key=lambda k: _u(k, 20 + e))
        out = []
        for k in inner:
            if len(out) == ENDS[self.size]:
                break
            if all(math.hypot(*(L[k][:2] - L[q][:2])) > 0.6 for q, _y in out):
                out.append((k, LY / 2.0 - (0.055 * _u(k, 30 + e) if out else 0.0)))
        return out

    def problems(self):
        bad = []
        for e, name in enumerate(("front", "rear")):
            L = self.logs[e][self.ids]
            i, j = np.triu_indices(len(L), 1)
            gap = np.hypot(L[i, 0] - L[j, 0], L[i, 1] - L[j, 1]) - POLY * (L[i, 2] + L[j, 2])
            if gap.min() < 0.0005:
                bad.append("two logs meet at the %s, by %.4f m" % (name, gap.min()))
            if np.max(np.abs(L[:, 0]) + POLY * L[:, 2]) > LX / 2.0 - 0.02:
                bad.append("a log leaves the plan at the %s" % name)
            if np.max(L[:, 1] + POLY * L[:, 2]) > 3.0:
                bad.append("the stack is over 3 m at the %s" % name)
        return bad

    def run(self, here):
        """A facade_atlas.py's command line: `export` bakes the textures,
        nothing checks the layout."""
        if sys.argv[1:] == ["export"]:
            for p in export(self, os.path.join(here, "export")):
                print(p)
            return
        regions()
        L = np.concatenate([q[self.ids] for q in self.logs])
        print("%s: %d logs, %d open, thickness %.2f-%.2f m, top %.2f m, layout problems: %s"
              % (self.name, len(self.ids), len(self.open), 2 * L[:, 2].min(), 2 * L[:, 2].max(),
                 np.max(L[:, 1] + L[:, 2]), self.problems() or "none"))


# ================================================================ the sheet
FW, FH = 6.36, 3.10
PATCH_NAMES = ("dark", "bark", "end")


@functools.lru_cache(maxsize=None)
def regions():
    """name -> (x, y, w, h) in pixels; the same sheet for both sizes."""
    R = {"front": (6, 6, FW * PPM, FH * PPM), "rear": (424, 6, FW * PPM, FH * PPM)}
    h = LY * PPM
    y = 214
    for size in ("full", "low"):
        w = Stack("", size).skin_length() * PPM
        R["skin_" + size] = (6, y, w, h)
        y += h + 10
    x0 = R["skin_low"][2] + 18
    ys = R["skin_low"][1]
    for i in range(STRIPS):
        R["bark%d" % i] = ((x0, ys + 56 * i, BARK_L * PPM, 48) if i < 6 else
                           (6 + 338 * ((i - 6) % 3), y + 56 * ((i - 6) // 3), BARK_L * PPM, 48))
    for i, n in enumerate(PATCH_NAMES):
        R["patch_" + n] = (850 + 30 * i, 12, 20, 20)
    bad = atlas.region_problems(R, ATLAS)
    if bad:
        raise ValueError("atlas layout: " + "; ".join(bad))
    return R


def paint_face(c, e):
    x, y, w, h = regions()[("front", "rear")[e]]
    clip = (x - PAD, x + w + PAD, y - PAD, y + h + PAD)
    c.paint(*clip, WOOD.id["gap"], 1.0, 0.45, height=-0.04)
    logs, _butt, sizes = family()
    edge = {k for _ids, line in sizes.values() for k, _a, _b in line}
    for k, (lx, lz, r) in enumerate(logs[e]):
        s = (-lx if e else lx) + FW / 2.0
        sunk = 0.0 if k in edge or _u(k, 40 + e) > 0.35 else 0.15 + 1.2 * _u(k, 40 + e)
        # inner ends fill the room the open ones need for their polygons
        WOOD.end(c, x + s * PPM, y + lz * PPM, r * (0.985 if k in edge else 1.045), PPM,
                 end_seed(k, e), clip, sunk)
    # the foot, which LOD3 shows: the bearer in the logs' shade
    c.paint(x - PAD, x + w + PAD, y - PAD, y + Z_LOG * PPM, WOOD.id["gap"], 0.9, 0.4, -0.05)
    c.paint(x - PAD, x + w + PAD, y + 1.0, y + 0.8 * BEAR * PPM, WOOD.id["bark"], 0.45, 0.4, -0.05)
    sy, sx, Y, _X = c.field(x - PAD, x + w + PAD, y, y + h + PAD)
    f = 1.0 - 0.16 * np.exp(-(Y - y) / PPM / 0.4)
    c.shade[sy, sx] *= f
    c.ao[sy, sx] *= f


def paint_bark(c, rect, strip, along="x", rounded=0.0):
    """One log's bark: spruce, or pine with the butt's thick grey plates
    giving way to thin orange bark toward the top."""
    seed = 700 + strip
    kw = dict(along=along, ppm=PPM, bleed=0 if rounded else PAD, rounded=rounded,
              bare=0.08 + 0.20 * _u(strip, 50))
    if strip % 2 == 0:
        WOOD.bark(c, rect, "spruce", seed, **kw)
        return
    x, y, w, h = rect
    b = kw["bleed"]
    sy, sx, Y, X = c.field(x - b, x + w + b, y - b, y + h + b)
    WOOD.bark(c, rect, "butt", seed, **kw)
    butt = [q[sy, sx].copy() for q in (c.mid, c.shade, c.ao, c.height)]
    WOOD.bark(c, rect, "pine", seed, **kw)
    t = (X - x) / w if along == "x" else (Y - y) / h
    wave = WOOD.noise(c, 210, 14.0, 5.0)[sy, sx]
    low = t + 0.10 * wave < 0.22 + 0.25 * _u(strip, 51)
    for q, old in zip((c.mid, c.shade, c.ao, c.height), butt):
        q[sy, sx] = np.where(low, old, q[sy, sx])


def paint_skin(c, size):
    x, y, w, h = regions()["skin_" + size]
    c.paint(x - PAD, x + w + PAD, y - PAD, y + h + PAD, WOOD.id["gap"], 1.0, 0.45, -0.03)
    S = Stack("", size)
    n = len(S.open)
    for m, ((k, _a, _b), s) in enumerate(zip(S.open, S.along)):
        r = 0.5 * (S.logs[0][k][2] + S.logs[1][k][2])
        lo = s - r if m else -PAD / PPM
        hi = s + r if m < n - 1 else (w + PAD) / PPM
        rect = (x + lo * PPM, y - PAD, (hi - lo) * PPM, h + 2 * PAD)
        # v runs front to rear, so a butt at the rear turns the log round
        strip = strip_of(k)
        if S.butt[k] or strip % 2 == 0:
            paint_bark(c, rect, strip, "y", r)
        else:
            paint_bark(c, rect, strip, "y", r)
            sy, sx, _Y, _X = c.field(rect[0], rect[0] + rect[2], rect[1], rect[1] + rect[3])
            for q in (c.mid, c.shade, c.ao, c.height):
                q[sy, sx] = q[sy, sx][::-1].copy()


def paint(ss=atlas.SS):
    R = regions()
    c = atlas.Canvas(ATLAS, ss, PPM)
    for e in (0, 1):
        paint_face(c, e)
    for size in ("full", "low"):
        paint_skin(c, size)
    for i in range(STRIPS):
        paint_bark(c, R["bark%d" % i], i)
    atlas.paint_patches(c, {n: R["patch_" + n] for n in PATCH_NAMES},
                        {"dark": (WOOD.id["gap"], 1.0, 0.5), "bark": (WOOD.id["bark"], 0.35, 0.5),
                         "end": (WOOD.id["end"], 0.85, 0.9)})
    c.shade *= 1.0 + 0.04 * atlas.noise(c, 3, 26.0) + 0.012 * atlas.noise(c, 4, 4.0)
    w = weathering.Weather(c, steel=())
    w.grime(0.03)
    for n in ("front", "rear"):
        x, y, rw, rh = R[n]
        w.add("D", x - PAD, x + rw + PAD, y - PAD, y + rh + PAD,
              lambda Y, X, nz: 0.06 * nz("big") * nz("blotch"), WOOD.ids)
    c.pad()
    return c


def export(stack, out_dir, ss=atlas.SS):
    """The family's albedo, ORM and normal map under *stack*'s name."""
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, stack.name)
    WOOD._noise.clear()
    c = paint(ss)
    lut = np.zeros((256, 3), np.float32)
    for role, i in WOOD.id.items():
        lut[i] = GRADE.get(role, FIXED[i])
    cav = atlas.cavity(c, radius_px=1.5, depth_m=0.02)
    rough = 0.03 * atlas.noise(c, 13, 20.0)
    return [atlas.save(atlas.orm(c, SURFACE, rough, 0.3 * cav), path + "_orm.png"),
            atlas.save(atlas.normal_map(c), path + "_normal.png"),
            atlas.save(atlas.albedo(c, lut, grime=0.10 * cav),
                       "%s_albedo_%s.png" % (path, VARIANT))]


# ================================================================= geometry
def face_uv(e):
    """The front's (0) or the rear's (1) picture, laid flat on (x, z)."""
    x, y, _w, _h = regions()[("front", "rear")[e]]
    s = -1.0 if e else 1.0
    return lambda co: (x + (s * co[0] + FW / 2.0) * PPM, y + co[2] * PPM)


def bark_uv(i, flip=False, share=1.0):
    """Bark strip *i*: (t 0..1 down the log, a 0..1 round it) -> pixels.
    *flip* starts at its top; *share* is the part of its length used."""
    x, y, w, h = regions()["bark%d" % i]
    return lambda t, a: (x + 1.0 + (1.0 - t * share if flip else t * share) * (w - 2.0), y + a * h)


class Kit:
    """The build half of a Stack, inside Blender: the four tiers, the layout
    checks, the facts, and *asset*, the asset_build.Asset that does the
    rest."""

    def __init__(self, stack, here):
        import asset_build
        import shell_build
        asset_build.check_toolchain()
        self.L, self.SB = stack, shell_build
        self.Builder = functools.partial(shell_build.Builder, ATLAS, digits=5)
        self.asset = asset_build.Asset(stack.name, here, [VARIANT], VARIANT, night_lit=False)

    def patch(self, name):
        return self.SB.uv_patch(regions()["patch_" + name])

    # ------------------------------------------------------------ bearers
    def bearers(self, level):
        out = []
        for i, y in enumerate((-BEAR_Y, BEAR_Y)):
            B, uv = self.Builder(), bark_uv(2 * i + 2)
            if level == 2:
                def side(co):
                    return uv(co[0] / LX + 0.5, 0.2 + co[2] + 0.3 * (co[1] > y))
                h = BEAR / 2.0
                self.SB.box(B, -LX / 2, LX / 2, y - h, y + h, 0.0, BEAR, side, side,
                            self.patch("dark"))
            else:
                n = 6 - level
                # flat side down; a pentagon stands lower over its axis than under it
                r = BEAR / (2.0 * math.cos(math.pi / 6)) if n == 6 else \
                    BEAR / (1.0 + math.cos(math.pi / 5))
                z = r * math.cos(math.pi / n)
                RW.log(B, (-LX / 2, y, z), (LX / 2, y, z), r, r, n, uv, self.patch("end"),
                       self.patch("end"), grow=False)
            out.append(B)
        return out

    # --------------------------------------------------------------- core
    def bed(self):
        """LOD0's core: a line under the open logs, one point a log, front and
        rear, as (x, z, along the skin)."""
        out, line = [], self.L.open
        low = [L[k][1] < Z_LOG + POLY * L[k][2] + 1e-6 for L in self.L.logs[:1]
               for k, _a, _b in line]
        i0 = low.index(False) - 1                       # the last log of the left foot
        i1 = len(low) - low[::-1].index(False)          # the first of the right one
        for L in self.L.logs:
            pts = []
            for m in range(i0, i1 + 1):
                k, a, b = line[m]
                x, z, r = L[k]
                if m in (i0, i1):
                    pts.append((x + (1.12 * r if m == i0 else -1.12 * r), Z_LOG + 0.004,
                                self.L.along[m]))
                else:
                    q = 0.5 * (a + b)
                    pts.append((x - 1.22 * r * math.sin(q), max(z - 1.22 * r * math.cos(q),
                                                                Z_LOG + 0.05), self.L.along[m]))
            out.append(pts)
        logs = [np.array([L[k] for k, _a, _b in line]) for L in self.L.logs]
        for room in (1.13, 1.11, 1.09, 1.07):    # as much as there is
            clear = self._clear(out, logs, room)
            if clear:
                return clear
        raise ValueError("the core's bed does not come clear of the open logs")

    @staticmethod
    def _clear(lines, logs, room):
        """The bed's points moved off every open log its faces come near, at
        the front, the rear and half way between, where either diagonal of a
        face may be its edge; or None."""
        P = np.array([[q[:2] for q in line] for line in lines])     # face, point, (x, z)
        n = P.shape[1]
        # each edge's two ends, as weights on the points
        edges = []
        for t in (0.0, 1.0, 0.5):
            def at(m, f, t=t):
                w = np.zeros((2, n))
                w[0, m], w[1, f] = 1.0 - t, t
                return w
            for m in range(n - 1):
                if t != 0.5:
                    edges.append((t, at(m, m), at(m + 1, m + 1)))
                else:
                    for d in (at(m + 1, m), at(m, m + 1)):
                        edges += [(t, at(m, m), d), (t, d, at(m + 1, m + 1))]
        for _ in range(400):
            hit = False
            for t, wa, wb in edges:
                a, b = (np.einsum("fm,fmc->c", w, P) for w in (wa, wb))
                C = (1.0 - t) * logs[0] + t * logs[1]
                ab = b - a
                u = np.clip((C[:, :2] - a) @ ab / max(ab @ ab, 1e-9), 0.0, 1.0)
                v = a + u[:, None] * ab - C[:, :2]
                d = np.hypot(v[:, 0], v[:, 1])
                for k in np.flatnonzero(d < room * C[:, 2] - 1e-6):
                    w = (1.0 - u[k]) * wa + u[k] * wb
                    P += (w / np.sum(w * w))[:, :, None] * (v[k] / d[k]
                                                            * (room * C[k, 2] - d[k]))
                    hit = True
            P[:, [0, -1], 1] = Z_LOG + 0.004
            P[:, 1:-1, 1] = np.maximum(P[:, 1:-1, 1], Z_LOG + 0.02)
            if not hit:
                return [[(float(x), float(z), q[2]) for (x, z), q in zip(face, line)]
                        for face, line in zip(P, lines)]
        return None

    def skyline(self, points):
        """The stack's outline, *points* over each open log's visible arc (and
        a notch between two where there are three), front and rear."""
        out = []
        for L in self.L.logs:
            line = []
            for m, ((k, a, b), s) in enumerate(zip(self.L.open, self.L.along)):
                x, z, r = L[k]
                mid, half = 0.5 * (a + b), min(0.5 * (b - a), math.radians(50.0))
                R = r * (1.10 if points == 2 else 1.02)
                for i in range(points):
                    q = mid + half * (2.0 * i / (points - 1) - 1.0)
                    line.append((x + R * math.sin(q), z + R * math.cos(q),
                                 s + 0.75 * r * (2.0 * i / (points - 1) - 1.0)))
                if points == 3 and m + 1 < len(self.L.open):
                    x2, z2, r2 = L[self.L.open[m + 1][0]]
                    f = r / (r + r2)
                    q = 0.5 * (b + self.L.open[m + 1][1])
                    line.append((x + f * (x2 - x) + 0.35 * r * math.sin(q),
                                 z + f * (z2 - z) + 0.35 * r * math.cos(q),
                                 s + f * (self.L.along[m + 1] - s)))
            out.append(line)
        return out

    def core(self, level):
        if level == 0:
            lines = self.bed()
        elif level == 1:
            lines = self.skyline(2)
        else:
            lines = self.skyline(3)
            keep = thin(lines, THIN[self.L.size][level])
            lines = [[q[i] for i in keep] for q in lines]
        rings = []
        for line in lines:
            z = max(q[1] for q in (line[0], line[-1]))
            if level < 3:
                foot = [(line[0][0], Z_LOG, line[0][2]), (line[-1][0], Z_LOG, line[-1][2])]
                if level == 0:          # the core's foot is its outer points
                    foot, z = [], None
                rings.append(foot[:1] + line + foot[1:])
            else:
                x = LX / 2.0
                rings.append([(-x, 0.0, None)] + line + [(x, 0.0, None)])
        f, B = FACE[level], self.Builder()
        dark, bark = self.patch("dark"), self.patch("bark")
        x, y, _w, h = regions()["skin_" + self.L.size]
        n = len(rings[0])
        for i in range(n):
            j = (i + 1) % n
            a, b, a2, b2 = rings[0][i], rings[0][j], rings[1][i], rings[1][j]
            quad = [(a[0], -f, a[1]), (b[0], -f, b[1]), (b2[0], f, b2[1]), (a2[0], f, a2[1])]
            if i == n - 1 or level == 0:
                uv = dark
            elif a[2] is None or b[2] is None:
                uv = bark
            else:
                uv = [(x + s * PPM, y + v * h) for s, v in
                      ((a[2], 0.0), (b[2], 0.0), (b[2], 1.0), (a[2], 1.0))]
            B.face(quad, uv)
        for e in (0, 1):
            self.SB.fill_planar(B, [[(q[0], q[1]) for q in rings[e]]],
                                lambda px, pz, py=(-f, f)[e]: (px, py, pz), face_uv(e))
        return B

    # --------------------------------------------------------------- logs
    def open_logs(self):
        out, last = [], len(self.L.open) - 1
        for m, (k, _a, _b) in enumerate(self.L.open):
            (x0, z0, r0), (x1, z1, r1) = self.L.logs[0][k], self.L.logs[1][k]
            # the outermost two set the plan's depth; a log a little askew leans its ends
            lean = [POLY * r * math.hypot(x1 - x0, z1 - z0) / LY for r in (r0, r1)]
            y = [LY / 2.0 - lean[e] - (0.0 if m in (0, last) else 0.11 * _u(k, 60 + e))
                 for e in (0, 1)]
            out.append(RW.log(self.Builder(), (x0, -y[0], z0), (x1, y[1], z1), r0 * POLY,
                              r1 * POLY, 6, bark_uv(strip_of(k), not self.L.butt[k]),
                              face_uv(0), face_uv(1), phase=_u(k, 62), grow=False))
        return out

    def proud_ends(self, level):
        out, f, dark = [], FACE[level] + 0.002, self.patch("dark")
        for e in (0, 1):
            for k, y in self.L.proud[e]:
                if y < f + 0.015:
                    continue
                x, z, r = self.L.logs[e][k]
                y0, y1 = (-y, -f) if e == 0 else (f, y)
                out.append(RW.log(self.Builder(), (x, y0, z), (x, y1, z), r * POLY, r * POLY,
                                  6 - level, bark_uv(strip_of(k), share=0.05),
                                  dark if e else face_uv(0), face_uv(1) if e else dark,
                                  phase=_u(k, 62), grow=False))
        return out

    # ----------------------------------------------------------- assembly
    def build_lod(self, level):
        import bmesh
        import roof_safety
        from asset_build import to_object
        parts = [self.core(level)]
        if level < 3:
            parts += self.bearers(level)
        if level == 0:
            parts += self.open_logs()
        if level < 2:
            parts += self.proud_ends(level)
        for B in parts:
            bmesh.ops.triangulate(B.bm, faces=B.bm.faces[:], quad_method='BEAUTY',
                                  ngon_method='BEAUTY')
            bmesh.ops.recalc_face_normals(B.bm, faces=B.bm.faces[:])
            if B.bm.calc_volume(signed=True) <= 0.0:
                raise ValueError("LOD%d has a solid that faces inward" % level)
            for f in B.bm.faces:
                f.smooth = False
                if f.calc_area() < 1e-8:
                    raise ValueError("LOD%d has a zero-area triangle" % level)
        obj = to_object(parts[0], "%s_LOD%d" % (self.L.name, level))
        obj.data.name = obj.name + "_mesh"
        roof_safety.append(obj, [(B, "solid%d" % i) for i, B in enumerate(parts[1:])], check=True)
        return obj

    def build_all(self):
        """Build every tier; the tier bookkeeping is asset_build's."""
        return self.asset.build_all(self.L.problems, self.build_lod)

    def facts(self):
        """The footprint is the outline of the logs and the bearers, which is
        the plan bounds. No door and no storey."""
        x, y = LX / 2.0, LY / 2.0
        return {"hero": False, "dwellings": 0, "footprint": [(-x, -y), (x, -y), (x, y), (-x, y)],
                "storeys": [], "doors": []}
