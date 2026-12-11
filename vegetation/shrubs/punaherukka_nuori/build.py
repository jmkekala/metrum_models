# SPDX-License-Identifier: GPL-3.0-or-later

"""punaherukka_nuori: a young, pruned red currant bush (Ribes rubrum), late
summer, lightly fruiting.

Eleven stems from a narrow clump, kept to 1-3-year wood: four one-year
whips and four two-year stems standing nearly upright, and three three-year
stems leaning out and arching gently, their tips barely below their
crowns. The crown is an open vase, widest near the top, over a bare foot
to about 0.45 m. Side shoots are leaf card pairs on the family's shoot
cells, sparser than on the mature bush; a few strigs hang from the
three-year wood, most of them high on the outer side. LOD1 keeps the
older stems with cards on the young bush's cluster cell; LOD2 is crossed
pairs on the young bush's far cell over a short foot.

    python3 scripts/punaherukka.py export punaherukka_nuori   # the textures first
    blender --background --python build.py                    # tiers, preview, facts
    blender --background --python build.py -- facts           # the sidecar alone
"""

import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "scripts"))

import numpy as np  # noqa: E402
from mathutils import Vector  # noqa: E402

import asset_build  # noqa: E402
import punaherukka as F  # noqa: E402
import vegetation as V  # noqa: E402

asset_build.check_toolchain()

ASSET = "punaherukka_nuori"
LAYOUT = V.Layout(**F.LAYOUT)
KEEPS = ("every stem and card pair; strigs as crossed pairs",
         "the three-year and two-year stems; cards on the young bush's cluster cell; strigs as crossed pairs",
         "crossed pairs on the young bush's far-view cell over a short foot")
A = V.PlantAsset(ASSET, HERE, V.SHRUB, list(F.VARIANTS), F.DEFAULT_VARIANT, LAYOUT, KEEPS,
                 cutoff=F.CUTOFF)

SEED = 2311
Z = Vector((0.0, 0.0, 1.0))
CLUSTER_R = 0.09              # stems rise from within this radius of the pivot
FOOT = 0.45                   # no shoots start below this height
SWAY_TIP = 0.25               # sway weight at a stem's tip


def sway_of(f):
    """Sway weight at arc fraction *f* (0 at the base, 1 at the tip)."""
    return SWAY_TIP * f ** 1.4


# =============================================================== stems
class Stem:
    """One stem: a cubic path from the ground, its age in years, radii,
    phase and the dense points cards and strigs hang from."""

    AGES = {  # years: (band, base radius, tip radius, LOD0 sides, segments)
        3: ("bark_old", 0.0080, 0.0026, 4, 5),
        2: ("bark_mid", 0.0060, 0.0022, 3, 4),
        1: ("bark_young", 0.0046, 0.0018, 3, 4),
    }

    def __init__(self, age, base, ctrl, phase, tint):
        self.age, self.phase, self.tint = age, phase, tint
        p0 = Vector(base)
        p1, p2, p3 = (Vector(c) for c in ctrl)
        t = np.linspace(0.0, 1.0, 81)
        self.dense = [p0 * (1 - u) ** 3 + p1 * 3 * (1 - u) ** 2 * u + p2 * 3 * (1 - u) * u * u
                      + p3 * u ** 3 for u in t]
        arcs = [0.0]
        for a, b in zip(self.dense, self.dense[1:]):
            arcs.append(arcs[-1] + (b - a).length)
        self.arcs = np.array(arcs)
        self.length = arcs[-1]

    def at(self, f):
        """(point, unit tangent) at arc fraction *f*."""
        s = f * self.length
        i = int(np.clip(np.searchsorted(self.arcs, s) - 1, 0, len(self.dense) - 2))
        t = (s - self.arcs[i]) / max(self.arcs[i + 1] - self.arcs[i], 1e-9)
        p = self.dense[i].lerp(self.dense[i + 1], t)
        return p, (self.dense[i + 1] - self.dense[i]).normalized()

    def frac_at_height(self, z):
        """The first arc fraction at which the stem reaches height *z*."""
        for k, p in enumerate(self.dense):
            if p.z >= z:
                return self.arcs[k] / self.length
        return 1.0

    def tube(self, P, sides, segments):
        band, r0, r1, _s, _n = self.AGES[self.age]
        pts = V.resample(self.dense, segments)
        n = len(pts) - 1
        radii = [r0 + (r1 - r0) * (k / n) ** 0.9 for k in range(n + 1)]
        P.tube(pts, radii, sides, band, self.phase, [sway_of(k / n) for k in range(n + 1)],
               tint=self.tint)


