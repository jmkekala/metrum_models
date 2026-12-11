# SPDX-License-Identifier: GPL-3.0-or-later

"""The vegetation build kit (CLAUDE.md, Vegetation): wood as closed tapered
tubes, leaves and fruit as back-to-back card pairs, a tree's fruit as
closed solids, the wind data in the mesh, the tiers and the facts.

A plant's build.py describes its shape; everything else is here or in
scripts/asset_build.py, which PlantAsset extends:

    import vegetation as V
    LAYOUT = V.Layout(**family.LAYOUT)      # the family's atlases (pure data)
    A = V.PlantAsset(ASSET, HERE, "shrub", family.VARIANTS, "ripe", LAYOUT,
                     cutoff=family.CUTOFF,
                     keeps=("every stem and card pair", "main stems, ...", "..."))

    def build_lod(level):
        P = V.Plant(LAYOUT)
        P.tube(points, radii, sides=4, band="bark_old", phase=0.3,
               sway=[...])                              # wood, slot 0
        P.card(base, up, facing, 0.40, 0.40, "shoot_a", phase=0.3,
               sway=(0.10, 0.16))                       # a leaf card pair, slot 1
        P.crossed(base, (0, 0, -1), facing, 0.16, 0.24, "strig_a", phase=0.3,
                  sway=(0.1, 0.1), flutter=(0.0, 0.0))  # fruit: two crossed pairs
        P.sphere(centre, 0.035, "apple", phase=0.3, sway=0.5)  # a tree's fruit, slot 0
        return P.finish("%s_LOD%d" % (ASSET, level), A.crown)  # A.crown: LOD0's

    def build_all():
        return A.build_all(check_layout, build_lod)

    if __name__ == "__main__":
        A.main(build_all, facts=None)        # PlantAsset states the facts itself

Build frame: metres, Blender Z up, the pivot at the origin on the ground at
the stem base (a shrub's stem cluster's centre, a tree's trunk). Every
point given to a Plant is in that frame. No front: the consumer yaws it.

Layout: a family's two atlases as plain data, so the family's texture
generator (system Python) and the Blender build share one module: the
cutout atlas's cells (id -> (role, material, [x, y, w, h] in pixels from
the image's top left)) and the opaque atlas's bark bands (name -> (x0, x1)
in pixels: a full-height column that tiles in V, U running once round a
stem) at bark_tpm texels per metre along V, and its opaque cells in the
same cells table with material "opaque": a tree's fruit (role "fruit",
listed in the sidecar) and the cut ends and wounds (role WOOD, which the
sidecar's cells do not list; a tube's caps sample one).

Vertex data, wind version 1 (CLAUDE.md, Vertex data):
    COLOR_0 RGB   on cards the crown occlusion, grey, OCCLUSION[0]..1 from
                  sky rays through the crown (an ellipsoid fitted to LOD0's
                  cards, Crown); on wood and fruit a tint (1: none)
    COLOR_0 A     sway weight, on the consumer's absolute scale
    TEXCOORD_1 U  branch phase, 0..1, shared along one branch
    TEXCOORD_1 V  flutter, 0 on wood and fruit; authored as 1 - v, since
                  Blender's exporter writes 1 - v, so the accessor holds it
The colour is the FLOAT_COLOR corner attribute WIND_ATTRIBUTE, written as
COLOR_0 (normalised UNSIGNED_SHORT) by asset_build's colour0 export; the
phase and flutter are the second UV map, WIND_UV. Nothing else is exported.

Cards: back-to-back single-sided faces PAIR_GAP apart, each culled from
behind, the back face's corners on the front's texels (seen mirrored, as a
thin leaf is), both carrying one custom normal bent outward from the
crown's centre at each corner (BENT: outward, face, up). Card ceilings
count both faces.

Runs inside Blender only (bpy, mathutils); numpy for the occlusion.
"""

import math
import os

import bpy
import numpy as np
from mathutils import Quaternion, Vector

import asset_build
import model_facts

