# SPDX-License-Identifier: GPL-3.0-or-later

"""Deterministic rebuild of mokki_hewn_log, all four LOD tiers.

    python3 facade_atlas.py export                  # the textures, first
    blender --background source.blend --python build.py

A composite Finnish summer cottage of the 1950s: a small house of hewn logs
on a field stone base, its low gable along the shore, and a veranda as wide
as the house under the lake-side slope, with plain posts and a parapet of
logs. The street side (-Y) has the front door and two windows; the lake side
(+Y) is the show side.

The build frame has its origin at the centre of the wall plan, veranda
included; asset_build moves every tier onto LOD0's plan centre, which the
wall ladder on the west gable shifts by a little.

Room and roof space are one closed solid over an L-shaped profile, with the
veranda left open under its flat ceiling. The roof, the crossed log ends,
corner stones, parapet, posts, floor, steps, chimney, roof ladder and walkway
join it in one exact union; the wall ladder is a lean solid that touches
nothing. The parts are scripts/log_cabin.py's; the sizes facade_atlas.py's.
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
X0, X1 = -4.20, 4.20             # the gables
Y_F, Y_L = -L.HALF, L.HALF       # the street wall; the veranda's outer face
Y_M = Y_L - L.PORCH              # the lake wall, behind the veranda
RAKE = 0.50
INTO = 0.10                      # walls run this far up into the roof

# (opening, plan coordinate of its centre along the wall, sill)
FRONT = [("win_street", -2.20, L.Z_HEAD - 1.00), ("door_street", 1.20, L.Z_FLOOR),
         ("win_small", 3.20, L.Z_HEAD - 0.60)]
LAKE = [("win_lake", -1.80, L.Z_HEAD - 1.10), ("door_lake", 0.60, L.Z_FLOOR),
        ("win_lake_e", 2.80, L.Z_HEAD - 1.10)]
GABLE = [("win_gable", -0.90, L.Z_HEAD - 1.00)]
WALLS = {
    "front": ((X0, Y_F), (X1, Y_F), FRONT), "east": ((X1, Y_F), (X1, Y_L), GABLE),
    "lake": ((X1, Y_M), (X0, Y_M), LAKE), "west": ((X0, Y_L), (X0, Y_F), GABLE),
}

# the veranda: the parapet's gap and the steps lie before the lake door
GAP = (-0.05, 1.25)
PARAPET = L.Z_BASE + 4 * L.COURSE
POST = 0.15
POSTS = [X0 + 0.02, GAP[0] - POST, GAP[1], X1 - 0.02 - POST]       # their west faces
STEP = 0.40                      # each flight's one tread
STREET_STEP = (0.50, 1.90)
LAKE_STEP = (GAP[0] - 0.05, GAP[1] + 0.05)

CHIMNEY = (-0.95, -0.25, 0.10, 0.80, 5.50)       # x, x, y, y, top
FLUE_DEPTH = 0.88
PURLINS = (0.0, -1.95, 1.95)


def under(y):
    """The roof's underside at *y*."""
    return L.Z_WALL + (L.HALF - abs(y)) * TAN


# ============================================================== roof kit
# The wall ladder stands on the west gable by the lake wall's corner and
# passes outside the rake; the roof ladder starts beside it and the walkway
# runs behind the ridge to the chimney.
LADDER_Y = 1.42
RAKE_W = RS.Eave((X0, Y_M), (X0, Y_F), under(LADDER_Y + RS.HALF), RAKE,
                 under(LADDER_Y) + L.ROOF_T, 0.0)
LADDER = RS.WallLadder(RAKE_W, Y_M - LADDER_Y, lean=True)
LADDER_FOOT = 2.45                       # where the roof ladder starts, in y
SLOPE = RS.Eave((X1, Y_L), (X0, Y_L), L.Z_WALL, LADDER_FOOT - Y_L,
                under(LADDER_FOOT) + L.ROOF_T, TAN)
WALK_OUT = CHIMNEY[3] + 0.08 + RS.WALK_W - Y_L
ROOF_X = X0 + 0.02
ROOF_KIT = [RS.RoofLadder(SLOPE, X1 - ROOF_X, SLOPE.roof_z(WALK_OUT)),
            RS.Walkway(SLOPE, X1 - CHIMNEY[1], X1 - ROOF_X + RS.HALF, WALK_OUT)]

# ================================================================= tiers
ITEM_MODES = ("ring", "ring", "ring", "flush")
PURLINS_KEPT = (3, 3, 3, 0)
CORBEL_LAST = 2
STONES_LAST = 2                  # past it the crossed ends run to the ground


