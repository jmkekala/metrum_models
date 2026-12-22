# SPDX-License-Identifier: GPL-3.0-or-later

"""The conveyor galleries of a peat plant's fuel side: a closed box of ribbed
sheet over a light steel truss, on slim A-frames. Two pieces, one sloping and
one level, that meet each other end to end, with their atlas, tiers, layout
checks and facts.

    python3 scripts/turve_silta.py export             # both pieces' textures

    # build.py, inside Blender
    BUILD, build_all, facts = turve_silta.piece_asset(HERE, "nouseva")
    if __name__ == "__main__":
        BUILD.main(build_all, facts)

Build frame: x along the gallery, the front toward -y, z up, the origin on the
ground at the plan's centre, which is also the pivot.

Docking. DOCK holds the numbers every piece that meets another shares: the
section is 3.00 wide and 3.00 high, measured upright on the slope too; its end
faces are upright and flat, on x = -15 and +15, centred on y = 0, with the
box's underside at LOW (the sloping piece's foot) or HIGH; a collar band 0.15
wide lies flush inside each end. The ribs count from the end plane and a piece
is 120 of them long, so they run on across a joint.

The section on its own, for a building whose ridge housing is a gallery too:
Section is the box's sheet, painter, UVs and faces, and needs none of the rest.

    # the building's atlas: two full-width bands of Section.H rows (192) and
    # two pictures, "end" 192 x 192 and "collar" 48 x 192, anywhere above
    SEC = turve_silta.Section(side_y, roof_y, end=(x, y), collar=(x, y))
    SEC.regions()                       # their rects, for region_problems()
    SEC.paint(c)                        # before mill_kit.grain()
    SEC.weather(w)                      # w = turve_silta.weather_for(c, ...)
    mill_kit.export(...)                # with VARIANTS, the set's PEAT colours

    # its build.py: a level box, x -15..15, underside 9.000, as a closed solid
    S = mill_build.Shell()
    SEC.faces(S, lambda x: turve_silta.HIGH, bottom=K.P("dark"))
    parts.append(S.build(K.builder()))

    # or its upper part alone, open below: the two sides start 1.2 m up and
    # the caller closes the shell with faces of its own on those edges
    SEC.faces(S, lambda x: turve_silta.HIGH, side_from=1.2, bottom=None)

The end faces then start 1.2 m up as well, and one loop of edges is left open
there. A length along x other than DOCK's is not provided for. Section uses mill_kit's sheet, trim
and dark materials alone, so any PEAT palette dresses it.

The sheet, in rows from the bottom:

    y   6 .. 198   SIDE    the box's side, 3.0 m at 64 px/m, V up from the
                           underside whatever the slope; wraps every 16 m
    y 208 .. 400   ROOF    its top, 3.0 m across at 64 px/m; wraps likewise
    y 410 .. 506   UNDER   its floor from below at 32 px/m; wraps every 32 m
    y 516 ..       the end face, the collar, the sloping piece's lowest 3 m
                   front and rear (its dust follows the ground there), blocks
    y 718 ..       the legs, foot to head along U, and flat patches

Importing needs numpy alone; what builds geometry runs inside Blender.
"""

import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import atlas  # noqa: E402
import mill_kit as MK  # noqa: E402
import weathering  # noqa: E402
from mill_kit import ATLAS, LIT_FACTOR, PAD, PPM, bled  # noqa: E402,F401

DEFAULT_VARIANT = "light_grey"
VARIANTS = dict(MK.PEAT)
PEAT_DUST = (113, 88, 66)                       # dry peat, as on the set's other buildings
ID_SAFE, ID_FIRE = 2, 3                         # the blocks' yellow band, the fire main's cabinet
SURFACE = {ID_SAFE: (0.60, 0.0), ID_FIRE: (0.45, 0.0)}
FIXED = {ID_SAFE: (170, 136, 58), ID_FIRE: (128, 42, 34)}

# ================================================================== docking
X_END = 15.0                                    # the end planes, x = -+X_END
HALF, HIGH_BOX = 1.5, 3.0                       # half the section's width, its upright height
LOW, HIGH = 0.4, 9.0                            # the underside at a low and at a high end
COLLAR = 0.15
RISE = HIGH - LOW
DOCK = {"x_end": X_END, "half": HALF, "height": HIGH_BOX, "low": LOW, "high": HIGH, "collar": COLLAR}
TRIM = 0.14                                     # the flashings along the box's four long edges


