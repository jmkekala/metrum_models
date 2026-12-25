# SPDX-License-Identifier: GPL-3.0-or-later

"""The vehicle contract's numbers, and the per-vertex ids as they ship.

One source of truth for the build (scripts/vehicle_build.py), the sidecar
(scripts/model_facts.py), the validator (scripts/vehicle_checks.py) and the
review sheet (scripts/review_vehicle.py): the body classes and their boxes,
tier ceilings and texture sizes, the part, lamp and glass id tables, the
COLOR_0 encoding, a GLB reader for the accessors the checks need, and the
post-export pass that rewrites COLOR_0 as exact bytes.

The ids (CLAUDE.md, Vehicles): one colour attribute per tier, COLOR_0,

    R  part     0 body; 1.. the wheel parts, in sidecar order (at most 8);
                9 a timber unit's load (PART_LOAD); 10..12 a wheel loader's
                front frame, lifting arms and bucket, 13..14 a forklift's
                inner mast and fork carriage, 15..19 a forest machine's rear
                half and its crane's pillar, main boom, outer boom and head
                (MOVING; moving() for a class's own parent and carried parts)
    G  surface  0 plain; 1..16 a lamp (LAMPS); 32..47 glass (GLASS); a lamp
                may sit on a forest machine's rear half (LAMP_PARTS)
    B  paint    1 on painted body panels, 0 elsewhere
    A  unused   1

authored as a FLOAT_COLOR attribute on the face corners, (part / 255,
surface / 255, paint, 1.0) on every corner of a polygon. Blender's exporter
writes it as normalised UNSIGNED_SHORT, id n as exactly n * 257;
convert_color0_to_ubyte() rewrites it as normalised UNSIGNED_BYTE VEC4, id n
as the byte n, B 0 or 255, A 255. That byte form is what ships.

Frames: the build frame is Blender's (metres, Z up, front toward -Y); the
exported frame glTF's (+Y up, nose toward +Z). Blender (x, y, z) is glTF
(x, z, -y). In both, +X is the driver's left.

numpy only at module level; Pillow is imported where a PNG is read or
written. Runs in Blender's Python and in a system Python alike.

    python3 scripts/vehicle_ids.py FILE.glb     # the COLOR_0 accessor and its ids
"""

import json
import math
import struct
import sys

import numpy as np

# ================================================================ classes
# Box (length, width, height) in metres, a hard limit for the straight-ahead
# model; width without mirrors. z: the box's run along the exported z, about
# the origin for every class but the towed timber units. mirror: what mirrors
# may add a side, None for a class without mirrors. ceilings: LOD0..LOD3
# triangles (a timber unit's with its load). texture: the atlas size, 1024
# for every class. bay: the outline the review sheet draws (width, length);
# a timber, peat or machine class's is its class box, laid on its z run.
#   origin  "plan": the centre of the body's plan box. "axis": on the centre
#           line where the class puts it, the box's z run fixed about it (the
#           dolly's turntable axis). "rear_axles": likewise, at the centre of
#           the axle group (the trailer body's rear bogie).
#   steer   whether a wheel steers; False: none may.
#   steer_deg  how far a steering wheel turns either way, degrees (STEER_DEG).
#   steer_axle "front", or "rear" on the forklift: the axle that steers there
#           and no other; None: not held.
#   load    whether the unit carries the load part (PART_LOAD) on every tier.
#   joints  the moving parts (MOVING) LOD0 and LOD1 carry, each on a joint
#           the sidecar states (version 5 where they turn, a loader and the
#           forest machines; 6 where they slide, a forklift); () for every
#           other class.
#   clear   whether the body (R 0) itself must clear the ground on LOD0 and
#           LOD1: the harvester wagon, whose gauge wheels are body.
CLASSES = {
    "car": {"box": (4.50, 1.80, 1.95), "z": (-2.25, 2.25), "mirror": 0.12,
            "texture": 1024, "ceilings": (3000, 900, 220, 40), "bay": (2.5, 5.0)},
    "van": {"box": (6.00, 2.10, 2.70), "z": (-3.00, 3.00), "mirror": 0.25,
            "texture": 1024, "ceilings": (3500, 1000, 260, 40), "bay": (3.0, 8.0)},
    "truck": {"box": (8.00, 2.55, 3.80), "z": (-4.00, 4.00), "mirror": 0.25,
              "texture": 1024, "ceilings": (4500, 1400, 350, 60), "bay": (3.0, 8.0)},
    "bus": {"box": (12.00, 2.55, 3.20), "z": (-6.00, 6.00), "mirror": 0.25,
            "texture": 1024, "ceilings": (4500, 1400, 350, 60), "bay": (3.0, 13.0)},
    "timber_truck": {"box": (10.00, 2.55, 4.20), "z": (-5.00, 5.00), "mirror": 0.25,
                     "texture": 1024, "ceilings": (6500, 2000, 500, 80),
                     "bay": (2.55, 10.00), "load": True},
    "timber_dolly": {"box": (4.80, 2.55, 1.50), "z": (-1.20, 3.60), "mirror": None,
                     "texture": 1024, "ceilings": (1800, 550, 120, 24),
                     "bay": (2.55, 4.80), "origin": "axis", "steer": False},
    "timber_trailer": {"box": (12.90, 2.55, 4.20), "z": (-3.00, 9.90), "mirror": None,
                       "texture": 1024, "ceilings": (5000, 1500, 350, 60),
                       "bay": (2.55, 12.90), "origin": "rear_axles", "steer": False,
                       "load": True},
    "peat_truck": {"box": (10.00, 2.55, 4.20), "z": (-5.00, 5.00), "mirror": 0.25,
                   "texture": 1024, "ceilings": (5000, 1600, 420, 60),
                   "bay": (2.55, 10.00)},
    "peat_trailer": {"box": (12.90, 2.55, 4.20), "z": (-3.00, 9.90), "mirror": None,
                     "texture": 1024, "ceilings": (3000, 900, 250, 40),
                     "bay": (2.55, 12.90), "origin": "rear_axles", "steer": False},
    "tractor": {"box": (5.85, 3.65, 3.35), "z": (-2.925, 2.925), "mirror": 0.25,
                "texture": 1024, "ceilings": (4500, 1400, 350, 60), "bay": (3.65, 5.85)},
    "harvester_wagon": {"box": (9.15, 4.05, 4.50), "z": (-1.70, 7.45), "mirror": None,
                        "texture": 1024, "ceilings": (4000, 1200, 320, 60),
                        "bay": (4.05, 9.15), "origin": "rear_axles", "steer": False,
                        "clear": True},
    "wheel_loader": {"box": (9.05, 3.45, 3.45), "z": (-4.525, 4.525), "mirror": 0.25,
                     "texture": 1024, "ceilings": (5000, 1500, 380, 70),
                     "bay": (3.45, 9.05), "steer": False, "joints": (10, 11, 12)},
    "forklift": {"box": (3.65, 1.25, 2.25), "z": (-1.825, 1.825), "mirror": None,
                 "texture": 1024, "ceilings": (4000, 1200, 320, 60), "bay": (1.25, 3.65),
                 "steer_deg": 70.0, "steer_axle": "rear", "joints": (13, 14)},
    "harvester": {"box": (7.55, 2.95, 3.95), "z": (-3.775, 3.775), "mirror": 0.25,
                  "texture": 1024, "ceilings": (6000, 1800, 450, 70), "bay": (2.95, 7.55),
                  "steer": False, "joints": (15, 16, 17, 18, 19)},
    "forwarder": {"box": (10.05, 2.95, 3.95), "z": (-5.025, 5.025), "mirror": 0.25,
                  "texture": 1024, "ceilings": (6500, 2000, 500, 80), "bay": (2.95, 10.05),
                  "steer": False, "load": True, "joints": (15, 16, 17, 18, 19)},
}
FOREST = ("harvester", "forwarder")     # the forest machines: eight wheels, a bend, a crane
STEER_DEG = 35.0         # a road vehicle's steering wheels, either way
for _spec in CLASSES.values():
    _spec.setdefault("origin", "plan")
    _spec.setdefault("steer", True)
    _spec.setdefault("steer_deg", STEER_DEG)
    _spec.setdefault("steer_axle", None)
    _spec.setdefault("load", False)
    _spec.setdefault("joints", ())
    _spec.setdefault("clear", False)
