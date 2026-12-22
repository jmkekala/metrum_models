# SPDX-License-Identifier: GPL-3.0-or-later

"""Deterministic rebuild of paperitehdas_tiili_pelti, all four LOD tiers.

    blender --background source.blend --python build.py

builds, exports, renders preview.png and variants.png, and writes the facts
sidecar; `-- facts` and `-- variants` after it do one thing alone. Bake the
textures first (python3 facade_atlas.py export): the UVs index into the
atlas, and the renders read it.

A small paper mill: a long machine hall of brick under dark sheet with a pale
band of louvres and windows between; before it, from the left, the boiler
house with its stack, the taller wet end with two silos, and the office; at
the right the low reel store with two raised docks. On the hall's roof stand
the heat recovery tower, the hood's exhaust, a silver duct along the front
edge and, over the right half, a crowd of round exhausts. Build frame: x along
the street front, y back, z up (facade_atlas.py); asset_build moves the pivot
to the plan's centre.

Construction. The five houses are one closed shell, their walls stopping at
each other's roofs; everything else is a closed solid of its own, GAP apart
from it (mill_build). The hall and the store set the plan's left, right, the
silos' pad its front and the ladder's cage its rear on every tier; the stack
sets the height.
"""

import importlib
import math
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
import handrails as HR  # noqa: E402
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
PAINT = RS.Paint(L.ATLAS, patch=SB.patch_centre(L.PATCHES["rail"]))

PARAPET, RIM = 0.35, 0.25                       # every roof lies behind one, on every tier
(HX0, HX1, HY0, HY1), ZH = L.HALL, L.H_HALL
(WX0, WX1, WY0, WY1), ZW = L.WET, L.H_WET
(BX0, BX1, BY0, _b), ZB = L.BOILER, L.H_BOILER
(OX0, OX1, OY0, _o), ZO = L.OFFICE, L.H_OFFICE
(SX0, SX1, SY0, SY1), ZS = L.STORE, L.H_STORE
DECK = ZH - PARAPET                             # the hall's roof, where the plant stands


def cut(level):
    """Openings are recessed on the close tiers and painted flush after."""
    return level < 2


# ================================================================ the walls
WALLS = {                                       # their plan ends, walked anticlockwise
    "rear": ((HX1, HY1), (HX0, HY1)), "left": ((HX0, HY1), (HX0, HY0)),
    "hall_l": ((HX0, HY0), (WX0, HY0)), "hall_r": ((WX1, HY0), (HX1, HY0)), "over_store": ((HX1, HY0), (HX1, HY1)),
    "wet_l": ((WX0, WY1), (WX0, WY0)), "wet": ((WX0, WY0), (WX1, WY0)), "wet_r": ((WX1, WY0), (WX1, WY1)),
    "wet_b": ((WX1, WY1), (WX0, WY1)),
    "boiler_l": ((BX0, HY0), (BX0, BY0)), "boiler": ((BX0, BY0), (BX1, BY0)), "boiler_r": ((BX1, BY0), (BX1, HY0)),
    "office_l": ((OX0, HY0), (OX0, OY0)), "office": ((OX0, OY0), (OX1, OY0)), "office_r": ((OX1, OY0), (OX1, HY0)),
    "store_l": ((SX0, HY0), (SX0, SY0)), "store": ((SX0, SY0), (SX1, SY0)), "store_r": ((SX1, SY0), (SX1, SY1)),
    "store_b": ((SX1, SY1), (SX0, SY1)),
}
FR = {n: Frame(*w) for n, w in WALLS.items()}
OFF = {n: float(i * 5 % 16) + 0.5 * (i % 2) for i, n in enumerate(WALLS)}     # no two walls start alike
OFF.update({n: 0.0 for n in L.FRONTS})          # as the farthest tier's pictures have them
OPENINGS = {**L.FRONTS, "rear": [("exit", 38.5, 0.0)]}


def on(fr, f):
    """A mapping of the atlas over (s, z) as one over points on wall *fr*."""
    return lambda co: f(fr.s_of(co), co.z)


def over(a, b, top):
    """The foot of a wall that stands on a lower roof from *a* to *b*, down
    behind that roof's parapets of height *top*."""
    z = top - PARAPET
    return [(a, top), (a + RIM, top), (a + RIM, z), (b - RIM, z), (b - RIM, top), (b, top)]


