# SPDX-License-Identifier: GPL-3.0-or-later

"""The vehicle checks of CLAUDE.md's Vehicles section, on the exported files.

scripts/validate_asset.py runs these for the classes vehicle_car,
vehicle_van, vehicle_truck, vehicle_bus, the timber combination's
vehicle_timber_truck, vehicle_timber_dolly and vehicle_timber_trailer, the
peat train's vehicle_peat_truck and vehicle_peat_trailer, and the off-road
machines' vehicle_tractor, vehicle_harvester_wagon, vehicle_wheel_loader,
vehicle_forklift, vehicle_harvester and vehicle_forwarder
(each class's rules are the tables in scripts/vehicle_ids.py), beside its
generic tier checks
(GLB container, external images, manifold, hidden surface, triangle
ceilings, notes). Everything here reads the files directly: the tiers'
accessors (positions, triangles, COLOR_0 bytes, UVs) through
scripts/vehicle_ids.py, the sidecar, the PNGs and glass_texels.png. Blender's
own importer is not used, because it reads COLOR_0 as an sRGB byte colour.

    1  class box and origin (the plan box's centre; a timber dolly's and
       trailer's own, their boxes laid along z), mirrors or none, ground
       contact, wheels resting, plan box kept by every tier
    2  wheel and lamp pairs mirror in x
    3  ids: COLOR_0 as normalised UNSIGNED_BYTE VEC4, A = 255, whole ids from
       the allowed sets, one R, G and B per triangle, R = B = 0 on lamps
       and glass, B 0 or 1
    4  per tier: wheel parts, required and listed lamp and glass ids, the
       lamps a class may carry, no glass where the class has none
    5  wheel vertices inside their sidecar cylinders, no body vertex inside
    6  steer clearance: wheels turned +-35 degrees (and straight, for every
       wheel) keep 10 mm from every body triangle; only straight where
       nothing steers
    7  lamp faces inside the nearest lens rectangle of their id, no lens
       without a face, lit lens texels, each lens's stated colour against
       the emission texels its LOD0 faces sample
    8  glass ids against the glass texels both ways, lit cabin texels, the
       glass albedo and roughness band
    9  emission black off the lamps and the glass; painted faces neutral;
       the panel field of LOD0 and LOD1 near 0.75 linear, and every tier's
       painted mean within 10 % of LOD0's (check_paint_level)
    10 one material, the sidecar (hashes, clean source, lists against the
       mesh), texture sizes
    11 the load (R 9): only on a timber truck and trailer, there on all four
       tiers, plain and unpainted, its top at most 4.20 m, closed on its
       own; without it the tier is a closed shell with nothing left in the
       cargo space (check_load)
    12 a coupled unit's coupling points, the class's exactly (check_coupling)
    13 a wheel loader's moving parts (R 10..12) and a forklift's (R 13, 14, which
       slide: _sweep_slides), on LOD0 and LOD1: each closed
       on its own over a closed body, so no pose opens a hole; the front frame
       with what it carries bent through its whole range in 5 degree steps,
       and the arms and the bucket through theirs, keep 10 mm (check_joints).
       A forest machine's (R 15..19): the rear half with all it carries (its
       wheels, a forwarder's load and crane) bent through its range against
       the front half; the crane in the exported pose only (_sweep_forest)
    14 an off-road machine's cab doors stand on the cab's side, by its side
       glass (check_cab_doors); a harvester wagon's body clears the ground

A train (vehicle_ids.TRAINS: the timber one, the peat one, which has the
timber dolly, the tractor with its wagon) is checked across units, by
scripts/review_vehicle.py or here: each follower turned either way about its
eye as far as its class turns (60 degrees; the wagon 45) keeps 10 mm from its
leader (train_report). The folders given decide which train it is.

A texel set of a triangle is the texels whose centres lie at least half a
texel inside it in UV, or, for a triangle too small to hold one, the texel
under its centroid.

    python3 scripts/vehicle_checks.py ASSET_DIR car     # these checks only
    python3 scripts/vehicle_checks.py --train DIR [DIR ...]   # a train's clearance
"""

import json
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import model_facts  # noqa: E402
import vehicle_ids as vi  # noqa: E402

LENS_TOL = 0.002         # a lamp face's reach past its lens rectangle, metres
LENS_DEPTH = 0.05        # and along the lens's facing
BLACK = 3                # an 8-bit texel at or under this in every channel is black
NEUTRAL_CHROMA = 10.0    # mean sRGB max - min over a painted face
PAINT_LEVEL = (0.70, 0.80)   # linear panel field of LOD0 and LOD1, FAIL outside
PAINT_FIELD_TIERS = (0, 1)   # the tiers whose panel field is held to PAINT_LEVEL
PAINT_TIER_SPREAD = 0.10     # every tier's painted mean within this of LOD0's
GLASS_SRGB = (40.0, 78.0)    # mean over the glass texels, as validate_asset's glazing
GLASS_ROUGH = (0.05, 0.12)
WELD = 1e-5              # positions this close are one vertex (validate_asset's weld)
CARGO_INSET = 0.010      # the cargo space is taken this much smaller, a side
TRAIN_STEP = 5.0         # degrees between the poses of a turned follower
TRAIN_NEAR = 0.5         # distances over this are not measured, metres
BUCKET_STEP = 10.0       # degrees between a bucket's poses at each pose of the arms
LAST_LAMP = max(vi.LAMP_IDS)
ORIGINS = {"axis": "its axis", "rear_axles": "the centre of its axle group"}


# ================================================================ geometry
def closest_distance(points, tris):
    """Distance from each of *points* (n, 3) to the nearest of triangles
    *tris* (m, 3, 3), exactly (Ericson's closest point on a triangle), with
    an AABB prefilter at the running best distance. Returns (n,) distances
    and the index of the nearest triangle (-1 where none is near)."""
    points = np.asarray(points, float)
    n = len(points)
    best = np.full(n, np.inf)
    which = np.full(n, -1)
    if len(tris) == 0 or n == 0:
        return best, which
    lo, hi = tris.min(axis=1), tris.max(axis=1)
    # a first bound: the nearest triangle corner
    corners = tris.reshape(-1, 3)
    for s in range(0, n, 512):
        d = np.linalg.norm(points[s:s + 512, None, :] - corners[None], axis=2)
        best[s:s + 512] = d.min(axis=1)
    reach = best[:, None]
    gap = np.maximum(np.maximum(lo[None] - points[:, None], points[:, None] - hi[None]), 0.0)
    near = np.einsum("ptk,ptk->pt", gap, gap) <= reach * reach + 1e-12
    pi, ti = np.nonzero(near)
    for s in range(0, len(pi), 200000):
        p, t = pi[s:s + 200000], ti[s:s + 200000]
        d = _point_triangle(points[p], tris[t])
        order = np.lexsort((d, p))
        p, t, d = p[order], t[order], d[order]
        first = np.ones(len(p), bool)
        first[1:] = p[1:] != p[:-1]
        p, t, d = p[first], t[first], d[first]
        better = d < best[p]
        best[p[better]] = d[better]
        which[p[better]] = t[better]
    return best, which


def _point_triangle(p, tri):
    """Row-wise distance from points p (k, 3) to triangles tri (k, 3, 3)."""
    a, b, c = tri[:, 0], tri[:, 1], tri[:, 2]
    ab, ac, ap = b - a, c - a, p - a

    def dot(x, y):
        return np.einsum("ij,ij->i", x, y)
    d1, d2 = dot(ab, ap), dot(ac, ap)
    bp, cp = p - b, p - c
    d3, d4 = dot(ab, bp), dot(ac, bp)
    d5, d6 = dot(ab, cp), dot(ac, cp)
    va = d3 * d6 - d5 * d4
    vb = d5 * d2 - d1 * d6
    vc = d1 * d4 - d3 * d2
    q = np.empty_like(p)
    done = np.zeros(len(p), bool)

    def put(mask, val):
        m = mask & ~done
        q[m] = val[m] if val.ndim == 2 else val
        done[:] |= m
    put((d1 <= 0) & (d2 <= 0), a)
    put((d3 >= 0) & (d4 <= d3), b)
    put((d6 >= 0) & (d5 <= d6), c)
    with np.errstate(divide="ignore", invalid="ignore"):
        v = d1 / (d1 - d3)
        put((vc <= 0) & (d1 >= 0) & (d3 <= 0), a + v[:, None] * ab)
        w = d2 / (d2 - d6)
        put((vb <= 0) & (d2 >= 0) & (d6 <= 0), a + w[:, None] * ac)
        w2 = (d4 - d3) / ((d4 - d3) + (d5 - d6))
        put((va <= 0) & ((d4 - d3) >= 0) & ((d5 - d6) >= 0), b + w2[:, None] * (c - b))
        den = 1.0 / (va + vb + vc)
        v3, w3 = vb * den, vc * den
        put(np.ones(len(p), bool), a + v3[:, None] * ab + w3[:, None] * ac)
    return np.linalg.norm(p - q, axis=1)


def edge_samples(pts, tris, k=3):
    """Vertices of *tris* plus *k* points inside each of their edges."""
    out = [pts[np.unique(tris)]]
    for i, j in ((0, 1), (1, 2), (2, 0)):
        a, b = pts[tris[:, i]], pts[tris[:, j]]
        for s in range(1, k + 1):
            t = s / (k + 1.0)
            out.append(a + (b - a) * t)
    return np.concatenate(out)


