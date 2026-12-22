# SPDX-License-Identifier: GPL-3.0-or-later

"""The board fence of props/boundary/ (lauta_aita): its atlas, the geometry
and tiers of every piece, and their facts. Each piece's build.py names its
role:

    ROLE = "panel"
    BUILD, build_all, facts = lauta_aita.piece_asset(HERE, ROLE)

A Finnish house yard's fence of the 1980s to today: closed vertical boards,
board on board, 1.20 m high under a flat cap, two rails on the yard side,
opaque paint. It is laid as the chain-link fence is (scripts/verkkoaita.py):
postless bays and a post on every joint.

    lauta_aita_panel       one bay, 2.00 m between its joint axes
    lauta_aita_panel_half  one bay, 1.00 m between its joint axes
    lauta_aita_post        a square post, the same from every side

The joint rule. A bay's joint axes are the vertical lines x = -pitch/2 and
+pitch/2 on its centre line (y = 0), its pivot midway between them on the
ground. A post stands centred on every joint axis, corner and free end,
plumb. The bay stops on the axis, its section within HALF_D of the centre
line, under the post's half width: whatever the angle between two bays, and
the post's own yaw, no bay's end reaches past the post. A joint falls in the
middle of a gap between two boards, so the boards' rhythm runs on across it.
A bay takes an x scale of SCALE_X and a vertical shear z += k * x up to
SHEAR_MAX about its pivot; posts take neither. The post is square, so it
looks right turned with the line it stands in (at a corner, with either).

Two steps rebuild the family. The atlas (system Python with scipy and
Pillow), one for the kit, written into each piece's export/ under its name:

    python3 scripts/lauta_aita.py export props/boundary/lauta_aita_*

then each piece in Blender, which only reads the PNGs:

    blender --background --python props/boundary/<piece>/build.py

Frame (the build frame; the export makes it glTF's +Y up, +Z front): metres,
Z up, the pivot at the origin on the ground, a bay along X with its street
face toward -Y and its rails toward +Y. Blender (x, y, z) is glTF (x, z, -y).

No cutout and no see-through gap. The gaps between the front boards show the
back layer, a closed panel 22 mm behind the boards' faces that runs down to
the ground: under the boards' feet, FOOT over the ground, it is painted as
the shaded space it stands for, and it gives the bay its ground contact.

The solids and board painters are scripts/yard_timber.py's. Imports numpy
alone at the top, so Blender's Python can read the layout.
"""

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

FAMILY = "lauta_aita"
EPS = 1e-6

# ------------------------------------------------------------- the pieces
PITCH = 2.00                # a full bay, joint axis to joint axis
HALF = 1.00                 # a half bay
SCALE_X = (0.80, 1.20)      # the x scale a bay is made to take
SHEAR_MAX = 0.15            # the largest |dz/dx| of its vertical shear

TOP = 1.20                  # the cap's top
CAP_W, CAP_T = 0.090, 0.028
# Solids run a little way into the one they are fixed to, as yard_timber's
# do: a clear millimetre between them lets a line of daylight through.
SINK = 0.001
Z_CAP = TOP - CAP_T         # the cap's underside
Z_IN = Z_CAP + 0.005        # the tops of the boards and the layer, inside it
FOOT = 0.08                 # the front boards' lower ends
BOARD_W = 0.145
STEP = PITCH / 12.0         # board to board: 12 to a full bay, 6 to a half
GAP = STEP - BOARD_W        # 21.7 mm, half of it at each end of a bay
BACK_W = 0.120              # the back layer's boards, centred on the gaps
RAIL_W, RAIL_T = 0.095, 0.045
RAILS = (0.24, 0.90)        # the rails' lower edges

# Through the bay, street to yard: the boards, the back layer's face 22 mm
# behind theirs, the rails; the cap over them all sets the plan bounds.
HALF_D = CAP_W / 2.0
Y_FRONT = -0.042
Y_LAYER = (Y_FRONT + 0.022, -0.004)
Y_BOARD = Y_LAYER[0] + SINK         # a board's back: 21 mm and its seat
Y_RAIL = (Y_LAYER[1] - SINK, Y_LAYER[1] - SINK + RAIL_T)

POST = 0.095                # the post's side: the line's post_diameter_m
POST_TOP = 1.24
BEVEL = (0.012, 0.015)      # the top's low bevel: in, down

