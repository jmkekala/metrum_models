# toimistotalo_rapattu_puukaista

## Style brief

A small Finnish office of about 2015–2025 for some twenty people: two storeys
in light fine render under a thin dark coping, square and calm. Wide windows in
near-black frames, each with one mullion off its centre, run in a steady 2.4 m
rhythm. The entrance bay breaks it: one flat field of upright oiled boards from
the ground to the coping, with the door in a square, wood-lined recess and one
tall stair window over it.

The sign `ISÄNNÖINTI` (property management) stands in separate dark letters on
the render beside the wood, between the floors, and is lit at night. What says
office rather than flats is the even window grid without balconies, the lit
stair, the sign and the air handling unit on the roof. Nordic and generic, in no
particular building's likeness.

## Category and secondary use

`buildings/commercial/`. No secondary use.

## Hero/landmark status

**No budget exception.** Every tier is within the ordinary ceilings and the
atlas is 1024².

## Footprint

| | Width (X) × depth (Y) × height |
| --- | --- |
| Overall | 19.30 × 11.38 × 8.80 m, to the ladder's top and the plant box's lid |
| Walls | 19.20 × 10.80 m, 7.80 m to the coping |

The sides of the plan are set, on every tier, by the coping, 0.05 m past the
walls, at the front, left and right, and by the rear door's canopy at the rear.
The front wall stands 0.05 m behind the front plane, the rear wall 0.53 m inside
the rear one. The pivot is at ground level on the plan's centre, 0.24 m behind
the walls' own middle.

## Story height

Ground storey 3.60 m, upper storey 3.30 m to the roof, and a parapet and roof
build-up to 7.80 m. The ground storey is taller than 3.0–3.3 m because it is the
floor that receives visitors, with the ventilation ducts over its suspended
ceiling.

## Door leaf height

- **Entrance:** one glazed leaf, 1.0 × 2.2 m, at the left of the recess's glazed
  screen; a fixed light beside it, a transom line at the leaf's head and lights
  above it to the 3.0 m ceiling.
- **Service door:** 1.0 × 2.1 m, steel with a narrow light, in the rear wall
  under a small canopy (underside 2.38 m).

Both are at grade on concrete floor slabs 0.02 m high (`scripts/door_floor.py`).
The entrance recess, 3.2 m wide, 3.0 m high and 1.2 m deep, keeps its depth and
slab on every tier; the service door stands back 0.15 m to `LOD2` and is painted
flat on `LOD3`.

## Window sills

Heights over the storey's own floor.

| Window | Size | Sill | Head |
| --- | --- | ---: | ---: |
| Ground, front and rear | 1.8 × 2.2 m | 0.50 m | 2.70 m |
| Upper, front and rear | 1.8 × 1.9 m | 0.70 m | 2.60 m |
| Side walls, one a storey | 2.4 m wide, heights as above | as above | as above |
| Stair | 2.0 × 3.2 m | 3.70 m over the ground | 6.90 m |

The ground heads stand 0.5 m over the entrance leaf, 0.3 m under its lights.

## Eave overhang

None: a flat roof behind a parapet. The coping stands 0.05 m past the walls.

## Construction

Disjoint closed solids in one mesh, at least 2 mm apart
(`scripts/mill_build.py`), tested on every tier with each solid's signed volume
and closed edges. Nothing is unioned.

- **House:** one closed shell with its openings, parapet, coping and roof deck in
  it. The parapet is 0.25 m thick and its top 0.40 m over the deck.
- **Front, from the left:** 0.6 m, two bays of 2.4 m, the entrance bay of 3.6 m
  (`x` 5.4–9.0 from the left end), four bays of 2.4 m, 0.6 m. The wood lies in
  the render's plane, with a shadow gap painted along its edges.
- **Entrance recess:** cheeks and ceiling in the field's own boards; a flat lamp
  under the ceiling, 0.3 m behind the wall plane.
