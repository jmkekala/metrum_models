# SPDX-License-Identifier: GPL-3.0-or-later

"""grillikatos: the grill shelter's dimensions, atlas layout and textures.

The numbers build.py builds from and the pixels the atlas paints them into
live here together, so a change to one is made beside the other. Importing
needs numpy alone (Blender's Python reads the layout); painting needs scipy
and Pillow, imported where used. Write the textures, from the repository
root, before the Blender build reads them:

    python3 props/yard/grillikatos/grillikatos_atlas.py export

Build frame: metres, Z up, the open front toward -Y, the origin on the
ground at the centre of the roof's plan, which is the plan bounds' centre
(the pivot). Blender (x, y, z) is glTF (x, z, -y).

The shelter: a pent roof of bitumen felt on battens, its high eave over the
open front, on four 90 mm posts carrying a beam front and back and four
rafters; a boarded back wall to the roof, boarded half-walls down both
sides under a cap board; a brick grill against the back wall, its hearth's
fire opening a sooted recess, its stack open at the top through the roof;
one bench along the -X half-wall.
"""

import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
SCRIPTS = os.path.normpath(os.path.join(HERE, "..", "..", "..", "scripts"))
if SCRIPTS not in sys.path:
    sys.path.insert(0, SCRIPTS)
import atlas  # noqa: E402
import brickwork  # noqa: E402
import weathering  # noqa: E402

ASSET = "grillikatos"
ATLAS = 512
PPM = 64.0

# ================================================================ geometry
# The roof: one plane falling from the open front (-Y) to the back.
PITCH = math.radians(11.0)
TAN, COS = math.tan(PITCH), math.cos(PITCH)
ROOF_X = 1.50                     # the roof's half width
ROOF_Y0, ROOF_Y1 = -1.30, 1.30    # its front and back edges: 2.60 m deep
Z_FRONT = 2.45                    # the felt's top at the front edge
SLOPE_LEN = (ROOF_Y1 - ROOF_Y0) / COS


def z_top(y):
    """The felt's top at plan y."""
    return Z_FRONT - (y - ROOF_Y0) * TAN


Z_BACK = z_top(ROOF_Y1)           # 1.945
BOARD_T = 0.04                    # felt on roof boards, measured vertically
RAFTER_D, RAFTER_W = 0.145, 0.045
RAFTER_X = (-1.30, -0.433, 0.433, 1.30)      # the end ones over the posts
FASCIA_H, FASCIA_T = 0.20, 0.022  # the fascia hides the rafters' ends


def z_board(y):
    """The roof boards' underside: the soffit between the rafters."""
    return z_top(y) - BOARD_T


def z_rafter(y):
    """The rafters' underside."""
    return z_board(y) - RAFTER_D


# Posts, 90 mm square, centres 2.60 apart across and 2.00 front to back:
# the 0.40 front and 0.20 back overhangs from the post centres then give
# the 2.60 m roof. A beam 90 x 170 mm on the front posts under the rafters;
# at the back the framed wall's top plate carries them, and the back posts
# run up to the roof boards with it.
POST = 0.09
POST_X = 1.30
POST_Y = (-0.90, 1.10)            # front, back
BEAM_W, BEAM_D = POST, 0.17      # as wide as the posts, flush with them
BEAM_X = 1.43                     # the front beam's half length: 0.085 past the posts


def beam_top(yc):
    """A beam on posts at y = yc: its top level, at the rafters' underside
    over its high (front) edge, so the sloping rafters bear on it."""
    return z_rafter(yc - BEAM_W / 2.0)


def beam_bottom(yc):
    return beam_top(yc) - BEAM_D


# Walls in the posts' plane, boarded both sides, each face INSET behind the
# posts' faces: the back wall from post to post up to the roof boards, the
# half-walls from the front posts to the back posts under a cap board at
# 0.95. The inset is a reveal, and it keeps the walls' corners off the
# posts' where LOD1 and LOD2 are touching solids rather than a union.
INSET = 0.01
WALL_T = POST - 2 * INSET
PX0, PX1 = POST_X - POST / 2.0, POST_X + POST / 2.0      # 1.255, 1.345
PYF = (POST_Y[0] - POST / 2.0, POST_Y[0] + POST / 2.0)   # -0.945, -0.855
PYB = (POST_Y[1] - POST / 2.0, POST_Y[1] + POST / 2.0)   # 1.055, 1.145
WALL_IN = PYB[0] + INSET          # the back wall's inner face, 1.065
WX0, WX1 = PX0 + INSET, PX1 - INSET                      # half-walls, 1.265 .. 1.335
BACK_TOP = z_board(WALL_IN) + 0.012   # the back wall runs up into the boards
HALF_TOP = 0.92                   # the half-walls under their cap
CAP_T, CAP_W = 0.03, 0.12         # the cap: 0.92 .. 0.95, 15 mm over each face
CAP_TOP = HALF_TOP + CAP_T

# The grill, centred on the back wall: a brick hearth of ten courses under
# a cast worktop slab, the fire opening a recess in its front, and the stack
# rising from the slab at the back, through the roof, open at the top.
COURSE = brickwork.COURSE
HEARTH_X = 0.50                   # half width
HEARTH_Y = (WALL_IN - 0.60, WALL_IN)        # 0.465 .. 1.065, against the wall
HEARTH_TOP = 10 * COURSE                    # 0.78125
SLAB_OVER = 0.03                            # the slab overhangs front and sides
SLAB_TOP = 0.85
FIRE_X = 0.28                               # the opening's half width
FIRE_Z = (5 * COURSE, 9 * COURSE)           # 0.391 .. 0.703
FIRE_DEPTH = 0.40
STACK_X = 0.26                              # 0.52 x 0.39 in plan
STACK_Y = (WALL_IN - 0.39, WALL_IN)         # 0.675 .. 1.065
STACK_TOP = 2.90
STACK_WALL = 0.09                           # the rim round the flue
FLUE_DEPTH = 0.75                           # the flue floor, clear of the roof

