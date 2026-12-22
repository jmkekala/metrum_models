# SPDX-License-Identifier: GPL-3.0-or-later

"""What the peat works' tractor (suotraktori, beside this file) and its
harvester wagon (vehicles/harvester_wagon/turpeen_kokoojavaunu) share.

Each machine has its own atlas and its own build.py; this is the half both
truly use. For a texture generator (system Python, scipy and Pillow):

    S = Sheet()                                  # an atlas layout from sizes
    S.picture("hood_side", 2.5, 0.9, ppm=96)     # shelf-packed, metres at its density
    S.patch("paint", "dark", "dark_top")         # flat patches, each alone in a 64 block
    S.lenses()                                   # lens_red, lens_amber, lens_white
    paint_flat(P, S, {"paint": M_PAINT, ...})    # the patches' materials
    paint_wheel(P, S, "wheel", "tread", R, rim_r, spans)   # a lugged field tyre
    export(S, here, asset, paint, dust)          # albedo, ORM, normal, emission, glass texels

Peat dust is weathering.Weather's settled-dust field in the set's peat brown
(PEAT): dust(w, S, name, amount) lays it over a region, and a patch named
<material>_top is the dusty upward face of that material.

For a build.py, inside Blender, closed solids on scripts/timber_unit.py's
Solid, loft() and box() (TU), which this file does not repeat:

    S.k("dark")                                  # a flat patch as a TU.K
    S.pic("hood_side", fu, fv, paint=True)       # a picture, by projection in metres
    wheel(S, level, outward, R, hw, rim_r, "wheel", "tread", gap=0.04)   # a twin or single
    lamp(B, S, 16, "white", centre, "-y", w, h, level)     # a pod with its lens face
    beacon(B, S, centre, r, h, level)
    paned(sol, quad, kframe, kglass, rect, inset)          # a pane in a mitred frame
    beam(points, w, h, k, ktop)                  # a box section along a line
    tube(axis, c0, length, r, n, k)              # a prism along x, y or z
    dbox(lo, hi, k, ktop)                        # a box with a dusty top

numpy only at import.
"""

import math
import os
import sys

import numpy as np

SCRIPTS = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(
    os.path.abspath(__file__))))), "scripts")
if SCRIPTS not in sys.path:
    sys.path.insert(0, SCRIPTS)
import atlas  # noqa: E402
import timber_unit as TU  # noqa: E402
import vehicle_ids as vi  # noqa: E402

ATLAS = 1024
PAD = 2.0
G = 0.002                              # the gap that keeps solids apart
PEAT = (113, 88, 66)                   # dry peat, the set's dust

(M_PAINT, M_DARK, M_STEEL, M_TRIM, M_RUBBER, M_TYRE, M_RIM, M_HUB, M_HOLE, M_SEAL,
 M_HOUSING, M_PLATE, M_GLASS, M_ROOF, M_WORN, M_BELT, M_RED, M_WHITE, M_GREY,
 M_CAST, M_FAR, M_GALV) = range(1, 23)
M_LENS = {"red": 40, "amber": 41, "white": 42}
# The painted panels' base, 0.76 linear: with seams and wear the field
# resolves to about 0.75.
GREY = 255.0 * (1.055 * 0.76 ** (1 / 2.4) - 0.055)
BASE = {
    M_PAINT: (GREY, GREY, GREY), M_DARK: (54, 55, 57), M_STEEL: (150, 153, 155),
    M_TRIM: (41, 42, 44), M_RUBBER: (30, 30, 31), M_TYRE: (37, 36, 36),
    M_RIM: (172, 172, 168), M_HUB: (74, 75, 76), M_HOLE: (24, 24, 25), M_SEAL: (22, 22, 23),
    M_HOUSING: (58, 59, 61), M_PLATE: (232, 232, 226), M_GLASS: (54, 58, 62),
    M_ROOF: (70, 72, 75), M_WORN: (132, 128, 122), M_BELT: (46, 45, 44),
    M_RED: (156, 42, 36), M_WHITE: (224, 224, 218), M_GREY: (112, 115, 118),
    M_CAST: (64, 62, 60), M_FAR: (50, 54, 58), M_GALV: (166, 169, 170),
}
LENS_UNLIT = {"red": (124, 26, 24), "amber": (196, 118, 34), "white": (184, 186, 186)}
for _n, _m in M_LENS.items():
    BASE[_m] = LENS_UNLIT[_n]
