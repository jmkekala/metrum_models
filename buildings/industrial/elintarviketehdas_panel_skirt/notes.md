# elintarviketehdas_panel_skirt

## Style brief

A Finnish bakery factory (*leipomo*, a food plant, *elintarviketehdas*) of
the 1990s-2010s: a light, tall panel box in a low dark skirt. A generic
composite of the type, not a portrait of any one plant.

- **The core, 32 x 24 m and 10.5 m high:** light level sandwich panels in
  1.2 m rows, upright joints only on the column lines under cover strips,
  one dark band half a panel high near the top, a flat roof behind a parapet
  with a dark coping.
- **The skirt, 6 m deep,** round the core's front and right-hand side: dark
  upright profiled sheet on a 1.2 m concrete base, under a lean-to sheet
  roof that turns the corner on a hip. Dispatch, at dock height.
- **The entrance on the core's own wall** at the front left, behind the
  forecourt the skirt leaves, under a canopy in the corner of the two; two
  short ribbon windows beside it for the offices.
- **Three truck docks** in houses of their own on the right-hand side, each
  with a dark shelter, bumpers and a lip; a steel stair with a rail at
  either end of the row.
- **Two flour silos,** plain and unlettered, behind the docks, with a caged
  ladder.
- **The sign** LEIPOMO in separate letters over the entrance.

From 50-150 m two steps and two materials should read, light over dark, with
the docks and the silos on one side: not a warehouse (one low skirt, silos,
an entrance of its own) and not the catalog's other halls.

## Category and secondary use

`industrial/`. Secondary use: the plant's own offices, two floors 12 m wide
and 6 m deep behind the front wall's left end.

## Hero/landmark status

No. Ordinary ceilings, a 1024 atlas, no budget exception.

## Footprint

**41.00 x 31.13 m** over everything (x -19.05 to 21.95, y -15.30 to 15.83 in
the build frame), 11.5 m high.

- **Walls:** 38 x 30 m, centred on the build frame's origin: the core x -19
  to 13, y -9 to 15; the skirt x -7 to 19, y -15 to -9 and x 13 to 19, y -15
  to 15; the open corner at the front left is the forecourt, 12 x 6 m. Three
  dock houses, 2.5 m out of the right-hand wall and 3.6 m wide, centred at
  y -10, -3.5 and 3.
- **Outside the walls:** the docks' shelters (0.45 m), the eaves (0.30 m),
  the coping (0.05 m), the caged ladder on the rear wall (0.83 m). Inside
  those bounds: the stairs beside docks 1 and 3, the silos on their 2.9 x
  5.65 m pad, the canopy.

The pivot is the centre of the plan bounds, at (1.45, 0.265) in the build
frame, so the walls' centre lies at (-1.45, -0.265) from it (glTF x -1.45,
z +0.265).

## Story height

- **Offices:** floors at 0.0 and 3.0 m.
- **Core:** one production storey, deck 9.9 m, coping 10.5 m (a 0.3 m plinth
  and panel rows of 1.2 m). Ovens and overhead conveyors, hence the height.
- **Skirt:** dispatch floor at 1.2 m, soffit 4.6 m, roof to 5.8 m against
  the core.

## Door leaf height

- **Entrance:** a glazed leaf 1.0 x **2.109 m** beside a fixed light, a drawn
  transom rail and a transom light over them to the 2.75 m head.
