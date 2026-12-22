# turvetyomaan_konehalli

## Style brief

The machine hall (*konehalli*) of a Finnish peat works, of the 2000s or 2010s:
one long bay in ribbed sheet on a low concrete foot, under a low gable roof with
its ridge along the front. Two sectional doors take tractors, loaders and a
harvester wagon; a small workshop with its own door and window fills the right
end. Used and dusty, but in working order: brown peat lies on the lowest metre
of the walls and doors, on the sills and thinly on the roof.

The hall belongs to a set with a staff cabin and a fuel tank. The three are
designed from general practice for sheet halls and site equipment, not after
particular buildings. No sign.

## Category and secondary use

`buildings/industrial/`. Secondary use: a small workshop in the right end.

## Hero/landmark status

**No budget exception.** Every tier is within the ordinary ceilings and the
atlas is 1024².

## Footprint

| | Width (X) × depth (Y) × height |
| --- | --- |
| Overall | 23.96 × 11.96 × 6.39 m |
| Outer walls | 23.36 × 10.96 m |
| Ridge | 6.35 m; the two roof vents reach 6.39 m |

The roof's rakes set the plan's left and right sides, the two gutters its front
and rear, on every tier. The bumper posts, the wall lamps and what hangs on the
front stay inside those bounds. The pivot is at ground level on the plan's
centre.

## Story height

One floor on the ground, open to the roof: 5.34 m under the roof at the eaves
and 6.13 m at the ridge, as a door 5.0 m high needs. The usual 3.0–3.3 m does
not apply.

## Door leaf height

- **Entrance:** 1.0 × 2.1 m, one steel leaf with a tall light, front, `x` +5.12.
- **Large machine door:** 5.5 × 5.0 m clear, sectional, front, `x` −7.23.
- **Machine door:** 4.5 × 4.5 m clear, sectional, front, `x` +0.27.
- **Service door:** 1.0 × 2.1 m, no light, rear, `x` +7.12.

All stand at grade, recessed 0.15 m (the two large ones 0.30 m) on concrete floor
slabs 0.02 m high (`scripts/door_floor.py`). The two sectional doors have a row
of lights 1.5–2.0 m up, at eye height, so that they read at their true size.

## Window sills

- Workshop window, front, 3.0 × 1.1 m in three panes: sill 1.00 m, head 2.10 m,
  level with the entrance's leaf.
- Three rear windows, 2.4 × 0.9 m: sill 3.10 m, head 4.00 m. They light the hall
  from over the shelves and machines along that wall and are high on purpose.

## Eave overhang

0.38 m front and rear to the roof's edge, 0.50 m with the gutter; 0.30 m at the
rakes. Boxed soffits that follow the slope.

## Construction

Disjoint closed solids in one mesh, at least 2 mm apart
(`scripts/mill_build.py`), each tested for closed edges and an outward volume.
Nothing is unioned.

- **Walls:** one closed shell with its lid just under the roof and its openings
  cut in; upright ribs over a foot 0.40 m high, corner flashings 0.16 m wide.
- **Roof:** a slab 0.22 m thick, slope 1:7, plain sheet with a ridge flashing.
  The front eave had to clear the 5.0 m door: the wall runs up to 5.34 m, which
  with this slope puts the ridge at 6.35 m, over a lintel 0.12 m high.
- **On the roof:** two low vent hoods on the front slope, 0.16 m over the sheet.
  They need no service from the roof, so there is no ladder or walkway.
- **Rainwater:** a gutter along each eave and a downpipe near each corner
  (`scripts/downpipes.py`), stopping 2 mm under its gutter. The gutters are
  modelled because they set the plan's bounds; the pipes take their flat colour.
- **On the walls:** a wall lamp over each door, a louvre 1.4 × 0.9 m high in each
  gable, a cable box with its conduit between the two large doors, a hose reel
  beside the entrance, and four yellow bumper posts 1.0 m high beside the large
  doors, clear of the openings.

## Per-tier triangle counts

| Tier | Triangles | Ceiling |
| --- | ---: | ---: |
| `LOD0` | 1,036 | 12,000 |
| `LOD1` | 784 | 4,000 |
| `LOD2` | 476 | 1,500 |
| `LOD3` | 352 | 500 |

`LOD0`: walls with their openings 304, downpipes 304, posts, box and reel 236,
gutters 64, vents 48, lamps 48, roof 32. A plain shed needs no more.

