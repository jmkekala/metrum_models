# SPDX-License-Identifier: GPL-3.0-or-later

"""Deterministic rebuild of terassulatto_sheet_hall, all four LOD tiers.

    blender --background source.blend --python build.py

builds, exports, renders preview.png and variants.png, and writes the facts
sidecar; `-- facts` and `-- variants` after it do one thing alone. Regenerate
the textures first (python3 facade_atlas.py export): the UVs index into the
atlas, and the renders read it.

A small Nordic electric-arc steel mill: a 1970s melt shop in dark
trapezoidal sheet with a filter plant added in the 1990s; a composite, not
any real works. Build frame: x left to right from the street, y from the
front to the rear, everything inside 0 .. 42 by 0 .. 26.

    melt hall       x 6-30, y 12-25.6, eaves 13.5, 1:8 gable, four 6 m
                    frames; the furnace box over the second, ventilators on
                    the ridge, a glazing ribbon under each eave
    finishing bay   x 12-41.7, y 2-12, eaves 7.5; the loading door and a man
                    door in its right-hand gable
    office          x 0-12, y 0.5-7, two storeys, flat roof
    gas cleaning    x 0-6, y 8-26: the raw gas duct from the furnace box over
                    the hall's edge into the filter house, the fan behind it
                    and the stack last
    scrap yard      x 30-42, y 12-26: three bays along the rear edge and the
                    loader's lane from the side yard to the scrap door

Construction. Hall, bay and office are closed boxes: each wall is cut into
the atlas's bands and round its openings as plain rectangles (wall()), whose
T-junctions heal() closes. Those and every solid that touches them (roof
slabs, furnace box, duct, filter, fan, stack, scrap bays and heaps,
downpipes) are unioned with Blender's exact boolean. The kits of thin bars
(ladders, cages, railings, the filter's bracing, lamps, the sign) are closed
solids of their own that touch nothing, appended after the cleanup and checked
for clashes.
"""

import functools
import importlib
import math
import os
import random
import sys

import bmesh
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import facade_atlas as L  # noqa: E402  (layout constants shared with the atlas)
importlib.reload(L)       # an interactive session must not keep a stale layout

ASSET = L.ASSET
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "scripts"))
import asset_build  # noqa: E402
import door_floor as DF  # noqa: E402
import downpipes as DP  # noqa: E402
import model_facts  # noqa: E402
import roof_safety as RS  # noqa: E402
import shell_build as SB  # noqa: E402
from asset_build import to_object, union  # noqa: E402
from shell_build import Frame  # noqa: E402

asset_build.check_toolchain()
BUILD = asset_build.Asset(ASSET, HERE, L.VARIANTS, L.DEFAULT_VARIANT, tint=L.LIT_FACTOR)
Builder = functools.partial(SB.Builder, L.ATLAS)
PPM = L.PPM
EPS = 1e-6
GAP = RS.LEAN_GAP
X, Y, Z = Vector((1, 0, 0)), Vector((0, 1, 0)), Vector((0, 0, 1))


# ================================================================== tiers
def cuts(level):
    """Openings, the ribbons and the glowing strip are recessed on the close
    tiers and painted flush after."""
    return level < 2


SIDES = (12, 8, 6, 4)               # the stack
DUCT_SIDES = (12, 8, 6, 4)
PIPE_MODES = ((8, True), (4, False), (3, False), (0, False))
# every rung; every other; bare rails and the back strap; none
LADDER_MODES = ((1, True), (3, False), (None, False), (None, False))
CAGE_MODES = (1, 2, None, None)
LADDER_FORMS = (("prism", "tetra"), ("tetra", "tetra"), ("tetra", "tetra"), ("tetra", "tetra"))
HEAP_GRID = ((5, 5), (3, 3), (2, 2), (1, 2))


# ================================================================ UV helpers
def P(name):
    return SB.uv_patch(L.PATCHES[name])


def uv_clad(fr, lo=0.0, foot=0.0, k=1.0):
    """The cladding band, its row *foot* (metres) at height *lo*; *k* < 1
    stretches it up the wall."""
    return lambda co: (fr.s_of(co) * PPM, L.CLAD_Y0 + (foot + (co.z - lo) * k) * PPM)


def uv_band(fr, z0, height):
    """The pale band from *z0*; a gable's, taller than the band, is squeezed
    into its rows (ribs only, so nothing shows it)."""
    k = min(1.0, L.BAND_H / height)
    return lambda co: (fr.s_of(co) * PPM, L.BAND_Y0 + (co.z - z0) * k * PPM)


def uv_ribbon(fr, s0, z0):
    return lambda co: ((fr.s_of(co) - s0) * PPM, L.RIB_Y0 + (co.z - z0) * PPM)


def uv_reg(name, u_of, v_of):
    """Region *name* at its own density, from metre functions of a point."""
    x, y, _w, _h, p = L.R[name]
    return lambda co: (x + u_of(co) * p, y + v_of(co) * p)


def uv_item(fr, kind, s0, z0):
    return uv_reg(kind, lambda co: fr.s_of(co) - s0, lambda co: co.z - z0)


def uv_half(fr, kind, sc, z0, right):
    """One leaf of a door painted as its left half, mirrored about its centre
    *sc*. The *right* one stops 3.4 px short of the meeting line: with nearly the
    same UVs on both sides of it the dissolve in tidy() would take the two
    leaves for one flat face and lose the line."""
    half = L.OPENINGS[kind][0] / 2.0
    k = 1.0 - (3.4 / L.R[kind][2] if right else 0.0)
    return uv_reg(kind, lambda co: k * (half - abs(fr.s_of(co) - sc)), lambda co: co.z - z0)


# =================================================================== healing
def heal(B):
    """Close the T-junctions of a shell laid out as plain rectangles: every
    open edge is split where another open edge's corner lies on it, and the
    halves are welded. UVs are linear on every face, so the interpolated ones
    are exact."""
    bm = B.bm
    rim = [e for e in bm.edges if len(e.link_faces) == 1]
    pts = {B.key(v.co): v.co.copy() for e in rim for v in e.verts}
    for e in rim:
        a, b = e.verts[0], e.verts[1]
        o, d = a.co.copy(), b.co - a.co
        ll = d.length_squared
        on = []
        for p in pts.values():
            t = (p - o).dot(d) / ll
            if 1e-6 < t < 1 - 1e-6 and (o + d * t - p).length < 1e-5:
                on.append((t, p))
        cur, left = a, e
        for t, p in sorted(on, key=lambda q: q[0]):
            far = left.other_vert(cur)
            fac = (p - cur.co).length / (far.co - cur.co).length
            _ne, nv = bmesh.utils.edge_split(left, cur, fac)
            nv.co = p
            left = next(x for x in nv.link_edges if x.other_vert(nv) is far)
            cur = nv
    bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=1e-5)
    return B


# ==================================================================== walls
def free_rects(s0, s1, z0, z1, holes):
    """The rectangle less *holes*, as rectangles: columns between the holes'
    sides, neighbours with the same free heights merged."""
    hs = [h for h in holes if h[0] < s1 - EPS and h[1] > s0 + EPS
          and h[2] < z1 - EPS and h[3] > z0 + EPS]
    xs = sorted({s0, s1} | {min(max(v, s0), s1) for h in hs for v in h[:2]})
    cols = []
    for a, b in zip(xs, xs[1:]):
        m, z, free = (a + b) / 2.0, z0, []
        for h in sorted((h for h in hs if h[0] < m < h[1]), key=lambda h: h[2]):
            if h[2] > z + EPS:
                free.append((z, h[2]))
            z = max(z, h[3])
        if z < z1 - EPS:
            free.append((z, z1))
        if cols and cols[-1][2] == free:
            cols[-1] = (cols[-1][0], b, free)
        else:
            cols.append((a, b, free))
    return [(a, b, lo, hi) for a, b, free in cols for lo, hi in free]


