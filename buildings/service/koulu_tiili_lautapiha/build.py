# SPDX-License-Identifier: GPL-3.0-or-later

"""Deterministic rebuild of koulu_tiili_lautapiha, all four LOD tiers.

    python3 facade_atlas.py export                 # the textures, first
    blender --background source.blend --python build.py

A modern Finnish town school: two storeys of light brick toward the street,
upright boards toward the yard, one low slope over both that runs 3 m out over
the yard on slim columns, and a two-storey glazed lobby through the building a
third of the way along.

Walls, recessed openings, soffits and roof are one closed solid, meshed
directly as planar faces that share their corners (mill_build.Shell). Whatever
hangs on it or stands by it (canopy, columns, downpipes, sign, clock, roof
housings, wall ladder) is a closed solid of its own a little clear of it, so
nothing needs a boolean and no face is buried. Every number shared with the
atlas comes from facade_atlas.py.

Build frame: x as exported, y = -z (the street is at -Y).
"""

import importlib
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import facade_atlas as L  # noqa: E402
importlib.reload(L)       # an interactive session must not keep a stale layout

sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "scripts"))
import asset_build  # noqa: E402
import door_floor as DF  # noqa: E402
import downpipes as DP  # noqa: E402
import mill_build as MB  # noqa: E402
import model_facts  # noqa: E402
import roof_safety as RS  # noqa: E402
import shell_build as SB  # noqa: E402
from shell_build import overlap, rect_poly  # noqa: E402

asset_build.check_toolchain()
BUILD = asset_build.Asset(L.ASSET, HERE, L.VARIANTS, L.DEFAULT_VARIANT, tint=L.LIT_FACTOR)
KIT = MB.Kit(L.ATLAS, {k: r + (L.DENSITY.get(k, L.PPM),) for k, r in L.ITEMS.items()}, L.PATCHES)
P = KIT.P
PPM = L.PPM
GAP = 0.02                       # what stands clear of what
FOOT = 0.005                     # and what stands on the roof, so that no light shows under it
FLAT_FROM = 2                    # from here the windows and the exit door lie flush

# ------------------------------------------------------------------- massing
X0, X1, Y0, Y1 = -L.LONG / 2, L.LONG / 2, -L.DEEP / 2, L.DEEP / 2
RING = [(X0, Y0), (X1, Y0), (X1, Y1), (X0, Y1)]
WALLS = {name: (RING[k], RING[(k + 1) % 4])
         for k, name in enumerate(("street", "east", "yard", "west"))}
FR = {name: SB.Frame(*w) for name, w in WALLS.items()}
RX0, RX1, RY0, RY1 = X0 - L.RAKE, X1 + L.RAKE, Y0 - L.EAVE_OUT, Y1 + L.YARD_OUT

LOBBY_X = 8.0                    # its middle: a third of the length from the +X end
LOBBY_S = {"street": LOBBY_X - X0 - 4.0, "yard": X1 - LOBBY_X - 4.0}
EXIT_S = 6.20                    # the exit along the west gable, its middle
A4, A3, AH = (L.OPENINGS[k][0] for k in ("room4", "room3", "hall"))
G, H, U = L.SILL, L.SILL_HALL, L.SILL_UP
# along each wall from its left end as seen from outside: kind, left side, sill
WINDOWS = {
    "street": [("room3", 1.90, G), ("room4", 11.30, G), ("room3", 18.70, G), ("hall", 39.20, H),
               ("room4", 1.90, U), ("room4", 11.30, U), ("room4", 20.30, U), ("room4", 39.20, U)],
    "east": [("hall", 1.90, H), ("room4", 1.90, U)],
    # each in a bay between two of the yard's columns
    "yard": [("hall", 5.00, H), ("hall", 21.00, H), ("hall", 29.00, H), ("room4", 37.30, G),
             ("room4", 5.00, U), ("room4", 21.60, U), ("room4", 29.00, U), ("room4", 37.30, U)],
    "west": [("room3", 9.60, G), ("room3", 9.60, U)],
}
REVEAL = {"street": 0.18, "east": 0.18, "west": 0.18, "yard": 0.12}

