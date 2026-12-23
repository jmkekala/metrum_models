# SPDX-License-Identifier: GPL-3.0-or-later

"""The freight containers of buildings/industrial/: a single 20-foot one
(merikontti_yksi) and a stack of two (merikontti_pino_kaksi).

    python3 scripts/merikontti.py export

paints the family's one atlas and writes it into both pieces' export/ under
each piece's name; each piece's build.py names itself and calls
piece_asset(), which runs inside Blender:

    A = merikontti.piece_asset(HERE, "merikontti_yksi")

A container is a corner-post frame on eight castings, corrugated sides and
rear wall set back from it, a pressed roof, and a pair of doors with four
locking bars at the front end. One function, container(), builds it.

    LOD0    the corrugation, castings, posts, rails, bars, their keepers and
            handles as solids
    LOD1    the corrugation, castings, posts and rails; plain bars and handles
    LOD2    frame and set-back walls; corrugation and bars painted
    LOD3    one box

The sheet, 1024 px, holds two boxes' pictures, A and B, each with its own
wear: a single is box A, a stack A under B. A picture is a whole elevation.
Those named *_n are for walls whose corrugation is a mesh, 80 texels/m; those
named *_f carry it in the normal map, 64 texels/m. What is worn is stated in
metres, so both show the same patches, spots and scratches.

Build frame: metres, x 0 to W across the door end, y 0 (doors) to L, z up.
numpy only at import.
"""

import math
import os
import sys
import types

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import atlas  # noqa: E402
import weathering  # noqa: E402

FOLDER = os.path.join(HERE, "..", "buildings", "industrial")
PIECES = {"merikontti_yksi": ("a",), "merikontti_pino_kaksi": ("a", "b")}

# ================================================================ geometry
W, L, H = 2.438, 6.058, 2.591
CAST = (0.162, 0.178, 0.118)                    # a corner casting: x, y, z
POST = 0.155                                    # the corner posts' side
IN = 0.005                                      # posts and rails stand inside the castings' faces
FOOT = 0.0125                                   # the bottom rail's height off the ground
RAIL, HEAD = 0.162, 2.466                       # the bottom rail's top, the top rail's foot
SKIN = 0.012                                    # the corrugation's outer face behind the plan's edge
WAVE, OUTER, SLOPE, DEEP = 0.278, 0.072, 0.068, 0.036
N_SIDE, N_REAR = 20, 7                          # waves
DOOR_Y = 0.052                                  # the door leaves' face
BARS = (0.42, 0.90, 1.538, 2.018)               # the locking bars' x
BAR_R, BAR_Y = 0.017, 0.027
KEEPERS = (0.62, 1.32, 2.02)                    # bar brackets, z
POCKETS, POCKET_W = 1.025, 0.36                 # fork pockets either side of the middle
GAP = 0.002


def wave_line(length, n):
    """The corrugation along a wall of *length*, *n* waves about its middle,
    as (s, depth) corners from its start to its end; outer face at both."""
    s0 = length / 2.0 - n * WAVE / 2.0
    out = []
    for k in range(n):
        a = s0 + k * WAVE
        out += [(a + OUTER / 2, 0.0), (a + OUTER / 2 + SLOPE, DEEP),
                (a + WAVE - OUTER / 2 - SLOPE, DEEP), (a + WAVE - OUTER / 2, 0.0)]
    return out


# ================================================================== layout
SIZE, NEAR, FAR = 1024, 80.0, 64.0
SURFACE, FIXED = {}, {}
ID = {}
for _i, (_n, _rough, _metal, _col) in enumerate((
        ("paint_a", 0.52, 0.0, None), ("patch_a", 0.60, 0.0, None),
        ("paint_b", 0.52, 0.0, None), ("patch_b", 0.60, 0.0, None),
        ("rubber", 0.85, 0.0, (36, 36, 37)), ("galv", 0.48, 0.55, (140, 143, 142)),
        ("mark", 0.60, 0.0, (178, 180, 174)), ("plate", 0.45, 0.3, (142, 144, 140)),
        ("hole", 0.95, 0.0, (20, 19, 18)), ("bare", 0.80, 0.0, (92, 60, 44))), 1):
    ID[_n] = _i
    SURFACE[_i] = (_rough, _metal)
    if _col:
        FIXED[_i] = _col

PAINTS = {"dull_blue": ((58, 84, 112), (47, 68, 94)), "rust_red": ((118, 60, 48), (98, 50, 41)),
          "grey": ((136, 138, 134), (116, 120, 118)), "faded_green": ((84, 108, 90), (68, 90, 76))}


def _palette(a, b):
    return {ID["paint_a"]: PAINTS[a][0], ID["patch_a"]: PAINTS[a][1],
            ID["paint_b"]: PAINTS[b][0], ID["patch_b"]: PAINTS[b][1]}


# box A's colour, and box B's on the same sheet: a stack's variants are the
# single's files under another name
PAIRS = {"dull_blue": "rust_red", "rust_red": "grey", "grey": "faded_green", "faded_green": "dull_blue"}
VARIANTS = {"merikontti_yksi": {k: _palette(k, v) for k, v in PAIRS.items()},
            "merikontti_pino_kaksi": {"%s_%s" % (a, PAIRS[a]): _palette(a, PAIRS[a])
                                      for a in ("dull_blue", "rust_red", "grey")}}
