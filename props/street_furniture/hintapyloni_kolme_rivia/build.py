# SPDX-License-Identifier: GPL-3.0-or-later

"""Deterministic rebuild of hintapyloni_kolme_rivia, all three LOD tiers.

A roadside fuel price pylon: a flat slab on a concrete foot, a lit header
with a pump mark, three rows of prices, a plain lower part. Dimensions, atlas
layout and textures live in pylon_atlas.py beside this file. Rebuild from the
repository root, textures first (system Python with scipy and Pillow), then
the tiers in Blender:

    python3 props/street_furniture/hintapyloni_kolme_rivia/pylon_atlas.py export
    blender --background --python props/street_furniture/hintapyloni_kolme_rivia/build.py

Every tier is one closed solid, authored face by face with its outward
winding; build_lod() refuses an open edge, a flipped face or a volume that is
not the one the dimensions give. The pylon is the same after half a turn, so
each face is authored once, on the -Y or +X side, and made twice.

    LOD0  the price panels recessed, the header proud, its corners round
    LOD1  the panels flat, the header proud, its corners in two chamfers
    LOD2  one plain slab on the foot, each side one quad

Pivot: on the ground at the foot's centre, the build origin. No front: both
broad faces are the same.
"""

import importlib
import math
import os
import sys

import bmesh
import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import pylon_atlas as L  # noqa: E402  (the dimensions and the atlas layout)
importlib.reload(L)       # an interactive session must not keep a stale layout

sys.path.insert(0, L.SCRIPTS)
import asset_build  # noqa: E402

asset_build.check_toolchain()
ASSET = L.ASSET
LEVELS = (0, 1, 2)
A = asset_build.Asset(ASSET, HERE, L.VARIANTS, L.DEFAULT_VARIANT, tint=(1.0, 1.0, 1.0),
                      levels=LEVELS, pivot=(0.0, 0.0, 0.0))
CORNER = {0: 6, 1: 2}         # segments in each of the header's round corners


# ================================================================ builder
class Builder:
    """A closed solid with a half-turn symmetry about Z, UVs in atlas pixels."""

    def __init__(self):
        self.bm = bmesh.new()
        self.uv = self.bm.loops.layers.uv.new("UVMap")
        self.cache = {}

    def v(self, co):
        key = tuple(round(c, 6) + 0.0 for c in co)
        if key not in self.cache:
            self.cache[key] = self.bm.verts.new(key)
        return self.cache[key]

    def face(self, cos, uvfn, smooth=False):
        f = self.bm.faces.new([self.v(co) for co in cos])
        f.smooth = smooth
        for loop, co in zip(f.loops, cos):
            u, w = uvfn(co)
            loop[self.uv].uv = (u / L.ATLAS, w / L.ATLAS)

    def twice(self, cos, uvfn, smooth=False):
        """The face as given and turned half round, with the same UVs."""
        self.face(cos, uvfn, smooth)
        turned = [(-x, -y, z) for x, y, z in cos]
        self.face(turned, lambda co: uvfn((-co[0], -co[1], co[2])), smooth)


    def fan(self, a, b, chain, uvfn):
        """twice() for the polygon a, b, *chain*, whose chain lies on one
        line: triangles from b to the chain's first half and from a to its
        second, so none of them is flat."""
        k = len(chain) // 2
        for p, q in zip(chain[:k], chain[1:k + 1]):
            self.twice([b, p, q], uvfn)
        self.twice([a, b, chain[k]], uvfn)
        for p, q in zip(chain[k:], chain[k + 1:]):
            self.twice([a, p, q], uvfn)


def patch(name):
    x, y, w, h = L.RECTS[name]
    return lambda co: (x + w / 2.0, y + h / 2.0)


def broad(co):
    return L.face_uv(co[0], co[2])


def narrow(co):
    return L.side_uv(co[1], co[2])


