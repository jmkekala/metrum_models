# SPDX-License-Identifier: GPL-3.0-or-later

"""Deterministic rebuild of lamellitalo_peltikerros, all four LOD tiers.

    python3 facade_atlas.py export                 # the textures, first
    blender --background source.blend --python build.py

A Finnish slab block of about 2016-24: two storeys of earthy smooth render
under a set-back top storey in dark standing-seam sheet, one shallow slope over
all of it from the street down to the yard. The step between the two is a real
terrace behind the street wall's parapet.

The walls are one closed solid: the rendered ring with its parapet, capping,
terrace deck and the sheet-clad storey behind it, the open corner loggias and
the doors' niches cut into it. The roof slab, balconies, canopies, downpipes
and roof housings are closed solids joined to it by an exact union; the loggia
fronts and the terraces' screens, and from LOD2 everything that stands against
the walls, are closed solids that touch nothing, appended after the weld. Every
number shared with the atlas comes from facade_atlas.py.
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
importlib.reload(L)       # an interactive session must not keep a stale layout

sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "scripts"))
import asset_build  # noqa: E402
import door_floor as DF  # noqa: E402
import downpipes as DP  # noqa: E402
import model_facts  # noqa: E402
import roof_safety as RS  # noqa: E402
import shell_build as SB  # noqa: E402
from asset_build import to_object, union  # noqa: E402
from shell_build import InwardFrame, overlap, rect_poly  # noqa: E402

asset_build.check_toolchain()
TINT = (1.0, 0.88, 0.72)         # the reference lit factor, warm white
BUILD = asset_build.Asset(L.ASSET, HERE, L.VARIANTS, L.DEFAULT_VARIANT, tint=TINT)
Builder = functools.partial(SB.Builder, L.ATLAS)
PPM = L.PPM
EPS = 1e-6
GAP = 2.0 * RS.LEAN_GAP          # what stands clear of the building
BURY = 0.05                      # what runs into it

# ------------------------------------------------------------------- massing
# Front (the street) faces -Y.
HX = L.HX
Y_STREET, Y_YARD = -5.30, -5.30 + L.DEPTH            # 4.70
Y_SET = Y_STREET + L.SETBACK                         # -4.10, the top storey
Y_OUT = 6.20                     # the canopies' and the balconies' reach
PAR_T = 0.25                     # the parapet's thickness
Y_PAR = Y_STREET + PAR_T
RX, RY0, RY1 = 20.10, -4.40, -4.40 + L.ROOF_RUN      # the roof's edges, 5.10
Z_HIGH = 10.60                   # its top at the street; 9.60 at the yard
TAN = L.ROOF_FALL / L.ROOF_RUN   # 1:9.5


def roof_z(y):
    """The roof's surface at *y*."""
    return Z_HIGH - (y - RY0) * TAN


def lid_z(y):
    """The wall solid's lid, in the middle of the roof slab."""
    return roof_z(y) - L.EDGE_T / 2.0


FR = {
    "street": InwardFrame((-HX, Y_STREET), (HX, Y_STREET)),
    "set": InwardFrame((-HX, Y_SET), (HX, Y_SET)),
    "east": InwardFrame((HX, Y_STREET), (HX, Y_YARD)),
    "yard": InwardFrame((HX, Y_YARD), (-HX, Y_YARD)),
    "west": InwardFrame((-HX, Y_YARD), (-HX, Y_STREET)),
}


def _items():
    """(kind, s, z, turned over) on each wall."""
    out = {"street": [(k, x + HX, z, f) for k, x, z, f in L.lower_items()],
           "set": [(k, x + HX, z, f) for k, x, z, f in L.upper_items()],
           "yard": [(k, HX - x, z, f) for k, x, z, f in L.rear_items()],
           "east": L.side_items()}
    out["west"] = [(k, L.DEPTH - s, z, not f) for k, s, z, f in L.side_items()]
    return out


