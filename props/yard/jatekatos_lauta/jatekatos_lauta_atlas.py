# SPDX-License-Identifier: GPL-3.0-or-later

"""jatekatos_lauta: the boarded waste shelter's dimensions, atlas and
textures.

The numbers build.py builds from and the pixels they are painted into live
here together; the boards, roof and colours it shares with the bicycle
shelter are scripts/pihakatos.py's. Write the textures, from the repository
root, before the Blender build reads them:

    python3 props/yard/jatekatos_lauta/jatekatos_lauta_atlas.py export

Build frame: metres, Z up, the doorway toward -Y, the origin on the ground at
the middle of the walls, which is also the plan bounds' centre.
"""

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SCRIPTS = os.path.normpath(os.path.join(HERE, "..", "..", "..", "scripts"))
if SCRIPTS not in sys.path:
    sys.path.insert(0, SCRIPTS)
import atlas  # noqa: E402
import pihakatos as PK  # noqa: E402
import yard_timber as YT  # noqa: E402

ASSET = "jatekatos_lauta"

# ================================================================ geometry
RX, RY = 2.50, 1.25            # the roof's half sizes
Z_FRONT, Z_BACK = 2.30, 2.05   # the roof sheet at its two edges
RT = 0.12                      # the roof's thickness, plumb
HX, HY = PK.span(38) / 2.0, PK.span(18) / 2.0    # the walls' outer half sizes
FLANK = PK.span(10)            # the front wall on either side of the doorway
DOOR = HX - FLANK              # the doorway's half width
WALL_T, WALL_H = 0.06, 1.65    # above the walls the strip is open
FOOT = 0.06                    # the boards end this far over the ground
RAILS = (0.36, 1.36)
POST = 0.09
BEAM = (0.05, 0.12)            # the wall plates that carry the roof
BEAM_Y = HY - WALL_T - POST - BEAM[0] / 2.0 + 0.012

# the containers, each from its own middle on the ground: the 660 l pair's
# own proportions, and a two-wheeled 240 l bin
BIG = {"tag": "big", "foot": (0.50, 0.265), "neck": (0.585, 0.345), "rim": (0.6125, 0.3725),
       "z": (0.20, 0.925, 0.985), "lean": 0.28,
       "lid": ((-0.3875, 1.005), (-0.3875, 1.030), (-0.31, 1.100), (-0.08, 1.158), (0.16, 1.165),
               (0.335, 1.075)),
       "far": ((-0.3875, 1.020), (-0.02, 1.165), (0.335, 1.075)),
       "wheel": (0.08, 0.045), "at": [(sx * 0.40, sy * 0.19) for sx in (-1, 1) for sy in (-1, 1)]}
SMALL = {"tag": "small", "foot": (0.215, 0.235), "neck": (0.262, 0.320), "rim": (0.285, 0.345),
         "z": (0.045, 0.920, 0.975), "lean": 0.35,
         "lid": ((-0.365, 0.990), (-0.365, 1.010), (-0.20, 1.055), (0.20, 1.070), (0.345, 1.040)),
         "far": ((-0.365, 1.000), (0.20, 1.070), (0.345, 1.040)),
         "wheel": (0.10, 0.050), "at": [(sx * 0.235, 0.235) for sx in (-1, 1)]}
# kind, lid, x and y of its middle; one row, no container behind another
ROW = ((BIG, "a", -1.48, 0.53), (SMALL, "c", -0.40, 0.545), (BIG, "b", 0.68, 0.53),
       (SMALL, "d", 1.76, 0.545))


def top(y):
    return Z_FRONT + (Z_BACK - Z_FRONT) * (y + RY) / (2 * RY)


def under(y):
    return top(y) - RT


SLOPE = ((2 * RY) ** 2 + (Z_FRONT - Z_BACK) ** 2) ** 0.5

# ================================================================== atlas
BODY, RUBBER, HUB, METAL, PAPER, INK = range(10, 16)
LID = {"a": 16, "b": 17, "c": 18, "d": 19}
CLEAN = PK.CLEAN + (RUBBER,)
SURFACE = {**PK.SURFACE, BODY: (0.58, 0.0), RUBBER: (0.85, 0.0), HUB: (0.60, 0.0),
           METAL: (0.50, 0.0), PAPER: (0.60, 0.0), INK: (0.60, 0.0),
           **{i: (0.55, 0.0) for i in LID.values()}}
