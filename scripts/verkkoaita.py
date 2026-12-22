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
    verkkoaita_gate_<w>_<hand>  a cantilever sliding gate for an opening of
                           4.5 or 6 m (w 4_5m, 6m), parked open, in both
                           hands (left, right); see Gate and line()
    verkkoaita_run_10m     four full bays with their posts as one piece, for
                           a long straight and level stretch; see Run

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
The run brings its own posts, on its -X joint axis and on every bay axis but
the +X one, where its mesh and rail stop as a bay's do: whatever comes next
(another run, or a post piece) stands the post there. It is neither scaled
nor sheared.

Two steps rebuild the family. The textures (system Python with scipy and
Pillow), painted once and written into each piece's export/ under its name:

    python3 scripts/verkkoaita.py export props/boundary/verkkoaita_*

then each piece in Blender, which only reads the PNGs:

    blender --background --python props/boundary/<piece>/build.py

Frame (the build frame; the export makes it glTF's +Y up, +Z front): metres,
Z up, the pivot at the origin on the ground. Bays and runs run along X; no
bay, run or post has a front (all are symmetric about y = 0). Blender
(x, y, z) is glTF (x, z, -y).

Two texture sets, the second only on the bays, run and gates: the frame's opaque 512 atlas
at 64 texels/m (posts, rail, caps; rows 200 and up the sliding gates'),
and the mesh's cutout tile, a 256 RGBA square of 8 x 8 diamonds at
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
RUN_BAYS = 4                # the full bays of a run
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
#   rows 200 .. 356   the sliding gates: GATE_BAND and GATE_PATCHES (below)
#   rows 360 .. 510   free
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

# ------------------------------------------------------------ the sliding gate
# A cantilever sliding gate, one piece per opening and hand, parked open:
# the leaf stands slid back beside the opening on the yard side of the fence
# line, on two roller carriages under its bottom beam, through a guide frame
# at the opening's edge; nothing of it enters the opening or stands on the
# fence line, whose posts and bays run on behind it. The leaf is a welded
# tube frame, meshed over the part that closes the opening; the cantilever
# tail behind it, TAIL of the opening, is an open triangle braced by a
# diagonal from the top member's end down to the beam's. Neither scaled nor
# sheared: it runs level on its carriages.
GATE_KIND = "cantilever_slide"
OPENINGS = {"4_5m": 4.50, "6m": 6.00}   # the clear opening, edge plane to edge plane
TAIL = 0.40                 # the counterweight tail, a share of the opening
NOSE = 0.02                 # the parked leaf's nose, from the opening's edge plane
Y_CLEAR = 0.045             # nothing of a gate nearer the fence line (a post's R_CAP)
G_GAP = 0.001               # between solids that must not touch
G_DEPTH = 0.08              # the leaf frame's depth
G_BEAM = (0.09, 0.17)       # the bottom beam's underside and top
G_TOP = 2.00                # the leaf's top
G_TOPW = 0.06               # the top member's height
G_UP = 0.06                 # an upright's width, and the diagonal's
G_PANEL = 2.50              # the most between the meshed part's uprights
GUIDE_W = 0.06              # the guide frame's legs, square
GUIDE_GAP = 0.015           # each leg's clearance to the leaf
GUIDE_Z = (2.03, 2.09)      # the guide's top bar over the leaf
LEAF_Y = (Y_CLEAR + GUIDE_W + GUIDE_GAP, Y_CLEAR + GUIDE_W + GUIDE_GAP + G_DEPTH)
LEAF_YC = (LEAF_Y[0] + LEAF_Y[1]) / 2.0
GUIDE_Y = (Y_CLEAR, LEAF_Y[1] + GUIDE_GAP + GUIDE_W)
GUIDE_X = (D_POST + 0.024, D_POST + 0.024 + GUIDE_W)
CARRIAGE = (0.30, 0.16)     # a roller carriage's length and width
CARRIAGE_IN = (0.40, 0.25)  # the front carriage's centre from the edge plane; the
#                             rear one's from the end of the tail's zone
ROLLER = (0.08, 0.05, 0.035)  # a roller on a carriage's side: x off centre, z, radius
# The gate's tiers. The consumer switches the gates with the bays, by screen
# size: LOD1 from 5.0 m, LOD2 from 9.9 m, LOD3 from 19.8 m (its figures,
# 1080p at a 75-degree vertical FOV), where 1 cm spans about 1.4, 0.7 and
# 0.36 px. A part goes at the switch that hides its loss, within the
# ceilings (120, 80, 48):
#   the guide's U (legs 15 mm off the leaf, its bar 30 mm over it) keeps
#   its legs on LOD2, each an upright triangular prism (8 triangles), its
#   flat side outward and its apex toward the leaf, which still runs
#   through to its nose: the U's look face-on and from either side, 12
#   triangles fewer, only the 3 cm bar gone. On LOD3 the guide is one
#   such prism, its base on the nose and its apex at the legs' far face
#   on the leaf's centre line, the leaf starting 1 mm behind it: the same
#   13 cm of frame face-on, and 4 triangles fewer than a box, which pay
#   for the end upright. Never a box behind the leaf's end: its side
#   toward the leaf, 1 mm from the end's rim, gets no light, and seen
#   through the mesh past the culled rim it reads as a black band (some
#   15 px at 5 m, 5-7 px at 9.9 m), as the earlier LOD3 box did;
#   the carriages (dark, 9 x 30 cm, under the beam) stay through LOD2 and go
#   at 19.8 m, 3 x 11 px; LOD3 has no room for them. On LOD2, and on a
#   three-panel leaf's LOD1, each is a wedge (8 triangles, not 12), its
#   yard side and foot the box's and its street side sloping, so the U fits
#   LOD1's 120 and the legs LOD2's 80;
#   the middle uprights stay through LOD1: LOD2 has room for them or the
#   carriages, not both (16 triangles an upright, 8 a wedge), and the
#   carriages are the larger loss; the 6 m gate's two cannot fit at all;
#   the end upright stays on every tier, the top member through LOD2 (on
#   LOD3 the bays' rail runs behind it, at 1.98-2.02 m to its 1.94-2.00).
GUIDE_LEGS_FROM = 2         # the guide's legs alone, as prisms; LOD3 one prism
CARRIAGE_TIERS = (0, 1, 2)
WEDGE_FROM_PANELS = 3       # LOD1's carriages are wedges on a leaf of this many panels

# The gate's atlas rows: GATE_BAND, U = x + y and V = height from the ground
# (every leaf and guide face projects onto it), then the carriage's patches.
G_Y0 = 202.0
GATE_BAND = (200, 340)
GATE_PATCHES = {"carriage": (8, 348, 24, 8), "carriage_top": (40, 348, 8, 8)}
ID_CARR, ID_ROLLER = 4, 5
SURFACE.update({ID_CARR: (0.62, 0.0), ID_ROLLER: (0.75, 0.0)})
FIXED = {ID_BLANK: (40, 40, 40), ID_CARR: (112, 115, 113), ID_ROLLER: (46, 46, 46)}


def m(v):
    """Metres -> frame atlas pixels."""
    return v * PPM


# ================================================================== pieces
class Bay:
    """A postless bay between joint axes *pitch* apart."""

    role = "bay"
    posts = ()                  # a bay carries none

    def __init__(self, pitch):
        self.pitch = float(pitch)
        self.x0, self.x1 = -self.pitch / 2.0, self.pitch / 2.0


class Run(Bay):
    """*bays* full bays as one piece with their posts: one on the -X joint
    axis and on every axis between two bays, none on the +X one, which the
    next run or a post piece closes. One slab and one rail run its whole
    length through the posts (4 slabs and rails would cost 3 more of each),
    at the bays' phase. Straight and level: no scale or shear."""

    role = "run"

    def __init__(self, bays):
        Bay.__init__(self, bays * PITCH)
        self.bays = int(bays)
        self.axes = tuple(self.x0 + PITCH * i for i in range(self.bays + 1))
        self.posts = self.axes[:-1]


class Post:
    """The round post that stands on a joint axis."""

    role = "post"
    pitch = 0.0


class Gate:
    """A cantilever sliding gate for a clear opening *width* wide, parked
    open. *side* "right" stands on the opening's +X edge, its leaf parked
    toward +X (the opening at x < 0); "left" mirrors it. The pivot is on the
    fence line on the opening's edge plane; the yard is +Y."""

    role = "gate"

    def __init__(self, width, side):
        if side not in ("left", "right"):
            raise ValueError("side is left or right, not %r" % side)
        self.width = float(width)
        self.side = side
        self.away = 1.0 if side == "right" else -1.0
        self.tail = round(TAIL * self.width, 3)
        self.leaf = self.width + self.tail
        self.panels = int(math.ceil(self.width / G_PANEL - EPS))
        self.end = round(NOSE + self.leaf, 6)          # the tail's end, from the edge
        # carriages within NOSE .. NOSE + tail: under the beam open and shut
        self.carriages = (CARRIAGE_IN[0], NOSE + self.tail - CARRIAGE_IN[1])
        self.carriage_tiers = CARRIAGE_TIERS
        self.wedge_tiers = (1, 2) if self.panels >= WEDGE_FROM_PANELS else (2,)
        self.pitch = self.width + D_POST               # joint axis to joint axis


def has_cutout(piece):
    return isinstance(piece, (Bay, Gate))


def tail_hole(g):
    """The open triangle of a gate's tail in (s, z), s along the leaf from
    the opening's edge plane: the last upright's face at the beam (A), where
    the diagonal's underside meets the beam (B) and that upright (C). The
    diagonal's top runs from the top member's end down to the beam's end."""
    sW, sE = NOSE + g.width, g.end
    P, Q = (sW, G_TOP), (sE, G_BEAM[1])
    ln = math.hypot(Q[0] - P[0], Q[1] - P[1])
    d = ((Q[0] - P[0]) / ln, (Q[1] - P[1]) / ln)
    n = (d[1], -d[0])                       # down and back, into the triangle
    o = (P[0] + n[0] * G_UP, P[1] + n[1] * G_UP)
    C = (sW, o[1] + (sW - o[0]) / d[0] * d[1])
    B = (o[0] + (G_BEAM[1] - o[1]) / d[1] * d[0], G_BEAM[1])
    return (sW, G_BEAM[1]), B, C


def gate_panels(g, panels):
    """The meshed panels' (s0, s1) between the uprights: one at the nose,
    one at the tail's start, and *panels* - 1 between, evenly."""
    sN, sW = NOSE, NOSE + g.width
    ups = [(sN, sN + G_UP)]
    ups += [(sN + g.width * i / panels - G_UP / 2.0, sN + g.width * i / panels + G_UP / 2.0)
            for i in range(1, panels)]
    ups.append((sW - G_UP, sW))
    return [(a[1], b[0]) for a, b in zip(ups, ups[1:])]


ROLES = {"panel": Bay(PITCH), "panel_half": Bay(HALF), "post": Post(),
         "run_10m": Run(RUN_BAYS)}
for _w, _width in OPENINGS.items():
    for _side in ("left", "right"):
        ROLES["gate_%s_%s" % (_w, _side)] = Gate(_width, _side)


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
        if isinstance(bay, Run):
            # the joint rule: posts on every bay axis from the -X joint on,
            # none on the +X joint; a crossing of the mesh on each axis, as
            # on every joint axis of the bays
            want = [-bay.pitch / 2.0 + PITCH * i for i in range(bay.bays)]
            if len(bay.posts) != bay.bays or any(
                    abs(a - b) > EPS for a, b in zip(bay.posts, want)):
                p.append("the %s's posts are not on its bay axes, the +X joint's left out" % name)
            if abs(bay.axes[-1] - bay.x1) > EPS or abs(bay.x0 + bay.x1) > EPS:
                p.append("the %s's joint axes are not at -/+ half its length" % name)
            if any(abs((a - bay.x0) / DIAMOND - round((a - bay.x0) / DIAMOND)) > 1e-6
                   for a in bay.axes):
                p.append("a post axis of the %s is off the mesh's crossings" % name)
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
    # the gate: its atlas rows, and its parts clear of the fence line (a post
    # stands anywhere along it), of each other and of the opening
    if not (GATE_ROWS[0] <= GATE_BAND[0] and G_Y0 - PAD >= GATE_BAND[0]
            and G_Y0 + m(GUIDE_Z[1]) + PAD <= GATE_BAND[1]):
        p.append("the gate band runs off its rows")
    p += atlas.region_problems(GATE_PATCHES, ATLAS, edge=PAD, bands_top=GATE_BAND[1],
                               band_gap=PAD)
    p += ["%s runs off the gate's rows" % a for a, (_, ay, _, ah) in sorted(GATE_PATCHES.items())
          if ay + ah + PAD > GATE_ROWS[1]]
    if not Y_CLEAR > R_CAP + 0.01:
        p.append("a gate stands within 10 mm of the fence line's posts")
    if not (GUIDE_Y[0] >= Y_CLEAR and LEAF_Y[0] - GUIDE_GAP >= GUIDE_Y[0] + GUIDE_W
            and LEAF_Y[1] + GUIDE_GAP <= GUIDE_Y[1] - GUIDE_W):
        p.append("the guide's legs do not straddle the leaf clear of it")
    if not (G_TOP + 0.01 < GUIDE_Z[0] < GUIDE_Z[1]):
        p.append("the guide's top bar does not clear the leaf")
    if not (0.0 < NOSE < GUIDE_X[0] and GUIDE_X[0] > R_CAP + 0.01):
        p.append("the nose or the guide reaches the opening or its post")
    if not (0 < GUIDE_LEGS_FROM <= 3 and all(0 <= t < 3 for t in CARRIAGE_TIERS)):
        p.append("the guide's legs are prisms on LOD0, or LOD3 keeps carriages")
    if not (LEAF_YC + CARRIAGE[1] / 2.0 > LEAF_Y[1] and LEAF_YC - CARRIAGE[1] / 2.0 < LEAF_Y[0]):
        p.append("a carriage is no wider than the beam: a wedge's slope would meet it")
    if not (CARRIAGE[1] / 2.0 < LEAF_YC - Y_CLEAR and G_BEAM[0] > G_GAP * 2):
        p.append("a carriage reaches the fence line or the ground")
    for piece in [piece] if isinstance(piece, Gate) else []:
        a, b = piece.carriages
        if not (GUIDE_X[1] + 0.02 < a - CARRIAGE[0] / 2.0 and b + CARRIAGE[0] / 2.0
                < NOSE + piece.tail and b - a > CARRIAGE[0] + 0.3):
            p.append("the carriages are not under the beam both open and shut")
        if not piece.width / piece.panels <= G_PANEL + EPS:
            p.append("a meshed panel is wider than G_PANEL")
        A, B, C = tail_hole(piece)
        if not (B[0] - A[0] > 0.3 and C[1] - A[1] > 0.3):
            p.append("the tail's triangle closes up")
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
    # the gate: the leaf's and guide's tube, V = height; the carriage's
    # side, its two rollers and its foot, and its top
    g0, g1 = GATE_BAND
    c.paint(0, ATLAS, g0, g1, ID_FRAME, 1.0, 1.0, height=0.0)
    bands = dict(BAND_ROWS, GATE=GATE_BAND)
    c.check_bands({k: (v, {ID_FRAME, ID_CAP}) for k, v in bands.items()})
    spec = {"blank": (ID_BLANK, 1.0, 1.0), "soffit": (ID_CAP, 0.78, 0.70),
            "cap": (ID_CAP, 1.0, 1.0)}
    atlas.paint_patches(c, PATCHES, spec)
    atlas.paint_patches(c, GATE_PATCHES, {"carriage": (ID_CARR, 1.0, 1.0),
                                          "carriage_top": (ID_CARR, 0.80, 0.85)})
    x, y, w, h = GATE_PATCHES["carriage"]
    for sgn in (-1.0, 1.0):
        c.disc(x + w / 2.0 + sgn * m(ROLLER[0]), y + m(ROLLER[1]), m(ROLLER[2]),
               ID_ROLLER, 1.0, 0.80)
    c.mul(x - PAD, x + w + PAD, y - PAD, y + 1.0, 0.80, ao=0.75)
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
    # the gate's leaf and guide: soil splash up from the ground, on V = height
    w.splash(0, ATLAS, G_Y0, G_Y0 + m(0.8), (ID_FRAME,), amount=0.16, fall=0.12)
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
        maps = dict(frame, **tile) if has_cutout(ROLES[role]) else frame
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
    x, y, w, h = PATCHES[name] if name in PATCHES else GATE_PATCHES[name]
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


def post(S, level, x=0.0):
    """The post on the axis *x* as a solid of revolution of its profile,
    from the centre of its foot up to the centre of its top: the tube, the cap's underside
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
        return (x + r * math.cos(t), r * math.sin(t), z)

    def top(co):
        u, v = cap_top(co)
        return (u - x * PPM, v)
    S.face([p(prof[0][0], 0.0, t) for t in reversed(th[:-1])], patch("blank"), 0)
    for i, ((ra, za), (rb, zb)) in enumerate(zip(prof, prof[1:])):
        if rb < EPS:                               # the top: a fan or a flat face
            if abs(za - zb) < EPS:
                S.face([p(ra, za, t) for t in th[:-1]], top, 0)
            else:
                for k in range(n):
                    S.face([p(ra, za, th[k]), p(ra, za, th[k + 1]), (x, 0.0, zb)],
                           top, 0, group="dome")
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


def g_uv(co):
    """Every leaf and guide face on the gate band: U = x + y, V = height."""
    return ((co.x + co.y) * PPM, G_Y0 + co.z * PPM)


def tess(loops):
    """An (a, b) region, an outline and its holes, as triangles."""
    from mathutils import Vector, geometry
    import shell_build
    flat = [p for lp in loops for p in lp]
    tris = geometry.tessellate_polygon([[Vector((a, b, 0.0)) for a, b in lp] for lp in loops])
    return [(flat[i], flat[j], flat[k]) for i, j, k in shell_build.flip_slivers(flat, tris)]


def plate(S, regions, rims, y0, y1):
    """A closed solid from y0 to y1 of (s, z) regions: each region (loops,
    uv, material, given) is laid on both faces, triangulated unless *given*
    lists its triangles already; *rims* (loops, uv, material) close the
    sides along every edge of their loops."""
    for y in (y0, y1):
        for loops, uv, mat, given in regions:
            for tri in (loops if given else tess(loops)):
                S.face([(a, y, b) for a, b in tri], uv, mat)
    for loops, uv, mat in rims:
        for lp in loops:
            for (a0, b0), (a1, b1) in zip(lp, lp[1:] + lp[:1]):
                S.face([(a0, y0, b0), (a1, y0, b1), (a1, y1, b1), (a0, y1, b0)], uv, mat)


def prism_x(S, loop, x0, x1, uv, mat=0):
    """A closed solid from x0 to x1 of a (y, z) outline."""
    for x in (x0, x1):
        for tri in tess([loop]):
            S.face([(x, a, b) for a, b in tri], uv, mat)
    for (a0, b0), (a1, b1) in zip(loop, loop[1:] + loop[:1]):
        S.face([(x0, a0, b0), (x0, a1, b1), (x1, a1, b1), (x1, a0, b0)], uv, mat)


def rect(s0, s1, z0, z1):
    return [(s0, z0), (s1, z0), (s1, z1), (s0, z1)]


def guide(S, level):
    """The guide frame at the opening's edge: two square legs straddling
    the leaf under a top bar over it, where the guide rollers ride; from
    GUIDE_LEGS_FROM the two legs alone, each an upright triangular prism,
    flat outward, its apex toward the leaf; on LOD3 one such prism in LOD0's
    plan bounds, its base on the nose and its apex on the leaf's centre line
    at the legs' far face (the leaf starts behind it)."""
    (y0, y1), (z0, z1), w = GUIDE_Y, GUIDE_Z, GUIDE_W

    def upright(tri, uvs):
        S.face([(x, y, 0.0) for x, y in tri], g_uv)
        S.face([(x, y, z1) for x, y in reversed(tri)], g_uv)
        for (xa, ya), (xb, yb), uv in zip(tri, tri[1:] + tri[:1], uvs):
            S.face([(xa, ya, 0.0), (xa, ya, z1), (xb, yb, z1), (xb, yb, 0.0)], uv)

    # each slope samples the band as the legs' outer face on its side
    # (U = x + y0 or x + y1), not by its own x + y, which runs on into the
    # band's leaf columns and shows their painting
    side = [lambda co, yf=yf: ((co.x + yf) * PPM, G_Y0 + co.z * PPM) for yf in (y0, y1)]
    if level == 3:
        # an edge, not a face, toward the leaf's end: a face there, 1 mm
        # behind the end's rim, would be shut off from the light, and seen
        # through the mesh past the culled rim it reads as a black band
        upright([(NOSE, y0), (GUIDE_X[1], LEAF_YC), (NOSE, y1)], side + [g_uv])
        return
    if level >= GUIDE_LEGS_FROM:
        xm = (GUIDE_X[0] + GUIDE_X[1]) / 2.0
        upright([(GUIDE_X[0], y0), (GUIDE_X[1], y0), (xm, y0 + w)], [side[0], g_uv, g_uv])
        upright([(GUIDE_X[1], y1), (GUIDE_X[0], y1), (xm, y1 - w)], [side[1], g_uv, g_uv])
        return
    loop = [(y0, 0.0), (y0 + w, 0.0), (y0 + w, z0), (y1 - w, z0), (y1 - w, 0.0), (y1, 0.0),
            (y1, z1), (y0, z1)]
    prism_x(S, loop, GUIDE_X[0], GUIDE_X[1], g_uv)


def carriage(S, cx, wedge=False):
    """A roller carriage on the ground under the beam: a box, its sides on
    the carriage patch (rollers painted), its top and foot on another; a
    *wedge* keeps the box's yard side and foot, its street side sloping up
    to the yard side's top (8 triangles)."""
    x, y, w, h = GATE_PATCHES["carriage"]
    u0 = x + w / 2.0
    hx, hy = CARRIAGE[0] / 2.0, CARRIAGE[1] / 2.0
    x0, x1, y0, y1 = cx - hx, cx + hx, LEAF_YC - hy, LEAF_YC + hy
    z0, z1 = 0.0, G_BEAM[0] - G_GAP

    def side(co):
        return (u0 + (co.x - cx) * PPM, y + co.z * PPM)

    def end(co):
        return (u0 + (co.y - LEAF_YC) * PPM, y + co.z * PPM)
    if wedge:
        S.face([(x0, y0, z0), (x1, y0, z0), (x1, y1, z1), (x0, y1, z1)], side)
        S.face([(x1, y1, z0), (x0, y1, z0), (x0, y1, z1), (x1, y1, z1)], side)
        S.face([(x0, y1, z0), (x0, y0, z0), (x0, y1, z1)], end)
        S.face([(x1, y0, z0), (x1, y1, z0), (x1, y1, z1)], end)
        S.face([(x0, y1, z0), (x1, y1, z0), (x1, y0, z0), (x0, y0, z0)], patch("carriage_top"))
        return
    S.face([(x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1)], side)
    S.face([(x1, y1, z0), (x0, y1, z0), (x0, y1, z1), (x1, y1, z1)], side)
    S.face([(x0, y1, z0), (x0, y0, z0), (x0, y0, z1), (x0, y1, z1)], end)
    S.face([(x1, y0, z0), (x1, y1, z0), (x1, y1, z1), (x1, y0, z1)], end)
    S.face([(x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)], patch("carriage_top"))
    S.face([(x0, y1, z0), (x1, y1, z0), (x1, y0, z0), (x0, y0, z0)], patch("carriage_top"))


def leaf(S, g, level):
    """The leaf, parked, in (s, z) with s = x (the right hand; build_lod
    mirrors the left). LOD0: the welded frame as one solid with the panels
    and the tail open through it, and a meshed slab in each panel. LOD1 and
    LOD2: one solid the frame's depth, its faces carrying the frame, the
    mesh (the cutout) and the tail (a hole texel), LOD2 without the middle
    uprights. LOD3: one slab of the beam, the end upright, the diagonal and
    the meshed part up to the top, behind the guide (no top member or
    middle uprights: the top's rim carries the frame)."""
    sN, sW, sE = NOSE, NOSE + g.width, g.end
    (zb0, zb1), zt, zm = G_BEAM, G_TOP, G_TOP - G_TOPW
    mesh = tile_uv(NOSE)
    y0, y1 = LEAF_Y
    if level == 3:
        x0 = GUIDE_X[1] + G_GAP
        A, B, C = tail_hole(g)
        P, Q = (sW, zt), (sE, zb1)
        U0, U1 = (sW - G_UP, zb1), (sW - G_UP, zt)         # the end upright, to the top
        frame = [(x0, zb0), (sE, zb0), Q, P, U1, U0, (x0, zb1)]
        outline = [(x0, zb0), (sE, zb0), Q, P, U1, (x0, zt), (x0, zb1)]
        plate(S, [([frame, [A, B, C]], g_uv, 0, False),
                  ([rect(x0, U0[0], zb1, zt)], mesh, 1, False), ([[A, B, C]], hole, 1, True)],
              [([outline], g_uv, 0)], y0, y1)
        return
    outline = [(sN, zb0), (sE, zb0), (sE, zb1), (sW, zt), (sN, zt)]
    panels = [rect(a, b, zb1, zm) for a, b in gate_panels(g, 1 if level == 2 else g.panels)]
    tail = list(tail_hole(g))
    if level == 0:
        plate(S, [([outline] + panels + [tail], g_uv, 0, False)],
              [([outline] + panels + [tail], g_uv, 0)], y0, y1)
        for p in panels:
            (a, z0), (b, z1) = p[0], p[2]
            r = rect(a + G_GAP, b - G_GAP, z0 + G_GAP, z1 - G_GAP)
            plate(S, [([r], mesh, 1, False)], [([r], hole, 1)], LEAF_YC - HT, LEAF_YC + HT)
        return
    plate(S, [([outline] + panels + [tail], g_uv, 0, False)]
          + [([p], mesh, 1, False) for p in panels] + [([tail], hole, 1, False)],
          [([outline], g_uv, 0)], y0, y1)


def gate(S, g, level):
    leaf(S, g, level)
    guide(S, level)
    if level in g.carriage_tiers:
        for cx in g.carriages:
            carriage(S, cx, wedge=level in g.wedge_tiers)


def build_lod(name, piece, level):
    """One tier as an unlinked object: its closed solids, which touch
    nothing (a run's slab and rail pass through its posts, as laid bays'
    ends stand in theirs), triangulated and checked closed with no
    zero-area face. A left gate is the right one mirrored in x."""
    import bmesh
    from asset_build import to_object
    S = Solids()
    if isinstance(piece, Gate):
        gate(S, piece, level)
        if piece.away < 0:
            for v in S.B.bm.verts:
                v.co.x = -v.co.x
    elif isinstance(piece, Post):
        post(S, level)
    elif RAIL_SIDES[level] == "box":
        slab(S, piece, 0.0, Z_BAY, R_RAIL, mesh_to=Z_MESH)
    else:
        slab(S, piece, 0.0, Z_MESH, HT)
        rail(S, piece, RAIL_SIDES[level])
    for x in getattr(piece, "posts", ()):
        post(S, level, x)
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
    post's tube (LOD0), a run's both as one outline; a gate's, the
    rectangle round what stands on the ground (the guide's legs and the carriages; the leaf rides above it)."""
    if isinstance(piece, Gate):
        hx = CARRIAGE[0] / 2.0
        x0, x1 = GUIDE_X[0], piece.carriages[1] + hx
        pts = [(x0, GUIDE_Y[0]), (x1, GUIDE_Y[0]), (x1, GUIDE_Y[1]), (x0, GUIDE_Y[1])]
        return [(piece.away * x, y) for x, y in pts]
    if isinstance(piece, Post):
        n = POST_SIDES[0]
        return [(R_POST * math.cos(2 * math.pi * k / n), R_POST * math.sin(2 * math.pi * k / n))
                for k in range(n)]
    if isinstance(piece, Run):
        # along the street side from the -X end and back along the yard's:
        # each tube's 12-gon, cut where the slab's face enters its first edge
        # either side of the slab
        n = POST_SIDES[0]
        ring = [(R_POST * math.cos(2 * math.pi * k / n), R_POST * math.sin(2 * math.pi * k / n))
                for k in range(1, n // 2)]                 # above the slab, +X to -X
        cut = R_POST + (ring[0][0] - R_POST) * HT / ring[0][1]
        side = []
        for i, a in enumerate(piece.posts):
            side += [(a - (cut if i else R_POST), HT if i else 0.0)]
            side += [(a + x, y) for x, y in reversed(ring)] + [(a + cut, HT)]
        side.append((piece.x1, HT))
        return [(x, 0.0 - y) for x, y in side] + side[:0:-1]
    return [(piece.x0, -HT), (piece.x1, -HT), (piece.x1, HT), (piece.x0, HT)]


def line(piece):
    """The sidecar's line (scripts/model_facts.py, LINE_KEYS; a gate adds
    GATE_KEYS), in the exported frame's x (the build frame's)."""
    if isinstance(piece, Gate):
        s, w = piece.away, piece.width
        return {"role": "gate", "pitch_m": piece.pitch,
                "joints_x": [s * R_CAP, -s * (w + R_CAP)], "joint_rule": "post",
                "post_diameter_m": D_POST, "scale_x": [1.0, 1.0], "shear_max": 0.0,
                "gate": {"kind": GATE_KIND, "opening_m": w, "edges_x": [0.0, -s * w],
                         "leaf_side": "+x" if s > 0 else "-x", "inner_side": "-z",
                         "state": "open", "leaf_m": piece.leaf, "leaf_top_m": G_TOP,
                         "park_x": sorted([0.0, s * piece.end])}}
    if isinstance(piece, Post):
        return {"role": "post", "pitch_m": 0.0, "joints_x": [0.0], "joint_rule": "post",
                "post_diameter_m": D_POST, "scale_x": [1.0, 1.0], "shear_max": 0.0}
    return {"role": "bay", "pitch_m": piece.pitch, "joints_x": [piece.x0, piece.x1],
            "joint_rule": "post", "post_diameter_m": D_POST, "scale_x": list(SCALE_X),
            "shear_max": SHEAR_MAX}


def facts(piece):
    """The facts sidecar's per-piece half: no storeys, dwellings or doors;
    the line (a gate's with its gate block). A run states none, as the brick
    runs do: LINE_KEYS has no key for posts inside a piece, and its joint
    rule is check_layout()'s and its notes.md's."""
    out = {"hero": False, "dwellings": 0, "footprint": footprint(piece), "storeys": [],
           "doors": []}
    if not isinstance(piece, Run):
        out["line"] = line(piece)
    return out


# ==================================================================== asset
def piece_asset(here, role):
    """(Asset, build_all, facts) for the piece of *role* (ROLES); the pivot
    is authored at the origin (asset_build.Asset's pivot=), which is also
    the plan's centre for a bay or post (a run's -X post reaches a radius
    past its joint axis), and on the opening's edge plane, outside the
    piece, for a gate. The bays, runs and gates carry the cutout."""
    import asset_build
    asset_build.check_toolchain()
    piece = ROLES[role]
    name = asset_name(role)
    A = asset_build.Asset(name, here, VARIANTS, DEFAULT_VARIANT, night_lit=False,
                          pivot=(0.0, 0.0, 0.0),
                          cutout=CUTOFF if has_cutout(piece) else False)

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