def open_edges(P, tris):
    """How many edges of triangles *tris* are not shared by exactly two of
    them, vertices welded by position (WELD), and the middle of one such
    edge: (0, None) for a closed surface."""
    if not len(tris):
        return 0, None
    _, inv = np.unique(np.round(P / WELD).astype(np.int64), axis=0, return_inverse=True)
    t = inv.reshape(-1)[tris]
    e = np.sort(np.concatenate([t[:, [0, 1]], t[:, [1, 2]], t[:, [2, 0]]]), axis=1)
    _, first, counts = np.unique(e, axis=0, return_index=True, return_counts=True)
    bad = counts != 2
    if not bad.any():
        return 0, None
    k = int(first[bad][0])
    row, corner = k % len(tris), k // len(tris)
    a, b = tris[row][corner], tris[row][(corner + 1) % 3]
    return int(bad.sum()), (P[a] + P[b]) / 2.0


def wheel_sides(pts, centre, radius):
    """Distinct angles round the axis of the vertices on the tread's rim."""
    d = pts - np.asarray(centre)
    r = np.hypot(d[:, 1], d[:, 2])
    ang = np.round(np.degrees(np.arctan2(d[r > 0.9 * radius, 2], d[r > 0.9 * radius, 1])), 1)
    return len(np.unique(np.mod(ang, 360.0)))


# ================================================================ texels
texel_sets = vi.texel_sets     # each triangle's texel set (module docstring)


def _png(path):
    from PIL import Image
    return np.asarray(Image.open(path).convert("RGB"))


def _srgb_to_linear(v):
    v = np.asarray(v, float) / 255.0
    return np.where(v <= 0.04045, v / 12.92, ((v + 0.055) / 1.055) ** 2.4)


# ================================================================ checks
class Report:
    def __init__(self, results):
        self.results = results

    def __call__(self, status, tag, msg):
        self.results.append((status, tag, msg))


def _fmt(p):
    return "[%s]" % ", ".join("%.3f" % c for c in p)


def check(results, asset, adir, body_class):
    """Append (status, tag, message) results for one vehicle asset."""
    R = Report(results)
    edir = os.path.join(adir, "export")
    spec = vi.CLASSES[body_class]
    path = model_facts.sidecar_path(adir, asset)
    problems = model_facts.check_file(path)
    for p in problems:
        R("FAIL", "facts", p)
    try:
        with open(path, encoding="utf-8") as fh:
            doc = json.load(fh)
        assert tuple(doc) == model_facts.vehicle_schema(body_class)[1]
    except (OSError, ValueError, AssertionError):
        R("FAIL", "facts", "no readable version %d vehicle sidecar: the vehicle checks need it"
          % model_facts.vehicle_schema(body_class)[0])
        return
    if not problems:
        R("PASS", "facts", "%s: schema, hashes, tiers and id flags, %d wheels, %d lenses, "
                           "%d glass groups, lists match LOD0's ids both ways, %d doors on "
                           "the body's sides and rear, pairs mirrored"
          % (os.path.basename(path), len(doc["wheels"]), len(doc["lamps"]), len(doc["glass"]),
             len(doc["doors"])))
    if doc["source"].get("dirty"):
        R("WARN", "facts", "source.dirty is true: rewrite the sidecar from a committed tree "
                           "(build.py -- facts)")
    if doc["body"].get("class") != body_class:
        R("FAIL", "facts", "body.class is %r, the validator was run for %r"
          % (doc["body"].get("class"), body_class))
    want = "vehicles/%s/%s" % (body_class, asset)
    if doc["path"] != want:
        R("WARN", "facts", "path is %r, not %r: not in the catalog's vehicles/ tree"
          % (doc["path"], want))

    tiers = {}
    for level in vi.LEVELS:
        fp = os.path.join(edir, "%s_lod%d.glb" % (asset, level))
        if not os.path.isfile(fp):
            continue                  # validate_asset's tier check reports it
        try:
            tiers[level] = vi.tier(fp)
        except (ValueError, KeyError) as exc:
            R("FAIL", "LOD%d" % level, "cannot read the tier's accessors: %s" % exc)
    if 0 not in tiers:
        return
    ids = {}
    for level, t in tiers.items():
        ids[level] = check_ids(R, level, t, doc, body_class)
    if any(v is None for v in ids.values()):
        R("FAIL", "ids", "the id encoding is wrong; the geometric and texel checks that "
                         "read the ids are skipped")
        return
    check_box(R, tiers, ids, doc, spec)
    check_cab_doors(R, tiers[0], ids[0], doc, body_class)
    check_pairs(R, doc)
    check_presence(R, tiers, ids, doc, body_class)
    check_wheels(R, tiers, ids, doc)
    check_steer(R, tiers, ids, doc)
    check_load(R, tiers, ids, doc, body_class)
    check_joints(R, tiers, ids, doc, body_class)
    check_coupling(R, doc, body_class)
    check_lamps(R, tiers, ids, doc)
    check_texels(R, asset, adir, tiers, ids, doc, spec, body_class)


def check_ids(R, level, t, doc, body_class):
    """Check 3 (and the consumer's encoding): returns per-vertex
    (part, surface, paint) and per-triangle (part, surface, paint-all), or
    None when the encoding itself is wrong."""
    tag = "LOD%d" % level
    enc = t["encoding"]
    if enc != [("UNSIGNED_BYTE", True, "VEC4")]:
        R("FAIL", tag, "COLOR_0 is %s, not normalised UNSIGNED_BYTE VEC4 (the consumer "
                       "truncates other forms; run vehicle_ids.convert_color0_to_ubyte)" % enc)
        return None
    raw = np.round(t["color"] * 255.0).astype(int)
    bad = []
    if np.any(raw[:, 3] != 255):
        bad.append("%d vertices have A != 255" % int(np.sum(raw[:, 3] != 255)))
    part, surf, paint = raw[:, 0], raw[:, 1], raw[:, 2]
    if np.any((paint != 0) & (paint != 255)):
        bad.append("B is not 0 or 255 at %d vertices" % int(np.sum((paint != 0) & (paint != 255))))
    nw = len(doc["wheels"])
    load, moving = part == vi.PART_LOAD, np.isin(part, list(vi.MOVING))
    loaded, joints = vi.CLASSES[body_class]["load"], vi.CLASSES[body_class]["joints"]
    stray = (part > nw) & ~load & ~moving
    if stray.any():
        bad.append("R holds parts %s; the sidecar lists %d wheels"
                   % (sorted(set(part[stray].tolist())), nw))
    if moving.any() and not joints:
        bad.append("R holds parts %s, a wheel loader's moving parts: a %s has none"
                   % (sorted(set(part[moving].tolist())), body_class))
    if load.any() and not loaded:
        bad.append("R holds part %d, the load, on %d vertices: only a timber truck and a "
                   "timber trailer carry a load, not a %s"
                   % (vi.PART_LOAD, int(load.sum()), body_class))
    if np.any(load & (paint != 0)):
        bad.append("%d load vertices (R %d) are painted: the load is unpainted"
                   % (int(np.sum(load & (paint != 0))), vi.PART_LOAD))
    if np.any(load & (surf != 0)):
        bad.append("%d load vertices (R %d) carry a lamp or glass id: the load has neither"
                   % (int(np.sum(load & (surf != 0))), vi.PART_LOAD))
    allowed = {0} | set(vi.LAMP_IDS) | set(vi.GLASS_IDS)
    stray = sorted(set(surf.tolist()) - allowed)
    if stray:
        bad.append("G holds ids outside 0, 1..16, 32..47: %s" % stray)
    tri = t["triangles"]
    for ch, name in ((part, "R"), (surf, "G"), (paint, "B")):
        c = ch[tri]
        mixed = np.flatnonzero((c[:, 0] != c[:, 1]) | (c[:, 0] != c[:, 2]))
        if len(mixed):
            centre = t["positions"][tri[mixed[0]]].mean(axis=0)
            bad.append("%d triangles mix %s ids, e.g. at %s (ids %s)"
                       % (len(mixed), name, _fmt(centre), c[mixed[0]].tolist()))
    wrong = (surf != 0) & ((part != 0) | (paint != 0))
    lamp_parts = vi.LAMP_PARTS.get(body_class, ())
    if lamp_parts:                      # a forest machine's lamps may be on its rear half
        wrong &= ~(np.isin(part, lamp_parts) & np.isin(surf, list(vi.LAMP_IDS)) & (paint == 0))
    if np.any(wrong):
        bad.append("%d lamp or glass vertices carry a part or paint" % int(wrong.sum()))
    if bad:
        for b in bad:
            R("FAIL", tag, "ids: " + b)
    else:
        R("PASS", tag, "ids: COLOR_0 normalised UNSIGNED_BYTE VEC4, A 255, whole ids, one R, "
                       "G and B per triangle, lamps and glass unpainted body%s"
          % (", the load plain and unpainted" if loaded else ""))
    tp = part[tri[:, 0]]
    ts = surf[tri[:, 0]]
    tpaint = np.all(paint[tri] == 255, axis=1)
    return {"part": part, "surface": surf, "paint": paint, "tpart": tp, "tsurf": ts,
            "tpaint": tpaint, "encoding_ok": not bad}


def _mirror_zone(P, doc):
    """Vertices beyond the body's half width: the mirrors."""
    return np.abs(P[:, 0]) > doc["body"]["width_m"] / 2.0 + vi.GROUND_TOL


