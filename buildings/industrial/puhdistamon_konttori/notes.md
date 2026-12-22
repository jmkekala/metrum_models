# puhdistamon_konttori

## Style brief

The office and control building of a small town's wastewater plant
(*puhdistamo*), built about 2020: a compact two-storey, flat-roofed house where
some ten people work. Upright greyed pine boards on a low concrete foot, one
band of windows a storey along the street front, and a glazed entrance set back
in a boarded porch under a thin canopy.

What gives it its own form is the control room: a box clad in smooth dark sheet
that stands out over the front right corner, glazed from low sill to ceiling and
round the corner, so that whoever is on shift looks out over the plant. The lit
sign `PUHDISTAMO` is on its fascia. The deep reveals, the projecting coping, the
overhang and the porch keep it from reading as a stack of site cabins. A bench
under the box and a bicycle rack beside the door say that people work here.
Nordic and generic, in no particular plant's likeness.

## Category and secondary use

`buildings/industrial/`. Secondary use: office, laboratory and staff rooms.

## Hero/landmark status

**No budget exception.** Every tier is within the ordinary ceilings and the
atlas is 1024².

## Footprint

| | Width (X) × depth (Y) × height |
| --- | --- |
| Overall | 16.00 × 8.99 × 8.00 m, to the top of the ladder |
| House at the ground | 15.13 × 7.85 m, 7.00 m to the coping |
| Control room | 6.64 × 4.20 m, standing out 0.65 m to the front and 0.76 m to the right |

The sides of the plan are set, on every tier, by the coping (left and right), the
canopy (front) and the wall ladder (rear). The pivot is at ground level on the
plan's centre.

## Story height

Two storeys of 3.20 m, floors at 0 and 3.20 m; the roof lies at 6.65 m behind a
parapet of 0.35 m.

## Door leaf height

- **Entrance:** one glazed leaf, 1.05 × 2.10 m, between fixed lights in the
  porch's screen; a transom line at the leaf's head and lights above it to 2.50 m.
- **Back door:** 1.00 × 2.10 m, steel, with a tall light, in the rear wall.

Both are at grade. The entrance stands 1.10 m back on every tier, the back door
0.20 m back on `LOD0`–`LOD2` and flat on `LOD3`; both recesses have concrete
floor slabs 0.02 m high (`scripts/door_floor.py`).

## Window sills

- Bands and ordinary windows: sill 0.90 m and head 2.30 m over either floor,
  0.20 m over the door leaf.
- Control room: sill 0.65 m and head 2.75 m over the upper floor, so that a
  seated operator sees down to the ground outside.
- The stair's window, 1.20 × 3.40 m, runs through both storeys from 1.50 m to
  4.90 m, with a transom near the upper floor.

## Eave overhang

None in the usual sense: a flat roof behind a parapet. The coping, 0.20 m high,
stands out 0.06 m all round and throws a shadow line on the walls.

## Construction

- **House:** one closed shell with the control room, the parapet, the coping and
  the openings in it, made face by face (`scripts/mill_build.py`, `Shell`).
  Nothing is unioned and there is nothing buried where the box meets the house.
- **Everything else** is a closed solid of its own at least 2 mm apart, tested on
  every tier for closed edges and signed volume.
- **Walls:** a cast foot to 0.45 m, then two lifts of boards with a flashing
  between them at 3.30 m, the line of the control room's underside.
- **Openings:** windows stand 0.20 m back. Front, ground floor: a band of
  4.0 × 1.4 m on either side of the porch; above, one of 8.0 × 1.4 m. Right: a
  4.0 m band below, a 2.0 m window above, their rear edges in line. Rear: two
  stacked pairs of 2.0 × 1.4 m, the stair window, the back door. Left: one
  stacked pair.
- **Control room:** 3.30–7.00 m. Its glass, 3.85–5.95 m, stands 0.18 m back from
  both faces and turns the corner in one recess, with sill and head.
- **Front:** the porch 2.6 × 2.5 m, its cheeks and ceiling in boards; the canopy
  3.8 × 0.9 m at 2.66–2.86 m; the bench 3.2 m long; five hoops for bicycles.
- **Roof:** a louvred plant box, 4.0 × 2.4 × 1.25 m, and two cowls.
- **The way up:** a wall ladder on the rear wall (`scripts/roof_safety.py`,
  lean), 8.00 m tall and so without a cage. The roof is flat: no roof ladder or
  walkway. The drains are inside: no downpipes.

## Per-tier triangle counts

| Tier | Triangles | Ceiling |
| --- | ---: | ---: |
| `LOD0` | 1,420 | 12,000 |
| `LOD1` | 1,076 | 4,000 |
| `LOD2` | 832 | 1,500 |
| `LOD3` | 476 | 500 |

`LOD0`: house 464, front pieces 372 (the bicycle rack 300), roof 264, ladder
320. The body is two plain volumes, so the count is low. What each tier gives up:

- `LOD1`: sides of the cowls and hoops, every other rung.
- `LOD2`: more sides, every fourth rung and thinner brackets. Every opening keeps
  its depth.
- `LOD3`: the depth of the 2.0 m windows, the stair window and the back door; the
  bicycle rack, the canopy's lamps and the rungs. The porch, the bands and the
  control room's glass stay recessed. The ladder's rails stay for the bounds.

## LOD review

Exported tiers, `scripts/review_asset.py`, perspective, 1920×1080, back faces
culled, front sun; front, oblique and raised rear views, and at 75° front and
both obliques near eye level (2° elevation) too.

