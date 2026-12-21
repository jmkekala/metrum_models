# SPDX-License-Identifier: GPL-3.0-or-later

"""Deterministic rebuild of omakotitalo_kakikello_gable, all four LOD tiers.

    python3 facade_atlas.py export                 # the textures, first
    blender --background source.blend --python build.py

A Finnish "cuckoo-clock" house of the late 1970s: a sand-lime brick ground
storey under a 45 degree tiled roof that is more than half the height. The
gable faces the street, its timber front standing out over a full-width
balcony that runs out to the roof on both sides, wider than the brick below;
the roof's ridge leans out past its eaves, so the gable lies in deep shadow.

Closed solids joined by Blender's exact boolean: the brick body, whose walls
run up into the roof; the roof, one chevron slab with prowed ends; the
balcony's deck and its boarded front; the boarded rear gable, proud of the
brick; posts, a tie beam, terrace, steps, chimney, vent pipe, downpipes and
the roof kit. The union trims every wall to the soffit and removes what is
buried. Every number shared with the atlas is imported from facade_atlas.py.
"""

import functools
import importlib
import math
import os
import sys

import bmesh

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import facade_atlas as L  # noqa: E402
importlib.reload(L)

sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "scripts"))
import asset_build  # noqa: E402
import model_facts  # noqa: E402
from asset_build import to_object, union  # noqa: E402
import downpipes as DP  # noqa: E402
import roof_safety as RS  # noqa: E402
import shell_build as SB  # noqa: E402
from shell_build import InwardFrame, fill_region, overlap, rect_poly  # noqa: E402

asset_build.check_toolchain()
ASSET = L.ASSET
TINT = (1.0, 0.88, 0.72)         # the reference lit factor, warm white
BUILD = asset_build.Asset(ASSET, HERE, L.VARIANTS, L.DEFAULT_VARIANT, tint=TINT)
Builder = functools.partial(SB.Builder, L.ATLAS)
PPM = L.PPM
EPS = 1e-6
SQRT2 = math.sqrt(2.0)

# ------------------------------------------------------------------- massing
# Front (the street) faces -Y; the ridge runs along Y over x = 0.
HX = L.FRONT_W / 2.0
Y_FRONT, Y_REAR = -4.25, L.SIDE_L - 4.25
EAVE = 0.60                       # the eaves' overhang
X_EAVE = HX + EAVE
Z_SOFFIT = 3.25                   # where the soffit meets the side walls
ROOF_T = L.FASC_H / PPM           # the slab's vertical thickness
Z_UNDER = Z_SOFFIT + HX           # the soffit's apex; the slope is 45 degrees
Z_RIDGE = Z_UNDER + ROOF_T
INTO = 0.12                       # how far walls and boards run into the slab
Y_END_F, Y_END_R = -5.95, 5.95    # the roof's ends at the eaves
PROW = 0.40                       # how much further its ridge reaches
BARGE_T = 0.07                    # the barge boards' thickness, and how far they
BARGE_DROP = (0.10, 0.10, 0.10, 0.0)         # hang under the soffit, per tier

Y_BALC = -5.75                    # the balcony's outer face
BALC_T = 0.14                     # its boarded front
Z_CEIL, Z_DECK = 2.98, L.Z_STOREY - 0.02      # the deck; the door's sill is 2 cm up
Z_CHANGE = 3.12                   # brick to boards on the front, behind the deck
Z_PARAPET = L.Z_TIMBER + L.PARAPET_H
TIE = (5.86, 6.04)                # the tie beam across the gable's head
POSTS = (-3.62, -0.86, 0.86, 3.62)
POST_W = 0.14

GABLE_Y0, GABLE_Y1 = Y_REAR - 0.18, Y_REAR + 0.16    # the boarded rear gable

