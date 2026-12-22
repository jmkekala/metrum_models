# mokki_hewn_log

## Style brief

A composite Finnish lakeside cottage of the 1950s: one low storey of hewn
logs on a field stone base, under a single gable of 25 degrees whose lake side
runs on over a full-width veranda. The logs cross at the corners on big
stones. The street side is plain, a boarded door and two windows; the lake
side is the show side, with a wide three-light window, a glazed door, plain
posts and a parapet of logs, open where the steps come up.

Light bargeboards, white sashes and a brick chimney by the ridge stand out
against dark logs and the dark veranda. `rantasauna_hewn_log` is its shore
sauna, in the same logs, sheet and colours.

## Category and secondary use

`buildings/residential/`. One dwelling, a holiday home; no secondary use.

## Hero/landmark status

**No.** Ordinary budgets, a 1024 atlas.

## Footprint

| | Width (X) x depth (Y) |
| --- | --- |
| Walls and veranda | 8.40 x 7.60 m |
| Log room inside that | 8.40 x 5.80 m |
| Veranda | 8.40 x 1.80 m |
| Overall, roof and wall ladder included | 9.58 x 8.60 m |

Heights: stone base 0.41 m, floor and veranda 0.36 m, wall top 2.66 m, ridge
4.60 m, chimney 5.50 m.

The pivot is the centre of `LOD0`'s plan bounds. The wall ladder on the west
gable stands 0.18 m outside the roof, so the centre of the wall plan lies at
x +0.09, z 0.00 from the pivot. Every tier keeps the bounds. In the exported
frame the front door's threshold is at x 1.29, z 3.80 facing `+Z`, the veranda
door's at x 0.69, z -2.00 facing `-Z`.

## Story height

One storey, **2.30 m** from the floor to the wall top, twelve log courses over
the base; the catalog's 3.0-3.3 m is a year-round house's, and a cottage of
this kind is lower. The veranda's boarded ceiling is 2.11 m over its floor.
The sidecar's floor area is to the walls' outside, 48.7 m2.

## Door leaf height

**2.00 m**, 0.90 m wide, on both doors, without transoms. Both are boarded:
the street door has one small light of four panes, the veranda door a larger
one.

## Window sills

Heights over the floor, 0.36 m above grade; every head is at 1.90 m, 0.10 m
under the door leaves'.

| Window | Size | Sill |
| --- | --- | --- |
| Lake, three lights | 1.80 x 1.10 m | 0.80 m |
| Lake, two lights | 1.00 x 1.10 m | 0.80 m |
| Street, two lights | 1.20 x 1.00 m | 0.90 m |
| Street, small | 0.60 x 0.60 m | 1.30 m |
| One in each gable | 1.00 x 1.00 m | 0.90 m |

## Eave overhang

**0.50 m** at eaves and gables, boarded underneath along the slope. The roof's
edge is 0.17 m, a light board under the sheet's dark drip.

## Construction

`build.py` builds closed solids and joins them with one exact union
(`asset_build.union()`, `snap=SNAP`). The parts, the atlas layout and the
painters are `scripts/log_cabin.py`'s; the sizes are `facade_atlas.py`'s.

- **Body:** the room and the roof space over room and veranda are one solid
  with the veranda left open, so no wall stands inside it.
- **Log courses** are 0.1875 m, 12 px. Every log surface takes its V from
  height, so the courses run round the corners, over the crossed ends and
  along the parapet and meet.
- **Corners:** each wall runs 0.20 m past the one it crosses, on corner stones
  larger than the base's. The lake wall and the parapet cross too.
- **Veranda:** a deck on the stone base, a parapet of four logs, its top 0.80 m
  over the deck, open for 1.30 m before the door, and four 0.15 m posts.
- **Steps:** two 0.18 m risers at both doors, a stone slab at the street and a
  timber tread at the lake. Two risers have no handrail.
- **Openings** are recessed 0.08 m (windows) and 0.10 m (doors).
- **Chimney:** 0.70 m square just behind the ridge, with a 0.05 m corbelled
  head; open, its flue sunk 0.88 m to a sooted floor clear of the roof.
- **Purlin ends**, three in each gable, show under the overhang.

`check_layout()` asserts the openings' clearances, the flue's floor above the
sheet and the ladder clear of the gable window and the veranda.

### Roof access

The roof is steeper than 1:8 and the chimney is serviced from it. The eaves
belong to the door and the veranda, so the wall ladder stands on the west
gable by the lake wall's corner and passes outside the rake; it is under 8 m
and has no cage. A short roof ladder beside it leads to a walkway behind the
ridge, out of sight from the street, along to the chimney. From the street
only the ladder's top shows, over the ridge.

There are no gutters and no downpipes, and no snow guards. The kit samples a
strip of plain sheet over the ridge (`PIPE_STRIP`).

## Per-tier triangle counts

| Tier | Triangles | Ceiling | What changes |
| --- | --- | --- | --- |
| `LOD0` | 1,436 | 12,000 | everything |
| `LOD1` | 1,328 | 4,000 | every other rung |
| `LOD2` | 1,040 | 1,500 | every fourth rung, no brackets |
| `LOD3` | 452 | 500 | openings flush; no corner stones, purlin ends or corbel; crossed ends run to the ground; the ladder's bare rails and the walkway's plank |

