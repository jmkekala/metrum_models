# SPDX-License-Identifier: GPL-3.0-or-later

"""Albedo, ORM and normal atlas, and shared layout, for tukkipino_teraspylvaat.

Run standalone to bake the textures into export/:

    python3 facade_atlas.py export

build.py imports this module for every number the mesh and the atlas share:
the frame, the logs the mesh models and where they lie, the region rectangles.

The sheet, in rows from the bottom:

    y   6 .. 272   FRONT          the pile's front, 13.16 m of log ends at 64
                                  px/m, nothing repeated; right of it the
                                  steel posts
    y 280 .. 546   REAR           its rear, other ends, mirrored to be seen
                                  from behind; right of it the pile's side
    y 554 .. 702   BARK           nine logs' bark, 5.1 m along U, once round V
    y 712 .. 962   TOP            the pile from above at 48 px/m, for LOD3
    y 974 ..       flat patches

The two variants are two loads: the logs that the mesh models lie in the same
places in both, 0.18-0.24 m thick, and the rest is packed round them, thick for
saw logs and thin for pulpwood. Pattern and relief differ, so each has its own
ORM and normal map. The painting is scripts/roundwood.py's, the rasterising
scripts/atlas.py's.
"""

import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "scripts"))
import atlas  # noqa: E402
import roundwood as RW  # noqa: E402
import weathering  # noqa: E402

ASSET = "tukkipino_teraspylvaat"
ATLAS = 1024
PPM = 64.0
PAD = 3

# ---------------------------------------------------------------- the frame
# Build frame: the centre of the plan at the origin, the front toward -y.
LX, LY, LZ = 13.6, 5.1, 4.2             # the plan bounds and the posts' height
S = 0.20                                # every steel member, square
POST_Y = (-1.95, 0.0, 1.95)
X_IN = LX / 2.0 - S - 0.02              # the logs' room between the posts
Z_LOG = S + 0.02                        # the lowest logs' underside
FACE = 2.38                             # the pile's flat face, LOD0
FACE_FAR = 2.43                         # and on the tiers without loose logs

GROW = 1.12                             # room a log's polygon takes over its circle
ROOM = 0.012                            # and what lies between two in the top row


# ================================================================= the logs
def _rnd(*k):
    return float(atlas.hash_unit(*k))


def _row(n_seed, z_front, z_rear):
    """The full row on top of the load: each log as (front, rear), each
    (x, z, r), butt and top ends mixed."""
    radii, need = [], [0.0, 0.0]
    k = 0
    while True:
        a, b = 0.104 + 0.016 * _rnd(n_seed, k, 1), 0.090 + 0.012 * _rnd(n_seed, k, 2)
        r = (a, b) if _rnd(n_seed, k, 3) < 0.5 else (b, a)
        if max(need[e] + 2.0 * GROW * r[e] + ROOM for e in (0, 1)) > 2.0 * X_IN - 0.05:
            break
        radii.append(r)
        need = [need[e] + 2.0 * GROW * r[e] + ROOM for e in (0, 1)]
        k += 1
    out = [[], []]
    for e in (0, 1):
        slack = [_rnd(n_seed, i, 7 + e) ** 3 for i in range(len(radii) + 1)]
        f = (2.0 * X_IN - 0.01 - need[e]) / sum(slack)
        x = -X_IN + 0.005
        for i, r in enumerate(radii):
            x += slack[i] * f + ROOM + GROW * r[e]
            z = (z_front, z_rear)[e](x) + 0.05 * (_rnd(n_seed, i, 11) - 0.5)
            out[e].append((x, z, r[e]))
            x += GROW * r[e]
    return list(zip(*out))


def _rest(low, high, r):
    """Where a log of radius *r* lies on two others, (x, z)."""
    (xa, za, ra), (xb, zb, rb) = low, high
    A, C = GROW * (ra + r) + 0.004, GROW * (rb + r) + 0.004
    dx, dz = xb - xa, zb - za
    d = np.hypot(dx, dz)
    t = (A * A - C * C + d * d) / (2.0 * d)
    h = np.sqrt(max(A * A - t * t, 0.0))
    return (xa + (dx * t - dz * h) / d, za + (dz * t + dx * h) / d, r)


