# SPDX-License-Identifier: GPL-3.0-or-later

"""The deep waste containers of props/street_furniture/: a single one
(syvakeraysastia) and a row of three (syvakerays_kolme).

    python3 scripts/syvakerays.py export

paints the family's one atlas and writes it into both pieces' export/ under
each piece's name; each piece's build.py names itself and calls piece_asset(),
which runs inside Blender:

    A = syvakerays.piece_asset(HERE, "syvakeraysastia")

A container is a wide drum clad in upright staves on a pale foot ring, under
a black domed lid with a filling hatch toward -Y and a lifting loop on top.
Only what stands above the ground is modelled. One function, container(),
builds it for both pieces; the row is three of them PITCH apart.

    LOD0         sixteen sides, the lid standing out over the drum, the
                 hatch and the loop as solids
    LOD1         the single: twelve sides, the same parts, a plainer dome.
                 The row: ten sides, the drum widening to the lid's rim, the
                 hatch painted, the loop a small plate
    LOD2         eight sides, the drum widening to the rim; the single keeps
                 its dome and hatch, the row's lids are one cone each

Every tier has corners on the plan's axes (the ten-sided one is drawn out in
Y to reach), so each keeps LOD0's plan bounds.

Build frame: metres, Z up, the row along X, the origin on the ground at the
middle of the plan. numpy only at import.

The sheet, 512 px at 96 texels/m: a band for each kind of waste, as wide as
the sheet, that wraps once round a drum, V its height from the ground to the
lid's rim (they differ in the label's colour field); the lid from above.
"""

import math
import os
import sys
import types

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import atlas  # noqa: E402
import weathering  # noqa: E402
import yard_timber as YT  # noqa: E402

FOLDER = os.path.join(HERE, "..", "props", "street_furniture")

# ================================================================ geometry
R, R_DRUM = 0.85, 0.815                        # the lid's rim, the drum
Z_LID, Z_RIM, Z_DOME, Z_TOP = 0.80, 0.86, 1.115, 1.20    # the lid's under edge, its rim's top,
#                                                          the dome's top, the loop's
DOME = ((0.68, 0.99), (0.38, 1.088))           # the dome's rings, (radius, z)
DOME_1 = (0.56, 1.045)                         # its one ring on the plainer tiers
PITCH = 2.00                                   # a row's containers, 0.30 m between them
HATCH_X = 0.26                                 # the hatch's half width; its section (y, z)
HATCH = ((-0.770, 0.940), (-0.660, 1.020), (-0.300, 1.114), (-0.300, 1.040), (-0.660, 0.930),
         (-0.770, 0.865))
LOOP = (0.065, 0.042)                          # the loop's half width at its foot, at its top
# piece -> each container's plan x and its band
PIECES = {"syvakeraysastia": ((0.0, "mixed"),),
          "syvakerays_kolme": ((-PITCH, "board"), (0.0, "mixed"), (PITCH, "bio"))}

# ================================================================== atlas
ID_FOOT, ID_METAL, ID_STAVE, ID_GAP, ID_LID, ID_PLATE = 1, 2, 3, 4, 5, 6
FIELDS = {"mixed": 10, "board": 11, "bio": 12}  # kind of waste -> its colour field's id
SURFACE = {ID_FOOT: (0.80, 0.0), ID_METAL: (0.45, 0.0), ID_STAVE: (0.72, 0.0), ID_GAP: (0.90, 0.0),
           ID_LID: (0.55, 0.0), ID_PLATE: (0.55, 0.0), **{i: (0.55, 0.0) for i in FIELDS.values()}}
FIXED = {ID_FOOT: (138, 137, 132), ID_METAL: (150, 152, 152), ID_GAP: (28, 28, 28),
         ID_LID: (46, 47, 49), ID_PLATE: (172, 171, 163),
         10: (104, 106, 108), 11: (80, 97, 114), 12: (92, 112, 78)}
VARIANTS = {"graphite": {ID_STAVE: (76, 78, 81)}, "brown": {ID_STAVE: (98, 77, 60)}}
DEFAULT_VARIANT = "graphite"

SIZE, PPM = 512, 96.0
STAVES = 48                                    # round the drum: 0.107 m each
WRAP = SIZE / PPM                              # the band's metres round, over a girth of 5.12
SHEET = YT.Sheet(strips={k: (Z_RIM, 0.0, ID_STAVE) for k in FIELDS},
                 rects={"lid": (2 * R, 2 * R)}, patches=("lid_flat", "metal", "dark"),
                 size=SIZE, ppm=PPM, gap=6)
