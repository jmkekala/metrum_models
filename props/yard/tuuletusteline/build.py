# SPDX-License-Identifier: GPL-3.0-or-later

"""Deterministic rebuild of tuuletusteline, the rug airing and washing-line
frame.

Two tube hoops 3.6 m apart with washing lines between them, a slatted shelf
outside one, two rag rugs over the hoops and a sheet on a line. Dimensions,
atlas layout and textures live in tuuletusteline_atlas.py beside this file;
the kit is scripts/yard_timber.py. From the repository root, textures first
(system Python with scipy and Pillow):

    python3 props/yard/tuuletusteline/tuuletusteline_atlas.py export
    blender --background --python props/yard/tuuletusteline/build.py

`-- facts` rewrites the sidecar alone, `-- variants` the sheet alone.

Every part is a closed solid: the tubes run into each other, the rugs hang
over their bars.

    LOD0  six-sided tubes bent at the corners, five lines, slats, hollow rugs
    LOD1  three-sided tubes, the sheet's line alone, the shelf one board
    LOD2  square-cornered hoops, the rugs solid

The rugs, the sheet, both hoops and their crossbars stay on every tier.

Pivot: on the ground at the plan bounds' centre, the shelf included, so
0.12 m from the hoops' middle toward it. No front.
"""

import importlib
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import tuuletusteline_atlas as L  # noqa: E402
importlib.reload(L)            # an interactive session must not keep a stale layout
import yard_timber as YT  # noqa: E402

S = L.SHEET
ACROSS = (0.0, 1.0, 0.0)       # the normal of the hoops' planes
SIDES = ((6, 0.5), (3, 0.75), (3, 0.75))   # a tube's sides, and the phase that keeps its outline


def hoop(level, y):
    a, z, c = L.HX - L.TUBE, L.HOOP_Z - L.TUBE, L.CORNER
    if level == 0:
        bend = [(c * (1 - math.cos(t)), c * (1 - math.sin(t))) for t in (
            0.0, math.pi / 4, math.pi / 2)]
    elif level == 1:
        bend = [(0.0, 0.6 * c), (0.6 * c, 0.0)]
    else:
        bend = [(0.0, 0.0)]
    left = [(-a + dx, z - dz) for dx, dz in bend]
    pts = [(-a, 0.0)] + left + [(-x, q) for x, q in reversed(left)] + [(a, 0.0)]
    n, phase = SIDES[level]
    return K.tube("tube", [(x, y, q) for x, q in pts], L.TUBE, n=n, end="metal", phase=phase,
                  side=ACROSS)


def crossbar(level, y, z):
    a = L.HX - L.TUBE - 0.004
    n, phase = SIDES[level]
    return K.tube("tube", [(-a, y, z), (a, y, z)], L.BAR, n=n, end="metal", phase=phase,
                  side=ACROSS)


def shelf(level):
    y1 = -L.HOOP_Y - L.TUBE - 0.006
    y0 = -L.HOOP_Y - L.TRAY_D
    z = L.TRAY_Z
    out = [crossbar(level, -L.HOOP_Y, z - L.SLAT_T - L.BAR)]
    if level > 0:
        top = S.rect_uv("tray", lambda co: co[0] + L.TRAY_X, lambda co: (co[1] - y0) * (
            L.TRAY_D / (y1 - y0)))
        out.append(K.box(-L.TRAY_X, L.TRAY_X, y0, y1, z - L.SLAT_T, z, "end", top, "end"))
        return out
    for x in (-0.5, 0.5):
        out.append(K.tube("tube", [(x, -L.HOOP_Y, z - L.SLAT_T - 0.010), (
            x, y0 + 0.012, z - L.SLAT_T - 0.010)], 0.012, n=4, end="metal"))
    pitch = (y1 - y0 - L.SLAT_W) / (L.SLATS - 1)
    for k in range(L.SLATS):
        y = y0 + L.SLAT_W / 2 + k * pitch
        out.append(K.board("slat", (-L.TRAY_X, y, z - L.SLAT_T / 2),
                           (L.TRAY_X, y, z - L.SLAT_T / 2), (0, 0, 1)))
    return out


