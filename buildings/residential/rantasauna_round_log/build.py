# SPDX-License-Identifier: GPL-3.0-or-later

"""Deterministic rebuild of rantasauna_round_log, all four LOD tiers.

    python3 facade_atlas.py export                  # the textures, first
    blender --background source.blend --python build.py

A composite Finnish lakeside sauna of the 1970s to 1990s, the companion of
mokki_round_log: round logs with crossed corners on a low plinth, a shallow
gable of black felt toward the water, and under it a full-width porch on
white posts, with two doors and a window behind it and a white plank rail
round its east half. The street gable (-Y) is blank; the porch (+Y) is the
show side.

The build frame has its origin at the centre of the wall plan, porch
included; asset_build moves every tier onto LOD0's plan centre, which the
wall ladder on the west eave shifts.

Room and roof space are one closed solid, the porch left open under its flat
ceiling. The roof, the tie logs round the porch, the crossed log ends, floor,
posts, step, stack, downpipes and roof ladder join it in one exact union; the
rails and the wall ladder are lean solids that touch nothing. The parts are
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
X0, X1 = -L.HALF, L.HALF         # the eave walls
Y_F, Y_L = -3.10, 3.10           # the street gable; the lake gable, over the porch
Y_M = Y_L - L.PORCH              # the doors' wall, behind the porch
INTO = 0.10                      # walls run this far up into the roof

# (opening, plan coordinate of its centre along the wall, sill)
DOORS = [("door_main", -1.20, L.Z_FLOOR), ("win_porch", 0.25, L.Z_HEAD - 1.00),
         ("door_side", 1.70, L.Z_FLOOR)]
EAST = [("win_small", -1.95, L.Z_HEAD - 0.60), ("win_small", -0.05, L.Z_HEAD - 0.60)]
ITEMS = {"door": DOORS, "east": EAST}
WALLS = {"street": ((X0, Y_F), (X1, Y_F)), "east": ((X1, Y_F), (X1, Y_L)),
         "door": ((X1, Y_M), (X0, Y_M)), "lake": ((X1, Y_L), (X0, Y_L)),
         "west": ((X0, Y_L), (X0, Y_F))}
CROSS_E = -1.05                  # an inner log wall's ends on the long walls

SLAB = 0.14                      # the decking on its joists
POST = 0.14
POSTS = [X0 + 0.02, 0.10, X1 - 0.02 - POST]                 # their west faces
RAIL = dict(heights=[L.Z_FLOOR + z for z in (0.17, 0.43, 0.69)], high=0.115)    # its planks
STEP_X, STEP = (-2.10, -0.10), 0.36

STACK = (-0.80, -0.80 + L.STACK[0], -1.55, -1.55 + L.STACK[1], 4.50)            # x, x, y, y, top
FLUE_DEPTH = 0.76
PURLINS = (0.0, -1.45, 1.45)


def under(x):
    """The roof's underside at *x*."""
    return L.Z_WALL + (L.HALF - abs(x)) * TAN


# ================================================== roof kit and rainwater
# The ladder goes up the west eave wall below the stack, and on up the felt
# to it; a pipe at the street end of each eave.
EAVE_W = RS.Eave((X0, Y_L), (X0, Y_F), L.Z_WALL, L.EAVE, under(X0 - L.EAVE) + L.ROOF_T, TAN)
LADDER_S = Y_L - (STACK[2] + STACK[3]) / 2.0
LADDER = RS.WallLadder(EAVE_W, LADDER_S, lean=True)
ROOF_LADDER = RS.RoofLadder(EAVE_W, LADDER_S, EAVE_W.roof_z(X0 - STACK[0] + 0.06))
PIPES = [DP.eave_pipe((X1, Y_F), (X1, Y_L), 0.40, L.Z_WALL, TAN, L.EAVE),
         DP.eave_pipe((X0, Y_L), (X0, Y_F), Y_L - Y_F - 0.40, L.Z_WALL, TAN, L.EAVE)]
# the far tier's stop just short of the soffit and cut nothing
FAR_PIPES = [DP.Pipe(p.p0, p.p0 + p.t * p.length, p.s,
                     lambda out: L.Z_WALL - 0.20 * TAN - DP.BURY - 0.005) for p in PIPES]

# ================================================================= tiers
ITEM_MODES = ("ring", "ring", "ring", "flush")
FAR = 3                          # from here on lean posts, planks and pipes, one-piece decking
PURLIN_SIDES = (8, 6, 0, None)   # round, then squared, then none


