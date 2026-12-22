# SPDX-License-Identifier: GPL-3.0-or-later

"""The car body kit: a car's shape, tiers and UVs from its data.

A car of the vehicle classes (CLAUDE.md, Vehicles) is a closed shell lofted
through stations along its length, with a grid at each end. This module
holds that mechanism; a car's folder holds the data it works on. The
texture half is scripts/car_atlas.py, which paints the atlas from the same
`Car`.

    import car_kit
    CAR = car_kit.Car(spec)          # spec: a module, class or namespace
    CAR.tier(0)                      # face lists with kinds, ids and UVs
    B = car_kit.Build(CAR, HERE, VARIANTS, "plain")      # inside Blender
    B.main(facts)

numpy only at import, so the texture generator (system Python) and build.py
(Blender) read one description; `Build` imports bpy when it is made.

Frame: metres, Z up, front toward -Y, +X the driver's left, origin on the
ground at the centre of the body's plan box. Along the car the kit measures
s from the front bumper (y = s - L / 2); a station point is (x, s, z) for
the x >= 0 half.

The scheme (the kit's, the same for every car)
----------------------------------------------
Rows run round the section, the same on every station: the side rows
SB S1 S2 S3 S4 S5 SH from the sill's foot to the belt, then the top rows
GB GT RE R1 R2 R3 RC from the side glass's foot over its head and the
roof's edge to the centre line. SB-S1 is the black sill and bumper lip, S5
the shoulder crease, SH the belt. K1 K2 K3 are columns of the end grids
only, and DOOR_ROW (SD) an extra row on DOOR_STATIONS, under the crease.

The first and last stations, F0 and R0, are the boundaries of the two end
grids (caps). A cap's rows are the side rows and its columns the top rows
laid round the plan corner, so the bumper, the lamps and the corner are
cells of one grid; each row is one plan curve (bowed across the face, a
superellipse round the corner) at its own setback. Between F0 and the cowl
the top rows lie on the bonnet; a boot deck is the same thing at the other
end: stations behind the rear glass whose top rows lie on the deck.

Cells take their kind from tables: "paint", a trim word ("lip", "grille",
"intake", "pillar", "sail", "pod", "under", ...), ("lamp", id), ("glass",
id), or "ind" for the indicator of the cell's own side. Lamps, panes and
plates are whole cells or bilinear sub-cells; Build conforms the T-junctions
away, cuts the wheel arches with exact booleans and marks the creases.

What a new car supplies (upper-case names of its spec)
------------------------------------------------------
* ASSET, BODY_CLASS, and the atlas rects R_* with PPM, SC, LENS_PPM,
  LENS_CELLS and PROJ (the islands' origins and the glass planes).
  FLAT_KINDS may name further trim words that map to a uniform patch of
  their own, as "sail" does: {kind: (rect name, material)}.
  SQUEEZED=(share, z) maps a painted face above z that its island sees at
  less than that share of its area (a pillar's rounding turning away
  from the side) to the uniform paint patch instead, by its own plane.
* Dimensions: L, HW, WHEEL_R, TYRE_W, TRACK, S_AXLE, ARCH_R, ARCH_DZ,
  LINER_X.
* The section: W_MID, TAPER_F, TAPER_R, TAPER_S, FLARE, FLARE_LEN, Z_MID,
  SHOULDER, Z_BLEND; the door row's DOOR_STATIONS, DOOR_DROP, DOOR_SWELL.
* Profiles as (s, value) tables: BELT, BONNET_C (with BONNET_CROWN and
  BONNET_BULGE), ROOF_C, GLASS_TOP, ROOF_EDGE; ROOF_CROWN and ROOF_X by
  row, ROOF_SPARE on ROOF_STATIONS, GB_X, GB_LIFT, GT_X, SCREEN.
* The ends: CAP (rows, inner and outer columns, rise), FLUSH, FLUSH_AS,
  PLATE_W, PLATE_Z, PLATE_DEPTH, and CAP_CELLS, the lamp, grille and intake
  cells as rules (cap_cell()).
* `stations(car)`: the station table, front to rear, as (name, {row: (x,
  s, z)}), laid out with cap_station(), side_part(), roof_part(), gb(),
  gt(), bonnet() and screen().
* The tube's cells: TUBE_CELLS (lamp ends on the flank), SIDE_GLASS (per
  tier, segment -> kind: the side glass's outline and pillars), TOP_GLASS
  (segment -> windscreen and rear glass), STOP_LAMP (the high-mounted
  lamp: its segment, half-width and `a`, its share of the cell along the
  car on LOD0 and on LOD1, LOD1's inside LOD0's lens), COWL_SEG and
  FLAT_STATIONS (the stations of the bonnet and of a boot deck).
* The tiers: TIERS (stations, rows and cap rows and columns per level),
  STRIP_COLS, WIDE_SILL, LOD3_PROFILE, LOD3_SIDES, CREASE.
* Optionally SMOOTH_NORMALS: authored corner normals over a region of the
  painted skin where few faces carry a tight bend (smooth_normals()).
* Wheels (WHEEL_PROFILE, WHEEL_SIDES, TREAD_SEGS), mirrors (MIRROR_SECTION,
  MIRROR_LOFT, MIRROR_GLASS_SEG, MIRROR_REPEATER) and EXTRAS: per level the
  separate solids by name ("rails", "wiper", "tailpipe", "fin", with
  RAIL_*, WIPER, TAILPIPE, FIN) or as functions (car, level) -> face lists.

DEFAULTS below holds what a car may leave out.
"""

import math

import numpy as np

# ================================================================ the scheme
ROWS = ("SB", "S1", "S2", "S3", "S4", "SD", "S5", "SH", "K1", "GB", "K2", "GT", "K3", "RE", "R1",
        "R2", "R3", "RC")
SIDE_ROWS = ("SB", "S1", "S2", "S3", "S4", "S5", "SH")
TOP_ROWS = ROWS[8:]
CAP_ONLY = ("K1", "K2", "K3")
ENDS = {"F0": "front", "R0": "rear"}        # the end stations and their caps

DEFAULTS = dict(
    BODY_CLASS="car",
    ATLAS=1024,                     # every vehicle class's atlas
    ROWS=ROWS, SIDE_ROWS=SIDE_ROWS, TOP_ROWS=TOP_ROWS, CAP_ONLY=CAP_ONLY,
    DOOR_ROW="SD", DOOR_STATIONS=(), DOOR_DROP=0.045, DOOR_SWELL=0.006,
    SILL=("SB", "S1"), BELT_ROW="SH", CREASE_ROW="S5",
    FLARE={}, FLARE_LEN={},
    BONNET_BULGE=(0.010, 0.28),     # the bonnet's soft raised centre: height, half-width
    ROOF_SPARE=(), ROOF_STATIONS=(),
    GB_X=(0.828, 0.022),            # the side glass's foot: at most x, and inside the belt by
    GB_LIFT=0.012, GT_X=0.683,
    # a station across the windscreen: its bow along the screen's normal (in
    # s and z), the pillar rows' bow in x, and each row's share of the bow
    SCREEN=dict(bulge=0.014, normal=(0.447, 0.894), bow=0.010,
                k={"GT": 0.0, "RE": 0.0, "R1": 0.75, "R2": 0.95, "R3": 1.0, "RC": 1.0}),
    FLUSH={}, FLUSH_AS={"front": "S3", "rear": "S2"},
    PLATE_W=0.52, PLATE_DEPTH=0.012,
    PLATE_REST={},                  # end -> the kind round a plate off the paint ("lip")
    POLY_KINDS=False,               # a polygon cap cell takes a whole-cell kind= rule too
    MIRROR_SOLID=None,              # (car, level, sign) -> a mirror of the spec's own
    TUBE_CELLS=(), TOP_GLASS={}, STOP_LAMP=None, COWL_SEG=None,
    # kind -> (rect, material): its faces squeeze onto that uniform patch, so
    # their edge is the mesh's own and no neighbour finds them in its island
    FLAT_KINDS={"sail": ("R_SAIL", "sail")},
    # (share, z): a painted face above z seen by its island at less than this
    # share of its area lies on R_FLAT_PAINT by its own plane: plain paint
    # under a sound tangent frame, where the projection squeezed its texels
    # to a sliver and its highlight broke up
    SQUEEZED=None,
    TIP_STATION=None,               # the station a lamp's tip ends at: the second, or named
    FLAT_STATIONS=(), STRIP_COLS={}, WIDE_SILL={}, CREASE={},
    GLASS_ISLAND={32: "glass_ws", 33: "glass_side", 34: "glass_side", 35: "glass_tg"},
    GLASS_BAND_LEVELS=(2,),         # tiers whose side glass is one band a side
    CORE=(1.2, 0.70),               # the body's core line: |y| at most, z
    ARCH_SIDES={0: 18, 1: 5}, ARCH_ARC=(-36.0, 216.0), ARCH_OUT=1.10, ARCH_FOOT=-0.05,
    LENS_CELL=(192, 96), LENS_MAX=(176, 84),
    AXLE_SIDES=5,
    MIRROR_REPEATER={0: (2, 5), 1: (2, 3)},   # the end's front corners: the repeater's
    EXTRAS={}, RAIL_ROW="R1",
    WIPER=None, TAILPIPE=None, FIN=None,
    LEVELS_BUILT=(0, 1, 2, 3),
    CREASE_DEG=50.0,                # an edge sharper than this shades as a crease
    # None, or level -> a rule for smooth_normals(): where a few long faces
    # carry a tight bend (a rear pillar running into the corner), the
    # averaged vertex normals swing from face to face and the highlight
    # crumples; there the painted skin takes authored normals instead
    SMOOTH_NORMALS=None,
    LENS_DEPTH=0.045,               # a lens no deeper along its facing: the validator's
)


# ================================================================ helpers
def pchip(xs, ys, x):
    """Monotone cubic interpolation (Fritsch-Carlson), clamped at the ends."""
    xs = np.asarray(xs, float)
    ys = np.asarray(ys, float)
    h = np.diff(xs)
    d = np.diff(ys) / h
    m = np.zeros_like(ys)
    m[0], m[-1] = d[0], d[-1]
    for k in range(1, len(xs) - 1):
        if d[k - 1] * d[k] > 0:
            w1, w2 = 2 * h[k] + h[k - 1], h[k] + 2 * h[k - 1]
            m[k] = (w1 + w2) / (w1 / d[k - 1] + w2 / d[k])
    x = min(max(float(x), xs[0]), xs[-1])
    k = min(int(np.searchsorted(xs, x, side="right")) - 1, len(xs) - 2)
    t = (x - xs[k]) / h[k]
    h00, h10 = 2 * t ** 3 - 3 * t ** 2 + 1, t ** 3 - 2 * t ** 2 + t
    h01, h11 = -2 * t ** 3 + 3 * t ** 2, t ** 3 - t ** 2
    return float(h00 * ys[k] + h10 * h[k] * m[k] + h01 * ys[k + 1] + h11 * h[k] * m[k + 1])


def smoothstep(e0, e1, x):
    t = min(max((x - e0) / (e1 - e0), 0.0), 1.0)
    return t * t * (3 - 2 * t)


def tab(t, s):
    """A profile table ((s, value), ...) at s."""
    return pchip([a for a, _ in t], [b for _, b in t], s)


