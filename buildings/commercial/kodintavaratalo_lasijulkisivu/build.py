# SPDX-License-Identifier: GPL-3.0-or-later

"""Deterministic rebuild of kodintavaratalo_lasijulkisivu, all four LOD tiers.

    python3 facade_atlas.py export                 # the textures, first
    blender --background source.blend --python build.py

builds, exports, renders preview.png and variants.png, and writes the facts
sidecar; `-- facts` and `-- variants` after it do one thing alone.

A Finnish home goods store of about 1990-2015, a composite and not any real
shop. Build frame: x left to right from the street, y from the front to the
rear.

    sales hall   x -18.5-10.3, y -3-23, six bays of 4.8 m; five with a display
                 window under a gallery window, parapet 7.0
    tower        the fourth bay, 0.5 m proud, 8.8 high, the entrance in it
    canopy       before the tower and a bay on each side
    dock wing    x 10.3-17.5, y 11-23, parapet 5.0; the dock in its front wall
                 looks down a straight drive beside the hall to the street

Construction. Hall, tower and wing are closed solids, each its walls, coping,
upstands and deck; they, the canopy, the sign's board, the dock's shelter and
the roof plant are unioned with Blender's exact boolean, welded and cleaned of
coplanar splits. The wall ladder, and LOD3's roof plant, touch nothing and are
appended after that, checked for clashes.
"""

import functools
import importlib
import os
import sys

import bmesh

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import facade_atlas as L  # noqa: E402  (layout constants shared with the atlas)
importlib.reload(L)       # an interactive session must not keep a stale layout

sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "scripts"))
import asset_build  # noqa: E402
import door_floor as DF  # noqa: E402
import element_facade as EF  # noqa: E402
import model_facts  # noqa: E402
import roof_safety as RS  # noqa: E402
import shell_build as SB  # noqa: E402
from shell_build import Frame, rect_poly  # noqa: E402

asset_build.check_toolchain()
BUILD = asset_build.Asset(L.ASSET, HERE, L.VARIANTS, L.DEFAULT_VARIANT, tint=L.LIT_FACTOR)
Builder = functools.partial(SB.Builder, L.ATLAS)
PPM = L.PPM
EPS = 1e-6
SUNK = 0.05                     # what stands on something else runs this far into it

# ------------------------------------------------------------------ massing
HX0, HX1, HY0, HY1 = -18.5, 10.3, -3.0, 23.0
TX0, TX1, TY0, TY1 = HX0 + 3 * L.MODULE, HX0 + 4 * L.MODULE, -3.5, -3.5 + L.TOWER_W
WX1, WY0 = 17.5, 11.0
CX0, CX1, CY0 = TX0 - L.MODULE, TX1 + L.MODULE, HY0 - L.CANOPY_D
CZ0, CZ1 = 3.40, 3.40 + L.CANOPY_T
DOCK_X, SHELTER_OUT, DOCK_DOOR_D = 14.5, 0.40, 0.12
LANE = (11.5, 17.5, -25.0, WY0 - SHELTER_OUT)   # the drive to the dock: nothing stands in it
SIGN_X, SIGN_Z, SIGN_OUT = HX0 + 1.5 * L.MODULE, 3.74, 0.08
UNITS = ((-12.6, 10.0), (-3.4, 14.6), (4.8, 10.0))
CURB = 0.35
VENTS = ((-8.0, 17.6), (-14.8, 17.6), (1.4, 19.4), (13.4, 19.0))


def flat(level):
    """Openings are recessed up to LOD2 and painted flush on LOD3."""
    return level >= 3


# ================================================================ UV helpers
def P(name):
    return SB.uv_patch(L.PATCHES[name])


def uv_wall(fr, off=0.0, drop=0.0):
    """The cassettes: U along the wall from *off* metres into the band, V the
    height less *drop*."""
    return lambda co: ((fr.s_of(co) + off) * PPM, L.WALL_Y0 + (co.z - drop) * PPM)


FOLD_IN = 4.0       # px: over the UV distance Blender's dissolve takes for none


def mirrored(u, w):
    """Pixels from a mirrored picture's outer edge at *u* of its width *w*.
    It stops FOLD_IN short of the fold: with one UV on both sides of a fold
    the cleanup would take the two halves for one face."""
    return u * (w - FOLD_IN) / w


