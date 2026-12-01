# SPDX-License-Identifier: GPL-3.0-or-later

"""Lay a plinth kit's exported pieces as the consumer would and render them.

Run in a separate background Blender process; it replaces its scene and
saves nothing but renders (CLAUDE.md, Blender MCP Workflow: working renders
under the git-ignored review/):

    blender -b -P scripts/review_plinth_wall.py -- kivijalka_betoni \\
        --out review/review_2026_11_30/plinth

From the kit's exported LOD0 files (props/plinth/<kit>_<role>/export/), each
setup builds a podium: a front wall along +X (the street at -Y) and a side
wall round a 90-degree outside corner, closed by the corner post, each wall
laid in bands 3.000 m tall hung from the podium's top, in whole modules
stretched by the wall's one factor (L / round(L)). A sloping ground surface
cuts the bands. Panels follow the consumer's rule by how much of a band
shows over a panel's width (under 1.2 m a plain wall, 1.2 to 2.7 cellar
lights, more a storey of windows), with plain walls mixed in where a whole
storey shows. The street door is hung by its sill at the higher pavement
height under it, over a wall panel and, in the test walls, over a window
panel too; the garage on the gentler slope; a 1.8 m figure beside the door.

Setups:
    wall08, wall12, wall25
                     the test wall on an 8 %, a 12 % and a 25 % street, the
                     front wall stretched 0.92 and the side 1.08; the garage
                     only on the 8 % street (it needs a fall of 0.30 m or
                     less across its 3 m)
    <building>       an exported catalog building's LOD0 on a podium of
                     its plan bounds on a 12 % street (--buildings)

Renders per setup: face-on, oblique and eye level from the street by day
(the review's noon sun), the oblique at night with the emission on; for the
test walls also close seam frames (orthographic, about 19 px a texel)
across and down at band joints, front-lit and raking. Lighting, exposure,
camera and world follow scripts/review_asset.py (AgX, 50-degree vertical
FOV, its sky/ground environment and its LIGHTS).

--texture-dir DIR renders with the namesake PNGs in DIR instead, for a mip
stress test (scripts/review_atlas_mips.py, run on each piece into one DIR);
--tag names the run, --no-seams skips the close-ups.
"""

import argparse
import math
import sys
from pathlib import Path

import bpy
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
import plinth_kit as PK  # noqa: E402
from review_asset import LIGHTS, aim, direction, use_device  # noqa: E402
from window_emission import set_imported_state  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
BUILDINGS = ("buildings/residential/rivitalo_two_storey",
             "buildings/residential/rivitalo_brick_gable",
             "buildings/commercial/parturi_brick_pyramid",
             "buildings/commercial/kampaamo_tile_corner",
             "buildings/commercial/lippakioski_corner_glazed",
             "buildings/service/brick_clocktower_hall",
             "buildings/residential/rintamamiestalo_side_entry")
SLOTS = (4, 4, 2, 4, 1, 4, 2, 1, 4, 4, 2, 1)       # module widths along a wall, repeated
MIX = ("window", "window", "wall", "window", "wall", "window", "wall")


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
    cam.data.lens = 24 / (2 * math.tan(math.radians(25)))
    cam.data.clip_end = 2000
    return scene, cam, sun


def material(name, rgb, rough=0.9):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    b = mat.node_tree.nodes.get('Principled BSDF')
    b.inputs['Base Color'].default_value = (*rgb, 1)
    b.inputs['Roughness'].default_value = rough
    return mat


def mesh_object(name, verts, faces, mat, col):
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    me.materials.append(mat)
    ob = bpy.data.objects.new(name, me)
    col.objects.link(ob)
    return ob


def import_glb(path):
    kw = {}
    if 'import_pack_images' in bpy.ops.import_scene.gltf.get_rna_type().properties:
        kw['import_pack_images'] = False
    old = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=str(path), **kw)
    new = [o for o in set(bpy.data.objects) - old]
    meshes = [o for o in new if o.type == 'MESH']
    for o in new:
        for c in list(o.users_collection):
            c.objects.unlink(o)
    return meshes