def pillar_s(re0, re1, width, z):
    """s at height z of a line parallel to the pillar edge from re0 to re1
    (each (s, z)), *width* behind it: the side glass's front edge beside an
    A-pillar of constant width."""
    slope = (re1[1] - re0[1]) / (re1[0] - re0[0])
    drop = width * math.hypot(1.0, slope)
    return re0[0] + (z - re0[1] + drop) / slope


class Face:
    __slots__ = ("pts", "kind", "surface", "paint", "smooth", "island", "uv", "lens", "part")

    def __init__(self, pts, kind, surface=0, paint=False, smooth=True, island=None):
        self.pts = [tuple(float(c) for c in p) for p in pts]
        self.kind, self.surface, self.paint = kind, int(surface), bool(paint)
        self.smooth, self.island = smooth, island
        self.uv, self.lens, self.part = None, None, None

    def normal(self):
        p = np.array(self.pts)
        n = np.zeros(3)
        for k in range(1, len(p) - 1):
            n += np.cross(p[k] - p[0], p[k + 1] - p[0])
        ln = np.linalg.norm(n)
        return n / ln if ln > 0 else n

    def centre(self):
        return tuple(np.mean(np.array(self.pts), axis=0))


class Faces(list):
    """A face list that knows its tier (a body's)."""
    level = 0


def bil(q, a, b):
    """Bilinear point of quad q = (p00, p10, p11, p01) at (a, b)."""
    p00, p10, p11, p01 = (np.array(c) for c in q)
    return tuple((1 - a) * (1 - b) * p00 + a * (1 - b) * p10 + a * b * p11 + (1 - a) * b * p01)


def sub(q, a0, a1, b0, b1):
    return [bil(q, a0, b0), bil(q, a1, b0), bil(q, a1, b1), bil(q, a0, b1)]


def inset(q, a0, a1, b0, b1, kind, rest="paint"):
    """q with one sub-rectangle [a0, a1] x [b0, b1] of another kind: full
    height strips either side of it, and the column through it cut in
    three (five faces at most)."""
    out = []
    if a0 > 1e-6:
        out.append((sub(q, 0.0, a0, 0.0, 1.0), rest))
    if b0 > 1e-6:
        out.append((sub(q, a0, a1, 0.0, b0), rest))
    out.append((sub(q, a0, a1, b0, b1), kind))
    if b1 < 1 - 1e-6:
        out.append((sub(q, a0, a1, b1, 1.0), rest))
    if a1 < 1 - 1e-6:
        out.append((sub(q, a1, 1.0, 0.0, 1.0), rest))
    return out


def kind_args(k):
    """A kind -> Face kwargs. Kinds: "paint", a trim word, ("lamp", id),
    ("glass", id)."""
    if isinstance(k, tuple):
        what, ident = k
        return dict(kind=what, surface=ident, paint=False)
    return dict(kind=k, surface=0, paint=(k == "paint"))


def side_kind(k, sign):
    """A table's kind for the cell's own side: "ind" is the indicator,
    lamp 4 on the left (sign > 0) and 5 on the right."""
    return ("lamp", 4 if sign > 0 else 5) if k == "ind" else k


def area(f):
    p = np.array(f.pts)
    n = np.zeros(3)
    for k in range(1, len(p) - 1):
        n += np.cross(p[k] - p[0], p[k + 1] - p[0])
    return np.linalg.norm(n) / 2.0


def components(faces):
    """Groups of faces connected through shared corners."""
    key = lambda p: tuple(round(c, 5) for c in p)  # noqa: E731
    parent = list(range(len(faces)))

    def find(a):
        while parent[a] != a:
            parent[a] = parent[parent[a]]
            a = parent[a]
        return a
    by = {}
    for i, f in enumerate(faces):
        for p in f.pts:
            by.setdefault(key(p), []).append(i)
    for ids in by.values():
        for j in ids[1:]:
            a, b = find(ids[0]), find(j)
            if a != b:
                parent[max(a, b)] = min(a, b)
    groups = {}
    for i in range(len(faces)):
        groups.setdefault(find(i), []).append(faces[i])
    return list(groups.values())


def small_uv(rect, f, axes=(1, 2)):
    """A face squeezed onto a small uniform patch: a flat colour."""
    x, y, w, h = rect
    out = []
    for p in f.pts:
        a, b = p[axes[0]], p[axes[1]]
        out.append((x + 2 + (w - 4) * (0.5 + 0.5 * math.sin(a * 7.0)),
                    y + 2 + (h - 4) * (0.5 + 0.5 * math.sin(b * 7.0))))
    return out


def plane_uv(rect, f):
    """A face laid on a small uniform patch by its own plane: a flat colour
    under a sound tangent frame, whichever way the face lies."""
    x, y, w, h = rect
    p = np.array(f.pts, float)
    n = np.array(f.normal(), float)
    t = np.cross(n, np.eye(3)[int(np.argmin(np.abs(n)))])
    t /= np.linalg.norm(t)
    b = np.cross(n, t)
    b /= np.linalg.norm(b)
    q = np.stack([(p - p[0]) @ t, (p - p[0]) @ b], axis=1)
    q -= q.min(axis=0)
    q *= (min(w, h) - 4.0) / max(float(q.max()), 1e-9)
    return [(x + 2.0 + u, y + 2.0 + v) for u, v in q]


def squeezed(f, ppm, share):
    """Whether the face's UVs hold less than *share* of its own area."""
    p, q = np.array(f.pts, float), np.array(f.uv, float)
    a3 = sum(np.linalg.norm(np.cross(p[i] - p[0], p[i + 1] - p[0])) for i in range(1, len(p) - 1))
    a2 = abs(sum(q[k][0] * q[(k + 1) % len(q)][1] - q[(k + 1) % len(q)][0] * q[k][1]
                 for k in range(len(q))))
    return a2 / ppm ** 2 < share * a3


def box(c, ax, hx, at, ht, an, hn, kind, island):
    """A closed box about centre c with half-extents hx, ht, hn along the
    unit axes ax, at, an."""
    c, ax, at, an = (np.array(v, float) for v in (c, ax, at, an))

    def pt(i, j, k):
        return tuple(c + ax * hx * i + at * ht * j + an * hn * k)
    quads = [[pt(-1, -1, -1), pt(1, -1, -1), pt(1, 1, -1), pt(-1, 1, -1)],
             [pt(-1, -1, 1), pt(-1, 1, 1), pt(1, 1, 1), pt(1, -1, 1)],
             [pt(-1, -1, -1), pt(-1, -1, 1), pt(1, -1, 1), pt(1, -1, -1)],
             [pt(-1, 1, -1), pt(1, 1, -1), pt(1, 1, 1), pt(-1, 1, 1)],
             [pt(-1, -1, -1), pt(-1, 1, -1), pt(-1, 1, 1), pt(-1, -1, 1)],
             [pt(1, -1, -1), pt(1, -1, 1), pt(1, 1, 1), pt(1, 1, -1)]]
    return [Face(q, kind, smooth=False, island=island) for q in quads]


class Tier:
    """What a tier keeps: its stations, its tube rows, and per end the cap's
    rows and columns (supersets of the tube's; the end station carries the
    extra points, so the cap meets the tube without a T-junction; where
    STRIP_COLS thins a cap's top strip, only the columns it keeps)."""

    def __init__(self, car, level, stations, rows, cap):
        self.level = level
        self.stations = stations
        self.all_rows = car.ROWS
        self.rows = [r for r in car.ROWS if r in rows]
        self.cap = {end: ([r for r in car.SIDE_ROWS if r in cr],
                          [c for c in car.TOP_ROWS if c in cc])
                    for end, (cr, cc) in cap.items()}
        self.top = {}
        for end, (cr, _cc) in self.cap.items():
            self.top[end] = car.STRIP_COLS.get((level, end, cr[-2])) if len(cr) > 1 else None

    def loop_rows(self, station):
        extra = ()
        if station in ENDS:
            cr, cc = self.cap[ENDS[station]]
            keep = self.top[ENDS[station]]
            extra = tuple(cr) + tuple(c for c in cc if keep is None or c in keep)
        return [r for r in self.all_rows if r in self.rows or r in extra]


_WHOLE = {"rows", "hi", "co", "cols", "levels", "kind"}     # a rule for a whole cell


