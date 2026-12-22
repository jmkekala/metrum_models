# mokki_round_log

## Style brief

A composite Finnish holiday cottage of the 1970s to 1990s: one long, low
storey of round logs with crossed corners, on a low cast plinth, under a
shallow gable of black felt with white boards and dark gutters. The street
side has a white door with a slim light between two windows. The lake side is
the show side: a wide window with a fixed middle light, a glazed door and a
third window on a porch as long as the house, under the roof, on white posts;
a white rail of planks closes its east end, and before the rest an open deck
runs on toward the water.

White trim, the black roof and a chimney of pale sand-lime brick stand out
against stained logs. `rantasauna_round_log` is its shore sauna, in the same
logs, felt and colours.

## Category and secondary use

`buildings/residential/`. One dwelling, a holiday home; no secondary use.

## Hero/landmark status

**No.** Ordinary budgets, a 1024 atlas.

## Footprint

| | Width (X) x depth (Y) |
| --- | --- |
| Walls and porch | 11.00 x 9.20 m |
| Log room inside that | 11.00 x 7.00 m |
| Porch | 11.00 x 2.20 m |
| Open deck beyond it | 7.00 x 2.00 m, and a 0.36 m step |
| Overall, roof, deck, steps and wall ladder included | 12.38 x 12.16 m |

Heights: plinth 0.335 m, floor, porch and deck 0.36 m, wall top 2.96 m, ridge
4.82 m, chimney 5.80 m.

The pivot is the centre of `LOD0`'s plan bounds. The deck reaches past the
lake eave and the wall ladder on the west gable stands 0.18 m outside the
roof, so the centre of the wall plan, porch included, lies at x +0.09, z +0.88
from the pivot in the exported frame. Every tier keeps the bounds. The front
door's threshold is at x 1.29, z 5.48 facing `+Z`, the porch door's at x 0.49,
z -1.52 facing `-Z`.

## Story height

One storey, **2.60 m** from the floor to the wall top, fourteen log courses
over the plinth; the catalog's 3.0-3.3 m is a year-round house's, and a
cottage of this kind is lower. The porch's boarded ceiling is 2.41 m over its
floor. The sidecar's floor area is to the walls' outside, 77.0 m2.

## Door leaf height

**2.10 m**, 0.90 m wide, on both doors, without transoms: a boarded leaf with
one slim upright light at the street, one large light at the porch.

## Window sills

Heights over the floor, 0.36 m above grade; every head is at 2.10 m, level
with the door leaves'.

| Window | Size | Sill |
| --- | --- | --- |
| Lake, a wide fixed light between two vents | 2.60 x 1.40 m | 0.70 m |
| Lake and street, a fixed light and a vent | 1.40 x 1.20 m | 0.90 m |
| Street, and one in each gable | 1.20 x 1.20 m | 0.90 m |

## Eave overhang

**0.60 m** at eaves and gables, boarded underneath along the slope. The roof's
edge is 0.19 m: a white board, whole at the gables, under a 0.09 m half-round
gutter at the eaves.

## Construction

`build.py` builds closed solids and joins them with one exact union
(`asset_build.union()`, `snap=SNAP`). The parts, the atlas layout and the
painters are `scripts/log_cabin.py`'s; the sizes are `facade_atlas.py`'s.

- **Body:** the room and the roof space over room and porch are one solid with
  the porch left open, so no wall stands inside it. The ridge is centred over
  room and porch together.
- **Log courses** are 0.1875 m, 12 px. Every log surface takes its V from
  height, so the courses run round the corners and over the crossed ends and
  meet.
- **Crossed ends:** each wall runs 0.20 m past the one it crosses, hanging free
  over the plinth, and two inner log walls cross the long walls between their
  openings. On `LOD0` and `LOD1` every log in them is round in outline, 0.045 m
  in at the joints: the walls' roundness is in the normal map, and only here
  does an outline show it.
- **Porch and deck:** decking 0.14 m thick over a dark hollow set back 0.10 m,
  one level throughout. Four white posts, 0.14 m; none stands before the wide
  window or the door from straight ahead.
- **Rail:** three white planks, 0.115 m high with 0.145 m of air between them,
  its top 0.81 m over the deck, at both ends of the porch and along the edge
  east of the deck. The planks are solids of their own, 4 mm clear of the posts.
- **Steps:** two 0.18 m risers at both doors, a concrete step at the street and
  a timber tread off the deck before the lake door. Two risers have no handrail.
- **Openings** are recessed 0.08 m (windows) and 0.10 m (doors).
- **Chimney:** 0.90 x 0.60 m across the ridge, open, its flue sunk 0.94 m to a
  sooted floor clear of the roof.
- **Purlin ends**, three round logs in each gable, show under the overhang.

`check_layout()` asserts the openings' clearances from corners, inner walls,
pipes and ladder, the posts clear of the door, the step before it, and the
flue's floor above the roof.

### Roof access and rainwater

The roof is steeper than 1:8 and the chimney is serviced from it. The eaves
belong to the front door and the porch, so the wall ladder stands on the west
gable by the lake wall's corner and passes outside the rake; it is under 8 m
and has no cage. A short roof ladder beside it leads to a walkway behind the
ridge, along to the chimney. From the street only the ladder's top shows.

Each eave has a gutter and one downpipe: the street's by the west corner, the
lake's beside the porch's east post, outside the rail. There are no snow
guards: mineral felt at 20 degrees holds its snow, and such roofs seldom have
them. The kit and the pipes sample a half-round strip of the gutter's dark
metal over the ridge's rows (`PIPE_STRIP`).

## Per-tier triangle counts

