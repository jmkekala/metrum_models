# rantasauna_round_log

## Style brief

A composite Finnish lakeside sauna of the 1970s to 1990s, the companion of
`mokki_round_log`: one low building of round logs with crossed corners on a
cast plinth, a shallow gable of black felt toward the water, and under it a
porch as wide as the building on three white posts. Two doors and a window
open onto the porch; a white rail of planks closes its east half, and the
west half is open to the shore. The gable toward the street is blank.

It has the cottage's logs, felt, white boards, dark gutters, pale brick stack
and colours.

## Category and secondary use

`buildings/residential/`. An outbuilding of a dwelling: it states no dwelling
of its own.

## Hero/landmark status

**No.** Ordinary budgets, a 1024 atlas.

## Footprint

| | Width (X) x depth (Y) |
| --- | --- |
| Walls and porch | 5.20 x 6.20 m |
| Log room inside that | 5.20 x 4.40 m |
| Porch | 5.20 x 1.80 m |
| Overall, roof and wall ladder included | 6.38 x 7.20 m |

Heights: plinth 0.22 m, floor and porch 0.36 m, wall top 2.66 m, ridge
3.79 m, stack 4.50 m.

The pivot is the centre of `LOD0`'s plan bounds. The wall ladder on the west
eave stands 0.18 m outside the roof, so the centre of the wall plan lies at
x +0.09, z 0.00 from the pivot. Every tier keeps the bounds. In the exported
frame the main door's threshold is at x -1.11, z -1.30 and the side door's at
x 1.79, z -1.30, both facing `-Z`, the lake.

## Story height

One storey, **2.30 m** from the floor to the wall top, thirteen log courses
over the plinth. The catalog's 3.0-3.3 m is a house's; a sauna is built low to
keep its heat. The tie log round the porch leaves 2.11 m over the deck. The
sidecar's floor area is to the walls' outside, 22.9 m2.

## Door leaf height

**2.00 m** on both doors, boarded, without transoms: the main door 0.90 m wide
with one light in its upper half, the side door 0.80 m wide without.

## Window sills

Heights over the floor, 0.36 m above grade; every head is at 2.00 m, level
with the door leaves'.

| Window | Size | Sill |
| --- | --- | --- |
| Porch, one light between the doors | 0.90 x 1.00 m | 1.00 m |
| East wall, two small | 0.60 x 0.60 m | 1.40 m |

The small ones are a sauna's and a wash room's, set high on purpose.

## Eave overhang

**0.50 m** at eaves and gables, boarded underneath along the slope. The roof's
edge is 0.19 m: a white board, whole at the gables, under a 0.09 m half-round
gutter at the eaves.

## Construction

`build.py` builds closed solids and joins them with one exact union
(`asset_build.union()`, `snap=SNAP`). The parts, the atlas layout and the
painters are `scripts/log_cabin.py`'s; the sizes are `facade_atlas.py`'s.

- **Body:** the room and the roof space over room and porch are one solid with
  the porch left open under a flat boarded ceiling at the wall top.
- **Log courses** are 0.1875 m, 12 px, V their height, so they run round the
  corners and over the crossed ends and meet.
- **Crossed ends:** each wall runs 0.20 m past the one it crosses, and one inner
  log wall crosses both long walls. On `LOD0` and `LOD1` every log in them is
  round in outline, 0.045 m in at the joints: the walls' roundness is in the
  normal map, and only here does an outline show it.
- **Porch:** a tie log round it at the wall top, crossed at the corners, on
  three white 0.14 m posts; decking 0.14 m thick over a dark hollow set back
  0.10 m.
- **Rail:** three white planks, 0.115 m high with 0.145 m of air between them,
  its top 0.81 m over the deck, along the porch's east half and east end. The
  planks are solids of their own, 4 mm clear of the posts.
- **Step:** two 0.18 m risers, one timber tread before the main door, inside
  the gable's overhang. Two risers have no handrail.