SHRUB, TREE = "shrub", "tree"
WOOD = "wood"                  # an opaque cell's role when the sidecar does not list it
# Ceilings per tier, both card faces counted (CLAUDE.md, Frame, pivot and tiers)
CEILINGS = {SHRUB: (1500, 400, 60), TREE: (4000, 1200, 250, 24)}
# The screen height (px, 1080p, 75 deg vertical FOV) each tier takes over at
SWITCH_PX = {SHRUB: (None, 150, 50), TREE: (None, 150, 50, 12)}
SCREEN_K = 703.7               # px ~ SCREEN_K * height / distance
PLAN_GROWTH = 0.10             # a tier's plan bounds within LOD0's grown by this
PAIR_GAP = model_facts.PAIR_GAP
BENT = (0.6, 0.4, 0.25)        # a card's normal: outward from the crown, face, up
OCCLUSION = (0.6, 1.0)         # COLOR_0 RGB on cards, deepest to open sky
# An opt-in leaf grade, a candidate look and not the catalog's: with
# METRUM_LEAF_GRADE=bright in the environment the occlusion's floor is
# lifted (the family's texture script scales the leaf colours with it).
# Unset, OCCLUSION stands.
LEAF_GRADE = os.environ.get("METRUM_LEAF_GRADE") or None
OCCLUSION_GRADES = {"bright": (0.8, 1.0)}
if LEAF_GRADE is not None:
    if LEAF_GRADE not in OCCLUSION_GRADES:
        raise ValueError("METRUM_LEAF_GRADE is %r, not %s"
                         % (LEAF_GRADE, " or ".join(OCCLUSION_GRADES)))
    OCCLUSION = OCCLUSION_GRADES[LEAF_GRADE]
OCCLUSION_DENSITY = 3.0        # per metre of crown a sky ray crosses
SKY_RAYS = 24
WIND_ATTRIBUTE = "wind"        # FLOAT_COLOR corner attribute -> COLOR_0
WIND_UV = "wind_uv"            # second UV map -> TEXCOORD_1 (a UV map is an attribute: its own name)
UV = "UVMap"                   # first UV map -> TEXCOORD_0
OPAQUE, CUTOUT = 0, 1          # material slots
Z = Vector((0.0, 0.0, 1.0))


# ================================================================= layout
class Layout:
    """A family's two atlases (see the module docstring), and the UVs into
    them, in Blender's convention (v up from the image's bottom)."""

    def __init__(self, cutout_size, opaque_size, cells, bands, bark_tpm):
        self.cutout_size, self.opaque_size = int(cutout_size), int(opaque_size)
        self.cells = {k: (role, material, tuple(int(v) for v in rect))
                      for k, (role, material, rect) in cells.items()}
        self.bands = {k: (float(x0), float(x1)) for k, (x0, x1) in bands.items()}
        self.bark_tpm = float(bark_tpm)
        for k, (role, material, _rect) in self.cells.items():
            if material not in ("cutout", "opaque") or not (
                    role in model_facts.VEGETATION_ROLES or (role == WOOD and material == "opaque")):
                raise ValueError("cell %r: role %r, material %r" % (k, role, material))

    def size(self, material):
        return self.cutout_size if material == "cutout" else self.opaque_size

    def cell_uv(self, cell, s, t):
        """Blender UV of point (s across from the left, t up from the
        bottom, both 0..1) of *cell*."""
        _role, material, (x, y, w, h) = self.cells[cell]
        n = self.size(material)
        return ((x + s * w) / n, 1.0 - (y + (1.0 - t) * h) / n)

    def band_uv(self, band, a, arc):
        """Blender UV of the bark band *band* at a turn *a* (0..1) round the
        stem and *arc* metres up it from the ground (V tiles)."""
        x0, x1 = self.bands[band]
        return ((x0 + a * (x1 - x0)) / self.opaque_size, arc * self.bark_tpm / self.opaque_size)

    def stated_cells(self):
        """The cells as the sidecar's build statement wants them (WOOD
        cells are not listed)."""
        return [{"id": k, "role": r, "material": m, "rect_px": list(rect)}
                for k, (r, m, rect) in self.cells.items() if r != WOOD]


