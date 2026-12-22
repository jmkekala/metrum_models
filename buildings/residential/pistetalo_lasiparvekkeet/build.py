# SPDX-License-Identifier: GPL-3.0-or-later

"""Deterministic rebuild of pistetalo_lasiparvekkeet, all four LOD tiers.

    python3 facade_atlas.py export                       # the textures first
    blender --background source.blend --python build.py  # build, export, render

A composite Finnish point block of 1998-2008, eight storeys on a cross-shaped
plan: a white bay in the middle of the street and yard fronts, coloured
shoulders behind it, and in each of the four notches a stack of glazed
balconies in blue-green panels between white slab edges, standing on posts
over open ground. The eighth storey is set back all round behind a parapet,
under one thin sheet plate that tilts along the front.

Walls, parapet, roof terrace and the set-back storey are one closed solid,
cut at the floors. The plate and the balcony stacks are unioned into it on
the near tiers and stand clear of it by a hair on the far ones; posts and roof
fittings touch nothing. Every number shared with the atlas comes from
facade_atlas.py.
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
PPM, EPS, GAP, BURY = L.PPM, 1e-6, 0.0015, 0.10

# ------------------------------------------------------------------- massing
# Front (the street) faces -Y.
BX, BY = L.W_BAY / 2.0, L.W_SIDE / 2.0 + L.W_RETURN       # the bay: 5.40, 8.90
SX, SY = BX + L.W_SHOULDER, L.W_SIDE / 2.0                # the shoulders: 10.80, 7.30
RIM = 0.25                                        # the parapet's thickness
OUT = 0.04                                        # the slabs' edges, off the walls
OVERSAIL = 0.90                                   # the plate, past the set-back walls
PX, PY = SX - L.SET_BACK + OVERSAIL, BY - L.SET_BACK + OVERSAIL       # 10.20, 8.30
PLATE_Z, PLATE_T = (24.30, 25.40), 0.25           # its top at the two ends; upright
TILT = (PLATE_Z[1] - PLATE_Z[0]) / (2.0 * PX)     # 1 : 18.5
REVEAL = 0.14
STACK_X = SX - L.STACK_W                          # 6.00: a stack's inner side
POST_R, POSTS = 0.11, ((SX - 0.36, BY - 0.36), (STACK_X + 0.36, BY - 0.36))

# On the plate: x0, x1, y0, y1, height. The air handling's housing, the hatch,
# and two plain flues.
HOUSING = (-1.6, 1.2, 0.4, 2.0, 0.75)
HATCH = (2.4, 3.3, -0.4, 0.5, 0.20)
FLUES = ((-4.6, -3.2), (4.9, 3.4))
FLUE = (0.16, 0.55)


def cross(d=0.0):
    """The plan, counter-clockwise from the bay's front left corner, *d*
    inside the walls."""
    a, b, c, e = BX - d, BY - d, SX - d, SY - d
    return [(-a, -b), (a, -b), (a, -e), (c, -e), (c, e), (a, e),
            (a, b), (-a, b), (-a, e), (-c, e), (-c, -e), (-a, -e)]


# the walls in cross()'s order
NAMES = ("front", "return", "shoulder", "east", "shoulder", "return",
         "rear", "return", "shoulder", "west", "shoulder", "return")
WHITE = ("front", "return", "rear")


def under(x):
    """The plate's underside at *x*."""
    return PLATE_Z[0] + (x + PX) * TILT - PLATE_T


# ---------------------------------------------------------------------- tiers
WINDOW_MODE = ("recess", "recess", "far", "far")
SLOT_MODE = ("recess", "flat", "far", "far")
LOGGIA_MODE = ("tray", "well", "well", None)      # None: painted on the wall
INSETS = ((0.0, 0.06, 0.11), (0.0, 0.08, 0.08), (0.0, 0.08, 0.08), None)
POST_SIDES = (12, 6, 4, 4)
APART = 2        # from this tier on plate and stacks stand clear of the walls


# ================================================================ UV mappings
def patch(name):
    return SB.uv_patch(L.PATCHES[name])


def region(fr, name, s0, z0, flip=False):
    return SB.uv_region(fr, L.REGIONS[name], s0, z0, PPM, flip)