ITEMS = _items()
LOGGIAS = [(sx, z) for sx in (-1.0, 1.0) for z in L.FLOORS[:2]]

CANOPY_W, CANOPY_Z = 3.00, (2.70, 2.70 + 0.16)
PIPES = [DP.eave_pipe((HX, Y_YARD), (-HX, Y_YARD), HX - x,
                      roof_z(RY1) - L.EDGE_T + (RY1 - Y_YARD) * TAN, TAN, RY1 - Y_YARD)
         for x in (14.80, 0.0, -14.80)]
PIPE_MODES = DP.MODES[:2] + ((3, False), (3, False))
SCREEN_T, SCREEN_Z = 0.06, 7.85              # between the terraces

HOUSINGS, HOUSE = (-9.60, 9.30), (0.90, -2.60, -1.40, 0.75)     # half x, y0, y1, up
HATCH = (-2.40, -1.60, -1.90, -1.00, 0.22)                      # x0, x1, y0, y1, up
VENTS = [(-15.2, 0.6), (-5.4, 1.4), (-4.6, 1.4), (4.4, 1.4), (5.2, 1.4), (15.0, 0.6)]
VENT = (0.11, 0.50)

# ---------------------------------------------------------------------- tiers
# ring: the dark surround on the wall and the opening recessed inside it; cut:
# one recess the surround's size; flush: a flat face. LOD2 keeps the street's
# reveals, whose shadows are most of what that front is seen by. LOD3's walls
# are painted; the niches and the open loggias stay recesses on every tier.
ITEM_MODES = ("ring", "cut", "flush")
STREET_MODES = ("ring", "cut", "cut")
APART = 2        # from this tier on what stands against the walls is loose


# ================================================================ UV mappings
def patch(name):
    return SB.uv_patch(L.PATCHES[name])


def uv_render(fr):
    return lambda co: (40.0 + fr.s_of(co) * PPM, L.REN_Y0 + co.z * L.REN_V)


def uv_metal(fr):
    return lambda co: (40.0 + fr.s_of(co) * PPM, L.MET_Y0 + (co.z - L.MET_Z0) * L.MET_V)


def uv_item(fr, kind, s_left, z_bot, flip=False):
    return SB.uv_region(fr, L.ITEM_ORIGIN[kind] + L.item_size_px(kind), s_left, z_bot, PPM,
                        flip)


def uv_far(fr, name, flip=False):
    """One of the far tier's painted elevations."""
    return SB.uv_region(fr, L.FAR[name], 0.0, L.FAR_Z0.get(name, 0.0), L.PPM3, flip)


def uv_band(y0, along, z_ref=None):
    """An edge band: V up from the edge's own foot, *z_ref(co)*."""
    return lambda co: ((along(co) + 24.0) * PPM, y0 + (co.z - z_ref(co)) * PPM)


# ====================================================================== walls
def rects(kind, s, z):
    return SB.item_rects(L.OPENINGS[kind], s, z)


def build_item(B, fr, kind, s, z, flip, mode):
    """Faces for one opening; returns the outline it leaves in the wall."""
    outer, inner = rects(kind, s, z)
    (ol, orr, ob, ot), (il, ir, ib, it) = outer, inner
    fn = uv_item(fr, kind, ol, ob, flip)
    depth = L.REVEAL_DEPTH.get(kind, L.REVEAL_DEFAULT)
    if kind == "entrance":                        # the niche stays on LOD2 too
        x, y, _w, _h = L.OAK

        def oak(co):
            return (x - fr.out_of(co) * PPM, y + co.z * PPM)
        return DF.recess(B, fr, inner, 0.0, depth, fn, [None, oak, patch("oak"), oak], L.FLOOR)
    out = rect_poly(outer)
    steel = [patch("sill")] + [patch("steel")] * 3
    if mode == "flush":
        B.face([fr.P(*p) for p in out], fn)
    elif mode == "cut":
        SB.recess(B, fr, out, 0.0, depth, fn, steel)
    else:
        SB.recess(B, fr, rect_poly(inner), 0.0, depth, fn, steel)
        for a, b, c, d in (((ol, ob), (il, ib), (il, it), (ol, ot)),
                           ((ir, ib), (orr, ob), (orr, ot), (ir, it)),
                           ((il, it), (ir, it), (orr, ot), (ol, ot)),
                           ((ol, ob), (orr, ob), (ir, ib), (il, ib))):
            B.face([fr.P(*p) for p in (a, b, c, d)], fn)
    return out


