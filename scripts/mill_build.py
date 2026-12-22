# SPDX-License-Identifier: GPL-3.0-or-later

"""The Blender half of a mill's set (scripts/mill_kit.py paints it): closed
solids, a wall's openings and a tier's assembly from solids that touch nothing.

    KIT = MB.Kit(L.ATLAS, L.R, L.PATCHES)
    parts = [KIT.box(0, 1, 0, 1, 0, 2, KIT.P("steel")), ...]
    obj = MB.assemble("name_LOD0", parts, kit=roof_safety.solids(...))

A tier is disjoint closed solids, GAP apart, joined into one mesh; what really
merges, such as a heap against its walls, is one Fused solid. assemble() triangulates each, turns it outward, refuses one that is
open, faces inward or has a zero-area triangle, and refuses two that meet.

Runs inside Blender only.
"""

import functools
import math

import bmesh
import bpy
from mathutils import Vector

import asset_build
import door_floor as DF
import roof_safety as RS
import shell_build as SB

GAP = 0.002
DECK_T, RAIL_H = 0.20, 1.10                     # a platform's thickness, its railing's top


def true_r(r, n):
    """The corner radius of *n* sides whose outline is on average as wide as
    the round one's, so that a vessel or a stack keeps its width at a tier
    switch."""
    return r * (math.pi / n) / math.sin(math.pi / n)


def octagon(cx, cy, a):
    """A platform's outline, its flat sides *a* from the middle."""
    return SB.circle(cx, cy, a / math.cos(math.pi / 8), 8)


class Shell:
    """Planar faces that close into one solid: outlines in the plane of a
    place(a, b) -> point, with holes. Every corner of any face that lies on
    another's edge becomes a corner of that one too, so they meet on the
    same vertices."""

    def __init__(self):
        self.faces = []

    def add(self, place, outline, uv, holes=()):
        self.faces.append((place, SB.dedupe(list(outline)), [list(h) for h in holes], uv))

    def rect(self, place, s0, s1, z0, z1, uv, holes=()):
        self.add(place, SB.rect_poly((s0, s1, z0, z1)), uv, holes)

    def build(self, B):
        pts = {tuple(round(v, 6) for v in place(*q)) for place, o, holes, _u in self.faces
               for loop in [o] + holes for q in loop}
        pts = [Vector(p) for p in pts]

        def thread(place, loop):
            out = []
            for a, b in SB.edges(loop):
                pa, pb = Vector(place(*a)), Vector(place(*b))
                d = pb - pa
                on = []
                for p in pts:
                    t = (p - pa).dot(d) / d.length_squared
                    if 1e-5 < t < 1 - 1e-5 and (pa + d * t - p).length < 1e-5:
                        on.append(t)
                out += [a] + [(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t) for t in sorted(on)]
            return out
        for place, outline, holes, uv in self.faces:
            loops = [thread(place, h) for h in [outline] + holes]
            if not holes and len(loops[0]) == 4:
                B.face([place(*q) for q in loops[0]], uv)
            else:
                SB.fill_planar(B, loops, place, uv)
        return B


