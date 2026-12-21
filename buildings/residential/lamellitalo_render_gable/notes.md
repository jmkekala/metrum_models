# lamellitalo_render_gable

## Style brief

A Finnish slab block (*lamellitalo*) of 1953-1960: three storeys of rough-cast
render on a grey concrete cellar plinth, under a plain 1:2 gable of cement
tiles. Three stairs in a row, two flats to a landing. On the street side each
stair has its glazed timber door at grade under a small gabled concrete canopy,
and above it windows that stand half a storey off the flats', the mark of the
type. On the yard side every flat has a cantilevered balcony with a solid
front. As built: no glazed balconies, no added insulation, no later canopies.
A generic composite of its type and period.

## Category and secondary use

`residential/`. 18 dwellings, six to a stair; no secondary use. The plinth
holds cellars and stores.

## Hero/landmark status

Ordinary building, no budget exception.

## Footprint

Walls **39.60 x 11.20 m**. Plan bounds of `LOD0` **40.20 x 13.60 m**, height
14.39 m (the stacks; the ridge is at 13.39 m). The verges set the bounds at the
ends, 0.30 m out; the canopies in front and the balconies behind are both
1.20 m deep, so the pivot lies on the walls' own centre, offset (0, 0).

## Story height

3.00 m: floors at 1.20, 4.20 and 7.20 m. Real blocks of the type are about
2.8 m; 3.00 keeps to the catalog's band.

## Door leaf height

- **Street doors:** three, leaf 1.00 x 2.10 m between two side lights, with a
  0.35 m transom light above the leaf; the whole opening is 1.50 x 2.45 m.
- **Balcony doors:** 18, 0.80 x 2.14 m, frame included. They are not in the
  sidecar.

## Window sills

Heights over the flat's floor, or over the ground where stated:

| Window | Size (m) | Sill | Head |
| --- | --- | ---: | ---: |
| Flats, street and gables | 1.5 x 1.3 | 0.90 | 2.20 |
| Living rooms, yard | 1.8 x 1.3 | 0.90 | 2.20 |
| Kitchens, on the balconies | 1.1 x 1.3 | 0.90 | 2.20 |
| Stairs, two a stair | 1.4 x 1.4 | 3.55 and 6.55 over the ground | 4.95 and 7.95 |
| Stairs, top | 1.4 x 0.5 | 9.15 over the ground | 9.65 |
| Cellar | 0.8 x 0.4 | 0.45 over the ground | 0.85 |

The stair windows' centres, 4.25 and 7.25 m, lie halfway between the flats',
2.75, 5.75 and 8.75 m. A third full window would run into the eave, so the last
flight has a low one, as such stairs do.

## Eave overhang

0.40 m at the eaves, 0.30 m at the verges.

## Construction

- **Walls:** one closed ring, cut at the plinth's top and at 4.20, 7.20 and
  10.37 m so the render band can repeat every 3.0 m without a seam. The stair
  windows cross those lines; both regions are notched round them.
- **Roof:** one chevron slab, 0.34 m thick measured upright, joined with the
  walls by `asset_build.union()` with `snap=asset_build.SNAP`. The walls run
  0.12 m into it and are trimmed to the soffit.
- **Street, from each stair's axis:** flat windows at 3.10 and 5.20 m to either
  side, cellar windows under them. The entrance is recessed 0.30 m at grade on
  a `door_floor.py` slab, its top 0.02 m up. The canopy is 2.60 x 1.20 m.
- **Yard, from each stair's axis:** balcony 2.60 x 1.20 m centred 1.90 m out,
  with its door at 1.22 and the kitchen window at 2.41 m, both between its
  sides; the living-room window at 4.90 m. A living-room window beside its own
  balcony door would not fit between the balcony's sides.
- **Balconies:** a 0.16 m slab, its floor 0.05 m under the flat's, with a
  front and sides 1.00 m high and 0.08 m thick, open to the sky.
- **Stacks:** three rendered vent stacks on the ridge over the stairs,
  1.60 x 0.70 m and 1.00 m over it, with a sheet cap; each open round a flue
  0.90 m deep, whose floor is 0.10 m over the ridge.
- **Rainwater:** four downpipes an eave, one at each end and one on each line
  between two stairs.
- **Roof access:** from the attic through a hatch in the rear slope beside the
  middle stack, by the brief's decision, so there is no wall or roof ladder. A
  2.3 m walkway runs from the hatch along the stack.
- **Snow guards:** two bars, 3.6 m long, over each street door, in the tiles'
  colour.

## Per-tier triangle counts

| Tier | Triangles | Ceiling |
| --- | ---: | ---: |
| `LOD0` | 5,116 | 12,000 |
| `LOD1` | 3,648 | 4,000 |
| `LOD2` | 1,498 | 1,500 |
| `LOD3` | 492 | 500 |

The 134 openings take most of `LOD0`, about 26 each, then the 18 balconies and
the eight downpipes. It stays under half its ceiling because the massing is one
box under one roof. On `LOD2` a flat opening still costs 8.

