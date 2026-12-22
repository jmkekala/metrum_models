# SPDX-License-Identifier: GPL-3.0-or-later

"""The high-roof truck cab the timber truck and the peat truck share
(vehicles/timber_truck/puutavara_auto, vehicles/peat_truck/turve_auto), on
scripts/timber_unit.py's sheet (TU).

For a truck's texture generator: the cab's layout (its plan rings, RINGS and
half_ring(), beside the pictures drawn on them), its regions in the block the
sheet leaves free (REG, added to TU.REG at import, as its material ids are to
TU.BASE and TU.SURFACE), and the painters:

    import truck_cab as TC
    TC.paint_cab(P)                  # side, front, back, roof, panes, two patches
    TC.road_film(w)                  # the cab's share of the truck's weather
    TU.export(HERE, ASSET, extra=..., glass=(TC.M_GLASS,), albedo_post=TC.vehicle_glass)
    TC.lit_cabin(emission_png, glass_texels_png)

For its build.py, inside Blender, closed solids as TU's (each a TU.Solid, or
emitted into a vehicle_build.Builder):

    TC.cab_shell(level).emit(C); TC.cab_foot(level).emit(C)    # LOD0..LOD2
    TC.soften(C, "cab")              # the shell shaded smooth, LOD0 and LOD1
    TC.cab_far(foot_z)               # LOD3's cab, down to foot_z
    TC.front_lamps(B, level)         # pods, daytime strips, roof bar and markers,
                                     # side repeaters, the sun visor
    TC.cab_under(B, level)           # the dark mass and the arch blocks
    TC.front_axle(B, pieces, level)  # the steered wheels (parts 1, 2), guards, beam
    TC.mirror(sgn, level)            # a mirror's builder
    TC.check_cab()                   # the cab's layout problems

The vehicle's front is at y TIP (-4.975), the cab's back wall at CAB_BACK.
numpy only at import; the solids run inside Blender.
"""

import math
import os
import sys

import numpy as np

SCRIPTS = os.path.dirname(os.path.abspath(__file__))
if SCRIPTS not in sys.path:
    sys.path.insert(0, SCRIPTS)
import atlas  # noqa: E402
import timber_unit as TU  # noqa: E402
import vehicle_ids as vi  # noqa: E402

VB = TU.VB
G = TU.G


# ================================================================ the cab
TIP = -4.975                           # the vehicle's front: the lamp pods' lenses
FRONT = -4.955                         # the cab's and the bumper's face
CAB_BACK = -2.675
CAB_HW = 1.25
CORNER = 0.20                          # the front corners' radius in plan
LOW_Z = (0.40, 1.118)                  # the bumper and step block under the shell
ARCH = -4.14                           # its back wall, the front of the wheel arch
YB = -3.78                             # the side window's rear edge
# The shell's plan rings: z, the front's y, the half width, and the band
# above the ring.
RINGS = ((1.12, -4.955, 1.25, "grille"), (1.72, -4.955, 1.25, "cowl"),
         (2.10, -4.945, 1.25, "screen"), (3.02, -4.83, 1.24, "visor"),
         (3.22, -4.80, 1.235, "roof"), (3.48, -4.70, 1.225, "roof"),
         (3.70, -4.56, 1.20, "roof"), (3.80, -4.38, 1.17, "roof"),
         (3.86, -4.16, 1.12, None))
TIER_RINGS = ((0, 1, 2, 3, 4, 5, 6, 7, 8), (0, 1, 2, 3, 4, 6, 8), (0, 1, 2, 3, 4, 8))
ARCS = ((22.5, 45.0, 67.5), (45.0,), None)     # a corner's points between its ends, degrees;
                                       # None: one face from the flat front to the side pane
GLASS_ARCS = (2, 1, 0)                 # the corner segments the screen wraps onto
GRILLE_HW = 0.80                       # the grille's half width, a station of the flat front
SCREEN_Z = (RINGS[2][0], RINGS[3][0])
ROOF_Z = RINGS[-1][0]
DOOR = (-4.62, -3.72, 1.16, 3.12)      # the shut lines: y from, to, z from, to
S_FLAT = CAB_HW - CORNER               # the flat front's half width
S_GLASS = S_FLAT + CORNER * math.radians(45.0)   # the screen's edge, unrolled
S_MAX = S_FLAT + CORNER * math.pi / 2.0

