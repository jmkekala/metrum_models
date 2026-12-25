# SPDX-License-Identifier: GPL-3.0-or-later

"""Mechanical checks over an asset's exported files.

Run inside Blender, because the interior-geometry check needs a BVH:

    blender -b -P scripts/validate_asset.py -- buildings/service/brick_clocktower_hall
    blender -b -P scripts/validate_asset.py -- vehicles/car/estate_compact vehicle_car

    blender -b -P scripts/validate_asset.py -- vehicles/timber_dolly/your_asset vehicle_timber_dolly

The vehicle classes (vehicle_car, vehicle_van, vehicle_truck, vehicle_bus,
the timber combination's vehicle_timber_truck, vehicle_timber_dolly and
vehicle_timber_trailer, the peat train's vehicle_peat_truck and
vehicle_peat_trailer, and vehicle_tractor, vehicle_harvester_wagon and
vehicle_wheel_loader, vehicle_forklift, vehicle_harvester and vehicle_forwarder) add the
contract's vehicle checks from
scripts/vehicle_checks.py, which read the exported accessors, the sidecar,
the PNGs and glass_texels.png directly. On a timber truck and trailer the
interior-geometry test takes the vehicle with its load hidden: a face only
the logs cover is not counted against it, and the line says how many.

The plinth class (prop_plinth, props/plinth/<kit>_<role>) checks one tier
against its role in scripts/plinth_kit.py: the role's ceiling, its bounds
within 1 mm (the door's height from its sidecar floor_y_m, its sill), the
pivot on the mounting plane, nothing behind it, and the sidecar's doors.

The yard class (prop_yard, props/yard/<name>) checks a back-yard piece
against the yard ceilings with an optional LOD2 and a version 4 sidecar: its
pivot on the ground at the centre of LOD0's plan bounds, every tier's plan
bounds LOD0's, and no storeys or dwellings in the sidecar.

The shop yard class (prop_shop_yard, props/shop_yard/<name>) checks a shop's or
a works' yard piece as a yard piece, but with no doors in the sidecar.

The shore class (prop_shore, props/shore/<name>) checks a dock: four tiers
under their ceilings, the pivot on the shore line at the middle of the dock's
root, nothing on the landward side of it, the length out over the water, the
piles' feet under the ground, every tier's plan bounds and feet LOD0's, and a
version 4 sidecar with no storeys, dwellings or doors.

The cemetery class (prop_cemetery, props/cemetery/<name>) checks a churchyard
piece as a yard piece, but with four required tiers under their own ceilings
and no doors in the sidecar.

This validates what actually ships — the contents of ``export/`` — rather than
the authoring scene, so a stale or hand-edited export cannot pass.

It covers the parts of CLAUDE.md's Validation Checklist that a machine can
decide. It deliberately does not cover the parts that need judgement (palette,
proportion, silhouette across tiers, whether the asset resembles a real
building); those stay with the six verification views and the reviewer. Checks
that cannot be decided here are reported as MANUAL rather than silently passed,
so the output is never mistaken for a full sign-off.

The check this exists for is INTERIOR GEOMETRY. Screenshots cannot find it —
interior walls are invisible from every exterior angle by definition — so it is
the one checklist item with no human fallback.
"""

import json
import math
import os
import struct
import sys

import bmesh
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import asset_build  # noqa: E402
import door_floor  # noqa: E402
import model_facts  # noqa: E402
import plinth_kit  # noqa: E402
import vehicle_checks  # noqa: E402
import vehicle_ids  # noqa: E402

# Per-tier triangle bands (floor, ceiling), from CLAUDE.md's budgets. Buildings
# run LOD0..LOD3 across a free camera's ~20-150 m; props run LOD0..LOD2 with the
# last optional, because a prop culls out long before a building's far tiers
# matter. The tier count per kind is taken from the length of its entry, not
# hardcoded. Buildings have ceilings only: a building's count follows from its
# massing, and the catalog's houses sit an order of magnitude under any single
# floor that would also fit a tower.
BUDGETS = {
    ("building", False): ((None, 12000), (None, 4000), (None, 1500), (None, 500)),
    ("building", True): ((None, 20000), (None, 6000), (None, 2500), (None, 700)),
    ("prop_small", False): ((50, 300), (12, 80), None),
    ("prop_medium", False): ((200, 800), (40, 200), None),
    # boundary pieces (wall runs, piers, gates) stand in rows of dozens and
    # are seen as far as the buildings they enclose: four required tiers,
    # ceilings only, like buildings, and a facts sidecar.
    ("prop_boundary", False): ((None, 200), (None, 120), (None, 80), (None, 48)),
    # plinth storey pieces (scripts/plinth_kit.py): one tier, LOD0, whose
    # ceiling is the piece's role's; this entry, the table's largest, only
    # stands in for a name with no role, which is itself a FAIL.
    ("prop_plinth", False): ((None, max(r.ceiling for r in plinth_kit.ROLES.values())),),
    # yard pieces (a grill shelter, a playhouse) stand behind houses and are
    # seen at house distances: ceilings only for LOD0 and LOD1, an optional
    # (recommended) LOD2 with no band yet, and a facts sidecar.
    ("prop_yard", False): ((None, 800), (None, 200), None),
    # shop yard pieces (trolleys and their shelter, roll cages, pallets, a
    # baler) stand at a shop, a works or a clinic: a yard piece's ceilings
    # and sidecar (owner, 2026-12-23).
    ("prop_shop_yard", False): ((None, 800), (None, 200), None),
    # shore pieces (docks) stand at a cottage's shore and are seen across
    # open water: four required tiers, provisional ceilings, a facts sidecar.
    ("prop_shore", False): ((None, 600), (None, 250), (None, 120), (None, 48)),
    # cemetery pieces (a row of five graves, single stones, a grave candle)
    # stand in their dozens behind a church: four required tiers, ceilings
    # only, LOD3 five plain closed boxes (owner, 2026-12-23), a facts sidecar.
    ("prop_cemetery", False): ((None, 400), (None, 150), (None, 90), (None, 60)),
}
TEX_MAX = {("building", False): 1024, ("building", True): 2048,
           ("prop_small", False): 256, ("prop_medium", False): 512,
           ("prop_boundary", False): 512, ("prop_plinth", False): 1024,
           ("prop_yard", False): 512, ("prop_shop_yard", False): 512,
           ("prop_shore", False): 512,
           ("prop_cemetery", False): 512}
# Ceilings for one piece alone, by path, over its class's: the 10 m run of the
# chain-link fence is four bays and four posts in one mesh, so it carries what
# those eight pieces do (at LOD0 four 118-triangle posts and one bay's slab and
# rail), not one boundary piece's (owner, 2026-12-22).
PIECE_BUDGETS = {
    "props/boundary/verkkoaita_run_10m": ((None, 550), (None, 300), (None, 160), (None, 80)),
}
# every tier required, sidecar too
FOUR_TIERS = ("building", "prop_boundary", "prop_shore", "prop_cemetery")
# A plinth piece: LOD0 only, the role's ceiling and bounds, nothing behind
# the mounting plane, a 512 or 1024 kit atlas and a version 4 sidecar whose
# door entries match the role (CLAUDE.md, Props, Plinth storey pieces).
PLINTH = "prop_plinth"
PLINTH_TEX = (512, 1024)
PLINTH_NIGHT = ("Glazing treatment", "Night lighting")   # a glazed role's notes
# A yard piece: pivoted like a building, on the plan bounds' centre, and a
# version 4 sidecar with no storeys or dwellings (CLAUDE.md, Props, Yard).
YARD = "prop_yard"
# A shop yard piece (CLAUDE.md, Props, Shop yard pieces): as a yard piece,
# and it lists no doors.
SHOP_YARD = "prop_shop_yard"
# A cemetery piece (CLAUDE.md, Props, Cemetery pieces): pivoted and listed as
# a yard piece, with four required tiers and no doors.
CEMETERY = "prop_cemetery"
# A shore piece (CLAUDE.md, Props, Shore pieces): a dock running out over the
# water from its pivot on the shore line, its piles under the ground.
SHORE = "prop_shore"
SHORE_LENGTH = (6.0, 10.0)      # metres out from the shore line, on glTF -Z
SHORE_ROOT = 0.10               # the dock's root: its vertices this near the line
# Vehicles: four required tiers with the class's ceilings and atlas size
# (scripts/vehicle_ids.py), one material, a version 3 (or 5) sidecar and the
# vehicle checks; kind -> body class.
VEHICLE_KINDS = {"vehicle_" + c: c for c in vehicle_ids.CLASSES}
for _kind, _cls in VEHICLE_KINDS.items():
    BUDGETS[(_kind, False)] = tuple((None, c) for c in vehicle_ids.CLASSES[_cls]["ceilings"])
    TEX_MAX[(_kind, False)] = vehicle_ids.CLASSES[_cls]["texture"]
# Plants (CLAUDE.md, Vegetation): a shrub's three tiers or a tree's four,
# all required, ceilings only, both card faces counted; a 1024 cutout atlas
# of cells and a 512 (shrub) or 1024 (tree) opaque one; two materials, the
# cutout MASK; the wind data in COLOR_0 and TEXCOORD_1; a version 4 sidecar
# with the vegetation block (scripts/model_facts.py, scripts/vegetation.py).
VEGETATION_KINDS = {"vegetation_shrub": "shrub", "vegetation_tree": "tree"}
VEGETATION_CEILINGS = {"shrub": (1500, 400, 60), "tree": (4000, 1200, 250, 24)}
VEGETATION_OPAQUE = {"shrub": 512, "tree": 1024}
VEGETATION_CUTOUT = 1024
VEGETATION_GROWTH = 0.10        # a tier's plan bounds within LOD0's grown this much
for _kind, _plant in VEGETATION_KINDS.items():
    BUDGETS[(_kind, False)] = tuple((None, c) for c in VEGETATION_CEILINGS[_plant])
    TEX_MAX[(_kind, False)] = VEGETATION_CUTOUT
BUDGETS_KINDS = tuple(dict.fromkeys(k for k, _ in BUDGETS))

