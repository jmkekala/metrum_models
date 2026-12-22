# SPDX-License-Identifier: GPL-3.0-or-later

"""Deterministic rebuild of lautapaketit_rivi, all four LOD tiers.

    blender --background source.blend --python build.py

builds, exports, renders preview.png and writes the facts sidecar; `-- facts`
after it writes the sidecar alone. Bake the textures first (python3
facade_atlas.py export): the UVs index into the atlas, and the renders read
it.

A sawmill's finished goods waiting on the yard: ten stacks of board packages
lying front to rear on bearers, two or three high, some wrapped in white film
and some bare. facade_atlas.py names every package. Build frame: x along the
front from its left end, y back from the front plane, z up.

Construction. Disjoint closed solids in one mesh, GAP apart (mill_build): a
box a package on the near tiers, a box a stack after them, and a stepped
block for each group of stacks far away. The outer stacks set the plan's four sides on every tier.
"""

import importlib
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import facade_atlas as L  # noqa: E402  (the packages shared with the atlas)
importlib.reload(L)       # an interactive session must not keep a stale layout

sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "scripts"))
import asset_build  # noqa: E402
import mill_build as MB  # noqa: E402
import shell_build as SB  # noqa: E402
from mill_build import GAP  # noqa: E402

asset_build.check_toolchain()
BUILD = asset_build.Asset(L.ASSET, HERE, L.VARIANTS, L.DEFAULT_VARIANT, night_lit=False)
K = MB.Kit(L.ATLAS, L.R, L.PATCHES)
P = K.P
XE, YE = L.XE, L.YE


# UVs by a point's place in the row: x, y, z in the build frame
def end_uv(front):
    x, y, _w, _h, p = L.R["front" if front else "rear"]
    return lambda c: (x + (c[0] if front else XE - c[0]) * p, y + c[2] * p)


def plan_uv(c):
    x, y, _w, _h, p = L.R["plan"]
    return (x + c[0] * p, y + c[1] * p)


def side_uv(q, right):
    """A package's long side: one of the strips of its kind, the picture's
    foot at the package's own."""
    x, y, _w, h, p = L.R["%s%d" % ("wrap" if q.wrap else "bare", (q.k + right) % 2)]
    lift = 0.0 if q.foot else L.FOOT                # on the ground its bearers are not painted
    return lambda c: (x + (c[1] if right else YE - c[1]) * p, y + min((c[2] - q.z0 + lift) * p, h))


def block(corners, z0, z1, front, right, rear, left, top, bottom, true=None):
    """A box over four plan *corners* (counter-clockwise from the front left);
    its UVs are read at the *true* corners, where it stood unturned."""
    B = K.builder()
    true = true or corners
    at = {}
    for (a, b), (c, d) in zip(corners, true):
        for z in (z0, z1):
            at[a, b, z] = (c, d, z)

    def put(pts, fn):
        B.face(pts, [fn(at[q]) for q in pts])
    ring = [[(a, b, z) for a, b in corners] for z in (z0, z1)]
    for k, fn in enumerate((front, right, rear, left)):
        j = (k + 1) % 4
        put([ring[0][k], ring[0][j], ring[1][j], ring[1][k]], fn)
    put(ring[1], top)
    put(ring[0][::-1], bottom)
    return B


def cell(name):
    x, y, w, h = L.PATCHES[name]
    return lambda c: (x + w / 2.0, y + h / 2.0)


def package(q, level, z0=None):
    """One package; on LOD0 lying a little askew."""
    true = [(q.x0, q.y0), (q.x1, q.y0), (q.x1, q.y1), (q.x0, q.y1)]
    corners = true
    if level == 0 and q.skew:
        a = math.radians(q.skew)
        cx, cy = (q.x0 + q.x1) / 2.0, (q.y0 + q.y1) / 2.0
        corners = [(cx + (x - cx) * math.cos(a) - (y - cy) * math.sin(a),
                    cy + (x - cx) * math.sin(a) + (y - cy) * math.cos(a)) for x, y in true]
    z = q.z0 + GAP if z0 is None else z0
    return block(corners, z, q.z1, end_uv(True), side_uv(q, True), end_uv(False), side_uv(q, False),
                 plan_uv, cell("dark"), true)


def bearers():
    """Three square timbers under every group of stacks."""
    out = []
    for a, b in L.GROUPS:
        x0, x1 = L.STACKS[a][0].x0 + 0.03, L.STACKS[b][0].x1 - 0.03
        for y in (0.62, 2.40, 4.18):
            out.append(K.box(x0, x1, y - 0.06, y + 0.06, 0.0, L.BEARER, P("bearer")))
    return out


