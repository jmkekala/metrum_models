# SPDX-License-Identifier: GPL-3.0-or-later

"""Deterministic rebuild of turvevoimala_vastaanottohalli, all four LOD tiers.

    blender --background source.blend --python build.py

builds, exports, renders preview.png and variants.png, and writes the facts
sidecar; `-- facts` and `-- variants` after it do one thing alone. Bake the
textures first (python3 facade_atlas.py export): the UVs index into the
atlas, and the renders read it.

The fuel reception hall of a peat-fired power plant, of the 1980s to 2010s: a
long flat-roofed hall in ribbed sheet over a concrete foot, open at both ends
for one lane, on which a truck and its trailer drive straight through from
the right end to the left and tip sideways into a pocket beside it. Build
frame: x along the front from its left end, y back from the front plane, z up
(facade_atlas.py); asset_build moves the pivot to the plan's centre.

Construction. The hall is one closed shell of genus one, the lane a tunnel
through it: outer walls, coping, sunk roof deck, and inside them the hall's
own walls, ceiling and the floors beside the lane. The lane has no floor; the
ground is its. Everything else is closed solids of their own, GAP apart
(mill_build). lane_faults() refuses, on every tier, a triangle that enters
the lane's clear section anywhere between the ends of the plan. The two door
drums set the plan's left and right sides, the front lamps and the ladder's
cage its front and rear, on every tier.
"""

import functools
import importlib
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import facade_atlas as L  # noqa: E402  (layout constants shared with the atlas)
importlib.reload(L)       # an interactive session must not keep a stale layout

sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "scripts"))
import asset_build  # noqa: E402
import door_floor as DF  # noqa: E402
import mill_build as MB  # noqa: E402
import model_facts  # noqa: E402
import roof_safety as RS  # noqa: E402
import shell_build as SB  # noqa: E402
from mill_build import GAP, Item, true_r  # noqa: E402
from shell_build import Frame  # noqa: E402

asset_build.check_toolchain()
BUILD = asset_build.Asset(L.ASSET, HERE, L.VARIANTS, L.DEFAULT_VARIANT, tint=L.LIT_FACTOR)
K = MB.Kit(L.ATLAS, L.R, L.PATCHES)
# a wall frame 39 m long is good to about 6e-6 m: corners meet on a 0.1 mm grid
K.builder = functools.partial(SB.Builder, L.ATLAS, digits=4)
P = K.P

XE, YE, X0, X1, Y0, Y1, XM = L.XE, L.YE, L.X0, L.X1, L.Y0, L.Y1, L.XM
LC, HW, LH = L.LANE, L.LANE_W / 2.0, L.LANE_H
IX0, IX1, IY0, IY1 = X0 + L.WALL_T, X1 - L.WALL_T, Y0 + L.WALL_T, Y1 - L.WALL_T
ZF, ZC, ZL, ZW, ZT = L.Z_FLOOR, L.Z_CEIL, L.Z_LAP, L.Z_WALL, L.Z_TOP
SIDE = HW + 0.10                                # the inside floors' edges, from the lane's centre line
COP, PAR = 0.05, 0.30                           # the coping's overhang; the parapet's inner face
Z_DECK = 8.50
FRAMES = [XM + L.PITCH * i for i in (-2, -1, 0, 1, 2)]


# ================================================================= the shell
class Opening(Item):
    """An Item whose reveal, where it stands on the ground, takes the strip of
    its picture's casing beside it, so that the peat runs on round the jamb."""

    def add(self, k, S, B, fr, cut):
        if not (cut and self.foot):
            return super().add(k, S, B, fr, cut)
        a0, a1, b0, b1 = self.hole
        s0, s1, _z0, z1 = self.rect
        fn = k.region(fr, self.name, a0, b0)
        x, y, _w, _h, p = L.R[self.name]
        S.add(fr.P, [(a0, b0)] + DF.notch(self.rect) + [(a1, b0), (a1, b1), (a0, b1)], fn)

        def jamb(co):
            return x + 0.5 * (s0 - a0) * p, y + co[2] * p
        DF.recess(B, fr, self.rect, 0.0, -self.depth, None, [jamb, jamb, k.P("reveal"), jamb], self.floor)
        B.face([fr.P(s, z, -self.depth) for s, z in SB.rect_poly((s0, s1, DF.T, z1))], fn)


