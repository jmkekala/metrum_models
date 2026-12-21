# SPDX-License-Identifier: GPL-3.0-or-later

"""kasvihuone_lasi: the glass greenhouse's dimensions, atlas and textures.

The numbers build.py builds from and the pixels they are painted into live
here together. Write the textures, from the repository root, before the
Blender build reads them:

    python3 props/yard/kasvihuone_lasi/kasvihuone_lasi_atlas.py export

Build frame: metres, Z up, the door gable toward -Y, the origin on the
ground at the middle of the plinth, which is the plan bounds.
"""

import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
SCRIPTS = os.path.normpath(os.path.join(HERE, "..", "..", "..", "scripts"))
if SCRIPTS not in sys.path:
    sys.path.insert(0, SCRIPTS)
import atlas  # noqa: E402
import glazing  # noqa: E402
import weathering  # noqa: E402
import yard_timber as YT  # noqa: E402

ASSET = "kasvihuone_lasi"

# ================================================================ geometry
PX, PY, PZ = 1.12, 1.475, 0.12 # the plinth: half width, half length, height
GX = 1.07                      # the glass of the long sides
YF, YB = -1.432, 1.445         # the glass of the two gables
EAVE, RIDGE = 1.55, 2.26       # over the gutters, over the ridge cap
ZE, ZR = 1.535, 2.235          # the glass at the eaves and the ridge
BAR, PROUD = 0.046875, 0.022   # a glazing bar: 3 px wide, its height off the glass
BAYS = 4                       # along each side
DOOR_W, DOOR_Z = 0.74, 1.90    # the door leaf, hung outside; its top
VENT_BAY, VENT_L, VENT_T = 2, 0.62, 0.03        # the roof vent on the +X slope
VENT_OPEN = math.radians(17.0)
L_ = YB - YF
SLOPE = math.hypot(GX, ZR - ZE)
PITCH = math.atan2(ZR - ZE, GX)

# ================================================================== atlas
ID_FRAME, ID_GLASS, ID_PLANT, ID_PLINTH, ID_DARK, ID_STEEL = 1, 2, 3, 4, 5, 6
CLEAN = (ID_GLASS, ID_PLANT, ID_DARK)
SURFACE = {ID_FRAME: (0.45, 0.0), ID_GLASS: (glazing.ROUGHNESS, 0.0),
           ID_PLANT: (glazing.ROUGHNESS, 0.0), ID_PLINTH: (0.90, 0.0), ID_DARK: (0.90, 0.0),
           ID_STEEL: (0.40, 0.7)}
VARIANTS = {
    "anthracite": {ID_FRAME: (92, 95, 98)},
    "aluminium": {ID_FRAME: (170, 173, 175)},
}
DEFAULT_VARIANT = "anthracite"
# No glazing.rooms(): its lit far wall belongs to a room, and there is none
# behind this glass. The panes keep the band's level, the plants stand behind
# them: the glass's roughness, and its level tinted green.
FIXED = {ID_GLASS: (54, 58, 61), ID_PLANT: (54, 62, 51), ID_PLINTH: (134, 131, 124),
         ID_DARK: (34, 37, 35), ID_STEEL: (150, 151, 150)}

SHEET = YT.Sheet(
    strips={"bar": (BAR, PROUD, ID_FRAME), "gutter": (0.07, 0.05, ID_FRAME),
            "ridge": (0.16, 0.0, ID_FRAME), "plinth": (PZ, 0.05, ID_PLINTH)},
    rects={"front": (2 * GX, ZR - PZ), "back": (2 * GX, ZR - PZ), "side": (L_, ZE - PZ),
           "roof": (L_, SLOPE), "roof_vent": (L_, SLOPE), "door": (DOOR_W, DOOR_Z - PZ),
           "vent": (L_ / BAYS, VENT_L)},
    patches=("frame", "dark", "plinth", "glass"))
m = SHEET.m


def bay(k):
    """Metres from the front glass to bar *k* of the long sides, 0 .. BAYS."""
    return L_ * k / BAYS


# ================================================================ painting
def bar(c, x0, x1, y0, y1, h=PROUD):
    YT.board(c, x0, x1, y0, y1, ID_FRAME, h=h, soft=0.5)


