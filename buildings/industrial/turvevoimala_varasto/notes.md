# turvevoimala_varasto

## Style brief

The A-frame fuel store (*polttoainevarasto*) of a Finnish peat-fired plant's fuel
side, of the 1980s to 2010s: a low concrete wall, two plain sheet slopes at 45
degrees and, along the ridge, a housing for the belt that fills the store. Screws
under the floor empty it, so louvres of a basement stand low along the front. Used
and dusty, not derelict: sheets have been changed, laps and fixings have rusted,
peat lies under the housing, behind the snow guards and at the foot of the walls.

**The size is not from a measured building.** The form follows general practice for
such stores; its 30 × 18 × 12 m were chosen to go with the set. No sign.

## Category and secondary use

`buildings/industrial/`. No secondary use.

## Hero/landmark status

**No budget exception.** Every tier is within the ordinary ceilings and the atlas is
1024².

## Footprint

30.00 × 17.90 m overall, 12.00 m high. The walls stand on 29.40 × 16.84 m (x ±14.70,
z ±8.42), which is the sidecar's footprint. The roof and the housing set the length;
the basement louvres' faces (z +8.95) and the wall ladder's rails (z −8.95) set the
depth. The pivot is on the ground at the plan's centre.

## Story height

One floor on the ground, open to the roof: 1.87 m under the slab at the long walls,
8.79 m under the housing. No storeys of 3 m, since it is one heap of fuel.

## Door leaf height

- Personnel doors 1.0 × 2.1 m: the main entrance in the +X gable at z −3.50, a
  service door in the −X gable at z −3.50.
- Vehicle door 3.6 × 4.2 m for a loader, a sectional leaf, in the +X gable at z +3.80.
  It stands off the middle so that a gallery's trestle in front of the gable leaves
  most of it free.
- The hatch in the housing's rear side uses the same 2.1 m leaf, 9.12 m up. It is not
  in the sidecar: nobody reaches it from the ground but by ladder.

All three ground doors are recessed (0.30 and 0.15 m) and stand on 0.02 m slabs.

## Window sills

n/a: no windows but the lights in the doors; the vehicle door's row is 1.60–1.89 m up.

## Eave overhang

0.35 m at the eaves, 0.30 m at the rakes. The eave's underside is 1.52 m over the
ground, just above the concrete's top.

## Construction

Disjoint closed solids in one mesh, at least 1.5 mm apart (`scripts/mill_build.py`),
each tested for closed edges and an outward volume.

- **Roof and housing are one solid.** The housing is `turve_silta.Section` without
  its underside; the slopes' upper edges meet its lower long edges at 9.000 m. The
  slab is 0.21 m thick measured upright, its top at 10.50 − |z| m.
- **Walls** are another solid 2 mm under the slab: concrete to 1.50 m, ribbed sheet
  above it in the gables.
- **Piers:** six on each long wall, every 5 m, 0.70 m wide, leaning from 0.30 m out at
  the foot to 0.16 m at 1.44 m.
- **Basement louvres:** four on the front, 2.40 × 0.75 m, in upstands 0.53 m deep.
- **Gable louvres:** two in the −X gable, 1.6 × 1.2 m, sill 5.30 m.
- **Snow guards** along both eaves, 0.45 m up the slope.

### Docking

- The housing's end faces are upright and flat on x −15.000 and +15.000, 3.000 m
  wide, centred on z 0, from 9.000 to 12.000 m, on every tier.
- The gables' sheet stands 0.30 m behind those planes. Doors' lamps reach x ±14.90,
  the bumper posts 14.94, and nothing passes ±15.000.
- Checked on the exported files, every tier, both ends, with the level gallery and
  the high end of the sloping one (turned 180° at +X): the faces' corners are the
  same points, both areas 9.000 m², gap and overlap 0.0000 m.

### The way up to the housing

At the rear, x −5.0, by `scripts/roof_safety.py`: a wall ladder past the eave; a ladder
up the slope to a small landing at 9.12 m; the hatch in the housing. The climb is 9 m,
so the slope's ladder has the safety cage's hoops from 2.5 m on. A plain vertical wall
ladder cannot reach the housing inside the plan: the slope is in its way at the rear,
and a cage on a gable would pass the docking plane. The kit has the rails' light grey,
as the store has no gutter to match.

## Per-tier triangle counts

| Tier | Triangles | Ceiling |
| --- | ---: | ---: |
| `LOD0` | 1,910 | 12,000 |
| `LOD1` | 1,306 | 4,000 |
| `LOD2` | 708 | 1,500 |
| `LOD3` | 464 | 500 |

`LOD0`: ladders and cage 718, snow guards 528, walls 180, piers 144, landing and hatch
132, posts 72, roof and housing 52, basement louvres 48, lamps 36. The slopes are two
quads each way round, so the count is low for the size.

- `LOD1`: every other rung and hoop, simpler brackets, posts with six sides.
- `LOD2`: openings painted flat but for the vehicle door; the guards one bar without
  brackets, every fourth rung.
- `LOD3`: all openings flat; the ladders' bare rails, no hoops, no railing on the landing.

Roof, housing, walls, piers, louvres, lamps, landing and hatch stay on every tier, and
so do the wall ladder's rails.

## LOD review

Perspective, 1920 × 1080, `scripts/review_asset.py`, back faces culled.

