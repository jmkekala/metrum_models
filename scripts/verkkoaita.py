# SPDX-License-Identifier: GPL-3.0-or-later

"""The chain-link steel fence of props/boundary/ (verkkoaita): its textures,
the geometry and tiers of every piece, and their facts. Each piece's
build.py names its role:

    ROLE = "panel"
    BUILD, build_all, facts = verkkoaita.piece_asset(HERE, ROLE)

A 1970s-90s Finnish works-yard fence: woven 50 mm diamond mesh 2.0 m high
on round galvanised posts set in concrete (nothing shows above the ground
but the tube), a tube top rail, no barbed wire. The consumer lays it along
a lot's edges, polygons with edges from 1 m to 100 m and more at any corner
angle, so the pieces are a postless bay and the post that stands on every
joint, corner and end, not runs with piers:

    verkkoaita_panel       one bay, 2.50 m between its joint axes
    verkkoaita_panel_half  one bay, 1.25 m between its joint axes
    verkkoaita_post        a round post, the same from every side

The joint rule. A bay's joint axes are the vertical lines x = -pitch/2 and
+pitch/2 on its centre line (y = 0), its pivot midway between them on the
ground. A post piece stands centred on every joint axis, at any angle
between the bays it joins, and at a free end. The bay's mesh and rail stop
on the joint axis, inside the post: their section stays within
INSIDE_POST of the centre line, under the narrowest post tier's inscribed
radius, so a bay meets its post the same at any angle. A bay takes an x
scale of SCALE_X (one full and one half bay span 3.0-4.5 m, and so every
edge of 1 m or more is reachable) and a vertical shear z += k * x up to
SHEAR_MAX about its pivot, to follow a slope: posts stay plumb, the mesh
rakes as real chain link does on a slope. Nothing on a bay betrays the
stretch: the mesh is a lattice with no feature at a fixed spacing along it.

Two steps rebuild the family. The textures (system Python with scipy and
Pillow), painted once and written into each piece's export/ under its name:

    python3 scripts/verkkoaita.py export props/boundary/verkkoaita_*

then each piece in Blender, which only reads the PNGs:

    blender --background --python props/boundary/<piece>/build.py

Frame (the build frame; the export makes it glTF's +Y up, +Z front): metres,
Z up, the pivot at the origin on the ground. Bays run along X; neither
piece has a front (both are symmetric about y = 0). Blender (x, y, z) is
glTF (x, z, -y).

Two texture sets, the second only on the bays: the frame's opaque 512 atlas
at 64 texels/m (posts, rail, caps; rows 200 and up are kept for the sliding
gate), and the mesh's cutout tile, a 256 RGBA square of 8 x 8 diamonds at
TPM texels/m that repeats in U and V across the mesh (CLAUDE.md, Texture
Requirements, Cutouts). The mesh lies on a thin closed slab, its faces
alpha-tested (glTF MASK) and seen each from its own side.

Imports numpy alone at the top, so Blender's Python can read the layout;
painting needs scipy and Pillow, the geometry bpy, each imported where used.
"""

import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import atlas  # noqa: E402
import weathering  # noqa: E402

FAMILY = "verkkoaita"
EPS = 1e-6

# ------------------------------------------------------------- the pieces
PITCH = 2.50                # a full bay, joint axis to joint axis
HALF = 1.25                 # a half bay
SCALE_X = (0.80, 1.20)      # the x scale a bay is made to take
SHEAR_MAX = 0.15            # the largest |dz/dx| of its vertical shear

# The mesh: woven diamonds of DIAMOND across each diagonal (a 49 mm mesh
# between parallel wires), 36 to a full bay and 18 to a half, so a diamond
# column falls on every joint axis whatever the bay; on a thin closed slab,
# its foot at the ground (the bottom selvage's points), its top selvage
# just under the rail.
DIAMOND = PITCH / 36.0
MESH_T = 0.005              # the slab: the weave's depth
HT = MESH_T / 2.0
Z_MESH = 28.5 * DIAMOND     # 1.979: the top selvage's points
# The top rail: 42.4 mm tube, its centre over the mesh with 1 mm between.
R_RAIL = 0.0212
Z_RAIL = Z_MESH + 0.001 + R_RAIL
Z_BAY = Z_RAIL + R_RAIL     # a bay's top
# The post: 60 mm tube to Z_POST under a 66 mm cap, rim at Z_CAP, its low
# dome to Z_TOP; set in concrete below the ground, nothing of it above.
R_POST = 0.030
R_CAP = 0.033
D_POST = 2.0 * R_CAP        # the post's plan size, every tier
Z_POST = 2.03
Z_CAP = 2.05
Z_DOME = (0.024, 2.057)     # the dome's ring: radius, height
Z_TOP = 2.06