# What each tier models; the atlas carries the rest at every tier.
#   boards  the front boards as solids before the back layer
#   sheet   the boards and gaps painted on one face, still FOOT over the
#           ground: painted flush, the shaded strip under the boards catches
#           the sun and jumps at the switch
#   rails   the rails as solids: with the sun on the yard side their shadows
#           are its strongest lines, still 4 px at LOD2's switch
#   none    one panel from the boards' face to the layer's back, all painted
BAY_TIERS = ({"boards", "rails"}, {"sheet", "rails"}, {"sheet", "rails"}, set())
POST_BEVEL = (True, True, False, False)

# --------------------------------------------------------------- the atlas
ATLAS = 512
# 96 texels/m, not the catalog's 64: a board's step is then 16 px and its gap
# 2, on the mip grid down to mip 4, so every gap filters alike. At 64 a step
# is 10.67 px and the gaps, 1.4 px, come out uneven, in threes.
PPM = 96.0
PAD = 16                    # gutter between regions, and the regions' x grid
H = 1.24                    # the board faces' height on the sheet, metres

ID_PAINT, ID_CAP, ID_GAP, ID_RECESS, ID_UNDER, ID_END, ID_WORN = 1, 2, 3, 4, 5, 6, 7
SHEET = YT.Sheet(
    strips={"cap": (CAP_W, CAP_T, ID_CAP), "rail": (RAIL_W, RAIL_T, ID_PAINT)},
    # the street face; the back layer's face as LOD0's gaps show it; the yard
    # face with its rails; the post's four sides
    rects={"front": (PITCH, H), "layer": (PITCH, H), "back": (PITCH, H),
           "post_s": (POST, H), "post_e": (POST, H), "post_n": (POST, H), "post_w": (POST, H)},
    patches=("edge", "end", "post_top", "post_bevel"),
    size=ATLAS, ppm=PPM, gap=PAD)
BOARD_RECTS = ("front", "layer", "back")
POST_RECTS = ("post_s", "post_e", "post_n", "post_w")      # facing -Y, +X, +Y, -X

SURFACE = {ID_PAINT: (0.72, 0.0), ID_CAP: (0.76, 0.0), ID_GAP: (0.90, 0.0),
           ID_RECESS: (0.84, 0.0), ID_UNDER: (0.95, 0.0), ID_END: (0.85, 0.0),
           ID_WORN: (0.90, 0.0)}
FIXED = {}

# The opaque paints, sRGB. The rest of a variant's table follows from its
# paint: a gap is the back layer in the boards' shadow, painted as dark as
# LOD0's modelled gaps render, never black.
PAINT = {"dark_grey": (84, 86, 88), "red_brown": (106, 57, 45), "light_grey": (140, 141, 136)}
DEFAULT_VARIANT = "dark_grey"
GAP_K, RECESS_K = 0.18, 0.72
UNDER = (36, 34, 29)        # the shaded ground seen under the boards


def _tone(rgb, k, toward=None, t=0.0):
    """*rgb* times *k* in linear light, mixed *t* of the way *toward*."""
    lin = atlas.srgb_to_linear(np.array(rgb, np.float64)) * k
    if toward is not None:
        lin = lin * (1.0 - t) + atlas.srgb_to_linear(np.array(toward, np.float64)) * k * t
    return tuple(float(v) for v in atlas.linear_to_srgb(lin))


VARIANTS = {name: {ID_PAINT: rgb, ID_CAP: rgb, ID_GAP: _tone(rgb, GAP_K),
                   ID_RECESS: _tone(rgb, RECESS_K), ID_UNDER: UNDER,
                   ID_END: _tone(rgb, 0.55),
                   ID_WORN: _tone(rgb, 0.65, YT.WORN, 0.35)}
            for name, rgb in PAINT.items()}


def m(v):
    """Metres -> atlas pixels."""
    return v * PPM


# ================================================================== pieces
class Bay:
    """A postless bay between joint axes *pitch* apart."""

    role = "bay"

    def __init__(self, pitch):
        self.pitch = float(pitch)
        self.x0, self.x1 = -self.pitch / 2.0, self.pitch / 2.0
        self.boards = int(round(self.pitch / STEP))


class Post:
    """The square post that stands on a joint axis."""

    role = "post"
    pitch = 0.0


ROLES = {"panel": Bay(PITCH), "panel_half": Bay(HALF), "post": Post()}


def asset_name(role):
    return "%s_%s" % (FAMILY, role)


