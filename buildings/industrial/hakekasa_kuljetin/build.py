# SPDX-License-Identifier: GPL-3.0-or-later

"""Deterministic rebuild of hakekasa_kuljetin, all four LOD tiers.

    blender --background source.blend --python build.py

builds, exports, renders preview.png and variants.png, and writes the facts
sidecar; `-- facts` and `-- variants` after it do one thing alone. Bake the
textures first (python3 facade_atlas.py export): the UVs index into the
atlas, and the renders read it.

A pulp mill's chip store: the wood comes through the front plane into a
transfer house, a short belt gallery takes the chips to a second house at the
right, and from there a long one climbs back over the pile at 17 degrees and
drops them on its crest. The pile lies against a push wall; a low concrete
culvert carries the chips out of its foot through the right plane. Build
frame: x along the front from its left end, y back from the front plane, z up
(facade_atlas.py); asset_build moves the pivot to the plan's centre.

Construction. Disjoint closed solids in one mesh, GAP apart (mill_build); one
of them is the pile with the push wall, the legs that stand in it and the culvert
that comes out of it, fused, so nothing of them is left inside the chips. The
slab covers the whole plan and sets its four sides on every tier.
"""

import importlib
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import facade_atlas as L  # noqa: E402  (layout constants shared with the atlas)
importlib.reload(L)       # an interactive session must not keep a stale layout

sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "scripts"))
import asset_build  # noqa: E402
import mill_build as MB  # noqa: E402
import roof_safety as RS  # noqa: E402
import shell_build as SB  # noqa: E402
from mill_build import GAP, Item  # noqa: E402
from shell_build import Frame  # noqa: E402

asset_build.check_toolchain()
BUILD = asset_build.Asset(L.ASSET, HERE, L.VARIANTS, L.DEFAULT_VARIANT, tint=L.LIT_FACTOR)
K = MB.Kit(L.ATLAS, L.R, L.PATCHES)
P = K.P
PAINT = RS.Paint(L.ATLAS, strip=L.PIPE_STRIP)

XE, YE = L.XE, L.YE
ZS = 0.02                                       # the slab's top
ZF = ZS + GAP                                   # what stands on it


# ================================================================ UV helpers
def band(y0, z0=0.0):
    """A full-width band on an upright face: U along it, V up from *z0*."""
    return lambda co: ((co[0] + co[1]) * L.PPM, y0 + (co[2] - z0) * L.PPM)


def flat(name, x0, y0, turn=False):
    """A region seen from above, its corner at (x0, y0); *turn*: U along y."""
    x, y, _w, _h, p = L.R[name]
    if turn:
        return lambda co: (x + (co[1] - y0) * p, y + (co[0] - x0) * p)
    return lambda co: (x + (co[0] - x0) * p, y + (co[1] - y0) * p)


CONC = band(L.CONC_Y0)
CHIPS = flat("pile", L.PILE_X[0], L.PILE_Y[0])


# ============================================================ slab, push wall
def slab():
    return K.box(0.0, XE, 0.0, YE, 0.0, ZS, P("conc"), flat("slab", 0.0, 0.0, True), P("conc"))


WALL_X1, WALL_T = 24.4, 0.30
RIBS = [0.0 + 0.35 * (k == 0) + 4.7 * k for k in range(6)]


def push_wall(level):
    """The wall behind the pile, with buttresses at its back."""
    y0 = L.WALL_FACE
    out = [K.box(0.0, WALL_X1, y0, y0 + WALL_T, ZF, L.Z_WALL, CONC, P("conct"), P("conc"))]
    for x in RIBS if level < 3 else []:
        a, b = y0 + WALL_T + GAP, YE
        out.append(K.extrude([(a, ZF), (b, ZF), (b, 0.9), (a, L.Z_WALL - 0.25)], lambda y, z, x_: (x_, y, z),
                             x, x + 0.35, [P("conc"), P("conc"), P("conct"), P("conc")], P("conc")))
    return out


# =================================================================== the pile
# directions round each end of the crest, points along it, and rings from the crest to the foot of the cone
GRID = ((11, 5, (0.0, 0.14, 0.32, 0.50, 0.68, 0.85, 0.96)), (7, 3, (0.0, 0.25, 0.55, 0.80, 0.96)),
        (5, 1, (0.0, 0.45, 0.94)), (4, 1, (0.0, 0.94)))
