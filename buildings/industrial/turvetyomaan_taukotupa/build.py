# SPDX-License-Identifier: GPL-3.0-or-later

"""Deterministic rebuild of turvetyomaan_taukotupa, all four LOD tiers.

    blender --background source.blend --python build.py

builds, exports, renders preview.png and variants.png, and writes the facts
sidecar; `-- facts` and `-- variants` after it do one thing alone. Bake the
textures first (python3 facade_atlas.py export): the UVs index into the
atlas, and the renders read it.

The staff cabin of a peat works of about 2010: one site module in fine-ribbed
sheet on a steel skid frame and concrete blocks, a near-flat roof, a door up
three grated risers with a landing and a rail, a window on either side of it.
Build frame: x along the front from the roof's left edge, y back from the
steps' outer side, z up (facade_atlas.py); asset_build moves the pivot to the
plan's centre.

Construction. The cabin with its frame, skirt and roof is one closed shell;
everything else is a closed solid of its own, GAP or more apart from it
(mill_build). The roof's edge sets the plan's left side, the heat pump its
right, the steps its front and the meter's box its rear, on every tier.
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
import basin_kit as BK  # noqa: E402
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
PAINT = RS.Paint(L.ATLAS, strip=L.PIPE_STRIP)

X0, XR, YF, YR, FLOOR = L.X0, L.XR, L.YF, L.YR, L.FLOOR
PLAN = (8.6, 4.1)                               # the plan at most
FRAMES = {n: Frame(*w[:2]) for n, w in L.WALLS.items()}
OPENINGS = {o[0]: o for w in L.WALLS.values() for o in w[2]}


def flat(r, x0, y0):
    """Region *r* laid level, its lower-left corner at (x0, y0)."""
    x, y, _w, _h, p = r
    return lambda co: (x + (co[0] - x0) * p, y + (co[1] - y0) * p)


def picture(name):
    """Wall *name*'s picture: s along the wall, z from the ground."""
    fr, (x, y, _w, _h, p) = FRAMES[name], L.R[name]
    return lambda co: (x + fr.s_of(co) * p, y + co[2] * p)


# =================================================================== the cabin
def cabin(level):
    """The skirt, the frame, the walls and the roof as one solid. Openings are
    cut back through LOD2; what lies behind and beside a cut is the same."""
    S, B = MB.Shell(), K.builder()
    walls = [(X0, YF), (XR, YF), (XR, YR), (X0, YR)]
    e, d = L.EDGE, L.SET
    outer = [(X0 - e, YF - e), (XR + e, YF - e), (XR + e, YR + e), (X0 - e, YR + e)]
    skirt = [(X0 + d, YF + d), (XR - d, YF + d), (XR - d, YR - d), (X0 + d, YR - d)]
    for k, name in enumerate(("front", "right", "rear", "left")):
        fr, uv = FRAMES[name], picture(name)
        cuts = []
        for o, s, z, w, h in L.WALLS[name][2] if level < 3 else ():
            rect = SB.rect_poly((s - w / 2, s + w / 2, z, z + h))
            deep = L.DOOR_D if o == "door" else L.WIN_D
            SB.recess(B, fr, rect, 0.0, -deep, uv, [P("dusty")] + [P("reveal")] * 3)
            cuts.append(rect)
        S.rect(fr.P, 0.0, fr.L, L.ZF, L.Z1, uv, cuts)
        S.rect(Frame(skirt[k], skirt[(k + 1) % 4]).P, 0.0, fr.L - 2 * d, 0.0, L.ZF, uv)
    S.add(lambda x, y: (x, y, L.ZF), walls, P("dark"), [skirt])
    S.add(lambda x, y: (x, y, 0.0), skirt, P("dark"))
    S.add(lambda x, y: (x, y, L.Z1), outer, P("soffit"), [walls])
    ym = (YF + YR) / 2                          # the roof falls 3 cm from its middle to either side
    a, b, c, f = outer
    roof = flat(L.R["roof"], X0 - e, YF - e)
    S.rect(lambda x, z: (x, a[1], z), a[0], b[0], L.Z1, L.ZE, P("edge"))
    S.rect(lambda x, z: (x, c[1], z), a[0], b[0], L.Z1, L.ZE, P("edge"))
    for x in (a[0], b[0]):
        S.add(lambda y, z, x=x: (x, y, z), [(a[1], L.Z1), (c[1], L.Z1), (c[1], L.ZE), (ym, L.H), (a[1], L.ZE)],
              P("edge"))
    for y0, z0, y1, z1 in ((a[1], L.ZE, ym, L.H), (ym, L.H, c[1], L.ZE)):
        S.add(lambda x, t, y0=y0, z0=z0, y1=y1, z1=z1: (x, y0 + (y1 - y0) * t, z0 + (z1 - z0) * t),
              [(a[0], 0.0), (b[0], 0.0), (b[0], 1.0), (a[0], 1.0)], roof)
    S.build(B)
    B.bm.normal_update()
    return B