def openings(S, B, name, level, z0, z1):
    """The pictures of wall *name* between *z0* and *z1*. Returns the holes
    they leave in the wall, and the detours of its lower edge."""
    fr, holes, line = FR[name], [], []
    for kind, s, z in sorted(OPENINGS.get(name, []), key=lambda i: i[1]):
        if not z0 - 1e-6 <= z < z1:
            continue
        rect, hole = L.rects(kind, s, z)
        a0, a1, b0, b1 = hole
        s0, s1, _z, top = rect
        fn = K.region(fr, L.PICTURE.get(kind, kind), a0, b0)
        stands = b0 == rect[2]
        if stands:
            line += [(a0, b0), (a0, b1), (a1, b1), (a1, b0)]
        else:
            holes.append(SB.rect_poly(hole))
        if not cut(level):
            S.rect(fr.P, *hole, fn)
            continue
        depth, floor = L.OPEN[kind][1], L.FLOORS[kind] if L.OPEN[kind][2] else None
        jambs = [P("reveal")] * 3
        if floor:
            S.add(fr.P, [(a0, b0)] + DF.notch(rect) + [(a1, b0), (a1, b1), (a0, b1)], fn)
            DF.recess(B, fr, rect, 0.0, -depth, None, [P("conc")] + jambs, floor)
            z += DF.T
        else:
            if stands:
                S.add(fr.P, [(a0, b0), (s0, b0), (s0, top), (s1, top), (s1, b0), (a1, b0), (a1, b1), (a0, b1)], fn)
            else:
                S.rect(fr.P, *hole, fn, [SB.rect_poly(rect)])
            SB.recess(B, fr, SB.rect_poly(rect), 0.0, -depth, None, [P("conct" if stands else "edge")] + jambs)
        B.face([fr.P(q, h, -depth) for q, h in SB.rect_poly((s0, s1, z, top))], fn)
    return holes, line


def strip(S, B, name, level, z0, z1, uv, holes=()):
    """Wall *name* from *z0* to *z1*, full length, round its openings."""
    fr = FR[name]
    own, line = openings(S, B, name, level, z0, z1)
    S.add(fr.P, [(0.0, z0)] + line + [(fr.L, z0), (fr.L, z1), (0.0, z1)], on(fr, uv), own + list(holes))


BAND_D = 0.18                                   # the piers stand this far out of the band
LINES = {"rear": (0.0, [(k * L.BAY + 0.3, (k + 1) * L.BAY - 0.3) for k in range(7)]),
         "left": (0.0, [(0.3, 5.7), (6.3, 11.7), (12.3, 12.3 + 2 * L.MODULE)]),
         "hall_r": (4.0, [(3.7 - 2 * L.MODULE, 3.7), (4.3, 9.7), (10.3, 15.7), (16.3, 21.7)])}


def band(S, B, name, level):
    """The hall's band of louvres and windows on wall *name*, set back between
    its piers on the close tiers."""
    fr, (line, bays) = FR[name], LINES[name]
    z0, z1 = L.BAND
    uv = L.band_uv(line)
    holes = [SB.rect_poly((a, b, z0 + 0.1, z1 - 0.1)) for a, b in bays] if cut(level) else []
    for h in holes:
        SB.recess(B, fr, h, 0.0, -BAND_D, on(fr, uv), [P("edge")] + [P("reveal")] * 3)
    # what a part bay leaves over is plain pier, not more of the picture
    ends = {"left": (bays[-1][1] + L.BAR, fr.L), "hall_r": (0.0, bays[0][0] - L.BAR)}.get(name)
    a, b = 0.0, fr.L
    if ends:
        S.rect(fr.P, *ends, z0, z1, on(fr, L.sheet_uv(OFF[name], z0, z1)))
        a, b = (0.0, ends[0]) if ends[0] else (ends[1], fr.L)
    S.rect(fr.P, a, b, z0, z1, on(fr, uv), holes)


def brick(S, B, name, level, top, split):
    """A brick house's wall: two lifts and the coping."""
    fr, o = FR[name], OFF[name]
    e = top - L.COPING
    if level == 3:                              # one lift, a little stretched
        part = lambda s, z: L.brick_uv(o)(s, z * L.Z_BRICK / e)      # noqa: E731
        S.rect(fr.P, 0.0, fr.L, 0.0, e, on(fr, part))
        S.rect(fr.P, 0.0, fr.L, e, top, P("edge"))
        return
    rows = [[SB.rect_poly((*ab, z, z + L.RIBBON_H))] if name == "office" else []
            for ab, z in zip((L.LOWER, L.UPPER), L.SILLS)]
    strip(S, B, name, level, 0.0, split, L.brick_uv(o), rows[0])
    strip(S, B, name, level, split, e, L.brick_uv(o, split), rows[1])
    S.rect(fr.P, 0.0, fr.L, e, top, P("edge"))


