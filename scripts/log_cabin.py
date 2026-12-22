# SPDX-License-Identifier: GPL-3.0-or-later

"""The log walls of the lakeside cottages and their saunas, and the parts that
come with them: the atlas painters, the sheet they are laid out on, and the
closed solids a build.py joins.

An asset keeps what describes it: its sizes and palette in facade_atlas.py,
its massing, elevations and checks in build.py. What log buildings share is
here, in two halves.

The texture half (numpy alone at import; painting needs scipy and Pillow):

    PROFILES        hewn, round and smooth logs: relief, how the face curves
                    to its joints, how far the joints wander, checks, adze
                    facets
    paint_logs()    a band of courses, *course* px each, counted from *y_ref*
    paint_ends()    a crossed corner's upright strip of log ends
    paint_fieldstone()  a base of field stones, periodic in U
    paint_boards()  boards along U: decking with gaps, or a tight ceiling
    paint_window(), paint_door()    a cased opening from its table entry
    paint_concrete(), paint_felt(), paint_gutter(), paint_plank()   the round
                    set's plinth, felt roof, eave with its gutter, and planed
                    timber for posts and rails
    paint_glass(), paint_entrance()   the glass set's openings: a wall of
                    fixed panes on slim mullions, with a glazed leaf or a
                    raked head, and a flush timber door with a side light;
                    furnish() draws the one room behind a wide wall of glass
    Sheet           the atlas layout of one building from its sizes: bands
                    that wrap in U (WALL with V its height from the ground,
                    DECK, TRIM, PINE, ROOF) and shelf-packed regions above
                    them; paint(), export() and run()
    HEWN, ROUND, GLASS_FRONT   the palettes each set's cottage and sauna share;
                    ROUND_FIXED the round set's roof, chimney and deck

The mesh half (inside Blender):

    Kit             walls with their openings, log_run() (a parapet, a tie
                    beam), cross() (a wall's crossed end), beam() (a post, a
                    purlin), corner_stone(), gable_roof(), purlins(),
                    stack(), box(), and tier(), the union and its cleanup;
                    for the round set round_cross() and round_log() (crossed
                    ends and purlins that are round in outline), plank() and
                    rail() (posts and open plank rails), deck_slab(), and
                    eave_porch_body(), gable_porch_body() (room and roof space
                    over a porch, one closed solid); for the glass set
                    corner_board() and round_flue(), with gable_roof(cut=True)
                    for a hood deeper than the ceiling band

    import log_cabin
    SHEET = log_cabin.Sheet("mokki_hewn_log", base=0.41, wall_h=4.55, ...)
    if __name__ == "__main__":
        log_cabin.run(SHEET, HERE)

    K = log_cabin.Kit(L.SHEET)              # in build.py
    K.wall(B, p0, p1, outline, items, "ring")
    obj = K.tier(B, [(K.gable_roof(...), "tmp_roof"), ...], loose, level)

A course is whole pixels (0.1875 m is 12 px) and every wall, corner strip,
parapet and beam takes its V from height, so the courses run round the
corners and meet. U is the position along the wall, so solids that lie in one
plane agree and the cleanup can merge them.
"""

import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import atlas  # noqa: E402
import glazing  # noqa: E402

# relief: metres from joint to face; power: the face's curve across a course
# (2 round, high flat); gap: the dark joint's half width, px; warp: how far
# the joints wander, px; tone: log to log; check: drying cracks; facet: the
# adze's marks, metres; end: the superellipse of a log's end; joint: how dark
# the joint is; ao: how far from it occlusion reaches, px
PROFILES = {
    "hewn": dict(relief=0.026, power=5.0, gap=1.0, warp=0.55, tone=0.20, check=0.42,
                 facet=0.0022, end=7.0),
    "round": dict(relief=0.060, power=2.0, gap=1.3, warp=0.20, tone=0.14, check=0.34,
                  facet=0.0, end=2.0),
    "smooth": dict(relief=0.009, power=16.0, gap=0.25, warp=0.0, tone=0.10, check=0.20,
                   facet=0.0, end=12.0, joint=0.52, ao=1.5),
}

(BLANK, STONE, STONE2, JOINT, LOG, END, ROOF, PINE, DECK, TRIM, CASE, SASH, GLASS, DOOR,
 HANDLE, BRICK, BRICK2, MORTAR, RENDER, CONCRETE, METAL) = range(21)
SURFACE = {
    BLANK: (0.95, 0.0), STONE: (0.88, 0.0), STONE2: (0.88, 0.0), JOINT: (0.96, 0.0),
    LOG: (0.76, 0.0), END: (0.86, 0.0), ROOF: (0.52, 0.0), PINE: (0.70, 0.0),
    DECK: (0.84, 0.0), TRIM: (0.58, 0.0), CASE: (0.62, 0.0), SASH: (0.52, 0.0),
    GLASS: (glazing.ROUGHNESS, 0.0), DOOR: (0.62, 0.0), HANDLE: (0.42, 0.80),
    BRICK: (0.88, 0.0), BRICK2: (0.88, 0.0), MORTAR: (0.94, 0.0), RENDER: (0.90, 0.0),
    CONCRETE: (0.92, 0.0), METAL: (0.46, 0.0),
}
FIXED = {
    BLANK: (48, 46, 44), STONE: (134, 132, 126), STONE2: (143, 132, 121), JOINT: (74, 71, 66),
    ROOF: (87, 85, 82), PINE: (154, 124, 90), DECK: (142, 131, 116), GLASS: glazing.BASE,
    HANDLE: (58, 56, 54), BRICK: (142, 82, 64), BRICK2: (112, 66, 54), MORTAR: (158, 150, 138),
    RENDER: (198, 192, 180), CONCRETE: (150, 148, 142), METAL: (64, 62, 60),
}
PALETTE_IDS = {"log": LOG, "end": END, "trim": TRIM, "case": CASE, "sash": SASH, "door": DOOR}
OPTIONAL_IDS = {"pine": PINE, "roof": ROOF, "deck": DECK, "metal": METAL}
HEWN = {
    # tar and brown stain, white sashes in casings of the walls' own colour
    "tar_brown": {"log": (83, 63, 49), "end": (90, 70, 55), "trim": (203, 197, 183),
                  "case": (93, 72, 56), "sash": (221, 217, 206), "door": (78, 62, 50)},
    # red ochre with white trim
    "red_ochre": {"log": (121, 53, 41), "end": (125, 61, 48), "trim": (220, 216, 205),
                  "case": (218, 214, 203), "sash": (225, 222, 212), "door": (92, 72, 58)},
    # a grey green stain with white trim
    "grey_green": {"log": (110, 115, 101), "end": (118, 123, 108), "trim": (221, 219, 208),
                   "case": (219, 217, 206), "sash": (226, 224, 214), "door": (82, 90, 79)},
}
ROUND = {
    # red brown stain, all trim white
    "red_brown": {"log": (104, 68, 52), "end": (122, 84, 64), "trim": (220, 217, 208),
                  "case": (220, 217, 208), "sash": (225, 223, 215), "door": (206, 203, 193)},
    # a blue black stain, all trim white
    "blue_black": {"log": (56, 64, 71), "end": (70, 78, 84), "trim": (220, 219, 212),
                   "case": (220, 219, 212), "sash": (225, 224, 217), "door": (206, 205, 197)},
    # honey oiled pine, white trim, moss green doors
    "honey": {"log": (162, 122, 82), "end": (176, 138, 98), "trim": (222, 218, 207),
              "case": (222, 218, 207), "sash": (226, 222, 213), "door": (84, 96, 80)},
}
# The glass set: dark frames and sheet on every colour, oiled spruce under the
# roof. A palette may give roof, deck, pine and metal of its own too.
GLASS_FRONT = {
    # black stain, a shade lighter at frames, corners and boards, an oiled door
    "black": {"log": (68, 68, 67), "end": (82, 82, 80), "trim": (80, 80, 79),
              "case": (84, 84, 83), "sash": (86, 86, 85), "door": (143, 113, 85),
              "pine": (173, 142, 110), "roof": (74, 76, 78), "metal": (70, 71, 72)},
    # a warm grey stain, dark frames
    "warm_grey": {"log": (130, 122, 111), "end": (116, 109, 99), "trim": (88, 85, 81),
                  "case": (88, 85, 81), "sash": (84, 82, 79), "door": (84, 82, 79),
                  "pine": (180, 149, 116), "roof": (76, 77, 78), "metal": (72, 72, 71)},
    # oiled pine, dark frames and door
    "natural_pine": {"log": (170, 139, 106), "end": (154, 124, 93), "trim": (88, 85, 81),
                     "case": (88, 85, 81), "sash": (84, 82, 79), "door": (84, 82, 79),
                     "pine": (180, 149, 116), "roof": (76, 77, 78), "metal": (72, 72, 71)},
    # a white grey glaze, dark frames, an oiled door
    "white_grey": {"log": (190, 187, 178), "end": (172, 169, 161), "trim": (92, 92, 90),
                   "case": (92, 92, 90), "sash": (86, 86, 85), "door": (147, 116, 87),
                   "pine": (184, 154, 121), "roof": (76, 78, 80), "metal": (74, 75, 76)},
}
# black felt, a chimney of pale sand-lime brick, brown treated decking
ROUND_FIXED = {ROOF: (57, 57, 58), BRICK: (180, 175, 164), BRICK2: (168, 163, 152),
               MORTAR: (146, 142, 133), DECK: (138, 117, 95), PINE: (164, 134, 98)}


# ============================================================== painters
def paint_logs(c, x0, x1, y0, y1, mid, course, y_ref, profile="hewn", seed=31):
    """Horizontal logs over a rect, *course* px each, counted from *y_ref*,
    where the first one's straight foot lies."""
    p = PROFILES[profile]
    sy, sx, Y, X = c.field(x0, x1, y0, y1)

    def nz(k, su, sv):
        return atlas.noise(c, seed + k, su, sv)[sy, sx]
    q = Y - y_ref
    if p["warp"]:
        q = q + p["warp"] * nz(1, 40.0, 4.0) * np.clip(q / 5.0, 0.0, 1.0)
    k = np.floor(q / course).astype(np.int64)
    t = np.abs(2.0 * (q / course - k) - 1.0)
    d = (1.0 - t) * course / 2.0                    # px to the nearest joint
    face = np.sqrt(np.clip(1.0 - t * t, 0.0, 1.0)) if p["power"] == 2.0 else 1.0 - t ** p["power"]
    lit = atlas.smoothstep(p["gap"] * 0.45, p["gap"] + 1.0, d)
    tone = 1.0 + p["tone"] * (atlas.hash_unit(k, seed) - 0.5)
    tone = tone * (1.0 + 0.045 * nz(2, 70.0, 5.0) + 0.040 * nz(3, 30.0, 0.45))
    crack = atlas.smoothstep(1.7, 2.7, nz(4, 26.0, 0.34)) * (d > 1.6)
    dark = p.get("joint", 0.40)
    c.mid[sy, sx] = mid
    c.shade[sy, sx] = tone * (dark + (1.0 - dark) * lit) * (1.0 - p["check"] * crack)
    c.ao[sy, sx] = 0.45 + 0.55 * np.clip(d / p.get("ao", 2.6), 0.0, 1.0)
    h = p["relief"] * face - 0.004 * crack
    if p["facet"]:
        adze = nz(5, 4.5, 2.2)
        h = h + p["facet"] * adze
        c.shade[sy, sx] *= 1.0 + 0.030 * adze
    c.height[sy, sx] = h


