# SPDX-License-Identifier: GPL-3.0-or-later

"""What the open basins of a wastewater plant share: their water, their cast
walls and the galvanised steel on them. It adds to scripts/mill_kit.py (the
painters) and scripts/mill_build.py (the solids).

    # facade_atlas.py
    BK.water(c, rect, BK.ID_STILL)
    BK.flecks(c, rect, lambda X, Y: density, BK.ID_FOAM)
    BK.water(c, rect, BK.ID_AERATED); BK.froth(c, rect, lambda X, Y: mat, seed)
    BK.coping(c, y0, h)
    BK.export(ASSET, out_dir, paint())
    # build.py, with K = mill_build.Kit(...)
    at = BK.Place(x, y, bearing)
    parts = BK.walkway(K, at, 0.0, 9.0, 1.9, 1.0, level, grate)
    parts += BK.stair(K, at, 8, 1.5 / 8, 0.26, 0.9, level, grate, flight)

numpy only at import: the solids half is handed the Kit and needs nothing of
Blender's itself. An asset keeps its walls' solids, its layout and its plan.

Water is a closed shell's opaque face that says what the water is, never what
it reflects. It is not glazing: no emission, no weather, and no relief but an
aerated basin's chop.

Material ids 28 to 34 are this kit's; an asset's own stay below 28, the mill
kit's start at 40. The solids take the flat cells of PATCH_SPEC. Every solid is
closed and stands GAP from its neighbours, as mill_build.assemble() asks.
"""

import math
import os

import numpy as np

import atlas
import mill_kit as MK

GAP = 0.002                                     # mill_build.GAP
RAIL_H = 1.10

# ================================================================= materials
(ID_STILL, ID_AERATED, ID_RUNNING, ID_FOAM, ID_GALV, ID_GRATE, ID_BUOY) = range(28, 35)
WATER = (ID_STILL, ID_AERATED, ID_RUNNING)
SURFACE = {ID_STILL: (0.10, 0.0), ID_AERATED: (0.30, 0.0), ID_RUNNING: (0.12, 0.0), ID_FOAM: (0.62, 0.0),
           ID_GALV: (0.48, 0.35), ID_GRATE: (0.62, 0.25), ID_BUOY: (0.55, 0.0)}
FIXED = {ID_STILL: (44, 48, 42), ID_AERATED: (104, 82, 60), ID_RUNNING: (56, 58, 46), ID_FOAM: (160, 146, 122),
         ID_GALV: (158, 162, 163), ID_GRATE: (122, 126, 127), ID_BUOY: (184, 72, 40),
         MK.ID_CONC: (172, 169, 161)}
VARIANTS = {"pale_concrete": MK.WATER["greyed_pine"]}   # the one colour of every basin and tank

# flat cells: name -> (id, shade, ao)
PATCH_SPEC = dict({k: MK.PATCH_SPEC[k] for k in ("conc", "conct", "dark", "steel", "cab", "lamp")},
                  galv=(ID_GALV, 1.0, 1.0), galvd=(ID_GALV, 0.60, 0.75), rubber=(MK.ID_RUBBER, 1.0, 1.0),
                  buoy=(ID_BUOY, 1.0, 1.0))


# ================================================================== painters
def water(c, rect, mid, seed=61, tone=0.07, patch=1.6, ppm=None):
    """Still water over *rect* (x0, x1, y0, y1): one colour, in broad soft
    patches about *patch* metres across, *tone* of its shade apart."""
    c.paint(*rect, mid, 1.0, 1.0, height=0.0)
    sy, sx = c.sl(*rect)
    c.shade[sy, sx] *= 1.0 + tone * np.clip(atlas.noise(c, seed, patch * (ppm or c.ppm) / 2.0)[sy, sx], -2.0, 2.0)


def flecks(c, rect, density, mid=ID_FOAM, size=1.6, seed=62, over=WATER, clump=6.0):
    """Foam or scum afloat: specks about *size* px across in clumps, over
    the share density(X, Y) of the water there, 0..1, X and Y in pixels."""
    sy, sx, Y, X = c.field(*rect)
    n = 0.75 * atlas.noise(c, seed, size)[sy, sx] + 0.66 * atlas.noise(c, seed + 1, size * clump)[sy, sx]
    d = np.clip(density(X, Y), 0.0, 1.0)
    # a share d of a normal field lies over about -0.6 ln(d / (1 - d))
    k = np.clip(d, 1e-6, 1.0 - 1e-6)
    t = np.where(d <= 0.0, 9.0, np.where(d >= 1.0, -9.0, -0.60 * np.log(k / (1.0 - k))))
    hit = (n > t) & np.isin(c.mid[sy, sx], over)
    c.mid[sy, sx][hit] = mid
    c.shade[sy, sx][hit] = 0.72 + 0.20 * np.clip(n[hit] - t[hit], 0.0, 1.4)


