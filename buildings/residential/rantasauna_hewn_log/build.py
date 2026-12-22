# SPDX-License-Identifier: GPL-3.0-or-later

"""Deterministic rebuild of rantasauna_hewn_log, all four LOD tiers.

    python3 facade_atlas.py export                  # the textures, first
    blender --background source.blend --python build.py

A composite Finnish lakeside sauna of the 1950s, the companion of
mokki_hewn_log: one small room of hewn logs on field stones, its gables to
the shore and the street, and an open porch under the lake gable with two
plain posts, low log sides and a bench. The street gable (-Y) is blank; the
door is in the porch (+Y), the show side.

The build frame has its origin at the centre of the wall plan, porch
included; asset_build moves every tier onto LOD0's plan centre, which the
wall ladder on the west eave shifts by a little.

Room and roof space are one closed solid, the porch left open under its flat
ceiling. The roof, the tie logs round the porch, the crossed log ends, corner
stones, floor, step, bench, stack and roof ladder join it in one exact union;
the wall ladder is a lean solid that touches nothing. The parts are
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
Y_F, Y_L = -2.80, 2.80           # the street gable; the lake gable, over the porch
Y_M = Y_L - L.PORCH              # the door's wall, behind the porch
INTO = 0.10                      # walls run this far up into the roof

DOOR_X = 0.50
WIN_Y, WIN_Z = -0.80, 1.42
WALLS = {
    "street": ((X0, Y_F), (X1, Y_F), []),
    "east": ((X1, Y_F), (X1, Y_L), [("window", WIN_Y, WIN_Z)]),
    "door": ((X1, Y_M), (X0, Y_M), [("door", DOOR_X, L.Z_FLOOR)]),
    "lake": ((X1, Y_L), (X0, Y_L), []),
    "west": ((X0, Y_L), (X0, Y_F), []),
}
POST = 0.15
SIDE_TOP = L.Z_BASE + 3 * L.COURSE       # the porch's low log sides
STEP_X, STEP = (-0.70, 1.20), 0.35
BENCH = (-1.55, -0.30, Y_M - 0.03, Y_M + 0.36)   # x, x, y, y
BENCH_TOP = L.Z_FLOOR + 0.45
STACK = (-0.625, -0.175, -1.225, -0.775, 4.10)   # x, x, y, y, top
FLUE_DEPTH = 0.57
PURLINS = (0.0, -1.0, 1.0)


def under(x):
    """The roof's underside at *x*."""
    return L.Z_WALL + (L.HALF - abs(x)) * TAN


# ============================================================== roof kit
# up the west eave wall below the stack, and on up the sheet to it
EAVE_W = RS.Eave((X0, Y_L), (X0, Y_F), L.Z_WALL, L.EAVE, under(X0 - L.EAVE) + L.ROOF_T, TAN)
LADDER_S = Y_L - (STACK[2] + STACK[3]) / 2.0
LADDER = RS.WallLadder(EAVE_W, LADDER_S, lean=True)
ROOF_LADDER = RS.RoofLadder(EAVE_W, LADDER_S, EAVE_W.roof_z(X0 - STACK[0] + 0.06))

# ================================================================= tiers
ITEM_MODES = ("ring", "ring", "ring", "ring")
PURLINS_KEPT = (3, 3, 3, 0)
STONES_LAST = 2                  # past it the crossed ends run to the ground
LEGS_LAST = 2                    # the bench's


# ================================================================== body
def body(mode):
    """The room and the roof space over room and porch, one closed solid."""
    B = K.builder()
    zc, top, apex = L.Z_WALL, L.Z_WALL + INTO, under(0.0) + INTO
    for name, (p0, p1, items) in WALLS.items():
        fr = SB.InwardFrame(p0, p1)
        placed = [(n, fr.s_at(at), z) for n, at, z in items]
        if name == "door":
            outline = SB.rect_poly((0.0, fr.L, 0.0, zc))
        elif name in ("street", "lake"):
            z0 = 0.0 if name == "street" else zc
            outline = [(0.0, z0), (fr.L, z0), (fr.L, top), (fr.L / 2.0, apex), (0.0, top)]
        else:
            a, b, f = fr.s_at(Y_M), fr.s_at(Y_L), fr.s_at(Y_F)
            outline = [(f, 0.0), (a, 0.0), (a, zc), (b, zc), (b, top), (f, top)]
            if name == "west":
                outline.reverse()
        K.wall(B, p0, p1, outline, placed, mode)
    B.face([(X0, Y_L, zc), (X1, Y_L, zc), (X1, Y_M, zc), (X0, Y_M, zc)],
           K.uv_band(S.PINE_Y0, "x", "y", Y_M))
    blank = K.patch("blank")
    B.face([(X0, Y_M, 0.0), (X1, Y_M, 0.0), (X1, Y_F, 0.0), (X0, Y_F, 0.0)], blank)
    B.face([(X0, Y_F, top), (0.0, Y_F, apex), (0.0, Y_L, apex), (X0, Y_L, top)], blank)
    B.face([(0.0, Y_F, apex), (X1, Y_F, top), (X1, Y_L, top), (0.0, Y_L, apex)], blank)
    return B


