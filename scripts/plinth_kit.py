# SPDX-License-Identifier: GPL-3.0-or-later

"""The plinth storey kits of props/plinth/ (CLAUDE.md, Props, Plinth storey
pieces): the contract's numbers, the shared atlas and its painters, the
solids, the checks and the facts of every piece of every kit.

A kit is the pieces of one style sharing one texture set; each piece is its
own asset, <kit>_<role>, laid edge to edge by the consumer as the base
storey under a building raised above a sloping street. Every kit has the
same meshes and UVs: what differs is its Kit (KITS), a panel finish painter,
a palette per variant, its surface table and, where it departs from the
first kit's, its window, door, garage and post painters (Kit's hooks).
Kits: kivijalka_betoni (grey cast concrete), kivijalka_tiili (facing
brick), kivijalka_graniitti (coursed rock-faced granite),
kivijalka_pesubetoni (exposed-aggregate precast elements),
kivijalka_kuitusementti (dark fibre-cement boards). Each piece's
build.py names only itself:

    import plinth_kit
    BUILD, build_all, facts = plinth_kit.piece_asset("kivijalka_betoni_wall_4", HERE)

Two steps rebuild a kit. The atlas (system Python with scipy and Pillow),
painted once per kit and written into each piece's export/ under its own
name:

    python3 scripts/plinth_kit.py export props/plinth/kivijalka_betoni_*

then each piece in Blender, which only reads the PNGs:

    blender --background --python props/plinth/<piece>/build.py

Frame, as exported (glTF): +Y up, +Z out of the wall, +X to the right of a
viewer facing it, metres, origin at the pivot. The mounting plane is z = 0
and nothing lies behind it. A panel's pivot is on that plane at the bottom
centre of its width, so it spans x -w/2..+w/2, y 0..h, z 0..depth; the
post's is at the bottom on the corner where two mounting planes meet, so it
spans x 0..0.120 and z 0..0.120. The build frame is Blender's, front toward
-Y: glTF (x, y, z) is Blender (x, -z, y).

Tiling. The consumer mixes the 4 m, 2 m and 1 m panels in any order along a
wall, stacks bands of them and stretches a wall's panels by one factor in x.
So every panel region of the atlas is a function of (u, v) in metres that
(a) wraps in v with the 3.000 m storey, its gutters carrying the band above
and below, and (b) is identical within JOIN_R0 of every joint: each noise is
a blend of the region's own field (period the region's width) and one field
shared by every region with a 1 m period, weighted to the shared one near
the panel edges (Surface.noise). wall_1 is the first metre of wall_4's
region and window_2 is window_4's region whole: window_4 and cellar_4 sample
a 2 m region twice, their fronts split at x = 0.

Pure Python at import, no bpy, numpy, scipy or Pillow at module level:
scripts/validate_asset.py imports it for the prop_plinth class. Painting
imports numpy and scipy inside the functions, the geometry bpy.
"""

import os
import re
import sys
import zlib

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

STOREY = 3.000                   # a band's full height, metres
MODULE = 1.000                   # panel widths are whole modules
TOL = 1e-3                       # sizes are exact to this, metres
DOOR_SILL = 0.600                # the street door's default sill
DOOR_SILL_MIN = 0.55             # and the lowest it may be
DOOR_LEAF_SPAN = 2.400           # the door piece is sill + this tall
RISER = 0.150                    # the door base's two risers, at its top
GARAGE_SILL = 0.300              # the garage's base
GARAGE_SLAB_TOP = 0.320          # its floor slab's top, door_floor.T over the sill
LEAF_Z_MAX = 0.110               # nothing visible of a door behind this z
REVEAL_FLOOR_Z_MIN = 0.02        # a window reveal's floor no nearer the plane
STRETCH = (0.92, 1.08)           # the consumer's x stretch of a wall's panels


class Role:
    """One row of the contract's role table.

    width, height: the piece's x and y extent, metres (the door's height is
    sill + DOOR_LEAF_SPAN, so its row states None). depth: (z min, z max) of
    the body. reach: the door's tread reach, its z max, or None. ceiling:
    triangles at most, no floor. glazed: True, False, or None where the kit
    decides (a street door's leaf may carry glass). door: the kind of the one
    doors entry its sidecar states (model_facts.DOOR_KINDS), or None for
    none; main: whether that entry is the main door. optional: a kit may
    leave the piece out. corner: the post's frame, x from 0 rather than
    centred.
    """

    __slots__ = ("name", "width", "height", "depth", "reach", "ceiling",
                 "glazed", "door", "main", "optional", "corner")

    def __init__(self, name, width, height, depth, ceiling, glazed=False,
                 reach=None, door=None, main=False, optional=False, corner=False):
        self.name, self.width, self.height = name, width, height
        self.depth, self.reach, self.ceiling = depth, reach, ceiling
        self.glazed, self.door, self.main = glazed, door, main
        self.optional, self.corner = optional, corner

    def __repr__(self):
        return "Role(%r)" % self.name


# CLAUDE.md, Props, Plinth storey pieces: seven pieces a kit, the garage
# optional. The windows' layouts ("about" sizes) are the solids' business.
ROLES = {r.name: r for r in (
    Role("wall_4", 4.000, STOREY, (0.0, 0.100), 12),
    Role("wall_1", 1.000, STOREY, (0.0, 0.100), 12),
    Role("window_4", 4.000, STOREY, (0.0, 0.100), 48, glazed=True),
    Role("window_2", 2.000, STOREY, (0.0, 0.100), 32, glazed=True),
    Role("cellar_4", 4.000, STOREY, (0.0, 0.100), 48, glazed=True),
    Role("door", 1.600, None, (0.0, 0.200), 100, glazed=None, reach=0.460,
         door="entrance", main=True),
    Role("post", 0.120, STOREY, (0.0, 0.120), 12, corner=True),
    Role("garage", 3.000, 2.700, (0.0, 0.200), 72, door="vehicle", optional=True),
)}
REQUIRED = tuple(n for n, r in ROLES.items() if not r.optional)
# Longest first, so a name matches the longest role suffix it ends with.
_BY_LENGTH = sorted(ROLES, key=len, reverse=True)
_KIT = re.compile(r"[a-z][a-z0-9]*(_[a-z0-9]+)*\Z")


def split_name(asset_name):
    """(kit, role) of a piece's asset name, <kit>_<role>: the longest role
    suffix it ends with, and a snake_case kit before it. Raises ValueError
    for a name that ends in no role or has no kit."""
    for role in _BY_LENGTH:
        if asset_name.endswith("_" + role):
            kit = asset_name[:-len(role) - 1]
            if not _KIT.match(kit):
                raise ValueError("%r: the kit %r before the role %r is not a "
                                 "snake_case name" % (asset_name, kit, role))
            return kit, role
    raise ValueError("%r is not a plinth piece's name, <kit>_<role>, with the "
                     "role one of %s" % (asset_name, ", ".join(ROLES)))


def role_of(role):
    """The Role for *role*, a name or a Role; ValueError for an unknown one."""
    if isinstance(role, Role):
        return role
    try:
        return ROLES[role]
    except KeyError:
        raise ValueError("unknown plinth role %r; the roles are %s"
                         % (role, ", ".join(ROLES))) from None


def height(role, sill=None):
    """The piece's y extent: the door's sill + DOOR_LEAF_SPAN (sill None:
    DOOR_SILL), the table's height otherwise. Raises ValueError for a sill
    under DOOR_SILL_MIN, or a sill given for another role."""
    r = role_of(role)
    if r.name != "door":
        if sill is not None:
            raise ValueError("only the door takes a sill, not %r" % r.name)
        return r.height
    sill = DOOR_SILL if sill is None else float(sill)
    if sill < DOOR_SILL_MIN - TOL:
        raise ValueError("the door's sill %.3f is under the %.2f minimum"
                         % (sill, DOOR_SILL_MIN))
    return sill + DOOR_LEAF_SPAN


def expected_bounds(role, sill=None):
    """([x, y, z] min, [x, y, z] max) of *role*'s piece in the exported
    glTF frame, relative to its pivot (the module docstring). The door's
    height is sill + DOOR_LEAF_SPAN and its z max its tread reach."""
    r = role_of(role)
    h = height(r, sill)
    zmax = r.reach if r.reach is not None else r.depth[1]
    if r.corner:
        return [0.0, 0.0, r.depth[0]], [r.width, h, zmax]
    return [-r.width / 2.0, 0.0, r.depth[0]], [r.width / 2.0, h, zmax]


def bounds_problems(role, bounds_min, bounds_max, sill=None):
    """Every way the bounds (min, max; [x, y, z], glTF frame) miss *role*'s
    expected_bounds() by more than TOL, as sentences; [] when they meet
    them. A sill the door cannot take is itself the problem."""
    try:
        lo, hi = expected_bounds(role, sill)
    except ValueError as exc:
        return [str(exc)]
    problems = []
    for key, want, got in (("min", lo, bounds_min), ("max", hi, bounds_max)):
        for axis, w, g in zip("xyz", want, got):
            if abs(g - w) > TOL:
                problems.append("%s %s is %.4f, the %s's is %.3f (%+.1f mm)"
                                % (axis, key, g, role_of(role).name, w,
                                   (g - w) * 1000.0))
    return problems


# =================================================================== layout
# The openings and solids, glTF frame, metres. Every kit has these meshes.
PANEL_D = 0.100                  # a panel's outer face

class Opening:
    """A window opening in a panel: *width* x (head - sill), its closing
    face (the frame plane) at z = *back*, its sheet sill falling *drop* from
    the frame to the panel's face. *karmi* is the painted outer frame,
    *sash* the casements' stiles and rails, *rail* the bottom rail, *mullion*
    the fixed post between the two lights (0: two casements meeting)."""

    def __init__(self, width, sill, head, back, drop, karmi, sash, rail, mullion):
        self.width, self.sill, self.head = width, sill, head
        self.back, self.drop = back, drop
        self.karmi, self.sash, self.rail, self.mullion = karmi, sash, rail, mullion

    @property
    def height(self):
        return self.head - self.sill

    def panes(self):
        """The two lights, (u0, u1, v0, v1) from the opening's lower left."""
        w, h = self.width, self.height
        mid = self.mullion / 2.0 if self.mullion else 0.004
        stile = 0.0 if self.mullion else 0.045       # meeting stiles
        a = self.karmi + self.sash
        b = w / 2.0 - mid - (self.sash if self.mullion else stile)
        v0, v1 = self.karmi + self.rail, h - self.karmi - self.sash
        return [(a, b, v0, v1), (w - b, w - a, v0, v1)]

    def sashes(self):
        """The two sash outlines, (u0, u1, v0, v1)."""
        w, h = self.width, self.height
        mid = self.mullion / 2.0 if self.mullion else 0.004
        k = self.karmi
        return [(k, w / 2.0 - mid, k, h - k), (w / 2.0 + mid, w - k, k, h - k)]


# Two casements meeting, the 1950s house's: 1.2 x 1.4, sill 0.90, head 2.30;
# a cellar light with a fixed post: 0.8 x 0.5, head 2.70.
WINDOW = Opening(1.20, 0.90, 2.30, back=0.030, drop=0.030, karmi=0.055,
                 sash=0.050, rail=0.070, mullion=0.0)
CELLAR = Opening(0.80, 2.20, 2.70, back=0.030, drop=0.025, karmi=0.050,
                 sash=0.040, rail=0.050, mullion=0.060)
OPENINGS = {"window_4": (WINDOW, (-1.0, 1.0)), "window_2": (WINDOW, (0.0,)),
            "cellar_4": (CELLAR, (-1.0, 1.0))}

# The street door: a cast surround standing proud of the panels to
# SURROUND_Z, the leaf set back to LEAF_Z, two treads out to the reach.
SURROUND_Z = 0.200
LEAF_Z = 0.110
TREAD = 0.130
DOOR_W = ROLES["door"].width
DOOR_OPEN = (1.10, 2.16)         # the opening in the surround over the sill
DOOR_LEAF = (1.00, 2.11)         # the leaf's clear size, in a 0.05 frame
BOARD = 0.100                    # the leaf's vertical boards
DOOR_LIGHT = (0.44, 0.36, 1.50)  # its glazed light: width, height, foot over the sill
# The garage: a sectional door in the same surround over its base.
GARAGE_W, GARAGE_H = ROLES["garage"].width, ROLES["garage"].height
GARAGE_OPEN = (2.50, 2.45)       # width, head height
GARAGE_DOOR_Z = 0.110
GARAGE_SECTIONS = 4
CASING = 0.090                   # the door's painted timber casing round its opening
CANOPY = (1.44, 0.08, 0.440)     # the door's flat cast canopy: width, thickness, reach z
CANOPY_FOOT = 2.280              # its underside over the sill
GARAGE_FRAME = 0.060             # the garage's painted steel frame on the surround
EDGE_LINE = 0.025                # a cast surround's shadow line, in from its outer edge
SILL_NOSE = 0.028                # a window sill's folded nose on the panel face, under the opening
SILL_EAR = 0.025                 # and how far it runs past the opening each side
# Where openings may be, whatever a kit makes them look like: a cellar
# light wholly in a panel's top 1.2 m, a full window's sill at 0.90 or
# higher, nothing that must be seen in a panel's bottom 0.30 m.
CELLAR_ZONE = STOREY - 1.20
WINDOW_SILL_MIN = 0.90
SEEN_FLOOR = 0.30
FLASH_H = 0.035                  # a top flashing's face, from the top down

# ---------------------------------------------------------------- the atlas
# V up, in pixels; one sheet holds a whole kit at 64 texels a metre:
#
#   rows   4 .. 196   wall (4 m, wall_4, wall_1), window (2 m), the door's
#                     side, the reveal strip, three flat patches
#   rows 204 .. 396   cellar (2 m), garage front, door front, steps, the
#                     garage's floor slab, the window sill
#
# Panel regions carry GUT px of their own continuation round them; every
# other region bleeds GUT px of its edge; region_problems() keeps 2 * GUT
# between any two.
ATLAS = 512
PPM = 64.0
GUT = 4
JOIN_R0, JOIN_R1 = 0.06, 0.40    # the shared field alone within R0 of a joint


def _rect(x, y, w_m, h_m):
    return (x, y, w_m * PPM, h_m * PPM)


STEPS_H = (DOOR_SILL - RISER) + TREAD + RISER + TREAD + (SURROUND_Z - LEAF_Z)
REGIONS = {
    "wall": _rect(4, 4, 4.0, STOREY),
    "window": _rect(268, 4, 2.0, STOREY),
    "door_side": _rect(404, 4, ROLES["door"].reach, DOOR_SILL + DOOR_LEAF_SPAN),
    "reveal": (442, 4, 8, 168),
    "blank": (458, 4, 8, 8),
    "flash": (474, 4, 8, 8),
    "cast": (490, 4, 8, 8),
    "cellar": _rect(4, 204, 2.0, STOREY),
    "garage": _rect(140, 204, GARAGE_W, GARAGE_H),
    "door_front": _rect(340, 204, DOOR_W, DOOR_LEAF_SPAN),
    "steps": _rect(340, 366, DOOR_W, STEPS_H),
    "floor": _rect(140, 385, GARAGE_OPEN[0], 0.02 + SURROUND_Z - GARAGE_DOOR_Z),
    "sill": _rect(140, 401, WINDOW.width, 0.1),
    "post": _rect(452, 204, ROLES["post"].width, STOREY),
    "lining": (468, 204, 8, 150),
    "soffit": (484, 204, 8, 8),
}
# Panel regions: (width in metres, joints in metres). Each wraps in u with
# its width; a joint is where a piece's edge samples it.
PANELS = {"wall": (4.0, (0.0, 1.0)), "window": (2.0, (0.0,)), "cellar": (2.0, (0.0,))}
# role -> the panel region its faces sample (a piece wider than its region
# splits its front at x = 0 and samples the region twice)
PANEL_OF = {"wall_4": "wall", "wall_1": "wall", "window_4": "window",
            "window_2": "window", "cellar_4": "cellar", "post": "wall"}

# material ids; a kit's palette colours them per variant
(ID_BLANK, ID_WALL, ID_FLASH, ID_CAST, ID_FRAME, ID_GLASS, ID_SILL, ID_DOOR,
 ID_HW, ID_GDOOR, ID_GFRAME, ID_FLOOR, ID_SEAL, ID_WALL2, ID_MORTAR) = range(15)
STEEL = (ID_FLASH, ID_SILL, ID_HW, ID_GFRAME)
SURFACE = {                       # (roughness, metallic) unless a kit says else
    ID_BLANK: (0.95, 0.0), ID_WALL: (0.93, 0.0), ID_WALL2: (0.93, 0.0),
    ID_FLASH: (0.52, 0.0), ID_CAST: (0.86, 0.0), ID_FRAME: (0.55, 0.0),
    ID_GLASS: (0.08, 0.0), ID_SILL: (0.42, 0.55), ID_DOOR: (0.58, 0.0),
    ID_HW: (0.42, 0.75), ID_GDOOR: (0.45, 0.0), ID_GFRAME: (0.55, 0.0),
    ID_FLOOR: (0.88, 0.0), ID_SEAL: (0.85, 0.0), ID_MORTAR: (0.94, 0.0),
}
CAST_ARRIS = 0.004               # a cast arris's rounding, metres of relief
ARRIS_W = 0.020                  # over this width


def check_layout():
    """What the numbers must keep true, as sentences; [] when sound."""
    import door_floor
    p = []
    for name, (op, centres) in OPENINGS.items():
        r = ROLES[name]
        if op.back < REVEAL_FLOOR_Z_MIN - 1e-9:
            p.append("%s: the reveal's floor at z %.3f is nearer the plane than %.2f"
                     % (name, op.back, REVEAL_FLOOR_Z_MIN))
        if not 0.0 < op.drop < op.sill:
            p.append("%s: the sill drop is out of range" % name)
        if op.head > STOREY - FLASH_H - 0.15:
            p.append("%s: the head runs into the top course" % name)
        for cx in centres:
            if cx - op.width / 2.0 < -r.width / 2.0 + 0.3 or cx + op.width / 2.0 > r.width / 2.0 - 0.3:
                p.append("%s: an opening is within 0.3 m of an edge" % name)
            local = cx - (-r.width / 2.0 if r.width <= 2.0 else (0.0 if cx > 0 else -r.width / 2.0))
            if abs(local - 1.0) > 1e-9:
                p.append("%s: an opening is not at its region's centre" % name)
        a, b, v0, v1 = op.panes()[0]
        if b - a < 0.15 or v1 - v0 < 0.15:
            p.append("%s: a light is too small" % name)
    p += opening_zone_problems()
    if DOOR_SILL + CANOPY_FOOT + CANOPY[1] > DOOR_SILL + DOOR_LEAF_SPAN - 1e-9:
        p.append("the door's canopy runs past the piece's top")
    if CANOPY[2] > ROLES["door"].reach + 1e-9:
        p.append("the door's canopy reaches past %.3f" % ROLES["door"].reach)
    if CANOPY_FOOT < DOOR_OPEN[1] + CASING + 0.01:
        p.append("the door's canopy sits on its casing")
    if CANOPY[0] > DOOR_W - 0.1 or CANOPY[0] < DOOR_OPEN[0] + 2 * CASING:
        p.append("the door's canopy is not between the casing's and the surround's width")
    if REGIONS["lining"][3] < PPM * max(DOOR_OPEN) or REGIONS["lining"][2] < PPM * (SURROUND_Z - LEAF_Z):
        p.append("the door's lining strip is smaller than its reveal")
    if LEAF_Z < LEAF_Z_MAX - 1e-9:
        p.append("the door leaf at z %.3f is behind %.3f" % (LEAF_Z, LEAF_Z_MAX))
    if GARAGE_DOOR_Z < LEAF_Z_MAX - 1e-9:
        p.append("the garage door at z %.3f is behind %.3f" % (GARAGE_DOOR_Z, LEAF_Z_MAX))
    if abs(SURROUND_Z + 2 * TREAD - ROLES["door"].reach) > 1e-9:
        p.append("the treads do not reach the door's %.3f" % ROLES["door"].reach)
    if DOOR_LEAF[0] + 0.1 > DOOR_OPEN[0] + 1e-9 or DOOR_LEAF[1] + 0.05 > DOOR_OPEN[1] + 1e-9:
        p.append("the leaf does not fit its frame")
    if DOOR_OPEN[1] > DOOR_LEAF_SPAN - 0.15:
        p.append("the door's head leaves under 0.15 m of surround")
    if not 2.0 <= DOOR_LEAF[1] <= 2.4:
        p.append("the door leaf is %.2f m, outside 2.0-2.4" % DOOR_LEAF[1])
    if abs(GARAGE_SILL + door_floor.T - GARAGE_SLAB_TOP) > 1e-9:
        p.append("the garage slab's top is not GARAGE_SLAB_TOP")
    if GARAGE_OPEN[1] > GARAGE_H - 0.15:
        p.append("the garage head leaves under 0.15 m of surround")
    floor = garage_floor()
    p += ["garage: " + s for s in door_floor.problems(
        floor, "the garage", (0.0, GARAGE_OPEN[0], 0.0, GARAGE_OPEN[1] - GARAGE_SILL),
        SURROUND_Z - GARAGE_DOOR_Z)]
    if REGIONS["reveal"][3] < PPM * max(GARAGE_OPEN[0], DOOR_OPEN[1], WINDOW.height + WINDOW.drop):
        p.append("the reveal strip is shorter than the longest reveal")
    if REGIONS["reveal"][2] < PPM * (SURROUND_Z - LEAF_Z) + 1:
        p.append("the reveal strip is narrower than the deepest reveal")
    if REGIONS["sill"][3] < PPM * 1.2 * (PANEL_D - WINDOW.back):
        p.append("the sill region is shallower than the sill")
    p += atlas_region_problems()
    return p


def opening_zone_problems():
    """Where openings may be (every kit, whatever they look like): cellar_4's
    wholly at y >= CELLAR_ZONE (the panel's top 1.2 m), window_4's and
    window_2's sills at y >= WINDOW_SILL_MIN, and nothing that must be seen
    (an opening, its reveal, its sill's nose) in a panel's bottom SEEN_FLOOR."""
    p = []
    for name, (op, _c) in OPENINGS.items():
        low = op.sill - op.drop - SILL_NOSE           # the lowest part that must be seen
        if name == "cellar_4" and low < CELLAR_ZONE - 1e-9:
            p.append("cellar_4: its lights reach down to %.3f, under %.2f" % (low, CELLAR_ZONE))
        if name in ("window_4", "window_2") and op.sill < WINDOW_SILL_MIN - 1e-9:
            p.append("%s: the sill %.3f is under %.2f" % (name, op.sill, WINDOW_SILL_MIN))
        if low < SEEN_FLOOR - 1e-9:
            p.append("%s: an opening reaches the panel's bottom %.2f m" % (name, SEEN_FLOOR))
    return p


def atlas_region_problems():
    sys.path.insert(0, HERE)
    import atlas
    return atlas.region_problems(REGIONS, ATLAS, edge=GUT, gap=2 * GUT)


def garage_floor():
    """The garage's door_floor.Floor, on its region."""
    import door_floor
    x, y, _, _ = REGIONS["floor"]
    return door_floor.Floor(x, y, GARAGE_OPEN[0], SURROUND_Z - GARAGE_DOOR_Z, PPM)


# ===================================================================== kits
# The shared regions a kit may paint its own way (Kit.parts); the defaults
# (PARTS) are bound once the painters below are defined.
PART_NAMES = ("reveal", "lining", "sill", "drip", "door_side", "steps")


class Kit:
    """One plinth kit: its name, its variants (name -> {id: sRGB}), the
    default, the panel finish painter wall(S) (S a Surface; it paints the
    finish and its top course and lays its weather), its surface table
    (overrides of SURFACE), whether the street door is glazed, and a line
    of era and material for the notes. Kits that differ only in colour
    share the painters, and so paint byte-identical ORM and normal maps.

    The painters of everything that is not the panel finish are hooks, each
    None for the first kit's (cast concrete surrounds, white casements):

        window(c, w, X0, Y0, op, kit)
                  one opening's closing face, *op* an Opening, its lower
                  left at atlas pixel (X0, Y0) inside its panel region; it
                  may also paint the panel round the opening (a head
                  flashing, a lintel). Default paint_window().
        door(c, w, cache, kit)
                  the street door's front region (surround, casing, frame,
                  leaf, light, hardware, canopy edge). Default
                  paint_door_front(), whose keywords (surround=, casing=,
                  leaf=, light=) build another kit's door from its parts.
        garage(c, w, cache, kit)
                  the garage's front region. Default paint_garage(),
                  keywords surround= and door=.
        post(c, w, cache, kit)
                  the corner post's region. Default paint_post().

    *dust* names the ids that gather dust in their cavities (maps()).

    *parts* replaces the painters of the small shared regions, by name
    (PARTS holds the defaults, the first kit's): "reveal" (c, cache), the
    window and garage reveal strip; "lining" (c, w), the street door's
    reveal; "sill" (c, w), the sloping window sill; "drip" (c, w, X0, Ys,
    Wpx), what is painted on the panel under each opening (default
    paint_sill_drip()); "door_side" (c, w, cache) and "steps" (c, w, cache),
    the street door's sides and its base and steps. *check* is a callable
    returning the kit's own layout problems as sentences, run with
    check_layout() before painting and building. *glass_base* is the
    base colour glazing.rooms() paints the panes from (None: its BASE)."""

    def __init__(self, name, variants, default_variant, wall, surface=None,
                 door_glazed=True, era="", window=None, door=None, garage=None,
                 post=None, dust=(ID_WALL, ID_CAST), parts=None, check=None,
                 glass_base=None):
        self.name, self.variants = name, variants
        self.default_variant, self.wall = default_variant, wall
        self.surface = {**SURFACE, **(surface or {})}
        self.door_glazed, self.era = door_glazed, era
        self.window, self.door, self.garage, self.post = window, door, garage, post
        self.dust = tuple(dust)
        self.parts = dict(parts or {})
        unknown = set(self.parts) - set(PART_NAMES)
        if unknown:
            raise ValueError("%s: unknown parts %s" % (name, ", ".join(sorted(unknown))))
        self.check = check
        self.glass_base = glass_base

    def part(self, name):
        """The painter of shared region *name* (PART_NAMES): the kit's own
        or the first kit's (PARTS)."""
        return self.parts.get(name) or PARTS[name]

    def problems(self):
        """check_layout() and the kit's own check, as sentences."""
        return check_layout() + (list(self.check()) if self.check else [])

    def lut(self, variant):
        import numpy as np
        t = np.zeros((256, 3), np.float32)
        for i, col in self.variants[variant].items():
            t[i] = col
        return t

    def lit(self, role):
        """Whether *role*'s piece carries glass and so an emission mask."""
        g = role_of(role).glazed
        return self.door_glazed if g is None else bool(g)


# ------------------------------------------------------ the panel surface
_NOISE = {}


def _periodic(seed, rows, cols, sx, sy):
    """Unit-variance Gaussian-blurred white noise, periodic over rows x cols
    samples (sigmas in samples)."""
    import numpy as np
    key = (seed, rows, cols, sx, sy)
    if key not in _NOISE:
        rs = np.random.RandomState(seed % 2147483647)
        white = rs.standard_normal((rows, cols)).astype(np.float32)
        fy = np.fft.fftfreq(rows)[:, None]
        fx = np.fft.rfftfreq(cols)[None, :]
        g = np.exp(-2.0 * np.pi ** 2 * ((fx * sx) ** 2 + (fy * sy) ** 2))
        out = np.fft.irfft2(np.fft.rfft2(white) * g, s=(rows, cols)).astype(np.float32)
        out -= out.mean()
        out /= max(float(out.std()), 1e-12)
        _NOISE[key] = out
    return _NOISE[key]


def _seed(*parts):
    return zlib.crc32("/".join(str(p) for p in parts).encode()) & 0x7FFFFFFF


class Surface:
    """A panel region being painted: every sample of the region and GUT px
    round it, with its (U, V) in metres, U wrapped by the region's width
    (so the side gutters hold the neighbour a joint meets) and V by the
    storey (the gutters below hold the top of the band under it, those
    above the foot of the band over it). noise() is the region's field
    blended into the field all regions share near the joints, so two edges
    that meet are the same texels."""

    def __init__(self, c, name):
        import numpy as np
        import atlas
        self.c, self.name = c, name
        x, y, w, h = REGIONS[name]
        self.width, joints = PANELS[name]
        self.sy, self.sx, Y, X = c.field(x - GUT, x + w + GUT, y - GUT, y + h + GUT)
        ss = c.ss
        self.rows = int(round(STOREY * PPM * ss))
        self.cols = int(round(w * ss))
        self.ecols = int(round(MODULE * PPM * ss))
        self.iu = np.floor(np.mod((X - x) * ss, self.cols)).astype(np.int64)
        self.iv = np.floor(np.mod((Y - y) * ss, self.rows)).astype(np.int64)
        self.U = (self.iu + 0.5) / (ss * PPM)
        self.V = (self.iv + 0.5) / (ss * PPM)
        d = np.full(self.U.shape, np.inf, np.float32)
        for j in joints:
            dd = np.abs(self.U - j)
            d = np.minimum(d, np.minimum(dd, self.width - dd))
        self.wj = (1.0 - atlas.smoothstep(JOIN_R0, JOIN_R1, d)).astype(np.float32)
        self.shape = self.U.shape

    def noise(self, key, sx, sy=None, fade=False):
        """Unit-variance noise, sigmas in pixels, tiled as the class says.

        fade=True is for a field whose x scale is near the module's: the
        shared field would be nearly constant across x, so every joint
        would show the same vertical profile and the module grid with it.
        Such a field instead fades to its mean (zero) toward the joints."""
        import numpy as np
        sy = sx if sy is None else sy
        ss = self.c.ss
        g = _periodic(_seed(self.name, key), self.rows, self.cols, sx * ss, sy * ss)
        a = g[self.iv, self.iu]
        w = self.wj
        if fade:
            return a * (1.0 - w)
        e = _periodic(_seed("joint", key), self.rows, self.ecols, sx * ss, sy * ss)
        b = e[self.iv, self.iu % self.ecols]
        return (a * (1.0 - w) + b * w) / np.sqrt((1.0 - w) ** 2 + w ** 2)

    def put(self, mid=None, shade=None, ao=None, height=None, rough=None):
        c = self.c
        for arr, val in ((c.mid, mid), (c.shade, shade), (c.ao, ao), (c.height, height),
                         (c.rough_var, rough)):
            if val is not None:
                arr[self.sy, self.sx] = val

    def weather(self, field, value):
        self.c.weather.f[field][self.sy, self.sx] += value


# ------------------------------------------------------- kit 1: betoni
# Cast concrete with a thin slammed finish (a brushed cement slurry), the
# Finnish house plinth of the 1940s-60s: pour lines showing through, a dark
# sheet flashing at the top.
BETONI_LIFTS = (0.31, 0.87, 1.44, 1.99, 2.53)          # pour lines over the band's foot
BETONI_TONE = (1.000, 0.925, 1.050, 0.950, 1.035, 0.960)  # each lift's own tone
BETONI_STEP = (0.0, -0.0016, 0.0006, -0.0012, 0.0008, -0.0006)  # each lift's face, metres
FLASH_RELIEF = 0.008             # the flashing's face stands this far proud


