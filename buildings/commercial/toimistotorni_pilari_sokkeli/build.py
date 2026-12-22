# SPDX-License-Identifier: GPL-3.0-or-later

"""Deterministic rebuild of toimistotorni_pilari_sokkeli, all four LOD tiers.

    python3 facade_atlas.py export                       # the textures first
    blender --background source.blend --python build.py  # build, export, render

A composite Finnish office tower of the 1970s, ten storeys: a tower of eight,
4 x 2 bays, on a base of two, 5 x 3 bays. Pale piers stand 0.30 m out of the
tower's walls from the base's roof to the parapet, dark sheet and glass between
them, the same bay on all four sides. The base's street front and its first bay
round the east corner stand back behind free columns, on a floor slab. A closed
plant floor with the sign stands on the roof.

The body is meshed directly as one closed solid. On the first two tiers the
piers are part of it and every window band is a recess; on the last two the
walls are flat, a storey to a quad, and the piers are closed boxes just clear
of them. Every number shared with the atlas comes from facade_atlas.py.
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
import bmesh  # noqa: E402

import asset_build  # noqa: E402
import door_floor as DF  # noqa: E402
import element_facade as EF  # noqa: E402
import model_facts  # noqa: E402
import shell_build as SB  # noqa: E402
from shell_build import InwardFrame, overlap  # noqa: E402

asset_build.check_toolchain()
TINT = (1.0, 0.90, 0.76)         # the reference lit factor: office light, warm white
BUILD = asset_build.Asset(L.ASSET, HERE, L.VARIANTS, L.DEFAULT_VARIANT, tint=TINT)
Builder = functools.partial(SB.Builder, L.ATLAS)
PPM, EPS = L.PPM, 1e-6
BAY, HALF, OUT, T = L.BAY, L.PIER / 2.0, L.OUT, DF.T
GAP = 0.02                       # between solids that must not touch

# ------------------------------------------------------------------- massing
# The front (the street) faces -Y. A frame runs along a wall between the axes
# of its two corner piers; its third coordinate is depth, negative for what
# stands out.
BX, BY = L.BASE
TX, TY = L.TOWER
SIDES = ("front", "east", "rear", "west")


def frames(x, y):
    pts = [(-x, -y), (x, -y), (x, y), (-x, y)]
    return {n: InwardFrame(pts[i], pts[(i + 1) % 4]) for i, n in enumerate(SIDES)}


BASE, TOWER = frames(BX, BY), frames(TX, TY)
RIM = 0.30                       # a parapet's thickness
YG = -(BY - L.SETBACK)           # the set-back's glass, along the street
XG = BX - L.SETBACK              # and round the corner
YN = -BY + BAY - HALF            # where the set-back ends on the east side
XW = -BX + HALF                  # and at the west corner
DOOR_BAY, SERVICE_BAY = 1, 1     # from the viewer's left, on the front and the rear

# On the roofs: x, y, half sizes, height
UNITS = ((-9.0, 9.0), (3.2, 9.0))
UNIT = (1.20, 0.70, 1.20)
HATCHES = ((-11.0, 0.0, L.Z_DECK), (16.2, -4.0, L.Z_GRAVEL))
HATCH = (0.50, 0.50, 0.40)
FANS = ((-4.6, 0.6), (-2.6, 0.6))
FAN = (0.62, 0.85)               # radius, height
MAST = (5.2, 0.8, 0.05, 4.0)     # x, y, half its width, its height

# ---------------------------------------------------------------------- tiers
RECESS = (0.15, 0.15, 0.0, 0.0)  # how deep the window bands stand
FAN_SIDES = (12, 8, 4, 3)
HATCH_LAST = 2


# ================================================================ UV mappings
def patch(name):
    return SB.uv_patch(L.PATCHES[name])


def region(fr, name, s0, z0, ppm=PPM):
    return SB.uv_region(fr, L.REGIONS[name], s0, z0, ppm)


def bay_region(fr, name, k, z0):
    """A base bay's picture between its piers, every other one mirrored, so
    that the same room does not stand behind every bay."""
    s0, s1 = k * BAY + HALF, (k + 1) * BAY - HALF
    x, y, _w, _h = L.REGIONS[name]
    return lambda co: (x + ((s1 - fr.s_of(co)) if k % 2 else (fr.s_of(co) - s0)) * PPM,
                       y + (co.z - z0) * PPM)


def uv_tower(name, k):
    """Tower storey *k* (0 to 8; 8 is the parapet) of wall *name* on the band."""
    fr, side = TOWER[name], SIDES.index(name)
    shift, flip = L.bay_shift(k, side)
    z0 = L.FLOORS[2] + L.STOREY * k

    def f(co):
        s = fr.s_of(co)
        s = (2.0 * BAY - s if flip else s) + shift * BAY
        return s * PPM, L.TOWER_Y0 + (co.z - z0) * L.PPV
    return f


def uv_pier(across):
    """A tower pier on its strip: height along U, *across* it up V."""
    x, y, _w, _h = L.REGIONS["pier"]
    return lambda co: (x + (co.z - L.PIER_Z[0]) * L.PIER_Q, y + across(co) * L.PIER_Q)


def uv_column(across, z0=0.0):
    x, y, _w, _h = L.REGIONS["column"]
    return lambda co: (x + (co.z - z0) * L.CQ, y + across(co) * L.CQ)


def uv_fascia(fr, k, z1):
    """Bay *k* of a fascia, its top at *z1*; an end bay's 0.30 m past the axis
    are taken up by the plain panels."""
    x, y, w, h = L.REGIONS["fascia"]
    n = int(round(fr.L / BAY))
    a = k * BAY - (OUT if k == 0 else 0.0)
    b = (k + 1) * BAY + (OUT if k == n - 1 else 0.0)
    return lambda co: (x + (fr.s_of(co) - a) / (b - a) * w, y + h - (z1 - co.z) * L.FQ)


def uv_strip(name, u, v, u1, v1):
    """A roof strip: *u* 0 to *u1* metres and *v* 0 to *v1* over the region."""
    x, y, w, h = L.REGIONS[name]
    return lambda co: (x + u(co) / u1 * w, y + v(co) / v1 * h)


# ====================================================================== piers
def quad(B, fr, s0, s1, z0, z1, depth, uv):
    EF.panel(B, fr, s0, s1, z0, z1, uv, out=depth)


def cheek(B, fr, s, d0, d1, z0, z1, uv):
    """An upright face across the wall at *s*, from depth *d0* to *d1*."""
    if d1 - d0 > EPS:
        B.face([fr.P(s, z0, d0), fr.P(s, z0, d1), fr.P(s, z1, d1), fr.P(s, z1, d0)], uv)


def level_face(B, fr, s0, s1, d0, d1, z, uv):
    B.face([fr.P(s0, z, d0), fr.P(s1, z, d0), fr.P(s1, z, d1), fr.P(s0, z, d1)], uv)


def out_from(fr, d=0.0):
    return lambda co: fr.out_of(co) + d


# ====================================================================== tower
def tower_near(B, name, level):
    """A tower wall with its piers and its window bands set back."""
    fr = TOWER[name]
    n, rec = int(round(fr.L / BAY)), RECESS[level]
    z0, z1 = L.PIER_Z
    for i in range(n + 1):
        a = i * BAY
        quad(B, fr, a - HALF, a + HALF, z0, z1, -OUT, uv_pier(lambda co, a=a: fr.s_of(co) - a + HALF))
        for s, there in ((a - HALF, i > 0), (a + HALF, i < n)):
            if there:
                cheek(B, fr, s, -OUT, 0.0, z0, z1, uv_pier(out_from(fr)))
    for k in range(9):
        f = L.FLOORS[2] + L.STOREY * k
        uv = uv_tower(name, k)
        for i in range(n):
            s0, s1 = i * BAY + HALF, (i + 1) * BAY - HALF
            zs, zh = f + L.SILL, f + L.HEAD
            quad(B, fr, s0, s1, max(f, z0), zs, 0.0, uv)
            if k < 8:
                SB.recess(B, fr, SB.rect_poly((s0, s1, zs, zh)), 0.0, rec, uv,
                          [patch("sill"), patch("jamb"), patch("head"), patch("jamb")])
                quad(B, fr, s0, s1, zh, f + L.STOREY, 0.0, uv)


def tower_far(B, name):
    """The same wall flat, a storey to a quad; its piers are pier_boxes()."""
    fr = TOWER[name]
    for k in range(9):
        f = L.FLOORS[2] + L.STOREY * k
        quad(B, fr, 0.0, fr.L, max(f, L.Z_GRAVEL), min(f + L.STOREY, L.Z_TOP), 0.0, uv_tower(name, k))


def pier_boxes(level):
    """The far tiers' piers: a box on each axis and an L round each corner,
    on the last tier the triangle the L's two outer faces span."""
    out = []
    z0, z1 = L.Z_GRAVEL + GAP, L.Z_TOP
    for name, fr in TOWER.items():
        for i in range(1, int(round(fr.L / BAY))):
            a, B = i * BAY, Builder()
            ring = [fr.P(a - HALF, 0.0, -OUT), fr.P(a + HALF, 0.0, -OUT),
                    fr.P(a + HALF, 0.0, -GAP), fr.P(a - HALF, 0.0, -GAP)]
            side = uv_pier(out_from(fr))
            SB.prism(B, [p[:2] for p in ring], z0, z1,
                     [uv_pier(lambda co, a=a, fr=fr: fr.s_of(co) - a + HALF), side, patch("blank"), side],
                     patch("coping"), patch("blank"))
            out.append((B, "tmp_pier"))
        # the corner at the wall's start, shared with the wall before it
        g = TOWER[SIDES[(SIDES.index(name) - 1) % 4]]
        ring = [(-OUT, -OUT), (HALF, -OUT), (HALF, -GAP), (-GAP, -GAP), (-GAP, HALF), (-OUT, HALF)]
        B, back = Builder(), patch("blank")
        sides = [uv_pier(lambda co, fr=fr: fr.s_of(co) + HALF), uv_pier(out_from(fr)), back, back,
                 uv_pier(out_from(g)), uv_pier(lambda co, g=g: g.s_of(co) - g.L + HALF)]
        if level == 3:
            e = HALF - GAP                      # the third side clears the wall's corner
            ring, sides = [(-OUT, -OUT), (e, -OUT), (-OUT, e)], [sides[0], sides[1], sides[5]]
        SB.prism(B, [fr.P(s, 0.0, d)[:2] for s, d in ring], z0, z1, sides, patch("coping"), back)
        out.append((B, "tmp_corner"))
    return out


