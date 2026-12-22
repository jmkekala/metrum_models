# SPDX-License-Identifier: GPL-3.0-or-later

"""suotraktori's texture generator and the sizes its pictures are drawn to.

    python3 tractor_atlas.py export

One 1024 sheet (peat_machine.Sheet, PM): the two twin wheels from outside
and their treads, the hood's side, top and nose, the cab roof, the rear
mudguard's strip, four glass panes, the far tier's cab picture and flat
patches. build.py reads the same sizes (L.*), so picture and mesh cannot
drift apart.

Writes export/suotraktori_{albedo_plain,orm,normal,emission}.png and
glass_texels.png beside notes.md. numpy only at import.
"""

import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import peat_machine as PM  # noqa: E402
from peat_machine import atlas  # noqa: E402

ASSET = "suotraktori"

# ================================================================ sizes
TIP, TAIL = -2.90, 2.90                # the ballast's face, the lower links' ends
NOSE = -2.47                           # the hood's nose
AXLE_F, AXLE_R = -1.50, 1.50
RF, HWF, XF, RIM_F = 0.745, 0.52, 1.28, 0.40     # front twins: radius, half width, centre |x|
RR, HWR, XR, RIM_R = 0.98, 0.68, 1.12, 0.54      # rear twins
GAP = 0.04                             # between the two tyres of a pair
HOOD_Z0 = 1.102
HOOD_END = 0.046                       # the hood's rear end, at the cab
# hood stations: y, half width, top z
HOOD = ((NOSE, 0.34, 1.66), (NOSE + 0.20, 0.42, 1.77), (-1.20, 0.44, 1.87), (HOOD_END, 0.44, 1.95))
SHOULDER = 0.10
HOOD_HW = 0.46                         # the pictures' half width
CAB_Y = (0.05, 1.92)
CAB_HW = 0.78
CAB_Z = (1.25, 2.10, 2.88)             # floor, waist, the roof's foot
CAB_TOP = (0.71, 0.30, 1.86)           # at the roof's foot: half width, y from, to
DOOR_Y1 = 0.46                         # the door zone's rear, ahead of the mudguard
ROOF_HW, ROOF_Y = 0.80, (0.10, 2.00)
ROOF_Z = (2.882, 2.94, 3.07, 3.13)
FENDER_A = (22.0, 160.0)               # the rear mudguard's arc, degrees from the rear
FENDER_X = (0.46, 1.14)
FENDER_R = 1.015                       # nothing of it nearer the axle than this
FENDER_T = 0.05                        # its thickness, the edge seen from the side
DISH_F, DISH_R = 0.18, 0.24            # how deep the outer rims' centres sit
FENDER_LEN = 2.70

S = PM.Sheet()
S.picture("wheel_r", 2 * RR + 0.03, 2 * RR + 0.03, 128)
S.picture("wheel_f", 2 * RF + 0.03, 2 * RF + 0.03, 128)
S.picture("roof_top", 2 * ROOF_HW + 0.04, ROOF_Y[1] - ROOF_Y[0] + 0.04, 80)
S.picture("nose", 2 * HOOD_HW, 0.64, 160)
S.picture("far_cab", 2.0, 1.25, 32)
for _n in ("glass_ws", "glass_side", "glass_door", "glass_rear"):
    S.picture(_n, 1.44, 1.44, 64)
S.picture("tread_r", 6.0, 2 * HWR, 80)
S.picture("tread_f", 5.0, 2 * HWF, 80)
S.picture("hood_side", HOOD_END - NOSE + 0.02, 0.88, 128)
S.picture("hood_top", HOOD_END - NOSE + 0.02, 2 * HOOD_HW, 96)
S.picture("fender", FENDER_LEN, FENDER_X[1] - FENDER_X[0] + 0.02, 80)
S.patch("paint", "dark", "dark_top", "trim", "trim_top", "steel", "rubber", "roof", "cast",
        "cast_top", "housing", "farglass", "exhaust", "tyre")
S.lenses()

GLASS_PANES = ("glass_ws", "glass_side", "glass_door", "glass_rear")
GLASS_FALL = (0.80, 1.10)              # a pane's foot .. head
CABIN_LEVEL = 0.25
FLAT = {"paint": PM.M_PAINT, "dark": PM.M_DARK, "dark_top": PM.M_DARK, "trim": PM.M_TRIM,
        "trim_top": PM.M_TRIM, "steel": PM.M_STEEL, "rubber": PM.M_RUBBER, "roof": PM.M_ROOF,
        "cast": PM.M_CAST, "cast_top": PM.M_CAST, "housing": PM.M_HOUSING,
        "farglass": PM.M_FAR, "exhaust": PM.M_HUB, "tyre": PM.M_TYRE}