# Sides per tier, multiples of 4 so every tier reaches LOD0's plan bounds
# (a vertex on each axis). The bay's LOD3 is one closed box: the mesh on
# its sides, the rail painted on their top strip. It saves only 4 triangles
# over a square rail, which keeps the rail's shaded underside, so LOD2 keeps
# LOD1's square rail: a box's flat rail reads weaker from 10 m, where the
# consumer shows LOD2, and the box waits for LOD3 (20 m, the rail 1.5 px).
RAIL_SIDES = (8, 4, 4, "box")
POST_SIDES = (12, 8, 8, 4)
INSIDE_POST = R_CAP * math.cos(math.pi / POST_SIDES[3])   # narrowest inscribed radius

# --------------------------------------------------------- the frame atlas
ATLAS = 512
PPM = 64.0
PAD = 2
# V up, in pixels. Two full-width bands tile in U:
#   rows   0 .. 162   POST  V = height from the ground, 0 .. 2.45 m; U runs
#                     once round a post (the band's whole width)
#   rows 164 .. 178   RAIL  U = x, V round the tube from its underside
#   rows 182 .. 196   unique: patches
#   rows 200 .. 510   kept for the sliding gate (leaf frame bands, guide and
#                     catch posts, carriage, footing), unpainted until then
P_Y0 = 2.0
R_Y0 = 166.0
RAIL_C = 2.0 * math.pi * R_RAIL                 # the rail's circumference
BAND_ROWS = {"POST": (0, 162), "RAIL": (164, 178)}
GATE_ROWS = (200, 510)
PATCH_NAMES = ("blank", "soffit", "cap")
PATCHES = {n: (8 + 16 * i, 184, 8, 8) for i, n in enumerate(PATCH_NAMES)}
POST_TOP = 2.45                                 # the post band's top, metres

ID_FRAME, ID_CAP, ID_BLANK = 1, 2, 3
SURFACE = {ID_FRAME: (0.56, 0.0), ID_CAP: (0.50, 0.0), ID_BLANK: (0.92, 0.0)}

# ----------------------------------------------------------- the cutout tile
TILE = 256
TILE_N = 8                              # diamonds across and up the tile
TPM = TILE / (TILE_N * DIAMOND)         # 460.8 texels/m
CELL = TILE / TILE_N                    # 32 px: one diamond's diagonal
WIRE_PX = 1.8                           # drawn wire, across: 3.9 mm
KNOT_PX = 1.8                           # the interlock at each crossing, radius
# The lattice's phase on the mip grid decides what a plain alpha test of a
# box-filtered chain keeps (coverage_report()). Standing OFFSET_PX off the
# tile's origin, both wire families run along the diagonals of mip 1's and
# mip 2's texel blocks and every crossing lies at the centre of a mip 3
# texel, so the mips keep the lattice's shape as long as they can (an odd
# offset loses one wire family at mip 2). The UVs put a crossing back on
# every joint axis at the ground.
OFFSET_PX = 4.0
ID_WIRE = 1
WIRE_SURFACE = {ID_WIRE: (0.55, 0.0)}
HOLE_UV = (OFFSET_PX + CELL / 2.0, OFFSET_PX)    # a diamond's centre: never kept
# The alpha test's cutoff, from coverage_report(): at glTF's default 0.5 a
# bilinear sample of mip 2 keeps only dots at the crossings (17, 15, 6, 0 %
# of the area at mips 0-3); at 1/3 whole diamonds hold through mip 2 at a
# near-even weight (20, 23, 23, 9 %), the crossings as dots at mip 3, for a
# wire drawn 10 % heavier at mip 0.
CUTOFF = 0.33

