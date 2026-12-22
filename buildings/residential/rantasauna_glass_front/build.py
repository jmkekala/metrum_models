# SPDX-License-Identifier: GPL-3.0-or-later

"""Deterministic rebuild of rantasauna_glass_front, all four LOD tiers.

    python3 facade_atlas.py export                  # the textures, first
    blender --background source.blend --python build.py

The shore sauna of huvila_glass_gable, a composite of the 2010s and 2020s: a
low volume of smooth dark logs with flush corners under one thin sheet plane
that rises toward the water. The lake side (+Y) is the show side: the lounge
stands forward behind a wall of glass, and beside it the sauna and washroom
sit back behind a terrace cut into the plan, under the same roof, its
underside boarded in timber. An open deck runs along the whole front.

The build frame has its origin at the centre of the wall plan, terrace
included; asset_build moves every tier onto LOD0's plan centre, which the
deck, its step and the wall ladder on the west side shift.

The body is one ring of six walls closed by a floor and a lid in the roof. The
roof, flues, decks, step, posts, beam and downpipe join it in one exact union;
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
import downpipes as DP  # noqa: E402
import log_cabin  # noqa: E402
import model_facts  # noqa: E402
import roof_safety as RS  # noqa: E402
import shell_build as SB  # noqa: E402

asset_build.check_toolchain()
S = L.SHEET
BUILD = asset_build.Asset(L.ASSET, HERE, S.variants, S.default, tint=(1.0, 0.80, 0.56))
K = log_cabin.Kit(S)
TAN, under, roof_top = L.TAN, L.under, L.roof_top

# =============================================================== massing
X0, X1 = -4.50, 4.50
Y_F, Y_L = L.Y_F, L.Y_L          # the street wall; the lounge's front
X_M, Y_M = 0.80, 0.40            # the terrace's corner: the lounge's side, the
                                 # wall set back 1.9 m behind the terrace
INTO = 0.08                      # walls run this far up into the roof

WALLS = {"street": ((X0, Y_F), (X1, Y_F)), "east": ((X1, Y_F), (X1, Y_L)),
         "front": ((X1, Y_L), (X_M, Y_L)), "return": ((X_M, Y_L), (X_M, Y_M)),
         "back": ((X_M, Y_M), (X0, Y_M)), "west": ((X0, Y_M), (X0, Y_F))}
OUTER = {"street": (0, 1), "east": (0, 1), "front": (0, 1), "return": (0,), "back": (1,),
         "west": (0, 1)}         # which of a wall's ends are outer corners
DOOR_X = -0.45
# (opening, plan coordinate of its centre along the wall, sill)
ITEMS = {
    "street": [("win_strip", -2.60, L.Z_FLOOR + 1.60), ("win_tall", 2.60, L.Z_FLOOR + 0.10)],
    "east": [("win_tall", -0.10, L.Z_FLOOR + 0.10)],
    "front": [("glass_lounge", 2.65, L.Z_FLOOR)],
    "return": [("glass_return", 1.35, L.Z_FLOOR)],
    "back": [("door_terrace", DOOR_X, L.Z_FLOOR), ("glass_sauna", -2.78, L.Z_FLOOR + 0.20)],
}

SLAB = 0.14                      # the decking on its joists
DECK_Y = Y_L + 1.20              # the open deck's edge
STEP_X, STEP = (-3.60, 0.00), 0.40
POST = 0.14
POSTS = (X0, -1.70)              # their west faces, under the lake edge's beam
BEAM_Z = 3.30, under(Y_L) + 0.03

# x, y, top: the sauna's stove and the lounge's
FLUES = [(-3.40, -1.25, 4.50), (3.55, -0.95, 4.50)]
FLUE_DEPTH, FLUE_SIDES = 0.95, (10, 8, 6, 4)

# ==================================================== ladder and rainwater
# 7 degrees is 1:8.14, under 1:8: the wall ladder alone serves the flues. It
# stands on the blank west wall and passes outside the roof's side edge.
LADDER_Y = -1.40
SIDE_W = RS.Eave(*WALLS["west"], under(LADDER_Y - RS.HALF), L.SIDE_OUT, roof_top(LADDER_Y), 0.0)
LADDER = RS.WallLadder(SIDE_W, Y_M - LADDER_Y, lean=True)
# the street eave's gutter empties at its east corner
PIPES = [DP.eave_pipe(*WALLS["street"], X1 - X0 - 0.42, under(Y_F), TAN, L.STREET_OUT)]
FAR_PIPES = [DP.Pipe(p.p0, p.p0 + p.t * p.length, p.s,
                     lambda out: under(Y_F) - 0.20 * TAN - DP.BURY - 0.005) for p in PIPES]

# ================================================================= tiers
ITEM_MODES = ("ring", "ring", "ring", "flush")
FAR = 3                          # from here on lean posts and pipe, one-piece decking


# ================================================================== parts
def body(mode):
    """The rooms' one wall ring round the terrace's notch, a painted board on
    both walls of every outer corner."""
    B, zb = K.builder(), S.ends_z0
    for name, (p0, p1) in WALLS.items():
        fr = SB.InwardFrame(p0, p1)

        def top(s, fr=fr):
            return under(fr.xy(s)[1]) + INTO
        w, outer = S.corner, OUTER[name]
        left = K.corner_board(B, fr, 0, zb, (top(0.0), top(w))) if 0 in outer else None
        right = K.corner_board(B, fr, 1, zb, (top(fr.L - w), top(fr.L))) if 1 in outer else None
        outline = [(0.0, 0.0), (fr.L, 0.0)]
        outline += [(fr.L, zb)] + right if right else [(fr.L, top(fr.L))]
        outline += left[::-1] + [(0.0, zb)] if left else [(0.0, top(0.0))]
        holes = [K.opening(B, fr, n, fr.s_at(at), z, mode) for n, at, z in ITEMS.get(name, ())]
        SB.fill_region(B, fr, outline, holes, K.uv_logs(fr))
    SB.close_solid(B, K.patch("blank"))
    return B


def roof():
    """One thin plane rising to the lake: sheet, the gutter's board on the
    street eave, plain boards on the other edges, timber underneath, cut
    across into strips the PINE band covers."""
    B, p, t = K.builder(), S.ppm, L.ROOF_T
    a, b = X0 - L.SIDE_OUT, X1 + L.SIDE_OUT
    y0, y1 = Y_F - L.STREET_OUT, Y_L + L.LAKE_OUT
    slope = (1.0 + TAN * TAN) ** 0.5
    n = 5
    cuts = [y0 + (y1 - y0) * k / n for k in range(n + 1)]

    def sheet(co):
        return ((co.x + 32.0) * p, S.ROOF_Y0 + (co.y - y0) * slope * S.roof_ppm)

    def edge(band, along):
        return lambda co: ((getattr(co, along) + 32.0) * p, band + (co.z - under(co.y)) * p)
    B.face([(a, y0, under(y0) + t), (b, y0, under(y0) + t), (b, y1, under(y1) + t),
            (a, y1, under(y1) + t)], sheet)
    B.face([(a, y0, under(y0)), (b, y0, under(y0)), (b, y0, under(y0) + t),
            (a, y0, under(y0) + t)], edge(S.EAVE_Y0, "x"))
    B.face([(b, y1, under(y1)), (a, y1, under(y1)), (a, y1, under(y1) + t),
            (b, y1, under(y1) + t)], edge(S.TRIM_Y0, "x"))
    B.face([(b, y, under(y)) for y in cuts] + [(b, y1, under(y1) + t), (b, y0, under(y0) + t)],
           edge(S.TRIM_Y0, "y"))
    B.face([(a, y, under(y)) for y in reversed(cuts)]
           + [(a, y0, under(y0) + t), (a, y1, under(y1) + t)], edge(S.TRIM_Y0, "y"))
    for k, (c, d) in enumerate(zip(cuts, cuts[1:])):
        fn = K.uv_band(S.PINE_Y0, "x", "y", c)
        B.face([(a, d, under(d)), (b, d, under(d)), (b, c, under(c)), (a, c, under(c))],
               lambda co, k=k, fn=fn: (fn(co)[0] + 331.0 * k, fn(co)[1]))
    return B


def decks(level):
    """The terrace's floor, the open deck along the front and its tread."""
    z, far = L.Z_FLOOR, level >= FAR
    out = K.deck_slab(X0, X_M, Y_M, Y_L, z - SLAB, z, coarse=far)
    out += K.deck_slab(X0, X1, Y_L, DECK_Y, z - SLAB, z, back=-0.30, coarse=far)
    edge = K.uv_band(S.DECK_Y0 + 8.4, "x", "z", 0.05)
    out.append(K.box(STEP_X + (DECK_Y - 0.05, DECK_Y + STEP), 0.0, z / 2, edge,
                     K.uv_band(S.DECK_Y0, "x", "y", DECK_Y)))
    return out