# ================================================================== parts
def foot(B):
    """The concrete foot, its top a ring round the slab."""
    a, b, h = L.FOOT_W / 2.0, L.FOOT_D / 2.0, L.FOOT_H
    sx, sy, _, _ = L.RECTS["FOOT_SIDE"]
    tx, ty, _, _ = L.RECTS["FOOT_TOP"]

    def top(co):
        return tx + L.m(co[0] + a), ty + L.m(co[1] + b)
    B.twice([(-a, -b, 0), (a, -b, 0), (a, -b, h), (-a, -b, h)],
            lambda co: (sx + L.m(co[0] + a), sy + L.m(co[2])))
    B.twice([(a, -b, 0), (a, b, 0), (a, b, h), (a, -b, h)],
            lambda co: (sx + L.m(co[1] + b), sy + L.m(co[2])))
    B.twice([(-a, -b, h), (a, -b, h), (L.HW, -L.HD, h), (-L.HW, -L.HD, h)], top)
    B.twice([(a, -b, h), (a, b, h), (L.HW, L.HD, h), (L.HW, -L.HD, h)], top)
    B.face([(-a, b, 0), (a, b, 0), (a, -b, 0), (-a, -b, 0)], patch("BOTTOM"))


def rows_recessed(B):
    """LOD0's price rows: a frame round three panels set back into it."""
    w, p = L.HW, L.PW / 2.0
    y, yi = -L.HD, -L.HD + L.RECESS
    cuts = [z for i in reversed(range(L.ROWS)) for z in L.panel_z(i)]
    z0, z1 = L.Z_ROWS, L.Z_HEAD
    B.fan((-w, y, z1), (-w, y, z0), [(-p, y, z) for z in cuts], broad)
    B.fan((w, y, z0), (w, y, z1), [(p, y, z) for z in reversed(cuts)], broad)
    B.twice([(-w, y, z0), (w, y, z0), (p, y, cuts[0]), (-p, y, cuts[0])], broad)
    B.twice([(-p, y, cuts[-1]), (p, y, cuts[-1]), (w, y, z1), (-w, y, z1)], broad)
    for a, b in zip(cuts[1::2], cuts[2::2]):
        B.twice([(-p, y, a), (p, y, a), (p, y, b), (-p, y, b)], broad)
    dark = patch("REVEAL")
    for i in range(L.ROWS):
        a, b = L.panel_z(i)
        B.twice([(-p, yi, a), (p, yi, a), (p, yi, b), (-p, yi, b)], broad)
        B.twice([(-p, y, a), (p, y, a), (p, yi, a), (-p, yi, a)], dark)
        B.twice([(-p, yi, b), (p, yi, b), (p, y, b), (-p, y, b)], dark)
        B.twice([(-p, y, a), (-p, yi, a), (-p, yi, b), (-p, y, b)], dark)
        B.twice([(p, yi, a), (p, y, a), (p, y, b), (p, yi, b)], dark)


def quad_front(B, y, z0, z1):
    B.twice([(-L.HW, y, z0), (L.HW, y, z0), (L.HW, y, z1), (-L.HW, y, z1)], broad)


def quad_side(B, z0, z1):
    B.twice([(L.HW, -L.HD, z0), (L.HW, L.HD, z0), (L.HW, L.HD, z1), (L.HW, -L.HD, z1)],
            narrow)


