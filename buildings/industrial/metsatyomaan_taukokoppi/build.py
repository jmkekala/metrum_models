# SPDX-License-Identifier: GPL-3.0-or-later

"""Deterministic rebuild of metsatyomaan_taukokoppi, all four LOD tiers.

    blender --background source.blend --python build.py

builds, exports, renders preview.png and variants.png, and writes the facts
sidecar; `-- facts` and `-- variants` after it do one thing alone. Bake the
textures first (python3 facade_atlas.py export): the UVs index into the
atlas, and the renders read it.

The break cabin of a logging landing: a sheet-clad box on two timber skids cut
up like a sledge's runners, open underneath, its roof falling to the rear, a
door up one step and one broad window beside it. Build frame: x along the
front from the skids' left ends, y back from the step's outer edge, z up
(facade_atlas.py); asset_build moves the pivot to the plan's centre.

Construction. The cabin with its floor frame and roof is one closed shell;
everything else is a closed solid of its own, GAP or more apart from it
(mill_build). The skids set the plan's sides, the step its front and the
lead's box its rear, on every tier.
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
import mill_build as MB  # noqa: E402
import model_facts  # noqa: E402
import shell_build as SB  # noqa: E402
from mill_build import GAP, true_r  # noqa: E402
from shell_build import Frame  # noqa: E402

asset_build.check_toolchain()
BUILD = asset_build.Asset(L.ASSET, HERE, L.VARIANTS, L.DEFAULT_VARIANT, tint=L.LIT_FACTOR)
K = MB.Kit(L.ATLAS, L.R, L.PATCHES)
P = K.P

X0, XR, YF, YR, ZF, FLOOR = L.X0, L.XR, L.YF, L.YR, L.ZF, L.FLOOR
FRAMES = {n: Frame(*w[:2]) for n, w in L.WALLS.items()}
OPENINGS = {o[0]: o for w in L.WALLS.values() for o in w[2]}
DOOR = X0 + OPENINGS["door"][1]                 # the door's middle


def face(name, u, v):
    """Region *name* on a small face: u(co), v(co) metres from its corner."""
    x, y, _w, _h, p = L.R[name]
    return lambda co: (x + u(co) * p, y + v(co) * p)


def picture(name):
    """Wall *name*'s picture: s along the wall, z from the frame's underside."""
    fr = FRAMES[name]
    return face(name, fr.s_of, lambda co: co[2] - ZF)


# =================================================================== the cabin
def cabin(level):
    """The floor frame, the walls and the roof as one solid. Openings are cut
    back through LOD2; what lies behind and beside a cut is the same."""
    S, B = MB.Shell(), K.builder()
    walls = [(X0, YF), (XR, YF), (XR, YR), (X0, YR)]
    a, b = X0 - L.EAVE_S, XR + L.EAVE_S
    c, d = YF - L.EAVE_F, YR + L.EAVE_R
    outer = [(a, c), (b, c), (b, d), (a, d)]
    under = lambda y: L.roof_z(y) - L.ROOF_T    # noqa: E731
    for k, name in enumerate(("front", "right", "rear", "left")):
        fr, uv = FRAMES[name], picture(name)
        cuts = []
        for o, s, z, w, h in L.WALLS[name][2] if level < 3 else ():
            rect = SB.rect_poly((s - w / 2, s + w / 2, z, z + h))
            deep = L.DOOR_D if o == "door" else L.WIN_D
            SB.recess(B, fr, rect, 0.0, -deep, uv, [P("dusty")] + [P("reveal")] * 3)
            cuts.append(rect)
        y0, y1 = walls[k][1], walls[(k + 1) % 4][1]
        S.add(fr.P, [(0.0, ZF), (fr.L, ZF), (fr.L, under(y1)), (0.0, under(y0))], uv, cuts)
    S.add(lambda x, y: (x, y, ZF), walls, P("dark"))
    S.add(lambda x, y: (x, y, under(y)), outer, P("soffit"), [walls])
    S.add(lambda x, y: (x, y, L.roof_z(y)), outer, face("roof", lambda co: co[0] - a, lambda co: co[1] - c))
    for i in range(4):
        (xa, ya), (xb, yb) = outer[i], outer[(i + 1) % 4]
        S.add(lambda t, u, xa=xa, ya=ya, xb=xb, yb=yb: (
            xa + (xb - xa) * t, ya + (yb - ya) * t, under(ya + (yb - ya) * t) + L.ROOF_T * u),
            [(0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0)], P("edge"))
    S.build(B)
    B.bm.normal_update()
    return B


# =================================================================== the skids
SKIDS = (YF + 0.08, YR - 0.08 - 0.16)           # their near sides
SKID_W, SKID_H = 0.16, L.SKID_T


def skids(level):
    """Two squared logs, their ends cut up, a towing loop on each end, and
    five bearers across them under the floor frame, the ground seen between.
    On LOD3 the bearers and the dark between them are the skid's picture."""
    out = []
    n, w = L.LONG, L.SKID + 0.02
    ring = [(0.18, 0.0), (n - 0.18, 0.0), (n, 0.075), (n, SKID_H), (0.0, SKID_H), (0.0, 0.075)]
    wood, end, g = P("wood"), P("end"), P("galvd")
    skins = [end, end, end, wood, end, end]
    if level == 3:
        t = ZF - GAP
        ring[4:4] = [(n - w, SKID_H), (n - w, t), (w, t), (w, SKID_H)]
        skins[4:4] = [P("dark")] * 3 + [wood]
    side = face("skid", lambda co: co[0], lambda co: co[2])
    for y in SKIDS:
        out.append(K.extrude(ring, lambda x, z, t: (x, t, z), y, y + SKID_W, skins, side))
        m, z = y + SKID_W / 2, SKID_H + GAP
        for x in (0.060, n - 0.060) if level < 3 else ():
            if level == 2:
                out.append(K.box(x - 0.010, x + 0.010, m - 0.05, m + 0.05, z, z + 0.09, g))
            else:
                out.append(K.pipe([(x, m - 0.045, z), (x, m - 0.045, z + 0.08), (x, m + 0.045, z + 0.08),
                                   (x, m + 0.045, z)], 0.012, 4 - level, g, smooth=False))
    if level < 3:
        for x in L.BEARERS:
            out.append(K.box(x, x + L.BEAR_W, SKIDS[0] + 0.01, SKIDS[1] + SKID_W - 0.01, SKID_H + GAP, ZF - GAP, wood,
                             wood, P("dark")))
    return out


