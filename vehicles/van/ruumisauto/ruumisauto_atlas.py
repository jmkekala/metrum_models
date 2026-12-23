# SPDX-License-Identifier: GPL-3.0-or-later

"""ruumisauto: the atlas's artwork, as data for scripts/car_atlas.py.

    python3 ruumisauto_atlas.py export

writes export/ruumisauto_albedo_plain.png, _orm.png, _normal.png and
_emission.png, and glass_texels.png beside this file. The layout is
ruumisauto_shape.py's and the painting car_atlas's: every body face of every
tier is rasterised into its projected island in its kind's material. This
file lists what is the hearse's own, drawn over that in each island's
metres: the door's shut lines and handle, the panes' rubber, the bonnet and
the cowl, the grille's frame and slats, the hatch's cut lines, and which picture each lens takes.

The curtains are its own last step, curtains(): the kit paints every pane
plain dark; behind the load panes and the hatch's glass hang pale grey
curtains, drawn back to the panes' ends under a pelmet. They are painted
into the exported albedo's glass texels alone, as cloth seen through dark
glass: neutral, sRGB 51 to 69, inside the glass band, with the folds'
rhythm. The ORM, the emission and glass_texels.png stay the kit's.
"""

import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import ruumisauto_shape as S  # noqa: E402
import car_atlas  # noqa: E402

SCRIPTS = S.SCRIPTS
CAR = S.CAR
ASSET = S.ASSET
VARIANTS = [("plain", True)]
DEFAULT_VARIANT = "plain"

# the wheel face: a silver wheel of ten slim spokes on a large rim; the
# islands' rows sampled to the body's width; the glass's printed bands in
# this atlas's texels
OPTS = dict(row_x=(0.0, 0.95, 40),
            gb_s=(1.45, 5.35, 80),
            side_rim=(0.275, 0.055),
            frit_px={32: (3.2, 6.5), 35: (3.6, 8.0)},
            wheel=dict(roll=0.322, rib=0.296, bead=(0.246, 0.254), lip=0.232, wall=0.220,
                       window=(0.080, 0.212), spoke=(0.015, 0.028, 0.13), spokes=10,
                       hub=0.068, cap=0.036, nut=(0.050, 0.006, 0.066)))

M = car_atlas.M
SEAM = car_atlas.SEAM
BODY = car_atlas.BODY
DOOR_FOOT = S.Z_MID["S1"] + 0.012   # the door's lower edge, over the sill cover
# the door's shut lines, s: its front edge behind the arch and its rear edge
# in the broad pillar (build.py's facts() states the doors from these)
DOOR_S = (1.50, 2.70)
FRAME_Z = 1.438                     # the door frame's top, over the pane's rubber
# the front bumper cover's joint on the wing: s from under the headlamp's
# tip to the arch's edge, and its height
_JZ = CAR.cap_ze("front", "S5") - 0.020
BUMPER_JOINT = (CAR.cap_d("front", "S5") - 0.01,
                S.S_AXLE[0] - math.sqrt(S.ARCH_R ** 2 - (_JZ - S.WHEEL_R - S.ARCH_DZ) ** 2), _JZ)
_BELT = ("belt", -0.004)            # a shut line's head, just under the belt
_COWL = (1.400, 0.055, 0.74)        # the cowl: s on the centre line, its bow, over this half-width
HATCH_X = S.CAP["rear"]["inner"]["RE"]["SH"]          # the hatch's shut lines, either side
HATCH_FOOT = S.CAP["rear"]["rows"]["S4"][0] + 0.008
_ST = dict(CAR.key_stations())


def _pts(*names):
    """Station points in the side's metres, (s, z)."""
    return [_ST[n][r][1:] for n, r in names]


# the panes' outlines without their feet (the bright trim line runs there)
_DOOR_PANE = _pts(("CW", "GT"), ("A1", "GT"), ("HD", "GT"), ("H1", "GT"), ("B1", "GT"),
                  ("B1", "GB"))
