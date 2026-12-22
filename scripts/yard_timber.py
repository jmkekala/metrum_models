# SPDX-License-Identifier: GPL-3.0-or-later

"""The kit the small timber yard props of props/yard/ are built with.

A shed, a deck, a sandbox, a table: each is a handful of boards, posts and
panels, painted and joined alike. What describes one prop (its dimensions,
its regions, its artwork, its parts) stays with the asset; what they share
lives here, in two halves.

The texture half (numpy alone at import; run by an asset's <name>_atlas.py):

    Sheet           the atlas layout: "strips", one per kind of board, which
                    run the sheet's full width and wrap in U, V round the
                    board's section; "rects", shelf-packed above them, for a
                    face with artwork of its own; and flat "patches"
    boards()        a face of parallel boards: decking with dark gaps,
                    cladding with grooves or laps, vertical or horizontal
    strip(), strips()   the wrapping strips: grain, knots, soft arrises
    board()         one raised board on a face: a casing, a corner board
    wear()          paint worn through to the grey timber along arrises
    weather_strips()    the strips' moderate weather
    run()           an atlas script's command line: `export` writes one
                    albedo per variant, the ORM and the normal map; `check`

The mesh half (inside Blender only; used by an asset's build.py):

    Kit             the solids, their UVs on a Sheet: board() a sawn length
                    between two points, tube(), loft() rings stitched one to
                    the next (a tub, a bucket, a frame of square rings),
                    turned() a solid of revolution, extrude() any polygon, box()
    Prop            an asset_build.Asset for a yard piece: build_lod() from
                    the asset's parts(level), facts(), views and main()

An atlas script names ASSET, SHEET, VARIANTS, DEFAULT_VARIANT, FIXED,
SURFACE, paint(ss) and check_layout(); a build.py then reads

    import varasto_lauta_atlas as L
    P = yard_timber.Prop(HERE, L, parts, footprint)
    K = P.kit
    def parts(level):
        return [K.board("post", (0, 0, 0), (0, 0, 0.9), (0, -1, 0)), ...]
    if __name__ == "__main__":
        P.main()

parts() returns closed solids (shell_build Builders). Each stays a solid of
its own and may run a little way into its neighbour, as a leg does into a
table top; Fuse([...]) unions a group into one solid first, for walls and a
roof, whose buried faces would otherwise be large. No two solids may share a
vertex: welded, they would meet on an edge with four faces.
"""

import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import atlas  # noqa: E402

WORN = (132, 126, 116)         # bare outdoor timber gone grey, sRGB
KNOT_CELL = 0.5                # metres of board per possible knot


# ================================================================== layout
class Sheet:
    """An atlas layout computed from sizes in metres.

    strips   name -> (W, T, id): a board's section and its material id. The
             strip's rows run round the section: face W, edge T, back W,
             edge T. It wraps in U, so a board may start anywhere along it.
             T = 0 is a face-only band (a hem, a skirting), W tall.
    rects    name -> (width, height) in metres, a unique region.
    patches  names of flat 8 px cells (end grain, undersides).
    """

    PATCH = 8

    def __init__(self, strips, rects, patches, size=512, ppm=64.0, gap=5):
        self.size, self.ppm, self.gap = size, float(ppm), gap
        self.strips = dict(strips)
        self.rects, self.patches, self.rows = {}, {}, {}
        y = gap - 1
        for name, (w, t, _) in self.strips.items():
            h = math.ceil(self.m(2 * (w + t) if t else w))
            self.rows[name] = (y, h)
            y += h + gap
        self.strip_top = y
        x, row = gap, 0
        for name in patches:
            if x + self.PATCH + gap > size:
                x, y = gap, y + self.PATCH + gap
            self.patches[name] = (x, y, self.PATCH, self.PATCH)
            x, row = x + self.PATCH + gap, self.PATCH
        if row:
            y += row + gap
        # shelves, tallest first; a rect joins the first shelf with room
        shelves = []
        for name, (w, h) in sorted(rects.items(), key=lambda r: (-r[1][1], -r[1][0], r[0])):
            pw, ph = math.ceil(self.m(w)), math.ceil(self.m(h))
            for s in shelves:
                if s[0] + pw + gap <= size and ph <= s[2]:
                    break
            else:
                s = [gap, y, ph]
                shelves.append(s)
                y += ph + gap
            self.rects[name] = (s[0], s[1], pw, ph)
            s[0] += pw + gap
        self.used = y

    def m(self, v):
        """Metres to pixels."""
        return v * self.ppm

    def problems(self):
        """What is wrong with the layout, as messages (none: sound)."""
        out = atlas.region_problems({**self.rects, **self.patches}, self.size, edge=2,
                                    gap=self.gap - 1, bands_top=self.strip_top - self.gap,
                                    band_gap=self.gap - 1)
        if self.used > self.size:
            out.append("the layout needs %d rows of %d" % (self.used, self.size))
        return out

    # -------------------------------------------------------- UVs, in pixels
    def patch_uv(self, name):
        x, y, w, h = self.patches[name]
        c = (x + w / 2.0, y + h / 2.0)
        return lambda co: c

    def rect_uv(self, name, u, v):
        """A mapping onto rect *name*: *u(co)* and *v(co)* in metres from its
        lower left corner."""
        x, y, _, _ = self.rects[name]
        return lambda co: (x + self.m(u(co)), y + self.m(v(co)))

    def strip_uv(self, name, u, v):
        """The same onto a strip: *u* metres along, *v* metres round it."""
        y, _ = self.rows[name]
        return lambda co: (self.m(u(co)), y + self.m(v(co)))

    def faces(self, name):
        """A strip's faces as (y0, y1) rows: face, edge, back, edge."""
        w, t, _ = self.strips[name]
        y = float(self.rows[name][0])
        out = []
        for d in ((w, t, w, t) if t else (w,)):
            out.append((y, y + self.m(d)))
            y += self.m(d)
        return out