def loggia_holes(name):
    """The open loggias' rectangles on one wall."""
    w = HX - L.LOG_X
    s = {"street": ((L.POST, w), (2.0 * HX - w, 2.0 * HX - L.POST)),
         "east": ((L.POST, L.LOG_D),),
         "west": ((L.DEPTH - L.LOG_D, L.DEPTH - L.POST),)}.get(name, ())
    return [(a, b, z, z + L.LOG_H) for a, b in s for z in L.FLOORS[:2]]


def loggia(B, sx, zf, level):
    """An open corner loggia behind its two openings: a room 1.5 m deep round
    the corner's post, its back wall with a door and a window."""
    x0, x1, xp = sx * L.LOG_X, sx * HX, sx * (HX - L.POST)
    ya, yb, yp = Y_STREET, Y_STREET + L.LOG_D, Y_STREET + L.POST
    zt = zf + L.LOG_H
    plan = [(x0, ya), (xp, ya), (xp, yp), (x1, yp), (x1, yb), (x0, yb)]
    B.face([(x, y, zf) for x, y in plan], patch("pave"))
    B.face([(x, y, zt) for x, y in plan], patch("ceiling"))
    # frames seen from inside the loggia, their walls' faces toward it
    back = InwardFrame((min(x0, x1), yb), (max(x0, x1), yb))
    whole = rect_poly((0.0, back.L, zf, zt))
    if level == 3:                                # painted with the street wall
        B.face([back.P(*p) for p in whole], uv_far(FR["street"], "lower"))
    else:
        unit = back.L - 1.75 if sx < 0 else 1.75
        placed = [build_item(B, back, "lodge", unit, zf + L.SILL["lodge"], False,
                             "cut" if level == 0 else "flush")]
        SB.fill_region(B, back, whole, placed, uv_render(back))
    side = InwardFrame((x0, yb), (x0, ya)) if sx < 0 else InwardFrame((x0, ya), (x0, yb))
    B.face([side.P(0.0, zf), side.P(side.L, zf), side.P(side.L, zt), side.P(0.0, zt)],
           uv_render(side))
    for p, q in (((xp, ya), (xp, yp)), ((xp, yp), (x1, yp))):
        fr = InwardFrame(p, q)
        B.face([p + (zf,), q + (zf,), q + (zt,), p + (zt,)], uv_render(fr))