def check_box(R, tiers, ids, doc, spec):
    """Check 1: the class box, along z as the class lays it about its
    origin (vehicle_ids.CLASSES: "plan", the plan box's centre; otherwise on
    the centre line with the box's z run fixed, a trailer body's at the
    centre of its axle group, midway between the first and the last axle)."""
    Lb, Wb, Hb = spec["box"]
    z0, z1 = spec["z"]
    mirror, kind = spec["mirror"], spec["origin"]
    lowest_wheel = min((w["centre"][1] for w in doc["wheels"]), default=0.0)
    ref = None
    for level, t in sorted(tiers.items()):
        tag = "LOD%d" % level
        P = t["positions"]
        zone = _mirror_zone(P, doc)
        body = P[~zone]
        lo, hi = P.min(axis=0), P.max(axis=0)
        blo, bhi = body.min(axis=0), body.max(axis=0)
        length, width, height = bhi[2] - blo[2], bhi[0] - blo[0], hi[1]
        reach = float(np.abs(P[:, 0]).max())
        bad = []
        if length > Lb + 1e-4:
            bad.append("length %.4f over the box's %.2f" % (length, Lb))
        if width > Wb + 1e-4:
            bad.append("width %.4f (without mirrors) over the box's %.2f" % (width, Wb))
        if height > Hb + 1e-4:
            bad.append("height %.4f over the box's %.2f" % (height, Hb))
        if mirror is None:
            if reach > Wb / 2.0 + 1e-4 or zone.any():
                bad.append("x reaches %.4f, %d vertices outside the body's width: a %s has no "
                           "mirrors" % (reach, int(zone.sum()), doc["body"]["class"]))
        elif reach > Wb / 2.0 + mirror + 1e-4:
            bad.append("mirrors reach x %.4f, over %.2f + %.2f" % (reach, Wb / 2.0, mirror))
        if zone.any() and mirror is not None:
            Z = P[zone]
            if np.any(Z[:, 1] < lowest_wheel) or np.any(Z[:, 2] < 0.0):
                bad.append("%d vertices outside the body's width are not mirrors (below the "
                           "wheel centres or in the rear half)"
                           % int(np.sum((Z[:, 1] < lowest_wheel) | (Z[:, 2] < 0.0))))
        if abs(lo[1]) > vi.GROUND_TOL:
            bad.append("lowest point y %.4f, not 0" % lo[1])
        cx, cz = (blo[0] + bhi[0]) / 2.0, (blo[2] + bhi[2]) / 2.0
        if kind != "plan":
            if abs(cx) > vi.GROUND_TOL:
                bad.append("origin is off the centre line (the plan box is centred on x %.4f)"
                           % cx)
            if blo[2] < z0 - 1e-4 or bhi[2] > z1 + 1e-4:
                bad.append("z runs from %.4f to %.4f, outside the box's %.2f to %.2f about "
                           "the origin, %s" % (bhi[2], blo[2], z1, z0, ORIGINS[kind]))
            zs = [a["z"] for a in doc["axles"]]
            if kind == "rear_axles" and ref is None and zs and \
                    abs((min(zs) + max(zs)) / 2.0) > vi.GROUND_TOL:
                bad.append("origin is not the centre of the axle group, which is at z %.4f"
                           % ((min(zs) + max(zs)) / 2.0))
        elif abs(cx) > vi.GROUND_TOL or abs(cz) > vi.GROUND_TOL:
            bad.append("origin is not the body's plan centre (centre x %.4f, z %.4f)" % (cx, cz))
        box = (blo[0], bhi[0], blo[2], bhi[2])
        if ref is None:
            ref = box
            if abs(width - doc["body"]["width_m"]) > vi.GROUND_TOL:
                bad.append("body width %.4f is not the sidecar's width_m %s"
                           % (width, doc["body"]["width_m"]))
        elif max(abs(a - b) for a, b in zip(box, ref)) > vi.GROUND_TOL:
            bad.append("plan box x %.3f..%.3f z %.3f..%.3f is not LOD0's" % box)
        if level <= 1 and level in ids:
            for w in doc["wheels"]:
                sel = ids[level]["part"] == w["part"]
                if sel.any() and abs(P[sel, 1].min()) > vi.GROUND_TOL:
                    bad.append("wheel %s's lowest point is y %.4f, not 0"
                               % (w["id"], P[sel, 1].min()))
        if level <= 1 and level in ids and spec["clear"]:
            body0 = P[ids[level]["part"] == vi.PART_BODY]
            if len(body0) and body0[:, 1].min() <= vi.GROUND_TOL:
                bad.append("the body touches the ground (y %.4f): only a %s's wheel parts "
                           "stand on it" % (body0[:, 1].min(), doc["body"]["class"]))
        for b in bad:
            R("FAIL", tag, "box: " + b)
        if not bad:
            R("PASS", tag, "box: %.3f x %.3f x %.3f in the %s box %.2f x %.2f x %.2f; %s "
                           "to x %.3f; on the ground; plan box %s"
              % (length, width, height, doc["body"]["class"], Lb, Wb, Hb,
                 "no mirrors, the body" if mirror is None else "mirrors", reach,
                 "LOD0's" if level else "centred" if kind == "plan" else
                 "z %.3f to %.3f within %.2f to %.2f about %s"
                 % (bhi[2], blo[2], z1, z0, ORIGINS[kind])))


def check_cab_doors(R, t, ids0, doc, body_class):
    """Check 14: on a class whose cab stands inside its plan box
    (vehicle_ids.DOORS_ON_CAB) each side door is on the cab's side: LOD0's
    front side glass (33) on the door's side reaches the cab's half width
    there, and the door's centre lies within DOOR_INSET of it and within the
    glass's length."""
    if body_class not in vi.DOORS_ON_CAB or model_facts._doors(doc, body_class):
        return
    P, tri = t["positions"], t["triangles"]
    glass = P[tri[ids0["tsurf"] == vi.GLASS_GROUP["glass_front_side"]]].reshape(-1, 3)
    bad, shown = [], []
    for d in doc["doors"]:
        sgn = 1.0 if d["side"] == "left" else -1.0
        pane = glass[glass[:, 0] * sgn > 0]
        if not len(pane):
            bad.append("no front side glass (33) on the %s, where a door is" % d["side"])
            continue
        x, z, cab = d["centre"][0] * sgn, d["centre"][2], float((pane[:, 0] * sgn).max())
        z0, z1 = pane[:, 2].min(), pane[:, 2].max()
        if abs(x - cab) > model_facts.DOOR_INSET or not z0 <= z <= z1:
            bad.append("the %s cab door at x %.3f, z %.3f is not on the cab's side, x %.3f "
                       "and z %.3f to %.3f by its side glass"
                       % (d["side"], d["centre"][0], z, sgn * cab, z0, z1))
        shown.append("%s x %.3f (glass to %.3f)" % (d["side"], d["centre"][0], sgn * cab))
    for b in bad:
        R("FAIL", "doors", b)
    if not bad:
        R("PASS", "doors", "cab doors on the cab's side: %s" % ", ".join(shown))


def check_pairs(R, doc):
    """Check 2."""
    bad, n = [], 0
    wheels = doc["wheels"]
    for a in wheels:
        if a["side"] != "left":
            continue
        b = next((w for w in wheels if w["axle"] == a["axle"] and w["side"] == "right"), None)
        n += 1
        if b is None:
            bad.append("wheel %s has no right partner" % a["id"])
            continue
        ca, cb = a["centre"], b["centre"]
        if abs(ca[0] + cb[0]) > vi.MIRROR_TOL or abs(ca[1] - cb[1]) > vi.MIRROR_TOL or \
                abs(ca[2] - cb[2]) > vi.MIRROR_TOL or \
                abs(a["radius_m"] - b["radius_m"]) > vi.MIRROR_TOL or \
                abs(a["width_m"] - b["width_m"]) > vi.MIRROR_TOL:
            bad.append("wheels %s and %s do not mirror in x" % (a["id"], b["id"]))
    lamps = doc["lamps"]
    singles = []
    for i, a in enumerate(lamps):
        if a["side"] == "centre":
            if abs(a["centre"][0]) > vi.MIRROR_TOL or abs(a["facing"][0]) > 1e-3:
                bad.append("centre lamp %s at x %.4f is not on the centre line"
                           % (a["group"], a["centre"][0]))
            continue
        mate = vi.MIRROR_GROUP.get(a["lamp"], a["lamp"])
        other = "right" if a["side"] == "left" else "left"
        cands = [b for b in lamps if b["lamp"] == mate and b["side"] == other
                 and b["position"] == a["position"]]
        ok = [b for b in cands
              if abs(a["centre"][0] + b["centre"][0]) <= vi.MIRROR_TOL
              and all(abs(a["centre"][k] - b["centre"][k]) <= vi.MIRROR_TOL for k in (1, 2))
              and abs(a["facing"][0] + b["facing"][0]) <= 1e-3
              and all(abs(a["facing"][k] - b["facing"][k]) <= 1e-3 for k in (1, 2))
              and abs(a["width_m"] - b["width_m"]) <= vi.MIRROR_TOL
              and abs(a["height_m"] - b["height_m"]) <= vi.MIRROR_TOL]
        if ok:
            n += a["side"] == "left"
        elif not cands and a["lamp"] in vi.SINGLE_OK:
            singles.append("%s %s %s" % (a["group"], a["position"], a["side"]))
        else:
            bad.append("lens %s %s %s at %s has no mirrored %s partner (%s)"
                       % (a["group"], a["position"], a["side"], _fmt(a["centre"]), other,
                          "none of its group and position on the %s" % other if not cands
                          else "nearest at %s" % _fmt(cands[0]["centre"])))
    for b in bad:
        R("FAIL", "pairs", b)
    if not bad:
        R("PASS", "pairs", "%d wheel and lens pairs mirror in x within %.0f mm; centre "
                           "lenses on x = 0%s" % (n, vi.MIRROR_TOL * 1000,
                                                  "; single lenses: %s" % ", ".join(singles)
                                                  if singles else ""))


