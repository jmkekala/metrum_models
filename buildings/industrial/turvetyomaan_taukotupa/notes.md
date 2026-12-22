# turvetyomaan_taukotupa

## Style brief

The staff cabin (*taukotupa*) of a Finnish peat works, about 2010: one lifted
site module of fine-ribbed painted sheet on a dark steel skid frame and concrete
blocks, with a near-flat felt roof in a thin metal edge. The crew change their
boots here and eat here: three grated steel risers with a landing and a rail, a
boot scraper at their foot, a bench under one window, a heat pump and a heater's
thin flue on the gable. In use, dusty and plain, not derelict: peat dust stains
the lowest metre and lies on sills, steps and roof.

One of a set with the works' hall and fuel tank, sharing their colours. All three
are designed from general practice for such cabins, halls and tanks, in no
particular place's likeness.

## Category and secondary use

`buildings/industrial/`. No secondary use: a break and changing room.

## Hero/landmark status

**No budget exception.** Every tier is within the ordinary ceilings and the
atlas is 1024².

## Footprint

| | Width (X) × depth (Y) × height |
| --- | --- |
| Overall | 8.58 × 4.05 × 3.63 m, to the flue's cap |
| Cabin | 8.20 × 2.90 m, 3.00 m to the roof's middle |
| Steps and landing | 1.86 × 0.99 m |

On every tier the plan's sides are set by the roof's edge (left), the heat pump
(right), the steps (front) and the electric meter's box (rear). The pivot is at
ground level on the plan's centre. The cabin is 8.20 m long, not 8.40, so that
the heat pump stays within a plan of 8.6 m.

## Story height

One floor, 0.57 m over the ground: 0.20 m of blocks, a 0.20 m skid frame and the
floor on it. 2.29 m from the floor to the walls' top; the cabin is 3.00 m high
in all, which is a site module's height and lower than a house's storey.

## Door leaf height

1.00 × 2.10 m, steel, with a tall light; no transom. Its threshold is at 0.57 m,
level with the landing.

## Window sills

- Front, 1.50 × 1.10 m, two lights: sill 0.93 m and head 2.03 m over the floor
  (1.50 and 2.60 m over the ground), just under the door's head.
- Rear, two of 0.90 × 0.80 m: sill 1.23 m and head 2.03 m over the floor, high
  for the changing room and the lavatory behind them.

## Eave overhang

0.03 m, the roof's metal edge: a transport module has no eaves. The canopy over
the door stands out 0.92 m.

## Construction

- **Cabin:** one closed shell made face by face (`scripts/mill_build.py`,
  `Shell`): the skirt set back 0.10 m, the skid frame flush with the walls, the
  walls and the roof, which falls 3 cm from its middle to either long side. The
  skirt closes the space under the floor all round.
- **Everything else** is a closed solid of its own at least 2 mm apart, tested on
  every tier for closed edges, signed volume and contact.
- **Openings:** the windows stand 0.08 m back, the door 0.10 m. A tier that
  leaves an opening flat shows the same texels in the same place.
- **Blocks:** four under each long beam, before the skirt.
- **Steps:** `basin_kit.stair()`: three risers of 0.19 m on a going of 0.28 m,
  climbing along the front from the left, 0.89 m clear, to a landing 1.30 m long.
- **Rail:** `scripts/handrails.py`, lean, 0.90 m high. Going up, the right hand
  is on the open side, so the rail runs along the front of the flight and the
  landing; a return closes the landing's far end, with a knee rail in both.
- **Front:** a canopy of 1.70 × 0.92 m on two struts, a bulkhead lamp on the
  handle's side, a bench 1.80 m long, a boot scraper (tray, blade, two brushes).
- **Right gable:** the heat pump's outdoor unit, 0.80 × 0.58 × 0.29 m, on
  brackets with its pipes' cover; the flue, 0.11 m across, to 3.52 m, with a cap.
- **Rear:** the electric meter's box with its cable's pipe to the ground.
- **Roof:** one vent cowl and four lifting eyes. The flue is reached from the
  ground and nothing is serviced from the roof, so there is no roof ladder.
- No gutter, so no downpipes: such a roof drips over its edge.

## Per-tier triangle counts

| Tier | Triangles | Ceiling |
| --- | ---: | ---: |
| `LOD0` | 1,000 | 12,000 |
| `LOD1` | 948 | 4,000 |
| `LOD2` | 800 | 1,500 |
| `LOD3` | 488 | 500 |

`LOD0`: roof fittings 204, gable 180, steps 164, cabin 128, blocks 96, rail 60,
the rest 168. The cabin is a plain box, so nearly all of it is the things
standing round it. They are what a near switch would show, so the tiers differ
little:

- `LOD1`: fewer sides on the flue and the cowl; the canopy's struts three-sided.
- `LOD2`: fewer sides on the flue; each lifting eye one plate; the bench's two
  planks one; no scraper blade.
- `LOD3`: every opening flat; no knee rail, canopy struts, lifting eyes, heat pump
  brackets or pipe cover; the scraper one block, the landing's legs thin, the
  flue without its elbow. The steps, the
  handrail with its return, the canopy, the lamp, the bench, the blocks, the
  heat pump, the meter and the flue stay.

## LOD review

Exported tiers, `scripts/review_asset.py`, perspective, 1920×1080, back faces
culled, front sun: front, oblique, raised rear and right views, and at 75° the
front and both obliques near eye level (2° elevation) too.

| Pair | Distance at 75° | Distance at 50° |
| --- | ---: | ---: |
| `LOD0`/`LOD1` | 15.4 m | 35 m |
| `LOD1`/`LOD2` | 34.3 m | 70 m |
| `LOD2`/`LOD3` | 68.6 m | 120 m |

