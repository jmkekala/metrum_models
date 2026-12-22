# elementtitalo_parveketornit

## Style brief

A long Finnish apartment block (*kerrostalo*) of 1992-2002 in large painted
concrete elements with wide, visible joints: a darker grooved ground storey,
five storeys in one muted colour and a white top storey set back at both ends
for terraces. On the street three white stair bays with full-height glazing
rise over the flat roof, between columns of bay windows. On the yard nine
towers of glazed balconies stand on round posts, white slab edges and glazing
bars over pale panels, their steel caps above the roof's edge. White frames,
nothing black. A generic composite of its type and period.

## Category and secondary use

`residential/`. 54 dwellings, nine on each of the six upper storeys, one
balcony to a dwelling. The ground storey holds the stair halls, stores and
technical rooms; no secondary use.

## Hero/landmark status

Ordinary building, no budget exception.

## Footprint

Walls **61.20 x 11.90 m** with the stair bays, which stand 0.90 m forward; the
gables are 11.00 m deep. Plan bounds of `LOD0` **61.30 x 13.80 m**, height
22.90 m, symmetric about the pivot. The terraces' copings set the bounds at the
ends (x +-30.65); the stair bays' caps in front and the balcony towers behind
set the depth (6.90 m each way).

## Story height

3.00 m: the ground storey at 0, the residential floors at 3.00 to 18.00 m. The
roof's edge is at 21.60 m, 3.60 m over the top floor, for the roof's own depth
and its raised edge.

## Door leaf height

- **Street doors:** three, leaf 1.00 x 2.10 m on the stair's axis, a side light
  on each side and a transom light over them; the whole opening is
  2.40 x 2.60 m. The stair's glazing starts at 3.00 m, apart from it.
- **Terrace doors:** leaf 1.00 x 2.15 m, one on each end terrace; not in the
  sidecar.
- **Balcony doors:** behind the balconies' glazing, not modelled.

## Window sills

Heights over the storey's floor:

| Window | Size (m) | Sill | Head |
| --- | --- | ---: | ---: |
| Flats, all sides | 1.5 x 1.4 | 0.90 | 2.30 |
| Bay windows, front | 2.4 x 1.4 | 0.90 | 2.30 |
| Bay windows, cheeks | 0.45 x 1.4 | 0.90 | 2.30 |
| Common rooms, ground storey, street | 1.5 x 1.4 | 0.90 | 2.30 |
| Stores, ground storey | 1.2 x 0.5 | 1.90 | 2.40 |
| Stairs | 2.2 wide, 3.00 to 21.00 m over the ground | | |

The store windows are high on purpose. Each gable has one window a storey.

## Eave overhang

None: a flat roof behind a raised sheet edge, drained inside, so there are no
gutters, downpipes or snow guards. The stair bays' caps project 0.10 m and the
balcony towers' 0.05 m.

## Construction

- **One closed solid a tier,** meshed directly, wall element by wall element;
  bay windows, stair bays, balcony towers and terraces are steps of its
  outline, so nothing is buried. `element_facade.conform()` gives neighbours
  the same corners, and `split_long()` triangulates the walls with corners in
  line, which the exporter would split into triangles without area. Loose
  closed solids beside it: posts, terrace copings, roof hatches and vents, and
  on `LOD3` the bay windows.
- **Street, from the axis:** stair bays at 0 and +-21.60 m, 4.20 m wide, front
  at 6.80 m; walls between at 5.90 m; bay windows 3.00 m wide and 0.80 m deep,
  5.00 m to either side of each stair, from 3.00 to 18.00 m.
- **Stair bays:** walls to 22.60 m, cap to 22.90 m, 1.30 m over the roof's
  edge; they run 4.80 m back over the roof as low machine rooms. White above
  the ground storey. The glazing is one strip through six storeys.
- **Entrances:** recessed 0.90 m at grade on a `door_floor.py` slab, its top
  0.02 m up, on every tier.
- **Yard:** nine towers 4.20 x 1.80 m on a 6.40 m pitch, underside 2.78 m, cap's
  top 22.10 m, 0.50 m over the roof's edge; one window a storey in the 2.20 m
  of wall between two. Two round posts a tower, 0.30 m thick, 0.35 m in from
  the edges. The top balcony is taller, with a second row of lights. One
  light of each front is painted open, on a side that varies from balcony to
  balcony.
- **End terraces:** the top storey stops 2.40 m short of each gable; deck at
  18.00 m, parapet to 19.10 m, coping above.
- **Roof access:** from the stairs through three roof hatches, by the brief's
  decision, so there is no wall ladder; the deck is flat and has no walkway.
- `check_layout()` holds the plan bounds and the street doors' places, and the
  openings, elements, towers and roof equipment clear of each other.

## Per-tier triangle counts

| Tier | Triangles | Ceiling |
| --- | ---: | ---: |
| `LOD0` | 8,460 | 12,000 |
| `LOD1` | 3,992 | 4,000 |
| `LOD2` | 1,496 | 1,500 |
| `LOD3` | 480 | 500 |

