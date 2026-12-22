# puhdistamon_prosessihalli

## Style brief

The process hall (*prosessihalli*) of a small Finnish town's wastewater plant,
built in the 2010s or 2020s: a calm, flat-roofed working building in profiled
sheet on a low concrete foot, a long hall with a taller part over the sludge
containers at its left end.

What says process hall rather than warehouse is the air and the sludge: a duct
runs the length of the roof from the sludge room to two grey odour cylinders at
the right end, a stack takes the cleaned air up, a white sludge silo stands on
legs in a court cut from the rear corner, and a dark box of blowers sits on the
roof over paired louvres. The control room has two windows beside the entrance.
Nordic and generic, in no particular plant's likeness. No sign.

## Category and secondary use

`buildings/industrial/`. Secondary use: the plant's own control room.

## Hero/landmark status

**No budget exception.** Every tier is within the ordinary ceilings and the
atlas is 1024².

## Footprint

| | Width (X) × depth (Y) × height |
| --- | --- |
| Overall | 26.00 × 13.98 × 10.50 m, to the stack's top |
| Hall | 16.55 × 12.20 m, 6.50 m to the coping; a court of 3.65 × 5.20 m cut from its rear right corner |
| Tall part | 7.00 × 12.80 m, 9.00 m to the coping |
| Odour cylinders | two, 2.2 m across, 3.5 m high |
| Silo | 3.0 m across, 8.0 m to its roof's peak, 8.75 m to its filter |

The sides of the plan are set, on every tier, by the tall part's left wall, the
two canopies (front) and the plant's concrete pad (right and rear). The hall's
front wall stands 1.20 m behind the front plane, the tall part's 0.90 m; their
rear walls are 0.58 and 0.28 m inside the rear plane. The pivot is at ground
level on the plan's centre.

## Story height

The hall is one floor on the ground, 6.10 m to the roof, as tanks and filters
need; the usual 3.0–3.3 m does not apply there. The tall part has the container
bay on the ground and the sludge room over it at 5.20 m, above the 4.5 m door,
with 3.40 m to its roof.

## Door leaf height

- **Entrance:** one leaf with a light, 1.0 × 2.1 m, in the hall's front beside
  the tall part (`x` −4.4), under a canopy at 2.62 m.
- **Van door:** 3.5 × 4.0 m, a sectional door with a row of lights, in the
  hall's front, centred at `x` +8.0.
- **Container door:** 4.0 × 4.5 m, the same kind, in the tall part's front,
  centred at `x` −9.5 under a canopy at 4.86 m.
- **Service door:** 1.0 × 2.1 m, no light, in the hall's rear wall (`x` −4.85).

All are at grade and recessed on `LOD0`/`LOD1` (0.20 m, the two large doors
0.30 m) on concrete floor slabs 0.02 m high (`scripts/door_floor.py`). The two
large doors keep their recess and slab on `LOD2`; the rest are painted flat.

## Window sills

- Control room and rear window, 1.6 × 1.2 m: sill 1.00 m, head 2.20 m, level
  with the door leaf.
- Sludge room, 3.6 × 1.2 m, front and left: sill 1.00 m over its floor (6.20 m),
  head 7.40 m.

## Eave overhang

None: flat roofs behind parapets 0.40 m high, flush with the walls.

## Construction

Disjoint closed solids in one mesh, at least 2 mm apart
(`scripts/mill_build.py`), tested on every tier with each solid's signed volume
and closed edges. Nothing is unioned.

- **House:** one closed shell for the hall and the tall part, no wall between
  them inside, with the parapets and the openings cut into it. The hall's sheet
  has upright ribs, the tall part's level ones in two courses.
- **Front:** two flat canopies, a wall lamp, louvres of 2.0 × 1.5 m in pairs
  for the blowers, and yellow bollards beside the large doors and before the
  cylinders.
- **Roof:** the plant box, 6.0 × 4.0 × 2.0 m with louvres all round; five cowls.
- **The foul air's way:** a 0.5 m duct on trestles from the tall part's wall,
  over the parapet down into the first cylinder, across to the second at the
  foot, up and back over the roof to the fan, and into the stack, 0.7 m across,
  4.0 m over the hall's coping, with three stays. The stack is open at the top,
  its flue sunk 1.0 m.
