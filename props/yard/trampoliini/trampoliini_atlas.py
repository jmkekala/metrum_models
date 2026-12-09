# SPDX-License-Identifier: GPL-3.0-or-later

"""trampoliini: the garden trampoline's dimensions, atlas layouts and textures.

The numbers build.py builds from and the pixels the textures paint them into
live here together, so a change to one is made beside the other. Importing
needs numpy alone (Blender's Python reads the layout); painting needs scipy
and Pillow, imported where used. Write the textures, from the repository
root, before the Blender build reads them:

    python3 props/yard/trampoliini/trampoliini_atlas.py export
    python3 props/yard/trampoliini/trampoliini_atlas.py coverage

Build frame: metres, Z up, the origin on the ground at the bed's centre,
which is the plan bounds' centre (the pivot). Blender (x, y, z) is glTF
(x, z, -y). No authored front: the trampoline is round; its zip door lies in
the net run facing -Y (glTF +Z), beside the pole on its +X end.

The trampoline: a 3.66 m (12 ft) round garden trampoline. The bed, the black
jumping mat inside the padded spring cover, is one thin disc 0.885 m up whose
side is the pad's hanging skirt; the springs and the frame ring are painted
on its underside. Four galvanised W-legs stand under it, each a tube from the
top of one enclosure pole down to the ground, along the ground, up over the
W's middle and down again, and up the next pole: the pole and the leg's
upright are one member, standing just outside the pad's edge. Their upper
part is in a foam sleeve under a foam cap. The safety net hangs between the
eight poles in straight runs, an octagon from above, from a top hem that sags
a little between the poles down to a skirt on the pad.

Two texture sets. The opaque 512 atlas at 64 texels/m: the bed's top and
underside as plan discs, the pad's skirt band, the members' strips. The net's
512 cutout texture (CLAUDE.md, Texture Requirements, Cutouts): two panels side
by side, each one run of net from pole to pole and from the pad to the slab's
top, the plain run and the run with the zip door, hem, sag and skirt painted
in their alpha. The mesh is drawn as a coarse, heavy veil: a diamond lattice
twice a real net's cell with cords about four times as heavy, its columns
gathered into soft vertical folds, so a plain alpha test keeps about the same
share of it down the whole mip chain (coverage_report()).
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

ASSET = "trampoliini"
EPS = 1e-6

# ================================================================ geometry
# --- the bed: the mat inside the pad, one thin disc
R_BED = 1.86                  # the pad's outer edge: 3.72 m across
Z_BED = 0.885                 # the pad's (and the mat's) top
Z_SKIRT = 0.795               # the pad skirt's foot: the disc's underside
R_MAT = 1.59                  # the jumping mat's edge, under the pad's inner edge
R_FRAME = 1.83                # the frame ring's centre line (a 42 mm tube)
R_FRAME_T = 0.021
SPRINGS = 72                  # springs, frame to mat, every 5 degrees
SPRING = (1.615, 1.812)       # their hooks, radius
SPRING_W = 0.024
PAD_SEAMS = 8                 # the pad's welded seams, between the poles
BED_SIDES = (32, 16)          # per tier: a vertex on each axis and at each pole

# --- the members: pole and leg upright in one, and the W along the ground
POLES = 8
POLE_ANGLE0 = math.radians(22.5)    # poles at 22.5 + 45 k degrees
R_M = 1.8845                  # the members' centre line, 3.5 mm clear of the pad
R_TUBE = 0.021                # 42 mm: the 38 mm leg tube, the sleeved pole
Z_M_TOP = 2.72                # the pole's top ring, under its foam cap
Z_DOME = 2.74                 # the cap's crown
Z_SLEEVE = 0.76               # the foam sleeve's foot, just under the pad's skirt
Z_CAP = 2.665                 # the foam cap's lower edge
W_RUN = 0.26                  # each W foot's run along the ground (LOD0)
Z_APEX = 0.28                 # the W's middle, tube centre
MEMBER_SIDES = (8, 3)

# --- the net: a closed wedge ring of eight runs between the poles
R_NC = 1.855                  # the runs' corners (the net's centre plane)
HT = 0.002                    # half the wedge's thickness at its foot
Z_NET0 = Z_BED + 0.001        # standing 1 mm over the pad
Z_NET1 = 2.70                 # the hem's top at the poles: the slab's top
NET_H = Z_NET1 - Z_NET0
SAG = 0.05                    # the hem's sag at mid-run
HEM = 0.06                    # the top hem ribbon
NET_SKIRT = 0.12              # the skirt where the net meets the pad
CHORD = 2.0 * R_NC * math.sin(math.pi / POLES)     # one run, pole to pole: 1.4198
DOOR_RUN = 5                  # the run from pole 5 (247.5 deg) to pole 6 (292.5 deg): faces -Y
DOOR_FROM_POLE = 0.10         # the zip's centre, from the run's +X corner
DOOR_W = 0.028                # the zip seam: a narrow webbing tape and the zip
DOOR_H = 1.45                 # the zip's top, over the net's foot


def pole_angle(k):
    return POLE_ANGLE0 + 2.0 * math.pi * k / POLES


def leg_angles():
    """Each W-leg's two poles (k, k + 1): legs centred on the diagonals,
    the gaps between them on the axes, so the door's run is a gap."""
    return [(2 * i, 2 * i + 1) for i in range(4)]


