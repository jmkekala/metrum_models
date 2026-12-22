# lamellitalo_pulpettiportaat

## Style brief

A Finnish slab block (*lamellitalo*) of 1990-1995: three storeys and three
stairs under a stepped row of single-pitch roofs. Two storeys of red-brown
brick carry a white rendered third storey, parted at one level all round the
building. At each stair a white tower stands forward of the street wall and
over the roofs beside it; the flank on its left is lower than the one on its
right, so three heights repeat three times along the skyline. On the yard side
six stacks of glazed balconies stand on steel posts under light roofs of their
own. White frames, light canopies, nothing black. A generic composite of its
type and period.

## Category and secondary use

`residential/`. 18 dwellings, six to a stair, two to a landing; no secondary
use.

## Hero/landmark status

Ordinary building, no budget exception.

## Footprint

Walls **39.60 x 10.80 m** with the towers, which stand 0.60 m forward; the
flanks and gables are 10.20 m deep. Plan bounds of `LOD0`
**40.20 x 13.60 m**, height 13.20 m. The verges set the bounds at the ends,
0.30 m out; the canopies in front (1.20 m off the towers) and the balcony roofs
behind (1.60 m off the yard wall) set the depth. The walls' centre lies 0.20 m
in front of the pivot.

## Story height

3.00 m: floors at 0.60, 3.60 and 6.60 m.

## Door leaf height

- **Street doors:** three, leaf 1.00 x 2.10 m, with a side light on the
  viewer's right and a 0.25 m transom light over both; the whole opening is
  1.70 x 2.40 m. The leaf, not the opening, stands on the stair's axis.
- **Balcony doors:** behind the balconies' glazing, not modelled.

## Window sills

Heights over the flat's floor, or over the ground where stated:

| Window | Size (m) | Sill | Head |
| --- | --- | ---: | ---: |
| Flats, all sides | 1.3 x 1.4 | 0.90 | 2.30 |
| Bathrooms, street | 0.8 x 0.45 | 1.85 | 2.30 |
| Stairs, three a tower | 1.2 x 1.5 | 3.62, 6.62 and 9.62 over the ground | 5.12, 8.12 and 11.12 |

The bathroom slots are chest-high on purpose; their heads line up with the
windows'. The stair windows stand about half a storey off the flats'. Each
gable has one window a storey.

## Eave overhang

0.30 m at both eaves and at the gable ends. Between two roofs of a row the
higher one stands 0.15 m (a tower) or 0.12 m (a right flank) over the lower:
a narrow edge, as such steps are built, that leaves the wall under it in view.

## Construction

- **Roofs:** nine slabs 0.28 m thick measured upright, all falling to the yard
  at 1:6. Sheet at the street edge: left flanks 11.70, towers 13.20, right
  flanks 12.30 m; at the yard edge 9.90, 11.30 and 10.50 m. Each tower's roof
  runs the building's whole depth.
- **Walls:** one closed ring with a stepped lid, cut at the plinth's top, the
  brick line and where a band repeats. Each section's lid lies inside its roof
  slab.
- **Roof steps:** between two sections the walls hold only what of the higher
  one's side shows over the lower roof: a 0.15 m sheet flashing, then white
  render up to the higher soffit. Nothing runs down inside.
- **Brick line:** 6.594 m, on a bed joint just under the third floor, level
  round flanks, yard and gables. **The towers** are white from 3.00 m, over
  the canopies, and brick below, so the doors stand in brick.
- **Street, from each stair's axis:** windows at -5.55, -2.75, 3.80 and 5.55 m,
  slots at -4.15 and 2.45 m.
- **Entrances:** recessed 0.30 m at grade on a `door_floor.py` slab, its top
  0.02 m up. The first floor is at 0.60 m; the rest of the rise is indoors.
  Canopy 3.00 x 1.20 m, underside 2.72 m at the wall, falling outward, on two
  round posts.
- **Yard, from each stair's axis:** windows at 1.05 m to either side, a balcony
  stack centred 4.20 m to either side.
- **Balconies:** slabs 0.18 m thick, 3.60 x 1.52 m, 0.02 m under the floors;
  boarded parapets to 1.00 m; opaque glazing in white frames above. Square
  steel posts stand beside the slabs from the ground to the stack's own sheet
  roof, whose edge is on the plan bound, 6.80 m.
- **Rainwater:** each roof has its own gutter and one downpipe down the yard
  wall: at the tower's middle, and 6.30 m from the axis on each flank, outside
  the balconies. Nine in all. No eave drops toward the street, so there are no
  snow guards.
- **Roof access:** from the stair through a hatch in each tower's roof, by the
  brief's decision, so there is no wall or roof ladder. The slope is steeper
  than 1:8: a 2.7 m walkway joins the hatch to the tower's ventilation housing.
- `check_layout()` holds the plan bounds and the street doors' places, and the
  openings, pipes, balconies and roof kit clear of each other.

## Per-tier triangle counts