TERRACE = (3.80, -5.90, 0.15)     # half width, front edge, top
DOOR_STEP = (0.80, -4.80)         # half width, front edge; top 2 cm under the sill
BACK_STEP = [(-0.10, 0.0), (-0.10, 0.28), (0.62, 0.28), (0.62, 0.14), (0.92, 0.14),
             (0.92, 0.0)]         # (out from the rear wall, z)
BACK_STEP_W = 1.30

CHIMNEY = (-1.10, -0.50, 1.95, 2.75, 8.20)    # x0, x1, y0, y1, top
FLUE_WALL, FLUE_DEPTH = 0.12, 1.00
VENT = (1.30, 0.40, 0.08, 0.50)   # x, y, half section, height over the sheet


def under(x):
    """The soffit's height at *x*."""
    return Z_UNDER - abs(x)


def roof_end(x, rear=False):
    """The roof slab's end at *x*: the ridge leans out PROW past the eaves."""
    lean = PROW * (1.0 - abs(x) / X_EAVE)
    return Y_END_R + lean if rear else Y_END_F - lean


FRONT = ((-HX, Y_FRONT), (HX, Y_FRONT))
EAST = ((HX, Y_FRONT), (HX, Y_REAR))
REAR = ((HX, Y_REAR), (-HX, Y_REAR))
WEST = ((-HX, Y_REAR), (-HX, Y_FRONT))
WALLS = {
    "front": (FRONT, L.FRONT_PANELS, L.FRONT_ITEMS, L.FRONT_UP),
    "east": (EAST, L.EAST_PANELS, L.EAST_ITEMS, ()),
    "rear": (REAR, L.REAR_PANELS, L.REAR_ITEMS, ()),
    "west": (WEST, L.WEST_PANELS, L.WEST_ITEMS, ()),
}

# One pipe an eave: the east one at the street corner, the west one at the back.
EAST_PIPE = DP.eave_pipe(*EAST, 0.32, Z_SOFFIT, 1.0, EAVE)
WEST_PIPE = DP.eave_pipe(*WEST, 0.32, Z_SOFFIT, 1.0, EAVE)
DOWNPIPES = [EAST_PIPE, WEST_PIPE]

# The way up to the chimney: on the west eave wall's rear half, away from the
# catalog view. The roof ladder ends at the chimney's foot, so no walkway. The
# wall ladder's brackets are placed by hand, under the steep soffit's edge.
WEST_EAVE = RS.Eave(*WEST, Z_SOFFIT, EAVE, under(X_EAVE) + ROOF_T, 1.0)
KIT_S = Y_REAR - (CHIMNEY[2] + CHIMNEY[3]) / 2.0
WALL_LADDER = RS.WallLadder(WEST_EAVE, KIT_S, brackets=[0.60, 1.50, 2.40])
ROOF_LADDER = RS.RoofLadder(WEST_EAVE, KIT_S, Z_RIDGE + CHIMNEY[0] - 0.12)
KIT = [WALL_LADDER, ROOF_LADDER]

# ---------------------------------------------------------------------- tiers
# How an opening is built: "ring", the casing on the wall and the opening
# recessed inside it; "cut", one recess the casing's size; "flush", a quad.
ITEM_MODES = ("ring", "cut", "cut", "flush")
DOOR_STEP_TO = 3         # the front door's step: the last tier with it, plus one


# ================================================================ UV mappings
def uv_patch(name):
    return SB.uv_patch(L.PATCHES[name])


def uv_plinth(fr):
    return lambda co: (fr.s_of(co) * PPM, L.PLINTH_Y0 + co.z * PPM)


def uv_brick(fr):
    return lambda co: (fr.s_of(co) * PPM, L.BRICK_Y0 + (co.z - L.Z_FLOOR) * PPM)


def uv_vboard(fr, z0, z1):
    """True scale across the boards, stretched along them. The boards count
    from the wall's middle, so a panel centred there is symmetrical."""
    return lambda co: ((fr.s_of(co) - fr.L / 2.0 + 8.0) * PPM - 5.5,
                       L.VB_Y0 + (co.z - z0) / (z1 - z0) * L.VB_H)


