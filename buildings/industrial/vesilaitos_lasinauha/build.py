# SPDX-License-Identifier: GPL-3.0-or-later

"""Deterministic rebuild of vesilaitos_lasinauha, all four LOD tiers.

    blender --background source.blend --python build.py

builds, exports, renders preview.png and variants.png, and writes the facts
sidecar; `-- facts` and `-- variants` after it do one thing alone. Bake the
textures first (python3 facade_atlas.py export): the UVs index into the
atlas, and the renders read it.

A small town's water works of the 2020s: one long flat-roofed house in
upright boards on a concrete foot, a glass band along its front and round
both front corners, the office and laboratory in the left corner with a
second ribbon under it and a glazed porch, a van door that rises into the
band, and a white silo at the right end. Build frame: x along the street
front from its left end, y back from the front plane, z up (facade_atlas.py);
asset_build moves the pivot to the plan's centre.

Construction. The house is one closed shell; everything else is a closed
solid of its own, GAP apart from it (mill_build). The left wall, the porch's
canopy, the silo's pad and the ladder's cage set the four sides of the plan
on every tier.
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

LX, YF, YR, H = L.LX, L.YF, L.YR, L.H
PARAPET, RIM = 0.40, 0.25                       # the roof lies behind one, on every tier
ZR = H - PARAPET
XE, YE = 42.0, 20.0                             # the plan's far sides at most


def cut(level, i=None):
    """Whether opening *i*, or the glass bands, stand back from the wall: all
    on the close tiers, on LOD2 the bands, the porch and the van door, whose
    shadows still tell there; painted flush after."""
    return level < 2 or level == 2 and (i is None or i.name in ("entry", "vdoor"))


# ================================================================ UV functions
def on(fr, f):
    """A mapping of the atlas over (s, z) as one over points on wall *fr*."""
    return lambda co: f(fr.s_of(co), co.z)


def felt(y0):
    return lambda co: (co[0] * L.FELT_U, L.FELT_Y0 + (co[1] - y0) * L.FELT_P)


# =================================================================== the house
class Porch(Item):
    """The entrance: its cheeks are the wall's own boards, turned in."""

    def add(self, k, S, B, fr, deep):
        if not deep:
            return Item.add(self, k, S, B, fr, deep)
        a0, a1, b0, b1 = self.hole
        s0, s1, z0, z1 = self.rect
        fn = k.region(fr, self.name, a0, b0)
        S.add(fr.P, [(a0, b0)] + DF.notch(self.rect) + [(a1, b0), (a1, b1), (a0, b1)], fn)
        low = L.low_uv(0.0)
        turned = lambda co: low(co[1], co[2])   # noqa: E731
        DF.recess(B, fr, self.rect, 0.0, -self.depth, None, [None, turned, P("soffit"), turned], self.floor)
        B.face([fr.P(s, z, -self.depth) for s, z in SB.rect_poly((s0, s1, z0 + DF.T, z1))], fn)


def item(name, s, z):
    return (Porch if name == "entry" else Item)(name, s, z, L.SIZES[name], L.DEPTH[name],
                                                L.CASES.get(name, L.CASE), name in L.DOORS, L.FLOORS.get(name))


FRAMES = {n: Frame(*w[:2]) for n, w in L.WALLS.items()}
ITEMS = {n: [item(*i) for i in w[3]] for n, w in L.WALLS.items()}
VDOOR = next(i for i in ITEMS["front"] if i.name == "vdoor")


