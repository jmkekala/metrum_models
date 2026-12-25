# SPDX-License-Identifier: GPL-3.0-or-later

"""What the forest machines share: a harvester and a forwarder (CLAUDE.md,
Off-road machines), each on eight wheels in two bogies, bent at a joint
between them (the harvester's midway, the forwarder's just behind its cab),
with a crane of four parts.

A machine's own script keeps its massing (where the axles, the cab, the hood
or the load space and the crane stand, its head or grapple, its pictures) and
takes from here:

    Sheet     the atlas layout from pictures in metres, shelf-packed, with
              the shared pictures (a wheel's face and tread, a bogie's side,
              the cab's four walls and three panes) and the flat patches
    Painter   timber_unit.Painter in a picture's own metres, and the shared
              painters: paint_wheel(), paint_bogie(), paint_cab(),
              paint_boom(), paint_patches(); dirt(); export()
    Kit       inside Blender, the closed solids with their UVs: wheel(),
              bogie(), hinge_block() and hinge_plates() (the bend), cab(),
              pod(), work_lamp() and beacon() (the lamps), boom() and ram()
              (the crane), and the plain helpers (prism_x(), box(), tube()..)

The side view is written in (s, h): s metres forward of the origin (the build
frame's y is -s), h metres up. A machine is exported straight, every joint at
0, its crane folded.

numpy only at import; the solids run inside Blender (timber_unit's Solid on
vehicle_build), the painting in a system Python with scipy and Pillow.
"""

import math
import os
import sys

import numpy as np

SCRIPTS = os.path.dirname(os.path.abspath(__file__))
if SCRIPTS not in sys.path:
    sys.path.insert(0, SCRIPTS)
import atlas  # noqa: E402
import timber_unit as TU  # noqa: E402  (its Painter and its closed solids)
import vehicle_ids as vi  # noqa: E402

ATLAS = 1024
PAD = 2.0
G = 0.002                              # the gap that keeps solids apart

# ================================================================ the shape
# Eight equal wheels on two bogies; the tyres' outer faces set the width.
R_WHEEL, W_WHEEL, X_WHEEL = 0.68, 0.68, 1.11
RIM = 0.50                             # the rim's radius over the tyre's
DISH = 0.12
BOGIE = 1.44                           # between the two axles of a bogie
GAP = 0.60                             # from the bend's axis to the nearest tyre
FRAME_HW = 0.42                        # a frame beam's half width
FRAME_Z = (0.65, 1.32)                 # its underside (the ground clearance) and its deck
HOUSING_X = (0.52, 0.75)               # a bogie housing's faces, 20 mm inside the tyre
HOUSING_Z = (0.66, 1.06)
BEND = 40.0                            # the joint's limit either way, degrees
HINGE_Z = (0.80, 1.16)                 # the front half's block round the axis
HINGE_R = 0.18
PLATE_R = 0.26                         # the rear half's plates over and under it
PLATES = ((1.18, 1.30), (0.66, 0.78))


def axles(front, joint=None, rear=None):
    """The four axles' s, front first, for a machine whose front tyre's
    centre is at *front*: two bogies GAP + R_WHEEL either side of the bend,
    which is then midway between the first and the last axle. Returns
    (axles, the bend's s).

    A forwarder's bend stands just behind its cab and its rear bogie under
    the logs: it names the bend's s as *joint* and its third axle's as
    *rear*, and the bend is then no longer midway."""
    if joint is None and rear is None:
        joint = front - BOGIE - GAP - R_WHEEL
        return (front, front - BOGIE, joint - GAP - R_WHEEL, joint - GAP - R_WHEEL - BOGIE), joint
    if joint is None or rear is None or not front - BOGIE - R_WHEEL > joint > rear + R_WHEEL:
        raise ValueError("a bend between the bogies is wanted: joint and rear together")
    return (front, front - BOGIE, rear, rear - BOGIE), joint


def polar(c, r, deg):
    a = math.radians(deg)
    return (c[0] + r * math.cos(a), c[1] + r * math.sin(a))


# ================================================================ the sheet
# name: (u from, to, v from, to in metres, base texels per metre)
SHARED_PICTURES = {
    "wheel": (-R_WHEEL, R_WHEEL, -R_WHEEL, R_WHEEL, 96),
    "bogie_side": (-1.10, 1.10, 0.60, 1.12, 64),
}
TREAD_PX = (300, 52)                   # U once round the tyre, V across it
PANES = {"glass_ws": (104, 110), "glass_side": (96, 100), "glass_rear": (96, 100)}
PATCHES = ("paint", "dark", "steel", "rubber", "chrome", "roof", "housing", "hole", "boom",
           "lens_red", "lens_amber", "lens_white", "far_glass", "far_paint")
PATCH_PX = 28


def cab_pictures(cab, ppm=80):
    """The four walls of *cab* (its "rings": (h, half width, front s, rear
    s), from the foot up) as pictures."""
    rings = cab["rings"]
    h0, h1 = rings[0][0] - 0.04, rings[-1][0] + 0.04
    f = max(r[2] for r in rings) + 0.05
    b = min(r[3] for r in rings) - 0.05
    w = max(r[1] for r in rings) + 0.04
    return {"cab_side_l": (b, f, h0, h1, ppm), "cab_side_r": (b, f, h0, h1, ppm),
            "cab_front": (-w, w, h0, h1, ppm), "cab_rear": (-w, w, h0, h1, ppm)}


