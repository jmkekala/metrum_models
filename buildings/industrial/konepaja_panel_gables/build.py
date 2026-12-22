# SPDX-License-Identifier: GPL-3.0-or-later

"""Deterministic rebuild of konepaja_panel_gables, all four LOD tiers.

    blender --background source.blend --python build.py

builds, exports, renders preview.png and variants.png, and writes the facts
sidecar; `-- facts` and `-- variants` after it do one thing alone. Regenerate
the textures first (python3 facade_atlas.py export): the UVs index into the
atlas, and the renders read it.

A Finnish machine shop of about 1990-2010: a composite, not any real works.
Build frame: x left to right from the street, y from the front to the rear.

    crane hall   x 11-29, y 0-30, eaves 9.0, its 1:6 gable to the street with
                 the big door, a walk door and the sign; two more big doors
                 in its right wall, strip windows above the pale course
    low nave     x 0-11, y 8-30, eaves 6.0, a gable of its own; its right
                 slope drains into a box gutter along the hall's wall
    office       x 0-11, y 0.5-8, two storeys, white, a flat roof

Construction. The three volumes are closed boxes whose walls are plain tiles,
one a bay and zone of the atlas, cut round their openings; heal() closes the
T-junctions. Those, the roof slabs, the canopy, downpipes, roof ladder,
walkway, ridge vent, roof fans and flue are unioned with Blender's exact
boolean. The wall ladder with its cage, the snow guards and the bollards are
closed solids of their own that touch nothing, appended after the cleanup and
checked for clashes.
"""

import functools
import importlib
import math
import os
import sys

import bmesh
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import facade_atlas as L  # noqa: E402  (layout constants shared with the atlas)
importlib.reload(L)       # an interactive session must not keep a stale layout

ASSET = L.ASSET
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "scripts"))
import asset_build  # noqa: E402
import door_floor as DF  # noqa: E402
import downpipes as DP  # noqa: E402
import model_facts  # noqa: E402
import roof_safety as RS  # noqa: E402
import shell_build as SB  # noqa: E402
from asset_build import to_object, union  # noqa: E402
from shell_build import Frame  # noqa: E402

asset_build.check_toolchain()
BUILD = asset_build.Asset(ASSET, HERE, L.VARIANTS, L.DEFAULT_VARIANT, tint=L.LIT_FACTOR)
Builder = functools.partial(SB.Builder, L.ATLAS)
PPM = L.PPM
EPS = 1e-6


# ================================================================== tiers
def cuts(level):
    """Openings are recessed on the close tiers and painted flush after."""
    return level < 2


# none at LOD3: every pipe stands on a painted column strip or at a corner,
# whose dark line stays
PIPE_MODES = ((8, True), (4, True), (3, False), (0, False))
KIT_MODES = ((1, True), (2, True), (4, False), (None, False))
GUARD_MODES = ((RS.GUARD_V, "box", "prism"), (RS.GUARD_V, "prism", "tetra"),
               (((RS.GUARD_V[0][0], RS.GUARD_V[1][1]),), "prism", None), None)
FAN_SIDES = (12, 8, 6, 6)
FLUE_SIDES = (12, 8, 6, 4)
BOLLARD_SIDES = (8, 5, 3, 0)


# ================================================================ UV helpers
def P(name):
    return SB.uv_patch(L.PATCHES[name])


def uv_reg(name, u_of, v_of):
    """Region *name* at its own density, from metre functions of a point."""
    x, y, _w, _h, p = L.R[name]
    return lambda co: (x + u_of(co) * p, y + v_of(co) * p)


# over 0.0032 of the atlas (3.3 px), under which Blender's dissolve takes two
# UVs for one, and inside the half column strip at a bay's end
MIRROR_IN = 0.07


def uv_bay(fr, reg, s0, ku, z0, u0=0.0, flip=False):
    """A bay's tile: the region's *u0* at *s0*, *ku* region metres a metre of
    wall, *z0* the height its foot stands for; *flip* mirrors the 6 m. A
    mirrored bay stops MIRROR_IN short of either end, still on the column
    strip: with one UV on both sides of the seam the dissolve in tidy() would
    take the two bays for one face and lose the line."""
    def u(co):
        q = u0 + (fr.s_of(co) - s0) * ku
        return L.BAY - MIRROR_IN - q * (1.0 - 2.0 * MIRROR_IN / L.BAY) if flip else q
    return uv_reg(reg, u, lambda co: co.z - z0)


# =================================================================== healing
def heal(B):
    """Close the T-junctions of a shell laid out as plain tiles: every open
    edge is split where another open edge's corner lies on it, and the halves
    are welded. UVs are linear on every face, so the interpolated ones are
    exact."""
    bm = B.bm
    rim = [e for e in bm.edges if len(e.link_faces) == 1]
    pts = {B.key(v.co): v.co.copy() for e in rim for v in e.verts}
    for e in rim:
        a, b = e.verts[0], e.verts[1]
        o, d = a.co.copy(), b.co - a.co
        ll = d.length_squared
        on = []
        for p in pts.values():
            t = (p - o).dot(d) / ll
            if 1e-6 < t < 1 - 1e-6 and (o + d * t - p).length < 1e-5:
                on.append((t, p))
        cur, left = a, e
        for t, p in sorted(on, key=lambda q: q[0]):
            far = left.other_vert(cur)
            fac = (p - cur.co).length / (far.co - cur.co).length
            _ne, nv = bmesh.utils.edge_split(left, cur, fac)
            nv.co = p
            left = next(x for x in nv.link_edges if x.other_vert(nv) is far)
            cur = nv
    bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=1e-5)
    return B


