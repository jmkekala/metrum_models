# SPDX-License-Identifier: GPL-3.0-or-later

"""Deterministic rebuild of lamellitalo_kolme_tiilta, all four LOD tiers.

    python3 facade_atlas.py export                 # the textures, first
    blender --background source.blend --python build.py

A long Finnish apartment block of 2014-25 that reads as three brick houses in
a row: each in its own brick behind its own parapet, the middle one's rising
along the street, two dark slots between them. On the yard bronze balcony
boxes step sideways from storey to storey.

The three houses and the two joints are one closed solid, meshed directly:
the slots, the doors' niches and the loggia column are steps of its outline
and nothing is buried. Walls are written without regard to their neighbours'
corners; element_facade.conform() evens them. A brick wall is laid with a
marker for UVs and lay_brick() then cuts it where its brick's block repeats.
Balcony boxes and roof equipment are closed solids standing BAL_GAP clear.
Every number shared with the atlas comes from facade_atlas.py.
"""

import functools
import importlib
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import bmesh  # noqa: E402
import facade_atlas as L  # noqa: E402
importlib.reload(L)       # an interactive session must not keep a stale layout

sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "scripts"))
import asset_build  # noqa: E402
import door_floor as DF  # noqa: E402
import element_facade as EF  # noqa: E402
import model_facts  # noqa: E402
import shell_build as SB  # noqa: E402
from shell_build import InwardFrame, overlap, rect_poly  # noqa: E402

asset_build.check_toolchain()
TINT = (1.0, 0.88, 0.72)         # the reference lit factor, warm white
BUILD = asset_build.Asset(L.ASSET, HERE, L.VARIANTS, L.DEFAULT_VARIANT, tint=TINT)
Builder = functools.partial(SB.Builder, L.ATLAS)
PPM, EPS = L.PPM, 1e-6

# ------------------------------------------------------------------- massing
# Front (the street) faces -Y; the block runs along X.
HX, S = L.HX, L.STOREY
A, M, C = L.HOUSES
Y_NOSE = M.front                 # the slots' slabs end on the middle front, -6.60
JAMB = 0.25                      # a house's brick returns this far into a slot
PAR_T = 0.30                     # a parapet's thickness
COPE = 0.10                      # its sheet edge
JOINTS = tuple((s * L.JOINT_X - L.JOINT_W / 2.0, s * L.JOINT_X + L.JOINT_W / 2.0)
               for s in (-1.0, 1.0))
LOG = (L.LOG_X - L.LOG_W / 2.0, L.LOG_X + L.LOG_W / 2.0)
LOGGIA = EF.Balcony(drop=0.05, slab=0.20, front=1.10, thick=0.08, lip=0.06)
LOG_FOOT = LOGGIA.levels(L.FLOORS[0])[0]          # 2.75

# roof equipment: (x0, x1, y0, y1, height over the deck)
PLANT = ((-26.40, -21.40, -1.60, 1.80, 1.70), (1.60, 7.20, -1.60, 1.80, 1.70),
         (14.00, 19.00, -1.60, 1.80, 1.70))
HATCH = tuple((h.door - 0.5, h.door + 0.5, y, y + 1.0, 0.35)
              for h, y in zip(L.HOUSES, (3.0, -4.2, 3.0)))
VENTS = tuple((x - 0.3, x + 0.3, y - 0.3, y + 0.3, 0.60) for x, y in (
    (-28.6, 2.6), (-17.0, 2.6), (-13.6, -3.0), (-7.0, 2.8), (-4.2, -2.6), (7.6, 3.6),
    (12.8, 3.0), (24.6, -2.8), (28.0, 2.6)))

# ---------------------------------------------------------------------- tiers
# ring: the dark surround on the wall and the opening recessed inside it; cut:
# one recess the surround's size; flush: a flat face. From LOD2 walls are tiles.
MODES = {"foot": ("ring", "cut"), "front": ("ring", "flush"), "yard": ("ring", "flush"),
         "gable": ("ring", "flush")}
DEPTH = {"ring": 0.16, "cut": 0.14}
BOX_IN = 0.08                    # a balcony's front and glazing, behind its frame
LOG_MODES = ("tray", "well", "box")
LOG_FAR = 0.60                   # the far tier's loggia column, its fronts painted


# ================================================================ UV mappings
def patch(name):
    return SB.uv_patch(L.PATCHES[name])


def region(fr, name, s0, z0, flip=False):
    return SB.uv_region(fr, L.REGIONS[name], s0, z0, PPM, flip)