def uv_item(fr, kind, s_left, z_bot):
    x0, y0 = L.ITEM_ORIGIN[kind]
    return SB.uv_region(fr, (x0, y0, 0, 0), s_left, z_bot, PPM)


def uv_boards_y(along):
    """Boarding whose boards run along Y, *along* its width per metre of x."""
    return lambda co: ((co.x * along + 8.0) * PPM,
                       L.SOF_Y0 + L.SOF_H * (0.5 + co.y / 14.0))


def uv_front_boards(co):
    """The balcony's front: level boards from the timber's foot up."""
    return ((co.x + 8.0) * PPM, L.HB_Y0 + (co.z - L.Z_TIMBER) * PPM)


# ====================================================================== walls
def item_rects(kind, s, z):
    return SB.item_rects(L.OPENINGS[kind], s, z)


def build_item(B, fr, kind, s, z, level):
    """Faces for one opening; returns the hole it needs in its wall region."""
    mode = ITEM_MODES[level]
    (ol, orr, ob, ot), (il, ir, ib, it) = item_rects(kind, s, z)
    fn = uv_item(fr, kind, ol, ob)
    depth = L.REVEAL_DEPTH.get(kind, L.REVEAL_DEFAULT)
    rev = uv_patch("reveal")
    # edge 0 is the bottom: a window's metal sill, a door's threshold
    cheeks = [uv_patch("tread" if kind == "door_front" or kind == "door_back" else "cap"),
              rev, rev, rev]
    o = rect_poly((ol, orr, ob, ot))
    if mode == "flush":
        B.face([fr.P(*p) for p in o], fn)
        return o
    if mode == "cut":
        SB.recess(B, fr, o, 0.0, depth, fn, cheeks)
        return o
    i = rect_poly((il, ir, ib, it))
    for k in range(4):
        B.face([fr.P(*o[k]), fr.P(*o[(k + 1) % 4]), fr.P(*i[(k + 1) % 4]), fr.P(*i[k])], fn)
    SB.recess(B, fr, i, 0.0, depth, fn, cheeks)
    if abs(ob - ib) < EPS:
        # a door has no bottom casing: the hole carries the leaf's corners too
        return [(ol, ob), (il, ib), (ir, ib), (orr, ob), (orr, ot), (ol, ot)]
    return o


def standing(items, zlo, level):
    """Openings whose threshold is this storey's floor line, as (left, right,
    vertices between them the storey below must carry, item, top)."""
    out = []
    for kind, s, z in items:
        outer, inner = item_rects(kind, s, z)
        if abs(outer[2] - zlo) < EPS:
            mids = [inner[0], inner[1]] if ITEM_MODES[level] == "ring" else []
            out.append((outer[0], outer[1], mids, (kind, s, z), outer[3]))
    return sorted(out)


def breaks(panels, s0, s1):
    return sorted({round(s, 6) for a, b, _ in panels for s in (a, b)
                   if s0 + EPS < s < s1 - EPS})