| Tier | Triangles | Ceiling | What changes |
| --- | --- | --- | --- |
| `LOD0` | 4,536 | 12,000 | everything |
| `LOD1` | 3,302 | 4,000 | fewer facets on the crossed ends, purlins and pipes; every other rung |
| `LOD2` | 1,034 | 1,500 | crossed ends flat, purlins squared, pipes straight, the rail's middle upright gone, every fourth rung |
| `LOD3` | 496 | 500 | openings flush; no purlin ends; the porch's inner wall end painted, its plate logs' ends gone; two three-sided planks to a rail; posts and pipes separate solids; the ladder's bare rails and the walkway's plank |

Rounding the twelve stacks of log ends costs 2,726 of `LOD0`'s triangles and
1,732 of `LOD1`'s; with flat stacks the tiers would be 1,810 and 1,570.

## LOD review

Rendered from the exported files with `scripts/review_asset.py` at 1920x1080,
from the front (raised 12 degrees), oblique and rear (raised 30) and both
sides level, by noon and by night, at two sets of switches:

- the catalog's 35, 70 and 120 m, 50 degree vertical FOV;
- about 1.8, 4 and 8 times the 12.38 m largest dimension: **22, 50 and 99 m**,
  75 degree vertical FOV.

Mean absolute difference between adjacent tiers, of 255, over frames cropped
round the house; the range is over the five views:

| Pair | 75 degrees, noon | night | 50 degrees, noon | night |
| --- | --- | --- | --- | --- |
| `LOD0`/`LOD1` | 0.03-0.20 at 22 m | 0.01-0.02 | 0.04-0.18 at 35 m | 0.01-0.02 |
| `LOD1`/`LOD2` | 0.05-0.24 at 50 m | 0.02-0.04 | 0.05-0.27 at 70 m | 0.02-0.04 |
| `LOD2`/`LOD3` | 0.12-0.30 at 99 m | 0.05-0.13 | 0.16-0.39 at 120 m | 0.05-0.16 |

- `LOD3` against `LOD0` at 99 m, 75 degrees: 0.14-0.38 by noon, 0.09-0.37 lit
  from behind.
- The largest figures are the west side's, where the ladder loses its rungs.
- Posts, rail, deck, steps, chimney, boards, plinth and crossed corners stay on
  every tier. The rail goes from three planks to two of the same total height
  when a plank is under a pixel. The street wall's inner crossing keeps its
  geometry on `LOD3`: painted, it lost its shadow and visibly went.

## Interior geometry

| Tier | Hidden triangles | Share |
| --- | --- | --- |
| `LOD0` | 57 of 4,536 | 1.3 % |
| `LOD1` | 40 of 3,302 | 1.2 % |
| `LOD2` | 27 of 1,034 | 2.6 % |
| `LOD3` | 31 of 496 | 6.2 % |

They are the flue's floor, the downpipes' backs 3 cm off the wall, and slivers
at the crossed ends and brackets; at most 0.5 m2 is vertical.

## Known simplifications

- Log joints, casings, sashes, boards, the felt's laps and the gutters are
  painted, with their relief in the normal map.
- The logs have no butt joints and the crossed ends no notches.
- What carries the deck is a dark closed hollow, not joists and piers.
- The rail stops 4 mm short of the posts and the wall.
- The roof ladder starts beside the wall ladder, not at the eave.
- There are no lamps and no furniture on the porch.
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
  each kind of opening, the chimney, the log ends, the step and the flat
  patches. The decking and boarding bands are 1.1 m deep; the 2.2 m porch takes
  each twice, shifted along the boards. `LOD3`'s decking is squeezed into one.
- **Rasterised** by `scripts/atlas.py` at 4 x 4 samples per pixel; `pad()`
  fills the gutters. White boards have 8 px of their own colour, log ends 8 px
  on each side, and the pipe strip lies between felt and its own metal.
- **Relief** in metres: logs 0.060 on a half circle, casings 0.024 with the
  head at 0.040, gutter 0.045, felt laps 0.007, decking gaps 0.006, ceiling
  gaps 0.004. Glass is flat.
- **Weathering** is `scripts/weathering.py`'s: splash on the plinth and the
  first 0.8 m of logs, faded stain, runs on the felt, soot at the chimney's
  head, wear on the deck.
- **Mips:** stress renders of `LOD3` at 99 m with whole-atlas mips 3 and 4, in
  every variant, front, oblique and rear. Courses and laps merge into even
  colour; white boards, casings, posts, rail and chimney hold, and no wall
  colour reaches the pipes, the ladder or the roof's edge.

## Glazing treatment

`scripts/glazing.py`'s `rooms()` on the finished albedo. Over the glass mask
the albedo measures sRGB 52, linear 0.030, in every variant, 0.23 of the
trim's linear value. Roughness 0.08, metallic 0.

## Variant list

| Variant | Meaning |
| --- | --- |
| `red_brown` (default) | red brown stained logs, white doors |
| `blue_black` | blue black stained logs, white doors |
| `honey` | honey oiled pine, moss green doors |

White trim, black felt, chimney, plinth, deck and boarding are the same in all
three. `rantasauna_round_log` has the same names and palette, so one name
dresses the pair. Geometry, UVs, ORM, normal map and emission are shared.

## Night lighting

`_emission.png` marks the glazing, the lights in both doors included, each
pane a lit room painted neutral grey by `glazing.night_rooms()`. Every tier
binds it with the emission factor zero. The reference lit factor is linear
`[1.0, 0.84, 0.62]`. One control lights the whole house. `variants.png` shows
each colour by day and lit at night, camera and exposure fixed between the
rows; the light spill in it is the renderer's, and no lights are exported.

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
  close views of corner, rail and deck at `LOD0`, with a 1.8 m figure;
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
