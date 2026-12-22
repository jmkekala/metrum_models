# turvevoimala_vastaanottohalli

## Style brief

The fuel reception hall (*vastaanottohalli*) of a Finnish peat-fired power plant,
of the 1980s to 2010s: a long flat-roofed hall in ribbed sheet on a concrete
foot, open at both ends for one lane. A truck and its trailer drive straight
through and tip sideways into a pocket beside the lane. Rolled doors over the
openings, traffic lights, bumper posts, a bag filter on the roof. In working
order, but the dustiest building of its plant: brown peat on the foot, over the
openings and on everything inside.

A composite from general practice, not after a particular plant; its size is
set by the lane and the pocket, not taken from a measured building. Sign:
`TURVE`.

## Category and secondary use

`buildings/industrial/`. No secondary use.

## Hero/landmark status

**No budget exception.** Every tier is within the ordinary ceilings and the
atlas is 1024².

## Footprint

| | Width (X) × depth (Y) × height |
| --- | --- |
| Overall | 39.96 × 11.96 × 10.46 m |
| Outer walls | 39.12 × 10.93 m |
| Coping | 8.96 m; the filter 10.40 m, the fan's outlet 10.46 m |

The two door drums set the plan's left and right sides, the front wall lamps its
front and the wall ladder's safety cage its rear, on every tier. The pivot is at
ground level on the plan's centre.

## Story height

One floor, 7.75 m from the floor beside the lane to the ceiling, 7.45 m clear
under the frames: a trailer tips under it. The usual 3.0–3.3 m does not apply.

## Door leaf height

- **Entrance:** 1.0 × 2.1 m, one steel leaf with a tall light, front, `x` +13.62.
- **Service door:** 1.0 × 2.1 m, no light, rear, `x` −17.58.

Both stand at grade, recessed 0.15 m on concrete floor slabs 0.02 m high
(`scripts/door_floor.py`). The lane's two openings, 4.5 × 5.0 m, are always open:
their rolled doors are up in the drums.

## Window sills

- Control room window, front, 1.8 × 0.8 m in two panes: sill 1.30 m, head 2.10 m,
  level with the entrance's leaf.
- Four windows in each long wall, 4.6 × 1.1 m in four panes: sill 6.20 m, head
  7.30 m. They light the hall from over the frames' knees and are high on
  purpose.

## Eave overhang

None: a parapet with a coping that stands 0.05 m out. The flat deck lies 0.46 m
under it and drains inward, so there are no gutters or downpipes.

## Construction

Disjoint closed solids in one mesh, at least 2 mm apart
(`scripts/mill_build.py`), each tested for closed edges and an outward volume.
Nothing is unioned.

- **Hall:** one closed shell of genus one, the lane a tunnel through it: outer
  walls, coping, sunk deck and, 0.30 m within them, the hall's own walls, ceiling
  and the floors beside the lane, 0.15 m high. The lane has no floor of its own;
  the ground is its.
- **On the roof:** a bag filter 3.0 × 2.0 m on legs, the pipe up into it, a fan
  with its outlet, and three smoke hatches lower than the coping. The filter is
  serviced over a caged wall ladder on the rear wall, `x` +8.00
  (`scripts/roof_safety.py`, lean). A flat deck needs no walkway.
- **At each opening:** the door's drum and guides, two bumper posts, a traffic
  light and two floodlights; the sign over the right one, the way in.
- **On the walls:** five wall lamps, and a cable cabinet with its conduit.

### The lane

Straight through along `x`, its centre line 2.000 m in front of the pivot
(exported `z` +2.000), clear 4.5 m wide (`z` −0.25 to +4.25) and 5.0 m high over
the plan's whole 39.96 m. `build.py` clips every triangle of every tier against
that box and stops if one enters it. The same measured on the exported files: no
triangle inside on any tier, 5.000 m under both openings and 7.448 m under the
frames (7.798 m under the lamps on `LOD3`, which has no frames). A vehicle 2.55 m
wide on the centre line has 0.97 m free on each side.

Trucks drive from the right (`+X`) to the left (`-X`). The way in is the right
opening, under the sign, where the light is green; the left one, the way out,
shows red to anyone who would drive in there. So the pocket lies on a driver's
right, behind the lane, toward the plant's store and conveyors.

### The pocket