def header(B, seg):
    """The lit box, proud of both faces, *seg* segments to a top corner."""
    w, d, h, z0, z1, r = L.HW, L.HD, L.HDP, L.Z_HEAD, L.TOP, L.RADIUS
    rx, ry, _, _ = L.RECTS["RIM"]
    # the outline over the top, from the right side's end to the left's
    right = [(w - r + r * math.cos(t), z1 - r + r * math.sin(t), r * t)
             for t in (math.pi / 2 * k / seg for k in range(seg + 1))]
    line = right + [(-x, z, L.RIM_LEN - s) for x, z, s in reversed(right)]
    B.twice([(-w, -h, z0), (w, -h, z0)] + [(x, -h, z) for x, z, _ in line], broad)
    B.twice([(-w, -h, z0), (-w, -d, z0), (w, -d, z0), (w, -h, z0)], patch("UNDER"))
    B.fan((w, h, z1 - r), (w, -h, z1 - r), [(w, y, z0) for y in (-h, -d, d, h)], narrow)
    for k, ((xa, za, sa), (xb, zb, sb)) in enumerate(zip(line, line[1:])):
        at = {(round(xa, 6), round(za, 6)): sa, (round(xb, 6), round(zb, 6)): sb}
        B.face([(xa, -h, za), (xa, h, za), (xb, h, zb), (xb, -h, zb)],
               lambda co, at=at: (rx + L.m(at[round(co[0], 6), round(co[2], 6)]),
                                  ry + L.m(co[1] + h)),
               smooth=k != seg)


def slab(B):
    """LOD2: the pylon as one box, from the foot to the top."""
    quad_front(B, -L.HD, L.FOOT_H, L.TOP)
    quad_side(B, L.FOOT_H, L.TOP)
    rx, ry, rw, rh = L.RECTS["RIM"]
    w, d, z = L.HW, L.HD, L.TOP
    B.face([(-w, -d, z), (w, -d, z), (w, d, z), (-w, d, z)],
           lambda co: (rx + rw * (0.5 - co[0] / (2 * w)), ry + rh / 2 + L.m(co[1])))


def volume(level):
    """The tier's solid volume from the dimensions, to check the mesh by."""
    v = L.FOOT_W * L.FOOT_D * L.FOOT_H
    if level == 2:
        return v + L.W * L.D * (L.TOP - L.FOOT_H)
    v += L.W * L.D * (L.Z_HEAD - L.FOOT_H)
    r, n = L.RADIUS, CORNER[level]
    lost = 2 * (r * r - n * r * r / 2 * math.sin(math.pi / 2 / n))
    v += (L.W * (L.TOP - L.Z_HEAD) - lost) * 2 * L.HDP
    return v - (2 * L.ROWS * L.PW * L.PH * L.RECESS if level == 0 else 0.0)


# ================================================================== tiers
def build_lod(level):
    B = Builder()
    foot(B)
    if level == 2:
        slab(B)
    else:
        for a, b in ((L.FOOT_H, L.Z_ROWS), (L.Z_ROWS, L.Z_HEAD)):
            quad_side(B, a, b)
            if level == 0 and b == L.Z_HEAD:
                rows_recessed(B)
            else:
                quad_front(B, -L.HD, a, b)
        header(B, CORNER[level])
    bm = B.bm
    bmesh.ops.triangulate(bm, faces=bm.faces[:], quad_method='BEAUTY',
                          ngon_method='EAR_CLIP')
    for e in bm.edges:
        e.smooth = all(f.smooth for f in e.link_faces)
    flat = [f for f in bm.faces if f.calc_area() < 1e-8]
    bad = [e for e in bm.edges if not (e.is_manifold and e.is_contiguous)]
    vol = bm.calc_volume(signed=True)
    print("LOD%d: signed volume %.4f m3, by dimensions %.4f; %d open or flipped edges"
          % (level, vol, volume(level), len(bad)))
    if flat or bad or abs(vol - volume(level)) > 1e-3:
        raise ValueError("%s LOD%d: %d zero-area faces, %d open or flipped edges, "
                         "volume %.4f" % (ASSET, level, len(flat), len(bad), vol))
    name = "{}_LOD{}".format(ASSET, level)
    me = bpy.data.meshes.new(name + "_mesh")
    bm.to_mesh(me)
    bm.free()
    return bpy.data.objects.new(name, me)


def build_all():
    return A.build_all(L.check_layout, build_lod)


if __name__ == "__main__":
    A.main(build_all)
