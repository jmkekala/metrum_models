# SPDX-License-Identifier: GPL-3.0-or-later

"""Deterministic rebuild of toimistotalo_rapattu_puukaista, all four LOD tiers.

    blender --background source.blend --python build.py

builds, exports, renders preview.png and variants.png, and writes the facts
sidecar; `-- facts` and `-- variants` after it do one thing alone. Bake the
textures first (python3 facade_atlas.py export): the UVs index into the
atlas, and the renders read it.

A small office of about 2020: two storeys in light render under a thin dark
coping, wide windows in dark frames, and the entrance bay as one flat field of
upright boards from the ground to the coping, with the door in a square recess
and a tall stair window over it. Build frame: x along the street front from
its left end, y back from the front wall, z up (facade_atlas.py); asset_build
moves the pivot to the plan's centre.

Construction. The house is one closed shell with its openings, parapet and
coping in it; the roof's plant, the lamps, the rear canopy and the ladder are
closed solids of their own, GAP apart from it (mill_build). The coping sets
the front and the sides of the plan on every tier, the rear canopy its rear.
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
from mill_build import GAP, true_r  # noqa: E402
from shell_build import Frame  # noqa: E402

asset_build.check_toolchain()
BUILD = asset_build.Asset(L.ASSET, HERE, L.VARIANTS, L.DEFAULT_VARIANT, tint=L.LIT_FACTOR)
K = MB.Kit(L.ATLAS, L.R, L.PATCHES)
P = K.P
PAINT = RS.Paint(L.ATLAS, strip=L.PIPE_STRIP)

LX, LY, H, TOP = L.LX, L.LY, L.H, L.TOP
PROUD, RIM = 0.05, 0.25                         # the coping past the walls, and in over the parapet
ZR = H - 0.40                                   # the roof behind it
PLAN = (19.6, 11.4)                             # the plan's most


# =================================================================== the house
class Opening:
    """A picture on a wall, its reveal in the render where a tier cuts it."""

    def __init__(self, name, s, z):
        self.name, self.kind, self.s, self.z = name, L.picture(name), s, z
        self.size = w, h = L.SIZES[self.kind]
        self.rect = (s - w / 2, s + w / 2, z, z + h)
        self.floor = L.FLOORS.get(name)
        self.depth = L.ENTRY_D if name == "entry" else L.REVEAL

    def cut(self, level):
        """All stand back to LOD2, where their shadows still tell; on the
        farthest tier the entrance, the stair window and the side walls' wide
        ones, which are seen most aslant."""
        return level < 3 or self.kind in ("entry", "stair", "wide_low", "wide_high")

    def add(self, S, B, fr, level):
        """Its faces, into the Shell and, behind the wall, the Builder."""
        s0, s1, z0, z1 = self.rect
        fn = K.region(fr, self.name, s0, z0)
        if not self.cut(level):
            S.rect(fr.P, *self.rect, fn)
            return
        d = self.depth
        if self.floor:
            side = P("reveal")
            cheeks = [None, side, side, side]
            if self.kind == "entry":            # the field's own boards, turned in
                lap = lambda co: L.wood_uv(0.12 + co.y, co.z)     # noqa: E731
                x, y = L.R["soffit"][:2]
                cheeks = [None, lap, lambda co: (x + (co.x - s0) * L.PPM, y + co.y * L.PPM), lap]
            DF.recess(B, fr, self.rect, 0.0, -d, None, cheeks, self.floor)
            z0 += DF.T
        else:                                   # a dark sill, the rest render
            side = P("under" if self.kind == "stair" else "reveal")     # dark metal within the wood
            SB.recess(B, fr, SB.rect_poly(self.rect), 0.0, -d, None, [P("edge")] + [side] * 3)
        B.face([fr.P(s, z, -d) for s, z in SB.rect_poly((s0, s1, z0, z1))], fn)


FRAMES = {n: Frame(*w[:2]) for n, w in L.WALLS.items()}
ITEMS = {n: [Opening(*i) for i in w[3]] for n, w in L.WALLS.items()}
SIGN = (L.SIGN[0], L.SIGN[0] + L.SIGN[2], L.SIGN[1], L.SIGN[1] + L.SIGN[3])


def course(S, B, fr, s0, s1, uv, items, level, sign=False):
    """Wall *fr* from s0 to s1, ground to coping, with its openings."""
    line = [(s0, 0.0)]
    for i in items:
        if i.floor and i.cut(level):
            line += DF.notch(i.rect)
        elif i.floor:
            a0, a1, _z, b1 = i.rect
            line += [(a0, 0.0), (a0, b1), (a1, b1), (a1, 0.0)]
    line += [(s1, 0.0), (s1, TOP), (s0, TOP)]
    holes = [SB.rect_poly(i.rect) for i in items if not i.floor]
    if sign:
        S.rect(fr.P, *SIGN, K.region(fr, "sign", SIGN[0], SIGN[2]))
        holes.append(SB.rect_poly(SIGN))
    S.add(fr.P, line, lambda co: uv(fr.s_of(co), co.z), holes)
    for i in items:
        i.add(S, B, fr, level)


def house(level):
    """The whole house as one solid."""
    S, B = MB.Shell(), K.builder()
    for name, fr in FRAMES.items():
        uv, items = L.wall_uv(L.WALLS[name][2]), ITEMS[name]
        if name != "front":
            course(S, B, fr, 0.0, fr.L, uv, items, level)
            continue
        a, b = L.WOOD
        course(S, B, fr, 0.0, a, uv, [i for i in items if i.s < a], level)
        course(S, B, fr, a, b, lambda s, z: L.wood_uv(s - a, z), [i for i in items if a < i.s < b], level)
        course(S, B, fr, b, LX, uv, [i for i in items if i.s > b], level, sign=True)
    walls = SB.rect_poly((0.0, LX, 0.0, LY))
    outer = SB.rect_poly((-PROUD, LX + PROUD, -PROUD, LY + PROUD))
    inner = SB.rect_poly((RIM, LX - RIM, RIM, LY - RIM))

    def level_at(z, ring, fn, holes=()):
        S.add(lambda x, y: (x, y, z), ring, fn, holes)

    def upright(ring, z0, z1, fn):
        for p, q in SB.edges(ring):
            S.add(lambda t, z, p=p, q=q: (p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t, z),
                  [(0.0, z0), (1.0, z0), (1.0, z1), (0.0, z1)], fn)
    level_at(TOP, outer, P("under"), [walls])
    upright(outer, TOP, H, P("edge"))
    level_at(H, outer, P("edge"), [inner])
    upright(inner, ZR, H, P("upstand"))
    m = LY / 2                                  # the felt falls to the middle from either side
    felt = lambda co: (co.x * L.PPM, L.FELT_Y0 + (m - RIM - abs(co.y - m)) * L.FELT_P)  # noqa: E731
    for y0, y1 in ((RIM, m), (m, LY - RIM)):
        level_at(ZR, SB.rect_poly((RIM, LX - RIM, y0, y1)), felt)
    S.build(B)
    SB.close_solid(B, P("conc"), count=1)
    B.bm.normal_update()
    return B


# ========================================================== lamps and canopy
CANOPY = (0.80, 0.48, 2.38, 2.46)               # half its width, its depth, z, z


def fittings():
    """The lamp under the recess's ceiling, the rear door's canopy and its
    wall lamp beside the leaf; on every tier, for the night."""
    door = next(i for i in ITEMS["rear"] if i.kind == "exit")
    x = LX - door.s
    w, d, z0, z1 = CANOPY
    out = [K.box(x - w, x + w, LY + GAP, LY + PROUD + d, z0, z1, P("edge"), P("edge"), P("under"))]
    e = next(i for i in ITEMS["front"] if i.kind == "entry")
    z = e.rect[3]
    out.append(K.box(e.s - 0.6, e.s + 0.6, 0.30, 0.42, z - 0.09, z - GAP, P("lamp"), P("edge"), P("lamp")))
    out.append(K.box(x - 0.95, x - 0.79, LY + GAP, LY + 0.12, 1.75, 2.05, P("lamp"), P("edge"), P("lamp")))
    return out


# ================================================================= on the roof
PLANT = (7.0, 11.8, 5.0, 7.4, 1.4)              # the air handling unit: x, x, y, y, height
COWLS = [(3.6, 6.2, 0.24, 0.55), (4.7, 6.2, 0.24, 0.55), (14.4, 4.4, 0.20, 0.45), (15.6, 7.6, 0.24, 0.55)]


def plant():
    """The grey box: louvred panels, a flat lid standing out."""
    x0, x1, y0, y1, h = PLANT
    lid, e = 0.06, 0.05
    z0, z1 = ZR + GAP, ZR + h - lid
    u, v, w, _h, p = L.R["plant"]
    S = MB.Shell()
    for a, b in SB.edges(SB.rect_poly((x0, x1, y0, y1))):
        fr = Frame(a, b)
        n = int(round(fr.L / 2.4))
        for i in range(n):
            S.rect(fr.P, 2.4 * i, 2.4 * (i + 1), z0, z1,
                   lambda co, fr=fr, i=i: (u + (fr.s_of(co) - 2.4 * i) * p, v + (co.z - ZR) * p))
    for z, fn in ((z0, "conc"), (z1, "clad")):
        S.rect(lambda x, y, z=z: (x, y, z), x0, x1, y0, y1, P(fn))
    return [S.build(K.builder()),
            K.box(x0 - e, x1 + e, y0 - e, y1 + e, z1 + GAP, ZR + h, P("clad"), P("clad"), P("conc"))]


def cowl(x, y, r, h, level):
    """A round roof vent under its cap; on the farthest tier one square post."""
    if level == 3:
        q = 0.92 * r
        return K.box(x - q, x + q, y - q, y + q, ZR + GAP, ZR + h + 0.10, P("clad"), P("cab"), P("conc"))
    n = (12, 8, 6)[level]
    a, b, z = true_r(r * 0.7, n), true_r(r * 1.25, n), ZR + GAP
    return K.turned(x, y, [(a, z), (a, z + h), (b, z + h), (b, z + h + 0.12), (0.4 * b, z + h + 0.20)], n,
                    [P("clad"), P("conc"), P("cab"), P("cab")], P("cab"), P("conc"), smooth=False)


def roof(level):
    return plant() + [cowl(*c, level) for c in COWLS]


# =================================================================== the ladder
HANG = 0.9                                      # its lowest end over the ground: 7.9 m long, no cage
LADDER = RS.WallLadder(RS.Eave((LX, LY), (0.0, LY), TOP, PROUD, H, 0.0), LX - L.LADDER_X, foot=HANG, lean=True)
KIT_MODES = ((1, True), (2, True), (4, False), (None, False))


# ================================================================== assembly
def build_lod(level):
    groups = {"house": [house(level)], "fittings": fittings(), "roof": roof(level)}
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
            bad += ["%s: %s and %s are within 0.4 m" % (name, o.name, q.name)
                    for q in items[i + 1:] if SB.overlap(o.rect, q.rect, 0.4)]
            if o.rect[0] < 0.6 or o.rect[1] > FRAMES[name].L - 0.6 or o.rect[3] > TOP - 0.3:
                bad.append("%s: %s at %.1f is too near an edge" % (name, o.name, o.s))
            if name == "front" and SB.overlap(o.rect, SIGN, 0.15):
                bad.append("the sign crowds %s" % o.name)
    bad += RS.problems(LADDER, "the ladder", [(i.name, *i.rect[:2]) for i in ITEMS["rear"]])
    if LADDER.length > RS.CAGE_LADDER:
        bad.append("the ladder is %.2f m long and needs a cage" % LADDER.length)
    if LY + 2 * PROUD + CANOPY[1] > PLAN[1] or LX + 2 * PROUD > PLAN[0]:
        bad.append("the plan outgrows its bounds")
    if PLANT[2] < 2.4 or min(LX - PLANT[1], LY - PLANT[3], PLANT[0]) < 2.4:
        bad.append("the plant box stands nearer than 2.4 m to an edge")
    return bad


def build_all():
    """Build every tier; the tier bookkeeping is asset_build's."""
    return BUILD.build_all(check_layout, build_lod)


# ===================================================================== facts
def facts():
    """The facts sidecar's per-asset half, in the build frame."""
    t = 0.35                                    # the outer walls' thickness, for the floors' areas
    net = (LX - 2 * t) * (LY - 2 * t)
    l0, l1, head = L.LEAF
    entry = next(i for i in ITEMS["front"] if i.kind == "entry")
    rear = next(i for i in ITEMS["rear"] if i.kind == "exit")

    def door(door_id, kind, wall, s, size, main=False):
        return model_facts.wall_door(door_id, kind, *L.WALLS[wall][:2], s, 0.0, *size, main)
    return {
        "hero": False, "dwellings": 0,
        "footprint": SB.rect_poly((0.0, LX, 0.0, LY)),
        "storeys": [(0.0, net - L.ENTRY[0] * (L.ENTRY_D - t)), (L.FLOOR2, net)],
        "doors": [door("entrance", "entrance", "front", entry.rect[0] + (l0 + l1) / 2, (l1 - l0, head), True),
                  door("service_rear", "service", "rear", rear.s, rear.size)],
        "passages": [],
    }


if __name__ == "__main__":
    BUILD.main(build_all, facts)
