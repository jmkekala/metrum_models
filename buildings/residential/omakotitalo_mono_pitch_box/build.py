# SPDX-License-Identifier: GPL-3.0-or-later

"""Deterministic rebuild of omakotitalo_mono_pitch_box, all four LOD tiers.

    python3 facade_atlas.py export                  # the textures, first
    blender --background source.blend --python build.py

A composite Finnish detached house of 2020: one plain two-storey box in
upright boards under a single-pitch sheet roof that rises 1:6 toward the
street. The street front has a timber-lined entrance recess and large
undivided windows; behind, a sliding door opens on a deck, half of it under a
flat canopy on two posts, and a steel flue stands by the rear eave.

The build frame is the exported one (Blender x, y = glTF x, -z): the front
faces -Y and the origin is the pivot, the centre of the plan bounds, which
the roof's sides set in x (+-5.40), the front eave and the deck's step in y
(+-5.85).

The walls, roof, canopy, steps, deck, flue and roof ladder are closed solids
joined by one exact union; the wall ladder, the snow guard and the heat pump
stand clear of everything and are appended as closed solids of their own.
Numbers shared with the atlas come from facade_atlas.py.
"""

import functools
import importlib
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
import downpipes as DP  # noqa: E402
import model_facts  # noqa: E402
import roof_safety as RS  # noqa: E402
import shell_build as SB  # noqa: E402
from asset_build import to_object, union  # noqa: E402
from shell_build import InwardFrame, fill_region, overlap, rect_poly  # noqa: E402

asset_build.check_toolchain()
TINT = (1.0, 0.88, 0.72)
BUILD = asset_build.Asset(L.ASSET, HERE, L.VARIANTS, L.DEFAULT_VARIANT, tint=TINT)
Builder = functools.partial(SB.Builder, L.ATLAS)
PPM, EPS = L.PPM, 1e-6
Z_FLOOR, Z_UPPER, Z_JOINT, TAN = L.Z_FLOOR, L.Z_UPPER, L.Z_JOINT, L.TAN

# =============================================================== massing
X0, X1, Y_F, Y_R = -5.20, 5.20, -5.50, 3.10      # the walls
EAVE, VERGE = 0.35, 0.20         # the roof past them: street and rear, sides
INTO = 0.10                      # walls run this far up into the slab
YE_F, YE_R = Y_F - EAVE, Y_R + EAVE
DEPTH = 0.16                     # window reveals

# the entrance: a recess in the front wall, one 0.15 m step before it
RECESS = (1.40, 3.80)
RECESS_D = 1.30
RECESS_Z = Z_FLOOR + L.RECESS_H
DOOR_X = 2.60
DOOR_DEPTH = 0.08
STEP = (1.20, 4.00, YE_F, Y_F + 0.05)

# behind: the deck, its step along the garden side, and the canopy over half
DECK_X = (-4.70, 1.70)
DECK_STEP = 2.40                 # out from the wall to the deck's edge
CANOPY = (-4.70, -1.50, Y_R - 0.05, Y_R + 2.40)
CANOPY_Z = (2.78, 3.00)
POST, POST_IN = 0.12, 0.10       # section; in from the canopy's edges

FLUE = (3.62, 1.55, 0.15, 7.95)  # x, y, radius, top
FLUE_WALL, FLUE_DEPTH = 0.035, 1.05
VENTS = ((-2.30, -0.60, 0.26, 0.48), (0.70, -2.60, 0.18, 0.36))  # x, y, side, height
PUMP_X, PUMP_Z = 2.90, 0.42      # the heat pump's centre and foot
PUMP_Y = (Y_R + 0.06, Y_R + 0.38)


def under(y):
    """The roof's underside at *y*."""
    return L.Z_REAR + (Y_R - y) * TAN


def sheet(y):
    return under(y) + L.ROOF_T


