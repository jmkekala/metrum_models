# SPDX-License-Identifier: GPL-3.0-or-later

"""Deterministic rebuild of elementtitalo_long_slab, all four LOD tiers.

    python3 facade_atlas.py export                 # the textures, first
    blender --background source.blend --python build.py

A Finnish slab block of the 1970s in large concrete elements: seventeen
modules long, a ground storey of stores and entrances under six storeys of
flats, a flat roof with a sheet edge. Three stairs, each a coloured strip up
the street wall over its set-back entrance; on the yard side three towers of
balconies on bearing walls.

The walls and the towers are one closed ring, cut at the floors; the roof slab
and the machine rooms join it by one exact union. Balconies, wall panels and
the painters come from scripts/element_facade.py, and every number shared with
the atlas from facade_atlas.py.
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
# Front (the street) faces -Y; the block runs along X.
HX, HY = L.MODULES * M / 2.0, 6.0                 # 30.60, 6.00
YB = HY + L.TOWER_D                               # the balcony towers' face


def module_x(k):
    """The middle of module *k*, one-based from the viewer's left."""
    return -HX + (k - 0.5) * M


STAIRS = [module_x(k) for k in L.STAIRS]          # -21.60, 0.00, +21.60
TOWERS = [(module_x(a) - M / 2.0 - L.WALL_T / 2.0, module_x(b) + M / 2.0 + L.WALL_T / 2.0)
          for a, b in L.TOWERS]
EDGE_OUT, RIM, Z_DECK = 0.05, 0.30, 21.35         # the sheet edge, its rim, the roof
PLANT = (4.0, 3.0, 2.2)                           # a machine room
PLANT_Y = -1.5
VENTS = [(-27.4, 1.6), (-16.0, 2.4), (-12.2, -2.2), (-7.4, 1.9), (-3.6, 3.1), (5.2, 2.4),
         (9.4, -1.8), (13.8, 2.2), (17.2, 3.0), (27.0, 1.4)]
VENT = (0.24, 0.50)                               # half its width, its height

REVEAL, STRIP_IN, STAIR_IN = 0.14, 0.15, 0.08     # windows, strips, their windows

# ---------------------------------------------------------------------- tiers
# How each wall's windows close: recessed, flat, or painted in the far tiers'
# storeys. The gables' and the yard's go flat first, the street's next.
WINDOW_MODE = {"street": ("recess", "recess", "far", "far"),
               "yard": ("recess", "flat", "far", "far"),
               "gable": ("recess", "flat", "far", "far")}
STACK_MODE = ("tray", "well", "box", None)        # None: painted on the tower's face
VENTS_TO = 1


# ================================================================ UV mappings
def patch(name):
    return SB.uv_patch(L.PATCHES[name])


def region(fr, name, s0, z0, ppm=PPM):
    return SB.uv_region(fr, L.REGIONS[name], s0, z0, ppm)


def uv_wall(fr, z0, shift=0, s0=0.0):
    """The element band on a storey; each storey starts a few modules on."""
    k = int(round(z0 / L.STOREY))
    return GRID.uv(fr, L.WALL_Y0, z0, shift + (2 * k) % 5, s0)


def uv_ground(fr, s0=0.0):
    return GRID.uv(fr, L.GROUND_Y0, 0.0, 0.0, s0)


def uv_far(fr, row, name, s0, z0):
    """A far tier's storey: tile *name* of *row* from s0 at floor z0."""
    y = L.FAR_Y if row is L.FAR else L.FARG_Y
    return SB.uv_region(fr, (row[name][0], y, 0, 0), s0, z0, L.PPF)


# ====================================================================== walls
def rect(s, z, size):
    w, h = size
    return (s - w / 2.0, s + w / 2.0, z, z + h)


def window_kind(side, storey):
    return {"left": ("win_a", "win_c"), "right": ("win_b", "win_d")}[side][storey % 2]


# (the module along its wall, the side its vent sash is on)
STREET_SIDES = {1: "left", 2: "right", 4: "left", 5: "right", 0: "left"}


