# SPDX-License-Identifier: GPL-3.0-or-later

"""The car park light poles of props/lighting/: a tapered steel pole on a low
concrete collar with one or two short arms, a flat LED head on each.

    pysakointivalaisin_yksivartinen    one arm, toward -Y
    pysakointivalaisin_kaksivartinen   two arms, toward -Y and +Y

Both pieces share one atlas, painted here and written into each piece's
export/ under its own name; each piece's build.py names the piece and calls
piece_asset(). From the repository root, textures first (system Python with
scipy and Pillow), then the tiers in Blender:

    python3 scripts/pysakointivalaisin.py export props/lighting/pysakointivalaisin_*
    blender --background --python props/lighting/<piece>/build.py

`check` prints the atlas layout's problems.

Build frame: metres, z up, the pole's axis at the origin, the ground at z = 0.
An arm and its head lie on one line that rises TILT from the pole; their
numbers are (a, t, h): metres out along that line, across it and square to it.

    LOD0  twelve-sided pole with a sleeve at the arms, a chamfered head
    LOD1  eight sides, no sleeve, a four-sided arm, a six-cornered head
    LOD2  six sides, a three-sided arm, a plain box for the head

The pole is a closed solid and so is each arm and head; an arm's ends lie
inside the pole and the head. Every tier has the same plan bounds, set by the
collar and the heads' noses.

Imports numpy only; the building half runs inside Blender.
"""

import functools
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import atlas  # noqa: E402
import weathering  # noqa: E402
import yard_timber as YT  # noqa: E402

PIECES = {"pysakointivalaisin_yksivartinen": (1,), "pysakointivalaisin_kaksivartinen": (1, -1)}

# ================================================================ geometry
R_COLLAR, Z_COLLAR, CHAMFER = 0.175, 0.10, 0.015
R_FOOT, R_TOP = 0.0625, 0.030               # the pole, 125 mm at the foot, 60 at the top
Z_SLEEVE, Z_TOP, R_SLEEVE = 5.88, 6.045, 0.041
SIDES = (12, 8, 6)
# What a tier's radius is drawn out by, so that few sides read as wide as the
# round pole: LOD0 and LOD1 on average, LOD2 from every direction at least.
WIDEN = (1.012, 1.026, 1.155)
TILT = math.radians(5.0)
Z_LINE = 5.979                              # the arms' line at the pole's axis: the light at 6.0 m
R_ARM, ARM_IN, ARM_A = 0.024, 0.006, 0.52   # the arm, from inside the pole to inside the head
HD = 128.0                                  # texels/m of the head's two faces, twice the sheet's
A0, A1 = 60 / HD, 124 / HD                  # the head's rear and nose, out from the pole's axis
H_LOW, H_MID, H_TOP = -0.045, 0.004, 0.050  # its underside, shoulder and crown
# its outline from the rear along one side, (a, t), and which corners each tier keeps
OUTLINE = ((A0, 0.045), (0.555, 0.108), (0.630, 0.135), (0.905, 0.135), (A1, 0.090))
KEEP = ((0, 1, 2, 3, 4), (0, 2, 4), (0, 4))
LENS = (78 / HD, 115 / HD, 12 / HD)         # the glass: a from, a to, half its width

# ================================================================== atlas
ID_POLE, ID_HEAD, ID_CONC, ID_GLASS, ID_LED, ID_LABEL, ID_DARK = range(1, 8)
SURFACE = {ID_POLE: (0.55, 0.0), ID_HEAD: (0.50, 0.0), ID_CONC: (0.88, 0.0),
           ID_GLASS: (0.10, 0.0), ID_LED: (0.10, 0.0), ID_LABEL: (0.55, 0.0),
           ID_DARK: (0.80, 0.0)}
FIXED = {ID_CONC: (140, 137, 129), ID_GLASS: (56, 58, 60), ID_LED: (108, 106, 101),
         ID_LABEL: (196, 192, 176), ID_DARK: (40, 41, 42)}
VARIANTS = {"galvanised": {ID_POLE: (138, 141, 139), ID_HEAD: (74, 77, 80)},
            "dark_grey": {ID_POLE: (72, 75, 78), ID_HEAD: (72, 75, 78)}}
DEFAULT_VARIANT = "galvanised"
CLEAN = (ID_GLASS, ID_LED)
# The light, sRGB: a slightly warm white, tinted enough that the mask is a
# lamp's and not a window's neutral grey. LED at full, the glass between dimmer.
LIGHT, GLOW = (255, 232, 204), 0.62