def free_rects(s0, s1, z0, z1, holes):
    """The rectangle less *holes*, as rectangles: columns between the holes'
    sides, neighbours with the same free heights merged."""
    hs = [h for h in holes if h[0] < s1 - EPS and h[1] > s0 + EPS
          and h[2] < z1 - EPS and h[3] > z0 + EPS]
    xs = sorted({s0, s1} | {min(max(v, s0), s1) for h in hs for v in h[:2]})
    cols = []
    for a, b in zip(xs, xs[1:]):
        m, z, free = (a + b) / 2.0, z0, []
        for h in sorted((h for h in hs if h[0] < m < h[1]), key=lambda h: h[2]):
            if h[2] > z + EPS:
                free.append((z, h[2]))
            z = max(z, h[3])
        if z < z1 - EPS:
            free.append((z, z1))
        if cols and cols[-1][2] == free:
            cols[-1] = (cols[-1][0], b, free)
        else:
            cols.append((a, b, free))
    return [(a, b, lo, hi) for a, b, free in cols for lo, hi in free]


# ==================================================================== walls
def under(eave, x0, x1):
    """The underside of a gable roof over walls at x0 and x1, as z(x)."""
    xc, half = (x0 + x1) / 2.0, (x1 - x0) / 2.0
    return lambda x: eave + L.TAN * (half - abs(x - xc))


HALL_Z = under(L.H_EAVE, L.HX0, L.HX1)
NAVE_Z = under(L.N_EAVE, L.NX0, L.NX1)
HXC, NXC = (L.HX0 + L.HX1) / 2.0, (L.NX0 + L.NX1) / 2.0


class Wall:
    """One wall: its plan ends, its tiles (s0, s1, z0, z1, uv function) and
    its openings (kind, s, sill). A gable's tiles that reach z1 = None run up
    to the roof."""

    def __init__(self, name, p0, p1, top, items=()):
        self.name, self.p0, self.p1 = name, p0, p1
        self.fr = Frame(p0, p1)
        self.top = top                  # z(s), the wall's top edge
        self.items = list(items)
        self.tiles = []
        self.tips = []                  # (s0, s1, z0, uv): a gable's top triangles
        self.crest = None               # a gable's: s of its ridge

    def bays(self, stops, lower, upper=None, split=L.Z_BAND1, wins=(), win_reg="up_win"):
        """A tile below *split* and one above it for each bay between *stops*.
        *lower* gives each bay's (region, flip); a bay in *wins* takes its
        strip window's region above the split."""
        fr = self.fr
        for i, (a, b) in enumerate(zip(stops, stops[1:])):
            reg, flip = lower[i]
            ku = 1.0 if b - a in (6.0, 4.0) else L.BAY / (b - a)
            self.tiles.append((a, b, 0.0, split, uv_bay(fr, reg, a, ku, 0.0, flip=flip)))
            if i in wins:
                self.tiles.append((a, b, split, None, uv_bay(fr, win_reg, a, ku, split)))
                zw = L.UPW_Z0 if win_reg == "up_win" else L.NVW_Z0
                self.items.append(("strip", (a + L.WIN_S0 / ku, a + L.WIN_S1 / ku, zw,
                                             zw + L.WIN_H), self.tiles[-1][4]))
            else:
                # the courses from 1.1 m up again above the pale one
                drop = L.Z_BAND if split == L.Z_BAND1 else 0.0
                self.tiles.append((a, b, split, None, uv_bay(fr, reg, a, ku, drop, flip=flip)))
        return self


def outer(kind, s):
    """(opening rect, outer rect with its frame on the wall plane)."""
    w, h = {"big": L.BIG, "side": L.SIDE, "walk": L.WALK, "entry": L.ENT,
            "owin": L.OWIN, "louvre": L.LOUV}[kind]
    r = L.RING * w / L.BIG[0] if kind in ("big", "side") else 0.0
    t = L.RING * h / L.BIG[1] if kind in ("big", "side") else 0.0
    return (s - w / 2.0, s + w / 2.0, 0.0, h), (s - w / 2.0 - r, s + w / 2.0 + r, 0.0, h + t)


def rects(wall, level=0):
    """(kind, hole in the wall, opening, UV function or None) of *wall*'s
    openings at *level*: a flush strip window is part of its tile."""
    out = []
    for it in wall.items:
        if it[0] == "strip":
            if cuts(level):
                out.append(("strip", it[1], it[1], it[2]))
            continue
        kind, s, z = it
        inn, out_r = outer(kind, s)
        inn, out_r = [(a, b, c + z, d + z) for a, b, c, d in (inn, out_r)]
        out.append((kind, out_r, inn, None))
    return out


DEPTH = {"big": L.BIG_D, "side": L.BIG_D, "walk": L.WALK_D, "entry": L.ENT_D,
         "owin": L.OWIN_D, "strip": L.WIN_D, "louvre": 0.0}


