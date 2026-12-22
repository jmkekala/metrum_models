# SPDX-License-Identifier: GPL-3.0-or-later

"""Deterministic rebuild of lamellitalo_poikkipaadyt, all four LOD tiers.

    python3 facade_atlas.py export                 # the textures, first
    blender --background source.blend --python build.py

A Finnish slab block of the early 2000s: three storeys of smooth pastel render
over a grey ground-storey band, under a hipped roof of orange-red tile. Two
gabled stair bays stand 0.55 m out on the street, a round light in each gable;
on the yard side three smaller gables cover a pair of balcony stacks each.

The walls are one closed ring, cut at the band's top and one storey over it so
the render can repeat in V; the lid follows the street gables. The hipped roof
is one solid with a level soffit, each cross-gable a chevron slab run into it
from outside; the exact union cuts the valleys. The yard gables' wall blocks,
the balconies with their side walls, the canopies, downpipes, fan housings,
hatch and walkway join the same union. Snow guards, hip tiles and the canopies'
posts, and from LOD2 the balconies, canopies, pipes and housings, are closed
solids that touch nothing, appended after the weld. On LOD3 the balcony stacks
are part of the wall ring. Every number shared with the atlas comes from
facade_atlas.py.
"""

import functools
import importlib
import math
import os
import sys

import bmesh

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import facade_atlas as L  # noqa: E402
importlib.reload(L)       # an interactive session must not keep a stale layout

sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "scripts"))
import asset_build  # noqa: E402
import door_floor as DF  # noqa: E402
import downpipes as DP  # noqa: E402
import model_facts  # noqa: E402
import roof_safety as RS  # noqa: E402
import shell_build as SB  # noqa: E402
from asset_build import to_object, union  # noqa: E402
from shell_build import InwardFrame, overlap, rect_poly  # noqa: E402

asset_build.check_toolchain()
TINT = (1.0, 0.88, 0.72)         # the reference lit factor, warm white
BUILD = asset_build.Asset(L.ASSET, HERE, L.VARIANTS, L.DEFAULT_VARIANT, tint=TINT)
Builder = functools.partial(SB.Builder, L.ATLAS)
PPM = L.PPM
EPS = 1e-6
GAP = 2.0 * RS.LEAN_GAP          # what stands clear of the building
BURY = 0.05                      # what runs into it

# ------------------------------------------------------------------- massing
# Front (the street) faces -Y; the ridge runs along X.
HX = L.HX
Y_MAIN, Y_BAY, Y_REAR = -4.75, -5.30, 4.80
Y_OUT = 6.22                     # the canopies' and the yard verges' reach
EX, EY = 20.20, 5.22             # the hipped roof's edge
TAN = math.tan(math.radians(30.0))
Z_EDGE = L.Z_EAVE + L.EAVE_T     # 9.90, the tiles' edge
Z_RIDGE = Z_EDGE + EY * TAN      # 12.91
Z_WALL = 9.97                    # the wall ring's lid, inside the roof
TAN_G = (12.60 - Z_EDGE) / 4.00  # the street gables' pitch, 34 degrees
VERGE_F = 5.65                   # their verge


class Gable:
    """A cross-gable: its axis *x*, the half width of its wall and of its
    roof, the pitch, and along Y its wall, its verge and how far in the wall
    block and the slab run, both ending inside the hipped roof."""

    def __init__(self, x, half, roof, tan, wall, verge, block_in, slab_in):
        self.x, self.half, self.roof, self.tan = x, half, roof, tan
        self.wall, self.verge = wall, verge
        self.block_in, self.slab_in = block_in, slab_in
        self.apex = Z_WALL + half * tan           # the wall block's
        self.ridge = Z_EDGE + roof * tan


STREET = [Gable(x, L.BAY_W / 2.0, 4.00, TAN_G, Y_BAY, -VERGE_F, 0.20, 0.30) for x in L.BAY_X]
Y_PED, Y_FIN, Y_TRAY, Y_FRONT = 6.08, 6.06, 6.03, 5.99
PED_HALF = L.FIN_X[-1] + L.FIN_T / 2.0            # flush with the outer side walls
YARD = [Gable(x, PED_HALF, 3.88, TAN, Y_PED, Y_OUT, 1.00, 0.95) for x in L.PAIR_X]
# LOD3's stacks and gable walls in one plane, the balconies' own
FAR_YARD = [Gable(x, L.PAIR_W / 2.0, 3.88, TAN, Y_TRAY, Y_OUT, 1.00, 0.95) for x in L.PAIR_X]


def roof_z(y):
    """The main slopes' surface at *y*."""
    return Z_EDGE + (EY - abs(y)) * TAN


# The ring, anticlockwise from above: name -> (p0, p1).
def _ring():
    pts, names = [(-HX, Y_MAIN)], []
    for k, g in enumerate(STREET):
        x0, x1 = g.x - g.half, g.x + g.half
        pts += [(x0, Y_MAIN), (x0, Y_BAY), (x1, Y_BAY), (x1, Y_MAIN)]
        names += [("end_a", "mid")[k], "bay%d_w" % k, "bay%d" % k, "bay%d_e" % k]
    pts += [(HX, Y_MAIN), (HX, Y_REAR), (-HX, Y_REAR)]
    names += ["end_b", "east", "rear", "west"]
    return {n: (p, q) for n, (p, q) in zip(names, SB.edges(pts))}


