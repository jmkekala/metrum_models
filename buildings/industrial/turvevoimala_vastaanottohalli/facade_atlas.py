# SPDX-License-Identifier: GPL-3.0-or-later

"""Texture set of turvevoimala_vastaanottohalli, and the numbers its mesh shares.

    python3 facade_atlas.py export

writes export/: an albedo per colour, and one ORM, normal map and emission
mask for all of them. build.py imports this module, so the layout, the walls
and their openings are stated here once.

Build frame: x along the front from its left end, 0..XE; y from the front
plane back, 0..YE; z up. The lane runs along x, its centre line at LANE.

The sheet. Five full-width bands that wrap along U: the outer wall below its
lap (V the height, so that the peat follows the ground) and above it (V at a
coarser scale, the ribs being the same all the way up), the dark inside wall,
the roof felt and the pocket's grate. The walls' pictures repeat every 8 m,
the frames' pitch: a cover strip at each frame and, inside, a window between
two. A sixth band is the last tier's long wall above the lap, once along the
sheet with its windows in it. Then single pictures and flat patches. The painters are scripts/mill_kit.py's
where the set shares them.

Peat dust is weathering.Weather's settled-dust field (coal()) in peat's
colour instead of coal's; the wet foot is the same field over a darker shade.
"""

import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "scripts"))
import atlas  # noqa: E402
import door_floor as DF  # noqa: E402
import mill_kit as MK  # noqa: E402
import weathering  # noqa: E402
from mill_kit import ATLAS, LIT_FACTOR, PAD, PPM, bled, size  # noqa: E402,F401

ASSET = "turvevoimala_vastaanottohalli"
DEFAULT_VARIANT = "light_grey"
VARIANTS = dict(MK.PEAT)
PEAT_DUST = (113, 88, 66)                       # dry peat; wet, the same under a deep shade
# what the kit has not: the warning paint, the inside's dark sheet, its dusty
# panes and floor, the traffic light's two lit lenses and its unlit ones
ID_YELLOW, ID_BLACK, ID_INNER, ID_PANE, ID_INFLOOR, ID_GO, ID_STOP, ID_GO_OFF, ID_STOP_OFF = range(1, 10)
SURFACE = {ID_YELLOW: (0.55, 0.0), ID_BLACK: (0.60, 0.0), ID_INNER: (0.80, 0.0), ID_PANE: (0.75, 0.0),
           ID_INFLOOR: (0.92, 0.0), ID_GO: (0.30, 0.0), ID_STOP: (0.30, 0.0), ID_GO_OFF: (0.30, 0.0),
           ID_STOP_OFF: (0.30, 0.0)}
FIXED = {ID_YELLOW: (176, 142, 52), ID_BLACK: (38, 38, 38), ID_INNER: (92, 88, 81), ID_PANE: (138, 133, 119),
         ID_INFLOOR: (124, 117, 107), ID_GO: (52, 150, 92), ID_STOP: (168, 44, 34), ID_GO_OFF: (24, 50, 36),
         ID_STOP_OFF: (62, 22, 19)}
EMIT = {MK.ID_LETTER: (236, 232, 218), ID_GO: (70, 255, 130), ID_STOP: (255, 48, 28)}

# ================================================================== the hall
XE, YE = 39.96, 11.96                           # the plan: the door drums; the front lamps and the ladder's cage
X0, X1, Y0, Y1 = 0.42, 39.54, 0.20, 11.13       # the outer walls
XM, LANE = XE / 2.0, YE / 2.0 - 2.0             # the middle; the lane's centre line, 2.000 m before it
LANE_W, LANE_H = 4.5, 5.0                       # clear, from end to end
WALL_T = 0.30
Z_LAP, Z_WALL, Z_TOP = 3.0, 8.72, 8.96          # the sheet's lap, the coping's underside and its top
FOOT, STRIP_W = 1.2, 0.16                       # the concrete foot; cover strips and corner flashings
PITCH = 8.0                                     # frame to frame
Z_FLOOR, Z_CEIL = 0.15, 7.90                    # inside: the floor beside the lane, the ceiling
CASE = 0.08
DOOR = (1.0, 2.1)
WIN, BOOTH, VENT = (4.6, 1.1), (1.8, 0.8), (1.5, 1.0)
DOOR_D, WIN_D = 0.15, 0.10
SIZES = {"entry": DOOR, "exit": DOOR, "win": WIN, "booth": BOOTH, "vent": VENT}
DEPTH = {"entry": DOOR_D, "exit": DOOR_D, "win": WIN_D, "booth": WIN_D, "vent": WIN_D}
DOORS = ("entry", "exit")
Z_WIN = 6.20
WINS = [("win", XM + s, Z_WIN) for s in (-12.0, -4.0, 4.0, 12.0)]