# ============================================================== the section
class Section:
    """The box's sheet on an atlas and its faces on a mill_build.Shell. Two
    full-width bands start at rows *side_y* and *roof_y*; *end* and *collar*
    are the lower-left corners of two pictures."""

    H = int(HIGH_BOX * PPM)
    COLLAR_W = 48.0                             # its picture is wider than the band, for coarse mips

    def __init__(self, side_y, roof_y, end, collar):
        self.side_y, self.roof_y = side_y, roof_y
        self.end = (*end, 2 * HALF * PPM, HIGH_BOX * PPM, PPM)
        self.collar = (*collar, self.COLLAR_W, HIGH_BOX * PPM, PPM)

    def regions(self):
        return {"end": self.end[:4], "collar": self.collar[:4]}

    # ------------------------------------------------------------- painting
    @staticmethod
    def sheet(c, x0, x1, y0, side=True):
        """The side's sheet, or the roof's, over x0..x1 from row *y0*: ribs,
        sheets a metre wide each a shade apart, and the long edges' flashings.
        Column x0 is an end plane, or a whole 16 m from one."""
        y1, t = y0 + Section.H, TRIM * PPM
        MK.ribs(c, x0, x1, y0 - PAD, y1 + PAD, x_ref=x0)
        for i in range(int(np.ceil((x1 - x0) / 64.0))):
            a, b = x0 + 64.0 * i, min(x0 + 64.0 * (i + 1), x1)
            c.mul(a, b, y0 - PAD, y1 + PAD, 1.0 + 0.085 * (float(atlas.hash_unit(15 if side else 16, i % 16)) - 0.5))
            c.mul(a + 1.0, a + 1.8, y0 - PAD, y1 + PAD, 0.84, ao=0.9)
        for f in (1.0 / 3.0, 2.0 / 3.0):        # the rows of fixings on the rails behind
            z = y0 + f * Section.H
            c.mul(x0, x1, z - 0.5, z + 0.5, 0.94)
        for a, b, e in ((y0 - PAD, y0 + t, y0 + t), (y1 - t, y1 + PAD, y1 - t)):
            c.paint(x0, x1, a, b, MK.ID_EDGE, 1.0, 1.0, height=0.045)
            c.mul(x0, x1, *((e, e + 1.4) if e < y0 + 100 else (e - 2.2, e)), 0.70, ao=0.75)

    def paint(self, c):
        self.sheet(c, 0, ATLAS, self.side_y)
        self.sheet(c, 0, ATLAS, self.roof_y, side=False)
        # the end: a dark frame round a recessed-looking sheet
        x, y, w, h, p = self.end
        c.paint(*bled(self.end), MK.ID_EDGE, 0.92, 1.0, height=0.03)
        e = 0.16 * p
        MK.ribs(c, x + e, x + w - e, y + e, y + h - e, x_ref=x)
        c.mul(x + e, x + w - e, y + e, y + h - e, 0.86)
        for q in ((x + e, x + e + 1.6, y + e, y + h - e), (x + w - e - 1.6, x + w - e, y + e, y + h - e),
                  (x + e, x + w - e, y + h - e - 3.0, y + h - e), (x + e, x + w - e, y + e, y + e + 1.2)):
            c.mul(*q, 0.62, ao=0.7)
        for f in (1.0 / 3.0, 2.0 / 3.0):
            c.mul(x + e, x + w - e, y + f * h - 0.6, y + f * h + 0.6, 0.86)
        # the collar: a folded flashing with its bolts, the joint plane's edge left plain
        x, y, w, h, p = self.collar
        c.paint(*bled(self.collar), MK.ID_EDGE, 1.0, 1.0, height=0.0)
        m = x + w / 2
        for z in np.arange(y + 6.0, y + h, 12.0):
            c.disc(m, z, 0.9, MK.ID_EDGE, 1.25, 0.9, height=0.004)

    def weather(self, w):
        M, (y0, y1) = MK, (self.side_y, self.side_y + self.H)
        sheet = (M.ID_WALL, M.ID_EDGE)
        self.dust_side(w, 0, ATLAS, y0)
        r0, r1 = self.roof_y, self.roof_y + self.H
        w.add("D", 0, ATLAS, r0 - PAD, r1 + PAD, lambda Y, X, nz: 0.05 + 0.08 * nz("big")
              + 0.10 * atlas.smoothstep(0.3, 1.6, nz("runs")), sheet)
        w.coal(0, ATLAS, r0 - PAD, r1 + PAD, lambda Y, X, nz: 0.07 + 0.08 * nz("big"), sheet, dark=0.05)
        x, y, rw, rh, p = self.end
        w.runs(x - PAD, x + rw + PAD, y, y + rh + PAD, sheet, 0.18, 70.0, noise="long")
        w.coal(x - PAD, x + rw + PAD, y - PAD, y + rh + PAD, lambda Y, X, nz: 0.08 + 0.45 * np.exp(
            -np.clip(Y - y, 0.0, None) / (0.35 * p)) * (0.4 + 0.6 * nz("blotch")), sheet, dark=0.12)
        x, y, rw, rh, p = self.collar
        w.coal(x - PAD, x + rw + PAD, y - PAD, y + rh + PAD, lambda Y, X, nz: 0.06 + 0.24 * np.exp(
            -np.clip(Y - y, 0.0, None) / (0.30 * p)) * nz("blotch"), sheet, dark=0.05)

    @staticmethod
    def dust_side(w, x0, x1, y0):
        """Peat that sifts out along the box's bottom seam and lies on its
        flashing, and what the rain draws off the roof's edge."""
        y1, sheet = y0 + Section.H, (MK.ID_WALL, MK.ID_EDGE)
        w.runs(x0, x1, y0, y1 + PAD, (MK.ID_WALL,), 0.16, 62.0, noise="long")
        w.coal(x0, x1, y0 - PAD, y1 + PAD, lambda Y, X, nz: 0.04 + 0.08 * nz("big") + (0.22 + 0.40 * nz("blotch")) * np.exp(
            -np.clip(Y - y0, 0.0, None) / ((0.22 + 0.46 * nz("big")) * PPM)) + 0.26 * atlas.smoothstep(0.3, 1.6, nz("long"))
            * np.exp(-np.clip(y1 - Y, 0.0, None) / 55.0), sheet, dark=0.08)

    # ----------------------------------------------------------------- mesh
    def faces(self, S, under, bottom, side_from=0.0, breaks=(), side_uv=None):
        """The box's faces into Shell *S*, *under*(x) the height of its
        underside: two sides, the top, two end faces, the collars.

        bottom     the underside's UV function, or None to leave it open
        side_from  how far above the underside the sides and ends begin
        breaks     more x to split the sides at, for *side_uv*
        side_uv    side_uv(x0, x1, front) -> a UV function or None, for a
                   stretch of a side that has a picture of its own"""
        x, y, w, h, p = self.collar
        cx, ex, ey = x + w / 2, self.end[0], self.end[1]

        def mid(x0, x1):
            return (x0 + x1) / 2.0

        def along(co):
            return (co[0] + X_END) * PPM

        def side(co):
            return along(co), self.side_y + (co[2] - under(co[0])) * PPM

        def roof(co):
            return along(co), self.roof_y + (co[1] + HALF) * PPM
        xs = [-X_END, -X_END + COLLAR, X_END - COLLAR, X_END]
        for a, b in zip(xs, xs[1:]):
            band = b - a < 2 * COLLAR
            for front in (True, False):
                q = -HALF if front else HALF
                cuts = [a] + sorted(v for v in breaks if a < v < b and not band) + [b]
                for u, v in zip(cuts, cuts[1:]):
                    if band:
                        def fn(co, m=mid(a, b)):
                            return cx + (co[0] - m) * PPM, y + (co[2] - under(co[0])) * PPM
                    else:
                        fn = (side_uv and side_uv(u, v, front)) or side
                    S.add(lambda s, t, q=q: (s, q, under(s) + t), [(u, side_from), (v, side_from), (v, HIGH_BOX),
                                                                   (u, HIGH_BOX)], fn)

            def across(co, m=mid(a, b)):
                return cx + (co[0] - m) * PPM, y + (co[1] + HALF) * PPM
            S.rect(lambda s, t: (s, t, under(s) + HIGH_BOX), a, b, -HALF, HALF, across if band else roof)
            if bottom:
                S.rect(lambda s, t: (s, t, under(s)), a, b, -HALF, HALF, across if band else bottom)
        for e in (-X_END, X_END):
            S.rect(lambda s, t, e=e: (e, s, under(e) + t), -HALF, HALF, side_from, HIGH_BOX,
                   lambda co, e=e: (ex + (co[1] + HALF) * PPM, ey + (co[2] - under(e)) * PPM))