def betoni_wall(S):
    import numpy as np
    from atlas import smoothstep
    U, V = S.U, S.V
    wob = 0.006 * S.noise("wobble", 24.0, 4000.0)
    Vp = V + wob
    lifts = np.asarray(BETONI_LIFTS, np.float32)
    # each pour line's strength wanders along it: a slight step, never a ruled line
    broken = 0.35 + 0.65 * smoothstep(-1.1, 1.1, S.noise("linebreak", 9.0, 1.5))
    tone = np.full(V.shape, BETONI_TONE[0], np.float32)
    step = np.full(V.shape, BETONI_STEP[0], np.float32)
    line = np.zeros(V.shape, np.float32)
    skin = np.zeros(V.shape, np.float32)
    for i, L in enumerate(BETONI_LIFTS):
        t = smoothstep(L - 0.006, L + 0.006, Vp)
        tone += (BETONI_TONE[i + 1] - BETONI_TONE[i]) * t
        step += (BETONI_STEP[i + 1] - BETONI_STEP[i]) * t * broken
        line = np.maximum(line, np.exp(-((Vp - L) / 0.010) ** 2) * broken)
        # laitance: a paler, smoother skin just over each line
        skin = np.maximum(skin, np.exp(-np.clip(Vp - L, 0.0, None) / 0.06) * (Vp > L))
    mottle = S.noise("mottle", 9.0)
    cloud = S.noise("cloud", 40.0, fade=True)
    brush = S.noise("brush", 9.0, 0.6)          # the brush dragged along the wall
    drag = S.noise("drag", 20.0, 1.2)
    grain = S.noise("grain", 0.6)
    pits = smoothstep(1.8, 2.6, S.noise("pits", 0.55))
    # the slurry was slammed on by hand: soft patches a little thicker or thinner
    patch = smoothstep(-0.9, 0.9, S.noise("patch", 16.0, 11.0, fade=True)) - 0.5
    shade = (tone * (1.0 - 0.20 * line) * (1.0 + 0.04 * skin)
             * (1.0 + 0.05 * mottle + 0.04 * cloud + 0.05 * brush + 0.03 * drag
                + 0.035 * grain)
             * (1.0 + 0.06 * patch) * (1.0 - 0.25 * pits))
    height = (step + 0.00035 * grain + 0.00060 * brush + 0.0003 * drag
              - 0.0010 * line - 0.0010 * pits + 0.0003 * skin)
    ao = 1.0 - 0.14 * line - 0.15 * pits
    rough = 0.03 * mottle - 0.05 * skin - 0.03 * patch
    # the flashing and its shadow line
    top = STOREY - FLASH_H
    fl = V >= top
    under = np.clip(top - V, 0.0, None)
    shadow = np.exp(-under / 0.011)
    drip = np.clip((V - top) / (0.7 / PPM), 0.0, 1.0)
    sheet = S.noise("sheet", 40.0, 1.0, fade=True)
    mid = np.where(fl, ID_FLASH, ID_WALL).astype(np.uint8)
    shade = np.where(fl, (0.86 + 0.14 * drip) * (1.0 + 0.03 * sheet), shade * (1.0 - 0.38 * shadow))
    ao = np.where(fl, 1.0, ao * (1.0 - 0.32 * shadow))
    height = np.where(fl, FLASH_RELIEF * drip, height)
    rough = np.where(fl, 0.03 * sheet, rough)
    S.put(mid, shade.astype(np.float32), ao.astype(np.float32),
          height.astype(np.float32), rough.astype(np.float32))
    # weather, the catalog's moderate level: grime, specks, a dark band and
    # runs under the flashing's drip edge, rain wash, lime bloom; nothing
    # that follows the ground
    blotch = smoothstep(-1.5, 1.5, S.noise("blotch", 24.0, fade=True))
    runs = smoothstep(0.2, 1.4, S.noise("runs", 0.8, 30.0))
    long_ = smoothstep(0.4, 1.8, S.noise("longruns", 1.0, 70.0))
    D = 0.045 + 0.07 * blotch + 0.12 * smoothstep(1.3, 2.2, S.noise("speck", 1.2))
    D = D + np.where(fl, 0.0, 0.10 * np.exp(-under / 0.05)
                     + 0.30 * runs * np.exp(-under / 0.45)
                     + 0.12 * long_ * np.exp(-under / 1.2))
    D = np.where(fl, 0.06 + 0.06 * blotch, D)
    F = np.where(fl, 0.06 + 0.06 * blotch,
                 0.10 * smoothstep(0.4, 1.6, S.noise("bloom", 8.0, 6.0))
                 + 0.06 * smoothstep(1.4, 2.4, S.noise("limespeck", 1.0)))
    W = np.where(fl, 0.0, 0.022 * S.noise("wash", 1.5, 40.0))
    S.weather("D", D.astype(np.float32))
    S.weather("F", F.astype(np.float32))
    S.weather("W", W.astype(np.float32))


BETONI_PALETTE = {
    ID_BLANK: (52, 52, 52), ID_WALL: (124, 123, 119), ID_WALL2: (124, 123, 119),
    ID_FLASH: (58, 60, 61), ID_CAST: (139, 138, 133), ID_FRAME: (206, 204, 196),
    ID_GLASS: (50, 54, 57), ID_SILL: (128, 130, 128), ID_DOOR: (50, 70, 57),
    ID_HW: (46, 45, 43), ID_GDOOR: (198, 198, 192), ID_GFRAME: (82, 84, 84),
    ID_FLOOR: (132, 130, 124), ID_SEAL: (36, 36, 35),
}

# ------------------------------------------------------- kit 2: tiili
# Facing brick carried to the ground, the Finnish terrace, block and shop
# base of the 1950s-80s: the catalog's brick (scripts/brickwork.py, a
# 0.25 m stretcher on a 0.078125 m course) in stretcher bond, recessed grey
# joints; 37 courses and, in the 0.109 m left, a cast concrete band (the
# floor slab's edge) under a narrow dark sheet flashing. Openings in the
# brick without surrounds: painted timber casements under a sheet head
# flashing (the lintel is hidden behind it) over a sheet sill; the door and
# garage in plain cast surrounds, a flush steel door and an up-and-over
# garage door.
TIILI_COURSES = 37               # whole courses in a band, under the top course
TIILI_FLASH = 0.030              # the top flashing's face; the concrete band under it
TIILI_SLIVER = 0.06              # a cut brick at a jamb shorter than this joins its neighbour
TIILI_ARRIS = 0.0015             # a brick's edge rounds down this much
TIILI_TONE = (0.92, 0.16)        # a brick's shade: low + span * its hash
TIILI_DARK = 0.14                # the share of bricks on the darker id
TIILI_LIGHT = (0.22, 0.60, 1.25)  # the steel door's wired-glass light: w, h, foot over the sill


def _region_openings(name):
    """(u0, u1, v0, v1) of the openings in panel region *name*, metres:
    the hole in the panel's face, from its sheet sill's foot to its head."""
    op = {"window": WINDOW, "cellar": CELLAR}.get(name)
    if op is None:
        return []
    return [(1.0 - op.width / 2.0, 1.0 + op.width / 2.0, op.sill - op.drop, op.head)]


def _tiili_top(V, cast_n, sheet_n):
    """The top course over the brick: a mortar bed, the cast concrete band
    and the flashing over it. Returns (band, flash, under, shade, height,
    ao): masks of the band and the flashing, metres under the flashing's
    drip, and the top course's channels where the masks say."""
    import numpy as np
    import brickwork
    C, jw = brickwork.COURSE, brickwork.JOINT / PPM
    top = TIILI_COURSES * C
    ftop = STOREY - TIILI_FLASH
    bed = (V >= top) & (V < top + jw)
    band = (V >= top + jw) & (V < ftop)
    flash = V >= ftop
    under = np.clip(ftop - V, 0.0, None)
    shadow = np.exp(-under / 0.011)
    drip = np.clip((V - ftop) / (0.7 / PPM), 0.0, 1.0)
    edge = np.minimum(V - (top + jw), ftop - V)
    arris = CAST_ARRIS * np.clip(edge / 0.010, 0.0, 1.0)
    shade = np.where(flash, (0.86 + 0.14 * drip) * (1.0 + 0.03 * sheet_n),
                     np.where(bed, 0.94, (1.0 + 0.035 * cast_n) * (1.0 - 0.38 * shadow)))
    height = np.where(flash, brickwork.BRICK_FACE + FLASH_RELIEF * drip,
                      np.where(bed, 0.0, brickwork.BRICK_FACE - CAST_ARRIS + arris))
    ao = np.where(flash, 1.0, np.where(bed, 0.80, 1.0 - 0.32 * shadow))
    return bed, band, flash, under, shade, height, ao


def tiili_wall(S):
    """Kit 2's panel finish: stretcher bond on (U, V) in metres, course r
    from the band's foot, odd courses shifted half a brick, so every joint
    (U a whole metre) is a perpend in even courses and the middle of a
    brick in odd ones. A brick's tone and its darker id are hashed from its
    index and course; one that straddles a joint (or wraps the region)
    takes the tone of its course alone, the same at every joint of every
    region, so it matches across any panel edge. Cut bricks at a window's
    jambs shorter than TIILI_SLIVER join their neighbour, as a mason cuts
    them. Over course 37 the top course (_tiili_top())."""
    import numpy as np
    import brickwork
    from atlas import smoothstep, hash_unit
    C, L = brickwork.COURSE, brickwork.BRICK_L
    jw = brickwork.JOINT / PPM
    U, V = S.U, S.V
    top = TIILI_COURSES * C
    r = np.minimum(np.floor(V / C), TIILI_COURSES - 1).astype(np.int64)
    off = (r % 2) * (L / 2.0)
    b = np.floor((U - off) / L).astype(np.int64)
    p = off + b * L                                    # the brick's left perpend
    q = p + L                                          # and the next one
    # the straddlers: a brick whose span holds a joint (the wrap included)
    centre = p + L / 2.0
    dj = np.full(U.shape, np.inf)
    for j in PANELS[S.name][1] + (S.width,):
        dj = np.minimum(dj, np.abs(centre - j))
    straddle = dj < L / 2.0 - 1e-6

    def removed(pp):
        out = np.zeros(U.shape, bool)
        for u0, u1, v0, v1 in _region_openings(S.name):
            rows = (r * C < v1) & ((r + 1) * C > v0)
            out |= rows & (((u0 - pp) > 1e-6) & ((u0 - pp) < TIILI_SLIVER)
                           | ((pp - u1) > 1e-6) & ((pp - u1) < TIILI_SLIVER))
        return out
    lrem, rrem = removed(p), removed(q)
    bid = np.where(lrem, b - 1, b)
    p = np.where(lrem, p - L, p)
    q = np.where(rrem, q + L, q)
    nb = int(round(S.width / L))
    ly = V - r * C
    lx = U - p
    bed = ly < jw
    perp = lx < jw
    joint = bed | perp
    t = np.where(straddle, hash_unit(r, 9001), hash_unit(bid % nb, r, _seed(S.name, "tone") % 9973))
    dark = np.where(straddle, hash_unit(r, 9002) < TIILI_DARK,
                    hash_unit(bid % nb, r, _seed(S.name, "dark") % 9973) < TIILI_DARK)
    d = np.minimum(np.minimum(lx - jw, q - U), np.minimum(ly - jw, C - ly))
    ar = np.clip(d / (0.5 / PPM), 0.0, 1.0)
    face = brickwork.BRICK_FACE - TIILI_ARRIS * (1.0 - np.sqrt(1.0 - (1.0 - ar) ** 2))
    drag = S.noise("drag", 5.0, 0.35)              # the wire's drag along the face
    grain = S.noise("grain", 0.5)
    pits = smoothstep(1.9, 2.7, S.noise("pits", 0.45))
    cloud = S.noise("cloud", 40.0, fade=True)      # brick batches, broad and faint
    mortar = S.noise("mortar", 1.0)
    tone = (TIILI_TONE[0] + TIILI_TONE[1] * t) * (1.0 + 0.03 * drag + 0.03 * grain + 0.025 * cloud)
    shade = np.where(joint, 0.94 * (1.0 + 0.04 * mortar), tone * (1.0 - 0.22 * pits))
    height = np.where(joint, 0.0, face + 0.0003 * drag - 0.0008 * pits)
    ao = np.where(joint, 0.80, 1.0 - 0.15 * pits)
    rough = np.where(joint, 0.0, 0.02 * drag)
    mid = np.where(joint, ID_MORTAR, np.where(dark, ID_WALL2, ID_WALL)).astype(np.uint8)
    # the top course
    tb, band, fl, under, ts, th, ta = _tiili_top(V, S.noise("castmottle", 9.0),
                                                 S.noise("sheet", 40.0, 1.0, fade=True))
    above = V >= top
    mid = np.where(fl, ID_FLASH, np.where(band, ID_CAST, np.where(tb, ID_MORTAR, mid)))
    shade = np.where(above, ts, shade)
    height = np.where(above, th, height)
    ao = np.where(above, ta, ao)
    rough = np.where(above, np.where(fl, 0.03 * S.noise("sheet", 40.0, 1.0, fade=True), -0.04),
                     rough)
    S.put(mid.astype(np.uint8), shade.astype(np.float32), ao.astype(np.float32),
          height.astype(np.float32), rough.astype(np.float32))
    # weather, the catalog's moderate level: a soot film and specks, a dark
    # band and runs under the flashing and the band, light efflorescence in
    # patches and in the joints; nothing that follows the ground
    blotch = smoothstep(-1.5, 1.5, S.noise("blotch", 24.0, fade=True))
    runs = smoothstep(0.2, 1.4, S.noise("runs", 0.8, 30.0))
    long_ = smoothstep(0.4, 1.8, S.noise("longruns", 1.0, 70.0))
    ub = np.clip(top - V, 0.0, None)                   # metres under the band
    D = (0.04 + 0.06 * blotch + 0.10 * smoothstep(1.3, 2.2, S.noise("speck", 1.2))
         + np.where(above, 0.0, 0.08 * np.exp(-ub / 0.05)
                    + 0.24 * runs * np.exp(-ub / 0.45) + 0.10 * long_ * np.exp(-ub / 1.2)))
    D = np.where(fl, 0.06 + 0.06 * blotch, np.where(band, 0.05 + 0.05 * blotch
                                                    + 0.10 * np.exp(-under / 0.02), D))
    salt = smoothstep(0.5, 1.6, S.noise("bloom", 8.0, 6.0))
    F = np.where(fl, 0.05 * blotch,
                 0.07 * salt + np.where(joint & ~above, 0.06 + 0.06 * salt, 0.0)
                 + np.where(above, 0.0, 0.10 * smoothstep(0.6, 1.6, S.noise("saltruns", 0.9, 20.0))
                            * np.exp(-ub / 0.30)))
    W = np.where(fl, 0.0, 0.02 * S.noise("wash", 1.5, 40.0))
    S.weather("D", D.astype(np.float32))
    S.weather("F", F.astype(np.float32))
    S.weather("W", W.astype(np.float32))


def tiili_window(c, w, X0, Y0, op, kit=None):
    """Kit 2's openings: the first kit's painted casements (paint_window())
    under a sheet head flashing on the brick face, from the head to the
    next bed joint (the head falls inside a course; the flashing covers
    the cut course and the steel lintel behind it), as wide as the sill
    with its ears; runs from its drip ends."""
    import numpy as np
    import brickwork
    paint_window(c, w, X0, Y0, op, kit)
    C = brickwork.COURSE
    y = Y0 - op.sill * PPM                             # the region's foot
    Yh = Y0 + op.height * PPM
    Yt = y + np.ceil(op.head / C - 1e-9) * C * PPM
    xa, xb = X0 - SILL_EAR * PPM, X0 + (op.width + SILL_EAR) * PPM
    sy, sx, Y, X = c.field(xa, xb, Yh, Yt)
    t = (Y - Yh) / (Yt - Yh)                           # 0 at the drip, 1 at the top
    c.mid[sy, sx] = ID_SILL
    c.shade[sy, sx] = np.where(t < 0.18, 0.78, np.where(t > 0.85, 1.06, 0.97))
    c.ao[sy, sx] = 1.0
    c.height[sy, sx] = brickwork.BRICK_FACE + 0.002 + 0.002 * np.clip(t * 3.0, 0.0, 1.0)
    c.rough_var[sy, sx] = 0.0
    w.add("D", xa, xb, Yh, Yt, lambda Yy, Xx, nz: 0.08 + 0.08 * nz("blotch"), (ID_SILL,))
    for ex in (xa + 0.012 * PPM, xb - 0.012 * PPM):
        w.add("D", ex - 4, ex + 4, Yh - 0.25 * PPM, Yh,
              (lambda ex: lambda Yy, Xx, nz: 0.14 * np.exp(-((Xx - ex) / 1.2) ** 2)
               * np.exp(-(Yh - Yy) / (0.10 * PPM)))(ex), (ID_WALL, ID_WALL2, ID_MORTAR))


def tiili_post(c, w, cache=None, kit=None):
    """Kit 2's corner post, faced in the panels' brick: one brick end a
    course on each face (the post is a header wide), the panels' bed
    joints, a perpend at the mounting plane in odd courses where the
    corner brick's return meets the panel's, the corner arris rounded; the
    top course wraps over it. Both faces sample the same texels, so the
    post is symmetric about its diagonal."""
    import numpy as np
    import brickwork
    from atlas import smoothstep, hash_unit
    x, y, wd, hd = REGIONS["post"]
    sy, sx, Y, X = c.field(x - GUT, x + wd + GUT, y - GUT, y + hd + GUT)
    ss = c.ss
    rows, cols = int(round(STOREY * PPM * ss)), 16 * ss
    iv = np.floor(np.mod((Y - y) * ss, rows)).astype(np.int64)
    iu = np.floor(np.mod((X - x) * ss, cols)).astype(np.int64)
    V = (iv + 0.5) / (ss * PPM)
    Wp = ROLES["post"].width
    U = np.clip((X - x) / PPM, 0.0, Wp)
    C, jw = brickwork.COURSE, brickwork.JOINT / PPM

    def nz(seed, sxp, syp):
        return _periodic(_seed("tiili_post", seed), rows, cols, sxp * ss, syp * ss)[iv, iu]
    top = TIILI_COURSES * C
    r = np.minimum(np.floor(V / C), TIILI_COURSES - 1).astype(np.int64)
    ly = V - r * C
    bed = ly < jw
    perp = (r % 2 == 1) & (U < jw)
    joint = bed | perp
    t = hash_unit(r, 9101)
    dark = hash_unit(r, 9102) < TIILI_DARK
    corner = Wp - U                                   # metres to the arris
    d = np.minimum(np.minimum(np.where(r % 2 == 1, U - jw, 1.0), corner),
                   np.minimum(ly - jw, C - ly))
    ar = np.clip(d / (0.5 / PPM), 0.0, 1.0)
    face = brickwork.BRICK_FACE - TIILI_ARRIS * (1.0 - np.sqrt(1.0 - (1.0 - ar) ** 2))
    face = face - 0.002 * np.exp(-corner / 0.006)      # the corner worn round
    drag, grain = nz(1, 5.0, 0.35), nz(2, 0.5, 0.5)
    pits = smoothstep(1.9, 2.7, nz(3, 0.45, 0.45))
    shade = np.where(joint, 0.94 * (1.0 + 0.04 * nz(4, 1.0, 1.0)),
                     (TIILI_TONE[0] + TIILI_TONE[1] * t) * (1.0 + 0.03 * drag + 0.03 * grain)
                     * (1.0 - 0.22 * pits))
    height = np.where(joint, 0.0, face + 0.0003 * drag - 0.0008 * pits)
    ao = np.where(joint, 0.80, 1.0 - 0.15 * pits) * (1.0 - 0.10 * np.exp(-corner / 0.004))
    mid = np.where(joint, ID_MORTAR, np.where(dark, ID_WALL2, ID_WALL))
    tb, band, fl, under, ts, th, ta = _tiili_top(V, nz(5, 9.0, 9.0), nz(6, 40.0, 1.0))
    above = V >= top
    mid = np.where(fl, ID_FLASH, np.where(band, ID_CAST, np.where(tb, ID_MORTAR, mid)))
    c.mid[sy, sx] = mid.astype(np.uint8)
    c.shade[sy, sx] = np.where(above, ts, shade)
    c.height[sy, sx] = np.where(above, th, height)
    c.ao[sy, sx] = np.where(above, ta, ao)
    c.rough_var[sy, sx] = np.where(above, np.where(fl, 0.0, -0.04), np.where(joint, 0.0, 0.02 * drag))
    ub = np.clip(top - V, 0.0, None)
    streak = nz(7, 0.8, 30.0)
    D = (0.04 + 0.05 * smoothstep(-1.5, 1.5, nz(8, 24.0, 24.0))
         + np.where(above, 0.0, 0.08 * np.exp(-ub / 0.05)
                    + 0.22 * smoothstep(0.3, 1.5, streak) * np.exp(-ub / 0.6)))
    c.weather.f["D"][sy, sx] += D.astype(np.float32)
    c.weather.f["F"][sy, sx] += np.where(fl, 0.0, 0.06 * smoothstep(0.5, 1.6, nz(9, 8.0, 6.0))
                                         + np.where(joint, 0.06, 0.0)).astype(np.float32)
    c.weather.f["W"][sy, sx] += np.where(fl, 0.0, 0.02 * streak).astype(np.float32)


def tiili_door(c, w, cache, kit):
    """Kit 2's street door: a flush painted steel leaf with a small
    wired-glass light in the first kit's cast surround, no timber casing."""
    paint_door_front(c, w, cache, kit, casing=0.0, leaf=flush_leaf, light=TIILI_LIGHT)


def tiili_garage(c, w, cache, kit):
    """Kit 2's garage: an up-and-over door in the first kit's cast surround."""
    paint_garage(c, w, cache, kit, door=upandover_door)


# The catalog's brick (scripts/boundary_wall.py, the plant and the walls
# round it) and its mortar; the fixed colours round them per brick: white
# casements and sheet on red and brown brick, dark brown on yellow (the
# 1970s yellow brick's own), the steel door in a muted paint, the garage
# door brown or, on brown brick, white.
TIILI_FIXED = {
    ID_BLANK: (52, 52, 52), ID_FLASH: (58, 60, 61), ID_CAST: (150, 148, 142),
    ID_GLASS: (50, 54, 57), ID_HW: (46, 45, 43), ID_GFRAME: (82, 84, 84),
    ID_FLOOR: (132, 130, 124), ID_SEAL: (36, 36, 35),
}
TIILI_WHITE = {ID_FRAME: (206, 204, 196), ID_SILL: (178, 178, 172)}
TIILI_BROWN = {ID_FRAME: (84, 61, 47), ID_SILL: (78, 58, 46)}
TIILI_PALETTES = {
    "red_brick": {**TIILI_FIXED, **TIILI_WHITE,
        ID_WALL: (114, 73, 62), ID_WALL2: (90, 59, 51), ID_MORTAR: (125, 123, 118),
        ID_DOOR: (62, 74, 84), ID_GDOOR: (86, 64, 50)},
    "yellow_brick": {**TIILI_FIXED, **TIILI_BROWN,
        ID_WALL: (188, 166, 122), ID_WALL2: (164, 142, 104), ID_MORTAR: (160, 156, 148),
        ID_DOOR: (104, 56, 44), ID_GDOOR: (86, 64, 50)},
    "brown_brick": {**TIILI_FIXED, **TIILI_WHITE,
        ID_WALL: (80, 59, 57), ID_WALL2: (62, 46, 45), ID_MORTAR: (108, 106, 102),
        ID_DOOR: (60, 68, 76), ID_GDOOR: (196, 194, 186)},
}
TIILI_SURFACE = {ID_WALL: (0.84, 0.0), ID_WALL2: (0.82, 0.0), ID_MORTAR: (0.94, 0.0),
                 ID_SILL: (0.45, 0.0), ID_DOOR: (0.45, 0.0)}

# ------------------------------------------------------ kit 3: graniitti
# Coursed rock-faced (lohkopinta) granite ashlar, the Finnish town base of
# about 1880-1930: split blocks in regular courses, each face bulging from a
# drafted margin, in wide flush light grey pointing; a dressed (bush-
# hammered) cap course as the water table; openings with dressed lintel and
# sill stones and dressed block ends for jambs, cream cross windows, iron-
# barred cellar lights under the cap, a boarded door and boarded carriage
# doors with strap hinges in dressed granite surrounds.
#
# Courses. The shared meshes fix the openings: a window's sill face at 0.870
# and head at 2.300, a cellar light's head at 2.700. So bed joints lie at
# each (GR_BEDS): two courses under the sill course, the sill course (its
# stone under each window), five window courses, the lintel course (0.400:
# the windows' lintels), and the 0.300 cap from 2.700 (the cellar lights'
# lintels are cap stones).
#
# Joints. Every course has one stone across every panel joint (a
# straddler: its ends a and b metres either side of the joint, the same at
# every joint of every region, GR_JOINTS), so blocks run unbroken across any
# panel edge; between the straddlers each region lays its own lengths. A
# window cuts the straddlers of its courses at its jambs (they are 0.40 m
# from the edge), so their ends either lie inside the opening or leave a
# whole block before the jamb; the sill, lintel and cap courses take
# shorter straddlers (wall_1 shows the stone between them). graniitti_
# problems() holds all of this, the stagger between courses and the block
# lengths.
GR_BEDS = (0.000, 0.320, 0.620, 0.870, 1.160, 1.444, 1.740, 2.016, 2.300, 2.700)
GR_CAP = len(GR_BEDS) - 1        # the dressed cap course, from 2.700 to the band's top
GR_SILL_C, GR_CSILL_C, GR_LINTEL_C = 2, 7, 8
# vertical joints per region and course, metres along the region (each
# region wraps with its width: the last block runs on into the first)
GR_JOINTS = {
    "wall": ((0.68, 1.68, 2.86, 3.68), (0.50, 1.50, 2.30, 3.50),
             (0.25, 0.75, 1.25, 2.10, 2.90, 3.75), (0.42, 1.42, 2.55, 3.42),
             (0.59, 1.59, 2.75, 3.59), (0.10, 1.10, 2.25, 3.10), (0.90, 1.90, 2.75, 3.90),
             (0.50, 1.50, 2.30, 3.50), (0.25, 0.75, 1.25, 2.05, 3.00, 3.75),
             (0.45, 0.90, 1.45, 2.60, 3.90)),
    "window": ((0.68, 1.68), (0.50, 1.50), (0.25, 1.75), (0.42, 1.42), (0.59, 1.59),
               (0.10, 1.10), (0.90, 1.90), (0.50, 1.50), (0.25, 1.75), (0.45, 1.90)),
    "cellar": ((0.68, 1.68), (0.50, 1.50), (0.25, 1.15, 1.75), (0.42, 1.42), (0.59, 1.59),
               (0.10, 1.10), (0.90, 1.90), (0.50, 1.50), (0.25, 1.75), (0.45, 1.90)),
}
# courses whose stone over the region's centre (u = 1.0) is dressed: the
# window's sill and lintel, the cellar light's sill stone (the light is cut
# into its top); every cap stone is dressed, the cellar light's lintel too
GR_DRESSED = {"window": (GR_SILL_C, GR_LINTEL_C), "cellar": (GR_CSILL_C,)}
GR_JW = 0.018                    # the pointing's width
GR_JAMB = 0.10                   # a block's dressed return beside an opening
GR_MARGIN = (0.012, 0.030)       # a split face's drafted margin, its width range
GR_FACE = 0.006                  # the margin's face over the pointing, metres of relief
GR_BULGE = (0.014, 0.026)        # the split face's rise over the margin, by block
GR_DRESS = 0.008                 # a dressed stone's face over the pointing
GR_LEN = (0.38, 1.25)            # a whole split block's length
GR_CUT_MIN = 0.25                # what an opening may leave of a block
GR_CAP_LEN = (0.40, 1.60)        # a cap stone's
GR_STAGGER = 0.15                # vertical joints of neighbouring courses at least this apart
GR_EAR = 0.10                    # a sill or lintel stone past each jamb, at least
GR_TONE = (0.88, 0.24)           # a block's shade: low + span * its hash
GR_TONE_S = (0.95, 0.10)         # a straddler's, kept near the middle
ID_GR_DARK = 15                  # the darker blue-grey blocks
# The warm (ID_WALL2) and dark (ID_GR_DARK) blocks, by region, (course,
# the block's first joint): placed, not hashed, and only in the 4 m wall
# region's 1-4 m, never two touching. A 2 m region repeats under every
# window and cellar light, so an odd stone there would make a row or a
# column of them along a wall; and wall_1 (the first metre) stays plain.
GR_KINDS = {"wall": {(1, 1.50): ID_WALL2, (4, 2.75): ID_WALL2, (7, 2.30): ID_WALL2,
                     (2, 2.90): ID_GR_DARK, (5, 1.10): ID_GR_DARK}}
# the windows: a cross window (a fixed post and transom, two casements
# below, each with a glazing bar, two lights above); the cellar lights:
# two lights with iron bars
GR_MULLION, GR_TRANSOM, GR_TRANSOM_V = 0.070, 0.070, 0.980
GR_BAR = 0.022
GR_IRON, GR_IRONS = 0.016, 2
# the doors: strap hinges (centre over the sill, length); boards of the carriage doors
GR_STRAPS = ((0.32, 0.70), (1.80, 0.70))
GR_GSTRAPS = ((0.30, 0.85), (1.05, 0.85), (1.83, 0.85))
GR_GBOARD = 0.125
GR_FINE = 0.014                  # a dressed surround's joints
GR_CHAMFER = 0.025               # the chamfer on a door surround's inner arris
GR_BASE_JOINT = 0.74             # the vertical joint in the door's split base
GR_GBASE_JOINT = 1.32            # and in the garage's


def _gr_block(js, width, u):
    """(start, end, index) of the block under each u (an array) in a course
    with vertical joints *js* in a region *width* wide that wraps: the last
    block runs past the width into the first."""
    import numpy as np
    j = np.asarray(js, np.float64)
    n = len(j)
    i = np.searchsorted(j, u, side="right") - 1
    wrap = i < 0
    i = np.where(wrap, n - 1, i)
    start = j[i] - np.where(wrap, width, 0.0)
    end = np.where(i + 1 < n, j[np.minimum(i + 1, n - 1)], j[0] + width) - np.where(wrap, width, 0.0)
    return start, end, i


