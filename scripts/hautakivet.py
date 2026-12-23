# SPDX-License-Identifier: GPL-3.0-or-later

"""The graves of props/cemetery/: their shared atlas, the stones, crosses and
plantings, and the four tiers, layout checks and facts of every piece. Each
piece's build.py names its piece:

    PIECE = "hautarivi_1"
    BUILD, build_all, facts = hautakivet.piece_asset(HERE, PIECE)

A Finnish churchyard's lawn graves of about 1900 to today: mostly low granite
stones, wider than high or nearly so, polished on the face and cut or split on
the rest, on a low base stone; between them older uprights standing straight
in the lawn, a stone cross and an iron one. Before each stone a small bed.

    hautarivi_1 .. _3     five mixed graves, GRAVE metres apart
    hautarivi_uurna       five urn graves, URN metres apart
    hautakivi_matala, hautakivi_pysty, hautakivi_uurna, hautaristi_rauta
                          one grave each, of the same types

Two steps rebuild the family. The atlas (system Python with scipy and
Pillow), one for all, written into each piece's export/ under its name:

    python3 scripts/hautakivet.py export props/cemetery/{hautarivi,hautakivi,hautaristi}_*

then each piece in Blender, which only reads the PNGs:

    blender --background --python props/cemetery/<piece>/build.py

Frame (build frame): metres, Z up, the stones' faces toward -Y, a row along
X. The authoring origin is the row's middle on the line of the base stones'
front edges; the asset is pivoted on LOD0's plan centre. A row's ends lie the
same distance from its middle, so rows laid at their pitch (five graves)
continue each other. Nothing is under the ground.

The tiers. Every solid is closed and runs a few millimetres into its
neighbour. A stone is a front outline stitched to a back outline, which may
have fewer corners:

    LOD0  the outline on both faces, base stone, bed and its plants
    LOD1  the outline on the front, a plain back, the base stone painted on
          the stone's foot, the bed four triangles rising to the stone
    LOD2  the front and the top, the back falling from the top's rear edge to
          the front's foot: eight triangles for a plain stone, its top whole
    LOD3  as LOD2, every outline four corners, beds of plain green gone

A single stone keeps LOD0's stone on LOD1 and is one step finer after it.

A bar of four triangles (sliver()) is the tetrahedron on a box's alternate
corners: from the front, the side and above it covers the box's outline.

The sheet, the solids' container and the asset are scripts/yard_timber.py's.
Imports numpy alone at the top, so Blender's Python can read the layout.
"""

import math
import os
import sys
import types
from collections import namedtuple

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import atlas  # noqa: E402
import weathering  # noqa: E402
import yard_timber as YT  # noqa: E402

GRAVE, URN = 1.20, 0.90     # grave widths: a row's placement pitch is five
ROW_Y = (-0.44, 0.30)       # the mixed rows' common plan depth, so that rows on
                            # one line of pivots keep one line of stones; their
                            # cell is 6.0 x 2.5 m, a strip of path included
BASE_H = 0.12               # the base stone's height
LEDGE = 0.05                # its margin round the stone, 0.10 m wider in all
SINK = 0.004                # how far a solid runs into its neighbour
RIM = 0.020                 # the slope of a bed's soil edge, in plan
SOIL = 0.022                # the bed's height at that edge

# --------------------------------------------------------------- materials
# granites: a polished or honed face (P) and cut or split sides (R)
GREY_P, GREY_R, BLACK_P, BLACK_R, RED_P, RED_R, DARK_P, DARK_R, OLD, NAT = range(1, 11)
LICHEN, OCHRE, GILT, CUT, IRON, RUSTY = range(11, 17)
EARTH, LEAF, LEAF_D, LEAF_G, PINK, CRIMSON, WHITE, YELLOW = range(20, 28)
GRANITE = {"grey": (GREY_P, GREY_R), "black": (BLACK_P, BLACK_R), "red": (RED_P, RED_R),
           "dark": (DARK_P, DARK_R), "old": (OLD, OLD), "nat": (NAT, NAT)}

COLOURS = {
    GREY_P: (131, 130, 127), GREY_R: (150, 148, 142), BLACK_P: (47, 48, 51),
    BLACK_R: (88, 88, 87), RED_P: (110, 75, 68), RED_R: (131, 104, 96),
    DARK_P: (86, 90, 90), DARK_R: (113, 115, 112), OLD: (134, 130, 121), NAT: (124, 115, 105),
    LICHEN: (158, 159, 143), OCHRE: (142, 130, 90), GILT: (138, 122, 92), CUT: (92, 90, 86),
    IRON: (44, 44, 45), RUSTY: (92, 62, 46),
    EARTH: (62, 50, 40), LEAF: (74, 92, 52), LEAF_D: (46, 64, 41), LEAF_G: (112, 122, 104),
    PINK: (158, 100, 122), CRIMSON: (146, 52, 50), WHITE: (196, 193, 180),
    YELLOW: (186, 154, 74)}
SURFACE = {GREY_P: (0.34, 0.0), BLACK_P: (0.22, 0.0), RED_P: (0.30, 0.0), DARK_P: (0.32, 0.0),
           GREY_R: (0.82, 0.0), BLACK_R: (0.78, 0.0), RED_R: (0.82, 0.0), DARK_R: (0.82, 0.0),
           OLD: (0.84, 0.0), NAT: (0.88, 0.0), LICHEN: (0.95, 0.0), OCHRE: (0.95, 0.0),
           GILT: (0.50, 0.0), CUT: (0.75, 0.0), IRON: (0.62, 0.0), RUSTY: (0.85, 0.0),
           EARTH: (0.96, 0.0), LEAF: (0.78, 0.0), LEAF_D: (0.80, 0.0), LEAF_G: (0.86, 0.0),
           PINK: (0.82, 0.0), CRIMSON: (0.78, 0.0), WHITE: (0.80, 0.0), YELLOW: (0.80, 0.0)}
VARIANTS = {"mixed_granite": COLOURS}
DEFAULT_VARIANT = "mixed_granite"

# ------------------------------------------------------------- the outlines
# The front outline over the stone's foot, as shares of its width (-0.5..0.5)
# and height, right side upward and back along the top to the left; one per
# tier: LOD0, LOD1, LOD2, LOD3.
FLAT = [(0.5, 1.0), (-0.5, 1.0)]
PEAK = [(0.5, 0.93), (0.0, 1.0), (-0.5, 0.93)]
ARCH = [(0.5, 0.88), (0.24, 1.0), (-0.24, 1.0), (-0.5, 0.88)]
ARCH5 = [(0.5, 0.89), (0.0, 1.03), (-0.5, 0.89)]
SADDLE = [(0.5, 0.89), (0.36, 0.91), (0.19, 1.0), (-0.19, 1.0), (-0.36, 0.91), (-0.5, 0.89)]
SHED = [(0.5, 0.80), (-0.08, 1.0), (-0.5, 1.0)]
SPLIT = [(0.495, 0.55), (0.47, 0.93), (0.20, 0.965), (-0.14, 1.0), (-0.485, 0.94),
         (-0.5, 0.42)]