class Sheet:
    """A machine's atlas layout: *pictures* (name: u from, to, v from, to,
    base texels per metre) beside the shared ones, each at *scale* times its
    base but those named in *flat* (the far tiers'); the panes, the tread
    and the flat patches."""

    def __init__(self, pictures, scale=1.3, flat=("far_side",), patches=()):
        self.pictures = dict(SHARED_PICTURES)
        self.pictures.update(pictures)
        self.scale, self.flat = scale, tuple(flat)
        self.patches = PATCHES + tuple(patches)
        sizes = {}
        for name, (u0, u1, v0, v1, _ppm) in self.pictures.items():
            p = self.ppm(name)
            sizes[name] = (int(math.ceil((u1 - u0) * p + 2 * PAD)),
                           int(math.ceil((v1 - v0) * p + 2 * PAD)))
        sizes["tread"] = TREAD_PX
        sizes.update(PANES)
        for name in self.patches:
            sizes[name] = (PATCH_PX, PATCH_PX)
        self.reg = shelves(sizes)

    def ppm(self, reg):
        return self.pictures[reg][4] * (1.0 if reg in self.flat else self.scale)

    def at(self, reg, u, v):
        """Atlas pixels of the point (u, v) metres of picture *reg*."""
        x, y, _w, _h = self.reg[reg]
        u0, _u1, v0, _v1, _p = self.pictures[reg]
        p = self.ppm(reg)
        return (x + PAD + (u - u0) * p, y + PAD + (v - v0) * p)

    def check(self):
        return atlas.region_problems(self.reg, ATLAS, edge=2, gap=4)


def shelves(sizes, gap=6, edge=3):
    """Shelf-pack name -> (w, h) onto the sheet, tallest first."""
    reg, x, y, row = {}, edge, edge, 0
    for name in sorted(sizes, key=lambda n: (-sizes[n][1], n)):
        w, h = sizes[name]
        if x + w + edge > ATLAS:
            x, y, row = edge, y + row + gap, 0
        reg[name] = (x, y, w, h)
        x, row = x + w + gap, max(row, h)
    return reg


# ================================================================ materials
(M_PAINT, M_FRAME, M_STEEL, M_BRIGHT, M_RUBBER, M_TYRE, M_RIM, M_HUB, M_CHROME, M_ROOF,
 M_HOUSING, M_HOLE, M_SEAL, M_GRILLE, M_PIN, M_FARGLASS, M_TRIM, M_BOOM, M_HOSE,
 M_TANK) = range(1, 21)
M_GLASS, M_RED, M_AMBER, M_WHITE = 100, 110, 111, 112
GREY = TU.GREY                         # the painted panels' base, 0.76 linear
EARTH = (96, 80, 60)                   # forest soil: dust and splash
BASE = {
    M_PAINT: (GREY, GREY, GREY), M_FRAME: (58, 60, 62), M_STEEL: (92, 90, 86),
    M_BRIGHT: (150, 150, 146), M_RUBBER: (30, 30, 31), M_TYRE: (38, 38, 39),
    M_RIM: (122, 124, 124), M_HUB: (66, 67, 68), M_CHROME: (176, 180, 184),
    M_ROOF: (70, 72, 75), M_HOUSING: (48, 49, 51), M_HOLE: (24, 24, 25),
    M_SEAL: (22, 22, 23), M_GRILLE: (34, 35, 37), M_PIN: (84, 86, 88),
    M_FARGLASS: (50, 54, 58), M_TRIM: (44, 45, 47), M_BOOM: (52, 54, 56),
    M_HOSE: (26, 26, 27), M_TANK: (66, 68, 70), M_GLASS: (54, 58, 62),
    M_RED: vi.LENS_UNLIT["red"], M_AMBER: vi.LENS_UNLIT["amber"],
    M_WHITE: vi.LENS_UNLIT["white"],
}
SURFACE = {  # roughness, metallic
    M_PAINT: (0.42, 0.0), M_FRAME: (0.60, 0.0), M_STEEL: (0.50, 0.75), M_BRIGHT: (0.34, 1.0),
    M_RUBBER: (0.86, 0.0), M_TYRE: (0.90, 0.0), M_RIM: (0.48, 0.0), M_HUB: (0.52, 0.5),
    M_CHROME: (0.22, 1.0), M_ROOF: (0.55, 0.0), M_HOUSING: (0.55, 0.0), M_HOLE: (0.9, 0.0),
    M_SEAL: (0.8, 0.0), M_GRILLE: (0.6, 0.0), M_PIN: (0.45, 0.8), M_FARGLASS: (0.2, 0.0),
    M_TRIM: (0.62, 0.0), M_BOOM: (0.50, 0.0), M_HOSE: (0.70, 0.0), M_TANK: (0.50, 0.0),
    M_GLASS: (0.08, 0.0), M_RED: (0.12, 0.0), M_AMBER: (0.12, 0.0), M_WHITE: (0.12, 0.0),
}
LENSES = {M_RED: "red", M_AMBER: "amber", M_WHITE: "white"}
PATCH_MID = {"paint": M_PAINT, "dark": M_FRAME, "steel": M_STEEL, "rubber": M_RUBBER,
             "chrome": M_CHROME, "roof": M_ROOF, "housing": M_HOUSING, "hole": M_HOLE,
             "boom": M_BOOM, "lens_red": M_RED, "lens_amber": M_AMBER, "lens_white": M_WHITE,
             "far_glass": M_FARGLASS, "far_paint": M_PAINT}
GLASS_FALL = (0.80, 1.10)              # a pane's foot .. head
CABIN_LEVEL = 0.25


# ================================================================ painting
class Painter(TU.Painter):
    """TU.Painter in a picture's own metres, on a Sheet."""

    def __init__(self, c, sheet):
        super().__init__(c, sheet.reg)
        self.sheet = sheet

    def w(self, reg, fn, **kw):
        u0, _u1, v0, _v1, _p = self.sheet.pictures[reg]
        self.where(reg, lambda u, v: fn(u + u0, v + v0), ppm=self.sheet.ppm(reg), **kw)

    def seam(self, reg, fn, depth=0.002, shade=0.60):
        self.w(reg, fn, shade=shade, add_h=-depth, ao=0.7)