LEVELS = (0, 1, 2, 3)
SIZE_TOL = 0.05          # a size's tolerance round its target, metres
WHEEL_SIDES = {0: (16, 20), 1: (8, 10)}   # sides of a wheel part, per tier
MAX_WHEELS = 8
CLEARANCE = 0.010        # nearest a turned wheel vertex may come to the body
CYLINDER_TOL = 0.005     # a wheel vertex's reach past its sidecar cylinder
MIRROR_TOL = 0.001       # wheel and lamp pairs mirror in x within this
GROUND_TOL = 0.001

# ================================================================ id tables
PART_BODY = 0
PART_LOAD = 9            # a timber unit's or a forwarder's logs, on every tier
LOAD_TOP = 4.20          # the load's top at most, metres
# The moving parts of a wheel loader (10..12), a forklift (13, 14) and a
# forest machine (15..19: the rear half, which carries the rear bogie, and the
# crane, each part on the one before), on LOD0 and LOD1; from LOD2 they are
# body. A class's own parent or carried parts are MOVING_CLASS's: moving().
#   name     the builder's piece role (vehicle_build.Piece)
#   parent   the part its joint is on: the body, or the part before it
#   kind     "turn" about the axis, or "slide" along it (straight up)
#   axis     the joint's axis in the exported frame, a turn's up to its sign
#   carries  the wheel parts that move with it
#   limits   the angles a turn has, degrees; None: the model's own
MOVING = {
    10: {"name": "front_frame", "parent": PART_BODY, "axis": (0.0, 1.0, 0.0),
         "carries": (1, 2), "limits": (-40.0, 40.0)},
    11: {"name": "arms", "parent": 10, "axis": (1.0, 0.0, 0.0), "carries": (),
         "limits": None},
    12: {"name": "bucket", "parent": 11, "axis": (1.0, 0.0, 0.0), "carries": (),
         "limits": None},
    13: {"name": "mast", "parent": PART_BODY, "axis": (0.0, 1.0, 0.0), "carries": (),
         "limits": None, "kind": "slide"},
    14: {"name": "carriage", "parent": 13, "axis": (0.0, 1.0, 0.0), "carries": (),
         "limits": None, "kind": "slide"},
    15: {"name": "rear_frame", "parent": PART_BODY, "axis": (0.0, 1.0, 0.0),
         "carries": (5, 6, 7, 8), "limits": (-40.0, 40.0)},
    16: {"name": "crane_pillar", "parent": PART_BODY, "axis": (0.0, 1.0, 0.0), "carries": (),
         "limits": None},
    17: {"name": "main_boom", "parent": 16, "axis": (1.0, 0.0, 0.0), "carries": (),
         "limits": None},
    18: {"name": "outer_boom", "parent": 17, "axis": (1.0, 0.0, 0.0), "carries": (),
         "limits": None},
    19: {"name": "head", "parent": 18, "axis": (1.0, 0.0, 0.0), "carries": (),
         "limits": None},
}
PART_REAR = 15           # a forest machine's rear half, whose joint steers it
# What a class has otherwise than MOVING: the forwarder's rear half carries
# the load too, and its crane stands on that half.
MOVING_CLASS = {"forwarder": {PART_REAR: {"carries": (5, 6, 7, 8, PART_LOAD)},
                              16: {"parent": PART_REAR}}}