REAR = L.WALL_FACE + 0.08                       # into the wall it lies against, with which it is one solid


def rays(level):
    """(point on the crest, direction) round the pile, anticlockwise from
    straight back over the crest's left end."""
    caps, m, _t = GRID[level]
    (ax, ay, _za), (bx, by, _zb) = L.CREST
    spine = [(ax + (bx - ax) * i / m, ay + (by - ay) * i / m) for i in range(m + 1)]
    turn = [math.pi / 2 + math.pi * k / caps for k in range(caps + 1)]
    out = [(spine[0], a) for a in turn]
    out += [(q, -math.pi / 2) for q in spine[1:-1]]
    out += [(spine[-1], a + math.pi) for a in turn]
    return out + [(q, math.pi / 2) for q in reversed(spine[1:-1])]


def reach(o, a, level, f):
    """How far from *o* toward *a* until f(x, y) is under zero, and whether
    the push wall comes first."""
    c, s = math.cos(a), math.sin(a)
    end = (REAR - o[1]) / s if s > 1e-6 else 99.0
    lo, hi = 0.0, 14.0
    for _k in range(40):
        m = (lo + hi) / 2
        lo, hi = (m, hi) if f(o[0] + c * m, o[1] + s * m) > 0.0 else (lo, m)
    return min(lo, end), end <= lo


def pile(level):
    """Rings of the pile's own surface from the crest out; at the push wall
    they end against it."""
    ts = GRID[level][2]
    cols = []
    for o, a in rays(level):
        c, s = math.cos(a), math.sin(a)
        far, wall = reach(o, a, level, L.cone)
        foot, _w = reach(o, a, level, lambda x, y: float(L.height(x, y)) - 0.035)
        col = []
        for r in [t * far for t in ts] + [foot]:
            x, y = o[0] + c * r, o[1] + s * r
            if wall and r == foot:
                y = REAR
            z = float(L.height(x, y)) - 0.28 * math.exp(-(r / 0.7) ** 2)
            col.append((x, y, ZF + max(z, 0.035)))
        cols.append(col)
    B, n = K.builder(), len(cols)
    for i in range(n):
        a, b = cols[i], cols[(i + 1) % n]
        for j in range(len(ts)):
            B.face([a[j], a[j + 1], b[j + 1], b[j]], CHIPS)
        B.face([(*a[-1][:2], ZF), (*b[-1][:2], ZF), b[-1], a[-1]], P("chips"))
    SB.fill_planar(B, [[c[-1][:2] for c in cols]], lambda x, y: (x, y, ZF), P("chips"))
    return B


def refuse(level):
    """The heap of bark and splinters, in the yard behind the culvert."""
    cx, cy, r, h = L.REFUSE
    n = (14, 9, 6, 5)[level]
    B, x0, y0 = K.builder(), cx - 2.0, cy - 2.0
    x, y, w, hh, _p = L.R["refuse"]
    fn = lambda co: (x + (co[0] - x0) / 4.0 * w, y + (co[1] - y0) / 4.0 * hh)         # noqa: E731
    rings = []
    for f, z in (((1.0, 0.0), (1.0, 0.03), (0.52, 0.55), (0.12, 1.0)), ((1.0, 0.0), (0.98, 0.03), (0.52, 0.55)),
                 ((1.0, 0.0),))[max(level - 1, 0)]:
        ring = []
        for k in range(n):
            a = 2 * math.pi * k / n
            q = r * f * (1.0 + 0.10 * math.sin(2 * a + 1.0) + 0.05 * math.sin(3 * a))
            ring.append((cx + q * math.cos(a), cy + 0.86 * q * math.sin(a),
                         ZF + h * z * (1.0 + (0.10 * math.sin(3 * a + 4 * f) if 0.1 < z < 1 else 0.0))))
        rings.append(ring)
    for a, b in zip(rings, rings[1:]):
        for k in range(n):
            j = (k + 1) % n
            B.face([a[k], a[j], b[j], b[k]], fn)
    top = (cx, cy, ZF + h)
    for k in range(n):
        B.face([rings[-1][k], rings[-1][(k + 1) % n], top], fn)
    B.face(list(reversed(rings[0])), P("bark"))
    return B


def culvert():
    """The way out: from inside the pile to its closed mouth on the plane."""
    y0, y1, z = L.CULVERT
    fr = Frame((XE, y0), (XE, y1))
    x0 = 17.0
    joints = P("conct")
    return K.box(x0, XE, y0, y1, ZF, z, [CONC, K.region(fr, "mouth", 0.0, 0.0), CONC, P("conc")], joints, P("conc"))