# ============================================================ elevations
# (kind, plan coordinate of its centre along the wall, z of its foot, flip);
# every head is 2.30 m over its floor, but for the upper street windows', which
# go up 0.20 m further into the taller front rooms
def on(kind, z):
    return z + L.RECESS_H - L.UNITS[kind][1]


def wall(p0, p1, *items):
    return dict(p0=p0, p1=p1, items=list(items))


WALLS = {
    "front": wall((X0, Y_F), (X1, Y_F), ("win_a", -2.60, on("win_a", Z_FLOOR), False),
                  ("win_up", -2.60, Z_UPPER + 0.70, False),
                  ("win_up", DOOR_X, Z_UPPER + 0.70, True)),
    "east": wall((X1, Y_F), (X1, Y_R), ("win_side", 0.60, on("win_side", Z_FLOOR), False),
                 ("win_side_up", -2.90, on("win_side_up", Z_UPPER), False)),
    "rear": wall((X1, Y_R), (X0, Y_R), ("door_slide", -3.10, Z_FLOOR, False),
                 ("win_b", 0.10, on("win_b", Z_FLOOR), False),
                 ("win_side_up", -3.10, on("win_side_up", Z_UPPER), True),
                 ("win_side_up", 0.10, on("win_side_up", Z_UPPER), False),
                 ("win_small", PUMP_X, on("win_small", Z_FLOOR), False),
                 ("win_small", PUMP_X, on("win_small", Z_UPPER), True)),
    "west": wall((X0, Y_R), (X0, Y_F), ("win_side", -2.90, on("win_side", Z_FLOOR), True),
                 ("win_side_up", -2.90, on("win_side_up", Z_UPPER), True)),
}
TALL = ("win_a", "win_b", "win_side", "door_slide")      # timber-lined reveals

# ========================================================= pipes and kit
REAR_P = ((X1, Y_R), (X0, Y_R))
PIPES = [DP.eave_pipe(*REAR_P, s, L.Z_REAR, TAN, EAVE) for s in (0.25, X1 - X0 - 0.25)]
LADDER_X = 4.28
REAR_EAVE = RS.Eave(*REAR_P, L.Z_REAR, EAVE, sheet(YE_R), TAN)
LADDER = RS.WallLadder(REAR_EAVE, X1 - LADDER_X, lean=True)
ROOF_LADDER = RS.RoofLadder(REAR_EAVE, X1 - LADDER_X, sheet(FLUE[1]))
GUARD_Y = 2.92                   # the snow guard, about 0.55 m up the slope
GUARD_X = ((X0 - VERGE + 0.12, LADDER_X - RS.HALF - 0.08),
           (LADDER_X + RS.HALF + 0.08, X1 + VERGE - 0.12))

# ============================================================== tiers
# from here the front door lies flat in its recess, and on the rear wall these
# windows lose their reveals
FLUSH_FROM, FLUSH_REAR = 3, ("win_side_up", "win_small")
COLLAR_TO = 1                    # the flue's collar
FLUE_SIDES = (10, 8, 6, 4)
# the snow guard's brackets; the last tier has one tube, on the ladder's long
# side alone
GUARD_EVERY = (1, 2, None, None)


# ================================================================== UVs
def patch(name):
    return SB.uv_patch(L.PATCHES[name])


def uv_low(fr):
    return lambda co: ((fr.s_of(co) + 16.0) * PPM, L.WALL_Y0 + co.z * PPM)


def uv_up(fr):
    return lambda co: ((fr.s_of(co) + 16.0) * PPM, L.UP_Y0 + (co.z - Z_JOINT) * L.UP_PPM)


def uv_lining(fr):
    """The recess's timber: upright boards on its walls, U running round the
    corner; its depth across the boards along the ceiling."""
    return lambda co: ((fr.s_of(co) - fr.out_of(co) + 16.0) * PPM,
                       L.TIM_Y0 + (co.z - Z_FLOOR) * L.TIM_PPM)


def uv_ceiling(fr):
    return lambda co: ((fr.s_of(co) + 16.0) * PPM, L.TIM_Y0 - fr.out_of(co) * L.TIM_PPM)