def build_wall(B, spec, level):
    """One elevation as panel-by-storey regions: plinth, ground storey, and the
    wall above the upper floor's line, which only the front shows. Regions
    carry their neighbours' breakpoints, so they meet on shared vertices."""
    (p0, p1), panels, items, items_up = spec
    fr = InwardFrame(p0, p1)
    gable = abs(fr.t.x) > 0.5
    # on the gable walls the cladding changes over behind the balcony's deck,
    # below the line the balcony door stands on
    upper = [(0.0, fr.L, "vboard")] if gable else panels
    layers = [(0.0, L.Z_FLOOR, [(a, b, "plinth") for a, b, _ in panels], ()),
              (L.Z_FLOOR, Z_CHANGE, panels, items),
              (Z_CHANGE, L.Z_STOREY, upper, ()),
              (L.Z_STOREY, None, upper, items_up)]
    last = len(layers) - 1

    def top(s):
        return under(HX - s if gable else HX) + INTO

    stand = [standing(it, zlo, level) for zlo, _zhi, _p, it in layers]
    for i, (zlo, zhi, pans, its) in enumerate(layers):
        cuts_dn = breaks(layers[i - 1][2], 0.0, fr.L) if i else []
        cuts_up = breaks(layers[i + 1][2], 0.0, fr.L) if i < last else (
            [fr.L / 2.0] if gable else [])
        for l, r, mids, _it, _t in (stand[i + 1] if i < last else []):
            cuts_up = cuts_up + [l, r] + mids
        for s0, s1, band in pans:
            zt = top if zhi is None else (lambda s: zhi)
            outline, cursor = [(s0, zlo)], s0
            for l, r, _mids, it, t in stand[i]:
                if not s0 < l < r < s1:
                    continue
                outline += [(s, zlo) for s in cuts_dn if cursor < s < l]
                outline += [(l, zlo), (l, t), (r, t), (r, zlo)]
                cursor = r
                build_item(B, fr, *it, level)
            outline += [(s, zlo) for s in cuts_dn if cursor < s < s1 - EPS]
            outline += [(s1, zlo), (s1, zt(s1))]
            outline += [(s, zt(s)) for s in sorted(set(cuts_up), reverse=True)
                        if s0 + EPS < s < s1 - EPS]
            outline += [(s0, zt(s0))]
            holes = []
            for kind, s, z in its:
                r = item_rects(kind, s, z)[0]
                if r[2] > zlo + EPS and s0 < r[0] and r[1] < s1:
                    holes.append(build_item(B, fr, kind, s, z, level))
            fn = {"plinth": uv_plinth(fr), "brick": uv_brick(fr),
                  "vboard": uv_vboard(fr, zlo if gable else L.Z_FLOOR,
                                      (zhi if i < last else Z_UNDER + INTO) if gable
                                      else L.Z_STOREY + 0.1)}[band]
            fill_region(B, fr, outline, holes, fn)


def body(level):
    """The house as one closed prism, its lid buried in the roof slab."""
    B = Builder()
    for spec in WALLS.values():
        build_wall(B, spec, level)
    z = Z_UNDER + INTO
    SB.close_solid(B, uv_patch("blank"), ridges=[[(0.0, Y_FRONT, z), (0.0, Y_REAR, z)]])
    return B


