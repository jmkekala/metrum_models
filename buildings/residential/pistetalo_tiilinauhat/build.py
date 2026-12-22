# SPDX-License-Identifier: GPL-3.0-or-later

"""Deterministic rebuild of pistetalo_tiilinauhat, all four LOD tiers.

    python3 facade_atlas.py export                       # the textures first
    blender --background source.blend --python build.py  # build, export, render

A composite Finnish point block of 2015-25, eight storeys of one brick on a
plain rectangle. A relief band of darker brick runs round it at every floor;
on the seven residential storeys a balcony is cut into each corner, and the
band runs on round the corner as the balcony's slab edge, with no pier. The
fifth flat's loggias stand in the west wall. A coloured plant room and low
rows of solar panels stand on a flat roof behind a parapet; the street door is
at the back of an oak niche. Nothing projects past the walls.

Walls, balconies, niche, parapet, roof and plant room are meshed directly as
one closed solid. On the last tier the balconies over the first are separate
closed boxes, clear of the walls. Every number shared with the atlas comes
from facade_atlas.py.
"""

import functools
import importlib
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import facade_atlas as L  # noqa: E402
importlib.reload(L)       # an interactive session must not keep a stale layout

sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "scripts"))
import asset_build  # noqa: E402
import door_floor as DF  # noqa: E402
import element_facade as EF  # noqa: E402
import model_facts  # noqa: E402
import shell_build as SB  # noqa: E402
from shell_build import InwardFrame, overlap  # noqa: E402

asset_build.check_toolchain()
TINT = (1.0, 0.88, 0.72)         # the reference lit factor, warm white
BUILD = asset_build.Asset(L.ASSET, HERE, L.VARIANTS, L.DEFAULT_VARIANT, tint=TINT)
Builder = functools.partial(SB.Builder, L.ATLAS)
PPM, EPS = L.PPM, 1e-6
GAP = 0.03                       # between solids that must not touch

# ------------------------------------------------------------------- massing
# Front (the street) faces -Y.
HX, HY, NX, NY = L.HX, L.HY, L.NX, L.NY
AX, AY = HX - NX, HY - NY        # 7.20, 7.20: the corners' inner walls
FR = {"front": InwardFrame((-HX, -HY), (HX, -HY)), "east": InwardFrame((HX, -HY), (HX, HY)),
      "rear": InwardFrame((HX, HY), (-HX, HY)), "west": InwardFrame((-HX, HY), (-HX, -HY))}
SIDE = {"front": NX, "rear": NX, "east": NY, "west": NY}     # a run's start along its wall
FAR = {"front": "f_front", "rear": "f_front", "east": "f_east", "west": "f_west"}
FAR_G = {"front": "g_front", "rear": "g_rear", "east": "g_east", "west": "g_east"}
REVEAL, SCREEN_REVEAL = 0.18, 0.08
RIM = 0.30                       # the parapet's thickness
# The brick's U round the block: whole bricks to a wall, half a brick on at
# every corner, so stretchers and headers alternate up it.
PX = {"front": 1376.0, "east": 1152.0, "rear": 1376.0, "west": 1152.0}
U0 = {"front": 0.0, "east": 1384.0, "rear": 2544.0, "west": 3928.0}

# On the roof: the plant room's middle, the solar rows' left ends and front
# edges, plain vents
PLANT_AT = (3.60, 3.30)
ROWS = [(x, y) for y in (-7.60, -5.70, -3.80) for x in (-8.90, 0.90)]
ROW = (0.10, 0.36)               # a row's edges over the deck, front and back
VENTS = ((-6.8, 5.6), (-4.6, 2.2), (-7.6, 0.4), (9.3, -0.4))
VENT = (0.28, 0.75)              # half its width, its height

# ---------------------------------------------------------------------- tiers
WINDOW_MODE = ("recess", "recess", "far", "far")
SCREEN_MODE = ("recess", "flat", "far", "far")
# A balcony front: how far its slats stand behind the band, how thick it is,
# and whether its head is a rim; None is a front closed at its head.
FRONT_MODE = ((0.04, 0.06, True), (0.0, 0.08, True), (0.0, 0.08, False), None)
LOGGIA_LAST, VENTS_LAST = 2, 2


