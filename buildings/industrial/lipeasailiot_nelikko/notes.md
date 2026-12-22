# lipeasailiot_nelikko

## Style brief

Four liquor tanks (*lipeäsäiliöt*) of a Finnish pulp mill of the 1990s and
later, in one low concrete bund: two low ones at the front, one a step behind
the other, and two tall ones behind them, the first with a darker top. Low cone
roofs, a railing round each, a bridge between each pair, two caged ladders, a
pipe rack along the left side with five pipes of different thickness, and a
small open pump shelter at the front.

The size is read from what does not grow with the tank: 1.2 m courses of
cladding, 1.1 m railings, ladder rungs and a 2.5 m shelter. Finnish and Nordic,
in no particular mill's likeness.

## Category and secondary use

`buildings/industrial/`, as part of a pulp mill. No secondary use.

## Hero/landmark status

**No budget exception.** Every tier is within the ordinary ceilings and the
atlas is 1024².

## Footprint

| | Width (X) × depth (Y) × height |
| --- | --- |
| Bounds, every tier's plan | 11.50 × 24.40 m |
| Height | 13.26 m at `LOD0` and `LOD1`, 13.24 at `LOD2`, 12.74 at `LOD3` |
| Bund, the sidecar's footprint | 11.50 × 24.40 m, wall 0.25 m thick and 0.90 m high |

The bund sets the four sides on every tier; everything else stands inside it.

## Story height

n/a: no occupied floor. The shells are 9.0 and 12.0 m high.

## Door leaf height

n/a: no door. The pump shelter is open at the front, 2.5 m high at its walls.

## Window sills

n/a: no window.

## Eave overhang

None on the tanks. The shelter's roof: 0.18 m in front, 0.11 behind and 0.15 at
the ends.

## Construction

Frame: x along the front from its left end, y back from the front plane, z up;
the pivot is the bund's centre on the ground. Disjoint closed solids in one
mesh, 2 mm apart where they stand on each other (`scripts/mill_build.py`).

| Tank | Middle x, y | Across | Shell |
| --- | --- | --- | --- |
| `low_left` | 3.00, 3.40 | 5.0 m | 9.0 m |
| `low_right` | 8.45, 4.65 | 5.0 m | 9.0 m |
| `tall_front`, darker from 8.4 m up | 7.15, 11.25 | 7.5 m | 12.0 m |
| `tall_rear` | 7.15, 19.95 | 7.5 m | 12.0 m |

- **Tanks:** turned solids of 24, 16, 12 and 8 sides, drawn out a little on
  fewer sides so that they keep their width. A level ledge of 0.42 m, then a
  cone of 0.24 in 1.
- **Railings:** 1.10 m high rings of 12 and 16 sides that leave out the side
  toward the bridge; the bridge's own rails go on from there.
- **Ladders:** `scripts/roof_safety.py`'s lean wall ladder with a cage on
  `tall_front` (left, toward the street) and `low_left` (behind it). The other
  two roofs are reached over the bridges. They face where there is room in the
  bund, not the rear.
- **Pipes:** the rack's beams at 4.2 and 5.7 m, four frames. Radii 0.26 and
  0.15 m down to a valve at each tall tank's foot, 0.18 up the side of
  `tall_front`, 0.12 to `low_left`, 0.07 beside the first frame. All go into the
  ground at the rear end. Two suction lines run to the shelter's pumps.

## Per-tier triangle counts

| Tier | Triangles | Ceiling |
| --- | ---: | ---: |
| `LOD0` | 4,656 | 12,000 |
| `LOD1` | 3,122 | 4,000 |
| `LOD2` | 1,468 | 1,500 |
| `LOD3` | 476 | 500 |

`LOD0`: tanks 1,104, railings 1,088, the two ladders with cages 1,056, pipes and
valves 816, rack 264, shelter 148, bridges 88, lamps 64, bund 28. Nearly half is
thin steel, which is what gives plain cylinders their scale.

## LOD review

Perspective, 1920×1080, front, oblique, rear and eye level, noon and night.

- **50°:** 35, 70 and 120 m. **75°:** 44, 98 and 195 m (1.8, 4 and 8 times the
  24.4 m depth).
- `LOD1` thins the cages and the ladders' rungs.
- `LOD2` keeps the railings' top rails without posts, the ladders' bare rails
  and square pipes; valve wheels, pumps, cages and the thinnest pipe go.