# ======================================================================= base
def set_back(name, k):
    """Whether bay *k* of base wall *name* stands back at the ground."""
    return name == "front" or (name == "east" and k == 0)


def ground_bay(B, name, k, level):
    """A bay's ground storey between its piers, from the wall plane in."""
    fr = BASE[name]
    s0, s1 = k * BAY + HALF, (k + 1) * BAY - HALF
    zt, rec = L.Z_SOFFIT, RECESS[level]
    if name == "rear" and k == SERVICE_BAY:
        uv = region(fr, "service", s0, 0.0, L.SQ)
        if not rec:
            quad(B, fr, s0, s1, 0.0, zt, 0.0, uv)
            return
        d = service_rect()
        DF.recess(B, fr, d, 0.0, L.SERVICE_D, region(fr, "door", d[0], 0.0, 64.0),
                  [patch("sill"), patch("jamb"), patch("head"), patch("jamb")], L.FLOOR_SERVICE)
        EF.fill(B, fr, [(s0, 0.0)] + DF.notch(d) + [(s1, 0.0), (s1, zt), (s0, zt)], [], uv)
        return
    uv = bay_region(fr, "ground", k, 0.0)
    if not rec:
        quad(B, fr, s0, s1, 0.0, zt, 0.0, uv)
        return
    quad(B, fr, s0, s1, 0.0, L.G_SILL, 0.0, uv)
    SB.recess(B, fr, SB.rect_poly((s0, s1, L.G_SILL, L.G_HEAD)), 0.0, rec, uv,
              [patch("sill"), patch("jamb"), patch("head"), patch("jamb")])
    quad(B, fr, s0, s1, L.G_HEAD, zt, 0.0, uv)


