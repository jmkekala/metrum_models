# SPDX-License-Identifier: GPL-3.0-or-later

"""The geometry facts sidecar, export/<asset_name>.model.json.

One JSON file beside an asset's exported tiers that states, in the frame of
those .glb files, what a consumer would otherwise have to measure or guess:
where the outer walls stand, where the doors are, how many storeys and
dwellings the shell stands for, and the hash of every file it describes.
Geometry and files only: it names no consumer concept.

Frame: metres, glTF as exported (right-handed, +Y up, +Z front, origin at the
asset's pivot). A build.py states its facts in its own build frame (Blender,
Z up, front toward -Y, before the pivot is applied) and compose() converts:
a build point (bx, by, bz) with pivot offset (px, py, pz) is
[bx - px, bz - pz, -(by - py)]; a plan point is the [x, z] of that.

A build.py declares:

    def facts():
        return {
            "hero": False,
            "dwellings": 1,
            "footprint": [(x, y), ...],          # outer wall outline, build frame
            "storeys": [(floor_z, area_m2), ...],  # occupied storeys, lowest first
            "doors": [model_facts.wall_door("front", "entrance", p0, p1, s, z,
                                            w, h, main=True)],
            "passages": [model_facts.lane_passage("lane", (x, y), (0.0, 1.0),
                                                  w, l, h)],   # optional
        }

Every door names its kind, one of DOOR_KINDS, and exactly one door, an
entrance, is main. Each door also states the walking surface at its
threshold, floor_y_m, and the storey it opens to, storey: compose() takes
the floor from its floor_of (asset_build measures it on LOD0) and derives
the storey from it (storey_of()); wall_door(..., floor=, storey=) states
either for a door the measurement cannot decide. A structure with no door (a chimney stack) lists none and
so has no main door; one with no occupied floor lists no storeys. A building
with a drivable lane through it lists it under passages; without one, it
leaves the key out, and so does the sidecar. A fence piece also states its
line (LINE_KEYS: how bays and posts join, scale and shear; a gate adds
GATE_KEYS: its opening, edges, sides and parked leaf), and an approved
cutout's texture set is listed beside the opaque one (cutout_orm, and each
variant's cutout albedo), with the cutout block (CUTOUT_KEYS) that
cutout_facts() measures from the shipped files.
asset_build.Asset.write_facts() adds everything that is
read from the build and the exported files. Triangle counts and bounds are
read from the .glb files themselves, so the sidecar describes what ships.

Pure Python, no bpy: scripts/validate_asset.py runs check() on what is on disk.

Buildings, boundary props and plinth pieces write version 4: version 1 with
floor_y_m and storey in every door. A plinth piece (props/plinth/) states one
tier, no storeys and no dwellings, and its garage's vehicle door is not main
(check()). Vehicles write version 3 with "kind": "vehicle"
(compose_vehicle(), the helpers under "vehicles" below), a wheel loader
version 5, which is version 3 with its joints, and a forklift version 6, whose
joints also slide. The versions are
one sequence for the one schema (1 buildings, 2 and 3 vehicles, 4
buildings, 5 and 6 a vehicle with joints), so a number names one document shape
whatever its kind.
dumps(), write() and check() take either kind; check() refuses any other
version. A vehicle
build.py's facts() is completed by scripts/vehicle_build.py's VehicleAsset,
which measures the wheels, lamps, glass and body from the LOD0 build.
"""

import hashlib
import json
import math
import os
import struct
import subprocess

SCHEMA = "metrum-model-facts"
VERSION = 4                      # buildings, boundary props, plinth pieces; vehicles: VEHICLE_VERSION
LICENSE = "CC-BY-4.0"
DECIMALS = 4                     # 0.1 mm; the build's own weld is 0.01 mm
DOOR_TOL = 0.05                  # a door's distance from a footprint edge, metres
KEYS = ("schema", "version", "name", "path", "source", "license", "bounds",
        "footprint", "storeys", "dwellings", "doors", "lods", "textures",
        "variants", "default_variant", "preview", "hero")
DOOR_KEYS = ("id", "kind", "position", "facing", "width_m", "height_m",
             "floor_y_m", "storey", "main")
# A build.py's door (wall_door()): the sidecar's keys but the two compose()
# fills in, and optionally "floor" (build-frame z of the walking surface)
# and "storey" (an index, or None) where the build.py states them.
BUILD_DOOR_KEYS = ("id", "kind", "position", "facing", "width_m", "height_m", "main")
BUILD_DOOR_OPTIONAL = ("floor", "storey")
# storey_of(): a door opens to the listed storey whose floor is nearest its
# own, within STOREY_TOL (three or so risers, well under half a storey);
# none within it, to no listed storey. validate_asset.py warns where a
# door's floor and its storey's differ by more than STOREY_WARN, which the
# catalog's stepped entrances (0.156 m) and balcony sills (0.08 m) stay under.
STOREY_TOL = 0.5
STOREY_WARN = 0.25
# entrance: a pedestrian door people use to enter the occupied space from the
# ground. service: a staff or back pedestrian door at ground level. vehicle:
# loading and goods doors. balcony: any door not reachable from the ground,
# upper-floor doors included. store: doors of sheds and unheated stores.
DOOR_KINDS = ("entrance", "service", "vehicle", "balcony", "store")
# Optional: present only when the build.py's facts() lists passages, and then
# right after doors. A drivable lane through the building, from one mouth.
PASSAGES_AFTER = "doors"
PASSAGE_KEYS = ("id", "position", "forward", "width_m", "length_m",
                "clear_height_m", "through")
PASSAGE_TOL = 1e-3               # a mouth's distance outside the LOD0 plan bounds
# Optional: present only when the build.py's facts() states a line, and then
# after doors (and passages). A piece laid in a line of pieces along its X
# axis, joined at vertical joint axes on its centre line (CLAUDE.md, Props,
# the chain-link fence): its role, a bay between two joint axes or the post
# that stands on one; pitch_m, the distance between a bay's joint axes (0
# for a post); joints_x, their x; joint_rule, what stands on a joint axis
# ("post": a post piece, centred on it, at every joint, corner and end; the
# bays carry none); post_diameter_m, that post's plan size; scale_x, the
# range of x scale the piece is made to take, and shear_max, the largest
# |dy/dx| of a vertical shear y += k * x it takes, about its pivot (a post:
# [1, 1] and 0).
LINE_KEYS = ("role", "pitch_m", "joints_x", "joint_rule", "post_diameter_m",
             "scale_x", "shear_max")
LINE_ROLES = ("bay", "post", "gate")
JOINT_RULES = ("post",)
LINE_TOL = 1e-3
# A gate (role "gate") is laid in the line at an opening, which it leaves
# clear; it adds one more key after LINE_KEYS, "gate" (GATE_KEYS): kind, one
# of GATE_KINDS ("cantilever_slide": a sliding leaf on carriages beside the
# opening); opening_m, the clear opening's width; edges_x, the opening's two
# edge planes, the pivot's (0) first; leaf_side, "+x" or "-x", the side of
# the pivot the leaf stands on, away from the opening; inner_side, "+z" or
# "-z", the side of the line (the yard) everything of the piece stands on,
# beyond the post's radius; state, as built ("open"); leaf_m, the leaf's
# length; leaf_top_m, its top over the ground; park_x, the stretch of the
# line from the pivot to the piece's far end, which the line must run
# straight and level along, behind the parked leaf. Its joints_x are the
# posts on either side of the opening, each centred a post's radius outside
# its edge, the pivot's first; pitch_m is the distance between them. A gate
# takes no scale or shear.
GATE_KEYS = ("kind", "opening_m", "edges_x", "leaf_side", "inner_side", "state", "leaf_m",
             "leaf_top_m", "park_x")
GATE_KINDS = ("cantilever_slide",)
GATE_STATES = ("open",)
# An approved cutout (CLAUDE.md, Texture Requirements, Cutouts) adds its
# texture set: textures.cutout_orm, and per variant a cutout albedo.
CUTOUT_ALBEDO = "_cutout_albedo_"
# ... and, after textures, the cutout block, measured by cutout_facts() from
# the shipped files, never stated by a build.py: file, the default variant's
# cutout albedo (every variant has its alpha); alpha_cutoff, LOD0's
# alphaCutoff (glTF's 0.5 where the file leaves it out); coverage, the share
# of that albedo's texels whose alpha is the cutoff or more (mip 0);
# texels_per_m, the cutout mapping's texel density along U and V on LOD0's
# cutout faces (area-weighted, as built: before any scale the piece takes);
# cell_px, the alpha's repeating cell along U and V in texels (the smallest
# shift that maps the alpha onto itself; the whole texture where none
# does), and cell_m, that cell in metres at texels_per_m.
CUTOUT_KEYS = ("file", "alpha_cutoff", "coverage", "texels_per_m", "cell_px", "cell_m")
CUTOUT_PERIOD_TOL = 1.5 / 255    # alpha difference still counted as the same cell


def schema_keys(doc):
    """KEYS in order, with passages after doors and the line after them,
    the cutout after textures and a plant's vegetation block last, when
    *doc* has them."""
    keys = list(KEYS)
    after = "doors"
    if "passages" in doc:
        keys.insert(keys.index(PASSAGES_AFTER) + 1, "passages")
        after = "passages"
    if "line" in doc:
        keys.insert(keys.index(after) + 1, "line")
    if "cutout" in doc:
        keys.insert(keys.index("textures") + 1, "cutout")
    if "vegetation" in doc:
        keys.append("vegetation")
    return tuple(keys)


