# pistetalo_lasiparvekkeet

## Style brief

A Finnish point block (*pistetalo*) of 1998-2008: eight storeys on a
cross-shaped plan. A white brick-tiled bay stands in the middle of the street
and yard fronts, with coloured rendered shoulders behind it. In each of the
four notches a stack of six glazed balconies, blue-green panels between white
slab edges, stands on slim posts over open ground. The eighth storey is set
back all round behind a parapet, under one thin sheet plate that tilts along
the front. White frames, nothing black. A generic composite of its type and
period.

## Category and secondary use

`residential/`. 35 dwellings: five to a storey on seven residential storeys.
The ground storey holds the entrance hall, stores and technical rooms. No
secondary use.

## Hero/landmark status

Ordinary building, no budget exception.

## Footprint

Walls **21.60 x 17.80 m**: the bay is 10.80 m wide at z +-8.90, the shoulders
reach x +-10.80 at z +-7.30. Plan bounds of `LOD0` **21.68 x 17.88 m**, set by
the balcony slabs' edges, 0.04 m outside the walls' corners; height 25.67 m to
the ventilation housing. The balconies fill the notches of the plan. The
walls' centre is the pivot. The ground storey covers 349.92 m2 of plan, the
set-back storey 240.72 m2.

## Story height

3.00 m throughout: ground 0.00, residential floors at 3, 6, 9, 12, 15, 18 and
21 m. The top storey's walls run on to the tilted plate, 24.1 to 25.1 m.

## Door leaf height

- **Street door:** leaf 1.00 x 2.10 m in a glazed metal screen 3.60 x 2.60 m,
  with side lights and a transom above the leaf's head.
- **Terrace doors** of the set-back storey: glazed, 1.50 x 2.20 m, recessed
  like the windows. **Balcony doors:** painted on the loggias' back wall; behind
  the corner balconies' glazing they are not modelled.

## Window sills

Heights over the storey's floor:

| Window | Size (m) | Sill | Head |
| --- | --- | ---: | ---: |
| Living rooms (`wide`) | 2.1 x 1.5 | 0.90 | 2.40 |
| Bedrooms, west side (`pair_a`, `pair_b`) | 1.4 x 1.5 | 0.90 | 2.40 |
| Stair, street | 1.0 x 1.5 | 0.90 | 2.40 |
| Slots: ground storey, and bathrooms on the yard | 1.2 x 0.5 | 1.90 | 2.40 |

The slots are chest-high on purpose, as stores and bathrooms have them. The
regular grid is the same on all six full storeys.

## Eave overhang

**0.90 m** past the set-back storey's walls, more than the usual 0.3-0.6 m: the
thin oversailing plate is the type's mark, and it shades the terrace. It ends
at x +-10.20 and z +-8.30, 0.60 m inside the walls below.

## Construction

- **Walls:** one closed ring on the cross-shaped plan, cut at the plinth's top
  (0.60 m), at every floor and at the loggias' slot. Parapet to 21.95 m,
  0.25 m thick, an opaque upstand on every tier. Terrace deck 20.95 m, 1.50 m
  wide to the set-back storey.
- **Roof plate:** 0.25 m thick, its top 24.30 m at the left end of the street
  front and 25.40 m at the right: 1:18.5. It drains inside, so there are no
  gutters, downpipes or snow guards.
- **Roof access:** from the stair through a hatch, by the brief's decision; the
  slope is gentler than 1:8. A ventilation housing and two plain flues stand on
  the plate.
- **Corner balconies:** four stacks, 4.80 x 1.60 m, x 6.00 to 10.80, so that
  0.60 m of the coloured shoulder shows beside the bay. Per storey a slab edge
  0.25 m high, panels to 1.30 m over the slab's foot set back 0.06 m, glazing
  above set back 0.11 m. Undersides 2.70 m; a lid slab at 20.70-20.95 m. Every
  other storey's panels are mirrored.
- **Open base:** two round posts 0.22 m thick under each stack, from the ground
  to a hair under the slab. The soffit, the shoulder wall behind and its slot
  window are modelled.
- **Fifth flat's loggia:** 3.60 m wide, 1.50 m deep, on the +X side, six above
  each other in one slot from 2.70 to 20.70 m.
- **Entrance:** 3.60 m wide, recessed 1.50 m at grade on a `door_floor.py`
  slab, its top 0.02 m up; no canopy.
- `check_layout()` holds the plan bounds, the street door's place, the plate
  inside the walls, its slope, the posts inside their stacks, the count of
  flats, and the openings clear of corners and each other.

## Per-tier triangle counts

| Tier | Triangles | Ceiling |
| --- | ---: | ---: |
| `LOD0` | 4,138 | 12,000 |
| `LOD1` | 3,360 | 4,000 |
| `LOD2` | 1,380 | 1,500 |
| `LOD3` | 452 | 500 |