CPPM = 88.0                            # the cab's side and front pictures
BPPM = 64.0                            # its back, roof and glass
S0 = 1.38                              # the front picture's centre line, metres in
WS_S0 = 1.21


def y_a(f):
    """The side window's front edge on a ring whose front is at *f*."""
    return min(f + CORNER + 0.05, YB - 0.05)


WIN_Y0 = y_a(RINGS[2][1]) - 0.005


def half_ring(f, w, arcs, shoulder=False):
    """A plan ring's x >= 0 half from the flat front's end (with *shoulder*,
    from the grille's edge) to the back corner: (x, y, s), s the unrolled
    distance from the centre line round the front corner (None behind
    it)."""
    r = CORNER
    out = [(GRILLE_HW, f, GRILLE_HW)] if shoulder else []
    out.append((w - r, f, w - r))
    if arcs is None:
        ya = y_a(f)
        return out + [(w, ya, w - r + math.hypot(r, ya - f)), (w, YB, None),
                      (w, CAB_BACK, None)]
    for a in arcs:
        t = math.radians(a)
        out.append((w - r + r * math.sin(t), f + r - r * math.cos(t), w - r + r * t))
    out.append((w, f + r, w - r + r * math.pi / 2.0))
    return out + [(w, y_a(f), None), (w, YB, None), (w, CAB_BACK, None)]


def front_at_z(z):
    """The shell's front y at height z, between its rings."""
    for (z0, f0, _w0, _b0), (z1, f1, _w1, _b1) in zip(RINGS, RINGS[1:]):
        if z <= z1:
            return f0 + (f1 - f0) * (z - z0) / (z1 - z0)
    return RINGS[-1][1]


# ================================================================ regions
REG = {
    "cab_side": (4, 644, 208, 310), "cab_front": (218, 644, 248, 310),
    "cab_back": (472, 644, 166, 180), "cab_roof": (472, 830, 166, 152),
    "glass_ws": (644, 644, 160, 64), "glass_side": (810, 644, 66, 64),
    "trim": (642, 770, 28, 28), "visor": (770, 770, 28, 28),
}
TU.REG.update(REG)

M_GLASS, M_TRIM, M_GRILLE, M_VISOR = range(100, 104)
BASE = {M_GLASS: (54, 58, 62), M_TRIM: (46, 47, 49), M_GRILLE: (30, 31, 33),
        M_VISOR: (27, 29, 32)}
SURFACE = {M_GLASS: (0.08, 0.0), M_TRIM: (0.62, 0.0), M_GRILLE: (0.55, 0.0),
           M_VISOR: (0.22, 0.0)}
assert not set(BASE) & set(TU.BASE)
# Into TU's own tables, as the regions are: TU.export()'s base= and surface=
# merge with dict(BASE, **base), which refuses integer keys.
TU.BASE.update(BASE)
TU.SURFACE.update(SURFACE)
GLASS_FALL = (0.80, 1.10)              # a pane's foot .. head
GLASS_PANES = ("glass_ws", "glass_side")
CABIN_LEVEL = 0.25


def check_regions():
    """TU's region problems and the cab's regions' place in the free block."""
    problems = TU.check_regions()
    fx, fy, fw, fh = TU.FREE
    for name, (x, y, w, h) in REG.items():
        if x < fx or y < fy or x + w > fx + fw or y + h > fy + fh:
            problems.append("region %s leaves the sheet's free block" % name)
    return problems



# ================================================================ painting
def edges(u, v, u0, u1, v0, v1, w=0.012):
    """The outline of a rectangle, *w* wide."""
    out = (u > u0 - w / 2) & (u < u1 + w / 2) & (v > v0 - w / 2) & (v < v1 + w / 2)
    return out & ~((u > u0 + w / 2) & (u < u1 - w / 2) & (v > v0 + w / 2) & (v < v1 - w / 2))


def seam(P, reg, fn, ppm, depth=0.002, shade=0.60):
    P.where(reg, fn, shade=shade, add_h=-depth, ao=0.7, ppm=ppm)