def blocks():
    """Concrete blocks under the frame's long beams, before the skirt."""
    out, w, t = [], 0.39, L.SET - 2 * GAP
    for y0 in (YF + GAP, YR - GAP - t):
        for i in range(4):
            x = X0 + 0.01 + i * (XR - X0 - 0.02 - w) / 3
            out.append(K.box(x, x + w, y0, y0 + t, 0.0, L.ZF - GAP, P("conc")))
    return out


# =================================================================== the steps
DOOR = X0 + OPENINGS["door"][1]                 # the door's middle
LAND1 = DOOR + 0.68                             # the landing's right end
FOOT = LAND1 - L.LANDING - (L.RISERS - 1) * L.GOING     # the flight's foot, on the left
W2 = L.STAIR_W / 2
YC = W2 + 0.052                                 # the steps' middle line: their outside is the plan's front
LANE = BK.Place(FOOT, YC)


def _profile():
    r, g, n, m = L.RISE, L.GOING, L.RISERS, L.LANDING
    out = [(0.0, 0.0), (0.0, FLOOR)]
    for i in range(n):                          # the landing, then each tread down
        out += [(m + i * g, (n - i) * r), (m + i * g, (n - i - 1) * r)]
    return out


# up the flight the right hand is on its open side; the "wall" is the landing's end
RAIL = HR.Flight(YC - W2, YC + W2, LAND1, -1.0, _profile(), axis="x", inset=0.03, lean=True)


def steps(level):
    """The open steel flight and its landing (basin_kit's stair, without its
    own railing), and what handrails.py's rail leaves open: a return across
    the landing's end and a knee rail."""
    out = BK.stair(K, LANE, L.RISERS, L.RISE, L.GOING, L.STAIR_W, min(level, 1), L.R["grate"], None,
                   landing=L.LANDING, side=0)
    if level == 3:                              # the landing's four legs, the last solids, as thin ones
        del out[-4:]
        for u in (FOOT + (L.RISERS - 1) * L.GOING + 0.10, LAND1 - 0.06):
            for v in (0.05, 2 * YC - 0.05):
                out.append(K.thin((u, v, 0.0), (u, v, FLOOR - 0.16 - GAP), 0.09, "galv"))
    t, g = HR.RAIL, P("galv")
    x = LAND1 - RAIL.inner                      # the return, over the post at the landing's end
    y0 = RAIL.rail_a() + t / 2 + GAP
    y1 = YF - 0.03
    top = FLOOR + HR.HEIGHT
    yp = y1 - t
    out.append(K.box(x - t / 2, x + t / 2, y0, y1, top - t, top, g))
    out.append(K.box(x - t / 2, x + t / 2, yp, y1, FLOOR + GAP, top - t - GAP, g))
    if level < 3:
        k, z = 0.03, FLOOR + 0.45
        head = sorted(LAND1 - d for d, zf in RAIL.posts() if zf > FLOOR - 0.01)
        a = RAIL.rail_a()
        out.append(K.box(head[0] + t / 2 + GAP, head[1] - t / 2 - GAP, a - k / 2, a + k / 2, z - k, z, g))
        out.append(K.box(x - k / 2, x + k / 2, y0, yp - GAP, z - k, z, g))
    return out


# ================================================================ on the front
CANOPY = (DOOR - 0.85, DOOR + 0.85, 0.08, 2.815, 0.05)  # x, x, its front, its underside at the wall, its fall


def canopy(level):
    """A thin sheet over the door on two struts, falling to the front."""
    x0, x1, y0, z1, fall = CANOPY
    y1, t = YF - GAP, 0.035
    top, under, edge = P("dusty"), P("soffit"), P("edge")
    out = [K.extrude([(y0, z1 - fall), (y1, z1), (y1, z1 + t), (y0, z1 - fall + t)], lambda y, z, x: (x, y, z),
                     x0, x1, [under, edge, top, edge], edge)]
    if level < 3:
        for x in (x0 + 0.08, x1 - 0.08):
            out.append(K.bar((x, YF - 0.022, 2.44), (x, y0 + 0.30, z1 - fall - 0.005), 0.03, 0.03, edge,
                             sides=4 if level == 0 else 3))
    return out


def lamp():
    """A bulkhead lamp by the door, on its handle's side."""
    w, h = L.LAMP
    x0, z = DOOR - 0.76 - w / 2, 2.06
    u, v, _w, _h, p = L.R["lamp"]
    lens = P("lamp")
    return K.box(x0, x0 + w, YF - 0.09, YF - GAP, z, z + h,
                 [lambda co: (u + (co[0] - x0) * p, v + (co[2] - z) * p), lens, P("edge"), lens], P("edge"), lens)