SPLIT5 = [(0.475, 0.94), (-0.14, 1.0), (-0.49, 0.95)]
TAPER = [(0.42, 0.90), (0.20, 1.0), (-0.20, 1.0), (-0.42, 0.90)]
TAPER5 = [(0.42, 0.91), (0.0, 1.03), (-0.42, 0.91)]
GABLE = [(0.40, 0.92), (0.0, 1.0), (-0.40, 0.92)]
BOULDER = [(0.50, 0.42), (0.36, 0.84), (0.06, 1.0), (-0.30, 0.92), (-0.50, 0.46)]
BOULDER6 = [(0.49, 0.50), (0.28, 0.91), (-0.17, 0.98), (-0.49, 0.54)]
BOULDER5 = [(0.45, 0.72), (0.0, 1.0), (-0.44, 0.76)]
# four corners for a row's last tier, their top at the outline's mean height
ARCH4, PEAK4 = [(0.5, 0.96), (-0.5, 0.96)], [(0.5, 0.97), (-0.5, 0.97)]
SHED4 = [(0.5, 0.87), (-0.5, 1.0)]
TAPER4, GABLE4 = [(0.42, 0.98), (-0.42, 0.98)], [(0.40, 0.97), (-0.40, 0.97)]
BOULDER4 = [(0.36, 0.90), (-0.40, 0.90)]

OUTLINES = {"flat": (FLAT,) * 4, "peak": (PEAK, PEAK, PEAK4, PEAK4),
            "arch": (ARCH, ARCH, ARCH5, ARCH4), "saddle": (SADDLE, ARCH, ARCH5, ARCH4),
            "shed": (SHED, SHED, SHED4, SHED4), "split": (SPLIT, SPLIT5, PEAK4, PEAK4),
            "taper": (TAPER, TAPER, TAPER5, TAPER4), "gable": (GABLE, GABLE, GABLE4, GABLE4),
            "boulder": (BOULDER, BOULDER6, BOULDER5, BOULDER4)}
# A stone alone changes tier at a few metres, where a row does at tens: its
# LOD1 keeps LOD0's stone, its LOD2 is a row's LOD1 and its LOD3 a row's LOD2.
ALONE = (0, 0, 1, 2)

# A stone type: width, height over its base, depth, outline, granite, whether
# it has a base stone, how much of its depth the top keeps, its face's rim
# (metres of split edge left round the polish), and its inscription: columns,
# the first line's height over the foot as a share, lines per column, and a
# small plain cross ("top" or "side") or None.
Stone = namedtuple("Stone", "w h d outline granite base keep rim ink")
STONES = {
    "matala_harmaa": Stone(0.86, 0.56, 0.16, "flat", "grey", True, 1.0, 0.020, (2, 0.72, 3, None)),
    "matala_musta": Stone(0.92, 0.62, 0.15, "arch", "black", True, 1.0, 0.0, (2, 0.66, 3, "top")),
    "matala_puna": Stone(0.82, 0.64, 0.16, "peak", "red", True, 1.0, 0.0, (1, 0.74, 4, None)),
    "lohko_tumma": Stone(0.90, 0.68, 0.19, "split", "dark", True, 0.9, 0.055, (2, 0.66, 3, None)),
    "keski_musta": Stone(0.64, 0.76, 0.15, "shed", "black", True, 1.0, 0.0, (1, 0.62, 4, "side")),
    "keski_puna": Stone(0.62, 0.86, 0.16, "saddle", "red", False, 1.0, 0.0, (1, 0.72, 4, None)),
    "keski_harmaa": Stone(0.60, 0.82, 0.17, "arch", "grey", False, 1.0, 0.018, (1, 0.70, 4, "top")),
    "pysty_vanha": Stone(0.60, 1.26, 0.24, "taper", "old", False, 0.75, 0.0, (1, 0.74, 5, "top")),
    "pysty_tumma": Stone(0.52, 1.42, 0.22, "gable", "dark", False, 0.75, 0.0, (1, 0.76, 6, "top")),
    "luonnonkivi": Stone(0.78, 0.66, 0.30, "boulder", "nat", False, 0.55, 0.0, (1, 0.60, 2, None)),
    "uurna_musta": Stone(0.52, 0.42, 0.13, "arch", "black", True, 1.0, 0.0, (1, 0.66, 3, None)),
    "uurna_harmaa": Stone(0.48, 0.48, 0.14, "flat", "grey", True, 1.0, 0.018, (1, 0.72, 3, "side")),
    "uurna_luonto": Stone(0.54, 0.46, 0.22, "boulder", "nat", False, 0.55, 0.0, (1, 0.58, 2, None)),
    "uurna_puna": Stone(0.50, 0.46, 0.14, "peak", "red", True, 1.0, 0.0, (1, 0.70, 3, None)),
}
# The lying urn stone: its written face slopes from FRONT_H up to its back.
LYING = {"w": 0.52, "d": 0.42, "front": 0.12, "back": 0.26, "granite": "dark"}
# The stone cross on its block, and the iron one: overall heights and widths,
# the bars' width and depth, the arm's middle.
STONE_CROSS = {"w": 0.54, "top": 1.30, "bar": 0.150, "d": 0.13, "arm": 0.98,
               "block": (0.46, 0.27, 0.30)}
IRON_CROSS = {"w": 0.58, "top": 1.24, "bar": 0.050, "d": 0.028, "arm": 0.93,
              "block": (0.36, 0.20, 0.30)}

# ---------------------------------------------------------------- the beds
# Their pictures, seen from above, front edge at the bottom; the plants that
# stand up from LOD0's soil as (x share, y share, half width, half depth as
# shares of the bed, height, sides, rings).
BEDS = {
    "kanerva": [(-0.29, 0.03, 0.20, 0.44, 0.13, 5, 1), (0.07, 0.0, 0.20, 0.45, 0.10, 5, 1),
                (0.34, 0.04, 0.15, 0.42, 0.12, 5, 1)],
    "maanpeite": [(0.0, 0.0, 0.49, 0.48, 0.09, 6, 2)],
    "begonia": [(0.0, 0.0, 0.48, 0.45, 0.10, 5, 2)],
    "hopea": [(-0.24, 0.0, 0.25, 0.46, 0.11, 5, 1), (0.25, 0.02, 0.24, 0.44, 0.09, 5, 1)],
    "havu": [(-0.26, 0.04, 0.23, 0.45, 0.19, 5, 2), (0.25, 0.0, 0.24, 0.46, 0.14, 5, 1)],
}
BED_SIZE = (1.04, 0.44)
APEX = 0.10                 # a single grave's LOD1 bed, a low hip