def froth(c, rect, mat, seed, ppm=None, cell=1.5, thread=0.10, chop=0.0025, mid=ID_FOAM, over=(ID_AERATED,)):
    """What fine bubbles make of water() of ID_AERATED: where they well up the
    surface is a little paler and clear, and they drive the foam aside into
    soft swirling threads, broken more often than not, between wells of very
    unequal size about *cell* metres apart, *thread* wide at the most.
    *mat*(X, Y), 0..1, X and Y in pixels, is the share of foam gathered there
    besides, as at a wall. *chop* is the ripples' height in metres: export()
    keeps it for the ids left out of its *flat*."""
    from scipy.spatial import cKDTree
    p = ppm or c.ppm
    sy, sx, Y, X = c.field(*rect)
    Y, X = np.broadcast_arrays(Y, X)

    def noise(k, metres):
        return atlas.noise(c, seed * 16 + k, metres * p)[sy, sx]
    rs = np.random.RandomState(seed)
    # turned about by the slow currents first, then ruffled
    x = X / p + 0.24 * cell * noise(0, 0.62) + 0.05 * noise(1, 0.16)
    y = Y / p + 0.24 * cell * noise(2, 0.62) + 0.05 * noise(3, 0.16)
    slow, broad, curd, chops = noise(4, 0.45), noise(7, 1.5), noise(5, 0.05), noise(6, 0.10)
    # mostly finer than a pixel, so that foam thins out softly and not in crumbs
    fine = 0.35 * curd + 0.94 * rs.standard_normal(x.shape).astype(np.float32)

    def wells(size):
        """Metres to the nearest well, and past it to the border with the next."""
        x0, x1, y0, y1 = (v / p for v in rect)
        n = int((x1 - x0 + 2 * size) * (y1 - y0 + 2 * size) / size ** 2)
        q = np.stack([rs.uniform(x0 - size, x1 + size, n), rs.uniform(y0 - size, y1 + size, n)], 1)
        d, _i = cKDTree(q).query(np.stack([x.ravel(), y.ravel()], 1).astype(np.float32), k=2, workers=-1)
        return d[:, 0].reshape(x.shape), (d[:, 1] - d[:, 0]).reshape(x.shape)
    near, edge = wells(cell)
    _n, small = wells(0.45 * cell)
    here = 0.18 + 0.82 * atlas.smoothstep(-1.1, 1.5, slow + 0.25 * broad)     # how much of a border is foam at all
    line = 0.52 * here * np.exp(-(edge / (thread * (0.25 + 0.65 * here))) ** 1.3)
    haze = 0.09 * here * np.exp(-(edge / (4.0 * thread)) ** 1.5) + 0.015
    lace = 0.20 * (1.1 - here) * np.exp(-(small / (0.45 * thread)) ** 1.3)
    # in a gathered mat the wells still show, as thinner foam
    m = np.clip(mat(X, Y) * (0.42 + 0.50 * np.exp(-(edge / (0.32 * cell)) ** 1.5) + 0.22 * here + 0.07 * curd), 0.0, 1.0)
    share = 1.0 - (1.0 - line) * (1.0 - haze) * (1.0 - lace) * (1.0 - m)
    well = np.exp(-(near / (0.45 * cell)) ** 2)
    wet = np.isin(c.mid[sy, sx], over)
    c.shade[sy, sx] *= np.where(wet, 0.96 + 0.08 * well + 0.05 * here + 0.02 * chops, 1.0)
    # fine is a normal field: over the threshold with probability share
    k = np.clip(share, 1e-6, 1.0 - 1e-6)
    hit = wet & (fine > np.where(share < 0.02, 9.0, -0.60 * np.log(k / (1.0 - k))))
    c.mid[sy, sx][hit] = mid
    c.shade[sy, sx][hit] = (0.84 + 0.14 * share + 0.04 * curd)[hit]
    c.height[sy, sx] += np.where(wet, p / c.ppm * chop * (chops + 1.5 * well), 0.0)