def opening(B, fr, kind, hole, r, fn, level):
    """One opening: a big door's frame on the wall plane, then the recess
    behind lined reveals, on its concrete slab where it stands at grade
    (scripts/door_floor.py); flush on the far tiers."""
    if fn is None:
        reg = "big" if kind == "side" else kind
        x, y, w, h, _p = L.R[reg]
        a0, a1, b0, b1 = hole
        fn = lambda co: (x + (fr.s_of(co) - a0) / (a1 - a0) * w,        # noqa: E731
                         y + (co.z - b0) / (b1 - b0) * h)
    d = DEPTH[kind] if cuts(level) else 0.0
    if not d:
        B.face([fr.P(s, z) for s, z in SB.rect_poly(hole)], fn)
        return
    s0, s1, z0, z1 = r
    if hole != r:       # a big door's: fn is its own, a0 .. b1 the frame's outside
        for q in ((a0, s0, z0, z1), (s1, a1, z0, z1), (a0, a1, z1, b1)):
            B.face([fr.P(s, z) for s, z in SB.rect_poly(q)], fn)
    side = P({"strip": "ireveal", "owin": "oreveal", "entry": "oreveal"}.get(kind, "reveal"))
    floor = L.FLOORS.get(kind)
    if floor:
        DF.recess(B, fr, r, 0.0, -d, None, [side] * 4, floor)
        z0 += DF.T
    else:
        SB.recess(B, fr, SB.rect_poly(r), 0.0, -d, None, [P("sill"), side, side, side])
    B.face([fr.P(s, z, -d) for s, z in SB.rect_poly((s0, s1, z0, z1))], fn)


def build_wall(B, wall, level):
    fr = wall.fr
    got = rects(wall, level)
    holes = [h for _k, h, _r, _f in got]
    crest = [wall.crest] if wall.crest is not None else []
    for a, b, z0, fn in wall.tips:
        (c,), zc = crest, wall.top(crest[0])
        se = a if a != c else b                         # the eave's end
        s6 = c + (se - c) * (zc - z0) / (zc - wall.top(se))
        B.face([fr.P(s, z) for s, z in sorted([(s6, z0), (c, z0)]) + [(c, zc)]], fn)
    for a, b, z0, z1, fn in wall.tiles:
        if z1 is not None and crest and wall.top(a if abs(a - crest[0]) > EPS else b) < z1:
            # the course a gable's slope cuts: a rectangle to the eave, then
            # the piece between it, the tip's foot and the ridge line
            c, se = crest[0], a if abs(a - crest[0]) > EPS else b
            ze, zc = wall.top(se), wall.top(c)
            for q in free_rects(a, b, z0, ze, holes):
                B.face([fr.P(s, z) for s, z in SB.rect_poly(q)], fn)
            s6 = c + (se - c) * (zc - z1) / (zc - ze)
            quad = [(se, ze), (c, ze), (c, z1), (s6, z1)]
            B.face([fr.P(s, z) for s, z in (quad if se < c else quad[::-1])], fn)
            continue
        if z1 is not None or not crest:
            hi = z1 if z1 is not None else wall.top(a)
            for q in free_rects(a, b, z0, hi, holes):
                B.face([fr.P(s, z) for s, z in SB.rect_poly(q)], fn)
            continue
        # a gable's top tile: plain rectangles up to its highest opening's
        # head, the rest up to the roof
        heads = [h[3] for h in holes if h[0] < b and h[1] > a and h[2] >= z0 and h[3] > z0]
        if heads:
            for q in free_rects(a, b, z0, max(heads), holes):
                B.face([fr.P(s, z) for s, z in SB.rect_poly(q)], fn)
            z0 = max(heads)
        ss = [b] + [c for c in crest if a + EPS < c < b - EPS] + [a]
        B.face([fr.P(a, z0), fr.P(b, z0)] + [fr.P(s, wall.top(s)) for s in ss], fn)
    for kind, hole, r, fn in got:
        opening(B, fr, kind, hole, r, fn, level)


A, AF, D, DF_ = ("bay_a", False), ("bay_a", True), ("bay_b", False), ("bay_b", True)


def hall_walls(level):
    lid = L.LID
    x0, x1, y0, y1 = L.HX0, L.HX1, L.HY0, L.HY1
    n = y1 - y0
    flat = lambda s: L.H_EAVE + lid                                     # noqa: E731
    # the street gable: 5 + 8 + 5 m, the big door in the middle bay
    g = Wall("hall_front", (x0, y0), (x1, y0), lambda s: HALL_Z(x0 + s) + lid,
             [("big", L.BIG_X - x0, 0.0), ("walk", L.WALK_X - x0, 0.0)])
    g.crest = HXC - x0
    fr, (c0, c1, c2, c3) = g.fr, L.GABLE_COLS
    mid = (c1 + c2) / 2.0
    k5 = L.BAY / 5.0
    for a, b, reg, ku, u0 in ((c0, c1, "bay_a", k5, 0.0), (c1, mid, "bay_b", 1.0, 0.0),
                              (mid, c2, "bay_b", 1.0, 2.0), (c2, c3, "bay_a", k5, 0.0)):
        g.tiles.append((a, b, 0.0, L.Z_BAND1, uv_bay(fr, reg, a, ku, 0.0, u0)))
    for a, b in ((c0, c1), (c2, c3)):
        g.tiles.append((a, b, L.Z_BAND1, None, uv_bay(fr, "bay_a", a, k5, L.Z_BAND)))
    zs, ze = L.SIGN_Z, L.SIGN_Z + L.COURSE
    m0, m1 = mid - L.SIGN_W / 2.0, mid + L.SIGN_W / 2.0
    left = uv_bay(fr, "bay_a", c1, 1.0, L.Z_BAND)
    right = uv_bay(fr, "bay_a", mid, 1.0, L.Z_BAND, 2.0)
    g.tiles += [(c1, mid, L.Z_BAND1, zs, left), (mid, c2, L.Z_BAND1, zs, right),
                (c1, m0, zs, ze, left), (m1, c2, zs, ze, right),
                (m0, m1, zs, ze, uv_reg("sign", lambda co: fr.s_of(co) - m0,
                                        lambda co: co.z - zs)),
                (c1, mid, ze, None, left), (mid, c2, ze, None, right)]
    r = Wall("hall_right", (x1, y0), (x1, y1), flat, [("side", y - y0, 0.0) for y in L.SIDE_Y])
    r.bays([i * L.BAY for i in range(6)], [A, D, AF, DF_, A], wins=range(5))
    b = Wall("hall_rear", (x1, y1), (x0, y1), lambda s: HALL_Z(x1 - s) + lid,
             [("louvre", 3.0, 3.3), ("louvre", 9.0, 3.3)])
    b.crest = x1 - HXC
    b.bays([0.0, 6.0, 12.0, 18.0], [AF, A, AF])
    lf = Wall("hall_left", (x0, y1), (x0, y0), flat)
    lf.bays([i * L.BAY for i in range(6)], [A, AF, A, AF, A], wins=range(3))
    assert abs(n - 30.0) < EPS
    return [g, r, b, lf]


