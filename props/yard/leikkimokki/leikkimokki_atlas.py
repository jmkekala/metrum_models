# SPDX-License-Identifier: GPL-3.0-or-later

"""leikkimokki: the playhouse's dimensions, atlas layout and textures.

The numbers build.py builds from and the pixels the atlas paints them into
live here together, so a change to one is made beside the other. Importing
needs numpy alone (Blender's Python reads the layout); painting needs scipy
and Pillow, imported where used. Write the textures, from the repository
root, before the Blender build reads them:

    python3 props/yard/leikkimokki/leikkimokki_atlas.py export

Build frame: metres, Z up, the veranda and the door toward -Y, the origin on
the ground at the centre of the floor's plan (1.8 x 2.6 m); the exported
pivot is the plan bounds' centre, 0.05 m behind it (build.py). Blender
(x, y, z) is glTF (x, z, -y).

The playhouse: a 1.8 x 1.8 m cabin with walls 1.30 m above its floor, the
floor 0.25 m up on concrete blocks, a 42 degree gable roof in black felt
carried 0.8 m forward over an open veranda on two posts, board-clad railing
panels either side of the veranda's opening and one step up to it. A
child-scale door in the front gable, one four-pane window in each side wall.
Vertical board-and-batten cladding, white corner boards, casings, barge
boards, posts and the side plates they carry; the front gable open under
the barge boards, nothing across it in front of the door.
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
import glazing  # noqa: E402
import weathering  # noqa: E402

ASSET = "leikkimokki"
ATLAS = 512
PPM = 64.0

# ================================================================ geometry
HW = 0.90                      # half the floor's and the cabin's width (x)
Y_FRONT = -1.30                # the veranda's front edge
Y_CAB = -0.50                  # the cabin's front (door) gable wall
Y_BACK = 1.30                  # the cabin's back gable wall
Z_BASE = 0.13                  # the floor frame's underside, on the blocks
Z_FLOOR = 0.25                 # the floor's and the veranda deck's top
Z_EAVE = Z_FLOOR + 1.30        # wall top, where the roof's underside meets it
PITCH = math.radians(42.0)
TAN, COS = math.tan(PITCH), math.cos(PITCH)
EAVE = 0.15                    # eave overhang past the side walls
RAKE = 0.15                    # rake overhang past the gables
RX = HW + EAVE                 # roof's half width, 1.05
RY0, RY1 = Y_FRONT - RAKE, Y_BACK + RAKE
ROOF_T = 0.085                 # roof (boards, felt) thickness, square to the slope
ROOF_VT = ROOF_T / COS         # ... measured plumb
BURY = 0.02                    # the side plates run this far up into the roof


def z_under(xa):
    """The roof's underside at |x| = xa."""
    return Z_EAVE + (HW - xa) * TAN


def z_top(xa):
    return z_under(xa) + ROOF_VT


Z_RIDGE = z_top(0.0)
Z_EAVE_LOW = z_under(RX)       # the eave's lower edge
Z_APEX = z_under(0.0)          # the gables' apex, on the roof's underside

# openings, centred: door in the front gable, a window in each side wall
DOOR_W, DOOR_H = 0.65, 1.45
DOOR_Z0 = Z_FLOOR
DOOR_DEPTH = 0.05
WIN_W, WIN_H = 0.55, 0.60
WIN_Z0 = Z_FLOOR + 0.45        # sill 0.45 m over the floor, head 1.05,
                               # its casing clear of the fascia under the eave
WIN_Y = (Y_CAB + Y_BACK) / 2.0 # the side walls' middle
WIN_DEPTH = 0.06

# veranda
POST = 0.09                    # square posts at the front corners
POST_X0 = HW - POST            # 0.81: posts x 0.81 .. 0.90
POST_Y1 = Y_FRONT + POST       # posts y -1.30 .. -1.21
# the veranda's side plates: one along each side, on the post and into the
# cabin's front wall, carrying the eave as the side walls' tops do; its top
# runs BURY over the eave line, up into the roof's underside over the
# plate's outer edge, so a 0.10 m board shows under the eave. Nothing
# crosses the veranda's front: the gable is open under the barge boards.
PLATE_Z0, PLATE_Z1 = Z_EAVE - 0.08, Z_EAVE + BURY
RAIL_T = POST                  # railing panels: a stud frame clad both sides
RAIL_Z1 = Z_FLOOR + 0.60       # railing top, 0.60 m over the deck
OPEN_X = 0.30                  # the front opening, x -0.30 .. 0.30
DECK_X = HW - RAIL_T           # the deck: between the railings, and to the
DECK_Y0 = Y_FRONT              # front in the opening
STEP_X = 0.35                  # one step: x -0.35 .. 0.35, 0.25 deep
STEP_Y0 = Y_FRONT - 0.25
STEP_Y1 = Y_FRONT - 0.01         # a hair clear of the deck's front, so it touches nothing
STEP_Z = 0.125
BLOCK = 0.11                   # foundation blocks, 0.22 m square, 0.14 high
BLOCK_Z = Z_BASE + 0.01
# three rows: under the veranda's front, under the cabin's front wall and
# under its back wall, the cabin's two rows symmetric about its middle so
# both side walls can share one region
BLOCKS = [(sx * 0.75, y) for y in (-1.15, -0.35, 1.15) for sx in (-1.0, 1.0)]

BATTEN_PITCH = 0.125           # board-and-batten: a batten every 0.125 m
BATTEN_W = 0.045
BATTEN_H = 0.016
CORNER_W = 0.095               # corner boards
CASING_W = 0.07                # casings round the door and the windows
CASING_H = 0.020
SILL_W = 0.06                  # window sill board, below the casing
TRIM_H = 0.012                 # sash bars and frames, proud of the glass