def check_presence(R, tiers, ids, doc, body_class):
    """Check 4, and the lists against every tier's ids."""
    nw = len(doc["wheels"])
    lamps = {ln["lamp"] for ln in doc["lamps"]}
    glass = {g["id"] for g in doc["glass"]}
    may = vi.allowed_lamps(body_class)
    moving = set(vi.CLASSES[body_class]["joints"])
    for level, t in sorted(tiers.items()):
        tag = "LOD%d" % level
        every = set(ids[level]["tpart"].tolist())
        parts = every - {vi.PART_LOAD}          # the load is check_load's
        surfs = set(ids[level]["tsurf"].tolist()) - {0}
        bad, warn = [], []
        if surfs - lamps - glass:
            bad.append("surface ids no sidecar list names: %s" % sorted(surfs - lamps - glass))
        if {s for s in surfs if s in vi.LAMP_IDS} - may:
            bad.append("lamp ids %s: a %s carries %s only"
                       % (sorted({s for s in surfs if s in vi.LAMP_IDS} - may), body_class,
                          sorted(may)))
        if body_class in vi.GLASS_NONE and any(s in vi.GLASS_IDS for s in surfs):
            bad.append("glass ids %s: a %s has no glass"
                       % (sorted(s for s in surfs if s in vi.GLASS_IDS), body_class))
        if level <= 1:
            for k in sorted(moving - parts):
                bad.append("part %d, the %s, is missing: a %s carries it on LOD0 and LOD1"
                           % (k, vi.MOVING[k]["name"].replace("_", " "), body_class))
            parts -= moving
            if parts != set(range(nw + 1)):
                bad.append("wheel parts %s, not 1..%d" % (sorted(parts - {0}), nw))
            missing = vi.required_lamps(body_class, surfs)
            if missing:
                bad.append("required lamp ids missing: %s" % missing)
            if (lamps | glass) - surfs:
                bad.append("listed ids missing: %s" % sorted((lamps | glass) - surfs))
            lo, hi = vi.WHEEL_SIDES[level]
            for w in doc["wheels"]:
                sel = ids[level]["part"] == w["part"]
                n = wheel_sides(t["positions"][sel], w["centre"], w["radius_m"])
                if not lo <= n <= hi:
                    bad.append("wheel %s has %d sides, not %d to %d" % (w["id"], n, lo, hi))
        elif level == 2:
            if parts != {0}:
                bad.append("%s parts %s: from LOD2 the wheels%s are body (part 0)"
                           % ("wheel or moving" if moving else "wheel", sorted(parts - {0}),
                              " and the moving parts" if moving else ""))
            if lamps - surfs:
                warn.append("lamp ids %s are not kept on flat faces" % sorted(lamps - surfs))
        else:
            if parts != {0} or surfs:
                bad.append("LOD3 carries parts %s and surface ids %s; it has R = 0, G = 0"
                           % (sorted(parts - {0}), sorted(surfs)))
        for b in bad:
            R("FAIL", tag, "presence: " + b)
        for w in warn:
            R("WARN", tag, "presence: " + w)
        if not bad and not warn:
            R("PASS", tag, "presence: parts %s, lamps %s, glass %s"
              % (sorted(every), sorted(s for s in surfs if s < 32),
                 sorted(s for s in surfs if s >= 32)))


def check_wheels(R, tiers, ids, doc):
    """Check 5."""
    for level in (0, 1):
        if level not in tiers:
            continue
        P, part = tiers[level]["positions"], ids[level]["part"]
        bad = []
        for w in doc["wheels"]:
            c, r, hw = np.asarray(w["centre"]), w["radius_m"], w["width_m"] / 2.0
            d = P - c
            rad, ax = np.hypot(d[:, 1], d[:, 2]), np.abs(d[:, 0])
            mine = part == w["part"]
            out = mine & ((rad > r + vi.CYLINDER_TOL) | (ax > hw + vi.CYLINDER_TOL))
            if out.any():
                k = np.flatnonzero(out)[0]
                bad.append("%d vertices of wheel %s lie outside its cylinder, e.g. %s "
                           "(radius %.4f, offset %.4f)"
                           % (int(out.sum()), w["id"], _fmt(P[k]), rad[k], ax[k]))
            intr = ((part == 0) | (part > vi.MAX_WHEELS)) & (rad < r - vi.GROUND_TOL) \
                & (ax < hw - vi.GROUND_TOL)
            if intr.any():
                k = np.flatnonzero(intr)[0]
                bad.append("%d body vertices lie inside wheel %s's cylinder, e.g. %s"
                           % (int(intr.sum()), w["id"], _fmt(P[k])))
        for b in bad:
            R("FAIL", "LOD%d" % level, "wheels: " + b)
        if not bad:
            R("PASS", "LOD%d" % level, "wheels: every wheel vertex inside its sidecar cylinder "
                                       "(+%.0f mm), no body vertex inside one"
              % (vi.CYLINDER_TOL * 1000))


def check_steer(R, tiers, ids, doc):
    """Check 6: every steering wheel turned as far as its class turns either
    way (vehicle_ids.CLASSES, steer_deg), and every wheel
    straight ahead (the arch clears the spinning wheel), keeps CLEARANCE
    from every body triangle (the load's and a loader's moving parts' too).
    The wheel is sampled at its
    vertices and at three points inside each of its edges. Where nothing
    steers (a trailer, a wheel loader, whose bend is check_joints') only
    straight ahead is checked."""
    steers = any(w["steer"] for w in doc["wheels"])
    most = vi.CLASSES[doc["body"]["class"]]["steer_deg"]
    for level in (0, 1):
        if level not in tiers:
            continue
        t = tiers[level]
        P, tri = t["positions"], t["triangles"]
        tp = ids[level]["tpart"]
        body = P[tri[(tp == 0) | (tp > vi.MAX_WHEELS)]]
        worst, bad = [], []
        for w in doc["wheels"]:
            wt = tri[tp == w["part"]]
            if not len(wt):
                continue
            pts = edge_samples(P, wt)
            angles = (0.0, most, -most) if w["steer"] else (0.0,)
            reach = math.hypot(w["radius_m"], w["width_m"] / 2.0) + vi.CLEARANCE + 0.05
            c = np.asarray(w["centre"])
            near = body[np.any(np.linalg.norm(body - c, axis=2) < reach, axis=1)
                        | (np.linalg.norm(body.mean(axis=1) - c, axis=1) < reach)]
            for a in angles:
                q = vi.steer(pts, c, a)
                d, k = closest_distance(q, near)
                i = int(np.argmin(d))
                worst.append((float(d[i]), w["id"], a))
                if d[i] < vi.CLEARANCE:
                    bad.append("wheel %s turned %+.0f deg comes %.1f mm from the body at %s "
                               "(%d sample points under %.0f mm)"
                               % (w["id"], a, d[i] * 1000, _fmt(q[i]),
                                  int(np.sum(d < vi.CLEARANCE)), vi.CLEARANCE * 1000))
        for b in bad:
            R("FAIL", "LOD%d" % level, "steer: " + b)
        if not bad and worst and not steers:
            d, wid, a = min(worst)
            R("PASS", "LOD%d" % level, "steer: nothing steers on a %s; wheels straight keep "
                                       "%.1f mm or more from the body (nearest: %s)"
              % (doc["body"]["class"], d * 1000, wid))
        elif not bad and worst:
            d, wid, a = min(worst)
            R("PASS", "LOD%d" % level, "steer: wheels straight and steering wheels at +-%.0f "
                                       "deg keep %.1f mm or more from the body (nearest: %s at "
                                       "%+.0f deg)" % (most, d * 1000, wid, a))


def check_load(R, tiers, ids, doc, body_class):
    """Check 11, on a class that carries a load (R 9 on another class is
    check_ids's): the load on every tier, LOD2 and LOD3 included, its top at
    most LOAD_TOP, closed on its own; and the vehicle whole without it: the
    tier's other triangles a closed shell with no open edge (closed under
    the logs), and nothing of the load left behind, taken as no point of
    them (vertices, edge points, face centres) inside the sidecar's cargo
    space, the space between the stanchions, less CARGO_INSET a side."""
    if not vi.CLASSES[body_class]["load"]:
        return
    cargo = doc["cargo"] if isinstance(doc["cargo"], dict) else None
    for level, t in sorted(tiers.items()):
        tag = "LOD%d" % level
        P, tri = t["positions"], t["triangles"]
        load = ids[level]["tpart"] == vi.PART_LOAD
        if not load.any():
            R("FAIL", tag, "load: no load (R %d) on this tier: a %s carries it on every tier, "
                           "LOD2 and LOD3 included" % (vi.PART_LOAD, body_class))
            continue
        bad = []
        top = float(P[tri[load]][..., 1].max())
        if top > vi.LOAD_TOP + 1e-4:
            bad.append("the load's top is at %.4f m, over %.2f" % (top, vi.LOAD_TOP))
        n, at = open_edges(P, tri[load])
        if n:
            bad.append("the load is not closed on its own: %d open edges, e.g. at %s"
                       % (n, _fmt(at)))
        rest = tri[~load]
        n, at = open_edges(P, rest)
        if n:
            bad.append("without its load the tier is not a closed shell: %d open edges, e.g. "
                       "at %s (the vehicle is whole without the load, closed under the logs)"
                       % (n, _fmt(at)))
        if cargo is not None and len(rest):
            pts = np.concatenate([edge_samples(P, rest), P[rest].mean(axis=1)])
            lo = np.asarray(cargo["min"]) + CARGO_INSET
            hi = np.asarray(cargo["max"]) - CARGO_INSET
            inside = np.all((pts > lo) & (pts < hi), axis=1)
            if inside.any():
                bad.append("%d points of the vehicle without its load lie inside the cargo "
                           "space the load fills, e.g. at %s: something of the load is left "
                           "behind (or cargo is not the space between the stanchions)"
                           % (int(inside.sum()), _fmt(pts[np.flatnonzero(inside)[0]])))
        for b in bad:
            R("FAIL", tag, "load: " + b)
        if not bad:
            R("PASS", tag, "load: R %d on %d triangles, closed on its own, top %.3f m (at most "
                           "%.2f); without it a closed shell of %d triangles%s"
              % (vi.PART_LOAD, int(load.sum()), top, vi.LOAD_TOP, len(rest),
                 ", nothing in the cargo space" if cargo is not None else ""))