T0 = -18 / HD                               # the head faces' lower edge in t
GIRTH = 2 * math.pi * R_FOOT                # the pole's region is as wide as its foot is round
SHEET = YT.Sheet(strips={}, size=512, ppm=64.0, gap=6,
                 rects={"pole": (GIRTH, Z_TOP), "arm": (0.15, 0.60),
                        "collar_top": (2 * R_COLLAR, 2 * R_COLLAR),
                        "collar_side": (2 * math.pi * R_COLLAR, Z_COLLAR),
                        "head_top": (2 * (A1 - A0), -4 * T0),
                        "head_under": (2 * (A1 - A0), -4 * T0)},
                 patches=("head_side", "under", "cap"))
m = SHEET.m


def paint(ss=atlas.SS):
    c = atlas.Canvas(SHEET.size, ss, SHEET.ppm)
    paint_pole(c)
    x, y, w, h = SHEET.rects["arm"]
    c.paint(x - 3, x + w + 3, y - 3, y + h + 3, ID_POLE, 1.0, 1.0, 0.0)
    paint_collar(c)
    paint_head(c)
    atlas.paint_patches(c, SHEET.patches, {
        "head_side": (ID_HEAD, 0.94, 0.95), "under": (ID_CONC, 0.5, 0.4),
        "cap": (ID_POLE, 0.92, 1.0)}, bleed=2)
    zinc = c.mid == ID_POLE                  # the spangle gone dull, in patches
    c.shade[zinc] *= (1.0 + 0.035 * atlas.noise(c, 21, 9.0, 7.0)
                      + 0.030 * atlas.noise(c, 22, 1.6, 1.6))[zinc]
    conc = c.mid == ID_CONC
    c.shade[conc] *= (1.0 + 0.05 * atlas.noise(c, 23, 3.0) + 0.04 * atlas.noise(c, 24, 0.8))[conc]
    weather(c)
    c.pad()
    return c


def paint_pole(c):
    """The pole unrolled, V its height from the ground: the service hatch
    toward +Y, a number plate over it, the sleeve's lower edge."""
    x, y, w, h = SHEET.rects["pole"]
    c.paint(x - 3, x + w + 3, y - 3, y + h + 3, ID_POLE, 1.0, 1.0, 0.0)
    c.mul(x - 3, x + w + 3, y, y + m(Z_COLLAR + 0.05), 0.88, ao=0.75)
    q = x + 0.25 * w                         # the +Y side
    z0, z1, half = 0.60, 1.00, 0.038
    c.rounded_rect(q - m(half + .012), y + m(z0 - .012), m(2 * half + .024), m(z1 - z0 + .024),
                   m(0.02), ID_POLE, 0.62, 0.7, -0.002)
    c.rounded_rect(q - m(half), y + m(z0), m(2 * half), m(z1 - z0), m(0.015), ID_POLE, 1.04, 1.0,
                   0.001)
    c.disc(q, y + m(z0 + 0.05), 0.6, ID_DARK, 1.0, 0.8)
    c.paint(q - m(0.032), q + m(0.032), y + m(1.72), y + m(1.82), ID_LABEL, 1.0, 1.0, 0.001)
    c.paint(q - m(0.018), q + m(0.018), y + m(1.755), y + m(1.785), ID_DARK, 1.6, 1.0, 0.001)
    c.mul(x - 3, x + w + 3, y + m(Z_SLEEVE) - 1.0, y + m(Z_SLEEVE), 0.80, ao=0.8)


def paint_collar(c):
    x, y, w, h = SHEET.rects["collar_side"]
    c.paint(x - 3, x + w + 3, y - 3, y + h + 3, ID_CONC, 0.96, 1.0, 0.0)
    c.mul(x - 3, x + w + 3, y - 3, y + 1.5, 0.85, ao=0.8)
    x, y, w, h = SHEET.rects["collar_top"]
    c.paint(x - 3, x + w + 3, y - 3, y + h + 3, ID_CONC, 1.0, 1.0, 0.0)
    cx, cy = x + m(R_COLLAR), y + m(R_COLLAR)
    c.disc(cx, cy, m(R_FOOT + 0.030), shade=0.80, ao=0.7)
    c.disc(cx, cy, m(R_FOOT + 0.012), ID_DARK, 1.0, 0.6)


def head_px(name, a, t):
    """Pixels of a point of the head's top or underside."""
    x, y, _, _ = SHEET.rects[name]
    return x + (a - A0) * HD, y + (t - T0) * HD