# =============================================================== the galleries
HX0, HX1 = L.HOUSE_X
HZ0, HZ1 = L.HOUSE_Z
HY = 2.8                                        # the first house's depth
CORNER = (27.5, 30.6, 0.5, 6.7, 1.6, 6.8)       # the second house: x, x, y, y, its concrete's top, its roof
HEAD = (8.7, 11.2, 9.05, 11.65, 8.002, 10.9)    # the house over the drop
SLOPE = math.tan(math.radians(17.0))
SKEW = 0.2955                                   # the long gallery's way back a metre along the front
STEP = math.hypot(1.0, SKEW)
GW, GH, GR = 1.60, L.CASING_H, 0.30             # a casing's width, its sides, its ridge over them


def climb(x):
    """The long gallery at *x*: the middle of its floor."""
    d = CORNER[0] - x
    return 5.3 + SKEW * d, 2.9 + SLOPE * STEP * d


def feeder(x):
    return 1.6, 1.95 + SLOPE * (x - HX1)


def gallery(x0, x1, line, step, u0=0.0):
    """A cased belt from x0 to x1 along *line*: its section stands upright and
    square to the front at every x, so its ends lie flat on the houses."""
    w = GW * step / 2
    ring = [(-w, 0.0), (w, 0.0), (w, GH), (0.0, GH + GR), (-w, GH)]

    def place(s, q, x):
        y, z = line(x)
        return (x, y + s, z + q)

    def side(co):
        return (u0 + co[0] * step) * L.PPM, L.CASE_Y0 + (co[2] - line(co[0])[1]) * L.PPM
    e = P("edge")
    return K.extrude(ring, place, x0, x1, [P("steeld"), side, e, e, side], P("dark"))


def leg(top, foot, level, w=0.26):
    """A trestle's leg from *foot* up to *top*, level at both ends;
    three-sided on the farthest tier."""
    h = w / 2
    ring = [(-h, -h), (h, -h), (h, h), (-h, h)] if level < 3 else [(-h, -h), (h, -h), (0.0, h)]
    return K.extrude(ring, lambda p, q, e: tuple(a + b for a, b in zip((foot, top)[e], (p, q, 0.0))), 0, 1,
                     P("steel"), P("steel"))


TRESTLES = (22.0, 16.0)                         # under the long gallery
TREE = 9.9                                      # under the head's platform
DECK = (7.6, 11.2, 8.7, 12.0, 8.0)              # the platform: x, x, y, y, top


def beam_z(x):
    return climb(x + 0.17)[1] - GAP


def trestle(x, level):
    """A trestle's cross beam, its brace, and its legs as (top, foot): the
    first stands on the slab and on the culvert, the others in the chips."""
    if x == TREE:
        y, z = (DECK[2] + DECK[3]) / 2, DECK[4] - MB.DECK_T - GAP
    else:
        y, z = climb(x)[0], beam_z(x)
    b = 0.30
    out = [K.box(x - 0.17, x + 0.17, y - 1.15, y + 1.15, z - b, z, P("steel"))]
    legs = []
    for s in (-1.0, 1.0):
        top = (x, y + s * 0.95, z - b - GAP)
        out_y = y + s * (0.95 + (0.75 if x == TRESTLES[1] else 0.25))
        if x == TRESTLES[0]:
            foot = L.CULVERT[2] + GAP if s > 0 else ZF
        else:
            foot = float(L.height(x, out_y)) - 0.6
        legs.append((top, (x, out_y, foot)))
    if x != TREE and level < 2:                 # a brace between them, clear of both
        z1 = z - b - (0.95 if x == TRESTLES[0] else 1.3)
        (ta, fa), (tb, fb) = legs

        def at(t, f):
            return t[1] + (f[1] - t[1]) * (t[2] - z1) / (t[2] - f[2])
        out.append(K.box(x - 0.08, x + 0.08, at(ta, fa) + 0.17, at(tb, fb) - 0.17, z1 - 0.1, z1 + 0.1, P("steel")))
    return out, legs


# ================================================================= the houses
def item(name, s, z):
    size = L.WIN if name == "win" else (1.6, 1.0)
    return Item(name, s, z, size, L.WIN_D if name == "win" else 0.0, L.CASE)


