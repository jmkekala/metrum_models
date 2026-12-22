# SPDX-License-Identifier: GPL-3.0-or-later

"""puutavara_auto: a Finnish timber truck with a folded crane, all four tiers.

    python3 cab_atlas.py export
    blender --background --python build.py

The leading unit of the timber combination (CLAUDE.md, The timber
combination): a three-axle truck, one steered front axle and two driven
twin axles, with a high-roof cab, a headboard, two bunks with their
stanchion pairs, one bundle of saw logs as the load part, and a timber
crane folded upright at the tail (column, main boom up, outer boom down,
closed grapple), which is body and stays when the load is hidden. The
dolly's eye is pinned at the tow point under the tail, (0, 4.60, 0.90).

The atlas, the twin wheels, the bunks, the rear lamps and the logs are
scripts/timber_unit.py's (TU); the cab's pictures and plan rings are
cab_atlas.py's (L). This file keeps the truck's stations, the cab, the
crane and what each tier carries. Every solid is closed and apart from its
neighbours by TU.G.

The origin is on the ground at the centre of the plan box; the body runs
from y -4.975 (front) to +4.975.
"""

import math
import os
import sys

import bmesh
import bpy
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(HERE))),
                                "scripts"))
import asset_build  # noqa: E402
import model_facts  # noqa: E402
import timber_unit as TU  # noqa: E402
import vehicle_build as VB  # noqa: E402
import vehicle_ids as vi  # noqa: E402
import cab_atlas as L  # noqa: E402

asset_build.check_toolchain()
ASSET = L.ASSET
V = VB.VehicleAsset(ASSET, HERE, [("plain", True)], "plain", "timber_truck",
                    preview_paint=(0.050, 0.125, 0.240))

G = TU.G
TOW = (0.0, 4.60, 0.90)
TAIL = 4.975
FRONT_AXLE = -3.575
FRONT_X, FRONT_W = 1.04, 0.315            # the front wheels: centre |x|, width
AXLE_END = 0.70                           # the front axle beam's end, short of a turned wheel
AXLES = (1.70, 1.70 + TU.AXLE_GAP)        # the driven pair
GUARD_R = (0.565, 0.585)                  # the front wheels' round guards
GUARD_X = (0.66, L.CAB_HW)
ARCH_BACK = FRONT_AXLE + 0.565            # the block behind the front wheel
UNDER = (0.60, 0.60, L.LOW_Z[1])          # the dark mass under the cab: |x|, z
BUNDLE = (-2.35, 3.15)                    # the logs' envelope
BUNKS = tuple(BUNDLE[0] + p for p in TU.FAR_POSTS[:2])   # where the far picture has posts
HEADBOARD = (1.20, -2.56, -2.50, 1.522, 3.62)
CHASSIS = (-2.67, 4.52, 0.80, 1.08)       # the dark chassis rails: y, z
SUB_Y = (-2.60, 4.828)                    # the painted subframe on them
SUB_Z = ((1.082, 1.298), (1.30, 1.52))    # its two rails; the bunks stand on the upper
CROSS = (-2.40, -0.50, 1.00, 3.60, 4.75)
HANGER = (0.34, 0.44, 1.15, 3.59, 0.60)
TANK = (0.52, 1.20, -2.25, -0.95, 0.46, 1.04)     # x, y, z
BOX_R = (0.52, 1.18, -2.25, -1.55, 0.50, 1.04)    # the battery box on the right
TANK_R = (0.60, 1.15, -1.45, -0.95, 0.55, 1.00)
SIDE_RAIL = (1.20, 1.23, -0.75, 1.10)
SIDE_RAIL_Z = ((0.50, 0.60), (0.80, 0.90))
SIDE_POSTS = (-0.55, 0.90)
COUPLING = (0.328, 4.40, 4.52, 0.78, 1.078)       # the cross-member over the jaw
JAW = (0.09, 4.522, 4.548, 0.82, 0.98)
CARRIER = (1.21, 4.83, 4.873, 1.03, 1.21)
HOUSING = (4.875, TAIL, 1.02, 1.22)       # rear lamp housings: y, z; all above the drawbar
LENS_Z = (1.07, 1.17)
PLATE = (0.30, 4.875, 4.90, 1.05, 1.19)
FLAP = (0.66, 1.24, 3.60, 3.62, 0.14, 0.72)
# front lamps on the bumper's face: |x| from the outside in, and the lamp
POD = (L.TIP, L.FRONT - G, 0.60, 0.76)
POD_X = (0.55, 0.99)
POD_CELLS = ((0.97, 0.87, "ind"), (0.87, 0.72, 7), (0.72, 0.58, 8))
DRL = (0.59, 0.97, 0.775, 0.805)
BAR = (0.62, -4.13, -4.09, L.ROOF_Z + G, L.ROOF_Z + 0.10)   # the roof's lamp bar
BAR_CELLS = ((0.56, 0.38), (0.32, 0.14))
ROOF_MARK = (0.90, 1.00, -4.13, -4.09, L.ROOF_Z + G, L.ROOF_Z + 0.045)
SUNVISOR = (1.03, L.TIP + 0.005, -4.832, 3.03, 3.10)   # the visor over the screen: |x|, y, z
REPEATER = (-4.56, 1.36)                  # the side repeater: y, z
# amber side markers: y, |x| of the lens, z, length, depth
MARKERS = ((-2.84, 1.26, 0.95, 0.12, 0.008), (SIDE_POSTS[0], 1.25, 0.85, 0.12, 0.018),
           (BUNKS[1], TU.BUNK_X + 0.02, 1.632, 0.10, 0.018), (4.94, 1.24, 1.12, 0.06, 0.018))