# The bench along the -X half-wall: seat boards on three front legs and a
# ledger on the wall (not modelled), from just inside the front post to the
# back wall.
BENCH_X = (-WX0, -WX0 + 0.48)               # -1.265 .. -0.785
BENCH_Y = (-0.80, PYB[0])                   # -0.80 .. 1.055, to the back post
SEAT_TOP, SEAT_T = 0.45, 0.045
LEG = 0.06
LEG_Y = (-0.74, 0.125, 0.995)


def stack_roof_line():
    """The felt's top at the stack's front and back faces."""
    return z_top(STACK_Y[0]), z_top(STACK_Y[1])


# ================================================================== atlas
# V up, in pixels, 64 texels/m. Unique regions for the felt and the soffit
# (U = x, V the slope distance from the back edge), and for the brick: the
# hearth (U round its three faces, V height) and the stack (U round its four
# faces, V height). Bands whose V is height from the ground for the boarding
# and the posts; wrap strips for the fascia, beams, rafters, cap boards and
# the bench seat; flat patches for ends, linings and buried faces.
ROOF_R = (4, 4, 192, 170)
SOFFIT_R = (204, 4, 192, 170)
POST_R = (404, 4, 24, 136)
BOARD_R = (4, 182, 192, 128)
STACK_R = (204, 182, 120, 134)
HEARTH_R = (332, 182, 144, 56)
BENCH_R = (332, 246, 122, 70)
FASCIA_R = (4, 318, 196, 14)
BEAM_R = (4, 340, 188, 36)
CAP_R = (4, 380, 126, 14)
BENCH_FRONT_R = (138, 380, 122, 32)       # LOD2's bench front: seat edge, shadow, legs
RAFTER_R = (204, 322, 172, 24)
SLAB_R = (384, 324, 72, 44)
GRATE_R = (462, 324, 40, 28)
PATCH_X0, PATCH_Y0, PATCH_W, PATCH_STEP = 436, 4, 10, 16
PATCH_NAMES = ("trim", "body", "soot", "crown", "conc", "wood", "felt", "iron")
PATCHES = {n: (PATCH_X0 + PATCH_STEP * (i % 4), PATCH_Y0 + PATCH_STEP * (i // 4),
               PATCH_W, PATCH_W) for i, n in enumerate(PATCH_NAMES)}

(ID_FELT, ID_BODY, ID_TRIM, ID_BRICK, ID_BRICK2, ID_MORTAR, ID_CONC, ID_SOOT,
 ID_IRON, ID_WOOD, ID_FLASH, ID_ASH) = range(12)

# (roughness, metallic). Felt with its mineral granules and the punamulta's
# chalky film are the roughest of the timber and roof; the white trim is a
# satin oil paint. The iron is sooty cast iron, read as dielectric.
SURFACE = {ID_FELT: (0.88, 0.0), ID_BODY: (0.80, 0.0), ID_TRIM: (0.60, 0.0),
           ID_BRICK: (0.86, 0.0), ID_BRICK2: (0.86, 0.0), ID_MORTAR: (0.92, 0.0),
           ID_CONC: (0.90, 0.0), ID_SOOT: (0.96, 0.0), ID_IRON: (0.72, 0.0),
           ID_WOOD: (0.80, 0.0), ID_FLASH: (0.52, 0.0), ID_ASH: (0.95, 0.0)}

# Punamulta red ochre with white trim under dark grey felt, the house's own
# red; or a brown stain on everything timber under black felt. The same red
# brick grill in both.
VARIANTS = {
    "red": {ID_FELT: (58, 59, 60), ID_BODY: (124, 54, 44),
            ID_TRIM: (222, 219, 208), ID_WOOD: (130, 114, 94)},
    "brown": {ID_FELT: (40, 40, 41), ID_BODY: (98, 70, 51),
              ID_TRIM: (78, 57, 43), ID_WOOD: (112, 86, 63)},
}
DEFAULT_VARIANT = "red"
FIXED = {ID_BRICK: (128, 66, 52), ID_BRICK2: (106, 54, 43), ID_MORTAR: (150, 144, 134),
         ID_CONC: (146, 143, 136), ID_SOOT: (36, 34, 32), ID_IRON: (54, 52, 50),
         ID_FLASH: (72, 74, 76), ID_ASH: (98, 96, 92)}

BATTEN_X = (-1.46, -1.10, -0.37, 0.37, 1.10, 1.46)  # the felt's battens, down the slope
BATTEN_W, BATTEN_H = 0.055, 0.030
BOARD_W, BATTEN_V_W, BATTEN_V_H = 0.125, 0.045, 0.018   # vertical board and batten
SOFFIT_BOARD = 0.10               # roof boards across the rafters
ARRIS_H = 0.004


def m(v):
    return v * PPM


# ------------------------------------------------------- UV mappings, px
def roof_uv(x, y):
    x0, y0, _, _ = ROOF_R
    return x0 + m(x + ROOF_X), y0 + m((ROOF_Y1 - y) / COS)


def soffit_uv(x, y):
    x0, y0, _, _ = SOFFIT_R
    return x0 + m(x + ROOF_X), y0 + m((ROOF_Y1 - y) / COS)


def fascia_uv(s, z, y):
    """A fascia face: s metres along it, z height, y its plan y (V from the
    fascia's foot, which follows the slope)."""
    x0, y0, _, _ = FASCIA_R
    return x0 + m(s), y0 + m(z - (z_top(y) - FASCIA_H))


def post_uv(face, s, z):
    """A post's face (0 front, 1 +X, 2 back, 3 -X) at s across it."""
    x0, y0, _, _ = POST_R
    return x0 + m(face * POST + s), y0 + m(z)


def board_uv(s, z):
    x0, y0, _, _ = BOARD_R
    return x0 + m(s), y0 + m(z)


# the hearth's three faces in U order: -X side (back to front), front, +X
HEARTH_U = (0.0, HEARTH_Y[1] - HEARTH_Y[0], HEARTH_Y[1] - HEARTH_Y[0] + 2 * HEARTH_X)


def hearth_uv(face, s, z):
    x0, y0, _, _ = HEARTH_R
    return x0 + m(HEARTH_U[face] + s), y0 + m(z)


# the stack's four faces in U order, as asset_build.open_stack() walks them:
# front (-Y), +X, back (+Y), -X
_SW, _SD = 2 * STACK_X, STACK_Y[1] - STACK_Y[0]
STACK_U = (0.0, _SW, _SW + _SD, 2 * _SW + _SD)
STACK_PERIM = 2 * (_SW + _SD)


def stack_uv(face, s, z):
    x0, y0, _, _ = STACK_R
    return x0 + m(STACK_U[face] + s), y0 + m(z - SLAB_TOP)


def beam_uv(x, w):
    """x along the beam, w round its section from its front face's foot."""
    x0, y0, _, _ = BEAM_R
    return x0 + m(x + BEAM_X), y0 + m(w)


def rafter_uv(y, w):
    """y along the rafter (slope distance from its front end), w round its
    section: one side, the underside, the other side."""
    x0, y0, _, _ = RAFTER_R
    return x0 + m((y - (ROOF_Y0 + FASCIA_T)) / COS), y0 + m(w)


def cap_uv(s, w):
    x0, y0, _, _ = CAP_R
    return x0 + m(s), y0 + m(w)


def bench_uv(y, w):
    """y along the bench, w round the seat: top (wall to front), front edge,
    underside, back edge."""
    x0, y0, _, _ = BENCH_R
    return x0 + m(y - BENCH_Y[0]), y0 + m(w)


def bench_front_uv(y, z):
    x0, y0, _, _ = BENCH_FRONT_R
    return x0 + m(y - BENCH_Y[0]), y0 + m(z)


def slab_uv(x, y):
    x0, y0, _, _ = SLAB_R
    return x0 + m(x + HEARTH_X + SLAB_OVER), y0 + m(y - (HEARTH_Y[0] - SLAB_OVER))


def grate_uv(x, y):
    x0, y0, _, _ = GRATE_R
    return x0 + m(x + FIRE_X), y0 + m(y - HEARTH_Y[0])


def patch_centre(name):
    x, y, w, h = PATCHES[name]
    return x + w / 2.0, y + h / 2.0


# ================================================================ checks
def regions():
    rects = {"roof": ROOF_R, "soffit": SOFFIT_R, "post": POST_R, "board": BOARD_R,
             "stack": STACK_R, "hearth": HEARTH_R, "bench": BENCH_R,
             "fascia": FASCIA_R, "beam": BEAM_R, "cap": CAP_R, "rafter": RAFTER_R,
             "slab": SLAB_R, "grate": GRATE_R, "bench_front": BENCH_FRONT_R}
    rects.update({"patch_" + k: v for k, v in PATCHES.items()})
    return rects


def check_layout():
    """The regions fit the atlas apart, and each holds what maps onto it."""
    problems = atlas.region_problems(regions(), ATLAS, edge=2, gap=4)
    need = {
        "roof": (m(2 * ROOF_X), m(SLOPE_LEN)),
        "soffit": (m(2 * ROOF_X), m(SLOPE_LEN)),
        "post": (m(4 * POST), m(beam_bottom(POST_Y[0]) + 0.02)),
        "board": (m(2 * PX0), m(BACK_TOP)),
        "stack": (m(STACK_PERIM), m(STACK_TOP - SLAB_TOP)),
        "hearth": (m(HEARTH_U[2] + HEARTH_Y[1] - HEARTH_Y[0]), m(SLAB_TOP)),
        "bench": (m(BENCH_Y[1] - BENCH_Y[0]), m(2 * (BENCH_X[1] - BENCH_X[0] + SEAT_T))),
        "fascia": (m(2 * ROOF_X), m(FASCIA_H)),
        "beam": (m(2 * BEAM_X), m(2 * (BEAM_D + BEAM_W))),
        "cap": (m(PYB[0] - PYF[1]), m(2 * CAP_T + CAP_W)),
        "rafter": (m((ROOF_Y1 - ROOF_Y0 - 2 * FASCIA_T) / COS), m(2 * RAFTER_D + RAFTER_W)),
        "slab": (m(2 * (HEARTH_X + SLAB_OVER)), m(HEARTH_Y[1] - HEARTH_Y[0] + SLAB_OVER)),
        "grate": (m(2 * FIRE_X), m(FIRE_DEPTH)),
        "bench_front": (m(BENCH_Y[1] - BENCH_Y[0]), m(SEAT_TOP)),
    }
    rects = regions()
    for name, (u, v) in need.items():
        _, _, w, h = rects[name]
        if u > w + 1e-6 or v > h + 1e-6:
            problems.append("%s needs %.1f x %.1f px, has %d x %d" % (name, u, v, w, h))
    return problems


# ================================================================ painting
def _board(c, x0, x1, y0, y1, mid, shade=1.0, ao=1.0, h=ARRIS_H, w=0.7, axes="xy"):
    c.paint(x0, x1, y0, y1, mid=mid, shade=shade, ao=ao)
    c.bevel(x0, x1, y0, y1, h, w, axes=axes)


def paint_roof(c):
    """Felt between battens running down the slope, each batten under a
    felt cap strip; a sheet collar round the stack; granules as noise."""
    x0, y0, w, h = ROOF_R
    c.paint(x0 - 2, x0 + w + 2, y0 - 2, y0 + h + 2, mid=ID_FELT, shade=1.0, ao=1.0,
            height=0.0)
    sy, sx, Y, X = c.field(x0 - 2, x0 + w + 2, y0 - 2, y0 + h + 2)
    grain = atlas.noise(c, 71, 0.6)[sy, sx]
    sheet = atlas.noise(c, 72, 18.0, 30.0)[sy, sx]
    c.shade[sy, sx] *= 1.0 + 0.05 * grain + 0.04 * sheet
    c.height[sy, sx] += 0.0004 * grain
    # battens: a rounded cap BATTEN_W wide, BATTEN_H high
    for bx in BATTEN_X:
        cx = x0 + m(bx + ROOF_X)
        half = m(BATTEN_W) / 2.0
        d = np.abs(X - cx) / half
        bump = np.where(d < 1.0, np.sqrt(np.clip(1.0 - d ** 4, 0.0, 1.0)), 0.0)
        c.height[sy, sx] = np.maximum(c.height[sy, sx], BATTEN_H * bump)
        c.ao[sy, sx] = np.minimum(c.ao[sy, sx], np.where(
            (d >= 1.0) & (d < 1.9), 0.80 + 0.2 * (d - 1.0) / 0.9, 1.0))
        c.shade[sy, sx] *= np.where(d < 1.0, 0.94, 1.0)
    # the stack's collar: a painted sheet skirt 0.07 m round its foot
    u0, v1 = roof_uv(-STACK_X, STACK_Y[0])
    u1, v0 = roof_uv(STACK_X, STACK_Y[1])
    k = m(0.07)
    c.paint(u0 - k, u1 + k, v0 - k, v1 + k, mid=ID_FLASH, shade=1.0, ao=1.0)
    c.bevel(u0 - k, u1 + k, v0 - k, v1 + k, 0.006, 1.0)
    c.paint(u0, u1, v0, v1, mid=ID_FLASH, shade=0.8, ao=0.7, height=0.006)


def paint_soffit(c):
    """The roof boards' underside, painted with the body: boards across the
    rafters, each its own tone, the rafters as stripes where LOD0 has them
    (LOD1's flat underside shows them painted)."""
    x0, y0, w, h = SOFFIT_R
    c.paint(x0 - 2, x0 + w + 2, y0 - 2, y0 + h + 2, mid=ID_BODY, shade=0.86, ao=0.82,
            height=0.0)
    sy, sx, Y, X = c.field(x0 - 2, x0 + w + 2, y0 - 2, y0 + h + 2)
    p = m(SOFFIT_BOARD)
    k = np.floor((Y - y0) / p).astype(np.int64)
    r = (Y - y0) / p - k
    c.shade[sy, sx] *= 0.95 + 0.10 * atlas.hash_unit(k, 61)
    joint = r < 0.12
    c.height[sy, sx] = np.where(joint, -0.003, 0.0)
    c.ao[sy, sx] = np.where(joint, 0.70, c.ao[sy, sx])
    for rx in RAFTER_X:
        cx = x0 + m(rx + ROOF_X)
        hw = m(RAFTER_W) / 2.0
        d = np.abs(X - cx)
        on = d < hw
        c.mid[sy, sx][on] = ID_BODY
        c.shade[sy, sx][on] = 0.96
        c.ao[sy, sx][on] = 1.0
        c.height[sy, sx][on] = 0.0
        # the corner where rafter and boards meet: occluded a little way out
        near = (d >= hw) & (d < hw + 4.0)
        c.ao[sy, sx][near] = np.minimum(c.ao[sy, sx][near],
                                        (0.62 + 0.2 * (d[near] - hw) / 4.0))
    # soot round the stack's hole, fading over 0.5 m
    su0, sv1 = soffit_uv(-STACK_X, STACK_Y[0])
    su1, sv0 = soffit_uv(STACK_X, STACK_Y[1])
    dx = np.maximum(np.maximum(su0 - X, X - su1), 0.0)
    dy = np.maximum(np.maximum(sv0 - Y, Y - sv1), 0.0)
    dist = np.hypot(dx, dy) / PPM
    c.shade[sy, sx] *= 1.0 - 0.45 * np.exp(-dist / 0.22)


def paint_posts(c):
    """The posts' four faces side by side, each a board with its arrises."""
    x0, y0, w, h = POST_R
    c.paint(x0 - 2, x0 + w + 2, y0 - 2, y0 + h + 2, mid=ID_TRIM, shade=1.0, ao=1.0)
    for f in range(4):
        a = x0 + m(f * POST)
        c.bevel(a, a + m(POST), y0 - 2, y0 + h + 2, ARRIS_H, 0.6, axes="x")
    sy, sx = c.sl(x0 - 2, x0 + w + 2, y0 - 2, y0 + h + 2)
    c.shade[sy, sx] *= 1.0 + 0.03 * atlas.noise(c, 81, 0.6, 10.0)[sy, sx]


def paint_boarding(c):
    """Vertical board and batten: boards BOARD_W wide, each with its own
    tone and grain, a batten over every joint."""
    x0, y0, w, h = BOARD_R
    c.paint(x0 - 2, x0 + w + 2, y0 - 2, y0 + h + 2, mid=ID_BODY, shade=1.0, ao=1.0,
            height=0.0)
    sy, sx, Y, X = c.field(x0 - 2, x0 + w + 2, y0 - 2, y0 + h + 2)
    p = m(BOARD_W)
    u = X - x0 + m(BOARD_W) / 2.0
    k = np.floor(u / p).astype(np.int64)
    r = u / p - k                                  # 0 .. 1 across a pitch
    tone = 0.93 + 0.12 * atlas.hash_unit(k, 91)
    grain = atlas.noise(c, 92, 0.5, 14.0)[sy, sx]
    c.shade[sy, sx] = tone * (1.0 + 0.04 * grain)
    # the batten over the joint at r = 0: a raised strip BATTEN_V_W wide
    bw = BATTEN_V_W / BOARD_W / 2.0
    d = np.minimum(r, 1.0 - r) / bw                 # 0 at the joint, 1 at its edge
    on = d < 1.0
    c.height[sy, sx] = np.where(on, BATTEN_V_H * np.clip((1.0 - d) * 4.0, 0.0, 1.0),
                                0.0)
    c.shade[sy, sx] = np.where(on, 0.98 + 0.04 * atlas.hash_unit(k, 93), c.shade[sy, sx])
    near = (d >= 1.0) & (d < 1.8)
    c.ao[sy, sx] = np.where(near, 0.78 + 0.22 * (d - 1.0) / 0.8, c.ao[sy, sx])


def paint_strips(c):
    """The fascia, beams, rafters and cap boards: boards wrapped round
    their sections, an arris at every corner."""
    x0, y0, w, h = FASCIA_R
    _board(c, x0 - 2, x0 + w + 2, y0 - 2, y0 + h + 2, ID_TRIM, axes="y")
    # the felt turned down over the fascia's top, a drip edge
    c.paint(x0 - 2, x0 + w + 2, y0 + m(FASCIA_H - 0.025), y0 + h + 2, mid=ID_FELT,
            shade=0.9, ao=1.0, height=0.003)
    c.paint(x0 - 2, x0 + w + 2, y0 + m(FASCIA_H - 0.025) - 0.6,
            y0 + m(FASCIA_H - 0.025), mid=ID_TRIM, shade=0.75, ao=0.7)
    x0, y0, w, h = BEAM_R
    c.paint(x0 - 2, x0 + w + 2, y0 - 2, y0 + h + 2, mid=ID_TRIM, shade=1.0, ao=1.0)
    v = 0.0
    for d in (BEAM_D, BEAM_W, BEAM_D, BEAM_W):
        c.bevel(x0 - 2, x0 + w + 2, y0 + m(v), y0 + m(v + d), ARRIS_H, 0.6, axes="y")
        v += d
    x0, y0, w, h = RAFTER_R
    c.paint(x0 - 2, x0 + w + 2, y0 - 2, y0 + h + 2, mid=ID_BODY, shade=0.94, ao=1.0)
    v = 0.0
    for d in (RAFTER_D, RAFTER_W, RAFTER_D):
        c.bevel(x0 - 2, x0 + w + 2, y0 + m(v), y0 + m(v + d), ARRIS_H, 0.6, axes="y")
        v += d
    # the rafter's sides darken toward the boards they meet
    sy, sx, Y, X = c.field(x0 - 2, x0 + w + 2, y0 - 2, y0 + h + 2)
    t = np.minimum(Y - y0, y0 + m(2 * RAFTER_D + RAFTER_W) - Y) / m(RAFTER_D)
    c.ao[sy, sx] = np.minimum(c.ao[sy, sx], 0.75 + 0.25 * np.clip(t * 1.2, 0, 1))
    x0, y0, w, h = CAP_R
    c.paint(x0 - 2, x0 + w + 2, y0 - 2, y0 + h + 2, mid=ID_TRIM, shade=1.0, ao=1.0)
    v = 0.0
    for d in (CAP_T, CAP_W, CAP_T):
        c.bevel(x0 - 2, x0 + w + 2, y0 + m(v), y0 + m(v + d), ARRIS_H, 0.5, axes="y")
        v += d


def paint_stack(c):
    """The stack's brick, top-anchored so the course under the crown is
    whole; a cast crown band, soot down from the top, and the sheet
    flashing where the felt meets each face."""
    x0, y0, w, h = STACK_R
    top = y0 + m(STACK_TOP - SLAB_TOP)
    crown = top - m(0.05)
    brickwork.paint(c, x0 - 2, x0 + w + 2, y0 - 2, crown,
                    (ID_BRICK, ID_BRICK2, ID_MORTAR), tone_courses=26, seed=23,
                    y_ref=crown, arris=0.003)
    c.paint(x0 - 2, x0 + w + 2, crown, top + 2, mid=ID_CONC, shade=0.95, ao=1.0,
            height=0.008)
    c.paint(x0 - 2, x0 + w + 2, crown - 0.6, crown, mid=ID_CONC, shade=0.7, ao=0.7)
    sy, sx, Y, X = c.field(x0 - 2, x0 + w + 2, y0 - 2, top + 2)
    c.shade[sy, sx] *= 1.0 - 0.30 * atlas.smoothstep(top - m(0.6), top, Y)
    # flashing: 0.10 m of sheet over the felt line on each face
    zf, zb = stack_roof_line()
    s = (X - x0) / PPM

    def roof_z(s):
        f = np.full(s.shape, zf, np.float32)
        on_px = (s >= STACK_U[1]) & (s < STACK_U[2])
        f = np.where(on_px, zf + (zb - zf) * (s - STACK_U[1]) / _SD, f)
        on_back = (s >= STACK_U[2]) & (s < STACK_U[3])
        f = np.where(on_back, zb, f)
        on_mx = s >= STACK_U[3]
        f = np.where(on_mx, zb + (zf - zb) * (s - STACK_U[3]) / _SD, f)
        return f
    zl = roof_z(s)
    z = (Y - y0) / PPM + SLAB_TOP
    band = (z >= zl - 0.02) & (z < zl + 0.10)
    c.mid[sy, sx][band] = ID_FLASH
    c.shade[sy, sx][band] = 1.0
    c.height[sy, sx][band] = 0.006
    edge = (z >= zl + 0.10) & (z < zl + 0.10 + 0.6 / PPM)
    c.ao[sy, sx][edge] = 0.75
    # the stack's foot inside the shelter, smoke-stained above the fire
    c.shade[sy, sx] *= np.where(z < 1.6, 1.0 - 0.18 * atlas.smoothstep(1.6, 0.9, z), 1.0)


def paint_hearth(c):
    """The hearth's three faces, ten courses of brick under the slab's
    edge; on the front the fire opening as LOD1 and LOD2 show it flat (LOD0
    cuts it), a steel lintel over it, soot above, an ash door below."""
    x0, y0, w, h = HEARTH_R
    brickwork.paint(c, x0 - 2, x0 + w + 2, y0 - 2, y0 + m(HEARTH_TOP),
                    (ID_BRICK, ID_BRICK2, ID_MORTAR), tone_courses=10, seed=29,
                    y_ref=y0, arris=0.003)
    c.paint(x0 - 2, x0 + w + 2, y0 + m(HEARTH_TOP), y0 + h + 2, mid=ID_CONC,
            shade=0.92, ao=1.0, height=0.0)
    c.paint(x0 - 2, x0 + w + 2, y0 + m(HEARTH_TOP), y0 + m(HEARTH_TOP) + 0.7,
            mid=ID_CONC, shade=0.6, ao=0.6)
    cx = x0 + m(HEARTH_U[1] + HEARTH_X)
    fx0, fx1 = cx - m(FIRE_X), cx + m(FIRE_X)
    fz0, fz1 = y0 + m(FIRE_Z[0]), y0 + m(FIRE_Z[1])
    # the opening, flat: a dark recess, the grate's bars at its foot
    c.paint(fx0, fx1, fz0, fz1, mid=ID_SOOT, shade=0.85, ao=0.35, height=-0.01)
    sy, sx, Y, X = c.field(fx0, fx1, fz0, fz0 + m(0.06))
    bars = ((X - fx0) % m(0.045)) < 1.2
    c.mid[sy, sx][bars] = ID_IRON
    c.shade[sy, sx][bars] = 1.2
    # the recess's ceiling in its own shadow
    sy, sx, Y, X = c.field(fx0, fx1, fz0, fz1)
    c.shade[sy, sx] *= np.where(Y > fz1 - m(0.08), 0.8, 1.0)
    # a steel flat lintel over it, bearing 0.05 m each side
    c.paint(fx0 - m(0.05), fx1 + m(0.05), fz1, fz1 + m(0.025), mid=ID_IRON, shade=1.0,
            ao=1.0, height=0.004)
    # soot over the opening, up the face to the slab
    sy, sx, Y, X = c.field(fx0 - m(0.12), fx1 + m(0.12), fz1, y0 + m(HEARTH_TOP))
    u = np.abs(X - cx) / m(FIRE_X + 0.08)
    c.shade[sy, sx] *= 1.0 - 0.50 * np.clip(1.0 - u ** 2, 0, 1) * \
        np.exp(-(Y - fz1) / m(0.06))
    # the ash door, cast iron in a frame, its handle
    ax0, ax1 = cx - m(0.13), cx + m(0.13)
    az0, az1 = y0 + m(2 * COURSE), y0 + m(4 * COURSE)
    c.paint(ax0, ax1, az0, az1, mid=ID_IRON, shade=1.0, ao=1.0, height=0.008)
    c.bevel(ax0, ax1, az0, az1, 0.008, 0.8)
    c.paint(ax0 + 2, ax1 - 2, az0 + 2, az1 - 2, mid=ID_IRON, shade=0.85, height=0.005)
    c.paint(cx - 1.5, cx + 1.5, (az0 + az1) / 2 - 0.6, (az0 + az1) / 2 + 0.6,
            mid=ID_IRON, shade=1.25, height=0.015)


def paint_grate(c):
    """The fire recess's floor: grate bars front to back over ash."""
    x0, y0, w, h = GRATE_R
    c.paint(x0 - 2, x0 + w + 2, y0 - 2, y0 + h + 2, mid=ID_ASH, shade=0.9, ao=0.55,
            height=-0.01)
    sy, sx, Y, X = c.field(x0 - 2, x0 + w + 2, y0 - 2, y0 + h + 2)
    c.shade[sy, sx] *= 1.0 + 0.12 * atlas.noise(c, 111, 0.8)[sy, sx]
    bars = ((X - x0) % m(0.045)) < 1.2
    c.mid[sy, sx][bars] = ID_IRON
    c.shade[sy, sx][bars] = 1.0
    c.height[sy, sx][bars] = 0.0
    # darker toward the back (V runs in from the opening), deepest there
    c.ao[sy, sx] *= 1.0 - 0.4 * np.clip((Y - y0) / h, 0, 1)


def paint_slab(c):
    """The worktop's top: cast concrete, a sooty patch before the stack."""
    x0, y0, w, h = SLAB_R
    c.paint(x0 - 2, x0 + w + 2, y0 - 2, y0 + h + 2, mid=ID_CONC, shade=1.0, ao=1.0,
            height=0.0)
    sy, sx, Y, X = c.field(x0 - 2, x0 + w + 2, y0 - 2, y0 + h + 2)
    c.shade[sy, sx] *= 1.0 + 0.05 * atlas.noise(c, 121, 3.0)[sy, sx]
    c.height[sy, sx] += 0.0005 * atlas.noise(c, 122, 0.7)[sy, sx]
    # where the pans stand and the ash falls: darker toward the stack
    sxc, syc = slab_uv(0.0, STACK_Y[0])
    d = np.hypot((X - sxc) / m(0.45), (Y - syc) / m(0.22))
    c.shade[sy, sx] *= 1.0 - 0.28 * np.exp(-d ** 2)


def paint_bench(c):
    """The seat: three boards along it on top, each its own tone, the gaps
    dark; the front edge, the underside and the back edge plain."""
    x0, y0, w, h = BENCH_R
    c.paint(x0 - 2, x0 + w + 2, y0 - 2, y0 + h + 2, mid=ID_WOOD, shade=1.0, ao=1.0,
            height=0.0)
    sy, sx, Y, X = c.field(x0 - 2, x0 + w + 2, y0 - 2, y0 + h + 2)
    depth = BENCH_X[1] - BENCH_X[0]
    t = (Y - y0) / PPM
    top = t < depth
    k = np.floor(t / (depth / 3.0)).astype(np.int64)
    r = (t / (depth / 3.0)) - k
    tone = 0.92 + 0.14 * atlas.hash_unit(k, 131)
    grain = atlas.noise(c, 132, 14.0, 0.5)[sy, sx]
    c.shade[sy, sx] = np.where(top, tone, 0.9) * (1.0 + 0.05 * grain)
    gap = top & ((r < 0.05) | (r > 0.95)) & (t > 0.01) & (t < depth - 0.01)
    c.height[sy, sx] = np.where(gap, -0.004, np.where(top, 0.0, 0.0))
    c.ao[sy, sx] = np.where(gap, 0.6, 1.0)
    c.shade[sy, sx] = np.where(gap, 0.6, c.shade[sy, sx])
    # the arrises round the section
    for a, b in ((0.0, depth), (depth, depth + SEAT_T), (depth + SEAT_T, 2 * depth + SEAT_T),
                 (2 * depth + SEAT_T, 2 * depth + 2 * SEAT_T)):
        sy2, sx2, Y2, X2 = c.field(x0 - 2, x0 + w + 2, y0 + m(a), y0 + m(b))
        dd = np.minimum(Y2 - (y0 + m(a)), (y0 + m(b)) - Y2)
        c.height[sy2, sx2] += ARRIS_H * (np.clip(dd / 0.6, 0, 1) - 1.0)


def paint_bench_front(c):
    """LOD2's bench is one box: its front face shows the seat's edge over
    the shadow under the seat, the three legs standing in it."""
    x0, y0, w, h = BENCH_FRONT_R
    z1 = SEAT_TOP - SEAT_T
    c.paint(x0 - 2, x0 + w + 2, y0 - 2, y0 + m(z1), mid=ID_BODY, shade=0.32, ao=0.5,
            height=0.0)
    c.paint(x0 - 2, x0 + w + 2, y0 + m(z1), y0 + h + 2, mid=ID_WOOD, shade=0.92,
            ao=1.0, height=0.0)
    c.bevel(x0 - 2, x0 + w + 2, y0 + m(z1), y0 + m(SEAT_TOP), ARRIS_H, 0.6, axes="y")
    for yc in LEG_Y:
        u = x0 + m(yc - BENCH_Y[0])
        c.paint(u - m(LEG) / 2.0, u + m(LEG) / 2.0, y0 - 2, y0 + m(z1), mid=ID_WOOD,
                shade=0.8, ao=0.9, height=0.0)


def paint_patches(c):
    spec = {"trim": (ID_TRIM, 0.95, 0.9), "body": (ID_BODY, 0.9, 0.85),
            "soot": (ID_SOOT, 0.8, 0.35), "crown": (ID_CONC, 0.95, 1.0),
            "conc": (ID_CONC, 0.88, 0.9), "wood": (ID_WOOD, 0.8, 0.85),
            "felt": (ID_FELT, 0.9, 1.0), "iron": (ID_IRON, 1.0, 0.8)}
    atlas.paint_patches(c, PATCHES, spec)
    # the flue's soot lining and floor: blank darkened, as the house's
    x, y, w, h = PATCHES["soot"]
    c.paint(x - 2, x + w + 2, y - 2, y + h + 2, mid=ID_SOOT, shade=0.8, ao=0.35)


def weather(c):
    """Where the weather goes; scripts/weathering.py says what it is.

    The felt dirties toward the low back eave and chalks toward the high
    front; runs down the slope below the stack. The boarding and the posts
    take splash at the foot (their V is height from the ground), dust under
    the roof at the top, and the punamulta chalks. The hearth and stack are
    sheltered: light dirt at the foot, a little salt bloom low on the stack
    where it stands in the weather above the roof. The fascia's felt edge
    leaves faint runs down the board."""
    w = weathering.Weather(c, clean=(), steel=(ID_FELT, ID_FLASH, ID_IRON))
    w.grime(0.03)
    w.fade((ID_BODY, ID_TRIM, ID_WOOD), amount=0.08, base=0.03)
    x0, y0, rw, rh = ROOF_R
    w.roof(x0 - 2, x0 + rw + 2, y0, rh, SLOPE_LEN, (ID_FELT,))
    # runs down the slope from the stack's collar toward the low eave
    u0, _ = roof_uv(-STACK_X - 0.08, STACK_Y[1])
    u1, v0 = roof_uv(STACK_X + 0.08, STACK_Y[1] + 0.07)
    w.add("D", u0, u1, y0, v0, lambda Y, X, nz: 0.18 * atlas.smoothstep(
        0.2, 1.4, nz("long")) * np.clip((Y - y0) / max(v0 - y0, 1.0), 0, 1) ** 0.5,
        (ID_FELT,))
    # boarding: splash at the foot, dust under the roof
    bx0, by0, bw, bh = BOARD_R
    w.splash(bx0 - 2, bx0 + bw + 2, by0, by0 + m(0.6), (ID_BODY,), amount=0.20,
             fall=0.12, specks=0.15, speck_fall=0.20)
    w.shelter(bx0 - 2, bx0 + bw + 2, by0 + m(1.4), by0 + bh, (ID_BODY,), amount=0.06,
              top=by0 + bh + 2)
    w.wash((ID_BODY,), amount=0.012)
    px0, py0, pw, ph = POST_R
    w.splash(px0 - 2, px0 + pw + 2, py0, py0 + m(0.6), (ID_TRIM,), amount=0.22,
             fall=0.10, specks=0.15, speck_fall=0.18)
    # hearth: dust and ash at the foot, kicked up by feet
    hx0, hy0, hw, hh = HEARTH_R
    w.splash(hx0 - 2, hx0 + hw + 2, hy0, hy0 + m(0.4), (ID_BRICK, ID_BRICK2, ID_MORTAR),
             amount=0.16, fall=0.10, specks=0.08, speck_fall=0.15)
    # stack: bloom low where the weather reaches it above the roof, runs
    # under the crown
    sx0, sy0, sw, sh = STACK_R
    top = sy0 + m(STACK_TOP - SLAB_TOP)
    brick = (ID_BRICK, ID_BRICK2, ID_MORTAR)
    w.runs(sx0 - 2, sx0 + sw + 2, top - m(0.7), top - m(0.05), brick, 0.18, fall=m(0.4))
    zf, _ = stack_roof_line()
    lo = sy0 + m(zf - SLAB_TOP)
    w.bloom(sx0 - 2, sx0 + sw + 2, lo, lo + m(0.4), brick, amount=0.14, fade=m(0.3))
    # the fascia: faint runs from the drip edge
    fx0, fy0, fw, fh = FASCIA_R
    w.runs(fx0 - 2, fx0 + fw + 2, fy0 - 2, fy0 + m(FASCIA_H - 0.025), (ID_TRIM,), 0.10,
           fall=m(0.12), noise="short")
    # bench: worn where people sit, dirt under it
    bx0, by0, bw, bh = BENCH_R
    w.add("F", bx0 - 2, bx0 + bw + 2, by0 - 2, by0 + m(BENCH_X[1] - BENCH_X[0]),
          lambda Y, X, nz: 0.06 + 0.06 * nz("blotch"), (ID_WOOD,))
    return w


def paint(ss=atlas.SS):
    problems = check_layout()
    if problems:
        raise ValueError("atlas layout: " + "; ".join(problems))
    c = atlas.Canvas(ATLAS, ss, PPM)
    paint_roof(c)
    paint_soffit(c)
    paint_posts(c)
    paint_boarding(c)
    paint_strips(c)
    paint_stack(c)
    paint_hearth(c)
    paint_grate(c)
    paint_slab(c)
    paint_bench(c)
    paint_bench_front(c)
    paint_patches(c)
    weather(c)
    c.pad()
    return c


def lut(variant):
    t = np.zeros((256, 3), np.float32)
    for i, col in FIXED.items():
        t[i] = col
    for i, col in VARIANTS[variant].items():
        t[i] = col
    return t


def export(out_dir, ss=atlas.SS):
    """Albedo per variant, one ORM and one normal map; no emission (no
    glazing, no lamp)."""
    c = paint(ss)
    cav = atlas.cavity(c, radius_px=1.0, depth_m=0.004)
    c.weather.dust(cav, (ID_BODY, ID_TRIM, ID_WOOD, ID_MORTAR), amount=0.12)
    rough = 0.03 * atlas.noise(c, 13, 6.0)
    maps = {"orm": atlas.orm(c, SURFACE, rough, 0.4 * cav),
            "normal": atlas.normal_map(c)}
    for v in VARIANTS:
        maps["albedo_" + v] = atlas.albedo(c, lut(v), grime=0.15 * cav)
    os.makedirs(out_dir, exist_ok=True)
    return [atlas.save(arr, os.path.join(out_dir, "%s_%s.png" % (ASSET, key)))
            for key, arr in maps.items()]


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "export":
        for p in export(os.path.join(HERE, "export")):
            print(p)
    else:
        print(__doc__)