def body(level):
    """The walls, the terrace and the set-back storey as one closed solid,
    its lid buried in the roof."""
    B = Builder()
    far = level == 3
    zs, zy = lid_z(Y_SET), lid_z(Y_YARD)
    zp, zd = L.Z_PAR, L.Z_DECK
    ix = 2.0 * HX - PAR_T

    def wall(name, outline, zone, uv):
        """A wall region with the openings whose foot lies in *zone*; on the
        far tier only those that stay recessed."""
        fr, holes, foot = FR[name], [], []
        modes = STREET_MODES if name in ("street", "set") else ITEM_MODES
        for it in ITEMS[name]:
            if zone[0] - EPS <= it[2] < zone[1] and (not far or it[0] == "entrance"):
                h = build_item(B, fr, *it, None if far else modes[level])
                (foot if it[0] == "entrance" else holes).append(h)
        holes += [rect_poly(r) for r in loggia_holes(name) if zone[0] <= r[2] < zone[1]]
        out = [outline[0]]
        for h in sorted(foot):                    # a niche notches the wall's foot
            out += [h[0], h[5], h[4], h[3], h[2], h[1]]
        SB.fill_region(B, fr, SB.dedupe(out + outline[1:]), holes, uv(fr))

    def mirrored(pts):
        """A gable's outline on the other gable, from its lower left corner."""
        pts = [(L.DEPTH - s, z) for s, z in reversed(pts)]
        k = min(range(len(pts)), key=lambda i: (round(pts[i][1], 4), pts[i][0]))
        return pts[k:] + pts[:k]
    street = [(0.0, 0.0), (2.0 * HX, 0.0), (2.0 * HX, zp), (0.0, zp)]
    setb = [(PAR_T, zd), (ix, zd), (ix, zp), (2.0 * HX, zp), (2.0 * HX, zs), (0.0, zs),
            (0.0, zp), (PAR_T, zp)]
    d, b = L.DEPTH, L.SETBACK
    gable = [(0.0, 0.0), (d, 0.0), (d, zd), (b, zd), (b, zp), (0.0, zp)]
    top = [(b, zd), (d, zd), (d, zy), (b, zs), (b, zp)]
    if far:
        wall("street", street, (0.0, zd), lambda fr: uv_far(fr, "lower"))
        B.face([FR["set"].P(*p) for p in setb], uv_far(FR["set"], "upper"))
        whole = [(0.0, 0.0), (d, 0.0), (d, zy), (b, zs), (b, zp), (0.0, zp)]
        for name in ("east", "west"):
            wall(name, whole if name == "east" else mirrored(whole), (0.0, zd),
                 lambda fr, flip=name == "west": uv_far(fr, "side", flip))
        B.face([FR["yard"].P(*p) for p in rect_poly((0.0, 2.0 * HX, 0.0, zy))],
               uv_far(FR["yard"], "rear"))
    else:
        wall("street", street, (0.0, zd), uv_render)
        wall("set", setb, (zd, 99.0), uv_metal)
        for name in ("east", "west"):
            for pts, zone, uv in ((gable, (0.0, zd), uv_render), (top, (zd, 99.0), uv_metal)):
                wall(name, pts if name == "east" else mirrored(pts), zone, uv)
        wall("yard", rect_poly((0.0, 2.0 * HX, 0.0, zd)), (0.0, zd), uv_render)
        wall("yard", rect_poly((0.0, 2.0 * HX, zd, zy)), (zd, 99.0), uv_metal)
    for sx, zf in LOGGIAS:
        loggia(B, sx, zf, level)
    # the parapet's capping, its inner faces and the terrace
    xi = HX - PAR_T
    B.face([(-HX, Y_STREET, zp), (HX, Y_STREET, zp), (HX, Y_SET, zp), (xi, Y_SET, zp),
            (xi, Y_PAR, zp), (-xi, Y_PAR, zp), (-xi, Y_SET, zp), (-HX, Y_SET, zp)],
           patch("cap"))
    for p, q in (((-xi, Y_SET), (-xi, Y_PAR)), ((-xi, Y_PAR), (xi, Y_PAR)),
                 ((xi, Y_PAR), (xi, Y_SET))):
        fr = InwardFrame(p, q)
        B.face([p + (zd,), q + (zd,), q + (zp,), p + (zp,)], uv_render(fr))
    B.face([(-xi, Y_PAR, zd), (xi, Y_PAR, zd), (xi, Y_SET, zd), (-xi, Y_SET, zd)],
           patch("deck"))
    B.face([(-HX, Y_SET, zs), (HX, Y_SET, zs), (HX, Y_YARD, zy), (-HX, Y_YARD, zy)],
           patch("blank"))
    SB.close_solid(B, patch("blank"), count=1)
    return B