def far(fr, name, s0, z0, flip=False):
    return SB.uv_region(fr, L.FAR[name], s0, z0, L.Q, flip)


def spread(fr, rect, box):
    """Atlas *rect* stretched over *box* (s0, s1, z0, z1) of a wall."""
    x, y, w, h = rect
    s0, s1, z0, z1 = box
    return lambda co: (x + (fr.s_of(co) - s0) / (s1 - s0) * w, y + (co.z - z0) / (z1 - z0) * h)


# --------------------------------------------------------------------- brick
MARK, FINE = 4096.0, 8.0         # a wall's marker: MARK px a wall, FINE px a metre
WALLS = []                       # (frame, metres of the bond before s = 0, house or None)


def brick(fr, run, key):
    """UVs that only mark a wall of house *key*'s brick, or the ribbed one's
    (None), *run* metres along the house's bond, for lay_brick()."""
    WALLS.append((fr, run, key))
    n = len(WALLS) * MARK
    return lambda co: (n + 200.0 + fr.s_of(co) * FINE, 200.0 + co.z * FINE)


def cheapest_cuts(lo, hi, step, most, crossed):
    """The multiples of *step* to cut a run lo..hi at: no piece longer than
    *most*, fewest edges *crossed(position)* and fewest cuts."""
    first, last = math.floor(lo / step + EPS), math.ceil(hi / step - EPS)
    reach = int(round(most / step))
    best = {first: (0.0, ())}
    for i in range(first + 1, last + 1):
        price = 0.0 if i == last else 1.5 + crossed(i * step)
        best[i] = min((best[j][0] + price, best[j][1] + (i,))
                      for j in range(max(first, i - reach), i))
    return [first * step] + [i * step for i in best[last][1]]