# --------------------------------------------------------------- the pieces
# A grave: what stands on it, its bed (picture, width or None for the base
# stone's, depth), its shift from the grave's middle (an end grave's is set by
# the row), its face's distance behind the base stones' line, height scale.
Grave = namedtuple("Grave", "kind bed bed_w bed_d dx y scale")


def G(kind, bed, bed_d=0.42, bed_w=None, dx=0.0, y=0.0, scale=1.0):
    return Grave(kind, bed, bed_w, bed_d, dx, y, scale)


ROWS = {
    "hautarivi_1": (GRAVE, [
        G("matala_musta", "kanerva", 0.44),
        G("pysty_vanha", "maanpeite", 0.40, 0.78, dx=0.04, y=0.02),
        G("matala_harmaa", "begonia", 0.40, dx=-0.03, y=0.01, scale=0.97),
        G("keski_puna", "havu", 0.38, 0.76, dx=-0.02),
        G("lohko_tumma", "hopea", 0.42, y=0.01)]),
    "hautarivi_2": (GRAVE, [
        G("matala_puna", "maanpeite", 0.42, y=0.01),
        G("keski_musta", "begonia", 0.44, dx=0.02),
        G("risti_kivi", "hopea", 0.36, 0.76, dx=-0.04, y=0.02),
        G("luonnonkivi", "maanpeite", 0.34, 0.86, dx=0.02),
        G("matala_harmaa", "kanerva", 0.42, y=0.015, scale=1.05)]),
    "hautarivi_3": (GRAVE, [
        G("keski_harmaa", "hopea", 0.40, 0.76, y=0.015),
        G("matala_musta", "begonia", 0.42, dx=-0.02, scale=0.94),
        G("risti_rauta", "maanpeite", 0.38, 0.74, dx=0.05, y=0.03),
        G("matala_puna", "kanerva", 0.48, y=0.04, scale=1.06),
        G("pysty_tumma", "havu", 0.40, 0.74, y=0.02)]),
    "hautarivi_uurna": (URN, [
        G("uurna_musta", "begonia", 0.32),
        G("uurna_luonto", "maanpeite", 0.28, 0.62, dx=0.02, y=0.01),
        G("makaava", "hopea", 0.26, 0.60, dx=-0.02),
        G("uurna_puna", "havu", 0.30, dx=0.01, y=0.01),
        G("uurna_harmaa", "kanerva", 0.32, y=0.005, scale=1.03)]),
    "hautakivi_matala": (GRAVE, [G("matala_musta", "kanerva", 0.44)]),
    "hautakivi_pysty": (GRAVE, [G("pysty_vanha", "maanpeite", 0.40, 0.78)]),
    "hautakivi_uurna": (URN, [G("uurna_harmaa", "begonia", 0.32)]),
    "hautaristi_rauta": (GRAVE, [G("risti_rauta", "maanpeite", 0.38, 0.74)]),
}
# The graves of a row that give up their beds at LOD3: plain greenery on a
# lawn, never the row's foremost bed nor an end one.
NO_BED_LOD3 = {"hautarivi_1": (1, 3), "hautarivi_2": (3,), "hautarivi_3": (2,),
               "hautarivi_uurna": (1,)}

# --------------------------------------------------------------- the atlas
ATLAS = 512
# 96 texels/m, not the catalog's 64: a stone's face is under a metre wide and
# is passed at arm's length; at 64 its inscription is two rows of blots.
PPM = 96.0
PAD = 7
BACK = (0.62, 0.90)         # a granite's cut face, for backs, sides and tops
SHEET = YT.Sheet(
    strips={},
    rects=dict({"f_" + k: (s.w, s.h + (BASE_H if s.base else 0.0)) for k, s in STONES.items()},
               f_makaava=(LYING["w"], 0.46), iron=(0.30, 0.30),
               **{"b_" + g: BACK for g in GRANITE}, **{"bed_" + b: BED_SIZE for b in BEDS}),
    patches=(), size=ATLAS, ppm=PPM, gap=PAD)


def m(v):
    """Metres -> atlas pixels."""
    return v * PPM


# =========================================================== the plan of a row
def base_h(kind):
    s = STONES.get(kind)
    return BASE_H if s and s.base else 0.0


def plan(kind, scale=1.0):
    """(width, depth, front edge) of what stands on the ground, base stone
    included, the front edge measured from the base stones' line."""
    if kind == "makaava":
        return LYING["w"], LYING["d"], 0.0
    if kind in ("risti_kivi", "risti_rauta"):
        w, d, _ = (STONE_CROSS if kind == "risti_kivi" else IRON_CROSS)["block"]
        return w, d, 0.0
    s = STONES[kind]
    return (s.w + 2 * LEDGE, s.d + 2 * LEDGE, 0.0) if s.base else (s.w, s.d, 0.0)


Place = namedtuple("Place", "grave x y w d bed")


def places(piece):
    """Every grave of *piece* set out: its middle x, its front edge y, the
    ground plan's width and depth, and the bed as (x0, x1, y0, y1). The end
    graves are shifted until the row's two ends lie equally far out."""
    pitch, graves = ROWS[piece]
    n = len(graves)
    sizes = [plan(g.kind, g.scale) for g in graves]
    beds = [max(g.bed_w or 0.0, s[0] + 0.02) for g, s in zip(graves, sizes)]
    mid = (n - 1) / 2.0
    end = mid * pitch + (beds[0] + beds[-1]) / 4.0
    out = []
    for i, (g, (w, d, _), bw) in enumerate(zip(graves, sizes, beds)):
        x = (i - mid) * pitch + g.dx
        if n > 1 and i in (0, n - 1):
            x = -end + bw / 2.0 if i == 0 else end - bw / 2.0
        elif n == 1:
            x = 0.0
        out.append(Place(g, x, g.y, w, d, (x - bw / 2.0, x + bw / 2.0,
                                           g.y - g.bed_d, g.y + SINK)))
    return out


def extent(piece):
    """The plan bounds (x0, x1, y0, y1) every tier must fill."""
    ps = places(piece)
    return (min(p.bed[0] for p in ps), max(p.bed[1] for p in ps),
            min(p.bed[2] for p in ps), max(p.y + p.d for p in ps))