def nave_walls(level):
    lid = L.LID
    x0, x1, y0, y1 = L.NX0, L.NX1, L.NY0, L.NY1
    flat = lambda s: L.N_EAVE + lid                                     # noqa: E731
    f = Wall("nave_front", (x0, y0), (x1, y0), lambda s: NAVE_Z(x0 + s) + lid)
    f.crest = NXC - x0
    # seen over the office's roof alone, so in the wall's colour, not the pale
    # course's, to stand off the white office
    for a, b in ((0.0, 5.5), (5.5, 11.0)):
        f.tiles.append((a, b, 0.0, None, uv_bay(f.fr, "bay_a", a, L.BAY / 5.5, 2.0 * L.COURSE)))
    rt = Wall("nave_right", (x1, y0), (x1, y1), flat)
    rt.tiles.append((0.0, y1 - y0, 0.0, None, P("blank")))
    b = Wall("nave_rear", (x1, y1), (x0, y1), lambda s: NAVE_Z(x1 - s) + lid)
    b.crest = x1 - NXC
    b.bays([0.0, 5.5, 11.0], [A, AF], split=L.NVW_FOOT, wins=(0, 1), win_reg="nav_win")
    # its region ends with the pale course; the tip above is in the wall's colour
    for lo, hi in ((0.0, 5.5), (5.5, 11.0)):
        k = next(j for j, t in enumerate(b.tiles) if t[0] == lo and t[3] is None)
        b.tiles[k] = b.tiles[k][:3] + (L.Z_BAND1,) + b.tiles[k][4:]
        b.tips.append((lo, hi, L.Z_BAND1, uv_bay(b.fr, "bay_a", lo, L.BAY / 5.5, L.Z_BAND)))
    lf = Wall("nave_left", (x0, y1), (x0, y0), flat)
    lf.bays([0.0, 6.0, 12.0, 18.0], [A, AF, A], split=L.NVW_FOOT, wins=range(3), win_reg="nav_win")
    lf.tiles.append((18.0, y1 - y0, 0.0, None, uv_bay(lf.fr, "bay_a", 18.0, 1.0, 0.0)))
    return [f, rt, b, lf]


def office_walls(level):
    x0, x1, y0, y1 = L.OX0, L.OX1, L.OY0, L.OY1
    top = lambda s: L.O_TOP                                             # noqa: E731
    out = []
    for name, p0, p1 in (("office_front", (x0, y0), (x1, y0)), ("office_right", (x1, y0), (x1, y1)),
                         ("office_rear", (x1, y1), (x0, y1)), ("office_left", (x0, y1), (x0, y0))):
        w = Wall(name, p0, p1, top)
        fr, ln = w.fr, w.fr.L
        if name in ("office_right", "office_rear"):
            w.tiles.append((0.0, ln, 0.0, None, P("blank")))
        elif level == 3:
            x, y, rw, rh, _p = L.R[L.FAR[name][0]]
            w.tiles.append((0.0, ln, 0.0, None, lambda co, fr=fr, ln=ln, x=x, y=y, rw=rw, rh=rh: (
                x + fr.s_of(co) / ln * rw, y + co.z / L.O_TOP * rh)))
        else:
            w.items = [tuple(i) for i in L.office_items(name)]
            for a, b in ((0.0, 5.5), (5.5, ln)):
                w.tiles.append((a, b, 0.0, L.O_PLINTH, lambda co, fr=fr: (
                    fr.s_of(co) * PPM, L.PLN_Y0 + co.z * PPM)))
                for lo, hi, foot in ((L.O_PLINTH, L.STOREY, 0.0), (L.STOREY, L.O_TOP, L.STOREY)):
                    w.tiles.append((a, b, lo, hi, uv_reg(
                        "off", lambda co, fr=fr, a=a: fr.s_of(co) - a,
                        lambda co, foot=foot: co.z - foot)))
        out.append(w)
    return out


def gabled_body(walls, level, xc, zr):
    """A gabled volume's walls closed with a floor and a lid in its slab."""
    B = Builder()
    for w in walls:
        build_wall(B, w, level)
    (x0, y0), (x1, y1) = walls[0].p0, walls[1].p1
    ze = walls[0].top(0.0)
    zc = zr + L.LID
    B.face([(x0, y1, 0), (x1, y1, 0), (x1, y0, 0), (x0, y0, 0)], P("blank"))
    B.face([(x0, y0, ze), (xc, y0, zc), (xc, y1, zc), (x0, y1, ze)], P("blank"))
    B.face([(xc, y0, zc), (x1, y0, ze), (x1, y1, ze), (xc, y1, zc)], P("blank"))
    return heal(B)


