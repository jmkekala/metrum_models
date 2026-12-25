# SPDX-License-Identifier: GPL-3.0-or-later

"""The vehicle review sheet (CLAUDE.md, Vehicles), as one command.

Run in a separate background Blender, never in an authoring session:

    blender -b -P scripts/review_vehicle.py -- ASSET_DIR OUTPUT_DIR [--variant NAME]
    blender -b -P scripts/review_vehicle.py -- ASSET_DIR OUTPUT_DIR --engine cycles \
        [--samples N] [--device cpu]
    blender -b -P scripts/review_vehicle.py -- TRAIN_UNIT_DIR OUTPUT_DIR \
        --with OTHER_UNIT_DIR [OTHER_UNIT_DIR]

The sheet renders in EEVEE; --engine cycles renders it in Cycles instead, on the AMD
HIP device unless --device cpu asks for the CPU (review_asset.use_device():
this process only, and an error where there is no HIP device).

OUTPUT_DIR belongs under the git-ignored review/ folder: the sheet is for the
owner's look and is never committed. It receives every frame as a PNG,
<asset>_review_sheet.png (the contact sheet) and <asset>_review.json (the
settings and the frame list):

    views     side, front, rear and top (orthographic) and a three-quarter
    steer     the steering wheels turned as far as the class turns either way
              (35 degrees; a forklift's rear ones 70), top and three-quarter
    lamps     each lamp group lit alone at night, from the front and the rear
    night     tail, low beam and brake together; the cabin (glass ids) lit
    ids       a false-colour view of the surface ids and wheel parts
    paint     white, dark grey and red through the B channel
    tiers     LOD0..LOD3 side by side at 30, 100 and 400 m (75 degree vertical
              field of view at 1080p, the contract's band assumption), each
              crop enlarged to the tile with the true pixel size labelled

Every scene has a 1.8 m standing figure and the class's parking bay outline
(car 2.5 x 5.0 m, van and truck 3.0 x 8.0 m, bus 3.0 x 13.0 m; a timber,
peat or machine class its class box, laid where the class puts it about the
origin).

A wheel loader (CLAUDE.md, Off-road machines) adds:

    joints    bent to both limits, top and three-quarter; the arms and the
              bucket at each pair of their limits, from the side, and with
              the arms at their highest, three-quarter

A forest machine (a harvester, a forwarder) adds:

    joints    bent to both limits, top and three-quarter; the crane through
              its stated limits (the lift and the fold alone and together, the
              head at its limits, slewed both ways folded and working), each
              frame labelled with the parts the posed crane cuts into: pairs
              no joint joins, and the ground

A unit of a coupled train (vehicle_ids.TRAINS: the timber train, the peat
train, the tractor with its wagon) adds:

    load      a timber unit with a load (R 9) without it: side, top,
              three-quarter, and the tier rows a second time
    train     the train coupled, straight and with every follower turned as
              far as its class turns (60 degrees; the wagon 45) either way
              about its eye; --with names the other units' asset folders, in
              any order, and decides whose train the shared dolly is in

and prints, as TRAIN lines, the check that nothing comes nearer than 10 mm
while a follower turns through that range about its eye
(vehicle_checks.train_report(), also in <asset>_review.json). A unit that
is not given, or whose folder has no readable sidecar and LOD0, is named as
MISSING and its pairs as SKIP; the sheet is still made.

The tiers are built from the exported files' accessors (scripts/vehicle_ids.py),
not through Blender's glTF importer, which reads COLOR_0 as an sRGB byte
colour and multiplies it into the base colour. The material is made from the
files the GLB names: albedo times the paint where B = 1, ORM, the normal map
when there is one, and the emission gated per surface id by the review.
"""

import argparse
import json
import math
import os
import sys
import tempfile
from pathlib import Path

import blf
import bpy
import imbuf
import numpy as np
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
import vehicle_checks as vc  # noqa: E402
import vehicle_ids as vi  # noqa: E402
from review_asset import use_device  # noqa: E402

RES = (960, 540)
TILE = (480, 270)
PAINTS = {"white": (0.80, 0.80, 0.80), "dark_grey": (0.035, 0.037, 0.040),
          "red": (0.45, 0.02, 0.02)}
LAMP_GAIN = 6.0
CABIN_GAIN = 3.0
NIGHT_SET = (1, 2, 3, 7)
DISTANCES = (30.0, 100.0, 400.0)
TIER_FOV = 75.0
FALSE = {"plain": (0.30, 0.30, 0.30), "paint": (0.75, 0.75, 0.72),
         "wheel": (0.10, 0.12, 0.35), "glass": (0.05, 0.55, 0.75),
         "load": (0.45, 0.28, 0.08), "front_frame": (0.55, 0.35, 0.05),
         "arms": (0.35, 0.55, 0.10), "bucket": (0.50, 0.15, 0.45),
         "mast": (0.35, 0.55, 0.10), "carriage": (0.50, 0.15, 0.45),
         "rear_frame": (0.55, 0.35, 0.05), "crane_pillar": (0.35, 0.55, 0.10),
         "main_boom": (0.50, 0.15, 0.45), "outer_boom": (0.15, 0.50, 0.45),
         "head": (0.60, 0.50, 0.10)}
TRAIN_POSES = (("straight", 0.0), ("turned_left", 1.0), ("turned_right", -1.0))
FALSE_LAMP = {"red": (0.9, 0.05, 0.05), "amber": (1.0, 0.45, 0.0), "white": (1.0, 1.0, 0.85)}


