# SPDX-License-Identifier: GPL-3.0-or-later

"""Deterministic rebuild of turvetyomaan_polttoainesailio, all four LOD tiers.

    blender --background source.blend --python build.py

builds, exports, renders preview.png and variants.png, and writes the facts
sidecar; `-- facts` and `-- variants` after it do one thing alone. Bake the
textures first (python3 facade_atlas.py export): the UVs index into the
atlas, and the renders read it.

The fuel tank of a peat works: a lying steel cylinder on two saddles in an
open steel bund, under a small roof on four posts, with the pump cabinet at
its right end, all on one concrete pad. Build frame: x along the front from
its left end, y back from the pad's front edge, z up (facade_atlas.py);
asset_build moves the pivot to the plan's centre.

Construction. Disjoint closed solids in one mesh, GAP apart (mill_build). The
pad is the plan's bounds on every tier and the roof's front edge the height,
so a tier never changes them. The bund is a real tray on every tier.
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
import mill_build as MB  # noqa: E402
import shell_build as SB  # noqa: E402
from mill_build import GAP, true_r  # noqa: E402
from shell_build import Frame  # noqa: E402

asset_build.check_toolchain()
BUILD = asset_build.Asset(L.ASSET, HERE, L.VARIANTS, L.DEFAULT_VARIANT, tint=L.LIT_FACTOR)
K = MB.Kit(L.ATLAS, L.R, L.PATCHES)
P = K.P

BASE = L.SLAB + GAP                             # the foot of all that stands on the pad
TX0, TX1, TY, TZ, TR = L.TANK
RX0, RX1, RY0, RY1 = L.ROOF
FLOOR = BASE + 0.03                             # the bund's floor inside


def roof_z(y):
    """The roof's top at depth *y*: it falls to the rear."""
    return L.ROOF_Z - (y - RY0) * L.FALL


def under_z(y):
    return roof_z(y) - L.ROOF_T


# =================================================================== the pad
def pad():
    x, y, _w, _h, p = L.R["pad"]
    u, v, _w, _h, _p = L.R["kerb"]

    def kerb(axis):
        return lambda co: (u + co[axis] * p, v + co[2] * p)
    return K.box(0.0, L.XE, 0.0, L.YE, 0.0, L.SLAB, [kerb(0), kerb(1), kerb(0), kerb(1)],
                 lambda co: (x + co[0] * p, y + co[1] * p), P("dark"))


# ================================================================== the bund
def bund():
    """An open tray: its sides, the folded rim, the inside down to a floor."""
    S, (x0, x1, y0, y1) = MB.Shell(), L.BUND
    z0, z1, r = BASE, BASE + L.BUND_H, L.RIM
    a, b, c, d = x0 + r, x1 - r, y0 + r, y1 - r
    out, inn = SB.rect_poly((x0, x1, y0, y1)), SB.rect_poly((a, b, c, d))
    for k, ((p, q), (i, j)) in enumerate(zip(SB.edges(out), SB.edges(inn))):
        fr = Frame(p, q)
        S.rect(fr.P, 0.0, fr.L, z0, z1, K.region(fr, "bund_end" if k % 2 else "bund", 0.0, z0))
        fi = Frame(i, j)
        u, v, w, _h, ppm = L.R["inner"]
        S.rect(fi.P, 0.0, fi.L, FLOOR, z1,
               lambda co, fi=fi: (u + w * fi.s_of(co) / fi.L, v + (co[2] - z0) * ppm))
    S.add(lambda x, y: (x, y, z1), out, P("rim"), [inn])
    S.rect(lambda x, y: (x, y, FLOOR), a, b, c, d, P("floor"))
    S.rect(lambda x, y: (x, y, z0), x0, x1, y0, y1, P("dark"))
    return S.build(K.builder())


# ================================================================== the tank
SIDES = (28, 20, 16, 12)
DISH = [[(0.0, 0.42), (0.045, 0.78), (0.16, 1.0)]] * 2 + [[(0.02, 0.62), (0.16, 1.0)]] * 2   # (in from the end, of the radius)