# Alpha cutouts (CLAUDE.md, Texture Requirements, Cutouts): every asset is
# opaque, but for the owner's approvals listed there, one per asset or
# family, keyed here by the start of the repository path. Only these may
# ship alphaMode MASK (at asset_build.CUTOFF, never BLEND), and only on a
# material whose base colour is <name>_cutout_albedo_<variant>.png, the one
# RGBA PNG an asset may carry. Add an entry only with the CLAUDE.md line.
CUTOUT_APPROVED = {
    "props/boundary/verkkoaita_": "the chain-link fence's mesh (owner, 2026-12-09)",
    "props/yard/trampoliini": "the trampoline's safety net (owner, 2026-12-09)",
    "props/yard/jalkapallomaali_verkko": "the football goal's net (owner, 2026-12-23)",
    "vegetation/": "plants' leaf, fruit and far-view cards, the whole class (owner, 2026-12-10)",
}
CUTOUT_MIPS = 5            # alpha-tested coverage reported down to this mip

# Hidden-surface thresholds. A watertight shell must close somewhere — a
# wall-ring cap, a roof underside, a shaft through the roof, the buried back of
# a quoin block — so the floor is never zero, and on a low-poly tier that
# unavoidable closure is a large *share* of a small mesh. Judging on percentage
# alone therefore flags a clean bottom tier while a bloated LOD0 slips through, so
# both a share and an absolute count have to be exceeded together.
#
# Calibrated against the first building authored here: 3,018 hidden triangles
# at 48% while it carried full interior partition walls, 586 at 11% once they
# were gone.
# notes.md sections, from CLAUDE.md's Notes.md & Catalog Template. Fixed
# spelling and order are what let one asset's notes be read, and diffed,
# against another's; "Revision log" is optional and always last.
NOTES_ORDER = (
    "Style brief", "Category and secondary use", "Hero/landmark status",
    "Footprint", "Story height", "Door leaf height", "Window sills",
    "Eave overhang", "Construction", "Per-tier triangle counts", "LOD review",
    "Interior geometry", "Known simplifications", "Texture set",
    "Glazing treatment", "Variant list", "Night lighting", "Export",
    "Review status", "Tooling versions", "Revision log",
)
# A vehicle's notes: the prop sections it shares, and its own for the
# contract's parts (CLAUDE.md, Vehicles); its own order, so a building's
# notes never accept a vehicle heading or the other way round.
VEHICLE_NOTES_ORDER = (
    "Style brief", "Body class", "Dimensions", "Construction", "Wheels", "Ids",
    "Lamps", "Glass", "Paint", "Per-tier triangle counts", "LOD review",
    "Interior geometry", "Known simplifications", "Texture set", "Variant list",
    "Export", "Review status", "Tooling versions", "Revision log",
)
# A plant's notes: its own list (CLAUDE.md, Notes.md & Catalog Template), every
# section required but the revision log.
VEGETATION_NOTES_ORDER = (
    "Style brief", "Species and form", "Dimensions", "Construction", "Wind data",
    "Per-tier triangle counts", "LOD review", "Known simplifications", "Texture set",
    "Variant list", "Export", "Review status", "Tooling versions", "Revision log",
)
# A prop has no storeys, doors, eaves or night windows to record, so those
# sections are absent rather than a column of "n/a"; glazing is required only
# of the props that actually carry glass, which this cannot decide.
NOTES_REQUIRED = {
    "building": tuple(s for s in NOTES_ORDER if s != "Revision log"),
    "prop": ("Style brief", "Category and secondary use", "Footprint",
             "Construction", "Per-tier triangle counts", "LOD review",
             "Texture set", "Variant list", "Export", "Review status",
             "Tooling versions"),
    "vehicle": tuple(s for s in VEHICLE_NOTES_ORDER if s != "Revision log"),
    "vegetation": tuple(s for s in VEGETATION_NOTES_ORDER if s != "Revision log"),
}

HIDDEN_WARN = (0.15, 150)
HIDDEN_FAIL = (0.25, 400)
RAYS = 40

# Door floors (CLAUDE.md, Geometry and Construction, Openings): a door
# recessed at grade stands on door_floor.py's slab, its top door_floor.T over
# the ground. Each tier is probed from the sidecar's doors (threshold centre on
# the outer wall plane, outward facing, clear leaf), so the reveal is measured
# where it ships: a tier that paints the door flat needs no slab. The probes
# are asset_build's (door_floor_state(), threshold_floor()), the ones the
# build measures each door's floor_y_m with.
THRESHOLD_TOL = 1e-3       # a door's floor_y_m against LOD0's threshold


def _pot(n):
    return n >= 1 and (n & (n - 1)) == 0


def _hemisphere(n, k=RAYS):
    """Cosine-ish weighted directions in the hemisphere around *n*."""
    a = n.normalized()
    if a.length_squared < 0.5:
        return []
    tmp = Vector((0.0, 0.0, 1.0)) if abs(a.z) < 0.9 else Vector((1.0, 0.0, 0.0))
    u = a.cross(tmp).normalized()
    v = a.cross(u)
    ga = math.pi * (3.0 - math.sqrt(5.0))
    out = []
    for i in range(k):
        z = (i + 0.5) / k
        r = math.sqrt(max(0.0, 1.0 - z * z))
        th = ga * i
        out.append((a * z + u * (r * math.cos(th)) + v * (r * math.sin(th))).normalized())
    return out


def hidden_surface(obj, far=1000.0, eps=1e-3):
    """Triangles no ray can escape from, i.e. surface no camera can reach.

    Visibility, not position: a point-in-solid test would report every recessed
    window as buried, because the glass legitimately sits behind the wall plane.
    """
    me = obj.data
    me.calc_loop_triangles()
    tri_of = {}
    for t in me.loop_triangles:
        tri_of[t.polygon_index] = tri_of.get(t.polygon_index, 0) + 1
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.triangulate(bm, faces=bm.faces[:])
    bvh = BVHTree.FromBMesh(bm)
    bm.free()
    hid_t = 0
    hid_vert_area = 0.0
    worst, hidden = [], []
    for p in me.polygons:
        o = p.center + p.normal * eps
        if any(bvh.ray_cast(o, d, far)[0] is None for d in _hemisphere(p.normal)):
            continue
        hidden.append(p.index)
        hid_t += tri_of.get(p.index, 0)
        if abs(p.normal.z) < 0.5:
            hid_vert_area += p.area
        worst.append((p.area, tuple(round(c, 2) for c in p.center)))
    worst.sort(reverse=True)
    return {"hidden_tris": hid_t, "total_tris": len(me.loop_triangles),
            "hidden_vertical_area_m2": round(hid_vert_area, 2),
            "largest_hidden": worst[:5], "hidden": hidden}


def hidden_without_load(path):
    """hidden_surface() for a vehicle tier that carries a load (R 9,
    CLAUDE.md, The timber combination), and how many triangles only the load
    covers. The consumer hides the load on the empty leg, so a face of the
    vehicle counts as hidden only when no ray escapes with the load taken
    away; a face of the load counts as the tier stands. The tier is read
    from the file's accessors (the importer bends COLOR_0), one polygon a
    triangle, in Blender's frame. None for a tier without a load."""
    t = vehicle_ids.tier(path)
    tri = t["triangles"]
    part = (t["color"][:, 0] * 255.0).round().astype(int)
    load = part[tri[:, 0]] == vehicle_ids.PART_LOAD
    if not load.any():
        return None
    P = [(float(x), float(-z), float(y)) for x, y, z in t["positions"]]

    def made(name, tris):
        me = bpy.data.meshes.new(name)
        me.from_pydata(P, [], tris.tolist())
        me.update()
        return bpy.data.objects.new(name, me)
    full, bare = made("tier", tri), made("tier without load", tri[~load])
    kept = [int(i) for i in (~load).nonzero()[0]]
    in_full = set(hidden_surface(full)["hidden"])
    in_bare = {kept[i] for i in hidden_surface(bare)["hidden"]}
    counted = sorted(in_bare | {i for i in in_full if load[i]})
    polys = full.data.polygons
    worst = sorted(((polys[i].area, tuple(round(c, 2) for c in polys[i].center))
                    for i in counted), reverse=True)
    out = {"hidden_tris": len(counted), "total_tris": len(tri),
           "hidden_vertical_area_m2": round(sum(polys[i].area for i in counted
                                                if abs(polys[i].normal.z) < 0.5), 2),
           "largest_hidden": worst[:5],
           "load_only": len({i for i in in_full if not load[i]} - in_bare)}
    for o in (full, bare):
        me = o.data
        bpy.data.objects.remove(o)
        bpy.data.meshes.remove(me)
    return out


def mesh_health(obj, weld=1e-5):
    """Manifold check on the welded mesh.

    glTF stores one vertex per unique position/normal/UV combination, so an
    exported mesh arrives with its vertices split along every UV seam and hard
    edge. Checked as-imported, a perfectly watertight asset reports thousands of
    boundary edges — every seam looks like a hole. Welding by distance first
    restores the topology the asset was authored with, which is what the
    "opens cleanly" rule is actually about.
    """
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    split = len(bm.verts)
    bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=weld)
    out = {"boundary_edges": sum(1 for e in bm.edges if len(e.link_faces) == 1),
           "edges_over_2_faces": sum(1 for e in bm.edges if len(e.link_faces) > 2),
           "loose_verts": sum(1 for v in bm.verts if not v.link_edges),
           "loose_edges": sum(1 for e in bm.edges if not e.link_faces),
           "verts_as_stored": split, "verts_welded": len(bm.verts)}
    bm.free()
    out["manifold"] = not any(out[k] for k in
                              ("boundary_edges", "edges_over_2_faces",
                               "loose_verts", "loose_edges"))
    return out