def graniitti_problems():
    """Kit 3's coursing against the openings and the joint scheme, as
    sentences; [] when sound (Kit.check)."""
    p = []
    beds = list(GR_BEDS) + [STOREY]
    for want, what in ((WINDOW.sill - WINDOW.drop, "the windows' sill face"),
                       (WINDOW.head, "the windows' head"), (CELLAR.head, "the cellar lights' head")):
        if not any(abs(b - want) < 1e-9 for b in GR_BEDS):
            p.append("graniitti: no bed joint at %s, %.3f" % (what, want))
    if abs(GR_BEDS[GR_CAP] - CELLAR.head) > 1e-9:
        p.append("graniitti: the cap does not start at the cellar lights' head")
    for k in range(len(GR_BEDS)):
        h = beds[k + 1] - beds[k]
        if not 0.24 <= h <= 0.41:
            p.append("graniitti: course %d is %.3f m tall" % (k, h))

    def circ(x, y, w):
        d = abs(x - y) % w
        return min(d, w - d)
    straddle = {}
    for name, rows in GR_JOINTS.items():
        W, edges = PANELS[name]
        if len(rows) != len(GR_BEDS):
            p.append("graniitti: %s has %d courses, not %d" % (name, len(rows), len(GR_BEDS)))
            continue
        holes = _region_openings(name)
        seen = []
        for k, js in enumerate(rows):
            v0, v1 = beds[k], beds[k + 1]
            if list(js) != sorted(js) or js[0] < 0.0 or js[-1] >= W:
                p.append("graniitti: %s course %d's joints are not sorted in the region" % (name, k))
                continue
            for e in edges:
                a = min((e - x) % W for x in js)
                b = min((x - e) % W for x in js)
                if min(a, b) < 0.05:
                    p.append("graniitti: %s course %d has a joint at a panel edge" % (name, k))
                ref = straddle.setdefault(k, (a, b))
                if abs(ref[0] - a) > 1e-6 or abs(ref[1] - b) > 1e-6:
                    p.append("graniitti: %s course %d's stone across the joint at %.2f is "
                             "(%.2f, %.2f), not (%.2f, %.2f)" % (name, k, e, a, b, *ref))
            dressed_c = k in GR_DRESSED.get(name, ())
            vis = []
            for i, s in enumerate(js):
                e = js[i + 1] if i + 1 < len(js) else js[0] + W
                full = [(u0, u1) for u0, u1, h0, h1 in holes if h0 <= v0 + 1e-9 and h1 >= v1 - 1e-9]
                part = [(u0, u1) for u0, u1, h0, h1 in holes
                        if h0 < v1 - 1e-9 and h1 > v0 + 1e-9 and (u0, u1) not in full]
                holds = dressed_c and s < 1.0 < e
                if k == GR_CAP or holds:
                    lo, hi = (GR_CAP_LEN if k == GR_CAP else (0.4, 2.0))
                    if not lo - 1e-9 <= e - s <= hi + 1e-9:
                        p.append("graniitti: %s course %d's dressed stone %.2f-%.2f is %.2f m"
                                 % (name, k, s, e, e - s))
                    if holds and abs((s + e) / 2.0 - 1.0) > 1e-9:
                        p.append("graniitti: %s course %d's dressed stone %.2f-%.2f is not "
                                 "centred on its opening" % (name, k, s, e))
                    for u0, u1, h0, h1 in holes:
                        if holds and (u0 - s < GR_EAR - 1e-9 or e - u1 < GR_EAR - 1e-9):
                            p.append("graniitti: %s course %d's dressed stone runs under %.2f m "
                                     "past a jamb" % (name, k, GR_EAR))
                    vis += [s % W]
                    continue
                for u0, u1 in part:
                    if s < u1 and e > u0:
                        p.append("graniitti: %s course %d's block %.2f-%.2f is notched by an "
                                 "opening but not dressed" % (name, k, s, e))
                pieces = [(s, e)]
                for u0, u1 in full:
                    nxt = []
                    for a, b in pieces:
                        if b <= u0 or a >= u1:
                            nxt.append((a, b))
                        else:
                            if u0 - a > 1e-9:
                                nxt.append((a, u0))
                            if b - u1 > 1e-9:
                                nxt.append((u1, b))
                    pieces = nxt
                cut = pieces != [(s, e)]
                for a, b in pieces:
                    if cut and b - a < GR_CUT_MIN - 1e-9:
                        p.append("graniitti: %s course %d leaves a %.2f m sliver of %.2f-%.2f "
                                 "at an opening" % (name, k, b - a, s, e))
                if not cut and not GR_LEN[0] - 1e-9 <= e - s <= GR_LEN[1] + 1e-9:
                    p.append("graniitti: %s course %d's block %.2f-%.2f is %.2f m"
                             % (name, k, s, e, e - s))
                hidden = any(u0 + 1e-9 < s % W < u1 - 1e-9 for u0, u1 in full)
                if not hidden:
                    vis.append(s % W)
            seen.append(vis)
        for k in range(len(seen) - 1):
            for x in seen[k]:
                for y in seen[k + 1]:
                    if circ(x, y, W) < GR_STAGGER - 1e-9:
                        p.append("graniitti: %s courses %d and %d have joints %.2f and %.2f "
                                 "within %.2f" % (name, k, k + 1, x, y, GR_STAGGER))
    # the placed warm and dark blocks: whole blocks of the wall region's
    # 1-4 m, in courses under the cap, no two touching
    spans = []
    for name, kinds in GR_KINDS.items():
        W = PANELS[name][0]
        for (k, s), kid in kinds.items():
            js = GR_JOINTS[name][k] if 0 <= k < len(GR_JOINTS[name]) else ()
            i = [n for n, x in enumerate(js) if abs(x - s) < 1e-9]
            if not i or i[0] + 1 >= len(js) or k == GR_CAP or kid not in (ID_WALL2, ID_GR_DARK):
                p.append("graniitti: %s's placed block (%d, %.2f) is not a whole block of "
                         "a course under the cap" % (name, k, s))
                continue
            e = js[i[0] + 1]
            if name != "wall" or s < 1.0 - 1e-9 or e > W + 1e-9:
                p.append("graniitti: the placed block (%d, %.2f-%.2f) is not in the wall "
                         "region's 1-4 m" % (k, s, e))
            spans.append((name, k, s, e))
    for a in range(len(spans)):
        for b in range(a + 1, len(spans)):
            (na, ka, sa, ea), (nb, kb, sb, eb) = spans[a], spans[b]
            if na == nb and abs(ka - kb) <= 1 and sa < eb + 1e-9 and sb < ea + 1e-9:
                p.append("graniitti: the placed blocks (%d, %.2f) and (%d, %.2f) touch"
                         % (ka, sa, kb, sb))
    return p


def _gr_grain(n_dark, n_light, mott, amp=1.0):
    """A granite's shade from its unit noises: dark specks (mica and
    hornblende), light specks (feldspar and quartz), a faint mottle."""
    from atlas import smoothstep
    return ((1.0 - 0.30 * amp * smoothstep(1.3, 2.3, n_dark))
            * (1.0 + 0.12 * amp * smoothstep(1.5, 2.5, n_light)) * (1.0 + 0.035 * mott))


def _gr_split(d, mw, bulge, lump):
    """A split (rock) face's height: the drafted margin GR_FACE high out to
    *mw* metres from the arris, then the face pitched up by *bulge* plus the
    *lump* relief; *d* is metres to the stone's arris. Returns (height,
    rise), rise 0 on the margin and 1 on the face."""
    import numpy as np
    from atlas import smoothstep
    rise = smoothstep(mw, mw + 0.045, d) * (0.45 + 0.55 * smoothstep(mw, mw + 0.12, d))
    arris = np.sqrt(np.clip(d / 0.005, 0.0, 1.0))
    return GR_FACE * arris + rise * np.maximum(bulge + lump, 0.002), rise


def graniitti_wall(S):
    """Kit 3's panel finish: the courses of GR_BEDS, each laid in blocks
    between GR_JOINTS on (U, V) in metres. A block across a panel joint
    takes a tone hashed from its course alone, the same at every joint;
    every other block's tone and its bulge are hashed from its index and
    course, its stone is grey but where GR_KINDS places a warm or a dark
    one. Split blocks bulge from drafted
    margins and return dressed at an opening's jambs; the sill, lintel and
    cellar sill stones and the cap are dressed. Weather: a soot film,
    darker joints, sparse lichen, runs under the cap and the sill stones."""
    import numpy as np
    from atlas import smoothstep, hash_unit
    U, V = S.U, S.V
    W = S.width
    beds = np.asarray(GR_BEDS + (STOREY,), np.float64)
    r = np.clip(np.searchsorted(beds, V, side="right") - 1, 0, GR_CAP)
    start, end = np.zeros(U.shape), np.zeros(U.shape)
    idx = np.zeros(U.shape, np.int64)
    for k, js in enumerate(GR_JOINTS[S.name]):
        m = r == k
        start[m], end[m], idx[m] = _gr_block(js, W, U[m])
    v0, v1 = beds[r], beds[r + 1]
    strad = np.zeros(U.shape, bool)
    for e in PANELS[S.name][1] + (W,):
        strad |= (start < e - 1e-9) & (end > e + 1e-9)
    dressed = r == GR_CAP
    for k in GR_DRESSED.get(S.name, ()):
        dressed |= (r == k) & (start < 1.0) & (end > 1.0)
    sd = np.full(U.shape, np.inf)
    for h in _region_openings(S.name):
        sd = np.minimum(sd, _sd_rect(U, V, h))
    hole = sd <= 0.0
    jw2 = GR_JW / 2.0
    edge = np.minimum(np.minimum(U - start, end - U), np.minimum(V - v0, v1 - V)) - jw2
    near = (edge < 0.0) & (sd <= GR_JW)           # no pointing along an opening's arris
    joint = (edge < 0.0) & ~near & ~hole
    d = np.where(near, sd, np.minimum(edge, sd))   # metres to the stone's arris
    seed = _seed(S.name, "granite") % 9973
    hb = np.where(strad, hash_unit(r, 7101), hash_unit(idx, r, seed))
    hg = np.where(strad, hash_unit(r, 7103), hash_unit(idx, r, seed + 31))
    jamb = ~dressed & (sd < GR_JAMB)
    # the split faces
    mw = GR_MARGIN[0] + (GR_MARGIN[1] - GR_MARGIN[0]) * smoothstep(-1.2, 1.2, S.noise("margin", 2.5))
    lump = (0.0055 * S.noise("lump", 4.0) + 0.0020 * S.noise("lump2", 1.5)
            + 0.0006 * S.noise("lump3", 0.4))
    bulge = GR_BULGE[0] + (GR_BULGE[1] - GR_BULGE[0]) * hg
    dr = np.minimum(d, sd - GR_JAMB)
    h_split, rise = _gr_split(dr, mw, bulge, lump)
    h_split = h_split + 0.0004 * S.noise("tool", 0.4) * (1.0 - rise)
    stip = S.noise("stipple", 0.35)
    h_dress = GR_DRESS * np.sqrt(np.clip(d / 0.006, 0.0, 1.0)) + 0.0003 * stip
    # the cap's top arris rounded and weathered: a water table
    top = np.clip(STOREY - V - jw2, 0.0, None)
    h_dress = h_dress - np.where(r == GR_CAP, 0.004 * np.exp(-top / 0.015), 0.0)
    h_jamb = GR_FACE * np.sqrt(np.clip(d / 0.005, 0.0, 1.0)) + 0.0003 * stip
    # tone and grain
    nd, nl = S.noise("spk_dark", 0.35), S.noise("spk_light", 0.4)
    mott = S.noise("mottle", 6.0)
    cloud = S.noise("cloud", 36.0, fade=True)
    tone = np.where(strad, GR_TONE_S[0] + GR_TONE_S[1] * hb, GR_TONE[0] + GR_TONE[1] * hb)
    split_shade = (tone * _gr_grain(nd, nl, mott, 0.7 + 0.6 * hg) * (1.0 + 0.025 * cloud)
                   * (1.0 + 0.025 * (1.0 - rise)) * (1.0 + 2.0 * np.clip(lump, -0.01, 0.01)))
    dress_shade = (1.0 + 0.03 * (hb - 0.5)) * _gr_grain(nd, nl, mott, 0.9) * (1.0 + 0.02 * cloud)
    mortar = S.noise("mortar", 1.0)
    kind = np.full(U.shape, ID_WALL, np.uint8)
    for (k, s), kid in GR_KINDS.get(S.name, {}).items():
        kind[(r == k) & (np.abs(start - s) < 1e-6)] = kid
    mid =np.where(joint, ID_MORTAR, np.where(dressed | hole, ID_CAST, kind)).astype(np.uint8)
    shade = np.where(joint, 0.95 * (1.0 + 0.05 * mortar),
                     np.where(dressed | hole, dress_shade,
                              np.where(jamb, split_shade / (1.0 + 0.025 * (1.0 - rise)) * 1.08,
                                       split_shade)))
    height = np.where(joint | hole, np.where(joint, 0.0015 + 0.0004 * mortar, 0.0),
                      np.where(dressed, h_dress, np.where(jamb, h_jamb, h_split)))
    ao = np.where(joint, 0.80, 1.0 - 0.16 * np.exp(-np.clip(d, 0.0, None) / 0.006))
    ao = np.where(hole, 1.0, ao)
    mica = smoothstep(2.0, 2.7, S.noise("mica", 0.3))
    rough = np.where(joint | hole, 0.0, np.where(dressed | jamb, -0.04 - 0.15 * mica,
                                                 0.03 * mott - 0.22 * mica))
    S.put(mid, shade.astype(np.float32), ao.astype(np.float32), height.astype(np.float32),
          rough.astype(np.float32))
    # weather, the catalog's moderate level: a town's soot film and specks,
    # darker joints with a little moss, sparse lichen on the split faces,
    # runs under the cap and under the sill stones; nothing that follows
    # the ground
    blotch = smoothstep(-1.5, 1.5, S.noise("blotch", 24.0, fade=True))
    runs = smoothstep(0.2, 1.4, S.noise("runs", 0.8, 30.0))
    long_ = smoothstep(0.4, 1.8, S.noise("longruns", 1.0, 70.0))
    stone = ~joint & ~hole
    ub = np.clip(GR_BEDS[GR_CAP] - V, 0.0, None)
    below = V < GR_BEDS[GR_CAP]
    D = (0.05 + 0.06 * blotch + 0.08 * smoothstep(1.3, 2.2, S.noise("speck", 1.2))
         + np.where(joint, 0.06, 0.0)
         + np.where(below, 0.07 * np.exp(-ub / 0.05) + np.where(dressed, 0.08, 0.20) * runs
                    * np.exp(-ub / 0.40) + 0.08 * long_ * np.exp(-ub / 1.1), 0.0))
    D = np.where(r == GR_CAP, 0.04 + 0.05 * blotch, D)
    # runs under each sill stone, from its whole length and its ends
    for k in (GR_SILL_C, GR_CSILL_C):
        if k not in GR_DRESSED.get(S.name, ()):
            continue
        js = GR_JOINTS[S.name][k]
        u0 = max(x for x in js if x < 1.0)
        u1 = min(x for x in js if x > 1.0)
        us = np.clip(GR_BEDS[k] - V, 0.0, None)
        inside = (V < GR_BEDS[k]) & (U > u0) & (U < u1)
        D = D + np.where(inside, 0.08 * np.exp(-us / 0.04) + 0.22 * runs * np.exp(-us / 0.35), 0.0)
        for ex in (u0 + 0.02, u1 - 0.02):
            D = D + np.where(V < GR_BEDS[k], 0.22 * np.exp(-((U - ex) / 0.02) ** 2)
                             * np.exp(-us / 0.45) * (0.6 + 0.4 * blotch), 0.0)
    G = (np.where(stone & ~dressed, 0.30 * smoothstep(2.0, 2.7, S.noise("lichen", 1.4)) * rise, 0.0)
         + np.where(joint, 0.12 * smoothstep(1.6, 2.6, S.noise("moss", 2.5, 0.8)), 0.0))
    W_ = np.where(r == GR_CAP, 0.0, 0.02 * S.noise("wash", 1.5, 40.0))
    S.weather("D", np.where(hole, 0.0, D).astype(np.float32))
    S.weather("G", np.where(hole, 0.0, G).astype(np.float32))
    S.weather("W", np.where(hole, 0.0, W_).astype(np.float32))


def graniitti_window(c, w, X0, Y0, op, kit=None):
    """Kit 3's openings on their closing faces: a window is a cross window
    (a fixed post and transom; two casements below, each with a glazing
    bar; two lights over the transom), a cellar light two lights either
    side of its post behind iron bars; cream painted timber (ID_FRAME).
    The stone round them is the wall's (graniitti_wall())."""
    import numpy as np
    Wm, Hm = op.width, op.height
    sy, sx, Y, X = c.field(X0, X0 + Wm * PPM, Y0, Y0 + Hm * PPM)
    u, v = (X - X0) / PPM, (Y - Y0) / PPM
    k = op.karmi
    sd_k = np.minimum(np.minimum(u, Wm - u), np.minimum(v, Hm - v))
    mid = np.full(u.shape, ID_FRAME, np.uint8)
    height = np.where(sd_k < k, 0.014, 0.008).astype(np.float32)
    height = np.where(sd_k < 0.6 / PPM, 0.014 * sd_k / (0.6 / PPM), height)
    shade = np.ones(u.shape, np.float32)
    ao = np.ones(u.shape, np.float32)
    cellar = op is CELLAR
    if cellar:
        sashes, panes = op.sashes(), op.panes()
        fixed = np.abs(u - Wm / 2.0) < op.mullion / 2.0
    else:
        m2, t2, tv, s = GR_MULLION / 2.0, GR_TRANSOM / 2.0, GR_TRANSOM_V, op.sash
        fixed = (np.abs(u - Wm / 2.0) < m2) | (np.abs(v - tv) < t2)
        sashes = [(k, Wm / 2.0 - m2, k, tv - t2), (Wm / 2.0 + m2, Wm - k, k, tv - t2),
                  (k, Wm / 2.0 - m2, tv + t2, Hm - k), (Wm / 2.0 + m2, Wm - k, tv + t2, Hm - k)]
        panes = []
        for a, b, c0, c1 in sashes[:2]:
            g0, g1 = c0 + op.rail, c1 - s
            gm = (g0 + g1) / 2.0
            panes += [(a + s, b - s, g0, gm - GR_BAR / 2.0), (a + s, b - s, gm + GR_BAR / 2.0, g1)]
        panes += [(a + 0.8 * s, b - 0.8 * s, c0 + 0.8 * s, c1 - 0.8 * s) for a, b, c0, c1 in sashes[2:]]
    height = np.where(fixed & (sd_k >= k), 0.014, height)
    gap = np.zeros(u.shape, bool)
    for rr in sashes:
        gap |= np.abs(_sd_rect(u, v, rr)) < 0.004
    gap &= sd_k >= k
    for rr in panes:
        sd = _sd_rect(u, v, rr)
        glass = sd < 0.0
        mid[glass] = ID_GLASS
        height[glass] = 0.0
        ao[glass] = 0.92
        bead = (sd >= 0.0) & (sd < 0.012)
        height[bead] = np.minimum(height[bead], 0.005 + 0.25 * sd[bead])
        shade[bead] *= 0.94
    shade[gap] *= 0.45
    height[gap] -= 0.004
    ao[gap] = np.minimum(ao[gap], 0.7)
    if cellar:
        for a, b, p0, p1 in panes:
            for i in range(GR_IRONS):
                xb = a + (b - a) * (i + 1) / (GR_IRONS + 1)
                bar = (np.abs(u - xb) < GR_IRON / 2.0) & (v > k * 0.4) & (v < Hm - k * 0.4)
                mid[bar] = ID_HW
                height[bar] = 0.022
                shade[bar] = 1.0 + 0.10 * np.cos((u[bar] - xb) / GR_IRON * np.pi)
                ao[bar] = 1.0
    ao *= 1.0 - 0.28 * np.exp(-sd_k / 0.05)
    c.mid[sy, sx], c.shade[sy, sx] = mid, shade
    c.ao[sy, sx], c.height[sy, sx] = ao, height
    c.rough_var[sy, sx] = 0.0
    w.add("D", X0, X0 + Wm * PPM, Y0, Y0 + (k + op.rail) * PPM,
          lambda Yy, Xx, nz: 0.06 + 0.08 * nz("blotch"), (ID_FRAME,))
    w.add("F", X0, X0 + Wm * PPM, Y0, Y0 + Hm * PPM,
          lambda Yy, Xx, nz: 0.04 + 0.06 * nz("big"), (ID_FRAME,))
    if cellar:
        w.add("R", X0, X0 + Wm * PPM, Y0, Y0 + Hm * PPM,
              lambda Yy, Xx, nz: 0.10 + 0.20 * nz("blotch"), (ID_HW,))


def graniitti_drip(c, w, X0, Ys, Wpx):
    """Nothing under kit 3's openings: their sill stones and the runs under
    them are the wall's (graniitti_wall())."""


def _gr_dressed(c, cache, sy, sx, d):
    """Dressed (bush-hammered) granite over a slice of a region that does
    not tile: the grain, a fine stipple, a rounded arris where *d* (metres
    to the nearest arris) is small; paint_door_front()'s and
    paint_garage()'s surround=. Returns (shade, height)."""
    import numpy as np
    nd, nl = _nz(c, cache, 301, 0.35)[sy, sx], _nz(c, cache, 302, 0.4)[sy, sx]
    mott, stip = _nz(c, cache, 303, 6.0)[sy, sx], _nz(c, cache, 304, 0.35)[sy, sx]
    shade = _gr_grain(nd, nl, mott, 0.9)
    height = 0.006 * np.sqrt(np.clip(d / 0.008, 0.0, 1.0)) + 0.0003 * stip
    return shade.astype(np.float32), height.astype(np.float32)


def _gr_split_local(c, cache, sy, sx, d, bulge=0.020):
    """A split face over a slice of a region that does not tile, *d* metres
    to the stone's arris or joint: (shade, height)."""
    from atlas import smoothstep
    mw = GR_MARGIN[0] + (GR_MARGIN[1] - GR_MARGIN[0]) * smoothstep(
        -1.2, 1.2, _nz(c, cache, 311, 2.5)[sy, sx])
    lump = (0.0055 * _nz(c, cache, 312, 4.0)[sy, sx] + 0.0020 * _nz(c, cache, 313, 1.5)[sy, sx]
            + 0.0006 * _nz(c, cache, 314, 0.4)[sy, sx])
    h, rise = _gr_split(d, mw, bulge, lump)
    nd, nl = _nz(c, cache, 301, 0.35)[sy, sx], _nz(c, cache, 302, 0.4)[sy, sx]
    shade = (_gr_grain(nd, nl, _nz(c, cache, 303, 6.0)[sy, sx])
             * (1.0 + 0.05 * (1.0 - rise)) * (1.0 + 4.0 * lump.clip(-0.01, 0.01)))
    return shade.astype(c.shade.dtype), h.astype(c.height.dtype)


def graniitti_reveal(c, cache):
    """Kit 3's window, cellar light and garage reveals: the dressed return of
    the stone, U the depth from the face (an arris at U = 0), darker inward."""
    sy, sx, u, v = _local(c, REGIONS["reveal"])
    shade, height = _gr_dressed(c, cache, sy, sx, u)
    c.mid[sy, sx] = ID_CAST
    c.shade[sy, sx] = shade * (1.0 - 1.4 * u)
    c.ao[sy, sx] = 1.0 - 2.2 * u
    c.height[sy, sx] = height
    c.rough_var[sy, sx] = -0.04


def graniitti_lining(c, w):
    """Kit 3's street door reveal: the surround's dressed stone returned to
    the frame, U the depth from its face, darker inward."""
    sy, sx, u, v = _local(c, REGIONS["lining"])
    shade, height = _gr_dressed(c, {}, sy, sx, u)
    c.mid[sy, sx] = ID_CAST
    c.shade[sy, sx] = shade * (1.0 - 1.6 * u)
    c.ao[sy, sx] = 1.0 - 2.4 * u
    c.height[sy, sx] = height
    c.rough_var[sy, sx] = -0.04


def graniitti_sill(c, w):
    """Kit 3's sill stones' sloping tops: dressed granite, U along, V back
    from the arris at the panel's face (V = 0) to the frame."""
    import numpy as np
    rect = REGIONS["sill"]
    sy, sx, u, v = _local(c, rect)
    depth = PANEL_D - WINDOW.back
    shade, height = _gr_dressed(c, {}, sy, sx, v)
    c.mid[sy, sx] = ID_CAST
    c.shade[sy, sx] = shade
    c.ao[sy, sx] = np.where(v > depth - 0.012, 0.78, 1.0)
    c.height[sy, sx] = height
    c.rough_var[sy, sx] = -0.04
    x, y, wd, hd = rect
    w.add("D", x - GUT, x + wd + GUT, y - GUT, y + hd + GUT,
          lambda Y, X, nz: 0.12 + 0.10 * nz("blotch"), (ID_CAST,))


def graniitti_post(c, w, cache=None, kit=None):
    """Kit 3's corner post: dressed quoin stones in the panels' courses
    (GR_BEDS), the cap course over them; a joint up the edge where the
    panels meet it, the corner arris rounded. Both faces sample the same
    texels, so the post is symmetric about its diagonal."""
    import numpy as np
    from atlas import smoothstep, hash_unit
    x, y, wd, hd = REGIONS["post"]
    sy, sx, Y, X = c.field(x - GUT, x + wd + GUT, y - GUT, y + hd + GUT)
    ss = c.ss
    rows, cols = int(round(STOREY * PPM * ss)), 16 * ss
    iv = np.floor(np.mod((Y - y) * ss, rows)).astype(np.int64)
    iu = np.floor(np.mod((X - x) * ss, cols)).astype(np.int64)
    V = (iv + 0.5) / (ss * PPM)
    Wp = ROLES["post"].width
    U = np.clip((X - x) / PPM, 0.0, Wp)

    def nz(seed, sxp, syp):
        return _periodic(_seed("graniitti_post", seed), rows, cols, sxp * ss, syp * ss)[iv, iu]
    beds = np.asarray(GR_BEDS + (STOREY,), np.float64)
    r = np.clip(np.searchsorted(beds, V, side="right") - 1, 0, GR_CAP)
    jw2 = GR_JW / 2.0
    corner = Wp - U
    edge = np.minimum(np.minimum(V - beds[r], beds[r + 1] - V), U) - jw2
    joint = edge < 0.0
    d = np.minimum(np.clip(edge, 0.0, None), corner)
    t = hash_unit(r, 7201)
    shade = ((0.93 + 0.10 * t) * _gr_grain(nz(1, 0.35, 0.35), nz(2, 0.4, 0.4), nz(3, 6.0, 6.0), 0.6))
    shade = np.where(r == GR_CAP, shade * 1.03, shade)
    height = GR_DRESS * np.sqrt(np.clip(d / 0.006, 0.0, 1.0)) + 0.0003 * nz(4, 0.35, 0.35)
    height = height - 0.002 * np.exp(-corner / 0.006)
    top = np.clip(STOREY - V - jw2, 0.0, None)
    height = height - np.where(r == GR_CAP, 0.004 * np.exp(-top / 0.015), 0.0)
    ao = np.where(joint, 0.80, 1.0 - 0.16 * np.exp(-np.clip(edge, 0.0, None) / 0.006))
    ao = ao * (1.0 - 0.08 * np.exp(-corner / 0.004))
    mica = smoothstep(2.0, 2.7, nz(5, 0.3, 0.3))
    c.mid[sy, sx] = np.where(joint, ID_MORTAR, ID_CAST).astype(np.uint8)
    c.shade[sy, sx] = np.where(joint, 0.95, shade)
    c.height[sy, sx] = np.where(joint, 0.0015, height)
    c.ao[sy, sx] = ao
    c.rough_var[sy, sx] = np.where(joint, 0.0, -0.04 - 0.15 * mica)
    ub = np.clip(GR_BEDS[GR_CAP] - V, 0.0, None)
    streak = nz(7, 0.8, 30.0)
    D = (0.05 + 0.05 * smoothstep(-1.5, 1.5, nz(8, 24.0, 24.0)) + np.where(joint, 0.06, 0.0)
         + np.where(r == GR_CAP, 0.0, 0.07 * np.exp(-ub / 0.05)
                    + 0.20 * smoothstep(0.3, 1.5, streak) * np.exp(-ub / 0.45)))
    c.weather.f["D"][sy, sx] += D.astype(np.float32)
    c.weather.f["W"][sy, sx] += np.where(r == GR_CAP, 0.0, 0.02 * streak).astype(np.float32)


def graniitti_door(c, w, cache, kit):
    """Kit 3's street door: a boarded leaf (boarded_leaf()) in a cream frame,
    with two strap hinges on its hinge side, in a dressed granite surround
    of two jamb stones and a lintel stone (paint_door_front(surround=
    _gr_dressed), no timber casing), a chamfer on its inner arris; the
    canopy is a dressed stone hood over the lintel."""
    import numpy as np
    from atlas import smoothstep
    paint_door_front(c, w, cache, kit, surround=_gr_dressed, casing=0.0, leaf=boarded_leaf)
    rect = REGIONS["door_front"]
    sy, sx, u, v = _local(c, rect)
    W = DOOR_W
    ow, oh = DOOR_OPEN
    jw = (W - ow) / 2.0
    notch = (W / 2 - ow / 2, W / 2 + ow / 2, -1.0, oh)
    sd_n = _sd_rect(u, v, notch)
    mid, shade, height = c.mid[sy, sx], c.shade[sy, sx], c.height[sy, sx]
    ao, rough = c.ao[sy, sx], c.rough_var[sy, sx]
    stone = mid == ID_CAST
    cw, ct, _r = CANOPY
    hood = (np.abs(u - W / 2) <= cw / 2 + 0.01) & (v >= CANOPY_FOOT - 0.01) & (v <= CANOPY_FOOT + ct + 0.01)
    # the chamfer on the opening's arris
    ch = stone & ~hood & (sd_n >= 0.0) & (sd_n < GR_CHAMFER)
    height[ch] = (0.006 * sd_n / GR_CHAMFER)[ch]
    shade[ch] *= 1.05
    # the joints: each jamb stone's top under the lintel stone
    j = stone & ~hood & (np.abs(v - oh) < GR_FINE / 2.0) & ((u < jw) | (u > W - jw))
    mid[j] = ID_MORTAR
    shade[j] = 0.70
    height[j] = 0.0
    ao[j] = 0.75
    rough[j] = 0.0
    # strap hinges on the hinge side (the lever is on the other)
    lw, lh = DOOR_LEAF
    u0 = W / 2 - lw / 2
    for vc, L in GR_STRAPS:
        t = np.clip((u - u0) / L, 0.0, 1.0)
        half = 0.024 - 0.010 * t
        tip = np.hypot((u - (u0 + L)) / 1.0, (v - vc)) < 0.016
        strap = (((u >= u0) & (u <= u0 + L) & (np.abs(v - vc) < half)) | tip) & (mid == ID_DOOR)
        pintle = (u > u0 - 0.05) & (u < u0) & (np.abs(v - vc) < 0.030)
        nails = np.zeros(u.shape, bool)
        for nu in (0.06, 0.20, 0.36, 0.52):
            nails |= np.hypot(u - (u0 + nu * L / 0.70), v - vc) < 0.007
        for m, hh in ((strap, 0.014), (pintle, 0.016)):
            mid[m] = ID_HW
            height[m] = hh
            shade[m] = 1.0
            ao[m] = 1.0
            rough[m] = 0.0
        nm = nails & strap
        height[nm] = 0.017
        shade[nm] = 1.15
    x, y, wd, hd = rect
    w.add("R", x, x + wd, y, y + hd, lambda Y, X, nz: 0.12 + 0.20 * nz("blotch"), (ID_HW,))
    w.add("D", x - GUT, x + wd + GUT, y - GUT, y + hd + GUT,
          lambda Y, X, nz: 0.03 + 0.03 * nz("blotch"), (ID_CAST, ID_MORTAR))