def uv_felt(co):
    x, y, _w, _h, p = L.R["felt"]
    return (x + (co.x - L.OX0) * p, y + (co.y - L.OY0) * p)


def office_body(level):
    """The office: its deck sunk behind a coped parapet on the two free
    sides, the walls of the hall and the nave on the others."""
    B = Builder()
    for w in office_walls(level):
        build_wall(B, w, level)
    x0, x1, y0, y1, zt = L.OX0, L.OX1, L.OY0, L.OY1, L.O_TOP
    ring = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    B.face([(x, y, 0.0) for x, y in reversed(ring)], P("blank"))
    t = L.O_PARAPET
    zd, cope, up = L.O_DECK, P("cope"), P("upstand")
    a, b, c, d = (x0 + t, y0 + t), (x1, y0 + t), (x1, y1), (x0 + t, y1)
    B.face([(x0, y0, zt), (x1, y0, zt), b + (zt,), a + (zt,)], cope)
    B.face([(x0, y0, zt), a + (zt,), d + (zt,), (x0, y1, zt)], cope)
    B.face([a + (zt,), b + (zt,), b + (zd,), a + (zd,)], up)
    B.face([d + (zt,), a + (zt,), a + (zd,), d + (zd,)], up)
    B.face([q + (zd,) for q in (a, b, c, d)], uv_felt)
    # the walls it leans on stop at its deck
    bad = [f for f in B.bm.faces if all(abs(v.co.x - x1) < EPS for v in f.verts)
           or all(abs(v.co.y - y1) < EPS for v in f.verts)]
    bmesh.ops.delete(B.bm, geom=bad, context='FACES')
    B.cache = {B.key(v.co): v for v in B.bm.verts}
    blank = P("blank")
    B.face([(x1, y0, 0), (x1, y1, 0), (x1, y1, zd), b + (zd,), b + (zt,), (x1, y0, zt)], blank)
    B.face([(x1, y1, 0), (x0, y1, 0), (x0, y1, zt), d + (zt,), d + (zd,), (x1, y1, zd)], blank)
    return heal(B)


# ==================================================================== roofs
def slab(sec, fns, y0, y1, end):
    """A roof slab: the section *sec* of (x, z), clockwise seen from the
    street, extruded from y0 to y1; a UV function per edge."""
    B = Builder()
    m = len(sec)
    for k in range(m):
        (xa, za), (xb, zb) = sec[k], sec[(k + 1) % m]
        B.face([(xa, y0, za), (xa, y1, za), (xb, y1, zb), (xb, y0, zb)], fns[k])
    B.face([(x, y0, z) for x, z in reversed(sec)], end)
    B.face([(x, y1, z) for x, z in sec], end)
    return B


def uv_roof(xc, half):
    """V from the eave to the ridge, a plan metre alike on both roofs."""
    k = L.ROOF_ROWS / L.ROOF_RUN
    return lambda co: (co.y * PPM, L.ROOF_Y0 + L.ROOF_ROWS - abs(co.x - xc) * k)


def uv_eave(z0):
    return lambda co: (co.y * PPM, L.EAVE_Y0 + (co.z - z0) * PPM)


def hall_roof():
    T, o = L.ROOF_T, L.EAVE_OV
    xa, xb = L.HX0 - o, L.HX1 + o
    ze, zr = HALL_Z(xa), HALL_Z(HXC)
    sec = [(xa, ze), (xa, ze + T), (HXC, zr + T), (xb, ze + T), (xb, ze), (HXC, zr)]
    roof, eave = uv_roof(HXC, 9.0), uv_eave(ze)
    return slab(sec, [eave, roof, roof, eave, P("soffit"), P("soffit")],
                L.HY0 - L.RAKE, L.HY1 + L.RAKE, P("trim"))


def nave_roof(level):
    """The nave's slab: a free eave on the left; on the right the slope ends
    over a box gutter between it and the hall's wall, which falls to the rear
    and is stopped there over its downpipe."""
    T, xa = L.ROOF_T, L.NX0 - L.EAVE_OV
    ze, zr, xg = NAVE_Z(xa), NAVE_Z(NXC), L.GUT_X
    roof, gut = uv_roof(NXC, 5.5), P("gutter")
    y0, y1 = L.NY0 - L.NAVE_RAKE, L.NY1 + L.RAKE
    sec = [(xa, ze), (xa, ze + T), (NXC, zr + T), (xg, NAVE_Z(xg) + T), (xg, L.GUT_Z),
           (L.NX1, L.GUT_Z), (L.NX1, NAVE_Z(L.NX1)), (NXC, zr)]
    fns = [uv_eave(ze), roof, roof, gut, gut, gut, P("soffit"), P("soffit")]
    out = [slab(sec, fns, y0, y1, P("trim"))]
    trim = P("trim")
    if level < 3:
        out.append(box(xg - 0.05, L.NX1, y1 - 0.06, y1, L.GUT_Z - 0.03, NAVE_Z(xg) + T - 0.05,
                       trim))
    return out


def box(x0, x1, y0, y1, z0, z1, side, top=None, bottom=None):
    return SB.box(Builder(), x0, x1, y0, y1, z0, z1, side, top or side, bottom or side)


# =============================================================== roof plant
VENT_Y, VENT_HALF, VENT_Z = (6.0, 24.0), 0.55, 11.30
FANS = ((18.0, 21.5), (18.0, 15.5))             # plan centres
FAN_R, FAN_Z = 0.62, (0.42, 0.95)               # radius; the cowl over its foot
FLUE_X, FLUE_Y, FLUE_R, FLUE_TOP = 18.0, 26.6, 0.21, 12.0