def paint_head(c):
    """The head from above and from below, at HD texels/m. Heights are
    doubled there, so that the normal map keeps their slopes."""
    for name in ("head_top", "head_under"):
        x, y, w, h = SHEET.rects[name]
        c.paint(x - 3, x + w + 3, y - 3, y + h + 3, ID_HEAD, 1.0, 1.0, 0.0)
    for k in range(5):                       # cooling ribs across the back half
        xa, ya = head_px("head_top", 0.575 + 0.032 * k, -0.080)
        xb, yb = head_px("head_top", 0.575 + 0.032 * k + 0.014, 0.080)
        c.paint(xa, xb, ya, yb, ID_HEAD, 0.72, 0.7, -0.010)
    xa, ya = head_px("head_top", 0.765, -0.135)          # the lid's joint
    c.paint(xa, xa + 0.9, ya, ya + 0.27 * HD, ID_HEAD, 0.70, 0.75, -0.004)
    a0, a1, t = LENS
    xa, ya = head_px("head_under", a0, -t)
    xb, yb = head_px("head_under", a1, t)
    c.paint(xa - 1, xb + 1, ya - 1, yb + 1, ID_HEAD, 0.75, 0.8, 0.0)
    c.paint(xa, xb, ya, yb, ID_GLASS, 1.0, 1.0, 0.0)
    for i in range(6):
        for j in range(4):
            c.disc(xa + (i + 0.5) * (xb - xa) / 6, ya + (j + 0.5) * (yb - ya) / 4, 1.6, ID_LED)
    xa, ya = head_px("head_under", 0.545, 0.0)           # the closing screw by the neck
    c.disc(xa, ya, 1.6, ID_HEAD, 0.7, 0.8)


def weather(c):
    """Moderate: splash up the pole's foot, a little dirt on the collar and
    in the head's ribs, a faint rust at the hatch."""
    w = weathering.Weather(c, clean=CLEAN, steel=(ID_POLE, ID_HEAD))
    w.grime(0.03)
    x, y, rw, rh = SHEET.rects["pole"]
    w.splash(x - 3, x + rw + 3, y + m(Z_COLLAR), y + rh, (ID_POLE,), amount=0.35, fall=0.22)
    w.runs(x - 3, x + rw + 3, y + m(3.5), y + m(Z_SLEEVE), (ID_POLE,), 0.14, m(0.9))
    q = x + 0.25 * rw
    w.add("R", q - m(.05), q + m(.05), y + m(0.42), y + m(0.60), lambda Y, X, nz: 0.12 * nz("blotch")
          * np.clip((Y - y - m(0.42)) / m(0.18), 0, 1), (ID_POLE,))
    for name in ("collar_side", "collar_top"):
        x, y, rw, rh = SHEET.rects[name]
        w.add("D", x - 3, x + rw + 3, y - 3, y + rh + 3,
              lambda Y, X, nz: 0.14 + 0.18 * nz("blotch") + 0.15 * nz("speck"), (ID_CONC,))
        w.add("G", x - 3, x + rw + 3, y - 3, y + rh + 3, lambda Y, X, nz: 0.12 * nz("big"), (ID_CONC,))
    x, y, rw, rh = SHEET.rects["head_top"]
    w.add("D", x - 3, x + rw + 3, y - 3, y + rh + 3,
          lambda Y, X, nz: 0.10 + 0.16 * nz("blotch"), (ID_HEAD,))


def check_layout():
    out = SHEET.problems()
    a0, a1, t = LENS
    if not (OUTLINE[2][0] - 0.03 < a0 < a1 < OUTLINE[3][0] and t < OUTLINE[2][1] - 0.02):
        out.append("the lens leaves the head's underside")
    if any(abs(v * HD - round(v * HD)) > 1e-6 for v in (a0 - A0, a1 - A0, t - T0)):
        out.append("the lens is off the pixel grid")
    if not Z_SLEEVE < Z_LINE - R_ARM < Z_LINE + R_ARM < Z_TOP:
        out.append("the arm leaves the sleeve")
    return out


def light(c):
    """The emission map: the lens alone, in the light's own colour."""
    full = np.asarray(atlas.srgb_to_linear(LIGHT), np.float32)
    level = atlas.lookup(c, {ID_LED: 1.0, ID_GLASS: GLOW})
    level[c.padded] = 0.0
    return atlas.linear_to_srgb(atlas.box(level[..., None] * full, c.ss))