# wall -> (its plan ends, u(s) of the bands in metres at its start, items as
# (picture, plan x or y, z)), walked anticlockwise. A cover strip stands
# wherever u is a multiple of PITCH: at the frames on the long walls, and on
# the pocket's side of each end's opening.
END_U = LANE + 3.25
WALLS = {
    "front": ((X0, Y0), (X1, Y0), X0 - XM, WINS + [("entry", 33.60, 0.0), ("booth", 31.30, 1.30)]),
    "right": ((X1, Y0), (X1, Y1), Y0 - END_U, [("vent", 9.35, 5.6)]),
    "rear": ((X1, Y1), (X0, Y1), XM - X1, WINS + [("exit", 2.40, 0.0)]),
    "left": ((X0, Y1), (X0, Y0), END_U - Y1, [("vent", 9.35, 5.6)]),
}
OVER = (3.0, 5.0, 7.6)                          # the dusty wall over an opening: half its width, its foot and top
SIGN = (3.0, 0.80)
FILTER = (3.0, 1.4)

# ==================================================================== layout
LO_Y0 = 6.0                                     # below the lap, 64 px/m both ways
HI_P, HI_Y0 = 30.0, 6.0 + Z_LAP * PPM + 9.0     # above it
IN_P, IN_Y0 = 17.0, np.ceil(HI_Y0 + (Z_WALL - Z_LAP) * HI_P) + 9.0
ROOF_U, ROOF_P, ROOF_Y0 = 24.0, 12.0, np.ceil(IN_Y0 + (Z_CEIL - Z_FLOOR) * IN_P) + 9.0
ROOF_H = 10.4                                   # the deck between the parapets
GRATE_P, GRATE_Y0, GRATE_W = 22.0, np.ceil(ROOF_Y0 + ROOF_H * ROOF_P) + 9.0, 2.70
FAR_U, FAR_P, FAR_Y0 = ATLAS / (X1 - X0), 10.0, np.ceil(GRATE_Y0 + GRATE_W * GRATE_P) + 9.0        # the far picture of a long wall
BANDS_TOP = np.ceil(FAR_Y0 + (Z_WALL - Z_LAP) * FAR_P)
_Y = BANDS_TOP + 8.0
_e = 2 * CASE
OVER_H = (OVER[2] - OVER[1]) * HI_P
R, _ = MK.shelves([{n: size(DOOR[0] + _e, DOOR[1] + CASE) for n in DOORS}], _Y)
_r, _ = MK.shelves([{"win": size(WIN[0] + _e, WIN[1] + _e)}, {"over": (2 * OVER[0] * PPM, OVER_H, PPM)}], _Y, x=170.0)
R.update(_r)
_r, _ = MK.shelves([{"filter": size(*FILTER), "booth": size(BOOTH[0] + _e, BOOTH[1] + _e)},
                    {"drum": (320.0, 28.0, PPM)}, {"drumtop": (320.0, 22.0, PPM)}], _Y, x=562.0)
R.update(_r)
_r, _ = MK.shelves([{"vent": size(VENT[0] + _e, VENT[1] + _e)}, {"go": (29.0, 77.0, 96.0), "stop": (29.0, 77.0, 96.0),
                                                                "post": (24.0, 72.0, 64.0)}], _Y, x=896.0)