def ribbon(S, B, level, a, b, z):
    """One of the office's rows of windows."""
    fr, h = FR["office"], SB.rect_poly((a, b, z, z + L.RIBBON_H))
    uv = on(fr, L.ribbon_uv(a, z))
    if cut(level):
        SB.recess(B, fr, h, 0.0, -0.12, uv, [P("pale")] + [P("reveal")] * 3)
    else:
        S.add(fr.P, h, uv)


def whole(S, name, top):
    """The farthest tier's wall: one picture."""
    x, y, _w, _h, p = L.R["far_" + name]
    fr = FR[name]
    S.rect(fr.P, 0.0, fr.L, 0.0, top, lambda co: (x + fr.s_of(co) * p, y + co.z * p))


def walls(S, B, level):
    far = level > 2
    zb, zs, (z0, z1) = L.Z_BRICK, L.Z_WET, L.BAND
    if far:                                     # the wet end's sheet without its lap
        zs = zb

    def sheet(name, outline, lo, hi, holes=()):
        S.add(FR[name].P, outline, on(FR[name], L.sheet_uv(OFF[name], lo, hi)), holes)

    def part(name, a, b, lo, hi, uv):
        S.rect(FR[name].P, a, b, lo, hi, on(FR[name], uv))
    # the machine hall
    for n in ("rear", "left"):
        strip(S, B, n, level, 0.0, zb, L.brick_uv(OFF[n]))
        strip(S, B, n, level, zb, z0, L.sheet_uv(OFF[n], zb, z0))
    n, w = "hall_r", FR["hall_r"].L
    foot = 0.0 if far else zb                   # the farthest tier's gaps between the houses are dark to the ground
    if not far:
        for a, b in ((0.0, OX0 - WX1), (OX1 - WX1, w)):
            part(n, a, b, 0.0, zb, L.brick_uv(OFF[n]))
    sheet(n, [(0.0, foot), (OX0 - WX1, foot)] + over(OX0 - WX1, OX1 - WX1, ZO)
          + [(OX1 - WX1, foot), (w, foot), (w, z0), (0.0, z0)], zb, z0)
    for n in LINES:
        band(S, B, n, level)
        part(n, 0.0, FR[n].L, z1, ZH, L.sheet_uv(OFF[n], z1, ZH))
    n, a = "hall_l", BX1 - BX0
    if not far:
        part(n, a, FR[n].L, 0.0, zb, L.brick_uv(OFF[n]))
    part(n, a, FR[n].L, foot, ZB, L.sheet_uv(OFF[n], foot, ZB))
    sheet(n, over(0.0, a, ZB) + [(FR[n].L, ZB), (FR[n].L, ZH), (0.0, ZH)], ZB - PARAPET, ZH)
    n, w = "over_store", FR["over_store"].L
    sheet(n, over(0.0, w, ZS) + [(w, ZH), (0.0, ZH)], ZS - PARAPET, ZH)
    # the wet end, its rear part on the hall's roof
    d, w = WY1 - HY0, WY1 - WY0
    for n, a, b in (("wet_l", d, w), ("wet_r", 0.0, w - d), ("wet", 0.0, WX1 - WX0)):
        lo = foot if n == "wet_l" else zb
        if lo:
            part(n, a, b, 0.0, lo, L.brick_uv(OFF[n]))
        if not far:
            part(n, a, b, lo, zs, L.sheet_uv(OFF[n], lo, zs))
    for n, lo in (("wet_l", foot if far else zs), ("wet_r", zs)):
        line = [(0.0, DECK), (d - RIM, DECK), (d - RIM, ZH), (d, ZH), (d, lo), (w, lo), (w, ZW), (0.0, ZW)]
        sheet(n, line if n == "wet_l" else [(w - s, z) for s, z in reversed(line)], lo, ZW)
    part("wet", 0.0, WX1 - WX0, zs, ZW, L.sheet_uv(OFF["wet"], zs, ZW))
    part("wet_b", 0.0, WX1 - WX0, DECK, ZW, L.sheet_uv(OFF["wet_b"], DECK, ZW))
    # the boiler house, the office and the store
    for house, top, split in (("boiler", ZB, zb), ("office", ZO, L.Z_OFFICE)):
        for n in (house + "_l", house + "_r"):
            if far and n in ("boiler_r", "office_l"):      # they face a gap: one brick wall, plinth and all
                part(n, 0.0, FR[n].L, 0.0, top, lambda s, z, n=n, top=top: L.brick_uv(OFF[n])(s, z * zb / top))
            else:
                brick(S, B, n, level, top, split)
        if far:
            whole(S, house, top)
        else:
            brick(S, B, house, level, top, split)
    if not far:
        for (a, b), z in zip((L.LOWER, L.UPPER), L.SILLS):
            ribbon(S, B, level, a, b, z)
    if far:
        part("store_l", 0.0, FR["store_l"].L, 0.0, ZS, L.sheet_uv(OFF["store_l"], 0.0, ZS))
    for n in ("store_r", "store_b") if far else ("store_l", "store_r", "store_b"):
        part(n, 0.0, FR[n].L, 0.0, L.FOOT, L.foot_uv(OFF[n]))
        part(n, 0.0, FR[n].L, L.FOOT, ZS, L.sheet_uv(OFF[n], L.FOOT, ZS))
    if far:
        whole(S, "store", ZS)
        return
    part("store", 0.0, FR["store"].L, 0.0, L.FOOT, L.foot_uv(0.0))
    a = L.SIGN_S - L.SIGN[0] / 2
    sign = (a, a + L.SIGN[0], L.SIGN_Z, L.SIGN_Z + L.SIGN[1])
    strip(S, B, "store", level, L.FOOT, ZS, L.sheet_uv(0.0, L.FOOT, ZS), [SB.rect_poly(sign)])
    S.rect(FR["store"].P, *sign, K.region(FR["store"], "sign", a, L.SIGN_Z))