def bench(level):
    """Two planks on two steel legs, under the right window."""
    n, d = L.BENCH
    m = X0 + OPENINGS["winr"][1]
    x0, y0 = m - n / 2, YF - 0.06 - d
    top, wood, g = flat(L.R["bench"], x0, y0), P("wood"), P("galv")
    w = d / 2 - 0.01
    planks = [(y0, y0 + w), (y0 + d - w, y0 + d)] if level < 2 else [(y0, y0 + d)]
    out = [K.box(x0, x0 + n, a, b, 0.41, 0.45, wood, top, wood) for a, b in planks]
    for x in (x0 + 0.18, x0 + n - 0.24):
        out.append(K.box(x, x + 0.06, y0 + 0.03, y0 + d - 0.03, 0.0, 0.41 - GAP, g))
    return out


def scraper(level):
    """The boot scraper by the steps' foot: a tray, a brush on either side,
    the blade between them."""
    x0, x1, y0, y1 = FOOT - 0.62, FOOT - 0.20, 0.36, 0.66
    b, g = P("bristle"), P("galv")
    if level == 3:
        return [K.box(x0, x1, y0, y1, 0.0, 0.18, b)]
    out = [K.box(x0, x1, y0, y1, 0.0, 0.03, g, b, b)]
    for a in (x0, x1 - 0.07):
        out.append(K.box(a, a + 0.07, y0, y1, 0.03 + GAP, 0.24, b))
    if level < 2:
        out.append(K.box((x0 + x1) / 2 - 0.006, (x0 + x1) / 2 + 0.006, y0 + 0.02, y1 - 0.02, 0.03 + GAP, 0.13, g))
    return out


# =============================================================== on the gable
UNIT_X, UNIT_Y, UNIT_Z = (XR + 0.06, 8.58), 2.55, 0.95     # the heat pump: from the wall and its face, its near side, its foot
FLUE_Y, FLUE_R, FLUE_TOP = YF + 0.85, 0.055, 3.52


def gable(level):
    """The heat pump's outdoor unit on two brackets, its pipes' cover up the
    wall, and the heater's thin flue with its rain cap."""
    cab, g = P("cab"), P("galv")
    (x0, x1), y, z = UNIT_X, UNIT_Y, UNIT_Z
    w, h = L.UNIT
    u, v, _w, _h, p = L.R["unit"]
    face = lambda co: (u + (co[1] - y) * p, v + (co[2] - z) * p)     # noqa: E731
    out = [K.box(x0, x1, y, y + w, z, z + h, [cab, face, cab, cab], cab, cab)]
    if level < 3:
        for q in (y + 0.10, y + w - 0.14):
            out.append(K.box(XR + GAP, x1 - 0.03, q, q + 0.04, z - 0.05, z - GAP, g))
        out.append(K.box(XR + GAP, XR + 0.055, y + w - 0.12, y + w - 0.04, z + 0.06, 2.45, cab))
    n = (10, 8, 6, 4)[level]
    x, r = XR + 0.125, true_r(FLUE_R, n)
    out.append(K.pipe([(XR + GAP, FLUE_Y, 1.75)][:level < 3] + [(x, FLUE_Y, 1.75), (x, FLUE_Y, FLUE_TOP)], r, n, g,
                      smooth=level < 2))
    c = true_r(0.10, n)
    out.append(K.turned(x, FLUE_Y, [(0.6 * r, FLUE_TOP + GAP), (0.6 * r, FLUE_TOP + 0.05), (c, FLUE_TOP + 0.05),
                                    (0.02, FLUE_TOP + 0.11)], n, [P("dark"), P("dark"), g], g, P("dark"), smooth=False))
    return out


# ======================================================= on the rear and the roof
METER = (1.05, 1.05, 0.15)                      # its middle from the rear's left end, its foot, how far it stands out
VENT = (6.35, 3.20)


def rear(level):
    """The electric meter's box and the cable's pipe down to the ground."""
    w, h = L.METER
    s, z, d = METER
    x = XR - s
    u, v, _w, _h, p = L.R["meter"]
    face = lambda co: (u + (x + w / 2 - co[0]) * p, v + (co[2] - z) * p)     # noqa: E731
    cab, g = P("cab"), P("galv")
    return [K.box(x - w / 2, x + w / 2, YR + GAP, YR + d, z, z + h, [cab, cab, face, cab], P("dusty"), cab),
            K.box(x - 0.03, x + 0.03, YR + 0.02, YR + 0.08, 0.0, z - GAP, g)]