def check_door_floors(results, tag, bvh, facts):
    """Every door in the sidecar on this tier, whose BVH is *bvh*: a reveal
    at grade stands on the door_floor.py slab
    (asset_build.door_floor_state()). Openings that are not doors
    (set-back glazing, a portal) are not in the sidecar, so they stay a
    MANUAL item."""
    doors = (facts or {}).get("doors") or []
    if not doors:
        return
    passages = facts.get("passages") or []
    seen = {}
    for door in doors:
        try:
            state, depth, detail = asset_build.door_floor_state(bvh, door, passages)
        except (KeyError, TypeError, ValueError, IndexError):
            results.append(("WARN", tag, "door floor: door %r unreadable in the "
                                         "sidecar" % door.get("id")))
            continue
        name = "%r (%s)" % (door["id"], door["kind"])
        if state == "missing":
            results.append(("FAIL", tag, "door floor: %s stands in a %.2f m reveal at "
                                         "grade with no slab at %.2f m: %s"
                            % (name, depth, door_floor.T, detail)))
        elif state == "unknown":
            results.append(("WARN", tag, "door floor: %s in a %.2f m reveal is "
                                         "undecided: %s" % (name, depth, detail)))
        else:
            seen.setdefault(state, []).append(
                door["id"] if depth is None or state == "flat"
                else "%s %.2f m" % (door["id"], depth))
    words = (("floored", "on the slab"), ("raised", "above grade"), ("flat", "flat"),
             ("lane", "onto a passage"), ("open", "no closing face"))
    if seen:
        results.append(("PASS", tag, "door floors: %s" % "; ".join(
            "%s %s" % (word, ", ".join(seen[k])) for k, word in words if k in seen)))


def check_door_thresholds(results, tag, bvh, facts):
    """Each sidecar door's floor_y_m against the walking surface the build
    measures it from, probed the same way on the exported LOD0
    (asset_build.threshold_floor()): within THRESHOLD_TOL where a face lies
    at the threshold, a FAIL otherwise. Where none does, a value other than
    the probe's (the terrain, or a raised sill's stated threshold) is a
    build.py's override, a WARN to look at."""
    doors = (facts or {}).get("doors") or []
    if not doors:
        return
    good = []
    for door in doors:
        stated = door.get("floor_y_m")
        if not isinstance(stated, (int, float)) or isinstance(stated, bool):
            continue                    # reported by check_facts
        try:
            floor, face, detail = asset_build.threshold_floor(bvh, door)
        except (KeyError, TypeError, ValueError, IndexError):
            results.append(("WARN", tag, "door threshold: door %r unreadable in the "
                                         "sidecar" % door.get("id")))
            continue
        if abs(stated - floor) <= THRESHOLD_TOL:
            good.append("%s %.3f" % (door["id"], stated))
        elif face:
            results.append(("FAIL", tag, "door threshold: %r states floor_y_m %.4f, "
                                         "the mesh's is %.4f (%s)"
                            % (door["id"], stated, floor, detail)))
        else:
            results.append(("WARN", tag, "door threshold: %r states floor_y_m %.4f "
                                         "over no face (%s, %.4f): a build.py "
                                         "override to confirm"
                            % (door["id"], stated, detail, floor)))
    if good:
        results.append(("PASS", tag, "door thresholds (floor_y_m) match the mesh: %s"
                        % ", ".join(good)))


def repo_path(adir):
    """*adir* from the repository's root, or None outside one."""
    try:
        rel = os.path.relpath(os.path.abspath(adir), model_facts.repo_root(adir))
    except RuntimeError:
        return None
    return rel.replace(os.sep, "/")


def cutout_approval(adir):
    """The CUTOUT_APPROVED reason for the asset in *adir*, or None."""
    rel = repo_path(adir)
    if rel is None:
        return None
    return next((why for start, why in CUTOUT_APPROVED.items() if rel.startswith(start)),
                None)


def _image_uri(js, binding):
    """The image uri a material's texture binding samples, or None."""
    try:
        return js["images"][js["textures"][binding["index"]]["source"]].get("uri")
    except (KeyError, IndexError, TypeError):
        return None


def check_alpha(results, tag, js, asset, cutout):
    """Every material opaque, or, for an approved cutout asset (*cutout*,
    the CUTOUT_APPROVED reason), alpha-tested where it samples its cutout
    albedo: alphaMode MASK at a cutoff strictly between 0 and 1 (the
    asset's, chosen from its mip coverage; asset_build.CUTOFF, glTF's 0.5,
    by default), the cutout ORM bound as metallicRoughness and occlusion.
    BLEND never passes."""
    prefix = asset + model_facts.CUTOUT_ALBEDO
    for mm in js.get("materials", []):
        mode = mm.get("alphaMode", "OPAQUE")
        pbr = mm.get("pbrMetallicRoughness", {})
        base = _image_uri(js, pbr.get("baseColorTexture"))
        is_cut = bool(base) and base.startswith(prefix)
        if mode == "OPAQUE" and not is_cut:
            continue
        if not cutout:
            results.append(("FAIL", tag, "material %r alphaMode=%s: no cutout approval for "
                                         "this asset in CLAUDE.md (CUTOUT_APPROVED)"
                            % (mm.get("name"), mode)))
            continue
        if mode != "MASK" or not is_cut:
            results.append(("FAIL", tag, "material %r alphaMode=%s on %s: only the cutout "
                                         "albedo is alpha-tested, as MASK"
                            % (mm.get("name"), mode, base)))
            continue
        cutoff = mm.get("alphaCutoff", 0.5)
        orm = asset + "_cutout_orm.png"
        bound = (_image_uri(js, pbr.get("metallicRoughnessTexture")) == orm
                 and _image_uri(js, mm.get("occlusionTexture")) == orm)
        ok = 0.0 < cutoff < 1.0 and bound
        results.append(("PASS" if ok else "FAIL", tag,
                        "cutout material %r: MASK at %.2f on %s, %s bound%s"
                        % (mm.get("name"), cutoff, base, orm, "" if ok else
                           " -> want a cutoff between 0 and 1 and %s as "
                           "metallicRoughness and occlusion" % orm)))


def glb_json(path):
    with open(path, "rb") as fh:
        data = fh.read()
    magic, ver, length = struct.unpack_from("<III", data, 0)
    ok = (magic == 0x46546C67 and ver == 2 and length == len(data))
    off, js, nchunks = 12, None, 0
    while off < len(data):
        clen, ctype = struct.unpack_from("<II", data, off)
        off += 8
        chunk = data[off:off + clen]
        off += clen
        nchunks += 1
        if ctype == 0x4E4F534A:
            js = json.loads(chunk.decode("utf-8"))
    return js, {"header_ok": ok, "chunks": nchunks, "walk_ok": off == len(data)}


def check_plinth_mesh(results, tag, obj, plinth):
    """A plinth piece's imported mesh against its role (scripts/plinth_kit.py),
    in the exported glTF frame: nothing behind the mounting plane z = 0 (the
    post's x = 0 too), the pivot on that plane at the bottom centre of the
    width (the post's on its corner), and the role's bounds within
    plinth_kit.TOL. Blender's imported (x, y, z) is glTF's (x, -z, y)."""
    role = plinth_kit.role_of(plinth["role"])
    pts = [(v.co.x, v.co.z, -v.co.y) for v in obj.data.vertices]
    lo = [min(p[i] for p in pts) for i in range(3)]
    hi = [max(p[i] for p in pts) for i in range(3)]
    tol = plinth_kit.TOL
    behind = {tuple(round(c, 5) for c in p) for p in pts      # positions, not seams
              if p[2] < -tol or (role.corner and p[0] < -tol)}
    planes = "x = 0 or z = 0" if role.corner else "z = 0"
    results.append(("FAIL" if behind else "PASS", tag,
                    "%d vertices behind the mounting plane %s (deepest x %.4f, z %.4f)"
                    % (len(behind), planes, lo[0], lo[2]) if behind else
                    "nothing behind the mounting plane %s" % planes))
    if role.corner:
        off, where = (lo[0], lo[2]), "corner of the mounting planes: x min %.4f, z min %.4f"
    else:
        off, where = ((lo[0] + hi[0]) / 2.0, lo[2]), \
            "mounting plane at the bottom centre: x centre %.4f, z min %.4f"
    ok = max(abs(off[0]), abs(off[1]), abs(lo[1])) <= tol
    results.append(("PASS" if ok else "FAIL", tag, "pivot on the " + where % off))
    problems = plinth_kit.bounds_problems(role, lo, hi, plinth["sill"])
    span = "x %.3f..%.3f, y %.3f..%.3f, z %.3f..%.3f" % (lo[0], hi[0], lo[1], hi[1],
                                                           lo[2], hi[2])
    if problems:
        for problem in problems:
            results.append(("FAIL", tag, "bounds: %s" % problem))
    else:
        results.append(("PASS", tag, "bounds %s: the %s's within %.0f mm%s"
                        % (span, role.name, tol * 1000.0,
                           "" if plinth["sill"] is None else
                           " (sill %.3f)" % plinth["sill"])))


def check_shore_mesh(results, tag, obj):
    """A shore piece's imported mesh in the exported glTF frame: the shore
    line is z = 0 with the water at z < 0, y = 0 the ground at that edge.
    Its root lies on the line, centred on x = 0; nothing is landward of it;
    it reaches SHORE_LENGTH out; its feet end within model_facts.SHORE_FEET_Y.
    Blender's imported (x, y, z) is glTF's (x, -z, y)."""
    pts = [(v.co.x, v.co.z, -v.co.y) for v in obj.data.vertices]
    near = max(p[2] for p in pts)
    root = [p[0] for p in pts if p[2] > near - SHORE_ROOT]
    centre = (min(root) + max(root)) / 2.0
    results.append(("PASS" if abs(near) < 1e-3 else "FAIL", tag,
                    "root on the shore line, nothing landward: z max = %.4f" % near))
    results.append(("PASS" if abs(centre) < 1e-2 else "FAIL", tag,
                    "pivot at the middle of the root: x centre = %.3f" % centre))
    out = -min(p[2] for p in pts)
    ok = SHORE_LENGTH[0] - 1e-3 <= out <= SHORE_LENGTH[1] + 1e-3
    results.append(("PASS" if ok else "FAIL", tag, "reaches %.2f m out (%g to %g)"
                    % ((out,) + SHORE_LENGTH)))
    feet, (low, high) = min(p[1] for p in pts), model_facts.SHORE_FEET_Y
    results.append(("PASS" if low - 1e-3 <= feet <= high + 1e-3 else "FAIL", tag,
                    "piles end at y = %.3f (%g to %g)" % (feet, low, high)))