def uv_deck(x_edge, y_edge, dx, dy):
    """The felt's quarter from the corner (x_edge, y_edge) inward."""
    x, y, w, h = L.ROOF

    def f(co):
        u, v = abs(co.x - x_edge) * L.ROOF_PPM, abs(co.y - y_edge) * L.ROOF_PPM
        return (x + (u if dx > 0 else mirrored(u, w)), y + (v if dy > 0 else mirrored(v, h)))
    return f


# ================================================================== openings
class Opening:
    """One opening: its picture *kind*, its centre *s* along the wall, its
    foot *z*; *flip* mirrors the picture."""

    def __init__(self, kind, s, z=0.0, flip=False):
        w, h = L.OPENINGS[kind]
        self.kind, self.s, self.z, self.flip = kind, s, z, flip
        self.rect = (s - w / 2.0, s + w / 2.0, z, z + h)
        self.depth, self.floor = L.DEPTH[kind], L.FLOORS.get(kind)

    def foot(self, level):
        """The wall foot's detour round an opening at grade."""
        s0, s1, z0, z1 = self.rect
        return [(s0, z0), (s0, z1), (s1, z1), (s1, z0)] if flat(level) else DF.notch(self.rect)

    def build(self, B, fr, level):
        fn = SB.uv_region(fr, L.ITEMS[self.kind], self.rect[0], self.z, PPM, self.flip)
        side = P("eframe" if self.floor else "frame")
        if flat(level):
            B.face([fr.P(s, z) for s, z in rect_poly(self.rect)], fn)
        elif self.floor:
            DF.recess(B, fr, self.rect, 0.0, -self.depth, fn, side, self.floor)
        else:
            SB.recess(B, fr, rect_poly(self.rect), 0.0, -self.depth, fn,
                      [P("sill"), side, side, side])


def wall(B, fr, level, top, items, uvfn):
    """One wall from the ground to *top*, its openings cut and lined."""
    line = [(0.0, 0.0)]
    for o in sorted((o for o in items if o.z == 0.0), key=lambda o: o.s):
        line += o.foot(level)
    line += [(fr.L, 0.0), (fr.L, top), (0.0, top)]
    SB.fill_region(B, fr, line, [rect_poly(o.rect) for o in items if o.z > 0.0], uvfn)
    for o in items:
        o.build(B, fr, level)


def rim(B, x0, x1, y0, y1, top, deck, cope, up, sides="frbl"):
    """Coping and upstands inside the walls' tops on the named sides (front,
    right, back, left), and the inner rectangle they leave."""
    p = L.PARAPET
    a0, b0 = (x0 + p if "l" in sides else x0), (y0 + p if "f" in sides else y0)
    a1, b1 = (x1 - p if "r" in sides else x1), (y1 - p if "b" in sides else y1)
    o, i = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], [(a0, b0), (a1, b0), (a1, b1), (a0, b1)]
    for k, side in enumerate("frbl"):
        if side not in sides:
            continue
        n = (k + 1) % 4
        B.face([o[k] + (top,), o[n] + (top,), i[n] + (top,), i[k] + (top,)], cope)
        B.face([i[k] + (top,), i[n] + (top,), i[n] + (deck,), i[k] + (deck,)], up)
    return a0, a1, b0, b1


def flat_face(B, x0, x1, y0, y1, z, fn, down=False):
    ring = [(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)]
    B.face(ring[::-1] if down else ring, fn)


# =================================================================== volumes
RING = [(HX0, HY0), (HX1, HY0), (HX1, HY1), (HX0, HY1)]
HALL = {name: (RING[k], RING[(k + 1) % 4]) for k, name in enumerate(("front", "right", "rear", "left"))}
HD = HY1 - HY0
LEFT_WIN = HD - L.MODULE / 2.0              # round the front corner
bay = lambda k: (k + 0.5) * L.MODULE        # noqa: E731
FRONT = [Opening(kind, bay(k), z, flip) for k, z, kind, flip in (
    (0, L.SILL, "disp_a", False), (1, L.SILL, "disp_b", False), (2, L.SILL, "disp_a", True),
    (4, L.SILL, "disp_b", True), (5, L.SILL, "disp_a", False),
    (0, L.G_SILL, "gal_b", False), (1, L.G_SILL, "gal_a", False), (2, L.G_SILL, "gal_b", True),
    (4, L.G_SILL, "gal_a", True), (5, L.G_SILL, "gal_b", False))]
