# SPDX-License-Identifier: GPL-3.0-or-later

"""Deterministic rebuild of pistetalo_element_tower, all four LOD tiers.

    python3 facade_atlas.py export                 # the textures, first
    blender --background source.blend --python build.py

A Finnish point block of about 1970 in large painted concrete elements: a
plain rectangle eight storeys high, a dark ribbed ground storey with one deep
entrance under seven storeys of flats, five stacks of balconies cut into the
volume, and a pale machine room on a flat roof.

The walls and the balconies' recesses are one closed ring, cut at the floors;
the roof slab and the machine room join it by one exact union. Balconies, wall
panels and the painters come from scripts/element_facade.py, and every number
shared with the atlas from facade_atlas.py.
"""

import functools
import importlib
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import facade_atlas as L  # noqa: E402
importlib.reload(L)       # an interactive session must not keep a stale layout

sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "scripts"))
import asset_build  # noqa: E402
import door_floor as DF  # noqa: E402
import element_facade as EF  # noqa: E402
import model_facts  # noqa: E402
import shell_build as SB  # noqa: E402
from shell_build import InwardFrame, overlap  # noqa: E402

asset_build.check_toolchain()
TINT = (1.0, 0.88, 0.72)         # the reference lit factor, warm white
BUILD = asset_build.Asset(L.ASSET, HERE, L.VARIANTS, L.DEFAULT_VARIANT, tint=TINT)
Builder = functools.partial(SB.Builder, L.ATLAS)
M, PPM, GRID = L.M, L.PPM, L.GRID

# ------------------------------------------------------------------- massing
# Front (the street) faces -Y.
HX, HY = 3 * M, 2.5 * M                           # 10.80, 9.00
EDGE_OUT, RIM, Z_DECK = 0.05, 0.25, 24.32         # the sheet edge, its rim, the roof
PLANT_Y = 0.6                                     # the machine room, over the stair
VENTS = [(-7.6, 5.6), (-6.4, -4.8), (-1.2, 6.4), (3.4, -5.6), (6.6, 5.2), (8.2, -1.4)]
VENT = (0.25, 0.55)                               # half its width, its height
REVEAL = 0.14

# the walls, counter-clockwise from the street: ends in plan, and how far
# along the element band each starts, so no two carry the same elements
FRAMES = {"front": ((-HX, -HY), (HX, -HY), 0), "east": ((HX, -HY), (HX, HY), 2),
          "rear": ((HX, HY), (-HX, HY), 1), "west": ((-HX, HY), (-HX, -HY), 3)}
FAR_GROUND = {"front": "g_front", "rear": "g_rear", "east": "g_side", "west": "g_side"}

# ---------------------------------------------------------------------- tiers
WINDOW_MODE = ("recess", "recess", "far", "far")
STORE_MODE = ("recess", "flat", "far", "far")
STACK_MODE = ("tray", "well", "well", None)       # None: painted on the wall
VENTS_TO = 1

SLOT_Z0 = L.BALC.levels(L.FLOORS[0])[0]                # a stack's slot in the wall
SLOT_Z1 = L.Z_TOP - L.BALC.drop - L.BALC.slab


# ================================================================ UV mappings
def patch(name):
    return SB.uv_patch(L.PATCHES[name])


def region(fr, name, s0, z0, ppm=PPM):
    return SB.uv_region(fr, L.REGIONS[name], s0, z0, ppm)


def uv_wall(fr, z0, shift):
    k = int(round(z0 / L.STOREY))
    return GRID.uv(fr, L.WALL_Y0, z0, shift + (2 * k) % 5)


def uv_ground(fr):
    return GRID.uv(fr, L.GROUND_Y0, 0.0)


def uv_far(fr, name, z0):
    x, y, _w = L.FAR[name]
    return SB.uv_region(fr, (x, y, 0, 0), 0.0, z0, L.PPF)


# ====================================================================== walls
def rect(s, z, size):
    w, h = size
    return (s - w / 2.0, s + w / 2.0, z, z + h)


def modules(name, kind):
    """(the middle of each module along the wall, its index) holding *kind*."""
    return [((k + 0.5) * M, k) for k, what in enumerate(L.WALLS[name]) if what == kind]


