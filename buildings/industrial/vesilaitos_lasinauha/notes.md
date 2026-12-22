# vesilaitos_lasinauha

## Style brief

The water works (*vesilaitos*) of a small Finnish town, built in the 2020s: one
long, calm, flat-roofed house in upright greyed pine boards on a low concrete
foot. A single band of glass runs along the whole street front and round both
front corners, and glows at night.

The office and laboratory sit in the front left corner, where a second ribbon of
windows runs under the band and round the same corner. Beside it a glazed porch
is cut into the boards under a thin canopy, with the lit sign `VESILAITOS` next
to it, over a long bench. The van door's frame rises into the band, and a pair of
louvres fills the wall between. What says water works rather
than store or sports hall is the white silo at the end wall with its gangway
from the roof, and the dark plant room and solar rows on the roof. Nordic and
generic, in no particular works' likeness.

## Category and secondary use

`buildings/industrial/`. Secondary use: the works' own office and laboratory.

## Hero/landmark status

**No budget exception.** Every tier is within the ordinary ceilings and the
atlas is 1024².

## Footprint

| | Width (X) × depth (Y) × height |
| --- | --- |
| Overall | 42.00 × 19.98 × 11.00 m, to the plant room's cap |
| House | 38.00 × 18.30 m, 9.00 m to the coping |
| Silo | 2.88 m across, 10.00 m high, on a pad of 3.00 × 3.00 m |

The sides of the plan are set, on every tier, by the house's left wall, the
porch's canopy (front), the silo's pad (right) and the ladder's cage (rear).
The front wall stands 0.90 m behind the front plane, the rear wall 0.78 m inside
the rear one. The pivot is at ground level on the plan's centre, 2.0 m to the
right of the house's own middle.

## Story height

The process hall is one floor on the ground, 8.60 m to the roof, as filters and
tanks need; the usual 3.0–3.3 m does not apply there. The office corner,
12.0 × 6.5 m, has two storeys, the upper floor at 3.10 m.

## Door leaf height

- **Entrance:** one glazed leaf, 1.0 × 2.1 m, between fixed lights in the porch's
  screen; a transom line at the leaf's head and lights above it to 2.60 m.
- **Van door:** 3.5 × 4.0 m, a sectional door with a row of lights, in the
  front, its centre 4.0 m from the house's right corner (`x` +13.0). Its casing
  rises to 4.2 m, into the glass band.
- **Service doors:** 1.0 × 2.1 m, no light, one in the right wall behind the silo
  and one in the rear wall.

All are at grade and recessed on `LOD0`/`LOD1` (1.20, 0.30 and 0.20 m) on
concrete floor slabs 0.02 m high (`scripts/door_floor.py`), and painted flat
after that. The porch's slab is its floor.

## Window sills

- The glass band: sill 3.20 m, head 5.00 m. In the office that is 0.10 m over
  the upper floor, its head 1.90 m over it: the band is one line for the whole
  house, set by the hall, and the office takes it as low windows.
- The office's lower ribbon: sill 1.00 m, head 2.20 m, level with the door leaf.
- Single windows, 1.2 × 1.2 m, in the left and rear walls: sill 1.00 m.

## Eave overhang

None: a flat roof behind a parapet 0.40 m high, flush with the walls.

## Construction

Disjoint closed solids in one mesh, at least 2 mm apart
(`scripts/mill_build.py`), tested on every tier with each solid's signed volume
and closed edges. Nothing is unioned.

- **House:** one closed shell with the parapet and the openings cut into it.
  The band and the lower ribbon are continuous recesses, 0.16 m deep, that turn
  the corners with their sills and heads.
- **Walls:** a cast foot to 0.60 m, boards to the band's sill line, then boards
  again from its head to a coping of 0.30 m. Both lines run on round the house
  as flashings where the band has ended.