_LOAD_PANE = _pts(("B2", "GB"), ("B2", "GT"), ("B3", "GT"), ("C1", "GT"), ("X1", "GT"),
                  ("D0", "GT"), ("D1", "GT"), ("D1", "GB"))


def rubber(P):
    """The panes' black rubber, round their outlines on the paint."""
    s, z = P.u, P.v
    m = np.zeros(s.shape, bool)
    for line in (_DOOR_PANE, _LOAD_PANE):
        for a, b in zip(line[:-1], line[1:]):
            m |= car_atlas.seg_dist(s, z, a, b) < 0.015
    P.put(m, mid=M["seal"], height=0.003, on=BODY)


def _texel(a):
    """The island's texel index along one axis of a panel's samples."""
    return np.floor((a - a.min()) * S.PPM + 1e-6)


def grille(P):
    """The grille: a black opening inside a slim bright frame, crossed by
    level dark slats from side to side of it, each one texel tall on the
    island's texel rows between gaps of two, so no slat breaks into steps;
    the rows next to the frame's head and foot stay dark. No upright bars
    and no centre mark."""
    g = P.mid() == M["grille"]
    gin = car_atlas.eroded(g, 1.7)
    P.put(g, mid=M["chrome"], height=0.003)
    P.put(gin, mid=M["grille"], height=-0.008)
    k = _texel(P.v)
    rows = k[car_atlas.eroded(g, 3.2)]
    slats = gin & (np.mod(k, 3) == GRILLE_ROW) & (k >= rows.min()) & (k <= rows.max())
    P.put(slats, mid=M["rim_dark"], height=0.002)


def intake(P):
    """The lower intake: a black slot in a dark frame behind a square mesh
    of one texel in three, on the island's texels both ways."""
    g = P.mid() == M["intake"]
    iin = car_atlas.eroded(g, 2.0)
    P.put(g, mid=M["rim_dark"], height=0.004)
    P.put(iin, mid=M["intake"], height=-0.006)
    mesh = (np.mod(_texel(P.u), 3) == 1) | (np.mod(_texel(P.v), 3) == INTAKE_ROW)
    P.put(iin & mesh, mid=M["rim_dark"], height=-0.002)


GRILLE_ROW, INTAKE_ROW = 0, 0       # the slats' and the mesh's texel rows, of three

ART = {
    "side": [
        # the door's cut lines: its front edge behind the arch, its foot over
        # the sill, its rear edge up the broad pillar and its frame over the pane
        ("line_u", DOOR_S[0], DOOR_FOOT, _BELT),
        ("line_u", DOOR_S[1], DOOR_FOOT, FRAME_Z),
        ("line_v", DOOR_FOOT, DOOR_S[0], DOOR_S[1]),
        ("line_v", FRAME_Z, S.A_GT_TOP + 0.05, DOOR_S[1], dict(w=0.010, depth=0.003)),
        # bumper breaks: the front cover's joint, level from under the lamp's
        # swept tip back to the arch; the rear cover's from the arch to the tail
        ("line_v", BUMPER_JOINT[2], BUMPER_JOINT[0], BUMPER_JOINT[1]),
        ("line_v", 0.625, 5.19, 5.80),
        # the handle: a grip across a scallop dished into the door
        ("handle", 2.415, 2.600),
        # the flank's lower break, pressed a little deeper than the mesh has
        # it, from the door's front edge to the rear arch
        ("press", "S3", 1.52, 4.28, dict(above=DOOR_FOOT + 0.01)),
        rubber,
        # the filler flap on the left rear quarter
        ("ring", 5.275, 5.435, 0.745, 0.855, 0.02, 0.012, dict(only="side_l")),
    ],
    "top": [
        # the bonnet's shut lines: its front edge behind the leading edge,
        # each side line back along the wing's top to the screen's corner
        ("bonnet", 0.760, 0.752, ((1.00, 0.782), (1.25, 0.786)), _COWL),
        ("cowl", _COWL, dict(x=0.73, x_groove=0.75)),
        # wipers parked along the cowl: arm and blade
        ("seg", (1.382, 0.05), (1.426, 0.66), 0.007,
         dict(mid="seal", height=0.008, on=None, clip=(None, None, None, 0.69))),
        # the hatch's hinge line across the roof's end
        ("line_u", 5.322, None, 0.63),
    ],
    "front": [
        ("band", None, 0.279, dict(mid="lip", on=None)),      # the lip, and under it
        grille,
        intake,
        ("plate",),
        # the lip's upper edge: a lighter chamfer, the break between bumper and splitter
        ("band", 0.261, 0.279, dict(mid="rim_dark", height=0.004, on=("lip",))),
    ],
    "rear": [
        ("band", None, 0.334, dict(mid="lip", on=None)),
        # the hatch's cut lines: its foot over the bumper's ledge and its
        # sides up to the glass's lower corners
        ("line_u", HATCH_X, HATCH_FOOT, ("row", "SH", -0.004)),
        ("line_v", HATCH_FOOT, None, HATCH_X),
        # the grip: a dark recess over the plate
        ("rrect", -1.0, 0.25, 0.893, 0.915, 0.008, dict(mid="lip", height=-0.006, ao=0.6)),
        ("plate",),
        # the bumper's lower break
        ("line_v", 0.348, None, 0.82),
    ],
}