# ================================================================== parts
def crossing(level):
    """The crossed log ends at the room's corners and where the inner wall
    meets the long ones."""
    low, zt, zs = L.Z_BASE, L.Z_WALL + 0.05, L.Z_WALL + 0.03   # under the gables; the eaves
    w, y = WALLS, CROSS_E - S.log_t / 2.0
    inner = ((X0, y), (X1, y))
    ends = [(w["street"], 0, low, zs), (w["street"], 1, low, zs), (w["east"], 0, low, zt),
            (w["west"], 1, low, zt), (w["door"], 0, low, zs), (w["door"], 1, low, zs),
            (inner, 0, low, zs), (inner, 1, low, zs)]
    if level >= len(K.ROUND_STEPS):
        return [K.cross(*wall, at, z0, z1) for wall, at, z0, z1 in ends]
    return [K.round_cross(*wall, at, z0, z1, steps=K.ROUND_STEPS[level])
            for wall, at, z0, z1 in ends]


def porch(level):
    """The floor, the tie logs over it and the flight to the shore."""
    z, z0, z1 = L.Z_FLOOR, L.Z_TIE, L.Z_WALL + 0.03
    c = K.CROSS if level < FAR else 0.0
    out = K.deck_slab(X0, X1, Y_M, Y_L, z - SLAB, z, -1.0, coarse=level >= FAR)
    out += [K.log_run((X1, Y_L), (X0, Y_L), z0, z1, (c, c), bottom="cap"),
            K.log_run((X1, Y_M - 0.05), (X1, Y_L), z0, z1, (0.0, c), (False, True), bottom="cap"),
            K.log_run((X0, Y_L), (X0, Y_M - 0.05), z0, z1, (c, 0.0), (True, False), bottom="cap")]
    edge = K.uv_band(S.DECK_Y0 + 8.4, "x", "z", 0.05)
    out.append(K.box(STEP_X + (Y_L - 0.05, Y_L + STEP), 0.0, z / 2, edge,
                     K.uv_band(S.DECK_Y0, "x", "y", Y_L)))
    return out


def posts(level):
    """The porch's posts; the far ones stop just short of floor and tie log,
    so they cut neither."""
    d = -0.004 if level >= FAR else 0.05
    return [K.plank((x, Y_L - 0.02 - POST, L.Z_FLOOR - d), (x + POST, Y_L - 0.02, L.Z_TIE + d), 2)
            for x in POSTS]


def rails(level):
    """The open plank rail round the porch's east half."""
    m, lean = Y_L - 0.02 - POST / 2.0, level >= FAR
    x = POSTS[2] + POST / 2.0
    return (K.rail((x, Y_M), (x, Y_L - 0.02 - POST), lean=lean, **RAIL)
            + K.rail((POSTS[1] + POST, m), (POSTS[2], m), lean=lean, **RAIL))


def build_lod(level):
    paint = RS.Paint(S.size, strip=S.PIPE_STRIP)
    x0, x1, y0, y1, zt = STACK
    solids = [K.gable_roof("y", Y_F - L.EAVE, Y_L + L.EAVE, Y_F, Y_L, L.HALF, L.EAVE, L.Z_WALL,
                           TAN),
              K.stack(x0, x1, y0, y1, under(x0) - 0.05, zt, 0.13, FLUE_DEPTH)]
    solids += crossing(level) + porch(level)
    if PURLIN_SIDES[level] is not None:
        solids += K.purlins("y", ((Y_F, -1.0), (Y_L, 1.0)), L.HALF, L.Z_WALL, TAN, PURLINS,
                            out=0.34, size=0.18, sides=PURLIN_SIDES[level])
    solids += [b for b, _n in RS.solids([ROOF_LADDER], level, paint)]
    loose = RS.solids([LADDER], level, paint, extents=True) + rails(level)
    if RS.MODES[level][0] is None:
        # the roof ladder's rails, clear of the felt, go on up from them
        loose.append((ROOF_LADDER.solid(paint, None, False), "tmp_rails"))
    pipes = DP.solids(PIPES if level < FAR else FAR_PIPES, *DP.MODES[level], S.PIPE_STRIP, S.size)
    if level < FAR:
        solids += posts(level) + [b for b, _n in pipes]
    else:
        loose += [(B, "tmp_post") for B in posts(level)] + pipes
    body = K.gable_porch_body(X0, X1, Y_F, Y_M, Y_L, L.Z_WALL, L.Z_WALL + INTO, under(0.0) + INTO,
                              ITEMS, ITEM_MODES[level])
    return K.tier(body, solids, loose, level)