def coping(c, y0, h, track=None, seed=71, ppm=64.0):
    """A wall's top as a full-width band wrapping in U, V across it: cast
    lengths of 2 m, paler than the wall; *track* (from, to) in metres is the
    strip a carriage's wheels keep dark and smooth."""
    c.paint(0, c.size, y0 - MK.PAD, y0 + h + MK.PAD, MK.ID_CONC, 1.16, 1.0, height=0.0)
    for i in range(8):
        x = i * 128.0
        c.mul(x, x + 128, y0 - MK.PAD, y0 + h + MK.PAD, 1.0 + 0.07 * (float(atlas.hash_unit(seed, i)) - 0.5))
        for a, b in ((x, x + 0.8), (x + 127.2, x + 128)):
            c.mul(a, b, y0 - MK.PAD, y0 + h + MK.PAD, 0.74, ao=0.8)
    if track:
        a, b = (y0 + v * ppm for v in track)
        c.mul(0, c.size, a, b, 0.80)
        c.mul(0, c.size, a + 2.0, b - 2.0, 0.92)


def wet_wall(c, y0, h, z_water, ppm=64.0):
    """The inside of a wall as a full-width band, V up from its foot: dark
    and damp for a hand's breadth over the water *z_water* metres up, pale
    above. Call green() on it once the canvas has its weather."""
    c.paint(0, c.size, y0 - MK.PAD, y0 + h + MK.PAD, MK.ID_CONC, 0.96, 0.95, height=0.0)
    sy, sx, Y, X = c.field(0, c.size, y0 - MK.PAD, y0 + h + MK.PAD)
    edge = y0 + (z_water + 0.10) * ppm + 1.6 * atlas.noise(c, 72, 14.0)[sy, sx]
    c.shade[sy, sx] *= 1.0 - 0.42 * atlas.smoothstep(edge + 1.5, edge - 1.5, Y)
    c.ao[sy, sx] *= 0.80 + 0.20 * np.clip((Y - y0) / h, 0.0, 1.0)
    for i in range(8):
        for a, b in ((i * 128.0, i * 128.0 + 0.8), (i * 128.0 + 127.2, i * 128.0 + 128.0)):
            c.mul(a, b, y0 - MK.PAD, y0 + h + MK.PAD, 0.76, ao=0.8)


def green(w, y0, z_water, ppm=64.0):
    """The algae line on a wet_wall(), into weathering.Weather *w*."""
    w.add("G", 0, w.c.size, y0 - MK.PAD, y0 + (z_water + 0.13) * ppm,
          lambda Y, X, nz: 0.45 * np.clip(1.2 - (Y - y0) / ppm / (z_water + 0.13), 0.0, 1.0)
          * (0.5 + 0.5 * nz("blotch")), (MK.ID_CONC,))


def grating(c, r, across=1.0):
    """A walkway's grating from above, U along it: panels *across* metres
    long between bearing bars, too fine a mesh to be seen as holes."""
    x, y, w, h, p = r
    c.paint(*MK.bled(r), ID_GRATE, 0.95, 0.9, height=0.0)
    sy, sx, Y, X = c.field(*MK.bled(r))
    c.shade[sy, sx] *= 0.94 + 0.06 * np.cos((X - x) / p / 0.10 * 2.0 * np.pi)
    k = int(math.ceil(w / p / across))
    for i in range(k + 1):
        a = x + i * across * p
        if a < x + w + 1:
            c.paint(a - 1.0, a + 1.0, y - MK.PAD, y + h + MK.PAD, ID_GALV, 0.92, 1.0, height=0.004)
            c.mul(a + 1.0, a + 1.8, y - MK.PAD, y + h + MK.PAD, 0.70)
    for a, b in ((y - MK.PAD, y + 1.6), (y + h - 1.6, y + h + MK.PAD)):
        c.paint(x - MK.PAD, x + w + MK.PAD, a, b, ID_GALV, 0.95, 1.0, height=0.004)


def treads(c, r, n):
    """A flight from above as one picture, *n* treads up V with the dark
    between them: what a far tier's plain slab shows."""
    x, y, w, h, p = r
    c.paint(*MK.bled(r), ID_GRATE, 0.95, 0.9, height=0.0)
    for i in range(n):
        z = y + i * h / n
        c.mul(x - MK.PAD, x + w + MK.PAD, z, z + 0.24 * h / n, 0.42, ao=0.7)
        c.paint(x - MK.PAD, x + w + MK.PAD, z + 0.24 * h / n, z + 0.24 * h / n + 1.4, ID_GALV, 1.0, 1.0)
    for a, b in ((x - MK.PAD, x + 2.5), (x + w - 2.5, x + w + MK.PAD)):
        c.paint(a, b, y - MK.PAD, y + h + MK.PAD, ID_GALV, 0.95, 1.0)


