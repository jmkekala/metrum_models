# SPDX-License-Identifier: GPL-3.0-or-later

"""Deterministic rebuild of puhdistamon_konttori, all four LOD tiers.

    blender --background source.blend --python build.py

builds, exports, renders preview.png and variants.png, and writes the facts
sidecar; `-- facts` and `-- variants` after it do one thing alone. Bake the
textures first (python3 facade_atlas.py export): the UVs index into the
atlas, and the renders read it.

The office and control room of a wastewater plant of about 2020: a two-storey
flat-roofed house in upright boards on a concrete foot, a band of windows a
storey, a glazed porch under a canopy, and the control room as a sheet-clad
box standing out over the front right corner, glazed round it. Build frame: x
along the street front from its left end, y back from the canopy's edge, z up
(facade_atlas.py); asset_build moves the pivot to the plan's centre.

Construction. The house, the control room and the roof's edge are one closed
shell; everything else is a closed solid of its own, GAP apart from it
(mill_build). The coping sets the plan's sides, the canopy its front and the
wall ladder its rear, on every tier.
"""

import importlib
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import facade_atlas as L  # noqa: E402  (layout constants shared with the atlas)
importlib.reload(L)       # an interactive session must not keep a stale layout

sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "scripts"))
import asset_build  # noqa: E402
import door_floor as DF  # noqa: E402
import mill_build as MB  # noqa: E402
import model_facts  # noqa: E402
import roof_safety as RS  # noqa: E402
import shell_build as SB  # noqa: E402
from mill_build import GAP, Item, true_r  # noqa: E402
from shell_build import Frame  # noqa: E402

asset_build.check_toolchain()
BUILD = asset_build.Asset(L.ASSET, HERE, L.VARIANTS, L.DEFAULT_VARIANT, tint=L.LIT_FACTOR)
K = MB.Kit(L.ATLAS, L.R, L.PATCHES)
P = K.P
PAINT = RS.Paint(L.ATLAS, strip=L.PIPE_STRIP)

X0, XR, YF, YR, H, Z1 = L.X0, L.XR, L.YF, L.YR, L.H, L.Z1
BX, XB, BY, YB, ZB = L.BX, L.XB, L.BY, L.YB, L.ZB
RIM, ZR = 0.24, 6.65                            # the parapet's width inside the walls, the roof
PLAN = (16.0, 9.0)                              # the plan at most


def cut(level, i=None):
    """Whether opening *i*, or the control room's glass, stands back from the
    wall: all through LOD2; on LOD3 the porch, the bands and the control room."""
    return level < 3 or i is None or i.name.startswith(("entry", "band"))


# =================================================================== the house
class Porch(Item):
    """The entrance: its cheeks and ceiling are the wall's own boards, turned in."""

    def add(self, k, S, B, fr, deep):
        if not deep:
            return Item.add(self, k, S, B, fr, deep)
        a0, a1, b0, b1 = self.hole
        s0, s1, z0, z1 = self.rect
        fn = k.region(fr, self.name, a0, b0)
        S.add(fr.P, [(a0, b0)] + DF.notch(self.rect) + [(a1, b0), (a1, b1), (a0, b1)], fn)
        wall = L.wall_uv(0.0)
        turned = lambda co: wall(co[1], co[2])   # noqa: E731
        DF.recess(B, fr, self.rect, 0.0, -self.depth, None, [None, turned, P("board"), turned], self.floor)
        B.face([fr.P(s, z, -self.depth) for s, z in SB.rect_poly((s0, s1, z0 + DF.T, z1))], fn)


def item(name, s, z):
    return (Porch if name == "entry" else Item)(name, s, z, L.SIZES[name], L.DEPTH.get(name, L.WIN_D),
                                                L.CASES.get(name, L.CASE), name in L.DOORS, L.FLOORS.get(name))


FRAMES = {n: Frame(*w[:2]) for n, w in L.WALLS.items()}
ITEMS = {n: [item(*i) for i in w[3]] for n, w in L.WALLS.items()}
UPPER = [(X0, YF), (BX, YF), (BX, BY), (XB, BY), (XB, YB), (XR, YB), (XR, YR), (X0, YR)]  # over the box's underside


def offset(ring, e):
    """The square-cornered outline *ring*, anticlockwise, *e* further out."""
    out, n = [], len(ring)
    for i in range(n):
        (ax, ay), (bx, by), (cx, cy) = (ring[(i + k) % n] for k in (-1, 0, 1))
        p, q = (abs(bx - ax) + abs(by - ay)), (abs(cx - bx) + abs(cy - by))
        nx, ny = (by - ay) / p + (cy - by) / q, -(bx - ax) / p - (cx - bx) / q
        out.append((bx + nx * e, by + ny * e))
    return out