# ======================================================================= roof
def roof():
    """The roof as one slab on the slope, its edges folded sheet, the gutter
    painted on the yard's."""
    B = Builder()
    k = math.hypot(1.0, TAN)
    c = [(-RX, RY0), (RX, RY0), (RX, RY1), (-RX, RY1)]
    t = L.EDGE_T
    lo = [(x, y, roof_z(y) - t) for x, y in c]
    hi = [(x, y, roof_z(y)) for x, y in c]

    def foot(co):
        return roof_z(co.y) - t
    along = (lambda co: co.x, lambda co: co.y, lambda co: -co.x, lambda co: -co.y)
    for i in range(4):
        n = (i + 1) % 4
        B.face([lo[i], lo[n], hi[n], hi[i]],
               uv_band(L.FASC_Y0 if i == 2 else L.EDGE_Y0, along[i], foot))
    B.face(hi, lambda co: ((co.x + 24.0) * PPM,
                           L.ROOF_Y0 + (RY1 - co.y) * k * L.ROOF_H / L.SLOPE))
    B.face(lo[::-1], patch("soffit"))
    return B


def on_roof(x0, x1, y0, y1, top, sink, sides, cap):
    """A box standing on the slope, level on top *top* over its high side, its
    foot *sink* under the sheet (negative: clear of it)."""
    B = Builder()
    ring = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    lo = [(x, y, roof_z(y) - sink) for x, y in ring]
    zt = roof_z(y0) + top
    for k in range(4):
        n = (k + 1) % 4
        B.face([lo[k], lo[n], ring[n] + (zt,), ring[k] + (zt,)], sides)
    B.face([p + (zt,) for p in ring], cap)
    B.face(lo[::-1], patch("blank"))
    return B


def housing(x, level):
    """A roof fan's low housing in the wall's sheet."""
    hx, y0, y1, up = HOUSE

    def side(co):
        return ((co.x + co.y) * PPM + 8.0, L.MET_Y0 + 40.0 + (co.z - roof_z(co.y)) * L.MET_V)
    return on_roof(x - hx, x + hx, y0, y1, up, 0.08 if level < APART else -GAP, side,
                   patch("cap"))


def hatch(level):
    x0, x1, y0, y1, up = HATCH
    return on_roof(x0, x1, y0, y1, up, 0.08 if level < APART else -GAP, patch("sheet"),
                   patch("hatch"))


def vent(x, y):
    r, h = VENT
    return on_roof(x - r, x + r, y - r, y + r, h, 0.08, patch("vent"), patch("sheet"))


# ================================================================ projections
def canopy(x, level):
    """The thin sheet canopy over one stair door."""
    hw = CANOPY_W / 2.0
    y1 = Y_STREET + (BURY if level < APART else -GAP)
    edge = uv_band(L.EDGE_Y0 + 2.0, lambda co: co.x + co.y, lambda co: CANOPY_Z[0])
    return SB.box(Builder(), x - hw, x + hw, -Y_OUT, y1, *CANOPY_Z, edge, patch("cap"),
                  patch("canopy"))


