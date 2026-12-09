# SPDX-License-Identifier: GPL-3.0-or-later

"""pihakeinu: the garden swing's dimensions, atlas layout and textures.

The numbers build.py builds from and the pixels the atlas paints them into
live here together, so a change to one is made beside the other. Importing
needs numpy alone (Blender's Python reads the layout); painting needs scipy
and Pillow, imported where used. Write the textures, from the repository
root, before the Blender build reads them:

    python3 props/yard/pihakeinu/pihakeinu_atlas.py export

Build frame: metres, Z up, the swing's motion along X, the origin on the
ground at the centre of the four feet, which is the plan bounds' centre
(the pivot). Blender (x, y, z) is glTF (x, z, -y). No front: the swing is
symmetric about both vertical planes.

The swing: a painted timber face-to-face garden swing of the 1950s-70s, no
roof. A trapezoid side frame at each end of the width (+-Y): two splayed
legs under a top beam and a half-lapped X-brace on its outer face, filling
only the frame's top so that the side between the legs is open to walk in;
the two frames lean in toward each other. Two steel axles cross between
the top beams; four rigid timber hangers hang plumb from them and carry the
cradle on a lower pivot each: two side bearers, a slatted floor and two
two-seat benches facing each other, each with a three-slat back leaning
outward, side pieces and armrests.

Section names: a board's width W lies in its wide faces, its thickness T
across them. A side frame member is drawn in its frame's own coordinates
(x, n, z), n out of the frame toward the outside of the swing, and sheared
onto the leaning frame plane by build.py (frame_point()).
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
import weathering  # noqa: E402

ASSET = "pihakeinu"
ATLAS = 512
PPM = 64.0

# ================================================================ geometry
# --- side frames, in frame coordinates (x, n, z)
HALF_X = 1.30                 # the feet's outer edges: 2.60 along the swing
HALF_Y = 0.85                 # the frames' outer faces at the ground: 1.70
TOP_HALF_Y = 0.725            # ... and at the beam's top: 1.45
Z_TOP = 2.05                  # the top beams' top
FT = 0.045                    # legs and beams: 45 mm thick
YC0 = HALF_Y - FT / 2.0       # the frame's centre plane at the ground
LEAN_K = (HALF_Y - TOP_HALF_Y) / Z_TOP    # its inward lean, metres per metre


def yc(z):
    """|y| of the side frame's centre plane at height z."""
    return YC0 - LEAN_K * z


LEG_W = 0.095                 # legs 45 x 95
BEAM_H = 0.145                # top beam 45 x 145
Z_BEAM = Z_TOP - BEAM_H       # 1.905, the legs' tops under it
LEG_TOP_OUT = 0.70            # the legs' outer edges at the beam
BEAM_HALF = 0.72              # the beam runs 20 mm past them: 1.44 long
LEG_TAN = (HALF_X - LEG_TOP_OUT) / Z_BEAM
LEG_ANG = math.atan(LEG_TAN)
LEG_HW = LEG_W / math.cos(LEG_ANG)        # the leg's width measured along x


def leg_out(z):
    """x of the +X leg's outer edge at height z."""
    return HALF_X - LEG_TAN * z


def leg_mid(z):
    return leg_out(z) - LEG_HW / 2.0


BR_T, BR_W = 0.022, 0.095     # X-brace boards, 22 x 95
# The X-brace fills only the frame's top, under the beam, so the open
# side between the legs is a walk-in opening with nothing to step over.
BRACE_HI = (-0.62, 1.975)     # brace A's upper end, over the -X leg's top
BRACE_LO_Z = 1.40             # ... its lower end on the +X leg
BRACE_LO = (leg_mid(BRACE_LO_Z), BRACE_LO_Z)
BRACE_LEN = math.hypot(BRACE_LO[0] - BRACE_HI[0], BRACE_LO[1] - BRACE_HI[1])
BRACE_LAP = -BRACE_HI[0] / (BRACE_LO[0] - BRACE_HI[0]) * BRACE_LEN   # u of the lap, x = 0