def posts(level):
    """The two posts under the lake edge's beam; the far ones stop just short
    of floor and beam, so they cut neither."""
    d = -0.004 if level >= FAR else 0.05
    return [K.plank((x, Y_L - POST, L.Z_FLOOR - d), (x + POST, Y_L, BEAM_Z[0] + d), 2)
            for x in POSTS]


def build_lod(level):
    paint = RS.Paint(S.size, strip=S.PIPE_STRIP)
    solids = [roof(), K.plank((X0, Y_L - POST, BEAM_Z[0]), (X_M + 0.05, Y_L, BEAM_Z[1]), 0)]
    solids += [K.round_flue(x, y, L.FLUE_R, L.FLUE_R - 0.03, under(y) + 0.04, z, FLUE_DEPTH,
                            FLUE_SIDES[level]) for x, y, z in FLUES]
    solids += decks(level)
    loose = RS.solids([LADDER], level, paint, extents=True)
    pipes = DP.solids(PIPES if level < FAR else FAR_PIPES, *DP.MODES[level], S.PIPE_STRIP, S.size)
    if level < FAR:
        solids += posts(level) + [b for b, _n in pipes]
    else:
        loose += [(B, "tmp_post") for B in posts(level)] + pipes
    return K.tier(body(ITEM_MODES[level]), solids, loose, level)


