# soodakattila_piippu

## Style brief

The recovery boiler house (*soodakattila*) of a Finnish pulp mill of the 1990s
and later, with its stack (*piippu*): a tall, almost blank box of pale sheet
panels on a darker ribbed foot, a grey field set back in the middle of each
side, and a stair and lift shaft that stands proud of the front and rises over
the roof. At its right the flue gas filter hangs on a concrete frame, and in
front of that stands a plain concrete stack with a black top; two thick bent
ducts carry the gas from the house to the filter and on to the stack.

The size is read from what does not grow with the building: 1.2 m panel
courses, 1.2 m windows, 2.1 m doors and 1.1 m railings. The windows are few and
scattered, never a ribbon or a grid, so it is not taken for offices. Finnish
and Nordic, in no particular mill's likeness.

## Category and secondary use

`buildings/industrial/`, as part of a pulp mill. No secondary use.

## Hero/landmark status

**No budget exception.** Every tier is within the ordinary ceilings and the
atlas is 1024².

## Footprint

| | Width (X) × depth (Y) × height |
| --- | --- |
| Overall | 23.00 × 16.60 × 58.00 m, the rod on the stack the highest |
| Boiler house | 15.00 × 15.00 m, 34.00 m high |
| Stair and lift shaft | 3.00 × 5.00 m, 37.00 m high, 0.50 m proud of the front |
| Filter | 7.00 × 8.60 m, casing 5.60 to 17.00 m |
| Stack | 4.00 m across at the foot, 3.00 m at the top, 56.00 m; plinth 4.80 m, platform 5.30 m |

The sides are set, on every tier, by the house's left wall, the shaft's front
and the filter's right and rear walls. The pivot is at ground level on the
plan's centre.

## Story height

Two floors stand in the 8 m foot, at 0 and 4.00 m. They are 0.7 m over the usual
3.3 m, as a process building's floors with pipes and cable racks under the
ceiling are. Above them is the boiler hall, one room with grated galleries round
the boiler; those are not counted as storeys. The windows higher up light the
galleries and the stairs.

## Door leaf height

- **Entrance:** 1.0 × 2.1 m, front, beside the shaft, under a small canopy; a
  light in the leaf, no fanlight.
- **Service door:** 3.0 × 3.0 m, front, a sectional door with a row of lights.
- **Roof door:** 1.0 × 2.1 m, from the shaft onto the roof; painted flat on every
  tier that has it and not in the facts sidecar, which lists ground doors.

The two at the ground are recessed on `LOD0`/`LOD1` (0.25 and 0.40 m) on
concrete floor slabs 0.02 m high (`scripts/door_floor.py`) and painted flat
after that. The left side has no door: the neighbouring plant stands close to it.

## Window sills

All windows are 1.2 × 1.2 m.

- Ground floor: one, at the rear, sill 1.20 m, head 2.40 m.
- First floor: sill 5.00 m, 1.00 m over its floor, head 6.20 m.
- Above: each takes the place of one 1.2 m panel, so its sill lies on a panel
  joint (9.20 to 30.80 m).

The louvres are 2.4 × 1.2 m and flat.

## Eave overhang

None: a flat roof behind a flashing flush with the wall.

## Construction

Disjoint closed solids in one mesh, at least 2 mm apart
(`scripts/mill_build.py`), tested on every tier for closed edges, signed volume
and faces folded back on their neighbours. Nothing is unioned.

- **House and shaft:** one solid. The middle field stands back 0.30 m between
  8.00 and 28.40 m on all four sides and on every tier. The roof lies 0.35 m
  behind the flashing, flush with it on `LOD3`.
- **Stack:** one turned solid with a straight taper, open round a dark flue 1 m
  deep on every tier. Its sides are 24, 16, 12 and 8 by tier, each polygon drawn
  slightly outside the circle so that the stack does not grow thinner at a
  switch. Black from 44 m. On `LOD3` the platform is part of the same solid.
- **Ring platform:** an octagon at 42.00 m with a rail at 1.10 m, three red
  lamps, and two lamps under it.
- **Filter:** a panelled casing on six concrete columns (four on `LOD3`) with a
  brace in each open bay, two hoppers over a screw, three rectifier boxes and a
  railing on the roof, on a concrete slab 0.02 m high.
- **Ducts:** 2.20 m across, swept, their corners cut on `LOD0`/`LOD1`, with a
  plate where they meet a wall or a roof. The end at the stack is fitted to the
  round side, 2 cm off it.
- **House's roof:** a railing, a fan house and two hooded fans.

### Roof access

- **House:** by the stair shaft's own door onto the roof, so the house has no
  wall ladder.
- **Filter:** a caged wall ladder on its front, by the left column. Its right and
  rear walls stand on the plan's edges, and at the left the gap to the house is
  1 m.
- **Stack:** a caged ladder up the back to the platform, through a hatch, and
  another from there to the top.

## Per-tier triangle counts

| Tier | Triangles | Ceiling |
| --- | ---: | ---: |
| `LOD0` | 8,470 | 12,000 |
| `LOD1` | 3,832 | 4,000 |
| `LOD2` | 1,134 | 1,500 |
| `LOD3` | 498 | 500 |

At `LOD0` the three caged ladders take 4,710, the railings and roof parts about
1,300 and the house 978. `LOD3` spends 104 on the house, 124 on the stack with
its platform, 116 on the filter, 66 on the ducts, 60 on the roof and 28 on the
lamps and the rod.

## LOD review

Perspective, 1920 × 1080, back faces culled, adjacent tiers from the front,
oblique, grazing and from eye level (1.7 m), by day and by night:

| Switch | 50° vertical FOV | 75° (1.8, 4 and 8 × 58 m) |
| --- | ---: | ---: |
| `LOD0` → `LOD1` | 35 m | 104 m |
| `LOD1` → `LOD2` | 70 m | 232 m |
| `LOD2` → `LOD3` | 120 m | 464 m |

- `LOD0` → `LOD1`: 24 sides become 16, every second railing post goes, the
  hatch closes, the ladders have fewer rungs and hoops.
- `LOD1` → `LOD2`: windows and doors go flat, and the walls become one picture
  each, so the foot's ribs soften to a flat tone. The knee rails, posts, rungs and
  hoops go; top rails and the ladders' stiles stay; the ducts' corners become
  plain mitres. This is the most visible step: at 70 m and 50°, seen side by
  side, the ribs and the ducts' corners change.
- `LOD2` → `LOD3`: the ladders, the railings of the platform and the filter, the
  braces, the middle columns, the canopy and the stack's plinth go; the three
  rectifiers become one box; the lamps become small pointed solids. The house's
  top rail stays.
- The set-back fields, the shaft's step, the platform, the black top, the open
  flue, both ducts, the red lamps and the lit windows keep their places on every
  tier.

Seen with the mill's cooking plant and log intake from about 140 m, 560 m and
eye level in both colours. Not measured in a consumer.

## Interior geometry

The validator counts 769 of `LOD0`'s 8,470 triangles (9.1 %) as hidden, 201 on
`LOD1`, 142 on `LOD2` and 45 on `LOD3`. They are closure faces between solids
2 mm apart: the fan house's floor on the roof, the ducts' ends and plates, and
the columns' tops under the filter. They are kept because they close each solid.
Nothing is modelled inside the house, the filter or the ducts.

## Known simplifications

- The railings have no toe boards and the platform's hatch no gate.
- The platform is a solid plate; its grating is a flat colour.
- The panels' joints, the foot's ribs and the ducts' laps are texture.
- The louvres are flat.
- No pipes between this house and its neighbours, and no steam or smoke.

## Texture set

- **Files:** five 1024² PNGs: two albedos, one ORM, one normal map and one
  emission mask, shared by every tier.
- **Density:** 64 texels/m on the openings and along the foot. Deviations, all
  because 34 m of wall and 56 m of stack have to share one sheet: the panels 61
  up the wall and 28 across; the foot 18 up; the stack's concrete 64 up and 14
  round; its black top 64 up and 7 round; the felt 64 by 6; the whole walls of
  the far tiers 10.
- **Layout:** the panels, the field's panels and the concrete lie on their side
  and wrap along the height (every 14 courses, 16.80 m, on the walls and 16 m on
  the stack), so a strip of wall 3 m wide is one face from the foot to the
  flashing, and neighbouring strips start at different courses. Round the stack
  the picture runs there and back, which leaves no seam. Then the foot, the black
  top, the felt, single pictures, flat patches and whole walls for `LOD2` and
  `LOD3`. `atlas.pad()` fills the rest.
- **Painting:** `scripts/mill_kit.py` on `scripts/atlas.py` at 4 × 4 samples.
  Weathering by `scripts/weathering.py`: with height on the foot, noise only on
  the panels and the concrete, which repeat up the wall.
- **Relief:** panel joints, the foot's ribs, casings, lift joints and door
  panels; the glass is flat.
- **Mips:** levels 2, 3 and 4 rendered on `LOD0`, `LOD2` and `LOD3` in both
  colours. Levels 2 and 3 keep every window and edge. At level 4 the far tiers'
  windows dissolve; their walls reach it face-on only at about 1,100 m at 75°,
  where a window is about one pixel. Oblique walls get there sooner.

## Glazing treatment

`scripts/glazing.py`'s `rooms()` on every pane. Measured base colour sRGB 59 in
`white_grey` and 56 in `sand_brown`, 0.27 and 0.29 of the trim's linear level;
roughness 0.08 in the panes, metallic 0.

## Variant list

The pulp mill's colours (`PULP` in `scripts/mill_kit.py`), on the panels, field,
ducts, trim, doors and foot. Concrete, the black top, felt and steel stay.

- `white_grey` (default): off-white panels, grey field and foot.
- `sand_brown`: sand panels, light brown field, dark brown foot and trim.

Two restrained treatments, each uniform: the plant is one large installation
and matches the mill's other buildings of the same variant name. There is no
sign; its colour slot paints the field.

## Night lighting

- **Mask:** `_emission.png`, neutral grey rooms by `glazing.night_rooms()` on
  the windows and the doors' lights; bound on every tier with the factor zero.
- **Luminous fixtures:** warm white lamps (255, 206, 140) over the service door,
  under the canopy and under the ring platform, and red obstruction lamps (255,
  44, 26), three on the platform and three on the rim, each colour in its own
  patch, and in the far tiers' pictures. They share the mask's one control.
- **Reference lit factor:** (1.0, 0.86, 0.62), used in `variants.png`'s night
  row only.
- **Control:** the whole mask at once; all windows share one picture.
- **Spill:** not simulated. Pending in the consumer: intensity and schedule.

## Export

- One material, `soodakattila_piippu`, on every tier; base colour, ORM
  (occlusion and metallic-roughness), normal map and emission bound by external
  URI. Exported by `asset_build`'s `export_all()`.
- **Rebuild:** `python3 facade_atlas.py export`, then
  `blender --background --python build.py`.
- **Facts sidecar:** `build.py -- facts`. The footprint is the outer walls of
  the house with its shaft; the filter and the stack stand outside it. Its two
  storeys are 197 m² each, inside the walls and less the shaft.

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