def wall(S, B, name, top, level):
    """Wall *name* with its openings: from its foot, open to the ground at its
    doors, and closed along *top*, points (s, z) from its far end back."""
    fr, off, items = FRAMES[name], L.WALLS[name][2], ITEMS[name]
    uv = L.wall_uv(off)
    line = [(0.0, 0.0)]
    for i in sorted((i for i in items if i.foot), key=lambda i: i.s):
        a0, a1, _b0, b1 = i.hole
        line += [(a0, 0.0), (a0, b1), (a1, b1), (a1, 0.0)]
    S.add(fr.P, line + [(fr.L, 0.0)] + top, lambda co: uv(fr.s_of(co), co.z),
          [SB.rect_poly(i.hole) for i in items if not i.foot])
    for i in items:
        i.add(K, S, B, fr, cut(level, i))


def upright(S, p, q, z0, z1, fn):
    """A level strip from plan point *p* to *q*."""
    S.add(lambda t, z: (p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t, z),
          [(0.0, z0), (1.0, z0), (1.0, z1), (0.0, z1)], fn)


def control_room(S, level):
    """The box over the corner: its two faces are pictures; the glass stands
    back from both and turns the corner between them."""
    front, side = Frame((BX, BY), (XB, BY)), Frame((XB, BY), (XB, YB))
    fu, su = K.region(front, "boxf", 0.0, ZB), K.region(side, "boxs", 0.0, ZB)
    g0, g1 = L.GLASS_Z
    a, b, d = L.GLASS_A, side.L - L.GLASS_A, L.GLASS_D
    if not cut(level):
        S.rect(front.P, 0.0, front.L, ZB, Z1, fu)
        S.rect(side.P, 0.0, side.L, ZB, Z1, su)
    else:
        W, D = front.L, side.L
        S.add(front.P, [(0.0, ZB), (W, ZB), (W, g0), (a, g0), (a, g1), (W, g1), (W, Z1), (0.0, Z1)], fu)
        S.add(side.P, [(0.0, ZB), (D, ZB), (D, Z1), (0.0, Z1), (0.0, g1), (b, g1), (b, g0), (0.0, g0)], su)
        kf, ks = (W - a) / (W - a - d), b / (b - d)     # each pane shows its whole picture
        x, y = L.R["boxf"][:2]
        u, v = L.R["boxs"][:2]
        S.rect(lambda s, z: (BX + s, BY + d, z), a, W - d, g0, g1,
               lambda co: (x + (a + (co[0] - BX - a) * kf) * L.PPM, y + (co[2] - ZB) * L.PPM))
        S.rect(lambda s, z: (XB - d, BY + s, z), d, b, g0, g1,
               lambda co: (u + (co[1] - BY - d) * ks * L.PPM, v + (co[2] - ZB) * L.PPM))
        ring = [(BX + a, BY), (XB, BY), (XB, BY + b), (XB - d, BY + b), (XB - d, BY + d), (BX + a, BY + d)]
        for z, fn in ((g0, "edge"), (g1, "soffit")):
            S.add(lambda p, q, z=z: (p, q, z), ring, P(fn))
        upright(S, ring[0], ring[5], g0, g1, P("reveal"))
        upright(S, ring[2], ring[3], g0, g1, P("reveal"))
    upright(S, (BX, YF), (BX, BY), ZB, Z1, P("clad"))
    upright(S, (XB, YB), (XR, YB), ZB, Z1, P("clad"))
    S.add(lambda p, q: (p, q, ZB), [(BX, BY), (XB, BY), (XB, YB), (XR, YB), (XR, YF), (BX, YF)], P("board"))