class Kit:
    """The kit's pieces as template meshes, placed as linked objects."""

    def __init__(self, kit):
        self.kit, self.mesh = kit, {}
        for role in PK.ROLES:
            p = ROOT / 'props' / 'plinth' / f'{kit}_{role}' / 'export' / f'{kit}_{role}_lod0.glb'
            if p.is_file():
                self.mesh[role] = import_glb(p)[0].data
        self.materials = {m for me in self.mesh.values() for m in me.materials if m}

    def substitute(self, texture_dir):
        """Point every imported image at its namesake in *texture_dir* (the
        diagnostic mips of scripts/review_atlas_mips.py)."""
        for im in bpy.data.images:
            if im.source == 'FILE':
                rep = texture_dir / Path(bpy.path.abspath(im.filepath)).name
                if not rep.is_file():
                    raise RuntimeError(f'Missing substitute {rep}')
                im.filepath = str(rep)
                im.reload()

    def place(self, col, role, loc, rot_z=0.0, sx=1.0):
        ob = bpy.data.objects.new(f'{role}', self.mesh[role])
        ob.location = loc
        ob.rotation_euler = (0.0, 0.0, rot_z)
        ob.scale = (sx, 1.0, 1.0)
        col.objects.link(ob)
        return ob

    def lights(self, on):
        for m in self.materials:
            if any(n.type == 'TEX_IMAGE' and n.image and n.image.name.endswith('_emission.png')
                   for n in m.node_tree.nodes):
                set_imported_state(m, float(on))


# ----------------------------------------------------------------- layout
class Wall:
    """A wall of the podium: origin *o* (the run's start on the mounting
    plane), unit direction *t* along it (the panels' local +X), its length,
    and the ground over it (a function of a world plan point)."""

    def __init__(self, o, t, length, ground, rot_z):
        self.o, self.t, self.length = Vector(o), Vector(t), length
        self.ground, self.rot_z = ground, rot_z
        self.n = max(1, round(length))
        self.f = length / self.n

    def at(self, s):
        return self.o + self.t * s

    def gmax(self, s0, s1):
        return max(self.ground(self.at(s)) for s in (s0, s1, (s0 + s1) / 2))

    def gmin(self, s0, s1):
        return min(self.ground(self.at(s)) for s in (s0, s1, (s0 + s1) / 2))


def plan_wall(wall, top, mix_seed=0):
    """Bands from *top* down to the lowest ground, each in slots of SLOTS
    modules: [[band, zb, s0, s1, k, kind, shows]], kind by how much of the
    band shows over the slot's whole width (the consumer's rule: under
    1.2 m a plain wall, 1.2 to under 2.7 cellar lights, 2.7 or more full
    windows), plain walls mixed in where a whole storey shows. A slot that
    cannot take its kind's panel (a cellar on 2 m or 1 m, a window on 1 m)
    is laid as plain wall."""
    plan = []
    lowest = min(wall.ground(wall.at(s)) for s in (0.0, wall.length))
    zb, band = top - PK.STOREY, 0
    while zb + PK.STOREY > lowest - 1e-6:
        m, i = 0, mix_seed + band * 3
        while m < wall.n:
            k = min(SLOTS[(i + band) % len(SLOTS)], wall.n - m)
            k = 2 if k == 3 else k
            s0, s1 = m * wall.f, (m + k) * wall.f
            shows = zb + PK.STOREY - max(wall.gmax(s0, s1), zb)
            # laid wherever any of it is above ground; its kind by the least that shows
            if zb + PK.STOREY > wall.gmin(s0, s1) + 1e-6:
                kind = ("wall" if shows < 1.2 else "cellar" if shows < 2.7
                        else MIX[(i * 7 + band) % len(MIX)])
                plan.append([band, zb, s0, s1, k, kind, shows])
            m, i = m + k, i + 1
        zb -= PK.STOREY
        band += 1
    return plan