# The parts besides the body that may carry a lamp (G 1..16), by class.
LAMP_PARTS = {c: (PART_REAR,) for c in FOREST}
for _rule in MOVING.values():
    _rule.setdefault("kind", "turn")
SLIDE_MAX = 2.0          # a slide's travel at most, metres
SLIDE_STEP = 0.25        # metres between the poses of a slide's checks
PART_BEND = 10           # the part whose joint steers the loader
MOVING_PART = {m["name"]: p for p, m in MOVING.items()}


def moving(part, body_class=None):
    """The rule of moving part *part* (MOVING) as *body_class* has it: its
    own parent and carried parts where MOVING_CLASS names them."""
    return dict(MOVING[part], **MOVING_CLASS.get(body_class, {}).get(part, {}))


def bend_part(body_class):
    """The part whose joint steers a class by bending, its limits the
    class's: 10 on a wheel loader, 15 on a forest machine; None elsewhere."""
    return next((k for k in CLASSES.get(body_class, {}).get("joints", ())
                 if MOVING[k]["limits"]), None)


JOINT_STEP = 5.0         # degrees between the poses of a joint's checks
LAMPS = {    # id: (group, lit colour, where)
    1: ("tail", "red", "rear, both sides"),
    2: ("brake", "red", "rear, both sides, and a car's high-mounted lamp"),
    3: ("tail_brake", "red", "a rear lens that is both"),
    4: ("indicator_left", "amber", "front, rear and side repeater, left"),
    5: ("indicator_right", "amber", "front, rear and side repeater, right"),
    6: ("reverse", "white", "rear"),
    7: ("low_beam", "white", "front, both sides"),
    8: ("high_beam", "white", "front, both sides"),
    9: ("daytime", "white", "front, both sides"),
    10: ("fog_front", "white", "optional"),
    11: ("fog_rear", "red", "optional"),
    12: ("plate", "white", "rear plate lamp, optional"),
    13: ("beacon", "livery", "roof; amber on the off-road machines"),
    14: ("sign", "livery", "taxi sign, bus destination board; reserved"),
    15: ("marker", "amber, white, red", "truck and bus outline lamps"),
    16: ("work", "white", "an off-road machine's cab roof, front and rear"),
}
MACHINES = ("tractor", "wheel_loader") + FOREST     # the driven off-road machines
LAMP_ONLY = {16: MACHINES}                  # a lamp only these classes carry
LAMP_COLOUR_CLASS = {(c, 13): "amber" for c in MACHINES + ("forklift",)}  # a class's own
# Lamps that sit at exactly these places on a class, each with a lens there.
LAMP_PLACES = {c: {13: ("roof",), 16: ("front", "rear")} for c in MACHINES}
LAMP_PLACES["forklift"] = {13: ("roof",)}
GLASS = {    # id: group
    32: "glass_windscreen", 33: "glass_front_side", 34: "glass_rear_side",
    35: "glass_rear", 36: "glass_roof", 37: "glass_cab_rear",
    38: "glass_saloon", 39: "glass_door",
}
GLASS_RESERVED = range(40, 48)
LAMP_IDS = range(1, 17)
GLASS_IDS = range(32, 48)
LAMP_GROUP = {g: i for i, (g, _, _) in LAMPS.items()}
GLASS_GROUP = {g: i for i, g in GLASS.items()}
# The lamp whose mirror image is another group (the indicators); every
# other group mirrors onto itself.
MIRROR_GROUP = {4: 5, 5: 4}
# Groups a vehicle may carry as a single lens off the centre line (a rear
# fog lamp on the driver's side, one reverse lamp); every other lens off the
# centre line has a mirrored partner.
SINGLE_OK = (6, 11, 12, 13, 14)

# Required lamp ids: every driven class has these, and tail plus brake either
# as tail_brake (3) or as separate tail (1) and brake (2) lenses.
LAMPS_ALL = (4, 5, 6, 7, 8, 9)
LAMPS_CLASS = {"car": (2,), "van": (), "truck": (15,), "bus": (),
               "timber_truck": (15,), "peat_truck": (15,)}
TAIL_BRAKE = (1, 2, 3)
POSITIONS = ("front", "rear", "side", "roof")
# Lamp rules per class: the required ids; whether tail and brake are
# required; the further ids it may carry (None: any); where its lenses may
# be. A towed unit has its own short list in place of LAMPS_ALL.
LAMP_RULES = {c: (LAMPS_ALL + ids, True, None, POSITIONS) for c, ids in LAMPS_CLASS.items()}
LAMP_RULES["timber_dolly"] = ((15,), False, (), ("side",))
LAMP_RULES["timber_trailer"] = ((4, 5, 15), True, (6,), ("rear", "side"))
LAMP_RULES["peat_trailer"] = LAMP_RULES["timber_trailer"]
LAMP_RULES["harvester_wagon"] = ((4, 5), True, (), ("rear", "side"))
for _cls in MACHINES:                       # no sign, no marker
    LAMP_RULES[_cls] = (LAMPS_ALL + (13, 16), True, (10, 11, 12), POSITIONS)
LAMP_RULES["forklift"] = ((4, 5, 6, 7, 13), True, (8, 9, 12), POSITIONS)
# Required glass ids. car and truck are the contract's; van and bus are this
# repository's reading of it (a cab has a windscreen and side glass), and so
# is the timber truck's, a truck's.
GLASS_CLASS = {"car": (32, 33, 34, 35), "van": (32, 33), "truck": (32, 33),
               "bus": (32,), "timber_truck": (32, 33), "timber_dolly": (),
               "timber_trailer": (), "peat_truck": (32, 33), "peat_trailer": (),
               "tractor": (32, 33, 37), "harvester_wagon": (),
               "wheel_loader": (32, 33, 37), "forklift": (),
               "harvester": (32, 33, 37), "forwarder": (32, 33, 37)}