R.update(_r)
_S = max(r[1] + r[3] for r in R.values())
_f, _ = MK.shelves([{"sign": size(*SIGN)}], np.ceil(_S) + 6.0)
R.update(_f)
_f, _ = MK.shelves([{"fl_entry": size(DOOR[0], DOOR_D + DF.T)}, {"fl_exit": size(DOOR[0], DOOR_D + DF.T)}], np.ceil(_S) + 6.0,
                   x=206.0)
R.update(_f)
PATCHES = MK.patch_row(("dark", "steel", "steeld", "rail", "conc", "lamp", "cab", "yellow", "kerb"), np.ceil(_S) + 6.0,
                       x=282)
# the large ones keep their tone on coarse mips
PATCHES.update({n: (488.0 + 72 * i, np.ceil(_S) + 6.0, 62.0, 36.0) for i, n in enumerate(
    ("edge", "reveal", "soffit", "ceil", "floor", "duct", "frame"))})
PATCH_SPEC = {**{n: MK.PATCH_SPEC[n] for n in PATCHES if n in MK.PATCH_SPEC},
              "yellow": (ID_YELLOW, 0.92, 0.7), "kerb": (ID_INFLOOR, 1.18, 0.5), "ceil": (ID_INNER, 0.55, 0.30),
              "floor": (ID_INFLOOR, 0.92, 0.4), "duct": (MK.ID_RAIL, 0.86, 1.0), "frame": (ID_INNER, 0.86, 0.4)}
FLOORS = {n: DF.Floor(R["fl_" + n][0], R["fl_" + n][1], SIZES[n][0], DEPTH[n]) for n in DOORS}


def hi_v(z):
    """The upper band's row at height *z*."""
    return HI_Y0 + (z - Z_LAP) * HI_P


def far_v(z):
    """The far picture's row at height *z*."""
    return FAR_Y0 + (z - Z_LAP) * FAR_P


def in_v(z):
    """The inside wall's row at height *z*."""
    return IN_Y0 + (z - Z_FLOOR) * IN_P


# ================================================================== painters
def strips(c, y0, y1, mid, w=STRIP_W, **kw):
    """The cover strips at every frame, across the wrap."""
    e = w * PPM / 2
    for a, b in ((0, e), (512 - e, 512 + e), (ATLAS - e, ATLAS)):
        c.paint(a, b, y0, y1, mid, height=0.045, **kw)
    for q in (e, 512 - e - 1, 512 + e, ATLAS - e - 1):
        c.mul(q, q + 1, y0, y1, 0.80, ao=0.85)


def sheets(c, y0, y1, seed):
    """Upright ribs, in sheets a metre wide a little apart in tone."""
    MK.ribs(c, 0, ATLAS, y0, y1)
    for i in range(16):
        c.mul(i * 64.0, i * 64.0 + 64, y0, y1, 1.0 + 0.06 * (float(atlas.hash_unit(seed, i)) - 0.5))


def paint_wall(c):
    """A cast foot, a drip over it and upright ribs to the lap; then the ribs
    above it, to under the coping."""
    y0, y1, k = LO_Y0, LO_Y0 + Z_LAP * PPM, LO_Y0 + FOOT * PPM
    sheets(c, k, y1 + PAD, 15)
    strips(c, k, y1 + PAD, MK.ID_EDGE, shade=1.0, ao=1.0)
    c.paint(0, ATLAS, y0 - PAD, k, MK.ID_CONC, 1.0, 1.0, height=0.0)
    for i in range(4):                          # the foot's elements, 4 m each, and their lifting sockets
        x = i * 256.0
        c.mul(x, x + 256, y0 - PAD, k, 1.0 + 0.10 * (float(atlas.hash_unit(5, i)) - 0.5))
        for a, b in ((x, x + 0.9), (x + 255.1, x + 256)):
            c.paint(a, b, y0 - PAD, k, MK.ID_CONC, 0.62, 0.7, height=-0.012)
        for dx in (56, 200):
            c.disc(x + dx, y0 + 0.92 * PPM, 1.6, MK.ID_CONC, 0.68, 0.75, height=-0.01)
    c.paint(0, ATLAS, k, k + 2.8, MK.ID_EDGE, 1.0, 1.0, height=0.045)
    c.mul(0, ATLAS, k - 2.0, k, 0.68, ao=0.7)
    c.mul(0, ATLAS, y1 - 2.0, y1 + PAD, 0.80, ao=0.8)       # the shadow under the lap
    h0, h1 = HI_Y0, hi_v(Z_WALL)
    sheets(c, h0 - PAD, h1 + PAD, 16)
    strips(c, h0 - PAD, h1 + PAD, MK.ID_EDGE, shade=1.0, ao=1.0)
    c.mul(0, ATLAS, h1 - 2.5, h1 + PAD, 0.86, ao=0.8)


