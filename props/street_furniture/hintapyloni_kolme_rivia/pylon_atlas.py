# SPDX-License-Identifier: GPL-3.0-or-later

"""hintapyloni_kolme_rivia: the price pylon's dimensions, atlas layout and
textures.

The numbers build.py builds from and the pixels the atlas paints them into
live here together, so a change to one is made beside the other. Importing
needs numpy alone (Blender's Python reads the layout); painting needs scipy
and Pillow, imported where used. Write the textures, from the repository
root, before the Blender build reads them:

    python3 props/street_furniture/hintapyloni_kolme_rivia/pylon_atlas.py export

Build frame: metres, Z up, the two broad faces toward -Y and +Y, the origin
on the ground at the foot's centre.

512 px. FACE is one whole broad face, foot to top, at 64 texels a metre; both
faces of every tier read it, each left to right as its own viewer sees it, so
no lettering is mirrored. SIDE is a narrow side at the same rows, RIM the
header's edge, unrolled.
"""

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

ASSET = "hintapyloni_kolme_rivia"
ATLAS = 512
PPM = 64.0

# ================================================================ geometry
FOOT_W, FOOT_D, FOOT_H = 1.80, 0.55, 0.15
W, D, TOP = 1.60, 0.35, 6.00
HW, HD = W / 2.0, D / 2.0
PROUD = 0.05                  # the header stands this far out of each face
HDP = HD + PROUD
Z_HEAD = 4.60                 # the header's foot; 1.4 m of header
RADIUS = 0.20                 # its top corners
ROW_H, ROWS = 0.75, 3
Z_ROWS = Z_HEAD - ROWS * ROW_H          # 2.35, the lower part's top
RECESS = 0.04
STILE, BAR = 0.07, 0.03       # frame beside a panel, and above and below it
PW, PH = W - 2 * STILE, ROW_H - 2 * BAR
PRICES = (("95", "1.79"), ("98", "1.89"), ("DI", "1.69"))    # invented


def panel_z(i):
    """(foot, top) of price row *i*'s panel, the first row uppermost."""
    top = Z_HEAD - i * ROW_H - BAR
    return top - PH, top


# ================================================================== layout
def m(v):
    return v * PPM


RIM_LEN = W - 2 * RADIUS + np.pi * RADIUS
RECTS = {
    "FACE": (6.0, 6.0, m(W), m(TOP - FOOT_H)),
    "SIDE": (116.0, 6.0, m(2 * HDP), m(TOP - FOOT_H)),
    "RIM": (152.0, 6.0, m(RIM_LEN), m(2 * HDP)),
    "FOOT_TOP": (152.0, 42.0, m(FOOT_W), m(FOOT_D)),
    "FOOT_SIDE": (152.0, 84.0, m(FOOT_W), m(FOOT_H)),
    "REVEAL": (152.0, 100.0, 12.0, 12.0),
    "UNDER": (170.0, 100.0, 12.0, 12.0),
    "BOTTOM": (188.0, 100.0, 12.0, 12.0),
}


def face_uv(x, z):
    """Atlas pixel of a point on a broad face, x to its viewer's right."""
    r = RECTS["FACE"]
    return r[0] + m(x + HW), r[1] + m(z - FOOT_H)


def side_uv(y, z):
    r = RECTS["SIDE"]
    return r[0] + m(y + HDP), r[1] + m(z - FOOT_H)


def check_layout():
    problems = atlas.region_problems(RECTS, ATLAS, edge=2, gap=4)
    if FOOT_W < W or FOOT_D < 2 * HDP:
        problems.append("the foot does not set the plan bounds")
    if RADIUS >= HW or RECESS >= HD:
        problems.append("the header's corners or the recesses meet")
    return problems


# ================================================================= palette
(ID_BODY, ID_JOINT, ID_FRAME, ID_RIM, ID_FIELD, ID_PICTO, ID_BEZEL, ID_SEG, ID_GHOST,
 ID_LABEL, ID_CONC, ID_SKIRT) = range(12)
LIT = (ID_FIELD, ID_LABEL, ID_SEG)