WALLS = {n: Frame(*w[:2]) for n, w in L.WALLS.items()}
ITEMS = {n: [Opening(i[0], WALLS[n].s_at(i[1]), i[2], L.SIZES[i[0]], L.DEPTH[i[0]], L.CASE, i[0] in L.DOORS,
                     L.FLOORS.get(i[0])) for i in w[3]] for n, w in L.WALLS.items()}


def cut(level, i):
    """Whether opening *i* stands back from its wall: all but on the last
    tier; the reveals' shadow still tells at LOD2's distances."""
    return level < 3


def lo_uv(fr, off):
    return lambda co: ((fr.s_of(co) + off) * L.PPM, L.LO_Y0 + co[2] * L.PPM)


def hi_uv(fr, off):
    return lambda co: ((fr.s_of(co) + off) * L.PPM, L.hi_v(co[2]))


def far_uv(fr):
    return lambda co: (fr.s_of(co) * L.FAR_U, L.far_v(co[2]))


def strip_uv(at, hi):
    """A flashing as the bands' cover strip: *at*(co), the metres from its middle."""
    return lambda co: (512.0 + at(co) * L.PPM, L.hi_v(co[2]) if hi else L.LO_Y0 + co[2] * L.PPM)


def shell(level):
    """The hall, outside and inside, as one solid."""
    S, B, c = MB.Shell(), K.builder(), L.STRIP_W
    for name, fr in WALLS.items():
        off, ln, items = L.WALLS[name][2], fr.L, ITEMS[name]
        for i in items:
            if level < 3 or i.name != "win":
                i.add(K, S, B, fr, cut(level, i))
        for a, b in ((0.0, c), (ln - c, ln)):   # the corner flashings
            for z0, z1, hi in ((0.0, ZL, False), (ZL, ZW, True)):
                S.rect(fr.P, a, b, z0, z1, strip_uv(lambda co, m=(a + b) / 2: fr.s_of(co) - m, hi))
        lo = [i for i in items if i.z < ZL]
        hi = [SB.rect_poly(i.hole) for i in items if i.z >= ZL]
        holes = [SB.rect_poly(i.hole) for i in lo if not i.foot]
        if name in ("front", "rear") and level == 3:
            hi = []                             # its windows are in the band's far picture
        if name in ("front", "rear"):
            line = [(c, 0.0)]
            for i in sorted((i for i in lo if i.foot), key=lambda i: i.s):
                a0, a1, _b0, b1 = i.hole
                line += [(a0, 0.0), (a0, b1), (a1, b1), (a1, 0.0)]
            S.add(fr.P, line + [(ln - c, 0.0), (ln - c, ZL), (c, ZL)], lo_uv(fr, off), holes)
            S.rect(fr.P, c, ln - c, ZL, ZW, hi_uv(fr, off) if level < 3 else far_uv(fr), hi)
            continue
        m, (w, v0, v1) = fr.s_at(LC), L.OVER    # an end: the opening, and the dusty wall over it
        S.rect(fr.P, c, m - HW, 0.0, ZL, lo_uv(fr, off))
        S.rect(fr.P, m + HW, ln - c, 0.0, ZL, lo_uv(fr, off))
        x, y, _w, _h, p = L.R["over"]
        S.rect(fr.P, m - w, m + w, v0, v1, lambda co, m=m, fr=fr: (
            x + (fr.s_of(co) - m + w) * p, y + (co[2] - v0) * L.HI_P))
        S.add(fr.P, [(c, ZL), (m - HW, ZL), (m - HW, LH), (m - w, LH), (m - w, v1), (m + w, v1), (m + w, LH), (m + HW, LH),
                     (m + HW, ZL), (ln - c, ZL), (ln - c, ZW), (c, ZW)], hi_uv(fr, off), hi)
        x0, x1 = (IX1, X1) if name == "right" else (X0, IX0)
        for q in (LC - HW, LC + HW):            # the opening's jambs and head
            for z0, z1, up in ((0.0, ZL, False), (ZL, LH, True)):
                S.rect(lambda u, z, q=q: (u, q, z), x0, x1, z0, z1, strip_uv(lambda co: 0.0, up))
        S.rect(lambda u, v: (u, v, LH), x0, x1, LC - HW, LC + HW, P("soffit"))
    roof(S, level)
    inside(S)
    S.build(B)
    for loop in SB.rim_loops(B, 2):             # in triangles: as one face the exporter folds it at the floors' edges
        SB.cap(B, loop, P("conc"), triangulate=True)
    return B