def glazing(S, z0, z1, uv, front, sides, d, portal=None):
    """A glass band from z0 to z1, *d* behind the walls, along the front to
    x = *front* and round its corners by *sides* (left, right) metres, a
    metre of glass a metre of the atlas from either corner: uv(m, z). The
    *portal* (x, x, top) stands up into it: the van door's casing."""
    left, right = sides
    xe = LX - d if right else front
    glass = [(d, z0)]
    if portal:
        xa, xb, zp = portal
        glass += [(xa, z0), (xa, zp), (xb, zp), (xb, z0)]
    k = front / (xe - d)
    S.add(lambda x, z: (x, YF + d, z), glass + [(xe, z0), (xe, z1), (d, z1)],
          lambda co: uv((co[0] - d) * k, co[2]))
    for x, run, start in ((d, left, 0.0), (LX - d, right, front)):
        if run:
            q = round(run) / (run - d)
            S.rect(lambda y, z, x=x: (x, y, z), YF + d, YF + run, z0, z1,
                   lambda co, q=q, t=start: uv(t + (co[1] - YF - d) * q, co[2]))
    if not d:
        return

    def level(z, ring, fn):
        S.add(lambda x, y: (x, y, z), ring, P(fn))

    def upright(p, q, a, b):
        S.add(lambda t, z: (p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t, z),
              [(0.0, a), (1.0, a), (1.0, b), (0.0, b)], P("reveal"))
    first = [(d, YF + left), (0.0, YF + left), (0.0, YF)]
    inner = [(d, YF + d)]
    if right:
        last = [(LX, YF), (LX, YF + right), (xe, YF + right), (xe, YF + d)]
        upright((LX, YF + right), (xe, YF + right), z0, z1)
    else:
        last = [(front, YF), (front, YF + d)]
        upright((front, YF), (front, YF + d), z0, z1)
    upright((0.0, YF + left), (d, YF + left), z0, z1)
    level(z1, first + last + inner, "soffit")
    if portal:
        level(z0, first + [(xa, YF), (xa, YF + d)] + inner, "edge")
        level(z0, [(xb, YF + d), (xb, YF)] + last, "edge")
        level(zp, [(xa, YF), (xb, YF), (xb, YF + d), (xa, YF + d)], "edge")
        for x in (xa, xb):
            upright((x, YF), (x, YF + d), z0, zp)
    else:
        level(z0, first + last + inner, "edge")


def course(S, B, fr, s0, s1, z0, z1, uv, items, level, left=None, right=None):
    """Wall *fr* between two lines, s0..s1, with its openings; *left* and
    *right*, (s, z, z), are where the lower ribbon bites into its ends."""
    line = [(s0, z0)]
    for i in sorted((i for i in items if i.foot), key=lambda i: i.s):
        a0, a1, _b0, b1 = i.hole
        line += [(a0, z0), (a0, b1), (a1, b1), (a1, z0)]
    line.append((s1, z0))
    if right:
        q, a, b = right
        line += [(s1, a), (q, a), (q, b), (s1, b)]
    line += [(s1, z1), (s0, z1)]
    if left:
        q, a, b = left
        line += [(s0, b), (q, b), (q, a), (s0, a)]
    S.add(fr.P, line, on(fr, uv), [SB.rect_poly(i.hole) for i in items if not i.foot])
    for i in items:
        i.add(K, S, B, fr, cut(level, i))


def house(level):
    """The whole house as one solid."""
    S, B = MB.Shell(), K.builder()
    d = L.BAND_D if cut(level) else 0.0
    a, b = L.LOW_Z
    xa, xb, _z, zp = VDOOR.hole
    for name, fr in FRAMES.items():
        off, items = L.WALLS[name][2], ITEMS[name]
        low = [i for i in items if i.z < L.Z_BAND and i is not VDOOR]
        high = [i for i in items if i.z > L.Z_HEAD]
        lo, hi = L.low_uv(off), L.high_uv(off, L.Z_HEAD)
        if name == "front":
            course(S, B, fr, 0.0, xa, 0.0, L.Z_BAND, lo, low, level, left=(L.LOW_FRONT, a, b))
            course(S, B, fr, xb, fr.L, 0.0, L.Z_BAND, lo, [], level)
            VDOOR.add(K, S, B, fr, cut(level, VDOOR))
        else:
            course(S, B, fr, 0.0, fr.L, 0.0, L.Z_BAND, lo, low, level,
                   right=(fr.L - L.LOW_SIDE, a, b) if name == "left" else None)
            q0 = L.BAND_SIDE if name == "right" else 0.0
            q1 = fr.L - (L.BAND_SIDE if name == "left" else 0.0)
            course(S, B, fr, q0, q1, L.Z_BAND, L.Z_HEAD, L.high_uv(off + 5.0, L.Z_BAND), [], level)
        course(S, B, fr, 0.0, fr.L, L.Z_HEAD, H - L.COPING, hi, high, level)
        S.rect(fr.P, 0.0, fr.L, H - L.COPING, H, P("edge"))
    glazing(S, L.Z_BAND, L.Z_HEAD, lambda m, z: (m * L.PPM, L.BAND_Y0 + (z - L.Z_BAND) * L.PPM),
            LX, (L.BAND_SIDE, L.BAND_SIDE), d, (xa, xb, zp))
    u, v = L.R["ribbon"][:2]
    glazing(S, a, b, lambda m, z: (u + m * L.PPM, v + (z - a) * L.PPM), L.LOW_FRONT, (L.LOW_SIDE, 0.0), d)
    m = (YF + YR) / 2                           # the felt in two halves, clear of the band's edges
    hole = SB.rect_poly((RIM, LX - RIM, YF + RIM, YR - RIM))
    S.rect(lambda x, y: (x, y, ZR), RIM, LX - RIM, YF + RIM, m, felt(YF))
    S.rect(lambda x, y: (x, y, ZR), RIM, LX - RIM, m, YR - RIM, felt(m - 0.08))
    S.rect(lambda x, y: (x, y, H), 0.0, LX, YF, YR, P("edge"), [hole])
    for p, q in SB.edges(hole):
        S.add(lambda t, z, p=p, q=q: (p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t, z),
              [(0.0, ZR), (1.0, ZR), (1.0, H), (0.0, H)], P("reveal"))
    S.build(B)
    SB.close_solid(B, P("conc"), count=1)
    B.bm.normal_update()
    return B


