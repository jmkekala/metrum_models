# SPDX-License-Identifier: GPL-3.0-or-later

"""Deterministic rebuild of pihakeinu, LOD0 to LOD2.

A painted timber face-to-face garden swing of the 1950s-70s, no roof: two
leaning trapezoid side frames with X-braces, two steel axles across the
top, four rigid hangers and a cradle with two facing benches on a slatted
floor. Dimensions, atlas layout and textures live in pihakeinu_atlas.py
beside this file. Rebuild from the repository root, textures first (system
Python with scipy and Pillow), then the tiers in Blender:

    python3 props/yard/pihakeinu/pihakeinu_atlas.py export
    blender --background --python props/yard/pihakeinu/build.py

The Blender step builds the three tiers, exports them, renders preview.png
and the day-only variants.png, saves source.blend and writes the facts
sidecar. `-- facts` rewrites the sidecar alone against the files in export/.

Every tier is a set of disjoint closed solids in one mesh, not a union:
boards meet face to face, as a bench's slats rest on its frames, and no
two solids share a vertex (check_contacts()). The axles' ends sit in the
beams like bolts in their holes.

    LOD0  per side frame two legs, the top beam and the X-brace under it
          (one board and the two halves of the other, lapped round it);
          four hangers, two hexagonal axles; the cradle: two bearers, the floor
          slab (its boards painted), and per bench two side pieces, the
          seat slab, three back slats with real gaps and two armrests.
    LOD1  the legs, braces and hangers as triangular prisms (each keeps
          its outer face), the beams as boxes, the axles gone; the cradle
          one side profile across its width, the back slats' gaps painted,
          the armrests and the posts under them gone.
    LOD2  LOD1 with the beams triangular too; the
          X-braces stay, since a consumer switching by screen size shows
          LOD2 from about 10 m, where a lost diagonal still reads.

Pivot: on the ground at the centre of the four feet, which is the centre
of LOD0's plan bounds (asset_build's default). No front: the swing is
symmetric about both vertical planes.
"""

import functools
import importlib
import math
import os
import sys

import bmesh
import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import pihakeinu_atlas as L  # noqa: E402  (the dimensions and the atlas layout)
importlib.reload(L)          # an interactive session must not keep a stale layout

sys.path.insert(0, L.SCRIPTS)
import asset_build  # noqa: E402
import shell_build as SB  # noqa: E402

asset_build.check_toolchain()
ASSET = L.ASSET
LEVELS = (0, 1, 2)
A = asset_build.Asset(ASSET, HERE, L.VARIANTS, L.DEFAULT_VARIANT,
                      levels=LEVELS, night_lit=False)
BUILD = A
Builder = functools.partial(SB.Builder, L.ATLAS)


# ================================================================ vectors
def add(*vs):
    return tuple(sum(c) for c in zip(*vs))


def mul(v, k):
    return tuple(c * k for c in v)


def dot(a, b):
    return sum(x * y for x, y in zip(a, b))


def unit(v):
    n = math.sqrt(dot(v, v))
    return tuple(c / n for c in v)


def identity(p):
    return tuple(p)


def frame_map(side):
    """Frame coordinates (x, n, z) of the side frame at y = side * ...
    onto the build frame: n out of the frame, sheared with its lean."""
    def f(p):
        x, n, z = p
        return (x, side * (L.yc(z) + n), z)
    return f


def patch(name):
    c = L.patch_centre(name)
    return lambda co: c


# ================================================================ boards
BOX = ((0.0, 1.0), (1.0, 1.0), (1.0, 0.0), (0.0, 0.0))    # (b/W, c/T), outer face first
TRI = ((0.0, 1.0), (1.0, 1.0), (0.5, 0.0))


def board_corners(o, eL, eW, eT, W, T, ends, section=BOX):
    """For each section point (b, c), its two corners where the line
    o + b eW + c eT + t eL meets the end planes [(point, normal)] (in the
    board's own coordinates): [((b, c), (t0, t1))]."""
    out = []
    for fb, fc in section:
        b, c = fb * W, fc * T
        p = add(o, mul(eW, b), mul(eT, c))
        ts = tuple(dot(nrm, add(q, mul(p, -1.0))) / dot(nrm, eL) for q, nrm in ends)
        out.append(((b, c), ts))
    return out