- `LOD1`: fewer sides on the pipes, the posts and the reel.
- `LOD2`: flush rear openings and louvres (the front's keep their recess);
  straight downpipes, solid gutters, one block a vent, no hose end.
- `LOD3`: every opening flush; three-sided pipes and posts, no conduit.

Nothing else is dropped, so nothing on the front vanishes at a switch.

## LOD review

Exported tiers, `scripts/review_asset.py`, perspective, 1920×1080, Cycles on the
CPU, back faces culled: front, oblique (30° up) and rear; at 75° front, oblique
and near eye level (1.5° up).

| Pair | Distance at 50° | Distance at 75° |
| --- | ---: | ---: |
| `LOD0`/`LOD1` | 35 m | 43 m |
| `LOD1`/`LOD2` | 70 m | 96 m |
| `LOD2`/`LOD3` | 120 m | 192 m |

The first column is the table's distances; the second 1.8, 4 and 8 times the
24 m length, for a consumer that switches by screen size. At 50° under a front
and a rear sun and by night, at 75° under the front sun. Pixels that differ by
over 60 of 255 levels, the most in any view:

| Pair | 50° day | 50° night | 75° day |
| --- | ---: | ---: | ---: |
| `LOD0`/`LOD1` | 5 | 0 | 0 |
| `LOD1`/`LOD2` | 16 | 0 | 0 |
| `LOD2`/`LOD3` | 1 | 217 | 0 |

The visible one is `LOD2`/`LOD3` at 120 m: the shadow under the large doors'
heads goes, by up to 61 levels, and by night the lit panes of the front move by
their lost recess.

## Interior geometry

The validator's sampled test marks 7–13 % of the triangles, at most 12 m² of
them vertical. They are kept closure faces of the disjoint solids: the walls' lid
2 mm under the roof and the soffit over it, the roof's edges behind the gutters,
and the backs of the vents, lamps, cable box and reel. There are no partitions
inside the hall.

## Known simplifications

- The sheet's ribs and laps, the foot, casings, door panels, window frames and
  louvre blades are texture.
- Nothing is modelled behind the glass or the doors.
- The gutters have no brackets or end caps apart from their own ends, and the
  downpipes stand clear of the wall without clips.
- The hose reel has no arm: its drum stands straight on the wall.

## Texture set

Six 1024² PNGs: three albedos, one ORM, one normal map, one emission mask.
Painted by `facade_atlas.py` with `scripts/mill_kit.py`, 4× supersampled.

- **Density:** 64 texels/m on the walls, doors, windows and louvres. Deviations:
  the roof 64 along the ridge and 26 up the slope, where the sheet is uniform;
  corner flashings 48; the cable box 96 and the hose reel 90.
- **Layout:** two full-width bands that wrap in U every 16 m (the wall from the
  ground to the gable's peak, the roof from eave to ridge), then the pictures and
  flat patches. Gutters of about 6 px, filled by `atlas.pad()`.
- **Peat:** `scripts/weathering.py`'s settled-dust field in sRGB (113, 88, 66),
  thick to about 0.6 m and gone by 1.4 m, with a darker damp layer at the
  ground. The wall band's V is the height from the ground, so it follows the
  ground on every wall, corner, door and jamb.
- **Relief:** ribs 35 mm, one every 0.25 m; the foot's drip 45 mm; ridge flashing
  40 mm; casings 20 mm; door joints −10 mm; louvres −20 mm.
- **Mips:** levels 3 and 4 rendered at 60 m on `LOD0` and `LOD3`. At level 4 the
  ribs blur into a plain wall and the roof's lowest edge turns a little paler
  beside the gutter; doors, glass, posts and the peat keep their tone.

## Glazing treatment

Painted with `scripts/glazing.py`: `rooms()` by day, `night_rooms()` by night.
Mean base colour sRGB (47, 50, 52) in every variant, roughness 0.10 over the
panes' texels (0.08 painted), metallic 0; the validator measures 0.028 linear,
0.29 of the trim's.

## Variant list

The peat works' colours (`PEAT` in `scripts/mill_kit.py`), so one name dresses
the hall, the cabin and the tank. Roof, trim and doors change with the wall;
glass, concrete, gutters, posts and the peat stay.

- `light_grey` (default): light grey sheet, dark grey roof, trim and doors.
- `faded_green`: chalky green sheet, greenish dark grey roof and trim.
- `dull_red`: dull red sheet, graphite roof and trim.

## Night lighting

- **Mask:** `_emission.png`, neutral grey rooms by `glazing.night_rooms()` on the
  windows, the entrance's light and the large doors' lights; bound on every tier
  with the factor zero.
- **Luminous fixtures:** the four wall lamps, warm white (255, 206, 140), one flat
  patch of the mask, on every tier. They share the mask's one control.
- **Reference lit factor:** (1.0, 0.86, 0.62), used in `variants.png`'s night row
  only.
- **Control:** the whole mask at once; the rear windows share one picture.
- **Spill:** not simulated beyond the preview renderer's own. Pending in the
  consumer: intensity and schedule.

## Export

- One material, `turvetyomaan_konehalli`, on every tier; base colour, ORM
  (occlusion and metallic-roughness), normal map (scale 1) and emission bound by
  external URI. Exported by `asset_build`'s `export_all()`.
- **Rebuild:** `python3 facade_atlas.py export`, then
  `blender --background --python build.py`.
- **Facts sidecar:** `build.py -- facts`. The footprint is the outer walls.

## Review status

Done here:

- The six views, an aerial from the rear and close views of the doors and the
  workshop with a 1.8 m figure; two rounds of changes after critique (the peat's
  height, evenness and hue, the roof's stains, the reel, the lamps and the front
  recesses on the far tiers).
- The tier comparisons above; mips; every variant by day and night at `LOD0`.
- `scripts/validate_asset.py`; the bindings traced on all four tiers.

Pending in the consumer: tier switches, texture filtering and compression, night
intensity and light spill, frame time.

## Tooling versions

Blender 5.3.1, headless; the MCP addon was not used. System Python with numpy,
scipy and Pillow for the textures.
