# SPDX-License-Identifier: GPL-3.0-or-later

"""Deterministic rebuild of huvila_glass_gable, all four LOD tiers.

    python3 facade_atlas.py export                  # the textures, first
    blender --background source.blend --python build.py

A composite Finnish lakeside villa of the 2010s and 2020s: one long volume of
smooth dark logs with flush corners under a seamed sheet gable, its ridge
running from the street to the water. The street gable (-Y) has the front door
with a side light under a one metre overhang. The lake gable (+Y) is the show
side: glass from the floor to the rafters, set back under a roof carried 2.4 m
out on slim posts over a timber deck.

The build frame has its origin at the centre of the wall plan; asset_build
moves every tier onto LOD0's plan centre, which the deck, the hood and the
wall ladder on the west eave shift.

The body is one wall ring closed by a floor and a lid in the roof. The roof,
posts, beams, deck, steps, flue, downpipes and roof ladder join it in one exact
union; the wall ladder and the snow guards are lean solids that touch nothing.
The parts are scripts/log_cabin.py's; the sizes facade_atlas.py's.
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
BUILD = asset_build.Asset(L.ASSET, HERE, S.variants, S.default, tint=(1.0, 0.80, 0.56))
K = log_cabin.Kit(S)
TAN, under = L.TAN, L.under

# =============================================================== massing
X0, X1 = -L.HALF, L.HALF         # the eave walls
Y_F, Y_L = -6.60, 6.60           # the street gable; the glass gable
STREET_OUT, HOOD = 1.00, 2.40    # the roof past each
INTO = 0.10                      # walls run this far up into the roof

# (opening, plan coordinate of its centre along the wall, sill)
DOOR_X = 1.20                    # the front door's leaf
_W = L.OPENINGS["door_street"]["size"][0]
STREET = [("win_street", -2.20, L.Z_HEAD - 1.20),
          ("door_street", DOOR_X + (_W - 1.0) / 2.0, L.Z_FLOOR)]
TALL = L.Z_HEAD - 2.00
EAST = [("win_tall_a", -4.10, TALL), ("win_tall_b", -0.60, TALL), ("win_tall_a", 3.90, TALL)]
WEST = [("win_tall_b", 4.40, TALL), ("win_tall_a", -2.90, TALL)]
ITEMS = {"street": STREET, "east": EAST, "west": WEST}
WALLS = {"street": ((X0, Y_F), (X1, Y_F)), "east": ((X1, Y_F), (X1, Y_L)),
         "lake": ((X1, Y_L), (X0, Y_L)), "west": ((X0, Y_L), (X0, Y_F))}
SHIFT = 9                        # the gables over the transom sample the wall
                                 # band this many courses lower, joints aligned

# the hood: posts and the beams they carry, from the glass gable outward
POST = 0.16
POST_Y = Y_L + HOOD - 0.40       # their outer faces
OUTER, INNER = X1 - POST / 2.0, 2.20            # centres; the inner pair stands
BEAM_END = Y_L + HOOD - 0.22                    # on the glass's mullions
BEAMS = [(OUTER, L.Z_TRANSOM, under(X1) + INTO), (INNER, 3.82, under(INNER - 0.08) + 0.06),
         (0.0, 4.84, under(0.0) + 0.04)]        # centre, underside, top (in the roof)

SLAB = 0.14                      # the decking on its joists
DECK_Y = Y_L + 3.00
STEP = 0.42                      # the lake flight's one broad tread
LAKE_STEP = (-2.75, 2.75)
STREET_STEP, STREET_REACH = (0.35, 2.60), 0.90

FLUE = (-0.98, -0.98 + L.FLUE, 1.75, 1.75 + L.FLUE, 6.30)       # x, x, y, y, top
FLUE_DEPTH = 1.08

# ================================================== roof kit and rainwater
# The ladder goes up the west eave, on the lake half and level with the flue,
# and on up the sheet to it.
Z_EDGE = under(L.HALF + L.EAVE) + L.ROOF_T
EAVE_E = RS.Eave(*WALLS["east"], L.Z_WALL, L.EAVE, Z_EDGE, TAN)
EAVE_W = RS.Eave(*WALLS["west"], L.Z_WALL, L.EAVE, Z_EDGE, TAN)
LADDER_S = Y_L - (FLUE[2] + FLUE[3]) / 2.0
LADDER = RS.WallLadder(EAVE_W, LADDER_S, lean=True,       # its brackets under the falling soffit
                       brackets=[0.6, 1.6, 2.6])
ROOF_LADDER = RS.RoofLadder(EAVE_W, LADDER_S, EAVE_W.roof_z(X0 - FLUE[0] + 0.06))
LONG = Y_L - Y_F
PIPES = [DP.eave_pipe(*WALLS[w], s, L.Z_WALL, TAN, L.EAVE)
         for w in ("east", "west") for s in (0.42, LONG - 0.42)]
# the far tier's stop just short of the soffit and cut nothing
FAR_PIPES = [DP.Pipe(p.p0, p.p0 + p.t * p.length, p.s,
                     lambda out: L.Z_WALL - 0.20 * TAN - DP.BURY - 0.005) for p in PIPES]
# snow guards along both eaves, clear of the ladder
GUARD_END = 0.35
GUARDS = [(EAVE_E, -STREET_OUT + GUARD_END, LONG + HOOD - GUARD_END),
          (EAVE_W, -HOOD + GUARD_END, LADDER_S - RS.HALF - 0.15),
          (EAVE_W, LADDER_S + RS.HALF + 0.15, LONG + STREET_OUT - GUARD_END)]
GUARD_MODES = ((RS.GUARD_V, "box", "prism"), (RS.GUARD_V, "prism", "tetra"),
               (RS.GUARD_V, "prism", None), (((0.055, 0.180),), "prism", None))

# ================================================================= tiers
ITEM_MODES = ("ring", "ring", "ring", "flush")
FAR = 3                          # from here on lean posts and pipes, one-piece decking


# ================================================================== parts
def body(mode):
    """The house's one wall ring. Each corner carries a painted board on both
    walls; the gables change to a lower stretch of the wall band at the
    transom's top, a log joint."""
    B, zj, top, zb = K.builder(), L.Z_TRANSOM, L.Z_WALL + INTO, S.ends_z0
    slope = S.corner * TAN
    for name, (p0, p1) in WALLS.items():
        fr = SB.InwardFrame(p0, p1)
        logs = K.uv_logs(fr)
        gable = name in ("street", "lake")
        tops = ((top, top + slope), (top + slope, top)) if gable else ((top, top),) * 2
        breaks = (zj,) if gable else ()
        left = K.corner_board(B, fr, 0, zb, tops[0], breaks)
        right = K.corner_board(B, fr, 1, zb, tops[1], breaks)
        foot = [(0.0, 0.0), (fr.L, 0.0), (fr.L, zb)]
        if not gable:
            holes = [K.opening(B, fr, n, fr.s_at(at), z, mode) for n, at, z in ITEMS[name]]
            SB.fill_region(B, fr, foot + right + left[::-1] + [(0.0, zb)], holes, logs)
            continue
        apex = (fr.L / 2.0, under(0.0) + INTO)

        def high(co, logs=logs):
            u, v = logs(co)
            return u + 217.0, v - SHIFT * S.course * S.ppm
        if name == "street":
            holes = [K.opening(B, fr, n, fr.s_at(at), z, mode) for n, at, z in ITEMS[name]]
            SB.fill_region(B, fr, foot + right[:2] + left[1::-1] + [(0.0, zb)], holes, logs)
            SB.fill_region(B, fr, left[1:2] + right[1:] + [apex, left[2]], [], high)
            continue
        # the raked panes stand on the joint, so the logs over it run round them
        low = K.opening(B, fr, "glass_low", fr.L / 2.0, L.Z_FLOOR, mode)
        up = K.opening(B, fr, "glass_high", fr.L / 2.0, zj, mode)
        SB.fill_region(B, fr, foot + right[:2] + [up[1], up[0]] + left[1::-1] + [(0.0, zb)],
                       [low], logs)
        SB.fill_region(B, fr, left[1:2] + [up[0]] + up[:1:-1] + [up[1]] + right[1:]
                       + [apex, left[2]], [], high)
    SB.close_solid(B, K.patch("blank"), ridges=[((0.0, Y_F, under(0.0) + INTO),
                                                 (0.0, Y_L, under(0.0) + INTO))])
    return B


