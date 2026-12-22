# SPDX-License-Identifier: GPL-3.0-or-later

"""The car kit's texture half: a car's 1024 atlas painted from its own faces.

    import car_atlas
    car_atlas.main(CAR, ART, HERE)       # python3 <car>_atlas.py export

writes export/<asset>_albedo_plain.png, _orm.png, _normal.png and
_emission.png, and glass_texels.png beside the car's scripts. CAR is the
car_kit.Car; every body face of every tier is rasterised into its projected
island in its kind's material, LOD0 last, so the atlas and the mesh cannot
drift apart. What does not describe one car is painted here from the shape
alone: the sills, the wheels in their arches and the arch lips, the grille
and intake cells, the plates and their holders, the lenses' pictures, the
wheel face and the tread, the far tiers' blocks, the glass with its printed
band, road dirt, the emission and the glass texels.

What a new car supplies (*art*: a module, class or namespace)
-------------------------------------------------------------
* VARIANTS and DEFAULT_VARIANT (for its build.py).
* ART: its artwork per island, {"side": [...], "top": [...], "front":
  [...], "rear": [...]}, drawn in order over the faces' own materials.
  Each entry is (op, arguments..., {options}) for a Panel method, or a
  function taking the Panel. Islands are drawn in their own metres (u, v):
  the side in (s, z), the top in (s, x), the ends in (x, z). The ops:

      ("line_u", u, v0, v1)        a shut line at u from v0 to v1
      ("line_v", v, u0, u1)        a shut line at v from u0 to u1
      ("arc", (cu, cv), r)         a shut line round a centre
      ("seg", (u, v), (u, v), r)   a line between two points, r either side
      ("rrect", u0, u1, v0, v1, r) a rounded rectangle
      ("band", v0, v1, u0, u1)     the field between bounds
      ("ring", u0, u1, v0, v1, r, r_inner)     a rounded outline (a flap)
      ("handle", s0, s1)           a door handle in its scallop (side)
      ("press", row, s0, s1)       a pressed break along a side row (side)
      ("bonnet", ...), ("cowl",)   the bonnet's shut lines, the cowl (top)
      ("grille",), ("intake",), ("plate",)     the cells' pictures (ends)

  A bound is a number, None (open), or follows a profile: ("belt", d) and
  ("glass_top", d) on the side, ("gb", d) the glass's foot on the top,
  ("row", name, d) a side row's height on the side and a cap row's on the
  ends. Options: a line is a groove (w=, depth=, shade=, lip=) unless it
  names mid=, height=, add_h= or ao=, which paint; on= the materials it
  may cover (the paint by default, None for any); clip=(u0, u1, v0, v1);
  only= one island ("side_r").
* LENS_STYLE, (lamp id, end) -> the lens's picture ("projector",
  "reflector", "strip", "indicator", "ribs", "guide", "bars", "dots",
  "clear", "bulb"; plain otherwise), and UNITS, the lamp ids that make one
  lamp unit at each end.
* OPTS, optional: any of DEFAULT_OPTS's numbers. Its wheel dict may add
  slot=(half-width, r0, r1), a dark slot down the middle of each spoke
  (twin spokes); rough={material: (roughness, metallic)} replaces ROUGH's
  entries for this car (gloss-black pillar tape instead of satin);
  grow_exact=True fills the grown trim and glass outlines whole, where
  the default leaves a strip inside an edge to what was drawn before.

Run in system Python (scipy and Pillow are imported where they are used);
build.py imports the car's atlas module in Blender for its names alone.
"""

import os

import numpy as np

import atlas
import car_kit
import glazing
import vehicle_ids as vi

# ================================================================ materials
M = dict(paint=1, lip=2, grille=3, intake=4, pillar=5, sail=35, under=6, liner=7, plate=8,
         plate_rim=9, glass=10, tread=11, tyre=12, rim=13, wheel_inner=14, mirror_glass=15,
         rail=16, seal=17, rim_dark=18, gap=19, handle=20, lens_body=21, chrome=22,
         glass_dark=23, pic_red=24, pic_amber=25, pic_white=26, disc=27, hl_chrome=28)
M_LENS = {lid: 40 + lid for lid in range(1, 16)}
SRGB = {M["paint"]: (228, 228, 228), M["lip"]: (40, 41, 42), M["grille"]: (24, 25, 26),
        M["intake"]: (30, 31, 32), M["pillar"]: (25, 26, 27), M["under"]: (20, 20, 21),
        M["liner"]: (38, 38, 39), M["plate"]: (238, 238, 234), M["plate_rim"]: (40, 42, 44),
        M["glass"]: glazing.BASE, M["tread"]: (40, 40, 40), M["tyre"]: (30, 30, 31),
        M["rim"]: (186, 188, 190), M["wheel_inner"]: (22, 22, 23),
        M["mirror_glass"]: (120, 124, 128), M["rail"]: (52, 53, 55), M["seal"]: (22, 22, 23),
        M["rim_dark"]: (60, 61, 63), M["gap"]: (120, 120, 120), M["handle"]: (205, 205, 205),
        M["lens_body"]: (110, 112, 114), M["chrome"]: (176, 178, 180),
        M["glass_dark"]: (44, 47, 50), M["sail"]: (24, 24, 25), M["pic_red"]: (110, 30, 28),
        M["pic_amber"]: (150, 90, 30), M["pic_white"]: (165, 167, 165), M["disc"]: (24, 24, 26),
        M["hl_chrome"]: (206, 208, 210)}
ROUGH = {M["paint"]: (0.32, 0.0), M["lip"]: (0.86, 0.0), M["grille"]: (0.55, 0.0),
         M["intake"]: (0.62, 0.0), M["pillar"]: (0.42, 0.0), M["under"]: (0.9, 0.0),
         M["liner"]: (0.92, 0.0), M["plate"]: (0.45, 0.0), M["plate_rim"]: (0.5, 0.0),
         M["glass"]: (glazing.ROUGHNESS, 0.0), M["tread"]: (0.9, 0.0), M["tyre"]: (0.88, 0.0),
         M["rim"]: (0.35, 0.85), M["wheel_inner"]: (0.85, 0.0), M["mirror_glass"]: (0.06, 0.9),
         M["rail"]: (0.5, 0.0), M["seal"]: (0.6, 0.0), M["rim_dark"]: (0.5, 0.0),
         M["gap"]: (0.5, 0.0), M["handle"]: (0.32, 0.0), M["lens_body"]: (0.2, 0.0),
         M["chrome"]: (0.25, 0.0), M["sail"]: (0.62, 0.0), M["glass_dark"]: (0.1, 0.0),
         M["pic_red"]: (0.2, 0.0), M["pic_amber"]: (0.2, 0.0), M["pic_white"]: (0.2, 0.0),
         M["disc"]: (0.9, 0.0), M["hl_chrome"]: (0.25, 0.55)}