def board(name, o, eL, eW, eT, ends, to_world=identity, section=BOX,
          u_ref=None, end_patch=None):
    """One board as a closed solid: the section *section* (fractions of W
    and T) swept along eL between the two end planes, in its own
    coordinates mapped by *to_world*. UVs on strip *name*: U along the
    board from u_ref (default its lowest corner), V round the section, the
    outer face (c = T) first; the ends on the paint's end-grain patch."""
    _, W, T, paint = L.BOARDS[name]
    cs = board_corners(o, eL, eW, eT, W, T, ends, section)
    if u_ref is None:
        u_ref = min(min(ts) for _, ts in cs)
    pts = [(b, c) for (b, c), _ in cs]
    per = [0.0]
    for i in range(len(pts)):
        a, b = pts[i], pts[(i + 1) % len(pts)]
        per.append(per[-1] + math.hypot(b[0] - a[0], b[1] - a[1]))
    k = 2.0 * (W + T) / per[-1]                 # a triangle's perimeter onto the strip
    B = Builder()

    def corner(i, j):
        (b, c), ts = cs[i]
        p = add(o, mul(eW, b), mul(eT, c), mul(eL, ts[j]))
        return to_world(p), ts[j] - u_ref

    n = len(cs)
    for i in range(n):
        i2 = (i + 1) % n
        (p00, u00), (p10, u10) = corner(i, 0), corner(i2, 0)
        (p11, u11), (p01, u01) = corner(i2, 1), corner(i, 1)
        v0, v1 = k * per[i], k * per[i + 1]
        B.face([p00, p10, p11, p01],
               [L.board_uv(name, u00, v0), L.board_uv(name, u10, v1),
                L.board_uv(name, u11, v1), L.board_uv(name, u01, v0)])
    ep = patch(end_patch or "end_" + paint)
    for j in (0, 1):
        B.face([corner(i, j)[0] for i in range(n)], ep)
    return B


def prism(poly, y0, y1, cap_uv, edge_uv):
    """A polygon (x, z) swept across y0 .. y1. cap_uv(x, z) maps both caps;
    edge_uv(k, s, x, z, t) maps the side face of edge k, s metres along it
    from its first point and t metres across from y0."""
    B = Builder()
    B.face([(x, y0, z) for x, z in poly], lambda co: cap_uv(co[0], co[2]))
    B.face([(x, y1, z) for x, z in poly], lambda co: cap_uv(co[0], co[2]))
    n = len(poly)
    for k in range(n):
        (xa, za), (xb, zb) = poly[k], poly[(k + 1) % n]
        ln = math.hypot(xb - xa, zb - za)
        t1 = abs(y1 - y0)
        B.face([(xa, y0, za), (xb, y0, zb), (xb, y1, zb), (xa, y1, za)],
               [edge_uv(k, 0.0, xa, za, 0.0), edge_uv(k, ln, xb, zb, 0.0),
                edge_uv(k, ln, xb, zb, t1), edge_uv(k, 0.0, xa, za, t1)])
    return B


# ================================================================ the frames
def leg(side, sx, section):
    """The leg at x = sx * ...: up its centre line from the foot, the
    outer wide face toward the outside of the swing."""
    eL = unit((-sx * L.LEG_TAN, 0.0, 1.0))
    eW = (sx * eL[2], 0.0, -sx * eL[0])         # in plane, toward the outer edge
    o = add((sx * L.leg_mid(0.0), -L.FT / 2.0, 0.0), mul(eW, -L.LEG_W / 2.0))
    ends = [((0.0, 0.0, 0.0), (0.0, 0.0, 1.0)), ((0.0, 0.0, L.Z_BEAM), (0.0, 0.0, 1.0))]
    return board("leg", o, eL, eW, (0.0, 1.0, 0.0), ends, frame_map(side), section)


def beam(side, section):
    o = (-L.BEAM_HALF, -L.FT / 2.0, L.Z_BEAM)
    ends = [((-L.BEAM_HALF, 0, 0), (1.0, 0.0, 0.0)), ((L.BEAM_HALF, 0, 0), (1.0, 0.0, 0.0))]
    return board("beam", o, (1.0, 0.0, 0.0), (0.0, 0.0, 1.0), (0.0, 1.0, 0.0), ends,
                 frame_map(side), section)