# ================================================================ UV mappings
def patch(name):
    return SB.uv_patch(L.PATCHES[name])


def region(fr, name, s0, z0, ppm=PPM):
    return SB.uv_region(fr, L.REGIONS[name], s0, z0, ppm)


def uv_brick(name, k):
    """The brick of wall *name* on storey *k*, from its band's foot. Storeys
    start five bricks apart, so no tone repeats straight up the wall."""
    fr, z0 = FR[name], L.cell(k)
    q = PX[name] / fr.L
    return lambda co: (U0[name] + fr.s_of(co) * q + 80.0 * k, L.WALL_Y0 + (co.z - z0) * PPM)


def uv_plinth(name):
    fr = FR[name]
    return lambda co: (U0[name] + fr.s_of(co) * PPM, L.PLINTH_Y0 + co.z * PPM)


def uv_lying(key, across, z0):
    """A region of seven storeys lying down: height along U."""
    x, y, _w, _h = L.REGIONS[key]
    return lambda co: (x + (co.z - z0) * L.PPF, y + across(co) * L.PPF)


def uv_run(name):
    fr = FR[name]
    return uv_lying(FAR[name], lambda co: fr.s_of(co) - SIDE[name], L.cell(1))


def uv_top(name):
    """The wall over the last balconies, its art the same all along."""
    x, y, w, _h = L.REGIONS["far_top"]
    fr = FR[name]
    return lambda co: (x + fr.s_of(co) / fr.L * w, y + (co.z - L.cell(8)) * L.PPF)


# ====================================================================== walls
def rect(s, z, size):
    w, h = size
    return (s - w / 2.0, s + w / 2.0, z, z + h)


DOOR = rect(HX, 0.0, L.ENTRANCE)


def opening(B, fr, r, key, depth):
    EF.item(B, fr, r, depth, region(fr, key, r[0], r[2]),
            [patch("sill")] + [patch("reveal")] * 3)


def ground(B, name, level):
    fr, top = FR[name], L.cell(1)
    far = WINDOW_MODE[level] == "far"
    door = DOOR if name == "front" else None
    if door:
        x, y, w, h = L.REGIONS["oak"]

        def cheek(co):
            return (x - fr.out_of(co) * PPM, y + co.z * PPM)

        def ceiling(co):
            return (x - fr.out_of(co) * PPM, y + (fr.s_of(co) - door[0]) / L.ENTRANCE[0] * h)
        DF.recess(B, fr, door, 0.0, L.LOBBY, region(fr, "entrance", door[0], 0.0),
                  [cheek, cheek, ceiling, cheek], L.FLOOR)
    if far:
        uv = region(fr, FAR_G[name], 0.0, 0.0, L.PPF)
        outline = [(0.0, 0.0)] + (DF.notch(door) if door else []) + \
            [(fr.L, 0.0), (fr.L, top), (0.0, top)]
        if door:
            EF.fill(B, fr, outline, [], uv)
        else:
            EF.panel(B, fr, 0.0, fr.L, 0.0, top, uv)
        return
    zp = L.Z_PLINTH
    for s0, s1 in ([(0.0, door[0]), (door[1], fr.L)] if door else [(0.0, fr.L)]):
        EF.panel(B, fr, s0, s1, 0.0, zp, uv_plinth(name))
    holes = []
    for i, (kind, s) in enumerate(L.GROUND[name]):
        r = rect(s, L.SILL, L.WINDOW)
        if kind == "win":
            opening(B, fr, r, L.window_kind(i, 0), REVEAL)
        else:
            opening(B, fr, r, "screen", SCREEN_REVEAL if SCREEN_MODE[level] == "recess" else 0.0)
        holes.append(SB.rect_poly(r))
    outline = [(0.0, zp), (fr.L, zp), (fr.L, top), (0.0, top)]
    if door:
        a, b, _z, zd = door
        outline[1:1] = [(a, zp), (a, zd), (b, zd), (b, zp)]
    EF.fill(B, fr, outline, holes, uv_brick(name, 0))