def roof(S, level):
    """The coping, folded over the parapet, and the deck sunk behind it."""
    def ring(e, z):
        return [(X0 - e, Y0 - e, z), (X1 + e, Y0 - e, z), (X1 + e, Y1 + e, z), (X0 - e, Y1 + e, z)]
    wall, out, top, inn, deck = ring(0, ZW), ring(COP, ZW), ring(COP, ZT), ring(-PAR, ZT), ring(-PAR, Z_DECK)
    for lo, hi, fn in ((wall, out, "soffit"), (out, top, "edge"), (top, inn, "edge"), (inn, deck, "reveal")):
        for i in range(4):
            j = (i + 1) % 4
            q = [lo[i], lo[j], hi[j], hi[i]]
            o, u, v = q[0], [b - a for a, b in zip(q[0], q[1])], [b - a for a, b in zip(q[0], q[3])]
            w = [b - a for a, b in zip(q[0], q[2])]
            n = sum(a * a for a in u)           # each corner in the face's own (u, v): a mitred trapezoid
            k = sum(a * b for a, b in zip(v, u)) / n
            r = [b - k * a for a, b in zip(u, v)]
            kw = sum(a * b for a, b in zip(w, u)) / n
            S.add(lambda a, b, o=o, u=u, r=r: tuple(o[m] + a * u[m] + b * r[m] for m in range(3)),
                  [(0.0, 0.0), (1.0, 0.0), (kw, 1.0), (k, 1.0)], P(fn))
    x0, x1, y0, y1 = X0 + PAR, X1 - PAR, Y0 + PAR, Y1 - PAR
    a, s = HATCH[0], HATCH[1] / 2
    hatches = [SB.rect_poly((x - s, x + s, a - s, a + s)) for x in HATCHES]
    S.rect(lambda x, y: (x, y, Z_DECK), x0, x1, y0, y1, lambda co: (
        (co[0] - x0) * L.ROOF_U, L.ROOF_Y0 + (co[1] - y0) * L.ROOF_P), hatches if level == 3 else ())
    for h in hatches if level == 3 else ():     # flat in the deck from afar
        S.add(lambda x, y: (x, y, Z_DECK), h, P("duct"))


def inside(S):
    """The hall within: its walls, the ceiling and the floors beside the lane."""
    a, b = LC - SIDE, LC + SIDE

    def along(co):
        return (co[0] - XM) * L.PPM, L.in_v(co[2])

    def across(co):
        return (co[1] - LC + 16.0) * L.PPM, L.in_v(co[2])
    for y in (IY0, IY1):
        S.rect(lambda x, z, y=y: (x, y, z), IX0, IX1, ZF, ZC, along)
    S.rect(lambda x, y: (x, y, ZC), IX0, IX1, IY0, IY1, lambda co: ((co[0] - XM) * L.PPM, L.in_v(4.6)))
    for y0, y1 in ((IY0, a), (b, IY1)):
        S.rect(lambda x, y: (x, y, ZF), IX0, IX1, y0, y1, P("floor"))
    for y in (a, b):
        S.rect(lambda x, z, y=y: (x, y, z), IX0, IX1, 0.0, ZF, P("floor"))
    for x in (IX0, IX1):
        def place(y, z, x=x):
            return x, y, z
        S.add(place, [(IY0, ZF), (a, ZF), (a, 0.0), (LC - HW, 0.0), (LC - HW, LH), (IY0, LH)], across)
        S.add(place, [(LC + HW, 0.0), (b, 0.0), (b, ZF), (IY1, ZF), (IY1, LH), (LC + HW, LH)], across)
        S.rect(place, IY0, IY1, LH, ZC, P("ceil"))


