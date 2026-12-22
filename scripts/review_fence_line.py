# SPDX-License-Identifier: GPL-3.0-or-later

"""Lay the chain-link fence's exported pieces as the consumer would and
render them (scripts/verkkoaita.py; CLAUDE.md, Props, the fence kit).

Run in a separate background Blender process; it replaces its scene and
saves nothing but renders, under the git-ignored review/:

    blender -b -P scripts/review_fence_line.py -- \\
        --out review/review_2026_12_09_verkkoaita/line

The test line: a straight run on level ground of full and half bays at x
scales 0.80, 1.00 and 1.20, an outside corner of 127 degrees (an odd
angle) with a post on it, and a second run up a 15 % slope, its bays
sheared to the slope (z += 0.15 x) and stretched, ending in a free post.
Posts stand plumb on every joint axis, at the ground there. A 1.8 m figure
stands by the corner.

Each piece's tier is chosen at the distances the consumer measured for it
(SWITCH_M: December 2026, 1080p, 75-degree vertical FOV, switching by
screen size; the bays and gates LOD1 from 5.0 m, LOD2 from 9.9 m and LOD3
from 19.8 m, the post from 7.7, 15.4 and 30.9 m), from the camera to the
piece's centre; --tier N lays every piece at tier N instead, --gate-tier N
only the gates (the bays and posts keep the consumer's tiers), so a gate's
tier pair differs in the gate alone. The camera is
the consumer's 75-degree vertical FOV at 1920x1080; lighting, exposure and
world follow scripts/review_asset.py (AgX, its sky/ground environment and
LIGHTS).

Faces are culled from behind, as the consumer draws the kit's single-sided
materials: Cycles ignores a material's backface culling, so every imported
material is made transparent where it is backfacing (--no-cull draws both
sides, as Cycles otherwise would). It matters on a gate's far tiers, whose
leaf is a slab the frame's depth with the mesh on both faces.

Views: near (eye level, 4 m off the first run), along (eye level down the
first run, grazing), corner (3 m off the corner, outside), inside (the
corner from the yard), slope (6 m off the sloping run), oblique (15 m),
far40 and far80 (40 and 80 m off the corner, 10 degrees up).

--layout gate lays the gate test instead, on level ground: a straight
line with two openings, 4.5 m with verkkoaita_gate_4_5m_right on its far
edge and 6.0 m with verkkoaita_gate_6m_left on its near edge, both leaves
parked on the 15 m of fence between them; a regular post on every joint,
the catch posts and the gate-side posts on the openings' joint axes (the
sidecar's line.gate); one bay past the second opening, an outside corner of
127 degrees and a run beyond. --hands mirror mirrors the whole line in x, so
the other two hands stand in it (gate_4_5m_left, gate_6m_right). Views:
street and yard (eye level, 6 m off the parked leaves), opening (through
the 6 m opening from the street), corner (3 m off the corner, outside),
yard_oblique (15 m up and back in the yard), far40 and far80 (from the
street, 10 degrees up), and the switch views at the gates' LOD1, LOD2 and
LOD3 switch distances (render each with --tier N-1 and --tier N to compare
the pair): swK aims at the 6 m gate's parked leaf, ssK at the 4.5 m gate's
(K = 1, 2, 3), each from the street 30 degrees off face-on at eye level;
with _face face-on at eye level, _high 30 degrees off and 30 degrees up,
_yard face-on at eye level from the yard. The distance is from the camera
to the leaf's centre.

--variant NAME renders another finish; --texture-dir DIR renders with the
namesake PNGs in DIR (scripts/review_atlas_mips.py run on each piece into
one DIR) for a mip stress test; --tag names the run.

--family lauta_aita lays the board fence's pieces (scripts/lauta_aita.py)
as the same line instead of the chain-link fence's, its bays 2.0 and 1.0 m
and its square posts turned with the run they end (KITS); its switches are
the rule of thumb's, not measured. It has no gate layout.
"""