def box_line(u, v, u0, u1, v0, v1, w=0.012):
    """The outline of a rectangle, *w* wide."""
    out = (u > u0 - w / 2) & (u < u1 + w / 2) & (v > v0 - w / 2) & (v < v1 + w / 2)
    return out & ~((u > u0 + w / 2) & (u < u1 - w / 2) & (v > v0 + w / 2) & (v < v1 - w / 2))


def disc(u, v, c, r):
    return np.hypot(u - c[0], v - c[1]) < r


def side_pane(cab, s, h, grow=0.0):
    """The cab's side pane in the side view, between the posts, grown by
    *grow*: its front edge leans with the windscreen."""
    (h0, _w0, f0, r0), (h1, _w1, f1, r1) = cab["rings"][1], cab["rings"][2]
    t = (h - h0) / (h1 - h0)
    return ((h > h0 - grow) & (h < h1 + grow)
            & (s < f0 + (f1 - f0) * t - cab["post"] + grow)
            & (s > r0 + (r1 - r0) * t + cab["post"] - grow))


def cross_pane(cab, x, h, grow=0.0):
    """The windscreen and the rear pane, from the front or the back."""
    (h0, w0, _f0, _r0), (h1, w1, _f1, _r1) = cab["rings"][1], cab["rings"][2]
    t = (h - h0) / (h1 - h0)
    return ((h > h0 - grow) & (h < h1 + grow)
            & (np.abs(x) < w0 + (w1 - w0) * t - cab["fpost"] + grow))


def paint_cab(P, cab):
    """The cab's walls: paint, a dark foot, rubber seals round the panes, the
    left door between its shut lines with a handle and a grab rail, a
    service hatch on the right; the panes a little darker at the foot."""
    rings = cab["rings"]
    h0, h2 = rings[0][0], rings[2][0]
    for reg in ("cab_side_l", "cab_side_r"):
        P.fill(reg, M_PAINT)
        P.w(reg, lambda s, h: h < h0 + 0.06, mid=M_TRIM)
        P.w(reg, lambda s, h: side_pane(cab, s, h, 0.035), mid=M_SEAL, add_h=0.002)
        P.seam(reg, lambda s, h: np.abs(h - h2 - 0.03) < 0.005)
    a, b = cab["door"]
    P.seam("cab_side_l", lambda s, h: box_line(s, h, a, b, h0 + 0.08, h2 + 0.045, 0.014))
    P.w("cab_side_l", lambda s, h: (s > a + 0.05) & (s < a + 0.19)
        & (np.abs(h - rings[1][0] + 0.10) < 0.02), mid=M_TRIM, add_h=0.012)
    P.w("cab_side_l", lambda s, h: (np.abs(s - a + 0.05) < 0.014) & (h > rings[1][0] + 0.2)
        & (h < h2 - 0.3), mid=M_TRIM, add_h=0.02)
    P.seam("cab_side_r", lambda s, h: box_line(s, h, a + 0.10, b - 0.10, h0 + 0.09,
                                               rings[1][0] - 0.03))
    for reg in ("cab_front", "cab_rear"):
        P.fill(reg, M_PAINT)
        P.w(reg, lambda x, h: h < h0 + 0.06, mid=M_TRIM)
        P.w(reg, lambda x, h: cross_pane(cab, x, h, 0.035), mid=M_SEAL, add_h=0.002)
        P.seam(reg, lambda x, h: np.abs(h - h2 - 0.03) < 0.005)
    P.w("cab_rear", lambda x, h: (np.abs(x) < 0.40) & (h > h0 + 0.08) & (h < rings[1][0] - 0.03)
        & (np.mod(h - h0, 0.045) < 0.022), mid=M_HOLE, add_h=-0.008, ao=0.6)
    for reg in PANES:
        P.fill(reg, M_GLASS)
        x, y, wd, ht = P.reg[reg]
        sy, sx, Y_, _X = P.c.field(x, x + wd, y, y + ht)
        t = np.clip((Y_ - y - PAD) / max(ht - 2 * PAD, 1), 0, 1) ** 0.8
        P.c.shade[sy, sx] = GLASS_FALL[0] + (GLASS_FALL[1] - GLASS_FALL[0]) * t