# =============================================================== the pocket
PX0, PX1 = XM - 15.0, XM + 15.0                 # its length, a frame bay short of each door
KERB = (LC + SIDE + 0.01, LC + SIDE + 0.36, 0.60)       # y0, y1, top
GRATE = (KERB[1] + GAP, KERB[1] + GAP + L.GRATE_W, 0.24)
PLATE = (GRATE[1] + GAP, IY1 - 0.32, 1.70)      # the steel plate behind the grate, rising to the frames
LEG, BEAM = 0.28, 0.45                          # a frame's legs and beam
DUCT = (IY1 - 1.00, 6.55, 0.28)                 # the dust pipe under the ceiling: y, z, radius


def pocket(level):
    """The tipping pocket beside the lane: a concrete kerb with its steel
    rail, the grate, and the plate that turns the peat down."""
    f = ZF + GAP
    y0, y1, z = KERB
    p0, p1, h = PLATE

    def plate(co):
        return (co[0] - XM) * L.PPM, L.in_v(ZF + 0.65 * (co[2] - ZF))      # the smooth foot of the wall's band
    back = K.extrude([(p0, f), (p1, f), (p1, h), (p1 - 0.06, h)], lambda y, z, x: (x, y, z), PX0, PX1,
                     [P("frame"), P("frame"), P("frame"), plate], P("frame"))
    if level == 3:                              # kerb and rail in one; the grate lies hidden behind them
        return [K.box(PX0, PX1, y0, y1, f, z + 0.20, P("kerb"), P("yellow"), P("kerb")), back]
    out = [K.box(PX0, PX1, y0, y1, f, z, P("kerb"), P("kerb"))]
    m, r = (y0 + y1) / 2, 0.14
    if level < 2:
        n = 10 if level == 0 else 5
        out += [K.box(x - 0.06, x + 0.06, m - 0.05, m + 0.05, z + GAP, z + 0.16, P("steeld"))
                for x in [PX0 + 0.3 + (PX1 - PX0 - 0.6) * i / n for i in range(n + 1)]]
    out.append(K.box(PX0, PX1, m - r / 2, m + r / 2, z + 0.16 + GAP, z + 0.16 + r, P("yellow")))
    y0, y1, z = GRATE
    out.append(K.box(PX0, PX1, y0, y1, f, z, P("steeld"), lambda co: (
        (co[0] - XM) * L.PPM, L.GRATE_Y0 + (co[1] - y0) * L.GRATE_P)))
    return out + [back]


LAMPS_IN = [XM + 4.0 * i + 2.0 for i in range(-5, 5)]


def hall(level):
    """What fills the hall over the lane: the frames, the dust pipe and the
    row of lamps."""
    out, g = [], GAP
    if level < 3:
        a, b, z0, z1 = IY0 + g, IY1 - g, ZF + g, ZC - g
        ring = [(a, z0), (a + LEG, z0), (a + LEG, z1 - BEAM), (b - LEG, z1 - BEAM), (b - LEG, z0), (b, z0), (b, z1), (a, z1)]
        out += [K.extrude(ring, lambda y, z, x: (x, y, z), x - 0.12, x + 0.12, P("frame"), P("frame")) for x in FRAMES]
        y, z, r = DUCT
        n = (10, 6, 4)[level]
        out.append(K.pipe([(PX0 + 1.0, y, z), (PX1 - 1.0, y, z)], true_r(r, n), n, P("frame"), smooth=level < 2))
    y, w, h = LC + 1.2, 0.24, 0.10
    if level < 2:
        spans = [(x - 0.8, x + 0.8) for x in LAMPS_IN]
    elif level == 3:
        spans = [(XM - 16.0, XM - 12.0), (XM + 12.0, XM + 16.0)]
    else:                                       # one long lamp for two, as bright from afar
        spans = [(XM + 8.0 * i + 2.4, XM + 8.0 * i + 5.6) for i in range(-2, 2)]
    out += [K.box(x0, x1, y - w / 2, y + w / 2, ZC - g - h, ZC - g, P("lamp"), P("frame"), P("lamp")) for x0, x1 in spans]
    return out