- **Openings** are recessed 0.08 m (windows) and 0.10 m (doors).
- **Stack:** 0.50 x 0.90 m, its long side along the ridge, on the west slope;
  open, its flue sunk 0.76 m to a sooted floor clear of the roof. That is less
  than the usual metre because the stack stands 0.8 m over the roof.
- **Purlin ends**, three round logs in each gable, show under the overhang.

`check_layout()` asserts the openings' clearances from corners, the inner
wall, pipes and ladder, the flue's floor above the roof, and the step before
its door, clear of the rail and under the roof.

### Roof access and rainwater

The roof is steeper than 1:8 and the stack is serviced from it. A wall ladder
stands on the west eave wall, which has no windows, and a roof ladder runs on
above it straight to the stack, so there is no walkway; the wall ladder is
under 8 m and has no cage. Each eave has a gutter and one downpipe at its
street end. There are no snow guards: mineral felt at 20 degrees holds its
snow, and neither eave has a door under it. The kit and the pipes sample a
half-round strip of the gutter's dark metal over the ridge's rows
(`PIPE_STRIP`).

## Per-tier triangle counts

| Tier | Triangles | Ceiling | What changes |
| --- | --- | --- | --- |
| `LOD0` | 3,876 | 12,000 | everything |
| `LOD1` | 2,740 | 4,000 | fewer facets on the crossed ends, purlins and pipes; every other rung |
| `LOD2` | 838 | 1,500 | crossed ends flat, purlins squared, pipes straight, every fourth rung |
| `LOD3` | 452 | 500 | openings flush; no purlin ends, no crossed tie logs; three-sided planks; posts and pipes separate solids; the ladders' bare rails |

Rounding the eight stacks of log ends costs 2,462 of `LOD0`'s triangles and
1,574 of `LOD1`'s; with flat stacks the tiers would be 1,414 and 1,166.

## LOD review

Rendered from the exported files with `scripts/review_asset.py` at 1920x1080,
from the front (raised 12 degrees), oblique and rear (raised 30) and both
sides level, by noon and by night, at two sets of switches:

- the catalog's 35, 70 and 120 m, 50 degree vertical FOV;
- about 1.8, 4 and 8 times the 7.20 m largest dimension: **13, 29 and 58 m**,
  75 degree vertical FOV.

Mean absolute difference between adjacent tiers, of 255, over frames cropped
round the sauna; the range is over the five views:

| Pair | 75 degrees, noon | night | 50 degrees, noon | night |
| --- | --- | --- | --- | --- |
| `LOD0`/`LOD1` | 0.05-0.41 at 13 m | 0.01-0.03 | 0.05-0.28 at 35 m | 0.01-0.02 |
| `LOD1`/`LOD2` | 0.09-0.36 at 29 m | 0.02-0.03 | 0.08-0.24 at 70 m | 0.02-0.03 |
| `LOD2`/`LOD3` | 0.09-0.23 at 58 m | 0.02-0.04 | 0.08-0.17 at 120 m | 0.02-0.04 |

- `LOD3` against `LOD0` at 58 m, 75 degrees: 0.15-0.37 by noon, 0.18-0.42 lit
  from behind.
- The largest figures are the west side's, where the ladder loses its rungs.
- Posts, rail, tie log, deck, step, stack, boards, plinth and every crossed end
  of the walls stay on every tier.

## Interior geometry

| Tier | Hidden triangles | Share |
| --- | --- | --- |
| `LOD0` | 53 of 3,876 | 1.4 % |
| `LOD1` | 31 of 2,740 | 1.1 % |
| `LOD2` | 19 of 838 | 2.3 % |
| `LOD3` | 21 of 452 | 4.6 % |

The largest are the downpipes' backs 3 cm off the wall and the wall behind
them; the rest are slivers at the crossed ends and brackets. At most 1.5 m2 is
vertical.

## Known simplifications

- Log joints, casings, sashes, boards, the felt's laps and the gutters are
  painted, with their relief in the normal map.
- The logs have no butt joints and the crossed ends no notches.
- What carries the deck is a dark closed hollow, not joists and piers.
- The rail stops 4 mm short of the posts and the wall.
- There are no lamps, no bench and no furniture on the porch.
- The glass is opaque; nothing is modelled behind it.