def check_tier(results, asset, adir, level, kind, hero, facts=None, plinth=None,
               cutout=None):
    tag = "LOD{}".format(level)
    path = os.path.join(adir, "export", "{}_lod{}.glb".format(asset, level))
    if not os.path.exists(path):
        required = kind in FOUR_TIERS or kind in VEHICLE_KINDS or kind in VEGETATION_KINDS \
            or level < 2
        results.append(("FAIL" if required else "SKIP", tag,
                        "export missing" if required else "optional tier absent"))
        return
    js, hdr = glb_json(path)
    results.append(("PASS" if hdr["header_ok"] and hdr["walk_ok"] else "FAIL", tag,
                    "GLB container: header_ok={header_ok} chunks={chunks} "
                    "walk_ok={walk_ok}".format(**hdr)))

    # Any class: a night-lit building's windows, or a lamp post's lit lamp
    # (props/lighting/), ships the same mask, binding and default-off factor.
    emission_name = asset + "_emission.png"
    what = "window emission" if kind == "building" else "emission"
    if os.path.isfile(os.path.join(adir, "export", emission_name)):
        bound = 0
        for index, material in enumerate(js.get("materials", [])):
            binding = material.get("emissiveTexture")
            if binding is None:
                continue
            bound += 1
            try:
                texture = js["textures"][binding["index"]]
                image = js["images"][texture["source"]]
                uv = "TEXCOORD_%d" % binding.get("texCoord", 0)
                primitives = [p for mesh in js["meshes"] for p in mesh["primitives"]
                              if p.get("material") == index]
                valid = (image.get("uri") == emission_name and "bufferView" not in image
                         and material.get("emissiveFactor", [0, 0, 0]) == [0, 0, 0]
                         and primitives and all(uv in p["attributes"] for p in primitives))
            except (KeyError, IndexError, TypeError):
                valid = False
            results.append(("PASS" if valid else "FAIL", tag,
                            "%s: external mask, UV binding, default off" % what
                            if valid else "invalid %s image/UV/default state" % what))
        if not bound:
            results.append(("FAIL", tag, "emission PNG exists but no emissiveTexture is bound"))

    normal_name = asset + "_normal.png"
    if os.path.isfile(os.path.join(adir, "export", normal_name)):
        # Every material carries the shared normal map: external, on a UV set
        # its primitives have, at scale 1 (strength lives in the texture). An
        # approved cutout's material has its own texture set and no normal.
        for index, material in enumerate(js.get("materials", [])):
            base = _image_uri(js, material.get("pbrMetallicRoughness", {})
                              .get("baseColorTexture"))
            want = normal_name
            if cutout and base and base.startswith(asset + model_facts.CUTOUT_ALBEDO):
                # a plant's cards carry their own (CLAUDE.md, Vegetation)
                want = asset + "_cutout_normal.png"
                if not os.path.isfile(os.path.join(adir, "export", want)):
                    continue
            binding = material.get("normalTexture")
            try:
                texture = js["textures"][binding["index"]]
                image = js["images"][texture["source"]]
                uv = "TEXCOORD_%d" % binding.get("texCoord", 0)
                primitives = [p for mesh in js["meshes"] for p in mesh["primitives"]
                              if p.get("material") == index]
                valid = (image.get("uri") == want and "bufferView" not in image
                         and abs(binding.get("scale", 1.0) - 1.0) < 1e-6
                         and primitives and all(uv in p["attributes"] for p in primitives))
            except (KeyError, IndexError, TypeError):
                valid = False
            results.append(("PASS" if valid else "FAIL", tag,
                            "normal map: external, UV binding, scale 1" if valid else
                            "%s exists but material %r does not bind it "
                            "correctly" % (want, material.get("name"))))

    bad = [i.get("name") for i in js.get("images", [])
           if "uri" in i and "bufferView" in i]
    embedded = [i.get("name") for i in js.get("images", [])
                if "uri" not in i and "bufferView" in i]
    # A binding to a texture that does not ship (a normal map a prop left
    # out, a renamed variant) is no texture at all in the consumer.
    unresolved = [i["uri"] for i in js.get("images", []) if "uri" in i
                  and not os.path.isfile(os.path.join(adir, "export", i["uri"]))]
    if unresolved:
        results.append(("FAIL", tag, "image uri does not resolve to a file in "
                                     "export/: %s" % unresolved))
    if bad:
        results.append(("FAIL", tag, "images carry both uri and bufferView: %s "
                                     "(Godot drops these)" % bad))
    elif embedded:
        results.append(("FAIL", tag, "images embedded rather than referenced: %s"
                        % embedded))
    else:
        results.append(("PASS", tag, "images referenced externally, uri only"))

    mats = js.get("materials", [])
    most = 1 if kind in VEHICLE_KINDS else 2
    results.append((("PASS" if 1 <= len(mats) <= most else "FAIL"), tag,
                    "material slots: %d" % len(mats)))
    if kind in VEGETATION_KINDS:
        names = sorted(m.get("name") for m in mats)
        want = sorted([asset, asset + "_cutout"])
        results.append(("PASS" if names == want else "FAIL", tag,
                        "plant materials %s%s" % (names, "" if names == want else
                                                  ", not the two %s" % want)))
        check_plant_tier(results, tag, path, kind, level, facts)
    for mm in mats:
        if mm.get("doubleSided", False):
            results.append(("FAIL", tag, "material %r is doubleSided" % mm.get("name")))
    check_alpha(results, tag, js, asset, cutout)

    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=path)
    objs = [o for o in bpy.data.objects if o not in before and o.type == 'MESH']
    if not objs:
        results.append(("FAIL", tag, "no mesh imported"))
        return
    obj = objs[0]
    if kind in VEGETATION_KINDS:
        # the card pairs are open by design and see-through: the closed-solid
        # and hidden-surface tests take the wood and fruit alone
        cards = opaque_only(obj)
        results.append(("PASS", tag, "%d card faces set aside for the closed-solid and "
                                     "hidden-surface tests (checked as pairs)" % cards))

    h = mesh_health(obj)
    results.append((("PASS" if h["manifold"] else "FAIL"), tag,
                    "manifold after welding seams: boundary={boundary_edges} "
                    "over2={edges_over_2_faces} loose_v={loose_verts} "
                    "loose_e={loose_edges} ({verts_as_stored} stored verts -> "
                    "{verts_welded} welded)".format(**h)))

    obj.data.calc_loop_triangles()
    tris = len(obj.data.loop_triangles)
    band = PIECE_BUDGETS.get(repo_path(adir), BUDGETS[(kind, hero)])[level]
    if plinth and plinth["role"]:
        band = (None, plinth_kit.role_of(plinth["role"]).ceiling)
    if band is None:
        results.append(("PASS", tag, "triangles: %d (no band for this tier)" % tris))
    elif tris > band[1]:
        results.append(("FAIL", tag, "triangles: %d, over the %d ceiling"
                                     % (tris, band[1])))
    elif band[0] is None:
        results.append(("PASS", tag, "triangles: %d (ceiling %d)" % (tris, band[1])))
    elif tris < band[0]:
        # Asymmetric on purpose. The ceiling is a real cost and holds; the floor
        # only says what an ordinary silhouette tends to need, and a simple
        # prop legitimately comes in under it. Failing that would invite
        # padding the tier with triangles that carry no shape, which is worse
        # than the shortfall — so it is a WARN the reviewer explains in
        # notes.md, not a defect to engineer away.
        results.append(("WARN", tag, "triangles: %d, under the %d floor (band "
                                     "%d-%d) — fine if the silhouette is simple, "
                                     "but say so in notes.md"
                        % (tris, band[0], band[0], band[1])))
    else:
        results.append(("PASS", tag,
                        "triangles: %d (band %d-%d)" % (tris, band[0], band[1])))

    zs = [v.co.z for v in obj.data.vertices]
    xs = [v.co.x for v in obj.data.vertices]
    ys = [v.co.y for v in obj.data.vertices]
    if kind == SHORE:
        check_shore_mesh(results, tag, obj)
    else:
        results.append((("PASS" if abs(min(zs)) < 1e-3 else "FAIL"), tag,
                        "pivot at ground: min z = %.4f" % min(zs)))
    if kind in VEGETATION_KINDS and level == 0:
        low = [(x, y) for x, y, z in zip(xs, ys, zs) if z < model_facts.STEM_Y]
        far = max((math.hypot(x, y) for x, y in low), default=None)
        ok = far is not None and far < 1.0
        results.append(("PASS" if ok else "FAIL", tag,
                        "stem base on the ground at the pivot: %d wood vertices below %.2f m, "
                        "the farthest %.3f m from it" % (len(low), model_facts.STEM_Y, far)
                        if far is not None else "no wood on the ground at the pivot"))
    if kind in ("building", YARD, SHOP_YARD, CEMETERY):
        cx, cy = (min(xs) + max(xs)) / 2.0, (min(ys) + max(ys)) / 2.0
        results.append((("PASS" if abs(cx) < 1e-2 and abs(cy) < 1e-2 else "FAIL"), tag,
                        "pivot centred on footprint: centre = (%.3f, %.3f)" % (cx, cy)))
    if plinth and plinth["role"]:
        check_plinth_mesh(results, tag, obj, plinth)

    hs = hidden_surface(obj)
    if kind in VEHICLE_KINDS and vehicle_ids.CLASSES[VEHICLE_KINDS[kind]]["load"]:
        hs = hidden_without_load(path) or hs
    n, frac = hs["hidden_tris"], hs["hidden_tris"] / max(1, hs["total_tris"])
    status = "PASS"
    if frac >= HIDDEN_FAIL[0] and n >= HIDDEN_FAIL[1]:
        status = "FAIL"
    elif frac >= HIDDEN_WARN[0] and n >= HIDDEN_WARN[1]:
        status = "WARN"
    results.append((status, tag,
                    "interior geometry: %d/%d triangles hidden (%.1f%%), "
                    "%.1f m2 of it vertical; largest hidden faces at %s%s"
                    % (n, hs["total_tris"], frac * 100.0,
                       hs["hidden_vertical_area_m2"],
                       [c for _, c in hs["largest_hidden"][:3]],
                       "; %d more that only the load (R %d) covers are not counted against "
                       "the vehicle, which is tested with its load hidden"
                       % (hs["load_only"], vehicle_ids.PART_LOAD) if "load_only" in hs
                       else "")))

    if kind in ("building", PLINTH) and (facts or {}).get("doors"):
        bvh = asset_build.mesh_bvh(obj)
        check_door_floors(results, tag, bvh, facts)
        if level == 0:
            check_door_thresholds(results, tag, bvh, facts)

    d = obj.data
    bpy.data.objects.remove(obj, do_unlink=True)
    if d.users == 0:
        bpy.data.meshes.remove(d)