import argparse
import math
import sys
from pathlib import Path

import bpy
from mathutils import Matrix, Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
from review_asset import LIGHTS, aim, cull_backfaces, direction, use_device  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
FAMILY = "verkkoaita"
ROLES = ("panel", "panel_half", "post")
GATES = ("gate_4_5m_left", "gate_4_5m_right", "gate_6m_left", "gate_6m_right")
SW_KINDS = ("", "_face", "_high", "_yard")
SW_VIEWS = tuple(f"{g}{k}{kind}" for g in ("sw", "ss") for k in (1, 2, 3) for kind in SW_KINDS)
GATE_VIEWS = ("street", "yard", "opening", "corner", "yard_oblique", "far40",
              "far80") + SW_VIEWS
# The consumer's switch distances (LOD1, LOD2, LOD3), metres from the camera
# to the piece's centre, as it measured them by screen size.
SWITCH_M = {"panel": (5.0, 9.9, 19.8), "panel_half": (5.0, 9.9, 19.8),
            "post": (7.7, 15.4, 30.9), "gate": (5.0, 9.9, 19.8)}
# The kits this script lays: the full and half bay's pitch, the pieces, the
# height a piece's centre stands at, a bay's least size, a post's height,
# whether a post turns with its run (a square one), and the switch
# distances. The board fence's are CLAUDE.md's rule of thumb, about 1.8, 4
# and 8 times a full bay's 2 m, and a post's 1.24 m.
KITS = {"verkkoaita": dict(pitch=(2.5, 1.25), roles=ROLES + GATES, mid=1.0, least=2.02,
                           post=2.06, turn=False, switch=SWITCH_M),
        "lauta_aita": dict(pitch=(2.0, 1.0), roles=ROLES, mid=0.6, least=1.20, post=1.24,
                           turn=True, switch={"panel": (3.6, 8.0, 16.0),
                                              "panel_half": (3.6, 8.0, 16.0),
                                              "post": (2.2, 5.0, 9.9)})}
CORNER_DEG = 127.0                # the outside corner's interior angle
SLOPE = 0.15
RUN_A = (("panel", 1.0), ("panel", 0.8), ("panel_half", 1.0), ("panel", 1.2),
         ("panel_half", 1.2), ("panel", 1.0))
RUN_B = (("panel", 1.0), ("panel_half", 0.8), ("panel", 1.2), ("panel", 1.0))
VIEWS = ("near", "along", "corner", "inside", "slope", "oblique", "far40", "far80")


# ------------------------------------------------------------------ scene
def setup(args):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.render.engine = 'CYCLES'
    args.renderer = use_device(scene, args.device)
    scene.cycles.samples = args.samples
    scene.cycles.use_denoising = True
    scene.cycles.seed = 42
    scene.cycles.max_bounces = 4
    scene.cycles.diffuse_bounces = 2
    scene.cycles.transparent_max_bounces = 16
    scene.render.resolution_x, scene.render.resolution_y = 1920, 1080
    scene.render.image_settings.file_format = 'PNG'
    scene.render.image_settings.color_mode = 'RGB'
    scene.view_settings.view_transform = 'AgX'
    scene.view_settings.look = 'None'
    scene.view_settings.exposure = 0
    world = bpy.data.worlds.new('Review environment')
    world.use_nodes = True
    scene.world = world
    nodes, links = world.node_tree.nodes, world.node_tree.links
    tex = nodes.new('ShaderNodeTexCoord')
    sep = nodes.new('ShaderNodeSeparateXYZ')
    ramp = nodes.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].position = 0.0
    ramp.color_ramp.elements[0].color = (0.28, 0.29, 0.31, 1)
    ramp.color_ramp.elements[1].position = 0.8
    ramp.color_ramp.elements[1].color = (0.38, 0.55, 0.80, 1)
    links.new(tex.outputs['Normal'], sep.inputs[0])
    links.new(sep.outputs['Z'], ramp.inputs[0])
    links.new(ramp.outputs[0], nodes.get('Background').inputs['Color'])
    sun = bpy.data.objects.new('Review sun', bpy.data.lights.new('Review sun', 'SUN'))
    sun.data.angle = math.radians(1)
    scene.collection.objects.link(sun)
    cam = bpy.data.objects.new('Review camera', bpy.data.cameras.new('Review camera'))
    scene.collection.objects.link(cam)
    scene.camera = cam
    cam.data.sensor_fit = 'VERTICAL'
    cam.data.sensor_height = 24
    cam.data.lens = 24 / (2 * math.tan(math.radians(37.5)))
    cam.data.clip_start = 0.05
    cam.data.clip_end = 2000
    return scene, cam, sun


