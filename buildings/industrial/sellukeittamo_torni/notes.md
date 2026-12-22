# sellukeittamo_torni

## Style brief

The cooking plant (*sellukeittämö*) of a Finnish pulp mill of the 1990s and
later: a continuous digester in the open, an insulated steel vessel on a
concrete ring, narrower above than below and ringed by five galleries. Beside
it rises the shaft that lifts the chips, with the feeder house on top and a
screw across to the vessel's crown. A low washing building of grey concrete
elements stands in an L round the foot, two steel towers on a plinth at the
right front corner, and a few bent pipes tie the parts together.

What makes it a pulp mill is the stepped line of the galleries next to the
plain shaft, so every tier keeps both. It has few parts, each at its true size:
the scale is read from the doors, the railings and the ladders. Finnish and
Nordic, in no particular mill's likeness.

## Category and secondary use

`buildings/industrial/`, as part of a pulp mill. No secondary use.

## Hero/landmark status

**No budget exception.** Every tier is within the ordinary ceilings and the
atlas is 1024².

## Footprint

| | Width (X) × depth (Y) × height |
| --- | --- |
| Overall | 20.50 × 17.20 × 41.00 m, the obstruction lamps the highest |
| Washing building | an L, 19.50 × 16.20 m, 10.60 m high; arms 6.40 and 5.80 m deep |
| Digester | 5.20 m across below, 4.40 m above, on a ring 5.90 m across; top 38.00 m |
| Lift shaft | 3.00 × 3.00 m; feeder house 4.60 × 3.60 m, 37.20 to 40.30 m |
| Steel towers | two, 4.50 m across, top 17.00 m |

The sides are set, on every tier, by the chip culvert's mouth (left), the
towers' plinth (right and front) and the washing building's rear wall. The
pivot is at ground level on the plan's centre.

## Story height

The washing building has three floors at 0, 3.50 and 7.00 m, its roof at
10.25 m behind a coping at 10.60 m. The storeys are 0.2 m over the usual 3.3 m,
as process floors with pipes under the ceiling are. The digester, the shaft and
the towers have no storeys; the galleries are not floors.

## Door leaf height

- **Entrance:** 1.0 × 2.1 m, front, under a small canopy; a light in the leaf,
  no fanlight.
- **Service door:** 3.0 × 3.0 m, front, a sectional door with a row of lights.
- **Exit:** 1.0 × 2.1 m, no light, in the right end wall by the rear corner:
  the rear wall stands on the plan's edge.

All are recessed on `LOD0`/`LOD1` (0.25, 0.40 and 0.25 m) on concrete floor
slabs 0.02 m high (`scripts/door_floor.py`) and painted flat after that.

## Window sills

All windows are 1.2 × 1.2 m.

- Ground floor: one, sill 1.20 m, head 2.40 m.
- Upper floors: sills 4.40 and 7.90 m, 0.90 m over their floor; heads 2.10 m
  over it, level with a door leaf.
- Feeder house: sill 38.20 m, 1.00 m over its floor.

They are few and scattered, as in a process building.

## Eave overhang

None: a flat roof behind a coping, which is flush with the wall.

## Construction

Disjoint closed solids in one mesh, at least 2 mm apart
(`scripts/mill_build.py`), tested on every tier with each solid's signed volume
and closed edges. Nothing is unioned.

- **Digester:** one turned solid. Its sides are 24, 12, 8 and 8 by tier, and
  each polygon is drawn slightly outside the circle so that its outline is on
  average as wide as the round vessel's: the tower does not grow thinner at a
  switch. Shaded smooth round, sharp at its rings. It narrows between 20.6 and
  22.6 m.
- **Galleries:** decks at 11, 17, 23, 29 and 35 m, octagons on every tier, 7.4 m
  across and 6.8 m on the narrow part, 0.20 m thick, with a rail at 1.10 m, a
  knee rail and posts.