LEFT = [Opening("disp_b", LEFT_WIN, L.SILL, True), Opening("gal_a", LEFT_WIN, L.G_SILL, True),
        Opening("exit", 12.40), Opening("high", 3.60, L.G_SILL), Opening("high", 8.40, L.G_SILL, True)]
RIGHT = [Opening("gal_a", L.MODULE / 2.0, L.G_SILL)]
REAR = [Opening("exit", 4.80)]
WING_R = ((WX1, WY0), (WX1, HY1))
STAFF = Opening("exit", 3.00)
ENTRANCE = Opening("entrance", L.TOWER_W / 2.0)
LADDER = RS.WallLadder(RS.Eave(*HALL["rear"], L.Z_TOP, 0.0, L.Z_TOP, 0.0), 12.0, lean=True)


def hall(level):
    """The sales hall; joints run on round its corners from the front's."""
    B = Builder()
    for name, items, off in (("front", FRONT, 0.0), ("right", RIGHT, 0.0), ("rear", REAR, 0.0),
                             ("left", LEFT, 6.0)):
        fr = Frame(*HALL[name])
        wall(B, fr, level, L.Z_TOP, items, uv_wall(fr, off))
    a0, a1, b0, b1 = rim(B, HX0, HX1, HY0, HY1, L.Z_TOP, L.Z_DECK, P("cope"), P("upstand"))
    xm, ym = (a0 + a1) / 2.0, (b0 + b1) / 2.0
    for x0, x1, xe, dx in ((a0, xm, a0, 1.0), (xm, a1, a1, -1.0)):
        for y0, y1, ye, dy in ((b0, ym, b0, 1.0), (ym, b1, b1, -1.0)):
            flat_face(B, x0, x1, y0, y1, L.Z_DECK, uv_deck(xe, ye, dx, dy))
    flat_face(B, HX0, HX1, HY0, HY1, 0.0, P("blank"), down=True)
    return EF.conform(B)


def tower(level):
    """The entrance tower: half its face is painted and mirrored, and the
    ribs start again behind the canopy."""
    B = Builder()
    ring = [(TX0, TY0), (TX1, TY0), (TX1, TY1), (TX0, TY1)]
    x, y, w, _h = L.TOWER
    half, zs = L.TOWER_W / 2.0, L.TOWER_SPLIT
    for k in range(4):
        fr = Frame(ring[k], ring[(k + 1) % 4])
        for a, b in ((0.0, half), (half, 2 * half)):
            for z0, z1 in ((0.0, zs), (zs, L.T_TOP)):
                fn = lambda co, fr=fr, z0=z0, a=a: (                         # noqa: E731
                    x + (fr.s_of(co) * PPM if a == 0.0
                         else mirrored((2 * half - fr.s_of(co)) * PPM, w)), y + (co.z - z0) * PPM)
                line = rect_poly((a, b, z0, z1))
                if k == 0 and z0 == 0.0:    # half the entrance's outline
                    s0, s1, _z, h = ENTRANCE.rect
                    zf = [] if flat(level) else [DF.T]
                    if a == 0.0:
                        line = [(0.0, 0.0), (s0, 0.0)] + [(s0, z) for z in zf] + [
                            (s0, h), (half, h), (half, zs), (0.0, zs)]
                    else:
                        line = [(half, h), (s1, h)] + [(s1, z) for z in zf] + [
                            (s1, 0.0), (2 * half, 0.0), (2 * half, zs), (half, zs)]
                SB.fill_region(B, fr, line, [], fn, quad=True)
        if k == 0:
            ENTRANCE.build(B, fr, level)
    a0, a1, b0, b1 = rim(B, TX0, TX1, TY0, TY1, L.T_TOP, L.T_DECK, P("tcope"), P("tupstand"))
    flat_face(B, a0, a1, b0, b1, L.T_DECK, uv_deck(a0, b0, 1.0, 1.0))
    flat_face(B, TX0, TX1, TY0, TY1, 0.0, P("blank"), down=True)
    return EF.conform(B)


