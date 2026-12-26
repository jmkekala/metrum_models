# SPDX-License-Identifier: GPL-3.0-or-later

"""rengaspainepiste: the tyre air station's dimensions, atlas and textures.

The numbers build.py builds from and the pixels they are painted into live
here together. Write the textures, from the repository root, before the
Blender build reads them:

    python3 props/shop_yard/rengaspainepiste/rengaspainepiste_atlas.py export

Build frame: metres, Z up, display and sign toward -Y, the hose at +X and
the water can at -X, the origin on the ground at the middle of the foot,
which is also the middle of the plan bounds.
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

ASSET = "rengaspainepiste"

# ================================================================ geometry
FX, FY, FZ = 0.30, 0.23, 0.08  # the concrete foot: half width, half depth, height
FOOT_CUT = 0.03                # its corners, cut
CX, CY = 0.21, 0.175           # the column's half width and half depth
CORNER = 0.055                 # the radius of its upright edges
TOP = 1.50
RAKE_Z, LEAN = 1.00, 0.11      # the front leans back from this height, by this much at the top
CROWN = 0.016                  # the top edge, eased
DISPLAY = (0.145, 1.17, 1.41)  # the display housing: half width, foot, head
SIGN = (0.145, 0.53, 0.94)     # the sign plate: half width, foot, head
# the hose
HOSE_R = 0.011
HOOK = (0.239, -0.126, 0.985)  # where the loops hang, at the middle of the hook's arm
YAW = math.radians(26.0)       # the loops' plane, turned from the column's side to the front
# half width and lowest point, one per hanging loop
LOOPS = ((0.106, 0.345), (0.094, 0.425), (0.083, 0.290))
LAY = 0.0115                   # the two turns' offset along the hook, either side of its middle
GLAND = (0.205, -0.100, 0.625)  # where the hose leaves the column
HOLSTER = (0.264, 0.020, 0.084, 1.10, 1.19)    # outer x, y0, y1, z0, z1
# the water can
CAN = (-0.2535, 0.040, 0.078, 0.52, 0.675)       # middle x, half x, half y, foot, rim
CAN_Y = 0.030

# =============================================================== materials
(BODY, FASCIA, SCREEN, SEG, PLATE, INK, RUBBER, ZINC, CONC, CAN_ID, DARK, KEY) = range(1, 13)
CLEAN = (SCREEN, SEG)
SURFACE = {BODY: (0.46, 0.0), FASCIA: (0.50, 0.0), SCREEN: (0.22, 0.0), SEG: (0.24, 0.0),
           PLATE: (0.45, 0.0), INK: (0.45, 0.0), RUBBER: (0.68, 0.0), ZINC: (0.42, 0.7),
           CONC: (0.90, 0.0), CAN_ID: (0.52, 0.0), DARK: (0.85, 0.0), KEY: (0.40, 0.5)}
LIGHT, NIGHT = (212, 211, 204), (48, 54, 60)
VARIANTS = {
    "blue_grey": {BODY: (83, 97, 111), PLATE: LIGHT, INK: NIGHT},
    "red": {BODY: (126, 57, 50), PLATE: LIGHT, INK: NIGHT},
    "light_grey": {BODY: (156, 159, 157), PLATE: (62, 74, 86), INK: LIGHT},
}
DEFAULT_VARIANT = "blue_grey"
FIXED = {FASCIA: (56, 59, 62), SCREEN: (31, 35, 37), SEG: (66, 73, 73), RUBBER: (40, 40, 41),
         ZINC: (150, 153, 154), CONC: (158, 155, 148), CAN_ID: (74, 98, 78), DARK: (36, 36, 36),
         KEY: (170, 173, 173)}

# ================================================================== atlas
PPM = 128.0
# width, height in metres, texels per metre
R = {"front": (2 * CX, TOP - FZ, 256), "side": (2 * CY, TOP - FZ, 160),
     "back": (2 * CX, TOP - FZ, 160), "top": (2 * CX, 2 * CY, 128),
     "foot": (2 * FX, 2 * FY, 128), "can": (0.36, 0.22, 160)}
SHEET = YT.Sheet({"hose": (0.07, 0.0, RUBBER), "steel": (0.04, 0.0, ZINC),
                  "can": (0.05, 0.0, CAN_ID),
                  "curb": (FZ, 0.0, CONC)},
                 {k: (w * d / PPM, h * d / PPM) for k, (w, h, d) in R.items()},
                 ("rubber", "zinc", "dark", "fascia", "can", "conc"), size=512, ppm=PPM, gap=6)


def at(name, u, v):
    """Metres in a region to atlas pixels."""
    x, y, _, _ = SHEET.rects[name]
    return x + u * R[name][2], y + v * R[name][2]


def box(name, u0, u1, v0, v1):
    a, b = at(name, u0, v0)
    c, d = at(name, u1, v1)
    return a, c, b, d


def lean(z):
    """How far the front face stands back at height *z*."""
    return LEAN * max(0.0, z - RAKE_Z) / (TOP - RAKE_Z)


# ================================================================ painting
def seam(c, name, u0, u1, v0, v1):
    """A panel's joint: a dark line round the rect, its edges eased."""
    a, b, p, q = box(name, u0, u1, v0, v1)
    e = 0.9
    for r in ((a, b, p, p + e), (a, b, q - e, q), (a, a + e, p, q), (b - e, b, p, q)):
        c.paint(*r, shade=0.55, ao=0.6, height=-0.003)