def make_stems():
    """Three three-year stems leaning out and arching gently, four two-year
    and four one-year stems nearly upright, fanned so the crown opens as a
    vase."""
    rng = np.random.RandomState(SEED)
    stems = []
    specs = [(3, 3), (2, 4), (1, 4)]
    offsets = {3: 0.15, 2: 0.6, 1: 0.1}
    for age, count in specs:
        for k in range(count):
            az = 2 * math.pi * (k + offsets[age]) / count + rng.uniform(-0.3, 0.3)
            d = Vector((math.cos(az), math.sin(az), 0.0))
            base = d * {3: rng.uniform(0.05, 0.08), 2: rng.uniform(0.03, 0.06),
                        1: rng.uniform(0.0, 0.04)}[age]
            if age == 3:
                # a long lean out, then a gentle arch: the tip only a little
                # below the crown of the curve
                reach, crown, tip = rng.uniform(0.40, 0.46), rng.uniform(0.84, 0.90), rng.uniform(0.74, 0.80)
                ctrl = (base + d * 0.10 + Z * 0.40, d * (reach * 0.72) + Z * (crown + 0.04),
                        d * reach + Z * tip)
            elif age == 2:
                reach, top = rng.uniform(0.24, 0.32), rng.uniform(0.86, 0.94)
                ctrl = (base + d * 0.06 + Z * 0.36, d * (reach * 0.70) + Z * (top * 0.82),
                        d * reach + Z * top)
            else:
                reach, top = rng.uniform(0.10, 0.18), rng.uniform(0.90, 0.97)
                ctrl = (base + d * 0.02 + Z * 0.36, d * (reach * 0.60) + Z * (top * 0.78),
                        d * reach + Z * top)
            stems.append(Stem(age, base, ctrl, rng.uniform(), rng.uniform(0.93, 1.0)))
    return stems


STEMS = make_stems()


# =============================================================== foliage
def outward(p):
    h = Vector((p.x, p.y, 0.0))
    return h.normalized() if h.length > 1e-6 else Vector((1.0, 0.0, 0.0))


def shoots(rng):
    """LOD0's side shoots: (stem, arc fraction, base, up, facing, cell,
    scale), from the foot to each tip, sparse and mostly upright."""
    per = {3: 11, 2: 9, 1: 7}
    out = []
    for st in STEMS:
        f0 = st.frac_at_height(FOOT + 0.02)
        n = per[st.age]
        for k in range(n):
            f = f0 + (1.0 - f0) * (k + rng.uniform(0.25, 0.75)) / n
            p, t = st.at(min(f, 0.99))
            o = outward(p)
            phi = rng.uniform(-1.6, 1.6)
            lat = o * math.cos(phi) + Z.cross(o) * math.sin(phi)
            jit = Vector(rng.uniform(-0.2, 0.2, 3))
            if st.age == 1:
                up = (Z * 0.9 + lat * 0.35 + t * 0.35 + jit).normalized()
                cell = "shoot_d" if rng.uniform() < 0.85 else "shoot_a"
            elif st.age == 2:
                up = (Z * 0.75 + lat * 0.5 + o * 0.15 + jit).normalized()
                cell = "shoot_d" if rng.uniform() < 0.45 else "shoot_a"
            else:
                arch = max(0.0, f - 0.7) / 0.3
                up = (Z * (0.7 - 0.3 * arch) + lat * 0.55 + o * (0.2 + 0.3 * arch) + jit).normalized()
                r = rng.uniform()
                cell = "shoot_b" if r < 0.25 else "shoot_c" if r < 0.35 else "shoot_a"
            yaw = rng.uniform(0.0, 2.0 * math.pi)
            facing = Vector((math.cos(yaw), math.sin(yaw), rng.uniform(-0.15, 0.3)))
            scale = rng.uniform(0.68, 0.84) * (0.86 if st.age == 1 else 1.0) * (1.0 - 0.12 * f)
            out.append((st, f, p, up, facing, cell, scale))
    # a few cards lying near level over the whips' tips, seen from above
    for st in [s for s in STEMS if s.age == 1][:3]:
        p, _t = st.at(0.94)
        out.append((st, 0.94, p, None, None, "shoot_e", rng.uniform(0.62, 0.72)))
    return out


def strigs(rng, n):
    """*n* strig bunches, most on the three-year wood high on its outer
    side, a few on the two-year stems: (stem, arc fraction, hanging point,
    facing, cell, scale)."""
    old = [s for s in STEMS if s.age == 3]
    mid = [s for s in STEMS if s.age == 2]
    out = []
    while len(out) < n:
        st = old[rng.randint(len(old))] if rng.uniform() < 0.8 else mid[rng.randint(len(mid))]
        f = rng.uniform(0.5, 0.95) if st.age == 3 else rng.uniform(0.55, 0.85)
        p, _t = st.at(f)
        if p.z < 0.50:
            continue
        o = outward(p)
        facing = o + Vector((rng.uniform(-0.5, 0.5), rng.uniform(-0.5, 0.5), 0.0))
        cell = "strig_" + "abcdef"[rng.randint(6)]
        hang = p + o * rng.uniform(0.03, 0.06) + Vector((0, 0, -0.01))
        out.append((st, f, hang, facing, cell, rng.uniform(0.80, 0.95)))
    return out