def weather_for(c, clean=(), steel=()):
    """The set's weather on canvas *c*, its dust peat."""
    M = MK
    w = weathering.Weather(c, clean=(M.ID_GLASS, M.ID_LAMP) + tuple(clean), coal_dust=PEAT_DUST,
                           steel=(M.ID_STEEL, M.ID_RAIL, M.ID_HANDLE) + tuple(steel))
    w.grime(0.05)
    w.fade((M.ID_WALL, M.ID_EDGE, M.ID_DOOR), 0.10, 0.03)
    w.wash((M.ID_WALL,), 0.014)
    return w


# ================================================================ the pieces
SIDE_Y, ROOF_Y, UNDER_Y, UNDER_P = 6.0, 208.0, 410.0, 32.0
BANDS_TOP = UNDER_Y + 2 * HALF * UNDER_P
_S1 = BANDS_TOP + 10.0
_S2 = _S1 + 192.0 + 10.0
LOW_L = 3.0                                     # the sloping piece's lowest stretch with its own pictures
SEC = Section(SIDE_Y, ROOF_Y, end=(6.0, _S1), collar=(206.0, _S1))

TRUSS = 0.46                                    # from the box's underside to the truss's, upright
CHORD, CHORD_Y = 0.12, 1.25
PANEL, NODE0 = 1.6, -13.6                       # the truss's nodes, from the level piece's first
LEG, FLANGE, WEB = 0.28, 0.025, 0.02            # the legs' H section
H_CAP = ((0, 1, 2), (0, 2, 3), (0, 3, 10), (0, 10, 11), (3, 4, 9, 10), (6, 7, 8), (6, 8, 9), (6, 9, 4), (6, 4, 5))
LEG_IN, LEG_OUT = 1.00, 2.05                    # a leg's axis under the cap and on its block, from y = 0
BLOCK = (0.45, 0.43, 0.60)                      # half its x, half its y, its height
CAP_H, CAP_Y, SHOE = 0.32, 1.42, 0.05
LEG_L = 7.8                                     # the longest leg's picture
CLEAR_FROM = 5.5                                # the low side of the slope's clear bay: the underside there
BEARING = (-13.6, 0.25, 1.40)                   # the low end's concrete bearing: x, half its x, half its y
CABINET = (0.28, 0.42, 0.20)                    # the fire main's cabinet: width, height, depth
HATCH = (1.05, 1.95, 0.62, 1.92)                # the inspection hatch: metres from the end, over the underside

R = {
    "low_front": (262.0, _S1, LOW_L * PPM, 192.0, PPM),
    "low_rear": (462.0, _S1, LOW_L * PPM, 192.0, PPM),
    "block": (662.0, _S1, 2 * BLOCK[0] * PPM, BLOCK[2] * PPM, PPM),
    "bearing": (662.0, _S1 + 50.0, 2 * BEARING[2] * PPM, 0.92 * PPM, PPM),
    "cabinet": (730.0, _S1, CABINET[0] * 96, CABINET[1] * 96, 96.0),
    "flange": (6.0, _S2, LEG_L * PPM, LEG * PPM, PPM),
    "web": (6.0, _S2 + 28.0, LEG_L * PPM, LEG * PPM, PPM),
}
PATCHES = MK.patch_row(("steel", "steeld", "rail", "raild", "conct", "conc", "lamp", "cab", "fire", "edge", "dark"),
                       _S2 + 60.0)
PATCH_SPEC = {**MK.PATCH_SPEC, "fire": (ID_FIRE, 1.0, 1.0), "raild": (MK.ID_RAIL, 0.62, 0.7),
              "steeld": (MK.ID_STEEL, 0.70, 0.8)}


class Piece:
    """One gallery: *low* and *high*, its underside at the two ends; the
    x of its *trestles*, its *lamps* and the trestle that carries the fire
    main; *first*, its truss's first lower node; whether its low end stands
    on a *bearing*; and its clear bay's two sides."""

    def __init__(self, name, low, high, trestles, lamps, riser, first, bearing, clear):
        self.name, self.low, self.high = name, low, high
        self.tan = (high - low) / (2 * X_END)
        self.trestles, self.lamps, self.riser, self.bearing, self.clear = trestles, lamps, riser, bearing, clear
        n = int(round((-NODE0 - first) / PANEL))
        self.nodes = [first + PANEL * i for i in range(n + 1)]

    def under(self, x):
        """The box's underside at *x*."""
        return self.low + (x + X_END) * self.tan

    def cap_z(self, x):
        """The top of the trestle's cap beam at *x*."""
        return self.under(x) - TRUSS - SHOE

    def head(self, x):
        """The top of its legs."""
        return self.cap_z(x) - CAP_H

    def clear_height(self, x0=None, x1=None):
        """The least height under everything between two x, by default in the
        clear bay: the truss's underside at the lower of them."""
        x0, x1 = self.clear if x0 is None else (x0, x1)
        return min(self.under(x0), self.under(x1)) - TRUSS