def service_rect():
    c = SERVICE_BAY * BAY + L.SERVICE_S
    return (c - L.SERVICE[0] / 2.0, c + L.SERVICE[0] / 2.0, 0.0, L.SERVICE[1])


def base_wall(B, name, level):
    """A base wall: piers and fascias on one plane, the bays 0.30 m behind."""
    fr = BASE[name]
    n = int(round(fr.L / BAY))
    zt, z2, h2 = L.Z_SOFFIT, L.Z_SILL2, L.Z_HEAD2
    for i in range(n + 1):
        a = i * BAY
        u = uv_column(lambda co, a=a: fr.s_of(co) - a + HALF)
        if not (name == "front" and i > 0) and not (name == "east" and i == 0):
            quad(B, fr, a - HALF, a + HALF, 0.0, zt, -OUT, u)
        quad(B, fr, a - HALF, a + HALF, z2, h2, -OUT,
             uv_column(lambda co, a=a: fr.s_of(co) - a + HALF, z2 - 1.0))
    for k in range(n):
        a, b = k * BAY, (k + 1) * BAY
        s0, s1 = a + HALF, b - HALF
        e0, e1 = a - (OUT if k == 0 else 0.0), b + (OUT if k == n - 1 else 0.0)
        foot = L.Z_SOFFIT + L.CANOPY[1] if name == "front" and k == DOOR_BAY else zt
        quad(B, fr, e0, e1, foot, z2, -OUT, uv_fascia(fr, k, z2))
        quad(B, fr, e0, e1, h2, L.Z_BASE, -OUT, uv_fascia(fr, k, L.Z_BASE))
        # the second storey's windows, at the back of the frame
        quad(B, fr, s0, s1, z2, h2, 0.0, bay_region(fr, "second", k, z2))
        level_face(B, fr, s0, s1, -OUT, 0.0, z2, patch("ledge"))
        level_face(B, fr, s0, s1, -OUT, 0.0, h2, patch("under"))
        for s in (s0, s1):
            cheek(B, fr, s, -OUT, 0.0, z2, h2, uv_column(out_from(fr), z2 - 1.0))
        if not set_back(name, k):
            ground_bay(B, name, k, level)
            level_face(B, fr, s0, s1, -OUT, 0.0, zt, patch("under"))
            for s in (s0, s1):
                cheek(B, fr, s, -OUT, 0.0, 0.0, zt, uv_column(out_from(fr)))