VARIANTS, DEFAULT_VARIANT = PK.VARIANTS, PK.DEFAULT_VARIANT
FIXED = {**PK.FIXED, BODY: (88, 91, 93), RUBBER: (44, 44, 45), HUB: (112, 113, 112),
         METAL: (138, 140, 139), PAPER: (204, 203, 195), INK: (126, 126, 123),
         LID["a"]: (84, 112, 86), LID["b"]: (74, 96, 122), LID["c"]: (108, 87, 69),
         LID["d"]: (86, 88, 90)}


def _tall(b):
    return b["z"][2]


RECTS = {"roof": (2 * RX, SLOPE), "soffit": (RX, SLOPE)}
for _b in (BIG, SMALL):
    RECTS[_b["tag"] + "_front"] = (2 * _b["rim"][0], _tall(_b))
    RECTS[_b["tag"] + "_side"] = (2 * _b["rim"][1], _tall(_b))
for _b, _k, _, _ in ROW:
    RECTS["lid_" + _k] = (2 * _b["rim"][0], _b["lid"][-1][0] - _b["lid"][0][0])
SHEET = YT.Sheet(
    strips={"boards": (WALL_H, 0.0, PK.BOARD), "inner": (WALL_H, 0.0, PK.BOARD),
            "fascia": (RT, 0.0, PK.TRIM), "trim": (POST, 0.0, PK.TRIM)},
    rects=RECTS,
    patches=("end", "cap", "under", "steel", "tread", "dark") + tuple("lip_" + k for k in LID))
m = SHEET.m


# ================================================================ painting
def tub(c, b, name, panels, seed):
    """A moulded wall from the ground up: dark under the tub, a small
    one's wheels for the tiers without them, panels between ribs, a collar."""
    x, y, w, h = SHEET.rects[name]
    foot, neck, _ = (y + m(z) for z in b["z"])
    mid = x + w / 2.0
    c.paint(x, x + w, y, y + h, mid=BODY, shade=1.0, ao=1.0, height=0.0)
    sl = c.sl(x, x + w, y, y + h)
    c.shade[sl] *= 1.0 + 0.02 * atlas.noise(c, seed, 10.0)[sl]
    c.paint(x, x + w, y, foot, mid=PK.GAP, shade=1.0, ao=0.6)
    r = b["wheel"][0]
    axis = 0 if name.endswith("front") else 1
    for u in sorted({p[axis] for p in b["at"]}) if b is SMALL else ():
        if axis:
            c.disc(mid + m(u), y + m(r), m(r), mid=RUBBER, shade=1.0)
            c.disc(mid + m(u), y + m(r), m(r * 0.6), mid=HUB, shade=0.95)
        else:
            c.paint(mid + m(u) - 1.5, mid + m(u) + 1.5, y, y + m(2 * r), mid=RUBBER, shade=1.0)
    for a, d in panels:
        p = (mid + m(a), mid + m(d), foot + m(0.09), neck - m(0.09))
        c.bevel(*p, h=-0.010, w=1.4)
        c.mul(*p, f=0.95)
        c.mul(p[0], p[1], p[3] - 1.2, p[3], 0.90, ao=0.85)
    c.mul(x, x + w, neck - m(0.05), neck, 0.84, ao=0.65)
    c.paint(x, x + w, neck, y + h, shade=1.05)
    c.bevel(x, x + w, neck, y + h, 0.012, 1.0, axes="y")


def plate(c, b, w, h, z):
    """A sorting plate: a colour field and lines too fine to be words."""
    x, y, rw, _ = SHEET.rects[b["tag"] + "_front"]
    x0, y0 = x + rw / 2.0 - m(w / 2), y + m(z)
    x1, y1 = x0 + m(w), y0 + m(h)
    c.paint(x0, x1, y0, y1, mid=PAPER, shade=1.0, ao=1.0, height=0.0)
    c.paint(x0 + 1, x1 - 1, y1 - m(0.10), y1 - 1, mid=INK, shade=0.9)
    row, k = y1 - m(0.14), 0
    while row > y0 + 1.5:
        c.paint(x0 + 2, x0 + 2 + (x1 - x0 - 4) * (0.6 + 0.4 * atlas.hash_unit(k, 7)), row - 0.8,
                row, mid=INK)
        row, k = row - 2.1, k + 1