# ================================================================ on the front
def step():
    """One grated tread on two steel cheeks, its rear 5 cm off the wall."""
    x0, x1, z = DOOR - L.STEP_W / 2, DOOR + L.STEP_W / 2, L.STEP_Z
    t, g, d = 0.05, P("galvd"), L.STEP_D
    out = [K.box(x0, x1, 0.0, d, z - 0.045, z, P("galv"), face("grate", lambda co: co[0] - x0, lambda co: co[1]),
                 P("dark"))]
    for x in (x0 + 0.02, x1 - 0.02 - t):
        out.append(K.box(x, x + t, 0.02, d - 0.02, 0.0, z - 0.045 - GAP, g))
    return out


CANOPY = (DOOR - 0.62, DOOR + 0.62, 0.06, 2.50, 0.06)   # x, x, its front, its underside at the wall, its fall


def canopy(level):
    """A thin sheet over the door on two struts, falling to the front."""
    x0, x1, y0, z1, fall = CANOPY
    y1, t = YF - GAP, 0.03
    top, under, edge = P("dusty"), P("soffit"), P("edge")
    out = [K.extrude([(y0, z1 - fall), (y1, z1), (y1, z1 + t), (y0, z1 - fall + t)], lambda y, z, x: (x, y, z),
                     x0, x1, [under, edge, top, edge], edge)]
    if level < 2:
        for x in (x0 + 0.05, x1 - 0.05):
            out.append(K.bar((x, YF - 0.022, 2.22), (x, y0 + 0.10, z1 - fall - 0.012), 0.025, 0.025, edge,
                             sides=4 if level == 0 else 3))
    return out


def lamp():
    """A bulkhead lamp by the door, on its handle's side."""
    w, h = L.LAMP
    x0, z = DOOR + 0.70, 1.98
    lens = P("lamp")
    return K.box(x0, x0 + w, YF - 0.09, YF - GAP, z, z + h,
                 [face("lamp", lambda co: co[0] - x0, lambda co: co[2] - z), lens, P("edge"), lens], P("edge"), lens)