def house(level):
    """The house, the control room and the roof's edge as one solid."""
    S, B = MB.Shell(), K.builder()
    wall(S, B, "front", [(XR - X0, ZB), (BX - X0, ZB), (BX - X0, Z1), (0.0, Z1)], level)
    wall(S, B, "right", [(YR - YF, Z1), (YB - YF, Z1), (YB - YF, ZB), (0.0, ZB)], level)
    for n in ("rear", "left"):
        wall(S, B, n, [(FRAMES[n].L, Z1), (0.0, Z1)], level)
    control_room(S, level)
    outer, inner = offset(UPPER, L.EDGE), offset(UPPER, -RIM)
    S.add(lambda x, y: (x, y, Z1), outer, P("soffit"), [UPPER])
    S.add(lambda x, y: (x, y, H), outer, P("edge"), [inner])
    for p, q in SB.edges(outer):
        upright(S, p, q, Z1, H, P("edge"))
    for p, q in SB.edges(inner):
        upright(S, p, q, ZR, H, P("reveal"))
    S.add(lambda x, y: (x, y, ZR), inner, lambda co: (co[0] * L.FELT_U, L.FELT_Y0 + (co[1] - BY) * L.FELT_P))
    S.build(B)
    SB.close_solid(B, P("conc"), count=1)
    B.bm.normal_update()
    return B


# ================================================================ on the front
CANOPY = (5.10, 8.90, 2.66, 2.86)               # x, x, z, z: from the wall to the plan's front
BENCH = (10.9, 14.1, 0.36, 0.45)                # x, x, its front, its top: a board seat on a cast base
HOOPS = [1.15 + 0.80 * i for i in range(5)]     # the bicycle rack's, under the left band


def lamp_over(x, y0, y1, z):
    """A flat lamp over the back door, its face away from the wall."""
    return K.box(x - 0.25, x + 0.25, y0, y1, z, z + 0.12, [P("edge")] * 2 + [P("lamp"), P("edge")],
                 P("edge"), P("lamp"))


def front(level):
    """The canopy and its lamps, the bench under the control room, the
    bicycle rack, the lamp over the back door."""
    yb = YF - GAP
    x0, x1, z0, z1 = CANOPY
    x2, x3, y2, z2 = BENCH
    out = [K.box(x0, x1, 0.0, yb, z0, z1, P("edge"), P("edge"), P("board")),
           K.box(x2, x3, y2, yb, z2 - 0.08, z2, P("board"), P("board"), P("soffit")),
           K.box(x2 + 0.15, x3 - 0.15, y2 + 0.10, yb, 0.0, z2 - 0.08 - GAP, P("conc"), P("conc"), P("conc")),
           lamp_over(XR - ITEMS["rear"][2].s, YR + GAP, YR + 0.16, 2.36)]
    if level == 3:
        return out
    for x in (6.1, 7.9):
        out.append(K.box(x - 0.25, x + 0.25, 0.30, 0.50, z0 - 0.06, z0 - GAP, P("lamp"), P("edge"), P("lamp")))
    n = (8, 5, 3)[level]
    for x in HOOPS:
        out.append(K.pipe([(x, 0.12, 0.0), (x, 0.12, 0.78), (x, 0.80, 0.78), (x, 0.80, 0.0)],
                          true_r(0.025, n), n, P("rail"), smooth=level < 2))
    return out


# ================================================================= on the roof
PLANT = (4.3, 8.3, 4.5, 6.9, 1.25)              # the plant box: x, x, y, y, height
COWLS = [(2.2, 5.7), (12.6, 6.6)]


def plant(level):
    """The dark box: louvres all round, a flat cap standing out."""
    x0, x1, y0, y1, h = PLANT
    z0, z1 = ZR + GAP, ZR + h - 0.08
    u, v, w, _h, p = L.R["plant"]
    S = MB.Shell()
    for a, b in SB.edges([(x0, y0), (x1, y0), (x1, y1), (x0, y1)]):
        fr = Frame(a, b)
        n = max(1, int(round(fr.L / 2.0))) if level < 3 else 1
        m = fr.L / n
        for i in range(n):
            S.rect(fr.P, m * i, m * i + m, z0, z1,
                   lambda co, fr=fr, i=i, m=m: (u + (fr.s_of(co) / m - i) * w, v + (co.z - ZR) * p))
    for z, fn in ((z0, "conc"), (z1, "clad")):
        S.rect(lambda x, y, z=z: (x, y, z), x0, x1, y0, y1, P(fn))
    e = 0.08
    return [S.build(K.builder()),
            K.box(x0 - e, x1 + e, y0 - e, y1 + e, z1 + GAP, ZR + h, P("edge"), P("clad"), P("soffit"))]


def cowl(x, y, level):
    n = (12, 8, 6, 4)[level]
    r, c = true_r(0.20, n), true_r(0.34, n)
    z = ZR + GAP
    return K.turned(x, y, [(r, z), (r, z + 0.50), (c, z + 0.50), (c, z + 0.64), (0.4 * c, z + 0.74)], n,
                    [P("steeld"), P("soffit"), P("cab"), P("cab")], P("cab"), P("conc"), smooth=False)