def chord_half():
    return R_M * math.sin(math.pi / POLES)


def w_profile(level):
    """The W's centre line in its plane: (s along the chord from its
    middle, z), from the -s pole's top to the +s pole's top. z of the feet
    is the tube's centre over the ground; build.py lowers the whole W onto
    the ground by the section's lowest corner. LOD1 has no runs along the
    ground and no W: a U under the bed, and a flat top at the cap's crown
    instead of LOD0's top ring and dome."""
    c = chord_half()
    if level == 0:
        half = [(-c, Z_M_TOP), (-c, R_TUBE), (-c + W_RUN, R_TUBE), (0.0, Z_APEX)]
        return half + [(-s, z) for s, z in reversed(half[:-1])]
    return [(-c, Z_DOME), (-c, R_TUBE), (c, R_TUBE), (c, Z_DOME)]


# ================================================================== atlas
ATLAS = 512
PPM = 64.0
PAD = 2
# Opaque atlas, V up, in pixels:
#   (2, 2, 240, 240)       BED_TOP     the bed's top, in plan: U = x, V = y
#   (252, 2, 240, 240)     BED_UNDER   its underside, in plan, the same way
#   rows 248 .. 266        SKIRT       band, tiling in U: half the pad's
#                                      circumference per 512 px, V up the skirt
#   rows 270 .. 292        MEMBER      a member's vertical: U = height z, V round
#   rows 296 .. 318        BASE        the W: U = s along its chord, V round
#   row 324                patches
DISC = 240
BED_TOP = (2, 2, DISC, DISC)
BED_UNDER = (252, 2, DISC, DISC)
SK_ROWS = (248, 266)
SK_Y0 = 250.0
SK_PPM = 160.0                # the skirt's 0.09 m over 14.4 rows
SK_U = ATLAS / (math.pi * R_BED)        # px per metre round the bed: 87.6
STRIP_V = 16.0                # rows round a tube
MEMBER = (4, 274, 184, 16)
BASE = (4, 300, 104, 16)
PATCH_NAMES = ("cap", "steel")
PATCHES = {n: (6 + 14 * i, 326, 8, 8) for i, n in enumerate(PATCH_NAMES)}

ID_PAD, ID_MAT, ID_WEB, ID_STEEL, ID_SPRING, ID_UNDER, ID_CAP, ID_TAPE = 1, 2, 3, 4, 5, 6, 7, 8
# (roughness, metallic): PVC pad and foam sleeve a little glossy, the mat
# woven polypropylene, zinc a dull dielectric patina as on the fence
SURFACE = {ID_PAD: (0.52, 0.0), ID_MAT: (0.72, 0.0), ID_WEB: (0.80, 0.0),
           ID_STEEL: (0.55, 0.0), ID_SPRING: (0.50, 0.0), ID_UNDER: (0.85, 0.0),
           ID_CAP: (0.70, 0.0), ID_TAPE: (0.60, 0.0)}


def m(v):
    return v * PPM


def disc_centre(rect):
    x, y, w, h = rect
    return (x + w / 2.0, y + h / 2.0)


def top_uv(x, y):
    cx, cy = disc_centre(BED_TOP)
    return (cx + m(x), cy + m(y))


def under_uv(x, y):
    cx, cy = disc_centre(BED_UNDER)
    return (cx + m(x), cy + m(y))


def skirt_uv(theta, z):
    """The skirt band: U round the bed (wraps twice per turn), V up."""
    return (theta * R_BED * SK_U, SK_Y0 + (z - Z_SKIRT) * SK_PPM)


def member_uv(z, t):
    """A member's vertical: z its height, t 0..1 round the tube."""
    x, y, _, _ = MEMBER
    return (x + 1.0 + m(z), y + STRIP_V * t)


def base_uv(s, t):
    """The W: s along its chord from its -s end, t 0..1 round."""
    x, y, _, _ = BASE
    return (x + 1.0 + m(s + chord_half()), y + STRIP_V * t)


def patch_centre(name):
    x, y, w, h = PATCHES[name]
    return (x + w / 2.0, y + h / 2.0)