The first column is 1.8, 4 and 8 times the 8.58 m length, for a consumer that
switches by screen size, which a cabin this small needs; the second is the
table's distances.

- **Pixels that differ by more than 24 levels,** by day: at most 20 for the first
  pair, 7 for the second and 24 for the third in the raised and side views.
- **`LOD0`/`LOD1`:** nothing to see but the flue's and the cowl's fewer sides.
- **`LOD1`/`LOD2`:** the lifting eyes close to plates, 2 px across.
- **`LOD2`/`LOD3`:** the openings lose the thin shadow of their heads and the
  struts under the canopy go. By night the panes' edges move by about a pixel
  (133 pixels in the oblique view), as the reveal no longer hides a strip of
  them. Accepted.
- The second and third pairs were compared under a rear sun and by night too:
  the same windows and lamp are lit.
- **The handrail stays on every tier,** beyond `handrails.py`'s own default: it is
  most of the outline before the door, and one that vanishes at 34 m would pop.

## Interior geometry

The validator's sampled test marks 12–16 % of the triangles, about 5 m² of them
vertical. They are kept closure faces of the disjoint solids: the backs of the
blocks and the skirt behind them, the skirt behind the steps, the shell's
underside on the ground, and the backs of the canopy, the lamp and the meter's
box 2 mm off the wall. There are no partitions inside the cabin.

## Known simplifications

- The ribs, casings, frames, grilles, the forklift pockets, the fan's guard, the
  meter's door and the grating are texture; the grating is opaque.
- Nothing is modelled behind the glass, and nothing under the floor but the
  skirt.
- The flue has a rain cap over a closed end, not an open mouth: it is a thin
  pipe, not a chimney stack.
- The rail has no balusters, and no handrail on the wall's side.

## Texture set

Six 1024² PNGs: three albedos, one ORM, one normal map, one emission mask.
Painted by `facade_atlas.py` with `scripts/mill_kit.py`, 4× supersampled.

- **Density:** 64 texels/m on walls, roof, steps and bench. Deviation: 96 on the
  heat pump's face, the meter's box and the lamp, whose artwork is small.
- **Layout:** each wall is one picture from the ground to the roof, its openings
  in place, so nothing repeats and each wall is stained in its own way; the roof
  is another. Then the small faces and flat patches of 60 × 44 px. About a third
  of the sheet is free. Gutters of 6 px or more, filled by `atlas.pad()`.
- **Relief:** ribs 14 mm every 0.125 m, corner flashings 16 mm over the sheet,
  casings 20 mm, frame flanges 15 mm, forklift pockets −30 mm, felt laps 4 mm.
- **Peat dust:** `weathering.py`'s settled-dust field in peat's brown (sRGB
  116, 86, 68), fading out 0.6 to 1.2 m up the walls, on sills, door foot, steps,
  roof and level tops; darker, as wet peat, along the skirt's foot. Glass and
  the lamp stay clean.
- **Mips:** level 2 rendered at 34 m on `LOD2`, levels 3 and 4 at 69 m on `LOD3`.
  Walls, casings, corner flashings and glass hold through level 3; at level 4 the
  mullions blur into the panes. The ribs fade evenly, without moiré.

## Glazing treatment

Painted with `scripts/glazing.py`: `rooms()` by day, `night_rooms()` by night.
Base colour sRGB 58 as measured by the validator (0.038 linear) in every variant,
0.31 of the trim's, roughness 0.08, metallic 0. Casings and frames take the edge
colour, as on the set's other buildings.

## Variant list

The peat works' colours (`PEAT` in `scripts/mill_kit.py`), shared with the hall
and the fuel tank. Steel, glass, concrete, felt and dust stay.

- `light_grey` (default): light grey sheet, blue-grey edges, casings and door.
- `faded_green`: faded green sheet, dark green-grey edges.
- `dull_red`: dull red sheet, dark grey edges.

## Night lighting

- **Mask:** `_emission.png`, neutral grey rooms by `glazing.night_rooms()` on
  the four windows and the door's light; bound on every tier, factor zero.
- **Luminous fixture:** the lamp by the door, warm white (255, 206, 140), on
  every tier. The brief asks for it. It shares the mask's one control.
- **Reference lit factor:** (1.0, 0.86, 0.62), used in `variants.png`'s night row
  only, in the catalog's setup.
- **Control:** the whole mask at once. Each window has its own texels, but the
  factor is one.
- **Spill:** the renderer's own from the emissive faces; no light is placed.
  Pending in the consumer: intensity, schedule and spill.

## Export

- One material, `turvetyomaan_taukotupa`, on every tier; base colour, ORM
  (occlusion and metallic-roughness), normal map and emission bound by external
  URI, traced in all four files. Exported by `asset_build`'s `export_all()`.
- **Rebuild:** `python3 facade_atlas.py export`, then
  `blender --background --python build.py`.
- **Facts sidecar:** `build.py -- facts`. The footprint is the walls' outline,
  not the skirt's 0.10 m further in. The floor's area is inside walls 0.15 m
  thick.

## Review status

Done here:

- The six views and close views of the steps, the gable and the rear with a
  1.8 m figure; a second pass after critique (more dust on the sheet and less on
  the frame, a rimmed lamp, cleaner level tops).
- The tier comparisons and mips above; every variant by day and night at `LOD0`.
- `scripts/validate_asset.py`; the bindings traced on all four tiers.

Pending in the consumer: tier switches, texture filtering and compression, night
intensity and light spill, frame time.

## Tooling versions

Blender 5.3.1, headless; the MCP addon was not used. Python 3.14.10 with numpy,
scipy and Pillow for the textures.