def opening(B, fr, kind, r, level):
    """One opening on frame *fr* at rectangle *r*: recessed behind lined
    reveals on the close tiers, on its concrete slab where it stands at grade
    (scripts/door_floor.py), flush after."""
    s0, s1, z0, z1 = r
    sc = (s0 + s1) / 2.0
    dark = kind == "ribbon"
    cut = cuts(level)
    d = L.REVEAL[kind] if cut else 0.0
    floor = L.FLOORS.get(kind) if cut and z0 < EPS else None
    zf = z0 + (DF.T if floor else 0.0)
    if cut:
        side, sill = P("jamb" if dark or kind.startswith("win") else "reveal"), P("sill")
        cheeks = [sill, side, side, side]
        if floor:
            DF.recess(B, fr, r, 0.0, -d, None, cheeks, floor)
        else:
            SB.recess(B, fr, SB.rect_poly(r), 0.0, -d, None, cheeks)
    if kind in ("load", "scrap"):
        for a, b in ((s0, sc), (sc, s1)):
            B.face([fr.P(s, z, -d) for s, z in SB.rect_poly((a, b, zf, z1))],
                   uv_half(fr, kind, sc, z0, b > sc))
        return
    fn = (uv_ribbon(fr, s0, z0) if dark else uv_item(fr, kind, s0, z0))
    B.face([fr.P(s, z, -d) for s, z in SB.rect_poly((s0, s1, zf, z1))], fn)


# Where LOD3's two cladding zones meet: a ribbon's foot, which saves a
# column beside it, or the band's, for one zone alone. The walls in L.FAR are one picture each.
FAR_SPLIT = {"hall_front": L.H_EAVE - L.BAND_H - L.RIBBON_H,
             "bay_left": L.B_EAVE - L.BAND_H, "office_right": L.O_TOP - L.BAND_H}


def far_wall(B, spec, fr):
    """A wall of LOD3 as its painted picture (facade_atlas.far()); True if it
    has one."""
    name = {"office_rear": "office_left"}.get(spec["name"], spec["name"])
    if name not in L.FAR:
        return False
    x, y, w, h, length, top = L.FAR[name]
    halves = 2 if name == "bay_front" else 1
    for i in range(halves):
        # the right half stops short of the picture's edge, as uv_half()
        k = 1.0 - 0.025 * i
        s0, s1 = i * length, (i + 1) * length
        B.face([fr.P(s, z) for s, z in SB.rect_poly((s0, s1, 0.0, top))],
               lambda co, i=i, k=k: (x + k * w * abs(fr.s_of(co) - 2 * i * length) / length,
                                     y + h * co.z / top))
    if name.endswith("_right"):
        B.face([fr.P(s, z) for s, z in [(0.0, top), (fr.L, top)] + spec["top"]],
               uv_band(fr, top, max(z for _, z in spec["top"]) - L.LID_INTO - top))
    elif spec["name"] == "office_rear":
        zb = spec["eave"] - L.BAND_H
        B.face([fr.P(s, z) for s, z in SB.rect_poly((length, fr.L, 0.0, zb))],
               uv_clad(fr, 0.0, 0.0, L.CLAD_H / zb))
        B.face([fr.P(s, z) for s, z in SB.rect_poly((length, fr.L, zb, spec["eave"]))],
               uv_band(fr, zb, L.BAND_H))
    return True


def wall(B, spec, level):
    """One clad wall: the kerb and first sheet length, the later lengths that
    sample it again, the pale band up to the wall's top. The far tiers stretch
    one length over all of the wall above the first: only the lap moves."""
    fr = Frame(spec["p0"], spec["p1"])
    if level == 3 and far_wall(B, spec, fr):
        return
    rects = item_rects(spec, level)
    zb = spec["eave"] - L.BAND_H
    zones = [(0.0, min(L.CLAD_H, zb), 0.0, 1.0)]
    while zones[-1][1] < zb - EPS:
        lo = zones[-1][1]
        hi = min(lo + L.REPEAT, zb) if level < 2 else zb
        zones.append((lo, hi, L.Z_CLEAN, min(1.0, L.REPEAT / (hi - lo))))
    if level == 3:
        # the zones meet at an opening's edge, which saves a column beside it
        zr = FAR_SPLIT.get(spec["name"], L.CLAD_H)
        zones = [(0.0, zr, 0.0, min(1.0, L.CLAD_H / zr))]
        if zr < zb - EPS:
            zones.append((zr, zb, L.Z_CLEAN, min(1.0, L.REPEAT / (zb - zr))))
    for lo, hi, foot, k in zones:
        for a, b, z0, z1 in free_rects(0.0, fr.L, lo, hi, [r for _, r in rects]):
            B.face([fr.P(s, z) for s, z in SB.rect_poly((a, b, z0, z1))], uv_clad(fr, lo, foot, k))
    crest = spec["top"]
    B.face([fr.P(s, z) for s, z in [(0.0, zb), (fr.L, zb)] + crest],
           uv_band(fr, zb, max(z for _, z in crest) - L.LID_INTO - zb))
    for kind, r in rects:
        opening(B, fr, kind, r, level)


def item_rects(spec, level=0):
    """(kind, (s0, s1, z0, z1)) of a wall's openings; an item is (kind, plan
    centre, sill), a ribbon ("ribbon", (from, to), sill) in plan. The wall
    louvres go at LOD3."""
    fr = Frame(spec["p0"], spec["p1"])
    out = []
    for kind, c, z in spec["items"]:
        if kind == "ribbon":
            a, b = sorted(fr.s_at(v) for v in c)
            out.append((kind, (a, b, z, z + L.RIBBON_H)))
        elif level < 3 or kind != "vent":
            w, h = L.OPENINGS[kind]
            s = fr.s_at(c)
            out.append((kind, (s - w / 2.0, s + w / 2.0, z, z + h)))
    return out


def under(eave, y0, y1):
    """The underside of a gable roof over walls at y0 and y1, as z(y)."""
    yc, half = (y0 + y1) / 2.0, (y1 - y0) / 2.0
    return lambda y: eave + L.TAN * (half - abs(y - yc))


HALL_Z = under(L.H_EAVE, L.HY0, L.HY1)
BAY_Z = under(L.B_EAVE, L.BY0, L.BY1)
HYC = (L.HY0 + L.HY1) / 2.0


def gable_walls(prefix, x0, x1, y0, y1, eave, zf, items):
    """The four wall specs of a hall, counter-clockwise from above."""
    lid, n = L.LID_INTO, y1 - y0
    flat = lambda ln: [(ln, eave + lid), (0.0, eave + lid)]     # noqa: E731
    peak = [(n, eave + lid), (n / 2.0, zf((y0 + y1) / 2.0) + lid), (0.0, eave + lid)]
    ends = {"front": ((x0, y0), (x1, y0)), "right": ((x1, y0), (x1, y1)),
            "rear": ((x1, y1), (x0, y1)), "left": ((x0, y1), (x0, y0))}
    return [dict(name=prefix + k, p0=p, p1=q, eave=eave, items=items.get(k, []),
                 top=flat(x1 - x0) if k in ("front", "rear") else peak)
            for k, (p, q) in ends.items()]


Z_HR = L.H_EAVE - L.BAND_H - L.RIBBON_H         # the ribbons' sills
SCRAP_Y, LOAD_Y, MAN_Y = L.SCRAP_Y, L.LOAD_Y, L.MAN_Y
HALL = gable_walls("hall_", L.HX0, L.HX1, L.HY0, L.HY1, L.H_EAVE, HALL_Z, {
    "front": [("ribbon", (7.0, 29.0), Z_HR)],
    "right": L.ITEMS["hall_right"],
    "rear": [("ribbon", (7.0, 17.0), Z_HR), ("ribbon", (19.0, 29.0), Z_HR),
             ("vent", 10.0, 1.1), ("vent", 14.0, 1.1), ("vent", 24.0, 1.1)]})
BAY = gable_walls("bay_", L.BX0, L.BX1, L.BY0, L.BY1, L.B_EAVE, BAY_Z, {
    "front": L.ITEMS["bay_front"], "right": L.ITEMS["bay_right"]})
ENTRY_X = L.ENTRY_X
_O_TOP = lambda ln: [(ln, L.O_TOP), (0.0, L.O_TOP)]             # noqa: E731
OFFICE = [
    dict(name="office_front", p0=(L.OX0, L.OY0), p1=(L.OX1, L.OY0), eave=L.O_TOP, top=_O_TOP(12.0),
         items=L.ITEMS["office_front"]),
    dict(name="office_right", p0=(L.OX1, L.OY0), p1=(L.OX1, L.OY1), eave=L.O_TOP, top=_O_TOP(6.5),
         items=[]),
    dict(name="office_rear", p0=(L.OX1, L.OY1), p1=(L.OX0, L.OY1), eave=L.O_TOP, top=_O_TOP(12.0),
         # the left wall's four windows, from the right-hand corner
         items=[(k, L.OX1 - (L.OY1 - y), z) for k, y, z in L.ITEMS["office_left"]]),
    dict(name="office_left", p0=(L.OX0, L.OY1), p1=(L.OX0, L.OY0), eave=L.O_TOP, top=_O_TOP(6.5),
         items=L.ITEMS["office_left"]),
]