# each house's openings a wall: front, right, rear, left
HOUSES = {
    "first": ((HX0, HX1, 0.0, HY, HZ0, HZ1), {2: [item("win", 1.3, 3.5)], 3: [item("win", 1.4, 3.5)]}),
    "corner": ((*CORNER[:4], CORNER[4] + GAP, CORNER[5]),
               {0: [item("win", 1.55, 4.0)], 1: [item("win", 1.7, 4.0), item("louvre", 4.4, 4.4)],
                2: [item("louvre", 2.1, 4.4)]}),
    "head": (HEAD, {0: [item("win", 1.25, 9.1)], 2: [item("louvre", 1.25, 9.3)], 3: [item("win", 1.3, 9.1)]}),
}


def house(name, level):
    """A sheet house, its roof's edge a flashing flush with the walls."""
    (x0, x1, y0, y1, z0, z1), items = HOUSES[name]
    S, B = MB.Shell(), K.builder()
    pts = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    x, y, _w, h, _p = L.R["sheet"]
    for k, (a, b) in enumerate(SB.edges(pts)):
        fr = Frame(a, b)
        if name == "first" and k == 0:
            S.rect(fr.P, 0.0, fr.L, z0, z1, K.region(fr, "inlet", 0.0, z0))
            continue
        got = [i for i in items.get(k, []) if level < 3 or i.name == "win"]
        for i in got:
            i.add(K, S, B, fr, level < 2)
        S.rect(fr.P, 0.0, fr.L, z0, z1,
               lambda co, fr=fr: (x + fr.s_of(co) * L.PPM, y + h + (co[2] - z1) * L.SHEET_P),
               [SB.rect_poly(i.hole) for i in got])
    S.add(lambda p, q: (p, q, z1), pts, P("roof"))
    S.add(lambda p, q: (p, q, z0), pts, P("steeld"))
    return S.build(B)


def bases():
    """The first house's two cross walls, and the second one's concrete."""
    out = [K.box(x, x + 0.35, 0.15, HY - 0.45, ZF, HZ0 - GAP, CONC, P("conc")) for x in (HX0 + 0.25, HX1 - 0.6)]
    x0, x1, y0, y1, z, _t = CORNER
    return out + [K.box(x0, x1, y0, y1, ZF, z, CONC, P("conct"), P("conc"))]


def fittings(level):
    """The head's platform with its railing, spout, drive and hood, the lamps
    and the masts."""
    x0, x1, y0, y1, z = DECK
    ring = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    out = [K.deck(ring, z)] if level < 3 else \
        [K.box(x0, x1, y0, y1, z - MB.DECK_T, z, P("rail"), P("grate"), P("steeld"))]
    e = 0.06
    line = [(x1 - e, y0 + e), (x0 + e, y0 + e), (x0 + e, y1 - e), (x1 - e, y1 - e)]
    if level < 3:
        out += K.rails(line, z, level)
    zd = z - MB.DECK_T - GAP
    out.append(K.box(8.75, 9.45, 10.0, 10.7, 7.15, zd, P("steeld"), P("steeld"), P("dark")))      # the spout
    x, y, w, h, p = L.R["drive"]                # the belt's drive on the platform, before the head's front
    if level < 3:
        fr = Frame((9.3, 8.98), (10.7, 8.98))
        out.append(K.box(9.3, 10.7, 8.80 + e, 9.05 - GAP, z + GAP, z + 0.8, [K.region(fr, "drive", 0.0, z)] +
                         [P("steeld")] * 3, P("steel"), P("steeld")))
    zt = HEAD[5] + GAP                          # the hoist's hood on the roof
    out.append(K.box(9.3, 10.6, 9.75, 10.95, zt, zt + 1.05, [P("wall")] * 4, P("edge"), P("dark")))
    lamp, g = P("lamp"), P("edge")
    for b in (y0 + 0.3, y1 - 0.7) if level < 3 else (y0 + 0.3,):    # under the platform's outer corners
        out.append(K.box(x0 + 0.3, x0 + 0.8, b, b + 0.4, zd - 0.14, zd, lamp, g, lamp))
    a, b = CORNER[0] - GAP, 3.6                 # on the second house's wall, over the yard
    out.append(K.box(a - 0.25, a, b - 0.3, b + 0.3, 5.75, 5.9, [g, g, g, lamp], g, lamp))
    a, b = CORNER[3] + GAP, 28.0
    out.append(K.box(b - 0.3, b + 0.3, a, a + 0.25, 5.75, 5.9, [g, g, lamp, g], g, lamp))
    if level < 3:                               # a floodlight's mast on the hood
        zm = zt + 1.05 + GAP
        out.append(K.bar((9.95, 10.35, zm), (9.95, 10.35, zm + 0.75), 0.07, 0.07, P("steel"), up=(1, 0, 0), sides=3))
    return out