def corners(level):
    """Every corner's crossed log ends, on big stones; the last tier's stand
    on the ground."""
    stones = level <= STONES_LAST
    out, low = [], L.Z_BASE - 0.06 if stones else 0.0
    zt, zs = L.Z_WALL + 0.05, L.Z_WALL + 0.03    # under the gables; under the eaves
    w = {n: WALLS[n][:2] for n in WALLS}
    for wall, at, top in ((w["street"], 0, zs), (w["street"], 1, zs), (w["east"], 0, zt),
                          (w["west"], 1, zt), (w["door"], 0, zs), (w["door"], 1, zs)):
        out.append(K.cross(*wall, at, low, top, stones))
    if not stones:
        return out
    p, q = 0.22, 0.22                            # past the wall, and into it
    for x, g in ((X0, -1.0), (X1, 1.0)):
        xs = sorted((x + g * p, x - g * q))
        for ya, yb in ((Y_F - p, Y_F + q), (Y_M - 0.28, Y_M + 0.12), (Y_L - q, Y_L + p)):
            out.append(K.corner_stone(xs[0], xs[1], ya, yb, L.Z_BASE))
    return out


def porch(level):
    """The tie logs on their posts, the floor, the low sides, step and bench."""
    out, c = [], K.CROSS
    ring = [(X0, Y_M - 0.05), (X1, Y_M - 0.05), (X1, Y_L), (X0, Y_L)]
    sides = [K.uv_logs(SB.Frame(p, q)) for p, q in SB.edges(ring)]
    out.append(SB.prism(K.builder(), ring, 0.0, L.Z_FLOOR, sides,
                        K.uv_band(S.DECK_Y0, "x", "y", Y_M), K.patch("blank")))
    z0, z1, low = L.Z_TIE, L.Z_WALL + 0.03, L.Z_FLOOR - 0.10
    ce = c if level <= STONES_LAST else 0.0
    out += [K.log_run((X1, Y_L), (X0, Y_L), z0, z1, (c, c), bottom="cap"),
            K.log_run((X1, Y_M - 0.05), (X1, Y_L), z0, z1, (0.0, c), (False, True), bottom="cap"),
            K.log_run((X0, Y_L), (X0, Y_M - 0.05), z0, z1, (c, 0.0), (True, False), bottom="cap"),
            K.log_run((X1, Y_M - 0.05), (X1, Y_L), low, SIDE_TOP, (0.0, ce), (False, True)),
            K.log_run((X0, Y_L), (X0, Y_M - 0.05), low, SIDE_TOP, (ce, 0.0), (True, False))]
    for i, x in enumerate((X0 + 0.01, X1 - 0.01 - POST)):
        out.append(K.beam((x, Y_L - 0.01 - POST, L.Z_FLOOR - 0.05),
                          (x + POST, Y_L - 0.01, L.Z_TIE + 0.05), 2, course=2 + i))
    tread, plank = K.uv_band(S.DECK_Y0, "x", "y", Y_L), K.patch("tread")
    out.append(K.box(STEP_X + (Y_L - 0.05, Y_L + STEP), 0.0, L.Z_FLOOR / 2, plank, tread))
    x0, x1, ya, yb = BENCH
    out.append(K.box((x0, x1, ya, yb), BENCH_TOP - 0.05, BENCH_TOP, plank,
                     K.uv_band(S.DECK_Y0, "x", "y", ya), plank))
    if level <= LEGS_LAST:
        for x in (x0 + 0.12, x1 - 0.18):
            out.append(K.box((x, x + 0.06, ya, yb - 0.04), L.Z_FLOOR - 0.03, BENCH_TOP - 0.03,
                             plank, plank))
    return out