# ================================================================== the roofs
c = RIM
ROOFS = (                                       # top, the parapet's outer line, its inner line, closed round or not
    (ZB, [(BX0, HY0), (BX0, BY0), (BX1, BY0), (BX1, HY0)],
     [(BX1 - c, HY0), (BX1 - c, BY0 + c), (BX0 + c, BY0 + c), (BX0 + c, HY0)], []),
    (ZO, [(OX0, HY0), (OX0, OY0), (OX1, OY0), (OX1, HY0)],
     [(OX1 - c, HY0), (OX1 - c, OY0 + c), (OX0 + c, OY0 + c), (OX0 + c, HY0)], []),
    (ZS, [(SX0, HY0 + c), (SX0, HY0), (SX0, SY0), (SX1, SY0), (SX1, SY1), (SX0, SY1)],
     [(SX0, SY1 - c), (SX1 - c, SY1 - c), (SX1 - c, SY0 + c), (SX0 + c, SY0 + c), (SX0 + c, HY0 + c), (SX0, HY0 + c)],
     []),
    (ZH, [(WX1, HY0), (HX1, HY0), (HX1, HY1), (HX0, HY1), (HX0, HY0), (WX0, HY0)],
     [(WX0, HY0 + c), (HX0 + c, HY0 + c), (HX0 + c, HY1 - c), (HX1 - c, HY1 - c), (HX1 - c, HY0 + c),
      (WX1, HY0 + c)], [(WX1, WY1), (WX0, WY1)]),
)


def felt(y0):
    return lambda co: (co[0] * L.FELT_U, L.FELT_Y0 + (co[1] - y0) / 20.0 * L.FELT_H)


def roofs(S):
    def lip(line, top):
        for a, b in zip(line, line[1:]):
            S.add(lambda t, z, a=a, b=b: (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, z),
                  [(0.0, top - PARAPET), (1.0, top - PARAPET), (1.0, top), (0.0, top)], P("reveal"))
    for top, outer, inner, rest in ROOFS:
        S.add(lambda x, y, z=top: (x, y, z), outer + inner, P("edge"))
        lip(inner, top)
        S.add(lambda x, y, z=top - PARAPET: (x, y, z), inner + rest, felt(min(y for _x, y in inner)))
    hole = SB.rect_poly((WX0 + c, WX1 - c, WY0 + c, WY1 - c))
    S.rect(lambda x, y: (x, y, ZW), WX0, WX1, WY0, WY1, P("edge"), [hole])
    lip(hole + hole[:1], ZW)
    S.add(lambda x, y: (x, y, ZW - PARAPET), hole, felt(WY0))