# ================================================================ checks
def check_layout():
    p, spans = [], {}
    for name, items in ITEMS.items():
        fr = SB.InwardFrame(*WALLS[name])
        rects = [(n, K.rects(n, fr.s_at(at), z)[0]) for n, at, z in items]
        spans[name] = [(n, r[0], r[1]) for n, r in rects]
        for n, r in rects:
            low = min(under(fr.xy(s)[1]) for s in r[:2])
            if r[0] < S.corner + 0.05 or r[1] > fr.L - S.corner - 0.05 or r[3] > low - 0.25:
                p.append("%s: %s leaves its wall" % (name, n))
        for i in range(len(rects)):
            for j in range(i + 1, len(rects)):
                if SB.overlap(rects[i][1], rects[j][1], 0.20):
                    p.append("%s: %s and %s crowd each other" % (name, rects[i][0], rects[j][0]))
    p += DP.problems(PIPES[0], "the street pipe", spans["street"])
    p += RS.problems(LADDER, "the wall ladder", [])
    for _x, y, z in FLUES:
        if z - FLUE_DEPTH < roof_top(y + L.FLUE_R) + 0.01:
            p.append("a flue's floor is down in the roof")
    if not (STEP_X[0] < DOOR_X - 0.45 and DOOR_X + 0.45 <= STEP_X[1]):
        p.append("the step misses the door")
    if any(DOOR_X - 0.45 < x + POST and x < DOOR_X + 0.45 for x in POSTS):
        p.append("a post stands before the door")
    if TAN > 1.0 / 8.0:
        p.append("the roof is steeper than 1:8 and needs a roof ladder")
    return p


def build_all():
    return BUILD.build_all(check_layout, build_lod)


# ================================================================= facts
def facts():
    """The sidecar's per-asset half, in the build frame. The footprint is the
    log rooms; the terrace in the notch and the deck lie outside it."""
    b, r = WALLS["back"], WALLS["return"]
    lights = L.OPENINGS["glass_return"]["lights"]
    s0 = Y_L - ITEMS["return"][0][1] - sum(lights) / 2.0
    return {
        "hero": False,
        "dwellings": 0,
        "footprint": [p for p, _q in WALLS.values()],
        "storeys": [(L.Z_FLOOR, (X1 - X0) * (Y_L - Y_F) - (X_M - X0) * (Y_L - Y_M))],
        "doors": [
            model_facts.wall_door("terrace", "entrance", b[0], b[1], X_M - DOOR_X, L.Z_FLOOR,
                                  *L.OPENINGS["door_terrace"]["size"][:2], main=True),
            model_facts.wall_door("lounge", "service", r[0], r[1],
                                  s0 + lights[0] + lights[1] / 2.0, L.Z_FLOOR, 0.86, 2.13),
        ],
    }


# ============================================================== previews
def render_views(out_dir, level=0, res=(1400, 1000)):
    """Working views only, into review/: six standard ones, the rear aerial,
    and street, lake, terrace and corner from eye level."""
    return SB.render_views(BUILD, out_dir, level, res, views=(
        SB.AERIAL, SB.AERIAL_REAR, SB.look("street", (7.0, -10.5, 1.7), (0.0, 0.0, 1.8), 32.0),
        SB.look("lake", (3.0, 13.5, 1.7), (0.0, 0.8, 1.8), 32.0),
        SB.look("lake_w", (-9.0, 10.5, 2.4), (-0.2, 0.8, 1.8), 32.0),
        SB.look("terrace", (-2.8, 7.4, 1.7), (-0.6, 1.0, 1.7), 24.0),
        SB.look("corner", (8.2, -5.8, 1.7), (3.6, -1.2, 1.9), 35.0)),
        figures=((0.9, 4.3), (4.9, -3.4)))


if __name__ == "__main__":
    BUILD.main(build_all, facts)