- **Front:** the porch 3.6 × 2.6 m, 1.2 m deep, its cheeks in the wall's own
  boards; the canopy 4.6 m wide at 2.72–2.94 m; the sign board 7.4 × 1.2 m;
  under it a bench 8.8 m long, a board seat at 0.45 m on a cast base set back;
  two louvres of 2.4 × 1.5 m between the sign and the van door.
- **Roof:** the plant room, 10.0 × 6.0 × 2.4 m with louvres all round; eleven
  rows of solar panels as closed wedges, tilted 16° towards the street; six
  cowls.
- **Silo:** a round shell on a concrete pad, a level ledge with a railing round
  a low cone, a filter unit on top, a fill pipe on the van door's side with its
  cabinet, and a feed pipe into the wall. A gangway joins its ledge to the roof,
  so it has no ladder of its own.
- **The way up:** a caged wall ladder on the rear wall (`scripts/roof_safety.py`,
  lean). The roof is flat, so there is no roof ladder or walkway. The gutters
  are inside: no downpipes.

## Per-tier triangle counts

| Tier | Triangles | Ceiling |
| --- | ---: | ---: |
| `LOD0` | 2,824 | 12,000 |
| `LOD1` | 2,120 | 4,000 |
| `LOD2` | 1,362 | 1,500 |
| `LOD3` | 492 | 500 |

`LOD0`: house 540, front 120, roof 900, silo with its railings 604, ladder and
cage 660. The body is a plain box, so the count is low for its size. What each
tier gives up:

- `LOD1`: sides of the round parts (silo 24 to 16), every other rung and hoop.
- `LOD2`: the depth of windows, louvres and service doors; the gangway's rails,
  the fill's cabinet; silo 12-sided. The glass bands, the porch and the van
  door stay recessed: painted flush, they changed the front visibly at 70 m.
- `LOD3`: all openings flush; the lamps, the silo's railing and pipes, the
  ladder's rungs; the cowls are low pyramids, the plant room has no cap, the
  solar rows are three-sided, the silo has 8 sides. The ladder's rails and the
  cage's back stay as bare bars, for the bounds.

## LOD review

Exported tiers, `scripts/review_asset.py`, perspective, 1920×1080, back faces
culled; front, oblique, grazing, raised rear and level rear, and the front and
the oblique view again from an eye height of 1.7 m.

| Pair | Distance at 50° | Distance at 75° |
| --- | ---: | ---: |
| `LOD0`/`LOD1` | 35 m | 76 m |
| `LOD1`/`LOD2` | 70 m | 168 m |
| `LOD2`/`LOD3` | 120 m | 336 m |

The first column is the table's distances; the second 1.8, 4 and 8 times the
42 m length, for a consumer that switches by screen size. By day under a front
sun in both, and at 50° also by night, `LOD2`/`LOD3` under a rear sun too.

- **At 75°** no view has more than 27 pixels that differ by over 24 levels.
- **`LOD0`/`LOD1`, 50°:** thin rails and cage hoops only.
- **`LOD1`/`LOD2`, 50°:** the louvres and small windows lose their edge shadow.
- **`LOD2`/`LOD3`, 50°:** the visible one. The porch, the band and the van
  door lose their shadows, the silo its railing, and by night the porch reads
  a little larger and the small lamps go out. Accepted at 120 m; a later switch
  hides it.

## Interior geometry

The validator's sampled test marks 10–13 % of the triangles, about 30 m² of
them vertical at most. They are kept closure faces of the disjoint solids: the
undersides and feet of the plant room, the solar rows, the cowls, the silo and
the bench 2 mm over the surface below, the backs of the canopy and the sign,
and the plant room's top under its cap. There are no partitions inside the
house.

## Known simplifications

- The boards, their joints, the foot, frames, mullions, casings and louvre blades
  are texture.
- Nothing is modelled behind the glass; the process hall is the rooms painted on
  it.
- The solar rows are wedges: no legs or cables.
- The silo has no skirt door, and its fill pipe no coupling.
- The parapet has no railing or gate at the ladder and the gangway.

## Texture set