# ================================================================ plants
def opaque_only(obj):
    """Delete *obj*'s card faces (its <name>_cutout material's), in place,
    so the mesh tests see the wood and fruit alone; returns how many."""
    slots = [i for i, ms in enumerate(obj.material_slots)
             if ms.material and ms.material.name.split(".")[0].endswith("_cutout")]
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    gone = [f for f in bm.faces if f.material_index in slots]
    bmesh.ops.delete(bm, geom=gone, context='FACES')
    bm.to_mesh(obj.data)
    bm.free()
    obj.data.update()
    return len(gone)


def check_plant_tier(results, tag, path, kind, level, facts):
    """One plant tier's accessors (CLAUDE.md, Vegetation; wind version 1):
    the attributes POSITION, NORMAL, TEXCOORD_0, TEXCOORD_1 and COLOR_0
    and nothing else but TANGENT; COLOR_0 within 0..1, grey on the cards
    and about OCCLUSION there; TEXCOORD_1 within 0..1 and its V (flutter)
    0 on every opaque face, which is the V flip read back from the
    accessor; every card face paired back to back PAIR_GAP apart, culled
    from behind (no doubleSided, checked with the materials)."""
    import numpy as np
    try:
        t = model_facts.plant_tier(path)
    except (OSError, ValueError, KeyError, IndexError) as exc:
        results.append(("FAIL", tag, "plant tier unreadable: %s" % exc))
        return
    attrs = t["attributes"]
    missing = [a for a in model_facts.VEGETATION_ATTRIBUTES if a not in attrs]
    extra = sorted(attrs - set(model_facts.VEGETATION_ATTRIBUTES)
                   - set(model_facts.VEGETATION_OPTIONAL))
    results.append(("PASS" if not missing and not extra else "FAIL", tag,
                    "wind version 1 attributes %s%s%s" % (
                        ", ".join(sorted(attrs)),
                        "; missing %s" % missing if missing else "",
                        "; not allowed %s" % extra if extra else "")))
    if missing:
        return
    cut, opq = t["cutout"], t["opaque"]
    col = np.concatenate([cut["colour"], opq["colour"]])
    uv1 = np.concatenate([cut["uv1"], opq["uv1"]])
    ok = bool(len(col)) and col.min() >= -1e-6 and col.max() <= 1 + 1e-6 \
        and uv1.min() >= -1e-6 and uv1.max() <= 1 + 1e-6
    results.append(("PASS" if ok else "FAIL", tag,
                    "COLOR_0 %.3f..%.3f, TEXCOORD_1 %.3f..%.3f: within 0..1"
                    % (col.min(), col.max(), uv1.min(), uv1.max())))
    if len(cut["colour"]):
        rgb = cut["colour"][:, :3]
        grey = float(np.abs(rgb - rgb.mean(axis=1, keepdims=True)).max())
        lo, hi = float(rgb.min()), float(rgb.max())
        good = grey < 2.5 / 255 and lo >= 0.5 and hi <= 1.0 + 1e-6
        results.append(("PASS" if good else "WARN", tag,
                        "card occlusion (COLOR_0 RGB) grey %.3f..%.3f, mean %.3f%s"
                        % (lo, hi, float(rgb.mean()),
                           "" if good else " -> want grey, about 0.6..1.0")))
        sway = cut["colour"][:, 3]
        results.append(("PASS", tag, "sway weight (COLOR_0 A) on cards %.3f..%.3f, on wood "
                                     "%.3f..%.3f; branch phase %.3f..%.3f"
                        % (sway.min(), sway.max(),
                           opq["colour"][:, 3].min() if len(opq["colour"]) else 0.0,
                           opq["colour"][:, 3].max() if len(opq["colour"]) else 0.0,
                           uv1[:, 0].min(), uv1[:, 0].max())))
    flat = float(np.abs(opq["uv1"][:, 1]).max()) if len(opq["uv1"]) else 0.0
    leaf = float(cut["uv1"][:, 1].max()) if len(cut["uv1"]) else 0.0
    results.append(("PASS" if flat < 1e-4 else "FAIL", tag,
                    "TEXCOORD_1 V read back from the accessor: flutter %.4f at most on wood and "
                    "fruit (0 wanted: the 1 - v authoring holds), up to %.3f on cards"
                    % (flat, leaf)))
    if level == 0 and len(opq["colour"]):
        base = opq["colour"][opq["position"][:, 1] < model_facts.STEM_Y, 3]
        if len(base):
            results.append(("PASS" if base.max() <= 0.02 else "WARN", tag,
                            "sway weight at the stem base %.3f (0 wanted)" % base.max()))
    faces = model_facts.card_faces(cut)
    pairs, unpaired = model_facts.card_pairs(faces)
    results.append(("PASS" if faces and not unpaired else "FAIL", tag,
                    "card pairs: %d pairs of coincident opposite faces %.1f mm apart%s"
                    % (len(pairs), model_facts.PAIR_GAP * 1000.0,
                       "" if not unpaired else "; %d faces unpaired" % len(unpaired))))


def check_plant_bounds(results, asset, adir, kind):
    """Every tier's plan bounds within LOD0's grown VEGETATION_GROWTH about
    LOD0's plan centre, and its lowest point on the ground (CLAUDE.md,
    Vegetation, Frame, pivot and tiers)."""
    edir = os.path.join(adir, "export")
    levels = range(len(BUDGETS[(kind, False)]))
    paths = [os.path.join(edir, "%s_lod%d.glb" % (asset, lv)) for lv in levels]
    if not all(os.path.isfile(p) for p in paths):
        return                      # already reported by check_tier
    stats = [model_facts.glb_stats(p) for p in paths]
    lo0, hi0 = stats[0]["min"], stats[0]["max"]
    for lv, st in enumerate(stats[1:], 1):
        bad = []
        for i in (0, 2):
            c, half = (lo0[i] + hi0[i]) / 2.0, (hi0[i] - lo0[i]) / 2.0 * (1 + VEGETATION_GROWTH)
            if st["min"][i] < c - half - 1e-4 or st["max"][i] > c + half + 1e-4:
                bad.append("xyz"[i])
        results.append(("FAIL" if bad else "PASS", "LOD%d" % lv,
                        "plan bounds x %.3f..%.3f, z %.3f..%.3f %s LOD0's grown %d %%"
                        % (st["min"][0], st["max"][0], st["min"][2], st["max"][2],
                           "leave" if bad else "within", round(VEGETATION_GROWTH * 100))))


def check_plant_cells(results, asset, edir, cutoff, cells):
    """Each cutout cell's alpha-tested coverage at mips 0..CUTOUT_MIPS, the
    cell box-filtered on its own (no texel of another cell mixed in, as the
    consumer's per-cell mips make it) and sampled bilinearly, printed for
    the mip review, with the cell's measured mean colour (linear), so the
    far-view cell's reads beside the others'."""
    import numpy as np
    from PIL import Image
    names = sorted(f for f in os.listdir(edir) if f.startswith(asset + model_facts.CUTOUT_ALBEDO))
    if not names:
        return
    a = np.asarray(Image.open(os.path.join(edir, names[0])).convert("RGBA"), np.float64)[..., 3] / 255
    for c in cells:
        if c.get("material") != "cutout":
            continue
        x, y, w, h = c["rect_px"]
        block = a[y:y + h, x:x + w]
        cov = []
        for level in range(CUTOUT_MIPS + 1):
            b = 2 ** level
            hh, ww = block.shape[0] // b, block.shape[1] // b
            if hh < 1 or ww < 1:
                break
            m = block[:hh * b, :ww * b].reshape(hh, b, ww, b).mean(axis=(1, 3))
            cov.append("%.0f%%" % (100.0 * float((_bilinear(m, 4) >= cutoff).mean())))
        results.append(("PASS", "cells", "%s (%s) %dx%d, mean rgb %s: coverage per mip %s"
                        % (c["id"], c["role"], w, h, c["mean_rgb"], " ".join(cov))))


def check_textures(results, asset, adir, kind, hero, cutout=None):
    try:
        from PIL import Image
    except ImportError:
        results.append(("MANUAL", "tex", "Pillow unavailable; texture format "
                                         "unchecked"))
        return
    edir = os.path.join(adir, "export")
    pngs = sorted(f for f in os.listdir(edir) if f.lower().endswith(".png"))
    if not pngs:
        results.append(("FAIL", "tex", "no textures in export/"))
        return
    cap = TEX_MAX[(kind, hero)]
    for name in pngs:
        im = Image.open(os.path.join(edir, name))
        w, h = im.size
        issues = []
        if cutout and name.startswith(asset + model_facts.CUTOUT_ALBEDO):
            if im.mode != "RGBA":
                issues.append("mode=%s: a cutout albedo is RGBA" % im.mode)
        elif im.mode not in ("RGB", "L"):
            issues.append("mode=%s (alpha or non-8-bit)" % im.mode)
        if w != h:
            issues.append("not square (%dx%d)" % (w, h))
        if not _pot(w) or not _pot(h):
            issues.append("not power-of-two")
        if w > cap:
            issues.append("%d exceeds the %d cap" % (w, cap))
        elif kind == PLINTH and w not in PLINTH_TEX:
            issues.append("a plinth kit's sheet is 512 or 1024, not %d" % w)
        elif kind in VEGETATION_KINDS:
            which = "cutout" if name.startswith(asset + "_cutout_") else "opaque"
            want = VEGETATION_CUTOUT if which == "cutout" else \
                VEGETATION_OPAQUE[VEGETATION_KINDS[kind]]
            if w != want:
                issues.append("a %s's %s atlas is %d, not %d"
                              % (VEGETATION_KINDS[kind], which, want, w))
        results.append((("PASS" if not issues else "FAIL"), "tex",
                        "%s: %dx%d %s%s" % (name, w, h, im.mode,
                                            "" if not issues else " -> " + "; ".join(issues))))
    if not any(("_orm" in p) for p in pngs):
        results.append(("FAIL", "tex", "no ORM texture present"))
    if cutout:
        check_cutout(results, asset, edir, pngs, Image)
    check_normal(results, asset, edir, pngs, kind, Image)
    if kind in VEGETATION_KINDS:
        for role in ("_orm.png", "_normal.png", "_cutout_orm.png", "_cutout_normal.png"):
            if asset + role not in pngs:
                results.append(("FAIL", "tex", "no %s%s: a plant carries albedo, ORM and a "
                                               "normal map on both materials" % (asset, role)))
        check_normal(results, asset, edir, pngs, kind, Image, suffix="_cutout_normal.png")
    if kind not in VEHICLE_KINDS:       # a vehicle's emission holds lamps too:
        check_glazing(results, asset, edir, pngs, Image)   # vehicle_checks measures its glass
    results.append(("MANUAL", "tex", "colour space (albedo sRGB, ORM/normal "
                                     "linear) is set in Blender, not readable "
                                     "from the PNG"))