def stack(col):
    """A whole stack as one solid, its long sides a picture a package."""
    S, B = MB.Shell(), K.builder()
    x0, x1 = col[0].x0, col[0].x1
    y0, y1 = min(q.y0 for q in col), max(q.y1 for q in col)
    zt = col[-1].z1
    S.rect(lambda x, z: (x, y0, z), x0, x1, 0.0, zt, end_uv(True))
    S.rect(lambda x, z: (x, y1, z), x0, x1, 0.0, zt, end_uv(False))
    for x, right in ((x0, False), (x1, True)):
        for i, q in enumerate(col):
            S.rect(lambda y, z, x=x: (x, y, z), y0, y1, q.z0 if i else 0.0, q.z1, side_uv(q, right))
    S.rect(lambda x, y: (x, y, zt), x0, x1, y0, y1, plan_uv)
    S.rect(lambda x, y: (x, y, 0.0), x0, x1, y0, y1, cell("dark"))
    return S.build(B)


def far(first, last):
    """The stacks from *first* to *last* as one block with a stepped top; the
    narrow gaps between them are painted."""
    S, B = MB.Shell(), K.builder()
    cols = L.STACKS[first:last + 1]
    xa, xb = cols[0][0].x0, cols[-1][0].x1
    line = []                                   # from x, to x, height, the package on top
    for i, col in enumerate(cols):
        z = col[-1].z1
        a = xa if i == 0 else (cols[i - 1][0].x1 + col[0].x0) / 2.0
        b = xb if i == len(cols) - 1 else (col[0].x1 + cols[i + 1][0].x0) / 2.0
        if line and abs(line[-1][2] - z) < 0.16:    # near enough one height: the lower
            line[-1][1:3] = b, min(z, line[-1][2])
        else:
            line.append([a, b, z, col[-1]])
    ring = [(xa, 0.0), (xb, 0.0)] + [p for a, b, z, _q in reversed(line) for p in ((b, z), (a, z))]
    for y, front in ((0.0, True), (YE, False)):
        S.add(lambda x, z, y=y: (x, y, z), ring, end_uv(front))
    for i, (a, b, z, q) in enumerate(line):
        S.rect(lambda x, y, z=z: (x, y, z), a, b, 0.0, YE, plan_uv)
        if i:
            z2, q2 = line[i - 1][2:]
            S.rect(lambda y, t, a=a: (a, y, t), 0.0, YE, min(z, z2), max(z, z2), side_uv(q if z > z2 else q2, z < z2))
    for x, col, z, right in ((xa, cols[0], line[0][2], False), (xb, cols[-1], line[-1][2], True)):
        for i, q in enumerate(col):
            S.rect(lambda y, t, x=x: (x, y, t), 0.0, YE, q.z0 if i else 0.0, z if q is col[-1] else q.z1,
                   side_uv(q, right))
    S.rect(lambda x, y: (x, y, 0.0), xa, xb, 0.0, YE, cell("dark"))
    return S.build(B)


# ================================================================= assembly
def build_lod(level):
    if level < 2:
        parts = [package(q, level, None if level == 0 or q.level else 0.0) for col in L.STACKS for q in col]
        if level == 0:
            parts = bearers() + parts
    elif level == 2:
        parts = [stack(col) for col in L.STACKS]
    else:
        parts = [far(a, b) for a, b in L.GROUPS]
    return MB.assemble("%s_LOD%d" % (L.ASSET, level), parts)


def check_layout():
    """What has to agree before any geometry is worth looking at."""
    bad = []
    packs = [q for col in L.STACKS for q in col]
    if L.STACKS[-1][0].x1 - L.STACKS[-1][0].x0 < 1.05:
        bad.append("the last stack is %.2f m wide" % (L.STACKS[-1][0].x1 - L.STACKS[-1][0].x0))
    if min(q.y0 for q in packs) != 0.0 or max(q.y1 for q in packs) != YE:
        bad.append("no package reaches the front or the rear plane")
    for a, b in zip(L.STACKS, L.STACKS[1:]):
        if b[0].x0 - a[0].x1 < 0.045:
            bad.append("two stacks are too close")
    return bad


def build_all():
    """Build every tier; the tier bookkeeping is asset_build's."""
    return BUILD.build_all(check_layout, build_lod)


def facts():
    """The row's outline is the footprint: the stacks reach its four sides.
    No door and no storey."""
    return {"hero": False, "dwellings": 0, "footprint": [(0.0, 0.0), (XE, 0.0), (XE, YE), (0.0, YE)],
            "storeys": [], "doors": []}


if __name__ == "__main__":
    BUILD.main(build_all, facts)