def runs(name, z):
    """The wall's stretches between its stacks' slots, at height *z*."""
    n = len(L.WALLS[name]) * M
    if not SLOT_Z0 - 1e-6 < z < SLOT_Z1 - 1e-6:
        return [(0.0, n)]
    cuts = [0.0] + [s + e for s, _k in modules(name, "stack")
                    for e in (-L.STACK_W / 2.0, L.STACK_W / 2.0)] + [n]
    return list(zip(cuts[::2], cuts[1::2]))


def storey(B, fr, name, z0, z1, level):
    """The wall's elements from z0 up to z1, one storey's floor being z0 or
    lower, with its windows."""
    n = fr.L
    floor = L.STOREY * int(z0 / L.STOREY + 1e-6)
    k = int(round(floor / L.STOREY))
    shift = FRAMES[name][2]
    if WINDOW_MODE[level] == "far" and z0 < L.Z_TOP - 1e-6:
        whole = STACK_MODE[level] is None
        for s0, s1 in ([(0.0, n)] if whole else runs(name, z0)):
            EF.panel(B, fr, s0, s1, z0, z1, uv_far(fr, name, floor))
        return
    wins = [(rect(s, floor + L.SILL, L.WINDOW), j) for s, j in modules(name, "win")]
    for s0, s1 in runs(name, z0):
        for a, b in ((s0, min(s1, n - M)), (max(s0, n - M), s1)):
            if b - a < 1e-6:
                continue
            end = a >= n - M - 1e-6
            uv = region(fr, "end", n - M, floor) if end else uv_wall(fr, floor, shift)
            here = [(r, j) for r, j in wins if a < r[0] < b and z0 <= r[2] < z1]
            EF.panel(B, fr, a, b, z0, z1, uv, [r for r, _j in here])
            for r, j in here:
                kind = (("win_a", "win_c"), ("win_b", "win_d"))[j % 2][k % 2]
                EF.item(B, fr, r, REVEAL if WINDOW_MODE[level] == "recess" else 0.0,
                        region(fr, kind, r[0], r[2]), [patch("sill")] + [patch("reveal")] * 3)


def uv_timber(fr, s0):
    x, y, _w, _h = L.REGIONS["timber"]
    return lambda co: (x + (fr.s_of(co) - s0) * PPM, y - fr.out_of(co) * PPM)


def ground(B, fr, name, level):
    """The ground storey, up to the lowest balcony's foot."""
    mode = STORE_MODE[level]
    n, z1 = fr.L, SLOT_Z0
    holes, foot = [], []
    uv = uv_far(fr, FAR_GROUND[name], 0.0) if mode == "far" else uv_ground(fr)
    if mode != "far":
        for s in L.STORES[name]:
            r = rect(s * M, L.STORE_SILL, L.STORE)
            EF.item(B, fr, r, REVEAL if mode == "recess" else 0.0, region(fr, "store", r[0], r[2]),
                    [patch("sill")] + [patch("lobby")] * 3)
            holes.append(r)
    if name == "front":
        r = rect(n / 2.0, 0.0, L.ENTRANCE)
        DF.recess(B, fr, r, 0.0, L.LOBBY, region(fr, "entrance", r[0], 0.0),
                  [patch("lobby"), patch("lobby"), uv_timber(fr, r[0]), patch("lobby")], L.FLOOR)
        foot = DF.notch(r)
    if holes or foot:
        EF.fill(B, fr, [(0.0, 0.0)] + foot + [(n, 0.0), (n, z1), (0.0, z1)],
                [SB.rect_poly(r) for r in holes], uv)
    else:
        EF.panel(B, fr, 0.0, n, 0.0, z1, uv)
    whole = STACK_MODE[level] is None
    for s0, s1 in ([(0.0, n)] if whole else runs(name, z1)):
        EF.panel(B, fr, s0, s1, z1, L.STOREY, uv)


def stack_uv(fr, s0, end, door):
    flat = {"cheek": "cheek", "floor": "deck", "soffit": "soffit",
            "jamb": "jamb_end" if end else "jamb",
            "rim": "rim_end" if end else "rim", "inner": "inner_end" if end else "inner"}

    def uv(part, k):
        if part in flat:
            return patch(flat[part])
        zb, zf, _zt = L.BALC.levels(L.FLOORS[k])
        if part == "front":
            return region(fr, "front_end" if end else "front", s0, zb)
        return region(fr, door, s0, zf)
    return uv


