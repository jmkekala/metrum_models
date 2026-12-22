# SPDX-License-Identifier: GPL-3.0-or-later

"""Deterministic rebuild of mokki_round_log, all four LOD tiers.

    python3 facade_atlas.py export                  # the textures, first
    blender --background source.blend --python build.py

A composite Finnish holiday cottage of the 1970s to 1990s: long and low, of
round logs with crossed corners on a cast plinth, under a shallow gable of
black felt with white boards. The street side (-Y) has the front door between
two windows; the lake side (+Y) is the show side, a wide window and a glazed
door on a porch under the roof, its white plank rail open to a deck that runs
on toward the water.

The build frame has its origin at the centre of the wall plan, porch
included; asset_build moves every tier onto LOD0's plan centre, which the
deck and the wall ladder on the west gable shift.

Room and roof space are one closed solid, the porch left open under its flat
ceiling. The roof, the crossed log ends, floors, posts, steps, chimney,
downpipes, roof ladder and walkway join it in one exact union; the rails and
the wall ladder are lean solids that touch nothing. The parts are
scripts/log_cabin.py's; the sizes facade_atlas.py's.
"""

import importlib
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import facade_atlas as L  # noqa: E402
importlib.reload(L)       # an interactive session must not keep a stale layout

import asset_build  # noqa: E402
import downpipes as DP  # noqa: E402
import log_cabin  # noqa: E402
import model_facts  # noqa: E402
import roof_safety as RS  # noqa: E402
import shell_build as SB  # noqa: E402

asset_build.check_toolchain()
S = L.SHEET
BUILD = asset_build.Asset(L.ASSET, HERE, S.variants, S.default, tint=(1.0, 0.84, 0.62))
K = log_cabin.Kit(S)
TAN = L.TAN

# =============================================================== massing
X0, X1 = -5.50, 5.50             # the gables
Y_F, Y_L = -L.HALF, L.HALF       # the street wall; the porch's outer edge
Y_M = Y_L - L.PORCH              # the lake wall, behind the porch
RAKE = 0.60
INTO = 0.10                      # walls run this far up into the roof

# (opening, plan coordinate of its centre along the wall, sill)
FRONT = [("win_wide", -3.20, L.Z_HEAD - 1.20), ("door_street", 1.20, L.Z_FLOOR),
         ("win_square", 3.80, L.Z_HEAD - 1.20)]
LAKE = [("win_lake", -2.00, L.Z_HEAD - 1.40), ("door_lake", 0.40, L.Z_FLOOR),
        ("win_wide", 3.40, L.Z_HEAD - 1.20)]
GABLE = [("win_square", -1.30, L.Z_HEAD - 1.20)]
ITEMS = {"front": FRONT, "east": GABLE, "lake": LAKE, "west": GABLE}
WALLS = {"front": ((X0, Y_F), (X1, Y_F)), "east": ((X1, Y_F), (X1, Y_L)),
         "lake": ((X1, Y_M), (X0, Y_M)), "west": ((X0, Y_L), (X0, Y_F))}
# inner log walls whose ends cross the long walls: street, lake (their centres)
CROSS_F, CROSS_L = -0.90, 1.80

# the porch and the deck before it
SLAB = 0.14                      # the decking on its joists
DECK_X, DECK_Y = (X0, 1.50), Y_L + 2.00
POST = 0.14
POSTS = [X0 + 0.02, -0.49, DECK_X[1], X1 - 0.02 - POST]     # their west faces
STILE = 0.07                     # a rail's own upright, half way
RAIL = dict(heights=[L.Z_FLOOR + z for z in (0.17, 0.43, 0.69)], high=0.115)    # its planks
RAIL_FAR = dict(heights=[L.Z_FLOOR + z for z in (0.17, 0.63)], high=0.175, lean=True)
STEP = 0.36                      # each flight's one tread
STREET_STEP = (0.40, 2.00)
LAKE_STEP = (-1.00, 1.30)

CHIMNEY = (-1.05, -1.05 + L.STACK[0], -L.STACK[1] / 2, L.STACK[1] / 2, 5.80)    # x, x, y, y, top
FLUE_DEPTH = 0.94
PURLINS = (0.0, -2.35, 2.35)


def under(y):
    """The roof's underside at *y*."""
    return L.Z_WALL + (L.HALF - abs(y)) * TAN


