# SPDX-License-Identifier: GPL-3.0-or-later

"""Deterministic rebuild of ulokehylly_terastangot, all four LOD tiers.

    python3 facade_atlas.py export
    blender --background --python build.py

builds, exports, renders the previews and writes the facts sidecar; `-- facts`
after it writes the sidecar alone. Bake the textures first: the UVs index into
the atlas, and the renders read it.

A double-sided cantilever rack in a works yard with bars, tubes, pipes, angles
and flats on its arms. facade_atlas.py holds the sizes and names every load.
Build frame: x along the rack from its middle, y from its middle plane, the
front at -Y, z up.

Construction. Disjoint closed solids in one mesh, GAP apart (mill_build): a
column, a foot, an arm, a tie and a load each. A load is its section's outline
drawn along x; a farther tier keeps fewer of the outline's corners.

    LOD0  columns with their I section, stops on the arms, a ridge a bar
    LOD1  box columns; a ridge a bar still, with fewer corners
    LOD2  no stops, thin bars in smooth bundles, pipes and angles still ridged,
          no thin loose bar
    LOD3  arms on the empty levels alone; the light between the levels stays
"""

import importlib
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import facade_atlas as L  # noqa: E402  (the sizes and loads shared with the atlas)
importlib.reload(L)       # an interactive session must not keep a stale layout

sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "scripts"))
import asset_build  # noqa: E402
import mill_build as MB  # noqa: E402
import shell_build as SB  # noqa: E402

asset_build.check_toolchain()
BUILD = asset_build.Asset(L.ASSET, HERE, L.VARIANTS, L.DEFAULT_VARIANT, night_lit=False)
K = MB.Kit(L.ATLAS, L.R, L.PATCHES)
P, GAP = K.P, L.GAP


def on(name, u, v):
    """A mapping onto region *name*: *u(co)* and *v(co)* in metres."""
    x, y, _w, _h, p = L.R[name]
    return lambda co: (x + u(co) * p, y + v(co) * p)


# =================================================================== frame
def column(cx, level):
    b, h, tf, tw = L.COL_B, L.COL_H, L.COL_TF, L.COL_TW
    flange = on("flange", lambda c: c[0] - cx + b, lambda c: c[2])
    web = on("web", lambda c: c[1] + h, lambda c: c[2])
    if level == 0:
        ring = [(-b, -h), (b, -h), (b, -h + tf), (tw, -h + tf), (tw, h - tf), (b, h - tf),
                (b, h), (-b, h), (-b, h - tf), (-tw, h - tf), (-tw, -h + tf), (-b, -h + tf)]
        e, d = P("edge"), P("dark")
        sides = [flange, e, d, web, d, e, flange, e, d, web, d, e]
    else:
        ring, sides = [(-b, -h), (b, -h), (b, h), (-b, h)], [flange, web, flange, web]
    return K.extrude(ring, lambda p, q, z: (cx + p, q, z), L.FOOT_H + GAP, L.ZE, sides, P("steel"))


def foot(cx, level):
    y, z, s, w = L.YE, L.FOOT_H, L.PIN, L.FOOT_W / 2
    ring = [(-y, 0.0), (y, 0.0), (y, z), (-y, z)] if level > 1 else \
        [(-y, 0.0), (y, 0.0), (y, z + s), (y - 0.03, z + s), (y - 0.03, z), (-y + 0.03, z), (-y + 0.03, z + s),
         (-y, z + s)]
    side = on("foot", lambda c: c[1] + y, lambda c: c[2])
    edges = [P("dark")] + [P("steel")] * (len(ring) - 1)
    return K.extrude(ring, lambda p, q, a: (cx + a, p, q), -w, w, edges, side)


def arm(cx, s, z, level):
    r, t, w = L.COL_H + GAP, L.ARM_OUT, L.ARM_W / 2
    ring = [(r, z - L.ARM_ROOT), (t, z - L.ARM_TIP)]
    ring += [(t, z + L.PIN), (t - 0.025, z + L.PIN), (t - 0.025, z)] if level < 2 else [(t, z)]
    ring += [(r, z)]
    side = on("arm", lambda c: abs(c[1]) - L.COL_H, lambda c: c[2] - z + L.ARM_ROOT)
    edges = [P("dark")] + [P("steel")] * (len(ring) - 1)
    return K.extrude(ring, lambda p, q, a: (cx + a, s * p, q), -w, w, edges, side)