def brace_axes(sx):
    """Brace A (sx = 1: from the beam's -X half down to the +X leg) or B
    (sx = -1, its mirror): origin, eL, eW, eT, its two end planes."""
    hi = (sx * L.BRACE_HI[0], 0.0, L.BRACE_HI[1])
    lo = (sx * L.BRACE_LO[0], 0.0, L.BRACE_LO[1])
    eL = unit(add(lo, mul(hi, -1.0)))
    eW = unit((-eL[2], 0.0, eL[0])) if sx > 0 else unit((eL[2], 0.0, -eL[0]))
    o = add(hi, mul(eW, -L.BR_W / 2.0), (0.0, L.FT / 2.0, 0.0))
    return o, eL, eW, (0.0, 1.0, 0.0), [(hi, eL), (lo, eL)]


def braces(side, section, whole=True):
    """The X-brace on the frame's outer face: A whole, B in two halves
    whose ends lie on A's long faces, as a half-lapped pair reads.
    whole=False keeps brace A alone."""
    f = frame_map(side)
    oA, eLA, eWA, eTA, endsA = brace_axes(1)
    out = [board("brace", oA, eLA, eWA, eTA, endsA, f, section)]
    if not whole:
        return out
    oB, eLB, eWB, eTB, endsB = brace_axes(-1)
    _, W, T, _ = L.BOARDS["brace"]
    ref = min(min(ts) for _, ts in board_corners(oB, eLB, eWB, eTB, W, T, endsB))
    upper = (add(oA, mul(eWA, L.BR_W)), eWA)    # A's long faces
    lower = (oA, eWA)
    out.append(board("brace", oB, eLB, eWB, eTB, [endsB[0], upper], f, section, u_ref=ref))
    out.append(board("brace", oB, eLB, eWB, eTB, [lower, endsB[1]], f, section, u_ref=ref))
    return out


# ============================================================= the mechanism
def hanger(sx, sy, section):
    o = (sx * L.HANGER_X - L.HANGER_W / 2.0, sy * L.HANGER_Y[0], L.HANGER_Z[0])
    ends = [((0, 0, L.HANGER_Z[0]), (0.0, 0.0, 1.0)), ((0, 0, L.HANGER_Z[1]), (0.0, 0.0, 1.0))]
    return board("hanger", o, (0.0, 0.0, 1.0), (1.0, 0.0, 0.0), (0.0, sy * 1.0, 0.0), ends,
                 identity, section)


def axle(sx):
    cx, cz = sx * L.HANGER_X, L.Z_PIVOT[1]
    n = L.AXLE_SIDES
    poly = [(cx + L.AXLE_R * math.cos(2 * math.pi * (k + 0.5) / n),
             cz + L.AXLE_R * math.sin(2 * math.pi * (k + 0.5) / n)) for k in range(n)]
    st = L.patch_centre("steel")
    return prism(poly, -L.AXLE_Y, L.AXLE_Y, lambda x, z: st, lambda k, s, x, z, t: st)


# ================================================================ the cradle
def bearer(sy):
    """A side bearer, its ends cut on the stiles' back line 3 mm inside it."""
    o = (-1.0, sy * L.CRADLE_IN, L.BEARER_Z[0])
    zb = L.BEARER_Z[1]
    ends = [((-(L.stile_back(zb) - 0.003), 0.0, zb), (-L.COS_L, 0.0, -L.SIN_L)),
            ((L.stile_back(zb) - 0.003, 0.0, zb), (L.COS_L, 0.0, -L.SIN_L))]
    return board("bearer", o, (1.0, 0.0, 0.0), (0.0, 0.0, 1.0), (0.0, sy * 1.0, 0.0), ends)


def slab(x0, x1, y0, y1, z0, z1, top, bottom, xface, yface):
    """A box; *top* and *bottom* map (x, y), *xface* the faces at x0/x1
    as f(x, y, z), *yface* those at y0/y1."""
    B = Builder()
    P = lambda x, y, z: (x, y, z)                        # noqa: E731
    B.face([P(x0, y0, z1), P(x1, y0, z1), P(x1, y1, z1), P(x0, y1, z1)],
           lambda co: top(co[0], co[1]))
    B.face([P(x0, y1, z0), P(x1, y1, z0), P(x1, y0, z0), P(x0, y0, z0)],
           lambda co: bottom(co[0], co[1]))
    for x in (x0, x1):
        B.face([P(x, y0, z0), P(x, y1, z0), P(x, y1, z1), P(x, y0, z1)],
               lambda co: xface(*co))
    for y in (y0, y1):
        B.face([P(x0, y, z0), P(x1, y, z0), P(x1, y, z1), P(x0, y, z1)],
               lambda co: yface(*co))
    return B


