# SPDX-License-Identifier: GPL-3.0-or-later

"""Deterministic rebuild of teraskelat_kolme, all four LOD tiers.

    blender --background source.blend --python build.py

builds, exports, renders preview.png and variants.png and writes the facts
sidecar; `-- facts` and `-- variants` after it do one thing alone. Bake the
textures first (python3 facade_atlas.py export): the UVs index into the
atlas, and the renders read it.

Three hot-rolled steel coils in a row on a works' yard, their eyes to the
front, each on a cradle of two timber chocks. facade_atlas.py states every
coil. Build frame: x along the front from its left end, y back from the front
plane, z up.

Construction. Disjoint closed solids in one mesh (mill_build): a coil is a
turned ring, its eye a hole right through on every tier. The coils set the
plan's left and right sides and the height, the chocks its front and rear.
"""

import importlib
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import facade_atlas as L  # noqa: E402  (the coils shared with the atlas)
importlib.reload(L)       # an interactive session must not keep a stale layout

sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "scripts"))
import asset_build  # noqa: E402
import mill_build as MB  # noqa: E402

asset_build.check_toolchain()
BUILD = asset_build.Asset(L.ASSET, HERE, L.VARIANTS, L.DEFAULT_VARIANT, night_lit=False)
K = MB.Kit(L.ATLAS, L.R, L.PATCHES)
P = K.P
XE, YE = L.XE, L.YE
SIDES = (32, 24, 16, 12)                        # fours, so a corner stands at each side, foot and top


def coil(i, level):
    """A ring turned about the axis: outside, front end, eye, rear end."""
    cx, r, (p0, p1, proud), _tail = L.COILS[i]
    n, cz = SIDES[level], L.BASE + r
    front = [(r, L.Y0), (p1, L.Y0), (p1, L.Y0 - proud), (p0, L.Y0 - proud), (p0, L.Y0), (L.BORE, L.Y0)]
    if level:
        front = [front[0], front[-1]]
    section = front + [(L.BORE, L.Y1), (r, L.Y1)]
    ex, ey, ew, eh, ep = L.R["end%d" % i]
    wx, wy, ww, _wh, wp = L.R["wrap%d" % i]
    bx, by, bw, _bh, bp = L.R["bore"]

    def end(q):
        return ex + ew / 2 + (q[0] - cx) * ep, ey + eh / 2 + (q[2] - cz) * ep
    B = K.builder()
    m = len(section)
    for j in range(m):
        (ra, ya), (rb, yb) = section[j], section[(j + 1) % m]
        for k in range(n):
            t = (k / n, (k + 1) / n)            # from the foot, anticlockwise seen from the front
            a = [2 * math.pi * v - math.pi / 2 for v in t]
            q = [(cx + g * math.cos(a[h]), y, cz + g * math.sin(a[h])) for g, y, h in
                 ((ra, ya, 0), (rb, yb, 0), (rb, yb, 1), (ra, ya, 1))]
            u = (t[0], t[0], t[1], t[1])
            if j == m - 1:                      # the outside
                uv = [(wx + s * ww, wy + (c[1] - L.Y0) * wp) for s, c in zip(u, q)]
            elif j == len(front) - 1:           # the eye
                uv = [(bx + s * bw, by + (c[1] - L.Y0) * bp) for s, c in zip(u, q)]
            else:
                uv = end
            B.face(q, uv, True)
    rim = [{B.cache[B.key((cx + g * math.cos(2 * math.pi * k / n - math.pi / 2), y,
                           cz + g * math.sin(2 * math.pi * k / n - math.pi / 2)))] for k in range(n)} for g, y in section]
    for e in B.bm.edges:
        e.smooth = not any(e.verts[0] in s and e.verts[1] in s for s in rim)
    B.smooth = True
    return B