LENS_UNLIT = {"red": (128, 28, 26), "amber": (196, 112, 30), "white": (172, 175, 174)}
for _lid in range(1, 16):
    SRGB[M_LENS[_lid]] = LENS_UNLIT[vi.lamp_colour(_lid)]
    ROUGH[M_LENS[_lid]] = (0.12, 0.0)          # glossy lenses: the ORM's alone
KIND_MID = {"paint": M["paint"], "lip": M["lip"], "grille": M["grille"],
            "intake": M["intake"], "pillar": M["pillar"], "sail": M["sail"],
            "under": M["under"], "liner": M["liner"], "reflector": M["pic_red"],
            "seal": M["seal"], "pod": M["lip"]}
BODY = (M["paint"],)

SEAM = 0.0135                   # a panel gap's painted width: 1.7 texels, to read at 30 m
DEFAULT_OPTS = dict(
    cabin_level=0.25,           # the lit cabin's share of night_rooms()
    glass_base=(52, 56, 60),    # neutral dark, a touch cool: inside the band
    frit=0.42,                  # the printed band's albedo, as a share of the glass's
    frit_px={32: (4.0, 8.0), 35: (5.5, 12.0)},  # glass id -> band width, inner corner radius
    wiper_px=(2.4, 3.2),        # the rear wiper's printed arm width and pivot radius, texels
    arch_trim=0.008,            # the dark trim edge round each wheel arch
    sill=0.004,                 # the sill's black, this far over the S1 row
    under_z=0.185,              # under the sills: shadow below this height
    side_rim=(0.26, 0.05),      # the far tiers' wheels in the arches: rim and hub radius
    bonnet_gap=0.006,           # the bonnet's shut lines: a deeper groove, to catch the light
    row_x=(0.0, 0.89, 40),      # the ends' rows sampled across x: from, to, samples
    grow_exact=False,           # the grown trim and glass outlines filled whole (polygon())
    gb_s=(1.30, 3.92, 80),      # the glass's foot sampled along s
    # the wheel face: radii in metres (the sidewall's roll and rib, the bead
    # gap, the rim lip, the dish wall, the spokes' windows, the hub, its cap
    # and nuts) and the spokes
    wheel=dict(roll=0.300, rib=0.268, bead=(0.226, 0.234), lip=0.212, wall=0.200,
               window=(0.072, 0.192), spoke=(0.022, 0.045, 0.12), spokes=5, hub=0.062,
               cap=0.034, nut=(0.046, 0.007, 0.06)),
)


# ================================================================ raster
def polygon(c, pts, mid=None, shade=None, ao=None, height=None, grow=0.0, exact=False):
    """Fill a polygon given in atlas pixels (even-odd, per sample), grown
    by *grow* pixels all round its outline (a true offset: a thin sliver
    grows across its width too). Without *exact* an edge's band joins the
    parity count before the later edges are counted, which leaves a strip
    just inside that edge unfilled: whatever was drawn there before shows
    (a neighbour's grown trim, as a ragged foot under a grille)."""
    pts = np.asarray(pts, float)
    x0, y0 = pts.min(axis=0) - 1 - grow
    x1, y1 = pts.max(axis=0) + 1 + grow

    def test(X, Y):
        inside = np.zeros(X.shape, bool)
        band = np.zeros(X.shape, bool) if exact else inside
        n = len(pts)
        for i in range(n):
            (ax, ay), (bx, by) = pts[i], pts[(i + 1) % n]
            cond = (ay > Y) != (by > Y)
            with np.errstate(divide="ignore", invalid="ignore"):
                xc = ax + (Y - ay) * (bx - ax) / (by - ay)
            inside ^= cond & (X < xc)
            if grow > 0:
                dx, dy = bx - ax, by - ay
                ll = max(dx * dx + dy * dy, 1e-12)
                t = np.clip(((X - ax) * dx + (Y - ay) * dy) / ll, 0.0, 1.0)
                band |= np.hypot(X - ax - t * dx, Y - ay - t * dy) <= grow
        return inside | band
    c.shape(x0, x1, y0, y1, test, mid, shade, ao, height)


def dilated(pts, r):
    """A polygon grown by r pixels about its centroid (enough for the
    convex cells used here)."""
    pts = np.asarray(pts, float)
    cen = pts.mean(axis=0)
    d = pts - cen
    ln = np.linalg.norm(d, axis=1, keepdims=True)
    return cen + d * (1 + r / np.maximum(ln, 1e-6))


def near(a, b, w=SEAM):
    return np.abs(a - b) <= w / 2.0


def seg_dist(s, z, p0, p1):
    (a0, b0), (a1, b1) = p0, p1
    ds, dz = a1 - a0, b1 - b0
    t = np.clip(((s - a0) * ds + (z - b0) * dz) / (ds * ds + dz * dz), 0.0, 1.0)
    return np.hypot(s - (a0 + t * ds), z - (b0 + t * dz))


def rrect(u, v, u0, u1, v0, v1, r):
    """A rounded rectangle mask."""
    du = np.clip(np.maximum(u0 + r - u, u - (u1 - r)), 0, None)
    dv = np.clip(np.maximum(v0 + r - v, v - (v1 - r)), 0, None)
    return np.hypot(du, dv) <= r


def eroded(m, px):
    """A sample mask shrunk by px atlas pixels at its top and its foot only:
    a frame's rails. The slanted sides stay the mesh's own edges, crisp at
    any distance."""
    from scipy import ndimage
    n = max(1, int(round(px * atlas.SS)))
    return ndimage.binary_erosion(m, structure=np.ones((3, 1), bool), iterations=n)


class Region:
    """Masks over one island in world terms, painted in place: U and V are
    its samples in metres from the rect's mapped origin (the projections'
    one-pixel offset)."""

    def __init__(self, c, rect, ppm):
        self.c = c
        x, y, w, h = rect
        self.sy, self.sx, Y_, X_ = c.field(x, x + w, y, y + h)
        self.U, self.V = (X_ - x - 1.0) / ppm, (Y_ - y - 1.0) / ppm

    def mid(self):
        return self.c.mid[self.sy, self.sx]

    def put(self, m, mid=None, shade=None, add_h=None, ao=None, height=None, on=None):
        if on is not None:
            m = m & np.isin(self.mid(), on)
        if not np.any(m):
            return
        c, sy, sx = self.c, self.sy, self.sx
        if mid is not None:
            a = c.mid[sy, sx]
            a[m] = mid
            c.mid[sy, sx] = a
        if shade is not None:
            a = c.shade[sy, sx]
            a[m] *= shade
            c.shade[sy, sx] = a
        if height is not None:
            a = c.height[sy, sx]
            a[m] = height
            c.height[sy, sx] = a
        if add_h is not None:
            a = c.height[sy, sx]
            a[m] += add_h
            c.height[sy, sx] = a
        if ao is not None:
            a = c.ao[sy, sx]
            a[m] = np.minimum(a[m], ao)
            c.ao[sy, sx] = a

    def groove(self, m, depth=0.004, shade=0.10, on=None, lip=None):
        """A panel gap: dark (sRGB about 70 on the field), grooved, and
        optionally a slightly raised lip on one side that catches light."""
        self.put(m, shade=shade, add_h=-depth, ao=0.7, on=on)
        if lip is not None:
            self.put(lip & ~m, add_h=0.0015, on=on)