# ================================================================ on the front
CANOPY = (7.1, 11.7, 2.72, 2.94)                # x, x, z, z: from the wall to the plan's front
BENCH = (12.8, 21.6, 0.35, 0.45)                # x, x, its front, its top: a board seat on a cast base


def front(level):
    """The canopy, the sign, the long bench under it and the lamps."""
    yb, d = YF - GAP, 0.10
    w, h = L.SIGN
    a = L.SIGN_X - w / 2
    fr = Frame((0.0, YF - d), (LX, YF - d))
    x0, x1, z0, z1 = CANOPY
    x2, x3, y2, z2 = BENCH
    if level == 3:
        out = [K.box(x2, x3, y2, yb, 0.0, z2, P("conc"), P("board"), P("conc"))]
    else:                                       # a cast base set back under its seat
        out = [K.box(x2, x3, y2, yb, z2 - 0.08, z2, P("board"), P("board"), P("soffit")),
               K.box(x2 + 0.15, x3 - 0.15, y2 + 0.10, yb, 0.0, z2 - 0.08 - GAP, P("conc"), P("conc"), P("conc"))]
    out += [K.box(a, a + w, YF - d, yb, L.SIGN_Z, L.SIGN_Z + h,
                  [K.region(fr, "sign", a, L.SIGN_Z)] + [P("edge")] * 3, P("edge"), P("soffit")),
            K.box(x0, x1, 0.0, yb, z0, z1, P("edge"), P("edge"), P("soffit"))]
    if level == 3:
        return out
    lamp = [P("lamp")] + [P("edge")] * 3
    for x in (8.2, 10.6):
        out.append(K.box(x - 0.25, x + 0.25, 0.30, 0.50, z0 - 0.06, z0 - GAP, P("lamp"), P("edge"), P("lamp")))
    xa, xb = VDOOR.hole[:2]
    for x in (xa - 0.45, xb + 0.45):
        out.append(K.box(x - 0.09, x + 0.09, yb - 0.14, yb, 2.30, 2.75, lamp, P("edge"), P("lamp")))
    y = YF + ITEMS["right"][0].s                # over the service doors
    out.append(K.box(LX + GAP, LX + 0.16, y - 0.25, y + 0.25, 2.36, 2.48, [P("edge"), P("lamp")] + [P("edge")] * 2,
                     P("edge"), P("lamp")))
    x = LX - ITEMS["rear"][0].s
    out.append(K.box(x - 0.25, x + 0.25, YR + GAP, YR + 0.16, 2.36, 2.48, [P("edge")] * 2 + [P("lamp"), P("edge")],
                     P("edge"), P("lamp")))
    return out


# ================================================================= on the roof
PLANT = (21.0, 31.0, 9.4, 15.4, 2.4)            # the plant room: x, x, y, y, height
ROWS = ([(1.8, 10, 2.4 + 1.85 * i) for i in range(8)]   # the solar rows: x, panels, front edge
        + [(21.0, 9, 2.4 + 1.85 * i) for i in range(3)])
TILT = 0.30                                     # a row's rise from front to back
COWLS = [(x, y) for x in (32.8, 34.6, 36.4) for y in (9.2, 14.6)]


