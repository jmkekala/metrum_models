# hautausmaan_siunauskappeli

## Style brief

The funeral chapel (*siunauskappeli*) of a Finnish churchyard, of the 1950s: one
hall for the service, white lime render on a low plinth of natural stone, a steep
roof of dark seamed sheet, tall narrow windows down both long sides, a pair of
dark board doors under a transom and a thin flat canopy, and a plain dark metal
cross on the street gable. Behind the hall stands a lower staff wing, with the
hearse's garage and the service door in its rear gable, so that neither shows
from the street. Quiet and dignified: weathered, cared for, no lettering.

It belongs with `kirkko_render_side_tower` and `hautausmaan_tyokaluvaja` and
shares their variant names, wall and roof colours. The form is its own: no
tower, no bell, a wide gable and a flat canopy of its decade, designed from
general practice and in no particular building's likeness.

## Category and secondary use

`buildings/service/`. No secondary use; the hearse's garage is the chapel's own.

## Hero/landmark status

**No budget exception.** Every tier is within the ordinary ceilings and the
atlas is 1024².

## Footprint

| | Width (X) × depth (Y) × height |
| --- | --- |
| Overall, with roof edges and landing | 9.30 × 18.40 × 9.60 m |
| Hall's walls | 8.60 × 10.40 m |
| Wing's walls | 7.40 × 6.50 m |

The hall's eaves set the width, the landing (1.20 m before the front wall) and
the wing's rear verge the depth, on every tier. The pivot is at ground level on
the plan's centre, 8.00 m behind the front wall.

### The yard

The yard side is the **rear**. The garage door, 2.60 m wide and 2.40 m high,
opens straight back, 1.72 m off the axis toward `+X`. A hearse 5.80 m long
needs a clear, level apron the building's width and about 8 m deep behind the
wing, reached by a lane about 3.5 m wide past one long side. The wing's 6.50 m
depth holds the car.

## Story height

One storey. The hall is open to its roof: 4.40 m to the walls' top, which a room
for a congregation asks for, 9.35 m under the ridge. The wing is an ordinary
storey, 2.95 m to its walls' top. The hall's floor is 0.15 m over the ground.

## Door leaf height

- Main door: a pair, 1.80 m wide together and **2.25 m** high, under a bar of
  0.09 m and a transom of four lights, 0.40 m.
- Service door: 1.00 × 2.10 m.
- Garage: a pair, 2.60 × 2.40 m, clear over the floor slab.

## Window sills

- Hall: four in either long side, 0.80 × 2.70 m, twelve lights: sill 1.20 m, head
  3.90 m over the ground, 1.05 m and 3.75 m over the floor. The sill is under
  half the door leaf's height; the head rises past it, as a chapel's does.
- Wing: one in either side, 1.00 × 1.10 m, sill 1.10 m, head 2.20 m.
- A louvre 0.46 × 0.62 m in the wing's gable, at 3.72 m.

## Eave overhang

0.35 m at the eaves and 0.30 m at the verges, in plan, on both roofs.

## Construction

- **Massing:** hall and wing are closed shells made face by face
  (`scripts/mill_build.py`, `Shell`); the wing's inner end stands 0.10 m inside
  the hall. One exact union on the 0.1 mm grid joins them with the landing, the
  canopy and the downpipes and removes what they hide.
- **Roofs:** gables on one axis, the hall at 49° and the wing at 37°, 0.25 m thick
  measured upright. The wing's ridge ends against the hall's rear gable, under
  its verge, so there is no valley.
- **Mirrored halves:** the hall's sides, roof and eaves are laid in two halves
  mirrored about the middle, the second one sheet's width further along U, which
  keeps a UV border between them in the coplanar cleanup.
- **Openings:** cut back 0.26 m (main), 0.22 m (tall windows), 0.20 m (garage),
  0.16 m (service door and wing windows), 0.08 m (louvre).
- **Floors:** the garage and the service door are recessed at grade and stand on
  `scripts/door_floor.py`'s slab. The main door stands on a 0.02 m threshold over
  a granite landing 3.20 × 1.20 × 0.15 m: one riser, so no handrail.
- **Canopy:** 3.00 × 1.00 m, 0.14 m thick, its underside 3.16 m over the ground.
- **Cross:** 2.00 m high, 1.16 m across, of bar 0.11 m wide and 0.06 m deep: a
  closed solid of its own, 0.05 m clear of the wall, its foot 4.62 m up.
- **Downpipes:** `scripts/downpipes.py`, two on either side of the hall and one on
  either side of the wing, 0.36 m from the corners.
- Nothing on the roofs is serviced (no chimney or plant), so there is no ladder.
  Every door is in a gable, so there are no snow guards.

## Per-tier triangle counts

| Tier | Triangles | Ceiling |
| --- | ---: | ---: |
| `LOD0` | 932 | 12,000 |
| `LOD1` | 694 | 4,000 |
| `LOD2` | 514 | 1,500 |
| `LOD3` | 252 | 500 |

`LOD0`: about 400 in the walls, roofs, openings, landing, canopy and cross, the
rest in the six downpipes. Two plain gabled boxes need no more.

- `LOD1`: the pipes four-sided.
- `LOD2`: the pipes straight, without neck and shoe, closed solids of their own.
- `LOD3`: every opening flat, the pipes three-sided. The canopy, the landing and
  the cross stay on every tier.

## LOD review

Exported tiers, `scripts/review_asset.py`, Cycles on the CPU, perspective,
1920×1080, back faces culled; front and raised oblique views, and at 75° both
obliques near eye level (2° elevation) too.