# ================================================================ painting
def _knots(L, k, across, width, seed, ppm):
    """Darkening of small elliptical knots, per sample: *L* px along board
    *k*, *across* px over its *width* px. At most one per KNOT_CELL."""
    cell = KNOT_CELL * ppm
    j = np.floor(L / cell).astype(np.int64)
    here = atlas.hash_unit(j, k, seed, 1) < 0.5
    lc = (j + 0.2 + 0.6 * atlas.hash_unit(j, k, seed, 2)) * cell
    ac = (0.25 + 0.5 * atlas.hash_unit(j, k, seed, 3)) * width
    r = (0.007 + 0.008 * atlas.hash_unit(j, k, seed, 4)) * ppm
    d = np.hypot((L - lc) / 1.6, across - ac) / r
    return np.where(here, np.exp(-d ** 2), 0.0)


def _grain(c, sl, along, seed, amount):
    lo, hi = 0.4, 14.0
    n = atlas.noise(c, seed, *((hi, lo) if along == "u" else (lo, hi)))[sl]
    return 1.0 + amount * n


def boards(c, rect, mid, width, gap=0.006, along="u", seed=0, phase=0.0, gap_mid=None,
           gap_depth=0.010, crown=0.003, lap=0.0, tone=0.12, grain=0.05, knots=0.35,
           gap_ao=0.6, screws=()):
    """A face of parallel boards over the pixel rect (x, y, w, h).

    Boards *width* metres wide run along U or V, *gap* metres apart, the
    first starting *phase* metres before the rect's edge. *gap_mid* paints
    the gaps as another material (the dark under a deck); without it a gap
    is a groove *gap_depth* deep in the boards' own paint. *lap* raises each
    board's lower edge that much over the one below: lapped cladding.
    *crown* rounds the arrises. *screws* are positions in metres along the
    boards where each carries a pair of screw heads.
    """
    x0, y0, w, h = rect
    sy, sx, Y, X = c.field(x0, x0 + w, y0, y0 + h)
    if Y.size == 0:
        return
    p = c.ppm
    across, run = (Y - y0, X) if along == "u" else (X - x0, Y)
    across = across + phase * p
    pitch, bw = (width + gap) * p, width * p
    k = np.floor(across / pitch).astype(np.int64)
    t = across - k * pitch
    joint = t > bw
    s = 1.0 - tone / 2.0 + tone * atlas.hash_unit(k, seed)
    s = s * _grain(c, (sy, sx), along, seed + 1, grain)
    s = s * (1.0 - knots * _knots(run, k, t, bw, seed, p))
    edge = np.clip(np.minimum(t, bw - t) / 0.5, 0.0, 1.0)
    hgt = crown * edge + lap * (1.0 - t / pitch)
    c.mid[sy, sx] = np.where(joint, mid if gap_mid is None else gap_mid, mid)
    c.shade[sy, sx] = np.where(joint, 0.9 if gap_mid is None else 1.0, s).astype(np.float32)
    c.height[sy, sx] = np.where(joint, -gap_depth, hgt).astype(np.float32)
    ao = np.where(joint, gap_ao, 1.0)
    if lap:
        # the shadowed line under each board's lower edge
        ao = np.minimum(ao, np.where(bw - t < 0.7, 0.75, 1.0))
    c.ao[sy, sx] = ao.astype(np.float32)
    for u in screws:
        q = u * p + (x0 if along == "u" else y0)
        near = np.abs(run - q)
        for e in (0.2, 0.8):
            hit = np.hypot(near, t - e * bw) < 0.006 * p
            c.shade[sy, sx][hit] *= 0.6