def houses(level):
    """The five houses as one closed solid."""
    S, B = MB.Shell(), K.builder()
    walls(S, B, level)
    roofs(S)
    S.build(B)
    for v in B.bm.verts:                        # corners in one line are exactly so, or the ground gets slivers
        v.co = [round(q, 5) for q in v.co]
    for loop in SB.rim_loops(B, 1):             # the ground, a plan of many corners: triangles from the start
        SB.cap(B, loop, P("conc"), triangulate=True)
    return B


# ================================================================ at the street
def lamp(name, i, out=0.2):
    fr, (s0, s1, z0, z1) = FR[name], L.LAMPS[name][i]
    (x0, y), (x1, _y) = fr.xy(s0), fr.xy(s1)
    return K.box(x0, x1, y - out, y - GAP, z0, z1, [P("lamp")] + [P("edge")] * 3, P("edge"), P("lamp"))


STAIR_Y = (17.5, SY0 - GAP)                     # beside the wall, between the two trucks
STAIR_X, LANDING, RISERS, GOING = (SX0 + L.STAIR[0],) + L.STAIR[1:]
STAIR_END = STAIR_X + LANDING + (RISERS - 1) * GOING


def stair_line(n):
    """The steps' (distance along the wall, z) outline in *n* risers."""
    r, go = L.DOCK_Z / n, (RISERS - 1) * GOING / max(n - 1, 1)
    out = [(0.0, 0.0), (0.0, L.DOCK_Z), (LANDING, L.DOCK_Z)]
    for k in range(1, n):
        out += [(LANDING + (k - 1) * go, L.DOCK_Z - k * r), (LANDING + k * go, L.DOCK_Z - k * r)]
    return SB.dedupe(out + [(LANDING + (n - 1) * go, 0.0)])


FLIGHT = HR.Flight(STAIR_Y[0], STAIR_Y[1], STAIR_X, 1.0, stair_line(RISERS), axis="x", side="left", lean=True)


def stair(level):
    ring = stair_line(RISERS if level < 2 else 4)
    out = [K.extrude(ring, lambda p, q, y: (STAIR_X + p, y, q), *STAIR_Y, P("conct"), P("conc"))]
    if level < 2:                               # the landing's end, back to the wall
        x, y, z = STAIR_X + 0.05, STAIR_Y[0], L.DOCK_Z
        for h in (0.45, HR.HEIGHT - 0.022):
            out.append(K.bar((x, y + 0.09, z + h), (x, STAIR_Y[1] - 0.02, z + h), 0.045, 0.045, P("rail")))
    return out


def docks(level):
    """The shelters round both dock doors, the bumpers and the plates."""
    half, w, d, top = L.SHELTER
    y0, y1, z, out = SY0 - d, SY0 - GAP, L.DOCK_Z, []
    for s in L.DOCKS:
        x = SX0 + s
        for a, b, lo, hi in ((-half, w - half, z, top - w - GAP), (half - w, half, z, top - w - GAP),
                             (-half, half, top - w, top)):
            out.append(K.box(x + a, x + b, y0, y1, lo, hi, P("rubber")))
        if level < 2:
            out.append(K.box(x - 1.0, x + 1.0, y1 - 0.10, y1, z - 0.14, z - 0.02, P("steel")))
            for q in (-1.25, 1.25):
                out.append(K.box(x + q - 0.13, x + q + 0.13, y1 - 0.14, y1, 0.70, z - 0.02, P("rubber")))
    return out


def street(level):
    a, b, d, z0, z1 = L.CANOPY
    out = [K.box(SX0 + a, SX0 + b, SY0 - d, SY0 - GAP, z0, z1, P("edge"), P("edge"), P("soffit"))]
    if level == 3:
        return out                              # the rest is in the fronts' pictures
    a, b, d, z0, z1 = L.PORCH
    out.append(K.box(OX0 + a, OX0 + b, OY0 - d, OY0 - GAP, z0, z1, P("edge"), P("edge"), P("soffit")))
    out += [lamp("office", 0), lamp("boiler", 0), lamp("store", 0, 0.8), lamp("store", 1, 0.8), lamp("store", 2)]
    x = HX1 - 38.5
    out.append(K.box(x - 0.3, x + 0.3, HY1 + GAP, HY1 + 0.2, 2.42, 2.56,
                     [P("edge"), P("edge"), P("lamp"), P("edge")], P("edge"), P("lamp")))
    return out + docks(level) + stair(level)


