# SPDX-License-Identifier: GPL-3.0-or-later

"""A parked copy of a vehicle: the static asset <name>_pysakoity in
buildings/industrial/ (CLAUDE.md, Off-road machines, Parked copies), made from
the vehicle's exported tiers and textures so the shape is built once.

An asset's build.py names its variant and its units, nothing else:

    import parked_copy as PC
    COPY = PC.Copy(HERE, "red_paint", [PC.Unit("vehicles/tractor/x"),
                                       PC.Unit("vehicles/harvester_wagon/y")])
    if __name__ == "__main__":
        COPY.main()

and is run twice, from any folder, whenever a vehicle has changed:

    python3 build.py export                       # the albedo, ORM and normal map
    blender --background --python build.py        # the tiers, preview and sidecar
    blender --background --python build.py -- facts     # the sidecar alone

The two steps work out the same layout from the same files. The export leaves
a digest of them in the albedo (a PNG text chunk), and the Blender build
refuses textures made from other files.

What it does to a vehicle:

- Geometry. Each tier is read from the accessors, welded by position, its
  corner normals kept. Unit.tiers says which of the vehicle's tiers each of
  the copy's tiers takes: a building's ceilings are higher than a vehicle's
  and its tiers are switched nearer. A follower's eye is set on its leader's
  tow (vehicle_ids.COUPLING). Unit.ground sets vertices up to that height on
  the ground: a bucket carried just clear of it. Unit.without leaves parts
  out: a forwarder's load. A vehicle may be named twice in a row, with other
  parts left out and other tiers: the load from a plainer tier than the
  machine under it. The two stand as the vehicle has them.
- Ids. COLOR_0 is read for the paint and then dropped: wheels, lamps, glass
  and moving parts become one plain mesh in one material.
- Textures. Only the texels the faces sample are kept. Triangles whose texels
  touch form an island; the islands of all units are packed into one 1024
  sheet at their own density, with the widest gutter that fits, and every
  other texel takes its nearest island's edge, in every map. Where they do not
  fit, islands denser than a cap are averaged down, the cap as high as fits
  and never under MIN_DENSITY.
- Paint. preview_paint, read from the vehicle's build.py, is multiplied in
  linear light onto the texels painted faces use. An island that painted and
  unpainted faces both sample is laid twice, once painted and once not.

numpy only at import and in the Blender step; scipy and Pillow in the export.
"""

import ast
import hashlib
import math
import os
import struct
import sys

import numpy as np

import vehicle_ids as vi

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SIZE = 1024
GUTTERS = (16, 12, 8)            # between islands, texels, widest first
CAPS = (112, 104, 96, 88, 80, 72, 64, 56, 50)      # texels per metre, where a cap is needed
MIN_DENSITY = CAPS[-1]
CEILINGS = (12000, 4000, 1500, 500)                # an ordinary building's
MAPS = ("albedo", "orm", "normal")
FLAT = (128, 128, 255)
DIGEST = "parked_copy"           # the albedo's text chunk
UNIT_GAP = 0.005                 # units keep at least this apart
FOOT_BIN, FOOT_STEPS, FOOT_AREA = 0.05, 12, 0.03   # the footprint's outline