def hall_body(walls, level):
    """A gabled hall's walls closed with a floor and a lid in its roof slab."""
    B = Builder()
    for spec in walls:
        wall(B, spec, level)
    (x0, y0), (x1, y1) = walls[0]["p0"], walls[2]["p0"]
    yc = (y0 + y1) / 2.0
    ze, zr = walls[1]["top"][0][1], walls[1]["top"][1][1]
    B.face([(x0, y1, 0), (x1, y1, 0), (x1, y0, 0), (x0, y0, 0)], P("blank"))
    B.face([(x0, y0, ze), (x1, y0, ze), (x1, yc, zr), (x0, yc, zr)], P("blank"))
    B.face([(x0, yc, zr), (x1, yc, zr), (x1, y1, ze), (x0, y1, ze)], P("blank"))
    return heal(B)


def uv_felt(co):
    x, y, _w, _h, p = L.R["felt"]
    return (x + (co.x - L.OX0) * p, y + (co.y - L.OY0) * p)


def office_body(level):
    """The office strip: its deck sunk behind a coped parapet, flat at the
    last tier."""
    B = Builder()
    for spec in OFFICE:
        wall(B, spec, level)
    x0, x1, y0, y1, zt = L.OX0, L.OX1, L.OY0, L.OY1, L.O_TOP
    ring = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    B.face([(x, y, 0.0) for x, y in reversed(ring)], P("blank"))
    if level == 3:
        B.face([(x, y, zt) for x, y in ring], uv_felt)
        return heal(B)
    t, zd = L.O_PARAPET, L.O_DECK
    inner = [(x0 + t, y0 + t), (x1 - t, y0 + t), (x1 - t, y1 - t), (x0 + t, y1 - t)]
    for k in range(4):
        a, b, c, d = ring[k], ring[(k + 1) % 4], inner[(k + 1) % 4], inner[k]
        B.face([a + (zt,), b + (zt,), c + (zt,), d + (zt,)], P("coping"))
        B.face([d + (zt,), c + (zt,), c + (zd,), d + (zd,)], P("trim"))
    B.face([(x, y, zd) for x, y in inner], uv_felt)
    return heal(B)


# ==================================================================== roofs
def gable_slab(x0, x1, y0, y1, zf):
    """A gable roof as one closed slab: a chevron across y, extruded along
    the ridge; the eave fascias carry the gutter, the ends the barge."""
    B = Builder()
    yc, T = (y0 + y1) / 2.0, L.ROOF_T
    ze, zr = zf(y0), zf(yc)
    sec = [(y0, ze), (y0, ze + T), (yc, zr + T), (y1, ze + T), (y1, ze), (yc, zr)]

    def roof(co):
        return (co.x * PPM, L.ROOF_Y0 + L.ROOF_ROWS * (1.0 - abs(co.y - yc) / (yc - y0)))
    eave = lambda co: (co.x * PPM, L.EAVE_Y0 + (co.z - ze) * PPM)       # noqa: E731
    fns = [eave, roof, roof, eave, P("soffit"), P("soffit")]
    for k in range(6):
        (ya, za), (yb, zb) = sec[k], sec[(k + 1) % 6]
        B.face([(x0, ya, za), (x0, yb, zb), (x1, yb, zb), (x1, ya, za)], fns[k])
    B.face([(x0, y, z) for y, z in sec], P("trim"))
    B.face([(x1, y, z) for y, z in reversed(sec)], P("trim"))
    return B


GLOW = (15.0 - 1.2, 15.0 + 1.2, 14.60, 15.05)       # x0, x1, z0, z1


def furnace_box(level):
    """The box over the furnace, its foot in the hall's roof, under a cap;
    the glowing strip low in its front."""
    B = Builder()
    ring = [(L.FX0, L.FY0), (L.FX1, L.FY0), (L.FX1, L.FY1), (L.FX0, L.FY1)]
    z0, z1 = L.F_FOOT, L.F_TOP - (L.F_CAP if level < 3 else 0.0)
    k1 = min(1.0, L.R["fbox"][3] / L.R["fbox"][4] / (z1 - z0))
    for k in range(4):
        fr = Frame(ring[k], ring[(k + 1) % 4])
        fn = uv_reg("fbox", fr.s_of, lambda co: (co.z - z0) * k1)
        holes = []
        if k == 0:
            r = (GLOW[0] - L.FX0, GLOW[1] - L.FX0, GLOW[2], GLOW[3])
            holes = [r]
            d = 0.10 if cuts(level) else 0.0
            if d:
                SB.recess(B, fr, SB.rect_poly(r), 0.0, -d, None, P("reveal_dark"))
            B.face([fr.P(s, z, -d) for s, z in SB.rect_poly(r)], uv_reg(
                "glow", lambda co, r=r, fr=fr: fr.s_of(co) - r[0], lambda co, r=r: co.z - r[2]))
        for a, b, lo, hi in free_rects(0.0, fr.L, z0, z1, holes):
            B.face([fr.P(s, z) for s, z in SB.rect_poly((a, b, lo, hi))], fn)
    B.face([(x, y, z0) for x, y in reversed(ring)], P("blank"))
    B.face([(x, y, z1) for x, y in ring], P("roof_dark"))
    heal(B)
    if level == 3:
        return [B]
    o = L.F_CAP_OV
    cap = box(L.FX0 - o, L.FX1 + o, L.FY0 - o, L.FY1 + o, z1, L.F_TOP,
              P("trim"), P("roof_dark"), P("soffit"))
    return [B, cap]


def box(x0, x1, y0, y1, z0, z1, side, top=None, bottom=None):
    return SB.box(Builder(), x0, x1, y0, y1, z0, z1, side, top or side, bottom or side)


VENTS_X = (20.6, 23.0, 25.4, 27.8)
VENT_HALF, VENT_TOP, VENT_CAP = 0.80, 15.55, 0.15


def ventilators(level):
    """The ridge's box ventilators: louvred sides under a wider cap; at LOD2
    one box each, at LOD3 one box each standing just clear of the ridge, so
    that nothing cuts the roof (lean_parts())."""
    out = []
    h, z1 = VENT_HALF, VENT_TOP
    top = P("vent_cap")
    zb = HALL_Z(HYC - h) + 0.12 if level < 3 else HALL_Z(HYC) + L.ROOF_T + GAP
    if level > 1:       # one box, between the sides' width and the cap's
        z1, h = z1 + VENT_CAP, h + 0.10
    for xc in VENTS_X:
        side = [uv_reg("vent", lambda co, xc=xc: 0.9 + co.x - xc, lambda co: 1.15 + co.z - z1),
                uv_reg("vent", lambda co: 0.9 + co.y - HYC, lambda co: 1.15 + co.z - z1)] * 2
        out.append(box(xc - h, xc + h, HYC - h, HYC + h, zb, z1, side, top, P("blank")))
        if level < 2:
            o = 0.18
            out.append(box(xc - h - o, xc + h + o, HYC - h - o, HYC + h + o, z1, z1 + VENT_CAP,
                           top, top, P("soffit")))
    return out


# =========================================================== round sections
def round_ring(centre, d, r, n):
    """n points at apothem *r* round *centre*, square to direction *d*, a flat
    facing up (or, on an upright axis, facing +Y)."""
    d = Vector(d).normalized()
    ref = Y if abs(d.z) > 0.9 else Z
    side = ref.cross(d).normalized()
    up = d.cross(side)
    k = r / math.cos(math.pi / n)
    return [Vector(centre) + side * (k * math.cos(a)) + up * (k * math.sin(a))
            for a in (math.pi / 2 + (2 * i + 1) * math.pi / n for i in range(n))]


RING = 0.5                  # the ducts' painted stiffening rings, metres apart


