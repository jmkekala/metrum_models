# SPDX-License-Identifier: GPL-3.0-or-later

"""Deterministic rebuild of kaasukello_soihtu, all four LOD tiers.

    blender --background source.blend --python build.py

builds, exports, renders preview.png and variants.png, and writes the facts
sidecar; `-- facts` and `-- variants` after it do one thing alone. Bake the
textures first (python3 facade_atlas.py export): the UVs index into the
atlas, and the renders read it.

The gas store of a wastewater plant: a double-membrane dome held down on a
concrete ring, the blower that keeps its outer skin tight, the gas line along
its right side with a relief pot, and the flare on a railed slab in the front
right corner. Build frame: x along the front from its left end, y back from the
front plane, z up (facade_atlas.py); asset_build moves the pivot to the plan's
centre.

Construction. Disjoint closed solids in one mesh, GAP apart (mill_build). The
dome's own corners at its widest ring lie on the plan's left and rear sides and
the flare's slab sets the front and the right, on every tier.
"""

import importlib
import math
import os
import sys

from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import facade_atlas as L  # noqa: E402  (layout constants shared with the atlas)
importlib.reload(L)       # an interactive session must not keep a stale layout

sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "scripts"))
import asset_build  # noqa: E402
import mill_build as MB  # noqa: E402
import shell_build as SB  # noqa: E402
from mill_build import GAP, RAIL_H, true_r  # noqa: E402

asset_build.check_toolchain()
BUILD = asset_build.Asset(L.ASSET, HERE, L.VARIANTS, L.DEFAULT_VARIANT, tint=L.LIT_FACTOR)
K = MB.Kit(L.ATLAS, L.R, L.PATCHES)
P = K.P

XE = YE = 8.96                                  # the plan's far sides
CX, CY = L.R_DOME, YE - L.R_DOME                # the dome's middle
SX, SY = XE - L.SLAB, L.SLAB                    # the slab's left side and its rear
FX, FY = (SX + XE) / 2, SY / 2                  # the flare's middle


def region(name, u, v):
    """A UV function: u(co) and v(co) metres into region *name*."""
    x, y, _w, _h, p = L.R[name]
    return lambda co: (x + u(co) * p, y + v(co) * p)


def on_dome(az, el, out=0.0):
    """The point *out* from the dome's skin at that bearing and elevation."""
    a, e, r = math.radians(az), math.radians(el), L.R_DOME + out
    return Vector((CX + r * math.cos(e) * math.cos(a), CY + r * math.cos(e) * math.sin(a), L.Z_MID + r * math.sin(e)))


# =================================================================== the dome
# sides, a multiple of 4 and of the gores: corners on the axes, seams on edges
SIDES = (80, 60, 40, 20)
LEVELS = ((-14.0, -7.0, 0.0, 8.5, 17.0, 25.5, 34.0, 42.0, 50.0, 58.0, 66.0, 74.0, 82.0),
          (-11.0, 0.0, 11.0, 22.0, 33.0, 44.0, 54.0, 64.0, 74.0), (0.0, 14.5, 29.0, 44.0, 59.0, 74.0),
          (0.0, 20.0, 39.0, 57.0, 74.0))