# The lamp pictures: a projector and a fluted reflector behind one clear
# lens, the amber cell in the swept tip, a plain daytime blade; at the rear
# finely ribbed red blades, and the bumper's two plain strips.
LENS_STYLE = {(7, "front"): "projector", (8, "front"): "reflector", (9, "front"): "strip",
              (4, "front"): "indicator", (3, "rear"): "ribs", (4, "rear"): "indicator",
              (6, "rear"): "clear", (2, "rear"): "dots", (4, "mirror"): "plain"}
UNITS = {"front": (4, 7, 8), "rear": (3,)}        # ids of one lamp unit (5 maps as 4)

# ================================================================ curtains
BAND = (45.0, 70.0)                 # the glass band, sRGB per channel
CLOTH = (55.0, 69.0)                # the cloth behind the glass: its folds' shadow and their crown
PELMET = 0.070                      # the pelmet's drop under the pane's head
FOLD = 0.085                        # the folds' pitch along the cloth
# the load panes' drapes, in the side's metres: each pane's front and rear
# end, a drape's width at the head and at the belt
LOAD_S = (S.PANES["B2"], S.D_FOOT)
DRAPE = (0.62, 0.30)
# the hatch's: across x, each side's drape from the glass's edge in
HATCH_DRAPE = (0.30, 0.16)


def _folds(t, seed):
    """The folds' level along the cloth at t metres: 0 in a fold's shadow, 1
    on its crown; the pitch wanders a little so no rhythm is ruled."""
    w = t / FOLD + 0.22 * np.sin(t * 9.0 + seed) + 0.10 * np.sin(t * 23.0 + 2.0 * seed)
    return 0.5 + 0.5 * np.cos(2.0 * np.pi * w)


def _drape(d, h, width, seed):
    """Cloth coverage and fold level of a drape hanging from the head (h = 1)
    to the foot (h = 0), d metres from the pane's end: gathered to the end
    toward the foot, its inner edge a soft curve."""
    wd = width[1] + (width[0] - width[1]) * h ** 1.6
    cover = np.clip((wd - d) / 0.02, 0.0, 1.0) * (d >= 0)
    # the folds fan a little with the gathering: closer together at the foot
    lvl = _folds(d * (width[0] / np.maximum(wd, 1e-6)) ** 0.6, seed)
    # the inner edge turns away: a darker last fold
    lvl = lvl * np.clip((wd - d) / 0.05, 0.35, 1.0)
    return cover, lvl