def _steps(lo, hi, step):
    """The angles from *lo* to *hi* at every multiple of *step*, both limits
    and 0 among them."""
    k = np.arange(math.ceil(lo / step - 1e-9), math.floor(hi / step + 1e-9) + 1)
    return sorted({float(lo), 0.0, float(hi)} | {float(a) for a in k * step})


def _submesh(P, tri, keep):
    """The triangles *keep* of a mesh with only the points they use."""
    used, inv = np.unique(tri[keep], return_inverse=True)
    return P[used], inv.reshape(-1, 3), used


def check_joints(R, tiers, ids, doc, body_class):
    """Check 13, on a class with moving parts (their joints' entries are the
    sidecar check's, model_facts._joints; the parts there or missing
    check_presence's): on LOD0 and LOD1 each moving part is closed on its
    own and so is the body without them, so that no pose opens a hole; and
    in every pose CLEARANCE is kept, measured exactly (mesh_gap):

      bend   the front frame and all that moves with it, the arms and the
             bucket as exported, against the body and the wheels it does
             not carry, through its joint's range in JOINT_STEP steps
      lift   the arms (JOINT_STEP) and at each pose the bucket (BUCKET_STEP)
             through their ranges: both against the body with the loader
             straight and bent to its limits, the arms against the carried
             wheels, the bucket against those and the front frame

    Two parts that a joint joins, the arms with the frame and the bucket
    with the arms, may touch. A forest machine's poses are _sweep_forest()'s."""
    want = vi.CLASSES[body_class]["joints"]
    if not want:
        return
    broken = model_facts._joints(doc, body_class)
    for level in (0, 1):
        if level not in tiers:
            continue
        tag, t = "LOD%d" % level, tiers[level]
        P, tri, tp = t["positions"], t["triangles"], ids[level]["tpart"]
        have = [k for k in want if np.any(tp == k)]
        bad = []
        for k in [vi.PART_BODY] + have:
            n, at = open_edges(P, tri[tp == k])
            if n:
                bad.append("%s is not closed on its own: %d open edges, e.g. at %s"
                           % ("the body behind the moving parts" if k == vi.PART_BODY else
                              "part %d, the %s," % (k, vi.MOVING[k]["name"].replace("_", " ")),
                              n, _fmt(at)))
        for b in bad:
            R("FAIL", tag, "joints: " + b)
        if not bad:
            R("PASS", tag, "joints: the body and parts %s each closed on their own" % have)
        if broken or set(have) != set(want):
            R("SKIP", tag, "joints: not moved: %s" % (
                "the sidecar's joints are wrong" if broken else "a moving part is missing"))
            continue
        if all(vi.MOVING[k]["kind"] == "slide" for k in want):
            _sweep_slides(R, tag, P, tri, tp, doc["joints"])
        elif vi.bend_part(body_class) == vi.PART_REAR:
            _sweep_forest(R, tag, P, tri, tp, doc["joints"])
        else:
            _sweep_joints(R, tag, P, tri, tp, doc["joints"])


def _sweep_slides(R, tag, P, tri, tp, joints):
    """A forklift's lift on one tier: the inner mast and the fork carriage at
    every pair of heights in SLIDE_STEP steps, both CLEARANCE from the body
    (the fixed mast and the overhead guard in it) and the wheels, measured
    exactly. The two may touch each other: the carriage runs in the mast."""
    by = {j["part"]: j for j in joints}
    mast, fork = sorted(by)
    keep = np.isin(tp, (mast, fork))
    rest, rest_t, _ = _submesh(P, tri, ~keep)
    best, n = (np.inf, None, None, None), 0
    for part in (mast, fork):
        pts, t, used = _submesh(P, tri, tp == part)
        of = np.full(len(pts), part)
        for a in _steps(0.0, by[mast]["max_m"], vi.SLIDE_STEP):
            for b in _steps(0.0, by[fork]["max_m"], vi.SLIDE_STEP) if part == fork else (0.0,):
                n += 1
                if best[0] <= 0.0:
                    continue
                d, at = mesh_gap(vi.pose(pts, of, joints, {mast: a, fork: b}), t, rest, rest_t,
                                 near=min(TRAIN_NEAR, best[0]))
                if d < best[0]:
                    best = (d, at, (a, b), part)
    d, at, pose, part = best
    if at is None:
        R("PASS", tag, "joints: lifted %.2f + %.2f m: more than %.0f mm from the body in %d "
                       "poses" % (by[mast]["max_m"], by[fork]["max_m"], TRAIN_NEAR * 1000, n))
        return
    R("PASS" if d >= vi.CLEARANCE else "FAIL", tag,
      "joints: lifted %.2f + %.2f m: nearest %.1f mm, at %s, the %s to the body with the mast "
      "at %.2f and the carriage at %.2f m (%d poses); %.0f mm wanted"
      % (by[mast]["max_m"], by[fork]["max_m"], d * 1000, _fmt(at), vi.MOVING[part]["name"],
         pose[0], pose[1], n, vi.CLEARANCE * 1000))


def _sweeper(R, tag, P, tri, tp, joints):
    """(limits, sweep) for the poses of one tier: limits(part, step) is a
    joint's angles; sweep(what, poses) reports the smallest exact gap over
    *poses*, each (angles, the parts that are measured, the parts they are
    measured against)."""
    by = {j["part"]: j for j in joints}
    mesh = {}

    def group(parts, angles):
        key = tuple(parts)
        if key not in mesh:
            keep = np.isin(tp, key)
            pts, t, _used = _submesh(P, tri, keep)
            of = np.zeros(len(P), int)
            of[tri[keep]] = tp[keep][:, None]
            mesh[key] = (pts, t, of[np.unique(tri[keep])])
        pts, t, of = mesh[key]
        return vi.pose(pts, of, joints, angles), t

    def limits(k, step):
        return _steps(by[k]["min_deg"], by[k]["max_deg"], step)

    def sweep(what, poses):
        best = (np.inf, None, None, None)
        n = len(poses)
        for angles, movers, others in poses:
            if best[0] <= 0.0:
                break
            # only a gap under the smallest so far matters
            d, at = mesh_gap(*group(movers, angles), *group(others, angles),
                             near=min(TRAIN_NEAR, best[0]))
            if d < best[0]:
                best = (d, at, angles, (movers, others))
        d, at, angles, pair = best
        if at is None:
            R("PASS", tag, "joints: %s: more than %.0f mm clear in %d poses"
              % (what, TRAIN_NEAR * 1000, n))
            return
        R("PASS" if d >= vi.CLEARANCE else "FAIL", tag,
          "joints: %s: nearest %.1f mm, at %s with %s, parts %s to %s (%d poses); %.0f mm "
          "wanted" % (what, d * 1000, _fmt(at),
                      ", ".join("%s %+.0f deg" % (vi.MOVING[k]["name"].replace("_", " "), a)
                                for k, a in sorted(angles.items())) or "every joint at 0",
                      pair[0], pair[1], n, vi.CLEARANCE * 1000))
    return limits, sweep


def _sweep_forest(R, tag, P, tri, tp, joints):
    """A forest machine's poses on one tier: the rear half with all that
    moves with it (the wheels and the load it carries, and every part whose
    joint is on it: a forwarder's crane) bent through its joint's range in
    JOINT_STEP steps against all that stays (the body, the front wheels, a
    harvester's crane as exported); and the crane in the exported pose
    alone, each part CLEARANCE from everything but the part it stands on and
    the part that stands on it, and clear of the ground."""
    by = {j["part"]: j for j in joints}
    bend = vi.PART_REAR
    limits, sweep = _sweeper(R, tag, P, tri, tp, joints)

    def on_bend(k):
        while k in by:
            if k == bend:
                return True
            k = by[k]["parent"]
        return False
    moves = sorted({k for k in by if on_bend(k)} | set(by[bend]["carries"]))
    every = np.unique(tp).tolist()
    rest = [k for k in every if k not in moves]
    sweep("bent %+.0f to %+.0f deg in %g deg steps, the rear half and what it carries from the "
          "front half" % (by[bend]["min_deg"], by[bend]["max_deg"], vi.JOINT_STEP),
          [({bend: a}, moves, rest) for a in limits(bend, vi.JOINT_STEP)])
    crane = [k for k in sorted(by) if k != bend]
    sweep("the crane as exported, each part from all but the parts its joints join it to",
          [({}, [k], [p for p in every if p != k and p != by[k]["parent"]
                      and by.get(p, {}).get("parent") != k]) for k in crane])
    low = float(P[tri[np.isin(tp, crane)]][..., 1].min())
    R("PASS" if low >= vi.CLEARANCE else "FAIL", tag,
      "joints: the crane's lowest point is %.3f m over the ground: the head hangs clear of it"
      % low)


