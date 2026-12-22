# pistetalo_element_tower

## Style brief

A Finnish point block (*pistetalo*) of 1968-1974 in large concrete elements: a
plain rectangle of smooth painted elements, seven storeys of flats over a dark
ground storey of ribbed concrete, under a thin dark roof edge. Five stacks of
balconies are cut into the volume behind plain fronts in the walls' own plane,
their recesses painted in a strong dark colour that is the building's only
ornament. One entrance, deep and wide, glazed in dark metal under a timber
soffit. The end elements of the side walls are blank, as the type's bathrooms
and bearing walls leave them. A pale machine room stands on the flat roof. As
built: no glazed balconies, added insulation, later cladding or canopies. A
generic composite of its type and period.

## Category and secondary use

`residential/`. 35 dwellings, five to a storey on seven storeys. The ground
storey holds the entrance hall and stores, no flats.

## Hero/landmark status

Ordinary building, no budget exception.

## Footprint

Walls **21.60 x 18.00 m**, six by five modules of 3.60 m. Plan bounds of
`LOD0` **21.70 x 18.10 m**, height 26.52 m (the machine room; the roof edge is
at 24.50 m). Only the roof's sheet reaches past the walls, 0.05 m all round, so
the pivot lies on the walls' own centre, offset (0, 0).

## Story height

3.00 m: floors at 0.00 (the ground storey) and every 3.00 m from 3.00 to
21.00 m. Real blocks of the type are about 2.8 m; 3.00 keeps to the catalog's
band.

## Door leaf height

- **Street door:** one, leaf 1.00 x 2.10 m between two wide side lights, under
  a 0.45 m transom light over all three; the whole opening is 3.40 x 2.60 m.
- **Balcony doors:** 35, 0.85 x 2.17 m, frame included, painted. They are not
  in the sidecar.

## Window sills

Heights over the storey's floor:

| Window | Size (m) | Sill | Head |
| --- | --- | ---: | ---: |
| Flats, every wall | 1.8 x 1.4 | 0.90 | 2.30 |
| Beside a balcony door | 1.75 x 1.32 | 0.95 | 2.27 |
| Stores | 0.9 x 0.45 | 2.00 | 2.45 |

The stores' high sills are the type's: their rooms are cellars at grade.

## Eave overhang

None: a flat roof whose sheet edge, 0.25 m high, laps the elements by 0.05 m.
The type has no eaves.

## Construction

- **Body:** the walls and the balconies' recesses are one closed ring, cut at
  the floors and nowhere else. Panels are written wall by wall and
  `element_facade.conform()` gives neighbours each other's corners.
- **Module pattern, from the viewer's left:** front and rear carry a stack of
  balconies in each end module and a window in each of the four between; the
  +X side a window, a stack and a window between two blank end elements; the
  -X side three windows between two blank ones. Thirteen windows and five
  balconies a storey.
- **End element:** the last module of every wall, from the viewer's left, is a
  region of its own, which `white_green` paints. Going round the building it
  puts one strip on every side, one at each corner.
- **Entrance:** 3.40 x 2.60 m at x 0, set back 1.50 m at grade on a
  `door_floor.py` slab, its top 0.02 m up. No canopy; the storey over it
  shelters.
- **Balconies:** `element_facade.stack()`: 3.00 x 1.40 m recesses, 0.30 m of
  wall between each end stack and its corner. A 0.20 m slab, its floor 0.05 m
  under the flat's, a front 1.00 m high and 0.08 m thick, 0.06 m behind the
  wall plane. The slot's sides in front of the fronts keep the wall's colour.
- **Roof:** one slab with a 0.25 m rim round a deck 0.18 m lower, a machine
  room 8.00 x 4.50 x 2.20 m, joined by `asset_build.union()` with
  `snap=asset_build.SNAP`. Six vents, separate solids 2 mm clear of the deck.
- **Drainage and access:** inside drains, so no gutter or downpipe. The way
  onto the roof is through the machine room, by the brief's decision, so there
  is no wall ladder.

## Per-tier triangle counts

| Tier | Triangles | Ceiling |
| --- | ---: | ---: |
| `LOD0` | 3,064 | 12,000 |
| `LOD1` | 2,764 | 4,000 |
| `LOD2` | 1,060 | 1,500 |
| `LOD3` | 200 | 500 |