# Variants: weathered hot-dip galvanising, and the coated finishes, moss
# green and black, posts, rail and wire alike. Weathered zinc is a dull
# patina, not bright metal, so every finish is a dielectric (metallic 0)
# and they share one ORM.
VARIANTS = {
    "galvanised": {"frame": (138, 141, 139), "cap": (124, 127, 126), "wire": (146, 149, 147)},
    "green": {"frame": (52, 71, 58), "cap": (45, 62, 51), "wire": (56, 76, 62)},
    "black": {"frame": (37, 38, 38), "cap": (32, 33, 33), "wire": (42, 43, 43)},
}
DEFAULT_VARIANT = "galvanised"
FIXED = {ID_BLANK: (40, 40, 40)}


def m(v):
    """Metres -> frame atlas pixels."""
    return v * PPM


# ================================================================== pieces
class Bay:
    """A postless bay between joint axes *pitch* apart."""

    role = "bay"

    def __init__(self, pitch):
        self.pitch = float(pitch)
        self.x0, self.x1 = -self.pitch / 2.0, self.pitch / 2.0


class Post:
    """The round post that stands on a joint axis."""

    role = "post"
    pitch = 0.0


ROLES = {"panel": Bay(PITCH), "panel_half": Bay(HALF), "post": Post()}


def asset_name(role):
    return "%s_%s" % (FAMILY, role)


# ============================================================ layout checks
def check_layout(piece=None):
    """What the numbers must keep true for the joint rule and the atlas."""
    p = []
    for name, bay in ROLES.items():
        if isinstance(bay, Bay):
            n = bay.pitch / DIAMOND
            if abs(n - round(n)) > 1e-6:
                p.append("the %s's pitch holds %.3f diamonds, not a whole number" % (name, n))
    if not Z_MESH + 0.0005 < Z_RAIL - R_RAIL:
        p.append("the mesh's slab touches the rail")
    if not Z_RAIL + R_RAIL < Z_POST - 0.005:
        p.append("the rail reaches the post's cap")
    if not max(R_RAIL, HT) < INSIDE_POST - 0.001:
        p.append("a bay's end leaves the narrowest post tier")
    if not R_POST < R_CAP:
        p.append("the cap is no wider than the post")
    if not (Z_CAP < Z_DOME[1] < Z_TOP and Z_DOME[0] < R_CAP):
        p.append("the dome's ring is outside the cap")
    if any(n % 4 for n in POST_SIDES) or any(n % 4 for n in RAIL_SIDES if n != "box"):
        p.append("a tier's sides are not a multiple of 4: its plan bounds would shrink")
    if P_Y0 + m(POST_TOP) + PAD > BAND_ROWS["POST"][1]:
        p.append("the post band runs off its rows")
    if R_Y0 - PAD < BAND_ROWS["RAIL"][0] or R_Y0 + m(RAIL_C) + PAD > BAND_ROWS["RAIL"][1]:
        p.append("the rail band runs off its rows")
    p += atlas.region_problems(PATCHES, ATLAS, edge=PAD, bands_top=BAND_ROWS["RAIL"][1],
                               band_gap=PAD)
    p += ["%s runs into the gate's rows" % a for a, (_, ay, _, ah) in sorted(PATCHES.items())
          if ay + ah + PAD > GATE_ROWS[0]]
    if abs(TILE / CELL - TILE_N) > EPS or CELL % 2:
        p.append("the tile does not hold whole diamonds on whole pixels")
    return p