## LOD review

Review camera: perspective, 1920x1080, faces culled from behind. At the
table's 35, 70 and 120 m, 50 degrees vertical FOV; and at 70, 160 and 320 m,
about 1.8, 4 and 8 times the 40.2 m length, where a consumer switching by
screen size would change tier, 75 degrees. Views front, oblique, rear, grazing
and level at the back, at noon; at 120 m also reversed sun and dusk.

| Switch | What changes |
| --- | --- |
| `LOD0` to `LOD1` | The surrounds go back with the frames into one recess, but the street doors keep theirs; the cellar windows go flat; the pipes go from 8 sides to 4. |
| `LOD1` to `LOD2` | All openings go flat, the cellar windows into a painted plinth; balconies become boxes whose tops are painted as the wall and door seen over the front; the walkway, the snow guards and the stacks' caps go; the pipes run straight. |
| `LOD2` to `LOD3` | Street and yard walls become one painted quad a stair; the canopies become wedges; the pipes are painted. |

The building's mean colour in the frame moves by at most 1.8/255 in any
channel at any switch. Mean absolute difference per pixel, least to most over
the five views, in 1/255:

| Switch | Table's distance, 50 degrees | Screen-size distance, 75 degrees |
| --- | ---: | ---: |
| `LOD0`/`LOD1` | 0.6-2.8 | 0.5-2.2 |
| `LOD1`/`LOD2` | 1.4-4.0 | 0.9-2.8 |
| `LOD2`/`LOD3` | 0.8-3.4 | 0.5-1.8 |

- The largest change is the reveals' shadows going at 70 m in high sun. The
  walkway and the snow guards also go there; at 160 m, where a consumer that
  switches by screen size makes that change, they are under a pixel thick.
- Balconies, canopies, stacks and hatch are on every tier, with the window
  rhythm and the stairs' half-storey offset.
- Reversed sun on the yard side changes most, since the reveals and the
  balconies' insides then carry shadows: at 70 m, 50 degrees, 19,685 pixels
  of 2.07 million differ by more than 12/255 between `LOD1` and `LOD2`; at
  160 m, 75 degrees, 1,566.
- Seen from straight above, the balconies' painted tops on `LOD2` and `LOD3`
  show wall and door where the nearer tiers show floor.
- On `LOD3` some panes are paler than on `LOD2`: each bay's windows carry rooms
  of their own.
- Night at 120 m: the lit pattern matches from `LOD1` to `LOD3`, single panes
  differing in level.

## Interior geometry

No buried partitions. The validator marks as hidden 72 of 5,116 triangles on
`LOD0`, 47 on `LOD1`, 140 on `LOD2` and 43 on `LOD3`.

- On `LOD0` and `LOD1` the large ones are the inner faces of the balconies'
  fronts: exterior surface, seen from above and from the doors.
- On `LOD2` and `LOD3` the balconies, canopies and downpipes, and on `LOD3`
  the hatch, are closed solids standing 1.5 mm or more clear of the building.
  Their backs and the wall behind them are hidden. Joining them to the wall
  would cut it, and cost more triangles than the backs do.

## Known simplifications

- The balconies' fronts are solid; their rail is painted.
- Render, shutter marks, tiles, surrounds, sashes, sills, gutters and door
  furniture are in the textures.
- No door lamps, stair letters, house number, letter boxes or aerials.
- `LOD2` drops the walkway, the snow guards and the stacks' caps, and `LOD3`
  the downpipes' geometry, for want of triangles.

## Texture set

One 1024 atlas. Seven PNGs, all 1024 x 1024: four albedos and one shared ORM,
normal map and emission mask.

- **Density:** 64 texels/m. **Deviations:** the far tiers' painted bays,
  13 texels/m (`LOD3`'s street and yard walls and `LOD2`'s plinth), and the
  balconies' painted tops on those tiers, 32 texels/m.
- **Layout:** five bands that tile in U (plinth, render, roof, eave, verge),
  with the openings, the balcony front, two bays, the entrance slab and flat
  patches above them; the map is in `facade_atlas.py`'s docstring.
  `check_regions()` and `check_bands()` fail the bake on an overlap or a stray
  id. `atlas.pad()` fills the gutters last.
- **Render:** wraps in V every 192 px (3.0 m): its last 32 rows fade into the
  rows below its first, in every channel, and 14 rows of gutter come from the
  other end.
- **Roof:** cement tiles 0.31 m wide, 19 courses and a ridge tile, at true
  scale up the slope.
- **Supersampling:** `atlas.SS` = 4 per axis.
- **Relief for the normal map:** rough-cast 3.2 mm (one sigma), tile rolls
  30 mm and laps 22 mm, surrounds 6 mm, sills 35 mm, sashes 12 mm, the gutter
  70 mm, verge boards 22 and 44 mm.