GLASS_NONE = ("timber_dolly", "timber_trailer", "peat_trailer",
              "harvester_wagon", "forklift")        # classes without glass
# What a class's sidecar states (scripts/model_facts.py checks it).
#   cargo  "box": a load box with its door; "rear_box": the inside of a closed
#          body, its door the rear one; "bunks": the space between the
#          stanchions, its door null; "none": null; a class not named is not
#          held (a car's is null)
#   doors  "front": a front door on each side, among others; "any": at least
#          one; "none": an empty list; a word of DOORS_EXACT: those doors
#          (row, side) and no other
CARGO_CLASS = {"van": "box", "truck": "box", "timber_truck": "bunks",
               "timber_trailer": "bunks", "timber_dolly": "none",
               "peat_truck": "rear_box", "peat_trailer": "rear_box",
               "tractor": "none", "harvester_wagon": "none", "wheel_loader": "none",
               "forklift": "none", "harvester": "none", "forwarder": "bunks"}
DOORS_CLASS = {"car": "front", "van": "front", "truck": "front", "bus": "any",
               "timber_truck": "front_only", "timber_dolly": "none",
               "timber_trailer": "none", "peat_truck": "front_rear",
               "peat_trailer": "rear_only", "tractor": "front_only",
               "harvester_wagon": "none", "wheel_loader": "front_left",
               "forklift": "none", "harvester": "front_left", "forwarder": "front_left"}
DOORS_EXACT = {
    "front_only": (("front", "left"), ("front", "right")),
    "front_left": (("front", "left"),),
    "front_rear": (("front", "left"), ("front", "right"), ("cargo", "rear")),
    "rear_only": (("cargo", "rear"),),
}
# Classes whose doors stand on the cab's side, well inside the plan box.
DOORS_ON_CAB = MACHINES
# The coupling points, exact, in the exported frame: a follower's eye is
# pinned to its leader's tow. The peat units take the timber units', whose
# dolly they share. A class not named states "coupling": null.
COUPLING = {
    "timber_truck": {"tow": (0.0, 0.90, -4.60)},
    "timber_dolly": {"eye": (0.0, 0.90, 3.60), "tow": (0.0, 1.25, 0.0)},
    "timber_trailer": {"eye": (0.0, 1.25, 8.70)},
    "tractor": {"tow": (0.0, 0.50, -2.60)},
    "harvester_wagon": {"eye": (0.0, 0.50, 7.45)},
}
COUPLING["peat_truck"] = COUPLING["timber_truck"]
COUPLING["peat_trailer"] = COUPLING["timber_trailer"]
TRAIN = ("timber_truck", "timber_dolly", "timber_trailer")     # leader first
TRAIN_LENGTH = 24.90     # coupled and straight, metres
TRAIN_TURN = 60.0        # a unit turned either way about its eye, degrees
# Every coupled train, leader first: (units, length coupled and straight at
# most). train_of() picks the one a set of classes belongs to.
TRAINS = (
    (TRAIN, TRAIN_LENGTH),
    (("peat_truck", "timber_dolly", "peat_trailer"), TRAIN_LENGTH),
    (("tractor", "harvester_wagon"), 14.68),        # the two class boxes, coupled
)
# How far a follower turns either way about its eye, by its class, degrees.
TURN_CLASS = {"timber_dolly": TRAIN_TURN, "timber_trailer": TRAIN_TURN,
              "peat_trailer": TRAIN_TURN, "harvester_wagon": 45.0}
SIDES = ("left", "right", "centre")
SIDE_X = 0.01            # |x| under this is a centre lamp

# Suggested lens colours for an atlas, sRGB: unlit in the albedo, lit in
# the emission. An asset may tune them; the validator only asks that a lit
# lens is not black.
LENS_UNLIT = {"red": (92, 24, 22), "amber": (120, 70, 18), "white": (150, 152, 150)}
LENS_LIT = {"red": (255, 34, 22), "amber": (255, 132, 10), "white": (255, 248, 236)}


def train_of(classes):
    """(units, length) of the train (TRAINS) most of *classes* belong to, the
    first of them where several do as well (the dolly alone: the timber
    train); None where no class is a unit of any."""
    count = [len(set(units) & set(classes)) for units, _length in TRAINS]
    return TRAINS[count.index(max(count))] if max(count) else None


def lamp_colour(lamp_id, body_class=None):
    """The lit colour word of a lamp id: red, amber or white (livery and
    marker lamps fall back to white; their colour is the asset's, or on
    *body_class* the class's)."""
    word = LAMP_COLOUR_CLASS.get((body_class, lamp_id), LAMPS[lamp_id][1])
    return word if word in LENS_LIT else "white"


# A lens's lit colour, as the sidecar states it per lens ("colour").
LENS_COLOURS = ("white", "amber", "red")
LIT_WHITE_SAT = 0.40     # a lit texel under this saturation, (max - min) / max, is white
LIT_RED_HUE = 0.25       # (G - min) / (R - min) under this is red, over it amber


def lens_colours(lamp_id, body_class=None):
    """The lit colours a lens of *lamp_id* may state: its group's one
    colour; any of the three for a marker (15). A beacon (13) is amber on
    the off-road machines (LAMP_COLOUR_CLASS); on another class, or where
    none is given, it and the sign (14) are reserved, their colours not
    defined yet, so they also take any of the three for now."""
    word = LAMP_COLOUR_CLASS.get((body_class, lamp_id), LAMPS[lamp_id][1])
    return (word,) if word in LENS_LIT else LENS_COLOURS