def uv_band(fr, name, z0):
    """The wall's storey band, or the plinth's, from its foot at *z0*. The
    white one's joints fall 2 m either side of a front's middle."""
    if z0 is None:
        return lambda co: ((fr.s_of(co) + 1.0) * PPM, L.PLINTH_Y0 + co.z * PPM)
    y0 = L.WHITE_Y0 if name in WHITE else L.REN_Y0
    shift = 16.0 - 3.4 if name in ("front", "rear") else 1.0
    return lambda co: ((fr.s_of(co) + shift) * PPM, y0 + (co.z - z0) * PPM)


def uv_far(fr, name, z0):
    x, y, _w, _h = L.FAR[name]
    return SB.uv_region(fr, (x, y, 0, 0), 0.0, z0, L.PPF)


# ====================================================================== walls
def rect(s, z, size):
    w, h = size
    return (s - w / 2.0, s + w / 2.0, z, z + h)


def openings(items, floor, k=0):
    """((region, flipped), rectangle) of a storey's *items*, those of storey
    *k* varied so that no two floors in a row show the same rooms."""
    out = []
    for i, (kind, s) in enumerate(items):
        sill = {"slot": L.SLOT_SILL, "terrace": L.TERRACE_SILL}.get(kind, L.SILL)
        name, flip = kind, (i + k) % 2 == 1 and kind != "slot"
        if kind == "pair":
            name, flip = ("pair_a", "pair_b")[(i + k) % 2], False
        out.append(((name, flip), rect(s, floor + sill, L.OPENINGS[name])))
    return out


def add_openings(B, fr, items, level, white):
    for (name, flip), r in items:
        mode = SLOT_MODE if name == "slot" else WINDOW_MODE
        EF.item(B, fr, r, REVEAL if mode[level] == "recess" else 0.0,
                region(fr, name, r[0], r[2], flip),
                [patch("sill")] + [patch("reveal" if white else "reveal_ren")] * 3)


def runs(name, z, level):
    """The wall's stretches beside the loggias' slot, at height *z*."""
    n = InwardFrame(*wall_ends(NAMES.index(name))).L
    if name != "east" or LOGGIA_MODE[level] is None or not L.Z_STACK0 - EPS < z < L.Z_STACK1 - EPS:
        return [(0.0, n)]
    return [(0.0, L.LOGGIA[0]), (L.LOGGIA[1], n)]


def wall_ends(k):
    ring = cross()
    return ring[k], ring[(k + 1) % len(ring)]


def near_wall(B, k, level):
    """Wall *k* cut at the plinth, the floors and the loggias' slot."""
    name, fr = NAMES[k], InwardFrame(*wall_ends(k))
    white = name in WHITE
    low = L.GROUND.get("side" if name in ("east", "west") else name, ())
    storeys = L.STOREYS.get(name, ())
    door = rect(fr.L / 2.0, 0.0, L.ENTRANCE) if name == "front" else None
    if door:
        a, b, _z, top = door
        lobby = patch("lobby")
        DF.recess(B, fr, door, 0.0, L.LOBBY, region(fr, "entrance", a, 0.0),
                  [lobby, lobby, patch("ceiling"), lobby], L.FLOOR)
        for s0, s1, foot in ((0.0, a, a), (b, fr.L, b)):
            pts = [(s0, 0.0), (s1, 0.0), (s1, L.Z_PLINTH), (s0, L.Z_PLINTH)]
            pts.insert(2 if foot == s1 else 4, (foot, DF.T))
            B.face([fr.P(*p) for p in pts], uv_band(fr, name, None))
    else:
        EF.panel(B, fr, 0.0, fr.L, 0.0, L.Z_PLINTH, uv_band(fr, name, None))
    cuts = [L.Z_PLINTH, L.Z_STACK0] if name == "east" else [L.Z_PLINTH]
    cuts += list(L.FLOORS[:-1])
    cuts += [L.Z_STACK1] if name == "east" else []
    cuts += [L.FLOORS[-1], L.Z_PARAPET]
    for z0, z1 in zip(cuts, cuts[1:]):
        floor = L.STOREY * int(z0 / L.STOREY + EPS)
        items = openings(low, 0.0) if floor < EPS else () if floor > L.FULL[-1] + EPS else \
            openings(storeys, floor, int(round(floor / L.STOREY)))
        items = [i for i in items if z0 - EPS < i[1][2] < z1]
        add_openings(B, fr, items, level, white)
        uv = uv_band(fr, name, floor)
        if door and floor < EPS:                  # round the doorway's upper part
            a, b, _z, top = door
            outline = [(0.0, z0), (a, z0), (a, top), (b, top), (b, z0), (fr.L, z0),
                       (fr.L, z1), (0.0, z1)]
            EF.fill(B, fr, outline, [SB.rect_poly(r) for _n, r in items], uv)
            continue
        for s0, s1 in runs(name, z0, level):
            here = [r for _n, r in items if s0 < r[0] < s1]
            EF.panel(B, fr, s0, s1, z0, z1, uv, here)
    if name == "east":
        loggia(B, fr, level)