class Panel(Region):
    """One island in its own metres, u and v (the side: s and z; the top: s
    and x; an end: x and z), with the ops a car's ART tables draw with."""

    def __init__(self, painter, c, kind, rect, isl=None):
        car = painter.car
        Region.__init__(self, c, rect, car.PPM)
        self.painter, self.car, self.o = painter, car, painter.o
        self.kind, self.isl = kind, isl or kind
        if kind == "side":
            self.u, self.v = (self.U if isl == "side_l" else car.L - self.U), self.V
        elif kind == "top":
            self.u, self.v = self.U, self.V
        else:
            self.u, self.v = self.U, self.V + car.PROJ[kind + "_z"]
        self._curves = {}

    # ------------------------------------------------------------ bounds
    def at(self, b):
        """A bound's value: None, a number, or (profile, [row,] offset)
        sampled over the island."""
        if b is None or isinstance(b, (int, float)):
            return b
        key = b[:2] if b[0] == "row" else b[:1]
        rest = b[len(key):]
        if key not in self._curves:
            self._curves[key] = self._curve(*key)
        return self._curves[key] + rest[0] if rest else self._curves[key]

    def _curve(self, name, row=None):
        car, u = self.car, self.u
        if name == "belt":
            return np.interp(u, [a for a, _ in car.BELT], [b for _, b in car.BELT])
        if name == "glass_top":
            return np.interp(u, [a for a, _ in car.GLASS_TOP], [b for _, b in car.GLASS_TOP])
        if name == "gb":
            ss = np.linspace(*self.o["gb_s"])
            return np.interp(u, ss, [car.gb_x(v) for v in ss])
        if name == "row" and self.kind == "side":
            return np.array([car.z_side(row, v) for v in u[0]])[None, :]
        if name == "row":
            xs = np.linspace(*self.o["row_x"])
            return np.interp(u, xs, [car.cap_z(self.kind, row, v) for v in xs])
        raise KeyError(name)

    # ------------------------------------------------------------ drawing
    def draw(self, m, w=None, mid=None, shade=None, add_h=None, ao=None, height=None,
             on=("paint",), depth=0.004, lip=None, clip=None, only=None):
        """Paint mask *m* (mid=, height=, add_h=, ao=, shade=), or groove it
        as a panel gap when none of the first four is given."""
        del w
        if only is not None and only != self.isl:
            return
        if clip is not None:
            for arr, (lo, hi) in ((self.u, clip[:2]), (self.v, clip[2:])):
                if lo is not None:
                    m = m & (arr > self.at(lo))
                if hi is not None:
                    m = m & (arr < self.at(hi))
        on = None if on is None else tuple(M[k] for k in on)
        if mid is None and add_h is None and ao is None and height is None:
            self.groove(m, depth=depth, shade=0.10 if shade is None else shade, on=on, lip=lip)
        else:
            self.put(m, mid=None if mid is None else M[mid], shade=shade, add_h=add_h, ao=ao,
                     height=height, on=on)

    def run(self, ops):
        for op in ops:
            if callable(op):
                op(self)
                continue
            has = isinstance(op[-1], dict)
            getattr(self, op[0])(*(op[1:-1] if has else op[1:]), **(op[-1] if has else {}))

    def line_u(self, u, v0=None, v1=None, **a):
        self.draw(near(self.u, self.at(u), a.get("w", SEAM)), clip=(None, None, v0, v1), **a)

    def line_v(self, v, u0=None, u1=None, **a):
        self.draw(near(self.v, self.at(v), a.get("w", SEAM)), clip=(u0, u1, None, None), **a)

    def arc(self, centre, r, **a):
        ra = np.hypot(self.u - centre[0], self.v - centre[1])
        self.draw(near(ra, r, a.get("w", SEAM)), **a)

    def seg(self, p0, p1, r, **a):
        self.draw(seg_dist(self.u, self.v, p0, p1) < r, **a)

    def rrect(self, u0, u1, v0, v1, r, **a):
        self.draw(rrect(self.u, self.v, u0, u1, v0, v1, r), **a)

    def band(self, v0=None, v1=None, u0=None, u1=None, **a):
        self.draw(np.ones(self.u.shape, bool), clip=(u0, u1, v0, v1), **a)

    def ring(self, u0, u1, v0, v1, r, r_inner, **a):
        """A rounded outline, a seam wide: a filler flap."""
        w = a.get("w", SEAM)
        outer = rrect(self.u, self.v, u0, u1, v0, v1, r)
        inner = rrect(self.u, self.v, u0 + w, u1 - w, v0 + w, v1 - w, r_inner)
        self.draw(outer & ~inner, **a)

    # ------------------------------------------------------------ side
    def side_base(self):
        """What every car's side has: the black sill and the shadow under it,
        the wheels in their arches for the far tiers, the arch lips."""
        car, o, R = self.car, self.o, self
        s, z = self.u, self.v
        # the black sill and lips up to the S1 row, so their thin faces find
        # black on both sides of their outline; under the sills, shadow
        z1 = self.at(("row", car.SILL[1]))
        R.put(z < z1 + o["sill"], mid=M["lip"])
        R.put(z < o["under_z"], mid=M["under"])
        # the wheels in their arches, for LOD2/LOD3; liners round them
        trim = o["arch_trim"]
        for sa in car.S_AXLE:
            r = np.hypot(s - sa, z - (car.WHEEL_R + car.ARCH_DZ))
            rw = np.hypot(s - sa, z - car.WHEEL_R)
            # (only LOD2's painted sides sample these: a light rim in a thin
            # dark tyre, the arch gap left as paint, so they keep the paint's
            # brightness at the tier switch)
            hole = r < car.ARCH_R
            R.put(hole & (rw < car.WHEEL_R), mid=M["tyre"])
            R.put(hole & (rw < o["side_rim"][0]), mid=M["rim"])
            R.put(hole & (rw < o["side_rim"][1]), mid=M["rim_dark"])
            # the arch lip: a slim dark trim edge round the opening (it also
            # rounds the cut's facets), then the body's raised, rolled lip
            R.put((r >= car.ARCH_R) & (r < car.ARCH_R + trim), mid=M["lip"], height=0.002,
                  on=BODY)
            R.put((r >= car.ARCH_R + trim) & (r < car.ARCH_R + 0.026), shade=0.93, add_h=0.004,
                  on=BODY)
            R.put((r >= car.ARCH_R + 0.026) & (r < car.ARCH_R + 0.034), shade=0.96, add_h=0.002,
                  on=BODY)

    def handle(self, s0, s1, drop=0.100, hz=0.038, depth=0.012, grip=(0.84, 0.000, 0.020, 0.010),
               height=0.008):
        """A door handle from s0 to s1: a grip across a scallop dished into
        the door, *drop* under the shoulder crease."""
        c, s, z = self.c, self.u, self.v
        zcr = self.at(("row", self.car.CREASE_ROW))
        sm, hs = (s0 + s1) / 2.0, (s1 - s0) / 2.0
        zc = zcr - drop
        rr = ((s - sm) / hs) ** 2 + ((z - zc) / hz) ** 2
        dish = rr < 1.0
        hh = c.height[self.sy, self.sx]
        mm = dish & np.isin(self.mid(), BODY)
        hh[mm] -= (depth * (1.0 - rr))[mm]
        c.height[self.sy, self.sx] = hh
        self.put(dish, shade=1.0, ao=0.65, on=BODY)
        sha = c.shade[self.sy, self.sx]
        sha[mm] *= np.clip(0.72 + 0.30 * (zc + hz - z) / (2 * hz), 0.70, 1.0)[mm]
        c.shade[self.sy, self.sx] = sha
        self.put(rrect(s, z, sm - hs * grip[0], sm + hs * grip[0], zc + grip[1], zc + grip[2],
                       grip[3]), mid=M["handle"], height=height)

    def press(self, row, s0, s1, fade=0.10, lift=0.015, turn=0.030, depth=0.004, above=None):
        """A break pressed a little deeper than the mesh has it, along side
        row *row* from s0 to s1: below the line the skin sits *depth* in,
        over a *turn*; it fades out at both ends."""
        c, s, z = self.c, self.u, self.v
        zb = self.at(("row", row))
        fd = np.clip((s - s0) / fade, 0, 1) * np.clip((s1 - s) / fade, 0, 1)
        t = np.clip((zb + lift - z) / turn, 0, 1)
        hh = c.height[self.sy, self.sx]
        mm = np.isin(self.mid(), BODY)
        if above is not None:
            mm = mm & (z > above)
        hh[mm] -= (depth * fd * t * t * (3 - 2 * t))[mm]
        c.height[self.sy, self.sx] = hh

    # ------------------------------------------------------------ top
    def cowl_s(self, x, s0, bow, half):
        return s0 + bow * (np.asarray(x) / half) ** 2

    def bonnet(self, x_f, x_r, knots, cowl, lead=0.012, back=0.046):
        """The bonnet's shut lines: its front edge *lead* behind the leading
        edge out to x_f, and from there each side line back through *knots*
        ((s, x), ...) to x_r at the cowl (*cowl*: s on the centre line, its
        bow and the half-width of the bow), *back* ahead of the glass. A
        raised lip outboard of the gap catches the light."""
        car, s, x = self.car, self.u, self.v
        gap = self.o["bonnet_gap"]
        s_f = car.cap_s("front", car.BELT_ROW, x_f) + lead
        s_r = float(self.cowl_s(x_r, *cowl)) - back
        ks = [s_f] + [k[0] for k in knots] + [s_r]
        kx = [x_f] + [k[1] for k in knots] + [x_r]
        shut = np.array([car_kit.pchip(ks, kx, v) for v in s[0]])[None, :]
        run = (s > s_f - SEAM / 2) & (s < s_r + SEAM / 2)
        self.groove(near(x, shut) & run, depth=gap, on=BODY,
                    lip=(x - shut > SEAM / 2) & (x - shut < SEAM / 2 + 0.006) & run)
        xs = np.linspace(0.0, x_f, 32)
        edge = np.interp(x, xs, [car.cap_s("front", car.BELT_ROW, v) for v in xs]) + lead
        self.groove(near(s, edge) & (x < x_f + SEAM / 2), depth=gap, on=BODY,
                    lip=(s - edge > SEAM / 2) & (s - edge < SEAM / 2 + 0.006) & (x < x_f))

    def cowl(self, cowl, back=0.046, ahead=0.01, x=0.69, x_groove=0.71, slat=(0.05, 0.012),
             slat_s=(0.036, 0.012)):
        """The cowl panel under the wipers: black from the bonnet's rear edge
        to the glass, with its louvres."""
        s, xx = self.u, self.v
        sc = self.cowl_s(xx, *cowl)
        m = (s > sc - back) & (s < sc + ahead) & (xx < x)
        self.groove(near(s, sc - back) & (xx < x_groove), depth=self.o["bonnet_gap"], on=BODY)
        self.put(m, mid=M["lip"], on=BODY)
        self.put(m & (np.mod(xx, slat[0]) < slat[1]) & (s > sc - slat_s[0]) & (s < sc - slat_s[1]),
                 shade=0.6, add_h=-0.003)

    # ------------------------------------------------------------ ends
    def grille(self, frame=2.6, pitch=0.028, phase=0.634, bar=0.011):
        """The grille, whatever its cells' outline: a dark grey frame,
        horizontal slats over darkness (the cells were rastered a texel past
        their outline, so the frame's edge finds frame, never paint)."""
        z = self.v
        g = self.mid() == M["grille"]
        gin = eroded(g, frame)
        self.put(g, mid=M["rim_dark"], height=0.002)
        self.put(gin, mid=M["grille"], height=-0.006)
        self.put(gin & (np.mod(z - phase, pitch) < bar), mid=M["rim_dark"], height=0.004)

    def intake(self, frame=2.2, pitch=0.034, phase=0.2865, bar=0.008):
        """The lower intake: its frame and mesh."""
        x, z = self.u, self.v
        g = self.mid() == M["intake"]
        iin = eroded(g, frame)
        self.put(g, mid=M["rim_dark"], height=0.004)
        self.put(iin, mid=M["intake"], height=-0.006)
        mesh = iin & ((np.mod(x, pitch) < bar) | (np.mod(z - phase, pitch) < bar))
        self.put(mesh, mid=M["rim_dark"], height=-0.002)

    def plate(self):
        """The plate's holder: a black plinth a little larger than the plate
        (the plate's own faces map to their rect; the light patch inside the
        holder is what the far tiers' bumper face shows there)."""
        car, x, z = self.car, self.u, self.v
        pz0, pz1 = car.PLATE_Z[self.kind]
        self.put(rrect(x, z, -1.0, car.PLATE_W / 2 + 0.020, pz0 - 0.012, pz1 + 0.012, 0.012),
                 mid=M["lip"], height=0.004, on=BODY)
        self.put(rrect(x, z, -1.0, car.PLATE_W / 2, pz0, pz1, 0.004), mid=M["paint"],
                 height=0.006)


