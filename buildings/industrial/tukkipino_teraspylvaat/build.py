# SPDX-License-Identifier: GPL-3.0-or-later

"""Deterministic rebuild of tukkipino_teraspylvaat, all four LOD tiers.

    blender --background source.blend --python build.py

builds, exports, renders preview.png and variants.png, and writes the facts
sidecar; `-- facts` and `-- variants` after it do one thing alone. Bake the
textures first (python3 facade_atlas.py export): the UVs index into the
atlas, and the renders read it.

A load of logs lying front to rear between three steel posts at each end, on
three low bearers: a mill's log pile. Build frame: x along the pile, the front
toward -y, the plan's centre at the origin.

Construction. Disjoint closed solids in one mesh; nothing is unioned and
nothing touches, checked by roof_safety.clashes() on every tier.

    frame   two beams across the pile's ends, three posts on each, three
            bearers between them: every tier, and they alone set the bounds
    load    one solid, its flat front and rear painted with several hundred
            log ends. LOD0's stops under the top logs and is scalloped where
            logs lie against the posts; from LOD1 its top edge follows the top
            logs, coarser tier by tier (roundwood.skyline())
    logs    LOD0 lays the full top row and what lies on it as single tapered
            logs, front to rear
    ends    on LOD0 and LOD1 some ends stand out of the front and the rear

Every log the mesh models lies where facade_atlas.py paints it, and its end
takes the same picture, so the ends keep their place and colour on every tier.
"""

import functools
import importlib
import os
import sys

import bmesh
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import facade_atlas as L  # noqa: E402  (layout constants shared with the atlas)
importlib.reload(L)       # an interactive session must not keep a stale layout

sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "scripts"))
import asset_build  # noqa: E402
import roof_safety as RS  # noqa: E402
import roundwood as RW  # noqa: E402
import shell_build as SB  # noqa: E402
from asset_build import to_object  # noqa: E402

asset_build.check_toolchain()
BUILD = asset_build.Asset(L.ASSET, HERE, L.VARIANTS, L.DEFAULT_VARIANT, night_lit=False)
Builder = functools.partial(SB.Builder, L.ATLAS, digits=5)
GAP = 0.002
XI, S = L.X_IN, L.S

TOP_SIDES = 6                   # LOD0's loose logs, a flat toward each neighbour
END_SIDES = (7, 5)              # the proud ends, LOD0 and LOD1
END_KEEP = (len(L.PROUD[0]), 26)
ARC = {1: 3, 2: 1}              # points over a log on the top edge
FAR_STEP = 5                    # LOD3: every so many logs


# ================================================================ UV helpers
def P(name):
    return SB.uv_patch(L.PATCHES[name])


def face_uv(e):
    """The front's (0) or the rear's (1) picture, laid flat on (x, z)."""
    x, y, _w, _h, p = L.R[("front", "rear")[e]]
    if e:
        return lambda co: (x + (XI - co[0]) * p, y + co[2] * p)
    return lambda co: (x + (co[0] + XI) * p, y + co[2] * p)


def bark_uv(k, length=L.LOG_L):
    """Log *k*'s bark: (t 0..1 down the log, a 0..1 round it) -> pixels."""
    x, y, _w, h = L.STRIPS[k % L.BARKS]
    return lambda t, a: (x + 1.0 + t * (length * L.PPM - 2.0), y + a * h)


# =================================================================== frame
def bar(axis, at, lo, hi, z0, z1, region):
    """A square member along *axis* ("x", "y" or "z"), centred on *at*."""
    B, h = Builder(), S / 2.0
    x, y, w, ln, _p = L.R[region]
    if axis == "z":
        side = lambda co: (x + w / 2.0, y + co[2] / L.LZ * ln)          # noqa: E731
        box = (at[0] - h, at[0] + h, at[1] - h, at[1] + h, z0, z1)
    elif axis == "y":
        side = lambda co: (x + w / 2.0, y + (co[1] / L.LY + 0.5) * ln)  # noqa: E731
        box = (at[0] - h, at[0] + h, lo, hi, z0, z1)
    else:
        side = lambda co: (x + w / 2.0, y + (co[0] / L.LX + 0.5) * ln)  # noqa: E731
        box = (lo, hi, at[1] - h, at[1] + h, z0, z1)
    top = P("steeltop") if axis == "z" else side
    return SB.box(B, *box, side, top, P("steel"))