def build_lod(level):
    paint = RS.Paint(S.size, strip=S.PIPE_STRIP)
    x0, x1, y0, y1, zt = STACK
    solids = [K.gable_roof("y", Y_F - L.EAVE, Y_L + L.EAVE, Y_F, Y_L, L.HALF, L.EAVE, L.Z_WALL,
                           TAN),
              K.stack(x0, x1, y0, y1, under(x0) - 0.05, zt, 0.11, FLUE_DEPTH)]
    solids += corners(level) + porch(level)
    solids += K.purlins("y", ((Y_F, -1.0), (Y_L, 1.0)), L.HALF, L.Z_WALL, TAN,
                        PURLINS[:PURLINS_KEPT[level]], out=0.30, size=0.18)
    solids += [b for b, _n in RS.solids([ROOF_LADDER], level, paint)]
    loose = RS.solids([LADDER], level, paint, extents=True)
    if RS.MODES[level][0] is None:
        # the roof ladder's rails, clear of the sheet, go on up from them
        loose.append((ROOF_LADDER.solid(paint, None, False), "tmp_rails"))
    return K.tier(body(ITEM_MODES[level]), solids, loose, level)


# ================================================================ checks
def check_layout():
    p = []
    fr = SB.InwardFrame(*WALLS["door"][:2])
    r = K.rects("door", fr.s_at(DOOR_X), L.Z_FLOOR)[0]
    if r[0] < 0.30 or r[1] > fr.L - 0.30 or r[3] > L.Z_WALL - 0.05:
        p.append("the door leaves its wall")
    r = K.rects("window", WIN_Y - Y_F, WIN_Z)[0]
    if r[0] < 0.30 or r[1] > Y_M - Y_F - 0.30 or r[3] > L.Z_WALL - 0.10:
        p.append("the window leaves its wall")
    if not 2.0 <= L.OPENINGS["door"]["size"][1] <= 2.4:
        p.append("the leaf is outside 2.0-2.4 m")
    p += RS.problems(LADDER, "the wall ladder", [("porch", 0.0, L.PORCH + 0.2)])
    if STACK[4] - FLUE_DEPTH < under(STACK[1]) + L.ROOF_T + 0.01:
        p.append("the flue's floor is down in the roof")
    if BENCH[1] > DOOR_X - 0.6:
        p.append("the bench stands before the door")
    if STEP > L.EAVE:
        p.append("the step reaches past the gable's roof")
    return p


def build_all():
    return BUILD.build_all(check_layout, build_lod)


# ================================================================= facts
def facts():
    """The sidecar's per-asset half, in the build frame. The footprint is the
    log room; the open porch lies outside it."""
    p0, p1, _items = WALLS["door"]
    return {
        "hero": False,
        "dwellings": 0,
        "footprint": [(X0, Y_F), (X1, Y_F), (X1, Y_M), (X0, Y_M)],
        "storeys": [(L.Z_FLOOR, (X1 - X0) * (Y_M - Y_F))],
        "doors": [model_facts.wall_door("porch", "entrance", p0, p1, X1 - DOOR_X, L.Z_FLOOR,
                                        *L.OPENINGS["door"]["size"][:2], main=True)],
    }


# ============================================================== previews
def render_views(out_dir, level=0, res=(1400, 1000)):
    """Working views only, into review/: six standard ones, the rear aerial,
    and street, lake and porch from eye level."""
    return SB.render_views(BUILD, out_dir, level, res, views=(
        SB.AERIAL, SB.AERIAL_REAR, SB.look("street", (5.0, -8.5, 1.7), (0.0, 0.0, 1.8), 32.0),
        SB.look("lake", (4.6, 8.6, 1.7), (0.0, 0.4, 1.8), 32.0),
        SB.look("lake_w", (-6.0, 7.6, 1.7), (-0.2, 0.2, 1.8), 32.0),
        SB.look("porch", (0.6, 6.6, 1.7), (0.0, 1.4, 1.4), 32.0)),
        figures=((-1.2, 3.9), (1.0, -3.9)))


if __name__ == "__main__":
    BUILD.main(build_all, facts)