- **Weathering:** `scripts/weathering.py` at the moderate level: soil and runs
  on the plinth, runs on the balcony fronts, sills, the roof band, the gutter
  and the doors. The render takes noise only, since its band repeats up the
  wall.
- **Mip review:** `review_atlas_mips.py` levels 2 and 3 on `LOD0`, `LOD2` and
  `LOD3` at 70 m: wall, roof and trim keep their colours, with no leaks at the
  eaves or surrounds. The painted bays blur at level 3, nearer than `LOD3` is
  meant for, and keep their window rhythm.

## Glazing treatment

`glazing.rooms()` on the finished albedo: the validator measures **sRGB 52
(linear 0.030)** in all four variants, 0.23-0.25x the trim round it. Roughness
0.09 (median), metallic 0. Inside the Style Direction band, no departure.

## Variant list

Four, colour only, on the same geometry, ORM, normal map and mask:

| Variant | Render | Roof | Balcony fronts |
| --- | --- | --- | --- |
| `ochre_yellow` (default) | ochre yellow | red tile | pale grey-green |
| `cream` | warm cream | grey tile | grey |
| `light_brick_brown` | light brick brown | grey tile | off-white |
| `grey_beige` | grey beige | red tile | off-white |

Surrounds, frames, plinth and canopy edges keep their colours; the sheet metal
and the doors' stain vary a little.

## Night lighting

- **Mask:** `lamellitalo_render_gable_emission.png`, shared by every tier and
  colour: every window, the cellar's too, and the doors' glass, in neutral
  grey by `glazing.night_rooms()`. No other luminous regions.
- **Reference lit factor:** linear (1.0, 0.88, 0.72).
- **Default off:** `emissiveFactor [0, 0, 0]` on all four tiers, the
  `emissiveTexture` binding intact.
- **Control:** one factor per placed building. Windows of a kind share a
  region, so no flat or stair can be lit by itself.
- **`variants.png`:** four colours at `LOD0`, day above night at the reference
  factor, camera and exposure fixed. Light on the ground in the night row is
  the preview's bounce, simulated; spill is the consumer's.
- **Pending in the consumer:** distant filtering under emission, switches when
  lit.

## Export

`.glb` + external PNGs through `scripts/asset_build.py`: `export_yup=True`,
`export_apply=True`, `export_keep_originals=True`, no cameras or lights;
emission exported lit and its factor rewritten to zero;
`strip_embedded_images()` on every tier.

Checked by the validator on all four tiers: one mesh, one material slot;
external images only; the emission bound and default off; the normal map bound
at scale 1.

Pivot: ground level, centre of `LOD0`'s plan bounds, for every tier. Front
faces `-Y` in Blender, `+Z` in the glTF frame.

The facts sidecar `export/lamellitalo_render_gable.model.json`:

- **footprint:** the walls, 39.60 x 11.20 m;
- **storeys:** 443.52 m2 gross at 1.20, 4.20 and 7.20 m; the cellar and the
  attic are not listed; **dwellings** 18;
- **doors:** `stair_a`, `stair_b` (main) and `stair_c`, entrances at x -13.20,
  0 and 13.20, z 5.60, facing `+Z`, floor 0.02 m. They open to a landing at
  grade between the cellar and the first storey, so their `storey` is `null`.

Rebuild:

```bash
cd buildings/residential/lamellitalo_render_gable
python3 facade_atlas.py export                          # every PNG in export/
blender --background source.blend --python build.py     # tiers, GLBs, preview, variants, sidecar
```

The first `source.blend` comes from the same command without the file.

## Review status

Completed in this repository:

- `scripts/validate_asset.py`: 0 FAIL. One WARN: `source.dirty`, the sidecar
  being written from an uncommitted tree.
- `check_layout()`, `check_regions()` and `check_bands()` pass.
- The six views, aerials off two corners, and eye views of the street side,
  the yard side and an entrance, with a 1.8 m figure.
- The LOD pairs above; night on `LOD1` to `LOD3`; every colour at `LOD0`, and
  `light_brick_brown` on `LOD3` too; the mip stress set.
- After the first views the render's pits, which read as mould, were made
  paler, the sashes slimmer, the stair windows given a low light instead of a
  side casement, the canopies thicker with a sheet top, the stacks a cap, the
  snow guards the tiles' colour, and three wall colours moved apart. After the reversed-sun
  set the balconies' painted tops, which read as grey lids, were repainted.

Pending, outside this repository:

- Consumer import, LOD switching and emission control.
- Consumer mip generation, compression and anisotropic filtering; the roof
  tiles and the painted bays are the finest patterns.
- Performance in a representative scene.

## Tooling versions

- **Blender 5.3.1** (hash `6dba84d904e6`, built 2026-12-13), headless. A
  known-good diagnostic, not a pin.
- **Blender MCP addon: not used.**
- **CPython 3.14.10 with numpy 2.5.5, scipy 1.18.1 and Pillow 13.0.0** for the
  bake.