def paint_ends(c, x, y, w, h, mid, course, y_ref, profile="hewn", bleed=4, seed=61):
    """The stacked ends of a corner's crossed logs, *w* px wide, on the same
    courses as the walls: end grain, with dark notches between."""
    n = PROFILES[profile]["end"]
    sy, sx, Y, X = c.field(x - bleed, x + w + bleed, y - bleed, y + h + bleed)
    u = np.clip(np.abs(2.0 * (X - x) / w - 1.0), 0.0, 1.0)
    k = np.floor((Y - y_ref) / course).astype(np.int64)
    v = np.abs(2.0 * ((Y - y_ref) / course - k) - 1.0)
    r = ((u * 0.97) ** n + (v * 1.13) ** n) ** (1.0 / n)
    solid = atlas.smoothstep(1.04, 0.92, r)
    ring = np.sin(9.0 * np.hypot(u, v) + 5.0 * atlas.hash_unit(k, seed))
    grain = atlas.noise(c, seed, 1.0)[sy, sx]
    c.mid[sy, sx] = mid
    c.shade[sy, sx] = (0.34 + 0.66 * solid) * (0.92 + 0.16 * atlas.hash_unit(k, seed + 1)
                                               + 0.05 * ring + 0.04 * grain)
    c.ao[sy, sx] = 0.45 + 0.55 * solid
    c.height[sy, sx] = 0.030 * solid


def paint_fieldstone(c, x0, x1, y0, y1, mids, joint, seed=71, size=(0.34, 0.20)):
    """Rough field stones laid dry with a little mortar, about *size* metres
    each: jittered cells, periodic when the rect spans the canvas."""
    sy, sx, Y, X = c.field(x0, x1, y0, y1)
    nx = max(1, int(round((x1 - x0) / (size[0] * c.ppm))))
    px, py = (x1 - x0) / nx, size[1] * c.ppm
    j0, i0 = np.floor((Y - y0) / py).astype(np.int64), np.floor((X - x0) / px).astype(np.int64)
    asp = px / py                                   # so cells keep their shape
    best = [np.full(Y.shape, 1e9, np.float32) for _ in range(2)]
    pos = [[np.zeros(Y.shape, np.float32) for _ in range(2)] for _ in range(2)]
    who = np.zeros(Y.shape, np.int64)
    for dj in (-1, 0, 1):
        for di in (-2, -1, 0, 1, 2):
            j, i = j0 + dj, i0 + di
            key = (i % nx) * 131 + (j + 7)
            cx = x0 + (i + 0.5 * (j % 2) + 0.5 + 0.62 * (atlas.hash_unit(key, seed) - 0.5)) * px
            cy = y0 + (j + 0.5 + 0.55 * (atlas.hash_unit(key, seed + 1) - 0.5)) * py
            d2 = ((X - cx) / asp) ** 2 + (Y - cy) ** 2
            near, second = d2 < best[0], (d2 >= best[0]) & (d2 < best[1])
            best[1] = np.where(near, best[0], np.where(second, d2, best[1]))
            for a, v in ((0, cx), (1, cy)):
                pos[1][a] = np.where(near, pos[0][a], np.where(second, v, pos[1][a]))
                pos[0][a] = np.where(near, v, pos[0][a])
            best[0] = np.where(near, d2, best[0])
            who = np.where(near, key, who)
    gap = np.hypot((pos[0][0] - pos[1][0]) / asp, pos[0][1] - pos[1][1])
    d = (best[1] - best[0]) / (2.0 * np.maximum(gap, 1e-3))     # px to the border
    d = d + 0.35 * atlas.noise(c, seed + 2, 2.5)[sy, sx]
    dome = 1.0 - (1.0 - np.clip((d - 0.7) / 3.6, 0.0, 1.0)) ** 2
    stone = d > 0.7
    c.mid[sy, sx] = np.where(stone, np.where(atlas.hash_unit(who, seed + 3) < 0.36, mids[1],
                                             mids[0]), joint)
    rough = atlas.noise(c, seed + 4, 1.6)[sy, sx]
    c.shade[sy, sx] = np.where(stone, (0.80 + 0.36 * atlas.hash_unit(who, seed + 5))
                               * (0.88 + 0.12 * dome) * (1.0 + 0.05 * rough), 1.0)
    c.ao[sy, sx] = np.where(stone, 0.66 + 0.34 * dome, 0.55)
    c.height[sy, sx] = np.where(stone, 0.034 * dome + 0.002 * rough, 0.0)


def paint_boards(c, y0, h, mid, pitch, seed, gap, dark, spread, depth, length=256.0):
    """Boards along U, *pitch* px each with a *gap* px joint of shade *dark*,
    cut every *length* px, staggered from row to row."""
    sy, sx, Y, X = c.field(0, c.size, y0 - 2, y0 + h + 2)
    r = np.floor((Y - y0) / pitch).astype(np.int64)
    d = (Y - y0) - r * pitch
    s = X + 97.0 * r
    q = np.floor(s / length).astype(np.int64) % int(c.size / length)
    cut = (d < gap) | ((s % length) < 0.8)
    c.mid[sy, sx] = mid
    c.shade[sy, sx] = np.where(cut, dark, 1.0 - spread / 2.0
                               + spread * atlas.hash_unit(r + 8, q, seed)) * (
        1.0 + 0.045 * atlas.noise(c, seed, 30.0, 0.4)[sy, sx])
    c.ao[sy, sx] = np.where(cut, 0.60, 1.0)
    c.height[sy, sx] = np.where(cut, -depth, 0.0)


def paint_roof(c, y0, h, over, ppm, pitch):
    """Standing-seam sheet, its eave at row *y0* and its ridge *h* rows up,
    then *over* rows of plain sheet: the metal strip a roof kit samples."""
    top = y0 + h
    c.paint(0, c.size, y0 - 4, top + over, ROOF, 1.0, 1.0, height=0.0)
    sy, sx, Y, X = c.field(0, c.size, y0 - 4, top)
    b = np.floor(X / pitch).astype(np.int64)
    u = X - b * pitch
    seam = u < 2.0
    c.shade[sy, sx] = (0.95 + 0.10 * atlas.hash_unit(b, 23)) * np.where(
        seam, 1.10, np.where((u < 3.8) | (u > pitch - 1.4), 0.76, 1.0))
    c.ao[sy, sx] = np.where(seam, 1.0, np.where(u < 3.8, 0.82, 1.0))
    c.height[sy, sx] = np.where(seam, 0.028 * np.clip(np.minimum(u, 2.0 - u) / 0.6, 0, 1), 0.0)
    r0 = top - 0.14 * ppm
    c.paint(0, c.size, r0, top + over, ROOF, 1.03, 1.0, height=0.010)
    c.mul(0, c.size, r0 - 0.9, r0, 0.74, ao=0.76)


def paint_trim(c, y0, h, bleed):
    """The roof's edge, at eaves and gables alike: a light board under the
    sheet's folded drip, with more of the board below it for the mips."""
    k = y0 + h - 2.6
    c.paint(0, c.size, y0 - bleed, k, TRIM, 1.0, 1.0, height=0.0)
    c.mul(0, c.size, y0, y0 + 0.9, 0.86, ao=0.86)
    c.mul(0, c.size, k - 1.0, k, 0.72, ao=0.72)
    c.paint(0, c.size, k, y0 + h + 2, ROOF, 1.0, 1.0, height=0.024)
    sy, sx, _Y, X = c.field(0, c.size, y0 - bleed, k)
    c.shade[sy, sx] *= np.where((X % 256.0) < 0.9, 0.72, 1.0)


def paint_concrete(c, x0, x1, y0, y1, seed=101):
    """A cast plinth: smooth, faintly blotched, pitted here and there."""
    c.paint(x0, x1, y0, y1, CONCRETE, 1.0, 1.0, height=0.0)
    sy, sx, _Y, _X = c.field(x0, x1, y0, y1)
    big = atlas.noise(c, seed, 26.0, 5.0)[sy, sx]
    pit = atlas.smoothstep(1.9, 2.6, atlas.noise(c, seed + 1, 0.8)[sy, sx])
    c.shade[sy, sx] *= (1.0 + 0.045 * big) * (1.0 - 0.18 * pit)
    c.height[sy, sx] = 0.0012 * big - 0.003 * pit


def paint_felt(c, y0, h, over, ppm, sheet=0.90, length=512.0, seed=111):
    """Mineral felt, *sheet* metres to a course from the eave (row *y0*) to
    the ridge, *h* rows up, with a cap sheet over it: each course laps the
    one below, and its ends lap every *length* px."""
    top = y0 + h
    c.paint(0, c.size, y0 - 4, top + over, ROOF, 1.0, 1.0, height=0.0)
    sy, sx, Y, X = c.field(0, c.size, y0 - 4, top)
    pitch = sheet * ppm
    r = np.floor((Y - y0) / pitch).astype(np.int64)
    d = (Y - y0) - r * pitch                        # from this course's lower edge
    s = X + 197.0 * r
    q = np.floor(s / length).astype(np.int64) % int(c.size / length)
    e = s % length
    grain = atlas.noise(c, seed, 0.7)[sy, sx]
    c.shade[sy, sx] = (0.93 + 0.14 * atlas.hash_unit(r + 8, q, seed)) * (1.0 + 0.055 * grain)
    lap = (r > 0) & (d < 1.0)
    under = (d > pitch - 1.3) & (Y < top - 2.0)
    c.shade[sy, sx] *= np.where(under, 0.62, np.where(lap, 1.10, 1.0))
    c.shade[sy, sx] *= np.where((e < 1.0) & ~under, 0.70, 1.0)
    c.ao[sy, sx] = np.where(under, 0.80, 1.0)
    # a sheet lies one thickness up at its lower edge and runs out under the next
    c.height[sy, sx] = 0.007 * np.clip(1.0 - d / pitch, 0.0, 1.0) + 0.0006 * grain
    r0 = top - 0.17 * ppm
    c.paint(0, c.size, r0, top + over, ROOF, 1.06, 1.0, height=0.010)
    c.mul(0, c.size, r0 - 0.9, r0, 0.70, ao=0.76)


def paint_strip(c, y0, y1):
    """Plain dark metal, half round across its rows: what the downpipes and
    the roof kit sample."""
    c.paint(0, c.size, y0 - 3, y1 + 6, METAL, 1.0, 1.0, height=0.0)
    sy, sx, Y, _X = c.field(0, c.size, y0, y1)
    u = np.clip(2.0 * (Y - y0) / (y1 - y0) - 1.0, -1.0, 1.0)
    c.height[sy, sx] = 0.045 * np.sqrt(1.0 - u * u)