def glass(c, x, y, w, h, top=None):
    """Glass over a rect, each bay at a level of its own, a little darker
    toward its foot; with *top* metres of plants behind it, ragged and
    fading into the dark over them."""
    sy, sx, Y, X = c.field(x, x + w, y, y + h)
    big, leaf = atlas.noise(c, 31, 14.0)[sy, sx], atlas.noise(c, 32, 2.4)[sy, sx]
    pane = np.floor((X - x) / m(L_ / BAYS)).astype(np.int64)
    c.mid[sy, sx] = ID_GLASS
    c.shade[sy, sx] = (0.93 + 0.10 * atlas.hash_unit(pane, int(x), int(y)) + 0.05 * (Y - y) / h
                       + 0.012 * big).astype(np.float32)
    c.ao[sy, sx], c.height[sy, sx] = 1.0, 0.0
    if top is None:
        return
    k = np.floor((X - x) / m(0.36)).astype(np.int64)                    # plant by plant
    t = (X - x) / m(0.36) - k - 0.5
    line = m(top) * (0.62 + 0.42 * atlas.hash_unit(k, int(x), 7)) * (1.0 - 0.9 * t ** 2)
    n = c.size * c.ss
    fine = np.random.RandomState(33).rand(n, n).astype(np.float32)[sy, sx]
    hit = Y - y < line + 3.0 * leaf + 9.0 * (fine - 0.5)
    c.mid[sy, sx][hit] = ID_PLANT
    c.shade[sy, sx][hit] = np.clip(0.99 + 0.07 * leaf + 0.03 * big, 0.90, 1.10)[hit]


def gable(c, name):
    x, y, w, h = SHEET.rects[name]
    glass(c, x, y, w, h, top=0.95)
    b, ze = m(BAR), y + m(ZE - PZ)
    cx = x + w / 2.0
    uprights = (DOOR_W / 2 + 0.01, -DOOR_W / 2 - 0.01) if name == "front" else (0.36, -0.36)
    for u in uprights:                          # up to the rake
        q = y + m(ZR - PZ - abs(u) * math.tan(PITCH))
        bar(c, cx + m(u) - b / 2, cx + m(u) + b / 2, y, q)
    if name == "back":
        bar(c, x, x + w, y + m(0.70), y + m(0.70) + b * 0.8, h=0.015)
        bar(c, x, x + w, ze - b, ze)
    else:
        bar(c, x, x + w, ze - b, ze)            # the door's track over the whole gable
        bar(c, x, x + w, y + m(DOOR_Z - PZ) - b, y + m(DOOR_Z - PZ))
    bar(c, x, x + w, y, y + b * 1.2)
    for a in (x, x + w - b):
        bar(c, a, a + b, y, ze)
    # the rakes, square to the slope, a soft arris on the slant
    sy, sx, Y, X = c.field(x, x + w, y, y + h)
    d = (m(ZR - PZ) - (Y - y)) * math.cos(PITCH) - np.abs(X - cx) * math.sin(PITCH)
    hit = d < b * 0.85
    c.mid[sy, sx][hit] = ID_FRAME
    c.shade[sy, sx][hit] = 1.0
    c.height[sy, sx][hit] = (PROUD * np.clip((b * 0.85 - d) / 2.0, 0.0, 1.0))[hit]


def side(c):
    x, y, w, h = SHEET.rects["side"]
    glass(c, x, y, w, h, top=0.85)
    b = m(BAR)
    for k in range(1, BAYS):
        bar(c, x + m(bay(k)) - b / 2, x + m(bay(k)) + b / 2, y, y + h)
    for a in (x, x + w - b):
        bar(c, a, a + b, y, y + h)
    bar(c, x, x + w, y, y + b * 1.2)
    bar(c, x, x + w, y + h - b, y + h)
    bar(c, x, x + w, y + m(0.70), y + m(0.70) + b * 0.8, h=0.015)       # the staging's rail


def roof(c, name):
    x, y, w, h = SHEET.rects[name]
    glass(c, x, y, w, h)
    b = m(BAR)
    if name == "roof_vent":                     # the hole under the open vent
        x0, x1 = x + m(bay(VENT_BAY)), x + m(bay(VENT_BAY + 1))
        y0 = y + h - m(VENT_L)
        c.paint(x0, x1, y0, y + h, mid=ID_DARK, shade=1.0, ao=0.5, height=-0.02)
        bar(c, x0, x1, y0 - b, y0)
    for k in range(1, BAYS):
        bar(c, x + m(bay(k)) - b / 2, x + m(bay(k)) + b / 2, y, y + h)
    for a in (x, x + w - b):
        bar(c, a, a + b, y, y + h)
    bar(c, x, x + w, y, y + b)
    bar(c, x, x + w, y + h - b, y + h)