# ================================================================== atlas
# V up, in pixels, 64 texels/m on every face. Each wall has its own region
# (U along the wall, V height from the ground): the corner boards, casings
# and the openings' artwork are painted in place, the window or door in the
# hole the wall face leaves, which the recess's closing face samples at
# LOD0-1 and the flat wall at LOD2. Both side walls share one region. Below
# Z_BASE each wall carries the dark gap under the floor and the foundation
# blocks standing in it, painted: LOD0 models them and never samples those
# rows; LOD1-2 take their walls to the ground. The railing panels sample
# one band, V height from the ground, each face at its own run of U
# (BAND_U) so the posts' white feet and the blocks are painted in place.
GABLE_H = Z_APEX * PPM
SIDE_H = Z_EAVE * PPM
WALL_W = 2 * HW * PPM
SLOPE_LEN = RX / COS                          # eave to ridge, along the slope
FRONT_R = (4.0, 4.0, WALL_W, GABLE_H)
BACK_R = (125.0, 4.0, WALL_W, GABLE_H)
SIDE_R = (246.0, 4.0, WALL_W, SIDE_H)
DECK_R = (367.0, 4.0, 2 * DECK_X * PPM, (Y_CAB - DECK_Y0) * PPM)
ROOF_R = (4.0, 162.0, (RY1 - RY0) * PPM, SLOPE_LEN * PPM)
SOFFIT_R = (4.0, 258.0, (RY1 - RY0) * PPM, SLOPE_LEN * PPM)
RAKE_R = (196.0, 162.0, 2 * RX * PPM, (Z_RIDGE - Z_EAVE_LOW) * PPM)
FASCIA_R = (196.0, 236.0, (RY1 - RY0) * PPM, ROOF_VT * PPM)
# each side frame, the post on the railing's corner and the plate over it
# to the cabin, is one prism along X: its outer and inner faces sample
# FRAME_R (U along y from the veranda's front, V height from the railings'
# top), its front and back ends the posts' columns 0 and 2, the plate's
# underside and top PLATE_R's rows
POST_H = (PLATE_Z1 - RAIL_Z1) * PPM
POST_R = (367.0, 60.0, 4 * POST * PPM, POST_H)
FRAME_R = (4.0, 418.0, (Y_CAB - Y_FRONT) * PPM, POST_H)
PLATE_FACES = (("bottom", POST), ("top", POST))
PLATE_R = (64.0, 418.0, (Y_CAB - Y_FRONT) * PPM, sum(h for _, h in PLATE_FACES) * PPM)
STEP_R = (396.0, 94.0, 2 * STEP_X * PPM, (STEP_Z + (Y_FRONT - STEP_Y0)) * PPM)
BLOCK_R = (296.0, 110.0, 2 * BLOCK * PPM, BLOCK_Z * PPM)
BAND_Y = 356.0                                # railing band, wraps in U
BAND_H = RAIL_Z1 * PPM
# each railing face's U, metres along the band: offset + its coordinate
# (front: x, or -x seen from behind; sides: y or -y), so that LOD0's and
# LOD1's faces sample the same artwork and no two faces overlap
BAND_U = {"front_out": (1.0, 0, 1.0), "front_in": (2.9, 0, -1.0),
          "east_out": (5.2, 1, 1.0), "west_out": (4.3, 1, -1.0),
          "east_in": (5.2, 1, -1.0), "west_in": (7.9, 1, 1.0)}
PATCHES = {
    "under": (486.0, 4.0, 10.0, 10.0),        # undersides, buried faces
    "reveal": (486.0, 18.0, 10.0, 10.0),      # opening cheeks: white lining
    "sill": (486.0, 32.0, 10.0, 10.0),        # the door's threshold board
    "cap": (500.0, 4.0, 10.0, 10.0),          # railing tops and ends: trim
    "gap": (500.0, 18.0, 10.0, 10.0),         # LOD1-2's plinth: shadow
    "conc": (486.0, 46.0, 10.0, 10.0),        # block tops and bottoms
}

ID_WALL, ID_TRIM, ID_DOOR, ID_GLASS, ID_METAL = 0, 1, 2, 3, 4
ID_FELT, ID_WOOD, ID_DECK, ID_CONC, ID_UNDER = 5, 6, 7, 8, 9
ID_GAP, ID_VENT = 10, 11

# roughness, metallic
SURFACE = {ID_WALL: (0.88, 0.0), ID_TRIM: (0.62, 0.0), ID_DOOR: (0.60, 0.0),
           ID_GLASS: (glazing.ROUGHNESS, 0.0), ID_METAL: (0.50, 0.0),
           ID_FELT: (0.92, 0.0), ID_WOOD: (0.82, 0.0), ID_DECK: (0.86, 0.0),
           ID_CONC: (0.92, 0.0), ID_UNDER: (0.92, 0.0), ID_GAP: (0.95, 0.0),
           ID_VENT: (0.85, 0.0)}

# Punamulta red or yellow ochre with white trim, the rintamamiestalo
# houses' own red and yellow (scripts/rintamamiestalo.py), so one variant
# name dresses a house and its playhouse alike; the door as the house's.
VARIANTS = {
    "red": {ID_WALL: (124, 54, 44), ID_TRIM: (222, 219, 208), ID_DOOR: (72, 80, 68)},
    "yellow": {ID_WALL: (196, 164, 100), ID_TRIM: (224, 220, 208), ID_DOOR: (98, 72, 52)},
}
DEFAULT_VARIANT = "red"
FIXED = {ID_GLASS: glazing.BASE, ID_METAL: (40, 40, 41), ID_FELT: (48, 48, 50),
         ID_WOOD: (138, 122, 100), ID_DECK: (116, 104, 90), ID_CONC: (148, 146, 140),
         ID_UNDER: (58, 54, 50), ID_GAP: (54, 52, 50), ID_VENT: (40, 40, 40)}


def m(v):
    return v * PPM