def strip(c, sheet, name, seed=0, tone=0.06, grain=0.06, knots=0.4, arris=0.003):
    """One board's wrapping strip: each face toned, grained along U, with
    knots on the wide faces and soft arrises."""
    mid = sheet.strips[name][2]
    n = c.size
    y0, h = sheet.rows[name]
    c.paint(0, n, y0, y0 + h, mid=mid, shade=1.0, ao=1.0, height=0.0)
    for k, (a, b) in enumerate(sheet.faces(name)):
        sy, sx, Y, X = c.field(0, n, a, b)
        if Y.size == 0:
            continue
        s = 1.0 - tone / 2.0 + tone * atlas.hash_unit(k, seed)
        s = s * _grain(c, (sy, sx), "u", seed + 11, grain)
        if k % 2 == 0:
            s = s * (1.0 - knots * _knots(X, np.full(Y.shape, k, np.int64), Y - a, b - a,
                                          seed, c.ppm))
        c.shade[sy, sx] = s.astype(np.float32)
        c.height[sy, sx] = (arris * np.clip(np.minimum(Y - a, b - Y) / 0.6, 0.0, 1.0)
                            ).astype(np.float32)


def strips(c, sheet, seed=100, plain=(), **kw):
    """Every strip of *sheet* but those in *plain*, each with its own grain."""
    for k, name in enumerate(sheet.strips):
        if name not in plain:
            strip(c, sheet, name, seed + 17 * k, **kw)


def board(c, x0, x1, y0, y1, mid, h=0.020, soft=0.6, axes="xy", shade=1.0, seed=None):
    """One raised board on a face, in pixels: casing, corner board, batten.
    With *seed* its grain runs along the longer side."""
    c.paint(x0, x1, y0, y1, mid=mid, shade=shade, ao=1.0)
    c.bevel(x0, x1, y0, y1, h, soft, axes=axes)
    if seed is not None:
        sl = c.sl(x0, x1, y0, y1)
        c.shade[sl] *= _grain(c, sl, "u" if x1 - x0 > y1 - y0 else "v", seed, 0.03)


def wear(c, x0, x1, y0, y1, mids, worn, amount=0.5, seed=900, edge=None):
    """Paint worn through on boards along U: samples of *mids* turn to id
    *worn* where a streaky noise passes a threshold set by *amount* (0..1).
    With *edge* metres the wear keeps to that distance of the rect's top and
    bottom rows, a ledge's arrises."""
    sy, sx, Y, X = c.field(x0, x1, y0, y1)
    if Y.size == 0:
        return
    n = atlas.noise(c, seed, 9.0, 0.45)[sy, sx] + 0.6 * atlas.noise(c, seed + 1, 1.5, 0.3)[sy, sx]
    limit = np.full(Y.shape, 2.6 - 2.2 * amount, np.float32)
    if edge is not None:
        d = np.minimum(Y - y0, y1 - Y) / (edge * c.ppm)
        limit += 2.5 * np.clip(d, 0.0, 1.0)
    hit = (n > limit) & np.isin(c.mid[sy, sx], mids)
    c.mid[sy, sx][hit] = worn
    c.height[sy, sx][hit] -= 0.0005


def end_grain(c, sheet, name, mid, shade=0.85, ao=1.0):
    """A flat patch for a board's sawn end, or any face of one colour."""
    atlas.paint_patches(c, sheet.patches, {name: (mid, shade, ao)})


