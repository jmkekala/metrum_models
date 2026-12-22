# SPDX-License-Identifier: GPL-3.0-or-later

"""Round timber: logs seen from their sawn ends and from their bark, painted
on an atlas.Canvas, and the closed solids a build.py makes logs and stacks of
logs from.

A stack of logs is mostly picture: a few hundred ends on a flat face, each
with its bark ring, a hint of year rings and its own tone, over dark gaps.
Geometry goes where the outline or the depth needs it: the logs on top, and
some standing proud of the face. The two meet on one list of logs. A build.py
and its texture generator import the same (x, z, r) list, the generator
paints every one of them where it lies in the picture and fills the rest
round them (pack()), and the mesh lays the same picture flat on every log's
end. So a log's end is the same colour on the tier that models it and on the
tier that does not.

    import roundwood as RW
    WOOD = RW.Wood(first_id)                    # ids for the seven surfaces
    SURFACE.update(WOOD.surface())
    FIXED.update(WOOD.colours())

    # facade_atlas.py
    logs = RW.pack(fixed, (0.09, 0.175), x0, x1, z0, top, seed=3)
    WOOD.stack(c, (x, y, w, h), 64.0, x0, z0, logs, seed=3)
    WOOD.bark(c, (x, y, w, h), "pine", seed=4)

    # build.py: B is a shell_build.Builder
    RW.log(B, (x, y0, z), (x, y1, z), r0, r1, 7, bark_uv, end0_uv, end1_uv)
    line = RW.skyline(top_logs, 3)              # the stack's uneven top edge

Kinds of bark: "spruce" (grey-brown, fine), "pine" (thin and orange, as on a
trunk's upper part), "butt" (pine's thick grey plates) and "birch" (white,
barred across). A harvester's rollers strip bark lengthwise, so every kind
but birch shows streaks of the paler bast under it (*bare*).

Importing needs numpy alone. pack() uses scipy, in the texture generator only.
"""

import math

import numpy as np

import atlas

# role -> sRGB, (roughness, metallic)
ROLES = {
    "gap": ((36, 29, 23), (0.95, 0.0)),         # the dark between logs
    "end": ((203, 166, 114), (0.84, 0.0)),      # a sawn end, some weeks old
    "heart": ((176, 132, 88), (0.84, 0.0)),     # pine's heartwood
    "bark": ((106, 88, 72), (0.93, 0.0)),       # spruce, and thick pine bark
    "orange": ((132, 97, 71), (0.90, 0.0)),    # thin pine bark
    "white": ((192, 187, 176), (0.82, 0.0)),    # birch
    "bast": ((166, 130, 90), (0.86, 0.0)),      # where the bark is stripped
}


