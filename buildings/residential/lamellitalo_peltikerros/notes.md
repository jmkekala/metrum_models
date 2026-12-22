# lamellitalo_peltikerros

## Style brief

A Finnish slab block of about 2016-24: two storeys of smooth earthy render
under a set-back top storey in dark standing-seam sheet, one shallow slope over
all of it from the street down to the yard. The step between the two is a real
terrace behind the street wall's parapet. Tall narrow windows in dark surrounds
shift from floor to floor; the two street doors stand in deep oak niches; open
loggias cut the two street corners. The yard side carries big glazed balcony
openings between pale slab edges. A generic composite of its type and period.

## Category and secondary use

`residential/`. 18 dwellings, six a storey, the top ones smaller; no secondary
use.

## Hero/landmark status

Ordinary building, no budget exception.

## Footprint

Walls **39.60 x 10.00 m**; the top storey 39.60 x 8.80 m. Plan bounds of `LOD0`
**40.20 x 12.40 m**, height 11.16 m (the fan housings; the roof's street edge is
at 10.60 m). The roof's verges set the bounds at the ends, the canopies in front
and the balconies behind, both 6.20 m from the pivot, so the pivot is the plan
bounds' centre with offset (0, 0). The walls' own centre lies 0.30 m towards the
street from it.

The plan takes over an older block's plot: bounds within x +-20.34 and
z +-6.225 m, and street doors within 0.30 m of its own at x -11.19 and 10.41,
z 5.325. As built both doors stand +0.24 m off in x and -0.025 m in z, on the
street wall's plane. `check_layout()` and `facts()` hold both.

## Story height

3.00 m: floors at 0.15, 3.15 and 6.15 m. The top storey is 3.0 m at the yard
and about 4 m at the street under its slope.

## Door leaf height

- **Street doors:** two, leaf 1.00 x 2.10 m beside a side light under a
  transom light, at the back of a niche 2.60 x 2.55 m and 1.00 m deep.
- **Terrace, loggia and balcony doors** are not in the sidecar. The terrace
  doors are glazed units 1.00 x 2.30 m.

## Window sills

Heights over the flat's floor:

| Window | Size (m) | Sill | Head |
| --- | --- | ---: | ---: |
| Flats, street | 1.0 x 1.8 | 0.60 | 2.40 |
| Flats, yard and ends | 1.0 x 1.8 and 1.6 x 1.8 | 0.60 | 2.40 |
| Terrace, top storey | 1.0 x 2.3 | 0.10 | 2.40 |
| Open loggias' back walls | 2.4 x 2.2 | 0.10 | 2.30 |
| Yard corner loggias' glazing | 4.0 x 2.0, 1.6 round the corner | 0.50 | 2.50 |

## Eave overhang

**0.30 m** past the set-back wall on the street, **0.40 m** on the yard,
**0.30 m** at the ends. The canopies are 0.90 m deep, the balconies 1.50 m.

## Construction

- **Walls:** one closed solid: the rendered ring to 6.15 m, and to 7.05 m at
  the street as a parapet 0.25 m thick with a sheet capping; the terrace deck
  at 6.15 m; the sheet-clad storey behind it, its wall 1.20 m back.
- **Terrace:** 0.95 m clear, the parapet returning along both ends to the
  set-back wall, whose sheet comes down to the deck behind it. Three oak
  screens, rising 0.80 m over the parapet, divide it into four.
- **Roof:** one slab 0.22 m thick, 10.60 m at the street to 9.60 m at the yard
  over 9.50 m: 1:9.5, gentler than 1:8.
- **Street corner loggias:** two storeys at each end, 1.50 m deep, open to the
  street and the gable round a 0.30 m corner post, with a dark sheet front
  1.05 m high.
- **Yard corner loggias:** three storeys at each end, glazed flush and wrapping
  to the gable. The room behind the glazing is not modelled.
- **Yard balconies:** two stacks at x +-6.00, 4.20 m wide and 1.50 m deep, dark
  fronts and glazing between pale slab edges 0.20 m high, under a sheet lid.
- **Entrances:** the oak niches stand on a `door_floor.py` slab over their
  whole plan, top 0.02 m up. Each has a sheet canopy 3.00 x 0.90 m, underside
  2.70 m.
- **Rainwater:** gutter on the yard eave, three downpipes at x -14.80, 0 and
  14.80, clear of openings and balconies. The street edge has none: the roof
  falls away from it.