- **Rear:** the windows on a 3 m rhythm, the service door in one of its places,
  and one place left free for the ladder.
- **Sides:** one wide window a storey toward the front, the rest blank.
- **Roof:** the air handling unit, 4.8 × 2.4 m, 1.40 m over the deck and 1.0 m
  over the coping, at least 2.4 m from every edge; four round cowls.
- **The way up:** a wall ladder on the rear wall (`scripts/roof_safety.py`,
  lean). Its foot hangs 0.9 m over the ground, which keeps strangers off it and
  makes it 7.9 m long, under the 8 m from which a cage is needed; a cage would
  also carry the plan past 11.4 m. The roof is flat, so there is no roof ladder
  or walkway. The drains are inside: no downpipes.

## Per-tier triangle counts

| Tier | Triangles | Ceiling |
| --- | ---: | ---: |
| `LOD0` | 1,372 | 12,000 |
| `LOD1` | 1,068 | 4,000 |
| `LOD2` | 864 | 1,500 |
| `LOD3` | 472 | 500 |

`LOD0`: house 520, roof 496 (four cowls 464), ladder 320, canopy and lamps 36.
The body is a plain box with 28 openings, so the count is low for its size.
What each tier gives up:

- `LOD1`: cowls 12-sided to 8, every other rung.
- `LOD2`: cowls 6-sided, every fourth rung and no brackets. The windows stay
  recessed: the tier has the room, and their shadows are the front's only
  relief.
- `LOD3`: the front's and rear's windows and the service door flush, the cowls
  square posts, the ladder two bare rails. The entrance recess, the stair window
  and the wide side windows stay recessed, and the canopy and both lamps stay.

## LOD review

Exported tiers in Blender Cycles, perspective, 1920×1080, back faces culled:
front, oblique and rear from 12–30° up, and front and oblique from an eye height
of 1.7 m.

| Pair | Distance at 50° | Distance at 75° |
| --- | ---: | ---: |
| `LOD0`/`LOD1` | 35 m | 35 m |
| `LOD1`/`LOD2` | 70 m | 77 m |
| `LOD2`/`LOD3` | 120 m | 154 m |

The first column is the table's distances; the second 1.8, 4 and 8 times the
19.3 m length, for a consumer that switches by screen size. By day under a front
sun in both; at 50° also by night; `LOD2`/`LOD3` under a rear sun in both and by
night at 154 m, and `LOD3` against `LOD0` at 120 m.

- **`LOD0`/`LOD1`:** the ladder's rungs only, at most 217 pixels over 24 levels
  apart. By night nothing.
- **`LOD1`/`LOD2`:** at most 12 such pixels.
- **`LOD2`/`LOD3` at 154 m, 75°:** at most 51 by day; the window heads' shadows
  thin by about a pixel. By night up to 206.
- **`LOD2`/`LOD3` at 120 m, 50°:** the visible one, up to 296 by day, seen
  aslant from eye level, where the lit reveals go. By night up to 1,211, since
  the glass moves 0.15 m to the wall plane and every lit edge shifts by up to a
  pixel. Rhythm, brightness, sign and lamps hold; accepted.

## Interior geometry

The validator's sampled test marks 6–10 % of the triangles, 0.7 m² of them
vertical. They are kept closure faces of the disjoint solids: the plant box's
top under its lid, its foot and the cowls' feet 2 mm over the deck, and the
backs of the canopy and the lamps. There are no partitions inside the house.

## Known simplifications

- Boards, frames, mullions, louvre blades, the foot's drip and the sign's
  letters are texture; the letters' 40 mm depth is in the normal map.
- Nothing is modelled behind the glass.
- The parapet has no railing at the ladder, and the plant box no ducts.
- The windows' outer sills are the reveal's dark foot, without a projection.
- No entrance mat, bin or bicycle rack: the yard's furniture is the consumer's.

## Texture set

Six 1024² PNGs: three albedos, one ORM, one normal map, one emission mask.
Painted by `facade_atlas.py` with `scripts/mill_kit.py`, 4× supersampled.