def paint_wheel(P):
    """A wheel's face: a forest tyre's wall with its deep shoulder lugs, the
    rim and the hub; and the tread, U once round, wide chevron bars."""
    c, ppm = P.c, P.sheet.ppm("wheel")
    x, y, wd, ht = P.reg["wheel"]
    cx, cy = x + wd / 2.0, y + ht / 2.0
    sy, sx, Y_, X_ = c.field(x, x + wd, y, y + ht)
    r = np.hypot(X_ - cx, Y_ - cy) / ppm
    a = np.arctan2(Y_ - cy, X_ - cx)
    rr, R = RIM * R_WHEEL, R_WHEEL
    mid = np.full(r.shape, M_TYRE, np.uint8)
    hgt = np.zeros(r.shape, np.float32)
    shade = np.ones(r.shape, np.float32)
    lug = (r > 0.80 * R) & (np.cos(22 * a + 5.0 * (r - 0.80 * R)) > 0.10)
    hgt[lug] = 0.016
    shade[(r > 0.80 * R) & ~lug] *= 0.76
    hgt[np.abs(r - 0.68 * R) < 0.012] = 0.003
    rim = r < rr
    mid[rim] = M_RIM
    hgt[(r > rr - 0.03) & rim] = 0.006
    shade[(r > rr) & (r < rr + 0.02)] *= 0.7
    na = np.mod(a + np.pi / 12, 2 * np.pi / 12) - np.pi / 12
    studs = np.hypot(r * np.cos(na) - 0.235, r * np.sin(na)) < 0.018
    mid[studs] = M_HUB
    hgt[studs] = 0.01
    hub = r < 0.17
    mid[hub] = M_HUB
    hgt[hub] = 0.012
    nb = np.mod(a + np.pi / 10, 2 * np.pi / 10) - np.pi / 10
    bolts = np.hypot(r * np.cos(nb) - 0.125, r * np.sin(nb)) < 0.013
    shade[bolts] *= 1.5
    shade[r < 0.06] *= 0.75
    c.mid[sy, sx], c.height[sy, sx], c.shade[sy, sx] = mid, hgt, shade
    P.fill("tread", M_TYRE)
    x, y, wd, ht = P.reg["tread"]
    sy, sx, Y_, X_ = c.field(x, x + wd, y, y + ht)
    u = (X_ - x - PAD) / (wd - 2 * PAD) * 22.0           # 22 bars round
    v = (Y_ - y - PAD) / (ht - 2 * PAD)
    bar = (np.mod(u + 1.1 * np.abs(v - 0.5), 1.0) < 0.52) & (np.abs(v - 0.5) > 0.025)
    c.height[sy, sx] = np.where(bar, 0.025, 0.0)
    c.shade[sy, sx] = np.where(bar, 1.0, 0.66)


def paint_bogie(P):
    """A bogie housing from the side, about its middle: the cast beam, its
    pivot's cover, a rib along it and the hub ends."""
    reg = "bogie_side"
    P.fill(reg, M_FRAME)
    P.w(reg, lambda s, h: np.abs(h - 0.98) < 0.012, shade=0.8, add_h=0.006)
    P.w(reg, lambda s, h: disc(s, h, (0.0, 0.88), 0.15), mid=M_TRIM, add_h=0.008)
    P.w(reg, lambda s, h: disc(s, h, (0.0, 0.88), 0.11), mid=M_PIN, add_h=0.012)
    nb = lambda s, h: np.hypot(s, h - 0.88)                    # noqa: E731
    P.w(reg, lambda s, h: (np.abs(nb(s, h) - 0.13) < 0.012)
        & (np.mod(np.arctan2(h - 0.88, s), np.pi / 4) < 0.25), shade=1.5)
    for sa in (-BOGIE / 2, BOGIE / 2):
        P.w(reg, lambda s, h, sa=sa: disc(s, h, (sa, 0.80), 0.16), mid=M_HUB, add_h=0.006)
        P.w(reg, lambda s, h, sa=sa: disc(s, h, (sa, 0.80), 0.07), mid=M_PIN, add_h=0.010)


def paint_boom(P, reg, length, pins=(), hose=True, welds=(), inner=None):
    """A crane's boom from the side, u along it from its root and v across:
    dark machine paint, pins with their bosses at *pins* (u, v, radius), a
    hose run along it, welds across at *welds* (u). *inner* (u) is where a
    telescopic boom's inner section comes out: a collar there, and the
    section beyond it bare, worn steel without the hoses."""
    P.fill(reg, M_BOOM)
    if inner is not None:
        P.w(reg, lambda u, v: u > inner, mid=M_STEEL)
        P.w(reg, lambda u, v: (u > inner - 0.10) & (u <= inner), mid=M_TRIM, add_h=0.006)
        P.w(reg, lambda u, v: (u > inner + 0.05) & (np.mod(u - inner, 0.30) < 0.012),
            shade=0.8)
        length = inner + 0.20 if hose else length
    if hose:
        P.w(reg, lambda u, v: (u > 0.25) & (u < length - 0.25) & (np.abs(v - 0.045) < 0.013),
            mid=M_HOSE, add_h=0.012)
        P.w(reg, lambda u, v: (u > 0.25) & (u < length - 0.25) & (np.abs(v - 0.010) < 0.013),
            mid=M_HOSE, add_h=0.012)
        P.w(reg, lambda u, v: (u > 0.25) & (u < length - 0.25) & (np.abs(v - 0.027) < 0.04)
            & (np.mod(u, 0.55) < 0.03), mid=M_PIN, add_h=0.016)
    for uw in welds:
        P.seam(reg, lambda u, v, uw=uw: np.abs(u - uw) < 0.006, shade=0.75)
    for u0, v0, r in pins:
        P.w(reg, lambda u, v, c=(u0, v0), r=r: disc(u, v, c, r + 0.03), mid=M_TRIM, add_h=0.006)
        P.w(reg, lambda u, v, c=(u0, v0), r=r: disc(u, v, c, r), mid=M_PIN, add_h=0.012)


def paint_patches(P, more=None, far=0.93):
    """The flat patches; the far tiers' paint stands for panels with their
    seams, seals and trim, so it is darker by *far*: a machine sets it so
    that its last tier's painted mean is its LOD0's."""
    mids = dict(PATCH_MID)
    mids.update(more or {})
    for name in P.sheet.patches:
        P.fill(name, mids[name])
    x, y, wd, ht = P.reg["far_paint"]
    sy, sx, _Y, _X = P.c.field(x, x + wd, y, y + ht)
    P.c.shade[sy, sx] = far