# ------------------------------------------------------- what stands clear of it
CANOPY = (27.20, 37.20, 2.90, 3.20)              # along the street wall: s0, s1, z0, z1
CANOPY_OUT = 3.00                                # as far as the yard's roof, so the plan is even
COLUMN_X = (-20.0, -12.0, -4.0, 4.0, 12.0, 20.0)
COLUMN_Y, COLUMN_R = 10.20, 0.11
SIGN_S, SIGN_Z, SIGN_T = 23.45, 3.35, 0.12          # over the canopy's top, under the sill
CLOCK_S, CLOCK_Z, CLOCK_T = 26.90, 5.45, 0.10
PLANT = ((-13.0, -7.0, 1.5, 4.5, 1.35), (13.5, 16.5, 2.0, 4.5, 1.15))    # x0, x1, y0, y1, height
COWLS = ((-1.5, 3.2, 0.20), (0.2, 3.2, 0.16), (19.0, 3.0, 0.20))
COWL_H = 0.70


def under(y):
    """The soffit's height at *y*."""
    return L.Z_EAVE + L.TAN * (y - Y0)


def sheet(y):
    """The roof's top at *y*."""
    return under(y) + L.ROOF_T


PIPES = [DP.Pipe(*WALLS["street"], s, lambda out: L.Z_EAVE - out * L.TAN - DP.BURY - GAP,
                 outlet=DP.outlet(L.EAVE_OUT)) for s in (0.45, 17.60, 38.10, 47.55)]
LADDER_S = 2.40                  # from the yard corner along the west gable
_y = Y1 - LADDER_S
LADDER = RS.WallLadder(RS.Eave(*WALLS["west"], under(_y - RS.HALF), L.RAKE, sheet(_y + RS.HALF), 0.0),
                       LADDER_S, lean=True)
CAGE = RS.Cage(LADDER)


# ================================================================ UV mappings
def uv_brick(fr, off, k):
    """Brick at 64 px/m, whole bricks off its neighbour. Stretch *k*: 0 from
    the ground to Z1, 1 to Z2, 2 above; 1 and 2 start again at BRICK_UP."""
    z0, row = ((0.0, 0.0), (L.Z1, L.BRICK_UP), (L.Z2, L.BRICK_UP))[k]
    u0 = (off + (0.0, 5.25, 2.75)[k]) * PPM
    return lambda co: (u0 + fr.s_of(co) * PPM, L.BRICK_Y0 + row + (co.z - z0) * PPM)


def uv_board(fr, off=0.0):
    return lambda co: (off * PPM + fr.s_of(co) * PPM, L.BOARD_Y0 + co.z * L.BOARD_PPM)


def uv_soffit(co):
    """Boards along the slope, on the band's plain middle rows."""
    return (co.x * PPM, L.BOARD_Y0 + 90.0 + (co.y - RY0) / L.SLOPE_Y * 80.0)


def uv_roof(co):
    return (co.x * PPM, L.ROOF_Y0 + (co.y - RY0) / L.SLOPE_Y * L.ROOF_H)


def uv_edge(axis, row, base):
    """A sheet edge: U along plan *axis*, V up from *base*(co)."""
    return lambda co: (co[axis] * PPM, row + (co.z - base(co)) * PPM)


# ================================================================ the shell
def inset(S, fr, rect, depth, back, cheeks):
    """Opening *rect* closed *depth* behind wall *fr*: *cheeks* are the UVs of
    its foot, right side, head and left side."""
    s0, s1, z0, z1 = rect
    for s, fn in ((s1, cheeks[1]), (s0, cheeks[3])):
        S.add(lambda d, z, s=s: fr.P(s, z, -d), rect_poly((0.0, depth, z0, z1)), fn)
    for z, fn in ((z0, cheeks[0]), (z1, cheeks[2])):
        S.add(lambda s, d, z=z: fr.P(s, z, -d), rect_poly((s0, s1, 0.0, depth)), fn)
    S.add(lambda s, z: fr.P(s, z, -depth), rect_poly(rect), back)


