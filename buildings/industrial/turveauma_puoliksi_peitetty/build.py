# SPDX-License-Identifier: GPL-3.0-or-later

"""Deterministic rebuild of turveauma_puoliksi_peitetty, all four LOD tiers.

    blender --background source.blend --python build.py

builds, exports, renders preview.png, and writes the facts sidecar; `-- facts`
after it writes the sidecar alone. Bake the textures first (python3
peat_atlas.py export): the UVs index into the atlas, and the renders read it.

A peat works' stockpile, the left two thirds under black sheet that is held
down with wet peat, the right end dug by a loader. Its form is one height
field, auma_shape.py; its layout and pictures are peat_atlas.py's.

Construction. The pile is one closed solid: a triangulated surface over the
foot's outline and a flat bottom on the ground. The lines that carry its look
are edges on every tier (the foot, the cut's rim and the foot of its face, the
borders of each run of bare sheet); between them each tier adds the points
where it is farthest from the height field, until its share of triangles is
spent. Corner normals come from the height field too, so the tiers are lit
alike. Lumps and splinters on the ground are closed solids of their own.
"""

import importlib
import math
import os
import sys

import bmesh
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.geometry import delaunay_2d_cdt
from mathutils.kdtree import KDTree

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import auma_shape as A  # noqa: E402
import peat_atlas as L  # noqa: E402  (layout constants shared with the atlas)
importlib.reload(A)       # an interactive session must not keep a stale form or layout
importlib.reload(L)

sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "scripts"))
import asset_build  # noqa: E402
import mill_build as MB  # noqa: E402
import shell_build as SB  # noqa: E402

asset_build.check_toolchain()
BUILD = asset_build.Asset(L.ASSET, HERE, L.VARIANTS, L.DEFAULT_VARIANT, night_lit=False)

SURFACE_TRIS = (5200, 1900, 760, 410)           # the pile's upper side, a tier
FOOT_POINTS = (130, 72, 40, 26)
RIBBON_STEP = (1.0, 1.8, 3.4, 5.6)              # metres between a run's borders' points
CUT_STEP = (0.5, 0.9, 1.4, 1.6)
SPACING = (0.28, 0.42, 0.7, 1.1)                # no added point nearer another
(SX, TX), (SY, TY), SZ = A.FIT


def fitted(x, y, z=0.0):
    return (SX * x + TX, SY * y + TY, SZ * z)


# ================================================================= the outline
def outline(n):
    """*n* of the foot's points, those a straight line would miss most, the
    four extremes among them on every tier."""
    F = A.FOOT
    keep = sorted({int(F[:, 0].argmin()), int(F[:, 0].argmax()), int(F[:, 1].argmin()), int(F[:, 1].argmax())})
    while len(keep) < n:
        worst = (0.0, None)
        for a, b in zip(keep, keep[1:] + [keep[0] + len(F)]):
            idx = np.arange(a + 1, b) % len(F)
            if len(idx) == 0:
                continue
            p, d = F[a], F[b % len(F)] - F[a]
            ll = max(float(np.hypot(*d)), 1e-9)
            q = F[idx] - p
            off = np.abs(q[:, 0] * d[1] - q[:, 1] * d[0]) / ll + 0.012 * ll
            k = int(off.argmax())
            if off[k] > worst[0]:
                worst = (off[k], int(idx[k]))
        keep = sorted(keep + [worst[1]])
    return F[keep]


def inside(poly, x, y):
    """Which points lie in a closed polygon."""
    x, y = np.asarray(x), np.asarray(y)
    out = np.zeros(x.shape, bool)
    for (ax, ay), (bx, by) in zip(poly, np.roll(poly, -1, axis=0)):
        m = (ay > y) != (by > y)
        if m.any():
            out[m] ^= x[m] < (bx - ax) * (y[m] - ay) / (by - ay) + ax
    return out


def ring_gap(poly, x, y):
    """Distance from points to a polygon's line."""
    best = np.full(np.shape(x), 1e9)
    for (ax, ay), (bx, by) in zip(poly, np.roll(poly, -1, axis=0)):
        dx, dy = bx - ax, by - ay
        t = np.clip(((x - ax) * dx + (y - ay) * dy) / (dx * dx + dy * dy), 0.0, 1.0)
        best = np.minimum(best, np.hypot(x - ax - t * dx, y - ay - t * dy))
    return best