def weather_strips(w, sheet, names=None, sun=0.12, dirt=0.05):
    """Moderate weather on the strips: the first face, which Kit.board()
    turns up or out, bleached by the sun, a little dirt on all."""
    n = sheet.size
    for name in names or sheet.strips:
        ids = (sheet.strips[name][2],)
        y, h = sheet.rows[name]
        a, b = sheet.faces(name)[0]
        w.add("F", 0, n, a, b, lambda Y, X, nz: sun * (0.5 + 0.5 * nz("big")), ids)
        w.add("D", 0, n, y, y + h, lambda Y, X, nz: dirt * (0.4 + 0.6 * nz("blotch")), ids)


# ================================================================== export
def lut(L, variant):
    t = np.zeros((256, 3), np.float32)
    for table in (L.FIXED, L.VARIANTS[variant]):
        for i, col in table.items():
            t[i] = col
    return t


def export(L, out_dir, ss=atlas.SS):
    """The asset's maps: one albedo per variant, one ORM, one normal map.
    An optional L.GLASS id is painted by glazing.rooms(), L.CLEAN ids take
    no cavity dust."""
    problems = L.check_layout()
    if problems:
        raise ValueError("%s layout: %s" % (L.ASSET, "; ".join(problems)))
    c = L.paint(ss)
    glass = getattr(L, "GLASS", None)
    clean = set(getattr(L, "CLEAN", ())) | ({glass} if glass is not None else set())
    cav = atlas.cavity(c, radius_px=1.0, depth_m=0.006)
    if c.weather is not None:
        c.weather.dust(cav, tuple(i for i in L.SURFACE if i not in clean), amount=0.12)
    rough = 0.03 * atlas.noise(c, 13, 6.0)
    maps = {"orm": atlas.orm(c, L.SURFACE, rough, 0.4 * cav),
            "normal": atlas.normal_map(c, flat_ids=() if glass is None else (glass,))}
    for v in L.VARIANTS:
        rgb = atlas.albedo(c, lut(L, v), grime=0.15 * cav)
        if glass is not None:
            import glazing
            rgb = glazing.rooms(atlas.coverage(c, glass) >= 0.5, rgb)
        maps["albedo_" + v] = rgb
    os.makedirs(out_dir, exist_ok=True)
    return [atlas.save(arr, os.path.join(out_dir, "%s_%s.png" % (L.ASSET, key)))
            for key, arr in maps.items()]


def run(L, here):
    """The command line of an atlas script (module object *L*)."""
    if sys.argv[1:] == ["export"]:
        for p in export(L, os.path.join(here, "export")):
            print(p)
    elif sys.argv[1:] == ["check"]:
        print(L.check_layout() or "layout ok: %d of %d rows" % (L.SHEET.used, L.SHEET.size))
    else:
        print(L.__doc__)


# ========================================================== the mesh half
def _add(*vs):
    return tuple(sum(c) for c in zip(*vs))


def _mul(v, k):
    return tuple(c * k for c in v)


def _dot(a, b):
    return sum(x * y for x, y in zip(a, b))