def lay_wall(K, col, wall, plan):
    """Place *plan*'s panels; returns [(role, s0, s1, zb)]."""
    laid = []
    for band, zb, s0, s1, k, kind, shows in plan:
        assert kind != "window" or shows >= 2.7 - 1e-9, "a window where under 2.7 m shows"
        assert kind != "cellar" or 1.2 - 1e-9 <= shows < 2.7, "a cellar outside 1.2-2.7 m"
        if kind == "cellar" and k == 4:
            roles = [("cellar_4", 4)]
        elif kind == "window" and k == 4:
            roles = [("window_4", 4)]
        elif kind == "window" and k == 2:
            roles = [("window_2", 2)]
        elif k == 4:
            roles = [("wall_4", 4)]
        else:
            roles = [("wall_1", 1)] * k
        a = s0
        for role, kk in roles:
            b = a + kk * wall.f
            c = wall.at((a + b) / 2)
            K.place(col, role, (c.x, c.y, zb), wall.rot_z, wall.f)
            laid.append((role, a, b, zb))
            a = b
    return laid


def hang(K, col, wall, role, s_centre):
    """The door or garage over the wall at *s_centre* as the consumer hangs
    it: by its sill, at the higher of the two pavement heights under its
    width, so the leaf is never buried and the base shows on the low side;
    returns the sill height. A garage is laid only where the pavement falls
    0.30 m or less across it (its base)."""
    hw = PK.ROLES[role].width / 2.0
    sill_off = PK.DOOR_SILL if role == "door" else PK.GARAGE_SILL
    sill = max(wall.ground(wall.at(s_centre - hw)), wall.ground(wall.at(s_centre + hw)))
    if role == "garage" and sill - wall.gmin(s_centre - hw, s_centre + hw) > PK.GARAGE_SILL + 1e-9:
        raise ValueError("the pavement falls %.2f m across the garage: over its %.2f base"
                         % (sill - wall.gmin(s_centre - hw, s_centre + hw), PK.GARAGE_SILL))
    c = wall.at(s_centre)
    K.place(col, role, (c.x, c.y, sill - sill_off), wall.rot_z)
    return sill


def figure(col, loc):
    """A 1.8 m standing figure, facing the wall: legs, hips and torso,
    shoulders, arms, neck and a round head; never part of a piece."""
    import bmesh
    mat = bpy.data.materials.get('figure') or material('figure', (0.06, 0.055, 0.05))
    x, y, z = loc
    boxes = (((-0.085, 0.0), (0.13, 0.16), (0.0, 0.86)),      # legs
             ((0.085, 0.0), (0.13, 0.16), (0.0, 0.86)),
             ((0.0, 0.0), (0.34, 0.20), (0.84, 1.10)),        # hips
             ((0.0, 0.0), (0.38, 0.22), (1.10, 1.40)),        # chest
             ((0.0, 0.0), (0.46, 0.20), (1.38, 1.47)),        # shoulders
             ((-0.255, 0.0), (0.08, 0.10), (0.80, 1.45)),     # arms
             ((0.255, 0.0), (0.08, 0.10), (0.80, 1.45)),
             ((0.0, 0.0), (0.10, 0.10), (1.46, 1.57)))        # neck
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


def window_door_slot(wall, plan, taken):
    """A street door over a window panel at the pavement's height: a window
    (laid by the rule: 2.7 m or more shows over its whole width) in the band
    the door's sill falls in. Returns (row, centre) or None."""
    best = None
    for row in plan:
        band, zb, s0, s1, k, kind, shows = row
        if shows < 2.7 or k < 2:
            continue
        centres = [s0 + wall.f, s0 + 3 * wall.f] if k == 4 else [(s0 + s1) / 2]
        for c in centres:
            if c < 0.9 or c > wall.length - 0.9 or any(abs(c - t) < 2.8 for t in taken):
                continue
            sill = max(wall.ground(wall.at(c - 0.8)), wall.ground(wall.at(c + 0.8)))
            if zb <= sill < zb + 0.3 and (best is None or c < best[1]):
                best = (row, c)
    return best


