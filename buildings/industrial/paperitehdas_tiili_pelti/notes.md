# paperitehdas_tiili_pelti

## Style brief

A small Finnish paper mill (*paperitehdas*) of about 1970, still running, with a
reel store of the 1990s and a newer heat recovery tower: brick below, dark
profiled sheet above, flat roofs behind low parapets. A long machine hall runs
along the plot. Before it, from the left, stand the boiler house with its steel
stack, the taller wet end with two pale silos, and the two-storey office; at the
right end the low, blind reel store has the mill's sign and two raised docks.

What says paper mill is on the hall's roof: the machine hood's tall exhaust
beside the heat recovery tower, a silver duct along the front edge with branches
back over the roof, and a crowd of round exhausts over the dry end. In the wall
under it, a pale band of louvres and windows runs between dark piers. In no
particular mill's likeness.

## Category and secondary use

`buildings/industrial/`. The office block is part of the mill; no secondary use.

## Hero/landmark status

**No budget exception.** Every tier is within the ordinary ceilings and the
atlas is 1024².

## Footprint

58.00 × 26.73 m overall, silos' pad, canopies, steps and ladder included, and
27.00 m high to the stack's top.

| House | Width (X) × depth (Y), height |
| --- | --- |
| Machine hall | 42.0 × 16.0 m, 13.0 m |
| Wet end | 10.0 × 13.2 m, 15.5 m; its rear 6.0 m stand on the hall's roof |
| Boiler house | 9.0 × 9.2 m, 8.5 m; the stack to 27.0 m |
| Office | 20.0 × 5.7 m, 7.0 m |
| Reel store | 16.0 × 19.6 m, 8.0 m |

The hall's left wall, the store's right wall, the silos' front and the ladder's
cage at the rear set the plan's four sides on every tier. Slots 1 m wide part
the front houses. The pivot is at ground level on the plan's centre.

## Story height

Office: two floors, 3.30 m from floor to floor. The other houses have one floor
on the ground, as high as their machines: the roof is 12.65 m over it in the
hall, 15.15 m in the wet end, 8.15 m in the boiler house. The reel store's floor
is raised 1.20 m to a lorry's bed, its roof 6.45 m over that.

## Door leaf height

- **Entrance** (main, front, office): a glazed leaf of 1.0 × 2.1 m with a fixed
  light beside it, in an opening of 1.8 × 2.1 m under a small canopy. No
  fanlight.
- **Service doors:** 1.0 × 2.1 m with a narrow light: in the boiler house's
  front, in the hall's rear wall by its left corner, and in the store's front at
  the docks' level, up eight risers of 0.15 m.
- **Docks:** two sectional doors of 2.6 × 2.8 m in the store's front, sills at
  1.20 m, in rubber shelters.

The openings are recessed 0.15 to 0.25 m on `LOD0`/`LOD1` and painted flat after
that. The three at grade stand on concrete slabs 0.02 m high
(`scripts/door_floor.py`).

## Window sills

- Office, ground floor: sill 0.90 m, head 2.30 m, a little over the door leaf.
- Office, upper floor: sill 4.20 m, head 5.60 m, 0.90 and 2.30 m over its floor.
- Machine hall: 7.60 to 9.90 m, a high band that lights the hall and belongs to
  no upper floor. The office's parapet in front of it ends at 7.00 m.

## Eave overhang

None: flat roofs behind parapets, which are flush with the walls.

## Construction

Disjoint closed solids in one mesh, at least 2 mm apart
(`scripts/mill_build.py`); only the duct and its branches are unioned, on
`LOD0`/`LOD1`.

- **Houses:** all five are one closed shell. A wall over a lower roof stops at
  that roof, and every roof lies 0.35 m behind a parapet 0.25 m thick.
- **Walls:** brick to 5.00 m (hall, wet end) or to the coping (boiler house,
  office), on a cast plinth of 0.625 m, eight courses. Sheet above in one or two
  lifts, a flashing at each end. The store is sheet on a concrete foot of
  1.20 m.
- **The band:** bays of 6 m between piers 0.60 m wide, set back 0.18 m on the
  close tiers; in the hall's front over the office, all along the rear, and in
  the left gable.
- **Store's front:** one canopy over both docks and the steps, 2.05 m deep, its
  underside at 4.62 m; bumpers and dock plates; the sign's letters straight on
  the sheet.
