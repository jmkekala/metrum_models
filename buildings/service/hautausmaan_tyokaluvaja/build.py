# SPDX-License-Identifier: GPL-3.0-or-later

"""Deterministic rebuild of hautausmaan_tyokaluvaja, all four LOD tiers.

    blender --background source.blend --python build.py

builds, exports, renders preview.png and variants.png, and writes the facts
sidecar; `-- facts` and `-- variants` after it do one thing alone. Bake the
textures first (python3 facade_atlas.py export): the UVs index into the
atlas, and the renders read it.

A churchyard's tool shed of the 1930s to 50s: lime render on a low plinth of
split granite, a steep seamed sheet roof, a pair of tarred board doors in the
front gable, a small-paned window in either long side and a louvre high in
either gable. Build frame: x along the front and y back from it, both from the shed's
middle, z up (facade_atlas.py).

Construction. The walls and the roof are one closed shell; the rafters' tails
under the eaves are closed solids of their own, GAP clear of it (mill_build).
The roof's edges set the plan on every tier.
"""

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
import shell_build as SB  # noqa: E402
from mill_build import GAP  # noqa: E402
from shell_build import Frame  # noqa: E402

asset_build.check_toolchain()
BUILD = asset_build.Asset(L.ASSET, HERE, L.VARIANTS, L.DEFAULT_VARIANT, tint=L.MK.LIT_FACTOR)
K = MB.Kit(L.ATLAS, L.R, L.PATCHES)
P = K.P

HX, HY, Z1, TAN = L.HX, L.HY, L.Z1, L.TAN
FRAMES = {n: Frame(*w[:2]) for n, w in L.WALLS.items()}
X1, Y1 = HX + L.EAVE, HY + L.VERGE              # the roof's edges
VENT_LAST = 2                                   # the louvres lie flat beyond this tier; doors and windows never do


def under(x):
    """The roof's underside over plan *x*."""
    return L.APEX - abs(x) * TAN


def picture(name):
    """Wall *name*'s picture: s along the wall, z from the ground."""
    fr, (x, y, _w, _h, p) = FRAMES[name], L.R[name]
    return lambda co: (x + fr.s_of(co) * p, y + co[2] * p)


def opening(o):
    _n, s, z, w, h = o
    return (s - w / 2, s + w / 2, z, z + h)


# ==================================================================== the shell
def walls(S, B, level):
    """The four walls to the roof's underside, their openings cut back."""
    for name, (_p, _q, items) in L.WALLS.items():
        fr, uv = FRAMES[name], picture(name)
        foot, holes = [(0.0, 0.0)], []
        for o in items:
            vent = o[0].startswith("vent")
            if vent and level > VENT_LAST:
                continue
            rect, deep = opening(o), L.DEPTH[o[0]]
            if o[0] == "door":
                foot += DF.notch(rect)
                DF.recess(B, fr, rect, 0.0, -deep, uv, P("reveal"), L.FLOOR)
            else:
                holes.append(SB.rect_poly(rect))
                SB.recess(B, fr, holes[-1], 0.0, -deep, uv, [P("reveal" if vent else "sill")] + [P("reveal")] * 3)
        head = [(fr.L, 0.0), (fr.L, Z1)] + ([(fr.L / 2, L.APEX)] if name in ("front", "rear") else []) + [(0.0, Z1)]
        S.add(fr.P, foot + head, uv, holes)
    S.rect(lambda x, y: (x, y, 0.0), -HX, HX, -HY, HY, P("dark"))