def frame(level):
    out, xe = [], L.LX / 2.0 - S / 2.0
    for s in (-1.0, 1.0):
        out.append(bar("y", (s * xe, 0.0), -L.LY / 2.0, L.LY / 2.0, 0.0, S, "beam"))
        out += [bar("z", (s * xe, y), 0, 0, S + GAP, L.LZ, "post") for y in L.POST_Y]
    if level < 2:               # painted on the load's foot after that
        x = L.LX / 2.0 - S - GAP
        out += [bar("x", (0.0, y), -x, x, 0.0, S, "beam") for y in L.POST_Y]
    return out


# ==================================================================== load
def side_line(col, s, e):
    """The scalloped side: up the logs against the posts, two points each.
    (x, z, log) from the foot."""
    out = [(s * XI, L.Z_LOG, 0)]
    for k, (z, r) in enumerate(col):
        x = XI - r
        if k:
            z0, r0 = col[k - 1]
            out.append((s * (XI - 0.55 * min(r, r0)), (z0 + r0 + z - r) / 2.0, k))
        out += [(s * (x + 0.87 * r), z - 0.5 * r, k), (s * (x + 0.87 * r), z + 0.5 * r, k)]
    return out


def outline(level, e):
    """The load's outline on the front (0) or the rear (1), anticlockwise
    seen from the front from its foot's left end, as (x, z, bark), where bark
    is the log its next edge belongs to, or None for the flat side's."""
    if level == 0:
        left, right = side_line(L.SIDES[0], -1.0, e), side_line(L.SIDES[1], 1.0, e)
        row, top = [log[e] for log in L.ROW1], []
        for (x, z, r), (x2, z2, r2) in zip(row, row[1:] + row[-1:]):
            # up between two logs, so no light shows under them
            top += [(x, z - 1.30 * r, None),
                    ((x + x2) / 2.0, min(z - 0.80 * r, z2 - 0.80 * r2), None)]
        top.pop()
        top = [(-XI, top[0][1], None)] + top + [(XI, top[-1][1], None)]
        lo = [p for p in left if p[1] < top[0][1] - 0.05]
        ro = [p for p in right if p[1] < top[-1][1] - 0.05]
        return ro, top, lo
    foot = L.Z_LOG if level == 1 else 0.0
    logs = [log[e] for log in L.surface()]
    if level < 3:
        line = RW.skyline(logs, ARC[level])
    else:
        line = [(x, z + 0.6 * r, k) for k, (x, z, r) in enumerate(logs)][::FAR_STEP]
        k = len(logs) - 1
        line = line[:-1] + [(logs[k][0], logs[k][1] + 0.6 * logs[k][2], k)]
    line[0] = (-XI, line[0][1], line[0][2])
    line[-1] = (XI, line[-1][1], line[-1][2])
    return [(XI, foot, None)], line, [(-XI, foot, None)]


def top_uv(co):
    x, y, _w, _h, p = L.R["top"]
    return (x + (co[0] + XI) * p, y + (co[1] + L.FACE_FAR) * p)


def side_uv(s):
    x, y, _w, _h, p = L.R["side"]
    return lambda co: (x + (s * co[1] + L.FACE) * p, y + co[2] * p)


def load(level):
    """The load as one closed solid, ruled from its front to its rear."""
    B = Builder()
    f = L.FACE if level == 0 else L.FACE_FAR
    ends = [outline(level, e) for e in (0, 1)]
    rings = [[(x, (-f, f)[e], z) for part in (r, list(reversed(t)), list(reversed(lft)))
              for x, z, _k in part] for e, (r, t, lft) in enumerate(ends)]
    right, top, left = ends[0]
    nr, nt = len(right), len(top)
    n = len(rings[0])
    if len(rings[1]) != n:
        raise ValueError("the load's front and rear outlines differ")
    for i in range(n):
        j = (i + 1) % n
        quad = [rings[0][i], rings[0][j], rings[1][j], rings[1][i]]
        if i == n - 1:
            uv = P("dark")
        elif nr - 1 <= i <= nr + nt - 1 and level == 0:
            uv = P("dark")
        elif nr <= i < nr + nt - 1:
            uv = top_uv
            if level < 3:
                a, b = top[nr + nt - 1 - i - 1], top[nr + nt - 1 - i]
                uv = arc_uv(level, a[2], a, b, quad)
        elif level == 0:
            side, k = (right, i) if i < nr else (left, n - 2 - i)
            uv = [bark_uv(side[k + 1][2] + (0 if i < nr else 5))(t, a) for t, a in
                  zip((0.04, 0.04, 0.96, 0.96), (0.4, 0.6, 0.6, 0.4))]
        else:
            uv = side_uv(1.0 if i < nr else -1.0)
        B.face(quad, uv)
    for e in (0, 1):
        ring = [(p[0], p[2]) for p in rings[e]]
        SB.fill_planar(B, [ring], lambda x, z, y=(-f, f)[e]: (x, y, z), face_uv(e))
    return B