def uv_unit(fr, kind, s0, z0, flip=False):
    return SB.uv_region(fr, L.ITEM_ORIGIN[kind] + L.item_size_px(kind), s0, z0, PPM, flip)


def uv_edge(z_of, t, along_y):
    """A roof edge on the verge band, V over its thickness *t* whatever the
    slope; *z_of* is its foot at each corner."""
    return lambda co: (((co.y if along_y else co.x) + 16.0) * PPM,
                       L.VERGE_Y0 + (co.z - z_of(co.y)) / t * L.VERGE_H)


# ================================================================ walls
def spot(fr, item):
    """An opening's rect (s0, s1, z0, z1) on its wall's frame."""
    kind, a, z, _flip = item
    w, h = L.UNITS[kind]
    s = fr.s_at(a)
    return (s - w / 2.0, s + w / 2.0, z, z + h)


def build_window(B, fr, item, flush):
    r = spot(fr, item)
    outline = rect_poly(r)
    fn = uv_unit(fr, item[0], r[0], r[2], item[3])
    if flush:
        B.face([fr.P(s, z) for s, z in outline], fn)
        return outline
    side = patch("slat" if item[0] in TALL else "reveal")
    foot = patch("tread" if item[0].startswith("door") else "sill")
    SB.recess(B, fr, outline, 0.0, DEPTH, fn, [foot, side, side, side])
    return outline


def build_recess(B, fr, flush):
    """The entrance: concrete floor, timber walls and ceiling, the door unit
    set a little deeper in its back wall. Kept on every tier."""
    s0, s1, z0, z1 = fr.s_at(RECESS[0]), fr.s_at(RECESS[1]), Z_FLOOR, RECESS_Z
    w, h = L.UNITS["door_front"]
    d0 = fr.s_at(DOOR_X) + L.DOOR_AXIS - w       # flipped: its side light on the left
    d1, zd, D = d0 + w, z0 + h, RECESS_D
    lining, tread = uv_lining(fr), patch("tread")
    B.face([fr.P(s0, z0), fr.P(s1, z0), fr.P(s1, z0, D), fr.P(d1, z0, D), fr.P(d0, z0, D),
            fr.P(s0, z0, D)], tread)
    B.face([fr.P(s1, z0), fr.P(s1, z1), fr.P(s1, z1, D), fr.P(s1, z0, D)], lining)
    B.face([fr.P(s1, z1), fr.P(s0, z1), fr.P(s0, z1, D), fr.P(s1, z1, D)], uv_ceiling(fr))
    B.face([fr.P(s0, z1), fr.P(s0, z0), fr.P(s0, z0, D), fr.P(s0, z1, D)], lining)
    fill_region(B, fr, [(s0, z0), (d0, z0), (d0, zd), (d1, zd), (d1, z0), (s1, z0), (s1, z1),
                        (s0, z1)], [], lining, out=D)
    door = rect_poly((d0, d1, z0, zd))
    fn = uv_unit(fr, "door_front", d0, z0, True)
    if flush:
        B.face([fr.P(s, z, D) for s, z in door], fn)
    else:
        side = patch("slat")
        SB.recess(B, fr, door, D, D + DOOR_DEPTH, fn, [tread, side, side, side])
    return rect_poly((s0, s1, z0, z1))


def house(level):
    """The wall ring from the ground into the roof, split at the storey
    joint, with its floor and its sloping lid."""
    B = Builder()
    flush = level >= FLUSH_FROM
    for name, w in WALLS.items():
        fr = InwardFrame(w["p0"], w["p1"])
        holes = {False: [], True: []}
        for item in w["items"]:
            flat = flush and name == "rear" and item[0] in FLUSH_REAR
            holes[item[2] > Z_JOINT].append(build_window(B, fr, item, flat))
        if name == "front":
            holes[False].append(build_recess(B, fr, flush))
        fill_region(B, fr, rect_poly((0.0, fr.L, 0.0, Z_JOINT)), holes[False], uv_low(fr))
        za, zb = under(w["p0"][1]) + INTO, under(w["p1"][1]) + INTO
        fill_region(B, fr, [(0.0, Z_JOINT), (fr.L, Z_JOINT), (fr.L, zb), (0.0, za)],
                    holes[True], uv_up(fr))
    SB.close_solid(B, patch("blank"))
    return B