def stack(x, level):
    """One stack of glazed balconies: storey by storey dark fronts and glazing
    between pale slab edges, a lid over the top one. Near, the slabs and the
    lid stand out from the glazing."""
    near = level < APART
    hw = L.STACK_W / 2.0
    y0 = Y_YARD + (-BURY if near else GAP)
    y1 = Y_OUT - (0.06 if near else 0.0)
    ring = [(x - hw, y0), (x + hw, y0), (x + hw, y1), (x - hw, y1)]
    fx, fy, _w, _h = L.FRONT
    sx, sy, sw, _h = L.FSIDE
    zs = [L.FLOORS[k] - 0.15 for k in range(3)] + [L.STACK_TOP]
    B = Builder()
    for z0, z1 in zip(zs, zs[1:]):
        def front(co, z0=z0):
            return (fx + (x + hw - co.x) * PPM, fy + (co.z - z0) * PPM)

        def side(co, z0=z0):
            return (sx + min(max(co.y - Y_YARD, 0.0), L.STACK_D) * PPM, sy + (co.z - z0) * PPM)
        for k, fn in ((1, side), (2, front), (3, side)):
            p, q = ring[k], ring[(k + 1) % 4]
            B.face([p + (z0,), q + (z0,), q + (z1,), p + (z1,)], fn)
    a, b = ring[0], ring[1]                       # the back, against the wall
    B.face([a + (0.0,), b + (0.0,)] + [b + (z,) for z in zs[1:]]
           + [a + (z,) for z in reversed(zs[1:])], patch("blank"))
    B.face([p + (zs[-1],) for p in ring], patch("cap"))
    B.face([p + (0.0,) for p in reversed(ring)], patch("blank"))
    out = [(B, "tmp_stack")]
    if near:
        def edge(co):                             # the slab's own rows of the front
            return (fx + 8.0 + abs(co.x - x + co.y) * 40.0, fy + 6.0)
        for zf in L.FLOORS:
            z0 = zf - 0.15
            out.append((SB.box(Builder(), x - hw - 0.05, x + hw + 0.05, y0, Y_OUT, z0,
                               z0 + L.BALC_SLAB, edge, patch("slab"), patch("slab")),
                        "tmp_slab"))
    lap = 0.05 if near else 0.0
    lid = [(x - hw - lap, y0), (x + hw + lap, y0), (x + hw + lap, Y_OUT), (x - hw - lap, Y_OUT)]
    zl = L.STACK_TOP + (0.0 if near else GAP)
    out.append((SB.prism(Builder(), lid, zl, L.STACK_TOP + 0.18, patch("sheet"), patch("cap"),
                         patch("soffit")), "tmp_lid"))
    return out


def rails():
    """The open loggias' dark sheet fronts, clear of walls and floors."""
    out = []
    fx, fy, fw, _h = L.FRONT
    a, b = L.RAIL_IN, L.RAIL_IN + L.RAIL_T
    v0 = fy + L.BALC_SLAB * PPM

    def panel(run, zf):
        return lambda co: (fx + run(co) * PPM, v0 + (co.z - zf) * (L.RAIL_H - 0.05) / L.RAIL_H
                           * PPM)
    rail, dull = patch("rail"), patch("inner")
    for sx, zf in LOGGIAS:
        z0, z1 = zf + GAP, zf + L.RAIL_H
        x0, x1 = sorted((sx * (L.LOG_X + GAP), sx * (HX - L.POST - GAP)))
        f = panel(lambda co, x0=x0: co.x - x0, zf)
        out.append((SB.box(Builder(), x0, x1, Y_STREET + a, Y_STREET + b, z0, z1,
                           [f, dull, f, dull], rail, dull), "tmp_rail"))
        x0, x1 = sorted((sx * (HX - a), sx * (HX - b)))
        g = panel(lambda co: co.y - Y_STREET - L.POST, zf)
        out.append((SB.box(Builder(), x0, x1, Y_STREET + L.POST + GAP,
                           Y_STREET + L.LOG_D - GAP, z0, z1, [dull, g, dull, g], rail, dull),
                    "tmp_rail"))
    return out


def screens():
    """The oak screens between the terraces, on the niches' boards."""
    ox, oy, _w, _h = L.OAK

    def fn(co):
        return (ox + (co.y - Y_PAR) * PPM, oy + 8.0 + (co.z - L.Z_DECK) * PPM)
    return [(SB.box(Builder(), L.MID + d - SCREEN_T / 2.0, L.MID + d + SCREEN_T / 2.0,
                    Y_PAR + GAP, Y_SET - GAP, L.Z_DECK + GAP, SCREEN_Z, fn, patch("oak"),
                    patch("oak")), "tmp_screen") for d in L.DIVIDERS]