Six 1024² PNGs: three albedos, one ORM, one normal map, one emission mask.
Painted by `facade_atlas.py` with `scripts/mill_kit.py`, 4× supersampled.

- **Density:** 64 texels/m along the walls and for every picture. Deviations:
  up the wall 54 below the band and 50 above it, where the boards are uniform;
  the roof felt 20 × 9, the solar rows 40 up their slope, the silo 34, the
  plant room 36.
- **Layout:** full-width bands that wrap in U every 16 m (lower wall, upper
  wall, glass band, felt, solar row), then the pictures, the silo's shell on its
  side (half its girth, mirrored, so no seam) and flat patches. Gutters of
  about 6 px, filled by `atlas.pad()`.
- **Relief:** board joints −10 mm, the boards 50 mm proud of the foot, flashings
  60 mm, frames 20 mm, louvres −20 to −30 mm, silo stiffener 30 mm.
- **Boards:** 0.125 m wide, a wider joint every 2 m (`mill_kit.boards()`).
- **Mips:** levels 2, 3 and 4 rendered at 60 m on `LOD0` and `LOD3`. The bands
  and the trim hold through level 4; the sign and the mullions blur at level 4.
  The coping's, reveals' and soffits' patches are 62 × 42 px, since at 16 px
  the white silo beside them bled into the coping at level 4.

## Glazing treatment

Painted with `scripts/glazing.py`: `rooms()` by day, `night_rooms()` by night.
Mean base colour sRGB (48, 51, 53) in every variant, roughness 0.08, metallic 0;
the validator measures 0.029 linear, about a quarter of the trim's. Frames and
mullions take the doors' colour, not the trim's: `dark_boards`' graphite trim is
as dark as the glass. The band's posts, one every 4 m, are 7 px wide so that each
bay is lit as a room of its own.

## Variant list

The colours of the water works and wastewater set (`WATER` in
`scripts/mill_kit.py`). Glass, concrete, felt, solar panels and the white silo
stay.

- `greyed_pine` (default): greyed heartwood pine boards, dark grey trim.
- `dark_boards`: brown-black boards, graphite trim.
- `light_cassette`: pale grey cladding, blue-grey trim; the boards' fine joints
  read as narrow flat cassettes.

Three uniform treatments of one large installation, matching the set's other
buildings of the same variant name.

## Night lighting

- **Mask:** `_emission.png`, neutral grey rooms by `glazing.night_rooms()` on
  the band, the ribbon, the windows, the porch and the van door's lights; bound
  on every tier with the factor zero.
- **Luminous fixtures:** the sign's letters, a cool white (176, 208, 232), and
  warm white lamps (255, 206, 140) under the canopy, beside the van door and
  over the service doors, both on `LOD0`–`LOD2` only. They share the mask's one control.
- **Reference lit factor:** (1.0, 0.86, 0.62), used in `variants.png`'s night
  row only.
- **Control:** the whole mask at once; the band's bays repeat every 16 m.
- **Spill:** not simulated. Pending in the consumer: intensity and schedule.

## Export

- One material, `vesilaitos_lasinauha`, on every tier; base colour, ORM
  (occlusion and metallic-roughness), normal map and emission bound by external
  URI. Exported by `asset_build`'s `export_all()`.
- **Rebuild:** `python3 facade_atlas.py export`, then
  `blender --background --python build.py`.
- **Facts sidecar:** `build.py -- facts`. The footprint is the house's outer
  walls, without the canopy, the silo and the ladder.

## Review status

Done here:

- The six views and close views of the office corner, the porch and the van door
  with a 1.8 m figure; a second pass after critique (the bench, the louvres,
  greyer boards).
- The tier comparisons above; mips; every variant by day and night at `LOD0`.
- `scripts/validate_asset.py`; the bindings traced on all four tiers.

Pending in the consumer: tier switches, texture filtering and compression, night
intensity and light spill, frame time.

## Tooling versions

Blender 5.3.1, headless; the MCP addon was not used. Python 3.14.10 with numpy,
scipy and Pillow for the textures.
