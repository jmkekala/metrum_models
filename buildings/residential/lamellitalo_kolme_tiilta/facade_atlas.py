# SPDX-License-Identifier: GPL-3.0-or-later

"""Albedo, ORM, normal and emission atlas for lamellitalo_kolme_tiilta, and
the layout build.py maps into.

build.py imports the levels, openings, columns and region rects from here, so
the pixel layout and the UVs cannot drift apart. Importing this module only
defines those constants; the painting runs when paint() is called and is
rasterised by scripts/atlas.py (numpy and scipy; Pillow to save).

    python3 facade_atlas.py export      # writes every map into ./export
    python3 facade_atlas.py leaks       # colour leaks at the bricks' edges, mips 2-4

Three facing bricks and a ribbed one at 64 texels a metre. A brick is a block
8.0 x 2.8125 m (32 bricks by 36 courses) that tiles both ways inside its own
rect: build.py cuts a wall where the block repeats. Each brick's far-tier
tiles stand beside it, so different bricks meet only between the blocks, on
the grid of the 16 px texels of mip 4 with a whole one of padding.

    y   16 ..  612   three blocks, 208 px apart; right of each its house's
                     tiles for LOD2 and LOD3: two storeys of the street, the
                     yard and the gable at 14 px/m, and LOD3's balcony stack
                     lying on its side, height along U, at 9 px/m
    y  634 ..  826   ribbed ground storey (5.0 m, tiles in U), niche, oak,
                     balcony side, window, store window, sheet, felt, slab
    y  838 .. 1014   balcony front, loggia, window, wide glazing, the ground
                     storey's tiles, patches

The tiles are laid out from the finished maps and averaged down in linear
light, so the far tiers keep the near ones' colour and their lit level.
"""

import os
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                "..", "..", "..", "scripts"))
import atlas  # noqa: E402
import brickwork  # noqa: E402
import door_floor as DF  # noqa: E402
import glazing  # noqa: E402
import weathering  # noqa: E402

ASSET = "lamellitalo_kolme_tiilta"
ATLAS = 1024
PPM = 64.0

# ------------------------------------------------------------ levels, metres
STOREY = 3.0
FLOORS = tuple(3.0 * k for k in range(1, 7))     # the six residential storeys
Z_TOP = 21.0                    # the far tiles end, the parapets begin
Z_DECK = 21.3                   # the roofs' felt
Z_JOINT = 21.5                  # the slots' sheet cap

# ------------------------------------------------- plan, metres from the axis
HX = 30.60
JOINT_X, JOINT_W = 10.20, 1.20  # the slots, centred on the houses' joints
Y_SLOT, Y_R, Y_B = -5.10, 5.10, 6.85     # the slots' back, yard wall, balconies


class House:
    """One of the three: x0 .. x1, its front plane, its parapet's height at
    either end, its door, its window columns (metres from the door; the stair's
    is 0), the balcony stacks' pitch and which way its even storeys shift."""

    def __init__(self, key, x0, x1, front, top0, top1, door, cols, pitch, sign):
        self.key, self.x0, self.x1, self.front = key, x0, x1, front
        self.top0, self.top1, self.door, self.cols = top0, top1, door, cols
        self.pitch, self.sign = pitch, sign
        self.w, self.mid = x1 - x0, (x0 + x1) / 2.0

    def top(self, x):
        t = (x - self.x0) / self.w
        return self.top0 + (self.top1 - self.top0) * t

    def shift(self, k, by):
        """Storey k's (0 .. 5) sideways shift."""
        return self.sign * by * (1 if k % 2 == 0 else -1)

    def street(self, k):
        """(kind, x) of the street windows of storey k."""
        return [("win_" + "ab"[(i + k) % 2],
                 self.door + c + (self.shift(k, WIN_SHIFT) if c else 0.0))
                for i, c in enumerate(self.cols)]

    def stacks(self):
        return [self.mid + j * self.pitch for j in (-1, 0, 1)]

    def balcony(self, k, x):
        """The centre of stack *x*'s balcony on storey k."""
        return x + self.shift(k, BAL_SHIFT)

    def yard(self, k):
        """(kind, x) of the yard windows, between the balconies."""
        return [("win_" + "ab"[(j + k) % 2], self.balcony(k, self.mid + (j - 0.5) * self.pitch))
                for j in (0, 1)]


_PITCH = 3.00
HOUSES = (
    House("a", -30.60, -10.80, -6.85, 21.9, 21.9, -21.60,
          tuple(_PITCH * k for k in range(-2, 4)), 6.60, 1),
    House("b", -9.60, 9.60, -6.60, 22.2, 24.0, 0.0,
          tuple(3.60 * k for k in range(-2, 3)), 6.40, -1),
    House("c", 10.80, 30.60, -6.85, 22.6, 22.6, 21.60,
          tuple(_PITCH * k for k in range(-3, 2)), 6.60, 1))
LOG_X, LOG_W, LOG_D = 27.80, 3.00, 1.40          # the loggia column, house c
WIN_SHIFT, BAL_SHIFT = 0.45, 0.60
BAL_W, BAL_H = 4.00, 2.75                        # a balcony's box
BAL_FOOT = 0.20                                  # its slab, under the floor
BAL_GAP = 0.02                                   # its back off the wall
RAIL_H = 1.10
Z_STACK0, Z_STACK1 = FLOORS[0] - BAL_FOOT, FLOORS[-1] - BAL_FOOT + BAL_H    # 2.80, 20.55
STACK_W = BAL_W + 2.0 * BAL_SHIFT                # 5.20, both shifts together

# ------------------------------------------------------------------ openings
# kind -> width, height, surround at the sides, below, above
CS = 0.12
OPENINGS = {"win_a": (1.20, 1.90, CS, CS, CS), "win_b": (1.20, 1.90, CS, CS, CS),
            "wide": (2.60, 2.10, CS, CS, CS), "store": (1.10, 0.50, 0.08, 0.08, 0.08)}