| Tier | Triangles | Ceiling |
| --- | ---: | ---: |
| `LOD0` | 5,274 | 12,000 |
| `LOD1` | 3,838 | 4,000 |
| `LOD2` | 1,474 | 1,500 |
| `LOD3` | 488 | 500 |

The openings (54 street windows, 18 on the yard, 6 on the gables, 9 stair
windows and 3 doors) take most of `LOD0`; then the balcony stacks,
the nine roofs with their steps, and the pipes.

## LOD review

Review camera: perspective, 1920x1080, faces culled from behind. At the
table's 35, 70 and 120 m, 50 degrees vertical FOV; and at 72, 161 and 322 m,
about 1.8, 4 and 8 times the 40.2 m length, where a consumer switching by
screen size would change tier, 75 degrees. Views front, oblique, rear, grazing
and level at the back, at noon; at 70 and 120 m also reversed sun. Eye level,
1.7 m, off a street corner and a yard corner at 72, 161 and 322 m.

| Switch | What changes |
| --- | --- |
| `LOD0` to `LOD1` | Casings go back with the frames into one recess, but the doors keep theirs; the balconies' parapet and glazing share one plane; round posts and pipes go to 4 sides. |
| `LOD1` to `LOD2` | Openings go flat, the street's as one painted strip a flank and storey; canopies, balconies and pipes stand 1.5 mm clear of the walls; hatches and walkways go. |
| `LOD2` to `LOD3` | Street, yard and gables become painted elevations; a balcony stack becomes one painted box, its posts painted; the downpipes are painted. |

The building's mean colour in the frame moves by at most 1.2/255 in any
channel at any switch. Mean absolute difference per pixel, least to most over
the views, in 1/255:

| Switch | Table's distance, 50 degrees | Screen-size distance, 75 degrees |
| --- | ---: | ---: |
| `LOD0`/`LOD1` | 0.7-1.9 | 0.4-1.2 |
| `LOD1`/`LOD2` | 1.1-3.8 | 0.4-1.8 |
| `LOD2`/`LOD3` | 0.6-4.2 | 0.2-0.4 |

- Every tier keeps the nine roofs, the steps between them, the white towers,
  the brick line, the canopies on their posts, the balcony stacks and the vent
  housings.
- The largest change at 70 m is the reveals' shadows going in high sun, so the
  white frames read a little stronger on `LOD2`. At 120 m it is the level yard
  view against reversed sun.
- The walkways and the hatches, 0.75 m square and 0.18 m high, go between
  `LOD1` and `LOD2`: about 12 px wide at 70 m and 50 degrees, 3 px at 161 m and
  75, low against a roof of nearly their own colour.
- **Night,** 72, 161 and 322 m: the lit light in the frame keeps within 5 % at
  each switch, but for the yard from `LOD2` to `LOD3`, 5-8 % less.

## Interior geometry

No buried partitions; the roof steps hold no wall under the lower roof. The
validator marks as hidden 163 of 5,274 triangles on `LOD0`, 110 on `LOD1`, 193
on `LOD2` and 41 on `LOD3`.

- On `LOD0` and `LOD1` they are small exterior faces in narrow places: the
  soffits over a lower roof, the strip of wall over the balconies' roofs and
  the slits beside the balconies.
- On `LOD2` and `LOD3` canopies, balcony stacks and pipes are closed solids
  1.5 mm clear of the walls. Their backs and the wall behind them are hidden;
  joining them would cut the walls and cost more triangles than the backs do.

## Known simplifications

- The balconies are closed boxes: glazing opaque, no doors or rooms behind.
- Brick, render, roof seams, parapet boards, casings, sashes, sills, gutters,
  flashings and door furniture are in the textures.
- No door lamps, stair letters, house number, letter boxes or aerials.
- `LOD2` drops the hatches and walkways, `LOD3` the downpipes' and the balcony
  posts' geometry, for want of triangles.

## Texture set

One 1024 atlas. Seven PNGs, all 1024 x 1024: four albedos and one shared ORM,
normal map and emission mask.

- **Density:** 64 texels/m. **Deviations,** far tiers only: the painted
  elevations 12, the balcony stack 16, `LOD2`'s street strips 24 and the wall
  over a lower roof 28 texels/m. The roof band is compressed down the slope,
  where nothing but the seams' run shows.
- **Layout:** six bands that tile in U (plinth, brick, render, roof, eave,
  verge), with the balcony fronts, the far elevations, the openings, the
  strips, the entrance slab and flat patches above them; the map is in
  `facade_atlas.py`. `check_regions()` and `check_bands()` fail the bake on an
  overlap or a stray id. `atlas.pad()` fills the gutters last.
- **Brick:** `scripts/brickwork.py`'s bond, wrapping in V every 40 courses
  (3.125 m). **Render** wraps in V every 3.25 m. Both fade into their own first
  rows and carry the other end in their gutters.
