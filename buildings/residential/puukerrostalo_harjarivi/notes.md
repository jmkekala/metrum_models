# puukerrostalo_harjarivi

## Style brief

A Finnish timber apartment block (*puukerrostalo*) of 2018-25: three
gable-fronted houses in a row, three storeys high, each boarded in its own
muted colour under one dark seamed metal roof whose ridges stand unevenly. The
middle house is set back a little. Ochre window surrounds that shift from
storey to storey, a street door in a deep timber niche to each house, solar
panels on the long slopes, and on the yard six full-height timber frames that
hold the balconies behind slatted fronts. A generic composite of its type and
period.

## Category and secondary use

`residential/`. 18 dwellings: two to a landing, three landings to a house. No
secondary use.

## Hero/landmark status

Ordinary building, no budget exception.

## Footprint

Walls **39.60 x 11.00 m**, stepped on the street: front planes at z 5.80, 5.40
and 5.80, yard wall at z -5.20. Plan bounds of `LOD0` **40.20 x 13.60 m**: x
+-20.10 at the end eaves, z +-6.80 at the canopies and the balcony frames.
Height 13.16 m to the ventilation housings' hoods, 12.70 m to the ridges. The
walls' plan is centred at x 0, z +0.30 from the pivot.

## Story height

3.00 m. Floors at 0.15, 3.15 and 6.15 m; the walls run on to the roof, 9.7 m
at the valleys. The lofts are not occupied.

## Door leaf height

- **Street doors:** leaf 1.00 x 2.10 m on the house's axis, a glazed light on
  either side and one over it, in a niche 2.40 x 2.42 m and 1.20 m deep.
- **Balcony doors:** painted on the balconies' back wall, not in the sidecar.

## Window sills

One size, 1.10 x 1.70 m, two lights. Sill 0.55 m over the storey's floor, head
2.25 m: the low sill of the period, well under the door leaf's head. The
surround adds 0.08 m on each side.

## Eave overhang

**0.30 m** past the end walls and past every gable, the shallow edge of the
type. The two inner eaves are valley gutters.

## Construction

- **Walls:** one closed solid, stepped in plan, cut at the plinth's top
  (0.40 m) and at the flashings between the storeys; its lid lies inside the
  roof slabs.
- **Roofs:** a slab to each house, 0.28 m thick measured upright. The ridge is
  at 12.70 m, 1.80 m off the house's axis: to the viewer's left on the outer
  houses, to the right on the middle one. The long slopes rise 0.375 (21
  degrees), the short ones 0.68 (34 degrees).
- **Valleys:** where two houses meet, each gives a level strip 0.40 m wide at
  9.70 m, so the valley is one flat gutter 0.80 m wide from verge to verge.
  A downpipe hangs at each end, under the slab: on the street in the corner of
  the set-back middle house, on the yard on the joint between two houses.
  One more on each end wall serves the end eaves. `downpipes.problems()` and
  the layout check hold all six clear of windows, niches and balconies.
- **Snow** slides into the valleys and past the end walls; no slope falls
  toward a door, so there are no snow guards.
- **Entrance niches:** open to the street, lined with timber, floored over the
  whole plan by a `door_floor.py` slab, its top 0.02 m up. A canopy 3.00 m wide
  over each, to z 6.80, underside 2.54 m.
- **Balconies:** six frames, 4.20 m wide, 1.60 m deep, 9.15 m high, 4.05 m
  either side of each house's axis, three balconies in each. Fronts of opaque
  slats to 1.05 m over the floor; ochre side walls, and a paler greyed wall at
  the back so that the frame stands out.
- **Roof access:** from the stair through a hatch in each house, by the brief's
  decision, and a walkway from it to the ventilation housing. No ladders.
- **Solar panels:** eighteen to a house on the long slope, three rows of six,
  as raised slabs 0.05 m thick and 0.05 m clear of the sheet. That is under
  the 0.25 m relief threshold; the slabs are kept since they give the array its
  edge and shadow, for 28 triangles a house, and a flat region would have to be
  cut into the slope. They are not glazing and stay dark at night.
- `check_layout()` holds the plan bounds, each door's place, the count of
  flats, and windows, niches, canopies, balconies, pipes and roof fittings
  clear of each other.

## Per-tier triangle counts

| Tier | Triangles | Ceiling |
| --- | ---: | ---: |
| `LOD0` | 4,144 | 12,000 |
| `LOD1` | 3,870 | 4,000 |
| `LOD2` | 1,424 | 1,500 |
| `LOD3` | 456 | 500 |

The 72 recessed windows take most of `LOD0`, then the balcony frames. `LOD1`
stays close to it on purpose: the windows keep their raised surrounds (LOD
review).

## LOD review

