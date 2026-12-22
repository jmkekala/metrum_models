# SPDX-License-Identifier: GPL-3.0-or-later

"""The large-panel concrete facade of a Finnish element block of about 1965
to 1985, for any such block: its painters and its mesh helpers.

A block of this kind is a grid of storey-high wall elements, one module wide,
with a wide window or nothing in each, open joints between them, and stacks of
balconies behind solid fronts. What such blocks share is here; an asset keeps
its massing, atlas layout, palette and the pattern of its modules.

**The band.** Grid is the element grid on the atlas: *columns* modules span the
full width, so a band one storey high tiles in U on the module joints and in V
on the floor joints. A wall is cut at its floors and nowhere else, however long
it is. Storeys sampled a module or two apart (Grid.u's *shift*) do not repeat
each other's tones.

Painting (numpy; on an atlas.Canvas, coordinates in pixels, *q* the texels a
metre of the region painted, so one painter serves the full-size region and the
far tiers' small one, *fine* choosing the detail):

    paint_elements()    the band of washed or painted concrete elements
    paint_boards()      a board-marked ground storey, periodic in U
    paint_window()      a wide window: one fixed light and a vent sash
    paint_front()       a balcony's front with slots under its rail
    paint_back()        the wall behind a balcony: a door beside a window
    paint_sheet()       standing-seam sheet for a roof edge or a machine room
    paint_felt()        a flat roof's felt, one strip that repeats
    paint_far()         modules of whole storeys in one small region

Ids are the module's (WALL, GLASS and so on, under 32; an asset adds its own
from 32), with SURFACE for the ORM and FIXED colours that every variant keeps.

Building (inside Blender; shell_build's Builder and InwardFrame, whose third
coordinate is depth into the wall):

    panel()             a rectangle of wall with rectangular holes
    item()              an opening: recessed, or flat on the wall
    stack()             a full-height stack of balconies in a wall plane, as
                        MODES says: "tray", "well" or "box"
    conform()           joins panels that meet with different corners, so every
                        panel is written without regard to its neighbours
    assemble()          the union, the weld and the coplanar cleanup

A balcony counts 26, 16 and 14 triangles in the three modes, its share of the
walls beside it apart.
"""

import numpy as np

import atlas

# ------------------------------------------------------------ material ids
(BLANK, WALL, JOINT, GROUND, SASH, GLASS, FRONT, STRIP, METAL, CONC, EDGE, FELT,
 GAP, DOOR, HANDLE, FLOOR, BACK, PLANT, DEEP) = range(19)
# DEEP is glass at the back of a balcony painted on a far tier's front plane: it
# lights with the rest, but matte, since out there it would mirror the sky
PANES = (GLASS, DEEP)

# id -> (roughness, metallic)
SURFACE = {
    BLANK: (0.95, 0.0), WALL: (0.90, 0.0), JOINT: (0.80, 0.0), GROUND: (0.88, 0.0),
    SASH: (0.52, 0.0), GLASS: (0.08, 0.0), FRONT: (0.76, 0.0), STRIP: (0.74, 0.0),
    METAL: (0.48, 0.0), CONC: (0.86, 0.0), EDGE: (0.50, 0.0), FELT: (0.92, 0.0),
    GAP: (0.95, 0.0), DOOR: (0.42, 0.0), HANDLE: (0.32, 0.80), FLOOR: (0.88, 0.0),
    BACK: (0.80, 0.0), PLANT: (0.52, 0.0), DEEP: (0.85, 0.0),
}
FIXED = {
    BLANK: (52, 52, 52), JOINT: (104, 100, 94), GLASS: (50, 54, 57), CONC: (168, 165, 157),
    GAP: (34, 32, 30), DEEP: (50, 52, 54), HANDLE: (158, 150, 132), FELT: (96, 92, 90),
    FLOOR: (132, 130, 124),
}
JOINT_W = 0.022             # metres: the sealed joint between two elements