def door(c):
    """A sliding leaf: two panes, a deep rail between them, a pull."""
    x, y, w, h = SHEET.rects["door"]
    glass(c, x, y, w, h, top=0.62)
    b = m(0.055)
    for a in (x, x + w - b):
        bar(c, a, a + b, y, y + h, h=0.01)
    bar(c, x, x + w, y, y + b * 1.4, h=0.01)
    bar(c, x, x + w, y + h - b, y + h, h=0.01)
    bar(c, x, x + w, y + m(0.78), y + m(0.90), h=0.01)
    c.stroke((x + w - m(0.11), y + m(0.80)), (x + w - m(0.11), y + m(0.88)), 1.6, mid=ID_STEEL,
             shade=1.0, height=0.03)


def paint(ss=atlas.SS):
    c = atlas.Canvas(SHEET.size, ss, SHEET.ppm)
    n = c.size
    for name in ("bar", "gutter", "ridge", "plinth"):
        y, h = SHEET.rows[name]
        mid = SHEET.strips[name][2]
        c.paint(0, n, y, y + h, mid=mid, shade=1.0, ao=1.0, height=0.0)
    y, h = SHEET.rows["gutter"]                 # its lip
    c.bevel(0, n, y, y + m(0.07), 0.008, 1.0, axes="y")
    y, h = SHEET.rows["plinth"]
    sl = c.sl(0, n, y, y + h)
    c.shade[sl] = 1.0 + 0.04 * atlas.noise(c, 21, 3.0)[sl]
    gable(c, "front")
    gable(c, "back")
    side(c)
    roof(c, "roof")
    roof(c, "roof_vent")
    door(c)
    x, y, w, h = SHEET.rects["vent"]
    glass(c, x, y, w, h)
    b = m(BAR)
    for r in ((x, x + b, y, y + h), (x + w - b, x + w, y, y + h), (x, x + w, y, y + b),
              (x, x + w, y + h - b, y + h)):
        bar(c, *r, h=0.01)
    atlas.paint_patches(c, SHEET.patches, {
        "frame": (ID_FRAME, 0.95, 0.95), "dark": (ID_DARK, 1.0, 0.6),
        "plinth": (ID_PLINTH, 0.95, 0.9), "glass": (ID_GLASS, 1.0, 0.7)})
    weather(c)
    c.pad()
    return c


def weather(c):
    """Kept clean: a thin film of dirt and green along the frame's foot and
    in the gutters, soil splashed on the plinth."""
    w = weathering.Weather(c, clean=(ID_GLASS, ID_PLANT, ID_DARK), steel=(ID_FRAME, ID_STEEL))
    n = c.size
    w.grime(0.03)
    w.fade((ID_FRAME,), amount=0.05, base=0.01)
    for name in ("front", "back", "side", "door"):
        x, y, rw, h = SHEET.rects[name]
        w.add("D", x, x + rw, y, y + m(0.3), lambda Y, X, nz: 0.14 * np.exp(
            -(Y - y) / m(0.06)) * (0.5 + 0.5 * nz("blotch")), (ID_FRAME,))
        w.add("G", x, x + rw, y, y + m(0.3), lambda Y, X, nz: 0.10 * np.exp(
            -(Y - y) / m(0.05)) * nz("blotch"), (ID_FRAME,))
    y, h = SHEET.rows["gutter"]
    w.add("D", 0, n, y, y + h, lambda Y, X, nz: 0.08 * nz("blotch"), (ID_FRAME,))
    y, h = SHEET.rows["plinth"]
    w.plinth(0, n, y, y + m(PZ), (ID_PLINTH,))
    return w


def check_layout():
    out = SHEET.problems()
    if DOOR_Z + 0.02 > ZR - (DOOR_W / 2) * math.tan(PITCH):
        out.append("the door reaches the rakes")
    if GX + PROUD > PX or YB + PROUD > PY or -YF + PROUD > PY:
        out.append("a bar stands out past the plinth")
    return out


if __name__ == "__main__":
    YT.run(sys.modules[__name__], HERE)