def paint_gutter(c, y0, h, bleed, gutter):
    """An eave's edge: the light board, and over it the half-round gutter,
    *gutter* px, on hangers 0.8 m apart."""
    k = y0 + h - gutter
    c.paint(0, c.size, y0 - bleed, k, TRIM, 1.0, 1.0, height=0.0)
    c.mul(0, c.size, y0, y0 + 0.9, 0.86, ao=0.86)
    c.mul(0, c.size, k - 1.6, k, 0.66, ao=0.66)
    c.paint(0, c.size, k, y0 + h + 4, METAL, 1.0, 1.0, height=0.0)
    sy, sx, Y, X = c.field(0, c.size, k, y0 + h + 4)
    u = np.clip(2.0 * (Y - k) / gutter - 1.0, -1.0, 1.0)
    hanger = (X % 51.2) < 1.6
    c.height[sy, sx] = 0.045 * np.sqrt(1.0 - u * u) + np.where(hanger, 0.004, 0.0)
    c.shade[sy, sx] *= np.where(hanger, 0.82, 1.0)


def paint_plank(c, y0, h, bleed):
    """One planed, painted board along U, its arrises eased: a post's face, a
    rail's plank."""
    c.paint(0, c.size, y0 - bleed, y0 + h + bleed, TRIM, 1.0, 1.0, height=0.0)
    sy, sx, Y, X = c.field(0, c.size, y0 - bleed, y0 + h + bleed)
    d = np.minimum(Y - y0, y0 + h - Y)
    c.height[sy, sx] = -0.004 * np.clip(1.0 - d / 1.2, 0.0, 1.0)
    c.shade[sy, sx] *= (1.0 + 0.03 * atlas.noise(c, 121, 40.0, 0.6)[sy, sx]) * np.where(
        d < 0.7, 0.93, 1.0)


def _pane(c, x0, x1, y0, y1):
    c.paint(x0, x1, y0, y1, GLASS, 1.0, 0.9, height=0.0)
    c.mul(x0, x1, y1 - 1.0, y1, 0.84, ao=0.82)


def _casing(c, x, y, spec, mid):
    """The boards round an opening, raised on the logs; returns the opening's
    own rect in pixels."""
    w, h, cs, cb, ct = (v * c.ppm for v in spec)
    x1, y1 = x + w + 2 * cs, y + h + cb + ct
    c.paint(x - 3, x1 + 3, y - 3, y1 + 3, mid, 1.0, 1.0, height=0.024)
    c.bevel(x, x1, y, y1, 0.030, 1.0, base=0.018)
    ox, oy = x + cs, y + cb
    for a in (ox, ox + w):                          # the head runs over the sides
        c.mul(a - (cs if a == ox else 0.0), a + (0.0 if a == ox else cs), oy + h - 0.4,
              oy + h + 0.4, 0.72, ao=0.80)
    if cb:                                          # a sill board
        c.paint(x - 3, x1 + 3, y - 3, oy, mid, 1.05, 1.0, height=0.040)
        c.mul(x, x1, y - 3, y + 0.8, 0.74, ao=0.76)
    return ox, ox + w, oy, oy + h


def paint_window(c, x, y, art):
    """A casement window: *lights* side by side in white sashes, each cut into
    *rows* by thin bars and *cols* by others. A tuple of shares for *lights*
    makes them unequal: a wide fixed light beside a narrow vent."""
    x0, x1, y0, y1 = _casing(c, x, y, art["size"], art.get("case", CASE))
    c.paint(x0, x1, y0, y1, SASH, 0.96, 0.92, height=0.0)
    n = art.get("lights", 1)
    f, g, bar = 0.060 * c.ppm, 0.045 * c.ppm, 0.028 * c.ppm
    if isinstance(n, tuple):
        cuts = [x0 + (x1 - x0) * sum(n[:k]) / sum(n) for k in range(len(n) + 1)]
        n = len(n)
    else:
        lw = (x1 - x0) / n
        cuts = [x0 + k * lw for k in range(n + 1)]
    for k in range(n):
        a, b = cuts[k], cuts[k + 1]
        if k:
            c.mul(a - 0.45, a + 0.45, y0, y1, 0.66, ao=0.75)
        ga, gb = a + (f if k == 0 else g), b - (f if k == n - 1 else g)
        gy0, gy1 = y0 + f * 1.15, y1 - f
        c.lift(ga - 1.6, gb + 1.6, gy0 - 1.6, gy1 + 1.6, 0.010)
        _pane(c, ga, gb, gy0, gy1)
        for r in range(1, art.get("rows", 1)):
            v = gy0 + (gy1 - gy0) * r / art["rows"]
            c.paint(ga, gb, v - bar / 2, v + bar / 2, SASH, 0.98, 0.95, height=0.010)
        for q in range(1, art.get("cols", 1)):
            u = ga + (gb - ga) * q / art["cols"]
            c.paint(u - bar / 2, u + bar / 2, gy0, gy1, SASH, 0.98, 0.95, height=0.010)
    c.mul(x0, x1, y1 - 0.9, y1, 0.78, ao=0.78)
    c.mul(x0, x0 + 0.7, y0, y1, 0.84, ao=0.84)


def paint_door(c, x, y, art):
    """A leaf of upright boards in a cased frame, with a glazed part when the
    table gives one: *glass* = (x0, x1, z0, z1, cols, rows) in metres from the
    leaf's lower left corner."""
    x0, x1, y0, y1 = _casing(c, x, y, art["size"], art.get("case", TRIM))
    c.paint(x0, x1, y0 - 3, y1, DOOR, 1.0, 1.0, height=0.0)
    n = max(1, int(round((x1 - x0) / (0.115 * c.ppm))))
    for k in range(n):
        a, b = x0 + (x1 - x0) * k / n, x0 + (x1 - x0) * (k + 1) / n
        c.mul(a, b, y0 - 3, y1, 0.94 + 0.12 * float(atlas.hash_unit(k, 5)))
        if k:
            c.paint(a - 0.45, a + 0.45, y0 - 3, y1, None, 0.58, 0.7, height=-0.008)
    for a, b in ((x0, x0 + 0.8), (x1 - 0.8, x1)):
        c.mul(a, b, y0, y1, 0.60, ao=0.70)
    c.mul(x0, x1, y1 - 1.0, y1, 0.60, ao=0.70)
    c.paint(x0, x1, y0 - 3, y0 + 1.6, DECK, 0.72, 0.8, height=0.010)      # the threshold
    p = c.ppm
    if art.get("glass"):
        ga, gb, gc, gd, cols, rows = art["glass"]
        ga, gb, gc, gd = x0 + ga * p, x0 + gb * p, y0 + gc * p, y0 + gd * p
        fr = art.get("bead", SASH)
        c.paint(ga - 0.045 * p, gb + 0.045 * p, gc - 0.045 * p, gd + 0.045 * p, fr, 0.98, 1.0,
                height=0.012)
        _pane(c, ga, gb, gc, gd)
        bar = 0.028 * p
        for r in range(1, rows):
            v = gc + (gd - gc) * r / rows
            c.paint(ga, gb, v - bar / 2, v + bar / 2, fr, 0.98, 0.95, height=0.012)
        for q in range(1, cols):
            u = ga + (gb - ga) * q / cols
            c.paint(u - bar / 2, u + bar / 2, gc, gd, fr, 0.98, 0.95, height=0.012)
    hx = x0 + 0.10 * p if art.get("handle", "left") == "left" else x1 - 0.10 * p
    c.paint(hx - 1.0, hx + 1.0, y0 + 0.92 * p, y0 + 1.12 * p, HANDLE, 1.0, height=0.02)
    c.mul(hx - 1.0, hx + 1.0, y0 + 0.92 * p - 1.0, y0 + 0.92 * p, 0.70, ao=0.85)


def paint_glass(c, x, y, art):
    """A wall of fixed glass: panes side by side in the shares of *lights* on
    slim mullions, one sheet from sill to head. *leaf* makes the pane of that
    index a glazed door in a broader frame. *rake* = (left, middle, right)
    gives the head's height over the sill at both ends and in the middle, for
    panes that run up to the rafters."""
    x0, x1, y0, y1 = (x, x + art["size"][0] * c.ppm, y, y + art["size"][1] * c.ppm)
    if any(art["size"][2:]):
        x0, x1, y0, y1 = _casing(c, x, y, art["size"], art.get("case", CASE))
    c.paint(x0 - 3 * (x0 == x), x1 + 3 * (x0 == x), y0 - 3 * (y0 == y), y1 + 3 * (x0 == x),
            SASH, 1.0, 0.94, height=0.012)
    p, share = c.ppm, art["lights"]
    f, g = art.get("frame", 0.060) * p, art.get("mullion", 0.070) * p / 2.0
    cuts = [x0 + (x1 - x0) * sum(share[:k]) / sum(share) for k in range(len(share) + 1)]
    sy, sx, Y, X = c.field(x0, x1, y0, y1)
    head = np.full(X.shape, y1, np.float32)
    if art.get("rake"):
        zl, zm, zr = (v * p for v in art["rake"])
        t = 2.0 * (X - x0) / (x1 - x0)
        head = y0 + np.where(t < 1.0, zl + (zm - zl) * t, zm + (zr - zm) * (t - 1.0))
    pane = np.zeros(X.shape, bool)
    for k in range(len(share)):
        leaf = k == art.get("leaf")
        e = 0.050 * p if leaf else 0.0
        a = cuts[k] + (f if k == 0 else g) + e
        b = cuts[k + 1] - (f if k == len(share) - 1 else g) - e
        foot = y0 + f + 1.4 * e
        pane |= (X > a) & (X < b) & (Y > foot) & (Y < head - 1.1 * f - e)
        if leaf:                                    # its joint, sill and handle
            for u in (a - 0.080 * p, b + 0.080 * p):
                c.mul(u - 0.5, u + 0.5, y0, y1 - f * 0.5, 0.60, ao=0.75)
            c.paint(a - 0.080 * p, b + 0.080 * p, y0 - 3, y0 + 1.4, METAL, 1.0, 0.9, height=0.016)
            hx = a - 0.045 * p
            c.paint(hx - 0.9, hx + 0.9, y0 + 0.80 * p, y0 + 1.25 * p, HANDLE, 1.0, height=0.04)
    c.mid[sy, sx] = np.where(pane, GLASS, c.mid[sy, sx])
    c.shade[sy, sx] = np.where(pane, 1.0, c.shade[sy, sx])
    c.ao[sy, sx] = np.where(pane, 0.90, c.ao[sy, sx])
    c.height[sy, sx] = np.where(pane, 0.0, c.height[sy, sx])