def far_wall(B, k, level):
    """Wall *k* as painted storeys, one quad each."""
    name, fr = NAMES[k], InwardFrame(*wall_ends(k))
    plain = patch("plain_white" if name in WHITE else "plain_ren")
    low = uv_far(fr, "g_side" if name in ("east", "west") else "g_" + name, 0.0)
    if name == "front":
        door = rect(fr.L / 2.0, 0.0, L.ENTRANCE)
        lobby = patch("lobby")
        DF.recess(B, fr, door, 0.0, L.LOBBY, region(fr, "entrance", door[0], 0.0),
                  [lobby, lobby, patch("ceiling"), lobby], L.FLOOR)
        EF.fill(B, fr, [(0.0, 0.0)] + DF.notch(door) + [(fr.L, 0.0), (fr.L, L.STOREY),
                                                        (0.0, L.STOREY)], [], low)
    elif name not in L.STOREYS:
        EF.panel(B, fr, 0.0, fr.L, 0.0, L.STOREY, low)
        EF.panel(B, fr, 0.0, fr.L, L.STOREY, L.Z_PARAPET, plain)
        return
    slot = name == "east" and LOGGIA_MODE[level] is not None
    # the east wall's rows run from slab to slab of its loggias
    drop = L.EAST_FOOT if name == "east" else 0.0
    if name != "front":
        EF.panel(B, fr, 0.0, fr.L, 0.0, L.FULL[0] + drop, low)
    for floor in L.FULL:
        z = floor + drop
        for s0, s1 in runs(name, z, level):
            EF.panel(B, fr, s0, s1, z, z + L.STOREY, uv_far(fr, name, z))
    EF.panel(B, fr, 0.0, fr.L, L.FLOORS[-1] + drop, L.Z_PARAPET, plain)
    if slot:
        loggia(B, fr, level)


def loggia(B, fr, level):
    s0, s1 = L.LOGGIA
    flat = {"cheek": "cheek", "floor": "floor", "soffit": "l_soffit", "rim": "rim",
            "inner": "l_inner"}

    def uv(part, k):
        if part in flat:
            return patch(flat[part])
        zb, zf, _zt = L.SPEC.levels(L.FULL[k])
        return region(fr, "loggia", s0, zb) if part == "front" else \
            region(fr, "back", s0, zf, k % 2 == 1)
    EF.stack(B, fr, s0, s1, L.LOGGIA_D, L.FULL, L.Z_STACK1, L.SPEC, LOGGIA_MODE[level], uv)


def upstand(B):
    """The parapet and the terrace inside it."""
    outer, inner, foot = cross(), cross(RIM), cross(L.SET_BACK)
    z1, z0 = L.Z_PARAPET, L.Z_DECK
    n = len(outer)
    for k in range(n):
        j = (k + 1) % n
        skin = patch("inner_white" if NAMES[k] in WHITE else "inner_ren")
        B.face([outer[k] + (z1,), outer[j] + (z1,), inner[j] + (z1,), inner[k] + (z1,)],
               patch("coping"))
        B.face([inner[j] + (z0,), inner[k] + (z0,), inner[k] + (z1,), inner[j] + (z1,)], skin)
        B.face([inner[k] + (z0,), inner[j] + (z0,), foot[j] + (z0,), foot[k] + (z0,)],
               patch("deck"))