# ================================================================ checks
def check_layout():
    p, spans = [], {}
    for name, (p0, p1) in WALLS.items():
        fr = SB.InwardFrame(p0, p1)
        a, b = sorted((fr.s_at(Y_F), fr.s_at(Y_M))) if name in ("east", "west") else (0.0, fr.L)
        rects = [(n, K.rects(n, fr.s_at(at), z)[0]) for n, at, z in ITEMS.get(name, ())]
        spans[name] = [(n, r[0], r[1]) for n, r in rects]
        for n, r in rects:
            if r[0] < a + 0.30 or r[1] > b - 0.30 or r[3] > L.Z_WALL - 0.10:
                p.append("%s: %s leaves its wall" % (name, n))
        for i in range(len(rects)):
            for j in range(i + 1, len(rects)):
                if SB.overlap(rects[i][1], rects[j][1], 0.20):
                    p.append("%s: %s and %s crowd each other" % (name, rects[i][0], rects[j][0]))
        if name in ("east", "west"):
            s = fr.s_at(CROSS_E)
            spans[name].append(("inner wall", s - 0.1, s + 0.1))
            if any(s0 - 0.25 < s < s1 + 0.25 for _n, s0, s1 in spans[name][:-1]):
                p.append("%s: the crossed inner wall crowds an opening" % name)
    for n, art in L.OPENINGS.items():
        if art["kind"] == "door" and not 2.0 <= art["size"][1] <= 2.4:
            p.append("%s's leaf is outside 2.0-2.4 m" % n)
    p += RS.problems(LADDER, "the wall ladder", [("porch", 0.0, L.PORCH + 0.2)])
    p += DP.problems(PIPES[0], "the east pipe", spans["east"])
    p += DP.problems(PIPES[1], "the west pipe", spans["west"] + [("ladder",) + LADDER.span()])
    if STACK[4] - FLUE_DEPTH < under(STACK[1]) + L.ROOF_T + 0.01:
        p.append("the flue's floor is down in the roof")
    if not (STEP_X[0] < DOORS[0][1] - 0.45 and DOORS[0][1] + 0.45 < STEP_X[1] < POSTS[1]):
        p.append("the flight misses the door or runs under the rail")
    if STEP > L.EAVE:
        p.append("the step reaches past the gable's roof")
    return p


def build_all():
    return BUILD.build_all(check_layout, build_lod)


# ================================================================= facts
def facts():
    """The sidecar's per-asset half, in the build frame. The footprint is the
    log room; the open porch lies outside it."""
    p0, p1 = WALLS["door"]

    def door(k, name, kind, main=False):
        n, x, _z = DOORS[k]
        return model_facts.wall_door(name, kind, p0, p1, X1 - x, L.Z_FLOOR,
                                     *L.OPENINGS[n]["size"][:2], main=main)
    return {
        "hero": False,
        "dwellings": 0,
        "footprint": [(X0, Y_F), (X1, Y_F), (X1, Y_M), (X0, Y_M)],
        "storeys": [(L.Z_FLOOR, (X1 - X0) * (Y_M - Y_F))],
        "doors": [door(0, "porch", "entrance", True), door(2, "porch_side", "service")],
    }


# ============================================================== previews
def render_views(out_dir, level=0, res=(1400, 1000)):
    """Working views only, into review/: six standard ones, the rear aerial,
    and street, lake and porch from eye level."""
    return SB.render_views(BUILD, out_dir, level, res, views=(
        SB.AERIAL, SB.AERIAL_REAR, SB.look("street", (6.0, -9.6, 1.7), (0.0, 0.0, 1.8), 32.0),
        SB.look("lake", (5.0, 10.4, 1.7), (0.0, 0.4, 1.8), 32.0),
        SB.look("lake_w", (-7.0, 9.4, 1.7), (-0.2, 0.2, 1.8), 32.0),
        SB.look("porch", (0.8, 8.4, 1.7), (0.0, 1.4, 1.5), 32.0)),
        figures=((-2.4, 4.6), (1.0, -4.2)))


if __name__ == "__main__":
    BUILD.main(build_all, facts)