- **Steel doors** (two exits, the docks' two side doors): leaf 0.9375 x
  **2.125 m** in a 0.0625 m frame.
- **Dock doors:** sectional, 2.625 x 3.0 m, sill 1.2 m.

## Window sills

- **Office ribbons:** five lights of 1.047 m, 5.23 m in all; sill 0.90 m,
  head 2.10 m over each floor, level with the leaves.
- **Sectional doors:** two lights in the fourth section of five.

The production hall and the skirt have no windows: the type's own habit.

## Eave overhang

- **Skirt:** 0.30 m, a 0.15 m fascia with the painted gutter.
- **Core:** none, a parapet with its coping 0.05 m proud. Inside drains.

## Construction

Closed solids, unioned with the exact boolean (`asset_build.union()`,
`snap=SNAP`), welded, coplanar faces dissolved with UV seams kept.

- **Core:** one solid with parapet, coping and sunk deck; its walls are split
  every second column line, so a face samples the atlas's bay or its pair of
  bays (6.4 m along the front and rear, 6.0 m along the sides).
- **Skirt:** its walls, and a roof slab of two slopes meeting on a hip line,
  4.75 m at the gutter to 5.8 m at the core (1:6), with a flashing.
- **Dock houses:** floor at 1.2 m on the skirt's concrete base line, walls to
  4.45 m, a roof slab under the skirt's soffit line. The shelter is a
  portal-shaped solid 0.35 m wide on the jambs and 0.20 m at the head.
- **Stairs:** seven risers of 0.171 m, goings of 0.27 m, a 1.05 m landing at
  the side door's sill, 1.5 m wide, against the skirt's wall.
- **Silos:** radius 1.2 m, a steel skirt to 1.3 m with a dark hatch, the
  shell to 8.5 m and a shallow closed cone to 9.0 m; a service walk joins
  the tops.
- **Shared numbers** come from `facade_atlas.py`; `check_layout()` checks
  the openings against each other, the cover strips and the zone lines, the
  roof plant against the parapet and the outlets, the row of docks, stairs,
  plates, downpipes and silo pad along the right-hand wall, and the kits'
  own `problems()`.

### Openings at grade

The entrance and the two exits stand on 0.02 m concrete slabs
(`scripts/door_floor.py`) on every tier that keeps their recess. The docks'
five doors stand at 1.2 m, on the docks' floor and the stairs' landings.
There is no goods door at grade.

### Roof kit, handrails and downpipes

- **Core:** a caged wall ladder on the rear wall at x -10.4
  (`roof_safety.py`, lean kit). A flat deck needs only the ladder.
- **Silos:** a caged ladder on the rear side of the second silo.
- **Skirt's roof** is steeper than 1:8 but carries nothing serviced, so it
  has no roof ladder.
- **Handrails** (`handrails.py`, lean kit): on the right going up at dock 1.
  On the **left** at dock 3: there the climber's right hand is against the
  skirt's wall, and the fall is on the left.
- **Downpipes** (`downpipes.py`): three on the front, three on the right.

### LOD3's solids

Coping and wall are one lean; the canopy, silos, pad, shelters, stairs and
roof plant stand 2 mm clear of what they touch as separate closed boxes, so
they cut nothing.

## Per-tier triangle counts

| Tier | Triangles | Ceiling |
| --- | ---: | ---: |
| `LOD0` | 3,494 | 12,000 |
| `LOD1` | 2,622 | 4,000 |
| `LOD2` | 1,494 | 1,500 |
| `LOD3` | 482 | 500 |

Where they go, by position (approximate):

| Part | `LOD0` | `LOD1` | `LOD2` | `LOD3` |
| --- | ---: | ---: | ---: | ---: |
| Dock houses, shelters, stairs, rails | 720 | 719 | 398 | 104 |
| Skirt with its downpipes | 711 | 456 | 265 | 78 |
| Core's ladder and cage | 648 | 360 | 164 | 24 |
| Silos' ladder and cage | 628 | 376 | 156 | - |
| Roof plant | 283 | 280 | 175 | 62 |
| Silos and pad | 240 | 190 | 110 | 70 |
| Core's walls | 139 | 127 | 127 | 70 |
| Canopy | 60 | 52 | 36 | 20 |
| Deck, parapet, ground faces | 65 | 62 | 63 | 54 |

In line with the catalog's other panel halls; the two cages are the
difference at `LOD0`. The walls are flat by design, so nothing was added to
approach the ceiling.

## LOD review

Review camera: perspective, 1920x1080, 50 degrees vertical FOV, at the
table's switches, 35, 70 and 120 m; and 75 degrees at 74, 164 and 328 m,
1.8, 4 and 8 times the 41 m length, where a consumer switching by screen
size would change tier. Views front, oblique, rear and right, noon and
reversed sun, faces culled from behind.

| Switch | What changes |
| --- | --- |
| `LOD0` to `LOD1` | Ladder rungs and cages thin, downpipes go from 8 to 4 sides, silos from 16 to 12. |
| `LOD1` to `LOD2` | The docks' bumpers and lips, the stair posts, the handrails, the silos' walk and the coolers' legs go; downpipes run straight; the vents' lids go flat; silos have 8 sides. |
| `LOD2` to `LOD3` | Openings go flat; the docks' shelters become boxes with the door painted on their face; the stairs become sloping plates; the downpipes, the flashing, the wall louvres, the number plates, the docks' side doors and the silos' ladder go; the vents and the duct are painted on the deck. |

Pixels changed by more than 12/255 between the pair, of 2.07 million, over
the four views:

| Switch | Table's distance, 50 degrees | Screen-size distance, 75 degrees |
| --- | ---: | ---: |
| `LOD0`/`LOD1`, noon | 118-1,791 | 3-264 |
| `LOD0`/`LOD1`, reversed | 74-5,663 | 0-239 |
| `LOD1`/`LOD2`, noon | 1,173-3,924 | 57-147 |
| `LOD1`/`LOD2`, reversed | 1,061-5,174 | 63-185 |
| `LOD2`/`LOD3`, noon | 3,111-5,263 | 106-246 |
| `LOD2`/`LOD3`, reversed | 1,682-7,620 | 95-298 |

- The dock doors, silos, dry coolers and air handlers are there on every
  tier, with their colours. The largest `LOD0`/`LOD1` figure is the silos'
  cage and the shade on their sides at 35 m from the rear.
- **At 120 m `LOD3` can be told from `LOD2`** side by side: the six vents
  flatten to painted squares, the downpipes go and the dock doors lose the
  shadow of their recess. A consumer with triangles to spare should hold
  `LOD2` to about 200 m; at 328 m and 75 degrees the pair is close to
  identical.
- **Night,** 60 m: the sign and the ribbons match on every tier. `LOD3`
  loses the small lit panels of the docks' side doors.

## Interior geometry

No buried partitions; the union leaves one closed shell. The validator's
hidden-surface test marks 227 triangles on `LOD0` (5.9 m2 of them vertical),
146 on `LOD1`, 48 on `LOD2` and 54 on `LOD3` (80.3 m2 vertical). By their
listed positions they are closure faces, deliberately kept: the undersides
and feet of the roof plant and small faces of the ladder kits; and on `LOD3`
the walls behind the silos, their pad and the shelters, whose boxes stand
2 mm clear of them rather than cutting them.

## Known simplifications

- Panel joints, cover strips, profiled sheet, roof seams, gutter, window
  frames, sectional doors, louvres, cooler coils and fans are in the
  textures.
- The silos' filling pipes and the plant's pipework are left out.
- The sign's letters are painted, with relief in the normal map.
- The docks' floor at 1.2 m is not a storey in the sidecar: its area is
  counted in the ground floor's, and the five doors on it state no storey.
- The dock houses' concrete is painted as one base with the skirt's.

## Texture set

One 1024 atlas: 64 texels/m on the walls. Seven PNGs, all 1024 x 1024: four
albedos and one shared ORM, normal map and emission mask.

| Region | Density (texels/m) |
| --- | ---: |
| Core's two bays, up the wall; windows, doors, sign; the skirt's base | 64 |
| Core's two bays, along the wall | 47.5-50.7 |
| Louvres, number plates | 48 |
| Skirt's sheet, up the wall | 35 |
| Silos, air handlers | 32 |
| Dry coolers | 26 |
| Air handlers' tops | 20 |
| `LOD3`'s dock front | 16 |
| Skirt's roof, up the slope | 12.5 |
| Core's roof plan | 8 |

- **Deviations:** two whole bays of a 10.5 m wall fill most of the sheet, so
  the panels, which are plain level sheets, are drawn in along the wall
  rather than up it, and the sheet and roof bands along their ribs and
  seams, where nothing varies. The rest are on the roof or for the far tier.
  The roof plan is one region, so its laps, outlets and shade at the plant's
  feet stand where the mesh does.
- **Layout:** the bays and the unique regions at the foot, four bands that
  tile in U above them, floor slabs and patches at the head; the map is in
  `facade_atlas.py`'s docstring. `check_regions()` and `check_bands()` fail
  the bake on an overlap or a wrong size. `atlas.pad()` fills the gutters
  last.
- **Supersampling:** `atlas.SS` = 4 per axis.
- **Relief for the normal map:** sheet ribs 35 mm at a 0.25 m pitch, roof
  seams 30 mm at 0.5 m, panel joints -7 mm, cover strips 12 mm, letters
  30 mm, frames 20 mm, sashes 30 mm.
- **Tone:** each panel up to 4 % lighter or darker than its neighbours.
- **Weathering:** `scripts/weathering.py`, moderate: splash at the plinth
  and the base, rain runs under the coping and the band, spots round the
  outlets, runs down the silos.
- **Mip review:** `review_atlas_mips.py` levels 2 at 164 m and 75 degrees, 3
  at 100 m and 4 at 160 m: no colour leaks at the copings, the band or the
  roof edge, no seams. Level 4 softens the coolers' fans and the sign, more
  than a sampler would at that distance.

## Glazing treatment

`glazing.rooms()` on the finished albedo: the validator measures **sRGB 48
(linear 0.026)** in all four variants, 0.23-0.25x the trim round it.
Roughness 0.08, metallic 0. Inside the Style Direction band, no departure.

## Variant list

Four, colour only, on the same geometry, ORM, normal map and mask:

| Variant | Core | Skirt, band, coping |
| --- | --- | --- |
| `light_grey_graphite` (default) | light grey | graphite |
| `cream_brown` | cream | brown |
| `white_blue_grey` | white | blue grey |
| `sand_green` | sand | dark green |

One coherent two-colour scheme to a building; the silos, the roof plant and
the concrete stay the same.

## Night lighting

- **Mask:** `elintarviketehdas_panel_skirt_emission.png`, shared by every
  tier and colour: the ribbons, the entrance, the lights in the dock doors
  and the steel doors' vision panels, in neutral grey by
  `glazing.night_rooms()`.
- **The sign** is lit too, its letters in warm white (255, 226, 176): the
  mask's only coloured pixels, 11,697 of them in the region `SIGN`, which
  the validator reports as luminous fixtures. It shares the mask's one
  control.
- **Reference lit factor:** linear (1.0, 0.92, 0.78), neutral white works
  lighting.
- **Default off:** `emissiveFactor [0, 0, 0]` on all four tiers, the
  `emissiveTexture` binding intact.
- **Control:** one factor per placed building. Windows share regions, so no
  window, and not the sign alone, can be lit by itself.
- **`variants.png`:** four colours at `LOD0`, day above night at the
  reference factor. Light on the ground in the night row is the preview's
  bounce, simulated; spill is the consumer's.
- **Pending in the consumer:** off/on on reimported tiers, distant filtering
  under emission, switches when lit.

## Export

`.glb` + external PNGs through `scripts/asset_build.py`: `export_yup=True`,
`export_apply=True`, `export_keep_originals=True`, no cameras or lights;
emission exported lit and its factor rewritten to zero;
`strip_embedded_images()` on every tier.

Checked by the validator on all four tiers: one mesh, one material slot;
external images only; the emission bound and default off; the normal map
bound at scale 1.

Pivot: ground level, centre of `LOD0`'s plan bounds, for every tier. Front
faces `-Y` in Blender, `+Z` in the glTF frame.

The facts sidecar `export/elintarviketehdas_panel_skirt.model.json`:

- **footprint:** the outer wall faces of the core, the skirt and the three
  dock houses;
- **storeys:** the ground, 1,095 m2 with the dispatch floor and the dock
  houses, and the offices' upper floor at 3.0 m, 72 m2; **dwellings** 0;
- **doors:** `entrance` (main, front), `dock_1` to `dock_3` (vehicle, right,
  floor 1.2 m, front to rear), `dock_1_side` (service, facing the front,
  1.2 m), `dock_3_side` (service, facing the rear, 1.2 m), `exit_rear` and
  `exit_left` (service, at grade).

Rebuild:

```bash
cd buildings/industrial/elintarviketehdas_panel_skirt
python3 facade_atlas.py export                          # every PNG in export/
blender --background source.blend --python build.py     # tiers, GLBs, preview, variants, sidecar
```

The first `source.blend` comes from the same command without the file.

## Review status

Completed in this repository:

- `scripts/validate_asset.py`: 0 FAIL, 0 WARN on the committed tree.
- `check_layout()`, `check_regions()` and `check_bands()` pass.
- The six views with faces culled from behind, aerials off both corners, eye
  views at the entrance and the docks, 1.8 m figures at the doors.
- The LOD pairs above, by day; every tier lit at night at 60 m; the four
  colours at `LOD0`, and at `LOD2` and `LOD3`; the mip stress set.
- On a level 60 x 40 m lot with an 8 m truck backed to dock 2 and a 1.8 m
  figure: with 1.0 m kept clear at the left and rear lines, the yard is
  18.05 m from the shelters to the right-hand line.
- After the first views the dock doors were darkened, louvres added to the
  air handlers and the panels' tone difference raised; after the tier pairs
  the docks' lips went from yellow to steel, since they popped at `LOD2`,
  and `LOD3`'s stairs, dock fronts and vents were darkened to match.

Pending, outside this repository:

- Consumer import, LOD switching and emission control.
- Consumer mip generation, compression and anisotropic filtering.
- Performance in a representative scene.
- A truck turning into the docks on a real lot; only one standing at a dock
  was looked at.

## Tooling versions

- **Blender 5.3.1** (built 2026-12-13), headless. A known-good diagnostic,
  not a pin.
- **Blender MCP addon: not used.**
- **CPython 3.14.10 with numpy 2.5.5, scipy 1.18.1 and Pillow 13.0.0** for
  the bake.
