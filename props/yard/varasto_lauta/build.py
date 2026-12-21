# SPDX-License-Identifier: GPL-3.0-or-later

"""Deterministic rebuild of varasto_lauta, the boarded garden shed.

A 2.4 x 3.0 m shed under a tiled gable roof, a double door in the front
gable. Dimensions, atlas layout and textures live in varasto_lauta_atlas.py
beside this file; the kit is scripts/yard_timber.py. From the repository
root, textures first (system Python with scipy and Pillow):

    python3 props/yard/varasto_lauta/varasto_lauta_atlas.py export
    blender --background --python props/yard/varasto_lauta/build.py

`-- facts` rewrites the sidecar alone, `-- variants` the sheet alone.

Every tier is one union of the walls, the roof, the four barge boards, the
ridge tile and the door's ramp:

    LOD0  door and window recessed
    LOD1  the window flat
    LOD2  the door flat too, the ridge tile a plain ridge

Pivot: on the ground at the plan bounds' centre, the roof's. Front: the
door gable toward -Y.
"""

import importlib
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import varasto_lauta_atlas as L  # noqa: E402
importlib.reload(L)            # an interactive session must not keep a stale layout
import shell_build as SB  # noqa: E402
import yard_timber as YT  # noqa: E402

S = L.SHEET


def walls(level):
    """The body: four walls up to the roof's underside, openings recessed."""
    B = K.new()
    hw, hd = L.HW, L.HD
    top = 0.02                              # into the roof, so the union cuts clean
    faces = (("front", (-hw, -hd), (hw, -hd)), ("east", (hw, -hd), (hw, hd)),
             ("back", (hw, hd), (-hw, hd)), ("west", (-hw, hd), (-hw, -hd)))
    for name, p0, p1 in faces:
        fr = SB.Frame(p0, p1)
        uv = S.rect_uv(name, fr.s_of, lambda co: co[2])
        w = fr.L
        ze = L.Z_WALL + top
        outline = [(0.0, 0.0), (w, 0.0), (w, ze), (0.0, ze)]
        holes = []
        if name in ("front", "back"):
            outline.insert(3, (w / 2, L.Z_APEX + top))
        if name == "front" and level < 2:
            holes = [((w - L.DOOR_W) / 2, (w + L.DOOR_W) / 2, L.Z_BASE, L.Z_BASE + L.DOOR_H,
                      L.DOOR_DEPTH)]
        if name == "east" and level < 1:
            s = L.WIN_Y + hd
            holes = [(s - L.WIN_W / 2, s + L.WIN_W / 2, L.WIN_Z, L.WIN_Z + L.WIN_H, L.WIN_DEPTH)]
        SB.fill_region(B, fr, outline, [SB.rect_poly(r[:4]) for r in holes], uv)
        for r in holes:
            SB.recess(B, fr, SB.rect_poly(r[:4]), 0.0, -r[4], uv, K.patch("reveal"))
    dark = K.patch("dark")
    B.face([(-hw, -hd, 0.0), (hw, -hd, 0.0), (hw, hd, 0.0), (-hw, hd, 0.0)], dark)
    ze, za = L.Z_WALL + top, L.Z_APEX + top
    for sx in (-1, 1):
        B.face([(sx * hw, -hd, ze), (sx * hw, hd, ze), (0.0, hd, za), (0.0, -hd, za)], dark)
    return B


def roof():
    """The tiled slab between the barge boards."""
    y = L.RY - L.BARGE_T
    poly = [(-L.RX, L.z_under(L.RX)), (0.0, L.Z_APEX), (L.RX, L.z_under(L.RX)),
            (L.RX, L.z_top(L.RX)), (0.0, L.ZR), (-L.RX, L.z_top(L.RX))]

    def along(co):
        return co[1] + L.RY

    def up(co):
        return (L.RX - abs(co[0])) / L.COS
    soffit = S.rect_uv("soffit", along, up)
    tile = S.rect_uv("roof", along, up)
    fascia = S.strip_uv("fascia", along, lambda co: co[2] - L.z_under(L.RX))
    return K.extrude([(x, -y, z) for x, z in poly], (0.0, 2 * y, 0.0),
                     [soffit, soffit, fascia, tile, tile, fascia],
                     K.patch("end"), K.patch("end"))


def barge_boards():
    out = []
    mid = L.BARGE_W / 2.0 / L.COS - L.BARGE_UP / L.COS     # plumb, under the tiles
    for sy in (-1, 1):
        y = sy * (L.RY - L.BARGE_T / 2.0)
        for sx in (-1, 1):
            out.append(K.board("barge", (sx * L.RX, y, L.z_top(L.RX) - mid),
                               (0.0, y, L.ZR - mid), (0, sy, 0),
                               cuts=((1, 0, 0), (1, 0, 0)), u=0.3 + sx + 2 * sy))
    return out


def ridge(level):
    """The ridge tile, over the barge boards' peaks to 5 mm short of their
    faces: flush, the two would leave corners in line on one edge."""
    w, up = 0.10, L.RIDGE_UP
    foot = L.z_top(w) - 0.012
    prof = [(-w, foot), (w, foot), (0.05, L.ZR + up), (-0.05, L.ZR + up)]
    if level > 1:
        prof = [(-w, foot), (w, foot), (0.0, L.ZR + up)]
    arc = [0.0]
    for (ax, az), (bx, bz) in zip(prof[1:], prof[2:] + prof[:1]):
        arc.append(arc[-1] + ((bx - ax) ** 2 + (bz - az) ** 2) ** 0.5)
    B = K.new()
    y0, y1 = 0.005 - L.RY, L.RY - 0.005
    px, row = S.m, S.rows["ridge"][0]
    ring = prof[1:] + prof[:1]
    girth = px(L.SHEET.strips["ridge"][0]) / arc[len(ring) - 1]
    for k in range(len(ring) - 1):
        (ax, az), (bx, bz) = ring[k], ring[k + 1]
        # the tile's girth onto the strip, a little squeezed
        va, vb = row + arc[k] * girth, row + arc[k + 1] * girth
        B.face([(ax, y0, az), (ax, y1, az), (bx, y1, bz), (bx, y0, bz)],
               [(0.0, va), (px(y1 - y0), va), (px(y1 - y0), vb), (0.0, vb)])
    end = S.strip_uv("ridge", lambda co: 0.2, lambda co: 0.1)
    B.face([(-w, y0, foot), (w, y0, foot), (w, y1, foot), (-w, y1, foot)], K.patch("dark"))
    for y in (y0, y1):
        B.face([(x, y, z) for x, z in prof], end)
    return B


def ramp():
    x, y0, y1, z = L.DOOR_W / 2, -L.HD - L.RAMP_D, -L.HD, L.RAMP_Z
    top = S.rect_uv("ramp", lambda co: co[0] + x, lambda co: co[1] - y0)
    side = K.patch("plank")
    return K.extrude([(-x, y0, 0.0), (-x, y1, 0.0), (-x, y1, z)], (2 * x, 0.0, 0.0),
                     [K.patch("dark"), side, top], side, side)


def parts(level):
    return [YT.Fuse([walls(level), roof(), ridge(level), ramp()] + barge_boards())]


FOOTPRINT = [(-L.HW, -L.HD), (L.HW, -L.HD), (L.HW, L.HD), (-L.HW, L.HD)]
P = YT.Prop(HERE, L, parts, FOOTPRINT)
K = P.kit

if __name__ == "__main__":
    P.main()