# ------------------------------------------------------------- UV mappings
# Each takes a build-frame point (anything indexable as x, y, z) and returns
# atlas pixels; build.py hands them to shell_build's Builder.
def wall_s(face, co):
    """Distance along a wall from its left end seen from outside (the
    shell_build.Frame's s for walls walked counter-clockwise)."""
    x, y = co[0], co[1]
    return {"front": x + HW, "east": y - Y_CAB, "back": HW - x, "west": Y_BACK - y}[face]


def wall_uv(face):
    rect = SIDE_R if face in ("east", "west") else (FRONT_R if face == "front" else BACK_R)
    return lambda co: (rect[0] + m(wall_s(face, co)), rect[1] + m(co[2]))


def roof_uv(rect):
    """A roof slope, top or underside: U along the ridge from the front
    rake, V up the slope from the eave."""
    return lambda co: (rect[0] + m(co[1] - RY0), rect[1] + m((RX - abs(co[0])) / COS))


def fascia_uv(co):
    return FASCIA_R[0] + m(co[1] - RY0), FASCIA_R[1] + m(co[2] - Z_EAVE_LOW)


def rake_uv(front):
    """The barge boards: the roof's gable ends, seen from outside."""
    return lambda co: (RAKE_R[0] + m(co[0] + RX if front else RX - co[0]),
                       RAKE_R[1] + m(co[2] - Z_EAVE_LOW))


def deck_uv(co):
    return DECK_R[0] + m(co[0] + DECK_X), DECK_R[1] + m(co[1] - DECK_Y0)


def band_u(face, co):
    off, axis, sign = BAND_U[face]
    return off + sign * co[axis]


def band_uv(face):
    """A railing face (BAND_U's *face*): U along it, V height from the
    ground."""
    return lambda co: (m(band_u(face, co)), BAND_Y + m(co[2]))


def post_uv(k, along):
    """Post face k (0 front, 1 outer, 2 back, 3 inner) round the post."""
    return lambda co: (POST_R[0] + m(k * POST + along(co)), POST_R[1] + m(co[2] - RAIL_Z1))


def frame_uv(co):
    """A side frame's outer or inner face: U along y from the veranda's
    front, V height from the railings' top; all four faces sample one
    picture, the post at the front end."""
    return FRAME_R[0] + m(co[1] - Y_FRONT), FRAME_R[1] + m(co[2] - RAIL_Z1)


def plate_rows(face):
    v = PLATE_R[1]
    for name, h in PLATE_FACES:
        if name == face:
            return v, v + m(h)
        v += m(h)
    raise KeyError(face)


def plate_uv(face, across):
    """Plate face *face* ("bottom" or "top"): U along y from the veranda's
    front, V *across* metres into its row."""
    v0, _ = plate_rows(face)
    return lambda co: (PLATE_R[0] + m(co[1] - Y_FRONT), v0 + m(across(co)))


def step_uv(face):
    x0, y0 = STEP_R[0], STEP_R[1]
    if face == "front":
        return lambda co: (x0 + m(co[0] + STEP_X), y0 + m(co[2]))
    return lambda co: (x0 + m(co[0] + STEP_X), y0 + m(STEP_Z) + m(co[1] - STEP_Y0))


def block_uv(along):
    return lambda co: (BLOCK_R[0] + m(along(co)), BLOCK_R[1] + m(co[2]))


# ================================================================ painting
def _rect(c, rect, **kw):
    x, y, w, h = rect
    c.paint(x, x + w, y, y + h, **kw)


def cladding(c, x0, x1, y0, y1, phase, seed):
    """Vertical board-and-batten over a rect: boards toned one by one, a
    batten centred on every U = phase + k * pitch, grain along V."""
    pitch = m(BATTEN_PITCH)
    sy, sx, Y, X = c.field(x0, x1, y0, y1)
    if Y.size == 0:
        return
    c.mid[sy, sx] = ID_WALL
    c.ao[sy, sx] = 1.0
    d = np.abs(np.mod(X - phase + pitch / 2.0, pitch) - pitch / 2.0)
    half = m(BATTEN_W) / 2.0
    bat = np.clip((half - d) / 0.45, 0.0, 1.0)
    c.height[sy, sx] = BATTEN_H * bat
    board = np.floor((X - phase) / pitch + 0.5).astype(np.int64)
    tone = 0.955 + 0.09 * atlas.hash_unit(board, seed)
    grain = atlas.noise(c, seed, 0.5, 12.0)[sy, sx]
    c.shade[sy, sx] = (tone * (1.0 + 0.035 * grain)).astype(np.float32)
    # the shadowed gap either side of a batten
    c.ao[sy, sx] = np.where((d > half - 0.2) & (d < half + 0.5), 0.86, 1.0)


def trim_board(c, x0, x1, y0, y1, h=CASING_H, w=0.6, mid=ID_TRIM, axes="xy"):
    c.paint(x0, x1, y0, y1, mid=mid, shade=1.0, ao=1.0)
    c.bevel(x0, x1, y0, y1, h, w, axes=axes)


def casing(c, ox0, ox1, oy0, oy1, bottom=True):
    """Casing boards round an opening (pixels): sides and head, and a sill
    board below when *bottom*."""
    cw = m(CASING_W)
    trim_board(c, ox0 - cw, ox0, oy0, oy1 + cw)
    trim_board(c, ox1, ox1 + cw, oy0, oy1 + cw)
    trim_board(c, ox0 - cw, ox1 + cw, oy1, oy1 + cw)
    if bottom:
        sw = m(SILL_W)
        trim_board(c, ox0 - cw - 2.0, ox1 + cw + 2.0, oy0 - sw, oy0, h=CASING_H + 0.012)