## Texture set

| File | Space | Notes |
| --- | --- | --- |
| `_albedo_<variant>.png` x3 | sRGB | 1024, 8-bit RGB |
| `_orm.png` | Non-Color | 1024, R occlusion, G roughness, B metallic |
| `_normal.png` | Non-Color | 1024, OpenGL (+Y up) |
| `_emission.png` | sRGB | 1024, neutral glazing mask |

Six unique 1024 images; every tier and colour shares the last three.

- **Density 64 px/m**, except the roof along its slope at 40 px/m.
- **A trim sheet:** bands that tile round the atlas (16 m) for the wall with
  its plinth, V its height from the ground, and for decking, gable boards,
  eaves with their gutter, planed timber, boarding and felt, and a region for
  each kind of opening, the stack, the log ends and the flat patches. The
  decking and boarding bands are as deep as the porch.
- **Rasterised** by `scripts/atlas.py` at 4 x 4 samples per pixel; `pad()`
  fills the gutters. White boards have 8 px of their own colour, log ends 8 px
  on each side, and the pipe strip lies between felt and its own metal.
- **Relief** in metres: logs 0.060 on a half circle, casings 0.024 with the
  head at 0.040, gutter 0.045, felt laps 0.007, decking gaps 0.006, ceiling
  gaps 0.004. Glass is flat.
- **Weathering** is `scripts/weathering.py`'s: splash on the plinth and the
  first 0.8 m of logs, faded stain, runs on the felt, soot at the stack's
  head, wear on the deck.
- **Mips:** stress renders of `LOD3` at 58 m with whole-atlas mips 3 and 4, in
  every variant, front, oblique and rear. Courses and laps merge into even
  colour; white boards, casings, posts, rail and stack hold, and no wall
  colour reaches the pipes, the ladder or the roof's edge.

## Glazing treatment

`scripts/glazing.py`'s `rooms()` on the finished albedo. Over the glass mask
the albedo measures sRGB 59, linear 0.040, in every variant, 0.27 of the
trim's linear value. Roughness 0.08, metallic 0.

## Variant list

| Variant | Meaning |
| --- | --- |
| `red_brown` (default) | red brown stained logs, white doors |
| `blue_black` | blue black stained logs, white doors |
| `honey` | honey oiled pine, moss green doors |

White trim, black felt, stack, plinth, deck and boarding are the same in all
three. `mokki_round_log` has the same names and palette, so one name
dresses the pair. Geometry, UVs, ORM, normal map and emission are shared.

## Night lighting

`_emission.png` marks the glazing, the main door's light included, each
pane a lit room painted neutral grey by `glazing.night_rooms()`. Every tier
binds it with the emission factor zero. The reference lit factor is linear
`[1.0, 0.84, 0.62]`. One control lights the whole building. `variants.png`
shows each colour by day and lit at night, camera and exposure fixed between
the rows; the light spill in it is the renderer's, and no lights are exported.

Pending in the consumer: night exposure, spill and occupancy.

## Export

```
python3 facade_atlas.py export                       # textures, first
blender --background source.blend --python build.py  # tiers, previews, sidecar
```

`build.py -- facts` rewrites the sidecar alone. Material, export options and
previews are `scripts/asset_build.py`'s. One material on every tier: base
colour from the albedo, metallic-roughness and occlusion from the ORM, normal
at scale 1, emission at factor zero, all external PNGs.

## Review status

Done here:

- the six working views, an aerial from the rear, views from eye level and
  close views of corner and gable at `LOD0`, with a 1.8 m figure;
- the tier pairs, mip stress renders and all three colours above;
- both assets together on a flat lot, from the street and from the water;
- `scripts/validate_asset.py`.

Pending in the consumer: switch distances, mip and anisotropic filtering,
tangent generation for the normal map, glass and night calibration, and
runtime cost.

## Tooling versions

- Blender 5.3.1, background processes only; the MCP extension was not used.
- CPython 3.14.10 with numpy 2.5.5, scipy 1.18.1 and Pillow 13.0.0 for the
  textures.