def ridge_vent(level):
    """The long ridge vent: slatted sides under a low pitched cap."""
    x0, x1, (y0, y1) = HXC - VENT_HALF, HXC + VENT_HALF, VENT_Y
    zb, zt = HALL_Z(x0) + L.ROOF_T - 0.12, VENT_Z
    x, y, w, h, _p = L.R["rvent"]
    side = lambda co: (x + w * (co.y - y0) / (y1 - y0), y + h * (co.z - zb) / (zt - zb))  # noqa
    end, cap = P("strip"), P("vent_cap")
    o, rise = (0.14, 0.17) if level < 2 else (0.0, 0.17)
    B = Builder()
    body = [(x0, zb), (x0, zt), (x1, zt), (x1, zb)]
    if o:
        B = slab(body, [side, end, side, end], y0, y1, end)
        hat = [(x0 - o, zt - 0.02), (x0 - o, zt + 0.04), (HXC, zt + rise + 0.04),
               (x1 + o, zt + 0.04), (x1 + o, zt - 0.02)]
        return [B, slab(hat, [cap] * 5, y0 - o, y1 + o, cap)]
    body = [(x0, zb), (x0, zt), (HXC, zt + rise), (x1, zt), (x1, zb)]
    return [slab(body, [side, cap, cap, side, end], y0, y1, end)]


def round_prism(cx, cy, r, n, z0, z1, side, top, bottom, phase=0.5):
    return SB.prism(Builder(), SB.circle(cx, cy, r / math.cos(math.pi / n), n, phase), z0, z1, side,
                    top, bottom)


def roof_fans(level):
    out, n = [], FAN_SIDES[level]
    x, y, w, h, _p = L.R["fan_t"]
    for cx, cy in FANS:
        foot = HALL_Z(cx - 0.4) + L.ROOF_T
        zc = HALL_Z(cx) + L.ROOF_T
        side = uv_reg("fan_s", lambda co: 0.3, lambda co, zc=zc: co.z - zc - FAN_Z[0])
        disc = lambda co, cx=cx, cy=cy: (                               # noqa: E731
            x + w / 2 + (co.x - cx) / 1.4 * w, y + h / 2 + (co.y - cy) / 1.4 * h)
        if level < 3:
            out.append(box(cx - 0.4, cx + 0.4, cy - 0.4, cy + 0.4, foot - 0.1,
                           zc + FAN_Z[0] + 0.05, P("vent_cap")))
        out.append(round_prism(cx, cy, FAN_R, n, zc + FAN_Z[0] if level < 3 else foot - 0.1,
                               zc + FAN_Z[1], side, disc, P("soffit")))
    return out


def flue(level):
    """The slim steel flue: open at the top round a sooted metre."""
    n, B = FLUE_SIDES[level], Builder()
    z0, zt, zf = HALL_Z(FLUE_X) + 0.12, FLUE_TOP, FLUE_TOP - 1.0
    skin, rim, soot = P("flue"), P("rim"), P("soot")

    def ring(r, z):
        return [(x, y, z) for x, y in SB.circle(FLUE_X, FLUE_Y, r / math.cos(math.pi / n), n)]

    def lift(a, b, fn, smooth=False):
        for i in range(n):
            j = (i + 1) % n
            B.face([a[i], a[j], b[j], b[i]], fn, smooth=smooth)
    lo, hi = ring(FLUE_R, z0), ring(FLUE_R, zt)
    lift(lo, hi, skin)
    i1, i0 = ring(FLUE_R - 0.05, zt), ring(FLUE_R - 0.05, zf)
    lift(hi, i1, rim)
    lift(i1, i0, soot)
    B.face(i0, soot)
    B.face(list(reversed(lo)), P("blank"))
    out = [B]
    if level < 2:       # the storm collar at its foot
        zc = HALL_Z(FLUE_X) + L.ROOF_T
        out.append(round_prism(FLUE_X, FLUE_Y, FLUE_R + 0.12, n, zc - 0.1, zc + 0.22,
                               P("trim"), P("trim"), P("blank")))
    return out


# ================================================================ downpipes
def spec(name):
    return next(w for w in WALLS if w.name == name)


WALLS = hall_walls(0) + nave_walls(0) + office_walls(0)
# the hall's right eave between the doors and at the corners; the nave's left
EAVE_PIPES = [("hall_right", s, L.H_EAVE) for s in (0.35, 12.0, 18.0, 29.65)] + \
             [("nave_left", s, L.N_EAVE) for s in (0.35, 12.0, 21.6)]
# the hall's left gutter, down onto the box gutter
STUB_S = (6.0, 18.0)
GUT_PIPE_S = 0.30                   # the box gutter's own, on the nave's rear


def pipes(level):
    sides, bent = PIPE_MODES[level]
    if not sides:
        return []
    out = []
    for name, s, z in EAVE_PIPES:
        w = spec(name)
        out.append(DP.solid(DP.eave_pipe(w.p0, w.p1, s, z, L.TAN, L.EAVE_OV), sides, bent,
                            L.PIPE_STRIP, L.ATLAS))
    w = spec("nave_rear")
    z = NAVE_Z(L.NX1 - GUT_PIPE_S)
    out.append(DP.solid(DP.eave_pipe(w.p0, w.p1, GUT_PIPE_S, z, 0.0, L.RAKE), sides, bent,
                        L.PIPE_STRIP, L.ATLAS))
    w = spec("hall_left")
    for s in STUB_S:
        S = DP.solid(DP.eave_pipe(w.p0, w.p1, s, L.H_EAVE - L.GUT_Z, L.TAN, L.EAVE_OV), sides, bent,
                     L.PIPE_STRIP, L.ATLAS)
        for v in S.bm.verts:
            v.co.z += L.GUT_Z
        out.append(S)
    return out


