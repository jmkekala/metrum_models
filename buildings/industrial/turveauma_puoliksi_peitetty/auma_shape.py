# SPDX-License-Identifier: GPL-3.0-or-later

"""The form of turveauma_puoliksi_peitetty: one seeded height field that every
tier samples, and where the sheet shows on it.

Plan frame before fit(): x along the pile, -25 (the covered, rounded end) to
25 (the dug end), y across it, front at -y, metres. fit() is the small stretch
a side that brings the plan to its exact size; build.py applies it last.

uncut() is the pile as it was laid; the loader's cut is a steep face from a
scalloped rim (rim_x) down to a slumped toe, and what is left is height().
Outside the foot every function goes on below zero, so the foot is its zero.
numpy only.
"""

import math

import numpy as np

SIZE = (49.84, 19.84, 5.94)                     # the plan and the top as built
SEED = 7
SPINE_X = -15.3                                 # the left end's cone stands round this point of the crown line
SLOPE = math.tan(math.radians(38.5))
CROWN_R = 2.5                                   # the crown's rounding: about 5 m wide
FACE, TOE = 4.2, math.tan(math.radians(39.0))   # the cut's face (77 degrees) and its toe


# ==================================================================== noise
def _hash(i, j, seed):
    h = (i.astype(np.int64) * 374761393 + j.astype(np.int64) * 668265263 + seed * 144665) & 0x7FFFFFFF
    h = ((h ^ (h >> 13)) * 1274126177) & 0x7FFFFFFF
    return (h ^ (h >> 16)) & 0xFFFF


def noise(x, y, seed):
    """Gradient noise, about -1 to 1, one cell a unit."""
    x, y = np.broadcast_arrays(np.asarray(x, float), np.asarray(y, float))
    i, j = np.floor(x), np.floor(y)
    fx, fy = x - i, y - j
    wx, wy = fx ** 3 * (fx * (fx * 6 - 15) + 10), fy ** 3 * (fy * (fy * 6 - 15) + 10)

    def corner(a, b):
        t = _hash(i + a, j + b, seed + SEED) * (2 * math.pi / 65536.0)
        return np.cos(t) * (fx - a) + np.sin(t) * (fy - b)
    lo = corner(0, 0) * (1 - wx) + corner(1, 0) * wx
    hi = corner(0, 1) * (1 - wx) + corner(1, 1) * wx
    return 1.55 * (lo * (1 - wy) + hi * wy)


def step(a, b, x):
    t = np.clip((x - a) / (b - a), 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t)


def mounds(x, y, cell, seed, share=0.8):
    """Loads dropped side by side: soft heaps, 0 to 1, on a jittered grid."""
    i, j = np.floor(x / cell), np.floor(y / cell)
    out = np.zeros(np.broadcast(x, y).shape)
    for a in (-1, 0, 1):
        for b in (-1, 0, 1):
            p, q = i + a, j + b
            h = [_hash(p, q, seed + k) / 65536.0 for k in range(5)]
            cx, cy = (p + 0.15 + 0.7 * h[0]) * cell, (q + 0.15 + 0.7 * h[1]) * cell
            r = cell * (0.55 + 0.35 * h[2])
            wob = 1.0 + 0.35 * noise(x / cell * 1.7, y / cell * 1.7, seed + 9)
            d = np.clip(1.0 - ((x - cx) ** 2 + (y - cy) ** 2) / r ** 2 * wob, 0.0, 1.0)
            out = out + np.where(h[3] < share, (0.4 + 0.6 * h[4]) * d ** 1.5, 0.0)
    return np.tanh(out)


# ================================================================= the crown
def _eased(x):
    """x, held at the left end's middle without a crease."""
    return SPINE_X + 0.9 * np.logaddexp(0.0, (np.asarray(x, float) - SPINE_X) / 0.9)


def crown_y(x):
    x = _eased(x)
    return 0.75 * noise(x / 11.0, 0.5, 11) + 0.25 * noise(x / 4.3, 0.5, 12)


def crown_z(x):
    """Two or three loads' worth of saddles along the top, lower where the
    pile is open."""
    x = _eased(x)
    return 5.44 + 0.42 * noise(x / 7.4 + 0.3, 0.5, 13) + 0.18 * noise(x / 3.1, 0.5, 14) - 0.16 * step(7.0, 12.0, x)