- **Density:** 64 texels/m along the walls and for every window, door and the
  sign. Deviations: 50 up the walls, 36 up the wood, whose boards are uniform
  that way, 32 up the felt, 46 on the plant box.
- **Layout:** two full-width bands that wrap in U every 16 m (the wall from the
  ground to the coping, and the felt, half the roof's depth, mirrored at its
  middle), then the pictures and flat patches. Gutters of about 6 px, filled by
  `atlas.pad()`. Three copies of each front window differ in their rooms.
- **Sign:** capitals 0.46 m high in 0.072 m strokes from `scripts/lettering.py`,
  on 4.0 × 0.84 m of render copied from the wall band where it stands, weather
  included, so no edge shows round it. The copy runs on 14 px past the region
  for the coarse mips.
- **Relief:** the render 20 mm over the foot, with a 0.4 mm grain; board joints;
  glass 8 mm behind its frame, letters 40 mm.
- **Weathering:** moderate. A splashed foot, thin runs under the coping, boards
  dulled unevenly and greyer toward the ground.
- **Mips:** levels 3 and 4 rendered at 60 m on `LOD0` and `LOD3`, and level 3 by
  night at 120 m. Trim, wood and render hold through level 4. The sign reads at
  level 3 and is a grey smear at level 4, where the mullions go too.

## Glazing treatment

Painted with `scripts/glazing.py`: `rooms()` by day, `night_rooms()` by night.
Mean base colour sRGB (51, 55, 57) in every variant, roughness 0.09, metallic 0;
the validator measures 0.033 linear, about a quarter of the trim's. The frames
are near-black, sRGB (74, 78, 81), so they are only a little lighter than the
glass, as such frames are; the mullions read by their edge shadow by day and as
dark bars by night. A window's two lights are painted as one room.

## Variant list

The render's colour changes; wood, frames, coping, foot and roof stay.

- `warm_white` (default): warm white render.
- `light_grey`: light neutral grey render.
- `sand`: pale sand render.

## Night lighting

- **Mask:** `_emission.png`, neutral grey rooms by `glazing.night_rooms()` on
  every window, the stair window, the entrance screen and the service door's
  light; bound on every tier with the factor zero.
- **Luminous fixtures:** the sign's letters, a cool white (188, 210, 232) that
  the warm factor turns nearly neutral, and two warm white lamps (255, 206, 140),
  under the recess's ceiling and beside the service door, on every tier. They
  share the mask's one control.
- **Reference lit factor:** (1.0, 0.86, 0.62), used in `variants.png`'s night
  row only.
- **Control:** the whole mask at once; the front's windows share three pictures
  a storey, so there is no control by window.
- **Spill:** not simulated beyond what the emissive faces give in the renders.
  Pending in the consumer: intensity and schedule.

## Export

- One material, `toimistotalo_rapattu_puukaista`, on every tier. Traced in all
  four GLBs: base colour, ORM (metallic-roughness and occlusion), normal map at
  scale 1 and emission at factor zero, all on `TEXCOORD_0` and by external URI
  without a `bufferView`. Exported by `asset_build`'s `export_all()`.
- **Rebuild:** `python3 facade_atlas.py export`, then
  `blender --background --python build.py`.
- **Facts sidecar:** `build.py -- facts`. The footprint is the outer walls; the
  floor areas are inside walls 0.35 m thick, the ground one less the recess.

## Review status

Done here, on the final build:

- The six views, and close views of the front, the entrance and the rear door
  with a 1.8 m figure, by day and night.
- The tier comparisons above; mips; every variant by day and night at `LOD0`.
- `scripts/validate_asset.py`; the bindings traced on all four tiers.

Pending in the consumer: tier switches, texture filtering and compression, night
intensity and light spill, frame time.

## Tooling versions

Blender 5.3.1, headless; the MCP addon was not used. Python 3.14.10 with numpy,
scipy and Pillow for the textures.
