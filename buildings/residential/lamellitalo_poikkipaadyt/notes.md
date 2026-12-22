# lamellitalo_poikkipaadyt

## Style brief

A Finnish slab block of 2000-2005 in the traditional manner of its day: three
storeys of smooth pastel render over a warm grey ground-storey band, white
window surrounds, and an orange-red tiled roof with hipped ends. On the street
two stair bays stand slightly forward under cross-gables, each with a round
light in the gable, tall stair windows and a small tiled canopy on white posts
over the door. On the yard side three smaller gables cover a pair of balcony
stacks each, with dark opaque fronts between rendered side walls. A generic
composite of its type and period.

## Category and secondary use

`residential/`. 18 dwellings, nine to a stair; no secondary use.

## Hero/landmark status

Ordinary building, no budget exception.

## Footprint

Walls **39.60 x 9.55 m**, and 10.10 m deep at the two stair bays, which are
7.20 m wide. Plan bounds of `LOD0` **40.40 x 12.44 m**, height 13.50 m (the fan
housings; the ridge is at 12.91 m). The eaves set the bounds at the ends; the
canopies in front and the yard gables' verges behind both reach 6.22 m from the
pivot, so the pivot is the plan bounds' centre with offset (0, 0). The walls'
own centre lies 0.25 m towards the street from it, bays included.

The plan takes over an older block's plot: bounds within x +-20.34 and
z +-6.225 m, and street doors within 0.30 m of its own at x -11.19 and 10.41,
z 5.325. As built both doors stand +0.24 m off in x and -0.025 m in z.
`check_layout()` and `facts()` hold both.

## Story height

3.00 m: floors at 0.60, 3.60 and 6.60 m. The stair halls are at grade, 0.60 m
under the first floor, the rise being indoors.

## Door leaf height

- **Street doors:** two, leaf 1.00 x 2.10 m between two side lights under a
  transom light; the whole opening is 1.80 x 2.45 m.
- **Balcony doors:** 18, 0.86 m wide with the window beside them in one
  2.25 x 2.15 m unit. They are not in the sidecar.

## Window sills

Heights over the flat's floor, or over the ground where stated:

| Window | Size (m) | Sill | Head |
| --- | --- | ---: | ---: |
| Flats, street | 1.3 x 1.4 | 0.85 | 2.25 |
| Flats, yard and ends | 1.5 x 1.4 | 0.85 | 2.25 |
| Stairs, two a stair | 1.2 x 1.9 | 3.70 and 6.70 over the ground | 5.60 and 8.60 |
| Round gable lights | 0.8 across | 10.35 over the ground | 11.15 |

## Eave overhang

Tight, because the plan bounds are: **0.47 m** on the street, **0.42 m** on the
yard, **0.40 m** at the hipped ends; street gables' verges 0.35 m, yard gables'
0.14 m past their wall. The canopies are 0.92 m deep, the balconies 1.23 m deep
over the slab.

## Construction

- **Walls:** one closed ring with the two bays in it, cut at the band's top
  (3.42 m), at 6.42 m and at 9.97 m so the render band can repeat every 3.0 m;
  no opening crosses a cut. The lid is level and rises under each street gable.
- **Facade module:** the two doors are 21.60 m apart but not centred on the
  block, so the end sections are 5.25 and 5.55 m wide. Each sets its two
  windows at a quarter and three quarters of its own width: 0.54 and 0.62 m
  from surround to corner, the narrowest runs of wall on the street.
- **Roof:** one hipped solid at 30 degrees on a level boxed soffit at 9.60 m,
  its edge 0.30 m deep, ridge at 12.91 m. The street gables are chevron slabs
  at 34 degrees, steeper so that they reach 12.60 m over an 8.00 m span; the
  yard gables are at 30 degrees, ridge 12.14 m over 7.76 m. All five run into
  the main slopes and `asset_build.union()` with `snap=asset_build.SNAP` cuts
  the ten valleys. No gable passes the main ridge.
- **Yard gables:** a rendered wall block from 9.25 m up, whose foot is the top
  balconies' ceiling, flush with the outer side walls.
- **Balconies:** six stacks, 3.40 m on centre and 1.23 m deep, between side
  walls 0.16 m thick that stand on the ground in the walls' two colours. A
  0.16 m slab with its pale edge 0.04 m proud under an opaque dark front in a
  light frame, its top 1.05 m over the floor. The front is not glass: it is off
  the glazing mask and stays black at night.
- **Entrances:** recessed 0.30 m at grade on a `door_floor.py` slab, top 0.02 m
  up. The canopy is a tiled lean-to, 2.60 x 0.92 m, underside 2.70 m, meeting
  the wall at 3.30 m, under the band's moulding.
- **Rainwater:** four downpipes an eave: the outer corners, the inner corners
  beside the bays, and the middle of the two walls between the balcony pairs.