# ======================================================================= roof
def roof_slab(level):
    """The roof as one chevron slab. Its section has a vertex where each wall
    meets the soffit, and stations at the gable walls, so the visible soffits
    and the buried parts are faces of their own. At both ends the barge boards
    are the slab's last BARGE_T, hanging BARGE_DROP under the soffit."""
    B = Builder()
    sec = [(-X_EAVE, 0), (-HX, 0), (0.0, 0), (HX, 0), (X_EAVE, 0),
           (X_EAVE, 1), (0.0, 1), (-X_EAVE, 1)]
    drop = BARGE_DROP[level]
    ends = [(lambda x: roof_end(x), drop), (lambda x: roof_end(x) + BARGE_T, drop),
            (lambda x: roof_end(x) + BARGE_T, 0.0)] if drop else [(roof_end, 0.0)]
    rears = [(lambda x: roof_end(x, True) - BARGE_T, 0.0),
             (lambda x: roof_end(x, True) - BARGE_T, drop),
             (lambda x: roof_end(x, True), drop)] if drop else [
                 (lambda x: roof_end(x, True), 0.0)]
    stations = ends + [(lambda x: Y_FRONT, 0.0), (lambda x: Y_REAR, 0.0)] + rears

    def P(x, up, station):
        y, d = station
        return (x, y(x), under(x) + (ROOF_T if up else -d))

    def slope(co):
        return ((co.y + 8.0) * PPM, L.ROOF_Y0 + (X_EAVE - abs(co.x)) * SQRT2 * PPM)

    def fascia(co):
        return ((co.y + 8.0) * PPM, L.FASC_Y0 + max(0.0, co.z - under(X_EAVE)) * PPM)

    def barge(co):
        return ((abs(co.x) * SQRT2 + 4.0) * PPM, L.BARGE_Y0
                + (co.z - under(co.x) + drop) / (ROOF_T + drop) * L.BARGE_H)

    soffit, beam = uv_boards_y(SQRT2), uv_patch("beam")
    fns = [soffit] * 4 + [fascia, slope, slope, fascia]
    n = len(sec)
    for st0, st1 in zip(stations, stations[1:]):
        board = st0[1] > 0.0 or st1[1] > 0.0
        for k in range(n):
            a, b = sec[k], sec[(k + 1) % n]
            ring = [P(*a, st0), P(*b, st0), P(*b, st1), P(*a, st1)]
            if k in (4, 7) and st0[1] > 0.0 and st1[1] > 0.0:
                # a barge board's outer edge carries the soffit's corner where
                # the board steps up to it: the inner of its two stations
                inner = st1 if st0 is stations[0] else st0
                corner = P(a[0], 0, (inner[0], 0.0))
                at = {(4, True): 3, (4, False): 1, (7, True): 3, (7, False): 1}[
                    (k, inner is st1)]
                ring.insert(at, corner)
            B.face(ring, beam if board and k < 4 else fns[k])
    for st in (stations[0], stations[-1]):
        for half in ([(-X_EAVE, 0), (-HX, 0), (0.0, 0), (0.0, 1), (-X_EAVE, 1)],
                     [(0.0, 0), (HX, 0), (X_EAVE, 0), (X_EAVE, 1), (0.0, 1)]):
            B.face([P(x, up, st) for x, up in half], barge)
    return B


def across(poly, y0, y1, front, back, edges):
    """A solid with the (x, z) section *poly*, counter-clockwise seen from the
    street, from y0 to y1; *edges* has one UV function per edge."""
    B = Builder()
    B.face([(x, y0, z) for x, z in poly], front)
    B.face([(x, y1, z) for x, z in reversed(poly)], back)
    for k, fn in enumerate(edges):
        (ax, az), (bx, bz) = poly[k], poly[(k + 1) % len(poly)]
        B.face([(ax, y0, az), (ax, y1, az), (bx, y1, bz), (bx, y0, bz)], fn)
    return B


def to_roof(z0, z1):
    """A section between two heights whose sides run into the roof slab."""
    a, b = Z_UNDER + INTO - z0, Z_UNDER + INTO - z1
    return [(-a, z0), (a, z0), (b, z1), (-b, z1)]


def balcony():
    """The deck, the boarded front under and over it, and the tie beam."""
    blank, beam = uv_patch("blank"), uv_patch("beam")
    boards = uv_boards_y(1.0)
    deck = across(to_roof(Z_CEIL, Z_DECK), Y_BALC + 0.05, Y_FRONT + 0.10, blank, beam,
                  [boards, blank, boards, blank])
    front = across(to_roof(L.Z_TIMBER, Z_PARAPET), Y_BALC, Y_BALC + BALC_T,
                   uv_front_boards, uv_front_boards,
                   [beam, blank, uv_patch("cap"), blank])
    tie = across(to_roof(*TIE), Y_BALC, Y_BALC + BALC_T, beam, beam,
                 [beam, blank, beam, blank])
    return [(deck, "tmp_deck"), (front, "tmp_front"), (tie, "tmp_tie")]