# ================================================================= the ends
DRUM_L = 2.55                                   # half a door drum's length
DRUM = [(GAP, 5.03), (X0, 5.03), (X0, 5.47), (0.27, 5.74), (GAP, 5.74)]     # its section: out from the wall, z
RAIL = (HW + 0.02, HW + 0.14, 0.10)             # a door's guide beside the opening
POST_D, POST_X, POST_R, POST_H = HW + 0.23, 0.15, 0.10, 1.12     # a bumper post, from the bounds' plane
SIGNAL = (2.85, 2.55, 0.302, 0.802, 0.20)       # from the lane's centre, z, width, height, depth
FLOOD = (2.35, 5.98, 0.36, 0.24, 0.13)          # a floodlight over the drum: from the centre, z, width, reach, height
SIGN_Z = 6.42


def lamp(place, s, z, w, d, h, level):
    """A wall lamp *w* wide, *d* out from its wall and *h* high over *z*: glass
    below and in front, a sloping back. On the last tier a tetrahedron, its
    underside and one of its two outer sides the glass."""
    if level < 3:
        return K.extrude([(GAP, z), (d, z), (d, z + 0.05), (GAP, z + h)], place, s - w / 2, s + w / 2,
                         [P("lamp"), P("lamp"), P("edge"), P("edge")], P("edge"))
    B = K.builder()
    a, b, c, t = place(GAP, z, s - w / 2), place(GAP, z, s + w / 2), place(d, z, s), place(GAP, z + h, s)
    for f, fn in (((a, b, c), "lamp"), ((a, c, t), "edge"), ((c, b, t), "lamp"), ((b, a, t), "edge")):
        B.face(f, P(fn))
    return B


def plaque(place, s0, s1, z, h, d, face, side, level):
    """A box on a wall, *d* deep, its front *face* a picture; on the last tier
    a wedge, its front leaning back to the wall."""
    sec = [(GAP, z), (d, z), (d, z + h), (GAP, z + h)] if level < 3 else [(GAP, z), (d, z), (GAP, z + h)]
    return K.extrude(sec, place, s0, s1, [side, face] + [side] * (len(sec) - 2), side)


def ends(level):
    """At each opening the rolled door's drum and guides, the bumper posts,
    the traffic light and two floodlights. Trucks come in by the right one,
    under the sign and beside a green light, and leave by the left, red one."""
    out = []
    for name in ("left", "right"):
        fr = WALLS[name]
        m = fr.s_at(LC)
        back = 1.0 if name == "right" else -1.0     # along the wall, toward the pocket's side

        def place(q, z, s, fr=fr):
            return fr.P(s, z, q)
        u, v, w, h, _p = L.R["drum"]
        tu, tv, _w, th, _p = L.R["drumtop"]

        def front(co, m=m, fr=fr):
            return u + (fr.s_of(co) - m + DRUM_L) / (2 * DRUM_L) * w, v + (co[2] - 5.03) / 0.44 * h

        def slope(co, m=m, fr=fr):
            return tu + (fr.s_of(co) - m + DRUM_L) / (2 * DRUM_L) * w, tv + (co[2] - 5.47) / 0.27 * th
        sec, skins = DRUM, [P("reveal"), front, slope, slope, P("reveal")]
        if level == 3:
            sec, skins = DRUM[:3] + DRUM[4:], [P("reveal"), front, lambda co: (slope(co)[0], tv + th / 2), P("reveal")]
        out.append(K.extrude(sec, place, m - DRUM_L, m + DRUM_L, skins, P("reveal")))
        for d in (-1, 1):
            a, b = sorted((m + d * RAIL[0], m + d * RAIL[1]))
            px = XE - POST_X if name == "right" else POST_X
            c0, z, w0, q, h0 = FLOOD
            c0 = m + d * c0
            if level == 3:
                out += [K.thin((px, LC + d * POST_D, 0.0), (px, LC + d * POST_D, POST_H), 1.4 * POST_R, "yellow"),
                        lamp(place, c0, z, w0, q, h0, level)]
                continue
            out.append(K.extrude([(GAP, 0.0), (RAIL[2], 0.0), (RAIL[2], 5.02), (GAP, 5.02)], place, a, b, P("reveal"), P("reveal")))
            n = (10, 7, 4, 3)[level]
            x, y, rw, _rh, p = L.R["post"]
            r = min(true_r(POST_R, n), POST_X - 0.01)
            out.append(K.turned(px, LC + d * POST_D, [(r, 0.0), (r, POST_H)], n, [("wrap", lambda t, e: (x + t * rw, y + e * (p - 1.0)))],
                                P("yellow"), P("conc"), smooth=level < 2))
            out.append(lamp(place, c0, z, w0, q, h0, level))
        c0, z, w0, h0, q = SIGNAL
        c0 = m + back * c0
        s0, s1 = c0 - w0 / 2, c0 + w0 / 2
        pic = K.region(fr, "go" if name == "right" else "stop", s0, z)
        out.append(plaque(place, s0, s1, z, h0, q, pic, P("dark"), level))
        if name == "right":
            s0, s1 = m - L.SIGN[0] / 2, m + L.SIGN[0] / 2
            out.append(plaque(place, s0, s1, SIGN_Z, L.SIGN[1], 0.12, K.region(fr, "sign", s0, SIGN_Z), P("edge"), level))
    return out