- **Roof access:** from the attic through a hatch in the yard slope, so there
  is no wall or roof ladder. The two fan housings are the only serviced items;
  an 11.9 m walkway 1.0 m under the ridge joins both and passes the hatch.
  Six plain vent pipes need no route.
- **Snow guards:** two bars, four runs of 3.5-3.8 m, on the street eave either
  side of each bay. Over the doors themselves the roof has a gable verge, which
  drops nothing; the gables' slopes shed into the valleys, onto the guarded
  eave.

## Per-tier triangle counts

| Tier | Triangles | Ceiling |
| --- | ---: | ---: |
| `LOD0` | 5,048 | 12,000 |
| `LOD1` | 3,748 | 4,000 |
| `LOD2` | 1,498 | 1,500 |
| `LOD3` | 408 | 500 |

The walls with their 92 openings take 2,380 of `LOD0`, then come the balconies
and pipes. On `LOD2` the walls still take 860, all openings flat, and the roof
with its ten valleys about 190.

## LOD review

Review camera: perspective, 1920x1080. At the table's 35, 70 and 120 m,
50 degrees vertical FOV; and at 73, 162 and 323 m, 1.8, 4 and 8 times the
40.4 m length, 75 degrees, where a consumer switching by screen size would
change tier. Views front, oblique, rear and level at the back at noon and by
night, and at eye level from the street and the yard at the three 75-degree
distances.

| Switch | What changes |
| --- | --- |
| `LOD0` to `LOD1` | The surrounds go back with the frames into one recess, but the street doors keep theirs; the pipes go from 8 sides to 4; the guards' bars thin. |
| `LOD1` to `LOD2` | All openings go flat; the balconies become boxes with their floor painted on top, their side walls wedges; the canopies lose their front edge and posts; the snow guards, hip tiles and vent pipes go; the walkway becomes a wedge. |
| `LOD2` to `LOD3` | The walls become 17 painted faces, the balcony stacks bays of the wall ring with painted fronts. |

Mean absolute difference per pixel inside the building's frame, least to most
over the four views at noon, in 1/255:

| Switch | Table's distance, 50 degrees | Screen-size distance, 75 degrees |
| --- | ---: | ---: |
| `LOD0`/`LOD1` | 0.5-3.3 | 0.4-2.3 |
| `LOD1`/`LOD2` | 1.2-4.6 | 0.7-2.8 |
| `LOD2`/`LOD3` | 0.5-1.7 | 0.3-0.6 |

- The frame's mean colour moves by at most 2.1/255 in any channel.
- The largest change is the reveals' shadows going in high sun at 70 m, with
  the canopies' posts and the snow guards. At 162 m, 75 degrees, the posts and
  guards are under half a pixel thick; the guards' line is faintly seen on
  `LOD1` and gone on `LOD2`.
- Roof, gables, two-tone wall, stacks, housings, hatch, walkway and downpipes
  are on every tier.
- From above, `LOD3`'s balcony windows stand on the fronts' plane, 1.2 m out,
  so they shift by that much at the switch: at 120 m, 50 degrees, plainly
  visible by night (mean difference 6.0); at 323 m about 2 pixels.
- By night the lit pattern and each pane's level match from `LOD0` to `LOD3`.

## Interior geometry

No buried partitions. The validator marks as hidden 136 of 5,048 triangles on
`LOD0`, 100 on `LOD1`, 192 on `LOD2` and 27 on `LOD3`.

- On `LOD0` and `LOD1` these are mostly the inner faces of the balconies'
  fronts: exterior surface, seen from above and from the doors.
- On `LOD2` the balconies, side walls, canopies, pipes and housings are closed
  solids standing 3 mm clear of the building; their backs and the wall
  behind the boxes are hidden. Joining them would cut the wall and cost more.
- The hip tiles, snow guards and canopy posts on `LOD0` and `LOD1` are such
  solids too, 1.5-3 mm clear, their undersides hidden.

## Known simplifications

- Surrounds, the band's moulding, tiles, gutters, sashes, sills, louvres, the
  balcony fronts' frames and door furniture are in the textures.
- The round lights are octagons, on `LOD2` hexagons.
- No door lamps, stair letters, house number or aerials. The canopies have no
  gutter or pipe of their own.
- `LOD2` drops the vent pipes, canopy posts, snow guards and hip tiles for want
  of triangles.

## Texture set

One 1024 atlas. Seven PNGs, all 1024 x 1024: four albedos and one shared ORM,
normal map and emission mask.

- **Density:** 64 texels/m. **Deviations:** the two wall bands take 48 texels/m
  up the wall and the roof band 42.8 down the slope, 64 along both, so that two
  wall colours, the whole slope and every opening fit one sheet; `LOD3`'s
  painted elevations 13 texels/m; the balconies' tops on `LOD2` 32.
- **Layout:** five bands that tile in U (ground-storey band, render, roof,
  eave, verge), with the openings, balcony front, painted elevations, slab and
  flat patches above them; the map is in `facade_atlas.py`'s docstring.
  `check_regions()` and `check_bands()` fail the bake on an overlap or a stray
  id. `atlas.pad()` fills the gutters last.
