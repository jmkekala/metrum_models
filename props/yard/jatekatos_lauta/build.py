# SPDX-License-Identifier: GPL-3.0-or-later

"""Deterministic rebuild of jatekatos_lauta, a housing company's waste
shelter: boarded walls, an open strip under a thin roof, an open doorway and
four containers inside.

Dimensions, atlas layout and textures live in jatekatos_lauta_atlas.py beside
this file, what it shares with the bicycle shelter in scripts/pihakatos.py;
the kit is scripts/yard_timber.py. From the repository root, textures first
(system Python with scipy and Pillow):

    python3 props/yard/jatekatos_lauta/jatekatos_lauta_atlas.py export
    blender --background --python props/yard/jatekatos_lauta/build.py

`-- facts` rewrites the sidecar alone, `-- variants` the sheet alone.

    LOD0  square posts, wall plates, containers with collars and wheels
    LOD1  three-sided posts, the plates painted, containers as tapered blocks
          on their two front castors
    LOD2  the posts between the corners four triangles each, flatter lids,
          no castors

The walls, the open strip, the doorway and the containers stay on every tier.

Pivot: on the ground at the plan bounds' centre. Front: the doorway toward
-Y.
"""

import importlib
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import jatekatos_lauta_atlas as L  # noqa: E402
importlib.reload(L)            # an interactive session must not keep a stale layout
import pihakatos as PK  # noqa: E402
import yard_timber as YT  # noqa: E402

S = L.SHEET


# ================================================================ the shelter
def walls():
    """One solid, a C in plan, both faces boarded."""
    X, Y, D, T = L.HX, L.HY, L.DOOR, L.WALL_T
    x, y = X - T, Y - T
    plan = [(-D, -Y), (-X, -Y), (-X, Y), (X, Y), (X, -Y), (D, -Y),
            (D, -y), (x, -y), (x, y), (-x, y), (-x, -y), (-D, -y)]

    def band(name, axis, turn=1.0, start=0.0):
        half = (X, Y)[axis]
        return S.strip_uv(name, lambda co: start + half + turn * co[axis], lambda co: co[2])
    jamb = S.strip_uv("trim", lambda co: co[2], lambda co: 0.01 + co[1] + Y)
    sides = [band("boards", 0), band("boards", 1, -1.0, 2.0), band("boards", 0, -1.0, 3.0),
             band("boards", 1, 1.0, 4.5), band("boards", 0), jamb,
             band("inner", 0), band("inner", 1, 1.0, 4.5), band("inner", 0, -1.0, 3.0),
             band("inner", 1, -1.0, 2.0), band("inner", 0), jamb]
    return K.extrude([(a, b, 0.0) for a, b in plan], (0.0, 0.0, L.WALL_H), sides,
                     K.patch("dark"), K.patch("cap"))


def posts(level):
    """Behind the boards, from the ground into the roof."""
    a, into = L.POST, 0.004
    x, y = (h - L.WALL_T - a / 2.0 + into for h in (L.HX, L.HY))
    at = [(-x, -y), (x, -y), (-L.DOOR - a / 2 + 0.012, -y), (L.DOOR + a / 2 - 0.012, -y),
          (-x, y), (x, y), (-0.80, y), (0.80, y)]
    out = []
    for px, py in at:
        if level == 2 and abs(px) < x - 0.01:
            # full width under the roof, where it shows over the boards
            out.append(PK.sliver(K, "end", (px, py, 0.0), (px, py, L.under(py) + 0.04),
                                 (0.0, a / 2, 0.0), (a / 2, 0.0, 0.0)))
            continue
        if level == 0:
            poly = PK.square(px, py, 0.0, a)
        else:                                   # its flat face outward, a ridge inside
            s = 1 if py > 0 else -1
            poly = [(px - a / 2, py + s * a / 2, 0.0), (px + a / 2, py + s * a / 2, 0.0),
                    (px, py - s * a / 2, 0.0)]
        out.append(PK.prism(K, "trim", poly, (0.0, 0.0, L.under(py) + 0.04)))
    return out