def _gr_carriage_doors(c, cache, sy, sx, u, v, door, panel, mid, shade, height, ao):
    """Kit 3's garage doors (paint_garage(door=)): a pair of side-hung
    boarded leaves meeting at the centre under a cover strip, three strap
    hinges each from the outer stiles, a drop handle and a bottom seal."""
    import numpy as np
    u0, u1, sf, oh = door
    cx = (u0 + u1) / 2.0
    bu = np.mod(u - (u0 + 0.04), GR_GBOARD)
    groove = np.minimum(bu, GR_GBOARD - bu) < 0.005
    grain = _nz(c, cache, 351, 0.5, 25.0)[sy, sx]
    shade[panel] = ((1.0 + 0.04 * grain) * np.where(groove, 0.62, 1.0))[panel]
    height[panel] = (np.where(groove, 0.006, 0.010) + 0.0003 * grain)[panel]
    ao[panel] = np.where(groove, 0.85, 1.0)[panel]
    strip = panel & (np.abs(u - (cx + 0.025)) < 0.035)
    height[strip] = 0.015
    shade[strip] = 1.02
    meet = panel & (np.abs(u - (cx - 0.012)) < 0.004)
    shade[meet] = 0.45
    ao[meet] = 0.6
    for vo, L in GR_GSTRAPS:
        vc = sf + vo
        for e, sgn in ((u0 + 0.04, 1.0), (u1 - 0.04, -1.0)):
            t = np.clip((u - e) * sgn / L, 0.0, 1.0)
            half = 0.028 - 0.012 * t
            run = ((u - e) * sgn >= 0.0) & ((u - e) * sgn <= L)
            tip = np.hypot(u - (e + sgn * L), v - vc) < 0.018
            m = panel & ((run & (np.abs(v - vc) < half)) | tip)
            mid[m] = ID_HW
            height[m] = 0.016
            shade[m] = 1.0
            ao[m] = 1.0
    handle = panel & (np.abs(u - (cx + 0.12)) < 0.016) & (np.abs(v - (sf + 1.05)) < 0.10)
    plate = panel & (np.abs(u - (cx + 0.12)) < 0.035) & (np.abs(v - (sf + 1.12)) < 0.035)
    for m, hh in ((plate, 0.014), (handle, 0.030)):
        mid[m] = ID_HW
        height[m] = hh
        shade[m] = 1.0
        ao[m] = 1.0
    seal = panel & (v < sf + 0.03)
    mid[seal] = ID_SEAL
    shade[seal] = 1.0


def graniitti_garage(c, w, cache, kit):
    """Kit 3's garage: boarded carriage doors (_gr_carriage_doors()) in a
    dressed granite surround (paint_garage(surround=_gr_dressed)): two jamb
    stones on a split granite base, a lintel stone over them, drawn as
    joints; the timber frame on the surround's face round the opening is
    the doors' (ID_GFRAME); the floor slab on the sill is door_floor.py's."""
    import numpy as np
    paint_garage(c, w, cache, kit, surround=_gr_dressed, door=_gr_carriage_doors)
    rect = REGIONS["garage"]
    sy, sx, u, v = _local(c, rect)
    W = GARAGE_W
    ow, oh = GARAGE_OPEN
    jw = (W - ow) / 2.0
    mid, shade, height = c.mid[sy, sx], c.shade[sy, sx], c.height[sy, sx]
    ao, rough = c.ao[sy, sx], c.rough_var[sy, sx]
    # the base under the sill: split blocks, a joint across their tops at the sill
    base = v < GARAGE_SILL
    jw2 = GR_JW / 2.0
    d = np.minimum(np.minimum(GARAGE_SILL - v, np.abs(u - GR_GBASE_JOINT)) - jw2,
                   np.minimum(u, W - u))
    s_sh, s_h = _gr_split_local(c, cache, sy, sx, np.clip(d, 0.0, None))
    bj = base & ((np.abs(u - GR_GBASE_JOINT) < jw2) | (GARAGE_SILL - v < jw2))
    sb = base & ~bj
    mid[sb] = ID_WALL
    shade[sb] = s_sh[sb]
    height[sb] = s_h[sb]
    rough[sb] = 0.0
    # the jamb stones' feet and tops
    jt = (~base & ((u < jw) | (u > W - jw)) & ((np.abs(v - oh) < GR_FINE / 2.0)
                                               | (np.abs(v - GARAGE_SILL) < GR_FINE / 2.0)))
    for m, sh in ((bj, 0.95), (jt, 0.80)):
        mid[m] = ID_MORTAR
        shade[m] = sh
        height[m] = 0.0
        ao[m] = 0.78
        rough[m] = 0.0
    x, y, wd, hd = rect
    w.add("D", x - GUT, x + wd + GUT, y - GUT, y + GARAGE_SILL * PPM,
          lambda Y, X, nz: 0.05 + 0.05 * nz("blotch"), (ID_WALL, ID_MORTAR))
    w.add("R", x, x + wd, y, y + hd, lambda Y, X, nz: 0.12 + 0.20 * nz("blotch"), (ID_HW,))


def graniitti_door_side(c, w, cache):
    """Kit 3's street door sides: its split base, the two dressed step
    blocks and the surround's jamb stone and lintel, U the depth z from
    the mounting plane, V the height; joints where the stones meet."""
    import numpy as np
    rect = REGIONS["door_side"]
    sy, sx, u, v = _local(c, rect)
    s = DOOR_SILL
    n1 = s - RISER
    b0 = n1 - RISER                      # the base's top, under the lower step
    reach, t1 = ROLES["door"].reach, SURROUND_Z + TREAD
    zf = np.where(v < n1, reach, np.where(v < s, t1, SURROUND_Z))
    top = DOOR_SILL + DOOR_LEAF_SPAN
    d = np.minimum(np.abs(zf - u), top - v)
    shade, height = _gr_dressed(c, cache, sy, sx, d)
    jw2 = GR_JW / 2.0
    base = v < b0
    db = np.minimum(np.abs(zf - u), b0 - v - jw2)
    s_sh, s_h = _gr_split_local(c, cache, sy, sx, np.clip(db, 0.0, None))
    mid = np.where(base, ID_WALL, ID_CAST).astype(np.uint8)
    shade = np.where(base, s_sh, shade)
    height = np.where(base, s_h, height)
    joint = ((np.abs(v - b0) < jw2)
             | ((np.abs(v - n1) < GR_FINE / 2.0) & (u < t1))
             | ((np.abs(v - s) < GR_FINE / 2.0) & (u < SURROUND_Z))
             | ((np.abs(v - (s + DOOR_OPEN[1])) < GR_FINE / 2.0) & (u < SURROUND_Z)))
    mid = np.where(joint, ID_MORTAR, mid).astype(np.uint8)
    c.mid[sy, sx] = mid
    c.shade[sy, sx] = np.where(joint, 0.85, shade)
    c.height[sy, sx] = np.where(joint, 0.0, height)
    c.ao[sy, sx] = np.where(joint, 0.78, 1.0)
    c.rough_var[sy, sx] = np.where(joint | base, 0.0, -0.04)
    x, y, wd, hd = rect
    w.add("D", x - GUT, x + wd + GUT, y - GUT, y + hd + GUT,
          lambda Y, X, nz: 0.04 + 0.05 * nz("blotch")
          + 0.20 * np.exp(-np.clip(Y - y, 0, None) / (0.25 * PPM)), (ID_CAST, ID_WALL, ID_MORTAR))


def graniitti_steps(c, w, cache):
    """Kit 3's street door base and steps unrolled (as paint_steps()): a
    split granite base of two blocks under two dressed step blocks, the
    upper sitting on the lower's tread; nosings rounded and paler where
    they are trodden, a worn path, dirt in the treads' back corners."""
    import numpy as np
    from atlas import smoothstep
    rect = REGIONS["steps"]
    sy, sx, u, v = _local(c, rect)
    s = DOOR_SILL
    n1 = s - RISER
    t1 = n1 + TREAD
    n2 = t1 + RISER
    b0 = n1 - RISER
    jw2 = GR_JW / 2.0
    d = np.minimum(np.abs(v - n1), np.abs(v - n2))
    d = np.minimum(d, np.minimum(u, DOOR_W - u))
    shade, height = _gr_dressed(c, cache, sy, sx, d)
    base = v < b0
    db = np.minimum(np.minimum(b0 - v, np.abs(u - GR_BASE_JOINT)) - jw2, np.minimum(u, DOOR_W - u))
    s_sh, s_h = _gr_split_local(c, cache, sy, sx, np.clip(db, 0.0, None))
    tread = ((v > n1) & (v < t1)) | (v > n2)
    path = np.exp(-((u - DOOR_W / 2) / 0.38) ** 2)
    worn = smoothstep(-0.6, 1.2, _nz(c, cache, 81, 3.0)[sy, sx]) * path
    shade = np.where(tread, shade * (1.0 + 0.08 * worn), shade)
    nose = np.exp(-np.minimum(np.abs(v - n1), np.abs(v - n2)) / 0.012) * path
    shade = shade * (1.0 + 0.06 * nose)
    height = height - 0.002 * nose
    shade = np.where(base, s_sh, shade)
    height = np.where(base, s_h, height)
    joint = (base & ((np.abs(u - GR_BASE_JOINT) < jw2)) | (np.abs(v - b0) < jw2)
             | (np.abs(v - t1) < GR_FINE / 2.0))
    ao = (np.where(v > n2 + TREAD, 0.85, 1.0)
          * (1.0 - 0.15 * np.exp(-np.abs(v - t1) / 0.02)))
    c.mid[sy, sx] = np.where(joint, ID_MORTAR, np.where(base, ID_WALL, ID_CAST)).astype(np.uint8)
    c.shade[sy, sx] = np.where(joint, 0.85, shade)
    c.height[sy, sx] = np.where(joint, 0.0, height)
    c.ao[sy, sx] = np.where(joint, 0.78, ao).astype(np.float32)
    c.rough_var[sy, sx] = np.where(tread, -0.08 * worn, 0.0)
    x, y, wd, hd = rect
    for a, b in ((n1, t1), (n2, STEPS_H)):
        w.add("D", x - GUT, x + wd + GUT, y + a * PPM, y + b * PPM,
              lambda Y, X, nz: 0.10 + 0.10 * nz("blotch"), (ID_CAST, ID_MORTAR))
    w.add("D", x - GUT, x + wd + GUT, y - GUT, y + n1 * PPM,
          lambda Y, X, nz: 0.06 + 0.06 * nz("blotch")
          + 0.24 * np.exp(-np.clip(Y - y, 0, None) / (0.22 * PPM)), (ID_CAST, ID_WALL, ID_MORTAR))
    for a in (t1, n2 + TREAD):
        w.add("D", x - GUT, x + wd + GUT, y + (a - 0.04) * PPM, y + a * PPM,
              (lambda a: lambda Y, X, nz: 0.16 * np.exp(-(y + a * PPM - Y) / (0.015 * PPM)))(a),
              (ID_CAST, ID_MORTAR))


# The panes' base under glazing.rooms(): its BASE lifted an eighth. The
# cross windows' small lights draw darker room levels than the other kits'
# two big panes, and at BASE their mean fell to sRGB 46 (red 44), under the
# glass band's 45; lifted, it sits in the band like the other kits'.
GR_GLASS = (56, 61, 64)
# Grey granite, and a red-brown coastal granite on the same maps; cream
# window paint (old linseed white), a brown-red oxide door and carriage
# doors, black iron.
GR_FIXED = {
    ID_BLANK: (52, 52, 52), ID_GLASS: GR_GLASS, ID_FRAME: (198, 192, 176),
    ID_SILL: (150, 148, 142), ID_DOOR: (96, 54, 44), ID_GDOOR: (96, 54, 44),
    ID_GFRAME: (74, 46, 38), ID_HW: (42, 41, 40), ID_SEAL: (34, 33, 32),
    ID_FLOOR: (132, 130, 124),
}
GR_PALETTES = {
    "grey_granite": {**GR_FIXED,
        ID_WALL: (122, 121, 118), ID_WALL2: (132, 124, 119), ID_GR_DARK: (97, 98, 100),
        ID_CAST: (140, 138, 133), ID_FLASH: (132, 130, 126), ID_MORTAR: (166, 164, 158)},
    "red_granite": {**GR_FIXED,
        ID_WALL: (136, 102, 91), ID_WALL2: (148, 108, 94), ID_GR_DARK: (110, 92, 88),
        ID_CAST: (152, 122, 111), ID_FLASH: (144, 116, 106), ID_MORTAR: (168, 162, 154)},
}
GR_SURFACE = {ID_WALL: (0.80, 0.0), ID_WALL2: (0.80, 0.0), ID_GR_DARK: (0.78, 0.0),
              ID_MORTAR: (0.93, 0.0), ID_CAST: (0.76, 0.0), ID_FLASH: (0.78, 0.0),
              ID_SILL: (0.76, 0.0), ID_DOOR: (0.62, 0.0), ID_GDOOR: (0.62, 0.0),
              ID_GFRAME: (0.62, 0.0), ID_HW: (0.55, 0.30)}

# ----------------------------------------------------- kit 4: pesubetoni
# Exposed-aggregate (washed) precast concrete elements, the Finnish base
# storey of about 1965-1990: storey-high elements whose face was washed back
# to its gravel (light grey and white stones with sparse dark grains)
# between thin grey sealant joints, the field running to a square edge with
# only a narrow smooth arris strip at each joint and opening; smooth cast
# reveals. The era's brown timber windows, a fixed light beside a narrow
# louvred vent panel, on a light galvanised sheet sill; cellar lights of
# the same make; a glazed street door in a painted metal frame with a solid
# kick panel and a vent grille over its light, a black pull bar, under a
# canopy with a sheet fascia, in a washed surround on smooth precast steps;
# a timber-boarded up-and-over garage door.
#
# Elements. Every panel edge is an element joint, painted half on each side
# (so any two edges that meet make one joint), and so are the band's top
# and foot: wall_4 is two elements, 1 m and 3 m (the joint at 1 m is
# wall_1's right edge), window_4 and cellar_4 two of 2 m, window_2 one. The
# post takes the other half of the joint on both its faces. The gravel
# needs no blending at the joints: only the smooth arris strips meet there.
PB_CELL = 0.010                  # the fine gravel's lattice: one stone a cell, metres
PB_R = (0.36, 0.62)              # its stones' mean radius, in cells
PB_COARSE = (0.050, 0.42, 0.11, 0.17)   # the sparse coarse layer: cell, share present, radii
PB_ELONG = 0.55                  # a stone up to this much longer than wide
PB_EXPOSE = 0.50                 # a stone stands this share of its radius over the matrix
PB_MATRIX = -0.0035              # the washed matrix under the smooth faces, metres
PB_SEAL = 0.015                  # the sealant joint, half on each element
PB_SEAL_D = 0.006                # its face behind the smooth faces
PB_CHAMFER = 0.009               # each element's smooth arris strip at a joint
PB_MARGIN = 0.0                  # no smooth margin beyond it: the field runs to the arris
PB_OCHAMFER = 0.007              # an opening's arris strip
PB_OMARGIN = 0.0
PB_EDGE = PB_SEAL / 2.0 + PB_CHAMFER + PB_MARGIN   # an element edge's smooth band
(ID_PB_GREY, ID_PB_RED, ID_PB_DARK, ID_PB_WHITE, ID_PB_BROWN,
 ID_PB_JOINT) = range(16, 22)
# the fine gravel's mix by count; the coarse layer's
PB_STONES = ((ID_PB_GREY, 0.42), (ID_PB_WHITE, 0.33), (ID_PB_BROWN, 0.11),
             (ID_PB_RED, 0.04), (ID_PB_DARK, 0.10))
PB_COARSE_STONES = ((ID_PB_DARK, 0.70), (ID_PB_GREY, 0.30))
PB_AGG = (ID_WALL,) + tuple(i for i, _ in PB_STONES)     # the washed field's ids
PB_FACE = PB_AGG + (ID_CAST, ID_PB_JOINT)                # everything on a panel face
# the windows and cellar lights: a louvred vent panel at the left, its
# width, the fixed post beside it; a fixed light filling the rest
PB_VENT = {"window": (0.180, 0.050), "cellar": (0.130, 0.040)}
PB_BLADE = 0.034                 # the vents' blade pitch
# the street door: a painted metal-framed leaf, its light, a solid kick
# panel under it, a vent grille over it, a black pull bar on its free stile
PB_DOOR_LIGHT = (0.680, 1.300, 0.560)  # width, height, foot over the sill
PB_KICK = (0.060, 0.500)         # the kick panel's foot and head over the sill
PB_GRILLE = (1.930, 2.030)       # the vent grille's foot and head over the sill
PB_PULL = (0.72, 1.42, 0.030)    # the pull bar: foot, head over the sill, diameter
PB_LOCK = 0.62                   # the lock cylinder's height over the sill
PB_FASCIA = 0.012                # the canopy fascia's folded drip edge
# the garage: an up-and-over leaf clad in tongue-and-groove boards in a
# chevron, meeting under a cover strip at the centre
PB_GBOARD = 0.095
PB_GHANDLE = 0.95


def pesubetoni_problems():
    """Kit 4's element joints, gravel and openings against the shared
    layout, as sentences; [] when sound (Kit.check)."""
    p = []
    cells = [PB_CELL, PB_COARSE[0]]
    for name, (W, joints) in PANELS.items():
        for cell in cells:
            if abs(W / cell - round(W / cell)) > 1e-9:
                p.append("pesubetoni: the %s region is not whole %.3f m gravel cells wide"
                         % (name, cell))
        for u0, u1, v0, v1 in _region_openings(name):
            room = min(min(abs(u0 - j), abs(u1 - j), abs(W - u1)) for j in joints)
            if room < PB_EDGE + PB_OCHAMFER + 0.10:
                p.append("pesubetoni: an opening in %s leaves under 0.10 m of washed field "
                         "before a joint" % name)
            if STOREY - v1 < PB_EDGE + PB_OCHAMFER + 0.10:
                p.append("pesubetoni: an opening in %s leaves under 0.10 m of washed field "
                         "under the band's top" % name)
    for cell in cells:
        if abs(STOREY / cell - round(STOREY / cell)) > 1e-9:
            p.append("pesubetoni: the storey is not whole %.3f m gravel cells tall" % cell)
    if not 0.0 < PB_R[0] < PB_R[1] <= 0.75 or not 0.0 < PB_COARSE[2] < PB_COARSE[3] <= 0.3:
        p.append("pesubetoni: the stones' radii are out of range")
    if PB_EDGE > JOIN_R0 + 1e-9:
        p.append("pesubetoni: an element edge's smooth band is wider than JOIN_R0")
    if PB_SEAL_D < PB_CHAMFER * 0.5 or PB_MATRIX > 0.0:
        p.append("pesubetoni: the sealant or the matrix stands proud")
    for mix in (PB_STONES, PB_COARSE_STONES):
        if abs(sum(wt for _, wt in mix) - 1.0) > 1e-9:
            p.append("pesubetoni: a gravel mix does not add to one")
    for name, op in (("window", WINDOW), ("cellar", CELLAR)):
        vw, pw = PB_VENT[name]
        light = op.width - 2 * op.karmi - vw - pw
        if not 0.10 <= vw <= 0.22 or light < 2 * vw:
            p.append("pesubetoni: the %s's vent panel is not a narrow one beside a "
                     "wider light" % name)
    gw, gh, gv = PB_DOOR_LIGHT
    lw, lh = DOOR_LEAF
    if not PB_KICK[1] < gv - 0.035 or gv + gh + 0.035 > PB_GRILLE[0] or PB_GRILLE[1] > lh - 0.05:
        p.append("pesubetoni: the door's kick panel, light and grille overlap")
    hu = lw / 2.0 - 0.075               # the hardware stile, from the leaf's centre
    if gw / 2.0 + 0.035 > hu - PB_PULL[2] / 2.0 - 0.005:
        p.append("pesubetoni: the pull bar is not on the stile beside the light")
    if not PB_PULL[0] < 1.05 < PB_PULL[1]:
        p.append("pesubetoni: the pull bar does not span the hand's height")
    return p


def _pb_layer(U, V, seed, cell, radii, mix, present, cols, rows, best, kind, tone, rise):
    """One layer of stones over samples at (U, V) metres, in place: a stone
    in a *present* share of the cells of a *cell*-metre lattice (wrapped by
    *cols* x *rows* cells where given), its centre jittered, its outline an
    ellipse turned at random, *radii* (in cells), its kind drawn from *mix*
    and its tone hashed from its cell; where it stands higher than *best*
    it takes the sample."""
    import numpy as np
    from atlas import hash_unit
    ci = np.floor(U / cell).astype(np.int64)
    cj = np.floor(V / cell).astype(np.int64)
    ids = np.array([i for i, _ in mix], np.uint8)
    cum = np.cumsum([wt for _, wt in mix])
    reach = 1 if radii[1] < 0.75 else 2
    for di in range(-reach, reach + 1):
        for dj in range(-reach, reach + 1):
            i, j = ci + di, cj + dj
            ki = np.mod(i, cols) if cols else i
            kj = np.mod(j, rows) if rows else j
            h = [hash_unit(ki, kj, seed + 7919 * n) for n in range(8)]
            jit = 1.0 - 2.0 * radii[1]
            cx = (i + 0.5 + jit * (h[0] - 0.5)) * cell if present < 1.0 else \
                (i + 0.5 + 0.80 * (h[0] - 0.5)) * cell
            cy = (j + 0.5 + jit * (h[1] - 0.5)) * cell if present < 1.0 else \
                (j + 0.5 + 0.80 * (h[1] - 0.5)) * cell
            r = cell * (radii[0] + (radii[1] - radii[0]) * h[2])
            e = np.sqrt(1.0 + PB_ELONG * h[3])
            th = np.pi * h[4]
            dx, dy = U - cx, V - cy
            x = dx * np.cos(th) + dy * np.sin(th)
            y = dy * np.cos(th) - dx * np.sin(th)
            q2 = (x / (r * e)) ** 2 + (y * e / r) ** 2
            crown = np.sqrt(np.clip(1.0 - q2, 0.0, 1.0))
            top = PB_MATRIX + PB_EXPOSE * r * crown
            take = (q2 < 1.0) & (top > best) & (h[7] < present)
            best[...] = np.where(take, top, best)
            kind[...] = np.where(take, ids[np.minimum(np.searchsorted(cum, h[5]), len(ids) - 1)],
                                 kind)
            tone[...] = np.where(take, 0.86 + 0.28 * h[6], tone)
            rise[...] = np.where(take, crown, rise)


def _pb_stones(U, V, seed, width=None, wrap_v=True):
    """The washed gravel over samples at (U, V) metres: a dense layer of
    fine stones (PB_CELL, PB_STONES) and a sparse coarse one (PB_COARSE,
    mostly dark), wrapped with a region *width* metres wide and the storey
    (wrap_v) so a region tiles. Where stones overlap the higher shows.
    Returns (stone, height, kind, tone, rise): the mask of samples on a
    stone, metres over the smooth faces (the matrix, PB_MATRIX, where none),
    the id, a shade, and 0..1 from a stone's edge to its crown."""
    import numpy as np
    best = np.full(U.shape, -np.inf, np.float32)
    kind = np.full(U.shape, ID_WALL, np.uint8)
    tone = np.ones(U.shape, np.float32)
    rise = np.zeros(U.shape, np.float32)
    for k, (cell, radii, mix, present) in enumerate((
            (PB_CELL, PB_R, PB_STONES, 1.0),
            (PB_COARSE[0], PB_COARSE[2:], PB_COARSE_STONES, PB_COARSE[1]))):
        cols = int(round(width / cell)) if width else None
        rows = int(round(STOREY / cell)) if wrap_v else None
        _pb_layer(U, V, seed + 104729 * k, cell, radii, mix, present, cols, rows,
                  best, kind, tone, rise)
    stone = np.isfinite(best)
    height = np.where(stone, best, PB_MATRIX).astype(np.float32)
    return stone, height, kind, tone, rise


def _pb_field(stones, grain, sand):
    """The washed field's channels from _pb_stones()'s result and two unit
    noises: (mid, shade, height, ao, rough). The matrix (ID_WALL) is the
    cement and fine sand left between the stones, a little rough and
    shadowed; each stone keeps its tone with a faint grain of its own."""
    import numpy as np
    from atlas import smoothstep
    stone, height, kind, tone, rise = stones
    fines = smoothstep(0.8, 2.2, sand)              # the sand grains in the matrix
    mid = np.where(stone, kind, ID_WALL).astype(np.uint8)
    shade = np.where(stone, tone * (1.0 + 0.04 * grain),
                     (1.0 + 0.05 * grain) * (1.0 + 0.10 * fines - 0.05 * (1.0 - fines)))
    height = np.where(stone, height, PB_MATRIX + 0.0005 * fines + 0.0002 * grain)
    ao = np.where(stone, 0.88 + 0.12 * rise, 0.76 + 0.06 * fines)
    rough = np.where(stone, -0.05 * rise, 0.02 * grain)
    return (mid, shade.astype(np.float32), height.astype(np.float32), ao.astype(np.float32),
            rough.astype(np.float32))


def _pb_paint_element(d_joint, d_open, stones, nz):
    """An element face over samples: the sealant within PB_SEAL / 2 of a
    joint (*d_joint*, metres to the joint's centre line), the element's
    smooth arris strip beside it, the opening's arris strip (*d_open*,
    metres outside an opening, negative in it), the washed field elsewhere.
    *nz(key, sx, sy=None)* gives the unit noises. Returns (mid, shade,
    height, ao, rough, parts), parts the masks seal, smooth, field and hole."""
    import numpy as np
    grain, sand = nz("grain", 0.5), nz("sand", 0.22)
    mid, shade, height, ao, rough = _pb_field(stones, grain, sand)
    hole = d_open <= 0.0
    seal = d_joint < PB_SEAL / 2.0
    dj = d_joint - PB_SEAL / 2.0
    jstrip = ~seal & (dj < PB_CHAMFER + PB_MARGIN)
    ostrip = ~hole & (d_open < PB_OCHAMFER + PB_OMARGIN)
    smooth = ~seal & ~hole & (jstrip | ostrip)
    # the strip's face: level with the stones' crowns, its arris rounded
    # down toward the joint or the opening over its first few millimetres
    jh = -0.003 * (1.0 - np.clip(dj / 0.004, 0.0, 1.0))
    oh = -0.003 * (1.0 - np.clip(d_open / 0.004, 0.0, 1.0))
    s_shade = ((1.0 + 0.030 * nz("mottle", 9.0) + 0.020 * grain)
               * (1.0 - 0.06 * np.exp(-np.minimum(np.abs(dj), np.abs(d_open)) / 0.003)))
    mid = np.where(smooth | hole, ID_CAST, mid)
    shade = np.where(smooth | hole, s_shade, shade)
    height = np.where(smooth, np.where(jstrip, jh, 0.0) + np.where(ostrip, oh, 0.0)
                      + 0.0002 * grain, height)
    height = np.where(hole, 0.0, height)
    # the field's edge: a step down from the strip to the matrix
    edge = np.minimum(np.where(seal, 1.0, dj - PB_CHAMFER - PB_MARGIN),
                      d_open - PB_OCHAMFER - PB_OMARGIN)
    ao = np.where(smooth | hole, 1.0,
                  ao * (1.0 - 0.10 * np.exp(-np.clip(edge, 0.0, None) / 0.004)))
    rough = np.where(smooth | hole, -0.04 + 0.02 * grain, rough)
    # the sealant: a grey elastic bead, slightly concave, shadowed at its lips
    sv = np.clip(d_joint / (PB_SEAL / 2.0), 0.0, 1.0)
    mid = np.where(seal, ID_PB_JOINT, mid)
    shade = np.where(seal, (1.0 + 0.04 * grain) * (1.0 - 0.18 * sv ** 4), shade)
    height = np.where(seal, -PB_SEAL_D - 0.0012 * (1.0 - sv ** 2), height)
    ao = np.where(seal, 0.70 - 0.12 * sv ** 4, ao)
    rough = np.where(seal, 0.0, rough)
    field = ~seal & ~smooth & ~hole
    return (mid.astype(np.uint8), shade.astype(np.float32), height.astype(np.float32),
            ao.astype(np.float32), rough.astype(np.float32),
            {"seal": seal, "smooth": smooth, "field": field, "hole": hole})


def pesubetoni_wall(S):
    """Kit 4's panel finish on (U, V) in metres: the elements' joints at
    the region's panel joints and at the band's top and foot (half on each
    side), each element's arris strip beside them and round the openings,
    the washed gravel (_pb_stones(), wrapped with the region) between.
    Weather: a film of dirt that lodges in the matrix more than on the
    stones, runs from the top joint where water leaves the element above,
    sparse algae in the field; the runs under the sills are the drip
    part's."""
    import numpy as np
    from atlas import smoothstep
    U, V, W = S.U, S.V, S.width
    d_joint = np.full(U.shape, np.inf)
    for j in PANELS[S.name][1] + (W,):
        dd = np.abs(U - j)
        d_joint = np.minimum(d_joint, np.minimum(dd, W - dd))
    d_joint = np.minimum(d_joint, np.minimum(V, STOREY - V))
    d_open = np.full(U.shape, np.inf)
    for h in _region_openings(S.name):
        d_open = np.minimum(d_open, _sd_rect(U, V, h))
    stones = _pb_stones(U, V, _seed(S.name, "gravel") % 99991, width=W)

    def nz(key, sx, sy=None):
        return S.noise(key, sx, sy)
    mid, shade, height, ao, rough, parts = _pb_paint_element(d_joint, d_open, stones, nz)
    # the element's own cast: broad, faint differences in the wash and the mix
    cloud = S.noise("cloud", 40.0, fade=True)
    wash = S.noise("washdepth", 14.0, 10.0, fade=True)
    field = parts["field"]
    shade = np.where(field, shade * (1.0 + 0.025 * cloud) * (1.0 + 0.02 * wash), shade)
    height = np.where(field, height + 0.0005 * wash, height)
    S.put(mid, shade, ao, height, rough)
    # weather, the catalog's moderate level: a film of dirt, thicker in the
    # matrix; runs from the top joint; sparse algae; nothing that follows
    # the ground
    blotch = smoothstep(-1.5, 1.5, S.noise("blotch", 24.0, fade=True))
    runs = smoothstep(0.2, 1.4, S.noise("runs", 0.8, 30.0))
    long_ = smoothstep(0.4, 1.8, S.noise("longruns", 1.0, 70.0))
    speck = smoothstep(1.3, 2.2, S.noise("speck", 1.2))
    under = np.clip(STOREY - PB_EDGE - V, 0.0, None)
    matrix = mid == ID_WALL
    D = (0.05 + 0.06 * blotch + 0.06 * speck + np.where(matrix, 0.06, 0.0)
         + 0.20 * runs * np.exp(-under / 0.40) + 0.08 * long_ * np.exp(-under / 1.2)
         + 0.06 * np.exp(-under / 0.05))
    D = np.where(parts["seal"], 0.06 + 0.05 * blotch, D)
    G = np.where(field, 0.10 * smoothstep(1.4, 2.5, S.noise("algae", 5.0, 3.0))
                 * (0.5 + 0.5 * blotch), 0.0)
    Wf = 0.02 * S.noise("wash", 1.5, 40.0)
    hole = parts["hole"]
    S.weather("D", np.where(hole, 0.0, D).astype(np.float32))
    S.weather("G", np.where(hole, 0.0, G).astype(np.float32))
    S.weather("W", np.where(hole, 0.0, Wf).astype(np.float32))


def _pb_vent(u, v, box_, mid, shade, height, ao):
    """A louvred vent over the *box_* mask of the arrays: timber blades
    (ID_FRAME) PB_BLADE apart, each leaning out at its foot, over dark
    slots (ID_SEAL); a blade's face rises from its top edge down."""
    import numpy as np
    t = np.mod(v, PB_BLADE) / PB_BLADE
    slot = box_ & (t < 0.30)
    blade = box_ & ~slot
    tb = np.clip((t - 0.30) / 0.70, 0.0, 1.0)
    mid[blade] = ID_FRAME
    height[blade] = (0.004 + 0.010 * (1.0 - tb))[blade]
    shade[blade] = (0.94 + 0.06 * (1.0 - tb))[blade]
    ao[blade] = (0.78 + 0.22 * (1.0 - tb))[blade]
    mid[slot] = ID_SEAL
    height[slot] = 0.0
    shade[slot] = 0.60
    ao[slot] = 0.45