# ================================================================ painting
def paint_hood(P):
    """The hood's side (u from the nose, v from its foot), its top (u from
    the nose, v across from the right edge) and the nose (u across, v up)."""
    reg = "hood_side"
    P.fill(reg, PM.M_PAINT)

    def w(fn, **kw):
        PM.where(P, S, reg, fn, **kw)
    # the side panel under the hood's lid: a seam, cooling slats, a service flap
    PM.seam(P, S, reg, lambda u, v: np.abs(v - 0.27) < 0.006)
    PM.seam(P, S, reg, lambda u, v: (np.abs(u - 1.40) < 0.006) & (v > 0.27))
    PM.seam(P, S, reg, lambda u, v: np.abs(u - 2.44) < 0.006)
    w(lambda u, v: (u > 0.30) & (u < 1.18) & (v > 0.33) & (v < 0.60)
      & (np.mod(v - 0.33, 0.068) < 0.036), mid=PM.M_HOLE, add_h=-0.012, ao=0.5)
    w(lambda u, v: PM.edges(u, v, 0.27, 1.21, 0.30, 0.63, 0.016), add_h=0.003, shade=0.9)
    w(lambda u, v: (u > 0.45) & (u < 2.30) & (v < 0.20) & (v > 0.04)
      & (np.mod(u - 0.45, 0.05) < 0.022), mid=PM.M_HOLE, add_h=-0.008, ao=0.6)
    w(lambda u, v: PM.edges(u, v, 0.43, 2.32, 0.03, 0.215, 0.014), mid=PM.M_TRIM, add_h=0.002)
    PM.seam(P, S, reg, lambda u, v: PM.edges(u, v, 1.62, 2.20, 0.34, 0.62, 0.008), depth=0.001,
            shade=0.78)
    w(lambda u, v: (np.abs(u - 2.12) < 0.035) & (np.abs(v - 0.48) < 0.012), mid=PM.M_TRIM,
      add_h=0.006)
    reg = "hood_top"
    P.fill(reg, PM.M_PAINT)
    for xc in (-0.21, 0.21):
        w(lambda u, v, xc=xc: np.abs(v - HOOD_HW - xc) < 0.012, add_h=0.004)
    PM.seam(P, S, reg, lambda u, v: np.abs(u - 2.44) < 0.006)
    PM.seam(P, S, reg, lambda u, v: np.abs(u - 0.20) < 0.005, shade=0.75)
    w(lambda u, v: (u > 1.95) & (u < 2.34) & (np.abs(v - HOOD_HW) < 0.16)
      & (np.mod(u - 1.95, 0.045) < 0.022), mid=PM.M_HOLE, add_h=-0.008, ao=0.6)
    reg = "nose"
    P.fill(reg, PM.M_PAINT)

    def n(fn, **kw):
        PM.where(P, S, reg, lambda u, v: fn(u - HOOD_HW, v + HOOD_Z0), **kw)
    # a plain grille: dark mesh in a frame, and the dark lamp panels beside it
    n(lambda x, z: (np.abs(x) < 0.205) & (z > 1.14) & (z < 1.60), mid=PM.M_TRIM, add_h=0.002)
    n(lambda x, z: (np.abs(x) < 0.185) & (z > 1.16) & (z < 1.58), mid=PM.M_HOLE, add_h=-0.012,
      ao=0.6)
    n(lambda x, z: (np.abs(x) < 0.185) & (z > 1.16) & (z < 1.58)
      & ((np.mod(x + 0.5, 0.037) < 0.008) | (np.mod(z, 0.037) < 0.008)), shade=2.0, add_h=0.008)
    n(lambda x, z: (np.abs(x) > 0.215) & (np.abs(x) < 0.36) & (z > 1.31) & (z < 1.58),
      mid=PM.M_TRIM, add_h=-0.004)
    n(lambda x, z: z < 1.125, mid=PM.M_TRIM)


def paint_roof(P):
    """The cab roof from above: u across from the right edge, v from the
    front: dark plastic, a hatch, two ribs."""
    reg = "roof_top"
    P.fill(reg, PM.M_ROOF)
    PM.seam(P, S, reg, lambda u, v: PM.edges(u - ROOF_HW - 0.02, v, -0.33, 0.33, 0.55, 1.25))
    PM.where(P, S, reg, lambda u, v: (np.abs(np.abs(u - ROOF_HW - 0.02) - 0.52) < 0.02)
             & (v > 0.25) & (v < 1.75), add_h=0.006)