- **The way up:** a caged ladder from each gallery to the next, in turn on two
  sides, through a hatch in the deck; from the washing building's roof two
  steps lead to the first gallery, and a caged wall ladder on the left wall
  leads to the roof.
- **Shaft:** joined to the two narrower galleries by short bridges. Its house
  carries two red obstruction lamps.
- **Towers:** on a common plinth 0.50 m high, each with a railed platform; a
  bridge from the second gallery reaches the rear one.
- **Pipes:** four, swept with mitred bends: the relief line, a circulation loop,
  the blow line and a line to the washing building.
- **Chip culvert's mouth:** a concrete frame on the left plane, `x = -10.25` in
  the exported frame, z −1.20 to +1.80, y 0 to 2.40, with a dark opening
  2.40 × 1.80 m inside a frame 0.30 m wide. Closed on every tier.

## Per-tier triangle counts

| Tier | Triangles | Ceiling |
| --- | ---: | ---: |
| `LOD0` | 7,492 | 12,000 |
| `LOD1` | 3,988 | 4,000 |
| `LOD2` | 1,490 | 1,500 |
| `LOD3` | 498 | 500 |

At `LOD0` the railings and the caged ladders take the most. The three farther
tiers use their ceilings nearly whole: seven railed platforms and five round
bodies repeat at every tier, and there is no room for another part there.

## LOD review

Perspective, 1920 × 1080, back faces culled, adjacent tiers from the front,
oblique, grazing and from eye level (1.7 m), by day and by night:

| Switch | 50° vertical FOV | 75° (1.8, 4 and 8 × 41 m) |
| --- | ---: | ---: |
| `LOD0` → `LOD1` | 35 m | 74 m |
| `LOD1` → `LOD2` | 70 m | 164 m |
| `LOD2` → `LOD3` | 120 m | 328 m |

- `LOD0` → `LOD1`: 24 sides become 12, every second railing post goes, the
  hatches close and the ladders stop under the decks with fewer rungs.
- `LOD1` → `LOD2`: the knee rails, posts, rungs and cages go; the top rails and
  the ladders' stiles stay. Windows and doors go flat.
- `LOD2` → `LOD3`: the railings, ladders, bridges, canopy and the pipes' level
  runs go, and the culvert becomes a painted box; the vessel and its five decks become one solid. At 120 m and 50° the
  rails' disappearance can be seen when the tiers are laid side by side; it is
  the most visible step. At 328 m and 75° the galleries' lamps are fainter on
  `LOD3`, where they are painted flat under the decks.
- The five discs, the shaft, the feeder house, the screw, both towers, the red
  lamps and the lit windows keep their places on every tier.

At 600 m `LOD3` still reads as a shaft beside a tower with five rings. Not
measured in a consumer.

## Interior geometry

The validator counts 886 of `LOD0`'s 7,492 triangles (11.8 %) as hidden, 347 on
`LOD1`, 202 on `LOD2` and 27 on `LOD3`. They are closure faces between solids
2 mm apart; the largest are the culvert's back against the wall, the plinth's
top and the towers' bottoms where they meet, and the ends of the shaft. They are kept because they
close each solid. Nothing is modelled inside the building or the vessels.

## Known simplifications

- The culvert ends in a dark face; no conveyor is modelled behind it.
- The railings have no toe boards, and the ladders' hatches no gates.
- The decks are solid plates; their grating is a flat colour.
- The cladding's laps and rivets and the sheet's ribs are texture.
- The towers have no ladders of their own: the bridge serves them.
- No steam or smoke.

## Texture set

- **Files:** five 1024² PNGs: two albedos, one ORM, one normal map and one
  emission mask, shared by every tier.
