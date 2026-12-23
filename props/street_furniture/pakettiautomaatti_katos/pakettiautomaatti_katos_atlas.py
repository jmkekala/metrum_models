# SPDX-License-Identifier: GPL-3.0-or-later

"""pakettiautomaatti_katos: the parcel locker's dimensions, atlas and textures.

The numbers build.py builds from and the pixels they are painted into live
here together. Write the textures, from the repository root, before the
Blender build reads them:

    python3 props/street_furniture/pakettiautomaatti_katos/pakettiautomaatti_katos_atlas.py export

Build frame: metres, Z up, the doors toward -Y, the origin on the ground at
the centre of the plinth, which is what touches the ground.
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
import lettering  # noqa: E402
import weathering  # noqa: E402
import yard_timber as YT  # noqa: E402

ASSET = "pakettiautomaatti_katos"

# ================================================================ geometry
HW = 1.25                                 # half the width, canopy and body alike
HWP = 1.23                                # half the plinth's
Y_BACK, Y_PLINTH = 0.305, -0.305          # the back plane, one with the plinth's back; its front
Y_FRONT, Y_TIP = -0.345, -0.465           # the cheeks' front; the canopy's edge
Z_PLINTH, Z_SILL, Z_HEAD = 0.12, 0.17, 1.88
Z_TIP, Z_EDGE, Z_REAR = 2.20, 2.25, 2.17  # the fascia's top, the roof's front and back edge
CHEEK = 0.05                              # width of the frame either side of the doors
Y_DOOR = -0.295                           # the door leaves, 50 mm behind the frame
SET = 0.020                               # the fascia behind its frame, square to the rake
RAKE = math.hypot(Y_TIP - Y_FRONT, Z_TIP - Z_HEAD)
FASCIA = RAKE + Z_EDGE - Z_TIP
ROOF = math.hypot(Y_BACK - Y_TIP, Z_EDGE - Z_REAR)

# the doors: columns from the left, and heights in twelfths from the sill up
UNIT = (Z_HEAD - Z_SILL) / 12.0
COLUMNS = ((-1.20, -0.70, (4, 2, 2, 1, 1, 2)),
           (-0.70, -0.30, (5, -5, 2)),      # the control column; -5 is its plate
           (-0.30, 0.20, (3, 3, 1, 1, 1, 1, 2)),
           (0.20, 0.70, (2, 2, 1, 1, 1, 1, 4)),
           (0.70, 1.20, (6, 2, 2, 2)))
ACCENT = {(0, 0), (2, 1), (3, 6), (4, 1)}   # (column, door) in the accent colour
GAP = 0.008

# the control unit: a housing standing out of its column's plate, a small hood over it
CX, C_HW = -0.50, 0.15
CZ0, CZ1 = 0.98, 1.46
C_OUT = (0.050, 0.030)                      # out from the doors at its foot and its head
H_HW, H_Z, H_T, H_OUT = 0.175, 1.46, 0.030, 0.115

# ================================================================== atlas
(ID_BODY, ID_DOOR, ID_ACCENT, ID_GAP, ID_SCREEN, ID_UNIT, ID_KEY, ID_INK, ID_ROOF,
 ID_LABEL) = range(1, 11)
SURFACE = {ID_BODY: (0.52, 0.0), ID_DOOR: (0.46, 0.0), ID_ACCENT: (0.46, 0.0),
           ID_GAP: (0.85, 0.0), ID_SCREEN: (0.10, 0.0), ID_UNIT: (0.50, 0.0),
           ID_KEY: (0.42, 0.0), ID_INK: (0.50, 0.0), ID_ROOF: (0.58, 0.0),
           ID_LABEL: (0.50, 0.0)}
FIXED = {ID_BODY: (68, 71, 74), ID_DOOR: (184, 186, 183), ID_GAP: (30, 31, 32),
         ID_SCREEN: (48, 51, 54), ID_UNIT: (92, 95, 97), ID_KEY: (158, 160, 158),
         ID_INK: (214, 214, 208), ID_ROOF: (78, 81, 83), ID_LABEL: (202, 201, 194)}
VARIANTS = {"blue_grey": {ID_ACCENT: (94, 108, 121)}, "ochre": {ID_ACCENT: (162, 128, 70)}}
DEFAULT_VARIANT = "blue_grey"
CLEAN = (ID_SCREEN,)

SHEET = YT.Sheet(strips={}, size=512, ppm=96.0, gap=6,
                 rects={"front": (2 * HW, Z_HEAD), "fascia": (2 * HW, FASCIA),
                        "roof": (2 * HW, ROOF), "side": (Y_BACK - Y_TIP, Z_EDGE),
                        "back": (2 * HW, Z_EDGE)},
                 patches=("reveal", "soffit", "under", "unit", "hood"))
m = SHEET.m


def doors():
    """(column, index, x0, x1, z0, z1) of every leaf; the control plate has
    index None."""
    for k, (x0, x1, units) in enumerate(COLUMNS):
        z = Z_SILL
        for i, n in enumerate(units):
            top = z + abs(n) * UNIT
            yield k, (i if n > 0 else None), x0, x1, z, top
            z = top


# ================================================================ painting
class Face:
    """Painting on a region in metres, from its own origin."""

    def __init__(self, c, name, x0, z0):
        self.c, (self.px, self.py, _, _) = c, SHEET.rects[name]
        self.x0, self.z0 = x0, z0

    def x(self, x):
        return self.px + m(x - self.x0)

    def y(self, z):
        return self.py + m(z - self.z0)

    def box(self, x0, x1, z0, z1):
        return self.x(x0), self.x(x1), self.y(z0), self.y(z1)


def front(c):
    F = Face(c, "front", -HW, 0.0)
    c.paint(*F.box(-HW - .03, HW + .03, -.03, Z_HEAD + .03), ID_BODY, 1.0, 1.0, 0.0)
    c.paint(*F.box(-HW - .03, HW + .03, -.03, Z_PLINTH), ID_BODY, 0.80, 0.85, 0.0)
    fx = 1.20
    c.paint(*F.box(-fx, fx, Z_SILL, Z_HEAD), ID_GAP, 1.0, 0.6, -0.010)
    for k, i, x0, x1, z0, z1 in doors():
        r = F.box(x0 + GAP / 2, x1 - GAP / 2, z0 + GAP / 2, z1 - GAP / 2)
        if i is None:
            c.paint(*r, ID_DOOR, 0.97, 1.0, 0.0)
            continue
        mid = ID_ACCENT if (k, i) in ACCENT else ID_DOOR
        c.paint(*r, mid, 0.975 + 0.05 * float(atlas.hash_unit(k, i, 5)), 1.0)
        c.bevel(*r, 0.002, 0.7, base=0.0)
        # the leaf's number plate, top left
        a, b = x0 + 0.030, z1 - 0.030
        c.paint(*F.box(a, a + 0.036, b - 0.020, b), ID_GAP, 1.6, 1.0)
    # how it works: a pale sheet on the door over the control unit
    _, _, x0, x1, z0, z1 = [d for d in doors() if d[0] == 1][-1]
    a, b = x0 + 0.05, x1 - 0.05
    c.paint(*F.box(a, b, z0 + 0.045, z1 - 0.065), ID_LABEL, 1.04, 1.0)
    for n in range(3):                       # three steps, a mark and a line each
        z = z1 - 0.095 - 0.045 * n
        c.paint(*F.box(a + 0.02, a + 0.045, z - 0.012, z + 0.012), ID_ACCENT, 1.0)
        c.paint(*F.box(a + 0.065, b - 0.03 - 0.05 * (n % 2), z - 0.006, z + 0.006), ID_GAP, 2.2)
    control(c, F)
    # the doors stand behind the frame and under the canopy
    c.mul(*F.box(-fx, fx, Z_HEAD - 0.05, Z_HEAD), 0.90, ao=0.75)
    c.mul(*F.box(-fx, -fx + 0.02, Z_SILL, Z_HEAD), 0.93, ao=0.8)
    c.mul(*F.box(fx - 0.02, fx, Z_SILL, Z_HEAD), 0.93, ao=0.8)


def control(c, F):
    """The control unit's front as the plate shows it: hood, screen, reader,
    keys and a slot for the receipt."""
    c.paint(*F.box(CX - C_HW, CX + C_HW, CZ0, CZ1), ID_UNIT, 1.0, 1.0, 0.0)
    c.paint(*F.box(CX - H_HW, CX + H_HW, H_Z, H_Z + H_T), ID_BODY, 1.0, 1.0, 0.0)
    c.mul(*F.box(CX - C_HW, CX + C_HW, CZ1 - 0.02, CZ1), 0.80, ao=0.7)
    sx, sz = 0.085, 1.345                    # the screen, 0.17 x 0.10, and its frame
    c.paint(*F.box(CX - sx - .012, CX + sx + .012, sz - .062, sz + .062), ID_GAP, 1.1, 1.0, 0.001)
    c.paint(*F.box(CX - sx, CX + sx, sz - .05, sz + .05), ID_SCREEN, 1.0, 1.0, 0.0)
    for j in range(4):                       # the keys, four rows of three
        for i in range(3):
            x, z = CX - 0.075 + 0.036 * i, 1.215 - 0.036 * j
            c.paint(*F.box(x - .013, x + .013, z - .013, z + .013), ID_KEY, 1.0, 1.0, 0.002)
    x = CX + 0.075                           # the code reader's window
    c.paint(*F.box(x - .035, x + .035, 1.150, 1.230), ID_GAP, 1.1, 1.0, -0.002)
    c.paint(*F.box(x - .035, x + .035, 1.100, 1.112), ID_GAP, 1.0, 0.8, -0.004)
    c.paint(*F.box(CX - .09, CX + .09, 1.020, 1.034), ID_GAP, 1.0, 0.8, -0.004)


def fascia(c):
    F = Face(c, "fascia", -HW, 0.0)
    c.paint(*F.box(-HW - .03, HW + .03, -.03, FASCIA + .03), ID_BODY, 1.0, 1.0, 0.0)
    c.paint(*F.box(-HW - .03, HW + .03, RAKE, FASCIA + .03), ID_ROOF, 1.0, 1.0, 0.0)
    c.mul(*F.box(-HW + CHEEK, HW - CHEEK, RAKE - 0.02, RAKE), 0.88, ao=0.8)
    # a parcel and the word, centred on the fascia together
    cap, weight, track, side = m(0.145), m(0.026), 0.24, 0.185
    word = lettering.text_width("PAKETIT", cap, track, weight)
    x = F.x(0.0) - (m(side) + m(0.10) + word) / 2.0
    y = F.y(RAKE / 2) - cap / 2.0
    s, h, w = m(side), cap, m(0.016)
    y0, y1 = y - weight / 2 + w / 2, y + h + weight / 2 - w / 2
    for a, b in (((x, y0), (x + s, y0)), ((x + s, y0), (x + s, y1)), ((x + s, y1), (x, y1)),
                 ((x, y1), (x, y0)), ((x, y0 + 0.68 * (y1 - y0)), (x + s, y0 + 0.68 * (y1 - y0))),
                 ((x + s / 2, y1), (x + s / 2, y0 + 0.42 * (y1 - y0)))):
        c.stroke(a, b, w, ID_INK, 1.0)
    lettering.text(c, "PAKETIT", x + s + m(0.10), y, cap, weight, ID_INK, track, shade=1.0)


def side(c):
    """The end sheet, its front edge at the region's left: a seam between
    the carcass and the canopy's cheek, a louvre high at the back."""
    F = Face(c, "side", Y_TIP, 0.0)
    c.paint(*F.box(Y_TIP - .03, Y_BACK + .03, -.03, Z_EDGE + .03), ID_BODY, 1.0, 1.0, 0.0)
    c.paint(*F.box(Y_TIP - .03, Y_BACK + .03, -.03, Z_PLINTH), ID_BODY, 0.80, 0.85, 0.0)
    c.paint(*F.box(Y_FRONT, Y_BACK + .03, Z_HEAD, Z_HEAD + 0.008), ID_BODY, 0.62, 0.7, -0.004)
    c.paint(*F.box(-0.012, -0.004, Z_PLINTH, Z_HEAD), ID_BODY, 0.62, 0.7, -0.004)
    for i in range(6):
        z = 1.60 + 0.032 * i
        c.paint(*F.box(0.06, 0.24, z, z + 0.014), ID_GAP, 1.0, 0.6, -0.006)