def _pieces():
    tan = RISE / (2 * X_END)
    x55 = -X_END + (CLEAR_FROM - LOW) / tan     # where the slope's underside passes 5.5 m
    b = BLOCK[0]
    return {
        "nouseva": Piece("turvevoimala_kuljetinsilta_nouseva", LOW, HIGH, (-2.4, 12.0), (4.8, 9.6), -2.4, -12.0, True,
                         (x55, 12.0 - b)),
        "vaaka": Piece("turvevoimala_kuljetinsilta_vaaka", HIGH, HIGH, (-8.8, 8.8), (-4.8, 4.8), -8.8, NODE0, False,
                       (-8.8 + b, 8.8 - b)),
    }


PIECES = _pieces()


# ================================================================== painters
def paint_under(c):
    """The box's floor from below: dark plates on a cross beam over every
    truss node and half way between them, a flashing along each side."""
    y0, y1, p = UNDER_Y, BANDS_TOP, UNDER_P
    c.paint(0, ATLAS, y0 - PAD, y1 + PAD, MK.ID_STEEL, 0.72, 0.62, height=0.0)
    for i in range(40):
        x = (NODE0 + X_END + 0.8 * i) * p
        c.mul(x - 25.6, x, y0 - PAD, y1 + PAD, 1.0 + 0.12 * (float(atlas.hash_unit(51, i)) - 0.5))
        c.paint(x - 1.8, x + 1.8, y0 - PAD, y1 + PAD, MK.ID_STEEL, 0.95, 0.75, height=0.03)
        c.mul(x + 1.8, x + 3.0, y0 - PAD, y1 + PAD, 0.72, ao=0.8)
    for a, b in ((y0 - PAD, y0 + 0.10 * p), (y1 - 0.10 * p, y1 + PAD)):
        c.paint(0, ATLAS, a, b, MK.ID_EDGE, 0.78, 0.75, height=0.0)


def paint_low(c, name, hatch):
    """The sloping piece's lowest stretch of side, one with the hatch."""
    x, y, w, h, p = R[name]
    Section.sheet(c, x, x + w, y)
    for a, b, q in ((x - PAD, x, x), (x + w, x + w + PAD, x + w - PAD)):    # its own edges carried on
        sy, sx = c.sl(a, b, y - PAD, y + h + PAD)
        _sy, s = c.sl(q, q + PAD, y - PAD, y + h + PAD)
        for f in (c.mid, c.shade, c.ao, c.height):
            f[sy, sx] = f[sy, s]
    if not hatch:
        return
    a, b, lo, hi = x + HATCH[0] * p, x + HATCH[1] * p, y + HATCH[2] * p, y + HATCH[3] * p
    c.mul(a - 6, b + 6, lo - 6.5, lo - 4, 0.72, ao=0.8)
    c.paint(a - 4, b + 4, lo - 4, hi + 4, MK.ID_EDGE, 1.0, 1.0, height=0.045)
    c.paint(a, b, lo, hi, MK.ID_DOOR, 0.55, 0.7, height=0.02)
    c.paint(a + 1, b - 1, lo + 1, hi - 1, MK.ID_DOOR, 1.0, 1.0, height=0.03)
    c.bevel(a + 5, b - 5, lo + 5, hi - 5, 0.012, 2.0, base=0.03)
    for f in (0.2, 0.8):
        z = lo + f * (hi - lo)
        c.paint(a - 2.5, a + 3.0, z - 4, z + 4, MK.ID_HANDLE, 0.8, 1.0, height=0.05)
    c.paint(b - 7.5, b - 4.5, (lo + hi) / 2 - 5, (lo + hi) / 2 + 5, MK.ID_HANDLE, 0.95, 0.9, height=0.05)


def paint_legs(c):
    """A leg from its foot on: the flange, and the web between its flanges."""
    x, y, w, h, p = R["flange"]
    c.paint(*bled(R["flange"]), MK.ID_RAIL, 1.0, 1.0, height=0.0)
    c.mul(x - PAD, x + 0.05 * p, y - PAD, y + h + PAD, 0.80)
    x, y, w, h, p = R["web"]
    c.paint(*bled(R["web"]), MK.ID_RAIL, 1.0, 1.0, height=0.0)
    e = 1.8
    c.paint(x - PAD, x + w + PAD, y + e, y + h - e, MK.ID_RAIL, 0.70, 0.62, height=0.0)
    c.mul(x - PAD, x + w + PAD, y + h - e - 3.0, y + h - e, 0.84, ao=0.9)


def paint_concrete(c):
    """The blocks, each with a worn yellow band, and the low end's bearing."""
    for n in ("block", "bearing"):
        x, y, w, h, p = R[n]
        c.paint(*bled(R[n]), MK.ID_CONC, 1.0, 1.0, height=0.0)
        c.mul(x - PAD, x + w + PAD, y + 0.5 * h, y + h + PAD, 1.04)
        c.mul(x - PAD, x + w + PAD, y + h - 1.0, y + h + PAD, 1.10)
    x, y, w, h, p = R["block"]
    c.paint(x - PAD, x + w + PAD, y + 0.36 * p, y + 0.50 * p, ID_SAFE, 1.0, 1.0, height=0.0)
    for i in range(9):                          # knocked off here and there
        q, z = x + w * float(atlas.hash_unit(61, i)), y + (0.36 + 0.13 * float(atlas.hash_unit(62, i))) * p
        c.disc(q, z, 0.8 + 1.6 * float(atlas.hash_unit(63, i)), MK.ID_CONC, 0.95, 1.0, height=0.0)
    x, y, w, h, p = R["bearing"]
    for f in (0.17, 0.5, 0.83):
        c.disc(x + f * w, y + 0.40 * p, 1.3, MK.ID_CONC, 0.62, 0.7, height=-0.01)
    for f in (1.0 / 3.0, 2.0 / 3.0):
        c.mul(x + f * w - 0.5, x + f * w + 0.5, y - PAD, y + h + PAD, 0.78, ao=0.85)