def roof(level):
    return plant(level) + [cowl(x, y, level) for x, y in COWLS]


# =================================================================== the ladder
LADDER = RS.WallLadder(RS.Eave((XR, YR), (X0, YR), Z1, L.EDGE, H, 0.0), 4.7, lean=True)
KIT_MODES = ((1, True), (2, True), (4, False), (None, False))   # rungs and brackets; then bare rails


# ================================================================== assembly
def build_lod(level):
    groups = {"house": [house(level)], "front": front(level), "roof": roof(level)}
    kit = RS.solids([LADDER], level, PAINT, extents=True, modes=KIT_MODES)
    if os.environ.get("TRIS"):
        print("TRIS", level, {k: sum(len(f.verts) - 2 for B in v for f in B.bm.faces) for k, v in groups.items()},
              "ladder", sum(len(f.verts) - 2 for M, _n in kit for f in M.bm.faces))
    return MB.assemble("%s_LOD%d" % (L.ASSET, level), [B for v in groups.values() for B in v], kit)


# ==================================================================== checks
def check_layout():
    """What has to agree before any geometry is worth looking at."""
    bad = []
    for name, items in ITEMS.items():
        for i, o in enumerate(items):
            if o.floor:
                bad += DF.problems(o.floor, o.name, o.rect, o.depth)
            bad += ["%s: %s and %s are within 0.15 m" % (name, o.name, q.name)
                    for q in items[i + 1:] if SB.overlap(o.hole, q.hole, 0.15)]
            if o.name != "stair" and o.hole[2] < ZB < o.hole[3]:
                bad.append("%s: %s at %.1f crosses the storeys' line" % (name, o.name, o.s))
            if o.hole[0] < 0.4 or o.hole[1] > FRAMES[name].L - 0.4 or o.hole[3] > Z1 - 0.4:
                bad.append("%s: %s at %.1f crowds the wall's end" % (name, o.name, o.s))
    for name, box in (("front", (BX - X0, XR - X0, ZB, Z1)), ("right", (0.0, YB - YF, ZB, Z1))):
        bad += ["%s: %s runs into the control room" % (name, o.name)
                for o in ITEMS[name] if SB.overlap(o.hole, box, 0.15)]
    if CANOPY[1] > BX - 0.3 or CANOPY[2] < ITEMS["front"][0].hole[3]:
        bad.append("the canopy runs into the control room or the porch")
    bad += RS.problems(LADDER, "the ladder", [(i.name, *i.hole[:2]) for i in ITEMS["rear"]])
    if LADDER.length > RS.CAGE_LADDER + 1e-6:
        bad.append("the ladder is %.2f m and needs a cage" % LADDER.length)
    reach = YR + LADDER.standoff + RS.RAIL_D
    if not PLAN[1] - 0.2 <= reach <= PLAN[1] or XB + L.EDGE > PLAN[0] + 1e-9:
        bad.append("the plan is %.3f x %.3f" % (XB + L.EDGE, reach))
    return bad


def build_all():
    """Build every tier; the tier bookkeeping is asset_build's."""
    return BUILD.build_all(check_layout, build_lod)


# ===================================================================== facts
def facts():
    """The facts sidecar's per-asset half, in the build frame: two floors,
    the upper one out into the control room."""
    def door_(door_id, kind, name, i, s=None, size=None, main=False):
        return model_facts.wall_door(door_id, kind, *L.WALLS[name][:2], s or i.s, 0.0, *(size or i.size), main)
    t = 0.30
    l0, l1, head = L.LEAF
    entry = ITEMS["front"][0]
    inside = (XR - X0 - 2 * t) * (YR - YF - 2 * t)
    ring = offset(UPPER, -t)
    upper = sum(a[0] * b[1] - b[0] * a[1] for a, b in SB.edges(ring)) / 2
    return {
        "hero": False, "dwellings": 0,
        "footprint": [(X0, YF), (XR, YF), (XR, YR), (X0, YR)],
        "storeys": [(0.0, inside - L.ENTRY[0] * (L.ENTRY_D - t)), (L.FLOOR2, upper)],
        "doors": [door_("entrance", "entrance", "front", entry, entry.rect[0] + (l0 + l1) / 2, (l1 - l0, head), True),
                  door_("service_rear", "service", "rear", ITEMS["rear"][2])],
        "passages": [],
    }


if __name__ == "__main__":
    BUILD.main(build_all, facts)