def tube(path, r, n, piece, flanges=(), region="duct", flange=(0.08, 0.05)):
    """A duct of apothem *r* along the polyline *path*, mitred at its bends, as
    one closed solid. Each straight run is cut every *piece* metres so the
    region repeats along it; *flanges*, distances along the whole path, stand
    out as rings (width, projection)."""
    B = Builder()
    pts = [Vector(p) for p in path]
    dirs = [(b - a).normalized() for a, b in zip(pts, pts[1:])]
    ring = round_ring(pts[0], dirs[0], r, n)
    x, y, w, h, p = L.R[region]
    first, run0 = ring, 0.0
    flg = P("duct_flange")

    def skin(a, b, fn=None):
        """The faces between two rings of the current run, V by each corner's
        own distance along it, moved by whole rings of the artwork into the
        region (squeezed into it on a far tier's long pieces)."""
        o, d = run
        va, vb = [(q - o).dot(d) for q in a], [(q - o).dot(d) for q in b]
        low = math.floor(min(va) / RING + 1e-6) * RING
        k = min(1.0, h / p / (max(vb) - low))
        for i in range(n):
            j = (i + 1) % n
            u0, u1 = x + w * i / n, x + w * (i + 1) / n
            uv = fn or [(u, y + (v - low) * k * p) for u, v in
                        ((u0, va[i]), (u1, va[j]), (u1, vb[j]), (u0, vb[i]))]
            B.face([a[i], a[j], b[j], b[i]], uv, smooth=True)

    for s, d in enumerate(dirs):
        a, b = pts[s], pts[s + 1]
        run = (a, d)
        ln = (b - a).length
        axis = [(q - a) - d * (q - a).dot(d) for q in ring]      # square offsets
        # the end's plane: the mitre with the next run, or square
        nrm = (d + dirs[s + 1]).normalized() if s + 1 < len(dirs) else d
        end = [a + o + d * ((b - a - o).dot(nrm) / d.dot(nrm)) for o in axis]
        stops = [(t, None) for t in _steps(ln, piece)]
        stops += [(f - run0, "f") for f in flanges if 0.2 < f - run0 < ln - 0.2]
        cur = ring
        for t, kind in sorted(stops, key=lambda q: q[0]):
            if kind is None:
                nxt = [a + o + d * t for o in axis]
                skin(cur, nxt)
                cur = nxt
                continue
            fw, fo = flange
            grow = 1.0 + fo / r
            lo = [a + o + d * (t - fw / 2) for o in axis]
            hi = [a + o + d * (t + fw / 2) for o in axis]
            lo2 = [a + o * grow + d * (t - fw / 2) for o in axis]
            hi2 = [a + o * grow + d * (t + fw / 2) for o in axis]
            skin(cur, lo)
            for q0, q1 in ((lo, lo2), (lo2, hi2), (hi2, hi)):
                skin(q0, q1, flg)
            cur = hi
        skin(cur, end)
        ring, run0 = end, run0 + ln
    B.face(list(reversed(first)), P("blank"))
    B.face(ring, P("blank"))
    return B


def _steps(ln, piece):
    out, t = [], piece
    while t < ln - 0.3:
        out.append(t)
        t += piece
    return out


# ============================================================= gas cleaning
DUCT_R, DUCT_Z, DUCT_Y = 0.55, 16.35, 17.4
FILTER_IN = (2.8, 14.2)             # where the raw gas enters the filter's roof
DUCT_PATH = [(L.FX0 + 0.2, DUCT_Y, DUCT_Z), (FILTER_IN[0], DUCT_Y, DUCT_Z),
             (FILTER_IN[0], FILTER_IN[1], DUCT_Z - (DUCT_Y - FILTER_IN[1])),
             (FILTER_IN[0], FILTER_IN[1], L.G_TOP - 0.15)]
SADDLE_X = 7.4                      # its saddle on the hall's roof
CLEAN_X, CLEAN_R = 1.9, 0.42
CLEAN_PATH = [(CLEAN_X, L.GY1 - 0.15, 8.7), (CLEAN_X, 19.0, 8.7), (CLEAN_X, 19.0, 2.7)]
FAN_BASE = (1.1, 4.5, 17.9, 21.2, 0.45)
FAN = (19.7, 2.0, 1.15, 2.35, 3.05)     # centre y, z; radius; x0, x1
BREECH = (2.38, 3.02, 0.85, 1.75)       # x0, x1, z0, z1
LEG_X, LEG_Y, LEG = (0.97, 4.63), (8.77, 12.6, 16.43), 0.22
HOPPERS = ((8.95, 12.40), (12.80, 16.25))


def duct_work(level):
    """The raw gas duct from the furnace box over the hall's edge into the
    filter's roof, its saddle on the hall's roof, and the clean gas duct from
    the filter's rear down to the fan."""
    n = DUCT_SIDES[level]
    total = sum((Vector(b) - Vector(a)).length for a, b in zip(DUCT_PATH, DUCT_PATH[1:]))
    fl = (2.2, 6.2, 8.7, 10.1, 12.9, total - 0.45) if level == 0 else ()
    piece = 2.5 if level < 2 else 99.0
    out = [tube(DUCT_PATH, DUCT_R, n, piece, fl)]
    zc = DUCT_Z - 0.2
    if level < 3:
        z0 = HALL_Z(DUCT_Y - 0.6) + 0.12
        out.append(box(SADDLE_X - 0.12, SADDLE_X + 0.12, DUCT_Y - 0.6, DUCT_Y + 0.6, z0, zc,
                       P("steel")))
    out.append(tube(CLEAN_PATH, CLEAN_R, (8, 6, 4, 3)[level], piece))
    return out


def filter_house(level):
    """The filter: a panelled body on two hoppers and six legs, over a screw
    conveyor and its dust box."""
    x0, x1, y0, y1 = L.GX0, L.GX1, L.GY0, L.GY1
    z0, z1 = L.G_Z0, L.G_TOP
    B = Builder()
    ring = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    for k in range(4):
        fr = Frame(ring[k], ring[(k + 1) % 4])
        n = int(round(fr.L / 4.0)) if level < 3 else 1
        w = fr.L / n
        for i in range(n):
            a = w * i
            B.face([fr.P(s, z) for s, z in SB.rect_poly((a, a + w, z0, z1))], uv_reg(
                "filter", lambda co, fr=fr, a=a: (fr.s_of(co) - a) * 4.0 / w,
                lambda co: co.z - z0))
    B.face([(x, y, z1) for x, y in ring], P("filter_top"))
    if level == 3:
        # both hoppers as one taper in the same solid; the legs are
        # lean_parts()'
        x, y, w, h, _p = L.R["hopper"]
        foot = [(2.1, 10.4), (3.5, 10.4), (3.5, 14.8), (2.1, 14.8)]
        for k in range(4):
            j = (k + 1) % 4
            B.face([foot[k] + (2.0,), foot[j] + (2.0,), ring[j] + (z0,), ring[k] + (z0,)],
                   [(x + 0.35 * w, y), (x + 0.65 * w, y), (x + w, y + h), (x, y + h)])
        B.face([q + (2.0,) for q in reversed(foot)], P("steel"))
        return [heal(B)]
    B.face([(x, y, z0) for x, y in reversed(ring)], P("filter_top"))
    out = [heal(B)]
    xc = (x0 + x1) / 2.0
    for ya, yb in HOPPERS:
        yc = (ya + yb) / 2.0
        out.append(hopper(1.20, 4.40, ya, yb, xc - 0.2, xc + 0.2, yc - 0.3, yc + 0.3, 2.2, z0))
    for x in LEG_X if level < 2 else ():
        for y in LEG_Y:
            h = LEG / 2.0
            out.append(box(x - h, x + h, y - h, y + h, 0.0, z0, P("steel")))
    if level < 2:
        out.append(box(xc - 0.25, xc + 0.25, 10.1, 15.3, 1.85, 2.25, P("steel")))
        out.append(box(xc - 0.18, xc + 0.18, 14.7, 15.1, 1.1, 1.90, P("steel")))
    out.append(box(xc - 0.8, xc + 0.8, 14.1, 15.7, 0.0, 1.2, P("motor")))
    return out


def hopper(x0, x1, y0, y1, a0, a1, b0, b1, zb, zt):
    B = Builder()
    top = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    bot = [(a0, b0), (a1, b0), (a1, b1), (a0, b1)]
    x, y, w, h, _p = L.R["hopper"]
    for k in range(4):
        j = (k + 1) % 4
        B.face([bot[k] + (zb,), bot[j] + (zb,), top[j] + (zt,), top[k] + (zt,)],
               [(x + 0.35 * w, y), (x + 0.65 * w, y), (x + w, y + h), (x, y + h)])
    B.face([q + (zt,) for q in top], P("blank"))
    B.face([q + (zb,) for q in reversed(bot)], P("steel"))
    return B