def floor():
    under = patch("under_C")
    edge = patch("end_C")
    return slab(-L.FLOOR_X, L.FLOOR_X, -L.CRADLE_IN, L.CRADLE_IN, *L.FLOOR_Z,
                top=L.floor_uv, bottom=lambda x, y: under(None),
                xface=lambda x, y, z: L.floor_uv(x * 0.999, y),
                yface=lambda x, y, z: edge(None))


def seat(sx):
    x0, x1 = sorted((sx * L.SEAT_FRONT, sx * L.SEAT_BACK))
    under, end = patch("under_C"), patch("end_C")
    rx, ry, _, _ = L.REGIONS["seat"]

    def xface(x, y, z):
        # the front edge on the front slat's row, the back on the last
        v = 0.6 if abs(abs(x) - L.SEAT_FRONT) < 1e-6 else L.m(L.SEAT_BACK - L.SEAT_FRONT) - 0.6
        return (rx + L.m(y + L.CRADLE_IN), ry + v)
    return slab(x0, x1, -L.CRADLE_IN, L.CRADLE_IN, L.SEAT_TOP - L.SEAT_T, L.SEAT_TOP,
                top=L.seat_uv, bottom=lambda x, y: under(None), xface=xface,
                yface=lambda x, y, z: end(None))


def back_slat(sx, i):
    """Back slat i of the bench at x = sx * ...: across the width between
    the side pieces, its front face on the stiles' front line."""
    s0, s1 = L.BACK_SLATS[i]
    x, z = L.back_point(s0, 0.0)
    o = (sx * x, -L.CRADLE_IN, z)
    eW = (sx * L.SIN_L, 0.0, L.COS_L)
    eT = (sx * L.COS_L, 0.0, -L.SIN_L)
    ends = [((0, -L.CRADLE_IN, 0), (0.0, 1.0, 0.0)), ((0, L.CRADLE_IN, 0), (0.0, 1.0, 0.0))]
    return board("back%d" % i, o, (0.0, 1.0, 0.0), eW, eT, ends)


def side_piece(sx, sy):
    poly = [(sx * x, z) for x, z in L.SIDE_PROFILE]
    y0, y1 = sy * L.CRADLE_IN, sy * L.CRADLE_Y
    return prism(poly, y0, y1, L.side_uv,
                 lambda k, s, x, z, t: L.side_edge_uv(L.SIDE_PERIM[k] + s, t))


def armrest(sx, sy):
    """The arm on the front post, its back end cut on the stile's front."""
    z0 = L.ARM_Z[0]
    xs = L.stile_front(z0)
    ya = L.ARM_Y[0] if sy > 0 else -L.ARM_Y[1]
    o = (sx * L.ARM_FRONT, ya, z0)
    ends = [((sx * L.ARM_FRONT, 0, 0), (1.0, 0.0, 0.0)),
            ((sx * xs, 0.0, z0), (sx * L.COS_L, 0.0, -L.SIN_L))]
    return board("arm", o, (sx * 1.0, 0.0, 0.0), (0.0, 1.0, 0.0), (0.0, 0.0, 1.0), ends)


def cradle_profile():
    """The far tiers' cradle: its side profile swept across the width.
    Edge k of CRADLE_PROFILE maps onto the face LOD0 shows there."""
    poly = L.CRADLE_PROFILE
    half = len(L.CRADLE_PROFILE_HALF)
    under, top = patch("under_C"), patch("end_C")
    y0 = -L.CRADLE_Y

    def edge_uv(k, s, x, z, t):
        y = y0 + t
        j = k if k < half else 2 * half - 2 - k       # the edge's +X twin
        if k == 2 * half - 1:
            return under(None)
        if j == 0:                                      # the back's rear
            return L.cr_band_uv("cr_back_r", y, (z - L.BEARER_Z[0]) / L.COS_L)
        if j == 1:
            return top(None)
        if j == 2:                                      # the back's front
            return L.cr_band_uv("cr_back_f", y, (z - L.SEAT_TOP) / L.COS_L)
        if j == 3:
            return L.seat_uv(x, max(-L.CRADLE_IN, min(L.CRADLE_IN, y)) * 1.0)
        if j == 4:                                      # under the seat's front
            return L.cr_band_uv("cr_front", y, z - L.BEARER_Z[1])
        return L.floor_uv(x, max(-L.CRADLE_IN, min(L.CRADLE_IN, y)))
    return prism(poly, -L.CRADLE_Y, L.CRADLE_Y, L.cr_side_uv, edge_uv)