# =================================================================== layout
def pack(fixed, radii, x0, x1, z0, top, seed, fill=0.93, steps=600, small=1.0,
         even=False):
    """Logs filling x0..x1 from *z0* up to *top*(x), a function over an array:
    (x, z, r) rows, *fixed* first and unmoved, the others with radii between
    the two of *radii*, sorted for painting. *fill* is the share of the area
    they take before they are pushed apart; *small* over 1 favours thin logs.
    *even* scatters them by the height under *top*, not evenly along x, so a
    load higher at one end is packed as tight there as at the other.

    Discs thrown in at random and relaxed: each pair that overlaps is moved
    apart until nothing does, or nearly. That leaves the loose, uneven
    packing of a dropped load instead of a honeycomb."""
    from scipy.spatial import cKDTree
    rs = np.random.RandomState(seed)
    fixed = np.asarray(fixed, float).reshape(-1, 3)
    xs = np.linspace(x0, x1, 400)
    area = float(np.mean(top(xs) - z0)) * (x1 - x0)
    left = fill * area - float(np.sum(np.pi * fixed[:, 2] ** 2))
    r = []
    while left > 0.0:
        q = radii[0] + (radii[1] - radii[0]) * rs.rand() ** small
        r.append(q)
        left -= np.pi * q * q
    r = np.array(r)
    x = rs.rand(len(r))
    if even:
        share = np.cumsum(top(xs) - z0)
        x = np.interp(x, (share - share[0]) / (share[-1] - share[0]), xs)
    else:
        x = x0 + (x1 - x0) * x
    z = z0 + (top(x) - z0) * rs.rand(len(r))
    nf = len(fixed)
    P = np.concatenate([fixed[:, :2], np.stack([x, z], 1)])
    R = np.concatenate([fixed[:, 2], r])
    rmax = R.max()
    for _ in range(steps):
        pairs = cKDTree(P).query_pairs(2.0 * rmax, output_type="ndarray")
        i, j = pairs[:, 0], pairs[:, 1]
        d = P[j] - P[i]
        ln = np.maximum(np.hypot(d[:, 0], d[:, 1]), 1e-6)
        over = R[i] + R[j] - ln
        hit = over > 0.0
        i, j, d, ln, over = i[hit], j[hit], d[hit], ln[hit], over[hit]
        push = (d / ln[:, None]) * over[:, None]
        a, b = i < nf, j < nf
        si = np.where(a, 0.0, np.where(b, 1.0, 0.5))[:, None]
        sj = np.where(b, 0.0, np.where(a, 1.0, 0.5))[:, None]
        move = np.zeros_like(P)
        np.add.at(move, i, -0.7 * push * si)
        np.add.at(move, j, 0.7 * push * sj)
        move[:nf] = 0.0
        P += np.clip(move, -0.08, 0.08)
        q, rq = P[nf:], R[nf:]
        q[:, 0] = np.clip(q[:, 0], x0 + rq, x1 - rq)
        q[:, 1] = np.maximum(np.minimum(q[:, 1], top(q[:, 0]) - rq), z0 + rq)
    return np.concatenate([P, R[:, None]], 1)