def base_tiles(B, fr, s0, s1, z0, z1):
    """The concrete between *s0* and *s1*, its 3.6 m picture mirrored on."""
    x, y, w, _h = L.BASE
    n = w / PPM
    k = int(s0 / n + EPS)
    while k * n < s1 - EPS:
        a, b = max(s0, k * n), min(s1, (k + 1) * n)
        fn = lambda co, k=k: (                                              # noqa: E731
            x + ((fr.s_of(co) - k * n) * PPM if k % 2 == 0
                 else FOLD_IN / 2.0 + mirrored(((k + 1) * n - fr.s_of(co)) * PPM, w)),
            y + co.z * PPM)
        B.face([fr.P(*q) for q in rect_poly((a, b, z0, z1))], fn)
        k += 1


def wing(level):
    """The store and dock wing: concrete to the dock's floor, cassettes over
    it, sampled from 2 m up the band so the flashing meets its lower top."""
    B, zb, top = Builder(), L.DOCK_Z, L.W_TOP
    drop = top - L.Z_TOP
    walls = [((HX1, WY0), (WX1, WY0)), WING_R, ((WX1, HY1), (HX1, HY1))]
    for k, w in enumerate(walls):
        fr = Frame(*w)
        line, gaps = [(0.0, zb)], [(0.0, fr.L)]
        if k == 0:                          # the dock door stands on the concrete
            s = DOCK_X - HX1
            s0, s1, z1 = s - L.DOCK_DOOR[0] / 2.0, s + L.DOCK_DOOR[0] / 2.0, zb + L.DOCK_DOOR[1]
            line += [(s0, zb), (s0, z1), (s1, z1), (s1, zb)]
            x, y, rw, _h = L.SHELTER_R
            fn = lambda co, fr=fr: (x + rw / 2.0 + (fr.s_of(co) - s) * PPM,  # noqa: E731
                                    y + (co.z - L.SHELTER_Z) * PPM)
            poly = rect_poly((s0, s1, zb, z1))
            if flat(level):
                B.face([fr.P(*q) for q in poly], fn)
            else:
                SB.recess(B, fr, poly, 0.0, -DOCK_DOOR_D, fn, [P("lip")] + [P("rubber")] * 3)
        elif k == 1:                        # the staff door cuts through it
            s0, s1, _z, z1 = STAFF.rect
            gaps = [(0.0, s0), (s1, fr.L)]
            line += [(s0, zb), (s0, z1), (s1, z1), (s1, zb)]
            STAFF.build(B, fr, level)
        for a, b in gaps:
            base_tiles(B, fr, a, b, 0.0, zb)
        line += [(fr.L, zb), (fr.L, top), (0.0, top)]
        SB.fill_region(B, fr, line, [], uv_wall(fr, 3.2 if k == 2 else 0.8, drop))
    a0, a1, b0, b1 = rim(B, HX1, WX1, WY0, HY1, top, L.W_DECK, P("cope"), P("upstand"), "frb")
    flat_face(B, a0, a1, b0, b1, L.W_DECK, uv_deck(a1, b0, -1.0, 1.0))
    SB.fill_planar(B, [[(HY1, 0.0), (WY0, 0.0), (WY0, top), (b0, top), (b0, L.W_DECK),
                        (b1, L.W_DECK), (b1, top), (HY1, top)]], lambda y, z: (HX1, y, z), P("blank"))
    flat_face(B, HX1, WX1, WY0, HY1, 0.0, P("blank"), down=True)
    return EF.conform(B)


# ================================================================== fittings
def box(x0, x1, y0, y1, z0, z1, side, top=None, bottom=None):
    return SB.box(Builder(), x0, x1, y0, y1, z0, z1, side, top or side, bottom or side)