def dome(level):
    """The concrete ring, the clamping ring and the fabric as one solid, the
    sphere smooth and closed in a point at the crown."""
    n = SIDES[level]
    B = K.builder()

    def ring(r, z):
        return [(x, y, z) for x, y in SB.circle(CX, CY, r, n, 0.0)]

    def fabric(co):
        return L.dome_v(math.degrees(math.asin((co[2] - L.Z_MID) / L.R_DOME)))

    def concrete(co):
        return L.RING_Y0 + co[2] * L.PPM
    edge = L.Z_CLAMP - L.Z_RING

    def clamp_side(co):
        return L.CLAMP_Y0 + (co[2] - L.Z_RING) * L.PPM

    def clamp_top(co):
        r = math.hypot(co[0] - CX, co[1] - CY)
        return L.CLAMP_Y0 + (edge + L.R_CLAMP - r) * L.PPM
    # (radius, height, skin of the band below): ("wrap", row) runs round on the atlas's bands
    rows = [(L.R_RING, 0.0, None), (L.R_RING, L.Z_RING, ("wrap", concrete))]
    if level < 3:
        rows += [(L.R_CLAMP, L.Z_RING, P("conct")), (L.R_CLAMP, L.Z_CLAMP, ("wrap", clamp_side)),
                 (L.R_FOOT, L.Z_CLAMP, ("wrap", clamp_top))]
    else:                                       # the ledge and the clamp as one slope, as dark as their steps
        rows += [(L.R_FOOT, L.Z_CLAMP, P("raild"))]
    crown = region("crown", lambda co: co[0] - CX + L.CROWN / 2, lambda co: co[1] - CY + L.CROWN / 2)
    for el in LEVELS[level]:
        a = math.radians(el)
        rows.append((L.R_DOME * math.cos(a), L.Z_MID + L.R_DOME * math.sin(a), ("wrap", fabric) if el <= L.EL_CAP else crown))
    rings = [ring(r, z) for r, z, _s in rows]
    for a, b, (_r, _z, skin) in zip(rings, rings[1:], rows[1:]):
        for k in range(n):
            j = (k + 1) % n
            q = [a[k], a[j], b[j], b[k]]
            uv = skin
            if isinstance(skin, tuple):
                uv = [(i / n * L.TURNS * L.ATLAS, skin[1](co)) for i, co in zip((k, k + 1, k + 1, k), q)]
            B.face(q, uv, True)
    top = (CX, CY, L.Z_MID + L.R_DOME)
    for k in range(n):
        B.face([rings[-1][k], rings[-1][(k + 1) % n], top], crown, True)
    B.face(list(reversed(rings[0])), P("conc"))
    for e in B.bm.edges:                        # the foot's ledges sharp, the fabric smooth throughout
        v, o = e.verts
        e.smooth = not (abs(v.co.z - o.co.z) < 1e-6 and v.co.z < L.Z_CLAMP + 1e-4)
    B.smooth = True
    return B


def fittings(level):
    """On the fabric: the port one looks at the inner skin through, the air
    inlet's collar, and at the rear the outlet that holds the pressure."""
    az, el = -72.0, 41.0
    if level == 3:                              # the port alone
        a, b = on_dome(az, el, 0.02), on_dome(az, el, 0.07)
        return [K.bar(a, b, 0.40, 0.40, P("rubber"), sides=3)]
    out, n = [], (12, 8, 5)[level]
    if level < 2:
        out.append(K.pipe([on_dome(az, el, 0.003), on_dome(az, el, 0.05)], 0.24, n + 4, P("rail")))
        out.append(K.pipe([on_dome(az, el, 0.05 + GAP), on_dome(az, el, 0.06)], 0.17, n + 4, P("rubber")))
    else:
        out.append(K.pipe([on_dome(az, el, 0.01), on_dome(az, el, 0.06)], 0.19, 6, P("rubber")))
    out.append(K.pipe([on_dome(IN_AZ, IN_EL, 0.004), on_dome(IN_AZ, IN_EL, COLLAR)], 0.14, n, P("rail")))
    az, el = 118.0, -11.0
    p = on_dome(az, el, 0.26)
    out.append(K.pipe([on_dome(az, el, 0.004), p, p - Vector((0, 0, 0.34))], 0.13, n, P("rail")))
    return out


# ==================================================================== the air
IN_AZ, IN_EL, COLLAR = -127.0, -11.0, 0.16      # where the hose meets the fabric
BX, BY = (0.40, 1.30), (0.36, 0.96)             # the blower's box
PAD_Z = 0.10