def material(name, rgb, rough=0.9):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    b = mat.node_tree.nodes.get('Principled BSDF')
    b.inputs['Base Color'].default_value = (*rgb, 1)
    b.inputs['Roughness'].default_value = rough
    return mat


def import_glb(path):
    kw = {}
    if 'import_pack_images' in bpy.ops.import_scene.gltf.get_rna_type().properties:
        kw['import_pack_images'] = False
    old = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=str(path), **kw)
    new = list(set(bpy.data.objects) - old)
    meshes = [o for o in new if o.type == 'MESH']
    data = meshes[0].data
    for o in new:
        bpy.data.objects.remove(o)
    return data


class Kit:
    """Every piece's four tiers as template meshes; a bay is laid as its
    own copy of a tier, scaled and sheared as the consumer does."""

    def __init__(self, family=FAMILY):
        self.mesh = {}
        for role in KITS[family]["roles"]:
            name = f'{family}_{role}'
            for lv in range(4):
                p = ROOT / 'props' / 'boundary' / name / 'export' / f'{name}_lod{lv}.glb'
                self.mesh[role, lv] = import_glb(p)

    def substitute(self, texture_dir=None, variant=None):
        """Point every image at another finish (*variant*) and/or at its
        namesake in *texture_dir* (diagnostic mips)."""
        for im in bpy.data.images:
            if im.source != 'FILE':
                continue
            path = Path(bpy.path.abspath(im.filepath))
            name = path.name
            if variant:
                for key in ('_cutout_albedo_', '_albedo_'):
                    if key in name:
                        name = name.split(key)[0] + key + variant + '.png'
                        break
            rep = (texture_dir or path.parent) / name
            if not rep.is_file():
                raise RuntimeError(f'Missing substitute {rep}')
            im.filepath = str(rep)
            im.reload()

    def place(self, col, role, level, matrix):
        me = self.mesh[role, level].copy()
        me.transform(matrix)
        ob = bpy.data.objects.new(f'{role}_lod{level}', me)
        col.objects.link(ob)
        return ob


# ----------------------------------------------------------------- layout
def ground_z(p, corner, dir_b, slope=SLOPE):
    """Level ground, folding up at *slope* beyond the corner along run B."""
    return slope * max(0.0, (Vector((p[0], p[1])) - corner).dot(dir_b))