# --- the mechanism
Z_PIVOT = (0.25, 1.95)        # lower and upper pivots: hangers 1.70 between
HANGER_X = 0.53               # hanger pairs 1.06 apart along the swing
HANGER_W, HANGER_T = 0.095, 0.045
HANGER_Y = (0.632, 0.677)     # just inside the beams, outside the cradle
HANGER_Z = (0.19, 2.00)
AXLE_R = 0.0125               # 25 mm bars
AXLE_SIDES = 6
AXLE_Y = 0.70                 # into the beams, whose inner face is at 0.686

# --- the cradle (the +X bench; the -X one mirrors it)
CRADLE_Y = 0.62               # the bearers' and side pieces' outer faces
SIDE_T = 0.045
CRADLE_IN = CRADLE_Y - SIDE_T # 0.575: seat, slats and floor between
BEARER_Z = (0.095, 0.19)      # side bearers 45 x 95 along X, flush with the floor
FLOOR_X = 0.78
FLOOR_Z = (0.168, 0.19)       # the slatted floor's top at 0.19
SEAT_TOP, SEAT_T = 0.60, 0.022
SEAT_FRONT = 0.29
LEAN = math.radians(17.0)     # the backs lean outward from vertical
TAN_L, SIN_L, COS_L = math.tan(LEAN), math.sin(LEAN), math.cos(LEAN)
BACK_TOP_Z = 1.05
BACK_TOP_X = 0.95             # the stiles' back edges at the top: 1.90 long
STILE_W = 0.07                # across the stile, perpendicular to its lean
STILE_HW = STILE_W / COS_L
POST_X = (SEAT_FRONT, 0.355)  # the front post under the armrest
ARM_Z = (0.808, 0.830)        # armrests 22 x 70, 0.23 over the seat
ARM_Y = (0.55, CRADLE_Y)
ARM_FRONT = 0.27


def stile_back(z):
    """x of the +X bench's stile back edge at height z."""
    return BACK_TOP_X - (BACK_TOP_Z - z) * TAN_L


def stile_front(z):
    return stile_back(z) - STILE_HW


SEAT_BACK = stile_front(SEAT_TOP) - 0.004       # the seat stops short of the stiles
BACK_SLAT_T = 0.022
BACK_SLATS = ((0.075, 0.17), (0.225, 0.32), (0.375, 0.47))   # s along the stile


def back_point(s, t):
    """(x, z) s up the stile's front face from the seat's top and t behind it."""
    x0 = stile_front(SEAT_TOP)
    return (x0 + s * SIN_L + t * COS_L, SEAT_TOP + s * COS_L - t * SIN_L)


def side_profile():
    """The +X bench's side piece, (x, z) round its outline: a panel under
    the seat, the front post up to the armrest and the leaning back stile."""
    zb = BEARER_Z[1]
    return [(POST_X[0], zb), (stile_back(zb), zb),
            (stile_back(BACK_TOP_Z), BACK_TOP_Z), (stile_front(BACK_TOP_Z), BACK_TOP_Z),
            (stile_front(SEAT_TOP), SEAT_TOP), (POST_X[1], SEAT_TOP),
            (POST_X[1], ARM_Z[0]), (POST_X[0], ARM_Z[0])]


SIDE_PROFILE = side_profile()


def perimeter(poly):
    """Distance round *poly* to each point, from the first, and the total."""
    out, s = [], 0.0
    for i, a in enumerate(poly):
        out.append(s)
        b = poly[(i + 1) % len(poly)]
        s += math.hypot(b[0] - a[0], b[1] - a[1])
    return out, s


SIDE_PERIM, SIDE_PERIM_LEN = perimeter(SIDE_PROFILE)

# The far tiers' cradle: one side profile across the full width, the floor
# raised to the bearers' top and the armrests left out (build.py).
CRADLE_PROFILE_HALF = [
    (stile_back(BEARER_Z[0]), BEARER_Z[0]), (BACK_TOP_X, BACK_TOP_Z),
    (stile_front(BACK_TOP_Z), BACK_TOP_Z), (stile_front(SEAT_TOP), SEAT_TOP),
    (SEAT_FRONT, SEAT_TOP), (SEAT_FRONT, BEARER_Z[1])]
CRADLE_PROFILE = (CRADLE_PROFILE_HALF
                  + [(-x, z) for x, z in reversed(CRADLE_PROFILE_HALF)])


def lean_len(z0, z1):
    return (z1 - z0) / COS_L