class Grid:
    """The element grid on a band: *columns* modules of *module* metres across
    an atlas of *size* px, one *storey* high in *rows* whole pixels."""

    def __init__(self, module=3.6, storey=3.0, columns=5, size=1024):
        self.module, self.storey, self.columns, self.size = module, storey, columns, size
        self.ppu = size / (columns * module)
        self.rows = int(round(storey * self.ppu))
        self.ppv = self.rows / storey
        self.pitch = size / columns                # a module, in pixels

    def uv(self, fr, y0, z0, shift=0.0, s0=0.0):
        """UVs for wall frame *fr* on the band at row *y0*, a storey whose
        floor is at *z0*: joints at s0 + k modules, *shift* modules along."""
        return lambda co: ((fr.s_of(co) - s0 + (shift + self.columns) * self.module) * self.ppu,
                           y0 + (co.z - z0) * self.ppv)


# ================================================================== painting
def paint_elements(c, y0, grid, mids=(WALL,), seed=40, grain=1.0, tone=0.06, joint=0.66,
                   plugs=True, bleed=8):
    """A storey of wall elements, rows y0 .. y0 + grid.rows, joints on the
    module lines and at both ends. *mids* are the elements' ids in turn (one
    for all), *grain* the washed aggregate's strength (1 for coarse stones,
    0.3 for a painted face), *tone* how far elements differ, *joint* the
    joints' shade. atlas.pad_periodic() closes the band after weathering."""
    p, h, n = grid.pitch, grid.rows, grid.columns
    a, b = y0 - bleed, y0 + h + bleed
    c.paint(0, c.size, a, b, mids[0], 1.0, 1.0, height=0.0)
    if len(mids) > 1:
        for k in range(n):
            c.paint(k * p, (k + 1) * p, a, b, mids[k % len(mids)])
    sy, sx, Y, X = c.field(0, c.size, a, b)
    col = np.floor(X / p).astype(np.int64) % n
    stones = (0.75 * atlas.noise(c, seed, 0.42)[sy, sx] + 0.55 * atlas.noise(c, seed + 1, 0.85)[sy, sx])
    cloud = atlas.noise(c, seed + 2, 22.0, 34.0)[sy, sx]
    c.shade[sy, sx] = ((1.0 + tone * (atlas.hash_unit(seed, col) - 0.5))
                       * (1.0 + 0.050 * grain * stones) * (1.0 + 0.016 * cloud))
    c.height[sy, sx] = 0.0014 * grain * stones
    # each element's edge was cast against the mould: smooth, a shade paler
    u = np.abs((X / p + 0.5) % 1.0 - 0.5) * p
    v = np.minimum(np.abs(Y - y0), np.abs(y0 + h - Y))
    d = np.minimum(u, v)
    rim = d < 0.055 * c.ppm
    c.height[sy, sx] = np.where(rim, 0.0, c.height[sy, sx])
    half = JOINT_W * c.ppm / 2.0
    gap = d < half
    c.mid[sy, sx] = np.where(gap, JOINT, c.mid[sy, sx])
    c.shade[sy, sx] = np.where(gap, joint / 0.66, np.where(rim, 1.012, c.shade[sy, sx]))
    c.height[sy, sx] = np.where(gap, -0.007, c.height[sy, sx])
    c.ao[sy, sx] = np.where(gap, 0.70, 1.0)
    if plugs:
        # the lifting sockets, plugged, two an element
        for k in range(n):
            for f in (0.22, 0.78):
                c.disc((k + f) * p, y0 + 0.93 * h, 0.030 * c.ppm, shade=0.80, height=-0.003)


