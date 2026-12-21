# SPDX-License-Identifier: GPL-3.0-or-later

"""Deterministic rebuild of terassi_kaide, the railed yard deck.

A 3.6 x 3.0 m timber deck 0.30 m over the lawn, a board railing on two sides
in an L, a bench along the back railing and one step at the open front.
Dimensions, atlas layout and textures live in terassi_kaide_atlas.py beside
this file; the kit is scripts/yard_timber.py. From the repository root,
textures first (system Python with scipy and Pillow):

    python3 props/yard/terassi_kaide/terassi_kaide_atlas.py export
    blender --background --python props/yard/terassi_kaide/build.py

`-- facts` rewrites the sidecar alone, `-- variants` the sheet alone.

Every part is a closed solid, running a few millimetres into its neighbour.
The deck and the step are one union, solid down to the ground, so nothing
shows under them.

    LOD0  the deck boards' lip over the skirt; every rail board, post,
          bench board and leg
    LOD1  the lips painted, each rail board one L round the corner, the
          posts and legs three-sided, the bench one slab
    LOD2  the bench's legs and the dark between them painted on one box

Pivot: on the ground at the plan bounds' centre, step included, 0.16 m in
front of the deck's middle. Front: the open side with the step toward -Y.
"""

import importlib
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import terassi_kaide_atlas as L  # noqa: E402
importlib.reload(L)            # an interactive session must not keep a stale layout
import yard_timber as YT  # noqa: E402

S = L.SHEET


def x_from(x0):
    return lambda co: co[0] - x0


def y_from(y0):
    return lambda co: co[1] - y0


def z_from(z0):
    return lambda co: co[2] - z0


def platform(level):
    """The deck and the step."""
    dx, dy, zt = L.DX, L.DY, L.Z_DECK
    sx, sy, sz = L.STEP_X, -dy - L.STEP_D, L.STEP_Z
    front = S.rect_uv("skirt_x", x_from(-dx), z_from(0.0))
    side = S.rect_uv("skirt_y", y_from(-dy), z_from(0.0))
    deck = S.rect_uv("deck", x_from(-dx), y_from(-dy))
    riser = S.rect_uv("riser", x_from(-sx), z_from(0.0))
    tread = S.rect_uv("tread", x_from(-sx), y_from(sy))
    if level > 0:
        # the step's foot runs into the deck, whose front it stands against
        return [K.box(-dx, dx, -dy, dy, 0.0, zt, [front, side, front, side], deck, "dark"),
                K.box(-sx, sx, sy, -dy + 0.01, 0.0, sz, [riser, riser, "dark", riser], tread,
                      "dark")]
    t, lip = L.DECK_T, L.LIP
    ex, ey = S.strip_uv("edge", x_from(0.0), z_from(zt - t)), S.strip_uv(
        "edge", y_from(0.0), z_from(zt - t))
    es = S.strip_uv("edge", x_from(0.7), z_from(sz - t))
    return [K.box(-dx + lip, dx - lip, -dy + lip, dy - lip, 0.0, zt - t + 0.004,
                  [front, side, front, side], "dark", "dark"),
            K.box(-dx, dx, -dy, dy, zt - t, zt, [ex, ey, ex, ey], deck, "dark"),
            K.box(-sx + lip, sx - lip, sy + lip, -dy + 2 * lip, 0.0, sz - t + 0.004,
                  [riser, riser, "dark", riser], "dark", "dark"),
            K.box(-sx, sx, sy, -dy + lip + 0.006, sz - t, sz, [es, es, "dark", es], tread, "dark")]