def roof(S):
    """Two slopes with their edges and undersides. A slope's V runs up from
    its eave; U runs along Y the way that reads unmirrored from outside."""
    top = L.ROOF_T
    for side, name in ((1.0, "slope_r"), (-1.0, "slope_l")):
        def along(co, side=side):
            return side * co[1] + Y1

        def lift(co, side=side):
            return (X1 - side * co[0]) / L.COS
        x, y, _w, _h, p = L.R[name]
        S.rect(lambda a, b, s=side: (s * a, b, under(a) + top), 0.0, X1, -Y1, Y1,
               lambda co, x=x, y=y, u=along, v=lift: (x + u(co) * p, y + v(co) * p))
        ex, ey, _w, _h, _p = L.R["eave"]
        S.rect(lambda b, z, s=side: (s * X1, b, z), -Y1, Y1, under(X1), under(X1) + top,
               lambda co, u=along: (ex + u(co) * p, ey + (co[2] - under(X1)) * p))
        ux, uy, _w, _h, _p = L.R["under_eave"]
        S.rect(lambda a, b, s=side: (s * a, b, under(a)), HX, X1, -Y1, Y1,
               lambda co: (ux + (co[1] + Y1) * p, uy + (X1 - abs(co[0])) / L.COS * p))
        for end in (-1.0, 1.0):
            vx, vy, _w, _h, _p = L.R["verge"]
            S.add(lambda a, t, s=side, e=end: (s * a, e * Y1, under(a) + t * top),
                  [(0.0, 0.0), (X1, 0.0), (X1, 1.0), (0.0, 1.0)],
                  lambda co: (vx + (X1 - abs(co[0])) / L.COS * p, vy + (co[2] - under(co[0])) * p))
            bx, by, _w, _h, _p = L.R["under_verge"]
            S.rect(lambda a, b, s=side, e=end: (s * a, e * b, under(a)), 0.0, HX, HY, Y1,
                   lambda co: (bx + (HX - abs(co[0])) / L.COS * p, by + (Y1 - abs(co[1])) * p))


def tails(level):
    """The rafters' tails under both eaves, cut upright at their ends. The
    four at the corners, which stand in the gables' outline, are whole
    through the third tier; the others taper in the second and then go."""
    a, b, h = HX + GAP, X1 - 0.03, L.TAIL_H / L.COS
    g = GAP / L.COS
    ring = [(a, under(a) - h), (b, under(b) - h * 0.8), (b, under(b) - g), (a, under(a) - g)]
    skins = [P("tail"), P("tail_end"), P("tail"), P("tail")]
    out = []
    for side in (1.0, -1.0):
        for y in L.TAILS if level < 3 else ():
            corner = y in (L.TAILS[0], L.TAILS[-1])
            if level == 2 and not corner:
                continue
            n = 4 if corner or not level else 3
            out.append(K.extrude(ring[:n], lambda x, z, t, s=side: (s * x, t, z), y - L.TAIL_W / 2,
                                 y + L.TAIL_W / 2, skins[:n], P("tail")))
    return out


# ================================================================== assembly
def build_lod(level):
    S, B = MB.Shell(), K.builder()
    walls(S, B, level)
    roof(S)
    S.build(B)
    return MB.assemble("%s_LOD%d" % (L.ASSET, level), [B] + tails(level))


# ==================================================================== checks
def check_layout():
    """What has to agree before any geometry is worth looking at."""
    bad = []
    for name, (_p, _q, items) in L.WALLS.items():
        for o in items:
            s0, s1, z0, z1 = opening(o)
            e = L.BAND + 0.3
            head = Z1 if name in ("left", "right") else L.APEX - max(abs(s0 - HX), abs(s1 - HX)) * TAN
            if s0 < e or s1 > FRAMES[name].L - e or z1 + L.BAND > head - 0.1:
                bad.append("%s: %s crowds a corner or the roof" % (name, o[0]))
            if o[0] == "door":
                bad += DF.problems(L.FLOOR, "the door", (s0, s1, z0, z1), L.DEPTH["door"])
            elif z0 - L.BAND < L.PLINTH:
                bad.append("%s: %s stands in the plinth" % (name, o[0]))
    if max(abs(t) for t in L.TAILS) + L.TAIL_W / 2 > HY:
        bad.append("a rafter's tail stands past the walls")
    return bad


def build_all():
    """Build every tier; the tier bookkeeping is asset_build's."""
    return BUILD.build_all(check_layout, build_lod)


# ===================================================================== facts
def facts():
    """The facts sidecar's per-asset half, in the build frame: one floor on
    the ground, open to the roof, and the pair of doors people and barrows
    use. Inside its walls, 0.30 m thick."""
    t = 0.30
    _n, s, z, _w, _h = L.WALLS["front"][2][0]
    return {
        "hero": False, "dwellings": 0,
        "footprint": [(-HX, -HY), (HX, -HY), (HX, HY), (-HX, HY)],
        "storeys": [(0.0, 4 * (HX - t) * (HY - t))],
        "doors": [model_facts.wall_door("doors", "entrance", *L.WALLS["front"][:2], s, z, L.LEAF_W, L.LEAF_H, True)],
        "passages": [],
    }


if __name__ == "__main__":
    BUILD.main(build_all, facts)