# ================================================================== atlas
# Boards: each kind has a strip, U along the board at 64 texels/m from its
# lower or first end, V round its section: the outer wide face (0..W), an
# edge (W..W+T), the inner wide face, the other edge. Members of one kind
# share their strip.
#            length m, W, T, paint
BOARDS = {
    "leg": (2.06, LEG_W, FT, "A"),
    "beam": (1.46, BEAM_H, FT, "A"),
    "brace": (1.60, BR_W, BR_T, "B"),
    "hanger": (1.83, HANGER_W, HANGER_T, "C"),
    "bearer": (1.62, BEARER_Z[1] - BEARER_Z[0], SIDE_T, "C"),
    "back0": (1.16, 0.095, BACK_SLAT_T, "C"),
    "back1": (1.16, 0.095, BACK_SLAT_T, "C"),
    "back2": (1.16, 0.095, BACK_SLAT_T, "C"),
    "arm": (0.56, ARM_Y[1] - ARM_Y[0], ARM_Z[1] - ARM_Z[0], "D"),
}

# Paint ids: each paint and the grey timber it wears through to.
PAINTS = "ABCD"
ID = {p: 2 * i for i, p in enumerate(PAINTS)}          # A 0, B 2, C 4, D 6
WORN = {p: 2 * i + 1 for i, p in enumerate(PAINTS)}
ID_STEEL, ID_GAP = 10, 11

# Faces with no board of their own.
FACES = {
    "side": ((0.26, 0.97), (0.18, 1.06)),       # side piece face: x, z ranges
    "floor": (2 * CRADLE_IN, 2 * FLOOR_X),      # U = y, V = x
    "seat": (2 * CRADLE_IN, SEAT_BACK - SEAT_FRONT + 0.01),
    # the far tiers' cradle
    "cr_side": ((-0.97, 0.97), (0.085, 1.06)),   # elevation: x, z
    "cr_back_f": (2 * CRADLE_Y, lean_len(SEAT_TOP, BACK_TOP_Z) + 0.01),
    "cr_back_r": (2 * CRADLE_Y, lean_len(BEARER_Z[0], BACK_TOP_Z) + 0.01),
    "cr_front": (2 * CRADLE_Y, SEAT_TOP - BEARER_Z[1] + 0.01),
}
PATCH = 6
PATCHES = ("steel", "end_A", "end_B", "end_C", "end_D", "under_C", "dark")
GAP = 6                        # px between regions


def m(v):
    return v * PPM


def board_size(name):
    L, W, T, _ = BOARDS[name]
    return math.ceil(m(L)) + 2, math.ceil(m(2 * (W + T)))


def _face_size(name):
    if name == "side":
        (x0, x1), (z0, z1) = FACES[name]
        return math.ceil(m(x1 - x0)), math.ceil(m(z1 - z0))
    if name == "cr_side":
        (x0, x1), (z0, z1) = FACES[name]
        return math.ceil(m(x1 - x0)), math.ceil(m(z1 - z0))
    if name == "side_edge":
        return math.ceil(m(SIDE_PERIM_LEN)) + 2, math.ceil(m(SIDE_T))
    a, b = FACES[name]
    return math.ceil(m(a)), math.ceil(m(b))


def _pack():
    """Shelf-pack every region, tallest first: name -> (x, y, w, h) px."""
    items = [(n, board_size(n)) for n in BOARDS]
    items += [(n, _face_size(n)) for n in list(FACES) + ["side_edge"]]
    items.sort(key=lambda it: (-it[1][1], -it[1][0], it[0]))
    out, x, y, row = {}, 4, 4, 0
    for name, (w, h) in items:
        if x + w > ATLAS - 4:
            x, y, row = 4, y + row + GAP, 0
        out[name] = (x, y, w, h)
        x += w + GAP
        row = max(row, h)
    # the patches in a row of their own
    x, y = 4, y + row + GAP
    for name in PATCHES:
        out[name] = (x, y, PATCH, PATCH)
        x += PATCH + GAP
    return out


REGIONS = _pack()


def patch_centre(name):
    x, y, w, h = REGIONS[name]
    return (x + w / 2.0, y + h / 2.0)