# ================================================================= painting
class Wood:
    """The material ids of round timber on one atlas, from *first* up, and
    the painters that use them."""

    def __init__(self, first):
        self.id = {role: first + k for k, role in enumerate(ROLES)}
        self.ids = tuple(self.id.values())
        self._noise = {}

    def surface(self):
        return {self.id[k]: v[1] for k, v in ROLES.items()}

    def colours(self):
        return {self.id[k]: v[0] for k, v in ROLES.items()}

    def noise(self, c, seed, sx, sy):
        key = (id(c), seed, sx, sy)
        if key not in self._noise:
            self._noise[key] = atlas.noise(c, seed, sx, sy)
        return self._noise[key]

    def end(self, c, cx, cy, r, ppm, seed, clip=None, sunk=None):
        """One sawn end at pixel (cx, cy), *r* metres in radius: not quite
        round, a dark bark ring, the pith off centre with a few year rings,
        heartwood in some, a drying crack in some, a tone of its own and a
        cut a few degrees out of true. *sunk* 0..1 sets it back in the
        stack's shade; None draws it by the seed."""
        u = [float(atlas.hash_unit(seed, k)) for k in range(12)]
        px = r * ppm
        x0, x1, y0, y1 = cx - px * 1.1, cx + px * 1.1, cy - px * 1.1, cy + px * 1.1
        if clip:
            x0, x1 = max(x0, clip[0]), min(x1, clip[1])
            y0, y1 = max(y0, clip[2]), min(y1, clip[3])
        if x1 <= x0 or y1 <= y0:
            return
        sy, sx, Y, X = c.field(x0, x1, y0, y1)
        if Y.size == 0:
            return
        dx, dy = X - cx, Y - cy
        th = np.arctan2(dy, dx)
        shape = 1.0 + 0.030 * np.cos(2 * th + 6.28 * u[0]) + 0.018 * np.cos(3 * th + 6.28 * u[1])
        d = np.hypot(dx, dy) / (px * shape)
        inside = d <= 1.0
        ring = max(0.011 / r, 0.9 / px)                 # the bark, at least a pixel
        wood = d <= 1.0 - ring
        if sunk is None:
            sunk = 0.0 if u[2] > 0.32 else 0.40 + 1.9 * u[2]
        grey = u[3] < 0.22
        tone = (0.74 + 0.44 * u[4]) * (1.0 - 0.42 * sunk) * (0.80 if grey else 1.0)
        mid = c.mid[sy, sx]
        shade, ao, h = c.shade[sy, sx], c.ao[sy, sx], c.height[sy, sx]
        mid[inside] = self.id["bark"]
        shade[inside] = 0.62 * (1.0 - 0.3 * sunk)
        ao[inside] = 0.80 - 0.25 * sunk
        mid[wood] = self.id["end"]
        # the pith, off centre, and the rings round it
        ox, oy = 0.22 * px * (u[5] - 0.5), 0.22 * px * (u[6] - 0.5)
        dp = np.hypot(dx - ox * (1.0 - d), dy - oy * (1.0 - d)) / px
        n = max(2.0, round(r / 0.030))
        rings = 1.0 + 0.055 * np.cos(2.0 * np.pi * n * dp) + 0.05 * (dp - 0.5)
        shade[wood] = (tone * rings)[wood]
        if u[7] < 0.50 and r > 0.085:
            mid[wood & (dp < 0.48 + 0.22 * u[8])] = self.id["heart"]
        ao[wood] = 0.96 - 0.35 * sunk
        tilt = 0.10
        plane = (dx * (u[9] - 0.5) + dy * (u[10] - 0.5)) / ppm * 2.0 * tilt
        edge = np.clip((1.0 - d) * r / 0.012, 0.0, 1.0)
        h[inside] = (-0.012 + 0.012 * edge + plane - 0.02 * sunk)[inside]
        if u[11] < 0.38 and px > 4.5:                   # a drying crack
            a = 6.28 * u[1]
            q = 0.75 * px
            c.stroke((cx + ox, cy + oy), (cx + q * math.cos(a), cy + q * math.sin(a)),
                     0.7, None, 0.55 * tone, 0.8)

    def stack(self, c, rect, ppm, x0, z0, logs, seed, bleed=2, mirror=False):
        """The face of a stack: *logs* (x, z, r) on dark, x0 at the left edge
        of *rect* and z0 at its foot. *mirror* takes x to the left, for the
        rear face of the same stack."""
        x, y, w, h = rect
        c.paint(x - bleed, x + w + bleed, y - bleed, y + h + bleed, self.id["gap"], 1.0, 0.45,
                height=-0.04)
        clip = (x - bleed, x + w + bleed, y - bleed, y + h + bleed)
        for k, (lx, lz, r) in enumerate(logs):
            s = (x0 - lx) if mirror else (lx - x0)
            self.end(c, x + s * ppm, y + (lz - z0) * ppm, r * 0.985, ppm, seed * 4099 + k, clip)

    def bark(self, c, rect, kind, seed, along="x", ppm=64.0, bleed=0, bare=None, rounded=0.0,
             tone=1.0):
        """Bark over *rect*, the log's length *along* "x" or "y". *bare* is
        how much is stripped, 0..1; *rounded*, a radius in metres, shades and
        raises it as a round log lying in a flat picture."""
        x, y, w, h = rect
        x0, x1, y0, y1 = x - bleed, x + w + bleed, y - bleed, y + h + bleed
        sy, sx, Y, X = c.field(x0, x1, y0, y1)
        if Y.size == 0:
            return
        lx = along == "x"
        u = [float(atlas.hash_unit(seed, k)) for k in range(6)]

        def nz(s, a, t):
            """Noise *a* px long down the log and *t* px round it, shifted by
            the seed so that no two logs show the same stretch."""
            f = self.noise(c, s, a, t) if lx else self.noise(c, s, t, a)
            return np.roll(f, (int(977 * u[0]), int(1409 * u[1])), (0, 1))[sy, sx]
        fine, plate, streak, broad = (nz(201, 3.0, 0.7), nz(202, 5.0, 1.6), nz(203, 30.0, 1.8),
                                      nz(204, 60.0, 8.0))
        if bare is None:
            bare = 0.18 + 0.34 * u[2]
        t = tone * (0.84 + 0.32 * u[3])
        base = {"spruce": "bark", "butt": "bark", "pine": "orange", "birch": "white"}[kind]
        mid = np.full(Y.shape, self.id[base], np.uint8)
        relief = {"spruce": 0.0015, "butt": 0.005, "pine": 0.001, "birch": 0.0006}[kind]
        shade = t * (1.0 + 0.10 * fine + 0.10 * plate + 0.06 * broad)
        height = relief * (0.5 * fine + plate)
        if kind == "butt":
            crack = plate < -0.55
            shade = np.where(crack, 0.62 * shade, shade)
            height = np.where(crack, -0.006, height)
        if kind == "birch":
            bars = nz(205, 0.6, 3.5) > 1.25
            scar = nz(206, 5.0, 5.0) > 1.75
            shade = t * (1.0 + 0.05 * fine + 0.06 * broad)
            shade = np.where(bars, 0.45 * shade, np.where(scar, 0.28 * shade, shade))
        else:
            lift = streak + 0.55 * broad
            off = lift > 1.6 - 2.2 * bare
            mid[off] = self.id["bast"]
            shade = np.where(off, t * (1.0 + 0.07 * fine + 0.06 * broad), shade)
            height = np.where(off, -0.002, height)
        ao = np.ones_like(shade)
        if rounded:
            q = ((Y - y) / h if lx else (X - x) / w) * 2.0 - 1.0
            prof = np.sqrt(np.clip(1.0 - q * q, 0.0, 1.0))
            shade = shade * (0.55 + 0.45 * np.clip(prof * 1.6, 0.0, 1.0))
            ao = 0.55 + 0.45 * np.clip(prof * 1.5, 0.0, 1.0)
            height = height + 0.5 * rounded * prof
        c.mid[sy, sx] = mid
        c.shade[sy, sx] = shade
        c.ao[sy, sx] = ao
        c.height[sy, sx] = height