def texel_colours(rgb, black=3):
    """Per texel of 8-bit sRGB *rgb* (n, 3): "white", "amber", "red",
    "other" (a lit hue that is none of them) or None (black: every channel
    at or under *black*)."""
    rgb = np.asarray(rgb, float).reshape(-1, 3)
    mx, mn = rgb.max(axis=1), rgb.min(axis=1)
    out = np.full(len(rgb), None, object)
    lit = mx > black
    sat = np.where(lit, (mx - mn) / np.maximum(mx, 1e-9), 0.0)
    red_top = rgb[:, 0] >= mx
    hue = (rgb[:, 1] - mn) / np.maximum(rgb[:, 0] - mn, 1e-9)
    out[lit] = "other"
    out[lit & (sat < LIT_WHITE_SAT)] = "white"
    warm = lit & (sat >= LIT_WHITE_SAT) & red_top
    out[warm & (hue < LIT_RED_HUE)] = "red"
    out[warm & (hue >= LIT_RED_HUE)] = "amber"
    return out


def lit_colour(rgb, black=3):
    """The lit colour of a lens from the emission texels it samples (8-bit
    sRGB, (n, 3)): the commonest of texel_colours() among the lit texels,
    and its share of them. (None, 0.0) where no texel is lit."""
    words = [w for w in texel_colours(rgb, black) if w is not None]
    if not words:
        return None, 0.0
    names, counts = np.unique(np.array(words, dtype=str), return_counts=True)
    k = int(np.argmax(counts))
    return str(names[k]), float(counts[k]) / len(words)


def texel_sets(uv, tris, size):
    """For each triangle, the flat indices of its texel set in a
    *size* x *size* image (rows top-down, as glTF UVs address it): the
    texels whose centres lie at least half a texel inside it in UV, or, for
    a triangle too small to hold one, the texel under its centroid."""
    px = np.asarray(uv, float) * size
    out = []
    for t in tris:
        a, b, c = px[t[0]], px[t[1]], px[t[2]]
        x0, y0 = np.floor(np.minimum(np.minimum(a, b), c)).astype(int)
        x1, y1 = np.ceil(np.maximum(np.maximum(a, b), c)).astype(int)
        xs, ys = np.meshgrid(np.arange(x0, x1 + 1) + 0.5, np.arange(y0, y1 + 1) + 0.5)
        P = np.stack([xs.ravel(), ys.ravel()], axis=1)
        area = (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
        inside = np.ones(len(P), bool)
        if abs(area) > 1e-12:
            sgn = 1.0 if area > 0 else -1.0
            for p, q in ((a, b), (b, c), (c, a)):
                e = q - p
                ln = math.hypot(*e)
                if ln < 1e-12:
                    continue
                dist = sgn * (e[0] * (P[:, 1] - p[1]) - e[1] * (P[:, 0] - p[0])) / ln
                inside &= dist >= 0.5
        else:
            inside[:] = False
        P = P[inside]
        if not len(P):
            P = ((a + b + c) / 3.0)[None]
        ix = np.mod(np.floor(P[:, 0]).astype(int), size)
        iy = np.mod(np.floor(P[:, 1]).astype(int), size)
        out.append(np.unique(iy * size + ix))
    return out


def required_lamps(body_class, present):
    """The required lamp ids missing from *present* (a set of ids)."""
    need, tail_brake, _more, _where = LAMP_RULES[body_class]
    missing = sorted(set(need) - set(present))
    if tail_brake and 3 not in present and not {1, 2} <= set(present):
        missing.append("3 (or 1 and 2)")
    return missing


def allowed_lamps(body_class):
    """The lamp ids a class may carry: every id but another class's own
    (LAMP_ONLY); on a towed unit or an off-road machine its required ones
    (tail and brake in either form) and its optional ones."""
    need, tail_brake, more, _where = LAMP_RULES[body_class]
    if more is None:
        return {i for i in LAMP_IDS if body_class in LAMP_ONLY.get(i, (body_class,))}
    return set(need) | set(more) | (set(TAIL_BRAKE) if tail_brake else set())


def lamp_positions(body_class):
    """Where a class's lenses may be (POSITIONS words)."""
    return LAMP_RULES[body_class][3]


def misplaced_lamps(body_class, places):
    """What is wrong with where a class's placed lamps are (LAMP_PLACES), as
    text: *places* is {lamp id: the positions of its lenses}."""
    out = []
    for lamp, want in sorted(LAMP_PLACES.get(body_class, {}).items()):
        have = set(places.get(lamp, ()))
        if have != set(want):
            out.append("a %s's %s lamps (%d) are at the %s, each place with a lens; they are "
                       "at %s" % (body_class, LAMPS[lamp][0], lamp, " and the ".join(want),
                                  sorted(have) or "none"))
    return out


def required_glass(body_class, present):
    return sorted(set(GLASS_CLASS[body_class]) - set(present))


# ================================================================ encoding
ID_ATTRIBUTE = "metrum_ids"          # the authored FLOAT_COLOR, exported as COLOR_0


def encode(part, surface, paint):
    """The authored float colour of one polygon's corners."""
    if not (0 <= part <= MAX_WHEELS or part == PART_LOAD or part in MOVING):
        raise ValueError("part %r is not 0..%d, the load's %d or a moving part's %s"
                         % (part, MAX_WHEELS, PART_LOAD, list(MOVING)))
    if not (surface == 0 or surface in LAMP_IDS or surface in GLASS_IDS):
        raise ValueError("surface %r is not 0, 1..16 or 32..47" % surface)
    on_rear = part == PART_REAR and surface in LAMP_IDS     # a forest machine's (LAMP_PARTS)
    if surface and (paint or (part and not on_rear)):
        raise ValueError("a lamp or glass face is body with paint 0 "
                         "(part %r, surface %r, paint %r)" % (part, surface, paint))
    if part == PART_LOAD and paint:
        raise ValueError("the load (part %d) is unpainted" % PART_LOAD)
    return (part / 255.0, surface / 255.0, 1.0 if paint else 0.0, 1.0)


def surface_kind(g):
    if g == 0:
        return "plain"
    if g in LAMP_IDS:
        return "lamp"
    if g in GLASS_IDS:
        return "glass"
    return "unused"


# ================================================================ GLB
GLB_MAGIC = 0x46546C67
JSON_CHUNK = 0x4E4F534A
BIN_CHUNK = 0x004E4942
ARRAY_BUFFER = 34962
UBYTE, USHORT, UINT, FLOAT = 5121, 5123, 5125, 5126
_DTYPE = {5120: np.int8, 5121: np.uint8, 5122: np.int16, 5123: np.uint16,
          5125: np.uint32, 5126: np.float32}
_NORM = {5120: 127.0, 5121: 255.0, 5122: 32767.0, 5123: 65535.0}
_NCOMP = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4, "MAT4": 16}
CT_NAME = {5120: "BYTE", 5121: "UNSIGNED_BYTE", 5122: "SHORT",
           5123: "UNSIGNED_SHORT", 5125: "UNSIGNED_INT", 5126: "FLOAT"}