def board_uv(name, u, vs):
    """Atlas pixels of a point u metres along board *name* and vs metres
    round its section from the outer face's first edge."""
    x, y, _, _ = REGIONS[name]
    return (x + 1.0 + m(u), y + m(vs))


def side_uv(x, z):
    """A side piece's face, by its (x, z); the -X bench mirrors in x."""
    rx, ry, _, _ = REGIONS["side"]
    (x0, _), (z0, _) = FACES["side"]
    return (rx + m(abs(x) - x0), ry + m(z - z0))


def side_edge_uv(s, t):
    """A side piece's edge: s round its outline, t across its thickness."""
    rx, ry, _, _ = REGIONS["side_edge"]
    return (rx + 1.0 + m(s), ry + m(t))


def floor_uv(x, y):
    rx, ry, _, _ = REGIONS["floor"]
    return (rx + m(y + CRADLE_IN), ry + m(x + FLOOR_X))


def seat_uv(x, y):
    """The +X seat's top by (x, y); depth measured back from its front."""
    rx, ry, _, _ = REGIONS["seat"]
    return (rx + m(y + CRADLE_IN), ry + m(abs(x) - SEAT_FRONT))


def cr_side_uv(x, z):
    rx, ry, _, _ = REGIONS["cr_side"]
    (x0, _), (z0, _) = FACES["cr_side"]
    return (rx + m(x - x0), ry + m(z - z0))


def cr_band_uv(name, y, s):
    """A far-tier cradle face across the width: U = y, V = s metres."""
    rx, ry, _, _ = REGIONS[name]
    return (rx + m(y + CRADLE_Y), ry + m(s))


# ================================================================ painting
def _poly_inside(X, Y, poly):
    inside = np.zeros(X.shape, bool)
    n = len(poly)
    for i in range(n):
        (x1, y1), (x2, y2) = poly[i], poly[(i + 1) % n]
        cross = (y1 > Y) != (y2 > Y)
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


GAP_SHADE = 0.42              # the far tiers' painted gaps: the cradle in shadow
ARRIS_H = 0.003               # the rounded arris of a painted board
GRAIN_H = 0.0003
BOLT_R = 0.018                # washer under a nut, metres
BRACE_BOLT_R = 0.012          # the X-brace's carriage bolt heads
BRACE_BOLTS = (0.06, BRACE_LAP, BRACE_LEN - 0.03)   # u along a brace: beam, lap, leg


def face_rows(name):
    """[(face, v0, v1)] of board *name*'s strip in pixels, outer face first."""
    _, W, T, _ = BOARDS[name]
    x, y, w, h = REGIONS[name]
    rows, v = [], y
    for face, d in (("outer", W), ("edge1", T), ("inner", W), ("edge0", T)):
        rows.append((face, v, v + m(d)))
        v += m(d)
    return rows


def paint_board(c, name, seed):
    """One strip: every face a painted board with rounded arrises, the
    grain along U, the paint worn through to grey timber in flecks along
    the arrises."""
    L, W, T, paint = BOARDS[name]
    x, y, w, h = REGIONS[name]
    x0, x1 = x, x + w
    for _, a, b in face_rows(name):
        c.paint(x0, x1, a, b, mid=ID[paint], shade=1.0, ao=1.0)
        c.bevel(x0, x1, a, b, ARRIS_H, 0.6, axes="y")
    sy, sx = c.sl(x0, x1, y, y + h)
    grain = atlas.noise(c, seed, 12.0, 0.25)[sy, sx]
    c.shade[sy, sx] *= 1.0 + 0.04 * grain
    c.height[sy, sx] += GRAIN_H * grain
    # paint worn at the arrises: within ~1 px of a row edge, where the
    # noise is high; moderate, never a bare board
    nz = atlas.noise(c, seed + 500, 0.8)
    for _, a, b in face_rows(name):
        sy, sx, Y, X = c.field(x0, x1, a, b)
        edge = np.exp(-np.minimum(Y - a, b - Y) / 0.7)
        worn = 0.55 * edge + 0.25 * nz[sy, sx] > 0.78
        c.mid[sy, sx][worn] = WORN[paint]
        c.height[sy, sx][worn] -= 0.0004