def polar(x, y):
    """(distance from the crown line, the nominal foot's point below)."""
    x, y = np.broadcast_arrays(np.asarray(x, float), np.asarray(y, float))
    a = np.maximum(x, SPINE_X)
    dx, dy = x - a, y - crown_y(a)
    s = np.hypot(dx, dy)
    k = 9.5 / np.maximum(s, 1e-6)
    return s, a + dx * k, dy * k


# ================================================================= the sheet
def fold_x(y):
    """Where the sheet ends, folded back over itself."""
    return 8.3 + 0.55 * noise(np.asarray(y, float) / 5.0, 0.5, 21) + 0.03 * np.asarray(y, float)


class Ribbon:
    """A run of bare sheet: a path in plan, its half width, the strip that
    pictures it and the metres of that strip it takes (None: from u0 on,
    as long as the path is on the slope)."""

    def __init__(self, name, strip, half, path, seg=None, u0=0.0, foot=False, last=3):
        self.name, self.strip, self.half, self.seg, self.u0, self.foot, self.last = name, strip, half, seg, u0, foot, last
        p = np.asarray(path, float)
        d = np.concatenate([[0.0], np.cumsum(np.hypot(*np.diff(p, axis=0).T))])
        n = max(int(d[-1] / 0.25), 4)
        t = np.linspace(0.0, d[-1], n + 1)
        self.p = np.stack([np.interp(t, d, p[:, 0]), np.interp(t, d, p[:, 1])], 1)
        if not foot:                            # nothing on the pile lies in a straight line
            for _k in range(6):
                self.p[1:-1] = (self.p[:-2] + 2 * self.p[1:-1] + self.p[2:]) / 4
        self.s, self.length = t, d[-1]
        g = np.gradient(self.p, axis=0)
        g /= np.linalg.norm(g, axis=1)[:, None]
        self.n = np.stack([-g[:, 1], g[:, 0]], 1)   # to the left of the way it runs

    def width(self, s):
        w = self.half * (1.0 + 0.42 * noise(np.asarray(s) / 1.9, 0.5, 30 + len(self.name) + int(10 * self.half)))
        if self.seg is not None:
            w = w * (0.45 + 0.55 * np.minimum(step(0, 1.2, s), step(0, 1.2, self.length - s)))
        return w

    def at(self, s, side):
        s = np.asarray(s, float)
        w = self.width(s) * side
        return np.stack([np.interp(s, self.s, self.p[:, k]) + w * np.interp(s, self.s, self.n[:, k]) for k in (0, 1)], 1)

    def param(self, x, y):
        """(metres along, -1..1 across) of points near it."""
        x, y = np.atleast_1d(np.asarray(x, float)), np.atleast_1d(np.asarray(y, float))
        best, s, t = np.full(x.shape, 1e9), np.zeros(x.shape), np.zeros(x.shape)
        a, b = self.p[:-1], self.p[1:]
        for k in range(len(a)):
            d = b[k] - a[k]
            ll = float(d @ d)
            q = np.clip(((x - a[k, 0]) * d[0] + (y - a[k, 1]) * d[1]) / ll, 0.0, 1.0)
            ex, ey = x - a[k, 0] - q * d[0], y - a[k, 1] - q * d[1]
            r = np.hypot(ex, ey)
            m = r < best
            best = np.where(m, r, best)
            s = np.where(m, self.s[k] + q * (self.s[k + 1] - self.s[k]), s)
            t = np.where(m, np.sign(ey * d[0] - ex * d[1]) * r, t)
        return s, t / self.width(s)


def _across(x0, x1, seed):
    """A path over the pile from before its front foot to behind its rear."""
    y = np.linspace(-11.5, 11.5, 40)
    return [(x0 + (x1 - x0) * (v + 11.5) / 23.0 + 0.55 * float(noise(v / 4.0, 0.5, seed)), v) for v in y]