class Unit:
    """One vehicle: its folder from the repository root, the vehicle tier
    each of the copy's tiers takes, and the height up to which vertices are
    set on the ground (0: none). *without* names parts (COLOR_0's R) the
    copy leaves out: (9,) parks a forwarder without its load."""

    def __init__(self, folder, tiers=(0, 1, 2, 3), ground=0.0, without=()):
        self.folder, self.tiers, self.ground = folder, tuple(tiers), ground
        self.without = tuple(sorted(int(p) for p in without))
        self.name = os.path.basename(folder)
        self.body_class = os.path.basename(os.path.dirname(folder))
        if self.body_class not in vi.CLASSES or len(self.tiers) != 4:
            raise ValueError("%s: a vehicle's folder and four tiers are wanted" % folder)
        self.path = os.path.join(ROOT, folder)

    def file(self, what):
        return os.path.join(self.path, "export", "%s_%s" % (self.name, what))

    def files(self):
        """The files the copy is made from; the normal map only if there is one."""
        out = [self.file("lod%d.glb" % t) for t in sorted(set(self.tiers))]
        out += [self.file("albedo_plain.png"), self.file("orm.png")]
        return out + [p for p in (self.file("normal.png"),) if os.path.isfile(p)]

    def paint(self):
        """The vehicle's preview_paint, linear RGB, as its build.py states it."""
        path = os.path.join(self.path, "build.py")
        with open(path, encoding="utf-8") as fh:
            tree = ast.parse(fh.read())
        found = [k.value for n in ast.walk(tree) if isinstance(n, ast.Call)
                 for k in n.keywords if k.arg == "preview_paint"]
        try:
            (value,) = found
            r, g, b = ast.literal_eval(value)
        except ValueError:
            raise ValueError("%s: one preview_paint=(r, g, b) of plain numbers is wanted" % path)
        return (float(r), float(g), float(b))