def bolt(c, name, u, face, across=0.5, r=BOLT_R):
    """A galvanised nut on its washer, u metres along board *name*, on
    *face* ("outer"/"inner"), *across* the face's width (0..1)."""
    rows = dict((f, (a, b)) for f, a, b in face_rows(name))
    a, b = rows[face]
    cx, cy = board_uv(name, u, 0.0)[0], a + (b - a) * across
    c.disc(cx, cy, m(r), mid=ID_STEEL, ao=0.85, height=ARRIS_H + 0.002)
    c.disc(cx, cy, m(r * 0.55), mid=ID_STEEL, shade=0.85, height=ARRIS_H + 0.008)


def paint_bolts(c):
    """Where the boards are bolted: the brace ends and their lap, the
    hangers' pivots (a sleeve round the axle at the top),
    the axle ends on the beams' outer faces."""
    # the X-brace: one carriage bolt at the crossing (U runs from the
    # brace's upper end, so BRACE_LAP is the crossing on both boards) and
    # one where each end lies on the beam or the leg; nothing else
    for u in BRACE_BOLTS:
        bolt(c, "brace", u, "outer", r=BRACE_BOLT_R)
    for u in (Z_PIVOT[0] - HANGER_Z[0], Z_PIVOT[1] - HANGER_Z[0]):
        for face in ("outer", "inner"):
            bolt(c, "hanger", u, face, r=0.026 if u > 1.0 else BOLT_R)
    for xh in (-HANGER_X, HANGER_X):
        bolt(c, "beam", xh + BEAM_HALF, "outer", across=(Z_PIVOT[1] - Z_BEAM) / BEAM_H)


def paint_slats(c, rect, along_u, pitch, slat, ids, seed, u_axis=True):
    """Slats of width *slat* every *pitch* metres across a face, the gaps
    between them dark and a little lower: a floor or seat painted on one
    slab. Slats run along U; the gaps step along V."""
    x, y, w, h = rect
    c.paint(x, x + w, y, y + h, mid=ids, shade=1.0, ao=1.0)
    sy, sx, Y, X = c.field(x, x + w, y, y + h)
    q = ((Y - y) / PPM) % pitch
    gap = q >= slat
    c.mid[sy, sx][gap] = ID_GAP
    c.ao[sy, sx][gap] = 0.6
    # each slat a bevelled board
    dist = np.minimum(q, slat - q) * PPM
    hgt = np.where(gap, -0.006, ARRIS_H * np.clip(dist / 0.6, 0.0, 1.0))
    c.height[sy, sx] = hgt
    grain = atlas.noise(c, seed, 12.0, 0.25)[sy, sx]
    c.shade[sy, sx] *= 1.0 + 0.04 * grain
    c.height[sy, sx] += GRAIN_H * grain
    k = np.floor(((Y - y) / PPM) / pitch).astype(np.int64)
    tone = 1.0 + 0.05 * (atlas.hash_unit(k, seed) - 0.5)
    c.shade[sy, sx] *= tone


def paint_floor(c):
    """Floor boards 70 mm across the cradle, spanning bearer to bearer,
    20 mm apart: U along a board (y), V across them (x)."""
    pitch = 0.09
    paint_slats(c, REGIONS["floor"], True, pitch, 0.07, ID["C"], 71)


def paint_seat(c):
    """Five seat slats 70 mm wide, 24 mm apart, the front one flush."""
    paint_slats(c, REGIONS["seat"], True, 0.094, 0.07, ID["C"], 72)