def run(B, name, level):
    """The wall between two corners, over the ground storey."""
    fr, a = FR[name], SIDE[name]
    slot = name == "west" and level <= LOGGIA_LAST
    parts = [(a, a + L.LOGGIA[0]), (a + L.LOGGIA[1], a + L.RUN)] if slot else [(a, a + L.RUN)]
    if WINDOW_MODE[level] == "far":
        for s0, s1 in parts:
            EF.panel(B, fr, s0, s1, L.cell(1), L.cell(8), uv_run(name))
    else:
        for k in range(1, 8):
            rs = []
            for i, s in enumerate(L.windows(name, k)):
                r = rect(a + s, L.STOREY * k + L.SILL, L.WINDOW)
                opening(B, fr, r, L.window_kind(i, k), REVEAL)
                rs.append(r)
            for s0, s1 in parts:
                EF.panel(B, fr, s0, s1, L.cell(k), L.cell(k + 1), uv_brick(name, k),
                         [r for r in rs if s0 < r[0] < s1])
    if slot:
        for k in range(1, 8):
            loggia(B, k, level)


def top(B, name, level):
    fr = FR[name]
    if WINDOW_MODE[level] == "far":
        EF.panel(B, fr, 0.0, fr.L, L.cell(8), L.Z_TOP, uv_top(name))
        return
    zc = L.Z_TOP - L.COPING
    EF.panel(B, fr, 0.0, fr.L, L.cell(8), zc, uv_brick(name, 8))
    EF.panel(B, fr, 0.0, fr.L, zc, L.Z_TOP, patch("coping"))


# ================================================================== balconies
class Cell:
    """One storey's balcony levels: the slab's foot, the band's top, the
    floor, the front's head and the slab over it."""

    def __init__(self, k):
        self.k, f = k, L.STOREY * k
        self.zs, self.zb = L.cell(k), L.cell(k) + L.BAND
        self.zf, self.zr, self.zc = f - L.DROP, f + L.RAIL, L.cell(k + 1)


def section(e, c, mode):
    """The outline of a wall that closes a balcony's end, *e* metres long from
    the back to the wall plane, as (distance, z)."""
    lip, th, rim = mode
    pts = [(0.0, c.zf), (e - lip - th, c.zf)]
    if rim:
        pts += [(e - lip - th, c.zr), (e - lip, c.zr)]
        pts += [(e - lip, c.zb), (e, c.zb)] if lip else []
    else:
        pts += [(e, c.zr)]
    return pts + [(e, c.zc), (0.0, c.zc)]


def slat_uv(dist, z0):
    x, y, _w, _h = L.REGIONS["slats"]
    return lambda co: (x + dist(co) * PPM, y + (co.z - z0) * PPM)


def front_uv(dist, z0):
    x, y, _w, _h = L.REGIONS["front"]
    return lambda co: (x + dist(co) * L.PPB, y + (co.z - z0) * L.PPB)


