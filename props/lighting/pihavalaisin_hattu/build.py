# SPDX-License-Identifier: GPL-3.0-or-later

"""Deterministic rebuild of pihavalaisin_hattu, a yard lamp: a ribbed cone
under a wide flat hat on top of a stepped pole.

Dimensions, atlas layout and textures live in pihavalaisin_atlas.py beside
this file; the kit is scripts/yard_timber.py. From the repository root,
textures first (system Python with scipy and Pillow):

    python3 props/lighting/pihavalaisin_hattu/pihavalaisin_atlas.py export
    blender --background --python props/lighting/pihavalaisin_hattu/build.py

`-- variants` after the build renders variants.png alone. Two closed solids
of revolution on every tier, the pole running a little way into the head:

    LOD0  pole of eight sides, head of sixteen
    LOD1  six and twelve, the holder one cone, the hat's edge a knife's
    LOD2  four and eight, the hat one cone

The head has corners on both plan axes on every tier, so each keeps LOD0's
plan bounds. The cone is lit from the emission mask, off as shipped.

Pivot: on the ground on the pole's axis. No front; the hatch looks -Y.
"""

import functools
import importlib
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import pihavalaisin_atlas as L  # noqa: E402
importlib.reload(L)            # an interactive session must not keep a stale layout
import asset_build  # noqa: E402
import yard_timber as YT  # noqa: E402


def solid(rings, n, phase, skins, foot, top, sharp):
    """A solid of revolution of *n* sides through the (radius, z) *rings*, the
    first corner *phase* n-ths of a turn from +X. *skins*, one a band, are
    fn(t, end, co) -> atlas pixels: t the share of the way round, 0 at the
    back, and end 0 or 1 the band's lower or upper ring. *top* closes it, a
    height for a point there, else a UV function for a flat end. Shaded
    round; the rings numbered in *sharp* stay sharp."""
    B = K.new()
    turn = [(k + phase) / n for k in range(n + 1)]
    pts = [[(r * math.cos(2 * math.pi * t), r * math.sin(2 * math.pi * t), z) for t in turn[:n]]
           for r, z in rings]
    for a, b, skin in zip(pts, pts[1:], skins):
        for k in range(n):
            j = (k + 1) % n
            t0, t1 = turn[k] - 0.25, turn[k + 1] - 0.25          # 0 at +Y
            B.face([a[k], a[j], b[j], b[k]],
                   [skin(t0, 0, a[k]), skin(t1, 0, a[j]), skin(t1, 1, b[j]), skin(t0, 1, b[k])], smooth=True)
    B.face(pts[0], foot)
    if isinstance(top, tuple):
        z, fn = top
        for k in range(n):
            B.face([pts[-1][k], pts[-1][(k + 1) % n], (0.0, 0.0, z)], fn, smooth=True)
    else:
        B.face(pts[-1], top)
    for i in sharp:
        ring = {B.v(p) for p in pts[i]}
        for e in B.bm.edges:
            if e.verts[0] in ring and e.verts[1] in ring:
                e.smooth = False
    return B


def pole(level):
    n = (8, 6, 4)[level]
    fat = (1.0, 1.03, 1.15)[level]             # the corner radius: the same width with fewer sides
    x, y, _, _ = L.SHEET.rects["pole"]

    def skin(t, end, co):                      # there and back: V 0 behind, its full height in front
        return x + L.m(co[2]), y + L.m(math.pi * L.R_LOW) * (1.0 - abs(2.0 * (t % 1.0) - 1.0))
    rings = [(L.R_LOW, 0.0), (L.R_LOW, L.Z_STEP), (L.R_TOP, L.Z_NECK), (L.R_TOP, L.Z_POLE)]
    end = L.SHEET.patch_uv("metal")
    return solid([(r * fat, z) for r, z in rings], n, 0.5 if n == 6 else 0.0, [skin] * 3, end, end, (1, 2))


def head(level):
    n, S = (16, 12, 8)[level], L.SHEET
    band = lambda name, v0, v1: (lambda t, end, co: (                    # noqa: E731
        t * S.size, S.rows[name][0] + (v0, v1)[end]))
    hub = L.RIM[0][0]
    above = S.rect_uv("hat", lambda co: co[0] + hub, lambda co: co[1] + hub)
    below = S.rect_uv("below", lambda co: co[0] + hub, lambda co: co[1] + hub)
    flat = lambda fn: (lambda t, end, co: fn(co))                        # noqa: E731
    cone = band("lens", 0.0, L.LENS_PX)
    if level == 0:
        rings = [*L.HOLDER, L.LENS, *L.RIM, L.CROWN]
        skins = [band("holder", 0.0, L.m(0.095)), band("holder", L.m(0.100), L.m(0.121)), cone,
                 flat(below), band("rim", 0.5, L.m(0.030) - 0.5), flat(above)]
        sharp = (0, 1, 2, 3, 4, 5)
    else:
        edge = (L.RIM[0][0], (L.RIM[0][1] + L.RIM[1][1]) / 2)
        rings = [L.HOLDER[0], L.HOLDER[2], L.LENS, edge] + ([L.CROWN] if level == 1 else [])
        skins = [band("holder", 0.0, L.m(0.121)), cone, flat(below)] + ([flat(above)] if level == 1 else [])
        sharp = (0, 1, 2, 3)
    return solid(rings, n, 0.0, skins, S.patch_uv("metal"), (L.Z_TOP, above), sharp)


def parts(level):
    return [pole(level), head(level)]


P = YT.Prop(HERE, L, parts, None, pivot=(0.0, 0.0, 0.0))
K = P.kit
# the kit's props are unlit: this one takes an emission mask, which holds the
# light's own colour, so the reference factor is white
P.asset = asset_build.Asset(L.ASSET, HERE, L.VARIANTS, L.DEFAULT_VARIANT, tint=(1.0, 1.0, 1.0),
                            levels=(0, 1, 2), pivot=(0.0, 0.0, 0.0))
# variants.png frames a slender thing: a narrow column keeps its renders small
P.asset.render_variants = functools.partial(P.asset.render_variants, tile_w=320)

if __name__ == "__main__":
    P.asset.main(P.build_all)      # lighting ships no sidecar