# ============================================================== on the walls
LAMP = (0.20, 0.11)                             # a wall lamp's reach and height
LAMPS = [("front", 33.60, 2.40, 0.40), ("front", FRAMES[1], 4.70, 0.46), ("front", FRAMES[3], 4.70, 0.46),
         ("rear", 2.40, 2.40, 0.40), ("rear", FRAMES[1], 4.70, 0.46)]
CABINET = (29.10, 1.30, 0.80, 1.00, 0.18)       # x, z, width, height, depth


def fittings(level):
    """The wall lamps, the front one of them the plan's front edge; the cable
    cabinet with its conduit up to the coping."""
    out, (d, h) = [], LAMP
    for wall, x, z, w in LAMPS:
        fr = WALLS[wall]
        out.append(lamp(lambda q, zz, a, fr=fr: fr.P(a, zz, q), fr.s_at(x), z, w, d, h, level))
    x, z, w, h, d = CABINET
    fr = WALLS["front"]
    out.append(plaque(lambda q, zz, a: fr.P(a, zz, q), x - w / 2 - X0, x + w / 2 - X0, z, h, d, P("cab"), P("cab"), level))
    if level < 3:
        out.append(K.box(x - 0.06, x + 0.06, Y0 - 0.09, Y0 - 0.02, z + h + GAP, ZW - GAP, P("duct")))
    return out


# ================================================================ on the roof
BAG = (27.0, 30.0, 7.70, 9.70, 9.00, 10.40)     # the filter's housing: x, y, z
RISER = (31.60, 8.70, 9.85, 0.30)               # the pipe up from the hall into its side: x, y, z, radius
FAN = (25.60, 8.70, 9.40, 0.55, 0.50)           # the fan: x, y, z, radius, its width along y
STACK = (0.22, 10.46)                           # its outlet: radius, top
HATCHES, HATCH = [XM - 12.0, XM - 4.0, XM + 4.0], (4.2, 1.7, 0.32)     # x; y, side and height of the smoke hatches