def top_storey(B, level):
    """The set-back storey, from the terrace up into the plate."""
    ring = cross(L.SET_BACK)
    lift = BURY if level < APART else -GAP
    for k, name in enumerate(NAMES):
        p0, p1 = ring[k], ring[(k + 1) % len(ring)]
        fr = InwardFrame(p0, p1)
        za, zb = under(p0[0]) + lift, under(p1[0]) + lift
        key = {"front": "front", "rear": "front", "east": "side", "west": "side",
               "shoulder": "shoulder"}.get(name)
        items = L.TOPS.get(key, ())
        if level >= 2:
            uv = uv_far(fr, "t_" + key, L.Z_DECK) if key else patch("plain_ren")
            B.face([fr.P(*p) for p in ((0.0, L.Z_DECK), (fr.L, L.Z_DECK), (fr.L, zb), (0.0, za))],
                   uv)
            continue
        floor, zc = L.FLOORS[-1], L.FLOORS[-1] + L.STOREY
        opens = openings(items, floor, k)
        add_openings(B, fr, opens, level, False)
        EF.panel(B, fr, 0.0, fr.L, L.Z_DECK, zc, uv_band(fr, "top", floor), [r for _n, r in opens])
        B.face([fr.P(*p) for p in ((0.0, zc), (fr.L, zc), (fr.L, zb), (0.0, za))],
               uv_band(fr, "top", zc))


def body(level):
    B = Builder()
    for k in range(len(NAMES)):
        (near_wall if level < 2 else far_wall)(B, k, level)
    upstand(B)
    top_storey(B, level)
    EF.conform(B)
    SB.close_solid(B, patch("blank"))
    return B


# ======================================================================= roof
def plate():
    """The roof: one thin plate, its sheet falling along the front."""
    B = Builder()
    ring = [(-PX, -PY), (PX, -PY), (PX, PY), (-PX, PY)]
    lo = [(x, y, under(x)) for x, y in ring]
    hi = [(x, y, z + PLATE_T) for x, y, z in lo]
    for n in range(4):
        m = (n + 1) % 4
        fr = InwardFrame(ring[n], ring[m])
        B.face([lo[n], lo[m], hi[m], hi[n]], lambda co, fr=fr: (
            (fr.s_of(co) + 1.0) * PPM, L.EDGE_Y0 + (co.z - under(co.x)) / PLATE_T * L.EDGE_H))
    B.face(hi, lambda co: ((co.y + 12.0) * PPM, L.ROOF_Y0 + (co.x + PX) / (2.0 * PX) * L.ROOF_H))
    B.face(lo[::-1], patch("soffit"))
    return B


def on_plate(x0, x1, y0, y1, h, side, top):
    """A box standing plumb on the plate, clear of it by a hair."""
    B = Builder()
    ring = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    zt = under(x1) + PLATE_T + h
    lo = [(x, y, under(x) + PLATE_T + GAP) for x, y in ring]
    for n in range(4):
        m = (n + 1) % 4
        B.face([lo[n], lo[m], ring[m] + (zt,), ring[n] + (zt,)], patch(side))
    B.face([p + (zt,) for p in ring], patch(top))
    B.face(lo[::-1], patch("blank"))
    return B


def fittings(level):
    out = [(on_plate(*HOUSING, "vent", "cap"), "tmp_housing")]
    if level < 3:
        out.append((on_plate(*HATCH, "hatch", "hatch"), "tmp_hatch"))
        a, h = FLUE
        out += [(on_plate(x - a, x + a, y - a, y + a, h, "vent", "cap"), "tmp_flue")
                for x, y in FLUES]
    return out


# ================================================================== balconies
CORNERS = ((1, -1), (1, 1), (-1, 1), (-1, -1))    # of the plan, as signs of x and y


