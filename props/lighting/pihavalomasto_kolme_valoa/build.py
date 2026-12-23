# SPDX-License-Identifier: GPL-3.0-or-later

"""Rebuild of pihavalomasto_kolme_valoa: a 12 m yard light mast, three heads.

    python3 pihavalomasto_atlas.py export
    blender --background --python build.py

builds the three tiers, exports them and renders the previews; `-- variants`
after it renders the day and night sheet alone. A lamp ships no facts sidecar.
The numbers are pihavalomasto_atlas.py's.

    LOD0  twelve-sided pole with a saddle under the crossbar, chamfered heads
          on two brackets each
    LOD1  eight sides, no saddle, a plainer head on one bracket
    LOD2  six sides, plain boxes for the heads

Closed solids: the pole with its footing, the crossbar, and each head and
bracket, whose ends lie inside their neighbours. Every tier has the same plan
bounds, set by the footing and the heads.
"""

import functools
import importlib
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import pihavalomasto_atlas as L  # noqa: E402
importlib.reload(L)

import pysakointivalaisin as PV  # noqa: E402
import yard_timber as YT  # noqa: E402

SHEET, m = L.SHEET, L.SHEET.m
SIDES = (12, 8, 6)
# drawn out so that few sides read as wide as the round pole: LOD0 and LOD1 on
# average, LOD2, seen from farthest, a few per cent over
WIDEN = PV.WIDEN[:2] + (1.08,)


def builder():
    return P.kit.SB.Builder(SHEET.size, digits=6)


def pole(level):
    n, k = SIDES[level], WIDEN[level]
    collar, shaft = PV.ring_unit(n, True), PV.ring_unit(n)
    B = builder()
    top = SHEET.rect_uv("collar_top", lambda co: L._K * (co[0] + L.R_COLLAR),
                        lambda co: L._K * (co[1] + L.R_COLLAR))
    cap = P.kit.patch("cap")
    foot = (L.R_FOOT * k, L.Z_COLLAR)

    def at(z):
        return (L.r_pole(z) * k, z)
    if level == 0:
        s = L.R_COLLAR - L.CHAMFER
        prof = [((L.R_COLLAR, 0.0), (L.R_COLLAR, L.Z_COLLAR - L.CHAMFER), "collar_side"),
                ((L.R_COLLAR, L.Z_COLLAR - L.CHAMFER), (s, L.Z_COLLAR), top),
                ((s, L.Z_COLLAR), foot, top),
                (foot, at(L.Z_SEAM), "pole_low"), (at(L.Z_SEAM), at(L.Z_SLEEVE), "pole_high"),
                (at(L.Z_SLEEVE), (L.R_SLEEVE, L.Z_SLEEVE), cap),
                ((L.R_SLEEVE, L.Z_SLEEVE), (L.R_SLEEVE, L.Z_BAR - L.BAR + 0.01), "pole_high")]
    else:
        prof = [((L.R_COLLAR, 0.0), (L.R_COLLAR, L.Z_COLLAR), "collar_side"),
                ((L.R_COLLAR, L.Z_COLLAR), foot, top),
                (foot, at(L.Z_SEAM), "pole_low"), (at(L.Z_SEAM), at(L.Z_BAR), "pole_high")]

    def ring(r, z):
        return [(r * a, r * b, z) for a, b in (collar if r > 2 * L.R_FOOT else shaft)]
    for (r0, z0), (r1, z1), skin in prof:
        lo, hi = ring(r0, z0), ring(r1, z1)
        for i in range(n):
            j = (i + 1) % n
            uv = skin
            if isinstance(skin, str):
                x, y, w, _ = SHEET.rects[skin]
                base = L.Z_SEAM if skin == "pole_high" else 0.0
                uv = [(x + t * w, y + m(z - base)) for t, z in
                      ((i / n, z0), ((i + 1) / n, z0), ((i + 1) / n, z1), (i / n, z1))]
            B.face([lo[i], lo[j], hi[j], hi[i]], uv, smooth=isinstance(skin, str))
    B.face(list(reversed(ring(*prof[0][0]))), P.kit.patch("under"))
    B.face(ring(*prof[-1][1]), cap)
    for e in B.bm.edges:                    # round about the axis, sharp at its rings
        p, q = e.verts
        e.smooth = abs(p.co.z - q.co.z) > 1e-6 or abs(p.co.z - L.Z_SEAM) < 1e-6
    return B