def paint_boards(c, y0, grid, mid=GROUND, seed=60, board=0.15, bleed=4, rect=None):
    """Concrete cast on site against upright boards, a pour joint on every
    module line: a band one storey high, or only *rect* (x0, x1, y0, y1)."""
    h = grid.rows
    n = int(round(grid.columns * grid.module / board))
    p = c.size / float(n)
    x0, x1, ya, yb = rect or (0, c.size, y0 - bleed, y0 + h + bleed)
    c.paint(x0, x1, ya, yb, mid, 1.0, 1.0, height=0.0)
    sy, sx, Y, X = c.field(x0, x1, ya, yb)
    k = np.floor(X / p).astype(np.int64) % n
    f = X / p - np.floor(X / p)
    fin = f < 0.14
    grain = atlas.noise(c, seed, 0.6, 9.0)[sy, sx]
    c.shade[sy, sx] = ((1.0 + 0.13 * (atlas.hash_unit(seed, k) - 0.5)) * (1.0 + 0.014 * grain)
                       * np.where(fin, 0.82, 1.0))
    c.height[sy, sx] = (0.008 * (atlas.hash_unit(seed + 1, k) - 0.5) + 0.0005 * grain
                        + np.where(fin, 0.004, 0.0))
    for j in range(grid.columns + 1):
        x = j * grid.pitch
        if rect is None:
            c.mul(x - 0.6, x + 0.6, ya, yb, 0.74, ao=0.75)


def _light(c, x0, x1, y0, y1, f, q, fine, shade=1.0):
    """One light: a frame *f* px wide round a pane."""
    c.paint(x0, x1, y0, y1, SASH, 1.0 if fine else 0.96, 1.0, height=0.0)
    if fine:
        c.bevel(x0, x1, y0, y1, 0.012, 0.9)
    c.paint(x0 + f, x1 - f, y0 + f, y1 - f, GLASS, shade, 0.9, height=0.0)
    if fine:
        c.mul(x0 + f, x1 - f, y1 - f - 1, y1 - f, 0.80, ao=0.8)


def paint_window(c, x, y, w, h, q, vent=0.50, side="left", fine=True, frame=0.055,
                 sill=0.045, bleed=2):
    """A window filling its opening, *w* x *h* metres from (x, y): one fixed
    light and a *vent* metres wide sash at *side* (None or 0: one light), over
    a sheet sill."""
    W, H, f = w * q, h * q, max(frame * q, 1.0 if fine else 0.9)
    c.paint(x - bleed, x + W + bleed, y - bleed, y + H + bleed, SASH, 0.9, 0.95, height=0.0)
    s = sill * q if fine else 0.0
    if vent and side:
        cut = x + vent * q if side == "left" else x + W - vent * q
        _light(c, x, cut, y + s, y + H, f, q, fine)
        _light(c, cut, x + W, y + s, y + H, f, q, fine)
        if fine:
            c.mul(cut - 0.35, cut + 0.35, y + s, y + H, 0.62, ao=0.75)
    else:
        _light(c, x, x + W, y + s, y + H, f, q, fine)
    if fine and sill:
        c.paint(x - bleed, x + W + bleed, y - bleed, y + s, METAL, 1.0, 0.95, height=0.03)
        c.mul(x - bleed, x + W + bleed, y - bleed, y + 0.8, 0.80, ao=0.85)


def paint_front(c, x, y, w, h, q, slab=0.20, slots=2, fine=True, bleed=2, mid=FRONT):
    """A cast balcony front, *w* x *h* metres: a plain panel from the slab's
    underside up, with *slots* long openings under its rail, dark."""
    W, H = w * q, h * q
    c.paint(x - bleed, x + W + bleed, y - bleed, y + H + bleed, mid, 1.0, 1.0, height=0.0)
    if fine:
        c.mul(x - bleed, x + W + bleed, y - bleed, y + 1.0, 0.84, ao=0.85)
        c.mul(x - bleed, x + W + bleed, y + slab * q - 0.5, y + slab * q + 0.5, 0.88, ao=0.9)
        c.mul(x - bleed, x + W + bleed, y + H - 1.0, y + H + bleed, 1.03)
        for u in (0.16, 0.84):
            c.disc(x + u * W, y + (slab + 0.16) * q, 0.028 * q, shade=0.62, height=-0.004)
    if slots:
        a, gap = 0.07 * W, 0.05 * W
        run = (W - 2.0 * a - (slots - 1) * gap) / slots
        z1 = y + H - 0.17 * q
        for k in range(slots):
            x0 = x + a + k * (run + gap)
            c.paint(x0, x0 + run, z1 - 0.10 * q, z1, GAP, 1.25 if fine else 1.8, 0.5,
                    height=-0.02 if fine else 0.0)