def export(asset, out_dir, c, variants=None, surface={}, fixed={}, emit=None, flat=WATER,
           dusty=(MK.ID_CONC, ID_GALV, ID_GRATE, MK.ID_STEEL, MK.ID_CAB)):
    """mill_kit.export() for an asset with water and no glass: water keeps
    its own roughness, as the kit's uneven sheen would leave its band. The
    normal map leaves the ids of *flat* without relief. The emission mask
    holds the lamps."""
    os.makedirs(out_dir, exist_ok=True)
    cav = atlas.cavity(c, radius_px=1.5, depth_m=0.012)
    c.weather.dust(cav, dusty, amount=0.10)
    rough = 0.04 * atlas.noise(c, 13, 20.0)
    rough[np.isin(c.mid, (MK.ID_LAMP,))] = 0.0
    rough[np.isin(c.mid, WATER)] *= 0.2
    path = os.path.join(out_dir, asset)
    out = [atlas.save(atlas.orm(c, {**MK.SURFACE, **SURFACE, **surface}, rough, 0.4 * cav), path + "_orm.png"),
           atlas.save(atlas.normal_map(c, flat_ids=flat), path + "_normal.png"),
           atlas.save(atlas.emission_colours(c, emit or MK.EMIT), path + "_emission.png")]
    for v, palette in (variants or VARIANTS).items():
        rgb = atlas.albedo(c, MK.lut(palette, {**FIXED, **fixed}), grime=0.12 * cav)
        out.append(atlas.save(rgb, "%s_albedo_%s.png" % (path, v)))
    return out


# =================================================================== solids
class Place:
    """A part's own frame on the plan: u ahead along bearing *az* (degrees
    from +x), v to the left of it, z the build frame's height."""

    def __init__(self, x=0.0, y=0.0, az=0.0):
        self.x, self.y, self.az = x, y, az
        self.c, self.s = math.cos(math.radians(az)), math.sin(math.radians(az))

    def P(self, u, v, z):
        return self.x + u * self.c - v * self.s, self.y + u * self.s + v * self.c, z

    def at(self, u, v, turn=0.0):
        """Another frame, its origin at (u, v) of this one, turned by *turn*."""
        x, y, _z = self.P(u, v, 0.0)
        return Place(x, y, self.az + turn)

    def uv(self, co):
        x, y = co[0] - self.x, co[1] - self.y
        return x * self.c + y * self.s, y * self.c - x * self.s

    def over(self, r, u0, v0, turn=False):
        """Region *r* (x, y, w, h, px a metre) laid flat with its lower-left
        corner at (u0, v0), U along u; *turn*: V along u, U against v."""
        x, y, w, _h, p = r

        def f(co):
            u, v = self.uv(co)
            return (x + w - (v - v0) * p, y + (u - u0) * p) if turn else (x + (u - u0) * p, y + (v - v0) * p)
        return f

    def box(self, K, u0, u1, v0, v1, z0, z1, sides, top=None, bottom=None):
        return K.extrude([(u0, v0), (u1, v0), (u1, v1), (u0, v1)], self.P, z0, z1, sides,
                         bottom or top or sides, top or sides)