def flat(c, name, mid, seams, along):
    """A plain sheet with standing or flat seams at *seams* metres."""
    x, y, w, h = SHEET.rects[name]
    c.paint(x - 3, x + w + 3, y - 3, y + h + 3, mid, 1.0, 1.0, 0.0)
    for s in seams:
        q = x + m(s)
        c.paint(q - 0.4, q + 0.4, y - 3, y + h + 3, mid, 0.70, 0.75, along)


def paint(ss=atlas.SS):
    c = atlas.Canvas(SHEET.size, ss, SHEET.ppm)
    front(c)
    fascia(c)
    side(c)
    flat(c, "roof", ID_ROOF, (0.625, 1.25, 1.875), 0.006)
    flat(c, "back", ID_BODY, (0.835, 1.665), -0.003)
    atlas.paint_patches(c, SHEET.patches, {
        "reveal": (ID_BODY, 0.88, 0.75), "soffit": (ID_BODY, 0.72, 0.55),
        "under": (ID_BODY, 0.55, 0.4), "unit": (ID_UNIT, 0.92, 0.9),
        "hood": (ID_BODY, 1.0, 1.0)}, bleed=2)
    metal = np.isin(c.mid, (ID_BODY, ID_ROOF, ID_DOOR, ID_ACCENT, ID_UNIT))
    c.shade[metal] *= (1.0 + 0.018 * atlas.noise(c, 41, 22.0))[metal]
    weather(c)
    c.pad()
    return c