WALLS = _ring()
FRAMES = {n: InwardFrame(*w) for n, w in WALLS.items()}
FRONT_WALLS = ("end_a", "bay0", "mid", "bay1", "end_b")


def _items():
    out = {n: [] for n in WALLS}
    for kind, x, z in L.front_items():
        name = next(n for n in FRONT_WALLS if WALLS[n][0][0] < x < WALLS[n][1][0])
        out[name].append((kind, FRAMES[name].s_at(x), z))
    out["rear"] = [(kind, FRAMES["rear"].s_at(x), z) for kind, x, z in L.rear_items()]
    out["east"] = out["west"] = list(L.SIDE_ITEMS)
    return out


ITEMS = _items()

CANOPY_W, CANOPY_Z = 2.60, (2.70, 2.86, 3.30)     # underside, edge, at the wall
POST_X, POST_Y, POST = 1.17, Y_OUT - 0.14, 0.09

# Four pipes an eave: the outer corners, beside the bays, between the pairs.
PIPE_IN = 0.28
PIPES = [(n, DP.eave_pipe(*WALLS[n], s, L.Z_EAVE, 0.0, out)) for n, s, out in (
    ("end_a", PIPE_IN, EY + Y_MAIN), ("mid", PIPE_IN, EY + Y_MAIN),
    ("mid", L.MID_W - PIPE_IN, EY + Y_MAIN), ("end_b", L.END_W[1] - PIPE_IN, EY + Y_MAIN),
    ("rear", PIPE_IN, EY - Y_REAR), ("rear", HX - 6.60, EY - Y_REAR),
    ("rear", HX + 6.60, EY - Y_REAR), ("rear", 2.0 * HX - PIPE_IN, EY - Y_REAR))]
SHORT_PIPES = [DP.Pipe(*WALLS[n], p.s, lambda out: L.Z_EAVE - DP.BURY - GAP) for n, p in PIPES]

# Up from the attic through a hatch in the yard slope: a walkway under the
# ridge from it to the two fan housings.
HOUSINGS, HOUSE = (-6.60, 6.60), (0.70, 0.25, 1.15, 13.50)     # half x, y0, y1, top
HATCH = (-3.10, -2.30, 1.10, 1.80, 0.16)                       # x0, x1, y0, y1, up
VENTS = [(s * x, y) for x, y in ((9.2, 1.25), (8.3, 2.10), (4.4, 1.75)) for s in (-1.0, 1.0)]
VENT = (0.11, 0.55)                                            # half width, height
EAVE_R = RS.Eave(*WALLS["rear"], L.Z_EAVE, EY - Y_REAR, Z_EDGE, TAN)
EAVE_F = RS.Eave((-HX, Y_MAIN), (HX, Y_MAIN), L.Z_EAVE, EY + Y_MAIN, Z_EDGE, TAN)
WALK_END = HOUSINGS[1] - HOUSE[0] - 0.06
WALK = RS.Walkway(EAVE_R, HX - WALK_END, HX + WALK_END, 1.00 - Y_REAR)

# Snow guards on the street eave either side of each entrance; over the door
# itself the roof shows its verge, and drops nothing.
GUARDS = [(EAVE_F, HX + a, HX + b) for a, b in (
    (-19.0, -15.5), (-6.4, -2.9), (2.6, 6.1), (15.2, 19.0))]
HIP_W, HIP_H = 0.13, 0.07        # a hip tile's half width and height

# ---------------------------------------------------------------------- tiers
# ring: the surround on the wall and the opening recessed inside it; cut: one
# recess the surround's size; flush: a flat face. LOD3's walls are painted.
ITEM_MODES = ("ring", "cut", "flush")
GUARD_MODES = ((RS.GUARD_V, "box", "prism"), (RS.GUARD_V, "prism", "tetra"), None, None)
PIPE_MODES = DP.MODES[:2] + ((3, False), (3, False))
APART = 2        # from this tier on balconies, canopies, pipes and roof
                 # housings stand clear of the building


def item_mode(kind, level):
    return "ring" if kind == "entrance" and level == 1 else ITEM_MODES[level]


# ================================================================ UV mappings
def patch(name):
    return SB.uv_patch(L.PATCHES[name])


CUTS = (0.0, L.Z_BAND, L.Z_FOLD)


def wall_v(z, zm):
    """The band row at height *z* on a piece whose middle is at *zm*."""
    if zm < L.Z_BAND:
        return L.BASE_Y0 + z * L.VPPM
    z0 = L.Z_BAND if zm < L.Z_FOLD else L.Z_FOLD if zm < L.Z_GABLE else L.Z_GABLE
    return L.REN_Y0 + (z - z0) * L.VPPM


def uv_wall(fr, zm):
    return lambda co: (40.0 + fr.s_of(co) * PPM, wall_v(co.z, zm))


def uv_item(fr, kind, s_left, z_bot, flip=False):
    return SB.uv_region(fr, L.ITEM_ORIGIN[kind] + L.item_size_px(kind), s_left, z_bot, PPM,
                        flip)


def uv_far(fr, name, s0=0.0, scale=1.0, flip=False, turn=0):
    """One of the far tier's painted walls, its left edge at *s0*."""
    x, y, w, _h = L.FAR[name]

    def f(co):
        u = (fr.s_of(co) - s0) * scale * L.PPM3
        return (x + (w - u if flip else u) + turn * L.ATLAS, y + co.z * L.PPM3)
    return f


def uv_tone(co):
    """The bare wall in both its colours, for a narrow face far off."""
    x, y, w, _h = L.FAR["tone"]
    return (x + w / 2.0, y + co.z * L.PPM3)