def paint_cabinet(c):
    """The fire main's cabinet: a red door, its frame, lock and a pale plate."""
    x, y, w, h, p = R["cabinet"]
    c.paint(*bled(R["cabinet"]), ID_FIRE, 0.92, 1.0, height=0.0)
    c.paint(x + 2, x + w - 2, y + 2, y + h - 2, ID_FIRE, 0.55, 0.75, height=-0.005)
    c.paint(x + 3, x + w - 3, y + 3, y + h - 3, ID_FIRE, 1.0, 1.0, height=0.004)
    c.paint(x + 0.28 * w, x + 0.72 * w, y + 0.62 * h, y + 0.80 * h, MK.ID_CAB, 1.0, 1.0, height=0.006)
    c.disc(x + w - 6.5, y + 0.45 * h, 1.8, MK.ID_HANDLE, 0.8, 0.9, height=0.01)


# =================================================================== weather
def weather(c):
    M = MK
    w = weather_for(c, steel=(ID_SAFE, ID_FIRE))
    SEC.weather(w)
    y0, p = UNDER_Y, UNDER_P
    w.coal(0, ATLAS, y0 - PAD, BANDS_TOP + PAD, lambda Y, X, nz: 0.16 + 0.34 * nz("blotch") * nz("big") + 0.22 * np.exp(
        -np.minimum(Y - y0, BANDS_TOP - Y).clip(0.0) / (0.25 * p)), dark=0.10)
    for n in ("low_front", "low_rear"):
        x, y, rw, rh, p = R[n]
        Section.dust_side(w, x - PAD, x + rw + PAD, y)
        ids = (M.ID_WALL, M.ID_EDGE, M.ID_DOOR, M.ID_HANDLE)

        def splash(Y, X, nz, x=x, y=y, p=p):    # by the height over the ground on the slope
            z = LOW + (X - x) / p * RISE / (2 * X_END) + np.clip(Y - y, 0.0, None) / p
            return 0.78 * np.exp(-(z * (1.2 - 0.4 * nz("big")) / 1.45) ** 2.6) * (0.75 + 0.25 * nz("blotch"))
        w.coal(x - PAD, x + rw + PAD, y - PAD, y + rh, splash, ids, dark=0.05)
        if n == "low_front":                    # what lies on the hatch's sill and is thumbed round its handle
            a, b, lo = x + HATCH[0] * p, x + HATCH[1] * p, y + HATCH[2] * p
            w.coal(a - 4, b + 4, lo - 4, lo + 14, lambda Y, X, nz, lo=lo: 0.40 * np.exp(
                -np.clip(Y - lo, 0.0, None) / 5.0), ids, dark=0.10)
            w.spot(b - 6, lo + 0.65 * p, 7.0, (M.ID_DOOR,))
    for n in ("flange", "web"):                 # up a leg, along U
        x, y, rw, rh, p = R[n]
        w.coal(x - PAD, x + rw + PAD, y - PAD, y + rh + PAD, lambda Y, X, nz, x=x, p=p: 0.05 + 0.10 * nz("blotch")
               + 0.55 * np.exp(-np.clip(X - x, 0.0, None) / (0.30 * p)) * (0.6 + 0.4 * nz("blotch")), dark=0.08)
        w.add("R", x - PAD, x + rw + PAD, y - PAD, y + rh + PAD, lambda Y, X, nz, x=x, p=p: 0.40 * np.exp(
            -np.clip(X - x, 0.0, None) / (0.10 * p)) * nz("blotch") + 0.10 * nz("speck"))
    for n in ("block", "bearing"):
        x, y, rw, rh, p = R[n]
        w.coal(x - PAD, x + rw + PAD, y - PAD, y + rh + PAD, lambda Y, X, nz, y=y, p=p: 0.10 + 0.72 * np.exp(
            -(np.clip(Y - y, 0.0, None) / p * (1.2 - 0.4 * nz("big")) / 0.30) ** 2.0) * (0.75 + 0.25 * nz("blotch"))
            + 0.18 * atlas.smoothstep(0.5, 1.8, nz("runs")), dark=0.15)
    x, y, rw, rh, p = R["cabinet"]
    w.coal(x - PAD, x + rw + PAD, y - PAD, y + rh + PAD, lambda Y, X, nz: 0.10 + 0.30 * np.exp(
        -np.clip(Y - y, 0.0, None) / 9.0), dark=0.10)
    for n, v in (("steel", 0.16), ("steeld", 0.22), ("rail", 0.10), ("raild", 0.20), ("conct", 0.50), ("conc", 0.30)):
        x, y, rw, rh = PATCHES[n]
        w.coal(x - PAD, x + rw + PAD, y - PAD, y + rh + PAD, v, dark=0.05)


# ================================================================== painting
def check_regions():
    rects = {k: v[:4] for k, v in R.items()}
    rects.update(SEC.regions())
    rects.update({"patch_" + k: r for k, r in PATCHES.items()})
    bad = atlas.region_problems(rects, ATLAS, bands_top=BANDS_TOP)
    if bad:
        raise ValueError("atlas layout: " + "; ".join(bad))


def paint(ss=atlas.SS):
    """Paint once: ids, shade, AO and height. Colour comes later, per variant."""
    check_regions()
    c = atlas.Canvas(ATLAS, ss, PPM)
    SEC.paint(c)
    paint_under(c)
    paint_low(c, "low_front", True)
    paint_low(c, "low_rear", False)
    paint_legs(c)
    paint_concrete(c)
    paint_cabinet(c)
    atlas.paint_patches(c, PATCHES, {n: PATCH_SPEC[n] for n in PATCHES})
    MK.grain(c)
    weather(c)
    c.pad()
    return c