- **Steps:** a landing of 1.4 m and a flight along the wall between the docks.
  The rail is on the left going up, the open side: the wall is on the right
  (`scripts/handrails.py`, lean).
- **Silos:** 2.4 m across, 12.0 m high, on one concrete pad, each with a filling
  pipe into the wet end's wall.
- **Hall's roof:** the tower is 4.6 × 5.4 m, to 15.0 m; the hood's exhaust is
  1.5 m across, to 18.0 m, on a box joined to the tower. The duct is 1.2 m
  across, 20 m along the front edge and 6 m back at the right end, with
  branches into the roof, the tower and the exhaust's box. Eleven flared
  exhausts, 0.6, 0.84 and 1.1 m across, stand unevenly over the right half.
- **Round parts** are drawn slightly outside their circle, so that they do not
  grow thinner at a switch. The hood's exhaust and the boiler's stack are open
  round a dark flue 1.0 m deep on every tier.
- **The way up:** a caged wall ladder on the hall's rear wall
  (`scripts/roof_safety.py`, lean). The roofs are flat, so there is no roof
  ladder or walkway. The gutters are inside: no downpipes.

## Per-tier triangle counts

| Tier | Triangles | Ceiling |
| --- | ---: | ---: |
| `LOD0` | 3,512 | 12,000 |
| `LOD1` | 2,650 | 4,000 |
| `LOD2` | 1,294 | 1,500 |
| `LOD3` | 498 | 500 |

At `LOD0` the hall's roof plant takes 1,256, the ladder and handrail 948, the
houses 720, the street's fittings 332, the silos 164 and the stack 92. Large
plain walls need no more. On `LOD3` the houses' steps and parapets take 242, and
the exhaust, tower, duct and stack come before the small exhausts.

## LOD review

Perspective, 1920 × 1080, back faces culled, adjacent tiers from the front (12°
up), raised oblique (30° up), grazing and from eye level (1.7 m), by day and by
night:

| Switch | 50° vertical FOV | 75° (1.8, 4 and 8 × 58 m) |
| --- | ---: | ---: |
| `LOD0` → `LOD1` | 35 m | 104 m |
| `LOD1` → `LOD2` | 70 m | 232 m |
| `LOD2` → `LOD3` | 120 m | 464 m |

- `LOD0` → `LOD1`: the small exhausts have six sides and closed mouths, the
  ladder loses every second rung. Not visible.
- `LOD1` → `LOD2`: openings and the band go flat; the handrail, silo pipes, dock
  plates, bumpers and duct saddles go; the small exhausts taper from the foot.
  At 70 m and 50° the missing pipes, handrail and flares can be seen; at 232 m
  and 75° only side by side.
- `LOD2` → `LOD3`: five of the eleven small exhausts stay; the steps, the
  office's canopy and the lamps become paint; the silos' pad, the tower's fan,
  the short duct between tower and exhaust, the branch to the exhaust's box and
  the ladder's rails go; the wet end's sheet loses its lap. At 120 m and 50°
  the loss of exhausts, steps and pad is plain. At 464 m and 75°, where a metre
  is 1.5 pixels, the thinner crowd is just seen side by side.
- **Distance override:** `LOD3` is meant from about 460 m at 75°, by size, not
  from the usual 120 m.
- The five houses, every parapet, the band's rhythm, the hood's exhaust, tower,
  duct, stack and silos, the docks' canopy, the sign and the lit windows keep
  their places on every tier.

Not measured in a consumer.

## Interior geometry

The validator counts 360 of `LOD0`'s 3,512 triangles (10.3 %) as hidden, 284 on
`LOD1`, 160 on `LOD2` and 34 on `LOD3`. They are closure faces between solids
2 mm apart; the largest are the floors of the tower and of the exhaust's box.
They are kept because they close each solid. Nothing is modelled inside the
houses, and no wall runs on behind another.

## Known simplifications

- Ribs, brick courses, louvre blades, window bars, casings and the letters'
  depth are texture.
- The small exhausts are plain flared pipes, without cowls or stays.
- The parapets have no railing and the ladder no gate.
- The ladder's rung spacing doubles by tier and only the cage's back strap is
  left on `LOD3`, where it holds the plan's rear side.

## Texture set

- **Files:** seven 1024² PNGs: four albedos, one ORM, one normal map and one
  emission mask, shared by every tier.