def check_layout():
    p = SHEET.problems()
    for name, (pitch, graves) in ROWS.items():
        ps = places(name)
        x0, x1, y0, y1 = extent(name)
        if abs(x0 + x1) > 1e-6:
            p.append("%s is off its middle" % name)
        if x1 > pitch * len(graves) / 2.0:
            p.append("%s reaches past half its pitch" % name)
        for a, b in zip(ps, ps[1:]):
            gap = b.bed[0] - a.bed[1]
            if gap < 0.10:
                p.append("%s: %s and %s stand %.2f m apart"
                         % (name, a.grave.kind, b.grave.kind, gap))
        if pitch == GRAVE and len(graves) > 1 and max(
                abs(y0 - ROW_Y[0]), abs(y1 - ROW_Y[1])) > 1e-6:
            p.append("%s: its plan runs %.3f..%.3f, not ROW_Y" % (name, y0, y1))
        for skip in NO_BED_LOD3.get(name, ()):
            if ps[skip].bed[2] <= y0 + 1e-6 or skip in (0, len(ps) - 1):
                p.append("%s loses the bed that sets its bounds" % name)
        for q in ps:
            s = STONES.get(q.grave.kind)
            if s and base_h(q.grave.kind) + s.h * q.grave.scale > 1.5:
                p.append("%s: %s is over 1.5 m" % (name, q.grave.kind))
    return p