def layout(family=FAMILY):
    """[(role, matrix, centre, size)] for every piece of the test line:
    each bay's matrix maps its build frame onto the line (x scale, the
    shear z += k x, the turn, its pivot at the ground between its joints);
    each post's stands plumb on a joint at the ground."""
    kit = KITS[family]
    full, half, mid_z = *kit["pitch"], kit["mid"]
    dir_a = Vector((1.0, 0.0))
    turn = math.radians(180.0 - CORNER_DEG)
    dir_b = Vector((math.cos(turn), math.sin(turn)))
    length_a = sum((full if r == "panel" else half) * s for r, s in RUN_A)
    corner = Vector((length_a, 0.0))
    out, joints = [], [(Vector((0.0, 0.0)), dir_a)]
    for run, d, start, k in ((RUN_A, dir_a, Vector((0.0, 0.0)), 0.0),
                             (RUN_B, dir_b, corner, SLOPE)):
        a = start.copy()
        rot = Matrix.Rotation(math.atan2(d.y, d.x), 4, 'Z')
        for role, s in run:
            w = (full if role == "panel" else half) * s
            mid = a + d * (w / 2.0)
            z = ground_z(mid, corner, dir_b)
            shear = Matrix.Identity(4)
            shear[2][0] = k                          # z += k x, after the x scale
            m = (Matrix.Translation((mid.x, mid.y, z)) @ rot @ shear
                 @ Matrix.Diagonal((s, 1.0, 1.0, 1.0)))
            out.append((role, m, Vector((mid.x, mid.y, z + mid_z)),
                        max(w, kit["least"])))
            a = a + d * w
            joints.append((a.copy(), d))
    for j, d in joints:
        z = ground_z(j, corner, dir_b)
        m = Matrix.Translation((j.x, j.y, z))
        if kit["turn"]:
            m = m @ Matrix.Rotation(math.atan2(d.y, d.x), 4, 'Z')
        out.append(("post", m, Vector((j.x, j.y, z + mid_z)), kit["post"]))
    return out, corner, dir_a, dir_b


def ground_mesh(col, corner, dir_b, slope=SLOPE):
    """Two planar regions meeting on the fold line through the corner."""
    R = 400.0
    square = [Vector((-R, -R)), Vector((R, -R)), Vector((R, R)), Vector((-R, R))]

    def clip(poly, sign):
        res = []
        for i, p in enumerate(poly):
            q = poly[(i + 1) % len(poly)]
            dp, dq = sign * (p - corner).dot(dir_b), sign * (q - corner).dot(dir_b)
            if dp >= 0:
                res.append(p)
            if (dp >= 0) != (dq >= 0):
                res.append(p + (q - p) * (dp / (dp - dq)))
        return res
    verts, faces = [], []
    for sign in (-1.0, 1.0):
        poly = clip(square, sign)
        faces.append(tuple(range(len(verts), len(verts) + len(poly))))
        verts += [(p.x, p.y, ground_z(p, corner, dir_b, slope)) for p in poly]
    me = bpy.data.meshes.new('ground')
    me.from_pydata(verts, [], faces)
    me.materials.append(material('ground', (0.17, 0.18, 0.15)))
    ob = bpy.data.objects.new('ground', me)
    col.objects.link(ob)


# ------------------------------------------------------------ gate layout
GATE_RUN = (("panel", 1.2), ("panel", 1.0), ("panel", 0.8), ("panel", 1.0), ("panel", 0.8),
            ("panel", 1.0), ("panel_half", 1.2))            # 15.0 m between the openings
POST_R = 0.033


def gate_facts(role):
    import json
    p = ROOT / 'props' / 'boundary' / f'{FAMILY}_{role}' / 'export' / f'{FAMILY}_{role}.model.json'
    return json.loads(p.read_text())['line']