The block is 61 m long and seven storeys high. On `LOD0` the 54 balconies'
stepped faces and the recessed openings take most of the count; on `LOD1` the
street's openings do.

## LOD review

Review camera: perspective, 1920x1080, faces culled from behind. At the
table's 35, 70 and 120 m, 50 degrees vertical FOV; and at 110, 245 and 490 m,
about 1.8, 4 and 8 times the 61.3 m length, where a consumer switching by
screen size would change tier, 75 degrees. Views front, oblique, rear, grazing
and level at the back, at noon; at 70 and 120 m also reversed sun. Eye level,
1.7 m, off a street corner and a yard corner at 110, 245 and 490 m.

| Switch | What changes |
| --- | --- |
| `LOD0` to `LOD1` | The balconies' panels, glazing and slab edges share one plane; the yard's windows and the bay windows' cheeks go flat; posts go from 10 to 4 sides. |
| `LOD1` to `LOD2` | All openings but the entrances go flat, one painted tile an element; gables, yard walls and tower sides become painted elevations; the towers' caps lose their 0.05 m edge; posts go to 3 sides; copings, hatches and vents go; the roof lies level with its edge. |
| `LOD2` to `LOD3` | The street too becomes painted elevations; a tower is one box from the ground, its posts and the dark behind them painted; the terraces are closed at the parapet's top by a deck-coloured lid. |

Mean absolute difference per pixel in the building's frame, least to most over
the views, in 1/255:

| Switch | Table's distance, 50 degrees | Screen-size distance, 75 degrees | Eye level |
| --- | ---: | ---: | ---: |
| `LOD0`/`LOD1` | 0.3-4.6 | 0.2-2.1 | 0.3-4.7 |
| `LOD1`/`LOD2` | 1.3-8.1 | 0.8-4.4 | 1.3-4.0 |
| `LOD2`/`LOD3` | 0.9-7.5 | 0.5-1.3 | 1.0-2.2 |

The mean level of the frame moves by at most 2.0/255 at any switch.

- Every tier keeps the white top storey, the three stair bays over the roof
  and their caps, the six columns of bay windows, the nine balcony towers over
  the roof's edge, the setbacks at the ends and the recessed entrances.
- The largest change is at 70 m from the front in high sun: the reveals'
  shadows go, so the frames read a little lighter on `LOD2`.
- Hatches and vents go between `LOD1` and `LOD2`: about 1 m and 0.7 m wide,
  17 px and less at 70 m and 50 degrees, 3 px at 245 m and 75, seen only
  from above.
- **Night,** 110, 245 and 490 m: the lit light in the frame keeps within 7 % at
  each switch, but for the raised yard view from `LOD1` to `LOD2`, 16 % less:
  there the towers hide most of the windows between them.
- `LOD2` and `LOD3` leave out the copings, so their plan is 61.20 x 13.80 m,
  0.05 m less at each end, on the same pivot.

## Interior geometry

No buried partitions. The validator marks as hidden 272 of 8,460 triangles on
`LOD0`, 90 on `LOD1`, 18 on `LOD2` and 17 on `LOD3`.

- On `LOD0` and `LOD1` they are the parapets' tops under the copings, the
  slivers of wall beside the balconies' set-back faces, and the feet of posts
  and roof equipment.
- On `LOD2` they are the posts' tops, 1.5 mm under the slabs.
- On `LOD3` the bay windows are closed boxes 1.5 mm clear of the wall; their
  backs and the wall behind them are hidden. Joining them would cut the wall
  into more triangles than the backs cost.

## Known simplifications

- The balconies are closed boxes: glazing opaque, no doors or rooms behind.
- Joints, grooves, casings, sashes, sills, glazing bars, panel seams, roofing
  felt and door furniture are in the textures.
- No door lamps, stair letters, house number, letter boxes or aerials.
- The machine rooms on the roof have no door; they are too low for one.
- `LOD2` drops the copings and the roof equipment, `LOD3` the balcony posts'
  geometry and the terraces' depth, for want of triangles.

## Texture set

One 1024 atlas. Seven PNGs, all 1024 x 1024: four albedos and one shared ORM,
normal map and emission mask.

- **Density:** 64 texels/m. Seven storeys do not fit 1024 rows at that density,
  so a wall element of one storey is a region and is repeated up the wall.
  **Deviations:** `LOD2`'s wall tiles, and the yard's on `LOD1`, 25 texels/m;
  the painted elevations of `LOD2` and `LOD3` 10.7 texels/m. The roof band is
  24 texels/m across the laps, 64 along them.
- **Layout:** a roof band that tiles in U and every 2.0 m in V; coloured, white
  and ground-storey elements; stair glazing; balcony storeys and their sides;
  openings; the far tiles and elevations; the entrance slab and flat patches.
  The map is in `facade_atlas.py`. `check_regions()` and the band check fail
  the bake on an overlap or a stray id. `atlas.pad()` fills the gutters last.