class Corner:
    """The notch at the corner of signs (sx, sy). Its plan is measured from
    the inner corner: a outward along x to NX, b outward along y to NY."""

    def __init__(self, B, sx, sy):
        self.B, self.sx, self.sy = B, sx, sy
        self.wx = "front" if sy < 0 else "rear"      # the wall its long face lies in
        self.wy = "east" if sx > 0 else "west"

    def p(self, a, b, z):
        return (self.sx * (AX + a), self.sy * (AY + b), z)

    def a_of(self, co):
        return self.sx * co.x - AX

    def b_of(self, co):
        return self.sy * co.y - AY

    def free_x(self, co):
        return NX - self.a_of(co)                    # from the free corner

    def free_y(self, co):
        return NY - self.b_of(co)

    def flat(self, a0, a1, b0, b1, z, uv):
        self.B.face([self.p(a0, b0, z), self.p(a1, b0, z), self.p(a1, b1, z),
                     self.p(a0, b1, z)], uv)

    def ell(self, d0, d1, z0, z1, uvx, uvy, start=0.0):
        """The two strips, mitred at the free corner, between the lines *d0*
        and *d1* behind the wall planes, from height z0 to z1."""
        for pts, uv in (([(start, NY - d0, z0), (NX - d0, NY - d0, z0), (NX - d1, NY - d1, z1),
                          (start, NY - d1, z1)], uvx),
                        ([(NX - d0, start, z0), (NX - d0, NY - d0, z0), (NX - d1, NY - d1, z1),
                          (NX - d1, start, z1)], uvy)):
            self.B.face([self.p(*q) for q in pts], uv)

    def backs(self, c, mode, near):
        """The two walls behind the balcony."""
        for e, at, key in ((NX, lambda t, z: self.p(t, 0.0, z), "back"),
                           (NY, lambda t, z: self.p(0.0, t, z), "sback")):
            across = self.a_of if e == NX else self.b_of
            if near:
                x, y, _w, _h = L.REGIONS[key]

                def uv(co, x=x, y=y, across=across):
                    return (x + across(co) * PPM, y + (co.z - c.zf) * PPM)
            else:
                uv = uv_lying("far_" + key, across, L.cell(1))
            self.B.face([at(t, z) for t, z in section(e, c, mode)], uv)

    def storey(self, c, level):
        """One balcony, open over its front."""
        mode = FRONT_MODE[level]
        lip, th, rim = mode
        near = WINDOW_MODE[level] != "far"
        if near:
            self.ell(0.0, 0.0, c.zs, c.zb, uv_brick(self.wx, c.k), uv_brick(self.wy, c.k))
            if lip:
                self.ell(0.0, lip, c.zb, c.zb, patch("ledge"), patch("ledge"))
            self.ell(lip, lip, c.zb, c.zr, slat_uv(self.free_x, c.zb), slat_uv(self.free_y, c.zb))
        else:
            self.ell(0.0, 0.0, c.zs, c.zr, front_uv(self.free_x, c.zs), front_uv(self.free_y, c.zs))
        if rim:
            self.ell(lip, lip + th, c.zr, c.zr, patch("rim"), patch("rim"))
        self.ell(lip + th if rim else 0.0, lip + th, c.zr, c.zf, patch("inner"), patch("inner"))
        self.flat(0.0, NX - lip - th, 0.0, NY - lip - th, c.zf, patch("floor"))
        self.backs(c, mode, near)
        self.flat(0.0, NX, 0.0, NY, c.zc, patch("soffit"))

    def lid_uv(self, co):
        x, y, _w, _h = L.REGIONS["lid"]
        return (x + self.free_x(co) * L.PPF, y + self.free_y(co) * L.PPF)

    def far_base(self):
        """The last tier's part of the body: the first balcony, closed at its
        front's head, and the walls and the soffit over it."""
        c = Cell(1)
        self.ell(0.0, 0.0, c.zs, c.zr, front_uv(self.free_x, c.zs), front_uv(self.free_y, c.zs))
        self.flat(0.0, NX, 0.0, NY, c.zr, self.lid_uv)
        z = L.cell(8)
        self.B.face([self.p(0.0, 0.0, c.zr), self.p(NX, 0.0, c.zr), self.p(NX, 0.0, z),
                     self.p(0.0, 0.0, z)], uv_lying("far_back", self.a_of, L.cell(1)))
        self.B.face([self.p(0.0, 0.0, c.zr), self.p(0.0, NY, c.zr), self.p(0.0, NY, z),
                     self.p(0.0, 0.0, z)], uv_lying("far_sback", self.b_of, L.cell(1)))
        self.flat(0.0, NX, 0.0, NY, z, patch("soffit"))

    def far_box(self, k):
        """The last tier's balcony *k*: a closed box, GAP clear of the walls."""
        c = Cell(k)
        self.ell(0.0, 0.0, c.zs, c.zr, front_uv(self.free_x, c.zs), front_uv(self.free_y, c.zs),
                 start=GAP)
        self.flat(GAP, NX, GAP, NY, c.zr, self.lid_uv)
        self.flat(GAP, NX, GAP, NY, c.zs, patch("soffit"))
        for q, r in (((GAP, GAP), (NX, GAP)), ((GAP, GAP), (GAP, NY))):
            self.B.face([self.p(*q, c.zs), self.p(*r, c.zs), self.p(*r, c.zr), self.p(*q, c.zr)],
                        patch("cheek"))
        return self.B