def rear_gable(level):
    """The boarded gable over the back wall, proud of the brick and running
    out to the eaves, with the upper window in it."""
    B = Builder()
    z0, apex = L.Z_TIMBER, Z_UNDER + INTO
    a = apex - z0
    fr = InwardFrame((a, GABLE_Y1), (-a, GABLE_Y1))
    vb = uv_vboard(fr, z0, apex)
    holes = [build_item(B, fr, kind, s - HX + a, z, level) for kind, s, z in L.REAR_UP]
    fill_region(B, fr, [(0.0, z0), (2.0 * a, z0), (a, apex)], holes, vb)
    B.face([(-a, GABLE_Y0, z0), (a, GABLE_Y0, z0), (0.0, GABLE_Y0, apex)], vb)
    sec = [(-a, z0), (a, z0), (0.0, apex)]
    for k, name in enumerate(("beam", "blank", "blank")):
        (ax, az), (bx, bz) = sec[k], sec[(k + 1) % 3]
        B.face([(ax, GABLE_Y0, az), (ax, GABLE_Y1, az), (bx, GABLE_Y1, bz),
                (bx, GABLE_Y0, bz)], uv_patch(name))
    return B


# ============================================================ small solids
def box(x0, x1, y0, y1, z0, z1, side, top, bottom="blank"):
    side, top, bottom = (uv_patch(f) if isinstance(f, str) else f
                         for f in (side, top, bottom))
    return SB.box(Builder(), x0, x1, y0, y1, z0, z1, side, top, bottom)


def uv_concrete(co):
    """The plinth band on a step or a terrace edge, whichever way it faces."""
    return ((co.x + co.y + 16.0) * PPM, L.PLINTH_Y0 + co.z * PPM)


def back_steps():
    """The back door's landing and tread, extruded across the door."""
    B = Builder()
    x = HX - L.REAR_ITEMS[0][1]
    x0, x1 = x - BACK_STEP_W / 2.0, x + BACK_STEP_W / 2.0
    n = len(BACK_STEP)
    for k in range(n):
        (d0, z0), (d1, z1) = BACK_STEP[k], BACK_STEP[(k + 1) % n]
        flat = abs(z1 - z0) < EPS
        fn = uv_concrete if not flat else uv_patch("tread" if z0 > EPS else "blank")
        B.face([(x0, Y_REAR + d0, z0), (x1, Y_REAR + d0, z0),
                (x1, Y_REAR + d1, z1), (x0, Y_REAR + d1, z1)], fn)
    for x_, pts in ((x0, BACK_STEP), (x1, BACK_STEP[::-1])):
        B.face([(x_, Y_REAR + d, z) for d, z in pts], uv_concrete)
    return B


def chimney():
    x0, x1, y0, y1, zt = CHIMNEY

    def brick(co):
        # courses count down from the crown, on the brick band's upper rows
        return ((co.x + co.y + 8.0) * PPM, L.BRICK_Y0 + L.BRICK_H - (zt - co.z) * PPM)

    return asset_build.open_stack(
        Builder(), x0, x1, y0, y1, Z_RIDGE + x0 - 0.25, zt, FLUE_WALL, FLUE_DEPTH,
        brick, uv_patch("vent"), uv_patch("flue"), uv_patch("blank"))


def small_parts(level):
    hw, y1, zt = TERRACE
    parts = [(box(-hw, hw, y1, Y_FRONT + 0.10, 0.0, zt, uv_concrete, "pave"), "tmp_terrace"),
             (chimney(), "tmp_chimney"), (back_steps(), "tmp_back_steps")]
    w = POST_W / 2.0
    parts += [(box(x - w, x + w, Y_BALC + 0.01, Y_BALC + BALC_T - 0.01, zt - 0.05,
                   L.Z_TIMBER + 0.05, "post", "blank"), "tmp_post%d" % i)
              for i, x in enumerate(POSTS)]
    if level < DOOR_STEP_TO:
        sw, sy = DOOR_STEP
        parts.append((box(-sw, sw, sy, Y_FRONT + 0.10, zt - 0.05, L.Z_FLOOR - 0.02,
                          uv_concrete, "tread"), "tmp_step"))
    x, y, r, h = VENT
    zs = Z_RIDGE - x
    parts.append((box(x - r, x + r, y - r, y + r, zs - 0.2, zs + h, "vent", "vent"),
                  "tmp_vent"))
    return parts