def paint_over(c):
    """The wall over an opening: the same ribs, which the dust then fills."""
    x, y, w, h, _p = R["over"]
    MK.ribs(c, x - PAD, x + w + PAD, y - PAD, y + h + PAD, x_ref=x)


def paint_inner(c):
    """Inside: a concrete skirting, dark ribbed sheet, and between two frames
    the windows as panes under old dust."""
    y0, y1 = IN_Y0, in_v(Z_CEIL)
    MK.ribs(c, 0, ATLAS, y0 - PAD, y1 + PAD, mid=ID_INNER)
    c.paint(0, ATLAS, y0 - PAD, in_v(FOOT), ID_INNER, 1.12, 1.0, height=0.0)
    c.mul(0, ATLAS, in_v(FOOT) - 1.0, in_v(FOOT) + 0.6, 0.55)
    for z in (3.4, 5.4):                        # wall rails, dust on their backs
        c.mul(0, ATLAS, in_v(z), in_v(z) + 2.6, 0.62)
    for m in (256.0, 768.0):
        e = WIN[0] * PPM / 2
        lo, hi = in_v(Z_WIN), in_v(Z_WIN + WIN[1])
        c.paint(m - e - 4, m + e + 4, lo - 2, hi + 2, ID_INNER, 0.6, 1.0, height=0.0)
        for i in range(4):
            a = m - e + i * e / 2
            c.paint(a + 2, a + e / 2 - 2, lo, hi, ID_PANE, 0.90 + 0.18 * float(atlas.hash_unit(71, i, int(m))), 1.0, height=0.0)
    c.ao[c.sl(0, ATLAS, y0 - PAD, y1 + PAD)] *= 0.40


def paint_roof(c):
    """Felt over the deck, ROOF_U px a metre along it: laps every 2.7 m."""
    MK.felt(c, ROOF_Y0, ROOF_H * ROOF_P)


def paint_grate(c):
    """The pocket's grate: flat bars over the dark, a deep beam every two metres."""
    y0, h = GRATE_Y0, GRATE_W * GRATE_P
    c.paint(0, ATLAS, y0 - PAD, y0 + h + PAD, MK.ID_DARK, 0.45, 0.4, height=-0.02)
    for i in range(64):
        c.paint(i * 16.0, i * 16.0 + 3.6, y0 - PAD, y0 + h + PAD, MK.ID_STEEL, 0.62, 0.6, height=0.0)
    for i in range(12):
        z = y0 + i * h / 11
        c.paint(0, ATLAS, z - 0.7, z + 0.7, MK.ID_STEEL, 0.50, 0.55, height=0.0)
    for i in range(8):
        c.paint(i * 128.0 - 0.0, i * 128.0 + 9.0, y0 - PAD, y0 + h + PAD, MK.ID_STEEL, 0.78, 0.6, height=0.01)