# ------------------------------------------------------------ cutout panels
NET = 512                     # the cutout texture
PANEL = 256                   # one run's panel: 0 the plain run, 1 the door's
NPX_U = PANEL / CHORD         # 180.3 texels/m along the run
# Up the run the slab's top is row NET - CLEAR: the rows above stay clear
# for every column, so a sample at the slab's top edge, which wraps in V,
# finds the clear rows and not the skirt at row 0.
CLEAR = 6
NPX_V = (NET - CLEAR) / NET_H           # 278.9 texels/m up it
# The mesh: an even diamond lattice, its diagonals P_U texels along the run
# and P_V up it (8.9 x 11.5 cm, a hung net's diamond stretched a little by
# its weight), its crossings on the mip grid's coarse texels. Its cords
# never move; their width does: CORD_PX times 1 + the sum of FOLDS (faint
# vertical bands, harmonics of the panel's width: (count, strength,
# phase)) + DITHER times an ordered dither (a DITHER_N Bayer matrix on
# DITHER_PX cells, -0.5..0.5, interpolated so no cord steps). Near, that
# is a slight swelling and thinning of the cords; down the mip chain,
# where the box-filtered alpha is the cords' density, the dither keeps it
# either side of the cutoff at every level's own texel scale, so the net
# turns to an even fine stipple instead of vanishing, filling in or
# banding. (Bands alone gave a cage of bars from mip 3, a random width
# camouflage blotches.)
P_U, P_V = 16.0, 32.0
CORD_PX = 2.0
FOLDS = ((4, 0.06, 0.0),)
DITHER, DITHER_N, DITHER_PX = 0.5, 8, 16.0
# The alpha test's cutoff, from coverage_report(): about 35-50 % of the
# mesh's area stays at every mip through 6 (the lattice near, the dither
# far); the fence's lattice alone holds to mip 2 and is gone by mip 4.
CUTOFF = 0.265
ID_CORD, ID_HEM, ID_NSKIRT, ID_TRIM, ID_ZIP = 1, 2, 3, 4, 5
NET_SURFACE = {ID_CORD: (0.82, 0.0), ID_HEM: (0.70, 0.0), ID_NSKIRT: (0.74, 0.0),
               ID_TRIM: (0.55, 0.0), ID_ZIP: (0.45, 0.0)}
HOLE_UV = (PANEL / 2.0, NET - 2.0)       # above the sagging hem at mid-run: alpha 0


def net_uv(panel, t, z):
    """A net face's point *t* (0..1) along the run from its -corner and at
    height z, in cutout texels (build.py scales them onto the opaque atlas's
    pixel grid)."""
    return (panel * PANEL + t * PANEL, (z - Z_NET0) * NPX_V)


def hem_top(t):
    """The hem's top over the net's foot, t along the run."""
    return NET_H - SAG * (1.0 - (2.0 * t - 1.0) ** 2)


# ================================================================ palette
# Variants: the pad, the foam sleeves and the door's webbing in one muted,
# weathered PVC colour; legs galvanised, mat, net and caps black, alike.
VARIANTS = {
    "green_pad": {"pad": (64, 100, 70)},
    "blue_pad": {"pad": (50, 80, 112)},
}
DEFAULT_VARIANT = "green_pad"
FIXED = {ID_MAT: (30, 30, 31), ID_WEB: (24, 24, 25), ID_STEEL: (138, 141, 139),
         ID_SPRING: (120, 123, 121), ID_UNDER: (44, 44, 45), ID_CAP: (34, 34, 35),
         ID_TAPE: (28, 28, 29)}
NET_FIXED = {ID_CORD: (36, 36, 37), ID_HEM: (30, 30, 32), ID_NSKIRT: (33, 33, 34),
             ID_ZIP: (56, 57, 58)}


def lut(variant):
    t = np.zeros((256, 3), np.float32)
    for i, col in FIXED.items():
        t[i] = col
    t[ID_PAD] = VARIANTS[variant]["pad"]
    return t


def net_lut(variant):
    t = np.zeros((256, 3), np.float32)
    for i, col in NET_FIXED.items():
        t[i] = col
    t[ID_TRIM] = VARIANTS[variant]["pad"]
    return t