def tyre(c, cx, cy, r):
    """The pictogram: a tyre with its tread blocks, rim and hub, and an air
    arrow going in at its side."""
    c.disc(cx, cy, r, mid=INK, inner=0.60 * r)
    for k in range(18):                         # the tread's grooves
        t = 2 * math.pi * k / 18
        d = (math.cos(t), math.sin(t))
        c.stroke((cx + 0.91 * r * d[0], cy + 0.91 * r * d[1]),
                 (cx + 1.05 * r * d[0], cy + 1.05 * r * d[1]), 0.085 * r, mid=PLATE)
    c.disc(cx, cy, 0.46 * r, mid=INK, inner=0.36 * r)
    for k in range(5):
        t = 2 * math.pi * k / 5 + math.pi / 2
        c.stroke((cx, cy), (cx + 0.40 * r * math.cos(t), cy + 0.40 * r * math.sin(t)),
                 0.11 * r, mid=INK)
    c.disc(cx, cy, 0.13 * r, mid=INK)


def segments(c, x, y, w, h, t):
    """One unlit seven-segment figure."""
    m = y + h / 2
    g = 0.35 * t
    for p, q in (((x, y), (x + w, y)), ((x, m), (x + w, m)), ((x, y + h), (x + w, y + h)),
                 ((x, y), (x, m)), ((x, m), (x, y + h)), ((x + w, y), (x + w, m)),
                 ((x + w, m), (x + w, y + h))):
        if p[1] == q[1]:
            c.paint(p[0] + g, q[0] - g, p[1] - t / 2, p[1] + t / 2, mid=SEG)
        else:
            c.paint(p[0] - t / 2, p[0] + t / 2, p[1] + g, q[1] - g, mid=SEG)


def front(c):
    d = R["front"][2]
    # the raked head: a dark fascia, the display's housing, three keys
    c.paint(*box("front", 0.045, 2 * CX - 0.045, RAKE_Z - FZ + 0.012, 1.375), mid=FASCIA)
    hw, z0, z1 = DISPLAY
    r = box("front", CX - hw, CX + hw, z0 - FZ, z1 - FZ)
    c.paint(*r, mid=FASCIA, shade=0.82)
    c.bevel(*r, 0.004, 1.0)
    a, b, p, q = box("front", CX - hw + 0.014, CX + hw - 0.014, z0 - FZ + 0.014, z1 - FZ - 0.014)
    c.paint(a, b, p, q, mid=SCREEN, shade=1.0, ao=0.95, height=0.0)
    for k in range(3):
        segments(c, a + (0.030 + 0.079 * k) * d, p + 0.045 * d, 0.046 * d, 0.122 * d, 0.013 * d)
    x, y = at("front", CX + 0.0325, z0 - FZ + 0.014 + 0.045)
    c.disc(x + 0.0 * d, y, 0.008 * d, mid=SEG)
    for k, u in enumerate((-0.085, 0.0, 0.085)):
        x, y = at("front", CX + u, 1.085 - FZ)
        w, h = 0.062 * d, 0.056 * d
        c.rounded_rect(x - w / 2 - 1.5, y - h / 2 - 1.5, w + 3, h + 3, 4.0, shade=0.6, ao=0.7)
        c.rounded_rect(x - w / 2, y - h / 2, w, h, 3.0, mid=KEY, shade=1.0, ao=1.0, height=0.005)
        s = 0.012 * d
        if k == 1:
            c.disc(x, y, 0.8 * s, mid=DARK, height=0.005)
        else:                                   # down and up
            f = -1 if k == 0 else 1
            c.shape(x - 1.3 * s, x + 1.3 * s, y - s, y + s,
                    lambda X, Y, x=x, y=y, f=f: np.abs(X - x) < 0.62 * (s - f * (Y - y)),
                    mid=DARK, height=0.005)
    # the sign
    hw, z0, z1 = SIGN
    a, b, p, q = box("front", CX - hw, CX + hw, z0 - FZ, z1 - FZ)
    c.rounded_rect(a - 1, p - 1, b - a + 2, q - p + 2, 5.0, shade=0.75, ao=0.85)
    c.rounded_rect(a, p, b - a, q - p, 4.0, mid=PLATE, shade=1.0, ao=1.0, height=0.002)
    cap = 0.067 * d
    lettering.centred_text(c, "ILMA", (a, p + 0.040 * d, b - a, cap), cap, 0.0175 * d, INK, 0.17,
                           shade=1.0)
    tyre(c, (a + b) / 2, p + 0.268 * d, 0.112 * d)
    # the service cover under it, with its lock
    seam(c, "front", 0.060, 2 * CX - 0.060, 0.050, 0.400)
    x, y = at("front", 2 * CX - 0.095, 0.350)
    c.disc(x, y, 0.011 * d, mid=ZINC, shade=0.9, height=0.002)
    c.disc(x, y, 0.004 * d, mid=DARK)