The recessed openings take most of `LOD0`, then the four balcony stacks and the
loggias. The plan is regular and the plate a single box, so the count is far
under the ceiling; nothing is padded.

## LOD review

Review camera: perspective, 1920x1080, faces culled from behind. At the
table's 35, 70 and 120 m, 50 degrees vertical FOV; and at 46, 103 and 205 m,
about 1.8, 4 and 8 times the 25.7 m height, where a consumer switching by
screen size would change tier, 75 degrees. Views front, oblique, rear, grazing
and level at the back, at noon; at 70 and 120 m also reversed sun. Eye level,
1.7 m, off a street corner and a yard corner at 46, 103 and 205 m.

| Switch | What changes |
| --- | --- |
| `LOD0` to `LOD1` | Slot windows go flat; the balconies' panels and glazing share one plane behind the slab edges; loggias become wells; posts go from 12 to 6 sides. |
| `LOD1` to `LOD2` | Windows go flat, a storey of wall one painted quad; plate and stacks stand 1.5 mm clear of the walls; posts have 4 sides. |
| `LOD2` to `LOD3` | A balcony stack becomes one painted box; the loggias are painted on the wall; hatch and flues go. |

The mean colour in the frame moves by at most 1.2/255 in any channel at any
switch. Mean absolute difference per pixel, least to most over the views, in
1/255:

| Switch | Table's distance, 50 degrees | Screen-size distance, 75 degrees |
| --- | ---: | ---: |
| `LOD0`/`LOD1` | 0.4-0.9 | 0.3-0.7 |
| `LOD1`/`LOD2` | 1.0-2.6 | 0.6-1.6 |
| `LOD2`/`LOD3` | 0.7-1.6 | 0.3-1.0 |

- Every tier keeps the plate over the set-back storey, the parapet, the
  terrace, the green corners with their white floor lines, the posts and the
  open ground under them, the recessed door and the ventilation housing.
- Limits of the switches: at 70 m the reveals' shadows go in high sun, so the
  white frames read a little stronger on `LOD2`. At 120 m in reversed sun
  `LOD3`'s painted loggias read slightly lighter than the open wells.
- **Night,** 46, 103 and 205 m: the lit light in the frame keeps within 2 % at
  the first and last switch and within 8 % at the second. `LOD3`'s loggias glow
  evenly and dimly where `LOD2` shows a bright corner of the back wall.

## Interior geometry

No buried partitions. The validator marks as hidden 100 of 4,138 triangles on
`LOD0`, 52 on `LOD1`, 243 on `LOD2` (a WARN, 17.6 %) and 69 on `LOD3`.

- On `LOD0` and `LOD1` they are exterior faces in narrow places: the terrace
  walls under the plate, the undersides of the roof fittings, faces inside the
  loggias.
- On `LOD2` and `LOD3` the plate and the four stacks are closed solids 1.5 mm
  clear of the walls. Hidden are the stacks' backs, the shoulder walls behind
  them, and the top storey's lid with the plate's underside over it. They are
  kept: joining the solids gives 1,612 triangles on `LOD2` and 504 on `LOD3`,
  over both ceilings.

## Known simplifications

- The corner balconies are closed boxes: glazing opaque, no doors or rooms
  behind.
- Tiles, element joints, render, roof seams, sashes, mullions, sills, balcony
  bars, coping and door furniture are in the textures.
- No door lamp, house number, letter boxes, aerials or terrace dividers.

## Texture set

One 1024 atlas. Seven PNGs, all 1024 x 1024: four albedos and one shared ORM,
normal map and emission mask.

- **Density:** 64 texels/m. A full-height band of 21 m would need 1,344 px, so
  the walls repeat one 3.00 m storey (192 px) per floor. **Deviations,** far
  tiers only: the painted storeys 15 texels/m, `LOD3`'s balcony stack 10.67
  (a storey is 32 px). The roof band is compressed along the slope (20.4 m on
  40 px), where nothing but the seams' run shows.
- **Layout:** five bands that tile in U (plinth, white, render, roof, plate
  edge), the balcony storey, loggia, entrance, windows and flat patches above
  them, the far tiers' regions on top; the map is in `facade_atlas.py`.
  `check_regions()` and `check_bands()` fail the bake on an overlap or a stray
  id. The wall bands carry their opposite end in 8 px gutters; `atlas.pad()`
  fills the rest last.
- **White elements:** brick tiles, 38 courses a storey, sealed joints at every
  floor and every 4.0 m along.
- **Supersampling:** `atlas.SS` = 4 per axis.
- **Relief for the normal map:** tiles 4 mm, element joints 6 mm, the render's
  floor bead 8 mm and grain 0.9 mm, roof seams 25 mm, the plate edge's drip
  18 mm, balcony bars 14 mm and top rail 30 mm, sashes 12 mm, door leaf 18 mm,
  plinth joints 8 mm.