# ================================================================= painting
class Painter:
    """The atlas's artwork on one canvas."""

    def __init__(self, ss):
        self.c = c = atlas.Canvas(ATLAS, ss, PPM)
        self.fine = atlas.noise(c, 3, 0.42)         # crystals of about a centimetre
        self.grain = atlas.noise(c, 4, 1.1)
        self.cloud = atlas.noise(c, 5, 9.0)
        self.rock = atlas.noise(c, 6, 2.6)
        self.spots = atlas.noise(c, 7, 0.95)
        self.colony = atlas.noise(c, 8, 7.0)
        self.leaf = atlas.noise(c, 9, 0.55)
        self.tuft = atlas.noise(c, 10, 1.6)

    def granite(self, x0, x1, y0, y1, mid, polished, where=None):
        """Crystalline granite over a rect: fine for the dark stones, coarser
        and flecked for the red and the grey; a cut face is uneven."""
        c = self.c
        sl = c.sl(x0, x1, y0, y1)
        f, g, k = self.fine[sl], self.grain[sl], self.cloud[sl]
        a, b, fleck = {BLACK_P: (0.05, 0.03, 0.0), BLACK_R: (0.07, 0.06, 0.0),
                       DARK_P: (0.07, 0.03, 0.15), DARK_R: (0.08, 0.04, 0.12),
                       RED_P: (0.11, 0.045, 0.34), RED_R: (0.10, 0.045, 0.26)
                       }.get(mid, (0.09, 0.035, 0.30))
        s = 1.0 + a * f + b * g + 0.02 * k
        s = s * (1.0 - fleck * atlas.smoothstep(1.2, 1.9, self.fine[sl] - 0.35 * g))
        hgt = 0.0 if polished else 0.0011 * self.rock[sl] + 0.0007 * g
        hit = np.ones(s.shape, bool) if where is None else where
        c.mid[sl][hit] = mid
        c.shade[sl][hit] = np.clip(s, 0.4, 1.5).astype(np.float32)[hit]
        c.ao[sl][hit] = 1.0
        c.height[sl][hit] = np.broadcast_to(np.asarray(hgt, np.float32), s.shape)[hit]

    def lichen(self, x0, x1, y0, y1, ids, amount, top=0.0):
        """Crusts of pale lichen, a few ochre ones, in colonies over *ids*;
        *top* gathers them toward the rect's upper edge."""
        c = self.c
        sy, sx, Y, _ = c.field(x0, x1, y0, y1)
        t = (Y - y0) / max(y1 - y0, 1e-6)
        n = self.spots[sy, sx] + 0.7 * self.colony[sy, sx] + top * (t - 0.5)
        hit = (n > 2.9 - 1.6 * amount) & np.isin(c.mid[sy, sx], ids)
        c.mid[sy, sx][hit] = np.where(self.cloud[sy, sx] > 1.1, OCHRE, LICHEN)[hit]
        c.shade[sy, sx][hit] = (0.96 + 0.10 * self.fine[sy, sx])[hit]

    def outline_distance(self, X, Y, pts):
        """Pixels from each sample to the nearest edge of the closed ring."""
        d = np.full(X.shape, np.inf, np.float32)
        for (ax, ay), (bx, by) in zip(pts, pts[1:] + pts[:1]):
            dx, dy = bx - ax, by - ay
            t = np.clip(((X - ax) * dx + (Y - ay) * dy) / (dx * dx + dy * dy), 0.0, 1.0)
            d = np.minimum(d, np.hypot(X - ax - t * dx, Y - ay - t * dy))
        return d

    def marks(self, x0, x1, y, h, mid, seed, weight, words):
        """One line of an inscription as uneven upright cuts in *words*
        groups: the rhythm of writing, and no letter."""
        rng = np.random.RandomState(seed)
        share = rng.uniform(0.7, 1.3, words)
        space = 0.9 * h
        run = (x1 - x0 - space * (words - 1)) * share / share.sum()
        x = x0
        for r in run:
            u = x + 0.25 * h
            while u < x + r - 0.2 * h:
                lo, hi = rng.uniform(0.0, 0.25), rng.uniform(0.75, 1.0)
                lean = rng.uniform(-0.16, 0.16) * h
                self.c.stroke((u, y + lo * h), (u + lean, y + hi * h), weight, mid,
                              shade=rng.uniform(0.82, 1.05), height=-0.0015)
                u += rng.uniform(0.34, 0.62) * h
            x += r + space

    def cross(self, x, y, h, mid, weight):
        """A small plain Latin cross cut into the face, its foot at (x, y)."""
        self.c.stroke((x, y), (x, y + h), weight, mid, shade=1.0, height=-0.0015)
        self.c.stroke((x - 0.30 * h, y + 0.66 * h), (x + 0.30 * h, y + 0.66 * h), weight, mid,
                      shade=1.0, height=-0.0015)

    def inscription(self, x, y, w, h, ink, mid, seed):
        """Names and years as marks, in one or two columns, the rect being
        the stone's face over its foot."""
        cols, top, lines, cross = ink
        big, small = m(0.050 if w > m(0.55) else 0.040), m(0.030 if w > m(0.55) else 0.025)
        cx = x + w / 2.0
        yt = y + top * h
        if cross == "top":
            self.cross(cx, yt + 0.6 * big, 1.9 * big, mid, 1.1)
        if cols == 2:                                # the family's name over both
            self.marks(cx - 0.21 * w, cx + 0.21 * w, yt - big, big, mid, seed, 1.15, 1)
            yt -= 2.0 * big
            for k in (-1, 1):
                for i in range(lines - 1):
                    half = 0.15 * w * (1.0 if i == 0 else 0.78)
                    q = cx + k * 0.235 * w
                    self.marks(q - half, q + half, yt - small - i * 1.75 * small, small, mid,
                               seed + 7 * i + k + 2, 0.75, 2)
            return
        shift = 0.0
        if cross == "side":
            self.cross(x + 0.17 * w, yt - 1.9 * big, 2.1 * big, mid, 1.1)
            shift = 0.09 * w
        for i in range(lines):
            tall = big if i == 0 else small
            half = w * (0.27 if i == 0 else (0.24, 0.17)[i % 2])
            self.marks(cx + shift - half, cx + shift + half, yt - tall, tall, mid, seed + 5 * i,
                       1.15 if i == 0 else 0.75, 1 if i == 0 else 2)
            yt -= tall + (0.95 * big if i == 0 else 0.75 * small)

    def face(self, name, seed):
        """A stone's front: its base stone's front below, its split rim, the
        inscription, the outline's soft arris."""
        c, s = self.c, STONES[name]
        x, y, w, h = SHEET.rects["f_" + name]
        w, h = m(s.w), m(s.h + (BASE_H if s.base else 0.0))
        b = 3
        front, rough = GRANITE[s.granite]
        foot = y + (m(BASE_H) if s.base else 0.0)
        self.granite(x - b, x + w + b, y - b, y + h + b, front, front != rough)
        ring = [(x - b if u < 0 else x + w + b, y - 9) for u in (-1, 1)]
        ring += [(x + (u + 0.5) * w, foot + v * m(s.h)) for u, v in OUTLINES[s.outline][0]]
        sy, sx, Y, X = c.field(x - b, x + w + b, foot, y + h + b)
        d = self.outline_distance(X, Y, ring)
        if s.rim:
            edge = d < m(s.rim) * (1.0 + 0.35 * self.rock[sy, sx])
            self.granite(x - b, x + w + b, foot, y + h + b, rough, False, edge)
            c.height[sy, sx][edge] -= 0.003
        else:
            c.height[sy, sx] -= (0.002 * np.clip(1.0 - d / 1.4, 0.0, 1.0)).astype(np.float32)
        ink = CUT if s.granite in ("grey", "old", "nat") else GILT
        self.inscription(x, foot, w, m(s.h), s.ink, ink, seed)
        if s.base:
            self.granite(x - b, x + w + b, y - b, foot, rough, False)
            c.mul(x - b, x + w + b, y - b, foot, 0.94)
            c.mul(x - b, x + w + b, foot - 0.4, foot + 0.9, 0.62, ao=0.65)
        if s.granite in ("old", "nat"):
            self.lichen(x - b, x + w + b, y - b, y + h + b, (front, CUT),
                        0.62 if s.granite == "old" else 0.45, top=1.6)

    def back(self, g):
        """A granite's cut face, foot to top."""
        x, y, w, h = SHEET.rects["b_" + g]
        rough = GRANITE[g][1]
        self.granite(x - 3, x + w + 3, y - 3, y + h + 3, rough, False)
        amount = {"old": 0.62, "nat": 0.45, "black": 0.16, "red": 0.22}.get(g, 0.30)
        self.lichen(x - 3, x + w + 3, y - 3, y + h + 3, (rough,), amount, top=1.6)

    def lying(self):
        x, y, w, h = SHEET.rects["f_makaava"]
        front, rough = GRANITE[LYING["granite"]]
        self.granite(x - 3, x + w + 3, y - 3, y + h + 3, front, True)
        for x0, x1, y0, y1 in ((x - 3, x + 1.3, y - 3, y + h + 3), (x - 3, x + w + 3, y - 3, y + 1.3),
                               (x + w - 1.3, x + w + 3, y - 3, y + h + 3),
                               (x - 3, x + w + 3, y + h - 1.3, y + h + 3)):
            self.granite(x0, x1, y0, y1, rough, False)
        self.inscription(x, y, w, h, (1, 0.72, 3, None), GILT, 91)

    def iron(self):
        """Wrought iron under old black paint, rusting where water stands."""
        c = self.c
        x, y, w, h = SHEET.rects["iron"]
        sl = c.sl(x - 3, x + w + 3, y - 3, y + h + 3)
        c.mid[sl] = np.where(self.spots[sl] + 0.4 * self.colony[sl] > 1.75, RUSTY, IRON)
        c.shade[sl] = 1.0 + 0.10 * self.grain[sl]
        c.height[sl] = 0.0006 * self.grain[sl]

    # ------------------------------------------------------------ the beds
    def bed(self, name, seed):
        """One bed from above: dark soil at its edge, foliage, flowers. Each
        plant's picture lies where BEDS stands it."""
        c = self.c
        x, y, w, h = SHEET.rects["bed_" + name]
        sy, sx, Y, X = c.field(x - 3, x + w + 3, y - 3, y + h + 3)
        lf, tf, fine = self.leaf[sy, sx], self.tuft[sy, sx], self.fine[sy, sx]
        c.mid[sy, sx] = EARTH
        c.shade[sy, sx] = (1.0 + 0.13 * lf + 0.10 * tf).astype(np.float32)
        c.height[sy, sx] = (0.003 * tf).astype(np.float32)
        rng = np.random.RandomState(seed)
        greens = {"kanerva": (LEAF_D, LEAF), "maanpeite": (LEAF, LEAF_D), "begonia": (LEAF, LEAF_D),
                  "hopea": (LEAF_G, LEAF), "havu": (LEAF_D, LEAF_D)}[name]
        blooms = {"kanerva": (PINK, 58, 0.95), "maanpeite": (WHITE, 7, 0.85),
                  "begonia": (CRIMSON, 34, 1.35), "hopea": (WHITE, 26, 1.25),
                  "havu": (YELLOW, 0, 1.2)}[name]
        for i, (px, py, rx, ry, *_rest) in enumerate(BEDS[name]):
            cx, cy = x + (0.5 + px) * w, y + (0.5 + py) * h
            r = np.hypot((X - cx) / (rx * w), (Y - cy) / (ry * h))
            hit = r + 0.07 * tf + 0.04 * lf < 1.0
            pick = np.where(tf + 0.6 * lf > 0.55, greens[1], greens[0])
            c.mid[sy, sx][hit] = pick[hit]
            c.shade[sy, sx][hit] = np.clip(1.0 + 0.26 * lf + 0.14 * fine, 0.40, 1.7)[hit]
            c.height[sy, sx][hit] = (0.010 + 0.004 * lf)[hit]
            c.ao[sy, sx][hit] = np.clip(1.0 - 0.45 * atlas.smoothstep(0.75, 1.0, r), 0, 1)[hit]
            n = int(round(blooms[1] * rx / 0.42 * (1.0 if len(BEDS[name]) == 1 else 1.4)))
            for _ in range(n):
                a, q = rng.uniform(0, 2 * math.pi), 0.88 * math.sqrt(rng.uniform())
                fx, fy = cx + q * rx * w * math.cos(a), cy + q * ry * h * math.sin(a)
                c.disc(fx, fy, blooms[2] * rng.uniform(0.75, 1.2), blooms[0],
                       shade=rng.uniform(0.80, 1.12), height=0.016)

    def weather(self):
        """Moderate: splash and a green film at the foot, rain runs under the
        tops, a little of both on the cut faces; polished faces stay clean."""
        w = weathering.Weather(self.c, clean=(GILT, PINK, CRIMSON, WHITE, YELLOW, LEAF, LEAF_D,
                                              LEAF_G, EARTH))
        rough = (GREY_R, BLACK_R, RED_R, DARK_R, OLD, NAT)
        w.grime(0.03)
        for name, (x, y, rw, h) in SHEET.rects.items():
            if name[:2] not in ("f_", "b_"):
                continue
            x0, x1 = x - 3, x + rw + 3
            old = name in ("f_pysty_vanha", "f_luonnonkivi", "f_uurna_luonto", "b_old", "b_nat")
            w.splash(x0, x1, y, y + m(0.30), None, amount=0.16, fall=0.07, specks=0.10,
                     speck_fall=0.10)
            w.add("G", x0, x1, y - 3, y + m(0.45), lambda Y, X, nz, y=y, k=0.42 if old else 0.26:
                  k * np.exp(-np.clip(Y - y, 0, None) / m(0.09)) * (0.35 + 0.65 * nz("blotch")),
                  rough)
            w.runs(x0, x1, y, y + h, rough, 0.20 if old else 0.10, fall=m(0.30))
            if name[:2] == "b_":
                w.add("G", x0, x1, y + h - m(0.22), y + h + 3,
                      lambda Y, X, nz: 0.12 * nz("blotch"), rough)
        return w