# =================================================================== assembly
def build_lod(level):
    paint = RS.Paint(L.ATLAS, strip=L.PIPE_STRIP)
    kit = RS.solids(KIT, level, paint, extents=True)
    bare = RS.MODES[level][0] is None      # only the wall ladder's bare rails left
    pieces = [(roof_slab(level), "tmp_roof"), (rear_gable(level), "tmp_gable")]
    pieces += balcony() + small_parts(level)
    pieces += DP.solids(DOWNPIPES, *DP.MODES[level], L.PIPE_STRIP, L.ATLAS)
    pieces += [] if bare else kit
    obj = union(to_object(body(level), "tmp_body"),
                [to_object(B, name) for B, name in pieces], snap=asset_build.SNAP)
    obj.name = "{}_LOD{}".format(ASSET, level)
    obj.data.name = obj.name + "_mesh"
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=1e-4)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    # merge the coplanar splits the regions and the boolean left; UV seams stay
    bmesh.ops.dissolve_limit(bm, angle_limit=0.001, verts=bm.verts[:],
                             edges=bm.edges[:], delimit={'UV', 'MATERIAL'})
    bm.to_mesh(obj.data)
    bm.free()
    if bare:
        RS.append(obj, kit)
    return obj


# ===================================================================== checks
def check_layout():
    """The constraints that are invisible in the numbers and plain once
    rendered; a list of what is wrong."""
    p = []
    if (Z_SOFFIT - L.Z_FLOOR) * PPM > L.BRICK_H + 1:
        p.append("the brick storey outgrows its band")
    if X_EAVE * SQRT2 * PPM > L.ROOF_H:
        p.append("the slope outgrows the roof band")
    if L.PARAPET_H * PPM > L.HB_H:
        p.append("the balcony's front outgrows its band")
    if L.BALC_LEAF >= L.OPENINGS["balcony_set"][0]:
        p.append("the balcony door is wider than its set")
    # what runs into the roof stays inside the slab
    for label, x, z in (("a side wall", HX, Z_SOFFIT + INTO),
                        ("the body's lid", 0.0, Z_UNDER + INTO),
                        ("the balcony's foot", Z_UNDER + INTO - L.Z_TIMBER, L.Z_TIMBER)):
        if not (under(x) < z < under(x) + ROOF_T and x < X_EAVE):
            p.append("%s leaves the roof slab" % label)
    if Y_BALC < roof_end(X_EAVE) + 0.1:
        p.append("the roof does not cover the balcony")
    if Z_DECK + 2.1 > under(L.OPENINGS["balcony_set"][0] / 2.0 + 0.1):
        p.append("the balcony door's head is in the roof")
    if Z_CEIL - TERRACE[2] < 2.4:
        p.append("headroom on the terrace is under 2.4 m")
    for name, reach, x in (("terrace", TERRACE[1], TERRACE[0]),
                           ("back steps", -(Y_REAR + BACK_STEP[-1][0]), 0.0)):
        if reach < Y_END_F - PROW + 0.02:
            p.append("the %s reach past the ridge's end, which sets the bounds" % name)
    depth = GABLE_Y1 - L.REVEAL_DEFAULT
    if depth < Y_REAR + 0.01:
        p.append("the rear gable's window is behind the brick")
    if CHIMNEY[4] - FLUE_DEPTH < Z_RIDGE + CHIMNEY[1] + 0.05:
        p.append("the flue's floor is down in the roof")
    if not Z_RIDGE + 0.6 <= CHIMNEY[4]:
        p.append("the chimney stands under 0.6 m over the ridge")

    spans = {}
    for name, ((p0, p1), panels, items, up) in WALLS.items():
        fr = InwardFrame(p0, p1)
        if abs(panels[-1][1] - fr.L) > EPS:
            p.append("%s: the panels do not fill the wall" % name)
        rects = [(k, item_rects(k, s, z)[0]) for k, s, z in list(items) + list(up)]
        spans[name] = [(k, r[0], r[1]) for k, r in rects]
        for k, r in rects:
            if k != "balcony_set" and not any(a + 0.05 < r[0] and r[1] < b - 0.05
                                              for a, b, _ in panels):
                p.append("%s: %s at %.2f crosses a cladding panel" % (name, k, r[0]))
            if k.startswith("win") and r[2] + 0.08 - L.Z_FLOOR > 1.4 and k != "win_small":
                p.append("%s: %s has a sill over 1.4 m" % (name, k))
            if k != "balcony_set" and r[3] > L.Z_TIMBER - 0.05:
                p.append("%s: %s runs up into the timber" % (name, k))
        for i, (ka, a) in enumerate(rects):
            for kb, b in rects[i + 1:]:
                if overlap(a, b, 0.05):
                    p.append("%s: %s and %s overlap" % (name, ka, kb))
    p += DP.problems(EAST_PIPE, "the east downpipe", spans["east"])
    p += DP.problems(WEST_PIPE, "the west downpipe", spans["west"])
    p += RS.problems(WALL_LADDER, "the wall ladder", spans["west"]
                     + [("downpipe", WEST_PIPE.s - DP.A, WEST_PIPE.s + DP.A)])
    if max(WALL_LADDER.brackets) + RS.BRACKET > under(X_EAVE) - 0.05:
        p.append("a wall ladder bracket meets the soffit")
    return p