Review camera: perspective, 1920x1080, faces culled from behind. At the
table's 35, 70 and 120 m, 50 degrees vertical FOV; and at 73, 162 and 323 m,
about 1.8, 4 and 8 times the 40.2 m length, where a consumer switching by
screen size would change tier, 75 degrees. Views front, oblique, rear, grazing
and level at the back, at noon; at 70 and 120 m also reversed sun, which lights
the yard. Eye level, 1.7 m, off a street corner and a yard corner at 73, 162
and 323 m.

| Switch | What changes |
| --- | --- |
| `LOD0` to `LOD1` | The slatted fronts come flush with the frames; pipes and walkways thin. |
| `LOD1` to `LOD2` | Windows go flat; the balconies become wells at the slats' top; walkways, hatches and the housings' hoods go; canopies, frames and pipes stand a hair clear of the walls; pipes have 3 sides. |
| `LOD2` to `LOD3` | Each elevation is one painted quad under its gable; the niches and the balconies are painted. |

Mean absolute difference per pixel over the building, least to most over the
views, in 1/255:

| Switch | Table's distance, 50 degrees | Screen-size distance, 75 degrees |
| --- | ---: | ---: |
| `LOD0`/`LOD1` | 0.02-0.3 | 0.03-0.1 |
| `LOD1`/`LOD2` | 0.6-2.7 | 0.4-1.5 |
| `LOD2`/`LOD3` | 0.3-2.1; the sunlit yard 3.6 and 7.8 | 0.4-1.4 |

- Every tier keeps the three uneven gables, the three wall colours, the
  valleys, the solar panels, the ventilation housings, the canopies and the
  ochre frames with their side walls.
- **`LOD1` keeps the raised window surrounds**, 576 triangles more than a plain
  recess the surround's size. That recess shaded the ochre, which came back at
  the next switch.
- Limits of the switches: at 70 m the reveals' shadows go, so the ochre
  surrounds read a little stronger on `LOD2`. At 120 m with the sun on the yard
  `LOD3`'s painted balconies read lighter than the open ones, whose ceilings
  shade the back wall (the 7.8 above, a mean shift of 5.6); in shade the shift
  is 0.8. The paint is set between the two.
- **Night,** 73 and 162 m at 75 degrees and 120 m at 50. The lit light in the
  frame is the same at the first switch. At the second it is 0.99-1.01 of the
  nearer tier's from the front and level at the back, 1.13 oblique, 0.81 from
  above the yard, where the wells hide the glass under the slats' top, and 1.43
  grazing, where no reveal covers a pane. At the last it is 0.93-1.05 on the
  street side, 0.76 level at the back and 1.22 from above the yard: a painted
  balcony shows the same light from everywhere, set between the two.

## Interior geometry

No buried partitions. The validator marks as hidden 111 of 4,144 triangles on
`LOD0`, 96 on `LOD1`, 106 on `LOD2` and 59 on `LOD3`; no WARN.

- On `LOD0` and `LOD1` they are exterior faces in narrow places: under the
  solar panels, the backs of the slatted fronts, a few behind the pipes.
- On `LOD2` and `LOD3` canopies, balcony frames and pipes are closed solids a
  hair clear of the walls. Their backs and the wall behind them are hidden and
  kept: `LOD2` and `LOD3` are near their ceilings, and joined solids would
  split the walls round them.

## Known simplifications

- Boards, flashings, seams, gutters, sashes, slats, panel cells and door
  furniture are in the textures.
- The slatted fronts are opaque; no gaps show between the slats.
- The vent housings are plain closed boxes with a hood.
- No door lamps, house numbers, letter boxes, aerials or panel cables.
- `LOD3` has no recess at the doors; the niche is painted.

## Texture set

One 1024 atlas. Seven PNGs, all 1024 x 1024: four albedos and one shared ORM,
normal map and emission mask.

- **Density:** 64 texels/m on walls, windows, niches and balcony fronts.
  **Deviations:** the balconies' back wall 56 texels/m, the solar panels 32; for
  the far tiers only, the balcony frame's front 17 and `LOD3`'s painted
  elevations 11. The roof bands are compressed down the slope (up to 8.5 m on
  60 px), where only the seams' run shows.
- **Three colours on one sheet:** three wall bands of 134 px (2.1 m), one a
  house. Upright boards look the same at any height, so each row of wall starts
  its band afresh, at the flashings and the windows' feet, and no row is taller
  than a band. The far tiers stretch the whole wall onto one band. 28 px lie
  between two colours, each half in its own.
- **Layout:** seven bands that tile in U (plinth, three walls, roof, end eave,
  verge), above them the far elevations, openings, balconies, panels and flat
  patches; the map is in `facade_atlas.py`. `check_regions()` and
  `check_bands()` fail the bake on an overlap or a stray id; `atlas.pad()` fills
  the rest last.