def plates():
    """The two timbers that carry the roof along its long sides."""
    t, h = L.BEAM
    out = []
    for s in (-1, 1):
        y, x = s * L.BEAM_Y, L.HX - 0.01
        z1 = L.under(y) + 0.012
        poly = [(-x, y - t / 2, z1 - h), (-x, y + t / 2, z1 - h), (-x, y + t / 2, z1),
                (-x, y - t / 2, z1)]
        out.append(PK.prism(K, "trim", poly, (2 * x, 0.0, 0.0)))
    return out


def roof():
    run = L.SLOPE / (2 * L.RY)

    def up(co):                                 # from the low edge, along the slope
        return (L.RY - co[1]) * run
    return PK.roof_slab(K, L.RX, L.RY, L.under, L.top,
                        S.rect_uv("roof", lambda co: co[0] + L.RX, up),
                        S.rect_uv("soffit", lambda co: abs(co[0]), up), split=True)


# ============================================================= the containers
def faces(b, key, ox, oy):
    """A container's mappings: front, side, back, lid, lip."""
    tag, high = b["tag"], S.rects[b["tag"] + "_front"][3] / S.ppm

    def wall(name, axis, turn):
        half, o = S.rects[name][2] / S.ppm / 2.0, (ox, oy)[axis]
        return S.rect_uv(name, lambda co: min(max(half + turn * (co[axis] - o), 0.004),
                                              2 * half - 0.004),
                         lambda co: min(max(co[2], 0.004), high - 0.004))
    name, y0 = "lid_" + key, b["lid"][0][0]
    half, deep = S.rects[name][2] / S.ppm / 2.0, S.rects[name][3] / S.ppm
    cover = S.rect_uv(name, lambda co: half + (co[0] - ox) * 0.99,
                      lambda co: min(max(co[1] - oy - y0, 0.004), deep - 0.004))
    side = wall(tag + "_side", 1, 1.0)
    return [wall(tag + "_front", 0, 1.0), side, wall(tag + "_front", 0, -1.0), side], cover, \
        K.patch("lip_" + key)