def wall(B, name, level):
    p0, p1, _shift = FRAMES[name]
    fr = InwardFrame(p0, p1)
    ground(B, fr, name, level)
    for z in L.FLOORS[:-1]:
        storey(B, fr, name, z, z + L.STOREY, level)
    storey(B, fr, name, L.FLOORS[-1], SLOT_Z1, level)
    # over the top balcony's opening the element is whole again
    for a, b in ((0.0, fr.L - M), (fr.L - M, fr.L)):
        uv = region(fr, "end", fr.L - M, L.FLOORS[-1]) if a else \
            uv_wall(fr, L.FLOORS[-1], FRAMES[name][2])
        EF.panel(B, fr, a, b, SLOT_Z1, L.Z_TOP, uv)
        uv = region(fr, "end", fr.L - M, L.Z_TOP) if a else uv_wall(fr, L.Z_TOP, FRAMES[name][2])
        EF.panel(B, fr, a, b, L.Z_TOP, L.Z_WALL, uv)
    if STACK_MODE[level] is None:
        return
    for s, k in modules(name, "stack"):
        s0 = s - L.STACK_W / 2.0
        EF.stack(B, fr, s0, s0 + L.STACK_W, L.STACK_D, L.FLOORS, SLOT_Z1, L.BALC,
                 STACK_MODE[level],
                 stack_uv(fr, s0, k == len(L.WALLS[name]) - 1, "back_b" if k else "back_a"))


def body(level):
    B = Builder()
    for name in FRAMES:
        wall(B, name, level)
    EF.conform(B)
    SB.close_solid(B, patch("blank"))
    return B


# ======================================================================= roof
def roof():
    """The roof slab: a low dark sheet edge lapping the walls, its rim, and
    the felt inside it, laid in strips one period of the band wide."""
    B = Builder()
    ox, oy = HX + EDGE_OUT, HY + EDGE_OUT
    ix, iy = ox - RIM, oy - RIM
    z0, z1 = L.EDGE_LOW, L.Z_EDGE
    outer = [(-ox, -oy), (ox, -oy), (ox, oy), (-ox, oy)]
    inner = [(-ix, -iy), (ix, -iy), (ix, iy), (-ix, iy)]
    metal = patch("metal")
    for k in range(4):
        a, b, c, d = outer[k], outer[(k + 1) % 4], inner[(k + 1) % 4], inner[k]
        fr = InwardFrame(a, b)
        EF.panel(B, fr, 0.0, fr.L, z0, z1,
                 lambda co, fr=fr: (fr.s_of(co) * GRID.ppu, L.EDGE_Y0 + (co.z - z0) * PPM))
        B.face([a + (z1,), b + (z1,), c + (z1,), d + (z1,)], metal)
        B.face([d + (Z_DECK,), c + (Z_DECK,), c + (z1,), d + (z1,)], metal)
    cuts = [-iy, -6.0, -3.0, 0.0, 3.0, 6.0, iy]
    for i, (a, b) in enumerate(zip(cuts, cuts[1:])):
        base = -9.0 + 3.0 * i
        B.face([(-ix, a, Z_DECK), (ix, a, Z_DECK), (ix, b, Z_DECK), (-ix, b, Z_DECK)],
               lambda co, base=base: ((co.x + 18.0) * GRID.ppu,
                                      L.ROOF_Y0 + (co.y - base) * L.ROOF_PPV))
    B.face([p + (z0,) for p in outer], patch("foot"))
    return EF.conform(B)


def plant():
    """The machine room over the stair; the way onto the roof is through it."""
    w, d, h = L.PLANT
    y0, y1 = PLANT_Y - d / 2.0, PLANT_Y + d / 2.0
    q, (rx, ry, _w, _h) = L.PLANT_PPM, L.REGIONS["plant"]

    def face(co, flip):
        u = w / 2.0 - co.x if flip else co.x + w / 2.0
        return (rx + u * q, ry + max(co.z - Z_DECK, 0.0) * q)
    return SB.box(Builder(), -w / 2.0, w / 2.0, y0, y1, Z_DECK - 0.04, Z_DECK + h,
                  [lambda co: face(co, False), patch("plant_side"),
                   lambda co: face(co, True), patch("plant_side")],
                  patch("plant_top"), patch("blank"))


