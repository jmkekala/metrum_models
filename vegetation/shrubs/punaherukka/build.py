# SPDX-License-Identifier: GPL-3.0-or-later

"""punaherukka: a mature red currant bush (Ribes rubrum), late summer, ripe.

Fourteen stems from a cluster about 0.25 m across: five old outer stems
arching over to tips at 0.6-0.9 m, four middle-aged ones and a young upright
core to about 1.1 m, its leaves to 1.34 m, a bare foot to 0.3 m and a waist above it. Side shoots
are leaf card pairs on the family's shoot cells; strigs hang from the old
and middle wood on the outer and lower crown as crossed pairs on the strig
cells. LOD1 keeps the old stems and the core with fewer, larger cards on the
cluster cells; LOD2 is four crossed pairs on the far cell over a short foot.

    python3 scripts/punaherukka.py export punaherukka     # the textures first
    blender --background --python build.py               # tiers, preview, facts
    blender --background --python build.py -- facts      # the sidecar alone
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

ASSET = "punaherukka"
LAYOUT = V.Layout(**F.LAYOUT)
KEEPS = ("every stem and card pair; strigs as crossed pairs",
         "the five old stems and three core stems; cluster cards; strigs as crossed pairs",
         "four crossed pairs on the far-view cell over a short foot")
A = V.PlantAsset(ASSET, HERE, V.SHRUB, list(F.VARIANTS), F.DEFAULT_VARIANT, LAYOUT, KEEPS,
                 cutoff=F.CUTOFF)

SEED = 1907
Z = Vector((0.0, 0.0, 1.0))
CLUSTER_R = 0.12              # stems rise from within this radius of the pivot
FOOT = 0.34                   # no shoots start below this height
SWAY_TIP = 0.25               # sway weight at a stem's tip


def sway_of(f):
    """Sway weight at arc fraction *f* (0 at the base, 1 at the tip)."""
    return SWAY_TIP * f ** 1.6


# =============================================================== stems
class Stem:
    """One stem: a cubic path from the ground, its age class, radii, phase
    and the dense points cards and strigs hang from."""

    AGES = {  # age: (band, base radius, tip radius, LOD0 sides, segments)
        "old": ("bark_old", 0.0105, 0.0030, 4, 6),
        "mid": ("bark_mid", 0.0072, 0.0026, 3, 5),
        "young": ("bark_young", 0.0052, 0.0020, 3, 4),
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
        radii = [r0 + (r1 - r0) * (k / n) ** 0.8 for k in range(n + 1)]
        P.tube(pts, radii, sides, band, self.phase, [sway_of(k / n) for k in range(n + 1)],
               tint=self.tint)


def make_stems():
    """Five old outer stems arching over, four middle-aged and five young
    upright ones, their azimuths interleaved round the cluster."""
    rng = np.random.RandomState(SEED)
    stems = []
    specs = [("old", 5), ("mid", 4), ("young", 5)]
    offsets = {"old": 0.0, "mid": 0.35, "young": 0.7}
    for age, count in specs:
        for k in range(count):
            az = 2 * math.pi * (k + offsets[age]) / count + rng.uniform(-0.25, 0.25)
            d = Vector((math.cos(az), math.sin(az), 0.0))
            r_base = {"old": rng.uniform(0.07, 0.11), "mid": rng.uniform(0.04, 0.08),
                      "young": rng.uniform(0.0, 0.05)}[age]
            base = d * r_base
            if age == "old":
                reach, apex, tip = rng.uniform(0.44, 0.50), rng.uniform(0.92, 1.0), rng.uniform(0.62, 0.82)
                ctrl = (base + d * 0.06 + Z * 0.50, d * (reach * 0.78) + Z * apex,
                        d * reach + Z * tip)
            elif age == "mid":
                reach, top = rng.uniform(0.30, 0.38), rng.uniform(0.92, 1.02)
                ctrl = (base + d * 0.03 + Z * 0.45, d * (reach * 0.70) + Z * (top + 0.06),
                        d * reach + Z * top)
            else:
                reach, top = rng.uniform(0.08, 0.20), rng.uniform(1.02, 1.12)
                ctrl = (base + d * 0.01 + Z * 0.40, d * (reach * 0.55) + Z * (top * 0.80),
                        d * reach + Z * top)
            stems.append(Stem(age, base, ctrl, rng.uniform(), rng.uniform(0.92, 1.0)))
    return stems


STEMS = make_stems()


# =============================================================== foliage
def outward(p):
    h = Vector((p.x, p.y, 0.0))
    return h.normalized() if h.length > 1e-6 else Vector((1.0, 0.0, 0.0))


def shoots(rng):
    """LOD0's side shoots: (stem, arc fraction, base, up, facing, cell,
    scale), from the foot to each tip, denser on the old wood."""
    per = {"old": 18, "mid": 14, "young": 8}
    out = []
    for st in STEMS:
        f0 = st.frac_at_height(FOOT + 0.02)
        n = per[st.age]
        for k in range(n):
            f = f0 + (1.0 - f0) * (k + rng.uniform(0.2, 0.8)) / n
            p, t = st.at(min(f, 0.995))
            o = outward(p)
            # shoots leave the stem on every side, turned toward the light
            phi = rng.uniform(-1.9, 1.9)
            lat = o * math.cos(phi) + Z.cross(o) * math.sin(phi)
            jit = Vector(rng.uniform(-0.25, 0.25, 3))
            if st.age == "young":
                up = (Z * 0.8 + lat * 0.45 + t * 0.3 + jit).normalized()
                cell = "shoot_d" if rng.uniform() < 0.75 else "shoot_a"
            else:
                arch = max(0.0, f - 0.55) / 0.45            # beyond the apex shoots hang out
                up = (Z * (0.65 - 0.55 * arch) + lat * 0.6 + o * (0.2 + 0.5 * arch) + jit).normalized()
                low = p.z < 0.70
                r = rng.uniform()
                cell = ("shoot_c" if (low and r < 0.40) or r < 0.12 else
                        "shoot_b" if r < 0.30 else "shoot_a")
            yaw = rng.uniform(0.0, 2.0 * math.pi)
            facing = Vector((math.cos(yaw), math.sin(yaw), rng.uniform(-0.2, 0.3)))
            scale = rng.uniform(0.74, 0.92) * (0.80 if st.age == "young" else 1.0) * (1.0 - 0.15 * f)
            out.append((st, f, p, up, facing, cell, scale))
    # cards lying near level over the young tips, seen from above
    for st in [s for s in STEMS if s.age == "young"]:
        p, _t = st.at(0.93)
        out.append((st, 0.93, p, None, None, "shoot_e", rng.uniform(0.75, 0.9)))
    return out


def strigs(rng, n):
    """*n* strig bunches on old and middle wood, outer and lower crown:
    (stem, arc fraction, hanging point, facing, cell, scale)."""
    wood = [s for s in STEMS if s.age in ("old", "mid")]
    out = []
    while len(out) < n:
        st = wood[rng.randint(len(wood))]
        f = rng.uniform(0.35, 0.92)
        p, _t = st.at(f)
        if p.z < 0.40 or Vector((p.x, p.y)).length < 0.20:
            continue
        o = outward(p)
        facing = o + Vector((rng.uniform(-0.6, 0.6), rng.uniform(-0.6, 0.6), 0.0))
        cell = "strig_" + "abcdef"[rng.randint(6)]
        # from spurs on the stem's outer side, hanging clear of it
        hang = p + o * rng.uniform(0.04, 0.09) + Vector((0, 0, -0.01))
        out.append((st, f, hang, facing, cell, rng.uniform(0.85, 1.05)))
    return out


def add_card(P, st, f, p, up, facing, cell, scale, size=None):
    w, h = size or F.card_size(cell)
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
def build_lod(level):
    rng = np.random.RandomState(SEED + 100 * level)
    P = V.Plant(LAYOUT)
    if level == 0:
        for st in STEMS:
            _b, _r0, _r1, sides, segs = Stem.AGES[st.age]
            st.tube(P, sides, segs)
        for args in shoots(np.random.RandomState(SEED + 1)):
            add_card(P, *args)
        for args in strigs(np.random.RandomState(SEED + 2), 26):
            add_strig(P, *args)
    elif level == 1:
        core = [s for s in STEMS if s.age == "young"][:3]
        for st in STEMS:
            if st.age == "old":
                st.tube(P, 3, 3)
            elif st in core:
                st.tube(P, 3, 2)
        src = shoots(np.random.RandomState(SEED + 1))
        src = [s for s in src if s[5] != "shoot_e"]
        keep = src[::4][:46]
        for st, f, p, up, facing, cell, _scale in keep:
            ccell = "cluster_b" if cell in ("shoot_b", "shoot_c") else "cluster_a"
            inner = Vector((p.x * 0.72, p.y * 0.72, p.z * 0.92))      # a cluster spans its shoots
            add_card(P, st, f, inner, up, facing, ccell, rng.uniform(0.62, 0.69))
        for args in strigs(np.random.RandomState(SEED + 2), 26)[::3][:9]:
            st, f, p, facing, cell, scale = args
            add_strig(P, st, f, p, facing, cell, scale * 1.10)
    else:
        # the opaque slot's one solid: a thin foot inside the stem cluster,
        # under a pixel at the switch, which the far cell's stems carry
        P.tube([Vector((0, 0, 0)), Vector((0, 0, 0.14))], [0.014, 0.010], 3, "bark_old", 0.5,
               [0.0, 0.005])
        # the far cell's bush spans LOD0's crown: the cards stand on its
        # centre, as wide as its narrower plan axis and as tall as the plant
        cr = A.crown
        w = 2.0 * min(cr.radii.x, cr.radii.y) * 1.04
        h = cr.centre.z + cr.radii.z
        foot = Vector((cr.centre.x, cr.centre.y, 0.004))
        for k in range(4):
            a = math.pi * k / 4 + 0.2
            P.card(foot, Z, Vector((math.cos(a), math.sin(a), 0.0)), w, h, "far",
                   0.5, (0.0, 0.16), flutter=(0.0, 0.25))
    return P.finish("%s_LOD%d" % (ASSET, level), A.crown)


def check_layout():
    """Layout problems: the family atlas's, the stems' bases within the
    cluster, the foot bare, the tips' heights."""
    problems = list(F.problems())
    for st in STEMS:
        b = st.dense[0]
        if abs(b.z) > 1e-9 or Vector((b.x, b.y)).length > CLUSTER_R:
            problems.append("a stem rises from %s, outside the cluster" % (tuple(round(c, 3) for c in b),))
        if st.age == "old" and not 0.6 <= st.dense[-1].z <= 0.9:
            problems.append("an old stem's tip is at %.2f m, not 0.6-0.9" % st.dense[-1].z)
    return problems


def build_all():
    return A.build_all(check_layout, build_lod)


if __name__ == "__main__":
    A.main(build_all)
