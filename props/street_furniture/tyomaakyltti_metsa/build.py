# SPDX-License-Identifier: GPL-3.0-or-later

"""Deterministic rebuild of tyomaakyltti_metsa, a forest site's sign: a
yellow panel with a spruce on two timber posts.

Dimensions, atlas layout and textures live in tyomaakyltti_atlas.py beside
this file; the kit is scripts/yard_timber.py. From the repository root,
textures first (system Python with scipy and Pillow):

    python3 props/street_furniture/tyomaakyltti_metsa/tyomaakyltti_atlas.py export
    blender --background --python props/street_furniture/tyomaakyltti_metsa/build.py

Closed solids: two posts, two battens, the panel.

    LOD0  the posts' arrises planed off, the panel a tray with a folded rim
    LOD1  square posts, a flat panel
    LOD2  the battens painted on the panel's back

Pivot: on the ground midway between the posts. Front: the panel toward -Y.
Street furniture: no facts sidecar.
"""

import importlib
import os
import sys

import bmesh

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import tyomaakyltti_atlas as L  # noqa: E402
importlib.reload(L)            # an interactive session must not keep a stale layout
import yard_timber as YT  # noqa: E402


def post(side, level):
    """One post from the ground to its sloped top, U its height and V round
    it. The second is turned half round, so the two differ."""
    S, h, a = L.SHEET, L.POST / 2, L.ARRIS if level == 0 else 0.0
    ring = []                                  # anticlockwise from the front's left corner
    for i, (x, y) in enumerate(((-h, -h), (h, -h), (h, h), (-h, h))):
        dx, dy = ((1, 0), (0, 1), (-1, 0), (0, -1))[i]          # along the side that starts here
        ex, ey = ((0, 1), (-1, 0), (0, -1), (1, 0))[i]          # back along the one that ends here
        if a:
            ring.append((x + ex * a, y + ey * a, i * L.POST - a))
        ring.append((x + dx * a, y + dy * a, i * L.POST + a))
    y0, _ = S.rows["post"]
    turn = 2 * L.POST if side > 0 else 0.0
    round_ = 4 * L.POST

    def top(y):
        return L.POST_TOP - L.POST_FALL * (y + h) / L.POST

    B, n = K.new(), len(ring)
    for k in range(n):
        (xa, ya, va), (xb, yb, vb) = ring[k], ring[(k + 1) % n]
        if vb < va:
            vb += round_
        sh = turn - (round_ if (va + vb) / 2 + turn >= round_ else 0.0)
        va, vb = (min(max(v + sh, 0.004), round_ - 0.004) for v in (va, vb))
        pts = [(xa, ya, 0.0), (xb, yb, 0.0), (xb, yb, top(yb)), (xa, ya, top(ya))]
        B.face([(x + side * L.POST_X, y, z) for x, y, z in pts],
               [(S.m(z), y0 + S.m(v)) for (_x, _y, z), v in zip(pts, (va, vb, vb, va))])
    at = [(x + side * L.POST_X, y) for x, y, _v in ring]
    B.face([(x, y, top(y)) for x, y in at], K.patch("end"))
    B.face([(x, y, 0.0) for x, y in reversed(at)], K.patch("end"))
    return B


def panel(level):
    """The sheet: a box, or on LOD0 a tray open to the rear."""
    S, w = L.SHEET, L.PANEL_W / 2
    z0, z1 = L.PANEL_Z, L.PANEL_Z + L.PANEL_H
    yf, yb = L.PANEL_Y
    face = S.rect_uv("face", lambda co: co[0] + w, lambda co: co[2] - z0)
    back = S.rect_uv("back", lambda co: w - co[0], lambda co: co[2] - z0)
    rim = K.patch("rim")
    if level:
        return K.box(-w, w, yf, yb, z0, z1, [face, rim, back, rim], rim, rim)
    t, deep = L.TRAY, yb - 0.018
    B = K.new()

    def ring(e, y):
        return [(-w + e, y, z0 + e), (w - e, y, z0 + e), (w - e, y, z1 - e), (-w + e, y, z1 - e)]
    f, r, i, d = ring(0.0, yf), ring(0.0, yb), ring(t, yb), ring(t, deep)
    B.face(f, face)
    B.face(d[::-1], back)
    for p, q, fn in ((f, r, rim), (r, i, back), (i, d, rim)):
        for k in range(4):
            j = (k + 1) % 4
            B.face([p[k], q[k], q[j], p[j]], fn)
    return B


def batten(z):
    y = sum(L.BATTEN_Y) / 2
    return K.board("batten", (-L.BATTEN_L / 2, y, z), (L.BATTEN_L / 2, y, z), (0, 1, 0), end="batten_end")


def parts(level):
    out = [post(-1, level), post(1, level), panel(level)]
    if level < 2:
        out += [batten(z) for z in L.BATTENS]
    for i, B in enumerate(out):                # the consumer culls a solid that faces inward
        bmesh.ops.recalc_face_normals(B.bm, faces=B.bm.faces[:])
        if B.bm.calc_volume(signed=True) <= 0.0:
            raise ValueError("LOD%d: solid %d faces inward" % (level, i))
    return out


P = YT.Prop(HERE, L, parts, None, pivot=(0.0, 0.0, 0.0))
K = P.kit

if __name__ == "__main__":
    P.asset.main(P.build_all)      # street furniture ships no sidecar