def pesubetoni_window(c, w, X0, Y0, op, kit=None):
    """Kit 4's openings on their closing faces, in varnished brown timber
    (ID_FRAME): a narrow louvred vent panel at the left (PB_VENT), a fixed
    post beside it, and one glazed light in its sash over the rest; the
    window and the cellar light are the same make at their own sizes."""
    import numpy as np
    Wm, Hm = op.width, op.height
    sy, sx, Y, X = c.field(X0, X0 + Wm * PPM, Y0, Y0 + Hm * PPM)
    u, v = (X - X0) / PPM, (Y - Y0) / PPM
    k, s = op.karmi, op.sash
    sd_k = np.minimum(np.minimum(u, Wm - u), np.minimum(v, Hm - v))
    mid = np.full(u.shape, ID_FRAME, np.uint8)
    height = np.where(sd_k < k, 0.016, 0.010).astype(np.float32)
    height = np.where(sd_k < 0.6 / PPM, 0.016 * sd_k / (0.6 / PPM), height)
    shade = np.ones(u.shape, np.float32)
    ao = np.ones(u.shape, np.float32)
    vw, pw = PB_VENT["cellar" if op is CELLAR else "window"]
    post = (u >= k + vw) & (u < k + vw + pw)
    height = np.where(post & (sd_k >= k), 0.016, height)
    sash = (k + vw + pw, Wm - k, k, Hm - k)
    gap = (np.abs(_sd_rect(u, v, sash)) < 0.004) & (sd_k >= k)
    pane = (sash[0] + s, sash[1] - s, sash[2] + op.rail, sash[3] - s)
    sd = _sd_rect(u, v, pane)
    glass = sd < 0.0
    mid[glass] = ID_GLASS
    height[glass] = 0.0
    ao[glass] = 0.92
    bead = (sd >= 0.0) & (sd < 0.010)              # the glazing bead and putty line
    height[bead] = np.minimum(height[bead], 0.004 + 0.5 * sd[bead])
    shade[bead] *= 0.88
    # the vent: blades in a slim frame of their own
    vent = (u > k + 0.012) & (u < k + vw - 0.012) & (v > k + 0.012) & (v < Hm - k - 0.012)
    _pb_vent(u, v - (k + 0.012), vent, mid, shade, height, ao)
    shade[gap] *= 0.45
    height[gap] -= 0.004
    ao[gap] = np.minimum(ao[gap], 0.7)
    ao *= 1.0 - 0.26 * np.exp(-sd_k / 0.05)
    c.mid[sy, sx], c.shade[sy, sx] = mid, shade
    c.ao[sy, sx], c.height[sy, sx] = ao, height
    c.rough_var[sy, sx] = 0.0
    w.add("D", X0, X0 + Wm * PPM, Y0, Y0 + (k + op.rail) * PPM,
          lambda Yy, Xx, nz: 0.06 + 0.08 * nz("blotch"), (ID_FRAME,))
    w.add("F", X0, X0 + Wm * PPM, Y0, Y0 + Hm * PPM,
          lambda Yy, Xx, nz: 0.06 + 0.06 * nz("big"), (ID_FRAME,))


def pesubetoni_drip(c, w, X0, Ys, Wpx):
    """Under kit 4's openings: the sheet sill's nose and its runs
    (paint_sill_drip()), on the washed field and the arris strips alike."""
    paint_sill_drip(c, w, X0, Ys, Wpx, ids=PB_FACE)


def _pb_local_element(c, cache, sy, sx, u, v, d_edge, seed, d_open=None):
    """A washed-aggregate element on a slice of a region that does not tile
    (a surround, a base): *d_edge* metres in from its arrises, which carry
    its arris strip but no sealant; *d_open* as _pb_paint_element()'s.
    Returns _pb_paint_element()'s."""
    import numpy as np
    stones = _pb_stones(u, v, seed, wrap_v=False)

    def nz(key, sxp, syp=None):
        return _nz(c, cache, _seed("pb", key) % 9973, sxp, syp)[sy, sx]
    d_open = np.full(u.shape, np.inf) if d_open is None else d_open
    return _pb_paint_element(d_edge + PB_SEAL / 2.0, d_open, stones, nz)


def _put_channels(c, sy, sx, mask, e):
    """Write a painter's channels *e* (mid, shade, height, ao, rough, ...:
    _pb_paint_element()'s or _ks_paint_boards()'s) into the canvas slice
    where *mask*."""
    import numpy as np
    for arr, val in zip((c.mid, c.shade, c.height, c.ao, c.rough_var), e[:5]):
        arr[sy, sx] = np.where(mask, val, arr[sy, sx])


def pesubetoni_lining(c, w):
    """Kit 4's street door reveal: the surround's smooth cast return to the
    frame, U the depth from its face, darker inward."""
    sy, sx, u, v = _local(c, REGIONS["lining"])
    shade, height = _cast(c, {}, sy, sx, u)
    c.mid[sy, sx] = ID_CAST
    c.shade[sy, sx] = shade * (1.0 - 1.6 * u)
    c.ao[sy, sx] = 1.0 - 2.4 * u
    c.height[sy, sx] = height
    c.rough_var[sy, sx] = -0.04


def pb_metal_leaf(c, cache, sy, sx, u, v, leaf_r, leaf, shade, height, rough):
    """A painted metal-framed leaf (paint_door_front(leaf=)): stiles and
    rails of one section, the leaf's edges rounded, a faint wave in the
    paint; the light, kick panel and grille are pesubetoni_door()'s."""
    import numpy as np
    wave = _nz(c, cache, 91, 24.0, 3.0)[sy, sx]
    fine = _nz(c, cache, 92, 0.6)[sy, sx]
    edge = np.clip(-_sd_rect(u, v, leaf_r) / 0.010, 0.0, 1.0)
    shade[leaf] = ((1.0 + 0.012 * wave + 0.008 * fine) * (0.90 + 0.10 * edge))[leaf]
    height[leaf] = (0.008 + 0.004 * edge)[leaf]
    rough[leaf] = (0.02 * wave)[leaf]


def pesubetoni_door(c, w, cache, kit):
    """Kit 4's street door: a painted metal-framed leaf (pb_metal_leaf())
    with a tall light (PB_DOOR_LIGHT), a solid sheet kick panel under it
    and a vent grille over it, a black pull bar and a lock cylinder on its
    free stile (the first kit's lever and plate taken off), in a frame of
    its own colour; a washed-aggregate surround with arris strips at its
    edges and round the opening; the canopy's edge a sheet fascia."""
    import numpy as np
    paint_door_front(c, w, cache, kit, surround=_cast, casing=0.0, leaf=pb_metal_leaf,
                     light=PB_DOOR_LIGHT)
    rect = REGIONS["door_front"]
    sy, sx, u, v = _local(c, rect)
    W, H = DOOR_W, DOOR_LEAF_SPAN
    ow, oh = DOOR_OPEN
    lw, lh = DOOR_LEAF
    notch = (W / 2 - ow / 2, W / 2 + ow / 2, -1.0, oh)
    leaf_r = (W / 2 - lw / 2, W / 2 + lw / 2, -1.0, lh)
    sd_n, sd_l = _sd_rect(u, v, notch), _sd_rect(u, v, leaf_r)
    leaf = (sd_n < 0.0) & (sd_l < 0.0)
    mid, shade, height = c.mid[sy, sx], c.shade[sy, sx], c.height[sy, sx]
    ao, rough = c.ao[sy, sx], c.rough_var[sy, sx]
    hu = leaf_r[1] - 0.075
    # the frame in the leaf's paint: a metal door's frame is of a piece with it
    mid[(sd_n < 0.0) & (mid == ID_FRAME)] = ID_DOOR
    # take the first kit's lever and plate off the stile
    hw = leaf & (mid == ID_HW)
    mid[hw] = ID_DOOR
    ao[hw] = 1.0
    pb_metal_leaf(c, cache, sy, sx, u, v, leaf_r, hw, shade, height, rough)
    # where the lever crossed the light, the light's bead and glass again
    gw, gh, gv = PB_DOOR_LIGHT
    sd_g = _sd_rect(u, v, (W / 2 - gw / 2, W / 2 + gw / 2, gv, gv + gh))
    bead, glass = hw & (sd_g >= 0.0) & (sd_g < 0.035), hw & (sd_g < 0.0)
    height[bead], shade[bead] = 0.016, 1.04
    mid[glass], height[glass], shade[glass], ao[glass] = ID_GLASS, 0.006, 1.0, 0.9
    # the kick panel: a flat sheet in a groove; the grille: slots in the top rail
    gw = PB_DOOR_LIGHT[0]
    inner = (np.abs(u - W / 2) < gw / 2 + 0.035)
    kick = leaf & inner & (v > PB_KICK[0]) & (v < PB_KICK[1])
    sd_k = -_sd_rect(u, v, (W / 2 - gw / 2 - 0.035, W / 2 + gw / 2 + 0.035, PB_KICK[0], PB_KICK[1]))
    mid[kick] = ID_SILL
    height[kick] = (0.006 + 0.002 * np.clip(sd_k / 0.006, 0.0, 1.0))[kick]
    shade[kick] = (1.0 - 0.10 * np.exp(-np.clip(sd_k, 0.0, None) / 0.004))[kick]
    grille = leaf & inner & (v > PB_GRILLE[0]) & (v < PB_GRILLE[1])
    gt = np.mod(u - (W / 2 - gw / 2 - 0.035), 0.022) / 0.022
    slot = grille & (gt < 0.45) & (v > PB_GRILLE[0] + 0.012) & (v < PB_GRILLE[1] - 0.012)
    height[grille] = 0.010
    shade[grille] = 0.96
    mid[slot] = ID_SEAL
    height[slot] = 0.004
    shade[slot] = 0.8
    ao[slot] = 0.5
    # the pull bar on two stand-offs, the lock cylinder under it
    f0, f1, dia = PB_PULL
    bar = leaf & (np.abs(u - hu) < dia / 2.0) & (v > f0) & (v < f1)
    feet = leaf & (np.abs(u - hu) < 0.015) & ((np.abs(v - f0 - 0.05) < 0.015)
                                              | (np.abs(v - f1 + 0.05) < 0.015))
    cyl = leaf & (np.hypot(u - hu, v - PB_LOCK) < 0.018)
    for m, hh in ((feet, 0.030), (bar, 0.050), (cyl, 0.014)):
        mid[m] = ID_HW
        height[m] = hh
        ao[m] = 1.0
        rough[m] = 0.0
    shade[bar] = (1.0 + 0.12 * np.cos((u - hu) / (dia / 2.0) * np.pi / 2.0))[bar]
    shade[feet | cyl] = 0.95
    # the canopy's front: a sheet fascia with a folded drip edge
    cw, ct, _r = CANOPY
    canopy = ((np.abs(u - W / 2) <= cw / 2 + 0.01) & (v >= CANOPY_FOOT - 0.01)
              & (v <= CANOPY_FOOT + ct + 0.01))
    mid[canopy] = ID_SILL
    fold = canopy & (v < CANOPY_FOOT + PB_FASCIA)
    shade[canopy] = 1.0
    shade[fold] = 0.82
    height[canopy] = 0.004
    height[fold] = 0.006
    rough[canopy] = 0.0
    # the washed-aggregate surround: what the first kit cast, but the canopy
    surr = (sd_n >= 0.0) & ~canopy
    d_edge = np.minimum(np.minimum(u, W - u), H - v)
    e = _pb_local_element(c, cache, sy, sx, u, v, d_edge, 4101, d_open=sd_n)
    for arr, val in zip((mid, shade, height, ao, rough), e[:5]):
        arr[surr] = val[surr]
    x, y, wd, hd = rect
    w.add("D", x - GUT, x + wd + GUT, y - GUT, y + hd + GUT,
          lambda Y, X, nz: 0.04 + 0.05 * nz("blotch"), PB_AGG)
    w.add("D", x, x + wd, y + (CANOPY_FOOT - 0.01) * PPM, y + (CANOPY_FOOT + ct) * PPM,
          lambda Y, X, nz: 0.05 + 0.06 * nz("blotch"), (ID_SILL,))


def pesubetoni_door_side(c, w, cache):
    """Kit 4's street door sides: the surround's and the step blocks' smooth
    cast returns (paint_door_side()), over a washed-aggregate base under the
    lower step, a joint across its top, its front arris stripped smooth."""
    import numpy as np
    paint_door_side(c, w, cache)
    sy, sx, u, v = _local(c, REGIONS["door_side"])
    b0 = DOOR_SILL - 2 * RISER
    d_edge = np.clip(np.minimum(b0 - PB_SEAL / 2.0 - v, ROLES["door"].reach - u), 0.0, None)
    e = _pb_local_element(c, cache, sy, sx, u, v, d_edge, 4102)
    _put_channels(c, sy, sx, v < b0 - PB_SEAL / 2.0, e)
    _pb_joint(c, sy, sx, np.abs(v - b0) < PB_SEAL / 2.0)


def _pb_joint(c, sy, sx, mask):
    """A sealant joint over the *mask* of a slice (a base under its step)."""
    import numpy as np
    for arr, val in ((c.mid, ID_PB_JOINT), (c.height, -PB_SEAL_D), (c.ao, 0.62),
                     (c.shade, 0.92), (c.rough_var, 0.0)):
        arr[sy, sx] = np.where(mask, val, arr[sy, sx])


def pesubetoni_steps(c, w, cache):
    """Kit 4's street door base and steps unrolled (paint_steps()): smooth
    precast step blocks on a washed-aggregate base, a joint across the
    base's top under the lower riser."""
    import numpy as np
    paint_steps(c, w, cache)
    rect = REGIONS["steps"]
    sy, sx, u, v = _local(c, rect)
    b0 = DOOR_SILL - 2 * RISER
    d_edge = np.clip(np.minimum(b0 - PB_SEAL / 2.0 - v, np.minimum(u, DOOR_W - u)), 0.0, None)
    e = _pb_local_element(c, cache, sy, sx, u, v, d_edge, 4103)
    _put_channels(c, sy, sx, v < b0 - PB_SEAL / 2.0, e)
    _pb_joint(c, sy, sx, np.abs(v - b0) < PB_SEAL / 2.0)
    x, y, wd, hd = rect
    w.add("D", x - GUT, x + wd + GUT, y - GUT, y + b0 * PPM,
          lambda Y, X, nz: 0.06 + 0.06 * nz("blotch"), PB_AGG)


def pb_garage_leaf(c, cache, sy, sx, u, v, door, panel, mid, shade, height, ao):
    """Kit 4's garage door (paint_garage(door=)): an up-and-over leaf clad
    in stained tongue-and-groove boards PB_GBOARD wide laid in a chevron,
    each half's boards rising toward the centre at 45 degrees and meeting
    under a vertical cover strip, each board its own tone; a turn handle
    with its lock plate at mid width, a bottom seal."""
    import numpy as np
    from atlas import hash_unit
    u0, u1, sf, oh = door
    cx = (u0 + u1) / 2.0
    a = (np.abs(u - cx) + (v - sf)) * np.sqrt(0.5)   # across the boards
    k = np.floor(a / PB_GBOARD).astype(np.int64)
    bu = a - k * PB_GBOARD
    groove = np.minimum(bu, PB_GBOARD - bu) < 0.004
    t = hash_unit(k, (u > cx).astype(np.int64), 6101)
    grain = _nz(c, cache, 95, 0.5, 6.0)[sy, sx]
    shade[panel] = ((0.90 + 0.18 * t) * (1.0 + 0.04 * grain)
                    * np.where(groove, 0.60, 1.0))[panel]
    height[panel] = (np.where(groove, 0.006, 0.010) + 0.0003 * grain)[panel]
    ao[panel] = np.where(groove, 0.82, 1.0)[panel]
    strip = panel & (np.abs(u - cx) < 0.030)
    mid[strip] = ID_GFRAME
    height[strip] = 0.015
    shade[strip] = 1.0
    ao[strip] = 1.0
    hv = sf + PB_GHANDLE
    plate = panel & (np.abs(u - cx) < 0.030) & (np.abs(v - hv) < 0.075)
    grip = panel & (np.abs(u - cx) < 0.10) & (np.abs(v - hv) < 0.013)
    for m, hh in ((plate, 0.020), (grip, 0.034)):
        mid[m] = ID_HW
        height[m] = hh
        shade[m] = 1.0
        ao[m] = 1.0
    seal = panel & (v < sf + 0.03)
    mid[seal] = ID_SEAL
    shade[seal] = 1.0


def pesubetoni_garage(c, w, cache, kit):
    """Kit 4's garage: the chevron-boarded up-and-over door (pb_garage_leaf())
    in its brown steel frame (paint_garage()); the surround a washed-
    aggregate precast frame with arris strips at its edges and round the
    opening, over a washed base under the sill, a joint across its top; the
    floor slab on the sill is door_floor.py's."""
    import numpy as np
    paint_garage(c, w, cache, kit, surround=_cast, door=pb_garage_leaf)
    rect = REGIONS["garage"]
    sy, sx, u, v = _local(c, rect)
    W, H = GARAGE_W, GARAGE_H
    ow, oh = GARAGE_OPEN
    surr = c.mid[sy, sx] == ID_CAST
    sd_o = _sd_rect(u, v, (W / 2 - ow / 2 - GARAGE_FRAME, W / 2 + ow / 2 + GARAGE_FRAME,
                           GARAGE_SILL, oh + GARAGE_FRAME))
    base = v < GARAGE_SILL
    d_edge = np.minimum(np.minimum(np.minimum(u, W - u), H - v),
                        np.abs(v - GARAGE_SILL) - PB_SEAL / 2.0)
    e = _pb_local_element(c, cache, sy, sx, u, v, np.clip(d_edge, 0.0, None), 4104,
                          d_open=np.where(base, np.inf, sd_o))
    _put_channels(c, sy, sx, surr, e)
    _pb_joint(c, sy, sx, surr & (np.abs(v - GARAGE_SILL) < PB_SEAL / 2.0))
    x, y, wd, hd = rect
    w.add("D", x - GUT, x + wd + GUT, y - GUT, y + hd + GUT,
          lambda Y, X, nz: 0.03 + 0.05 * nz("blotch"), PB_AGG)


def pesubetoni_post(c, w, cache=None, kit=None):
    """Kit 4's corner post: a washed-aggregate corner element, U across each
    face from the mounting plane (0) to the corner (the post's width): the
    other half of the panels' joint at U = 0 and of the bands' at its top
    and foot, the arris strip beside each, the corner's arris rounded on a
    strip of its own. Both faces sample the same texels, so the post is
    symmetric about its diagonal."""
    import numpy as np
    from atlas import smoothstep
    x, y, wd, hd = REGIONS["post"]
    sy, sx, Y, X = c.field(x - GUT, x + wd + GUT, y - GUT, y + hd + GUT)
    ss = c.ss
    rows, cols = int(round(STOREY * PPM * ss)), 16 * ss
    iv = np.floor(np.mod((Y - y) * ss, rows)).astype(np.int64)
    iu = np.floor(np.mod((X - x) * ss, cols)).astype(np.int64)
    V = (iv + 0.5) / (ss * PPM)
    Wp = ROLES["post"].width
    U = np.clip((X - x) / PPM, 0.0, Wp)

    def nz(key, sxp, syp=None):
        syp = sxp if syp is None else syp
        return _periodic(_seed("pesubetoni_post", key), rows, cols, sxp * ss, syp * ss)[iv, iu]
    d_joint = np.minimum(U, np.minimum(V, STOREY - V))
    stones = _pb_stones(U, V, 4105)
    mid, shade, height, ao, rough, parts = _pb_paint_element(d_joint, Wp - U, stones, nz)
    # the corner is an arris (d_open 0 there), not an opening: no hole
    corner = Wp - U < 1e-6
    mid = np.where(corner, ID_CAST, mid)
    c.mid[sy, sx], c.shade[sy, sx], c.height[sy, sx] = mid, shade, height
    c.ao[sy, sx], c.rough_var[sy, sx] = ao, rough
    under = np.clip(STOREY - PB_EDGE - V, 0.0, None)
    streak = nz("streak", 0.8, 30.0)
    D = (0.05 + 0.05 * smoothstep(-1.5, 1.5, nz("blotch", 24.0))
         + np.where(mid == ID_WALL, 0.06, 0.0)
         + 0.20 * smoothstep(0.3, 1.5, streak) * np.exp(-under / 0.45))
    c.weather.f["D"][sy, sx] += np.where(parts["seal"], 0.06, D).astype(np.float32)
    c.weather.f["W"][sy, sx] += (0.02 * streak).astype(np.float32)


# The panes' base under glazing.rooms(): its BASE lifted a tenth. At BASE the
# one big light per window drew a mean of sRGB (45, 48, 50), its red on the
# glass band's floor; lifted, every channel sits inside the band.
PB_GLASS = (55, 59, 63)
# The gravel's colours by variant: light grey natural gravel (grey and
# white granite and quartz, a little warm and pink stone, sparse dark
# grains) in a light cement; and a brown sea-bed gravel on the same maps.
# Fixed round them: varnished brown timber windows on a galvanised sheet
# sill, a door frame in a muted blue-grey paint, a black pull bar, a
# stained timber garage door, grey sealant.
PB_FIXED = {
    ID_BLANK: (52, 52, 52), ID_GLASS: PB_GLASS, ID_FRAME: (104, 68, 44),
    ID_SILL: (150, 151, 148), ID_DOOR: (84, 100, 110), ID_HW: (40, 40, 40),
    ID_GDOOR: (118, 84, 56), ID_GFRAME: (72, 58, 48), ID_SEAL: (34, 33, 32),
    ID_FLOOR: (132, 130, 124), ID_PB_JOINT: (112, 112, 109),
}
PB_PALETTES = {
    "grey_gravel": {**PB_FIXED,
        ID_WALL: (176, 175, 170), ID_CAST: (180, 179, 174), ID_FLASH: (174, 173, 168),
        ID_PB_GREY: (158, 158, 156), ID_PB_WHITE: (210, 209, 204), ID_PB_BROWN: (178, 170, 158),
        ID_PB_RED: (172, 148, 138), ID_PB_DARK: (50, 50, 52)},
    "brown_gravel": {**PB_FIXED,
        ID_WALL: (156, 146, 132), ID_CAST: (168, 160, 148), ID_FLASH: (162, 154, 143),
        ID_PB_GREY: (136, 126, 114), ID_PB_WHITE: (186, 176, 160), ID_PB_BROWN: (140, 112, 86),
        ID_PB_RED: (150, 106, 84), ID_PB_DARK: (66, 58, 52)},
}
PB_SURFACE = {ID_WALL: (0.95, 0.0), ID_PB_GREY: (0.72, 0.0), ID_PB_RED: (0.70, 0.0),
              ID_PB_DARK: (0.64, 0.0), ID_PB_WHITE: (0.58, 0.0), ID_PB_BROWN: (0.76, 0.0),
              ID_CAST: (0.84, 0.0), ID_FLASH: (0.84, 0.0), ID_PB_JOINT: (0.72, 0.0),
              ID_FRAME: (0.55, 0.0), ID_SILL: (0.42, 0.55), ID_DOOR: (0.45, 0.0),
              ID_HW: (0.40, 0.0), ID_GDOOR: (0.72, 0.0), ID_GFRAME: (0.55, 0.0)}

# --------------------------------------------------- kit 5: kuitusementti
# Through-coloured fibre-cement boards on a ventilated batten frame, the
# Finnish dark base storey of about 2000 to now: storey-high boards in a
# stack bond, open vertical joints with the black backing showing in them,
# colour-matched rivets on the battens, a sheet Z-flashing in each band's
# top joint; single-light aluminium-clad windows and cellar lights in dark
# powder-coated frames, every opening trimmed in folded aluminium of the
# same coat (reveal flashings with a narrow return on the face) over a
# natural aluminium sheet sill; a fully glazed aluminium street door with a
# long stainless pull bar in a board-clad portal under a slim steel canopy,
# on precast steps; a sectional garage door of flush sections; sheet-metal
# corner profiles on the posts.
#
# Boards. Every panel edge is an open joint, half on each board, and so is
# the band's foot; its top carries the Z-flashing, so stacked bands meet on
# one horizontal joint, the floor line. The vertical joints run on the
# openings' jamb lines (KS_JOINTS): the boards over and under an opening
# are as wide as it, wall_4 is four boards of 1 m, window_2 a 0.40 board
# each side of the window's column, cellar_4 0.60 boards beside the 0.80
# lights' columns. No board crosses a panel edge, so the boards need no
# blending at the joints. The rivets sit on the battens behind each board's
# edges (KS_RIVET_IN in) and on battens evenly between them at most KS_RAIL
# apart (a 1 m board's middle), in rows at most KS_ROW apart; every full-height board has the same rows,
# so the two boards at any panel edge show the same fixings.
KS_JOINT = 0.010                 # an open joint's width, half on each board
KS_JOINT_D = 0.020               # its depth to the black backing
KS_JOINTS = {"wall": (0.0, 1.0, 2.0, 3.0), "window": (0.0, 0.4, 1.6),
             "cellar": (0.0, 0.6, 1.4)}
KS_ZFLASH = 0.022                # the Z-flashing's nose at a band's top
KS_ZRELIEF = 0.006               # standing this proud of the boards
KS_RIVET_IN = 0.040              # a rivet's centre in from a board's edge
KS_RIVET_R = 0.0070              # its head's radius
KS_RAIL = 0.62                   # a board wider than this has a middle batten
KS_ROW = 0.55                    # rivet rows at most this apart
KS_ROW_END = 0.070               # the end rows this far in from a board's ends
KS_LIP = 0.022                   # a reveal flashing's return on the face round an opening
KS_TONE = 0.04                   # boards' tone spread (batches)
KS_EDGE = 0.020                  # a clad portal's sheet corner profile on its face
(ID_KS_JOINT, ID_KS_RIVET, ID_KS_STEP) = range(22, 25)
KS_BOARD_IDS = (ID_WALL, ID_KS_RIVET, ID_KS_JOINT)
# the windows: an aluminium-clad frame, one sash (the cellar lights fixed),
# a black gasket round the glass
KS_FRAME = {"window": 0.060, "cellar": 0.050}
KS_SASH = 0.052
KS_GASKET = 0.006
# the street door: an aluminium leaf, stiles and top rail KS_STILE, a deep
# bottom rail; the glass between; a stainless pull bar on the free stile
KS_STILE = 0.100
KS_BOTTOM = 0.240
KS_PULL = (0.78, 1.88, 0.032)    # foot, head over the sill, diameter
KS_LOCK = 0.64
# the garage: a sectional door of flush steel sections, each with one shallow
# groove along its middle
KS_GSECTIONS = 4


def _ks_boards(name):
    """The boards of panel region *name* as (u0, u1, v0, v1) in metres: one
    between each pair of KS_JOINTS (the last runs to the region's width),
    stopping at an opening's sill face and starting again over its head
    where the column is the opening's."""
    W = PANELS[name][0]
    js = list(KS_JOINTS[name]) + [W]
    holes = _region_openings(name)
    out = []
    for a, b in zip(js[:-1], js[1:]):
        cut = [h for h in holes if abs(h[0] - a) < 1e-9 and abs(h[1] - b) < 1e-9]
        if cut:
            out += [(a, b, 0.0, cut[0][2]), (a, b, cut[0][3], STOREY)]
        else:
            out.append((a, b, 0.0, STOREY))
    return out


def _ks_rivets(board, top=STOREY - KS_ZFLASH):
    """(columns, rows) of a board's rivets, metres: on the battens behind
    its edges and, where those are more than KS_RAIL apart, evenly between
    them (a 1 m board's middle); rows from KS_ROW_END
    over its foot to KS_ROW_END under its top (or under *top*, the
    Z-flashing, if lower), evenly, at most KS_ROW apart."""
    import math
    u0, u1, v0, v1 = board
    a, b = u0 + KS_RIVET_IN, u1 - KS_RIVET_IN
    m = max(1, int(math.ceil((b - a) / KS_RAIL - 1e-9)))
    cols = [a + (b - a) * k / m for k in range(m + 1)]
    lo, hi = v0 + KS_ROW_END, min(v1, top) - KS_ROW_END
    n = max(1, int(math.ceil((hi - lo) / KS_ROW - 1e-9)))
    return cols, [lo + (hi - lo) * k / n for k in range(n + 1)]


def _ks_board_field(U, V, boards, holes, top=STOREY, foot=True, seed=0):
    """Per sample of a board-clad face: (idx, d_joint, d_rivet, d_open):
    the board under it (-1 none, an opening), metres to the nearest edge
    of its board that is a joint (not one on an opening, nor *top*, the
    flashing's; the face's foot only if *foot*), to the nearest rivet
    centre, and the signed distance to the nearest opening (negative in
    it)."""
    import numpy as np
    idx = np.full(U.shape, -1, np.int64)
    d_joint = np.full(U.shape, np.inf)
    d_rivet = np.full(U.shape, np.inf)
    d_open = np.full(U.shape, np.inf)
    for h in holes:
        d_open = np.minimum(d_open, _sd_rect(U, V, h))
    on_hole = lambda v: any(abs(v - h[2]) < 1e-9 or abs(v - h[3]) < 1e-9 for h in holes)  # noqa: E731
    for i, b in enumerate(boards):
        u0, u1, v0, v1 = b
        m = (U >= u0 - 1e-9) & (U < u1) & (V >= v0 - 1e-9) & (V < v1)
        if not m.any():
            continue
        idx[m] = i
        dd = np.minimum(U - u0, u1 - U)
        if not on_hole(v0) and (v0 > 1e-9 or foot):
            dd = np.minimum(dd, V - v0)
        if not on_hole(v1) and v1 < top - 1e-9:
            dd = np.minimum(dd, v1 - V)
        d_joint = np.where(m, dd, d_joint)
        cols, rows = _ks_rivets(b, top=min(top, STOREY - KS_ZFLASH))
        du = np.min([np.abs(U - x) for x in cols], axis=0)
        dv = np.min([np.abs(V - y) for y in rows], axis=0)
        d_rivet = np.where(m, np.hypot(du, dv), d_rivet)
    return idx, d_joint, d_rivet, d_open