# ================================================================== body
def body(mode):
    """The room and the roof space over room and veranda, one closed solid."""
    B = K.builder()
    zc, top, apex = L.Z_CEIL, L.Z_WALL + INTO, under(0.0) + INTO
    for name, (p0, p1, items) in WALLS.items():
        fr = SB.InwardFrame(p0, p1)
        placed = [(n, fr.s_at(at), z) for n, at, z in items]
        if name == "front":
            outline = SB.rect_poly((0.0, fr.L, 0.0, top))
        elif name == "lake":
            outline = SB.rect_poly((0.0, fr.L, 0.0, zc))
        else:
            a, b = fr.s_at(Y_M), fr.s_at(Y_L)
            outline = [(fr.s_at(Y_F), 0.0), (a, 0.0), (a, zc), (b, zc), (b, top),
                       (fr.s_at(0.0), apex), (fr.s_at(Y_F), top)]
            if name == "west":
                outline.reverse()
        K.wall(B, p0, p1, outline, placed, mode)
    fr = SB.InwardFrame((X1, Y_L), (X0, Y_L))
    SB.fill_region(B, fr, SB.rect_poly((0.0, fr.L, zc, top)), [], K.uv_logs(fr))
    B.face([(X0, Y_L, zc), (X1, Y_L, zc), (X1, Y_M, zc), (X0, Y_M, zc)],
           K.uv_band(S.PINE_Y0, "x", "y", Y_M))
    blank = K.patch("blank")
    B.face([(X0, Y_M, 0.0), (X1, Y_M, 0.0), (X1, Y_F, 0.0), (X0, Y_F, 0.0)], blank)
    B.face([(X0, Y_F, top), (X1, Y_F, top), (X1, 0.0, apex), (X0, 0.0, apex)], blank)
    B.face([(X0, 0.0, apex), (X1, 0.0, apex), (X1, Y_L, top), (X0, Y_L, top)], blank)
    return B


def corners(level):
    """Every corner's crossed log ends, on big stones; the last tier's stand
    on the ground and leave out the veranda's."""
    stones = level <= STONES_LAST
    out, low, zt = [], L.Z_BASE - 0.06 if stones else 0.0, L.Z_WALL + 0.05
    zs = L.Z_WALL + 0.03                       # under the falling eave
    front, east = WALLS["front"][:2], WALLS["east"][:2]
    lake, west = WALLS["lake"][:2], WALLS["west"][:2]
    outer = ((X1, Y_L), (X0, Y_L))
    for wall, at, z0, z1 in (
            (front, 0, low, zt), (front, 1, low, zt), (east, 0, low, zs),
            (west, 1, low, zs), (lake, 0, low, L.Z_WALL), (lake, 1, low, L.Z_WALL),
            # the veranda's: the plate logs over it, the parapet below
            (outer, 0, L.Z_CEIL, zt), (outer, 1, L.Z_CEIL, zt),
            (east, 1, L.Z_CEIL, zs), (west, 0, L.Z_CEIL, zs)):
        if stones or z0 == low:
            out.append(K.cross(*wall, at, z0, z1, stones))
    if not stones:
        return out
    p, q = 0.23, 0.24                            # past the wall, and into it
    for x, g in ((X0, -1.0), (X1, 1.0)):
        xs = sorted((x + g * p, x - g * q))
        for ya, yb in ((Y_F - p, Y_F + q), (Y_M - 0.32, Y_M + 0.15), (Y_L - q, Y_L + p)):
            out.append(K.corner_stone(xs[0], xs[1], ya, yb, L.Z_BASE))
    return out


def veranda(level):
    """Floor, parapet, posts and the flight to the lake."""
    out = []
    ring = [(X0, Y_M - 0.05), (X1, Y_M - 0.05), (X1, Y_L), (X0, Y_L)]
    sides = [K.uv_logs(SB.Frame(p, q)) for p, q in SB.edges(ring)]
    out.append(SB.prism(K.builder(), ring, 0.0, L.Z_FLOOR, sides,
                        K.uv_band(S.DECK_Y0, "x", "y", Y_M), K.patch("blank")))
    low, c = L.Z_FLOOR - 0.06, K.CROSS if level <= STONES_LAST else 0.0
    out += [K.log_run((X1, Y_M - 0.05), (X1, Y_L), low, PARAPET, (0.0, c), (False, True)),
            K.log_run((X0, Y_L), (X0, Y_M - 0.05), low, PARAPET, (c, 0.0), (True, False)),
            K.log_run((X1, Y_L), (GAP[1], Y_L), low, PARAPET, (c, 0.0)),
            K.log_run((GAP[0], Y_L), (X0, Y_L), low, PARAPET, (0.0, c))]
    for i, x in enumerate(POSTS):
        out.append(K.beam((x, Y_L - 0.01 - POST, L.Z_FLOOR - 0.05),
                          (x + POST, Y_L - 0.01, L.Z_CEIL + 0.05), 2, course=2 + i))
    tread = K.uv_band(S.DECK_Y0, "x", "y", Y_L)
    plank = K.patch("tread")
    out.append(K.box(LAKE_STEP + (Y_L - 0.05, Y_L + STEP), 0.0, L.Z_FLOOR / 2, plank, tread))
    return out


