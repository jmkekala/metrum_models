# SPDX-License-Identifier: GPL-3.0-or-later

"""Deterministic rebuild of palju, the wood-fired hot tub.

A staved round tub 1.7 m across with a box stove outside it, its flue and a
two-tread step. Dimensions, atlas layout and textures live in palju_atlas.py
beside this file; the kit is scripts/yard_timber.py. From the repository
root, textures first (system Python with scipy and Pillow):

    python3 props/yard/palju/palju_atlas.py export
    blender --background --python props/yard/palju/build.py

`-- facts` rewrites the sidecar alone, `-- variants` the sheet alone.

The tub, the stove, the flue and the step are closed solids of their own,
all standing on the ground.

    LOD0  20 sides, the liner's lip over the staves, the flue's guard, two
          pipes from the stove, the treads' nosings
    LOD1  16 sides, the lip painted, the flue four-sided, no pipes, the step
          one stair block
    LOD2  12 sides, the flue one taper

The sunk water, the stove, the flue with its cap and the step stay on every
tier.

Pivot: on the ground at the plan bounds' centre, stove and step included.
No front.
"""

import importlib
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import palju_atlas as L  # noqa: E402
importlib.reload(L)            # an interactive session must not keep a stale layout
import yard_timber as YT  # noqa: E402

S = L.SHEET
TUB = (L.CX, L.CY)


def tub(level):
    n = (20, 16, 12)[level]                     # fours: corners on both axes
    g, r = L.GIRTH, L.R
    foot, lip = L.H - L.LIP_H, L.LIP_H
    water = S.rect_uv("water", lambda co: co[0] - L.CX + L.R_IN, lambda co: co[1] - L.CY + L.R_IN)
    top = ("rim", lip, lip + L.RIM_W, g, False)
    inside = ("liner", L.H - L.WATER, 0.0, g, True)
    if level == 0:
        out = r - L.LIP_OUT
        prof = [(out, 0.0), (out, foot), (r, foot), (r, L.H), (L.R_IN, L.H),
                (L.R_IN - 0.01, L.WATER)]
        gaps = [("staves", 0.0, foot, g, True), ("rim", 0.01, 0.02, g, False),
                ("rim", 0.0, lip, g, False), top, inside]
    else:
        # one face up to the rim, the lip painted along its top
        prof = [(r, 0.0), (r, L.H), (L.R_IN, L.H), (L.R_IN - 0.01, L.WATER)]
        gaps = [("staves", 0.0, L.H, g, True), top, inside]
    return K.turned(TUB, prof, n, gaps, "dark", water)


def stove(level):
    (x0, x1), w = L.STOVE_X, L.STOVE_W / 2.0
    y0, y1, z = L.CY - w, L.CY + w, L.STOVE_H
    side = S.rect_uv("stove_side", lambda co: co[0] - x0, lambda co: co[2])
    door = S.rect_uv("stove_door", lambda co: y1 - co[1], lambda co: co[2])
    back = S.rect_uv("stove_side", lambda co: co[1] - y0, lambda co: co[2])
    top = S.rect_uv("stove_top", lambda co: co[0] - x0, lambda co: co[1] - y0)
    out = [K.box(x0, x1, y0, y1, 0.0, z, [side, back, side, door], top, "dark")]
    at, foot = (L.FLUE_X, L.CY), z - 0.01
    hg, hf = L.GUARD_Z - L.STOVE_H, L.FLUE_Z - L.GUARD_Z
    girth = 2 * math.pi * L.GUARD_R
    guard = ("guard", 0.0, hg, girth, True)
    pipe = ("flue", 0.0, hf, girth, True)
    under, over = ("flue", hf - 0.03, hf - 0.01, girth, False), ("flue", 0.05, 0.12, girth, True)
    if level == 0:
        n, prof = 8, [(L.GUARD_R, foot), (L.GUARD_R, L.GUARD_Z), (L.FLUE_R, L.GUARD_Z + 0.004),
                      (L.FLUE_R, L.FLUE_Z), (L.CAP_R, L.FLUE_Z + 0.012), (0.02, L.CAP_Z)]
        gaps = [guard, ("flue", 0.0, 0.02, girth, False), pipe, under, over]
    else:
        # four sides, a little wider so that a flat side is not thinner than the round pipe
        n, k = 4, 1.2
        prof = [(k * L.GUARD_R, foot), (k * L.FLUE_R, L.GUARD_Z), (k * L.FLUE_R, L.FLUE_Z),
                (k * L.CAP_R, L.FLUE_Z + 0.012), (0.02, L.CAP_Z)]
        gaps = [guard, pipe, under, over]
        if level == 2:
            del prof[1]
            gaps[:2] = [("flue", 0.0, hf, girth, True)]
    out.append(K.turned(at, prof, n, gaps, "dark", "cap", phase=0.5))
    if level == 0:
        for zp in (0.20, 0.58):
            out.append(K.tube("flue", [(x1 - 0.01, L.CY, zp), (x1 + L.STOVE_GAP + 0.03, L.CY, zp)],
                              0.032, n=5, end="steel"))
    return out