def read_glb(path):
    """(json dict, BIN chunk bytes) of a glTF 2 binary."""
    with open(path, "rb") as fh:
        data = fh.read()
    magic, version, total = struct.unpack_from("<III", data, 0)
    if magic != GLB_MAGIC or version != 2 or total != len(data):
        raise ValueError("%s: not a glTF 2.0 binary" % path)
    off, js, bin_ = 12, None, b""
    while off < total:
        clen, ctype = struct.unpack_from("<II", data, off)
        payload = data[off + 8:off + 8 + clen]
        if ctype == JSON_CHUNK:
            js = json.loads(payload.decode("utf-8"))
        elif ctype == BIN_CHUNK:
            bin_ = payload
        off += 8 + clen
    return js, bin_


def write_glb(path, js, bin_):
    jb = json.dumps(js, separators=(",", ":")).encode("utf-8")
    jb += b" " * (-len(jb) % 4)
    out = struct.pack("<II", len(jb), JSON_CHUNK) + jb
    if bin_:
        bb = bytes(bin_) + b"\x00" * (-len(bin_) % 4)
        out += struct.pack("<II", len(bb), BIN_CHUNK) + bb
    with open(path, "wb") as fh:
        fh.write(struct.pack("<III", GLB_MAGIC, 2, 12 + len(out)) + out)


def accessor(js, bin_, index, normalise=True):
    """An accessor as a (count, components) numpy array; normalised integer
    accessors become floats when *normalise*, otherwise their raw integers."""
    acc = js["accessors"][index]
    if "sparse" in acc or "bufferView" not in acc:
        raise ValueError("accessor %d: sparse or absent data is not read here" % index)
    dt = np.dtype(_DTYPE[acc["componentType"]]).newbyteorder("<")
    n = _NCOMP[acc["type"]]
    bv = js["bufferViews"][acc["bufferView"]]
    size = dt.itemsize * n
    stride = bv.get("byteStride", size)
    base = bv.get("byteOffset", 0) + acc.get("byteOffset", 0)
    count = acc["count"]
    if stride == size:
        a = np.frombuffer(bin_, dt, count * n, base).reshape(count, n)
    else:
        rows = np.frombuffer(bin_, np.uint8, stride * (count - 1) + size, base)
        a = np.lib.stride_tricks.as_strided(rows, (count, size), (stride, 1))
        a = np.ascontiguousarray(a).view(dt).reshape(count, n)
    if normalise and acc.get("normalized"):
        return np.maximum(a.astype(np.float64) / _NORM[acc["componentType"]], -1.0)
    return a.copy()


def tier(path):
    """Everything the checks read from one exported tier, concatenated over
    its primitives in file order: positions and normals (glTF frame),
    triangles as vertex indices, COLOR_0 as decoded floats, its accessor's
    encoding, the first UV set, and the JSON. Raises on a file the contract excludes (no
    COLOR_0, a node transform, a primitive that is not a triangle list)."""
    js, bin_ = read_glb(path)
    for node in js.get("nodes", []):
        if any(k in node for k in ("matrix", "translation", "rotation", "scale")):
            raise ValueError("%s: node %r carries a transform" % (path, node.get("name")))
    pos, tri, col, uv, nrm, enc, base = [], [], [], [], [], [], 0
    for mesh in js.get("meshes", []):
        for prim in mesh["primitives"]:
            if prim.get("mode", 4) != 4:
                raise ValueError("%s: a primitive is not a triangle list" % path)
            attrs = prim["attributes"]
            p = accessor(js, bin_, attrs["POSITION"]).astype(np.float64)
            if "indices" in prim:
                ix = accessor(js, bin_, prim["indices"], False).reshape(-1)
            else:
                ix = np.arange(len(p))
            if "COLOR_0" not in attrs:
                raise ValueError("%s: a primitive has no COLOR_0" % path)
            acc = js["accessors"][attrs["COLOR_0"]]
            c = accessor(js, bin_, attrs["COLOR_0"])
            if c.shape[1] == 3:
                c = np.concatenate([c, np.ones((len(c), 1))], axis=1)
            enc.append((CT_NAME[acc["componentType"]], bool(acc.get("normalized")),
                        acc["type"]))
            t = accessor(js, bin_, attrs["TEXCOORD_0"]) if "TEXCOORD_0" in attrs \
                else np.zeros((len(p), 2))
            nrm.append(accessor(js, bin_, attrs["NORMAL"]).astype(np.float64)
                       if "NORMAL" in attrs else np.zeros_like(p))
            pos.append(p)
            col.append(np.asarray(c, np.float64))
            uv.append(np.asarray(t, np.float64))
            tri.append(ix.reshape(-1, 3).astype(np.int64) + base)
            base += len(p)
    if not pos:
        raise ValueError("%s: no mesh" % path)
    return {"positions": np.concatenate(pos), "triangles": np.concatenate(tri),
            "color": np.concatenate(col), "uv": np.concatenate(uv),
            "normals": np.concatenate(nrm), "encoding": sorted(set(enc)), "json": js}