# ================================================================ scene
def setup(engine, samples):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scn = bpy.context.scene
    scn.render.engine = engine
    if engine == 'CYCLES':
        scn.cycles.samples = samples
        scn.cycles.use_denoising = True
        scn.cycles.seed = 42
    scn.render.resolution_x, scn.render.resolution_y = RES
    scn.render.resolution_percentage = 100
    scn.render.image_settings.file_format = 'PNG'
    scn.render.image_settings.color_mode = 'RGB'
    scn.view_settings.view_transform = 'AgX'
    scn.view_settings.look = 'None'
    world = bpy.data.worlds.new("review")
    scn.world = world
    if world.node_tree is None:
        world.use_nodes = True
    bg = next(n for n in world.node_tree.nodes if n.type == 'BACKGROUND')
    sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", 'SUN'))
    scn.collection.objects.link(sun)
    sun.rotation_euler = (math.radians(50), 0.0, math.radians(35))
    sun.data.angle = math.radians(2)
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    scn.collection.objects.link(cam)
    scn.camera = cam
    cam.data.clip_end = 5000.0
    return scn, bg, sun, cam


def day(bg, sun):
    bg.inputs[0].default_value = (0.50, 0.52, 0.56, 1.0)
    bg.inputs[1].default_value = 1.0
    sun.data.energy = 3.0
    sun.data.color = (1.0, 0.96, 0.9)


def night(bg, sun):
    bg.inputs[0].default_value = (0.10, 0.13, 0.22, 1.0)
    bg.inputs[1].default_value = 0.08
    sun.data.energy = 0.06
    sun.data.color = (0.5, 0.6, 1.0)


def flat_material(name, rgb, emit=0.0):
    m = bpy.data.materials.new(name)
    if m.node_tree is None:
        m.use_nodes = True
    b = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
    b.inputs["Base Color"].default_value = (*rgb, 1.0)
    b.inputs["Roughness"].default_value = 0.9
    if emit:
        b.inputs["Emission Color"].default_value = (*rgb, 1.0)
        b.inputs["Emission Strength"].default_value = emit
    return m


def box_object(name, lo, hi, mat):
    me = bpy.data.meshes.new(name)
    c = [(x, y, z) for z in (lo[2], hi[2]) for y in (lo[1], hi[1]) for x in (lo[0], hi[0])]
    faces = [(0, 2, 3, 1), (4, 5, 7, 6), (0, 1, 5, 4), (2, 6, 7, 3), (0, 4, 6, 2), (1, 3, 7, 5)]
    me.from_pydata(c, [], faces)
    o = bpy.data.objects.new(name, me)
    o.data.materials.append(mat)
    bpy.context.scene.collection.objects.link(o)
    return o


def props(body_class):
    """Ground, the bay outline and the 1.8 m figure (Blender frame). The
    bay lies on the class's z run: about the origin, but for a towed unit,
    whose middle is at Blender y *yc*."""
    ground = box_object("ground", (-3000, -3000, -0.02), (3000, 3000, -0.001),
                        flat_material("ground", (0.14, 0.145, 0.15)))
    line = flat_material("bay line", (0.85, 0.85, 0.80))
    bw, bl = vi.CLASSES[body_class]["bay"]
    z0, z1 = vi.CLASSES[body_class]["z"]
    yc = 0.0 - (z0 + z1) / 2.0
    t = 0.10
    for x0, x1, y0, y1 in ((-bw / 2 - t, -bw / 2, -bl / 2, bl / 2), (bw / 2, bw / 2 + t, -bl / 2, bl / 2),
                           (-bw / 2 - t, bw / 2 + t, -bl / 2 - t, -bl / 2),
                           (-bw / 2 - t, bw / 2 + t, bl / 2, bl / 2 + t)):
        box_object("bay", (x0, yc + y0, -0.001), (x1, yc + y1, 0.002), line)
    skin = flat_material("figure", (0.45, 0.40, 0.36))
    fx, fy = bw / 2 + 0.6, yc + bl / 2 + 0.5   # beside the bay's rear corner
    box_object("figure_body", (fx - 0.2, fy - 0.12, 0.0), (fx + 0.2, fy + 0.12, 1.55), skin)
    box_object("figure_head", (fx - 0.1, fy - 0.1, 1.58), (fx + 0.1, fy + 0.1, 1.80), skin)
    return ground, (bw, bl, fx, yc)


# ================================================================ tiers
def gltf_to_blender(a):
    a = np.asarray(a, float)
    return np.stack([a[:, 0], -a[:, 2], a[:, 1]], axis=1)


def tier_object(name, t):
    """A mesh from one tier's accessors, with the ids as a FLOAT_COLOR corner
    attribute 'ids' (bytes / 255), UVs and the file's normals."""
    P = gltf_to_blender(t["positions"])
    tri = t["triangles"]
    me = bpy.data.meshes.new(name)
    me.from_pydata(P.tolist(), [], tri.tolist())
    me.update()
    uv = me.uv_layers.new(name="UVMap")
    corner_v = tri.ravel()
    uvs = t["uv"][corner_v].copy()
    uvs[:, 1] = 1.0 - uvs[:, 1]
    uv.data.foreach_set("uv", uvs.astype(np.float32).ravel())
    ids = me.color_attributes.new("ids", 'FLOAT_COLOR', 'CORNER')
    ids.data.foreach_set("color", t["color"][corner_v].astype(np.float32).ravel())
    n = gltf_to_blender(t["normals"])[corner_v]
    me.shade_smooth()
    me.normals_split_custom_set(n.tolist())
    o = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(o)
    return o


def without_load(t):
    """Tier *t* with its load's triangles (R 9) left out, or None where it
    has none: what the consumer shows on the empty leg."""
    part = np.round(t["color"][:, 0] * 255).astype(int)
    keep = part[t["triangles"][:, 0]] != vi.PART_LOAD
    return None if keep.all() else dict(t, triangles=t["triangles"][keep])


def image(path, colorspace):
    im = bpy.data.images.load(str(path), check_existing=True)
    im.colorspace_settings.name = colorspace
    return im