- **Supersampling:** `atlas.SS` = 4 per axis.
- **Relief for the normal map:** roof seams 25 mm, casings 8 mm, sills 35 mm,
  sashes 14 mm, the gutter 60 mm, verge folds 22 mm, parapet board joints 6 mm,
  door leaf 18 mm, plinth joints 8 mm, render 0.9 mm.
- **Weathering:** `scripts/weathering.py` at the moderate level: soil on the
  plinth, runs on slabs, parapets, sills and the eave board, the roof band and
  the doors. Brick and render take noise only, since their bands repeat up the
  wall.
- **Mip review:** `review_atlas_mips.py` level 2 on `LOD1` at 70 m, 3 on `LOD2`
  at 120 m, 4 on `LOD3` at 240 m, oblique and rear. Bands, openings and
  balconies keep their colours. The strips' windows blur at level 3 and keep
  their places. At level 4 pale lines show in `LOD3`'s brick where two bays
  meet, from the white regions beside it; level 4 is first sampled at about
  900 m, and levels 2 and 3 are clean.

## Glazing treatment

`glazing.rooms()` on the finished albedo: the validator measures **sRGB 57
(linear 0.036)** in all four variants, 0.25-0.26x the trim round it. Roughness
0.09 (median), metallic 0. Inside the Style Direction band.

**Departure, by the brief:** the balconies' glazing is a screen before a light,
open space, not a window on a room, and must stay opaque. It is painted a pale
neutral grey, about sRGB 107-116, roughness 0.20, still darker than its white
frames, and it is outside the glazing mask.

## Variant list

Four, colour only, on the same geometry, ORM, normal map and mask:

| Variant | Brick | Render | Roof | Street door |
| --- | --- | --- | --- | --- |
| `red_brown_white` (default) | red-brown | white | grey sheet | grey-blue |
| `yellow_brick_white` | yellow | white | brown-red sheet | brown |
| `red_brick_grey` | dark red | light grey | dark grey sheet | light grey |
| `brown_brick_cream` | brown | cream | brown-grey sheet | grey-green |

Frames, balconies, plinth, canopies and posts keep their colours.

## Night lighting

- **Mask:** `lamellitalo_pulpettiportaat_emission.png`, shared by every tier
  and colour: every window and the doors' glass, in neutral grey by
  `glazing.night_rooms()`. The balconies' glazing stays dark. The far
  elevations' panes are raised to the light the near tiers' windows give
  (`level_far()`). No other luminous regions.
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

Traced in all four GLBs: one mesh, one opaque material; base colour the default
albedo; metallic-roughness and occlusion the ORM; the normal map at scale 1;
the emission bound with factor zero; external images only.

Pivot: ground level, centre of `LOD0`'s plan bounds, for every tier. Front
faces `-Y` in Blender, `+Z` in the glTF frame.

The facts sidecar `export/lamellitalo_pulpettiportaat.model.json`:

- **footprint:** the walls with the three towers, x -19.80 to 19.80,
  z -5.20 to 5.60;
- **storeys:** 410.40 m2 gross at 0.60, 3.60 and 6.60 m; **dwellings** 18;
- **doors:** `stair_a`, `stair_b` (main) and `stair_c`, entrances at x -13.20,
  0 and 13.20, z 5.60, facing `+Z`, floor 0.02 m. They open to a landing at
  grade, 0.58 m under the first storey, so their `storey` is `null`.

Rebuild:

```bash
cd buildings/residential/lamellitalo_pulpettiportaat
python3 facade_atlas.py export                          # every PNG in export/
blender --background source.blend --python build.py     # tiers, GLBs, preview, variants, sidecar
```

The first `source.blend` comes from the same command without the file.

## Review status

Completed in this repository:

- `scripts/validate_asset.py`: 0 FAIL, 0 WARN on the committed tree.
- `check_layout()`, `check_regions()` and `check_bands()` pass.
- Every separate solid of every exported tier closed, wound one way and facing
  outward.
- The six views, aerials off two corners, and eye views of both long sides and
  an entrance.
- The LOD pairs above, by day, at night and from eye level; the mip stress set;
  every colour at `LOD0` by day and night; the block beside
  `lamellitalo_render_gable` with 1.8 m figures.
- After the first views the balconies' glazing was made paler, the brick
  browner, and the posts run from the ground to the roofs. After the LOD pairs
  `LOD3`'s render was matched to the near tiers', its canopies got their posts
  back, the foot of its balcony stacks was made paler, and its lit panes were
  raised.

Pending, outside this repository:

- Consumer import, LOD switching and emission control.
- Consumer mip generation, compression and anisotropic filtering; the brick,
  the balconies' bars and the street strips are the finest patterns.
- Performance in a representative scene.

## Tooling versions

- **Blender 5.3.1** (hash `6dba84d904e6`, built 2026-12-13), headless. A
  known-good diagnostic, not a pin.
- **Blender MCP addon: not used.**
- **CPython 3.14.10 with numpy 2.5.5, scipy 1.18.1 and Pillow 13.0.0** for the
  bake.