def vents():
    a, h = VENT
    return [(SB.box(Builder(), x - a, x + a, y - a, y + a, Z_DECK + 0.002, Z_DECK + h,
                    patch("vent"), patch("metal"), patch("blank")), "tmp_vent")
            for x, y in VENTS]


def build_lod(level):
    return EF.assemble(L.ASSET, level, body(level), [(roof(), "tmp_roof"), (plant(), "tmp_plant")],
                       vents() if level <= VENTS_TO else ())


# ===================================================================== checks
def check_layout():
    p = []
    door = rect(HX, 0.0, L.ENTRANCE)
    for name, (p0, p1, _shift) in FRAMES.items():
        fr = InwardFrame(p0, p1)
        n = fr.L
        if abs(n - len(L.WALLS[name]) * M) > 1e-6:
            p.append("%s: its modules do not fill the wall" % name)
        # a stack behind the corner reaches L.STACK_D into the next wall
        before = {"front": "west", "east": "front", "rear": "east", "west": "rear"}[name]
        after = {v: k for k, v in {"front": "west", "east": "front", "rear": "east",
                                   "west": "rear"}.items()}[name]
        lo = L.STACK_D + 0.3 if L.WALLS[before][-1] == "stack" else 0.3
        hi = n - (L.STACK_D + 0.3 if L.WALLS[after][0] == "stack" else 0.3)
        for s, _k in modules(name, "win"):
            if s - L.WINDOW[0] / 2.0 < lo or s + L.WINDOW[0] / 2.0 > hi:
                p.append("%s: the window at %.2f crowds a corner" % (name, s))
        for s in L.STORES[name]:
            r = rect(s * M, L.STORE_SILL, L.STORE)
            if name == "front" and overlap(r, door, 0.3):
                p.append("a store window crowds the entrance")
            if r[3] > SLOT_Z0 - 0.2:
                p.append("a store window runs into the balconies")
    n = sum(len(modules(name, "stack")) for name in FRAMES) * len(L.FLOORS)
    if n != 35:
        p.append("%d balconies for 35 dwellings" % n)
    w, d, _h = L.PLANT
    for x, y in VENTS:
        if abs(x) < w / 2.0 + 0.5 and abs(y - PLANT_Y) < d / 2.0 + 0.5:
            p.append("a vent at (%.1f, %.1f) stands in the machine room" % (x, y))
    p += DF.problems(L.FLOOR, "the street door", door, L.LOBBY)
    return p


def build_all():
    return BUILD.build_all(check_layout, build_lod)


# ====================================================================== facts
def facts():
    """The sidecar's per-asset half, in the build frame. Balcony doors are not
    listed."""
    p0, p1, _shift = FRAMES["front"]
    area = 4.0 * HX * HY
    return {
        "hero": False,
        "dwellings": 5 * len(L.FLOORS),
        "footprint": [(-HX, -HY), (HX, -HY), (HX, HY), (-HX, HY)],
        "storeys": [(z, area) for z in (0.0,) + L.FLOORS],
        "doors": [model_facts.wall_door("entrance", "entrance", p0, p1, HX, 0.0,
                                        L.LEAF_W, L.LEAF_H, main=True)],
    }


def render_views(out_dir, level=0, res=(1600, 1000)):
    """The working views CLAUDE.md asks for before export, and more at eye
    level; not committed."""
    return SB.render_views(BUILD, out_dir, level, res, figures=((2.6, -10.4), (-4.0, 11.0)), views=(
        SB.AERIAL, SB.AERIAL_REAR,
        SB.look("eye_front", (19.0, -32.0, 1.7), (0.0, -5.0, 11.0), 26.0),
        SB.look("eye_rear", (-20.0, 30.0, 1.7), (0.0, 5.0, 11.0), 26.0),
        SB.look("entrance", (4.5, -19.0, 1.7), (0.4, -9.0, 2.6)),
        SB.look("balconies", (17.0, -22.0, 12.0), (8.8, -8.6, 10.5)),
        SB.look("roof", (15.0, -20.0, 36.0), (0.0, 0.0, 24.0))))


if __name__ == "__main__":
    BUILD.main(build_all, facts)