# ================================================================= roof
def roof():
    """The one slope as a closed slab, its underside split at the walls so
    the soffits have UVs of their own."""
    B = Builder()
    t = L.ROOF_T
    xs, ys = (X0 - VERGE, X0, X1, X1 + VERGE), (YE_F, Y_F, Y_R, YE_R)
    a, b = xs[0], xs[-1]

    def slope(co):
        return ((co.x + 16.0) * PPM, L.ROOF_Y0 + (YE_R - co.y) * L.SLOPE_F * L.ROOF_PPM)
    B.face([(a, YE_F, sheet(YE_F)), (b, YE_F, sheet(YE_F)), (b, YE_R, sheet(YE_R)),
            (a, YE_R, sheet(YE_R))], slope)

    def gutter(co):
        return ((co.x + 16.0) * PPM, L.FASC_Y0 + (co.z - under(YE_R)) * PPM)
    B.face([(x, YE_R, under(YE_R)) for x in reversed(xs)]
           + [(a, YE_R, sheet(YE_R)), (b, YE_R, sheet(YE_R))], gutter)
    B.face([(x, YE_F, under(YE_F)) for x in xs]
           + [(b, YE_F, sheet(YE_F)), (a, YE_F, sheet(YE_F))], uv_edge(under, t, False))
    side = uv_edge(under, t, True)
    B.face([(b, y, under(y)) for y in ys] + [(b, YE_R, sheet(YE_R)), (b, YE_F, sheet(YE_F))],
           side)
    B.face([(a, y, under(y)) for y in reversed(ys)]
           + [(a, YE_F, sheet(YE_F)), (a, YE_R, sheet(YE_R))], side)

    def soffit(along_x, wall_at, out):
        def fn(co):
            along, d = (co.x, co.y) if along_x else (co.y, co.x)
            return ((along + 16.0) * PPM, L.SOF_Y0 + (d - wall_at) / out * L.SOF_H)
        return fn
    fns = {0: soffit(False, X0, -VERGE), 2: soffit(False, X1, VERGE)}
    rows = {0: soffit(True, Y_F, -EAVE), 2: soffit(True, Y_R, EAVE)}
    for i in range(3):
        for k in range(3):
            fn = rows.get(k) or fns.get(i) or patch("blank")
            B.face([(xs[i], ys[k + 1], under(ys[k + 1])), (xs[i + 1], ys[k + 1], under(ys[k + 1])),
                    (xs[i + 1], ys[k], under(ys[k])), (xs[i], ys[k], under(ys[k]))], fn)
    return B


def canopy():
    x0, x1, y0, y1 = CANOPY
    z0, z1 = CANOPY_Z

    def top(co):
        return ((co.x + 16.0) * PPM, L.ROOF_Y0 + 4.0 + (y1 - co.y) * L.ROOF_PPM)

    def below(co):
        return ((co.x + 16.0) * PPM, L.UP_Y0 + 6.0 + (co.y - y0) * L.UP_PPM)
    foot = functools.partial(uv_edge, lambda _y: z0, z1 - z0)
    return SB.box(Builder(), x0, x1, y0, y1, z0, z1,
                  [foot(False), foot(True), foot(False), foot(True)], top, below)


def posts():
    y1 = CANOPY[3] - POST_IN
    return [box((x, x + POST, y1 - POST, y1), Z_FLOOR - 0.05, CANOPY_Z[0] + 0.05, "frame", "frame")
            for x in (CANOPY[0] + POST_IN, CANOPY[1] - POST_IN - POST)]