# ================================================================ the car
class Car:
    """One car's shape from its spec: every upper-case name of *spec* (a
    module, a class or a namespace) over DEFAULTS, and its stations()."""

    def __init__(self, spec):
        for k, v in DEFAULTS.items():
            setattr(self, k, v)
        for k in dir(spec):
            if k.isupper():
                setattr(self, k, getattr(spec, k))
        self.spec = spec
        self.HL = self.L / 2.0
        self.WHEEL_X = self.TRACK / 2.0
        self.IDX = {r: i for i, r in enumerate(self.ROWS)}
        self.WHEELS = [  # part, x, s, steer
            (1, self.WHEEL_X, self.S_AXLE[0], True), (2, -self.WHEEL_X, self.S_AXLE[0], True),
            (3, self.WHEEL_X, self.S_AXLE[1], False), (4, -self.WHEEL_X, self.S_AXLE[1], False),
        ]
        self.L3_BLOCK = {"paint": self.R_L3_PAINT, "lod3_glass": self.R_L3_GLASS,
                         "lod3_under": self.R_L3_UNDER}
        self._stations = None
        self._tiers = None
        self._lens_ref = {}

    # ------------------------------------------------------------ frame
    def P(self, x, s, z):
        """A build-frame point from (x, s, z)."""
        return (float(x), float(s - self.HL), float(z))

    def s_of(self, p):
        return p[1] + self.HL

    def _xsz(self, p):
        return (p[0], self.s_of(p), p[2])

    # ------------------------------------------------------------ profiles
    def belt(self, s):
        return tab(self.BELT, s)

    def bonnet_z(self, s, x):
        """The bonnet: crowned across, with a soft raised centre."""
        h, w = self.BONNET_BULGE
        return tab(self.BONNET_C, s) - self.BONNET_CROWN * x * x + h * math.exp(-(x / w) ** 2)

    def roof_z(self, s, row):
        return tab(self.ROOF_C, s) + self.ROOF_CROWN[row]

    def roof_edge_x(self, s):
        return tab(self.ROOF_EDGE, s)

    def glass_top(self, s):
        return tab(self.GLASS_TOP, s)

    def hw(self, row, s):
        """A side row's half-width at s: the section amidships, tapered in plan
        toward the ends and flared round the arches, never past HW."""
        (f0, f1), (r0, r1) = self.TAPER_S
        w = self.W_MID[row] - self.TAPER_F[row] * (1.0 - smoothstep(f0, f1, s)) \
            - self.TAPER_R[row] * smoothstep(r0, r1, s)
        fl = self.FLARE.get(row, 0.0)
        if fl:
            w += fl * max(math.exp(-((s - self.S_AXLE[0]) / self.FLARE_LEN[row]) ** 2),
                          math.exp(-((s - self.S_AXLE[1]) / self.FLARE_LEN[row]) ** 2))
        return min(w, self.HW)

    def z_side(self, row, s):
        """A side row's height at a straight-side station s."""
        if row == self.BELT_ROW:
            return self.belt(s)
        crease = row == self.CREASE_ROW
        zm = self.belt(s) - self.SHOULDER if crease else self.Z_MID[row]
        zf, zr = self.cap_ze("front", row), self.cap_ze("rear", row)
        b = self.Z_BLEND
        # (the crease leaves the lamp's foot for its place under the belt by
        # the front axle, clear of the row over the arch)
        z = zf + (zm - zf) * smoothstep(b["front"][0], b["crease"] if crease else b["front"][1], s)
        return z + (zr - z) * smoothstep(b["rear"][0], b["rear"][1], s)

    def gb_x(self, s):
        """The side glass's foot: a narrow painted shoulder inside the belt."""
        return min(self.GB_X[0], self.hw(self.BELT_ROW, s) - self.GB_X[1])

    # ------------------------------------------------------------ caps
    # A tier whose cap keeps no row on the bumper's foremost line stands one
    # of its rows there instead, so every tier has the plan box: FLUSH,
    # (level, end) -> that row, which takes the plan of the end's foremost
    # row (FLUSH_AS).
    def _cap_row(self, end, row, level=0):
        flush = self.FLUSH.get((level, end)) == row
        return self.CAP[end]["rows"][self.FLUSH_AS[end] if flush else row]

    def cap_d(self, end, row, level=0):
        """Distance from the bumper line at which the row reaches the side."""
        return self._cap_row(end, row, level)[4]

    def cap_s_side(self, end, row, level=0):
        d = self.cap_d(end, row, level)
        return d if end == "front" else self.L - d

    def cap_w(self, end, row, level=0):
        """The row's half-width where it reaches the body side."""
        return self.hw(row, self.cap_s_side(end, row, level))

    def cap_ze(self, end, row):
        ze = self.CAP[end]["rows"][row][1]
        return self.belt(self.cap_s_side(end, row)) if ze is None else ze

    def cap_s(self, end, row, x, level=0):
        """s of the row's plan outline at x: bowed across the face, a
        superellipse round the corner, tangent to the side at x = W."""
        _zc, _ze, sb, bow, d, n = self._cap_row(end, row, level)
        r = min(abs(x) / self.cap_w(end, row, level), 1.0)
        ds = sb + bow * r * r + (d - sb - bow) * (1.0 - (1.0 - r ** n) ** (1.0 / n))
        return ds if end == "front" else self.L - ds

    def cap_z(self, end, row, x):
        """A cap row's height at x: level across the face, climbing (or
        falling) to its side height round the corner."""
        zc = self.CAP[end]["rows"][row][0]
        r = min(abs(x) / self.cap_w(end, row), 1.0)
        rise = self.CAP[end]["rise"].get(row, self.CAP[end]["rise_default"])
        return zc + (self.cap_ze(end, row) - zc) * r ** rise

    def cap_x(self, end, row, col, level=0):
        """x of column *col* on row *row*."""
        w = self.cap_w(end, row, level)
        if col == "SIDE":
            return w
        spec = self.CAP[end]
        if col in spec["inner"]:
            v = spec["inner"][col]
            return v[row] if isinstance(v, dict) else v
        xre = spec["inner"]["RE"][row]
        return xre + (w - xre) * math.sin(math.radians(spec["outer"][col]))

    def cap_point(self, end, row, col, sign=1, level=0):
        x = self.cap_x(end, row, col, level)
        return self.P(sign * x, self.cap_s(end, row, x, level), self.cap_z(end, row, x))

    # ------------------------------------------------------------ stations
    def cap_station(self, end):
        """F0 or R0: the cap's boundary, its side rows where they reach the
        body side and its top rows along the cap's upper edge."""
        d = {r: self._xsz(self.cap_point(end, r, "SIDE")) for r in self.SIDE_ROWS}
        d.update({r: self._xsz(self.cap_point(end, self.BELT_ROW, r)) for r in self.TOP_ROWS})
        return d

    def side_part(self, s, rows=None, shift=None):
        shift = shift or {}
        return {r: (self.hw(r, s + shift.get(r, 0.0)), s + shift.get(r, 0.0),
                    self.z_side(r, s + shift.get(r, 0.0)))
                for r in (rows or self.SIDE_ROWS)}

    def roof_part(self, s, rows=("RE", "R1", "R2", "R3", "RC")):
        out = {}
        for r in rows:
            x = self.roof_edge_x(s) if r == "RE" else self.ROOF_X[r]
            out[r] = (x, s, self.roof_z(s, r))
        return out

    def gb(self, s):
        return (self.gb_x(s), s, self.belt(s) + self.GB_LIFT)

    def gt(self, s, x=None):
        return (self.GT_X if x is None else x, s, tab(self.GLASS_TOP, s))

    def bonnet(self, f0, cw, f):
        """A station across the bonnet at fraction f from the leading edge
        (F0) to the cowl (CW); or across a boot deck, from its trailing
        edge (R0) to the rear glass's foot."""
        d = {}
        for r in self.SIDE_ROWS:
            s = f0[r][1] + (cw[r][1] - f0[r][1]) * f
            d[r] = (self.hw(r, s), s, self.z_side(r, s))
        for r in self.TOP_ROWS:
            if r not in cw:
                continue
            (x0, s0, z0), (x1, s1, z1) = f0[r], cw[r]
            x, s = x0 + (x1 - x0) * f, s0 + (s1 - s0) * f
            bz = self.bonnet_z
            if r == "GB":
                # the wing top: the bonnet's edge, rolling down to the belt
                z = bz(s, x) + (z0 - bz(s0, x0)) * (1 - f) + (z1 - bz(s1, x1)) * f
            else:
                z = bz(s, x) + (z0 - bz(s0, x0)) * (1 - f) ** 2 \
                    + (z1 - bz(s1, x1)) * f ** 2
            d[r] = (x, s, z)
        return d

    def roll(self, f0, cw, f, side):
        """The roll station just behind the leading edge: the bonnet's lip
        turns up instead of meeting the lamps at a corner. Its side rows
        stand *side*[row] behind F0's and rake."""
        d = self.bonnet(f0, cw, f)
        for r in self.SIDE_ROWS:
            s = f0[r][1] + side[r]
            d[r] = (self.hw(r, s), s, self.z_side(r, s))
        return d

    def screen(self, cw, hd, f, s_side, f_gt=None):
        """A station across the windscreen at fraction f from the cowl to the
        header; the A-pillar rows (GT, RE) climb with it, the belt and the side
        rows stay at s_side."""
        sc = self.SCREEN
        d = self.side_part(s_side)
        d["GB"] = self.gb(s_side)
        bulge = sc["bulge"] * math.sin(math.pi * f)
        for r in ("GT", "RE", "R1", "R2", "R3", "RC"):
            (x0, s0, z0), (x1, s1, z1) = cw[r], hd[r]
            g = f_gt if (r == "GT" and f_gt is not None) else f
            x, s, z = x0 + (x1 - x0) * g, s0 + (s1 - s0) * g, z0 + (z1 - z0) * g
            k = sc["k"][r]
            # the screen bows outward, along its normal in (s, z)
            s -= sc["normal"][0] * bulge * k
            z += sc["normal"][1] * bulge * k
            if r in ("GT", "RE"):
                x += sc["bow"] * math.sin(math.pi * g)
            d[r] = (x, s, z)
        return d

    def key_stations(self):
        """Every LOD0 station as (name, {row: (x, s, z)}) for the x >= 0 half,
        front to rear: the spec's table, the roof's spare rows dropped and
        the door row added where the tables say."""
        if self._stations is None:
            st = list(self.spec.stations(self))
            for name, d in st:
                if name in self.ROOF_STATIONS:
                    for r in self.ROOF_SPARE:
                        d.pop(r, None)
                if name in self.DOOR_STATIONS:
                    (x4, s4, z4), (x5, s5, z5) = d["S4"], d[self.CREASE_ROW]
                    z = z5 - self.DOOR_DROP
                    f = (z - z4) / (z5 - z4)
                    d[self.DOOR_ROW] = (min(x4 + (x5 - x4) * f + self.DOOR_SWELL, self.HW),
                                        s4 + (s5 - s4) * f, z)
            self._stations = st
        return self._stations

    @property
    def tiers(self):
        if self._tiers is None:
            names = [n for n, _ in self.key_stations()]
            self._tiers = {lv: Tier(self, lv, names if st is None else st, rows, cap)
                           for lv, (st, rows, cap) in self.TIERS.items()}
        return self._tiers

    # ------------------------------------------------------------ body
    def station_points(self, level):
        tier = self.tiers[level]
        names = dict(self.key_stations())
        out = []
        for n in tier.stations:
            half = dict(names[n])
            low = tier.rows[0]
            if level in self.WIDE_SILL and n not in ENDS:
                x, s, z = half[low]
                half[low] = (self.WIDE_SILL[level], s, z)
            if n in ENDS:
                end = ENDS[n]
                r = self.FLUSH.get((level, end))
                if r:
                    half[r] = self._xsz(self.cap_point(end, r, "SIDE", level=level))
            rows = tier.loop_rows(n)
            out.append((n, {r: half[r] for r in rows if r in half}))
        return out

    def body_faces(self, level):
        tier = self.tiers[level]
        stations = self.station_points(level)
        IDX, P = self.IDX, self.P
        faces = []
        for (na, ha), (nb, hb) in zip(stations[:-1], stations[1:]):
            # the rows both stations carry: a row one of them lacks (the cap's
            # corner columns, the roof's spare rows) ends there as a point of
            # the cell's polygon
            major = [r for r in tier.rows if r in ha and r in hb]
            for sign in (-1, 1):
                for lo, hi in zip(major[:-1], major[1:]):
                    def pts(h, rows):
                        return [P(sign * h[r][0] if r != "RC" else 0.0, h[r][1], h[r][2])
                                for r in rows]
                    ra = [r for r in self.ROWS if r in ha and IDX[lo] <= IDX[r] <= IDX[hi]]
                    rb = [r for r in self.ROWS if r in hb and IDX[lo] <= IDX[r] <= IDX[hi]]
                    poly = pts(ha, ra) + pts(hb, rb)[::-1]
                    q = None
                    if len(ra) == 2 and len(rb) == 2:
                        q = (poly[0], poly[3], poly[2], poly[1])   # a along, b up
                    for p, kd in self.tube_cell(level, (na, nb), (lo, hi), sign, q, poly):
                        f = Face(p, **kind_args(kd))
                        if (lo, hi) == ("GT", "RE") and f.kind == "paint" \
                                and na not in self.FLAT_STATIONS:
                            # the pillars and the roof's side (not the bonnet's
                            # strip ahead of the cowl, nor a boot deck's):
                            # always the side island, whatever their slope
                            f.island = "side_l" if sign > 0 else "side_r"
                        faces.append(f)
            # the underside strip, sill to sill
            a, b = ha[major[0]], hb[major[0]]
            faces.append(Face([P(-a[0], a[1], a[2]), P(a[0], a[1], a[2]), P(b[0], b[1], b[2]),
                               P(-b[0], b[1], b[2])], "under", smooth=False, island="under"))
        for end in ("front", "rear"):
            faces += self.cap_faces(end, tier)
        return faces

    def tube_cell(self, level, seg, pair, sign, q, poly):
        """Faces of one tube cell. q is the quad (a along the length, b from the
        lower row up) when the cell has four corners, else None (a polygon at
        an end station with the cap's extra points).

        TUBE_CELLS rules come first (the first that matches): each a dict
        with any of rows=(lo, hi), hi=, seg=(a, b), seg0=, levels=, and its
        kind; cut="taper" gives the kind the triangle on the second
        station's edge that runs out to a point on the upper row (a lamp's
        wrap), cut="tip" the triangle from the first station's upper cell
        edge to tip_s() (lamp_tip()). Then the sill, COWL_SEG, the side
        glass band (SIDE_GLASS[level]: segment -> kind, paint otherwise),
        and over the roof TOP_GLASS and STOP_LAMP."""
        lo, hi = pair
        IDX = self.IDX
        k = "paint"
        if pair == self.SILL:
            k = "lip"                       # the black sill trim and bumper lips
        for r in self.TUBE_CELLS:
            if ("rows" in r and r["rows"] != pair) or ("hi" in r and r["hi"] != hi) \
                    or ("seg" in r and r["seg"] != seg) or ("seg0" in r and r["seg0"] != seg[0]) \
                    or ("levels" in r and level not in r["levels"]):
                continue
            kd = side_kind(r["kind"], sign)
            cut = r.get("cut")
            if cut == "taper":
                if q is None:
                    continue
                return [([q[1], q[2], q[3]], kd), ([q[0], q[1], q[3]], "paint")]
            if cut == "tip":
                return self.lamp_tip(poly, kd)
            return [(poly, kd)]
        if seg == self.COWL_SEG and IDX[lo] >= IDX["RE"]:
            k = "lip"                       # the cowl panel under the wipers
        if pair == ("GB", "GT") or (level >= 1 and pair == (self.BELT_ROW, "GT")):
            k = self.SIDE_GLASS[level].get(seg, "paint")
        if IDX[lo] >= IDX["RE" if level < 2 else "GT"]:
            st = self.STOP_LAMP
            if seg in self.TOP_GLASS:
                k = self.TOP_GLASS[seg]
            elif st and seg == st["seg"] and hi == "RC":
                if lo == "R3":
                    k = st["kind"]
                elif q is not None:
                    # the high-mounted stop lamp: the inner part of a wider cell,
                    # kept inside the LOD0 lens
                    b0 = 1.0 - st["half"] / max(abs(q[0][0]), abs(q[1][0]), 1e-6)
                    a0, a1 = st["a"][0] if level == 0 else st["a"][1]
                    return inset(q, a0, a1, b0, 1.0, st["kind"])
        return [(poly, k)]

    def tip_s(self):
        """Where the headlamp's end meets the shoulder line: on LOD0's roll
        station, the second (or TIP_STATION)."""
        st = self.key_stations()
        d = dict(st)[self.TIP_STATION] if self.TIP_STATION else st[1][1]
        return d[self.BELT_ROW][1]

    def lamp_tip(self, poly, kind):
        """The first side cell under the belt, cut for the headlamp's tip:
        *poly* runs up the front station (lower row, any cap rows, SH) and back
        down the next one. The lamp is the triangle from the lamp's foot (S5)
        and the bonnet's edge (SH) on the front station to a point on the
        shoulder line."""
        n_a = len(poly) - 2                 # points on the front station
        a_pts, b_hi, b_lo = poly[:n_a], poly[n_a], poly[n_a + 1]
        a_hi, a_foot = a_pts[-1], a_pts[-2]
        s0, s1 = self.s_of(a_hi), self.s_of(b_hi)
        f = min(max((self.tip_s() - s0) / (s1 - s0), 0.05), 1.0)
        tip = tuple(np.array(a_hi) + (np.array(b_hi) - np.array(a_hi)) * f)
        rest = a_pts[:-1][::-1] + [b_lo, b_hi] + ([tip] if f < 1.0 - 1e-6 else [])
        return [([a_foot, tip, a_hi], kind), (rest, "paint")]

    def cap_faces(self, end, tier):
        rows, cols = tier.cap[end]
        half = cols[::-1] + ["SIDE"]                      # RC .. SIDE
        across = [(c, -1) for c in half[::-1] if c != "RC"] + [("RC", 0)] \
            + [(c, 1) for c in half[1:]]

        def strip_cols(i):
            keep = self.STRIP_COLS.get((tier.level, end, rows[i]))
            return [j for j, (c, _s) in enumerate(across) if keep is None or c in keep]

        # the points each row needs: the columns of the strips below and above
        need = []
        for i in range(len(rows)):
            js = set()
            for k in (i - 1, i):
                if 0 <= k < len(rows) - 1:
                    js |= set(strip_cols(k))
            need.append(sorted(js))
        grid = {}
        for i, r in enumerate(rows):
            for j in need[i]:
                c, sg = across[j]
                if c != "RC":
                    grid[i, j] = self.cap_point(end, r, c, sg if sg else 1, tier.level)
                else:
                    p = self.cap_point(end, r, "RC", level=tier.level)
                    grid[i, j] = (0.0, p[1], p[2])
        faces = []
        for i in range(len(rows) - 1):
            js = strip_cols(i)
            for j0, j1 in zip(js[:-1], js[1:]):
                (c0, s0), (c1, s1) = across[j0], across[j1]
                sign = s0 if s0 else s1
                col = (c0, c1) if sign > 0 else (c1, c0)      # inner column first
                low = [grid[i, j] for j in need[i] if j0 <= j <= j1]
                up = [grid[i + 1, j] for j in need[i + 1] if j0 <= j <= j1]
                if len(low) == 2 and len(up) == 2:
                    q = [low[0], low[1], up[1], up[0]]
                    if sign < 0:
                        q = [q[1], q[0], q[3], q[2]]          # a from the inner column out
                    for pts, kd in self.cap_cell(end, tier.level, (rows[i], rows[i + 1]), col,
                                                 sign, q):
                        faces.append(Face(pts, **kind_args(kd)))
                else:
                    kd = self.cap_cell(end, tier.level, (rows[i], rows[i + 1]), col, sign, None)
                    poly = low + up[::-1]
                    faces.append(Face(poly, **kind_args(kd)))
        faces.append(Face([grid[0, j] for j in need[0]][::-1], "under", smooth=False,
                          island="under"))
        return faces

    def _fractions(self, end, q, lo, hi, x0, x1, z0, z1):
        """a, b fractions of a cap cell for an x and z range (rows are level)."""
        zl, zh = self.cap_z(end, lo, abs(q[0][0])), self.cap_z(end, hi, abs(q[3][0]))
        xa, xb = abs(q[0][0]), abs(q[1][0])
        return ((x0 - xa) / (xb - xa), (x1 - xa) / (xb - xa),
                (z0 - zl) / (zh - zl), (z1 - zl) / (zh - zl))

    def cap_cell(self, end, level, rowpair, col, sign, q):
        """Faces of one cap cell, q = (inner-lower, outer-lower, outer-upper,
        inner-upper), or its kind alone where the cell is a polygon (q None).

        The sill strip is the lip; the plate (PLATE_Z[end], PLATE_W) is cut
        into the cells it crosses, in a recess on LOD0. Then CAP_CELLS[end],
        the first rule that matches: a dict with any of rows=(lo, hi), hi=,
        co=(outer columns), cols=(inner, outer), levels=, and

        * kind= the whole cell;
        * split_a=(a, inner kind, outer kind), split_b=(b, lower, upper),
          stack=((b, kind), ...) from the foot up, each to its b;
        * inset=(a0, a1, b0, b1) with kind= and rest=;
        * rect=(x0, x1, z0, z1) with kind=: the cell that holds the
          rectangle, cut to it, on the left; on the right other= on
          other_levels; shrink= draws it in on the coarser tiers.

        A polygon is paint, or with POLY_KINDS the kind of the first
        whole-cell rule that matches it; PLATE_REST[end] is the kind of
        the cells round the plate where that is not paint."""
        lo, hi = rowpair
        ci, co = col
        left = sign > 0
        front = end == "front"
        if rowpair == self.SILL:
            return [(q, "lip")] if q is not None else "lip"
        if q is None:
            if self.POLY_KINDS:
                for r in self.CAP_CELLS[end]:
                    if set(r) <= _WHOLE and not (
                            ("rows" in r and r["rows"] != rowpair) or ("hi" in r and r["hi"] != hi)
                            or ("co" in r and co not in r["co"])
                            or ("cols" in r and r["cols"] != col)
                            or ("levels" in r and level not in r["levels"])):
                        return side_kind(r["kind"], sign)
            return "paint"
        pz0, pz1 = self.PLATE_Z[end]
        zl, zh = self.CAP[end]["rows"][lo][0], self.CAP[end]["rows"][hi][0]
        xa, xb = abs(q[0][0]), abs(q[1][0])
        pw = self.PLATE_W
        if level < 2 and zl <= pz0 + 1e-6 and zh >= pz1 - 1e-6 and xa < pw / 2 - 1e-3:
            rest = self.PLATE_REST.get(end, "paint")
            b0, b1 = max((pz0 - zl) / (zh - zl), 0.0), min((pz1 - zl) / (zh - zl), 1.0)

            def a_at(b):
                # the plate's edge is upright, whatever the cell's side edges do
                x0 = abs(q[0][0]) + (abs(q[3][0]) - abs(q[0][0])) * b
                x1 = abs(q[1][0]) + (abs(q[2][0]) - abs(q[1][0])) * b
                a = min(1.0, (pw / 2 - x0) / (x1 - x0))
                return 1.0 if a > 0.995 else a
            a0_, a1_ = a_at(b0), a_at(b1)
            out = []
            if b0 > 1e-6:
                out.append((sub(q, 0, 1, 0, b0), rest))
            pl = [bil(q, 0, b0), bil(q, a0_, b0), bil(q, a1_, b1), bil(q, 0, b1)]
            if level == 0:
                # the plate sits in a shallow recess: its face set back, black
                # walls above, below and at its outer end (none on the centre line)
                pp = np.array(pl)
                n = np.cross(pp[1] - pp[0], pp[3] - pp[0])
                n[0] = 0.0                  # straight back: the halves meet on the centre line
                n /= np.linalg.norm(n)
                if (n[1] > 0) == front:
                    n = -n
                back = [tuple(v - n * self.PLATE_DEPTH) for v in pp]
                for i, j in ((0, 1), (1, 2), (2, 3)):
                    out.append(([pl[i], pl[j], back[j], back[i]], "lip"))
                pl = back
            out.append((pl, "plate"))
            if a0_ < 1 - 1e-6 or a1_ < 1 - 1e-6:
                out.append(([bil(q, a0_, b0), bil(q, 1, b0), bil(q, 1, b1), bil(q, a1_, b1)],
                            rest))
            if b1 < 1 - 1e-6:
                out.append((sub(q, 0, 1, b1, 1), rest))
            return out
        for r in self.CAP_CELLS[end]:
            if ("rows" in r and r["rows"] != rowpair) or ("hi" in r and r["hi"] != hi) \
                    or ("co" in r and co not in r["co"]) or ("cols" in r and r["cols"] != col) \
                    or ("levels" in r and level not in r["levels"]):
                continue
            if "rect" in r:
                x0, x1, z0, z1 = r["rect"]
                if not (zl <= z0 and zh >= z1 and xa <= x0 and xb >= 0.5 * (x0 + x1)
                        and (left or level in r.get("other_levels", ()))):
                    continue
                a0, a1, b0, b1 = self._fractions(end, q, lo, hi, *r["rect"])
                if level and r.get("shrink"):
                    m = r["shrink"] * (a1 - a0)
                    a0, a1 = a0 + m, a1 - m
                    m = r["shrink"] * (b1 - b0)
                    b0, b1 = b0 + m, b1 - m
                return inset(q, a0, a1, b0, b1, r["kind"] if left else r["other"])
            if "split_a" in r:
                a, ki, ko = r["split_a"]
                return [(sub(q, 0, a, 0, 1), side_kind(ki, sign)),
                        (sub(q, a, 1, 0, 1), side_kind(ko, sign))]
            if "split_b" in r:
                b, kl, ku = r["split_b"]
                return [(sub(q, 0, 1, 0, b), side_kind(kl, sign)),
                        (sub(q, 0, 1, b, 1), side_kind(ku, sign))]
            if "stack" in r:
                out, b0 = [], 0.0
                for b1, kd in r["stack"]:
                    out.append((sub(q, 0, 1, b0, b1), side_kind(kd, sign)))
                    b0 = b1
                return out
            if "inset" in r:
                return inset(q, *r["inset"], side_kind(r["kind"], sign),
                             rest=r.get("rest", "paint"))
            return [(q, side_kind(r["kind"], sign))]
        return [(q, "paint")]

    # ------------------------------------------------------------ cutters
    def arch_cutter(self, axle, sign, level):
        """The closed prism a wheel arch is cut with: the opening's arc (in s, z)
        from just under the body round over the top, closed below the ground,
        from the liner wall at |x| = LINER_X to outside the body."""
        P = self.P
        sc = self.S_AXLE[axle]
        zc = self.WHEEL_R + self.ARCH_DZ
        n = self.ARCH_SIDES.get(level, 5)
        a0, a1 = math.radians(self.ARCH_ARC[0]), math.radians(self.ARCH_ARC[1])
        arc = [(sc + self.ARCH_R * math.cos(a0 + (a1 - a0) * k / n),
                zc + self.ARCH_R * math.sin(a0 + (a1 - a0) * k / n)) for k in range(n + 1)]
        poly = arc + [(arc[-1][0], self.ARCH_FOOT), (arc[0][0], self.ARCH_FOOT)]
        xi, xo = sign * self.LINER_X, sign * self.ARCH_OUT
        faces = []
        m = len(poly)
        for k in range(m):
            (s0, z0), (s1, z1) = poly[k], poly[(k + 1) % m]
            faces.append(Face([P(xi, s0, z0), P(xo, s0, z0), P(xo, s1, z1), P(xi, s1, z1)],
                              "liner", smooth=False, island="under"))
        faces.append(Face([P(xi, s, z) for s, z in poly], "liner", smooth=False, island="under"))
        faces.append(Face([P(xo, s, z) for s, z in poly[::-1]], "liner", smooth=False,
                          island="under"))
        return faces

    # ------------------------------------------------------------ islands
    def island_of(self, face):
        if face.island:
            return face.island
        if face.kind == "glass":
            return self.GLASS_ISLAND[face.surface]
        if face.kind == "lamp":
            return "lens"
        if face.kind == "plate":
            return "plate"
        n = self.outward(face)
        k = int(np.argmax(np.abs(n)))
        if k == 0:
            return "side_l" if n[0] > 0 else "side_r"
        if k == 1:
            return "front" if n[1] < 0 else "rear"
        return "top" if n[2] > 0 else "under"

    def outward(self, face):
        """The face's unit normal, turned away from the body's core line: the
        faces are wound as built, and Build lets Blender orient them."""
        n = face.normal()
        c = np.array(face.centre())
        ymax, z = self.CORE
        core = np.array((0.0, min(max(c[1], -ymax), ymax), z))
        return n if n @ (c - core) >= 0 else -n

    def project(self, island, p):
        """Atlas pixel (u, v) of build-frame point p in a projected island."""
        x, y, z = p
        s = y + self.HL
        PPM, pj = self.PPM, self.PROJ
        if island in ("side_l", "side_r"):
            r = self.R_SIDE_L if island == "side_l" else self.R_SIDE_R
            u = s * PPM if island == "side_l" else (self.L - s) * PPM
            return (r[0] + 1 + u, r[1] + 1 + z * PPM)
        if island == "top":
            return (self.R_TOP[0] + 1 + s * PPM, self.R_TOP[1] + 1 + abs(x) * PPM)
        if island == "front":
            r = self.R_FRONT
            return (r[0] + 1 + abs(x) * PPM, r[1] + 1 + (z - pj["front_z"]) * PPM)
        if island == "rear":
            r = self.R_REAR
            return (r[0] + 1 + abs(x) * PPM, r[1] + 1 + (z - pj["rear_z"]) * PPM)
        if island == "under":
            r = self.R_UNDER
            ux, uw = pj["under"]
            return (r[0] + 2 + (x + ux) / uw * (r[2] - 4),
                    r[1] + 2 + s / self.L * (r[3] - 4))
        if island in ("glass_side", "glass_band"):
            r = self.R_GLASS_SIDE if island == "glass_side" else self.R_GLASS_BAND
            s0, z0 = pj["glass_side"]
            return (r[0] + 2 + (s - s0) * PPM, r[1] + 2 + (z - z0) * PPM)
        if island in ("glass_ws", "glass_tg"):
            r = self.R_GLASS_WS if island == "glass_ws" else self.R_GLASS_TG
            (s0, z0), (ks, kz) = pj[island]
            v = (s - s0) * ks + (z - z0) * kz
            return (r[0] + r[2] / 2.0 + x * PPM, r[1] + 2 + v * PPM)
        raise KeyError(island)

    def _group_uvs(self, faces, pick, rect):
        """Planar-map each connected group of picked faces onto *rect*, by
        the group's own mean plane: a plate, a fog lamp."""
        sel = [f for f in faces if pick(f)]
        for grp in components(sel):
            pts = np.array([p for f in grp for p in f.pts])
            u, v = self._plane(grp)
            pu, pv = pts @ u, pts @ v
            rx, ry, rw, rh = rect
            for f in grp:
                q = np.array(f.pts)
                f.uv = [(rx + 1 + (a - pu.min()) / (pu.max() - pu.min()) * (rw - 2),
                         ry + 1 + (b - pv.min()) / (pv.max() - pv.min()) * (rh - 2))
                        for a, b in zip(q @ u, q @ v)]

    def facing(self, grp):
        """A face group's unit outward facing, area-weighted."""
        n = sum((self.outward(f) * area(f) for f in grp), np.zeros(3))
        return n / np.linalg.norm(n)

    def _plane(self, grp):
        """(u, v): the axes of a face group's mean plane, u level."""
        n = self.facing(grp)
        u = np.cross((0, 0, 1.0), n)
        if np.linalg.norm(u) < 1e-6:
            u = np.array((1.0, 0.0, 0.0))
        u /= np.linalg.norm(u)
        return u, np.cross(n, u)

    # ------------------------------------------------------------ wheels
    def wheel_faces(self, level, outward):
        """One wheel in its own frame (centre at the origin, axis along X), as
        faces with UVs: the tyre's crown and shoulders on the tread strip, the
        sidewall and rim on the wheel-face square, the inner face on its patch.
        *outward* +1 for a left wheel, -1 for a right one. A corner of the tread
        sits at the very bottom."""
        n = self.WHEEL_SIDES[level]
        prof = [(x * outward, r) for x, r in self.WHEEL_PROFILE[level]]
        ang = [-math.pi / 2 + 2 * math.pi * k / n for k in range(n)]
        ring = [(math.cos(a), math.sin(a)) for a in ang]
        t0, t1 = self.TREAD_SEGS[level]
        arc = [0.0]
        for (x0, r0), (x1, r1) in zip(prof[t0:t1], prof[t0 + 1:t1 + 1]):
            arc.append(arc[-1] + math.hypot(x1 - x0, r1 - r0))
        tx, ty, tw, th = self.R_TREAD

        def face_uv(p, rect=self.R_WHEEL_FACE):
            x, y, w, h = rect
            k = (w / 2.0 - 1.0) / self.WHEEL_R
            return (x + w / 2.0 + p[1] * k, y + h / 2.0 + p[2] * k)
        faces = []
        for j in range(len(prof) - 1):
            (x0, r0), (x1, r1) = prof[j], prof[j + 1]
            tread = t0 <= j < t1
            for k in range(n):
                (c0, s0), (c1, s1) = ring[k], ring[(k + 1) % n]
                q = [(x0, r0 * c0, r0 * s0), (x0, r0 * c1, r0 * s1),
                     (x1, r1 * c1, r1 * s1), (x1, r1 * c0, r1 * s0)]
                f = Face(q, "tyre" if j < len(prof) - 2 or level else "rim", smooth=True,
                         island="wheel")
                if tread:
                    va = ty + 1 + (th - 2) * arc[j - t0] / arc[-1]
                    vb = ty + 1 + (th - 2) * arc[j - t0 + 1] / arc[-1]
                    ua, ub = tx + 2 + (tw - 4) * k / n, tx + 2 + (tw - 4) * (k + 1) / n
                    f.uv = [(ua, va), (ub, va), (ub, vb), (ua, vb)]
                    f.kind = "tread"
                else:
                    f.uv = [face_uv(p) for p in q]
                    f.kind = "tyre" if j < len(prof) - 2 else "rim"
                faces.append(f)
        # the outer face (rim, or a LOD1 prism's whole side) and the inner face
        xo, ro = prof[-1]
        xi, ri = prof[0]
        outer = [(xo, ro * c, ro * s) for c, s in ring]
        f = Face(outer, "rim", smooth=False, island="wheel")
        f.uv = [face_uv(p) for p in outer]
        faces.append(f)
        inner = [(xi, ri * c, ri * s) for c, s in ring][::-1]
        f = Face(inner, "wheel_inner", smooth=False, island="wheel")
        f.uv = [face_uv(p, self.R_WHEEL_INNER) for p in inner]
        faces.append(f)
        return faces

    def axle_faces(self, s):
        """LOD2: an axle's two wheels as one prism through the body, a corner
        on the ground; the tread on the tread strip, the ends on the wheel face."""
        P, R = self.P, self.WHEEL_R
        n = self.AXLE_SIDES
        ring = [(math.cos(-math.pi / 2 + 2 * math.pi * k / n),
                 math.sin(-math.pi / 2 + 2 * math.pi * k / n)) for k in range(n)]
        xo = self.WHEEL_X + self.TYRE_W / 2
        tx, ty, tw, th = self.R_TREAD
        faces = []
        for k in range(n):
            (c0, s0), (c1, s1) = ring[k], ring[(k + 1) % n]
            q = [P(-xo, s + R * c0, R * (1 + s0)), P(xo, s + R * c0, R * (1 + s0)),
                 P(xo, s + R * c1, R * (1 + s1)), P(-xo, s + R * c1, R * (1 + s1))]
            f = Face(q, "tread", smooth=False, island="wheel")
            u0, u1 = tx + 2 + (tw - 4) * k / n, tx + 2 + (tw - 4) * (k + 1) / n
            f.uv = [(u0, ty + 1), (u0, ty + th - 1), (u1, ty + th - 1), (u1, ty + 1)]
            faces.append(f)
        fx, fy, fw, fh = self.R_WHEEL_FACE
        kf = (fw / 2.0 - 1.0) / R
        for sg in (1, -1):
            pts = [P(sg * xo, s + R * c, R * (1 + si)) for c, si in ring]
            f = Face(pts if sg > 0 else pts[::-1], "rim", smooth=False, island="wheel")
            f.uv = [(fx + fw / 2.0 + (p[1] + self.HL - s) * kf, fy + fh / 2.0 + (p[2] - R) * kf)
                    for p in f.pts]
            faces.append(f)
        return faces

    # ------------------------------------------------------------ mirrors
    def mirror_faces(self, level, sign):
        """A door mirror: MIRROR_SECTION ((ds, dz) round the housing, the
        mirror's face between last and first) lofted through MIRROR_LOFT
        (x, scale, centre (s, z)); the side repeater across its end's front.
        A spec with a mirror of another build gives MIRROR_SOLID instead."""
        if self.MIRROR_SOLID is not None:
            return list(self.MIRROR_SOLID(self, level, sign))
        loft = self.MIRROR_LOFT[level]
        section = self.MIRROR_SECTION[level]
        secs = [[self.P(sign * x, c[0] + k * ds, c[1] + k * dz) for ds, dz in section]
                for x, k, c in loft]
        n = len(section)
        faces = []
        for j in range(len(secs) - 1):
            a, b = secs[j], secs[j + 1]
            for k in range(n):
                q = [a[k], b[k], b[(k + 1) % n], a[(k + 1) % n]]
                glass = (k == n - 1 and j in self.MIRROR_GLASS_SEG[level])
                faces.append(Face(q, "mirror_glass" if glass else "paint", paint=not glass,
                                  smooth=not glass, island="mirror"))
        faces.append(Face(secs[0][::-1], "paint", paint=True, smooth=False, island="mirror"))
        # the outer end: the side repeater across its front
        e = secs[-1]
        k0, k1 = self.MIRROR_REPEATER[level]
        m1 = tuple((np.array(e[k0 - 1]) + np.array(e[k0])) / 2)
        m2 = tuple((np.array(e[k1]) + np.array(e[k1 + 1])) / 2)
        ind = 4 if sign > 0 else 5
        faces.append(Face([m1] + e[k0:k1 + 1] + [m2], "lamp", surface=ind, smooth=False))
        faces.append(Face(e[:k0] + [m1, m2] + e[k1 + 1:], "paint", paint=True, smooth=False,
                          island="mirror"))
        return faces

    # ------------------------------------------------------------ extras
    def rail_faces(self, level, sign):
        """A roof rail: RAIL_SECTION lofted through RAIL_STATIONS (s, lift
        over the roof row under it, RAIL_ROW) at x = RAIL_X."""
        secs = []
        for s, lift in self.RAIL_STATIONS[level]:
            zb = self.roof_z(s, self.RAIL_ROW) + lift
            secs.append([self.P(sign * (self.RAIL_X + dx), s, zb + dz)
                         for dx, dz in self.RAIL_SECTION[level]])
        n = len(self.RAIL_SECTION[level])
        faces = []
        for a, b in zip(secs[:-1], secs[1:]):
            for k in range(n):
                faces.append(Face([a[k], b[k], b[(k + 1) % n], a[(k + 1) % n]], "rail",
                                  smooth=False, island="rail"))
        faces.append(Face(secs[0][::-1], "rail", smooth=False, island="rail"))
        faces.append(Face(secs[-1], "rail", smooth=False, island="rail"))
        return faces

    def wiper_line(self):
        """(foot, head) of the rear glass on the centre line, each (s, z):
        WIPER's foot and head stations."""
        st = dict(self.key_stations())
        w = self.WIPER
        return (np.array((st[w["foot"]]["RC"][1], st[w["foot"]]["RC"][2])),
                np.array((st[w["head"]]["RC"][1], st[w["head"]]["RC"][2])))

    def wiper_faces(self):
        """The rear wiper: one dark bar a few millimetres off the rear glass,
        parked level above its foot. A closed solid of its own."""
        w = self.WIPER
        a, b = self.wiper_line()
        t = (b - a) / np.linalg.norm(b - a)
        n = np.array((-t[1], t[0]))
        if n[0] < 0:
            n = -n                                                  # outward: rearward and up
        c = a + (b - a) * w["at"] + n * w["off"]
        xm, hx = (w["x"][0] + w["x"][1]) / 2.0, (w["x"][1] - w["x"][0]) / 2.0
        return box(self.P(xm, c[0], c[1]), (1, 0, 0), hx, (0, t[0], t[1]), w["half"][0],
                   (0, n[0], n[1]), w["half"][1], "rail", "rail")

    def fin_faces(self):
        """The aerial's fin on the roof's rear centre line: a dark wedge, its
        foot sunk a few millimetres into the roof."""
        d, P = self.FIN, self.P
        (s0, s1), (st, ht), (hb, hk) = d["s"], d["top"], d["half"]
        z0, z1 = self.roof_z(s0, "RC") - 0.006, self.roof_z(s1, "RC") - 0.006
        zt = self.roof_z(st, "RC") + ht
        a = [P(sg * hb, s0, z0) for sg in (1, -1)]
        b = [P(sg * hb, s1, z1) for sg in (1, -1)]
        c = [P(sg * hk, st, zt) for sg in (1, -1)]
        quads = [[a[0], b[0], c[0]], [a[1], c[1], b[1]], [a[0], c[0], c[1], a[1]],
                 [b[0], b[1], c[1], c[0]], [a[0], a[1], b[1], b[0]]]
        return [Face(q, "rail", smooth=False, island="rail") for q in quads]

    def tailpipe_faces(self):
        """The exhaust under the rear bumper: a dark pipe running back from
        under the floor to a bright tip. One closed prism, its ends dark."""
        d = self.TAILPIPE
        n = d["sides"]
        ring = [(math.cos(2 * math.pi * k / n), math.sin(2 * math.pi * k / n)) for k in range(n)]
        ends = [[self.P(d["x"] + d["r"] * c, s, d["z"] + d["r"] * w) for c, w in ring]
                for s in d["s"]]
        faces = []
        for i, (kind, island) in enumerate((("rail", "rail"), ("mirror_glass", "mirror"))):
            for k in range(n):
                j = (k + 1) % n
                faces.append(Face([ends[i][k], ends[i + 1][k], ends[i + 1][j], ends[i][j]], kind,
                                  smooth=True, island=island))
        faces.append(Face(ends[0], "rail", smooth=False, island="rail"))
        faces.append(Face(ends[-1][::-1], "rail", smooth=False, island="rail"))
        return faces

    def extras(self, level):
        """The tier's separate solids besides mirrors and wheels: EXTRAS[level],
        each "rails" (both sides), "wiper", "tailpipe", "fin", or a function
        (car, level) -> face lists (closed solids on the kit's flat patches)."""
        out = []
        for e in self.EXTRAS.get(level, ()):
            if callable(e):
                out += list(e(self, level))
            elif e == "rails":
                out += [self.rail_faces(level, sg) for sg in (1, -1)]
            else:
                out.append(getattr(self, e + "_faces")())
        return out

    # ------------------------------------------------------------ lenses
    def lens_key(self, f):
        """Which lens rect a lamp face maps to: its id (right indicators as the
        left ones), its end, and the mirror's repeater apart."""
        lid = 4 if f.surface == 5 else f.surface
        c = f.centre()
        if f.island == "mirror_lens" or abs(c[0]) > self.HW + 0.01:
            return (lid, "mirror")
        return (lid, "front" if c[1] < 0 else "rear")

    def lens_refs(self):
        """Per lens key, the LOD0 left (or centre) lens: its projection axes and
        extents, and its atlas rect, centred in its LENS_CELLS cell."""
        ref = self._lens_ref
        if ref:
            return ref
        faces = [f for f in self.body_faces(0) + self.mirror_faces(0, 1) if f.kind == "lamp"]
        groups = {}
        comps = [g for lid in sorted({f.surface for f in faces})
                 for g in components([f for f in faces if f.surface == lid])]
        for grp in comps:
            c = np.mean([f.centre() for f in grp], axis=0)
            if c[0] < -0.01:
                continue
            groups.setdefault(self.lens_key(grp[0]), grp)
        (cw, ch), (mw, mh) = self.LENS_CELL, self.LENS_MAX
        for key, cell in zip(sorted(groups), self.LENS_CELLS):
            grp = groups[key]
            pts = np.array([p for f in grp for p in f.pts])
            u, v = self._plane(grp)
            pu, pv = pts @ u, pts @ v
            w = int(math.ceil((pu.max() - pu.min()) * self.LENS_PPM)) + 6
            h = int(math.ceil((pv.max() - pv.min()) * self.LENS_PPM)) + 6
            if w > mw or h > mh:
                raise ValueError("lens %s (%d x %d px) overflows its cell" % (key, w, h))
            cx, cy = cell[0] + (cw - w) // 2, cell[1] + (ch - h) // 2
            ref[key] = dict(u=u, v=v, lo=(pu.min(), pv.min()), hi=(pu.max(), pv.max()),
                            rect=(cx, cy, w, h))
        if len(groups) > len(self.LENS_CELLS) - 1:
            raise ValueError("more lenses than lens cells")
        return ref

    def lens_uv(self, f):
        ref = self.lens_refs()[self.lens_key(f)]
        rx, ry, rw, rh = ref["rect"]
        (ulo, vlo), (uhi, vhi) = ref["lo"], ref["hi"]
        out = []
        for p in f.pts:
            q = np.array((abs(p[0]), p[1], p[2]))
            a, b = q @ ref["u"], q @ ref["v"]
            out.append((rx + 3 + (a - ulo) / (uhi - ulo) * (rw - 6),
                        ry + 3 + (b - vlo) / (vhi - vlo) * (rh - 6)))
        return out

    # ------------------------------------------------------------ pieces
    def assign_all(self, faces):
        """UVs for any face list (body, mirror, extra, cutter)."""
        for f in faces:
            if f.uv is not None and f.island in ("wheel", "lod3"):
                continue
            if f.kind == "lamp":
                f.uv = self.lens_uv(f)
                continue
            if f.island == "mirror":
                f.uv = small_uv(self.R_MIRROR_GLASS if f.kind == "mirror_glass"
                                else self.R_FLAT_PAINT, f)
                continue
            if f.island == "rail":
                f.uv = small_uv(self.R_RAIL, f, (1, 0))
                continue
            if f.kind == "reflector":
                f.island = "reflector"
                f.uv = small_uv(self.R_REFLECTOR, f, (0, 2))
                continue
            if f.kind in self.FLAT_KINDS:
                f.island = f.kind
                f.uv = small_uv(getattr(self, self.FLAT_KINDS[f.kind][0]), f)
                continue
            isl = self.island_of(f)
            if isl == "glass_side" and getattr(faces, "level", 0) in self.GLASS_BAND_LEVELS:
                isl = "glass_band"
            f.island = isl
            if isl == "plate" or f.kind == "foglamp":
                f.island = f.kind
                continue
            f.uv = [self.project(isl, p) for p in f.pts]
            if self.SQUEEZED and f.kind == "paint" and f.centre()[2] > self.SQUEEZED[1] \
                    and squeezed(f, self.PPM, self.SQUEEZED[0]):
                f.island = "flat_paint"
                f.uv = plane_uv(self.R_FLAT_PAINT, f)
        self._group_uvs(faces, lambda f: f.kind == "plate", self.R_PLATE)
        self._group_uvs(faces, lambda f: f.kind == "foglamp", self.R_FOGLAMP)
        return faces

    def tier(self, level):
        """Everything Build needs for one tier: body faces, arch cutters,
        mirrors, extras ("rails") and wheels, every face with its UVs."""
        if level == 3:
            return {"body": self.assign_all(Faces(self.lod3_faces())), "cutters": [],
                    "mirrors": [], "rails": [], "wheels": []}
        body = Faces(self.body_faces(level))
        body.level = level
        out = {"body": self.assign_all(body), "cutters": [], "mirrors": [], "rails": [],
               "wheels": []}
        if level <= 1:
            for ax in (0, 1):
                for sg in (1, -1):
                    out["cutters"].append(self.assign_all(self.arch_cutter(ax, sg, level)))
            for sg in (1, -1):
                out["mirrors"].append(self.assign_all(self.mirror_faces(level, sg)))
            for faces in self.extras(level):
                out["rails"].append(self.assign_all(faces))
            for part, x, s, steer in self.WHEELS:
                out["wheels"].append((part, self.P(x, s, self.WHEEL_R), steer,
                                      self.wheel_faces(level, 1 if x > 0 else -1)))
        else:
            out["axles"] = [self.axle_faces(s) for s in self.S_AXLE]
        return out

    # LOD3: the side profile, extruded across the width (LOD3_PROFILE: s, z,
    # kind of the perimeter face that starts at the point). Each side is
    # LOD3_SIDES' polygons cut along existing profile points (the glasshouse,
    # the lower strip, the painted body between), so the triangle count is the
    # plain extrusion's. Every face samples one uniform block (R_L3_*), so no
    # mip mixes paint with glass or under-body.
    def _block_uv(self, kind, pts):
        """Every corner well inside the kind's uniform block."""
        x, y, w, h = self.L3_BLOCK[kind]
        return [(x + w / 2.0 + 6.0 * math.sin(7.0 * (p[1] + p[2])),
                 y + h / 2.0 + 6.0 * math.cos(7.0 * (p[0] + p[2]))) for p in pts]

    def lod3_faces(self):
        prof, P, HW = self.LOD3_PROFILE, self.P, self.HW
        n = len(prof)
        faces = []
        for sg in (1, -1):
            for idx, kind in self.LOD3_SIDES:
                pts = [P(sg * HW, prof[i][0], prof[i][1]) for i in idx]
                f = Face(pts if sg > 0 else pts[::-1], kind, paint=(kind == "paint"),
                         smooth=False, island="lod3")
                f.uv = self._block_uv(kind, f.pts)
                faces.append(f)
        for k in range(n):
            (s0, z0, kind), (s1, z1, _) = prof[k], prof[(k + 1) % n]
            q = [P(-HW, s0, z0), P(HW, s0, z0), P(HW, s1, z1), P(-HW, s1, z1)]
            f = Face(q, kind, paint=(kind == "paint"), smooth=False, island="lod3")
            f.uv = self._block_uv(kind, q)
            faces.append(f)
        return faces

    def crease_edges(self, level):
        """Edges that shade as a crease whatever their angle: the shoulder
        crease (CREASE_ROW) between the two stations CREASE[level] names,
        both sides, as pairs of build-frame points."""
        if level not in self.CREASE:
            return []
        first, last = self.CREASE[level]
        st = self.station_points(level)
        names = [n for n, _ in st]
        st = st[names.index(first):names.index(last) + 1]
        r, P = self.CREASE_ROW, self.P
        out = []
        for (_na, a), (_nb, b) in zip(st[:-1], st[1:]):
            for sg in (1, -1):
                out.append((P(sg * a[r][0], a[r][1], a[r][2]),
                            P(sg * b[r][0], b[r][1], b[r][2])))
        return out