def dirt(c, sheet, plan, patches):
    """Light forest dirt: *plan* is [(picture, base, vary, foot, material
    ids or None)], *patches* [(patch, amount)]. Soil dust and splash, more
    toward a picture's foot, a thin film on the paint (the painted panels
    stay neutral grey). Glass and lenses stay clean."""
    import weathering
    w = weathering.Weather(c, clean=(M_GLASS,) + tuple(LENSES),
                           steel=(M_PAINT, M_STEEL, M_BRIGHT, M_CHROME, M_PIN, M_RIM),
                           coal_dust=EARTH)
    w.grime(0.02)

    def dust(reg, base, vary, foot=0.0, ids=None, fall=30.0):
        x, y, wd, h = sheet.reg[reg]
        w.coal(x, x + wd, y, y + h, lambda Y_, X_, nz: (base + vary * nz("blotch")
               + foot * np.exp(-(Y_ - y) / fall)) * (0.75 + 0.5 * nz("big")), ids, dark=0.0)
    for reg, base, vary, foot, ids in plan:
        dust(reg, base, vary, foot, ids)
    for reg, amt in patches:
        dust(reg, amt, 0.5 * amt)
    return w


def lit_cabin(path, mask_path):
    """The dim, neutral lit cabin on the glass texels of the emission (rows
    as the PNG's, turned V up for glazing and back)."""
    import glazing
    from PIL import Image
    em = np.flipud(np.asarray(Image.open(path).convert("RGB"), np.float32))
    mask = np.flipud(vi.load_glass_texels(mask_path))
    cabin = glazing.night_rooms(mask, np.where(mask[..., None], 255.0, 0.0)) * CABIN_LEVEL
    return atlas.save(np.where(mask[..., None], cabin, em), path)


def export(here, asset, sheet, paint_all, weather, ss=None, base=None, surface=None):
    """Write *asset*'s albedo, ORM, normal map and emission into
    *here*/export and glass_texels.png beside notes.md: *paint_all*(Painter)
    paints the pictures, *weather*(canvas) the dirt. *base* (id: sRGB) and
    *surface* (id: roughness, metallic) add a machine's own material ids, a
    forwarder's logs."""
    problems = sheet.check()
    if problems:
        raise SystemExit("\n".join(problems))
    out_dir = os.path.join(here, "export")
    os.makedirs(out_dir, exist_ok=True)
    c = atlas.Canvas(size=ATLAS, ss=ss or atlas.SS, ppm=96.0)
    paint_all(Painter(c, sheet))
    weather(c)
    c.pad()
    cav = atlas.cavity(c, radius_px=1.5, depth_m=0.006)
    lut = np.zeros((256, 3), np.float32)
    for mid, col in {**BASE, **(base or {})}.items():
        lut[mid] = col
    mask = atlas.coverage(c, [M_GLASS]) >= 0.5
    path = os.path.join(out_dir, asset)
    out = [atlas.save(atlas.orm(c, {**SURFACE, **(surface or {})}, 0.03 * atlas.noise(c, 31, 12.0), 0.5 * cav),
                      path + "_orm.png"),
           atlas.save(atlas.normal_map(c, flat_ids=(M_GLASS,)), path + "_normal.png"),
           atlas.save(atlas.emission_colours(c, {m: vi.LENS_LIT[w] for m, w in LENSES.items()}),
                      path + "_emission.png"),
           atlas.save(atlas.albedo(c, lut, grime=0.25 * cav), path + "_albedo_plain.png"),
           vi.save_glass_texels(mask, os.path.join(here, vi.GLASS_TEXELS))]
    lit_cabin(path + "_emission.png", out[-1])
    return out


# ================================================================ solids
def S(co):
    return -co[1]


def H(co):
    return co[2]


def X(co):
    return co[0]


def pt(x, s, h):
    return (x, -s, h)


def unit(v):
    v = np.asarray(v, float)
    return v / np.linalg.norm(v)


def arc(c, r, a0, a1, n):
    """n + 1 points round c from a0 to a1 degrees."""
    return [polar(c, r, a0 + (a1 - a0) * k / n) for k in range(n + 1)]


def strip(pts, ws, n_end=3):
    """The outline of polyline *pts* with half widths *ws*, mitred at its
    bends, its ends round through *n_end* points (0: square; a pair: the
    first end's and the last's)."""
    n_first, n_last = n_end if isinstance(n_end, (tuple, list)) else (n_end, n_end)
    p = [np.asarray(q, float) for q in pts]
    n = len(p)
    d = [unit(p[i + 1] - p[i]) for i in range(n - 1)]

    def left(v):
        return np.array((-v[1], v[0]))
    offs = []
    for i in range(n):
        if i in (0, n - 1):
            offs.append(left(d[min(i, n - 2)]) * ws[i])
        else:
            m = unit(left(d[i - 1]) + left(d[i]))
            offs.append(m * ws[i] / float(m @ left(d[i])))

    def end(c, v, w, m):
        a0 = math.atan2(v[1], v[0])
        return [tuple(c + w * np.array((math.cos(a0 - math.pi * k / (m + 1)),
                                        math.sin(a0 - math.pi * k / (m + 1)))))
                for k in range(1, m + 1)]
    up = [tuple(p[i] + offs[i]) for i in range(n)]
    low = [tuple(p[i] - offs[i]) for i in range(n)][::-1]
    return (up + end(p[-1], left(d[-1]), ws[-1], n_last) + low
            + end(p[0], -left(d[0]), ws[0], n_first))


def prism_x(B, prof, x0, x1, kcap, kedge=None):
    """Side-view outline *prof* [(s, h)] between x0 and x1."""
    rings = [[pt(x, s, h) for s, h in prof] for x in (x0, x1)]
    return TU.loft(rings, kedge or kcap, kcap, kcap, clip=True).emit(B)


def prism_z(B, plan, h0, h1, kside, kcap=None):
    """Plan outline *plan* [(x, s)] between h0 and h1."""
    rings = [[pt(x, s, h) for x, s in plan] for h in (h0, h1)]
    return TU.loft(rings, kside, kcap or kside, kcap or kside, clip=True).emit(B)