def paint_side(P):
    """The cab from the side: u from the vehicle's front, v from the bumper's
    foot. The pane itself has its own region; its place here is rubber."""
    reg, z0 = "cab_side", LOW_Z[0]
    P.fill(reg, TU.M_PAINT)

    def w(fn, **kw):
        P.where(reg, lambda u, v: fn(u + TIP, v + z0), ppm=CPPM, **kw)
    w(lambda y, z: z < RINGS[0][0], mid=M_TRIM)
    for zs in (0.52, 0.80):            # two steps into the block ahead of the wheel
        w(lambda y, z, zs=zs: (y > -4.64) & (y < ARCH - 0.04) & (z > zs) & (z < zs + 0.14),
          mid=TU.M_HOLE, add_h=-0.03, ao=0.5)
        w(lambda y, z, zs=zs: (y > -4.64) & (y < ARCH - 0.04) & (np.abs(z - zs) < 0.014),
          mid=TU.M_ALU, add_h=0.004)
    # the arch's flare along the shell's foot, the fairing down the rear edge
    w(lambda y, z: (z >= RINGS[0][0]) & (z < 1.165) & (y > ARCH - 0.02) & (y < -2.99),
      mid=M_TRIM, add_h=0.004)
    w(lambda y, z: (y > CAB_BACK - 0.045) & (z > 1.20), mid=M_TRIM)
    y0, y1, dz0, dz1 = DOOR
    seam(P, reg, lambda u, v: edges(u + TIP, v + z0, y0, y1, dz0, dz1), CPPM)
    za, zb = SCREEN_Z
    fa, fb = RINGS[2][1], RINGS[3][1]
    w(lambda y, z: (z > za - 0.035) & (z < zb + 0.035) & (y < YB + 0.035)
      & (y > fa + (fb - fa) * (z - za) / (zb - za) + CORNER + 0.05 - 0.035),
      mid=TU.M_SEAL, add_h=0.002)
    w(lambda y, z: (y > -3.90) & (y < -3.77) & (z > 1.80) & (z < 1.85), mid=M_TRIM,
      add_h=0.012)
    seam(P, reg, lambda u, v: edges(u + TIP, v + z0, -3.56, -2.86, 1.26, 1.78), CPPM)
    seam(P, reg, lambda u, v: np.abs(v + z0 - RINGS[4][0]) < 0.006, CPPM)


def paint_front(P):
    """The cab from the front, unrolled round both corners: u across (the
    centre line at S0), v from the bumper's foot."""
    reg, z0 = "cab_front", LOW_Z[0]
    P.fill(reg, TU.M_PAINT)

    def w(fn, **kw):
        P.where(reg, lambda u, v: fn(u - S0, v + z0), ppm=CPPM, **kw)
    # the bumper: dark plastic, a lip, the plate, intake slots, corner steps
    w(lambda s, z: z < RINGS[0][0], mid=M_TRIM)
    w(lambda s, z: (z > 1.00) & (z < RINGS[0][0]), shade=1.25, add_h=0.004)
    w(lambda s, z: (np.abs(s) < 0.275) & (z > 0.455) & (z < 0.605), mid=TU.M_PLATE_EDGE)
    w(lambda s, z: (np.abs(s) < 0.26) & (z > 0.47) & (z < 0.59), mid=TU.M_PLATE, add_h=0.001)
    for zc in (0.68, 0.76, 0.84):
        w(lambda s, z, zc=zc: (np.abs(s) < 0.46) & (np.abs(z - zc) < 0.018), mid=TU.M_HOLE,
          add_h=-0.02, ao=0.5)
    w(lambda s, z: (np.abs(s) > 1.03) & (np.abs(s) < 1.30) & (z > 0.84) & (z < 0.97),
      mid=TU.M_HOLE, add_h=-0.03, ao=0.5)
    # the grille: plain horizontal bars in a frame
    ga, gb = RINGS[0][0], RINGS[1][0]
    w(lambda s, z: (np.abs(s) < GRILLE_HW) & (z >= ga) & (z < gb), mid=M_GRILLE, add_h=-0.01)
    w(lambda s, z: (np.abs(s) < GRILLE_HW - 0.05) & (z > ga + 0.05) & (z < gb - 0.05)
      & (np.mod(z - ga - 0.05, 0.10) < 0.045), shade=1.9, add_h=0.012)
    w(lambda s, z: (np.abs(s) < GRILLE_HW) & (z >= ga) & (z < gb)
      & ((np.abs(s) > GRILLE_HW - 0.05) | (z < ga + 0.05) | (z > gb - 0.05)), mid=M_TRIM)
    # the corner panels beside it: a seam and three air slots
    seam(P, reg, lambda u, v: (np.abs(np.abs(u - S0) - S_FLAT - 0.02) < 0.006)
         & (v + z0 > ga) & (v + z0 < gb), CPPM)
    w(lambda s, z: (np.abs(s) > 1.12) & (np.abs(s) < 1.30) & (z > 1.25) & (z < 1.62)
      & (np.mod(z - 1.25, 0.14) < 0.03), mid=TU.M_HOLE, add_h=-0.01, ao=0.6)
    # the front panel under the screen: its seams, the screen's rubber, the wipers
    seam(P, reg, lambda u, v: np.abs(v + z0 - gb) < 0.006, CPPM)
    seam(P, reg, lambda u, v: edges(u - S0, v + z0, -0.92, 0.92, gb + 0.05, SCREEN_Z[0] - 0.10),
         CPPM, depth=0.001, shade=0.78)
    za, zb = SCREEN_Z
    w(lambda s, z: (np.abs(s) < S_GLASS + 0.03) & (z > za - 0.03) & (z < zb), mid=TU.M_SEAL)
    w(lambda s, z: (np.abs(z - (za - 0.06)) < 0.011)
      & (((s > -0.95) & (s < -0.12)) | ((s > 0.02) & (s < 0.85))), mid=TU.M_SEAL, add_h=0.01)
    # under the pane's own faces, and on the far tier's corner faces: dark
    w(lambda s, z: (np.abs(s) < S_GLASS) & (z > za) & (z < zb), mid=M_VISOR)
    # the sun visor over the screen
    w(lambda s, z: (np.abs(s) < S_GLASS) & (z >= zb) & (z < RINGS[4][0]), mid=M_VISOR,
      add_h=0.004)
    seam(P, reg, lambda u, v: (np.abs(v + z0 - RINGS[4][0]) < 0.006), CPPM)