def box_fronts(x, y, z0, z1, name, faces, rest, top, bottom=None):
    """A box with region *name* on its *faces*, given by number: front, right,
    rear, left."""
    w = L.R[name][2] / L.R[name][4]
    ring = [(x[0], y[0]), (x[1], y[0]), (x[1], y[1]), (x[0], y[1])]
    fit = [w / (x[1] - x[0]), w / (y[1] - y[0])] * 2        # the picture across a narrower side
    us = [lambda co: (co[0] - x[0]) * fit[0], lambda co: (co[1] - y[0]) * fit[1],
          lambda co: (x[1] - co[0]) * fit[0], lambda co: (y[1] - co[1]) * fit[1]]
    sides = [region(name, us[i], lambda co: co[2] - z0) if i in faces else rest for i in range(4)]
    return SB.prism(K.builder(), ring, z0, z1, sides, top, bottom or rest)


def air(level):
    """The blower in its box on a pad, and its hose up and over to the dome."""
    out, cab = [], P("cab")
    z = PAD_Z + GAP if level < 3 else 0.0
    if level < 3:
        out.append(K.box(BX[0] - 0.15, BX[1] + 0.15, BY[0] - 0.15, BY[1] + 0.15, 0.0, PAD_Z, P("conc"), P("conct"), P("conc")))
    top = PAD_Z + L.BLOWER[1]
    out.append(box_fronts(BX, BY, z, top, "blower", (0, 2) if level < 3 else (0,), cab, cab))
    a, b = Vector((1.02, 0.66, top + GAP)), on_dome(IN_AZ, IN_EL, COLLAR + GAP)
    up, n = Vector((0.0, 0.0, 1.0)), (b - on_dome(IN_AZ, IN_EL)).normalized()
    if level == 3:
        a, b = a + up * 0.09, b - n * 0.08
    p, q = (a + up * 0.10, b + n * 0.08) if level < 3 else (a, b)     # square to what they stand on
    c = [p, p + up * 0.80, q + n * 0.45, q]
    m = (9, 6, 4, 2)[level]
    pts = [sum((c[i] * k for i, k in enumerate(((1 - t) ** 3, 3 * t * (1 - t) ** 2, 3 * t * t * (1 - t), t ** 3))), Vector())
           for t in (i / m for i in range(m + 1))]
    pts = [a] + pts + [b] if level < 3 else pts
    out.append(K.pipe(pts, 0.10, (12, 8, 5, 3)[level], P("rubber"), smooth=level < 3))
    return out


# ==================================================================== the gas
GX, GZ, R_GAS = 8.40, 0.96, 0.11                # the line's place, height and radius: the digester's pipe's
POT_Y, POT_R, POT_H = 6.10, 0.25, 1.35          # the relief pot
Y_TEE, Y_IN = 5.30, 7.75                        # where the dome's own pipe joins, and where the line leaves the ground
WHEEL_Y = 4.60                                  # the stop valve
TRAP = (3.75, 3.20)                             # the flame trap's ends
ENTRY = L.R_FLARE + 0.018