# ================================================================== the silos
SIDES = (8, 8, 6, 5)                            # round parts, a tier
PAD = (12.2, 18.0, 12.25, 14.95, 0.30)
SILOS, R_SILO, SILO_TOP = (13.6, 16.6), 1.2, 12.0
SILO_Y = PAD[2] + true_r(R_SILO, SIDES[3])      # where the farthest tier, without the pad, still ends on its front


def silos(level):
    """Two slim silos on one pad before the wet end."""
    x0, x1, y0, y1, h = PAD
    n = SIDES[level]
    x, y, w, _h, p = L.R["silo"]
    skin = ("wrap", lambda t, z: (x + L.there_and_back(t) * w, y + (z - h) * p))
    r, zc = true_r(R_SILO, n), SILO_TOP - 0.75
    out = [K.box(x0, x1, y0, y1, 0.0, h, P("conct"), P("conct"), P("conc"))] if level < 3 else []
    for q in SILOS:
        out.append(K.turned(q, SILO_Y, [(r, h + GAP if level < 3 else 0.0), (r, zc), (0.30, SILO_TOP)], n,
                            [skin, P("silo")], P("silo"), P("conc"), phase=0.5 if level < 3 else 0.75))
        if level < 2:                           # the filling pipe, over the top and into the wall
            z = SILO_TOP + 0.45
            out.append(K.pipe([(q, SILO_Y, SILO_TOP + GAP), (q, SILO_Y, z), (q, WY0 - GAP, z)], 0.14, 6, P("clad")))
    return out


# ================================================================== round parts
def duct_skin():
    """The ducts' band: along U the metres, V half the way round."""
    return lambda t, d: (d * L.PPM, L.DUCT_Y0 + L.there_and_back(t) * L.DUCT_H)


def stack(x, y, r, z0, z1, n, collar=0.0, flue=1.0):
    """An upright duct or stack, open at the top round a dark flue."""
    q, ri = true_r(r, n), true_r(r - 0.09, n)
    rings, skins = [(q, z0), (q, z1)], [("wrap", duct_skin())]
    if collar:                                  # a wider foot
        k = true_r(r + 0.16, n)
        rings, skins = [(k, z0), (k, z0 + collar), (q, z0 + collar), (q, z1)], [P("cladd"), P("clad")] + skins
    return K.turned(x, y, rings + [(ri, z1), (ri, z1 - flue)], n, skins + [P("clad"), P("dark")], P("dark"), P("conc"))


STACK = (3.4, 19.4, 0.45, 27.0)                 # the boiler's: x, y, radius, top
TOWER = (29.0, 33.6, 26.0, 31.4, 15.0)          # the heat recovery tower: x, x, y, y, top
HOOD = (36.4, 28.4, 0.75, 18.0)                 # the hood's exhaust
BASE = (1.35, 1.1)                              # the box under it, half its side and its height
DUCT_Y, R_DUCT, Z_DUCT = 23.65, 0.60, DECK + 0.98
DUCT_END, DUCT_BACK, R_BRANCH = 41.2, 29.4, 0.40
BRANCHES = (25.4, 31.3, HOOD[0])                # down into the roof, into the tower, into the exhaust's box
# the machine room's round exhausts, crowded over the dry end: x, y, size
KINDS = ((0.55, 3.3), (0.42, 2.4), (0.30, 1.6))
COWLS = ((38.9, 33.9, 0), (34.7, 35.0, 0), (39.0, 26.6, 0), (31.4, 34.0, 1), (37.0, 32.3, 1), (40.7, 36.0, 1),
         (27.6, 35.4, 1), (39.2, 30.9, 2), (33.0, 33.1, 2), (41.3, 32.6, 2), (26.0, 31.9, 2))
FAR_COWLS = COWLS[3:5]                          # the smaller ones the farthest tier keeps