- **Supersampling:** `atlas.SS` = 4 per axis.
- **Relief for the normal map:** board joints 9 mm, storey flashings 28 mm,
  roof seams 25 mm, verge 22 mm, window casings 20 mm, sills 35 mm, sashes
  14 mm.
- **Weathering:** `scripts/weathering.py` at the moderate level: soil on the
  plinth, runs under gutters and sills, the roof band and the door. The wall
  bands take noise only, since they start again at every row.
- **Mip review:** `review_atlas_mips.py` level 2 on `LOD1` at 70 m, 3 on `LOD2`
  at 120 m, 3 and 4 on `LOD3` at 323 m, oblique and rear. No wall takes its
  neighbour's colour. The roof lay 19 px from the right house's pale wall and
  took a light edge at level 4, which a roof at 64 texels/m reaches at about
  180 m; its slopes now sample from 12 px further in. At level 4 the painted
  elevations of `LOD3` lose their windows, but at 11 texels/m that level belongs
  to distances past 1,000 m.

## Glazing treatment

`glazing.rooms()` on the finished albedo: the validator measures **sRGB 54
(linear 0.033)** in all four variants, 0.26x to 0.34x the trim round it.
Roughness 0.08 painted, median 0.09 over the mask with its filtered edges,
metallic 0. The far tiers' small panes take more from their frames, up to 0.14.

## Variant list

Four, colour only, on the same geometry, ORM, normal map and mask. Each colours
the three houses from the viewer's left on the street:

| Variant | Left | Middle | Right | Window surrounds |
| --- | --- | --- | --- | --- |
| `red_green_white` (default) | Falu red | dark green | off-white | ochre |
| `tar_ochre` | tar brown | ochre | brown | brown |
| `grey_natural` | pale grey | natural timber | dark grey | ochre |
| `brown_sand` | dark brown | sand | brown | brown |

Balcony frames and niches stay ochre timber and the roofs dark in all four,
with small shifts of tone.

## Night lighting

- **Mask:** `puukerrostalo_harjarivi_emission.png`, shared by every tier and
  colour: every window, the balconies' back windows and the entrance glass, in
  neutral grey by `glazing.night_rooms()`. Solar panels stay black. No other
  luminous regions.
- **Far tiers:** `level_far()` brings each painted window to the light of the
  near tiers' own region, and dims the painted balconies to what shows past
  their fronts.
- **Reference lit factor:** linear (1.0, 0.88, 0.72).
- **Default off:** `emissiveFactor [0, 0, 0]` on all four tiers, the
  `emissiveTexture` binding intact.
- **Control:** one factor per placed building. Four painted windows are shared
  by all openings, so no flat can be lit by itself.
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

The facts sidecar `export/puukerrostalo_harjarivi.model.json`:

- **footprint:** the stepped wall outline;
- **storeys:** gross areas, 421.68 m2 at 0.15 m (without the open niches),
  430.32 m2 at 3.15 and 6.15 m, balconies left out; **dwellings** 18;
- **doors:** three `entrance`, `stair_a`, `stair_b` (main) and `stair_c` at x
  -13.2, 0 and 13.2, facing `+Z`, floor 0.02 m, storey 0. **The threshold lies
  on the house's own front plane, at the niche's mouth:** z 5.80, 5.40 and 5.80,
  each 0.20 m from the planned 5.60. The leaf stands 1.20 m behind it.

Rebuild:

```bash
cd buildings/residential/puukerrostalo_harjarivi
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
- The six views, a second aerial, and views of an entrance, the balconies and
  both ends of a valley.
- The LOD pairs above, by day, at night and from eye level; the mip stress set;
  every colour at `LOD0` by day and night; the block beside
  `lamellitalo_render_gable` and `lamellitalo_pulpettiportaat` with 1.8 m
  figures.
- After the first views the red, the ochres and the browns were muted, the
  balconies' back wall was parted from the frames, and the walls' raised
  battens, which read as ribbed metal, became flat boards of uneven width.
  After the LOD pairs `LOD1` got its window surrounds back and `LOD3`'s
  painted balconies were darkened; after the mip review the roof's sampling and the flat patches moved.

Pending, outside this repository:

- Consumer import, LOD switching and emission control.
- Consumer mip generation, compression and anisotropic filtering; the boards'
  joints and the roof seams are the finest patterns.
- Performance in a representative scene.

## Tooling versions

- **Blender 5.3.1** (hash `6dba84d904e6`, built 2026-12-13), headless. A
  known-good diagnostic, not a pin.
- **Blender MCP addon: not used.**
- **CPython 3.14.10 with numpy 2.5.5, scipy 1.18.1 and Pillow 13.0.0** for the
  bake.