# strip A is torn off in three lengths, B in three; C is the folded end
RIBBONS = [
    Ribbon("fold", "C", 1.25, [(float(fold_x(v)) - 0.55, v) for v in np.linspace(-11.5, 11.5, 40)], u0=1.0),
    Ribbon("overlap", "A", 0.80, _across(-7.0, -4.8, 41), u0=3.0),
    Ribbon("overlap2", "B", 0.65, _across(-17.0, -19.8, 42), u0=9.0),
    Ribbon("slip1", "B", 1.35, [(-11.0, -3.6), (-11.9, -5.6), (-13.2, -8.3)], seg=1),
    Ribbon("slip2", "A", 0.55, [(3.9, -8.9), (3.1, -6.8), (3.4, -5.0)], seg=1, last=1),
    Ribbon("slip3", "A", 1.25, [(-13.6, 8.6), (-11.8, 6.3), (-11.6, 3.7)], seg=0),
    Ribbon("slip4", "B", 0.95, [(2.2, 3.4), (3.4, 5.4), (3.2, 8.6)], seg=2, last=2),
    Ribbon("slip5", "A", 0.45, [(-1.8, 5.4), (-1.0, 7.6)], seg=2, last=1),
    Ribbon("crown1", "B", 0.50, [(-15.4, 1.2), (-13.4, 1.7), (-10.6, 1.0)], seg=0, last=1),
    Ribbon("crown2", "A", 1.10, [(-3.4, -2.4), (-0.8, -2.0), (2.0, -1.5), (4.8, -0.7)], seg=2),
    Ribbon("slip6", "B", 0.90, [(-20.4, -2.6), (-22.2, -3.3), (-24.0, -4.7)], seg=0, last=2),
]
# along the foot: name, strip, its length, from and to as
# (x, side) on the straight or an angle round the left end, half width
FOOT_RUNS = [("foot1", "B", 1, (-13.0, -1), (-8.6, -1), 1.15), ("foot2", "A", 0, (-4.9, -1), (1.9, -1), 0.75),
             ("foot3", "B", 2, (4.6, -1), (7.6, -1), 1.0), ("foot4", "A", 2, (152.0, 0), (112.0, 0), 0.95),
             ("foot5", "B", 0, (-4.4, 1), (-8.8, 1), 0.7), ("foot6", "A", 1, (7.2, 1), (2.2, 1), 1.15),
             ("foot7", "B", 1, (228.0, 0), (204.0, 0), 0.8)]


# ==================================================================== heights
def under_sheet(x, y):
    """1 on the covered part, 0 on the open one."""
    return 1.0 - step(-0.05, 0.35, x - fold_x(y))


def bare(x, y):
    """How far a point is inside a run of bare sheet, 0 to 1."""
    out = np.zeros(np.shape(x))
    for r in RIBBONS:
        lo, hi = r.p.min(0) - 2.0, r.p.max(0) + 2.0
        m = (x > lo[0]) & (x < hi[0]) & (y > lo[1]) & (y < hi[1])
        if m.any():
            s, t = r.param(x[m], y[m])
            on = step(1.0, 0.55, np.abs(t))
            if r.seg is not None:
                on = on * step(0.0, 0.8, s) * step(0.0, 0.8, r.length - s)
            out[m] = np.maximum(out[m], on)
    return out


# small slides: the nominal foot's point below each, its width, its depth
SLIDES = ((13.0, -9.5, 1.7, 0.42), (-9.6, 9.5, 2.3, 0.45), (-1.2, -9.5, 2.0, 0.38), (-23.4, -5.0, 2.0, 0.40),
          (13.8, 9.5, 1.5, 0.35))


def uncut(x, y, fine=True):
    x, y = np.broadcast_arrays(np.asarray(x, float), np.asarray(y, float))
    s, px, py = polar(x, y)
    spur = noise((px + 0.22 * s) / 4.6, py / 4.6, 51) + 0.45 * noise((px - 0.2 * s) / 2.1, py / 2.1, 52)
    pitch = SLOPE * (1.0 + 0.07 * noise(px / 9.0, py / 9.0, 53))
    z = crown_z(np.maximum(x, SPINE_X)) - pitch * (np.sqrt(s * s + CROWN_R ** 2) - CROWN_R)
    z = z + 0.50 * spur * step(1.2, 5.0, s)
    for x0, y0, w, h in SLIDES:                 # a hollow above, what slid out of it at the foot
        g = np.exp(-(((px - x0) ** 2 + (py - y0) ** 2) / w ** 2) ** 1.5) * h
        z = z + g * (0.85 * step(6.6, 8.6, s) - step(1.6, 3.4, s) * step(7.4, 5.8, s))
    if not fine:
        return z
    inside, cov = step(-0.15, 0.55, z), under_sheet(x, y)
    b = bare(x, y)
    berm = (0.25 + 0.20 * noise(px / 1.7, py / 1.7, 54)) * np.exp(-((z - 0.60) / 0.48) ** 2)
    loads = 0.42 * mounds(x + 0.3 * y, y, 3.1, 60, 0.65) + 0.15 * mounds(x, y + 0.2 * x, 1.3, 70, 0.6)
    z = z + cov * (berm + inside * (1.0 - 0.85 * b) * (loads - 0.10) - 0.05 * b)
    open_ = 1.0 - cov                           # milled peat run down in shallow rills
    rill = 0.10 * noise((px + 0.1 * s) / 0.95, py / 0.95, 55) + 0.24 * noise((px - 0.15 * s) / 2.4, py / 2.4, 59)
    z = z + open_ * inside * rill * step(1.5, 4.5, s)
    z = z + inside * (0.07 * noise(x / 1.5, y / 1.5, 56) + 0.045 * noise(x / 0.7, y / 0.7, 57))
    d = x - fold_x(y)                           # the bunched sheet, steep toward the open side
    roll = np.exp(-(d / np.where(d > 0.0, 0.16, 0.42)) ** 2) * (0.26 + 0.13 * noise(y / 1.1, 0.5, 58))
    return z + roll * step(-0.2, 0.4, z)