m = SHEET.m
FRONT = 0.75 * SIZE                            # the band's column that looks -Y
Z_RING, Z_BAND = 0.125, 0.150                  # the foot ring's top, the lower metal band's
Z_HEAD = 0.765                                 # the upper metal band's foot


def _band(c, kind, seed):
    """One drum, unrolled: foot ring, staves between two metal bands, label,
    the lid's rim."""
    y0, h = SHEET.rows[kind]
    y = lambda z: y0 + m(z)                                              # noqa: E731
    c.paint(0, SIZE, y0 - 2, y(Z_RING), mid=ID_FOOT, shade=1.0, ao=1.0, height=0.004)
    sy, sx, Y, X = c.field(0, SIZE, y(Z_BAND), y(Z_HEAD))
    pitch = SIZE / STAVES
    k = np.floor(X / pitch).astype(np.int64)
    t = (X - k * pitch) / pitch
    joint = (t < 0.055) | (t > 0.945)
    edge = np.clip(np.minimum(t, 1.0 - t) / 0.16, 0.0, 1.0)
    c.mid[sy, sx] = np.where(joint, ID_GAP, ID_STAVE)
    grain = 1.0 + 0.05 * atlas.noise(c, seed, 0.6, 16.0)[sy, sx]
    c.shade[sy, sx] = np.where(joint, 1.0, (0.90 + 0.17 * atlas.hash_unit(k, 7)) * grain).astype(np.float32)
    c.ao[sy, sx] = np.where(joint, 0.6, 1.0).astype(np.float32)
    c.height[sy, sx] = np.where(joint, -0.004, 0.005 * edge).astype(np.float32)
    for a, b in ((Z_RING, Z_BAND), (Z_HEAD, Z_HEAD + 0.025)):
        c.paint(0, SIZE, y(a), y(b), mid=ID_METAL, shade=1.0, ao=1.0)
        c.bevel(0, SIZE, y(a), y(b), 0.009, 0.8, base=0.003, axes="y")
    c.mul(0, SIZE, y(Z_BAND), y(Z_BAND) + 0.8, 0.75, ao=0.7)
    # what the lid's edge always shades, and its rolled rim
    c.paint(0, SIZE, y(Z_HEAD + 0.025), y(Z_LID), mid=ID_GAP, shade=1.0, ao=0.4, height=0.0)
    c.mul(0, SIZE, y(Z_HEAD - 0.030), y(Z_LID), 0.72, ao=0.55)
    c.paint(0, SIZE, y(Z_LID), y0 + h + 2, mid=ID_LID, shade=1.0, ao=1.0)
    c.bevel(0, SIZE, y(Z_LID), y0 + h + 2, 0.006, 1.2, axes="y")
    # the label: a blank pale plate under a field of the waste's colour
    x0, x1, z0, z1 = FRONT - m(0.15), FRONT + m(0.15), 0.33, 0.70
    c.paint(x0 - 0.8, x1 + 0.8, y(z0) - 0.8, y(z1) + 0.8, mid=ID_GAP, shade=1.4, ao=0.8, height=0.005)
    c.paint(x0, x1, y(z0), y(z1), mid=ID_PLATE, shade=1.0, ao=1.0, height=0.007)
    c.paint(x0, x1, y(0.52), y(z1), mid=FIELDS[kind], shade=1.0)


def _lid(c):
    """The lid from above: ribs over the dome, the hatch and its grip."""
    x0, y0, w, _ = SHEET.rects["lid"]
    c.paint(x0 - 2, x0 + w + 2, y0 - 2, y0 + w + 2, mid=ID_LID, shade=1.0, ao=1.0, height=0.0)
    cx, cy = x0 + m(R), y0 + m(R)
    for a in (20, 70, 110, 160, 200, 340):     # moulded ribs, none under the hatch
        ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
        c.stroke((cx + m(0.16) * ca, cy + m(0.16) * sa), (cx + m(0.76) * ca, cy + m(0.74) * sa), 3.0,
                 shade=1.12, height=0.004)
    c.disc(cx, cy, m(0.14), shade=1.06, height=0.008)
    c.disc(cx, cy, m(0.05), shade=0.80, height=0.004)
    hx, a, b = m(HATCH_X), cy + m(HATCH[0][0]), cy + m(HATCH[2][0])
    c.paint(cx - hx - 1.6, cx + hx + 1.6, a - 1.6, b + 1.6, shade=0.58, ao=0.6, height=-0.004)
    c.rounded_rect(cx - hx, a, 2 * hx, b - a, 2.5, shade=1.10, ao=1.0, height=0.0)
    c.mul(cx - hx, cx + hx, b - m(0.045), b - m(0.030), 0.70)                    # its hinge
    c.rounded_rect(cx - m(0.085), a + m(0.035), m(0.17), m(0.055), 1.5, shade=0.55, ao=0.7, height=-0.006)
    return cx, cy