def _ks_paint_boards(idx, d_joint, d_rivet, d_open, nz, tone_seed, lip=True):
    """A board-clad face's channels from _ks_board_field()'s: the boards'
    through-coloured face (a tone per board, faint clouding, fine fibre
    streaks along the board), the open joints (black backing, deep), the
    rivet heads, and round each opening the reveal flashing's return
    (KS_LIP, in the frames' paint, ID_FRAME) where *lip*. *nz(key, sx, sy=None, fade=False)*
    gives the unit noises. Returns (mid, shade, height, ao, rough, parts),
    parts the masks board, joint, rivet, lip and hole."""
    import numpy as np
    from atlas import smoothstep, hash_unit
    hole = d_open <= 0.0
    t = hash_unit(np.maximum(idx, 0), tone_seed)
    cloud = nz("cloud", 30.0, None, True)
    mottle, grain = nz("mottle", 4.0), nz("grain", 0.45)
    fibre = nz("fibre", 0.30, 8.0)
    shade = ((1.0 + KS_TONE * (t - 0.5)) * (1.0 + 0.025 * cloud + 0.02 * mottle
                                             + 0.008 * fibre + 0.02 * grain))
    height = 0.00012 * grain + 0.00008 * fibre
    rough = 0.03 * mottle + 0.02 * cloud
    ao = np.ones(idx.shape, np.float32)
    mid = np.full(idx.shape, ID_WALL, np.uint8)
    # a cut edge's small arris into the joint
    dj = d_joint - KS_JOINT / 2.0
    height = height - 0.0006 * (1.0 - np.clip(dj / 0.0015, 0.0, 1.0))
    joint = (d_joint < KS_JOINT / 2.0) & ~hole
    sv = np.clip(d_joint / (KS_JOINT / 2.0), 0.0, 1.0)
    mid = np.where(joint, ID_KS_JOINT, mid)
    shade = np.where(joint, 0.85 + 0.15 * sv, shade)
    height = np.where(joint, -KS_JOINT_D, height)
    ao = np.where(joint, 0.35, ao * (1.0 - 0.18 * np.exp(-np.clip(dj, 0.0, None) / 0.003)))
    rough = np.where(joint, 0.0, rough)
    # the rivets: colour-matched domed heads
    rv = (d_rivet < KS_RIVET_R) & ~joint & ~hole
    dome = np.sqrt(np.clip(1.0 - (d_rivet / KS_RIVET_R) ** 2, 0.0, 1.0))
    mid = np.where(rv, ID_KS_RIVET, mid)
    height = np.where(rv, height + 0.0018 * dome, height)
    shade = np.where(rv, 1.0, shade)
    ao = np.where(rv, 1.0, ao * (1.0 - 0.15 * np.exp(-np.clip(d_rivet - KS_RIVET_R, 0.0, None)
                                                       / 0.002)))
    rough = np.where(rv, 0.0, rough)
    lipm = np.zeros(idx.shape, bool)
    if lip:
        lipm = (d_open > 0.0) & (d_open < KS_LIP)
        tl = d_open / KS_LIP
        mid = np.where(lipm, ID_FRAME, mid)
        shade = np.where(lipm, 1.0 - 0.10 * smoothstep(0.75, 1.0, tl), shade)
        height = np.where(lipm, 0.0025 + 0.0010 * np.clip((KS_LIP - d_open) / 0.003, 0.0, 1.0)
                          - 0.0010 * np.clip(1.0 - d_open / 0.002, 0.0, 1.0), height)
        ao = np.where(lipm, 1.0, ao)
        rough = np.where(lipm, 0.0, rough)
        # the sheet edge's shadow on the board beside it
        out = np.clip(d_open - KS_LIP, 0.0, None)
        edge = ~lipm & ~hole & (out < 0.02)
        ao = np.where(edge, ao * (1.0 - 0.30 * np.exp(-out / 0.004)), ao)
        shade = np.where(edge, shade * (1.0 - 0.12 * np.exp(-out / 0.004)), shade)
    board = ~joint & ~rv & ~hole & ~lipm
    return (mid.astype(np.uint8), shade.astype(np.float32), height.astype(np.float32),
            ao.astype(np.float32), rough.astype(np.float32),
            {"board": board, "joint": joint, "rivet": rv, "lip": lipm, "hole": hole})


def _ks_zflash(V, top, shade, height, ao, rough, mid, nz):
    """The Z-flashing's nose over the face's top KS_ZFLASH under *top*, and
    its shadow line on the boards under it, in place. Returns (flash
    mask, metres under its drip)."""
    import numpy as np
    f0 = top - KS_ZFLASH
    fl = (V >= f0) & (V < top + 1e-9)
    under = np.clip(f0 - V, 0.0, None)
    drip = np.clip((V - f0) / 0.004, 0.0, 1.0)
    sheet = nz("sheet", 40.0, 1.0, True)
    shadow = np.exp(-under / 0.010) * (V < f0)
    mid[...] = np.where(fl, ID_FLASH, mid)
    shade[...] = np.where(fl, (0.84 + 0.16 * drip) * (1.0 + 0.02 * sheet), shade * (1.0 - 0.40 * shadow))
    ao[...] = np.where(fl, 1.0, ao * (1.0 - 0.45 * shadow))
    height[...] = np.where(fl, KS_ZRELIEF * drip, height)
    rough[...] = np.where(fl, 0.02 * sheet, rough)
    return fl, under


def kuitusementti_wall(S):
    """Kit 5's panel finish on (U, V) in metres: the region's boards
    (_ks_boards()), their open joints at every panel edge, on the jamb
    lines and at the band's foot, the rivets, the reveal flashings'
    returns round the openings, the Z-flashing at the band's top. Weather:
    a thin dust film that reads lighter on the dark boards, runs from the
    Z-flashing, faint fading in broad patches; the runs under the sills
    are the drip part's."""
    import numpy as np
    from atlas import smoothstep
    U, V = S.U, S.V
    holes = _region_openings(S.name)
    f = _ks_board_field(U, V, _ks_boards(S.name), holes)

    def nz(key, sx, sy=None, fade=False):
        return S.noise(key, sx, sy, fade=fade)
    mid, shade, height, ao, rough, parts = _ks_paint_boards(
        *f, nz, _seed(S.name, "board") % 9973)
    fl, under = _ks_zflash(V, STOREY, shade, height, ao, rough, mid, nz)
    S.put(mid, shade, ao, height, rough)
    # weather, the catalog's moderate level: dust and specks, runs from the
    # flashing, a faint patchy fading of the through-colour; nothing that
    # follows the ground
    blotch = smoothstep(-1.5, 1.5, S.noise("blotch", 24.0, fade=True))
    runs = smoothstep(0.2, 1.4, S.noise("runs", 0.8, 30.0))
    long_ = smoothstep(0.4, 1.8, S.noise("longruns", 1.0, 70.0))
    speck = smoothstep(1.3, 2.2, S.noise("speck", 1.2))
    # Dirt (soil's warm grey-brown) only as a thin film: on the dark board
    # the rain's runs read as paler, neutral streaks of lime and dust, so
    # they go in the wash (a lighter shade), not in the dirt.
    D = (0.025 + 0.035 * blotch + 0.04 * speck + 0.05 * runs * np.exp(-under / 0.35)
         + 0.03 * np.exp(-under / 0.03))
    D = np.where(fl, 0.05 + 0.05 * blotch, D)
    F = np.where(parts["board"], 0.10 * smoothstep(-0.2, 1.6, S.noise("fade", 22.0, 16.0,
                                                                      fade=True)), 0.0)
    Wf = (0.02 * S.noise("wash", 1.5, 40.0) + 0.07 * runs * np.exp(-under / 0.35)
          + 0.03 * long_ * np.exp(-under / 1.1))
    Wf = np.where(fl, 0.0, Wf)
    hole = parts["hole"]
    S.weather("D", np.where(hole | parts["joint"], 0.0, D).astype(np.float32))
    S.weather("F", np.where(hole, 0.0, F).astype(np.float32))
    S.weather("W", np.where(hole, 0.0, Wf).astype(np.float32))


def kuitusementti_window(c, w, X0, Y0, op, kit=None):
    """Kit 5's openings on their closing faces: an aluminium-clad frame
    (ID_FRAME) KS_FRAME wide; in a window one side-hung sash of the same
    cladding round one light, in a cellar light the light fixed in the
    frame; a black gasket round the glass. The reveal flashings and their
    returns are the reveal part's and the wall's."""
    import numpy as np
    Wm, Hm = op.width, op.height
    sy, sx, Y, X = c.field(X0, X0 + Wm * PPM, Y0, Y0 + Hm * PPM)
    u, v = (X - X0) / PPM, (Y - Y0) / PPM
    cellar = op is CELLAR
    k = KS_FRAME["cellar" if cellar else "window"]
    sd_k = np.minimum(np.minimum(u, Wm - u), np.minimum(v, Hm - v))   # into the frame
    mid = np.full(u.shape, ID_FRAME, np.uint8)
    # the frame's face, its outer arris rounded; a sash steps 6 mm back
    height = (0.016 * np.clip(sd_k / 0.003, 0.0, 1.0)).astype(np.float32)
    shade = np.ones(u.shape, np.float32)
    ao = np.ones(u.shape, np.float32)
    if cellar:
        glass_r = (k, Wm - k, k, Hm - k)
    else:
        sash = (k, Wm - k, k, Hm - k)
        sd_s = _sd_rect(u, v, sash)
        inner = sd_s < 0.0
        height[inner] = 0.010 + 0.002 * np.clip(-sd_s[inner] / 0.003, 0.0, 1.0)
        gap = np.abs(sd_s) < 0.003
        shade[gap] *= 0.45
        height[gap] = 0.004
        ao[gap] = 0.65
        glass_r = (k + KS_SASH, Wm - k - KS_SASH, k + KS_SASH, Hm - k - KS_SASH)
    sd_g = _sd_rect(u, v, glass_r)
    gasket = (sd_g >= 0.0) & (sd_g < KS_GASKET)
    mid[gasket] = ID_SEAL
    height[gasket] = 0.003
    shade[gasket] = 1.0
    glass = sd_g < 0.0
    mid[glass] = ID_GLASS
    height[glass] = 0.0
    ao[glass] = 0.92
    # the frame's inner arris toward the glass, lit
    lit = (sd_g >= KS_GASKET) & (sd_g < KS_GASKET + 0.004)
    shade[lit] *= 1.04
    # the reveal's shade on the frame's edge
    ao *= 1.0 - 0.26 * np.exp(-sd_k / 0.05)
    c.mid[sy, sx], c.shade[sy, sx] = mid, shade
    c.ao[sy, sx], c.height[sy, sx] = ao, height
    c.rough_var[sy, sx] = 0.0
    w.add("D", X0, X0 + Wm * PPM, Y0, Y0 + (k + KS_SASH) * PPM,
          lambda Yy, Xx, nz: 0.05 + 0.06 * nz("blotch"), (ID_FRAME,))


def kuitusementti_drip(c, w, X0, Ys, Wpx):
    """Under kit 5's openings: the sheet sill's nose and its runs
    (paint_sill_drip()), on the boards, rivets and joints alike."""
    paint_sill_drip(c, w, X0, Ys, Wpx, ids=(ID_WALL, ID_KS_RIVET))


def _ks_sheet(c, sy, sx, u, v, depth, mid=ID_FRAME, darken=0.9):
    """A folded aluminium flashing in the frames' powder coat over a slice, U the depth from the face's
    arris (rounded over its first 2 mm), darker and more shut in inward."""
    import numpy as np
    c.mid[sy, sx] = mid
    c.shade[sy, sx] = (1.0 - darken * np.clip(u, 0.0, depth)).astype(np.float32)
    c.ao[sy, sx] = (1.0 - 1.8 * np.clip(u, 0.0, depth)).astype(np.float32)
    c.height[sy, sx] = (0.0015 * np.clip(u / 0.002, 0.0, 1.0)).astype(np.float32)
    c.rough_var[sy, sx] = 0.0


def kuitusementti_reveal(c, cache):
    """Kit 5's window, cellar light and garage reveals: folded aluminium
    reveal flashings, U the depth from the face (an arris at U = 0)."""
    sy, sx, u, v = _local(c, REGIONS["reveal"])
    _ks_sheet(c, sy, sx, u, v, SURROUND_Z - GARAGE_DOOR_Z)


def kuitusementti_lining(c, w):
    """Kit 5's street door reveal: the portal's lining to the frame in
    natural aluminium (ID_SILL), lighter than the window flashings so the
    entrance reads in the dark wall, U the depth from its face."""
    sy, sx, u, v = _local(c, REGIONS["lining"])
    _ks_sheet(c, sy, sx, u, v, SURROUND_Z - LEAF_Z, mid=ID_SILL)


def kuitusementti_post(c, w, cache=None, kit=None):
    """Kit 5's corner post: a folded sheet corner profile in the flashings'
    paint (ID_FLASH), U across each face from the mounting plane (0) to the
    corner (the post's width): the other half of the panels' open joint at
    U = 0 and of the band's foot joint, the fold rounded at the corner, the
    Z-flashing's nose wrapped over its top. Both faces sample the same
    texels, so the post is symmetric about its diagonal."""
    import numpy as np
    from atlas import smoothstep
    x, y, wd, hd = REGIONS["post"]
    sy, sx, Y, X = c.field(x - GUT, x + wd + GUT, y - GUT, y + hd + GUT)
    ss = c.ss
    rows, cols = int(round(STOREY * PPM * ss)), 16 * ss
    iv = np.floor(np.mod((Y - y) * ss, rows)).astype(np.int64)
    iu = np.floor(np.mod((X - x) * ss, cols)).astype(np.int64)
    V = (iv + 0.5) / (ss * PPM)
    Wp = ROLES["post"].width
    U = np.clip((X - x) / PPM, 0.0, Wp)

    def nz(key, sxp, syp=None, fade=False):
        syp = sxp if syp is None else syp
        return _periodic(_seed("kuitusementti_post", key), rows, cols, sxp * ss, syp * ss)[iv, iu]
    corner = Wp - U
    sheet = nz("sheet", 40.0, 2.0)
    mid = np.full(U.shape, ID_FLASH, np.uint8)
    shade = ((1.0 + 0.02 * sheet) * (1.0 + 0.05 * np.exp(-corner / 0.003))).astype(np.float32)
    height = (0.0015 - 0.0015 * np.exp(-corner / 0.0025)).astype(np.float32)
    ao = np.ones(U.shape, np.float32)
    rough = (0.02 * sheet).astype(np.float32)
    # the open joints' other halves: up the mounting plane's edge and at the foot
    joint = (U < KS_JOINT / 2.0) | (V < KS_JOINT / 2.0)
    mid[joint] = ID_KS_JOINT
    shade[joint] = 0.85
    height[joint] = -KS_JOINT_D
    ao[joint] = 0.35
    rough[joint] = 0.0
    fl, under = _ks_zflash(V, STOREY, shade, height, ao, rough, mid, nz)
    c.mid[sy, sx], c.shade[sy, sx], c.height[sy, sx] = mid, shade, height
    c.ao[sy, sx], c.rough_var[sy, sx] = ao, rough
    streak = nz("streak", 0.8, 30.0)
    D = (0.04 + 0.04 * smoothstep(-1.5, 1.5, nz("blotch", 24.0))
         + 0.14 * smoothstep(0.3, 1.5, streak) * np.exp(-under / 0.45))
    c.weather.f["D"][sy, sx] += np.where(joint, 0.0, D).astype(np.float32)
    c.weather.f["W"][sy, sx] += (0.02 * streak).astype(np.float32)


def _ks_local_nz(c, cache, sy, sx):
    """nz(key, sx, sy=None, fade=False) for a slice of a region that does
    not tile, from the canvas-wide noises (_nz())."""
    def nz(key, sxp, syp=None, fade=False):
        return _nz(c, cache, _seed("ks", key) % 9973, sxp, syp)[sy, sx]
    return nz


def kuitusementti_door(c, w, cache, kit):
    """Kit 5's street door, u across from the portal's left, v up from the
    sill: a board-clad portal (a board each side of the opening and one
    over it, open joints on the jamb lines, rivets, a sheet corner profile
    round its outer edges), the aluminium return round the opening; an
    aluminium frame and a fully glazed aluminium leaf (stiles and top rail
    KS_STILE, a deep bottom rail with a stainless kick plate), a long
    stainless pull bar and a lock cylinder on its free stile; the canopy's
    front a steel fascia. The return round the opening is natural
    aluminium, as the lining (kuitusementti_lining())."""
    import numpy as np
    from atlas import smoothstep
    rect = REGIONS["door_front"]
    sy, sx, u, v = _local(c, rect)
    W, H = DOOR_W, DOOR_LEAF_SPAN
    ow, oh = DOOR_OPEN
    lw, lh = DOOR_LEAF
    a, b = W / 2 - ow / 2, W / 2 + ow / 2
    nz = _ks_local_nz(c, cache, sy, sx)
    boards = [(0.0, a, 0.0, H), (b, W, 0.0, H), (a, b, oh, H)]
    notch = (a, b, -1.0, oh)
    f = _ks_board_field(u, v, boards, [notch], top=H + 1.0, foot=False)
    mid, shade, height, ao, rough, parts = _ks_paint_boards(*f, nz, 5101)
    mid[parts["lip"]] = ID_SILL                    # the lining's return, as the lining
    # the portal's outer edges: a folded sheet corner profile
    outer = np.minimum(np.minimum(u, W - u), H - v)
    edge = (outer < KS_EDGE) & ~parts["hole"]
    mid[edge] = ID_FLASH
    shade[edge] = (1.0 + 0.06 * np.exp(-outer / 0.003))[edge]
    height[edge] = (0.002 - 0.0015 * np.exp(-outer / 0.0025))[edge]
    ao[edge] = 1.0
    rough[edge] = 0.0
    eo = ~edge & (outer < KS_EDGE + 0.015)
    ao[eo] *= (1.0 - 0.25 * np.exp(-(outer - KS_EDGE) / 0.004))[eo]
    # in the opening: the frame, the leaf, its glass and hardware
    sd_n = _sd_rect(u, v, notch)
    inside = sd_n < 0.0
    leaf_r = (W / 2 - lw / 2, W / 2 + lw / 2, -1.0, lh)
    sd_l = _sd_rect(u, v, leaf_r)
    frame = inside & (sd_l >= 0.0)
    mid[frame] = ID_FRAME
    shade[frame] = 1.0
    height[frame] = (0.014 * np.clip(-sd_n / 0.003, 0.0, 1.0))[frame]
    ao[frame] = 1.0
    rough[frame] = 0.0
    leaf = inside & (sd_l < 0.0)
    mid[leaf] = ID_DOOR
    shade[leaf] = (1.0 + 0.008 * nz("leaf", 0.6))[leaf]
    height[leaf] = (0.010 + 0.002 * np.clip(-sd_l / 0.004, 0.0, 1.0))[leaf]
    ao[leaf] = 1.0
    rough[leaf] = 0.0
    gap = inside & (np.abs(sd_l) < 0.004)
    mid[gap] = ID_SEAL
    shade[gap] = 1.0
    height[gap] = 0.004
    ao[gap] = 0.6
    glass_r = (leaf_r[0] + KS_STILE, leaf_r[1] - KS_STILE, KS_BOTTOM, lh - KS_STILE)
    sd_g = _sd_rect(u, v, glass_r)
    bead = leaf & (sd_g >= 0.0) & (sd_g < 0.012)
    height[bead] = 0.007
    shade[bead] = 0.96
    gasket = leaf & (sd_g >= 0.0) & (sd_g < KS_GASKET)
    mid[gasket] = ID_SEAL
    height[gasket] = 0.004
    shade[gasket] = 1.0
    glass = leaf & (sd_g < 0.0)
    mid[glass] = ID_GLASS
    height[glass] = 0.006
    shade[glass] = 1.0
    ao[glass] = 0.9
    # a stainless kick plate over the bottom rail
    kick = leaf & (v > 0.025) & (v < KS_BOTTOM - 0.035) & (np.abs(u - W / 2) < lw / 2 - 0.02)
    mid[kick] = ID_HW
    height[kick] = 0.013
    shade[kick] = (1.0 + 0.04 * nz("brush", 6.0, 0.3))[kick]
    # the pull bar on two stand-offs over the free stile, the lock cylinder under it
    hu = leaf_r[1] - KS_STILE / 2.0
    f0, f1, dia = KS_PULL
    bar = leaf & (np.abs(u - hu) < dia / 2.0) & (v > f0) & (v < f1)
    feet = leaf & (np.abs(u - hu) < 0.013) & ((np.abs(v - f0 - 0.06) < 0.013)
                                              | (np.abs(v - f1 + 0.06) < 0.013))
    cyl = leaf & (np.hypot(u - hu, v - KS_LOCK) < 0.017)
    for m, hh in ((feet, 0.030), (bar, 0.055), (cyl, 0.016)):
        mid[m] = ID_HW
        height[m] = hh
        ao[m] = 1.0
        rough[m] = 0.0
    shade[bar] = (0.92 + 0.16 * np.cos((u - hu) / (dia / 2.0) * np.pi / 2.0))[bar]
    shade[feet | cyl] = 0.95
    ao[inside] *= (1.0 - 0.25 * np.exp(-np.maximum(-sd_n, 0.0) / 0.06))[inside]
    # the canopy's front: a steel fascia with a folded drip edge
    cw, ct, _r = CANOPY
    canopy = ((np.abs(u - W / 2) <= cw / 2 + 0.01) & (v >= CANOPY_FOOT - 0.01)
              & (v <= CANOPY_FOOT + ct + 0.01))
    fold = canopy & (v < CANOPY_FOOT + 0.010)
    mid[canopy] = ID_FLASH
    shade[canopy] = 1.0
    shade[fold] = 0.80
    height[canopy] = 0.003
    height[fold] = 0.005
    ao[canopy] = 1.0
    rough[canopy] = 0.0
    c.mid[sy, sx], c.shade[sy, sx], c.ao[sy, sx] = mid, shade, ao
    c.height[sy, sx], c.rough_var[sy, sx] = height, rough
    x, y, wd, hd = rect
    w.add("D", x - GUT, x + wd + GUT, y - GUT, y + hd + GUT,
          lambda Y, X, nz_: 0.03 + 0.04 * nz_("blotch"), (ID_WALL, ID_KS_RIVET, ID_FLASH))
    w.add("D", x - GUT, x + wd + GUT, y - GUT, y + 0.4 * PPM,
          lambda Y, X, nz_: 0.10 * np.exp(-(Y - y) / (0.15 * PPM)), (ID_FRAME, ID_DOOR, ID_HW))
    w.runs(x + (W - cw) / 2 * PPM, x + (W + cw) / 2 * PPM, y + (CANOPY_FOOT - 0.5) * PPM,
           y + CANOPY_FOOT * PPM, (ID_WALL, ID_KS_RIVET), 0.10, fall=0.20 * PPM)
    w.door(x + leaf_r[0] * PPM, x + leaf_r[1] * PPM, y, y + lh * PPM, (ID_DOOR,),
           handle=(x + hu * PPM, y + 1.05 * PPM))


def _ks_base(c, cache, sy, sx, u, v, top, width, seed):
    """The board-clad base under a door's steps over a
    slice: boards of the slice's *width* (u from 0) up to *top*, a joint at
    their top, rivets. Returns _ks_paint_boards()'s, unmasked (for _put_channels())."""
    nz = _ks_local_nz(c, cache, sy, sx)
    f = _ks_board_field(u, v, [(0.0, width, 0.0, top)], [], top=top + 1.0, foot=False)
    import numpy as np
    idx, dj, dr, do = f
    dj = np.minimum(dj, np.abs(top - v))           # the joint across the base's top
    return _ks_paint_boards(idx, dj, dr, do, nz, seed)


def kuitusementti_door_side(c, w, cache):
    """Kit 5's street door sides, U the depth z from the mounting plane, V
    the height: the board-clad base under the lower step, the precast step
    blocks' smooth returns (paint_door_side(), on ID_KS_STEP), and the
    portal's board-clad side over the sill with its sheet corner profile
    at the portal's face and top."""
    import numpy as np
    paint_door_side(c, w, cache)
    sy, sx, u, v = _local(c, REGIONS["door_side"])
    c.mid[sy, sx] = np.where(c.mid[sy, sx] == ID_CAST, ID_KS_STEP, c.mid[sy, sx])
    s = DOOR_SILL
    b0 = s - 2 * RISER
    top = s + DOOR_LEAF_SPAN
    nz = _ks_local_nz(c, cache, sy, sx)
    boards = [(0.0, ROLES["door"].reach, 0.0, b0), (0.0, SURROUND_Z, s, top)]
    idx, dj, dr, do = _ks_board_field(u, v, boards, [], top=top + 1.0, foot=False)
    dj = np.minimum(dj, np.where(v < b0, np.abs(b0 - v), np.abs(v - s)))
    e = _ks_paint_boards(idx, dj, dr, do, nz, 5102)
    clad = (v < b0) | ((v >= s) & (u <= SURROUND_Z))
    _put_channels(c, sy, sx, clad, e)
    # the portal's corner profiles at its face (U = SURROUND_Z) and its top
    out = np.where(v >= s, np.clip(np.minimum(SURROUND_Z - u, top - v), 0.0, None), np.inf)
    edge = (v >= s) & (out < KS_EDGE) & (u <= SURROUND_Z)
    for arr, val in ((c.mid, ID_FLASH), (c.shade, 1.0), (c.ao, 1.0), (c.rough_var, 0.0)):
        arr[sy, sx] = np.where(edge, val, arr[sy, sx])
    c.height[sy, sx] = np.where(edge, 0.002 - 0.0015 * np.exp(-out / 0.0025), c.height[sy, sx])
    x, y, wd, hd = REGIONS["door_side"]
    w.add("D", x - GUT, x + wd + GUT, y - GUT, y + hd + GUT,
          lambda Y, X, nz_: 0.03 + 0.04 * nz_("blotch"), (ID_WALL, ID_KS_RIVET, ID_FLASH))


def kuitusementti_steps(c, w, cache):
    """Kit 5's street door base and steps unrolled (paint_steps(), on
    ID_KS_STEP: smooth precast blocks, nosings worn paler where trodden),
    over a board-clad base under the lower step, a joint across its top."""
    import numpy as np
    paint_steps(c, w, cache)
    rect = REGIONS["steps"]
    sy, sx, u, v = _local(c, rect)
    c.mid[sy, sx] = np.where(c.mid[sy, sx] == ID_CAST, ID_KS_STEP, c.mid[sy, sx])
    b0 = DOOR_SILL - 2 * RISER
    e = _ks_base(c, cache, sy, sx, u, v, b0, DOOR_W, 5103)
    _put_channels(c, sy, sx, v < b0 + KS_JOINT / 2.0, e)


def kuitusementti_garage(c, w, cache, kit):
    """Kit 5's garage, u across from the left, v up from the piece's foot:
    a board-clad surround (a board each side of the opening running to the
    foot, one over the opening and one under its sill, open joints on the
    jamb lines and at the sill), rivets; the aluminium frame round the
    opening on the face (ID_GFRAME); a sectional door of KS_GSECTIONS flush
    steel sections, each with one shallow groove along its middle, a
    bottom seal and a low handle; the floor slab on the sill is
    door_floor.py's."""
    import numpy as np
    rect = REGIONS["garage"]
    sy, sx, u, v = _local(c, rect)
    W, H = GARAGE_W, GARAGE_H
    ow, oh = GARAGE_OPEN
    a, b = W / 2 - ow / 2, W / 2 + ow / 2
    sf = GARAGE_SLAB_TOP
    nz = _ks_local_nz(c, cache, sy, sx)
    opening = (a - GARAGE_FRAME, b + GARAGE_FRAME, GARAGE_SILL, oh + GARAGE_FRAME)
    boards = [(0.0, a, 0.0, H), (b, W, 0.0, H), (a, b, oh, H), (a, b, 0.0, GARAGE_SILL)]
    f = _ks_board_field(u, v, boards, [opening], top=H + 1.0, foot=False)
    mid, shade, height, ao, rough, parts = _ks_paint_boards(*f, nz, 5104, lip=False)
    # the frame: an aluminium angle round the opening on the face
    sd_o = _sd_rect(u, v, (a, b, -1.0, oh))
    band = (sd_o >= 0.0) & (sd_o < GARAGE_FRAME) & (v >= GARAGE_SILL)
    mid[band] = ID_GFRAME
    shade[band] = 1.0
    height[band] = (0.004 * np.clip((GARAGE_FRAME - sd_o) / 0.004, 0.0, 1.0))[band]
    ao[band] = 1.0
    rough[band] = 0.0
    out = np.clip(sd_o - GARAGE_FRAME, 0.0, None)
    near = ~band & (out < 0.02) & (v >= GARAGE_SILL)
    ao[near] *= (1.0 - 0.30 * np.exp(-out / 0.004))[near]
    # the door
    door = (a, b, sf, oh)
    sd = _sd_rect(u, v, door)
    inside = sd < 0.0
    fr = inside & (sd > -0.035)
    mid[fr] = ID_GFRAME
    height[fr] = 0.010
    shade[fr] = 0.92
    panel = inside & (sd <= -0.035)
    mid[panel] = ID_GDOOR
    sec_h = (oh - sf) / KS_GSECTIONS
    sv = np.mod(v - sf, sec_h)
    joint = np.minimum(sv, sec_h - sv) < 0.005
    groove = np.abs(sv - sec_h / 2.0) < 0.012
    gdepth = np.clip(1.0 - np.abs(sv - sec_h / 2.0) / 0.012, 0.0, 1.0)
    skin = nz("skin", 30.0, 2.0)
    shade[panel] = ((1.0 + 0.012 * skin) * np.where(joint, 0.50, np.where(groove, 1.0 - 0.10 * gdepth,
                                                                         1.0)))[panel]
    height[panel] = (np.where(joint, 0.002, 0.008 - np.where(groove, 0.003 * gdepth, 0.0)))[panel]
    ao[panel] = np.where(joint, 0.55, 1.0)[panel]
    rough[panel] = (0.02 * skin)[panel]
    seal = panel & (v < sf + 0.03)
    mid[seal] = ID_SEAL
    shade[seal] = 1.0
    handle = panel & (np.abs(u - W / 2) < 0.08) & (np.abs(v - (sf + 0.28)) < 0.016)
    mid[handle] = ID_HW
    height[handle] = 0.025
    shade[handle] = 1.0
    ao[inside] *= (1.0 - 0.25 * np.exp(-np.maximum(-sd, 0.0) / 0.06))[inside]
    c.mid[sy, sx], c.shade[sy, sx], c.ao[sy, sx] = mid, shade, ao
    c.height[sy, sx], c.rough_var[sy, sx] = height, rough
    x, y, wd, hd = rect
    X0, X1 = x + a * PPM, x + b * PPM
    w.splash(X0, X1, y + sf * PPM, y + oh * PPM, (ID_GDOOR, ID_GFRAME, ID_SEAL),
             amount=0.16, fall=0.22, specks=0.06)
    w.add("D", x - GUT, x + wd + GUT, y - GUT, y + hd + GUT,
          lambda Y, X, nz_: 0.03 + 0.04 * nz_("blotch"), (ID_WALL, ID_KS_RIVET))
    w.runs(x - GUT, x + wd + GUT, y + hd - 0.6 * PPM, y + hd, (ID_WALL, ID_KS_RIVET), 0.08,
           fall=0.25 * PPM)


def kuitusementti_problems():
    """Kit 5's boards, fixings and openings against the shared layout, as
    sentences; [] when sound (Kit.check)."""
    p = []
    for name, (W, joints) in PANELS.items():
        js = KS_JOINTS.get(name)
        if js is None:
            p.append("kuitusementti: no boards for the %s region" % name)
            continue
        if list(js) != sorted(js) or js[0] != 0.0 or js[-1] >= W:
            p.append("kuitusementti: the %s region's joints are not sorted from 0" % name)
        for j in joints:
            if not any(abs(j - x) < 1e-9 for x in js):
                p.append("kuitusementti: the %s region's panel edge at %.2f is not a board "
                         "joint" % (name, j))
        boards = _ks_boards(name)
        for u0, u1, v0, v1 in boards:
            if u1 - u0 < 0.30 - 1e-9 or v1 - v0 < 0.25 - 1e-9:
                p.append("kuitusementti: a %s board %.2f x %.2f m is too small"
                         % (name, u1 - u0, v1 - v0))
            if u1 - u0 > 1.25 + 1e-9:
                p.append("kuitusementti: a %s board is wider than a 1.25 m sheet" % name)
            cols, rows = _ks_rivets((u0, u1, v0, v1))
            gaps = [y - x for x, y in zip(cols, cols[1:])]
            if gaps and max(gaps) > KS_RAIL + 1e-9:
                p.append("kuitusementti: a %s board's battens are over %.2f m apart"
                         % (name, KS_RAIL))
            if len(rows) > 1 and max(y - x for x, y in zip(rows, rows[1:])) > KS_ROW + 1e-9:
                p.append("kuitusementti: a %s board's rivet rows are over %.2f m apart"
                         % (name, KS_ROW))
        for u0, u1, v0, v1 in _region_openings(name):
            if not (any(abs(u0 - x) < 1e-9 for x in js) and any(abs(u1 - x) < 1e-9 for x in js)):
                p.append("kuitusementti: an opening in %s is not on its column's joints" % name)
            if STOREY - v1 < KS_ZFLASH + 0.25 - 1e-9:
                p.append("kuitusementti: an opening in %s leaves under a 0.25 m board under "
                         "the flashing" % name)
        # every full-height board's rivet rows are the same, so any two edges match
        full = {tuple(round(r, 9) for r in _ks_rivets(bd)[1]) for bd in boards
                if bd[2] == 0.0 and bd[3] == STOREY}
        if len(full) > 1:
            p.append("kuitusementti: the %s region's full-height boards differ in rivet rows"
                     % name)
    if KS_RIVET_IN - KS_RIVET_R < KS_JOINT / 2.0 + 0.015:
        p.append("kuitusementti: the rivets crowd the joints")
    if KS_JOINT / 2.0 > JOIN_R0:
        p.append("kuitusementti: a half joint is wider than JOIN_R0")
    lw, lh = DOOR_LEAF
    gw = lw - 2 * KS_STILE
    if gw < 0.6 or lh - KS_STILE - KS_BOTTOM < 1.5:
        p.append("kuitusementti: the door's glass is not a full-height light")
    if not KS_PULL[0] < 1.05 < KS_PULL[1] or KS_PULL[1] > lh - KS_STILE:
        p.append("kuitusementti: the pull bar does not span the hand's height on the stile")
    if abs(KS_LOCK - KS_PULL[0]) < 0.08:
        p.append("kuitusementti: the lock cylinder is under the pull bar's foot")
    if KS_LIP > SILL_EAR + 1e-9:
        p.append("kuitusementti: the reveal flashing's return is wider than the sill's ears")
    return p