def at_grade(S, fr, rect, depth, back, cheeks, floor):
    """The same for an opening on the ground: its slab's nosing on the wall
    plane, the slab's top as its foot."""
    s0, s1, z0, z1 = rect
    fn = DF.uv(fr, floor, s0, z0)
    S.rect(fr.P, s0, s1, z0, z0 + DF.T, fn)
    inset(S, fr, (s0, s1, z0 + DF.T, z1), depth, back, [fn] + list(cheeks))


def lobby_rect(name):
    s = LOBBY_S[name]
    return (s, s + L.OPENINGS["lobby"][0], 0.0, L.OPENINGS["lobby"][1])


def exit_rect():
    w, h = L.OPENINGS["exit"]
    return (EXIT_S - w / 2, EXIT_S + w / 2, 0.0, h)


def window_rects(name):
    return [(k, (s, s + L.OPENINGS[k][0], z, z + L.OPENINGS[k][1])) for k, s, z in WINDOWS[name]]


def windows(S, name, level):
    """The wall's windows; returns their outlines, the wall's holes."""
    fr, holes = FR[name], []
    for kind, r in window_rects(name):
        fn = KIT.region(fr, kind, r[0], r[2])
        holes.append(r)
        if level >= FLAT_FROM:
            S.rect(fr.P, *r, fn)
        else:
            inset(S, fr, r, REVEAL[name], fn, [P("sill")] + [P("frame")] * 3)
    return holes


def lobby(S, name):
    """The glazed lobby in its board-lined recess, on every tier."""
    fr, r = FR[name], lobby_rect(name)
    side = lambda co: (fr.out_of(co) * PPM, L.BOARD_Y0 + co.z * L.BOARD_PPM)          # noqa: E731
    head = lambda co: (fr.s_of(co) * PPM, L.BOARD_Y0 + 110.0 + fr.out_of(co) * L.BOARD_PPM)  # noqa: E731
    at_grade(S, fr, r, L.LOBBY_D[name], KIT.region(fr, "lobby", r[0], 0.0), [side, head, side],
             L.FLOORS[name])
    return r


def brick(S, fr, outline, holes, off, beside=None):
    """A brick wall from its *outline*'s top corners [(s, z), ...] walked from
    the left, cut on the bed joints where the band starts again. *holes* lie
    each within one stretch. *beside*: a neighbour's corner (s, z) on one
    side, given exactly because window heads line up with it."""
    cuts = [0.0, L.Z1, L.Z2]
    for k, lo in enumerate(cuts):
        hi = cuts[k + 1] if k < 2 else 99.0
        top = [(s, min(z, hi)) for s, z in outline if z > lo]
        for (a, za), (b, zb) in zip(outline, outline[1:]):
            top += [(a + (q - za) * (b - a) / (zb - za), q) for q in (lo, hi)
                    if min(za, zb) < q < max(za, zb)]
        if not top:
            continue
        top = SB.dedupe(sorted(top))
        foot = [(s, lo) for s, z in (outline[0], outline[-1]) if z > lo]
        poly = foot + top[::-1]
        poly = SB.dedupe(poly)
        if beside and lo < beside[1] < hi:
            i = next(i for i, (p, q) in enumerate(SB.edges(poly))
                     if p[0] == q[0] == beside[0] and min(p[1], q[1]) < beside[1] < max(p[1], q[1]))
            poly.insert(i + 1, beside)
        S.add(fr.P, poly, uv_brick(fr, off, k),
              [rect_poly(r) for r in holes if lo - 1e-6 <= r[2] < hi])