def paint_back(c, x, y, w, h, q, door="left", mid=BACK, fine=True, bleed=2, leaf=0.85,
               shade=0.88, ao=0.62):
    """What stands behind a balcony, *w* x *h* metres from its floor: a glazed
    door at *door* and a wide window beside it, in a wall of id *mid*. It sees
    little sky, so its AO is low; its foot and head are darker still."""
    W, H = w * q, h * q
    c.paint(x - bleed, x + W + bleed, y - bleed, y + H + bleed, mid, shade, ao, height=0.0)
    c.mul(x - bleed, x + W + bleed, y + H - 0.25 * q, y + H + bleed, 0.88, ao=ao * 0.8)
    c.mul(x - bleed, x + W + bleed, y - bleed, y + 0.10 * q, 0.86, ao=ao * 0.8)
    f = max(0.06 * q, 0.9)
    m = 0.16 * q
    d0 = x + m if door == "left" else x + W - m - leaf * q
    w0 = d0 + leaf * q if door == "left" else x + m
    ww = min(1.75 * q, W - 2.0 * m - leaf * q)
    if door != "left":
        w0 = d0 - ww
    z0, zs, z1 = y + 0.05 * q, y + 0.90 * q, y + 2.22 * q
    c.paint(d0, d0 + leaf * q, z0, z1, SASH, 0.95, ao, height=0.0)
    c.paint(d0 + 1.4 * f, d0 + leaf * q - 1.4 * f, z0 + 0.42 * q, z1 - 1.4 * f, GLASS, 1.0, ao,
            height=0.0)
    c.paint(w0, w0 + ww, zs, z1, SASH, 0.95, ao, height=0.0)
    c.paint(w0 + f, w0 + ww - f, zs + f, z1 - f, GLASS, 1.0, ao, height=0.0)
    if fine:
        c.bevel(d0, d0 + leaf * q, z0, z0 + 0.40 * q, 0.010, 1.0)
        hx = d0 + (leaf - 0.05) * q if door == "left" else d0 + 0.05 * q
        c.paint(hx - 0.6, hx + 0.6, y + 1.00 * q, y + 1.14 * q, HANDLE, 0.9, ao, height=0.03)
        c.mul(d0, d0 + leaf * q, z0 - 1.0, z0, 0.6)
        c.mul(w0, w0 + ww, zs - 1.0, zs, 0.72)


def paint_sheet(c, x, y, w, h, q, seam=0.60, mid=EDGE, top=0.05, wrap=False, bleed=2,
                shade=1.0):
    """Sheet with standing seams every *seam* metres and a folded edge *top*
    metres deep at its head. *wrap*: a band of the full width, U periodic."""
    W, H = w * q, h * q
    x0, x1 = (0, c.size) if wrap else (x - bleed, x + W + bleed)
    c.paint(x0, x1, y - bleed, y + H + bleed, mid, shade, 1.0, height=0.0)
    n = max(1, int(round(w / seam)))
    for k in range(n + 1):
        xs = x + W * k / n
        c.paint(max(xs - 0.6, x0), min(xs + 0.6, x1), y - bleed, y + H + bleed, mid, shade * 1.04,
                1.0, height=0.022)
        c.mul(max(xs + 0.6, x0), min(xs + 1.4, x1), y - bleed, y + H + bleed, 0.84, ao=0.88)
    c.mul(x0, x1, y - bleed, y + 1.0, 0.80, ao=0.82)
    if top:
        c.paint(x0, x1, y + H - top * q, y + H + bleed, mid, shade * 1.03, 1.0, height=0.02)
        c.mul(x0, x1, y + H - top * q - 0.8, y + H - top * q, 0.82, ao=0.88)


