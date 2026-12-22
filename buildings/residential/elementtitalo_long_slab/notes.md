# elementtitalo_long_slab

## Style brief

A Finnish slab block (*lamellitalo*) of 1972-1978 in large concrete elements:
61 m long, a ground storey of stores, club rooms and entrances in board-marked
concrete, and six storeys of flats in washed-concrete elements over it. On the
street side three stairs each show as a ribbed strip in the second colour over
a deep, glazed entrance. On the yard side three towers of balconies stand on
bearing walls that run to the ground, their solid fronts in the same second
colour with two slots under the rail. A flat roof with a standing-seam edge
carries a machine room over each stair. As built: no glazed balconies, added
insulation, later cladding or canopies. A generic composite of its type and
period.

## Category and secondary use

`residential/`. 54 dwellings, three to a landing on six storeys. The ground
storey holds stores, club rooms and the entrances, no flats.

## Hero/landmark status

Ordinary building, no budget exception.

## Footprint

Walls **61.20 x 12.00 m**, seventeen modules of 3.60 m. Plan bounds of `LOD0`
**61.30 x 13.85 m**, height 23.55 m (the machine rooms; the roof edge is at
21.60 m). The roof's sheet laps 0.05 m past the walls and the balcony towers
stand 1.80 m out on the yard side, so the pivot, the centre of the bounds, lies
0.875 m behind the walls' own centre.

## Story height

3.00 m: floors at 0.00 (the ground storey), 3.00, 6.00, 9.00, 12.00, 15.00 and
18.00 m. Real blocks of the type are about 2.8 m; 3.00 keeps to the catalog's
band.

## Door leaf height

- **Street doors:** three, leaf 1.00 x 2.10 m between two side lights, under a
  0.45 m transom light; the whole opening is 2.80 x 2.60 m.
- **Balcony doors:** 54, 0.85 x 2.17 m, frame included, painted. They are not
  in the sidecar.

## Window sills

Heights over the storey's floor:

| Window | Size (m) | Sill | Head |
| --- | --- | ---: | ---: |
| Flats, every wall | 1.8 x 1.4 | 0.90 | 2.30 |
| Beside a balcony door | 1.75 x 1.32 | 0.95 | 2.27 |
| Stairs | 0.9 x 1.7 | 0.65 | 2.35 |
| Club rooms, board and glass | 2.8 x 2.05 | 0.40 (glass 0.95) | 2.45 |
| Stores | 1.2 x 0.5 | 1.85 | 2.35 |
| Stores under the towers, painted | 0.8 x 0.5 | 1.85 | 2.35 |

The stores' high sills are the type's: their rooms are cellars at grade.

## Eave overhang

None: a flat roof whose sheet edge, 0.70 m high, laps the elements by 0.05 m.
The type has no eaves.

## Construction

- **Body:** walls and balcony towers are one closed ring, cut at the floors and
  nowhere else. Panels are written wall by wall and
  `element_facade.conform()` gives neighbours each other's corners.
- **Module pattern, from the viewer's left on the street:** stairs in modules
  3, 9 and 15 (x -21.60, 0 and 21.60), a window in each of the other fourteen
  on every storey. The ground storey repeats every six modules: store, blank,
  entrance, blank, club room, store.
- **Stair strip:** 2.80 m wide, set back 0.15 m, from the ground storey's top
  to the roof edge.
- **Entrances:** 2.80 x 2.60 m, set back 1.20 m at grade on a `door_floor.py`
  slab, its top 0.02 m up. No canopy; the storey over them shelters.
- **Balcony towers:** behind modules 2-4, 8-10 and 14-16, each 11.00 m wide:
  three bays of 3.40 m between bearing walls 0.20 m thick, 1.80 m deep, open to
  the ground below the first balcony. The bays' floor is the consumer's ground.
- **Balconies:** `element_facade.stack()`: a 0.20 m slab, its floor 0.05 m
  under the flat's, a front 1.00 m high and 0.08 m thick, 0.06 m behind the
  bearing walls' edges.
- **Yard wall:** the nearest window stands 0.80 m from a tower's side wall; windows in modules 1, 5-7, 11-13 and 17. One window column on each
  gable.
- **Roof:** one slab with a 0.30 m rim round a deck 0.25 m lower, three machine
  rooms 4.00 x 3.00 x 2.20 m, joined by `asset_build.union()` with
  `snap=asset_build.SNAP`. Ten vents, separate solids 2 mm clear of the deck.
- **Drainage and access:** inside drains, so no gutter or downpipe. The way
  onto the roof is through a machine room, by the brief's decision, so there is
  no wall ladder.

## Per-tier triangle counts