# ================================================================== crown
class Crown:
    """An ellipsoid standing for the crown's foliage: the box of LOD0's
    cards, which every tier shares for its card normals and occlusion."""

    def __init__(self, centre, radii):
        self.centre = Vector(centre)
        self.radii = Vector([max(r, 0.05) for r in radii])

    @classmethod
    def of_points(cls, pts):
        a = np.array([tuple(p) for p in pts])
        lo, hi = a.min(axis=0), a.max(axis=0)
        return cls((lo + hi) / 2.0, (hi - lo) / 2.0)

    def outward(self, p):
        d = Vector(p) - self.centre
        d = Vector((d.x / self.radii.x, d.y / self.radii.y, d.z / self.radii.z))
        if d.length < 1e-6:
            return Vector((1.0, 0.0, 0.0))
        return d.normalized()

    def occlusion(self, pts):
        """COLOR_0 grey per point: OCCLUSION mapped from the mean
        transmittance, exp(-OCCLUSION_DENSITY * length), of SKY_RAYS
        cosine-weighted sky directions through the ellipsoid."""
        p = (np.array([tuple(q) for q in pts]) - np.array(self.centre)) / np.array(self.radii)
        k = np.arange(SKY_RAYS) + 0.5
        z = np.sqrt(k / SKY_RAYS)
        r = np.sqrt(1.0 - z * z)
        th = k * math.pi * (3.0 - math.sqrt(5.0))
        dirs = np.stack([r * np.cos(th), r * np.sin(th), z], axis=1)
        d = dirs / np.array(self.radii)        # in the unit sphere's space, metres per unit
        out = []
        for q in p:
            a = (d * d).sum(axis=1)
            b = 2.0 * (d @ q)
            c = q @ q - 1.0
            disc = b * b - 4.0 * a * c
            root = np.sqrt(np.maximum(disc, 0.0))
            t0 = np.maximum((-b - root) / (2.0 * a), 0.0)
            t1 = np.maximum((-b + root) / (2.0 * a), 0.0)
            length = np.where(disc > 0.0, t1 - t0, 0.0)     # metres: dirs are unit
            trans = np.exp(-OCCLUSION_DENSITY * length).mean()
            out.append(OCCLUSION[0] + (OCCLUSION[1] - OCCLUSION[0]) * float(trans))
        return out


# ================================================================== plant
def _frame(t, prev=None):
    """(N, B) perpendicular to unit tangent *t*, transported from *prev*."""
    if prev is None:
        ref = Vector((1.0, 0.0, 0.0)) if abs(t.x) < 0.9 else Vector((0.0, 1.0, 0.0))
        n = (ref - t * ref.dot(t)).normalized()
    else:
        n = (prev - t * prev.dot(t))
        if n.length < 1e-9:
            return _frame(t)
        n.normalize()
    return n, t.cross(n)