def _over(row, i0, i1, seed):
    """Logs lying in the notches i0 .. i1 - 1 of *row*, on both logs under
    them at both ends; a notch is left empty where there is no room."""
    out = []
    for i in range(i0, min(i1, len(row) - 1)):
        a, b = row[i], row[i + 1]
        if any(b[e][0] - a[e][0] > 1.45 * GROW * (a[e][2] + b[e][2]) for e in (0, 1)):
            continue
        flip = _rnd(seed, i, 1) < 0.5
        for shrink in (1.0, 0.94, 0.88):
            r = [shrink * (0.092 + 0.010 * _rnd(seed, i, 2 + e) + 0.008 * (flip == bool(e)))
                 for e in (0, 1)]
            log = tuple(_rest(a[e], b[e], r[e]) for e in (0, 1))
            near = out[-1:] + [row[j] for j in (i - 1, i + 2) if 0 <= j < len(row)]
            if all(np.hypot(log[e][0] - q[e][0], log[e][1] - q[e][1])
                   > GROW * (log[e][2] + q[e][2]) + 0.002 for q in near for e in (0, 1)):
                out.append(log)
                break
    return out


def _wave(a, b, c, shift):
    return lambda x: 3.44 + 0.09 * np.sin(0.9 * x + a) + 0.05 * np.sin(2.3 * x + b) + shift \
        - c * np.exp(-((x + 1.2) / 1.0) ** 2)


ROW1 = _row(31, _wave(0.6, 1.0, 0.10, 0.0), _wave(0.9, 2.0, 0.06, 0.02))
MOUNDS = ((5, 17), (30, 50))                    # the notches the second row fills
ROW2 = [_over(ROW1, a, b, 41 + k) for k, (a, b) in enumerate(MOUNDS)]
ROW3 = _over(ROW2[1], 4, 13, 51) + _over(ROW2[0], 3, 6, 57)     # and the third
LOOSE = ROW1 + ROW2[0] + ROW2[1] + ROW3         # every log LOD0 lays on top


def surface():
    """The logs that make the top edge, left to right: those with none over
    them at either end."""
    def open_(log):
        return all(q is log or abs(q[e][0] - log[e][0]) > 0.52 * (q[e][2] + log[e][2])
                   or q[e][1] < log[e][1] for q in LOOSE for e in (0, 1))
    return sorted((log for log in LOOSE if open_(log)), key=lambda log: log[0][0])


def _proud(seed, n):
    """Ends standing out of the face: (x, z, r, out)."""
    out, k = [], 0
    while len(out) < n:
        x = -X_IN + 0.35 + (2.0 * X_IN - 0.70) * _rnd(seed, k, 1)
        z = 0.50 + 2.50 * _rnd(seed, k, 2)
        r = 0.092 + 0.026 * _rnd(seed, k, 3)
        k += 1
        if all(np.hypot(x - p[0], z - p[1]) > 0.42 for p in out):
            out.append((x, z, r, 0.05 + 0.115 * _rnd(seed, k, 4) ** 1.5))
    return out


PROUD = (_proud(71, 46), _proud(83, 46))        # front, rear


def _column(seed):
    """The logs against one end's posts, from the ground up, (z, r)."""
    out, z, k = [], Z_LOG, 0
    while z < 3.10:
        r = 0.092 + 0.028 * _rnd(seed, k, 1)
        out.append((z + r, r))
        z += 2.0 * r + 0.10 * _rnd(seed, k, 2) ** 2
        k += 1
    return out


SIDES = (_column(91), _column(97))              # left, right


def fixed(e):
    """What the mesh models on the front (0) or the rear (1): (x, z, r)."""
    out = [log[e] for log in LOOSE] + [p[:3] for p in PROUD[e]]
    for s, col in zip((-1.0, 1.0), SIDES):
        out += [(s * (X_IN - r), z, r) for z, r in col]
    return out


def bed_top(e):
    """The height the packed logs stay under."""
    xs, zs = zip(*[(log[e][0], log[e][1] - 0.3 * log[e][2]) for log in ROW1])
    return lambda x: np.interp(x, xs, zs)