SILL = {"win_a": 0.50, "win_b": 0.50, "wide": 0.40, "store": 1.90}
NICHE_W, NICHE_H, NICHE_D = 3.00, 2.60, 1.50
LEAF_W, LEAF_H = 1.00, 2.10
WIDE_AT = (3.55, 6.85)          # the street's wide glazing, metres from the door
STORE_AT = 2.25                 # a store's window beside the yard's, to its right


def ground_street(h):
    """(kind, x, sill, turned over) of house *h*'s street ground storey."""
    return [("wide", h.door + side * d, SILL["wide"], side < 0)
            for side in (-1.0, 1.0) for d in WIDE_AT]


def ground_yard(h):
    """The yard's: under each stack a common room and a store."""
    return [i for x in h.stacks() for i in (("wide", x, SILL["wide"], False),
                                            ("store", x - STORE_AT, SILL["store"], False))]


def gable_window(k):
    """Storey k's one window on a gable: (kind, metres off its middle toward
    the street)."""
    return "win_" + "ab"[k % 2], WIN_SHIFT * (1 if k % 2 else -1)


# --------------------------------------------------------------- the layout
BW, BH = 512.0, 180.0           # a brick block: 32 bricks by 36 courses
BX, BY = 16.0, (16.0, 224.0, 432.0)
GX, GY, GW, GH = 16.0, 634.0, 320.0, 192.0       # the ribbed storey, 20 bricks
G_COURSES = 38
Q, QS = 14.0, 9.0               # the far tiles' px/m; the stack's
R1, R2 = 634.0, 838.0


def item_px(kind):
    w, h, cs, cb, ct = OPENINGS[kind]
    return (w + 2 * cs) * PPM, (h + cb + ct) * PPM


BLOCK = {h.key: (BX, y, BW, BH) for h, y in zip(HOUSES, BY)}
REGIONS = {
    "entrance": (352.0, R1, NICHE_W * PPM, NICHE_H * PPM),
    "oak": (556.0, R1, NICHE_D * PPM, NICHE_H * PPM),
    "bside": (664.0, R1, (Y_B - Y_R) * PPM, BAL_H * PPM),
    "win_a": (788.0, R1) + item_px("win_a"),
    "store": (790.0, R1 + 148.0) + item_px("store"),
    "sheet": (980.0, R1, 36.0, 96.0),
    "felt": (893.0, R1 + 109.0, 122.0, 82.0),
    "bfront": (6.0, R2, BAL_W * PPM, BAL_H * PPM),
    "lodge": (274.0, R2, LOG_W * PPM, BAL_H * PPM),
    "win_b": (478.0, R2) + item_px("win_b"),
    "wide": (582.0, R2) + item_px("wide"),
}
SLAB = DF.Floor(828.0, BY[1] + 81.0, NICHE_W, NICHE_D)
SLOT_SLAB = DF.Floor(893.0, R1, JOINT_W, 1.50)

GABLE_W = Y_R - HOUSES[0].front                  # 11.95
HALF_W = 10.80 - NICHE_W / 2.0                   # 9.30, a niche's side to the slot
FAR = {}
for _h, _y in zip(HOUSES, BY):
    FAR["front_" + _h.key] = (544.0, _y + 96.0, _h.w * Q, 6.0 * Q)
    FAR["yard_" + _h.key] = (544.0, _y, _h.w * Q, 6.0 * Q)
    if _h.key != "b":
        FAR["gable_" + _h.key] = (832.0, _y + 96.0, GABLE_W * Q, 6.0 * Q)
    FAR["stack_" + _h.key] = (832.0, _y, (Z_STACK1 - Z_STACK0) * QS, STACK_W * QS)
    FAR["side_" + _h.key] = (832.0, _y + 57.0, (Z_STACK1 - Z_STACK0 + STOREY) * QS,
                             (Y_B - Y_R) * QS)
FAR["g_half"] = (776.0, R2, HALF_W * Q, STOREY * Q)
FAR["g_gable"] = (776.0, R2 + 54.0, GABLE_W * Q, STOREY * Q)
FAR["g_bay"] = (776.0, R2 + 108.0, 6.60 * Q, STOREY * Q)