class Plant:
    """One tier's faces. Wood and fruit solids go on the opaque slot,
    cards on the cutout slot; finish() makes the object."""

    def __init__(self, layout):
        self.L = layout
        self.co = []
        self.faces = []          # dicts: v, uv, wind, colour (rgba or None), normal, mat
        self.cards = []          # deferred card records (finish() fills normals, occlusion)
        self.solids = []         # face index ranges of closed solids, for the winding check

    # ----------------------------------------------------------- vertices
    def _vert(self, p, cache):
        key = tuple(round(c, 6) for c in p)
        if cache is not None and key in cache:
            return cache[key]
        self.co.append(Vector(p))
        if cache is not None:
            cache[key] = len(self.co) - 1
        return len(self.co) - 1

    def face(self, pts, uv, wind, colour, normal, mat, cache=None):
        """A face from *pts*: per-corner Blender *uv*, *wind* (phase,
        flutter), *colour* (RGBA) and *normal*; *cache* shares vertices
        by position within one solid."""
        self.faces.append({"v": [self._vert(p, cache) for p in pts], "uv": list(uv),
                           "wind": list(wind), "colour": list(colour), "normal": list(normal),
                           "mat": mat})
        return len(self.faces) - 1

    # --------------------------------------------------------------- wood
    def tube(self, points, radii, sides, band, phase, sway, tint=None, cap="cap"):
        """A closed tapered tube along *points* (build frame), *radii* per
        point, *sides* round. Its foot is cut by the ground where the first
        point lies on it (z = 0), otherwise square to the tube. U runs once
        round on bark band *band*, V up the arc from the ground. *sway*:
        the sway weight per point, or a function of the arc fraction 0..1.
        *tint*: COLOR_0 RGB per point (a number or a function of the point),
        1 for none. *cap*: the cell both end caps sample. Returns the face
        range."""
        pts = [Vector(p) for p in points]
        if len(pts) < 2 or len(radii) != len(pts):
            raise ValueError("a tube needs two or more points and a radius each")
        arcs = [0.0]
        for a, b in zip(pts, pts[1:]):
            arcs.append(arcs[-1] + (b - a).length)
        total = arcs[-1]
        if callable(sway):
            sw = [float(sway(s / total)) for s in arcs]
        else:
            sw = [float(s) for s in sway]
        tg = []
        for k in range(len(pts)):
            a, b = pts[max(k - 1, 0)], pts[min(k + 1, len(pts) - 1)]
            tg.append((b - a).normalized())
        frames, prev = [], None
        for t in tg:
            n, bn = _frame(t, prev)
            frames.append((n, bn))
            prev = n
        ang = [2.0 * math.pi * j / sides for j in range(sides)]
        rings, radial = [], []
        for k, (p, r) in enumerate(zip(pts, radii)):
            n, bn = frames[k]
            ring, rad = [], []
            for a in ang:
                d = n * math.cos(a) + bn * math.sin(a)
                q = p + d * r
                if k == 0 and abs(p.z) < 1e-9:
                    q = q - tg[0] * (q.z / tg[0].z)           # cut by the ground
                ring.append(q)
                rad.append(d)
            rings.append(ring)
            radial.append(rad)

        def tint_of(p):
            if tint is None:
                return 1.0
            return float(tint(p)) if callable(tint) else float(tint)
        cache = {}
        first = len(self.faces)
        flut = 1.0                                   # Blender v = 1 - flutter (0)
        for k in range(len(pts) - 1):
            for j in range(sides):
                j1 = (j + 1) % sides
                quad = [rings[k][j], rings[k][j1], rings[k + 1][j1], rings[k + 1][j]]
                us = [j / sides, (j + 1) / sides, (j + 1) / sides, j / sides]
                ks = [k, k, k + 1, k + 1]
                uvs = [self.L.band_uv(band, u, arcs[kk]) for u, kk in zip(us, ks)]
                cols = [(tint_of(q),) * 3 + (sw[kk],) for q, kk in zip(quad, ks)]
                nrm = [radial[kk][jj] for kk, jj in zip(ks, (j, j1, j1, j))]
                self.face(quad, uvs, [(phase, flut)] * 4, cols, nrm, OPAQUE, cache)
        for k, order in ((0, list(reversed(range(sides)))), (len(pts) - 1, list(range(sides)))):
            ring = [rings[k][j] for j in order]
            nrm = -tg[0] if k == 0 else tg[-1]
            if k == 0 and abs(pts[0].z) < 1e-9:
                nrm = Vector((0.0, 0.0, -1.0))
            uvs = [self.L.cell_uv(cap, 0.5 + 0.45 * math.cos(ang[j]), 0.5 + 0.45 * math.sin(ang[j]))
                   for j in order]
            cols = [(tint_of(q),) * 3 + (sw[k],) for q in ring]
            self.face(ring, uvs, [(phase, flut)] * sides, cols, [nrm] * sides, OPAQUE, cache)
        self.solids.append((first, len(self.faces)))
        return first, len(self.faces)

    def sphere(self, centre, radius, cell, phase, sway, segments=6, rings=4, tint=1.0,
               squash=1.0):
        """A closed low sphere (a tree's fruit on LOD0), *segments* round and
        *rings* from pole to pole, mapped onto opaque *cell* by longitude
        and latitude; *squash* scales it in z. Returns the face range."""
        c = Vector(centre)
        cache, first = {}, len(self.faces)
        lat = [math.pi * (i / rings) - math.pi / 2.0 for i in range(rings + 1)]
        lon = [2.0 * math.pi * j / segments for j in range(segments)]

        def pt(i, j):
            d = Vector((math.cos(lat[i]) * math.cos(lon[j % segments]),
                        math.cos(lat[i]) * math.sin(lon[j % segments]), math.sin(lat[i])))
            return c + Vector((d.x * radius, d.y * radius, d.z * radius * squash)), d

        def uv(i, j):
            return self.L.cell_uv(cell, j / segments, i / rings)
        col = (tint, tint, tint, sway)
        for i in range(rings):
            for j in range(segments):
                corners = [(i, j), (i, j + 1), (i + 1, j + 1), (i + 1, j)]
                if i == 0:
                    corners = [(i, j), (i + 1, j + 1), (i + 1, j)]
                elif i == rings - 1:
                    corners = [(i, j), (i, j + 1), (i + 1, j)]
                pts = [pt(a, b) for a, b in corners]
                self.face([p for p, _d in pts], [uv(a, b) for a, b in corners],
                          [(phase, 1.0)] * len(pts), [col] * len(pts), [d for _p, d in pts],
                          OPAQUE, cache)
        self.solids.append((first, len(self.faces)))
        return first, len(self.faces)

    # -------------------------------------------------------------- cards
    def card(self, base, up, facing, width, height, cell, phase, sway, flutter=(0.1, 1.0),
             anchor=0.5):
        """A back-to-back card pair on *cell*: its bottom edge through
        *base* (at *anchor* of its width), *height* along *up*, its face
        turned toward *facing* (made square to *up*). *sway* and *flutter*:
        (bottom, top) values. Normals and occlusion are finish()'s."""
        u = Vector(up).normalized()
        f = Vector(facing)
        f = f - u * f.dot(u)
        if f.length < 1e-6:
            f = Vector((1.0, 0.0, 0.0)) if abs(u.x) < 0.9 else Vector((0.0, 1.0, 0.0))
            f = f - u * f.dot(u)
        f.normalize()
        r = u.cross(f)
        b = Vector(base)
        bl = b - r * (width * anchor)
        br = b + r * (width * (1.0 - anchor))
        self.cards.append({"corners": [bl, br, br + u * height, bl + u * height], "face": f,
                           "cell": cell, "phase": float(phase), "sway": tuple(sway),
                           "flutter": tuple(flutter)})
        return len(self.cards) - 1

    def crossed(self, base, up, facing, width, height, cell, phase, sway, flutter=(0.0, 0.0),
                count=2, anchor=0.5):
        """*count* card pairs crossing about the line through *base* along
        *up*, turned 180/count degrees apart (fruit, the far view)."""
        u = Vector(up).normalized()
        out = []
        for k in range(count):
            q = Quaternion(u, math.pi * k / count)
            out.append(self.card(base, u, q @ Vector(facing), width, height, cell, phase,
                                 sway, flutter, anchor))
        return out

    def card_points(self):
        return [c for card in self.cards for c in card["corners"]]

    # ------------------------------------------------------------- finish
    def _emit_cards(self, crown):
        occl = crown.occlusion([c for card in self.cards for c in card["corners"]])
        k = 0
        for card in self.cards:
            bl, br, tr, tl = card["corners"]
            f = card["face"]
            centre = (bl + br + tr + tl) / 4.0
            fs = f if f.dot(crown.outward(centre)) >= 0.0 else -f
            # bent outward from the crown's centre at each corner, so a large
            # card (a far-view card spanning the crown) turns with the crown
            ns = [(crown.outward(p) * BENT[0] + fs * BENT[1] + Z * BENT[2]).normalized()
                  for p in (bl, br, tr, tl)]
            s0, s1 = card["sway"]
            f0, f1 = card["flutter"]
            grey = occl[k:k + 4]
            k += 4
            uvs = [self.L.cell_uv(card["cell"], s, t) for s, t in ((0, 0), (1, 0), (1, 1), (0, 1))]
            sws = [s0, s0, s1, s1]
            fls = [f0, f0, f1, f1]
            front = [p + f * (PAIR_GAP / 2.0) for p in (bl, br, tr, tl)]
            back = [p - f * (PAIR_GAP / 2.0) for p in (bl, br, tr, tl)]
            for pts, order in ((front, (0, 1, 2, 3)), (back, (1, 0, 3, 2))):
                self.face([pts[i] for i in order], [uvs[i] for i in order],
                          [(card["phase"], 1.0 - fls[i]) for i in order],
                          [(grey[i],) * 3 + (sws[i],) for i in order], [ns[i] for i in order], CUTOUT)

    def finish(self, name, crown=None):
        """The tier as a new, unlinked object: cards emitted against
        *crown* (Crown.of_points() of these cards when None, as LOD0 does),
        the two UV maps, the wind colour and the custom normals written,
        every solid checked closed and outward."""
        if crown is None:
            crown = Crown.of_points(self.card_points()) if self.cards else Crown((0, 0, 1), (1, 1, 1))
        self.crown = crown
        self._emit_cards(crown)
        self._check_solids()
        me = bpy.data.meshes.new(name + "_mesh")
        me.from_pydata([tuple(c) for c in self.co], [], [f["v"] for f in self.faces])
        me.update()
        if len(me.polygons) != len(self.faces):
            raise ValueError("%s: %d faces given, %d made" % (name, len(self.faces), len(me.polygons)))
        uv0 = me.uv_layers.new(name=UV)
        uv1 = me.uv_layers.new(name=WIND_UV)
        col = me.color_attributes.new(WIND_ATTRIBUTE, 'FLOAT_COLOR', 'CORNER')
        if col.name != WIND_ATTRIBUTE:
            raise ValueError("%s: the wind attribute was named %r" % (name, col.name))
        uvs, winds, cols, nrms, mats = [], [], [], [], []
        for f in self.faces:
            uvs += [c for p in f["uv"] for c in p]
            winds += [c for p in f["wind"] for c in p]
            cols += [c for p in f["colour"] for c in p]
            nrms += [tuple(Vector(n).normalized()) for n in f["normal"]]
            mats.append(f["mat"])
        uv0.data.foreach_set("uv", uvs)
        uv1.data.foreach_set("uv", winds)
        col.data.foreach_set("color", cols)
        me.uv_layers.active = uv0
        me.color_attributes.active_color = col
        me.color_attributes.render_color_index = me.color_attributes.active_color_index
        me.polygons.foreach_set("material_index", mats)
        me.polygons.foreach_set("use_smooth", [True] * len(mats))
        me.normals_split_custom_set(nrms)
        me.update()
        return bpy.data.objects.new(name, me)

    def _check_solids(self):
        """Every solid closed (each edge on two of its faces) and wound
        outward (positive volume)."""
        for a, b in self.solids:
            edges, vol = {}, 0.0
            for f in self.faces[a:b]:
                v = f["v"]
                for i in range(len(v)):
                    e = (v[i], v[(i + 1) % len(v)])
                    edges[e] = edges.get(e, 0) + 1
                p0 = self.co[v[0]]
                for i in range(1, len(v) - 1):
                    vol += p0.dot(self.co[v[i]].cross(self.co[v[i + 1]])) / 6.0
            bad = [e for e, n in edges.items() if n != 1 or (e[1], e[0]) not in edges]
            if bad:
                raise ValueError("a solid is not closed near %s" % (tuple(self.co[bad[0][0]]),))
            if vol <= 0.0:
                raise ValueError("a solid is wound inward near %s" % (tuple(self.co[self.faces[a]["v"][0]]),))