def lid(c, b, key):
    x, y, w, h = SHEET.rects["lid_" + key]
    mid, i = x + w / 2.0, LID[key]
    c.paint(x, x + w, y, y + h, mid=i, shade=1.0, ao=1.0, height=0.0)
    sl = c.sl(x, x + w, y, y + h)
    c.shade[sl] *= 1.0 + 0.02 * atlas.noise(c, 31 + i, 10.0)[sl]
    big = b is BIG
    for u in ((-0.36, 0.0, 0.36) if big else (0.0,)):
        a, d = mid + m(u - 0.12), mid + m(u + 0.12)
        c.bevel(a, d, y + m(0.13), y + h - m(0.10), 0.012, 1.6)
        c.mul(a - m(0.02), a, y + m(0.13), y + h - m(0.10), 0.93, ao=0.9)
        c.mul(d, d + m(0.02), y + m(0.13), y + h - m(0.10), 0.93, ao=0.9)
    for u in ((-0.33, 0.33) if big else (0.0,)):
        c.paint(mid + m(u - 0.09), mid + m(u + 0.09), y + m(0.025), y + m(0.06), mid=PK.GAP,
                shade=1.6, ao=0.6, height=-0.012)
    for u in ((-0.45, 0.45) if big else (-0.17, 0.17)):
        c.paint(mid + m(u - 0.05), mid + m(u + 0.05), y + h - m(0.05), y + h, mid=BODY,
                shade=0.95, ao=0.85, height=0.010)


def paint(ss=atlas.SS):
    c = atlas.Canvas(SHEET.size, ss, SHEET.ppm)
    PK.wall_band(c, SHEET, "boards", RAILS, foot=FOOT, seed=51)
    PK.wall_band(c, SHEET, "inner", RAILS, inner=True, foot=FOOT, seed=51)
    PK.trim(c, SHEET, "trim")
    PK.fascia(c, SHEET, "fascia")
    PK.roof(c, SHEET.rects["roof"], 10)
    PK.soffit(c, SHEET, SHEET.rects["soffit"], 0.60, plates=[
        (RY - y - 0.05, RY - y + 0.05) for y in (-BEAM_Y, BEAM_Y)])
    tub(c, BIG, "big_front", [(-0.46, -0.21), (0.21, 0.46)], 11)
    tub(c, BIG, "big_side", [(-0.24, -0.03), (0.03, 0.24)], 13)
    tub(c, SMALL, "small_front", [], 14)
    tub(c, SMALL, "small_side", [(-0.20, 0.20)], 15)
    plate(c, BIG, 0.26, 0.32, 0.47)
    plate(c, SMALL, 0.20, 0.24, 0.52)
    for b, key, _, _ in ROW:
        lid(c, b, key)
    atlas.paint_patches(c, SHEET.patches, {
        "end": (PK.TRIM, 0.85, 0.95), "cap": (PK.TRIM, 0.95, 1.0), "under": (BODY, 0.45, 0.5),
        "steel": (METAL, 0.95, 0.9), "tread": (RUBBER, 1.0, 0.8), "dark": (PK.GAP, 1.2, 0.5),
        **{"lip_" + k: (i, 0.97, 1.0) for k, i in LID.items()}})
    weather(c)
    c.pad()
    return c


def weather(c):
    """The shelter's own weather, and the containers': splashed feet, dust on
    the lids, hands on the grips."""
    w = PK.weather(c, SHEET, "boards", "inner", SHEET.rects["roof"], SLOPE, foot=FOOT,
                   steel=(METAL, HUB))
    lids = tuple(LID.values())
    w.fade((BODY,) + lids, amount=0.10, base=0.03)
    for b in (BIG, SMALL):
        for part in ("_front", "_side"):
            x, y, rw, h = SHEET.rects[b["tag"] + part]
            w.splash(x, x + rw, y + m(b["z"][0]), y + h, (BODY, PAPER), amount=0.24, fall=0.13)
    for b, key, _, _ in ROW:
        x, y, rw, h = SHEET.rects["lid_" + key]
        w.add("D", x, x + rw, y, y + h, lambda Y, X, nz: 0.04 + 0.10 * nz("blotch")
              + 0.08 * nz("speck"), lids)
        w.spot(x + rw / 2.0, y + m(0.09), m(0.12), lids, amount=0.12)
    return w


def check_layout():
    out = SHEET.problems()
    if under(HY) - WALL_H < 0.25:
        out.append("the open strip under the roof is under 0.25 m")
    if 2 * DOOR < 2.20:
        out.append("the doorway is narrower than 2.20 m")
    inside = HX - WALL_T
    edges = []
    for b, _, x, y in ROW:
        edges.append((x - b["rim"][0], x + b["rim"][0]))
        if y + b["rim"][1] > HY - WALL_T - POST:
            out.append("a container stands in the back posts")
    if edges[0][0] < -inside + 0.1 or edges[-1][1] > inside - 0.1:
        out.append("the row of containers is too long")
    if any(b[0] - a[1] < 0.10 for a, b in zip(edges, edges[1:])):
        out.append("two containers stand under 0.10 m apart")
    return out


if __name__ == "__main__":
    YT.run(sys.modules[__name__], HERE)