- **The sludge's way:** a jacketed 0.3 m pipe along the roof and over the court
  to the silo's roof. The silo has a hopper on four braced legs, a ring of
  railing, a filter, a caged ladder, and a discharge screw under it.
- **The way up:** a wall ladder on the hall's rear wall, 6.5 m and so without a
  cage, and a second from the hall's roof to the tall roof
  (`scripts/roof_safety.py`, lean). The roofs are flat, so there is no roof
  ladder or walkway. The rainwater runs down inside: no downpipes.

## Per-tier triangle counts

| Tier | Triangles | Ceiling |
| --- | ---: | ---: |
| `LOD0` | 4,170 | 12,000 |
| `LOD1` | 2,970 | 4,000 |
| `LOD2` | 1,492 | 1,500 |
| `LOD3` | 494 | 500 |

`LOD0`: house 548, canopies, lamps and bollards 324, plant box 48, cowls 580,
ducts, fan and stack 592, sludge pipe 144, cylinders and silo 952, ladders 982.
What each tier gives up:

- `LOD1`: sides of the round parts (silo 24 to 16), every other rung and hoop,
  the trestles' legs (plain blocks).
- `LOD2`: the depth of windows, louvres and small doors; the canopies' lamps;
  the silo's braces, discharge and cabinet; the stack's stays; the duct's
  collar and the link at the cylinders' foot; two trestles; silo 12-sided.
- `LOD3`: all openings flush, paired louvres as one; lamps, bollards, ladders,
  the silo's railing and filter, the trestles and the fan's frame; the cowls are
  low pyramids, the ducts have 4 sides, the cylinders 5, the silo 8.

The bollards stay through `LOD2`: their yellow is the front's one bright colour.

## LOD review

Exported tiers, `scripts/review_asset.py`, perspective, 1920×1080, back faces
culled; front, oblique (30° up) and raised rear, and at 75° the front and the
oblique view again from an eye height of 1.7 m.

| Pair | Distance at 50° | Distance at 75° |
| --- | ---: | ---: |
| `LOD0`/`LOD1` | 35 m | 47 m |
| `LOD1`/`LOD2` | 70 m | 104 m |
| `LOD2`/`LOD3` | 120 m | 208 m |

The first column is the table's distances; the second 1.8, 4 and 8 times the
26 m length, for a consumer that switches by screen size. By day under a front
and a rear sun in both, and at 50° also by night. Pixels that differ by over 60
of 255 levels, the most in any daytime view:

| Pair | 50° | 75° |
| --- | ---: | ---: |
| `LOD0`/`LOD1` | 297 | 39 |
| `LOD1`/`LOD2` | 316 | 23 |
| `LOD2`/`LOD3` | 496 | 20 |

- **`LOD0`/`LOD1`:** trestles, rungs and hoops only.
- **`LOD1`/`LOD2`:** the louvres and small windows lose their edge shadow, and
  the space under the silo clears. By night the lit panes shift by their lost
  recess at 70 m, up to 383 pixels in the oblique view.
- **`LOD2`/`LOD3`:** the visible one at 120 m. The van door loses its shadow,
  the silo its railing, the bollards go; by night the two small lamps go out
  and the doors' lights shift a little. Accepted: at 208 m it does not show, and
  a later switch hides it at 50° too.

## Interior geometry

The validator's sampled test marks 8–12 % of the triangles, at most 10 m² of
them vertical. They are kept closure faces of the disjoint solids: the
undersides and feet of the plant box, the cowls, the fan, the cylinders, the
silo's legs and the pad 2 mm over the surface below, the backs of the canopies
and lamps, the plant box's top under its cap, and pipe ends at the walls. There
are no partitions inside the house.

## Known simplifications

- The sheet's ribs and joints, the foot, frames, casings, mullions, louvre
  blades, duct flanges and the cylinders' hoops and hatches are texture.