def layout_gate(mirror=False):
    """[(role, matrix, centre, size)] for the gate test, every gate placed by
    its sidecar's joints: three bays, the 4.5 m opening (its catch post
    the run's end), the right-hand gate on its far edge; GATE_RUN; the 6 m
    opening with the left-hand gate on its near edge; one bay, the corner,
    three bays. *mirror* mirrors it all in x and swaps every gate's hand."""
    turn = math.radians(180.0 - CORNER_DEG)
    out, joints, gates = [], [], []

    def bays(a, d, run):
        rot = Matrix.Rotation(math.atan2(d.y, d.x), 4, 'Z')
        joints.append(a.copy())
        for role, s in run:
            w = (2.5 if role == "panel" else 1.25) * s
            mid = a + d * (w / 2.0)
            m = Matrix.Translation((mid.x, mid.y, 0.0)) @ rot @ Matrix.Diagonal((s, 1, 1, 1))
            out.append((role, m, Vector((mid.x, mid.y, 1.0)), max(w, 2.02)))
            a = a + d * w
            joints.append(a.copy())
        return a
    ex = Vector((1.0, 0.0))
    a = bays(Vector((-7.5, 0.0)), ex, (("panel", 1.0),) * 3)
    for role in ("gate_4_5m_right", "gate_6m_left"):
        ln = gate_facts(role)
        if role.endswith("right"):           # its far joint is the run's end post
            pivot = a.x - ln['joints_x'][1]
            a = Vector((pivot + ln['joints_x'][0], 0.0))
            a = bays(a, ex, GATE_RUN)
        else:                                # its near joint ends the run
            pivot = a.x - ln['joints_x'][0]
            a = Vector((pivot + ln['joints_x'][1], 0.0))
        g = ln['gate']
        lo, hi = g['park_x']
        gates.append((role, pivot, Vector((pivot + (lo + hi) / 2.0, 0.2, 1.0)), hi - lo))
    a = bays(a, ex, (("panel", 1.0),))
    corner = a.copy()
    dir_b = Vector((math.cos(turn), math.sin(turn)))
    bays(corner, dir_b, (("panel", 1.0), ("panel_half", 1.0), ("panel", 1.2)))
    for j in joints:
        out.append(("post", Matrix.Translation((j.x, j.y, 0.0)), Vector((j.x, j.y, 1.0)), 2.06))
    for role, pivot, centre, size in gates:
        out.append((role, Matrix.Translation((pivot, 0.0, 0.0)), centre, size))
    if mirror:
        S = Matrix.Diagonal((-1.0, 1.0, 1.0, 1.0))
        swap = {"left": "right", "right": "left"}

        def hand(role):
            if not role.startswith("gate"):
                return role
            base, side = role.rsplit("_", 1)
            return base + "_" + swap[side]
        out = [(hand(r), S @ m @ S, Vector((-c.x, c.y, c.z)), sz) for r, m, c, sz in out]
        corner, dir_b = Vector((-corner.x, corner.y)), Vector((-dir_b.x, dir_b.y))
    return out, corner, dir_b


def gate_cameras(pieces, corner, dir_b, mirror):
    """{view: (camera position, target)} for the gate test; the street is -Y."""
    sx = -1.0 if mirror else 1.0
    big = [(c, sz) for r, m, c, sz in pieces if r.startswith("gate_6m")][0]
    small = [(c, sz) for r, m, c, sz in pieces if r.startswith("gate_4_5m")][0]
    park = (big[0] + small[0]) * 0.5
    opening = [m.translation.x for r, m, c, sz in pieces if r.startswith("gate_6m")][0] \
        + sx * 3.0
    bis = (Vector((-sx, 0.0)) + dir_b).normalized()

    def v(x, y, z):
        return Vector((x, y, z))

    def sw(gate, k, kind):
        """The gate's leaf from *k*'s switch distance: from the street 30
        degrees off face-on toward the leaf's tail, at eye level; face-on;
        raised 30 degrees; or face-on from the yard."""
        c = gate[0]
        d = SWITCH_M["gate"][k - 1]
        az = 0.0 if kind in ("_face", "_yard") else math.radians(30)
        el = math.radians(30) if kind == "_high" else 0.0
        fwd = 1.0 if kind == "_yard" else -1.0
        off = Vector((math.sin(az) * sx * math.cos(el), fwd * math.cos(az) * math.cos(el), 0.0))
        p = c + off * d
        z = c.z + d * math.sin(el) if el else 1.6
        return v(p.x, p.y, z), c
    sws = {f"{g}{k}{kind}": sw(gate, k, kind) for g, gate in (("sw", big), ("ss", small))
           for k in (1, 2, 3) for kind in SW_KINDS}
    return dict(sws, **{
        "street": (v(park.x, -6.0, 1.6), v(park.x, 0.0, 1.0)),
        "yard": (v(park.x, 6.0, 1.6), v(park.x, 0.0, 1.0)),
        "opening": (v(opening, -8.0, 1.6), v(opening, 4.0, 1.0)),
        "corner": (v(corner.x - bis.x * 3.0, corner.y - bis.y * 3.0, 1.6), v(corner.x, corner.y, 1.0)),
        "yard_oblique": (v(park.x - sx * 6.0, 15.0, 6.0), v(park.x, 0.0, 1.0)),
        "far40": (v(park.x, -40.0, 40.0 * math.tan(math.radians(10)) + 1.0), v(park.x, 0.0, 1.0)),
        "far80": (v(park.x, -80.0, 80.0 * math.tan(math.radians(10)) + 1.0), v(park.x, 0.0, 1.0)),
    })


