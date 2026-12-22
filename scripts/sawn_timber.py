# SPDX-License-Identifier: GPL-3.0-or-later

"""Sawn timber in packages, painted on an atlas.Canvas: the ends of the boards,
their long edges, a package's top, and the white film a package is wrapped in.

    import sawn_timber as ST
    ST.edges(c, rect, layers=15, gap=0.022, seed=3, stickers=0.6)
    ST.ends(c, rect, cols=8, layers=21, gap=0.004, seed=5)
    ST.film(c, rect, seed=7)

A *rect* is (x, y, w, h, px per metre) with V up. Boards run along U in
edges() and in top(along="x"). *gap* is the height in metres between two
layers: a finger's breadth where the timber is stickered to dry, with the
stickers' ends every *stickers* metres, or a hairline in a planed package.
Material ids 60 up are this module's; SURFACE and FIXED give them to
atlas.orm() and atlas.albedo(). numpy only.
"""

import numpy as np

import atlas

PAD = 3
(ID_EDGE, ID_END, ID_FACE, ID_GAP, ID_BEARER, ID_STRAP, ID_FILM) = range(60, 67)
SURFACE = {ID_EDGE: (0.80, 0.0), ID_END: (0.84, 0.0), ID_FACE: (0.76, 0.0), ID_GAP: (0.95, 0.0),
           ID_BEARER: (0.88, 0.0), ID_STRAP: (0.50, 0.0), ID_FILM: (0.42, 0.0)}
FIXED = {ID_EDGE: (206, 178, 134), ID_END: (203, 168, 118), ID_FACE: (212, 188, 148),
         ID_GAP: (40, 32, 25), ID_BEARER: (158, 132, 98), ID_STRAP: (46, 48, 50),
         ID_FILM: (219, 221, 219)}
BOARDS = (ID_EDGE, ID_END, ID_FACE, ID_BEARER)


def _u(seed, *k):
    return float(atlas.hash_unit(seed, *k))


def _grid(c, rect, bleed):
    """The samples of a rect and its bleed, clamped to the rect: what lies
    past an edge is the edge's own."""
    x, y, w, h, p = rect
    sy, sx, Y, X = c.field(x - bleed, x + w + bleed, y - bleed, y + h + bleed)
    return sy, sx, np.clip(X - x, 0.0, w - 0.01) / p, np.clip(Y - y, 0.0, h - 0.01) / p


def _put(c, sy, sx, mid, shade, ao, height):
    c.mid[sy, sx], c.shade[sy, sx], c.ao[sy, sx], c.height[sy, sx] = mid, shade, ao, height


def edges(c, rect, layers, gap, seed, stickers=None, foot=0.0, bleed=PAD):
    """The long side of a package: the boards' edges in *layers*, over a
    *foot* metres high for the bearers it stands on, whose ends show there."""
    x, y, w, h, p = rect
    sy, sx, U, V = _grid(c, rect, bleed)
    pitch = (h / p - foot) / layers
    n = np.floor((V - foot) / pitch).astype(int)
    f = (V - foot) - n * pitch                  # height over the layer's foot
    tone = 0.84 + 0.28 * atlas.hash_unit(seed, n)
    # a layer's outer board is not one length: a second one goes on from here
    joint = w / p * (0.25 + 0.5 * atlas.hash_unit(seed + 1, n))
    tone = tone * np.where(U > joint, 0.90 + 0.2 * atlas.hash_unit(seed + 2, n), 1.0)
    # some edges lie a little back
    back = atlas.hash_unit(seed + 3, n) < 0.18
    wood = (f >= gap) & (V >= foot)
    mid = np.where(wood, ID_EDGE, ID_GAP)
    shade = np.where(wood, np.where(back, tone * 0.80, tone), 1.0)
    height = np.where(wood, np.where(back, -0.012, 0.0), -0.03)
    ao = np.where(wood, np.where(back, 0.85, 1.0), 0.45)
    if stickers:
        k = np.round((U - 0.12) / stickers)
        at = np.clip(k, 0, np.floor((w / p - 0.24) / stickers + 0.5)) * stickers + 0.12
        s = (np.abs(U - at) < 0.032) & ~wood & (V >= foot)
        mid, shade = np.where(s, ID_BEARER, mid), np.where(s, 0.95, shade)
        ao, height = np.where(s, 0.8, ao), np.where(s, -0.008, height)
    if foot:
        m = max(2, int(round(w / p / 1.4)))
        at = (np.floor(U / (w / p) * m) + 0.5) * w / p / m
        s = (np.abs(U - at) < 0.055) & (V < foot)
        mid, shade = np.where(s, ID_BEARER, mid), np.where(s, 0.92, shade)
        ao, height = np.where(s, 0.8, ao), np.where(s, -0.01, height)
    _put(c, sy, sx, mid, shade, ao, height)