# ============================================================ layout checks
def check_layout():
    """What the numbers must keep true for the joint rule and the atlas."""
    p = SHEET.problems()
    for name, bay in ROLES.items():
        if isinstance(bay, Bay) and abs(bay.pitch / STEP - bay.boards) > EPS:
            p.append("the %s's pitch does not hold whole boards" % name)
    if not HALF_D < POST / 2.0 - 0.001:
        p.append("a bay's end leaves the post when turned")
    if not (-HALF_D < Y_FRONT and Y_RAIL[1] < HALF_D):
        p.append("the cap does not cover the boards and rails")
    if not Y_LAYER[0] < Y_BOARD < Y_RAIL[0] < Y_LAYER[1] or not Z_CAP < Z_IN < TOP:
        p.append("daylight between the back layer, the boards, the rails and the cap")
    # a sheared cap climbs over half the post's diagonal before it is inside
    if not TOP + SHEAR_MAX * POST * 0.71 < POST_TOP - BEVEL[1]:
        p.append("a sheared bay's cap reaches the post's bevel")
    if not RAILS[-1] + RAIL_W < Z_CAP - 0.02:
        p.append("the upper rail reaches the cap")
    for name in BOARD_RECTS:
        if SHEET.rects[name][0] % PAD or abs(m(STEP) - PAD) > EPS:
            p.append("%s's boards are off the mip grid" % name)
    return p


# ================================================================= painting
def _face(c, name, width, gap_mid, seed, bleed=6, tone=0.10, **kw):
    """A rect of vertical boards *width* wide at STEP, a gap centred on the
    rect's left edge if *width* is the front boards', a board if the back's."""
    x, y, w, h = SHEET.rects[name]
    gap = STEP - width
    start = gap / 2.0 if width == BOARD_W else -width / 2.0
    YT.boards(c, (x - bleed, y - bleed, w + 2 * bleed, h + 2 * bleed), ID_PAINT, width,
              gap=gap, along="v", seed=seed, phase=-bleed / PPM - start, gap_mid=gap_mid,
              tone=tone, grain=0.045, knots=0.10, crown=0.002, **kw)
    return x, y, w, h


def paint(ss=atlas.SS):
    c = atlas.Canvas(ATLAS, ss, PPM)
    YT.strips(c, SHEET, seed=60, grain=0.05, knots=0.10, tone=0.03, arris=0.002)
    b = 6
    # the street face: boards, their gaps in shadow, the space under them
    x, y, w, h = _face(c, "front", BOARD_W, ID_GAP, 11, gap_depth=0.004, gap_ao=0.55,
                       screws=(RAILS[0] + RAIL_W / 2.0 + b / PPM,
                               RAILS[1] + RAIL_W / 2.0 + b / PPM))
    c.paint(x - b, x + w + b, y - b, y + m(FOOT), ID_UNDER, 1.0, 0.55, height=0.0)
    c.mul(x - b, x + w + b, y + m(Z_CAP) - 1.0, y + h + b, 0.82, ao=0.80)
    # the back layer's face behind the boards: the same paint, less light
    x, y, w, h = SHEET.rects["layer"]
    c.paint(x - b, x + w + b, y - b, y + h + b, ID_RECESS, 1.0, 0.60, height=0.0)
    c.paint(x - b, x + w + b, y - b, y + m(FOOT), ID_UNDER, 1.0, 0.55, height=0.0)
    # the yard face: the back layer's boards over the gaps, the front boards'
    # backs between them, and the rails, which LOD0 and LOD1 cover with solids
    x, y, w, h = _face(c, "back", BACK_W, ID_RECESS, 23, gap_depth=0.006, gap_ao=0.72)
    c.paint(x - b, x + w + b, y - b, y + m(FOOT), ID_UNDER, 1.0, 0.55, height=0.0)
    for z in RAILS:
        lo, hi = y + m(z), y + m(z + RAIL_W)
        c.mul(x - b, x + w + b, lo - 3.0, lo, 0.45, ao=0.55)      # its shadow on the boards
        c.mul(x - b, x + w + b, hi, hi + 1.0, 0.86, ao=0.80)
        YT.board(c, x - b, x + w + b, lo, hi, ID_PAINT, h=0.012, soft=0.6, axes="y",
                 seed=31 + int(100 * z))
        c.mul(x - b, x + w + b, hi - 1.2, hi, 1.08)               # its lit top arris
        c.mul(x - b, x + w + b, lo, lo + 1.2, 0.84)
    c.mul(x - b, x + w + b, y + m(Z_CAP) - 1.5, y + h + b, 0.80, ao=0.78)
    # the post's sides
    for i, name in enumerate(POST_RECTS):
        x, y, w, h = SHEET.rects[name]
        YT.board(c, x - 3, x + w + 3, y - 3, y + h + 3, ID_PAINT, h=0.0,
                 shade=0.97 + 0.02 * (i % 3), seed=41 + i)
    atlas.paint_patches(c, SHEET.patches, {
        "edge": (ID_PAINT, 0.80, 0.62), "end": (ID_END, 1.0, 0.70),
        "post_top": (ID_CAP, 1.0, 1.0), "post_bevel": (ID_CAP, 1.02, 1.0)})
    YT.wear(c, 0, ATLAS, *SHEET.faces("cap")[0], (ID_CAP,), ID_WORN, amount=0.30, seed=71,
            edge=0.02)
    _weather(c)
    c.pad()
    return c