def fan_set(level):
    """The fan on its concrete base: inlet box, casing, motor, and the
    breeching into the stack."""
    x0, x1, y0, y1, zt = FAN_BASE
    yc, zc, r, fa, fb = FAN
    bx0, bx1, bz0, bz1 = BREECH
    steel = P("fan_steel")
    if level == 3:
        # one block from the inlet box to the stack
        return [box(CLEAN_X - 0.5, fb, 18.45, L.SY - 0.3, 0.0, 2.6, steel)]
    foot = zt - 0.05
    out = [box(x0, x1, y0, y1, 0.0, zt, P("conc")),
           box(CLEAN_X - 0.5, fa, 18.45, 19.55, foot, 2.85, steel)]
    n = (12, 8, 6)[level]
    B = Builder()
    ring = [(q.y, q.z) for q in round_ring((0, yc, zc), X, r, n)]
    fx, fy, fw, fh, _p = L.R["fan"]
    disc = lambda co: (fx + fw / 2 + (co.y - yc) / (r * 1.08) * fw / 2,     # noqa: E731
                       fy + fh / 2 + (co.z - zc) / (r * 1.08) * fh / 2)
    for k in range(n):
        (ya, za), (yb, zb) = ring[k], ring[(k + 1) % n]
        B.face([(fa, ya, za), (fa, yb, zb), (fb, yb, zb), (fb, ya, za)], steel)
    B.face([(fa, y, z) for y, z in ring], disc)
    B.face([(fb, y, z) for y, z in reversed(ring)], disc)
    out.append(B)
    out.append(box(fb, fb + 0.95, yc - 0.4, yc + 0.4, foot, 2.35, P("motor")))
    out.append(box(bx0, bx1, yc, L.SY - 0.3, bz0, bz1, steel))
    return out


def stack(level):
    """The stack: rolled plate with flange rings, on a concrete foot, open at
    the top round a sooted flue a metre deep."""
    n = SIDES[level]
    B = Builder()
    r, zt = L.S_R, L.S_TOP
    ringed = level < 2
    x, y, w, h, _p = L.R["stack"]
    c = (L.SX, L.SY)

    def ring(rad, z):
        return round_ring((c[0], c[1], z), Z, rad, n)

    def lift(a, b, fn=None):
        for i in range(n):
            j = (i + 1) % n
            uv = fn or [(x + w * i / n, y), (x + w * (i + 1) / n, y),
                        (x + w * (i + 1) / n, y + h), (x + w * i / n, y + h)]
            B.face([a[i], a[j], b[j], b[i]], uv, smooth=True)

    cuts_z = (L.S_FLANGES, L.S_FLANGES, (L.S_DECK,), ())[level]
    lo = L.S_FOOT - 0.05 if level < 3 else 0.0
    cur = ring(r, lo)
    first = cur
    rim = P("rim")
    for zf in cuts_z:
        if ringed and zf < L.S_DECK - 0.01:
            t, o = 0.05, 0.07
            a, a2 = ring(r, zf - t), ring(r + o, zf - t)
            b2, b = ring(r + o, zf + t), ring(r, zf + t)
            lift(cur, a)
            for p0, p1 in ((a, a2), (a2, b2), (b2, b)):
                lift(p0, p1, rim)
            cur = b
        elif level == 2 and zf == L.S_DECK:
            # the gallery as a plain plate round the stack
            a, a2 = ring(r, zf - 0.12), ring(GALLERY_R - 0.1, zf - 0.12)
            b2, b = ring(GALLERY_R - 0.1, zf), ring(r, zf)
            lift(cur, a)
            for p0, p1 in ((a, a2), (a2, b2), (b2, b)):
                lift(p0, p1, P("steel"))
            cur = b
        else:
            nxt = ring(r, zf)
            lift(cur, nxt)
            cur = nxt
    if ringed:
        a, a2, top = ring(r, zt - 0.15), ring(r + 0.06, zt - 0.15), ring(r + 0.06, zt)
        lift(cur, a)
        lift(a, a2, rim)
        lift(a2, top, rim)
    else:
        top = ring(r, zt)
        lift(cur, top)
    wallt = 0.07 if level < 2 else 0.05
    f1, f0 = ring(r - wallt, zt), ring(r - wallt, zt - 1.0)
    lift(top, f1, rim)
    soot = P("soot")
    lift(f1, f0, soot)
    B.face(f0, soot)
    B.face(list(reversed(first)), P("blank"))
    if level == 3:
        return [B]
    q = 1.1
    foot = box(c[0] - q, c[0] + q, c[1] - q, c[1] + q, 0.0, L.S_FOOT, P("conc"))
    return [B, foot]


# =============================================================== scrap yard
BAYS = [(L.YX0 + (i * 3.9) + L.Y_WALL, L.YX0 + (i + 1) * 3.9) for i in range(3)]


def yard_walls(level):
    """The three bays' concrete walls as one E-shaped solid, faced in 4 m
    panels up close."""
    t, y0, yr, y1 = L.Y_WALL, L.YY0, L.YY1 - L.Y_WALL, L.YY1
    ring = [(L.YX0, y0), (L.YX0 + t, y0)]
    for i, (a, b) in enumerate(BAYS):
        ring += [(a, yr), (b, yr), (b, y0), (b + t, y0)]
        if i == 2:
            ring[-1] = (L.YX1, y0)
    ring += [(L.YX1, y1), (L.YX0, y1)]
    B = Builder()
    x, y, w, h, p = L.R["conc"]
    for a, b in zip(ring, ring[1:] + ring[:1]):
        fr = Frame(a, b)
        if fr.L < 0.5:
            B.face([fr.P(s, z) for s, z in SB.rect_poly((0, fr.L, 0, L.Y_H))], P("conc"))
            continue
        n = max(1, int(math.ceil(fr.L / 4.0 - 0.01))) if level < 2 else 1
        for i in range(n):
            s0, s1 = fr.L * i / n, fr.L * (i + 1) / n
            k = min(p, w / (s1 - s0))
            B.face([fr.P(s, z) for s, z in SB.rect_poly((s0, s1, 0, L.Y_H))],
                   lambda co, s0=s0, k=k, fr=fr: (x + (fr.s_of(co) - s0) * k, y + co.z * p))
    fn = P("conc")
    # top and bottom, bay by bay, so every face is a rectangle
    for z, flip in ((L.Y_H, False), (0.0, True)):
        rects = [(L.YX0, L.YX1, yr, y1), (L.YX0, L.YX0 + t, y0, yr)]
        rects += [(b, b + t if i < 2 else L.YX1, y0, yr) for i, (_a, b) in enumerate(BAYS)]
        for xa, xb, ya, yb in rects:
            q = [(xa, ya, z), (xb, ya, z), (xb, yb, z), (xa, yb, z)]
            B.face(list(reversed(q)) if flip else q, P("blank") if flip else fn)
    return heal(B)


HEAPS = ((2.45, "heap_a", False, 3), (1.75, "heap_b", False, 8), (2.20, "heap_a", True, 21))


def heap_height(i, u, v, smooth=False):
    """Height of heap *i* over its bay at u (0..1 across) and v (0 at the toe,
    1 at the rear wall); *smooth*, the same all across."""
    H, _, _, seed = HEAPS[i]
    rnd = random.Random(seed)
    cu, cv = rnd.uniform(0.38, 0.62), rnd.uniform(0.52, 0.66)
    rise = min(1.0, v / cv) ** 0.8
    fall = 1.0 - 0.30 * max(0.0, (v - cv) / (1.0 - cv)) ** 1.5
    across = 1.0 - 0.32 * (abs(u - cu) / max(cu, 1.0 - cu)) ** 1.6
    if smooth:
        return H * rise * fall
    j = random.Random("%d %.3f %.3f" % (seed, u, v)).uniform(-0.10, 0.10)
    return H * max(0.0, rise * fall * across + (j if 0.05 < v < 0.98 else 0.0))