DEFAULT = {"merikontti_yksi": "dull_blue", "merikontti_pino_kaksi": "dull_blue_rust_red"}


def _layout():
    R, y = {}, 8.0
    for row in ((("side_n", L, H, NEAR),), (("roof", L, W, NEAR),), (("door_n", W, H, NEAR), ("rear_n", W, H, NEAR)),
                (("side_f", L, H, FAR),), (("door_f", W, H, FAR), ("rear_f", W, H, FAR))):
        x = 8.0
        for box in "ab":
            for name, w, h, p in row:
                R["%s_%s" % (name, box)] = (x, y, w * p, h * p, p)
                x = math.ceil(x + w * p + 8.0)
        y = math.ceil(y + row[0][2] * row[0][3] + 8.0)
    y0 = R["door_n_a"][1]
    for k, box in enumerate("ab"):              # the castings, 256 texels/m
        R["cast_side_" + box] = (840.0 + 64 * k, y0, 0.178 * 256, 0.118 * 256, 256.0)
        R["cast_top_" + box] = (840.0 + 64 * k, y0 + 42, 0.178 * 256, 0.162 * 256, 256.0)
    return R


R = _layout()
PATCHES = {n: (840.0 + 24 * (i % 4), 530.0 + 24 * (i // 4), 12.0, 12.0)
           for i, n in enumerate(("lit_a", "ledge_a", "lit_b", "ledge_b", "galv", "dark", "galvd"))}


def check_layout():
    rects = {k: v[:4] for k, v in R.items()}
    rects.update({"patch_" + k: v for k, v in PATCHES.items()})
    out = atlas.region_problems(rects, SIZE, edge=4, gap=6)
    a = (L - N_SIDE * WAVE + OUTER) / 2.0
    if a < POST + 0.02:
        out.append("the side's corrugation runs into the corner posts")
    if not (FOOT < CAST[2] < RAIL < HEAD < H - CAST[2] - GAP):
        out.append("the heights are out of order")
    if BAR_Y - BAR_R < 0.005 or BAR_Y + BAR_R + GAP > DOOR_Y:
        out.append("the bars do not stand between the plan's edge and the doors")
    return out


# ================================================================ painting
class Pic:
    """One picture, the region *r*, addressed in metres from its lower left
    corner; *paints* are its paint's id and the repair paint's
    (scripts/vaihtolava.py paints with it too)."""

    def __init__(self, c, w, r, paints):
        self.c, self.w = c, w
        self.x, self.y, self.pw, self.ph, self.p = r
        self.k = self.p / c.ppm                 # heights are in the canvas's metres
        self.paint_id, self.patch_id = self.paints = tuple(paints)
        self.lw, self.lh = self.pw / self.p, self.ph / self.p

    def u(self, s):
        return self.x + s * self.p

    def v(self, z):
        return self.y + z * self.p

    def rect(self, s0, s1, z0, z1, **kw):
        if "height" in kw:
            kw["height"] *= self.k
        e = 4.0                                 # to the picture's edge: into its bleed
        a = self.u(s0) - (e if s0 <= 0 else 0)
        b = self.u(s1) + (e if s1 >= self.lw - 1e-6 else 0)
        d = self.v(z0) - (e if z0 <= 0 else 0)
        f = self.v(z1) + (e if z1 >= self.lh - 1e-6 else 0)
        self.c.paint(a, b, d, f, **kw)

    def mul(self, s0, s1, z0, z1, f, ao=None):
        self.c.mul(self.u(s0), self.u(s1), self.v(z0), self.v(z1), f, ao)

    def field(self, s0=None, s1=None, z0=None, z1=None):
        a = self.x - 4 if s0 is None else self.u(s0)
        b = self.x + self.pw + 4 if s1 is None else self.u(s1)
        d = self.y - 4 if z0 is None else self.v(z0)
        f = self.y + self.ph + 4 if z1 is None else self.v(z1)
        sy, sx, Y, X = self.c.field(a, b, d, f)
        return sy, sx, (X - self.x) / self.p, (Y - self.y) / self.p

    def weather(self, field, fn, ids=None, **r):
        """*fn(S, Z, nz)* in metres added to a weathering field."""
        a = self.x - 4 if "s0" not in r else self.u(r["s0"])
        b = self.x + self.pw + 4 if "s1" not in r else self.u(r["s1"])
        d = self.y - 4 if "z0" not in r else self.v(r["z0"])
        f = self.y + self.ph + 4 if "z1" not in r else self.v(r["z1"])
        self.w.add(field, a, b, d, f, lambda Y, X, nz: fn((X - self.x) / self.p, (Y - self.y) / self.p, nz),
                   ids or self.paints)


def _pic(c, w, name, box):
    return Pic(c, w, R[name], (ID["paint_" + box], ID["patch_" + box]))


def wobble(S, Z, rs, amp):
    """An uneven edge, the same at any density."""
    out = 0.0
    for f in (5.0, 11.0, 23.0, 47.0):
        a, b, t = rs.uniform(-f, f), rs.uniform(-f, f), rs.uniform(0, 6.3)
        out = out + np.sin(a * S + b * Z + t) * amp * (5.0 / f) ** 0.5
    return out


def _depth(s, length, n):
    """The corrugation's depth at *s*."""
    d = np.abs(s - length / 2.0)
    t = np.abs(np.mod(d + WAVE / 2.0, WAVE) - WAVE / 2.0)       # from an outer face's middle
    v = np.clip((t - OUTER / 2.0) / SLOPE, 0.0, 1.0) * DEEP
    return np.where(d <= n * WAVE / 2.0 + OUTER / 2.0, v, 0.0)


def _spots(rs, n, w, h, foot=0.55):
    """Chips and rust spots: (s, z, radius, run length, strength), more of
    them low down and at the rails."""
    out = []
    for _ in range(n):
        t = rs.rand()
        if t < foot:
            z = RAIL + abs(rs.normal(0.0, 0.16))
        elif t < foot + 0.18:
            z = HEAD - abs(rs.normal(0.0, 0.07))
        else:
            z = rs.uniform(RAIL, HEAD)
        r = 0.005 + 0.024 * rs.rand() ** 3
        out.append((rs.uniform(0.02, w - 0.02), z, r, rs.uniform(3.0, 16.0) * r, rs.uniform(0.45, 1.0)))
    return out


def rust(pic, spots):
    """Rust spots, (s, z, radius, run length, strength), each with its run."""
    for s, z, r, run, a in spots:
        def f(S, Z, _nz, s=s, z=z, r=r, run=run, a=a):
            d = np.hypot((S - s) / 1.0, Z - z) / r
            core = np.clip(1.6 - d, 0.0, 1.0)
            below = np.clip(z - Z, 0.0, None)
            tail = np.exp(-below / (0.45 * run)) * np.clip(1.4 - np.abs(S - s) / (0.6 * r), 0.0, 1.0) * (Z < z)
            return a * np.maximum(0.85 * core, 0.42 * tail)
        pic.weather("R", f, s0=max(0, s - 2 * r), s1=min(pic.lw, s + 2 * r),
                    z0=max(0, z - 2.2 * run), z1=min(pic.lh, z + 2 * r))


def touch_ups(pic, list_, rs):
    """Repair paint rolled on over primed rust: soft-cornered patches of a
    darker shade of the box's own colour."""
    for s, z, w, h in list_:
        st = np.random.RandomState(rs.randint(1 << 30))
        sy, sx, S, Z = pic.field(max(0, s - 0.1), s + w + 0.1, max(0, z - 0.1), z + h + 0.1)
        d = np.maximum(np.abs(S - s - w / 2) - w / 2, np.abs(Z - z - h / 2) - h / 2)
        hit = (d + wobble(S, Z, st, 0.013) < 0.0) & (pic.c.mid[sy, sx] == pic.paint_id)
        pic.c.mid[sy, sx][hit] = pic.patch_id


def scratches(pic, rs, n, z0, z1, bare):
    """Scrapes along a wall, some down to the steel, of id *bare*."""
    for _ in range(n):
        s, z = rs.uniform(0.2, pic.lw - 0.2), rs.uniform(z0, z1)
        d, r = rs.uniform(0.06, 0.45), rs.uniform(-0.12, 0.12)
        e = min(max(s + d, 0.1), pic.lw - 0.1)
        worn = rs.rand() < 0.4
        pic.c.stroke((pic.u(s), pic.v(z)), (pic.u(e), pic.v(z + (e - s) * r)), 0.009 * pic.p,
                     mid=bare if worn else None, shade=None if worn else 1.16)


def _marks(pic, s, z, rs, em=0.10, groups=(4, 6, 1)):
    """A number stencilled as strokes that spell nothing."""
    for k in groups:
        for _ in range(k):
            w = 0.55 * em
            for _q in range(3):
                if rs.rand() < 0.5:
                    a = s + rs.choice((0.0, w * 0.5, w))
                    p, q = (a, z), (a, z + em * rs.choice((0.5, 1.0)))
                else:
                    b = z + rs.choice((0.0, 0.5, 1.0)) * em
                    p, q = (s, b), (s + w, b)
                pic.c.stroke((pic.u(p[0]), pic.v(p[1])), (pic.u(q[0]), pic.v(q[1])), 0.125 * em * pic.p, mid=ID["mark"])
            s += 0.80 * em
        s += 0.55 * em
    return s


def _castings(pic, w):
    """The four castings in an elevation's corners, for the tiers without them."""
    for s0, s1 in ((0.0, w), (pic.lw - w, pic.lw)):
        for z0, z1 in ((0.0, CAST[2]), (H - CAST[2], H)):
            pic.rect(s0, s1, z0, z1, mid=pic.patch_id, shade=0.92, ao=1.0, height=0.004)
            cx, cz = (s0 + s1) / 2, (z0 + z1) / 2
            pic.c.rounded_rect(pic.u(cx - 0.036), pic.v(cz - 0.030), 0.072 * pic.p, 0.060 * pic.p, 0.026 * pic.p,
                               mid=ID["hole"], ao=0.5)


def _frame(pic, post):
    """Bottom rail, top rail and corner posts of an elevation."""
    pic.rect(0, pic.lw, 0, RAIL, shade=0.93, ao=1.0, height=0.0)
    pic.rect(0, pic.lw, HEAD, H, shade=0.98, ao=1.0, height=0.0)
    pic.mul(post, pic.lw - post, RAIL, RAIL + 0.018, 0.62, ao=0.55)
    pic.mul(post, pic.lw - post, HEAD - 0.030, HEAD, 0.68, ao=0.60)
    for a, b in ((0, post), (pic.lw - post, pic.lw)):
        pic.rect(a, b, 0, H, shade=0.99, ao=1.0, height=0.0)
    for a in (post, pic.lw - post - 0.018):
        pic.mul(a, a + 0.018, RAIL, HEAD, 0.70, ao=0.65)


def _corrugated(pic, n, far):
    """A corrugated wall; its relief too when *far*, else the mesh has it."""
    pic.rect(0, pic.lw, 0, H, mid=pic.paint_id, shade=1.0, ao=1.0, height=0.0)
    sy, sx, S, Z = pic.field(None, None, RAIL, HEAD)
    d = _depth(S, pic.lw, n) / DEEP
    wave = np.floor((S - pic.lw / 2) / WAVE + 0.5).astype(np.int64)
    pic.c.shade[sy, sx] *= ((1.0 - 0.10 * d) * (0.975 + 0.05 * atlas.hash_unit(wave + 50, 5))).astype(np.float32)
    pic.c.ao[sy, sx] = (1.0 - 0.22 * d).astype(np.float32)
    if far:
        pic.c.height[sy, sx] = (-DEEP * d * pic.k).astype(np.float32)
    else:                                       # knocks: shallow, broad
        st = np.random.RandomState(77 + n)
        pic.c.height[sy, sx] = (0.0012 * wobble(S, Z, st, 1.0) * pic.k).astype(np.float32)


def _wall(pic, n, far, seed, post, ups, ground):
    rs = np.random.RandomState(seed)
    _corrugated(pic, n, far)
    touch_ups(pic, ups, rs)
    _frame(pic, post)
    side = pic.lw > 4
    if side:
        for m in (-1, 1):
            a = pic.lw / 2 + m * POCKETS
            pic.rect(a - POCKET_W / 2 - 0.02, a + POCKET_W / 2 + 0.02, 0.0, 0.140, shade=0.80)
            pic.rect(a - POCKET_W / 2, a + POCKET_W / 2, 0.024, 0.134, mid=ID["hole"], shade=1.0, ao=0.4)
    if far:
        _castings(pic, 0.178 if side else 0.162)
    scratches(pic, rs, 26 if side else 10, 0.25, 1.7, ID["bare"])
    if side:
        _marks(pic, pic.lw - 1.86, 2.20, rs)
        _marks(pic, pic.lw - 1.86, 2.04, rs, groups=(4,))
    else:
        _marks(pic, pic.lw - 1.50, 2.20, rs, groups=(4, 6))
    rust(pic, _spots(rs, 150 if side else 40, pic.lw, H))
    _wear(pic, ground)


def _wear(pic, ground):
    """Rust along the rails, runs from the top rail, fading, splash."""
    pic.weather("R", lambda S, Z, nz: 0.75 * nz("blotch") * np.exp(-np.abs(Z - RAIL) / 0.030)
                + 0.35 * atlas.smoothstep(0.4, 1.6, nz("runs")) * np.exp(-np.abs(Z - RAIL - 0.02) / 0.09)
                + 0.60 * atlas.smoothstep(0.45, 0.95, nz("blotch")) * (Z < RAIL)
                + 0.30 * nz("speck") * (Z < RAIL), z1=0.5)
    pic.weather("R", lambda S, Z, nz: 0.50 * nz("blotch") * np.exp(-np.abs(Z - HEAD) / 0.022)
                + 0.34 * atlas.smoothstep(0.9, 2.0, nz("runs")) * np.exp(-(HEAD - Z) / 0.28) * (Z < HEAD), z0=1.4)
    pic.weather("D", lambda S, Z, nz: 0.17 * atlas.smoothstep(0.3, 1.6, nz("runs")) * np.exp(-(HEAD - Z) / 0.7)
                * (Z < HEAD) + 0.05 * nz("blotch"))
    pic.weather("R", lambda S, Z, nz: 0.55 * atlas.smoothstep(0.50, 0.85, nz("blotch")) * np.exp(
        -np.minimum(np.minimum(S, pic.lw - S), np.minimum(Z, pic.lh - Z)) / 0.012))
    pic.weather("F", lambda S, Z, nz: 0.05 + 0.16 * nz("big"))
    if ground:
        pic.weather("D", lambda S, Z, nz: 0.30 * np.exp(-Z / 0.20) * (0.6 + 0.4 * nz("blotch"))
                    + 0.20 * nz("speck") * np.exp(-Z / 0.40), z1=1.5)


def _doors(pic, far, seed, ups, ground):
    """The door end: a header, a sill, two leaves of five pressed panels in
    their rubber gaskets, hinges, a stencilled number and a data plate."""
    rs = np.random.RandomState(seed)
    c, mid = pic.c, W / 2
    pic.rect(0, W, 0, H, mid=pic.paint_id, shade=1.0, ao=1.0, height=0.0)
    a, b = POST + 0.012, W - POST - 0.012
    z0, z1 = RAIL + 0.010, HEAD - 0.008
    set_back = -0.045 if far else 0.0
    pic.rect(a, b, z0, z1, mid=ID["rubber"], shade=1.0, ao=0.6, height=set_back - 0.004)
    for u0, u1 in ((a + 0.022, mid - 0.013), (mid + 0.013, b - 0.022)):
        pic.rect(u0, u1, z0 + 0.022, z1 - 0.022, mid=pic.paint_id, shade=1.0, ao=1.0, height=set_back)
        pitch = (z1 - z0 - 0.044 - 0.05) / 5.0
        for k in range(5):
            p0 = z0 + 0.022 + 0.05 + k * pitch
            sy, sx, S, Z = pic.field(u0 + 0.05, u1 - 0.05, p0, p0 + pitch - 0.05)
            d = np.minimum(np.minimum(S - u0 - 0.05, u1 - 0.05 - S), np.minimum(Z - p0, p0 + pitch - 0.05 - Z))
            t = np.clip(d / 0.040, 0.0, 1.0)
            c.height[sy, sx] = ((set_back - 0.022 * t) * pic.k).astype(np.float32)
            c.shade[sy, sx] *= (1.0 - 0.07 * t * (1.0 - t) * 4 - 0.02 * t).astype(np.float32)
            c.ao[sy, sx] = (1.0 - 0.14 * t).astype(np.float32)
    touch_ups(pic, ups, rs)
    pic.mul(POST, W - POST, HEAD - 0.016, HEAD, 0.70, ao=0.6)
    pic.mul(POST, W - POST, RAIL, RAIL + 0.014, 0.70, ao=0.6)
    for z in (0.36, 0.95, 1.65, 2.25):          # hinges, across the gasket
        for s0, s1 in ((POST - 0.055, a + 0.115), (b - 0.115, W - POST + 0.055)):
            pic.rect(s0, s1, z - 0.045, z + 0.045, mid=pic.paint_id, shade=0.80, ao=0.8)
            pic.rect(s0 + 0.008, s1 - 0.008, z - 0.034, z + 0.034, shade=1.04, ao=1.0, height=0.008)
    _marks(pic, mid + 0.36, 2.215, rs, em=0.085, groups=(6,))
    _marks(pic, mid + 0.10, 2.215, rs, em=0.085, groups=(3,))
    for k, z in enumerate((1.80, 1.72, 1.60, 1.52)):
        _marks(pic, mid + 0.52, z, rs, em=0.042, groups=(5, 2))
        if k % 2 == 0:
            _marks(pic, mid + 0.09, z, rs, em=0.042, groups=(5,))
    pic.rect(0.60, 0.76, 1.44, 1.66, mid=ID["plate"], shade=0.92, ao=1.0)
    for k in range(5):
        pic.mul(0.62, 0.74 - 0.02 * (k % 2), 1.47 + 0.034 * k, 1.483 + 0.034 * k, 0.60)
    if far:
        _castings(pic, 0.162)
        for s in BARS:                          # what the near tiers have as solids
            pic.mul(s - 0.035, s + 0.035, 0.08, 2.52, 0.78, ao=0.8)
            pic.rect(s - BAR_R, s + BAR_R, 0.07, 2.53, mid=ID["galv"], shade=1.0, ao=1.0, height=0.0)
            for z in KEEPERS + (0.115, 2.510):
                pic.rect(s - 0.045, s + 0.045, z - 0.03, z + 0.03, mid=ID["galv"], shade=0.86, ao=1.0, height=0.004)
        for s0, s1, z in handles():
            pic.rect(s0, s1, z - 0.018, z + 0.018, mid=ID["galv"], shade=0.92, ao=1.0, height=0.005)
    else:
        for s in BARS:                          # the grime a bar keeps behind it
            pic.mul(s - 0.030, s + 0.030, RAIL + 0.03, HEAD - 0.03, 0.88, ao=0.75)
    scratches(pic, rs, 9, 0.3, 1.6, ID["bare"])
    spots = _spots(rs, 34, W, H, 0.45)
    for s in BARS:                              # rust weeps from the keepers' bolts
        spots += [(s + 0.050, z - 0.02, 0.010, 0.16, 0.7) for z in KEEPERS]
    rust(pic, spots)
    _wear(pic, ground)
    pic.weather("R", lambda S, Z, nz: 0.35 * nz("blotch") ** 2, (ID["galv"],))


def handles():
    """The locking handles, (x0, x1, z): one from each bar to the next."""
    return [(BARS[0] + BAR_R + GAP, BARS[0] + 0.36, 0.90), (BARS[1] - 0.36, BARS[1] - BAR_R - GAP, 0.78),
            (BARS[2] + BAR_R + GAP, BARS[2] + 0.36, 0.78), (BARS[3] - 0.36, BARS[3] - BAR_R - GAP, 0.90)]


def _roof(pic, seed):
    """The roof from above, doors at the left: shallow pressings across it
    between the rails, water marks and rust where it stands."""
    rs = np.random.RandomState(seed)
    c = pic.c
    pic.rect(0, L, 0, W, mid=pic.paint_id, shade=1.0, ao=1.0, height=0.0)
    e, x0, x1 = 0.10, 0.36, L - 0.36
    sy, sx, S, Z = pic.field(x0, x1, e, W - e)
    t = np.abs(np.mod(S - L / 2 + 0.1045, 0.209) - 0.1045)
    d = np.clip((t - 0.030) / 0.035, 0.0, 1.0)
    d = d * np.clip(np.minimum(Z - e, W - e - Z) / 0.05, 0.0, 1.0)
    c.height[sy, sx] = (-0.018 * d * pic.k).astype(np.float32)
    c.shade[sy, sx] *= (1.0 - 0.06 * d).astype(np.float32)
    c.ao[sy, sx] = (1.0 - 0.10 * d).astype(np.float32)
    for a in (0.33, L - 0.345):                 # the end plates' welds
        pic.mul(a, a + 0.014, 0.06, W - 0.06, 0.86)
    for s0, s1, z0, z1 in ((0, L, 0.055, 0.067), (0, L, W - 0.067, W - 0.055)):
        pic.mul(s0, s1, z0, z1, 0.86)
    touch_ups(pic, [(rs.uniform(0.5, 4.8), rs.uniform(0.2, 1.7), rs.uniform(0.3, 0.8), rs.uniform(0.2, 0.5))
                     for _ in range(3)], rs)
    for a in (0.0, L - 0.178):
        for b in (0.0, W - 0.162):
            pic.rect(a, a + 0.178, b, b + 0.162, mid=pic.patch_id, shade=0.92, ao=1.0, height=0.0)
            c.rounded_rect(pic.u(a + 0.089 - 0.062), pic.v(b + 0.081 - 0.032), 0.124 * pic.p, 0.064 * pic.p,
                           0.030 * pic.p, mid=ID["hole"], ao=0.5)
    spots = [(rs.uniform(0.1, L - 0.1), rs.uniform(0.1, W - 0.1), 0.012 + 0.05 * rs.rand() ** 2, 0.001,
              rs.uniform(0.4, 0.9)) for _ in range(70)]
    rust(pic, spots)
    pic.weather("R", lambda S, Z, nz: 0.34 * atlas.smoothstep(0.55, 1.0, nz("blotch")) * nz("big")
                + 0.14 * nz("speck"))
    pic.weather("D", lambda S, Z, nz: 0.10 + 0.22 * nz("blotch") * nz("big"))
    pic.weather("F", lambda S, Z, nz: 0.14 + 0.16 * nz("big"))


def _cast(c, w, name, box, top):
    pic = _pic(c, w, name, box)
    pic.k = 1.0
    pic.rect(0, pic.lw, 0, pic.lh, mid=pic.patch_id, shade=0.95, ao=1.0, height=0.0)
    hw, hh = (0.062, 0.0318) if top else (0.040, 0.032)
    cx, cz = pic.lw / 2, pic.lh / 2
    c.rounded_rect(pic.u(cx - hw - 0.010), pic.v(cz - hh - 0.010), 2 * (hw + 0.010) * pic.p, 2 * (hh + 0.010) * pic.p,
                   (hh + 0.008) * pic.p, shade=0.72, ao=0.8)
    c.rounded_rect(pic.u(cx - hw), pic.v(cz - hh), 2 * hw * pic.p, 2 * hh * pic.p, (hh - 0.002) * pic.p,
                   mid=ID["hole"], ao=0.4)
    pic.weather("R", lambda S, Z, nz: 0.25 + 0.55 * nz("speck") + 0.5 * np.exp(
        -np.minimum(np.minimum(S, pic.lw - S), np.minimum(Z, pic.lh - Z)) / 0.010))
    pic.weather("D", lambda S, Z, nz: 0.12)


# repair patches in metres: s, z, width, height
UPS = {"a": {"side": ((0.42, 1.15, 0.36, 0.74), (1.72, 0.55, 0.40, 0.62), (2.62, 1.62, 0.46, 0.66),
                      (3.55, 0.24, 0.42, 0.50), (4.38, 0.20, 0.34, 0.82), (3.05, 1.48, 2.60, 0.10)),
             "rear": ((0.42, 0.30, 0.52, 0.42), (1.32, 0.95, 0.40, 0.55)),
             "door": ((0.22, 1.35, 0.30, 0.42), (0.98, 0.42, 0.18, 0.38), (1.75, 0.30, 0.34, 0.56))},
       "b": {"side": ((0.95, 0.30, 0.58, 0.44), (2.10, 1.30, 0.32, 0.52), (4.72, 0.95, 0.52, 0.72),
                      (3.30, 0.22, 0.30, 0.36)),
             "rear": ((1.12, 0.26, 0.62, 0.50), (0.36, 1.50, 0.34, 0.46)),
             "door": ((0.52, 0.32, 0.32, 0.46), (1.62, 1.02, 0.30, 0.36))}}


def paint(ss=atlas.SS):
    c = atlas.Canvas(SIZE, ss, NEAR)
    w = weathering.Weather(c, clean=(ID["hole"], ID["rubber"]))
    for i, box in enumerate("ab"):
        ground = box == "a"
        for far in (False, True):
            t = "_%s_%s" % ("f" if far else "n", box)
            _wall(_pic(c, w, "side" + t, box), N_SIDE, far, 11 + i, POST + 0.018, UPS[box]["side"], ground)
            _wall(_pic(c, w, "rear" + t, box), N_REAR, far, 21 + i, POST + 0.007, UPS[box]["rear"], ground)
            _doors(_pic(c, w, "door" + t, box), far, 31 + i, UPS[box]["door"], ground)
        _roof(_pic(c, w, "roof_" + box, box), 41 + i)
        _cast(c, w, "cast_side_" + box, box, False)
        _cast(c, w, "cast_top_" + box, box, True)
    atlas.paint_patches(c, PATCHES, {
        "lit_a": (ID["paint_a"], 0.95, 0.95), "ledge_a": (ID["paint_a"], 0.62, 0.6),
        "lit_b": (ID["paint_b"], 0.95, 0.95), "ledge_b": (ID["paint_b"], 0.62, 0.6),
        "galv": (ID["galv"], 1.0, 1.0), "galvd": (ID["galv"], 0.78, 0.9), "dark": (ID["hole"], 1.0, 0.4)}, bleed=4)
    for n in ("ledge_a", "ledge_b"):            # rust and dirt lie on the bottom rail
        x, y, pw, ph = PATCHES[n]
        w.add("R", x - 4, x + pw + 4, y - 4, y + ph + 4, 0.35)
    c.pad()
    return c


def layout(name):
    """What yard_timber.export() reads of the atlas, for piece *name*."""
    return types.SimpleNamespace(ASSET=name, VARIANTS=VARIANTS[name], FIXED=FIXED, SURFACE=SURFACE,
                                 DEFAULT_VARIANT=DEFAULT[name], paint=paint, check_layout=check_layout,
                                 CLEAN=(ID["hole"],))


# ================================================================ the mesh
def container(K, box, z0, level):
    """One container's closed solids, its foot at *z0*, on tier *level*."""
    import mill_build as MB
    import shell_build as SB
    P = K.P
    form = "n" if level < 2 else "f"

    def pic(name, s, t):
        """UV function onto picture *name*: s(co), t(co) in metres."""
        x, y, _w, _h, p = R["%s_%s" % (name, box)]
        return lambda co: (x + s(co) * p, y + t(co) * p)
    up = lambda co: co[2] - z0                  # noqa: E731
    front = pic("door_" + form, lambda co: co[0], up)
    rear = pic("rear_" + form, lambda co: W - co[0], up)
    right = pic("side_" + form, lambda co: co[1], up)
    left = pic("side_" + form, lambda co: L - co[1], up)
    roof = pic("roof", lambda co: co[1], lambda co: W - co[0])
    faces, lit, ledge, dark = [front, right, rear, left], P("lit_" + box), P("ledge_" + box), P("dark")

    def cuboid(x0, x1, y0, y1, a, b, sides, top, bottom):
        return K.box(x0, x1, y0, y1, z0 + a, z0 + b, sides, top, bottom)
    if level == 3:
        return [cuboid(0, W, 0, L, 0, H, faces, roof, dark)]
    out = []
    if level < 2:
        for i, x0 in enumerate((0.0, W - CAST[0])):
            for j, y0 in enumerate((0.0, L - CAST[1])):
                for a in (0.0, H - CAST[2]):
                    def uv(name, axis, start, other, begin):
                        x, y, w_, h_, _p = R["%s_%s" % (name, box)]
                        return lambda co: (x + (co[axis] - start) / CAST[axis] * w_,
                                           y + (co[other] - begin) / CAST[other] * h_)
                    ex, ey = uv("cast_side", 0, x0, 2, z0 + a), uv("cast_side", 1, y0, 2, z0 + a)
                    out.append(cuboid(x0, x0 + CAST[0], y0, y0 + CAST[1], a, a + CAST[2],
                                      [lit if j else ex, ey if i else lit, ex if j else lit, lit if i else ey],
                                      uv("cast_top", 1, y0, 0, x0) if a else lit, dark))
    # the rest is one solid: the frame's outer planes, each with its wall set
    # back in it, and notches where the castings stand
    S = MB.Shell()
    e = IN if level < 2 else 0.0
    nx, ny, nz = CAST[0] + GAP, CAST[1] + GAP, CAST[2] + GAP
    foot, head = z0 + (FOOT if level < 2 else 0.0), z0 + (H - 0.006 if level < 2 else H)
    lo, hi = z0 + nz, z0 + H - nz
    for k, (span, n, notch, at) in enumerate((
            (W, 0, nx, lambda s, d: (s, d)), (L, N_SIDE, ny, lambda s, d: (W - d, s)),
            (W, N_REAR, nx, lambda s, d: (W - s, L - d)), (L, N_SIDE, ny, lambda s, d: (d, L - s)))):
        plane = lambda s, z, at=at: (*at(s, e), z)                           # noqa: E731
        a, b, t = POST, span - POST, notch
        if level < 2:
            edge = [(t, foot), (span - t, foot), (span - t, lo), (span - e, lo), (span - e, hi), (span - t, hi),
                    (span - t, head), (t, head), (t, hi), (e, hi), (e, lo), (t, lo)]
        else:
            edge = SB.rect_poly((e, span - e, foot, head))
        holes = [SB.rect_poly((a, b, z0 + RAIL, z0 + HEAD))]
        if level < 2 and span == L:
            for m in (-POCKETS, POCKETS):
                q = (L / 2 + m - POCKET_W / 2, L / 2 + m + POCKET_W / 2, z0 + 0.024, z0 + 0.134)
                holes.append(SB.rect_poly(q))
                deep = 0.30
                S.rect(lambda s, z, at=at: (*at(s, deep), z), *q, dark)
                for s in q[:2]:
                    S.rect(lambda d, z, s=s, at=at: (*at(s, d), z), e, deep, *q[2:], dark)
                for z in q[2:]:
                    S.rect(lambda s, d, z=z, at=at: (*at(s, d), z), *q[:2], e, deep, dark)
        S.add(plane, edge, faces[k], holes)
        if k == 0:
            line = [(a, DOOR_Y), (b, DOOR_Y)]
        elif level < 2:
            line = [(a, SKIN)] + [(s, SKIN + d) for s, d in wave_line(span, n)] + [(b, SKIN)]
        else:
            line = [(a, SKIN + 0.4 * DEEP), (b, SKIN + 0.4 * DEEP)]
        for (s, d), (s2, d2) in zip(line, line[1:]):
            m = math.hypot(s2 - s, d2 - d)
            S.rect(lambda q, z, s=s, d=d, s2=s2, d2=d2, m=m, at=at:
                   (*at(s + (s2 - s) * q / m, d + (d2 - d) * q / m), z), 0.0, m, z0 + RAIL, z0 + HEAD, faces[k])
        for z, fn in ((z0 + RAIL, ledge), (z0 + HEAD, ledge)):
            S.add(lambda s, d, z=z, at=at: (*at(s, d), z), [(a, e), (b, e)] + line[::-1], fn)
        for s, d in (line[0], line[-1]):
            S.rect(lambda q, z, s=s, at=at: (*at(s, q), z), e, d, z0 + RAIL, z0 + HEAD, lit)
    if level < 2:
        ring = [(nx, e), (W - nx, e), (W - nx, ny), (W - e, ny), (W - e, L - ny), (W - nx, L - ny), (W - nx, L - e),
                (nx, L - e), (nx, L - ny), (e, L - ny), (e, ny), (nx, ny)]
        for x, xe in ((nx, e), (W - nx, W - e)):
            for y, ye in ((ny, e), (L - ny, L - e)):
                for z, zn in ((foot, lo), (head, hi)):
                    S.rect(lambda q, z_, x=x: (x, q, z_), min(y, ye), max(y, ye), min(z, zn), max(z, zn), lit)
                    S.rect(lambda q, z_, y=y: (q, y, z_), min(x, xe), max(x, xe), min(z, zn), max(z, zn), lit)
                    S.rect(lambda q, r, zn=zn: (q, r, zn), min(x, xe), max(x, xe), min(y, ye), max(y, ye), lit)
    else:
        ring = SB.rect_poly((e, W - e, e, L - e))
    S.add(lambda x, y: (x, y, head), ring, roof)
    S.add(lambda x, y: (x, y, foot), ring, dark)
    out.append(S.build(K.builder()))
    if level < 2:
        out += _hardware(K, z0, level)
    return out


def _hardware(K, z0, level):
    """The locking bars, their handles, and on LOD0 cams, keepers and catches."""
    P, out = K.P, []
    galv, dull = P("galv"), P("galvd")
    n = 6 if level == 0 else 3
    for s in BARS:
        r = BAR_R if level == 0 else BAR_R * 1.25
        cy = BAR_Y if level == 0 else BAR_Y + 0.003
        out.append(K.turned(s, cy, [(r, z0 + RAIL + 0.003), (r, z0 + HEAD - 0.003)], n, [galv], galv, galv,
                            phase=0.25 if n == 3 else 0.0))
        if level:
            continue
        for a, b in ((0.082, 0.148), (2.474, 2.540)):                       # cams in their keepers
            out.append(K.box(s - 0.040, s + 0.040, 0.0, IN - GAP, z0 + a, z0 + b, dull))
        for z in KEEPERS:                       # a strap round the bar, bolted to the leaf
            for a, b in ((-0.052, -BAR_R - GAP), (BAR_R + GAP, 0.052)):
                out.append(K.box(s + a, s + b, 0.016, DOOR_Y - GAP, z0 + z - 0.026, z0 + z + 0.026, dull))
    for s0, s1, z in handles():
        if level:                               # clear of the thicker bar
            s0, s1 = s0 + 0.008, s1 - 0.008
        out.append(K.box(s0, s1, 0.012, 0.026, z0 + z - 0.016, z0 + z + 0.016, galv))
        if level == 0:                          # its catch
            far = s1 - 0.07 if min(abs(s0 - b) for b in BARS) < 0.03 else s0 + 0.02
            out.append(K.box(far, far + 0.05, 0.026 + GAP, DOOR_Y - GAP, z0 + z - 0.045, z0 + z + 0.032, dull))
    return out


def piece_asset(here, name):
    """Piece *name*'s asset, its tiers and facts, as a namespace with main()."""
    import asset_build
    import mill_build as MB
    asset_build.check_toolchain()
    boxes = PIECES[name]
    A = asset_build.Asset(name, here, VARIANTS[name], DEFAULT[name], night_lit=False)
    K = MB.Kit(SIZE, R, PATCHES)

    def build_lod(level):
        parts = [s for i, b in enumerate(boxes) for s in container(K, b, i * (H + GAP), level)]
        return MB.assemble("%s_LOD%d" % (name, level), parts)

    def facts():
        """The plan outline is the footprint; no door, storey or dwelling."""
        return {"hero": False, "dwellings": 0, "storeys": [], "doors": [],
                "footprint": [(0.0, 0.0), (W, 0.0), (W, L), (0.0, L)]}

    def build_all():
        return A.build_all(check_layout, build_lod)
    return types.SimpleNamespace(asset=A, build_all=build_all, facts=facts, main=lambda: A.main(build_all, facts))


if __name__ == "__main__":
    if sys.argv[1:] == ["export"]:
        import yard_timber
        for piece in PIECES:
            for path in yard_timber.export(layout(piece), os.path.join(FOLDER, piece, "export")):
                print(os.path.relpath(path, os.path.join(HERE, "..")))
    elif sys.argv[1:] == ["check"]:
        print(check_layout() or "layout ok")
    else:
        print(__doc__)