def wall_door_slot(wall, plan, target, taken):
    """A street door over plain wall: the position nearest *target* whose
    rows in the band its sill falls in may all be plain wall by the rule.
    Returns (rows, centre) or None."""
    best = None
    for i in range(int(wall.length * 20)):
        c = 0.9 + i * 0.05
        if c > wall.length - 0.9:
            break
        if any(abs(c - t) < 2.8 for t in taken):
            continue
        sill = max(wall.ground(wall.at(c - 0.8)), wall.ground(wall.at(c + 0.8)))
        rows = [r for r in plan if r[1] <= sill < r[1] + PK.STOREY
                and r[2] < c + 0.8 and r[3] > c - 0.8]
        if rows and all(r[5] != "window" or r[6] >= 2.7 for r in rows) and \
                all(not (r[5] == "cellar" and r[4] == 4) for r in rows):
            if best is None or abs(c - target) < abs(best[1] - target):
                best = (rows, c)
    return best


def podium(K, col, width, depth, slope, side_slope, top, building=None,
           doors=(), window_door=None, garage=None):
    """The podium of plan *width* x *depth* (Blender x 0..width, y 0..depth,
    the street at -Y), its top at *top* over the street corner (width, 0),
    the ground falling toward that corner at *slope* along the front and
    rising into the lot at *side_slope* along the side. *doors* are targets
    for street doors over plain wall; *window_door* asks for one more over
    a window panel the rule laid; *garage* the garage's distance. Returns
    None when no such places exist at this *top*."""
    def ground(p):
        return slope * (width - p.x) + side_slope * max(p.y, 0.0)

    front = Wall((0, 0, 0), (1, 0, 0), width, ground, 0.0)
    side = Wall((width, 0, 0), (0, 1, 0), depth, ground, math.pi / 2)
    fplan, splan = plan_wall(front, top, 0), plan_wall(side, top, 5)
    taken = [garage] if garage is not None else []
    door_at = []
    if window_door:
        found = window_door_slot(front, fplan, taken)
        if found is None:
            return None
        found[0][5] = "window"
        door_at.append(found[1])
        taken.append(found[1])
    for target in doors:
        found = wall_door_slot(front, fplan, target, taken)
        if found is None:
            return None
        for r in found[0]:
            r[5] = "wall"
        door_at.append(found[1])
        taken.append(found[1])
    laid = {"front": lay_wall(K, col, front, fplan), "side": lay_wall(K, col, side, splan)}
    zb = top - PK.STOREY
    while zb + PK.STOREY > 0.0:
        K.place(col, "post", (width, 0.0, zb))
        zb -= PK.STOREY
    gm = material('ground', (0.16, 0.17, 0.18))
    R = 80.0
    # two planar strips, the street's (y < 0) and the lot's, meeting at y = 0
    pts = [(-R, -R), (width + R, -R), (width + R, 0.0), (-R, 0.0),
           (width + R, depth + R), (-R, depth + R)]
    mesh_object('ground', [(x, y, ground(Vector((x, y, 0)))) for x, y in pts],
                [(0, 1, 2, 3), (3, 2, 4, 5)], gm, col)
    pm = material('pad', (0.30, 0.30, 0.29))
    mesh_object('pad', [(0, 0, top), (width, 0, top), (width, depth, top), (0, depth, top)],
                [(0, 1, 2, 3)], pm, col)
    placed = {"door": [(front, s, hang(K, col, front, "door", s)) for s in door_at]}
    if garage is not None and "garage" in K.mesh:
        placed["garage"] = [(front, garage, hang(K, col, front, "garage", garage))]
    if building is not None:
        objs = import_glb(ROOT / building / 'export' / f'{Path(building).name}_lod0.glb')
        lo = [min((o.matrix_world @ Vector(c))[i] for o in objs for c in o.bound_box)
              for i in range(3)]
        for o in objs:
            col.objects.link(o)
            o.location = Vector(o.location) + Vector((-lo[0], -lo[1], top - lo[2]))
    return {"top": top, "front": front, "side": side, "ground": ground, "laid": laid,
            "placed": placed}


# ---------------------------------------------------------------- renders
def light(scene, sun, name):
    elev, az, power, colour, ambient = LIGHTS[name]
    sun.location = direction(az, elev) * 100
    aim(sun, (0, 0, 0))
    sun.data.energy = power
    sun.data.color = colour
    scene.world.node_tree.nodes.get('Background').inputs['Strength'].default_value = ambient