def paint(ss=atlas.SS):
    c = atlas.Canvas(SIZE, ss, PPM)
    for i, kind in enumerate(FIELDS):
        _band(c, kind, 31 + i)
    cx, cy = _lid(c)
    atlas.paint_patches(c, SHEET.patches, {"lid_flat": (ID_LID, 0.95, 0.9), "metal": (ID_METAL, 0.9, 1.0),
                                           "dark": (ID_LID, 0.55, 0.4)})
    w = weathering.Weather(c, clean=(ID_GAP,))
    w.grime(0.05)
    for kind in FIELDS:                        # V is height from the ground here
        y0, h = SHEET.rows[kind]
        w.splash(0, SIZE, y0, y0 + m(Z_HEAD), (ID_FOOT, ID_METAL, ID_STAVE), amount=0.34, fall=0.12,
                 specks=0.22, speck_fall=0.20)
        w.add("G", 0, SIZE, y0 - 2, y0 + m(Z_RING), lambda Y, X, nz: 0.26 * nz("blotch"), (ID_FOOT,))
        w.runs(0, SIZE, y0 + m(Z_BAND), y0 + m(Z_HEAD), (ID_STAVE, ID_PLATE, FIELDS[kind]), 0.20, m(0.20))
        w.add("F", 0, SIZE, y0, y0 + h, lambda Y, X, nz: 0.04 + 0.12 * nz("big"),
              (ID_STAVE, FIELDS[kind], ID_LID))
    x0, y0, rw, _ = SHEET.rects["lid"]
    w.add("F", x0 - 2, x0 + rw + 2, y0 - 2, y0 + rw + 2, lambda Y, X, nz: 0.10 + 0.14 * nz("big"), (ID_LID,))
    w.add("D", x0 - 2, x0 + rw + 2, y0 - 2, y0 + rw + 2, lambda Y, X, nz: 0.05 + 0.16 * nz("blotch")
          + 0.20 * nz("speck"), (ID_LID,))
    w.spot(cx, cy + m(HATCH[0][0] + 0.06), m(0.10), (ID_LID,), 0.16)
    c.pad()
    return c


def check_layout():
    out = SHEET.problems()
    if not (Z_RING < Z_BAND < Z_HEAD < Z_LID < Z_RIM < DOME[0][1] < DOME[1][1] < Z_DOME < Z_TOP):
        out.append("the heights are out of order")
    if math.hypot(HATCH_X, HATCH[0][0]) > R:
        out.append("the hatch stands out over the lid's rim")
    if PITCH < 2 * R + 0.30 - 1e-9:
        out.append("less than 0.30 m between containers")
    return out


def layout(name):
    """What yard_timber's export and Prop read of the atlas, for piece *name*."""
    return types.SimpleNamespace(ASSET=name, SHEET=SHEET, VARIANTS=VARIANTS, FIXED=FIXED, SURFACE=SURFACE,
                                 DEFAULT_VARIANT=DEFAULT_VARIANT, paint=paint, check_layout=check_layout)