def weather(c):
    """Moderate and cared for: splash at the foot, faint runs from the seams
    of the doors, dust on the roof, hands round the keys."""
    w = weathering.Weather(c, clean=(ID_SCREEN,), steel=(ID_ROOF,))
    w.grime(0.03)
    w.fade((ID_ACCENT,), 0.08, 0.02)
    F = Face(c, "front", -HW, 0.0)
    skin = (ID_BODY, ID_DOOR, ID_ACCENT)
    w.splash(*F.box(-HW - .03, HW + .03, -.03, 0.9), skin, amount=0.38, fall=0.20)
    for k, i, x0, x1, z0, z1 in doors():
        if i is not None:
            w.runs(*F.box(x0, x1, z0, z1), (ID_DOOR, ID_ACCENT), 0.15, m(0.14))
    w.spot(F.x(CX - 0.02), F.y(1.13), m(0.08), (ID_UNIT, ID_KEY), 0.12)
    for name in ("side", "back"):
        x, y, rw, rh = SHEET.rects[name]
        w.splash(x - 3, x + rw + 3, y - 3, y + rh, (ID_BODY,), amount=0.26, fall=0.16)
        w.runs(x - 3, x + rw + 3, y, y + rh, (ID_BODY,), 0.10, m(0.35))
    x, y, rw, rh = SHEET.rects["fascia"]
    w.runs(x - 3, x + rw + 3, y, y + rh, (ID_BODY,), 0.10, m(0.12))
    x, y, rw, rh = SHEET.rects["roof"]
    w.add("D", x - 3, x + rw + 3, y - 3, y + rh + 3,
          lambda Y, X, nz: 0.14 + 0.22 * nz("blotch") + 0.10 * nz("speck"), (ID_ROOF,))


def check_layout():
    out = SHEET.problems()
    for k, (x0, x1, units) in enumerate(COLUMNS):
        if sum(abs(u) for u in units) != 12:
            out.append("column %d is not twelve units high" % k)
        if k and abs(x0 - COLUMNS[k - 1][1]) > 1e-9:
            out.append("column %d does not follow its neighbour" % k)
    if abs(COLUMNS[0][0] + HW - CHEEK) > 1e-9 or abs(COLUMNS[-1][1] - HW + CHEEK) > 1e-9:
        out.append("the columns do not fill the frame")
    plate = next(d for d in doors() if d[1] is None)
    if not (plate[4] < CZ0 and H_Z + H_T < plate[5] and plate[2] < CX - H_HW and CX + H_HW < plate[3]):
        out.append("the control unit leaves its plate")
    if min(Y_DOOR - o for o in C_OUT) < Y_TIP or Y_DOOR - H_OUT < Y_TIP:
        out.append("the control unit stands out past the canopy")
    return out


if __name__ == "__main__":
    YT.run(sys.modules[__name__], HERE)