# ================================================================ checks
def check_layout():
    """The regions fit the atlas, and the parts keep clear of one another."""
    rects = dict(PATCHES, BED_TOP=BED_TOP, BED_UNDER=BED_UNDER, MEMBER=MEMBER, BASE=BASE)
    p = atlas.region_problems({k: v for k, v in rects.items() if k not in ("MEMBER", "BASE")},
                              ATLAS, edge=PAD, gap=4)
    p += atlas.region_problems({"MEMBER": MEMBER, "BASE": BASE, "patches": (6, 326, 30, 8)},
                               ATLAS, edge=PAD, gap=4, bands_top=SK_ROWS[1], band_gap=4)
    if m(2 * R_BED) > DISC - 1.0:
        p.append("the bed's disc does not fit its region")
    if not (SK_ROWS[0] + 1 <= SK_Y0 and SK_Y0 + (Z_BED - Z_SKIRT) * SK_PPM <= SK_ROWS[1] - 1):
        p.append("the skirt runs off its rows")
    if 1.0 + m(Z_DOME) > MEMBER[2] or 1.0 + m(2 * chord_half()) > BASE[2]:
        p.append("a member strip is too short")
    if R_M - R_TUBE < R_BED + 0.002:
        p.append("the members touch the pad")
    if R_NC + HT / math.cos(math.pi / POLES) > R_M - R_TUBE - 0.004:
        p.append("the net's corners touch the poles")
    if R_NC + HT / math.cos(math.pi / POLES) >= R_BED:
        p.append("the net's corners stand off the pad")
    if R_NC * math.cos(math.pi / POLES) - HT < R_MAT + 0.05:
        p.append("the net's runs stand on the mat, not the pad")
    if any(n % 8 for n in BED_SIDES):
        p.append("a bed tier lacks a vertex on each axis and at each pole")
    if not (Z_SKIRT < Z_SLEEVE + 0.05 and Z_CAP < Z_M_TOP < Z_DOME):
        p.append("the sleeve or the cap is out of order")
    if Z_NET1 > Z_M_TOP - 0.005 or NET_SKIRT + 0.3 > DOOR_H or DOOR_H > NET_H - SAG - HEM - 0.1:
        p.append("the net's bands are out of order")
    if NET != ATLAS:
        p.append("the cutout texture is not the atlas's size: build.py's UVs assume it")
    if PANEL % P_U or NET % P_V:
        p.append("the panel does not hold whole diamonds")
    return p


# ================================================================ painting
def _ring(c, rect, uvfn):
    """(sy, sx, r, theta) over a disc region, in metres and radians."""
    x, y, w, h = rect
    sy, sx, Y, X = c.field(x - PAD, x + w + PAD, y - PAD, y + h + PAD)
    cx, cy = disc_centre(rect)
    px, py = (X - cx) / PPM, (Y - cy) / PPM
    return sy, sx, np.hypot(px, py), np.arctan2(py, px), px, py


def _angular_dist(theta, count, phase=0.0):
    """Distance in radians to the nearest of *count* spokes from *phase*."""
    step = 2.0 * math.pi / count
    return np.abs(np.mod(theta - phase + step / 2.0, step) - step / 2.0)


def paint_top(c):
    """The bed's top: the black mat with its stitched edge webbing, the pad
    round it crowned over its springs, welded seams between the poles, the
    pad's inner edge shading the mat, the net's foot on the pad."""
    sy, sx, r, th, px, py = _ring(c, BED_TOP, top_uv)
    mid = np.full(r.shape, ID_PAD, np.uint8)
    mid[r < R_MAT] = ID_MAT
    web = (r >= R_MAT - 0.045) & (r < R_MAT)
    mid[web] = ID_WEB
    c.mid[sy, sx] = mid
    shade = np.ones(r.shape, np.float32)
    ao = np.ones(r.shape, np.float32)
    h = np.zeros(r.shape, np.float32)
    # the mat: a faint weave, the stitch line inside the webbing, and the
    # shadow the pad's raised edge throws on it whatever the sun does
    mat = r < R_MAT
    weave = atlas.noise(c, 61, 0.6)[sy, sx]
    shade[mat] *= (1.0 + 0.05 * weave)[mat]
    h[mat] = (0.0002 * weave)[mat]
    stitch = np.abs(r - (R_MAT - 0.052)) < 0.004
    shade[stitch & mat] *= 1.35
    edge = np.clip((R_MAT - r) / 0.06, 0.0, 1.0)
    ao[mat] = (0.72 + 0.28 * edge)[mat]
    shade[mat] *= (0.85 + 0.15 * edge)[mat]
    # the pad: crowned across its width (13 mm of foam over the springs)
    pad = r >= R_MAT
    t = np.clip((r - R_MAT) / (R_BED - R_MAT), 0.0, 1.0)
    crown = np.clip(np.sin(np.pi * np.clip(t * 1.15 - 0.075, 0, 1)), 0.0, 1.0)
    h[pad] = (0.013 * np.sqrt(crown))[pad]
    seam = _angular_dist(th, PAD_SEAMS) * r < 0.006
    shade[seam & pad] *= 0.80
    h[seam & pad] -= 0.003
    ao[seam & pad] = 0.80
    # the net's foot: an octagon of runs on the pad, a soft shadow along it
    d_net = np.full(r.shape, np.inf, np.float32)
    for k in range(POLES):
        a, b = pole_angle(k), pole_angle(k + 1)
        ax, ay = R_NC * math.cos(a), R_NC * math.sin(a)
        bx, by = R_NC * math.cos(b), R_NC * math.sin(b)
        dx, dy = bx - ax, by - ay
        tt = np.clip(((px - ax) * dx + (py - ay) * dy) / (dx * dx + dy * dy), 0.0, 1.0)
        d_net = np.minimum(d_net, np.hypot(px - (ax + tt * dx), py - (ay + tt * dy)))
    foot = np.exp(-(d_net / 0.03) ** 2)
    ao[pad] = np.minimum(ao[pad], (1.0 - 0.25 * foot)[pad])
    shade[pad] *= (1.0 - 0.12 * foot)[pad]
    c.shade[sy, sx], c.ao[sy, sx], c.height[sy, sx] = shade, ao, h