def rug(level, name):
    """Over the top bar, a tail on each side."""
    xm, w, y, ta, tb = L.RUGS[name]
    zc = L.HOOP_Z - L.TUBE
    r, hem, t = L.RUG_R, L.RUG_HEM, L.RUG_T
    x, py, pw, ph = S.rects[name]

    def drape(co):
        """Metres along the rug from its -Y end, and across it."""
        dy, dz = co[1] - y, co[2] - zc
        if dz <= 0.0:
            s = ta + dz if dy < 0.0 else ta + L.RUG_ARC - dz
        else:
            s = ta + L.RUG_ARC * math.atan2(dz, -dy) / math.pi
        return x + S.m(s), py + S.m(co[0] - xm + w / 2)
    turns = (4, 2, 2)[level]
    arc = [(-r * math.cos(math.pi * k / turns), r * math.sin(math.pi * k / turns))
           for k in range(turns + 1)]
    outer = [(-hem, -ta)] + arc + [(hem, -tb)]
    # the far tier's rug is one solid, with no light between the tails
    inner = [(hem - t, -tb), (r - t, 0.0), (0.0, r - t), (-r + t, 0.0), (-hem + t, -ta)]
    inner = (inner, inner[::2], [])[level]
    poly = [(xm - w / 2, y + a, zc + b) for a, b in outer + inner]
    n = len(poly)
    hem_uv = K.patch("hem_a" if name == "rug_a" else "hem_b")
    sides = [drape] * n
    sides[len(outer) - 1] = hem_uv
    if inner:
        sides[-1] = hem_uv
    return K.extrude(poly, (w, 0.0, 0.0), sides, hem_uv, hem_uv,
                     smooth=range(1, 1 + turns))


def line_z(y):
    return L.HOOP_Z - L.TUBE - L.SAG * (1.0 - (y / L.HOOP_Y) ** 2)


def cord(x, level):
    ys = (-1.0, -0.4, 0.4, 1.0) if level == 0 else (-1.0, 0.0, 1.0)
    pts = [(x, L.HOOP_Y * k, line_z(L.HOOP_Y * k)) for k in ys]
    B = K.tube("tube", pts, L.CORD, n=3, end="cord", smooth=False)
    fn = K.patch("cord")
    uv = B.bm.loops.layers.uv.active
    for f in B.bm.faces:
        for loop in f.loops:
            u, v = fn(loop.vert.co)
            loop[uv].uv = (u / S.size, v / S.size)
    return B


def laundry(level):
    """The sheet folded over its line: two leaves that part toward the hem,
    in soft waves along it."""
    n = (8, 3, 3)[level]
    y0, y1 = L.SHEET_Y
    face = S.rect_uv("sheet", lambda co: co[1] - y0, lambda co: co[2] - (
        line_z(co[1]) + 0.012 - L.SHEET_H))
    hem = K.patch("hem_sheet")
    rows = []
    for i in range(n + 1):
        y = y0 + (y1 - y0) * i / n
        zt = line_z(y) + 0.012
        zb = zt - L.SHEET_H
        wave = L.SHEET_WAVE * math.sin(2 * math.pi * 1.5 * i / n + 0.6)
        x = L.SHEET_X
        rows.append([(x - 0.009, y, zt), (x + 0.009, y, zt), (x + wave + 0.022, y, zb),
                     (x + wave - 0.022, y, zb)])
    B = K.new()
    for a, b in zip(rows, rows[1:]):
        for k in range(4):
            j = (k + 1) % 4
            B.face([a[k], a[j], b[j], b[k]], face if k % 2 else hem, smooth=k % 2 == 1)
    B.face(rows[0], hem)
    B.face(rows[-1], hem)
    return B


def parts(level):
    out = [hoop(level, -L.HOOP_Y), hoop(level, L.HOOP_Y),
           crossbar(level, -L.HOOP_Y, L.BAR_Z), crossbar(level, L.HOOP_Y, L.BAR_Z)]
    out += shelf(level)
    out += [rug(level, name) for name in L.RUGS]
    out.append(laundry(level))
    for x in L.LINES:
        if level == 0 or (level == 1 and x == L.SHEET_X):
            out.append(cord(x, level))
    return out


def footprint():
    """The hull of the hoops' four feet."""
    x, y = L.HX, L.HOOP_Y + L.TUBE
    return [(-x, -y), (x, -y), (x, y), (-x, y)]


P = YT.Prop(HERE, L, parts, footprint)
K = P.kit

if __name__ == "__main__":
    P.main()