def decode(color, tol=0.002):
    """Per-vertex ids from COLOR_0 floats: (part, surface, paint) integer
    arrays, and the largest distance of R or G * 255 from a whole number.
    paint is 1 where B rounds to 1."""
    r, g = color[:, 0] * 255.0, color[:, 1] * 255.0
    off = float(max(np.abs(r - np.round(r)).max(initial=0.0),
                    np.abs(g - np.round(g)).max(initial=0.0)))
    return (np.round(r).astype(int), np.round(g).astype(int),
            np.round(color[:, 2]).astype(int), off)


# ============================================================ COLOR_0 bytes
def convert_color0_to_ubyte(src, dst=None, attribute="COLOR_0", tol=1e-3):
    """Rewrite *attribute* on every primitive as normalised UNSIGNED_BYTE
    VEC4, exactly: each component times 255 must lie within *tol* of a whole
    byte (an id bent on its way, by a BYTE_COLOR attribute's sRGB round trip
    or an interpolating modifier, fails here instead of rounding silently).
    The BIN chunk is repacked: the old views dropped, every kept view on a
    4-byte boundary. Returns a report dict; raises ValueError.

    Blender 5.3's exporter writes the FLOAT_COLOR ids as normalised
    UNSIGNED_SHORT VEC4, id n as n * 257, so the conversion is lossless."""
    dst = dst or src
    js, bin_ = read_glb(src)
    for ext in ("KHR_draco_mesh_compression", "EXT_meshopt_compression",
                "KHR_meshopt_compression"):
        if ext in js.get("extensionsUsed", []):
            raise ValueError("%s: %s is not supported" % (src, ext))
    targets = sorted({p["attributes"][attribute] for m in js.get("meshes", [])
                      for p in m["primitives"] if attribute in p["attributes"]})
    report = {"accessors": [], "worst_offgrid": 0.0}
    new = {}
    for ai in targets:
        acc = js["accessors"][ai]
        if acc["type"] not in ("VEC3", "VEC4"):
            raise ValueError("accessor %d: %s is not a colour" % (ai, acc["type"]))
        if acc["componentType"] == UBYTE and acc.get("normalized") and acc["type"] == "VEC4":
            continue
        if acc["componentType"] != FLOAT and not acc.get("normalized"):
            raise ValueError("accessor %d: an integer COLOR_0 must be normalised" % ai)
        v = accessor(js, bin_, ai)
        if v.shape[1] == 3:
            v = np.concatenate([v, np.ones((len(v), 1))], axis=1)
        s = np.clip(v, 0.0, 1.0) * 255.0
        q = np.floor(s + 0.5)
        off = np.abs(s - q)
        worst = float(off.max(initial=0.0))
        report["worst_offgrid"] = max(report["worst_offgrid"], worst)
        if worst > tol:
            i, ch = np.unravel_index(int(np.argmax(off)), off.shape)
            raise ValueError("accessor %d: vertex %d component %d is %.6f, %.4f off "
                             "a whole byte" % (ai, i, ch, v[i, ch], worst))
        new[ai] = q.astype(np.uint8).tobytes()
        report["accessors"].append({"index": ai, "was": [CT_NAME[acc["componentType"]],
                                                         acc["type"]],
                                    "count": acc["count"]})
    if not new:
        return report
    views = js["bufferViews"]
    for ai, data in new.items():
        acc = js["accessors"][ai]
        views.append({"buffer": 0, "byteLength": len(data), "target": ARRAY_BUFFER,
                      "_data": data})
        acc["bufferView"] = len(views) - 1
        acc.pop("byteOffset", None)
        acc.update(componentType=UBYTE, normalized=True, type="VEC4")
        acc.pop("min", None)
        acc.pop("max", None)
    refs = {a["bufferView"] for a in js.get("accessors", []) if "bufferView" in a}
    refs |= {i["bufferView"] for i in js.get("images", []) if "bufferView" in i}
    if any("sparse" in a for a in js.get("accessors", [])):
        raise ValueError("%s: sparse accessors are not supported" % src)
    remap, kept, blob = {}, [], bytearray()
    for i, bv in enumerate(views):
        if i not in refs:
            continue
        if bv.get("buffer", 0) != 0:
            raise ValueError("%s: more than one buffer" % src)
        data = bv.pop("_data", None)
        if data is None:
            start = bv.get("byteOffset", 0)
            data = bin_[start:start + bv["byteLength"]]
        blob += b"\x00" * (-len(blob) % 4)
        bv["byteOffset"] = len(blob)
        blob += data
        remap[i] = len(kept)
        kept.append(bv)
    blob += b"\x00" * (-len(blob) % 4)
    for a in js.get("accessors", []):
        if "bufferView" in a:
            a["bufferView"] = remap[a["bufferView"]]
    for im in js.get("images", []):
        if "bufferView" in im:
            im["bufferView"] = remap[im["bufferView"]]
    js["bufferViews"] = kept
    js["buffers"][0]["byteLength"] = len(blob)
    write_glb(dst, js, blob)
    report["bin_bytes"] = [len(bin_), len(blob)]
    return report


def color0_report(path):
    """The COLOR_0 accessor of a tier as shipped: encoding, vertex count and
    bytes, and the ids it holds."""
    t = tier(path)
    part, surf, paint, off = decode(t["color"])
    acc = [t["json"]["accessors"][p["attributes"]["COLOR_0"]]
           for m in t["json"]["meshes"] for p in m["primitives"]]
    nbytes = sum(a["count"] * _NCOMP[a["type"]] * np.dtype(_DTYPE[a["componentType"]]).itemsize
                 for a in acc)
    return {"encoding": t["encoding"], "vertices": len(t["positions"]),
            "triangles": len(t["triangles"]), "color0_bytes": int(nbytes),
            "worst_offgrid": off, "parts": sorted(set(part.tolist())),
            "surfaces": sorted(set(surf.tolist())), "paint": sorted(set(paint.tolist()))}