def street_windows():
    return [((k - 0.5) * M, STREET_SIDES[k % 6]) for k in range(1, L.MODULES + 1)
            if k not in L.STAIRS]


def yard_runs():
    """The yard wall between towers: (s0, s1, the first module's edge, its
    windows as (s, vent side)), s from the viewer's left, which is +X."""
    cuts = [HX] + [x for a, b in reversed(TOWERS) for x in (b, a)] + [-HX]
    out = []
    for b, a in zip(cuts[::2], cuts[1::2]):
        first = round((HX - b) / M)
        n = int(round((b - a) / M))
        out.append((HX - b, HX - a, first * M,
                    [((first + i + 0.5) * M, ("left", "right", "left")[i]) for i in range(n)]))
    return out


def storey_wall(B, fr, s0, s1, z0, windows, mode, uv):
    """One storey of wall elements from s0 to s1 with its windows."""
    here = [(rect(s, z0 + L.SILL, L.WINDOW), side) for s, side in windows if s0 < s < s1]
    EF.panel(B, fr, s0, s1, z0, z0 + L.STOREY, uv, [r for r, _side in here])
    k = int(round(z0 / L.STOREY))
    for r, side in here:
        EF.item(B, fr, r, REVEAL if mode == "recess" else 0.0,
                region(fr, window_kind(side, k), r[0], r[2]),
                [patch("sill")] + [patch("reveal")] * 3)


def ground_item(B, fr, s, kind, mode):
    size, sill = (L.CLUB, L.CLUB_SILL) if kind == "club" else (L.STORE, L.STORE_SILL)
    r = rect(s, sill, size)
    EF.item(B, fr, r, REVEAL if mode == "recess" else 0.0, region(fr, kind, r[0], r[2]),
            [patch("sill")] + [patch("lobby")] * 3)
    return r


def ground_wall(B, fr, s0, s1, items, mode, doors=()):
    """The board-marked ground storey from s0 to s1, *items* as (s, kind)."""
    holes = [ground_item(B, fr, s, kind, mode) for s, kind in items]
    foot = []
    for s in doors:
        r = rect(s, 0.0, L.ENTRANCE)
        DF.recess(B, fr, r, 0.0, L.LOBBY, region(fr, "entrance", r[0], 0.0),
                  [patch("lobby"), patch("lobby"), patch("lobby_soffit"), patch("lobby")], L.FLOOR)
        foot += [(r[0], 0.0), (r[0], DF.T), (r[0], r[3]), (r[1], r[3]), (r[1], DF.T), (r[1], 0.0)]
    outline = [(s0, 0.0)] + foot + [(s1, 0.0), (s1, L.STOREY), (s0, L.STOREY)]
    if not foot and not holes:
        EF.panel(B, fr, s0, s1, 0.0, L.STOREY, uv_ground(fr))
        return
    EF.fill(B, fr, outline, [SB.rect_poly(r) for r in holes], uv_ground(fr))