| Tier | Triangles | Ceiling |
| --- | ---: | ---: |
| `LOD0` | 5,040 | 12,000 |
| `LOD1` | 3,974 | 4,000 |
| `LOD2` | 1,468 | 1,500 |
| `LOD3` | 472 | 500 |

The 126 flat windows take about 2,100 of `LOD0`, the 54 balconies about 1,900.
It stays under half its ceiling because the walls are plane and cut only at
the floors.

## LOD review

Review camera: perspective, 1920x1080, faces culled from behind. At the
table's 35, 70 and 120 m, 50 degrees vertical FOV; and at 110, 245 and 490 m,
about 1.8, 4 and 8 times the 61.3 m length, where a consumer switching by
screen size would change tier, 75 degrees. Views front, oblique, rear and level
at the back, at noon; front and rear also in reversed sun at the screen-size
distances. Both on the final textures, for the lightest variant (`white_blue`)
and the darkest (`grey_white`).

| Switch | What changes |
| --- | --- |
| `LOD0` to `LOD1` | The yard's and the gables' windows go flat, and the stairs' in their strips; the street's windows, the strips, entrances and balconies keep their depth. A balcony's front moves out to the walls' edge and loses its rim. |
| `LOD1` to `LOD2` | Every window goes flat into the far storeys, one quad for six modules on the street; the strips lose their 0.15 m; a balcony closes level with its front's head; the vents go. Entrances keep their recess and slab. |
| `LOD2` to `LOD3` | The balconies are painted: fronts, dark openings and the bearing walls' pale edges. The towers keep their volume, the entrances their recess and slab, so the street side does not change. |

Windows are flattened in the brief's order: gables and yard first, the street
last. `LOD1` has 26 triangles left, so it cannot keep the yard's.

Mean absolute difference per pixel in 1/255, least to most over the views and
both variants:

| Switch | Table's distance, 50 degrees | Screen-size distance, 75 degrees | The same, reversed sun |
| --- | ---: | ---: | ---: |
| `LOD0`/`LOD1` | 0.12-1.28 | 0.05-0.49 | 0.02-0.76 |
| `LOD1`/`LOD2` | 0.54-3.33 | 0.22-1.05 | 0.47-1.60 |
| `LOD2`/`LOD3` | 0.00-1.28 | 0.00-0.38 | 0.00-1.15 |

The frame's mean colour moves by at most 1.03/255 in any channel at noon and
1.36/255 in reversed sun.

- **Suggested override:** for a building this long the screen-size distances
  are the right switches: `LOD1` from 110 m, `LOD2` from 245 m and `LOD3` from
  490 m. At the table's 70 m the street's reveals and joints are still seen
  to go (33,376 of 2.07 million pixels differ by more than 12/255 there, under
  700 at 245 m).
- `LOD3` at 120 m, the table's distance, shows the yard side's towers as
  painted planes when the sun is on them. At 490 m, 574 pixels differ by more
  than 12/255 there.
- A balcony's floor stands at its front's head on `LOD2`, so in reversed sun
  the opening behind is lighter than on `LOD1`.
- Window grid, coloured strips, fronts and bearing walls read on every tier.
- Night at 90 m, `LOD0` against `LOD3`: the lit pattern matches; single panes
  differ in level, and `LOD3` lights the balcony rooms' panes in the fronts'
  plane.

## Interior geometry

No buried partitions. The validator marks as hidden 128 of 5,040 triangles on
`LOD0`, 74 of 3,974 on `LOD1` and none on `LOD2` and `LOD3`. They are the
inner faces of the balconies' fronts and their cheeks' corners: exterior
surface, seen from above and from the doors.

## Known simplifications

- The slots under the balconies' rails are painted dark, not pierced.
- Element joints, lifting sockets, washed aggregate, board marks, sashes,
  sills, strip ribs, balcony doors and their windows are in the textures.
- No partitions, awnings or furniture on the balconies; no door lamps, house
  number, aerials or roof hatch.
- The bays under the towers are open ground without a slab.
- `LOD2` drops the vents, and `LOD3` the balconies' depth, for want of
  triangles.

## Texture set

One 1024 atlas. Seven PNGs, all 1024 x 1024: four albedos and one shared ORM,
normal map and emission mask. `scripts/element_facade.py` paints them.

- **Density:** 57 texels/m, five modules (18.0 m) across the sheet, so that a
  band tiles on the module joints; the target is 64. **Deviations:** the far
  tiers' storeys, 22 texels/m; the machine rooms, 34; the balconies' tops on
  `LOD2`, 38; the roof felt, 24 up the V axis.