One storey, one roof and few openings need no more. Nothing was added to
raise the count.

## LOD review

Rendered from the exported files with `scripts/review_asset.py` at 1920x1080,
from the front (raised 12 degrees), oblique and rear (raised 30) and both
sides level, by noon and by night, at two sets of switches:

- the catalog's 35, 70 and 120 m, 50 degree vertical FOV;
- about 1.8, 4 and 8 times the 9.58 m largest dimension: **17, 38 and 77 m**,
  75 degree vertical FOV.

Mean absolute difference between adjacent tiers, of 255, over frames cropped
round the house; the range is over the five views:

| Pair | 75 degrees, noon | night | 50 degrees, noon | night |
| --- | --- | --- | --- | --- |
| `LOD0`/`LOD1` | 0.00-0.17 at 17 m | 0.00-0.02 | 0.00-0.13 at 35 m | 0.00-0.02 |
| `LOD1`/`LOD2` | 0.00-0.13 at 38 m | 0.01-0.02 | 0.00-0.11 at 70 m | 0.01-0.02 |
| `LOD2`/`LOD3` | 0.20-0.38 at 77 m | 0.04-0.13 | 0.21-0.39 at 120 m | 0.04-0.14 |

- `LOD3` against `LOD0` at 77 m, 75 degrees: 0.20-0.45 by noon, 0.15-0.43 lit
  from behind.
- The largest figures are the west side's, where the ladder loses its rungs.
- Posts, parapet, chimney, bargeboards, stone line and crossed corners stay on
  every tier. What changes at the last switch is the corbel, about a pixel,
  and the corner stones' outline.

## Interior geometry

| Tier | Hidden triangles | Share |
| --- | --- | --- |
| `LOD0` | 33 of 1,436 | 2.3 % |
| `LOD1` | 18 of 1,328 | 1.4 % |
| `LOD2` | 11 of 1,040 | 1.1 % |
| `LOD3` | 0 of 452 | 0 % |

About 0.1 m2 of it is vertical: slivers where the parapet's crossed ends meet
the lake wall's corners, and the roof kit's brackets.

## Known simplifications

- Log joints, casings, sashes, boards, sheet seams and the base's stones are
  painted, with their relief in the normal map.
- The logs have no butt joints and the crossed ends no notches.
- The corner stones are one tapered block each.
- The roof ladder starts beside the wall ladder, not at the eave.
- There are no lamps, no rainwater barrel and no furniture on the veranda.
- The glass is opaque; nothing is modelled behind it.

## Texture set

| File | Space | Notes |
| --- | --- | --- |
| `_albedo_<variant>.png` x3 | sRGB | 1024, 8-bit RGB |
| `_orm.png` | Non-Color | 1024, R occlusion, G roughness, B metallic |
| `_normal.png` | Non-Color | 1024, OpenGL (+Y up) |
| `_emission.png` | sRGB | 1024, neutral glazing mask |

Six unique 1024 images; every tier and colour shares the last three.

- **Density 64 px/m**, except the roof along its slope at 40 px/m, a direction
  in which its seams do not change.
- **A trim sheet:** bands that tile round the atlas (16 m) for the wall with
  its stones, V its height from the ground, and for decking, roof edge,
  boarding and roof, and a region for each kind of opening, the chimney, the
  log ends, the corner stone, the step and the flat patches.
- **Rasterised** by `scripts/atlas.py` at 4 x 4 samples per pixel; `pad()`
  fills the gutters. The light roof edge has 8 px of its own colour below it
  and the dark log ends 8 px on each side.
- **Relief** in metres: logs 0.026, stones 0.034, casings 0.024 with the head
  at 0.040, seams 0.028, decking gaps 0.006, ceiling gaps 0.004. Glass is flat.
- **Weathering** is `scripts/weathering.py`'s: splash on the stones and the
  first 0.8 m of logs, faded stain, runs on the roof, soot at the chimney's
  head, wear on the deck.
- **Mips:** stress renders of `LOD3` at 77 m with whole-atlas mips 3 and 4, in
  every variant, front, oblique and rear. Courses and seams merge into even
  colour; roof edge, casings, stone line and chimney hold, and no wall colour
  reaches the ladder or the roof edge.

## Glazing treatment

`scripts/glazing.py`'s `rooms()` on the finished albedo. Over the glass mask
the albedo measures sRGB 59, linear 0.040, in every variant, 0.27 to 0.29 of
the trim's linear value. Roughness 0.08, metallic 0.

## Variant list

| Variant | Meaning |
| --- | --- |
| `tar_brown` (default) | tar brown logs, white sashes in casings of the logs' colour |
| `red_ochre` | red ochre logs, white casings and sashes |
| `grey_green` | grey green stain, white casings and sashes, a green door |

Roof, chimney, stones, deck and boarding are the same in all three.
`rantasauna_hewn_log` has the same names and palette, so one name dresses the
pair. Geometry, UVs, ORM, normal map and emission are shared.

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

- the six working views, an aerial from the rear and views from eye level at
  `LOD0`, with a 1.8 m figure at both doors;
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