def _weather(c):
    """Moderate: a little algae and splash near the foot, the cap's paint
    faded by the sun. The faces' V is height from the ground."""
    w = weathering.Weather(c)
    paint_ids = (ID_PAINT, ID_CAP)
    w.grime(0.03)
    w.fade(paint_ids, amount=0.10, base=0.03)
    for name in BOARD_RECTS + POST_RECTS:
        x, y, rw, h = SHEET.rects[name]
        foot = y + (m(FOOT) if name in BOARD_RECTS else 0.0)
        x0, x1 = x - 6, x + rw + 6
        if name != "layer":
            w.splash(x0, x1, foot, y + m(0.6), (ID_PAINT,), amount=0.14, fall=0.10)
            w.add("G", x0, x1, foot - 2, y + m(0.55), lambda Y, X, nz, f=foot: 0.30 * np.exp(
                -np.clip(Y - f, 0, None) / m(0.09)) * nz("blotch"), (ID_PAINT,))
        if name in ("front", "back"):
            w.runs(x0, x1, y + m(0.85), y + m(Z_CAP), (ID_PAINT,), 0.05, fall=18.0)
    y0, y1 = SHEET.faces("cap")[0]
    w.add("F", 0, ATLAS, y0, y1, lambda Y, X, nz: 0.16 + 0.22 * nz("blotch"), (ID_CAP,))
    w.add("G", 0, ATLAS, y0, y1, lambda Y, X, nz: 0.07 * nz("big"), (ID_CAP,))
    for name in ("post_top", "post_bevel"):
        x, y, rw, h = SHEET.patches[name]
        w.add("F", x - 2, x + rw + 2, y - 2, y + h + 2, 0.24, (ID_CAP,))


def layout_module(role):
    """What yard_timber's export() and Prop read of an asset's atlas module,
    for the piece of *role*: every piece the same atlas under its own name."""
    return types.SimpleNamespace(ASSET=asset_name(role), SHEET=SHEET, VARIANTS=VARIANTS,
                                 DEFAULT_VARIANT=DEFAULT_VARIANT, FIXED=FIXED, SURFACE=SURFACE,
                                 CLEAN=(ID_GAP, ID_UNDER), paint=paint,
                                 check_layout=check_layout)


def export(asset_dirs):
    """The kit's albedos, ORM and normal map, into each piece's export/."""
    written = []
    for d in asset_dirs:
        name = os.path.basename(os.path.normpath(d))
        role = name[len(FAMILY) + 1:]
        if not name.startswith(FAMILY + "_") or role not in ROLES:
            raise ValueError("%s is not a %s piece (%s)" % (d, FAMILY, ", ".join(ROLES)))
        written += YT.export(layout_module(role), os.path.join(d, "export"))
    return written