def uv_tiles(down, along):
    """Tiles, V running down from a ridge: *down* and *along* give metres."""
    return lambda co: ((along(co) + 24.0) * PPM,
                       L.ROOF_Y0 + L.ROOF_H - down(co) * L.ROOF_PPM)


def uv_eave(along):
    return lambda co: ((along(co) + 24.0) * PPM, L.FASC_Y0 + (co.z - L.Z_EAVE) * PPM)


# ====================================================================== walls
def rects(kind, s, z):
    return SB.item_rects(L.OPENINGS[kind], s, z)


def octagon(r):
    """The octagon inside a square rectangle, anticlockwise."""
    s, z, h = (r[0] + r[1]) / 2.0, (r[2] + r[3]) / 2.0, (r[1] - r[0]) / 2.0
    return SB.circle(s, z, h / math.cos(math.pi / 8.0), 8)


def flipped(name, kind, s):
    """A pair's two balcony units are mirrored, the doors toward the middle."""
    if name != "rear" or not kind.startswith("bal"):
        return False
    x = HX - s
    g = min(L.PAIR_X, key=lambda p: abs(p - x))
    return L.balcony_flip(0 if x > g else 1)


def build_item(B, fr, name, kind, s, z, mode):
    """Faces for one opening; returns the outline it leaves in the wall."""
    outer, inner = rects(kind, s, z)
    (ol, orr, ob, ot), (il, ir, ib, it) = outer, inner
    fn = uv_item(fr, kind, ol, ob, flipped(name, kind, s))
    depth = L.REVEAL_DEPTH.get(kind, L.REVEAL_DEFAULT)
    rev, sill = patch("reveal"), patch("sill")
    if kind == "round":
        out, hole = octagon(outer), octagon(inner)
        if mode == "flush":                       # six sides, inside the surround
            out = SB.circle(s, (ob + ot) / 2.0, (orr - ol) / 2.0, 6)
            B.face([fr.P(*p) for p in out], fn)
        elif mode == "cut":
            SB.recess(B, fr, out, 0.0, depth, fn, rev)
        else:
            for k in range(8):
                j = (k + 1) % 8
                B.face([fr.P(*p) for p in (out[k], out[j], hole[j], hole[k])], fn)
            SB.recess(B, fr, hole, 0.0, depth, fn, rev)
        return out
    out = rect_poly(outer)
    if mode == "flush":
        B.face([fr.P(*p) for p in out], fn)
        return out
    if mode == "cut":
        SB.recess(B, fr, out, 0.0, depth, fn, [sill, rev, rev, rev])
        return out
    foot = []                                     # the nosing's corner, at grade
    if kind == "entrance":
        DF.recess(B, fr, inner, 0.0, depth, fn, rev, L.FLOOR)
        foot = [DF.T]
    else:
        SB.recess(B, fr, rect_poly(inner), 0.0, depth, fn, [sill, rev, rev, rev])
    B.face([fr.P(*p) for p in [(ol, ob), (il, ib)] + [(il, f) for f in foot]
            + [(il, it), (ol, ot)]], fn)
    B.face([fr.P(*p) for p in [(ir, ib), (orr, ob), (orr, ot), (ir, it)]
            + [(ir, f) for f in foot]], fn)
    B.face([fr.P(*p) for p in [(il, it), (ir, it), (orr, ot), (ol, ot)]], fn)
    if ob < ib - EPS:
        B.face([fr.P(*p) for p in [(ol, ob), (orr, ob), (ir, ib), (il, ib)]], fn)
    return out


def build_wall(B, name, level):
    """One elevation: a region for each layer, no opening crossing a cut."""
    fr = FRAMES[name]
    placed = [build_item(B, fr, name, *it, item_mode(it[0], level)) for it in ITEMS[name]]
    gable = STREET[int(name[3])] if name in ("bay0", "bay1") else None
    layers = list(zip(CUTS, CUTS[1:] + ((L.Z_GABLE if gable else Z_WALL),)))
    for lo, hi in layers:
        here = [p for p in placed if lo - EPS < p[0][1] < hi]
        out = [(0.0, lo)]
        for p in sorted(q for q in here if q[0][1] < EPS and lo < EPS):
            out += [p[0], p[3], p[2], p[1]]       # an entrance notches the foot
        out += [(fr.L, lo), (fr.L, hi), (0.0, hi)]
        # a bay's sides carry the corner its gable starts at
        if hi == Z_WALL and name.endswith("_w"):
            out.insert(-2, (fr.L, L.Z_GABLE))
        elif hi == Z_WALL and name.endswith("_e"):
            out.append((0.0, L.Z_GABLE))
        SB.fill_region(B, fr, SB.dedupe(out), [p for p in here if p[0][1] > EPS],
                       uv_wall(fr, (lo + hi) / 2.0))
    if gable:
        lo = L.Z_GABLE
        out = [(0.0, lo), (fr.L, lo), (fr.L, Z_WALL), (fr.L / 2.0, gable.apex), (0.0, Z_WALL)]
        SB.fill_region(B, fr, out, [p for p in placed if p[0][1] > lo], uv_wall(fr, lo + 0.1))