def add_card(P, st, f, p, up, facing, cell, scale):
    w, h = F.card_size(cell)
    w, h = w * scale, h * scale
    sw = sway_of(f)
    if up is None:                       # a level card, centred on p
        o = outward(p)
        P.card(p - o * (h / 2) + Z * 0.02, o, Z, w, h, cell, st.phase, (sw, min(sw + 0.02, 0.28)),
               flutter=(0.4, 1.0))
        return
    P.card(p, up, facing, w, h, cell, st.phase, (sw, min(sw + 0.04, 0.28)), flutter=(0.1, 1.0))


def add_strig(P, st, f, p, facing, cell, scale):
    w, h = F.card_size(cell)
    sw = sway_of(f)
    P.crossed(p, (0.0, 0.0, -1.0), facing, w * scale, h * scale, cell, st.phase, (sw, sw + 0.01),
              flutter=(0.0, 0.0))


# =============================================================== tiers
# LOD2's crossed pairs, by cell: the young bush's far cell between two of
# the mature bush's, whose fruit and warmer leaves bring the side view's
# colour and fill to LOD0's (notes.md, LOD review)
FAR_CELLS = ("far", "far_young", "far")
FAR_WIDTH = 1.00              # x the crown's narrower plan axis
FAR_HEIGHT = 1.00             # x the plant's height


def build_lod(level):
    rng = np.random.RandomState(SEED + 100 * level)
    P = V.Plant(LAYOUT)
    if level == 0:
        for st in STEMS:
            _b, _r0, _r1, sides, segs = Stem.AGES[st.age]
            st.tube(P, sides, segs)
        for args in shoots(np.random.RandomState(SEED + 1)):
            add_card(P, *args)
        for args in strigs(np.random.RandomState(SEED + 2), 10):
            add_strig(P, *args)
    elif level == 1:
        for st in STEMS:
            if st.age == 3:
                st.tube(P, 3, 3)
            elif st.age == 2:
                st.tube(P, 3, 2)
        src = [s for s in shoots(np.random.RandomState(SEED + 1)) if s[5] != "shoot_e"]
        for st, f, p, up, facing, cell, _scale in src[::2]:
            ccell = "cluster_a" if st.age >= 2 else "cluster_c"
            inner = Vector((p.x * 0.74, p.y * 0.74, p.z * 0.94))     # a cluster spans its shoots
            add_card(P, st, f, inner, up, facing, ccell, rng.uniform(0.50, 0.58))
        for args in strigs(np.random.RandomState(SEED + 2), 10)[::2]:
            st, f, p, facing, cell, scale = args
            add_strig(P, st, f, p, facing, cell, scale * 1.10)
    else:
        # the opaque slot's one solid: a thin foot inside the stem cluster,
        # under a pixel at the switch, which the far cell's stems carry
        P.tube([Vector((0, 0, 0)), Vector((0, 0, 0.14))], [0.012, 0.009], 3, "bark_mid", 0.5,
               [0.0, 0.005])
        cr = A.crown
        w = 2.0 * min(cr.radii.x, cr.radii.y) * FAR_WIDTH
        h = (cr.centre.z + cr.radii.z) * FAR_HEIGHT
        foot = Vector((cr.centre.x, cr.centre.y, 0.004))
        # facings round the whole circle (the planes still 60 degrees apart
        # for three cards), each foot a centimetre out along its facing: a
        # card through the crown's centre has no outer side, so this fixes
        # which way its bent normal leans, and the leans balance
        for k, cell in enumerate(FAR_CELLS):
            a = 2.0 * math.pi * k / len(FAR_CELLS) + 0.35
            fk = Vector((math.cos(a), math.sin(a), 0.0))
            P.card(foot + fk * 0.01, Z, fk, w, h, cell,
                   0.5, (0.0, 0.16), flutter=(0.0, 0.25))
    return P.finish("%s_LOD%d" % (ASSET, level), A.crown)


def check_layout():
    """Layout problems: the family atlas's, the stems' bases within the
    cluster, the three-year tips' heights, the bare foot."""
    problems = list(F.problems())
    for st in STEMS:
        b = st.dense[0]
        if abs(b.z) > 1e-9 or Vector((b.x, b.y)).length > CLUSTER_R:
            problems.append("a stem rises from %s, outside the cluster" % (tuple(round(c, 3) for c in b),))
        if st.age == 3 and not 0.7 <= st.dense[-1].z <= 0.85:
            problems.append("a three-year stem's tip is at %.2f m, not 0.7-0.85" % st.dense[-1].z)
    if not 9 <= len(STEMS) <= 12:
        problems.append("%d stems, not 9-12" % len(STEMS))
    return problems


def build_all():
    return A.build_all(check_layout, build_lod)


if __name__ == "__main__":
    A.main(build_all)
