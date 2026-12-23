# SPDX-License-Identifier: GPL-3.0-or-later

"""Deterministic rebuild of romulokero_betoniharkko, all four LOD tiers.

    blender --background source.blend --python build.py

builds, exports, renders preview.png and variants.png and writes the facts
sidecar; `-- facts` and `-- variants` after it do one thing alone. Bake the
textures first (python3 facade_atlas.py export): the UVs index into the
atlas, and the renders read it.

A works' scrap bay: three walls of stacked concrete blocks, open to the
front, and in it a heap of steel scrap. facade_atlas.py names every block and
scrap.py every piece of scrap. Build frame: x along the front from its left
end, y back from the front plane, z up.

Construction. Disjoint closed solids in one mesh (mill_build): on LOD0 a
solid a block, afterwards the walls as one; a coarse mound, and on it the
loose pieces, each clear of the next. A far tier keeps the pieces that show
most and raises the mound to the tops of the others.
"""

import importlib
import os
import sys

import bmesh

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import scrap as SC  # noqa: E402
importlib.reload(SC)
import facade_atlas as L  # noqa: E402  (the blocks and layout shared with the atlas)
importlib.reload(L)       # an interactive session must not keep a stale layout

sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "scripts"))
import asset_build  # noqa: E402
import atlas  # noqa: E402
import mill_build as MB  # noqa: E402

asset_build.check_toolchain()
BUILD = asset_build.Asset(L.ASSET, HERE, L.VARIANTS, L.DEFAULT_VARIANT, night_lit=False)
K = MB.Kit(L.ATLAS, L.R, L.PATCHES)
P = K.P
XE, YE, T = L.XE, L.YE, L.T


# ==================================================================== walls
def on(name, s):
    """A wall picture's UVs: *s* of a point gives the metres along it."""
    x, y, _w, _h, p = L.R[name]
    return lambda c: (x + s(c) * p, y + c[2] * p)


def top_uv(wall):
    x, y, _w, _h, p = L.R["rear_top" if wall == "rear" else "side_top"]
    if wall == "rear":
        return lambda c: (x + c[0] * p, y + (c[1] - (YE - T)) * p)
    x0 = 0.0 if wall == "left" else XE - T
    return lambda c: (x + min(c[1], 5.6) * p, y + (c[0] - x0) * p)


def sides(wall):
    """front, right, rear, left of a block in *wall*."""
    rear_out, rear_in = on("rear_out", lambda c: XE - c[0]), on("rear_in", lambda c: c[0] - T)
    lo, li = on("left_out", lambda c: YE - c[1]), on("left_in", lambda c: c[1])
    ro, ri = on("right_out", lambda c: c[1]), on("right_in", lambda c: 5.6 - c[1])
    if wall == "rear":
        return rear_in, ro, rear_out, lo
    if wall == "left":
        return on("front_l", lambda c: c[0]), li, rear_out, lo
    return on("front_r", lambda c: c[0] - (XE - T)), ro, rear_out, ri


def solid_box(true, moved, fns, top, bottom):
    """A box at *moved* (x0, x1, y0, y1, z0, z1) with its pictures read as at
    *true*."""
    B = K.builder()

    def corner(q, i, j, k):
        return (q[i], q[2 + j], q[4 + k])
    for (idx, fn) in ((((0, 0, 0), (1, 0, 0), (1, 0, 1), (0, 0, 1)), fns[0]),
                      (((1, 0, 0), (1, 1, 0), (1, 1, 1), (1, 0, 1)), fns[1]),
                      (((1, 1, 0), (0, 1, 0), (0, 1, 1), (1, 1, 1)), fns[2]),
                      (((0, 1, 0), (0, 0, 0), (0, 0, 1), (0, 1, 1)), fns[3]),
                      (((0, 0, 1), (1, 0, 1), (1, 1, 1), (0, 1, 1)), top),
                      (((0, 1, 0), (1, 1, 0), (1, 0, 0), (0, 0, 0)), bottom)):
        B.face([corner(moved, *i) for i in idx], [fn(corner(true, *i)) for i in idx])
    return B


def walls(level):
    if level == 0:
        out, g = [], 0.004
        for i, (wall, k, x0, x1, y0, y1) in enumerate(L.blocks()):
            true = (x0, x1, y0, y1, k * L.COURSE, (k + 1) * L.COURSE)
            e = 0.014 * float(atlas.hash_unit(17, i)) if i % 4 else 0.0     # stands a little inward
            dx, dy = {"rear": (0.0, -e), "left": (e, 0.0), "right": (-e, 0.0)}[wall]
            m = [x0 + dx, x1 + dx, y0 + dy, y1 + dy, true[4] + (0.004 if k else 0.0), true[5]]
            a = 0 if wall == "rear" else 2      # an open joint at each end, more where walls meet
            m[a] += g if (m[a] > 0.01) else 0.0
            m[a + 1] -= g if m[a + 1] < (XE if a == 0 else YE) - 0.01 else 0.0
            if wall == "rear" and k % 2:
                m[0], m[1] = max(m[0], T + 0.019), min(m[1], XE - T - 0.019)
            if wall != "rear" and k % 2 == 0:
                m[3] = min(m[3], YE - T - 0.019)
            out.append(solid_box(true, m, sides(wall), top_uv(wall), P("dark")))
        return out
    runs = []
    for k in range(3):                          # a run a wall and a course
        for wall in ("left", "right", "rear"):
            q = [b for b in L.blocks() if b[0] == wall and b[1] == k]
            box = (min(b[2] for b in q), max(b[3] for b in q), min(b[4] for b in q), max(b[5] for b in q),
                   k * L.COURSE, (k + 1) * L.COURSE)
            runs.append(solid_box(box, box, sides(wall), top_uv(wall), P("dark")))
    return [MB.Fused(runs)]