def paint_far(c):
    """The last tier's long wall above the lap, whole, from what is already
    painted and weathered: the band and its four windows, FAR_U px a metre
    along it."""
    k = FAR_U / FAR_P                           # the wall's height as MK.picture() measures it
    ln = X1 - X0

    def wall(s, z):
        return (s - ln / 2) * PPM, hi_v(Z_LAP + z * k)
    x, y, w, h, p = R["win"]
    z0, zh = (Z_WIN - CASE - Z_LAP) / k, h / p / k
    layers = [((0.0, ln, 0.0, (Z_WALL - Z_LAP) / k), wall)]
    for _n, m, _z in WINS:
        a = m - X0 - w / p / 2
        layers.append(((a, a + w / p, z0, z0 + zh), lambda s, z, a=a: (x + (s - a) * p, y + (z - z0) * k * p)))
    r = (0.0, FAR_Y0, ATLAS, (Z_WALL - Z_LAP) * FAR_P, FAR_U)
    MK.picture(c, r, layers)
    sy, sx, _y, X = c.field(*bled(r))           # its ribs keep their slope at this scale
    t = ((X / FAR_U - ln / 2) / MK.RIB) % 1.0
    up = atlas.smoothstep(0.08, 0.20, t) * (1.0 - atlas.smoothstep(0.62, 0.74, t))
    c.height[sy, sx] = np.where(c.mid[sy, sx] == MK.ID_WALL, 0.035 * up * FAR_U / PPM, 0.0)


def paint_drum(c):
    """The rolled door's casing from the front, folded sheet in lengths, and
    its sloping back, where the dust lies."""
    for n, shade in (("drum", 0.96), ("drumtop", 1.0)):
        x, y, w, h, _p = R[n]
        c.paint(*bled(R[n]), MK.ID_DOOR, shade, 1.0, height=0.0)
        for i in range(1, 4):
            c.mul(x + i * w / 4 - 0.6, x + i * w / 4 + 0.6, y - PAD, y + h + PAD, 0.62, ao=0.7)
        c.mul(x - PAD, x + w + PAD, y - PAD, y + 2.5, 0.72, ao=0.8)
    x, y, w, h, _p = R["drum"]
    c.paint(x - PAD, x + w + PAD, y - PAD, y + 3.0, MK.ID_RUBBER, 1.0, 0.8, height=0.0)


def paint_vent(c):
    """A cased louvre."""
    a, b, lo, hi = MK.casing(c, R["vent"], CASE)
    c.paint(a, b, lo, hi, MK.ID_DARK, 1.2, 0.6, height=-0.02)
    for i in range(8):
        z = lo + (i + 0.35) * (hi - lo) / 8
        c.paint(a, b, z, z + 4.6, MK.ID_EDGE, 0.80, 0.8, height=0.0)


def paint_filter(c):
    """The bag filter's side: three doors with stiffened leaves and handles
    over a seam to the hopper."""
    x, y, w, h, p = R["filter"]
    c.paint(*bled(R["filter"]), MK.ID_CAB, 0.72, 1.0, height=0.0)
    for i in range(3):
        a, b = x + (i * 1.0 + 0.06) * p, x + (i * 1.0 + 0.94) * p
        lo, hi = y + 0.28 * p, y + h - 0.10 * p
        c.paint(a - 1.2, b + 1.2, lo - 1.2, hi + 1.2, MK.ID_CAB, 0.46, 0.7, height=0.0)
        c.paint(a, b, lo, hi, MK.ID_CAB, 0.78, 1.0, height=0.02)
        for f in (0.33, 0.66):
            c.mul(a + 3, b - 3, lo + f * (hi - lo), lo + f * (hi - lo) + 1.6, 0.80, ao=0.85)
        c.paint(b - 7, b - 4, lo + 0.45 * (hi - lo), lo + 0.45 * (hi - lo) + 11, MK.ID_HANDLE, 0.7, 0.9, height=0.03)
    c.mul(x - PAD, x + w + PAD, y + 0.18 * p, y + 0.18 * p + 1.4, 0.62, ao=0.7)


def paint_signal(c, name, lit, dark, top):
    """A traffic light's face: a black board, two lenses under visors, one lit."""
    x, y, w, h, _p = R[name]
    c.paint(*bled(R[name]), ID_BLACK, 1.0, 1.0, height=0.0)
    for z, on in ((0.72, top), (0.27, not top)):
        m, n = x + w / 2, y + z * h
        c.disc(m, n + 1.5, 12.6, ID_BLACK, 0.55, 0.6, height=0.0)
        c.disc(m, n, 10.6, lit if on else dark, 1.0, 1.0, height=0.004)