# The panes' base under glazing.rooms(); measured in the band (notes).
KS_GLASS = (52, 56, 60)
# Graphite through-coloured board, the colour-matched rivets a shade apart;
# the black backing in the joints; anthracite sheet (Z-flashings, corner
# profiles, the portal's and canopy's sheet, ID_CAST here). The period's
# window and door frames are black or anthracite aluminium; black would
# be darker than the glass band, so the frames and the reveal flashings
# matched to them take graphite grey (about RAL 7024), the lightest dark
# frame colour in use, which keeps the glass darker than its casing. The
# sills natural aluminium, stainless hardware, a light grey aluminium
# sectional door, light precast steps.
KS_FIXED = {
    ID_BLANK: (52, 52, 52), ID_GLASS: KS_GLASS, ID_SEAL: (30, 30, 30),
    ID_KS_JOINT: (22, 22, 22), ID_FLASH: (56, 58, 61), ID_CAST: (56, 58, 61),
    ID_SILL: (132, 135, 137), ID_FRAME: (86, 90, 94), ID_DOOR: (86, 90, 94),
    ID_GFRAME: (86, 90, 94), ID_HW: (168, 168, 165), ID_GDOOR: (118, 121, 123),
    ID_KS_STEP: (150, 149, 144), ID_FLOOR: (132, 130, 124),
}
# graphite (default) and a warm charcoal brown on the same maps
KS_PALETTES = {
    "graphite": {**KS_FIXED, ID_WALL: (64, 66, 68), ID_KS_RIVET: (70, 72, 74)},
    "dark_brown": {**KS_FIXED, ID_WALL: (68, 61, 56), ID_KS_RIVET: (74, 67, 62)},
}
KS_SURFACE = {ID_WALL: (0.82, 0.0), ID_KS_RIVET: (0.55, 0.0), ID_KS_JOINT: (0.90, 0.0),
              ID_FLASH: (0.48, 0.0), ID_CAST: (0.48, 0.0), ID_SILL: (0.40, 0.60),
              ID_FRAME: (0.45, 0.0), ID_DOOR: (0.45, 0.0), ID_GFRAME: (0.45, 0.0),
              ID_HW: (0.30, 0.85), ID_GDOOR: (0.42, 0.0), ID_KS_STEP: (0.86, 0.0),
              ID_SEAL: (0.85, 0.0)}

KITS = {k.name: k for k in (
    Kit("kivijalka_betoni", {"grey_concrete": BETONI_PALETTE}, "grey_concrete",
        betoni_wall, era="grey cast concrete with a slammed finish, 1940s to now"),
    Kit("kivijalka_tiili", TIILI_PALETTES, "red_brick", tiili_wall, surface=TIILI_SURFACE,
        era="facing brick in stretcher bond carried to the ground, 1950s-80s",
        window=tiili_window, door=tiili_door, garage=tiili_garage, post=tiili_post,
        dust=(ID_WALL, ID_WALL2, ID_MORTAR, ID_CAST)),
    Kit("kivijalka_graniitti", GR_PALETTES, "grey_granite", graniitti_wall,
        surface=GR_SURFACE, door_glazed=False,
        era="coursed rock-faced granite ashlar, the town base of about 1880-1930",
        window=graniitti_window, door=graniitti_door, garage=graniitti_garage,
        post=graniitti_post, dust=(ID_WALL, ID_WALL2, ID_GR_DARK, ID_MORTAR, ID_CAST),
        parts={"reveal": graniitti_reveal, "lining": graniitti_lining, "sill": graniitti_sill,
               "drip": graniitti_drip, "door_side": graniitti_door_side,
               "steps": graniitti_steps},
        check=graniitti_problems, glass_base=GR_GLASS),
    Kit("kivijalka_pesubetoni", PB_PALETTES, "grey_gravel", pesubetoni_wall,
        surface=PB_SURFACE,
        era="exposed-aggregate (washed) precast concrete elements, about 1965-1990",
        window=pesubetoni_window, door=pesubetoni_door, garage=pesubetoni_garage,
        post=pesubetoni_post, dust=PB_FACE,
        parts={"lining": pesubetoni_lining, "drip": pesubetoni_drip,
               "door_side": pesubetoni_door_side, "steps": pesubetoni_steps},
        check=pesubetoni_problems, glass_base=PB_GLASS),
    Kit("kivijalka_kuitusementti", KS_PALETTES, "graphite", kuitusementti_wall,
        surface=KS_SURFACE,
        era="through-coloured fibre-cement boards on a ventilated frame, about 2000 to now",
        window=kuitusementti_window, door=kuitusementti_door, garage=kuitusementti_garage,
        post=kuitusementti_post, dust=(ID_WALL, ID_KS_STEP),
        parts={"reveal": kuitusementti_reveal, "lining": kuitusementti_lining,
               "drip": kuitusementti_drip, "door_side": kuitusementti_door_side,
               "steps": kuitusementti_steps},
        check=kuitusementti_problems, glass_base=KS_GLASS),
)}


def kit_of(name):
    try:
        return KITS[name]
    except KeyError:
        raise ValueError("unknown plinth kit %r; the kits are %s"
                         % (name, ", ".join(KITS))) from None


# ================================================================ painting
def _local(c, rect, bleed=GUT):
    """(rows, cols, u, v) over *rect* and *bleed* px round it: u and v in
    metres from its lower left, clamped to the rect (the bleed repeats its
    edge)."""
    import numpy as np
    x, y, w, h = rect
    sy, sx, Y, X = c.field(x - bleed, x + w + bleed, y - bleed, y + h + bleed)
    return (sy, sx, np.clip((X - x) / PPM, 0.0, w / PPM),
            np.clip((Y - y) / PPM, 0.0, h / PPM))


def _sd_rect(u, v, r):
    """Signed distance to rect (u0, u1, v0, v1): negative inside."""
    import numpy as np
    u0, u1, v0, v1 = r
    dx = np.maximum(u0 - u, u - u1)
    dy = np.maximum(v0 - v, v - v1)
    out = np.hypot(np.maximum(dx, 0.0), np.maximum(dy, 0.0))
    return np.where((dx <= 0) & (dy <= 0), np.maximum(dx, dy), out)


def _nz(c, cache, seed, sx, sy=None):
    import atlas
    key = (seed, sx, sy)
    if key not in cache:
        cache[key] = atlas.noise(c, seed, sx, sy)
    return cache[key]


def _cast(c, cache, sy, sx, d):
    """Smooth cast concrete over a slice: mottle, pores, a rounded arris
    where *d* (metres to the nearest arris) is small."""
    import numpy as np
    from atlas import smoothstep
    m = _nz(c, cache, 31, 10.0)[sy, sx]
    g = _nz(c, cache, 32, 0.6)[sy, sx]
    pore = smoothstep(2.0, 2.8, _nz(c, cache, 33, 0.5)[sy, sx])
    shade = (1.0 + 0.03 * m + 0.02 * g) * (1.0 - 0.25 * pore)
    height = CAST_ARRIS * np.clip(d / ARRIS_W, 0.0, 1.0) + 0.0002 * g - 0.0008 * pore
    return shade.astype(np.float32), height.astype(np.float32)


def paint_window(c, w, X0, Y0, op, kit=None):
    """The frame, sashes and glass of *op* on its closing face, the
    opening's lower left at atlas pixel (X0, Y0): painted timber
    casements (ID_FRAME) round two lights, the default Kit.window."""
    import numpy as np
    Wm, Hm = op.width, op.height
    sy, sx, Y, X = c.field(X0, X0 + Wm * PPM, Y0, Y0 + Hm * PPM)
    u, v = (X - X0) / PPM, (Y - Y0) / PPM
    k = op.karmi
    sd_k = np.minimum(np.minimum(u, Wm - u), np.minimum(v, Hm - v))   # into the frame
    mid = np.full(u.shape, ID_FRAME, np.uint8)
    height = np.where(sd_k < k, 0.014, 0.008).astype(np.float32)
    height = np.where(sd_k < 0.6 / PPM, 0.014 * sd_k / (0.6 / PPM), height)
    shade = np.ones(u.shape, np.float32)
    ao = np.ones(u.shape, np.float32)
    if op.mullion:
        post = np.abs(u - Wm / 2.0) < op.mullion / 2.0
        height = np.where(post, 0.014, height)
    gap = np.zeros(u.shape, bool)
    for r in op.sashes():
        gap |= np.abs(_sd_rect(u, v, r)) < 0.004
    for r in op.panes():
        sd = _sd_rect(u, v, r)
        glass = sd < 0.0
        mid[glass] = ID_GLASS
        height[glass] = 0.0
        ao[glass] = 0.92
        bead = (sd >= 0.0) & (sd < 0.012)              # putty and the glazing bead
        height[bead] = np.minimum(height[bead], 0.005 + 0.25 * sd[bead])
        shade[bead] *= 0.94
    shade[gap] *= 0.45
    height[gap] -= 0.004
    ao[gap] = np.minimum(ao[gap], 0.7)
    # the reveal shades the frame's edge: the light reaches it round 0.07 m of concrete
    ao *= 1.0 - 0.28 * np.exp(-sd_k / 0.05)
    c.mid[sy, sx], c.shade[sy, sx] = mid, shade
    c.ao[sy, sx], c.height[sy, sx] = ao, height
    c.rough_var[sy, sx] = 0.0
    w.add("D", X0, X0 + Wm * PPM, Y0, Y0 + (k + op.rail) * PPM,
          lambda Yy, Xx, nz: 0.06 + 0.08 * nz("blotch"), (ID_FRAME,))
    w.add("F", X0, X0 + Wm * PPM, Y0, Y0 + Hm * PPM,
          lambda Yy, Xx, nz: 0.04 + 0.06 * nz("big"), (ID_FRAME,))


def paint_sill_drip(c, w, X0, Ys, Wpx, ids=(ID_WALL,)):
    """On the wall under an opening whose sloping sheet sill meets the
    panel's face at row *Ys*: the sill's folded nose turned down over the
    face (SILL_NOSE deep, SILL_EAR past each side, raised in the height
    channel with a lit fold), its shadow line, the dark run under its whole
    length and the streaks from its ends, which weather the wall's *ids*
    (a kit whose wall is several ids names them all)."""
    import numpy as np
    ear, nose = SILL_EAR * PPM, SILL_NOSE * PPM
    xa, xb, yn = X0 - ear, X0 + Wpx + ear, Ys - nose
    sy, sx, Y, X = c.field(xa, xb, yn, Ys)
    t = (Y - yn) / nose                                 # 0 at the drip, 1 at the fold
    c.mid[sy, sx] = ID_SILL
    c.shade[sy, sx] = np.where(t > 0.75, 1.10, np.where(t < 0.2, 0.80, 0.97))
    c.ao[sy, sx] = 1.0
    c.height[sy, sx] = 0.006 + 0.004 * np.clip(t * 3.0, 0.0, 1.0)
    c.rough_var[sy, sx] = 0.0
    sy, sx, Y, X = c.field(xa - 1, xb + 1, yn - 0.05 * PPM, yn)
    d = (yn - Y) / PPM
    c.shade[sy, sx] *= 1.0 - 0.38 * np.exp(-d / 0.014)
    c.ao[sy, sx] = np.minimum(c.ao[sy, sx], 1.0 - 0.40 * np.exp(-d / 0.014))
    ids = tuple(ids)
    w.add("D", xa, xb, yn - 0.10 * PPM, yn,
          lambda Y, X, nz: 0.14 * np.exp(-(yn - Y) / (0.04 * PPM)), ids)
    w.runs(xa - 2, xb + 2, yn - 0.8 * PPM, yn, ids, 0.26, fall=0.35 * PPM, lo=0.1)
    for ex in (xa + 0.012 * PPM, xb - 0.012 * PPM):
        w.add("D", ex - 4, ex + 4, yn - 0.9 * PPM, yn,
              (lambda ex: lambda Y, X, nz: 0.30 * np.exp(-((X - ex) / 1.4) ** 2)
               * np.exp(-(yn - Y) / (0.40 * PPM)) * (0.6 + 0.4 * nz("blotch")))(ex),
              ids)
    w.add("D", xa, xb, yn, Ys, lambda Y, X, nz: 0.10 + 0.08 * nz("blotch"), (ID_SILL,))


def paint_openings(c, w, kit):
    """The windows and cellar lights in their panel regions, each at its
    region's u = 1.0 (a 2 m half's centre), by the kit's window painter;
    then under each its "drip" part (default the sheet sill's nose and
    drip, paint_sill_drip())."""
    window = kit.window or paint_window
    drip = kit.part("drip")
    for reg, op in (("window", WINDOW), ("cellar", CELLAR)):
        x, y, _, _ = REGIONS[reg]
        X0 = x + (1.0 - op.width / 2.0) * PPM
        window(c, w, X0, y + op.sill * PPM, op, kit)
        drip(c, w, X0, y + (op.sill - op.drop) * PPM, op.width * PPM)


def paint_post(c, w, cache=None, kit=None):
    """The default Kit.post. The corner post's two outer faces: smooth cast concrete a shade
    lighter than the panels, U across the face from the mounting plane
    (0) to the outer arris (the post's width), V up the band, wrapping with
    the storey. Rounded arrises with a shadow line at each vertical edge,
    vertical rain streaks, and the panels' flashing wrapped over its top,
    so the floor line runs round the corner over the pilaster."""
    import numpy as np
    from atlas import smoothstep
    x, y, wd, hd = REGIONS["post"]
    sy, sx, Y, X = c.field(x - GUT, x + wd + GUT, y - GUT, y + hd + GUT)
    ss = c.ss
    rows, cols = int(round(STOREY * PPM * ss)), 16 * ss
    iv = np.floor(np.mod((Y - y) * ss, rows)).astype(np.int64)
    iu = np.floor(np.mod((X - x) * ss, cols)).astype(np.int64)
    V = (iv + 0.5) / (ss * PPM)
    W = ROLES["post"].width
    u = np.clip((X - x) / PPM, 0.0, W)

    def nz(seed, sxp, syp):
        return _periodic(_seed("post", seed), rows, cols, sxp * ss, syp * ss)[iv, iu]
    mott = nz(1, 6.0, 12.0)
    streak = nz(2, 0.8, 30.0)
    grain = nz(3, 0.6, 0.6)
    pore = smoothstep(2.0, 2.8, nz(4, 0.5, 0.5))
    edge = np.minimum(u, W - u)
    arris = CAST_ARRIS * np.clip(edge / 0.012, 0.0, 1.0)
    line = np.exp(-((edge - 0.016) / 0.004) ** 2)        # a shadow line inside each arris
    shade = (1.0 + 0.03 * mott + 0.02 * grain) * (1.0 - 0.25 * pore) * (1.0 - 0.16 * line)
    height = arris - 0.0015 * line + 0.0002 * grain - 0.0008 * pore
    ao = 1.0 - 0.25 * line - 0.12 * np.exp(-edge / 0.006)
    top = STOREY - FLASH_H
    fl = V >= top
    drip = np.clip((V - top) / (0.7 / PPM), 0.0, 1.0)
    under = np.clip(top - V, 0.0, None)
    c.mid[sy, sx] = np.where(fl, ID_FLASH, ID_CAST).astype(np.uint8)
    c.shade[sy, sx] = np.where(fl, 0.86 + 0.14 * drip,
                               shade * (1.0 - 0.38 * np.exp(-under / 0.011)))
    c.ao[sy, sx] = np.where(fl, 1.0, ao * (1.0 - 0.32 * np.exp(-under / 0.011)))
    c.height[sy, sx] = np.where(fl, FLASH_RELIEF * drip, height)
    c.rough_var[sy, sx] = np.where(fl, 0.0, -0.04)
    D = (0.04 + 0.05 * smoothstep(-1.5, 1.5, mott)
         + np.where(fl, 0.0, 0.10 * np.exp(-under / 0.05)
                    + 0.22 * smoothstep(0.3, 1.5, streak) * np.exp(-under / 0.6)))
    c.weather.f["D"][sy, sx] += D.astype(np.float32)
    c.weather.f["W"][sy, sx] += np.where(fl, 0.0, 0.02 * streak).astype(np.float32)


def paint_lining(c, w):
    """The street door's painted timber lining over its jambs and head: U
    the depth from the surround's face, V along; a bead at the face."""
    import numpy as np
    sy, sx, u, v = _local(c, REGIONS["lining"])
    c.mid[sy, sx] = ID_FRAME
    c.shade[sy, sx] = 0.92 - 0.6 * u
    c.ao[sy, sx] = 1.0 - 2.0 * u
    c.height[sy, sx] = 0.003 * np.clip(u / 0.01, 0.0, 1.0)
    c.rough_var[sy, sx] = 0.0
    x, y, wd, hd = REGIONS["lining"]
    w.add("F", x - GUT, x + wd + GUT, y - GUT, y + hd + GUT,
          lambda Y, X, nz: 0.06 + 0.06 * nz("big"), (ID_FRAME,))


def paint_reveal(c, cache):
    """The window and door reveals: smooth cast concrete, U the depth from
    the face (an arris at U = 0), V along the reveal; darker inward."""
    import numpy as np
    sy, sx, u, v = _local(c, REGIONS["reveal"])
    shade, height = _cast(c, cache, sy, sx, u)
    c.mid[sy, sx] = ID_CAST
    c.shade[sy, sx] = shade * (1.0 - 1.6 * u)
    c.ao[sy, sx] = 1.0 - 2.4 * u
    c.height[sy, sx] = height
    c.rough_var[sy, sx] = 0.0


def paint_sill(c, w):
    """The windows' sheet sill: U along it, V down the slope from the frame
    (V = 0 at the frame) to the drip at its front."""
    import numpy as np
    rect = REGIONS["sill"]
    sy, sx, u, v = _local(c, rect)
    depth = 1.0 * (PANEL_D - WINDOW.back)
    c.mid[sy, sx] = ID_SILL
    c.shade[sy, sx] = 0.95 + 0.05 * _nz(c, {}, 41, 30.0, 1.0)[sy, sx]
    c.ao[sy, sx] = np.where(v < 0.012, 0.75, 1.0)
    c.height[sy, sx] = 0.003 * np.clip((depth - v) / 0.008, 0.0, 1.0)
    c.rough_var[sy, sx] = 0.0
    x, y, wd, hd = rect
    w.add("D", x - GUT, x + wd + GUT, y - GUT, y + hd + GUT,
          lambda Y, X, nz: 0.10 + 0.10 * nz("blotch"), (ID_SILL,))


def boarded_leaf(c, cache, sy, sx, u, v, leaf_r, leaf, shade, height, rough):
    """A door leaf of vertical painted boards BOARD wide with V-grooves:
    the first kit's leaf (paint_door_front(leaf=)). Paints the *leaf* mask
    of the shade, height and roughness arrays in place; *leaf_r* is the
    leaf's (u0, u1, v0, v1)."""
    import numpy as np
    bu = np.mod(u - leaf_r[0], BOARD)
    groove = np.minimum(bu, BOARD - bu) < 0.005
    grain = _nz(c, cache, 51, 0.5, 25.0)[sy, sx]
    shade[leaf] = (1.0 + 0.04 * grain[leaf]) * np.where(groove[leaf], 0.62, 1.0)
    height[leaf] = np.where(groove[leaf], 0.006, 0.010) + 0.0003 * grain[leaf]
    rough[leaf] = 0.04 * grain[leaf]


def flush_leaf(c, cache, sy, sx, u, v, leaf_r, leaf, shade, height, rough):
    """A flush painted steel leaf: one pressed sheet with a faint long
    waviness, its edges rounded over 12 mm, a kick plate's scuffed band
    across its foot (paint_door_front(leaf=), as boarded_leaf())."""
    import numpy as np
    from atlas import smoothstep
    wave = _nz(c, cache, 52, 24.0, 3.0)[sy, sx]
    fine = _nz(c, cache, 53, 0.6)[sy, sx]
    scuff = smoothstep(0.6, 1.8, _nz(c, cache, 54, 2.0, 0.8)[sy, sx])
    edge = np.clip(-_sd_rect(u, v, leaf_r) / 0.012, 0.0, 1.0)
    kick = v < 0.22
    shade[leaf] = ((1.0 + 0.015 * wave + 0.010 * fine) * (0.92 + 0.08 * edge)
                   * np.where(kick, 1.0 - 0.10 * scuff, 1.0))[leaf]
    height[leaf] = (0.006 + 0.004 * edge + 0.0002 * fine)[leaf]
    rough[leaf] = (0.02 * wave + np.where(kick, 0.10 * scuff, 0.0))[leaf]


def paint_door_front(c, w, cache, kit, surround=None, casing=CASING, leaf=None,
                     light=DOOR_LIGHT):
    """The default Kit.door. The street door's front, u across from the
    surround's left, v up from the sill: a slim surround (arrises rounded,
    a shadow line EDGE_LINE in from its outer edge), a painted timber
    casing *casing* wide round the opening (0: none, the opening's edge in
    the surround), the painted frame and the leaf in it (a glazed *light*,
    (width, height, foot over the sill), when the kit's door is glazed),
    and the canopy's front edge on the strip of the surround the canopy
    covers.

    *surround* is the surround's material, surround(c, cache, sy, sx, d)
    -> (shade, height) with *d* metres to the nearest arris (default
    _cast(), smooth cast concrete, on ID_CAST); *leaf* paints the leaf
    (default boarded_leaf(); flush_leaf() for a steel door)."""
    import numpy as np
    surround = surround or _cast
    leaf_paint = leaf or boarded_leaf
    rect = REGIONS["door_front"]
    sy, sx, u, v = _local(c, rect)
    W, H = DOOR_W, DOOR_LEAF_SPAN
    ow, oh = DOOR_OPEN
    notch = (W / 2 - ow / 2, W / 2 + ow / 2, -1.0, oh)
    d = np.minimum(np.minimum(u, W - u), H - v)
    d = np.minimum(d, np.maximum(_sd_rect(u, v, notch), 0.0))
    shade, height = surround(c, cache, sy, sx, d)
    mid = np.full(u.shape, ID_CAST, np.uint8)
    ao = np.ones(u.shape, np.float32)
    rough = np.zeros(u.shape, np.float32)
    outer = np.minimum(np.minimum(u, W - u), H - v)
    eline = np.exp(-((outer - EDGE_LINE) / 0.005) ** 2)
    shade *= 1.0 - 0.28 * eline
    height -= 0.0025 * eline
    ao *= 1.0 - 0.30 * eline
    sd_n = _sd_rect(u, v, notch)
    inside = sd_n < 0.0
    if casing > 0.0:
        # the painted timber casing round the opening: a flat face with a
        # quirk and a rounded back edge, standing 12 mm off the concrete
        cas = (sd_n >= 0.0) & (sd_n < casing)
        t = sd_n / casing
        mid[cas] = ID_FRAME
        height[cas] = (0.012 * np.clip((casing - sd_n) / 0.008, 0.0, 1.0)
                       - 0.003 * np.exp(-((t - 0.35) / 0.06) ** 2))[cas]
        shade[cas] = (1.0 - 0.12 * np.exp(-((t - 0.35) / 0.06) ** 2))[cas]
        ao[cas] = 1.0
    ao *= np.where((sd_n >= casing) & (sd_n < casing + 0.02),
                   1.0 - 0.35 * np.exp(-np.clip(sd_n - casing, 0.0, None) / 0.006), 1.0)
    lw, lh = DOOR_LEAF
    leaf_r = (W / 2 - lw / 2, W / 2 + lw / 2, -1.0, lh)
    sd_leaf = _sd_rect(u, v, leaf_r)
    frame = inside & (sd_leaf >= 0.0)
    mid[frame] = ID_FRAME
    shade[frame] = 0.90
    height[frame] = 0.012
    leaf = inside & (sd_leaf < 0.0)
    mid[leaf] = ID_DOOR
    leaf_paint(c, cache, sy, sx, u, v, leaf_r, leaf, shade, height, rough)
    gap = inside & (np.abs(sd_leaf) < 0.005)
    mid[gap] = ID_SEAL
    shade[gap] = 1.0
    height[gap] = 0.004
    ao[gap] = 0.6
    if kit.door_glazed:
        gw, gh, gv = light
        light = (W / 2 - gw / 2, W / 2 + gw / 2, gv, gv + gh)
        sd_l = _sd_rect(u, v, light)
        bead = leaf & (sd_l >= 0.0) & (sd_l < 0.035)
        height[bead] = 0.016
        shade[bead] = 1.04
        groove_l = leaf & (np.abs(sd_l - 0.035) < 0.004)
        shade[groove_l] *= 0.7
        glass = leaf & (sd_l < 0.0)
        mid[glass] = ID_GLASS
        height[glass] = 0.006
        shade[glass] = 1.0
        ao[glass] = 0.9
    # hardware: an escutcheon and a lever on the free stile, a kick plate's worth of wear
    hu = leaf_r[1] - 0.075
    plate = leaf & (np.abs(u - hu) < 0.022) & (np.abs(v - 1.02) < 0.12)
    lever = leaf & (u > hu - 0.11) & (u < hu + 0.012) & (np.abs(v - 1.08) < 0.011)
    for m, hh in ((plate, 0.016), (lever, 0.04)):
        mid[m] = ID_HW
        height[m] = hh
        shade[m] = 1.0
    ao[inside] *= 1.0 - 0.25 * np.exp(-np.maximum(-_sd_rect(u, v, notch)[inside], 0.0) / 0.06)
    # the canopy's front edge, on the strip of surround it covers
    cw, ct, _r = CANOPY
    cv = (CANOPY_FOOT, CANOPY_FOOT + ct)
    edge = (np.abs(u - W / 2) <= cw / 2 + 0.01) & (v >= cv[0] - 0.01) & (v <= cv[1] + 0.01)
    de = np.minimum(np.minimum(v - cv[0], cv[1] - v), cw / 2 - np.abs(u - W / 2))
    mid[edge] = ID_CAST
    height[edge] = (CAST_ARRIS * np.clip(de / 0.010, 0.0, 1.0))[edge]
    shade[edge] = (0.97 - 0.10 * (v < cv[0] + 0.012))[edge]
    ao[edge] = 1.0
    c.mid[sy, sx], c.shade[sy, sx], c.ao[sy, sx] = mid, shade, ao
    c.height[sy, sx], c.rough_var[sy, sx] = height, rough
    x, y, wd, hd = rect
    w.add("D", x - GUT, x + wd + GUT, y - GUT, y + 0.5 * PPM,
          lambda Y, X, nz: 0.10 * np.exp(-(Y - y) / (0.15 * PPM)), (ID_FRAME, ID_CAST))
    w.runs(x + (W - cw) / 2 * PPM, x + (W + cw) / 2 * PPM, y + (cv[0] - 0.5) * PPM,
           y + cv[0] * PPM, (ID_CAST,), 0.14, fall=0.20 * PPM)
    w.door(x + leaf_r[0] * PPM, x + leaf_r[1] * PPM, y, y + lh * PPM, (ID_DOOR,),
           handle=(x + hu * PPM, y + 1.05 * PPM))
    w.add("F", x, x + wd, y, y + hd, lambda Y, X, nz: 0.04 + 0.08 * nz("big"), (ID_DOOR,))
    w.add("D", x - GUT, x + wd + GUT, y - GUT, y + hd + GUT,
          lambda Y, X, nz: 0.03 + 0.04 * nz("blotch"), (ID_CAST,))
    w.runs(x - GUT, x + wd + GUT, y + hd - 0.6 * PPM, y + hd, (ID_CAST,), 0.08, fall=0.25 * PPM)


def paint_door_side(c, w, cache):
    """The door piece's two side faces: cast concrete, U the depth z from
    the mounting plane, V the height; arrises at the outer edges."""
    import numpy as np
    rect = REGIONS["door_side"]
    sy, sx, u, v = _local(c, rect)
    s = DOOR_SILL
    # the profile's outer edge: the step fronts and treads, the surround's face
    zf = np.where(v < s - RISER, ROLES["door"].reach,
                  np.where(v < s, SURROUND_Z + TREAD, SURROUND_Z))
    d = np.minimum(np.abs(zf - u), DOOR_SILL + DOOR_LEAF_SPAN - v)
    shade, height = _cast(c, cache, sy, sx, d)
    c.mid[sy, sx], c.shade[sy, sx], c.ao[sy, sx] = ID_CAST, shade, 1.0
    c.height[sy, sx], c.rough_var[sy, sx] = height, 0.0
    x, y, wd, hd = rect
    w.add("D", x - GUT, x + wd + GUT, y - GUT, y + hd + GUT,
          lambda Y, X, nz: 0.04 + 0.05 * nz("blotch")
          + 0.20 * np.exp(-np.clip(Y - y, 0, None) / (0.25 * PPM)), (ID_CAST,))