def paint_cab(P):
    """The cab's pictures, its panes and its two flat patches."""
    paint_side(P)
    paint_front(P)
    # the back wall: two pressed ribs and the roof cap's joint
    P.fill("cab_back", TU.M_PAINT)
    seam(P, "cab_back", lambda u, v: np.abs(np.abs(u - CAB_HW) - 0.62) < 0.006, BPPM)
    seam(P, "cab_back", lambda u, v: np.abs(v + RINGS[0][0] - RINGS[4][0]) < 0.006, BPPM)
    # the roof: a hatch and two ribs
    P.fill("cab_roof", TU.M_PAINT)
    seam(P, "cab_roof", lambda u, v: edges(u - CAB_HW, v + TIP, -0.36, 0.36, -3.95, -3.25),
         BPPM)
    P.where("cab_roof", lambda u, v: (np.abs(np.abs(u - CAB_HW) - 0.80) < 0.02)
            & (v + TIP > -3.9), add_h=0.006, ppm=BPPM)
    for reg in GLASS_PANES:
        P.fill(reg, M_GLASS)
    for name, mid in (("trim", M_TRIM), ("visor", M_VISOR)):
        P.fill(name, mid)


def road_film(w):
    """The cab's road film on weather *w*: on the dark plastic, and thinly
    up the painted sides."""
    for reg, amt, ids in (("cab_side", 0.22, (M_TRIM,)), ("cab_front", 0.20, (M_TRIM, M_GRILLE)),
                          ("trim", 0.18, None)):
        x, y, wd, h = REG[reg]
        args = (ids,) if ids else ()
        w.add("D", x, x + wd, y, y + h, lambda Y_, X_, nz, amt=amt: amt * (
            0.5 + 0.5 * nz("blotch")), *args)
    for reg in ("cab_side", "cab_front", "cab_back"):
        x, y, wd, h = REG[reg]
        w.add("D", x, x + wd, y, y + h, lambda Y_, X_, nz, y=y: (
            0.02 + 0.05 * np.exp(-(Y_ - y) / 70.0)) * (0.5 + 0.5 * nz("blotch")),
            (TU.M_PAINT,))
    return w



