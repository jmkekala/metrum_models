# hautausmaan_tyokaluvaja

## Style brief

The tool shed (*työkaluvaja*) of a Finnish churchyard, built with a parish church
of the 1930s to 50s: lime render on a low plinth of split granite, a steep dark
roof of seamed sheet, a pair of tarred board doors on iron strap hinges, wide
enough for a garden cart, and one small-paned window in either long side. Quiet
and dignified: weathered, cared for, in use. It is a shed and not a chapel, so it
has no cross, bell or lettering.

It stands behind `kirkko_render_side_tower` and shares its variant names, wall
and roof colours; the form is its own, designed from general practice for
churchyard sheds and in no particular building's likeness.

## Category and secondary use

`buildings/service/`. No secondary use: a store for tools and barrows.

## Hero/landmark status

**No budget exception.** Every tier is within the ordinary ceilings and the
atlas is 1024².

## Footprint

| | Width (X) × depth (Y) × height |
| --- | --- |
| Overall, over the roof's edges | 5.70 × 6.60 × 5.43 m |
| Walls | 5.00 × 6.00 m |

The roof's edges set the plan on every tier. The pivot is at ground level on the
plan's centre, which is also the walls'. Nothing else projects.

## Story height

One storey, its floor at the ground: 2.75 m to the walls' top, 5.25 m to the
gables' under the roof. Lower than a house's storey, as a shed open to its roof
is.

## Door leaf height

2.15 m, a pair 1.90 m wide in a timber frame of 0.07 m; no transom. The leaf
stands on the floor slab, 0.02 m over the ground. The pair is the shed's only
door and so its main entrance.

## Window sills

One in either long side, 0.96 × 0.96 m, sixteen lights: sill 1.05 m and head
2.01 m over the ground, under the door's head at 2.15 m. The louvres in the
gables, 0.46 × 0.62 m, stand at 3.35 m.

## Eave overhang

0.35 m at the eaves and 0.30 m at the verges, in plan.

## Construction

- **Shell:** walls and roof are one closed shell made face by face
  (`scripts/mill_build.py`, `Shell`), its corners shared, with no boolean.
- **Roof:** two slopes at 45°, 0.18 m thick measured upright, the undersides
  parallel to them. The walls end on the undersides.
- **Openings:** the door stands 0.18 m back, the windows 0.15 m, the louvres
  0.08 m.
- **Floor:** the door is recessed at grade and stands on
  `scripts/door_floor.py`'s slab, on every tier.
- **Rafters' tails:** seven under each eave, 0.90 m apart, 0.09 × 0.11 m, closed
  solids 2 mm clear of the shell. Every solid is tested for closed edges, signed
  volume and contact as a tier is assembled.
- No gutter, so no downpipes: the roof drips over its edge. Nothing on the roof is
  serviced, so there is no ladder.

## Per-tier triangle counts

| Tier | Triangles | Ceiling |
| --- | ---: | ---: |
| `LOD0` | 300 | 12,000 |
| `LOD1` | 260 | 4,000 |
| `LOD2` | 180 | 1,500 |
| `LOD3` | 100 | 500 |

`LOD0`: the shell 132, the rafters' tails 168. A plain gabled box needs no more;
the count is at the low end of the catalog's sheds.

- `LOD1`: the ten inner tails taper to the wall (eight triangles each, not twelve).
- `LOD2`: only the four corner tails, which stand in the gables' outline.
- `LOD3`: no tails, the louvres flat. The door and the windows stay recessed, for
  52 triangles: flat, they lost the white of their reveals and the shadow at
  their heads, which showed at this tier's near switch.

## LOD review

Exported tiers, `scripts/review_asset.py`, Cycles on the CPU, perspective,
1920×1080, back faces culled; front and raised oblique views, and at 75° both
obliques near eye level (2° elevation) too.

| Pair | Distance at 75° | Distance at 50° |
| --- | ---: | ---: |
| `LOD0`/`LOD1` | 11.9 m | 35 m |
| `LOD1`/`LOD2` | 26.4 m | 70 m |
| `LOD2`/`LOD3` | 52.8 m | 120 m |

The first column is 1.8, 4 and 8 times the 6.60 m length, for a consumer that
switches by screen size, which a shed this small needs; the second is the
table's distances.

Widest difference in any view, in pixels that differ by more than 24 of 255:

| Pair | At 75° | At 50° | Where |
| --- | ---: | ---: | --- |
| `LOD0`/`LOD1` | 0 | 0 | |
| `LOD1`/`LOD2` | 14 | 0 | the inner tails, under the eave |
| `LOD2`/`LOD3` | 13 | 5 | the corner tails and the louvre's reveal |