def base_far(B):
    """The last tier's base: a bay to a quad, all on the piers' plane, over
    the set-back that is still there."""
    for name, fr in BASE.items():
        n = int(round(fr.L / BAY))
        for k in range(n):
            key = "far_service" if name == "rear" and k == SERVICE_BAY else "far_bay"
            x, y, _w, _h = L.REGIONS[key]
            a, b = k * BAY - (OUT if k == 0 else 0.0), (k + 1) * BAY + (OUT if k == n - 1 else 0.0)

            turn = k % 2 and key == "far_bay"        # as bay_region()
            # the corner's 0.30 m past the axis runs into the region's own
            # padding; a mirrored bay lies a whole texture on, which looks the
            # same and keeps the cleanup from joining it to its neighbours

            def uv(co, fr=fr, x=x, y=y, a=k * BAY, turn=turn):
                s = fr.s_of(co) - a
                return x + (L.ATLAS + (BAY - s) * L.FAR_Q if turn else s * L.FAR_Q), y + co.z * L.FAR_Q
            z0 = L.Z_SOFFIT if set_back(name, k) else 0.0
            if name == "front" and k == DOOR_BAY:
                z0 += L.CANOPY[1]
            quad(B, fr, a, b, z0, L.Z_BASE, -OUT, uv)
    # the piers the set-back ends at, where its bays leave the ground open
    for fr, s0, s1, a in ((BASE["front"], -OUT, HALF, 0.0), (BASE["east"], BAY - HALF, BAY, BAY)):
        quad(B, fr, s0, s1, 0.0, L.Z_SOFFIT, -OUT,
             uv_column(lambda co, fr=fr, a=a: fr.s_of(co) - a + HALF))


# =================================================================== set-back
def flat(B, pts, z, uv):
    """A level polygon, convex or not."""
    SB.fill_planar(B, [pts], lambda x, y: (x, y, z), uv)


def setback(B, level):
    """The street front's ground storey behind its columns: slab, glass,
    soffit and canopy, round the east corner to the first pier there."""
    F, E = BASE["front"], BASE["east"]
    zt, yo, yc = L.Z_SOFFIT, -BY - OUT, -BY - OUT + L.PIER       # columns: yo to yc
    far = level == 3                                             # its columns are loose
    sx, sy, sw, sh = L.REGIONS["soffit"]
    deep = L.SETBACK + OUT

    def soffit(fr, a):
        return lambda co: (sx + min(max((fr.s_of(co) - a) / BAY, 0.0), 1.0) * sw,
                           sy + min(abs(fr.out_of(co) - OUT) / deep, 1.0) * sh)
    for k in range(5):
        xa, xb = -BX + k * BAY, -BX + (k + 1) * BAY
        x0, last = max(xa, XW), k == 4
        # the slab and its nosing on the wall line, notched round the columns
        ca = [] if far or k == 0 else [(xa, yc), (xa + HALF, yc)]
        a = xa + HALF if ca else x0
        tail = [(xb - HALF, -BY), (xb - HALF, yc), (xb, yc), (xb, YG)]
        if not far:
            uv = DF.uv(F, L.FLOOR, k * BAY)
            flat(B, [(x0, YG)] + ca + [(a, -BY)] + tail, T, uv)
            b = xb - HALF
            B.face([(a, -BY, 0.0), (b, -BY, 0.0), (b, -BY, T), (a, -BY, T)], uv)
        # the soffit, out to the fascia
        end = xb + (OUT if last else 0.0)
        ca = [] if far or k == 0 else [(xa, yc), (xa + HALF, yc)]
        tail = [(end, yo), (end, YG)] if far else \
            [(xb - HALF, yo), (xb - HALF, yc), (end, yc), (end, YG)]
        flat(B, [(x0, YG)] + ca + [(a, yo)] + tail, zt, soffit(F, k * BAY))
        # the glass
        x1 = XG if last else xb
        cuts = [(x0, x1, "lobby", xa)]
        if k == DOOR_BAY:
            m = (xa + xb) / 2.0
            e0, e1 = m - L.ENTRANCE_W / 2.0, m + L.ENTRANCE_W / 2.0
            cuts = [(x0, e0, "lobby", xa), (e0, e1, "entrance", e0), (e1, x1, "lobby", xa)]
        for p, q, key, u0 in cuts:
            B.face([(p, YG, T), (q, YG, T), (q, YG, zt), (p, YG, zt)],
                   region(F, key, u0 + BX, T))
    if far:                              # one slab along the street
        x, y, w, _h = L.FLOOR.rect

        def uv(co):
            return x + (co.x - XW) / (BX - XW) * w, y + (co.z + co.y + BY) * L.FLOOR.ppm
        B.face([(XW, -BY, T), (BX, -BY, T), (BX, YG, T), (XW, YG, T)], uv)
        B.face([(XW, -BY, 0.0), (BX, -BY, 0.0), (BX, -BY, T), (XW, -BY, T)], uv)
    # round the corner
    uv = DF.uv(E, L.FLOOR, L.SETBACK)
    B.face([(XG, YG, T), (BX, YG, T), (BX, YN, T), (XG, YN, T)], uv)
    y0 = -BY if far else yc
    B.face([(BX, y0, 0.0), (BX, YN, 0.0), (BX, YN, T), (BX, y0, T)], uv)
    xo = BX + OUT
    B.face([(XG, YG, zt), (xo, YG, zt), (xo, YN, zt), (XG, YN, zt)], soffit(E, 0.0))
    B.face([(XG, YG, T), (XG, YN, T), (XG, YN, zt), (XG, YG, zt)],
           region(E, "lobby", L.SETBACK, T))
    # its two ends: the west corner's pier and wall, and the east side's pier
    fx, fy, _fw, _fh = L.REGIONS["fascia"]
    gx, gy, _gw, _gh = L.REGIONS["ground"]

    def end_wall(p0, p1, z0, across, outer):
        """One end's face from *p0* to *p1* in plan: a pier's side outside
        the wall line, a pale panel on the stone base inside it."""
        def face(za, zb, uv):
            B.face([p0 + (za,), p1 + (za,), p1 + (zb,), p0 + (zb,)], uv)
        if outer:
            face(z0, zt, uv_column(across))
            return
        face(z0, L.STONE, lambda co: (gx + (0.1 + across(co)) * PPM, gy + co.z * PPM))
        face(L.STONE, zt, lambda co: (fx + (0.05 + co.z) * L.FQ, fy + (0.05 + across(co)) * L.FQ))
    if far:
        def pale(across):
            return lambda co: (fx + (0.05 + co.z) * L.FQ,
                               fy + (0.05 + 0.8 * across(co)) * L.FQ)
        B.face([(XW, yo, 0.0), (XW, -BY, 0.0), (XW, -BY, T), (XW, YG, T), (XW, YG, zt),
                (XW, yo, zt)], pale(lambda co: co.y - yo))
        B.face([(XG, YN, T), (BX, YN, T), (BX, YN, 0.0), (xo, YN, 0.0), (xo, YN, zt),
                (XG, YN, zt)], pale(lambda co: xo - co.x))
    else:
        end_wall((XW, yo), (XW, -BY), 0.0, lambda co: co.y - yo, True)
        end_wall((XW, -BY), (XW, YG), T, lambda co: co.y + BY, False)
        end_wall((XG, YN), (BX, YN), T, lambda co: BX - co.x, False)
        end_wall((BX, YN), (xo, YN), 0.0, lambda co: co.x - BX, True)
    if not far:
        for k in range(1, 6):
            column(B, -BX + k * BAY, corner=k == 5)
    # the canopy goes on from the soffit
    x0, x1 = -BX + DOOR_BAY * BAY, -BX + (DOOR_BAY + 1) * BAY
    y1, z1 = yo - L.CANOPY[0], zt + L.CANOPY[1]
    B.face([(x0, y1, zt), (x1, y1, zt), (x1, yo, zt), (x0, yo, zt)], soffit(F, DOOR_BAY * BAY))
    B.face([(x0, y1, z1), (x1, y1, z1), (x1, yo, z1), (x0, yo, z1)], patch("canopy"))
    e = patch("canopy_edge")
    B.face([(x0, y1, zt), (x1, y1, zt), (x1, y1, z1), (x0, y1, z1)], e)
    for x in (x0, x1):
        B.face([(x, y1, zt), (x, yo, zt), (x, yo, z1), (x, y1, z1)], e)