def crossbar(level):
    """A square tube; its four sides lie side by side on the sheet."""
    B, b = builder(), L.BAR
    x, y, w, _ = SHEET.rects["bar"]
    sec = [(-b, -b), (b, -b), (b, b), (-b, b)]
    ends = [[(s * L.BAR_X, p, L.Z_BAR + q) for p, q in sec] for s in (-1, 1)]
    for i in range(4):
        j, u0, u1 = (i + 1) % 4, x + w * i / 4, x + w * (i + 1) / 4
        B.face([ends[0][i], ends[0][j], ends[1][j], ends[1][i]],
               [(u0, y), (u1, y), (u1, y + m(2 * L.BAR_X)), (u0, y + m(2 * L.BAR_X))])
    for e in ends:
        B.face(e, P.kit.patch("cap"))
    return B


def place(x0):
    """(a, t, h) of the head at x0 to the build frame."""
    c, s = math.cos(L.TILT), math.sin(L.TILT)
    return lambda a, t, h: (x0 + t, -(a * c - h * s), L.Z_BAR + a * s + h * c)


def neck(at, t, w, d, a1, n=4):
    """A bracket from inside the crossbar to inside the head, *w* wide; with
    three sides its flat one is up."""
    B, fn = builder(), P.kit.patch("neck")
    sec = [(t - w / 2, -d / 2), (t + w / 2, -d / 2), (t + w / 2, d / 2), (t - w / 2, d / 2)]
    sec = sec if n == 4 else [(t, -d / 2)] + sec[2:]
    near, far = ([at(a, p, q) for p, q in sec] for a in (0.0, a1))
    for i in range(n):
        j = (i + 1) % n
        B.face([near[i], near[j], far[j], far[i]], fn)
    B.face(near, fn)
    B.face(far, fn)
    return B


def head(level, at):
    a0, a1, t = L.A0, L.A1, L.HALF
    c = (0.06, 0.05, 0.0)[level]
    if c:
        out = [(a0, -t + c), (a0, t - c), (a0 + c, t), (a1 - c / 2, t), (a1, t - c / 2),
               (a1, -t + c / 2), (a1 - c / 2, -t), (a0 + c, -t)]
        if level == 1:
            out = [(a0, -t + c), (a0, t - c), (a0 + c, t), (a1, t), (a1, -t), (a0 + c, -t)]
    else:
        out = [(a0, -t), (a0, t), (a1, t), (a1, -t)]
    mid, k = (a0 + a1) / 2, (0.93, 0.95, 0.96)[level]
    low = [(a, s, L.H_LOW) for a, s in out]
    crown = [(mid + (a - mid) * k, s * k, L.H_TOP) for a, s in out]
    rings = [low, [(a, s, L.H_MID) for a, s in out], crown] if level == 0 else [low, crown]
    B, flat, n = builder(), P.kit.patch("head_side"), len(out)
    for r, (lo, hi) in enumerate(zip(rings, rings[1:])):
        for i in range(n):
            j = (i + 1) % n
            quad = [lo[i], lo[j], hi[j], hi[i]]
            B.face([at(*p) for p in quad],
                   [L.head_px("head_top", a, s) for a, s, _ in quad] if r else flat)
    B.face([at(*p) for p in crown], [L.head_px("head_top", a, s) for a, s, _ in crown])
    B.face([at(*p) for p in low], [L.head_px("head_under", a, s) for a, s, _ in low])
    return B


def parts(level):
    out = [pole(level), crossbar(level)]
    for x0 in L.HEADS:
        at = place(x0)
        out.append(head(level, at))
        if level == 0:
            out += [neck(at, t, 0.05, 0.04, L.A0 + 0.03) for t in L.NECKS]
        else:
            out.append(neck(at, 0.0, 0.10, 0.04, L.A0 + 0.03, 4 if level == 1 else 3))
    return out


# the pivot is the footing's centre, which the plan bounds' is not
P = YT.Prop(HERE, L, parts, None, pivot=(0.0, 0.0, 0.0))
BUILD = P.asset
BUILD.night_lit, BUILD.tint = True, (1.0, 1.0, 1.0)     # the light's colour is in the mask
BUILD.render_variants = functools.partial(PV.render_sheet, BUILD)
build_all = P.build_all

if __name__ == "__main__":
    BUILD.main(build_all)
