# SPDX-License-Identifier: GPL-3.0-or-later

"""Deterministic rebuild of hautausmaan_siunauskappeli, all four LOD tiers.

    blender --background source.blend --python build.py

builds, exports, renders preview.png and variants.png, and writes the facts
sidecar; `-- facts` and `-- variants` after it do one thing alone. Bake the
textures first (python3 facade_atlas.py export): the UVs index into the
atlas, and the renders read it.

A churchyard's funeral chapel of the 1950s: a white rendered hall under a
steep seamed sheet roof, tall windows down both long sides, a dark metal cross
on the street gable over a pair of board doors, and behind it a lower wing for
the staff with the hearse's garage in its rear gable. Build frame:
x from the chapel's middle, y back from the front wall, z up (facade_atlas.py).

Construction. The hall and the wing are closed shells, the wing's inner end
standing BITE inside the hall; one exact union with the landing, the canopy
and the downpipes removes what they hide (mill_build.Fused). The cross is a
closed solid of its own, clear of the wall. The hall's long sides and its roof
are laid in two halves mirrored about the middle, as the atlas draws them, the
second a whole sheet further along U: the same texels, but a border in the UVs,
without which the cleanup after the union would merge the two.
"""

import importlib
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import facade_atlas as L  # noqa: E402  (layout constants shared with the atlas)
importlib.reload(L)       # an interactive session must not keep a stale layout

sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "scripts"))
import asset_build  # noqa: E402
import door_floor as DF  # noqa: E402
import downpipes as DP  # noqa: E402
import mill_build as MB  # noqa: E402
import model_facts  # noqa: E402
import shell_build as SB  # noqa: E402
from shell_build import Frame  # noqa: E402

asset_build.check_toolchain()
BUILD = asset_build.Asset(L.ASSET, HERE, L.VARIANTS, L.DEFAULT_VARIANT, tint=L.MK.LIT_FACTOR)
K = MB.Kit(L.ATLAS, L.R, L.PATCHES)
P = K.P

FRAMES = {n: Frame(*w[:2]) for n, w in L.WALLS.items()}
SHEET = L.ATLAS / L.PPM                         # the atlas's width in metres: U repeats at it
BITE = 0.10                                     # how far a part runs into the wall it joins
RECESSED = 2                                    # openings are cut back through this tier, then lie flat
PIPE_IN = 0.36                                  # a downpipe's axis from its wall's end


class Roof:
    """One of the two gabled boxes: half its width, its walls' top, its pitch,
    and its walls' and its roof's ends along y."""

    def __init__(self, half, z1, tan, cos, wall, slab):
        self.half, self.z1, self.tan, self.cos, self.wall, self.slab = half, z1, tan, cos, wall, slab
        self.edge = half + L.EAVE

    def under(self, x):
        return self.z1 + (self.half - abs(x)) * self.tan


HALL = Roof(L.HX, L.Z1, L.TAN, L.COS, (0.0, L.HALL_D), (-L.VERGE, L.HALL_D + L.VERGE))
WING = Roof(L.WX, L.ZW, L.TANW, L.COSW, (L.HALL_D - BITE, L.YR), (L.HALL_D - BITE, L.YR + L.VERGE))
HANGS = (("right", HALL, PIPE_IN), ("right", HALL, L.HALL_D - PIPE_IN), ("left", HALL, PIPE_IN),
         ("left", HALL, L.HALL_D - PIPE_IN), ("w_right", WING, L.WING_D - PIPE_IN), ("w_left", WING, PIPE_IN))
PIPES = [(n, DP.eave_pipe(*L.WALLS[n][:2], s, r.z1, r.tan, L.EAVE)) for n, r, s in HANGS]
# the last two tiers' straight pipes stop just under the soffit, solids of their own that cut nothing
FAR_PIPES = [DP.Pipe(*L.WALLS[n][:2], s, lambda out, r=r: r.z1 - out * r.tan - 0.2 * r.tan - 0.01 - DP.BURY) for n, r, s in HANGS]