# ================================================================== the surface
def ribbon_polygon(r, level):
    n = max(int(round(r.length / RIBBON_STEP[level])), 2)
    s = np.linspace(0.0, r.length, n + 1)
    return np.concatenate([r.at(s, -1.0), r.at(s[::-1], 1.0)])


def cut_lines(level):
    """The rim, and the foot of the face under it, across the pile."""
    marks = [c for c in A.CUSPS if -9.6 < c < 9.6]
    y = set(marks)
    for a, b in zip((-10.6,) + tuple(marks), tuple(marks) + (10.6,)):
        n = max(int(round((b - a) / CUT_STEP[level])), 2)
        y |= set(np.linspace(a, b, n + 1).tolist())
    y = np.array(sorted(y))
    x, _top, _toe, d = A.cut(y)
    deep = d > 0.15
    return np.stack([x, y], 1), np.stack([x + d, y], 1)[deep]


class Surface:
    """The pile's upper side on one tier, in the plan before fit()."""

    def __init__(self, level):
        self.level = level
        self.foot = outline(FOOT_POINTS[level])
        self.pts, self.edges = [], []
        self.line(self.foot, True)
        self.rim, self.base = cut_lines(level)
        self.line(self.rim)
        self.line(self.base)
        if level < 2:                           # the face's own bulges, a row or two between them
            for f in ((0.33, 0.68), (0.5,))[level]:
                y = np.linspace(-6.5, 6.5, (44, 18)[level]) + 0.12 * f
                x, _t, _o, d = A.cut(y)
                self.pts += list(zip((x + f * d).tolist(), y.tolist()))
        x = np.linspace(A.SPINE_X, 17.2, (24, 13, 8, 5)[level])
        self.line(np.stack([x, A.crown_y(x)], 1))       # the front's picture meets the rear's on the crown
        self.ribbons = [(r, ribbon_polygon(r, level)) for r in A.ALL_RIBBONS if level <= r.last]
        for _r, poly in self.ribbons:
            self.line(poly, True)
        self.lumps = self.lump_points() if level < 2 else []
        gx, gy = np.meshgrid(np.arange(-25.0, 25.0, 0.17), np.arange(-10.6, 10.6, 0.17))
        gx = gx + 0.05 * np.sin(gy * 7.0)       # no two samples in one row
        m = inside(self.foot, gx, gy)
        self.gx, self.gy = gx[m], gy[m]
        self.gz = A.height(self.gx, self.gy)
        near = np.ones(self.gx.shape, bool)     # the steep face is the rim's and its foot's alone
        q = self.gx > 14.0
        x, _t, _o, d = A.cut(self.gy[q])
        near[q] = (self.gx[q] < x - 0.12) | (self.gx[q] > x + d + 0.12)
        near &= ring_gap(self.foot, self.gx, self.gy) > 0.35 * SPACING[level]
        for x, y, r, _h in self.lumps:
            near &= np.hypot(self.gx - x, self.gy - y) > 1.15 * r
        self.free = near
        self.refine()

    def line(self, p, closed=False):
        n = len(self.pts)
        self.pts += [(float(x), float(y)) for x, y in p]
        k = len(p)
        self.edges += [(n + i, n + (i + 1) % k) for i in range(k if closed else k - 1)]

    def lump_points(self):
        """Lumps lying on the toe and along the covered foot: (x, y, radius,
        height); each is a small dome in the surface itself."""
        rs, out = np.random.RandomState(31), []
        want = (46, 16)[self.level]
        while len(out) < want:
            if rs.random_sample() < 0.62:
                y = rs.uniform(-8.0, 8.0)
                x, _t, _o, d = A.cut(np.array([y]))
                x = float(x[0] + d[0]) + rs.uniform(0.6, 5.0)
            else:
                p = A.FOOT[rs.randint(len(A.FOOT))]
                if p[0] > 14.0:
                    continue
                c = np.array([np.clip(p[0], A.SPINE_X, 14.0), 0.0]) - p
                x, y = p + c / np.hypot(*c) * rs.uniform(0.5, 1.9)
            r = rs.uniform(0.17, 0.42) * (1.35 if self.level else 1.0)
            if not inside(self.foot, np.array([x]), np.array([y]))[0] or ring_gap(self.foot, x, y) < r + 0.15:
                continue
            if x > 14.0:
                rim, _t, _o, d = A.cut(np.array([y - r, y, y + r]))
                if x < (rim + d).max() + r + 0.15:
                    continue
            if any(np.hypot(x - a, y - b) < r + q + 0.12 for a, b, q, _h in out):
                continue
            if any(np.abs(ring_gap(poly, x, y)) < r + 0.1 for _r, poly in self.ribbons):
                continue
            out.append((x, y, r, r * rs.uniform(0.55, 0.85)))
        self.raised = {}
        for x, y, r, h in out:
            n, a = len(self.pts), rs.uniform(0, 6.28)
            k, m = (7, 4) if self.level == 0 else (5, 0)
            ring = [(x + r * q * math.cos(a + 6.2832 * i / k), y + r * q * math.sin(a + 6.2832 * i / k))
                    for i in range(k) for q in (rs.uniform(0.85, 1.12),)]
            self.line(ring, True)
            for i in range(m):
                q = r * rs.uniform(0.45, 0.62)
                self.raised[len(self.pts)] = h * rs.uniform(0.8, 1.1)
                self.pts.append((x + q * math.cos(a + 0.4 + 6.2832 * i / m), y + q * math.sin(a + 0.4 + 6.2832 * i / m)))
            if not m:
                self.raised[len(self.pts)] = h
                self.pts.append((x, y))
            assert len(self.pts) > n
        return out

    def triangulate(self):
        """(points, their heights, triangles inside the foot)."""
        v, _e, f, origin, _oe, _of = delaunay_2d_cdt([Vector(p) for p in self.pts], self.edges, [], 0, 0.03)
        p = np.array([(q.x, q.y) for q in v])
        t = np.array([list(q) for q in f])
        c = p[t].mean(1)
        t = t[inside(self.foot, c[:, 0], c[:, 1])]
        z = np.maximum(A.height(p[:, 0], p[:, 1]), 0.015)
        for i, src in enumerate(origin):
            for k in src:
                z[i] += getattr(self, "raised", {}).get(k, 0.0)
        while True:                             # the outline lies on the ground, no triangle flat along it
            e = np.sort(np.concatenate([t[:, [0, 1]], t[:, [1, 2]], t[:, [2, 0]]]), axis=1)
            e, n = np.unique(e, axis=0, return_counts=True)
            rim = np.zeros(len(p), bool)
            rim[e[n == 1]] = True
            flat = rim[t].all(1)
            if not flat.any():
                break
            t = t[~flat]
        z[rim] = 0.0
        return p, z, t

    def refine(self):
        """Points where the tier lies farthest from the field, in rounds."""
        want, gap = SURFACE_TRIS[self.level], SPACING[self.level]
        self.free_i = np.nonzero(self.free)[0]
        while True:
            p, z, t = self.triangulate()
            left = (want - len(t)) // 2
            if left <= 4:
                break
            tree = BVHTree.FromPolygons([(a, b, c) for (a, b), c in zip(p.tolist(), z.tolist())], t.tolist())
            down, worst = Vector((0, 0, -1)), {}
            for i in self.free_i:
                hit, _n, k, _d = tree.ray_cast(Vector((self.gx[i], self.gy[i], 20.0)), down)
                if k is not None:
                    e = abs(hit.z - self.gz[i])
                    if e > worst.get(k, (0.0, 0))[0]:
                        worst[k] = (e, i)
            have = np.array(self.pts)
            took = 0
            for _e, i in sorted(worst.values(), reverse=True):
                if took >= max(min(left, len(t) // 7 + 6), 1):
                    break
                q = np.array([self.gx[i], self.gy[i]])
                if (np.hypot(*(have - q).T) < gap).any():
                    self.free[i] = False
                    continue
                self.pts.append((float(q[0]), float(q[1])))
                have = np.vstack([have, q])
                took += 1
            self.free_i = np.nonzero(self.free)[0]
            if not took:
                break
        self.p, self.z, self.t = p, z, t

    # -------------------------------------------------------------- pictures
    def region(self, c):
        """Which picture a triangle round *c* takes."""
        x, y = np.array([c[0]]), np.array([c[1]])
        for r, poly in self.ribbons:
            if inside(poly, x, y)[0]:
                return r
        if x[0] > 14.0:
            rim = np.interp(y, self.rim[:, 1], self.rim[:, 0])[0]
            if x[0] > rim:
                base = np.interp(y, self.base[:, 1], self.base[:, 0], left=-99.0, right=-99.0)[0]
                return "face" if x[0] < base else "toe"
        side = "left" if x[0] < A.SPINE_X and abs(y[0] - A.crown_y(A.SPINE_X)) < A.SPINE_X - x[0] else \
            "front" if y[0] < A.crown_y(x[0]) else "rear"
        return ("milled" if x[0] > A.fold_x(y[0]) else "cover", side)


def foot_reach(x, y):
    """How far points lie from the crown line, and the foot under each."""
    s, px, py = A.polar(x, y)
    fs, fx, fy = A.polar(A.FOOT[:, 0], A.FOOT[:, 1])
    k = np.argsort(np.hypot(fx[None] - px[:, None], fy[None] - py[:, None]), axis=1)[:, :2]
    return s, fs[k].mean(1)


def uv_of(region, x, y, z):
    """Atlas pixels (u, v) of points of the plan before fit()."""
    if isinstance(region, A.Ribbon):
        s, t = region.param(x, y)
        rx, ry, _w, h = L.STRIPS[region.strip]
        if region.seg is None:
            u = (region.u0 + 1.13 * s) * L.PS   # down the slopes and over the crown
        else:
            a, b = L.GAPS[region.strip][region.seg:region.seg + 2]
            u = a + (b - a) * s / region.length
        return rx + u, ry + 1.0 + (np.clip(t, -1.0, 1.0) * 0.5 + 0.5) * (h - 2.0)
    if region in ("face", "toe"):
        rim, top, _toe, d = A.cut(y)
        rx, ry, w, h = L.FACE if region == "face" else L.TOE
        down = (top - z) * L.FACE_P if region == "face" else (x - rim - d) * L.TOE_P
        return np.clip(rx + (y - L.CUT_Y[0]) * L.CUT_P, rx, rx + w), ry + h - np.clip(down, 0.0, h)
    skin, side = region
    s, r = foot_reach(x, y)
    v = np.clip(1.0 - s / r, 0.0, 1.0) * L.SKIN_H * L.P
    if skin == "milled":
        rx, ry, w, _h = L.MILLED
        u = (x - L.MILLED_X[0]) * L.P
        return rx + np.clip(u if side == "front" else w - u, 0.0, w), ry + v
    return {"front": x, "rear": 11.0 - x, "left": 6.0 - y}[side] * L.P, L.COVER[1] + v


def slope_normal(region, x, y, cx, cy, wide):
    """The height field's normals at corners, each read a little toward its
    triangle's middle, on the side of the rim the triangle is on."""
    x, y = x + 0.15 * (cx - x), y + 0.15 * (cy - y)
    X = np.concatenate([x - wide, x + wide, x, x])
    Y = np.concatenate([y, y, y - wide, y + wide])
    if region == "face":
        z = A.face_z(X, Y)
    else:
        z = A.toe_z(X, Y) if region == "toe" else A.uncut(X, Y)
    a, b, c, d = z.reshape(4, -1)
    n = np.stack([(a - b) * SZ / (2 * wide * SX), (c - d) * SZ / (2 * wide * SY), np.ones(len(x))], 1)
    return n / np.linalg.norm(n, axis=1)[:, None]


# ================================================================ loose things
def lumps_on_ground(level, foot):
    """Lumps rolled clear of the foot, and pale splinters of root: closed
    solids on the ground, within the plan."""
    rs, out, at = np.random.RandomState(77), [], []
    lo, hi = A.FOOT.min(0) + 0.35, A.FOOT.max(0) - 0.35
    ring = np.array([fitted(*p)[:2] for p in foot])
    count, tries = ((48, 14), (16, 0), (0, 0), (0, 0))[level], 0
    spots = [A.FOOT[k] for k in rs.randint(len(A.FOOT), size=9)]

    def place(r):
        nonlocal tries
        while tries < 6000:
            tries += 1
            p = A.FOOT[rs.randint(len(A.FOOT))]
            if p[0] < 14.0 and min(np.hypot(*(p - q)) for q in spots) > 0.9:
                continue                        # rolled down in a few places, strewn about before the cut
            c = p - np.array([np.clip(p[0], A.SPINE_X, 14.0), 0.0])
            q = p + c / np.hypot(*c) * (r + 0.12 + 1.2 * rs.random_sample() ** 2)
            if not (lo[0] < q[0] < hi[0] and lo[1] < q[1] < hi[1]) or inside(foot, q[:1], q[1:])[0]:
                continue
            x, y, _z = fitted(*q)
            if ring_gap(ring, x, y) < r + 0.10 or any(math.hypot(x - a, y - b) < r + k + 0.03 for a, b, k in at):
                continue
            at.append((x, y, r))
            return x, y
        raise ValueError("no room for another lump")

    tx, ty, tw, _th = L.TOE
    for _k in range(count[0]):
        r = (0.07 + 0.15 * rs.random_sample() ** 1.8) * (1.45 if level else 1.0)
        x, y = place(1.4 * r)
        B, a = SB.Builder(L.ATLAS), rs.uniform(0, 6.28)
        u0, v0 = tx + rs.uniform(0.1, 0.9) * tw, ty + rs.uniform(20, 80)

        def uv(co, x=x, y=y, u0=u0, v0=v0):
            return u0 + (co[0] - x) * L.TOE_P, v0 + (co[1] - y + 0.6 * co[2]) * L.TOE_P
        n = 6 if level == 0 else 5
        w = [rs.uniform(0.75, 1.1) for _i in range(n)]
        tiers = ((0.70, 0.0, 0.0), (1.0, 0.42, 0.5), (0.55, 0.95, 0.1)) if level == 0 else ((0.9, 0.0, 0.0), (0.7, 0.75, 0.4))
        rings = [[(x + r * f * w[i] * math.cos(a + (i + t) * 6.2832 / n), y + r * f * w[i] * math.sin(a + (i + t) * 6.2832 / n),
                   h * r * (1.0 if j == 0 else rs.uniform(0.8, 1.15))) for i in range(n)] for j, (f, h, t) in enumerate(tiers)]
        for lo_, hi_ in zip(rings, rings[1:]):
            for i in range(n):
                j = (i + 1) % n
                B.face([lo_[i], lo_[j], hi_[i]], uv)
                B.face([lo_[j], hi_[j], hi_[i]], uv)
        for i in range(n):
            B.face([rings[-1][i], rings[-1][(i + 1) % n], (x, y, 1.2 * r)], uv)
        B.face(rings[0][::-1], uv)
        out.append(B)
    root = SB.uv_patch(L.PATCHES["root"])
    for _k in range(count[1]):
        ln = rs.uniform(0.25, 0.75)
        x, y = place(ln / 2 + 0.03)
        a, w = rs.uniform(0, 3.14), rs.uniform(0.02, 0.04)
        c, s = math.cos(a), math.sin(a)
        B = SB.Builder(L.ATLAS)
        lift = rs.uniform(0.0, 0.10)
        ends = []
        for e, k in ((-ln / 2, 1.0), (ln / 2, 0.45)):
            z = lift if e > 0 else 0.0
            ends.append([(x + c * e - s * q * w * k, y + s * e + c * q * w * k, z + h * w * k)
                         for q, h in ((-1.0, 0.0), (1.0, 0.0), (0.1, 1.5))])
        for i in range(3):
            j = (i + 1) % 3
            B.face([ends[0][i], ends[0][j], ends[1][j], ends[1][i]], root)
        B.face(ends[0][::-1], root)
        B.face(ends[1], root)
        out.append(B)
    return out


# ================================================================== assembly
def bottom(B, ring, n):
    """The flat underside: fans from *n* points along the pile's middle, so
    that foot points in one line give no empty triangle."""
    x = np.linspace(A.SPINE_X + 0.3, 13.7, n)
    mid = [fitted(float(a), 0.0) for a in x]
    if sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(ring, ring[1:] + ring[:1])) < 0.0:
        ring = ring[::-1]                       # anticlockwise from above: the front runs right
    k = min(range(len(ring)), key=lambda q: ring[q][0])
    ring = ring[k:] + ring[:k]
    of = [min(range(n), key=lambda q: abs(mid[q][0] - r[0])) for r in ring]
    far = max(range(len(ring)), key=lambda q: ring[q][0])
    of[:far + 1] = np.maximum.accumulate(of[:far + 1]).tolist()
    of[far:] = np.minimum.accumulate(of[far:]).tolist()
    under = SB.uv_patch(L.PATCHES["under"])
    for a, b, i, j in zip(ring, ring[1:] + ring[:1], of, of[1:] + of[:1]):
        B.face([b, a, mid[i]], under)
        for q in range(i, j, 1 if j > i else -1):
            B.face([b, mid[q], mid[q + (1 if j > i else -1)]], under)


SURF = {}


def build_lod(level):
    S = SURF[level] = Surface(level)
    B = SB.Builder(L.ATLAS)
    p, z = S.p, S.z
    at = [fitted(a, b, c) for (a, b), c in zip(p.tolist(), z.tolist())]
    normals, wide = [], (0.12, 0.18, 0.28, 0.40)[level]
    lump = {i for i in range(len(p)) if any(math.hypot(p[i, 0] - x, p[i, 1] - y) < 0.8 * r for x, y, r, _h in S.lumps)}
    groups = {}
    for k, tri in enumerate(S.t.tolist()):
        groups.setdefault(S.region(p[tri].mean(0)), []).append(k)
    for region, ks in groups.items():
        i = S.t[ks]
        c = p[i].mean(1)
        x, y = p[i, 0].ravel(), p[i, 1].ravel()
        u, v = uv_of(region, x, y, z[i].ravel())
        ns = slope_normal(region, x, y, np.repeat(c[:, 0], 3), np.repeat(c[:, 1], 3), wide)
        uv, ns = np.stack([u, v], 1).reshape(-1, 3, 2).tolist(), ns.reshape(-1, 3, 3).tolist()
        for tri, a, n in zip(i.tolist(), uv, ns):
            B.face([at[q] for q in tri], a, True)
            if not lump & set(tri):             # a lump keeps its own facets
                normals.append((Vector(np.mean([at[q] for q in tri], axis=0)), [Vector(at[q]) for q in tri], n))
    edge = [e for e in B.bm.edges if len(e.link_faces) == 1]
    where = {v: k for k, v in B.cache.items()}
    ring, v = [], edge[0].verts[0]                       # the foot as the surface has it
    nxt = {}
    for e in edge:
        for q in e.verts:
            nxt.setdefault(q, []).append(e.other_vert(q))
    seen = set()
    while v is not None and v not in seen:
        seen.add(v)
        ring.append(where[v])
        v = next((q for q in nxt[v] if q not in seen), None)
    if len(ring) != len(edge) or any(abs(q[2]) > 1e-6 for q in ring):
        raise ValueError("LOD%d: the foot is not one ring on the ground: %d of %d" % (level, len(ring), len(edge)))
    bottom(B, ring, (7, 6, 5, 4)[level])
    B.smooth = True
    parts = [B] + lumps_on_ground(level, S.foot)
    obj = MB.assemble("%s_LOD%d" % (L.ASSET, level), parts)
    me = obj.data
    tree = KDTree(len(normals))
    for k, (c, _at, _n) in enumerate(normals):
        tree.insert(c, k)
    tree.balance()
    out, plain = [], 0
    for f in me.polygons:
        cos = [me.vertices[i].co for i in f.vertices]
        _c, k, d = tree.find(sum(cos, Vector()) / 3)
        for i, co in zip(f.vertices, cos):
            if d < 2e-3:
                _t, corners, n = normals[k]
                out.append(n[min(range(3), key=lambda q: (corners[q] - co).length)])
            else:
                out.append(tuple((f.normal + 0.8 * me.vertices[i].normal).normalized()))    # crumbly, not cut
        plain += d >= 2e-3
    me.shade_smooth()
    me.normals_split_custom_set(out)
    if os.environ.get("TRIS"):
        print("TRIS", level, len(S.t), "surface", len(ring), "foot", len(parts) - 1, "loose", len(S.lumps), "lumps", plain, "facets")
    return obj


# ==================================================================== checks
def check_layout():
    """What has to agree before any geometry is worth looking at."""
    bad = []
    y = np.arange(-7.0, 7.1, 0.25)
    x, top, toe, _d = A.cut(y)
    face = A.FACE * _d * SZ
    if not 2.0 < face[np.abs(y) < 3.5].min() <= face.max() < 4.0:
        bad.append("the cut's face is %.2f-%.2f m high in the middle" % (face[np.abs(y) < 3.5].min(), face.max()))
    if x.max() > L.MILLED_X[1]:
        bad.append("the open skin leaves its picture at x %.2f" % x.max())
    if A.fold_x(np.arange(-10.0, 10.0, 0.5)).min() < L.MILLED_X[0]:
        bad.append("the open skin starts before its picture")
    end = A.FOOT[A.FOOT[:, 0] > 16.6, 1]
    if end.min() < L.CUT_Y[0] - 0.1 or end.max() > L.CUT_Y[1] + 0.1:
        bad.append("the foot leaves the cut's pictures across the pile")
    return bad


def build_all():
    """Build every tier; the tier bookkeeping is asset_build's."""
    return BUILD.build_all(check_layout, build_lod)


# ===================================================================== facts
def facts():
    """The facts sidecar's per-asset half, in the build frame. The footprint
    is the foot of the pile; a heap has no door, storey or dwelling."""
    ring = [fitted(float(x), float(y))[:2] for x, y in outline(60)]
    return {"hero": False, "dwellings": 0, "footprint": ring, "storeys": [], "doors": [], "passages": []}


if __name__ == "__main__":
    BUILD.main(build_all, facts)