def street_step():
    """One broad flat stone before the front door."""
    x, y, w, h = S.regions["slab"]
    x0, x1 = STREET_STEP
    ya, yb = Y_F - STEP, Y_F + 0.05

    def top(co):
        return (x + (co.x - x0) / (x1 - x0) * w, y + (co.y - ya) * 64.0)

    def side(co):
        return (x + (co.x - x0 + co.y - ya) / (x1 - x0 + STEP) * w, y + co.z * 64.0)
    return K.box((x0, x1, ya, yb), 0.0, L.Z_FLOOR / 2, side, top)


def chimney(level):
    x0, x1, y0, y1, zt = CHIMNEY
    return K.stack(x0, x1, y0, y1, under(y1) - 0.05, zt, 0.17, FLUE_DEPTH,
                   L.CORBEL if level <= CORBEL_LAST else None)


def build_lod(level):
    paint = RS.Paint(S.size, strip=S.PIPE_STRIP)
    solids = [K.gable_roof("x", X0 - RAKE, X1 + RAKE, X0, X1, L.HALF, L.EAVE, L.Z_WALL, TAN),
              street_step(), chimney(level)] + corners(level) + veranda(level)
    solids += K.purlins("x", ((X0, -1.0), (X1, 1.0)), L.HALF, L.Z_WALL, TAN,
                        PURLINS[:PURLINS_KEPT[level]])
    solids += [b for b, _n in RS.solids(ROOF_KIT, level, paint)]
    loose = RS.solids([LADDER], level, paint, extents=True)
    if RS.MODES[level][0] is None:
        # the ladder's bare rails keep the walkway's plank company
        loose += [(M, "tmp_plank") for M in ROOF_KIT[1].solid(paint, None, False)]
    return K.tier(body(ITEM_MODES[level]), solids, loose, level)


# ================================================================ checks
def check_layout():
    p = []
    for name, (p0, p1, items) in WALLS.items():
        fr = SB.InwardFrame(p0, p1)
        a, b = (0.0, fr.L) if name in ("front", "lake") else sorted((fr.s_at(Y_F), fr.s_at(Y_M)))
        rects = [(n, K.rects(n, fr.s_at(at), z)[0]) for n, at, z in items]
        for n, r in rects:
            if r[0] < a + 0.30 or r[1] > b - 0.30:
                p.append("%s: %s runs into a corner" % (name, n))
            if r[3] > L.Z_CEIL - 0.005:
                p.append("%s: %s meets the plate log" % (name, n))
            if name == "west":
                p += RS.problems(LADDER, "the wall ladder", [(n, Y_M - (Y_L - r[0]),
                                                              Y_M - (Y_L - r[1]))])
        for i in range(len(rects)):
            for j in range(i + 1, len(rects)):
                if SB.overlap(rects[i][1], rects[j][1], 0.30):
                    p.append("%s: %s and %s crowd each other" % (name, rects[i][0], rects[j][0]))
    for n, art in L.OPENINGS.items():
        if art["kind"] == "door" and not 2.0 <= art["size"][1] <= 2.4:
            p.append("%s's leaf is outside 2.0-2.4 m" % n)
    x = LAKE[1][1]
    if not (GAP[0] + 0.1 < x - 0.45 and x + 0.45 < GAP[1] - 0.1):
        p.append("the parapet's gap misses the lake door")
    if CHIMNEY[4] - FLUE_DEPTH < under(CHIMNEY[2]) + L.ROOF_T + 0.01:
        p.append("the flue's floor is down in the roof")
    if STEP > L.EAVE:
        p.append("a step reaches past the eave")
    return p


def build_all():
    return BUILD.build_all(check_layout, build_lod)


# ================================================================= facts
def facts():
    """The sidecar's per-asset half, in the build frame. The footprint is the
    log room; the open veranda lies outside it, as the lake door's wall does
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
            model_facts.wall_door("veranda", "service", q[0], q[1], X1 - LAKE[1][1], L.Z_FLOOR,
                                  w, h),
        ],
    }


# ============================================================== previews
def render_views(out_dir, level=0, res=(1400, 1000)):
    """Working views only, into review/: six standard ones, the rear aerial,
    and street, lake, veranda and corner from eye level."""
    return SB.render_views(BUILD, out_dir, level, res, views=(
        SB.AERIAL, SB.AERIAL_REAR, SB.look("street", (6.0, -13.0, 1.7), (0.0, 0.0, 2.1), 32.0),
        SB.look("lake", (-6.5, 13.0, 1.7), (0.0, 0.0, 2.1), 32.0),
        SB.look("lake_e", (9.0, 11.0, 1.7), (0.3, 0.5, 2.0), 32.0),
        SB.look("veranda", (3.4, 9.0, 1.7), (0.6, 2.0, 1.4), 32.0),
        SB.look("corner", (7.6, -7.0, 1.7), (3.6, -3.0, 1.6), 35.0)),
        figures=((2.3, -4.6), (0.6, 4.9)))


if __name__ == "__main__":
    BUILD.main(build_all, facts)