def lid(B, gables, joints=()):
    """The ring's lid: level, and up under each gable back to its block's end.
    *joints* are the plan points where two painted walls meet on a straight
    run, so the lid shares their corner."""
    fn = patch("blank")
    ring = []
    for g in [g for g in gables if g.wall < 0.0]:
        ring += [(g.x - g.half, Y_MAIN), (g.x - g.half, g.block_in),
                 (g.x + g.half, g.block_in), (g.x + g.half, Y_MAIN)]
    ring = [(-HX, Y_MAIN)] + ring + [(HX, Y_MAIN), (HX, Y_REAR)]
    for g in sorted((g for g in gables if g.wall > 0.0), key=lambda g: -g.x):
        ring += [(g.x + g.half, Y_REAR), (g.x + g.half, g.block_in),
                 (g.x - g.half, g.block_in), (g.x - g.half, Y_REAR)]
    ring.append((-HX, Y_REAR))
    out = []
    for (xa, ya), (xb, yb) in SB.edges(ring):
        mids = [q for q in joints if abs(ya - yb) < EPS and abs(q[1] - ya) < EPS
                and min(xa, xb) < q[0] < max(xa, xb)]
        out += [(xa, ya)] + sorted(mids, reverse=xb < xa)
    B.face([(x, y, Z_WALL) for x, y in out], fn)
    for g in gables:
        ym = Y_MAIN if g.wall < 0.0 else Y_REAR
        for sgn in (-1.0, 1.0):
            x = g.x + sgn * g.half
            B.face([(x, ym, Z_WALL), (x, g.wall, Z_WALL), (g.x, g.wall, g.apex),
                    (g.x, g.block_in, g.apex), (x, g.block_in, Z_WALL)], fn)
        B.face([(g.x - g.half, g.block_in, Z_WALL), (g.x + g.half, g.block_in, Z_WALL),
                (g.x, g.block_in, g.apex)], fn)


def body(level):
    """The walls as one closed solid, its lid buried in the roof."""
    B = Builder()
    if level < 3:
        for name in WALLS:
            build_wall(B, name, level)
        lid(B, STREET)
    else:
        far_walls(B)
        mid = (WALLS["mid"][0][0] + WALLS["mid"][1][0]) / 2.0
        lid(B, STREET + FAR_YARD, [(mid, Y_MAIN), (-6.60, Y_REAR), (6.60, Y_REAR)])
    SB.close_solid(B, patch("blank"), count=1)
    return B


def far_walls(B):
    """The last tier's ring: painted walls, the balcony stacks part of it."""
    def quad(fr, a, b, uv):
        B.face([fr.P(a, 0.0), fr.P(b, 0.0), fr.P(b, Z_WALL), fr.P(a, Z_WALL)], uv)

    def gabled(fr, g, uv):
        B.face([fr.P(0.0, 0.0), fr.P(fr.L, 0.0), fr.P(fr.L, Z_WALL),
                fr.P(fr.L / 2.0, g.apex), fr.P(0.0, Z_WALL)], uv)
    for name, fr in FRAMES.items():
        if name in ("bay0", "bay1"):
            gabled(fr, STREET[int(name[3])], uv_far(fr, "bay"))
        elif name.startswith("bay"):
            quad(fr, 0.0, fr.L, uv_tone)
        elif name.startswith("end"):              # both on the wider end's artwork
            quad(fr, 0.0, fr.L, uv_far(fr, "end", scale=L.END_W[1] / fr.L))
        elif name == "mid":
            h = fr.L / 2.0
            quad(fr, 0.0, h, uv_far(fr, "mid"))
            # mirrored, and one turn of the atlas on: with continuous UVs the
            # coplanar cleanup would merge the halves into one bare quad
            quad(fr, h, fr.L, uv_far(fr, "mid", h, flip=True, turn=1))
        elif name != "rear":
            quad(fr, 0.0, fr.L, uv_far(fr, "side"))
    fr, w = FRAMES["rear"], L.GAP_W
    s = 0.0
    for g in sorted(FAR_YARD, key=lambda g: -g.x):
        a, b = fr.s_at(g.x + g.half), fr.s_at(g.x - g.half)
        for k in range(int(round((a - s) / w))):
            quad(fr, s + k * w, s + (k + 1) * w, uv_far(fr, "gap", s + k * w))
        x1, x0 = g.x + g.half, g.x - g.half
        quad(InwardFrame((x1, Y_REAR), (x1, Y_TRAY)), 0.0, Y_TRAY - Y_REAR, uv_tone)
        front = InwardFrame((x1, Y_TRAY), (x0, Y_TRAY))
        gabled(front, g, uv_far(front, "stack"))
        quad(InwardFrame((x0, Y_TRAY), (x0, Y_REAR)), 0.0, Y_TRAY - Y_REAR, uv_tone)
        s = b
    quad(fr, s, fr.L, uv_far(fr, "gap", s))


# ======================================================================= roof
def main_roof():
    """The hipped roof as one solid on a level soffit."""
    B = Builder()
    k = math.sqrt(1.0 + TAN * TAN)
    o = [(-EX, -EY), (EX, -EY), (EX, EY), (-EX, EY)]
    ra, rb = (-(EX - EY), 0.0, Z_RIDGE), (EX - EY, 0.0, Z_RIDGE)
    zb, zt = L.Z_EAVE, Z_EDGE
    along = (lambda co: co.x, lambda co: co.y, lambda co: 7.0 - co.x, lambda co: 5.0 - co.y)
    for i in range(4):
        p, q = o[i], o[(i + 1) % 4]
        B.face([p + (zb,), q + (zb,), q + (zt,), p + (zt,)], uv_eave(along[i]))
    e = [p + (zt,) for p in o]
    B.face([e[0], e[1], rb, ra], uv_tiles(lambda co: abs(co.y) * k, along[0]))
    B.face([e[2], e[3], ra, rb], uv_tiles(lambda co: abs(co.y) * k, along[2]))
    for i, pts in ((1, [e[1], e[2], rb]), (3, [e[3], e[0], ra])):
        B.face(pts, uv_tiles(lambda co: max(0.0, abs(co.x) - (EX - EY)) * k, along[i]))
    B.face([p + (zb,) for p in reversed(o)], patch("soffit"))
    return B