The 91 flat windows take about half of `LOD0`, the 35 balconies about 1,000.
It stays at a quarter of its ceiling because the massing is one box with plane
walls cut only at the floors; nothing is left out for it.

## LOD review

Review camera: perspective, 1920x1080, faces culled from behind. At the
table's 35, 70 and 120 m, 50 degrees vertical FOV; and at 48, 106 and 212 m,
about 1.8, 4 and 8 times the 26.5 m height, where a consumer switching by
screen size would change tier, 75 degrees. Views front, oblique, rear and level
at the back, at noon; front and rear also in reversed sun at the screen-size
distances. Both on the final textures, for the lightest variant (`white`) and
the darkest (`light_grey`).

| Switch | What changes |
| --- | --- |
| `LOD0` to `LOD1` | The store windows go flat. A balcony's front moves out to the wall plane and loses its rim. |
| `LOD1` to `LOD2` | Every window goes flat into the far storeys, one quad between two stacks; the vents go. Balconies and entrance keep their depth. |
| `LOD2` to `LOD3` | The balconies are painted on the wall: front, dark opening, a hint of door and window. The entrance keeps its recess and slab. |

Mean absolute difference per pixel in 1/255, least to most over the views and
both variants:

| Switch | Table's distance, 50 degrees | Screen-size distance, 75 degrees | The same, reversed sun |
| --- | ---: | ---: | ---: |
| `LOD0`/`LOD1` | 0.21-1.01 | 0.15-0.80 | 0.18-0.82 |
| `LOD1`/`LOD2` | 0.77-2.40 | 0.49-1.36 | 0.51-1.42 |
| `LOD2`/`LOD3` | 0.47-1.61 | 0.23-0.72 | 0.23-0.63 |