# ============================================================== roof safety
# At the back: the caged wall ladder on the hall's rear gable, next to its
# corner over the nave, passing outside the rake; the roof ladder just inside
# that rake up the slope away from the truck yard; the walkway from its top
# past the flue to the roof fans, below the ridge vent.
PAINT = RS.Paint(L.ATLAS, strip=L.PIPE_STRIP)
EDGE = HALL_Z(L.HX0 - L.EAVE_OV) + L.ROOF_T
EAVE_L = RS.Eave((L.HX0, L.HY1), (L.HX0, L.HY0), L.H_EAVE, L.EAVE_OV, EDGE, L.TAN)
EAVE_R = RS.Eave((L.HX1, L.HY0), (L.HX1, L.HY1), L.H_EAVE, L.EAVE_OV, EDGE, L.TAN)
LAD_X = 11.95
WALL_LADDER = RS.WallLadder(
    RS.Eave((L.HX1, L.HY1), (L.HX0, L.HY1), HALL_Z(LAD_X - 0.25), L.RAKE,
            HALL_Z(LAD_X + 0.25) + L.ROOF_T, 0.0), L.HX1 - LAD_X, lean=True)
CAGE = RS.Cage(WALL_LADDER)
ROOF_LADDER = RS.RoofLadder(EAVE_L, 0.35, HALL_Z(16.6) + L.ROOF_T)
WALKWAY = RS.Walkway(EAVE_L, 0.75, L.HY1 - FANS[1][1] + 0.6, ROOF_LADDER.top_out())
# over the two doors under the right eave
GUARDS = [(EAVE_R, y - L.HY0 - 3.0, y - L.HY0 + 3.0) for y in L.SIDE_Y]


# ================================================================= assembly
CANOPY = (L.ENT_X - 1.6, L.ENT_X + 1.6, L.OY0 - 1.2, L.OY0, 2.62, 2.82)
BOLLARD_R, BOLLARD_H = 0.08, 0.95


def bollards(level):
    """A pair of posts guarding each big door's frame, standing free."""
    n = BOLLARD_SIDES[level]
    if not n:
        return []
    spots = [(L.BIG_X + o * (L.BIG[0] / 2 + L.RING), L.HY0 - 0.34) for o in (-1, 1)]
    for y in L.SIDE_Y:
        spots += [(L.HX1 + 0.31, y + o * (L.SIDE[0] / 2 + 0.22)) for o in (-1, 1)]
    return [(round_prism(x, y, BOLLARD_R, n, 0.0, BOLLARD_H, P("bollard"), P("bollard"),
                         P("bollard")), "tmp_bollard") for x, y in spots]


def solids(level):
    """Every solid that goes through the union, the hall first."""
    out = [gabled_body(hall_walls(level), level, HXC, HALL_Z(HXC)),
           gabled_body(nave_walls(level), level, NXC, NAVE_Z(NXC)),
           office_body(level), hall_roof()]
    out += nave_roof(level)
    x0, x1, y0, y1, z0, z1 = CANOPY
    out.append(box(x0, x1, y0, y1, z0, z1, P("canopy"), P("cope"), P("soffit")))
    out += ridge_vent(level) + roof_fans(level) + flue(level) + pipes(level)
    out += [M for M, _n in RS.solids([ROOF_LADDER, WALKWAY], level, PAINT, modes=KIT_MODES)]
    return out


def tidy(obj, level):
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=1e-4)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    # coplanar leftovers of the wall tiles and the boolean, keeping UV seams
    # and every real edge
    bmesh.ops.dissolve_limit(bm, angle_limit=0.001, verts=bm.verts[:], edges=bm.edges[:],
                             delimit={'UV', 'MATERIAL'})
    bmesh.ops.triangulate(bm, faces=bm.faces[:], quad_method='BEAUTY', ngon_method='BEAUTY')
    flat = [f for f in bm.faces if f.calc_area() < 1e-8]
    if flat:
        bmesh.ops.dissolve_degenerate(bm, dist=1e-5, edges=bm.edges[:])
        bmesh.ops.triangulate(bm, faces=bm.faces[:], quad_method='BEAUTY', ngon_method='BEAUTY')
        flat = [f for f in bm.faces if f.calc_area() < 1e-8]
    if flat:
        raise ValueError("LOD%d keeps %d zero-area triangles, e.g. at %s"
                         % (level, len(flat), tuple(flat[0].calc_center_median())))
    for f in bm.faces:
        f.smooth = False
    bm.to_mesh(obj.data)
    bm.free()


def build_lod(level):
    objs = []
    for i, B in enumerate(solids(level)):
        bmesh.ops.recalc_face_normals(B.bm, faces=B.bm.faces[:])
        objs.append(to_object(B, "tmp_%d" % i))
    obj = union(objs[0], objs[1:], snap=asset_build.SNAP)
    obj.name = "{}_LOD{}".format(ASSET, level)
    obj.data.name = obj.name + "_mesh"
    tidy(obj, level)
    lean = bollards(level) + RS.snow_guards(GUARDS, GUARD_MODES[level], PAINT)
    for B, _ in lean:
        bmesh.ops.recalc_face_normals(B.bm, faces=B.bm.faces[:])
    kit = RS.solids([WALL_LADDER, CAGE], level, PAINT, extents=True, modes=KIT_MODES)
    RS.append(obj, lean + kit, check=True)
    return obj