def export():
    """The one set, painted once, into both pieces' export/ under their names."""
    c, out = paint(), []
    for i, piece in enumerate(PIECES.values()):
        there = os.path.join(HERE, "..", "buildings", "industrial", piece.name, "export")
        if i == 0:
            first = MK.export(piece.name, there, c, VARIANTS, SURFACE, FIXED)
            out += first
            continue
        os.makedirs(there, exist_ok=True)
        for q in first:
            to = os.path.join(there, os.path.basename(q).replace(PIECES["nouseva"].name, piece.name))
            with open(q, "rb") as f, open(to, "wb") as g:
                g.write(f.read())
            out.append(to)
    return out


# ======================================================== the mesh (Blender)
class Build:
    """One piece's solids. Every member is a closed solid, GAP clear of the
    next (mill_build); on the slope each is sheared upright, not turned, so
    its ends lie flat on the planes it meets."""

    def __init__(self, piece):
        import mill_build as MB
        import shell_build as SB
        self.MB, self.SB, self.p, self.g = MB, SB, piece, MB.GAP
        self.K = MB.Kit(ATLAS, R, PATCHES)

    # -------------------------------------------------------------- members
    def solid(self, a, b, uv, cap=None):
        """A solid between two like polygons *a* and *b*, corner to corner."""
        B, n = self.K.builder(), len(a)
        for i in range(n):
            j = (i + 1) % n
            B.face([a[i], a[j], b[j], b[i]], uv[i] if isinstance(uv, list) else uv)
        cap = cap or (uv[0] if isinstance(uv, list) else uv)
        for ring in (a, b):
            for face in H_CAP if n == 12 else (range(n),):      # an H section's corners lie in line
                B.face([ring[k] for k in face], cap)
        return B

    def sliver(self, a, b, uv):
        """A member as a tetrahedron on the skew diagonals of its box, its two
        ends' four corners *a* and *b*."""
        B = self.K.builder()
        p, q, r, s = a[0], a[2], b[1], b[3]
        for f in ((p, q, r), (q, p, s), (r, s, p), (s, r, q)):
            B.face(f, uv)
        return B

    def member(self, end, a, b, w, h, uv, form):
        """A member from *a* to *b*: end(point, i, j) places its section's
        corner, i and j offsets across it. *form* 4 or 3 sides, or 0, a sliver."""
        sec = [(-w, -h), (w, -h), (0.0, h)] if form == 3 else [(-w, -h), (w, -h), (w, h), (-w, h)]
        A, B = [end(a, i, j) for i, j in sec], [end(b, i, j) for i, j in sec]
        return self.solid(A, B, uv) if form else self.sliver(A, B, uv)

    # ------------------------------------------------------------------ box
    def box(self):
        S, u = self.MB.Shell(), self.p.under

        def bottom(co):
            return (co[0] + X_END) * UNDER_P, UNDER_Y + (co[1] + HALF) * UNDER_P

        def low(x0, x1, front):
            if not self.p.bearing or x0 > -X_END + LOW_L - 0.1:
                return None
            x, y = R["low_front" if front else "low_rear"][:2]
            return lambda co: (x + (co[0] + X_END) * PPM, y + (co[2] - u(co[0])) * PPM)
        SEC.faces(S, u, bottom, breaks=(-X_END + LOW_L,) if self.p.bearing else (), side_uv=low)
        return S.build(self.K.builder())

    # ---------------------------------------------------------------- truss
    def truss(self, level):
        """Two chords under the box's edges on a zigzag, tied across at the
        nodes; every second panel of the zigzag on LOD3."""
        K, u, g, out = self.K, self.p.under, self.g, []
        steel, dark = K.P("steel"), K.P("steeld")
        h, lo = CHORD / 2, TRUSS
        nodes = self.p.nodes
        for s in (-1, 1):
            y = s * CHORD_Y
            out.append(self.member(lambda x, i, j, y=y: (x, y + i, u(x) - lo + h + j), nodes[0] - 0.16, nodes[-1] + 0.16,
                                   h, h, [dark, steel, steel, steel], 4))
            step = 2 if level == 3 else 1
            low = nodes[::step]
            if low[-1] != nodes[-1]:
                low = low + [nodes[-1]]
            tops = [nodes[0] - PANEL / 2] + [(a + b) / 2 for a, b in zip(low, low[1:])] + [nodes[-1] + PANEL / 2]
            for i, x in enumerate(low):
                for t, d in ((tops[i], -0.10), (tops[i + 1], 0.10)):
                    def end(q, i, j, y=y):
                        x, top = q
                        z = -g if top else -lo + CHORD + g
                        return x + i, y + j, u(x + i) + z
                    out.append(self.member(end, (x + d, False), (t - d, True), 0.08, 0.035, steel, (4, 3, 0, 0)[level]))
        inner = CHORD_Y - h - g

        def across(q, i, j):
            x, y = q
            return x + i, y, u(x + i) - lo + h + j
        if level < 3:
            for x in nodes:
                out.append(self.member(across, (x, -inner), (x, inner), 0.045, 0.045, steel, (4, 3, 0)[level]))
        if level < 2:                           # wind bracing, none where a lamp hangs
            for k, (a, b) in enumerate(zip(nodes, nodes[1:])):
                if not any(a < x < b for x in self.p.lamps):
                    s = 1 if k % 2 else -1
                    out.append(self.member(across, (a + 0.14, -s * inner), (b - 0.14, s * inner), 0.05, 0.03, steel, 4 - level))
        return out

    # -------------------------------------------------------------- trestles
    def leg_y(self, x, z):
        """A leg's axis from the middle, at height *z* of the trestle at *x*."""
        t = (z - BLOCK[2]) / (self.p.head(x) - BLOCK[2])
        return LEG_OUT + (LEG_IN - LEG_OUT) * t

    def trestle(self, x, level):
        K, g, out = self.K, self.g, []
        u, top, cap = self.p.under, self.p.head(x), self.p.cap_z(x)
        rail, dark = K.P("rail"), K.P("raild")
        # the cap, a box beam, and a shoe under each chord
        w = 0.13
        ring, skins = [(-w, 0), (w, 0), (w, CAP_H), (-w, CAP_H)], [dark, rail, rail, rail]
        out.append(self.solid(*([(x + i, y, top + j) for i, j in ring] for y in (-CAP_Y, CAP_Y)), skins, rail))
        for s in (-1, 1) if level < 3 else ():
            q = [(x - 0.11, cap + g), (x + 0.11, cap + g), (x + 0.11, u(x + 0.11) - TRUSS - g), (x - 0.11, u(x - 0.11) - TRUSS - g)]
            out.append(self.solid(*([(a, s * CHORD_Y + e, b) for a, b in q] for e in (-0.09, 0.09)), K.P("steeld")))
        # the legs
        foot = BLOCK[2] + (0.04 + g if level < 2 else 0.0) + g
        head = top - g
        fx, fy = R["flange"][:2]
        wx, wy = R["web"][:2]
        for s in (-1, 1):
            def flange(co):
                return fx + (co[2] - BLOCK[2]) * PPM, fy + (co[0] - x + LEG / 2) * PPM

            def web(co, s=s):
                return wx + (co[2] - BLOCK[2]) * PPM, wy + (s * co[1] - self.leg_y(x, co[2]) + LEG / 2) * PPM
            a, t, w = LEG / 2, LEG / 2 - FLANGE, WEB / 2
            if level < 2:
                ring = [(-a, -a), (a, -a), (a, -t), (w, -t), (w, t), (a, t), (a, a), (-a, a), (-a, t), (-w, t), (-w, -t), (-a, -t)]
                skins = [flange, web, dark, web, dark, web, flange, web, dark, web, dark, web]
            else:
                ring, skins = [(-a, -a), (a, -a), (a, a), (-a, a)], [flange, web, flange, web]
            out.append(self.solid(*([(x + i, s * self.leg_y(x, z) + j, z) for i, j in ring] for z in (foot, head)), skins, dark))
            if level < 2:
                y = s * self.leg_y(x, BLOCK[2])
                out.append(K.box(x - 0.20, x + 0.20, y - 0.20, y + 0.20, BLOCK[2] + g, BLOCK[2] + 0.04, dark))
            out.append(self.block(x, s * LEG_OUT, level))
        return out + self.braces(x, foot, head, (4, 3, 0, 0)[level])

    def braces(self, x, foot, head, form):
        """Level ties between the legs, and in each bay two diagonals that
        pass each other either side of the ties' middle."""
        rail, out = self.K.P("rail"), []
        bays = 2 if head - foot > 5.0 else 1
        zs = [foot + 0.45] + ([foot + 0.45 + 0.53 * (head - foot - 0.8)] if bays == 2 else []) + [head - 0.35]

        def end(q, i, j):
            s, z, dx = q
            return x + dx + i, s * (self.leg_y(x, z + j) - LEG / 2 - 2 * self.g), z + j
        for z in zs[:-1]:
            out.append(self.member(end, (-1, z, 0.0), (1, z, 0.0), 0.05, 0.055, rail, form))
        for a, b in zip(zs, zs[1:]):
            for s in (-1, 1):
                out.append(self.member(end, (-s, a + 0.22, 0.085 * s), (s, b - 0.12, 0.085 * s), 0.028, 0.05, rail, form))
        return out

    def block(self, x, y, level):
        """A concrete block, its top edges bevelled on the near tiers."""
        K, (a, b, h) = self.K, BLOCK
        rx, ry, _w, _h, p = R["block"]

        B, e = K.builder(), 0.04
        rings = [(a, b, 0.0), (a, b, h - e), (a - e, b - e, h)] if level < 2 else [(a, b, 0.0), (a, b, h)]
        pts = [[(x - i, y - j, z), (x + i, y - j, z), (x + i, y + j, z), (x - i, y + j, z)] for i, j, z in rings]
        for g, (lo, hi) in enumerate(zip(pts, pts[1:])):
            for k in range(4):
                j = (k + 1) % 4
                if k % 2:
                    def fn(co):
                        return rx + (co[1] - y + b) * p, ry + co[2] * p
                else:
                    def fn(co):
                        return rx + (co[0] - x + a) * p, ry + co[2] * p
                B.face([lo[k], lo[j], hi[j], hi[k]], K.P("conct") if g else fn)
        B.face(pts[-1], K.P("conct"))
        B.face(list(reversed(pts[0])), K.P("conc"))
        return B

    # ------------------------------------------------------------- the rest
    def bearing(self):
        """The low end's concrete wall, its top along the slope."""
        if not self.p.bearing:
            return []
        x, a, b = BEARING
        u, g, K = self.p.under, self.g, self.K
        rx, ry, _w, _h, p = R["bearing"]

        def front(co):
            return rx + (co[0] - x + b) * p, ry + co[2] * p

        def side(co):
            return rx + (co[1] + b) * p, ry + co[2] * p
        ring = [(x - a, 0.0), (x + a, 0.0), (x + a, u(x + a) - g), (x - a, u(x - a) - g)]
        return [self.solid(*([(i, y, z) for i, z in ring] for y in (-b, b)), [K.P("conc"), side, K.P("conct"), side], front)]

    def lamps(self, level):
        """Two long fittings between the truss's chords, over the clear bay."""
        K, u, out = self.K, self.p.under, []
        lit, cab = K.P("lamp"), K.P("cab")
        lo, hi, w = -TRUSS + 0.05, -TRUSS + 0.19, 0.11
        for x in self.p.lamps:
            ring = [(-w, lo), (w, lo), (w, lo + 0.08), (w - 0.03, hi), (-w + 0.03, hi), (-w, lo + 0.08)]
            skins = [lit, lit, cab, cab, cab, lit]
            if level > 1:
                ring, skins = [(-w, lo), (w, lo), (w, hi), (-w, hi)], [lit, lit, cab, lit]
            out.append(self.solid(*([(x + e, y, u(x + e) + z) for y, z in ring] for e in (-0.6, 0.6)), skins, cab))
            for e in (-0.4, 0.4) if level < 2 else ():
                def hang(z, i, j, q=x + e):
                    return q + i, j, u(q + i) + z
                out.append(self.member(hang, hi + self.g, -self.g, 0.02, 0.02, cab, 4 - level))
        return out

    def fire_main(self, level):
        """A dry riser for the fire brigade: out of the box's floor and down
        beside a leg to a red cabinet over the block."""
        x0, K, g = self.p.riser, self.K, self.g
        x, y0 = x0 - 0.30, 1.40
        w, h, d = CABINET
        z0 = BLOCK[2] + 0.12
        head, u = self.p.head(x0), self.p.under
        t = (y0 - LEG_OUT) / (LEG_IN - LEG_OUT)
        bend = BLOCK[2] + t * (head - BLOCK[2])
        z1 = z0 + h + 0.10
        y1, yc = self.leg_y(x0, z1), self.leg_y(x0, z0 + h / 2)
        rx, ry, _w, _h, p = R["cabinet"]

        def door(co):
            return rx + (co[0] - x + w / 2) * p, ry + (co[2] - z0) * p
        c = K.P("fire")
        out = [K.box(x - w / 2, x + w / 2, -yc - d / 2, -yc + d / 2, z0, z0 + h, [door, c, c, c], c)]
        top = u(x - 0.05) - g if self.p.tan else u(x) - g
        n = (8, 6, 4, 3)[level]
        r = self.MB.true_r(0.05, n)
        out.append(K.pipe([(x, -y0, top - 0.012), (x, -y0, bend), (x, -y1, z1), (x, -y1, z0 + h + g)], r, n, K.P("rail"),
                          smooth=level < 2))
        return out

    # ------------------------------------------------------------- the tier
    def tier(self, level):
        groups = {"box": [self.box()], "truss": self.truss(level),
                  "trestles": [B for x in self.p.trestles for B in self.trestle(x, level)], "bearing": self.bearing(),
                  "lamps": self.lamps(level), "main": self.fire_main(level)}
        if os.environ.get("TRIS"):
            print("TRIS", level, {k: sum(len(f.verts) - 2 for B in v for f in B.bm.faces) for k, v in groups.items()})
        return self.MB.assemble("%s_LOD%d" % (self.p.name, level), [B for v in groups.values() for B in v])