def tower(level):
    x0, x1, y0, y1, top = TOWER
    z0 = DECK + GAP
    x, y, w, h, p = L.R["tower"]
    sides = []
    for a, b in SB.edges([(x0, y0), (x1, y0), (x1, y1), (x0, y1)]):
        fr = Frame(a, b)
        sides.append(lambda co, fr=fr: (x + fr.s_of(co) / fr.L * w, y + (co.z - DECK) / (top - DECK) * h))
    out = [K.box(x0, x1, y0, y1, z0, top, sides, P("clad"), P("conc"))]
    if level < 3:                               # a fan's housing on its top
        n = SIDES[level]
        out.append(K.turned(x0 + 1.5, y0 + 3.6, [(true_r(0.7, n), top + GAP), (true_r(0.7, n), top + 0.5)], n,
                            [P("cladd")], P("dark"), P("conc")))
    hx, hy, r, zt = HOOD
    e, h = BASE
    out.append(K.box(hx - e, hx + e, hy - e, hy + e, z0, DECK + h, P("clad"), P("clad"), P("conc")))
    out.append(stack(hx, hy, r, DECK + h + GAP, zt, SIDES[level], 0.35 if level < 2 else 0.0))
    if level < 3:                               # from the tower into the exhaust's box
        n = SIDES[level]
        out.append(K.pipe([(x1 + GAP, hy, DECK + 0.6), (hx - e - GAP, hy, DECK + 0.6)], true_r(0.45, n), n, P("clad")))
    return out


def ducts(level):
    """The silver duct along the hall's front edge, out of the wet end, and
    its branches back over the roof."""
    n = (8, 8, 6, 4)[level]
    r, rb, z, y = true_r(R_DUCT, n), true_r(R_BRANCH, n), Z_DUCT, DUCT_Y
    skin = ("wrap", duct_skin(), P("cladd"))
    path = [(WX1 + GAP, y, z), (DUCT_END, y, z), (DUCT_END, DUCT_BACK, z), (DUCT_END, DUCT_BACK, DECK + GAP)]
    if level == 3:
        path = path[:3]
    main = K.pipe(path, r, n, skin)
    y0 = y if level < 2 else y + r * math.cos(math.pi / n) + GAP
    legs = [[(BRANCHES[0], y0, z), (BRANCHES[0], 28.6, z), (BRANCHES[0], 28.6, DECK + GAP)],
            [(BRANCHES[1], y0, z), (BRANCHES[1], TOWER[2] - GAP, z)],
            [(BRANCHES[2], y0, z - 0.3), (BRANCHES[2], HOOD[1] - BASE[0] - GAP, z - 0.3)]]
    if level == 3:
        legs = [legs[0][:2], legs[1]]
    legs = [K.pipe(q, rb, n, skin) for q in legs]
    if level > 1:
        return [main] + legs
    one = MB.Fused([main] + legs)               # round on round: their real joint
    for e in one.bm.edges:
        e.smooth = len(e.link_faces) == 2 and e.calc_face_angle(0.0) < math.radians(47)
    for f in one.bm.faces:
        f.smooth = True
    one.smooth = True
    out = [one]
    for x in (22.6, 27.6, 33.6, 39.0):          # its saddles
        out.append(K.box(x - 0.15, x + 0.15, y - 0.4, y + 0.4, DECK + GAP, z - r - GAP, P("cladd")))
    return out


def cowls(level):
    """The round exhausts, flared at the mouth."""
    out, n = [], (8, 6, 5, 4)[level]
    for x, y, k in COWLS:
        r, h = KINDS[k]
        z0, z1 = DECK + GAP, DECK + h
        if level == 3:                          # the farthest tier: the three large ones and as many as it affords
            n = 4 if k == 0 else 3
        a, b = true_r(r, n), true_r(1.42 * r, n)
        if level == 3:
            if k == 0 or (x, y, k) in FAR_COWLS:
                out.append(K.turned(x, y, [(a, z0), (b, z1)], n, [P("clad")], P("dark"), P("conc")))
            continue
        rings, skins = [(a, z0), (a, z1 - 1.1 * r), (b, z1)], [("wrap", duct_skin()), P("clad")]
        if level == 2:
            rings, skins = [(a, z0), (b, z1)], [P("clad")]
        if level == 0:
            i = true_r(1.42 * r - 0.06, n)
            rings, skins = rings + [(i, z1), (a - 0.05, z1 - 0.8 * r)], skins + [P("clad"), P("dark")]
        out.append(K.turned(x, y, rings, n, skins, P("dark"), P("conc")))
    return out


# ================================================================== the ladder
LADDER = RS.WallLadder(RS.Eave(*WALLS["rear"], ZH, 0.0, ZH, 0.0), 36.0, lean=True)
KIT_MODES = ((1, True), (2, True), (4, False), (None, False))   # rungs and brackets a tier, then bare rails
CAGE = RS.Cage(LADDER, modes=(1, 2, 4, None))


