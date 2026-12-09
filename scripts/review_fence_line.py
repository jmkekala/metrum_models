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

Each piece's tier is chosen as the consumer switches by screen size: LOD1
from 1.8, LOD2 from 4 and LOD3 from 8 times its largest bounds dimension,
measured from the camera to the piece's centre (CLAUDE.md, LOD Budgets);
--tier N lays every piece at tier N instead. The camera is the consumer's
75-degree vertical FOV at 1920x1080; lighting, exposure and world follow
scripts/review_asset.py (AgX, its sky/ground environment and LIGHTS).

Views: near (eye level, 4 m off the first run), along (eye level down the
first run, grazing), corner (3 m off the corner, outside), inside (the
corner from the yard), slope (6 m off the sloping run), oblique (15 m),
far40 and far80 (40 and 80 m off the corner, 10 degrees up).

--variant NAME renders another finish; --texture-dir DIR renders with the
namesake PNGs in DIR (scripts/review_atlas_mips.py run on each piece into
one DIR) for a mip stress test; --tag names the run.
"""

import argparse
import math
import sys
from pathlib import Path

import bpy
from mathutils import Matrix, Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
from review_asset import LIGHTS, aim, direction, use_device  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
FAMILY = "verkkoaita"
ROLES = ("panel", "panel_half", "post")
SWITCH = (1.8, 4.0, 8.0)          # LOD1, LOD2, LOD3 from these times the largest dimension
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

    def __init__(self):
        self.mesh = {}
        for role in ROLES:
            name = f'{FAMILY}_{role}'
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
def ground_z(p, corner, dir_b):
    """Level ground, folding up at SLOPE beyond the corner along run B."""
    return SLOPE * max(0.0, (Vector((p[0], p[1])) - corner).dot(dir_b))


def layout():
    """[(role, matrix, centre, size)] for every piece of the test line:
    each bay's matrix maps its build frame onto the line (x scale, the
    shear z += k x, the turn, its pivot at the ground between its joints);
    each post's stands plumb on a joint at the ground."""
    dir_a = Vector((1.0, 0.0))
    turn = math.radians(180.0 - CORNER_DEG)
    dir_b = Vector((math.cos(turn), math.sin(turn)))
    length_a = sum((2.5 if r == "panel" else 1.25) * s for r, s in RUN_A)
    corner = Vector((length_a, 0.0))
    out, joints = [], [Vector((0.0, 0.0))]
    for run, d, start, k in ((RUN_A, dir_a, Vector((0.0, 0.0)), 0.0),
                             (RUN_B, dir_b, corner, SLOPE)):
        a = start.copy()
        rot = Matrix.Rotation(math.atan2(d.y, d.x), 4, 'Z')
        for role, s in run:
            w = (2.5 if role == "panel" else 1.25) * s
            mid = a + d * (w / 2.0)
            z = ground_z(mid, corner, dir_b)
            shear = Matrix.Identity(4)
            shear[2][0] = k                          # z += k x, after the x scale
            m = (Matrix.Translation((mid.x, mid.y, z)) @ rot @ shear
                 @ Matrix.Diagonal((s, 1.0, 1.0, 1.0)))
            out.append((role, m, Vector((mid.x, mid.y, z + 1.0)), max(w, 2.02)))
            a = a + d * w
            joints.append(a.copy())
    for j in joints:
        z = ground_z(j, corner, dir_b)
        out.append(("post", Matrix.Translation((j.x, j.y, z)), Vector((j.x, j.y, z + 1.0)), 2.06))
    return out, corner, dir_a, dir_b


def ground_mesh(col, corner, dir_b):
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
        verts += [(p.x, p.y, ground_z(p, corner, dir_b)) for p in poly]
    me = bpy.data.meshes.new('ground')
    me.from_pydata(verts, [], faces)
    me.materials.append(material('ground', (0.17, 0.18, 0.15)))
    ob = bpy.data.objects.new('ground', me)
    col.objects.link(ob)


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


def tier(cam_pos, centre, size, forced):
    if forced is not None:
        return forced
    d = (centre - cam_pos).length / size
    return sum(d >= k for k in SWITCH)


def main(args):
    scene, cam, sun = setup(args)
    K = Kit()
    if args.texture_dir or args.variant:
        K.substitute(args.texture_dir, args.variant)
    pieces, corner, dir_a, dir_b = layout()
    static = bpy.data.collections.new('static')
    scene.collection.children.link(static)
    ground_mesh(static, corner, dir_b)
    figure(static, (corner.x - 1.2, corner.y - 1.4, 0.0))
    args.out.mkdir(parents=True, exist_ok=True)
    tag = f'_{args.tag}' if args.tag else ''
    for view in args.views:
        pos, target = cameras(corner, dir_a, dir_b)[view]
        col = bpy.data.collections.new(view)
        scene.collection.children.link(col)
        counts = [0, 0, 0, 0]
        for role, m, centre, size in pieces:
            lv = tier(pos, centre, size, args.tier)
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
    p.add_argument('--views', nargs='+', choices=VIEWS, default=list(VIEWS))
    p.add_argument('--lights', nargs='+', choices=LIGHTS, default=['noon'])
    p.add_argument('--tier', type=int, choices=range(4))
    p.add_argument('--variant')
    p.add_argument('--texture-dir', type=Path)
    p.add_argument('--tag', default='')
    p.add_argument('--samples', type=int, default=32)
    p.add_argument('--device', choices=['cpu', 'gpu'], default='gpu')
    return p.parse_args(argv)


if __name__ == '__main__':
    main(parse())