def canopy():
    """Three painted bays, 4.8 m each: fascia, soffit with its lamps, felt."""
    B, y1 = Builder(), HY0 + SUNK
    fx, fy, _w, _h = L.FASCIA
    sx, sy, _w, _h = L.SOFFIT
    for k in range(3):
        x0, x1 = CX0 + k * L.MODULE, CX0 + (k + 1) * L.MODULE
        B.face([(x0, CY0, CZ0), (x1, CY0, CZ0), (x1, CY0, CZ1), (x0, CY0, CZ1)],
               lambda co, x0=x0: (fx + (co.x - x0) * PPM, fy + (co.z - CZ0) * PPM))
        flat_face(B, x0, x1, CY0, HY0, CZ0,
                  lambda co, x0=x0: (sx + (co.x - x0) * PPM, sy + (co.y - CY0) * PPM), down=True)
    flat_face(B, CX0, CX1, HY0, y1, CZ0, P("blank"), down=True)
    flat_face(B, CX0, CX1, CY0, y1, CZ1, P("canopy_top"))
    B.face([(CX1, y1, CZ0), (CX0, y1, CZ0), (CX0, y1, CZ1), (CX1, y1, CZ1)], P("blank"))
    for x, d in ((CX0, -1.0), (CX1, 1.0)):
        q = [(x, CY0, CZ0), (x, y1, CZ0), (x, y1, CZ1), (x, CY0, CZ1)]
        B.face(q if d > 0 else q[::-1],
               lambda co: (fx + (co.y - CY0) * PPM, fy + (co.z - CZ0) * PPM))
    return EF.conform(B)


def sign():
    a, b = SIGN_X - L.SIGN_W / 2.0, SIGN_X + L.SIGN_W / 2.0
    fr = Frame((a, HY0 - SIGN_OUT), (b, HY0 - SIGN_OUT))
    s = P("sign_side")
    return box(a, b, HY0 - SIGN_OUT, HY0 + SUNK, SIGN_Z, SIGN_Z + L.SIGN_H,
               [SB.uv_region(fr, L.SIGN, 0.0, SIGN_Z, PPM), s, s, s], s, s)


def dock_fittings(level):
    """The shelter's pads round the door, bumpers and the leveller's lip."""
    y0, y1, c, zb = WY0 - SHELTER_OUT, WY0, DOCK_X, L.DOCK_Z
    w, h, z = L.SHELTER[0] / 2.0, L.SHELTER[1], L.SHELTER_Z
    d, dt = L.DOCK_DOOR[0] / 2.0, zb + L.DOCK_DOOR[1]
    front = SB.uv_region(Frame((c - w, y0), (c + w, y0)), L.SHELTER_R, 0.0, z, PPM)
    rub = P("rubber")
    ring = [(c - w, z), (c - d, z), (c - d, dt), (c + d, dt), (c + d, z), (c + w, z),
            (c + w, z + h), (c - w, z + h)]
    B = Builder()
    for p, q in SB.edges(ring):
        B.face([(p[0], y1, p[1]), (q[0], y1, q[1]), (q[0], y0, q[1]), (p[0], y0, p[1])], rub)
    SB.fill_planar(B, [ring], lambda x, zz: (x, y0, zz), front)
    SB.fill_planar(B, [ring], lambda x, zz: (x, y1, zz), rub)
    if level == 3:
        return [B]
    out = [B, box(c - 0.95, c + 0.95, y1 - 0.24, y1 + SUNK, zb - 0.08, zb, P("lip"))]
    return out + [box(c + s * 1.35 - 0.13, c + s * 1.35 + 0.13, y1 - 0.18, y1 + SUNK, 0.50, 1.0, rub)
                  for s in (-1, 1)]


CLEAR = 0.02                    # what is appended loose stands this far off