def paint_post(c):
    """A bumper post from the ground up in yellow and black."""
    x, y, w, h, p = R["post"]
    c.paint(*bled(R["post"]), ID_YELLOW, 1.0, 1.0, height=0.0)
    for i in range(2):
        z = y + (0.26 + 0.46 * i) * p
        c.paint(x - PAD, x + w + PAD, z, z + 0.23 * p, ID_BLACK, 1.0, 1.0, height=0.0)
    for i, z in enumerate((0.50, 0.63, 0.70)):
        q = x + w * float(atlas.hash_unit(41, i))
        c.paint(max(x, q - 5), q + 2, y + z * p, y + z * p + 2.0, MK.ID_STEEL, 0.62, 1.0, height=0.0)


# =================================================================== weather
def settle(w, x0, x1, y, y1, p, ids, amount, reach=0.55, wet=0.45):
    """Peat on what stands on the ground at row *y*: thick and damp at the
    foot, thinning over about 2 * *reach* metres with a ragged upper edge."""
    def dry(Y, X, nz):
        z = np.clip((Y - y) / p, 0.0, None) * (1.20 - 0.4 * nz("big"))
        return (amount * np.exp(-(z / reach) ** 2.8) * (0.80 + 0.20 * nz("blotch"))
                + 0.25 * nz("speck") * np.exp(-z / (0.8 * reach)))
    w.coal(x0, x1, y - PAD, y1, dry, ids, dark=0.0)
    w.coal(x0, x1, y - PAD, min(y1, y + 0.7 * p), lambda Y, X, nz: wet * np.exp(
        -np.clip((Y - y) / p, 0.0, None) / 0.13) * (0.5 + 0.5 * nz("blotch")), ids, dark=0.60)