- **Joints:** 37 mm, painted along an element's left edge and its foot;
  `build.py` starts each element on that edge. The far elevations' joints are
  darkened to carry the same contrast at their density.
- **Supersampling:** `atlas.SS` = 4 per axis.
- **Relief for the normal map:** joints and grooves 12 mm deep, sashes
  10-12 mm, door leaf 18 mm, the roof's sheet edge 20 mm, balcony rails 25 mm,
  door handles 45 mm.
- **Weathering:** `scripts/weathering.py` at the moderate level: soil and
  splash at the foot of the ground storey only, whose V is height; noise and
  short runs under the joints on the elements and balconies, which repeat up
  the wall; windows' sills and the doors.
- **Mip review:** `review_atlas_mips.py` level 2 on `LOD1` at 70 m, 3 on `LOD2`
  at 120 m, 4 on `LOD3` at 240 m, oblique and rear. No region leaks into
  another. The stair glazing's bars blur at level 3 and the windows fade at
  level 4, which the painted elevations first sample beyond about 1 km.

## Glazing treatment

`glazing.rooms()` on the finished albedo: the validator measures **sRGB 54
(linear 0.033)** in all four variants, 0.24x the trim round it. Roughness 0.08
(median), metallic 0. Inside the Style Direction band. The far tiers' panes are
brought to the near windows' mean level (`level_day()`), since one tile's rooms
repeat over a whole wall.

**Departure, by the brief:** the balconies' glazing is a screen before a light,
open space, not a window on a room, and must stay opaque. It is painted a pale
neutral grey, about sRGB 150, roughness 0.22, darker than its white bars; the
light that stands open is about sRGB 97. Both are outside the glazing mask.

## Variant list

Four, colour only, on the same geometry, ORM, normal map and mask. One body
colour a building, as the type was painted:

| Variant | Elements | Top storey, stair bays | Ground storey | Steel caps | Street door |
| --- | --- | --- | --- | --- | --- |
| `beige_white` (default) | beige | white | grey-brown | blue-grey | blue-grey |
| `pink_grey` | dusty pink | light grey | grey | grey | brown-red |
| `yellow_white` | pale yellow | white | warm grey | grey-green | grey-green |
| `pale_green_white` | pale green | white | grey | brown-red | brown-red |

The balconies' panels take a pale tint of the elements. Frames, slab edges and
posts keep their colours.

## Night lighting

- **Mask:** `elementtitalo_parveketornit_emission.png`, shared by every tier
  and colour: every window, the stairs' glazing and the doors' glass, in
  neutral grey by `glazing.night_rooms()`. The balconies' glazing stays dark.
  The far tiles' and elevations' panes are brought to the light the near tiers'
  windows give (`level_far()`). No other luminous regions.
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

The facts sidecar `export/elementtitalo_parveketornit.model.json`:

- **footprint:** the walls at the ground with the three stair bays,
  x -30.60 to 30.60, z -5.10 to 6.80;
- **storeys:** gross 684.54 m2 at the ground, 698.94 m2 at 3.00 to 15.00 m with
  the bay windows, 631.74 m2 at 18.00 m between the terraces; no balcony or
  terrace counted. **Dwellings** 54;
- **doors:** `stair_a`, `stair_b` (main) and `stair_c`, entrances at x -21.60,
  0 and 21.60, z 6.80, facing `+Z`, floor 0.02 m, storey 0.

Rebuild:

```bash
cd buildings/residential/elementtitalo_parveketornit
python3 facade_atlas.py export                          # every PNG in export/
blender --background source.blend --python build.py     # tiers, GLBs, preview, variants, sidecar
```

The first `source.blend` comes from the same command without the file.

## Review status

Completed in this repository:

- `scripts/validate_asset.py`: 0 FAIL, 0 WARN on the committed tree.
- `check_layout()`, `check_regions()` and the band check pass.
- Every separate solid of every exported tier closed, wound one way and facing
  outward; no triangle without area.
- The six views, aerials off two corners, and eye views of both long sides, an
  entrance and the balconies.
- The LOD pairs above, by day, at night and from eye level; the mip stress set;
  every colour at `LOD0` by day and night; the block beside
  `elementtitalo_long_slab` with 1.8 m figures.
- After the first views the balcony panels took a tint of the elements and the
  open lights a varying side, the ground storey went greyer, the steel caps
  duller and the roof vents lower. After the tier views the far windows were
  put on whole pixels, their glass and light levelled to the near ones', and
  their joints darkened.

Pending, outside this repository:

- Consumer import, LOD switching and emission control.
- Consumer mip generation, compression and anisotropic filtering; the
  balconies' bars and the stair glazing are the finest patterns.
- Performance in a representative scene.

## Tooling versions

- **Blender 5.3.1** (hash `6dba84d904e6`, built 2026-12-13), headless. A
  known-good diagnostic, not a pin.
- **Blender MCP addon: not used.**
- **CPython 3.14.10 with numpy 2.5.5, scipy 1.18.1 and Pillow 13.0.0** for the bake.