def paint_entrance(c, x, y, art):
    """A flush leaf of narrow upright boards across *leaf* (x0, x1, metres in
    the opening) with a long pull, a full height side light across *light*
    beside it, or with *slot* (x0, x1, z0, z1) a slim light in the leaf."""
    x0, _x1, y0, y1 = _casing(c, x, y, art["size"], art.get("case", CASE))
    p = c.ppm
    c.paint(x0, _x1, y0 - 3, y1, SASH, 1.0, 0.92, height=0.006)
    a, b = (x0 + v * p for v in art["leaf"])
    n = max(1, int(round((b - a) / (0.090 * p))))
    c.paint(a, b, y0 - 3, y1 - 1.5, DOOR, 1.0, 1.0, height=0.0)
    for k in range(n):
        u, v = a + (b - a) * k / n, a + (b - a) * (k + 1) / n
        c.mul(u, v, y0 - 3, y1 - 1.5, 0.93 + 0.14 * float(atlas.hash_unit(k, 7)))
        if k:
            c.paint(u - 0.4, u + 0.4, y0 - 3, y1 - 1.5, None, 0.64, 0.75, height=-0.005)
    for u, v in ((a, a + 0.8), (b - 0.8, b)):
        c.mul(u, v, y0, y1, 0.60, ao=0.70)
    c.mul(a, b, y1 - 2.4, y1 - 1.5, 0.60, ao=0.70)
    c.paint(x0, _x1, y0 - 3, y0 + 1.4, METAL, 1.0, 0.8, height=0.012)         # the threshold
    if art.get("light"):
        u, v = (x0 + q * p for q in art["light"])
        _pane(c, u + 0.05 * p, v - 0.05 * p, y0 + 0.09 * p, y1 - 0.06 * p)
    if art.get("slot"):
        u, v, zb, zt = (q * p for q in art["slot"])
        c.paint(x0 + u - 1.4, x0 + v + 1.4, y0 + zb - 1.4, y0 + zt + 1.4, SASH, 1.0, 1.0,
                height=0.008)
        _pane(c, x0 + u, x0 + v, y0 + zb, y0 + zt)
    hx = a + 0.09 * p if art.get("handle", "left") == "left" else b - 0.09 * p
    c.paint(hx - 0.9, hx + 0.9, y0 + 0.70 * p, y0 + 1.50 * p, HANDLE, 1.0, height=0.04)


def paint_corner(c, x, y, w, h, bleed=9):
    """The upright board over a flush corner's joint, *w* px wide on each
    wall: its arrises eased and a shadow where it meets the logs."""
    c.paint(x - bleed, x + w + bleed, y - bleed, y + h + bleed, END, 1.0, 1.0, height=0.022)
    c.mul(x - bleed, x + 0.9, y - bleed, y + h + bleed, 0.72, ao=0.78)
    c.mul(x + w - 0.9, x + w + bleed, y - bleed, y + h + bleed, 0.72, ao=0.78)


def furnish(img, glass, rect, ppm, room, night=False):
    """What a wide pane shows of the one room behind it, over glazing.rooms()
    or night_rooms(), so that a wall of glass is neither a flat dark field
    nor a row of unrelated rooms. *room* is (x, z, shapes): the region's
    lower left corner in the room's own metres, x along the glass and z from
    the floor, which two regions of one room share, and shapes (x0, x1, z0,
    z1, soft edge, day colour, its share, night gain). *glass* is the glass
    mask; *img* is changed in place and returned."""
    x, y, w, h = rect
    ox, oz, shapes = room
    j, i = slice(int(y), int(math.ceil(y + h))), slice(int(x), int(math.ceil(x + w)))
    Z, X = np.mgrid[j, i].astype(np.float32) + 0.5
    X, Z = ox + (X - x) / ppm, oz + (Z - y) / ppm
    sub = img[j, i]
    m = glass[j, i]
    for x0, x1, z0, z1, soft, rgb, share, gain in shapes:
        k = m[..., None] * np.prod([atlas.smoothstep(-0.5, 0.5, d / soft)
                         for d in (X - x0, x1 - X, Z - z0, z1 - Z)], axis=0)[..., None]
        if night:
            sub *= 1.0 + (gain - 1.0) * k
        else:
            sub += (np.asarray(rgb, np.float32) - sub) * share * k
    np.clip(sub, 0.0, 255.0, out=sub)
    return img


PAINTERS = {"window": paint_window, "door": paint_door, "glass": paint_glass,
            "entrance": paint_entrance}