def stack(corner, level):
    """Six glazed balconies over each other as one closed solid, its back in
    (or a hair before) the shoulder's wall: at each storey the slab's white
    edge, the parapet's panels and the glazing, each set back a little, and a
    last slab as the lid. The last tier's is one painted box."""
    sx, sy = corner
    fr = InwardFrame((-SX, -BY), (SX, -BY)) if sy < 0 else InwardFrame((SX, BY), (-SX, BY))
    B = Builder()
    outer_right = sx * sy < 0                     # the free corner, seen from outside
    s0 = 2.0 * SX - L.STACK_W if outer_right else 0.0
    s1 = s0 + L.STACK_W
    back = L.W_RETURN + (BURY if level < APART else -GAP)
    foot = L.Z_STACK0
    ins = INSETS[level]

    def ring(z, e):
        a, b, d = s0 - OUT + e, s1 + OUT - e, -OUT + e
        return [fr.P(a, z, back), fr.P(a, z, d), fr.P(b, z, d), fr.P(b, z, back)]

    if ins is None:
        def lying(rect, across):
            x, y, _w, h = rect
            q = L.PPS

            def uv(co):
                return (x + (co.z - foot) * q, y + min(max(across(co) * q, 0.0), h))
            return uv
        left = lying(L.STACK_FAR_SIDE, lambda co: L.W_RETURN + fr.out_of(co))
        uvs = [left, lying(L.STACK_FAR, lambda co: fr.s_of(co) - s0), left]
        segs = [(foot, L.Z_DECK, 0.0, uvs)]
    else:
        segs = []
        for k in range(len(L.FULL) + 1):
            z = foot + L.STOREY * k

            def side(flip, z=z):
                x, y, w, _h = L.REGIONS["side"]

                def uv(co):
                    d = min(max(L.W_RETURN + fr.out_of(co), 0.0), L.W_RETURN) * PPM
                    return (x + (w - d if flip else d), y + (co.z - z) * PPM)
                return uv
            x, y, w, _h = L.REGIONS["front"]

            def front(co, z=z, flip=k % 2 == 1):
                u = min(max(fr.s_of(co) - s0, 0.0), L.STACK_W) * PPM
                return (x + (w - u if flip else u), y + (co.z - z) * PPM)
            uvs = [side(False), front, side(True)]
            if k == len(L.FULL):
                segs.append((z, L.Z_DECK, ins[0], uvs))
                break
            cuts = [(z, z + L.SLAB, ins[0]), (z + L.SLAB, z + L.RAIL, ins[1]),
                    (z + L.RAIL, z + L.STOREY, ins[2])]
            if ins[1] == ins[2]:
                cuts[1:] = [(z + L.SLAB, z + L.STOREY, ins[1])]
            segs += [(a, b, e, uvs) for a, b, e in cuts]
    prev, rear = None, []
    for a, b, e, uvs in segs:
        r0, r1 = ring(a, e), ring(b, e)
        if prev is not None and abs(prev[1] - e) > EPS:
            # a ledge seen from above, or a slab's soffit past the glazing
            skin = patch("ledge" if e > prev[1] and prev[1] < EPS else
                         "rim" if e > prev[1] else "under")
            for k in range(3):
                B.face([prev[0][k], prev[0][k + 1], r0[k + 1], r0[k]], skin)
        for k, uv in enumerate(uvs):
            B.face([r0[k], r0[k + 1], r1[k + 1], r1[k]], uv)
        rear += [(r0[0], r0[3]), (r1[0], r1[3])]
        prev = (r1, e)
    B.face(ring(segs[0][0], segs[0][2])[::-1], patch("under"))
    B.face(prev[0], patch("stack_top"))
    B.face([p for p, _q in rear] + [q for _p, q in reversed(rear)], patch("blank"))
    return B


def posts(level):
    n, out, fn = POST_SIDES[level], [], patch("post")
    for sx, sy in CORNERS:
        for x, y in POSTS:
            out.append((SB.prism(Builder(), SB.circle(sx * x, sy * y, POST_R, n), 0.0,
                                 L.Z_STACK0 - GAP, fn, fn, patch("blank")), "tmp_post"))
    return out