# ================================================================= painting
def paint_frame(ss=atlas.SS):
    """The frame atlas: ids, shade, AO and height; colour per variant."""
    c = atlas.Canvas(ATLAS, ss, PPM)
    # the post: galvanised tube to Z_POST, the cap above it; a dark damp
    # ring where it leaves the ground, the shadow line under the cap's lip
    y0, y1 = BAND_ROWS["POST"]
    c.paint(0, ATLAS, y0, P_Y0 + m(Z_POST), ID_FRAME, 1.0, 1.0, height=0.0)
    c.paint(0, ATLAS, P_Y0 + m(Z_POST), y1, ID_CAP, 1.0, 1.0, height=0.0)
    c.mul(0, ATLAS, y0, P_Y0 + 1.0, 0.80, ao=0.80)
    c.mul(0, ATLAS, P_Y0 + m(Z_POST) - 2.0, P_Y0 + m(Z_POST), 0.84, ao=0.78)
    c.bevel(0, ATLAS, P_Y0 + m(Z_POST), P_Y0 + m(Z_CAP), 0.002, 0.6, axes="y")
    # the rail: V round the tube from its underside; a seam-free band, both
    # ends of it the underside, the top side a shade lighter (sky)
    r0, r1 = BAND_ROWS["RAIL"]
    c.paint(0, ATLAS, r0, r1, ID_FRAME, 1.0, 1.0, height=0.0)
    sy, sx, Y, _ = c.field(0, ATLAS, r0, r1)
    s = np.clip((Y - R_Y0) / m(RAIL_C), 0.0, 1.0)
    c.ao[sy, sx] = np.minimum(c.ao[sy, sx], 0.86 + 0.14 * np.sin(np.pi * s))
    c.check_bands({k: (v, {ID_FRAME, ID_CAP}) for k, v in BAND_ROWS.items()})
    spec = {"blank": (ID_BLANK, 1.0, 1.0), "soffit": (ID_CAP, 0.78, 0.70),
            "cap": (ID_CAP, 1.0, 1.0)}
    atlas.paint_patches(c, PATCHES, spec)
    x, y, w, h = PATCHES["cap"]
    sy, sx, Y, X = c.field(x - PAD, x + w + PAD, y - PAD, y + h + PAD)
    c.ao[sy, sx] = np.minimum(c.ao[sy, sx], 0.94)
    # zinc's mottle and spangle, faint. The post band's U runs once round a
    # 0.19 m tube over 512 px, so its noise is stretched by the same factor
    # to come out round on the post; the rail band is at 64 texels/m both ways.
    k = ATLAS / (2.0 * math.pi * R_POST * PPM)
    py = c.sl(0, 1, 0, BAND_ROWS["POST"][1])[0]
    ry = c.sl(0, 1, BAND_ROWS["POST"][1], ATLAS)[0]
    mottle = np.empty_like(c.shade)
    mottle[py] = (0.035 * atlas.noise(c, 21, 3.0 * k, 3.0) + 0.02 * atlas.noise(c, 22, 0.7 * k, 0.7))[py]
    mottle[ry] = (0.035 * atlas.noise(c, 21, 3.0) + 0.02 * atlas.noise(c, 22, 0.7))[ry]
    steel = np.isin(c.mid, (ID_FRAME, ID_CAP))
    c.shade[steel] *= 1.0 + mottle[steel]
    c.height[steel] += 0.00015 * atlas.noise(c, 23, 0.6)[steel]
    w = weathering.Weather(c, steel=(ID_FRAME, ID_CAP))
    w.grime(0.03)
    w.fade((ID_FRAME, ID_CAP), amount=0.10, base=0.03)
    # the post's foot: soil splash and a little rust at the ground line,
    # light runs down from the cap; all on V = height from the ground
    w.splash(0, ATLAS, P_Y0, P_Y0 + m(0.8), (ID_FRAME,), amount=0.20, fall=0.12)
    w.add("R", 0, ATLAS, y0, P_Y0 + m(0.10), lambda Y, X, nz: 0.10 * np.exp(
        -np.clip(Y - P_Y0, 0, None) / m(0.03)) * (0.5 + 0.5 * nz("blotch")), (ID_FRAME,))
    w.runs(0, ATLAS, P_Y0 + m(Z_POST) - m(0.5), P_Y0 + m(Z_POST), (ID_FRAME,), 0.06, fall=14.0)
    # dust settles on the rail's top side
    w.add("D", 0, ATLAS, r0, r1, lambda Y, X, nz: 0.10 * np.sin(np.pi * np.clip(
        (Y - R_Y0) / m(RAIL_C), 0, 1)) ** 4 * (0.6 + 0.4 * nz("blotch")), (ID_FRAME,))
    c.pad()
    return c