def window_art(c, ox0, ox1, oy0, oy1):
    """A four-pane window filling its hole: frame, sash bars, glass."""
    c.paint(ox0, ox1, oy0, oy1, mid=ID_TRIM, shade=1.0, ao=0.9, height=TRIM_H)
    f = m(0.04)
    gx0, gx1, gy0, gy1 = ox0 + f, ox1 - f, oy0 + f, oy1 - f
    c.paint(gx0, gx1, gy0, gy1, mid=ID_GLASS, shade=1.0, ao=1.0, height=0.0)
    bar = m(0.03)
    cx, cy = (gx0 + gx1) / 2.0, (gy0 + gy1) / 2.0
    for a0, a1, b0, b1 in ((cx - bar / 2, cx + bar / 2, gy0, gy1),
                           (gx0, gx1, cy - bar / 2, cy + bar / 2)):
        c.paint(a0, a1, b0, b1, mid=ID_TRIM, shade=1.0, ao=1.0)
        c.bevel(a0, a1, b0, b1, TRIM_H, 0.4)
    # the frame's inner edge shades the glass a little
    sy, sx, Y, X = c.field(gx0, gx1, gy0, gy1)
    dd = np.minimum(np.minimum(X - gx0, gx1 - X), np.minimum(Y - gy0, gy1 - Y))
    c.ao[sy, sx] = np.minimum(c.ao[sy, sx], 0.8 + 0.2 * np.clip(dd / 1.5, 0, 1))


def door_art(c, ox0, ox1, oy0, oy1):
    """The board door filling its hole: V-grooved boards, a small upper
    light in a white frame, two strap hinges on the left and a knob."""
    c.paint(ox0, ox1, oy0, oy1, mid=ID_DOOR, shade=1.0, ao=1.0, height=0.0)
    sy, sx, Y, X = c.field(ox0, ox1, oy0, oy1)
    pitch = m(0.108)
    d = np.abs(np.mod(X - (ox0 + ox1) / 2.0 + pitch / 2.0, pitch) - pitch / 2.0)
    groove = np.clip((0.45 - d) / 0.3, 0.0, 1.0)
    c.height[sy, sx] -= 0.003 * groove
    board = np.floor((X - (ox0 + ox1) / 2.0) / pitch + 0.5).astype(np.int64)
    c.shade[sy, sx] = (0.96 + 0.08 * atlas.hash_unit(board, 7)).astype(np.float32)
    c.shade[sy, sx] *= 1.0 + 0.03 * atlas.noise(c, 71, 0.5, 10.0)[sy, sx]
    c.ao[sy, sx] = np.minimum(1.0, 0.85 + 0.15 * np.clip(
        np.minimum(X - ox0, ox1 - X) / 1.5, 0, 1))
    # upper light
    cx = (ox0 + ox1) / 2.0
    lw, lh, ltop = m(0.30), m(0.22), oy1 - m(0.13)
    fr = m(0.03)
    lx0, lx1, ly0, ly1 = cx - lw / 2, cx + lw / 2, ltop - lh, ltop
    trim_board(c, lx0 - fr, lx1 + fr, ly0 - fr, ly1 + fr, h=TRIM_H, w=0.4)
    c.paint(lx0, lx1, ly0, ly1, mid=ID_GLASS, shade=1.0, ao=0.92, height=0.0)
    # strap hinges from the hinge side (left, seen from outside)
    for z in (0.32, 1.06):
        hy = oy0 + m(z)
        c.stroke((ox0 + 0.6, hy), (ox0 + m(0.27), hy), m(0.028), mid=ID_METAL,
                 shade=1.0, height=0.004)
        c.disc(ox0 + m(0.24), hy, m(0.012), mid=ID_METAL, shade=1.0, height=0.005)
    # knob and its rose, child height
    hx, hy = ox1 - m(0.09), oy0 + m(0.78)
    c.disc(hx, hy, m(0.03), mid=ID_METAL, shade=1.0, height=0.006)
    c.disc(hx, hy, m(0.018), mid=ID_METAL, shade=1.15, height=0.02)
    return hx, hy


def vent_art(c, cx, cy):
    """A small louvred gable vent, centred on (cx, cy) pixels."""
    w, h, fr = m(0.14), m(0.17), m(0.025)
    trim_board(c, cx - w / 2 - fr, cx + w / 2 + fr, cy - h / 2 - fr, cy + h / 2 + fr)
    c.paint(cx - w / 2, cx + w / 2, cy - h / 2, cy + h / 2, mid=ID_VENT, shade=1.0,
            ao=0.7, height=0.0)
    n = 4
    for k in range(n):
        y = cy - h / 2 + (k + 0.5) * h / n
        c.paint(cx - w / 2, cx + w / 2, y, y + h / n * 0.45, mid=ID_TRIM, shade=0.85,
                ao=0.9)
        c.bevel(cx - w / 2, cx + w / 2, y, y + h / n * 0.45, 0.008, 0.3, axes="y")


def under_floor(c, x0, x1, y0, blocks):
    """The dark gap under the floor, from ground row *y0* up to Z_BASE, with
    the foundation blocks standing in it at pixel columns *blocks* (each a
    (u0, u1) pair): what LOD1-2's walls show where LOD0 models them."""
    c.paint(x0, x1, y0, y0 + m(Z_BASE), mid=ID_GAP, shade=1.0, ao=0.55, height=-0.01)
    for u0, u1 in blocks:
        c.paint(u0, u1, y0, y0 + m(BLOCK_Z - 0.01), mid=ID_CONC, shade=0.9, ao=0.7,
                height=0.0)
    # the floor frame's shadow deepens toward its underside
    sy, sx, Y, X = c.field(x0, x1, y0, y0 + m(Z_BASE))
    c.ao[sy, sx] *= 1.0 - 0.3 * np.clip((Y - y0) / m(Z_BASE), 0, 1)


def wall_region(c, rect, gable, seed, blocks=()):
    """One wall: cladding from the floor frame's underside, the corner
    boards at both ends (to the eave on a gable), and the gap and blocks
    below; *blocks* are the blocks' centres in metres along the wall."""
    x0, y0, w, h = rect
    zb = y0 + m(Z_BASE)
    cladding(c, x0, x0 + w, zb, y0 + h, x0 + m(HW), seed)
    cw = m(CORNER_W)
    top = y0 + m(Z_EAVE)
    trim_board(c, x0, x0 + cw, zb, top)
    trim_board(c, x0 + w - cw, x0 + w, zb, top)
    under_floor(c, x0, x0 + w, y0, [(x0 + m(s - BLOCK), x0 + m(s + BLOCK)) for s in blocks])


