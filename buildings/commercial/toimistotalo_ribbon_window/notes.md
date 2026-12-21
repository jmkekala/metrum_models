# toimistotalo_ribbon_window

## Style brief

A small Finnish town-centre office (*toimistotalo*) of about 1985: four
storeys of precast panels faced with stack-bonded glazed tile, with ribbon
windows between pale concrete strings. The ground floor is dark glazing set
back behind piers under a metal fascia. Off the front's centre a glazed
stair runs the full height between two strips of dark tile, over the
entrance and its small canopy. The gables have one window a floor, the rear
repeats the ribbons over a service door and two cooling units. A plant room
in dark sheet stands on the flat roof. The sign reads `TILITOIMISTO`, the
generic word for an accountant's office. A generic composite of its type and
period.

## Category and secondary use

`commercial/`. An office on every floor; no secondary use.

## Hero/landmark status

Ordinary building, no budget exception.

## Footprint

Walls **24.0 x 14.4 m**. Plan bounds of `LOD0` **24.12 x 15.46 m**, height
16.0 m (the plant room; the parapet's top is 13.7 m). Outside the walls
stand the fascia (0.06 m), the canopy (0.24 m in front) and at the rear the
yard units and the caged ladder, which sets the rear extent, 0.82 m from the
wall. The pivot is 0.29 m behind the walls' centre for that reason.

## Story height

Ground storey 3.6 m, the three upper ones 3.2 m, floors at 3.6, 6.8 and
10.0 m, the roof deck at 13.2 m. The taller ground floor is the authored
one: a public ground floor under a fascia.

## Door leaf height

- **Entrance:** a pair of glazed leaves 2.1 m high, 1.7 m together, with a
  transom light over them up to the canopy at 2.6 m and one more above it.
- **Service door,** rear: a plain leaf 0.9 x 2.1 m in a 1.0 x 2.15 m opening.

## Window sills

Upper floors: sill 0.9 m, head 2.3 m over the floor, a 1.4 m band. The
ground storey's panel starts on the 0.4 m plinth, so the windows of the rear
and gables there have sill 1.3 m and head 2.7 m over the floor: high, below
the 1.4 m limit, and right for offices beside a yard. The set-back front is
glazed from its base panel up.

## Eave overhang

None: a flat roof behind a parapet, with a thin metal coping standing 0.04 m
proud.

## Construction

The facade's module is the 1.2 m window light. The front is six 3.6 m bays
and one 2.4 m stair bay, two bays from the left, centred on x = -3.6.

- **Body:** one closed box, its walls split at the storeys and, on the front,
  round the stair; parapet and deck belong to it. The openings are cut out
  with `asset_build.difference()`, one long recess to a ribbon, 0.12 m deep
  (the stair 0.15 m); the cutters carry the glazing, the reveals and the
  slabs. The rest is unioned on, both with `snap=asset_build.SNAP`.
- **Set-back front:** 0.9 m back between the 0.6 m corner piers, 2.95 m to its
  soffit, with six free-standing piers 0.5 x 0.4 m on the bay lines.
- **Floors:** `door_floor.py`'s slab, top 0.02 m, along the whole set-back
  front and in the service door, on every tier.
- **Roof plant:** the plant room 9.6 x 4.8 x 2.8 m, a cooling unit, two
  exhausts and three round fans. Inside drains, so no gutter and no
  downpipes.
- **Access:** a caged wall ladder at the rear, x = -10.8, on the 2.4 m of wall
  beside the ribbons; `roof_safety`'s lean kit in the coping's metal. A flat
  roof needs no roof ladder or walkway.
- **Tiers:** all from the same tables in `build.py` (`WINDOWS`, `ZONES`,
  `PIERS`); every number the atlas shares is in `facade_atlas.py`.

## Per-tier triangle counts

| Tier | Triangles | Ceiling |
| --- | ---: | ---: |
| `LOD0` | 2,330 | 12,000 |
| `LOD1` | 1,858 | 4,000 |
| `LOD2` | 1,448 | 1,500 |
| `LOD3` | 498 | 500 |

On `LOD0` the ladder and cage take 924, the set-back front with its piers,
fascia and canopy about 400, the roof plant 346, the window reveals 149. A
ribbon is one recess, not one a window, which is why the count is low for
the building's size.

## LOD review

Review camera: perspective, 1920x1080, 50 degrees vertical FOV, at the
table's switches, 35, 70 and 120 m; and 75 degrees at 43, 96 and 193 m,
1.8, 4 and 8 times the 24.12 m width, where a consumer switching by screen
size would change tier. Views front, oblique, rear and right; noon, reversed
sun and night; faces culled from behind.

| Switch | What changes |
| --- | --- |
| `LOD0` to `LOD1` | The ladder's rungs and the cage thin, the fans go from 10 to 8 sides. |
| `LOD1` to `LOD2` | The ladder thins again, the fans have 6 sides, the yard units lose their pads and the roof's cooling unit its skids. |
| `LOD2` to `LOD3` | The windows, the stair and the coping go flat; the fans, the rungs and the hoops go; the plant room keeps the louvres on its front only; the yard units become one box with the pair painted on it; the canopy keeps only its front edge. The set-back front, its piers and the service door stay recessed. |

Pixels changed by more than 12/255 between the pair, of 2.07 million, noon,
the four views:

| Switch | Table's distance, 50 degrees | Screen-size distance, 75 degrees |
| --- | ---: | ---: |
| `LOD0`/`LOD1` | 0-498 | 0-63 |
| `LOD1`/`LOD2` | 0-205 | 0-26 |
| `LOD2`/`LOD3` | 116-2,271 | 10-209 |

- **At 120 m the last switch can be seen** when the pair is compared side by
  side: the fans vanish, and seen obliquely the gable's upper windows look
  paler, as they lose the shade of their reveals. It is plainest on
  `red_tile`, whose tile is close to the glass in brightness. A consumer with
  triangles to spare should hold `LOD2` to about 190 m.
- By night the largest change is in the same windows: 3,977 pixels at 120 m
  oblique, 660 at 193 m. Every lit window stays lit on every tier.

## Interior geometry

No buried partitions. The validator's hidden-surface test marks 218
triangles on `LOD0` (11.0 m2 of them vertical), 150 on `LOD1`, 90 on `LOD2`
and 48 on `LOD3`. A denser test, 2,000 directions from four points on each
triangle, leaves 142, 111, 85 and 48, all of them closure faces deliberately
kept:

- the backs of the six piers and the fascia's inner face over the soffit,
  which face the glazing (the vertical area): seen only by a camera standing
  in the set-back;
- undersides on the roof: the cooling unit, the fans' caps, and small faces
  of the ladder kit;
- on `LOD3` the undersides of boxes 2 mm over the deck, the plant room's
  among them (51 m2 together), and the piers' ends.

## Known simplifications

- Tile, panel joints, concrete strings, mullions, opening lights, louvres,
  the plant room's ribs and its door are in the textures.
- The sign's letters are painted, with relief in the normal map.
- The cooling units' pipework and the roof's lightning protection are left
  out.
- The set-back front has no ceiling lamps.
- `LOD3` has no fans, and louvres only on the plant room's front.

## Texture set

One 1024 atlas. Six PNGs, all 1024 x 1024: three albedos and one shared ORM,
normal map and emission mask.

| Region | Density (texels/m) |
| --- | ---: |
| Walls, windows, stair, ground floor, fascia, sign, doors, slabs | 71.1 |
| Roof plant, louvres | 40 |
| Plant room's sheet | 35.6 |
| `LOD3`'s pair of yard units | 16 |
| Roof plan | 10 |
| `LOD3`'s whole gable | 8 |

- **Deviations:** 71.1 texels/m instead of 64, so that 14.4 m, twelve window
  lights, fill the sheet and every band wraps on a bay line. The lower
  densities are on the roof or for the far tier only.
- **Layout:** five bands that tile in U (plinth, one storey of wall, window
  lights, fascia, coping), unique regions above them, patches at the head;
  the map is in `facade_atlas.py`'s docstring. `check_regions()` and
  `check_bands()` fail the bake on an overlap or a wrong size. `atlas.pad()`
  fills the gutters last.
- **Tile:** 0.2 x 0.1 m, stack-bonded: six to a window light, 32 courses to a
  storey.
- **Supersampling:** `atlas.SS` = 4 per axis.
- **Relief for the normal map:** tile joints -3 mm, panel joints -8 mm,
  strings 12 mm, frames 30 mm, opening lights and sills 45 mm, sheet ribs
  30 mm, letters 50 mm.
- **Weathering:** `scripts/weathering.py` at the moderate level: runs under
  the strings, splash at the plinth and the glazing's foot, blotches on the
  roof, spots round the outlets.
- **Mip review:** `review_atlas_mips.py` level 2 at 70 m, 3 at 120 m, 4 at
  193 m, day and night: no colour leaks at the coping, the strings or the
  dark tile. One level for the whole atlas blurs `LOD3`'s gable far more than
  a sampler would, its own density being low; at level 1, about what it is
  sampled at from 193 m, it matches `LOD2`.

## Glazing treatment

`glazing.rooms()` on the finished albedo: the validator measures **sRGB 59
(linear 0.040)** in all three variants, 0.28-0.30x the trim round it.
Roughness about 0.09, metallic 0. Inside the Style Direction band, no
departure.

## Variant list

Three, colour only, on the same geometry, ORM, normal map and mask:

| Variant | Tile | Strings | Frames and metal | Letters |
| --- | --- | --- | --- | --- |
| `sand_clinker` (default) | sand | pale concrete | dark brown | dark blue |
| `red_tile` | muted red | pale concrete | grey-brown | off-white |
| `white_tile` | off-white | light grey concrete | muted blue-green | dark blue |

One coherent scheme to a building; the dark tile at the stair goes with the
metal.

## Night lighting

- **Mask:** `toimistotalo_ribbon_window_emission.png`, shared by every tier
  and colour: every window, the stair, the ground floor's glazing and the
  entrance, in neutral grey by `glazing.night_rooms()`.
- **The sign** is lit too, its letters in cool white (188, 220, 255): the
  mask's only coloured pixels, about 6,400, which the validator reports as
  luminous fixtures. It shares the mask's one control.
- **Reference lit factor:** linear (1.0, 0.90, 0.76).
- **Default off:** `emissiveFactor [0, 0, 0]` on all four tiers, the
  `emissiveTexture` binding intact.
- **Control:** one factor per placed building. Windows share regions, so no
  window, and not the sign alone, can be lit by itself.
- **`variants.png`:** three colours at `LOD0`, day above night at the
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

The facts sidecar `export/toimistotalo_ribbon_window.model.json`:

- **footprint:** the outer wall faces, 24.0 x 14.4 m, the set-back front
  counted to the piers' line;
- **storeys:** the ground, 325.1 m2 without the strip in front of its
  glazing, and three of 345.6 m2; the plant room is machinery, not a floor;
  **dwellings** 0;
- **doors:** `entrance` (main, front) and `service` (rear), both at
  x = -3.6 with their floor at 0.02 m. The entrance's threshold is on the
  wall plane, its leaves 0.9 m behind it.

Rebuild:

```bash
cd buildings/commercial/toimistotalo_ribbon_window
python3 facade_atlas.py export                          # every PNG in export/
blender --background source.blend --python build.py     # tiers, GLBs, preview, variants, sidecar
```

The first `source.blend` comes from the same command without the file.

## Review status

Completed in this repository:

- `scripts/validate_asset.py`: 0 FAIL. One WARN: `source.dirty`, the sidecar
  being written from an uncommitted tree.
- `check_layout()`, `check_regions()` and `check_bands()` pass.
- The six views, aerials off two corners, eye views at the entrance and the
  rear, a street view, 1.8 m figures at the doors.
- The LOD pairs above, day and night; all three colours at `LOD0` and
  `LOD3`; the mip stress set.
- The sign's ink gaps measured on the atlas: twelve separate letters, every
  gap 0.20-0.21 m.
- After the first views the strings were made paler, the louvres finer (they
  read as windows) and the last bay's glazing corrected; later the red tile
  was muted.

Pending, outside this repository:

- Consumer import, LOD switching and emission control.
- Consumer mip generation, compression and anisotropic filtering; the
  louvres are the finest pattern.
- Performance in a representative scene.

## Tooling versions

- **Blender 5.3.1** (hash `6dba84d904e6`, built 2026-12-13), headless. A
  known-good diagnostic, not a pin.
- **Blender MCP addon: not used.**
- **CPython 3.14.10 with numpy 2.5.5, scipy 1.18.1 and Pillow 13.0.0** for the bake.