def paint_tile(ss=atlas.SS):
    """The cutout tile: two families of diagonal wires CELL apart, a knot
    at every crossing where the zigzags hook, each zigzag (a column between
    crossings) its own faint tone. Returns the canvas and the alpha, which
    is the wires' coverage taken before pad() fills the holes with the
    nearest wire."""
    c = atlas.Canvas(TILE, ss, TPM)
    sy, sx, Y, X = c.field(0, TILE, 0, TILE)
    X, Y = X - OFFSET_PX, Y - OFFSET_PX
    half = CELL / 2.0
    da = np.abs(np.mod(X - Y + half, CELL) - half) / math.sqrt(2.0)
    db = np.abs(np.mod(X + Y + half, CELL) - half) / math.sqrt(2.0)
    # crossings: (i, j) * CELL and (i + 1/2, j + 1/2) * CELL

    def wrap(a):
        return np.abs(np.mod(a + half, CELL) - half)
    dk = np.minimum(np.hypot(wrap(X), wrap(Y)), np.hypot(wrap(X - half), wrap(Y - half)))
    wire = (np.minimum(da, db) <= WIRE_PX / 2.0) | (dk <= KNOT_PX)
    c.mid[sy, sx] = np.where(wire, ID_WIRE, atlas.UNPAINTED)
    # each zigzag between crossing columns its own tone; overlap shading
    # toward the crossings, where two wires lie on each other
    col = np.mod(np.floor(X / half), TILE / half).astype(np.int64)
    tone = 0.94 + 0.10 * atlas.hash_unit(col, 5)
    c.shade[sy, sx] = tone * (0.90 + 0.10 * np.clip(dk / (half * 0.5), 0.0, 1.0))
    c.ao[sy, sx] = 0.84 + 0.16 * np.clip(dk / (half * 0.4), 0.0, 1.0)
    c.shade *= 1.0 + 0.03 * atlas.noise(c, 31, 14.0)
    alpha = atlas.coverage(c, ID_WIRE)
    w = weathering.Weather(c, steel=(ID_WIRE,))
    w.grime(0.025)
    w.fade((ID_WIRE,), amount=0.08, base=0.03)
    c.pad()
    return c, alpha


def lut(variant, cutout=False):
    pal = VARIANTS[variant]
    t = np.zeros((256, 3), np.float32)
    if cutout:
        t[ID_WIRE] = pal["wire"]
        return t
    for i, col in FIXED.items():
        t[i] = col
    t[ID_FRAME], t[ID_CAP] = pal["frame"], pal["cap"]
    return t


def export(asset_dirs, ss=atlas.SS):
    """Paint once; write each piece's maps into its export/, named for the
    piece: the frame's albedo per variant, ORM and normal map into every
    piece, the cutout tile's RGBA albedo per variant and its ORM into the
    bays. No emission: the fence is unlit."""
    problems = check_layout()
    if problems:
        raise ValueError("layout: " + "; ".join(problems))
    c = paint_frame(ss)
    cav = atlas.cavity(c, radius_px=1.5, depth_m=0.004)
    rough = 0.04 * atlas.noise(c, 41, 20.0)
    frame = {"orm": atlas.orm(c, SURFACE, rough, 0.3 * cav), "normal": atlas.normal_map(c)}
    for v in VARIANTS:
        frame["albedo_" + v] = atlas.albedo(c, lut(v), grime=0.2 * cav)
    t, alpha = paint_tile(ss)
    tile = {"cutout_orm": atlas.orm(t, WIRE_SURFACE, 0.03 * atlas.noise(t, 42, 6.0))}
    for v in VARIANTS:
        tile["cutout_albedo_" + v] = atlas.cutout(atlas.albedo(t, lut(v, cutout=True)), alpha)
    written = []
    for d in asset_dirs:
        name = os.path.basename(os.path.normpath(d))
        role = name[len(FAMILY) + 1:]
        if not name.startswith(FAMILY + "_") or role not in ROLES:
            raise ValueError("%s is not a %s piece (%s)" % (d, FAMILY, ", ".join(ROLES)))
        out = os.path.join(d, "export")
        os.makedirs(out, exist_ok=True)
        maps = dict(frame, **tile) if isinstance(ROLES[role], Bay) else frame
        for key, arr in maps.items():
            written.append(atlas.save(arr, os.path.join(out, "%s_%s.png" % (name, key))))
    return written