# ==================================================================== texels
def covered(tri):
    """(xs, ys, centre) of the texels triangle *tri* (3, 2, in texels)
    touches; *centre* marks those whose centre lies inside it."""
    eps = 1e-3
    lo, hi = tri.min(axis=0), tri.max(axis=0)
    x0, y0 = (int(math.floor(c + eps)) for c in lo)
    x1, y1 = (max(int(math.ceil(c - eps)), a + 1) for c, a in zip(hi, (x0, y0)))
    xs, ys = np.meshgrid(np.arange(x0, x1), np.arange(y0, y1))
    xs, ys = xs.ravel(), ys.ravel()
    a, b, c = tri
    area = (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
    touch, centre = np.ones(len(xs), bool), np.ones(len(xs), bool)
    for p, q in ((a, b), (b, c), (c, a)):
        e = q - p
        ln = math.hypot(*e)
        if ln < 1e-9:
            continue
        dist = (e[0] * (ys + 0.5 - p[1]) - e[1] * (xs + 0.5 - p[0])) / ln
        reach = 0.5 * (abs(e[0]) + abs(e[1])) / ln
        if abs(area) < 1e-6:                       # a line, seen from both sides
            touch &= np.abs(dist) <= reach
            centre[:] = False
        else:
            dist = dist if area > 0 else -dist
            touch &= dist > eps - reach
            centre &= dist > eps
    if not touch.any():
        touch[0] = True
    return xs[touch], ys[touch], centre[touch] & (abs(area) >= 1e-6)


class Island:
    """Texels of one unit's sheet that travel together. rect: (x, y, w, h) in
    that sheet, rows from the top, one texel wider than what is sampled;
    mask, painted, plain: over rect, the texels touched and those whose
    centre lies in a painted or an unpainted face; paint: 1, 0, or None for
    both in one island, side by side; density: texels per metre."""

    def __init__(self, unit, paint, tris, cover, density):
        xs = np.concatenate([cover[t][0] for t in tris])
        ys = np.concatenate([cover[t][1] for t in tris])
        x0, y0 = max(0, int(xs.min()) - 1), max(0, int(ys.min()) - 1)
        x1, y1 = min(SIZE, int(xs.max()) + 2), min(SIZE, int(ys.max()) + 2)
        self.unit, self.paint, self.tris, self.density = unit, paint, tris, density
        self.rect = (x0, y0, x1 - x0, y1 - y0)
        self.mask, self.painted, self.plain = (np.zeros((y1 - y0, x1 - x0), bool)
                                               for _ in range(3))
        self.x0, self.y0, self.at = x0, y0, None

    def draw(self, cover, paints):
        for t in self.tris:
            xs, ys, centre = cover[t]
            xs, ys = xs - self.x0, ys - self.y0
            self.mask[ys, xs] = True
            (self.painted if paints[t] else self.plain)[ys[centre], xs[centre]] = True

    def conflict(self, cover, paints):
        """Texels painted and unpainted faces both need: centres in both, and
        faces too thin to hold a centre that lie on the other kind."""
        n = int((self.painted & self.plain).sum())
        for t in self.tris:
            xs, ys, centre = cover[t]
            if not centre.any():
                other = self.plain if paints[t] else self.painted
                n += int(other[ys - self.y0, xs - self.x0].all())
        return n


def islands(unit_index, tiers):
    """The islands of one unit, and the index of each used tier's triangles'
    island, [per tier: array]. *tiers*: vi.tier() dicts, the finest first."""
    uvs, paints, area3, first = [], [], [], [0]
    for t in tiers:
        T, uv, P = t["triangles"], t["uv"], t["positions"]
        if uv.min() < -1e-6 or uv.max() > 1.0 + 1e-6:
            raise ValueError("a face samples past its sheet: a wrapping strip cannot be packed")
        _part, _surface, paint, _off = vi.decode(t["color"])
        uvs.append(uv[T] * SIZE)
        paints.append(paint[T[:, 0]])
        area3.append(np.linalg.norm(np.cross(P[T[:, 1]] - P[T[:, 0]],
                                             P[T[:, 2]] - P[T[:, 0]]), axis=1) / 2)
        first.append(first[-1] + len(T))
    uvs, paints, area3 = (np.concatenate(a) for a in (uvs, paints, area3))
    cover = [covered(tri) for tri in uvs]

    root = list(range(len(uvs)))

    def find(i):
        while root[i] != i:
            root[i] = root[root[i]]
            i = root[i]
        return i

    owner = np.full((SIZE + 1, SIZE + 1), -1)
    for i, (xs, ys, _c) in enumerate(cover):
        met = {find(j) for j in np.unique(owner[ys, xs]) if j >= 0} | {i}
        low = min(met)
        for j in met:
            root[j] = low
        owner[ys, xs] = low
    groups = {}
    for i in range(len(uvs)):
        groups.setdefault(find(i), []).append(i)

    e1, e2 = uvs[:, 1] - uvs[:, 0], uvs[:, 2] - uvs[:, 0]
    area2 = np.abs(e1[:, 0] * e2[:, 1] - e1[:, 1] * e2[:, 0]) / 2
    out, of, shared = [], np.zeros(len(uvs), int), 0

    def add(tris, paint):
        near = [t for t in tris if t < first[1]] or tris          # as the finest tier shows it
        island = Island(unit_index, paint, tris, cover,
                        math.sqrt(area2[near].sum() / area3[near].sum()))
        island.draw(cover, paints)
        return island

    for key in sorted(groups):
        tris = groups[key]
        kinds = sorted({int(paints[t]) for t in tris})
        made = [add(tris, kinds[0] if len(kinds) == 1 else None)]
        n = made[0].conflict(cover, paints) if len(kinds) == 2 else 0
        if n:
            shared += n
            made = [add([t for t in tris if paints[t] == k], k) for k in kinds]
        for island in made:
            of[island.tris] = len(out)
            out.append(island)
    return out, [of[a:b] for a, b in zip(first, first[1:])], shared


# =================================================================== packing
def pack(sizes, side):
    """Places (x, y) for *sizes* [(w, h), ...] in a *side* square by maximal
    free rectangles, best short side first; None where they do not fit."""
    orders = (lambda s: (-max(s), -min(s)), lambda s: (-s[1], -s[0]),
              lambda s: (-s[0], -s[1]), lambda s: (-s[0] * s[1], -s[0]))
    for order in orders:
        free, at = [(0, 0, side, side)], {}
        for i in sorted(range(len(sizes)), key=lambda i: (order(sizes[i]), i)):
            w, h = sizes[i]
            fits = [(min(fw - w, fh - h), max(fw - w, fh - h), y, x)
                    for x, y, fw, fh in free if fw >= w and fh >= h]
            if not fits:
                break
            _s, _l, y, x = min(fits)
            at[i] = (x, y)
            cut = set()
            for fx, fy, fw, fh in free:
                if x >= fx + fw or x + w <= fx or y >= fy + fh or y + h <= fy:
                    cut.add((fx, fy, fw, fh))
                    continue
                if x > fx:
                    cut.add((fx, fy, x - fx, fh))
                if x + w < fx + fw:
                    cut.add((x + w, fy, fx + fw - x - w, fh))
                if y > fy:
                    cut.add((fx, fy, fw, y - fy))
                if y + h < fy + fh:
                    cut.add((fx, y + h, fw, fy + fh - y - h))
            box = np.array(sorted(cut)).reshape(-1, 4)          # drop those inside another
            lo, hi = box[:, :2], box[:, :2] + box[:, 2:]
            inside = ((lo[:, None] >= lo) & (hi[:, None] <= hi)).all(axis=2)
            free = [tuple(r) for r in box[inside.sum(axis=1) == 1].tolist()]
        else:
            return [at[i] for i in range(len(sizes))]
    return None


def lay_out(found):
    """Give every island its rectangle in the copy's sheet, .at (x, y, w, h):
    (gutter, cap), cap None when every island keeps its density."""
    for gutter, cap in [(g, None) for g in GUTTERS] + [(GUTTERS[-1], c) for c in CAPS]:
        sizes = []
        for i in found:
            s = 1.0 if cap is None else min(1.0, cap / i.density)
            sizes.append(tuple(max(1, int(math.ceil(c * s - 1e-9))) for c in i.rect[2:]))
        places = pack([(w + gutter, h + gutter) for w, h in sizes], SIZE)
        if places:
            for i, (x, y), (w, h) in zip(found, places, sizes):
                i.at = (x + gutter // 2, y + gutter // 2, w, h)
            return gutter, cap
    raise ValueError("the units' pictures do not fit one %d sheet at %d texels per metre: "
                     "the copy needs two materials" % (SIZE, MIN_DENSITY))


# ================================================================== the copy
class Copy:
    def __init__(self, here, variant, units):
        self.here, self.variant, self.units = here, variant, list(units)
        self.name = os.path.basename(os.path.abspath(here))
        self.offsets = [np.zeros(3)]
        for lead, unit in zip(self.units, self.units[1:]):
            if unit.folder == lead.folder:     # the same vehicle again: other parts of it
                self.offsets.append(self.offsets[-1])
                continue
            tow = vi.COUPLING.get(lead.body_class, {}).get("tow")
            eye = vi.COUPLING.get(unit.body_class, {}).get("eye")
            if tow is None or eye is None:
                raise ValueError("%s does not couple to %s" % (unit.name, lead.name))
            self.offsets.append(self.offsets[-1] + np.subtract(tow, eye))
        self._plan = None
        self._read = {}

    def file(self, what):
        return os.path.join(self.here, "export", "%s_%s" % (self.name, what))

    def tier(self, unit, tier):
        key = (unit.folder, tier, unit.without)
        if key not in self._read:
            t = vi.tier(unit.file("lod%d.glb" % tier))
            if unit.without:
                part = vi.decode(t["color"])[0][t["triangles"][:, 0]]
                t = dict(t, triangles=t["triangles"][~np.isin(part, unit.without)])
            self._read[key] = t
        return self._read[key]

    # ------------------------------------------------------------- the layout
    def plan(self):
        """The islands, each unit's triangle-to-island index per vehicle
        tier, and what the layout came to."""
        if self._plan is None:
            found, index, shared = [], [], 0
            for u, unit in enumerate(self.units):
                used = sorted(set(unit.tiers))
                made, of, n = islands(u, [self.tier(unit, t) for t in used])
                index.append({t: o + len(found) for t, o in zip(used, of)})
                found += made
                shared += n
            gutter, cap = lay_out(found)
            self._plan = {"islands": found, "index": index, "shared": shared,
                          "gutter": gutter, "cap": cap}
        return self._plan

    def digest(self):
        """What the textures were made from: the files, paints and layout."""
        h = hashlib.sha256()
        for unit in self.units:
            for path in unit.files():
                with open(path, "rb") as fh:
                    h.update(hashlib.sha256(fh.read()).digest())
            h.update(repr(unit.paint()).encode())
            if unit.without:
                h.update(repr(unit.without).encode())
        for i in self.plan()["islands"]:
            h.update(repr((i.unit, i.paint, i.rect, i.at)).encode())
        return h.hexdigest()

    def uv(self, u, tier):
        """The copy's UVs of a unit's tier, one per corner, glTF's (V down)."""
        t, plan = self.tier(self.units[u], tier), self.plan()
        rect = np.array([i.rect for i in plan["islands"]], float)
        at = np.array([i.at for i in plan["islands"]], float)
        k = plan["index"][u][tier]
        px = t["uv"][t["triangles"]] * SIZE
        scale = at[k, 2:] / rect[k, 2:]
        return (at[k, None, :2] + (px - rect[k, None, :2]) * scale[:, None]) / SIZE

    def mesh(self, level):
        """(positions, corner normals, corner UVs, unit of each) per triangle
        of the copy's tier *level*, in the leader's exported frame."""
        P, N, U, W = [], [], [], []
        for u, (unit, off) in enumerate(zip(self.units, self.offsets)):
            t = self.tier(unit, unit.tiers[level])
            p = t["positions"].copy()
            p[p[:, 1] <= unit.ground, 1] = 0.0
            T = t["triangles"]
            P.append((p + off)[T])
            N.append(t["normals"][T])
            U.append(self.uv(u, unit.tiers[level]))
            W.append(np.full(len(T), u))
        return tuple(np.concatenate(a) for a in (P, N, U, W))

    def density(self):
        """Texels per metre on LOD0, before and after: the shares of its
        surface, (10, 25, 50, 75, 90 %), each surface at its own density."""
        P, _n, uv, _w = self.mesh(0)
        old = np.concatenate([self.tier(u, u.tiers[0])["uv"][self.tier(u, u.tiers[0])["triangles"]]
                              for u in self.units])

        def area(a):
            e, f = a[:, 1] - a[:, 0], a[:, 2] - a[:, 0]
            return np.linalg.norm(np.cross(e, f), axis=1) / 2 if a.shape[2] == 3 else \
                np.abs(e[:, 0] * f[:, 1] - e[:, 1] * f[:, 0]) / 2
        a3, out = area(P), []
        for a in (old, uv):
            d = np.sqrt(area(a * SIZE) / a3)
            i = np.argsort(d)
            c = np.cumsum(a3[i]) / a3.sum()
            out.append([round(float(d[i][min(np.searchsorted(c, q), len(c) - 1)]), 1)
                        for q in (0.10, 0.25, 0.50, 0.75, 0.90)])
        return out

    # ----------------------------------------------------------- the textures
    def export(self):
        """Write the albedo, ORM and normal map. System Python."""
        from PIL import Image, PngImagePlugin
        from scipy import ndimage
        import atlas

        plan = self.plan()
        sheet = {m: np.zeros((SIZE, SIZE, 3)) for m in MAPS}      # albedo in linear light
        own = np.zeros((SIZE, SIZE), bool)

        def load(path):
            im = Image.open(path)
            if im.size != (SIZE, SIZE):
                raise ValueError("%s is %s, not %d square" % (path, im.size, SIZE))
            return np.asarray(im.convert("RGB"), float)

        def shares(n, m):
            """(m, n) weights that average n texels into m."""
            edge = np.arange(m + 1) * n / m
            lo, hi = np.maximum.outer(edge[:-1], np.arange(n)), np.minimum.outer(
                edge[1:], np.arange(1, n + 1))
            return np.clip(hi - lo, 0.0, None) * m / n

        source = []
        for unit in self.units:
            flat = not os.path.isfile(unit.file("normal.png"))
            source.append({
                "albedo": atlas.srgb_to_linear(load(unit.file("albedo_plain.png"))),
                "orm": load(unit.file("orm.png")),
                "normal": np.full((SIZE, SIZE, 3), FLAT, float) if flat
                else load(unit.file("normal.png"))})
        for i in plan["islands"]:
            (x, y, w, h), (X, Y, W, H) = i.rect, i.at
            mask = ndimage.binary_dilation(i.mask, np.ones((3, 3)))
            near = ndimage.distance_transform_edt(~mask, return_distances=False,
                                                  return_indices=True)
            paint = np.full((h, w), bool(i.paint))
            if i.paint is None:
                k = ndimage.distance_transform_edt(~(i.painted | i.plain),
                                                   return_distances=False, return_indices=True)
                paint = i.painted[tuple(k)]
            wy, wx = shares(h, H), shares(w, W)
            keep = wy @ mask @ wx.T >= 0.5
            own[Y:Y + H, X:X + W] |= keep
            for m in MAPS:
                a = source[i.unit][m][y:y + h, x:x + w]
                if m == "albedo":
                    a = np.where(paint[..., None], a * self.units[i.unit].paint(), a)
                a = a[tuple(near)]
                if (W, H) != (w, h):
                    a = np.einsum("xk,ykc->yxc", wx, np.einsum("yj,jkc->ykc", wy, a))
                    if m == "normal":
                        n = a / 127.5 - 1.0
                        a = (n / np.linalg.norm(n, axis=-1, keepdims=True) + 1.0) * 127.5
                sheet[m][Y:Y + H, X:X + W][keep] = a[keep]
        near = tuple(ndimage.distance_transform_edt(~own, return_distances=False,
                                                    return_indices=True))
        os.makedirs(os.path.join(self.here, "export"), exist_ok=True)
        for m in MAPS:
            a = sheet[m][near]
            if m == "albedo":
                a = atlas.linear_to_srgb(a)
            info = PngImagePlugin.PngInfo()
            if m == "albedo":
                info.add_text(DIGEST, self.digest())
            path = self.file("albedo_%s.png" % self.variant if m == "albedo" else m + ".png")
            Image.fromarray(np.clip(np.round(a), 0, 255).astype(np.uint8), mode="RGB").save(
                path, optimize=True, pnginfo=info)
            print(path)
        before, after = self.density()
        print("%d islands, %.1f %% of the sheet, gutter %d, cap %s, %d texels shared by painted "
              "and unpainted faces" % (len(plan["islands"]), 100.0 * own.mean(), plan["gutter"],
                                       plan["cap"], plan["shared"]))
        print("texels per metre at 10, 25, 50, 75 and 90 %% of the surface: %s, was %s"
              % (after, before))

    def exported_digest(self):
        """The digest in the albedo's text chunk, "" where there is none."""
        with open(self.file("albedo_%s.png" % self.variant), "rb") as fh:
            data = fh.read()
        at = 8
        while at < len(data):
            n, kind = struct.unpack_from(">I4s", data, at)
            key, _nul, text = data[at + 8:at + 8 + n].partition(b"\0")
            if kind == b"tEXt" and key == DIGEST.encode():
                return text.decode()
            at += 12 + n
        return ""

    # ------------------------------------------------------------- in Blender
    def problems(self):
        out = []
        if not os.path.isfile(self.file("albedo_%s.png" % self.variant)):
            return ["no albedo in export/: run python3 build.py export first"]
        if self.exported_digest() != self.digest():
            out.append("the textures were made from other files: run python3 build.py export")
        for level, most in enumerate(CEILINGS):
            n = sum(len(self.tier(u, u.tiers[level])["triangles"]) for u in self.units)
            if n > most:
                out.append("LOD%d has %d triangles, over %d" % (level, n, most))
        return out

    def build_lod(self, level):
        import bpy
        from mathutils.bvhtree import BVHTree

        P, N, uv, which = self.mesh(level)
        P = np.stack([P[..., 0], -P[..., 2], P[..., 1]], axis=-1) + 0.0     # Blender's frame
        N = np.stack([N[..., 0], -N[..., 2], N[..., 1]], axis=-1)
        verts, back = np.unique(np.round(P.reshape(-1, 3), 6), axis=0, return_inverse=True)
        faces = back.reshape(-1, 3)
        if any(len(set(f)) < 3 for f in faces.tolist()):
            raise ValueError("LOD%d: a face lost its area" % level)
        trees = [BVHTree.FromPolygons(verts.tolist(), faces[which == u].tolist(),
                                      epsilon=UNIT_GAP) for u in range(len(self.units))]
        for a, b, tree, other in zip(self.units, self.units[1:], trees, trees[1:]):
            if a.folder != b.folder and tree.overlap(other):
                raise ValueError("LOD%d: %s and %s meet" % (level, a.name, b.name))
        me = bpy.data.meshes.new("%s_LOD%d" % (self.name, level))
        me.from_pydata(verts.tolist(), [], faces.tolist())
        layer = me.uv_layers.new(name="UVMap")
        uv = np.stack([uv[..., 0], 1.0 - uv[..., 1]], axis=-1)
        layer.data.foreach_set("uv", uv.astype(np.float32).ravel())
        me.shade_smooth()
        me.normals_split_custom_set(N.reshape(-1, 3).tolist())
        if me.validate():
            raise ValueError("LOD%d: Blender found faces it cannot keep" % level)
        return bpy.data.objects.new(me.name, me)

    def footprint(self):
        """The machine's outline from above, in the build frame: on each side
        a line of steps that takes in every part, at most FOOT_STEPS of them,
        those merged first that add the least ground."""
        P = self.mesh(0)[0]
        a = np.stack([P[..., 0], -P[..., 2]], axis=-1)             # x and y, front at -y
        y0, y1 = a[..., 1].min(), a[..., 1].max()
        n = int(math.ceil((y1 - y0) / FOOT_BIN))
        line = np.linspace(y0, y1, n + 1)
        reach = np.full((2, n), -np.inf)
        for p, q in np.concatenate([a, np.roll(a, -1, axis=1)], axis=-1).reshape(-1, 2, 2):
            if p[1] > q[1]:
                p, q = q, p
            i = min(n - 1, max(0, int(np.searchsorted(line, p[1], "right")) - 1))
            j = max(i, min(n - 1, int(np.searchsorted(line, q[1], "left")) - 1))
            for k in range(i, j + 1):
                ends = [p[0], q[0]]
                if q[1] - p[1] > 1e-9:
                    f = np.clip((line[k:k + 2] - p[1]) / (q[1] - p[1]), 0.0, 1.0)
                    ends = p[0] + (q[0] - p[0]) * f
                reach[0, k] = max(reach[0, k], max(ends))
                reach[1, k] = max(reach[1, k], -min(ends))
        if not np.isfinite(reach).all():
            raise ValueError("the machine is in two pieces along its length")
        sides = []
        for r in reach:
            steps = [[line[k], line[k + 1], r[k]] for k in range(n)]
            while len(steps) > 1:
                cost = [abs(s[2] - t[2]) * ((s if s[2] < t[2] else t)[1]
                                            - (s if s[2] < t[2] else t)[0])
                        for s, t in zip(steps, steps[1:])]
                k = int(np.argmin(cost))
                if len(steps) <= FOOT_STEPS and cost[k] > FOOT_AREA:
                    break
                steps[k:k + 2] = [[steps[k][0], steps[k + 1][1],
                                   max(steps[k][2], steps[k + 1][2])]]
            sides.append(steps)
        ring = [(x, y) for ya, yb, x in sides[0] for y in (ya, yb)]
        ring += [(-x, y) for ya, yb, x in reversed(sides[1]) for y in (yb, ya)]
        return [(round(float(x), 4), round(float(y), 4)) for x, y in ring]

    def facts(self):
        return {"hero": False, "dwellings": 0, "footprint": self.footprint(), "storeys": [],
                "doors": [], "passages": []}

    def main(self):
        if sys.argv[1:] == ["export"]:
            return self.export()
        import asset_build
        asset_build.check_toolchain()
        A = asset_build.Asset(self.name, self.here, [self.variant], self.variant,
                              night_lit=False)
        return A.main(lambda: A.build_all(self.problems, self.build_lod), self.facts)