def gas(level):
    """Out of the ground at the rear, through the relief pot, past the dome's
    own pipe and the flame trap, and between the rails into the flare."""
    n, near, out = (12, 8, 5, 3)[level], level < 2, []
    r, gal, steel = R_GAS * (1.0 if level < 3 else 1.15), P("rail"), P("steel")

    def pipe(pts, r, uv=gal):
        out.append(K.pipe(pts, r, n, uv, smooth=level < 3))
    pr = POT_R + 0.02
    pipe([(GX, Y_IN, 0.0), (GX, Y_IN, GZ), (GX, POT_Y + pr, GZ)], r)
    run = [(GX, POT_Y - pr, GZ), (GX, 2.75, GZ), (FX, 2.36, GZ), (FX, FY + ENTRY, GZ)]
    if level < 3:
        pipe([run[0], (GX, TRAP[0] + GAP, GZ)], r)
        pipe([(GX, TRAP[0], GZ), (GX, TRAP[1], GZ)], 0.20, steel)
        pipe([(GX, TRAP[1] - GAP, GZ)] + run[1:], r)
    else:
        pipe(run, r)
    if level < 3:                               # the relief pot, its vent the line's highest point
        m = (16, 10, 6)[level]
        rings = [(POT_R, 0.0), (POT_R, POT_H), (0.055, POT_H + 0.13), (0.055, 2.92), (0.11, 2.94), (0.11, 3.02)]
        if level == 2:
            rings = rings[:3] + [(0.06, 3.02)]
        out.append(K.turned(GX, POT_Y, [(true_r(q, m), z) for q, z in rings], m, [steel] * 2 + [gal] * 3, gal, steel))
        x0 = CX + math.sqrt(L.R_RING ** 2 - (Y_TEE - CY) ** 2) + 0.012
        pipe([(x0, Y_TEE, 0.21), (GX, Y_TEE, 0.21), (GX, Y_TEE, GZ - R_GAS - 0.004)], R_GAS)
    else:
        out.append(K.box(GX - 0.21, GX + 0.21, POT_Y - 0.21, POT_Y + 0.21, 0.0, POT_H, steel))
        out.append(K.thin((GX, POT_Y, POT_H + GAP), (GX, POT_Y, 3.02), 0.13))
    if level < 2:
        for y in (7.20, 4.35, 2.90):            # its stands
            out.append(K.bar((GX, y, 0.0), (GX, y, GZ - R_GAS * 1.04), 0.09, 0.09, P("steeld"), up=(0, 1, 0), sides=4))
        pipe([(GX, WHEEL_Y, GZ + R_GAS + 0.003), (GX, WHEEL_Y, GZ + 0.30)], 0.05, steel)
    if level < 3:                               # the stop valve's wheel, on that stem
        pipe([(GX, WHEEL_Y, GZ + 0.30 + GAP), (GX, WHEEL_Y, GZ + 0.335)], 0.15, P("yellow"))
    else:
        out.append(K.thin((GX, WHEEL_Y, GZ + 0.22), (GX, WHEEL_Y, GZ + 0.33), 0.27, "yellow"))
    return out


# ================================================================== the flare
RAIL_IN = 0.06                                  # its posts' line, from the slab's edge
GATE = (0.55, 1.35)                             # the opening in the left side
CAB_X, CAB_Y, CAB_Z = (6.24, 6.84), (0.32, 0.64), 0.14     # the control cabinet, left of the gate
LAMP_Z = 2.62


def flare(level):
    n, out = (20, 16, 12, 5)[level], []
    slab = region("slab", lambda co: co[0] - SX, lambda co: co[1])
    out.append(K.box(SX, XE, 0.0, SY, 0.0, L.Z_SLAB, P("conc"), slab, P("conc")))
    x, y, w, _h, p = L.R["flare"]

    def shroud(t, z):
        return x + t * w, y + (z - L.Z_SLAB) * p
    r, z0, top = L.R_FLARE, L.Z_SLAB + GAP, L.Z_FLARE
    st, dk, wrap = P("stain"), P("dark"), ("wrap", shroud)
    if level < 2:
        rings = [(r + 0.09, z0), (r + 0.09, z0 + 0.03), (r, z0 + 0.03), (r, top), (r - 0.03, top), (r - 0.03, top - 1.0)]
        skins = [st, st, wrap, P("steeld"), dk]
    else:
        rings, skins = [(r, z0), (r, top), (r - 0.03, top), (r - 0.05, top - 0.8)], [wrap, P("steeld"), dk]
    out.append(K.turned(FX, FY, [(true_r(q, n), z) for q, z in rings], n, skins, dk, st))
    f = r + 0.025                               # its lamp, over the slab's front
    if level < 3:
        out.append(K.box(FX - 0.15, FX + 0.15, FY - f - 0.14, FY - f, LAMP_Z, LAMP_Z + 0.11, P("lamp"), P("steeld"), P("lamp")))
    else:
        out.append(K.bar(*((FX + x, FY - f - 0.07, LAMP_Z + 0.055) for x in (-0.15, 0.15)), 0.14, 0.13, P("lamp"), sides=3))
    if level < 2:                               # the pilot's thin line up its side and in over the burner
        def by(d, z):
            return FX + d * 0.7071, FY + d * 0.7071, z
        out.append(K.pipe([by(r + 0.13, L.Z_SLAB + GAP), by(r + 0.13, 4.55), by(r + 0.008, 4.55)], 0.022, 5 - level, P("rail")))
    return out