def tub(b, key, ox, oy):
    """Tub, collar and closed lid as one solid."""
    walls_, cover, lip = faces(b, key, ox, oy)
    zf, zn, ze = b["z"]
    rings = [[(ox + sx * p[0], oy + sy * p[1], z)
              for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
             for p, z in ((b["foot"], zf), (b["neck"], zn), (b["rim"], zn), (b["rim"], ze))]
    B = K.new()
    for r0, r1 in zip(rings, rings[1:]):
        ledge = abs(r0[0][2] - r1[0][2]) < 1e-9
        for i in range(4):
            j = (i + 1) % 4
            B.face([r0[i], r0[j], r1[j], r1[i]], K.patch("under") if ledge else walls_[i])
    B.face(rings[0], K.patch("under"))
    rx, ry = b["rim"]
    line = [(-ry, ze)] + list(b["lid"]) + [(ry, ze)]
    if abs(line[-2][0] - ry) < 1e-9 and line[-2][1] <= ze:
        line.pop()

    def at(s, p):
        return (ox + s * (rx - b["lean"] * (p[1] - ze)), oy + p[0], p[1])
    for k, (p, q) in enumerate(zip(line, line[1:])):
        upright = abs(p[0] - q[0]) < 0.025
        B.face([at(-1, p), at(1, p), at(1, q), at(-1, q)], lip if upright else cover,
               smooth=1 < k < len(line) - 2)
    for s in (-1, 1):
        B.face([at(s, p) for p in line], lip)
    return B


def block(b, key, ox, oy, level):
    """The same container far away: its outline from the side, swept across
    and widening upward; a small one's wheels are painted on it."""
    walls_, cover, lip = faces(b, key, ox, oy)
    y0, y1 = b["foot"][1], b["rim"][1]
    lid = b["far"] if level == 1 and b is L.BIG else (b["far"][0], (b["far"][-1][0],
                                                                    b["far"][-2][1]))
    zf = b["z"][0] if b is L.BIG else 0.0
    line = [(-y0, zf)] + list(lid) + [(y0, zf)]
    a0, a1 = b["foot"][0], b["rim"][0]
    if b is L.BIG:                              # the lifting pins' width at the collar
        a1 += 0.01

    def at(s, p):
        return (ox + s * (a0 + (a1 - a0) * (p[1] - zf) / (1.1 - zf)), oy + p[0], p[1])
    B, n = K.new(), len(line)
    fns = [walls_[0]] + [cover] * (len(lid) - 1) + [walls_[2], K.patch("dark")]
    for k in range(n):
        p, q = line[k], line[(k + 1) % n]
        B.face([at(-1, p), at(1, p), at(1, q), at(-1, q)], fns[k])
    for s in (-1, 1):
        B.face([at(s, p) for p in line], walls_[1])
    return B


def wheel(b, x, y, n):
    """A closed wheel, a flat on the ground; under a high tub its upper side
    reaches up into the tub as the castor's fork."""
    r, w = b["wheel"]
    z = r * math.cos(math.pi / n)
    pts = [(x - w / 2, y + r * math.sin(a), z - r * math.cos(a))
           for a in ((k + 0.5) * 2 * math.pi / n for k in range(n))]
    if b["z"][0] > 2 * z:
        crown = max(q[2] for q in pts)
        pts = [(q[0], q[1], b["z"][0] + 0.004) if crown - q[2] < 1e-6 else q for q in pts]
    return K.extrude(pts, (w, 0.0, 0.0), K.patch("tread"), K.patch("tread"), K.patch("tread"))


def container(b, key, x, y, level):
    if level:
        out = [block(b, key, x, y, level)]
        if level == 1 and b is L.BIG:           # the castors in the light, at the front
            top, (r, w) = b["z"][0] + 0.01, b["wheel"]
            out += [PK.sliver(K, "tread", (x + dx, y + dy, 0.0), (x + dx, y + dy, top),
                              (w * 0.8, 0.0, 0.0), (0.0, r, 0.0)) for dx, dy in b["at"] if dy < 0]
        return out
    n = 6 if b is L.BIG else 8
    out = [tub(b, key, x, y)] + [wheel(b, x + dx, y + dy, n) for dx, dy in b["at"]]
    if b is L.BIG:                              # its push bar, on the doorway's side
        z, yy = 0.875, y - 0.372
        path = [(x - 0.24, y - 0.33, z), (x - 0.24, yy, z), (x + 0.24, yy, z),
                (x + 0.24, y - 0.33, z)]
        flat = K.patch("steel")
        rings = []
        r = 0.012
        for (px, py, pz), sx in zip(path, (-1, -1, 1, 1)):
            k = 0.0 if abs(py - yy) > 1e-6 else 1.0
            rings.append([(px + sx * r, py - k * r, pz - r), (px + sx * r, py - k * r, pz + r),
                          (px - sx * r, py + k * r, pz + r), (px - sx * r, py + k * r, pz - r)])
        out.append(K.loft(rings, [flat] * 3, flat, flat))
    return out


def parts(level):
    out = [walls(), roof()] + posts(level) + (plates() if level == 0 else [])
    for b, key, x, y in L.ROW:
        out += container(b, key, x, y, level)
    return out


FOOTPRINT = [(-L.HX, -L.HY), (L.HX, -L.HY), (L.HX, L.HY), (-L.HX, L.HY)]
P = YT.Prop(HERE, L, parts, FOOTPRINT)
K = P.kit

if __name__ == "__main__":
    P.main()