def paint_under(c):
    """The underside: the mat's black back, the edge webbing and the
    springs from its V-rings out to the frame ring, the frame tube, the
    pad's dark backing between them and the leg sockets at the poles."""
    sy, sx, r, th, px, py = _ring(c, BED_UNDER, under_uv)
    mid = np.full(r.shape, ID_UNDER, np.uint8)
    shade = np.ones(r.shape, np.float32)
    ao = np.full(r.shape, 0.75, np.float32)
    h = np.zeros(r.shape, np.float32)
    mat = r < R_MAT
    mid[mat] = ID_MAT
    shade[mat] = 0.85
    ao[mat] = 0.9
    mid[(r >= R_MAT - 0.045) & (r < R_MAT + 0.02)] = ID_WEB
    # springs: a coil each, its turns in the height channel
    across = _angular_dist(th, SPRINGS, math.pi / SPRINGS) * r
    on = (across < SPRING_W / 2.0) & (r > SPRING[0]) & (r < SPRING[1])
    mid[on] = ID_SPRING
    coil = 0.5 + 0.5 * np.cos(2.0 * np.pi * (r - SPRING[0]) / 0.012)
    h[on] = (0.006 * np.sqrt(np.clip(1.0 - (2.0 * across / SPRING_W) ** 2, 0, 1)) * (0.6 + 0.4 * coil))[on]
    shade[on] = (0.85 + 0.15 * coil)[on]
    ao[on] = 0.85
    # the frame ring and the sockets to the poles
    ft = np.abs(r - R_FRAME) < R_FRAME_T
    mid[ft] = ID_STEEL
    h[ft] = (np.sqrt(np.clip(R_FRAME_T ** 2 - (r - R_FRAME) ** 2, 0, None)))[ft]
    ao[ft] = 0.9
    sock = (_angular_dist(th, POLES, POLE_ANGLE0) * r < 0.020) & (r > R_FRAME) & (r < R_BED)
    mid[sock] = ID_STEEL
    ao[sock] = 0.85
    c.mid[sy, sx], c.shade[sy, sx], c.ao[sy, sx], c.height[sy, sx] = mid, shade, ao, h


def paint_skirt(c):
    """The pad's skirt, U round the bed and V up from its foot: a bound
    hem at the foot, the pad's rounded top edge, the seams."""
    y0, y1 = SK_ROWS
    c.paint(0, ATLAS, y0, y1, mid=ID_PAD, shade=1.0, ao=1.0, height=0.0)
    top = SK_Y0 + (Z_BED - Z_SKIRT) * SK_PPM
    c.mul(0, ATLAS, y0, SK_Y0 + 0.012 * SK_PPM, 0.86, ao=0.85)            # the binding
    c.paint(0, ATLAS, SK_Y0 + 0.012 * SK_PPM - 0.6, SK_Y0 + 0.012 * SK_PPM + 0.6, height=-0.0015)
    sy, sx, Y, X = c.field(0, ATLAS, y0, y1)
    rr = np.clip((top - Y) / (0.02 * SK_PPM), 0.0, 1.0)                  # the rounded top
    c.height[sy, sx] += 0.004 * np.sqrt(rr) - 0.004
    # seams every 1/8 turn: 4 in the band's 512 px
    du = np.abs(np.mod(X + ATLAS / 8.0, ATLAS / 4.0) - ATLAS / 8.0)
    s = du < 0.006 * SK_U
    c.shade[sy, sx][s] *= 0.82
    c.height[sy, sx][s] -= 0.002
    c.ao[sy, sx] = np.minimum(c.ao[sy, sx], np.where(Y > top - 1.0, 0.9, 1.0))