def shell(level):
    S = MB.Shell()
    # the street: brick either side of the lobby, boards over it
    fr, z = FR["street"], L.Z_EAVE
    a, b, _z, head = lobby(S, "street")
    holes = windows(S, "street", level)
    for s0, s1, corner in ((0.0, a, a), (b, L.LONG, b)):
        brick(S, fr, [(s0, z), (s1, z)], [r for r in holes if s0 <= r[0] < s1], 0.0, (corner, head))
    S.rect(fr.P, a, b, head, z, uv_board(fr))
    # the yard: boards all the way, the lobby cut from them
    fr, z = FR["yard"], L.Z_YARD
    r = lobby(S, "yard")
    S.add(fr.P, [(0.0, 0.0)] + DF.notch(r) + [(L.LONG, 0.0), (L.LONG, z), (0.0, z)], uv_board(fr),
          [rect_poly(q) for q in windows(S, "yard", level)])
    # the gables
    fr = FR["east"]
    brick(S, fr, [(0.0, L.Z_EAVE), (L.DEEP, L.Z_YARD)], windows(S, "east", level), 3.0)
    fr = FR["west"]
    holes = windows(S, "west", level)
    r = exit_rect()
    fn = KIT.region(fr, "exit", r[0], 0.0)
    if level >= FLAT_FROM:
        S.rect(fr.P, *r, fn)
        gap = rect_poly(r)
        gap = [gap[0], gap[3], gap[2], gap[1]]
    else:
        at_grade(S, fr, r, L.EXIT_D, fn, [P("frame")] * 3, L.FLOORS["exit"])
        gap = DF.notch(r)
    S.add(fr.P, [(0.0, 0.0)] + gap + [(L.DEEP, 0.0), (L.DEEP, L.Z1), (0.0, L.Z1)],
          uv_brick(fr, 7.0, 0), [rect_poly(q) for q in holes if q[2] < L.Z1])
    upper = MB.Shell()
    brick(upper, fr, [(0.0, L.Z_YARD), (L.DEEP, L.Z_EAVE)], [q for q in holes if q[2] >= L.Z1], 7.0)
    S.faces += upper.faces[1:]
    # the roof: soffit round the walls, four edges, the sheet
    out = rect_poly((RX0, RX1, RY0, RY1))
    S.add(lambda x, y: (x, y, under(y)), out, uv_soffit, [RING])
    S.add(lambda x, y: (x, y, sheet(y)), out, uv_roof)
    for y, row in ((RY0, L.GUTTER_Y0), (RY1, L.FASCIA_Y0)):
        S.rect(lambda x, z, y=y: (x, y, z), RX0, RX1, under(y), sheet(y),
               uv_edge(0, row, lambda co, y=y: under(y)))
    for x in (RX0, RX1):
        S.add(lambda y, z, x=x: (x, y, z), [(RY0, under(RY0)), (RY1, under(RY1)), (RY1, sheet(RY1)),
                                            (RY0, sheet(RY0))],
              uv_edge(1, L.FASCIA_Y0, lambda co: under(co.y)))
    S.add(lambda x, y: (x, y, 0.0), RING, P("blank"))
    return S.build(KIT.builder())


# ==================================================================== the rest
def canopy():
    """A thin flat slab, its middle running into the lobby's recess to the
    glass."""
    s0, s1, z0, z1 = CANOPY
    a, b = lobby_rect("street")[:2]
    y, back = Y0 - GAP, Y0 + L.LOBBY_D["street"] - GAP
    front, x0, x1, a, b = Y0 - CANOPY_OUT, X0 + s0, X0 + s1, X0 + a + GAP, X0 + b - GAP
    ring = [(x0, front), (x1, front), (x1, y), (b, y), (b, back), (a, back), (a, y), (x0, y)]
    B = KIT.builder()
    along, across = (uv_edge(k, L.FASCIA_Y0 + 4.0, lambda co: z0) for k in (0, 1))
    soffit = lambda co: (co.x * PPM, L.BOARD_Y0 + 100.0 + (co.y - Y0) * 20.0)  # noqa: E731
    for i, (p, q) in enumerate(SB.edges(ring)):
        B.face([(*p, z0), (*q, z0), (*q, z1), (*p, z1)], across if i % 2 else along)
    # the slab and its tongue apart, so that no triangle spans the inner corners
    for flat in (ring[:4] + ring[6:], ring[3:7]):
        B.face([(*p, z1) for p in flat], P("canopy_top"))
        B.face([(*p, z0) for p in reversed(flat)], soffit)
    return B