def opening(o):
    _n, s, z, w, h = o
    return (s - w / 2, s + w / 2, z, z + h)


# ==================================================================== the shells
def cut(S, B, fr, a, b, top, uv, items, level):
    """The wall from s *a* to *b* under the outline *top*, its *items* cut
    back; those at grade stand on their floor slabs."""
    foot, holes = [(a, 0.0)], []
    for o in items if level <= RECESSED else ():
        rect, deep = opening(o), L.DEPTH[o[0]]
        if o[0] in L.FLOORS:
            foot += DF.notch(rect)
            DF.recess(B, fr, rect, 0.0, -deep, uv, P("reveal"), L.FLOORS[o[0]])
        else:
            sill = {"main": "stone", "vent": "reveal"}.get(o[0], "sill")
            holes.append(SB.rect_poly(rect))
            SB.recess(B, fr, holes[-1], 0.0, -deep, uv, [P(sill)] + [P("reveal")] * 3)
    S.add(fr.P, foot + [(b, 0.0)] + top, uv, holes)


def picture(name, along):
    x, y, _w, _h, p = L.R[name]
    return lambda co: (x + along(co) * p, y + co[2] * p)


def gable(S, B, fr, r, name, items, level):
    top = [(fr.L, r.z1), (fr.L / 2, r.under(0.0)), (0.0, r.z1)]
    cut(S, B, fr, 0.0, fr.L, top, picture(name, fr.s_of), items, level)


def hall(level):
    S, B, r, D, m = MB.Shell(), K.builder(), HALL, L.HALL_D, L.HALF
    gable(S, B, FRAMES["front"], r, "front", L.WALLS["front"][2], level)
    gable(S, B, Frame((L.HX, D), (-L.HX, D)), r, "front", (), level)      # plain: the wing hides the picture's door
    near, far = picture("side", lambda co: co[1]), picture("side", lambda co: D - co[1] + SHEET)
    for name in ("right", "left"):
        for a, b, side in ((0.0, m, near), (m, D, far))[::1 if name == "right" else -1]:
            a, b = (a, b) if name == "right" else (D - b, D - a)
            cut(S, B, FRAMES[name], a, b, [(b, r.z1), (a, r.z1)], side,
                [o for o in L.WALLS[name][2] if a < o[1] < b], level)
    S.rect(lambda x, y: (x, y, 0.0), -L.HX, L.HX, 0.0, D, P("dark"))
    roof(S, r, m, lambda y: y + L.VERGE, lambda y: D + L.VERGE - y + SHEET)
    return S.build(B)


def wing(level):
    S, B, r = MB.Shell(), K.builder(), WING
    gable(S, B, FRAMES["w_rear"], r, "w_rear", L.WALLS["w_rear"][2], level)
    uv = picture("wside", lambda co: co[1] - L.HALL_D)
    y0, y1 = r.wall
    for sx in (1.0, -1.0):
        fr = Frame((L.WX, y0), (L.WX, y1)) if sx > 0 else Frame((-L.WX, y1), (-L.WX, y0))
        o = L.WALLS["w_right" if sx > 0 else "w_left"][2][0]
        s = o[1] + BITE if sx > 0 else o[1]
        cut(S, B, fr, 0.0, fr.L, [(fr.L, r.z1), (0.0, r.z1)], uv, [(o[0], s) + o[2:]], level)
    S.rect(lambda x, y: (x, y, 0.0), -L.WX, L.WX, y0, y1, P("dark"))
    e, zu, t = r.edge, r.under(r.edge), L.ROOF_T    # the inner end, inside the hall
    S.add(lambda x, z: (x, y0, z), [(-L.WX, 0.0), (L.WX, 0.0), (L.WX, r.z1), (e, zu), (e, zu + t),
                                    (0.0, r.under(0.0) + t), (-e, zu + t), (-e, zu), (-L.WX, r.z1)], P("dark"))
    end = L.YR + L.VERGE
    roof(S, r, end - L.BAY, lambda y: 2 * L.BAY - (end - y) + SHEET, lambda y: end - y, inner=False)
    return S.build(B)