def _sweep_joints(R, tag, P, tri, tp, joints):
    """The poses of check_joints() on one tier."""
    by = {j["part"]: j for j in joints}
    bend, (arms, bucket) = vi.PART_BEND, [k for k in sorted(by) if k != vi.PART_BEND]
    carried = list(by[bend]["carries"])
    moves = set(by) | set(carried)
    rest = [k for k in np.unique(tp).tolist() if k not in moves]
    limits, sweep = _sweeper(R, tag, P, tri, tp, joints)
    sweep("bent %+.0f to %+.0f deg in %g deg steps, the front frame and what it carries from "
          "the body" % (by[bend]["min_deg"], by[bend]["max_deg"], vi.JOINT_STEP),
          [({bend: a}, sorted(moves), rest) for a in limits(bend, vi.JOINT_STEP)])
    lift = [(a, b) for a in limits(arms, vi.JOINT_STEP) for b in limits(bucket, BUCKET_STEP)]
    sweep("arms %+.0f to %+.0f and bucket %+.0f to %+.0f deg, from the body, straight and bent"
          % (by[arms]["min_deg"], by[arms]["max_deg"], by[bucket]["min_deg"],
             by[bucket]["max_deg"]),
          [({bend: c, arms: a, bucket: b}, [arms, bucket], rest) for a, b in lift
           for c in (by[bend]["min_deg"], 0.0, by[bend]["max_deg"])])
    sweep("the same, the bucket from the front frame and its wheels, the arms from the wheels",
          [({arms: a, bucket: b}, [bucket], [bend] + carried) for a, b in lift]
          + [({arms: a}, [arms], carried) for a in limits(arms, vi.JOINT_STEP)])


def check_coupling(R, doc, body_class):
    """Check 12: a coupled unit's coupling points are the class's, exactly
    (the sidecar check reports a wrong or missing one, and a coupling on any
    other class)."""
    want = vi.COUPLING.get(body_class)
    if want is None or model_facts._coupling(doc["coupling"], body_class):
        return
    R("PASS", "coupling", "%s: the %s's exact points"
      % (", ".join("%s %s" % (k, doc["coupling"][k]) for k in doc["coupling"]), body_class))


def check_lamps(R, tiers, ids, doc):
    """Check 7, geometry: each lamp face inside the nearest lens rectangle of
    its id (LOD0..LOD2), and no lens without a face (LOD0, LOD1)."""
    lenses = doc["lamps"]
    geo = []
    for ln in lenses:
        u, v = vi.lens_axes(ln["facing"])
        geo.append((np.asarray(ln["centre"]), u, v, np.asarray(ln["facing"])))
    for level in (0, 1, 2):
        if level not in tiers:
            continue
        t, tag = tiers[level], "LOD%d" % level
        P, tri, ts = t["positions"], t["triangles"], ids[level]["tsurf"]
        hits = np.zeros(len(lenses), int)
        bad = []
        lamp_tris = np.flatnonzero((ts >= 1) & (ts <= LAST_LAMP))
        for k in lamp_tris:
            lid = int(ts[k])
            cand = [i for i, ln in enumerate(lenses) if ln["lamp"] == lid]
            pts = P[tri[k]]
            if not cand:
                bad.append("a face of lamp %d at %s has no lens entry"
                           % (lid, _fmt(pts.mean(axis=0))))
                continue
            i = min(cand, key=lambda i: np.linalg.norm(pts.mean(axis=0) - geo[i][0]))
            c, u, v, f = geo[i]
            d = pts - c
            ln = lenses[i]
            if np.any(np.abs(d @ u) > ln["width_m"] / 2 + LENS_TOL) or \
                    np.any(np.abs(d @ v) > ln["height_m"] / 2 + LENS_TOL) or \
                    np.any(np.abs(d @ f) > LENS_DEPTH):
                bad.append("a face of lamp %d (%s) at %s lies outside the nearest lens "
                           "rectangle, %s %s at %s (%.3f x %.3f)"
                           % (lid, ln["group"], _fmt(pts.mean(axis=0)), ln["side"],
                              ln["position"], _fmt(c), ln["width_m"], ln["height_m"]))
                continue
            hits[i] += 1
        if level <= 1:
            for i in np.flatnonzero(hits == 0):
                ln = lenses[i]
                bad.append("lens entry %s %s %s at %s has no face"
                           % (ln["group"], ln["side"], ln["position"], _fmt(ln["centre"])))
        shown = bad[:12] + (["... and %d more" % (len(bad) - 12)] if len(bad) > 12 else [])
        for b in shown:
            R("FAIL", tag, "lamps: " + b)
        if not bad:
            R("PASS", tag, "lamps: %d lamp faces inside their lens rectangles%s"
              % (len(lamp_tris), ", every lens has a face" if level <= 1 else ""))


def check_texels(R, asset, adir, tiers, ids, doc, spec, body_class):
    """Checks 7 (lit lenses), 8 and 9, and the glass band."""
    try:
        import PIL  # noqa: F401
    except ImportError:
        R("FAIL", "tex", "Pillow unavailable: the vehicle texel checks cannot run")
        return
    edir = os.path.join(adir, "export")
    emit = _png(os.path.join(edir, "%s_emission.png" % asset))
    size = emit.shape[0]
    gpath = os.path.join(adir, vi.GLASS_TEXELS)
    if not os.path.isfile(gpath):
        R("FAIL", "glass", "%s is missing: the texture generator records the glass texels "
                           "there (vehicle_ids.save_glass_texels)" % vi.GLASS_TEXELS)
        return
    glass = vi.load_glass_texels(gpath).ravel()
    if glass.size != size * size:
        R("FAIL", "glass", "%s is not the atlas's size %d" % (vi.GLASS_TEXELS, size))
        return
    if size != spec["texture"]:
        R("FAIL", "tex", "atlas %d, not the class's %d" % (size, spec["texture"]))
    lit = emit.reshape(-1, 3).max(axis=1) > BLACK
    if body_class in vi.GLASS_NONE:
        R("FAIL" if glass.any() else "PASS", "glass",
          "%s marks %d glass texels: a %s has no glass"
          % (vi.GLASS_TEXELS, int(glass.sum()), body_class))
    elif not glass.any():
        R("FAIL", "glass", "%s marks no glass texels" % vi.GLASS_TEXELS)
    elif np.any(glass & ~lit):
        R("FAIL", "glass", "%d glass texels are black in the emission: the lit cabin "
                           "covers every glass texel" % int(np.sum(glass & ~lit)))
    else:
        R("PASS", "glass", "%d glass texels recorded, every one lit in the emission"
          % int(glass.sum()))

    sets = {lv: texel_sets(t["uv"], t["triangles"], size) for lv, t in tiers.items()}
    lamp_texels = np.zeros(size * size, bool)
    for lv in (0, 1):
        if lv not in tiers:
            continue
        ts = ids[lv]["tsurf"]
        for k in np.flatnonzero((ts >= 1) & (ts <= LAST_LAMP)):
            lamp_texels[sets[lv][k]] = True
    grid = lamp_texels.reshape(size, size)
    grow = grid.copy()
    grow[1:] |= grid[:-1]
    grow[:-1] |= grid[1:]
    grow[:, 1:] |= grid[:, :-1]
    grow[:, :-1] |= grid[:, 1:]
    lamp_texels = grow.ravel()
    check_lens_colours(R, tiers[0], ids[0], sets[0], emit.reshape(-1, 3), doc)

    for lv, t in sorted(tiers.items()):
        tag = "LOD%d" % lv
        ts = ids[lv]["tsurf"]
        cen = t["positions"][t["triangles"]].mean(axis=1)
        dark_lens, glass_off, glass_dark, unmarked, glow = [], [], [], [], []
        for k, s in enumerate(sets[lv]):
            g = int(ts[k])
            if 1 <= g <= LAST_LAMP:
                if np.any(~lit[s]):
                    dark_lens.append((g, cen[k]))
            elif g >= 32:
                if np.any(~glass[s]):
                    glass_off.append((g, cen[k], int(np.sum(~glass[s]))))
                if np.any(~lit[s]):
                    glass_dark.append((g, cen[k]))
            else:
                if lv <= 1 and np.any(glass[s]):
                    unmarked.append((cen[k], int(np.sum(glass[s]))))
                stray = lit[s] & ~glass[s] & ~lamp_texels[s]
                if np.any(stray):
                    glow.append((cen[k], int(stray.sum())))
        for what, rows, fmt in (
                ("lamps", dark_lens, lambda r: "a face of lamp %d at %s samples black emission "
                                               "texels" % (r[0], _fmt(r[1]))),
                ("glass", glass_off, lambda r: "a glass face (%d) at %s samples %d non-glass "
                                               "texels" % (r[0], _fmt(r[1]), r[2])),
                ("glass", glass_dark, lambda r: "a glass face (%d) at %s samples black emission"
                                                % (r[0], _fmt(r[1]))),
                ("glass", unmarked, lambda r: "a face without a glass id at %s samples %d glass "
                                              "texels" % (_fmt(r[0]), r[1])),
                ("emission", glow, lambda r: "a plain face at %s samples %d lit emission "
                                             "texels that are neither lamp nor glass"
                                             % (_fmt(r[0]), r[1]))):
            for r in rows[:6]:
                R("FAIL", tag, "%s: %s" % (what, fmt(r)))
            if len(rows) > 6:
                R("FAIL", tag, "%s: ... and %d more faces" % (what, len(rows) - 6))
        if not (dark_lens or glass_off or glass_dark or unmarked or glow):
            R("PASS", tag, "texels: lenses lit, glass faces on glass texels and lit%s, "
                           "plain faces dark in the emission"
              % (", no unmarked glass" if lv <= 1 else ""))

    orm = _png(os.path.join(edir, "%s_orm.png" % asset)).reshape(-1, 3)
    rough = orm[glass, 1].mean() / 255.0 if glass.any() else 0.0
    metal = orm[glass, 2].mean() / 255.0 if glass.any() else 0.0
    for v in doc["variants"]:
        alb = _png(os.path.join(edir, v["albedo"]["file"])).reshape(-1, 3).astype(float)
        name = v["albedo"]["file"]
        if glass.any():
            mean = alb[glass].mean()
            ok = GLASS_SRGB[0] <= mean <= GLASS_SRGB[1] and \
                GLASS_ROUGH[0] <= rough <= GLASS_ROUGH[1] and metal < 0.02
            R("PASS" if ok else "FAIL", "glass",
              "%s: glass sRGB %.0f (band %.0f-%.0f), roughness %.3f, metallic %.2f"
              % (name, mean, GLASS_SRGB[0], GLASS_SRGB[1], rough, metal))
        if not v["paint"]:
            R("PASS", "paint", "%s: a full-colour livery (paint false), not held to neutral"
              % name)
            continue
        chroma, faces, bad = [], 0, []
        field, means = {}, {}
        for lv, t in sorted(tiers.items()):
            P, tri = t["positions"], t["triangles"]
            cen = P[tri].mean(axis=1)
            area = 0.5 * np.linalg.norm(np.cross(P[tri[:, 1]] - P[tri[:, 0]],
                                                 P[tri[:, 2]] - P[tri[:, 0]]), axis=1)
            vals, wts = [], []
            for k in np.flatnonzero(ids[lv]["tpaint"]):
                px = alb[sets[lv][k]]
                ch = float((px.max(axis=1) - px.min(axis=1)).mean())
                faces += 1
                chroma.append(ch)
                if ch > NEUTRAL_CHROMA:
                    bad.append((lv, cen[k], ch))
                grey = _srgb_to_linear(px).mean(axis=1)        # per texel, linear
                vals.append(grey)
                wts.append(np.full(len(grey), area[k] / len(grey)))
            if vals and sum(float(w.sum()) for w in wts) > 0:
                vals, wts = np.concatenate(vals), np.concatenate(wts)
                means[lv] = float(np.sum(vals * wts) / np.sum(wts))
                field[lv] = _weighted_median(vals, wts)
        for lv, c, ch in bad[:6]:
            R("FAIL", "paint", "%s LOD%d: a painted face at %s has mean chroma %.1f (over %.0f): "
                               "painted panels are neutral grey" % (name, lv, _fmt(c), ch,
                                                                    NEUTRAL_CHROMA))
        if len(bad) > 6:
            R("FAIL", "paint", "... and %d more painted faces" % (len(bad) - 6))
        if not faces:
            R("WARN", "paint", "no painted faces (B = 1) on any tier")
            continue
        if not bad:
            R("PASS", "paint", "%s: %d painted faces neutral (mean chroma %.1f)"
              % (name, faces, float(np.mean(chroma))))
        check_paint_level(R, name, field, means, tiers)