def hole(rect, s0, s1, z0, z1):
    x, y = rect[0], rect[1]
    return x + m(s0), x + m(s1), y + m(z0), y + m(z1)


def door_hole():
    return hole(FRONT_R, HW - DOOR_W / 2, HW + DOOR_W / 2, DOOR_Z0, DOOR_Z0 + DOOR_H)


def window_hole():
    s = WIN_Y - Y_CAB
    return hole(SIDE_R, s - WIN_W / 2, s + WIN_W / 2, WIN_Z0, WIN_Z0 + WIN_H)


def paint_walls(c):
    xs = sorted({abs(bx) for bx, _ in BLOCKS})
    ys = sorted({by for _, by in BLOCKS if by > Y_CAB})
    wall_region(c, FRONT_R, True, 11)
    wall_region(c, BACK_R, True, 12, [HW - x for x in xs] + [HW + x for x in xs])
    wall_region(c, SIDE_R, False, 13, [y - Y_CAB for y in ys])
    ox0, ox1, oy0, oy1 = door_hole()
    casing(c, ox0, ox1, oy0, oy1, bottom=False)
    handle = door_art(c, ox0, ox1, oy0, oy1)
    wx0, wx1, wy0, wy1 = window_hole()
    casing(c, wx0, wx1, wy0, wy1)
    window_art(c, wx0, wx1, wy0, wy1)
    for rect in (FRONT_R, BACK_R):
        vent_art(c, rect[0] + m(HW), rect[1] + m(2.03))
    return handle


def paint_roof(c):
    """Black felt on the slopes: rolls laid eave to ridge with lapped seams,
    a ridge strip, granules; the barge boards and fascias white under a
    lip of felt; the underside's boards, purlins and the front rafters."""
    x0, y0, w, h = ROOF_R
    sy, sx, Y, X = c.field(x0, x0 + w, y0, y0 + h)
    c.mid[sy, sx] = ID_FELT
    c.ao[sy, sx] = 1.0
    c.height[sy, sx] = 0.0
    gran = atlas.noise(c, 81, 0.35)[sy, sx]
    c.shade[sy, sx] = (1.0 + 0.06 * gran + 0.03 * atlas.noise(c, 82, 8.0)[sy, sx]
                       ).astype(np.float32)
    # each roll laps over the one before: a 2.5 mm step at its edge
    for ys in (-0.53, 0.39, 1.31):
        u = x0 + m(ys - RY0)
        lap = atlas.smoothstep(u - 0.4, u + 0.4, X)
        roll = (X > u - 0.4) & (X < u + m(0.92) - 0.4)
        c.height[sy, sx] += 0.0025 * lap * roll
        c.ao[sy, sx] = np.minimum(c.ao[sy, sx], np.where(np.abs(X - u + 0.6) < 0.5, 0.8, 1.0))
    # ridge strip, 0.15 m down each slope over the rolls
    v = y0 + h - m(0.15)
    c.height[sy, sx] += 0.0025 * atlas.smoothstep(v - 0.4, v + 0.4, Y)
    c.ao[sy, sx] = np.minimum(c.ao[sy, sx], np.where(np.abs(Y - v + 0.6) < 0.5, 0.8, 1.0))
    # nail heads along each seam and the ridge strip's edge
    for ys in (-0.53, 0.39, 1.31):
        u = x0 + m(ys - RY0) + 1.2
        for k in range(int(SLOPE_LEN / 0.12)):
            c.disc(u, y0 + m(0.06 + 0.12 * k), 0.45, height=0.004, shade=1.05)

    # underside: planed boards up the slope, two purlins and the ridge beam
    x0, y0, w, h = SOFFIT_R
    sy, sx, Y, X = c.field(x0, x0 + w, y0, y0 + h)
    c.mid[sy, sx] = ID_WOOD
    c.ao[sy, sx] = 1.0
    pitch = m(0.095)
    d = np.abs(np.mod(X - x0 + pitch / 2.0, pitch) - pitch / 2.0)
    c.height[sy, sx] = -0.002 * np.clip((0.5 - d) / 0.3, 0.0, 1.0)
    board = np.floor((X - x0) / pitch + 0.5).astype(np.int64)
    c.shade[sy, sx] = (0.95 + 0.1 * atlas.hash_unit(board, 83)).astype(np.float32)
    c.shade[sy, sx] *= 1.0 + 0.04 * atlas.noise(c, 84, 10.0, 0.5)[sy, sx]
    for xa, wd in ((POST_X0 + POST / 2, 0.095), (0.45, 0.095), (0.0, 0.09)):
        vc = y0 + m((RX - xa) / COS)
        hw = m(wd / COS) / 2.0
        trim_board(c, x0, x0 + w, vc - hw, vc + hw, h=0.02, w=0.5, mid=ID_WOOD, axes="y")
        c.mul(x0, x0 + w, vc - hw, vc + hw, 0.9)
        for e in (vc - hw, vc + hw):
            c.mul(x0, x0 + w, e - 1.0, e + 1.0, 1.0, ao=0.75)
    # rafter pairs over the front posts and the cabin's front wall
    for yr in (Y_FRONT + POST / 2, Y_CAB):
        u = x0 + m(yr - RY0)
        trim_board(c, u - m(0.0225), u + m(0.0225), y0, y0 + h, h=0.02, w=0.4,
                   mid=ID_WOOD, axes="x")
        c.mul(u - m(0.0225), u + m(0.0225), y0, y0 + h, 0.92)

    # barge boards: the roof's gable ends, a chevron
    x0, y0, w, h = RAKE_R
    poly = [(0.0, 0.0), (0.0, ROOF_VT), (RX, Z_RIDGE - Z_EAVE_LOW),
            (2 * RX, ROOF_VT), (2 * RX, 0.0), (RX, z_under(0.0) - Z_EAVE_LOW)]
    poly = [(x0 + m(a), y0 + m(b)) for a, b in poly]

    def inside(X, Y):
        return _poly_inside(X, Y, poly)
    c.shape(x0 - 1, x0 + w + 1, y0 - 1, y0 + h + 1, inside, mid=ID_TRIM, shade=1.0,
            ao=1.0, height=0.0)
    sy, sx, Y, X = c.field(x0 - 1, x0 + w + 1, y0 - 1, y0 + h + 1)
    ins = _poly_inside(X, Y, poly)
    dist = _poly_dist(X, Y, poly)
    c.height[sy, sx][ins] = (CASING_H * np.clip(dist / 0.6, 0, 1))[ins]
    # a lip of felt over the top edges
    top = [(x0, y0 + m(ROOF_VT)), (x0 + m(RX), y0 + m(Z_RIDGE - Z_EAVE_LOW)),
           (x0 + w, y0 + m(ROOF_VT))]
    for p, q in zip(top, top[1:]):
        c.stroke(p, q, m(0.022) * 2.0, mid=ID_FELT, shade=1.0, height=0.0,
                 clip=(x0 - 1, y0 - 1, w + 2, h + 2))
    c.shape(x0 - 1, x0 + w + 1, y0 - 1, y0 + h + 1, lambda X, Y: ~_poly_inside(X, Y, poly),
            mid=atlas.UNPAINTED)

    # fascias along the eaves
    x0, y0, w, h = FASCIA_R
    trim_board(c, x0, x0 + w, y0, y0 + h, h=CASING_H, w=0.5, axes="y")
    c.paint(x0, x0 + w, y0 + h - m(0.022), y0 + h, mid=ID_FELT, shade=1.0, height=0.0)