# ================================================================== the cut
CUSPS = (-10.6, -7.3, -4.4, -1.2, 1.7, 4.9, 7.8, 11.0)   # between bucket widths of about 3 m
DEEP = (0.5, 0.75, 0.95, 0.70, 1.0, 0.65, 0.5)          # how far each goes in behind its cusps
SLUMP = (0.62, 0.50, 0.40, 0.56, 0.44, 0.60, 0.62)      # the toe's top as a share of the pile over it


def _bucket(y):
    y = np.asarray(y, float)
    k = np.clip(np.searchsorted(CUSPS, y, side="right") - 1, 0, len(DEEP) - 1)
    a, b = np.take(CUSPS, k), np.take(CUSPS, k + 1)
    return k, np.clip((y - a) / (b - a), 0.0, 1.0)


def rim_x(y):
    """The cut's upper edge: dug farther back at the front, scalloped."""
    k, t = _bucket(y)
    y = np.asarray(y, float)
    line = 18.6 + 0.16 * y + 0.35 * noise(y / 6.0, 0.5, 81)
    return line - np.take(DEEP, k) * (1.0 - (2.0 * t - 1.0) ** 2) ** 0.8 + 0.16 * noise(y / 0.75, 0.5, 82)


def cut(y):
    """(rim x, pile's height there, the toe's virtual height there, how far out the face ends)."""
    k, t = _bucket(y)
    c = (np.asarray(CUSPS)[:-1] + np.asarray(CUSPS)[1:]) / 2
    x = rim_x(y)
    top = uncut(x, y)
    share = np.interp(y, c, SLUMP)
    toe = share * uncut(x, y, False) + 0.14 * noise(np.asarray(y, float) / 1.6, 0.5, 83)
    toe = np.minimum(toe, top - 0.02)
    return x, top, toe, np.maximum((top - toe) / (FACE - TOE), 0.0)


def face_z(x, y):
    """The steep face, bulging and broken out in lumps."""
    xr, top, _toe, deep = cut(y)
    d = np.asarray(x, float) - xr
    rough = 0.55 * noise(y / 0.95, d / 0.45, 84) + 0.28 * noise(y / 0.42, d / 0.25, 85)
    return top - FACE * d + rough * step(0.0, 0.2, d) * step(0.0, 0.2, deep - d) * np.minimum(deep / 0.6, 1.0)


def spill(x, y):
    """What has fallen from the bucket in front of the toe."""
    e = np.hypot((x - 17.4) / 6.9, (y + 0.3) / 8.3) * (1.0 + 0.10 * noise(x / 3.7, y / 3.7, 90) + 0.05 * noise(x / 1.2, y / 1.2, 97))
    a = 0.62 * (1.0 - e) + 0.05 * noise(x / 1.5, y / 1.5, 91) * step(1.15, 0.8, e)
    wx, wy = x + 0.45 * noise(x / 1.3, y / 1.3, 93), y + 0.45 * noise(x / 1.3, y / 1.3, 96)
    for cx, cy, rx, ry, h in ((21.9, -3.4, 1.8, 1.2, 0.72), (22.6, 0.6, 1.2, 1.5, 0.40), (21.0, 5.0, 1.5, 1.5, 0.55), (20.4, -6.6, 1.3, 1.0, 0.35)):
        q = ((wx - cx) / rx) ** 2 + ((wy - cy) / ry) ** 2
        a = a + h * np.exp(-1.6 * q)
    return a


def toe_z(x, y):
    xr, _top, toe, _d = cut(y)
    t = toe - TOE * (x - xr) + 0.16 * noise(x / 1.4, y / 1.4, 94) + 0.07 * noise(x / 0.6, y / 0.6, 95)
    return np.maximum(t, spill(x, y))


