# SPDX-License-Identifier: GPL-3.0-or-later

"""Albedo, ORM, normal and emission atlas for pistetalo_lasiparvekkeet, and
the layout build.py maps into.

build.py imports the levels, openings, positions and region rects from here,
so the pixel layout and the UVs cannot drift apart. Importing this module only
defines those constants; the painting runs when paint() is called and is
rasterised by scripts/atlas.py (numpy and scipy; Pillow to save). The windows
and the loggia's back wall come from scripts/element_facade.py.

    python3 facade_atlas.py export      # writes every map into ./export

A trim sheet, rows from the bottom:

    y    3 ..   41   PLINTH  cast concrete, z 0 .. 0.60
    y   56 ..  248   WHITE   brick-tiled elements, one storey, periodic in V
    y  264 ..  456   RENDER  coloured render, one storey, periodic in V
    y  470 ..  510   ROOF    standing seam sheet, V compressed down the slope
    y  518 ..  534   EDGE    the roof plate's edge
    y  544 ..  850   unique  balcony storey, loggia, entrance, windows, patches
    y  858 .. 1022   the far tiers' storeys and whole balcony stack

Every band spans the full width and tiles in U. The two wall bands hold one
3.00 m storey each and repeat at every floor, so they carry no weather that
follows height.
"""

import os
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                "..", "..", "..", "scripts"))
import atlas  # noqa: E402
import brickwork  # noqa: E402
import door_floor as DF  # noqa: E402
import element_facade as EF  # noqa: E402
import glazing  # noqa: E402
import weathering  # noqa: E402

ASSET = "pistetalo_lasiparvekkeet"
ATLAS = 1024
PPM = 64.0

# ------------------------------------------------------------ levels, metres
STOREY = 3.0
FLOORS = tuple(3.0 * k for k in range(1, 8))      # seven residential storeys
FULL = FLOORS[:-1]              # the six with balconies; the last is set back
Z_PLINTH = 0.60
Z_DECK, Z_PARAPET = 20.95, 21.95                  # the roof terrace, its upstand
Z_TOP_FAR = 25.10               # what the far tiers' top storey regions reach

# ------------------------------------------------------------------ the plan
W_BAY, W_SHOULDER, W_RETURN, W_SIDE = 10.80, 5.40, 1.60, 14.60
SET_BACK = 1.50
TOP_BAY, TOP_SHOULDER, TOP_SIDE = W_BAY - 2 * SET_BACK, W_SHOULDER, W_SIDE - 2 * SET_BACK

# ------------------------------------------------------------------ openings
# kind -> (width, height)
OPENINGS = {"wide": (2.10, 1.50), "pair_a": (1.40, 1.50), "pair_b": (1.40, 1.50),
            "stair": (1.00, 1.50), "slot": (1.20, 0.50), "terrace": (1.50, 2.20)}
SILL, SLOT_SILL = 0.90, 1.90    # over the floor; every head at 2.40
TERRACE_SILL = 0.05
ENTRANCE, LOBBY = (3.60, 2.60), 1.50
LEAF_W, LEAF_H = 1.00, 2.10

# What each wall holds, (kind, metres from the viewer's left): the residential
# storeys, the ground storey and the set-back storey.
STOREYS = {
    "front": (("wide", 1.90), ("stair", 5.40), ("wide", 8.90)),
    "rear": (("wide", 1.90), ("slot", 5.40), ("wide", 8.90)),
    "east": (("wide", 2.75), ("wide", 11.85)),
    "west": (("pair", 2.00), ("pair", 5.50), ("pair", 9.10), ("pair", 12.60)),
}
GROUND = {
    "front": (("slot", 1.80), ("slot", 9.00)),
    "rear": (("slot", 1.80), ("slot", 5.40), ("slot", 9.00)),
    "side": (("slot", 2.00), ("slot", 5.50), ("slot", 9.10), ("slot", 12.60)),
    "shoulder": (("slot", 2.70),),
}
TOPS = {"front": (("terrace", 2.00), ("terrace", 5.80)),
        "side": (("terrace", 2.40), ("terrace", 9.20)),
        "shoulder": (("terrace", 2.70),)}

# --------------------------------------------------------------- the balconies
SLAB, DROP, RAIL = 0.25, 0.05, 1.30     # slab thickness; its top under the floor;
                                        # the parapet's head over the slab's foot
STACK_W, STACK_D = 4.80, 1.60
Z_STACK0 = FULL[0] - DROP - SLAB        # 2.70, the lowest slab's underside
Z_STACK1 = Z_STACK0 + STOREY * len(FULL)                # 20.70, under the lid slab
LOGGIA = (5.50, 9.10)                   # along the east wall
LOGGIA_D = 1.50
EAST_FOOT = Z_STACK0 - FULL[0]            # the far east storey starts at a slab's foot
SPEC = EF.Balcony(drop=DROP, slab=SLAB, front=RAIL - SLAB, thick=0.08, lip=0.06)