def _cross(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def _unit(v):
    n = math.sqrt(_dot(v, v))
    return tuple(c / n for c in v)


class Fuse(list):
    """A group of solids for Prop.build_lod() to union into one."""


class Kit:
    """Closed solids with their UVs on one Sheet. Every method returns a new
    shell_build Builder. Points are build-frame metres."""

    def __init__(self, sheet):
        import shell_build
        self.SB, self.sheet = shell_build, sheet

    def new(self):
        return self.SB.Builder(self.sheet.size)

    def patch(self, name):
        return self.sheet.patch_uv(name)

    @staticmethod
    def start(a, b):
        """Where along its strip a board begins: from its position alone, so
        a board keeps its grain from tier to tier and its neighbours differ."""
        q = [int(round(200 * v)) for v in _add(a, b)]
        return 0.25 * int(32 * float(atlas.hash_unit(*q)))

    def board(self, strip, a, b, face, W=None, T=None, cuts=(None, None), end="end",
              u=None, taper=1.0):
        """A sawn length from *a* to *b*, the middles of its ends.

        *face* is the direction its first wide face looks (made square to
        the length); W and T default to the strip's section, and another
        size stretches the strip round it. *cuts* are the end planes'
        normals, None for a square cut; *end* the end faces' patch. *taper*
        scales W at *b*.
        """
        sw, st, _ = self.sheet.strips[strip]
        W, T = W or sw, T or st
        eL = _unit(_add(b, _mul(a, -1.0)))
        eT = _unit(_add(face, _mul(eL, -_dot(face, eL))))
        eW = _cross(eT, eL)
        length = math.sqrt(_dot(*[_add(b, _mul(a, -1.0))] * 2))
        u0 = self.start(a, b) if u is None else u
        # round the section: the face's two corners first
        sec = [(-0.5, 0.5), (0.5, 0.5), (0.5, -0.5), (-0.5, -0.5)]
        vs = [0.0, sw, sw + st, 2 * sw + st, 2 * (sw + st)]
        rows = []
        for j, (p, cut) in enumerate(((a, cuts[0]), (b, cuts[1]))):
            n = eL if cut is None else cut
            k = taper if j else 1.0
            ring = []
            for fw, ft in sec:
                off = _add(_mul(eW, fw * W * k), _mul(eT, ft * T))
                s = -_dot(off, n) / _dot(eL, n)
                ring.append((_add(p, off, _mul(eL, s)), j * length + s))
            rows.append(ring)
        y0 = self.sheet.rows[strip][0]
        m = self.sheet.m
        B = self.new()
        for i in range(4):
            i2 = (i + 1) % 4
            quad = [(rows[0][i], vs[i]), (rows[0][i2], vs[i + 1]),
                    (rows[1][i2], vs[i + 1]), (rows[1][i], vs[i])]
            B.face([q[0] for q, _ in quad], [(m(u0 + q[1]), y0 + m(v)) for q, v in quad])
        for ring in rows:
            B.face([q[0] for q in ring], self.patch(end))
        return B

    def box(self, x0, x1, y0, y1, z0, z1, sides, top, bottom):
        """shell_build.box() on a new Builder; UV functions, or patch names."""
        def fn(v):
            return self.patch(v) if isinstance(v, str) else v
        sides = [fn(s) for s in sides] if isinstance(sides, (list, tuple)) else fn(sides)
        return self.SB.box(self.new(), x0, x1, y0, y1, z0, z1, sides, fn(top), fn(bottom))

    def tube(self, strip, path, r, n=6, end="end", smooth=True, closed=False, phase=0.5,
             side=None):
        """A round bar of radius *r* and *n* sides along the points *path*,
        mitred at its bends; *closed* joins the last point to the first. The
        first corner lies *phase* n-ths of a turn from the direction *side*
        (a bar bent in one plane: that plane's normal), else from a level
        one."""
        k = len(path)
        segs = [_unit(_add(path[(i + 1) % k], _mul(path[i], -1.0)))
                for i in range(k if closed else k - 1)]
        ref = (0.0, 0.0, 1.0) if abs(segs[0][2]) < 0.9 else (0.0, 1.0, 0.0)
        side = _unit(side or _cross(segs[0], ref))
        frames = []
        for d in segs:                          # carried along without twist
            side = _unit(_add(side, _mul(d, -_dot(side, d))))
            frames.append((side, _cross(d, side)))
        rings, us, u = [], [], 0.0
        for i, p in enumerate(path):
            before = segs[i - 1] if (i > 0 or closed) else segs[0]
            after = segs[i] if i < len(segs) else segs[-1]
            f = i if i < len(segs) else len(segs) - 1
            nrm = _unit(_add(before, after))
            ring = []
            for q in range(n):
                a = (q + phase) * 2.0 * math.pi / n
                off = _add(_mul(frames[f][0], r * math.cos(a)),
                           _mul(frames[f][1], r * math.sin(a)))
                ring.append(_add(p, off, _mul(segs[f], -_dot(off, nrm) / _dot(segs[f], nrm))))
            rings.append(ring)
            us.append(u)
            u += math.dist(p, path[(i + 1) % k])
        if closed:
            rings.append(rings[0])
            us.append(u)
        y0, h = self.sheet.rows[strip]
        m = self.sheet.m
        B = self.new()
        for i in range(len(rings) - 1):
            for q in range(n):
                q2 = (q + 1) % n
                v0, v1 = y0 + h * q / n, y0 + h * (q + 1) / n
                B.face([rings[i][q], rings[i][q2], rings[i + 1][q2], rings[i + 1][q]],
                       [(m(us[i]), v0), (m(us[i]), v1), (m(us[i + 1]), v1), (m(us[i + 1]), v0)],
                       smooth=smooth)
        if not closed:
            for ring in (rings[0], rings[-1]):
                B.face(ring, self.patch(end))
        return B

    def loft(self, rings, sides, cap0=None, cap1=None, smooth=False):
        """Rings of equal point counts, each stitched to the next. *sides* is
        one UV function per gap between rings, or per gap a list with one
        per edge; the caps are UV functions (None leaves that end open, for
        the caller to close)."""
        B = self.new()
        for r0, r1, fn in zip(rings, rings[1:], sides):
            n = len(r0)
            for k in range(n):
                k2 = (k + 1) % n
                B.face([r0[k], r0[k2], r1[k2], r1[k]],
                       fn[k] if isinstance(fn, (list, tuple)) else fn, smooth=smooth)
        for ring, fn in ((rings[0], cap0), (rings[-1], cap1)):
            if fn is not None:
                B.face(ring, fn)
        return B

    def turned(self, at, profile, n, gaps, cap0, cap1, phase=0.0):
        """A solid turned about the upright axis through the plan point *at*:
        *profile* its (radius, z) rings, *n* sides, the first corner *phase*
        n-ths of a turn from +X. *gaps* maps each band between two rings onto
        a strip as (strip, v0, v1, girth, smooth): rows v0 to v1 in metres
        round its section, *girth* metres of its length round the turn. The
        caps are UV functions or patch names."""
        B = self.new()
        m = self.sheet.m
        rings = [[(at[0] + r * math.cos(a), at[1] + r * math.sin(a), z)
                  for a in ((k + phase) * 2.0 * math.pi / n for k in range(n))]
                 for r, z in profile]
        for r0, r1, (name, v0, v1, girth, smooth) in zip(rings, rings[1:], gaps):
            y = self.sheet.rows[name][0]
            for k in range(n):
                j, u0, u1 = (k + 1) % n, m(girth * k / n), m(girth * (k + 1) / n)
                B.face([r0[k], r0[j], r1[j], r1[k]],
                       [(u0, y + m(v0)), (u1, y + m(v0)), (u1, y + m(v1)), (u0, y + m(v1))],
                       smooth=smooth)
        for ring, fn in ((rings[0], cap0), (rings[-1], cap1)):
            B.face(ring, self.patch(fn) if isinstance(fn, str) else fn)
        return B

    def extrude(self, poly, vec, sides, cap0, cap1, smooth=()):
        """The planar polygon *poly* (3D points) swept by *vec*: *sides* one
        UV function or one per edge, *cap0* on *poly* itself and *cap1* on
        its copy. Edges listed in *smooth* shade as one curved face."""
        B, n = self.new(), len(poly)
        far = [_add(p, vec) for p in poly]
        fns = sides if isinstance(sides, (list, tuple)) else [sides] * n
        for k in range(n):
            k2 = (k + 1) % n
            B.face([poly[k], poly[k2], far[k2], far[k]], fns[k], smooth=k in smooth)
        B.face(poly, cap0)
        B.face(far, cap1)
        return B


def _tidy(bm, tol=1e-5, straight=5e-4):
    """After a union: weld, give a vertex's nearly equal UVs one value (the
    boolean interpolates them face by face), merge coplanar faces on one
    mapping, and drop the corners left on straight edges."""
    import bmesh
    bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=1e-5)
    bmesh.ops.dissolve_degenerate(bm, dist=1e-6, edges=bm.edges[:])
    uv = bm.loops.layers.uv.active
    for v in bm.verts:
        seen = []
        for loop in v.link_loops:
            co = loop[uv].uv
            ref = next((r for r in seen if (co - r).length < tol), None)
            if ref is None:
                seen.append(co.copy())
            else:
                loop[uv].uv = ref
    bmesh.ops.dissolve_limit(bm, angle_limit=1e-3, verts=bm.verts[:], edges=bm.edges[:],
                             delimit={'UV'})
    again = True
    while again:
        again = False
        for v in bm.verts:
            if len(v.link_edges) != 2:
                continue
            a, b = (e.other_vert(v).co for e in v.link_edges)
            d = b - a
            if d.length > 1e-9 and (v.co - a).cross(d).length / d.length < straight:
                bmesh.ops.dissolve_verts(bm, verts=[v])
                again = True
                break