def build_all():
    return BUILD.build_all(check_layout, build_lod)


# ====================================================================== facts
def facts():
    """The sidecar's per-asset half, in the build frame. The footprint is the
    brick ground storey; the upper floor counts where the soffit is 1.6 m or
    more over it, wall to wall along the ridge."""
    half = Z_UNDER - (L.Z_STOREY + 1.6)
    leaf = L.OPENINGS["door_front"][:2]
    back = L.OPENINGS["door_back"][:2]
    s_set = L.FRONT_UP[0][1] - L.OPENINGS["balcony_set"][0] / 2.0 + L.BALC_LEAF / 2.0
    return {
        "hero": False,
        "dwellings": 1,
        "footprint": [(-HX, Y_FRONT), (HX, Y_FRONT), (HX, Y_REAR), (-HX, Y_REAR)],
        "storeys": [(L.Z_FLOOR, 2.0 * HX * L.SIDE_L), (L.Z_STOREY, 2.0 * half * L.SIDE_L)],
        "doors": [
            model_facts.wall_door("front", "entrance", *FRONT, L.FRONT_ITEMS[1][1],
                                  L.Z_FLOOR, *leaf, main=True),
            model_facts.wall_door("back", "service", *REAR, L.REAR_ITEMS[0][1],
                                  L.Z_FLOOR, *back),
            model_facts.wall_door("balcony", "balcony", *FRONT, s_set, L.Z_STOREY,
                                  L.BALC_LEAF, L.OPENINGS["balcony_set"][1]),
        ],
    }


def render_views(out_dir, level=0, res=(1400, 1000)):
    """The working views CLAUDE.md asks for before export, and three more at
    eye level; not committed."""
    return SB.render_views(BUILD, out_dir, level, res, figures=((-3.0, -7.2),), views=(
        SB.AERIAL, SB.AERIAL_REAR,
        SB.look("eye_front", (4.5, -15.0, 1.7), (0.0, -3.0, 3.4)),
        SB.look("eye_rear", (-7.5, 13.5, 1.7), (0.0, 3.0, 3.2)),
        SB.look("entrance", (2.6, -9.6, 1.7), (-0.2, -4.2, 1.9))))


if __name__ == "__main__":
    BUILD.main(build_all, facts)