# ================================================================ normals
def _inside(poly, s, z):
    """Signed distance of the points (s, z) inside the polygon *poly*:
    positive inside, negative outside."""
    q = np.stack([s, z], axis=1)
    a = np.asarray(poly, float)
    b = np.roll(a, -1, axis=0)
    dist = np.full(len(q), np.inf)
    odd = np.zeros(len(q), bool)
    for p0, p1 in zip(a, b):
        e = p1 - p0
        t = np.clip(((q - p0) @ e) / (e @ e), 0.0, 1.0)
        dist = np.minimum(dist, np.linalg.norm(q - (p0 + t[:, None] * e), axis=1))
        cross = (p0[1] > q[:, 1]) != (p1[1] > q[:, 1])
        with np.errstate(divide="ignore", invalid="ignore"):
            xs = p0[0] + (q[:, 1] - p0[1]) / (p1[1] - p0[1]) * e[0]
        odd ^= cross & (q[:, 0] < xs)
    return np.where(odd, dist, -dist)


def region_weight(rule, co, hl):
    """A smooth_normals() rule's weight at the build-frame points *co*: 1
    inside the side-view polygon, falling to 0 at its outline over `fade`,
    and across the car from x1 to x0."""
    co = np.asarray(co, float).reshape(-1, 3)
    w = smoothstep_a(0.0, rule.get("fade", 0.08),
                     _inside(rule["poly"], co[:, 1] + hl, co[:, 2]))
    x0, x1 = rule.get("x", (0.0, 0.0))
    if x1 > x0:
        w = w * smoothstep_a(x0, x1, np.abs(co[:, 0]))
    return w