# ================================================================ the mesh
def _turned(K, x0, kind, rings, n):
    """The drum and its lid, one solid of *n* sides through the (radius, z)
    *rings*: the wall and the rim on *kind*'s band, all above on the lid. The
    last ring is a point. Round about the axis, sharp up to the rim."""
    unit = [(math.cos(2 * math.pi * k / n), math.sin(2 * math.pi * k / n)) for k in range(n)]
    far = max(y for _, y in unit)
    pts = [[(x0 + r * x, r * y / far, z) for x, y in unit] for r, z in rings]
    y0 = SHEET.rows[kind][0]
    lid = SHEET.rect_uv("lid", lambda co: co[0] - x0 + R, lambda co: co[1] + R)
    skins = []
    for (r0, z0), (r1, z1) in zip(rings, rings[1:]):
        if z0 == z1:
            skins.append(SHEET.patch_uv("dark"))
        elif z1 <= Z_RIM:
            u = [SIZE * k / n for k in range(n + 1)]
            a, b = y0 + m(z0), y0 + m(z1)
            skins.append([[(u[k], a), (u[k + 1], a), (u[k + 1], b), (u[k], b)] for k in range(n)])
        else:
            skins.append(lid)
    B = K.loft(pts, skins, cap0=SHEET.patch_uv("dark"), smooth=True)
    for e in B.bm.edges:
        a, b = (v.co.z for v in e.verts)
        e.smooth = abs(a - b) > 1e-6 or a > Z_RIM + 1e-6
    return B


def _hatch(K, x0):
    lid = SHEET.rect_uv("lid", lambda co: co[0] - x0 + R, lambda co: co[1] + R)
    flat = SHEET.patch_uv("lid_flat")
    return K.extrude([(x0 - HATCH_X, y, z) for y, z in HATCH], (2 * HATCH_X, 0.0, 0.0),
                     [lid, lid, flat, flat, flat, flat], flat, flat, smooth=(0, 1))


def _loop(K, x0, plate):
    """The lifting loop: a bent bar, or a plate of its outline."""
    metal, z0 = SHEET.patch_uv("metal"), Z_DOME - 0.012
    if plate:
        return K.extrude([(x0 - 0.045, -0.008, z0), (x0 + 0.045, -0.008, z0), (x0, -0.008, Z_TOP)],
                         (0.0, 0.016, 0.0), metal, metal, metal)
    r = 0.009
    a, b = LOOP
    path = [(x0 - a, 0.0, z0), (x0 - b, 0.0, Z_TOP - 2 * r), (x0 + b, 0.0, Z_TOP - 2 * r), (x0 + a, 0.0, z0)]
    B = K.new()
    ring = lambda p: [(p[0], p[1] - r, p[2]), (p[0], p[1] + r, p[2]), (p[0], p[1], p[2] + 2 * r)]  # noqa: E731
    rings = [ring(p) for p in path]
    for a, b in zip(rings, rings[1:]):
        for k in range(3):
            j = (k + 1) % 3
            B.face([a[k], a[j], b[j], b[k]], metal)
    B.face(rings[0], metal)
    B.face(rings[-1], metal)
    return B


def container(K, x0, kind, level, row):
    """One container's solids on tier *level*, plainer in a *row*."""
    foot, top = (R_DRUM, 0.0), (0.0, Z_DOME)
    lid = [(R_DRUM, Z_LID), (R, Z_LID), (R, Z_RIM)]
    if level == 0:
        return [_turned(K, x0, kind, [foot, *lid, *DOME, top], 16), _hatch(K, x0), _loop(K, x0, False)]
    if level == 1 and not row:
        return [_turned(K, x0, kind, [foot, *lid, DOME_1, top], 12), _hatch(K, x0), _loop(K, x0, False)]
    if level == 1:
        return [_turned(K, x0, kind, [foot, lid[2], DOME_1, top], 10), _loop(K, x0, True)]
    if row:
        return [_turned(K, x0, kind, [foot, lid[2], top], 8)]
    return [_turned(K, x0, kind, [foot, lid[2], DOME_1, top], 8), _hatch(K, x0), _loop(K, x0, True)]


def piece_asset(here, name):
    """The yard_timber.Prop of piece *name*, whose folder is *here*. Its
    pivot is the plan's middle, on the ground."""
    group = PIECES[name]

    def parts(level):
        return [s for x0, kind in group for s in container(P.kit, x0, kind, level, len(group) > 1)]
    P = YT.Prop(here, layout(name), parts, None, pivot=(0.0, 0.0, 0.0))
    return P


if __name__ == "__main__":
    if sys.argv[1:] == ["export"]:
        for piece in PIECES:
            for p in YT.export(layout(piece), os.path.join(FOLDER, piece, "export")):
                print(os.path.relpath(p, os.path.join(HERE, "..")))
    elif sys.argv[1:] == ["check"]:
        print(check_layout() or "layout ok: %d of %d rows" % (SHEET.used, SIZE))
    else:
        print(__doc__)