def nearest_lens(lenses, lamp, point):
    """Index of the lens entry of id *lamp* nearest *point*, or None."""
    cand = [i for i, ln in enumerate(lenses) if ln["lamp"] == lamp]
    if not cand:
        return None
    return min(cand, key=lambda i: np.linalg.norm(np.asarray(point) - lenses[i]["centre"]))


def check_lens_colours(R, t, ids0, sets0, emit, doc):
    """Check 7, colour: each lens's stated colour is one its group allows
    (vehicle_ids.lens_colours) and the commonest lit colour among the
    emission texels its LOD0 faces sample (vehicle_ids.lit_colour)."""
    lenses, cls = doc["lamps"], doc["body"]["class"]
    P, tri, ts = t["positions"], t["triangles"], ids0["tsurf"]
    texels = [[] for _ in lenses]
    for k in np.flatnonzero((ts >= 1) & (ts <= LAST_LAMP)):
        i = nearest_lens(lenses, int(ts[k]), P[tri[k]].mean(axis=0))
        if i is not None:
            texels[i].append(sets0[k])
    bad, counts, unstated = [], {}, 0
    for i, ln in enumerate(lenses):
        stated = ln.get("colour")
        where = "%s %s %s at %s" % (ln["group"], ln["position"], ln["side"], _fmt(ln["centre"]))
        if stated is None:
            unstated += 1
            continue
        if stated not in vi.lens_colours(ln["lamp"], cls):
            bad.append("lens %s states colour %r, not one of %s"
                       % (where, stated, list(vi.lens_colours(ln["lamp"], cls))))
            continue
        if not texels[i]:
            continue                      # check_lamps reports a lens without a face
        lit, share = vi.lit_colour(emit[np.unique(np.concatenate(texels[i]))], BLACK)
        if lit != stated:
            bad.append("lens %s states %s, its emission texels are %s (%.0f%% of the lit ones)"
                       % (where, stated, lit or "black", 100 * share))
            continue
        counts[stated] = counts.get(stated, 0) + 1
    if unstated:
        bad.insert(0, "%d of %d lens entries state no colour, so they cannot be checked against "
                      "the emission" % (unstated, len(lenses)))
    for b in bad[:12]:
        R("FAIL", "lamps", "colour: " + b)
    if len(bad) > 12:
        R("FAIL", "lamps", "colour: ... and %d more lenses" % (len(bad) - 12))
    if not bad:
        R("PASS", "lamps", "colour: every lens's stated colour allowed for its group and "
                           "matching its LOD0 emission texels (%s)"
          % ", ".join("%d %s" % (counts[c], c) for c in vi.LENS_COLOURS if c in counts))


def _weighted_median(vals, wts):
    order = np.argsort(vals)
    cum = np.cumsum(wts[order])
    return float(vals[order][np.searchsorted(cum, cum[-1] / 2.0)])


def check_paint_level(R, name, field, means, tiers):
    """Check 9, the paint level, on one paint-true albedo *name*.

    The consumer multiplies the painted panels by the paint colour, so what
    must sit near 0.75 linear is the panel field: on LOD0 and LOD1, the
    area-weighted median of the painted faces' texels (each face's area
    shared among the texels it samples), which panel gaps, trim lines and
    light wear inside a painted face do not move. FAIL outside PAINT_LEVEL.
    And the same paint must not change brightness at a tier switch: every
    tier's plain area-weighted mean over its painted faces' texels lies
    within PAINT_TIER_SPREAD of LOD0's (FAIL otherwise)."""
    def fmt(d):
        return ", ".join("LOD%d %.3f" % (lv, d[lv]) for lv in sorted(d))
    bad = [lv for lv in PAINT_FIELD_TIERS if lv in tiers
           and not (lv in field and PAINT_LEVEL[0] <= field[lv] <= PAINT_LEVEL[1])]
    shown = {lv: field[lv] for lv in PAINT_FIELD_TIERS if lv in field}
    R("FAIL" if bad else "PASS", "paint",
      "%s: panel field (area-weighted median of the painted texels) %s linear, band "
      "%.2f-%.2f, about 0.75 wanted%s"
      % (name, fmt(shown) or "none", PAINT_LEVEL[0], PAINT_LEVEL[1],
         "; outside or without painted faces: %s" % ", ".join("LOD%d" % lv for lv in bad)
         if bad else ""))
    if 0 not in means:
        R("FAIL", "paint", "%s: LOD0 has no painted faces to compare the tiers with" % name)
        return
    ref = means[0]
    off = []
    parts = []
    for lv in sorted(tiers):
        if lv not in means:
            off.append("LOD%d has no painted faces" % lv)
            continue
        d = (means[lv] - ref) / ref
        parts.append("LOD%d %.3f%s" % (lv, means[lv], " (%+.1f%%)" % (100 * d) if lv else ""))
        if abs(d) > PAINT_TIER_SPREAD:
            off.append("LOD%d %+.1f%%" % (lv, 100 * d))
    R("FAIL" if off else "PASS", "paint",
      "%s: painted mean (area-weighted, all texels) %s linear; every tier within %.0f%% of "
      "LOD0's%s" % (name, ", ".join(parts), 100 * PAINT_TIER_SPREAD,
                    ": NOT %s" % ", ".join(off) if off else ""))


# ================================================================ train
def place(points, eye, tow, angle_deg):
    """*points* of a follower, in its own frame, coupled to a leader: turned
    *angle_deg* about the vertical through its *eye* (positive: its nose
    toward +X) and moved so the eye is on *tow*, a point in the leader's
    frame, which is the frame of the result."""
    return vi.steer(points, eye, angle_deg) + (np.asarray(tow, float) - np.asarray(eye, float))