def vehicle_glass(mask, rgb):
    """Every glass texel of *rgb* (V up) as the dark cab behind the pane: a
    little darker at its foot, lighter at its head."""
    out = np.asarray(rgb, np.float32).copy()
    base = np.asarray(BASE[M_GLASS], np.float32)
    out[mask] = base
    grain = 1.0 + 0.015 * np.random.RandomState(7).standard_normal(mask.shape).astype(np.float32)
    for reg in GLASS_PANES:
        x, y, w, h = REG[reg]
        t = np.clip((np.arange(y, y + h) - y - TU.PAD) / max(h - 2 * TU.PAD, 1), 0, 1) ** 0.8
        f = GLASS_FALL[0] + (GLASS_FALL[1] - GLASS_FALL[0]) * t
        sub = mask[y:y + h, x:x + w]
        blk = out[y:y + h, x:x + w]
        blk[sub] = (base[None, None, :] * f[:, None, None] * np.ones((1, w, 1), np.float32))[sub]
    out[mask] *= grain[mask][:, None]
    return out


def lit_cabin(path, mask_path):
    """The dim, neutral lit cabin on the glass texels of the emission TU
    wrote (rows as the PNG's, turned V up for glazing and back)."""
    import glazing
    import vehicle_ids as vi
    from PIL import Image
    em = np.flipud(np.asarray(Image.open(path).convert("RGB"), np.float32))
    mask = np.flipud(vi.load_glass_texels(mask_path))
    cabin = glazing.night_rooms(mask, np.where(mask[..., None], 255.0, 0.0)) * CABIN_LEVEL
    return atlas.save(np.where(mask[..., None], cabin, em), path)


# ================================================================ solids

FRONT_AXLE = -3.575
FRONT_X, FRONT_W = 1.04, 0.315            # the front wheels: centre |x|, width
AXLE_END = 0.70                           # the front axle beam's end, short of a turned wheel
GUARD_R = (0.565, 0.585)                  # the front wheels' round guards
GUARD_X = (0.66, CAB_HW)
ARCH_BACK = FRONT_AXLE + 0.565            # the block behind the front wheel
UNDER = (0.60, 0.60, LOW_Z[1])          # the dark mass under the cab: |x|, z
# front lamps on the bumper's face: |x| from the outside in, and the lamp
POD = (TIP, FRONT - G, 0.60, 0.76)
POD_X = (0.55, 0.99)
POD_CELLS = ((0.97, 0.87, "ind"), (0.87, 0.72, 7), (0.72, 0.58, 8))
DRL = (0.59, 0.97, 0.775, 0.805)
BAR = (0.62, -4.13, -4.09, ROOF_Z + G, ROOF_Z + 0.10)   # the roof's lamp bar
BAR_CELLS = ((0.56, 0.38), (0.32, 0.14))
ROOF_MARK = (0.90, 1.00, -4.13, -4.09, ROOF_Z + G, ROOF_Z + 0.045)
SUNVISOR = (1.03, TIP + 0.005, -4.832, 3.03, 3.10)   # the visor over the screen: |x|, y, z
REPEATER = (-4.56, 1.36)                  # the side repeater: y, z
MIRROR = (1.415, -4.60)                   # the mirror post: |x|, y

TRIM = TU.K("trim")
VISOR = TU.K("visor")
PLAIN, PAINTED = TU.K(), TU.K(paint=True)
GLASS_WS, GLASS_SIDE = TU.K(surface=32), TU.K(surface=33)


def side(sgn, a, b):
    return tuple(sorted((sgn * a, sgn * b)))



# ================================================================ charts
def front_px(p):
    return TU.at("cab_front", p[3] + S0, p[2] - LOW_Z[0], CPPM)


def side_px(p):
    return TU.at("cab_side", p[1] - TIP, p[2] - LOW_Z[0], CPPM)


def back_px(p):
    return TU.at("cab_back", p[0] + CAB_HW, p[2] - RINGS[0][0], BPPM)


def roof_px(p):
    return TU.at("cab_roof", p[0] + CAB_HW, p[1] - TIP, BPPM)


def ws_px(p):
    return TU.at("glass_ws", p[3] + WS_S0, p[2] - SCREEN_Z[0], BPPM)