def flue(level):
    """The round steel flue, open at the top round a sooted bore."""
    x, y, r, zt = FLUE
    n = FLUE_SIDES[level]
    zb, zf = sheet(y) - 0.15, zt - FLUE_DEPTH
    ring, bore = SB.circle(x, y, r, n), SB.circle(x, y, r - FLUE_WALL, n)
    B = Builder()
    for (a, b), (c, d) in zip(SB.edges(ring), SB.edges(bore)):
        B.face([a + (zb,), b + (zb,), b + (zt,), a + (zt,)], patch("steel"))
        B.face([a + (zt,), b + (zt,), d + (zt,), c + (zt,)], patch("steel"))
        B.face([d + (zf,), c + (zf,), c + (zt,), d + (zt,)], patch("soot"))
    B.face([p + (zf,) for p in bore], patch("soot"))
    B.face([p + (zb,) for p in reversed(ring)], patch("blank"))
    return B


# ================================================= steps, deck, small parts
def box(r, z0, z1, side, top, bottom="blank"):
    return SB.box(Builder(), *r, z0, z1, patch(side), patch(top), patch(bottom))


def front_step():
    x0, x1, ya, yb = STEP
    plan = [(x0, ya), (x1, ya), (x1, yb), (x0, yb)]
    sides = [uv_low(InwardFrame(p, q)) for p, q in SB.edges(plan)]
    return SB.prism(Builder(), plan, 0.0, Z_FLOOR / 2.0, sides, patch("tread"), patch("blank"))


def deck():
    """The deck and the step along its garden side, one profile along x."""
    B = Builder()
    x0, x1 = DECK_X
    ya, yb, yc = Y_R - 0.05, Y_R + DECK_STEP, Y_R + L.DECK_D
    z1, z2 = Z_FLOOR, Z_FLOOR / 2.0
    prof = [(ya, 0.0), (ya, z1), (yb, z1), (yb, z2), (yc, z2), (yc, 0.0)]

    def planks(co):
        return ((co.x + 16.0) * PPM, L.DECK_Y0 + max(0.0, co.y - Y_R) * L.DECK_PPM)
    for (p, zp), (q, zq) in SB.edges(prof):
        fn = planks if zp == zq and zp > 0.0 else patch("deck")
        B.face([(x0, p, zp), (x1, p, zp), (x1, q, zq), (x0, q, zq)], fn)
    B.face([(x0, y, z) for y, z in prof], patch("deck"))
    B.face([(x1, y, z) for y, z in reversed(prof)], patch("deck"))
    return B


def vents():
    return [box((x - w / 2, x + w / 2, y - w / 2, y + w / 2), sheet(y) - 0.12, sheet(y) + h,
                "vent", "cap") for x, y, w, h in VENTS]


def heat_pump():
    """The outdoor unit, hung clear of the rear wall."""
    w, h = L.HEAT_PUMP
    fr = SB.Frame((PUMP_X + w / 2, PUMP_Y[1]), (PUMP_X - w / 2, PUMP_Y[1]))
    front = SB.uv_region(fr, L.PUMP, 0.0, PUMP_Z, PPM)
    p = patch("pump")
    return SB.box(Builder(), PUMP_X - w / 2, PUMP_X + w / 2, *PUMP_Y, PUMP_Z, PUMP_Z + h,
                  [p, p, front, p], p, p)


def snow_guard(level):
    """Two tubes along the rear eave on upright brackets, each a three-sided
    bar clear of the sheet and of one another."""
    every = GUARD_EVERY[level]
    last = level > 2
    M = RS.Mesh(RS.Paint(L.ATLAS, strip=L.PIPE_STRIP))
    e = REAR_EAVE

    def across(t, u, v):             # along the eave, up the slope, off the sheet
        p = e.up * u + e.off * v
        return (t, GUARD_Y + p.y, sheet(GUARD_Y) + p.z)
    for a, b in GUARD_X[:1] if last else GUARD_X:
        for v in (0.110,) if last else (0.055, 0.145):
            RS.bar(M, across, a, b, 0.035, 0.0, v, v + 0.035, "prism", (1, 0, 0))
        if every is None:
            continue
        n = max(1, int(round((b - a - 0.2) / 1.0)))
        for k in range(0, n + 1, every):
            x = a + 0.1 + (b - a - 0.2) * k / n
            RS.bar(M, lambda t, u, v, x=x: across(x + u, v, t), 0.004, 0.19, -0.015, 0.015,
                   0.04, 0.10, "prism", tuple(e.off))
    return [(M, "tmp_guard")]