def figure(col, loc):
    """A 1.8 m standing figure of boxes and a round head."""
    import bmesh
    mat = material('figure', (0.06, 0.055, 0.05))
    x, y, z = loc
    boxes = (((-0.085, 0.0), (0.13, 0.16), (0.0, 0.86)), ((0.085, 0.0), (0.13, 0.16), (0.0, 0.86)),
             ((0.0, 0.0), (0.34, 0.20), (0.84, 1.10)), ((0.0, 0.0), (0.38, 0.22), (1.10, 1.40)),
             ((0.0, 0.0), (0.46, 0.20), (1.38, 1.47)), ((-0.255, 0.0), (0.08, 0.10), (0.80, 1.45)),
             ((0.255, 0.0), (0.08, 0.10), (0.80, 1.45)), ((0.0, 0.0), (0.10, 0.10), (1.46, 1.57)))
    bm = bmesh.new()
    for (cx, cy), (w, d), (z0, z1) in boxes:
        g = bmesh.ops.create_cube(bm, size=1.0)
        for v in g["verts"]:
            v.co.x = x + cx + v.co.x * w
            v.co.y = y + cy + v.co.y * d
            v.co.z = z + z0 + (v.co.z + 0.5) * (z1 - z0)
    g = bmesh.ops.create_uvsphere(bm, u_segments=12, v_segments=8, radius=0.115)
    for v in g["verts"]:
        v.co.x, v.co.y, v.co.z = x + v.co.x * 0.85, y + v.co.y, z + 1.685 + v.co.z
    me = bpy.data.meshes.new('figure')
    bm.to_mesh(me)
    bm.free()
    me.materials.append(mat)
    ob = bpy.data.objects.new('figure', me)
    col.objects.link(ob)


def cameras(corner, dir_a, dir_b):
    """{view: (camera position, target)}; the street side is -Y of run A."""
    out_n = Vector((0.0, -1.0))
    mid_a = corner * 0.5
    bis = (-dir_a + dir_b).normalized()            # into the corner's inside (the yard)
    mid_b = corner + dir_b * 4.5
    nb = Vector((dir_b.y, -dir_b.x))                # run B's outside
    zb = SLOPE * 4.5

    def v(p, z):
        return Vector((p.x, p.y, z))
    return {
        "near": (v(mid_a + out_n * 4.0, 1.6), v(mid_a, 1.1)),
        "along": (v(Vector((-6.0, -0.6)), 1.6), v(corner, 1.0)),
        "corner": (v(corner - bis * 3.0, 1.6), v(corner, 1.0)),
        "inside": (v(corner + bis * 4.0 - dir_a * 2.0, 1.6), v(corner, 1.0)),
        "slope": (v(mid_b + nb * 6.0, zb + 1.6), v(mid_b, zb + 1.0)),
        "oblique": (v(corner - bis * 15.0 - dir_a * 3.0, 6.0), v(corner - dir_a * 3.0, 1.0)),
        "far40": (v(corner - bis * 40.0, 40.0 * math.tan(math.radians(10)) + 1.0), v(corner, 1.0)),
        "far80": (v(corner - bis * 80.0, 80.0 * math.tan(math.radians(10)) + 1.0), v(corner, 1.0)),
    }