30 m long, behind the lane: a concrete kerb 0.60 m high with a yellow steel rail
to 0.90 m, a grate 2.7 m wide and a plate that slopes up to 1.70 m at the rear
wall. Five portal frames 8 m apart, a dust pipe and a row of ten lamps fill the
height over them.

## Per-tier triangle counts

| Tier | Triangles | Ceiling |
| --- | ---: | ---: |
| `LOD0` | 2,336 | 12,000 |
| `LOD1` | 1,912 | 4,000 |
| `LOD2` | 1,400 | 1,500 |
| `LOD3` | 494 | 500 |

`LOD0`: ladder and cage 644, shell 524, the two ends 308, roof plant 300, frames,
pipe and lamps inside 296, pocket 180, lamps and cabinet 84. More than a closed
shed of the size, as the inside is seen.

- `LOD1`: fewer rungs, hoops and rail stubs; fewer sides on pipes and posts.
- `LOD2`: the same openings; one lamp inside for two; the filter on a block; the
  ladder's rungs thinned further.
- `LOD3`: every opening flush; the long walls above the lap one picture with
  their windows; no frames, dust pipe, grate or door guides; kerb and rail one
  block; hatches flat in the deck; lamps, lights, cabinet and sign as wedges;
  the bumper posts three-sided and plain yellow; the ladder's rails only.

## LOD review

Exported tiers, `scripts/review_asset.py`, perspective, 1920×1080, Cycles on the
CPU, back faces culled: front, oblique (30° up), rear and the right end by day,
oblique and the right end by night.

| Pair | Distance at 50° | Distance at 75° |
| --- | ---: | ---: |
| `LOD0`/`LOD1` | 35 m | 72 m |
| `LOD1`/`LOD2` | 70 m | 160 m |
| `LOD2`/`LOD3` | 120 m | 320 m |

The first column is the table's distances; the second 1.8, 4 and 8 times the
40 m length, for a consumer that switches by screen size. Pixels that differ by
over 60 of 255 levels, the most in any view:

| Pair | 50° day | 50° night | 75° day | 75° night |
| --- | ---: | ---: | ---: | ---: |
| `LOD0`/`LOD1` | 9 | 0 | 0 | 0 |
| `LOD1`/`LOD2` | 40 | 0 | 1 | 0 |
| `LOD2`/`LOD3` | 220 | 388 | 1 | 3 |

The visible one is `LOD2`/`LOD3` at 120 m: the shadows of the hatches and of the
fan go, the fan turns square, and by night the lit panes move by their lost
recess. A consumer that switches by distance does better at about 160 m.

The openings were looked into on `LOD0` and `LOD3` from a truck driver's eye
(inside the mouth), from the ground before it and from outside at an angle, in
two lights: ray traced, and flat under an even sky without bounced light
(albedo times occlusion).

## Interior geometry

The inside of the hall is modelled because both openings show it; it is the
shell's own inner face, so no back face or gap shows on any tier.

The validator's sampled test marks 10–15 % of the triangles, 86–126 m² of them
vertical. They are kept closure faces of the disjoint solids: the floor under
the kerb, grate and plate, those solids' undersides and the sides they turn to
each other over 30 m, the plate's back and the wall behind it, the frames' and
lamps' backs, and the shell's face on the ground.

## Known simplifications

- The lane is the consumer's ground, by design; the floors beside it end at its
  edges with a 0.15 m step.
- Ribs, laps, foot, casings, panes, louvres, the filter's doors, the grate's bars
  and the peat on it are texture. Nothing lies under the grate.
- The high windows show from inside as dusty panes and from outside as glass;
  no light passes through them.
- No ropes, conveyor or tipping gear; the dust pipe has no hoods.
- Each traffic light has one lit lens, the same by day and night.

## Texture set

Six 1024² PNGs: three albedos, one ORM, one normal map, one emission mask.
Painted by `facade_atlas.py` with `scripts/mill_kit.py`, 4× supersampled.

- **Density:** 64 texels/m on the walls to 3.0 m, doors, windows, sign and
  drums. Deviations, along × up: walls above the lap 64 × 30 and inside walls
  64 × 17, whose ribs are the same all the way up; grate 64 × 22; deck 24 × 12;
  the last tier's long walls above the lap 26 × 10; the traffic lights 96.
- **Layout:** six full-width bands (the last one a whole long wall for `LOD3`),
  then the pictures and flat patches. Gutters of about 6 px, filled by
  `atlas.pad()`.