# ================================================== roof kit and rainwater
# The wall ladder stands on the west gable by the lake wall's corner and
# passes outside the rake; the roof ladder starts beside it and the walkway
# runs behind the ridge to the chimney.
LADDER_Y = 1.78
RAKE_W = RS.Eave((X0, Y_M), (X0, Y_F), under(LADDER_Y + RS.HALF), RAKE,
                 under(LADDER_Y) + L.ROOF_T, 0.0)
LADDER = RS.WallLadder(RAKE_W, Y_M - LADDER_Y, lean=True)
LADDER_FOOT = 2.70                       # where the roof ladder starts, in y
SLOPE = RS.Eave((X1, Y_L), (X0, Y_L), L.Z_WALL, LADDER_FOOT - Y_L,
                under(LADDER_FOOT) + L.ROOF_T, TAN)
WALK_OUT = CHIMNEY[3] + 0.08 + RS.WALK_W - Y_L
ROOF_X = X0 + 0.02
ROOF_KIT = [RS.RoofLadder(SLOPE, X1 - ROOF_X, SLOPE.roof_z(WALK_OUT)),
            RS.Walkway(SLOPE, X1 - CHIMNEY[1], X1 - ROOF_X + RS.HALF, WALK_OUT)]
# one at each eave: the street's at the west corner, the lake's beside the
# porch's east post, before the rail
PIPES = [DP.eave_pipe((X0, Y_F), (X1, Y_F), 0.50, L.Z_WALL, TAN, L.EAVE),
         DP.eave_pipe((X1, Y_L), (X0, Y_L), 0.30, L.Z_WALL, TAN, L.EAVE)]
# the far tier's stop just short of the soffit and cut nothing
FAR_PIPES = [DP.Pipe(p.p0, p.p0 + p.t * p.length, p.s,
                     lambda out: L.Z_WALL - 0.20 * TAN - DP.BURY - 0.005) for p in PIPES]

# ================================================================= tiers
ITEM_MODES = ("ring", "ring", "ring", "flush")
FAR = 3                          # from here on lean posts, planks and pipes, one-piece decking
PURLIN_SIDES = (8, 6, 0, None)   # round, then squared, then none


# ================================================================== parts
def crossing(level):
    """The crossed log ends at every corner and where an inner wall meets a
    long one. On the last tier the plate logs' over the porch go, and the
    inner wall's in the porch's shade are painted."""
    low, zt, zs = L.Z_BASE, L.Z_WALL + 0.05, L.Z_WALL + 0.03
    w, outer, t = WALLS, ((X1, Y_L), (X0, Y_L)), S.log_t / 2.0
    corners = [(w["front"], 0, low, zt), (w["front"], 1, low, zt), (w["east"], 0, low, zs),
               (w["west"], 1, low, zs), (w["lake"], 0, low, L.Z_WALL),
               (w["lake"], 1, low, L.Z_WALL),
               (((CROSS_F + t, Y_F), (CROSS_F + t, Y_M)), 0, low, zs)]
    more = [(((CROSS_L + t, Y_F), (CROSS_L + t, Y_M)), 1, low, L.Z_CEIL + 0.03),
            (outer, 0, L.Z_CEIL, zt), (outer, 1, L.Z_CEIL, zt),
            (w["east"], 1, L.Z_CEIL, zs), (w["west"], 0, L.Z_CEIL, zs)]
    ends = corners + (more if level < FAR else [])
    if level >= len(K.ROUND_STEPS):
        return [K.cross(*wall, at, z0, z1) for wall, at, z0, z1 in ends]
    return [K.round_cross(*wall, at, z0, z1, steps=K.ROUND_STEPS[level])
            for wall, at, z0, z1 in ends]


def porch(level):
    """The porch's floor, the deck, and the flight to the lake."""
    z, far = L.Z_FLOOR, level >= FAR
    out = K.deck_slab(X0, X1, Y_M, Y_L, z - SLAB, z, -1.0, coarse=far)
    out += K.deck_slab(*DECK_X, Y_L, DECK_Y, z - SLAB, z, back=-0.30, coarse=far)
    edge = K.uv_band(S.DECK_Y0 + 8.4, "x", "z", 0.05)
    out.append(K.box(LAKE_STEP + (DECK_Y - 0.05, DECK_Y + STEP), 0.0, z / 2, edge,
                     K.uv_band(S.DECK_Y0, "x", "y", DECK_Y)))
    return out