- `LOD3` drops the railings, ladders and three pipes, keeps the bridges, three
  frames of the rack with their outer beam, and closes the shelter with a dark
  face.
- **Biggest step:** `LOD2` to `LOD3` at 120 m and 50°, from behind: the rails
  vanish and the roofs' edges turn eight-sided; 2.2 % of the picture's pixels
  change by more than 24 levels. At 195 m and 75° it is 0.7 %.

## Interior geometry

The validator finds 10–14 % of the triangles hidden, 10 m² of it upright. They
are the undersides that close each solid 2 mm over the bund's floor, the pipes'
ends against the shells and in the ground, and the sides of solids that stand
2 mm apart. Kept: each closes its solid.

## Known simplifications

- Cladding courses, joints, the flashing, the level gauge and the roof hatch
  are texture.
- The railings have no gate at the ladders and no toe boards.
- The rack has no cable tray and the pipes no flanges or hangers.
- `low_right` has no pipe of its own but the suction line; no manholes.

## Texture set

- **Files:** five 1024² PNGs: two albedos, one ORM, one normal map and one
  emission mask, shared by every tier.
- **Density:** 64 texels/m on the bund's wall. Deviations: the cladding 40 up
  the shell and 43 round a tall tank, 65 round a low one, because 12 m of it goes
  once round the sheet; the bund's floor 17; the roofs 26 on a tall tank and 39
  on a low one.
- **Layout:** three bands the width of the sheet that wrap in U (the cladding,
  hung from the roof's edge so that a low tank shows its upper 9 m; the darker
  top; the bund's concrete, every 16 m), then the floor and a roof from above,
  the shelter's sheet, flat patches and the ladders' strip. `atlas.pad()` fills
  the rest.
- **Painting:** `scripts/mill_kit.py` on `scripts/atlas.py` at 4 × 4 samples.
  Weathering by `scripts/weathering.py`: runs under the roof's edge and the laps,
  a splashed foot, stains on the floor under the valves and the pumps.
- **Relief:** laps 8 mm, upright joints 6 mm, the flashing 30 mm, the gauge
  50 mm, the shelter's ribs.
- **Mips:** levels 2, 3 and 4 in both colours, level 2 on `LOD0` and the others
  on `LOD2`. The laps fade at level 4; no colour leaks into the shells. Flat
  patches are sampled at one point and stay on the sharpest level.

## Glazing treatment

n/a: no glass.

## Variant list

The pulp mill's colours (`PULP` in `scripts/mill_kit.py`), on the cladding, the
roofs, the flashings, the shelter and the darker top. Concrete and steel stay.

- `white_grey` (default): off-white cladding, grey top and flashings.
- `sand_brown`: sand cladding, dark brown top and flashings.

Two restrained treatments that match the mill's other buildings of the same
variant name.

## Night lighting

- **Mask:** `_emission.png`, bound on every tier with the factor zero. There is
  no glazing in it.
- **Luminous fixtures:** four warm white lamps (255, 206, 140) from one patch: at
  the shelter's front, under two of the rack's frames and beside the tall
  ladder. `LOD3` keeps three.
- **Reference lit factor:** (1.0, 0.86, 0.62), used in `variants.png`'s night
  row only.
- **Control:** the whole mask at once.
- **Spill:** not simulated. Pending in the consumer: intensity and schedule.

## Export

- One material, `lipeasailiot_nelikko`, on every tier; base colour, ORM
  (occlusion and metallic-roughness), normal map and emission bound by external
  URI. Exported by `asset_build`'s `export_all()`.
- **Rebuild:** `python3 facade_atlas.py export`, then
  `blender --background --python build.py`.
- **Facts sidecar:** `build.py -- facts`. The footprint is the bund's outside; no
  doors, storeys or dwellings.

## Review status

Done here: the six views, raised and eye-level ones; adjacent tiers at both sets
of distances by day and night; the scene with the mill's neighbouring buildings
in both colours; mips 2–4 in both colours; closed edges, signed volume and
folded faces of every exported tier; the bounds of every exported tier;
`validate_asset.py`.

Pending in the consumer: tier switches, filtering and compression, and the
night lighting's intensity.

## Tooling versions

Blender 5.3.1, headless; the MCP addon was not used. Python 3.14 with numpy,
scipy and Pillow for the textures.