def height(x, y):
    x, y = np.broadcast_arrays(np.asarray(x, float), np.asarray(y, float))
    z = uncut(x, y)
    m = x > 15.0
    if m.any():
        xr, _top, _toe, deep = cut(y[m])
        d = x[m] - xr
        dug = np.where(d < deep, face_z(x[m], y[m]), toe_z(x[m], y[m]))
        z = z.copy()
        z[m] = np.where(d > 0.0, dug, z[m])
    return z


# =================================================================== the foot
def _rays():
    """(origin, direction, key) round the pile, anticlockwise seen from
    above from the front's left; key is (x, side) or an angle's degrees."""
    out = [((x, float(crown_y(x))), (0.0, -1.0)) for x in np.arange(SPINE_X, 14.0, 0.2)]
    c = (14.0, float(crown_y(14.0)))
    out += [(c, (math.cos(a), math.sin(a))) for a in np.linspace(-math.pi / 2, math.pi / 2, 161)]
    out += [((x, float(crown_y(x))), (0.0, 1.0)) for x in np.arange(13.8, SPINE_X, -0.2)]
    c = (SPINE_X, float(crown_y(SPINE_X)))
    return out + [(c, (math.cos(a), math.sin(a))) for a in np.linspace(math.pi / 2, 1.5 * math.pi, 151)[:-1]]


def _trace():
    rays = _rays()
    o, d = np.array([r[0] for r in rays]), np.array([r[1] for r in rays])
    r = np.arange(13.5, 5.0, -0.05)
    z = height(o[:, 0:1] + d[:, 0:1] * r, o[:, 1:2] + d[:, 1:2] * r)
    k = np.argmax(z > 0.0, axis=1)
    lo, hi = r[k], r[np.maximum(k - 1, 0)]
    for _k in range(18):
        m = (lo + hi) / 2
        up = height(o[:, 0] + d[:, 0] * m, o[:, 1] + d[:, 1] * m) > 0.0
        lo, hi = np.where(up, m, lo), np.where(up, hi, m)
    return o + d * lo[:, None]


FOOT = _trace()                                 # a closed ring of points on the foot


def _foot_index(key):
    x, side = key
    if side:
        m = np.abs(FOOT[:, 0] - x) + 100.0 * (np.sign(FOOT[:, 1]) != side)
        return int(np.argmin(m))
    a = np.degrees(np.arctan2(FOOT[:, 1], FOOT[:, 0] - SPINE_X)) % 360.0
    return int(np.argmin(np.abs(a - x) + 1000.0 * (FOOT[:, 0] > SPINE_X)))


def foot_ribbons():
    """Bare sheet along the foot: its strip's middle runs just inside it."""
    out = []
    for name, strip, seg, a, b, half in FOOT_RUNS:
        i, j = _foot_index(a), _foot_index(b)
        n = len(FOOT)
        way = (j - i) % n
        idx = [(i + k) % n for k in range(way + 1)] if way < n / 2 else [(i - k) % n for k in range((i - j) % n + 1)]
        p = FOOT[idx]
        for _k in range(30):
            p[1:-1] = (p[:-2] + 2 * p[1:-1] + p[2:]) / 4
        c = np.array([np.clip(p[:, 0], SPINE_X, 14.0), np.zeros(len(p))]).T
        to = c - p
        p = p + 0.12 * to / np.linalg.norm(to, axis=1)[:, None]
        out.append(Ribbon(name, strip, half, p, seg=seg, foot=True, last=3 if half > 0.7 else 2))
    return out


ALL_RIBBONS = RIBBONS + foot_ribbons()


def fit():
    """((scale, shift) in x, in y, scale in z): the plan and top to SIZE."""
    lo, hi = FOOT.min(0), FOOT.max(0)
    gx, gy = np.meshgrid(np.arange(-20.0, 19.0, 0.1), np.arange(-3.0, 3.0, 0.1))
    top = float(height(gx, gy).max())
    k = [SIZE[i] / (hi[i] - lo[i]) for i in (0, 1)]
    return tuple((k[i], -k[i] * (hi[i] + lo[i]) / 2) for i in (0, 1)) + (SIZE[2] / top,)


FIT = fit()

if __name__ == "__main__":
    print("fit", FIT, "foot", FOOT.min(0), FOOT.max(0))
    y = np.arange(-9.0, 9.1, 1.0)
    x, top, toe, d = cut(y)
    for row in zip(y, x, top, toe, FACE * d):
        print("y %5.1f rim %6.2f top %5.2f toe %5.2f face %4.2f" % row)