def step(level):
    """Two treads on a boarded block, its back run into the staves."""
    w = L.STEP_W / 2.0
    y0 = L.CY - L.R - L.STEP_D
    yb = L.CY - L.R * math.cos(math.pi / 12) + 0.05       # past the flattest tier's side
    nose = L.NOSE if level == 0 else 0.0
    t = L.TREAD_T if level == 0 else 0.0
    low, high = (z - t + (0.004 if t else 0.0) for z in L.STEP_Z)
    ym = y0 + L.TREAD - 0.01
    x0, x1 = L.CX - w + nose, L.CX + w - nose
    ring = [(y0 + nose, 0.0), (yb, 0.0), (yb, high), (ym + nose, high), (ym + nose, low),
            (y0 + nose, low)]

    def riser(z0):
        return S.rect_uv("riser", lambda co: co[0] - L.CX + w, lambda co: co[2] - z0)

    def tread(ya, k):
        return S.strip_uv("tread", lambda co: co[0] + 2.0 + k, lambda co: min(co[1] - ya, L.TREAD))
    cheek = S.rect_uv("cheek", lambda co: co[1] - y0, lambda co: co[2])
    dark = K.patch("dark")
    out = [K.extrude([(x0, y, z) for y, z in ring], (x1 - x0, 0.0, 0.0),
                     [dark, dark, tread(ym, 0.0), riser(L.STEP_Z[0]), tread(y0, 1.1), riser(0.0)],
                     cheek, cheek)]
    if level == 0:
        for z, ya, yc in ((L.STEP_Z[0], y0, y0 + L.TREAD), (L.STEP_Z[1], ym, yb - 0.004)):
            y = (ya + yc) / 2.0
            out.append(K.board("tread", (L.CX - w, y, z - L.TREAD_T / 2),
                               (L.CX + w, y, z - L.TREAD_T / 2), (0, 0, 1), W=yc - ya))
    return out


def parts(level):
    return [tub(level)] + stove(level) + step(level)


def footprint():
    """The tub's round, squared off to the step and the stove."""
    x0, x1 = L.STOVE_X
    y, w = L.CY, L.STEP_W / 2.0
    ys = y - L.R - L.STEP_D
    ring = [(L.CX + L.R * math.cos(a), y + L.R * math.sin(a))
            for a in (k * math.pi / 8 for k in range(-3, 8))]
    a = L.STOVE_W / 2.0
    # +X round over +Y to the stove, then the -Y side to the step
    ring = [(L.CX + w, y - math.sqrt(L.R ** 2 - w ** 2))] + ring[1:]
    ring += [(L.CX - math.sqrt(L.R ** 2 - a ** 2), y + a), (x0, y + a), (x0, y - a),
             (L.CX - math.sqrt(L.R ** 2 - a ** 2), y - a)]
    ring += [(L.CX + L.R * math.cos(t), y + L.R * math.sin(t))
             for t in (9 * math.pi / 8, 10 * math.pi / 8)]
    ring += [(L.CX - w, y - math.sqrt(L.R ** 2 - w ** 2)), (L.CX - w, ys), (L.CX + w, ys)]
    return ring


P = YT.Prop(HERE, L, parts, footprint)
K = P.kit

if __name__ == "__main__":
    P.main()