# ================================================================== assembly
def build_lod(level):
    boiler = [stack(STACK[0], STACK[1], STACK[2], ZB - PARAPET + GAP, STACK[3], (8, 8, 6, 4)[level],
                    1.0 if level < 2 else 0.0)]
    groups = {"houses": [houses(level)], "street": street(level), "silos": silos(level), "stack": boiler,
              "tower": tower(level), "ducts": ducts(level), "cowls": cowls(level)}
    kit = RS.solids([LADDER, CAGE], level, PAINT, extents=True, modes=KIT_MODES)
    if level == 3:                              # the bare rails are under half a pixel; the cage's back sets the plan
        kit = kit[1:]
    kit += HR.solids([FLIGHT], level, PAINT)
    if os.environ.get("TRIS"):
        print("TRIS", level, {k: sum(len(f.verts) - 2 for B in v for f in B.bm.faces) for k, v in groups.items()},
              "kit", sum(len(f.verts) - 2 for M, _n in kit for f in M.bm.faces))
    return MB.assemble("%s_LOD%d" % (L.ASSET, level), [B for v in groups.values() for B in v], kit)


# ==================================================================== checks
LIMITS = (1.0, 59.0, 12.0, 39.0)                # x, x, y, y: nothing past them


def check_layout():
    """What has to agree before any geometry is worth looking at."""
    bad = []
    for name, items in OPENINGS.items():
        rects = [L.rects(*i) for i in items]
        for i, (rect, hole) in enumerate(rects):
            kind = items[i][0]
            if L.OPEN[kind][2]:
                bad += DF.problems(L.FLOORS[kind], kind, rect, L.OPEN[kind][1])
            bad += ["%s: openings %d and %d are within 0.15 m" % (name, i, k)
                    for k in range(i + 1, len(rects)) if SB.overlap(hole, rects[k][1], 0.15)]
    avoid = [(k, *L.rects(k, s, z)[1][:2]) for k, s, z in OPENINGS["rear"]]
    bad += RS.problems(LADDER, "the ladder", avoid) + RS.problems(CAGE, "its cage", avoid)
    if HY1 + max(o for _a, o in CAGE.hoop_path()) + 0.02 > LIMITS[3] or PAD[2] < LIMITS[2]:
        bad.append("the ladder's cage or the silos leave the plan")
    bays = [(SX0 + s - 1.5, SX0 + s + 1.5) for s in L.DOCKS]
    if not bays[0][1] <= STAIR_X or not STAIR_END <= bays[1][0]:
        bad.append("the steps stand in a truck's way")
    if L.BAND[0] <= ZO:
        bad.append("the office hides the hall's windows")
    return bad


def build_all():
    """Build every tier; the tier bookkeeping is asset_build's."""
    return BUILD.build_all(check_layout, build_lod)


# ===================================================================== facts
def facts():
    """The facts sidecar's per-asset half, in the build frame: the ground
    inside all five houses, and the office's upper floor."""
    def door(door_id, kind, wall_, i, main=False):
        name, s, z = OPENINGS[wall_][i]
        return model_facts.wall_door(door_id, kind, *WALLS[wall_], s, z, *L.OPEN[name][0], main)
    t = 0.25
    office = (OX1 - OX0 - 2 * t) * (HY0 - OY0 - t)
    ground = office + (HX1 - HX0 - 2 * t) * (HY1 - HY0 - 2 * t) + (WX1 - WX0 - 2 * t) * (HY0 - WY0 - t) \
        + (BX1 - BX0 - 2 * t) * (HY0 - BY0 - t) + (SX1 - SX0 - 2 * t) * (SY1 - SY0 - 2 * t)
    return {
        "hero": False, "dwellings": 0,
        "footprint": [(BX0, BY0), (BX1, BY0), (BX1, HY0), (WX0, HY0), (WX0, WY0), (WX1, WY0), (WX1, HY0), (OX0, HY0),
                      (OX0, OY0), (OX1, OY0), (OX1, HY0), (SX0, HY0), (SX0, SY0), (SX1, SY0), (SX1, SY1), (HX0, HY1)],
        "storeys": [(0.0, ground), (3.3, office)],
        "doors": [door("entrance", "entrance", "office", 0, True), door("dock_left", "vehicle", "store", 0),
                  door("dock_right", "vehicle", "store", 1), door("store_door", "service", "store", 2),
                  door("boiler_door", "service", "boiler", 0), door("hall_rear", "service", "rear", 0)],
        "passages": [],
    }


if __name__ == "__main__":
    BUILD.main(build_all, facts)