- **Roof access:** from inside through the hatch, by the brief's decision, so
  no wall ladder. The slope is under 1:8 and needs no roof ladder or walkway.
- **Snow guards:** none; no slope falls towards an entrance.

## Per-tier triangle counts

| Tier | Triangles | Ceiling |
| --- | ---: | ---: |
| `LOD0` | 2,712 | 12,000 |
| `LOD1` | 2,022 | 4,000 |
| `LOD2` | 1,314 | 1,500 |
| `LOD3` | 500 | 500 |

`LOD0` is low for its size because the block is two plain boxes: openings are
the bulk of it, and seams, sashes and balcony frames are textured. `LOD3` stands
on its ceiling: niches, open loggias with their fronts and the terrace's screens
stay modelled because painting them flat showed at 120 m.

## LOD review

Review camera: perspective, 1920x1080. At the table's 35, 70 and 120 m,
50 degrees vertical FOV; and at 72, 161 and 322 m, 1.8, 4 and 8 times the
40.2 m length, 75 degrees, where a consumer switching by screen size would
change tier. Views front, oblique, rear and level at the back; at noon in
`rust`, by night at 72, 161 (75 degrees) and 120 m (50 degrees), and at eye
level from the street and the yard at the three 75-degree distances. The
two far switches also in `ochre` (`LOD1`/`LOD2`) and `warm_grey`
(`LOD2`/`LOD3`) with the sun on the yard side.

| Switch | What changes |
| --- | --- |
| `LOD0` to `LOD1` | The surrounds go back with the frames into one recess; the pipes thin; the open loggias' back windows go flat. |
| `LOD1` to `LOD2` | Yard and end openings go flat, the street's stay recessed; the balconies become boxes; the vent pipes go. |
| `LOD2` to `LOD3` | Street windows go flat; the walls become painted elevations round the niches and open loggias. |

Mean absolute difference per pixel inside the building's frame, least to most
over the four views at noon, in 1/255:

| Switch | Table's distance, 50 degrees | Screen-size distance, 75 degrees |
| --- | ---: | ---: |
| `LOD0`/`LOD1` | 0.2-0.9 | 0.2-0.6 |
| `LOD1`/`LOD2` | 0.1-0.6 | 0.1-0.4 |
| `LOD2`/`LOD3` | 0.1-1.3 | 0.1-0.6 |

- The frame's mean colour moves by at most 1.2/255 in any channel.
- The largest daytime change is the street reveals' shadows going at 120 m, and
  the yard reveals' at 70 m when the sun is on that side (1.7).
- By night the largest is 2.2, seen obliquely at 120 m, where the panes move out
  to the wall plane. The lit pattern matches on every tier, and the painted
  elevations' lit area is within 1.3 % of the nearer tiers'.
- The terrace step, roof slab, housings, hatch, canopies, balcony stacks,
  screens and downpipes are on every tier.

## Interior geometry

No buried partitions. The validator marks as hidden 52 of 2,712 triangles on
`LOD0`, 51 on `LOD1`, 118 on `LOD2` and 86 on `LOD3`.

- On `LOD0` and `LOD1` these are the inner faces of the loggias' fronts and
  slivers behind the pipes.
- On `LOD2` and `LOD3` the balconies, canopies, pipes, housings and hatch are
  closed solids standing 3 mm clear of the building; their backs and the wall
  behind them are hidden. Joining them would cut the wall and cost more.

## Known simplifications

- Surrounds, sashes, sheet seams, gutter, niche boards, balcony glazing bars and
  door furniture are in the textures.
- The parapet, 0.90 m over the deck, has no rail of its own on it.
- No door lamps, stair letters, house number or aerials.
- `LOD2` drops the six vent pipes.

## Texture set

One 1024 atlas. Seven PNGs, all 1024 x 1024: four albedos and one shared ORM,
normal map and emission mask.

- **Density:** 64 texels/m along every wall and on every opening.
  **Deviations:** in V the render band takes 32 texels/m, the sheet wall 24 and
  the roof 10.5, so that each covers its whole height without repeating; plain
  render and sheet change only across their seams, which run in V. `LOD3`'s
  painted elevations take 11 texels/m.
- **Layout:** five bands that tile in U (render with the concrete base, sheet
  wall, roof, yard fascia with its gutter, edges), with the openings, balcony
  front, niche, painted elevations and flat patches above them; the map is in
  `facade_atlas.py`'s docstring. `check_regions()` and `check_bands()` fail the
  bake on an overlap or a stray id. `atlas.pad()` fills the gutters last.