def smooth_field(co, tris, corner_normals, painted, rule, hl):
    """The authored normals of smooth_normals() as arrays: the triangle
    corners that take one (indices into the flat corner list) and their
    unit normals. numpy only.

    co: (V, 3) build-frame points; tris: (F, 3) vertex indices;
    corner_normals: (F * 3, 3), the mesh's own; painted: (F,) bool; hl: half
    the car's length, so s = y + hl."""
    co = np.asarray(co, float)
    tris = np.asarray(tris)
    cn = np.asarray(corner_normals, float)
    sigma = rule.get("radius", 0.30) / 2.0
    c0, c1 = (math.cos(math.radians(a)) for a in rule.get("turn", (40.0, 75.0)))
    w = region_weight(rule, co, hl)

    # the corners that share a vertex and a normal are one smooth fan; a fan
    # with a painted face in it, inside the region, is authored
    lv = tris.reshape(-1)
    key = np.concatenate([lv[:, None].astype(np.int64), np.round(cn * 2000.0).astype(np.int64)],
                         axis=1)
    _u, first, fan = np.unique(key, axis=0, return_index=True, return_inverse=True)
    fan = fan.reshape(-1)
    fan_painted = np.zeros(len(first), bool)
    np.logical_or.at(fan_painted, fan, np.repeat(painted, 3))
    fan_v = lv[first]
    target = np.nonzero(fan_painted & (w[fan_v] > 1e-4))[0]
    if not len(target):
        return np.zeros(0, int), np.zeros((0, 3))

    # the loft's own points within reach, and the faces each belongs to
    pts, ptris = co, tris
    tv = co[fan_v[target]]
    P = pts[ptris]
    near = ((P.max(axis=1) > tv.min(axis=0) - 3.0 * sigma)
            & (P.min(axis=1) < tv.max(axis=0) + 3.0 * sigma)).all(axis=1)
    ptris, P = ptris[near], P[near]
    fn = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0])
    ln = np.linalg.norm(fn, axis=1)
    ptris, fn = ptris[ln > 1e-12], fn[ln > 1e-12] / ln[ln > 1e-12, None]
    used = np.unique(ptris)
    local = np.full(len(pts), -1)
    local[used] = np.arange(len(used))
    q, qt = pts[used], local[ptris]

    ridge = np.diag([0.0, 0.0, 0.0, 1.0, 1.0, 1.0])
    stiff = rule.get("stiff", 0.05)

    def fit(p, n):
        """The skin's normal at p, from a first guess n."""
        d = q - p
        d2 = (d * d).sum(axis=1)
        g0 = np.where(d2 < 9.0 * sigma * sigma, np.exp(-d2 / (2.0 * sigma * sigma)), 0.0)
        for _ in range(2):
            # a face turned away from the guess is another panel, past a
            # crease or round the corner: its points count only as far as
            # some face on them looks this way
            side = np.zeros(len(q))
            np.maximum.at(side, qt.reshape(-1), np.repeat(smoothstep_a(c1, c0, fn @ n), 3))
            g = g0 * side
            if (g > 1e-3).sum() < 4:
                break
            u = np.cross(n, [0.0, 0.0, 1.0] if abs(n[2]) < 0.9 else [0.0, 1.0, 0.0])
            u /= np.linalg.norm(u)
            v = np.cross(n, u)
            a, b, h = (d @ u) / sigma, (d @ v) / sigma, (d @ n) / sigma
            A = np.stack([np.ones_like(a), a, b, a * a, a * b, b * b], axis=1)
            M = A.T @ (g[:, None] * A) + stiff * g.sum() * ridge
            try:
                c = np.linalg.solve(M, A.T @ (g * h))
            except np.linalg.LinAlgError:
                break
            m = n - c[1] * u - c[2] * v
            n = m / np.linalg.norm(m)
        return n

    # the fans of one vertex. Where they stand close together (a marked
    # crease, the shoulder line) they are one skin with a break in it: one
    # fit, and each fan keeps its own lean from the middle. Further apart
    # they are two panels, each fitted alone.
    soft = math.cos(math.radians(rule.get("crease", 30.0)))
    out = np.zeros((len(target), 3))
    order = np.argsort(fan_v[target], kind="stable")
    cuts = np.nonzero(np.diff(fan_v[target][order]))[0] + 1
    for grp in np.split(order, cuts):
        fs = target[grp]
        p, ns, wv = co[fan_v[fs[0]]], cn[first[fs]], w[fan_v[fs[0]]]
        mid = ns.sum(axis=0)
        mid /= max(np.linalg.norm(mid), 1e-12)
        if len(fs) > 1 and (ns @ mid).min() > soft:
            new = fit(p, mid)[None, :] + (ns - mid)
        else:
            new = np.array([fit(p, n0) for n0 in ns])
        new = (1.0 - wv) * ns + wv * new / np.linalg.norm(new, axis=1)[:, None]
        out[grp] = new / np.linalg.norm(new, axis=1)[:, None]
    slot = np.full(len(first), -1)
    slot[target] = np.arange(len(target))
    corners = np.nonzero(slot[fan] >= 0)[0]
    return corners, out[slot[fan[corners]]]