# ============================================================== assembly
def build_lod(level):
    base = to_object(house(level), "tmp_body")
    solids = [(roof(), "tmp_roof"), (canopy(), "tmp_canopy"), (flue(level), "tmp_flue"),
              (front_step(), "tmp_step"), (deck(), "tmp_deck")]
    solids += [(b, "tmp_post%d" % i) for i, b in enumerate(posts())]
    solids += [(b, "tmp_vent%d" % i) for i, b in enumerate(vents())]
    if level <= COLLAR_TO:
        x, y = FLUE[:2]
        solids.append((box((x - 0.25, x + 0.25, y - 0.25, y + 0.25), sheet(y) - 0.15,
                           sheet(y) + 0.14, "cap", "cap"), "tmp_collar"))
    solids += DP.solids(PIPES, *DP.MODES[level], L.PIPE_STRIP, L.ATLAS)
    kit = RS.Paint(L.ATLAS, strip=L.PIPE_STRIP)
    solids += RS.solids([ROOF_LADDER], level, kit)
    obj = union(base, [to_object(B, n) for B, n in solids], snap=asset_build.SNAP)
    obj.name = "{}_LOD{}".format(L.ASSET, level)
    obj.data.name = obj.name + "_mesh"
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=1e-4)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    bmesh.ops.dissolve_limit(bm, angle_limit=0.001, verts=bm.verts[:], edges=bm.edges[:],
                             delimit={'UV', 'MATERIAL'})
    bm.to_mesh(obj.data)
    bm.free()
    loose = [(heat_pump(), "tmp_pump")] + snow_guard(level)
    for B, _n in loose:
        bmesh.ops.recalc_face_normals(B.bm, faces=B.bm.faces[:])
    # the last tier keeps the ladder's bare rails, seen over the eave
    RS.append(obj, loose + RS.solids([LADDER], level, kit, extents=True), check=True)
    return obj


