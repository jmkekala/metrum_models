# SPDX-License-Identifier: GPL-3.0-or-later

"""puutavara_auto's texture generator and the cab's layout.

    python3 cab_atlas.py export

The timber combination's sheet (scripts/timber_unit.py, TU) with the truck's
own regions in the block it leaves free (TU.FREE): the cab's side, front,
back and roof pictures, its two glass panes, the headboard, three flat
patches and the far tier's chassis picture. The regions are added to TU.REG,
so TU's painters, K kinds and check_regions() see one sheet. The cab's plan
rings (RINGS, half_ring()) are here beside the pictures drawn on them;
build.py reads both.

Writes export/puutavara_auto_{albedo_plain,orm,normal,emission}.png and
glass_texels.png beside notes.md. numpy only at import.
"""

import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(HERE))),
                                "scripts"))
import atlas  # noqa: E402
import timber_unit as TU  # noqa: E402

ASSET = "puutavara_auto"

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
HPPM = 48.0                            # the headboard
S0 = 1.38                              # the front picture's centre line, metres in
WS_S0 = 1.21
FAR_Y0 = TIP                           # the far chassis picture's front end
HEAD_X0, HEAD_Z0 = -1.21, 1.52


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
    "headboard": (882, 644, 122, 106),
    "far_truck": (4, 960, 282, 42),
    "trim": (642, 770, 28, 28), "crane": (706, 770, 28, 28), "visor": (770, 770, 28, 28),
}
TU.REG.update(REG)

M_GLASS, M_TRIM, M_GRILLE, M_VISOR, M_CRANE = range(100, 105)
BASE = {M_GLASS: (54, 58, 62), M_TRIM: (46, 47, 49), M_GRILLE: (30, 31, 33),
        M_VISOR: (27, 29, 32), M_CRANE: (78, 83, 90)}
SURFACE = {M_GLASS: (0.08, 0.0), M_TRIM: (0.62, 0.0), M_GRILLE: (0.55, 0.0),
           M_VISOR: (0.22, 0.0), M_CRANE: (0.46, 0.35)}
assert not set(BASE) & set(TU.BASE)
# Into TU's own tables, as the regions are: TU.export()'s base= and surface=
# merge with dict(BASE, **base), which refuses integer keys.
TU.BASE.update(BASE)
TU.SURFACE.update(SURFACE)
GLASS_FALL = (0.80, 1.10)              # a pane's foot .. head
GLASS_PANES = ("glass_ws", "glass_side")
CABIN_LEVEL = 0.25


def check_regions():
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
    # the headboard: a galvanised frame, slats across it
    P.fill("headboard", TU.M_GALV)
    P.where("headboard", lambda u, v: (u > 0.10) & (u < 2.32) & (v > 0.10) & (v < 2.00)
            & (np.abs(u - 1.21) > 0.05) & (np.mod(v - 0.10, 0.19) > 0.075),
            mid=TU.M_HOLE, add_h=-0.03, ao=0.5, ppm=HPPM)
    for name, mid in (("trim", M_TRIM), ("crane", M_CRANE), ("visor", M_VISOR)):
        P.fill(name, mid)
    paint_far(P)


def paint_far(P, axles=(-3.575, 1.70, 3.04)):
    """The far tier's chassis from the side: the cab's dark foot, the
    tank, a front wheel and the two rear ones under their guards."""
    reg = "far_truck"
    P.fill(reg, TU.M_DARK, shade=0.55)

    def w(fn, **kw):
        P.where(reg, lambda u, v: fn(u + FAR_Y0, v), ppm=TU.FPPM, **kw)
    w(lambda y, z: (y < CAB_BACK) & (z > LOW_Z[0]), mid=M_TRIM)
    w(lambda y, z: (y > -2.25) & (y < -0.95) & (z > 0.46) & (z < 1.04), mid=TU.M_ALU)
    for k, ya in enumerate(axles):
        d = lambda y, z, ya=ya: np.hypot(y - ya, z - TU.R_WHEEL)   # noqa: E731
        if k:
            w(lambda y, z, d=d: d(y, z) < TU.MUD_R[1], mid=TU.M_RUBBER)
        w(lambda y, z, d=d: d(y, z) < TU.R_WHEEL, mid=TU.M_TYRE)
        w(lambda y, z, d=d: d(y, z) < 0.29, mid=TU.M_RIM)
        w(lambda y, z, d=d: d(y, z) < 0.11, mid=TU.M_HUB)


def weather(c, lens=()):
    """TU's weather, the glass kept clean, and the cab's road film: on the
    dark plastic and the chassis picture, and thinly up the painted sides."""
    w = _tu_weather(c, tuple(lens) + (M_GLASS,))
    for reg, amt, ids in (("cab_side", 0.22, (M_TRIM,)), ("cab_front", 0.20, (M_TRIM, M_GRILLE)),
                          ("trim", 0.18, None), ("far_truck", 0.15, None),
                          ("crane", 0.10, None), ("headboard", 0.08, None)):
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


_tu_weather = TU.weather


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


def export(ss=atlas.SS):
    problems = check_regions()
    if problems:
        raise SystemExit("\n".join(problems))
    TU.weather = weather
    try:
        out = TU.export(HERE, ASSET, extra=paint_cab, glass=(M_GLASS,),
                        albedo_post=vehicle_glass, ss=ss)
    finally:
        TU.weather = _tu_weather
    lit_cabin(os.path.join(HERE, "export", ASSET + "_emission.png"), out[-1])
    return out


if __name__ == "__main__":
    if sys.argv[1:2] == ["export"]:
        for p in export(int(os.environ.get("TIMBER_SS", atlas.SS))):
            print(p)
    else:
        print(__doc__)