def ends(c, rect, cols, layers, gap, seed, foot=0.0, back=0.10, bleed=PAD):
    """The boards' ends, *cols* abreast in *layers*: every board its own tone,
    a share *back* of them shorter than the rest and so in shade. Between
    stickered layers the first sticker shows across the package."""
    x, y, w, h, p = rect
    sy, sx, U, V = _grid(c, rect, bleed)
    pitch, bw = (h / p - foot) / layers, w / p / cols
    n = np.floor((V - foot) / pitch).astype(int)
    f = (V - foot) - n * pitch
    k = np.floor(U / bw).astype(int)
    g = U - k * bw
    side = 0.0045
    tone = 0.78 + 0.36 * atlas.hash_unit(seed, n, k)
    deep = atlas.hash_unit(seed + 1, n, k)
    short = deep < back
    # the year rings: a slow tilt of tone across an end, its own way round
    tilt = (g / bw - 0.5) * (atlas.hash_unit(seed + 2, n, k) - 0.5) * 0.22
    wood = (f >= gap) & (V >= foot) & (g > side) & (g < bw - side)
    mid = np.where(wood, ID_END, ID_GAP)
    shade = np.where(wood, np.where(short, 0.58, 1.0) * tone * (1.0 + tilt), 1.0)
    ao = np.where(wood, np.where(short, 0.62, 1.0), 0.5)
    height = np.where(wood, np.where(short, -0.03, -0.012 * deep), -0.03)
    if gap > 0.015:                             # the sticker, a hand's breadth in
        s = (f < gap) & (V >= foot)
        mid, shade, ao = np.where(s, ID_BEARER, mid), np.where(s, 0.50, shade), np.where(s, 0.5, ao)
    if foot:                                    # the bearer lies along the picture, set back
        s = V < foot
        mid, shade = np.where(s, ID_BEARER, mid), np.where(s, 0.36, shade)
        ao, height = np.where(s, 0.45, ao), np.where(s, -0.03, height)
    _put(c, sy, sx, mid, shade, ao, height)


def top(c, rect, boards, seed, along="x", bleed=PAD):
    """The upper layer seen from above: *boards* side by side along U or V."""
    x, y, w, h, p = rect
    sy, sx, U, V = _grid(c, rect, bleed)
    q = V if along == "x" else U
    bw = (h if along == "x" else w) / p / boards
    k = np.floor(q / bw).astype(int)
    g = q - k * bw
    grain = atlas.noise(c, seed + 9, 14.0, 0.8)[sy, sx] if along == "x" else \
        atlas.noise(c, seed + 9, 0.8, 14.0)[sy, sx]
    wood = (g > 0.004) & (g < bw - 0.004)
    tone = (0.86 + 0.24 * atlas.hash_unit(seed, k)) * (1.0 + 0.035 * grain)
    _put(c, sy, sx, np.where(wood, ID_FACE, ID_GAP), np.where(wood, tone, 1.3),
         np.where(wood, 1.0, 0.6), np.where(wood, 0.0, -0.02))


def _creases(c, seed, sy, sx, along):
    """The film's folds: long low waves along its length, small ones across."""
    a, b = (26.0, 2.2) if along == "x" else (2.2, 26.0)
    return (0.6 * atlas.noise(c, seed, a, b)[sy, sx] + 0.5 * atlas.noise(c, seed + 1, 5.0, 5.0)[sy, sx]
            + 0.3 * atlas.noise(c, seed + 2, b, a)[sy, sx])


def film(c, rect, seed, along="x", foot=0.0, straps=(), bleed=PAD):
    """White film over a whole face: folds, the packages' *straps* drawn tight
    round it at those shares of its length, bearers' dark under a *foot*."""
    x, y, w, h, p = rect
    sy, sx, U, V = _grid(c, rect, bleed)
    n = _creases(c, seed, sy, sx, along)
    s = V >= foot
    _put(c, sy, sx, np.where(s, ID_FILM, ID_GAP), np.where(s, 1.0 + 0.035 * n, 1.0),
         np.where(s, 1.0 - 0.05 * np.clip(-n, 0, 2), 0.45), np.where(s, 0.006 * n, -0.03))
    if foot:
        m = max(2, int(round(w / p / 1.4)))
        for i in range(m):
            q = x + (i + 0.5) * w / m
            c.paint(q - 0.055 * p, q + 0.055 * p, y - bleed, y + foot * p, ID_BEARER, 0.92, 0.8, height=-0.01)
    for t in straps:
        a = (x + t * w - 0.012 * p, x + t * w + 0.012 * p, y + foot * p, y + h + bleed) if along == "x" else \
            (x - bleed, x + w + bleed, y + t * h - 0.012 * p, y + t * h + 0.012 * p)
        c.mul(a[0] - 1.5 * (along == "x"), a[1] + 1.5 * (along == "x"),
              a[2] - 1.5 * (along != "x"), a[3] + 1.5 * (along != "x"), 0.90, ao=0.85)
        c.paint(*a, ID_STRAP, 1.0, 0.9, height=-0.004)


def hood(c, rect, seed, lip=0.075, foot=0.0, bleed=PAD):
    """The film's edge over the ends of a wrapped package: a lip round its top
    and both sides, drawn in over the ends with a ragged border."""
    x, y, w, h, p = rect
    sy, sx, U, V = _grid(c, rect, bleed)
    n = _creases(c, seed, sy, sx, "x")
    wave = 0.022 * atlas.noise(c, seed + 5, 5.0, 5.0)[sy, sx]
    corner = 0.10 * np.exp(-np.minimum(U, w / p - U) / 0.16)        # gathered at the top corners
    s = ((h / p - V < lip * 1.35 + wave + corner) | (np.minimum(U, w / p - U) < lip * 0.75 + wave)) & (V >= foot)
    edge = np.where(s, 1.0 + 0.04 * n, 1.0)
    c.mid[sy, sx] = np.where(s, ID_FILM, c.mid[sy, sx])
    c.shade[sy, sx] = np.where(s, edge * 0.97, c.shade[sy, sx])
    c.ao[sy, sx] = np.where(s, 0.95, c.ao[sy, sx])
    c.height[sy, sx] = np.where(s, 0.004 + 0.005 * n, c.height[sy, sx])