def paint_side(c):
    """The bench's side piece, both faces, by (x, z); and its edge strip."""
    poly = [side_uv(x, z) for x, z in SIDE_PROFILE]
    rx, ry, rw, rh = REGIONS["side"]
    sy, sx, Y, X = c.field(rx - 1, rx + rw + 1, ry - 1, ry + rh + 1)
    inside = _poly_inside(X, Y, poly)
    d = _poly_dist(X, Y, poly)
    c.mid[sy, sx][inside] = ID["C"]
    c.shade[sy, sx][inside] = 1.0
    c.height[sy, sx][inside] = (ARRIS_H * np.clip(d / 0.6, 0.0, 1.0))[inside]
    # the panel under the seat is boards on edge: two joints
    for zj in (0.295, 0.40, 0.50):
        vy = side_uv(0.0, zj)[1]
        c.shape(rx, rx + rw, vy - 0.35, vy + 0.35,
                lambda X, Y: _poly_inside(X, Y, poly) & (X < side_uv(stile_front(zj), 0)[0]),
                mid=ID_GAP, ao=0.7, height=-0.002)
    grain = atlas.noise(c, 73, 0.25, 12.0)
    c.shade[sy, sx] *= (1.0 + 0.04 * grain[sy, sx])
    x, y, w, h = REGIONS["side_edge"]
    c.paint(x, x + w, y, y + h, mid=ID["C"], shade=1.0, ao=1.0)
    c.bevel(x, x + w, y, y + h, ARRIS_H, 0.5, axes="y")
    # a bolt through the stile into each back slat's end, the arm into the post
    for s0, s1 in BACK_SLATS:
        bx, bz = back_point((s0 + s1) / 2.0, BACK_SLAT_T / 2.0)
        u, v = side_uv(bx, bz)
        c.disc(u, v, m(0.012), mid=ID_STEEL, ao=0.85, height=ARRIS_H + 0.003)


def paint_cradle_far(c):
    """The far tiers' cradle faces, painted as LOD0 reads from the same
    side: the side elevation (bearer, side pieces), the backs' slats with
    their gaps, the rear of the backs and the dark space under the seats."""
    # elevation: bearer and both benches' side pieces
    rx, ry, rw, rh = REGIONS["cr_side"]
    c.paint(rx, rx + rw, ry, ry + rh, mid=ID["C"], shade=1.0, ao=1.0, height=0.0)
    x0, z0 = cr_side_uv(-FLOOR_X - 0.02, BEARER_Z[0])
    x1, z1 = cr_side_uv(FLOOR_X + 0.02, BEARER_Z[1])
    c.bevel(rx, rx + rw, z0, z1, ARRIS_H, 0.6, axes="y")
    for sgn in (-1, 1):
        poly = [cr_side_uv(sgn * x, z) for x, z in SIDE_PROFILE]
        sy, sx, Y, X = c.field(rx, rx + rw, ry, ry + rh)
        inside = _poly_inside(X, Y, poly)
        d = _poly_dist(X, Y, poly)
        c.height[sy, sx][inside] = (0.004 + ARRIS_H * np.clip(d / 0.6, 0, 1))[inside]
    grain = atlas.noise(c, 74, 10.0, 0.25)
    sy, sx = c.sl(rx, rx + rw, ry, ry + rh)
    c.shade[sy, sx] *= 1.0 + 0.04 * grain[sy, sx]
    # the backs' front: three slats with their gaps, the stiles at the ends
    span = 2 * CRADLE_Y
    for name, face in (("cr_back_f", "front"), ("cr_back_r", "rear")):
        rx, ry, rw, rh = REGIONS[name]
        # a gap shows the cradle behind it: the paint in shadow, not black
        c.paint(rx, rx + rw, ry, ry + rh, mid=ID["C"], shade=GAP_SHADE, ao=0.6,
                height=-0.004)
        if face == "front":
            s_of = lambda v: (v - ry) / PPM                       # noqa: E731
            slats = BACK_SLATS
        else:
            # the rear: from the bearer's foot up the stile's back line;
            # the slats' rear faces sit STILE_W - BACK_SLAT_T behind it
            off = lean_len(BEARER_Z[0], SEAT_TOP)
            s_of = lambda v: (v - ry) / PPM - off                 # noqa: E731
            slats = BACK_SLATS
        sy, sx, Y, X = c.field(rx, rx + rw, ry, ry + rh)
        s = s_of(Y)
        on = np.zeros(Y.shape, bool)
        for s0, s1 in slats:
            on |= (s >= s0) & (s < s1)
        yy = (X - rx) / PPM - CRADLE_Y
        stile = np.abs(yy) >= CRADLE_IN
        if face == "rear":
            # below the seat: the bearers at the foot and the seat's back
            # edge; between them the space under the seat stays open, as
            # the stiles alone close it at the ends
            on |= s < -lean_len(BEARER_Z[1], SEAT_TOP)
            on |= (s >= -lean_len(SEAT_TOP - SEAT_T, SEAT_TOP)) & (s < 0.0)
        board = on | stile
        c.shade[sy, sx][board] = 1.0
        c.ao[sy, sx][board] = 1.0
        c.height[sy, sx][board] = ARRIS_H
        grain = atlas.noise(c, 75, 12.0, 0.25)[sy, sx]
        c.shade[sy, sx] *= 1.0 + 0.04 * grain
    # under the seat, seen from the front: the seat's front edge, then shadow
    rx, ry, rw, rh = REGIONS["cr_front"]
    c.paint(rx, rx + rw, ry, ry + rh, mid=ID["C"], shade=GAP_SHADE, ao=0.5, height=-0.004)
    c.paint(rx, rx + rw, ry + rh - m(SEAT_T) - 0.3, ry + rh, mid=ID["C"], shade=1.0,
            ao=1.0, height=0.0)
    for sgn in (-1, 1):
        ux = rx + m(CRADLE_Y + sgn * (CRADLE_IN + SIDE_T / 2.0))
        c.paint(ux - m(SIDE_T / 2.0), ux + m(SIDE_T / 2.0), ry, ry + rh, mid=ID["C"],
                shade=1.0, ao=1.0, height=0.0)