SURFACE = {
    ID_BODY: (0.48, 0.0), ID_JOINT: (0.80, 0.0), ID_FRAME: (0.42, 0.0), ID_RIM: (0.45, 0.0),
    ID_FIELD: (0.34, 0.0), ID_PICTO: (0.36, 0.0), ID_BEZEL: (0.30, 0.0), ID_SEG: (0.32, 0.0),
    ID_GHOST: (0.32, 0.0), ID_LABEL: (0.34, 0.0), ID_CONC: (0.90, 0.0), ID_SKIRT: (0.70, 0.0),
}
VARIANTS = {
    "graphite_white": {
        ID_BODY: (58, 60, 63), ID_FRAME: (124, 127, 129), ID_RIM: (72, 75, 79),
        ID_FIELD: (212, 212, 207), ID_PICTO: (58, 60, 63)},
    "brown_cream": {
        ID_BODY: (76, 56, 44), ID_FRAME: (152, 136, 112), ID_RIM: (90, 66, 52),
        ID_FIELD: (218, 205, 174), ID_PICTO: (80, 58, 45)},
}
DEFAULT_VARIANT = "graphite_white"
FIXED = {
    ID_JOINT: (32, 32, 33), ID_BEZEL: (23, 24, 26), ID_SEG: (232, 70, 50),
    ID_GHOST: (34, 27, 28), ID_LABEL: (226, 223, 213), ID_CONC: (142, 139, 131),
    ID_SKIRT: (44, 44, 45),
}
# What shines at night, each in its own colour and never neutral grey: the
# header's acrylic and the labels warm, the figures red.
EMIT = {ID_FIELD: (236, 208, 164), ID_LABEL: (255, 230, 190), ID_SEG: (255, 48, 28)}


# ================================================================ painting
SEGMENTS = {"1": "bc", "6": "acdefg", "7": "abc", "8": "abcdefg", "9": "abcdfg"}
DIG_W, DIG_H, SEG_T = 0.22, 0.50, 0.056       # one seven-segment figure
DIG_X = (0.54, 0.90, 1.18)                    # their left edges on the panel
LABEL_X, LABEL_CAP, LABEL_WT = 0.065, 0.27, 0.050


def digit(c, x, y, p, ch, ghosts):
    """A seven-segment figure, lower left at pixel (x, y), *p* pixels a
    metre: pointed bars with a hair of dark between them."""
    w, h, t = DIG_W * p, DIG_H * p, SEG_T * p
    a, b = x + t / 2, x + w - t / 2                 # the uprights' axes
    rows = (y + t / 2, y + h / 2, y + h - t / 2)
    gap = 0.004 * p
    bars = {"d": (a, b, rows[0]), "g": (a, b, rows[1]), "a": (a, b, rows[2])}
    posts = {"e": (a, rows[0], rows[1]), "c": (b, rows[0], rows[1]),
             "f": (a, rows[1], rows[2]), "b": (b, rows[1], rows[2])}
    on = SEGMENTS[ch]
    for want in (False, True):                      # the dead bars first
        mid = ID_SEG if want else ID_GHOST
        for k, (u0, u1, v) in bars.items():
            if (k in on) == want and (want or ghosts):
                c.shape(u0, u1, v - t, v + t, lambda X, Y: (np.abs(Y - v) <= t / 2)
                        & (np.minimum(X - u0, u1 - X) >= gap + np.abs(Y - v)), mid)
        for k, (u, v0, v1) in posts.items():
            if (k in on) == want and (want or ghosts):
                c.shape(u - t, u + t, v0, v1, lambda X, Y: (np.abs(X - u) <= t / 2)
                        & (np.minimum(Y - v0, v1 - Y) >= gap + np.abs(X - u)), mid)


def row(c, i, x, y):
    """Price row *i*: a dark panel, the grade's label left and its price
    right, the panel's lower left at pixel (x, y)."""
    p, w, h = PPM, m(PW), m(PH)
    c.paint(x, x + w, y, y + h, ID_BEZEL, 1.0, 0.92, height=0.0)
    c.paint(x, x + w, y + h - 0.05 * p, y + h, ao=0.75)        # under the frame
    label, price = PRICES[i]
    lettering.text(c, label, x + LABEL_X * p, y + (h - LABEL_CAP * p) / 2, LABEL_CAP * p,
                   LABEL_WT * p, ID_LABEL, 0.18, shade=1.0)
    y0 = y + (h - DIG_H * p) / 2
    for k, ch in enumerate(price.replace(".", "")):
        digit(c, x + DIG_X[k] * p, y0, p, ch, ghosts=k > 0)
    dot = (DIG_X[0] + DIG_W + DIG_X[1]) / 2
    r = SEG_T * p / 2
    c.paint(x + dot * p - r, x + dot * p + r, y0, y0 + 2 * r, ID_SEG)