def rooftop(level):
    """The bag filter on its frame, the pipe up from the hall, the fan with
    its outlet; and low smoke hatches, under the coping's height."""
    out, d = [], Z_DECK + GAP
    x0, x1, y0, y1, z0, z1 = BAG
    p = L.R["filter"][4]

    def side(co, x=L.R["filter"][0], y=L.R["filter"][1]):
        return x + ((co[0] - x0) if abs(co[1] - y0) < 1e-6 or abs(co[1] - y1) < 1e-6 else (co[1] - y0)) * p, y + max(0.0, co[2] - z0) * p
    out.append(K.box(x0, x1, y0, y1, z0 if level < 3 else d, z1, side, P("duct"), P("steeld")))
    if level < 2:
        out += [K.box(x - 0.08, x + 0.08, y - 0.08, y + 0.08, d, z0 - GAP, P("steeld"))
                for x in (x0 + 0.2, x1 - 0.2) for y in (y0 + 0.2, y1 - 0.2)]
        a, b = (x0 + x1) / 2, (y0 + y1) / 2     # the hopper under it
        out.append(K.box(a - 0.9, a + 0.9, b - 0.55, b + 0.55, d + 0.10, z0 - GAP, P("cab"), P("cab"), P("steeld")))
    elif level == 2:
        out.append(K.box(x0 + 0.1, x1 - 0.1, y0 + 0.1, y1 - 0.1, d, z0 - GAP, P("steeld")))
    x, y, z, r = RISER
    n = (12, 8, 6, 3)[level]
    out.append(K.pipe([(x, y, d), (x, y, z), (x1 + GAP, y, z)], true_r(r, n), n, P("duct"), smooth=level < 2))
    x, y, z, r, w = FAN
    q = r * 0.9239                              # eight sides, flat on top on every tier
    if level < 3:
        out.append(K.pipe([(x, y - w / 2, z), (x, y + w / 2, z)], r, 8, P("duct"), smooth=False))
        out.append(K.box(x - 0.45, x + 0.45, y - 0.75, y + 0.40, d, z - q - GAP, P("steeld")))
    else:
        out.append(K.box(x - q, x + q, y - w / 2, y + w / 2, d, z + q, P("duct")))
    n = (10, 8, 6, 3)[level]
    out.append(K.pipe([(x, y, z + q + GAP), (x, y, STACK[1])], true_r(STACK[0], n), n, P("duct"), smooth=level < 2))
    if level < 3:
        out.append(K.pipe([(x + r + GAP, y, z), (x0 - GAP, y, z)], true_r(0.18, n), n, P("duct"), smooth=level < 2))
    if level < 2:                               # its motor
        out.append(K.box(x - 0.17, x + 0.17, y - w / 2 - 0.48, y - w / 2 - GAP, z - 0.17, z + 0.17, P("steel")))
    y, s, h = HATCH
    for x in HATCHES if level < 3 else ():
        out.append(K.box(x - s / 2, x + s / 2, y - s / 2, y + s / 2, d, Z_DECK + h, P("reveal"), P("duct"), P("dark")))
    return out


LADDER = RS.WallLadder(RS.Eave((X1, Y1), (X0, Y1), ZW, COP, ZT, 0.0), X1 - FRAMES[3], lean=True)
CAGE = RS.Cage(LADDER)
PAINT = RS.Paint(L.ATLAS, patch=L.PATCHES["rail"])


# ================================================================== assembly
def lane_faults(obj):
    """The triangles of *obj*, still in the build frame, that enter the lane:
    LANE_W wide, LANE_H high, from one end of the plan to the other. Each is
    clipped to the box, 1 mm inside its faces, and must leave nothing."""
    e, bad = 1e-3, []
    lo = (-1.0, LC - HW + e, -1.0)
    hi = (XE + 1.0, LC + HW - e, LH - e)
    me = obj.data
    me.calc_loop_triangles()
    for t in me.loop_triangles:
        poly = [tuple(me.vertices[i].co) for i in t.vertices]
        for a in range(3):
            for lim, sg in ((lo[a], 1.0), (hi[a], -1.0)):
                out = []
                for p, q in SB.edges(poly):
                    dp, dq = sg * (p[a] - lim), sg * (q[a] - lim)
                    if dp >= 0:
                        out.append(p)
                    if dp * dq < 0:
                        k = dp / (dp - dq)
                        out.append(tuple(p[m] + (q[m] - p[m]) * k for m in range(3)))
                poly = out
                if len(poly) < 3:
                    break
            if len(poly) < 3:
                break
        else:
            bad.append(tuple(round(sum(p[a] for p in poly) / len(poly), 3) for a in range(3)))
    return bad


def build_lod(level):
    groups = {"shell": [shell(level)], "pocket": pocket(level), "hall": hall(level), "ends": ends(level),
              "fittings": fittings(level), "rooftop": rooftop(level)}
    kit = RS.solids([LADDER, CAGE], level, PAINT, extents=True)
    if os.environ.get("TRIS"):
        print("TRIS", level, {k: sum(len(f.verts) - 2 for B in v for f in B.bm.faces) for k, v in groups.items()},
              "kit", sum(len(f.verts) - 2 for B, _n in kit for f in B.bm.faces))
    obj = MB.assemble("%s_LOD%d" % (L.ASSET, level), [B for v in groups.values() for B in v], kit)
    bad = lane_faults(obj)
    if bad:
        raise ValueError("LOD%d: %d triangles stand in the lane, at %s" % (level, len(bad), bad[:4]))
    me = obj.data                               # nothing may face up at grade, against the ground
    if any(t.normal.z > 0.5 and max(me.vertices[i].co.z for i in t.vertices) < 0.01 for t in me.loop_triangles):
        raise ValueError("LOD%d: a face lies on the ground facing up" % level)
    return obj