- **Density:** 64 texels/m on the openings and across the walls. Deviations, all
  because 38 m of tower has to share one sheet: the concrete 28 up the wall; the
  cladding 40 up the vessel and once round it, so 63 to 74 across; the ribbed
  sheet 64 across its ribs and 32 along them (about 7 along the shaft from
  `LOD1` on, where one length of sheet covers it and its joints go); the felt 64
  by 8; the whole walls of the far tiers 13, a far tower's side 10.
- **Layout:** three full-width bands that wrap in U (concrete, cladding, felt),
  a shelf of pictures (doors, sheet, window, louvre, floor slabs), flat patches,
  a shelf of whole walls composed from the pictures above for `LOD2` and `LOD3`,
  and the ladders' paint on rows of its own. The cladding is 6 m high, the
  distance between two galleries, and starts anew at each. `atlas.pad()` fills
  the rest.
- **Painting:** `scripts/mill_kit.py` on `scripts/atlas.py` at 4 × 4 samples.
  Weathering by `scripts/weathering.py`: with height on the washing building,
  noise only on the cladding, which repeats up the tower.
- **Relief:** the elements' joints (15 mm), the cladding's laps (8 mm), the
  sheet's ribs, casings, coping and door panels; the glass is flat.
- **Mips:** levels 2, 3 and 4 rendered on `LOD0`, `LOD2` and `LOD3` in both
  colours. Levels 2 and 3 are clean. At level 4 the flat patches (the platforms'
  tops) take a neighbour's tint and the far tiers' windows dissolve. Neither
  should show in use: a patch's faces sample one point, so they stay at level 0,
  and the far walls reach level 4 face-on only at about 870 m at 75° (1,400 m at
  50°), where a window is about one pixel. Oblique walls get there sooner.

## Glazing treatment

`scripts/glazing.py`'s `rooms()` on every pane. Mean base colour sRGB 48, 52,
54; mean roughness 0.11, metallic 0; darker than the casing in both colours.

## Variant list

The pulp mill's colours (`PULP` in `scripts/mill_kit.py`), on the sheet, the
cladding, trim, doors and painted foot. Concrete, felt and steel stay.

- `white_grey` (default): off-white sheet, pale grey cladding, grey trim.
- `sand_brown`: sand sheet, warm grey cladding, dark brown trim.

Two restrained treatments, each uniform: the plant is one large installation
and matches the mill's other buildings of the same variant name.

## Night lighting

- **Mask:** `_emission.png`, neutral grey rooms by `glazing.night_rooms()` on
  the windows and the doors' lights; bound on every tier with the factor zero.
- **Luminous fixtures:** warm white lamps (255, 206, 140) under each gallery on
  the front and the right and over the service door, and the red obstruction
  lamps (255, 44, 26) over the feeder house, each colour in its own patch, and
  in the far tiers' pictures. They share the mask's one control.
- **Reference lit factor:** (1.0, 0.86, 0.62), used in `variants.png`'s night
  row only.
- **Control:** the whole mask at once; all windows share one picture.
- **Spill:** not simulated. Pending in the consumer: intensity and schedule.

## Export

- One material, `sellukeittamo_torni`, on every tier; base colour, ORM
  (occlusion and metallic-roughness), normal map and emission bound by external
  URI. Exported by `asset_build`'s `export_all()`.
- **Rebuild:** `python3 facade_atlas.py export`, then
  `blender --background --python build.py`.
- **Facts sidecar:** `build.py -- facts`. The footprint is the washing
  building's outer walls. Its three storeys are 153 m² each, inside the walls
  and less the lift shaft.

## Review status

Done here: the six views, raised and eye-level ones; adjacent tiers at both sets
of distances by day and night; the tower at 600 m; mips 2–4 in both colours;
signed volume and edge winding of every exported tier (all solids closed and
facing outward); the bounds of every exported tier; `validate_asset.py`.

Pending in the consumer: tier switches, filtering and compression, and the
night lighting's intensity.

## Tooling versions

Blender 5.3.1, headless; the MCP addon was not used. Python 3.14 with numpy,
scipy and Pillow for the textures.