def arc_uv(level, k, a, b, quad):
    """One facet between two points of the top edge on log *k*'s bark, the
    crown of the log at the strip's middle."""
    x, z, r = L.surface()[k][0]
    fn = bark_uv(SURFACE_ID[k])
    half = [0.5 + max(-0.24, min(0.24, 0.24 * (q[0] - x) / r)) for q in (b, a)]
    if half[0] == half[1]:
        half[1] = half[0] - 0.05
    return [fn(t, h) for t, h in zip((0.03, 0.03, 0.97, 0.97),
                                     (half[0], half[1], half[1], half[0]))]


SURFACE_ID = [L.strip_of(L.LOOSE.index(log)) for log in L.surface()]


# ==================================================================== logs
def loose_logs():
    out = []
    for k, (a, b) in enumerate(L.LOOSE):
        y0 = -2.535 + 0.20 * float(L.atlas.hash_unit(5, k)) ** 2
        y1 = 2.535 - 0.20 * float(L.atlas.hash_unit(6, k)) ** 2
        out.append(RW.log(Builder(), (a[0], y0, a[1]), (b[0], y1, b[1]), a[2], b[2], TOP_SIDES,
                          bark_uv(L.strip_of(k)), face_uv(0), face_uv(1), phase=0.0))
    return out


def proud_ends(level):
    out = []
    f = L.FACE if level == 0 else L.FACE_FAR
    for e in (0, 1):
        s = (-1.0, 1.0)[e]
        kept = sorted(L.PROUD[e], key=lambda q: -q[3])[:END_KEEP[level]]
        for k, (x, z, r, d) in enumerate(kept):
            near, far = s * (f + GAP), s * (L.FACE + d)
            if abs(far) < abs(near) + 0.02:
                continue
            uv = bark_uv(k, 0.4)
            y0, y1 = (far, near) if e == 0 else (near, far)
            out.append(RW.log(Builder(), (x, y0, z), (x, y1, z), r, r, END_SIDES[level], uv,
                              face_uv(0) if e == 0 else P("dark"),
                              P("dark") if e == 0 else face_uv(1)))
    return out


# ================================================================= assembly
def build_lod(level):
    parts = [load(level)] + frame(level)
    if level == 0:
        parts += loose_logs()
    if level < 2:
        parts += proud_ends(level)
    for B in parts:
        bmesh.ops.triangulate(B.bm, faces=B.bm.faces[:], quad_method='BEAUTY',
                              ngon_method='BEAUTY')
        bmesh.ops.recalc_face_normals(B.bm, faces=B.bm.faces[:])
        if B.bm.calc_volume(signed=True) <= 0.0:
            raise ValueError("LOD%d has a solid that faces inward" % level)
        for f in B.bm.faces:
            f.smooth = False
            if f.calc_area() < 1e-8:
                raise ValueError("LOD%d has a zero-area triangle" % level)
    obj = to_object(parts[0], "%s_LOD%d" % (L.ASSET, level))
    obj.data.name = obj.name + "_mesh"
    RS.append(obj, [(B, "solid%d" % i) for i, B in enumerate(parts[1:])], check=True)
    return obj


# =================================================================== checks
def check_layout():
    bad = []
    for e in (0, 1):
        for i, log in enumerate(L.LOOSE):
            x, z, r = log[e]
            if abs(x) + r > XI + 1e-6:
                bad.append("log %d leaves the posts" % i)
            if z + L.GROW * r > L.LZ - 0.05:
                bad.append("log %d is higher than the posts" % i)
        for x, z, r, d in L.PROUD[e]:
            if L.FACE + d > L.LY / 2.0 - 0.001:
                bad.append("an end stands past the plan")
            if z + r > L.bed_top(e)(x) - 0.05:
                bad.append("a proud end runs into the top row")
    return bad


def build_all():
    """Build every tier; the tier bookkeeping is asset_build's."""
    return BUILD.build_all(check_layout, build_lod)


def facts():
    """The frame's outline is the footprint: the end beams' outer edges, and
    the logs lie within them. No door and no storey."""
    x, y = L.LX / 2.0, L.LY / 2.0
    return {"hero": False, "dwellings": 0, "footprint": [(-x, -y), (x, -y), (x, y), (-x, y)],
            "storeys": [], "doors": []}


if __name__ == "__main__":
    BUILD.main(build_all, facts)