def win_px(p):
    return TU.at("glass_side", p[1] - WIN_Y0, p[2] - SCREEN_Z[0], BPPM)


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
    half = half_ring(f, w, arcs, shoulder=bool(arcs) and tail is None)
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
        wrap = kind != "arc" or e < GLASS_ARCS[level]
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
    defs = [RINGS[i] for i in TIER_RINGS[level]]
    arcs = ARCS[level]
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
    arcs = ARCS[level] or ()
    z0, z1 = LOW_Z
    f, w = FRONT, CAB_HW
    lo, hi = (plan_ring(z, f, w, arcs, tail=ARCH) for z in (z0, z1))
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


def cab_far(foot):
    """The far tier's cab down to height *foot*: its side outline across the
    width, the sides and the front under their pictures (the pane's place
    there is dark rubber), the screen a dark face."""
    prof = [(TIP, foot), (TIP, SCREEN_Z[0]), (-4.85, SCREEN_Z[1]),
            (-4.30, ROOF_Z), (CAB_BACK - G, ROOF_Z), (CAB_BACK - G, foot)]
    rings = [[(x, y, z) for y, z in prof] for x in (-CAB_HW, CAB_HW)]
    flank = TU.K(uv=lambda co: side_px((co[0], co[1], co[2], None)), paint=True)
    face = TU.K(uv=lambda co: front_px((co[0], co[1], co[2], co[0])), paint=True)
    return TU.loft(rings, lambda a, i: (face, VISOR)[i] if i < 2 else TU.PAINT, flank, flank)


def soften(B, name, angle=40.0):
    """Builder *B* as an object shaded smooth across its corner segments and
    sharp over *angle* degrees, the normals weighted toward the large faces
    so the flat panels stay flat."""
    import bmesh
    import bpy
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
            xo, xi = sgn * TU.HWID, sgn * (CAB_HW + G)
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
    TU.box((-x, ARCH + G, z0), (x, CAB_BACK - G, z1), TU.DARK).emit(B)
    if level <= 1:
        for sgn in (1, -1):
            xa, xb = side(sgn, *GUARD_X)
            k = TU.K(uv=lambda co: side_px((co[0], co[1], co[2], None)))
            TU.box((xa, ARCH_BACK, 0.50), (xb, CAB_BACK - G, z1),
                   {"all": TU.DARK, "x1" if sgn > 0 else "x0": k}).emit(B)


def mirror(sgn, level):
    """A mirror a side: a post on two arms from the door's frame with the
    main and the wide-angle head on LOD0, one arm and one block on LOD1."""
    B = TU.new()
    px, py = MIRROR
    xr = CAB_HW + G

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



# ================================================================ checks
def check_cab():
    """The cab's layout problems: the arch round a turned wheel, the visor,
    the reach of wheels and mirrors."""
    problems = []

    # the front wheel: a wheel turned 35 degrees reaches 0.50 m along the
    # body and 0.416 m inward, and 0.524 m from the axle under the guard
    a = math.radians(vi.STEER_DEG)
    hw = FRONT_W / 2.0
    along = TU.R_WHEEL * math.cos(a) + hw * math.sin(a)
    inward = TU.R_WHEEL * math.sin(a) + hw * math.cos(a)
    if FRONT_AXLE - along < ARCH + 0.03 or FRONT_AXLE + along > ARCH_BACK - 0.03:
        problems.append("the wheel arch is too short for a turned wheel")
    if FRONT_X - inward < UNDER[0] + 0.02 or \
            (FRONT_X - AXLE_END) * math.cos(a) - 0.07 * math.sin(a) - hw < 0.02:
        problems.append("the mass under the cab or the axle beam is too near a turned wheel")
    if GUARD_R[0] * math.cos(math.radians(16.25)) < 0.524 + 0.012 or \
            TU.R_WHEEL + GUARD_R[1] > RINGS[0][0] - 0.02:
        problems.append("the front guard is too near a turned wheel or the shell")
    if SUNVISOR[1] < TIP or SUNVISOR[2] > front_at_z(SUNVISOR[3]) - G or \
            SUNVISOR[3] < SCREEN_Z[1] + 0.005 or SUNVISOR[0] > RINGS[3][2] - CORNER:
        problems.append("the sun visor leaves the box or meets the shell")
    if FRONT_X + hw > TU.HWID or MIRROR[0] + 0.085 > TU.HWID + 0.25:
        problems.append("a front wheel or a mirror reaches past the box")
    return problems