def side(c):
    """Both sides: the wrapped cover's joint, and the marks of what hangs
    there kept off it, since the two sides share the picture."""
    d = R["side"][2]
    c.paint(*box("side", 0.0, 2 * CY, RAKE_Z - FZ - 0.003, RAKE_Z - FZ + 0.003), shade=0.6,
            ao=0.7, height=-0.003)
    for v in (0.06, 0.86):
        x, y = at("side", 2 * CY - 0.035, v)
        c.disc(x, y, 0.007 * d, mid=ZINC, shade=0.85, height=0.002)


def back(c):
    d = R["back"][2]
    seam(c, "back", 0.055, 2 * CX - 0.055, 0.070, 1.330)
    for k in range(7):                          # louvres
        v = 1.10 + 0.026 * k
        a, b, p, q = box("back", 0.12, 2 * CX - 0.12, v, v + 0.012)
        c.paint(a, b, p, q, mid=DARK, shade=1.2, ao=0.5, height=-0.006)
    x, y = at("back", 0.090, 0.72)
    c.rounded_rect(x - 0.016 * d, y - 0.045 * d, 0.032 * d, 0.09 * d, 2.0, mid=DARK, shade=1.4,
                   height=0.004)


def can(c):
    """Green plastic: a rib low on the body and the rim's rolled edge."""
    for v in (0.025, 0.143):
        a, b, p, q = box("can", 0.0, R["can"][0], v, v + 0.010)
        c.bevel(a, b, p, q, 0.003, 0.7, axes="y")
        c.paint(a, b, p - 0.8, p, shade=0.80)


def paint(ss=atlas.SS):
    c = atlas.Canvas(SHEET.size, ss, SHEET.ppm)
    for k, name in enumerate(SHEET.strips):
        YT.strip(c, SHEET, name, 5 + k, tone=0.0, grain=0.02, knots=0.0, arris=0.0)
    for name, mid in (("front", BODY), ("side", BODY), ("back", BODY), ("top", BODY),
                      ("foot", CONC), ("can", CAN_ID)):
        x, y, w, h = SHEET.rects[name]
        c.paint(x - 2, x + w + 2, y - 2, y + h + 2, mid=mid, shade=1.0, ao=1.0, height=0.0)
    front(c)
    side(c)
    back(c)
    can(c)
    for name in ("front", "side", "back"):      # the base joint, on the foot
        c.paint(*box(name, 0.0, R[name][0], 0.0, 0.022), mid=DARK, shade=1.1, ao=0.6)
    # concrete: speckle and a cloudy tone, the column's contact shadow
    x, y, w, h = SHEET.rects["foot"]
    curb = SHEET.rows["curb"]
    for sl in (c.sl(x - 2, x + w + 2, y - 2, y + h + 2),
               c.sl(0, SHEET.size, curb[0], curb[0] + curb[1])):
        c.shade[sl] = 1.0 + 0.05 * atlas.noise(c, 31, 9.0)[sl] + 0.05 * atlas.noise(c, 32, 0.5)[sl]
    sy, sx, Y, X = c.field(x, x + w, y, y + h)
    out = np.hypot(np.clip(np.abs((X - x) / PPM - FX) - CX, 0, None),
                   np.clip(np.abs((Y - y) / PPM - FY) - CY, 0, None))
    c.ao[sy, sx] = 1.0 - 0.45 * np.exp(-out / 0.018)
    atlas.paint_patches(c, SHEET.patches, {
        "rubber": (RUBBER, 0.9, 0.9), "zinc": (ZINC, 1.0, 1.0), "dark": (DARK, 1.0, 0.7),
        "fascia": (FASCIA, 0.85, 1.0), "can": (CAN_ID, 0.45, 0.6), "conc": (CONC, 0.8, 0.7)})
    weather(c)
    c.pad()
    return c