CORNERS = ((1, -1), (1, 1), (-1, 1), (-1, -1))


def loggia(B, k, level):
    """The fifth flat's balcony in the west wall, as the corners' are built."""
    c, fr, mode = Cell(k), FR["west"], FRONT_MODE[level]
    lip, th, rim = mode
    near = WINDOW_MODE[level] != "far"
    s0, s1 = (SIDE["west"] + s for s in L.LOGGIA)
    D = L.LOGGIA_D

    def strip(d0, z0, d1, z1, uv):
        B.face([fr.P(s0, z0, d0), fr.P(s1, z0, d0), fr.P(s1, z1, d1), fr.P(s0, z1, d1)], uv)

    def along(co):
        return fr.s_of(co) - s0
    if near:
        strip(0.0, c.zs, 0.0, c.zb, uv_brick("west", k))
        if lip:
            strip(0.0, c.zb, lip, c.zb, patch("ledge"))
        strip(lip, c.zb, lip, c.zr, slat_uv(along, c.zb))
        back = region(fr, "back", s0, c.zf)
    else:
        strip(0.0, c.zs, 0.0, c.zr, front_uv(along, c.zs))
        back = uv_lying("far_back", along, L.cell(1))
    if rim:
        strip(lip, c.zr, lip + th, c.zr, patch("rim"))
    strip(lip + th if rim else 0.0, c.zr, lip + th, c.zf, patch("inner"))
    strip(lip + th, c.zf, D, c.zf, patch("floor"))
    strip(D, c.zf, D, c.zc, back)
    strip(0.0, c.zc, D, c.zc, patch("soffit"))
    for s in (s0, s1):
        B.face([fr.P(s, z, D - e) for e, z in section(D, c, mode)], patch("cheek"))


# ======================================================================= roof
def plant_rect():
    (x, y), (w, d, _h) = PLANT_AT, L.PLANT
    return x - w / 2.0, x + w / 2.0, y - d / 2.0, y + d / 2.0


def roof(B):
    """The parapet's top and inner faces, the deck, and the plant room."""
    zt, zd = L.Z_TOP, L.Z_DECK
    ix, iy = HX - RIM, HY - RIM
    outer = [(-HX, -HY), (HX, -HY), (HX, HY), (-HX, HY)]
    inner = [(-ix, -iy), (ix, -iy), (ix, iy), (-ix, iy)]
    for n in range(4):
        m = (n + 1) % 4
        B.face([outer[n] + (zt,), outer[m] + (zt,), inner[m] + (zt,), inner[n] + (zt,)],
               patch("coping"))
        B.face([inner[m] + (zd,), inner[n] + (zd,), inner[n] + (zt,), inner[m] + (zt,)],
               patch("upstand"))
    x0, x1, y0, y1 = plant_rect()
    foot = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]

    def felt(co):
        return ((co.x + 16.0) * PPM, L.ROOF_Y0 + (co.y + iy) / (2.0 * iy) * L.ROOF_H)
    SB.fill_planar(B, [inner, foot], lambda x, y: (x, y, zd), felt)
    zp, q = zd + L.PLANT[2], L.PLANT_PPM
    for n, key in enumerate(("plant", "plant_side", "plant", "plant_side")):
        fr = InwardFrame(foot[n], foot[(n + 1) % 4])
        # the back is the front's plain half, twice
        uv = region(fr, key, 0.0, zd, q)
        if n == 2:
            x, y, w, _h = L.REGIONS["plant_side"]

            def uv(co, fr=fr):
                return (x + fr.s_of(co) / fr.L * w, y + (co.z - zd) * q)
        EF.panel(B, fr, 0.0, fr.L, zd, zp, uv)
    B.face([p + (zp,) for p in foot], patch("plant_top"))