def column(B, x, corner):
    """A free column from the ground to the soffit: its outer half stands
    before the slab's nosing, its inner half on the slab."""
    y0, y1, zt = -BY - OUT, -BY - OUT + L.PIER, L.Z_SOFFIT
    a, b = x - HALF, x + HALF
    ux, uy = uv_column(lambda co: co.x - a), uv_column(lambda co: co.y - y0)

    def side(xs, inner):
        if inner:                        # from the slab behind the nosing
            B.face([(xs, y0, 0.0), (xs, -BY, 0.0), (xs, -BY, T), (xs, y1, T), (xs, y1, zt),
                    (xs, y0, zt)], uy)
        else:                            # the corner's outer face, wholly before it
            B.face([(xs, y0, 0.0), (xs, y1, 0.0), (xs, y1, zt), (xs, y0, zt)], uy)
    B.face([(a, y0, 0.0), (b, y0, 0.0), (b, y0, zt), (a, y0, zt)], ux)
    side(a, True)
    side(b, not corner)
    if corner:
        B.face([(a, y1, T), (BX, y1, T), (BX, y1, 0.0), (b, y1, 0.0), (b, y1, zt), (a, y1, zt)], ux)
    else:
        B.face([(a, y1, T), (b, y1, T), (b, y1, zt), (a, y1, zt)], ux)


def column_boxes():
    """The last tier's columns, clear of the soffit and the slab: the front
    face and two sides that meet behind it."""
    out, z0, z1 = [], T + GAP, L.Z_SOFFIT - GAP
    for k in range(1, 6):
        x, y0 = -BX + k * BAY, -BY - OUT
        B = Builder()
        ux = uv_column(lambda co, x=x: co.x - x + HALF)
        uy = uv_column(lambda co: co.y - y0)
        apex = (x - HALF if k == 5 else x, y0 + L.PIER)
        SB.prism(B, [(x - HALF, y0), (x + HALF, y0), apex], z0, z1, [ux, uy, uy],
                 patch("blank"), patch("blank"))
        out.append((B, "tmp_column"))
    return out


# ====================================================================== roofs
def ring(B, outer, inner, z, uv):
    for n in range(4):
        m = (n + 1) % 4
        B.face([outer[n] + (z,), outer[m] + (z,), inner[m] + (z,), inner[n] + (z,)], uv)