def ties(level):
    """Level ties between the columns, top and foot, and a crossed pair of
    flats in each end bay."""
    out, e = [], L.COL_B + GAP
    n = 4 if level < 2 else 3
    for i, (a, b) in enumerate(zip(L.COLUMNS, L.COLUMNS[1:])):
        for z in (2.42, 0.32)[:2 if level < 2 else 1]:
            out.append(K.bar((a + e, 0, z), (b - e, 0, z), 0.04, 0.05, P("tie"), sides=n))
        if i in (0, 3):
            for y, z0, z1 in ((-0.013, 0.45, 2.28), (0.013, 2.28, 0.45)):
                out.append(K.bar((a + e + 0.03, y, z0), (b - e - 0.03, y, z1), 0.045, 0.008 if n == 4 else 0.014,
                                 P("tie"), up=(0, 1, 0), sides=n))
    return out


# =================================================================== loads
def load(s, level):
    """A bundle or a loose bar: its outline's corners on this tier, drawn
    along x, on its unrolled skin."""
    base = L.LEVELS[s.level]
    keep = s.corners(level)
    skin = L.BY[s.skin]
    x, y, _w, _h, p = L.R["skin_" + s.skin]
    B, n = K.builder(), len(keep)

    def at(i, e):
        t, z = s.outline[i][:2]
        return ((s.x0, s.x1)[e], s.side * t, base + z)

    def uv(e, v):
        return (x + ((s.x0, s.x1)[e] + L.XE) * L.PU, y + v * p)
    # round bars shade round, sharp where two meet and at the ends
    round_ = (level < 2 or (level == 2 and s.fat)) and s.bars and s.bars[0][0] in ("round", "pipe")
    for k in range(n):
        i, j = keep[k], keep[(k + 1) % n]
        v0, v1 = skin.v[i], skin.v[j] if k < n - 1 else skin.v[-1]
        B.face([at(i, 0), at(j, 0), at(j, 1), at(i, 1)], [uv(0, v0), uv(0, v1), uv(1, v1), uv(1, v0)],
               smooth=bool(round_))
    for e in (0, 1):
        SB.fill_planar(B, [[s.outline[i][:2] for i in keep]],
                       lambda t, z, e=e: ((s.x0, s.x1)[e], s.side * t, base + z),
                       lambda c: L.end_px(s.end, s.side * c[1], c[2] - base))
    if round_:
        B.smooth = True                         # assemble() keeps the shading
        crease = {(round(s.side * s.outline[i][0], 5), round(base + s.outline[i][1], 5)) for i in keep
                  if s.outline[i][2] == "c"}
        for e in B.bm.edges:
            v, o = e.verts
            e.smooth = abs(v.co.x - o.co.x) > 0.5 and (round(v.co.y, 5), round(v.co.z, 5)) not in crease
    return B


# ================================================================ assembly
def build_lod(level):
    parts = []
    for cx in L.COLUMNS:
        parts += [column(cx, level), foot(cx, level)]
        for s in (-1, 1):
            parts += [arm(cx, s, z, level) for i, z in enumerate(L.ARMS, 1) if level < 3 or (s, i) in L.EMPTY]
    parts += ties(level)
    parts += [load(s, level) for s in L.STOCK if level in s.tiers]
    return MB.assemble("%s_LOD%d" % (L.ASSET, level), parts)


def build_all():
    """Build every tier; the tier bookkeeping is asset_build's."""
    return BUILD.build_all(L.check_layout, build_lod)


def facts():
    """What stands on the ground: the outline round the five feet. No door
    and no storey."""
    x, y = L.COLUMNS[-1] + L.FOOT_W / 2, L.YE
    return {"hero": False, "dwellings": 0, "footprint": [(-x, -y), (x, -y), (x, y), (-x, y)],
            "storeys": [], "doors": []}


if __name__ == "__main__":
    BUILD.main(build_all, facts)