# --------------------------------------------------------------- atlas bands
ROWS = int(STOREY * PPM)
PLINTH_Y0, PLINTH_H = 3.0, Z_PLINTH * PPM
WHITE_Y0, REN_Y0, PAD = 56, 264, 8
ROOF_Y0, ROOF_H = 470.0, 40.0
EDGE_Y0, EDGE_H = 518.0, 16.0           # the plate's edge, 0.25 m
COURSES = 38                            # brick tile courses a storey
U1, U2, F1, F2, F3 = 544.0, 744.0, 858.0, 911.0, 964.0
PPF = 15.0                      # the far storeys
PPS = 32.0 / STOREY             # the far stack: a storey is two texels of mip 4


def _px(w, h, q=PPM):
    return w * q, h * q


REGIONS = {
    "front": (4.0, U1) + _px(STACK_W, STOREY),
    "side": (320.0, U1) + _px(STACK_D, STOREY),
    "back": (431.0, U1) + _px(LOGGIA[1] - LOGGIA[0], STOREY - SLAB),
    "entrance": (670.0, U1) + _px(*ENTRANCE),
    "terrace": (909.0, U1) + _px(*OPENINGS["terrace"]),
    "slot": (909.0, U1 + 149.0) + _px(*OPENINGS["slot"]),
    "wide": (4.0, U2) + _px(*OPENINGS["wide"]),
    "pair_a": (147.0, U2) + _px(*OPENINGS["pair_a"]),
    "pair_b": (245.0, U2) + _px(*OPENINGS["pair_b"]),
    "stair": (343.0, U2) + _px(*OPENINGS["stair"]),
    "loggia": (416.0, U2) + _px(LOGGIA[1] - LOGGIA[0], RAIL),
}
FLOOR = DF.Floor(655.0, U2, ENTRANCE[0], LOBBY)
TOP_H = Z_TOP_FAR - Z_DECK
FAR = {     # name -> (x, y, metres wide, metres high)
    "front": (4.0, F1, W_BAY, STOREY), "west": (174.0, F1, W_SIDE, STOREY),
    "east": (401.0, F1, W_SIDE, STOREY),
    "g_front": (4.0, F2, W_BAY, STOREY), "g_rear": (174.0, F2, W_BAY, STOREY),
    "g_side": (344.0, F2, W_SIDE, STOREY),
    "rear": (629.0, 928.0, W_BAY, STOREY),
    "g_shoulder": (799.0, 928.0, W_SHOULDER, STOREY),
    "g_return": (888.0, 928.0, W_RETURN, STOREY),
    "t_front": (629.0, F1, TOP_BAY, TOP_H), "t_side": (754.0, F1, TOP_SIDE, TOP_H),
    "t_shoulder": (936.0, F1, TOP_SHOULDER, TOP_H),
}
# the whole stack for the last tier, lying down: U up the stack, V across it;
# both start on mip 4's grid, so every floor filters alike
H_STACK = Z_DECK - Z_STACK0
STACK_FAR = (16.0, F3, H_STACK * PPS, STACK_W * PPS)
STACK_FAR_SIDE = (240.0, F3, H_STACK * PPS, STACK_D * PPS)
PATCHES = {name: (896.0 + 18.0 * (i % 7), U2 + 2.0 + 18.0 * (i // 7), 8.0, 8.0)
           for i, name in enumerate((
               "reveal", "reveal_ren", "sill", "blank", "soffit", "under", "ledge",
               "coping", "inner_white", "inner_ren", "deck", "post", "lobby", "ceiling",
               "hatch", "vent", "cap", "cheek", "floor", "l_soffit", "rim",
               "l_inner", "plain_white", "plain_ren", "stack_top", "trim"))}

# -------------------------------------------------------------- material ids
WHITE = EF.WALL
(RENDER, GREEN, BGLASS, ALU, MORTAR, PLINTH, ROOF, SLABS, LOBBY_ID, SOFFIT, DECK) = range(32, 43)
SURFACE = dict(EF.SURFACE)
SURFACE.update({
    WHITE: (0.72, 0.0), MORTAR: (0.92, 0.0), RENDER: (0.90, 0.0), GREEN: (0.24, 0.0),
    BGLASS: (0.17, 0.0), ALU: (0.42, 0.0), PLINTH: (0.90, 0.0), ROOF: (0.46, 0.0),
    SLABS: (0.80, 0.0), LOBBY_ID: (0.80, 0.0), SOFFIT: (0.70, 0.0), DECK: (0.90, 0.0),
    EF.FLOOR: DF.SURFACE, EF.SASH: (0.44, 0.0)})

# ------------------------------------------------------------------ palettes
VARIANTS = {
    "white_grey": {"white": (216, 215, 209), "render": (132, 134, 133), "back": (186, 186, 181)},
    "white_yellow": {"white": (217, 214, 204), "render": (198, 172, 124), "back": (212, 198, 164)},
    "white_salmon": {"white": (217, 213, 204), "render": (182, 140, 121), "back": (203, 178, 164)},
    "cream_blue_grey": {"white": (218, 206, 178), "render": (116, 130, 143),
                        "back": (186, 192, 196)},
}
DEFAULT_VARIANT = "white_grey"
FIXED = dict(EF.FIXED)
FIXED.update({
    EF.GLASS: glazing.BASE, EF.SASH: (214, 213, 207), EF.METAL: (176, 178, 177),
    EF.DOOR: (150, 154, 154), EF.FLOOR: DF.COLOUR, GREEN: (108, 136, 129),
    BGLASS: (68, 89, 89), ALU: (178, 184, 183), PLINTH: (138, 137, 132),
    ROOF: (184, 188, 188), SLABS: (218, 217, 211), LOBBY_ID: (150, 150, 145),
    SOFFIT: (206, 205, 198), DECK: (148, 145, 138)})
BAND_IDS = {
    "PLINTH": ((0, 45), {PLINTH}),
    "WHITE": ((WHITE_Y0 - PAD, WHITE_Y0 + ROWS + PAD), {WHITE, MORTAR, EF.JOINT}),
    "RENDER": ((REN_Y0 - PAD, REN_Y0 + ROWS + PAD), {RENDER}),
    "ROOF": ((466, 513), {ROOF}),
    "EDGE": ((516, 536), {ROOF, ALU}),
}
# the far tiers' plain wall, matched to what the bands average to
FAR_WHITE, FAR_RENDER = 0.965, 1.01


def m(v):
    """Metres -> pixels."""
    return v * PPM


# =================================================================== bands
def paint_plinth(c):
    y0, h = PLINTH_Y0, PLINTH_H
    c.paint(0, ATLAS, y0 - 3, y0 + h + 3, PLINTH, 1.0, 1.0, height=0.0)
    for x in range(4):
        xx = x * 256.0
        c.paint(max(xx - 0.6, 0), xx + 0.6, y0 - 3, y0 + h + 3, PLINTH, 0.78, 0.8, height=-0.008)
    c.mul(0, ATLAS, y0 + h - 1.5, y0 + h + 3, 0.84, ao=0.82)


def paint_white(c):
    """Elements faced with white brick tiles in the mould: 38 courses to a
    storey, a sealed joint on every floor and every 4.0 m along."""
    y0, a, b = WHITE_Y0, WHITE_Y0 - PAD, WHITE_Y0 + ROWS + PAD
    sy, sx, Y, X = c.field(0, ATLAS, a, b)
    r, k, bed, perp = brickwork.bond(Y, X, y0, ROWS / COURSES, 16.0, 64, joint=0.9)
    rr = r % COURSES
    joint = bed | perp
    c.mid[sy, sx] = np.where(joint, MORTAR, WHITE)
    c.shade[sy, sx] = np.where(joint, 0.88, 0.95 + 0.10 * atlas.hash_unit(k, rr, 31))
    c.ao[sy, sx] = np.where(joint, 0.85, 1.0)
    c.height[sy, sx] = np.where(joint, 0.0, 0.004)
    half = EF.JOINT_W * PPM / 2.0
    d = np.minimum(np.abs((X + 128.0) % 256.0 - 128.0),
                   np.abs((Y - y0 + ROWS / 2.0) % ROWS - ROWS / 2.0))
    gap = d < half
    c.mid[sy, sx] = np.where(gap, EF.JOINT, c.mid[sy, sx])
    c.shade[sy, sx] = np.where(gap, 1.0, c.shade[sy, sx])
    c.height[sy, sx] = np.where(gap, -0.006, c.height[sy, sx])
    c.ao[sy, sx] = np.where(gap, 0.7, c.ao[sy, sx])


def paint_render(c):
    """Coloured render, a shallow reveal bead on every floor line."""
    y0, a, b = REN_Y0, REN_Y0 - PAD, REN_Y0 + ROWS + PAD
    c.paint(0, ATLAS, a, b, RENDER, 1.0, 1.0)
    sy, sx, Y, _X = c.field(0, ATLAS, a, b)
    grain = 0.7 * atlas.noise(c, 21, 0.6)[sy, sx] + 0.4 * atlas.noise(c, 22, 1.6)[sy, sx]
    c.height[sy, sx] = 0.0009 * grain
    c.shade[sy, sx] = (1.0 + 0.012 * grain) * (1.0 + 0.016 * atlas.noise(c, 24, 24.0)[sy, sx])
    gap = np.abs((Y - y0 + ROWS / 2.0) % ROWS - ROWS / 2.0) < 0.8
    c.shade[sy, sx] = np.where(gap, 0.74, c.shade[sy, sx])
    c.height[sy, sx] = np.where(gap, -0.008, c.height[sy, sx])
    c.ao[sy, sx] = np.where(gap, 0.75, 1.0)


def paint_roof(c):
    y0, h = ROOF_Y0, ROOF_H
    sy, sx, _Y, X = c.field(0, ATLAS, y0 - 3, y0 + h + 3)
    dx = (X - 16.0) % 32.0
    dx = np.minimum(dx, 32.0 - dx)
    tray = np.floor((X - 16.0) / 32.0).astype(np.int64) % 32
    foot = (dx >= 1.1) & (dx < 2.3)
    c.mid[sy, sx] = ROOF
    c.shade[sy, sx] = (1.0 + 0.06 * (atlas.hash_unit(5, tray) - 0.5)) * np.where(foot, 0.86, 1.0)
    c.height[sy, sx] = 0.025 * np.clip((1.6 - dx) / 0.8, 0.0, 1.0)
    c.ao[sy, sx] = np.where(foot, 0.85, 1.0)
    # the plate's edge: a folded sheet fascia under the roof sheet's drip
    y0, h = EDGE_Y0, EDGE_H
    c.paint(0, ATLAS, y0 - 2, y0 + h + 2, ALU, 1.14, 1.0, height=0.0)
    c.paint(0, ATLAS, y0 + h - 4.0, y0 + h + 2, ROOF, 1.06, 1.0, height=0.018)
    c.mul(0, ATLAS, y0 + h - 5.0, y0 + h - 4.0, 0.74, ao=0.8)
    c.mul(0, ATLAS, y0 - 2, y0 + 1.0, 0.84, ao=0.85)
    for x in range(0, ATLAS, 128):
        c.mul(x, x + 0.8, y0 - 2, y0 + h - 4.0, 0.82)


# ================================================================ openings
def paint_windows(c):
    for name, vent, side in (("wide", 0.62, "left"), ("pair_a", 0.50, "right"),
                             ("pair_b", 0.50, "left"), ("stair", 0, None), ("slot", 0, None)):
        x, y, _w, _h = REGIONS[name]
        EF.paint_window(c, x, y, *OPENINGS[name], PPM, vent=vent, side=side, bleed=3)
    # the wide windows' third light
    x, y, w, h = REGIONS["wide"]
    _mullion(c, x + w - m(0.62), y + 0.045 * PPM, h - 0.045 * PPM, m(0.055))
    x, y, w, h = REGIONS["terrace"]
    _terrace(c, x, y, PPM)


def _mullion(c, x, y, h, f, fine=True):
    c.paint(x - f, x + f, y, y + h, EF.SASH, 1.0, 1.0, height=0.012 if fine else 0.0)
    if fine:
        c.mul(x - 0.35, x + 0.35, y, y + h, 0.62, ao=0.75)


def _terrace(c, x, y, q, fine=True):
    """A glazed door and a fixed light beside it, onto the roof terrace."""
    w, h = _px(*OPENINGS["terrace"], q)
    f = max(0.06 * q, 0.9)
    b = 3 if fine else 0
    c.paint(x - b, x + w + b, y - b, y + h + b, EF.SASH, 0.96, 0.95, height=0.0)
    cut = x + 0.85 * q
    for a, z, k in ((x, cut, 0.30), (cut, x + w, 0.12)):
        if fine:
            c.bevel(a, z, y, y + h, 0.012, 0.9)
        c.paint(a + 1.2 * f, z - 1.2 * f, y + k * q, y + h - 1.2 * f, EF.GLASS, 1.0, 0.9,
                height=0.0)
    if fine:
        c.mul(cut - 0.35, cut + 0.35, y, y + h, 0.62, ao=0.75)
        c.paint(cut - 4.5, cut - 2.5, y + 1.0 * q, y + 1.16 * q, EF.HANDLE, 0.9, 0.9, height=0.03)


def _entrance(c, x, y, q, fine=True):
    """The street door's screen: light metal frames, a glazed leaf on the
    axis, two lights to either side and a transom row over them all."""
    w, h = _px(*ENTRANCE, q)
    f = 0.06 * q
    head = y + LEAF_H * q
    lx0, lx1 = x + (w - LEAF_W * q) / 2.0, x + (w + LEAF_W * q) / 2.0
    b = 3 if fine else 0
    c.paint(x - b, x + w + b, y - b, y + h + b, EF.DOOR, 1.16, 0.85, height=0.0)

    def pane(a, z, y0, y1):
        c.paint(a, z, y0, y1, EF.GLASS, 1.0, 0.8, height=0.0)
        if fine:
            c.mul(a, z, y1 - 1, y1, 0.82, ao=0.75)
    for a, z in ((x, lx0), (lx1, x + w)):
        mid = (a + z) / 2.0
        for p, r in ((a, mid), (mid, z)):
            pane(p + f / 1.4, r - f / 1.4, y + 0.30 * q, head - f / 2.0)
            pane(p + f / 1.4, r - f / 1.4, head + f / 2.0, y + h - f)
    pane(lx0 + f / 1.4, lx1 - f / 1.4, head + f / 2.0, y + h - f)
    c.paint(lx0, lx1, y, head, EF.DOOR, 0.86, 0.85, height=0.018 if fine else 0.0)
    pane(lx0 + 0.11 * q, lx1 - 0.11 * q, y + 0.30 * q, head - 0.11 * q)
    if fine:
        for a in (lx0, lx1):
            c.mul(a - 0.4, a + 0.4, y, head, 0.55, ao=0.7)
        c.mul(lx0, lx1, head - 0.4, head + 0.4, 0.55, ao=0.7)
        c.paint(lx1 - 0.10 * q, lx1 - 0.06 * q, y + 0.85 * q, y + 1.45 * q, EF.HANDLE, 1.0, 1.0,
                height=0.045)
        c.paint(x, x + w, y, y + 1.4, EF.METAL, 0.7, 0.7)


# ================================================================ balconies
class Pen:
    """Paints in metres on a region whose corner is (x, y) at *q* px a metre;
    *lying* turns it: u runs up the sheet and v to its right."""

    def __init__(self, c, x, y, q, lying=False):
        self.c, self.x, self.y, self.q, self.lying = c, x, y, q, lying

    def rect(self, u0, u1, v0, v1):
        if self.lying:
            u0, u1, v0, v1 = v0, v1, u0, u1
        q = self.q
        return self.x + u0 * q, self.x + u1 * q, self.y + v0 * q, self.y + v1 * q

    def paint(self, u0, u1, v0, v1, *a, **k):
        self.c.paint(*self.rect(u0, u1, v0, v1), *a, **k)

    def mul(self, u0, u1, v0, v1, *a, **k):
        self.c.mul(*self.rect(u0, u1, v0, v1), *a, **k)


def balcony(p, w, v0, panels, lights, seed, fine=True, ends=(True, True), slab=SLAB):
    """One storey of a glazed balcony, *w* metres wide, from its slab's foot
    at *v0*: the white slab edge, *panels* blue-green parapet panels under a
    metal rail, and *lights* folding panes of tinted glass over it, all of it
    opaque. *ends*: a corner post at the left, at the right."""
    b = 2.0 / p.q
    top, rail = v0 + STOREY, v0 + RAIL
    px = 1.0 / p.q
    p.paint(-b, w + b, v0, top + (b if fine else 0.0), BGLASS, 1.0, 0.95, height=0.0)
    p.paint(-b, w + b, v0 + slab, rail, GREEN, 1.0, 0.95, height=0.008 if fine else 0.0)
    p.paint(-b, w + b, v0 - (b if fine else 0.0), v0 + slab, SLABS, 1.0, 1.0, height=0.0)
    for i in range(lights):
        a, z = w * i / lights, w * (i + 1) / lights
        tone = 0.86 + 0.30 * float(atlas.hash_unit(seed, i, 7))
        p.paint(a, z, rail, top - 0.07, BGLASS, tone)
        # the balcony's own ceiling and parapet darken what stands behind
        p.mul(a, z, top - 0.55, top - 0.07, 0.86)
    if fine:
        for i in range(1, lights):
            u = w * i / lights
            p.paint(u - 0.5 * px, u + 0.5 * px, rail, top - 0.07, ALU, 0.72, 0.9)
        p.paint(-b, w + b, top - 0.07, top + b, ALU, 0.92, 0.85, height=0.012)
        for i in range(1, panels):
            u = w * i / panels
            p.paint(u - 1.1 * px, u + 1.1 * px, v0 + slab, rail, ALU, 0.92, 0.95, height=0.014)
        p.mul(-b, w + b, v0 + slab, v0 + slab + 1.6 * px, 0.62, ao=0.75)
        p.mul(-b, w + b, v0 - b, v0 + 0.8 * px, 0.86, ao=0.9)
    post = 0.055 if fine else 0.07
    for on, u in ((ends[0], 0.0), (ends[1], w - post)):
        if on:
            p.paint(u - (b if u == 0.0 else 0.0), u + post + (b if u else 0.0), v0 + slab, top,
                    ALU, 0.96, 1.0, height=0.012 if fine else 0.0)
    r = 0.06 if fine else 0.09
    p.paint(-b, w + b, rail - r, rail, ALU, 1.10, 1.0, height=0.030 if fine else 0.0)
    if fine:
        p.mul(-b, w + b, rail - r - px, rail - r, 0.80, ao=0.85)


def paint_balconies(c):
    x, y, _w, _h = REGIONS["front"]
    balcony(Pen(c, x, y, PPM), STACK_W, 0.0, 6, 8, 51)
    x, y, _w, _h = REGIONS["side"]
    balcony(Pen(c, x, y, PPM), STACK_D, 0.0, 2, 3, 52)
    # the whole stack, lying, with the lid slab over the last storey
    for (x, y, _w, _h), w, n, seed in ((STACK_FAR, STACK_W, 8, 51),
                                       (STACK_FAR_SIDE, STACK_D, 3, 52)):
        p = Pen(c, x, y, PPS, lying=True)
        b = 2.0 / PPS
        p.paint(-b, w + b, -b, H_STACK + b, SLABS, 1.0, 1.0, height=0.0)
        for k in range(len(FULL)):
            balcony(p, w, STOREY * k, 0, n, seed, fine=False, slab=0.30)
        p.paint(-b, w + b, H_STACK - SLAB, H_STACK + b, SLABS, 1.0, 1.0, height=0.0)
    # the loggia: a front of the same panels, and the flat's wall behind it
    x, y, w, h = REGIONS["loggia"]
    wide = LOGGIA[1] - LOGGIA[0]
    p, px = Pen(c, x, y, PPM), 1.0 / PPM
    p.paint(-2 * px, wide + 2 * px, SLAB, RAIL + 2 * px, GREEN, 1.0, 0.95, height=0.008)
    p.paint(-2 * px, wide + 2 * px, -2 * px, SLAB, SLABS, 1.0, 1.0, height=0.0)
    p.mul(-2 * px, wide + 2 * px, SLAB, SLAB + 1.6 * px, 0.62, ao=0.75)
    for i in range(5):
        u = wide * i / 4.0
        p.paint(u - 1.2 * px, u + 1.2 * px, SLAB, RAIL, ALU, 0.92, 0.95, height=0.014)
    p.paint(-2 * px, wide + 2 * px, RAIL - 0.06, RAIL + 2 * px, ALU, 1.10, 1.0, height=0.030)
    x, y, _w, _h = REGIONS["back"]
    EF.paint_back(c, x, y, wide, STOREY - SLAB, PPM, door="left", shade=0.96, ao=0.66)


# =============================================================== far tiers
def far_items(c, x, y, q, items, floor=0.0):
    """Openings (kind, s) painted at *q* px a metre on a region whose foot is
    *floor* metres over (or under) the storey's floor."""
    for i, (kind, s) in enumerate(items):
        if kind == "pair":
            kind = ("pair_a", "pair_b")[i % 2]
        w, h = OPENINGS[kind]
        z = {"slot": SLOT_SILL, "terrace": TERRACE_SILL}.get(kind, SILL) - floor
        a = x + (s - w / 2.0) * q
        if kind == "terrace":
            _terrace(c, a, y + z * q, q, fine=False)
            continue
        vent, side = {"wide": (0.62, "left"), "pair_a": (0.50, "right"),
                      "pair_b": (0.50, "left")}.get(kind, (0, None))
        EF.paint_window(c, a, y + z * q, w, h, q, vent=vent, side=side, fine=False, bleed=0)
        if kind == "wide":
            _mullion(c, a + (w - 0.62) * q, y + z * q, h * q, 0.055 * q, fine=False)


def paint_far(c):
    q = PPF
    for name, (x, y, w, h) in FAR.items():
        white = name in ("front", "rear", "g_front", "g_rear", "g_return")
        mid, tone = (WHITE, FAR_WHITE) if white else (RENDER, FAR_RENDER)
        c.paint(x - 3, x + w * q + 3, y - 3, y + h * q + 3, mid, tone, 0.98, height=0.0)
        if name.startswith("t_"):
            kind = TOPS[name[2:]]
            c.mul(x - 3, x + w * q + 3, y + (24.0 - Z_DECK) * q - 0.45,
                  y + (24.0 - Z_DECK) * q + 0.45, 0.9)
            far_items(c, x, y, q, kind, floor=Z_DECK - FLOORS[-1])
            continue
        foot = EAST_FOOT if name == "east" else 0.0
        for v in ((-foot * q,) if foot else (0.0, h * q)):
            c.mul(x - 3, x + w * q + 3, y + v - 0.45, y + v + 0.45, 0.88)
        if name.startswith("g_"):
            c.paint(x - 3, x + w * q + 3, y - 3, y + Z_PLINTH * q, PLINTH, 0.95, 0.95)
            far_items(c, x, y, q, GROUND.get(name[2:], ()))
        else:
            far_items(c, x, y, q, STOREYS[name], floor=foot)
    x, y, w, _h = FAR["g_front"]
    a = x + (w - ENTRANCE[0]) / 2.0 * q
    _entrance(c, a, y, q, fine=False)
    c.mul(a, a + ENTRANCE[0] * q, y, y + ENTRANCE[1] * q, 0.72, ao=0.5)
    # the loggia on the wall plane: slab edge, panels, the dark opening; the
    # east region starts at its slab's foot, not at the floor
    x, y, _w, _h = FAR["east"]
    a, b = x + LOGGIA[0] * q, x + LOGGIA[1] * q
    zf, zr, zc = SLAB * q, RAIL * q, STOREY * q
    c.paint(a, b, y + zr, y + zc, EF.BACK, 0.13, 0.42)
    c.paint(a + 0.16 * q, a + 1.0 * q, y + zr, y + 2.47 * q, EF.DEEP, 0.40, 0.4)
    c.paint(a + 1.1 * q, a + 2.8 * q, y + zr, y + 2.47 * q, EF.DEEP, 0.40, 0.4)
    c.paint(a, b, y + zf, y + zr, GREEN, 0.96, 0.95)
    c.paint(a, b, y + zr - 0.09 * q, y + zr, ALU, 1.10, 1.0)
    c.paint(a, b, y - 3, y + zf, SLABS, 0.98, 1.0)
    c.paint(a, b, y + zc, y + zc + 3, SLABS, 0.98, 1.0)


def paint_patches(c):
    atlas.paint_patches(c, PATCHES, {
        "reveal": (WHITE, 0.88, 0.75), "reveal_ren": (RENDER, 0.88, 0.75),
        "sill": (EF.METAL, 0.95, 0.85), "blank": (EF.BLANK, 1.0, 0.5),
        "soffit": (SOFFIT, 0.96, 0.75), "under": (SOFFIT, 0.90, 0.62),
        "ledge": (SLABS, 0.98, 0.95), "coping": (ALU, 1.08, 1.0),
        "inner_white": (WHITE, 0.94, 0.85), "inner_ren": (RENDER, 0.95, 0.85),
        "deck": (DECK, 1.0, 0.85), "post": (ALU, 1.04, 0.92),
        "lobby": (LOBBY_ID, 0.94, 0.62), "ceiling": (SOFFIT, 0.90, 0.58),
        "hatch": (ROOF, 0.90, 1.0), "vent": (EF.METAL, 0.92, 0.95), "cap": (EF.METAL, 0.74, 1.0),
        "cheek": (RENDER, 0.92, 0.66), "floor": (EF.CONC, 0.80, 0.62),
        "l_soffit": (SOFFIT, 0.88, 0.60), "rim": (ALU, 1.08, 1.0),
        "l_inner": (GREEN, 0.85, 0.72), "plain_white": (WHITE, 0.945, 0.98),
        "plain_ren": (RENDER, 0.985, 0.98), "stack_top": (ROOF, 1.0, 1.0),
        "trim": (ALU, 0.95, 0.95)})


# ================================================================== checks
def check_regions():
    rects = dict(REGIONS)
    rects.update(PATCHES)
    rects.update({"far_" + k: (x, y, w * PPF, h * PPF) for k, (x, y, w, h) in FAR.items()})
    rects.update({"floor": FLOOR.rect, "stack_far": STACK_FAR, "stack_far_side": STACK_FAR_SIDE})
    bad = atlas.region_problems(rects, ATLAS, bands_top=EDGE_Y0 + EDGE_H)
    if bad:
        raise ValueError("atlas layout: " + "; ".join(bad))


def weather(c):
    """Where the weather goes; scripts/weathering.py says what it looks like.
    WHITE and RENDER repeat up the wall every storey, so they take only
    noise."""
    clean = EF.PANES + (BGLASS, GREEN)
    w = weathering.Weather(c, clean=clean, steel=(EF.METAL, ROOF, ALU))
    w.grime()
    w.fade((RENDER, SLABS), amount=0.05)
    w.wash((WHITE, RENDER), amount=0.012)
    w.plinth(0, ATLAS, PLINTH_Y0, PLINTH_Y0 + PLINTH_H, (PLINTH,))
    w.roof(0, ATLAS, ROOF_Y0, ROOF_H, 20.4, (ROOF,))
    w.runs(0, ATLAS, EDGE_Y0 - 2, EDGE_Y0 + EDGE_H - 4.0, (ALU,), 0.16, fall=6.0, lo=0.4, hi=1.6)
    for name in ("front", "side", "loggia"):
        x, y, rw, _rh = REGIONS[name]
        w.runs(x - 2, x + rw + 2, y - 2, y + m(SLAB), (SLABS,), 0.20, fall=10.0)
    for name in ("wide", "pair_a", "pair_b", "stair", "slot"):
        x, y, rw, rh = REGIONS[name]
        w.window(x, y, rw, rh, y + 2.9, y + rh, m(0.055), (EF.METAL,), (EF.SASH,))
    x, y, rw, rh = REGIONS["entrance"]
    w.door(x, x + rw, y, y + rh, (EF.DOOR,))
    DF.weather(w, FLOOR, EF.FLOOR)
    return w


# ================================================================ resolving
def paint(ss=atlas.SS):
    """Paint once: ids, shade, AO and height. Colour comes later, per variant."""
    check_regions()
    c = atlas.Canvas(ATLAS, ss, PPM)
    for fn in (paint_plinth, paint_white, paint_render, paint_roof):
        fn(c)
    c.check_bands(BAND_IDS)
    paint_far(c)
    paint_windows(c)
    x, y, _w, _h = REGIONS["entrance"]
    _entrance(c, x, y, PPM)
    paint_balconies(c)
    DF.paint(c, FLOOR, EF.FLOOR)
    paint_patches(c)

    c.shade *= 1.0 + 0.014 * atlas.noise(c, 3, 40.0) + 0.008 * atlas.noise(c, 4, 8.0)
    pores = atlas.noise(c, 9, 0.8)
    cast = np.isin(c.mid, (PLINTH, SLABS))
    c.shade[cast] *= 1.0 + 0.020 * pores[cast]
    DF.grain(c, EF.FLOOR, pores)
    weather(c)
    atlas.pad_periodic(c, WHITE_Y0, ROWS, PAD)
    atlas.pad_periodic(c, REN_Y0, ROWS, PAD)
    c.pad()
    return c


def lut(variant):
    pal = VARIANTS[variant]
    t = np.zeros((256, 3), np.float32)
    for i, col in FIXED.items():
        t[i] = col
    t[WHITE], t[RENDER], t[EF.BACK] = pal["white"], pal["render"], pal["back"]
    t[MORTAR] = 0.96 * np.array(pal["white"], np.float32)
    t[EF.JOINT] = 0.66 * np.array(pal["white"], np.float32)
    return t


LOGGIA_NIGHT = 0.25


def level_far(rgb):
    """Bring each far window to the light the near tiers' own region of its
    kind gives, so a switch keeps the night. Of the loggia's back wall only
    LOGGIA_NIGHT is seen past its front, cheeks and slabs."""
    lin = atlas.srgb_to_linear(np.asarray(rgb, np.float32))

    def cut(x, y, w, h):
        return (slice(int(y), int(np.ceil(y + h))), slice(int(x), int(np.ceil(x + w))))
    lit = {k: float(lin[cut(*REGIONS[k])].sum()) / PPM ** 2
           for k in list(OPENINGS) + ["back", "entrance"]}
    lit["pair"] = (lit["pair_a"] + lit["pair_b"]) / 2.0

    def level(x, y, w, h, near):
        at = cut(x - 1.0, y - 1.0, w + 2.0, h + 2.0)
        total = float(lin[at].sum())
        if total > 0.0:
            lin[at] = np.minimum(lin[at] * near * PPF ** 2 / total, 1.0)
    q = PPF
    for name, (x, y, _w, _h) in FAR.items():
        table, key, foot = STOREYS, name, EAST_FOOT if name == "east" else 0.0
        if name[1] == "_":
            table, key = {"g": GROUND, "t": TOPS}[name[0]], name[2:]
            foot = Z_DECK - FLOORS[-1] if name[0] == "t" else 0.0
        for kind, s in table.get(key, ()):
            w, h = OPENINGS["pair_a" if kind == "pair" else kind]
            z = {"slot": SLOT_SILL, "terrace": TERRACE_SILL}.get(kind, SILL) - foot
            level(x + (s - w / 2.0) * q, y + z * q, w * q, h * q, lit[kind])
    x, y, w, _h = FAR["g_front"]
    level(x + (w - ENTRANCE[0]) / 2.0 * q, y, ENTRANCE[0] * q, ENTRANCE[1] * q, lit["entrance"])
    x, y, _w, _h = FAR["east"]
    level(x + LOGGIA[0] * q, y + RAIL * q, (LOGGIA[1] - LOGGIA[0]) * q, (STOREY - RAIL) * q,
          LOGGIA_NIGHT * lit["back"])
    return atlas.linear_to_srgb(lin)


def export(out_dir, ss=atlas.SS):
    os.makedirs(out_dir, exist_ok=True)
    c = paint(ss)
    cav = atlas.cavity(c, radius_px=1.5, depth_m=0.012)
    cav[np.isin(c.mid, (WHITE, MORTAR))] *= 0.5
    c.weather.dust(cav, (PLINTH, ROOF, RENDER), 0.10)
    rough = 0.04 * atlas.noise(c, 13, 20.0)
    path = os.path.join(out_dir, ASSET)
    written = [
        atlas.save(atlas.orm(c, SURFACE, rough, 0.5 * cav), path + "_orm.png"),
        atlas.save(atlas.normal_map(c, flat_ids=EF.PANES + (BGLASS,)), path + "_normal.png"),
        atlas.save(level_far(glazing.night_rooms(atlas.coverage(c, EF.PANES) > 0,
                                                 atlas.emission(c, EF.PANES), merge=2)),
                   path + "_emission.png")]
    glass = atlas.coverage(c, EF.GLASS) >= 0.5
    for v in VARIANTS:
        rgb = glazing.rooms(glass, atlas.albedo(c, lut(v), grime=0.25 * cav), merge=2)
        written.append(atlas.save(rgb, "%s_albedo_%s.png" % (path, v)))
    return written


if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    if len(sys.argv) > 1 and sys.argv[1] == "export":
        for p in export(os.path.join(here, "export")):
            print(p)
    else:
        print(__doc__)
