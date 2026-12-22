# rantasauna_hewn_log

## Style brief

A composite Finnish lakeside sauna of the 1950s, the companion of
`mokki_hewn_log`: one small room of hewn logs on field stones, its gable to
the water, with an open porch under the lake gable for sitting out between
baths. Two plain posts carry a tie log; low log sides, a bench and a boarded
door make the porch. The gable toward the street is blank.

It has the cottage's logs, stones, sheet roof, light bargeboards and colours,
and its own signs: the steeper narrow gable, the dark porch and a pale
rendered stack.

## Category and secondary use

`buildings/residential/`. An outbuilding of a dwelling: it states no dwelling
of its own.

## Hero/landmark status

**No.** Ordinary budgets, a 1024 atlas.

## Footprint

| | Width (X) x depth (Y) |
| --- | --- |
| Walls and porch | 3.60 x 5.60 m |
| Log room inside that | 3.60 x 4.00 m |
| Porch | 3.60 x 1.60 m |
| Overall, roof and wall ladder included | 4.58 x 6.40 m |

Heights: stone base 0.25 m, floor and porch 0.30 m, wall top 2.50 m, ridge
3.59 m, stack 4.10 m.

The pivot is the centre of `LOD0`'s plan bounds. The wall ladder on the west
eave stands 0.18 m outside the roof, so the centre of the wall plan lies at
x +0.09, z 0.00 from the pivot. Every tier keeps the bounds. In the exported
frame the door's threshold is at x 0.59, z -1.20, facing `-Z`, the lake.

## Story height

One storey, **2.20 m** from the floor to the wall top, twelve log courses over
the base. The catalog's 3.0-3.3 m is a house's; a sauna is built low to keep
its heat. The sidecar's floor area is to the walls' outside, 14.4 m2.

## Door leaf height

**2.00 m**, 0.80 m wide, boarded, without a light or a transom.

## Window sills

One window of 0.60 x 0.60 m in the east wall, its sill 1.12 m and its head
1.72 m over the floor, which is 0.30 m above grade: a small wash room window.

## Eave overhang

**0.40 m** at eaves and gables, boarded underneath along the slope. The roof's
edge is 0.17 m, a light board under the sheet's dark drip.

## Construction

`build.py` builds closed solids and joins them with one exact union
(`asset_build.union()`, `snap=SNAP`). The parts, the atlas layout and the
painters are `scripts/log_cabin.py`'s; the sizes are `facade_atlas.py`'s.

- **Body:** the room and the roof space over room and porch are one solid with
  the porch left open under a flat boarded ceiling at the wall top.
- **Log courses** are 0.1875 m, 12 px, V their height, so they run round the
  corners and meet.
- **Corners:** each wall runs 0.20 m past the one it crosses, on corner stones
  larger than the base's.
- **Porch:** a tie log round it at the wall top, crossed at the corners, on two
  0.15 m posts; low sides of three logs, its front open; a bench to the west
  of the door, 0.45 m high.
- **Step:** two 0.15 m risers, one timber tread, inside the gable's overhang.
  Two risers have no handrail.
- **Openings** are recessed 0.08 m (window) and 0.10 m (door).
- **Stack:** 0.45 m square on the west slope, open, its flue sunk 0.57 m to a
  sooted floor clear of the roof. That is less than the usual metre because
  the stack stands only 0.6 m to 0.8 m over the sheet.
- **Purlin ends**, three in each gable, show under the overhang.

`check_layout()` asserts the openings' clearances, the flue's floor above the
sheet, the ladder clear of the porch, the bench clear of the door and the
step under the roof.

### Roof access

The roof is steeper than 1:8 and the stack is serviced from it. A wall ladder
stands on the west eave wall, away from the window, and a roof ladder runs on
above it straight to the stack, so there is no walkway; the wall ladder is
under 8 m and has no cage. There are no gutters, downpipes or snow guards. The
kit samples a strip of plain sheet over the ridge (`PIPE_STRIP`).

## Per-tier triangle counts

| Tier | Triangles | Ceiling | What changes |
| --- | --- | --- | --- |
| `LOD0` | 1,002 | 12,000 | everything |
| `LOD1` | 898 | 4,000 | every other rung |
| `LOD2` | 738 | 1,500 | every fourth rung, no brackets |
| `LOD3` | 452 | 500 | no corner stones, purlin ends or bench legs; crossed ends run to the ground; the ladders' bare rails |

A shed-sized building with one door and one window needs no more. Nothing was
added to raise the count.

## LOD review

Rendered from the exported files with `scripts/review_asset.py` at 1920x1080,
from the front (raised 12 degrees), oblique and rear (raised 30) and both
sides level, by noon and by night, at two sets of switches:

- the catalog's 35, 70 and 120 m, 50 degree vertical FOV;
- about 1.8, 4 and 8 times the 6.40 m largest dimension: **11.5, 25 and
  51 m**, 75 degree vertical FOV.