def paint_steps(c, w, cache):
    """The door's base and steps unrolled: u across, v up the lower front
    (the base) to the lower tread, the riser, and back over the upper tread
    into the opening to the leaf. Arrises at the nosings, a worn path."""
    import numpy as np
    from atlas import smoothstep
    rect = REGIONS["steps"]
    sy, sx, u, v = _local(c, rect)
    s = DOOR_SILL
    n1 = s - RISER                      # the lower nosing
    t1 = n1 + TREAD                     # the riser's foot
    n2 = t1 + RISER                     # the upper nosing
    d = np.minimum(np.abs(v - n1), np.abs(v - n2))
    d = np.minimum(d, np.minimum(u, DOOR_W - u))
    shade, height = _cast(c, cache, sy, sx, d)
    tread = ((v > n1) & (v < t1)) | (v > n2)
    path = np.exp(-((u - DOOR_W / 2) / 0.38) ** 2)
    worn = smoothstep(-0.6, 1.2, _nz(c, cache, 81, 3.0)[sy, sx]) * path
    shade = np.where(tread, shade * (1.0 + 0.10 * worn), shade)
    # nosings worn round and paler where they are trodden
    nose = np.exp(-np.minimum(np.abs(v - n1), np.abs(v - n2)) / 0.012) * path
    shade *= 1.0 + 0.06 * nose
    height = height - 0.002 * nose
    ao = (np.where(v > n2 + TREAD, 0.85, 1.0)
          * (1.0 - 0.15 * np.exp(-np.abs(v - t1) / 0.02))).astype(np.float32)
    c.mid[sy, sx], c.shade[sy, sx], c.ao[sy, sx] = ID_CAST, shade, ao
    c.height[sy, sx], c.rough_var[sy, sx] = height, np.where(tread, -0.08 * worn, 0.0)
    x, y, wd, hd = rect
    for a, b in ((n1, t1), (n2, STEPS_H)):
        w.add("D", x - GUT, x + wd + GUT, y + a * PPM, y + b * PPM,
              lambda Y, X, nz: 0.10 + 0.10 * nz("blotch"), (ID_CAST,))
    w.add("D", x - GUT, x + wd + GUT, y - GUT, y + n1 * PPM,
          lambda Y, X, nz: 0.06 + 0.06 * nz("blotch")
          + 0.24 * np.exp(-np.clip(Y - y, 0, None) / (0.22 * PPM)), (ID_CAST,))
    # trodden-in dirt in the treads' back corners
    for a in (t1, n2 + TREAD):
        w.add("D", x - GUT, x + wd + GUT, y + (a - 0.04) * PPM, y + a * PPM,
              (lambda a: lambda Y, X, nz: 0.16 * np.exp(-(y + a * PPM - Y) / (0.015 * PPM)))(a),
              (ID_CAST,))


def sectional_door(c, cache, sy, sx, u, v, door, panel, mid, shade, height, ao):
    """A sectional door's leaf, GARAGE_SECTIONS ribbed sections with dark
    joints, a bottom seal and a low handle: the first kit's garage door
    (paint_garage(door=)). Paints the *panel* mask of the arrays in place;
    *door* is the leaf's (u0, u1, v0, v1)."""
    import numpy as np
    sf, oh = door[2], door[3]
    sec_h = (oh - sf) / GARAGE_SECTIONS
    sv = np.mod(v - sf, sec_h)
    joint = np.minimum(sv, sec_h - sv) < 0.006
    rib_p = sec_h / 4.0
    rv = np.mod(sv, rib_p)
    rib = np.minimum(rv, rib_p - rv) < 0.004
    sheet = _nz(c, cache, 61, 40.0, 2.0)[sy, sx]
    shade[panel] = (1.0 + 0.02 * sheet[panel]) * np.where(joint[panel], 0.55,
                                                          np.where(rib[panel], 0.86, 1.0))
    height[panel] = np.where(joint[panel], 0.002, np.where(rib[panel], 0.006, 0.008))
    ao[panel] = np.where(joint[panel], 0.6, 1.0)
    seal = panel & (v < sf + 0.03)
    mid[seal] = ID_SEAL
    shade[seal] = 1.0
    handle = panel & (np.abs(u - GARAGE_W / 2) < 0.09) & (np.abs(v - (sf + 0.30)) < 0.02)
    mid[handle] = ID_HW
    height[handle] = 0.025
    shade[handle] = 1.0


UPOVER_RIB = 0.125               # an up-and-over leaf's vertical ribs
UPOVER_HANDLE = 0.95             # its handle over the slab


def upandover_door(c, cache, sy, sx, u, v, door, panel, mid, shade, height, ao):
    """An up-and-over door's one pressed steel leaf, the 1970s garage's:
    vertical V-ribs UPOVER_RIB apart, a rail across its top, a bottom seal,
    a turn handle with its lock plate at mid width (paint_garage(door=), as
    sectional_door())."""
    import numpy as np
    sf, oh = door[2], door[3]
    ru = np.mod(u - door[0], UPOVER_RIB)
    rib = np.minimum(ru, UPOVER_RIB - ru)
    groove = rib < 0.007
    lit = (ru > 0.007) & (ru < 0.016)              # the groove's sunlit flank
    sheet = _nz(c, cache, 62, 3.0, 40.0)[sy, sx]
    rail = v > oh - 0.10
    shade[panel] = ((1.0 + 0.02 * sheet)
                    * np.where(groove, 0.70, np.where(lit, 1.03, 1.0))
                    * np.where(rail, 0.96, 1.0))[panel]
    height[panel] = (np.where(groove, 0.004, 0.008) + np.where(rail, 0.002, 0.0))[panel]
    ao[panel] = np.where(groove, 0.80, 1.0)[panel]
    joint = panel & (np.abs(v - (oh - 0.10)) < 0.004)
    shade[joint] *= 0.6
    seal = panel & (v < sf + 0.03)
    mid[seal] = ID_SEAL
    shade[seal] = 1.0
    hv = sf + UPOVER_HANDLE
    plate = panel & (np.abs(u - GARAGE_W / 2) < 0.035) & (np.abs(v - hv) < 0.08)
    grip = panel & (np.abs(u - GARAGE_W / 2) < 0.11) & (np.abs(v - hv) < 0.014)
    for m, hh in ((plate, 0.012), (grip, 0.030)):
        mid[m] = ID_HW
        height[m] = hh
        shade[m] = 1.0
        ao[m] = 1.0


def paint_garage(c, w, cache, kit=None, surround=None, door=None):
    """The default Kit.garage. The garage's front: its surround and base,
    and the door in the opening (a dark frame, the leaf, a bottom seal, a
    handle). u across from the left, v up from the piece's foot.
    *surround* as paint_door_front()'s (default _cast(), on ID_CAST);
    *door* paints the leaf (default sectional_door(), white ribbed
    sections; upandover_door() for a one-leaf up-and-over door)."""
    import numpy as np
    surround = surround or _cast
    leaf_paint = door or sectional_door
    rect = REGIONS["garage"]
    sy, sx, u, v = _local(c, rect)
    W, H = GARAGE_W, GARAGE_H
    ow, oh = GARAGE_OPEN
    sf = GARAGE_SLAB_TOP
    opening = (W / 2 - ow / 2, W / 2 + ow / 2, GARAGE_SILL, oh)
    d = np.minimum(np.minimum(u, W - u), H - v)
    d = np.minimum(d, np.maximum(_sd_rect(u, v, opening), 0.0))
    shade, height = surround(c, cache, sy, sx, d)
    mid = np.full(u.shape, ID_CAST, np.uint8)
    ao = np.ones(u.shape, np.float32)
    rough = np.zeros(u.shape, np.float32)
    outer = np.minimum(np.minimum(u, W - u), H - v)
    eline = np.exp(-((outer - EDGE_LINE) / 0.005) ** 2)
    shade *= 1.0 - 0.28 * eline
    height -= 0.0025 * eline
    ao *= 1.0 - 0.30 * eline
    # a painted steel angle frame round the opening on the surround's face
    sd_o = _sd_rect(u, v, (opening[0], opening[1], -1.0, oh))
    band = (sd_o >= 0.0) & (sd_o < GARAGE_FRAME) & (v >= GARAGE_SILL)
    mid[band] = ID_GFRAME
    height[band] = (0.006 * np.clip((GARAGE_FRAME - sd_o) / 0.006, 0.0, 1.0))[band]
    shade[band] = 1.0
    ao *= np.where((sd_o >= GARAGE_FRAME) & (sd_o < GARAGE_FRAME + 0.02) & (v >= GARAGE_SILL),
                   1.0 - 0.3 * np.exp(-np.clip(sd_o - GARAGE_FRAME, 0.0, None) / 0.006), 1.0)
    door = (opening[0], opening[1], sf, oh)
    sd = _sd_rect(u, v, door)
    inside = sd < 0.0
    fr = inside & (sd > -0.04)
    mid[fr] = ID_GFRAME
    height[fr] = 0.010
    shade[fr] = 1.0
    panel = inside & (sd <= -0.04)
    mid[panel] = ID_GDOOR
    leaf_paint(c, cache, sy, sx, u, v, door, panel, mid, shade, height, ao)
    ao[inside] *=1.0 - 0.25 * np.exp(-np.maximum(-sd[inside], 0.0) / 0.06)
    c.mid[sy, sx], c.shade[sy, sx], c.ao[sy, sx] = mid, shade, ao
    c.height[sy, sx], c.rough_var[sy, sx] = height, rough
    x, y, wd, hd = rect
    X0, X1 = x + door[0] * PPM, x + door[1] * PPM
    w.splash(X0, X1, y + sf * PPM, y + oh * PPM, (ID_GDOOR, ID_GFRAME, ID_SEAL),
             amount=0.20, fall=0.22, specks=0.08)
    w.add("D", x - GUT, x + wd + GUT, y - GUT, y + hd + GUT,
          lambda Y, X, nz: 0.03 + 0.04 * nz("blotch"), (ID_CAST,))
    w.runs(x - GUT, x + wd + GUT, y + hd - 0.6 * PPM, y + hd, (ID_CAST,), 0.08, fall=0.25 * PPM)
    w.add("D", x - GUT, x + wd + GUT, y - GUT, y + GARAGE_SILL * PPM,
          lambda Y, X, nz: 0.06 + 0.06 * nz("blotch")
          + 0.22 * np.exp(-np.clip(Y - y, 0, None) / (0.15 * PPM)), (ID_CAST,))
    w.add("R", x + (opening[0] - GARAGE_FRAME) * PPM, x + (opening[1] + GARAGE_FRAME) * PPM,
          y + GARAGE_SILL * PPM, y + (GARAGE_SILL + 0.25) * PPM,
          lambda Y, X, nz: 0.12 * nz("blotch"), (ID_GFRAME,))


PARTS = {"reveal": paint_reveal, "lining": paint_lining, "sill": paint_sill,
         "drip": paint_sill_drip, "door_side": paint_door_side, "steps": paint_steps}


def paint_patches(c, cache):
    import atlas
    atlas.paint_patches(c, REGIONS, {"blank": (ID_BLANK, 1.0, 1.0),
                                     "flash": (ID_FLASH, 0.95, 1.0),
                                     "cast": (ID_CAST, 1.0, 1.0),
                                     "soffit": (ID_CAST, 0.72, 0.70)}, bleed=GUT)
    for n in ("blank", "flash", "cast", "soffit"):
        sy, sx, _, _ = _local(c, REGIONS[n])
        c.rough_var[sy, sx] = 0.0


def paint(kit, ss=None):
    """Paint *kit* once: ids, shade, AO, height, roughness offsets and
    weather; colour comes per variant."""
    import numpy as np
    import atlas
    import door_floor as DF
    import weathering
    problems = kit.problems()
    if problems:
        raise ValueError("plinth layout: " + "; ".join(problems))
    c = atlas.Canvas(ATLAS, ss or atlas.SS, PPM)
    c.rough_var = np.zeros_like(c.shade)
    w = weathering.Weather(c, clean=(ID_GLASS,), steel=STEEL)
    cache = {}
    for reg in PANELS:
        kit.wall(Surface(c, reg))
    paint_openings(c, w, kit)
    kit.part("reveal")(c, cache)
    (kit.post or paint_post)(c, w, cache, kit)
    kit.part("lining")(c, w)
    kit.part("sill")(c, w)
    (kit.door or paint_door_front)(c, w, cache, kit)
    kit.part("door_side")(c, w, cache)
    kit.part("steps")(c, w, cache)
    (kit.garage or paint_garage)(c, w, cache, kit)
    floor = garage_floor()
    DF.paint(c, floor, ID_FLOOR, bleed=GUT)
    DF.grain(c, ID_FLOOR, atlas.noise(c, 71, 0.8))
    DF.weather(w, floor, ID_FLOOR, bleed=GUT)
    paint_patches(c, cache)
    c.pad()
    # pad() carries the four channels and the weather; the roughness offsets too
    if c.padded.any():
        from scipy.ndimage import distance_transform_edt
        iy, ix = distance_transform_edt(c.padded, return_distances=False, return_indices=True)
        c.rough_var[...] = c.rough_var[iy, ix]
    return c


def maps(kit, ss=None):
    """{key: array} of a kit's PNGs: albedo_<variant> each, orm, normal and
    emission (glass lit as rooms)."""
    import atlas
    import glazing
    c = paint(kit, ss)
    cav = atlas.cavity(c, radius_px=1.2, depth_m=0.004)
    c.weather.dust(cav, kit.dust, amount=0.12)
    glass = atlas.coverage(c, ID_GLASS)
    out = {"orm": atlas.orm(c, kit.surface, c.rough_var, 0.5 * cav),
           "normal": atlas.normal_map(c, flat_ids=(ID_GLASS,)),
           "emission": glazing.night_rooms(glass > 0.0, atlas.emission(c, ID_GLASS))}
    for v in kit.variants:
        out["albedo_" + v] = glazing.rooms(glass >= 0.5, atlas.albedo(c, kit.lut(v),
                                                                      grime=0.18 * cav),
                                           base=kit.glass_base or glazing.BASE)
    return out


def export(asset_dirs, ss=None):
    """Paint each kit named by *asset_dirs* (props/plinth/<kit>_<role>) once
    and write its maps into each piece's export/ under the piece's name;
    the emission mask only where the piece carries glass."""
    import atlas
    by_kit = {}
    for d in asset_dirs:
        name = os.path.basename(os.path.normpath(d))
        kit, role = split_name(name)
        by_kit.setdefault(kit, []).append((d, name, role))
    written = []
    for kit_name, pieces in by_kit.items():
        kit = kit_of(kit_name)
        m = maps(kit, ss)
        for d, name, role in pieces:
            out = os.path.join(d, "export")
            os.makedirs(out, exist_ok=True)
            for key, arr in m.items():
                if key == "emission" and not kit.lit(role):
                    continue
                written.append(atlas.save(arr, os.path.join(out, "%s_%s.png" % (name, key))))
    return written


# ================================================================ geometry
# Everything below runs inside Blender only. Solids are stated in the glTF
# frame and placed in Blender's by _P().
def _P(x, y, z):
    return (x, -z, y)


def _region_uv(name, u0=0.0, v0=0.0, fu=None, fv=None):
    """A UV function onto region *name*: atlas px of (fu(g), fv(g)) metres,
    g the corner's glTF (x, y, z); by default u = x - u0, v = y - v0."""
    rx, ry, _, _ = REGIONS[name]
    fu = fu or (lambda g: g[0] - u0)
    fv = fv or (lambda g: g[1] - v0)

    def f(co):
        g = (co.x, co.z, -co.y)
        return (rx + fu(g) * PPM, ry + fv(g) * PPM)
    return f


def _patch(name):
    x, y, w, h = REGIONS[name]
    return lambda co: (x + w / 2.0, y + h / 2.0)


def _fill(B, loops, to3d, uv):
    import shell_build as SB
    SB.fill_planar(B, loops, to3d, uv)


def panel_solid(role):
    """A panel: its front on its region (split at x = 0 where the region is
    half the panel), the window reveals and closing faces, the flashing
    patch on top, its ends on its region's edge strips, back and bottom
    blank."""
    import shell_build as SB
    r = ROLES[role]
    hw, D, H = r.width / 2.0, PANEL_D, STOREY
    reg = PANEL_OF[role]
    rw = PANELS[reg][0]
    B = SB.Builder(ATLAS)
    halves = [(-hw, hw)] if r.width <= rw + 1e-9 else [(-hw, 0.0), (0.0, hw)]
    op, centres = OPENINGS.get(role, (None, ()))
    for a, b in halves:
        uv = _region_uv(reg, u0=a)
        holes = []
        for cx in centres:
            if a < cx < b:
                x0, x1 = cx - op.width / 2.0, cx + op.width / 2.0
                fs, bs = op.sill - op.drop, op.sill
                holes.append([(x0, fs), (x1, fs), (x1, op.head), (x0, op.head)])
                zf, zb = D, op.back
                slope = ((zf - zb) ** 2 + (bs - fs) ** 2) ** 0.5 / (zf - zb)
                B.face([_P(x0, fs, zf), _P(x1, fs, zf), _P(x1, bs, zb), _P(x0, bs, zb)],
                       _region_uv("sill", fu=(lambda x0: lambda g: g[0] - x0)(x0),
                                  fv=lambda g: (zf - g[2]) * slope))
                jamb = _region_uv("reveal", fu=lambda g: zf - g[2],
                                  fv=(lambda fs: lambda g: g[1] - fs)(fs))
                head = _region_uv("reveal", fu=lambda g: zf - g[2],
                                  fv=(lambda x0: lambda g: g[0] - x0)(x0))
                B.face([_P(x1, fs, zf), _P(x1, op.head, zf), _P(x1, op.head, zb),
                        _P(x1, bs, zb)], jamb)
                B.face([_P(x1, op.head, zf), _P(x0, op.head, zf), _P(x0, op.head, zb),
                        _P(x1, op.head, zb)], head)
                B.face([_P(x0, op.head, zf), _P(x0, fs, zf), _P(x0, bs, zb),
                        _P(x0, op.head, zb)], jamb)
                B.face([_P(x0, bs, zb), _P(x1, bs, zb), _P(x1, op.head, zb),
                        _P(x0, op.head, zb)], uv)
        _fill(B, [[(a, 0.0), (b, 0.0), (b, H), (a, H)]] + holes,
              lambda x, y: _P(x, y, D), uv)
    xs = sorted({x for ab in halves for x in ab})
    B.face([_P(x, H, D) for x in xs] + [_P(hw, H, 0.0), _P(-hw, H, 0.0)], _patch("flash"))
    B.face([_P(x, 0.0, D) for x in reversed(xs)] + [_P(-hw, 0.0, 0.0), _P(hw, 0.0, 0.0)],
           _patch("blank"))
    B.face([_P(-hw, 0.0, 0.0), _P(hw, 0.0, 0.0), _P(hw, H, 0.0), _P(-hw, H, 0.0)],
           _patch("blank"))
    right = min(r.width, rw)
    B.face([_P(-hw, 0.0, 0.0), _P(-hw, 0.0, D), _P(-hw, H, D), _P(-hw, H, 0.0)],
           _region_uv(reg, fu=lambda g: D - g[2]))
    B.face([_P(hw, 0.0, 0.0), _P(hw, H, 0.0), _P(hw, H, D), _P(hw, 0.0, D)],
           _region_uv(reg, fu=lambda g: right - (D - g[2])))
    return B


def post_solid():
    """The corner post: every side on the post's own region (smooth cast
    concrete, lighter than the panels, rounded arrises with a shadow line),
    U along each from the mounting plane, so the two outer faces meet on one
    texel column at the arris (symmetric about the diagonal x = z); the
    flashing wraps over its top."""
    import shell_build as SB
    r = ROLES["post"]
    s, H = r.width, STOREY
    B = SB.Builder(ATLAS)
    B.face([_P(0, 0, s), _P(s, 0, s), _P(s, H, s), _P(0, H, s)],
           _region_uv("post", fu=lambda g: g[0]))
    B.face([_P(s, 0, s), _P(s, 0, 0), _P(s, H, 0), _P(s, H, s)],
           _region_uv("post", fu=lambda g: g[2]))
    # the inner faces lie on the panels' ends, but 0.02 m of each stands
    # proud of the panel face: on the post's region, U across from the plane
    B.face([_P(s, 0, 0), _P(0, 0, 0), _P(0, H, 0), _P(s, H, 0)],
           _region_uv("post", fu=lambda g: g[0]))
    B.face([_P(0, 0, 0), _P(0, 0, s), _P(0, H, s), _P(0, H, 0)],
           _region_uv("post", fu=lambda g: g[2]))
    B.face([_P(0, H, 0), _P(0, H, s), _P(s, H, s), _P(s, H, 0)], _patch("flash"))
    B.face([_P(0, 0, 0), _P(s, 0, 0), _P(s, 0, s), _P(0, 0, s)], _patch("blank"))
    return B


def door_solid(sill=DOOR_SILL):
    """The street door: one prism of its side profile (base and two steps
    under the surround) with the opening cut into the surround's face to
    the leaf, and a flat cast canopy over the head reaching CANOPY[2].
    Triangle count: 60."""
    import shell_build as SB
    hw = DOOR_W / 2.0
    Z, LZ, T1, T2 = SURROUND_Z, LEAF_Z, SURROUND_Z + TREAD, ROLES["door"].reach
    s, top = sill, sill + DOOR_LEAF_SPAN
    ox, oh = DOOR_OPEN[0] / 2.0, sill + DOOR_OPEN[1]
    n1 = s - RISER
    B = SB.Builder(ATLAS)
    prof = [(0.0, 0.0), (T2, 0.0), (T2, n1), (T1, n1), (T1, s), (Z, s), (Z, top), (0.0, top)]
    side = _region_uv("door_side", fu=lambda g: g[2])
    for x in (-hw, hw):
        _fill(B, [prof], (lambda x: lambda z, y: _P(x, y, z))(x), side)
    B.face([_P(-hw, 0, 0), _P(hw, 0, 0), _P(hw, 0, T2), _P(-hw, 0, T2)], _patch("blank"))
    B.face([_P(-hw, 0, 0), _P(-hw, top, 0), _P(hw, top, 0), _P(hw, 0, 0)], _patch("blank"))
    B.face([_P(-hw, top, 0), _P(-hw, top, Z), _P(hw, top, Z), _P(hw, top, 0)], _patch("cast"))
    steps = lambda fv: _region_uv("steps", u0=-hw, fv=fv)   # noqa: E731
    B.face([_P(-hw, 0, T2), _P(hw, 0, T2), _P(hw, n1, T2), _P(-hw, n1, T2)],
           steps(lambda g: g[1]))
    B.face([_P(-hw, n1, T2), _P(hw, n1, T2), _P(hw, n1, T1), _P(-hw, n1, T1)],
           steps(lambda g: n1 + (T2 - g[2])))
    B.face([_P(-hw, n1, T1), _P(hw, n1, T1), _P(hw, s, T1), _P(-hw, s, T1)],
           steps(lambda g: n1 + TREAD + (g[1] - n1)))
    _fill(B, [[(-hw, T1), (hw, T1), (hw, Z), (ox, Z), (ox, LZ), (-ox, LZ), (-ox, Z), (-hw, Z)]],
          lambda x, z: _P(x, s, z), steps(lambda g: s + TREAD + (T1 - g[2])))
    cw, ct, cr = CANOPY
    c0, c1, cx = s + CANOPY_FOOT, s + CANOPY_FOOT + ct, cw / 2.0
    front = _region_uv("door_front", u0=-hw, v0=s)
    _fill(B, [[(-hw, s), (-ox, s), (-ox, oh), (ox, oh), (ox, s), (hw, s), (hw, top), (-hw, top)],
              [(-cx, c0), (cx, c0), (cx, c1), (-cx, c1)]],
          lambda x, y: _P(x, y, Z), front)
    # the flat cast canopy over the head: front on the strip of the
    # surround's region it covers, underside a soffit, top the sheet cap
    B.face([_P(-cx, c0, cr), _P(cx, c0, cr), _P(cx, c1, cr), _P(-cx, c1, cr)], front)
    B.face([_P(-cx, c0, Z), _P(cx, c0, Z), _P(cx, c0, cr), _P(-cx, c0, cr)], _patch("soffit"))
    B.face([_P(-cx, c1, cr), _P(cx, c1, cr), _P(cx, c1, Z), _P(-cx, c1, Z)], _patch("flash"))
    for x in (-cx, cx):
        B.face([_P(x, c0, Z), _P(x, c0, cr), _P(x, c1, cr), _P(x, c1, Z)], _patch("cast"))
    jamb = _region_uv("lining", fu=lambda g: Z - g[2], fv=lambda g: g[1] - s)
    B.face([_P(ox, s, Z), _P(ox, oh, Z), _P(ox, oh, LZ), _P(ox, s, LZ)], jamb)
    B.face([_P(-ox, oh, Z), _P(-ox, s, Z), _P(-ox, s, LZ), _P(-ox, oh, LZ)], jamb)
    B.face([_P(ox, oh, Z), _P(-ox, oh, Z), _P(-ox, oh, LZ), _P(ox, oh, LZ)],
           _region_uv("lining", fu=lambda g: Z - g[2], fv=lambda g: g[0] + ox))
    B.face([_P(-ox, s, LZ), _P(ox, s, LZ), _P(ox, oh, LZ), _P(-ox, oh, LZ)],
           _region_uv("door_front", u0=-hw, v0=s))
    return B


def garage_solid():
    """The garage: a box to the surround's face with the opening cut to the
    door from the floor slab's top, the slab's nosing on the face over the
    sill (scripts/door_floor.py's region); sides on the front region's edge
    strips."""
    import door_floor as DF
    import shell_build as SB
    hw, H = GARAGE_W / 2.0, GARAGE_H
    Z, GZ = SURROUND_Z, GARAGE_DOOR_Z
    s, sf = GARAGE_SILL, GARAGE_SILL + DF.T
    ox, oh = GARAGE_OPEN[0] / 2.0, GARAGE_OPEN[1]
    B = SB.Builder(ATLAS)
    front = _region_uv("garage", u0=-hw)
    _fill(B, [[(-hw, 0.0), (hw, 0.0), (hw, H), (-hw, H)],
              [(-ox, s), (ox, s), (ox, sf), (ox, oh), (-ox, oh), (-ox, sf)]],
          lambda x, y: _P(x, y, Z), front)
    slab = _region_uv("floor", u0=-ox, fv=lambda g: (g[1] - s) + (Z - g[2]))
    B.face([_P(-ox, s, Z), _P(ox, s, Z), _P(ox, sf, Z), _P(-ox, sf, Z)], slab)
    B.face([_P(-ox, sf, Z), _P(ox, sf, Z), _P(ox, sf, GZ), _P(-ox, sf, GZ)], slab)
    jamb = _region_uv("reveal", fu=lambda g: Z - g[2], fv=lambda g: g[1] - sf)
    B.face([_P(ox, sf, Z), _P(ox, oh, Z), _P(ox, oh, GZ), _P(ox, sf, GZ)], jamb)
    B.face([_P(-ox, oh, Z), _P(-ox, sf, Z), _P(-ox, sf, GZ), _P(-ox, oh, GZ)], jamb)
    B.face([_P(ox, oh, Z), _P(-ox, oh, Z), _P(-ox, oh, GZ), _P(ox, oh, GZ)],
           _region_uv("reveal", fu=lambda g: Z - g[2], fv=lambda g: g[0] + ox))
    B.face([_P(-ox, sf, GZ), _P(ox, sf, GZ), _P(ox, oh, GZ), _P(-ox, oh, GZ)], front)
    B.face([_P(-hw, 0, 0), _P(-hw, 0, Z), _P(-hw, H, Z), _P(-hw, H, 0)],
           _region_uv("garage", fu=lambda g: Z - g[2]))
    B.face([_P(hw, 0, 0), _P(hw, H, 0), _P(hw, H, Z), _P(hw, 0, Z)],
           _region_uv("garage", fu=lambda g: GARAGE_W - (Z - g[2])))
    B.face([_P(-hw, H, 0), _P(-hw, H, Z), _P(hw, H, Z), _P(hw, H, 0)], _patch("cast"))
    B.face([_P(-hw, 0, 0), _P(hw, 0, 0), _P(hw, 0, Z), _P(-hw, 0, Z)], _patch("blank"))
    B.face([_P(-hw, 0, 0), _P(-hw, H, 0), _P(hw, H, 0), _P(hw, 0, 0)], _patch("blank"))
    return B


def solid(role):
    if role in OPENINGS or role in ("wall_4", "wall_1"):
        return panel_solid(role)
    if role == "post":
        return post_solid()
    if role == "door":
        return door_solid()
    if role == "garage":
        return garage_solid()
    raise ValueError("no solid for role %r" % role)


def build_lod(name, role, level=0):
    """The one tier as an unlinked object: the solid welded, triangulated
    and checked closed with no zero-area face."""
    import bmesh
    from asset_build import to_object
    obj = to_object(solid(role), "%s_LOD%d" % (name, level))
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=1e-5)
    bmesh.ops.triangulate(bm, faces=bm.faces[:], quad_method='BEAUTY', ngon_method='BEAUTY')
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    flat = [f for f in bm.faces if f.calc_area() < 1e-8]
    open_ = [e for e in bm.edges if len(e.link_faces) != 2]
    if flat or open_:
        raise ValueError("%s: %d zero-area faces, %d edges not on two faces"
                         % (name, len(flat), len(open_)))
    bm.to_mesh(obj.data)
    bm.free()
    obj.data.name = obj.name + "_mesh"
    return obj


def piece_problems(name, role, obj):
    """The built tier against its role: bounds_problems() (which also puts
    nothing behind the mounting plane) and the triangle ceiling."""
    r = role_of(role)
    p = []
    if obj is not None:
        pts = [(v.co.x, v.co.z, -v.co.y) for v in obj.data.vertices]
        lo = [min(q[i] for q in pts) for i in range(3)]
        hi = [max(q[i] for q in pts) for i in range(3)]
        p += bounds_problems(r, lo, hi)
        obj.data.calc_loop_triangles()
        n = len(obj.data.loop_triangles)
        if n > r.ceiling:
            p.append("%s: %d triangles over the %s's %d" % (name, n, r.name, r.ceiling))
    return p


# =================================================================== facts
def footprint(role):
    """The piece's plan outline at ground level, build frame (x, y), front
    toward -Y: the base's whole plan (the door's treads included)."""
    r = role_of(role)
    lo, hi = expected_bounds(r)
    x0, x1, z1 = lo[0], hi[0], hi[2]
    return [(x0, -z1), (x1, -z1), (x1, 0.0), (x0, 0.0)]


def facts(role):
    """The facts sidecar's per-piece half (scripts/model_facts.py): no
    storeys or dwellings; the street door one main entrance at its sill,
    the garage one vehicle door at its sill (its floor_y_m, measured on
    LOD0, the slab's top); every other piece none."""
    import model_facts
    r = role_of(role)
    doors = []
    if r.name == "door":
        hw = DOOR_W / 2.0
        doors.append(model_facts.wall_door(
            "street", "entrance", (-hw, -SURROUND_Z), (hw, -SURROUND_Z), hw, DOOR_SILL,
            DOOR_LEAF[0], DOOR_LEAF[1], main=True))
    elif r.name == "garage":
        hw = GARAGE_W / 2.0
        doors.append(model_facts.wall_door(
            "garage", "vehicle", (-hw, -SURROUND_Z), (hw, -SURROUND_Z), hw, GARAGE_SILL,
            GARAGE_OPEN[0], GARAGE_OPEN[1] - GARAGE_SLAB_TOP))
    return {"hero": False, "dwellings": 0, "footprint": footprint(r),
            "storeys": [], "doors": doors}


# =================================================================== asset
def piece_asset(name, here):
    """(Asset, build_all, facts) for one piece: LOD0 alone, pivoted on its
    mounting plane as authored (the build frame's origin), night-lit when it
    carries glass."""
    import asset_build
    asset_build.check_toolchain()
    kit_name, role = split_name(name)
    kit = kit_of(kit_name)
    A = asset_build.Asset(name, here, list(kit.variants), kit.default_variant,
                          night_lit=kit.lit(role), levels=(0,), pivot=(0.0, 0.0, 0.0))
    def build_lod_checked(level):
        obj = build_lod(name, role, level)
        problems = piece_problems(name, role, obj)
        if problems:
            raise ValueError("%s: %s" % (name, "; ".join(problems)))
        return obj

    def build_all():
        return A.build_all(kit.problems, build_lod_checked)
    return A, build_all, (lambda: facts(role))


if __name__ == "__main__":
    if len(sys.argv) > 2 and sys.argv[1] == "export":
        for path in export(sys.argv[2:]):
            print(path)
    elif len(sys.argv) > 1 and sys.argv[1] == "check":
        print("\n".join(check_layout()) or "layout sound")
    else:
        print(__doc__)