def paint_felt(c, y, h, q, lap=1.0, seed=80, bleed=6):
    """Mineral felt, *h* metres of roof at *q* texels a metre up the V axis:
    laps every *lap* metres, their ends staggered. U tiles; V repeats once
    atlas.pad_periodic() has closed it."""
    c.paint(0, c.size, y - bleed, y + h * q + bleed, FELT, 1.0, 1.0, height=0.0)
    sy, sx, Y, X = c.field(0, c.size, y - bleed, y + h * q + bleed)
    v = (Y - y) / q
    k = np.floor(v / lap).astype(np.int64) % int(round(h / lap))
    f = v / lap - np.floor(v / lap)
    end = c.size / 2.0
    j = np.floor((X + k * 0.37 * end) / end).astype(np.int64) % 2
    e = (X + k * 0.37 * end) % end
    stone = atlas.noise(c, seed, 0.5)[sy, sx]
    c.shade[sy, sx] = ((1.0 + 0.09 * (atlas.hash_unit(seed, k, j) - 0.5)) * (1.0 + 0.05 * stone)
                       * np.where((f * lap * q < 1.0) | (e < 1.2), 0.80, 1.0))


def paint_far(c, x, y, q, grid, cells, storeys=1, x_pad=(0.0, 0.0), wall=(WALL, 1.0),
              joints=0.82, bleed=3):
    """*cells*, one a module from left to right, over *storeys* storeys at *q*
    texels a metre, for the far tiers' one-quad storeys. A cell is None (plain
    wall) or a painter called with (c, its left edge px, its floor row px, q).
    *x_pad*: metres of plain wall before the first module and after the last."""
    mid, shade = wall
    W = (len(cells) * grid.module + sum(x_pad)) * q
    H = storeys * grid.storey * q
    c.paint(x - bleed, x + W + bleed, y - bleed, y + H + bleed, mid, shade, 0.98, height=0.0)
    if joints:
        for k in range(len(cells) + 1):
            xj = x + (x_pad[0] + k * grid.module) * q
            c.mul(max(xj - 0.45, x - bleed), min(xj + 0.45, x + W + bleed), y - bleed,
                  y + H + bleed, joints)
        for j in range(storeys + 1):
            yj = y + j * grid.storey * q
            c.mul(x - bleed, x + W + bleed, yj - 0.45, yj + 0.45, joints)
    for j in range(storeys):
        for k, cell in enumerate(cells):
            if cell is not None:
                cell(c, x + (x_pad[0] + k * grid.module) * q, y + j * grid.storey * q, q)


# =================================================================== building
def fill(B, fr, outline, holes, uvfn, out=0.0):
    """The (s, z) *outline* less its *holes* as constrained Delaunay triangles
    on frame *fr*: rows of equal openings give shell_build's tessellator
    slivers with no neighbour to flip against."""
    from mathutils import Vector, geometry
    loops = [outline] + list(holes)
    pts = [Vector(p) for loop in loops for p in loop]
    faces, n = [], 0
    for loop in loops:
        faces.append(list(range(n, n + len(loop))))
        n += len(loop)
    verts, _e, tris, *_ = geometry.delaunay_2d_cdt(pts, [], faces, 1, 1e-6)

    def inside(p, loop):
        hit = False
        for (ax, az), (bx, bz) in zip(loop, loop[1:] + loop[:1]):
            if (az > p[1]) != (bz > p[1]) and \
                    p[0] < ax + (p[1] - az) / (bz - az) * (bx - ax):
                hit = not hit
        return hit
    for t in tris:
        m = [sum(verts[i][k] for i in t) / 3.0 for k in (0, 1)]
        if inside(m, outline) and not any(inside(m, h) for h in holes):
            B.face([fr.P(verts[i][0], verts[i][1], out) for i in t], uvfn)


def panel(B, fr, s0, s1, z0, z1, uvfn, holes=(), out=0.0):
    """Wall from s0 to s1 and z0 to z1 with *holes*, rectangles (s0, s1, z0,
    z1) clear of its edges; one quad without any."""
    if s1 - s0 < 1e-6 or z1 - z0 < 1e-6:
        return
    outline = [(s0, z0), (s1, z0), (s1, z1), (s0, z1)]
    if not holes:
        B.face([fr.P(s, z, out) for s, z in outline], uvfn)
        return
    fill(B, fr, outline, [[(a, c), (b, c), (b, d), (a, d)] for a, b, c, d in holes], uvfn, out)