- **Layout:** four bands that tile in U (ground storey, elements, felt, sheet
  edge), two rows of far storeys, and the unique regions and flat patches; the
  map is in `facade_atlas.py`'s docstring. `check_regions()` and
  `check_bands()` fail the bake on an overlap or a stray id. `atlas.pad()`
  fills the gutters last.
- **Elements:** the band wraps in V every storey; each storey samples it two
  modules on, so elements' tones do not line up.
- **Supersampling:** `atlas.SS` = 4 per axis.
- **Relief for the normal map:** washed aggregate 1.4 mm (one sigma), joints
  7 mm deep, board marks 4 mm and board steps to 4 mm, sashes 12 mm, sills
  30 mm, strip ribs 12 mm, standing seams 22 mm.
- **Weathering:** `scripts/weathering.py` at the moderate level: soil and
  splash at the ground storey's foot, short runs under the elements' joints,
  on the fronts, sills and the sheet edge. The elements take noise only
  besides, since their band repeats up the wall.
- **Mip review:** `review_atlas_mips.py` levels 2 and 3, for `white_blue` and
  `grey_white`, on `LOD0` and `LOD2` at 70 m and `LOD0`, `LOD2` and `LOD3` at
  120 m: walls, strips, fronts and roof edge keep their colours, without leaks
  or dark seams. At level 3 the far storeys' joints go and their windows soften
  but keep their rhythm.

## Glazing treatment

`glazing.rooms()` on the finished albedo: the validator measures **sRGB 49
(linear 0.027)** in all four variants, 0.22-0.27x the trim round it. Roughness
0.08 (median), metallic 0. Inside the Style Direction band. One departure: `LOD3`'s
balcony panes, which lie in the fronts' plane instead of 1.80 m behind it, have
roughness 0.85, or they would mirror the sky there.

## Variant list

Four, colour only, on the same geometry, ORM, normal map and mask. One wall
colour and one second colour a building, as such blocks were built:

| Variant | Elements | Fronts and stair strips |
| --- | --- | --- |
| `cream_orange` (default) | cream washed concrete | burnt orange |
| `grey_white` | mid grey | off-white |
| `white_blue` | off-white | grey-blue |
| `grey_red` | light grey | brown-red |

The bearing walls, the ground storey, the sheet edge and the sashes follow in
tone.

## Night lighting

- **Mask:** `elementtitalo_long_slab_emission.png`, shared by every tier and
  colour: every window, the club rooms, the stores and the doors' glass, in
  neutral grey by `glazing.night_rooms()`. No other luminous regions.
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

The facts sidecar `export/elementtitalo_long_slab.model.json`:

- **footprint:** the walls, 61.20 x 12.00 m, at z -5.125 to 6.875 from the
  pivot; the towers' bearing walls stand outside it;
- **storeys:** seven of 734.40 m2 gross, the ground storey at 0.00 included,
  balconies left out; **dwellings** 54;
- **doors:** `stair_a`, `stair_b` (main) and `stair_c`, entrances at x -21.60,
  0 and 21.60, z 6.875, facing `+Z`, floor 0.02 m.

Rebuild:

```bash
cd buildings/residential/elementtitalo_long_slab
python3 facade_atlas.py export                          # every PNG in export/
blender --background source.blend --python build.py     # tiers, GLBs, preview, variants, sidecar
```

The first `source.blend` comes from the same command without the file.

## Review status

Completed in this repository:

- `scripts/validate_asset.py`: 0 FAIL, 0 WARN on the committed files.
- `check_layout()`, `check_regions()` and `check_bands()` pass.
- The six views, aerials off two corners, and eye views of the street side, the
  yard side, an entrance, the balconies and the roof, with a 1.8 m figure.
- The LOD pairs above; night on `LOD0` and `LOD3`; every colour at `LOD0`; the
  mip stress set.
- After the first views the orange was muted, the board marks made stronger and
  the bare walls under the towers given store windows. After the LOD pairs
  `LOD3`'s balcony panes were made matt, the far storeys' joints stronger, and
  the towers' top slab, which had turned the fronts' colour, was given back its
  own, and `LOD3` kept the entrances' recess, which it had painted.

Pending, outside this repository:

- Consumer import, LOD switching and emission control.
- Consumer mip generation, compression and anisotropic filtering; the board
  marks and the far storeys are the finest patterns.
- Performance in a representative scene.

## Tooling versions

- **Blender 5.3.1** (hash `6dba84d904e6`, built 2026-12-13), headless. A
  known-good diagnostic, not a pin.
- **Blender MCP addon: not used.**
- **CPython 3.14.10 with numpy 2.5.5, scipy 1.18.1 and Pillow 13.0.0** for the
  bake.