def street(B, level):
    fr = InwardFrame((-HX, -HY), (HX, -HY))
    mode = WINDOW_MODE["street"][level]
    doors = [HX + x for x in STAIRS]
    period = 6 * M
    if mode == "far":
        for p in range(3):
            s0, s1 = p * period, min((p + 1) * period, fr.L)
            for z in L.FLOORS:
                EF.panel(B, fr, s0, s1, z, z + L.STOREY, uv_far(fr, L.FAR, "street", s0, z))
            fn = uv_far(fr, L.FARG, "street", s0, 0.0)
            r = rect(doors[p], 0.0, L.ENTRANCE)
            DF.recess(B, fr, r, 0.0, L.LOBBY, region(fr, "entrance", r[0], 0.0),
                      [patch("lobby"), patch("lobby"), patch("lobby_soffit"), patch("lobby")],
                      L.FLOOR)
            EF.fill(B, fr, [(s0, 0.0)] + DF.notch(r) + [(s1, 0.0), (s1, L.STOREY),
                                                        (s0, L.STOREY)], [], fn)
        return
    items = [((k - 0.5) * M, L.GROUND_STREET[(k - 1) % 6 + 1]) for k in range(1, L.MODULES + 1)
             if (k - 1) % 6 + 1 in L.GROUND_STREET]
    ground_wall(B, fr, 0.0, fr.L, items, mode, doors)
    half = L.STRIP_W / 2.0
    cuts = [0.0] + [d + e for d in doors for e in (-half, half)] + [fr.L]
    for z in L.FLOORS:
        for s0, s1 in zip(cuts[::2], cuts[1::2]):
            storey_wall(B, fr, s0, s1, z, street_windows(), mode, uv_wall(fr, z))
    for d in doors:
        s0, s1 = d - half, d + half
        z0, z1 = L.FLOORS[0], L.Z_TOP
        B.face([fr.P(s0, z0), fr.P(s1, z0), fr.P(s1, z0, STRIP_IN), fr.P(s0, z0, STRIP_IN)],
               patch("sill"))
        for s in (s0, s1):
            B.face([fr.P(s, z0), fr.P(s, z1), fr.P(s, z1, STRIP_IN), fr.P(s, z0, STRIP_IN)],
                   patch("strip_side"))
        for z in L.FLOORS:
            fn = region(fr, "strip", s0, z)
            r = rect(d, z + L.STAIR_SILL, L.STAIR_WIN)
            holes = [r] if level == 0 else []
            EF.panel(B, fr, s0, s1, z, z + L.STOREY, fn, holes, STRIP_IN)
            if holes:
                EF.item(B, fr, r, STAIR_IN, fn, [patch("sill")] + [patch("inner")] * 3, STRIP_IN)


def yard(B, level):
    fr = InwardFrame((HX, HY), (-HX, HY))
    mode = WINDOW_MODE["yard"][level]
    for s0, s1, first, windows in yard_runs():
        stores = [(s, "store") for i, (s, _side) in enumerate(windows) if i != 1]
        if mode == "far":
            for z in L.FLOORS:
                EF.panel(B, fr, s0, s1, z, z + L.STOREY,
                         uv_far(fr, L.FAR, "street", first - 3 * M, z))
            EF.panel(B, fr, s0, s1, 0.0, L.STOREY, uv_far(fr, L.FARG, "yard", first, 0.0))
            continue
        ground_wall(B, fr, s0, s1, stores, mode)
        for z in L.FLOORS:
            storey_wall(B, fr, s0, s1, z, windows, mode, uv_wall(fr, z, 1))


def tower_uv(fr, s0, bay):
    """What element_facade.stack() asks of a bay: its UVs by part."""
    flat = {"cheek": "cheek", "floor": "deck", "soffit": "soffit", "rim": "rim",
            "inner": "inner", "ground_cheek": "gcheek"}

    def uv(part, k):
        if part in flat:
            return patch(flat[part])
        if part == "ground_back":
            return region(fr, "under", s0, 0.0)
        zb, zf, _zt = L.BALC.levels(L.FLOORS[k])
        if part == "front":
            return region(fr, "front", s0, zb)
        if part == "back":
            return region(fr, "back_b" if bay == 1 else "back_a", s0, zf)
        x, y, _w, _h = L.REGIONS["well"]
        return lambda co: (x + (fr.s_of(co) - s0) * L.WELL_PPM, y - fr.out_of(co) * L.WELL_PPM)
    return uv