# ================================================================ the painter
def vehicle_glass(mask, rgb, base):
    """The panes neutral dark with a gentle falloff toward their foot and a
    little grain, per pane (glazing's components): a car's glass, without
    rooms()' lit far wall, which reads as a stain on a windscreen."""
    out = np.asarray(rgb, np.float32).copy()
    for y0, y1, x0, x1 in glazing.components(glazing._dilate(mask, 2)):
        sub = mask[y0:y1, x0:x1]
        if not sub.any():
            continue
        hgt = max(1, y1 - y0 - 1)
        t = (np.arange(y1 - y0, dtype=np.float32) / hgt)[:, None]
        rs = np.random.RandomState(glazing._seed((y0, y1, x0, x1)))
        lvl = rs.uniform(0.92, 1.06)
        tile = (np.asarray(base, np.float32) * lvl
                * (0.86 + 0.22 * t)[..., None]
                * glazing._grain((y1 - y0, x1 - x0), rs, 0.03)[..., None])
        region = out[y0:y1, x0:x1]
        region[sub] = np.broadcast_to(tile, region.shape)[sub]
    return out


def unit_edges(car, faces):
    """(outline, joints): the edges of *faces* no other of them shares,
    whole or in part (a cell cut in two meets its neighbour's uncut edge),
    and the edges where two of them with different lamp ids meet; each as
    (face, corner index) pairs."""
    outline, joints = [], []
    segs = [(g, np.array(g.pts[k]), np.array(g.pts[(k + 1) % len(g.pts)]))
            for g in faces for k in range(len(g.pts))]
    for f in faces:
        n = len(f.pts)
        for k in range(n):
            m = (np.array(f.pts[k]) + np.array(f.pts[(k + 1) % n])) / 2.0
            other = None
            for g, a, b in segs:
                if g is f:
                    continue
                d = b - a
                t = min(max(float((m - a) @ d) / max(float(d @ d), 1e-12), 0.0), 1.0)
                if np.linalg.norm(m - a - t * d) < 2e-4:
                    other = g
                    break
            if other is None:
                outline.append((f, k))
            elif car.lens_key(other) != car.lens_key(f):
                joints.append((f, k))
    return outline, joints