# ==================================================================== scrap
def heap(field):
    """The mound as a closed solid: its top a picture from above."""
    B = K.builder()
    x, y, _w, _h, p = L.R["heap"]

    def uv(c):
        return x + (c[0] - SC.X0) * p, y + c[1] * p
    top = [tuple(float(v) for v in q) for q in field.P.reshape(-1, 3)]
    for t in field.triangles():
        B.face([top[i] for i in t], uv)
    n, m = field.nx + 1, field.ny + 1
    rim = [i for i in range(n)] + [j * n + n - 1 for j in range(1, m)] + \
        [(m - 1) * n + i for i in range(n - 2, -1, -1)] + [j * n for j in range(m - 2, 0, -1)]
    foot = [(top[i][0], top[i][1], 0.0) for i in rim]
    for a in range(len(rim)):
        b = (a + 1) % len(rim)
        B.face([foot[a], foot[b], top[rim[b]], top[rim[a]]], uv)
    B.face(foot[::-1], P("dark"))
    return B


def piece(q):
    """One piece of scrap where it lies; a pipe is shaded round."""
    B = K.builder()
    x, y, _w, h, p = L.R[q.pic]
    n, half = len(q.outline), q.length / 2.0
    W = [tuple(float(v) for v in c) for c in q.world]
    plate, rnd = q.kind == "plate", q.kind == "pipe"
    lo = float(q.outline[:, 0].min())
    run = 0.0
    for a, b, c, d in q.quads():
        ln = float(((q.outline[b] - q.outline[a]) ** 2).sum()) ** 0.5
        uv = []
        for i in (a, b, c, d):
            u = q.off[0] + q.local[i][0] + half
            if plate:                           # both faces alike, as seen from above
                v = (q.off[1] + float(q.local[i][1]) - lo) * p
            else:
                v = min(ln * p, h) * (0.0 if i in (a, d) else 1.0) if not rnd else h * (0.2 + 0.6 * (i in (b, c)))
            uv.append((x + min(max(u, 0.0), L.R[q.pic][2] / p) * p, y + min(v, h)))
        B.face([W[i] for i in (a, b, c, d)], uv, rnd)
        run += ln
    end = P("dark" if rnd else "cut")
    B.face([W[i] for i in range(n)][::-1], end)
    B.face([W[i] for i in range(n, 2 * n)], end)
    if rnd:
        B.bm.normal_update()
        for e in B.bm.edges:
            e.smooth = all(len(f.verts) == 4 for f in e.link_faces)
        B.smooth = True
    return B


def checked(B, name):
    """A piece as it is wound, which is outward. Its face normals have to be
    there before its hollow ends can be cut into triangles. Raises on an
    open or inward one."""
    B.bm.normal_update()
    bmesh.ops.triangulate(B.bm, faces=B.bm.faces[:], quad_method='BEAUTY', ngon_method='BEAUTY')
    B.bm.normal_update()
    if any(not e.is_contiguous for e in B.bm.edges) or B.bm.calc_volume(signed=True) <= 0.0 or \
            any(f.calc_area() < 1e-8 for f in B.bm.faces):
        raise ValueError("%s is open, faces inward or has a zero-area triangle" % name)
    return B, name


TIERS = {1: (72, 15, 13, 3), 2: (22, 9, 8, 4), 3: (0, 7, 5, 5)}   # pieces, the mound's cells, its seed


def build_lod(level):
    if level == 0:
        field, pieces = SC.pile()[:2]
    else:
        field, pieces = SC.tier(*TIERS[level])
    groups = {"walls": walls(level), "mound": [heap(field)], "pieces": [piece(q) for q in pieces]}
    print("TRIS", level, len(pieces), {k: sum(len(f.verts) - 2 for B in v for f in B.bm.faces) for k, v in groups.items()})
    return MB.assemble("%s_LOD%d" % (L.ASSET, level), groups["walls"] + groups["mound"],
                       [checked(B, "piece%d" % i) for i, B in enumerate(groups["pieces"])])


def check_layout():
    """What has to agree before any geometry is worth looking at."""
    bad = []
    _f, lying, H, own = SC.pile()
    if float((own >= 0).mean()) < 0.55:
        bad.append("the loose pieces cover %.0f %% of the bay" % (100 * float((own >= 0).mean())))
    if float(H.max()) > SC.TOP + 1e-6:
        bad.append("the heap is %.2f m high" % float(H.max()))
    for q in lying:
        if q.world[:, 2].min() < 0.0:
            bad.append("piece %d goes into the ground" % q.index)
    return bad


def build_all():
    """Build every tier; the tier bookkeeping is asset_build's."""
    return BUILD.build_all(check_layout, build_lod)


def facts():
    """The footprint is the bay's whole outline, its floor and heap included.
    No door and no storey."""
    return {"hero": False, "dwellings": 0, "footprint": [(0.0, 0.0), (XE, 0.0), (XE, YE), (0.0, YE)],
            "storeys": [], "doors": []}


if __name__ == "__main__":
    BUILD.main(build_all, facts)