def _poly_inside(X, Y, poly):
    inside = np.zeros(X.shape, bool)
    n = len(poly)
    for i in range(n):
        (x1, y1), (x2, y2) = poly[i], poly[(i + 1) % n]
        cross = ((y1 > Y) != (y2 > Y))
        xi = x1 + (Y - y1) * (x2 - x1) / ((y2 - y1) if y2 != y1 else 1e-12)
        inside ^= cross & (X < xi)
    return inside


def _poly_dist(X, Y, poly):
    d = np.full(X.shape, np.inf, np.float32)
    n = len(poly)
    for i in range(n):
        (ax, ay), (bx, by) = poly[i], poly[(i + 1) % n]
        dx, dy = bx - ax, by - ay
        t = np.clip(((X - ax) * dx + (Y - ay) * dy) / max(dx * dx + dy * dy, 1e-12), 0, 1)
        d = np.minimum(d, np.hypot(X - (ax + t * dx), Y - (ay + t * dy)))
    return d


def deck_boards(c, x0, x1, y0, y1, width, gap, seed):
    """Boards along U, *width* m wide with *gap* m dark joints between."""
    sy, sx, Y, X = c.field(x0, x1, y0, y1)
    c.mid[sy, sx] = ID_DECK
    c.ao[sy, sx] = 1.0
    pitch = m(width + gap)
    t = np.mod(Y - y0, pitch)
    joint = t > m(width)
    board = np.floor((Y - y0) / pitch).astype(np.int64)
    c.shade[sy, sx] = (0.94 + 0.12 * atlas.hash_unit(board, seed)).astype(np.float32)
    c.shade[sy, sx] *= 1.0 + 0.05 * atlas.noise(c, seed, 14.0, 0.4)[sy, sx]
    edge = np.minimum(t, np.abs(m(width) - t))
    c.height[sy, sx] = np.where(joint, -0.01, 0.003 * np.clip(edge / 0.5, 0, 1))
    c.mid[sy, sx][joint] = ID_UNDER
    c.ao[sy, sx][joint] = 0.6


def paint_wood(c):
    """Deck, step, posts and plates, railing band, blocks and the patches."""
    x0, y0, w, h = DECK_R
    deck_boards(c, x0, x0 + w, y0, y0 + h, 0.095, 0.008, 91)
    x0, y0, w, h = STEP_R
    deck_boards(c, x0, x0 + w, y0 + m(STEP_Z), y0 + h, 0.12, 0.008, 92)
    trim_board(c, x0, x0 + w, y0, y0 + m(STEP_Z), h=0.003, w=0.5, mid=ID_DECK, axes="y")
    c.mul(x0, x0 + w, y0, y0 + m(STEP_Z), 0.95)
    # posts: four faces round, each its own bevelled board
    x0, y0, w, h = POST_R
    for k in range(4):
        trim_board(c, x0 + m(k * POST), x0 + m((k + 1) * POST), y0, y0 + h, h=0.006,
                   w=0.5, axes="x")
    c.shade[c.sl(x0, x0 + w, y0, y0 + h)] *= (
        1.0 + 0.025 * atlas.noise(c, 93, 0.5, 10.0)[c.sl(x0, x0 + w, y0, y0 + h)])
    # plates: underside and top, one board each
    x0, y0, w, h = PLATE_R
    for name, _ in PLATE_FACES:
        a, b = plate_rows(name)
        trim_board(c, x0, x0 + w, a, b, h=0.006, w=0.5, axes="y")
    # the side frames' faces: the plate's board along the top, the post's
    # under it at the front end; the rest of the rectangle is never sampled
    x0, y0, w, h = FRAME_R
    pz = y0 + m(PLATE_Z0 - RAIL_Z1)
    pw = m(POST)
    trim_board(c, x0, x0 + w, pz, y0 + h, h=0.006, w=0.5, axes="y")
    trim_board(c, x0, x0 + pw, y0, pz, h=0.006, w=0.5, axes="x")
    c.paint(x0 + pw, x0 + w, y0, pz, mid=ID_UNDER, shade=1.0, ao=0.6)
    paint_band(c)
    # foundation blocks
    x0, y0, w, h = BLOCK_R
    c.paint(x0 - 1, x0 + w + 1, y0 - 1, y0 + h + 1, mid=ID_CONC, shade=1.0, ao=1.0,
            height=0.0)
    sy, sx = c.sl(x0 - 1, x0 + w + 1, y0 - 1, y0 + h + 1)
    c.shade[sy, sx] *= 1.0 + 0.06 * atlas.noise(c, 94, 0.8)[sy, sx]
    c.height[sy, sx] += 0.0008 * atlas.noise(c, 95, 0.5)[sy, sx]
    spec = {"under": (ID_UNDER, 1.0, 0.8), "reveal": (ID_TRIM, 0.95, 0.85),
            "sill": (ID_DECK, 0.95, 0.9), "cap": (ID_TRIM, 1.0, 1.0),
            "gap": (ID_GAP, 1.0, 0.5),
            "conc": (ID_CONC, 1.0, 1.0)}
    atlas.paint_patches(c, PATCHES, spec)