def paint_far(P):
    """The far tier's cab from any side: dark glass between posts, over a
    dark sill; u along the body, v from the waist."""
    reg = "far_cab"
    P.fill(reg, PM.M_TRIM)
    PM.where(P, S, reg, lambda u, v: (v > 0.12) & (v < 0.86) & (u > 0.08) & (u < 1.92)
             & (np.abs(u - 1.02) > 0.04), mid=PM.M_FAR)
    PM.where(P, S, reg, lambda u, v: v > 0.92, mid=PM.M_ROOF)


def paint(P):
    PM.paint_flat(P, S, FLAT)
    spans_r = ((0.0, HWR - GAP / 2), (HWR + GAP / 2, 2 * HWR))
    spans_f = ((0.0, HWF - GAP / 2), (HWF + GAP / 2, 2 * HWF))
    PM.paint_wheel(P, S, "wheel_r", "tread_r", RR, RIM_R, spans_r)
    PM.paint_wheel(P, S, "wheel_f", "tread_f", RF, RIM_F, spans_f)
    paint_hood(P)
    paint_roof(P)
    paint_far(P)
    P.fill("fender", PM.M_PAINT)
    PM.seam(P, S, "fender", lambda u, v: (np.abs(v - 0.035) < 0.005) | (np.abs(v - 0.665) < 0.005),
            depth=0.001, shade=0.8)
    PM.where(P, S, "fender", lambda u, v: (v < 0.02) | (v > 0.68), add_h=0.004)
    for reg in GLASS_PANES:
        P.fill(reg, PM.M_GLASS)


def weather(w):
    """Peat on what is not painted: thick on the tyres, the belly and every
    upward dark face, a film on the rims and the roof."""
    for name, amount, ids in (
            ("tread_r", 0.42, None), ("tread_f", 0.42, None),
            ("wheel_r", 0.30, (PM.M_TYRE,)), ("wheel_f", 0.30, (PM.M_TYRE,)),
            ("wheel_r", 0.16, (PM.M_RIM, PM.M_HUB, PM.M_STEEL)),
            ("wheel_f", 0.16, (PM.M_RIM, PM.M_HUB, PM.M_STEEL)),
            ("tyre", 0.36, None), ("dark", 0.18, None), ("dark_top", 0.60, None),
            ("trim", 0.06, None), ("trim_top", 0.50, None), ("cast", 0.10, None),
            ("cast_top", 0.42, None), ("rubber", 0.2, None), ("roof", 0.06, None),
            ("roof_top", 0.36, None), ("exhaust", 0.08, None), ("steel", 0.12, None),
            ("far_cab", 0.25, (PM.M_ROOF,))):
        PM.dust(w, S, name, amount, ids)


def vehicle_glass(mask, rgb):
    """Every glass texel of *rgb* (V up) as the dark cab behind the pane: a
    little darker at its foot, lighter at its head."""
    out = np.asarray(rgb, np.float32).copy()
    base = np.asarray(PM.BASE[PM.M_GLASS], np.float32)
    out[mask] = base
    grain = 1.0 + 0.015 * np.random.RandomState(7).standard_normal(mask.shape).astype(np.float32)
    for reg in GLASS_PANES:
        x, y, w, h = S.reg[reg]
        t = np.clip((np.arange(y, y + h) - y - PM.PAD) / max(h - 2 * PM.PAD, 1), 0, 1) ** 0.8
        f = GLASS_FALL[0] + (GLASS_FALL[1] - GLASS_FALL[0]) * t
        sub = mask[y:y + h, x:x + w]
        blk = out[y:y + h, x:x + w]
        blk[sub] = (base[None, None, :] * f[:, None, None] * np.ones((1, w, 1), np.float32))[sub]
    out[mask] *= grain[mask][:, None]
    return out


def lit_cabin(path, mask_path):
    """The dim, neutral lit cabin on the glass texels of the emission (rows
    as the PNG's, turned V up for glazing and back)."""
    import glazing
    import vehicle_ids as vi
    from PIL import Image
    em = np.flipud(np.asarray(Image.open(path).convert("RGB"), np.float32))
    mask = np.flipud(vi.load_glass_texels(mask_path))
    cabin = glazing.night_rooms(mask, np.where(mask[..., None], 255.0, 0.0)) * CABIN_LEVEL
    return atlas.save(np.where(mask[..., None], cabin, em), path)


def export(ss=atlas.SS):
    out = PM.export(S, HERE, ASSET, paint, weather, glass=True, albedo_post=vehicle_glass, ss=ss)
    lit_cabin(os.path.join(HERE, "export", ASSET + "_emission.png"), out[-1])
    return out


if __name__ == "__main__":
    if sys.argv[1:2] == ["export"]:
        for p in export(int(os.environ.get("PEAT_SS", atlas.SS))):
            print(p)
    else:
        print(__doc__)
        print("\n".join(S.problems()) or "layout fits")