LADDER = RS.WallLadder(RS.Eave((CORNER[1], CORNER[3]), (CORNER[0], CORNER[3]), CORNER[5], 0.0, CORNER[5], 0.0),
                       0.62, foot=ZF, lean=True)


# ================================================================== assembly
def build_lod(level):
    frames, legs = [], []
    for x in (*TRESTLES, TREE):
        got, two = trestle(x, level)
        frames += got
        if x == TRESTLES[0]:
            frames += [leg(*q, level) for q in two]
        else:
            legs += [leg(*q, level) for q in two]
    wall, *ribs = push_wall(level)
    heap = MB.Fused([pile(level), culvert(), wall] + legs)
    if level < 3:                               # loose chips lie round, the steel and the concrete in them square
        for e in heap.bm.edges:
            e.smooth = len(e.link_faces) == 2 and e.calc_face_angle(3.0) < 0.75
        heap.smooth = True
        for f in heap.bm.faces:
            f.smooth = True
    belts = [gallery(HEAD[1] + GAP, CORNER[0] - GAP, climb, STEP),
             gallery(HX1 + GAP, CORNER[0] - GAP, feeder, math.hypot(1.0, SLOPE), 1.1)]
    groups = {"ground": [slab()] + ribs, "pile": [heap], "refuse": [refuse(level)], "belts": belts,
              "trestles": frames, "houses": [house(n, level) for n in HOUSES] + bases(), "fittings": fittings(level)}
    if os.environ.get("TRIS"):
        print("TRIS", level, {k: sum(len(f.verts) - 2 for B in v for f in B.bm.faces) for k, v in groups.items()})
    kit = RS.solids([LADDER], level, PAINT)
    return MB.assemble("%s_LOD%d" % (L.ASSET, level), [B for v in groups.values() for B in v], kit)


# ==================================================================== checks
def check_layout():
    """What has to agree before any geometry is worth looking at."""
    bad = []
    for x in [HEAD[1] + 0.5 * k for k in range(33)]:
        y, z = climb(x)
        if z - float(L.height(x, y)) < 0.8:
            bad.append("the long gallery is within 0.8 m of the chips at x %.1f" % x)
    if climb(HX1)[0] - GW * STEP / 2 < HY + 0.5:
        bad.append("the long gallery meets the first house")
    if float(L.height(HX0 + 0.25, HY - 0.40)) > 0.0:
        bad.append("the pile reaches the first house")
    x0, y0, x1, y1 = L.PILE_X[0], L.PILE_Y[0], L.PILE_X[1], L.PILE_Y[1]
    for o, a in rays(0):
        r, _w = reach(o, a, 0, lambda x, y: float(L.height(x, y)) - 0.035)
        x, y = o[0] + r * math.cos(a), o[1] + r * math.sin(a)
        if not (x0 < x < x1 and y0 < y < y1):
            bad.append("the pile leaves its picture at %.2f, %.2f" % (x, y))
    _box, items = HOUSES["corner"]
    bad += RS.problems(LADDER, "the ladder", [("louvre", i.hole[0], i.hole[1]) for i in items[2]])
    if max(LADDER.eave.point(0.0, LADDER.standoff + 0.1, 0.0)[1], L.REFUSE[1] + L.REFUSE[2]) > YE:
        bad.append("something leaves the plan at the rear")
    return bad


def build_all():
    """Build every tier; the tier bookkeeping is asset_build's."""
    return BUILD.build_all(check_layout, build_lod)


# ===================================================================== facts
def facts():
    """The facts sidecar's per-asset half, in the build frame. The footprint
    is the slab, on which everything stands. A store in the open without a
    door or an occupied floor lists none."""
    return {
        "hero": False, "dwellings": 0,
        "footprint": [(0.0, 0.0), (XE, 0.0), (XE, YE), (0.0, YE)],
        "storeys": [], "doors": [], "passages": [],
    }


if __name__ == "__main__":
    BUILD.main(build_all, facts)