def columns(level):
    n = (10, 8, 5, 3)[level]
    r = MB.true_r(COLUMN_R, n)
    return [SB.prism(KIT.builder(), SB.circle(x, COLUMN_Y, r, n), 0.0, under(COLUMN_Y - r) - 0.005,
                     P("column"), P("column"), P("blank")) for x in COLUMN_X]


def on_street(s):
    return X0 + s


def sign():
    x, y, w, h = L.SIGN
    x0 = on_street(SIGN_S)
    face = lambda co: (x + (co.x - x0) * PPM, y + (co.z - SIGN_Z) * PPM)       # noqa: E731
    side = P("sign_side")
    return SB.box(KIT.builder(), x0, x0 + L.SIGN_W, Y0 - GAP - SIGN_T, Y0 - GAP, SIGN_Z,
                  SIGN_Z + L.SIGN_H, [face, side, side, side], side, side)


def clock(level):
    x, y, w, _h = L.CLOCK
    cx, n, r = on_street(CLOCK_S), (28, 16, 10, 6)[level], L.CLOCK_R
    face = lambda co: (x + w / 2 + (co.x - cx) * PPM, y + w / 2 + (co.z - CLOCK_Z) * PPM)   # noqa: E731
    return KIT.extrude(SB.circle(cx, CLOCK_Z, r, n), lambda a, b, d: (a, Y0 - GAP - CLOCK_T * d, b),
                       1.0, 0.0, P("clock_side"), face, P("blank"))


def housing(x0, x1, y0, y1, h):
    """A low plant housing standing just clear of the slope, louvred round."""
    x, y, w, v = L.LOUVRE
    B = KIT.builder()
    zt = sheet(y1) + h
    foot = lambda p: (*p, sheet(p[1]) + FOOT)                                  # noqa: E731
    ring = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    for k, (p, q) in enumerate(SB.edges(ring)):
        n = max(abs(q[0] - p[0]), abs(q[1] - p[1]))
        i, a = (0, x0) if k % 2 == 0 else (1, y0)
        B.face([foot(p), foot(q), (*q, zt), (*p, zt)],
               lambda co, i=i, a=a, n=n: (x + (co[i] - a) / n * w, y + v - (zt - co.z) / (h + 0.3) * v))
    B.face([(*p, zt) for p in ring], P("plant_top"))
    B.face([foot(p) for p in reversed(ring)], P("blank"))
    return B


def cowl(x, y, r, level):
    """A ventilation cowl; from afar one square stub of about its outline."""
    n = (12, 8, 5, 4)[level]
    z = sheet(y + r) + FOOT
    if level == 3:
        return [SB.prism(KIT.builder(), SB.circle(x, y, 1.45 * r, n), z + 0.02, z + COWL_H + 0.04,
                         P("cowl"), P("cowl_top"), P("blank"))]
    return [SB.prism(KIT.builder(), SB.circle(x, y, r, n), z, z + COWL_H - 0.16, P("cowl"), P("blank"),
                     P("blank")),
            SB.prism(KIT.builder(), SB.circle(x, y, 1.45 * r, n), z + COWL_H - 0.14, z + COWL_H + 0.04,
                     P("cowl"), P("cowl_top"), P("cowl"))]