`LOD0` against `LOD2` at 26.4 m and against `LOD3` at 52.8 m gives no more (10
and 8). At night, emission on, the pairs differ by none. Also seen with the sun
from the other side at 26.4 and 52.8 m.

## Interior geometry

The validator's sampled test marks 56 triangles of `LOD0` (19 %, 0.2 m² of them
vertical), 36 of `LOD1`, 16 of `LOD2` and none of `LOD3`: the tops of the
rafters' tails and their ends against the wall, 2 mm from the shell. They are
kept as closure faces of separate solids. There are no partitions inside.

## Known simplifications

- The plinth is flush with the render; its stones, the casings, glazing bars,
  hinges, ring handle, louvre boards, seams and ridge capping are texture.
- The verges' undersides show boards but no lookouts.
- Nothing is modelled behind the glass or the louvres.

## Texture set

Seven 1024² PNGs: four albedos, one ORM, one normal map, one emission mask.
Painted by `facade_atlas.py`, 4× supersampled.

- **Density:** 64 texels/m throughout.
- **Layout:** each wall is one picture from the ground to the roof's underside,
  its openings in place, and each slope is another, so nothing repeats and each
  side weathers in its own way. Then the roof's edges and undersides, the floor
  slab and flat patches of 60 × 46 px. Gutters of 6 px, filled by `atlas.pad()`.
- **Relief:** stones up to 22 mm over their joints, render 12 mm over the plinth's
  foot with a 1.6 mm float grain, casings 10 mm over the render, sills 33 mm,
  sash 22 mm, door boards 10 mm, cover strip 28 mm, hinges 22 mm, standing seams
  28 mm, ridge capping 30 mm.
- **Weathering:** `scripts/weathering.py` at its moderate level: soil and a green
  film at the plinth's foot, splash on the render's, runs from the sills' ends and
  under the louvres, dust under the eaves, a little rust under the hinges, more
  dirt toward the roof's eaves.
- **Tails in the texture:** the eaves' undersides are a shade darker where a tail
  stands, so the rhythm outlasts the geometry.
- **Mips:** whole-atlas levels 2 at 26.4 m, 3 and 4 at 52.8 m (75°), front,
  oblique and eye level. Through level 3 the openings, plinth and roof hold
  without leaks; at level 4, coarser than the distance calls for, edges blur and
  the louvres shrink to a spot, but no colour crosses between regions.

## Glazing treatment

Painted with `scripts/glazing.py`: `rooms()` by day, `night_rooms()` by night.
Base colour sRGB 47 as measured by the validator (0.024 linear) in every variant,
0.20 to 0.24 of the trim's, roughness 0.08, metallic 0.

## Variant list

The church's names, wall, casing and roof colours, so one name dresses the
churchyard. The doors, louvres and edge boards are tarred to suit; stone, sash,
iron and undersides stay.

- `white` (default): white lime render, dark brown roof, dark brown tar.
- `cream`: cream render, near-black roof, black-green tar.
- `pale_apricot`: pale apricot render, dull red-brown roof, dark brown tar.
- `light_grey`: light grey render, grey-green roof as the church's, black-green
  tar.

## Night lighting

- **Mask:** `_emission.png`, neutral grey rooms by `glazing.night_rooms()` on
  the two windows; bound on every tier, factor zero.
- **Reference lit factor:** (1.0, 0.86, 0.62), used in `variants.png`'s night row
  only, in the catalog's setup.
- **Control:** the whole mask at once. Each window has its own texels, but the
  factor is one.
- **Spill:** the renderer's own from the emissive faces; no light is placed.
  Pending in the consumer: intensity, schedule and spill.

## Export

- One material, `hautausmaan_tyokaluvaja`, on every tier; base colour, ORM
  (occlusion and metallic-roughness), normal map at scale 1 and emission bound by
  external URI, traced in all four files. Exported by `asset_build`'s
  `export_all()`.
- **Rebuild:** `python3 facade_atlas.py export`, then
  `blender --background --python build.py`.
- **Facts sidecar:** `build.py -- facts`. The floor's area is inside walls 0.30 m
  thick.

## Review status

Done here:

- The six views, eye-level views of the front, the rear, the door and a window
  with a 1.8 m figure; a second pass after critique (darker tar, stones told apart
  with lighter joints, a louvre in the front gable, whole corner tails, recessed
  openings on the last tier).
- The tier comparisons and mips above; every variant by day and night at `LOD0`.
- `scripts/validate_asset.py`; the bindings traced on all four tiers.

Pending in the consumer: tier switches, texture filtering and compression, night
intensity and light spill, frame time.

## Tooling versions

Blender 5.3.1, headless; the MCP addon was not used. Python 3 with numpy, scipy
and Pillow for the textures.