def paint_member(c):
    """A member's height: galvanised tube to the foam sleeve, the sleeve's
    taped foot, the sleeve, the foam cap."""
    x, y, w, h = MEMBER
    x0 = x + 1.0
    c.paint(x - PAD, x + w + PAD, y, y + h, mid=ID_STEEL, shade=1.0, ao=1.0, height=0.0)
    c.paint(x0 + m(Z_SLEEVE), x + w + PAD, y, y + h, mid=ID_PAD)
    c.paint(x0 + m(Z_SLEEVE), x0 + m(Z_SLEEVE + 0.035), y, y + h, mid=ID_TAPE)
    c.paint(x0 + m(Z_CAP), x + w + PAD, y, y + h, mid=ID_CAP)
    c.mul(x0 + m(Z_SLEEVE) - 1.0, x0 + m(Z_SLEEVE), y, y + h, 0.85, ao=0.75)
    c.mul(x0 + m(Z_CAP) - 0.8, x0 + m(Z_CAP), y, y + h, 0.88, ao=0.85)
    sy, sx, Y, X = c.field(x - PAD, x + w + PAD, y, y + h)
    foam = np.isin(c.mid[sy, sx], (ID_PAD, ID_CAP))
    c.height[sy, sx][foam] += (0.0004 * atlas.noise(c, 62, 1.0)[sy, sx])[foam]
    # the sleeve's lengthwise seam on its inner side, round the tube's back
    seam = (np.abs(Y - (y + h * 0.5)) < 0.5) & (c.mid[sy, sx] == ID_PAD)
    c.shade[sy, sx][seam] *= 0.85


def paint_base(c):
    x, y, w, h = BASE
    c.paint(x - PAD, x + w + PAD, y, y + h, mid=ID_STEEL, shade=1.0, ao=1.0, height=0.0)


def weather(c):
    """Where the weather goes; scripts/weathering.py says what. The pad's
    top chalks in the sun and gathers dust and leaf litter at its seams and
    the net's foot; the mat dusty from shoes; soil splash up the legs from
    the ground (the member band's U is height, the W's runs lie on it);
    the skirt and sleeves fade a little."""
    w = weathering.Weather(c, steel=(ID_STEEL, ID_SPRING))
    w.grime(0.03)
    w.fade((ID_PAD,), amount=0.10, base=0.05)
    x, y, wd, h = BED_TOP
    cx, cy = disc_centre(BED_TOP)
    w.add("F", x - PAD, x + wd + PAD, y - PAD, y + h + PAD, lambda Y, X, nz:
          0.06 + 0.06 * nz("big"), (ID_PAD,))
    w.add("D", x - PAD, x + wd + PAD, y - PAD, y + h + PAD, lambda Y, X, nz:
          0.03 + 0.07 * nz("blotch") * np.exp(-np.hypot(X - cx, Y - cy) / m(1.0))
          + 0.04 * nz("speck"), (ID_MAT, ID_WEB))
    w.add("D", x - PAD, x + wd + PAD, y - PAD, y + h + PAD, lambda Y, X, nz:
          0.04 * nz("blotch") + 0.06 * nz("speck"), (ID_PAD,))
    # soil splash up the members from the ground: their strip's U is the
    # height, so it is laid by X here, not by weathering.splash()'s rows
    xm, ym, wm, hm = MEMBER
    sy, sx, Y, X = c.field(xm - PAD, xm + wm + PAD, ym, ym + hm)
    z = np.clip((X - xm - 1.0) / PPM, 0.0, None)
    w.f["D"][sy, sx] += (np.where(c.mid[sy, sx] == ID_STEEL, 1.0, 0.0)
                         * (0.22 * np.exp(-z / 0.18) * (0.6 + 0.4 * w.noise("blotch")[sy, sx])
                            + 0.15 * w.noise("speck")[sy, sx] * np.exp(-z / 0.3)))
    xb, yb, wb, hb = BASE
    sy, sx, Y, X = c.field(xb - PAD, xb + wb + PAD, yb, yb + hb)
    s = np.abs((X - xb - 1.0) / PPM - chord_half())       # from the W's middle
    zb = np.where(s > chord_half() - W_RUN, 0.0, Z_APEX * (1.0 - s / (chord_half() - W_RUN)))
    w.f["D"][sy, sx] += 0.22 * np.exp(-zb / 0.10) * (0.6 + 0.4 * w.noise("blotch")[sy, sx]) + 0.05
    return w


def paint(ss=atlas.SS):
    problems = check_layout()
    if problems:
        raise ValueError("atlas layout: " + "; ".join(problems))
    c = atlas.Canvas(ATLAS, ss, PPM)
    paint_top(c)
    paint_under(c)
    paint_skirt(c)
    paint_member(c)
    paint_base(c)
    c.check_bands({"SKIRT": (SK_ROWS, {ID_PAD})})
    atlas.paint_patches(c, PATCHES, {"cap": (ID_CAP, 1.0, 0.95), "steel": (ID_STEEL, 0.9, 0.85)})
    weather(c)
    c.pad()
    return c


# ------------------------------------------------------------------ the net
def bayer(n):
    """The n x n ordered-dither matrix (n a power of two), levels 0..1."""
    m = np.zeros((1, 1))
    while m.shape[0] < n:
        m = np.block([[4 * m, 4 * m + 2], [4 * m + 3, 4 * m + 1]])
    return (m + 0.5) / m.size