def paint(ss=atlas.SS):
    P = Painter(ss)
    for i, name in enumerate(STONES):
        P.face(name, 300 + 23 * i)
    for g in GRANITE:
        P.back(g)
    P.lying()
    P.iron()
    for i, name in enumerate(BEDS):
        P.bed(name, 700 + i)
    P.weather()
    P.c.pad()
    return P.c


def layout_module(piece):
    """What yard_timber's export() and Prop read of an asset's atlas module,
    for *piece*: every piece the same atlas under its own name."""
    return types.SimpleNamespace(
        ASSET=piece, SHEET=SHEET, VARIANTS=VARIANTS, DEFAULT_VARIANT=DEFAULT_VARIANT, FIXED={},
        SURFACE=SURFACE, CLEAN=(GREY_P, BLACK_P, RED_P, DARK_P, GILT, LEAF, LEAF_D, LEAF_G, PINK,
                                CRIMSON, WHITE, YELLOW, EARTH),
        paint=paint, check_layout=check_layout)


def export(asset_dirs):
    """The family's albedo, ORM and normal map, into each piece's export/."""
    written, first = [], None
    for d in asset_dirs:
        piece = os.path.basename(os.path.normpath(d))
        if piece not in ROWS:
            raise ValueError("%s is not one of %s" % (d, ", ".join(ROWS)))
        out = os.path.join(d, "export")
        if first is None:                       # painted once, then copied
            first = YT.export(layout_module(piece), out)
            written, name = list(first), piece
            continue
        import shutil
        os.makedirs(out, exist_ok=True)
        for path in first:
            to = os.path.join(out, piece + os.path.basename(path)[len(name):])
            shutil.copyfile(path, to)
            written.append(to)
    return written


