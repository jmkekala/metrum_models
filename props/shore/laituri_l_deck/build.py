# SPDX-License-Identifier: GPL-3.0-or-later

"""Deterministic rebuild of laituri_l_deck, an L-shaped deck dock.

A 2.0 m wide walkway out to a 4.4 x 3.2 m deck that turns to the side: narrow
boards on a deep framed underside, on five coated steel piles, one of which
rises as a grab post beside the bathing ladder, and a plain box bench. Dimensions,
atlas layout and textures live in laituri_l_deck_atlas.py beside this file;
the kits are scripts/laituri.py and scripts/yard_timber.py. From the
repository root, textures first (system Python with scipy and Pillow):

    python3 props/shore/laituri_l_deck/laituri_l_deck_atlas.py export
    blender --background --python props/shore/laituri_l_deck/build.py

`-- facts` rewrites the sidecar alone, `-- variants` the sheet alone.

Every part is a closed solid, running a few millimetres into its neighbour;
on LOD0 the walkway and the head stand an open joint apart.

    LOD0  both decks' boards as slabs over framed timbers, piles eight-sided,
          the bench's three seat boards on a box, the ladder with five steps
    LOD1  the deck one L-shaped slab on one solid frame, piles five-sided,
          the seat one slab, the ladder's rails three-sided, four steps
    LOD2  piles three-sided, the ladder's rails bare bars
    LOD3  the deck and its frame one solid, each pile four triangles, the
          bench a seat over sides that lean in to a keel, no ladder

Pivot: on the shore line at the middle of the root. The dock runs toward +Y;
nothing lies behind y = 0.
"""

import importlib
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import laituri_l_deck_atlas as L  # noqa: E402
importlib.reload(L)            # an interactive session must not keep a stale layout
import laituri as KIT  # noqa: E402

D, S = L.D, L.SHEET
WALK = (-L.WALK, L.WALK, 0.0, L.Y_HEAD - L.JOINT)
HEAD = (-L.WALK, L.X1, L.Y_HEAD, L.LENGTH)
OUTLINE = [(-L.WALK, 0.0), (L.WALK, 0.0), (L.WALK, L.Y_HEAD), (L.X1, L.Y_HEAD),
           (L.X1, L.LENGTH), (-L.WALK, L.LENGTH)]
_I = L.LIP
FRAME_RING = [(-L.WALK + _I, _I), (L.WALK - _I, _I), (L.WALK - _I, L.Y_HEAD + _I),
              (L.X1 - _I, L.Y_HEAD + _I), (L.X1 - _I, L.LENGTH - _I),
              (-L.WALK + _I, L.LENGTH - _I)]


def bench(level):
    """A closed box under a seat of three boards."""
    (x0, x1), (y0, y1) = L.SEAT_X, L.SEAT_Y
    zt, zu, zd = L.SEAT_Z, L.SEAT_Z - L.SEAT_T, L.Z_DECK - 0.006
    top = S.rect_uv("bench", lambda co: co[1] - y0, lambda co: co[0] - x0)
    side = S.rect_uv("bench_side", lambda co: co[1] - y0, lambda co: max(co[2] - zd, 0.0))
    end = S.rect_uv("bench_side", lambda co: co[0] - x0, lambda co: max(co[2] - zd, 0.0))
    if level == 3:                      # the seat over a keel hidden in the deck
        B = K.new()
        xc, zk = (x0 + x1) / 2.0, D.zf + 0.03
        a, b = (xc, y0, zk), (xc, y1, zk)
        p = [(x0, y0, zt), (x1, y0, zt), (x1, y1, zt), (x0, y1, zt)]
        B.face(p, top)
        B.face([p[1], a, b, p[2]], side)
        B.face([p[3], b, a, p[0]], side)
        B.face([p[0], a, p[1]], end)
        B.face([p[2], b, p[3]], end)
        return [B]
    i = L.SEAT_LIP
    out = [K.box(x0 + i, x1 - i, y0 + i, y1 - i, zd, zu + 0.004, [end, side, end, side],
                 "dark", "dark")]
    if level == 0:
        for k in range(3):
            x = x0 + L.SEAT_W / 2.0 + k * (L.SEAT_W + L.SEAT_GAP)
            out.append(K.board("seat", (x, y0, zt - L.SEAT_T / 2), (x, y1, zt - L.SEAT_T / 2),
                               (0, 0, 1), end="end_seat"))
        return out
    edge = S.strip_uv("seat", lambda co: co[0] + co[1], lambda co: L.SEAT_W + co[2] - zu)
    return out + [K.box(x0, x1, y0, y1, zu, zt, edge, top, "dark")]


def ladder(level):
    d, z0 = L.RAIL_D, L.LADDER_FOOT
    at = (L.LADDER_X, L.Y_HEAD, -1, L.LADDER_W)
    top = L.Z_DECK + L.CURL
    if level == 2:
        return D.rail_spikes(*at, d, z0, top, r=L.RAIL_R, wide=0.045)
    foot = (-0.16, L.Z_DECK - 0.006)
    if level == 1:
        return D.ladder(*at, [foot, (-0.16, top), (d, top), (d, z0)], L.TREADS[:4], n=3,
                        r=L.RAIL_R)
    path = [foot, (-0.16, top - 0.05), (-0.11, top), (d - 0.05, top), (d, top - 0.05), (d, z0)]
    return D.ladder(*at, path, L.TREADS, n=6, r=L.RAIL_R)


def parts(level):
    if level == 0:
        out = [D.deck(KIT.rect(*WALK)), D.deck(KIT.rect(*HEAD))]
        # the walkway's frame runs on to the head's, over the first piles
        for deck, joists in zip((WALK[:3] + (WALK[3] + L.LIP,), HEAD), L.JOISTS):
            out += D.framing(*deck, joists)
    elif level < 3:
        out = [D.deck(OUTLINE), D.tray(FRAME_RING)]
    else:
        out = [D.deck(OUTLINE, far=(L.LIP, L.LIP))]
    for i, (x, _, top) in enumerate(D.piles):
        phase = 0.5 if x > 0 else 0.0                   # a flat side outward
        out.append(D.pile(i, 8, chamfer=0.012 if top > L.Z_DECK else 0.0) if level == 0 else
                   D.pile(i, 5) if level == 1 else
                   D.pile(i, 3, r=0.092, phase=phase) if level == 2 else
                   D.spike(i, 0.100, phase=phase))
    return out + bench(level) + (ladder(level) if level < 3 else [])


P = KIT.prop(HERE, L, D, parts, OUTLINE)
K = P.kit

if __name__ == "__main__":
    P.main()