def cord_width(x0, X, Y):
    """The cords' width over one panel's samples, in texels: CORD_PX with
    the folds' soft bands and the dither (see P_U)."""
    w = np.ones_like(X)
    for n, a, p in FOLDS:
        w += a * np.sin(2.0 * math.pi * n * (X - x0) / PANEL + p)
    if DITHER:
        # the dither's level at every DITHER_PX cell centre, interpolated
        # bilinearly (and wrapping) between them so no cord steps
        B = bayer(DITHER_N) - 0.5
        u = (X - x0) / DITHER_PX - 0.5
        v = Y / DITHER_PX - 0.5
        i0, j0 = np.floor(u).astype(int), np.floor(v).astype(int)
        fu, fv = u - i0, v - j0
        n = DITHER_N

        def at(j, i):
            return B[j % n, i % n]
        d = ((at(j0, i0) * (1 - fu) + at(j0, i0 + 1) * fu) * (1 - fv)
             + (at(j0 + 1, i0) * (1 - fu) + at(j0 + 1, i0 + 1) * fu) * fv)
        w += 2.0 * DITHER * d
    return CORD_PX * np.clip(w, 0.4, None)


def lattice(c, x0, y0, y1):
    """The cords over one panel's rows y0..y1, as a sample mask: two
    families of straight diagonals, each cord cord_width() across measured
    on the texture, and the knot at every crossing."""
    sy, sx, Y, X = c.field(x0, x0 + PANEL, y0, y1)
    W = cord_width(x0, X, Y)
    out = np.zeros(Y.shape, bool)
    fs = []
    for sgn in (1.0, -1.0):
        f = (X - x0) / P_U + sgn * Y / P_V
        d = np.abs(f - np.round(f)) / math.hypot(1.0 / P_U, 1.0 / P_V)
        out |= d <= W / 2.0
        fs.append(d)
    knot = np.hypot(fs[0], fs[1]) <= W * 0.75
    return sy, sx, out | knot, np.minimum(fs[0], fs[1])


def paint_net(ss=atlas.SS):
    """The cutout texture: both panels' ids, shade and AO. Returns the
    canvas and the alpha (the coverage of every id, taken before pad()
    fills the holes from the nearest cord)."""
    c = atlas.Canvas(NET, ss, NPX_V)
    sk = NET_SKIRT * NPX_V
    for panel in (0, 1):
        x0 = panel * PANEL
        sy, sx, cord, d = lattice(c, x0, sk, NET)
        Y, X = c.coords(sy, sx)
        t = (X - x0) / PANEL
        hem1 = hem_top(t) * NPX_V
        hem0 = hem1 - HEM * NPX_V
        mid = np.where(cord & (Y < hem0), ID_CORD, atlas.UNPAINTED).astype(np.uint8)
        hem = (Y >= hem0) & (Y < hem1)
        mid[hem] = ID_HEM
        c.mid[sy, sx] = mid
        # cords darker where two lie over each other and in the folds
        c.shade[sy, sx] = np.where(hem, 1.0, 0.92 + 0.08 * np.clip(d / CORD_PX, 0, 1))
        hm = (Y - hem0) / max(HEM * NPX_V, 1e-6)
        c.shade[sy, sx][hem] *= (0.9 + 0.1 * np.sin(np.pi * np.clip(hm, 0, 1)))[hem]
        # the hem's stitching, two rows
        for f in (0.18, 0.82):
            line = hem & (np.abs(hm - f) * HEM * NPX_V < 0.5)
            c.shade[sy, sx][line] *= 1.25
        c.ao[sy, sx] = np.where(hem, 1.0, 0.88)
        # the skirt: a strip of dense fabric on the pad, bound at its top
        c.paint(x0, x0 + PANEL, 0, sk, mid=ID_NSKIRT, shade=1.0, ao=0.85)
        c.mul(x0, x0 + PANEL, sk - 0.015 * NPX_V, sk, 0.82)
        c.mul(x0, x0 + PANEL, 0, 0.02 * NPX_V, 0.80, ao=0.7)
        # bungee loops down to the frame every quarter run, as darker tabs
        for q in (0.125, 0.375, 0.625, 0.875):
            u = x0 + q * PANEL
            c.paint(u - 0.012 * NPX_U, u + 0.012 * NPX_U, 0, sk * 0.75, mid=ID_NSKIRT, shade=0.78)
    # the zip door in panel 1, beside its +X pole
    uc = 2 * PANEL - DOOR_FROM_POLE * NPX_U
    half = DOOR_W / 2.0 * NPX_U
    y0, y1 = sk - 2.0, DOOR_H * NPX_V
    # a narrow black webbing tape down the seam with the zip's grey teeth
    # along its middle and a small pull near its top: a seam beside the
    # pole, thinner than the pole and of no colour of its own
    c.paint(uc - half, uc + half, y0, y1, mid=ID_HEM, shade=1.0, ao=1.0)
    c.paint(uc - 0.003 * NPX_U, uc + 0.003 * NPX_U, y0, y1 - 0.02 * NPX_V, mid=ID_ZIP, shade=0.9)
    c.paint(uc - 0.008 * NPX_U, uc + 0.008 * NPX_U, y1 - 0.10 * NPX_V, y1 - 0.06 * NPX_V,
            mid=ID_ZIP, shade=1.3)                 # the pull
    c.shade *= 1.0 + 0.04 * atlas.noise(c, 63, 6.0)
    alpha = atlas.coverage(c, (ID_CORD, ID_HEM, ID_NSKIRT, ID_TRIM, ID_ZIP))
    w = weathering.Weather(c)
    w.grime(0.02)
    w.fade((ID_CORD, ID_HEM, ID_NSKIRT, ID_TRIM), amount=0.06, base=0.04)
    c.pad()
    return c, alpha