def posts(level):
    """The porch's posts; the far ones stop just short of floor and ceiling,
    so they cut neither."""
    d = -0.004 if level >= FAR else 0.05
    return [K.plank((x, Y_L - 0.02 - POST, L.Z_FLOOR - d), (x + POST, Y_L - 0.02, L.Z_CEIL + d), 2)
            for x in POSTS]


def rails(level):
    """The open plank rail round the porch where no deck lies before it."""
    m, w = Y_L - 0.02 - POST / 2.0, POST
    xa, xb = POSTS[2] + w, POSTS[3]
    mid = (xa + xb - STILE) / 2.0
    out, kind = [], RAIL_FAR if level >= FAR else RAIL
    for x in (X0 + 0.02 + w / 2.0, X1 - 0.02 - w / 2.0):
        out += K.rail((x, Y_M), (x, Y_L - 0.02 - w), **kind)
    if level > 1:                        # one run, the stile behind it gone
        return out + K.rail((xa, m), (xb, m), **kind)
    out += K.rail((xa, m), (mid, m), **RAIL) + K.rail((mid + STILE, m), (xb, m), **RAIL)
    out.append((K.plank((mid, m - STILE / 2.0, L.Z_FLOOR + 0.004),
                        (mid + STILE, m + STILE / 2.0, L.Z_FLOOR + 0.805), 2), "tmp_stile"))
    return out


def street_step():
    """One broad concrete step before the front door."""
    x, y, w, h = S.regions["slab"]
    x0, x1 = STREET_STEP
    ya, yb = Y_F - STEP, Y_F + 0.05

    def top(co):
        return (x + (co.x - x0) / (x1 - x0) * w, y + (co.y - ya) * 64.0)

    def side(co):
        return (x + (co.x - x0 + co.y - ya) / (x1 - x0 + STEP) * w, y + co.z * 64.0)
    return K.box((x0, x1, ya, yb), 0.0, L.Z_FLOOR / 2, side, top)


def build_lod(level):
    paint = RS.Paint(S.size, strip=S.PIPE_STRIP)
    x0, x1, y0, y1, zt = CHIMNEY
    solids = [K.gable_roof("x", X0 - RAKE, X1 + RAKE, X0, X1, L.HALF, L.EAVE, L.Z_WALL, TAN),
              street_step(), K.stack(x0, x1, y0, y1, under(y1) - 0.05, zt, 0.14, FLUE_DEPTH)]
    solids += crossing(level) + porch(level)
    if PURLIN_SIDES[level] is not None:
        solids += K.purlins("x", ((X0, -1.0), (X1, 1.0)), L.HALF, L.Z_WALL, TAN, PURLINS, out=0.42,
                            sides=PURLIN_SIDES[level])
    solids += [b for b, _n in RS.solids(ROOF_KIT, level, paint)]
    loose = RS.solids([LADDER], level, paint, extents=True) + rails(level)
    pipes = DP.solids(PIPES if level < FAR else FAR_PIPES, *DP.MODES[level], S.PIPE_STRIP, S.size)
    items = ITEMS
    if level < FAR:
        solids += posts(level) + [b for b, _n in pipes]
    else:
        loose += [(B, "tmp_post") for B in posts(level)] + pipes
        items = dict(ITEMS, lake=LAKE + [("ends", CROSS_L, L.Z_CEIL - L.COURSE)])
    if RS.MODES[level][0] is None:
        # the ladder's bare rails keep the walkway's plank company
        loose += [(M, "tmp_plank") for M in ROOF_KIT[1].solid(paint, None, False)]
    body = K.eave_porch_body(X0, X1, Y_F, Y_M, Y_L, L.Z_CEIL, L.Z_WALL + INTO, under(0.0) + INTO,
                             items, ITEM_MODES[level])
    return K.tier(body, solids, loose, level)