def smoothstep_a(e0, e1, x):
    """smoothstep() over an array."""
    t = np.clip((np.asarray(x, float) - e0) / (e1 - e0), 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t)


def smooth_normals(me, rule, hl, painted=None, faces=None):
    """Author the corner normals of the painted skin inside a region of the
    triangulated mesh *me*, as custom normals; returns those corners'
    points and normals.

    A loft through few stations turns a tight bend (a rear pillar running
    round into the tail) on a handful of long faces that fan from one
    vertex. Each averaged vertex normal then follows whichever faces meet
    there, the normals swing from vertex to vertex, and the highlight
    interpolated between them reads as a starburst or a crumple. The loft's
    points are still samples of one smooth skin, so here every smooth fan of
    corners in the region takes that skin's normal instead: a quadric is
    fitted to the points about the vertex (weighted by a Gaussian of half
    `radius`, its curvature held back by `stiff`) and its normal read at the
    vertex, whatever faces happen to join the points. Points whose faces all
    turn more than `turn` degrees from the fan's own normal are another
    panel and stay out, and sharp edges split fans as they do without this,
    so a glass edge and a trim edge keep their break; the fans either side
    of a marked crease (within `crease` degrees of each other) share one
    fit and keep their lean from it, so the crease still shows.

    *rule*: poly, the region in side view as (s, z) points, both sides of
    the car; fade, the depth inside its outline over which the authored
    normal takes over from the ordinary one, so no seam shows where they
    meet; x=(x0, x1), the same across the car (none at |x| <= x0); radius;
    stiff; turn=(full, none) and crease in degrees. *painted*: per face, default every face;
    only fans with a painted face are authored. *faces*: per face, the ones
    that count at all (default all)."""
    nf = len(me.polygons)
    if len(me.loops) != 3 * nf:
        raise ValueError("%s is not triangulated" % me.name)
    co = np.zeros(len(me.vertices) * 3)
    me.vertices.foreach_get("co", co)
    start = np.zeros(nf, np.int32)
    me.polygons.foreach_get("loop_start", start)
    lv = np.zeros(nf * 3, np.int32)
    me.loops.foreach_get("vertex_index", lv)
    cn = np.zeros(nf * 9, np.float32)
    me.corner_normals.foreach_get("vector", cn)
    loops = start[:, None] + np.arange(3)[None, :]
    use = np.ones(nf, bool) if faces is None else np.asarray(faces, bool)
    painted = np.ones(nf, bool) if painted is None else np.asarray(painted, bool)
    idx = np.nonzero(use)[0]
    corners, normals = smooth_field(co.reshape(-1, 3), lv[loops[idx]],
                                    cn.reshape(-1, 3)[loops[idx].reshape(-1)],
                                    painted[idx], rule, hl)
    if not len(corners):
        return np.zeros((0, 3)), np.zeros((0, 3))
    at = loops[idx].reshape(-1)[corners]
    custom = np.zeros((nf * 3, 3))          # a zero vector leaves a corner its own normal
    custom[at] = normals
    me.normals_split_custom_set(custom.tolist())
    return co.reshape(-1, 3)[lv[at]], normals