def band_px(face, a, b):
    """Band columns (u0, u1) of the run from coordinate a to b on *face*."""
    u = sorted((band_u(face, (a, a, 0.0)), band_u(face, (b, b, 0.0))))
    return m(u[0]), m(u[1])


def paint_band(c):
    """The railing band: board-and-batten from the floor frame's underside,
    a white cap's edge along the top, the gap and blocks below; on the outer
    faces the posts' feet, white, at the corners; on the front, between the
    railings, the deck's edge board."""
    n = c.size
    zb = BAND_Y + m(Z_BASE)
    cladding(c, 0, n, zb, BAND_Y + BAND_H, 4.0, 14)
    cap = m(0.028)
    trim_board(c, 0, n, BAND_Y + BAND_H - cap, BAND_Y + BAND_H, h=BATTEN_H + 0.01,
               w=0.5, axes="y")
    bx = sorted({abs(x) for x, _ in BLOCKS})[0]
    by = min(y for _, y in BLOCKS)
    blocks = [band_px("front_out", s * bx - BLOCK, s * bx + BLOCK) for s in (-1, 1)]
    blocks += [band_px(f, by - BLOCK, by + BLOCK) for f in ("east_out", "west_out")]
    under_floor(c, 0, n, BAND_Y, blocks)
    feet = [band_px("front_out", s * POST_X0, s * HW) for s in (-1, 1)]
    feet += [band_px(f, Y_FRONT, POST_Y1) for f in ("east_out", "west_out")]
    for u0, u1 in feet:
        trim_board(c, u0, u1, zb, BAND_Y + BAND_H, h=0.006, w=0.5)
    u0, u1 = band_px("front_out", -OPEN_X, OPEN_X)
    trim_board(c, u0, u1, zb, BAND_Y + m(Z_FLOOR), h=0.004, w=0.5, mid=ID_WALL, axes="y")


# ================================================================ weather
def weather(c, handle):
    """Where the weather goes; scripts/weathering.py says what it is. A
    painted yard building a few summers old: paint chalking on the sunny
    faces, soil splashed up the walls' feet and the railings, dust under
    the eaves and the veranda roof, runs under the window sills, the felt
    dirtier toward the eave, a worn path across the deck to the door."""
    w = weathering.Weather(c, clean=(ID_GLASS,), steel=(ID_FELT, ID_METAL))
    w.grime(0.03)
    w.fade((ID_WALL, ID_TRIM, ID_DOOR), amount=0.08, base=0.02)
    painted = (ID_WALL, ID_TRIM)
    for rect, weathered in ((FRONT_R, 0.6), (BACK_R, 1.0), (SIDE_R, 1.0)):
        x0, y0, w_, h = rect
        w.splash(x0, x0 + w_, y0 + m(Z_BASE), y0 + m(0.8), painted,
                 amount=0.22 * weathered, fall=0.16, specks=0.18 * weathered)
    # dust under the eaves on the side walls, and over the sheltered front
    x0, y0, w_, h = SIDE_R
    w.shelter(x0, x0 + w_, y0 + h - m(0.30), y0 + h - m(0.05), painted, amount=0.08)
    x0, y0, w_, h = FRONT_R
    w.add("D", x0, x0 + w_, y0, y0 + h, lambda Y, X, nz: 0.04 + 0.04 * nz("blotch"),
          painted)
    # runs under the window sill
    wx0, wx1, wy0, wy1 = window_hole()
    sill = wy0 - m(SILL_W)
    w.runs(wx0 - m(CASING_W), wx1 + m(CASING_W), sill - m(0.45), sill, (ID_WALL,),
           amount=0.14, fall=m(0.18))
    w.add("D", wx0 - m(CASING_W) - 2, wx1 + m(CASING_W) + 2, sill, wy0,
          lambda Y, X, nz: 0.08 + 0.10 * atlas.smoothstep(0.2, 1.4, nz("short")), (ID_TRIM,))
    w.add("D", wx0, wx1, wy0, wy0 + m(0.05), 0.10, (ID_TRIM,))
    # the door: hands round the knob, kicked dirt at its foot
    ox0, ox1, oy0, oy1 = door_hole()
    w.door(ox0, ox1, oy0, oy1, (ID_DOOR, ID_METAL), handle=handle)
    # felt: dirtier toward the eave, chalking toward the ridge
    x0, y0, w_, h = ROOF_R
    w.roof(x0, x0 + w_, y0, h, SLOPE_LEN, (ID_FELT,))
    # barge boards and fascias: a little dust and runs from the felt lip
    for rect in (RAKE_R, FASCIA_R):
        x0, y0, w_, h = rect
        w.add("D", x0, x0 + w_, y0, y0 + h, lambda Y, X, nz: 0.05 + 0.05 * nz("blotch"),
              (ID_TRIM,))
    # the soffit under the veranda: dust and cobweb-grey in the corners
    x0, y0, w_, h = SOFFIT_R
    w.add("D", x0, x0 + w_, y0, y0 + h, lambda Y, X, nz: 0.05 + 0.06 * nz("blotch"),
          (ID_WOOD,))
    # deck: a worn path from the opening to the door, dirt along the sides
    x0, y0, w_, h = DECK_R
    cx = x0 + w_ / 2.0
    w.add("F", x0, x0 + w_, y0, y0 + h, lambda Y, X, nz: 0.18 * np.exp(
        -((X - cx) / m(0.28)) ** 2) * (0.7 + 0.3 * nz("blotch")), (ID_DECK,))
    w.add("D", x0, x0 + w_, y0, y0 + h, lambda Y, X, nz: 0.12 * np.exp(
        -np.minimum(X - x0, x0 + w_ - X) / m(0.12)) + 0.05 * nz("blotch"), (ID_DECK,))
    x0, y0, w_, h = STEP_R
    w.add("F", x0, x0 + w_, y0 + m(STEP_Z), y0 + h, lambda Y, X, nz: 0.14 * np.exp(
        -((X - x0 - w_ / 2) / m(0.2)) ** 2), (ID_DECK,))
    w.splash(x0, x0 + w_, y0, y0 + m(STEP_Z), (ID_DECK,), amount=0.25, fall=0.08,
             specks=0.2, speck_fall=0.1)
    # railing band: splash from the ground, the cap chalking
    w.splash(0, c.size, BAND_Y + m(Z_BASE), BAND_Y + BAND_H, painted, amount=0.22,
             fall=0.16, specks=0.18)
    w.add("F", 0, c.size, BAND_Y + BAND_H - m(0.03), BAND_Y + BAND_H, 0.06, (ID_TRIM,))
    # posts: deck dirt at their feet
    x0, y0, w_, h = POST_R
    w.add("D", x0, x0 + w_, y0, y0 + h, lambda Y, X, nz: 0.03 + 0.04 * nz("blotch"),
          (ID_TRIM,))
    # blocks: soil and a green film at the foot
    x0, y0, w_, h = BLOCK_R
    w.plinth(x0 - 1, x0 + w_ + 1, y0, y0 + h + 1, (ID_CONC,))
    return w