def export(out_dir, ss=atlas.SS):
    """The opaque albedo per variant, ORM and normal map; the net's RGBA
    cutout albedo per variant and its ORM. No emission: unlit."""
    c = paint(ss)
    cav = atlas.cavity(c, radius_px=1.0, depth_m=0.004)
    c.weather.dust(cav, (ID_PAD, ID_MAT), amount=0.12)
    rough = 0.03 * atlas.noise(c, 13, 6.0)
    maps = {"orm": atlas.orm(c, SURFACE, rough, 0.4 * cav), "normal": atlas.normal_map(c)}
    for v in VARIANTS:
        maps["albedo_" + v] = atlas.albedo(c, lut(v), grime=0.15 * cav)
    n, alpha = paint_net(ss)
    maps["cutout_orm"] = atlas.orm(n, NET_SURFACE, 0.03 * atlas.noise(n, 14, 4.0))
    for v in VARIANTS:
        maps["cutout_albedo_" + v] = atlas.cutout(atlas.albedo(n, net_lut(v)), alpha)
    os.makedirs(out_dir, exist_ok=True)
    return [atlas.save(arr, os.path.join(out_dir, "%s_%s.png" % (ASSET, key)))
            for key, arr in maps.items()]


def bilinear(a, f=4):
    """*a* sampled bilinearly (wrapping) at *f* points per texel and axis,
    as a GPU samples one mip level."""
    def axis(n):
        cc = (np.arange(n * f) + 0.5) / f - 0.5
        i0 = np.floor(cc).astype(int)
        return i0 % n, (i0 + 1) % n, cc - i0
    a0, a1, ty = axis(a.shape[0])
    b0, b1, tx = axis(a.shape[1])
    ty, tx = ty[:, None], tx[None, :]
    return (a[a0][:, b0] * (1 - ty) * (1 - tx) + a[a1][:, b0] * ty * (1 - tx)
            + a[a0][:, b1] * (1 - ty) * tx + a[a1][:, b1] * ty * tx)


def coverage_report(ss=atlas.SS, levels=6, cutoffs=(0.25, CUTOFF, 0.33, 0.5)):
    """The mesh's alpha-tested coverage down a box-filtered mip chain, per
    cutoff: the area kept where each level is sampled bilinearly, over the
    whole texture and over the mesh rows alone (between the skirt and the
    lowest hem), with the mesh's mean alpha."""
    _, alpha = paint_net(ss)
    r0 = int(math.ceil(NET_SKIRT * NPX_V)) + 8
    r1 = int((NET_H - SAG - HEM) * NPX_V) - 8
    rows = ["mean alpha %.3f, the mesh rows %d..%d %.3f; area kept per mip "
            "(whole texture / mesh rows)" % (alpha.mean(), r0, r1, alpha[r0:r1].mean())]
    for cut in cutoffs:
        cov = []
        for lv in range(levels + 1):
            b = 2 ** lv
            mm = alpha.reshape(NET // b, b, NET // b, b).mean(axis=(1, 3))
            kept = bilinear(mm) >= cut
            k0, k1 = r0 * 4 // b, r1 * 4 // b
            cov.append("%d:%.0f/%.0f" % (lv, 100.0 * kept.mean(), 100.0 * kept[k0:k1].mean()))
        rows.append("cutoff %.2f  %s" % (cut, " ".join(cov)))
    return rows


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "export":
        for p in export(os.path.join(HERE, "export")):
            print(p)
    elif len(sys.argv) > 1 and sys.argv[1] == "coverage":
        print("\n".join(coverage_report()))
    elif len(sys.argv) > 1 and sys.argv[1] == "layout":
        print(check_layout() or "layout ok")
    else:
        print(__doc__)