def rect(x, y):
    return [(-x, -y), (x, -y), (x, y), (-x, y)]


def pier_tops(B):
    """The near tiers' piers, level with the parapet they stand before."""
    for fr in TOWER.values():
        n = int(round(fr.L / BAY))
        for i in range(n + 1):
            a, b = i * BAY - HALF, i * BAY + HALF
            level_face(B, fr, a, b if i < n else i * BAY, -OUT, 0.0, L.Z_TOP, patch("coping"))


def strips(B, name, outer, inner, z):
    """A roof between the rectangles *outer* and *inner*, half sizes, as four
    strips: V across each, the long ones as two lengths of the region
    on the near tiers."""
    (ox, oy), (ix, iy) = outer, inner
    notch = name == "gravel" and B.near

    def edge_pts(axis, sgn, lo, hi, at):
        """The inner edge from *lo* to *hi*, round the piers standing on it."""
        if not notch:
            return []
        fr = TOWER["front" if (axis, sgn) == ("y", -1) else "rear" if axis == "y" else
                   "east" if sgn > 0 else "west"]
        out = []
        for i in range(int(round(fr.L / BAY)) + 1):
            for s, d in ((-HALF, 0.0), (-HALF, -OUT), (HALF, -OUT), (HALF, 0.0)):
                p = fr.P(i * BAY + s, 0.0, d)
                out.append((round(p[0], 6), round(p[1], 6)))
        k = 0 if axis == "y" else 1
        if out[0][k] > out[-1][k]:
            out.reverse()
        return [p for p in out if lo - EPS <= p[k] <= hi + EPS]
    for sgn in (-1, 1):
        # along x, the whole length
        pts = [(-ox, sgn * iy)] + edge_pts("y", sgn, -ox, ox, iy) + [(ox, sgn * iy)]
        poly = SB.dedupe(pts + [(ox, sgn * oy), (-ox, sgn * oy)])
        if B.near:
            half_strip(B, poly, z, lambda half: uv_strip(
                name, lambda co: co.x + (ox if half < 0 else 0.0), lambda co: oy - abs(co.y),
                ox, oy - iy))
        else:
            flat(B, poly, z, uv_strip(name, lambda co: co.x + ox, lambda co: oy - abs(co.y),
                                      2 * ox, oy - iy))
        # along y, between them
        pts = [(sgn * ix, -iy)] + edge_pts("x", sgn, -iy, iy, ix) + [(sgn * ix, iy)]
        if notch:                       # a corner pier takes the strip's corner
            pts = [(sgn * (ix + OUT), -iy)] + [p for p in pts if abs(p[1]) < iy - EPS] \
                + [(sgn * (ix + OUT), iy)]
        poly = SB.dedupe(pts + [(sgn * ox, iy), (sgn * ox, -iy)])
        flat(B, poly, z, uv_strip(name, lambda co: co.y + iy, lambda co: ox - abs(co.x),
                                  ox, max(ox - ix, oy - iy)))


def half_strip(B, poly, z, uv_of):
    """A polygon across x = 0 as its two halves, each with its own UVs."""
    n = len(poly)
    for sgn in (-1, 1):
        half = []
        for i, p in enumerate(poly):
            q = poly[(i + 1) % n]
            if p[0] * sgn > -EPS:
                half.append(p)
            if p[0] * q[0] < -EPS:
                t = p[0] / (p[0] - q[0])
                half.append((0.0, p[1] + t * (q[1] - p[1])))
        flat(B, SB.dedupe(half), z, uv_of(sgn))


def roofs(B, near):
    B.near = near
    cap, up = patch("coping"), patch("upstand")
    # the base's parapet and gravel, round the tower
    outer, inner = rect(BX + OUT, BY + OUT), rect(BX + OUT - RIM, BY + OUT - RIM)
    ring(B, outer, inner, L.Z_BASE, cap)
    walls(B, inner, L.Z_GRAVEL, L.Z_BASE, up)
    strips(B, "gravel", inner[2], (TX, TY), L.Z_GRAVEL)
    # the tower's parapet and felt, round the plant floor
    inner = rect(TX - RIM, TY - RIM)
    ring(B, rect(TX, TY), inner, L.Z_TOP, cap)
    if near:
        pier_tops(B)
    walls(B, inner, L.Z_DECK, L.Z_TOP, up)
    px, py = L.PLANT[0] / 2.0, L.PLANT[1] / 2.0
    strips(B, "felt", inner[2], (px, py), L.Z_DECK)
    for name, fr in frames(px, py).items():
        z0, z1 = L.Z_DECK, L.Z_PLANT
        if name == "front":
            quad(B, fr, 0.0, fr.L, z0, z1, 0.0, region(fr, "plant", 0.0, z0, L.PQ))
        else:
            for k in range(int(round(fr.L / L.PLANT[1]))):
                s = k * L.PLANT[1]
                quad(B, fr, s, s + L.PLANT[1], z0, z1, 0.0, region(fr, "plant_b", s, z0, L.PQ))
    flat(B, rect(px, py), L.Z_PLANT, uv_strip("felt", lambda co: co.x + px, lambda co: co.y + py,
                                              2 * px, 2 * py))