SURFACE = {  # roughness, metallic
    M_PAINT: (0.40, 0.0), M_DARK: (0.62, 0.0), M_STEEL: (0.48, 0.85), M_TRIM: (0.60, 0.0),
    M_RUBBER: (0.86, 0.0), M_TYRE: (0.90, 0.0), M_RIM: (0.45, 0.0), M_HUB: (0.52, 0.5),
    M_HOLE: (0.90, 0.0), M_SEAL: (0.80, 0.0), M_HOUSING: (0.50, 0.3), M_PLATE: (0.45, 0.0),
    M_GLASS: (0.08, 0.0), M_ROOF: (0.58, 0.0), M_WORN: (0.36, 0.9), M_BELT: (0.82, 0.0),
    M_RED: (0.45, 0.0), M_WHITE: (0.45, 0.0), M_GREY: (0.55, 0.0), M_CAST: (0.70, 0.2),
    M_FAR: (0.15, 0.0), M_GALV: (0.52, 0.3),
}
for _m in M_LENS.values():
    SURFACE[_m] = (0.12, 0.0)
STEEL_IDS = (M_PAINT, M_DARK, M_STEEL, M_HOUSING, M_RIM, M_WORN, M_GREY, M_CAST, M_GALV)


# ================================================================ the sheet
class Sheet:
    """An atlas layout from sizes: pictures shelf-packed from the top in
    metres at their own density, flat patches from the bottom, each alone in
    a 32-texel block on a 64-texel grid so the mips down to level 5 average
    one colour."""

    def __init__(self):
        self.reg, self.ppm = {}, {}
        self._x, self._y, self._h, self._n = 4, 4, 0, 0

    def picture(self, name, w_m, h_m, ppm=64.0):
        w = int(math.ceil(w_m * ppm + 2 * PAD))
        h = int(math.ceil(h_m * ppm + 2 * PAD))
        if self._x + w > ATLAS - 4:
            self._x, self._y, self._h = 4, self._y + self._h + 4, 0
        self.reg[name], self.ppm[name] = (self._x, self._y, w, h), float(ppm)
        self._x += w + 4
        self._h = max(self._h, h)
        return self

    def patch(self, *names):
        for name in names:
            k, self._n = self._n, self._n + 1
            self.reg[name] = (2 + 64 * (k % 16), ATLAS - 62 - 64 * (k // 16), 28, 28)
            self.ppm[name] = 64.0
        return self

    def lenses(self):
        return self.patch(*("lens_" + n for n in M_LENS))

    def problems(self):
        out = atlas.region_problems(self.reg, ATLAS, edge=0, gap=2)
        floor = ATLAS - 64 * ((self._n + 15) // 16)
        if self._y + self._h > floor - 2:
            out.append("the pictures reach row %d, into the patches from %d"
                       % (self._y + self._h, floor))
        return out

    def at(self, name, u_m, v_m):
        """Atlas pixels of a point u_m, v_m metres into picture *name*."""
        x, y, _w, _h = self.reg[name]
        p = self.ppm[name]
        return (x + PAD + u_m * p, y + PAD + v_m * p)

    def inner(self, name):
        x, y, w, h = self.reg[name]
        return (x + PAD, y + PAD, w - 2 * PAD, h - 2 * PAD)

    def k(self, name, paint=False, surface=0):
        """A flat patch (or a picture spread over each face) as a TU.K."""
        return TU.K(self.reg[name], surface=surface, paint=paint)

    def pic(self, name, fu, fv, paint=False):
        """Picture *name* by projection: fu(co), fv(co) in metres."""
        return TU.K(uv=lambda co: self.at(name, fu(co), fv(co)), paint=paint)


# ================================================================ painting
def painter(c, sheet):
    return TU.Painter(c, sheet.reg)


def where(P, S, reg, fn, **kw):
    """P.where() at the picture's own density."""
    P.where(reg, fn, ppm=S.ppm[reg], **kw)


def seam(P, S, reg, fn, depth=0.002, shade=0.62):
    where(P, S, reg, fn, shade=shade, add_h=-depth, ao=0.7)


def edges(u, v, u0, u1, v0, v1, w=0.012):
    """The outline of a rectangle, *w* wide."""
    out = (u > u0 - w / 2) & (u < u1 + w / 2) & (v > v0 - w / 2) & (v < v1 + w / 2)
    return out & ~((u > u0 + w / 2) & (u < u1 - w / 2) & (v > v0 + w / 2) & (v < v1 - w / 2))


def paint_flat(P, S, table):
    """Fill the patches of *table* {name: material}; a lens patch gets its
    reflector's cells and dark surround."""
    for name, mid in table.items():
        P.fill(name, mid)
    for name, mid in M_LENS.items():
        reg = "lens_" + name
        if reg not in S.reg:
            continue
        P.fill(reg, mid)
        P.where(reg, lambda u, v: (np.mod(u * 64.0, 5.0) < 1.0) | (np.mod(v * 64.0, 5.0) < 1.0),
                shade=0.90, add_h=-0.001)
        P.where(reg, lambda u, v: (np.minimum(u, 24.0 / 64 - u) < 1.6 / 64)
                | (np.minimum(v, 24.0 / 64 - v) < 1.6 / 64), shade=0.45, add_h=-0.002)


def paint_wheel(P, S, disc, tread, R, rim_r, spans, lugs=None):
    """A lugged field tyre. *disc*: the wheel from outside, centred, at its
    picture's density: sidewall with the lug ends, a light rim, a dished
    centre with slots, the hub and its studs. *tread*: once round along U,
    across the part's width along V; *spans* are the tyres' (v0, v1) across
    it in metres (two for a twin), chevron lugs on each."""
    c = P.c
    x, y, w, h = S.reg[disc]
    ppm = S.ppm[disc]
    cx, cy = x + w / 2.0, y + h / 2.0
    sy, sx, Y_, X_ = c.field(x, x + w, y, y + h)
    r = np.hypot(X_ - cx, Y_ - cy) / ppm
    a = np.arctan2(Y_ - cy, X_ - cx)
    n = lugs or int(round(2 * math.pi * R / 0.26))
    mid = np.full(r.shape, M_TYRE, np.uint8)
    hgt = np.zeros(r.shape, np.float32)
    shade = np.ones(r.shape, np.float32)
    lug = (r > R * 0.87) & (np.cos(n * a) > 0.05)
    hgt[lug] = 0.014
    shade[(r > R * 0.87) & ~lug] *= 0.72
    hgt[np.abs(r - (rim_r + (R * 0.87 - rim_r) * 0.5)) < 0.010] += 0.003
    rim = r < rim_r
    mid[rim] = M_RIM
    hgt[rim & (r > rim_r - 0.025)] = 0.006
    shade[(r >= rim_r) & (r < rim_r + 0.02)] *= 0.7
    dish = r < rim_r * 0.86
    shade[dish] *= 0.90
    slot = dish & (np.abs(r - rim_r * 0.64) < rim_r * 0.09) & (np.cos(8 * a) > 0.55)
    mid[slot] = M_HOLE
    hgt[slot] = -0.02
    hub = r < rim_r * 0.40
    mid[hub] = M_HUB
    hgt[hub] = 0.008
    na = np.mod(a + np.pi / 8, 2 * np.pi / 8) - np.pi / 8
    stud = np.hypot(r * np.cos(na) - rim_r * 0.30, r * np.sin(na)) < 0.02
    mid[stud] = M_STEEL
    hgt[stud] = 0.014
    shade[r < rim_r * 0.14] *= 0.8
    c.mid[sy, sx], c.height[sy, sx], c.shade[sy, sx] = mid, hgt, shade
    # the tread
    x, y, w, h = S.reg[tread]
    ppm = S.ppm[tread]
    sy, sx, Y_, X_ = c.field(x, x + w, y, y + h)
    f = (X_ - x - PAD) / (w - 2 * PAD)
    v = (Y_ - y - PAD) / ppm
    mid = np.full(f.shape, M_SEAL, np.uint8)
    hgt = np.full(f.shape, -0.05, np.float32)
    shade = np.full(f.shape, 0.6, np.float32)
    for v0, v1 in spans:
        on = (v >= v0) & (v <= v1)
        vc, half = (v0 + v1) / 2.0, (v1 - v0) / 2.0
        ph = np.mod(f * n + 0.5 * (v > vc) + 0.45 * np.abs(v - vc) / half, 1.0)
        bar = on & (ph < 0.42) & (np.abs(v - vc) > 0.02)
        mid[on] = M_TYRE
        hgt[on] = 0.0
        shade[on] = 0.74
        hgt[bar] = 0.022
        shade[bar] = 1.0
    c.mid[sy, sx], c.height[sy, sx], c.shade[sy, sx] = mid, hgt, shade


def dust(w, S, name, amount, ids=None, fall=None, dark=0.25):
    """Peat dust over region *name*: patchy, *amount* at most; *fall*
    (v_top_px, length_px) thins it downward from the region's top, for a
    side whose ledge it slides off."""
    x, y, wd, h = S.reg[name]

    def value(Y_, X_, nz):
        v = amount * (0.55 + 0.45 * nz("blotch"))
        if fall is not None:
            v = v * np.exp(-np.clip(y + h - fall[0] - Y_, 0, None) / fall[1])
        return v
    w.coal(x, x + wd, y, y + h, value, ids, dark=dark)


def export(sheet, here, asset, paint, weather=None, glass=False, albedo_post=None,
           ss=atlas.SS):
    """Paint the sheet (*paint(P)*), weather it (*weather(w)*: dust() calls)
    and write *asset*'s albedo_plain, ORM, normal map and emission into
    *here*/export, and glass_texels.png beside notes.md. With *glass* the
    M_GLASS texels are the mask, which *albedo_post(mask, rgb)* paints."""
    import weathering
    problems = sheet.problems()
    if problems:
        raise SystemExit("\n".join(problems))
    out_dir = os.path.join(here, "export")
    os.makedirs(out_dir, exist_ok=True)
    c = atlas.Canvas(size=ATLAS, ss=ss, ppm=64.0)
    P = painter(c, sheet)
    paint(P)
    w = weathering.Weather(c, clean=tuple(M_LENS.values()) + (M_GLASS,), steel=STEEL_IDS,
                           coal_dust=PEAT)
    w.grime(0.03)
    if weather is not None:
        weather(w)
    c.pad()
    cav = atlas.cavity(c, radius_px=1.5, depth_m=0.006)
    lut = np.zeros((256, 3), np.float32)
    for mid, col in BASE.items():
        lut[mid] = col
    mask = (atlas.coverage(c, [M_GLASS]) >= 0.5) if glass else np.zeros((ATLAS, ATLAS), bool)
    path = os.path.join(out_dir, asset)
    out = [atlas.save(atlas.orm(c, SURFACE, 0.03 * atlas.noise(c, 31, 12.0), 0.5 * cav),
                      path + "_orm.png"),
           atlas.save(atlas.normal_map(c, flat_ids=(M_GLASS,)), path + "_normal.png"),
           atlas.save(atlas.emission_colours(
               c, {mid: vi.LENS_LIT[name] for name, mid in M_LENS.items()}),
               path + "_emission.png")]
    rgb = atlas.albedo(c, lut, grime=0.25 * cav)
    if albedo_post is not None:
        rgb = albedo_post(mask, rgb)
    out.append(atlas.save(rgb, path + "_albedo_plain.png"))
    out.append(vi.save_glass_texels(mask, os.path.join(here, vi.GLASS_TEXELS)))
    return out


# ================================================================ solids
def new():
    return TU.VB.Builder(ATLAS)


def dbox(lo, hi, k, ktop=None, **faces):
    """A box of kind *k*, its top *ktop* (the dusty patch); further faces by
    name (x0, x1, y0, y1, z0)."""
    kinds = dict(faces, all=k)
    if ktop is not None:
        kinds["z1"] = ktop
    return TU.box(lo, hi, kinds)


def beam(points, w, h, k, ktop=None):
    """A box section *w* wide and *h* deep along the line through *points*
    (its centre line), ends cut vertically; the width lies along x, or
    along y for a beam that runs across the machine."""
    d = np.subtract(points[-1], points[0])
    lat = np.array((0.0, 1.0, 0.0)) if abs(d[0]) > max(abs(d[1]), abs(d[2])) else \
        np.array((1.0, 0.0, 0.0))
    up = np.array((0.0, 0.0, 1.0))
    rings = [[tuple(np.asarray(p, float) + sx * lat * w / 2 + sz * up * h / 2)
              for sx, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for p in points]
    top = ktop or k
    return TU.loft(rings, lambda a, i: top if i == 2 else k, k, k)


def tube(axis, c0, length, r, n, k, kcap0=None, kcap1=None, r1=None, smooth=False):
    """A prism of *n* sides along *axis* (0, 1 or 2) from centre *c0*,
    radius *r* (to *r1* at the far end)."""
    u, v = [a for a in range(3) if a != axis]
    rings = []
    for t, rad in ((0.0, r), (length, r if r1 is None else r1)):
        ring = []
        for i in range(n):
            a = 2 * math.pi * (i + 0.5) / n
            p = list(c0)
            p[axis] += t
            p[u] += rad * math.cos(a)
            p[v] += rad * math.sin(a)
            ring.append(tuple(p))
        rings.append(ring)
    return TU.loft(rings, k, kcap0, kcap1, smooth=smooth)


def wheel(S, level, outward, R, hw, rim_r, disc, tread, gap=None, dish=0.12, chamfer=0.05,
          merged=False):
    """A wheel part as one revolved closed solid about its own centre, axis
    along X, a corner at the very bottom: a single tyre, or with *gap* a
    twin pair with the groove between its tyres; the outer rim dished, the
    hub standing in it. LOD0 20 sides, LOD1 8; *merged* a plain 6-sided
    prism for a tier whose wheels are body. Returns a Builder."""
    g = (gap or 0.0) / 2.0
    if merged:
        sides, prof = 6, [(-hw, R, "t"), (hw, R, "d")]
    elif level == 0:
        sides = 20
        prof = [(-hw, R - chamfer, "t"), (-hw + chamfer, R, "t")]
        if gap:
            prof += [(-g - chamfer, R, "t"), (-g, R - chamfer, "t"), (0.0, R - 0.24, "t"),
                     (g, R - chamfer, "t"), (g + chamfer, R, "t")]
        prof += [(hw - chamfer, R, "t"), (hw, R - chamfer, "d"), (hw, rim_r, "d"),
                 (hw - dish, rim_r * 0.86, "d"), (hw - dish, rim_r * 0.42, "d"),
                 (hw - dish + 0.07, rim_r * 0.34, "d")]
    else:
        sides = 8
        prof = [(-hw, R, "t")]
        if gap:
            prof += [(-g - 0.02, R, "t"), (0.0, R - 0.24, "t"), (g + 0.02, R, "t")]
        prof += [(hw, R, "d"), (hw, rim_r, "d"), (hw - dish, rim_r * 0.86, "d")]
    tx, ty, tw, th = S.inner(tread)
    dx, dy, dw, dh = S.reg[disc]
    dcx, dcy, ppm = dx + dw / 2.0, dy + dh / 2.0, S.ppm[disc]
    ang = [-math.pi / 2 + 2 * math.pi * k / sides for k in range(sides)]

    def pt(i, k):
        x, r, _kind = prof[i]
        return (x * outward, r * math.cos(ang[k]), r * math.sin(ang[k]))

    kd = TU.K(uv=lambda co: (dcx + co[1] * ppm * outward, dcy + co[2] * ppm))
    kt = TU.K(S.reg[tread])
    sol = TU.Solid()
    for i in range(len(prof) - 1):
        for k in range(sides):
            k1 = (k + 1) % sides
            cos = [pt(i, k), pt(i + 1, k), pt(i + 1, k1), pt(i, k1)]
            if prof[i][2] == "t":
                v0, v1 = (ty + th * (prof[j][0] + hw) / (2 * hw) for j in (i, i + 1))
                u0, u1 = tx + tw * k / sides, tx + tw * (k + 1) / sides
                sol.add(cos, kt, uvs=[(u0, v0), (u0, v1), (u1, v1), (u1, v0)],
                        smooth=not merged)
            else:
                sol.add(cos, kd)
    sol.add([pt(0, k) for k in reversed(range(sides))], kd)
    sol.add([pt(len(prof) - 1, k) for k in range(sides)], kd)
    return sol.emit(new())


def placed(B, centre):
    """Move builder *B* (a wheel about its own centre) to *centre*: a wheel
    that is body from LOD2."""
    for v in B.bm.verts:
        v.co = [a + b for a, b in zip(v.co, centre)]
    return B


FACING = {"-y": (1, -1), "+y": (1, 1), "+x": (0, 1), "-x": (0, -1), "+z": (2, 1)}


def lamp(B, S, lamp_id, colour, c, facing, w, h, level, depth=0.04, housing="housing"):
    """A lamp pod, *c* the centre of its lens, which looks along *facing*:
    a box with the lens as its outer face on LOD0 and LOD1, from LOD2 a
    wedge whose one flat face is the lens."""
    ax, sg = FACING[facing]
    ua, va = [a for a in range(3) if a != ax]
    kl, kh = S.k("lens_" + colour, surface=lamp_id), S.k(housing)
    c = np.asarray(c, float)
    if level <= 1:
        lo, hi = c.copy(), c.copy()
        lo[ua] -= w / 2
        hi[ua] += w / 2
        lo[va] -= h / 2
        hi[va] += h / 2
        lo[ax], hi[ax] = (c[ax] - depth, c[ax]) if sg > 0 else (c[ax], c[ax] + depth)
        face = "xyz"[ax] + ("1" if sg > 0 else "0")
        return TU.box(tuple(lo), tuple(hi), {"all": kh, face: kl}).emit(B)
    u, v, n = np.zeros(3), np.zeros(3), np.zeros(3)
    u[ua], v[va], n[ax] = 1.0, 1.0, float(sg)
    p0, p1, p2 = c - u * w / 2 - v * h / 2, c + u * w / 2 - v * h / 2, c + v * h / 2
    a = c - n * depth
    sol = TU.Solid()
    sol.add([p0, p1, p2], kl)
    for q in ((p1, p0, a), (p2, p1, a), (p0, p2, a)):
        sol.add(list(q), kh)
    return sol.emit(B)


LENS_DEEP = 0.07                       # a beacon's lens: the validator's lens depth holds it


def beacon(B, S, c, r, h, level):
    """An amber beacon (lamp 13) *h* high standing on *c*: a dark base and
    on it the lens, its sides and top; LOD2 keeps the lens alone, where it
    was."""
    n = (8, 6, 4)[min(level, 2)]
    kl, kh = S.k("lens_amber", surface=13), S.k("housing")
    base = h - LENS_DEEP - G
    if n != 8:                         # inside LOD0's lens rectangle, the octagon's flats
        r *= math.cos(math.pi / 8)
    if level <= 1:
        tube(2, c, base, r + 0.012, n, kh).emit(B)
    c = (c[0], c[1], c[2] + base + G)
    return tube(2, c, LENS_DEEP, r, n, kl, kh, kl, r1=r * 0.8).emit(B)


def paned(sol, quad, kframe, kglass, rect, inset):
    """Face *quad* (a, b along its foot, then c, d round) as a pane in a
    mitred frame: *inset* (left, right, foot, head) metres; the pane's foot
    lies on the foot of atlas rect *rect*, so a glass region's fall runs up
    the pane."""
    a, b, c, d = (np.asarray(p, float) for p in quad)
    wm = (np.linalg.norm(b - a) + np.linalg.norm(c - d)) / 2.0
    hm = (np.linalg.norm(d - a) + np.linalg.norm(c - b)) / 2.0

    def at(s, t):
        return tuple((1 - s) * (1 - t) * a + s * (1 - t) * b + s * t * c + (1 - s) * t * d)
    s0, s1, t0, t1 = inset[0] / wm, 1 - inset[1] / wm, inset[2] / hm, 1 - inset[3] / hm
    ia, ib, ic, id_ = at(s0, t0), at(s1, t0), at(s1, t1), at(s0, t1)
    a, b, c, d = (tuple(p) for p in (a, b, c, d))
    for q in ((a, b, ib, ia), (b, c, ic, ib), (c, d, id_, ic), (d, a, ia, id_)):
        sol.add(list(q), kframe)
    x, y, w, h = rect
    x0, y0, x1, y1 = x + PAD, y + PAD, x + w - PAD, y + h - PAD
    sol.add([ia, ib, ic, id_], kglass, uvs=[(x0, y0), (x1, y0), (x1, y1), (x0, y1)])
    return sol


def split(quad, s):
    """Quad a, b, c, d cut at fraction *s* along its foot and head: two quads."""
    a, b, c, d = (np.asarray(p, float) for p in quad)
    m0, m1 = tuple(a + (b - a) * s), tuple(d + (c - d) * s)
    return (tuple(a), m0, m1, tuple(d)), (m0, tuple(b), tuple(c), m1)


def check(B, what):
    return TU.check_solids(B, what)