# ================================================================= sheet
class Sheet:
    """One log building's atlas. Every size is in metres; V of WALL is height
    from the ground, so rows need no second set of numbers.

    base        the stone base's top, where the first log lies
    wall_h      the highest wall the band must cover (a gable's peak)
    course      one log, whole pixels; profile a PROFILES name
    slope       the roof's length from eave edge to ridge, along the slope
    roof_t      the roof edge's upright height
    ceiling, deck   the depth of the porch's ceiling and floor
    openings    name -> dict(kind a PAINTERS name, size (w, h, casing at
                the sides, below, above), and the painter's own keys)
    stack       (width, height, "brick" or "render"); width with its corbel
    log_t       a log's thickness, the corner strip's width
    ends_top    how high the corner strip reaches
    variants    name -> palette (PALETTE_IDS)

    The round set's options, each off by default:
    plinth      the base is a cast plinth, without fieldstone or corner stones
    felt        a felt roof, not seamed sheet
    gutter      the gutter's height, metres: eaves get a band of their own,
                EAVE, and PIPE_STRIP is dark metal for the pipes and the kit
    plank       a planed board's height, metres: the PLANK band

    And the glass set's:
    corner      flush corners: the ends strip is a corner board this wide,
                not log ends
    stack       may be "steel": a black flue, its height (or round, half its
                girth) for a width
    merge       glazing.rooms()'s, so that mullions part one pane from the next
    """
    BLEED = 8.0
    GAP = 12.0

    def __init__(self, name, base, wall_h, slope, roof_t, ceiling, deck, openings, stack,
                 variants, ends_top, course=0.1875, profile="hewn", log_t=0.171875,
                 fixed=None, size=1024, ppm=64.0, roof_ppm=40.0, plinth=False, felt=False,
                 gutter=0.0, plank=0.0, corner=0.0, merge=3):
        self.name, self.base, self.course, self.profile = name, base, course, profile
        self.size, self.ppm, self.roof_ppm, self.log_t = size, ppm, roof_ppm, log_t
        self.roof_t, self.openings, self.stack = roof_t, openings, stack
        self.variants, self.default = variants, next(iter(variants))
        self.corner, self.merge = corner, merge
        self.fixed = dict(FIXED)
        self.fixed.update(fixed or {})
        self.plinth, self.felt, self.gutter = plinth, felt, gutter * ppm
        self.surface = dict(SURFACE)
        if felt:
            self.surface[ROOF] = (0.94, 0.0)
        y = 4.0
        self.WALL_Y0, self.WALL_H = y, wall_h * ppm
        y = math.ceil(y + self.WALL_H) + 10.0
        self.DECK_Y0, self.DECK_H = y, deck * ppm
        y = math.ceil(y + self.DECK_H) + 8.0 + self.BLEED
        self.TRIM_Y0, self.TRIM_H = y, roof_t * ppm
        y = math.ceil(y + self.TRIM_H) + 10.0
        self.EAVE_Y0 = self.TRIM_Y0
        if gutter:                                  # metal over it, then light board again
            y += self.BLEED
            self.EAVE_Y0 = y
            y = math.ceil(y + self.TRIM_H) + 8.0
        self.PLANK_Y0, self.PLANK_H = y, plank * ppm
        if plank:
            y += self.BLEED - 2.0
            self.PLANK_Y0 = y
            y = math.ceil(y + self.PLANK_H) + self.BLEED + 4.0
        self.PINE_Y0, self.PINE_H = y, ceiling * ppm
        y = math.ceil(y + self.PINE_H) + 12.0
        self.ROOF_Y0, self.ROOF_H, self.OVER = y, slope * roof_ppm, 22.0
        y = y + self.ROOF_H
        self.PIPE_STRIP = (y + 6.0, y + 16.0)       # plain sheet over the ridge
        self.top = math.ceil(y + self.OVER)
        self.regions = {}
        self._pack(ends_top)

    # ------------------------------------------------------------- layout
    def _pack(self, ends_top):
        p = self.ppm
        todo = []
        for n, art in self.openings.items():
            w, h, cs, cb, ct = art["size"]
            todo.append((n, (w + 2 * cs) * p, (h + cb + ct) * p))
        todo.append(("stack", self.stack[0] * p, self.stack[1] * p))
        self.ends_z0 = self.base
        todo.append(("ends", (self.corner or self.log_t) * p, (ends_top - self.base) * p))
        todo += [] if self.plinth else [("block", 40.0, 28.0)]
        todo += [("slab", 96.0, 32.0)]
        todo += [(n, 10.0, 10.0) for n in ("blank", "soot", "rim", "tread", "reveal", "cap")]
        todo += [("white", 10.0, 10.0)] if self.PLANK_H else []
        shelves = []                                # [x, y, height]
        y = self.top + self.GAP
        for n, w, h in sorted(todo, key=lambda t: -t[2]):
            own = 8.0 if n == "ends" else 0.0       # dark and narrow: more of its own bleed
            for s in shelves:
                if s[0] + w + 2 * own + 6 <= self.size and h <= s[2]:
                    break
            else:
                s = [8.0, y, h]
                shelves.append(s)
                y = math.ceil(y + h) + self.GAP
            self.regions[n] = (s[0] + own, s[1], w, h)
            s[0] = math.ceil(s[0] + w + 2 * own) + self.GAP
        bad = atlas.region_problems(self.regions, self.size, bands_top=self.top)
        if bad:
            raise ValueError("%s: atlas layout: %s" % (self.name, "; ".join(bad)))

    def bands(self):
        more = {}
        if self.gutter:
            more["EAVE"] = ((self.EAVE_Y0 - 2, self.EAVE_Y0 + self.TRIM_H + 2), {TRIM, METAL})
        if self.PLANK_H:
            more["PLANK"] = ((self.PLANK_Y0 - 2, self.PLANK_Y0 + self.PLANK_H + 2), {TRIM})
        return {
            "WALL": ((0, self.WALL_Y0 + self.WALL_H + 2),
                     {CONCRETE, LOG} if self.plinth else {STONE, STONE2, JOINT, LOG}),
            "DECK": ((self.DECK_Y0 - 2, self.DECK_Y0 + self.DECK_H + 2), {DECK}),
            "TRIM": ((self.TRIM_Y0 - self.BLEED, self.TRIM_Y0 + self.TRIM_H + 2), {TRIM, ROOF}),
            "PINE": ((self.PINE_Y0 - 2, self.PINE_Y0 + self.PINE_H + 2), {PINE}),
            "ROOF": ((self.ROOF_Y0 - 4, self.top), {ROOF, METAL} if self.gutter else {ROOF}),
            **more}

    # ----------------------------------------------------------- painting
    def paint(self, ss=atlas.SS):
        """Ids, shade, AO and height once; colour comes later, per variant."""
        import brickwork
        import weathering
        c = atlas.Canvas(self.size, ss, self.ppm)
        p, n = self.ppm, self.size
        yb = self.WALL_Y0 + self.base * p
        paint_logs(c, 0, n, yb, self.WALL_Y0 + self.WALL_H + 5, LOG, self.course * p, yb,
                   self.profile)
        if self.plinth:
            paint_concrete(c, 0, n, 0, yb)
        else:
            paint_fieldstone(c, 0, n, 0, yb, (STONE, STONE2), JOINT)
        c.mul(0, n, yb - 2.2, yb, 0.66, ao=0.66)            # under the sill log
        paint_boards(c, self.DECK_Y0, self.DECK_H, DECK, 0.125 * p, 9, 0.9, 0.45, 0.20, 0.006)
        paint_boards(c, self.PINE_Y0, self.PINE_H, PINE, 0.095 * p, 19, 0.7, 0.66, 0.18, 0.004)
        paint_trim(c, self.TRIM_Y0, self.TRIM_H, self.BLEED)
        if self.gutter:
            paint_gutter(c, self.EAVE_Y0, self.TRIM_H, self.BLEED, self.gutter)
        if self.PLANK_H:
            paint_plank(c, self.PLANK_Y0, self.PLANK_H, self.BLEED)
        if self.felt:
            paint_felt(c, self.ROOF_Y0, self.ROOF_H, self.OVER, self.roof_ppm)
        else:
            paint_roof(c, self.ROOF_Y0, self.ROOF_H, self.OVER, self.roof_ppm, n / 28.0)
        if self.gutter:
            paint_strip(c, *self.PIPE_STRIP)
        for name, art in self.openings.items():
            x, y, _w, _h = self.regions[name]
            PAINTERS[art["kind"]](c, x, y, art)
        x, y, w, h = self.regions["ends"]
        if self.corner:
            paint_corner(c, x, y, w, h)
        else:
            paint_ends(c, x, y, w, h, END, self.course * p, y, self.profile, bleed=10)
        if not self.plinth:
            x, y, w, h = self.regions["block"]
            paint_fieldstone(c, x - 5, x + w + 5, y - 5, y + h + 5, (STONE, STONE2), JOINT,
                             seed=88, size=(0.60, 0.62))
            c.mul(x - 5, x + w + 5, y - 5, y + h + 5, 0.84)  # as dark as a course of stones
        x, y, w, h = self.regions["stack"]
        if self.stack[2] == "brick":
            brickwork.paint(c, x - 4, x + w + 4, y - 4, y + h + 4, (BRICK, BRICK2, MORTAR),
                            tone_courses=48, seed=5, y_ref=y + h, arris=0.003)
        elif self.stack[2] == "steel":              # a socket joint and a collar
            c.paint(x - 4, x + w + 4, y - 4, y + h + 4, METAL, 1.0, 1.0, height=0.0)
            for v in (y + h - 3.0, y + h - 0.62 * p):
                c.paint(x - 4, x + w + 4, v, v + 3.0, None, 1.10, 1.0, height=0.012)
                c.mul(x - 4, x + w + 4, v - 1.0, v, 0.72, ao=0.78)
        else:
            c.paint(x - 4, x + w + 4, y - 4, y + h + 4, RENDER, 1.0, 1.0, height=0.0)
            sy, sx, _Y, _X = c.field(x - 4, x + w + 4, y - 4, y + h + 4)
            c.shade[sy, sx] *= 1.0 + 0.04 * atlas.noise(c, 91, 5.0)[sy, sx]
            c.height[sy, sx] = 0.0015 * atlas.noise(c, 92, 1.2)[sy, sx]
        x, y, w, h = self.regions["slab"]
        c.paint(x - 4, x + w + 4, y - 4, y + h + 4, CONCRETE if self.plinth else STONE, 1.05, 1.0,
                height=0.0)
        sy, sx, _Y, _X = c.field(x - 4, x + w + 4, y - 4, y + h + 4)
        worn = atlas.noise(c, 93, 9.0)[sy, sx]
        c.shade[sy, sx] *= 1.0 + 0.05 * worn + 0.04 * atlas.noise(c, 94, 1.2)[sy, sx]
        c.height[sy, sx] = 0.004 * worn
        atlas.paint_patches(c, self.regions, {
            "blank": (BLANK, 1.0, 0.5), "soot": (BLANK, 0.42, 0.35),
            "rim": ({"brick": BRICK2, "steel": METAL}.get(self.stack[2], RENDER), 0.92, 1.0),
            "tread": (DECK, 0.86, 0.90), "reveal": (SASH, 0.86, 0.80), "cap": (LOG, 1.16, 1.0),
            **({"white": (TRIM, 1.0, 1.0)} if self.PLANK_H else {})})
        c.check_bands(self.bands())
        c.shade *= 1.0 + 0.020 * atlas.noise(c, 3, 40.0)
        steel = (METAL if self.felt else ROOF, HANDLE) + ((METAL,) if self.corner else ())
        self._weather(weathering.Weather(c, clean=(GLASS,), steel=steel), yb)
        c.pad()
        return c

    def _weather(self, w, yb):
        """Moderate, a cottage looked after for sixty summers: the stones and
        the sill log take the splash, the roof its runs, the deck its wear."""
        p, n = self.ppm, self.size
        w.grime(0.025)
        w.fade((LOG, END, TRIM, CASE, SASH, DOOR), amount=0.09, base=0.02)
        w.wash((LOG,), amount=0.018)
        w.plinth(0, n, self.WALL_Y0, yb, (STONE, STONE2, JOINT, CONCRETE))
        w.splash(0, n, yb, yb + 0.8 * p, (LOG,), amount=0.12, specks=0.10)
        w.roof(0, n, self.ROOF_Y0, self.ROOF_H, self.ROOF_H / self.roof_ppm, (ROOF,))
        w.add("D", 0, n, self.DECK_Y0 - 2, self.DECK_Y0 + self.DECK_H + 2,
              lambda Y, X, nz: 0.06 + 0.14 * nz("blotch"), (DECK,))
        w.add("D", 0, n, self.TRIM_Y0 - self.BLEED, self.TRIM_Y0 + self.TRIM_H,
              lambda Y, X, nz: 0.05 * nz("blotch") + 0.03, (TRIM,))
        for y0, h in ((self.EAVE_Y0, self.TRIM_H), (self.PLANK_Y0, self.PLANK_H)):
            if h and y0 != self.TRIM_Y0:
                w.add("D", 0, n, y0 - self.BLEED, y0 + h + 2,
                      lambda Y, X, nz: 0.07 * nz("blotch") + 0.03, (TRIM,))
        x, y, sw, sh = self.regions["stack"]
        w.add("D", x - 4, x + sw + 4, y + sh - 0.35 * p, y + sh + 4,
              lambda Y, X, nz: 0.30 * atlas.smoothstep(y + sh - 0.35 * p, y + sh, Y))
        for name in ("slab",) if self.plinth else ("block", "slab"):
            x, y, bw, bh = self.regions[name]
            w.add("D", x - 5, x + bw + 5, y - 5, y + bh + 5,
                  lambda Y, X, nz: 0.06 + 0.14 * nz("blotch"))

    def lut(self, variant):
        t = np.zeros((256, 3), np.float32)
        for i, col in self.fixed.items():
            t[i] = col
        for key, i in PALETTE_IDS.items():
            t[i] = self.variants[variant][key]
        for key, i in OPTIONAL_IDS.items():
            t[i] = self.variants[variant].get(key, t[i])
        return t

    def _rooms(self, img, glass, night=False):
        for name, art in self.openings.items():
            if art.get("room"):
                furnish(img, glass, self.regions[name], self.ppm, art["room"], night)
        return img

    def export(self, out_dir, ss=atlas.SS):
        """Every map into *out_dir*; returns the files written."""
        c = self.paint(ss)
        cav = atlas.cavity(c, radius_px=1.5, depth_m=0.014)
        c.weather.dust(cav, (STONE, STONE2), amount=0.10)
        os.makedirs(out_dir, exist_ok=True)
        path = os.path.join(out_dir, self.name)
        glass = atlas.coverage(c, GLASS)
        rough = 0.03 * atlas.noise(c, 13, 20.0)
        out = [atlas.save(atlas.orm(c, self.surface, rough, 0.5 * cav), path + "_orm.png"),
               atlas.save(atlas.normal_map(c, flat_ids=(GLASS,)), path + "_normal.png"),
               atlas.save(self._rooms(glazing.night_rooms(glass > 0, atlas.emission(c, GLASS)),
                                      glass > 0, True), path + "_emission.png")]
        for v in self.variants:
            rgb = glazing.rooms(glass >= 0.5, atlas.albedo(c, self.lut(v), grime=0.20 * cav),
                                merge=self.merge)
            self._rooms(rgb, glass >= 0.5)
            out.append(atlas.save(rgb, "%s_albedo_%s.png" % (path, v)))
        return out


def run(sheet, here):
    """A facade_atlas.py's command line: `export` writes every map."""
    if sys.argv[1:] == ["export"]:
        for f in sheet.export(os.path.join(here, "export")):
            print(f)
    else:
        print("usage: python3 facade_atlas.py export")


