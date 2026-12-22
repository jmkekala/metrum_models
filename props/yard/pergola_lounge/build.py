# SPDX-License-Identifier: GPL-3.0-or-later

"""Deterministic rebuild of pergola_lounge, a slatted pergola with a corner
sofa on its deck.

A 3.5 m square deck, a frame of four posts and four beams under open slats,
a low L-shaped sofa in one corner and a low table. Dimensions, atlas layout
and textures live in pergola_lounge_atlas.py beside this file; the kit is
scripts/yard_timber.py. From the repository root, textures first (system
Python with scipy and Pillow):

    python3 props/yard/pergola_lounge/pergola_lounge_atlas.py export
    blender --background --python props/yard/pergola_lounge/build.py

`-- facts` rewrites the sidecar alone, `-- variants` the sheet alone.

Every part is a closed solid, running a few millimetres into its neighbour;
the deck is solid down to the ground.

    LOD0  the deck's lip, square posts, four beams, eight slats, every
          cushion
    LOD1  three-sided posts and slats, the beams one frame, the sofa a seat
          and a back, its cushions painted
    LOD2  six slats, as much wider and deeper as they are fewer

The slats never close into a sheet: the sky shows through on every tier.

Pivot: on the ground at the deck's middle, which is the plan bounds'. Front:
the open side toward -Y, the sofa along the back and the -X side.
"""

import importlib
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import pergola_lounge_atlas as L  # noqa: E402
importlib.reload(L)            # an interactive session must not keep a stale layout
import yard_timber as YT  # noqa: E402

S = L.SHEET
ZD = L.Z_DECK


def deck(level):
    d, z = L.D, ZD
    skirt = S.strip_uv("skirt", lambda co: co[0] + co[1] + 4.0, lambda co: co[2])
    top = S.rect_uv("deck", lambda co: co[0] + d, lambda co: co[1] + d)
    if level:
        return K.box(-d, d, -d, d, 0.0, z, skirt, top, "dark")
    e, zl = d - L.LIP, z - L.DECK_T
    return YT.Fuse([K.box(-e, e, -e, e, 0.0, zl + 0.004, skirt, "dark", "dark"),
                    K.box(-d, d, -d, d, zl, z, skirt, top, "dark")])


def frame(level):
    out = []
    a = L.F - L.POST / 2.0
    z0, z1 = ZD - 0.01, L.Z_BEAM - L.BEAM_H + 0.01
    for x in (-a, a):
        for y in (-a, a):
            if level == 0:
                out.append(K.board("post", (x, y, z0), (x, y, z1), (0, -1, 0)))
            else:
                # a corner outward: the outline of the square post, near enough
                turn = {(-1, -1): 0.625, (1, -1): 0.875, (1, 1): 0.125, (-1, 1): 0.375}
                q = turn[(1 if x > 0 else -1, 1 if y > 0 else -1)]
                out.append(K.turned((x, y), [(0.078, z0), (0.078, z1)], 3,
                                    [("post", 0.0, 0.12, 0.36, False)], "end", "end",
                                    phase=3 * q))
    f, t = L.F, L.BEAM_T
    zb, zt = L.Z_BEAM - L.BEAM_H, L.Z_BEAM
    if level == 0:
        for s in (-1, 1):
            y, z = s * (f - t / 2), (zb + zt) / 2
            out.append(K.board("beam", (-f, y, z), (f, y, z), (0, s, 0)))
            out.append(K.board("beam", (y, t - f - 0.004, z), (y, f - t + 0.004, z), (s, 0, 0)))
    else:
        def ring(h, z):
            return [(-h, -h, z), (h, -h, z), (h, h, z), (-h, h, z)]
        w = S.strips["beam"][0]
        face = S.strip_uv("beam", lambda co: co[0] + co[1] + 4.0, lambda co: co[2] - zb)
        edge = S.strip_uv("beam", lambda co: co[0] + co[1] + 4.0, lambda co: w + t / 2)
        B, rings = K.new(), [ring(f, zb), ring(f, zt), ring(f - t, zt), ring(f - t, zb)]
        for i in range(4):
            for k in range(4):
                p, q = rings[i], rings[(i + 1) % 4]
                B.face([p[k], p[(k + 1) % 4], q[(k + 1) % 4], q[k]], edge if i % 2 else face)
        out.append(B)
    n = L.SLAT_N[level]
    wide = L.SLAT_W * L.SLAT_N[0] / n
    for i in range(n):
        x = -L.SLAT_X + 2 * L.SLAT_X * i / (n - 1)
        z = L.Z_TOP - L.SLAT_H / 2
        if level == 0:
            out.append(K.board("slat", (x, -L.SLAT_Y, z), (x, L.SLAT_Y, z), (1, 0, 0)))
            continue
        # a wedge, its flat side up
        h = L.SLAT_H * L.SLAT_N[0] / n
        u = 0.7 * i + L.SLAT_Y
        side = S.strip_uv("slat", lambda co: co[1] + u, lambda co: L.SLAT_H + (
            co[2] - L.Z_TOP) * L.SLAT_H / h)
        top = S.strip_uv("slat", lambda co: co[1] + u, lambda co: L.SLAT_H + (
            co[0] - x + wide / 2) * L.SLAT_W / wide)
        poly = [(x - wide / 2, -L.SLAT_Y, L.Z_TOP), (x + wide / 2, -L.SLAT_Y, L.Z_TOP),
                (x, -L.SLAT_Y, L.Z_TOP - h)]
        out.append(K.extrude(poly, (0.0, 2 * L.SLAT_Y, 0.0), [top, side, side],
                             K.patch("end"), K.patch("end")))
    return out