def pump(c, cx, cy, p):
    """The header's mark: a plain fuel pump with its hose, as road signs
    draw one, 0.95 m tall."""
    def q(x, z):
        return cx + (x - 0.035) * p, cy + z * p

    def box(x0, z0, x1, z1, r, mid):
        (a, b), (u, v) = q(x0, z0), q(x1, z1)
        c.rounded_rect(a, b, u - a, v - b, r * p, mid, 1.0)
    box(-0.36, -0.475, 0.20, -0.385, 0.02, ID_PICTO)
    box(-0.30, -0.44, 0.14, 0.475, 0.06, ID_PICTO)
    box(-0.205, 0.10, 0.045, 0.37, 0.02, ID_FIELD)
    hose = ([(0.12, -0.04), (0.20, -0.04)] + lettering.arc(0.20, -0.10, 0.06, 0.06, 90, 0, 6)
            + [(0.26, -0.22)] + lettering.arc(0.33, -0.22, 0.07, 0.07, 180, 360, 10)
            + [(0.40, 0.18), (0.24, 0.36)])
    for a, b in zip(hose, hose[1:]):
        c.stroke(q(*a), q(*b), 0.055 * p, ID_PICTO, 1.0)
    c.stroke(q(0.40, 0.00), q(0.40, 0.13), 0.10 * p, ID_PICTO, 1.0)


def paint_face(c):
    x, y, w, h = RECTS["FACE"]
    c.paint(x - 2, x + w + 2, y - 2, y + h + 2, ID_BODY, 1.0, 1.0, height=0.0)
    z = {k: face_uv(0, v)[1] for k, v in (("rows", Z_ROWS), ("head", Z_HEAD), ("top", TOP))}
    # the lower part: two sheets and a rubber skirt on the concrete
    joint(c, x - 2, x + w + 2, face_uv(0, 1.25)[1])
    c.paint(x - 2, x + w + 2, y - 2, y + m(0.06), ID_SKIRT, 1.0, 0.8, height=-0.004)
    # the frame round the price rows, and the rows
    c.paint(x - 2, x + w + 2, z["rows"], z["head"], ID_FRAME, 1.0, 1.0, height=0.0)
    joint(c, x - 2, x + w + 2, z["rows"])
    for i in range(ROWS):
        row(c, i, x + m(STILE), face_uv(0, panel_z(i)[0])[1])
    # the header: a metal edge round one lit sheet of acrylic
    c.paint(x - 2, x + w + 2, z["head"], y + h + 2, ID_RIM, 1.0, 1.0, height=0.004)
    e = m(0.045)
    r = m(RADIUS) - e
    sy, sx, Y, X = c.field(x + e, x + w - e, z["head"] + e, z["top"] - e)
    cx = np.clip(np.abs(X - (x + w / 2)) - (w / 2 - e - r), 0, None)
    cz = np.clip(Y - (z["top"] - e - r), 0, None)
    inside = np.hypot(cx, cz) <= r
    c.mid[sy, sx][inside] = ID_FIELD
    c.height[sy, sx][inside] = 0.0
    pump(c, x + w / 2, (z["head"] + z["top"]) / 2, PPM)
    c.paint(x - 2, x + w + 2, z["head"] - m(0.05), z["head"], ao=0.75)


def joint(c, x0, x1, y):
    """An open joint between two sheets."""
    c.paint(x0, x1, y - 0.6, y + 0.6, ID_JOINT, 1.0, 0.7, height=-0.006)


def paint_rest(c):
    def fill(name, mid, shade=1.0, ao=1.0, b=2):
        x, y, w, h = RECTS[name]
        c.paint(x - b, x + w + b, y - b, y + h + b, mid, shade, ao, height=0.0)
        return x, y, w, h
    x, y, w, h = fill("SIDE", ID_BODY)
    for z in (1.25, Z_ROWS):
        joint(c, x - 2, x + w + 2, side_uv(0, z)[1])
    c.paint(x - 2, x + w + 2, y - 2, y + m(0.06), ID_SKIRT, 1.0, 0.8, height=-0.004)
    c.paint(x - 2, x + w + 2, side_uv(0, Z_HEAD)[1], y + h + 2, ID_RIM)
    fill("RIM", ID_RIM)
    fill("FOOT_TOP", ID_CONC)
    fill("FOOT_SIDE", ID_CONC)
    for name in ("FOOT_TOP", "FOOT_SIDE"):
        x, y, w, h = RECTS[name]
        c.bevel(x - 2, x + w + 2, y - 2, y + h + 2, 0.0, 3.0, base=-0.012)
    # contact shade on the foot round the slab
    x, y, w, h = RECTS["FOOT_TOP"]
    sy, sx, Y, X = c.field(x, x + w, y, y + h)
    d = np.maximum(np.abs(X - x - w / 2) - m(HW), np.abs(Y - y - h / 2) - m(HD))
    c.ao[sy, sx] = 0.70 + 0.30 * atlas.smoothstep(0.0, m(0.08), d)
    fill("REVEAL", ID_FRAME, 0.85, 0.75)
    fill("UNDER", ID_RIM, 0.80, 0.60)
    fill("BOTTOM", ID_CONC, 0.70, 0.50)
    conc = c.mid == ID_CONC
    c.shade[conc] *= 1.0 + 0.05 * atlas.noise(c, 31, 1.0)[conc]