def tower(B, xa, xb, level):
    """Three stacks of balconies between bearing walls that stand on the
    ground, outside the yard wall."""
    front = InwardFrame((xb, YB), (xa, YB))
    for fr in (InwardFrame((xb, HY), (xb, YB)), InwardFrame((xa, YB), (xa, HY))):
        EF.panel(B, fr, 0.0, fr.L, 0.0, L.STOREY, uv_ground(fr, -0.9))
        if level == 3:
            EF.panel(B, fr, 0.0, fr.L, L.STOREY, L.Z_TOP, patch("wall"))
            continue
        for z in L.FLOORS:
            EF.panel(B, fr, 0.0, fr.L, z, z + L.STOREY, uv_wall(fr, z, 0, -0.9))
    head = L.Z_TOP - L.BALC.drop - L.BALC.slab
    if STACK_MODE[level] is None:
        EF.panel(B, front, 0.0, front.L, 0.0, L.STOREY, uv_far(front, L.FARG, "tower", 0.0, 0.0))
        for z in L.FLOORS:
            EF.panel(B, front, 0.0, front.L, z, min(z + L.STOREY, head),
                     uv_far(front, L.FAR, "tower", 0.0, z))
        # the tile's head carries the next front's foot; the top one has a slab
        EF.panel(B, front, 0.0, front.L, head, L.Z_TOP, patch("edge"))
        return
    for k in range(4):
        s = k * (L.BAY_W + L.WALL_T)
        EF.panel(B, front, s, s + L.WALL_T, 0.0, head, patch("edge"))
    EF.panel(B, front, 0.0, front.L, head, L.Z_TOP, patch("edge"))
    for bay in range(3):
        s0 = L.WALL_T + bay * (L.BAY_W + L.WALL_T)
        EF.stack(B, front, s0, s0 + L.BAY_W, L.TOWER_D, L.FLOORS, head, L.BALC,
                 STACK_MODE[level], tower_uv(front, s0, bay), ground=0.0)


def gable(B, fr, level):
    mode = WINDOW_MODE["gable"][level]
    mid = fr.L / 2.0
    EF.panel(B, fr, 0.0, fr.L, 0.0, L.STOREY, uv_ground(fr, mid - M / 2.0))
    for z in L.FLOORS:
        if mode == "far":
            EF.panel(B, fr, 0.0, fr.L, z, z + L.STOREY, uv_far(fr, L.FAR, "gable", 0.0, z))
        else:
            storey_wall(B, fr, 0.0, fr.L, z, [(mid, "left")], mode,
                        uv_wall(fr, z, 2, mid - M / 2.0))


def body(level):
    """The walls and towers as one closed solid; the towers' tops are what
    shows of its lid."""
    B = Builder()
    street(B, level)
    yard(B, level)
    gable(B, InwardFrame((HX, -HY), (HX, HY)), level)
    gable(B, InwardFrame((-HX, HY), (-HX, -HY)), level)
    for xa, xb in TOWERS:
        tower(B, xa, xb, level)
    EF.conform(B)
    SB.close_solid(B, patch("tower_top"))
    return B