def walls(B, pts, z0, z1, uv):
    for n in range(4):
        a, b = pts[n], pts[(n + 1) % 4]
        B.face([a + (z0,), b + (z0,), b + (z1,), a + (z1,)], uv)


def fittings(level):
    """What stands on the roofs, GAP clear of them."""
    out = []
    a, b, h = UNIT
    x, y, w, rh = L.REGIONS["unit"]
    for cx, cy in UNITS:
        def uv(co, cx=cx):
            return x + (co.x - cx + a) / (2 * a) * w, y + (co.z - L.Z_GRAVEL) / h * rh
        end = patch("unit_top")
        B = SB.box(Builder(), cx - a, cx + a, cy - b, cy + b, L.Z_GRAVEL + GAP, L.Z_GRAVEL + h,
                   [uv, end, uv, end], end, patch("blank"))
        out.append((B, "tmp_unit"))
    if level <= HATCH_LAST:
        a, b, h = HATCH
        for x, y, z in HATCHES:
            out.append((SB.box(Builder(), x - a, x + a, y - b, y + b, z + GAP, z + h, patch("hatch"),
                               patch("hatch"), patch("blank")), "tmp_hatch"))
    r, h = FAN
    for x, y in FANS:
        out.append((SB.prism(Builder(), SB.circle(x, y, r, FAN_SIDES[level]), L.Z_PLANT + GAP,
                             L.Z_PLANT + h, patch("fan"), patch("fan_top"), patch("blank")), "tmp_fan"))
    x, y, a, h = MAST
    m = patch("mast")
    foot = rect(a, a) if level < 3 else [(-a, -a), (a, -a), (0.0, a)]
    out.append((SB.prism(Builder(), [(x + p, y + q) for p, q in foot], L.Z_PLANT + GAP,
                         L.Z_PLANT + h, m, m, patch("blank")), "tmp_mast"))
    return out


# =================================================================== assembly
def build_lod(level):
    near = RECESS[level] > 0.0
    B = Builder()
    for name in SIDES:
        if near:
            tower_near(B, name, level)
        else:
            tower_far(B, name)
        if level < 3:
            base_wall(B, name, level)
    if level == 3:
        base_far(B)
    setback(B, level)
    roofs(B, near)
    EF.conform(B)
    for loop in SB.rim_loops(B, 1):      # one flat closure under the building
        if any(abs(v.co.z) > EPS for v in loop):
            raise ValueError("the shell has a hole over the ground")
        SB.cap(B, loop, patch("blank"))
    loose = fittings(level)
    if not near:
        loose += pier_boxes(level)
    if level == 3:
        loose += column_boxes()
    return split_long(EF.assemble(L.ASSET, level, B, [], loose))


def split_long(ob):
    """Triangulate here each face with corners in one line along an edge,
    where the exporter's own split would leave triangles without area."""
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    for f in [f for f in bm.faces if len(f.verts) > 3 and in_line(f)]:
        uvs = [lp[bm.loops.layers.uv[0]].uv.copy() for lp in f.loops]
        verts, mat = list(f.verts), f.material_index
        tris = triangles([v.co for v in verts], f.normal)
        bm.faces.remove(f)
        for t in tris:
            g = bm.faces.new([verts[i] for i in t])
            g.material_index = mat
            for lp, i in zip(g.loops, t):
                lp[bm.loops.layers.uv[0]].uv = uvs[i]
    bm.normal_update()
    bm.to_mesh(ob.data)
    bm.free()
    return ob


def in_line(f):
    """Whether a corner of *f* lies on the line between its neighbours."""
    c = [v.co for v in f.verts]
    return any((c[i] - c[i - 1]).cross(c[(i + 1) % len(c)] - c[i]).length
               < 1e-4 * (c[i] - c[i - 1]).length * (c[(i + 1) % len(c)] - c[i]).length
               for i in range(len(c)))


def triangles(c, normal):
    """The split of polygon *c* into triangles whose worst height is the
    largest: every one the right way round, so together they are the face."""
    n, best = len(c), {}

    def height(i, j, k):
        a = (c[j] - c[i]).cross(c[k] - c[i]).dot(normal)
        return a / max((c[j] - c[i]).length, (c[k] - c[j]).length, (c[i] - c[k]).length)
    for i in range(n - 1):
        best[i, i + 1] = (1e9, None)
    for d in range(2, n):
        for i in range(n - d):
            best[i, i + d] = max((min(best[i, k][0], best[k, i + d][0], height(i, k, i + d)), k)
                                 for k in range(i + 1, i + d))
    if best[0, n - 1][0] < 1e-3:
        raise ValueError("a face near %s has no clean split" % (tuple(c[0]),))
    out, todo = [], [(0, n - 1)]
    while todo:
        i, j = todo.pop()
        k = best[i, j][1]
        if k is not None:
            out.append((i, k, j))
            todo += [(i, k), (k, j)]
    return out


# ===================================================================== checks
PLOT = 20.0                      # nothing past this from the pivot, in x or z