def export(asset_dirs):
    """The family's albedos, ORM, normal map and emission, into each piece's
    export/."""
    problems = check_layout()
    names = [os.path.basename(os.path.normpath(d)) for d in asset_dirs]
    problems += ["%s is not one of %s" % (n, ", ".join(PIECES)) for n in names if n not in PIECES]
    if problems:
        raise ValueError("; ".join(problems))
    c = paint()
    cav = atlas.cavity(c, radius_px=1.0, depth_m=0.006)
    c.weather.dust(cav, tuple(i for i in SURFACE if i not in CLEAN), amount=0.12)
    maps = {"orm": atlas.orm(c, SURFACE, 0.03 * atlas.noise(c, 13, 6.0), 0.4 * cav),
            "normal": atlas.normal_map(c, flat_ids=CLEAN), "emission": light(c)}
    for v in VARIANTS:
        lut = np.zeros((256, 3), np.float32)
        for table in (FIXED, VARIANTS[v]):
            for i, col in table.items():
                lut[i] = col
        maps["albedo_" + v] = atlas.albedo(c, lut, grime=0.15 * cav)
    written = []
    for d, name in zip(asset_dirs, names):
        out = os.path.join(d, "export")
        os.makedirs(out, exist_ok=True)
        written += [atlas.save(a, os.path.join(out, "%s_%s.png" % (name, k))) for k, a in maps.items()]
    return written


# =========================================================== the mesh half
def ring_unit(n, full=False):
    """The pole's section, a corner on +X. *full*, the collar's, draws a
    hexagon out along Y to the plan bounds that the other tiers have."""
    pts = [(math.cos(2 * math.pi * k / n), math.sin(2 * math.pi * k / n)) for k in range(n)]
    far = max(y for _, y in pts) if full else 1.0
    return [(x, y / far) for x, y in pts]


def pole(K, level):
    """Collar, pole and, on LOD0, the sleeve: one solid turned about z."""
    n, k = SIDES[level], WIDEN[level]
    collar, shaft = ring_unit(n, True), ring_unit(n)
    B = K.SB.Builder(SHEET.size, digits=6)
    x, y, w, _ = SHEET.rects["pole"]
    sx, sy, sw, _ = SHEET.rects["collar_side"]
    top = SHEET.rect_uv("collar_top", lambda co: co[0] + R_COLLAR, lambda co: co[1] + R_COLLAR)
    foot, head = (R_FOOT * k, Z_COLLAR), (R_TOP * k, Z_TOP)
    if level == 0:
        shoulder = R_COLLAR - CHAMFER
        prof = [((R_COLLAR, 0.0), (R_COLLAR, Z_COLLAR - CHAMFER), "side"),
                ((R_COLLAR, Z_COLLAR - CHAMFER), (shoulder, Z_COLLAR), "top"),
                ((shoulder, Z_COLLAR), foot, "top"),
                (foot, (R_TOP * k, Z_SLEEVE), "pole"),
                ((R_TOP * k, Z_SLEEVE), (R_SLEEVE, Z_SLEEVE), "cap"),
                ((R_SLEEVE, Z_SLEEVE), (R_SLEEVE, Z_TOP), "pole")]
        crown = R_SLEEVE
    else:
        prof = [((R_COLLAR, 0.0), (R_COLLAR, Z_COLLAR), "side"), ((R_COLLAR, Z_COLLAR), foot, "top")]
        prof.append((foot, head, "pole"))
        crown = head[0]

    def ring(r, z):
        return [(r * a, r * b, z) for a, b in (collar if r > 2 * R_FOOT else shaft)]
    cap = K.patch("cap")
    for (r0, z0), (r1, z1), kind in prof:
        lo, hi = ring(r0, z0), ring(r1, z1)
        for i in range(n):
            j, t0, t1 = (i + 1) % n, i / n, (i + 1) / n
            if kind == "pole":
                uv = [(x + t * w, y + m(z)) for t, z in ((t0, z0), (t1, z0), (t1, z1), (t0, z1))]
            elif kind == "side":
                uv = [(sx + t * sw, sy + m(z)) for t, z in ((t0, z0), (t1, z0), (t1, z1), (t0, z1))]
            else:
                uv = top if kind == "top" else cap
            B.face([lo[i], lo[j], hi[j], hi[i]], uv, smooth=kind in ("pole", "side"))
    B.face(list(reversed(ring(R_COLLAR, 0.0))), K.patch("under"))
    B.face(ring(crown, Z_TOP), cap)
    for e in B.bm.edges:                     # round about the axis, sharp at its rings
        p, q = e.verts
        e.smooth = abs(p.co.z - q.co.z) > 1e-6
    return B


def place(way):
    """(a, t, h) of the arm toward -Y (*way* 1) or +Y (-1) to the build frame."""
    c, s = math.cos(TILT), math.sin(TILT)

    def at(a, t, h):
        return way * t, -way * (a * c - h * s), Z_LINE + a * s + h * c
    return at