# =================================================================== assembly
def build_lod(level):
    near = level < APART
    parts, loose = [(roof(), "tmp_roof")], []
    pipes = PIPES
    if not near:                                  # stop them clear of the soffit
        pipes = [DP.Pipe((HX, Y_YARD), (-HX, Y_YARD), p.s,
                         lambda out, p=p: p.under(DP.OUT + 2.0 * DP.A) - DP.BURY - GAP)
                 for p in PIPES]
    fitted = DP.solids(pipes, *PIPE_MODES[level], L.PIPE_STRIP, L.ATLAS)
    fitted += [(canopy(x, level), "tmp_canopy") for x in L.DOOR_X]
    fitted += [(housing(x, level), "tmp_housing") for x in HOUSINGS]
    fitted.append((hatch(level), "tmp_hatch"))
    for x in L.STACK_X:
        fitted += stack(x, level)
    if near:
        parts += fitted + [(vent(*v), "tmp_vent") for v in VENTS]
    else:
        loose += fitted
    loose += rails() + screens()
    obj = union(to_object(body(level), "tmp_body"),
                [to_object(B, name) for B, name in parts], snap=asset_build.SNAP)
    obj.name = "{}_LOD{}".format(L.ASSET, level)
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
    for B, _name in loose:
        bmesh.ops.recalc_face_normals(B.bm, faces=B.bm.faces[:])
    RS.append(obj, loose, check=True)
    return obj


# ===================================================================== checks
# The plot this block takes over from an older one: its half plan and its
# street doors, in the exported frame (x, z) relative to the pivot.
OLD_HALF = (20.34, 6.225)
OLD_DOORS = ((-11.19, 5.325), (10.41, 5.325))
DOOR_TOL = 0.30


def limit_problems(doors, half):
    """*doors* and the *half* plan against the old ones; prints the
    differences."""
    bad = []
    for (x, z), (ox, oz) in zip(doors, OLD_DOORS):
        print("LIMIT door x %.4f z %.4f: dx %+.4f dz %+.4f (at most %.2f)"
              % (x, z, x - ox, z - oz, DOOR_TOL))
        if max(abs(x - ox), abs(z - oz)) > DOOR_TOL:
            bad.append("the door at %.2f is off its old place" % x)
    print("LIMIT half plan %.4f x %.4f within %.4f x %.4f" % (tuple(half) + OLD_HALF))
    if half[0] > OLD_HALF[0] or half[1] > OLD_HALF[1]:
        bad.append("the plan leaves the old bounds")
    return bad


def check_layout():
    """The constraints that are invisible in the numbers and plain once
    rendered; a list of what is wrong."""
    p = limit_problems([(x, -Y_STREET) for x in L.DOOR_X], (RX, Y_OUT))
    if TAN >= 1.0 / 8.0:
        p.append("the roof is steeper than 1:8 and needs a safety kit")
    if max(-RY0, RY1) >= Y_OUT:
        p.append("the roof reaches past the canopies and the balconies")
    spans = []
    for name, items in ITEMS.items():
        fr = FR[name]
        rs = [(k, rects(k, s, z)[0]) for k, s, z, _f in items]
        rs += [("loggia", r) for r in loggia_holes(name)]
        for i, (ka, a) in enumerate(rs):
            if a[0] < 0.20 or a[1] > fr.L - 0.20:
                p.append("%s: %s at %.2f crowds a corner" % (name, ka, a[0]))
            if a[2] < L.Z_DECK < a[3]:
                p.append("%s: %s at %.2f crosses the sheet's foot" % (name, ka, a[0]))
            head = lid_z(Y_SET if name == "set" else Y_YARD) - 0.30
            if a[3] > head:
                p.append("%s: %s at %.2f runs into the roof" % (name, ka, a[0]))
            for kb, b in rs[i + 1:]:
                if overlap(a, b, 0.20):
                    p.append("%s: %s and %s overlap at %.2f" % (name, ka, kb, a[0]))
        if name == "yard":
            spans += [(k, r[0], r[1]) for k, r in rs]
    hw = L.STACK_W / 2.0 + 0.05
    for x in L.STACK_X:
        a, b = HX - x - hw, HX - x + hw
        if any(s0 < b + 0.15 and a < s1 + 0.15 for _k, s0, s1 in spans):
            p.append("a window crowds the balconies at %.2f" % x)
        spans.append(("balcony stack", a, b))
    for pipe in PIPES:
        p += DP.problems(pipe, "the downpipe at %.2f" % pipe.s, spans)
    if L.STACK_TOP + 0.18 > roof_z(RY1) - L.EDGE_T - 0.20:
        p.append("the balconies' lid meets the eave")
    if not L.NICHE_H < CANOPY_Z[0] or CANOPY_Z[1] > L.FLOORS[1] + L.SILL["win"] - 0.3:
        p.append("a canopy does not fit between its niche and the window over it")
    for d in L.DIVIDERS:
        if any(abs(d - e) < 0.80 for e in L.STREET[2]):
            p.append("a screen stands in a terrace door at %.2f" % d)
    p += DF.problems(L.FLOOR, "a street door", rects("entrance", 0.0, 0.0)[1], L.NICHE_D)
    return p