- **Weathering:** `scripts/weathering.py` at the moderate level: soil on the
  plinth, runs on slab edges, plate edge and sills, the roof band and the door.
  The two wall bands take noise only, since they repeat at every floor.
- **Mip review:** `review_atlas_mips.py` level 2 on `LOD1` at 70 m, 3 on `LOD2`
  at 120 m, 4 on `LOD3` at 240 m, oblique and rear. At levels 2 and 3 the
  balcony floors stay readable; at level 3 the painted windows blur and keep
  their places. At level 4 the slab edges merge with the panels, but light and
  dark still alternate evenly at every floor: the far stack is laid on that
  level's 16 px grid for it.

## Glazing treatment

`glazing.rooms()` on the finished albedo: the validator measures **sRGB 54
(linear 0.033)** in all four variants, 0.25x the trim round it. Roughness
0.04-0.11 by region (medians), metallic 0; the slots' 0.039 is just under the
band's 0.05.

**Departure, by the brief:** the balconies' glazing is a blue-green screen
before an open space, not a window on a room. It is opaque, base colour sRGB
(68, 89, 89), roughness 0.26, over panels of (108, 136, 129), and it is outside
the glazing mask.

## Variant list

Four, colour only, on the same geometry, ORM, normal map and mask. A large
block, so each keeps one white or cream and one wall colour:

| Variant | Bay | Shoulders and top storey |
| --- | --- | --- |
| `white_grey` (default) | white | mid grey |
| `white_yellow` | white | muted yellow |
| `white_salmon` | white | muted salmon |
| `cream_blue_grey` | cream | blue-grey |

Balconies, frames, plinth, roof and posts keep their colours.

## Night lighting

- **Mask:** `pistetalo_lasiparvekkeet_emission.png`, shared by every tier and
  colour: every window, the terrace doors, the loggias' back windows and the
  entrance glass, in neutral grey by `glazing.night_rooms()`. The corner
  balconies' glazing stays dark. No other luminous regions.
- **Far tiers:** `level_far()` brings each painted window to the light of the
  near tiers' own region. The painted loggias get a quarter of their back
  wall's light, as much as shows past the front and slabs.
- **Reference lit factor:** linear (1.0, 0.88, 0.72).
- **Default off:** `emissiveFactor [0, 0, 0]` on all four tiers, the
  `emissiveTexture` binding intact.
- **Control:** one factor per placed building. Windows of a kind share a
  region, so no flat or storey can be lit by itself.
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

The facts sidecar `export/pistetalo_lasiparvekkeet.model.json`:

- **footprint:** the cross-shaped wall outline, x -10.80 to 10.80, z -8.90 to
  8.90;
- **storeys:** gross areas, 344.52 m2 at 0 (without the open lobby) and at 3 to
  18 m (without the loggia), 240.72 m2 at 21 m; **dwellings** 35;
- **door:** `entrance` (main) at x 0, z 8.90, facing `+Z`, floor 0.02 m,
  storey 0.

Rebuild:

```bash
cd buildings/residential/pistetalo_lasiparvekkeet
python3 facade_atlas.py export                          # every PNG in export/
blender --background source.blend --python build.py     # tiers, GLBs, preview, variants, sidecar
```

The first `source.blend` comes from the same command without the file.

## Review status

Completed in this repository:

- `scripts/validate_asset.py`: 0 FAIL; one WARN on the committed tree, `LOD2`'s
  hidden closure faces (Interior geometry).
- `check_layout()`, `check_regions()` and `check_bands()` pass.
- Every separate solid of every exported tier closed, wound one way and facing
  outward.
- The six views, a second aerial, and views of the entrance, an open corner,
  the balconies, the roof and both long sides from eye level.
- The LOD pairs above, by day, at night and from eye level; the mip stress set;
  every colour at `LOD0` by day and night; the block beside
  `pistetalo_element_tower` with 1.8 m figures.
- After the first views the green was muted. After the LOD pairs `LOD3`'s
  parapet got its full thickness and the housing back, its painted loggias were
  darkened and moved to their slabs' levels, the far windows' night levels were
  set one by one, and the far balcony stack was laid on the mip grid.

Pending, outside this repository:

- Consumer import, LOD switching and emission control.
- Consumer mip generation, compression and anisotropic filtering; the tiles and
  the balconies' bars are the finest patterns.
- Performance in a representative scene.

## Tooling versions

- **Blender 5.3.1** (hash `6dba84d904e6`, built 2026-12-13), headless. A
  known-good diagnostic, not a pin.
- **Blender MCP addon: not used.**
- **CPython 3.14.10 with numpy 2.5.5, scipy 1.18.1 and Pillow 13.0.0** for the
  bake.