- Nothing is modelled behind the glass or the doors.
- The ducts and the sludge pipe stop 2 mm short of the walls and vessels they
  enter; only the duct's exit from the tall part has a collar.
- The parapets have no railing or gate at the ladders, and the plant box no
  door.
- The silo's rail has a top bar and posts only.

## Texture set

Six 1024² PNGs: three albedos, one ORM, one normal map, one emission mask.
Painted by `facade_atlas.py` with `scripts/mill_kit.py`, 4× supersampled.

- **Density:** 64 texels/m along the walls and for the doors, windows and
  louvres. Deviations: up the wall 42 on the hall and 48 on the tall part, where
  the sheet is uniform; the roof felt 20 × 9; the plant box 40; the silo 40 and
  the cylinders 44 up their shells.
- **Layout:** full-width bands that wrap in U every 16 m (the hall's wall from
  the ground up, the tall part's course, felt, duct), then the pictures, the
  round shells on their sides (half their girth, mirrored, so no seam) and flat
  patches. Gutters of about 6 px, filled by `atlas.pad()`.
- **Relief:** ribs 35 mm, one every 0.25 m, flashings 45–50 mm, duct flanges
  30 mm, hoops 25–30 mm, louvres −20 to −30 mm, casings 20 mm.
- **Mips:** levels 3 and 4 rendered at 60 m on `LOD0` and `LOD3`. The ribs
  blur into a plain wall at level 4; trim, glass, felt and the round shells keep
  their tone, with no leaks or dark seams.

## Glazing treatment

Painted with `scripts/glazing.py`: `rooms()` by day, `night_rooms()` by night.
Mean base colour sRGB (56, 60, 62) in every variant, roughness 0.10 over the
panes' texels (0.08 painted), metallic 0; the validator measures 0.041 linear,
0.30 of the trim's.

## Variant list

The colours of the water works and wastewater set (`WATER` in
`scripts/mill_kit.py`), so one name dresses the whole plant; the hall is in the
set's sheet colour, not its boards. Glass, concrete, felt, the white silo, the
grey cylinders and the bollards stay.

- `greyed_pine` (default): light grey sheet, dark grey trim and doors; stands
  beside the set's greyed pine fronts.
- `dark_boards`: dark grey sheet, graphite trim, lighter doors.
- `light_cassette`: grey-blue sheet, slate trim.

Three uniform treatments of one industrial installation.

## Night lighting

- **Mask:** `_emission.png`, neutral grey rooms by `glazing.night_rooms()` on
  the windows, the entrance's light and the large doors' lights; bound on every
  tier with the factor zero.
- **Luminous fixtures:** warm white lamps (255, 206, 140), one flat patch of
  the mask: under both canopies (`LOD0`/`LOD1`), over the van door and the
  service door, and on the hall's right wall and in the court
  (`LOD0`–`LOD2`). They share the mask's one control.
- **Reference lit factor:** (1.0, 0.86, 0.62), used in `variants.png`'s night
  row only.
- **Control:** the whole mask at once; windows of one kind share a picture.
- **Spill:** not simulated. Pending in the consumer: intensity and schedule.

## Export

- One material, `puhdistamon_prosessihalli`, on every tier; base colour, ORM
  (occlusion and metallic-roughness), normal map (scale 1) and emission bound by
  external URI. Exported by `asset_build`'s `export_all()`.
- **Rebuild:** `python3 facade_atlas.py export`, then
  `blender --background --python build.py`.
- **Facts sidecar:** `build.py -- facts`. The footprint is the house's outer
  walls, without the canopies, the pad and what stands on it.

## Review status

Done here:

- The six views and close views of the entrance, the roof, the court and the
  plant at the right end with a 1.8 m figure; a second pass after critique (the
  duct's collar, the louvred fan).
- The tier comparisons above; mips; every variant by day and night at `LOD0`.
- `scripts/validate_asset.py`; the bindings traced on all four tiers.

Pending in the consumer: tier switches, texture filtering and compression, night
intensity and light spill, frame time.

## Tooling versions

Blender 5.3.1, headless; the MCP addon was not used. Python 3.14.10 with numpy,
scipy and Pillow for the textures.