# ================================================================ the tiers
def parts(level):
    """The tier's solids."""
    out = []
    leg_s = BOX if level == 0 else TRI
    beam_s = TRI if level == 2 else BOX
    brace_s = BOX if level == 0 else TRI
    hang_s = BOX if level == 0 else TRI
    for side in (-1, 1):
        out += [leg(side, sx, leg_s) for sx in (-1, 1)]
        out.append(beam(side, beam_s))
        out += braces(side, brace_s)
    out += [hanger(sx, sy, hang_s) for sx in (-1, 1) for sy in (-1, 1)]
    if level == 0:
        out += [axle(sx) for sx in (-1, 1)]
        out += [bearer(sy) for sy in (-1, 1)]
        out.append(floor())
        for sx in (-1, 1):
            out += [side_piece(sx, sy) for sy in (-1, 1)]
            out.append(seat(sx))
            out += [back_slat(sx, i) for i in range(len(L.BACK_SLATS))]
            out += [armrest(sx, sy) for sy in (-1, 1)]
    else:
        out.append(cradle_profile())
    return out


def check_layout():
    """The atlas fits, and the swing's parts keep their rules."""
    problems = list(L.check_layout())
    top_in = L.yc(L.HANGER_Z[1]) - L.FT / 2.0
    if L.HANGER_Y[1] >= top_in - 0.004:
        problems.append("the hangers' tops come within 4 mm of the beams (%.3f, %.3f)"
                        % (L.HANGER_Y[1], top_in))
    if L.HANGER_Y[0] - L.CRADLE_Y < 0.008:
        problems.append("the hangers run within 8 mm of the cradle")
    if not (L.yc(L.Z_PIVOT[1]) - L.FT / 2.0 < L.AXLE_Y < L.yc(L.Z_PIVOT[1]) + L.FT / 2.0):
        problems.append("the axles' ends are not inside the beams")
    if not (L.Z_BEAM + L.AXLE_R < L.Z_PIVOT[1] < L.Z_TOP - L.AXLE_R):
        problems.append("the axles do not pass through the beams")
    if abs(L.Z_PIVOT[1] - L.Z_PIVOT[0] - 1.70) > 0.03:
        problems.append("the hangers' pivots are not about 1.70 m apart")
    # the lower pivots bolt through the bench side pieces' panels
    if not (L.BEARER_Z[1] + 0.03 < L.Z_PIVOT[0] < L.SEAT_TOP - 0.03):
        problems.append("the lower pivots miss the side pieces' panels")
    if not (L.POST_X[0] < L.HANGER_X - L.HANGER_W / 2.0
            and L.HANGER_X + L.HANGER_W / 2.0 < L.stile_front(L.BEARER_Z[1])):
        problems.append("the hangers do not lie along the side pieces' panels")
    # the walk-in sides: nothing between the legs lower than the head
    # room under the X-brace's lap
    lap_low = (L.BRACE_HI[1] + (L.BRACE_LO[1] - L.BRACE_HI[1]) * L.BRACE_LAP / L.BRACE_LEN
               - L.BR_W / 2.0 / math.cos(math.atan2(L.BRACE_HI[1] - L.BRACE_LO[1],
                                                    L.BRACE_LO[0] - L.BRACE_HI[0])))
    if lap_low < 1.6:
        problems.append("the X-brace's lap hangs %.2f m over the ground" % lap_low)
    if L.BEARER_Z[1] > L.FLOOR_Z[1] + 1e-6:
        problems.append("the bearers stand proud of the floor: a step in at the side")
    if abs(L.HANGER_X) - L.HANGER_W / 2.0 < L.SEAT_FRONT - 0.3:
        problems.append("the hangers stand in front of the seats")
    # the outer brace layer stays inside the plan at the ground's width
    if L.yc(L.BRACE_LO_Z - 0.05) + L.FT / 2.0 + L.BR_T > L.HALF_Y:
        problems.append("the X-brace stands outside the plan bounds")
    # the X-brace's painted bolts: the middle one on the crossing of the
    # two boards' centre lines, the end ones over the beam and the leg
    oA, eLA, eWA, _, _ = brace_axes(1)
    hiA = add(oA, mul(eWA, L.BR_W / 2.0), (0.0, -L.FT / 2.0, 0.0))
    t = -hiA[0] / eLA[0]                       # brace B mirrors A: they cross at x = 0
    if abs(t - L.BRACE_BOLTS[1]) > 0.001:
        problems.append("the lap bolt lies %.3f m off the braces' crossing"
                        % (L.BRACE_BOLTS[1] - t))
    top = add(hiA, mul(eLA, L.BRACE_BOLTS[0]))
    if not (L.Z_BEAM + 0.02 < top[2] < L.Z_BEAM + L.BEAM_H - 0.02
            and abs(top[0]) < L.BEAM_HALF - 0.02):
        problems.append("the brace's top bolt misses the beam")
    foot = add(hiA, mul(eLA, L.BRACE_BOLTS[2]))
    if abs(foot[0] - L.leg_mid(foot[2])) > L.LEG_HW / 2.0 - 0.02:
        problems.append("the brace's foot bolt misses the leg")
    if L.SEAT_BACK - L.SEAT_FRONT < 0.43:
        problems.append("the seat is %.3f deep" % (L.SEAT_BACK - L.SEAT_FRONT))
    if abs(L.back_point(L.BACK_SLATS[-1][1], 0.0)[1] - L.BACK_TOP_Z) > 0.02:
        problems.append("the top back slat does not reach the stiles' top")
    if L.stile_back(L.BEARER_Z[1]) > L.HANGER_X + 0.4:
        problems.append("the benches run past their hangers' reach")
    return problems