def heap(i, level):
    """One heap as a closed faceted mound: a height field from a ragged toe
    to the rear wall, its sides and back a little way into the concrete."""
    nx, ny = HEAP_GRID[level]
    x0, x1 = BAYS[i][0] - 0.05, BAYS[i][1] + 0.05
    y1 = L.YY1 - L.Y_WALL + 0.05
    _, region, turned, seed = HEAPS[i]
    B = Builder()
    rnd = random.Random(seed + 100)
    toes = [19.55 + 0.75 * abs(2 * rnd.random() - 1) for _ in range(6)]

    def at(a, b):
        u, v = a / nx, b / ny
        toe = toes[int(round(u * 5))] if level < 3 else 19.85
        z = 0.0 if b == 0 else heap_height(i, u, v, level == 3)
        return (x0 + (x1 - x0) * u, toe + (y1 - toe) * v, z)
    rx, ry, rw, rh, _p = L.R[region]

    def uv(co):
        u, v = (co.x - x0) / (x1 - x0), min(1.0, max(0.0, (co.y - 19.5) / (y1 - 19.5)))
        if turned:
            u, v = 1.0 - u, 1.0 - v
        return (rx + u * rw, ry + v * rh)
    for a in range(nx):
        for b in range(ny):
            p, q, r, s = at(a, b), at(a + 1, b), at(a + 1, b + 1), at(a, b + 1)
            if (a + b) % 2:
                B.face([p, q, r], uv)
                B.face([p, r, s], uv)
            else:
                B.face([p, q, s], uv)
                B.face([q, r, s], uv)
    down = lambda p: (p[0], p[1], 0.0)      # noqa: E731
    dark = P("soot")
    for b in range(ny):
        for a, rev in ((0, False), (nx, True)):
            q = [at(a, b), at(a, b + 1), down(at(a, b + 1)), down(at(a, b))]
            B.face(list(reversed(q)) if rev else q, dark)
    for a in range(nx):
        B.face([at(a, ny), at(a + 1, ny), down(at(a + 1, ny)), down(at(a, ny))], dark)
    low = [down(at(a, 0)) for a in range(nx + 1)]
    low += [down(at(nx, b)) for b in range(1, ny + 1)]
    low += [down(at(a, ny)) for a in range(nx - 1, -1, -1)]
    low += [down(at(0, b)) for b in range(ny - 1, 0, -1)]
    B.face(list(reversed(low)), P("blank"))
    return B


# ================================================================ downpipes
def _spec(name):
    return next(s for s in HALL + BAY + OFFICE if s["name"] == name)


def eave_pipe(name, plan, eave, ov):
    spec = _spec(name)
    fr = Frame(spec["p0"], spec["p1"])
    return (name, DP.eave_pipe(spec["p0"], spec["p1"], fr.s_at(plan), eave, L.TAN, ov))


PIPES = [eave_pipe("hall_front", 6.5, L.H_EAVE, L.H_OV)] + [
    eave_pipe("hall_rear", x, L.H_EAVE, L.H_OV) for x in (29.5, 18.0, 6.5)] + [
    eave_pipe("bay_front", x, L.B_EAVE, L.B_OV) for x in (12.45, 26.85, 41.25)] + [
    eave_pipe("bay_rear", 41.25, L.B_EAVE, L.B_OV)]


# ================================================================== ladders
# The roofs are 1:8, so the kit is the wall ladder alone: up the hall's blank
# left gable at its rear corner, passing outside the rake. The furnace box,
# the filter and the stack have theirs.
PAINT = RS.Paint(L.ATLAS, strip=L.PIPE_STRIP)
STACK_FACE = L.SY + L.S_R


def ladders():
    out = {}
    s = 0.80
    y = L.HY1 - s
    e = RS.Eave((L.HX0, L.HY1), (L.HX0, L.HY0), HALL_Z(y + 0.4), L.RAKE,
                HALL_Z(y - 0.4) + L.ROOF_T, 0.0)
    out["hall"] = RS.WallLadder(e, s, foot=0.0, lean=True)
    e = RS.Eave((L.GX1, L.GY1), (L.GX0, L.GY1), L.G_TOP, 0.05, L.G_TOP, 0.0)
    out["filter"] = RS.WallLadder(e, 0.80, lean=True, brackets=[4.7, 6.4, 8.2, 10.0])
    e = RS.Eave((L.SX + 1.0, STACK_FACE), (L.SX - 1.0, STACK_FACE), L.S_DECK, 0.10, L.S_DECK, 0.0)
    out["stack"] = RS.WallLadder(e, 1.0, foot=L.S_FOOT + GAP, lean=True,
                                 brackets=[1.0 + 1.75 * k for k in range(10)])
    z = HALL_Z(L.FY1 + 0.3) + L.ROOF_T + 0.10
    e = RS.Eave((L.FX1, L.FY1), (L.FX0, L.FY1), L.F_TOP - L.F_CAP, L.F_CAP_OV, L.F_TOP, 0.0)
    out["box"] = RS.WallLadder(e, 1.2, foot=z, lean=True, brackets=[0.5, 1.6, 2.6])
    return out


LADDERS = ladders()
CAGES = {k: RS.Cage(LADDERS[k], modes=CAGE_MODES) for k in ("hall", "filter", "stack")}


def ladder_kit(level):
    if level == 3:
        return []
    kit = list(LADDERS.values()) + list(CAGES.values())
    if level == 2:
        # the stack's stops under its gallery, a plain plate there
        z = L.S_DECK - 0.12 - RS.LADDER_TOP - 0.05
        e = RS.Eave((L.SX + 1.0, STACK_FACE), (L.SX - 1.0, STACK_FACE), z, 0.10, z, 0.0)
        low = RS.WallLadder(e, 1.0, foot=L.S_FOOT + GAP, lean=True, brackets=[1.0])
        kit = [LADDERS["hall"], low, CAGES["hall"], RS.Cage(low, modes=CAGE_MODES)]
    return RS.solids(kit, level, PAINT, extents=True, modes=LADDER_MODES, forms=LADDER_FORMS)


# ================================================================ lean bars
def bar(B, p, q, w, side, fn, ends=(None, None), d=None):
    """A three-sided bar from *p* to *q*: a flat *w* wide along *side*, its
    apex *d* (w) out on the other hand of side x direction; its ends square
    or in the planes (point, normal) of *ends*."""
    p, q = Vector(p), Vector(q)
    ax = (q - p).normalized()
    sv = (Vector(side) - ax * Vector(side).dot(ax)).normalized()
    up = sv.cross(ax)
    d = w if d is None else d
    sec = [sv * (-w / 2), sv * (w / 2), up * d]
    rings = []
    for c, pl in ((p, ends[0]), (q, ends[1])):
        pts = [c + o for o in sec]
        if pl is not None:
            pts = [v + ax * ((Vector(pl[0]) - v).dot(Vector(pl[1])) / ax.dot(Vector(pl[1])))
                   for v in pts]
        rings.append(pts)
    a, b = rings
    for k in range(3):
        j = (k + 1) % 3
        B.face([a[k], a[j], b[j], b[k]], fn)
    B.face(list(reversed(a)), fn)
    B.face(b, fn)


def loop_bar(B, pts, w, h, fn, closed=True):
    """A level three-sided rail along plan polyline *pts* at their z: flat
    underside *w* wide, apex *h* up, mitred, closed or with square ends."""
    P3 = [Vector(p) for p in pts]
    m = len(P3)
    segs = m if closed else m - 1
    N = [((P3[(i + 1) % m] - P3[i]).normalized()).cross(Z) for i in range(segs)]
    rings = []
    for k in range(m):
        a = N[k - 1] if closed or k else N[0]
        b = N[k] if closed or k < segs else N[-1]
        o = (a + b) / (1.0 + a.dot(b))
        rings.append([P3[k] - o * w / 2, P3[k] + o * w / 2, P3[k] + Z * h])
    for i in range(segs):
        a, b = rings[i], rings[(i + 1) % m]
        for k in range(3):
            j = (k + 1) % 3
            B.face([a[k], a[j], b[j], b[k]], fn)
    if not closed:
        B.face(list(reversed(rings[0])), fn)
        B.face(rings[-1], fn)


def lamp(B, fr, s, z, w=0.42):
    """A wall lamp: a steel box with its lit lens on the front, GAP off the
    wall."""
    h, d = 0.15, 0.16
    a, b, body = s - w / 2, s + w / 2, P("lamp_body")
    f = [fr.P(q, r, GAP + d) for q, r in ((a, z), (b, z), (b, z + h), (a, z + h))]
    k = [fr.P(q, r, GAP) for q, r in ((a, z), (b, z), (b, z + h), (a, z + h))]
    B.face(f, P("lens"))
    B.face(list(reversed(k)), body)
    B.face([k[0], k[1], f[1], f[0]], P("lens"))
    for i in (1, 2, 3):
        j = (i + 1) % 4
        B.face([f[i], k[i], k[j], f[j]], body)


GALLERY_R = 1.42
CANOPY = (ENTRY_X - 1.4, ENTRY_X + 1.4, 0.0, L.OY0, 2.62, 2.80)
SIGN_X, SIGN_Z = L.SIGN_X, L.SIGN_Z
RAIL_Z = 1.0


