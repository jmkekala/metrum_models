# SPDX-License-Identifier: GPL-3.0-or-later

"""A mill's log pile: a load of round timber lying front to rear between three
steel posts at each end, on three low bearers. The steel frame, the atlas, the
painting, the four tiers, the layout checks and the facts are here once; an
asset names its logs.

    # facade_atlas.py
    import log_stack
    STACK = log_stack.Stack("tukkipino_teraspylvaat", "saw_logs", radii=..., ...)
    if __name__ == "__main__":
        STACK.run(HERE)                 # python3 facade_atlas.py export

    # build.py, inside Blender
    K = log_stack.Kit(facade_atlas.STACK, HERE)
    BUILD, build_all, facts = K.asset, K.build_all, K.facts
    if __name__ == "__main__":
        BUILD.main(build_all, facts)

Build frame: x along the pile, the front toward -y, the plan's centre at the
origin. The frame sets the bounds, 13.60 x 5.10 x 4.20 m, on every tier.

A Stack is the numbers the mesh and the picture share: every log the mesh
models, front and rear, and the atlas regions. The generator paints each of
those logs where it lies and packs the rest round them (roundwood.pack()), and
the mesh lays the same picture on each log's end, so an end keeps its place
and colour whether the mesh or the picture carries it.

Construction. Disjoint closed solids in one mesh; nothing is unioned and
nothing touches, checked by roof_safety.clashes() on every tier.

    frame   two beams across the pile's ends, three posts on each, three
            bearers between them (LOD0, LOD1; painted on the load after that)
    load    one solid, its flat front and rear painted with the log ends.
            LOD0's stops under the top logs and is scalloped where logs lie
            against the posts; from LOD1 its top edge follows the top logs,
            coarser tier by tier (roundwood.skyline())
    logs    LOD0 lays the full top row and what lies on it as single tapered
            logs, front to rear
    ends    on LOD0 and LOD1 some ends stand out of the front and the rear

The sheet, in rows from the bottom:

    y   6 .. 272   FRONT          the pile's front, 13.16 m of log ends at 64
                                  px/m, nothing repeated; right of it the
                                  steel posts
    y 280 .. 546   REAR           its rear, other ends, mirrored to be seen
                                  from behind; right of it the pile's side
    y 554 .. 702   BARK           nine logs' bark, 5.1 m along U, once round V
    y 712 .. 962   TOP            the pile from above at 48 px/m, for LOD3
    y 712 ..       right of it flat patches

Importing needs numpy alone; Kit runs inside Blender. The wood is painted by
scripts/roundwood.py, the atlas rasterised by scripts/atlas.py.
"""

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

# ---------------------------------------------------------------- the frame
LX, LY, LZ = 13.6, 5.1, 4.2             # the plan bounds and the posts' height
S = 0.20                                # every steel member, square
POST_Y = (-1.95, 0.0, 1.95)
X_IN = LX / 2.0 - S - 0.02              # the logs' room between the posts
Z_LOG = S + 0.02                        # the lowest logs' underside
FACE = 2.38                             # the pile's flat face, LOD0
FACE_FAR = 2.43                         # and on the tiers without loose logs

GROW = 1.12                             # room a log's polygon takes over its circle
ROOM = 0.012                            # and what lies between two in the top row