def build_all():
    return BUILD.build_all(check_layout, build_lod)


# ====================================================================== facts
def facts():
    """The sidecar's per-asset half, in the build frame. The doors' threshold
    is on the street wall's plane, the mouth of the niche whose slab carries
    it, 1.00 m in front of the leaf. The footprint is the rendered walls'
    outline. A storey's area is that outline less its niches and the loggias
    in it, open or glazed; the top one's ends at its set-back wall, without
    the terrace."""
    piv = BUILD.pivot
    lo, hi = asset_build.plan_box(BUILD.lod(0))
    bad = limit_problems([(x - piv[0], -(Y_STREET - piv[1])) for x in L.DOOR_X],
                         [max(abs(lo[i]), abs(hi[i])) for i in (0, 1)])
    if bad:
        raise ValueError("; ".join(bad))
    whole = 2.0 * HX * L.DEPTH
    street = 2.0 * (HX - L.LOG_X) * L.LOG_D
    yard = 2.0 * (HX - L.GLZ_X + 2.0) * L.LOG_D
    areas = (whole - street - yard - 2.0 * L.NICHE_W * L.NICHE_D, whole - street - yard,
             2.0 * HX * (L.DEPTH - L.SETBACK) - yard)
    return {
        "hero": False,
        "dwellings": 6 * len(L.FLOORS),
        "footprint": [(-HX, Y_STREET), (HX, Y_STREET), (HX, Y_YARD), (-HX, Y_YARD)],
        "storeys": list(zip(L.FLOORS, areas)),
        "doors": [model_facts.wall_door(name, "entrance", (-HX, Y_STREET), (HX, Y_STREET),
                                        x + HX, 0.0, L.LEAF_W, L.LEAF_H, main=name == "stair_a")
                  for name, x in zip(("stair_a", "stair_b"), L.DOOR_X)],
    }


def render_views(out_dir, level=0, res=(1600, 1000)):
    """The working views CLAUDE.md asks for before export, and more at eye
    level; not committed."""
    return SB.render_views(BUILD, out_dir, level, res, figures=((-8.4, -7.2), (-9.4, 7.6)),
                           views=(
        SB.AERIAL, SB.AERIAL_REAR,
        SB.look("eye_front", (7.0, -26.0, 1.7), (-4.0, -5.3, 5.0), 28.0),
        SB.look("eye_rear", (-9.0, 25.0, 1.7), (3.0, 5.0, 5.0), 28.0),
        SB.look("entrance", (-7.6, -13.5, 1.7), (-11.0, -5.3, 2.6), 30.0),
        SB.look("balconies", (-15.0, 17.5, 6.5), (-7.0, 5.0, 5.0), 32.0),
        SB.look("corner", (27.0, -17.0, 9.5), (16.5, -4.6, 5.0), 40.0),
        SB.look("terrace", (-9.0, -10.5, 11.5), (-1.0, -4.4, 6.8), 32.0)))


if __name__ == "__main__":
    BUILD.main(build_all, facts)