def tail(i):
    """The strip's loose end, sprung off the coil."""
    cx, r, _p, at = L.COILS[i]
    cz, turn = L.BASE + r, 1.0 if i == 1 else -1.0
    line = []
    for s in range(6):
        f = s / 5.0
        a = math.radians(at + turn * (38.0 * f - 38.0))
        g = r + 0.008 + 0.075 * f ** 2
        line.append((g, a))
    ring = [(cx + g * math.cos(a), cz + g * math.sin(a)) for g, a in line] + \
        [(cx + (g + 0.010) * math.cos(a), cz + (g + 0.010) * math.sin(a)) for g, a in reversed(line)]
    x, y, _w, _h, p = L.R["tail"]
    a0 = line[0][1]

    def uv(c):
        s = abs(math.atan2(c[2] - cz, c[0] - cx) % (2 * math.pi) - a0 % (2 * math.pi)) * r
        return x + (c[1] - L.Y0) * p, y + min(s, 0.61) * p
    return K.extrude(ring if turn > 0 else ring[::-1], lambda a, b, e: (a, e, b), L.Y0 + 0.004, L.Y1 - 0.004, uv, P("scale"))


def cradle(i, level):
    cx, r = L.COILS[i][:2]
    x0, x1 = L.CHOCK
    foot = L.CROSS_H + MB.GAP if level < 2 else 0.0
    out = []
    sx, sy, _w, _h, sp = L.R["chock"]
    ax, ay, _w, _h, ap = L.R["chock_side"]
    ex, ey, _w, _h, epx = L.R["chock_end"]
    for s in (-1.0, 1.0):
        q0 = x0 * r / 0.9
        z0, z1 = L.chock_top(r, q0) - 0.012, L.chock_top(r, x1) - 0.012
        sec = [(q0, foot), (x1, foot), (x1, z1), (q0, z0)]
        slope = math.hypot(x1 - q0, z1 - z0)
        fns = [P("dark"), lambda c: (ax + c[1] * ap, ay + c[2] * ap),
               lambda c, z0=z0, q0=q0, k=slope / (x1 - q0): (sx + c[1] * sp, sy + (abs(c[0] - cx) - q0) * k * sp),
               lambda c: (ax + c[1] * ap, ay + c[2] * ap)]
        out.append(K.extrude(sec, lambda a, b, e, s=s: (cx + s * a, e, b), 0.0, YE, fns,
                             lambda c, q0=q0: (ex + (abs(c[0] - cx) - q0) * epx, ey + c[2] * epx)))
    if level < 2:
        for y in L.CROSS_Y:
            w = x1 + 0.04 if i != 2 else L.COILS[2][1] - 0.02
            out.append(K.box(cx - w, cx + w, y - L.CROSS_W / 2, y + L.CROSS_W / 2, 0.0, L.CROSS_H, P("steel")))
    return out


def build_lod(level):
    parts = [coil(i, level) for i in range(3)] + [B for i in range(3) for B in cradle(i, level)]
    if level < 3:
        parts += [tail(i) for i in (1, 2)]
    return MB.assemble("%s_LOD%d" % (L.ASSET, level), parts)


def check_layout():
    """What has to agree before any geometry is worth looking at."""
    bad = []
    if abs(L.COILS[0][0] - L.COILS[0][1]) > 1e-6 or abs(L.COILS[2][0] + L.COILS[2][1] - XE) > 1e-6:
        bad.append("the outer coils do not reach the plan's sides")
    for a, b in zip(L.COILS, L.COILS[1:]):
        if b[0] - b[1] - a[0] - a[1] < 0.25:
            bad.append("two coils are too close")
        if b[0] - a[0] < 2 * L.CHOCK[1] + 0.1:
            bad.append("two cradles meet")
    for _x, r, (p0, p1, _o), _t in L.COILS:
        if 2 * r > (L.Y1 - L.Y0) / 0.7 + 0.02:
            bad.append("a coil is too tall for its width")
        if not L.BORE < p0 < p1 < r:
            bad.append("proud laps outside their coil")
    return bad


def build_all():
    """Build every tier; the tier bookkeeping is asset_build's."""
    return BUILD.build_all(check_layout, build_lod)


def facts():
    """The outline is the row's from above. No door and no storey."""
    return {"hero": False, "dwellings": 0, "footprint": [(0.0, 0.0), (XE, 0.0), (XE, YE), (0.0, YE)],
            "storeys": [], "doors": []}


if __name__ == "__main__":
    BUILD.main(build_all, facts)