# ================================================================ checks
def check_layout():
    """The regions fit the atlas, keep clear of one another and of the
    railing band; the openings sit inside their walls."""
    rects = {"front": FRONT_R, "back": BACK_R, "side": SIDE_R, "deck": DECK_R,
             "roof": ROOF_R, "soffit": SOFFIT_R, "rake": RAKE_R, "fascia": FASCIA_R,
             "post": POST_R, "plate": PLATE_R, "frame": FRAME_R, "step": STEP_R,
             "block": BLOCK_R}
    rects.update({"patch_" + k: v for k, v in PATCHES.items()})
    problems = atlas.region_problems(rects, ATLAS, edge=2, gap=3)
    for name, (x, y, w, h) in rects.items():
        if y < BAND_Y + BAND_H + 3 and y + h > BAND_Y - 3:
            problems.append("%s runs into the railing band" % name)
    if BAND_Y + BAND_H + 2 > ATLAS:
        problems.append("the railing band runs off the atlas")
    # openings inside their walls, clear of the corner boards and the roof
    door_top = DOOR_Z0 + DOOR_H + CASING_W
    gable_at = Z_EAVE + (HW - DOOR_W / 2 - CASING_W) * TAN
    if door_top > gable_at - 0.05:
        problems.append("the door's head casing reaches the gable's slope")
    if WIN_Z0 + WIN_H + CASING_W > Z_EAVE_LOW - 0.02:
        problems.append("the window's head casing reaches under the fascia")
    if WIN_W / 2 + CASING_W > (Y_BACK - Y_CAB) / 2 - CORNER_W:
        problems.append("the window's casing runs into a corner board")
    if Z_RIDGE > 2.5 or Z_RIDGE < 2.35:
        problems.append("ridge %.3f m is outside the brief's 2.35-2.5 m" % Z_RIDGE)
    return problems


# ================================================================ export
def paint(ss=atlas.SS):
    problems = check_layout()
    if problems:
        raise ValueError("atlas layout: " + "; ".join(problems))
    c = atlas.Canvas(ATLAS, ss, PPM)
    handle = paint_walls(c)
    paint_roof(c)
    paint_wood(c)
    weather(c, handle)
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
    """Albedo per variant, one ORM and one normal map; no emission (a
    playhouse has no electricity: notes.md, Night lighting)."""
    c = paint(ss)
    cav = atlas.cavity(c, radius_px=1.0, depth_m=0.006)
    c.weather.dust(cav, (ID_WALL, ID_TRIM, ID_DECK, ID_WOOD), amount=0.12)
    rough = 0.03 * atlas.noise(c, 13, 6.0)
    maps = {"orm": atlas.orm(c, SURFACE, rough, 0.4 * cav),
            "normal": atlas.normal_map(c, flat_ids=(ID_GLASS,))}
    glass = atlas.coverage(c, ID_GLASS) >= 0.5
    for v in VARIANTS:
        rgb = atlas.albedo(c, lut(v), grime=0.15 * cav)
        maps["albedo_" + v] = glazing.rooms(glass, rgb)
    os.makedirs(out_dir, exist_ok=True)
    return [atlas.save(arr, os.path.join(out_dir, "%s_%s.png" % (ASSET, key)))
            for key, arr in maps.items()]


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "export":
        for p in export(os.path.join(HERE, "export")):
            print(p)
    elif len(sys.argv) > 1 and sys.argv[1] == "check":
        print(check_layout() or "layout ok")
        print("ridge %.3f, eave low %.3f, apex %.3f, plate top %.3f"
              % (Z_RIDGE, Z_EAVE_LOW, Z_APEX, PLATE_Z1))
    else:
        print(__doc__)