def box(B, x0, x1, s0, s1, h0, h1, k):
    """A box; in a dict *k*, "y0" is the front face, "y1" the rear, "x1" the left."""
    return TU.box((min(x0, x1), -max(s0, s1), h0), (max(x0, x1), -min(s0, s1), h1), k).emit(B)


def tube(B, a, b, r, n, x, k):
    """A bar in the side plane from a to b (s, h), its axis at x."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    d = unit(b - a)
    nrm = (-d[1], d[0])
    ang = [2 * math.pi * (i + 0.5) / n for i in range(n)]
    rings = [[pt(x + r * math.cos(t), c[0] + r * math.sin(t) * nrm[0],
                 c[1] + r * math.sin(t) * nrm[1]) for t in ang] for c in (a, b)]
    return TU.loft(rings, k, k, k).emit(B)


def tube_x(B, c, r, n, x0, x1, k):
    ang = [2 * math.pi * (i + 0.5) / n for i in range(n)]
    rings = [[pt(x, c[0] + r * math.cos(t), c[1] + r * math.sin(t)) for t in ang]
             for x in (x0, x1)]
    return TU.loft(rings, k, k, k).emit(B)


def tube_s(B, x, h, r, n, s0, s1, kside, kfront=None, kback=None):
    """A bar along the machine from s0 (back) to s1 (front), its axis at (x, h)."""
    ang = [2 * math.pi * (i + 0.5) / n for i in range(n)]
    rings = [[pt(x + r * math.cos(t), s, h + r * math.sin(t)) for t in ang] for s in (s0, s1)]
    return TU.loft(rings, kside, kback or kside, kfront or kside).emit(B)


def tube_z(B, x, s, r, n, h0, h1, kside, ktop=None, kbot=None):
    ang = [2 * math.pi * (i + 0.5) / n for i in range(n)]
    rings = [[pt(x + r * math.cos(t), s + r * math.sin(t), h) for t in ang] for h in (h0, h1)]
    return TU.loft(rings, kside, kbot or kside, ktop or kside).emit(B)


class FlipY:
    """A builder seen through y -> -y, so TU.lens_box(), whose lenses face
    the rear, makes a housing whose lenses face the front."""

    def __init__(self, B):
        self.B = B

    def face(self, cos, uvfn, surface=0, paint=False, smooth=False):
        return self.B.face([(c[0], -c[1], c[2]) for c in cos][::-1],
                           lambda co: uvfn((co[0], -co[1], co[2])), surface, paint, smooth)


class Kit:
    """The shared solids on a machine's Sheet. Runs inside Blender."""

    LAMP_PATCH = {3: "lens_red", 4: "lens_amber", 5: "lens_amber", 13: "lens_amber"}

    def __init__(self, sheet):
        self.sheet = sheet
        for name in ("dark", "steel", "rubber", "chrome", "roof", "housing", "hole", "boom",
                     "far_glass"):
            setattr(self, name.upper(), self.kp(name))
        self.PAINT, self.FARPAINT = self.kp("paint", True), self.kp("far_paint", True)

    def new(self):
        return TU.VB.Builder(ATLAS)

    def kp(self, name, paint=False, surface=0):
        return TU.K(rect=self.sheet.reg[name], paint=paint, surface=surface)

    def kv(self, reg, fu, fv, paint=False):
        return TU.K(uv=lambda co: self.sheet.at(reg, fu(co), fv(co)), paint=paint)

    def lens(self, lamp):
        return self.kp(self.LAMP_PATCH.get(lamp, "lens_white"), surface=lamp)

    def tetra(self, B, tri, apex, k):
        """A lens as one flat triangle, closed behind: LOD2's lamp faces."""
        S_ = TU.Solid()
        S_.add(tri, k)
        for i in range(3):
            S_.add([tri[i], apex, tri[(i + 1) % 3]], self.HOUSING)
        return S_.emit(B)

    # ------------------------------------------------------------ wheels
    def wheel(self, level, sgn):
        return TU.VB.wheel_solid(ATLAS, R_WHEEL, W_WHEEL, (18, 8, 6)[level],
                                 self.sheet.reg["tread"], self.sheet.reg["wheel"], outward=sgn,
                                 rim=RIM if level <= 1 else None, dish=DISH)

    def far_wheel(self, s, sgn, level=2):
        """A wheel in place, as body: from LOD2 the wheels are part 0."""
        W = self.wheel(level, sgn)
        c = (sgn * X_WHEEL, -s, R_WHEEL)
        for v in W.bm.verts:
            v.co = [a + b for a, b in zip(v.co, c)]
        return W

    def bogie(self, B, mid, level):
        """A bogie's two housings about s *mid*, one a side between the
        wheels, each on its pivot from the frame."""
        k = self.kv("bogie_side", lambda co: S(co) - mid, H)
        a, (z0, z1) = BOGIE / 2.0, HOUSING_Z
        prof = [(mid - a - 0.22, z0), (mid + a + 0.22, z0), (mid + a + 0.30, z0 + 0.20),
                (mid + a + 0.10, z1), (mid - a - 0.10, z1), (mid - a - 0.30, z0 + 0.20)]
        for sgn in (1, -1):
            prism_x(B, prof, sgn * HOUSING_X[0], sgn * HOUSING_X[1], k, self.DARK)
            if level == 0:
                tube_x(B, (mid, 0.90), 0.13, 8, sgn * (FRAME_HW + G), sgn * (HOUSING_X[0] - G),
                       self.DARK)

    # ------------------------------------------------------------ the bend
    def hinge_block(self, B, joint, beam_end, level):
        """The front half's part of the bend: a block round the axis, on a
        neck from the front frame's beam, between the rear half's plates."""
        n = (5, 3)[level]
        plan = ([(HINGE_R, beam_end - G)]
                + [(HINGE_R * math.cos(math.radians(a)), joint - HINGE_R * math.sin(math.radians(a)))
                   for a in np.linspace(0, 180, n + 1)] + [(-HINGE_R, beam_end - G)])
        prism_z(B, plan, *HINGE_Z, self.DARK)

    def hinge_plates(self, B, joint, beam_end, level):
        """The rear half's part: a plate over and one under the block, round
        the axis, from the rear frame's beam."""
        n = (5, 2)[level]
        plan = ([(PLATE_R, beam_end + G)]
                + [(PLATE_R * math.cos(math.radians(a)), joint + PLATE_R * math.sin(math.radians(a)))
                   for a in np.linspace(0, 180, n + 1)] + [(-PLATE_R, beam_end + G)])
        for za, zb in PLATES:
            prism_z(B, plan, za, zb, self.DARK)

    # ------------------------------------------------------------ the cab
    def cab_ring(self, cab, k, simple=False):
        h, w, f, r = cab["rings"][k]
        if simple:
            return [pt(w, f, h), pt(-w, f, h), pt(-w, r, h), pt(w, r, h)]
        wp, post = w - cab["fpost"], cab["post"]
        return [pt(w, f, h), pt(wp, f, h), pt(-wp, f, h), pt(-w, f, h),
                pt(-w, f - post, h), pt(-w, r + post, h), pt(-w, r, h),
                pt(-wp, r, h), pt(wp, r, h), pt(w, r, h),
                pt(w, r + post, h), pt(w, f - post, h)]

    def cab(self, B, cab, level, foot=None):
        """The cab: a base, the glazed band between four corner posts (the
        windscreen leaning with the front), a header and the roof cap over
        it. LOD2: one solid, the band all glass, its foot down at *foot*."""
        front, rear = self.kv("cab_front", X, H, True), self.kv("cab_rear", X, H, True)
        left, right = self.kv("cab_side_l", S, H, True), self.kv("cab_side_r", S, H, True)
        (z0, z1), (rf, rr) = cab["roof"], cab["roof_s"]
        w = cab["rings"][0][1]
        Sd = TU.Solid()
        if level == 2:
            rings = [self.cab_ring(cab, k, True) for k in range(3)]
            base = cab["rings"][0][0]
            if foot is not None:
                rings[0] = [(x, y, foot) for x, y, _z in rings[0]]

            def up(co):                # the cab's foot stretched down to the frame
                return max(co[2], base)
            walls = (self.kv("cab_front", X, up, True), self.kv("cab_side_r", S, up, True),
                     self.kv("cab_rear", X, up, True), self.kv("cab_side_l", S, up, True))
            panes = (("glass_ws", 32), ("glass_side", 33), ("glass_rear", 37), ("glass_side", 33))
            rings.append([pt(w, rf, z1), pt(-w, rf, z1), pt(-w, rr, z1), pt(w, rr, z1)])
            for a in range(3):
                for i in range(4):
                    k = walls[i] if a == 0 else self.kp(panes[i][0], surface=panes[i][1]) \
                        if a == 1 else self.ROOF
                    Sd.add([rings[a][i], rings[a][(i + 1) % 4], rings[a + 1][(i + 1) % 4],
                            rings[a + 1][i]], k)
            Sd.add(rings[0][::-1], self.DARK)
            Sd.add(rings[-1], self.ROOF)
            return Sd.emit(B)
        wall = (front,) * 3 + (right,) * 3 + (rear,) * 3 + (left,) * 3
        pane = {1: ("glass_ws", 32), 4: ("glass_side", 33), 7: ("glass_rear", 37),
                10: ("glass_side", 33)}
        rings = [self.cab_ring(cab, k) for k in range(4)]
        for a in range(3):
            for i in range(12):
                j = (i + 1) % 12
                k = wall[i] if a < 2 else self.ROOF      # the header is the roof's
                if a == 1 and i in pane:
                    k = self.kp(pane[i][0], surface=pane[i][1])
                Sd.add([rings[a][i], rings[a][j], rings[a + 1][j], rings[a + 1][i]], k)
        TU.cap(Sd, rings[0][::-1], self.DARK, clip=True)
        TU.cap(Sd, rings[-1], self.ROOF, clip=True)
        Sd.emit(B)
        low = [pt(w, rf, z0), pt(-w, rf, z0), pt(-w, rr, z0), pt(w, rr, z0)]
        top = [pt(w - 0.06, rf - 0.06, z1), pt(-w + 0.06, rf - 0.06, z1),
               pt(-w + 0.06, rr + 0.06, z1), pt(w - 0.06, rr + 0.06, z1)]
        TU.loft([low, top], self.ROOF).emit(B)

    # ------------------------------------------------------------ lamps
    def pod(self, B, spec, sgn, level):
        """A lamp housing with its row of lenses on the face at spec["s"][1]:
        "x" and "h" its extent, "band" the lenses' h, "cells" from the
        outside in (|x| from, to, lamp; "ind": 4 on the left, 5 on the right)."""
        back, face = spec["s"]
        front = face > back
        cells = []
        for xo, xi, lamp in spec["cells"]:
            k = self.lens((4 if sgn > 0 else 5) if lamp == "ind" else lamp)
            cells.append((min(sgn * xo, sgn * xi), max(sgn * xo, sgn * xi), k))
        if level == 2:
            (z0, z1), e = spec["band"], 0.002
            for xa, xb, k in cells:
                self.tetra(B, [pt(xa + e, face, z0 + e), pt(xb - e, face, z0 + e),
                               pt((xa + xb) / 2, face, z1 - e)],
                           pt((xa + xb) / 2, face + (-0.03 if front else 0.03), (z0 + z1) / 2), k)
            return
        x0, x1 = sorted((sgn * spec["x"][0], sgn * spec["x"][1]))
        z0, z1 = spec["h"] if level == 0 else spec["band"]     # LOD1: no rim over and under
        if front:
            TU.lens_box(FlipY(B), x0, x1, back, face, z0, z1, spec["band"], cells, self.HOUSING)
        else:
            TU.lens_box(B, x0, x1, -back, -face, z0, z1, spec["band"], cells, self.HOUSING)

    def work_lamp(self, B, spec, sgn, end, level):
        """A work lamp on the cab roof: spec["x"], ["h"], and [end] its back
        and its face along s."""
        back, face = spec[end]
        x0, x1 = sorted((sgn * spec["x"][0], sgn * spec["x"][1]))
        z0, z1 = spec["h"]
        if level == 2:
            e = 0.002
            return self.tetra(B, [pt(x0 + e, face, z0 + e), pt(x1 - e, face, z0 + e),
                                  pt((x0 + x1) / 2, face, z1 - e)],
                              pt((x0 + x1) / 2, (face + back) / 2, (z0 + z1) / 2), self.lens(16))
        return box(B, x0, x1, back, face, z0, z1,
                   {"all": self.HOUSING, "y0" if face > back else "y1": self.lens(16)})

    def beacon(self, B, spec, level):
        """The beacon: its lens spec["h"] (at most 0.065 m, the validator's
        lens depth), on a foot from spec["foot"] where that is given."""
        x, s, r, (z0, z1) = spec["x"], spec["s"], spec["r"], spec["h"]
        if level == 0 and spec.get("foot") is not None:
            tube_z(B, x, s, 0.75 * r, 8 if level == 0 else 4, spec["foot"], z0 - G, self.HOUSING)
        if level == 2:
            return self.tetra(B, [pt(x - r * 0.8, s - r * 0.6, z1), pt(x + r * 0.8, s - r * 0.6, z1),
                                  pt(x, s + r * 0.8, z1)], pt(x, s, z0), self.lens(13))
        return tube_z(B, x, s, r, 8 if level == 0 else 4, z0, z1, self.lens(13), self.lens(13),
                      self.HOUSING)

    # ------------------------------------------------------------ the crane
    def boom_k(self, reg, a, b, paint=False):
        """The picture *reg* (u along the boom from a, v across it) on a
        boom from a to b in the side view."""
        a = np.asarray(a, float)
        d = unit(np.asarray(b, float) - a)
        return TU.K(uv=lambda co: self.sheet.at(reg, (S(co) - a[0]) * d[0] + (H(co) - a[1]) * d[1],
                                                (H(co) - a[1]) * d[0] - (S(co) - a[0]) * d[1]),
                    paint=paint)

    def boom(self, B, a, b, wa, wb, hx, reg, level, ends=(True, True), origin=None):
        """A box boom from a to b (s, h), half depths wa and wb, half width
        hx, its ends round about its pins (LOD0: three points, LOD1: one)
        where *ends* says so (first, last): a telescopic boom's sections
        meet square. The picture *reg* runs from *origin* (a, by default)."""
        if isinstance(ends, bool):
            ends = (ends, ends)
        m = (3, 1, 0)[level]
        k = self.boom_k(reg, a if origin is None else origin, b)
        return prism_x(B, strip([a, b], (wa, wb), tuple(m if e else 0 for e in ends)), -hx, hx,
                       k, self.BOOM)

    def lug(self, B, base_a, base_b, tip, x0, x1, k=None):
        """A pin's lug plate between x0 and x1: its foot from base_a to
        base_b on the part it belongs to, round the pin toward *tip* (s, h)."""
        return prism_x(B, [base_a, base_b, tip], x0, x1, k or self.BOOM)

    def ladder(self, B, x0, x1, s0, s1, h0, h1, treads, side=False):
        """A hanging ladder of galvanised steel: two flat stringers from h0
        to h1 and its *treads* (their tops' h) between them. It faces the
        rear, its treads across the machine; with *side* it faces outward,
        its treads along the machine."""
        t = 0.04
        if side:
            for sa, sb in ((s0, s0 + t), (s1 - t, s1)):
                box(B, x0, x1, sa, sb, h0, h1, self.STEEL)
        else:
            for xa, xb in ((x0, x0 + t), (x1 - t, x1)):
                box(B, xa, xb, s0, s1, h0, h1, self.STEEL)
        for h in treads:
            if side:
                box(B, x0, x1, s0 + t + G, s1 - t - G, h - 0.03, h, self.STEEL)
            else:
                box(B, x0 + t + G, x1 - t - G, s0, s1, h - 0.03, h, self.STEEL)

    def grab(self, B, x, s, h0, h1, wall, r=0.018):
        """A grab handle beside a cab door: an upright bar at (x, s) from h0
        to h1 on two stubs from the cab's side, which stands at wall(h)."""
        tube_z(B, x, s, r, 4, h0, h1, self.STEEL)
        for h in (h0 + 0.04, h1 - 0.07):
            box(B, wall(h) + 0.003, x - 0.71 * r - G, s - 0.012, s + 0.012, h, h + 0.03,
                self.STEEL)

    def ram(self, B, a, b, x, level, r=0.06, split=0.56):
        """A hydraulic ram in the side plane: the barrel from a, the rod on
        to b."""
        n = (8, 4, 4)[level]
        a, b = np.asarray(a, float), np.asarray(b, float)
        d = unit(b - a)
        mid = a + split * (b - a)
        tube(B, a, mid, r, n, x, self.BOOM)
        tube(B, mid + G * d, b, 0.58 * r, n, x, self.CHROME)