def bilinear(m, f=4):
    """*m*, a tiling texture, sampled bilinearly (wrapping) at *f* points per
    texel and axis, as a GPU samples one mip level."""
    n = m.shape[0]
    c = (np.arange(n * f) + 0.5) / f - 0.5
    i0 = np.floor(c).astype(int)
    t = c - i0
    i0, i1 = i0 % n, (i0 + 1) % n
    ty, tx = t[:, None], t[None, :]
    return (m[i0][:, i0] * (1 - ty) * (1 - tx) + m[i1][:, i0] * ty * (1 - tx)
            + m[i0][:, i1] * (1 - ty) * tx + m[i1][:, i1] * ty * tx)


def coverage_report(ss=atlas.SS, levels=5, cutoffs=(CUTOFF, 0.4, 0.5)):
    """The tile's alpha-tested coverage down a box-filtered mip chain, per
    cutoff: the texels kept, and the area kept where each level is sampled
    bilinearly, as a consumer's plain alpha test samples it."""
    _, alpha = paint_tile(ss)
    rows = ["mean alpha %.3f; per mip: texels kept / area kept bilinearly" % alpha.mean()]
    for cut in cutoffs:
        cov = []
        for lv in range(levels + 1):
            b = 2 ** lv
            mm = alpha.reshape(TILE // b, b, TILE // b, b).mean(axis=(1, 3))
            cov.append("%d:%.0f/%.0f%%" % (lv, 100.0 * (mm >= cut).mean(),
                                           100.0 * (bilinear(mm) >= cut).mean()))
        rows.append("cutoff %.2f  %s" % (cut, " ".join(cov)))
    return rows


# ================================================================ geometry
# Everything below runs inside Blender only. Faces are made through
# scripts/shell_build.py's Builder on the frame atlas's pixels; a cutout
# face's UVs are tile units times ATLAS, so the Builder's division leaves
# them in tiles and the tile repeats.
class Solids:
    """One tier's closed solids in one bmesh: each face's material slot (0
    the frame, 1 the cutout) and its smoothing group, faces of one group
    shaded smooth, edges between groups or on a flat face sharp."""

    def __init__(self):
        import shell_build
        self.B = shell_build.Builder(ATLAS, digits=5)
        self.group = {}

    def face(self, cos, uvs, mat=0, group=None):
        f = self.B.face(cos, uvs, smooth=group is not None)
        if f is None:
            raise ValueError("a degenerate face at %s" % (cos[0],))
        f.material_index = mat
        self.group[f] = group
        return f

    def finish(self):
        for e in self.B.bm.edges:
            g = {self.group.get(f) for f in e.link_faces}
            e.smooth = len(g) == 1 and None not in g


def tile_uv(x0):
    """A cutout face on the tile: U along x from *x0* (a joint axis, where a
    diamond column falls), V up from the ground (a crossing row)."""
    k = TPM / TILE * ATLAS
    o = OFFSET_PX / TILE * ATLAS
    return lambda co: (o + (co.x - x0) * k, o + co.z * k)


def hole(co):
    return (HOLE_UV[0] / TILE * ATLAS, HOLE_UV[1] / TILE * ATLAS)


def patch(name):
    x, y, w, h = PATCHES[name]
    return lambda co: (x + w / 2.0, y + h / 2.0)


def cap_top(co):
    x, y, w, h = PATCHES["cap"]
    return (x + w / 2.0 + co.x * PPM, y + h / 2.0 + co.y * PPM)


def slab(S, bay, z0, z1, ht, mesh_to=None):
    """The mesh's closed slab, x across the bay, *ht* either side of the
    centre line, z0..z1. Its two faces carry the cutout; the edges, inside
    the rail, the posts and the ground, sample a hole. With *mesh_to* the
    faces stop carrying mesh there and the rest of the slab, up to z1, is
    the rail painted on a box (the far tiers' BOX)."""
    x0, x1 = bay.x0, bay.x1
    mesh = tile_uv(x0)
    zs = [z0, mesh_to, z1] if mesh_to else [z0, z1]
    for y, sgn in ((-ht, -1.0), (ht, 1.0)):
        for za, zb in zip(zs, zs[1:]):
            quad = [(x0, y, za), (x1, y, za), (x1, y, zb), (x0, y, zb)]
            if sgn > 0:
                quad.reverse()
            if za < (mesh_to or z1) - EPS:
                S.face(quad, mesh, 1)
            else:
                # the rail's half seen from this side, bottom to top
                s0, s1 = (0.0, 0.5) if sgn > 0 else (1.0, 0.5)
                uv = [(c[0] * PPM, R_Y0 + m(RAIL_C) * (s0 + (s1 - s0) * (c[2] - za) / (zb - za)))
                      for c in quad]
                S.face(quad, uv, 0)
    S.face([(x0, -ht, z1), (x1, -ht, z1), (x1, ht, z1), (x0, ht, z1)][::-1],
           (lambda co: (co.x * PPM, R_Y0 + m(RAIL_C) * 0.5)) if mesh_to else hole,
           0 if mesh_to else 1)
    S.face([(x0, -ht, z0), (x1, -ht, z0), (x1, ht, z0), (x0, ht, z0)], hole, 1)
    for x, sgn in ((x0, -1.0), (x1, 1.0)):
        ring = [(x, -ht, z) for z in zs] + [(x, ht, z) for z in reversed(zs)]
        if sgn < 0:
            ring.reverse()
        S.face(ring, patch("blank") if mesh_to else hole, 0 if mesh_to else 1)


def rail(S, bay, n):
    """The top rail from joint axis to joint axis: an n-sided tube, a
    vertex at its underside (and so on each axis), shaded smooth, its
    sides on the RAIL band (V round from the underside), its ends (inside
    the posts) on a patch."""
    x0, x1 = bay.x0, bay.x1
    phis = [-math.pi / 2.0 + 2.0 * math.pi * k / n for k in range(n + 1)]

    def p(x, phi):
        return (x, R_RAIL * math.cos(phi), Z_RAIL + R_RAIL * math.sin(phi))
    for k in range(n):
        a, b = phis[k], phis[k + 1]
        va, vb = R_Y0 + m(RAIL_C) * k / n, R_Y0 + m(RAIL_C) * (k + 1) / n
        # walked so the outward side is on the right seen from outside
        quad = [p(x0, a), p(x0, b), p(x1, b), p(x1, a)]
        uv = [(x0 * PPM, va), (x0 * PPM, vb), (x1 * PPM, vb), (x1 * PPM, va)]
        S.face(quad, uv, 0, group="rail")
    S.face([p(x0, phi) for phi in phis[:-1]], patch("blank"), 0)
    S.face([p(x1, phi) for phi in reversed(phis[:-1])], patch("blank"), 0)


def post(S, level):
    """The post as a solid of revolution of its profile, from the centre
    of its foot up to the centre of its top: the tube, the cap's underside
    and side, its dome (LOD0) and top. Sides on the POST band (U once
    round, V the height), shaded smooth per ring; foot, underside and top
    on patches."""
    n = POST_SIDES[level]
    if level == 0:
        prof = [(R_POST, 0.0), (R_POST, Z_POST), (R_CAP, Z_POST), (R_CAP, Z_CAP), Z_DOME,
                (0.0, Z_TOP)]
    elif level == 1:
        prof = [(R_POST, 0.0), (R_POST, Z_POST), (R_CAP, Z_POST), (R_CAP, Z_CAP), (0.0, Z_TOP)]
    else:
        prof = [(R_CAP, 0.0), (R_CAP, Z_TOP), (0.0, Z_TOP)]
    th = [2.0 * math.pi * k / n for k in range(n + 1)]

    def p(r, z, t):
        return (r * math.cos(t), r * math.sin(t), z)
    S.face([p(prof[0][0], 0.0, t) for t in reversed(th[:-1])], patch("blank"), 0)
    for i, ((ra, za), (rb, zb)) in enumerate(zip(prof, prof[1:])):
        if rb < EPS:                               # the top: a fan or a flat face
            if abs(za - zb) < EPS:
                S.face([p(ra, za, t) for t in th[:-1]], cap_top, 0)
            else:
                for k in range(n):
                    S.face([p(ra, za, th[k]), p(ra, za, th[k + 1]), (0.0, 0.0, zb)],
                           cap_top, 0, group="dome")
            continue
        for k in range(n):
            quad = [p(ra, za, th[k]), p(ra, za, th[k + 1]), p(rb, zb, th[k + 1]),
                    p(rb, zb, th[k])]
            if abs(za - zb) < EPS:                 # the cap's underside
                S.face(quad, patch("soffit"), 0)
                continue
            ua, ub = ATLAS * k / n, ATLAS * (k + 1) / n
            uv = [(ua, P_Y0 + m(za)), (ub, P_Y0 + m(za)), (ub, P_Y0 + m(zb)), (ua, P_Y0 + m(zb))]
            S.face(quad, uv, 0, group="ring%d" % i)


def build_lod(name, piece, level):
    """One tier as an unlinked object: its closed solids, which touch
    nothing, triangulated and checked closed with no zero-area face."""
    import bmesh
    from asset_build import to_object
    S = Solids()
    if isinstance(piece, Post):
        post(S, level)
    elif RAIL_SIDES[level] == "box":
        slab(S, piece, 0.0, Z_BAY, R_RAIL, mesh_to=Z_MESH)
    else:
        slab(S, piece, 0.0, Z_MESH, HT)
        rail(S, piece, RAIL_SIDES[level])
    S.finish()
    bm = S.B.bm
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    bmesh.ops.triangulate(bm, faces=bm.faces[:], quad_method='BEAUTY', ngon_method='BEAUTY')
    flat = [f for f in bm.faces if f.calc_area() < 1e-9]
    open_ = [e for e in bm.edges if len(e.link_faces) != 2]
    if flat or open_:
        raise ValueError("%s LOD%d: %d zero-area faces, %d edges not on two faces"
                         % (name, level, len(flat), len(open_)))
    obj = to_object(S.B, "{}_LOD{}".format(name, level))
    obj.data.name = obj.name + "_mesh"
    return obj


# ==================================================================== facts
def footprint(piece):
    """The plan outline at ground level, build frame: a bay's slab, the
    post's tube (LOD0)."""
    if isinstance(piece, Post):
        n = POST_SIDES[0]
        return [(R_POST * math.cos(2 * math.pi * k / n), R_POST * math.sin(2 * math.pi * k / n))
                for k in range(n)]
    return [(piece.x0, -HT), (piece.x1, -HT), (piece.x1, HT), (piece.x0, HT)]


def line(piece):
    """The sidecar's line (scripts/model_facts.py, LINE_KEYS)."""
    if isinstance(piece, Post):
        return {"role": "post", "pitch_m": 0.0, "joints_x": [0.0], "joint_rule": "post",
                "post_diameter_m": D_POST, "scale_x": [1.0, 1.0], "shear_max": 0.0}
    return {"role": "bay", "pitch_m": piece.pitch, "joints_x": [piece.x0, piece.x1],
            "joint_rule": "post", "post_diameter_m": D_POST, "scale_x": list(SCALE_X),
            "shear_max": SHEAR_MAX}


def facts(piece):
    """The facts sidecar's per-piece half: no storeys, dwellings or doors;
    the line."""
    return {"hero": False, "dwellings": 0, "footprint": footprint(piece), "storeys": [],
            "doors": [], "line": line(piece)}


# ==================================================================== asset
def piece_asset(here, role):
    """(Asset, build_all, facts) for the piece of *role* (ROLES); the pivot
    is authored at the origin (asset_build.Asset's pivot=), which is also
    the plan's centre. The bays carry the cutout."""
    import asset_build
    asset_build.check_toolchain()
    piece = ROLES[role]
    name = asset_name(role)
    A = asset_build.Asset(name, here, VARIANTS, DEFAULT_VARIANT, night_lit=False,
                          pivot=(0.0, 0.0, 0.0),
                          cutout=CUTOFF if isinstance(piece, Bay) else False)

    def build_all():
        return A.build_all(lambda: check_layout(piece),
                           lambda level: build_lod(name, piece, level))
    return A, build_all, (lambda: facts(piece))


if __name__ == "__main__":
    if len(sys.argv) > 2 and sys.argv[1] == "export":
        for path in export(sys.argv[2:]):
            print(path)
    elif len(sys.argv) > 1 and sys.argv[1] == "coverage":
        print("\n".join(coverage_report()))
    else:
        print(__doc__)