# =========================================================== the asset
class PlantAsset(asset_build.Asset):
    """asset_build.Asset for a plant: two materials (opaque; the cutout at
    *cutoff*, with its own normal map), the wind colour exported as
    COLOR_0, the pivot authored at the stem base (the origin), every tier
    within LOD0's plan bounds grown PLAN_GROWTH, three tiers for a shrub
    and four for a tree, no night lighting, and the sidecar's vegetation
    block stated from *layout*, *keeps* (per tier) and *switch_px*.

    crown is LOD0's Crown once build_all() has built LOD0: build_lod()
    passes it to Plant.finish() for every later tier."""

    def __init__(self, name, here, kind, variants, default_variant, layout, keeps,
                 cutoff=asset_build.CUTOFF, switch_px=None):
        if kind not in CEILINGS:
            raise ValueError("kind is %s, not %r" % (" or ".join(CEILINGS), kind))
        levels = tuple(range(len(CEILINGS[kind])))
        super().__init__(name, here, variants, default_variant, levels=levels, night_lit=False,
                         pivot=(0.0, 0.0, 0.0), cutout=cutoff, colour0=WIND_ATTRIBUTE,
                         plan_growth=PLAN_GROWTH)
        self.kind, self.layout = kind, layout
        self.keeps = tuple(keeps)
        self.switch_px = tuple(switch_px or SWITCH_PX[kind])
        if len(self.keeps) != len(levels) or len(self.switch_px) != len(levels):
            raise ValueError("a %s states keeps and switch_px for %d tiers" % (kind, len(levels)))
        self.crown = None

    # ------------------------------------------------------------ tiers
    def build_all(self, check, build_lod):
        """asset_build's build_all(), with LOD0's crown kept for the later
        tiers and every tier checked against its ceiling."""
        self.crown = None

        def lod(level):
            obj = build_lod(level)
            if level == 0:
                self.crown = self._crown_of(obj)
            return obj
        stats = super().build_all(check, lod)
        for level, ceiling in zip(self.levels, CEILINGS[self.kind]):
            if stats["LOD%d" % level] > ceiling:
                raise ValueError("LOD%d has %d triangles, over the %s ceiling %d"
                                 % (level, stats["LOD%d" % level], self.kind, ceiling))
        return stats

    def _crown_of(self, obj):
        me = obj.data
        pts = [me.vertices[i].co.copy() for p in me.polygons if p.material_index == CUTOUT
               for i in p.vertices]
        return Crown.of_points(pts) if pts else Crown((0, 0, 1), (1, 1, 1))

    # --------------------------------------------------------- material
    def material(self, variant=None, wind=False):
        """asset_build's two materials; for previews only, *wind* multiplies
        both albedos by COLOR_0's RGB (occlusion on cards, tint on wood) as
        the consumer does. The export rebuilds the plain ones first."""
        mat = super().material(variant)
        if wind:
            for m in (mat, bpy.data.materials[self.name + "_cutout"]):
                nt = m.node_tree
                bsdf = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
                albedo = bsdf.inputs["Base Color"].links[0].from_socket
                attr = nt.nodes.new("ShaderNodeAttribute")
                attr.attribute_type = 'GEOMETRY'
                attr.attribute_name = WIND_ATTRIBUTE
                attr.location = (-380, 420)
                mix = nt.nodes.new("ShaderNodeMix")
                mix.data_type = 'RGBA'
                mix.blend_type = 'MULTIPLY'
                mix.location = (60, 300)
                mix.inputs["Factor"].default_value = 1.0
                nt.links.new(albedo, mix.inputs["A"])
                nt.links.new(attr.outputs["Color"], mix.inputs["B"])
                nt.links.new(mix.outputs["Result"], bsdf.inputs["Base Color"])
        return mat

    def export_all(self):
        self.material()
        return super().export_all()

    def render_preview(self):
        """preview.png as asset_build renders it, COLOR_0 multiplied in."""
        self.preview_studio()
        self.show_only(0)
        self.material(self.default_variant, wind=True)
        path = os.path.join(self.here, "preview.png")
        bpy.context.scene.render.filepath = path
        bpy.ops.render.render(write_still=True)
        self.material()
        return path

    # ------------------------------------------------------------ facts
    def facts(self):
        """The build statement model_facts.compose() completes: no storeys,
        dwellings or doors, the footprint measured (the stems' hull at the
        ground), and the vegetation block's kind, cells and tiers."""
        return {"hero": False, "dwellings": 0, "storeys": [], "doors": [], "footprint": None,
                "vegetation": {"kind": self.kind, "cells": self.layout.stated_cells(),
                               "tiers": [{"keeps": k, "switch_px": s}
                                         for k, s in zip(self.keeps, self.switch_px)]}}

    def write_facts(self, facts=None):
        return super().write_facts(facts or self.facts)

    def main(self, build_all, facts=None):
        return super().main(build_all, facts or self.facts)


# ======================================================== shape helpers
def smoothstep(e0, e1, x):
    t = min(max((x - e0) / (e1 - e0), 0.0), 1.0)
    return t * t * (3.0 - 2.0 * t)


def resample(points, n):
    """*n* + 1 points evenly along the polyline *points* (a lower tier's
    stem from LOD0's path)."""
    pts = [Vector(p) for p in points]
    arcs = [0.0]
    for a, b in zip(pts, pts[1:]):
        arcs.append(arcs[-1] + (b - a).length)
    out = []
    for k in range(n + 1):
        s = arcs[-1] * k / n
        i = max(j for j in range(len(arcs)) if arcs[j] <= s + 1e-12)
        if i >= len(pts) - 1:
            out.append(pts[-1].copy())
            continue
        t = (s - arcs[i]) / max(arcs[i + 1] - arcs[i], 1e-12)
        out.append(pts[i].lerp(pts[i + 1], t))
    return out


def switch_distance(height, px):
    """The distance (m) at which a plant *height* m tall spans *px* pixels."""
    return SCREEN_K * height / px