- **Density:** 64 texels/m on brick, on the grade doors and across the sheet.
  Deviations, all because the walls are long and share one sheet: the sheet 16
  to 43 up the wall, by the lift's height (10 on `LOD3`'s wet end); the hall's
  band 57 by 48; the ribbons 64 by 56; docks and sign 48; the boiler's louvre
  32; the tower 26; the ducts 64 along and 15 round; the silos 11; the felt 13
  by 2; `LOD3`'s three whole fronts 12.
- **Layout:** six full-width bands that wrap in U (brick on its plinth, sheet
  between flashings, the hall's band of three bays, felt, the office's ribbon,
  the ducts), a shelf of pictures (doors, silo, sign) with the flat patches, and
  one of `LOD3`'s fronts, the louvre, the tower and the floor slabs. The bands
  are 9 to 10 texels apart; `atlas.pad()` fills the rest.
- **Painting:** `scripts/brickwork.py` for the brick, `scripts/mill_kit.py` for
  panes, doors and felt, the rest in `facade_atlas.py`; `scripts/atlas.py` at
  4 × 4 samples. Weathering by `scripts/weathering.py`: splash with height on
  the brick's foot, runs and noise elsewhere.
- **Relief:** the sheet's ribs 40 mm and flashings 50 mm, the plinth 30 mm, the
  brick's joints, louvre blades 20 mm, duct laps 8 mm, the letters 120 mm; the
  glass is flat.
- **Mips:** levels 2 (`LOD0`), 3 (`LOD2`) and 4 (`LOD3`) rendered in
  `yellow_brick` and `brown_brick`, raised from the front and the rear. Levels 2
  and 3 are clean. At level 4 `LOD3`'s whole fronts blur: the ribbons fade and
  the sign goes; the bands stay clear. Those fronts reach level 4 face-on only
  at about 900 m at 75°.

## Glazing treatment

`scripts/glazing.py`'s `rooms()` on every pane. Mean base colour sRGB (49, 52,
54) in every colour, 0.23 to 0.26 times as bright as the trim; mean roughness
0.10, metallic 0.

## Variant list

Brick and sheet change together. The pale band, silos, ducts, exhausts, felt and
concrete keep one tone.

- `yellow_brick` (default): yellow brick, dark brown sheet.
- `red_brick`: red brick, blue-grey sheet.
- `brown_brick`: brown brick, light grey sheet, dark letters by day.
- `grey_brick`: grey sand-lime brick, dark green sheet.

One brick and one sheet a building: the mill is one large installation, built
and later re-clad as a whole.

## Night lighting

- **Mask:** `_emission.png`, neutral grey rooms by `glazing.night_rooms()` on
  the office's windows, the doors' lights and the hall's windows, the last at
  0.42 of the others; bound on every tier with the factor zero.
- **Luminous fixtures:** the sign's letters (232, 224, 200), and warm white lamps
  (255, 206, 140) over the doors and docks, each in its own patch and in
  `LOD3`'s pictures. They share the mask's one control.
- **Reference lit factor:** (1.0, 0.86, 0.62), used in `variants.png`'s night
  row only.
- **Control:** the whole mask at once; the bands repeat, so no window has its
  own.
- **Spill:** `variants.png`'s night row shows only what the emissive faces
  themselves throw on the ground; no lamps were added. Pending in the consumer:
  intensity and schedule.

## Export

- One material, `paperitehdas_tiili_pelti`, on every tier; base colour, ORM
  (occlusion and metallic-roughness), normal map and emission bound by external
  URI. Exported by `asset_build`'s `export_all()`.
- **Rebuild:** `python3 facade_atlas.py export`, then
  `blender --background --python build.py`.
- **Facts sidecar:** `build.py -- facts`. The footprint is the five houses'
  outer walls, without silos, canopies, steps and ladder. Storeys: the ground
  inside all five houses, 1,188 m², and the office's upper floor, 106 m². The
  three doors at the store's 1.20 m level open to no listed storey.

## Review status

Done here: the six views, raised and eye-level ones; adjacent tiers at both sets
of distances by day and night in `yellow_brick`; mips 2 to 4 in two colours;
every colour by day and night at `LOD0`; signed volume, edge winding and
overlapping coplanar faces of every exported tier (all solids closed and facing
outward, no overlap); the bounds of every exported tier; `validate_asset.py`.

Pending in the consumer: tier switches, filtering and compression, and the
night lighting's intensity.

## Tooling versions

Blender 5.3.1, headless; the MCP addon was not used. Python 3.14 with numpy,
scipy and Pillow for the textures.