def paint_patches(c):
    spec = {"steel": (ID_STEEL, 1.0, 0.9), "end_A": (ID["A"], 0.86, 0.9),
            "end_B": (ID["B"], 0.86, 0.9), "end_C": (ID["C"], 0.86, 0.9),
            "end_D": (ID["D"], 0.86, 0.9), "under_C": (ID["C"], 0.80, 0.70),
            "dark": (ID_GAP, 1.0, 0.6)}
    atlas.paint_patches(c, {k: REGIONS[k] for k in spec}, spec, bleed=1)


def weather(c):
    """Where the weather goes; scripts/weathering.py says what it is. Soil
    splash up the legs from the feet, dust on the
    floor where feet scuff it, the paint chalking on the upward faces (the
    seats, the beams' and the bearers' tops), faint rust run under the
    nuts on the beams, grime on the hangers where hands hold them."""
    w = weathering.Weather(c, clean=(ID_GAP,), steel=(ID_STEEL,))
    w.grime(0.03)
    paints = tuple(ID[p] for p in PAINTS)
    worn = tuple(WORN[p] for p in PAINTS)
    w.fade(paints, amount=0.08, base=0.03)
    # legs: U is height along the leg from the foot
    x, y, wd, h = REGIONS["leg"]
    w.add("D", x - 2, x + wd + 2, y - 2, y + h + 2, lambda Y, X, nz:
          0.30 * np.exp(-((X - x) / PPM) / 0.12) * (0.6 + 0.4 * nz("blotch"))
          + 0.18 * nz("speck") * np.exp(-((X - x) / PPM) / 0.30), paints + worn)
    w.add("G", x - 2, x + wd + 2, y - 2, y + h + 2, lambda Y, X, nz:
          0.14 * np.exp(-((X - x) / PPM) / 0.08) * nz("blotch"), paints + worn)
    # upward faces: the beam's and the bearer's top edges, the arm's top
    for name, face in (("beam", "edge1"), ("bearer", "edge1"), ("arm", "outer")):
        rows = dict((f, (a, b)) for f, a, b in face_rows(name))
        a, b = rows[face]
        x, _, wd, _ = REGIONS[name]
        w.add("F", x - 1, x + wd + 1, a, b, 0.10, paints)
        w.add("D", x - 1, x + wd + 1, a, b, lambda Y, X, nz: 0.08 * nz("blotch"),
              paints + worn)
    # rust runs under the axle nuts on the beams' outer faces (V: down is
    # toward the face's first edge, the beam's foot)
    rows = dict((f, (a, b)) for f, a, b in face_rows("beam"))
    a, b = rows["outer"]
    for xh in (-HANGER_X, HANGER_X):
        cx = board_uv("beam", xh + BEAM_HALF, 0.0)[0]
        cy = a + m(Z_PIVOT[1] - Z_BEAM)
        w.add("R", cx - 3, cx + 3, a, cy, lambda Y, X, nz, cx=cx, cy=cy:
              0.22 * np.exp(-((X - cx) / 1.2) ** 2) * np.exp(-(cy - Y) / 3.0)
              * (0.5 + 0.5 * atlas.smoothstep(0.0, 1.0, nz("runs"))), paints)
    # hangers: hand grime at seated reach
    x, y, wd, h = REGIONS["hanger"]
    u0 = 0.55 - HANGER_Z[0]
    w.add("D", x - 2, x + wd + 2, y - 2, y + h + 2, lambda Y, X, nz:
          0.10 * np.exp(-(((X - x) / PPM - u0 - 0.35) / 0.25) ** 2), paints + worn)
    # floor and seat: scuffed in the middle, chalked
    x, y, wd, h = REGIONS["floor"]
    w.add("D", x - 2, x + wd + 2, y - 2, y + h + 2, lambda Y, X, nz:
          0.10 + 0.14 * np.exp(-(((Y - y - h / 2.0) / PPM) / 0.45) ** 2)
          * (0.5 + 0.5 * nz("blotch")), paints + worn)
    x, y, wd, h = REGIONS["seat"]
    w.add("F", x - 2, x + wd + 2, y - 2, y + h + 2, lambda Y, X, nz:
          0.08 + 0.06 * nz("blotch"), paints)
    for name in ("cr_side", "cr_back_f", "cr_back_r", "cr_front"):
        x, y, wd, h = REGIONS[name]
        if name == "cr_side":
            w.add("D", x - 2, x + wd + 2, y - 2, y + h + 2, lambda Y, X, nz:
                  0.04 * nz("blotch"), paints + worn)
    return w