def rail(K, at, a, b, level, inward=1.0, step=1.5, h=RAIL_H, ends=(True, True), foot=0.0, cut=(0.0, 0.0)):
    """A straight railing between the (u, v, z) points *a* and *b* that are
    walked on, level or on a slope: a top rail, a knee rail on the posts'
    *inward* side (+1: toward +v of a rail along u; its left) and posts at
    most about *step* apart, on something *foot* above the walking line.
    *ends* False leaves out a post where the next run brings one, and *cut*
    stops the knee rail that far short of an end, where it would meet the
    next run's. From tier 2 the top rail alone."""
    out, g = [], K.P("galv")
    (ua, va, za), (ub, vb, zb) = a, b
    n = math.hypot(ub - ua, vb - va)
    side = (-(vb - va) / n * inward, (ub - ua) / n * inward)

    def q(t, z, off=0.0):
        return at.P(ua + (ub - ua) * t + side[0] * off, va + (vb - va) * t + side[1] * off, za + (zb - za) * t + z)
    w = 0.06
    out.append(K.bar(q(0, h - w / 2), q(1, h - w / 2), w, w, g, sides=4 if level == 0 else 3))
    if level > 1:
        return out
    out.append(K.bar(q(cut[0] / n, 0.56, 0.055), q(1 - cut[1] / n, 0.56, 0.055), 0.045, 0.045, g, sides=3))
    m = max(1, int(math.ceil(n / (step * (1 + level)) - 0.05)))
    drop = 0.05 * abs(zb - za) / n              # a sloping rail's underside over a post's own width
    for i in range(m + 1):
        if (i == 0 and not ends[0]) or (i == m and not ends[1]):
            continue
        t = min(max(i / m, 0.035 / n), 1.0 - 0.035 / n)
        lo, hi = q(t, foot + GAP + drop * (foot == 0.0)), q(t, h - w - 0.004 - drop)
        if level == 0:
            out.append(K.bar(lo, hi, 0.05, 0.05, g, up=(at.c, at.s, 0.0), sides=3))
        else:
            out.append(K.thin(lo, hi, 0.05, "galv"))
    return out


def walkway(K, at, u0, u1, z, w, level, grate, rails=(1, -1), depth=0.34, end=False, inset=(0.0, 0.0)):
    """A bridge or a walkway along u, *w* clear and its deck at *z*: two
    girders, *depth* under the deck and 0.10 over it as toe boards, a grating
    *grate* (an atlas region) between them, and a railing on the girders of
    the sides *rails* (+1 left, -1 right), *inset* short of either end;
    *end* closes u0 with one across."""
    g, d = K.P("galv"), K.P("galvd")
    top = at.over(grate, u0, -w / 2)
    kick, t, e = 0.10, 0.10, w / 2 + 0.05
    out = []
    if level < 3:
        for s in (1, -1):
            v = sorted((s * w / 2, s * (w / 2 + t)))
            out.append(at.box(K, u0, u1, *v, z - depth, z + kick, g, g, d))
        out.append(at.box(K, u0, u1, -w / 2 + GAP, w / 2 - GAP, z - 0.05, z, g, top, d))
    else:
        out.append(at.box(K, u0, u1, -w / 2 - t, w / 2 + t, z - depth, z + kick / 2, g, top, d))
    a, b = u0 + inset[0], u1 - inset[1]
    for s in rails:
        out += rail(K, at, (a, s * e, z), (b, s * e, z), level, -s, foot=kick)
    if end and level < 3:
        m = e - 0.03 - GAP                      # between the two side rails
        out += rail(K, at, (a + 0.04, -m, z), (a + 0.04, m, z), level, -1.0, step=9.0, ends=(False, False),
                    cut=(0.05, 0.05))
    return out


def stair(K, at, n, rise, going, w, level, grate, flight, landing=1.0, side=-1, end=True):
    """A straight open steel stair of *n* risers that climbs along u from
    its foot at u = 0, middle v = 0, *w* clear, up to a landing *landing*
    long at n * rise on four legs. Railed along *side* (-1: the right going
    up) and, with *end*, across the landing's far end. *grate* is the
    landing's and the treads' atlas region, *flight* the far tiers' picture
    of the flight. Its outside is w / 2 + 0.052 from the middle."""
    g, d = K.P("galv"), K.P("galvd")
    s, run, H, deep = rise / going, (n - 1) * going, n * rise, 0.27
    e, out = w / 2 + 0.052, []
    section = [(0.0, 0.0), (max(deep - rise, 0.02) / s, 0.0), (run - GAP, H - deep), (run - GAP, H - GAP), (0.0, rise)]

    def lie(p, q, a):
        return at.P(p, a, q)
    if level < 2:
        for a, b in ((-e, -w / 2 - GAP), (w / 2 + GAP, e)):
            out.append(K.extrude(section, lie, a, b, g, g))
        for i in range(1, n):
            z = i * rise
            out.append(at.box(K, (i - 1) * going + 0.004, i * going + 0.02, -w / 2, w / 2, z - 0.04, z, g,
                              at.over(grate, (i - 1) * going, -w / 2), d))
    else:
        out.append(K.extrude(section, lie, -e, e, [d, d, g, at.over(flight, 0.0, -w / 2, turn=True), g], g))
    out.append(at.box(K, run + 0.022, run + landing, -e, e, H - 0.16, H, g, at.over(grate, run, -w / 2), d))
    for u in (run + 0.10, run + landing - 0.06):
        for v in (-e + 0.05, e - 0.05):
            if level < 3 or v * side > 0.0:     # the last tier has the two on the railed side
                if level < 2:
                    out.append(at.box(K, u - 0.04, u + 0.04, v - 0.04, v + 0.04, 0.0, H - 0.16 - GAP, g))
                else:
                    out.append(K.thin(at.P(u, v, 0.0), at.P(u, v, H - 0.16 - GAP), 0.09, "galv"))
    if side:
        v = side * (e - 0.03)
        out += rail(K, at, (0.10, v, rise + 0.10 * s), (run - 0.01, v, H - 0.01 * s), level, -side, step=1.1,
                    ends=(True, False))
        out += rail(K, at, (run + 0.03, v, H), (run + landing, v, H), level, -side, step=9.0)
        if end:
            a, b = sorted((v - side * 0.032, -side * (e - 0.03)))
            out += rail(K, at, (run + landing - 0.03, a, H), (run + landing - 0.03, b, H), level, 1.0, step=9.0,
                        ends=(side > 0, side < 0), cut=(0.05 * (side < 0), 0.05 * (side > 0)))
    return out