MIRROR = (1.415, -4.60)                   # the mirror post: |x|, y
# the crane, on the centre line behind the load
CRANE_Y = 4.15
BEAM = (1.22, 3.98, 4.32, 1.524, 1.74)
LEG = (1.06, 1.22, 4.03, 4.27, 0.66, 1.522)
PAD = (1.02, 1.24, 3.99, 4.31, 0.60, 0.658)
SLEW = (0.26, 1.742, 2.02)
COLUMN = (0.14, 4.02, 4.28, 2.022, 2.60)
HEAD = (0.15, 3.98, 4.32, 2.602, 2.80)
MAIN = ((4.13, 2.84), (4.42, 3.98), (0.13, 0.11), 0.11)     # from, to (y, z), half depths, |x|
KNUCKLE = (0.14, 4.30, 4.80, 4.016, 4.13)
OUTER = ((4.68, 3.985), (4.80, 2.30), (0.10, 0.085), 0.09)
LINK = (0.06, 4.74, 4.86, 2.07, 2.29)
YOKE = (0.24, 4.67, 4.93, 1.99, 2.068)
TINE = ((0.19, 1.96), (0.37, 1.72), (0.06, 1.44))           # a tine in (x, z), closed
TINE_Y = (4.69, 4.91)
CYL = ((4.00, 2.04), (4.18, 2.886), (4.30, 3.45), 0.215)    # foot, gland, eye (y, z); |x|
FAR_APEX = ((4.50, 4.10), (4.72, 4.10))  # LOD2's boom tops, without the knuckle
CRANE_TOP = KNUCKLE[4]

CR = TU.K("crane")
TRIM = TU.K("trim")
VISOR = TU.K("visor")
PLAIN, PAINTED = TU.K(), TU.K(paint=True)
GLASS_WS, GLASS_SIDE = TU.K(surface=32), TU.K(surface=33)


def side(sgn, a, b):
    return tuple(sorted((sgn * a, sgn * b)))


def unit(v):
    v = np.asarray(v, float)
    return v / np.linalg.norm(v)


# ================================================================ charts
def front_px(p):
    return TU.at("cab_front", p[3] + L.S0, p[2] - L.LOW_Z[0], L.CPPM)


def side_px(p):
    return TU.at("cab_side", p[1] - L.TIP, p[2] - L.LOW_Z[0], L.CPPM)


def back_px(p):
    return TU.at("cab_back", p[0] + L.CAB_HW, p[2] - L.RINGS[0][0], L.BPPM)


def roof_px(p):
    return TU.at("cab_roof", p[0] + L.CAB_HW, p[1] - L.TIP, L.BPPM)


def ws_px(p):
    return TU.at("glass_ws", p[3] + L.WS_S0, p[2] - L.SCREEN_Z[0], L.BPPM)


def win_px(p):
    return TU.at("glass_side", p[1] - L.WIN_Y0, p[2] - L.SCREEN_Z[0], L.BPPM)


def put(S, pts, k, px=None):
    """Face *pts* (x, y, z, s) on solid *S*, mapped by chart *px* or onto
    *k*'s patch."""
    S.add([p[:3] for p in pts], k, uvs=[px(p) for p in pts] if px else None)


def fan(S, pts, k, px=None, root=0):
    """A convex cap as a fan from point *root*, which lies on no line
    through two neighbours of the rest."""
    pts = pts[root:] + pts[:root]
    for i in range(1, len(pts) - 1):
        put(S, [pts[0], pts[i], pts[i + 1]], k, px)


# ================================================================ the cab
def plan_ring(z, f, w, arcs, tail=None):
    """A full plan ring at height z, counter-clockwise from above: the
    x > 0 half from the grille's edge (the shell's rings, where the corner
    has points) or the flat front's end to the back, then its mirror.
    *tail* cuts the half off at a back wall ahead of the side window."""
    half = L.half_ring(f, w, arcs, shoulder=bool(arcs) and tail is None)
    if tail is not None:
        half = half[:len(arcs or ()) + 2] + [(w, tail, None)]
    return ([(x, y, z, s) for x, y, s in half]
            + [(-x, y, z, None if s is None else -s) for x, y, s in reversed(half)])


def edge_kind(j, nh, arcs, shoulder):
    """What edge j of a plan ring of half length nh is, and the corner
    segment's index from the front."""
    if j == 2 * nh - 1:
        return "front", 0
    if j == nh - 1:
        return "back", 0
    e = j if j < nh - 1 else 2 * nh - 2 - j
    if shoulder:
        if e == 0:
            return "shoulder", 0
        e -= 1
    narc = len(arcs or ())
    if e <= narc:
        return "arc", e
    return (("pillar", "door", "sleeper") if arcs is not None else ("door", "sleeper"))[
        e - narc - 1], 0


def shell_face(band, kind, e, level):
    """A shell face's K and chart: the screen and the visor run across the
    front and onto the first corner segments; the grille is the flat front
    between its shoulders (on LOD2, which has none, a painted face under
    the grille's picture); the side pane is the door's face of the screen
    band."""
    if kind in ("front", "shoulder", "arc"):
        wrap = kind != "arc" or e < L.GLASS_ARCS[level]
        if band == "screen" and wrap:
            return GLASS_WS, ws_px
        if (band == "visor" and wrap) or (band == "grille" and kind == "front" and level <= 1):
            return PLAIN, front_px
        return PAINTED, front_px
    if kind == "back":
        return PAINTED, back_px
    if band == "screen" and kind == "door":
        return GLASS_SIDE, win_px
    return PAINTED, side_px