def curtains(out_dir, here):
    """Paint the curtains into the exported albedo's glass texels: the load
    panes (their island and the far tiers' band) and the hatch's glass. Only
    texels glass_texels.png records as glass change, each to a neutral grey
    inside CLOTH, the pane's own falloff toward its foot kept; the printed
    band round the hatch's glass stays as it is."""
    from PIL import Image
    import vehicle_ids as vi
    path = os.path.join(out_dir, "%s_albedo_plain.png" % ASSET)
    rgb = np.asarray(Image.open(path).convert("RGB"), np.float32).copy()
    glass = vi.load_glass_texels(os.path.join(here, vi.GLASS_TEXELS))
    n = rgb.shape[0]
    rows, cols = np.mgrid[0:n, 0:n]
    ax, ay = cols + 0.5, n - rows - 0.5            # the atlas's pixels, V up
    cover = np.zeros((n, n), np.float32)
    level = np.zeros((n, n), np.float32)

    def lay(m, c, lv):
        c = np.where(m, c, 0.0)
        level[...] = np.where(c > cover, lv, level)
        cover[...] = np.maximum(cover, c)

    s0, z0 = S.PROJ["glass_side"]
    head = np.interp
    for rect in (S.R_GLASS_SIDE, S.R_GLASS_BAND):
        x, y, w, h = rect
        m = glass & (ax >= x) & (ax < x + w) & (ay >= y) & (ay < y + h)
        s = (ax - x - 2.0) / S.PPM + s0
        z = (ay - y - 2.0) / S.PPM + z0
        zt = head(s, [a for a, _ in S.GLASS_TOP], [b for _, b in S.GLASS_TOP])
        zb = np.vectorize(CAR.belt)(s[0])[None, :] + S.GB_LIFT
        hh = np.clip((z - zb) / np.maximum(zt - zb, 1e-6), 0.0, 1.0)
        pane = m & (s > LOAD_S[0] - 0.02)
        # the rear edge leans forward: the drape hangs from the head's end
        rear = S.D_FOOT + (S.D_HEAD - S.D_FOOT) * hh
        for d, seed in ((s - LOAD_S[0], 1.3), (rear - s, 4.1)):
            c, lv = _drape(d, hh, DRAPE, seed)
            lay(pane, c, lv)
        lay(pane, (zt - z < PELMET).astype(np.float32), 0.45 + 0.55 * _folds(s * 0.6, 2.2))
    x, y, w, h = S.R_GLASS_TG
    m = glass & (ax >= x) & (ax < x + w) & (ay >= y) & (ay < y + h)
    xx = np.abs(ax - x - w / 2.0) / S.PPM
    v = (ay - y - 2.0) / S.PPM
    tall = math.hypot(S.GLASS_HEAD[0] - S.GLASS_FOOT[0], S.GLASS_HEAD[1] - S.GLASS_FOOT[1])
    hh = np.clip(v / tall, 0.0, 1.0)
    edge = S.CAP["rear"]["inner"]["RE"]["SH"] + (S._RG["RE"][0] - S.CAP["rear"]["inner"]["RE"]["SH"]) * hh
    c, lv = _drape(edge - xx, hh, HATCH_DRAPE, 0.7)
    lay(m, c, lv)
    lay(m, (tall - v < PELMET).astype(np.float32), 0.45 + 0.55 * _folds(xx * 0.6, 3.0))

    # cloth through dark glass: neutral, between the folds' shadow and their
    # crown, a little darker toward the pane's foot as the glass is
    mean = rgb.mean(axis=2)
    cloth = (CLOTH[0] + (CLOTH[1] - CLOTH[0]) * level) * (0.93 + 0.07 * np.clip(mean / 60.0, 0.6, 1.0))
    cloth = np.clip(cloth, BAND[0], BAND[1])
    a = (cover * (mean > 44.0))[..., None]          # not over the printed band
    rgb = rgb * (1.0 - a) + cloth[..., None] * a
    Image.fromarray(np.clip(np.rint(rgb), 0, 255).astype(np.uint8), "RGB").save(path)
    got = rgb[(cover > 0.5) & (mean > 44.0)]
    print("curtains: %d glass texels, sRGB %.0f to %.0f" % (len(got), got.min(), got.max()))
    return path


if __name__ == "__main__":
    car_atlas.main(CAR, sys.modules[__name__], HERE, doc=__doc__)
    if sys.argv[1:] == ["export"]:
        curtains(os.path.join(HERE, "export"), HERE)