| Pair | Distance at 50° | Distance at 75° |
| --- | ---: | ---: |
| `LOD0`/`LOD1` | 35 m | 29 m |
| `LOD1`/`LOD2` | 70 m | 64 m |
| `LOD2`/`LOD3` | 120 m | 128 m |

The first column is the table's distances; the second 1.8, 4 and 8 times the
16 m length, for a consumer that switches by screen size. At 50° also a grazing
view, and `LOD2`/`LOD3` under a rear sun.

- **Pixels that differ by more than 24 levels:** at most 18 in any view at 75°,
  and at 50° at most 33 for the first pair, 8 for the second, 58 for the third.
- **`LOD0`/`LOD1`:** the ladder's rungs only.
- **`LOD2`/`LOD3`:** the single windows lose the shadow of their reveals and the
  bicycle rack goes. Accepted at 120 m.
- **By night,** all tiers at 70 m: the same windows and sign lit; the canopy's
  small lamps go on `LOD3`.

## Interior geometry

The validator's sampled test marks 4–6 % of the triangles, 7 m² of them vertical.
They are kept closure faces of the disjoint solids: the undersides of the plant
box, the cowls and the bench 2 mm over the surface below, the plant box's top
under its cap, and the backs of the canopy and the bench. There are no partitions
inside the house.

## Known simplifications

- The boards, their joints, the sheet's joints, frames, mullions, casings and
  louvre blades are texture; so are the sign's letters, flat on the fascia.
- Nothing is modelled behind the glass.
- The canopy hangs from the wall without stays; the rack has no bicycles.
- The parapet has no railing or gate at the ladder.

## Texture set

Six 1024² PNGs: three albedos, one ORM, one normal map, one emission mask.
Painted by `facade_atlas.py` with `scripts/mill_kit.py`, 4× supersampled.

- **Density:** 64 texels/m along the walls and for every picture. Deviations: 58
  up the walls, 20 × 9 on the uniform roof felt, 36 on the plant box.
- **Layout:** two full-width bands that wrap in U every 16 m (the whole wall,
  ground to coping, and the felt), then the pictures, the control room's two
  faces among them, and flat patches. Gutters of about 6 px, filled by
  `atlas.pad()`.
- **Relief:** board joints −10 mm, the boards 50 mm proud of the foot, the
  flashing 60 mm, frames 20 mm, the box's casing 25 mm and sheet joints −12 mm,
  letters 30 mm, louvres −30 mm.
- **Boards:** 0.125 m wide, a wider joint every 2 m (`mill_kit.boards()`).
- **Mips:** levels 2, 3 and 4 rendered at 60 m on `LOD0` and `LOD3`. Walls, trim
  and glass hold through level 4; the sign blurs at level 3 and is lost at
  level 4, the thin mullions at level 4. The patches of the trim, the box's sheet
  and the soffits are 62 × 44 px, so that they keep their tone.

## Glazing treatment

Painted with `scripts/glazing.py`: `rooms()` by day, `night_rooms()` by night.
Base colour sRGB 58 as measured by the validator (0.038 linear) in every variant,
0.28–0.37 of the trim's, roughness 0.08, metallic 0. Frames and mullions take the
doors' colour, as on the set's other buildings. The bands have a wide post every
2 m, so each bay is lit as a room of its own; the control room's thin mullions
leave it one large room.

## Variant list

The colours of the water works and wastewater set (`WATER` in
`scripts/mill_kit.py`). Glass, concrete and felt stay.

- `greyed_pine` (default): greyed heartwood pine boards, dark grey sheet and trim.
- `dark_boards`: brown-black boards, graphite sheet and trim.
- `light_cassette`: pale grey cladding, blue-grey sheet and trim; the boards' fine
  joints read as narrow flat cassettes.

## Night lighting

- **Mask:** `_emission.png`, neutral grey rooms by `glazing.night_rooms()` on
  every window, the porch's screen and the back door's light; bound on every tier
  with the factor zero.
- **Luminous fixtures:** the sign's letters, a cool white (176, 208, 232), on
  every tier; warm white lamps (255, 206, 140) under the canopy (`LOD0`–`LOD2`)
  and over the back door (every tier). They share the mask's one control.
- **Reference lit factor:** (1.0, 0.86, 0.62), used in `variants.png`'s night row
  only.
- **Control:** the whole mask at once. The ordinary windows share two pictures and
  the three short bands one, so windows cannot be lit singly.
- **Spill:** not simulated. Pending in the consumer: intensity and schedule.

## Export

- One material, `puhdistamon_konttori`, on every tier; base colour, ORM
  (occlusion and metallic-roughness), normal map and emission bound by external
  URI, traced in all four files. Exported by `asset_build`'s `export_all()`.
- **Rebuild:** `python3 facade_atlas.py export`, then
  `blender --background --python build.py`.
- **Facts sidecar:** `build.py -- facts`. The footprint is the house's walls at
  the ground; the control room's overhang is in the bounds and in the upper
  storey's area. Areas are inside walls 0.30 m thick, without the porch.

## Review status

Done here:

- The six views, and close views of the porch, the corner, the plant side and the
  rear with a 1.8 m figure; a second pass after critique (a smaller sign, a
  larger ground-floor window towards the plant, `LOD3`'s bench and bands).
- The tier comparisons above; mips; every variant by day and night at `LOD0`.
- `scripts/validate_asset.py`; the bindings traced on all four tiers.

Pending in the consumer: tier switches, texture filtering and compression, night
intensity and light spill, frame time.

## Tooling versions

Blender 5.3.1, headless; the MCP addon was not used. Python 3.14.10 with numpy,
scipy and Pillow for the textures.
