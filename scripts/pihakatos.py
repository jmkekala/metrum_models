# SPDX-License-Identifier: GPL-3.0-or-later

"""The housing company shelters of props/yard/ (jatekatos_lauta,
pyorakatos_lauta): what makes the two a set, on scripts/yard_timber.py.

Upright boards with open gaps, painted dark on both faces, under a thin
single-pitch sheet roof. A shelter keeps its plan, its atlas layout and its
furniture; here are the shared halves:

    VARIANTS, FIXED, SURFACE    the colours and the ids 1 to 9 behind them
    wall_band(), trim(), fascia(), roof(), soffit(), weather()
                                painters for an atlas.Canvas
    prism(), roof_slab()        closed solids for a build.py's kit

The boards run on an 0.125 m pitch, 8 px at 64 texels/m, so a band of them
wraps in U on the sheet's width; a wall n boards long is span(n) metres, and
begins and ends on a whole board. numpy only at import.
"""

import math

import numpy as np

import atlas
import weathering
import yard_timber as YT

BOARD, TRIM, GAP, SHEET, SOFFIT, RAIL, STEEL = range(1, 8)
CLEAN = (GAP,)
SURFACE = {BOARD: (0.82, 0.0), TRIM: (0.80, 0.0), GAP: (0.95, 0.0), SHEET: (0.60, 0.0),
           SOFFIT: (0.85, 0.0), RAIL: (0.85, 0.0), STEEL: (0.55, 0.0)}


def _paint(board, trim, sheet):
    return {BOARD: board, TRIM: trim, SHEET: sheet,
            RAIL: tuple(int(v * 0.62) for v in board)}


VARIANTS = {"red_ochre": _paint((122, 58, 46), (116, 55, 44), (70, 71, 72)),
            "dark_grey": _paint((74, 76, 77), (68, 70, 71), (62, 64, 66)),
            "brown": _paint((92, 70, 54), (86, 65, 50), (66, 64, 62))}
DEFAULT_VARIANT = "red_ochre"
FIXED = {GAP: (30, 28, 27), SOFFIT: (158, 138, 110), STEEL: (138, 141, 139)}

PITCH, BOARD_W = 0.125, 0.09375                 # a board and its gap: 6 px and 2


def span(n):
    """The length of *n* boards, from the first's edge to the last's."""
    return n * PITCH - (PITCH - BOARD_W)


# ================================================================ painting
def wall_band(c, sheet, name, rails, inner=False, foot=0.0, seed=1):
    """A wrapping band of upright boards, V the height from the wall's foot.
    *rails* are the heights of the lengthwise timbers behind them: seen
    through the gaps from outside, lying over the boards on the *inner*
    face. Under *foot* metres the boards end and the dark shows."""
    y, h = sheet.rows[name]
    m, n = sheet.m, c.size
    YT.boards(c, (0, y, n, h), BOARD, BOARD_W, PITCH - BOARD_W, along="v", seed=seed,
              gap_mid=GAP, gap_depth=0.020, crown=0.003, tone=0.16, grain=0.07, knots=0.25,
              gap_ao=0.55)
    for z in rails:
        a, b = y + m(z - 0.047), y + m(z + 0.047)
        if inner:
            c.mul(0, n, a - 1.0, a, 0.80, ao=0.7)
            YT.board(c, 0, n, a, b, BOARD, h=0.045, axes="y", shade=0.93)
        else:
            sl = c.sl(0, n, a, b)
            c.mid[sl][c.mid[sl] == GAP] = RAIL
            for x in np.arange(m(BOARD_W) / 2.0, n, m(PITCH)):     # a screw in each board
                c.mul(x - 0.35, x + 0.35, y + m(z) - 0.35, y + m(z) + 0.35, 0.7)
    if foot:
        c.paint(0, n, y, y + m(foot), mid=GAP, shade=1.0, ao=0.6, height=-0.015)


def trim(c, sheet, name, seed=5):
    """The band posts and beams run along, one face wide."""
    YT.strip(c, sheet, name, seed, tone=0.05, grain=0.06, knots=0.3)


def fascia(c, sheet, name):
    """The roof's edge: a painted board under the folded edge of the sheet."""
    y, h = sheet.rows[name]
    YT.strip(c, sheet, name, 9, tone=0.05, grain=0.05, knots=0.2)
    a = y + h - sheet.m(0.040)
    c.mul(0, c.size, a - 0.8, a, 0.85, ao=0.75)
    c.paint(0, c.size, a, y + h, mid=SHEET, shade=1.0, ao=1.0, height=0.008)


def roof(c, rect, bays):
    """Folded sheet with *bays* bays between standing seams down the slope."""
    x, y, w, h = rect
    sy, sx, Y, X = c.field(x, x + w, y, y + h)
    p = w / float(bays)
    k = np.floor((X - x) / p).astype(np.int64)
    d = np.abs(X - x - np.round((X - x) / p) * p)
    rib = np.clip(1.5 - d, 0.0, 1.0)
    c.mid[sy, sx] = SHEET
    c.shade[sy, sx] = ((0.96 + 0.08 * atlas.hash_unit(k, 21)) * (1.0 + 0.10 * rib)
                       ).astype(np.float32)
    c.height[sy, sx] = (0.025 * rib).astype(np.float32)
    c.ao[sy, sx] = np.where((d > 1.3) & (d < 2.6), 0.85, 1.0).astype(np.float32)