def lean_parts(level):
    """Everything thin that touches nothing: lamps and sign to LOD2, the
    filter's roof rail and bracing and the stack's gallery to LOD1."""
    out = []

    def part(name):
        B = Builder()
        out.append((B, name))
        return B
    # the sign
    if level < 3:
        fr = Frame(OFFICE[0]["p0"], OFFICE[0]["p1"])
        sx0, sz = SIGN_X - 1.8, SIGN_Z
        B, t = part("sign"), 0.06
        q = SB.rect_poly((sx0, sx0 + 3.6, sz, sz + 0.5))
        B.face([fr.P(s, z, GAP + t) for s, z in q], uv_item(fr, "sign", sx0, sz))
        B.face([fr.P(s, z, GAP) for s, z in reversed(q)], P("trim"))
        for (a, b), (c, d) in zip(q, q[1:] + q[:1]):
            B.face([fr.P(c, d, GAP + t), fr.P(a, b, GAP + t), fr.P(a, b, GAP), fr.P(c, d, GAP)],
                   P("trim"))
        # the lamps over the doors
        g = _spec("bay_right")
        fr = Frame(g["p0"], g["p1"])
        lamp(part("lamp_load"), fr, fr.s_at(LOAD_Y), 4.95, 0.6)
        lamp(part("lamp_man"), fr, fr.s_at(MAN_Y), 2.45)
        g = _spec("hall_right")
        fr = Frame(g["p0"], g["p1"])
        lamp(part("lamp_scrap"), fr, fr.s_at(SCRAP_Y), 5.45, 0.6)
        lamp(part("lamp_entry"), Frame(OFFICE[0]["p0"], OFFICE[0]["p1"]), ENTRY_X, 2.90)
    steel = P("steel")
    if level == 3:
        out += [(B, "vent") for B in ventilators(level)]
    if level > 1:
        # the filter's legs; the last tier keeps the outer corners', clear of
        # the hall's dark wall, each a spike on its point
        for x in LEG_X if level == 2 else LEG_X[:1]:
            o = 1.0 if x > 2 else -1.0
            for y in LEG_Y if level == 2 else LEG_Y[::2]:
                if level == 2:
                    bar(part("filter_leg"), (x + 0.1 * o, y, 0.0), (x + 0.1 * o, y, L.G_Z0 - GAP),
                        0.3, (0, -o, 0), steel, d=0.26)
                    continue
                B, zt = part("filter_leg"), 3.40
                top = [(x - 0.2, y - 0.2, zt), (x + 0.2, y - 0.2, zt), (x, y + 0.2, zt)]
                foot = (x - 0.05, y, 0.0)
                for k in range(3):
                    B.face([top[k], foot, top[(k + 1) % 3]], steel)
                B.face(top, steel)
    if level < 2:
        # the filter's roof rail
        i = 0.08
        ring = [(L.GX0 + i, L.GY0 + i), (L.GX1 - i, L.GY0 + i), (L.GX1 - i, L.GY1 - i),
                (L.GX0 + i, L.GY1 - i)]
        zt = L.G_TOP + RAIL_Z
        for dz in ((0.0, -0.5) if level == 0 else (0.0,)):
            loop_bar(part("filter_rail"), [p + (zt + dz,) for p in ring], 0.05, 0.05, steel)
        spots = [(x, y) for x in (L.GX0 + 0.17, L.GX1 - 0.17)
                 for y in ((8.77, 11.3, 13.9, 16.43) if level == 0 else (8.77, 16.43))]
        for x, y in spots:
            o = 1.0 if x > 2 else -1.0
            bar(part("filter_post"), (x, y, L.G_TOP + GAP), (x, y, zt), 0.05, (0, -o, 0), steel,
                d=0.045)
        # its bracing, one X a side in each frame, the two bars either side
        # of the legs' centre plane
        for x in LEG_X:
            for ya, yb in zip(LEG_Y, LEG_Y[1:]):
                a, b = ya + LEG / 2 + GAP, yb - LEG / 2 - GAP
                for (za, zb), o in (((0.35, 4.0), -1.0), ((4.0, 0.35), 1.0)):
                    bar(part("filter_brace"), (x + 0.02 * o, a, za), (x + 0.02 * o, b, zb), 0.09,
                        -Z * o, steel, ends=(((0, a, 0), Y), ((0, b, 0), Y)), d=0.05)
        gallery(part, level)
    return out


def gallery(part, level):
    """The stack's gallery: a deck round three quarters of it, open where the
    ladder comes up, on brackets, with a hand rail and a knee rail."""
    n = SIDES[level]
    zd = L.S_DECK
    steel = P("steel")
    ang = [math.pi / 2 + (2 * i + 1) * math.pi / n for i in range(n)]
    skip = 2 if level == 0 else 1       # corners left out: the ladder's gap
    use = ang[skip - 1:n - skip + 1] if level == 0 else ang[0:n]
    use = [a for a in use]

    def at(r, a, z):
        k = r / math.cos(math.pi / n)
        return Vector((L.SX + k * math.cos(a), L.SY + k * math.sin(a), z))
    # deck: a thin C-shaped plate, GAP off the plate
    B = part("deck")
    ri, ro, t = L.S_R + GAP, GALLERY_R, 0.06
    for a, b in zip(use, use[1:]):
        for z, flip in ((zd, False), (zd - t, True)):
            q = [at(ri, a, z), at(ro, a, z), at(ro, b, z), at(ri, b, z)]
            B.face(list(reversed(q)) if flip else q, steel)
        B.face([at(ro, a, zd - t), at(ro, b, zd - t), at(ro, b, zd), at(ro, a, zd)], steel)
        B.face([at(ri, b, zd - t), at(ri, a, zd - t), at(ri, a, zd), at(ri, b, zd)], steel)
    for a, rev in ((use[0], False), (use[-1], True)):
        q = [at(ri, a, zd - t), at(ro, a, zd - t), at(ro, a, zd), at(ri, a, zd)]
        B.face(list(reversed(q)) if rev else q, steel)
    rr = GALLERY_R - 0.06
    for dz in ((RAIL_Z, 0.5) if level == 0 else (RAIL_Z,)):
        loop_bar(part("deck_rail"), [at(rr, a, zd + dz) for a in use], 0.045, 0.045, steel,
                 closed=False)
    mids = use if level == 0 else use[::2]
    for k, a in enumerate(mids):
        rad = Vector((math.cos(a), math.sin(a), 0.0))
        tan = Vector((-math.sin(a), math.cos(a), 0.0))
        p = at(rr - 0.075, a, zd + GAP)
        e = 0.05 if k == 0 else (-0.05 if k == len(mids) - 1 else 0.0)
        p += tan * e
        bar(part("deck_post"), p, p + Z * (RAIL_Z - GAP), 0.045, -tan, steel, d=0.035)
        if level == 0 and k % 2 == 0:
            q0 = at(L.S_R + 0.03, a, zd - 0.95)
            q1 = at(GALLERY_R - 0.22, a, zd - t - GAP)
            bar(part("deck_bracket"), q0, q1, 0.06, tan, steel, d=0.05,
                ends=(None, ((0, 0, zd - t - GAP), Z)))


# ================================================================ assembly
def smooth_rounds(bm, level):
    """Smooth the stack's and the ducts' skins round their axes and keep every
    other edge sharp: a skin face is known by the region it samples."""
    uv = bm.loops.layers.uv.active
    boxes = [tuple(v / L.ATLAS for v in L.R[n][:4]) for n in ("stack", "duct")]

    def skin(f):
        u = sum(lp[uv].uv.x for lp in f.loops) / len(f.loops)
        v = sum(lp[uv].uv.y for lp in f.loops) / len(f.loops)
        return any(x <= u <= x + w and y <= v <= y + h for x, y, w, h in boxes)
    skins = {f for f in bm.faces if skin(f)}
    for f in bm.faces:
        f.smooth = f in skins
    for e in bm.edges:
        fs = e.link_faces
        e.smooth = len(fs) == 2 and fs[0] in skins and fs[1] in skins \
            and fs[0].normal.angle(fs[1].normal, 0.0) < math.radians(360.0 / SIDES[level] + 2.0)


def tidy(obj, level):
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=1e-4)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    # coplanar leftovers of the wall rectangles and the boolean, keeping UV
    # seams and every real edge
    bmesh.ops.dissolve_limit(bm, angle_limit=0.001, verts=bm.verts[:], edges=bm.edges[:],
                             delimit={'UV', 'MATERIAL'})
    bmesh.ops.triangulate(bm, faces=bm.faces[:], quad_method='BEAUTY', ngon_method='BEAUTY')
    flat = [f for f in bm.faces if f.calc_area() < 1e-8]
    if flat:
        bmesh.ops.dissolve_degenerate(bm, dist=1e-5, edges=bm.edges[:])
        bmesh.ops.triangulate(bm, faces=bm.faces[:], quad_method='BEAUTY', ngon_method='BEAUTY')
        flat = [f for f in bm.faces if f.calc_area() < 1e-8]
    if flat:
        raise ValueError("LOD%d keeps %d zero-area triangles, e.g. at %s"
                         % (level, len(flat), tuple(flat[0].calc_center_median())))
    smooth_rounds(bm, level)
    bm.to_mesh(obj.data)
    bm.free()