Mean absolute difference between adjacent tiers, of 255, over frames cropped
round the sauna; the range is over the five views:

| Pair | 75 degrees, noon | night | 50 degrees, noon | night |
| --- | --- | --- | --- | --- |
| `LOD0`/`LOD1` | 0.00-0.25 at 11.5 m | 0.00-0.01 | 0.00-0.19 at 35 m | 0.00-0.01 |
| `LOD1`/`LOD2` | 0.00-0.17 at 25 m | 0.01 | 0.00-0.12 at 70 m | 0.01 |
| `LOD2`/`LOD3` | 0.16-0.39 at 51 m | 0.02-0.05 | 0.12-0.25 at 120 m | 0.02-0.03 |

- `LOD3` against `LOD0` at 51 m, 75 degrees: 0.18-0.54 by noon, 0.18-0.40 lit
  from behind.
- The largest figures are the west side's, where the ladder loses its rungs.
- Posts, tie log, low sides, bench, stack, bargeboards, stone line and crossed
  corners stay on every tier, and the openings stay recessed. What changes at
  the last switch is the corner stones' outline and the bench's legs.

## Interior geometry

| Tier | Hidden triangles | Share |
| --- | --- | --- |
| `LOD0` | 27 of 1,002 | 2.7 % |
| `LOD1` | 10 of 898 | 1.1 % |
| `LOD2` | 1 of 738 | 0.1 % |
| `LOD3` | 0 of 452 | 0 % |

They are the roof ladder's bracket faces and one sliver behind the bench.

## Known simplifications

- Log joints, casings, sash, boards, sheet seams and the base's stones are
  painted, with their relief in the normal map.
- The logs have no butt joints and the crossed ends no notches.
- The corner stones are one tapered block each.
- There are no lamps, buckets or towel pegs on the porch.
- The glass is opaque; nothing is modelled behind it.

## Texture set

| File | Space | Notes |
| --- | --- | --- |
| `_albedo_<variant>.png` x3 | sRGB | 1024, 8-bit RGB |
| `_orm.png` | Non-Color | 1024, R occlusion, G roughness, B metallic |
| `_normal.png` | Non-Color | 1024, OpenGL (+Y up) |
| `_emission.png` | sRGB | 1024, neutral glazing mask |

Six unique 1024 images; every tier and colour shares the last three. The sheet
is laid out for this building's sizes, so it is not the cottage's file; its
upper fifth is unused.

- **Density 64 px/m**, except the roof along its slope at 40 px/m, a direction
  in which its seams do not change.
- **A trim sheet:** bands that tile round the atlas (16 m) for the wall with
  its stones, V its height from the ground, and for decking, roof edge,
  boarding and roof, and a region for each opening, the stack, the log ends,
  the corner stone and the flat patches.
- **Rasterised** by `scripts/atlas.py` at 4 x 4 samples per pixel; `pad()`
  fills the gutters. The light roof edge has 8 px of its own colour below it
  and the dark log ends 8 px on each side.
- **Relief** in metres: logs 0.026, stones 0.034, casings 0.024 with the head
  at 0.040, seams 0.028, decking gaps 0.006, ceiling gaps 0.004. Glass is flat.
- **Weathering** is `scripts/weathering.py`'s: splash on the stones and the
  first 0.8 m of logs, faded stain, runs on the roof, soot at the stack's
  head, wear on the deck.
- **Mips:** stress renders of `LOD3` at 51 m with whole-atlas mips 3 and 4, in
  every variant, front, oblique and rear. Courses and seams merge into even
  colour; roof edge, casings and stack hold, and no wall colour reaches the
  ladder or the roof edge. At mip 4 the stone line, 16 px high, softens into
  the logs over it.

## Glazing treatment

`scripts/glazing.py`'s `rooms()` on the finished albedo. Over the glass mask
the albedo measures sRGB 66, linear 0.051, in every variant, 0.30 to 0.33 of
the trim's linear value. Roughness 0.08, metallic 0.

## Variant list

| Variant | Meaning |
| --- | --- |
| `tar_brown` (default) | tar brown logs, a white sash in a casing of the logs' colour |
| `red_ochre` | red ochre logs, white casing and sash |
| `grey_green` | grey green stain, white casing and sash, a green door |

Roof, stack, stones, deck and boarding are the same in all three.
`mokki_hewn_log` has the same names and palette, so one name dresses the pair.
Geometry, UVs, ORM, normal map and emission are shared.

## Night lighting

`_emission.png` marks the window's glazing, a lit room painted neutral grey by
`glazing.night_rooms()`. Every tier binds it with the emission factor zero.
The reference lit factor is linear `[1.0, 0.84, 0.62]`. One control lights it.
`variants.png` shows each colour by day and lit at night, camera and exposure
fixed between the rows; the light spill in it is the renderer's, and no lights
are exported.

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
  `LOD0`, with a 1.8 m figure at the porch and behind the sauna;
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