def plant(level):
    """The dark box: louvres all round, a flat cap standing out; without the
    cap and the louvres' posts on the farthest tier."""
    x0, x1, y0, y1, h = PLANT
    z0, z1 = ZR + GAP, ZR + h - (0.12 if level < 3 else 0.0)
    u, v, w, _h, p = L.R["plant"]
    S = MB.Shell()
    for a, b in SB.edges([(x0, y0), (x1, y0), (x1, y1), (x0, y1)]):
        fr = Frame(a, b)
        m = 2.0 if level < 3 else fr.L
        for i in range(int(round(fr.L / m))):
            S.rect(fr.P, m * i, m * i + m, z0, z1,
                   lambda co, fr=fr, i=i, m=m: (u + (fr.s_of(co) / m - i) * w, v + (co.z - ZR) * p))
    for z, fn in ((z0, "conc"), (z1, "clad")):
        S.rect(lambda x, y, z=z: (x, y, z), x0, x1, y0, y1, P(fn))
    if level == 3:
        return [S.build(K.builder())]
    e = 0.10
    return [S.build(K.builder()),
            K.box(x0 - e, x1 + e, y0 - e, y1 + e, z1 + GAP, ZR + h, P("edge"), P("clad"), P("soffit"))]


def solar(x, n, y, level):
    """A row of *n* panels: a closed wedge, its glass towards the street, its
    low edge on the roof on the farthest tier."""
    w, z = (L.SOLAR_W ** 2 - TILT ** 2) ** 0.5, ZR + GAP
    ring = [(y, z), (y + w, z), (y + w, z + 0.12 + TILT), (y, z + 0.12)]

    def glass(co):
        return ((co[0] - x) * L.PPM, L.SOLAR_Y0 + (co[1] - y) / w * L.SOLAR_W * L.SOLAR_P)
    skins = [P("dark"), P("steeld"), glass, P("steeld")]
    if level == 3:
        ring, skins = ring[:3], skins[:3]
    return K.extrude(ring, lambda p, q, a: (a, p, q), x, x + n * L.SOLAR, skins, P("steeld"))


def cowl(x, y, level):
    """A roof cowl; on the farthest tier its cap alone, a low pyramid."""
    if level == 3:
        B, z = K.builder(), ZR + 0.45
        base = [(*q, z) for q in SB.circle(x, y, 0.62, 4)]
        for p, q in SB.edges(base):
            B.face([p, q, (x, y, z + 0.32)], P("cab"))
        B.face(base[::-1], P("soffit"))
        return B
    n = (12, 8, 6)[level]
    r, c = true_r(0.28, n), true_r(0.46, n)
    z = ZR + GAP
    return K.turned(x, y, [(r, z), (r, z + 0.55), (c, z + 0.55), (c, z + 0.72), (0.4 * c, z + 0.84)], n,
                    [P("steeld"), P("soffit"), P("cab"), P("cab")], P("cab"), P("conc"), smooth=False)


def roof(level):
    return plant(level) + [solar(*r, level) for r in ROWS] + [cowl(x, y, level) for x, y in COWLS]


# ==================================================================== the silo
SX, SY, SR = 40.5, 11.5, 1.44                   # its axis and radius
Z_PAD, Z_DECK = 0.25, 8.95
SIDES = (24, 16, 12, 8)                         # in fours, a flat side to the wall


def silo(level):
    """The white silo on its pad: a round shell, a level ledge with a railing
    round a low cone, a filter on top; a gangway to it from the roof, the
    fill pipe on the drive's side and the feed pipe into the wall."""
    n = SIDES[level]
    r, z0 = true_r(SR, n), Z_PAD + GAP
    u, v, _w, h, p = L.R["silo"]
    skin = ("wrap", lambda t, z: (u + (z - Z_PAD) * p, v + L.there_and_back(t) * h))
    out = [K.box(XE - 3.0, XE, SY - 1.5, SY + 1.5, 0.0, Z_PAD, P("conc"), P("conct"), P("conc")),
           K.turned(SX, SY, [(r, z0), (r, Z_DECK)] + [(1.0, Z_DECK)] * (level < 3) + [(0.5, Z_DECK + 0.35)], n,
                    [skin] + [P("silo")] * (2 if level < 3 else 1), P("silo"), P("conc")),
           K.box(LX + GAP, 39.04, SY - 0.45, SY + 0.45, Z_DECK - 0.10, H + 0.02, P("rail"), P("rail"), P("steeld"))]
    m = (12, 8, 6, 4)[level]
    f = true_r(0.42, m)
    out.append(K.turned(SX, SY, [(f, Z_DECK + 0.35 + GAP), (f, 10.0)], m, [P("cab")], P("cab"), P("conc")))
    if level == 3:
        return out
    ring = MB.octagon(SX, SY, 1.32)
    out += K.railing(ring, Z_DECK, level, skip=3, middles=False)
    if level < 2:
        for y in (SY - 0.41, SY + 0.41):
            out += K.rails([(LX + 0.06, y), (38.98, y)], H + 0.02, level, step=0.9)
    q = (8, 6, 4)[level]
    y = SY - SR - 0.18
    out.append(K.pipe([(SX, y, 1.05), (SX, y, 8.3), (SX, SY - SR, 8.3)], true_r(0.06, q), q, P("rail"),
                      smooth=level < 2))
    out.append(K.pipe([(LX + GAP, SY, 1.55), (39.04, SY, 1.55)], true_r(0.17, q), q, P("clad"), smooth=level < 2))
    if level < 2:                               # the fill's cabinet
        out.append(K.box(41.52, 41.92, 10.06, 10.42, Z_PAD + GAP, 1.60, P("cab")))
    return out