def soffit(c, sheet, rect, step, first=0.0, plates=(), mid=TRIM):
    """The roof's underside: boards along U over rafters *step* metres apart,
    the first's middle *first* metres from the rect's left edge. *plates*
    are (low, high) metres up the slope of the timbers or beams, of id
    *mid*, that carry them: painted for the tiers that do not model them."""
    x, y, w, h = rect
    YT.boards(c, rect, SOFFIT, 0.119, 0.006, seed=71, gap_depth=0.003, gap_ao=0.8, tone=0.10)
    half = sheet.m(0.024)
    for u in np.arange(x + sheet.m(first), x + w + half, sheet.m(step)):
        a, b = max(x, u - half), min(x + w, u + half)
        c.mul(max(x, a - 1), min(x + w, b + 1), y, y + h, 0.85, ao=0.7)
        YT.board(c, a, b, y, y + h, SOFFIT, h=0.05, axes="x", shade=0.92)
    for lo, hi in plates:
        c.paint(x, x + w, y + sheet.m(lo), y + sheet.m(hi), mid=mid, shade=0.9, ao=0.8,
                height=0.0)


def weather(c, sheet, outer, inner, roof_rect, slope, foot=0.06, extra_clean=(), steel=()):
    """A few winters in a yard: soil splashed on the boards' feet with a
    little green, paint bleached unevenly, runs on the sheet. *foot* None: a
    wall that hangs clear of the ground takes no splash."""
    w = weathering.Weather(c, clean=(GAP,) + tuple(extra_clean),
                           steel=(SHEET, STEEL) + tuple(steel))
    n = c.size
    w.grime(0.03)
    w.fade((BOARD, TRIM), amount=0.07, base=0.01)
    for name, k in ((outer, 1.0), (inner, 0.7)):
        y, h = sheet.rows[name]
        if foot is not None:
            w.splash(0, n, y + sheet.m(foot), y + sheet.m(1.0), (BOARD,), amount=0.24 * k,
                     fall=0.15)
            w.add("G", 0, n, y, y + h, lambda Y, X, nz: 0.12 * k * nz("blotch") * np.exp(
                -np.clip(Y - y, 0, None) / sheet.m(0.18)), (BOARD,))
        w.add("D", 0, n, y, y + h, lambda Y, X, nz: 0.06 * nz("blotch"), (BOARD, RAIL))
    x, y, rw, h = roof_rect
    w.roof(x, x + rw, y, h, slope, (SHEET,))
    return w


# ============================================================ closed solids
def prism(K, strip, poly, vec, end="end", u0=None):
    """A post, beam or rail: the section *poly* (3D points) swept by *vec*,
    each face along the one-face band *strip*, starting from its middle row
    out so that a narrow face never leaves the band."""
    S = K.sheet
    wide = S.strips[strip][0]
    L = math.sqrt(sum(v * v for v in vec))
    d = [v / L for v in vec]
    u0 = K.start(poly[0], vec) if u0 is None else u0
    fns = []
    for k, a in enumerate(poly):
        b = poly[(k + 1) % len(poly)]
        w = math.dist(a, b)
        e = [(q - p) / w for p, q in zip(a, b)]
        k0 = min(1.0, wide / w)

        def fn(co, a=a, e=e, w=w, k0=k0):
            r = [p - q for p, q in zip(co, a)]
            along = sum(p * q for p, q in zip(r, d))
            return u0 + along, wide / 2 + (sum(p * q for p, q in zip(r, e)) - w / 2) * k0
        fns.append(S.strip_uv(strip, lambda co, f=fn: f(co)[0], lambda co, f=fn: f(co)[1]))
    return K.extrude(poly, vec, fns, K.patch(end), K.patch(end))


def sliver(K, patch, a, b, along_a, along_b):
    """A thin member far away: the tetrahedron between two crossed edges, the
    first centred on *a* and reaching *along_a* either way, the other on *b*
    along *along_b*. Four triangles, its width full where an edge faces."""
    def ends(p, d):
        return [tuple(q + s * v for q, v in zip(p, d)) for s in (-1, 1)]
    pts = ends(a, along_a) + ends(b, along_b)
    B = K.new()
    for k in range(4):
        B.face([pts[i] for i in range(4) if i != k], K.patch(patch))
    return B


def square(x, y, z, a, b=None):
    """A level a x b section round (x, y) at height z."""
    p, q = a / 2.0, (b or a) / 2.0
    return [(x - p, y - q, z), (x + p, y - q, z), (x + p, y + q, z), (x - p, y + q, z)]


def roof_slab(K, rx, ry, under, top, sheet_uv, soffit_uv, split):
    """The roof as one closed solid, its fascias plumb. *under(y)* and
    *top(y)* are its faces' heights. With *split* the underside is cut at x 0,
    for a soffit region mirrored about the middle."""
    B, S = K.new(), K.sheet
    edge = S.strip_uv("fascia", lambda co: co[0] + co[1] + 4.0,
                      lambda co: min(max(co[2] - under(co[1]), 0.0), 9.0))
    xs = (-rx, 0.0, rx) if split else (-rx, rx)
    for y in (-ry, ry):
        B.face([(x, y, under(y)) for x in xs] + [(rx, y, top(y)), (-rx, y, top(y))], edge)
    for x in (-rx, rx):
        B.face([(x, -ry, under(-ry)), (x, ry, under(ry)), (x, ry, top(ry)), (x, -ry, top(-ry))],
               edge)
    B.face([(-rx, -ry, top(-ry)), (rx, -ry, top(-ry)), (rx, ry, top(ry)), (-rx, ry, top(ry))],
           sheet_uv)
    for a, b in zip(xs, xs[1:]):
        B.face([(a, -ry, under(-ry)), (b, -ry, under(-ry)), (b, ry, under(ry)),
                (a, ry, under(ry))], soffit_uv)
    return B