- **Painted elevations:** laid out from the finished maps and averaged down in
  linear light, so they keep the colour, roughness and lit level of the nearer
  tiers.
- **Supersampling:** `atlas.SS` = 4 per axis.
- **Relief for the normal map:** standing seams 25 mm every 0.50 m, surrounds
  20 mm, sashes 12 mm, the gutter 65 mm, the capping's edge 30 mm, niche boards
  15 mm, render 0.3 mm (one sigma).
- **Weathering:** `scripts/weathering.py` at the moderate level: splash and
  soil at the base, light runs under the capping, dust in the seams.
- **Mip review:** `review_atlas_mips.py` level 2 on `LOD1` at 70 m, 3 on `LOD2`
  at 120 m and 4 on `LOD3` at 240 m, each against level 0. No leaks at eaves,
  verges, sheet foot or surrounds. `LOD3`'s painted windows are gone at level 4,
  which they reach beyond about 1,000 m at 75 degrees; the loggias, niches and
  the dark top storey still read there.

## Glazing treatment

`glazing.rooms()` on the finished albedo: the validator measures **sRGB 53
(linear 0.032)** in all four variants, 0.28-0.34x the trim round it. Roughness
0.08, metallic 0. The balconies' own glass is a flat dark sRGB (45, 50, 53) at
roughness 0.12, with the rooms' windows drawn behind it. Inside the Style
Direction band, no departure.

## Variant list

Four, colour only, on the same geometry, ORM, normal map and mask:

| Variant | Render | Sheet | Niches and screens |
| --- | --- | --- | --- |
| `rust` (default) | muted rust | cool dark grey | light oak |
| `ochre` | ochre | neutral dark grey | brown oak |
| `sand` | sand | warm dark grey | oak |
| `warm_grey` | warm grey | cool dark grey | reddish oak |

The concrete, dark frames and surrounds are the same in all.

## Night lighting

- **Mask:** `lamellitalo_peltikerros_emission.png`, shared by every tier and
  colour, in neutral grey by `glazing.night_rooms()`: every wall window, the
  terrace and loggia units and the street doors' glass.
- **Balcony glazing:** the rooms' windows seen through it are lit at 0.60 of
  the others' level, never under `glazing.NIGHT_MIN`; the balcony glass itself
  is black. So the yard side is lit too, and the balconies read as set in front
  of the rooms.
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

Traced in all four GLBs: one mesh, one material; base colour to the `rust`
albedo, metallic-roughness and occlusion to the ORM, normal at scale 1,
emission bound with factor zero; every image an external `uri`.

Pivot: ground level, centre of `LOD0`'s plan bounds, for every tier. Front
faces `-Y` in Blender, `+Z` in the glTF frame.

The facts sidecar `export/lamellitalo_peltikerros.model.json`:

- **footprint:** the rendered walls' outline at ground level;
- **storeys:** gross areas of 366.20 m2 at 0.15 m, 371.40 m2 at 3.15 m and
  335.58 m2 at 6.15 m, inside the outer walls less the niches and the corner
  loggias, open or glazed. The top one ends at its set-back wall: the terrace
  is not in it; **dwellings** 18;
- **doors:** `stair_a` (main) and `stair_b`, entrances at x -10.95 and 10.65,
  facing `+Z`, floor 0.02 m, storey 0. Their threshold is on the street wall's
  plane, z 5.30, at the niche's mouth; the leaf stands 1.00 m behind it.

Rebuild:

```bash
cd buildings/residential/lamellitalo_peltikerros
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
  views of an entrance, the balconies, a street corner and the terrace, with a
  1.8 m figure.
- The LOD pairs above by day and night, the mip set, every colour at `LOD0`.
- Beside the older flat-roofed brick block of the same plan and the
  hipped-roof block that also takes that plan: neither can be mistaken for it.

Pending, outside this repository:

- Consumer import, LOD switching and emission control.
- Consumer mip generation, compression and anisotropic filtering; the roof
  seams and the painted elevations are the finest patterns.
- Performance in a representative scene.

## Tooling versions

- **Blender 5.3.1** (built 2026-12-13), headless. A known-good diagnostic, not
  a pin.
- **Blender MCP addon: not used.**
- **CPython 3.14.10 with numpy 2.5.5, scipy 1.18.1 and Pillow 13.0.0** for the
  bake.