def weather(c):
    """A forecourt: road dust at the foot, faint runs under the head's joint,
    chalked paint, a little rust at the base, hand marks round the keys."""
    w = weathering.Weather(c, clean=CLEAN, steel=(ZINC,))
    n = SHEET.size
    w.grime(0.035)
    w.fade((BODY,), amount=0.10, base=0.02)
    for name in ("front", "side", "back"):
        x, y, rw, h = SHEET.rects[name]
        d = R[name][2]
        w.splash(x, x + rw, y, y + 0.6 * d, (BODY, DARK), amount=0.36, fall=0.12, specks=0.22,
                 speck_fall=0.22, ppm=d)
        w.runs(x, x + rw, y, y + (RAKE_Z - FZ) * d, (BODY, PLATE), 0.14, 0.30 * d)
        w.add("R", x, x + rw, y, y + 0.2 * d, lambda Y, X, nz, y=y, d=d: 0.5 * nz("speck")
              * np.exp(-(Y - y) / (0.05 * d)), (BODY,))
    x, y = at("front", CX, 1.085 - FZ)
    w.spot(x, y, 0.07 * R["front"][2], (FASCIA, KEY), amount=0.12)
    w.add("D", 0, n, 0, n, lambda Y, X, nz: 0.06 + 0.14 * nz("blotch"), (CONC, CAN_ID, ZINC))
    w.add("D", 0, n, 0, n, lambda Y, X, nz: 0.03 + 0.07 * nz("blotch"), (RUBBER,))
    return w


# ================================================================ the hose
def hang(loop, a):
    """The point at angle *a* (degrees: 0 the lowest, rising at the back, 180
    over the hook, down in front) of hanging loop *loop*, wider below than a
    plain ellipse."""
    hw, low, off = loop
    t = math.radians(a)
    up = (1.0 - math.cos(t)) / 2.0
    s = -hw * math.sin(t) * (1.12 - 0.40 * up) / 0.97
    hx, hy, hz = HOOK
    sn, cs = math.sin(YAW), math.cos(YAW)
    return (hx - s * sn + off * cs, hy - s * cs - off * sn, low + (hz + HOSE_R - low) * up)


def mix(k):
    """The loop's numbers at *k* turns, passing from one loop to the next
    round the hook, and the offset along it, crossing its middle at
    the lowest point between the two turns."""
    i = min(int(k), len(LOOPS) - 1)
    j = min(i + 1, len(LOOPS) - 1)
    f = atlas.smoothstep(0.30, 0.70, k - i)
    off = -LAY * math.sin(math.pi * k)
    return tuple(p + (q - p) * float(f) for p, q in zip(LOOPS[i], LOOPS[j])) + (off,)


def hose_path(per_turn, gland=True):
    """The hose from its gland, twice over the hook, to the holster. Points
    gather where the loops bend most."""
    out = [GLAND, (0.231, -0.112, 0.592), (0.225, -0.144, 0.470)] if gland else []
    last = 2 * per_turn + int(round(0.30 * per_turn))
    for q in range(-1 if gland else 0, last + 1):
        u = 2 * math.pi * q / per_turn
        a = math.degrees(u - 0.22 * math.sin(2 * u))
        k = q / per_turn
        out.append(hang(mix(max(0.0, k)), a))
    x1, y0, y1, z0, z1 = HOLSTER
    ym = (y0 + y1) / 2
    if gland:
        out.append((0.263, -0.022, 0.895))
    return out + [(0.243, ym - 0.010, 1.0), (0.238, ym, z0 + 0.02)]


def column_gap(p):
    """The plan distance of a point from the column's skin, under the rake."""
    x, y, z = p
    if z > RAKE_Z:
        return 1.0
    dx, dy = abs(x) - (CX - CORNER), abs(y) - (CY - CORNER)
    return math.hypot(max(dx, 0.0), max(dy, 0.0)) - CORNER


def check_layout():
    out = SHEET.problems()
    path = hose_path(14)
    near = min(column_gap(p) for p in path[2:-1])
    if near < HOSE_R:
        out.append("the hose runs into the column (%.3f)" % near)
    if min(p[2] for p in path) < FZ + 0.10:
        out.append("the hose comes near the foot")
    if max(p[0] for p in path) + HOSE_R > FX or min(p[1] for p in path) - HOSE_R < -FY:
        out.append("the hose leaves the plan bounds (%.3f, %.3f)" % (
            max(p[0] for p in path) + HOSE_R, min(p[1] for p in path) - HOSE_R))
    if CAN[0] - CAN[1] < -FX or CAN[0] + CAN[1] > -CX:
        out.append("the can leaves the plan bounds or enters the column")
    return out


if __name__ == "__main__":
    YT.run(sys.modules[__name__], HERE)