# ==================================================================== checks
def check_layout(piece):
    """What has to agree before any geometry is worth looking at."""
    bad, b = [], BLOCK
    if piece.under(-X_END) != piece.low or abs(piece.under(X_END) - piece.high) > 1e-9:
        bad.append("the section is not at its docking heights")
    if abs((2 * X_END) / MK.RIB - round(2 * X_END / MK.RIB)) > 1e-9:
        bad.append("the ribs do not run on across a joint")
    if LEG_OUT + b[1] > 2.5 or LEG_OUT + b[1] < 2.4:
        bad.append("the blocks reach %.2f m from the middle" % (LEG_OUT + b[1]))
    if piece.clear_height() < (8.0 if piece.tan == 0.0 else 5.0):
        bad.append("only %.2f m clear in the open bay" % piece.clear_height())
    if piece.tan == 0.0 and piece.clear[1] - piece.clear[0] < 16.0:
        bad.append("the open bay is %.2f m wide" % (piece.clear[1] - piece.clear[0]))
    for x in piece.trestles:
        if abs(x) + b[0] > X_END - 1.0:
            bad.append("the trestle at %.2f stands within 1 m of the end" % x)
        if piece.clear[0] < x + b[0] - 1e-6 and x - b[0] + 1e-6 < piece.clear[1]:
            bad.append("the trestle at %.2f stands in the open bay" % x)
        if min(abs(x - n) for n in piece.nodes) > 1e-6:
            bad.append("the trestle at %.2f is not under a node" % x)
        if piece.head(x) - b[2] > LEG_L:
            bad.append("the legs at %.2f are longer than their picture" % x)
    if piece.bearing and piece.nodes[0] - PANEL / 2 - 0.1 < BEARING[0] + BEARING[1]:
        bad.append("the truss meets the bearing")
    return bad