# =================================================================== the ladder
LADDER = RS.WallLadder(RS.Eave((LX, YR), (0.0, YR), H, 0.0, H, 0.0), LX - 19.6, lean=True)
# rungs and brackets, their form, and the cage's hoops a tier; then bare rails and the cage's back
KIT_MODES = ((1, True), (2, True), (4, False), (None, False))
CAGE = RS.Cage(LADDER, modes=(1, 2, 4, None))


# ================================================================== assembly
def build_lod(level):
    groups = {"house": [house(level)], "front": front(level), "roof": roof(level), "silo": silo(level)}
    kit = RS.solids([LADDER, CAGE], level, PAINT, extents=True, modes=KIT_MODES)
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
            if o is not VDOOR and not (o.hole[3] < L.Z_BAND - 0.1 or
                                       L.Z_HEAD + 0.1 < o.hole[2] < o.hole[3] < H - L.COPING - 0.1):
                bad.append("%s: %s at %.1f crosses a line" % (name, o.name, o.s))
    side = [(i.name, *i.hole[:2]) for i in ITEMS["rear"]]
    bad += RS.problems(LADDER, "the ladder", side) + RS.problems(CAGE, "its cage", side)
    reach = YR + max(o for _a, o in CAGE.hoop_path()) + RS.HOOP_T + RS.STRAP_T
    if not YE - 0.2 <= reach <= YE:
        bad.append("the ladder's cage ends at %.3f, not the plan's rear" % reach)
    a = L.SIGN_X - L.SIGN[0] / 2
    if a < CANOPY[1] + 0.3 or L.SIGN_Z + L.SIGN[1] > L.Z_BAND - 0.3:
        bad.append("the sign crowds the canopy or the band")
    if max(x + n * L.SOLAR for x, n, _y in ROWS) > LX - 1.0 or ROWS[-1][2] + 1.5 > PLANT[2]:
        bad.append("the solar rows do not fit")
    return bad


def build_all():
    """Build every tier; the tier bookkeeping is asset_build's."""
    return BUILD.build_all(check_layout, build_lod)


# ===================================================================== facts
OFFICE = (12.0, 6.5, 3.1)                       # the upper floor: along the front, back from it, its height


def facts():
    """The facts sidecar's per-asset half, in the build frame: the ground
    floor through the house, the office's upper floor in the front corner."""
    def door_(door_id, kind, wall, i, s=None, size=None, main=False):
        return model_facts.wall_door(door_id, kind, *L.WALLS[wall][:2], s or i.s, 0.0, *(size or i.size), main)
    t = 0.30
    l0, l1, head = L.LEAF
    entry = ITEMS["front"][0]
    return {
        "hero": False, "dwellings": 0,
        "footprint": [(0.0, YF), (LX, YF), (LX, YR), (0.0, YR)],
        "storeys": [(0.0, (LX - 2 * t) * (YR - YF - 2 * t) - L.ENTRY[0] * L.ENTRY_D),
                    (OFFICE[2], (OFFICE[0] - t) * (OFFICE[1] - t))],
        "doors": [door_("entrance", "entrance", "front", entry, entry.rect[0] + (l0 + l1) / 2, (l1 - l0, head), True),
                  door_("loading", "vehicle", "front", VDOOR),
                  door_("service_right", "service", "right", ITEMS["right"][0]),
                  door_("service_rear", "service", "rear", ITEMS["rear"][0])],
        "passages": [],
    }


if __name__ == "__main__":
    BUILD.main(build_all, facts)