# ======================================================================= roof
def roof():
    """The roof slab: a standing-seam edge lapping the elements, its rim, and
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
    cuts = [-iy, -3.0, 0.0, 3.0, iy]
    for a, b in zip(cuts, cuts[1:]):
        base = 3.0 * round((min(a, b) - 0.5) / 3.0) if a > -iy else -6.0
        B.face([(-ix, a, Z_DECK), (ix, a, Z_DECK), (ix, b, Z_DECK), (-ix, b, Z_DECK)],
               lambda co, base=base: ((co.x + 36.0) * GRID.ppu,
                                      L.ROOF_Y0 + (co.y - base) * L.ROOF_PPV))
    B.face([p + (z0,) for p in outer], patch("lobby_soffit"))
    return EF.conform(B)


def plant(x):
    """One machine room over a stair."""
    w, d, h = PLANT
    y0, y1 = PLANT_Y - d / 2.0, PLANT_Y + d / 2.0
    q, (rx, ry, _w, _h) = L.PLANT_PPM, L.REGIONS["plant"]

    def face(co, flip):
        u = (co.x - x + w / 2.0) if not flip else (x + w / 2.0 - co.x)
        return (rx + u * q, ry + max(co.z - Z_DECK, 0.0) * q)
    return SB.box(Builder(), x - w / 2.0, x + w / 2.0, y0, y1, Z_DECK - 0.10, Z_DECK + h,
                  [lambda co: face(co, False), patch("plant_side"),
                   lambda co: face(co, True), patch("plant_side")],
                  patch("plant_top"), patch("blank"))


def vents():
    a, h = VENT
    return [(SB.box(Builder(), x - a, x + a, y - a, y + a, Z_DECK + 0.002, Z_DECK + h,
                    patch("vent"), patch("metal"), patch("blank")), "tmp_vent")
            for x, y in VENTS]


def build_lod(level):
    parts = [(roof(), "tmp_roof")] + [(plant(x), "tmp_plant") for x in STAIRS]
    return EF.assemble(L.ASSET, level, body(level), parts,
                       vents() if level <= VENTS_TO else ())


# ===================================================================== checks
def check_layout():
    p = []
    fr = InwardFrame((-HX, -HY), (HX, -HY))
    wins = [rect(s, L.SILL, L.WINDOW) for s, _side in street_windows()]
    strips = [(HX + x - L.STRIP_W / 2.0, HX + x + L.STRIP_W / 2.0, 0.0, L.STOREY) for x in STAIRS]
    if len(wins) != 14:
        p.append("%d street windows a floor, not 14" % len(wins))
    for r in wins:
        if any(overlap(r, s, 0.3) for s in strips) or r[0] < 0.3 or r[1] > fr.L - 0.3:
            p.append("a street window at %.2f crowds a strip or a corner" % r[0])
    for s0, s1, _first, windows in yard_runs():
        for s, _side in windows:
            if s - L.WINDOW[0] / 2.0 < s0 + 0.3 or s + L.WINDOW[0] / 2.0 > s1 - 0.3:
                p.append("a yard window at %.2f crowds a tower or a corner" % s)
    n = 3 * len(TOWERS) * len(L.FLOORS)
    if n != 54:
        p.append("%d balconies for 54 dwellings" % n)
    for xa, xb in TOWERS:
        if abs(xb - xa - 3 * L.BAY_W - 4 * L.WALL_T) > 1e-6:
            p.append("a tower's bays and walls do not add up to its width")
    if L.ENTRANCE[1] < L.LEAF_H + 0.2 or L.ENTRANCE[1] > L.STOREY - 0.2:
        p.append("an entrance does not fit its storey")
    for x, y in VENTS:
        if any(abs(x - s) < PLANT[0] / 2.0 + 0.5 and abs(y - PLANT_Y) < PLANT[1] / 2.0 + 0.5
               for s in STAIRS):
            p.append("a vent at (%.1f, %.1f) stands in a machine room" % (x, y))
    p += DF.problems(L.FLOOR, "a street door", rect(HX, 0.0, L.ENTRANCE), L.LOBBY)
    return p


def build_all():
    return BUILD.build_all(check_layout, build_lod)


# ====================================================================== facts
def facts():
    """The sidecar's per-asset half, in the build frame. The footprint is the
    walls'; the towers' bearing walls stand outside it. Balcony doors are not
    listed."""
    area = 4.0 * HX * HY
    ids = ("stair_a", "stair_b", "stair_c")       # from the viewer's left
    return {
        "hero": False,
        "dwellings": 9 * len(L.FLOORS),
        "footprint": [(-HX, -HY), (HX, -HY), (HX, HY), (-HX, HY)],
        "storeys": [(z, area) for z in (0.0,) + L.FLOORS],
        "doors": [model_facts.wall_door(ids[i], "entrance", (-HX, -HY), (HX, -HY), HX + x, 0.0,
                                        L.LEAF_W, L.LEAF_H, main=(i == 1))
                  for i, x in enumerate(STAIRS)],
    }


def render_views(out_dir, level=0, res=(1600, 1000)):
    """The working views CLAUDE.md asks for before export, and more at eye
    level; not committed."""
    return SB.render_views(BUILD, out_dir, level, res, figures=((2.2, -7.6), (-8.2, 9.0)), views=(
        SB.AERIAL, SB.AERIAL_REAR,
        SB.look("eye_front", (14.0, -34.0, 1.7), (-4.0, -6.0, 9.0), 26.0),
        SB.look("eye_rear", (-24.0, 34.0, 1.7), (-2.0, 7.0, 9.0), 26.0),
        SB.look("entrance", (5.0, -16.0, 1.7), (0.6, -6.0, 3.0)),
        SB.look("balconies", (-9.0, 26.0, 10.0), (-1.5, 7.0, 9.0)),
        SB.look("roof", (14.0, -20.0, 32.0), (0.0, 0.0, 21.0))))


if __name__ == "__main__":
    BUILD.main(build_all, facts)