# ------------------------------------------------------------------ regions
FW = 2.0 * X_IN * PPM
FH = 4.16 * PPM
R = {
    "front": (6, 6, FW, FH, PPM),
    "rear": (6, 280, FW, FH, PPM),
    "post": (862, 6, S * PPM, LZ * PPM, PPM),
    "beam": (884, 6, S * PPM, LY * 52, 52.0),
    "side": (860, 280, 2 * FACE * 32, 4.16 * 32, 32.0),
    "top": (6, 712, 2 * X_IN * 48, 2 * FACE_FAR * 48, 48.0),
}
LOG_L = 5.1
BARKS = 9
STRIPS = [(6 + 338 * (i % 3), 554 + 52 * (i // 3), 326, 44) for i in range(BARKS)]
PATCH_NAMES = ("dark", "end", "steel", "steeltop")
PATCHES = {n: (700 + 26 * i, 720, 16, 16) for i, n in enumerate(PATCH_NAMES)}

# ---------------------------------------------------------------- materials
WOOD = RW.Wood(0)
ID_STEEL = 20
SURFACE = {**WOOD.surface(), ID_STEEL: (0.52, 0.35)}
FIXED = {**WOOD.colours(), ID_STEEL: (86, 101, 112)}
PATCH_SPEC = {"dark": (WOOD.id["gap"], 1.0, 0.5), "end": (WOOD.id["end"], 0.9, 0.9),
              "steel": (ID_STEEL, 0.95, 0.95), "steeltop": (ID_STEEL, 1.05, 1.0)}


def check_regions():
    rects = {k: v[:4] for k, v in R.items()}
    rects.update({"bark%d" % i: r for i, r in enumerate(STRIPS)})
    rects.update({"patch_" + k: r for k, r in PATCHES.items()})
    bad = atlas.region_problems(rects, ATLAS)
    if bad:
        raise ValueError("atlas layout: " + "; ".join(bad))


# ================================================================= the logs
def _rnd(*k):
    return float(atlas.hash_unit(*k))


def _rest(low, high, r):
    """Where a log of radius *r* lies on two others, (x, z)."""
    (xa, za, ra), (xb, zb, rb) = low, high
    A, C = GROW * (ra + r) + 0.004, GROW * (rb + r) + 0.004
    dx, dz = xb - xa, zb - za
    d = np.hypot(dx, dz)
    t = (A * A - C * C + d * d) / (2.0 * d)
    h = np.sqrt(max(A * A - t * t, 0.0))
    return (xa + (dx * t - dz * h) / d, za + (dz * t + dx * h) / d, r)


class Stack:
    """One pile's logs, and its texture generator.

    A radius range below is (least, spread), in metres.

    radii, small   the packed logs' least and largest radius, and over 1 a
                   leaning toward thin ones (roundwood.pack())
    even           scatter the packed logs by the load's height, for one with
                   a high part (roundwood.pack())
    seed           the packing's and the painting's
    barks          nine kinds of bark (roundwood.Wood.bark())
    grade          role -> sRGB, over roundwood.ROLES
    row            the full top row's radius ranges at a log's butt and top
    crest          its height over x, on the front and on the rear, metres
    over           what lies on it: a radius range and what a butt adds
    second         heaps on the top row: (first notch, last, seed)
    third          heaps on those: (which of *second*, first notch, last, seed)
    proud          ends standing out of a face: (how many a side, radius range,
                   least distance between two)
    lean           the radius range of the logs against the posts
    seeds          the top row's, the proud ends' on front and rear, the
                   leaning logs' left and right, the barks' order
    end_sides      sides of a proud end on LOD0 and LOD1
    end_far        proud ends a side LOD1 keeps
    far_step       LOD3's top edge takes every so many logs
    top_shade      darkens the painted top, which LOD3 lays nearly flat, for
                   the shade between the logs that LOD2 still models
    """

    def __init__(self, name, variant, radii, small, seed, barks, grade, row, crest, over,
                 second, third, proud, lean, seeds, end_sides=(7, 5), end_far=26, far_step=5,
                 even=False, top_shade=1.0):
        self.name, self.variant = name, variant
        self.radii, self.small, self.even, self.seed = radii, small, even, seed
        self.barks, self.grade = barks, grade
        self.lean = lean
        self.bark_seed = seeds["bark"]
        self.end_sides, self.far_step, self.top_shade = end_sides, far_step, top_shade
        if len(barks) != BARKS:
            raise ValueError("a stack names %d barks" % BARKS)
        self.row1 = self._row(seeds["row"], row, crest)
        heaps = [self._over(self.row1, a, b, s, over) for a, b, s in second]
        top = [log for h, a, b, s in third for log in self._over(heaps[h], a, b, s, over)]
        # every log LOD0 lays on top
        self.loose = self.row1 + [log for h in heaps for log in h] + top
        self.proud = tuple(self._proud(s, *proud) for s in seeds["ends"])       # front, rear
        self.sides = tuple(self._column(s) for s in seeds["lean"])              # left, right
        self.end_keep = (proud[0], end_far)

    # -------------------------------------------------------------- layout
    @staticmethod
    def _row(n_seed, spec, crest):
        """The full row on top of the load: each log as (front, rear), each
        (x, z, r), butt and top ends mixed."""
        (b0, bs), (t0, ts) = spec
        radii, need = [], [0.0, 0.0]
        k = 0
        while True:
            a, b = b0 + bs * _rnd(n_seed, k, 1), t0 + ts * _rnd(n_seed, k, 2)
            r = (a, b) if _rnd(n_seed, k, 3) < 0.5 else (b, a)
            if max(need[e] + 2.0 * GROW * r[e] + ROOM for e in (0, 1)) > 2.0 * X_IN - 0.05:
                break
            radii.append(r)
            need = [need[e] + 2.0 * GROW * r[e] + ROOM for e in (0, 1)]
            k += 1
        out = [[], []]
        for e in (0, 1):
            slack = [_rnd(n_seed, i, 7 + e) ** 3 for i in range(len(radii) + 1)]
            f = (2.0 * X_IN - 0.01 - need[e]) / sum(slack)
            x = -X_IN + 0.005
            for i, r in enumerate(radii):
                x += slack[i] * f + ROOM + GROW * r[e]
                z = crest[e](x) + 0.05 * (_rnd(n_seed, i, 11) - 0.5)
                out[e].append((x, z, r[e]))
                x += GROW * r[e]
        return list(zip(*out))

    @staticmethod
    def _over(row, i0, i1, seed, spec):
        """Logs lying in the notches i0 .. i1 - 1 of *row*, on both logs under
        them at both ends; a notch is left empty where there is no room."""
        out = []
        r0, spread, butt = spec
        for i in range(i0, min(i1, len(row) - 1)):
            a, b = row[i], row[i + 1]
            if any(b[e][0] - a[e][0] > 1.45 * GROW * (a[e][2] + b[e][2]) for e in (0, 1)):
                continue
            flip = _rnd(seed, i, 1) < 0.5
            for shrink in (1.0, 0.94, 0.88):
                r = [shrink * (r0 + spread * _rnd(seed, i, 2 + e) + butt * (flip == bool(e)))
                     for e in (0, 1)]
                log = tuple(_rest(a[e], b[e], r[e]) for e in (0, 1))
                near = out[-1:] + [row[j] for j in (i - 1, i + 2) if 0 <= j < len(row)]
                if all(np.hypot(log[e][0] - q[e][0], log[e][1] - q[e][1])
                       > GROW * (log[e][2] + q[e][2]) + 0.002 for q in near for e in (0, 1)):
                    out.append(log)
                    break
        return out

    @staticmethod
    def _proud(seed, n, radii, apart):
        """Ends standing out of the face: (x, z, r, out)."""
        out, k = [], 0
        while len(out) < n:
            x = -X_IN + 0.35 + (2.0 * X_IN - 0.70) * _rnd(seed, k, 1)
            z = 0.50 + 2.50 * _rnd(seed, k, 2)
            r = radii[0] + radii[1] * _rnd(seed, k, 3)
            k += 1
            if all(np.hypot(x - p[0], z - p[1]) > apart for p in out):
                out.append((x, z, r, 0.05 + 0.115 * _rnd(seed, k, 4) ** 1.5))
        return out

    def _column(self, seed):
        """The logs against one end's posts, from the ground up, (z, r)."""
        out, z, k = [], Z_LOG, 0
        while z < 3.10:
            r = self.lean[0] + self.lean[1] * _rnd(seed, k, 1)
            out.append((z + r, r))
            z += 2.0 * r + 0.10 * _rnd(seed, k, 2) ** 2
            k += 1
        return out

    def surface(self):
        """The logs that make the top edge, left to right: those with none
        over them at either end."""
        def open_(log):
            return all(q is log or abs(q[e][0] - log[e][0]) > 0.52 * (q[e][2] + log[e][2])
                       or q[e][1] < log[e][1] for q in self.loose for e in (0, 1))
        return sorted((log for log in self.loose if open_(log)), key=lambda log: log[0][0])

    def fixed(self, e):
        """What the mesh models on the front (0) or the rear (1): (x, z, r)."""
        out = [log[e] for log in self.loose] + [p[:3] for p in self.proud[e]]
        for s, col in zip((-1.0, 1.0), self.sides):
            out += [(s * (X_IN - r), z, r) for z, r in col]
        return out

    def bed_top(self, e):
        """The height the packed logs stay under."""
        xs, zs = zip(*[(log[e][0], log[e][1] - 0.3 * log[e][2]) for log in self.row1])
        return lambda x: np.interp(x, xs, zs)

    def strip_of(self, k):
        """Which bark log *k* of the loose ones wears."""
        return int(atlas.hash_int(self.bark_seed, k)) % BARKS

    def problems(self):
        bad = []
        for e in (0, 1):
            for i, log in enumerate(self.loose):
                x, z, r = log[e]
                if abs(x) + r > X_IN + 1e-6:
                    bad.append("log %d leaves the posts" % i)
                if z + GROW * r > LZ - 0.05:
                    bad.append("log %d is higher than the posts" % i)
            for x, z, r, d in self.proud[e]:
                if FACE + d > LY / 2.0 - 0.001:
                    bad.append("an end stands past the plan")
                if z + r > self.bed_top(e)(x) - 0.05:
                    bad.append("a proud end runs into the top row")
        return bad

    # ------------------------------------------------------------ painting
    def paint_faces(self, c):
        for e, name in enumerate(("front", "rear")):
            x, y, w, h, p = R[name]
            fixed = self.fixed(e)
            logs = RW.pack(fixed, self.radii, -X_IN, X_IN, Z_LOG, self.bed_top(e),
                           self.seed + 100 * e, small=self.small, even=self.even)
            n = len(fixed)
            order = np.concatenate([logs[n:], logs[:n]])
            WOOD.stack(c, (x, y, w, h), p, X_IN if e else -X_IN, 0.0, order,
                       self.seed + 7 * e, bleed=PAD, mirror=bool(e))
            # under the logs the shade, and in it the bearer
            c.paint(x - PAD, x + w + PAD, y - PAD, y + Z_LOG * p, WOOD.id["gap"], 0.9, 0.4, -0.05)
            c.paint(x - PAD, x + w + PAD, y, y + S * p, ID_STEEL, 0.42, 0.4, height=-0.05)
            # the lowest rows see less sky
            sy, sx, Y, _X = c.field(x - PAD, x + w + PAD, y, y + h + PAD)
            f = 1.0 - 0.22 * np.exp(-(Y - y) / p / 0.5)
            c.shade[sy, sx] *= f
            c.ao[sy, sx] *= f
            print("%s: %d logs" % (name, len(logs)))

    def paint_barks(self, c):
        for i, (r, kind) in enumerate(zip(STRIPS, self.barks)):
            WOOD.bark(c, r, kind, 300 + 10 * self.seed + i, bleed=PAD)

    def paint_side(self, c):
        """The logs against the end posts, seen from the side."""
        x, y, w, h, p = R["side"]
        c.paint(x - PAD, x + w + PAD, y - PAD, y + h + PAD, WOOD.id["gap"], 1.0, 0.45, -0.03)
        k = 0
        z = Z_LOG
        while z < 4.1:
            r = self.lean[0] + self.lean[1] * _rnd(self.seed, k, 5)
            top = min(y + (z + 2 * r) * p, y + h + PAD)
            WOOD.bark(c, (x - PAD, y + z * p, w + 2 * PAD, top - y - z * p),
                      self.barks[k % BARKS], 500 + k, rounded=r)
            z += 2.0 * r + 0.03 * _rnd(self.seed, k, 6)
            k += 1

    def paint_top(self, c):
        """The top rows from above, each log in the bark the near tiers give
        it."""
        x, y, w, h, p = R["top"]
        c.paint(x - PAD, x + w + PAD, y - PAD, y + h + PAD, WOOD.id["gap"], 1.0, 0.45, -0.03)
        for k, log in enumerate(self.loose):
            cx = (log[0][0] + log[1][0]) / 2.0
            r = (log[0][2] + log[1][2]) / 2.0
            s = self.strip_of(k)
            WOOD.bark(c, (x + (cx - r + X_IN) * p, y - PAD, 2 * r * p, h + 2 * PAD),
                      self.barks[s], 300 + 10 * self.seed + s, along="y", rounded=r)
        if self.top_shade != 1.0:
            c.mul(x - PAD, x + w + PAD, y - PAD, y + h + PAD, self.top_shade)

    def paint(self, ss=atlas.SS):
        check_regions()
        c = atlas.Canvas(ATLAS, ss, PPM)
        self.paint_faces(c)
        self.paint_barks(c)
        self.paint_side(c)
        self.paint_top(c)
        paint_steel(c)
        atlas.paint_patches(c, PATCHES, PATCH_SPEC)
        c.shade *= 1.0 + 0.05 * atlas.noise(c, 3, 26.0) + 0.012 * atlas.noise(c, 4, 4.0)
        weather(c)
        c.pad()
        return c

    def lut(self):
        t = np.zeros((256, 3), np.float32)
        for i, col in FIXED.items():
            t[i] = col
        for role, col in self.grade.items():
            t[WOOD.id[role]] = col
        return t

    def export(self, out_dir, ss=atlas.SS):
        """The albedo, the ORM and the normal map."""
        os.makedirs(out_dir, exist_ok=True)
        path = os.path.join(out_dir, self.name)
        WOOD._noise.clear()
        c = self.paint(ss)
        cav = atlas.cavity(c, radius_px=1.5, depth_m=0.02)
        rough = 0.03 * atlas.noise(c, 13, 20.0)
        return [atlas.save(atlas.orm(c, SURFACE, rough, 0.3 * cav), path + "_orm.png"),
                atlas.save(atlas.normal_map(c), path + "_normal.png"),
                atlas.save(atlas.albedo(c, self.lut(), grime=0.12 * cav),
                           "%s_albedo_%s.png" % (path, self.variant))]

    def run(self, here):
        """A facade_atlas.py's command line: `export` bakes the textures,
        nothing checks the layout."""
        if sys.argv[1:] == ["export"]:
            for p in self.export(os.path.join(here, "export")):
                print(p)
        else:
            check_regions()
            print("%s: %d loose logs, layout problems: %s"
                  % (self.name, len(self.loose), self.problems() or "none"))


def paint_steel(c):
    for name in ("post", "beam"):
        x, y, w, h, _p = R[name]
        c.paint(x - PAD, x + w + PAD, y - PAD, y + h + PAD, ID_STEEL, 1.0, 1.0, height=0.0)
        c.mul(x - PAD, x + 1.0, y - PAD, y + h + PAD, 1.10)
        c.mul(x + w - 1.0, x + w + PAD, y - PAD, y + h + PAD, 1.10)


def weather(c):
    w = weathering.Weather(c, steel=())
    w.grime(0.05)
    for name in ("front", "rear", "top"):
        x, y, rw, rh, _p = R[name]
        w.add("D", x - PAD, x + rw + PAD, y - PAD, y + rh + PAD,
              lambda Y, X, nz: 0.12 * nz("big") * nz("blotch"), WOOD.ids)
    x, y, rw, rh, _p = R["post"]
    w.add("F", x - PAD, x + rw + PAD, y - PAD, y + rh + PAD, 0.10, (ID_STEEL,))
    for name in ("post", "beam"):
        x, y, rw, rh, _p = R[name]
        w.add("R", x - PAD, x + rw + PAD, y - PAD, y + rh + PAD, lambda Y, X, nz: 0.10
              + 0.45 * atlas.smoothstep(0.3, 1.6, nz("runs")) * nz("blotch") + 0.35 * nz("speck"),
              (ID_STEEL,))
    x, y, rw, rh, _p = R["post"]
    w.splash(x - PAD, x + rw + PAD, y, y + rh, (ID_STEEL,), 0.35, 0.35, 0.25, 0.6)
    return w


# ================================================================= geometry
GAP = 0.002
TOP_SIDES = 6                   # LOD0's loose logs, a flat toward each neighbour
ARC = {1: 3, 2: 1}              # points over a log on the top edge


def face_uv(e):
    """The front's (0) or the rear's (1) picture, laid flat on (x, z)."""
    x, y, _w, _h, p = R[("front", "rear")[e]]
    if e:
        return lambda co: (x + (X_IN - co[0]) * p, y + co[2] * p)
    return lambda co: (x + (co[0] + X_IN) * p, y + co[2] * p)


def bark_uv(k, length=LOG_L):
    """Bark strip *k*: (t 0..1 down the log, a 0..1 round it) -> pixels."""
    x, y, _w, h = STRIPS[k % BARKS]
    return lambda t, a: (x + 1.0 + t * (length * PPM - 2.0), y + a * h)


def top_uv(co):
    x, y, _w, _h, p = R["top"]
    return (x + (co[0] + X_IN) * p, y + (co[1] + FACE_FAR) * p)


def side_uv(s):
    x, y, _w, _h, p = R["side"]
    return lambda co: (x + (s * co[1] + FACE) * p, y + co[2] * p)


def side_line(col, s):
    """The scalloped side: up the logs against the posts, two points each.
    (x, z, log) from the foot."""
    out = [(s * X_IN, Z_LOG, 0)]
    for k, (z, r) in enumerate(col):
        x = X_IN - r
        if k:
            z0, r0 = col[k - 1]
            out.append((s * (X_IN - 0.55 * min(r, r0)), (z0 + r0 + z - r) / 2.0, k))
        out += [(s * (x + 0.87 * r), z - 0.5 * r, k), (s * (x + 0.87 * r), z + 0.5 * r, k)]
    return out


class Kit:
    """The build half of a Stack, inside Blender: the four tiers, the layout
    checks, the facts, and *asset*, the asset_build.Asset that does the
    rest."""

    def __init__(self, stack, here):
        import functools
        import asset_build
        import shell_build
        asset_build.check_toolchain()
        self.L = stack
        self.SB = shell_build
        self.Builder = functools.partial(shell_build.Builder, ATLAS, digits=5)
        self.asset = asset_build.Asset(stack.name, here, [stack.variant], stack.variant,
                                       night_lit=False)
        self.open = stack.surface()
        self.open_bark = [stack.strip_of(stack.loose.index(log)) for log in self.open]

    def patch(self, name):
        return self.SB.uv_patch(PATCHES[name])

    # -------------------------------------------------------------- frame
    def bar(self, axis, at, lo, hi, z0, z1, region):
        """A square member along *axis* ("x", "y" or "z"), centred on *at*."""
        h = S / 2.0
        x, y, w, ln, _p = R[region]
        if axis == "z":
            side = lambda co: (x + w / 2.0, y + co[2] / LZ * ln)          # noqa: E731
            box = (at[0] - h, at[0] + h, at[1] - h, at[1] + h, z0, z1)
        elif axis == "y":
            side = lambda co: (x + w / 2.0, y + (co[1] / LY + 0.5) * ln)  # noqa: E731
            box = (at[0] - h, at[0] + h, lo, hi, z0, z1)
        else:
            side = lambda co: (x + w / 2.0, y + (co[0] / LX + 0.5) * ln)  # noqa: E731
            box = (lo, hi, at[1] - h, at[1] + h, z0, z1)
        top = self.patch("steeltop") if axis == "z" else side
        return self.SB.box(self.Builder(), *box, side, top, self.patch("steel"))

    def frame(self, level):
        out, xe = [], LX / 2.0 - S / 2.0
        for s in (-1.0, 1.0):
            out.append(self.bar("y", (s * xe, 0.0), -LY / 2.0, LY / 2.0, 0.0, S, "beam"))
            out += [self.bar("z", (s * xe, y), 0, 0, S + GAP, LZ, "post") for y in POST_Y]
        if level < 2:               # painted on the load's foot after that
            x = LX / 2.0 - S - GAP
            out += [self.bar("x", (0.0, y), -x, x, 0.0, S, "beam") for y in POST_Y]
        return out

    # --------------------------------------------------------------- load
    def outline(self, level, e):
        """The load's outline on the front (0) or the rear (1), anticlockwise
        seen from the front from its foot's left end, as (x, z, bark), where
        bark is the log its next edge belongs to, or None for the flat
        side's."""
        L = self.L
        if level == 0:
            left, right = side_line(L.sides[0], -1.0), side_line(L.sides[1], 1.0)
            row, top = [log[e] for log in L.row1], []
            for (x, z, r), (x2, z2, r2) in zip(row, row[1:] + row[-1:]):
                # up between two logs, so no light shows under them
                top += [(x, z - 1.30 * r, None),
                        ((x + x2) / 2.0, min(z - 0.80 * r, z2 - 0.80 * r2), None)]
            top.pop()
            top = [(-X_IN, top[0][1], None)] + top + [(X_IN, top[-1][1], None)]
            lo = [p for p in left if p[1] < top[0][1] - 0.05]
            ro = [p for p in right if p[1] < top[-1][1] - 0.05]
            return ro, top, lo
        foot = Z_LOG if level == 1 else 0.0
        logs = [log[e] for log in self.open]
        if level < 3:
            line = RW.skyline(logs, ARC[level])
        else:
            line = [(x, z + 0.6 * r, k) for k, (x, z, r) in enumerate(logs)][::L.far_step]
            k = len(logs) - 1
            line = line[:-1] + [(logs[k][0], logs[k][1] + 0.6 * logs[k][2], k)]
        line[0] = (-X_IN, line[0][1], line[0][2])
        line[-1] = (X_IN, line[-1][1], line[-1][2])
        return [(X_IN, foot, None)], line, [(-X_IN, foot, None)]

    def load(self, level):
        """The load as one closed solid, ruled from its front to its rear."""
        B = self.Builder()
        f = FACE if level == 0 else FACE_FAR
        ends = [self.outline(level, e) for e in (0, 1)]
        rings = [[(x, (-f, f)[e], z) for part in (r, list(reversed(t)), list(reversed(lft)))
                  for x, z, _k in part] for e, (r, t, lft) in enumerate(ends)]
        right, top, left = ends[0]
        nr, nt = len(right), len(top)
        n = len(rings[0])
        if len(rings[1]) != n:
            raise ValueError("the load's front and rear outlines differ")
        for i in range(n):
            j = (i + 1) % n
            quad = [rings[0][i], rings[0][j], rings[1][j], rings[1][i]]
            if i == n - 1:
                uv = self.patch("dark")
            elif nr - 1 <= i <= nr + nt - 1 and level == 0:
                uv = self.patch("dark")
            elif nr <= i < nr + nt - 1:
                uv = top_uv
                if level < 3:
                    a, b = top[nr + nt - 1 - i - 1], top[nr + nt - 1 - i]
                    uv = self.arc_uv(a[2], a, b, quad)
            elif level == 0:
                side, k = (right, i) if i < nr else (left, n - 2 - i)
                uv = [bark_uv(side[k + 1][2] + (0 if i < nr else 5))(t, a) for t, a in
                      zip((0.04, 0.04, 0.96, 0.96), (0.4, 0.6, 0.6, 0.4))]
            else:
                uv = side_uv(1.0 if i < nr else -1.0)
            B.face(quad, uv)
        for e in (0, 1):
            ring = [(p[0], p[2]) for p in rings[e]]
            self.SB.fill_planar(B, [ring], lambda x, z, y=(-f, f)[e]: (x, y, z), face_uv(e))
        return B

    def arc_uv(self, k, a, b, quad):
        """One facet between two points of the top edge on log *k*'s bark, the
        crown of the log at the strip's middle."""
        x, _z, r = self.open[k][0]
        fn = bark_uv(self.open_bark[k])
        half = [0.5 + max(-0.24, min(0.24, 0.24 * (q[0] - x) / r)) for q in (b, a)]
        if half[0] == half[1]:
            half[1] = half[0] - 0.05
        return [fn(t, h) for t, h in zip((0.03, 0.03, 0.97, 0.97),
                                         (half[0], half[1], half[1], half[0]))]

    # --------------------------------------------------------------- logs
    def loose_logs(self):
        out = []
        for k, (a, b) in enumerate(self.L.loose):
            y0 = -2.535 + 0.20 * _rnd(5, k) ** 2
            y1 = 2.535 - 0.20 * _rnd(6, k) ** 2
            out.append(RW.log(self.Builder(), (a[0], y0, a[1]), (b[0], y1, b[1]), a[2], b[2],
                              TOP_SIDES, bark_uv(self.L.strip_of(k)), face_uv(0), face_uv(1),
                              phase=0.0))
        return out

    def proud_ends(self, level):
        L, out = self.L, []
        f = FACE if level == 0 else FACE_FAR
        dark = self.patch("dark")
        for e in (0, 1):
            s = (-1.0, 1.0)[e]
            kept = sorted(L.proud[e], key=lambda q: -q[3])[:L.end_keep[level]]
            for k, (x, z, r, d) in enumerate(kept):
                near, far = s * (f + GAP), s * (FACE + d)
                if abs(far) < abs(near) + 0.02:
                    continue
                y0, y1 = (far, near) if e == 0 else (near, far)
                out.append(RW.log(self.Builder(), (x, y0, z), (x, y1, z), r, r,
                                  L.end_sides[level], bark_uv(k, 0.4),
                                  face_uv(0) if e == 0 else dark,
                                  dark if e == 0 else face_uv(1)))
        return out

    # ----------------------------------------------------------- assembly
    def build_lod(self, level):
        import bmesh
        import roof_safety
        from asset_build import to_object
        parts = [self.load(level)] + self.frame(level)
        if level == 0:
            parts += self.loose_logs()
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
        """The frame's outline is the footprint: the end beams' outer edges,
        and the logs lie within them. No door and no storey."""
        x, y = LX / 2.0, LY / 2.0
        return {"hero": False, "dwellings": 0, "footprint": [(-x, -y), (x, -y), (x, y), (-x, y)],
                "storeys": [], "doors": []}