def mesh_cross(Pa, Ta, Pb, Tb):
    """A point where an edge of mesh a passes through a triangle of mesh b,
    exactly, or None. (Moeller and Trumbore's test, bounds first.)"""
    e = np.unique(np.sort(np.concatenate([Ta[:, [0, 1]], Ta[:, [1, 2]], Ta[:, [2, 0]]]),
                          axis=1), axis=0)
    p, q = Pa[e[:, 0]], Pa[e[:, 1]]
    lo, hi = np.minimum(p, q), np.maximum(p, q)
    tris = Pb[Tb]
    tlo, thi = tris.min(axis=1), tris.max(axis=1)
    step = max(1, 4000000 // max(1, len(tris)))
    for s in range(0, len(e), step):
        near = np.ones((len(lo[s:s + step]), len(tris)), bool)
        for k in range(3):
            near &= lo[s:s + step, None, k] <= thi[None, :, k]
            near &= hi[s:s + step, None, k] >= tlo[None, :, k]
        i, j = np.nonzero(near)
        if not len(i):
            continue
        a, d = p[s + i], q[s + i] - p[s + i]
        v0, e1, e2 = tris[j, 0], tris[j, 1] - tris[j, 0], tris[j, 2] - tris[j, 0]
        h = np.cross(d, e2)
        det = np.einsum("ij,ij->i", e1, h)
        with np.errstate(divide="ignore", invalid="ignore"):
            f = np.where(np.abs(det) > 1e-14, 1.0 / det, np.nan)
            w = a - v0
            u = f * np.einsum("ij,ij->i", w, h)
            g = np.cross(w, e1)
            v = f * np.einsum("ij,ij->i", d, g)
            t = f * np.einsum("ij,ij->i", e2, g)
            hit = np.flatnonzero((u >= 0) & (v >= 0) & (u + v <= 1) & (t >= 0) & (t <= 1))
        if len(hit):
            return a[hit[0]] + d[hit[0]] * t[hit[0]]
    return None


def mesh_gap(Pa, Ta, Pb, Tb, near=TRAIN_NEAR, k=7):
    """The smallest distance between two triangle meshes that are no more
    than *near* apart, and a point where it is found: each mesh's vertices
    and *k* points inside each edge against the other's triangles, exactly
    (closest_distance), over the part of both inside their overlapping
    bounds grown by *near*; 0 where they pass through each other
    (mesh_cross). (inf, None) where they are farther apart."""
    best, where = np.inf, None
    lo = np.maximum(Pa.min(axis=0), Pb.min(axis=0)) - near
    hi = np.minimum(Pa.max(axis=0), Pb.max(axis=0)) + near
    if np.any(lo > hi):
        return best, where

    def within(P, T):
        A = P[T]
        return T[np.all(A.max(axis=1) >= lo, axis=1) & np.all(A.min(axis=1) <= hi, axis=1)]
    Ta, Tb = within(Pa, Ta), within(Pb, Tb)
    if not len(Ta) or not len(Tb):
        return best, where
    for P1, T1, P2, T2 in ((Pa, Ta, Pb, Tb), (Pb, Tb, Pa, Ta)):
        at = mesh_cross(P1, T1, P2, T2)
        if at is not None:
            return 0.0, at
    for P1, T1, P2, T2 in ((Pa, Ta, Pb, Tb), (Pb, Tb, Pa, Ta)):
        pts = edge_samples(P1, T1, k)
        pts = pts[np.all((pts >= lo) & (pts <= hi), axis=1)]
        tris = P2[T2]
        step = max(1, 2000000 // len(tris))
        for s in range(0, len(pts), step):
            d, _ = closest_distance(pts[s:s + step], tris)
            i = int(np.argmin(d))
            if d[i] < best:
                best, where = float(d[i]), pts[s + i]
    return best, where


def load_units(dirs):
    """The units of one train among asset folders *dirs*: {class: unit}, a
    unit its "dir", "name", sidecar "doc" and LOD0 "tier"; and what is
    missing, as text: a folder that is not there, one without a readable
    sidecar or LOD0, one that is no unit of the train, and each class of the
    train no folder gives. The train is the one most of the folders belong
    to (vehicle_ids.train_of())."""
    found, missing = [], []
    for d in dirs:
        d = os.path.abspath(d)
        name = os.path.basename(d.rstrip("/"))
        try:
            with open(model_facts.sidecar_path(d, name), encoding="utf-8") as fh:
                doc = json.load(fh)
            found.append((doc["body"]["class"],
                          {"dir": d, "name": name, "doc": doc}))
        except (OSError, ValueError, KeyError, TypeError) as exc:
            missing.append("%s: no readable sidecar and LOD0 (%s)" % (d, exc))
    train = _train(cls for cls, _unit in found)[0]
    units = {}
    for cls, unit in found:
        if cls not in train:
            missing.append("%s is a %s, not a unit of the train" % (unit["dir"], cls))
            continue
        if not isinstance(unit["doc"].get("coupling"), dict):
            missing.append("%s states no coupling" % unit["dir"])
            continue
        try:
            unit["tier"] = vi.tier(os.path.join(unit["dir"], "export",
                                                "%s_lod0.glb" % unit["name"]))
        except (OSError, ValueError, KeyError, TypeError) as exc:
            missing.append("%s: no readable sidecar and LOD0 (%s)" % (unit["dir"], exc))
            continue
        units[cls] = unit
    missing += ["no %s among the folders given" % c for c in train if c not in units]
    return units, missing


def _train(classes):
    """(units, length) of the train *classes* belong to; the timber train's
    where they belong to none."""
    return vi.train_of(tuple(classes)) or vi.TRAINS[0]


def train_report(units, missing=(), step=TRAIN_STEP):
    """(status, message) lines for the train of *units* (load_units()):
    each follower turned either way about its eye as far as its class turns
    (vehicle_ids.TURN_CLASS), in *step* degrees, against its leader, LOD0
    with the loads on, the
    smallest distance (mesh_gap) held to CLEARANCE; and, with every unit,
    the coupled train's length straight. A pair with a unit missing is
    reported as not checked."""
    lines = [("MISSING", m) for m in missing]
    train, longest = _train(units)
    for lead, follow in zip(train, train[1:]):
        limit = vi.TURN_CLASS[follow]
        angles = np.arange(-limit, limit + 1e-9, step)
        if lead not in units or follow not in units:
            lines.append(("SKIP", "%s and %s: not checked, %s missing"
                          % (lead, follow, " and ".join(c for c in (lead, follow)
                                                       if c not in units))))
            continue
        a, b = units[lead], units[follow]
        tow, eye = a["doc"]["coupling"].get("tow"), b["doc"]["coupling"].get("eye")
        if tow is None or eye is None:
            lines.append(("FAIL", "%s and %s: no tow or no eye to couple by" % (lead, follow)))
            continue
        best = (np.inf, 0.0, None)
        for ang in angles:
            P = place(b["tier"]["positions"], eye, tow, ang)
            d, at = mesh_gap(a["tier"]["positions"], a["tier"]["triangles"], P,
                             b["tier"]["triangles"])
            if d < best[0]:
                best = (d, float(ang), at)
        d, ang, at = best
        if at is None:
            lines.append(("PASS", "%s and %s: more than %.0f mm apart, the %s turned %+.0f to "
                                  "%+.0f deg about its eye in %g deg steps"
                          % (lead, follow, TRAIN_NEAR * 1000, follow, angles[0], angles[-1],
                             step)))
            continue
        lines.append(("PASS" if d >= vi.CLEARANCE else "FAIL",
                      "%s and %s: nearest %.1f mm, at %s in the %s's frame with the %s turned "
                      "%+.0f deg (%+.0f to %+.0f deg about its eye in %g deg steps); %.0f mm "
                      "wanted" % (lead, follow, d * 1000, _fmt(at), lead, follow, ang,
                                  angles[0], angles[-1], step, vi.CLEARANCE * 1000)))
    if all(c in units for c in train):
        z = train_points(units)
        length = max(p[:, 2].max() for p in z.values()) - min(p[:, 2].min() for p in z.values())
        lines.append(("PASS" if length <= longest + 1e-3 else "FAIL",
                      "coupled and straight the train is %.3f m long (at most %.2f)"
                      % (length, longest)))
    return lines


def train_points(units, angles=()):
    """{class: LOD0 positions} of the *units* present, coupled, in the
    frame of the first of them: *angles* (dolly, trailer; the wagon) are each
    follower's turn about its eye, degrees, 0 where none is given. A unit
    whose leader is missing is left out, but for the first."""
    out, chain = {}, []                 # chain: (eye, tow, angle) from the root down
    train = _train(units)[0]
    turn = dict.fromkeys(train, 0.0)
    turn.update(zip(train[1:], angles))
    prev = None
    for cls in train:
        if cls not in units:
            if out:
                break
            continue
        joint = units[cls]["doc"]["coupling"]
        P = units[cls]["tier"]["positions"]
        if prev is not None:
            chain.insert(0, (joint["eye"], units[prev]["doc"]["coupling"]["tow"], turn[cls]))
        for eye, tow, ang in chain:
            P = place(P, eye, tow, ang)
        out[cls] = P
        prev = cls
    return out


if __name__ == "__main__":
    if sys.argv[1] == "--train":
        lines = train_report(*load_units(sys.argv[2:]))
        for status, msg in lines:
            print("TRAIN %-7s %s" % (status, msg))
        sys.exit(1 if any(s == "FAIL" for s, _ in lines) else 0)
    results = []
    adir = os.path.abspath(sys.argv[1])
    check(results, os.path.basename(adir.rstrip("/")), adir, sys.argv[2])
    order = {"FAIL": 0, "WARN": 1, "MANUAL": 2, "SKIP": 3, "PASS": 4}
    for status, tag, msg in sorted(results, key=lambda r: order[r[0]]):
        print("%-7s %-8s %s" % (status, tag, msg))
    sys.exit(1 if any(r[0] == "FAIL" for r in results) else 0)