class Painter:
    """A car's atlas: Painter(car, art).export(out_dir, here)."""

    def __init__(self, car, art):
        self.car, self.art = car, art
        self.o = dict(DEFAULT_OPTS, **getattr(art, "OPTS", {}))
        self.ops = getattr(art, "ART", {})
        self.lens_style = getattr(art, "LENS_STYLE", {})
        self.units = getattr(art, "UNITS", {"front": (4, 7, 8, 9), "rear": (1, 3, 4, 6)})

    def tiers(self):
        return {lv: self.car.tier(lv) for lv in self.car.LEVELS_BUILT}

    # ------------------------------------------------------------ paint
    def paint(self):
        S = self.car
        c = atlas.Canvas(size=S.ATLAS, ss=atlas.SS, ppm=S.PPM)
        T = self.tiers()
        order = sorted(T, reverse=True)          # LOD0 last: it owns the texels
        exact = self.o["grow_exact"]
        # the projected islands start as paint, so a face sampling past its own
        # outline (a pillar's edge by the windscreen) finds body colour there
        for rect in (S.R_SIDE_L, S.R_SIDE_R, S.R_TOP, S.R_FRONT, S.R_REAR):
            x, y, w, h = rect
            c.paint(x, x + w, y, y + h, mid=M["paint"])
        # body islands, by face kind
        for lv in order:
            for f in T[lv]["body"]:
                if f.island in ("side_l", "side_r", "top", "front", "rear", "under"):
                    polygon(c, dilated(f.uv, 0.6), mid=KIND_MID.get(f.kind, M["paint"]))
            for cut in T[lv]["cutters"]:
                for f in cut:
                    polygon(c, f.uv, mid=M["liner"])
        # unpainted trim (lips, grille, intake, pillars, cowl) a texel past its
        # outline: a face filters a texel beyond its edge, and a trim face must
        # find trim there, never paint (a light fringe); paint finding trim
        # reads as a thin dark gap line
        for lv in (1, 0):
            for f in T[lv]["body"]:
                if f.island in ("side_l", "side_r", "top", "front", "rear") and not f.paint \
                        and f.kind in KIND_MID:
                    polygon(c, f.uv, mid=KIND_MID[f.kind], grow=1.3, exact=exact)
        self.lod3_gaps(c, T)
        # glass: the union of every tier's panes, a pixel wide
        for lv in order:
            for f in T[lv]["body"]:
                if f.kind == "glass":
                    polygon(c, f.uv, mid=M["glass"], grow=1.2, exact=exact)
        for isl, rect in (("side_l", S.R_SIDE_L), ("side_r", S.R_SIDE_R)):
            P = Panel(self, c, "side", rect, isl)
            P.side_base()
            P.run(self.ops.get("side", ()))
        Panel(self, c, "top", S.R_TOP).run(self.ops.get("top", ()))
        Panel(self, c, "front", S.R_FRONT).run(self.ops.get("front", ()))
        Panel(self, c, "rear", S.R_REAR).run(self.ops.get("rear", ()))
        self.paint_lenses(c)
        self.paint_plate(c)
        self.paint_wheels(c)
        # LOD3's uniform blocks: light paint at about the tiers' painted level,
        # dark glass, dark under-body
        for rect, mid, sh in ((S.R_L3_PAINT, M["paint"], 0.93),
                              (S.R_L3_GLASS, M["glass_dark"], 1.0),
                              (S.R_L3_UNDER, M["under"], 1.0)):
            x, y, w, h = rect
            c.paint(x, x + w, y, y + h, mid=mid, shade=sh, height=0.0)
        for name, rect in (("paint", S.R_FLAT_PAINT), ("mirror_glass", S.R_MIRROR_GLASS),
                           ("rail", S.R_RAIL), ("under", S.R_UNDER),
                           ("pic_red", S.R_REFLECTOR)) \
                + tuple((mat, getattr(S, r)) for r, mat in S.FLAT_KINDS.values()):
            x, y, w, h = rect
            c.paint(x, x + w, y, y + h, mid=M[name])
        return c

    def lod3_gaps(self, c, T):
        """Texels no LOD0 or LOD1 face samples, painted for the flat LOD3 sides
        (and LOD2's): the side glass dark, the lamps as unlit colour, the
        wheels in their arches, the shadow under the sills."""
        S = self.car
        for f in T[0]["body"]:
            if f.kind == "glass" and S.GLASS_ISLAND.get(f.surface) == "glass_side":
                for isl in ("side_l", "side_r"):
                    polygon(c, [S.project(isl, (x if isl == "side_l" else -abs(x), y, z))
                                for x, y, z in ((abs(p[0]), p[1], p[2]) for p in f.pts)],
                            mid=M["glass_dark"])
            if f.kind == "lamp" and abs(f.normal()[0]) > 0.5:
                # neutral: coarser tiers' painted faces may sample these texels
                mid = M["paint"] if f.surface in (1, 2, 3, 4, 5, 11) else M["pic_white"]
                isl = "side_l" if f.centre()[0] > 0 else "side_r"
                polygon(c, dilated([S.project(isl, p) for p in f.pts], 0.6), mid=mid)

    # ------------------------------------------------------------ lenses
    def unit_faces(self, end):
        """The left unit's LOD0 faces at one end: cap cells and the tip on the side."""
        S = self.car
        return [f for f in S.tier(0)["body"]
                if f.kind == "lamp" and f.centre()[0] > 0 and S.lens_key(f)[1] == end
                and S.lens_key(f)[0] in self.units[end]]

    def paint_lenses(self, c):
        """The lamp pictures (pale lenses with soft reflector shading, the
        amber end cell, ribbed red clusters), painted at LENS_PPM so their
        edges are crisper; pixel sizes below are in body texels (F scales
        them). LENS_STYLE names each lens's picture."""
        S = self.car
        F = S.LENS_PPM / 64.0
        units = {end: self.unit_faces(end) for end in self.units}
        cent = {}
        for faces in units.values():
            for f in faces:
                q = np.array(S.lens_uv(f))
                px = 0.5 * abs(sum(q[k][0] * q[(k + 1) % len(q)][1]
                                   - q[(k + 1) % len(q)][0] * q[k][1] for k in range(len(q))))
                cent.setdefault(S.lens_key(f), []).append((px, q.mean(axis=0)))
        for key, ref in S.lens_refs().items():
            x, y, w, h = ref["rect"]
            c.paint(x, x + w, y, y + h, mid=M_LENS[key[0]], shade=1.0, height=0.0)
            sy, sx, Y_, X_ = c.field(x, x + w, y, y + h)
            u, v = X_ - x, Y_ - y
            sh = np.ones(u.shape, np.float32)
            hh = np.zeros(u.shape, np.float32)
            style = self.lens_style.get(key, "plain")
            cx, cy = w / 2.0, h / 2.0
            tall = h - 6.0
            if key in cent:
                # a unit's cell is no rectangle: its picture sits on the cell's
                # own centre of area and is sized from its mean height
                ar = np.array([a for a, _ in cent[key]])
                pc = np.array([p for _, p in cent[key]])
                cx, cy = (pc * ar[:, None]).sum(axis=0) / ar.sum() - (x, y)
                tall = ar.sum() / (w - 6.0)
            md = np.full(u.shape, M_LENS[key[0]], np.uint8)
            if style in ("projector", "reflector"):
                # the headlamp's inside behind a clear lens: a bright metallic
                # housing, darker under its roof; no glints (the lens's gloss is
                # the ORM's) and no ring round a dot
                md[:] = M["hl_chrome"]
                sh *= 0.94
                sh *= 0.80 + 0.20 * np.clip((h - v) / (h * 0.32), 0, 1)
            if style == "reflector":
                # the high beam: a fluted reflector bowl, wider than tall, the
                # flutes upright, lighter toward its foot; a small bulb shield
                bw, bh = 0.86 * tall, 0.37 * tall
                bowl = rrect(u, v, cx - bw, cx + bw, cy - bh, cy + bh, 0.8 * bh)
                edge = rrect(u, v, cx - bw - 1.1, cx + bw + 1.1, cy - bh - 1.1, cy + bh + 1.1,
                             0.8 * bh + 1.1) & ~bowl
                t = np.clip((v - (cy - bh)) / (2 * bh), 0, 1)
                flute = np.where(np.mod(u - cx, 3.4) < 1.7, 1.07, 0.93)
                sh[bowl] = ((1.10 - 0.20 * t) * flute)[bowl]
                sh[edge] = 0.70
                hh[bowl] = (-0.005 * (1 - ((v - cy) / bh) ** 2).clip(0, 1))[bowl]
                shield = rrect(u, v, cx - 3.0, cx + 3.0, cy - 1.5, cy + 1.5, 1.5)
                sh[shield] = 0.66
            elif style == "projector":
                # the low beam: a projector's glass lens in a square shroud, the
                # lens glossy and darker, its lower half shaded by the cut-off
                hs = 0.42 * tall
                shroud = rrect(u, v, cx - hs, cx + hs, cy - hs, cy + hs, 0.35 * hs)
                edge = rrect(u, v, cx - hs - 1.1, cx + hs + 1.1, cy - hs - 1.1, cy + hs + 1.1,
                             0.35 * hs + 1.1) & ~shroud
                sh[shroud] = 1.10
                sh[edge] = 0.70
                r = np.hypot(u - cx, v - cy)
                lens = r < 0.72 * hs
                md[lens] = M_LENS[key[0]]
                sh[lens] = np.where(v < cy - 0.1 * hs, 0.60, 0.74)[lens]
                hh[lens] = (0.004 * (1 - (r / (0.72 * hs)) ** 2))[lens]
            elif style == "strip":
                sh *= 0.96
            elif style == "ribs":
                sh[np.mod(v, 2.0 * F) < 0.8 * F] *= 0.78
            elif style == "guide":
                # a lighter light guide across a ribbed red field
                sh[np.mod(v, 1.6 * F) < 0.6 * F] *= 0.80
                sh[np.abs(v - cy) < max(1.2 * F, tall * 0.10)] *= 1.50
            elif style == "bars":
                sh[np.mod(v, 1.6 * F) < 0.6 * F] *= 0.80
                sh[np.abs(v - cy) < max(1.2 * F, tall * 0.10)] *= 1.50
            elif style == "indicator":
                # a ribbed amber cell behind the clear lens, out to the end
                sh[np.mod(u, 1.8 * F) < 0.7 * F] *= 0.84
            elif style == "dots":
                sh[(np.mod(u, 2.5 * F) < 1.2 * F) & (np.abs(v - cy) < 1.5 * F)] *= 1.3
            elif style == "clear":
                sh *= 1.12
                sh[np.mod(u, 2.0 * F) < 0.6 * F] *= 0.84
            elif style == "bulb":
                # a lamp behind a clear lens, unlit: the bright housing, and
                # the bulb alone in the lamp's colour
                md[:] = M["hl_chrome"]
                sh *= 0.88
                r = np.hypot((u - cx) / 1.6, v - cy)
                rb = 0.30 * tall
                md[r < rb] = M_LENS[key[0]]
                sh[r < rb] = 1.0
                sh[(r >= rb) & (r < rb + 1.1)] = 0.70
            if key not in cent:
                # a thin dark outline, the first texel inside the faces' mapping
                # (they map to the rect inset 3 texels)
                e = 3.0 + S.LENS_PPM / 112.0
                edge = (u < e) | (u > w - e) | (v < e) | (v > h - e)
                sh[edge] *= 0.45
                hh[edge] = -0.003
            c.mid[sy, sx] = md
            c.shade[sy, sx] = sh
            c.height[sy, sx] = hh
        # the daytime strip: a slim, lighter light guide along the middle of
        # each of its cells (they follow the lamp's foot)
        for f in units.get("front", ()):
            if f.surface != 9 or len(f.pts) != 4:
                continue
            q = np.array(S.lens_uv(f))
            a, b = (q[0] + q[3]) / 2.0, (q[1] + q[2]) / 2.0
            wd = 0.42 * np.linalg.norm(q[3] - q[0])
            d = (b - a) / np.linalg.norm(b - a)
            c.stroke(tuple(a - d * 2.0), tuple(b + d * 2.0), wd, shade=1.16)
        # each unit's joints (a fine dark line where two of its cells meet) and
        # its outline, drawn just inside its own edge, whatever its shape: the
        # dark line where the lens meets the body
        ow = 2.0 * S.LENS_PPM / 112.0
        for faces in units.values():
            outline, joints = unit_edges(S, faces)
            for f, k in joints:
                q = S.lens_uv(f)
                c.stroke(q[k], q[(k + 1) % len(q)], 0.6 * ow, shade=0.62)
            for f, k in outline:
                q = S.lens_uv(f)
                c.stroke(q[k], q[(k + 1) % len(q)], ow, shade=0.45, height=-0.003)
        # the front fog lamps: a dark bezel round a pale lens
        x, y, w, h = S.R_FOGLAMP
        sy, sx, Y_, X_ = c.field(x, x + w, y, y + h)
        rr = np.hypot(X_ - x - w / 2.0, Y_ - y - h / 2.0) / (w / 2.0)
        mid = np.full(rr.shape, M["seal"], np.uint8)
        mid[rr < 0.72] = M["chrome"]
        sh = np.ones(rr.shape, np.float32)
        sh[rr < 0.32] = 0.82
        c.mid[sy, sx] = mid
        c.shade[sy, sx] = sh
        c.height[sy, sx] = np.where(rr < 0.72, 0.004, 0.002).astype(np.float32)

    def paint_plate(self, c):
        S = self.car
        x, y, w, h = S.R_PLATE
        # white round the plate's rect to a 32-texel block, so its coarse mips
        # stay white; the faces map to the rect inset a texel: the border is the
        # next texel
        c.paint(x - 16, x + w + 32, y - 16, y + h + 24, mid=M["plate"], height=0.0)
        c.paint(x, x + w, y, y + h, mid=M["plate_rim"], height=0.0)
        b = 1.0 + S.SC                                   # the inset texel and the border
        c.paint(x + b, x + w - b, y + b, y + h - b, mid=M["plate"], height=0.0)

    # ------------------------------------------------------------ wheels
    def paint_wheels(self, c):
        """The wheel face, shared by all four wheels and every tier: a dark
        sidewall, a dark gap at the bead, a bright rim lip, silver spokes over
        near-black openings, a hub with its cap and nuts. Crisp edges; relief
        a few millimetres at the edges only."""
        S, wa = self.car, self.o["wheel"]
        x, y, w, h = S.R_WHEEL_FACE
        k = (w / 2.0 - 1.0) / S.WHEEL_R
        sy, sx, Y_, X_ = c.field(x, x + w, y, y + h)
        r = np.hypot(X_ - x - w / 2.0, Y_ - y - h / 2.0) / k
        a = np.arctan2(Y_ - y - h / 2.0, X_ - x - w / 2.0)
        mid = np.full(r.shape, M["tyre"], np.uint8)
        hgt = np.zeros(r.shape, np.float32)
        sh = np.ones(r.shape, np.float32)
        sh[r > wa["roll"]] *= 0.9                        # the shoulder's roll
        hgt[np.abs(r - wa["rib"]) < 0.004] = 0.001       # a sidewall rib, no lettering
        mid[(r > wa["bead"][0]) & (r < wa["bead"][1])] = M["seal"]       # the gap at the bead
        lip = (r >= wa["lip"]) & (r <= wa["bead"][0])
        mid[lip] = M["rim"]
        hgt[lip] = 0.003
        face = r < wa["lip"]
        mid[face] = M["rim"]
        sh[(r > wa["wall"]) & (r < wa["lip"])] *= 0.85   # the dish wall
        pitch = 2 * np.pi / wa["spokes"]
        dist = np.abs(np.mod(a + pitch / 2, pitch) - pitch / 2) * r
        w0, w1 = wa["window"]
        sp0, sp1, spl = wa["spoke"]
        window = (r < w1) & (r > w0) & (dist > sp0 + sp1 * (r - w0) / spl)
        if wa.get("slot"):
            sl, s0, s1 = wa["slot"]
            window |= (r < s1) & (r > s0) & (dist < sl)
        mid[window] = M["disc"]
        hgt[window] = -0.012
        hub = r < wa["hub"]
        mid[hub] = M["rim"]
        hgt[hub] = 0.003
        mid[r < wa["cap"]] = M["rim_dark"]
        nr, nw, nlim = wa["nut"]
        nut = (np.hypot(r * np.cos(a) - nr * np.cos(np.round(a / pitch) * pitch),
                        r * np.sin(a) - nr * np.sin(np.round(a / pitch) * pitch)) < nw)
        mid[nut & (r < nlim)] = M["rim_dark"]
        c.mid[sy, sx] = mid
        c.height[sy, sx] = hgt
        c.shade[sy, sx] = sh
        # tread: crown and shoulders, circumferential grooves, shoulder sipes
        x, y, w, h = S.R_TREAD
        c.paint(x, x + w, y, y + h, mid=M["tread"], height=0.0, shade=1.0)
        sy, sx, Y_, X_ = c.field(x, x + w, y, y + h)
        v = (Y_ - y) / h
        m = np.zeros(v.shape, bool)
        for g in (0.36, 0.5, 0.64):
            m |= np.abs(v - g) < 0.03
        hh = np.zeros(v.shape, np.float32)
        ss = np.ones(v.shape, np.float32)
        hh[m] = -0.006
        ss[m] = 0.7
        sip = ((v < 0.28) | (v > 0.72)) & (np.mod(X_ - x, 3.0 * S.SC) < 0.9 * S.SC)
        hh[sip] = -0.004
        ss[sip] *= 0.8
        ss[(v < 0.15) | (v > 0.85)] *= 0.9
        ss[(v > 0.30) & (v < 0.70)] *= 1.12              # the crown worn lighter
        c.height[sy, sx] = hh
        c.shade[sy, sx] = ss
        x, y, w, h = S.R_WHEEL_INNER
        c.paint(x, x + w, y, y + h, mid=M["wheel_inner"])

    # ------------------------------------------------------------ weather
    def weather(self, c):
        import weathering
        S = self.car
        clean = (M["glass"], M["glass_dark"], M["mirror_glass"], M["plate"],
                 M["hl_chrome"]) + tuple(M_LENS.values())
        w = weathering.Weather(c, clean=clean,
                               steel=(M["paint"], M["rim"], M["handle"], M["chrome"], M["lip"],
                                      M["seal"], M["rim_dark"], M["intake"], M["grille"],
                                      M["plate_rim"], M["tyre"], M["tread"], M["liner"],
                                      M["under"], M["disc"]))
        w.grime(0.025)
        dirty = (M["paint"], M["lip"], M["seal"], M["handle"])
        for isl, rect in (("side_l", S.R_SIDE_L), ("side_r", S.R_SIDE_R)):
            x, y, wd, h = rect
            oy = y + 1.0
            # road film from the ground up, densest on the sills
            w.add("D", x, x + wd, y, y + h, lambda Y_, X_, nz: 0.16 * np.exp(
                -((Y_ - oy) / S.PPM - 0.22) .clip(0) / 0.20) * (0.6 + 0.4 * nz("blotch")), dirty)
            w.add("D", x, x + wd, y, y + h, lambda Y_, X_, nz: 0.14 * nz("speck") * np.exp(
                -((Y_ - oy) / S.PPM) / 0.35), dirty)
            # spray fanned behind each wheel
            for sa in S.S_AXLE:
                def fan(Y_, X_, nz, sa=sa, isl=isl):
                    u = (X_ - x - 1.0) / S.PPM
                    s = u if isl == "side_l" else S.L - u
                    zz = (Y_ - oy) / S.PPM
                    d = s - (sa + 0.30)
                    return 0.12 * np.exp(-(d / 0.35) ** 2) * np.exp(-zz / 0.32) * (d > -0.3) \
                        * (0.5 + 0.5 * nz("blotch"))
                w.add("D", x, x + wd, y, y + h, fan, dirty)
        # front and rear: the bumpers' lower edge, the tail in the wake
        for rect, z0, amt, fall in ((S.R_FRONT, S.PROJ["front_z"], 0.14, 0.18),
                                    (S.R_REAR, S.PROJ["rear_z"], 0.12, 0.40)):
            x, y, wd, h = rect
            w.add("D", x, x + wd, y, y + h,
                  lambda Y_, X_, nz, z0=z0, amt=amt, fall=fall, y=y: amt * np.exp(
                      -(((Y_ - y - 1.0) / S.PPM + z0) - 0.25).clip(0) / fall)
                  * (0.6 + 0.4 * nz("blotch")), dirty)
        # the liners, under-body, tyres: road dirt
        for rect, amt in ((S.R_UNDER, 0.3), (S.R_TREAD, 0.22), (S.R_WHEEL_FACE, 0.14)):
            x, y, wd, h = rect
            w.add("D", x, x + wd, y, y + h,
                  lambda Y_, X_, nz, amt=amt: amt * (0.5 + 0.5 * nz("blotch")))
        return w

    # ------------------------------------------------------------ export
    def frit(self):
        """The printed black band round the windscreen and the rear glass,
        with rounded inner corners: its coverage per texel, in the atlas's own
        rows (V up). It is still glass (same ids, texels and gloss), only
        darker. With a rear wiper (WIPER), its arm and pivot are printed too."""
        from PIL import Image, ImageDraw
        from scipy import ndimage
        S = self.car
        k = atlas.SS                       # drawn at the canvas's sample density, then box-filtered
        n = S.ATLAS * k
        out = np.zeros((n, n), bool)
        for gid, (wd, rad) in self.o["frit_px"].items():
            m = Image.new("L", (n, n), 0)
            d = ImageDraw.Draw(m)
            for f in S.tier(0)["body"]:
                if f.kind == "glass" and f.surface == gid:
                    d.polygon([(a * k, b * k) for a, b in f.uv], fill=1, outline=1)
            pane = np.asarray(m, bool)
            inner = ndimage.distance_transform_edt(pane) > wd * k
            core = ndimage.distance_transform_edt(inner) > rad * k
            opened = ndimage.distance_transform_edt(~core) <= rad * k
            out |= pane & ~(opened & inner)
            if gid == 35 and S.WIPER:
                # the rear wiper's arm and pivot, as dark as the band: from the
                # glass's foot on the centre line up to the blade (a solid of its own)
                wp = S.WIPER
                a, b = S.wiper_line()
                piv = a + (b - a) * wp["pivot"]
                tip = a + (b - a) * wp["at"]
                isl = S.GLASS_ISLAND[gid]
                pa = np.array(S.project(isl, S.P(0.0, piv[0], piv[1]))) * k
                pb = np.array(S.project(isl, S.P(wp["reach"], tip[0], tip[1]))) * k
                arm = Image.new("L", (n, n), 0)
                da = ImageDraw.Draw(arm)
                da.line([tuple(pa), tuple(pb)], fill=1, width=int(round(self.o["wiper_px"][0] * k)))
                r_ = self.o["wiper_px"][1] * k
                da.ellipse([pa[0] - r_, pa[1] - r_, pa[0] + r_, pa[1] + r_], fill=1)
                out |= pane & np.asarray(arm, bool)
        return atlas.box(out.astype(np.float32), k)

    def export(self, out_dir, here):
        S, o = self.car, self.o
        os.makedirs(out_dir, exist_ok=True)
        c = self.paint()
        w = self.weather(c)
        c.pad()
        cav = atlas.cavity(c, radius_px=1.5 * S.SC, depth_m=0.006)
        lut = np.zeros((256, 3), np.float32)
        for mid, col in SRGB.items():
            lut[mid] = col
        cov = atlas.coverage(c, M["glass"])
        glass = cov >= 0.5
        rgb = atlas.albedo(c, lut, grime=0.25 * cav)
        rgb = vehicle_glass(glass, rgb, o["glass_base"])
        fr = (self.frit() * glass)[..., None]
        rgb = rgb * (1.0 - fr * (1.0 - o["frit"]))
        out = [atlas.save(rgb, os.path.join(out_dir, "%s_albedo_plain.png" % S.ASSET))]
        rough = 0.03 * atlas.noise(c, 31, 12.0 * S.SC)
        table = ROUGH
        if o.get("rough"):
            table = dict(ROUGH)
            table.update({M[k]: v for k, v in o["rough"].items()})
        out.append(atlas.save(atlas.orm(c, table, rough, 0.5 * cav),
                              os.path.join(out_dir, "%s_orm.png" % S.ASSET)))
        out.append(atlas.save(atlas.normal_map(c, flat_ids=(M["glass"],)),
                              os.path.join(out_dir, "%s_normal.png" % S.ASSET)))
        # emission: every lens rect lit in its lamp's colour, the cabin dim on
        # the glass texels, black everywhere else (partly glass texels too)
        emit = np.zeros((S.ATLAS, S.ATLAS, 3), np.float32)
        for key, ref in S.lens_refs().items():
            x, y, wd, h = ref["rect"]
            emit[y:y + h, x:x + wd] = vi.LENS_LIT[vi.lamp_colour(key[0])]
        cabin = glazing.night_rooms(glass, np.where(glass[..., None], 255.0, 0.0)) \
            * o["cabin_level"]
        emit = np.where(glass[..., None], cabin, emit)
        out.append(atlas.save(emit, os.path.join(out_dir, "%s_emission.png" % S.ASSET)))
        out.append(vi.save_glass_texels(glass, os.path.join(here, vi.GLASS_TEXELS)))
        del w
        return out


def main(car, art, here, argv=None, doc=None):
    """The texture generator's command line: `export` writes the PNGs into
    *here*/export and glass_texels.png into *here*."""
    import sys
    argv = sys.argv[1:] if argv is None else argv
    if argv == ["export"]:
        for p in Painter(car, art).export(os.path.join(here, "export"), here):
            print(p)
    else:
        print(doc or __doc__)