def plant(level):
    """Three air units on curbs, and a few vents on the near tiers. On LOD3 a
    unit and its curb are one box that stands loose, just clear of the roof,
    so that it cuts nothing there."""
    out = []
    (w, d, h), z = L.UNIT, L.Z_DECK
    lx, ly, lw, _lh = L.LOUVRE
    fx, fy, _fw, _fh = L.FAN
    for cx, cy in UNITS:
        x0, x1, y0, y1 = cx - w / 2.0, cx + w / 2.0, cy - d / 2.0, cy + d / 2.0
        z0 = z + CURB
        v = lambda co: ly + max(0.0, co.z - z - CURB) * L.UNIT_PPM           # noqa: E731
        sides = [lambda co, x0=x0: (lx + (co.x - x0) * L.UNIT_PPM, v(co)), P("unit"),
                 lambda co, x1=x1: (lx + (x1 - co.x) * L.UNIT_PPM, v(co)), P("unit")]
        top = lambda co, x0=x0, y0=y0: (fx + (co.x - x0) * L.FAN_PPM,        # noqa: E731
                                        fy + (co.y - y0) * L.FAN_PPM)
        if level == 3:
            B, ring = Builder(), [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
            for a, b, fns in ((z + CLEAR, z0, [P("upstand")] * 4), (z0, z0 + h, sides)):
                for (p, q), fn in zip(SB.edges(ring), fns):
                    B.face([p + (a,), q + (a,), q + (b,), p + (b,)], fn)
            flat_face(B, x0, x1, y0, y1, z0 + h, top)
            flat_face(B, x0, x1, y0, y1, z + CLEAR, P("upstand"), down=True)
            out.append(B)
        else:
            c = 0.15
            out.append(box(x0, x1, y0, y1, z0, z0 + h, sides, top, P("unit")))
            out.append(box(x0 + c, x1 - c, y0 + c, y1 - c, z - SUNK, z0 + SUNK, P("upstand")))
    if level < 3:
        n, s = (10, 6, 4)[level], P("vent")
        for x, y in VENTS:
            zd = L.W_DECK if x > HX1 else z
            out.append(SB.prism(Builder(), SB.circle(x, y, 0.16, n), zd - SUNK, zd + 0.70, s, s, s))
    return out


# ================================================================== assembly
def build_lod(level):
    parts, top = [tower(level), wing(level), canopy(), sign()] + dock_fittings(level), plant(level)
    if level < 3:
        parts, top = parts + top, []
    kit = RS.solids([LADDER], level, RS.Paint(L.ATLAS, patch=SB.patch_centre(L.PATCHES["steel"])),
                    extents=True)
    obj = EF.assemble(L.ASSET, level, hall(level), [(B, "tmp_%d" % i) for i, B in enumerate(parts)])
    tidy(obj, level)
    kit += [(B, "tmp_unit%d" % i) for i, B in enumerate(top)]
    return RS.append(obj, kit, check=True) or obj


def tidy(obj, level):
    """Triangulate, and refuse a triangle of no area or an open or inverted
    edge: a face turned the wrong way."""
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    bmesh.ops.triangulate(bm, faces=bm.faces[:], quad_method='BEAUTY', ngon_method='BEAUTY')
    if any(f.calc_area() < 1e-8 for f in bm.faces):
        bmesh.ops.dissolve_degenerate(bm, dist=1e-5, edges=bm.edges[:])
        bmesh.ops.triangulate(bm, faces=bm.faces[:], quad_method='BEAUTY', ngon_method='BEAUTY')
    bad = [e for e in bm.edges if len(e.link_loops) != 2
           or e.link_loops[0].vert is e.link_loops[1].vert]
    if bad or any(f.calc_area() < 1e-8 for f in bm.faces) or bm.calc_volume(signed=True) <= 0.0:
        raise ValueError("LOD%d: %d open or inverted edges, or a flat triangle" % (level, len(bad)))
    for f in bm.faces:
        f.smooth = False
    bm.to_mesh(obj.data)
    bm.free()


# ==================================================================== checks
def check_layout():
    """What has to agree before any geometry is worth looking at."""
    bad = []
    for name, items, (p, q) in (("front", FRONT, HALL["front"]), ("right", RIGHT, HALL["right"]),
                                ("rear", REAR, HALL["rear"]), ("left", LEFT, HALL["left"]),
                                ("wing", [STAFF], WING_R),
                                ("tower", [ENTRANCE], ((TX0, TY0), (TX1, TY0)))):
        length = Frame(p, q).L
        for i, o in enumerate(items):
            if o.rect[0] < 0.39 or o.rect[1] > length - 0.39:
                bad.append("%s: the %s is within 0.4 m of a corner" % (name, o.kind))
            bad += ["%s: the %s and the %s overlap" % (name, o.kind, r.kind)
                    for r in items[i + 1:] if SB.overlap(o.rect, r.rect, 0.3)]
            if o.floor:
                bad += DF.problems(o.floor, "%s's %s" % (name, o.kind), o.rect, o.depth)
    bad += RS.problems(LADDER, "the wall ladder", [(o.kind, o.rect[0], o.rect[1]) for o in REAR])
    if LADDER.length > RS.CAGE_LADDER + EPS:
        bad.append("the wall ladder needs a cage")
    if SIGN_Z < L.HEAD + 0.05 or SIGN_Z + L.SIGN_H > L.G_SILL - 0.05:
        bad.append("the sign's board runs into a window row")
    if CX1 > LANE[0] or HX1 > LANE[0] - 1.0:
        bad.append("the canopy or the hall crowds the drive")
    if L.SHELTER_Z + L.SHELTER[1] > L.W_TOP - L.FLASH - 0.1:
        bad.append("the shelter reaches the wing's flashing")
    return bad


def lane_clear(obj, pivot):
    """Whether no triangle of *obj* reaches into the drive, tested by
    clipping each to its box."""
    me = obj.data
    me.calc_loop_triangles()
    e = 1e-4
    lims = [(LANE[0] + e - pivot[0], 0, 1.0), (LANE[1] - e - pivot[0], 0, -1.0),
            (LANE[2] + e - pivot[1], 1, 1.0), (LANE[3] - e - pivot[1], 1, -1.0)]
    for t in me.loop_triangles:
        poly = [tuple(me.vertices[i].co) for i in t.vertices]
        for lim, k, s in lims:
            cut = []
            for a, b in zip(poly, poly[1:] + poly[:1]):
                da, db = (a[k] - lim) * s, (b[k] - lim) * s
                if da >= 0.0:
                    cut.append(a)
                if da * db < 0.0:
                    f = da / (da - db)
                    cut.append(tuple(p + (q - p) * f for p, q in zip(a, b)))
            poly = cut
        if poly:
            return False
    return True


def build_all():
    """Build every tier; the tier bookkeeping is asset_build's."""
    out = BUILD.build_all(check_layout, build_lod)
    bad = [i for i in range(4) if not lane_clear(BUILD.lod(i), BUILD.pivot)]
    if bad:
        raise ValueError("something stands in the drive on LOD%s" % bad)
    return out


# ===================================================================== facts
WALL_T = 0.20                   # the walls' thickness, for the floor areas
GALLERY_D = 8.0                 # the gallery's depth from the front wall


def facts():
    """The sidecar's per-asset half, in the build frame. Two storeys: the
    ground floor with the wing's store, and the gallery over the front of the
    hall; the hall behind it is one tall room. The dock's floor, 1.2 m up, is
    no storey of its own, so the dock's door states none."""
    door, t = model_facts.wall_door, WALL_T
    ground = ((HX1 - HX0 - 2 * t) * (HD - 2 * t) + (L.TOWER_W - 2 * t) * (HY0 - TY0)
              + (WX1 - HX1 - t) * (HY1 - WY0 - 2 * t))
    gallery = (HX1 - HX0 - 2 * t) * (GALLERY_D - t)
    dock = ((HX1, WY0), (WX1, WY0))
    return {
        "hero": False,
        "dwellings": 0,
        "footprint": [(HX0, HY0), (TX0, HY0), (TX0, TY0), (TX1, TY0), (TX1, HY0), (HX1, HY0),
                      (HX1, WY0), (WX1, WY0), (WX1, HY1), (HX0, HY1)],
        "storeys": [(0.0, ground), (L.Z_GALLERY, gallery)],
        "doors": [door("main", "entrance", (TX0, TY0), (TX1, TY0), ENTRANCE.s, 0.0, *L.LEAF, main=True),
                  door("dock", "vehicle", *dock, DOCK_X - HX1, L.DOCK_Z, *L.DOCK_DOOR, storey=None),
                  door("staff", "service", *WING_R, STAFF.s, 0.0, *L.EXIT_LEAF),
                  door("exit_left", "service", *HALL["left"], LEFT[2].s, 0.0, *L.EXIT_LEAF),
                  door("exit_rear", "service", *HALL["rear"], REAR[0].s, 0.0, *L.EXIT_LEAF)],
        "passages": [],
    }


if __name__ == "__main__":
    BUILD.main(build_all, facts)