def shoot(scene, cam, path, loc, target, ortho=None):
    cam.data.type = 'ORTHO' if ortho else 'PERSP'
    if ortho:
        cam.data.ortho_scale = ortho
    cam.location = Vector(loc)
    aim(cam, target)
    scene.render.filepath = str(path)
    bpy.ops.render.render(write_still=True)
    print('REVIEW', path, flush=True)


def fit_distance(width, height, aspect=16 / 9, vfov=50.0, margin=1.12):
    t = math.tan(math.radians(vfov / 2))
    return margin * max(height / 2 / t, width / 2 / (t * aspect))


def raking(scene, sun):
    """The noon sun's power swung low across the wall from the right."""
    light(scene, sun, 'noon')
    sun.location = direction(78, 10) * 100
    aim(sun, (0, 0, 0))


def render_setup(args, scene, cam, sun, K, name, P, seams=False, night=True, extra_h=0.0):
    out = args.out / name
    out.mkdir(parents=True, exist_ok=True)
    front, side, top, g = P["front"], P["side"], P["top"], P["ground"]
    W, D = front.length, side.length
    low = g(front.at(W))
    hi = top + extra_h
    mid = Vector((W / 2, 0.0, (hi + low) / 2))
    K.lights(False)
    light(scene, sun, 'noon')
    d = fit_distance(W, hi - low + 1.0)
    shoot(scene, cam, out / f'{name}_face_on_day.png', mid + Vector((0, -d, 0.0)), mid)
    # oblique from the street, off the front's low corner
    span = max(W, hi - low)
    obl = Vector((W + 0.30 * span, -0.85 * span, low + 1.7 + 0.15 * span))
    aimp = Vector((W * 0.55, D * 0.2, (hi + low) / 2 - 0.5))
    shoot(scene, cam, out / f'{name}_oblique_day.png', obl, aimp)
    # eye level at the first door, 1.6 m over the pavement, 7 m out, looking along the wall
    doors = sorted(P["placed"].get("door") or [], key=lambda d: d[2])
    s_eye = doors[0][1] if doors else W * 0.8          # the lowest door: its base shows
    pe = front.at(s_eye)
    ge = g(Vector((pe.x + 1.5, -7.0, 0)))
    shoot(scene, cam, out / f'{name}_eye_level_day.png', Vector((pe.x + 1.5, -7.0, ge + 1.6)),
          Vector((pe.x - 0.5, 0.0, g(pe) + 1.9)))
    if night:
        light(scene, sun, 'night')
        K.lights(True)
        shoot(scene, cam, out / f'{name}_oblique_night.png', obl, aimp)
        K.lights(False)
    if seams:
        render_seams(scene, cam, sun, out, name, P)


def render_seams(scene, cam, sun, out, name, P):
    """Orthographic close-ups 1.6 m across (1200 px a metre, ~19 px a
    texel) on panel joints at a band joint, where two panels meet across
    and two bands meet down, front-lit and raking; and the corner post."""
    front, side, g = P["front"], P["side"], P["ground"]
    picks = []
    for wname, wall, rows in (("front", front, P["laid"]["front"]),
                              ("side", side, P["laid"]["side"])):
        bands = sorted({zb for *_, zb in rows}, reverse=True)
        if len(bands) < 2:
            continue
        zt = bands[0]                                  # top band's foot: the band joint
        seen = []
        for role, a, b, zb in rows:
            if abs(zb - bands[0]) < 1e-6 and a > 0.01 and g(wall.at(a)) < zt - 1.0:
                left = next((r for r, _, bb, z in rows if abs(z - zb) < 1e-6
                             and abs(bb - a) < 1e-6), None)
                seen.append((a, "%s|%s" % (left, role)))
        for a, tag in seen[:3 if wname == "front" else 2]:
            picks.append((wname, wall, a, zt, tag))
    for k, (wname, wall, s, z, tag) in enumerate(picks):
        p = wall.at(s) + Vector((0, 0, z))
        n = Vector((0, -1, 0)) if wname == "front" else Vector((1, 0, 0))
        target = p + n * 0.1
        print('SEAM', k, wname, round(s, 3), round(z, 3), tag, flush=True)
        light(scene, sun, 'noon')
        shoot(scene, cam, out / f'{name}_seam{k}_front_lit.png', target + n * 10.0, target,
              ortho=1.6)
        raking(scene, sun)
        if wname == "side":
            sun.location = direction(165, 10) * 100
            aim(sun, (0, 0, 0))
        shoot(scene, cam, out / f'{name}_seam{k}_raking.png', target + n * 10.0, target,
              ortho=1.6)
    c = side.o + Vector((0.06, -0.06, P["top"] - PK.STOREY))
    light(scene, sun, 'noon')
    shoot(scene, cam, out / f'{name}_seam_corner.png', c + Vector((7.0, -7.0, 0.8)), c,
          ortho=2.4)