def hood(level):
    """The posts and the beams that carry the roof out over the deck."""
    far = level >= FAR
    d = -0.004 if far else 0.05
    ya = Y_L - 0.05
    posts, beams = [], []
    for x, zb, zt in BEAMS:
        for g in ((-1.0, 1.0) if x else (1.0,)):
            a, b = x * g - POST / 2.0, x * g + POST / 2.0
            beams.append(K.plank((a, ya, zb), (b, BEAM_END, zt), 1))
            if x:
                posts.append(K.plank((a, POST_Y - POST, L.Z_FLOOR - d), (b, POST_Y, zb + d), 2))
    return posts, beams


def deck(level):
    """The timber deck and its broad tread toward the lake."""
    z = L.Z_FLOOR
    out = K.deck_slab(X0, X1, Y_L, DECK_Y, z - SLAB, z, coarse=level >= FAR)
    edge = K.uv_band(S.DECK_Y0 + 8.4, "x", "z", 0.05)
    out.append(K.box(LAKE_STEP + (DECK_Y - 0.05, DECK_Y + STEP), 0.0, z / 2, edge,
                     K.uv_band(S.DECK_Y0, "x", "y", DECK_Y)))
    return out


def street_step():
    """One broad concrete landing before the front door, under the roof."""
    x, y, w, h = S.regions["slab"]
    x0, x1 = STREET_STEP
    ya, yb = Y_F - STREET_REACH, Y_F + 0.05

    def top(co):
        return (x + (co.x - x0) / (x1 - x0) * w, y + (co.y - ya) / (yb - ya) * h)

    def side(co):
        return (x + (co.x - x0 + co.y - ya) / (x1 - x0 + yb - ya) * w, y + co.z * 64.0)
    return K.box((x0, x1, ya, yb), 0.0, L.Z_FLOOR / 2, side, top)


