# SPDX-License-Identifier: GPL-3.0-or-later

"""Deterministic rebuild of hautausmaan_vesipiste, the churchyard's water point.

A tap on a tarred post over a granite trough, and beside it a rack of tarred
timber with four green watering cans hung by their handles. Dimensions, atlas
layout and textures live in hautausmaan_vesipiste_atlas.py beside this file;
the kit is scripts/yard_timber.py. From the repository root, textures first:

    python3 props/cemetery/hautausmaan_vesipiste/hautausmaan_vesipiste_atlas.py export
    blender --background --python props/cemetery/hautausmaan_vesipiste/build.py

`-- facts` rewrites the sidecar alone.

Every part is a closed solid that stands on the ground or runs a few
millimetres into its neighbour.

    LOD0  cans of seven sides with sunk mouths, bent handles and spouts with
          a rose; the water sunk in the trough
    LOD1  cans of five sides, a plain spout and handle; the water painted,
          the rack one bent bar
    LOD2  cans as wedges that take in the handle, a plain spout; the posts
          and the rail three-sided
    LOD3  the same without spouts or tap

The trough's front and left, the tap post's back and the rack's right post
set the plan's bounds on every tier.

Pivot: on the ground at the plan bounds' centre. Front: toward -Y.
"""

import importlib
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import hautausmaan_vesipiste_atlas as L  # noqa: E402
importlib.reload(L)            # an interactive session must not keep a stale layout
import shell_build as SB  # noqa: E402
import yard_timber as YT  # noqa: E402

S = L.SHEET


# ================================================================ the solids
def trough(level):
    """The granite trough, its water sunk on the near tier."""
    (x0, x1, y0, y1), h, e = L.TROUGH, L.TROUGH_H, L.WALL
    top = S.rect_uv("top", lambda co: co[0] - x0, lambda co: co[1] - y0)
    skins = [S.rect_uv("front", lambda co: co[0] - x0, lambda co: co[2]),
             S.rect_uv("end_r", lambda co: co[1] - y0, lambda co: co[2]),
             S.rect_uv("back", lambda co: x1 - co[0], lambda co: co[2]),
             S.rect_uv("end_l", lambda co: y1 - co[1], lambda co: co[2])]
    if level:
        return K.box(x0, x1, y0, y1, 0.0, h, skins, top, "stone")

    def ring(d, z):
        return [(x0 + d, y0 + d, z), (x1 - d, y0 + d, z), (x1 - d, y1 - d, z), (x0 + d, y1 - d, z)]
    return K.loft([ring(0.0, 0.0), ring(0.0, h), ring(e, h), ring(e, h - L.SUNK)],
                  [skins, top, K.patch("wet")], K.patch("stone"), top)


def pole(x, y, w, h):
    """The tap's post for the far tiers: three-sided, flat to the front."""
    v0 = S.rows["post"][0]
    p = [(x - w / 2, y - w / 2), (x + w / 2, y - w / 2), (x, y + w / 2)]
    B = K.new()
    for (a, b), (c, d) in SB.edges(p):
        B.face([(a, b, 0.0), (c, d, 0.0), (c, d, h), (a, b, h)],
               [(0.0, v0 + S.m(0.01)), (0.0, v0 + S.m(w - 0.01)), (S.m(h), v0 + S.m(w - 0.01)), (S.m(h), v0 + S.m(0.01))])
    B.face([(a, b, 0.0) for a, b in p], K.patch("end"))
    B.face([(a, b, h) for a, b in p], K.patch("cap"))
    return B


