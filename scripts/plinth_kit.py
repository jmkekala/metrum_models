# SPDX-License-Identifier: GPL-3.0-or-later

"""The plinth storey kits of props/plinth/ (CLAUDE.md, Props, Plinth storey
pieces): the contract's numbers, stated once.

A kit is the pieces of one style sharing one texture set; each piece is its
own asset, <kit>_<role>, laid edge to edge by the consumer as the base
storey under a building raised above a sloping street. This module holds the
role table (sizes, depths, ceilings, glazing, the door each role states in
its facts sidecar), the storey and module, the tolerance and the sills, and
the bounds every piece must meet:

    import plinth_kit
    kit, role = plinth_kit.split_name("kivijalka_betoni_wall_4")
    lo, hi = plinth_kit.expected_bounds(role)                 # glTF frame
    problems = plinth_kit.bounds_problems(role, lo_seen, hi_seen)

Frame, as exported (glTF): +Y up, +Z out of the wall, +X to the right of a
viewer facing it, metres, origin at the pivot. The mounting plane is z = 0
and nothing lies behind it. A panel's pivot is on that plane at the bottom
centre of its width, so it spans x -w/2..+w/2, y 0..h, z 0..depth; the
post's is at the bottom on the corner where two mounting planes meet, so it
spans x 0..0.120 and z 0..0.120.

Pure Python at import, no bpy, numpy, scipy or Pillow at module level:
scripts/validate_asset.py imports it for the prop_plinth class. The atlas,
the solids and the facts helpers are to come in this same file, importing
what they need inside the functions that use them.
"""

import re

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