def lamp_post(K, at, u, v, z, h, level, reach=0.42):
    """A slim post on (u, v) from *z*, *h* high, with one flat lamp that
    leans out along u: lit below and round its edge, where a raised camera
    sees it."""
    g, m = K.P("galv"), K.P("lamp")
    foot, head = at.P(u, v, z), at.P(u, v, z + h)
    post = K.bar(foot, head, 0.07, 0.07, g, up=(at.c, at.s, 0.0), sides=4 if level == 0 else 3) \
        if level < 2 else K.thin(foot, head, 0.08, "galv")
    return [post, at.box(K, u - 0.08, u + reach, v - 0.10, v + 0.10, z + h + GAP, z + h + 0.09, m, g, m)]


def pipe_run(K, at, path, r, level, collar=(True, True), patch="galv"):
    """A steel pipe of radius *r* along the (u, v, z) points *path*, with a
    flange at either end where *collar* says so."""
    n = (12, 8, 5, 3)[level]
    p = [np.array(at.P(*q)) for q in path]
    out = []
    for end, (a, b) in enumerate(((0, 1), (-1, -2))):
        if collar[end] and level < 2:
            d = (p[b] - p[a]) / np.linalg.norm(p[b] - p[a])
            out.append(K.pipe([tuple(p[a]), tuple(p[a] + d * 0.035)], r + 0.055, n, K.P(patch)))
            p[a] = p[a] + d * (0.035 + GAP)
    out.append(K.pipe([tuple(q) for q in p], r, n, K.P(patch)))
    return out


def valve(K, at, u, v, z, r, level):
    """A gate valve in a level pipe along u, its middle at (u, v, z): the
    body, 0.26 long, its stem and its wheel."""
    e = r + 0.06
    out = [at.box(K, u - 0.13, u + 0.13, v - e, v + e, z - e, z + e, K.P("steel"))]
    if level < 2:
        t = z + e + GAP
        x, y, _z = at.P(u, v, 0.0)
        out.append(K.bar((x, y, t), (x, y, t + 0.32), 0.05, 0.05, K.P("galv"), up=(at.c, at.s, 0.0), sides=3))
        out.append(K.turned(x, y, [(0.17, t + 0.32 + GAP), (0.17, t + 0.36)], (12, 8)[level], [K.P("dark")],
                            K.P("dark"), K.P("dark"), smooth=False))
    return out


def lifebuoy(K, at, u, v, z, level, r=0.36):
    """A lifebuoy hung upright on a railing, in the plane across v; the last
    tier has a plate of its area, which keeps the spot of colour."""
    if level == 3:
        e = 0.66 * r
        return [at.box(K, u - e, u + e, v - 0.03, v + 0.03, z - e, z + e, K.P("buoy"))]
    n = (14, 8, 6)[level]
    ring = [(r * math.cos(a), r * math.sin(a)) for a in (2.0 * math.pi * (i + 0.5) / n for i in range(n))]
    B = K.hoop(ring, 0.045, 0.12, 0.09, K.P("buoy"), sides=4)
    for q in B.bm.verts:
        q.co = at.P(u + q.co.x, v + q.co.z, z + q.co.y)
    return [B]