def canopy(level):
    """The entrance's canopy: a slab, at LOD3 a wedge on the same edge, for
    the plan bounds' front lies on it."""
    x0, x1, y0, y1, z0, z1 = CANOPY
    if level < 3:
        return box(*CANOPY, P("canopy"), P("coping"), P("soffit"))
    B, y1, zm = Builder(), y1 + 0.1, (z0 + z1) / 2.0
    a, b = [[(x, y1, z0), (x, y0, zm), (x, y1, z1)] for x in (x0, x1)]
    B.face([a[0], b[0], b[1], a[1]], P("soffit"))
    B.face([a[1], b[1], b[2], a[2]], P("canopy"))
    B.face([a[2], b[2], b[0], a[0]], P("blank"))
    B.face(a, P("canopy"))
    B.face(list(reversed(b)), P("canopy"))
    return B


def solids(level):
    """Every solid that goes through the union, hall first."""
    out = [hall_body(HALL, level), hall_body(BAY, level), office_body(level),
           gable_slab(L.HX0 - L.RAKE, L.HX1 + L.RAKE, L.HY0 - L.H_OV, L.HY1 + L.H_OV, HALL_Z),
           gable_slab(L.BX0 - L.RAKE, L.BX1 + L.RAKE, L.BY0 - L.B_OV, L.BY1 + L.B_OV, BAY_Z)]
    out += furnace_box(level)
    if level < 3:
        out += ventilators(level)
    out += duct_work(level) + filter_house(level) + fan_set(level) + stack(level)
    out += [yard_walls(level)] + [heap(i, level) for i in range(3)]
    out.append(canopy(level))
    out += [B for B, _ in DP.solids([p for _, p in PIPES], *PIPE_MODES[level], L.PIPE_STRIP,
                                    L.ATLAS)]
    return out


def build_lod(level):
    objs = []
    for i, B in enumerate(solids(level)):
        bmesh.ops.recalc_face_normals(B.bm, faces=B.bm.faces[:])
        objs.append(to_object(B, "tmp_%d" % i))
    obj = union(objs[0], objs[1:], snap=asset_build.SNAP)
    obj.name = "{}_LOD{}".format(ASSET, level)
    obj.data.name = obj.name + "_mesh"
    tidy(obj, level)
    lean = lean_parts(level)
    for B, _ in lean:
        bmesh.ops.recalc_face_normals(B.bm, faces=B.bm.faces[:])
        for e in B.bm.edges:
            e.smooth = False
    kit = ladder_kit(level)
    if lean or kit:
        RS.append(obj, lean + kit, check=True)
    return obj


# ================================================================== checks
def check_layout():
    """What has to agree before any geometry is worth looking at."""
    bad = []
    for spec in HALL + BAY + OFFICE:
        fr = Frame(spec["p0"], spec["p1"])
        rects = item_rects(spec)
        zb = spec["eave"] - L.BAND_H
        for k, r in rects:
            if r[0] < 0.3 or r[1] > fr.L - 0.3:
                bad.append("%s: %s within 0.3 m of the wall's end" % (spec["name"], k))
            if r[3] > zb + EPS:
                bad.append("%s: %s runs up into the band" % (spec["name"], k))
            if k in L.FLOORS and r[2] < EPS:
                bad += DF.problems(L.FLOORS[k], "%s's %s" % (spec["name"], k), r, L.REVEAL[k])
        for i, (ka, a) in enumerate(rects):
            for kb, b in rects[i + 1:]:
                if SB.overlap(a, b, 0.3):
                    bad.append("%s: %s and %s within 0.3 m" % (spec["name"], ka, kb))
        for i, (w, p) in enumerate(PIPES):
            if w == spec["name"]:
                bad += DP.problems(p, "downpipe %d on %s" % (i, w),
                                   [(k, r[0], r[1]) for k, r in rects])
    bad += RS.problems(LADDERS["hall"], "the hall's ladder", [])
    bad += RS.problems(CAGES["hall"], "the hall's cage", [])
    bad += RS.problems(LADDERS["filter"], "the filter's ladder",
                       [("clean gas duct", L.GX1 - CLEAN_X - CLEAN_R, L.GX1 - CLEAN_X + CLEAN_R)])
    bad += RS.problems(CAGES["filter"], "the filter's cage", [])
    bad += RS.problems(LADDERS["stack"], "the stack's ladder", [])
    bad += RS.problems(CAGES["stack"], "the stack's cage", [])
    if L.TAN > 1.0 / 8.0:
        bad.append("the roofs are steeper than 1:8 and need the whole roof kit")
    # plan bounds: 42 x 26
    for what, v, lo, hi in (("bay's rake", L.BX1 + L.RAKE, 0, 42), ("yard", L.YX1, 0, 42),
                            ("yard", L.YY1, 0, 26), ("hall's eave", L.HY1 + L.H_OV, 0, 26),
                            ("canopy", CANOPY[2], 0, 26)):
        if not lo - EPS <= v <= hi + EPS:
            bad.append("the %s leaves the 42 x 26 plan" % what)
    # the loader's lane: 7 m between the bay's wall and the scrap bays
    if L.YY0 - L.BY1 < 7.0:
        bad.append("the loader's lane is under 7 m")
    if not L.BY1 + 0.5 < SCRAP_Y - 2.25 and SCRAP_Y + 2.25 < L.YY0 - 0.5:
        bad.append("the scrap door is not on the lane")
    # the glowing strip clear of the roof below it
    if GLOW[2] < HALL_Z(L.FY0) + L.ROOF_T + 0.2:
        bad.append("the furnace box's strip is buried in the roof")
    if BAY_Z(L.BY0 - L.B_OV) < L.O_TOP + 0.1:
        bad.append("the bay's rake meets the office's parapet")
    return bad


def build_all():
    """Build every tier; the tier bookkeeping is asset_build's."""
    return BUILD.build_all(check_layout, build_lod)


# =================================================================== facts
def facts():
    """The geometry facts sidecar's per-asset half, in the build frame.

    The footprint is the outer wall outline of the three joined volumes at the
    ground. The gas cleaning plant and the scrap bays' walls stand outside it:
    they are inside the plan bounds, the consumer's obstacle. The ground
    storey is the melt hall, the finishing bay and the office's ground floor
    inside 0.2 m walls; the upper one the office's. The loader's lane is open
    ground beside the hall, not a passage through it."""
    def door(door_id, kind, wall_name, item, main=False, ds=0.0):
        spec = _spec(wall_name)
        r = next(r for k, r in item_rects(spec) if k == item)
        w, h = L.LEAF[item]
        return model_facts.wall_door(door_id, kind, spec["p0"], spec["p1"],
                                     (r[0] + r[1]) / 2.0 + ds, 0.0, w, h, main)
    t = 0.4
    office = (L.OX1 - L.OX0 - t) * (L.OY1 - L.OY0 - t)
    ground = office + (L.HX1 - L.HX0 - t) * (L.HY1 - L.HY0 - t) \
        + (L.BX1 - L.BX0 - t) * (L.BY1 - L.BY0 - t)
    leaf = L.LEAF_X + L.LEAF["entry"][0] / 2.0 - L.OPENINGS["entry"][0] / 2.0
    return {
        "hero": False,
        "dwellings": 0,
        "footprint": [(L.OX0, L.OY0), (L.OX1, L.OY0), (L.BX0, L.BY0), (L.BX1, L.BY0),
                      (L.BX1, L.BY1), (L.HX1, L.BY1), (L.HX1, L.HY1), (L.HX0, L.HY1),
                      (L.HX0, L.HY0), (L.BX0, L.HY0), (L.BX0, L.OY1), (L.OX0, L.OY1)],
        "storeys": [(0.0, ground), (L.STOREY, office)],
        "doors": [door("office", "entrance", "office_front", "entry", main=True, ds=leaf),
                  door("loading", "vehicle", "bay_right", "load"),
                  door("loading_man", "service", "bay_right", "man"),
                  door("scrap", "vehicle", "hall_right", "scrap")],
        "passages": [],
    }


if __name__ == "__main__":
    BUILD.main(build_all, facts)