class Prop:
    """A yard piece: an asset_build.Asset, unlit and pivoted on its plan
    bounds' centre, whose tiers are parts(level)'s solids.

    *here* is the asset's folder and *L* its atlas module. *footprint* is the
    ground-contact outline in the build frame, or a function returning it.
    *check* adds messages to L.check_layout()'s.

    A shore piece (CLAUDE.md, Props) stands apart from its plan's centre and
    under the ground: *pivot*, a build-frame point, replaces the bounds'
    centre, and *ground* is the height the previews' studio floor lies at,
    since a floor at 0 would hide its piles. None keeps a yard piece's.
    """

    def __init__(self, here, L, parts, footprint, check=None, levels=(0, 1, 2),
                 pivot=None, ground=None):
        import asset_build
        asset_build.check_toolchain()
        self.AB, self.L = asset_build, L
        self.parts, self.footprint, self.check = parts, footprint, check
        self.kit = Kit(L.SHEET)
        self.asset = asset_build.Asset(L.ASSET, here, L.VARIANTS, L.DEFAULT_VARIANT,
                                       levels=levels, night_lit=False, pivot=pivot)
        if ground is not None:
            studio = self.asset.preview_studio

            def lowered():
                import bpy
                cam = studio()
                bpy.data.objects["_studio_ground"].location.z = ground
                return cam
            self.asset.preview_studio = lowered

    def check_layout(self):
        return list(self.L.check_layout()) + list(self.check() if self.check else [])

    def build_lod(self, level):
        """One tier as an unlinked object: Fuse groups unioned, then every
        solid joined into one mesh, triangulated, checked closed and free of
        vertices shared between solids."""
        import bmesh
        import bpy
        AB, name = self.AB, self.L.ASSET
        out = bmesh.new()
        seen = {}
        for i, part in enumerate(self.parts(level)):
            tag = "tmp_%s_%d" % (name, i)
            if isinstance(part, Fuse):
                objs = [AB.to_object(B, "%s_%d" % (tag, j)) for j, B in enumerate(part)]
                obj = AB.union(objs[0], objs[1:], snap=AB.SNAP)
                bm = bmesh.new()
                bm.from_mesh(obj.data)
                _tidy(bm)
                bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
                bm.to_mesh(obj.data)
                bm.free()
            else:
                obj = AB.to_object(part, tag)
            for v in obj.data.vertices:
                key = tuple(round(c, 4) for c in v.co)
                if seen.setdefault(key, i) != i:
                    raise ValueError("%s LOD%d: solids %d and %d share a vertex at %s"
                                     % (name, level, seen[key], i, key))
            out.from_mesh(obj.data)
            me = obj.data
            bpy.data.objects.remove(obj, do_unlink=True)
            bpy.data.meshes.remove(me)
        bmesh.ops.triangulate(out, faces=out.faces[:], quad_method='BEAUTY',
                              ngon_method='BEAUTY')
        flat = [f for f in out.faces if f.calc_area() < 1e-8]
        open_ = [e for e in out.edges if len(e.link_faces) != 2]
        if flat or open_:
            raise ValueError("%s LOD%d: %d zero-area faces, %d edges not on two faces, e.g. %s"
                             % (name, level, len(flat), len(open_),
                                [tuple(round(c, 3) for c in x.verts[0].co)
                                 for x in (flat + open_)[:3]]))
        me = bpy.data.meshes.new("%s_LOD%d_mesh" % (name, level))
        out.to_mesh(me)
        out.free()
        return bpy.data.objects.new("%s_LOD%d" % (name, level), me)

    def build_all(self):
        return self.asset.build_all(self.check_layout, self.build_lod)

    def facts(self):
        """A yard piece states no storeys, dwellings or doors."""
        ring = self.footprint() if callable(self.footprint) else self.footprint
        return {"hero": False, "dwellings": 0, "storeys": [], "doors": [], "footprint": ring}

    def render_views(self, out_dir, level=0, figures=(), views=None, res=(1200, 860)):
        """The six working views with 1.8 m figures at the plan points
        *figures*, both raised corners and, by default, one at eye level."""
        SB = self.kit.SB
        if views is None:
            views = (SB.AERIAL, SB.AERIAL_REAR,
                     SB.orbit("eye", (0.7, -1.0, 0.0), k=2.8, z=1.6))
        return SB.render_views(self.asset, out_dir, level, res, distance=40.0,
                               views=views, figures=figures)

    def main(self):
        self.asset.main(self.build_all, self.facts)