def solar(x0, y0):
    """A low row of panels: a wedge falling toward the street."""
    B = Builder()
    w, slope, _q = L.SOLAR
    lo, hi = L.Z_DECK + ROW[0], L.Z_DECK + ROW[1]
    d = (slope ** 2 - (hi - lo) ** 2) ** 0.5
    x, y, rw, rh = L.REGIONS["solar"]
    x1, y1 = x0 + w, y0 + d
    B.face([(x0, y0, lo), (x1, y0, lo), (x1, y1, hi), (x0, y1, hi)],
           lambda co: (x + (co.x - x0) / w * rw, y + (co.y - y0) / d * rh))
    side = patch("solar_back")
    B.face([(x1, y1, lo), (x0, y1, lo), (x0, y1, hi), (x1, y1, hi)], side)
    B.face([(x0, y0, lo), (x0, y1, lo), (x1, y1, lo), (x1, y0, lo)], patch("blank"))
    B.face([(x0, y0, lo), (x0, y1, hi), (x0, y1, lo)], side)
    B.face([(x1, y0, lo), (x1, y1, lo), (x1, y1, hi)], side)
    return B


def fittings(level):
    out = [(solar(*at), "tmp_solar") for at in ROWS]
    a, h = VENT
    if level <= VENTS_LAST:
        out += [(SB.box(Builder(), x - a, x + a, y - a, y + a, L.Z_DECK + GAP, L.Z_DECK + h,
                        patch("vent"), patch("cap"), patch("blank")), "tmp_vent")
                for x, y in VENTS]
    return out


# =================================================================== assembly
def body(level):
    B = Builder()
    for name in FR:
        ground(B, name, level)
        run(B, name, level)
        top(B, name, level)
    for signs in CORNERS:
        corner = Corner(B, *signs)
        if FRONT_MODE[level] is None:
            corner.far_base()
        else:
            for k in range(1, 8):
                corner.storey(Cell(k), level)
    roof(B)
    EF.conform(B)
    SB.close_solid(B, patch("blank"), count=1)
    return B


def build_lod(level):
    loose = fittings(level)
    if FRONT_MODE[level] is None:
        loose += [(Corner(Builder(), *signs).far_box(k), "tmp_balcony")
                  for signs in CORNERS for k in range(2, 8)]
    return EF.assemble(L.ASSET, level, body(level), [], loose)


# ===================================================================== checks
# The block whose plot this one takes over: the box its plan must keep to and
# its street door, in the exported frame, relative to the pivot.
OLD_BOUNDS = (10.85, 9.05)
OLD_DOOR = (0.0, 9.00)
DOOR_TOL = 0.30


def limit_problems(piv, half):
    """The plan's *half* sizes and the street door about pivot *piv* against
    the old block's; prints the differences."""
    bad = []
    dx, dz = -piv[0] - OLD_DOOR[0], HY + piv[1] - OLD_DOOR[1]
    print("LIMIT door: dx %+.4f dz %+.4f (at most %.2f)" % (dx, dz, DOOR_TOL))
    if max(abs(dx), abs(dz)) > DOOR_TOL:
        bad.append("the street door is off its old place")
    print("LIMIT half plan %.4f x %.4f within %.4f x %.4f" % (tuple(half) + OLD_BOUNDS))
    if half[0] > OLD_BOUNDS[0] + 1e-4 or half[1] > OLD_BOUNDS[1] + 1e-4:
        bad.append("the plan leaves the old bounds")
    return bad