# ================================================================ geometry
def to_gltf(p):
    """Build-frame point (Blender) to the exported frame."""
    return (p[0], p[2], -p[1])


def to_build(p):
    return (p[0], -p[2], p[1])


def steer(points, centre, angle_deg):
    """*points* (n, 3, glTF frame) turned *angle_deg* about the vertical
    axis through *centre*. Positive turns the nose (+Z) toward +X, the
    driver's left: a left turn."""
    a = math.radians(angle_deg)
    c, s = math.cos(a), math.sin(a)
    d = np.asarray(points, np.float64) - np.asarray(centre, np.float64)
    out = np.empty_like(d)
    out[:, 0] = c * d[:, 0] + s * d[:, 2]
    out[:, 1] = d[:, 1]
    out[:, 2] = -s * d[:, 0] + c * d[:, 2]
    return out + np.asarray(centre, np.float64)


def rotation(axis, angle_deg):
    """The 3 x 3 matrix of a turn by *angle_deg* about the unit *axis*,
    positive by the right-hand rule (about +Y as steer() turns)."""
    x, y, z = np.asarray(axis, np.float64)
    a = math.radians(angle_deg)
    K = np.array([[0.0, -z, y], [z, 0.0, -x], [-y, x, 0.0]])
    return np.eye(3) + math.sin(a) * K + (1.0 - math.cos(a)) * (K @ K)


def joint_transforms(joints, angles):
    """{part: (R, t)} for the sidecar's *joints* set to *angles* ({part:
    degrees}, a slide's in metres, 0 where a part is not named): every moving part and every
    wheel part a joint carries, a point p of it going to R p + t, its
    parent's own movement included. An angle outside its joint's limits is
    an error."""
    stray = set(angles) - {j["part"] for j in joints}
    if stray:
        raise ValueError("no joint moves part %s" % sorted(stray))
    out = {PART_BODY: (np.eye(3), np.zeros(3))}
    for j in sorted(joints, key=lambda j: j["part"]):
        deg = float(angles.get(j["part"], 0.0))
        if j.get("kind", "turn") == "slide":
            if not j["min_m"] - 1e-6 <= deg <= j["max_m"] + 1e-6:
                raise ValueError("part %d's joint slides %s to %s m, not %s"
                                 % (j["part"], j["min_m"], j["max_m"], deg))
            Rp, tp = out[j["parent"]]
            out[j["part"]] = (Rp, Rp @ (deg * np.asarray(j["axis"], np.float64)) + tp)
            for w in j["carries"]:
                out[w] = out[j["part"]]
            continue
        if not j["min_deg"] - 1e-6 <= deg <= j["max_deg"] + 1e-6:
            raise ValueError("part %d's joint turns %s to %s degrees, not %s"
                             % (j["part"], j["min_deg"], j["max_deg"], deg))
        Rp, tp = out[j["parent"]]
        c = np.asarray(j["point"], np.float64)
        R = rotation(j["axis"], deg)
        out[j["part"]] = (Rp @ R, Rp @ (c - R @ c) + tp)
        for w in j["carries"]:
            out[w] = out[j["part"]]
    del out[PART_BODY]
    return out


def pose(points, parts, joints, angles, vectors=False):
    """*points* (n, 3, glTF frame), each of part *parts*[i], with the
    *joints* of a sidecar set to *angles* ({part: degrees, or a slide's
    metres}); *vectors* turns
    directions (normals) instead."""
    out = np.array(points, np.float64)
    parts = np.asarray(parts)
    for part, (R, t) in joint_transforms(joints, angles).items():
        sel = parts == part
        out[sel] = out[sel] @ R.T + (0.0 if vectors else t)
    return out


def lens_axes(facing):
    """The lens rectangle's (width, height) axes in the glTF frame for a
    unit outward *facing*: width horizontal (up x facing), height the third
    axis (facing x width). A lens facing straight up or down takes width
    along +X."""
    f = np.asarray(facing, np.float64)
    f = f / np.linalg.norm(f)
    u = np.cross((0.0, 1.0, 0.0), f)
    if np.linalg.norm(u) < 1e-6:
        u = np.array((1.0, 0.0, 0.0))
    u /= np.linalg.norm(u)
    v = np.cross(f, u)
    return u, v / np.linalg.norm(v)


def lens_position(facing):
    """front, rear, side or roof from an outward facing (glTF frame)."""
    fx, fy, fz = facing
    k = int(np.argmax(np.abs((fx, fy, fz))))
    if k == 2:
        return "front" if fz > 0 else "rear"
    if k == 0:
        return "side"
    if fy > 0:
        return "roof"
    raise ValueError("a lamp faces down: %s" % (facing,))


def lens_side(x):
    return "left" if x > SIDE_X else "right" if x < -SIDE_X else "centre"


# ================================================================ glass texels
GLASS_TEXELS = "glass_texels.png"    # beside notes.md, never in export/


def save_glass_texels(mask, path):
    """Write the atlas's glass texels: *mask* is (size, size) bool, V up as
    an atlas is painted (row 0 at the bottom); stored as an 8-bit grey PNG,
    255 on glass, rows top-down like every atlas PNG."""
    from PIL import Image
    a = np.flipud(np.asarray(mask, bool)).astype(np.uint8) * 255
    Image.fromarray(a, mode="L").save(path, optimize=True)
    return path


def load_glass_texels(path):
    """The glass texel mask, rows top-down as the PNG (and an image's
    pixel rows) are stored; True on glass."""
    from PIL import Image
    a = np.asarray(Image.open(path).convert("L"))
    if set(np.unique(a).tolist()) - {0, 255}:
        raise ValueError("%s holds values other than 0 and 255" % path)
    return a == 255


if __name__ == "__main__":
    for p in sys.argv[1:]:
        print(p, json.dumps(color0_report(p)))