# ================================================================ checks
def check_layout():
    p = []
    for name, (p0, p1) in WALLS.items():
        fr = SB.InwardFrame(p0, p1)
        a, b = (0.0, fr.L) if name in ("front", "lake") else sorted((fr.s_at(Y_F), fr.s_at(Y_M)))
        rects = [(n, K.rects(n, fr.s_at(at), z)[0]) for n, at, z in ITEMS[name]]
        spans = [(n, r[0], r[1]) for n, r in rects]
        for n, r in rects:
            if r[0] < a + 0.35 or r[1] > b - 0.35:
                p.append("%s: %s runs into a corner" % (name, n))
            if r[3] > L.Z_CEIL - 0.005:
                p.append("%s: %s meets the plate log" % (name, n))
        for i in range(len(rects)):
            for j in range(i + 1, len(rects)):
                if SB.overlap(rects[i][1], rects[j][1], 0.30):
                    p.append("%s: %s and %s crowd each other" % (name, rects[i][0], rects[j][0]))
        if name == "west":
            p += RS.problems(LADDER, "the wall ladder", [(n, Y_M - (Y_L - s0), Y_M - (Y_L - s1))
                                                         for n, s0, s1 in spans])
        if name == "front":
            p += DP.problems(PIPES[0], "the street pipe", spans)
        for at in {"front": (CROSS_F,), "lake": (CROSS_L,)}.get(name, ()):
            s = fr.s_at(at)
            if any(s0 - 0.25 < s < s1 + 0.25 for _n, s0, s1 in spans):
                p.append("%s: the crossed inner wall crowds an opening" % name)
    for n, art in L.OPENINGS.items():
        if art["kind"] == "door" and not 2.0 <= art["size"][1] <= 2.4:
            p.append("%s's leaf is outside 2.0-2.4 m" % n)
    x = LAKE[1][1]
    if not (LAKE_STEP[0] < x - 0.45 and x + 0.45 < LAKE_STEP[1]):
        p.append("the flight to the lake misses the door")
    if any(x - 0.55 < q + POST and q < x + 0.55 for q in POSTS):
        p.append("a post stands before the lake door")
    px = X1 - PIPES[1].s
    if px + DP.A > POSTS[3] - 0.01 or CHIMNEY[4] - FLUE_DEPTH < under(0.0) + L.ROOF_T + 0.01:
        p.append("the lake pipe meets the post, or the flue's floor is down in the roof")
    if STEP > L.EAVE:
        p.append("the street step reaches past the eave")
    return p


def build_all():
    return BUILD.build_all(check_layout, build_lod)


# ================================================================= facts
def facts():
    """The sidecar's per-asset half, in the build frame. The footprint is the
    log room; the open porch lies outside it, as the lake door's wall does
    face it."""
    w, h = L.OPENINGS["door_street"]["size"][:2]
    f, q = WALLS["front"], WALLS["lake"]
    return {
        "hero": False,
        "dwellings": 1,
        "footprint": [(X0, Y_F), (X1, Y_F), (X1, Y_M), (X0, Y_M)],
        "storeys": [(L.Z_FLOOR, (X1 - X0) * (Y_M - Y_F))],
        "doors": [
            model_facts.wall_door("front", "entrance", f[0], f[1], FRONT[1][1] - X0, L.Z_FLOOR,
                                  w, h, main=True),
            model_facts.wall_door("porch", "service", q[0], q[1], X1 - LAKE[1][1], L.Z_FLOOR,
                                  w, h),
        ],
    }


# ============================================================== previews
def render_views(out_dir, level=0, res=(1400, 1000)):
    """Working views only, into review/: six standard ones, the rear aerial,
    and street, lake, porch and corner from eye level."""
    return SB.render_views(BUILD, out_dir, level, res, views=(
        SB.AERIAL, SB.AERIAL_REAR, SB.look("street", (7.0, -15.0, 1.7), (0.0, 0.0, 2.0), 32.0),
        SB.look("lake", (-7.5, 16.5, 1.7), (0.0, 1.0, 2.0), 32.0),
        SB.look("lake_e", (11.0, 13.0, 1.7), (0.3, 1.0, 1.9), 32.0),
        SB.look("porch", (4.6, 11.0, 1.7), (0.8, 2.4, 1.4), 32.0),
        SB.look("corner", (9.0, -8.6, 1.7), (4.8, -3.8, 1.6), 35.0)),
        figures=((2.5, -5.6), (-3.0, 5.6)))


if __name__ == "__main__":
    BUILD.main(build_all, facts)