def check_layout():
    """The regions fit the atlas and keep clear of one another."""
    rects = dict(REGIONS)
    problems = atlas.region_problems(rects, ATLAS, edge=2, gap=4)
    return problems


def paint(ss=atlas.SS):
    problems = check_layout()
    if problems:
        raise ValueError("atlas layout: " + "; ".join(problems))
    c = atlas.Canvas(ATLAS, ss, PPM)
    for i, name in enumerate(BOARDS):
        paint_board(c, name, 40 + 3 * i)
    paint_bolts(c)
    paint_floor(c)
    paint_seat(c)
    paint_side(c)
    paint_cradle_far(c)
    paint_patches(c)
    weather(c)
    c.pad()
    return c


# Weathered paint: an off-white, a falu red and a mid green, each wearing
# through to grey timber; galvanised steel darkened by age.
OFF_WHITE = (200, 196, 182)
FALU_RED = (118, 48, 38)
GREEN = (78, 98, 74)
WORN_OFF_WHITE = (150, 144, 130)
WORN_RED = (112, 90, 78)
WORN_GREEN = (106, 106, 94)
VARIANTS = {
    # red cradle and hangers in an off-white frame
    "red": {"A": OFF_WHITE, "B": OFF_WHITE, "C": FALU_RED, "D": FALU_RED},
    # all mid green, the X-braces and armrests picked out off-white
    "green": {"A": GREEN, "B": OFF_WHITE, "C": GREEN, "D": OFF_WHITE},
}
DEFAULT_VARIANT = "red"
WORN_OF = {OFF_WHITE: WORN_OFF_WHITE, FALU_RED: WORN_RED, GREEN: WORN_GREEN}
FIXED = {ID_STEEL: (92, 94, 96), ID_GAP: (48, 46, 42)}
SURFACE = {ID_STEEL: (0.50, 0.55), ID_GAP: (0.95, 0.0)}
for _p in PAINTS:
    SURFACE[ID[_p]] = (0.62, 0.0)
    SURFACE[WORN[_p]] = (0.86, 0.0)


def lut(variant):
    t = np.zeros((256, 3), np.float32)
    for i, col in FIXED.items():
        t[i] = col
    for p, col in VARIANTS[variant].items():
        t[ID[p]] = col
        t[WORN[p]] = WORN_OF[col]
    return t


def export(out_dir, ss=atlas.SS):
    """Albedo per variant, one ORM and one normal map; no emission."""
    c = paint(ss)
    cav = atlas.cavity(c, radius_px=1.0, depth_m=0.004)
    c.weather.dust(cav, tuple(ID[p] for p in PAINTS), amount=0.12)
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
    elif len(sys.argv) > 1 and sys.argv[1] == "layout":
        for k, v in sorted(REGIONS.items(), key=lambda kv: (kv[1][1], kv[1][0])):
            print("%-10s %s" % (k, v))
        print(check_layout() or "layout ok")
    else:
        print(__doc__)