| Pair | 50° | 75° | Largest share of pixels off by over 24 of 255 |
| --- | ---: | ---: | --- |
| `LOD0`/`LOD1` | 35 m | 54 m | 0.03 % (rear, 35 m: rungs, hoops, guard brackets) |
| `LOD1`/`LOD2` | 70 m | 120 m | 0.31 % (rear, 70 m: rungs and guards; left, 70 m: the louvres' shade) |
| `LOD2`/`LOD3` | 120 m | 240 m | 0.15 % (oblique, 120 m, by night: the vehicle door's recess) |

- **Switches:** the table's 35, 70 and 120 m; at 75° about 1.8, 4 and 8 times the 30 m
  length. No override.
- **Views:** front and grazing (12° up), oblique and rear (30° up), both gables level.
  Noon in all of them, light from behind in the 50° front, oblique and rear, night in
  the last pair at 120 m.
- **Visible limits:** at 70 m the gable louvres lose the shadow of their reveal and the
  slope's ladder reads as rails with a few rungs.

## Interior geometry

The validator's test flags 281 of 1,910 triangles on `LOD0` (14.7 %), 111, 85 and 76 on
the later tiers. Kept on purpose:

- the roof slab's underside and the walls' lid, 2 mm apart: each closes its own solid,
  and together they are most of the flagged area;
- the backs and undersides of piers, louvre upstands, lamps, posts, brackets and the
  hatch, 1.5 mm or more off what they stand against.

No partitions and no floor inside.

## Known simplifications

- Ribs, laps, fixings, fibreglass and changed sheets, flashings and louvre blades are
  texture. The fibreglass sheets are opaque and dark at night.
- No gutters, as is usual over a snow-shedding 45° slope with a low eave, and so no
  downpipes.
- The housing's ends are closed sheet, not openings: no belt is modelled.
- The hatch is a leaf 50 mm thick on the housing's sheet, not a recess.

## Texture set

Six 1024² PNGs: three albedos, one ORM, one normal map, one emission mask, painted by
`facade_atlas.py`, 4× supersampled.

- **Density:** 64 texels/m on the walls, the housing and the pictures. Deviations: the
  slopes 34.1 across and 24.5 up the slope; the vehicle door 44.
- **The slopes** take one band whose 1024 columns are their 30 m once, so nothing on
  one repeats. The rear slope is the same picture turned half round, not mirrored: from
  above, a mark is never opposite its twin.
- **The gables** above 2.25 m are courses of the housing's top band, 2.69 m high, each
  shifted along by 5 m; the lines between them are the sheets' laps.
- **Layout:** the housing's side and top; its end face and collar with every picture
  and patch; the walls' foot, which wraps every 16 m; the slope. Gutters of 6 px or
  more, filled by `atlas.pad()`.
- **On the slopes:** sheets a metre wide in two courses, each with its own shade and
  chalking; four bays of fibreglass, one since changed for zinc sheet; two more zinc
  patches and four newer sheets in the old paint; rows of fixings every 1.2 m; about 140
  rust runs from laps and fixings; rain-washed dirt and peat from under the housing.
- **Peat:** `scripts/weathering.py`'s settled-dust field in sRGB (113, 88, 66), as on the
  set's other buildings: by height on the walls' foot, on door heads, ledges and lids.
- **Relief:** ribs 35 mm (scaled to the slopes' density), flashings 20–45 mm, casings
  20 mm, louvre blades 20 mm.
- **Mips:** atlas mips 3 and 4, rendered at 105 and 175 m on `LOD1` and `LOD2`: ribs
  fade evenly; the changed sheets, washed runs and flashings stay; no colour crosses
  from one band to the next.

## Glazing treatment

`scripts/glazing.py`, in the doors' lights only. Mean sRGB (53, 56, 59) in every colour,
roughness 0.08 painted. The casings are (96, 96, 97) or (80, 78, 76) at the darkest,
brighter than the glass.

## Variant list

The peat set's colours (`PEAT` in `scripts/mill_kit.py`), so one name dresses the whole
fuel side. Housing and gables take the main sheet, the slopes the second one.

- `light_grey` (default): light grey sheet, brown slopes, dark grey flashings.
- `faded_green`: chalky green sheet, light grey slopes, greenish dark grey flashings.
- `dull_red`: dull red sheet, light grey slopes, graphite flashings.

## Night lighting

- **Mask:** `_emission.png` marks the lights in the vehicle door and the main entrance,
  neutral grey by `night_rooms()`, and one flat patch, warm white (255, 206, 140), for
  the four lamps over the doors and the hatch. Bound on every tier, factor zero.
- **Reference lit factor:** (1.0, 0.86, 0.62), used in `variants.png`'s night row only.
- **Control:** the whole mask at once.
- **Spill:** not simulated. The long sides have no lamp and stay dark by night. Pending
  in the consumer: intensity, schedule, light on the ground.

## Export

- One material, `turvevoimala_varasto`, on every tier; base colour, ORM (occlusion and
  metallic-roughness), normal map (scale 1) and emission bound by external URI.
  Exported by `asset_build`'s `export_all()`.
- **Rebuild:** `python3 facade_atlas.py export`, then
  `blender --background --python build.py`.
- **Facts sidecar:** `build.py -- facts`. One storey on the ground, three doors, no
  passage.

## Review status

Done here:

- The six views and close views with a 1.8 m figure; one round of changes after critique
  (the slopes read as boards: less shade in the ribs, broad washed runs instead of thin
  ones, more chalking; greyer fibreglass; steel lids on the louvres).
- The joints, measured on the exported files and rendered as a row of three; the tier
  comparisons above; mips; every variant by day and night at `LOD0`.
- `scripts/validate_asset.py`; the bindings on all four tiers.

Pending in the consumer: tier switches, texture filtering and compression, lamp
intensity and light on the ground, frame time.

## Tooling versions

Blender 5.3.1, headless; the MCP addon was not used. Previews rendered by EEVEE on a
software OpenGL driver. System Python with numpy, scipy and Pillow for the textures.