# ================================================================== mesh
class Kit:
    """The closed solids of one log building, mapped onto its Sheet. Runs
    inside Blender only. Walls are walked counter-clockwise seen from above,
    outward on the right, as shell_build's frames are."""
    DEPTH = {"window": 0.08, "door": 0.10, "glass": 0.12, "entrance": 0.12}
    CROSS = 0.20                # a crossed log's end past the wall it crosses

    def __init__(self, sheet):
        import asset_build
        import shell_build
        self.S, self.SB, self.AB = sheet, shell_build, asset_build
        self.ppm = sheet.ppm

    def builder(self):
        return self.SB.Builder(self.S.size)

    # ---------------------------------------------------------------- UVs
    def patch(self, name):
        return self.SB.uv_patch(self.S.regions[name])

    def uv_logs(self, fr):
        """Courses by height, U by position along the wall's direction, with
        a shift per direction so that no two walls show the same logs."""
        t, p, y0 = fr.t, self.ppm, self.S.WALL_Y0
        off = 32.0 + 3.7 * round(t.x + 2.0 * t.y)
        return lambda co: ((co.x * t.x + co.y * t.y + off) * p, y0 + co.z * p)

    def uv_ends(self, fr):
        x, y, w, _h = self.S.regions["ends"]
        z0, p = self.S.ends_z0, self.ppm
        return lambda co: (x + fr.s_of(co) / fr.L * w, y + (co.z - z0) * p)

    def uv_length(self, along, across, origin, course=5):
        """One log laid along *along*, its width *across* centred on a course
        of the wall band: for a post, a purlin, a rail."""
        s = self.S
        yc = s.WALL_Y0 + (s.base + (course + 0.5) * s.course) * self.ppm
        return lambda co: ((co - origin).dot(along) * self.ppm + 77.0 * course,
                           yc + (co - origin).dot(across) * self.ppm * 0.94)

    def uv_band(self, y0, along, across, zero, sign=1.0):
        """A board band, U along the build frame's *along* axis and V from
        *zero* on its *across* axis."""
        p = self.ppm
        return lambda co: ((getattr(co, along) + 32.0) * p,
                           y0 + (getattr(co, across) - zero) * sign * p)

    # -------------------------------------------------------------- walls
    def rects(self, name, s, z):
        return self.SB.item_rects(self.S.openings[name]["size"], s, z)

    def opening(self, B, fr, name, s, z, mode):
        """An opening centred on *s* with its sill at *z*; returns the outline
        its wall gives up. "ring": casing on the wall, the leaf or sash set
        back inside it; "flush": one flat face."""
        rect_poly = self.SB.rect_poly
        (ol, orr, ob, ot), (il, ir, ib, it) = self.rects(name, s, z)
        fn = self.SB.uv_region(fr, self.S.regions[name], ol, ob, self.ppm)
        o, i = rect_poly((ol, orr, ob, ot)), rect_poly((il, ir, ib, it))
        art = self.S.openings[name]
        kind = art["kind"]
        if not any(art["size"][2:]):                # glass from edge to edge, no casing
            if art.get("rake"):
                zl, zm, zr = art["rake"]
                o = [(ol, ob), (orr, ob), (orr, ob + zr), ((ol + orr) / 2.0, ob + zm),
                     (ol, ob + zl)]
            if mode == "flush":
                B.face([fr.P(*q) for q in o], fn)
            else:
                rev = self.patch("reveal")
                self.SB.recess(B, fr, o, 0.0, self.DEPTH[kind], fn, [rev] * len(o))
            return o
        if mode == "flush":
            B.face([fr.P(*q) for q in o], fn)
            return o
        for k in range(4):
            B.face([fr.P(*o[k]), fr.P(*o[(k + 1) % 4]), fr.P(*i[(k + 1) % 4]), fr.P(*i[k])], fn)
        rev = self.patch("reveal")
        self.SB.recess(B, fr, i, 0.0, self.DEPTH[kind], fn,
                       [self.patch("tread") if kind in ("door", "entrance") else rev, rev, rev,
                        rev])
        if ob == ib:
            return [(ol, ob), (il, ib), (ir, ib), (orr, ob), (orr, ot), (ol, ot)]
        return o

    def painted_ends(self, B, fr, s, z1):
        """A crossed inner wall's ends as a flat strip centred on *s*, from
        the first log up to *z1*: a far tier's round_cross()."""
        t, z0 = self.S.log_t, self.S.ends_z0
        o = self.SB.rect_poly((s - t / 2.0, s + t / 2.0, z0, z1))
        B.face([fr.P(*q) for q in o],
               self.SB.uv_region(fr, self.S.regions["ends"], s - t / 2.0, z0, self.ppm))
        return o

    def wall(self, B, p0, p1, outline, items=(), mode="ring"):
        """One wall face of a body: *outline* in (s, z), *items* (name, s, z),
        "ends" among them for painted_ends() up to z."""
        fr = self.SB.InwardFrame(p0, p1)
        holes = [self.painted_ends(B, fr, *i[1:]) if i[0] == "ends"
                 else self.opening(B, fr, *i, mode) for i in items]
        self.SB.fill_region(B, fr, outline, holes, self.uv_logs(fr))
        return fr

    def corner_board(self, B, fr, at, z0, z1, breaks=()):
        """A flush corner's board on one wall, at its start (*at* 0) or its
        end (1), from the first log up to *z1*, its height at the lower and
        at the higher s of its two edges. *breaks* are heights where the
        wall beside it changes; the outline to give the wall back is
        [(s, z), ...] up the board's inner edge."""
        w, W = self.S.corner, fr.L
        a, b = (0.0, w) if at == 0 else (W - w, W)
        s = b if at == 0 else a
        inner = [(s, z) for z in (z0,) + tuple(breaks) + (z1[1] if at == 0 else z1[0],)]
        o = ([(a, z0)] + inner + [(a, z1[0])]) if at == 0 else (
            [(b, z0), (b, z1[1])] + inner[::-1])
        B.face([fr.P(*q) for q in o],
               self.SB.uv_region(fr, self.S.regions["ends"], a, self.S.ends_z0, self.ppm))
        return inner

    # --------------------------------------------------------------- logs
    def log_run(self, p0, p1, z0, z1, ext=(0.0, 0.0), ends=(True, True), top="cap",
                bottom="blank", thick=None):
        """Logs one thick from *p0* to *p1* on the wall plane between them,
        *ext* metres longer at each end, where *ends* shows their end grain: a
        parapet, a beam, or the crossed end of a wall."""
        t = self.S.log_t if thick is None else thick
        fr = self.SB.Frame(p0, p1)
        a, b = -ext[0], fr.L + ext[1]
        ring = [fr.P(a, 0.0)[:2], fr.P(b, 0.0)[:2], fr.P(b, 0.0, -t)[:2], fr.P(a, 0.0, -t)[:2]]
        fns = [self.uv_ends(self.SB.Frame(p, q)) if k in (1, 3) and ends[k == 1]
               else self.uv_logs(self.SB.Frame(p, q))
               for k, (p, q) in enumerate(self.SB.edges(ring))]
        return self.SB.prism(self.builder(), ring, z0, z1, fns, self.patch(top),
                             self.patch(bottom))

    def cross(self, p0, p1, at, z0, z1, grain=True):
        """The end of wall *p0*-*p1* run past its corner: *at* 0 its start, 1
        its end. It overlaps its own wall by 0.1 m for the union. Without
        *grain* its end samples the wall band like its sides, so one that
        runs to the ground keeps the stones' line."""
        fr = self.SB.Frame(p0, p1)
        s0, s1 = (0.0, 0.1) if at == 0 else (fr.L - 0.1, fr.L)
        ext = (self.CROSS, 0.0) if at == 0 else (0.0, self.CROSS)
        return self.log_run(fr.xy(s0), fr.xy(s1), z0, z1, ext,
                            (grain and at == 0, grain and at == 1))

    def beam(self, lo, hi, axis, course=3):
        """A squared log filling the box *lo*..*hi*, its grain along *axis*
        (0, 1, 2): a post, a purlin."""
        from mathutils import Vector
        lo, hi = Vector(lo), Vector(hi)
        mid = (lo + hi) / 2.0
        ax = [Vector((1.0, 0.0, 0.0)), Vector((0.0, 1.0, 0.0)), Vector((0.0, 0.0, 1.0))]
        x, y, w, _h = self.S.regions["ends"]
        ey = y + (4 + 0.5) * self.S.course * self.ppm

        def fn(n):
            if n == axis:
                a, b = [k for k in range(3) if k != axis]
                sa, sb = hi[a] - lo[a], hi[b] - lo[b]
                return lambda co: (x + w / 2 + (co[a] - mid[a]) / sa * w * 0.94,
                                   ey + (co[b] - mid[b]) / sb * self.S.course * self.ppm * 0.9)
            across = next(k for k in range(3) if k not in (n, axis))
            return self.uv_length(ax[axis], ax[across], mid, course + n)
        side = [fn(1), fn(0), fn(1), fn(0)]
        return self.SB.box(self.builder(), lo.x, hi.x, lo.y, hi.y, lo.z, hi.z, side, fn(2), fn(2))

    def round_cross(self, p0, p1, at, z0, z1, notch=0.045, steps=(-0.56, 0.56, 1.0)):
        """cross() with every log round in outline: the stack of ends is as
        wide as a log at each course's middle and *notch* narrower on both
        sides at the joints. *z0* lies on a joint; *steps* are the outline's
        points up a course, -1 to 1."""
        fr, t, c = self.SB.Frame(p0, p1), self.S.log_t, self.S.course
        s0, s1 = (-self.CROSS, 0.1) if at == 0 else (fr.L - 0.1, fr.L + self.CROSS)
        zs, k = [(z0, 1.0)], 0
        while zs[-1][0] < z1 - 1e-6:
            for u in steps:
                z, a = z0 + (k + 0.5 + u / 2.0) * c, abs(u)
                if z > z1 - 0.01:
                    z = z1
                zs.append((z, a))
                if z == z1:
                    break
            k += 1
        cut = [(z, notch * (1.0 - math.sqrt(max(0.0, 1.0 - a * a)))) for z, a in zs]
        B, side = self.builder(), self.uv_logs(fr)
        back = self.uv_logs(self.SB.Frame(p1, p0))
        for (za, da), (zb, db) in zip(cut, cut[1:]):
            B.face([fr.P(s0, za, -da), fr.P(s1, za, -da), fr.P(s1, zb, -db), fr.P(s0, zb, -db)],
                   side)
            B.face([fr.P(s1, za, da - t), fr.P(s0, za, da - t), fr.P(s0, zb, db - t),
                    fr.P(s1, zb, db - t)], back)
        for s, g in ((s0, -1), (s1, 1)):
            f = self.SB.Frame(fr.P(s, 0.0, -t)[:2], fr.P(s, 0.0)[:2]) if g > 0 else \
                self.SB.Frame(fr.P(s, 0.0)[:2], fr.P(s, 0.0, -t)[:2])
            fn = self.uv_ends(f)
            # one flat piece per slice: a many-sided face with notches is
            # what a union repairs badly
            for (za, da), (zb, db) in zip(cut, cut[1:]):
                q = [fr.P(s, za, da - t), fr.P(s, za, -da), fr.P(s, zb, -db), fr.P(s, zb, db - t)]
                B.face(q if g > 0 else q[::-1], fn)
        for z, d, up in (cut[0] + (False,), cut[-1] + (True,)):
            q = [fr.P(s0, z, -d), fr.P(s1, z, -d), fr.P(s1, z, d - t), fr.P(s0, z, d - t)]
            B.face(q if up else q[::-1], self.patch("cap" if up else "blank"))
        return B

    def round_log(self, centre, r, a0, a1, axis, sides):
        """A round log from *a0* to *a1* along "x" or "y"; *centre* its other
        two coordinates, (y, z) or (x, z)."""
        B = self.builder()
        x, y, w, _h = self.S.regions["ends"]
        ey = y + 4.5 * self.S.course * self.ppm
        ring = self.SB.circle(centre[0], centre[1], r, sides)

        def P(a, q):
            return (a, q[0], q[1]) if axis == "x" else (q[0], a, q[1])

        def end(co):
            u = (co.y if axis == "x" else co.x) - centre[0]
            return (x + w / 2 + u / r * w * 0.43, ey + (co.z - centre[1]) / r * w * 0.43)
        flip = axis == "y"
        for p, q in self.SB.edges(ring):
            f = [P(a0, p), P(a0, q), P(a1, q), P(a1, p)]
            B.face(f if flip else f[::-1], self.patch("cap"))
        lo, hi = [P(a0, q) for q in ring], [P(a1, q) for q in ring]
        B.face(lo if flip else lo[::-1], end)
        B.face(hi[::-1] if flip else hi, end)
        return B

    # ------------------------------------------------------------- planks
    def plank(self, lo, hi, axis):
        """A planed board filling the box *lo*..*hi*, painted as the trim, its
        length along *axis* (0, 1, 2): a post, a rail's plank."""
        s, k = self.S, 0.94

        def fn(n):
            if n == axis:
                return self.patch("white")
            b = next(i for i in range(3) if i not in (n, axis))
            return lambda co: ((co[axis] + 32.0 + 1.7 * n) * self.ppm, s.PLANK_Y0 + s.PLANK_H * (
                0.5 + k * ((co[b] - lo[b]) / (hi[b] - lo[b]) - 0.5)))
        return self.SB.box(self.builder(), lo[0], hi[0], lo[1], hi[1], lo[2], hi[2],
                           [fn(1), fn(0), fn(1), fn(0)], fn(2), fn(2))

    def rail(self, p0, p1, heights, high=0.115, thick=0.035, clear=0.004, lean=False):
        """An open rail of planks from *p0* to *p1* (plan, an axis-parallel
        run between two posts), a plank's foot at each of *heights*, as solids
        that stop *clear* of the posts: for tier()'s loose. *lean* planks are
        three-sided, 8 triangles each."""
        ax = 0 if abs(p1[0] - p0[0]) > abs(p1[1] - p0[1]) else 1
        a, b = sorted((p0[ax], p1[ax]))
        m, out = p0[1 - ax], []
        for z in heights:
            lo, hi = [0.0, 0.0, z], [0.0, 0.0, z + high]
            lo[ax], hi[ax] = a + clear, b - clear
            lo[1 - ax], hi[1 - ax] = m - thick / 2.0, m + thick / 2.0
            out.append(((self._wedge if lean else self.plank)(lo, hi, ax), "tmp_rail"))
        return out

    def _wedge(self, lo, hi, ax):
        """plank() along x or y with one back edge in place of its thin faces."""
        s, B, o = self.S, self.builder(), 1 - ax
        m, zm = (lo[o] + hi[o]) / 2.0, (lo[2] + hi[2]) / 2.0
        q = [(lo[o], lo[2]), (hi[o], zm), (lo[o], hi[2])]
        if ax == 0:                     # the upright face outward, away from the room
            q = [(2 * m - a, z) for a, z in q]

        def P(t, w):
            return (t, w[0], w[1]) if ax == 0 else (w[0], t, w[1])

        def fn(co):
            return ((co[ax] + 32.0) * self.ppm, s.PLANK_Y0 + s.PLANK_H * (
                0.5 + 0.94 * ((co.z - lo[2]) / (hi[2] - lo[2]) - 0.5)))
        a, b, white = lo[ax], hi[ax], self.patch("white")
        for w, v in self.SB.edges(q):
            B.face([P(a, w), P(b, w), P(b, v), P(a, v)], fn)
        B.face([P(a, w) for w in q], white)
        B.face([P(b, w) for w in reversed(q)], white)
        import bmesh
        bmesh.ops.recalc_face_normals(B.bm, faces=B.bm.faces[:])
        return B

    def deck_slab(self, x0, x1, y0, y1, z0, z1, sign=1.0, back=0.10, coarse=False):
        """A boarded floor over a dark hollow: a slab *z0*..*z1*, its boards
        along x counted from *y0* (or from *y1*, *sign* -1), and the closed
        ground under it, down to grade, set back 0.10 m, at *y0* by *back*,
        negative to run on under the floor beside it. The top is cut into
        strips the DECK band covers. Returns both solids; *coarse* gives one,
        its top uncut and the dark flush under its edge."""
        S, p = self.S, self.ppm
        n = 1 if coarse else int(math.ceil((y1 - y0) / (S.DECK_H / p) - 1e-6))
        cuts = [y0 + (y1 - y0) * k / n for k in range(n + 1)]
        B = self.builder()

        def edge(co):
            return ((co.x + co.y + 32.0) * p, S.DECK_Y0 + 8.4 + (co.z - z0) / (z1 - z0) * 7.4)
        left, right = [(x0, y) for y in cuts], [(x1, y) for y in cuts]
        ring = right + left[::-1]
        for a, b in self.SB.edges(ring):
            B.face([a + (z0,), b + (z0,), b + (z1,), a + (z1,)], edge)
        for k in range(n):
            a, b = cuts[k], cuts[k + 1]
            z = a if sign > 0 else b
            fn = self.uv_band(S.DECK_Y0, "x", "y", z, sign)
            if coarse:                              # squeezed into the band
                q = min(1.0, S.DECK_H / p / (b - a))
                fn = lambda co, z=z, q=q: ((co.x + 32.0) * p,
                                           S.DECK_Y0 + (co.y - z) * sign * q * p)
            B.face([(x0, a, z1), (x1, a, z1), (x1, b, z1), (x0, b, z1)],
                   lambda co, k=k, fn=fn: (fn(co)[0] + 331.0 * k, fn(co)[1]))
        blank, d = self.patch("blank"), 0.10
        if coarse:
            for a, b in self.SB.edges(ring):
                B.face([a + (0.0,), b + (0.0,), b + (z0,), a + (z0,)], blank)
            B.face([q + (0.0,) for q in ring[::-1]], blank)
            return [B]
        B.face([q + (z0,) for q in ring[::-1]], blank)
        return [B, self.SB.box(self.builder(), x0 + d, x1 - d, y0 + back, y1 - d, 0.0, z0 + 0.02,
                               blank, blank, blank)]

    # ------------------------------------------------------------- bodies
    def _ceiling(self, y0, y1):
        """The breaks that cut a porch ceiling into strips the PINE band can
        cover, from *y0*."""
        n = int(math.ceil((y1 - y0) / (self.S.PINE_H / self.ppm) - 1e-6))
        return [y0 + (y1 - y0) * k / n for k in range(n + 1)]

    def _ceiling_faces(self, B, x0, x1, cuts, zc):
        for k, (a, b) in enumerate(zip(cuts, cuts[1:])):
            fn = self.uv_band(self.S.PINE_Y0, "x", "y", a)
            B.face([(x0, b, zc), (x1, b, zc), (x1, a, zc), (x0, a, zc)],
                   lambda co, k=k, fn=fn: (fn(co)[0] + 331.0 * k, fn(co)[1]))

    def _room_foot(self, B, x0, x1, y0, y1):
        B.face([(x0, y1, 0.0), (x1, y1, 0.0), (x1, y0, 0.0), (x0, y0, 0.0)], self.patch("blank"))

    def eave_porch_body(self, x0, x1, y_f, y_m, y_l, zc, top, apex, items, mode):
        """The room and the roof space over room and porch, one closed solid,
        the ridge along x half way from the street wall *y_f* to the porch's
        outer edge *y_l*; *y_m* is the lake wall behind the porch, *zc* the
        porch's ceiling, *top* and *apex* the body's own top at the eaves and
        the ridge. *items*: wall name ("front", "east", "lake", "west") ->
        (opening, plan coordinate, sill)."""
        SB, B, cuts = self.SB, self.builder(), self._ceiling(y_m, y_l)
        mid = (y_f + y_l) / 2.0
        for name, (p0, p1) in {"front": ((x0, y_f), (x1, y_f)), "east": ((x1, y_f), (x1, y_l)),
                               "lake": ((x1, y_m), (x0, y_m)),
                               "west": ((x0, y_l), (x0, y_f))}.items():
            fr = SB.InwardFrame(p0, p1)
            if name in ("front", "lake"):
                outline = SB.rect_poly((0.0, fr.L, 0.0, top if name == "front" else zc))
            else:
                outline = [(fr.s_at(y), z) for y, z in
                           [(y_f, 0.0), (y_m, 0.0)] + [(y, zc) for y in cuts]
                           + [(y_l, top), (mid, apex), (y_f, top)]]
                if name == "west":
                    outline.reverse()
            self.wall(B, p0, p1, outline, [(n, fr.s_at(at), z) for n, at, z in items[name]], mode)
        fr = SB.InwardFrame((x1, y_l), (x0, y_l))
        SB.fill_region(B, fr, SB.rect_poly((0.0, fr.L, zc, top)), [], self.uv_logs(fr))
        self._ceiling_faces(B, x0, x1, cuts, zc)
        self._room_foot(B, x0, x1, y_f, y_m)
        blank = self.patch("blank")
        B.face([(x0, y_f, top), (x1, y_f, top), (x1, mid, apex), (x0, mid, apex)], blank)
        B.face([(x0, mid, apex), (x1, mid, apex), (x1, y_l, top), (x0, y_l, top)], blank)
        return B

    def gable_porch_body(self, x0, x1, y_f, y_m, y_l, zc, top, apex, items, mode):
        """eave_porch_body() for a ridge along y: the porch lies under the
        lake gable at *y_l*. Walls "street", "east", "door" and "west"."""
        SB, B, cuts = self.SB, self.builder(), self._ceiling(y_m, y_l)
        mid = (x0 + x1) / 2.0
        for name, (p0, p1) in {"street": ((x0, y_f), (x1, y_f)), "east": ((x1, y_f), (x1, y_l)),
                               "door": ((x1, y_m), (x0, y_m)), "lake": ((x1, y_l), (x0, y_l)),
                               "west": ((x0, y_l), (x0, y_f))}.items():
            fr = SB.InwardFrame(p0, p1)
            if name == "door":
                outline = SB.rect_poly((0.0, fr.L, 0.0, zc))
            elif name in ("street", "lake"):
                z0 = 0.0 if name == "street" else zc
                outline = [(0.0, z0), (fr.L, z0), (fr.L, top), (fr.s_at(mid), apex), (0.0, top)]
            else:
                outline = [(fr.s_at(y), z) for y, z in
                           [(y_f, 0.0), (y_m, 0.0)] + [(y, zc) for y in cuts]
                           + [(y_l, top), (y_f, top)]]
                if name == "west":
                    outline.reverse()
            self.wall(B, p0, p1, outline,
                      [(n, fr.s_at(at), z) for n, at, z in items.get(name, ())], mode)
        self._ceiling_faces(B, x0, x1, cuts, zc)
        self._room_foot(B, x0, x1, y_f, y_m)
        blank = self.patch("blank")
        B.face([(x0, y_f, top), (mid, y_f, apex), (mid, y_l, apex), (x0, y_l, top)], blank)
        B.face([(mid, y_f, apex), (x1, y_f, top), (x1, y_l, top), (mid, y_l, apex)], blank)
        return B

    def corner_stone(self, x0, x1, y0, y1, z1, taper=0.03):
        """A big squared stone under a corner, a little wider at its foot."""
        B, t = self.builder(), taper
        lo = [(x0 - t, y0 - t), (x1 + t, y0 - t), (x1 + t, y1 + t), (x0 - t, y1 + t)]
        hi = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
        x, y, w, h = self.S.regions["block"]
        for (a, b), (d, e) in zip(self.SB.edges(lo), self.SB.edges(hi)):
            B.face([a + (0.0,), b + (0.0,), e + (z1,), d + (z1,)],
                   [(x, y), (x + w, y), (x + w - 2, y + h), (x + 2, y + h)])
        B.face([q + (z1,) for q in hi], [(x + 2, y + 2), (x + w - 2, y + 2),
                                         (x + w - 2, y + h - 2), (x + 2, y + h - 2)])
        B.face([q + (0.0,) for q in reversed(lo)], self.patch("blank"))
        return B

    def box(self, r, z0, z1, side, top, bottom=None):
        """A plain box over (x0, x1, y0, y1), its faces' UV functions given."""
        return self.SB.box(self.builder(), *r, z0, z1, side, top, bottom or self.patch("blank"))

    # --------------------------------------------------------------- roof
    def gable_roof(self, ridge, a0, a1, w0, w1, half, out, z_wall, tan, cut=False):
        """A gable roof as one closed slab, its ridge along *ridge* ("x" or
        "y") over the plan's centre line: *a0*..*a1* its ends, *w0*..*w1* the
        gable walls, *half* the span to the eave walls' faces, *out* the
        eaves, *z_wall* its underside at those faces. The underside is split
        at the walls, so eaves and gables have boards of their own; *cut*
        splits a gable's overhang into strips the PINE band covers."""
        S, p = self.S, self.ppm
        B, t, be = self.builder(), S.roof_t, half + out
        slope = math.sqrt(1.0 + tan * tan)

        def P(a, b, z):
            return (a, b, z) if ridge == "x" else (-b, a, z)

        def ab(co):
            return (co.x, co.y) if ridge == "x" else (co.y, -co.x)

        def low(b):
            return z_wall + (half - abs(b)) * tan

        def sheet(co):
            a, b = ab(co)
            return ((a + 32.0) * p, S.ROOF_Y0 + (be - abs(b)) * slope * S.roof_ppm)

        def eave_edge(co):
            a, b = ab(co)
            return ((a + 32.0) * p, S.EAVE_Y0 + (co.z - low(b)) * p)

        def gable_edge(co):
            _a, b = ab(co)
            return ((b * slope + 32.0) * p, S.TRIM_Y0 + (co.z - low(b)) * p)

        def under_eave(co):
            a, b = ab(co)
            return ((a + 32.0) * p, S.PINE_Y0 + (be - abs(b)) * p)

        def under_gable(end):
            def fn(co):
                a, b = ab(co)
                return ((b * slope + 32.0) * p, S.PINE_Y0 + abs(a - end) * p)
            return fn

        def below(plan, fn):
            area = sum(q[0] * r[1] - r[0] * q[1] for q, r in self.SB.edges(plan))
            B.face([P(a, b, low(b)) for a, b in (reversed(plan) if area > 0 else plan)], fn)
        B.face([P(a0, -be, low(be) + t), P(a1, -be, low(be) + t), P(a1, 0.0, low(0) + t),
                P(a0, 0.0, low(0) + t)], sheet)
        B.face([P(a1, be, low(be) + t), P(a0, be, low(be) + t), P(a0, 0.0, low(0) + t),
                P(a1, 0.0, low(0) + t)], sheet)
        B.face([P(a0, -be, low(be)), P(a1, -be, low(be)), P(a1, -be, low(be) + t),
                P(a0, -be, low(be) + t)], eave_edge)
        B.face([P(a1, be, low(be)), P(a0, be, low(be)), P(a0, be, low(be) + t),
                P(a1, be, low(be) + t)], eave_edge)
        for a, g in ((a1, 1.0), (a0, -1.0)):        # walked with outside on the right
            b0, b1, hb = -be * g, be * g, half * g
            B.face([P(a, b0, low(be)), P(a, -hb, low(half)), P(a, 0.0, low(0)),
                    P(a, 0.0, low(0) + t), P(a, b0, low(be) + t)], gable_edge)
            B.face([P(a, 0.0, low(0)), P(a, hb, low(half)), P(a, b1, low(be)),
                    P(a, b1, low(be) + t), P(a, 0.0, low(0) + t)], gable_edge)
        def strips(w, end):
            """The breaks between a gable wall and the roof's end."""
            n = max(1, int(math.ceil(abs(end - w) / (S.PINE_H / p) - 1e-6)))
            return [w + (end - w) * k / n for k in range(n + 1)]
        if cut:
            for g in (-1.0, 1.0):
                e, h = be * g, half * g
                c0, c1 = strips(w0, a0), strips(w1, a1)
                below([(a0, e), (a1, e)] + [(a, h) for a in c1[::-1] + c0], under_eave)
                for c in (c0, c1):
                    for k, (a, b) in enumerate(zip(c, c[1:])):
                        fn = under_gable(b)
                        below([(a, h), (b, h), (b, 0.0), (a, 0.0)], lambda co, k=k, fn=fn: (
                            fn(co)[0] + 331.0 * k, fn(co)[1]))
                below([(w0, h), (w1, h), (w1, 0.0), (w0, 0.0)], self.patch("blank"))
            return B
        for g in (-1.0, 1.0):
            e, h = be * g, half * g
            below([(a0, e), (a1, e), (a1, h), (w1, h), (w0, h), (a0, h)], under_eave)
            below([(a0, h), (w0, h), (w0, 0.0), (a0, 0.0)], under_gable(a0))
            below([(w1, h), (a1, h), (a1, 0.0), (w1, 0.0)], under_gable(a1))
            below([(w0, h), (w1, h), (w1, 0.0), (w0, 0.0)], self.patch("blank"))
        return B

    def purlins(self, ridge, walls, half, z_wall, tan, at, out=0.38, size=0.20, sides=0):
        """The ends of the ridge log and the purlins under a gable's overhang,
        *at* their places across the span; *walls* is ((a, outward sign), ...).
        Squared, or round with *sides* faces."""
        solids = []
        for a, g in walls:
            for b in at:
                zc = z_wall + (half - abs(b)) * tan
                drop = size / 2.0 * tan
                a_lo, a_hi = sorted((a - 0.1 * g, a + out * g))
                if sides:
                    zr = zc - size / 2.0 * math.sqrt(1.0 + tan * tan) + 0.015
                    solids.append(self.round_log((b, zr) if ridge == "x" else (-b, zr),
                                                 size / 2.0, a_lo, a_hi, ridge, sides))
                    continue
                z_lo, z_hi = zc - drop - size * 0.9, zc + (0.03 if b == 0.0 else drop + 0.03)
                r = ((a_lo, b - size / 2), (a_hi, b + size / 2))
                if ridge == "y":
                    r = ((-b - size / 2, a_lo), (-b + size / 2, a_hi))
                solids.append(self.beam(r[0] + (z_lo,), r[1] + (z_hi,), 0 if ridge == "x" else 1))
        return solids

    # -------------------------------------------------------------- stack
    def stack(self, x0, x1, y0, y1, zb, zt, wall, depth, corbel=None):
        """A chimney open at the top round a sooted flue, its head *corbel*
        (out, height) wider than its shaft when given."""
        B, SB = self.builder(), self.SB
        rx, ry, rw, rh = self.S.regions["stack"]
        o, ch = corbel or (0.0, 0.0)

        def ring(d):
            return [(x0 - d, y0 - d), (x1 + d, y0 - d), (x1 + d, y1 + d), (x0 - d, y1 + d)]
        mid = ((x0 + x1) / 2.0, (y0 + y1) / 2.0)

        def side(k):
            return lambda co: (rx + rw / 2 + ((co.x - mid[0]) if k % 2 == 0 else (co.y - mid[1]))
                               * self.ppm, ry + rh - (zt - co.z) * self.ppm)
        shaft, head, flue = ring(0.0), ring(o), ring(-wall)
        zf, zc = zt - depth, zt - ch
        rim, soot = self.patch("rim"), self.patch("soot")
        for k in range(4):
            a, b = SB.edges(shaft)[k]
            d, e = SB.edges(head)[k]
            f, g = SB.edges(flue)[k]
            B.face([a + (zb,), b + (zb,), b + (zc,), a + (zc,)], side(k))
            if corbel:
                B.face([a + (zc,), b + (zc,), e + (zc,), d + (zc,)], rim)
                B.face([d + (zc,), e + (zc,), e + (zt,), d + (zt,)], side(k))
            B.face([d + (zt,), e + (zt,), g + (zt,), f + (zt,)], rim)
            B.face([g + (zf,), f + (zf,), f + (zt,), g + (zt,)], soot)
        B.face([q + (zf,) for q in flue], soot)
        B.face([q + (zb,) for q in reversed(shaft)], self.patch("blank"))
        return B

    def round_flue(self, x, y, r, bore, z0, z1, depth, n):
        """A round steel flue on *n* sides, open at the top round a sooted
        bore *depth* deep; the stack's region wraps half of it."""
        B, SB = self.builder(), self.SB
        fx, fy, fw, fh = self.S.regions["stack"]
        zf, zb = z1 - depth, max(z0, z1 - fh / self.ppm)
        outer, inner = SB.circle(x, y, r, n), SB.circle(x, y, bore, n)
        rim, soot = self.patch("rim"), self.patch("soot")
        for k, ((a, b), (d, e)) in enumerate(zip(SB.edges(outer), SB.edges(inner))):
            u = [fx + fw * abs(1.0 - 2.0 * j / n) for j in (k, k + 1)]
            v = [fy + fh - (z1 - z) * self.ppm for z in (zb, z1)]
            B.face([a + (z0,), b + (z0,), b + (z1,), a + (z1,)],
                   [(u[0], v[0]), (u[1], v[0]), (u[1], v[1]), (u[0], v[1])])
            B.face([a + (z1,), b + (z1,), e + (z1,), d + (z1,)], rim)
            B.face([e + (zf,), d + (zf,), d + (z1,), e + (z1,)], soot)
        B.face([q + (zf,) for q in inner], soot)
        B.face([q + (z0,) for q in reversed(outer)], self.patch("blank"))
        return B

    # ----------------------------------------------------------- assembly
    ROUND_STEPS = ((-0.56, 0.56, 1.0), (0.0, 1.0))      # round_cross(), LOD0 and LOD1

    def tier(self, body, solids, loose, level):
        """*body* and *solids* joined by one exact union, welded, coplanar
        faces merged where their UVs allow; *loose*, the lean roof kit,
        appended after it and checked clear of everything."""
        import bmesh
        import roof_safety
        AB = self.AB
        base = AB.to_object(body, "tmp_body")
        obj = AB.union(base, [AB.to_object(b, "tmp_%d" % i) for i, b in enumerate(solids)],
                       snap=AB.SNAP)
        obj.name = "{}_LOD{}".format(self.S.name, level)
        obj.data.name = obj.name + "_mesh"
        bm = bmesh.new()
        bm.from_mesh(obj.data)
        bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=1e-4)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
        bmesh.ops.dissolve_limit(bm, angle_limit=0.001, verts=bm.verts[:], edges=bm.edges[:],
                                 delimit={'UV', 'MATERIAL'})
        bm.to_mesh(obj.data)
        bm.free()
        roof_safety.append(obj, loose, check=True)
        return obj