# ================================================================= geometry
def log(B, p0, p1, r0, r1, n, side, end0, end1, phase=0.5, grow=True):
    """One log as a closed prism of *n* sides from *p0* (radius r0) to *p1*
    (r1), its axis within a few degrees of level. *grow* sets the sides
    against the circle from outside, so a flat picture of the round end fits
    inside the polygon and the corners take the dark round it. *side*
    (t, a) maps the skin, t 0..1 down the log and a 0..1 round it from the
    underside; *end0* and *end1* map a corner's position."""
    k = 1.0 / math.cos(math.pi / n) if grow else 1.0
    ax = np.array([p1[i] - p0[i] for i in range(3)], float)
    ax /= np.linalg.norm(ax)
    across = np.cross(ax, (0.0, 0.0, 1.0))
    across /= np.linalg.norm(across)
    up = np.cross(across, ax)
    rings = []
    for p, r in ((p0, r0), (p1, r1)):
        rings.append([tuple(np.array(p, float) + r * k * (
            across * math.sin(a) - up * math.cos(a)))
            for a in (2.0 * math.pi * (i + phase) / n for i in range(n))])
    for i in range(n):
        j = (i + 1) % n
        a, b = (i + phase) / n, (i + 1 + phase) / n
        B.face([rings[0][i], rings[1][i], rings[1][j], rings[0][j]],
               [side(0.0, a), side(1.0, a), side(1.0, b), side(0.0, b)])
    B.face(list(rings[0]), end0)
    B.face(list(reversed(rings[1])), end1)
    return B


def skyline(logs, n, dip=0.45):
    """The top edge over a row of *logs* (x, z, r) in the order they lie, as
    (x, z, log index) points: an arc of *n* points over each log (n = 1, its
    crown alone) and a notch between two, *dip* of the thinner one's radius
    above its axis."""
    out = []
    for k, (x, z, r) in enumerate(logs):
        if n == 1:
            out.append((x, z + r, k))
        else:
            for i in range(n):
                a = math.radians(-50.0 + 100.0 * i / (n - 1))
                out.append((x + r * math.sin(a), z + r * math.cos(a), k))
        if k + 1 < len(logs):
            x2, z2, r2 = logs[k + 1]
            f = r / (r + r2)
            lo = min(z + r, z2 + r2)
            out.append((x + (x2 - x) * f, lo - (1.0 - dip) * min(r, r2), k))
    return out