# ================================================================ geometry
# Inside Blender only: closed solids, joined without a boolean by
# yard_timber.Prop, which checks each tier closed and triangulates it.
class Solids:
    """The solids of one tier of one piece."""

    def __init__(self, K, level, rear, alone=False):
        self.K, self.level, self.rear, self.out, self.alone = K, level, rear, [], alone
        self.stage = ALONE[level] if alone else level

    # -------------------------------------------------------- UV functions
    def on_front(self, name, x, w, z0, h, y0=0.0):
        """The stone's front rect over width *w* about *x*, heights z0..z0+h
        onto the rect from *y0* metres up."""
        rx, ry, rw, rh = SHEET.rects[name]
        full = rh_m(name)
        return lambda co: (rx + ((co[0] - x) / w + 0.5) * rw,
                           ry + m(y0) + (co[2] - z0) / h * m(full - y0))

    def on_back(self, g, x, w, top, y):
        """A granite's cut face, for three ways a face may lie: seen from
        behind, from the side and from above. Foot to top fills the rect, so
        the green foot and the lichened top fall where they belong."""
        rx, ry, rw, rh = SHEET.rects["b_" + g]
        k = min(1.0, BACK[1] / top)
        wide = min(1.0, BACK[0] / w)

        def back(co):
            return rx + rw / 2.0 - m(co[0] - x) * wide, ry + m(co[2]) * k

        def side(co):
            return rx + m(0.08 + (co[1] - y)), ry + m(co[2]) * k

        def above(co):
            return rx + rw / 2.0 + m(co[0] - x) * wide, ry + rh - m(0.34) + m(co[1] - y)
        return back, side, above

    # ------------------------------------------------------------- solids
    def stitch(self, front, back, to, uv_front, uv_back, uv_side, uv_above, smooth=False):
        """A closed solid between two rings of points, *front* and *back*;
        to[i] is the back corner that front corner i runs to, each step of
        the front moving on at most one corner of the back."""
        B = self.K.new()
        B.face(front, uv_front)
        if len(back) > 2:
            B.face(back, uv_back)
        n = len(front)
        for i in range(n):
            j = (i + 1) % n
            a, b = front[i], front[j]
            c, d = back[to[j]], back[to[i]]
            flat = abs(b[0] - a[0]) > abs(b[2] - a[2])
            falls = i and max(c[2], d[2]) < 0.5 * max(a[2], b[2])
            hangs = not i and min(c[2], d[2]) > a[2] + 0.1
            fn = uv_side if not flat else (uv_back if falls or hangs else uv_above)
            B.face([a, b, c, d], fn, smooth=smooth)
        self.out.append(B)

    def box(self, x0, x1, y0, y1, z0, z1, front, back, side, above, slope=0.0):
        """A box; *slope* metres its top is narrower on every side."""
        def ring(y, s):
            return [(x0, y, z0), (x1, y, z0), (x1 - slope, y + s, z1), (x0 + slope, y + s, z1)]
        self.stitch(ring(y0, slope), ring(y1, -slope), [0, 1, 2, 3], front, back, side, above)

    def sliver(self, x0, x1, y0, y1, z0, z1, uv):
        """The four-triangle bar: a box's alternate corners. It is made thin
        behind its front plane, or its two front faces, tilted apart by its
        depth, would take the sun as light and shade."""
        y1 = min(y1, y0 + 0.28 * min(x1 - x0, z1 - z0))
        a, b, c, d = (x0, y0, z1), (x1, y0, z0), (x1, y1, z1), (x0, y1, z0)
        B = self.K.new()
        for f in ((a, b, c), (a, b, d), (c, d, a), (c, d, b)):
            B.face(list(f), uv)
        self.out.append(B)

    def bar(self, x0, x1, y0, y1, z0, z1, uv):
        """An eight-triangle bar: its front a plane, its back an edge."""
        ym = y1
        if x1 - x0 > z1 - z0:
            z = (z0 + z1) / 2.0
            back = [(x0, ym, z), (x1, ym, z)]
            to = [0, 1, 1, 0]
        else:
            x = (x0 + x1) / 2.0
            back = [(x, ym, z0), (x, ym, z1)]
            to = [0, 0, 1, 1]
        front = [(x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1)]
        self.stitch(front, back, to, uv, uv, uv, uv)

    # -------------------------------------------------------------- stones
    def stone(self, p):
        kind, k, stage = p.grave.kind, p.grave.scale, self.stage
        s = STONES[kind]
        zb = BASE_H if s.base else 0.0
        h, name = s.h * k, "f_" + kind
        y0 = p.y + (LEDGE if s.base else 0.0)
        y1, rear = y0 + s.d, p.y + p.d
        back, side, above = self.on_back(s.granite, p.x, p.w, zb + h, y0)
        shape = OUTLINES[s.outline][stage]
        low = stage == 0 and s.base
        if low:
            # the base stone's own front lies under the face on the sheet
            bh = zb
            rx, ry, rw, _ = SHEET.rects[name]
            self.box(p.x - p.w / 2.0, p.x + p.w / 2.0, p.y, rear, 0.0, bh,
                     lambda co: (rx + ((co[0] - p.x) / p.w + 0.5) * rw, ry + m(co[2])),
                     back, side, lambda co: (above(co)[0], ry_of(s.granite) + m(0.30 + co[1] - p.y)))
        foot = zb - SINK if low else 0.0
        # up to the base stone's top the sheet's metres, then the stone's scale
        rx, ry, rw, _ = SHEET.rects[name]

        def front_uv(co):
            z = co[2]
            v = z if z <= zb else zb + (z - zb) / k
            return rx + ((co[0] - p.x) / s.w + 0.5) * rw, ry + m(v)
        ring = [(-0.5, foot), (0.5, foot)] + [(u, zb + v * h) for u, v in shape]
        front = [(p.x + u * s.w, y0, z) for u, z in ring]
        n = len(front)
        if stage == 0:
            # the whole outline again, its top set forward where it thins
            def deep(z):
                return y1 - (1.0 - s.keep) * s.d * (z - foot) / (zb + h - foot)
            tight = 0.86 if s.outline == "boulder" else 1.0
            rear_ring = [(p.x + u * s.w * tight, deep(z), foot + (z - foot) * (
                0.94 if tight < 1 else 1.0)) for u, z in ring]
            self.stitch(front, rear_ring, list(range(n)), front_uv, back, side, above)
            return
        # the stone that sets the plan's rear line takes its base stone's depth
        yb = rear if rear > self.rear - 1e-6 else y1
        half = (n - 2) // 2
        x0, x1 = p.x - s.w / 2.0, p.x + s.w / 2.0
        (u1, z1), (u0, z0) = ring[2], ring[-1]
        if stage >= 2:
            to = [0, 1] + [1] * half + [0] * (n - 2 - half)
            if s.outline == "boulder":          # its top falls away behind
                edge = [(x0, yb, 0.0), (x1, yb, 0.0)]
            else:                               # the top whole, the back an overhang
                edge = [(p.x + u0 * s.w, yb, z0), (p.x + u1 * s.w, yb, z1)]
            self.stitch(front, edge, to, front_uv, back, side, above)
            return
        yt = yb - (1.0 - s.keep) * s.d
        rear_ring = [(x0, yb, foot), (x1, yb, foot),
                     (p.x + u1 * s.w, yt, z1), (p.x + u0 * s.w, yt, z0)]
        self.stitch(front, rear_ring, [0, 1] + [2] * half + [3] * (n - 2 - half),
                    front_uv, back, side, above)

    def lying(self, p):
        w, d, lo, hi = LYING["w"], LYING["d"], LYING["front"], LYING["back"]
        back, side, above = self.on_back(LYING["granite"], p.x, w, 0.60, p.y)
        rx, ry, rw, rh = SHEET.rects["f_makaava"]

        def written(co):
            return rx + ((co[0] - p.x) / w + 0.5) * rw, ry + (co[1] - p.y) / d * rh
        x0, x1 = p.x - w / 2.0, p.x + w / 2.0
        front = [(x0, p.y, 0.0), (x1, p.y, 0.0), (x1, p.y, lo), (x0, p.y, lo)]
        rear = [(x0, p.y + d, 0.0), (x1, p.y + d, 0.0), (x1, p.y + d, hi), (x0, p.y + d, hi)]
        self.stitch(front, rear, [0, 1, 2, 3], lambda co: back(co), back, side, written)

    def cross(self, p, spec, g, iron):
        """A cross on its block: the stone one an outline cut in one, the
        iron one two flat bars with forged ends."""
        lv = self.level
        bw, bd, bh = spec["block"]
        x0, x1, y0, y1 = p.x - bw / 2.0, p.x + bw / 2.0, p.y, p.y + bd
        back, side, above = self.on_back(g, p.x, max(bw, spec["w"]), spec["top"], y0)
        if iron:
            ix, iy, iw, ih = SHEET.rects["iron"]

            def uv(co):
                a = co[0] - p.x + 0.7 * (co[1] - p.y)
                b = co[2] - spec["arm"]
                return (ix + iw * (0.5 + 0.45 * math.sin(2.4 * a)),
                        iy + ih * (0.5 + 0.45 * math.sin(1.7 * b + 0.9 * (co[1] - p.y))))
        else:
            def uv(co):
                a, b = back(co)
                return a + m(0.6 * (co[1] - p.y)), b + m(0.3 * (co[1] - p.y))
        # the block
        near = lv == 0 or (lv == 1 and self.alone)
        if near:
            self.box(x0, x1, y0, y1, 0.0, bh, back, back, side, above, slope=0.025)
        elif lv < 3:
            front = [(x0, y0, 0.0), (x1, y0, 0.0), (x1, y0, bh), (x0, y0, bh)]
            self.stitch(front, [(x0, y1, 0.0), (x1, y1, 0.0)], [0, 1, 1, 0], back, back, side,
                        above)
        else:
            self.sliver(x0, x1, y0, y1, 0.0, bh, back)
        ym, half, r = p.y + bd / 2.0, spec["d"] / 2.0, spec["bar"] / 2.0
        w, top, arm, foot = spec["w"] / 2.0, spec["top"], spec["arm"], bh - 0.03
        if not near:
            foot = bh * 0.55            # the far blocks' tops fall away behind
        ya, yb = ym - half, ym + half
        if lv == 0 and not iron:
            ring = [(-r, foot), (r, foot), (r, arm - r), (w, arm - r), (w, arm + r), (r, arm + r),
                    (r, top), (-r, top), (-r, arm + r), (-w, arm + r), (-w, arm - r), (-r, arm - r)]
            self.stitch([(p.x + a, ya, b) for a, b in ring], [(p.x + a, yb, b) for a, b in ring],
                        list(range(12)), uv, uv, uv, uv)
            return
        e = 0.0
        if lv == 0:
            # forged ends: flat lozenges a little thicker than the bars
            e, t = 0.052, half + 0.004
            for cx, cz in ((p.x - w + e, arm), (p.x + w - e, arm), (p.x, top - e)):
                B = self.K.new()
                rim = [(cx - e, ym, cz), (cx, ym, cz - e), (cx + e, ym, cz), (cx, ym, cz + e)]
                for q in range(4):
                    for y in (ym - t, ym + t):
                        B.face([rim[q], rim[(q + 1) % 4], (cx, y, cz)], uv)
                self.out.append(B)
        # the arm a hair deeper than the shaft, so their faces do not coincide
        for bar in ((p.x - r, p.x + r, ya, yb, foot, top - e),
                    (p.x - w + e, p.x + w - e, ya - 0.002, yb + 0.002, arm - r, arm + r)):
            if lv == 0:
                self.box(*bar, uv, uv, uv, uv)
            elif lv == 1:
                self.bar(*bar, uv)
            else:
                self.sliver(*bar, uv)

    # ---------------------------------------------------------------- beds
    def bed(self, p):
        name, lv = p.grave.bed, self.level
        x0, x1, y0, y1 = p.bed
        rx, ry, rw, rh = SHEET.rects["bed_" + name]

        def uv(co):
            return (rx + (co[0] - x0) / (x1 - x0) * rw, ry + (co[1] - y0) / (y1 - y0) * rh)
        w, d = x1 - x0, y1 - y0
        if lv >= 2 or (lv == 1 and not self.alone):
            # front edge on the ground, the back corners raised against the
            # stone and drawn in behind it, or they show past it from the rear; a
            # cross alone has nothing else at its block's rear on LOD3
            if lv == 3 and self.alone and p.grave.kind.startswith("risti"):
                y1 = p.y + p.d
            s = STONES.get(p.grave.kind)
            half = max(s.w / 2.0 if s else 0.0, 0.36 * w)
            a, b = (x0, y0, 0.0), (x1, y0, 0.0)
            c, e = (p.x + half, y1, 0.08), (p.x - half, y1, 0.05)
            B = self.K.new()
            for f, up in (((a, b, c), True), ((a, c, e), True), ((a, b, e), False),
                          ((b, c, e), False)):
                B.face(list(f), uv, smooth=up)
            self.out.append(B)
            return
        if lv == 1:
            base = [(x0, y0, 0.0), (x1, y0, 0.0), (x1, y1, 0.0), (x0, y1, 0.0)]
            tip = ((x0 + x1) / 2.0, (y0 + y1) / 2.0, APEX)
            B = self.K.new()
            for i in range(4):
                B.face([base[i], base[(i + 1) % 4], tip], uv, smooth=True)
            B.face(base, uv)
            self.out.append(B)
            return
        lo = [(x0, y0, 0.0), (x1, y0, 0.0), (x1, y1, 0.0), (x0, y1, 0.0)]
        hi = [(x0 + RIM, y0 + RIM, SOIL), (x1 - RIM, y0 + RIM, SOIL),
              (x1 - RIM, y1 - 0.001, SOIL), (x0 + RIM, y1 - 0.001, SOIL)]
        self.out.append(self.K.loft([lo, hi], [uv], uv, uv))
        for i, (px, py, a, b, h, n, rings) in enumerate(BEDS[name]):
            cx, cy = (x0 + x1) / 2.0 + px * w, (y0 + y1) / 2.0 + py * d

            def ring(f, z, turn=0.0):
                return [(cx + a * w * f * math.cos(t), cy + b * d * f * math.sin(t), z)
                        for t in ((q + 0.3 * i + turn) * 2 * math.pi / n for q in range(n))]
            levels = [ring(1.0, SOIL - 0.012)]
            if rings == 2:
                levels.append(ring(0.68, SOIL + 0.72 * (h - SOIL)))
            B = self.K.new()

            def grown(co, h=h, cx=cx, cy=cy, two=rings == 2):
                # the picture follows the slope rather than the plan, so a
                # steep side does not draw it out
                t = 0.80 if two and SOIL < co[2] < h - 1e-4 else 1.0
                return uv((cx + (co[0] - cx) * t, cy + (co[1] - cy) * t))
            for r0, r1 in zip(levels, levels[1:]):
                for q in range(n):
                    j = (q + 1) % n
                    B.face([r0[q], r0[j], r1[j], r1[q]], grown, smooth=True)
            tip = (cx + 0.02 * w, cy, h)
            for q in range(n):
                B.face([levels[-1][q], levels[-1][(q + 1) % n], tip], grown, smooth=True)
            B.face(levels[0], uv)
            self.out.append(B)