def item(B, fr, rect, depth, back, cheeks, near=0.0):
    """What closes the opening *rect* in a panel at depth *near*: set back
    *depth* metres between *cheeks* (one UV function, or four from the foot
    counter-clockwise), or flat at depth 0."""
    s0, s1, z0, z1 = rect
    poly = [(s0, z0), (s1, z0), (s1, z1), (s0, z1)]
    if depth <= 0.0:
        B.face([fr.P(s, z, near) for s, z in poly], back)
        return
    import shell_build as SB
    SB.recess(B, fr, poly, near, near + depth, back, cheeks)


class Balcony:
    """A balcony's section, in metres: its floor *drop* under the flat's, a
    *slab* thick, a front *front* high over its floor and *thick*, standing
    *lip* behind the wall plane. *jamb*: the slot's sides in front of the
    fronts are the wall's own colour, a part apart from the cheeks behind."""

    def __init__(self, drop=0.05, slab=0.20, front=1.00, thick=0.08, lip=0.06, jamb=False):
        self.drop, self.slab, self.front = drop, slab, front
        self.thick, self.lip, self.jamb = thick, lip, jamb

    def levels(self, floor):
        """(the slab's underside, its floor, the front's head) over *floor*."""
        f = floor - self.drop
        return f - self.slab, f, f + self.front


def stack(B, fr, s0, s1, depth, floors, top, spec, mode, uv, ground=None):
    """A stack of balconies filling the slot s0 .. s1 of the wall plane of
    InwardFrame *fr*, *depth* metres deep, one at each of *floors*, open up to
    *top*. The slot in the wall runs from the lowest slab's underside, or from
    *ground* (an open bay under the stack, its floor the consumer's), to *top*.

    *mode* "tray" sets each front *spec*.lip behind the wall plane, so the
    walls beside it stand out; "well" keeps the front in the wall plane, a
    wedge without a rim, and the floor behind it; "box" closes it level with
    the front's head.
    *uv* maps a part and a storey to a UV function: uv(part, k), part being
    "front", "back", "cheek", "floor", "soffit", "rim", "inner", "well",
    "ground_back" or "ground_cheek", and "jamb" where *spec*.jamb asks for it.
    """
    def F(pts, part, k):
        B.face([fr.P(*p) for p in pts], uv(part, k))

    def flat(z, d0, d1, part, k):
        F([(s0, z, d0), (s1, z, d0), (s1, z, d1), (s0, z, d1)], part, k)

    def upright(d, z0, z1, part, k):
        F([(s0, z0, d), (s1, z0, d), (s1, z1, d), (s0, z1, d)], part, k)

    lip = spec.lip if mode == "tray" else 0.0
    th = spec.thick
    lv = [spec.levels(f) for f in floors]
    if ground is not None:
        z = lv[0][0]
        upright(depth, ground, z, "ground_back", 0)
        for s in (s0, s1):
            pts = [(s, ground, 0.0), (s, z, 0.0)] + ([(s, z, lip)] if lip else [])
            F(pts + [(s, z, depth), (s, ground, depth)], "ground_cheek", 0)
        flat(z, lip, depth, "soffit", 0)
    elif lip:
        flat(lv[0][0], 0.0, lip, "rim", 0)
    for k, (zb, zf, zt) in enumerate(lv):
        last = k == len(lv) - 1
        zc = top if last else lv[k + 1][0]
        upright(lip, zb, zt, "front", k)
        if mode == "box":
            flat(zt, 0.0, depth, "well", k)
            upright(depth, zt, zc, "back", k)
            ring = [(zt, 0.0), (zc, 0.0), (zc, depth), (zt, depth)]
        else:
            if lip:
                flat(zt, lip, lip + th, "rim", k)
            top_d = lip + th if lip else 0.0      # a well's front thins to its head
            F([(s0, zf, lip + th), (s1, zf, lip + th), (s1, zt, top_d), (s0, zt, top_d)],
              "inner", k)
            flat(zf, lip + th, depth, "floor", k)
            upright(depth, zf, zc, "back", k)
            ring = [(zb, 0.0) if lip else (zt, 0.0), (zc, 0.0)]
            ring += [(zc, lip)] if lip and not last else []
            ring += [(zc, depth), (zf, depth), (zf, lip + th)]
            ring += [(zt, lip + th), (zt, lip), (zb, lip)] if lip else []
        if lip and spec.jamb:
            for s in (s0, s1):
                F([(s, zb, 0.0), (s, zc, 0.0), (s, zc, lip), (s, zt, lip), (s, zb, lip)], "jamb", k)
            ring = [(zc, lip)] * last + ring[2:-1]
        for s in (s0, s1):
            F([(s, z, d) for z, d in ring], "cheek", k)
        flat(zc, 0.0 if last else lip, depth, "soffit", k)