def weather(c):
    """Where the weather goes; scripts/weathering.py says what it is. The
    lit sheet, the labels and the displays stay clean."""
    w = weathering.Weather(c, clean=(ID_FIELD, ID_PICTO, ID_BEZEL, ID_SEG, ID_GHOST, ID_LABEL),
                           steel=(ID_BODY, ID_FRAME, ID_RIM, ID_SKIRT))
    sheet = (ID_BODY, ID_FRAME, ID_RIM, ID_SKIRT)
    w.grime(0.05)
    w.fade((ID_BODY, ID_RIM), amount=0.10, base=0.02)
    for name in ("FACE", "SIDE"):
        x, y, rw, _ = RECTS[name]
        w.splash(x - 2, x + rw + 2, y - 2, y + m(1.6), sheet, amount=0.34, fall=0.30,
                 specks=0.22, speck_fall=0.40)
        for z in (Z_HEAD, Z_ROWS, 1.25):
            yz = face_uv(0, z)[1]
            w.runs(x - 2, x + rw + 2, yz - m(0.8), yz, sheet, 0.16, m(0.35))
    for name in ("FOOT_TOP", "FOOT_SIDE"):
        x, y, rw, rh = RECTS[name]
        w.add("D", x - 2, x + rw + 2, y - 2, y + rh + 2,
              lambda Y, X, nz: 0.10 + 0.16 * nz("bloom").clip(0, 1) + 0.15 * nz("speck"))
        w.add("G", x - 2, x + rw + 2, y - 2, y + rh + 2, lambda Y, X, nz: 0.10 * nz("blotch"))
    x, y, rw, rh = RECTS["RIM"]
    w.add("D", x - 2, x + rw + 2, y - 2, y + rh + 2, lambda Y, X, nz: 0.12 * nz("blotch"))


def paint(ss=atlas.SS):
    problems = check_layout()
    if problems:
        raise ValueError("atlas layout: " + "; ".join(problems))
    c = atlas.Canvas(ATLAS, ss, PPM)
    paint_face(c)
    paint_rest(c)
    weather(c)
    c.pad()
    return c


def lut(variant):
    t = np.zeros((256, 3), np.float32)
    for table in (FIXED, VARIANTS[variant]):
        for i, col in table.items():
            t[i] = col
    return t


def lit(c):
    """The emission map: EMIT's colours, the header's sheet falling to about
    two thirds toward its edges, as tubes behind acrylic light it."""
    rgb = atlas.srgb_to_linear(atlas.emission_colours(c, EMIT))
    x, _, w, _ = RECTS["FACE"]
    y0, y1 = face_uv(0, Z_HEAD)[1], face_uv(0, TOP)[1]
    Y, X = np.meshgrid(np.arange(ATLAS) + 0.5, np.arange(ATLAS) + 0.5, indexing="ij")
    dx, dy = np.minimum(X - x, x + w - X), np.minimum(Y - y0, y1 - Y)
    glow = 0.62 + 0.38 * atlas.smoothstep(0.0, 34.0, dx) * atlas.smoothstep(0.0, 34.0, dy)
    rgb = rgb * np.where((dx > 0) & (dy > 0), glow, 1.0)[..., None]
    return atlas.linear_to_srgb(rgb)


def export(out_dir, ss=atlas.SS):
    """Albedo per variant; one ORM, normal map and emission map for both."""
    c = paint(ss)
    cav = atlas.cavity(c, radius_px=1.0, depth_m=0.006)
    c.weather.dust(cav, (ID_BODY, ID_FRAME, ID_RIM, ID_CONC), amount=0.12)
    rough = 0.03 * atlas.noise(c, 13, 8.0)
    flat = LIT + (ID_PICTO, ID_BEZEL, ID_GHOST)
    maps = {"orm": atlas.orm(c, SURFACE, rough, 0.4 * cav),
            "normal": atlas.normal_map(c, flat_ids=flat),
            "emission": lit(c)}
    for v in VARIANTS:
        maps["albedo_" + v] = atlas.albedo(c, lut(v), grime=0.15 * cav)
    os.makedirs(out_dir, exist_ok=True)
    return [atlas.save(arr, os.path.join(out_dir, "%s_%s.png" % (ASSET, key)))
            for key, arr in maps.items()]


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "export":
        for p in export(os.path.join(HERE, "export")):
            print(p)
    else:
        print(__doc__)