# =================================================================== assembly
def build_lod(level):
    parts = [(plate(), "tmp_plate")]
    parts += [(stack(c, level), "tmp_stack%d" % i) for i, c in enumerate(CORNERS)]
    loose = posts(level) + fittings(level)
    if level >= APART:
        parts, loose = [], parts + loose
    return EF.assemble(L.ASSET, level, body(level), parts, loose)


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
    dx, dz = -piv[0] - OLD_DOOR[0], BY + piv[1] - OLD_DOOR[1]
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
    p = limit_problems((0.0, 0.0), (SX + OUT, BY + OUT))
    print("LIMIT plate edge %.3f x %.3f inside the walls' %.3f x %.3f" % (PX, PY, SX, BY))
    if PX > SX - 0.3 or PY > BY - 0.3:
        p.append("the roof plate oversails the walls below")
    if TILT > 1.0 / 8.0:
        p.append("the roof is steeper than 1:8: it needs the roof safety kit")
    if under(-PX) < L.FLOORS[-1] + L.STOREY - EPS:
        p.append("the plate dips under the top storey's ceiling")
    if under(SX - L.SET_BACK) > L.Z_TOP_FAR + 0.05:
        p.append("the top storey outgrows its far regions")
    for k, name in enumerate(NAMES):
        fr = InwardFrame(*wall_ends(k))
        rows = [("ground", openings(L.GROUND.get("side" if name in ("east", "west") else name,
                                                 ()), 0.0))]
        rows.append(("storey", openings(L.STOREYS.get(name, ()), L.FULL[0])))
        blocks = {"ground": [], "storey": []}
        if name == "front":
            blocks["ground"].append(rect(fr.L / 2.0, 0.0, L.ENTRANCE))
        if name == "east":
            blocks["storey"].append(L.LOGGIA + (0.0, 99.0))
        for row, items in rows:
            rs = [r for _n, r in items]
            for i, r in enumerate(rs):
                if r[0] < 0.3 or r[1] > fr.L - 0.3:
                    p.append("%s: the opening at %.2f crowds a corner" % (name, r[0]))
                if any(overlap(r, q, 0.3) for q in rs[i + 1:] + blocks[row]):
                    p.append("%s: openings crowd each other at %.2f" % (name, r[0]))
    top = [(L.TOP_BAY, "front"), (L.TOP_SIDE, "side"), (L.TOP_SHOULDER, "shoulder")]
    for n, key in top:
        for _n, r in openings(L.TOPS[key], L.FLOORS[-1]):
            if r[0] < 0.3 or r[1] > n - 0.3 or r[3] > L.FLOORS[-1] + L.STOREY - 0.2:
                p.append("the top storey's %s: an opening does not fit" % key)
    if 4 * len(L.FULL) + len(L.FULL) + 5 != 5 * len(L.FLOORS):
        p.append("balconies and terraces do not make five to a storey")
    for x, y in POSTS:
        if x + POST_R > SX or y + POST_R > BY or x - POST_R < STACK_X or y - POST_R < SY + 0.3:
            p.append("a post stands outside its stack")
    p += DF.problems(L.FLOOR, "the street door", rect(BX, 0.0, L.ENTRANCE), L.LOBBY)
    return p


def build_all():
    return BUILD.build_all(check_layout, build_lod)


# ====================================================================== facts
def area(ring):
    return abs(sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(ring, ring[1:] + ring[:1]))) / 2.0


def facts():
    """The sidecar's per-asset half, in the build frame. The open lobby and
    the loggias count in no floor area; balcony and terrace doors are not
    listed."""
    lo, hi = asset_build.plan_box(BUILD.lod(0))
    bad = limit_problems(BUILD.pivot, [max(abs(lo[i]), abs(hi[i])) for i in (0, 1)])
    if bad:
        raise ValueError("; ".join(bad))
    whole = area(cross())
    ground = whole - L.ENTRANCE[0] * L.LOBBY
    full = whole - (L.LOGGIA[1] - L.LOGGIA[0]) * L.LOGGIA_D
    p0, p1 = wall_ends(0)
    return {
        "hero": False, "dwellings": 5 * len(L.FLOORS), "footprint": cross(),
        "storeys": [(0.0, ground)] + [(z, full) for z in L.FULL]
        + [(L.FLOORS[-1], area(cross(L.SET_BACK)))],
        "doors": [model_facts.wall_door("entrance", "entrance", p0, p1, BX, 0.0,
                                        L.LEAF_W, L.LEAF_H, main=True)],
    }


def render_views(out_dir, level=0, res=(1600, 1000)):
    """The working views CLAUDE.md asks for before export, and more at eye
    level; not committed."""
    return SB.render_views(BUILD, out_dir, level, res, figures=((2.6, -10.4), (-8.0, 10.6)), views=(
        SB.AERIAL, SB.AERIAL_REAR,
        SB.look("eye_front", (19.0, -32.0, 1.7), (0.0, -5.0, 11.0), 26.0),
        SB.look("eye_rear", (-20.0, 30.0, 1.7), (0.0, 5.0, 11.0), 26.0),
        SB.look("entrance", (5.5, -19.0, 1.7), (1.6, -8.9, 2.8)),
        SB.look("balconies", (20.0, -23.0, 13.0), (7.4, -7.6, 11.5)),
        SB.look("corner", (15.5, -17.0, 1.7), (7.6, -7.4, 2.4)),
        SB.look("roof", (22.0, -24.0, 33.0), (2.0, -2.0, 22.5))))


if __name__ == "__main__":
    BUILD.main(build_all, facts)