def sills(level):
    """The windows' sill flashings, under their casings."""
    out = []
    if level == 3:
        return out
    for wall, key in (("front", "win"), ("right", "gwin")):
        fr = FRAMES[wall]
        _n, s, z, w, _h = OPENINGS[key]
        a, b, zt = s - w / 2 - L.CASE, s + w / 2 + L.CASE, z - 0.012
        ring = [(GAP, zt - 0.03), (0.05, zt - 0.03), (0.05, zt - 0.015), (GAP, zt)]
        out.append(K.extrude(ring, lambda o, zz, t, fr=fr: fr.P(t, zz, o), a, b, P("edge"), P("edge")))
    return out


# ================================================== on the rear and the roof
FLUE = (X0 + 0.75, YR - 0.45, 0.065, 2.745)     # its middle, radius, top


def flue(level):
    """The stove's short pipe, open at the top round a sooted flue: it stands
    no higher than a lorry's load allows. A collar sheds the rain at its foot."""
    n = (10, 8, 6, 4)[level]
    x, y, r, top = FLUE
    r, z, g, soot = true_r(r, n), L.roof_z(y - 0.12) + 0.003, P("galv"), P("dark")
    i = r * 0.80
    rings, skins = [(r, z), (r, top), (i, top), (i, top - 0.16)], [g, g, soot]
    if level < 2:
        c = true_r(0.105, n)
        rings, skins = [(c, z), (r, z + 0.05)] + rings[1:], [P("galvd")] + skins
    return K.turned(x, y, rings, n, skins, soot, soot, smooth=False)


INLET = (3.30, 1.10, 0.12)                      # its middle from the rear's left end, its foot, how far it stands out


def inlet():
    """The generator lead's box on the rear."""
    w, h = L.INLET
    s, z, d = INLET
    x = XR - s
    cab = P("cab")
    front = face("inlet", lambda co: x + w / 2 - co[0], lambda co: co[2] - z)
    return K.box(x - w / 2, x + w / 2, YR + GAP, YR + d, z, z + h, [cab, cab, front, cab], P("dusty"), cab)


# ================================================================== assembly
def build_lod(level):
    groups = {"cabin": [cabin(level)], "skids": skids(level), "step": step(), "canopy": canopy(level),
              "lamp": [lamp()], "sills": sills(level), "flue": [flue(level)], "inlet": [inlet()]}
    if os.environ.get("TRIS"):
        print("TRIS", level, {k: sum(len(f.verts) - 2 for B in v for f in B.bm.faces) for k, v in groups.items()})
    return MB.assemble("%s_LOD%d" % (L.ASSET, level), [B for v in groups.values() for B in v])


# ==================================================================== checks
def check_layout():
    """What has to agree before any geometry is worth looking at."""
    bad = []
    for name, (_p, _q, items) in L.WALLS.items():
        rects = [(o[0], (o[1] - o[3] / 2 - L.CASE, o[1] + o[3] / 2 + L.CASE, o[2] - L.CASE, o[2] + o[4] + L.CASE))
                 for o in items]
        for i, (n, r) in enumerate(rects):
            bad += ["%s: %s and %s are within 0.3 m" % (name, n, m) for m, q in rects[i + 1:] if SB.overlap(r, q, 0.3)]
            if r[0] < 0.4 or r[1] > FRAMES[name].L - 0.4 or r[3] > L.roof_z(YR) - L.ROOF_T - 0.02:
                bad.append("%s: %s crowds the wall's end or the roof" % (name, n))
    if OPENINGS["door"][4] < 2.0:
        bad.append("the door's leaf is under 2.00 m")
    if max(L.STEP_Z, FLOOR - L.STEP_Z) > 0.20 or L.STEP_D < 0.28:
        bad.append("the step is too high or too shallow")
    if CANOPY[3] - CANOPY[4] < FLOOR + 2.0 + L.CASE:
        bad.append("the canopy hides the door's head")
    if FLUE[3] > 2.75 or FLUE[3] - 0.16 < L.roof_z(FLUE[1]):
        bad.append("the flue is too high, or its floor lies under the roof")
    return bad


def build_all():
    """Build every tier; the tier bookkeeping is asset_build's."""
    return BUILD.build_all(check_layout, build_lod)


# ===================================================================== facts
def facts():
    """The facts sidecar's per-asset half, in the build frame: one floor, one
    door. Inside its walls, 0.10 m thick."""
    t = 0.10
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