def tier(cam_pos, centre, role, forced, gate_forced=None, switch=SWITCH_M):
    if forced is not None:
        return forced
    if gate_forced is not None and role.startswith("gate"):
        return gate_forced
    d = (centre - cam_pos).length
    return sum(d >= k for k in switch["gate" if role.startswith("gate") else role])


def main(args):
    scene, cam, sun = setup(args)
    K = Kit(args.family)
    if args.texture_dir or args.variant:
        K.substitute(args.texture_dir, args.variant)
    if args.cull:
        cull_backfaces()
    static = bpy.data.collections.new('static')
    scene.collection.children.link(static)
    if args.layout == 'gate':
        mirror = args.hands == 'mirror'
        pieces, corner, dir_b = layout_gate(mirror)
        ground_mesh(static, corner, dir_b, 0.0)
        views = gate_cameras(pieces, corner, dir_b, mirror)
        fx = [c.x for r, m, c, sz in pieces if r.startswith("gate_4_5m")][0]
        figure(static, (fx, -1.0, 0.0))
    else:
        pieces, corner, dir_a, dir_b = layout(args.family)
        ground_mesh(static, corner, dir_b)
        views = cameras(corner, dir_a, dir_b)
        figure(static, (corner.x - 1.2, corner.y - 1.4, 0.0))
    bad = [v for v in args.views if v not in views]
    if bad:
        raise SystemExit(f'views {bad} are not in the {args.layout} layout')
    args.out.mkdir(parents=True, exist_ok=True)
    tag = f'_{args.tag}' if args.tag else ''
    for view in args.views:
        pos, target = views[view]
        col = bpy.data.collections.new(view)
        scene.collection.children.link(col)
        counts = [0, 0, 0, 0]
        for role, m, centre, size in pieces:
            lv = tier(pos, centre, role, args.tier, args.gate_tier,
                      KITS[args.family]["switch"])
            counts[lv] += 1
            K.place(col, role, lv, m)
        cam.location = pos
        aim(cam, target)
        for light in args.lights:
            elev, azim, strength, colour, env = LIGHTS[light]
            sun.location = direction(azim, elev) * 100
            aim(sun, (0, 0, 0))
            sun.data.energy = strength
            sun.data.color = colour
            scene.world.node_tree.nodes['Background'].inputs['Strength'].default_value = env
            scene.render.filepath = str(args.out / f'{view}_{light}{tag}.png')
            bpy.ops.render.render(write_still=True)
            print(view, light, 'tiers', counts, scene.render.filepath)
        bpy.data.collections.remove(col)


def parse():
    argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
    p = argparse.ArgumentParser()
    p.add_argument('--out', type=Path, required=True)
    p.add_argument('--family', choices=sorted(KITS), default=FAMILY)
    p.add_argument('--layout', choices=['line', 'gate'], default='line')
    p.add_argument('--hands', choices=['canonical', 'mirror'], default='canonical')
    p.add_argument('--views', nargs='+', choices=sorted(set(VIEWS + GATE_VIEWS)))
    p.add_argument('--lights', nargs='+', choices=LIGHTS, default=['noon'])
    p.add_argument('--tier', type=int, choices=range(4))
    p.add_argument('--gate-tier', type=int, choices=range(4),
                   help='lay the gates at this tier, every other piece at its own')
    p.add_argument('--variant')
    p.add_argument('--texture-dir', type=Path)
    p.add_argument('--tag', default='')
    p.add_argument('--samples', type=int, default=32)
    p.add_argument('--device', choices=['cpu', 'gpu'], default='gpu')
    p.add_argument('--no-cull', dest='cull', action='store_false',
                   help='draw faces from behind too (Cycles ignores backface culling)')
    args = p.parse_args(argv)
    if args.layout == 'gate' and args.family != FAMILY:
        p.error('only the chain-link fence has gates')
    if args.views is None:
        args.views = list(GATE_VIEWS if args.layout == 'gate' else VIEWS)
    return args


if __name__ == '__main__':
    main(parse())