def tap(level):
    """The post with its sheet cap, and the tap over the trough."""
    x, w, h, y1 = L.TAP_X, L.TAP_W, L.TAP_H, L.Y1
    c = y1 - w / 2
    out = []
    foot, head, face = (x, c, 0.0), (x, c, h), (0.0, -1.0, 0.0)
    if level > 1:
        out.append(pole(x, c, w, h + 0.018))
    else:                                       # the cap runs up to a low point
        B = K.board("post", foot, head, face, end="cap")
        top = max(B.bm.faces, key=lambda f: f.calc_center_median().z)
        ring = [tuple(v.co) for v in top.verts]
        B.bm.faces.remove(top)
        for a, b in SB.edges(ring):
            B.face([a, b, (x, c, h + 0.035)], K.patch("cap"))
        out.append(B)
    if level == 3:
        return out
    z, y = L.TAP_Z, L.TAP_Y
    if level:
        out.append(tetra([(x - 0.022, y1 - w + 0.01, z), (x + 0.022, y1 - w + 0.01, z), (x, y, z + 0.045),
                          (x, y - 0.012, z - 0.065)], "steel"))
        return out
    out.append(K.tube("rail", [(x, y1 - w + 0.01, z), (x, y, z), (x, y, z - 0.075)], 0.020, 4, end="steel",
                      smooth=False, side=(1.0, 0.0, 0.0)))
    out.append(K.tube("rail", [(x - 0.042, y + 0.030, z + 0.018), (x + 0.042, y + 0.030, z + 0.018)], 0.014, 3,
                      end="steel", smooth=False, phase=0.25))
    for B in out[1:]:                           # brass, not the strip's timber
        for f in B.bm.faces:
            B.set_uv(f, K.patch("steel"))
    return out


def tetra(p, patch):
    B = K.new()
    fn = K.patch(patch) if isinstance(patch, str) else patch
    for f in ((0, 1, 2), (1, 0, 3), (2, 3, 0), (3, 2, 1)):
        B.face([p[i] for i in f], fn)
    return B


def rack(level):
    """Two posts and the rail between them. From the second tier on they are
    one bent bar of three sides, a flat one to the front; from the third its
    back edge runs out at the feet."""
    w, h, y = L.RACK_W, L.RACK_H, L.RAIL_Y
    (a, b), z = L.RACK_X, L.RAIL_Z
    if level == 0:
        face, e = (0.0, -1.0, 0.0), w / 2 - 0.006
        out = [K.board("rack", (x, y, 0.0), (x, y, h), face) for x in (a, b)]
        out.append(K.board("rail", (a + e, y, z), (b - e, y, z), face))
        for x in L.CAN_X:                       # an iron hook under each handle
            out.append(tetra([(x - 0.016, y - 0.020, z - L.RAIL_W / 2 + 0.01), (x + 0.016, y - 0.020, z - 0.045),
                              (x, y + 0.012, z - L.RAIL_W / 2 + 0.004), (x, y - 0.012, L.HOOK_Z - 0.030)], "iron"))
        return out
    f, r, low = y - w / 2, y + w / 2, z - L.RAIL_W / 2

    def ends(x, s):                             # a foot and the corner over it: outer, inner, back
        o, i = x - s * w / 2, x + s * w / 2
        return [(o, f, 0.0), (i, f, 0.0), (x, r, 0.0)], [(o, f, h), (i, f, low), (x, r, (h + low) / 2)]
    (p0, p1), (q0, q1) = ends(a, 1.0), ends(b, -1.0)
    y0 = S.rows["rack"][0]
    B = K.new()

    def uv(run, c, k):                          # the grain along each member
        return S.m(run(c)), y0 + S.m((0.01, w - 0.01, w / 2)[k])
    for g0, g1, run in ((p0, p1, lambda co: co[2]), (p1, q1, lambda co: co[0] + 2.0), (q1, q0, lambda co: 4.0 - co[2])):
        for k in range(3):
            j = (k + 1) % 3
            quad = [(g0[k], k), (g0[j], j), (g1[j], j), (g1[k], k)]
            if level > 1:                       # no back corner at a foot
                quad = [(c, n) for c, n in quad if not (n == 2 and c[2] == 0.0)]
            B.face([c for c, _n in quad], [uv(run, c, n) for c, n in quad])
    for foot, top in ((p0, p1), (q0, q1)):
        if level == 1:
            B.face(foot, K.patch("end"))
        else:                                   # the slanting back, from the foot's edge up
            B.face([foot[0], foot[1], top[2]], [uv(lambda c: c[2], c, n) for n, c in enumerate((*foot[:2], top[2]))])
    return [B]