# ================================================================ Blender
class Build:
    """The Blender half of a car's build.py: the car's face lists as
    vehicle_build pieces (the body shell conformed, its wheel arches cut by
    exact booleans whose cutter faces become the dark liners, creases marked
    sharp, normals authored where SMOOTH_NORMALS says; the mirrors and
    extras as their own closed solids; the wheels as
    parts with their origins at the wheel centres), the layout check, and
    the VehicleAsset, `V`.

        B = car_kit.Build(CAR, HERE, [("plain", True)], "plain")
        B.main(facts)                # facts(): the cargo box and the doors
    """

    def __init__(self, car, here, variants, default_variant, preview_paint=None):
        import asset_build
        import vehicle_build
        asset_build.check_toolchain()
        self.car = car
        self.smoothed = {}              # level -> the authored corners' points and normals
        self.V = vehicle_build.VehicleAsset(car.ASSET, here, variants, default_variant,
                                            car.BODY_CLASS, preview_paint=preview_paint)

    def builder(self, faces, conform=True):
        """A vehicle_build.Builder holding *faces*, T-junctions conformed away
        and any edge left without a face removed."""
        import bmesh
        import vehicle_build as VB
        B = VB.Builder(self.car.ATLAS)
        for f in faces:
            uvs = dict(zip(f.pts, f.uv))
            B.face(f.pts, lambda co, d=uvs: d[tuple(co)], surface=f.surface, paint=f.paint,
                   smooth=f.smooth)
        if conform:
            VB.conform(B)
            loose = [e for e in B.bm.edges if not e.link_faces]
            if loose:
                bmesh.ops.delete(B.bm, geom=loose, context='EDGES')
        return B

    def crease(self, obj, lines=()):
        """Mark the creases sharp: edges past CREASE_DEG, every edge where
        glass meets something else, where unpainted trim meets paint, and the
        edges along *lines* (pairs of points: the shape's own crease lines)."""
        import bmesh
        import vehicle_build as VB
        bm = bmesh.new()
        bm.from_mesh(obj.data)
        key = lambda co: tuple(round(v, 3) for v in co)  # noqa: E731
        marked = {frozenset((key(p), key(q))) for p, q in lines}
        surf = bm.faces.layers.int.get(VB.SURFACE)
        paint = bm.faces.layers.int.get(VB.PAINT)
        lim = math.radians(self.car.CREASE_DEG)
        for e in bm.edges:
            if len(e.link_faces) != 2:
                continue
            a, b = e.link_faces
            glass = [f[surf] >= 32 if surf else False for f in (a, b)]
            # a trim part meeting the paint (a bumper lip, the grille) is its
            # own part: its edge shades crisp
            trim = (paint is not None and surf is not None and a[surf] == 0 and b[surf] == 0
                    and a[paint] != b[paint])
            line = frozenset(key(v.co) for v in e.verts) in marked
            e.smooth = not (e.calc_face_angle() > lim or glass[0] != glass[1] or trim or line)
        bm.to_mesh(obj.data)
        bm.free()
        return obj

    def body(self, level, t):
        import asset_build
        import vehicle_build as VB
        obj = VB.to_object("tmp_body", self.builder(t["body"]))
        if t["cutters"]:
            cutters = [VB.to_object("tmp_cut", self.builder(f, conform=False))
                       for f in t["cutters"]]
            obj = asset_build.difference(obj, cutters, snap=asset_build.SNAP)
        obj = self.crease(obj, self.car.crease_edges(level))
        rule = (self.car.SMOOTH_NORMALS or {}).get(level)
        if rule:
            self.smooth(level, obj, rule)
        return obj

    def smooth(self, level, obj, rule):
        """Author the body's normals by *rule* (smooth_normals()). They are
        set per corner of the faces that export, so the body is
        triangulated here, as VehicleAsset would do it (which then finds
        triangles only and leaves them)."""
        import bmesh
        import vehicle_build as VB
        me = obj.data
        bm = bmesh.new()
        bm.from_mesh(me)
        bmesh.ops.triangulate(bm, faces=bm.faces[:], quad_method='BEAUTY', ngon_method='BEAUTY')
        bm.to_mesh(me)
        bm.free()
        paint = np.zeros(len(me.polygons), np.int32)
        me.attributes[VB.PAINT].data.foreach_get("value", paint)
        self.smoothed[level] = smooth_normals(me, rule, self.car.HL, paint > 0)
        if not len(self.smoothed[level][0]):
            raise ValueError("LOD%d: SMOOTH_NORMALS' region holds no painted face" % level)

    def check_smoothed(self):
        """The authored normals on the tiers as they will export: every
        authored corner is still there after the pieces' join, with its
        normal."""
        for level, (pts, normals) in sorted(self.smoothed.items()):
            obj = self.V.lod(level)
            me = obj.data
            co = np.zeros(len(me.vertices) * 3)
            me.vertices.foreach_get("co", co)
            lv = np.zeros(len(me.loops), np.int32)
            me.loops.foreach_get("vertex_index", lv)
            cn = np.zeros(len(me.loops) * 3, np.float32)
            me.corner_normals.foreach_get("vector", cn)
            off = np.array(obj.matrix_world.translation)
            have = {}
            for p, n in zip(co.reshape(-1, 3)[lv] + off, cn.reshape(-1, 3)):
                have.setdefault(tuple(np.round(p, 4)), []).append(n)
            worst = 0.0
            for p, n in zip(pts, normals):
                got = have.get(tuple(np.round(p, 4)))
                if got is None:
                    raise ValueError("LOD%d: an authored corner at %s is not in the tier"
                                     % (level, np.round(p, 3)))
                worst = max(worst, float(np.linalg.norm(np.array(got) - n, axis=1).min()))
            if worst > 2e-3:
                raise ValueError("LOD%d: the authored normals did not survive the join "
                                 "(%.4f off)" % (level, worst))
            print("LOD%d: %d authored corner normals, at most %.5f off after the join"
                  % (level, len(pts), worst))

    def build_lod(self, level):
        import vehicle_build as VB
        t = self.car.tier(level)
        pieces = [VB.Piece("body", self.body(level, t))]
        for faces in t["mirrors"]:
            pieces.append(VB.Piece("mirror", self.crease(
                VB.to_object("tmp_mirror", self.builder(faces)))))
        for faces in t["rails"]:
            pieces.append(VB.Piece("body", self.builder(faces, conform=False)))
        for faces in t.get("axles", []):
            pieces.append(VB.Piece("body", self.builder(faces, conform=False)))
        for part, centre, steer, faces in t["wheels"]:
            w = self.crease(VB.to_object("tmp_wheel", self.builder(faces, conform=False)))
            pieces.append(VB.Piece("wheel", w, part=part, centre=centre, steer=steer))
        return pieces

    def check_layout(self):
        """What the tiers would get wrong before any is built: the class box,
        the wheels in their arches, the mirrors' reach, the lens depths."""
        import vehicle_ids as vi
        S = self.car
        problems = []
        spec = vi.CLASSES[S.BODY_CLASS]
        if S.L > spec["box"][0] or 2 * S.HW > spec["box"][1]:
            problems.append("body %.3f x %.3f is over the %s box" % (S.L, 2 * S.HW, S.BODY_CLASS))
        reach = max(abs(p[0]) for f in S.mirror_faces(0, 1) for p in f.pts) - S.HW
        if reach > spec["mirror"]:
            problems.append("mirrors reach %.3f past the body, over %.2f"
                            % (reach, spec["mirror"]))
        # a front wheel turned 35 degrees: its innermost point against the liner
        a = math.radians(vi.STEER_DEG)
        inner = S.WHEEL_X - (S.WHEEL_R * math.sin(a) + S.TYRE_W / 2 * math.cos(a))
        if inner - S.LINER_X < vi.CLEARANCE + 0.005:
            problems.append("a turned wheel comes within %.3f of the liner" % (inner - S.LINER_X))
        if S.ARCH_R - math.hypot(S.WHEEL_R, S.TYRE_W / 2 * math.sin(a)) - S.ARCH_DZ < 0.02:
            problems.append("arch radius %.3f leaves under 20 mm round a turned tyre" % S.ARCH_R)
        # every LOD0 lens no deeper than the validator's lens rectangle allows
        faces = [f for f in S.tier(0)["body"] + S.mirror_faces(0, 1) if f.kind == "lamp"]
        for lid in sorted({f.surface for f in faces}):
            for grp in components([f for f in faces if f.surface == lid]):
                pts = np.array([p for f in grp for p in f.pts])
                d = pts @ S.facing(grp)
                if d.max() - d.mean() > S.LENS_DEPTH or d.mean() - d.min() > S.LENS_DEPTH:
                    problems.append("lamp %d lens at %s is %.3f m deep along its facing"
                                    % (lid, np.round(pts.mean(axis=0), 2), d.max() - d.min()))
        return problems

    def build_all(self):
        self.smoothed = {}
        out = self.V.build_all(self.check_layout, self.build_lod)
        self.check_smoothed()
        return out

    def main(self, facts):
        self.V.main(self.build_all, facts)