def build_lod(level):
    paint = RS.Paint(S.size, strip=S.PIPE_STRIP)
    x0, x1, y0, y1, zt = FLUE
    solids = [K.gable_roof("y", Y_F - STREET_OUT, Y_L + HOOD, Y_F, Y_L, L.HALF, L.EAVE, L.Z_WALL,
                           TAN, cut=True),
              K.stack(x0, x1, y0, y1, under(x0) - 0.05, zt, 0.06, FLUE_DEPTH), street_step()]
    solids += deck(level)
    solids += [b for b, _n in RS.solids([ROOF_LADDER], level, paint)]
    pipes = DP.solids(PIPES if level < FAR else FAR_PIPES, *DP.MODES[level], S.PIPE_STRIP, S.size)
    loose = RS.solids([LADDER], level, paint, extents=True)
    if RS.MODES[level][0] is None:
        loose.append((ROOF_LADDER.solid(paint, None, False), "tmp_rails"))
    loose += RS.snow_guards(GUARDS, GUARD_MODES[level], paint)
    posts, beams = hood(level)
    solids += beams
    if level < FAR:
        solids += posts + [b for b, _n in pipes]
    else:
        loose += [(B, "tmp_post") for B in posts] + pipes
    return K.tier(body(ITEM_MODES[level]), solids, loose, level)