def rh_m(name):
    return SHEET.rects[name][3] / PPM


def ry_of(g):
    return SHEET.rects["b_" + g][1]


def solids(K, piece, level):
    """One tier of *piece* as closed solids."""
    graves = places(piece)
    S = Solids(K, level, extent(piece)[3], alone=len(graves) == 1)
    for i, p in enumerate(graves):
        kind = p.grave.kind
        if kind == "makaava":
            S.lying(p)
        elif kind == "risti_kivi":
            S.cross(p, STONE_CROSS, "old", False)
        elif kind == "risti_rauta":
            S.cross(p, IRON_CROSS, "old", True)
        else:
            S.stone(p)
        if not (level == 3 and i in NO_BED_LOD3.get(piece, ())):
            S.bed(p)
    return S.out


# ==================================================================== asset
def piece_prop(here, piece):
    """The yard_timber.Prop that builds *piece*, all four tiers."""
    x0, x1, y0, y1 = extent(piece)
    P = YT.Prop(here, layout_module(piece), lambda level: solids(P.kit, piece, level),
                [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], levels=(0, 1, 2, 3))
    return P


def piece_asset(here, piece):
    """(Asset, build_all, facts) for *piece*."""
    P = piece_prop(here, piece)
    return P.asset, P.build_all, P.facts


if __name__ == "__main__":
    if len(sys.argv) > 2 and sys.argv[1] == "export":
        for path in export(sys.argv[2:]):
            print(path)
    elif sys.argv[1:] == ["check"]:
        print(check_layout() or "layout ok: %d of %d rows" % (SHEET.used, SHEET.size))
    else:
        print(__doc__)