def weather(c):
    """Peat on the foot of the walls and doors, on sills and ledges, thickest
    over the two openings, and thick over everything inside; runs under the
    coping; glass, lamps and lit letters clean."""
    M = MK
    w = weathering.Weather(c, clean=(M.ID_GLASS, M.ID_LAMP, M.ID_LETTER, ID_GO, ID_STOP), coal_dust=PEAT_DUST,
                           steel=(M.ID_STEEL, M.ID_RAIL, M.ID_HANDLE, M.ID_CAB, ID_YELLOW))
    w.grime(0.05)
    w.fade((M.ID_WALL, M.ID_EDGE, M.ID_DOOR, ID_YELLOW), 0.10, 0.03)
    w.wash((M.ID_WALL,), 0.014)
    y0, p = LO_Y0, PPM
    skin = (M.ID_WALL, M.ID_EDGE)
    settle(w, 0, ATLAS, y0, y0 + Z_LAP * p + PAD, p, (M.ID_CONC,) + skin, 0.66, 0.95)
    w.runs(0, ATLAS, y0 + FOOT * p, y0 + Z_LAP * p + PAD, skin, 0.12, 60.0, noise="long")
    k = y0 + FOOT * p                           # what lies on the foot's drip
    w.coal(0, ATLAS, k, k + 9, lambda Y, X, nz: 0.50 * np.exp(-(Y - k) / 2.6) * (0.4 + 0.6 * nz("blotch")), skin, dark=0.05)
    w.add("R", 0, ATLAS, k, k + 16, lambda Y, X, nz: 0.26 * atlas.smoothstep(
        0.8, 1.8, nz("runs")) * np.exp(-(Y - k) / 5.0), skin)
    h0, h1 = HI_Y0, hi_v(Z_WALL)
    w.runs(0, ATLAS, h0 - PAD, h1 + PAD, skin, 0.16, 60.0, noise="long")
    w.coal(0, ATLAS, h0 - PAD, h1 + PAD, lambda Y, X, nz: 0.07 * nz("big"), skin, dark=0.0)
    # over an opening: a brown breath that rises from the door's head
    x, y, rw, rh, _p = R["over"]
    m = x + rw / 2

    def breath(Y, X, nz):
        z, q = np.clip((Y - y) / HI_P, 0.0, None), np.abs(X - m) / PPM
        side = 1.0 - atlas.smoothstep(1.7 + 0.5 * nz("blotch"), 2.95, q)
        rise = np.exp(-(z / (1.55 + 0.6 * nz("big"))) ** 2.0) * (1.0 - atlas.smoothstep(1.9, 2.55, z))
        return side * rise * (0.76 + 0.24 * nz("blotch")) + 0.07 * nz("big")
    w.coal(x - PAD, x + rw + PAD, y - PAD, y + rh + PAD, breath, dark=0.12)
    x, y, rw, rh, _p = R["drum"]
    w.coal(x - PAD, x + rw + PAD, y - PAD, y + rh + PAD, lambda Y, X, nz: 0.30 + 0.35 * nz("blotch")
           + 0.25 * np.clip((Y - y) / rh, 0, 1), dark=0.10)
    x, y, rw, rh, _p = R["drumtop"]
    w.coal(x - PAD, x + rw + PAD, y - PAD, y + rh + PAD, lambda Y, X, nz: 0.72 + 0.25 * nz("blotch"), dark=0.05)
    for n in DOORS:
        x, y, rw, rh, p = R[n]
        settle(w, x - PAD, x + rw + PAD, y, y + rh + PAD, p, (M.ID_DOOR, M.ID_EDGE, M.ID_RUBBER, M.ID_HANDLE), 0.50, 0.50)
        w.spot(x + 0.20 * p, y + 1.02 * p, 0.10 * p, (M.ID_DOOR,))
        q = y + rh                              # and on the ledge over its head
        w.coal(x - PAD, x + rw + PAD, q - 5, q + PAD, lambda Y, X, nz: 0.45 * nz("blotch"), (M.ID_EDGE,), dark=0.05)
    for n in ("win", "booth", "vent", "filter"):            # a sill, a ledge
        x, y, rw, rh, p = R[n]
        w.coal(x - PAD, x + rw + PAD, y - PAD, y + rh, lambda Y, X, nz, y=y, p=p: 0.46 * np.exp(
            -np.clip(Y - y, 0.0, None) / (0.09 * p)) * (0.4 + 0.6 * nz("blotch")),
            (M.ID_EDGE, M.ID_CAB, M.ID_DARK), dark=0.10)
    x, y, rw, rh, p = R["vent"]
    w.coal(x - PAD, x + rw + PAD, y - PAD, y + rh + PAD, lambda Y, X, nz: 0.25 * nz("blotch"), dark=0.0)
    x, y, rw, rh, p = R["post"]
    settle(w, x - PAD, x + rw + PAD, y, y + rh + PAD, p, (ID_YELLOW, ID_BLACK, M.ID_STEEL), 0.80, 0.42)
    x, y, rw, rh, p = R["sign"]
    w.coal(x - PAD, x + rw + PAD, y - PAD, y + rh + PAD, lambda Y, X, nz: 0.16 * nz("blotch"), (M.ID_SIGN,), dark=0.0)
    for n in ("go", "stop"):
        x, y, rw, rh, p = R[n]
        w.coal(x - PAD, x + rw + PAD, y - PAD, y + rh + PAD, lambda Y, X, nz: 0.10 + 0.20 * nz("blotch"),
               (ID_BLACK, ID_GO_OFF, ID_STOP_OFF), dark=0.0)
    # inside: brown to breast height, a film on all of it, thick on the rails
    p, y0 = IN_P, IN_Y0
    settle(w, 0, ATLAS, y0, in_v(Z_CEIL) + PAD, p, (ID_INNER,), 0.70, 1.9, wet=0.2)
    w.coal(0, ATLAS, y0 - PAD, in_v(Z_CEIL) + PAD, lambda Y, X, nz: 0.14 + 0.18 * nz("blotch"), (ID_INNER, ID_PANE), dark=0.10)
    for z in (FOOT, 3.4 + 2.6 / IN_P, 5.4 + 2.6 / IN_P):
        q = in_v(z)
        w.coal(0, ATLAS, q - 0.5, q + 2.2, lambda Y, X, nz: 0.35 + 0.35 * nz("blotch"), (ID_INNER,), dark=0.0)
    y0, y1 = GRATE_Y0, GRATE_Y0 + GRATE_W * GRATE_P         # spilt peat, more toward the plate behind
    w.coal(0, ATLAS, y0 - PAD, y1 + PAD, lambda Y, X, nz: atlas.smoothstep(
        0.62, 1.05, 0.12 + 0.62 * np.clip((Y - y0) / (y1 - y0), 0, 1) + 0.45 * nz("blotch")) * 0.85 + 0.12, dark=0.25)
    y0, y1 = ROOF_Y0, ROOF_Y0 + ROOF_H * ROOF_P   # patches as long as they are wide at the band's own scale
    sy, sx = c.sl(0, ATLAS, y0 - PAD, y1 + PAD)
    patch = atlas.smoothstep(-1.5, 1.5, atlas.noise(c, 77, 60.0, 60.0 * ROOF_P / ROOF_U)[sy, sx])
    w.coal(0, ATLAS, y0 - PAD, y1 + PAD, lambda Y, X, nz: 0.02 + 0.10 * patch, (M.ID_ROOF,), dark=0.05)
    for n, v in (("soffit", 0.25), ("reveal", 0.15), ("floor", 0.45), ("kerb", 0.50), ("frame", 0.35), ("ceil", 0.15),
                 ("yellow", 0.40), ("steeld", 0.25), ("duct", 0.10)):
        x, y, rw, rh = PATCHES[n]
        w.coal(x - PAD, x + rw + PAD, y - PAD, y + rh + PAD, v, dark=0.0)
    for n, f in FLOORS.items():
        DF.weather(w, f, M.ID_FLOOR, bleed=PAD)
        x, y, rw, rh = f.rect
        w.coal(x - PAD, x + rw + PAD, y - PAD, y + rh + PAD, lambda Y, X, nz: 0.35 + 0.25 * nz("blotch"),
               (M.ID_FLOOR,), dark=0.25)