# ==================================================================== checks
def check_layout():
    """What has to agree before any geometry is worth looking at."""
    bad = []
    reach = Y1 + COP + RS.EAVE_CLEAR + RS.CAGE_OUT + RS.CAGE_R + RS.STRAP_T
    if abs(reach - YE) > 1e-6 or abs(Y0 - LAMP[0]) > 1e-9:
        bad.append("the plan is not the cage's reach, %.4f, and the front lamps'" % reach)
    if abs(YE / 2 - LC - 2.0) > 1e-9:
        bad.append("the lane's centre line is not 2.000 m before the pivot")
    if STACK[1] > 10.5 or BAG[5] > 10.5 or ZT > 9.0 or Z_DECK + HATCH[2] > ZT:
        bad.append("something stands higher than it may")
    if ZC - Z_DECK > -0.3 or abs((Y1 - Y0 - 2 * PAR) - L.ROOF_H) > 0.2:
        bad.append("the roof's thickness, or its band's width")
    if PLATE[1] - PLATE[0] < 0.4 or DUCT[0] + DUCT[2] > IY1 - LEG - 0.02:
        bad.append("the pocket or the dust pipe meets the frames")
    for name, items in ITEMS.items():
        ln = WALLS[name].L
        for n, o in enumerate(items):
            if o.floor:
                bad += DF.problems(o.floor, o.name, o.rect, o.depth)
            if o.hole[0] < L.STRIP_W + 0.2 or o.hole[1] > ln - L.STRIP_W - 0.2:
                bad.append("%s: %s leaves its wall" % (name, o.name))
            if o.hole[2] < ZL < o.hole[3]:
                bad.append("%s: %s crosses the sheet's lap" % (name, o.name))
            bad += ["%s: %s and %s are within 0.3 m" % (name, o.name, q.name)
                    for q in items[n + 1:] if SB.overlap(o.hole, q.hole, 0.3)]
        if name in ("left", "right"):
            m = WALLS[name].s_at(LC)
            bad += ["%s: %s meets the wall over the opening" % (name, o.name) for o in items
                    if o.hole[0] < m + L.OVER[0] and m - L.OVER[0] < o.hole[1]]
    rear = [(i.name, *i.hole[:2]) for i in ITEMS["rear"]]
    bad += RS.problems(LADDER, "the wall ladder", rear) + RS.problems(CAGE, "its cage", rear)
    return bad


def build_all():
    """Build every tier; the tier bookkeeping is asset_build's."""
    return BUILD.build_all(check_layout, build_lod)


# ===================================================================== facts
def facts():
    """The facts sidecar's per-asset half, in the build frame: one floor, the
    hall's within its walls but the lane, which is ground; the lane, one
    passage, stated from the right mouth, the way in, by which the pocket lies on
    a driver's right, on the edge of the plan, under the door's drum."""
    def door_(door_id, kind, wall, name, main=False):
        i = next(i for i in ITEMS[wall] if i.name == name)
        return model_facts.wall_door(door_id, kind, *L.WALLS[wall][:2], i.s, 0.0, *i.size, main)
    return {
        "hero": False, "dwellings": 0,
        "footprint": [(X0, Y0), (X1, Y0), (X1, Y1), (X0, Y1)],
        "storeys": [(ZF, (IX1 - IX0) * (IY1 - IY0 - 2 * SIDE))],
        "doors": [door_("entrance", "entrance", "front", "entry", True), door_("service_rear", "service", "rear", "exit")],
        "passages": [model_facts.lane_passage("truck_lane", (XE, LC), (-1.0, 0.0), L.LANE_W, XE, LH)],
    }


if __name__ == "__main__":
    BUILD.main(build_all, facts)