def chevron(g):
    """A cross-gable's roof slab, from its verge into the hipped roof."""
    B = Builder()
    k = math.sqrt(1.0 + g.tan ** 2)
    h, t = g.roof, L.EAVE_T
    zb, za = L.Z_EAVE, L.Z_EAVE + h * g.tan
    sec = [(-h, zb), (0.0, za), (h, zb), (h, zb + t), (0.0, za + t), (-h, zb + t)]
    ya, yb = g.verge, g.slab_in

    # U runs one way along each slope, so their laps never mirror
    left = uv_tiles(lambda co: abs(co.x - g.x) * k, lambda co: co.y)
    right = uv_tiles(lambda co: abs(co.x - g.x) * k, lambda co: 9.0 - co.y)
    fns = [patch("soffit"), patch("soffit"), uv_eave(lambda co: co.y), right, left,
           uv_eave(lambda co: 9.0 - co.y)]
    for i in range(6):
        (xa, z0), (xb, z1) = sec[i], sec[(i + 1) % 6]
        B.face([(g.x + xa, ya, z0), (g.x + xa, yb, z0), (g.x + xb, yb, z1),
                (g.x + xb, ya, z1)], fns[i])

    def barge(co):
        d = abs(co.x - g.x)
        return ((d * k + 4.0) * PPM,
                L.BARGE_Y0 + (co.z - (za - d * g.tan)) / t * L.BARGE_H)
    for y, fn in ((ya, barge), (yb, patch("blank"))):
        for half in ([0, 1, 4, 5], [1, 2, 3, 4]):
            B.face([(g.x + sec[j][0], y, sec[j][1]) for j in half], fn)
    return B


def pediment(g):
    """A yard gable's wall over its balconies, back into the hipped roof."""
    B = Builder()
    z0, zw = L.Z_PED, Z_WALL
    sec = [(-g.half, z0), (g.half, z0), (g.half, zw), (0.0, g.apex), (-g.half, zw)]

    def front(co):
        return ((60.0 - co.x) * PPM, L.REN_Y0 + (co.z - z0) * L.VPPM)

    def side(co):
        return ((60.0 + co.y) * PPM, L.REN_Y0 + (co.z - z0) * L.VPPM)
    fns = [patch("ceiling"), side, patch("blank"), patch("blank"), side]
    for i in range(5):
        (xa, za), (xb, zb) = sec[i], sec[(i + 1) % 5]
        B.face([(g.x + xa, g.wall, za), (g.x + xb, g.wall, zb), (g.x + xb, g.block_in, zb),
                (g.x + xa, g.block_in, za)], fns[i])
    B.face([(g.x + x, g.wall, z) for x, z in sec], front)
    B.face([(g.x + x, g.block_in, z) for x, z in sec], patch("blank"))
    return B


def on_slope(x0, x1, y0, y1, top, sink, sides, cap):
    """A box on the yard slope: its foot follows the tiles, *sink* under them
    (negative: clear of them); *top* is a height, or metres off the tiles."""
    B = Builder()
    ring = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    lo = [(x, y, roof_z(y) - sink) for x, y in ring]
    hi = [(x, y, top if top > 5.0 else roof_z(y) + top) for x, y in ring]
    for k in range(4):
        n = (k + 1) % 4
        B.face([lo[k], lo[n], hi[n], hi[k]], sides)
    B.face(hi, cap)
    B.face(lo[::-1], patch("blank"))
    return B


def housing(x, level):
    """A roof fan's housing beside the ridge, louvred to both slopes."""
    hx, y0, y1, zt = HOUSE
    u, v, w, h = L.LOUVRE

    def side(co):
        # the ends take the plain sheet at the region's foot
        return (u + (co.x - x + hx) * PPM,
                v + h - min(zt - co.z, 0.80) * PPM)
    sink = 0.10 if level < APART else -GAP
    B = on_slope(x - hx, x + hx, y0, y1, zt, sink, side, patch("cap"))
    for f in B.bm.faces:
        if abs(f.normal.x) > 0.5 or f.calc_center_median().x in (x - hx, x + hx):
            B.set_uv(f, patch("metal"))
    return B


def hatch(level):
    x0, x1, y0, y1, up = HATCH
    return on_slope(x0, x1, y0, y1, up, 0.10 if level < APART else -GAP, patch("metal"),
                    patch("cap"))


def far_walkway():
    """The walkway's plank for the far tiers, a wedge clear of everything."""
    y1 = Y_REAR + WALK.out_lo
    y0, z = Y_REAR + WALK.out_hi, WALK.z_top
    B, fn = Builder(), patch("metal")
    sec = [(y0, z), (y1, z), (y1, z - 0.10)]
    for i in range(3):
        (ya, za), (yb, zb) = sec[i], sec[(i + 1) % 3]
        B.face([(-WALK_END, ya, za), (WALK_END, ya, za), (WALK_END, yb, zb),
                (-WALK_END, yb, zb)], fn)
    for x in (-WALK_END, WALK_END):
        B.face([(x, y, zz) for y, zz in sec], fn)
    return B