- **Render:** wraps in V every 144 px (3.0 m): its last 24 rows fade into the
  rows below its first, in every channel, with 12 rows of gutter.
- **Painted elevations:** laid out from the finished maps, bands and openings
  where `LOD2` has them, and averaged down in linear light, so they keep the
  colour, roughness and lit level of the nearer tiers.
- **Supersampling:** `atlas.SS` = 4 per axis.
- **Relief for the normal map:** tile rolls 28 mm and laps 20 mm (0.333 m wide,
  0.33 m courses), surrounds 15 mm, sills 35 mm, sashes 12 mm, the gutter
  65 mm, the moulding 30 mm, render 0.5 mm (one sigma).
- **Weathering:** `scripts/weathering.py` at the moderate level: splash and
  soil at the band's foot, light runs on sills, slab edges, the roof and the
  eave. The render takes noise and light runs only, since its band repeats.
- **Mip review:** `review_atlas_mips.py` levels 2, 3 and 4 on `LOD0`, `LOD2`
  and `LOD3` at 60 m. The roof keeps its colour at every level, its pattern
  gone by level 4; no leaks at eaves, verges or surrounds. `LOD3`'s
  elevations keep their window rhythm to level 3 and lose it at level 4, which
  they reach beyond about 850 m at 75 degrees.

## Glazing treatment

`glazing.rooms()` on the finished albedo: the validator measures **sRGB 59
(linear 0.040)** in all four variants, 0.26-0.27x the trim round it. Roughness
0.08, metallic 0. Inside the Style Direction band, no departure.

## Variant list

Four, colour only, on the same geometry, ORM, normal map and mask:

| Variant | Render | Roof | Balcony fronts |
| --- | --- | --- | --- |
| `pink` (default) | dusty pink | orange-red | dark grey-green |
| `warm_yellow` | warm yellow | deeper orange-red | dark brown |
| `peach_cream` | peach cream | orange-red | dark blue-grey |
| `pale_green` | pale green | deeper orange-red | dark green |

The grey band, white surrounds, frames, trim and sheet metal are the same in
all; the doors' stain varies a little.

## Night lighting

- **Mask:** `lamellitalo_poikkipaadyt_emission.png`, shared by every tier and
  colour: every window, the round lights and the doors' glass, in neutral grey
  by `glazing.night_rooms()`. The balcony fronts are black. No other luminous
  regions.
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

Traced in all four GLBs: one mesh, one material; base colour to the `pink`
albedo, metallic-roughness and occlusion to the ORM, normal at scale 1,
emission bound with factor zero; every image an external `uri`.

Pivot: ground level, centre of `LOD0`'s plan bounds, for every tier. Front
faces `-Y` in Blender, `+Z` in the glTF frame.

The facts sidecar `export/lamellitalo_poikkipaadyt.model.json`:

- **footprint:** the wall ring with its two bays; balconies, their side walls
  and the canopies' posts are left out;
- **storeys:** 386.10 m2 gross at 0.60, 3.60 and 6.60 m, balconies not
  counted; the attic is not listed; **dwellings** 18;
- **doors:** `stair_a` (main) and `stair_b`, entrances at x -10.95 and 10.65,
  z 5.30, facing `+Z`, floor 0.02 m. They open to a hall at grade under the
  first floor, so their `storey` is `null`.

Rebuild:

```bash
cd buildings/residential/lamellitalo_poikkipaadyt
python3 facade_atlas.py export                          # every PNG in export/
blender --background source.blend --python build.py     # tiers, GLBs, preview, variants, sidecar
```

The first `source.blend` comes from the same command without the file.

## Review status

Completed in this repository:

- `scripts/validate_asset.py`: 0 FAIL.
- `check_layout()`, `check_regions()` and `check_bands()` pass.
- Every solid of every exported tier closed, consistently wound and facing
  outward, measured on the reimported GLBs.
- The six views, aerials off two corners, eye views of both long sides, close
  views of an entrance, the balconies and the roof joins, with a 1.8 m figure.
- The LOD pairs above by day and night; every colour at `LOD0`, and
  `pale_green` on `LOD3` too in reversed sun; the mip set.
- Beside the older flat-roofed block of the same plan and the gabled rendered
  block of the catalog: neither can be mistaken for it.

Pending, outside this repository:

- Consumer import, LOD switching and emission control.
- Consumer mip generation, compression and anisotropic filtering; the roof
  tiles and the painted elevations are the finest patterns.
- Performance in a representative scene.

## Tooling versions

- **Blender 5.3.1** (built 2026-12-13), headless. A known-good diagnostic, not
  a pin.
- **Blender MCP addon: not used.**
- **CPython 3.14.10 with numpy 2.5.5, scipy 1.18.1 and Pillow 13.0.0** for the
  bake.