# ================================================================== the cans
HANDLE = ((-0.088, 0.075), (-0.160, 0.215), (-0.100, 0.372), (0.088, 0.258))    # (forward, up) from the foot's middle
HANG = (-0.090, 0.352)                          # the handle's underside, where the hook takes it
SPOUT = ((0.082, 0.050, 0.030), (0.292, 0.246, 0.015), (0.342, 0.292, 0.034))   # and its radius


def place(i):
    """Can *i*'s frame -> the build frame: (side, forward, up) -> point. It
    hangs on its hook, its mouth leaning toward the front."""
    t, r = math.radians(L.TILT), math.radians(L.CAN_YAW[i])

    def to(s, f, u):
        f, u = f - HANG[0], u - HANG[1]
        fwd, up = f * math.cos(t) + u * math.sin(t), u * math.cos(t) - f * math.sin(t)
        return (L.CAN_X[i] + s * math.cos(r) + fwd * math.sin(r), L.RAIL_Y - 0.012 - fwd * math.cos(r)
                + s * math.sin(r), L.HOOK_Z + up)
    return to


def skin(name, n, turn):
    """Corner k of n round a can -> how far round from its back, 0..1, and
    the direction (side, forward)."""
    out = []
    for k in range(n + 1):
        t = (k + turn) / n
        a = 2 * math.pi * t
        out.append((t, -math.sin(a), -math.cos(a)))
    return out


def body(i, n, turn, sunk):
    """A can's body of *n* sides, turned round its upright axis; the dark
    mouth on its top, or sunk into it."""
    name, to = L.CAN_SKIN[i], place(i)
    kind = name[-1]
    x, y, w, h = S.rects[name]
    mx, my, mw, mh = S.rects["mouth_" + kind]
    pts = skin(name, n, turn)
    grow = 1.0 if n > 5 else math.sqrt((2 * math.pi / n) / math.sin(2 * math.pi / n))   # as wide as the round one
    B = K.new()

    def at(k, r, z):
        _t, s, f = pts[k % n]
        return to(s * r * grow, f * r * grow, z)
    for k in range(n):
        q = [at(k, L.CAN_R0, 0.0), at(k + 1, L.CAN_R0, 0.0), at(k + 1, L.CAN_R1, L.CAN_H), at(k, L.CAN_R1, L.CAN_H)]
        t0, t1 = pts[k][0], pts[k + 1][0]
        B.face(q, [(x + t0 * w, y), (x + t1 * w, y), (x + t1 * w, y + h), (x + t0 * w, y + h)], smooth=True)

    def over(k):                                # the mouth's picture, its hood toward the spout
        _t, s, f = pts[k % n]
        return mx + mw / 2 + S.m(L.CAN_R1) * s, my + mh / 2 - S.m(L.CAN_R1) * f
    rim = [at(k, L.CAN_R1, L.CAN_H) for k in range(n)]
    if sunk:
        for k in range(n):
            B.face([rim[k], rim[(k + 1) % n], to(0.0, -0.030, L.CAN_H - 0.085)],
                   [over(k), over(k + 1), (mx + mw / 2, my + mh / 2 + S.m(0.03))])
    else:
        B.face(rim, [over(k) for k in range(n)])
    B.face([at(k, L.CAN_R0, 0.0) for k in reversed(range(n))], K.patch(name + "_foot"))
    return B