def tier_material(edir, js, surfaces, variant_file):
    """The review material: albedo x paint (B), ORM, normal map, emission
    gated per surface id by Value nodes named gain_<id>."""
    gm = js["materials"][0]

    def uri(binding):
        return js["images"][js["textures"][binding["index"]]["source"]]["uri"]
    m = bpy.data.materials.new("review")
    if m.node_tree is None:
        m.use_nodes = True
    nt = m.node_tree
    bsdf = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
    pbr = gm["pbrMetallicRoughness"]
    alb = nt.nodes.new("ShaderNodeTexImage")
    alb.image = image(Path(edir) / (variant_file or uri(pbr["baseColorTexture"])), 'sRGB')
    orm = nt.nodes.new("ShaderNodeTexImage")
    orm.image = image(Path(edir) / uri(pbr["metallicRoughnessTexture"]), 'Non-Color')
    sep = nt.nodes.new("ShaderNodeSeparateColor")
    nt.links.new(orm.outputs["Color"], sep.inputs["Color"])
    nt.links.new(sep.outputs["Green"], bsdf.inputs["Roughness"])
    nt.links.new(sep.outputs["Blue"], bsdf.inputs["Metallic"])
    if "normalTexture" in gm:
        nrm = nt.nodes.new("ShaderNodeTexImage")
        nrm.image = image(Path(edir) / uri(gm["normalTexture"]), 'Non-Color')
        nm = nt.nodes.new("ShaderNodeNormalMap")
        nt.links.new(nrm.outputs["Color"], nm.inputs["Color"])
        nt.links.new(nm.outputs["Normal"], bsdf.inputs["Normal"])
    attr = nt.nodes.new("ShaderNodeAttribute")
    attr.attribute_type = 'GEOMETRY'
    attr.attribute_name = "ids"
    ids = nt.nodes.new("ShaderNodeSeparateColor")
    nt.links.new(attr.outputs["Color"], ids.inputs["Color"])
    paint = nt.nodes.new("ShaderNodeRGB")
    paint.name = "paint"
    paint.outputs[0].default_value = (1, 1, 1, 1)
    mul = nt.nodes.new("ShaderNodeMix")
    mul.data_type, mul.blend_type = 'RGBA', 'MULTIPLY'
    mul.inputs["Factor"].default_value = 1.0
    nt.links.new(alb.outputs["Color"], mul.inputs[6])
    nt.links.new(paint.outputs[0], mul.inputs[7])
    pick = nt.nodes.new("ShaderNodeMix")
    pick.data_type = 'RGBA'
    nt.links.new(ids.outputs["Blue"], pick.inputs["Factor"])
    nt.links.new(alb.outputs["Color"], pick.inputs[6])
    nt.links.new(mul.outputs[2], pick.inputs[7])
    nt.links.new(pick.outputs[2], bsdf.inputs["Base Color"])
    g255 = nt.nodes.new("ShaderNodeMath")
    g255.operation = 'MULTIPLY'
    g255.inputs[1].default_value = 255.0
    nt.links.new(ids.outputs["Green"], g255.inputs[0])
    total = None
    for k in sorted(surfaces):
        cmp_ = nt.nodes.new("ShaderNodeMath")
        cmp_.operation = 'COMPARE'
        cmp_.inputs[1].default_value = float(k)
        cmp_.inputs[2].default_value = 0.5
        nt.links.new(g255.outputs[0], cmp_.inputs[0])
        gain = nt.nodes.new("ShaderNodeValue")
        gain.name = "gain_%d" % k
        gain.outputs[0].default_value = 0.0
        g = nt.nodes.new("ShaderNodeMath")
        g.operation = 'MULTIPLY'
        nt.links.new(cmp_.outputs[0], g.inputs[0])
        nt.links.new(gain.outputs[0], g.inputs[1])
        if total is None:
            total = g.outputs[0]
        else:
            add = nt.nodes.new("ShaderNodeMath")
            add.operation = 'ADD'
            nt.links.new(total, add.inputs[0])
            nt.links.new(g.outputs[0], add.inputs[1])
            total = add.outputs[0]
    emit = nt.nodes.new("ShaderNodeTexImage")
    emit.image = image(Path(edir) / uri(gm["emissiveTexture"]), 'sRGB')
    nt.links.new(emit.outputs["Color"], bsdf.inputs["Emission Color"])
    if total is not None:
        nt.links.new(total, bsdf.inputs["Emission Strength"])
    else:
        bsdf.inputs["Emission Strength"].default_value = 0.0
    m.use_backface_culling = True
    return m