def roof_z(y):
    ym, half = (YF + YR) / 2, (YR - YF) / 2 + L.EDGE
    return L.H - (L.H - L.ZE) * abs(y - ym) / half


def on_roof(level):
    """A lifting eye at each corner and one vent cowl."""
    out = []
    n = (8, 6, 6, 4)[level]
    x, y = VENT
    r, c, z = true_r(0.06, n), true_r(0.11, n), roof_z(y) + 0.012
    out.append(K.turned(x, y, [(r, z), (r, z + 0.16), (c, z + 0.16), (0.4 * c, z + 0.24)], n,
                        [P("galv"), P("galvd"), P("galv")], P("galv"), P("dark"), smooth=False))
    if level < 3:
        for x in (X0 + 0.10, XR - 0.10):
            for y in (YF + 0.10, YR - 0.10):
                z = roof_z(y) + 0.004
                for q in (y - 0.055, y + 0.03) if level < 2 else ():
                    out.append(K.box(x - 0.012, x + 0.012, q, q + 0.025, z, z + 0.07, P("edge")))
                if level < 2:
                    out.append(K.box(x - 0.012, x + 0.012, y - 0.055, y + 0.055, z + 0.07 + GAP, z + 0.10, P("edge")))
                else:
                    out.append(K.box(x - 0.012, x + 0.012, y - 0.055, y + 0.055, z, z + 0.10, P("edge")))
    return out


# ================================================================== assembly
def build_lod(level):
    groups = {"cabin": [cabin(level)], "blocks": blocks(), "steps": steps(level), "canopy": canopy(level),
              "lamp": [lamp()], "bench": bench(level), "scraper": scraper(level), "gable": gable(level),
              "rear": rear(level), "roof": on_roof(level)}
    kit = HR.solids([RAIL], level, PAINT, modes=(True,) * 4)
    if os.environ.get("TRIS"):
        print("TRIS", level, {k: sum(len(f.verts) - 2 for B in v for f in B.bm.faces) for k, v in groups.items()},
              "rail", sum(len(f.verts) - 2 for M, _n in kit for f in M.bm.faces))
    return MB.assemble("%s_LOD%d" % (L.ASSET, level), [B for v in groups.values() for B in v], kit)


# ==================================================================== checks
def check_layout():
    """What has to agree before any geometry is worth looking at."""
    bad = []
    for name, (_p, _q, items) in L.WALLS.items():
        rects = [(o[0], (o[1] - o[3] / 2 - L.CASE, o[1] + o[3] / 2 + L.CASE, o[2] - L.CASE, o[2] + o[4] + L.CASE))
                 for o in items]
        for i, (n, r) in enumerate(rects):
            bad += ["%s: %s and %s are within 0.3 m" % (name, n, m) for m, q in rects[i + 1:] if SB.overlap(r, q, 0.3)]
            if r[0] < 0.4 or r[1] > FRAMES[name].L - 0.4 or r[3] > L.Z1 - 0.1:
                bad.append("%s: %s crowds the wall's end or the roof" % (name, n))
    bad += HR.problems(RAIL, "the handrail")
    x0, x1 = DOOR - 0.5 - L.CASE, DOOR + 0.5 + L.CASE
    if LAND1 - L.LANDING > x0 or LAND1 - RAIL.inner - HR.RAIL / 2 < x1:
        bad.append("the landing or its end rail crowds the door")
    if CANOPY[3] < OPENINGS["door"][2] + 2.10 + L.CASE:
        bad.append("the canopy hides the door's head")
    size = (UNIT_X[1], YR + METER[2])
    if any(not m - 0.2 <= v <= m for v, m in zip(size, PLAN)):
        bad.append("the plan is %.3f x %.3f" % size)
    if abs(YC - W2 - 0.052) > 1e-6 or YC + W2 + 0.052 > YF - GAP:
        bad.append("the steps run into the wall")
    return bad


def build_all():
    """Build every tier; the tier bookkeeping is asset_build's."""
    return BUILD.build_all(check_layout, build_lod)


# ===================================================================== facts
def facts():
    """The facts sidecar's per-asset half, in the build frame: one floor, one
    door. Inside its walls, 0.15 m thick."""
    t = 0.15
    _n, s, z, w, h = OPENINGS["door"]
    return {
        "hero": False, "dwellings": 0,
        "footprint": [(X0, YF), (XR, YF), (XR, YR), (X0, YR)],
        "storeys": [(FLOOR, (XR - X0 - 2 * t) * (YR - YF - 2 * t))],
        "doors": [model_facts.wall_door("entrance", "entrance", *L.WALLS["front"][:2], s, z, w, h, True)],
        "passages": [],
    }


if __name__ == "__main__":
    BUILD.main(build_all, facts)