# ================================================================ checks
def check_layout():
    p, spans = [], {}
    for name, items in ITEMS.items():
        fr = SB.InwardFrame(*WALLS[name])
        rects = [(n, K.rects(n, fr.s_at(at), z)[0]) for n, at, z in items]
        spans[name] = [(n, r[0], r[1]) for n, r in rects]
        for n, r in rects:
            if r[0] < 0.35 or r[1] > fr.L - 0.35 or r[3] > L.Z_GLASS:
                p.append("%s: %s leaves its wall" % (name, n))
        for i in range(len(rects)):
            for j in range(i + 1, len(rects)):
                if SB.overlap(rects[i][1], rects[j][1], 0.30):
                    p.append("%s: %s and %s crowd each other" % (name, rects[i][0], rects[j][0]))
    for i, pipe in enumerate(PIPES):
        p += DP.problems(pipe, "pipe %d" % i, spans["east" if i < 2 else "west"])
    p += RS.problems(LADDER, "the wall ladder", spans["west"] + [
        ("pipe", q.s - DP.A, q.s + DP.A) for q in PIPES[2:]])
    if FLUE[4] - FLUE_DEPTH < under(FLUE[1]) + L.ROOF_T + 0.01:
        p.append("the flue's floor is down in the roof")
    if under(L.GLASS_W / 2.0) - L.RAFTER - L.Z_TRANSOM < 0.25:
        p.append("the raked panes run out before the glass's ends")
    if BEAMS[1][1] < under(INNER - POST / 2.0) - L.RAFTER + 0.02 or \
            BEAMS[2][1] < under(0.0) - L.RAFTER + 0.02:
        p.append("a beam crosses the raked panes")
    if STREET_REACH > STREET_OUT:
        p.append("the street landing reaches past the roof")
    if not (STREET_STEP[0] < DOOR_X - 0.5 and DOOR_X + 0.5 < STREET_STEP[1]):
        p.append("the landing misses the door")
    return p


def build_all():
    return BUILD.build_all(check_layout, build_lod)


# ================================================================= facts
def facts():
    """The sidecar's per-asset half, in the build frame. The footprint is the
    log house; the deck under the hood lies outside it."""
    f, q = WALLS["street"], WALLS["lake"]
    bay = (L.DOOR_BAY + 0.5) * L.LEAF_W + (X1 - L.GLASS_W / 2.0)
    return {
        "hero": False,
        "dwellings": 1,
        "footprint": [(X0, Y_F), (X1, Y_F), (X1, Y_L), (X0, Y_L)],
        "storeys": [(L.Z_FLOOR, (X1 - X0) * LONG)],
        "doors": [
            model_facts.wall_door("front", "entrance", f[0], f[1], DOOR_X - X0, L.Z_FLOOR,
                                  1.0, 2.10, main=True),
            model_facts.wall_door("deck", "service", q[0], q[1], bay, L.Z_FLOOR, 1.0, 2.20),
        ],
    }


# ============================================================== previews
def render_views(out_dir, level=0, res=(1400, 1000)):
    """Working views only, into review/: six standard ones, the rear aerial,
    and street, lake, hood and corner from eye level."""
    return SB.render_views(BUILD, out_dir, level, res, views=(
        SB.AERIAL, SB.AERIAL_REAR, SB.look("street", (8.0, -18.0, 1.7), (0.0, -2.0, 2.4), 32.0),
        SB.look("lake", (-7.0, 23.0, 1.7), (0.0, 5.0, 2.6), 32.0),
        SB.look("lake_e", (13.0, 18.0, 3.4), (0.4, 4.0, 2.4), 32.0),
        SB.look("hood", (3.2, 13.6, 1.7), (-0.6, 6.6, 2.7), 24.0),
        SB.look("corner", (8.6, -11.4, 1.7), (3.4, -6.2, 1.9), 35.0)),
        figures=((3.4, -8.6), (3.6, 10.9)))


if __name__ == "__main__":
    BUILD.main(build_all, facts)