# ==================================================================== checks
def check_regions():
    rects = {k: v[:4] for k, v in R.items()}
    rects.update({"patch_" + k: r for k, r in PATCHES.items()})
    bad = atlas.region_problems(rects, ATLAS, bands_top=BANDS_TOP)
    if set(PATCHES) != set(PATCH_SPEC):
        bad.append("patches without a colour: %s" % sorted(set(PATCHES) ^ set(PATCH_SPEC)))
    if bad:
        raise ValueError("atlas layout: " + "; ".join(bad))


# ================================================================== painting
def paint(ss=atlas.SS):
    """Paint once: ids, shade, AO and height. Colour comes later, per variant."""
    check_regions()
    c = atlas.Canvas(ATLAS, ss, PPM)
    paint_wall(c)
    paint_inner(c)
    paint_roof(c)
    paint_grate(c)
    paint_over(c)
    paint_drum(c)
    MK.steel_door(c, R["entry"], CASE)
    MK.steel_door(c, R["exit"], CASE, light=False)
    MK.window(c, R["win"], CASE, 4)
    MK.window(c, R["booth"], CASE, 2)
    paint_vent(c)
    paint_filter(c)
    paint_signal(c, "go", ID_GO, ID_STOP_OFF, False)
    paint_signal(c, "stop", ID_STOP, ID_GO_OFF, True)
    paint_post(c)
    MK.sign(c, R["sign"], "TURVE", 0.46, 0.085, track=0.16)
    for f in FLOORS.values():
        DF.paint(c, f, MK.ID_FLOOR, bleed=PAD)
    atlas.paint_patches(c, PATCHES, PATCH_SPEC)
    MK.grain(c)
    weather(c)
    paint_far(c)
    c.pad()
    return c


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "export":
        for q in MK.export(ASSET, os.path.join(HERE, "export"), paint(), VARIANTS, SURFACE, FIXED, emit=EMIT,
                           dusty=(MK.ID_WALL, MK.ID_DOOR, MK.ID_EDGE, MK.ID_STEEL, MK.ID_CAB)):
            print(q)
    else:
        print(__doc__)