def arm(K, level, at):
    n = (6, 4, 3)[level]
    r = R_ARM * (1.05, 1.11, 1.25)[level]
    x, y, w, _ = SHEET.rects["arm"]
    B = K.SB.Builder(SHEET.size, digits=6)
    sec = [(r * math.sin(2 * math.pi * k / n), r * math.cos(2 * math.pi * k / n)) for k in range(n)]
    near, far = ([at(a, t, h) for t, h in sec] for a in (ARM_IN, ARM_A))
    for i in range(n):
        j, u0, u1 = (i + 1) % n, x + w * i / n, x + w * (i + 1) / n
        B.face([near[i], near[j], far[j], far[i]],
               [(u0, y), (u1, y), (u1, y + m(ARM_A)), (u0, y + m(ARM_A))], smooth=level < 2)
    B.face(near, K.patch("cap"))
    B.face(far, K.patch("cap"))
    for e in B.bm.edges:
        e.smooth = len({f.smooth for f in e.link_faces}) == 1
    return B


def head(K, level, at):
    """The LED head: the underside with the lens, upright sides and, on LOD0,
    a chamfer all round the top; later tiers slope the sides to the crown."""
    side = [OUTLINE[i] for i in KEEP[level]]
    if level == 2:                           # a box as wide as the head
        side = [(A0, 0.105), (A1, 0.125)]
    outline = side + [(a, -t) for a, t in reversed(side)]
    mid = (A0 + A1) / 2

    def inset(k):
        return [(mid + (a - mid) * k, t * k) for a, t in outline]
    low = [(a, t, H_LOW) for a, t in outline]
    crown = [(a, t, H_TOP) for a, t in inset((0.80, 0.86, 0.90)[level])]
    rings = [low, [(a, t, H_MID) for a, t in outline], crown] if level == 0 else [low, crown]
    B = K.SB.Builder(SHEET.size, digits=6)
    flat = SHEET.patches["head_side"]
    flat = (flat[0] + flat[2] / 2, flat[1] + flat[3] / 2)
    n = len(outline)
    for r, (lo, hi) in enumerate(zip(rings, rings[1:])):
        for i in range(n):
            j = (i + 1) % n
            quad = [lo[i], lo[j], hi[j], hi[i]]
            uv = [head_px("head_top", a, t) for a, t, _ in quad] if r else [flat] * 4
            B.face([at(*p) for p in quad], uv)
    B.face([at(*p) for p in crown], [head_px("head_top", a, t) for a, t, _ in crown])
    B.face([at(*p) for p in low], [head_px("head_under", a, t) for a, t, _ in low])
    return B


def render_sheet(asset):
    """variants.png from a frame far wider than it is high: each tile is cut to
    the lamp's width, and in the catalog's frame a tile this narrow would cut
    its own label. Camera direction, lens and light stay the catalog's."""
    import asset_build
    import bpy
    studio, res = asset.preview_studio, (2600, 1000)

    def wide():
        cam = studio()
        render = bpy.context.scene.render
        render.resolution_x, render.resolution_y = res
        return asset_build.fit_camera(cam, asset.lod(0), asset_build.PREVIEW_MARGIN, res)
    asset.preview_studio = wide
    try:
        return type(asset).render_variants(asset, tile_w=260)
    finally:
        asset.preview_studio = studio


def piece_asset(here, piece):
    """(Asset, build_all) for *piece*, in the folder *here*."""
    import types
    L = types.SimpleNamespace(ASSET=piece, SHEET=SHEET, VARIANTS=VARIANTS,
                              DEFAULT_VARIANT=DEFAULT_VARIANT, check_layout=check_layout)

    def parts(level):
        out = [pole(P.kit, level)]
        for way in PIECES[piece]:
            out += [arm(P.kit, level, place(way)), head(P.kit, level, place(way))]
        return out
    # the pivot is the collar's centre, which one arm's plan bounds are not
    P = YT.Prop(here, L, parts, None, pivot=(0.0, 0.0, 0.0))
    # a yard prop is unlit; this one has a lens, whose light is in the mask
    P.asset.night_lit, P.asset.tint = True, (1.0, 1.0, 1.0)
    P.asset.render_variants = functools.partial(render_sheet, P.asset)
    return P.asset, P.build_all


if __name__ == "__main__":
    if len(sys.argv) > 2 and sys.argv[1] == "export":
        for path in export(sys.argv[2:]):
            print(path)
    elif sys.argv[1:] == ["check"]:
        print(check_layout() or "layout ok: %d of %d rows" % (SHEET.used, SHEET.size))
    else:
        print(__doc__)