def vent(x, y):
    r, h = VENT
    return on_slope(x - r, x + r, y - r, y + r, roof_z(y) + h, 0.10, patch("vent"), patch("metal"))


def hip_tiles(level):
    """The hips' tiles: a low tent of tile along each hip, clear of the roof."""
    out, d, drop = [], HIP_W / math.sqrt(2.0), HIP_W / math.sqrt(2.0) * TAN

    def fn(_co):                                  # one tile's face, deep in the roof
        return (300.5, L.ROOF_Y0 + 131.0)         # band, so no mip pales it
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            B = Builder()
            rings = []
            for t in (0.12, EY - 0.10):           # from the eave's corner inward
                x, y, z = sx * (EX - t), sy * (EY - t), Z_EDGE + t * TAN
                rings.append([(x + sx * d, y - sy * d, z - drop + GAP), (x, y, z + HIP_H),
                              (x - sx * d, y + sy * d, z - drop + GAP), (x, y, z + GAP)])
            for k in range(4):
                n = (k + 1) % 4
                B.face([rings[0][k], rings[0][n], rings[1][n], rings[1][k]], fn)
            for r in rings:                       # each end folds along the hip
                B.face([r[0], r[1], r[3]], fn)
                B.face([r[1], r[2], r[3]], fn)
            out.append((B, "tmp_hip"))
    return out


# ================================================================ projections
def canopy(x, level):
    """The small tiled lean-to over one street door."""
    B = Builder()
    hw = CANOPY_W / 2.0
    zu, ze, zw = CANOPY_Z
    k = math.hypot(Y_OUT + Y_BAY, zw - ze) / (Y_OUT + Y_BAY)
    ya, yb = -Y_OUT, Y_BAY + (BURY if level < APART else -GAP)
    zb = zw + (zw - ze) / (Y_OUT + Y_BAY) * (yb - Y_BAY)
    tiles = uv_tiles(lambda co: (Y_BAY - co.y) * k + 0.4, lambda co: co.x)

    def edge(co):
        return ((co.x + 24.0) * PPM, L.FASC_Y0 + L.FASC_H - (ze - co.z) * PPM)
    if level >= APART:
        sec, fns = [(ya, zu), (yb, zu), (yb, zb)], [patch("canopy_under"), patch("blank"), tiles]
    else:
        sec = [(ya, zu), (yb, zu), (yb, zb), (ya, ze)]
        fns = [patch("canopy_under"), patch("blank"), tiles, edge]
    n = len(sec)
    for i in range(n):
        (y0, z0), (y1, z1) = sec[i], sec[(i + 1) % n]
        B.face([(x - hw, y0, z0), (x + hw, y0, z0), (x + hw, y1, z1), (x - hw, y1, z1)], fns[i])
    for x_ in (x - hw, x + hw):
        B.face([(x_, y, z) for y, z in sec], patch("post"))
    return B


def posts(x):
    """The canopy's two steel posts, a hair under it."""
    r = POST / 2.0
    return [(SB.box(Builder(), x + s - r, x + s + r, -POST_Y - r, -POST_Y + r, 0.0,
                    CANOPY_Z[0] - GAP, patch("post"), patch("post"), patch("post")), "tmp_post")
            for s in (-POST_X, POST_X)]


def fin(x, level):
    """A balcony stack's side wall, in the walls' two colours."""
    x0, x1 = x - L.FIN_T / 2.0, x + L.FIN_T / 2.0
    if level >= APART:                            # a wedge, its edge at the wall
        return SB.prism(Builder(), [(x, Y_REAR + GAP), (x1, Y_FIN), (x0, Y_FIN)], 0.0,
                        L.Z_PED - GAP, uv_tone, patch("blank"), patch("blank"))
    B = Builder()
    ring = [(x0, Y_REAR - BURY), (x1, Y_REAR - BURY), (x1, Y_FIN), (x0, Y_FIN)]
    zs = CUTS + (L.Z_PED + BURY,)
    for lo, hi in zip(zs, zs[1:]):
        def side(co, zm=(lo + hi) / 2.0):
            return ((co.x + co.y + 40.0) * PPM, wall_v(co.z, zm))
        for k in range(4):
            p, q = ring[k], ring[(k + 1) % 4]
            B.face([p + (lo,), q + (lo,), q + (hi,), p + (hi,)], side)
    B.face([p + (zs[-1],) for p in ring], patch("blank"))
    B.face([p + (0.0,) for p in reversed(ring)], patch("blank"))
    return B