PLAN = S.rect_uv("sofa", lambda co: co[0] - L.SX, lambda co: co[1] - L.SY + L.RUN)


def along(strip, z0, depth=L.MOD):
    """A sofa strip on a face *depth* in from the sofa's outer lines, measured
    along either run from the outer corner, so its seams fall on the modules."""
    return S.strip_uv(strip, lambda co: co[0] - L.SX + L.SY - co[1] - depth,
                      lambda co: co[2] - z0)


def ell(inset, depth, z0, z1, inner, outer, ends, top, short=0.0):
    """An L-shaped prism *inset* from the sofa's outer lines and *depth*
    deep, both runs *short* of the sofa's ends."""
    x0, y1 = L.SX + inset, L.SY - inset
    x1, y0 = L.SX + L.RUN - short, L.SY - L.RUN + short
    ring = [(x0, y0), (x0 + depth, y0), (x0 + depth, y1 - depth), (x1, y1 - depth), (x1, y1),
            (x0, y1)]
    return K.SB.prism(K.new(), ring, z0, z1, [ends, inner, inner, ends, outer, outer], top,
                      K.patch("dark"))


def sofa(level):
    mod, pt, bt = L.MOD, L.PANEL_T, L.BACK_T
    seat, panel = along("seat", ZD), along("panel", ZD)
    back = along("back", ZD + L.SEAT_Z - 0.02, pt + bt)
    soft, end = K.patch("cushion"), K.patch("end")
    foot, zs, zb = ZD - 0.006, ZD + L.SEAT_Z, ZD + L.BACK_Z
    if level:
        return [ell(0.03, mod - 0.03, foot, zs, seat, panel, seat, PLAN),
                ell(0.0, pt + bt, foot + 0.002, zb, back, panel, soft, PLAN, short=0.004)]
    out = [ell(0.02, mod - 0.05, foot, ZD + L.BASE_Z, seat, panel, seat, K.patch("dark")),
           ell(0.0, pt, foot + 0.002, ZD + L.PANEL_Z, end, panel, end, PLAN)]
    zc = ZD + L.BASE_Z - 0.01
    g, sx, sy = 0.006, L.SX, L.SY               # half the gap between two cushions
    s, b = pt + 0.004, pt + bt
    for k in range(3):
        a0, a1 = k * mod + g, (k + 1) * mod - g
        # along the back, the first the corner's; then down the side
        out.append(K.box(sx + (s if k == 0 else a0), sx + a1, sy - mod, sy - s, zc, zs,
                         seat, PLAN, "dark"))
        lo = sx + (s if k == 0 else a0)
        out.append(K.box(lo, sx + a1, sy - b, sy - s - 0.002, zs - 0.008, zb,
                         [back, soft, back, soft], PLAN, "dark"))
        if k:
            out.append(K.box(sx + s, sx + mod, sy - a1, sy - a0, zc, zs, seat, PLAN, "dark"))
            top = sy - (b + g if k == 1 else a0)
            out.append(K.box(sx + s + 0.002, sx + b, sy - a1, top, zs - 0.008, zb,
                             [soft, back, soft, back], PLAN, "dark"))
    return out


def table():
    x, y, h, z = L.TABLE
    top = S.rect_uv("table", lambda co: co[0] - x + h, lambda co: co[1] - y + h)
    a = S.rect_uv("table_side", lambda co: co[0] - x + h, lambda co: co[2] - ZD)
    b = S.rect_uv("table_side", lambda co: co[1] - y + h, lambda co: co[2] - ZD)
    return K.box(x - h, x + h, y - h, y + h, ZD - 0.006, ZD + z, [a, b, a, b], top, "dark")


def parts(level):
    return [deck(level)] + frame(level) + sofa(level) + [table()]


FOOTPRINT = [(-L.D, -L.D), (L.D, -L.D), (L.D, L.D), (-L.D, L.D)]
P = YT.Prop(HERE, L, parts, FOOTPRINT)
K = P.kit

if __name__ == "__main__":
    P.main()