def check_layout():
    """The constraints that are invisible in the numbers and plain once
    rendered; a list of what is wrong."""
    p = []
    if L.FLOORS[-1] + L.STOREY - L.Z_DECK > EPS or len(L.FLOORS) != 10:
        p.append("the ten storeys do not end at the roof deck")
    if abs(BX - TX - BAY / 2.0) > EPS or abs(BY - TY - BAY / 2.0) > EPS:
        p.append("the tower does not stand half a bay in on every side")
    if BX + OUT > PLOT or BY + OUT + L.CANOPY[0] / 2.0 > PLOT:
        p.append("the plan leaves the %.0f m half plot" % PLOT)
    if L.FLOORS[2] + L.SILL < L.Z_BASE:
        p.append("the base's parapet stands before the tower's first windows")
    if L.LEAF[1] + T > L.TRANSOM or L.TRANSOM > L.Z_SOFFIT:
        p.append("the entrance does not fit under its soffit")
    d = service_rect()
    if d[0] < SERVICE_BAY * BAY + HALF + 0.2 or d[1] > (SERVICE_BAY + 1) * BAY - HALF - 0.2:
        p.append("the service door crowds a pier")
    p += DF.problems(L.FLOOR_SERVICE, "the service door", d, L.SERVICE_D)
    p += DF.problems(L.FLOOR, "a bay of the street front", (0.0, BAY, 0.0, L.Z_SOFFIT), L.SETBACK)
    # what stands on the roofs keeps clear of walls and of one another
    boxes = [(x - UNIT[0], x + UNIT[0], y - UNIT[1], y + UNIT[1], L.Z_GRAVEL) for x, y in UNITS]
    boxes += [(x - HATCH[0], x + HATCH[0], y - HATCH[1], y + HATCH[1], z) for x, y, z in HATCHES]
    for i, b in enumerate(boxes):
        low = b[4] < L.Z_DECK
        ox, oy = (BX, BY) if low else (TX - RIM, TY - RIM)
        ix, iy = (TX + OUT, TY + OUT) if low else (L.PLANT[0] / 2.0, L.PLANT[1] / 2.0)
        if max(-b[0], b[1]) > ox - 0.4 or max(-b[2], b[3]) > oy - 0.4 \
                or overlap(b, (-ix, ix, -iy, iy), 0.4):
            p.append("a roof fitting at (%.1f, %.1f) crowds a wall" % (b[0], b[2]))
        if any(overlap(b, q, 0.5) for q in boxes[i + 1:] if q[4] == b[4]):
            p.append("roof fittings crowd each other at (%.1f, %.1f)" % (b[0], b[2]))
    return p


def build_all():
    return BUILD.build_all(check_layout, build_lod)


# ====================================================================== facts
def facts():
    """The sidecar's per-asset half, in the build frame: gross floor areas
    inside the wall line, the ground storey's without the open set-back; no
    entry for the plant floor."""
    whole, tower = 4.0 * BX * BY, 4.0 * TX * TY
    open_ = (BX - XW) * L.SETBACK + L.SETBACK * (YN - YG)
    F, R = BASE["front"], BASE["rear"]
    d = service_rect()
    return {
        "hero": False, "dwellings": 0,
        "footprint": rect(BX, BY),
        "storeys": [(0.0, whole - open_), (L.FLOORS[1], whole)] + [(z, tower) for z in L.FLOORS[2:]],
        "doors": [
            model_facts.wall_door("entrance", "entrance", (-BX, -BY), (BX, -BY),
                                  (DOOR_BAY + 0.5) * BAY, 0.0, L.LEAF[0], L.LEAF[1], main=True),
            model_facts.wall_door("service", "service", R.xy(0.0), R.xy(R.L), (d[0] + d[1]) / 2.0,
                                  0.0, L.SERVICE_LEAF[0], L.SERVICE_LEAF[1])],
    }


def render_views(out_dir, level=0, res=(1600, 1200)):
    """The working views CLAUDE.md asks for before export, and more at eye
    level; not committed."""
    return SB.render_views(BUILD, out_dir, level, res, figures=((-6.2, -14.0), (-3.0, -10.2),
                                                               (6.0, 12.4)), views=(
        SB.AERIAL, SB.AERIAL_REAR,
        SB.look("eye_front", (34.0, -46.0, 1.7), (0.0, -4.0, 16.0), 22.0),
        SB.look("eye_rear", (-34.0, 44.0, 1.7), (0.0, 4.0, 16.0), 22.0),
        SB.look("entrance", (-1.0, -24.0, 1.7), (-6.4, -9.3, 2.8), 30.0),
        SB.look("corner", (30.0, -23.0, 1.7), (16.0, -9.0, 4.0), 30.0),
        SB.look("facade", (24.0, -30.0, 22.0), (6.0, -7.2, 20.0), 40.0),
        SB.look("service", (6.0, 26.0, 1.7), (4.0, 10.8, 3.0), 30.0),
        SB.look("roof", (30.0, -38.0, 58.0), (0.0, 0.0, 33.0), 40.0)))


if __name__ == "__main__":
    BUILD.main(build_all, facts)