def rail_boards(level):
    """Three boards on the posts' outside and the handrail over them."""
    dx, dy = L.DX, L.DY
    out = []
    rows = [("rail", z, L.RAIL_W, L.RAIL_T) for z in L.RAILS]
    rows.append(("cap", L.RAIL_TOP - L.CAP_T, L.CAP_T, L.CAP_W))
    for k, (name, z0, h, depth) in enumerate(rows):
        flat = name == "cap"
        if level == 0:
            zc = z0 + h / 2.0
            up_b = (0, 0, 1) if flat else (0, 1, 0)
            up_s = (0, 0, 1) if flat else (-1, 0, 0)
            out.append(K.board(name, (-dx, dy - depth / 2, zc), (dx, dy - depth / 2, zc), up_b))
            out.append(K.board(name, (-dx + depth / 2, -dy, zc),
                               (-dx + depth / 2, dy - depth - 0.003, zc), up_s))
            continue
        ring = [(-dx, -dy), (-dx + depth, -dy), (-dx + depth, dy - depth), (dx, dy - depth),
                (dx, dy), (-dx, dy)]
        w, t, _ = S.strips[name]
        u = 1.3 * k
        if flat:
            edge = S.strip_uv(name, lambda co: co[0] + co[1] + u, lambda co: w + co[2] - z0)
            top = S.strip_uv(name, lambda co: co[0] + co[1] + u, lambda co: min(
                co[0] + dx, dy - co[1]))
            out.append(L_prism(ring, z0, z0 + h, edge, top, K.patch("dark")))
        else:
            face = S.strip_uv(name, lambda co: co[0] + co[1] + u, z_from(z0))
            lid = S.strip_uv(name, lambda co: co[0] + co[1] + u, lambda co: w + t / 2)
            out.append(L_prism(ring, z0, z0 + h, face, lid, lid))
    return out


def L_prism(ring, z0, z1, sides, top, bottom):
    return K.SB.prism(K.new(), ring, z0, z1, sides, top, bottom)


def posts(level):
    dx, dy = L.DX, L.DY
    at = [(x, dy - L.POST_IN) for x in L.POSTS_BACK] + [(-dx + L.POST_IN, y)
                                                        for y in L.POSTS_SIDE]
    out = []
    z0, z1 = L.Z_DECK - 0.01, L.RAIL_TOP - L.CAP_T + 0.01
    for x, y in at:
        if level == 0:
            out.append(K.board("post", (x, y, z0), (x, y, z1), (0, -1, 0)))
        else:
            out.append(K.tube("post", [(x, y, z0), (x, y, z1)], 0.056, n=3, smooth=False,
                              phase=0.25))
    return out


def bench(level):
    (x0, x1), y0, y1 = L.SEAT_X, L.SEAT_Y0, L.SEAT_Y1
    zt, t = L.SEAT_Z, L.SEAT_T
    zd = L.Z_DECK - 0.008
    out = []
    if level == 0:
        for k in range(L.SEAT_N):
            y = y0 + L.SEAT_W / 2 + k * (L.SEAT_W + L.SEAT_GAP)
            out.append(K.board("seat", (x0, y, zt - t / 2), (x1, y, zt - t / 2), (0, 0, 1),
                               end="end_seat"))
        for x in L.LEGS:
            zb = zt - t - L.LEG_W / 2 + 0.005
            out.append(K.board("leg", (x, y0 + 0.03, zb), (x, y1 + 0.01, zb), (1, 0, 0),
                               end="end_seat"))
            out.append(K.board("leg", (x + L.LEG_T - 0.001, y0 + 0.09, zd),
                               (x + L.LEG_T - 0.001, y0 + 0.09, zt - t + 0.003), (1, 0, 0),
                               end="end_seat"))
        return out
    top = S.rect_uv("bench", x_from(x0), y_from(y0))
    if level > 1:
        legs = S.rect_uv("bench_front", x_from(x0), z_from(L.Z_DECK))
        out.append(K.box(x0 + 0.04, x1 - 0.04, y0 + 0.09, y1 - 0.06, zd, zt - t + 0.004,
                         [legs, "dark", "dark", "dark"], "dark", "dark"))
    front = S.strip_uv("seat", x_from(0.0), lambda co: L.SEAT_W + co[2] - zt + t)
    out.append(K.box(x0, x1, y0, y1, zt - t, zt, front, top, "dark"))
    for x in L.LEGS if level == 1 else ():
        foot = (x + 0.03, y0 + 0.09, zd)
        out.append(K.tube("leg", [foot, foot[:2] + (zt - t + 0.004,)], 0.052, n=3,
                          end="end_seat", smooth=False, phase=0.25))
    return out


def parts(level):
    return [YT.Fuse(platform(level))] + rail_boards(level) + posts(level) + bench(level)


FOOTPRINT = [(-L.DX, -L.DY), (-L.STEP_X, -L.DY), (-L.STEP_X, -L.DY - L.STEP_D),
             (L.STEP_X, -L.DY - L.STEP_D), (L.STEP_X, -L.DY), (L.DX, -L.DY), (L.DX, L.DY),
             (-L.DX, L.DY)]
P = YT.Prop(HERE, L, parts, FOOTPRINT)
K = P.kit

if __name__ == "__main__":
    P.main()