def rail(level):
    """The low guard rail round the slab, open at the gate."""
    e, z = RAIL_IN, L.Z_SLAB
    a, b, c, d = SX + e, XE - e, e, SY - e
    ring = [(a, c), (b, c), (b, d), (a, d), (a, GATE[1]), (a, GATE[0])]
    if level < 2:
        ring[1:1] = [(FX, c)]
        ring[3:3] = [(b, FY)]
    skip = len(ring) - 2
    if level == 3:
        return [K.hoop([(a, c), (b, c), (b, d), (a, d)], z + RAIL_H, 0.07, 0.07, P("rail"), 0.04)]
    out = K.railing(ring, z, min(level, 1), skip=skip, middles=False)
    return out


def cabinet(level):
    x, y, z = CAB_X, CAB_Y, CAB_Z
    out = []
    if level < 3:
        out.append(K.box(x[0] - 0.08, x[1] + 0.08, y[0] - 0.08, y[1] + 0.08, 0.0, z, P("conc"), P("conct"), P("conc")))
        z += GAP
    else:
        z = 0.0
    out.append(box_fronts(x, y, z, CAB_Z + L.CABINET[1], "cabinet", (0,), P("cab"), P("cab")))
    return out


# ================================================================== assembly
def groups(level):
    return {"dome": [dome(level)], "fittings": fittings(level), "air": air(level), "gas": gas(level),
            "flare": flare(level), "rail": rail(level), "cabinet": cabinet(level)}


def build_lod(level):
    parts = groups(level)
    if os.environ.get("TRIS"):
        print("TRIS", level, {k: sum(len(f.verts) - 2 for B in v for f in B.bm.faces) for k, v in parts.items()})
    return MB.assemble("%s_LOD%d" % (L.ASSET, level), [B for v in parts.values() for B in v])


# ==================================================================== checks
def check_layout():
    """What has to agree before any geometry is worth looking at."""
    bad = []
    if any(n % 4 or n % L.GORES for n in SIDES):
        bad.append("a tier's sides miss the plan's axes or the fabric's seams")
    if any(0.0 not in v or L.EL_CAP not in v for v in LEVELS):
        bad.append("a tier misses the dome's widest ring or its crown's edge")
    if math.hypot(SX - CX, SY - CY) < L.R_DOME + 0.25:
        bad.append("the slab lies under the dome")
    if math.hypot(CAB_X[1] - CX, CAB_Y[1] - CY) < L.R_DOME + 0.1 or math.hypot(BX[1] - CX, BY[1] - CY) < L.R_DOME + 0.1:
        bad.append("a cabinet stands under the dome")
    if GX - POT_R < XE - L.SLAB or GX + POT_R > XE:
        bad.append("the gas line leaves the plan")
    if not L.Z_SLAB + 0.58 < GZ - R_GAS or GZ + R_GAS > L.Z_SLAB + RAIL_H - 0.06:
        bad.append("the gas line meets the guard rail")
    return bad


def build_all():
    """Build every tier; the tier bookkeeping is asset_build's."""
    return BUILD.build_all(check_layout, build_lod)


# ===================================================================== facts
def footprint():
    """The concrete ring's outline and the flare's slab as one: they stand
    0.4 m apart, and a neck between them joins the two."""
    arc = [math.radians(-41.0 + i * (360.0 - 8.0) / 44) for i in range(45)]
    return [(CX + L.R_RING * math.cos(a), CY + L.R_RING * math.sin(a)) for a in arc] + \
        [(SX, SY - 0.3), (SX, 0.0), (XE, 0.0), (XE, SY), (SX + 0.3, SY)]


def facts():
    """The facts sidecar's per-asset half, in the build frame. No door and no
    occupied floor, so it lists none."""
    return {"hero": False, "dwellings": 0, "footprint": footprint(), "storeys": [], "doors": [], "passages": []}


if __name__ == "__main__":
    BUILD.main(build_all, facts)