# ================================================================== regions
FW = 2.0 * X_IN * PPM
FH = 4.16 * PPM
R = {
    "front": (6, 6, FW, FH, PPM),
    "rear": (6, 280, FW, FH, PPM),
    "post": (862, 6, S * PPM, LZ * PPM, PPM),
    "beam": (884, 6, S * PPM, LY * 52, 52.0),
    "side": (860, 280, 2 * FACE * 32, 4.16 * 32, 32.0),
    "top": (6, 712, 2 * X_IN * 48, 2 * FACE_FAR * 48, 48.0),
}
LOG_L = 5.1
BARKS = 9
STRIPS = [(6 + 338 * (i % 3), 554 + 52 * (i // 3), 326, 44) for i in range(BARKS)]
PATCH_NAMES = ("dark", "end", "steel", "steeltop")
PATCHES = {n: (700 + 26 * i, 720, 16, 16) for i, n in enumerate(PATCH_NAMES)}


def strip_of(k):
    """Which bark log *k* of LOOSE wears."""
    return int(atlas.hash_int(17, k)) % BARKS


# ================================================================ materials
WOOD = RW.Wood(0)
ID_STEEL = 20
SURFACE = {**WOOD.surface(), ID_STEEL: (0.52, 0.35)}
FIXED = {**WOOD.colours(), ID_STEEL: (86, 101, 112)}

VARIANTS = {
    "saw_logs": {"radii": (0.090, 0.175), "small": 0.90, "seed": 3,
                 "barks": ("spruce", "pine", "spruce", "pine", "butt", "spruce", "pine",
                           "spruce", "butt"), "grade": {}},
    "pulpwood": {"radii": (0.050, 0.100), "small": 1.0, "seed": 8,
                 "barks": ("spruce", "birch", "pine", "spruce", "birch", "pine", "spruce",
                           "birch", "spruce"),
                 "grade": {"end": (206, 178, 134), "heart": (184, 146, 104)}},
}
DEFAULT_VARIANT = "saw_logs"


def check_regions():
    rects = {k: v[:4] for k, v in R.items()}
    rects.update({"bark%d" % i: r for i, r in enumerate(STRIPS)})
    rects.update({"patch_" + k: r for k, r in PATCHES.items()})
    bad = atlas.region_problems(rects, ATLAS)
    if bad:
        raise ValueError("atlas layout: " + "; ".join(bad))


# ================================================================= painting
def paint_faces(c, spec):
    for e, name in enumerate(("front", "rear")):
        x, y, w, h, p = R[name]
        logs = RW.pack(fixed(e), spec["radii"], -X_IN, X_IN, Z_LOG, bed_top(e),
                       spec["seed"] + 100 * e, small=spec["small"])
        n = len(fixed(e))
        order = np.concatenate([logs[n:], logs[:n]])
        WOOD.stack(c, (x, y, w, h), p, X_IN if e else -X_IN, 0.0, order,
                   spec["seed"] + 7 * e, bleed=PAD, mirror=bool(e))
        # under the logs the shade, and in it the bearer
        c.paint(x - PAD, x + w + PAD, y - PAD, y + Z_LOG * p, WOOD.id["gap"], 0.9, 0.4, -0.05)
        c.paint(x - PAD, x + w + PAD, y, y + S * p, ID_STEEL, 0.42, 0.4, height=-0.05)
        # the lowest rows see less sky
        sy, sx, Y, _X = c.field(x - PAD, x + w + PAD, y, y + h + PAD)
        f = 1.0 - 0.22 * np.exp(-(Y - y) / p / 0.5)
        c.shade[sy, sx] *= f
        c.ao[sy, sx] *= f
        print("%s: %d logs" % (name, len(logs)))


def paint_barks(c, spec):
    for i, (r, kind) in enumerate(zip(STRIPS, spec["barks"])):
        WOOD.bark(c, r, kind, 300 + 10 * spec["seed"] + i, bleed=PAD)


def paint_side(c, spec):
    """The logs against the end posts, seen from the side."""
    x, y, w, h, p = R["side"]
    c.paint(x - PAD, x + w + PAD, y - PAD, y + h + PAD, WOOD.id["gap"], 1.0, 0.45, -0.03)
    k = 0
    z = Z_LOG
    while z < 4.1:
        r = 0.092 + 0.028 * _rnd(spec["seed"], k, 5)
        top = min(y + (z + 2 * r) * p, y + h + PAD)
        WOOD.bark(c, (x - PAD, y + z * p, w + 2 * PAD, top - y - z * p), spec["barks"][k % BARKS],
                  500 + k, rounded=r)
        z += 2.0 * r + 0.03 * _rnd(spec["seed"], k, 6)
        k += 1


def paint_top(c, spec):
    """The top rows from above, each log in the bark the near tiers give it."""
    x, y, w, h, p = R["top"]
    c.paint(x - PAD, x + w + PAD, y - PAD, y + h + PAD, WOOD.id["gap"], 1.0, 0.45, -0.03)
    for k, log in enumerate(LOOSE):
        cx = (log[0][0] + log[1][0]) / 2.0
        r = (log[0][2] + log[1][2]) / 2.0
        s = strip_of(k)
        WOOD.bark(c, (x + (cx - r + X_IN) * p, y - PAD, 2 * r * p, h + 2 * PAD), spec["barks"][s],
                  300 + 10 * spec["seed"] + s, along="y", rounded=r)


def paint_steel(c):
    for name in ("post", "beam"):
        x, y, w, h, _p = R[name]
        c.paint(x - PAD, x + w + PAD, y - PAD, y + h + PAD, ID_STEEL, 1.0, 1.0, height=0.0)
        c.mul(x - PAD, x + 1.0, y - PAD, y + h + PAD, 1.10)
        c.mul(x + w - 1.0, x + w + PAD, y - PAD, y + h + PAD, 1.10)


PATCH_SPEC = {"dark": (WOOD.id["gap"], 1.0, 0.5), "end": (WOOD.id["end"], 0.9, 0.9),
              "steel": (ID_STEEL, 0.95, 0.95), "steeltop": (ID_STEEL, 1.05, 1.0)}


def weather(c):
    w = weathering.Weather(c, steel=())
    w.grime(0.05)
    for name in ("front", "rear", "top"):
        x, y, rw, rh, _p = R[name]
        w.add("D", x - PAD, x + rw + PAD, y - PAD, y + rh + PAD,
              lambda Y, X, nz: 0.12 * nz("big") * nz("blotch"), WOOD.ids)
    x, y, rw, rh, p = R["post"]
    w.add("F", x - PAD, x + rw + PAD, y - PAD, y + rh + PAD, 0.10, (ID_STEEL,))
    for name in ("post", "beam"):
        x, y, rw, rh, p = R[name]
        w.add("R", x - PAD, x + rw + PAD, y - PAD, y + rh + PAD, lambda Y, X, nz: 0.10
              + 0.45 * atlas.smoothstep(0.3, 1.6, nz("runs")) * nz("blotch") + 0.35 * nz("speck"),
              (ID_STEEL,))
    x, y, rw, rh, p = R["post"]
    w.splash(x - PAD, x + rw + PAD, y, y + rh, (ID_STEEL,), 0.35, 0.35, 0.25, 0.6)
    return w


def paint(variant, ss=atlas.SS):
    check_regions()
    spec = VARIANTS[variant]
    c = atlas.Canvas(ATLAS, ss, PPM)
    paint_faces(c, spec)
    paint_barks(c, spec)
    paint_side(c, spec)
    paint_top(c, spec)
    paint_steel(c)
    atlas.paint_patches(c, PATCHES, PATCH_SPEC)
    c.shade *= 1.0 + 0.05 * atlas.noise(c, 3, 26.0) + 0.012 * atlas.noise(c, 4, 4.0)
    weather(c)
    c.pad()
    return c


def lut(variant):
    t = np.zeros((256, 3), np.float32)
    for i, col in FIXED.items():
        t[i] = col
    for role, col in VARIANTS[variant]["grade"].items():
        t[WOOD.id[role]] = col
    return t


def export(out_dir, variants=None, ss=atlas.SS):
    """An albedo, an ORM and a normal map per load; the default load's ORM
    and normal map carry no suffix."""
    os.makedirs(out_dir, exist_ok=True)
    path, written = os.path.join(out_dir, ASSET), []
    for v in variants or VARIANTS:
        WOOD._noise.clear()
        c = paint(v, ss)
        cav = atlas.cavity(c, radius_px=1.5, depth_m=0.02)
        rough = 0.03 * atlas.noise(c, 13, 20.0)
        tail = "" if v == DEFAULT_VARIANT else "_" + v
        written += [atlas.save(atlas.orm(c, SURFACE, rough, 0.3 * cav), path + "_orm%s.png" % tail),
                    atlas.save(atlas.normal_map(c), path + "_normal%s.png" % tail),
                    atlas.save(atlas.albedo(c, lut(v), grime=0.12 * cav),
                               "%s_albedo_%s.png" % (path, v))]
    return written


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "export":
        for p in export(os.path.join(HERE, "export"), sys.argv[2:]):
            print(p)
    else:
        print(__doc__)