def wedge(i, level):
    """A far tier's can, handle and all: from a level edge at its foot out
    to the front rim, then back over the mouth to the handle's top, which is
    an edge and, on the last tier, a point."""
    name, to = L.CAN_SKIN[i], place(i)
    x, y, w, h = S.rects[name]
    mx, my, mw, _mh = S.rects["far_" + name[-1]]
    r0, r1, r2 = 0.097, 0.112, 0.022
    foot, rim, top = (0.075, 0.0), (0.112, 0.258), (-0.135, 0.372)
    slope = math.dist(rim, top)
    F, R = ([to(s * r, *q) for s in (-1.0, 1.0)] for q, r in ((foot, r0), (rim, r1)))
    T = [to(s * r2, *top) for s in (-1.0, 1.0)] if level == 2 else [to(0.0, *top)]

    def at(t, z):
        return x + t * w, y + min(z / L.CAN_H, 1.0) * h

    def over(s, up):
        return mx + mw / 2 + S.m(s), my + S.m(up)
    B = K.new()
    B.face([F[0], F[1], R[1], R[0]], [at(0.36, 0.0), at(0.64, 0.0), at(0.64, 0.26), at(0.36, 0.26)])
    side, back = [at(0.18, 0.02), at(0.30, 0.24), at(0.08, 0.24)], [at(0.86, 0.02), at(0.98, 0.02)]
    if level == 2:
        B.face([R[0], R[1], T[1], T[0]], [over(-r1, 0.0), over(r1, 0.0), over(r2, slope), over(-r2, slope)])
        B.face([F[1], F[0], T[0], T[1]], back + [at(0.94, 0.24), at(0.90, 0.24)])
    else:
        B.face([R[0], R[1], T[0]], [over(-r1, 0.0), over(r1, 0.0), over(0.0, slope)])
        B.face([F[1], F[0], T[0]], back + [at(0.92, 0.24)])
    B.face([F[0], R[0], T[0]], side)
    B.face([F[1], R[1], T[-1]], side)
    return B


def rod(path, to, arm, n=3, phase=0.0):
    """A bent bar in a can's upright plane through (forward, up, radius)."""
    d = [YT._unit((b[0] - a[0], b[1] - a[1], 0.0)) for a, b in zip(path, path[1:])]
    rings = []
    for k, (f, u, r) in enumerate(path):
        e = YT._unit(YT._add(d[max(k - 1, 0)], d[min(k, len(d) - 1)]))
        ring = []
        for j in range(n):
            a = 2 * math.pi * (j + phase) / n
            s, v = r * math.cos(a), r * math.sin(a)
            ring.append(to(s, f - e[1] * v, u + e[0] * v))
        rings.append(ring)
    fn = K.patch(arm)
    return K.loft(rings, [fn] * (len(rings) - 1), fn, fn, smooth=True)


def can(i, level):
    name, to = L.CAN_SKIN[i], place(i)
    arm = name + "_arm"
    f0, f1, f2 = SPOUT
    if level == 0:
        return [body(i, 7, 0.0, True), rod([(f, u, 0.0145) for f, u in HANDLE], to, arm, 3, 0.75),
                rod(SPOUT, to, arm, 4, 0.5)]
    spout = tetra([to(-0.034, f0[0] - 0.01, 0.10), to(0.034, f0[0] - 0.01, 0.10), to(0.0, f0[0] - 0.02, 0.02),
                   to(0.0, f2[0] + 0.012, f2[1] + 0.012)], arm)
    if level == 1:
        return [body(i, 5, 0.0, False), spout,
                tetra([to(0.0, -0.145, 0.14), to(-0.020, -0.105, 0.378), to(0.020, -0.105, 0.378),
                       to(0.0, 0.085, 0.250)], arm)]
    return [wedge(i, level), spout] if level == 2 else [wedge(i, level)]


def parts(level):
    out = [trough(level)] + tap(level) + rack(level)
    for i in range(len(L.CAN_X)):
        out += can(i, level)
    return out


def footprint():
    """The ground outline: the trough, the tap post behind it and the rack's
    two posts, as the outline that takes them in."""
    x0, _x1, y0, _y1 = L.TROUGH
    back = L.RAIL_Y + L.RACK_W / 2
    a, b = L.TAP_X + L.TAP_W / 2, L.TAP_X - L.TAP_W / 2
    front = L.RAIL_Y - L.RACK_W / 2
    return [(x0, y0), (L.TROUGH[1], y0), (L.TROUGH[1], front), (L.HX, front), (L.HX, back), (a, back), (a, L.Y1),
            (b, L.Y1), (b, L.TROUGH[3]), (x0, L.TROUGH[3])]


P = YT.Prop(HERE, L, parts, footprint, levels=(0, 1, 2, 3))
K = P.kit

if __name__ == "__main__":
    P.main()