def check_contacts(level, builders):
    """No two solids share a vertex: welded, they would share an edge
    four faces round and the export would not be manifold."""
    seen = {}
    for i, B in enumerate(builders):
        for v in B.bm.verts:
            key = tuple(round(c, 4) for c in v.co)
            j = seen.setdefault(key, i)
            if j != i:
                raise ValueError("%s LOD%d: solids %d and %d share a vertex at %s"
                                 % (ASSET, level, j, i, key))


def build_lod(level):
    """One tier as an unlinked object: every part a closed solid, joined
    into one mesh, triangulated, checked closed."""
    builders = parts(level)
    check_contacts(level, builders)
    bm = bmesh.new()
    for i, B in enumerate(builders):
        obj = asset_build.to_object(B, "tmp_%s_%d" % (ASSET, i))
        bm.from_mesh(obj.data)
        me = obj.data
        bpy.data.objects.remove(obj, do_unlink=True)
        bpy.data.meshes.remove(me)
    bmesh.ops.triangulate(bm, faces=bm.faces[:], quad_method='BEAUTY',
                          ngon_method='EAR_CLIP')
    flat = [f for f in bm.faces if f.calc_area() < 1e-8]
    open_ = [e for e in bm.edges if len(e.link_faces) != 2]
    if flat or open_:
        raise ValueError("%s LOD%d: %d zero-area faces, %d edges not on two faces"
                         % (ASSET, level, len(flat), len(open_)))
    name = "{}_LOD{}".format(ASSET, level)
    me = bpy.data.meshes.new(name + "_mesh")
    bm.to_mesh(me)
    bm.free()
    return bpy.data.objects.new(name, me)


def build_all():
    return A.build_all(check_layout, build_lod)


def facts():
    """A yard piece: no doors, storeys or dwellings; the footprint is the
    ground-contact outline, the rectangle round the four feet."""
    x, y = L.HALF_X, L.HALF_Y
    return {"hero": False, "dwellings": 0, "storeys": [], "doors": [],
            "footprint": [(-x, -y), (x, -y), (x, y), (-x, y)]}


def render_views(out_dir, level=0, res=(1400, 1000)):
    """The six working views (shell_build.render_views()) with a 1.8 m
    figure beside the swing, plus eye-level views from the side, the end
    and into the cradle. Working views only."""
    return SB.render_views(A, out_dir, level, res, distance=40.0, views=(
        SB.AERIAL, SB.AERIAL_REAR,
        SB.look("eye_side", (0.4, -6.0, 1.6), (0.0, 0.0, 1.0), lens=30.0),
        SB.look("eye_end", (6.0, 0.6, 1.6), (0.0, 0.0, 1.0), lens=30.0),
        SB.look("eye_corner", (4.5, -4.0, 1.6), (0.0, 0.0, 1.0), lens=30.0),
        SB.look("inside", (-0.15, -2.6, 1.5), (0.4, 0.2, 0.7), lens=24.0)),
        figures=[(-2.0, -1.3)])


if __name__ == "__main__":
    A.main(build_all, facts)