def tray(x, zf, level):
    """One balcony between its side walls: a slab whose pale edge stands out
    under a dark front. From LOD2 a box, its top painted as the floor seen
    over the front."""
    B = Builder()
    fx, fy, _w, _h = L.FRONT
    half = L.TRAY_W / 2.0
    zb, zt = zf - L.BALC_SLAB, zf + L.BALC_H

    def front(co):
        return (fx + min(max(x + half - co.x, 0.0), L.TRAY_W) * PPM, fy + (co.z - zb) * PPM)
    if level >= APART:
        x0, x1, ya, yb = x - half + GAP, x + half - GAP, Y_REAR + GAP, Y_TRAY - 0.01
        tx, ty, _w, _h = L.BALC_TOP

        def top(co):
            return (tx + (co.x - x0) * L.TOP_PPM, ty + (yb - co.y) * L.TOP_PPM)
        side = patch("inner")
        return SB.box(B, x0, x1, ya, yb, zb, zt, [patch("blank"), side, front, side], top,
                      patch("slab"))
    x0, x1, ya, yi = x - half - 0.03, x + half + 0.03, Y_REAR - BURY, Y_FRONT - 0.06
    slab, inner, rail = patch("slab"), patch("inner"), patch("rail")
    if level == 0:
        sec = [(ya, zb), (Y_TRAY, zb), (Y_TRAY, zf), (Y_FRONT, zf), (Y_FRONT, zt), (yi, zt),
               (yi, zf), (ya, zf)]
        fns = [slab, front, slab, front, rail, inner, patch("pave"), patch("blank")]
        ends = ((0, 1, 2, 3, 6, 7), (3, 4, 5, 6))
    else:
        sec = [(ya, zb), (Y_TRAY, zb), (Y_TRAY, zt), (yi, zt), (yi, zf), (ya, zf)]
        fns = [slab, front, rail, inner, patch("pave"), patch("blank")]
        ends = ((0, 1, 4, 5), (1, 2, 3, 4))
    n = len(sec)
    for i in range(n):
        (y0, z0), (y1, z1) = sec[i], sec[(i + 1) % n]
        B.face([(x0, y0, z0), (x1, y0, z0), (x1, y1, z1), (x0, y1, z1)], fns[i])
    for x_ in (x0, x1):
        for e in ends:
            B.face([(x_,) + sec[j] for j in e], patch("blank"))
    return B


def balconies(level):
    out = [(fin(g.x + d, level), "tmp_fin") for g in YARD for d in L.FIN_X]
    return out + [(tray(g.x + d, z, level), "tmp_tray")
                  for g in YARD for d in L.STACK_X for z in L.FLOORS]


# =================================================================== assembly
def build_lod(level):
    near = level < APART
    paint = RS.Paint(L.ATLAS, strip=L.PIPE_STRIP)
    parts = [(main_roof(), "tmp_roof")] + [(chevron(g), "tmp_gable") for g in STREET + YARD]
    if level < 3:
        parts += [(pediment(g), "tmp_pediment") for g in YARD]
    fitted = DP.solids([p for _n, p in PIPES] if near else SHORT_PIPES, *PIPE_MODES[level],
                       L.PIPE_STRIP, L.ATLAS)
    fitted += [(canopy(x, level), "tmp_canopy") for x in L.BAY_X]
    fitted += [(housing(x, level), "tmp_housing") for x in HOUSINGS]
    fitted.append((hatch(level), "tmp_hatch"))
    if level < 3:
        fitted += balconies(level)
    if near:                                      # LOD2 has no triangles left for these
        fitted += [(vent(*v), "tmp_vent") for v in VENTS]
    loose = []
    if near:
        parts += fitted + RS.solids([WALK], level, paint)
    else:
        loose += fitted + [(far_walkway(), "tmp_walkway")]
    obj = union(to_object(body(level), "tmp_body"),
                [to_object(B, name) for B, name in parts], snap=asset_build.SNAP)
    obj.name = "{}_LOD{}".format(L.ASSET, level)
    obj.data.name = obj.name + "_mesh"
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=1e-4)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    # merge the coplanar splits the regions and the boolean left; UV seams stay
    bmesh.ops.dissolve_limit(bm, angle_limit=0.001, verts=bm.verts[:],
                             edges=bm.edges[:], delimit={'UV', 'MATERIAL'})
    bm.to_mesh(obj.data)
    bm.free()
    if near:
        loose += hip_tiles(level)
        for x in L.BAY_X:
            loose += posts(x)
    for B, _name in loose:
        bmesh.ops.recalc_face_normals(B.bm, faces=B.bm.faces[:])
    loose += RS.snow_guards(GUARDS, GUARD_MODES[level],
                            RS.Paint(L.ATLAS, patch=SB.patch_centre(L.PATCHES["guard"])))
    RS.append(obj, loose, check=True)
    return obj


# ===================================================================== checks
# The plot this block takes over from an older one: its half plan and its
# street doors, in the exported frame (x, z) relative to the pivot.
OLD_HALF = (20.34, 6.225)
OLD_DOORS = ((-11.19, 5.325), (10.41, 5.325))
DOOR_TOL = 0.30


def limit_problems(doors, half):
    """*doors* and the *half* plan against the old ones; prints the
    differences."""
    bad = []
    for (x, z), (ox, oz) in zip(doors, OLD_DOORS):
        print("LIMIT door x %.4f z %.4f: dx %+.4f dz %+.4f (at most %.2f)"
              % (x, z, x - ox, z - oz, DOOR_TOL))
        if max(abs(x - ox), abs(z - oz)) > DOOR_TOL:
            bad.append("the door at %.2f is off its old place" % x)
    print("LIMIT half plan %.4f x %.4f within %.4f x %.4f" % (tuple(half) + OLD_HALF))
    if half[0] > OLD_HALF[0] or half[1] > OLD_HALF[1]:
        bad.append("the plan leaves the old bounds")
    return bad