def _r(x):
    """Rounded, with no negative zero."""
    return round(float(x), DECIMALS) + 0.0


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for block in iter(lambda: fh.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def sidecar_path(here, name):
    return os.path.join(here, "export", name + ".model.json")


# ------------------------------------------------------------ build frame
DERIVE = "derive"                # wall_door()'s storey: left to compose()


def wall_door(door_id, kind, p0, p1, s, z, width, height, main=False,
              floor=None, storey=DERIVE):
    """A door of *kind* (DOOR_KINDS) in the wall from plan point *p0* to *p1*,
    in the build frame. The one *main* door is the entrance a visitor uses,
    tagged by the build.py; in a row of equal units, the unit just to the +X
    side of the centre (the middle one in an odd row).

    The catalog's walls run counter-clockwise seen from above, so the outward
    normal is on the right of p0 -> p1. *s* is the door's centre along the
    wall from p0 and *z* its threshold; the position is on the outer wall
    plane whatever the reveal's depth. *width* and *height* are the leaf's
    (or the pair's) clear opening, without casing, fanlight or transom.

    *floor* and *storey* are overrides, for a door the shared code cannot
    decide: *floor* the build-frame z of the walking surface at the
    threshold (None: measured on LOD0, see compose()), *storey* the index
    of the listed storey the door opens to, or None for none (DERIVE:
    storey_of()).
    """
    dx, dy = p1[0] - p0[0], p1[1] - p0[1]
    length = math.hypot(dx, dy)
    tx, ty = dx / length, dy / length
    door = {"id": door_id, "kind": kind,
            "position": (p0[0] + tx * s, p0[1] + ty * s, z),
            "facing": (ty, -tx),
            "width_m": width, "height_m": height, "main": bool(main)}
    if floor is not None:
        door["floor"] = floor
    if storey != DERIVE:
        door["storey"] = storey
    return door


def storey_of(floor_y, floors):
    """The index of the storey in *floors* (their floor_y_m, lowest first)
    that a door whose walking surface is at *floor_y* opens to: the one
    whose floor is nearest, the lower on a tie, if within STOREY_TOL; None
    when none is, or none is listed."""
    best = None
    for i, y in enumerate(floors):
        d = abs(y - floor_y)
        if d <= STOREY_TOL + 1e-9 and (best is None or d < best[0] - 1e-9):
            best = (d, i)
    return None if best is None else best[1]


def lane_passage(passage_id, mouth, direction, width, length, clear_height,
                 through=True):
    """A drivable lane through the building, in the build frame, stated from
    one of its mouths: the one vehicles enter by, for a lane used one way.

    *mouth* is the plan point (x, y) where the lane's centre line crosses
    that mouth's outer wall plane, on the ground the pivot stands on.
    *direction* is the plan vector along the lane from the mouth into the
    building; it is normalised here. *width* is the clear width between the
    lane's walls, *length* the run from this mouth to the far one (or to the
    lane's closed end), and *clear_height* the lowest geometry over the
    lane's whole width and length, hung hoppers and beams included. *through*
    is true when the lane is open at the far end.
    """
    dx, dy = direction
    n = math.hypot(dx, dy)
    return {"id": passage_id, "position": (mouth[0], mouth[1], 0.0),
            "forward": (dx / n, dy / n), "width_m": width, "length_m": length,
            "clear_height_m": clear_height, "through": bool(through)}


def roof_clear_width(span, z_floor, z_eave, tan, headroom=1.6):
    """Width of an attic floor with at least *headroom* under a gable roof.

    *span* is the distance between the two eave walls' outer faces, *z_eave*
    the height at which the roof's underside meets those faces and *tan* its
    pitch. The underside rises from each wall face, so the usable strip ends
    where it reaches z_floor + headroom.
    """
    lost = max(0.0, (z_floor + headroom - z_eave) / tan)
    return max(0.0, span - 2.0 * lost)


# ------------------------------------------------------------- .glb files
def glb_json(path):
    with open(path, "rb") as fh:
        data = fh.read()
    magic, version, _length = struct.unpack_from("<III", data, 0)
    if magic != 0x46546C67 or version != 2:
        raise ValueError("%s is not a glTF 2 binary" % path)
    length, kind = struct.unpack_from("<II", data, 12)
    if kind != 0x4E4F534A:
        raise ValueError("%s does not start with a JSON chunk" % path)
    return json.loads(data[20:20 + length].decode("utf-8"))


def glb_stats(path):
    """Triangle count, vertex bounds and the image uris of one exported tier.

    The catalog's export applies every transform, so the POSITION accessors'
    own min and max are the bounds; a node that carries a transform is
    refused rather than misread.
    """
    js = glb_json(path)
    for node in js.get("nodes", []):
        if any(k in node for k in ("matrix", "translation", "rotation", "scale")):
            raise ValueError("%s: node %r carries a transform" % (path, node.get("name")))
    acc = js["accessors"]
    tris, lo, hi = 0, [math.inf] * 3, [-math.inf] * 3
    for mesh in js["meshes"]:
        for prim in mesh["primitives"]:
            if prim.get("mode", 4) != 4:
                raise ValueError("%s: a primitive is not a triangle list" % path)
            pos = acc[prim["attributes"]["POSITION"]]
            count = acc[prim["indices"]]["count"] if "indices" in prim else pos["count"]
            tris += count // 3
            lo = [min(a, b) for a, b in zip(lo, pos["min"])]
            hi = [max(a, b) for a, b in zip(hi, pos["max"])]
    return {"triangles": tris, "min": lo, "max": hi,
            "uris": [i.get("uri") for i in js.get("images", [])]}



# ------------------------------------------------------------------ cutout
def png_rgba(path):
    """An 8-bit RGBA PNG (non-interlaced, as atlas.save() writes) as a
    (rows, columns, 4) uint8 array, rows top-down: through Pillow where it
    is installed, otherwise zlib and numpy only, so a Blender without
    Pillow reads it too."""
    import zlib
    import numpy as np
    try:
        from PIL import Image
    except ImportError:
        Image = None
    if Image is not None:
        with Image.open(path) as im:
            if im.mode != "RGBA" or im.format != "PNG":
                raise ValueError("%s: not an 8-bit RGBA PNG" % path)
            return np.asarray(im, np.uint8).copy()
    with open(path, "rb") as fh:
        data = fh.read()
    if data[:8] != b"\x89PNG\r\n\x1a\n":
        raise ValueError("%s is not a PNG" % path)
    off, idat, head = 8, [], None
    while off < len(data):
        n, kind = struct.unpack_from(">I4s", data, off)
        body = data[off + 8:off + 8 + n]
        if kind == b"IHDR":
            head = struct.unpack(">IIBBBBB", body)
        elif kind == b"IDAT":
            idat.append(body)
        off += 12 + n
    w, h, depth, ctype, _c, _f, interlace = head
    if depth != 8 or ctype != 6 or interlace:
        raise ValueError("%s: not an 8-bit non-interlaced RGBA PNG" % path)
    raw = np.frombuffer(zlib.decompress(b"".join(idat)), np.uint8).reshape(h, 1 + 4 * w)
    out = np.zeros((h, 4 * w), np.int32)
    prev = np.zeros(4 * w, np.int32)
    for r in range(h):
        f, line = raw[r, 0], raw[r, 1:].astype(np.int32)
        if f == 0:
            cur = line
        elif f == 2:
            cur = (line + prev) & 255
        elif f in (1, 3, 4):
            cur = line.copy()
            for i in range(4 * w):
                a = cur[i - 4] if i >= 4 else 0
                if f == 1:
                    cur[i] = (cur[i] + a) & 255
                elif f == 3:
                    cur[i] = (cur[i] + ((a + prev[i]) >> 1)) & 255
                else:
                    b, c = prev[i], prev[i - 4] if i >= 4 else 0
                    pa, pb, pc = abs(b - c), abs(a - c), abs(a + b - 2 * c)
                    cur[i] = (cur[i] + (a if pa <= pb and pa <= pc else b if pb <= pc else c)) & 255
        else:
            raise ValueError("%s: unknown PNG filter %d" % (path, f))
        out[r] = cur
        prev = cur
    return out.reshape(h, w, 4).astype(np.uint8)


def _period(a, axis):
    """The smallest shift along *axis* that maps *a* onto itself within
    CUTOUT_PERIOD_TOL, among the divisors of its size; the size itself
    where none does."""
    import numpy as np
    n = a.shape[axis]
    for p in range(1, n):
        if n % p == 0 and np.abs(a - np.roll(a, p, axis=axis)).max() <= CUTOUT_PERIOD_TOL:
            return p
    return n


def cutout_facts(export_dir, name, default_variant, lod0_file, cells=False):
    """The sidecar's cutout block (CUTOUT_KEYS), measured from the default
    variant's cutout albedo and LOD0's cutout material and faces. *cells*
    is a plant's atlas of cells (CLAUDE.md, Vegetation), which has no
    repeating cell: cell_px and cell_m are then null."""
    import numpy as np
    import vehicle_ids as vi
    fn = name + CUTOUT_ALBEDO + default_variant + ".png"
    rgba = png_rgba(os.path.join(export_dir, fn))
    alpha = rgba[..., 3].astype(np.float64) / 255.0
    h, w = alpha.shape
    js, bin_ = vi.read_glb(os.path.join(export_dir, lod0_file))
    images = js.get("images", [])
    textures = js.get("textures", [])
    mats = set()
    cutoff = None
    for i, m in enumerate(js.get("materials", [])):
        t = m.get("pbrMetallicRoughness", {}).get("baseColorTexture")
        if t is not None and images[textures[t["index"]]["source"]].get("uri") == fn:
            mats.add(i)
            if m.get("alphaMode") != "MASK":
                raise ValueError("%s: %s is not sampled through an alphaMode MASK material"
                                 % (lod0_file, fn))
            cutoff = float(m.get("alphaCutoff", 0.5))
    if cutoff is None:
        raise ValueError("%s has no material on %s" % (lod0_file, fn))
    su = sv = wt = 0.0
    for mesh in js["meshes"]:
        for prim in mesh["primitives"]:
            if prim.get("material") not in mats:
                continue
            p = vi.accessor(js, bin_, prim["attributes"]["POSITION"]).astype(np.float64)
            uv = vi.accessor(js, bin_, prim["attributes"]["TEXCOORD_0"]).astype(np.float64)
            ix = vi.accessor(js, bin_, prim["indices"], False).reshape(-1, 3)
            e1, e2 = p[ix[:, 1]] - p[ix[:, 0]], p[ix[:, 2]] - p[ix[:, 0]]
            t = uv * (w, h)
            d1, d2 = t[ix[:, 1]] - t[ix[:, 0]], t[ix[:, 2]] - t[ix[:, 0]]
            det = d1[:, 0] * d2[:, 1] - d2[:, 0] * d1[:, 1]
            area = 0.5 * np.linalg.norm(np.cross(e1, e2), axis=1)
            ok = (np.abs(det) > 1e-9) & (area > 1e-12)    # the slab's edges sample one point
            e1, e2, d1, d2, det, area = e1[ok], e2[ok], d1[ok], d2[ok], det[ok], area[ok]
            # metres per texel along U and V: [e1 e2] = [dP/du dP/dv] [[du1 du2] [dv1 dv2]]
            pu = (e1 * d2[:, 1:2] - e2 * d1[:, 1:2]) / det[:, None]
            pv = (e2 * d1[:, 0:1] - e1 * d2[:, 0:1]) / det[:, None]
            su += float((area / np.linalg.norm(pu, axis=1)).sum())
            sv += float((area / np.linalg.norm(pv, axis=1)).sum())
            wt += float(area.sum())
    if wt <= 0.0:
        raise ValueError("%s: no faces map %s" % (lod0_file, fn))
    tpm = [round(su / wt, 1), round(sv / wt, 1)]
    block = {"file": fn, "alpha_cutoff": round(cutoff, 4),
             "coverage": round(float((alpha >= cutoff - 1e-6).mean()), 4),
             "texels_per_m": tpm, "cell_px": None, "cell_m": None}
    if not cells:
        cell = [_period(alpha, 1), _period(alpha, 0)]
        block["cell_px"] = cell
        block["cell_m"] = [_r(cell[0] / tpm[0]), _r(cell[1] / tpm[1])]
    return block

# ------------------------------------------------------------------ source
def repo_root(here):
    return _git(here, "rev-parse", "--show-toplevel")


def _git(cwd, *args):
    try:
        out = subprocess.run(("git",) + args, cwd=cwd, check=True,
                             capture_output=True, text=True)
    except (OSError, subprocess.CalledProcessError) as exc:
        raise RuntimeError(
            "the facts sidecar records the commit it was built from, and "
            "`git %s` failed in %s: %s" % (" ".join(args), cwd,
                                           getattr(exc, "stderr", "") or exc))
    return out.stdout.rstrip("\n")


def source(here, name, blender):
    """The commit the asset was built from, and whether the asset folder or
    scripts/ differed from it. The sidecar itself is left out of that
    question: it is this function's own output."""
    root = repo_root(here)
    rel = os.path.relpath(here, root).replace(os.sep, "/")
    own = "%s/export/%s.model.json" % (rel, name)
    status = _git(root, "status", "--porcelain", "--untracked-files=all",
                  "--", rel, "scripts")
    dirty = any(line[3:].strip('"') != own for line in status.splitlines())
    return rel, {"commit": _git(root, "rev-parse", "HEAD"), "dirty": dirty,
                 "blender": blender}


# ----------------------------------------------------------------- compose
def compose(name, here, variants, default_variant, levels, pivot, facts, blender,
            floor_of=None):
    """The sidecar's document, from the build's facts and the files on disk.

    *pivot* is the build's pivot offset (asset_build.pivot_offset of LOD0,
    before it was applied) and *facts* the build.py's facts() in the build
    frame. Raises on a fact that is missing or malformed; check() then judges
    the finished document.

    A door's floor_y_m is the walking surface at its threshold, in metres
    over the ground (y = 0), at the outer wall plane where its position is
    stated; one value, LOD0's. It is the door's own "floor" where the
    build.py states one; otherwise *floor_of*(door), called with the
    door's entry in the exported frame, which asset_build.Asset.write_facts()
    passes as a probe of the built LOD0 (asset_build.threshold_floor()):
    door_floor.T (0.02) for a door on its scripts/door_floor.py slab; 0.0
    for a door at grade with nothing under it (a recess not yet floored
    included, which measures 0.02 once its slab is built); the top of the
    step, landing, deck, sill or dock the leaf stands on for a raised door,
    as far as it reaches into the reveal (the landing in front of a door
    painted flat); a sill above grade with nothing under it, the stated
    threshold, position[1]. Without *floor_of*, position[1].

    A door's storey is the index into storeys of the storey it opens to:
    its own "storey" where the build.py states one (None for no listed
    storey), otherwise storey_of() its floor_y_m. Always None when no
    storeys are listed.
    """
    px, py, pz = pivot
    edir = os.path.join(here, "export")

    def point(p):
        return [_r(p[0] - px), _r(p[2] - pz), _r(-(p[1] - py))]

    def plan(p):
        return [_r(p[0] - px), _r(-(p[1] - py))]

    def entry(fn, key="file"):
        return {key: fn, "sha256": sha256(os.path.join(edir, fn))}

    unknown = set(facts) - {"hero", "dwellings", "footprint", "storeys", "doors",
                            "passages", "line", "vegetation"}
    if unknown:
        raise ValueError("facts() has unknown keys: %s" % sorted(unknown))
    plant = facts.get("vegetation") is not None

    if plant and facts.get("footprint") is None:
        # a plant's ground-contact outline is measured: the hull of its
        # stems at the ground on the exported LOD0 (already in this frame)
        footprint = stem_footprint(os.path.join(edir, "%s_lod%d.glb" % (name, levels[0])))
    else:
        footprint = [plan((x, y, 0.0)) for x, y in facts["footprint"]]
    if _area(footprint) < 0.0:
        footprint.reverse()              # one winding for every asset
    storeys = [{"floor_y_m": _r(z - pz), "area_m2": round(float(a), 2)}
               for z, a in facts["storeys"]]
    doors = []
    for d in facts["doors"]:
        if not set(BUILD_DOOR_KEYS) <= set(d) or \
                set(d) - set(BUILD_DOOR_KEYS) - set(BUILD_DOOR_OPTIONAL):
            raise ValueError("door %r: keys %s" % (d.get("id"), sorted(d)))
        fx, fy = d["facing"]
        n = math.hypot(fx, fy)
        door = {"id": d["id"], "kind": d["kind"],
                "position": point(d["position"]),
                "facing": [_r(fx / n), 0.0, _r(-fy / n)],
                "width_m": _r(d["width_m"]), "height_m": _r(d["height_m"])}
        if d.get("floor") is not None:
            floor = d["floor"] - pz
        elif floor_of is not None:
            floor = floor_of(door)
        else:
            floor = door["position"][1]
        door["floor_y_m"] = _r(max(0.0, floor))
        if "storey" in d:
            storey = d["storey"]
            if storey is not None and (isinstance(storey, bool) or not isinstance(
                    storey, int) or not 0 <= storey < len(storeys)):
                raise ValueError("door %r: storey %r is not an index into the %d "
                                 "storeys, nor None" % (d["id"], storey, len(storeys)))
        else:
            storey = storey_of(door["floor_y_m"], [s["floor_y_m"] for s in storeys])
        door["storey"] = storey
        door["main"] = bool(d["main"])
        doors.append(door)
    passages = []
    for p in facts.get("passages") or ():
        if set(p) != set(PASSAGE_KEYS):
            raise ValueError("passage %r: keys %s" % (p.get("id"), sorted(p)))
        fx, fy = p["forward"]
        n = math.hypot(fx, fy)
        passages.append({"id": p["id"], "position": point(p["position"]),
                         "forward": [_r(fx / n), 0.0, _r(-fy / n)],
                         "width_m": _r(p["width_m"]), "length_m": _r(p["length_m"]),
                         "clear_height_m": _r(p["clear_height_m"]),
                         "through": bool(p["through"])})

    lods = []
    for level in levels:
        fn = "%s_lod%d.glb" % (name, level)
        path = os.path.join(edir, fn)
        lods.append({"file": fn, "triangles": glb_stats(path)["triangles"],
                     "sha256": sha256(path)})
    lod0 = glb_stats(os.path.join(edir, lods[0]["file"]))

    textures = {"orm": entry(name + "_orm.png"), "normal": entry(name + "_normal.png")}
    if os.path.isfile(os.path.join(edir, name + "_emission.png")):
        textures["emission"] = entry(name + "_emission.png")
    cutout = os.path.isfile(os.path.join(edir, name + "_cutout_orm.png"))
    if cutout:
        textures["cutout_orm"] = entry(name + "_cutout_orm.png")
    if os.path.isfile(os.path.join(edir, name + "_cutout_normal.png")):
        textures["cutout_normal"] = entry(name + "_cutout_normal.png")
    line = None
    if facts.get("line") is not None:
        ln = facts["line"]
        if tuple(ln) not in (LINE_KEYS, LINE_KEYS + ("gate",)):
            raise ValueError("line: keys %s, not %s (and a gate's gate)"
                             % (list(ln), list(LINE_KEYS)))
        line = {"role": ln["role"], "pitch_m": _r(ln["pitch_m"]),
                "joints_x": [_r(x) for x in ln["joints_x"]],
                "joint_rule": ln["joint_rule"],
                "post_diameter_m": _r(ln["post_diameter_m"]),
                "scale_x": [_r(s) for s in ln["scale_x"]],
                "shear_max": _r(ln["shear_max"])}
        if "gate" in ln:
            g = ln["gate"]
            if tuple(g) != GATE_KEYS:
                raise ValueError("line.gate: keys %s, not %s" % (list(g), list(GATE_KEYS)))
            line["gate"] = {k: ([_r(x) for x in g[k]] if k in ("edges_x", "park_x")
                                else _r(g[k]) if k in ("opening_m", "leaf_m", "leaf_top_m")
                                else g[k]) for k in GATE_KEYS}

    def variant(v):
        e = {"id": v, "albedo": "%s_albedo_%s.png" % (name, v),
             "sha256": sha256(os.path.join(edir, "%s_albedo_%s.png" % (name, v)))}
        if cutout:
            e["cutout"] = entry(name + CUTOUT_ALBEDO + v + ".png")
        return e

    rel, src = source(here, name, blender)
    doc = {
        "schema": SCHEMA,
        "version": VERSION,
        "name": name,
        "path": rel,
        "source": src,
        "license": LICENSE,
        "bounds": {"min": [_r(v) for v in lod0["min"]],
                   "max": [_r(v) for v in lod0["max"]]},
        "footprint": footprint,
        "storeys": storeys,
        "dwellings": int(facts["dwellings"]),
        "doors": doors,
        "lods": lods,
        "textures": textures,
        "variants": [variant(v) for v in variants],
        "default_variant": default_variant,
        "preview": {"file": "../preview.png",
                    "sha256": sha256(os.path.join(here, "preview.png"))},
        "hero": bool(facts["hero"]),
    }
    if passages:
        doc["passages"] = passages
    if line is not None:
        doc["line"] = line
    if cutout:
        doc["cutout"] = cutout_facts(edir, name, default_variant, lods[0]["file"], cells=plant)
    if plant:
        doc["vegetation"] = vegetation_facts(edir, name, default_variant,
                                             [l["file"] for l in lods], facts["vegetation"])
    return {k: doc[k] for k in schema_keys(doc)}


def dumps(doc):
    """The file's text: one key per line, short arrays on one line, and an
    empty list (no doors, no storeys) as [] on its key's line."""
    if doc.get("kind") == VEHICLE_KIND:
        return _dumps_vehicle(doc)

    def flat(v):
        return json.dumps(v, ensure_ascii=False)

    out = ["{"]
    items = list(doc.items())
    for i, (k, v) in enumerate(items):
        comma = "," if i + 1 < len(items) else ""
        if k in ("footprint", "storeys", "doors", "passages", "lods", "variants") and v:
            out.append("  %s: [" % flat(k))
            out += ["    %s%s" % (flat(e), "," if j + 1 < len(v) else "")
                    for j, e in enumerate(v)]
            out.append("  ]" + comma)
        elif k in ("textures", "vegetation"):
            out.append("  %s: {" % flat(k))
            sub = list(v.items())
            out += ["    %s: %s%s" % (flat(a), flat(b), "," if j + 1 < len(sub) else "")
                    for j, (a, b) in enumerate(sub)]
            out.append("  }" + comma)
        else:
            out.append("  %s: %s%s" % (flat(k), flat(v), comma))
    out.append("}")
    return "\n".join(out) + "\n"


def write(path, doc):
    problems = check(doc, os.path.dirname(path))
    if problems:
        raise ValueError("the facts sidecar would be wrong:\n  " + "\n  ".join(problems))
    text = dumps(doc)
    if json.loads(text) != doc:
        raise ValueError("the facts sidecar does not survive its own formatting")
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(text)
    return path


# ------------------------------------------------------------------- check
def _area(poly):
    return sum(a[0] * b[1] - b[0] * a[1]
               for a, b in zip(poly, poly[1:] + poly[:1])) / 2.0


def _edge_distance(p, a, b):
    ex, ey = b[0] - a[0], b[1] - a[1]
    t = ((p[0] - a[0]) * ex + (p[1] - a[1]) * ey) / (ex * ex + ey * ey)
    t = min(1.0, max(0.0, t))
    return math.hypot(p[0] - a[0] - t * ex, p[1] - a[1] - t * ey)


def _inside(p, poly):
    inside = False
    for a, b in zip(poly, poly[1:] + poly[:1]):
        if (a[1] > p[1]) != (b[1] > p[1]) and \
                p[0] < a[0] + (p[1] - a[1]) * (b[0] - a[0]) / (b[1] - a[1]):
            inside = not inside
    return inside


def _crosses(a, b, c, d):
    def side(p, q, r):
        return (q[0] - p[0]) * (r[1] - p[1]) - (q[1] - p[1]) * (r[0] - p[0])
    return side(a, b, c) * side(a, b, d) < -1e-12 and side(c, d, a) * side(c, d, b) < -1e-12


def plinth_dir(export_dir):
    """Whether *export_dir* is a plinth piece's, props/plinth/<name>/export:
    where the asset stands on disk, not what its document says."""
    parts = os.path.normpath(os.path.abspath(export_dir)).split(os.sep)
    return len(parts) >= 4 and parts[-1] == "export" and parts[-4:-2] == ["props", "plinth"]


# A shore piece (CLAUDE.md, Props): its lowest point, the feet of the piles,
# as [lowest, highest] y in metres under the ground at the shore edge (y = 0).
SHORE_FEET_Y = (-2.5, -1.0)


def shore_dir(export_dir):
    """Whether *export_dir* is a shore piece's, props/shore/<name>/export,
    as plinth_dir() tells a plinth piece's."""
    parts = os.path.normpath(os.path.abspath(export_dir)).split(os.sep)
    return len(parts) >= 4 and parts[-1] == "export" and parts[-4:-2] == ["props", "shore"]


def check(doc, export_dir, plinth=None, shore=None):
    """Every problem with a sidecar document against the files beside it.

    Covers what a reader relies on: the schema's keys and nothing else, each
    hash against its file, triangle counts and bounds against the tiers, one
    simple footprint inside the bounds, storeys (if any) lowest first, exactly
    one main door and that one an entrance where there are doors at all, and
    every door of a DOOR_KINDS kind, on a footprint edge
    (within DOOR_TOL) or inside the outline, facing out along a unit
    horizontal normal, its floor_y_m a number of 0 or more and its storey
    None or an index into storeys (None where none are listed). Whether the
    floor is the mesh's is scripts/validate_asset.py's, on LOD0. Passages,
    when present, are checked by _passages().
    A vehicle document is checked by check_vehicle().

    *plinth* says the document is a plinth storey piece's (CLAUDE.md, Props):
    scripts/validate_asset.py states it from its class, prop_plinth; None
    takes it from where *export_dir* stands (plinth_dir()), as write() does
    for a build. A plinth piece ships one tier, lists no storeys and no
    dwellings, and a garage piece, whose doors are all vehicle doors, has no
    main door; every other document keeps the one-main-entrance rule.

    *shore* says the same of a shore piece (prop_shore, shore_dir()): its
    piles reach under the ground, to SHORE_FEET_Y, and it lists no storeys,
    dwellings or doors. Every other document's bounds start at y = 0.
    """
    if isinstance(doc, dict) and doc.get("kind") == VEHICLE_KIND:
        return check_vehicle(doc, export_dir)
    if plinth is None:
        plinth = plinth_dir(export_dir)
    if shore is None:
        shore = shore_dir(export_dir)
    problems = []
    if tuple(doc) != schema_keys(doc):
        problems.append("keys are %s, not the schema's %s"
                        % (list(doc), list(schema_keys(doc))))
        return problems
    if doc["schema"] != SCHEMA or doc["version"] != VERSION:
        problems.append("schema %r version %r, not %r version %d: rewrite it "
                        "(build.py -- facts)" % (doc["schema"], doc["version"],
                                                 SCHEMA, VERSION))
    name = doc["name"]
    if os.path.basename(doc["path"]) != name:
        problems.append("path %r does not end in the name %r" % (doc["path"], name))
    src = doc["source"]
    if tuple(src) != ("commit", "dirty", "blender"):
        problems.append("source keys are %s" % list(src))
    elif len(src["commit"]) != 40 or set(src["commit"]) - set("0123456789abcdef"):
        problems.append("source.commit is not a 40-hex commit")
    if doc["license"] != LICENSE:
        problems.append("license is %r" % doc["license"])

    def hashed(what, fn, digest):
        path = os.path.normpath(os.path.join(export_dir, fn))
        if not os.path.isfile(path):
            problems.append("%s: %s is missing" % (what, fn))
        elif sha256(path) != digest:
            problems.append("%s: %s does not match its recorded sha256" % (what, fn))

    for i, lod in enumerate(doc["lods"]):
        fn = lod["file"]
        if fn != "%s_lod%d.glb" % (name, i):
            problems.append("lods[%d] is %r" % (i, fn))
        hashed("lods", fn, lod["sha256"])
        path = os.path.join(export_dir, fn)
        if os.path.isfile(path):
            stats = glb_stats(path)
            if stats["triangles"] != lod["triangles"]:
                problems.append("%s has %d triangles, the sidecar says %d"
                                % (fn, stats["triangles"], lod["triangles"]))
            if i == 0:
                for key in ("min", "max"):
                    if any(abs(a - b) > 1e-3 for a, b in zip(stats[key], doc["bounds"][key])):
                        problems.append("bounds.%s %s is not %s's %s"
                                        % (key, doc["bounds"][key], fn, stats[key]))
                albedo = "%s_albedo_%s.png" % (name, doc["default_variant"])
                if albedo not in stats["uris"]:
                    problems.append("%s references %s, not the default variant's %s"
                                    % (fn, stats["uris"], albedo))
                cut = name + CUTOUT_ALBEDO + str(doc["default_variant"]) + ".png"
                if "cutout_orm" in doc["textures"] and cut not in stats["uris"]:
                    problems.append("%s references %s, not the default variant's "
                                    "cutout %s" % (fn, stats["uris"], cut))
    if not doc["lods"]:
        problems.append("no lods")
    if shore:
        if not SHORE_FEET_Y[0] - 1e-3 <= doc["bounds"]["min"][1] <= SHORE_FEET_Y[1] + 1e-3:
            problems.append("bounds.min.y is %s, a shore piece's piles end between %s and %s"
                            % ((doc["bounds"]["min"][1],) + SHORE_FEET_Y))
        if doc["storeys"] or doc["dwellings"] != 0 or doc["doors"]:
            problems.append("a shore piece lists no storeys, dwellings or doors")
    elif abs(doc["bounds"]["min"][1]) > 1e-3:
        problems.append("bounds.min.y is %s, not 0" % doc["bounds"]["min"][1])

    for key, tex in doc["textures"].items():
        if key not in ("orm", "normal", "emission", "cutout_orm", "cutout_normal") or \
                tex["file"] != "%s_%s.png" % (name, key):
            problems.append("textures.%s is %r" % (key, tex.get("file")))
        hashed("textures." + key, tex["file"], tex["sha256"])
    for key in ("orm", "normal"):
        if key not in doc["textures"]:
            problems.append("textures.%s is missing" % key)
    if ("emission" in doc["textures"]) != os.path.isfile(
            os.path.join(export_dir, name + "_emission.png")):
        problems.append("textures.emission disagrees with the emission PNG's presence")
    ids = [v["id"] for v in doc["variants"]]
    cutout = "cutout_orm" in doc["textures"]
    if cutout != os.path.isfile(os.path.join(export_dir, name + "_cutout_orm.png")):
        problems.append("textures.cutout_orm disagrees with the cutout ORM's presence")
    if ("cutout_normal" in doc["textures"]) != os.path.isfile(
            os.path.join(export_dir, name + "_cutout_normal.png")):
        problems.append("textures.cutout_normal disagrees with the cutout normal map's presence")
    if cutout != ("cutout" in doc):
        problems.append("the cutout block disagrees with textures.cutout_orm")
    elif cutout:
        problems += _cutout(doc["cutout"], export_dir, name, doc["default_variant"],
                            doc["lods"][0]["file"] if doc["lods"] else None,
                            cells="vegetation" in doc)
    for v in doc["variants"]:
        keys = ("id", "albedo", "sha256") + (("cutout",) if cutout else ())
        if tuple(v) != keys:
            problems.append("variant %r: keys %s, not %s" % (v.get("id"), list(v), list(keys)))
            continue
        if v["albedo"] != "%s_albedo_%s.png" % (name, v["id"]):
            problems.append("variant %r names %r" % (v["id"], v["albedo"]))
        hashed("variants", v["albedo"], v["sha256"])
        if cutout:
            if v["cutout"].get("file") != name + CUTOUT_ALBEDO + v["id"] + ".png":
                problems.append("variant %r's cutout is %r" % (v["id"], v["cutout"].get("file")))
            else:
                hashed("variants", v["cutout"]["file"], v["cutout"]["sha256"])
    on_disk = sorted(f[len(name) + 8:-4] for f in os.listdir(export_dir)
                     if f.startswith(name + "_albedo_") and f.endswith(".png"))
    if sorted(ids) != on_disk or len(set(ids)) != len(ids):
        problems.append("variants %s are not the albedo files %s" % (ids, on_disk))
    cut_disk = sorted(f[len(name) + len(CUTOUT_ALBEDO):-4] for f in os.listdir(export_dir)
                      if f.startswith(name + CUTOUT_ALBEDO) and f.endswith(".png"))
    if cut_disk != (sorted(ids) if cutout else []):
        problems.append("variants %s are not the cutout albedo files %s" % (
            ids if cutout else [], cut_disk))
    if doc["default_variant"] not in ids:
        problems.append("default_variant %r is not a variant" % doc["default_variant"])
    if doc["preview"]["file"] != "../preview.png":
        problems.append("preview.file is %r" % doc["preview"]["file"])
    hashed("preview", doc["preview"]["file"], doc["preview"]["sha256"])

    fp = doc["footprint"]
    lo, hi = doc["bounds"]["min"], doc["bounds"]["max"]
    if len(fp) < 3 or fp[0] == fp[-1]:
        problems.append("footprint needs three or more points and no repeated end point")
    else:
        edges = list(zip(fp, fp[1:] + fp[:1]))
        if _area(fp) <= 0.0:
            problems.append("footprint has no positive area in [x, z]")
        if any(_crosses(a, b, c, d) for i, (a, b) in enumerate(edges)
               for c, d in edges[i + 1:]):
            problems.append("footprint crosses itself")
        if any(not (lo[0] - 1e-3 <= x <= hi[0] + 1e-3 and lo[2] - 1e-3 <= z <= hi[2] + 1e-3)
               for x, z in fp):
            problems.append("footprint leaves the LOD0 bounds")
        for d in doc["doors"]:
            p = (d["position"][0], d["position"][2])
            near = min(_edge_distance(p, a, b) for a, b in edges)
            if near > DOOR_TOL and not _inside(p, fp):
                problems.append("door %r is %.3f m outside the footprint" % (d["id"], near))

    floors = [s["floor_y_m"] for s in doc["storeys"]]
    if floors != sorted(floors) or any(s["area_m2"] <= 0 for s in doc["storeys"]):
        problems.append("storeys must be lowest first, each with an area")
    if doc["dwellings"] < 0:
        problems.append("dwellings is negative")

    door_ids = [d["id"] for d in doc["doors"]]
    if len(set(door_ids)) != len(door_ids):
        problems.append("door ids repeat: %s" % door_ids)
    garage = plinth and doc["doors"] and all(
        isinstance(d, dict) and d.get("kind") == "vehicle" for d in doc["doors"])
    if garage:
        if any(d.get("main") for d in doc["doors"]):
            problems.append("a plinth garage's vehicle doors are not main")
    elif doc["doors"] and sum(1 for d in doc["doors"] if d["main"]) != 1:
        problems.append("exactly one door must be main, not %d"
                        % sum(1 for d in doc["doors"] if d["main"]))
    if plinth:
        if len(doc["lods"]) != 1:
            problems.append("a plinth piece ships one tier, LOD0, not %d"
                            % len(doc["lods"]))
        if doc["storeys"] or doc["dwellings"] != 0:
            problems.append("a plinth piece lists no storeys and no dwellings, "
                            "not %d and %r" % (len(doc["storeys"]), doc["dwellings"]))
    for d in doc["doors"]:
        if tuple(d) != DOOR_KEYS:
            problems.append("door %r: keys %s" % (d.get("id"), list(d)))
            continue
        fx, fy, fz = d["facing"]
        if fy != 0 or abs(math.hypot(fx, fz) - 1.0) > 1e-3:
            problems.append("door %r: facing %s is not a unit horizontal vector"
                            % (d["id"], d["facing"]))
        if d["kind"] not in DOOR_KINDS:
            problems.append("door %r: kind %r is not one of %s"
                            % (d["id"], d["kind"], list(DOOR_KINDS)))
        if d["main"] and d["kind"] != "entrance":
            problems.append("door %r: the main door must be an entrance, not %r"
                            % (d["id"], d["kind"]))
        if not (d["width_m"] > 0 and d["height_m"] > 0 and d["position"][1] >= 0):
            problems.append("door %r: size or threshold height is not positive" % d["id"])
        if not (_number(d["floor_y_m"]) and d["floor_y_m"] >= 0):
            problems.append("door %r: floor_y_m %r is not a number of 0 or more"
                            % (d["id"], d["floor_y_m"]))
        s = d["storey"]
        if s is not None and (isinstance(s, bool) or not isinstance(s, int)
                              or not 0 <= s < len(doc["storeys"])):
            problems.append("door %r: storey %r is not null or an index into the %d "
                            "storeys" % (d["id"], s, len(doc["storeys"])))
    if "passages" in doc:
        problems += _passages(doc["passages"], lo, hi)
    if "line" in doc:
        problems += _line(doc["line"], lo, hi)
    if "vegetation" in doc:
        problems += check_vegetation(doc, export_dir)
    return problems


def _cutout(block, export_dir, name, default_variant, lod0_file, cells=False):
    """Problems with the cutout block (CUTOUT_KEYS): its keys, and every
    value against cutout_facts()'s measure of the files beside it."""
    if not isinstance(block, dict) or tuple(block) != CUTOUT_KEYS:
        return ["cutout: keys %s, not %s" % (list(block) if isinstance(block, dict)
                                             else block, list(CUTOUT_KEYS))]
    try:
        want = cutout_facts(export_dir, name, default_variant, lod0_file, cells)
    except (OSError, ValueError, KeyError, TypeError) as exc:
        return ["cutout: cannot measure the files: %s" % exc]
    tol = {"alpha_cutoff": 1e-4, "coverage": 1e-3, "texels_per_m": 0.15, "cell_px": 0,
           "cell_m": 1e-3}
    problems = []
    if block["file"] != want["file"]:
        problems.append("cutout.file is %r, not %r" % (block["file"], want["file"]))
    for key, t in tol.items():
        got, exp = block[key], want[key]
        if exp is None:
            if got is not None:
                problems.append("cutout.%s is %r; a plant's atlas of cells has none (null)"
                                % (key, got))
            continue
        pairs = list(zip(got, exp)) if isinstance(exp, list) and isinstance(got, list) \
            and len(got) == len(exp) else None
        if pairs is None and isinstance(exp, list):
            bad = True
        elif pairs is not None:
            bad = any(not _number(a) or abs(a - b) > t for a, b in pairs)
        else:
            bad = not _number(got) or abs(got - exp) > t
        if bad:
            problems.append("cutout.%s is %r; the files measure %r" % (key, got, exp))
    return problems


def _number(v):
    return isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(v)


def _line(line, lo, hi):
    """Problems with the optional line (LINE_KEYS): a known role and joint
    rule, a positive post diameter, a scale range round 1 and a shear under
    1; a bay's joint axes at -pitch/2 and +pitch/2, its LOD0 bounds reaching
    both and its section within the post's radius of the centre line, so
    its ends lie inside the post that stands on each joint; a post's pitch
    0, one joint at 0, no scale or shear, and its plan bounds the stated
    diameter, centred on the pivot; a gate's checks are _gate()'s."""
    gate = isinstance(line, dict) and line.get("role") == "gate"
    if not isinstance(line, dict) or tuple(line) != LINE_KEYS + (("gate",) if gate else ()):
        return ["line: keys %s, not %s" % (list(line) if isinstance(line, dict) else line,
                                           list(LINE_KEYS) + (["gate"] if gate else []))]
    problems = []
    role, pitch, joints = line["role"], line["pitch_m"], line["joints_x"]
    d, sc, shear = line["post_diameter_m"], line["scale_x"], line["shear_max"]
    if role not in LINE_ROLES:
        problems.append("line: role %r is not one of %s" % (role, list(LINE_ROLES)))
    if line["joint_rule"] not in JOINT_RULES:
        problems.append("line: joint_rule %r is not one of %s"
                        % (line["joint_rule"], list(JOINT_RULES)))
    if not (_number(pitch) and pitch >= 0 and _number(d) and d > 0
            and isinstance(joints, list) and all(map(_number, joints))
            and isinstance(sc, list) and len(sc) == 2 and all(map(_number, sc))
            and _number(shear)):
        return problems + ["line: pitch_m, joints_x, post_diameter_m, scale_x and "
                           "shear_max must be numbers (scale_x two)"]
    if not 0 < sc[0] <= 1 <= sc[1]:
        problems.append("line: scale_x %s does not run from 1 or under to 1 or over" % sc)
    if not 0 <= shear < 1:
        problems.append("line: shear_max %s is not 0 or more and under 1" % shear)
    r = d / 2.0
    if role == "bay":
        if not pitch > 0:
            problems.append("line: a bay's pitch_m must be positive")
        elif len(joints) != 2 or abs(joints[0] + pitch / 2) > LINE_TOL \
                or abs(joints[1] - pitch / 2) > LINE_TOL:
            problems.append("line: a bay's joints_x %s are not -/+ pitch/2" % joints)
        elif abs(lo[0] + pitch / 2) > LINE_TOL or abs(hi[0] - pitch / 2) > LINE_TOL:
            problems.append("line: LOD0 bounds x %.4f..%.4f do not run joint to joint"
                            % (lo[0], hi[0]))
        if lo[2] < -r - LINE_TOL or hi[2] > r + LINE_TOL:
            problems.append("line: LOD0 bounds z %.4f..%.4f leave the post's radius %.4f"
                            % (lo[2], hi[2], r))
    elif role == "post":
        if pitch != 0 or joints != [0.0] or sc != [1.0, 1.0] or shear != 0:
            problems.append("line: a post states pitch_m 0, joints_x [0], scale_x [1, 1] "
                            "and shear_max 0")
        if any(abs(v) > LINE_TOL for v in (lo[0] + r, hi[0] - r, lo[2] + r, hi[2] - r)):
            problems.append("line: LOD0 plan bounds x %.4f..%.4f, z %.4f..%.4f are not "
                            "the post's diameter %.4f round the pivot"
                            % (lo[0], hi[0], lo[2], hi[2], d))
    elif role == "gate":
        problems += _gate(line, lo, hi)
    return problems


def _gate(line, lo, hi):
    """Problems with a gate's line (GATE_KEYS): a known kind and state; the
    opening's edges at the pivot (0) and opening_m from it, on the side away
    from leaf_side; a post centred a radius outside each edge (joints_x, the
    pivot's first) and pitch_m between them; no scale or shear; LOD0's
    bounds wholly on leaf_side of the pivot (nothing enters the opening)
    and on inner_side beyond the post's radius (nothing on the line); park_x
    from the pivot to the bounds' far end; a leaf at least the opening long
    and within park_x, its top within the bounds."""
    g = line["gate"]
    if not isinstance(g, dict) or tuple(g) != GATE_KEYS:
        return ["line.gate: keys %s, not %s" % (list(g) if isinstance(g, dict) else g,
                                                list(GATE_KEYS))]
    problems = []
    if g["kind"] not in GATE_KINDS:
        problems.append("line.gate: kind %r is not one of %s" % (g["kind"], list(GATE_KINDS)))
    if g["state"] not in GATE_STATES:
        problems.append("line.gate: state %r is not one of %s"
                        % (g["state"], list(GATE_STATES)))
    if g["leaf_side"] not in ("+x", "-x") or g["inner_side"] not in ("+z", "-z"):
        return problems + ["line.gate: leaf_side is +x or -x and inner_side +z or -z"]
    w, edges, park = g["opening_m"], g["edges_x"], g["park_x"]
    if not (_number(w) and w > 0 and _number(g["leaf_m"]) and _number(g["leaf_top_m"])
            and isinstance(edges, list) and len(edges) == 2 and all(map(_number, edges))
            and isinstance(park, list) and len(park) == 2 and all(map(_number, park))):
        return problems + ["line.gate: opening_m, leaf_m and leaf_top_m must be numbers, "
                           "edges_x and park_x two each, opening_m positive"]
    s = 1.0 if g["leaf_side"] == "+x" else -1.0
    r, joints, pitch = line["post_diameter_m"] / 2.0, line["joints_x"], line["pitch_m"]
    if abs(edges[0]) > LINE_TOL or abs(edges[1] + s * w) > LINE_TOL:
        problems.append("line.gate: edges_x %s are not [0, %.3f]: the pivot's edge, then "
                        "the opening away from leaf_side" % (edges, -s * w))
    if len(joints) != 2 or abs(joints[0] - s * r) > LINE_TOL \
            or abs(joints[1] - (edges[1] - s * r)) > LINE_TOL:
        problems.append("line: a gate's joints_x %s are not a post's radius outside each "
                        "edge" % joints)
    if abs(pitch - (w + 2.0 * r)) > LINE_TOL:
        problems.append("line: a gate's pitch_m %s is not the opening and a post" % pitch)
    if line["scale_x"] != [1.0, 1.0] or line["shear_max"] != 0:
        problems.append("line: a gate takes no scale or shear (scale_x [1, 1], shear_max 0)")
    if (lo[0] if s > 0 else -hi[0]) < -LINE_TOL:
        problems.append("line.gate: LOD0 bounds x %.4f..%.4f enter the opening"
                        % (lo[0], hi[0]))
    if (hi[2] if g["inner_side"] == "-z" else -lo[2]) > -r + LINE_TOL:
        problems.append("line.gate: LOD0 bounds z %.4f..%.4f reach the line's posts (radius "
                        "%.4f) or its %s side" % (lo[2], hi[2], r,
                                                  "+z" if g["inner_side"] == "-z" else "-z"))
    far = hi[0] if s > 0 else lo[0]
    if abs(min(park) - min(0.0, far)) > LINE_TOL or abs(max(park) - max(0.0, far)) > LINE_TOL:
        problems.append("line.gate: park_x %s does not run from the pivot to the bounds' "
                        "far end %.4f" % (park, far))
    if not w - LINE_TOL <= g["leaf_m"] <= abs(far) + LINE_TOL:
        problems.append("line.gate: leaf_m %s is shorter than the opening or longer than "
                        "park_x" % g["leaf_m"])
    if not 0 < g["leaf_top_m"] <= hi[1] + LINE_TOL:
        problems.append("line.gate: leaf_top_m %s is not within the bounds' height"
                        % g["leaf_top_m"])
    return problems


def _passages(passages, lo, hi):
    """Problems with the optional passages: a non-empty list of PASSAGE_KEYS
    records with unique non-empty ids, each mouth on the ground (y within
    1 mm of 0) and on or within the LOD0 plan bounds, a unit horizontal
    forward, positive sizes, a boolean through, and the lane's far end,
    position + forward * length, on or within the bounds as well."""
    if not isinstance(passages, list) or not passages:
        return ["passages must be a non-empty list, or left out"]
    problems = []
    ids = [p.get("id") if isinstance(p, dict) else None for p in passages]
    if len(set(map(repr, ids))) != len(ids):
        problems.append("passage ids repeat: %s" % ids)

    def within(x, z):
        return (lo[0] - PASSAGE_TOL <= x <= hi[0] + PASSAGE_TOL
                and lo[2] - PASSAGE_TOL <= z <= hi[2] + PASSAGE_TOL)

    for p in passages:
        if not isinstance(p, dict) or tuple(p) != PASSAGE_KEYS:
            problems.append("passage %r: keys %s, not %s"
                            % (p.get("id") if isinstance(p, dict) else p,
                               list(p) if isinstance(p, dict) else type(p).__name__,
                               list(PASSAGE_KEYS)))
            continue
        pid = p["id"]
        if not isinstance(pid, str) or not pid:
            problems.append("passage id %r is not a non-empty string" % (pid,))
        pos, fwd = p["position"], p["forward"]
        if not (isinstance(pos, list) and len(pos) == 3 and all(map(_number, pos))):
            problems.append("passage %r: position %r is not [x, y, z]" % (pid, pos))
            continue
        if not (isinstance(fwd, list) and len(fwd) == 3 and all(map(_number, fwd))):
            problems.append("passage %r: forward %r is not [x, y, z]" % (pid, fwd))
            continue
        if abs(pos[1]) > 1e-3:
            problems.append("passage %r: position y is %s, not 0" % (pid, pos[1]))
        if fwd[1] != 0 or abs(math.hypot(fwd[0], fwd[2]) - 1.0) > 1e-3:
            problems.append("passage %r: forward %s is not a unit horizontal vector"
                            % (pid, fwd))
        sizes = [p[k] for k in ("width_m", "length_m", "clear_height_m")]
        if not all(_number(v) and v > 0 for v in sizes):
            problems.append("passage %r: width, length and clear height %s must "
                            "be positive numbers" % (pid, sizes))
            continue
        if not isinstance(p["through"], bool):
            problems.append("passage %r: through %r is not a boolean"
                            % (pid, p["through"]))
        if not within(pos[0], pos[2]):
            problems.append("passage %r: the mouth %s leaves the LOD0 plan bounds"
                            % (pid, pos))
        end = (pos[0] + fwd[0] * p["length_m"], pos[2] + fwd[2] * p["length_m"])
        if not within(*end):
            problems.append("passage %r: the %s [%.4f, %.4f] leaves the LOD0 plan "
                            "bounds" % (pid, "far mouth" if p["through"] else "end",
                                        end[0], end[1]))
    return problems


def check_file(path, plinth=None, shore=None):
    """check() on a sidecar on disk; a missing or unparsable file is a problem."""
    if not os.path.isfile(path):
        return ["%s is missing" % os.path.basename(path)]
    try:
        with open(path, encoding="utf-8") as fh:
            doc = json.load(fh)
    except ValueError as exc:
        return ["%s does not parse: %s" % (os.path.basename(path), exc)]
    return check(doc, os.path.dirname(path), plinth, shore)


# ============================================================== vegetation
# A plant (CLAUDE.md, Vegetation) writes version 4 with a vegetation block
# last. A build.py states only what is not in its files: the kind, the
# family's cells (VEGETATION_CELL_KEYS without the measured coverage and
# mean_rgb) and each tier's keeps and switch_px; vegetation_facts() measures
# everything else from the exported tiers and PNGs, and check_vegetation()
# measures it again. Exported frame: metres, +Y up, the pivot at the stem
# base. The plant's two materials are told apart by name: <name> (opaque:
# wood, a tree's fruit geometry) and <name>_cutout (MASK: the card pairs).
#
#   kind          "shrub" (three tiers) or "tree" (four)
#   height_m      LOD0's top
#   crown         LOD0's cutout faces' box: width_x_m, width_z_m, base_y_m
#                 (its lowest point) and centre [x, y, z]
#   stem          LOD0's opaque faces below STEM_Y: count (their connected
#                 pieces), radius_m (the widest piece's mean distance from
#                 its centre) and spread_radius_m (the farthest of them from
#                 the pivot): the consumer's clearance disc
#   cells         the cells the tiers' faces sample, in the family's order:
#                 id, role, material, rect_px ([x, y, w, h] from the image's
#                 top left), coverage (the share of the cell's texels at or
#                 over the cutoff; 1 for an opaque cell) and mean_rgb (the
#                 linear mean of those texels, default variant)
#   fruit         cells (the fruit cells' ids) and, per tier, representation
#                 and count: "geometry" (fruit solids on the opaque material,
#                 counted), "cells" (card groups on fruit cells, a crossed
#                 group counted once), "far" (fruit only in the far-view
#                 cell) or "none"
#   cards         per tier: pairs (back-to-back card pairs) and area_m2 (one
#                 face of each)
#   alpha_cutoff  LOD0's cutout alphaCutoff; every tier's must equal it, and
#                 the cutout block's copy too
#   wind          WIND, version 1
#   tiers         per tier: keeps (what it keeps, as stated) and switch_px
#                 (the screen height in px at which it takes over from the
#                 tier above; null for LOD0)
VEGETATION_KEYS = ("kind", "height_m", "crown", "stem", "cells", "fruit", "cards",
                   "alpha_cutoff", "wind", "tiers")
VEGETATION_KINDS = {"shrub": 3, "tree": 4}       # kind -> tiers
VEGETATION_ROLES = ("leaf", "fruit", "blossom", "far")
VEGETATION_CELL_KEYS = ("id", "role", "material", "rect_px", "coverage", "mean_rgb")
CROWN_KEYS = ("width_x_m", "width_z_m", "base_y_m", "centre")
STEM_KEYS = ("count", "radius_m", "spread_radius_m")
FRUIT_KEYS = ("cells", "tiers")
FRUIT_REPRESENTATIONS = ("geometry", "cells", "far", "none")
TIER_KEYS = ("keeps", "switch_px")
WIND = {"version": 1, "channels": {"COLOR_0.a": "sway_weight",
                                   "TEXCOORD_1.x": "branch_phase",
                                   "TEXCOORD_1.y": "flutter"}}
STEM_Y = 0.02                  # the stem section is measured below this height
PAIR_GAP = 0.0005              # a card pair's two faces this far apart
PAIR_TOL = 0.0004              # ... within this
CROSSED_TOL = 0.01             # card pairs whose centres lie this close are one group
WELD = 1e-5                    # positions this close are one vertex
VEGETATION_ATTRIBUTES = ("POSITION", "NORMAL", "TEXCOORD_0", "TEXCOORD_1", "COLOR_0")
VEGETATION_OPTIONAL = ("TANGENT",)


def plant_tier(path):
    """One exported plant tier, by material: {"opaque": part, "cutout":
    part, "materials": [...], "attributes": set, "cutoffs": [...]}, each
    part a dict of numpy arrays (position, normal, uv0, uv1, colour, tris,
    all in glTF's frame and texture space; uv origin top left). The cutout
    material is the one named <...>_cutout."""
    import numpy as np
    import vehicle_ids as vi
    js, bin_ = vi.read_glb(path)
    mats = js.get("materials", [])
    parts = {"opaque": [], "cutout": []}
    attributes, cutoffs = set(), []
    for m in mats:
        if m.get("alphaMode") == "MASK":
            cutoffs.append(float(m.get("alphaCutoff", 0.5)))
    for mesh in js.get("meshes", []):
        for prim in mesh["primitives"]:
            attributes |= set(prim["attributes"])
            mat = mats[prim["material"]] if "material" in prim else {}
            role = "cutout" if str(mat.get("name", "")).endswith("_cutout") else "opaque"
            a = prim["attributes"]

            def get(key, width, fill=0.0):
                if key in a:
                    return vi.accessor(js, bin_, a[key]).astype(np.float64)
                n = js["accessors"][a["POSITION"]]["count"]
                return np.full((n, width), fill)
            p = get("POSITION", 3)
            tri = (vi.accessor(js, bin_, prim["indices"], False).reshape(-1, 3).astype(np.int64)
                   if "indices" in prim else np.arange(len(p)).reshape(-1, 3))
            col = get("COLOR_0", 4, 1.0)
            if col.shape[1] == 3:
                col = np.concatenate([col, np.ones((len(col), 1))], axis=1)
            parts[role].append({"position": p, "normal": get("NORMAL", 3), "uv0": get("TEXCOORD_0", 2),
                                "uv1": get("TEXCOORD_1", 2), "colour": col, "tris": tri})
    out = {"materials": mats, "attributes": attributes, "cutoffs": cutoffs}
    for role, ps in parts.items():
        merged, base = {k: [] for k in ("position", "normal", "uv0", "uv1", "colour", "tris")}, 0
        for part in ps:
            for k in merged:
                merged[k].append(part[k] + (base if k == "tris" else 0))
            base += len(part["position"])
        out[role] = {k: (np.concatenate(v) if v else np.zeros((0, 3 if k in ("position", "normal", "tris")
                                                               else 4 if k == "colour" else 2)))
                     for k, v in merged.items()}
        out[role]["tris"] = out[role]["tris"].astype(np.int64)
    return out


def _labels(n, pairs):
    """Connected-component labels of *n* items joined by index *pairs*."""
    parent = list(range(n))

    def find(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i
    for a, b in pairs:
        ra, rb = find(int(a)), find(int(b))
        if ra != rb:
            parent[ra] = rb
    return [find(i) for i in range(n)]


def _welded(position):
    """Vertex index -> welded id (positions within WELD are one)."""
    import numpy as np
    keys = np.round(position / WELD).astype(np.int64)
    _, inverse = np.unique(keys, axis=0, return_inverse=True)
    return inverse.reshape(-1)


def card_faces(part):
    """The cutout part's faces: triangles joined through shared vertices,
    each as {"tris", "area", "normal", "centre", "uv"} (area-weighted;
    uv the texture-space centre)."""
    import numpy as np
    p, tri, uv = part["position"], part["tris"], part["uv0"]
    if not len(tri):
        return []
    labels = _labels(len(p), [(t[0], t[k]) for t in tri for k in (1, 2)])
    groups = {}
    for i, t in enumerate(tri):
        groups.setdefault(labels[int(t[0])], []).append(i)
    faces = []
    for idx in groups.values():
        t = tri[idx]
        cross = np.cross(p[t[:, 1]] - p[t[:, 0]], p[t[:, 2]] - p[t[:, 0]])
        area = 0.5 * np.linalg.norm(cross, axis=1)
        total = float(area.sum())
        n = cross.sum(axis=0)
        n = n / max(np.linalg.norm(n), 1e-12)
        w = area / max(total, 1e-12)
        centre = (p[t].mean(axis=1) * w[:, None]).sum(axis=0)
        uvc = (uv[t].mean(axis=1) * w[:, None]).sum(axis=0)
        faces.append({"tris": idx, "area": total, "normal": n, "centre": centre, "uv": uvc})
    return faces


def card_pairs(faces):
    """(pairs, unpaired): each face matched with the one whose centre lies
    PAIR_GAP away along its normal (within PAIR_TOL), facing the other way
    with the same area; pairs as (i, j) indices into *faces*."""
    import numpy as np
    if not faces:
        return [], []
    c = np.array([f["centre"] for f in faces])
    n = np.array([f["normal"] for f in faces])
    a = np.array([f["area"] for f in faces])
    free = set(range(len(faces)))
    pairs = []
    for i in range(len(faces)):
        if i not in free:
            continue
        d = np.linalg.norm(c - c[i], axis=1)
        ok = [j for j in np.argsort(d) if j != i and j in free and d[j] <= PAIR_GAP + PAIR_TOL
              and float(n[i] @ n[j]) < -0.999 and abs(a[j] - a[i]) <= 1e-3 * max(a[i], 1e-9)
              and abs(abs(float((c[j] - c[i]) @ n[i])) - PAIR_GAP) <= PAIR_TOL]
        if ok:
            free -= {i, int(ok[0])}
            pairs.append((i, int(ok[0])))
    return pairs, sorted(free)


def _cell_of(uv, cells, size):
    """The id of the cell whose rect_px holds texture point *uv*, or None."""
    x, y = uv[0] * size, uv[1] * size
    for c in cells:
        cx, cy, cw, ch = c["rect_px"]
        if cx <= x < cx + cw and cy <= y < cy + ch:
            return c["id"]
    return None


def _png(path):
    """Any 8-bit PNG as (rows, columns, channels) uint8, RGB or RGBA."""
    import numpy as np
    try:
        from PIL import Image
    except ImportError:
        return png_rgba(path)
    with Image.open(path) as im:
        return np.asarray(im.convert("RGBA" if im.mode == "RGBA" else "RGB"), np.uint8).copy()


def _linear(v):
    import numpy as np
    v = v / 255.0
    return np.where(v <= 0.04045, v / 12.92, ((v + 0.055) / 1.055) ** 2.4)


def cell_measure(rgba, rect, cutoff):
    """(coverage, linear mean_rgb) of one cell: the share of its texels
    whose alpha is the cutoff or more, and their mean colour (all texels of
    an RGB image)."""
    import numpy as np
    x, y, w, h = rect
    block = rgba[y:y + h, x:x + w].astype(np.float64)
    if block.shape[2] == 4:
        keep = block[..., 3] >= cutoff * 255.0 - 1e-6
    else:
        keep = np.ones(block.shape[:2], bool)
    cov = float(keep.mean())
    mean = _linear(block[..., :3][keep]).mean(axis=0) if keep.any() else np.zeros(3)
    return round(cov, 4), [round(float(v), 4) for v in mean]


def stem_section(part):
    """(count, radius, spread, low points [x, z]) of an opaque part below STEM_Y."""
    import numpy as np
    p, tri = part["position"], part["tris"]
    if not len(p):
        return 0, 0.0, 0.0, np.zeros((0, 2))
    wid = _welded(p)
    low = p[:, 1] < STEM_Y
    edges = [(wid[t[a]], wid[t[b]]) for t in tri for a, b in ((0, 1), (1, 2), (2, 0))
             if low[t[a]] and low[t[b]]]
    ids = np.unique(wid[low])
    if not len(ids):
        return 0, 0.0, 0.0, np.zeros((0, 2))
    pos = {}
    for i in np.flatnonzero(low):
        pos[int(wid[i])] = p[i, [0, 2]]
    index = {int(v): k for k, v in enumerate(ids)}
    labels = _labels(len(ids), [(index[int(a)], index[int(b)]) for a, b in edges])
    groups = {}
    for k, v in enumerate(ids):
        groups.setdefault(labels[k], []).append(pos[int(v)])
    radius = 0.0
    for pts in groups.values():
        pts = np.array(pts)
        radius = max(radius, float(np.linalg.norm(pts - pts.mean(axis=0), axis=1).mean()))
    allp = np.array(list(pos.values()))
    spread = float(np.linalg.norm(allp, axis=1).max())
    return len(groups), radius, spread, allp


def _hull(points):
    """Convex hull of plan points, counter-clockwise in [x, z]."""
    pts = sorted(set((round(float(x), DECIMALS), round(float(z), DECIMALS)) for x, z in points))
    if len(pts) < 3:
        return [list(p) for p in pts]

    def cross(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    lower, upper = [], []
    for p in pts:
        while len(lower) >= 2 and cross(lower[-2], lower[-1], p) <= 0:
            lower.pop()
        lower.append(p)
    for p in reversed(pts):
        while len(upper) >= 2 and cross(upper[-2], upper[-1], p) <= 0:
            upper.pop()
        upper.append(p)
    return [[_r(x), _r(z)] for x, z in lower[:-1] + upper[:-1]]


def stem_footprint(lod0_path):
    """A plant's footprint: the hull of its stems at the ground (LOD0's
    opaque faces below STEM_Y), [x, z] counter-clockwise."""
    _n, _r0, _s, pts = stem_section(plant_tier(lod0_path)["opaque"])
    hull = _hull(pts)
    if _area(hull) < 0:
        hull.reverse()
    return hull


def _tier_cards(tier, cells, size):
    """Per tier: (faces, pairs, unpaired, cell id per face)."""
    faces = card_faces(tier["cutout"])
    pairs, unpaired = card_pairs(faces)
    where = [_cell_of(f["uv"], cells, size) for f in faces]
    return faces, pairs, unpaired, where


def _groups(points, tol):
    """How many groups points form when those within *tol* of each other join."""
    import numpy as np
    pts = np.array(points)
    if not len(pts):
        return 0
    near = [(i, j) for i in range(len(pts)) for j in range(i + 1, len(pts))
            if np.linalg.norm(pts[i] - pts[j]) <= tol]
    return len(set(_labels(len(pts), near)))


def _opaque_fruit(tier, cells, size):
    """The fruit solids on the opaque material: connected welded pieces
    whose faces sample an opaque fruit cell."""
    import numpy as np
    part = tier["opaque"]
    fruit = [c for c in cells if c["role"] == "fruit" and c["material"] == "opaque"]
    if not fruit or not len(part["tris"]):
        return 0
    uv = part["uv0"][part["tris"]].mean(axis=1)
    hit = [i for i in range(len(uv)) if _cell_of(uv[i], fruit, size) is not None]
    if not hit:
        return 0
    wid = _welded(part["position"])
    tri = part["tris"][hit]
    labels = _labels(int(wid.max()) + 1, [(wid[t[0]], wid[t[k]]) for t in tri for k in (1, 2)])
    return len({labels[int(wid[t[0]])] for t in tri})


def vegetation_facts(export_dir, name, default_variant, lod_files, stated):
    """The vegetation block (VEGETATION_KEYS) for the tiers *lod_files* in
    *export_dir*. *stated* is the build.py's: kind, cells (the family's,
    each with id, role, material and rect_px, in the family's order) and
    tiers (keeps and switch_px per tier). Only the cells the tiers' faces
    sample are listed."""
    import numpy as np
    if set(stated) != {"kind", "cells", "tiers"}:
        raise ValueError("vegetation: state kind, cells and tiers, not %s" % sorted(stated))
    cut = _png(os.path.join(export_dir, name + CUTOUT_ALBEDO + default_variant + ".png"))
    opq = _png(os.path.join(export_dir, "%s_albedo_%s.png" % (name, default_variant)))
    sizes = {"cutout": cut.shape[0], "opaque": opq.shape[0]}
    family = [dict(id=c["id"], role=c["role"], material=c["material"],
                   rect_px=[int(v) for v in c["rect_px"]]) for c in stated["cells"]]
    tiers = [plant_tier(os.path.join(export_dir, f)) for f in lod_files]
    lod0 = tiers[0]
    cutoff = lod0["cutoffs"][0] if lod0["cutoffs"] else 0.5
    used = set()
    cards, fruit_tiers = [], []
    cut_cells = [c for c in family if c["material"] == "cutout"]
    opq_cells = [c for c in family if c["material"] == "opaque"]
    fruit_ids = {c["id"] for c in family if c["role"] == "fruit"}
    far_ids = {c["id"] for c in family if c["role"] == "far"}
    for t in tiers:
        faces, pairs, _unpaired, where = _tier_cards(t, cut_cells, sizes["cutout"])
        used |= {w for w in where if w is not None}
        cards.append({"pairs": len(pairs),
                      "area_m2": round(sum(faces[i]["area"] for i, _j in pairs), 3)})
        if len(t["opaque"]["tris"]):
            uv = t["opaque"]["uv0"][t["opaque"]["tris"]].mean(axis=1)
            used |= {w for w in (_cell_of(u, opq_cells, sizes["opaque"]) for u in uv)
                     if w is not None}
        solids = _opaque_fruit(t, family, sizes["opaque"])
        on_cells = [faces[i]["centre"] for i, _j in pairs if where[i] in fruit_ids]
        if solids:
            fruit_tiers.append({"representation": "geometry", "count": solids})
        elif on_cells:
            fruit_tiers.append({"representation": "cells", "count": _groups(on_cells, CROSSED_TOL)})
        elif any(w in far_ids for w in where):
            fruit_tiers.append({"representation": "far", "count": 0})
        else:
            fruit_tiers.append({"representation": "none", "count": 0})
    cells = []
    for c in family:
        if c["id"] not in used:
            continue
        image = cut if c["material"] == "cutout" else opq
        cov, mean = cell_measure(image, c["rect_px"], cutoff)
        cells.append(dict(c, coverage=cov, mean_rgb=mean))
    cp = lod0["cutout"]["position"]
    lo, hi = (cp.min(axis=0), cp.max(axis=0)) if len(cp) else (np.zeros(3), np.zeros(3))
    allp = np.concatenate([lod0["opaque"]["position"], cp])
    count, radius, spread, _pts = stem_section(lod0["opaque"])
    return {
        "kind": stated["kind"],
        "height_m": _r(allp[:, 1].max()),
        "crown": {"width_x_m": _r(hi[0] - lo[0]), "width_z_m": _r(hi[2] - lo[2]),
                  "base_y_m": _r(lo[1]), "centre": [_r(v) for v in (lo + hi) / 2.0]},
        "stem": {"count": count, "radius_m": _r(radius), "spread_radius_m": _r(spread)},
        "cells": cells,
        "fruit": {"cells": [c["id"] for c in cells if c["role"] == "fruit"], "tiers": fruit_tiers},
        "cards": cards,
        "alpha_cutoff": round(cutoff, 4),
        "wind": WIND,
        "tiers": [{"keeps": str(t["keeps"]), "switch_px": t["switch_px"]}
                  for t in stated["tiers"]],
    }


def check_vegetation(doc, export_dir):
    """Problems with a plant's vegetation block: its shape, every measured
    value against vegetation_facts() on the files beside it, its cutoff
    against the cutout block's and every tier's, every card face paired,
    every face on a listed cell, the switches, and a plant's empty storeys,
    dwellings and doors and its measured footprint."""
    v = doc["vegetation"]
    if not isinstance(v, dict) or tuple(v) != VEGETATION_KEYS:
        return ["vegetation: keys %s, not %s" % (list(v) if isinstance(v, dict) else v,
                                                 list(VEGETATION_KEYS))]
    problems = []
    name = doc["name"]
    kind = v["kind"]
    if kind not in VEGETATION_KINDS:
        return ["vegetation: kind %r is not one of %s" % (kind, list(VEGETATION_KINDS))]
    if len(doc["lods"]) != VEGETATION_KINDS[kind] or len(v["tiers"]) != len(doc["lods"]):
        problems.append("vegetation: a %s has %d tiers, not %d files and %d tiers"
                        % (kind, VEGETATION_KINDS[kind], len(doc["lods"]), len(v["tiers"])))
    if doc["storeys"] or doc["dwellings"] != 0 or doc["doors"]:
        problems.append("vegetation: a plant lists no storeys, dwellings or doors")
    cut = doc.get("cutout") or {}
    if cut.get("alpha_cutoff") != v["alpha_cutoff"]:
        problems.append("vegetation.alpha_cutoff %r is not the cutout block's %r"
                        % (v["alpha_cutoff"], cut.get("alpha_cutoff")))
    for i, t in enumerate(v["tiers"]):
        if not isinstance(t, dict) or tuple(t) != TIER_KEYS:
            problems.append("vegetation.tiers[%d]: keys %s, not %s" % (i, t, list(TIER_KEYS)))
            continue
        s = t["switch_px"]
        if i == 0 and s is not None:
            problems.append("vegetation.tiers[0].switch_px is %r: LOD0 takes over from none" % s)
        if i and not (_number(s) and s > 0):
            problems.append("vegetation.tiers[%d].switch_px %r is not a positive number" % (i, s))
        elif i > 1 and _number(v["tiers"][i - 1]["switch_px"]) and s >= v["tiers"][i - 1]["switch_px"]:
            problems.append("vegetation.tiers[%d].switch_px %r is not under the tier above's" % (i, s))
    cells = v["cells"]
    if not isinstance(cells, list) or any(not isinstance(c, dict) or tuple(c) != VEGETATION_CELL_KEYS
                                          for c in cells):
        return problems + ["vegetation.cells: each cell has keys %s" % list(VEGETATION_CELL_KEYS)]
    for c in cells:
        if c["role"] not in VEGETATION_ROLES or c["material"] not in ("cutout", "opaque"):
            problems.append("vegetation.cells %r: role %r, material %r" % (c["id"], c["role"], c["material"]))
    for i, a in enumerate(cells):
        for b in cells[i + 1:]:
            if a["material"] == b["material"]:
                ax, ay, aw, ah = a["rect_px"]
                bx, by, bw, bh = b["rect_px"]
                if ax < bx + bw and bx < ax + aw and ay < by + bh and by < ay + ah:
                    problems.append("vegetation.cells %r and %r overlap" % (a["id"], b["id"]))
    stated = {"kind": kind, "cells": [{k: c[k] for k in ("id", "role", "material", "rect_px")}
                                      for c in cells], "tiers": v["tiers"]}
    files = [lod["file"] for lod in doc["lods"]]
    try:
        want = vegetation_facts(export_dir, name, doc["default_variant"], files, stated)
        tiers = [plant_tier(os.path.join(export_dir, f)) for f in files]
    except (OSError, ValueError, KeyError, TypeError, IndexError) as exc:
        return problems + ["vegetation: cannot measure the files: %s" % exc]
    if [c["id"] for c in want["cells"]] != [c["id"] for c in cells]:
        problems.append("vegetation.cells %s are not the cells the tiers sample, %s"
                        % ([c["id"] for c in cells], [c["id"] for c in want["cells"]]))
    else:
        for got, exp in zip(cells, want["cells"]):
            if abs(got["coverage"] - exp["coverage"]) > 1e-3 or any(
                    abs(a - b) > 1e-3 for a, b in zip(got["mean_rgb"], exp["mean_rgb"])):
                problems.append("vegetation.cells %r: coverage %s, mean_rgb %s; the atlas measures %s, %s"
                                % (got["id"], got["coverage"], got["mean_rgb"],
                                   exp["coverage"], exp["mean_rgb"]))
    for key in ("kind", "stem", "fruit", "alpha_cutoff", "wind", "tiers"):
        if v[key] != want[key] and not _close(v[key], want[key]):
            problems.append("vegetation.%s is %s; the files measure %s" % (key, v[key], want[key]))
    for key in ("height_m", "crown", "cards"):
        if not _close(v[key], want[key]):
            problems.append("vegetation.%s is %s; the files measure %s" % (key, v[key], want[key]))
    size = _png(os.path.join(export_dir, name + CUTOUT_ALBEDO + doc["default_variant"] + ".png")).shape[0]
    for i, t in enumerate(tiers):
        if any(abs(c - want["alpha_cutoff"]) > 1e-4 for c in t["cutoffs"]) or len(t["cutoffs"]) != 1:
            problems.append("%s: cutout cutoffs %s, not LOD0's %s" % (files[i], t["cutoffs"],
                                                                     want["alpha_cutoff"]))
        faces, _pairs, unpaired, where = _tier_cards(t, [c for c in cells if c["material"] == "cutout"], size)
        if unpaired:
            problems.append("%s: %d of %d card faces have no back-to-back partner %.1f mm away"
                            % (files[i], len(unpaired), len(faces), PAIR_GAP * 1000))
        off = sum(1 for w in where if w is None)
        if off:
            problems.append("%s: %d card faces sample no listed cell" % (files[i], off))
    hull = stem_footprint(os.path.join(export_dir, files[0]))
    if not _close(doc["footprint"], hull):
        problems.append("footprint %s is not the stems' hull at the ground %s" % (doc["footprint"], hull))
    return problems


def _close(a, b, tol=1.5e-3):
    """Two JSON values equal, numbers within *tol*."""
    if isinstance(a, bool) or isinstance(b, bool) or a is None or b is None:
        return a == b
    if _number(a) and _number(b):
        return abs(a - b) <= tol
    if isinstance(a, list) and isinstance(b, list):
        return len(a) == len(b) and all(_close(x, y, tol) for x, y in zip(a, b))
    if isinstance(a, dict) and isinstance(b, dict):
        return list(a) == list(b) and all(_close(a[k], b[k], tol) for k in a)
    return a == b


# ================================================================= vehicles
# Version 3, "kind": "vehicle" (CLAUDE.md, Vehicles): version 2 with the
# doors list added after cargo and nothing else changed. The field order is
# the contract's example's. Version 5 is version 3 with the joints list added
# after coupling, on a class with moving parts (vehicle_ids.CLASSES, a wheel
# loader) and on no other. numpy and scripts/vehicle_ids.py are imported inside
# the functions that need them, so the building path stays standard-library.
VEHICLE_VERSION = 3
JOINTED_VERSION = 5
VEHICLE_KIND = "vehicle"
VEHICLE_KEYS = ("schema", "version", "kind", "name", "path", "source", "license",
                "bounds", "body", "axles", "wheels", "attributes", "lamps", "glass",
                "cargo", "doors", "coupling", "interior", "lods", "textures", "variants",
                "default_variant", "preview")
JOINTED_KEYS = tuple(k for key in VEHICLE_KEYS
                     for k in ((key, "joints") if key == "coupling" else (key,)))
JOINT_KEYS = ("part", "parent", "point", "axis", "min_deg", "max_deg", "carries")
# Version 6 is version 5 with each joint's kind, "turn" or "slide", and a
# slide's limits in metres along its axis, its degrees null (a turn's metres
# null): a class with a sliding part (a forklift) and no other.
SLIDING_VERSION = 6
SLIDING_JOINT_KEYS = ("part", "parent", "kind", "point", "axis", "min_deg", "max_deg",
                      "min_m", "max_m", "carries")
BODY_KEYS = ("class", "length_m", "width_m", "width_mirrors_m", "height_m",
             "wheelbase_m", "front_overhang_m", "rear_overhang_m",
             "ground_clearance_m")
AXLE_KEYS = ("z", "track_m", "steer", "twin")
WHEEL_KEYS = ("id", "part", "axle", "side", "centre", "radius_m", "width_m", "steer")
ATTRIBUTES = {"set": "COLOR_0", "r": "part", "g": "surface", "b": "paint", "version": 1}
LAMP_KEYS = ("group", "lamp", "side", "position", "colour", "centre", "facing",
             "width_m", "height_m")
GLASS_KEYS = ("group", "id", "area_m2")
CARGO_KEYS = ("min", "max", "door")
CARGO_DOORS = ("rear", "side", "top")
COUPLING_KEYS = ("eye", "tow")              # each a point or absent
VEHICLE_DOOR_KEYS = ("side", "row", "centre", "width_m")
DOOR_SIDES = ("left", "right", "rear")      # the driver's left and right
DOOR_ROWS = ("front", "rear", "cargo")      # cargo: a load door or tailgate
# A door's centre is on the body's skin at the opening, at ground level: on
# the plan box's side or rear, or this far inside it at most (a cab narrower
# than the load box behind it).
DOOR_INSET = 0.15
INTERIOR_KEYS = ("file", "triangles", "sha256")
VEHICLE_LOD_KEYS = ("file", "triangles", "sha256", "wheel_parts", "lamp_ids", "glass_ids")
VARIANT_KEYS = ("name", "albedo", "paint")
AXLE_TOL = 0.01          # wheels whose centres lie this close in z share an axle
GEOM_TOL = 1e-3


# ---------------------------------------------------------- build frame
def wheel_part(part, centre, radius, width, steer, twin=False):
    """One wheel part, in the build frame: *centre* the wheel's centre
    (its object's origin), *radius* and *width* the tyre's (both tyres of a
    twin pair), *steer* whether the game turns it."""
    return {"part": int(part), "centre": tuple(centre), "radius": float(radius),
            "width": float(width), "steer": bool(steer), "twin": bool(twin)}


def lamp_lens(lamp, points, facing, colour=None):
    """One lens of lamp id *lamp* from its faces' vertices *points* and
    their outward *facing* (the area-weighted normal), in the build frame.
    *colour* is its lit colour, white, amber or red: None takes the group's
    one colour (vehicle_ids.lens_colours); a marker, beacon or sign lens
    states its own (VehicleAsset.lamp_lenses() reads it from the emission).

    The rectangle is the faces' bounding rectangle in the plane across the
    facing: width along up x facing (horizontal), height along facing x
    width; a lens facing straight up takes width along X. Its centre is the
    rectangle's centre, on the plane through the points' mean depth."""
    import numpy as np
    import vehicle_ids as vi
    f = np.asarray(vi.to_gltf(facing), float)
    f /= np.linalg.norm(f)
    p = np.array([vi.to_gltf(q) for q in points], float)
    u, v = vi.lens_axes(f)
    pu, pv, pf = p @ u, p @ v, p @ f
    cu, cv = (pu.min() + pu.max()) / 2.0, (pv.min() + pv.max()) / 2.0
    c = u * cu + v * cv + f * pf.mean()
    out = {"lamp": int(lamp), "centre": vi.to_build(c), "facing": vi.to_build(f),
           "width": float(pu.max() - pu.min()), "height": float(pv.max() - pv.min())}
    if colour is not None:
        out["colour"] = colour
    return out


def glass_group(glass_id, area):
    """One glass group present: its id and its area in square metres."""
    return {"id": int(glass_id), "area": float(area)}


def vehicle_schema(cls):
    """(version, keys) of a vehicle sidecar of body class *cls*."""
    import vehicle_ids as vi
    joints = vi.CLASSES.get(cls, {}).get("joints")
    if joints and any(vi.MOVING[k]["kind"] == "slide" for k in joints):
        return SLIDING_VERSION, JOINTED_KEYS
    if joints:
        return JOINTED_VERSION, JOINTED_KEYS
    return VEHICLE_VERSION, VEHICLE_KEYS


def joint(part, point, min_deg, max_deg, axis=None):
    """One joint of a wheel loader's moving part *part* (vehicle_ids.MOVING:
    10 the front frame, 11 the lifting arms, 12 the bucket) or a forest
    machine's (15 the rear half, 16 the crane's pillar, both about the
    vertical; 17 the main boom, 18 the outer boom, 19 the head), build frame:
    the *point* it turns about, on the centre line, and its limits in
    degrees from the pose as built, positive by the right-hand rule about
    *axis*. None takes the part's own: up for the front frame (positive: a
    left bend), +X for the arms and the bucket, about which a positive angle
    lowers what lies in front of the joint; axis=(-1, 0, 0) makes raising
    positive. The parent and the wheels carried are the class's. Give it to
    vehicle_build.Piece(..., joint=)."""
    import vehicle_ids as vi
    if part not in vi.MOVING or vi.MOVING[part]["kind"] != "turn":
        raise ValueError("part %r is not a turning part, %s"
                         % (part, [k for k, m in vi.MOVING.items() if m["kind"] == "turn"]))
    if axis is None:
        axis = vi.to_build(vi.MOVING[part]["axis"])
    return {"part": int(part), "point": tuple(float(c) for c in point),
            "axis": tuple(float(c) for c in axis),
            "min_deg": float(min_deg), "max_deg": float(max_deg)}


def slide(part, point, max_m):
    """One sliding joint, of a forklift's part *part* (vehicle_ids.MOVING: 13
    the inner mast, 14 the fork carriage), build frame: a *point* of it on
    the centre line and its travel straight up, 0 (the pose as built, forks
    down) to *max_m* metres, over its parent's own. Give it to
    vehicle_build.Piece(..., joint=)."""
    import vehicle_ids as vi
    if part not in vi.MOVING or vi.MOVING[part]["kind"] != "slide":
        raise ValueError("part %r is not a sliding part, %s"
                         % (part, [k for k, m in vi.MOVING.items() if m["kind"] == "slide"]))
    return {"part": int(part), "point": tuple(float(c) for c in point),
            "axis": tuple(float(c) for c in vi.to_build(vi.MOVING[part]["axis"])),
            "min_m": 0.0, "max_m": float(max_m)}


def joint_entry(j, cls=None):
    """The sidecar's entry for a joint() record: the exported frame, with
    the parent and the carried parts of body class *cls*
    (vehicle_ids.moving())."""
    import vehicle_ids as vi
    rule = vi.moving(j["part"], cls)
    if rule["kind"] == "slide":
        return {"part": j["part"], "parent": rule["parent"], "kind": "slide",
                "point": [_r(c) for c in vi.to_gltf(j["point"])],
                "axis": [_r(c) for c in vi.to_gltf(j["axis"])],
                "min_deg": None, "max_deg": None,
                "min_m": _r(j["min_m"]), "max_m": _r(j["max_m"]),
                "carries": list(rule["carries"])}
    return {"part": j["part"], "parent": rule["parent"],
            "point": [_r(c) for c in vi.to_gltf(j["point"])],
            "axis": [_r(c) for c in vi.to_gltf(j["axis"])],
            "min_deg": _r(j["min_deg"]), "max_deg": _r(j["max_deg"]),
            "carries": list(rule["carries"])}


def cargo_box(lo, hi, door="rear"):
    """The load box of a van or truck, build-frame corners, and its door; on
    a peat truck and trailer the inside of the closed body.
    A timber truck's and a timber trailer's is the space between the
    stanchions, which has no door: door=None."""
    return {"lo": tuple(lo), "hi": tuple(hi), "door": door}


def coupling(eye=None, tow=None):
    """A coupled unit's coupling points as built, build frame: *eye*, which
    is pinned to the leader's tow point, and *tow*, where the follower's eye
    is pinned; the one a unit lacks is left out. check_vehicle() holds them
    to the class's exact points (vehicle_ids.COUPLING)."""
    points = {"eye": eye, "tow": tow}
    return {k: tuple(float(c) for c in points[k]) for k in COUPLING_KEYS
            if points[k] is not None}


def side_doors(row, y0, y1, x=None, sides=("left", "right")):
    """The doors of one *row* (front, rear, or cargo for a side load door),
    one a side: the opening from *y0* to *y1* along the body (build-frame
    y, between the shut lines at their widest), on the body's skin at half
    width *x* there; None takes the plan box's side, but an off-road
    machine's cab stands well inside it and needs its own *x*. *sides* names
    one side for a door without a mirror (a van's single sliding door, a
    wheel loader's cab door)."""
    return [{"side": s, "row": row, "y": (y0 + y1) / 2.0, "width": abs(y1 - y0),
             "x": None if x is None else abs(x) * (1 if s == "left" else -1)}
            for s in sides]


def rear_door(x0, x1, y=None):
    """A load door or tailgate in the rear, its opening from *x0* to *x1*
    across the body, on the rear plane at build-frame *y*; None takes the
    plan box's rear."""
    return {"side": "rear", "row": "cargo", "x": (x0 + x1) / 2.0, "y": y,
            "width": abs(x1 - x0)}


def interior_file(here, name):
    """The optional interior mesh, export/<name>_interior.glb, once one is
    built: its file, triangle count and hash. None until then."""
    fn = name + "_interior.glb"
    path = os.path.join(here, "export", fn)
    if not os.path.isfile(path):
        return None
    return {"file": fn, "triangles": glb_stats(path)["triangles"], "sha256": sha256(path)}


def wheel_name(axle, axles, side):
    where = "front" if axle == 0 else "rear" if axle == axles - 1 else "axle%d" % axle
    return "%s_%s" % (where, side)


# --------------------------------------------------------------- compose
def tier_ids(path):
    """(parts, surfaces) present in one exported tier, read from COLOR_0."""
    import vehicle_ids as vi
    part, surf, _paint, _off = vi.decode(vi.tier(path)["color"])
    return set(part.tolist()), set(surf.tolist())


def compose_vehicle(name, here, variants, default_variant, levels, facts, blender):
    """The version 3 document (5 on a class with joints), from the vehicle
    facts and the files on disk.

    *variants* is [(name, paint), ...]: paint false for a livery that paints
    its panels in full colour. *facts* (build frame) holds "class", "body"
    (measured: "lo"/"hi" the plan-and-height box without mirrors,
    "width_mirrors", "ground_clearance"), "wheels" (wheel_part()), "lamps"
    (lamp_lens()), "glass" (glass_group()), "cargo" (cargo_box() or None),
    "doors" (side_doors() and rear_door(); listed front row first, left
    before right, the rear's last, each centre at ground level),
    "coupling" (coupling() on a class that couples, None on every other),
    "joints" (joint(), one per moving part, on a wheel loader alone) and
    "interior" (interior_file()). Bounds, triangle
    counts, per-tier id flags and hashes are read from the exported files.
    """
    import vehicle_ids as vi
    edir = os.path.join(here, "export")
    unknown = set(facts) - {"class", "body", "wheels", "lamps", "glass", "cargo",
                            "doors", "coupling", "joints", "interior"}
    if unknown:
        raise ValueError("vehicle facts have unknown keys: %s" % sorted(unknown))
    cls = facts["class"]
    if cls not in vi.CLASSES:
        raise ValueError("class %r is not one of %s" % (cls, list(vi.CLASSES)))

    def g(p):
        return [_r(c) for c in vi.to_gltf(p)]

    def entry(fn):
        return {"file": fn, "sha256": sha256(os.path.join(edir, fn))}

    # wheels and axles, front axle first, left before right
    wheels = sorted(facts["wheels"], key=lambda w: w["part"])
    if [w["part"] for w in wheels] != list(range(1, len(wheels) + 1)):
        raise ValueError("wheel parts are %s, not 1..n" % [w["part"] for w in wheels])
    zs = []
    for w in wheels:
        z = vi.to_gltf(w["centre"])[2]
        if not any(abs(z - a) < AXLE_TOL for a in zs):
            zs.append(z)
    zs.sort(reverse=True)

    def axle_of(w):
        z = vi.to_gltf(w["centre"])[2]
        return next(i for i, a in enumerate(zs) if abs(z - a) < AXLE_TOL)

    axles = []
    for i, z in enumerate(zs):
        on = [w for w in wheels if axle_of(w) == i]
        left = [w["centre"][0] for w in on if w["centre"][0] > 0]
        right = [w["centre"][0] for w in on if w["centre"][0] < 0]
        if len(left) != 1 or len(right) != 1:
            raise ValueError("axle %d has %d left and %d right wheel parts"
                             % (i, len(left), len(right)))
        zz = sum(vi.to_gltf(w["centre"])[2] for w in on) / len(on)
        axles.append({"z": _r(zz), "track_m": _r(left[0] - right[0]),
                      "steer": any(w["steer"] for w in on),
                      "twin": any(w["twin"] for w in on)})
    wheel_docs = []
    for w in wheels:
        a = axle_of(w)
        side = "left" if w["centre"][0] > 0 else "right"
        wheel_docs.append({"id": wheel_name(a, len(axles), side), "part": w["part"],
                           "axle": a, "side": side, "centre": g(w["centre"]),
                           "radius_m": _r(w["radius"]), "width_m": _r(w["width"]),
                           "steer": bool(w["steer"])})

    b = facts["body"]
    lo, hi = vi.to_gltf(b["lo"]), vi.to_gltf(b["hi"])
    zmin, zmax = min(lo[2], hi[2]), max(lo[2], hi[2])
    body = {"class": cls, "length_m": _r(zmax - zmin),
            "width_m": _r(abs(hi[0] - lo[0])),
            "width_mirrors_m": _r(b["width_mirrors"]),
            "height_m": _r(max(lo[1], hi[1])),
            "wheelbase_m": _r(axles[0]["z"] - axles[-1]["z"]) if axles else 0.0,
            "front_overhang_m": _r(zmax - axles[0]["z"]) if axles else 0.0,
            "rear_overhang_m": _r(axles[-1]["z"] - zmin) if axles else 0.0,
            "ground_clearance_m": _r(b["ground_clearance"])}

    order = {p: i for i, p in enumerate(vi.POSITIONS)}
    sides = {s: i for i, s in enumerate(vi.SIDES)}
    lamps = []
    for ln in facts["lamps"]:
        c, f = vi.to_gltf(ln["centre"]), vi.to_gltf(ln["facing"])
        n = math.sqrt(sum(x * x for x in f))
        f = [x / n for x in f]
        allowed = vi.lens_colours(ln["lamp"], cls)
        colour = ln.get("colour") or (allowed[0] if len(allowed) == 1 else None)
        if colour not in allowed:
            raise ValueError("a %s lens at %s needs its colour, one of %s, not %r "
                             "(lamp_lens(..., colour=))"
                             % (vi.LAMPS[ln["lamp"]][0], [_r(x) for x in c], list(allowed),
                                colour))
        lamps.append({"group": vi.LAMPS[ln["lamp"]][0], "lamp": int(ln["lamp"]),
                      "side": vi.lens_side(c[0]), "position": vi.lens_position(f),
                      "colour": colour,
                      "centre": [_r(x) for x in c], "facing": [_r(x) for x in f],
                      "width_m": _r(ln["width"]), "height_m": _r(ln["height"])})
    lamps.sort(key=lambda d: (d["lamp"], order[d["position"]], sides[d["side"]],
                              -d["centre"][2], -d["centre"][1], -d["centre"][0]))
    glass = [{"group": vi.GLASS.get(gl["id"], "glass_reserved_%d" % gl["id"]),
              "id": int(gl["id"]), "area_m2": round(float(gl["area"]), 3)}
             for gl in sorted(facts["glass"], key=lambda d: d["id"])]
    cargo = facts.get("cargo")
    if cargo is not None:
        a, bb = vi.to_gltf(cargo["lo"]), vi.to_gltf(cargo["hi"])
        cargo = {"min": [_r(min(p, q)) for p, q in zip(a, bb)],
                 "max": [_r(max(p, q)) for p, q in zip(a, bb)],
                 "door": cargo["door"]}
    points = facts.get("coupling")
    if points is not None:
        points = {k: g(points[k]) for k in COUPLING_KEYS if points.get(k) is not None}
    # doors: each centre at ground level, on the skin the build.py states or
    # on the plan box (its rear is build-frame +y, the exported zmin)
    doors = []
    for d in facts.get("doors") or ():
        x, y = d["x"], d["y"]
        if d["side"] == "rear":
            y = -zmin if y is None else y
        elif x is None and cls in vi.DOORS_ON_CAB:
            raise ValueError("a %s's cab stands inside its plan box: its doors need the "
                             "cab's half width there, side_doors(..., x=)" % cls)
        elif x is None:
            x = abs(hi[0] - lo[0]) / 2.0 * (1 if d["side"] == "left" else -1)
        doors.append({"side": d["side"], "row": d["row"], "centre": g((x, y, 0.0)),
                      "width_m": _r(d["width"])})
    doors.sort(key=_door_order)

    lods = []
    for level in levels:
        fn = "%s_lod%d.glb" % (name, level)
        path = os.path.join(edir, fn)
        parts, surfs = tier_ids(path)
        lods.append({"file": fn, "triangles": glb_stats(path)["triangles"],
                     "sha256": sha256(path),
                     "wheel_parts": any(0 < p <= vi.MAX_WHEELS for p in parts),
                     "lamp_ids": any(s in vi.LAMP_IDS for s in surfs),
                     "glass_ids": any(s in vi.GLASS_IDS for s in surfs)})
    lod0 = glb_stats(os.path.join(edir, lods[0]["file"]))
    normal = name + "_normal.png"
    textures = {"orm": entry(name + "_orm.png"),
                "emission": entry(name + "_emission.png"),
                "normal": entry(normal) if os.path.isfile(os.path.join(edir, normal))
                else None}
    rel, src = source(here, name, blender)
    version, keys = vehicle_schema(cls)
    joints = facts.get("joints") or ()
    if joints and "joints" not in keys:
        raise ValueError("joints: a %s has none" % cls)
    doc = {
        "schema": SCHEMA, "version": version, "kind": VEHICLE_KIND,
        "name": name, "path": rel, "source": src, "license": LICENSE,
        "bounds": {"min": [_r(v) for v in lod0["min"]],
                   "max": [_r(v) for v in lod0["max"]]},
        "body": body, "axles": axles, "wheels": wheel_docs,
        "attributes": dict(ATTRIBUTES), "lamps": lamps, "glass": glass,
        "cargo": cargo, "doors": doors, "coupling": points,
        "joints": [joint_entry(j, cls) for j in sorted(joints, key=lambda j: j["part"])],
        "interior": facts.get("interior"),
        "lods": lods, "textures": textures,
        "variants": [{"name": v, "albedo": entry("%s_albedo_%s.png" % (name, v)),
                      "paint": bool(p)} for v, p in variants],
        "default_variant": default_variant,
        "preview": {"file": "preview.png",
                    "sha256": sha256(os.path.join(here, "preview.png"))},
    }
    return {k: doc[k] for k in keys}


def _door_order(d):
    return (DOOR_ROWS.index(d["row"]), DOOR_SIDES.index(d["side"]))


def _dumps_vehicle(doc):
    """One key per line; each entry of a list on its own line; body,
    attributes and textures one member per line."""
    def flat(v):
        return json.dumps(v, ensure_ascii=False)

    out = ["{"]
    items = list(doc.items())
    for i, (k, v) in enumerate(items):
        comma = "," if i + 1 < len(items) else ""
        if isinstance(v, list) and v and k in ("axles", "wheels", "lamps", "glass",
                                               "doors", "joints", "lods", "variants"):
            out.append("  %s: [" % flat(k))
            out += ["    %s%s" % (flat(e), "," if j + 1 < len(v) else "")
                    for j, e in enumerate(v)]
            out.append("  ]" + comma)
        elif isinstance(v, dict) and k in ("body", "textures"):
            out.append("  %s: {" % flat(k))
            sub = list(v.items())
            out += ["    %s: %s%s" % (flat(a), flat(b), "," if j + 1 < len(sub) else "")
                    for j, (a, b) in enumerate(sub)]
            out.append("  }" + comma)
        else:
            out.append("  %s: %s%s" % (flat(k), flat(v), comma))
    out.append("}")
    return "\n".join(out) + "\n"


# ----------------------------------------------------------------- check
def _vec(v, n=3):
    return isinstance(v, list) and len(v) == n and all(map(_number, v))


def _doors(doc, cls):
    """Every problem with a vehicle document's doors list: each entry's
    keys, side and row (a rear door is a cargo door; the front and rear
    rows are side doors), its centre at ground level on the body's skin
    (the plan box's side or rear, or up to DOOR_INSET inside it, never
    outside; on a class of vehicle_ids.DOORS_ON_CAB anywhere inside it,
    scripts/vehicle_checks.py measuring the cab), its opening within the
    body's length or width, the list in
    order (front row first, left before right, the rear's last) without
    repeats, the front row on both sides and every left and right pair
    mirrored within GEOM_TOL. A car, van or truck has both front doors, a
    bus at least one door; a van or truck has a cargo door, on the rear or
    a side as cargo.door says and no wider than the load box. The timber,
    peat and off-road classes list the doors their word names and no other
    (vehicle_ids.DOORS_CLASS, DOORS_EXACT, CARGO_CLASS)."""
    import vehicle_ids as vi
    problems = []
    doors, body = doc["doors"], doc["body"]
    lo, hi = doc["bounds"]["min"], doc["bounds"]["max"]
    if not isinstance(doors, list):
        return ["doors must be a list"]
    if not (isinstance(body, dict) and _number(body.get("width_m"))):
        return problems                   # the body block is reported already
    half, good = body["width_m"] / 2.0, []
    for i, d in enumerate(doors):
        if not isinstance(d, dict) or tuple(d) != VEHICLE_DOOR_KEYS:
            problems.append("doors[%d]: keys %s, not %s" % (
                i, list(d) if isinstance(d, dict) else d, list(VEHICLE_DOOR_KEYS)))
            continue
        side, row, c, w = d["side"], d["row"], d["centre"], d["width_m"]
        what = "doors[%d] (%s %s)" % (i, row, side)
        if side not in DOOR_SIDES or row not in DOOR_ROWS or \
                (side == "rear" and row != "cargo"):
            problems.append("%s: sides are %s, rows %s, and a rear door is a cargo door"
                            % (what, list(DOOR_SIDES), list(DOOR_ROWS)))
            continue
        if not (_vec(c) and _number(w) and w > 0):
            problems.append("%s: centre %r or width_m %r is malformed" % (what, c, w))
            continue
        good.append(d)
        if abs(c[1]) > GEOM_TOL:
            problems.append("%s: centre.y is %s, not ground level" % (what, c[1]))
        if side == "rear":
            if abs(c[0]) > GEOM_TOL:
                problems.append("%s: centre.x %s is off the centre line" % (what, c[0]))
            if not -GEOM_TOL <= c[2] - lo[2] <= DOOR_INSET + GEOM_TOL:
                problems.append("%s: centre.z %s is not on the body's rear, %s"
                                % (what, c[2], lo[2]))
            if w > 2 * half + GEOM_TOL:
                problems.append("%s: width_m %s is over the body's width" % (what, w))
        else:
            if (c[0] > 0) != (side == "left"):
                problems.append("%s: x %s is on the other side (+x is the driver's left)"
                                % (what, c[0]))
            if cls in vi.DOORS_ON_CAB:
                if abs(c[0]) > half + GEOM_TOL:
                    problems.append("%s: centre.x %s is outside the plan box's side, %s"
                                    % (what, c[0], half))
            elif not -GEOM_TOL <= half - abs(c[0]) <= DOOR_INSET + GEOM_TOL:
                problems.append("%s: centre.x %s is not on the plan box's side, %s"
                                % (what, c[0], half))
            if c[2] - w / 2.0 < lo[2] - GEOM_TOL or c[2] + w / 2.0 > hi[2] + GEOM_TOL:
                problems.append("%s: the opening leaves the body's length" % what)
    names = [(d["row"], d["side"]) for d in good]
    if len(set(names)) != len(names) or good != sorted(good, key=_door_order):
        problems.append("doors repeat or are out of order (front row first, left before "
                        "right, the rear's last): %s" % names)
    by = dict(zip(names, good))
    for row in DOOR_ROWS:
        a, b = by.get((row, "left")), by.get((row, "right"))
        if a and b:
            if (abs(a["centre"][0] + b["centre"][0]) > GEOM_TOL
                    or abs(a["centre"][2] - b["centre"][2]) > GEOM_TOL
                    or abs(a["width_m"] - b["width_m"]) > GEOM_TOL):
                problems.append("doors: the %s row's left and right doors are not mirrored"
                                % row)
        elif (a or b) and row == "front" and vi.DOORS_CLASS.get(cls) != "front_left":
            problems.append("doors: the front row has a door on one side only")
    rule = vi.DOORS_CLASS.get(cls)
    if rule in ("front", "front_only", "front_rear") and ("front", "left") not in by \
            and ("front", "right") not in by:
        problems.append("doors: a %s has a front door on each side" % cls)
    if rule == "any" and not good:
        problems.append("doors: a %s has at least one door" % cls)
    exact = vi.DOORS_EXACT.get(rule)
    if exact and set(names) != set(exact):
        problems.append("doors: a %s's doors are %s and no other; it lists %s"
                        % (cls, " and ".join("%s %s" % n for n in exact),
                           ", ".join("%s %s" % n for n in names) or "none"))
    if rule == "none" and doors:
        problems.append("doors: a %s lists no doors; it lists %d" % (cls, len(doors)))
    cargo = doc["cargo"]
    cargo_doors = [d for d in good if d["row"] == "cargo"]
    if vi.CARGO_CLASS.get(cls) in ("box", "rear_box") and not cargo_doors:
        problems.append("doors: a %s has a cargo door" % cls)
    if isinstance(cargo, dict) and cargo.get("door") in ("rear", "side") and cargo_doors:
        want = ("rear",) if cargo["door"] == "rear" else ("left", "right")
        match = [d for d in cargo_doors if d["side"] in want]
        if not match:
            problems.append("doors: cargo.door is %r, but no cargo door is there"
                            % cargo["door"])
        elif _vec(cargo.get("min")) and _vec(cargo.get("max")):
            axis = 0 if cargo["door"] == "rear" else 2
            for d in match:
                c, w = d["centre"][axis], d["width_m"] / 2.0
                if c - w < cargo["min"][axis] - GEOM_TOL or \
                        c + w > cargo["max"][axis] + GEOM_TOL:
                    problems.append("doors: the %s cargo door is wider than the load box"
                                    % d["side"])
    return problems


def _coupling(joint, cls):
    """Every problem with a vehicle document's coupling: null on every class
    but the units of a train, whose eye and tow are the class's exact points
    (vehicle_ids.COUPLING), each present or absent as the class has it."""
    import vehicle_ids as vi
    want = vi.COUPLING.get(cls)
    if want is None:
        return [] if joint is None else [
            "coupling must be null on a %s: only the units of a train couple (it is %s)"
            % (cls or "vehicle of this class", joint)]
    keys = tuple(k for k in COUPLING_KEYS if k in want)
    if not isinstance(joint, dict) or tuple(joint) != keys:
        return ["coupling: a %s states %s (%s), not %s" % (
            cls, " and ".join(keys),
            ", ".join("%s %s" % (k, list(want[k])) for k in keys),
            list(joint) if isinstance(joint, dict) else joint)]
    problems = []
    for k in keys:
        p = joint[k]
        if not _vec(p) or any(_r(a) != _r(b) for a, b in zip(p, want[k])):
            problems.append("coupling.%s is %s, not the %s's exact point %s"
                            % (k, p, cls, list(want[k])))
    return problems


def _joints(doc, cls):
    """Every problem with the joints of a class that has moving parts
    (vehicle_ids.CLASSES, MOVING): one entry per part in part order, its
    keys, its parent and the wheels it carries the class's; its point on
    the centre line inside LOD0's bounds, the front frame's midway between
    the axles (a forwarder's rear half's between its second and third axle); its axis a unit vector along the part's own; its limits
    about 0, the pose as exported, the front frame's the class's. A
    forklift's slide up from 0, each by SLIDE_MAX at most. A forest
    machine's rear half is held as a loader's front frame is; its parents and
    carried parts are the class's own (vehicle_ids.moving())."""
    import vehicle_ids as vi
    joints, want = doc["joints"], list(vi.CLASSES[cls]["joints"])
    if not isinstance(joints, list) or \
            [j.get("part") if isinstance(j, dict) else j for j in joints] != want:
        return ["joints: a %s states one entry per moving part, in part order, %s; it has %s"
                % (cls, want, [j.get("part") if isinstance(j, dict) else j for j in joints]
                   if isinstance(joints, list) else joints)]
    problems = []
    lo, hi = doc["bounds"]["min"], doc["bounds"]["max"]
    zs = [a["z"] for a in doc["axles"] if isinstance(a, dict) and _number(a.get("z"))]
    for i, j in enumerate(joints):
        rule = vi.moving(j["part"], cls)
        what = "joints[%d] (%d, %s)" % (i, j["part"], rule["name"])
        keys = SLIDING_JOINT_KEYS if vehicle_schema(cls)[0] == SLIDING_VERSION else JOINT_KEYS
        if tuple(j) != keys:
            problems.append("%s: keys %s, not %s" % (what, list(j), list(keys)))
            continue
        if j["parent"] != rule["parent"]:
            problems.append("%s: parent %r, not %d" % (what, j["parent"], rule["parent"]))
        if j["carries"] != list(rule["carries"]):
            problems.append("%s: carries %r, not the wheel parts %s"
                            % (what, j["carries"], list(rule["carries"])))
        p, a = j["point"], j["axis"]
        if not _vec(p):
            problems.append("%s: point %r is not [x, y, z]" % (what, p))
        else:
            if abs(p[0]) > GEOM_TOL:
                problems.append("%s: point.x %s is off the centre line" % (what, p[0]))
            if any(c < l - GEOM_TOL or c > h + GEOM_TOL for c, l, h in zip(p, lo, hi)):
                problems.append("%s: point %s is outside LOD0's bounds" % (what, p))
            if j["part"] == vi.bend_part(cls) and zs and cls == "forwarder":
                # its bend stands just behind the cab: between the bogies
                if len(zs) != 4 or not zs[1] - AXLE_TOL > p[2] > zs[2] + AXLE_TOL:
                    problems.append("%s: point.z %s is not between the second and the "
                                    "third axle, %s" % (what, p[2], zs[1:3]))
            elif j["part"] == vi.bend_part(cls) and zs and \
                    abs(p[2] - (zs[0] + zs[-1]) / 2.0) > AXLE_TOL:
                problems.append("%s: point.z %s is not midway between the axles, %.4f"
                                % (what, p[2], (zs[0] + zs[-1]) / 2.0))
        if not _vec(a):
            problems.append("%s: axis %r is not [x, y, z]" % (what, a))
        elif abs(math.sqrt(sum(c * c for c in a)) - 1.0) > GEOM_TOL:
            problems.append("%s: axis %s is not a unit vector (length %.4f)"
                            % (what, a, math.sqrt(sum(c * c for c in a))))
        elif abs(abs(sum(c * w for c, w in zip(a, rule["axis"]))) - 1.0) > 1e-6:
            problems.append("%s: axis %s is not along %s" % (what, a, list(rule["axis"])))
        if keys is SLIDING_JOINT_KEYS and j["kind"] != rule["kind"]:
            problems.append("%s: kind %r, not %r" % (what, j["kind"], rule["kind"]))
            continue
        if rule["kind"] == "slide":
            if j["min_deg"] is not None or j["max_deg"] is not None:
                problems.append("%s: a slide's min_deg and max_deg are null" % what)
            if _vec(a) and any(abs(c - w) > 1e-6 for c, w in zip(a, rule["axis"])):
                problems.append("%s: axis %s is not %s" % (what, a, list(rule["axis"])))
            n, x = j["min_m"], j["max_m"]
            if not (_number(n) and _number(x) and n == 0 and 0 < x <= vi.SLIDE_MAX):
                problems.append("%s: min_m %r and max_m %r are not 0, the pose as exported, "
                                "to at most %g" % (what, n, x, vi.SLIDE_MAX))
            continue
        n, x = j["min_deg"], j["max_deg"]
        if not (_number(n) and _number(x) and -180 <= n <= 0 <= x <= 180 and n < x):
            problems.append("%s: min_deg %r and max_deg %r are not a range about 0, the "
                            "pose as exported" % (what, n, x))
        elif rule["limits"] and (n, x) != rule["limits"]:
            problems.append("%s: turns %s to %s degrees, not the class's %g to %g"
                            % (what, n, x, *rule["limits"]))
    return problems


def _schema_problems(doc):
    """Why *doc* is not its body class's schema, as text: its version, and
    joints where the class has none or none where it has them."""
    body = doc.get("body")
    cls = body.get("class") if isinstance(body, dict) else None
    version, keys = vehicle_schema(cls)
    problems = []
    if "joints" in doc and "joints" not in keys:
        problems.append("joints: a %s has no moving parts, so it states none (version %d has "
                        "no such list)" % (cls or "vehicle of this class", version))
    if "joints" in keys and "joints" not in doc:
        problems.append("joints are missing: a %s states them" % cls)
    if doc.get("version") != version:
        problems.append("version is %r: a %s's sidecar is version %d"
                        % (doc.get("version"), cls or "vehicle of this class", version))
    if tuple(k for k in doc if k != "joints") != VEHICLE_KEYS or \
            ("joints" in doc and "joints" in keys and tuple(doc) != keys):
        problems.append("keys are %s, not the vehicle schema's %s" % (list(doc), list(keys)))
    return problems


def check_vehicle(doc, export_dir):
    """Every problem with a vehicle document (version 3, or a wheel loader's
    5 with its joints, _joints()) against the files
    beside it: the schema's keys in order, each record's keys, ids and
    names against the tables in scripts/vehicle_ids.py, the body block
    against the bounds and the axles, wheels resting on the ground, the
    hashes, triangle counts and id flags of the tiers, the variants against
    the albedo files, the lamp and glass lists against LOD0's ids both
    ways, the doors (_doors()), and each class's own rules from the tables
    there: its lamps and where they are, glass or none, the cargo, the
    coupling (_coupling()), a wheel's steer equal to its axle's and none
    steering where the class has none, the load part on a timber truck and
    trailer, the moving parts on a wheel loader, a forklift and a forest
    machine. Whether a lens lies on its faces is scripts/vehicle_checks.py's."""
    import vehicle_ids as vi
    problems = []
    if not isinstance(doc, dict):
        return ["the document is %r, not a vehicle's" % (doc,)]
    problems += _schema_problems(doc)
    if problems:
        return problems
    if (doc["schema"], doc["kind"]) != (SCHEMA, VEHICLE_KIND):
        problems.append("schema %r kind %r" % (doc["schema"], doc["kind"]))
    name = doc["name"]
    if os.path.basename(doc["path"]) != name:
        problems.append("path %r does not end in the name %r" % (doc["path"], name))
    src = doc["source"]
    if not isinstance(src, dict) or tuple(src) != ("commit", "dirty", "blender"):
        problems.append("source keys are %s" % list(src))
    elif len(src["commit"]) != 40 or set(src["commit"]) - set("0123456789abcdef"):
        problems.append("source.commit is not a 40-hex commit")
    if doc["license"] != LICENSE:
        problems.append("license is %r" % doc["license"])

    def hashed(what, fn, digest, base=export_dir):
        path = os.path.normpath(os.path.join(base, fn))
        if not os.path.isfile(path):
            problems.append("%s: %s is missing" % (what, fn))
        elif sha256(path) != digest:
            problems.append("%s: %s does not match its recorded sha256" % (what, fn))

    def keyed(what, rec, keys):
        if not isinstance(rec, dict) or tuple(rec) != keys:
            problems.append("%s: keys %s, not %s" % (
                what, list(rec) if isinstance(rec, dict) else rec, list(keys)))
            return False
        return True

    lo, hi = doc["bounds"]["min"], doc["bounds"]["max"]
    if abs(lo[1]) > GEOM_TOL:
        problems.append("bounds.min.y is %s, not 0" % lo[1])

    body = doc["body"]
    cls = None
    if keyed("body", body, BODY_KEYS):
        cls = body["class"]
        if cls not in vi.CLASSES:
            problems.append("body.class %r is not one of %s" % (cls, list(vi.CLASSES)))
            cls = None
        nums = [body[k] for k in BODY_KEYS[1:]]
        if not all(_number(x) and x >= 0 for x in nums):
            problems.append("body sizes must be numbers, not negative: %s" % nums)
        else:
            if abs(body["height_m"] - hi[1]) > GEOM_TOL:
                problems.append("body.height_m %s is not bounds.max.y %s"
                                % (body["height_m"], hi[1]))
            if body["width_mirrors_m"] + GEOM_TOL < body["width_m"]:
                problems.append("width_mirrors_m is under width_m")
            if abs(body["width_mirrors_m"] - (hi[0] - lo[0])) > GEOM_TOL:
                problems.append("width_mirrors_m %s is not the bounds' x extent %.4f"
                                % (body["width_mirrors_m"], hi[0] - lo[0]))
            if abs(body["length_m"] - (hi[2] - lo[2])) > GEOM_TOL:
                problems.append("length_m %s is not the bounds' z extent %.4f"
                                % (body["length_m"], hi[2] - lo[2]))
            total = body["front_overhang_m"] + body["wheelbase_m"] + body["rear_overhang_m"]
            if abs(total - body["length_m"]) > 2 * GEOM_TOL:
                problems.append("overhangs and wheelbase add up to %.4f, not length_m %s"
                                % (total, body["length_m"]))

    axles = doc["axles"]
    if not isinstance(axles, list) or not axles:
        problems.append("axles must be a non-empty list")
        axles = []
    for i, a in enumerate(axles):
        if not keyed("axles[%d]" % i, a, AXLE_KEYS):
            continue
        if not (_number(a["z"]) and _number(a["track_m"]) and a["track_m"] > 0
                and isinstance(a["steer"], bool) and isinstance(a["twin"], bool)):
            problems.append("axles[%d] is malformed: %s" % (i, a))
    zs = [a.get("z") for a in axles if isinstance(a, dict)]
    if zs != sorted(zs, reverse=True):
        problems.append("axles are not front first: z %s" % zs)
    if axles and body.get("wheelbase_m") is not None and _number(zs[0]) and \
            abs(zs[0] - zs[-1] - body["wheelbase_m"]) > GEOM_TOL:
        problems.append("wheelbase_m %s is not the first to the last axle, %.4f"
                        % (body["wheelbase_m"], zs[0] - zs[-1]))

    wheels = doc["wheels"]
    if not isinstance(wheels, list) or not 4 <= len(wheels) <= vi.MAX_WHEELS:
        problems.append("wheels must list 4..%d wheel parts" % vi.MAX_WHEELS)
        wheels = wheels if isinstance(wheels, list) else []
    for i, w in enumerate(wheels):
        if not keyed("wheels[%d]" % i, w, WHEEL_KEYS):
            continue
        if w["part"] != i + 1:
            problems.append("wheels[%d] is part %r, not %d (part order)" % (i, w["part"], i + 1))
        if not (isinstance(w["axle"], int) and 0 <= w["axle"] < len(axles)):
            problems.append("wheel %r: axle %r" % (w["id"], w["axle"]))
            continue
        if w["side"] not in ("left", "right") or not _vec(w["centre"]):
            problems.append("wheel %r: side %r, centre %r" % (w["id"], w["side"], w["centre"]))
            continue
        if w["id"] != wheel_name(w["axle"], len(axles), w["side"]):
            problems.append("wheel id %r is not %r" % (
                w["id"], wheel_name(w["axle"], len(axles), w["side"])))
        if (w["centre"][0] > 0) != (w["side"] == "left"):
            problems.append("wheel %r: side %s but x %s (+x is the driver's left)"
                            % (w["id"], w["side"], w["centre"][0]))
        if abs(w["centre"][1] - w["radius_m"]) > GEOM_TOL:
            problems.append("wheel %r: centre.y %s is not radius_m %s"
                            % (w["id"], w["centre"][1], w["radius_m"]))
        if not (w["radius_m"] > 0 and w["width_m"] > 0):
            problems.append("wheel %r: radius and width must be positive" % w["id"])
        ax = axles[w["axle"]]
        if isinstance(ax, dict) and _number(ax.get("z")) and \
                abs(w["centre"][2] - ax["z"]) > AXLE_TOL:
            problems.append("wheel %r is not on axle %d's z" % (w["id"], w["axle"]))
        if isinstance(ax, dict) and w["steer"] and not ax.get("steer"):
            problems.append("wheel %r steers on an axle that does not" % w["id"])
        if isinstance(ax, dict) and ax.get("steer") and not w["steer"]:
            problems.append("wheel %r does not steer on an axle that does" % w["id"])
    steers = cls is None or vi.CLASSES[cls]["steer"]
    turning = [w.get("id") for w in wheels if isinstance(w, dict) and w.get("steer")] + \
        ["axle %d" % i for i, a in enumerate(axles) if isinstance(a, dict) and a.get("steer")]
    if wheels and steers and not turning:
        problems.append("no wheel steers")
    if not steers and turning:
        problems.append("a %s's wheels do not steer: %s do" % (cls, turning))
    if cls is not None and vi.CLASSES[cls]["steer_axle"] == "rear" and axles and \
            [bool(a.get("steer")) for a in axles if isinstance(a, dict)] != \
            [False] * (len(axles) - 1) + [True]:
        problems.append("a %s steers by its rear axle alone" % cls)

    if doc["attributes"] != ATTRIBUTES:
        problems.append("attributes are %s, not %s" % (doc["attributes"], ATTRIBUTES))

    lamp_ids, uncoloured = set(), []
    for i, ln in enumerate(doc["lamps"]):
        if isinstance(ln, dict) and "colour" not in ln and \
                tuple(ln) == tuple(k for k in LAMP_KEYS if k != "colour"):
            uncoloured.append(i)          # one summary below; the rest is checked
            ln = dict(ln, colour=None)
        elif not keyed("lamps[%d]" % i, ln, LAMP_KEYS):
            continue
        lid = ln["lamp"]
        if lid not in vi.LAMPS or ln["group"] != vi.LAMPS[lid][0]:
            problems.append("lamps[%d]: group %r lamp %r" % (i, ln["group"], lid))
            continue
        lamp_ids.add(lid)
        if ln["side"] not in vi.SIDES or ln["position"] not in vi.POSITIONS:
            problems.append("lamps[%d]: side %r position %r" % (i, ln["side"], ln["position"]))
        if ln["colour"] not in vi.lens_colours(lid, cls) and i not in uncoloured:
            problems.append("lamps[%d] (%s): colour %r, not one of %s"
                            % (i, ln["group"], ln["colour"], list(vi.lens_colours(lid, cls))))
        if not (_vec(ln["centre"]) and _vec(ln["facing"])):
            problems.append("lamps[%d]: centre or facing is not [x, y, z]" % i)
            continue
        if abs(math.sqrt(sum(x * x for x in ln["facing"])) - 1.0) > GEOM_TOL:
            problems.append("lamps[%d]: facing %s is not a unit vector" % (i, ln["facing"]))
        if ln["side"] in vi.SIDES and vi.lens_side(ln["centre"][0]) != ln["side"]:
            problems.append("lamps[%d] (%s): side %s but x %s"
                            % (i, ln["group"], ln["side"], ln["centre"][0]))
        if not (_number(ln["width_m"]) and _number(ln["height_m"])
                and ln["width_m"] >= 0 and ln["height_m"] >= 0):
            problems.append("lamps[%d]: width and height must be numbers" % i)
    if uncoloured:
        problems.append("lamps%s: %d lens entries have no colour (a sidecar written before "
                        "the field: rewrite it with build.py -- facts)"
                        % (uncoloured if len(uncoloured) < 6 else "", len(uncoloured)))
    if cls:
        missing = vi.required_lamps(cls, lamp_ids)
        if missing:
            problems.append("lamps: required lamp ids missing: %s" % missing)
        if cls == "car" and not any(isinstance(ln, dict) and ln.get("lamp") == 2
                                    and ln.get("side") == "centre" for ln in doc["lamps"]):
            problems.append("lamps: a car has a high-mounted brake lamp (2, centre)")
        stray = sorted(lamp_ids - vi.allowed_lamps(cls))
        if stray:
            problems.append("lamps: a %s carries lamp ids %s only, not %s"
                            % (cls, sorted(vi.allowed_lamps(cls)), stray))
        where = vi.lamp_positions(cls)
        off = sorted({ln["position"] for ln in doc["lamps"] if isinstance(ln, dict)
                      and ln.get("position") in vi.POSITIONS} - set(where))
        if off:
            problems.append("lamps: a %s has lenses at the %s only, not at the %s"
                            % (cls, " and ".join(where), " and ".join(off)))
        places = {}
        for ln in doc["lamps"]:
            if isinstance(ln, dict):
                places.setdefault(ln.get("lamp"), set()).add(ln.get("position"))
        problems += ["lamps: " + m for m in vi.misplaced_lamps(cls, places)]

    glass_ids = []
    for i, gl in enumerate(doc["glass"]):
        if not keyed("glass[%d]" % i, gl, GLASS_KEYS):
            continue
        gid = gl["id"]
        if gid not in vi.GLASS_IDS or gl["group"] != vi.GLASS.get(
                gid, "glass_reserved_%d" % gid):
            problems.append("glass[%d]: group %r id %r" % (i, gl["group"], gid))
        if not (_number(gl["area_m2"]) and gl["area_m2"] > 0):
            problems.append("glass[%d]: area %r" % (i, gl["area_m2"]))
        glass_ids.append(gid)
    if len(set(glass_ids)) != len(glass_ids) or glass_ids != sorted(glass_ids):
        problems.append("glass groups repeat or are out of id order: %s" % glass_ids)
    if cls:
        missing = vi.required_glass(cls, set(glass_ids))
        if missing:
            problems.append("glass: required glass ids missing: %s" % missing)
        if cls in vi.GLASS_NONE and glass_ids:
            problems.append("glass: a %s has no glass; it lists %s" % (cls, glass_ids))

    cargo = doc["cargo"]
    rule = vi.CARGO_CLASS.get(cls)
    if cargo is not None:
        if rule == "none":
            problems.append("cargo must be null on a %s" % cls)
        elif keyed("cargo", cargo, CARGO_KEYS):
            if not (_vec(cargo["min"]) and _vec(cargo["max"]) and
                    all(a < b for a, b in zip(cargo["min"], cargo["max"]))):
                problems.append("cargo min/max are not a box")
            if rule == "bunks":
                if cargo["door"] is not None:
                    problems.append("cargo door %r: a %s's cargo is the space between the "
                                    "stanchions, its door null" % (cargo["door"], cls))
            elif cargo["door"] not in CARGO_DOORS:
                problems.append("cargo door %r is not one of %s" % (cargo["door"], CARGO_DOORS))
            elif rule == "rear_box":
                if cargo["door"] != "rear":
                    problems.append("cargo door %r: a %s's is the rear" % (cargo["door"], cls))
                if _vec(cargo["min"]) and _vec(cargo["max"]) and any(
                        a < l or b > h for a, b, l, h in
                        zip(cargo["min"], cargo["max"], lo, hi)):
                    problems.append("cargo %s to %s is not inside LOD0's bounds: it is the "
                                    "inside of the closed body" % (cargo["min"], cargo["max"]))
    elif rule in ("box", "bunks", "rear_box"):
        problems.append("cargo is null; a %s states its load box" % cls)
    problems += _doors(doc, cls)
    problems += _coupling(doc["coupling"], cls)
    if "joints" in doc:
        problems += _joints(doc, cls)
    interior = doc["interior"]
    if interior is not None and keyed("interior", interior, INTERIOR_KEYS):
        hashed("interior", interior["file"], interior["sha256"])

    lods = doc["lods"]
    if not isinstance(lods, list) or len(lods) != len(vi.LEVELS):
        problems.append("lods must list all four tiers")
        lods = lods if isinstance(lods, list) else []
    lod0_ids = None
    for i, lod in enumerate(lods):
        if not keyed("lods[%d]" % i, lod, VEHICLE_LOD_KEYS):
            continue
        fn = lod["file"]
        if fn != "%s_lod%d.glb" % (name, i):
            problems.append("lods[%d] is %r" % (i, fn))
        hashed("lods", fn, lod["sha256"])
        path = os.path.join(export_dir, fn)
        if not os.path.isfile(path):
            continue
        stats = glb_stats(path)
        if stats["triangles"] != lod["triangles"]:
            problems.append("%s has %d triangles, the sidecar says %d"
                            % (fn, stats["triangles"], lod["triangles"]))
        try:
            parts, surfs = tier_ids(path)
        except ValueError as exc:
            problems.append("%s: %s" % (fn, exc))
            continue
        flags = {"wheel_parts": any(0 < p <= vi.MAX_WHEELS for p in parts),
                 "lamp_ids": any(s in vi.LAMP_IDS for s in surfs),
                 "glass_ids": any(s in vi.GLASS_IDS for s in surfs)}
        for k, v in flags.items():
            if lod[k] is not v:
                problems.append("lods[%d].%s is %r, the tier says %r" % (i, k, lod[k], v))
        if i == 0:
            lod0_ids = (parts, surfs)
            for key in ("min", "max"):
                if any(abs(a - b) > GEOM_TOL for a, b in zip(stats[key], doc["bounds"][key])):
                    problems.append("bounds.%s %s is not %s's %s"
                                    % (key, doc["bounds"][key], fn, stats[key]))
            albedo = "%s_albedo_%s.png" % (name, doc["default_variant"])
            if albedo not in stats["uris"]:
                problems.append("%s references %s, not the default variant's %s"
                                % (fn, stats["uris"], albedo))
    if lod0_ids is not None:
        parts, surfs = lod0_ids
        listed = lamp_ids | set(glass_ids)
        in_mesh = {s for s in surfs if s}
        if in_mesh - listed:
            problems.append("LOD0 carries surface ids no list names: %s"
                            % sorted(in_mesh - listed))
        if listed - in_mesh:
            problems.append("listed lamp or glass ids missing from LOD0: %s"
                            % sorted(listed - in_mesh))
        moving = set(vi.CLASSES[cls]["joints"]) if cls else set()
        want = set(range(len(wheels) + 1)) | moving
        loaded = cls is not None and vi.CLASSES[cls]["load"]
        if vi.PART_LOAD in parts and not loaded:
            problems.append("LOD0 carries part %d, the load: only a timber truck and a "
                            "timber trailer have one" % vi.PART_LOAD)
        elif loaded and vi.PART_LOAD not in parts:
            problems.append("LOD0 has no load (part %d): a %s carries it on every tier"
                            % (vi.PART_LOAD, cls))
        if parts - {vi.PART_LOAD} != want:
            problems.append("LOD0 parts are %s, the wheels%s list says %s"
                            % (sorted(parts - {vi.PART_LOAD}), " and joints" if moving else "",
                               sorted(want)))

    tex = doc["textures"]
    if not isinstance(tex, dict) or tuple(tex) != ("orm", "emission", "normal"):
        problems.append("textures keys are %s, not orm, emission, normal"
                        % (list(tex) if isinstance(tex, dict) else tex))
    else:
        for key, t in tex.items():
            if t is None:
                if key != "normal":
                    problems.append("textures.%s is required" % key)
                elif os.path.isfile(os.path.join(export_dir, "%s_normal.png" % name)):
                    problems.append("textures.normal is null but %s_normal.png exists" % name)
                continue
            if tuple(t) != ("file", "sha256") or t["file"] != "%s_%s.png" % (name, key):
                problems.append("textures.%s is %r" % (key, t))
                continue
            hashed("textures." + key, t["file"], t["sha256"])

    names = []
    for i, v in enumerate(doc["variants"]):
        if not keyed("variants[%d]" % i, v, VARIANT_KEYS):
            continue
        names.append(v["name"])
        a = v["albedo"]
        if not isinstance(a, dict) or tuple(a) != ("file", "sha256") or \
                a["file"] != "%s_albedo_%s.png" % (name, v["name"]):
            problems.append("variant %r albedo is %r" % (v["name"], a))
        else:
            hashed("variants", a["file"], a["sha256"])
        if not isinstance(v["paint"], bool):
            problems.append("variant %r: paint %r is not a boolean" % (v["name"], v["paint"]))
    on_disk = sorted(f[len(name) + 8:-4] for f in os.listdir(export_dir)
                     if f.startswith(name + "_albedo_") and f.endswith(".png"))
    if sorted(names) != on_disk or len(set(names)) != len(names):
        problems.append("variants %s are not the albedo files %s" % (names, on_disk))
    if doc["default_variant"] not in names:
        problems.append("default_variant %r is not a variant" % doc["default_variant"])
    pv = doc["preview"]
    if not isinstance(pv, dict) or tuple(pv) != ("file", "sha256") or pv["file"] != "preview.png":
        problems.append("preview is %r" % pv)
    else:
        hashed("preview", pv["file"], pv["sha256"], os.path.dirname(os.path.normpath(export_dir)))
    return problems