def false_material(body_class, lamp_ids, glass_ids, parts, load=False):
    """Flat colours from the ids: wheels, lamps in their colours, glass,
    painted and plain body, a timber unit's load and a wheel loader's moving
    parts."""
    m = bpy.data.materials.new("false colour")
    if m.node_tree is None:
        m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes):
        if n.type != 'OUTPUT_MATERIAL':
            nt.nodes.remove(n)
    out = next(n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL')
    attr = nt.nodes.new("ShaderNodeAttribute")
    attr.attribute_type = 'GEOMETRY'
    attr.attribute_name = "ids"
    sep = nt.nodes.new("ShaderNodeSeparateColor")
    nt.links.new(attr.outputs["Color"], sep.inputs["Color"])

    def scaled(sock):
        mm = nt.nodes.new("ShaderNodeMath")
        mm.operation = 'MULTIPLY'
        mm.inputs[1].default_value = 255.0
        nt.links.new(sock, mm.inputs[0])
        return mm.outputs[0]
    r255, g255 = scaled(sep.outputs["Red"]), scaled(sep.outputs["Green"])
    base = nt.nodes.new("ShaderNodeMix")
    base.data_type = 'RGBA'
    nt.links.new(sep.outputs["Blue"], base.inputs["Factor"])
    base.inputs[6].default_value = (*FALSE["plain"], 1)
    base.inputs[7].default_value = (*FALSE["paint"], 1)
    col = base.outputs[2]

    def layer(col, sock, k, rgb):
        cmp_ = nt.nodes.new("ShaderNodeMath")
        cmp_.operation = 'COMPARE'
        cmp_.inputs[1].default_value = float(k)
        cmp_.inputs[2].default_value = 0.5
        nt.links.new(sock, cmp_.inputs[0])
        mx = nt.nodes.new("ShaderNodeMix")
        mx.data_type = 'RGBA'
        nt.links.new(cmp_.outputs[0], mx.inputs["Factor"])
        nt.links.new(col, mx.inputs[6])
        mx.inputs[7].default_value = (*rgb, 1)
        return mx.outputs[2]
    for p in parts:
        shade = 0.6 + 0.4 * (p % 2)
        col = layer(col, r255, p, tuple(c * shade for c in FALSE["wheel"]))
    if load:
        col = layer(col, r255, vi.PART_LOAD, FALSE["load"])
    for p in vi.CLASSES[body_class]["joints"]:
        col = layer(col, r255, p, FALSE[vi.MOVING[p]["name"]])
    for k in lamp_ids:
        base_rgb = FALSE_LAMP[vi.lamp_colour(k, body_class)]
        f = 0.55 + 0.45 * ((k * 37) % 7) / 6.0
        col = layer(col, g255, k, tuple(c * f for c in base_rgb))
    for k in glass_ids:
        f = 0.5 + 0.5 * (k - 32) / 7.0
        col = layer(col, g255, k, (FALSE["glass"][0], FALSE["glass"][1] * f, FALSE["glass"][2]))
    em = nt.nodes.new("ShaderNodeEmission")
    nt.links.new(col, em.inputs["Color"])
    nt.links.new(em.outputs[0], out.inputs["Surface"])
    return m


# ================================================================ cameras
def aim(cam, target):
    cam.rotation_euler = (Vector(target) - cam.location).to_track_quat('-Z', 'Y').to_euler()


def ortho_fit(across, up, margin=1.15):
    """Ortho scale (the frame's width in metres) that holds *across* metres
    across and *up* metres up the frame, with a margin."""
    return max(across, up * RES[0] / RES[1]) * margin


def view(cam, kind, centre, span, az=0.0, el=0.0, dist=None):
    """ortho side/front/rear/top (*span* the ortho scale), or a perspective
    three-quarter (*span* sets the distance). The top view turns the
    vehicle's length across the frame."""
    c = Vector(centre)
    if kind == "persp":
        cam.data.type = 'PERSP'
        cam.data.sensor_fit = 'VERTICAL'
        cam.data.sensor_height = 24.0
        cam.data.lens = 24.0 / (2 * math.tan(math.radians(40.0) / 2))
        a, e = math.radians(az), math.radians(el)
        d = Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)))
        cam.location = c + d * (dist or span * 1.6)
        aim(cam, c)
        return
    cam.data.type = 'ORTHO'
    cam.data.ortho_scale = span
    d = {"side": Vector((1, 0, 0)), "front": Vector((0, -1, 0)), "rear": Vector((0, 1, 0)),
         "top": Vector((0, 0, 1))}[kind]
    cam.location = c + d * 60.0
    if kind == "top":
        cam.rotation_euler = (0.0, 0.0, math.radians(90.0))
    else:
        aim(cam, c)