# ===================================================================== facts
def footprint(piece):
    """What the gallery stands on and over, as one outline: the strip under
    its box, widened to the blocks at each trestle."""
    a, w = BLOCK[0], LEG_OUT + BLOCK[1]
    line = [(-X_END, -HALF)]
    for x in piece.trestles:
        x0, x1 = round(x - a, 3), round(x + a, 3)
        line += [(x0, -HALF), (x0, -w), (x1, -w), (x1, -HALF)]
    line.append((X_END, -HALF))
    return line + [(x, -y) for x, y in reversed(line)]


def facts(piece):
    """The facts sidecar's per-piece half: no door and no occupied floor; the
    open bay between the trestles is a passage across the plan, as wide as
    the blocks and, on the slope, the 5.5 m mark leave it."""
    import model_facts
    w = LEG_OUT + BLOCK[1]
    x0, x1 = (round(v, 3) for v in piece.clear)
    return {"hero": False, "dwellings": 0, "footprint": footprint(piece), "storeys": [], "doors": [],
            "passages": [model_facts.lane_passage("under_gallery", ((x0 + x1) / 2, -w), (0.0, 1.0), round(x1 - x0, 2) - 0.01,
                                                  2 * w, int(piece.clear_height() * 100 + 1e-6) / 100)]}


# ==================================================================== asset
def piece_asset(here, role):
    """(Asset, build_all, facts) for the piece of *role*, a key of PIECES."""
    import asset_build
    asset_build.check_toolchain()
    piece = PIECES[role]
    A = asset_build.Asset(piece.name, here, VARIANTS, DEFAULT_VARIANT, tint=LIT_FACTOR)
    build = Build(piece)

    def build_all():
        return A.build_all(lambda: check_layout(piece), build.tier)
    return A, build_all, (lambda: facts(piece))


if __name__ == "__main__":
    if sys.argv[1:] == ["export"]:
        for path in export():
            print(os.path.normpath(path))
    else:
        print(__doc__)