The frame's mean colour moves by at most 1.63/255 in any channel at the
table's distances and 0.71/255 at the screen-size ones. The largest changes
there are 11,416 of 2.07 million pixels over 12/255 (`LOD1`/`LOD2` from the
front at 70 m, the reveals' shadows going) and 1,482 at 106 m.

- The table's distances and the screen-size ones are near each other here; no
  override.
- `LOD3` keeps the window grid, the stacks' dark columns between pale fronts
  and the end elements' colour in the texture. The stacks' own shadows go: with
  the sun on them the painted openings stay one tone from head to foot. A
  modelled opening costs 12 triangles a balcony, 420 in all, which `LOD3`
  cannot carry beside its walls.
- Night at 60 m, `LOD0` against `LOD3`: the lit pattern matches; single panes
  differ in level, and `LOD3` lights the balcony rooms' panes in the wall
  plane.

## Interior geometry

No buried partitions. The validator marks as hidden 82 of 3,064 triangles on
`LOD0`, 52 of 2,764 on `LOD1`, 40 of 1,060 on `LOD2` and none on `LOD3`. They
are the inner faces of the balconies' fronts and their cheeks' corners:
exterior surface, seen from above and from the doors.

## Known simplifications

- Element joints, lifting sockets, ribs, sashes, sills, balcony doors and their
  windows, the machine room's door and louvres are in the textures.
- The entrance's side lights, letter boxes and door furniture are flat; no door
  lamp, house number, aerials or roof hatch.
- No partitions, awnings or furniture on the balconies.
- `LOD2` drops the vents, and `LOD3` the balconies' depth.

## Texture set

One 1024 atlas. Seven PNGs, all 1024 x 1024: four albedos and one shared ORM,
normal map and emission mask. `scripts/element_facade.py` paints the elements,
windows and balconies; the ribs, end element, entrance and soffit are this
asset's.

- **Density:** 57 texels/m, five modules (18.0 m) across the sheet, so that a
  band tiles on the module joints; the target is 64. **Deviations:** the far
  tiers' storeys, 22 texels/m; the machine room, 30; the roof felt, 24 up the V
  axis.
- **Layout:** four bands that tile in U (ground storey, elements, felt, sheet
  edge), three rows of far storeys with the flat patches beside them, and the
  unique regions; the map is in `facade_atlas.py`'s docstring.
  `check_regions()` and `check_bands()` fail the bake on an overlap or a stray
  id. `atlas.pad()` fills the gutters last.
- **Elements:** the band wraps in V every storey; each storey samples it two
  modules on and each wall starts at another module, so elements' tones do not
  line up.
- **Supersampling:** `atlas.SS` = 4 per axis.
- **Relief for the normal map:** painted concrete 0.35 mm (one sigma), joints
  7 mm deep, the ground storey's ribs 14 mm, sashes 12 mm, sills 30 mm, the
  machine room's seams 22 mm.
- **Weathering:** `scripts/weathering.py` at the moderate level: soil and
  splash at the ground storey's foot, short runs under the elements' joints and
  on the fronts and sills. The elements take noise only besides, since their
  band repeats up the wall.
- **Mip review:** `review_atlas_mips.py` levels 2 and 3, for `white` and
  `light_grey`, on `LOD0`, `LOD2` and `LOD3` at 70 and 120 m, oblique and rear:
  walls, fronts, recesses and roof edge keep their colours, without leaks or
  dark seams. The ribs blend to an even dark grey. At level 3 the far storeys'
  windows soften but keep their rhythm.

## Glazing treatment

`glazing.rooms()` on the finished albedo: the validator measures **sRGB 54
(linear 0.032)** in all four variants, 0.24-0.28x the trim round it. Roughness
0.08 (median), metallic 0. Inside the Style Direction band. One departure:
`LOD3`'s balcony panes, which lie in the wall plane instead of 1.40 m behind
it, have roughness 0.85, or they would mirror the sky there.

## Variant list

Four, colour only, on the same geometry, ORM, normal map and mask:

| Variant | Elements | Balcony recesses |
| --- | --- | --- |
| `white` (default) | white | dark blue |
| `light_grey` | light grey | brown |
| `pale_yellow` | pale yellow | dark grey |
| `white_green` | white, one grey-green end strip a side | pale grey |

The fronts are off-white on all; the ground storey, the sheet edge and the
sashes follow in tone.

## Night lighting

- **Mask:** `pistetalo_element_tower_emission.png`, shared by every tier and
  colour: every window, the stores and the door's glass, in neutral grey by
  `glazing.night_rooms()`. No other luminous regions.
- **Reference lit factor:** linear (1.0, 0.88, 0.72).
- **Default off:** `emissiveFactor [0, 0, 0]` on all four tiers, the
  `emissiveTexture` binding intact.
- **Control:** one factor per placed building. Windows of a kind share a
  region, so no flat can be lit by itself.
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

The facts sidecar `export/pistetalo_element_tower.model.json`:

- **footprint:** the walls, 21.60 x 18.00 m;
- **storeys:** eight of 388.80 m2 gross, the ground storey at 0.00 included,
  the balconies' recesses not deducted; **dwellings** 35;
- **doors:** `entrance` (main) at x 0, z 9.00, facing `+Z`, floor 0.02 m.

Rebuild:

```bash
cd buildings/residential/pistetalo_element_tower
python3 facade_atlas.py export                          # every PNG in export/
blender --background source.blend --python build.py     # tiers, GLBs, preview, variants, sidecar
```

The first `source.blend` comes from the same command without the file.

## Review status

Completed in this repository:

- `scripts/validate_asset.py`: 0 FAIL, 0 WARN on the committed files.
- `check_layout()`, `check_regions()` and `check_bands()` pass.
- The six views, aerials off two corners, and eye views of the front, the rear,
  the entrance, the balconies and the roof, with a 1.8 m figure.
- The LOD pairs above; night on `LOD0` and `LOD3`; every colour at `LOD0`; the
  mip stress set.
- After the first views the slots' sides, which drew a coloured line down every
  stack, took the wall's colour, and the blue was muted. After the LOD pairs
  `LOD3`'s painted openings were made darker and its entrance given back its
  recess, and the yellow was muted.

Pending, outside this repository:

- Consumer import, LOD switching and emission control.
- Consumer mip generation, compression and anisotropic filtering; the ribs and
  the far storeys are the finest patterns.
- Performance in a representative scene.

## Tooling versions

- **Blender 5.3.1** (hash `6dba84d904e6`, built 2026-12-13), headless. A
  known-good diagnostic, not a pin.
- **Blender MCP addon: not used.**
- **CPython 3.14.10 with numpy 2.5.5, scipy 1.18.1 and Pillow 13.0.0** for the
  bake.