# ================================================================ frames
def label(path, text, dark=False):
    ib = imbuf.load(str(path))
    w, h = ib.size
    with blf.bind_imbuf(0, ib):
        blf.size(0, max(14, h // 22))
        blf.color(0, *((0.92, 0.92, 0.95, 1) if dark else (0.05, 0.05, 0.05, 1)))
        blf.position(0, 10, h - h // 14, 0)
        blf.draw_buffer(0, text)
    imbuf.write(ib, filepath=str(path))


def pixels(path):
    im = bpy.data.images.load(str(path), check_existing=False)
    w, h = im.size
    a = np.array(im.pixels[:], np.float32).reshape(h, w, 4)
    bpy.data.images.remove(im)
    return a


def fit_tile(a, tile=TILE, nearest=False):
    h, w = a.shape[:2]
    if nearest:
        k = max(1, min(tile[0] // w, tile[1] // h))
        a = np.repeat(np.repeat(a, k, axis=0), k, axis=1)
    else:
        while a.shape[1] >= 2 * tile[0] and a.shape[0] >= 2 * tile[1]:
            a = a.reshape(a.shape[0] // 2, 2, a.shape[1] // 2, 2, 4).mean(axis=(1, 3))
    out = np.zeros((tile[1], tile[0], 4), np.float32)
    out[..., 3] = 1.0
    out[..., :3] = 0.08
    h, w = a.shape[:2]
    h2, w2 = min(h, tile[1]), min(w, tile[0])
    y0, x0 = (tile[1] - h2) // 2, (tile[0] - w2) // 2
    out[y0:y0 + h2, x0:x0 + w2] = a[(h - h2) // 2:(h - h2) // 2 + h2, (w - w2) // 2:(w - w2) // 2 + w2]
    return out


def main(args):
    adir = Path(args.asset).resolve()
    out = Path(args.output).resolve()
    out.mkdir(parents=True, exist_ok=True)
    name = adir.name
    edir = adir / "export"
    with open(edir / ("%s.model.json" % name)) as fh:
        doc = json.load(fh)
    cls = doc["body"]["class"]
    variant_file = None
    if args.variant:
        variant_file = "%s_albedo_%s.png" % (name, args.variant)
        if not (edir / variant_file).is_file():
            raise RuntimeError("no %s" % variant_file)
    cycles = args.engine == 'cycles'
    engine = 'CYCLES' if cycles else 'BLENDER_EEVEE'
    if args.device and not cycles:
        raise RuntimeError("--device applies to --engine cycles; EEVEE has no device choice")
    scn, bg, sun, cam = setup(engine, args.samples)
    # After setup(): read_factory_settings() resets the preferences.
    renderer = use_device(scn, args.device or "gpu") if cycles else None
    tiers, mats, objs, bare = {}, {}, {}, {}
    for lv in vi.LEVELS:
        t = vi.tier(edir / ("%s_lod%d.glb" % (name, lv)))
        tiers[lv] = t
        surf = set(np.round(t["color"][:, 1] * 255).astype(int).tolist()) - {0}
        o = tier_object("%s_LOD%d" % (name, lv), t)
        m = tier_material(edir, t["json"], surf, variant_file)
        o.data.materials.append(m)
        objs[lv], mats[lv] = o, m
        empty = without_load(t)
        if empty is not None:              # the same tier with its load hidden
            bare[lv] = tier_object("%s_LOD%d_no_load" % (name, lv), empty)
            bare[lv].data.materials.append(m)
            bare[lv].hide_render = True
    lamp_ids = sorted({ln["lamp"] for ln in doc["lamps"]})
    glass_ids = sorted({g["id"] for g in doc["glass"]})
    fmat = false_material(cls, lamp_ids, glass_ids, [w["part"] for w in doc["wheels"]],
                          load=bool(bare))
    _ground, (bw, bl, fx, yc) = props(cls)
    lo, hi = Vector(doc["bounds"]["min"]), Vector(doc["bounds"]["max"])
    length, height = hi.z - lo.z, hi.y
    centre = (0.0, yc, height / 2)
    span = max(bl, length) * 1.25
    # orthographic frames fitted to the plan box, the bay and the figure
    reach_x = max(bw / 2 + 0.1, fx + 0.25)            # the figure stands at +x
    reach_y = max(bl / 2 + 0.1, length / 2, bl / 2 + 0.75)
    tall = max(height, 1.8) + 0.2
    fit = {"side": ortho_fit(2 * reach_y, tall), "front": ortho_fit(2 * reach_x, tall),
           "rear": ortho_fit(2 * reach_x, tall), "top": ortho_fit(2 * reach_y, 2 * reach_x)}
    mid = {"side": (0, yc, tall / 2), "front": (0, yc, tall / 2), "rear": (0, yc, tall / 2),
           "top": (0, yc, 0)}

    def show(level, load=True):
        """Tier *level* alone (None: no tier), with its load or without."""
        for lv, o in objs.items():
            o.hide_render = lv != level or (not load and lv in bare)
        for lv, o in bare.items():
            o.hide_render = lv != level or load

    def set_paint(level, rgb):
        mats[level].node_tree.nodes["paint"].outputs[0].default_value = (*rgb, 1)

    def gains(level, ids, g=LAMP_GAIN):
        for n in mats[level].node_tree.nodes:
            if n.name.startswith("gain_"):
                k = int(n.name[5:])
                n.outputs[0].default_value = (CABIN_GAIN if k >= 32 else g) if k in ids else 0.0

    frames = []

    def shot(fname, text, dark=False, level=0):
        path = out / fname
        scn.render.filepath = str(path)
        bpy.ops.render.render(write_still=True)
        label(path, text, dark)
        frames.append({"file": fname, "label": text, "tier": level})
        print("REVIEW", fname, flush=True)
        return path

    me0 = objs[0].data
    co0 = np.zeros(len(me0.vertices) * 3)
    me0.vertices.foreach_get("co", co0)

    def steer(angle):
        co = co0.reshape(-1, 3).copy()
        part = np.round(tiers[0]["color"][:, 0] * 255).astype(int)
        for w in doc["wheels"]:
            if not w["steer"]:
                continue
            sel = part == w["part"]
            g = np.stack([co[sel, 0], co[sel, 2], -co[sel, 1]], axis=1)
            r = vi.steer(g, w["centre"], angle)
            co[sel] = np.stack([r[:, 0], -r[:, 2], r[:, 1]], axis=1)
        me0.vertices.foreach_set("co", co.ravel())
        me0.update()

    # ---- views, day, plain paint (white: the albedo as shipped)
    show(0)
    day(bg, sun)
    set_paint(0, (1, 1, 1))
    gains(0, ())
    for kind, text in (("side", "side (driver's left)"), ("front", "front"), ("rear", "rear"),
                       ("top", "top")):
        view(cam, kind, mid[kind], fit[kind])
        shot("view_%s.png" % kind, text)
    view(cam, "persp", centre, span, az=-35, el=18)
    shot("view_three_quarter.png", "three-quarter, front left")
    # ---- a timber unit without its load
    if 0 in bare:
        show(0, load=False)
        for kind in ("side", "top"):
            view(cam, kind, mid[kind], fit[kind])
            shot("noload_%s.png" % kind, "without its load (R 9 hidden), %s" % kind)
        view(cam, "persp", centre, span, az=-35, el=18)
        shot("noload_three_quarter.png", "without its load, three-quarter")
        show(0)
    # ---- steering
    most = vi.CLASSES[cls]["steer_deg"]
    axle = vi.CLASSES[cls]["steer_axle"] or "front"
    for angle in (most, -most) if any(w["steer"] for w in doc["wheels"]) else ():
        steer(angle)
        view(cam, "top", mid["top"], fit["top"])
        shot("steer_%+d_top.png" % angle, "%s wheels %+d deg (nose left +), top" % (axle, angle))
        view(cam, "persp", (0, yc - length / 4, height / 3), span, az=-30, el=12,
             dist=length * 1.2)
        shot("steer_%+d_three_quarter.png" % angle, "%s wheels %+d deg" % (axle, angle))
    steer(0.0)
    # ---- a wheel loader's joints at their limits, a forklift's lift
    joints = {j["part"]: j for j in doc.get("joints", ())}
    if joints:
        part0 = np.round(tiers[0]["color"][:, 0] * 255).astype(int)

        def posed(angles):
            """LOD0 with its joints at *angles*; its lowest and highest point."""
            pts = gltf_to_blender(vi.pose(tiers[0]["positions"], part0, doc["joints"], angles))
            me0.vertices.foreach_set("co", pts.ravel())
            me0.update()
            return pts.min(axis=0), pts.max(axis=0)
        slides = all(vi.MOVING[k]["kind"] == "slide" for k in joints)
        if slides:
            mast, fork = sorted(joints)
            top = (joints[mast]["max_m"], joints[fork]["max_m"])
            for a, b in ((0.0, top[1]), top):
                p, q = posed({mast: a, fork: b})
                view(cam, "side", (0, (p[1] + q[1]) / 2, (p[2] + q[2]) / 2),
                     ortho_fit(q[1] - p[1] + 0.4, q[2] - p[2] + 0.4))
                shot("lift_mast_%.2f_carriage_%.2f.png" % (a, b),
                     "mast %.2f m, carriage %.2f m, side" % (a, b))
            view(cam, "persp", (0, (p[1] + q[1]) / 2, q[2] / 2), q[2] * 1.15, az=-35, el=18)
            shot("lift_three_quarter.png", "forks at their highest, three-quarter")
            posed({})
    forest = cls in vi.FOREST
    if joints and not slides:
        bend = vi.bend_part(cls)
        for angle in (joints[bend]["max_deg"], joints[bend]["min_deg"]):
            a, b = posed({bend: angle})
            view(cam, "top", ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, 0),
                 max(fit["top"], ortho_fit(b[1] - a[1] + 0.4, b[0] - a[0] + 0.4)))
            shot("bend_%+.0f_top.png" % angle, "bent %+.0f deg, top" % angle)
            view(cam, "persp", centre, span, az=-60 if angle > 0 else 60, el=25)
            shot("bend_%+.0f_three_quarter.png" % angle, "bent %+.0f deg" % angle)
        posed({})
    if joints and forest:
        # the crane through its stated limits: the lift and the fold alone and
        # together, the head hanging plumb where its joint allows, then
        # slewed; each frame says what the posed crane cuts into
        from mathutils.bvhtree import BVHTree
        pillar, main, outer, tool = (k for k in sorted(joints) if k != bend)
        names = {0: "body", bend: "rear half", pillar: "pillar", main: "main boom",
                 outer: "outer boom", tool: "head"}
        tri = np.zeros(len(me0.polygons) * 3, np.int32)
        me0.polygons.foreach_get("vertices", tri)
        tri = tri.reshape(-1, 3)
        tpart = part0[tri[:, 0]]
        tpart = np.where(np.isin(tpart, list(names)), tpart, 0)      # wheels with the body

        def lim(k, which):
            return joints[k]["%s_deg" % which]

        def plumb(lift, fold):
            """The head's angle that keeps it hanging as exported, within its limits."""
            s = [float(np.dot(joints[k]["axis"], joints[main]["axis"])) for k in (outer, tool)]
            return float(np.clip(-(lift + s[0] * fold) / s[1], lim(tool, "min"), lim(tool, "max")))

        def meets(angles):
            """What the crane posed at *angles* cuts: pairs of parts no joint
            joins, and the ground."""
            pts = gltf_to_blender(vi.pose(tiers[0]["positions"], part0, doc["joints"], angles))
            v = [tuple(q) for q in pts]
            trees = {k: BVHTree.FromPolygons(v, [tuple(int(i) for i in f) for f in tri[tpart == k]])
                     for k in names}
            joined = {(0, bend), (joints[pillar]["parent"], pillar), (pillar, main), (main, outer),
                      (outer, tool)}
            hits = ["%s and %s" % (names[a], names[b])
                    for a in names for b in (pillar, main, outer, tool)
                    if a < b and (a, b) not in joined and trees[a].overlap(trees[b])]
            low = pts[np.isin(part0, (pillar, main, outer, tool)), 2].min()
            if low < 0:
                hits.append("the ground by %.2f m" % -low)
            return hits

        def crane_shot(tag, angles, kinds=("side",)):
            hits = meets(angles)
            a, b = posed(angles)
            text = "%s: %s" % (", ".join("%s %+.0f" % (names[k], d) for k, d in angles.items()),
                               "cuts " + "; ".join(hits) if hits else "clear")
            for kind in kinds:
                if kind == "side":
                    view(cam, "side", (0, (a[1] + b[1]) / 2, (a[2] + b[2]) / 2),
                         ortho_fit(b[1] - a[1] + 0.4, b[2] - a[2] + 0.4))
                elif kind == "top":
                    view(cam, "top", ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, 0),
                         ortho_fit(b[1] - a[1] + 0.4, b[0] - a[0] + 0.4))
                else:
                    view(cam, "persp", ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, (a[2] + b[2]) / 2),
                         max(b[1] - a[1], b[0] - a[0]) * 1.1, az=-40, el=22)
                shot("crane_%s_%s.png" % (tag, kind), text)
            print("CRANE", tag, text, flush=True)

        up, dn = lim(main, "max"), lim(main, "min")
        far, near = lim(outer, "max"), lim(outer, "min")
        work = near + 0.75 * (far - near)
        crane_shot("as_exported", {})
        crane_shot("lift_min_fold_min", {main: dn, outer: near, tool: plumb(dn, near)})
        crane_shot("lift_max", {main: up, tool: plumb(up, 0.0)})
        crane_shot("lift_max_fold_max", {main: up, outer: far, tool: plumb(up, far)})
        crane_shot("lift_max_fold_three_quarters", {main: up, outer: work, tool: plumb(up, work)},
                   ("side", "persp"))
        for which in ("min", "max"):
            crane_shot("head_%s" % which, {main: up, outer: far, tool: lim(tool, which)})
            crane_shot("slew_%s" % which, {pillar: lim(pillar, which)}, ("top",))
            crane_shot("slew_%s_working" % which,
                       {pillar: lim(pillar, which), main: up, outer: work, tool: plumb(up, work)},
                       ("top", "persp"))
        posed({})
    if joints and not slides and not forest:
        bend, arms, bucket = sorted(joints)
        lifts = []
        for a in (joints[arms]["min_deg"], joints[arms]["max_deg"]):
            for b in (joints[bucket]["min_deg"], joints[bucket]["max_deg"]):
                p, q = posed({arms: a, bucket: b})
                lifts.append((q[2], {arms: a, bucket: b}))
                view(cam, "side", (0, (p[1] + q[1]) / 2, (p[2] + q[2]) / 2),
                     ortho_fit(q[1] - p[1] + 0.4, q[2] - p[2] + 0.4))
                shot("lift_arms_%+.0f_bucket_%+.0f.png" % (a, b),
                     "arms %+.0f deg, bucket %+.0f deg, side" % (a, b))
        posed(max(lifts, key=lambda row: row[0])[1])
        view(cam, "persp", centre, span * 1.15, az=-35, el=18)
        shot("lift_three_quarter.png", "arms at their highest, three-quarter")
        posed({})
    # ---- lamps, one group at a time, at night
    night(bg, sun)
    for k in lamp_ids:
        group = vi.LAMPS[k][0]
        gains(0, (k,))
        where = {ln["position"] for ln in doc["lamps"] if ln["lamp"] == k}
        for face, az in (("front", -35), ("rear", 145)):
            if face == "front" and not where & {"front", "side", "roof"}:
                continue
            if face == "rear" and not where & {"rear", "side", "roof"}:
                continue
            view(cam, "persp", centre, span, az=az, el=15)
            shot("lamp_%02d_%s_%s.png" % (k, group, face), "%d %s, %s" % (k, group, face), True)
    gains(0, NIGHT_SET)
    for face, az in (("front", -35), ("rear", 145)):
        view(cam, "persp", centre, span, az=az, el=15)
        shot("night_%s.png" % face, "night: tail, low beam, brake (%s)" % face, True)
    if glass_ids:
        gains(0, tuple(glass_ids))
        view(cam, "persp", centre, span, az=-60, el=20)
        shot("cabin_lit.png", "cabin lit (glass ids)", True)
    gains(0, ())
    # ---- false colour
    day(bg, sun)
    orig = objs[0].data.materials[0]
    objs[0].data.materials[0] = fmat
    for face, az in (("front", -35), ("rear", 145)):
        view(cam, "persp", centre, span, az=az, el=20)
        shot("ids_%s.png" % face,
             "ids: mast green, carriage purple, wheels blue (%s)" % face if joints and slides else
             "ids: rear half orange, pillar green, booms purple and teal, head ochre, wheels "
             "blue (%s)" % face if forest else
             "ids: frame orange, arms green, bucket purple, wheels blue (%s)" % face if joints else
             "ids: wheels blue, lamps in colour, glass cyan, paint light%s (%s)"
             % (", load brown" if bare else "", face))
    objs[0].data.materials[0] = orig
    # ---- paint
    for pname, rgb in PAINTS.items():
        set_paint(0, rgb)
        view(cam, "persp", centre, span, az=-35, el=18)
        shot("paint_%s.png" % pname, "paint %s via B" % pname.replace("_", " "))
    set_paint(0, (1, 1, 1))
    # ---- a coupled train: the clearance check, then the coupled views
    train = None
    if vi.train_of((cls,)):
        units, missing = vc.load_units([str(adir)] + list(args.with_units))
        train = vc.train_report(units, missing)
        for status, msg in train:
            print("TRAIN %-7s %s" % (status, msg), flush=True)
        if len(vc.train_points(units)) > 1:
            show(None)
            fixed = [o for o in scn.objects if o.name.startswith(("bay", "figure"))]
            for o in fixed:
                o.hide_render = True
            tmats = {}
            for c, u in units.items():
                surf = set(np.round(u["tier"]["color"][:, 1] * 255).astype(int).tolist()) - {0}
                tmats[c] = tier_material(Path(u["dir"]) / "export", u["tier"]["json"], surf,
                                         None)
            classes = vi.train_of(tuple(units))[0]
            for pose, way in TRAIN_POSES:
                angles = [way * vi.TURN_CLASS[c] for c in classes[1:]]
                pts = vc.train_points(units, angles)
                made, turn = [], 0.0
                for c, P in pts.items():
                    turn += dict(zip(classes[1:], angles)).get(c, 0.0) if made else 0.0
                    t = dict(units[c]["tier"], positions=P,
                             normals=vi.steer(units[c]["tier"]["normals"], (0, 0, 0), turn))
                    o = tier_object("train_%s_%s" % (pose, c), t)
                    o.data.materials.append(tmats[c])
                    made.append(o)
                box = gltf_to_blender(np.concatenate(list(pts.values())))
                blo, bhi = box.min(axis=0), box.max(axis=0)
                mid_t = (blo + bhi) / 2.0
                text = "train %s: %s" % (pose.replace("_", " "), " + ".join(pts))
                view(cam, "top", (mid_t[0], mid_t[1], 0.0),
                     ortho_fit(bhi[1] - blo[1] + 1.0, bhi[0] - blo[0] + 1.0))
                shot("train_%s_top.png" % pose, text + ", top")
                if pose == "straight":
                    view(cam, "side", (0.0, mid_t[1], bhi[2] / 2.0),
                         ortho_fit(bhi[1] - blo[1] + 1.0, bhi[2] + 0.4))
                    shot("train_%s_side.png" % pose, text + ", side")
                else:
                    view(cam, "persp", (mid_t[0], mid_t[1], 1.5), span, az=-35, el=28,
                         dist=1.05 * max(bhi[1] - blo[1], bhi[0] - blo[0]))
                    shot("train_%s_three_quarter.png" % pose, text)
                for o in made:
                    me = o.data
                    bpy.data.objects.remove(o)
                    bpy.data.meshes.remove(me)
            for o in fixed:
                o.hide_render = False
            show(0)
    # ---- tiers at distance
    scn.render.resolution_x, scn.render.resolution_y = 1920, 1080
    cam.data.type = 'PERSP'
    cam.data.sensor_fit = 'VERTICAL'
    cam.data.sensor_height = 24.0
    cam.data.lens = 24.0 / (2 * math.tan(math.radians(TIER_FOV) / 2))
    tier_tiles = []
    for loaded, d in [(True, d) for d in DISTANCES] + [(False, d) for d in DISTANCES if bare]:
        row = []
        for lv in vi.LEVELS:
            show(lv, loaded)
            set_paint(lv, PAINTS["red"])
            gains(lv, ())
            a = math.radians(-60)
            cam.location = Vector((math.sin(a) * d, yc - math.cos(a) * d, 1.6 + d * 0.06))
            aim(cam, (0, yc, height / 2))
            bpy.context.view_layer.update()
            pts = [world_to_camera_view(scn, cam, Vector((x, y, z)))
                   for x in (lo.x, hi.x) for y in (-hi.z, -lo.z) for z in (0.0, hi.y)]
            px = [p.x * 1920 for p in pts]
            py = [p.y * 1080 for p in pts]
            long_px = max(px) - min(px)
            m = max(3, int(long_px * 0.12))
            box = (max(0, int(min(px)) - m), max(0, int(min(py)) - m),
                   min(1920, int(max(px)) + m), min(1080, int(max(py)) + m))
            scn.render.use_border = scn.render.use_crop_to_border = True
            scn.render.border_min_x, scn.render.border_min_y = box[0] / 1920, box[1] / 1080
            scn.render.border_max_x, scn.render.border_max_y = box[2] / 1920, box[3] / 1080
            tail = "" if loaded else "_noload"
            fname = "tier_lod%d_%03dm%s.png" % (lv, d, tail)
            scn.render.filepath = str(out / fname)
            bpy.ops.render.render(write_still=True)
            frames.append({"file": fname, "label": "LOD%d at %d m, %.0f px across%s"
                           % (lv, d, long_px, tail.replace("_no", ", no ")), "tier": lv,
                           "distance_m": d, "crop_px": box})
            row.append((out / fname, "LOD%d %d m%s: %.0f px long, shown x%%d"
                        % (lv, d, tail.replace("_no", ", no "), long_px)))
            print("REVIEW", fname, flush=True)
        tier_tiles.append(row)
        show(0)
    scn.render.use_border = False
    set_paint(0, (1, 1, 1))

    # ---- contact sheet: 4 columns
    tiles = []
    for f in frames:
        if f["file"].startswith("tier_"):
            continue
        tiles.append(fit_tile(pixels(out / f["file"])))
    with tempfile.TemporaryDirectory() as tmp:
        for row in tier_tiles:
            for path, text in row:
                src = pixels(path)
                k = max(1, min(TILE[0] // src.shape[1], TILE[1] // src.shape[0]))
                text = text % k
                a = fit_tile(src, nearest=True)
                p = Path(tmp) / "t.png"
                img = bpy.data.images.new("t", TILE[0], TILE[1], alpha=False)
                img.pixels.foreach_set(a.ravel())
                img.filepath_raw, img.file_format = str(p), 'PNG'
                img.save()
                bpy.data.images.remove(img)
                label(p, text, True)
                tiles.append(pixels(p))
    cols = 4
    while len(tiles) % cols:
        tiles.append(fit_tile(np.zeros((2, 2, 4), np.float32)))
    rows = [np.concatenate(tiles[i:i + cols], axis=1) for i in range(0, len(tiles), cols)]
    sheet = np.concatenate(rows[::-1], axis=0)
    img = bpy.data.images.new("sheet", sheet.shape[1], sheet.shape[0], alpha=False)
    img.pixels.foreach_set(sheet.ravel())
    spath = out / ("%s_review_sheet.png" % name)
    img.filepath_raw, img.file_format = str(spath), 'PNG'
    img.save()
    settings = {"asset": str(adir), "class": cls, "blender": bpy.app.version_string,
                "engine": engine, "variant": args.variant, "paints": PAINTS,
                "lamp_gain": LAMP_GAIN, "cabin_gain": CABIN_GAIN, "night_set": NIGHT_SET,
                "tier_fov_deg": TIER_FOV, "tier_resolution": [1920, 1080],
                "bay_m": [bw, bl], "figure_m": 1.8, "frames": frames, "sheet": spath.name}
    if train is not None:
        settings["train"] = [list(line) for line in train]
    if renderer:
        settings["renderer"] = renderer
    (out / ("%s_review.json" % name)).write_text(json.dumps(settings, indent=1) + "\n")
    print("SHEET", spath)


if __name__ == "__main__":
    if not bpy.app.background:
        raise RuntimeError("run in a separate background Blender; this replaces its scene")
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("asset")
    p.add_argument("output")
    p.add_argument("--variant")
    p.add_argument("--with", dest="with_units", nargs="*", default=[], metavar="DIR",
                   help="a unit of a train: the other units' asset folders, for the train")
    p.add_argument("--engine", choices=["eevee", "cycles"], default="eevee",
                   help="not --cycles: the Cycles add-on reads the command line too and "
                        "refuses that as an abbreviation of its own options")
    p.add_argument("--samples", type=int, default=32)
    p.add_argument("--device", choices=["cpu", "gpu"],
                   help="with --engine cycles: gpu (the default) renders on the AMD HIP "
                        "device and fails where there is none; cpu on the CPU")
    main(p.parse_args(sys.argv[sys.argv.index("--") + 1:]))