def _bilinear(m, f):
    """*m*, a tiling texture, sampled bilinearly (wrapping) at *f* points per
    texel and axis, as a GPU samples one mip level."""
    import numpy as np
    n, w = m.shape
    out = []
    for size in (n, w):
        c = (np.arange(size * f) + 0.5) / f - 0.5
        i0 = np.floor(c).astype(int)
        out.append((i0 % size, (i0 + 1) % size, c - i0))
    (r0, r1, ty), (c0, c1, tx) = out
    ty, tx = ty[:, None], tx[None, :]
    return (m[r0][:, c0] * (1 - ty) * (1 - tx) + m[r1][:, c0] * ty * (1 - tx)
            + m[r0][:, c1] * (1 - ty) * tx + m[r1][:, c1] * ty * tx)


def check_cutout(results, asset, edir, pngs, Image):
    """An approved cutout's texture set: its ORM present, every cutout
    albedo with one alpha (variants change colour, not the pattern), the
    colour under the holes padded from what stays (no dark fringe where a
    filter mixes the two), and the alpha-tested coverage at mips 0 to
    CUTOUT_MIPS of a box-filtered chain, each level sampled bilinearly as
    a consumer's plain alpha test samples it, printed for the mip review
    CLAUDE.md asks for."""
    import numpy as np
    prefix = asset + model_facts.CUTOUT_ALBEDO
    names = [p for p in pngs if p.startswith(prefix)]
    if not names:
        # the approval permits a cutout, it does not require one (a fence's
        # post is opaque); a tier sampling a missing file fails its image check
        results.append(("PASS", "cutout", "no %s*.png: the asset is opaque" % prefix))
        return
    if asset + "_cutout_orm.png" not in pngs:
        results.append(("FAIL", "cutout", "no %s_cutout_orm.png" % asset))
    alphas = []
    for name in names:
        im = np.asarray(Image.open(os.path.join(edir, name)).convert("RGBA"), np.float64) / 255
        a = im[..., 3]
        alphas.append(a)
        lum = im[..., :3] @ np.array([0.2126, 0.7152, 0.0722])
        kept, holes = a >= 0.5, a < 0.5
        if not kept.any() or not holes.any():
            results.append(("FAIL", "cutout", "%s: alpha keeps %s" % (
                name, "nothing" if not kept.any() else "everything")))
            continue
        k, h = float(lum[kept].mean()), float(lum[holes].mean())
        ok = abs(h - k) <= 0.25 * max(k, 0.02)
        results.append(("PASS" if ok else "WARN", "cutout",
                         "%s: colour under the holes %.3f, kept %.3f%s"
                         % (name, h, k, "" if ok else
                            " -> pad the holes from the kept texels")))
    if any(a.shape != alphas[0].shape or np.abs(a - alphas[0]).max() > 1.5 / 255
           for a in alphas[1:]):
        results.append(("FAIL", "cutout", "the cutout albedos' alpha differs between "
                                          "variants"))
    a = alphas[0]
    # the cutoff LOD0 exports (glTF's 0.5 when the file leaves it out)
    cutoff = asset_build.CUTOFF
    lod0 = os.path.join(edir, "%s_lod0.glb" % asset)
    if os.path.isfile(lod0):
        for mm in (model_facts.glb_json(lod0) or {}).get("materials", []):
            if mm.get("alphaMode") == "MASK":
                cutoff = mm.get("alphaCutoff", 0.5)
    cov = []
    for level in range(CUTOUT_MIPS + 1):
        b = 2 ** level
        if a.shape[0] % b or a.shape[1] % b:
            break
        m = a.reshape(a.shape[0] // b, b, a.shape[1] // b, b).mean(axis=(1, 3))
        cov.append("mip %d %.0f%%" % (level, 100.0 * float(
            (_bilinear(m, 4) >= cutoff).mean())))
    results.append(("PASS", "cutout", "mean alpha %.3f; area kept by the alpha test at "
                    "%.2f, each mip sampled bilinearly: %s"
                    % (float(a.mean()), cutoff, ", ".join(cov))))
    results.append(("MANUAL", "cutout", "mip coverage reviewed at the switch distances, "
                                        "face-on and grazing (review_atlas_mips.py), "
                                        "and recorded in notes.md"))


def check_normal(results, asset, edir, pngs, kind, Image, suffix="_normal.png"):
    """A building needs a normal map; when there is one, check its encoding
    (*suffix*: a plant's cutout normal map is checked the same way).

    Decoded vectors should be unit length and face out of the surface. This
    cannot tell OpenGL from DirectX green (both are valid unit vectors), so
    that stays a MANUAL item for the render review.
    """
    name = asset + suffix
    if name not in pngs:
        if suffix != "_normal.png":
            return
        if kind == "building":
            results.append(("WARN", "tex", "no %s: CLAUDE.md requires a normal map "
                                           "for buildings" % name))
        elif kind == PLINTH:
            results.append(("FAIL", "tex", "no %s: a plinth piece ships its kit's "
                                           "normal map" % name))
        return
    import numpy as np
    n = np.asarray(Image.open(os.path.join(edir, name)).convert("RGB"),
                   np.float32) / 127.5 - 1.0
    length = np.linalg.norm(n, axis=-1)
    unit = float(np.mean(np.abs(length - 1.0) < 0.05))
    outward = float(np.mean(n[..., 2] > 0.0))
    ok = unit > 0.99 and outward > 0.999
    results.append(("PASS" if ok else "FAIL", "tex",
                    "%s: %.1f%% unit length, %.2f%% facing out, mean z %.3f"
                    % ("normal map" if suffix == "_normal.png" else name,
                       100 * unit, 100 * outward, float(n[..., 2].mean()))))
    results.append(("MANUAL", "tex", "normal map is OpenGL (+Y green up): "
                                     "check a lit render that laps and seams "
                                     "read as raised, not dented"))


def check_glazing(results, asset, edir, pngs, Image):
    """Measure the albedo over the emission mask against Style Direction.

    The emission PNG is the candidate-glazing mask, so it doubles as a free
    glass selector: no atlas layout knowledge is needed. Seen from outside a
    window is mostly the unlit room behind it, and the sky reflection is the
    renderer's job, so a pane brighter than its own casing is the symptom
    that base colour is double-counting the sky.

    This measures value only. It cannot see roughness bindings, whether a
    fixed sky gradient was baked across the pane, or whether the mask covers
    the right pixels.
    """
    import numpy as np

    mask_name = asset + "_emission.png"
    if mask_name not in pngs:
        return
    emit = np.array(Image.open(os.path.join(edir, mask_name)).convert("RGB")).astype(np.int16)
    lit = emit.max(axis=-1) > 0
    # Candidate glazing is written neutral grey: each pane at its own level
    # with a lamp's glow (glazing.night_rooms), never below about a fifth.
    # A luminous fixture that is not a window -- a lit sign, a lamp bowl --
    # carries its own colour, and measuring it against the glazing band would
    # be meaningless, so it is reported separately instead. CLAUDE.md's Output
    # Contract allows such fixtures when the brief calls for them.
    neutral = (emit.max(axis=-1) - emit.min(axis=-1)) <= 24
    glass = (emit[..., 0] > 40) & neutral
    # Shrink by a pixel: a pane's anti-aliased edge (supersampled coverage)
    # still counts as glazing, but its albedo mixes in the frame's.
    mask = glass.copy()
    mask[1:, :] &= glass[:-1, :]
    mask[:-1, :] &= glass[1:, :]
    mask[:, 1:] &= glass[:, :-1]
    mask[:, :-1] &= glass[:, 1:]
    # only colour marks a fixture; grey at any level is glazing
    fixture = lit & ~neutral
    if fixture.any():
        results.append(("MANUAL", "glazing",
                        "%d mask pixels are coloured luminous fixtures, not "
                        "glazing; their regions and control scope belong in "
                        "notes.md" % int(fixture.sum())))
    if not mask.any():
        results.append(("FAIL" if not lit.any() else "MANUAL", "glazing",
                        "emission mask is empty" if not lit.any() else
                        "emission mask holds no neutral glazing to measure"))
        return
    for name in pngs:
        if "_albedo" not in name:
            continue
        im = np.array(Image.open(os.path.join(edir, name)).convert("RGB"))
        if im.shape[:2] != mask.shape:
            continue
        glass = im[mask].astype(np.float32)
        rest = im[~mask].astype(np.float32)
        mean = glass.mean()
        lin = (mean / 255.0) ** 2.2
        trim = float(np.percentile(rest, 99.0)) or 1.0
        issues = []
        if not 40.0 <= mean <= 78.0:
            issues.append("mean sRGB %.0f outside the 45-70 band" % mean)
        if mean > trim:
            issues.append("brighter than the trim around it (%.0f vs %.0f)"
                          % (mean, trim))
        results.append((("PASS" if not issues else "FAIL"), "glazing",
                        "%s: glass sRGB %.0f, linear %.3f, %.2fx trim%s"
                        % (name, mean, lin, mean / trim,
                           "" if not issues else " -> " + "; ".join(issues))))
    results.append(("MANUAL", "glazing", "glazing painted with scripts/glazing.py "
                                         "(or a brief-driven exception recorded "
                                         "in notes.md); no baked sky gradient"))


def check_notes(results, adir, kind):
    """Check notes.md's ## sections against the schema, not their prose.

    The failure this catches is a note growing a second section about a
    surface the note already described — typically a dated revision appended
    instead of an edit — after which the reader has to guess which of the two
    is the asset as it now stands.
    """
    path = os.path.join(adir, "notes.md")
    if not os.path.exists(path):
        return                      # already reported by the file check
    found, fence = [], False
    with open(path, encoding="utf-8") as fh:
        for line in fh:
            if line.startswith("```"):
                fence = not fence
            elif not fence and line.startswith("## "):
                found.append(line[3:].strip())

    family = ("building" if kind == "building" else
              "vehicle" if kind in VEHICLE_KINDS else
              "vegetation" if kind in VEGETATION_KINDS else "prop")
    order = (VEHICLE_NOTES_ORDER if family == "vehicle" else
             VEGETATION_NOTES_ORDER if family == "vegetation" else NOTES_ORDER)
    required = NOTES_REQUIRED[family]
    if kind == PLINTH:
        # a glazed piece adds its glazing and night lighting, in their places
        try:
            glazed = plinth_kit.role_of(plinth_kit.split_name(
                os.path.basename(os.path.abspath(adir).rstrip("/")))[1]).glazed
        except ValueError:
            glazed = False          # the name is reported by validate()
        if glazed:
            required = tuple(s for s in order if s in required or s in PLINTH_NIGHT)
    missing = [s for s in required if s not in found]
    if missing:
        results.append(("FAIL", "notes", "missing required section%s: %s"
                        % ("" if len(missing) == 1 else "s", ", ".join(missing))))

    for head in found:
        if head in order:
            continue
        # A dated or qualified revision heading keeps the section name it
        # supersedes, so name that section rather than only rejecting the line.
        owner = next((s for s in order if head.startswith(s)), None)
        results.append(("FAIL", "notes", "unrecognised section %r; %s" % (
            head, "fold it into %r" % owner if owner else
            "asset-specific material belongs in a ### subsection")))

    for head in dict.fromkeys(found):
        if found.count(head) > 1:
            results.append(("FAIL", "notes", "section %r appears %d times; the "
                            "notes describe current state once"
                            % (head, found.count(head))))

    known = [s for s in found if s in order]
    ranks = [order.index(s) for s in known]
    out = next((known[i] for i in range(1, len(ranks))
                if ranks[i] < ranks[i - 1]), None)
    if out:
        results.append(("WARN", "notes", "sections out of schema order, first "
                                         "at %r" % out))
    if not missing and out is None and len(set(found)) == len(found) \
            and all(s in order for s in found):
        results.append(("PASS", "notes", "notes.md sections complete, unique "
                                         "and in order"))


def check_plinth_doors(results, doc, role):
    """A plinth piece's doors entries against its role's (plinth_kit.ROLES):
    none, or one of the role's kind, main only on the street door, which
    stands on a sill of at least plinth_kit.DOOR_SILL_MIN; the garage's
    floor_y_m is its floor slab's top, plinth_kit.GARAGE_SLAB_TOP."""
    r = plinth_kit.role_of(role)
    doors = doc["doors"]
    problems = []
    if r.door is None:
        if doors:
            problems.append("the %s states %d doors, and has none" % (r.name, len(doors)))
    elif len(doors) != 1:
        problems.append("the %s states %d doors, not one %s door"
                        % (r.name, len(doors), r.door))
    else:
        d = doors[0]
        if d["kind"] != r.door or d["main"] != r.main:
            problems.append("the %s's door %r is %s%s, not %s%s"
                            % (r.name, d["id"], d["kind"], " main" if d["main"] else "",
                               r.door, " main" if r.main else ""))
        if r.name == "door" and d["floor_y_m"] < plinth_kit.DOOR_SILL_MIN - plinth_kit.TOL:
            problems.append("the door's floor_y_m %.3f, its sill, is under the %.2f "
                            "minimum" % (d["floor_y_m"], plinth_kit.DOOR_SILL_MIN))
        if r.name == "garage" and \
                abs(d["floor_y_m"] - plinth_kit.GARAGE_SLAB_TOP) > plinth_kit.TOL:
            problems.append("the garage's floor_y_m %.3f is not its floor slab's top, "
                            "%.3f" % (d["floor_y_m"], plinth_kit.GARAGE_SLAB_TOP))
    for problem in problems:
        results.append(("FAIL", "facts", problem))
    if not problems:
        results.append(("PASS", "facts", "doors match the %s: %s" % (r.name, (
            "%s %s%s, floor_y_m %.3f" % (doors[0]["id"], doors[0]["kind"],
                                         " main" if doors[0]["main"] else "",
                                         doors[0]["floor_y_m"])) if doors else "none")))


def check_facts(results, asset, adir, hero, kind=None, role=None):
    """The facts sidecar (scripts/model_facts.py) against the files it names.

    Decides only what a file can: the schema, the hashes, the tiers' triangle
    counts and bounds, one main door and that an entrance where there are
    doors, each door's kind one of DOOR_KINDS, doors on the footprint, each
    door's floor_y_m and storey well formed, storeys lowest first, and any
    passages well formed with their mouths and far ends inside the bounds.
    A door whose floor_y_m is more than model_facts.STOREY_WARN from its
    storey's is a WARN; a door that opens to no listed storey is printed.
    Whether a door, its kind, a passage or a storey is what the building has
    stays with the build.py's facts() and its reviewer; whether a door's
    floor is the mesh's is check_door_thresholds()'.
    """
    path = model_facts.sidecar_path(adir, asset)
    problems = model_facts.check_file(path, plinth=(kind == PLINTH),
                                      shore=(kind == SHORE))
    if not problems:
        with open(path, encoding="utf-8") as fh:
            doc = json.load(fh)
        if doc["hero"] != hero:
            problems.append("hero is %s, the validator was run with hero %s"
                            % (doc["hero"], hero))
        if doc["name"] != asset:
            problems.append("name is %r" % doc["name"])
    for problem in problems:
        results.append(("FAIL", "facts", problem))
    if not problems:
        def count(n, what):
            return "%d %s%s" % (n, what, "" if n == 1 else "s")
        parts = ["schema", "hashes", "tiers", "footprint",
                 count(len(doc["doors"]), "door")]
        if "passages" in doc:
            parts.append(count(len(doc["passages"]), "passage"))
        results.append(("PASS", "facts", "%s: %s and %s consistent"
                        % (os.path.basename(path), ", ".join(parts[:-1]),
                           parts[-1])))
        storeys = doc["storeys"]
        for d in doc["doors"]:
            if d["storey"] is not None:
                gap = d["floor_y_m"] - storeys[d["storey"]]["floor_y_m"]
                if abs(gap) > model_facts.STOREY_WARN:
                    results.append(("WARN", "facts", "door %r: floor_y_m %.3f is %.3f m "
                                                     "from storey %d's floor %.3f"
                                    % (d["id"], d["floor_y_m"], gap, d["storey"],
                                       storeys[d["storey"]]["floor_y_m"])))
        loose = ["%s at %.3f" % (d["id"], d["floor_y_m"])
                 for d in doc["doors"] if d["storey"] is None]
        if loose and storeys:
            results.append(("MANUAL", "facts", "door%s opening to no listed storey: %s"
                            % ("" if len(loose) == 1 else "s", ", ".join(loose))))
        if doc["source"]["dirty"]:
            results.append(("WARN", "facts", "source.dirty is true: rewrite the "
                                             "sidecar from a committed tree "
                                             "(build.py -- facts)"))
        if kind in VEGETATION_KINDS:
            v = doc.get("vegetation")
            if not isinstance(v, dict) or v.get("kind") != VEGETATION_KINDS[kind]:
                results.append(("FAIL", "facts", "a %s's sidecar carries a vegetation block of "
                                                 "kind %r" % (kind, VEGETATION_KINDS[kind])))
                return
            results.append(("PASS", "facts", "vegetation block measured again from the files: "
                                             "%s %.2f m, crown %.2f x %.2f m from %.2f m, %d stems "
                                             "(r %.3f, spread %.3f m), %d cells, cutoff %.2f "
                                             "(the cutout block's), card pairs %s, fruit %s, "
                                             "switches %s px"
                            % (v["kind"], v["height_m"], v["crown"]["width_x_m"],
                               v["crown"]["width_z_m"], v["crown"]["base_y_m"],
                               v["stem"]["count"], v["stem"]["radius_m"],
                               v["stem"]["spread_radius_m"], len(v["cells"]),
                               v["alpha_cutoff"], [c["pairs"] for c in v["cards"]],
                               ["%s %d" % (f["representation"], f["count"])
                                for f in v["fruit"]["tiers"]],
                               [t["switch_px"] for t in v["tiers"]])))
            check_plant_cells(results, asset, adir and os.path.join(adir, "export"),
                              v["alpha_cutoff"], v["cells"])
            results.append(("MANUAL", "facts", "the vegetation block (cells, keeps, switches) and "
                                               "the stems' footprint describe the plant as built"))
            return
        if kind in (SHOP_YARD, CEMETERY) and doc["doors"]:
            results.append(("FAIL", "facts", "a %s piece lists no doors, not %d"
                            % (kind[5:].replace("_", " "), len(doc["doors"]))))
        if kind in (YARD, SHOP_YARD, CEMETERY):
            if doc["storeys"] or doc["dwellings"] != 0:
                results.append(("FAIL", "facts", "a %s piece lists no storeys and no "
                                                 "dwellings, not %d and %r"
                                % (kind[5:].replace("_", " "), len(doc["storeys"]),
                                   doc["dwellings"])))
            results.append(("MANUAL", "facts", "%sthe footprint (the ground-contact "
                                               "outline) describe the piece as built"
                            % ("the doors, " if doc["doors"] else "")))
            return
        if kind == SHORE:
            results.append(("MANUAL", "facts", "the footprint (the deck's plan outline) "
                                               "describes the piece as built"))
            return
        if kind == PLINTH:
            if role:
                check_plinth_doors(results, doc, role)
            results.append(("MANUAL", "facts", "%sthe footprint (the plan outline "
                                               "at ground level) describe the "
                                               "piece as built"
                            % ("the door's position and size, " if doc["doors"]
                               else "")))
            return
        doors = ("doors and their kinds, the main door, " if doc["doors"]
                 else "no doors (so no main door), ")
        results.append(("MANUAL", "facts", "%s%sfootprint, storeys and "
                                           "dwellings describe the building as "
                                           "built"
                        % (doors, "passages, " if "passages" in doc else "")))


def check_plan_bounds(results, asset, adir, kind):
    """Every tier's plan bounds against LOD0's, for every prop class: a
    prop's pivot is its attachment point rather than the plan's centre, so
    the building check (pivot centred on the footprint) cannot see a tier
    that lost an overhang or a foot, and a boundary piece's plan rectangle
    is the consumer's obstacle. asset_build's build_all() already refuses
    such a tier; this checks the files that ship. Tiers that are absent and
    optional are skipped; a missing required tier is check_tier's FAIL."""
    edir = os.path.join(adir, "export")
    levels = range(len(BUDGETS[(kind, False)]))
    paths = [os.path.join(edir, "%s_lod%d.glb" % (asset, lv)) for lv in levels]
    if not os.path.isfile(paths[0]):
        return                      # already reported by check_tier
    if kind in FOUR_TIERS and not all(os.path.isfile(p) for p in paths):
        return                      # already reported by check_tier
    stats = [model_facts.glb_stats(p) if os.path.isfile(p) else None for p in paths]
    ref = stats[0]
    for lv, s in enumerate(stats[1:], 1):
        if s is None:
            continue
        off = [abs(s[k][i] - ref[k][i]) for k in ("min", "max") for i in (0, 2)]
        results.append(("PASS" if max(off) < 1e-3 else "FAIL", "LOD%d" % lv,
                        "plan bounds x %.3f..%.3f, z %.3f..%.3f%s"
                        % (s["min"][0], s["max"][0], s["min"][2], s["max"][2],
                           "" if max(off) < 1e-3 else ", not LOD0's")))
        if kind == SHORE:
            gap = abs(s["min"][1] - ref["min"][1])
            results.append(("PASS" if gap < 1e-3 else "FAIL", "LOD%d" % lv,
                            "piles end at y %.3f%s" % (s["min"][1], "" if gap < 1e-3
                                                       else ", not LOD0's")))


def plinth_piece(results, asset, adir, facts):
    """{"role", "sill"} of a plinth piece for check_tier(), reporting its
    name, any tier besides LOD0 and a glazed role's missing emission mask.
    role is None for a name with no role (a FAIL); sill is the door's
    floor_y_m from the sidecar, plinth_kit.DOOR_SILL where it is unreadable
    (a WARN), and None for every other role."""
    try:
        kit, role = plinth_kit.split_name(asset)
    except ValueError as exc:
        results.append(("FAIL", "name", str(exc)))
        return {"role": None, "sill": None}
    results.append(("PASS", "name", "kit %r, role %r" % (kit, role)))
    edir = os.path.join(adir, "export")
    names = os.listdir(edir) if os.path.isdir(edir) else []
    extra = sorted(n for n in names if n.startswith(asset + "_lod") and
                   n.endswith(".glb") and n != asset + "_lod0.glb")
    if extra:
        results.append(("FAIL", "tiers", "a plinth piece ships LOD0 only; also "
                                         "present: %s" % ", ".join(extra)))
    r = plinth_kit.role_of(role)
    lit = (asset + "_emission.png") in names
    if r.glazed and not lit:
        results.append(("WARN", "tex", "no %s_emission.png on the glazed %s: glazing "
                                       "is night-lit by default, or notes.md "
                                       "records the reason" % (asset, role)))
    elif r.glazed is False and lit:
        results.append(("WARN", "tex", "an emission mask on the %s, a role without "
                                       "glass: its luminous regions belong in "
                                       "notes.md" % role))
    sill = None
    if role == "door":
        doors = (facts or {}).get("doors") or []
        floor = doors[0].get("floor_y_m") if len(doors) == 1 else None
        if isinstance(floor, (int, float)) and not isinstance(floor, bool):
            sill = float(floor)
        else:
            sill = plinth_kit.DOOR_SILL
            results.append(("WARN", "LOD0", "the door's sill is not readable from "
                                            "the sidecar's one door: bounds are "
                                            "checked against the default %.3f" % sill))
    return {"role": role, "sill": sill}


def validate(adir, kind="building", hero=False):
    if kind not in BUDGETS_KINDS:
        raise ValueError("kind must be one of %s, not %r" % (", ".join(BUDGETS_KINDS), kind))
    if kind != "building" and hero:
        # The hero/landmark exception is a buildings-only rule; props have no
        # equivalent band, so silently accepting it would validate against a
        # budget that does not exist.
        raise ValueError("the hero/landmark exception applies to buildings only")
    adir = os.path.abspath(adir)
    asset = os.path.basename(adir.rstrip("/"))
    results = []
    for f in ("notes.md", "preview.png"):
        results.append((("PASS" if os.path.exists(os.path.join(adir, f)) else "FAIL"),
                        "files", "%s present" % f))
    check_notes(results, adir, kind)
    facts = None
    if kind in ("building", PLINTH) or kind in VEGETATION_KINDS:
        try:
            with open(model_facts.sidecar_path(adir, asset), encoding="utf-8") as fh:
                facts = json.load(fh)
        except (OSError, ValueError):
            pass                    # reported by check_facts
    plinth = plinth_piece(results, asset, adir, facts) if kind == PLINTH else None
    cutout = cutout_approval(adir)
    if cutout:
        results.append(("PASS", "cutout", "alpha cutout approved: %s" % cutout))
    for level in range(len(BUDGETS[(kind, hero)])):
        check_tier(results, asset, adir, level, kind, hero, facts, plinth, cutout)
    if kind in VEGETATION_KINDS:
        check_plant_bounds(results, asset, adir, kind)
    elif kind != "building" and kind not in VEHICLE_KINDS and kind != PLINTH:
        check_plan_bounds(results, asset, adir, kind)
    check_textures(results, asset, adir, kind, hero, cutout)
    if kind in FOUR_TIERS and kind not in (SHORE, CEMETERY):
        check_facts(results, asset, adir, hero)
    elif kind in (YARD, SHOP_YARD, SHORE, CEMETERY) or kind in VEGETATION_KINDS:
        check_facts(results, asset, adir, hero, kind)
    elif kind == PLINTH:
        check_facts(results, asset, adir, hero, kind, plinth["role"])
    if kind in VEHICLE_KINDS:
        vehicle_checks.check(results, asset, adir, VEHICLE_KINDS[kind])
        notes = ("palette: muted, realistic trim; painted panels grey, no body colour "
                 "baked",
                 "silhouette, roofline, wheels and lamp layout hold across tiers at "
                 "30, 100 and 400 m (the review sheet)",
                 "a generic composite: no recognisable make, badge or real livery",
                 "the review sheet has been looked at (scripts/review_vehicle.py)")
    elif kind == "building":
        notes = ("material palette within the muted/realistic range",
                 "silhouette, roofline and major recesses match across tiers",
                 "front faces -Y",
                 "not a reproduction of a specific real building or object",
                 "the six verification views have been looked at",
                 "every opening recessed at grade that is not a sidecar door "
                 "(set-back glazing, a portal) stands on the door_floor.py slab "
                 "on every tier that keeps the recess")
    elif kind in VEGETATION_KINDS:
        notes = ("palette per Style Direction; leaf spot and yellowing moderate, no neglect",
                 "the far-view cell's mean colour and coverage match the near tiers at each "
                 "switch and down to 2 px; coverage per cell and mip reviewed",
                 "silhouette and identity hold across tiers at the switch screen sizes",
                 "designed from real Finnish and Nordic examples; no recognisable real plant",
                 "the six views looked at, size checked against a 1.8 m figure and a 1.1 m "
                 "child")
    elif kind == PLINTH:
        notes = ("material palette within the muted/realistic range; no lettering, "
                 "no perfect circles (the consumer stretches 0.92-1.08 in x)",
                 "the kit's edges tile across and down on a test wall render: mixed "
                 "panels on sloping ground lines, a door over a wall and a window "
                 "panel, a corner with posts, panels stretched 0.92 and 1.08",
                 "weathering follows nothing from the ground: noise on the panel's "
                 "period, runs under sills and the top course",
                 "window reveal floors no nearer the mounting plane than z = 0.02; "
                 "nothing of a door visible behind z = 0.110",
                 "the kit's pairing table in CATALOG.md, never in a sidecar",
                 "not a reproduction of a specific real building or object")
    else:
        notes = ("material palette within the muted/realistic range",
                 "silhouette and identity hold across tiers at prop switch "
                 "distances",
                 "orientation only forced where the prop has a real front",
                 "not a reproduction of a specific real object",
                 "the six views looked at, size checked against a 1.8 m "
                 "standing figure")
    for note in notes:
        results.append(("MANUAL", "review", note))
    return asset, results


def main(argv):
    if not argv:
        print(__doc__)
        return 2
    adir = argv[0]
    kind = argv[1] if len(argv) > 1 else "building"
    hero = len(argv) > 2 and argv[2].lower() in ("hero", "true", "1", "yes")
    asset, results = validate(adir, kind, hero)
    order = {"FAIL": 0, "WARN": 1, "MANUAL": 2, "SKIP": 3, "PASS": 4}
    print("\n%s  (%s%s)" % (asset, kind, ", hero" if hero else ""))
    print("=" * 72)
    for status, tag, msg in sorted(results, key=lambda r: order[r[0]]):
        print("%-7s %-6s %s" % (status, tag, msg))
    fails = sum(1 for s, _, _ in results if s == "FAIL")
    warns = sum(1 for s, _, _ in results if s == "WARN")
    man = sum(1 for s, _, _ in results if s == "MANUAL")
    print("=" * 72)
    print("%d FAIL, %d WARN, %d MANUAL — MANUAL items are not checked here and "
          "still need a reviewer." % (fails, warns, man))
    return 1 if fails else 0


if __name__ == "__main__":
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    code = main(argv)
    if bpy.app.background:
        sys.exit(code)