def build_lod(level):
    parts = [shell(level), canopy(), sign(), clock(level)] + columns(level)
    parts += [housing(*p) for p in PLANT]
    parts += [B for c in COWLS for B in cowl(*c, level)]
    sides, bent = DP.MODES[level]
    parts += [B for B, _n in DP.solids(PIPES, sides, bent, L.PIPE_STRIP, L.ATLAS)]
    kit = RS.solids([LADDER, CAGE], level, RS.Paint(L.ATLAS, strip=L.PIPE_STRIP), extents=True)
    return MB.assemble("{}_LOD{}".format(L.ASSET, level), parts, kit)


# ===================================================================== checks
def check_layout():
    """The constraints that are invisible in the numbers and plain once
    rendered; a list of what is wrong."""
    bad = []
    for name in WALLS:
        rects = window_rects(name)
        if name in LOBBY_S:
            rects.append(("lobby", lobby_rect(name)))
        if name == "west":
            rects.append(("exit", exit_rect()))
        for i, (k, r) in enumerate(rects):
            if r[0] < 0.6 or r[1] > FR[name].L - 0.6:
                bad.append("%s's %s is at a corner" % (name, k))
            if name != "yard" and k != "lobby" and r[2] < L.Z1 < r[3]:
                bad.append("%s's %s crosses the brick's cut" % (name, k))
            bad += ["%s's %s and %s crowd each other" % (name, k, j) for j, q in rects[i + 1:]
                    if overlap(r, q, 0.5)]
    for name in LOBBY_S:
        bad += DF.problems(L.FLOORS[name], "the %s lobby" % name, lobby_rect(name), L.LOBBY_D[name])
    bad += DF.problems(L.FLOORS["exit"], "the exit", exit_rect(), L.EXIT_D)
    street = window_rects("street") + [("lobby", lobby_rect("street"))]
    signs = {"sign": (SIGN_S, SIGN_S + L.SIGN_W, SIGN_Z, SIGN_Z + L.SIGN_H), "canopy": CANOPY,
             "clock": (CLOCK_S - L.CLOCK_R, CLOCK_S + L.CLOCK_R, CLOCK_Z - L.CLOCK_R,
                       CLOCK_Z + L.CLOCK_R)}
    for n, r in signs.items():
        bad += ["the %s crowds the %s" % (n, m) for m, q in street + list(signs.items())
                if m != n and (n, m) != ("canopy", "lobby") and overlap(r, q, 0.2)]
    spans = [(k, r[0], r[1]) for k, r in street + list(signs.items())]
    for i, p in enumerate(PIPES):
        bad += DP.problems(p, "downpipe %d" % i, spans)
    west = [(k, r[0], r[1]) for k, r in window_rects("west") + [("exit", exit_rect())]]
    bad += RS.problems(LADDER, "the wall ladder", west) + RS.problems(CAGE, "its cage", west)
    lobby_x = [X0 + v for v in lobby_rect("street")[:2]]
    if [x for x in COLUMN_X if lobby_x[0] < x < lobby_x[1]]:
        bad.append("a column stands before the lobby")
    bad += ["the column at %.1f crosses the yard's %s" % (x, k) for x in COLUMN_X
            for k, r in window_rects("yard") if r[0] - 0.5 < X1 - x < r[1] + 0.5]
    return bad


def build_all():
    return BUILD.build_all(check_layout, build_lod)


# ====================================================================== facts
def facts():
    """The sidecar's per-asset half, in the build frame."""
    door = model_facts.wall_door
    area = L.LONG * L.DEEP
    return {
        "hero": False, "dwellings": 0, "footprint": RING,
        "storeys": [(0.0, area), (L.FLOOR_1, area)],
        "doors": [door("main", "entrance", *WALLS["street"], LOBBY_S["street"] + 4.0, 0.0, *L.LEAF,
                       main=True),
                  door("yard", "entrance", *WALLS["yard"], LOBBY_S["yard"] + 4.0, 0.0, *L.LEAF),
                  door("exit", "service", *WALLS["west"], EXIT_S, 0.0, *L.EXIT_LEAF)],
    }


if __name__ == "__main__":
    BUILD.main(build_all, facts)