def roof(S, r, m, before, after, inner=True):
    """Two slopes with their edges and undersides, cut at *m* where the sheet's
    picture is mirrored: its U in metres is before(y) and after(y). V hangs from
    the ridge. *inner* False leaves the nearer end to the caller."""
    top, e, (y0, y1), (w0, w1) = L.ROOF_T, r.edge, r.slab, r.wall
    sx, sy, _w, sh, p = L.R["slope"]
    ex, ey, _w, _h, _p = L.R["eave"]
    ux, uy, _w, _h, _p = L.R["under"]
    vx, vy, _w, _h, _p = L.R["verge"]
    ze = r.under(e)
    for s in (1.0, -1.0):
        for a, b, u in ((y0, m, before), (m, y1, after)):
            S.rect(lambda x, y, s=s: (s * x, y, r.under(x) + top), 0.0, e, a, b,
                   lambda co, u=u: (sx + u(co[1]) * p, sy + sh - abs(co[0]) / r.cos * p))
            S.rect(lambda y, z, s=s: (s * e, y, z), a, b, ze, ze + top,
                   lambda co, u=u: (ex + u(co[1]) * p, ey + (co[2] - ze) * p))
            S.rect(lambda x, y, s=s: (s * x, y, r.under(x)), r.half, e, a, b,
                   lambda co, u=u: (ux + u(co[1]) * p, uy + (e - abs(co[0])) / r.cos * p))
        for y, w in ((y0, w0), (y1, w1))[0 if inner else 1:]:
            S.add(lambda x, t, s=s, y=y: (s * x, y, r.under(x) + t * top),
                  [(0.0, 0.0), (e, 0.0), (e, 1.0), (0.0, 1.0)],
                  lambda co: (vx + (e - abs(co[0])) / r.cos * p, vy + (co[2] - r.under(co[0])) * p))
            S.rect(lambda x, y, s=s: (s * x, y, r.under(x)), 0.0, r.half, min(y, w), max(y, w), P("soffit"))


# ================================================================= on the front
def landing():
    """One low granite step the width of the doors and more, its slabs drawn
    for a half and mirrored on the axis."""
    S, h, d, w = MB.Shell(), L.LAND_H, L.LAND_D, L.LAND_W / 2
    x, y, _w, _h, p = L.R["pave"]
    for a, b, k in ((-w, 0.0, SHEET), (0.0, w, 0.0)):
        S.rect(lambda q, t: (q, t, h), a, b, -d, BITE,
               lambda co, k=k: (x + (abs(co[0]) + k) * p, y + (co[1] + d) * p))
        S.rect(lambda q, t: (q, -d, t), a, b, 0.0, h, P("stone"))
    S.rect(lambda q, t: (q, BITE, t), -w, w, 0.0, h, P("dark"))
    S.rect(lambda q, t: (q, t, 0.0), -w, w, -d, BITE, P("dark"))
    for a in (-w, w):
        S.rect(lambda q, t, a=a: (a, q, t), -d, BITE, 0.0, h, P("stone"))
    return S.build(K.builder())


def canopy():
    """A thin rendered slab over the doors under a sheet top."""
    w, d, z, t = L.CANOPY
    return K.box(-w, w, -d, BITE, z, z + t, P("slab"), P("slab_t"), P("slab_u"))


def cross():
    """A plain Latin cross of flat dark bar, held off the wall."""
    z0, z1, za, a, w = L.CROSS
    h = w / 2
    ring = [(-h, z0), (h, z0), (h, za - h), (a, za - h), (a, za + h), (h, za + h), (h, z1), (-h, z1),
            (-h, za + h), (-a, za + h), (-a, za - h), (-h, za - h)]
    return K.extrude(ring, lambda x, z, y: (x, y, z), -0.11, -0.05, P("cross"), P("cross"))