def tank(level):
    """The cylinder with its dished ends, turned about its own axis from its
    lowest line; each side shows the same picture, so it reads from both."""
    n = SIDES[level]
    r = true_r(TR, n)
    x, y, w, h, p = L.R["tank"]
    hx, hy, hw, hh, _p = L.R["head"]

    def side(rear):
        def fn(co):
            a = math.atan2(co[1], co[0]) % (2 * math.pi)
            t = min(a, 2 * math.pi - a) / math.pi
            return (x + w - co[2] * p if rear else x + co[2] * p), y + t * h
        return fn

    def head(sign):
        return lambda co: (hx + hw / 2 - sign * co[1] * p, hy + hh / 2 - co[0] * p)
    rings = [(q * r, s) for s, q in DISH[level]]
    rings += [(q, L.LENGTH - s) for q, s in reversed(rings)]
    m = len(DISH[level])
    skins = [head(-1)] * (m - 1) + [[side(k >= n // 2) for k in range(n)]] + [head(1)] * (m - 1)
    B = K.turned(0.0, 0.0, rings, n, skins, head(1), head(-1), phase=0.0)
    sharp = {round(rings[m - 1][1], 5), round(rings[m][1], 5)}
    for e in B.bm.edges:
        a, b = e.verts
        e.smooth = not (abs(a.co.z - b.co.z) < 1e-6 and round(a.co.z, 5) in sharp)
    for f in B.bm.faces:
        f.smooth = True
    for v in B.bm.verts:
        s, c, z = v.co.y, v.co.x, v.co.z
        v.co = (TX0 + z, TY - s, TZ - c)
    return B


def top_z(level):
    """The tank's top, a corner line on every tier."""
    return TZ + true_r(TR, SIDES[level])


def saddles():
    """Two cradles from the bund's floor, a hand clear of the shell's round."""
    r = true_r(TR, min(SIDES)) + 0.004
    t = math.tan(math.pi / 8) * r
    c = math.cos(math.pi / 4)
    q = [(-t, -r), (t, -r)]                     # the flats tangent to the tank below and at 45 degrees
    e = (t + 0.24 * c, -r + 0.24 * c)
    ring = [(-e[0] - 0.02, FLOOR + GAP - TZ), (e[0] + 0.02, FLOOR + GAP - TZ), e, q[1], q[0], (-e[0], e[1])]
    return [K.extrude(ring, lambda a, z, x: (x, TY + a, TZ + z), s - 0.06, s + 0.06, P("saddle"),
                      P("saddle")) for s in L.SADDLES]


def fittings(level):
    """On the tank's back: the manhole, the filler's cap and a vent; and the
    suction pipe that runs over the end to the pump cabinet."""
    out, z = [], top_z(level) + GAP
    n = (12, 8, 6)[min(level, 2)]
    out.append(K.turned(1.95, TY, [(0.23, z), (0.23, z + 0.09)], n, [P("tank")], P("tank"), P("dark"), smooth=level < 2))
    out.append(K.turned(1.35, TY, [(0.05, z), (0.05, z + 0.15)], max(4, n - 4), [P("red")], P("red"), P("dark"),
                        smooth=level < 2))
    x = 0.5 * (L.CABINET[0] + L.CABINET[1]) + 0.08
    run, down = z + 0.16, BASE + L.CABINET[4] + 0.03 + GAP
    out.append(K.pipe([(3.38, TY - 0.02, z), (3.38, TY - 0.02, run), (x, TY - 0.02, run), (x, TY - 0.02, down)], 0.032,
                      (8, 6, 4, 3)[level], P("rail"), smooth=level < 2))
    return out


# ================================================================== the roof
def roof(level):
    """The sheet falling to the rear, two beams along it, four posts, their
    braces, and the lamp over the pump."""
    k = math.hypot(1.0, L.FALL)
    x, y, _w, _h, p = L.R["roof"]
    u, v, _w, _h, _p = L.R["under"]

    def top(co):
        return x + (co[0] - RX0) * p, y + (RY1 - co[1]) * k * p

    def below(co):
        return u + (co[0] - RX0) * p, v + (RY1 - co[1]) * k * p
    ring = [(RY0, under_z(RY0)), (RY1, under_z(RY1)), (RY1, roof_z(RY1)), (RY0, roof_z(RY0))]
    out = [K.extrude(ring, lambda a, z, q: (q, a, z), RX0, RX1, [below, P("edge"), top, P("edge")], P("edge"))]
    lx, ly, _lw, lh, lp = L.R["leg"]
    h, w = L.POST / 2, L.POST

    def leg(co):
        return lx + (co[2] - BASE) * lp, ly + lh / 2
    for a in L.POST_Y:
        lo = under_z(a + h) - GAP - w           # level across, clear of the falling sheet
        out.append(K.box(RX0 + 0.10, RX1 - 0.10, a - h, a + h, lo, lo + w, P("edge"), P("edged"), P("edged")))
        for q in L.POST_X:
            out.append(K.box(q - h, q + h, a - h, a + h, BASE, lo - GAP, leg, P("edged"), P("dark")))
        if level < 3:
            for q, s in zip(L.POST_X, (1, -1)):
                i, j, e, t = h + GAP, lo - GAP, 0.36, 0.055   # cut to the post and the beam
                ring = [(i, j - e), (e, j), (e - t, j), (i, j - e + t)]
                out.append(K.extrude(ring, lambda m, z, y, q=q, s=s: (q + s * m, y, z), a - 0.02, a + 0.02, P("edged"),
                                     P("edged")))
    return out + [lamp()]


LAMP = (4.42, 0.44, 0.40, 0.13, 0.085)          # x0, y0, width, depth, height


def lamp():
    """A bulkhead lamp under the sheet over the pump: its glass below and in
    front."""
    x, y, w, d, h = LAMP
    z = under_z(y + d) - 0.01 - h
    ring = [(y, z + 0.02), (y + 0.03, z), (y + d, z), (y + d, z + h), (y, z + h)]
    g = P("edged")
    return K.extrude(ring, lambda a, q, s: (s, a, q), x, x + w, [P("lamp"), P("lamp"), g, g, P("lamp")], g)


# ================================================================== the pump
CX0, CX1, CY0, CY1, CH = L.CABINET
HOOK = (CX0 + 0.53, CY0 - 0.050)                # where the nozzle hangs: x and the hose's plane y
SPRING = CX0 + 0.17                             # where the hose leaves the cabinet


def cabinet():
    x0, x1, y0, y1, h = L.CABINET
    fr = [Frame(a, b) for a, b in SB.edges(SB.rect_poly((x0, x1, y0, y1)))]
    skins = [K.region(f, "side" if k % 2 else "front", 0.0, BASE) for k, f in enumerate(fr)]
    u, v, _w, _h, p = L.R["side"]               # its back is plain: the side's foot and louvres, stretched
    skins[2] = lambda co: (u + (x1 - co[0]) / (x1 - x0) * (y1 - y0) * p, v + (co[2] - BASE) * p)
    e, z = 0.02, BASE + h
    return [K.box(x0, x1, y0, y1, BASE, z - GAP, skins, P("dark"), P("dark")),
            K.box(x0 - e, x1 + e, y0 - 0.03, y1 + e, z, z + 0.03, P("edge"), P("pump"), P("edge"))]


def hose(level):
    """The delivery hose, hanging in a loop before the cabinet's door."""
    x, y = HOOK
    m, r = (x + SPRING) / 2, (x - SPRING) / 2
    n = (10, 6, 4, 4)[level]
    low = BASE + 0.46
    path = [(SPRING, y, BASE + 1.02)]
    path += [(m - r * math.cos(math.pi * i / n), y, low - 1.25 * r * math.sin(math.pi * i / n)) for i in range(n + 1)]
    path.append((x, y, BASE + 0.90))
    out = [K.pipe(path, 0.021, (6, 5, 4, 3)[level], P("hose"), smooth=level < 2)]
    # its elbow on the cabinet, a stub the hose hangs from
    out.append(K.box(SPRING - 0.035, SPRING + 0.035, y - 0.02, CY0 - GAP, BASE + 1.02 + GAP, BASE + 1.09, P("metal")))
    return out


def nozzle(level):
    """The nozzle on its hook: grip, trigger guard and the spout turned down
    into the holster."""
    x, y = HOOK
    z = BASE + 0.90 + GAP
    near = [(-0.022, 0.0), (0.022, 0.0), (0.040, 0.13), (0.028, 0.21), (-0.030, 0.245), (-0.125, 0.150), (-0.105, 0.130),
            (-0.030, 0.185), (-0.012, 0.14)]
    far = [(-0.022, 0.0), (0.022, 0.0), (0.034, 0.21), (-0.030, 0.245), (-0.125, 0.140), (-0.020, 0.17)]
    ring = near if level < 2 else far
    return K.extrude(ring, lambda a, q, s: (x + a, s, z + q), y - 0.018, y + 0.018, P("metal"), P("metal"))


def box():
    """The fire extinguisher's box on the front right post."""
    x0, x1, y0, y1, z, h = L.EXT
    fr = Frame((x0, y0), (x1, y0))
    return K.box(x0, x1, y0, y1, z, z + h, [K.region(fr, "box", 0.0, z), P("redd"), P("redd"), P("redd")], P("redd"), P("redd"))


def guards(level):
    """Bumper posts along the pad's right end, where vehicles draw up."""
    n = (12, 8, 6, 5)[level]
    u, v, w, h, p = L.R["guard"]
    r = true_r(L.GUARD_R, n)
    return [K.turned(x, y, [(r, BASE), (r, BASE + L.GUARD_H)], n, [("wrap", lambda t, z: (u + t * w, v + (z - BASE) * p))],
                     P("yellow"), P("dark"), smooth=level < 2) for x, y in L.GUARDS]


# ================================================================== assembly
def parts(level):
    return {"pad": [pad()], "bund": [bund()], "tank": [tank(level)], "saddles": saddles() if level < 3 else [],
            "fittings": fittings(level), "roof": roof(level), "cabinet": cabinet(), "hose": hose(level),
            "nozzle": [nozzle(level)], "box": [box()], "guards": guards(level)}


def build_lod(level):
    groups = parts(level)
    if os.environ.get("TRIS"):
        print("TRIS", level, {k: sum(len(f.verts) - 2 for B in v for f in B.bm.faces) for k, v in groups.items()})
    return MB.assemble("%s_LOD%d" % (L.ASSET, level), [B for v in groups.values() for B in v])


# ==================================================================== checks
def check_layout():
    """What has to agree before any geometry is worth looking at."""
    bad = []
    x0, x1, y0, y1 = L.BUND
    if TX0 - x0 < 0.2 or x1 - TX1 < 0.2 or TY - TR - y0 < 0.2 or y1 - TY - TR < 0.2:
        bad.append("the tank does not stand inside its bund")
    if TZ - true_r(TR, min(SIDES)) < FLOOR + 0.05:
        bad.append("the tank lies on the bund's floor")
    if top_z(3) + 0.25 > under_z(TY + 0.25):
        bad.append("the tank's fittings meet the roof")
    for a in L.POST_Y:
        for q in L.POST_X:
            if x0 - 0.05 < q < x1 + 0.05 and y0 - 0.06 < a < y1 + 0.06:
                bad.append("a roof post stands in the bund")
    boxes = [("cabinet", L.CABINET[:4]), ("extinguisher box", L.EXT[:4]), ("bund", L.BUND), ("roof", L.ROOF)]
    boxes += [("bumper post %d" % i, (x - 0.08, x + 0.08, y - 0.08, y + 0.08)) for i, (x, y) in enumerate(L.GUARDS)]
    for name, b in boxes:
        if b[0] < 0.0 or b[1] > L.XE or b[2] < 0.0 or b[3] > L.YE:
            bad.append("the %s leaves the pad" % name)
    if L.EXT[3] > L.POST_Y[0] - L.POST / 2 - GAP / 2:
        bad.append("the extinguisher box stands in its post")
    if L.ROOF_Z > 2.5:
        bad.append("the roof stands over 2.5 m")
    return bad


def build_all():
    """Build every tier; the tier bookkeeping is asset_build's."""
    return BUILD.build_all(check_layout, build_lod)


# ===================================================================== facts
def facts():
    """The facts sidecar's per-asset half, in the build frame. The footprint
    is the pad. A tank under a roof has no door and no occupied floor."""
    return {
        "hero": False, "dwellings": 0,
        "footprint": [(0.0, 0.0), (L.XE, 0.0), (L.XE, L.YE), (0.0, L.YE)],
        "storeys": [], "doors": [], "passages": [],
    }


if __name__ == "__main__":
    BUILD.main(build_all, facts)