def main(args):
    if not bpy.app.background:
        raise RuntimeError('Use a separate background process; this replaces its scene.')
    args.out = args.out.resolve()
    import json
    for setup_name in args.setups:
        scene, cam, sun = setup(args)
        K = Kit(args.kit)
        if args.texture_dir:
            K.substitute(args.texture_dir.resolve())
        col = bpy.data.collections.new(setup_name)
        scene.collection.children.link(col)
        if setup_name in ("wall08", "wall12", "wall25"):
            slope = {"wall08": 0.08, "wall12": 0.12, "wall25": 0.25}[setup_name]
            W, D = 22 * 0.92, 8 * 1.08                 # stretched 0.92 and 1.08
            garage = W * 0.55 if setup_name == "wall08" else None
            P = None
            for i in range(60):                        # the highest top with both doors
                top = 3 * PK.STOREY - 0.4 - 0.05 * i
                col2 = bpy.data.collections.new(f'{setup_name}_{i}')
                P = podium(K, col2, W, D, slope, 0.03, top, doors=(W - 3.0,),
                           window_door=True, garage=garage)
                if P is not None:
                    scene.collection.children.link(col2)
                    break
            if P is None:
                raise RuntimeError(f'{setup_name}: no top gives both doors')
            extra_h = 0.0
        else:
            path = next(b for b in BUILDINGS if Path(b).name == setup_name)
            doc = json.loads((ROOT / path / 'export' / f'{setup_name}.model.json').read_text())
            lo, hi = doc['bounds']['min'], doc['bounds']['max']
            W, D = hi[0] - lo[0], hi[2] - lo[2]
            slope = 0.12
            top = max(slope * W + 0.6, PK.STOREY + 0.3)
            P = podium(K, col, W, D, slope, 0.03, top, building=path,
                       doors=(max(W - 2.2, W * 0.75),))
            extra_h = hi[1]
        s0 = min(P["placed"]["door"], key=lambda d: d[2])[1] + 1.5
        p = P["front"].at(s0)
        figure(col, (p.x, -0.9, P["ground"](Vector((p.x, -0.9, 0)))))
        tag = f'{args.kit}_{setup_name}' + (f'_{args.tag}' if args.tag else '')
        render_setup(args, scene, cam, sun, K, tag, P,
                     seams=setup_name.startswith("wall") and not args.no_seams,
                     night=setup_name.startswith("wall") or args.building_night,
                     extra_h=extra_h)


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('kit')
    p.add_argument('--out', type=Path, default=ROOT / 'review' / 'review_2026_11_30' / 'plinth')
    p.add_argument('--setups', nargs='+', default=['wall08', 'wall12', 'wall25'])
    p.add_argument('--samples', type=int, default=32)
    p.add_argument('--device', choices=['cpu', 'gpu'], default='gpu')
    p.add_argument('--building-night', action='store_true')
    p.add_argument('--texture-dir', type=Path,
                   help='render with the namesake PNGs here (review_atlas_mips.py output)')
    p.add_argument('--tag', default='', help='appended to the setup folder and file names')
    p.add_argument('--no-seams', action='store_true')
    main(p.parse_args(sys.argv[sys.argv.index('--') + 1:]))