# ================================================================ checks
def check_layout():
    p = []
    if (under(Y_F) + INTO - Z_JOINT) * L.UP_PPM > L.UP_H:
        p.append("the front wall outgrows the upper band")
    if abs(YE_R - YE_F - L.ROOF_RUN) > EPS:
        p.append("the roof is not the atlas's %.2f m deep" % L.ROOF_RUN)
    if max(L.RECESS_H, RECESS_D) * L.TIM_PPM > L.TIM_H:
        p.append("the recess outgrows the timber band")
    if (CANOPY[3] - CANOPY[2]) * L.UP_PPM > L.UP_H:
        p.append("the canopy's underside outgrows the upper band")
    for name, w in WALLS.items():
        fr = InwardFrame(w["p0"], w["p1"])
        rects = [(i[0], spot(fr, i)) for i in w["items"]]
        if name == "front":
            rects.append(("recess", (fr.s_at(RECESS[0]), fr.s_at(RECESS[1]), Z_FLOOR, RECESS_Z)))
        for k, r in rects:
            top = min(under(fr.P(s, 0.0)[1]) for s in r[:2])
            if r[0] < 0.30 or r[1] > fr.L - 0.30:
                p.append("%s: %s runs into a corner" % (name, k))
            if r[3] > top - 0.15 or r[2] < Z_JOINT < r[3] or r[2] < Z_FLOOR - EPS:
                p.append("%s: %s leaves its storey's boards" % (name, k))
        for i in range(len(rects)):
            for j in range(i + 1, len(rects)):
                if overlap(rects[i][1], rects[j][1], 0.25):
                    p.append("%s: %s and %s crowd each other" % (name, rects[i][0], rects[j][0]))
    d0 = DOOR_X + L.DOOR_AXIS - L.UNITS["door_front"][0]
    if d0 < RECESS[0] + 0.1 or d0 + L.UNITS["door_front"][0] > RECESS[1] - 0.1:
        p.append("the front door does not fit its recess")
    rear = InwardFrame(*REAR_P)
    spans = [(i[0],) + spot(rear, i)[:2] for i in WALLS["rear"]["items"]]
    spans.append(("canopy", X1 - CANOPY[1], X1 - CANOPY[0], 0.1))
    spans.append(("heat pump", X1 - PUMP_X - 0.4, X1 - PUMP_X + 0.4))
    for i, q in enumerate(PIPES):
        p += DP.problems(q, "downpipe %d" % i, spans)
    p += RS.problems(LADDER, "the wall ladder", spans + [
        ("pipe", q.s - DP.A, q.s + DP.A) for q in PIPES])
    if FLUE[3] - FLUE_DEPTH < sheet(FLUE[1] - 0.3) + 0.01:
        p.append("the flue's floor is down in the roof")
    if FLUE[0] + 0.25 > LADDER_X - RS.HALF - 0.05 or FLUE[0] + FLUE[2] < LADDER_X - 0.8:
        p.append("the flue is not beside the roof ladder, within reach")
    if not all(2.0 <= h <= 2.4 for _w, h in L.LEAF.values()):
        p.append("a door leaf is outside 2.0-2.4 m")
    return p


def build_all():
    return BUILD.build_all(check_layout, build_lod)


# ================================================================= facts
def facts():
    """The sidecar's per-asset half, in the build frame. The footprint steps
    in at the entrance recess, whose back wall holds the front door."""
    yd = Y_F + RECESS_D
    ra, rb = RECESS
    block = (X1 - X0) * (Y_R - Y_F)
    r = WALLS["rear"]
    slide = next(i for i in r["items"] if i[0] == "door_slide")
    s = X1 - slide[1] - L.UNITS["door_slide"][0] / 2.0 + L.SLIDE_AXIS
    return {
        "hero": False,
        "dwellings": 1,
        "footprint": [(X0, Y_F), (ra, Y_F), (ra, yd), (rb, yd), (rb, Y_F), (X1, Y_F),
                      (X1, Y_R), (X0, Y_R)],
        "storeys": [(Z_FLOOR, block - (rb - ra) * RECESS_D), (Z_UPPER, block)],
        "doors": [
            model_facts.wall_door("front", "entrance", (ra, yd), (rb, yd), DOOR_X - ra, Z_FLOOR,
                                  *L.LEAF["door_front"], main=True),
            model_facts.wall_door("back", "service", r["p0"], r["p1"], s, Z_FLOOR,
                                  *L.LEAF["door_slide"]),
        ],
    }


# ============================================================== previews
def render_views(out_dir, level=0, res=(1400, 1000)):
    """Working views only, into review/: six standard ones, the rear aerial,
    and five from eye level."""
    return SB.render_views(BUILD, out_dir, level, res, views=(
        SB.AERIAL, SB.AERIAL_REAR, SB.look("street", (8.5, -21.0, 1.7), (0.0, 0.0, 3.4), 32.0),
        SB.look("street_w", (-13.0, -17.0, 1.7), (-0.5, 0.0, 3.4), 32.0),
        SB.look("yard", (-8.0, 15.5, 1.7), (0.0, 0.0, 3.2), 32.0),
        SB.look("yard_e", (11.0, 13.0, 1.7), (0.5, 0.5, 3.2), 32.0),
        SB.look("entry", (4.6, -11.0, 1.7), (2.2, -5.0, 1.8), 40.0)),
        figures=((0.9, -6.6), (-1.0, 6.6)))


if __name__ == "__main__":
    BUILD.main(build_all, facts)