class Kit:
    """The solids of one asset, on its atlas's regions *R* and flat cells."""

    def __init__(self, atlas, R, patches):
        self.R, self.patches = R, patches
        self.builder = functools.partial(SB.Builder, atlas, digits=5)

    # ------------------------------------------------------------------ UVs
    def P(self, name):
        return SB.uv_patch(self.patches[name])

    def region(self, fr, name, s0, z0):
        """Region *name* at its density, its lower-left corner at (s0, z0)."""
        x, y, w, h, p = self.R[name]
        return SB.uv_region(fr, (x, y, w, h), s0, z0, p)

    # --------------------------------------------------------------- solids
    def box(self, x0, x1, y0, y1, z0, z1, sides, top=None, bottom=None):
        return SB.box(self.builder(), x0, x1, y0, y1, z0, z1, sides, top or sides, bottom or top or sides)

    def extrude(self, ring, place, a0, a1, sides, end0, end1=None):
        """A solid with the section *ring* of (p, q), from a0 to a1:
        place(p, q, a) -> point. *sides*: one UV function, or one an edge."""
        B = self.builder()
        sides = sides if isinstance(sides, list) else [sides] * len(ring)
        for ((p, q), (r, s)), fn in zip(SB.edges(ring), sides):
            B.face([place(p, q, a0), place(r, s, a0), place(r, s, a1), place(p, q, a1)], fn)
        SB.fill_planar(B, [ring], lambda p, q: place(p, q, a0), end0)
        SB.fill_planar(B, [ring], lambda p, q: place(p, q, a1), end1 or end0)
        return B

    def bar(self, p, q, w, h, uv, up=(0.0, 0.0, 1.0), sides=4):
        """A straight member *w* wide and *h* deep from *p* to *q*;
        three-sided on request, its ridge up."""
        p, q = Vector(p), Vector(q)
        ax = (q - p).normalized()
        side = ax.cross(Vector(up)).normalized()
        top = side.cross(ax)
        sec = [(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)] if sides == 4 else \
            [(-w / 2, -h / 2), (w / 2, -h / 2), (0.0, h / 2)]
        return self.extrude(sec, lambda a, b, e: tuple((p, q)[e] + side * a + top * b), 0, 1, uv, uv)

    def drum(self, cx, cy, rings, n, sides, top, phase=0.5):
        """An upright solid of *n* sides through the (radius, z) *rings*."""
        B = self.builder()
        pts = [[(x, y, z) for x, y in SB.circle(cx, cy, r, n, phase)] for r, z in rings]
        for a, b in zip(pts, pts[1:]):
            for k in range(n):
                j = (k + 1) % n
                B.face([a[k], a[j], b[j], b[k]], sides)
        B.face(pts[-1], top)
        B.face(list(reversed(pts[0])), top)
        return B

    def turned(self, cx, cy, rings, n, skins, top, bottom, phase=0.5, smooth=True):
        """An upright solid of *n* sides through the (radius, z) *rings*, from
        the bottom up; a level ledge is two rings at one height. *skins*, one
        a band between two rings: a UV function of a point, or ("wrap", fn)
        with fn(t, z), t the share of the way round, 0..1, which has no seam; or
        a list of functions, one a side.
        *smooth* shades it round, its rings sharp."""
        B = self.builder()
        pts = [[(x, y, z) for x, y in SB.circle(cx, cy, r, n, phase)] for r, z in rings]
        for a, b, skin in zip(pts, pts[1:], skins):
            for k in range(n):
                j = (k + 1) % n
                q = [a[k], a[j], b[j], b[k]]
                if isinstance(skin, tuple):
                    t = (k / n, (k + 1) / n, (k + 1) / n, k / n)
                    B.face(q, [skin[1](u, co[2]) for u, co in zip(t, q)], smooth)
                else:
                    B.face(q, skin[k] if isinstance(skin, list) else skin, smooth)
        B.face(pts[-1], top)
        B.face(list(reversed(pts[0])), bottom)
        return self._round(B) if smooth else B

    def pipe(self, path, r, n, uv, smooth=True):
        """A round pipe of radius *r* and *n* sides along the points *path*,
        mitred at its bends, its ends square. *uv*: a UV function of a point,
        or ("wrap", fn, end) with fn(t, d), t the share of the way round and d
        the metres along the centre line, and *end* the ends' function."""
        p = [Vector(q) for q in path]
        d = [(b - a).normalized() for a, b in zip(p, p[1:])]
        u = d[0].orthogonal().normalized() if abs(d[0].z) > 0.99 else d[0].cross(Vector((0, 0, 1))).normalized()
        w = d[0].cross(u)
        a = [(i + 0.5) * 2.0 * math.pi / n for i in range(n)]
        ring = [p[0] + (u * math.cos(t) + w * math.sin(t)) * r for t in a]
        rings = [ring]
        for i in range(1, len(p)):              # along each leg to the plane of its far end
            m = d[i - 1] if i == len(p) - 1 else (d[i - 1] + d[i]).normalized()
            ring = [q + d[i - 1] * ((p[i] - q).dot(m) / d[i - 1].dot(m)) for q in ring]
            rings.append(ring)
        B, wrap = self.builder(), None
        if isinstance(uv, tuple):
            _w, wrap, uv = uv
        run = 0.0                               # each corner's own metres, so that a mitre stays true
        for i, (g, h) in enumerate(zip(rings, rings[1:])):
            for k in range(n):
                j = (k + 1) % n
                skin = uv
                if wrap:
                    skin = [wrap(t, run + (q - p[i]).dot(d[i])) for t, q in
                            ((k / n, g[k]), ((k + 1) / n, g[j]), ((k + 1) / n, h[j]), (k / n, h[k]))]
                B.face([tuple(g[k]), tuple(g[j]), tuple(h[j]), tuple(h[k])], skin, smooth)
            run += (p[i + 1] - p[i]).length
        B.face([tuple(q) for q in rings[-1]], uv)
        B.face([tuple(q) for q in reversed(rings[0])], uv)
        return self._round(B, rings) if smooth else B

    @staticmethod
    def _round(B, rings=None):
        """Mark *B* to stay smooth in assemble(), sharp where its section
        turns: at its rings, level ones by default."""
        keys = None if rings is None else [{B.cache[B.key(q)] for q in g} for g in rings]
        for e in B.bm.edges:
            v, o = e.verts
            e.smooth = not (abs(v.co.z - o.co.z) < 1e-6 if keys is None else
                            any(v in g and o in g for g in keys))
        B.smooth = True
        return B

    def hoop(self, ring, z, w, h, uv, inset=0.0, sides=3, skip=None):
        """A bar round the closed plan outline *ring* (convex, anticlockwise),
        *inset* inside it, its top at *z*, *w* wide and *h* deep: a railing's
        rail. Three-sided, its outer face and top full; or four-sided. Its
        side *skip* is left out and the two ends closed, where a bridge lands."""
        def shrunk(e):
            out, m = [], len(ring)
            for i in range(m):
                a, b, c = (Vector(ring[(i + k) % m]) for k in (-1, 0, 1))
                p, q = (b - a).normalized(), (c - b).normalized()
                np, nq = Vector((-p.y, p.x)), Vector((-q.y, q.x))
                out.append(b + (np + nq) * (e / (1.0 + np.dot(nq))))
            return out
        o, i = shrunk(inset), shrunk(inset + w)
        sec = [(o, z - h), (o, z), (i, z)] + ([(i, z - h)] if sides == 4 else [])
        B, m = self.builder(), len(ring)
        for (a, za), (b, zb) in SB.edges(sec):
            for k in range(m):
                j = (k + 1) % m
                if k != skip:
                    B.face([(*a[k], za), (*a[j], za), (*b[j], zb), (*b[k], zb)], uv)
        if skip is not None:
            for k in (skip, (skip + 1) % m):
                B.face([(*a[k], za) for a, za in sec], uv)
        return B

    def thin(self, a, b, w, patch="rail"):
        """An upright bar as a tetrahedron on the skew diagonals of its box."""
        B, h = self.builder(), w / 2
        p, q = (a[0] - h, a[1] - h, a[2]), (a[0] + h, a[1] + h, a[2])
        r, s = (b[0] - h, b[1] + h, b[2]), (b[0] + h, b[1] - h, b[2])
        for f in ((p, q, r), (q, p, s), (r, s, p), (s, r, q)):
            B.face(f, self.P(patch))
        return B

    def deck(self, ring, z, holes=()):
        """A platform, its top at *z*, its plan *ring* with *holes*: it needs
        the patches grate, steeld and rail."""
        S = Shell()
        for zz, fn in ((z, "grate"), (z - DECK_T, "steeld")):
            S.add(lambda x, y, zz=zz: (x, y, zz), ring, self.P(fn), holes)
        for k, loop in enumerate([ring] + list(holes)):
            for (a, b), (c, d) in SB.edges(loop):
                S.add(lambda t, zz, a=a, b=b, c=c, d=d: (a + (c - a) * t, b + (d - b) * t, zz),
                      [(0.0, z - DECK_T), (1.0, z - DECK_T), (1.0, z), (0.0, z)],
                      self.P("steeld" if k else "rail"))
        return S.build(self.builder())

    def railing(self, ring, z, level, skip=None, middles=True):
        """Round a platform: a rail, a knee rail and posts, thinned by tier.
        None along its side *skip*; *middles* off, posts at the corners only."""
        w = 0.06
        out = [self.hoop(ring, z + RAIL_H, w, w, self.P("rail"), 0.04, skip=skip)]
        if level < 2:
            out.append(self.hoop(ring, z + 0.58, 0.04, 0.05, self.P("rail"), 0.12, skip=skip))
            m = Vector((sum(q[0] for q in ring), sum(q[1] for q in ring))) / len(ring)
            posts = []
            for a, b in SB.edges(ring):
                posts += [a] + ([((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)] if level == 0 and middles else [])
            for q in posts:
                d = (Vector(q) - m).normalized()
                x, y = Vector(q) - d * 0.07
                a, b = (x, y, z + GAP), (x, y, z + RAIL_H - w - GAP)
                if level == 0:
                    out.append(self.bar(a, b, 0.05, 0.05, self.P("rail"), up=(d.x, d.y, 0.0), sides=3))
                else:
                    out.append(self.thin(a, b, 0.055))
        return out

    def rails(self, line, z, level, step=1.6):
        """A railing along the plan points *line*, square to each other, at
        height *z*, on posts at most about *step* apart, thinned by tier."""
        out, w = [], 0.06
        p = [Vector(q) for q in line]
        for k, (a, b) in enumerate(zip(p, p[1:])):
            d = (b - a).normalized()
            e = d * (w / 2 + GAP)                   # every second run stops against the others' sides
            if k % 2:
                a1, b1 = a - d * w / 2, b + d * w / 2 if k < len(p) - 2 else b
            else:
                a1, b1 = a + e if k else a, b - e
            for h, t in ((RAIL_H - w / 2, w), (0.55, 0.045))[:2 if level < 2 else 1]:
                out.append(self.bar((*a1, z + h), (*b1, z + h), t, t, self.P("rail"), sides=4 if level == 0 else 3))
            if level > 1:
                continue
            m = max(1, int(round((b - a).length / (step * (1 + level)))))
            for i in range(m + (k == len(p) - 2)):
                q = a + (b - a) * i / m
                foot, head = (*q, z + GAP), (*q, z + RAIL_H - w - GAP)
                for lo, hi in ((foot[2], z + 0.52), (z + 0.58, head[2])):
                    if level == 0:
                        out.append(self.bar((*q, lo), (*q, hi), 0.05, 0.05, self.P("rail"), up=(d.x, d.y, 0.0),
                                            sides=3))
                if level == 1:
                    q = q + Vector((d.y, -d.x)) * 0.07 + d * (0.10 if k and not i else 0.0)
                    out.append(self.thin((*q, foot[2]), (*q, z + RAIL_H - 0.02), 0.055))
        return out

    def mouth(self, fr, s0, s1, z0, z1, frame, depth, inner="dark", skins=("soffit", "wall", "edge", "wall"),
              face="edge"):
        """A closed casing standing *depth* back from wall plane *fr*, the
        plane two models share: on it a dark painted opening s0..s1, z0..z1
        within a *frame* that wide. Nothing passes the plane. *skins* are the
        casing's patches, bottom, right, top and left; *face*, the frame's."""
        S = Shell()
        a, b, lo, hi = s0 - frame, s1 + frame, z0 - frame, z1 + frame
        S.rect(fr.P, a, b, lo, hi, self.P(face), [SB.rect_poly((s0, s1, z0, z1))])
        S.rect(fr.P, s0, s1, z0, z1, self.P(inner))
        ring = [(a, lo), (b, lo), (b, hi), (a, hi)]
        for (p, q), fn in zip(SB.edges(ring), skins):
            S.add(lambda t, o, p=p, q=q: fr.P(p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t, o),
                  [(0.0, 0.0), (1.0, 0.0), (1.0, -depth), (0.0, -depth)], self.P(fn))
        S.add(lambda s, z: fr.P(s, z, -depth), ring, self.P("dark"))
        return S.build(self.builder())


class Item:
    """An opening's picture on a wall: *hole*, its casing included, and in it
    the reveal *rect*, *depth* deep where a tier cuts it. One standing on the
    ground (*foot*) has a door_floor.Floor."""

    def __init__(self, name, s, z, size, depth, case, foot=False, floor=None):
        w, h = size
        self.name, self.s, self.z, self.size, self.depth, self.floor = name, s, z, size, depth, floor
        self.rect = (s - w / 2, s + w / 2, z, z + h)
        self.hole = (s - w / 2 - case, s + w / 2 + case, z - (0.0 if foot else case), z + h + case)
        self.foot = foot

    def add(self, K, S, B, fr, cut):
        """Its faces into Shell *S*, and the reveal into Builder *B*."""
        a0, a1, b0, b1 = self.hole
        s0, s1, z0, z1 = self.rect
        fn = K.region(fr, self.name, a0, b0)
        if not cut or not self.depth:
            S.rect(fr.P, *self.hole, fn)
            return
        if self.foot:
            S.add(fr.P, [(a0, b0)] + DF.notch(self.rect) + [(a1, b0), (a1, b1), (a0, b1)], fn)
            DF.recess(B, fr, self.rect, 0.0, -self.depth, None, [K.P("reveal")] * 4, self.floor)
            z0 += DF.T
        else:
            S.rect(fr.P, *self.hole, fn, [SB.rect_poly(self.rect)])
            SB.recess(B, fr, SB.rect_poly(self.rect), 0.0, -self.depth, None,
                      [K.P("edge")] + [K.P("reveal")] * 3)
        B.face([fr.P(s, z, -self.depth) for s, z in SB.rect_poly((s0, s1, z0, z1))], fn)


class Fused:
    """One solid from several that overlap or touch: their exact union, on
    the 0.1 mm grid, for assemble(). Only for what really merges, such as a
    heap lying against a wall, whose hidden faces go with it."""

    def __init__(self, parts):
        objs = [asset_build.to_object(B, "tmp_fuse%d" % i) for i, B in enumerate(parts)]
        obj = asset_build.union(objs[0], objs[1:], snap=asset_build.SNAP)
        self.bm = bmesh.new()
        self.bm.from_mesh(obj.data)
        self.uv = self.bm.loops.layers.uv.active
        bpy.data.objects.remove(obj)
        bmesh.ops.remove_doubles(self.bm, verts=self.bm.verts[:], dist=5e-5)
        bmesh.ops.dissolve_degenerate(self.bm, edges=self.bm.edges[:], dist=5e-5)
        # the cuts' leftovers across flat faces, up to the UVs' own borders
        bmesh.ops.dissolve_limit(self.bm, angle_limit=0.002, use_dissolve_boundaries=False,
                                 verts=self.bm.verts[:], edges=self.bm.edges[:], delimit={'UV'})


def assemble(name, parts, kit=()):
    """One object *name* from the closed solids *parts* and the ladder's
    *kit*, (solid, name) pairs; raises on a fault in any of them."""
    for i, B in enumerate(parts):
        bm = B.bm
        bmesh.ops.triangulate(bm, faces=bm.faces[:], quad_method='BEAUTY', ngon_method='BEAUTY')
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
        if any(len(e.link_faces) != 2 for e in bm.edges):
            e = next(e for e in bm.edges if len(e.link_faces) != 2)
            raise ValueError("%s: solid %d is open at %s" % (name, i, [tuple(v.co) for v in e.verts]))
        if bm.calc_volume(signed=True) <= 0.0:
            raise ValueError("%s: solid %d faces inward" % (name, i))
        for f in bm.faces:
            if not getattr(B, "smooth", False):
                f.smooth = False
            if f.calc_area() < 1e-8:
                raise ValueError("%s: solid %d has a zero-area triangle" % (name, i))
    obj = asset_build.to_object(parts[0], name)
    obj.data.name = name + "_mesh"
    RS.append(obj, [(B, "solid%d" % i) for i, B in enumerate(parts[1:], 1)] + list(kit), check=True)
    return obj