def conform(B, digits=4):
    """Give every face of builder *B* the corners its neighbours have along
    its edges, so panels written side by side with different corners share
    them. Edges must run along x, y or z; UVs are interpolated."""
    lines = {}
    for v in B.bm.verts:
        co = [round(a, digits) + 0.0 for a in v.co]
        for ax in range(3):
            key = (ax,) + tuple(co[:ax] + co[ax + 1:])
            lines.setdefault(key, []).append((v.co[ax], v))
    for f in list(B.bm.faces):
        loops = list(f.loops)
        new, uvs = [], []
        for i, lp in enumerate(loops):
            nx = loops[(i + 1) % len(loops)]
            a, b = lp.vert, nx.vert
            new.append(a)
            uvs.append(lp[B.uv].uv.copy())
            d = [abs(b.co[j] - a.co[j]) for j in range(3)]
            ax = d.index(max(d))
            if sum(d) - d[ax] > 1e-4:
                continue
            co = [round(q, digits) + 0.0 for q in a.co]
            t0, t1 = a.co[ax], b.co[ax]
            lo, hi = min(t0, t1) + 1e-4, max(t0, t1) - 1e-4
            mid = [(t, v) for t, v in lines[(ax,) + tuple(co[:ax] + co[ax + 1:])]
                   if lo < t < hi]
            for t, v in sorted(mid, key=lambda m: m[0], reverse=t1 < t0):
                new.append(v)
                uvs.append(lp[B.uv].uv.lerp(nx[B.uv].uv, (t - t0) / (t1 - t0)))
        if len(new) == len(loops):
            continue
        B.bm.faces.remove(f)
        g = B.bm.faces.new(new)
        for lp, uv in zip(g.loops, uvs):
            lp[B.uv].uv = uv
    for e in [e for e in B.bm.edges if not e.link_faces]:
        B.bm.edges.remove(e)
    return B


def assemble(name, level, body, parts, loose=()):
    """One tier: *parts*, (Builder, name) solids, joined to the closed *body*
    by the exact union, welded, its coplanar splits merged (UV seams stay),
    then the *loose* solids added, which must touch nothing. Returns the
    object, named as asset_build wants it."""
    import bmesh
    import asset_build
    import roof_safety as RS
    from asset_build import to_object, union
    obj = to_object(body, "tmp_body")
    if parts:
        obj = union(obj, [to_object(B, n) for B, n in parts], snap=asset_build.SNAP)
    obj.name = "{}_LOD{}".format(name, level)
    obj.data.name = obj.name + "_mesh"
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=1e-4)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    bmesh.ops.dissolve_limit(bm, angle_limit=0.001, verts=bm.verts[:], edges=bm.edges[:],
                             delimit={'UV', 'MATERIAL'})
    bm.to_mesh(obj.data)
    bm.free()
    loose = list(loose)
    if loose:
        for B, _n in loose:
            bmesh.ops.recalc_face_normals(B.bm, faces=B.bm.faces[:])
        RS.append(obj, loose, check=True)
    return obj