| Pair | Distance at 75° | Distance at 50° |
| --- | ---: | ---: |
| `LOD0`/`LOD1` | 33.1 m | 35 m |
| `LOD1`/`LOD2` | 73.6 m | 70 m |
| `LOD2`/`LOD3` | 147.2 m | 120 m |

The first column is 1.8, 4 and 8 times the 18.40 m length, for a consumer that
switches by screen size; the second is the table's distances.

Widest difference in any day view, either sun, in pixels that differ by more than 24 of 255:

| Pair | At 75° | At 50° | Where |
| --- | ---: | ---: | --- |
| `LOD0`/`LOD1` | 215 | 47 | the pipes' edges and their shadows |
| `LOD1`/`LOD2` | 19 | 54 | the pipes' necks at the eaves |
| `LOD2`/`LOD3` | 8 | 62 | the reveals and the pipes |

`LOD0` against `LOD2` at 73.6 m gives at most 69, against `LOD3` at 147.2 m 17. At
night, emission on, `LOD0` and `LOD2` differ by no pixel; from `LOD2` to `LOD3` 72
pixels differ at 147.2 m, since a flat pane has no jamb before it and shows a
little wider.

## Interior geometry

The validator's sampled test marks 10 triangles on every tier, 0.3 m² in all:
the back of the cross, 0.05 m from the wall, kept as the closure of a separate
solid. There are no partitions inside: the wing's end within the hall goes in
the union.

## Known simplifications

- The plinth is flush with the render; its stones, the render bands, glazing
  bars, sheet sills, hinges, handles, louvre boards, gutters, seams and ridge
  capping are texture.
- The cross's fixings are left out: it hangs 0.05 m clear of the wall.
- There is no upstand where the wing's roof meets the hall's gable.
- Nothing is modelled behind the glass or the louvre.

## Texture set

Seven 1024² PNGs: four albedos, one ORM, one normal map, one emission mask.
Painted by `facade_atlas.py`, 4× supersampled.

- **Density:** 64 texels/m throughout.
- **Layout:** the street gable and the wing's rear gable are each one picture,
  openings in place. The hall's long side, its roof and its eave are drawn for
  half the length and mirrored; the two sides share them. The wing's side is one
  picture for both, and its roof takes the hall roof's rows from the ridge down.
  Then the verges, half the landing, the floor slabs and flat patches.
- **Padding:** gutters of 6 px and more, filled by `atlas.pad()`. Beside the
  roof's mirrored edge the gutter is 28 px and the nearest patches are the
  sheet's own metal and dark ones: pale patches 8 px away drew a light line down
  the middle of the roof at mip 4.
- **Relief:** stones 19 mm over their joints, render 12 mm over the plinth's foot,
  smooth bands 10 mm over the render, sheet sills 33 mm, sash 22 mm, door boards
  9 mm, standing seams 28 mm, ridge capping 30 mm, gutter 70 mm.
- **Weathering:** `scripts/weathering.py` at its moderate level: soil and a green
  film at the plinth's foot, splash on the render's, runs from the sills' ends and
  under the louvre, dust under the eaves, dirt toward the roof's eaves.
- **Mips:** whole-atlas level 2 at 73.6 m, 3 and 4 at 147.2 m (75°), front,
  oblique and eye level, in `white`, and level 4 in `light_grey`: openings, plinth
  and roof hold and no colour crosses
  between regions.

## Glazing treatment

Painted with `scripts/glazing.py`: `rooms()` by day, `night_rooms()` by night.
Base colour sRGB 57 as measured by the validator (0.037 linear) in every variant,
0.25 to 0.27 of the trim's, roughness 0.08, metallic 0.

## Variant list

The church's names, wall and roof colours, so one name dresses the churchyard.
Stone, sash, cross and undersides stay.

- `white` (default): white lime render, dark brown roof, dark brown doors.
- `cream`: cream render, near-black roof.
- `pale_apricot`: pale apricot render, dull red-brown roof.
- `light_grey`: light grey render, grey-green roof as the church's.

## Night lighting

- **Mask:** `_emission.png`, neutral grey rooms by `glazing.night_rooms()` on
  the hall's and the wing's windows and the transom; bound on every tier, factor
  zero.
- **Reference lit factor:** (1.0, 0.86, 0.62), used in `variants.png`'s night row
  only, in the catalog's setup.
- **Control:** the whole mask at once; the two long sides share their panes.
- **Spill:** the renderer's own from the emissive faces; no light is placed.
  Pending in the consumer: intensity, schedule and spill.

## Export

- One material, `hautausmaan_siunauskappeli`, on every tier; base colour, ORM
  (occlusion and metallic-roughness), normal map at scale 1 and emission bound by
  external URI, traced in all four files. Exported by `asset_build`'s
  `export_all()`.
- **Rebuild:** `python3 facade_atlas.py export`, then
  `blender --background --python build.py`.
- **Facts sidecar:** `build.py -- facts`. The floor's area is inside walls 0.35 m
  thick. The one storey's floor is the hall's, 0.15 m; the garage and the service
  door open 0.13 m under it, on their slabs.

## Review status

Done here:

- The six views, eye-level views of the street front, the long side, the yard, the
  door and a window, with a 1.8 m figure. After critique: the lost roof seams and
  the stretched mirror halves put right, darker doors, evener plinth stones, the
  garage's clear height measured from its slab, the light line at mip 4 removed.
- The tier comparisons and mips above; every variant by day and night at `LOD0`.
- `scripts/validate_asset.py`; the bindings, the emission factor and the sign of
  every solid's volume traced on all four exported tiers.

Pending in the consumer: tier switches, texture filtering and compression, night
intensity and light spill, frame time.

## Tooling versions

Blender 5.3.1, headless; the MCP addon was not used. Python 3 with numpy, scipy
and Pillow for the textures.