PATCHES = {name: (957.0 + 15.0 * (i % 4), R2 + 3.0 + 16.0 * (i // 4), 9.0, 9.0)
           for i, name in enumerate((
               "steel", "sill", "coping", "cap",
               "inner", "hatch", "vent", "plant", "plant_top",
               "bronze_top", "bronze_under", "bronze_in", "bronze_well",
               "pave", "ceiling", "cheek", "soffit", "blank", "slot_top"))}

# -------------------------------------------------------------- material ids
(ID_BLANK, ID_FRAME, ID_GLASS, ID_ROOM, ID_BGLASS, ID_BRONZE, ID_GAP, ID_OAK, ID_SHEET,
 ID_FELT, ID_CONC, ID_HANDLE, ID_FLOOR, ID_EDGE, ID_RIB, ID_RIB2, ID_RMORT,
 ID_PLANT, ID_LIGHT) = range(1, 20)
ID_BRICK = {"a": (30, 31, 32), "b": (33, 34, 35), "c": (36, 37, 38)}
BRICKS = tuple(i for ids in ID_BRICK.values() for i in ids)
RIBS = (ID_RIB, ID_RIB2, ID_RMORT)

# id -> (roughness, metallic)
SURFACE = {i: (0.88, 0.0) for i in BRICKS + RIBS}
SURFACE.update({
    ID_BLANK: (0.80, 0.0), ID_FRAME: (0.46, 0.0), ID_GLASS: (glazing.ROUGHNESS, 0.0),
    ID_ROOM: (0.12, 0.0), ID_BGLASS: (0.12, 0.0), ID_BRONZE: (0.44, 0.30), ID_GAP: (0.80, 0.0),
    ID_OAK: (0.68, 0.0), ID_SHEET: (0.52, 0.0), ID_FELT: (0.92, 0.0), ID_CONC: (0.84, 0.0),
    ID_HANDLE: (0.34, 0.6), ID_FLOOR: DF.SURFACE, ID_EDGE: (0.50, 0.0), ID_PLANT: (0.56, 0.0),
    ID_LIGHT: (0.70, 0.0)})
FIXED = {
    ID_BLANK: (90, 88, 84), ID_FRAME: (66, 65, 64), ID_GLASS: glazing.BASE,
    ID_ROOM: glazing.BASE, ID_BGLASS: (45, 50, 53), ID_BRONZE: (80, 65, 52),
    ID_GAP: (38, 36, 34), ID_OAK: (150, 112, 74), ID_SHEET: (58, 58, 59), ID_FELT: (88, 87, 84),
    ID_CONC: (150, 147, 140), ID_HANDLE: (150, 148, 142), ID_FLOOR: DF.COLOUR,
    ID_EDGE: (72, 71, 70), ID_PLANT: (118, 118, 115), ID_LIGHT: (176, 172, 162)}

# ------------------------------------------------------------------ palettes
VARIANTS = {            # the three bricks from the viewer's left; the ribbed one
    "brown_red_sand": ((106, 82, 68), (131, 80, 66), (186, 165, 134), (74, 66, 61)),
    "red_trio": ((116, 66, 55), (138, 80, 65), (160, 116, 96), (70, 60, 57)),
    "grey_white_brown": ((128, 126, 121), (199, 194, 183), (112, 87, 72), (72, 70, 68)),
    "yellow_brown_grey": ((181, 155, 112), (106, 80, 66), (136, 133, 127), (76, 70, 65)),
}
DEFAULT_VARIANT = "brown_red_sand"
NIGHT_BEHIND = 0.60             # a room seen through its balcony's glazing


def m(v):
    """Metres -> pixels."""
    return v * PPM


# =================================================================== brick
def wrap_noise(shape, seed, sx, sy):
    """Unit-variance smooth noise that tiles over *shape* samples."""
    rs = np.random.RandomState(seed)
    white = np.fft.rfft2(rs.standard_normal(shape).astype(np.float32))
    fy, fx = np.fft.fftfreq(shape[0])[:, None], np.fft.rfftfreq(shape[1])[None, :]
    out = np.fft.irfft2(white * np.exp(-2.0 * np.pi ** 2 * ((fx * sx) ** 2 + (fy * sy) ** 2)),
                        s=shape).astype(np.float32)
    return (out - out.mean()) / max(float(out.std()), 1e-9)


def paint_brick(c, rect, ids, seed, ribbed=False):
    """A block of toned stretcher bond in the catalog's module that tiles in U
    (and, unless *ribbed*, in V), its weather with it. The ribbed one is one
    storey from the ground: every third course stands proud, and its V being
    height it carries the soil and the splash at its foot."""
    x, y, w, h = rect
    brick, dark, mortar = ids
    sy, sx, Y, X = c.field(x, x + w, y, y + h)
    s = c.ss
    n = int(w / 16.0)
    r, b, bed, perp = brickwork.bond(Y, X - x, y, 5.0, 16.0, n)
    joint = bed | perp
    tone = atlas.hash_unit(b, r % 36, seed)
    face = np.where(atlas.hash_unit(b, r % 36, seed + 12) < 0.17, dark, brick)
    c.mid[sy, sx] = np.where(joint, mortar, face)
    soft = wrap_noise(Y.shape, seed + 1, 30.0 * s, 30.0 * s)
    grain = wrap_noise(Y.shape, seed + 2, 0.7 * s, 0.7 * s)
    c.shade[sy, sx] = (np.where(joint, 0.96, 0.93 + 0.14 * tone) * (1.0 + 0.012 * soft)
                       * (1.0 + 0.03 * grain))
    c.ao[sy, sx] = np.where(joint, 0.82, 1.0)
    c.height[sy, sx] = np.where(joint, 0.0, brickwork.BRICK_FACE + 0.0005 * grain)
    f = c.weather.f
    for k in f:
        f[k][sy, sx] = 0.0
    blotch = atlas.smoothstep(-1.5, 1.5, wrap_noise(Y.shape, seed + 3, 24.0 * s, 24.0 * s))
    f["D"][sy, sx] = 0.05 * blotch
    f["F"][sy, sx] = 0.10 * atlas.smoothstep(0.8, 2.2, wrap_noise(Y.shape, seed + 4, 8.0 * s,
                                                                  8.0 * s))
    if not ribbed:
        return
    proud = (r % 3 == 1) & (r < G_COURSES)
    c.height[sy, sx] += np.where(proud, 0.022, 0.0)
    under = (r % 3 == 0) & (Y - y - r * 5.0 > 3.4)           # the shade under a rib
    c.shade[sy, sx] *= np.where(proud, 1.10, np.where(under, 0.80, 0.97))
    c.ao[sy, sx] *= np.where(under, 0.75, 1.0)
    z = (Y - y) / PPM
    speck = atlas.smoothstep(1.3, 2.2, wrap_noise(Y.shape, seed + 5, 1.2 * s, 1.2 * s))
    f["D"][sy, sx] += 0.26 * np.exp(-z / 0.16) * (0.6 + 0.4 * blotch) \
        + 0.20 * speck * np.exp(-z / 0.28)
    f["G"][sy, sx] += 0.14 * np.exp(-z / 0.10) * blotch
    # the steel string over the storey, where the ribbed brick ends
    top = y + G_COURSES * 5.0 - 3.0
    c.paint(x, x + w, top, y + h, ID_FRAME, 1.05, 1.0, height=0.020)
    c.mul(x, x + w, top - 1.4, top, 0.76, ao=0.75)


def wrap_pad(c, rect, n, both=True):
    """Carry a block into *n* px of gutter round it from its other end, in U
    and, if *both*, in V."""
    s = c.ss
    x, y, w, h = (int(round(v * s)) for v in rect)
    n *= s
    for a in (c.mid, c.shade, c.ao, c.height) + tuple(c.weather.f.values()):
        if both:
            a[y - n:y, x:x + w] = a[y + h - n:y + h, x:x + w]
            a[y + h:y + h + n, x:x + w] = a[y:y + n, x:x + w]
        lo, hi = (y - n, y + h + n) if both else (y, y + h)
        a[lo:hi, x - n:x] = a[lo:hi, x + w - n:x + w]
        a[lo:hi, x + w:x + w + n] = a[lo:hi, x:x + n]


# ================================================================ openings
def _sash(c, x0, x1, y0, y1, f=m(0.055)):
    """One dark sash and its pane."""
    c.paint(x0, x1, y0, y1, ID_FRAME, 1.0, 1.0)
    c.bevel(x0, x1, y0, y1, 0.012, 1.0)
    c.paint(x0 + f, x1 - f, y0 + f, y1 - f, ID_GLASS, 1.0, 0.9, height=0.0)
    c.mul(x0 + f, x1 - f, y1 - f - 1, y1 - f, 0.82, ao=0.8)


def paint_opening(c, kind):
    """A window in its dark sheet surround."""
    x, y, rw, rh = REGIONS[kind]
    w, h, cs, cb, _ct = OPENINGS[kind]
    c.paint(x - 3, x + rw + 3, y - 3, y + rh + 3, ID_FRAME, 1.10, 1.0, height=0.0)
    c.bevel(x, x + rw, y, y + rh, 0.020, 0.8)
    a, b, p, q = x + m(cs), x + m(cs + w), y + m(cb), y + m(cb + h)
    c.paint(x - 3, x + rw + 3, y - 3, p, ID_FRAME, 1.18, 1.0)
    c.mul(a, b, q, q + 1, 0.86, ao=0.80)
    if kind == "store":
        _sash(c, a, b, p, q)
    elif kind == "wide":                          # two fixed lights and a vent
        for t0, t1 in ((0.0, 0.40), (0.40, 0.80), (0.80, 1.0)):
            _sash(c, a + t0 * (b - a), a + t1 * (b - a), p, q)
    else:                                         # a fixed light beside a vent
        k = a + (b - a) * (0.34 if kind == "win_a" else 0.66)
        _sash(c, a, k, p, q)
        _sash(c, k, b, p, q)


# ================================================================ balconies
def _panels(c, x0, x1, y0, y1, n):
    """Folded bronze sheet: narrow upright trays, a rail over them."""
    c.paint(x0, x1, y0, y1, ID_BRONZE, 1.0, 1.0, height=0.0)
    for i in range(n + 1):
        x = x0 + (x1 - x0) * i / n
        a, b = max(x0, x - 0.8), min(x1, x + 0.8)
        c.paint(a, b, y0, y1, ID_BRONZE, 0.62, 0.72, height=-0.012)
    c.paint(x0, x1, y1 - 3.4, y1, ID_BRONZE, 1.16, 1.0, height=0.020)
    c.mul(x0, x1, y1 - 4.6, y1 - 3.4, 0.76, ao=0.80)


def paint_box(c, name, panes, rooms):
    """One balcony box: the slab's edge in bronze, the opaque front, dark
    opaque glazing with the flat's windows seen through it, and the head."""
    x, y, w, h = REGIONS[name]
    c.paint(x - 3, x + w + 3, y - 3, y + h + 3, ID_BRONZE, 1.06, 1.0, height=0.0)
    z0, z1, z2 = y + m(BAL_FOOT), y + m(BAL_FOOT + RAIL_H), y + h - m(0.12)
    e = m(0.10) if name == "bfront" else m(0.06)
    a, b = x + e, x + w - e
    _panels(c, a, b, z0, z1, panes * 3)
    c.mul(a, b, z0, z0 + 1.6, 0.70, ao=0.75)
    c.paint(a, b, z1, z2, ID_BGLASS, 1.0, 0.95, height=0.0)
    for p, q in rooms:
        c.paint(x + m(p) - 2, x + m(q) + 2, z1, z2 - m(0.10), ID_BGLASS, 1.28, 0.95)
        c.paint(x + m(p), x + m(q), z1, z2 - m(0.14), ID_ROOM, 1.0, 0.95)
    step = (b - a) / panes
    sy, sx, _Y, X = c.field(a, b, z1, z2)
    k = np.floor((X - a) / step).astype(np.int64)
    c.shade[sy, sx] *= 1.0 + 0.24 * (atlas.hash_unit(51, k) - 0.5)
    for i in range(1, panes):
        c.paint(a + i * step - 1.0, a + i * step + 1.0, z1, z2, ID_BRONZE, 0.80, 1.0, height=0.008)
    c.mul(a, b, z2 - 1.6, z2, 0.72, ao=0.75)


def paint_lodge(c):
    """The loggia's back wall: bronze sheet, a glazed door and a window."""
    x, y, w, h = REGIONS["lodge"]
    c.paint(x - 3, x + w + 3, y - 3, y + h + 3, ID_BRONZE, 0.86, 0.80, height=0.0)
    for k in range(1, 6):
        c.mul(x + k * w / 6 - 0.6, x + k * w / 6 + 0.6, y, y + h, 0.80, ao=0.85)
    f = y + m(0.08)
    _sash(c, x + m(0.30), x + m(1.20), f, y + m(2.35), m(0.08))
    _sash(c, x + m(1.24), x + m(2.70), y + m(0.55), y + m(2.35))
    c.mul(x - 3, x + w + 3, y + h - 12, y + h + 3, 0.80, ao=0.70)


# =================================================================== timber
def _slats(c, x0, x1, y0, y1):
    """Upright oak boards, 0.10 m, a shadow gap between each two."""
    c.paint(x0, x1, y0, y1, ID_OAK, 1.0, 1.0, height=0.0)
    sy, sx, _Y, X = c.field(x0, x1, y0, y1)
    k = np.floor((X - x0) / m(0.10)).astype(np.int64)
    gap = (X - x0) - k * m(0.10) < 1.1
    c.shade[sy, sx] = np.where(gap, 0.50, 1.0 + 0.16 * (atlas.hash_unit(61, k) - 0.5))
    c.ao[sy, sx] = np.where(gap, 0.60, 1.0)
    c.height[sy, sx] = np.where(gap, -0.015, 0.0)


def paint_entrance(c):
    """The niche's back wall: oak boards, the leaf in the middle between two
    side lights, a light over the three."""
    x, y, w, h = REGIONS["entrance"]
    _slats(c, x - 3, x + w + 3, y - 3, y + h + 3)
    g = y + m(DF.T)
    l0, l1, head = x + (w - m(LEAF_W)) / 2.0, x + (w + m(LEAF_W)) / 2.0, g + m(LEAF_H)
    a, b, top = l0 - m(0.62), l1 + m(0.62), g + m(2.46)
    c.paint(a, b, g, top, ID_FRAME, 1.0, 1.0, height=0.015)
    e = m(0.06)
    for p, q, u, v in ((a + e, l0 - e, g + m(0.12), head), (l1 + e, b - e, g + m(0.12), head),
                       (a + e, b - e, head + e, top - e)):
        c.paint(p, q, u, v, ID_GLASS, 1.0, 0.9, height=0.0)
        c.mul(p, q, v - 1, v, 0.82, ao=0.8)
    c.paint(l0, l1, g, head, ID_OAK, 0.92, 1.0)
    c.bevel(l0, l1, g, head, 0.030, 1.0)
    for p, q, u, v in ((l0 - 0.6, l0 + 0.3, g, head), (l1 - 0.3, l1 + 0.6, g, head),
                       (l0, l1, head - 0.4, head + 0.6)):
        c.mul(p, q, u, v, 0.55, ao=0.7)
    c.paint(l0 + m(0.18), l1 - m(0.30), g + m(0.32), head - m(0.18), ID_GLASS, 1.0, 0.9,
            height=0.0)
    c.paint(l0 + 2, l1 - 2, g + 1, g + m(0.16), ID_HANDLE, 0.70, 0.95, height=0.034)
    c.paint(l1 - m(0.15), l1 - m(0.11), g + m(0.70), g + m(1.50), ID_HANDLE, 1.0, 1.0,
            height=0.070)
    c.paint(x + m(0.34), x + m(0.54), g + m(1.15), g + m(1.50), ID_HANDLE, 0.75, 1.0,
            height=0.02)                          # the bell panel
    c.mul(x - 3, x + w + 3, y + h - 6, y + h + 3, 0.82, ao=0.70)


def paint_small(c):
    x, y, w, h = REGIONS["oak"]
    _slats(c, x - 3, x + w + 3, y - 3, y + h + 3)
    c.mul(x - 3, x + w + 3, y + h - 6, y + h + 3, 0.82, ao=0.70)
    x, y, w, h = REGIONS["sheet"]                 # V-invariant: it covers any height
    c.paint(x - 4, x + w + 4, y - 4, y + h + 4, ID_SHEET, 1.0, 0.85, height=0.0)
    for k in (0.25, 0.75):
        c.paint(x + k * w - 1.0, x + k * w + 1.0, y - 4, y + h + 4, ID_SHEET, 1.30, 0.9,
                height=0.020)
        c.mul(x + k * w + 1.0, x + k * w + 2.0, y - 4, y + h + 4, 0.70)
    x, y, w, h = REGIONS["felt"]                  # a whole roof, laps every metre
    c.paint(x - 4, x + w + 4, y - 4, y + h + 4, ID_FELT, 1.0, 1.0, height=0.0)
    sy, sx, Y, X = c.field(x - 4, x + w + 4, y - 4, y + h + 4)
    k = np.floor((Y - y) / (h / 11.0)).astype(np.int64)
    c.shade[sy, sx] = (1.0 + 0.10 * (atlas.hash_unit(80, k) - 0.5)) * np.where(
        (Y - y) % (h / 11.0) < 0.8, 0.86, 1.0) * (1.0 + 0.05 * atlas.noise(c, 81, 3.0)[sy, sx])
    atlas.paint_patches(c, PATCHES, {
        "steel": (ID_FRAME, 1.04, 0.80), "sill": (ID_FRAME, 1.14, 0.90),
        "coping": (ID_EDGE, 1.0, 1.0), "cap": (ID_EDGE, 1.06, 1.0),
        "inner": (ID_EDGE, 1.10, 0.85), "hatch": (ID_PLANT, 1.08, 1.0),
        "vent": (ID_PLANT, 0.86, 0.9), "plant": (ID_PLANT, 0.94, 0.95),
        "plant_top": (ID_PLANT, 1.0, 1.0),
        "bronze_top": (ID_BRONZE, 0.94, 1.0), "bronze_under": (ID_BRONZE, 0.80, 0.70),
        "bronze_in": (ID_BRONZE, 0.86, 0.75), "bronze_well": (ID_BRONZE, 0.50, 0.55),
        "pave": (ID_CONC, 0.72, 0.62), "ceiling": (ID_LIGHT, 0.88, 0.62),
        "cheek": (ID_BRONZE, 0.80, 0.72), "soffit": (ID_OAK, 0.80, 0.62),
        "blank": (ID_BLANK, 1.0, 0.5), "slot_top": (ID_SHEET, 1.15, 1.0)}, bleed=3)


# ================================================================== checks
def check_regions():
    rects = dict(REGIONS)
    rects.update(PATCHES)
    rects.update({"far_" + k: r for k, r in FAR.items()})
    rects.update({"block_" + k: r for k, r in BLOCK.items()})
    rects.update({"ribbed": (GX, GY, GW, GH), "slab": SLAB.rect, "slot_slab": SLOT_SLAB.rect})
    bad = atlas.region_problems(rects, ATLAS, gap=5)
    for k, (x, y, w, h) in BLOCK.items():
        # mip 4: what a sample on the edge mixes is the block's own, or its padding
        if x % 16 or y % 16 or (x + w) % 16 or (y + h) % 16 > 8:
            bad.append("block %s is off the grid of mip 4's texels" % k)
    if bad:
        raise ValueError("atlas layout: " + "; ".join(bad))


def weather(c):
    """Where the weather goes, brick apart (paint_brick())."""
    w = weathering.Weather(c, clean=(ID_GLASS, ID_ROOM, ID_BGLASS),
                           steel=(ID_FRAME, ID_BRONZE, ID_SHEET, ID_FELT, ID_EDGE, ID_PLANT))
    w.grime(0.025)
    w.fade((ID_BRONZE, ID_OAK, ID_SHEET), amount=0.05)
    for name in ("bfront", "bside"):
        x, y, rw, _rh = REGIONS[name]
        w.runs(x - 3, x + rw + 3, y, y + m(BAL_FOOT + RAIL_H), (ID_BRONZE,), 0.14, fall=20.0,
               lo=0.5, hi=1.8)
    for kind, (wd, h, cs, cb, _ct) in OPENINGS.items():
        x, y, rw, rh = REGIONS[kind]
        w.window(x, y, rw, rh, y + m(cb), y + m(cb + h), m(0.05), (ID_FRAME,), (ID_FRAME,))
    x, y, rw, rh = REGIONS["entrance"]
    l0, l1 = x + (rw - m(LEAF_W)) / 2.0, x + (rw + m(LEAF_W)) / 2.0
    w.door(l0, l1, y, y + m(LEAF_H), (ID_OAK, ID_FRAME), handle=(l1 - m(0.13), y + m(1.10)))
    for name in ("entrance", "oak"):
        x, y, rw, rh = REGIONS[name]
        w.splash(x - 3, x + rw + 3, y, y + rh, (ID_OAK,), amount=0.14)
    x, y, rw, rh = REGIONS["felt"]
    w.add("D", x - 4, x + rw + 4, y - 4, y + rh + 4, lambda Y, X, nz: 0.14 * nz("blotch"),
          (ID_FELT,))
    for f in (SLAB, SLOT_SLAB):
        DF.weather(w, f, ID_FLOOR)
    return w


# ================================================================ resolving
def paint(ss=atlas.SS):
    """Paint once: ids, shade, AO and height. Colour comes later, per variant."""
    check_regions()
    c = atlas.Canvas(ATLAS, ss, PPM)
    for kind in OPENINGS:
        paint_opening(c, kind)
    paint_box(c, "bfront", 5, ((0.45, 1.35), (1.75, 3.45)))
    paint_box(c, "bside", 2, ())
    paint_lodge(c)
    paint_entrance(c)
    paint_small(c)
    for name, (x, y, w, h) in FAR.items():        # claimed, in the brick that pads them
        mid = ID_BRICK.get(name[-1] if name[0] != "g" or name[:3] == "gab" else "", RIBS)[0]
        c.paint(x - 5, x + w + 5, y - 5, y + h + 5, mid, 0.98, 1.0, height=0.0)
    for f in (SLAB, SLOT_SLAB):
        DF.paint(c, f, ID_FLOOR)
    c.shade *= 1.0 + 0.016 * atlas.noise(c, 3, 40.0) + 0.010 * atlas.noise(c, 4, 8.0)
    oak = c.mid == ID_OAK
    c.shade[oak] *= 1.0 + 0.08 * atlas.noise(c, 10, 0.35, 60.0)[oak]
    DF.grain(c, ID_FLOOR, atlas.noise(c, 9, 0.8))
    weather(c)
    for n, (k, rect) in enumerate(BLOCK.items()):
        paint_brick(c, rect, ID_BRICK[k], 17 + 20 * n)
        wrap_pad(c, rect, 16)
    paint_brick(c, (GX, GY, GW, GH), RIBS, 91, ribbed=True)
    wrap_pad(c, (GX, GY, GW, GH), 9, both=False)
    c.pad()
    return c


# ============================================================= the far tiles
def _wall_items(h, where, k):
    """(region, local s, sill over storey k's floor) on a house's wall, s from
    the wall's left end as seen from outside."""
    if where == "front":
        return [(n, x - h.x0) for n, x in h.street(k)]
    if where == "yard":
        return [(n, h.x1 - x) for n, x in h.yard(k)]
    kind, off = gable_window(k)
    return [(kind, GABLE_W / 2.0 + off * (1 if h.key == "a" else -1))]


def _tile(h, where):
    """Pieces, back to front, of two storeys of a house's wall: (rect in
    metres, z over the lower floor; atlas x, y; px/m along s, z; gain, or the
    day's and the night's; mode)."""
    bx, by, _w, _h = BLOCK[h.key]
    out = [((-9.0, 99.0, -9.0, 99.0), bx, by, PPM, PPM, 1.0, "wrap")]
    for j in range(-1, 3):
        for kind, s in _wall_items(h, where, j % 2):
            rx, ry, rw, rh = REGIONS[kind]
            z = j * STOREY + SILL[kind] - CS
            out.append(((s - rw / PPM / 2, s + rw / PPM / 2, z, z + rh / PPM), rx, ry, PPM, PPM,
                        1.0, ""))
        if where == "front" and h.key == "c":     # the loggias, their fronts out
            s0, s1, z = LOG_X - LOG_W / 2 - h.x0, LOG_X + LOG_W / 2 - h.x0, j * STOREY
            rx, ry, _rw, rh = REGIONS["lodge"]
            out.append(((s0, s1, z - 0.25, z + 2.75), rx, ry, PPM, rh / 3.0, 0.45, ""))
            rx, ry, _rw, _rh = REGIONS["bfront"]
            out.append(((s0, s1, z - 0.25, z + 1.05), rx + 8, ry, PPM, PPM, 1.0, ""))
    return out


def _stack(h):
    """A stack of balconies from its foot, both shifts wide, as seen from the
    yard: the boxes, and the wall that shows beside them as dark as the shade
    it stands in. The windows there are at half their light: the middle stack's
    are painted on the outer ones too, whose outer sides have none."""
    x = h.stacks()[1]
    left = x + STACK_W / 2.0                      # s runs toward -x
    out = []
    for r, ax, ay, pu, pv, g, mode in _tile(h, "yard"):
        s0, s1, z0, z1 = r
        d = left - h.x1
        for lift in ((0.0,) if mode == "wrap" else (0.0, 6.0, 12.0)):
            dz = FLOORS[0] - Z_STACK0 + lift
            if mode == "wrap":
                out.append(((-9.0, 99.0, -9.0, 99.0), ax, ay, pu, pv, 0.45, mode))
            else:
                out.append(((s0 + d, s1 + d, z0 + dz, z1 + dz), ax, ay, pu, pv, (0.60, 0.5),
                            mode))
    rx, ry, _w, _h = REGIONS["bfront"]
    for k, z in enumerate(FLOORS):
        s = left - h.balcony(k, x)
        z0 = z - BAL_FOOT - Z_STACK0
        out.append(((s - BAL_W / 2, s + BAL_W / 2, z0, z0 + BAL_H), rx, ry, PPM, PPM, 1.0, ""))
    return out


def _side(h):
    """The stack's side toward -x over seven storeys: a box's side where the
    storey shifts that way, else the wall's brick; its other side reads the
    same region a storey up. s runs from the front back to the wall."""
    bx, by, _w, _h = BLOCK[h.key]
    out = [((-9.0, 99.0, -9.0, 99.0), bx, by, PPM, PPM, 0.55, "wrap")]
    rx, ry, _w, _h = REGIONS["bside"]
    for k in range(7):
        if h.shift(k, 1.0) < 0:
            out.append(((0.0, 9.0, k * STOREY, k * STOREY + BAL_H), rx, ry, PPM, PPM, 1.0, ""))
    return out


def _ground(name):
    """The ribbed storey's tiles."""
    out = [((-9.0, 99.0, -9.0, 99.0), GX, GY, PPM, PPM, 1.0, "ribbed")]
    items = {"g_half": [("wide", d - NICHE_W / 2.0) for d in WIDE_AT],
             "g_gable": [("wide", GABLE_W / 2.0)],
             "g_bay": [("wide", 3.30), ("store", 3.30 + STORE_AT)]}[name]
    for kind, s in items:
        rx, ry, rw, rh = REGIONS[kind]
        z = SILL[kind] - OPENINGS[kind][3]
        out.append(((s - rw / PPM / 2, s + rw / PPM / 2, z, z + rh / PPM), rx, ry, PPM, PPM, 1.0,
                    ""))
    return out


def far_pieces(name):
    """(pieces, px/m, lying on its side, repeats in z) of one far region."""
    kind, _, key = name.partition("_")
    if kind == "g":
        return _ground(name), Q, False, False
    h = next(h for h in HOUSES if h.key == key)
    if kind == "stack":
        return _stack(h), QS, True, False
    if kind == "side":
        return _side(h), QS, True, False
    return _tile(h, kind), Q, False, True


def far_tiles(a, kind):
    """Fill FAR in the finished map *a* (V-up, 0-255): "albedo" and "emission"
    averaged in linear light, "orm" as it is."""
    n, bleed = 8, 5
    light = kind != "orm"
    src = atlas.srgb_to_linear(a) if light else np.asarray(a, np.float32)
    for name, (x, y, w, h) in FAR.items():
        pieces, q, turned, repeats = far_pieces(name)
        x0, x1 = int(np.floor(x - bleed)), min(ATLAS, int(np.ceil(x + w + bleed)))
        y0, y1 = int(np.floor(y - bleed)), min(ATLAS, int(np.ceil(y + h + bleed)))
        px = (x0 + (np.arange((x1 - x0) * n) + 0.5) / n - x) / q
        py = (y0 + (np.arange((y1 - y0) * n) + 0.5) / n - y) / q
        px = np.clip(px, 0.002, w / q - 0.002)
        if not repeats:
            py = np.clip(py, 0.002, h / q - 0.002)
        s, z = np.meshgrid(px, py)
        if turned:
            s, z = z, s
        val = np.zeros(s.shape + (3,), np.float32)
        for (s0, s1, z0, z1), ax, ay, pu, pv, gain, mode in pieces:
            hit = (s >= s0) & (s < s1) & (z >= z0) & (z < z1)
            if mode:
                w_, h_ = (GW, GH) if mode == "ribbed" else (BW, BH)
                u = ax + (s[hit] * pu) % w_
                v = ay + (z[hit] * pv) % h_
            else:
                u, v = ax + (s[hit] - s0) * pu, ay + (z[hit] - z0) * pv
            gain, lit = gain if isinstance(gain, tuple) else (gain, 1.0)
            got = src[np.clip(v.astype(int), 0, ATLAS - 1), u.astype(int) % ATLAS]
            if kind == "orm":
                got = got * np.array([0.35 + 0.65 * gain, 1.0, 1.0], np.float32)
            else:
                got = got * (gain if kind == "albedo" else lit)
            val[hit] = got
        val = val.reshape(y1 - y0, n, x1 - x0, n, 3).mean(axis=(1, 3))
        a[y0:y1, x0:x1] = atlas.linear_to_srgb(val) if light else val
    return a


def lut(variant):
    t = np.zeros((256, 3), np.float32)
    for i, col in FIXED.items():
        t[i] = col
    *trio, rib = (np.asarray(v, np.float32) for v in VARIANTS[variant])
    lime = np.array((158, 151, 140), np.float32)
    for (brick, dark, mortar), col in zip(ID_BRICK.values(), trio):
        t[brick], t[dark] = col, col * 0.86
        t[mortar] = 0.62 * col + 0.38 * lime      # toned mortar: no lattice from afar
    t[ID_RIB], t[ID_RIB2], t[ID_RMORT] = rib, rib * 0.86, 0.80 * rib + 0.20 * lime
    return t


def export(out_dir, ss=atlas.SS):
    os.makedirs(out_dir, exist_ok=True)
    c = paint(ss)
    cav = atlas.cavity(c, radius_px=1.5, depth_m=0.012)
    c.weather.dust(cav, RIBS + (ID_BRONZE,), 0.08)
    rough = 0.04 * atlas.noise(c, 13, 20.0) * ~np.isin(c.mid, BRICKS + RIBS)
    path = os.path.join(out_dir, ASSET)
    merge, panes = 4, (ID_GLASS, ID_ROOM)         # a window's sashes show one room
    night = glazing.night_rooms(atlas.coverage(c, panes) > 0, atlas.emission(c, panes), merge)
    behind = atlas.coverage(c, ID_ROOM)[..., None]
    night *= 1.0 - (1.0 - NIGHT_BEHIND) * behind
    night = np.maximum(night, 255.0 * glazing.NIGHT_MIN * behind)
    written = [
        atlas.save(far_tiles(atlas.orm(c, SURFACE, rough, 0.5 * cav), "orm"), path + "_orm.png"),
        atlas.save(atlas.normal_map(c, flat_ids=(ID_GLASS, ID_ROOM, ID_BGLASS)),
                   path + "_normal.png"),
        atlas.save(far_tiles(night, "emission"), path + "_emission.png")]
    glass = atlas.coverage(c, panes) >= 0.5
    for v in VARIANTS:
        rgb = glazing.rooms(glass, atlas.albedo(c, lut(v), grime=0.20 * cav), merge=merge)
        written.append(atlas.save(far_tiles(rgb, "albedo"), "%s_albedo_%s.png" % (path, v)))
    return written


def leaks(out_dir):
    """How far bilinear samples of each brick block stray, mips 2 to 4, from the
    same block repeated for ever: the worst sample and the edge's mean, in
    percent of the block's mean; and the row and column means' ripple, the
    lattice a wall would show from afar."""
    from PIL import Image

    def mips(a, n):
        for _ in range(n):
            a = (a[::2, ::2] + a[1::2, ::2] + a[::2, 1::2] + a[1::2, 1::2]) / 4.0
        return a

    def sample(a, x, y):
        fx, fy = x - 0.5, y - 0.5
        ix, iy = np.floor(fx).astype(int), np.floor(fy).astype(int)
        tx, ty = (fx - ix)[..., None], (fy - iy)[..., None]
        H, W = a.shape[:2]

        def g(j, i):
            return a[j % H, i % W]
        return ((g(iy, ix) * (1 - tx) + g(iy, ix + 1) * tx) * (1 - ty)
                + (g(iy + 1, ix) * (1 - tx) + g(iy + 1, ix + 1) * tx) * ty)
    for v in VARIANTS:
        img = np.flipud(np.asarray(Image.open(os.path.join(
            out_dir, "%s_albedo_%s.png" % (ASSET, v))).convert("RGB")))
        lin = atlas.srgb_to_linear(img)
        for k, (x, y, w, h) in BLOCK.items():
            own = lin[int(y):int(y + h), int(x):int(x + w)]
            mean = own.mean(axis=(0, 1))
            line = []
            for lv in (2, 3, 4):
                f = 2.0 ** lv
                rows, cols = ((np.arange(ATLAS) - o) % n for o, n in
                              ((int(y), int(h)), (int(x), int(w))))
                X, Y = np.meshgrid(np.linspace(x, x + w, 257), np.linspace(y, y + h, 181))
                got = sample(mips(lin, lv), X / f, Y / f)
                want = sample(mips(own[rows][:, cols], lv), X / f, Y / f)
                d = np.abs(got - want).max(-1) / mean.max()
                edge = np.concatenate([d[0], d[-1], d[:, 0], d[:, -1]])
                lum = got.mean(-1) / mean.mean()
                line.append("mip%d %.1f/%.2f%% ripple %.1f/%.1f%%" % (
                    lv, 100 * d.max(), 100 * edge.mean(), 100 * np.ptp(lum.mean(1)),
                    100 * np.ptp(lum.mean(0))))
            print(v, k, "  ".join(line))


if __name__ == "__main__":
    here = os.path.join(os.path.dirname(os.path.abspath(__file__)), "export")
    if sys.argv[1:] == ["export"]:
        for p in export(here):
            print(p)
    elif sys.argv[1:] == ["leaks"]:
        leaks(here)
    else:
        print(__doc__)