# ================================================================ geometry
# Inside Blender only: closed solids, joined without a boolean by
# yard_timber.Prop, which checks each tier closed and triangulates it.
def bay_solids(K, bay, level):
    """One tier of a bay as a list of yard_timber solids."""
    has = BAY_TIERS[level]
    x0, x1 = bay.x0, bay.x1

    def front(name):
        return K.sheet.rect_uv(name, lambda co: co.x - x0, lambda co: co.z)
    # seen from the yard, x runs right to left
    back = K.sheet.rect_uv("back", lambda co: x1 - co.x, lambda co: co.z)
    if "boards" in has:
        out = [K.box(x0, x1, Y_LAYER[0], Y_LAYER[1], 0.0, Z_IN,
                     (front("layer"), "end", back, "end"), "end", "end")]
        for i in range(bay.boards):
            a = x0 + GAP / 2.0 + i * STEP
            out.append(K.box(a, a + BOARD_W, Y_FRONT, Y_BOARD, FOOT, Z_IN,
                             (front("front"), "edge", "edge", "edge"), "edge", "end"))
    elif "sheet" in has:
        # the boards' sheet and the layer behind it, one solid of an L profile
        ring = [(x0, Y_FRONT, FOOT), (x0, Y_FRONT, Z_IN), (x0, Y_LAYER[1], Z_IN),
                (x0, Y_LAYER[1], 0.0), (x0, Y_LAYER[0], 0.0), (x0, Y_LAYER[0], FOOT)]
        end = K.patch("end")
        out = [K.extrude(ring, (x1 - x0, 0.0, 0.0),
                         [front("front"), end, back, end, front("layer"), K.patch("edge")],
                         end, end)]
    else:
        out = [K.box(x0, x1, Y_FRONT, Y_LAYER[1], 0.0, Z_IN,
                     (front("front"), "end", back, "end"), "end", "end")]
    if "rails" in has:
        for i, z in enumerate(RAILS):
            y, zc = (Y_RAIL[0] + Y_RAIL[1]) / 2.0, z + RAIL_W / 2.0
            out.append(K.board("rail", (x0, y, zc), (x1, y, zc), (0, 1, 0), u=1.3 * i))
    zc = TOP - CAP_T / 2.0
    out.append(K.board("cap", (x0, 0.0, zc), (x1, 0.0, zc), (0, 0, 1),
                       u=0.0 if bay.pitch > HALF + EPS else 2.4))
    return out


def post_solids(K, level):
    """The post: a square shaft to its low bevelled top, a plain box on the
    far tiers."""
    def ring(r, z):
        return [(-r, -r, z), (r, -r, z), (r, r, z), (-r, r, z)]
    r = POST / 2.0
    # each side's U runs left to right seen from outside
    along = (lambda co: co.x + r, lambda co: co.y + r, lambda co: r - co.x, lambda co: r - co.y)
    sides = [K.sheet.rect_uv(n, u, lambda co: co.z) for n, u in zip(POST_RECTS, along)]
    foot, top, bevel = K.patch("end"), K.patch("post_top"), K.patch("post_bevel")
    if POST_BEVEL[level]:
        return [K.loft([ring(r, 0.0), ring(r, POST_TOP - BEVEL[1]), ring(r - BEVEL[0], POST_TOP)],
                       [sides, bevel], foot, top)]
    return [K.loft([ring(r, 0.0), ring(r, POST_TOP)], [sides], foot, top)]


# ==================================================================== facts
def footprint(piece):
    """The plan outline at ground level, build frame: a bay's back layer on
    LOD0, which alone reaches the ground; the post's square."""
    if isinstance(piece, Post):
        x0, x1, y0, y1 = -POST / 2.0, POST / 2.0, -POST / 2.0, POST / 2.0
    else:
        x0, x1, y0, y1 = piece.x0, piece.x1, Y_LAYER[0], Y_LAYER[1]
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def line(piece):
    """The sidecar's line (scripts/model_facts.py, LINE_KEYS). The post is
    square: post_diameter_m is its side, its plan size along the line."""
    if isinstance(piece, Post):
        return {"role": "post", "pitch_m": 0.0, "joints_x": [0.0], "joint_rule": "post",
                "post_diameter_m": POST, "scale_x": [1.0, 1.0], "shear_max": 0.0}
    return {"role": "bay", "pitch_m": piece.pitch, "joints_x": [piece.x0, piece.x1],
            "joint_rule": "post", "post_diameter_m": POST, "scale_x": list(SCALE_X),
            "shear_max": SHEAR_MAX}


# ==================================================================== asset
def piece_prop(here, role):
    """The yard_timber.Prop that builds the piece of *role* (ROLES), all four
    tiers, its pivot authored at the origin."""
    piece = ROLES[role]

    def parts(level):
        return (post_solids(P.kit, level) if isinstance(piece, Post)
                else bay_solids(P.kit, piece, level))
    P = YT.Prop(here, layout_module(role), parts, footprint(piece), levels=(0, 1, 2, 3),
                pivot=(0.0, 0.0, 0.0))
    return P


def piece_asset(here, role):
    """(Asset, build_all, facts) for the piece of *role*, as verkkoaita's."""
    P = piece_prop(here, role)
    return P.asset, P.build_all, (lambda: dict(P.facts(), line=line(ROLES[role])))


if __name__ == "__main__":
    if len(sys.argv) > 2 and sys.argv[1] == "export":
        for path in export(sys.argv[2:]):
            print(path)
    elif sys.argv[1:] == ["check"]:
        print(check_layout() or "layout ok: %d of %d rows" % (SHEET.used, SHEET.size))
    else:
        print(__doc__)