def cab_shell(level):
    """The cab over the bumper's block: one closed loft through the plan
    rings, the panes its own faces."""
    defs = [L.RINGS[i] for i in L.TIER_RINGS[level]]
    arcs = L.ARCS[level]
    rings = [plan_ring(z, f, w, arcs) for z, f, w, _b in defs]
    n = len(rings[0])
    S = TU.Solid()
    for a in range(len(rings) - 1):
        for j in range(n):
            k, px = shell_face(defs[a][3], *edge_kind(j, n // 2, arcs, bool(arcs)), level)
            put(S, [rings[a][j], rings[a][(j + 1) % n], rings[a + 1][(j + 1) % n],
                    rings[a + 1][j]], k, px)
    # the caps fan from a corner point where the front has stations in line
    root = 2 if arcs else 0
    fan(S, rings[-1], PAINTED, roof_px, root)
    fan(S, rings[0][::-1], TU.DARK, None, n - 1 - root)
    return S


def cab_foot(level):
    """The bumper and the steps: dark plastic under the shell, from the
    face to the wheel arch."""
    arcs = L.ARCS[level] or ()
    z0, z1 = L.LOW_Z
    f, w = L.FRONT, L.CAB_HW
    lo, hi = (plan_ring(z, f, w, arcs, tail=L.ARCH) for z in (z0, z1))
    n = len(lo)
    S = TU.Solid()
    for j in range(n):
        kind, _e = edge_kind(j, n // 2, arcs, False)
        q = [lo[j], lo[(j + 1) % n], hi[(j + 1) % n], hi[j]]
        if kind == "back":
            put(S, q, TU.DARK)
        else:
            put(S, q, PLAIN, front_px if kind in ("front", "arc") else side_px)
    fan(S, hi, TU.DARK)
    fan(S, lo[::-1], TU.DARK)
    return S


def cab_far():
    """The far tier's cab: its side outline across the width, the sides and
    the front under their pictures (the pane's place there is dark rubber),
    the screen a dark face."""
    prof = [(L.TIP, SUB_Z[1][0]), (L.TIP, L.SCREEN_Z[0]), (-4.85, L.SCREEN_Z[1]),
            (-4.30, L.ROOF_Z), (L.CAB_BACK - G, L.ROOF_Z), (L.CAB_BACK - G, SUB_Z[1][0])]
    rings = [[(x, y, z) for y, z in prof] for x in (-L.CAB_HW, L.CAB_HW)]
    flank = TU.K(uv=lambda co: side_px((co[0], co[1], co[2], None)), paint=True)
    face = TU.K(uv=lambda co: front_px((co[0], co[1], co[2], co[0])), paint=True)
    return TU.loft(rings, lambda a, i: (face, VISOR)[i] if i < 2 else TU.PAINT, flank, flank)


def soften(B, name, angle=40.0):
    """Builder *B* as an object shaded smooth across its corner segments and
    sharp over *angle* degrees, the normals weighted toward the large faces
    so the flat panels stay flat."""
    o = VB.to_object(name, B)
    bm = bmesh.new()
    bm.from_mesh(o.data)
    for f in bm.faces:
        f.smooth = True
    for e in bm.edges:
        e.smooth = not (len(e.link_faces) == 2 and e.calc_face_angle(0.0) > math.radians(angle))
    bm.to_mesh(o.data)
    bm.free()
    scn = bpy.context.scene
    scn.collection.objects.link(o)
    mod = o.modifiers.new("wn", 'WEIGHTED_NORMAL')
    mod.mode, mod.weight, mod.keep_sharp = 'FACE_AREA', 50, True
    me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    o.modifiers.clear()
    old, o.data = o.data, me
    bpy.data.meshes.remove(old)
    scn.collection.objects.unlink(o)
    return o


def cell_box(B, lo, hi, cells, base):
    """A box whose front face (y0) is a row of cells (xa, xb, K) across x,
    each the face's full height: a lamp pod with its lenses. The top and
    bottom carry the row's corners, so nothing is left as a T-junction."""
    (x0, y0, z0), (x1, y1, z1) = lo, hi
    xs = sorted({x0, x1} | {c[0] for c in cells} | {c[1] for c in cells})
    mid = xs[1:-1]
    S = TU.Solid()
    S.add([(x0, y1, z0), (x0, y1, z1), (x1, y1, z1), (x1, y1, z0)], base)
    S.add([(x0, y0, z0), (x0, y0, z1), (x0, y1, z1), (x0, y1, z0)], base)
    S.add([(x1, y0, z0), (x1, y1, z0), (x1, y1, z1), (x1, y0, z1)], base)
    TU.fan(S, [(x0, y1, z0), (x1, y1, z0), (x1, y0, z0)] + [(x, y0, z0) for x in mid[::-1]]
           + [(x0, y0, z0)], base)
    TU.fan(S, [(x1, y1, z1), (x0, y1, z1), (x0, y0, z1)] + [(x, y0, z1) for x in mid]
           + [(x1, y0, z1)], base)
    for xa, xb in zip(xs, xs[1:]):
        k = next((c[2] for c in cells if abs(min(c[0], c[1]) - xa) < 1e-9), base)
        S.add([(xa, y0, z0), (xb, y0, z0), (xb, y0, z1), (xa, y0, z1)], k)
    return S.emit(B)


def front_lamps(B, level):
    """The bumper's lamp pods (indicator, low and high beam in a row, the
    daytime strip over them), and on the roof the lamp bar's four high beams
    and the white outline markers."""
    y0, y1, z0, z1 = POD
    for sgn in (1, -1):
        cells = [side(sgn, a, b) + (TU.lens(4 if sgn > 0 else 5) if lamp == "ind"
                                    else TU.lens(lamp, "white"),) for a, b, lamp in POD_CELLS]
        xa, xb = side(sgn, *POD_X) if level <= 1 else (min(c[0] for c in cells),
                                                       max(c[1] for c in cells))
        cell_box(B, (xa, y0, z0), (xb, y1, z1), cells, TU.HOUSING)
        xa, xb = side(sgn, DRL[0], DRL[1])
        if level <= 1:
            cell_box(B, (xa, y0, DRL[2]), (xb, y1, DRL[3]), [(xa, xb, TU.lens(9, "white"))],
                     TU.HOUSING)
        else:
            lo = [(xa, y0, DRL[2]), (xb, y0, DRL[2]), ((xa + xb) / 2.0, y1, DRL[2])]
            TU.loft([lo, [(p[0], p[1], DRL[3]) for p in lo]],
                    lambda a, i: TU.lens(9, "white") if i == 0 else TU.HOUSING,
                    TU.HOUSING, TU.HOUSING).emit(B)
        if level <= 1:
            xa, xb = side(sgn, ROOF_MARK[0], ROOF_MARK[1])
            cell_box(B, (xa, ROOF_MARK[2], ROOF_MARK[4]), (xb, ROOF_MARK[3], ROOF_MARK[5]),
                     [(xa, xb, TU.lens(15, "white"))], TU.HOUSING)
            xo, xi = sgn * TU.HWID, sgn * (L.CAB_HW + G)
            TU.box((min(xo, xi), REPEATER[0] - 0.05, REPEATER[1] - 0.02),
                   (max(xo, xi), REPEATER[0] + 0.05, REPEATER[1] + 0.02),
                   {"all": TU.HOUSING, "x1" if sgn > 0 else "x0": TU.lens(4 if sgn > 0 else 5)}
                   ).emit(B)
    if level <= 1:
        hx, y0, y1, z0, z1 = SUNVISOR
        TU.box((-hx, y0, z0), (hx, y1, z1), VISOR).emit(B)
        cells = [side(sgn, a, b) + (TU.lens(8, "white"),) for sgn in (1, -1)
                 for a, b in BAR_CELLS]
        cell_box(B, (-BAR[0], BAR[1], BAR[3]), (BAR[0], BAR[2], BAR[4]), cells, TU.HOUSING)


def guard(B, sgn, level):
    """A front wheel's round guard under the shell, a closed arc."""
    n = (6, 4)[level]
    x0, x1 = side(sgn, *GUARD_X)
    ru, rv, rw, rh = VB.patch_uv(TU.REG["mudguard"])
    rings, us = [], []
    for i in range(n + 1):
        a = math.radians(TU.MUD_A[0] + (TU.MUD_A[1] - TU.MUD_A[0]) * i / n)
        c, s = math.cos(a), math.sin(a)
        r0, r1 = GUARD_R
        rings.append([(x0, FRONT_AXLE + r0 * c, TU.R_WHEEL + r0 * s),
                      (x1, FRONT_AXLE + r0 * c, TU.R_WHEEL + r0 * s),
                      (x1, FRONT_AXLE + r1 * c, TU.R_WHEEL + r1 * s),
                      (x0, FRONT_AXLE + r1 * c, TU.R_WHEEL + r1 * s)])
        us.append(ru + rw * i / n)
    S = TU.Solid()
    for i in range(n):
        a, b = rings[i], rings[i + 1]
        for j in range(4):
            m = (j + 1) % 4
            if j in (0, 2):
                va, vb = (rv, rv + rh) if j == 0 else (rv + rh, rv)
                S.add([a[j], a[m], b[m], b[j]], TU.RUBBER, smooth=True,
                      uvs=[(us[i], va), (us[i], vb), (us[i + 1], vb), (us[i + 1], va)])
            else:
                S.add([a[j], a[m], b[m], b[j]], TU.RUBBER)
    S.add(rings[0][::-1], TU.RUBBER)
    S.add(rings[-1], TU.RUBBER)
    return S.emit(B)


def front_wheel(level, outward):
    """A single front wheel revolved about its own centre, axis along X: 16
    sides with the rim's dish and the hub on LOD0, 8 on LOD1. Its tread is
    one tyre's width of the twin tread picture."""
    R, hw = TU.R_WHEEL, FRONT_W / 2.0
    sides = (16, 8)[level]
    prof = ([(-hw, R), (hw, R), (hw, 0.30), (hw - 0.05, 0.285), (hw - 0.05, 0.16),
             (hw + 0.01, 0.11)] if level == 0 else
            [(-hw, R), (hw, R), (hw, 0.29), (hw - 0.04, 0.12)])
    tx, ty, tw, th = VB.patch_uv(TU.REG["tread"])
    th *= 0.43
    dx, dy, dw, dh = TU.REG["wheel"]
    dcx, dcy = dx + dw / 2.0, dy + dh / 2.0
    ang = [-math.pi / 2 + 2 * math.pi * k / sides for k in range(sides)]

    def pt(i, k):
        x, r = prof[i]
        return (x * outward, r * math.cos(ang[k]), r * math.sin(ang[k]))

    disc = TU.K(uv=lambda co: (dcx + co[1] * TU.WPPM * outward, dcy + co[2] * TU.WPPM))
    S = TU.Solid()
    for i in range(len(prof) - 1):
        for k in range(sides):
            k1 = (k + 1) % sides
            cos = [pt(i, k), pt(i + 1, k), pt(i + 1, k1), pt(i, k1)]
            if i == 0:
                u0, u1 = tx + tw * k / sides, tx + tw * (k + 1) / sides
                S.add(cos, TU.DARK, uvs=[(u0, ty), (u0, ty + th), (u1, ty + th), (u1, ty)],
                      smooth=True)
            else:
                S.add(cos, disc, smooth=prof[i][1] != prof[i + 1][1]
                      and prof[i][0] != prof[i + 1][0])
    S.add([pt(0, k) for k in range(sides)], disc)
    S.add([pt(len(prof) - 1, k) for k in reversed(range(sides))], disc)
    return S.emit(TU.new())


def front_axle(B, pieces, level):
    """The steered axle: a wheel part a side and their guards on LOD0 and
    LOD1 (the beam stops short of a turned wheel), one prism across on
    LOD2."""
    ya = FRONT_AXLE
    if level <= 1:
        for sgn in (1, -1):
            pieces.append(VB.Piece("wheel", front_wheel(level, sgn), part=len(pieces) + 1,
                                   centre=(sgn * FRONT_X, ya, TU.R_WHEEL), steer=True))
            guard(B, sgn, level)
        TU.box((-AXLE_END, ya - 0.07, 0.43), (AXLE_END, ya + 0.07, 0.57), TU.DARK).emit(B)
        return
    R = TU.R_WHEEL
    ring = [(ya + R * math.cos(a), R + R * math.sin(a))
            for a in (-math.pi / 2 + math.pi * k / 3 for k in range(6))]
    dx, dy, dw, dh = TU.REG["wheel"]
    disc = TU.K(uv=lambda co: (dx + dw / 2.0 + (co[1] - ya) * TU.WPPM,
                               dy + dh / 2.0 + (co[2] - R) * TU.WPPM))
    xo = FRONT_X + FRONT_W / 2.0
    TU.loft([[(x,) + p for p in ring] for x in (-xo, xo)], TU.K("tread"), disc, disc).emit(B)


def cab_under(B, level):
    """Under the shell: the dark mass between the front wheels, and behind
    each wheel the block that closes the arch."""
    x, z0, z1 = UNDER
    TU.box((-x, L.ARCH + G, z0), (x, L.CAB_BACK - G, z1), TU.DARK).emit(B)
    if level <= 1:
        for sgn in (1, -1):
            xa, xb = side(sgn, *GUARD_X)
            k = TU.K(uv=lambda co: side_px((co[0], co[1], co[2], None)))
            TU.box((xa, ARCH_BACK, 0.50), (xb, L.CAB_BACK - G, z1),
                   {"all": TU.DARK, "x1" if sgn > 0 else "x0": k}).emit(B)


def mirror(sgn, level):
    """A mirror a side: a post on two arms from the door's frame with the
    main and the wide-angle head on LOD0, one arm and one block on LOD1."""
    B = TU.new()
    px, py = MIRROR
    xr = L.CAB_HW + G

    def bx(xa, xb, ya, yb, za, zb, k=TRIM):
        x0, x1 = side(sgn, xa, xb)
        TU.box((x0, ya, za), (x1, yb, zb), k).emit(B)
    glass = {"all": TRIM, "y1": VISOR}
    if level == 1:
        bx(xr, px + 0.02, py - 0.015, py + 0.015, 2.60, 2.63)
        bx(px - 0.09, px + 0.085, py + 0.017, py + 0.10, 2.18, 2.84, glass)
        return B
    for z in (2.86, 2.20):
        bx(xr, px + 0.015, py - 0.015, py + 0.015, z, z + 0.03)
    bx(px - 0.015, px + 0.015, py + 0.017, py + 0.045, 2.20, 2.89)
    bx(px - 0.09, px + 0.085, py + 0.047, py + 0.13, 2.38, 2.84, glass)
    bx(px - 0.09, px + 0.085, py + 0.047, py + 0.12, 2.20, 2.355, glass)
    return B


# ================================================================ chassis
def octagon(x0, x1, z0, z1, c, y):
    return [(x0 + c, y, z0), (x1 - c, y, z0), (x1, y, z0 + c), (x1, y, z1 - c),
            (x1 - c, y, z1), (x0 + c, y, z1), (x0, y, z1 - c), (x0, y, z0 + c)]


def chassis(B, level):
    """The dark chassis rails with the coupling's cross-member and jaw
    ahead of the tow point, the painted subframe, the tanks and the
    under-run rails."""
    cy0, cy1, cz0, cz1 = CHASSIS
    hx, y0, y1, z0, z1 = COUPLING
    if level == 2:
        TU.box((-TU.RAIL_X[1], cy0, cz0), (TU.RAIL_X[1], cy1, cz1), TU.DARK).emit(B)
        # the subframe's two rails as one slab, the frame picture over its height
        za, zb = SUB_Z[0][0], SUB_Z[1][1]
        pic = TU.K(uv=lambda co: TU.at("frame_side", co[1] - SUB_Y[0],
                                       (co[2] - za) * TU.RAIL_Z_H / (zb - za)), paint=True)
        TU.box((-TU.RAIL_X[1], SUB_Y[0], za), (TU.RAIL_X[1], CARRIER[2], zb),
               {"all": TU.PAINT, "x0": pic, "x1": pic}).emit(B)
    else:
        for sgn in (1, -1):
            xa, xb = side(sgn, *TU.RAIL_X)
            TU.box((xa, cy0, cz0), (xb, cy1, cz1), TU.DARK).emit(B)
            for za, zb in SUB_Z:
                TU.frame_rail(B, xa, xb, SUB_Y[0], SUB_Y[1], za, zb)
            if level == 0:
                xa, xb = side(sgn, HANGER[0], HANGER[1])
                TU.box((xa, HANGER[2], HANGER[4]), (xb, HANGER[3], cz0 - G), TU.DARK).emit(B)
        xi = TU.RAIL_X[0] - G
        za, zb = SUB_Z[1]
        for y in (CROSS if level == 0 else CROSS[::4]):
            TU.box((-xi, y - 0.05, za + 0.04), (xi, y + 0.05, zb - 0.04), TU.PAINT).emit(B)
        TU.box((-hx, y0, z0), (hx, y1, z1), TU.DARK).emit(B)
        TU.box((-JAW[0], JAW[1], JAW[3]), (JAW[0], JAW[2], JAW[4]), TU.RING).emit(B)
        TU.box((-CARRIER[0], CARRIER[1], CARRIER[3]), (CARRIER[0], CARRIER[2], CARRIER[4]),
               TU.PAINT).emit(B)
    # the tank on the left, the battery box and a smaller tank on the right
    x0, x1, y0, y1, z0, z1 = TANK
    if level == 0:
        TU.loft([octagon(x0, x1, z0, z1, 0.10, y) for y in (y0, y1)], TU.ALU).emit(B)
        x0, x1, y0, y1, z0, z1 = TANK_R
        TU.loft([octagon(-x1, -x0, z0, z1, 0.10, y) for y in (y0, y1)], TU.ALU).emit(B)
    else:
        TU.box((x0, y0, z0), (x1, y1, z1), TU.ALU).emit(B)
    x0, x1, y0, y1, z0, z1 = BOX_R
    TU.box((-x1, y0, z0), (-x0, y1 if level == 0 else TANK[3], z1), TU.DARK).emit(B)
    if level == 2:
        return
    xa_, xb_, y0, y1 = SIDE_RAIL
    for sgn in (1, -1):
        xa, xb = side(sgn, xa_, xb_)
        for za, zb in SIDE_RAIL_Z:
            TU.box((xa, y0, za), (xb, y1, zb), TU.ALU).emit(B)
        for y in SIDE_POSTS:
            pa, pb = side(sgn, 1.14, xa_ - G)
            TU.box((pa, y - 0.035, SIDE_RAIL_Z[0][0]), (pb, y + 0.035, 0.98), TU.DARK).emit(B)
            if level == 0:
                aa, ab = side(sgn, TU.RAIL_X[1] + G, xa_ - G)
                TU.box((aa, y - 0.035, 0.982), (ab, y + 0.035, cz1 - G), TU.DARK).emit(B)
        xa, xb = side(sgn, FLAP[0], FLAP[1])
        TU.box((xa, FLAP[2], FLAP[4]), (xb, FLAP[3], FLAP[5]), TU.FLAP).emit(B)


def rear(B, level):
    """The lamp housings on the frame's end, over the drawbar's sweep, and
    the plate between them."""
    y0, y1, z0, z1 = HOUSING
    for sgn in (1, -1):
        cells = TU.rear_cells(sgn)
        if level <= 1:
            xa, xb = side(sgn, *TU.REAR_HOUSING)
            TU.lens_box(B, xa, xb, y0, y1, z0, z1, LENS_Z, cells, TU.HOUSING)
        else:
            TU.lens_box(B, min(c[0] for c in cells), max(c[1] for c in cells), y0, y1,
                        LENS_Z[0], LENS_Z[1], LENS_Z, cells, TU.HOUSING)
    if level <= 1:
        hx, y0, y1, z0, z1 = PLATE
        TU.lens_box(B, -hx, hx, y0, y1, z0, z1, (z0, z1), [(-0.26, 0.26, TU.PLATE)], TU.ALU)


def headboard(B):
    hx, y0, y1, z0, z1 = HEADBOARD
    pic = TU.K(uv=lambda co: TU.at("headboard", co[0] - L.HEAD_X0, co[2] - L.HEAD_Z0, L.HPPM))
    TU.box((-hx, y0, z0), (hx, y1, z1), {"all": TU.GALV, "y0": pic, "y1": pic}).emit(B)


# ================================================================ the crane
def ribbon(points, half, a0, a1, k, plane="yz"):
    """A bar bent through *points* of a plane, *half* thick either side of
    them (one figure, or one a point), from a0 to a1 across the plane: a
    boom in "yz" (across x), a grapple's tine in "xz" (across y)."""
    pts = [np.asarray(p, float) for p in points]
    hs = list(half) if isinstance(half, (list, tuple)) else [half] * len(pts)
    rings = []
    for i, p in enumerate(pts):
        d0 = unit(p - pts[i - 1]) if i else unit(pts[1] - p)
        d1 = unit(pts[i + 1] - p) if i < len(pts) - 1 else d0
        d = unit(d0 + d1)
        nrm = np.array((-d[1], d[0])) * hs[i] / max(float(np.dot(d, d0)), 0.5)
        a, b = p - nrm, p + nrm
        if plane == "yz":
            rings.append([(a0, a[0], a[1]), (a0, b[0], b[1]), (a1, b[0], b[1]), (a1, a[0], a[1])])
        else:
            rings.append([(a[0], a0, a[1]), (b[0], a0, b[1]), (b[0], a1, b[1]), (a[0], a1, a[1])])
    return TU.loft(rings, k)


def prism(cx, cy, r, z0, z1, n, k):
    return TU.loft([[(cx + r * math.cos(2 * math.pi * i / n), cy + r * math.sin(2 * math.pi * i / n),
                      z) for i in range(n)] for z in (z0, z1)], k)


def tri_bar(p0, p1, half, hx, k):
    """A boom as a three-sided bar from p0 to p1 (y, z): its back the full
    depth, its front an edge."""
    p0, p1 = np.asarray(p0, float), np.asarray(p1, float)
    d = unit(p1 - p0)
    nrm = np.array((-d[1], d[0]))
    return TU.loft([[(-hx, q[0] + nrm[0] * h, q[1] + nrm[1] * h),
                     (hx, q[0] + nrm[0] * h, q[1] + nrm[1] * h),
                     (0.0, q[0] - nrm[0] * h, q[1] - nrm[1] * h)]
                    for q, h in ((p0, half[0]), (p1, half[1]))], k)


def crane(B, level):
    """The timber crane folded upright at the tail: a stabiliser beam with
    its legs raised, the slewing column, the main boom up to the knuckle,
    the outer boom down behind it and the closed grapple under its tip."""
    hx, y0, y1, z0, z1 = BEAM
    TU.box((-hx, y0, z0), (hx, y1, z1), CR).emit(B)
    if level <= 1:
        for sgn in (1, -1):
            xa, xb = side(sgn, LEG[0], LEG[1])
            TU.box((xa, LEG[2], LEG[4]), (xb, LEG[3], LEG[5]), CR).emit(B)
            if level == 0:
                xa, xb = side(sgn, PAD[0], PAD[1])
                TU.box((xa, PAD[2], PAD[4]), (xb, PAD[3], PAD[5]), TU.ALU).emit(B)
        prism(0.0, CRANE_Y, SLEW[0], SLEW[1], SLEW[2], (8, 6)[level], CR).emit(B)
        hx, y0, y1, z0, z1 = COLUMN
        TU.box((-hx, y0, z0), (hx, y1, z1), CR).emit(B)
        hx, y0, y1, z0, z1 = HEAD
        TU.box((-hx, y0, z0), (hx, y1, z1), CR).emit(B)
    else:
        hx, y0, y1, _z0, z1 = HEAD
        TU.box((-hx, y0, SLEW[1]), (hx, y1, z1), CR).emit(B)
    p0, p1, half, hx = MAIN
    q0, q1, qhalf, qx = OUTER
    if level <= 1:
        ribbon([p0, p1], half, -hx, hx, CR).emit(B)
        kx, y0, y1, z0, z1 = KNUCKLE
        TU.box((-kx, y0, z0), (kx, y1, z1), TU.DARK).emit(B)
        ribbon([q0, q1], qhalf, -qx, qx, CR).emit(B)
    else:
        # the two booms as three-sided bars that meet under the knuckle's top
        tri_bar(p0, FAR_APEX[0], half, hx, CR).emit(B)
        tri_bar(q1, FAR_APEX[1], qhalf[::-1], qx, CR).emit(B)
    hx, y0, y1, z0, z1 = YOKE
    if level == 2:
        # the grapple as one closed claw under the boom's tip
        TU.box((-TINE[1][0], TINE_Y[0], TINE[2][1]), (TINE[1][0], TINE_Y[1], LINK[4]),
               TU.RING).emit(B)
        return
    TU.box((-LINK[0], LINK[1], LINK[3]), (LINK[0], LINK[2], LINK[4]), TU.DARK).emit(B)
    TU.box((-hx, y0, z0), (hx, y1, z1), TU.RING).emit(B)
    for sgn in (1, -1):
        ribbon([(sgn * x, z) for x, z in TINE], (0.035, 0.035, 0.025), TINE_Y[0], TINE_Y[1],
               TU.RING, plane="xz").emit(B)
        foot, gland, eye, cx = CYL
        if level == 0:
            ribbon([foot, gland], 0.045, sgn * cx - 0.045, sgn * cx + 0.045, TU.DARK).emit(B)
            rod = tuple(np.asarray(gland) + 0.004 * unit(np.subtract(eye, gland)))
            ribbon([rod, eye], 0.022, sgn * cx - 0.022, sgn * cx + 0.022, TU.ALU).emit(B)
        else:
            ribbon([foot, eye], 0.04, sgn * cx - 0.04, sgn * cx + 0.04, TU.DARK).emit(B)
    if level == 0:
        # the operator's seat beside the column's head
        TU.box((0.28, 3.97, 2.50), (0.70, 4.33, 2.55), CR).emit(B)
        TU.box((0.32, 3.99, 2.552), (0.66, 4.25, 2.63), TU.RUBBER).emit(B)
        TU.box((0.32, 4.262, 2.552), (0.66, 4.33, 3.02), TU.RUBBER).emit(B)


def crane_far():
    """The far tier's crane: its outline from the side as a three-sided
    plate on the deck."""
    prof = [(BEAM[1], TU.BUNK_Z[1] + G), (TINE_Y[1], TU.BUNK_Z[1] + G), (4.50, CRANE_TOP)]
    return TU.loft([[(x, y, z) for y, z in prof] for x in (-0.25, 0.25)], CR)


# ================================================================ tiers
def build_lod(level):
    B, pieces, Lb = TU.new(), [], TU.new()
    out = []
    if level <= 2:
        C = TU.new()
        cab_shell(level).emit(C)
        cab_foot(level).emit(C)
        problems = TU.check_solids(C, "LOD%d cab" % level)
        front_lamps(B, level)
        cab_under(B, level)
        front_axle(B, pieces, level)
        chassis(B, level)
        rear(B, level)
        headboard(B)
        TU.bogie(B, pieces, level, AXLES, first_part=3)
        for y in BUNKS:
            if level <= 1:
                TU.bunk(B, y, level)
            else:
                TU.box((-TU.BUNK_X, y - TU.BUNK_T / 2, TU.BUNK_Z[0]),
                       (TU.BUNK_X, y + TU.BUNK_T / 2, TU.BUNK_Z[1]), TU.BUNK_K).emit(B)
                for sgn in (1, -1):
                    TU.spike(B, y, sgn)
        if level <= 1:
            for y, x, z, ln, depth in MARKERS:
                for sgn in (1, -1):
                    TU.marker(B, x, y, z, sgn, level, size=(ln, 0.05), depth=depth)
        crane(B, level)
        TU.Bundle(BUNDLE[0], BUNDLE[1]).build(Lb, level)
        out.append(VB.Piece("body", soften(C, "cab") if level <= 1 else C))
    else:
        # a dark chassis block with its wheels painted on, a deck painted on
        # its sides, the cab's outline, two pairs of pointed posts, the
        # crane's outline and the load as one box
        problems = []
        pic = TU.K(uv=lambda co: TU.at("far_truck", co[1] - L.FAR_Y0, co[2], TU.FPPM))
        back = TU.K(uv=lambda co: TU.at("far_rear", co[0] + TU.HWID, co[2], TU.FPPM))
        TU.box((-TU.HWID, L.FAR_Y0, 0.0), (TU.HWID, TAIL, SUB_Z[0][1]),
               {"all": TU.DARK, "x0": pic, "x1": pic, "y1": back}).emit(B)
        TU.box((-TU.BUNK_X, L.CAB_BACK + G, SUB_Z[1][0]), (TU.BUNK_X, TAIL, TU.BUNK_Z[1]),
               {"all": TU.PAINT, "z0": TU.BUNKDARK, "z1": TU.BUNKDARK}).emit(B)
        cab_far().emit(B)
        for y in BUNKS:
            for sgn in (1, -1):
                TU.spike(B, y, sgn)
        crane_far().emit(B)
        TU.far_load(Lb, BUNDLE[0], BUNDLE[1])
    problems += TU.check_solids(B, "LOD%d body" % level) + TU.check_solids(Lb, "LOD%d load" % level)
    for p in pieces:
        if p.steer:                       # TU's twin wheels are turned outward by to_object()
            problems += TU.check_solids(p.src, "LOD%d wheel %d" % (level, p.part))
    if level <= 1:
        for sgn in (1, -1):
            M = mirror(sgn, level)
            problems += TU.check_solids(M, "LOD%d mirror" % level)
            out.append(VB.Piece("mirror", M))
    if problems:
        raise ValueError("\n".join(problems))
    return out + [VB.Piece("body", B)] + pieces + [VB.Piece("load", Lb)]


# ================================================================ checks
def check_layout():
    problems = L.check_regions()
    length, _width, height = vi.CLASSES["timber_truck"]["box"]
    if abs(L.TIP + TAIL) > 1e-9 or TAIL - L.TIP > length - 0.03 or TAIL - L.TIP < length - 0.10:
        problems.append("the body is not centred on the origin and 9.90 to 9.97 m long")
    if max(CRANE_TOP, TU.STANCHION_TOP, float(TU.heap(0.0)) + 0.05, BAR[4]) > height - 0.01:
        problems.append("crane, stanchions, logs or cab over %.2f m" % height)
    if abs(BUNDLE[1] - BUNDLE[0] - 5.5) > 0.05 or BUNDLE[1] - BUNDLE[0] > TU.FAR_RUNS[0][1]:
        problems.append("the bundle is not about 5.5 m, or longer than the far picture's run")
    if BUNDLE[0] < HEADBOARD[2] + 0.05 or BUNDLE[1] > BEAM[1] - 0.5 or \
            BUNDLE[1] > CYL[0][0] - 0.5:
        problems.append("the logs do not clear the headboard or the crane")
    if sum(1 for b in BUNKS if BUNDLE[0] + 0.4 < b < BUNDLE[1] - 0.4) < 2:
        problems.append("the bundle lies on fewer than two bunks")
    if TU.BUNK_Z[0] < SUB_Z[1][1] + G - 1e-9 or BEAM[3] < SUB_Z[1][1] + G - 1e-9:
        problems.append("the bunks or the crane sink into the subframe")
    # the drawbar turns about the tow point in the band z 0.72 to 0.99: its
    # ring reaches 0.04 m ahead of the point, and nothing of the truck
    # behind that may stand in the band
    band = (0.72, 0.99)
    if JAW[2] > TOW[1] - 0.05 or COUPLING[2] > TOW[1] - 0.05 or CHASSIS[1] > TOW[1] - 0.05:
        problems.append("the jaw, the cross-member or a chassis rail reaches the eye's sweep")
    if min(HOUSING[2], CARRIER[3], PLATE[3], SUB_Z[0][0]) < band[1] + 0.01:
        problems.append("the tail stands in the drawbar's band, under z %.2f" % (band[1] + 0.01))
    if abs((JAW[3] + JAW[4]) / 2 - TOW[2]) > 1e-9 or TOW != tuple(
            vi.to_build(vi.COUPLING["timber_truck"]["tow"])):
        problems.append("the jaw is not at the class's tow point")
    if max(LEG[3], PAD[3]) > TOW[1] - 0.05 and min(LEG[4], PAD[4]) < band[1]:
        problems.append("a stabiliser leg stands in the drawbar's sweep")
    # the front wheel: a wheel turned 35 degrees reaches 0.50 m along the
    # body and 0.416 m inward, and 0.524 m from the axle under the guard
    a = math.radians(vi.STEER_DEG)
    hw = FRONT_W / 2.0
    along = TU.R_WHEEL * math.cos(a) + hw * math.sin(a)
    inward = TU.R_WHEEL * math.sin(a) + hw * math.cos(a)
    if FRONT_AXLE - along < L.ARCH + 0.03 or FRONT_AXLE + along > ARCH_BACK - 0.03:
        problems.append("the wheel arch is too short for a turned wheel")
    if FRONT_X - inward < UNDER[0] + 0.02 or \
            (FRONT_X - AXLE_END) * math.cos(a) - 0.07 * math.sin(a) - hw < 0.02:
        problems.append("the mass under the cab or the axle beam is too near a turned wheel")
    if GUARD_R[0] * math.cos(math.radians(16.25)) < 0.524 + 0.012 or \
            TU.R_WHEEL + GUARD_R[1] > L.RINGS[0][0] - 0.02:
        problems.append("the front guard is too near a turned wheel or the shell")
    if SUNVISOR[1] < L.TIP or SUNVISOR[2] > L.front_at_z(SUNVISOR[3]) - G or \
            SUNVISOR[3] < L.SCREEN_Z[1] + 0.005 or SUNVISOR[0] > L.RINGS[3][2] - L.CORNER:
        problems.append("the sun visor leaves the box or meets the shell")
    if FRONT_X + hw > TU.HWID or MIRROR[0] + 0.085 > TU.HWID + 0.25:
        problems.append("a front wheel or a mirror reaches past the box")
    if AXLES[1] + TU.MUD_REACH > min(FLAP[2], LEG[2]) - 0.02:
        problems.append("the rear guards reach the flap or the crane's leg")
    ys = [m[0] for m in MARKERS]
    if ys[0] - L.TIP > 3.0 or max(b - a_ for a_, b in zip(ys, ys[1:])) > 3.2:
        problems.append("side markers more than 3.2 m apart")
    return problems


def build_all():
    return V.build_all(check_layout, build_lod)


def facts():
    """The space between the stanchions from the first bunk to the second;
    the two cab doors between the shut lines the atlas draws, on the cab's
    side; the tow point under the tail."""
    return {"cargo": TU.cargo(BUNKS[0] - TU.BUNK_T / 2, BUNKS[-1] + TU.BUNK_T / 2),
            "doors": model_facts.side_doors("front", L.DOOR[0], L.DOOR[1], L.CAB_HW),
            "coupling": model_facts.coupling(tow=TOW)}


if __name__ == "__main__":
    V.main(build_all, facts)