# ================================================================== assembly
def build_lod(level):
    far = level > 1
    pipes = [B for B, _n in DP.solids(FAR_PIPES if far else [q for _n, q in PIPES], *DP.MODES[level], L.PIPE_STRIP,
                                      L.ATLAS)]
    body = MB.Fused([hall(level), wing(level), landing(), canopy()] + ([] if far else pipes))
    return MB.assemble("%s_LOD%d" % (L.ASSET, level), [body, cross()] + (pipes if far else []))


# ==================================================================== checks
def check_layout():
    """What has to agree before any geometry is worth looking at."""
    bad, spans, c = [], {}, L.BAND
    for name, (_p, _q, items) in L.WALLS.items():
        r = HALL if name in ("front", "right", "left") else WING
        rects = [(o[0], opening(o)) for o in items]
        spans[name] = [(n, q[0] - c, q[1] + c) for n, q in rects]
        for i, (n, q) in enumerate(rects):
            mid = FRAMES[name].L / 2
            head = r.z1 if name not in ("front", "w_rear") else r.under(max(abs(q[0] - mid), abs(q[1] - mid)))
            if q[0] < c + 0.3 or q[1] > FRAMES[name].L - c - 0.3 or q[3] + c > head - 0.1:
                bad.append("%s: %s crowds a corner or the roof" % (name, n))
            bad += ["%s: %s and %s overlap" % (name, n, m) for m, k in rects[i + 1:] if SB.overlap(q, k, 2 * c + 0.1)]
            if n in L.FLOORS:
                bad += DF.problems(L.FLOORS[n], "the %s door" % n, q, L.DEPTH[n])
    for name, q in PIPES:
        bad += DP.problems(q, "the %s downpipe at %.2f" % (name, q.s), spans[name])
    door = opening(L.WALLS["front"][2][0])
    if door[3] + c > L.CANOPY[2]:
        bad.append("the canopy cuts the main doors' band")
    if abs(door[2] - L.LAND_H - L.SILL_H) > 1e-6 or L.LAND_W < door[1] - door[0] + 0.6:
        bad.append("the landing does not carry the main doors")
    z0, z1, _za, a, _w = L.CROSS
    if z0 < L.CANOPY[2] + L.CANOPY[3] + 0.8 or HALL.under(a) - 0.8 < z1:
        bad.append("the cross crowds the canopy or the roof")
    if WING.under(0.0) + L.ROOF_T > HALL.under(0.0) - 1.0 or WING.edge > HALL.half:
        bad.append("the wing is not plainly lower and narrower than the hall")
    return bad


def build_all():
    """Build every tier; the tier bookkeeping is asset_build's."""
    return BUILD.build_all(check_layout, build_lod)


# ===================================================================== facts
def facts():
    """The facts sidecar's per-asset half, in the build frame: one floor, the
    hall open to its roof and the wing, inside walls 0.35 m thick."""
    t, hx, wx, d = 0.35, L.HX, L.WX, L.HALL_D
    area = 2 * (hx - t) * (d - 2 * t) + 2 * (wx - t) * (L.WING_D - t)
    main, garage, service = (L.WALLS[w][2][i] for w, i in (("front", 0), ("w_rear", 0), ("w_rear", 1)))
    rear = L.WALLS["w_rear"][:2]
    return {
        "hero": False, "dwellings": 0,
        "footprint": [(-hx, 0.0), (hx, 0.0), (hx, d), (wx, d), (wx, L.YR), (-wx, L.YR), (-wx, d), (-hx, d)],
        "storeys": [(L.LAND_H, area)],
        "doors": [
            model_facts.wall_door("main", "entrance", *L.WALLS["front"][:2], main[1], main[2], L.LEAF_W, L.LEAF_H,
                                  True),
            model_facts.wall_door("garage", "vehicle", *rear, garage[1], garage[2], L.GAR_W, L.GAR_H),
            model_facts.wall_door("service", "service", *rear, service[1], service[2], L.SIDE_W, L.SIDE_H)],
        "passages": [],
    }


if __name__ == "__main__":
    BUILD.main(build_all, facts)