def check_layout():
    """The constraints that are invisible in the numbers and plain once
    rendered; a list of what is wrong."""
    p = limit_problems((0.0, 0.0), (HX, HY))
    for name, fr in FR.items():
        if abs(fr.L - 2 * SIDE[name] - L.RUN) > EPS:
            p.append("%s: the run between the corners is not %.2f m" % (name, L.RUN))
        for k in range(1, 8):               # both patterns, every storey
            rs = [rect(s, L.SILL, L.WINDOW) for s in L.windows(name, k)]
            blocks = [L.LOGGIA + (0.0, 9.0)] if name == "west" else []
            for i, r in enumerate(rs):
                if r[0] < 0.6 or r[1] > L.RUN - 0.6:
                    p.append("%s, storey %d: the window at %.2f crowds a corner" % (name, k, r[0]))
                if any(overlap(r, q, 0.6) for q in rs[i + 1:] + blocks):
                    p.append("%s, storey %d: openings crowd at %.2f" % (name, k, r[0]))
        rs = [rect(s, L.SILL, L.WINDOW) for _kind, s in L.GROUND[name]]
        rs += [DOOR] if name == "front" else []
        for i, r in enumerate(rs):
            if r[0] < 0.6 or r[1] > fr.L - 0.6 or any(overlap(r, q, 0.6) for q in rs[i + 1:]):
                p.append("%s, ground: openings crowd at %.2f" % (name, r[0]))
    if L.SILL < L.BAND - L.SLAB or L.SILL + L.WINDOW[1] > L.STOREY - L.SLAB - 0.2:
        p.append("the windows run into the relief bands")
    if (4 + 1) * len(L.FLOORS) != 35:
        p.append("balconies do not make five to a storey")
    x0, x1, y0, y1 = plant_rect()
    w, slope, _q = L.SOLAR
    ix, iy = HX - RIM - 0.5, HY - RIM - 0.4
    boxes = [(x, x + w, y, y + slope) for x, y in ROWS]
    boxes += [(x - VENT[0], x + VENT[0], y - VENT[0], y + VENT[0]) for x, y in VENTS]
    for i, b in enumerate(boxes):
        if b[0] < -ix or b[1] > ix or b[2] < -iy or b[3] > iy:
            p.append("a roof fitting at (%.1f, %.1f) crowds the parapet" % (b[0], b[2]))
        if any(overlap(b, q, 0.4) for q in boxes[i + 1:] + [(x0, x1, y0, y1)]):
            p.append("roof fittings crowd each other at (%.1f, %.1f)" % (b[0], b[2]))
    p += DF.problems(L.FLOOR, "the street door", DOOR, L.LOBBY)
    return p


def build_all():
    return BUILD.build_all(check_layout, build_lod)


# ====================================================================== facts
def facts():
    """The sidecar's per-asset half, in the build frame. The niche, the
    corners' balconies and the loggia count in no floor area; balcony doors
    are not listed."""
    lo, hi = asset_build.plan_box(BUILD.lod(0))
    bad = limit_problems(BUILD.pivot, [max(abs(lo[i]), abs(hi[i])) for i in (0, 1)])
    if bad:
        raise ValueError("; ".join(bad))
    whole = 4.0 * HX * HY
    ground_area = whole - L.ENTRANCE[0] * L.LOBBY
    flats = whole - 4.0 * NX * NY - (L.LOGGIA[1] - L.LOGGIA[0]) * L.LOGGIA_D
    return {
        "hero": False, "dwellings": 5 * len(L.FLOORS),
        "footprint": [(-HX, -HY), (HX, -HY), (HX, HY), (-HX, HY)],
        "storeys": [(0.0, ground_area)] + [(z, flats) for z in L.FLOORS],
        "doors": [model_facts.wall_door("entrance", "entrance", (-HX, -HY), (HX, -HY), HX, 0.0,
                                        L.LEAF_W, L.LEAF_H, main=True)],
    }


def render_views(out_dir, level=0, res=(1600, 1000)):
    """The working views CLAUDE.md asks for before export, and more at eye
    level; not committed."""
    return SB.render_views(BUILD, out_dir, level, res, figures=((2.6, -10.4), (-8.0, 10.6)), views=(
        SB.AERIAL, SB.AERIAL_REAR,
        SB.look("eye_front", (19.0, -32.0, 1.7), (0.0, -5.0, 11.0), 26.0),
        SB.look("eye_rear", (-20.0, 30.0, 1.7), (0.0, 5.0, 11.0), 26.0),
        SB.look("entrance", (4.5, -19.0, 1.7), (0.4, -8.9, 2.4)),
        SB.look("balconies", (20.0, -23.0, 13.0), (8.4, -7.6, 11.5)),
        SB.look("corner", (15.5, -17.0, 1.7), (8.6, -8.4, 4.4)),
        SB.look("roof", (17.0, -24.0, 36.0), (0.0, -1.0, 23.5))))


if __name__ == "__main__":
    BUILD.main(build_all, facts)