def lay_brick(B):
    """Cut every marked wall into pieces its brick's block covers and lay the
    block on each. Pieces begin on whole bricks and even courses of one bond
    that runs round the corners and up from the ground storey's top, so the
    bond never breaks; the cuts keep off the windows where they can."""
    bm, uv = B.bm, B.uv
    for n, (fr, run, key) in enumerate(WALLS, 1):
        faces = [f for f in bm.faces if int(f.loops[0][uv].uv.x * L.ATLAS // MARK) == n]
        if not faces:
            continue
        x, y, w, h = (L.GX, L.GY, L.GW, L.GH) if key is None else L.BLOCK[key]
        w, h, z0 = w / PPM, h / PPM, 0.0 if key is None else S

        def u(co):
            return fr.s_of(co) + run

        def v(co):
            return co.z - z0

        def split(part, axis, step, most, plane):
            """*part*'s faces by their piece along *axis*: {start: faces}."""
            inside = set(part)
            rim = [sorted(axis(q.co) for q in e.verts) for e in {e for f in part for e in f.edges}
                   if sum(f in inside for f in e.link_faces) == 1]
            at = [axis(q.co) for f in part for q in f.verts]
            cuts = cheapest_cuts(min(at), max(at), step, most, lambda c: sum(
                a + 1e-4 < c < b - 1e-4 for a, b in rim))
            for c in cuts[1:-1]:
                co, no = plane(c)
                got = bmesh.ops.bisect_plane(
                    bm, geom=part + list({e for f in part for e in f.edges})
                    + list({q for f in part for q in f.verts}),
                    dist=1e-5, plane_co=co, plane_no=no)
                part = [g for g in got["geom"] if isinstance(g, bmesh.types.BMFace)]
            out = {}
            for f in part:
                m = axis(f.calc_center_median())
                out.setdefault(max(c for c in cuts[:-1] if c <= m), []).append(f)
            return out
        rows = {0.0: faces} if key is None else split(
            faces, v, 2 * 5 / PPM, h, lambda c: ((0.0, 0.0, z0 + c), (0.0, 0.0, 1.0)))
        for v0, row in sorted(rows.items()):
            for u0, part in sorted(split(row, u, 16 / PPM, w,
                                         lambda c: (fr.P(c - run, 0.0), fr.t)).items()):
                for f in part:
                    B.set_uv(f, lambda co: (x + (u(co) - u0) * PPM, y + (v(co) - v0) * PPM))


# ==================================================================== openings
def rects(kind, s, z):
    return SB.item_rects(L.OPENINGS[kind], s, z)


def opening(B, fr, kind, s, z, mode, flip=False):
    """Faces for one window; returns the outline it leaves in the wall."""
    outer, inner = rects(kind, s, z)
    fn = region(fr, kind, outer[0], outer[2], flip)
    out, hole = rect_poly(outer), rect_poly(inner)
    steel = [patch("sill")] + [patch("steel")] * 3
    if mode == "flush":
        B.face([fr.P(*p) for p in out], fn)
    elif mode == "cut":
        SB.recess(B, fr, out, 0.0, DEPTH[mode], fn, steel)
    else:
        SB.recess(B, fr, hole, 0.0, DEPTH[mode], fn, steel)
        for k in range(4):
            n = (k + 1) % 4
            B.face([fr.P(*p) for p in (out[k], out[n], hole[n], hole[k])], fn)
    return out


def niche(B, fr, h):
    """A street door's timber niche on its slab; returns its rectangle."""
    s = fr.s_at(h.door)
    r = (s - L.NICHE_W / 2.0, s + L.NICHE_W / 2.0, 0.0, L.NICHE_H)
    x, y, _w, _h = L.REGIONS["oak"]

    def oak(co):
        return (x - fr.out_of(co) * PPM, y + co.z * PPM)
    DF.recess(B, fr, r, 0.0, L.NICHE_D, region(fr, "entrance", r[0], 0.0),
              [None, oak, patch("soffit"), oak], L.SLAB)
    return r


# ====================================================================== walls
def upper(B, fr, h, run, spans, items, mode, notch=None):
    """A brick wall over the ground storey with the *items*, (kind, s, z),
    in it: *spans*, its ends and its top at either, a sheet edge along the
    top; *notch* (s0, s1) leaves the loggia column out."""
    (s0, t0), (s1, t1) = spans
    placed = [opening(B, fr, k, s, z, mode) for k, s, z in items]
    foot = [(s0, S)]
    if notch:
        a, b = notch
        foot += [(a, S), (a, L.Z_TOP), (b, L.Z_TOP), (b, S)]
    SB.fill_region(B, fr, foot + [(s1, S), (s1, t1 - COPE), (s0, t0 - COPE)], placed,
                   brick(fr, run, h.key))
    B.face([fr.P(*p) for p in ((s0, t0 - COPE), (s1, t1 - COPE), (s1, t1), (s0, t0))],
           patch("coping"))


def far_upper(B, fr, h, name, spans, notch=None):
    """The same on the far tiers: three tiles of two storeys, then plain
    brick for the parapet."""
    (s0, t0), (s1, t1) = spans
    ends = (s0, s1) if not notch else (s0,) + notch + (s1,)
    for a, b in zip(ends[::2], ends[1::2]):
        for z in (3.0, 9.0, 15.0):
            EF.panel(B, fr, a, b, z, z + 6.0, far(fr, name, s0, z))
    parapet(B, fr, h, spans, L.Z_TOP)


def parapet(B, fr, h, spans, z0):
    """Plain brick from *z0* up, one face over one block."""
    (s0, t0), (s1, t1) = spans
    B.face([fr.P(*p) for p in ((s0, z0), (s1, z0), (s1, t1), (s0, t0))],
           spread(fr, L.BLOCK[h.key], (s0, s1, z0, max(t0, t1, z0 + 2.8))))


def street(B, h, level):
    fr = InwardFrame((h.x0, h.front), (h.x1, h.front))
    spans = ((0.0, h.top0), (h.w, h.top1))
    notch = (LOG[0] - h.x0, LOG[1] - h.x0) if h is C else None
    door = niche(B, fr, h)
    if level > 1:
        far_upper(B, fr, h, "front_" + h.key, spans, notch)
        EF.panel(B, fr, 0.0, door[0], 0.0, S,
                 far(fr, "g_half", door[0] - L.HALF_W, 0.0, flip=True))
        right = [(door[1], 0.0), (h.w, 0.0), (h.w, S)]
        if notch and level == 2:                  # the lowest front hangs under the storey
            right += [(notch[1], S), (notch[1], LOG_FOOT), (notch[0], LOG_FOOT), (notch[0], S)]
        B.face([fr.P(*p) for p in right + [(door[1], S)]], far(fr, "g_half", door[1], 0.0))
        x, y, _w, _h = L.FAR["g_half"]
        B.face([fr.P(*p) for p in rect_poly((door[0], door[1], L.NICHE_H, S))],
               lambda co: (x + (fr.s_of(co) - door[0]) * 6.0, y + co.z * L.Q))
    else:
        mode = MODES["front"][level]
        items = [(k, x - h.x0, z + L.SILL[k]) for n, z in enumerate(L.FLOORS)
                 for k, x in h.street(n)]
        upper(B, fr, h, 0.0, spans, items, mode, notch)
        placed = [opening(B, fr, k, x - h.x0, z, MODES["foot"][level], flip)
                  for k, x, z, flip in L.ground_street(h)]
        head = [(h.w, S)]
        if notch:
            head += [(notch[1], S), (notch[1], LOG_FOOT), (notch[0], LOG_FOOT), (notch[0], S)]
        SB.fill_region(B, fr, [(0.0, 0.0)] + DF.notch(door) + [(h.w, 0.0)] + head + [(0.0, S)],
                       placed, brick(fr, 0.0, None))
    if notch:
        loggias(B, fr, notch, level)


def loggias(B, fr, notch, level):
    """The loggia column: bronze fronts between slab edges, the flats' glazed
    walls behind; on the last tier one shallow recess, painted."""
    a, b = notch
    if level == 3:
        SB.recess(B, fr, rect_poly((a, b, S, L.Z_TOP)), 0.0, LOG_FAR, None,
                  [patch("bronze_top"), patch("cheek"), patch("ceiling"), patch("cheek")])
        for z in (3.0, 9.0, 15.0):
            EF.panel(B, fr, a, b, z, z + 6.0, far(fr, "front_c", 0.0, z), out=LOG_FAR)
        return
    fx, fy, _w, _h = L.REGIONS["bfront"]
    bx, by, _w, bh = L.REGIONS["lodge"]

    def uv(part, k):
        z0 = L.FLOORS[k]
        if part == "front":
            return lambda co: (fx + 8.0 + (fr.s_of(co) - a) * PPM, fy + (co.z - z0 + 0.25) * PPM)
        if part == "back":
            return lambda co: (bx + (fr.s_of(co) - a) * PPM,
                               by + min((co.z - z0 + 0.05) * bh / 2.80, bh))
        return patch({"floor": "pave", "soffit": "ceiling", "rim": "bronze_top",
                      "inner": "bronze_in", "well": "bronze_well"}.get(part, "cheek"))
    EF.stack(B, fr, a, b, L.LOG_D, L.FLOORS, L.Z_TOP, LOGGIA, LOG_MODES[level], uv)


def yard(B, h, level):
    fr = InwardFrame((h.x1, L.Y_R), (h.x0, L.Y_R))
    spans = ((0.0, h.top1), (h.w, h.top0))
    if level > 1:
        far_upper(B, fr, h, "yard_" + h.key, spans)
        cuts = [0.0] + [h.w / 2.0 + d * h.pitch for d in (-0.5, 0.5)] + [h.w]
        for n in range(3):
            mid = h.w / 2.0 + (n - 1) * h.pitch
            EF.panel(B, fr, cuts[n], cuts[n + 1], 0.0, S, far(fr, "g_bay", mid - 3.30, 0.0))
        return
    mode = MODES["yard"][level]
    items = [(k, h.x1 - x, z + L.SILL[k]) for n, z in enumerate(L.FLOORS) for k, x in h.yard(n)]
    upper(B, fr, h, h.w + (L.GABLE_W if h is not M else L.Y_R - h.front), spans, items, mode)
    placed = [opening(B, fr, k, h.x1 - x, z, mode) for k, x, z, _f in L.ground_yard(h)]
    SB.fill_region(B, fr, rect_poly((0.0, h.w, 0.0, S)), placed, brick(fr, 0.0, None))


def gable(B, h, level):
    """The outer end of house a or c."""
    if h is A:
        fr, run = InwardFrame((h.x0, L.Y_R), (h.x0, h.front)), -L.GABLE_W
    else:
        fr, run = InwardFrame((h.x1, h.front), (h.x1, L.Y_R)), h.w
    w, t = fr.L, h.top0
    if level > 1:
        far_upper(B, fr, h, "gable_" + h.key, ((0.0, t), (w, t)))
        EF.panel(B, fr, 0.0, w, 0.0, S, far(fr, "g_gable", 0.0, 0.0))
        return
    mode = MODES["gable"][level]
    items = []
    for n, z in enumerate(L.FLOORS):
        k, off = L.gable_window(n)
        items.append((k, w / 2.0 + (off if h is A else -off), z + L.SILL[k]))
    upper(B, fr, h, run, ((0.0, t), (w, t)), items, mode)
    placed = [opening(B, fr, "wide", w / 2.0, L.SILL["wide"], mode)]
    SB.fill_region(B, fr, rect_poly((0.0, w, 0.0, S)), placed, brick(fr, run, None))


def slot_side(B, h, sgn, level):
    """A house's end in a slot: its brick returned a stretcher's length, dark
    sheet behind it, brick again over the joint's cap."""
    x, t = (h.x1, h.top1) if sgn > 0 else (h.x0, h.top0)
    fr = InwardFrame((x, h.front), (x, L.Y_R)) if sgn > 0 else \
        InwardFrame((x, L.Y_R), (x, h.front))
    depth, back = L.Y_SLOT - h.front, L.Y_R - h.front
    nose = Y_NOSE - h.front                       # where the slab begins
    foot = DF.T if nose < EPS else 0.0

    def P(d, z):
        return fr.P(d if sgn > 0 else fr.L - d, z)

    def face(pts, fn):
        pts = SB.dedupe(pts)
        B.face([P(*p) for p in (pts if sgn > 0 else pts[::-1])], fn)
    run = h.w if sgn > 0 else -fr.L
    zj = L.Z_JOINT
    top = t if level > 1 else t - COPE
    ring = [(0.0, S), (JAMB, S), (JAMB, zj), (back, zj), (back, top), (0.0, top)]
    if level == 3:                                # the brick's return is a pixel here
        face([(0.0, zj), (back, zj), (back, top), (0.0, top)],
             spread(fr, L.BLOCK[h.key], (0.0, fr.L, zj, zj + 2.8)))
    elif level == 2:
        face(ring, spread(fr, L.BLOCK[h.key], (0.0, fr.L, 0.0, 30.0)))
        face([(0.0, foot), (JAMB, foot), (JAMB, S), (0.0, S)],
             spread(fr, (L.GX, L.GY, L.GW, L.GH), (0.0, fr.L, 0.0, S)))
    else:
        # the L in two, so that neither folds back on itself when it is cut
        fn = brick(fr, run, h.key)
        face([(0.0, S), (JAMB, S), (JAMB, zj), (JAMB, top), (0.0, top)], fn)
        face([(JAMB, zj), (back, zj), (back, top), (JAMB, top)], fn)
        face([(0.0, top), (back, top), (back, t), (0.0, t)], patch("coping"))
        face([(0.0, foot), (JAMB, foot), (JAMB, S), (0.0, S)], brick(fr, run, None))
    x0, y0, w0, h0 = L.REGIONS["sheet"]

    def sheet(co):
        d = max(co.y - h.front - JAMB, 0.0)
        return (x0 + d / (depth - JAMB) * w0, y0 + co.z / 22.0 * h0)
    # nose is JAMB on the outer houses, whose sheet then starts on the slab
    if level < 3:
        face([(JAMB, DF.T), (depth, DF.T), (depth, zj), (JAMB, zj)], sheet)
    else:
        face([(0.0, foot), (nose, foot), (nose, DF.T), (depth, DF.T), (depth, zj), (0.0, zj)],
             sheet)


def joint(B, x0, x1):
    """The slot's back between two houses, its slab, its cap, and the dark
    strip that carries the joint down the yard wall."""
    rx, ry, rw, rh = L.REGIONS["sheet"]

    def sheet(co):
        return (rx + (co.x - x0) / (x1 - x0) * rw, ry + co.z / 22.0 * rh)
    zj, t = L.Z_JOINT, DF.T
    nose = InwardFrame((x0, Y_NOSE), (x1, Y_NOSE))
    slab = DF.uv(nose, L.SLOT_SLAB, 0.0)
    B.face([(x0, Y_NOSE, 0.0), (x1, Y_NOSE, 0.0), (x1, Y_NOSE, t), (x0, Y_NOSE, t)], slab)
    B.face([(x0, Y_NOSE, t), (x1, Y_NOSE, t), (x1, L.Y_SLOT, t), (x0, L.Y_SLOT, t)], slab)
    B.face([(x0, L.Y_SLOT, t), (x1, L.Y_SLOT, t), (x1, L.Y_SLOT, zj), (x0, L.Y_SLOT, zj)], sheet)
    B.face([(x0, L.Y_SLOT, zj), (x1, L.Y_SLOT, zj), (x1, L.Y_R, zj), (x0, L.Y_R, zj)],
           patch("slot_top"))
    B.face([(x1, L.Y_R, 0.0), (x0, L.Y_R, 0.0), (x0, L.Y_R, zj), (x1, L.Y_R, zj)], sheet)


def roof(B, h):
    """A house's parapet from above and the felt inside it."""
    x0, x1, y0, y1, p = h.x0, h.x1, h.front, L.Y_R, PAR_T
    out = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    inn = [(x0 + p, y0 + p), (x1 - p, y0 + p), (x1 - p, y1 - p), (x0 + p, y1 - p)]

    def up(q):
        return q + (h.top(q[0]),)
    fx, fy, fw, fh = L.REGIONS["felt"]
    for k in range(4):
        n = (k + 1) % 4
        B.face([up(out[k]), up(out[n]), up(inn[n]), up(inn[k])], patch("cap"))
        B.face([inn[n] + (L.Z_DECK,), inn[k] + (L.Z_DECK,), up(inn[k]), up(inn[n])],
               patch("inner"))
    B.face([q + (L.Z_DECK,) for q in inn],
           lambda co: (fx + (co.x - x0) / h.w * fw, fy + (co.y - y0) / (y1 - y0) * fh))


def body(level):
    B = Builder()
    WALLS.clear()
    for h in L.HOUSES:
        street(B, h, level)
        yard(B, h, level)
        roof(B, h)
        if h is not M:
            gable(B, h, level)
    for h, sgn in ((A, 1), (M, -1), (M, 1), (C, -1)):
        slot_side(B, h, sgn, level)
    for x0, x1 in JOINTS:
        joint(B, x0, x1)
    EF.conform(B)
    (rim,) = SB.rim_loops(B, 1)                   # the floor, and nothing else, is open
    if any(abs(v.co.z) > EPS for v in rim):
        raise ValueError("LOD%d: a wall is missing over the ground" % level)
    SB.cap(B, rim, patch("blank"))
    lay_brick(B)
    return B


# ================================================================ loose solids
def balcony(x, zf, level):
    """One balcony box, its back BAL_GAP off the wall."""
    B = Builder()
    x0, x1 = x - L.BAL_W / 2.0, x + L.BAL_W / 2.0
    y0, y1 = L.Y_R + L.BAL_GAP, L.Y_B
    z0, z1 = zf - L.BAL_FOOT, zf - L.BAL_FOOT + L.BAL_H
    fr = InwardFrame((x1, y1), (x0, y1))
    fn = region(fr, "bfront", 0.0, z0)
    if level == 0:                                # front and glazing behind a frame
        e = 0.10
        hole = (e, L.BAL_W - e, z0 + L.BAL_FOOT, z1 - 0.12)
        o, i = rect_poly((0.0, L.BAL_W, z0, z1)), rect_poly(hole)
        for k in range(4):
            n = (k + 1) % 4
            B.face([fr.P(*p) for p in (o[k], o[n], i[n], i[k])], fn)
        SB.recess(B, fr, i, 0.0, BOX_IN, fn, [patch("bronze_top")] + [patch("bronze_in")] * 3)
    else:
        EF.panel(B, fr, 0.0, L.BAL_W, z0, z1, fn)
    rx, ry, rw, _rh = L.REGIONS["bside"]

    def side(co):
        return (rx + min((L.Y_B - co.y) * PPM, rw), ry + (co.z - z0) * PPM)
    B.face([(x1, y0, z0), (x1, y1, z0), (x1, y1, z1), (x1, y0, z1)], side)
    B.face([(x0, y1, z0), (x0, y0, z0), (x0, y0, z1), (x0, y1, z1)], side)
    B.face([(x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1)], patch("blank"))
    B.face([(x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)], patch("bronze_top"))
    B.face([(x0, y1, z0), (x1, y1, z0), (x1, y0, z0), (x0, y0, z0)], patch("bronze_under"))
    return B


def far_stack(h, x):
    """The last tier's stack: one box as wide as both shifts, the boxes and
    the wall beside them painted on it."""
    B = Builder()
    x0, x1 = x - L.STACK_W / 2.0, x + L.STACK_W / 2.0
    y0, y1, z0, z1, q = L.Y_R + L.BAL_GAP, L.Y_B, L.Z_STACK0, L.Z_STACK1, L.QS
    fx, fy, _w, _h = L.FAR["stack_" + h.key]
    rx, ry, _w, _h = L.FAR["side_" + h.key]

    def front(co):
        return (fx + (co.z - z0) * q, fy + (x1 - co.x) * q)

    def side(up):
        return lambda co: (rx + (co.z - z0 + up) * q, ry + (y1 - co.y) * q)
    return SB.box(B, x0, x1, y0, y1, z0, z1, [patch("blank"), side(S), front, side(0.0)],
                  patch("bronze_top"), patch("bronze_under"))


def on_deck(spec, sides, top):
    x0, x1, y0, y1, up = spec
    z = L.Z_DECK + L.BAL_GAP
    return SB.box(Builder(), x0, x1, y0, y1, z, z + up, sides, top, patch("blank"))


def loose(level):
    out = []
    for h in L.HOUSES:
        for x in h.stacks():
            if level == 3:
                out.append((far_stack(h, x), "tmp_stack"))
                continue
            for k, z in enumerate(L.FLOORS):
                out.append((balcony(h.balcony(k, x), z, level), "tmp_balcony"))
    out += [(on_deck(p, patch("plant"), patch("plant_top")), "tmp_plant") for p in PLANT]
    if level < 3:
        out += [(on_deck(p, patch("vent"), patch("hatch")), "tmp_hatch") for p in HATCH]
    if level < 2:
        out += [(on_deck(p, patch("vent"), patch("plant_top")), "tmp_vent") for p in VENTS]
    return out


def build_lod(level):
    return split_long(EF.assemble(L.ASSET, level, body(level), [], loose(level)))


def split_long(obj):
    """Triangulate the walls that have corners in line on their edges: the
    exporter's own split leaves triangles without area among them."""
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    long = [f for f in bm.faces if len(f.verts) > 4 and any(
        abs(lp.calc_angle() - math.pi) < 1e-4 for lp in f.loops)]
    bmesh.ops.triangulate(bm, faces=long, ngon_method="BEAUTY")
    flat = [f for f in bm.faces if f.calc_area() < 1e-5]
    if flat:
        raise ValueError("%s: %d triangles without area" % (obj.name, len(flat)))
    bm.to_mesh(obj.data)
    bm.free()
    return obj


# ===================================================================== checks
# The block whose plot this one takes over: its plan and its street doors, in
# the exported frame, relative to the pivot.
OLD_BOUNDS = (30.65, 6.925)
OLD_DOORS = ((-21.60, 6.875), (0.0, 6.875), (21.60, 6.875))
DOOR_TOL = 0.30


def limit_problems(piv, half):
    """The plan's *half* sizes and the street doors about pivot *piv* against
    the old block's; prints the differences."""
    bad = []
    for h, (ox, oz) in zip(L.HOUSES, OLD_DOORS):
        dx, dz = h.door - piv[0] - ox, -(h.front - piv[1]) - oz
        print("LIMIT door at x %.2f: dx %+.4f dz %+.4f (at most %.2f)" % (ox, dx, dz, DOOR_TOL))
        if max(abs(dx), abs(dz)) > DOOR_TOL:
            bad.append("the door at x %.2f is off its old place" % ox)
    print("LIMIT half plan %.4f x %.4f within %.4f x %.4f" % (tuple(half) + OLD_BOUNDS))
    if half[0] > OLD_BOUNDS[0] + 1e-4 or half[1] > OLD_BOUNDS[1] + 1e-4:
        bad.append("the plan leaves the old bounds")
    return bad


def check_layout():
    """The constraints that are invisible in the numbers and plain once
    rendered; a list of what is wrong."""
    p = limit_problems((0.0, 0.0), (HX, max(-A.front, L.Y_B)))
    if abs(A.front + L.Y_B) > EPS or abs(A.x0 + C.x1) > EPS:
        p.append("the plan is not symmetric about the pivot")
    if len(L.FLOORS) * 9 != 54:
        p.append("not 54 dwellings")

    def clear(name, rs, width, gap=0.25):
        for n, a in enumerate(rs):
            if a[0] < gap or a[1] > width - gap:
                p.append("%s: an opening at %.2f crowds the wall's end" % (name, a[0]))
            if any(overlap(a, b, gap) for b in rs[n + 1:]):
                p.append("%s: openings overlap at %.2f" % (name, a[0]))
    for h in L.HOUSES:
        rs = [rects(k, x - h.x0, z + L.SILL[k])[0] for n, z in enumerate(L.FLOORS)
              for k, x in h.street(n)]
        if h is C:
            rs.append((LOG[0] - h.x0, LOG[1] - h.x0, LOG_FOOT, L.Z_TOP))
        clear("street " + h.key, rs, h.w)
        s = h.door - h.x0
        rs = [rects(k, x - h.x0, z)[0] for k, x, z, _f in L.ground_street(h)]
        clear("street foot " + h.key,
              rs + [(s - L.NICHE_W / 2, s + L.NICHE_W / 2, 0.0, L.NICHE_H)], h.w)
        rs = [rects(k, h.x1 - x, z)[0] for k, x, z, _f in L.ground_yard(h)]
        clear("yard foot " + h.key, rs, h.w, 0.15)
        for n, z in enumerate(L.FLOORS):
            rs = [rects(k, h.x1 - x, z + L.SILL[k])[0] for k, x in h.yard(n)]
            for x in h.stacks():
                s = h.x1 - h.balcony(n, x)
                rs.append((s - L.BAL_W / 2, s + L.BAL_W / 2, z - L.BAL_FOOT,
                           z - L.BAL_FOOT + L.BAL_H))
            clear("yard %s, floor %d" % (h.key, n + 1), rs, h.w)
        for x0, x1, y0, y1, _up in [q for q in PLANT + HATCH + VENTS if h.x0 < q[0] < h.x1]:
            if min(x0 - h.x0, h.x1 - x1, y0 - h.front, L.Y_R - y1) < PAR_T + 0.5:
                p.append("roof equipment at %.1f, %.1f is not clear of the parapet" % (x0, y0))
    kit = [q[:4] for q in PLANT + HATCH + VENTS]
    if any(overlap(a, b, 0.3) for n, a in enumerate(kit) for b in kit[n + 1:]):
        p.append("roof equipment overlaps")
    p += DF.problems(L.SLAB, "a street door", (0.0, L.NICHE_W, 0.0, L.NICHE_H), L.NICHE_D)
    p += DF.problems(L.SLOT_SLAB, "a slot", (0.0, L.JOINT_W, 0.0, L.Z_JOINT), L.Y_SLOT - Y_NOSE)
    return p


def build_all():
    return BUILD.build_all(check_layout, build_lod)


# ====================================================================== facts
def facts():
    """The sidecar's per-asset half, in the build frame. A door's threshold is
    on its house's front plane, the mouth of the niche whose slab carries it,
    1.50 m in front of the leaf. The footprint is the walls at the ground, the
    slots its notches. A storey's area is that outline less its niches or its
    loggia; balconies count in none."""
    lo, hi = asset_build.plan_box(BUILD.lod(0))
    bad = limit_problems(BUILD.pivot, [max(abs(lo[i]), abs(hi[i])) for i in (0, 1)])
    if bad:
        raise ValueError("; ".join(bad))
    foot = []
    for h in L.HOUSES:
        foot += [(h.x0, h.front), (h.x1, h.front)]
        if h is not C:
            foot += [(h.x1, L.Y_SLOT), (h.x1 + L.JOINT_W, L.Y_SLOT)]
    foot += [(HX, L.Y_R), (-HX, L.Y_R)]
    whole = sum(h.w * (L.Y_R - h.front) for h in L.HOUSES) \
        + 2.0 * L.JOINT_W * (L.Y_R - L.Y_SLOT)
    ids = ("stair_a", "stair_b", "stair_c")       # from the viewer's left
    return {
        "hero": False, "dwellings": 9 * len(L.FLOORS), "footprint": foot,
        "storeys": [(0.0, whole - 3.0 * L.NICHE_W * L.NICHE_D)]
        + [(z, whole - L.LOG_W * L.LOG_D) for z in L.FLOORS],
        "doors": [model_facts.wall_door(i, "entrance", (h.x0, h.front), (h.x1, h.front),
                                        h.door - h.x0, 0.0, L.LEAF_W, L.LEAF_H, main=h is M)
                  for i, h in zip(ids, L.HOUSES)],
    }


def render_views(out_dir, level=0, res=(1600, 1000)):
    """The working views CLAUDE.md asks for before export, and more at eye
    level; not committed."""
    return SB.render_views(BUILD, out_dir, level, res, figures=((2.6, -8.4), (-3.2, 8.6)), views=(
        SB.AERIAL, SB.AERIAL_REAR,
        SB.look("eye_front", (20.0, -38.0, 1.7), (-1.0, -6.0, 10.5), 24.0),
        SB.look("eye_rear", (-24.0, 38.0, 1.7), (-1.0, 6.0, 10.5), 24.0),
        SB.look("entrance", (5.5, -17.0, 1.7), (1.6, -6.0, 3.2)),
        SB.look("balconies", (-12.0, 25.0, 9.0), (-2.5, 6.0, 9.0)),
        SB.look("slot", (14.5, -20.0, 1.7), (9.6, -6.0, 5.0)),
        SB.look("loggia", (38.0, -24.0, 15.0), (26.0, -6.0, 13.0), 40.0),
        SB.look("top_street", (30.0, -36.0, 34.0), (4.0, 0.0, 20.0), 35.0)))


if __name__ == "__main__":
    BUILD.main(build_all, facts)