# =================================================================== checks
def check_layout():
    """What has to agree before any geometry is worth looking at."""
    bad = []
    for w in WALLS:
        got = rects(w)
        for k, h, r, _f in got:
            if h[0] < 0.25 or h[1] > w.fr.L - 0.25:
                bad.append("%s: %s within 0.25 m of the wall's end" % (w.name, k))
            if k in L.FLOORS:
                bad += DF.problems(L.FLOORS[k], "%s's %s" % (w.name, k), r, DEPTH[k])
        for i, a in enumerate(got):
            for b in got[i + 1:]:
                if SB.overlap(a[1], b[1], 0.25):
                    bad.append("%s: %s and %s within 0.25 m" % (w.name, a[0], b[0]))
        for name, s, z in EAVE_PIPES:
            if name == w.name:
                bad += DP.problems(DP.eave_pipe(w.p0, w.p1, s, z, L.TAN, L.EAVE_OV),
                                   "%s's pipe at %.2f" % (name, s),
                                   [(k, h[0], h[1]) for k, h, _r, _f in got])
    # the box gutter's pipe hangs between the hall and the first window; the
    # nave's rear wall runs on into the hall's there, so it is no corner
    if GUT_PIPE_S + 0.2 > min(h[0] for _k, h, _r, _f in rects(spec("nave_rear"))):
        bad.append("the box gutter's pipe crosses a window")
    for s in STUB_S:
        w = spec("hall_left")
        bad += DP.problems(DP.eave_pipe(w.p0, w.p1, s, L.H_EAVE, L.TAN, L.EAVE_OV), "a gutter pipe",
                           [(k, h[0], h[1]) for k, h, _r, _f in rects(w)])
    louvres = [("louvre", h[0], h[1]) for _k, h, _r, _f in rects(spec("hall_rear"))]
    bad += RS.problems(WALL_LADDER, "the wall ladder", louvres)
    bad += RS.problems(CAGE, "the wall ladder's cage", louvres)
    # the kit reaches each serviced item, clear of the vent and the fans
    x_hi = L.HX0 - WALKWAY.out_hi
    for cx, cy in FANS + ((FLUE_X, FLUE_Y),):
        r = FAN_R if (cx, cy) in FANS else FLUE_R + 0.12
        if not 0.05 < cx - r - x_hi < 0.8:
            bad.append("the walkway passes %.2f m from the plant at y %.1f" % (cx - r - x_hi, cy))
        if cx + r > HXC - VENT_HALF - 0.2 and VENT_Y[0] < cy < VENT_Y[1]:
            bad.append("the plant at y %.1f crowds the ridge vent" % cy)
    if FLUE_TOP - 1.0 < HALL_Z(FLUE_X + FLUE_R) + L.ROOF_T + 0.05:
        bad.append("the flue's floor is under the roof")
    if NAVE_Z(L.GUT_X) + L.ROOF_T > L.UPW_Z0 - 0.2:
        bad.append("the box gutter reaches the hall's windows")
    if abs(CANOPY[4] - L.ENT[1]) > 0.25:
        bad.append("the canopy is not over the entrance")
    return bad


def build_all():
    """Build every tier; the tier bookkeeping is asset_build's."""
    return BUILD.build_all(check_layout, build_lod)


# ==================================================================== facts
def facts():
    """The geometry facts sidecar's per-asset half, in the build frame.

    The footprint is the outer wall outline of the three joined volumes. The
    ground storey is the hall, the nave and the office's ground floor inside
    0.2 m walls; the upper one the office's."""
    def door(door_id, kind, wall_name, item, s, leaf, main=False):
        w = spec(wall_name)
        assert any(k == item and h[0] < s < h[1] for k, h, _r, _f in rects(w))
        return model_facts.wall_door(door_id, kind, w.p0, w.p1, s, 0.0, leaf[0], leaf[1], main)
    t = 0.4
    office = (L.OX1 - L.OX0 - t) * (L.OY1 - L.OY0 - t)
    ground = office + (L.HX1 - L.HX0 - t) * (L.HY1 - L.HY0 - t) \
        + (L.NX1 - L.NX0 - t) * (L.NY1 - L.NY0 - t)
    leaf_s = L.ENT_X - L.OX0 - L.ENT[0] / 2.0 + 4.5 / PPM + L.ENT_LEAF[0] / 2.0
    return {
        "hero": False,
        "dwellings": 0,
        "footprint": [(L.OX0, L.OY0), (L.HX0, L.OY0), (L.HX0, L.HY0), (L.HX1, L.HY0),
                      (L.HX1, L.HY1), (L.NX0, L.NY1)],
        "storeys": [(0.0, ground), (L.STOREY, office)],
        "doors": [door("office", "entrance", "office_front", "entry", leaf_s, L.ENT_LEAF, True),
                  door("hall_street", "vehicle", "hall_front", "big", L.BIG_X - L.HX0, L.BIG),
                  door("hall_walk", "service", "hall_front", "walk", L.WALK_X - L.HX0,
                       L.WALK_LEAF),
                  door("hall_side_front", "vehicle", "hall_right", "side", L.SIDE_Y[0], L.SIDE),
                  door("hall_side_rear", "vehicle", "hall_right", "side", L.SIDE_Y[1], L.SIDE)],
        "passages": [],
    }


if __name__ == "__main__":
    BUILD.main(build_all, facts)