- **Peat:** `scripts/weathering.py`'s settled-dust field in sRGB (113, 88, 66):
  on the foot with a darker damp layer at the ground, thickest over the two
  openings and on the drums, and over everything inside. The lower wall band's
  V is the height from the ground.
- **Inside:** dark sheet, sRGB about (99, 86, 74) with its dust, with an occlusion
  of about 0.36, so that it stays dark under a sky light that knows no walls.
- **Relief:** ribs 35 mm, one every 0.25 m; cover strips and the foot's drip
  45 mm; casings 20 mm; the filter's doors 20 mm; louvres −20 mm; the foot's
  joints −12 mm. The last tier's wall picture keeps its ribs' slope, not their
  height.
- **Mips:** levels 3 and 4 rendered at 70 m on `LOD0` and `LOD3`. The ribs blur
  into a plain wall and the sign's letters go at level 4; doors, windows, strips
  and peat keep their tone. `LOD3`'s high windows, on the coarse picture, smear
  at level 3 and wash out at level 4. By projected size that picture reaches
  level 2 at about 350 m and level 3 at about 700 m (75°, 1080p), where a window
  is about one pixel high.

## Glazing treatment

Painted with `scripts/glazing.py`: `rooms()` by day, `night_rooms()` by night.
Mean base colour of the high windows sRGB (57, 62, 65), roughness 0.10,
metallic 0; the validator measures 0.058 linear over all panes, 0.40–0.42 of the
trim's. The panes seen from inside are a dull film of dust, not glass, and stay
dark by night.

## Variant list

The peat plant's colours (`PEAT` in `scripts/mill_kit.py`), so one name dresses
the set. Trim and doors change with the wall; glass, concrete, posts, the inside
and the peat stay.

- `light_grey` (default): light grey sheet, dark grey trim and doors.
- `faded_green`: chalky green sheet, greenish dark grey trim.
- `dull_red`: dull red sheet, graphite trim.

## Night lighting

- **Mask:** `_emission.png`, neutral grey rooms by `glazing.night_rooms()` on the
  windows and the entrance's light; bound on every tier with the factor zero.
- **Luminous fixtures,** in their own colours: the lamps on the walls, over the
  drums and inside the hall, warm white (255, 206, 140), one flat patch; the
  sign's letters (236, 232, 218); the green lens (70, 255, 130) and the red one
  (255, 48, 28). They share the mask's one control.
- **Reference lit factor:** (1.0, 0.86, 0.62), used in `variants.png`'s night row
  only.
- **Control:** the whole mask at once; the eight high windows share one picture.
- **Spill:** not simulated beyond the preview renderer's own. Without lights of
  the consumer's the hall's inside is black by night but for its lamps. Pending
  there: intensity, schedule, and light in the hall.

## Export

- One material, `turvevoimala_vastaanottohalli`, on every tier; base colour, ORM
  (occlusion and metallic-roughness), normal map (scale 1) and emission bound by
  external URI. Exported by `asset_build`'s `export_all()`.
- **Rebuild:** `python3 facade_atlas.py export`, then
  `blender --background --python build.py`.
- **Facts sidecar:** `build.py -- facts`. The footprint is the outer walls. The
  lane is its one passage, stated from the right mouth, the way in, on the plan's edge. The
  one floor listed is the two strips beside the lane, 217 m² with the pocket.

## Review status

Done here:

- The six views, an aerial from the rear and close views of both openings and the
  entrance with a 1.8 m figure; one full round of changes after critique (a
  lighter inside so that the pocket reads, more dust over the openings, less on
  the foot and the deck, duller roof plant, the fan) and one after the tier
  comparisons (`LOD3`'s windows and lamps, `LOD2`'s recesses, the shell's
  underside).
- The lane measured on the exported files of every tier; no open edge, folded
  face or face up at grade on any of them.
- The tier comparisons above; mips; every variant by day and night at `LOD0`.
- `scripts/validate_asset.py`; the bindings traced on all four tiers.

Pending in the consumer: tier switches, texture filtering and compression, how
dark the hall reads in its light, night intensity and light spill, frame time.

## Tooling versions

Blender 5.3.1, headless; the MCP addon was not used. `preview.png` is the catalog
setup in EEVEE on Mesa's software OpenGL, `variants.png` Cycles on the CPU.
System Python with numpy, scipy and Pillow for the textures.