def check_layout():
    """The constraints that are invisible in the numbers and plain once
    rendered; a list of what is wrong."""
    p = limit_problems([(x, -Y_BAY) for x in L.BAY_X], (EX, Y_OUT))
    if not max(VERGE_F, Y_PED, POST_Y) < Y_OUT:
        p.append("something reaches past the canopies and the yard verges")
    for g in STREET + YARD:
        if g.ridge > roof_z(g.slab_in) - 0.05 or g.apex > roof_z(g.block_in) - 0.05:
            p.append("the gable at %.2f comes out of the other slope" % g.x)
        under = L.Z_EAVE + (g.roof - g.half) * g.tan
        if not under + 0.05 < Z_WALL < under + L.EAVE_T - 0.05:
            p.append("the gable wall at %.2f does not end inside its roof" % g.x)
    if not Z_WALL < Z_EDGE + (EX - HX) * TAN - 0.05:
        p.append("the walls run through the roof")
    # each end section on its own module, no window squeezed at a corner
    for name in FRONT_WALLS:
        length = FRAMES[name].L
        edge = [rects(k, s, z)[0] for k, s, z in ITEMS[name]]
        left, right = min(r[0] for r in edge), length - max(r[1] for r in edge)
        if min(left, right) < 0.50 or abs(left - right) > 1e-3:
            p.append("%s: windows stand %.2f and %.2f off its corners" % (name, left, right))
    spans = {n: [] for n in WALLS}
    for name, items in ITEMS.items():
        rs = [(k, rects(k, s, z)[0]) for k, s, z in items]
        spans[name] = [(k, r[0], r[1]) for k, r in rs]
        for i, (ka, a) in enumerate(rs):
            if any(a[2] + EPS < z < a[3] - EPS for z in CUTS[1:] + (L.Z_GABLE,)):
                p.append("%s: %s at %.2f crosses a cut" % (name, ka, a[0]))
            for kb, b in rs[i + 1:]:
                if overlap(a, b, 0.10):
                    p.append("%s: %s and %s overlap at %.2f" % (name, ka, kb, a[0]))
    rear = FRAMES["rear"]
    for g in YARD:
        spans["rear"].append(("balcony stack", rear.s_at(g.x + g.half), rear.s_at(g.x - g.half)))
    for name, pipe in PIPES:
        p += DP.problems(pipe, "the %s downpipe at %.2f" % (name, pipe.s), spans[name])
    door, low = rects("entrance", 0.0, 0.0)[0][3], rects("stair", 0.0, L.STAIR_SILLS[0])[0][2]
    if not door < CANOPY_Z[0] or not CANOPY_Z[2] < min(low, L.Z_BAND - 0.08):
        p.append("a canopy does not fit between its door and the band's moulding")
    # the hatch and the vents on the open slope, clear of the gables' valleys
    x0, x1, y0, y1, _up = HATCH
    marks = [(x0, y1), (x1, y1)] + [(x, y + VENT[0]) for x, y in VENTS]
    for x, y in marks:
        if any(abs(x - g.x) < y - (EY - g.roof) + 0.30 for g in YARD):
            p.append("a roof fitting at %.2f, %.2f stands in a valley" % (x, y))
    if y0 < Y_REAR + WALK.out_lo + 0.05:
        p.append("the hatch opens against the walkway")
    p += DF.problems(L.FLOOR, "a street door", rects("entrance", 0.0, 0.0)[1],
                     L.REVEAL_DEPTH["entrance"])
    return p


def build_all():
    return BUILD.build_all(check_layout, build_lod)


# ====================================================================== facts
def facts():
    """The sidecar's per-asset half, in the build frame. The street doors open
    into a stair hall at grade, 0.60 m under the first storey, the rise being
    indoors, so they open to no listed storey. The footprint is the wall ring
    with its two bays; the balconies, their side walls and the canopies count
    in neither it nor the storeys."""
    piv = BUILD.pivot
    lo, hi = asset_build.plan_box(BUILD.lod(0))
    bad = limit_problems([(x - piv[0], -(Y_BAY - piv[1])) for x in L.BAY_X],
                         [max(abs(lo[i]), abs(hi[i])) for i in (0, 1)])
    if bad:
        raise ValueError("; ".join(bad))
    area = 2.0 * HX * (Y_REAR - Y_MAIN) + 2.0 * L.BAY_W * (Y_MAIN - Y_BAY)
    return {
        "hero": False,
        "dwellings": 6 * len(L.FLOORS),
        "footprint": [w[0] for w in WALLS.values()],
        "storeys": [(z, area) for z in L.FLOORS],
        "doors": [model_facts.wall_door(name, "entrance", *WALLS[wall], L.BAY_W / 2.0, 0.0,
                                        L.LEAF_W, L.LEAF_H, main=name == "stair_a")
                  for name, wall in (("stair_a", "bay0"), ("stair_b", "bay1"))],
    }


def render_views(out_dir, level=0, res=(1600, 1000)):
    """The working views CLAUDE.md asks for before export, and more at eye
    level; not committed."""
    return SB.render_views(BUILD, out_dir, level, res, figures=((-8.6, -7.4), (-6.0, 8.4)),
                           views=(
        SB.AERIAL, SB.AERIAL_REAR,
        SB.look("eye_front", (7.0, -26.0, 1.7), (-4.0, -5.3, 5.4), 28.0),
        SB.look("eye_rear", (-9.0, 25.0, 1.7), (3.0, 5.0, 5.4), 28.0),
        SB.look("entrance", (-6.4, -14.5, 1.7), (-10.6, -5.3, 4.0), 30.0),
        SB.look("balconies", (-6.5, 17.5, 5.5), (-0.6, 5.0, 5.4), 32.0),
        SB.look("valley", (-24.0, -17.0, 18.0), (-12.0, -2.0, 11.0), 45.0)))


if __name__ == "__main__":
    BUILD.main(build_all, facts)
