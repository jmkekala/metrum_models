# pistetalo_tiilinauhat

## Style brief

A Finnish point block (*pistetalo*) of 2015-25: eight storeys of one brick on a
plain rectangle. A relief band of darker brick runs round it at every floor. On
the seven residential storeys a balcony is cut into each corner, nothing
projecting; the band runs on round the open corner as the balcony's slab edge,
under a front of bronze slats. The windows shift 0.6 m from storey to storey.
The street door is at the back of an oak niche. On the flat roof stand a
coloured plant room and low rows of solar panels. No white frames, no coloured
glass. A generic composite of its type and period.

## Category and secondary use

`residential/`. 35 dwellings: five to a storey on seven residential storeys,
one behind each corner and a fifth with a loggia in the west wall. The ground
storey holds the entrance hall, common rooms and stores. No secondary use.

## Hero/landmark status

Ordinary building, no budget exception.

## Footprint

**21.60 x 18.00 m**, walls and plan bounds of `LOD0` alike: nothing projects.
The walls' centre is the pivot. Height 24.60 m to the parapet, 26.45 m to the
plant room.

## Story height

3.00 m throughout: ground 0.00, residential floors at 3, 6, 9, 12, 15, 18 and
21 m. Roof deck 24.05 m.

## Door leaf height

- **Street door:** leaf 1.00 x 2.10 m, centred on the front, in a dark glazed
  screen with a side light and a transom, at the back of a niche 4.80 m wide,
  2.57 m high and 1.50 m deep.
- **Balcony doors:** painted on the balconies' back walls, 2.10 m.
- **Plant room door:** painted, 2.1 m.

## Window sills

One size, 1.60 x 1.70 m, sill 0.70 and head 2.40 m over the floor, on every
storey. Two have a narrow vent sash, one a low light under a large one. The low
sill is the period's; it is under the door's handle. The ground storey's
slatted screens before the stores have the same size and heights.

## Eave overhang

**None:** a flat roof behind a parapet, as the type has. The coping lies flush.

## Construction

- **Body:** walls, balconies, niche, parapet, deck and plant room are meshed
  directly as one closed solid, without booleans.
- **Brick:** one storey is 192 px of coursing: a relief band of 27 px (a
  soldier course between two stretcher courses, 0.42 m, from 0.27 m under the
  floor) and 33 courses of the catalog's module. The coursing runs on from
  storey to storey, and round every corner with half a brick's offset. Storeys
  start five bricks apart, so no tone repeats straight up.
- **The bands are not geometry:** 12-20 mm of relief in the normal map and a
  darker brick, far under the 0.25 m relief threshold. At eye level in front of
  the door they read as raised courses. No geometry version was tried.
- **Corner balconies:** four stacks of seven, 3.60 x 1.80 m, cut out of the
  block. **What carries the corner:** the slab, cantilevered from both walls;
  there is no pier. Its edge is the brick band. Slatted fronts stand 0.04 m
  behind the band to 1.10 m over the floor, opaque. The ground storey is solid
  brick at the corners.
- **Loggias:** the fifth flat's, 3.60 x 1.80 m, in the west wall.
- **Windows:** every side has a 14.40 m run of wall between two corners. Three
  columns on the front and the rear, four on the east, three and the loggia on
  the west, each moved 0.30 m one way on odd storeys and the other on even ones.
  The nearest a window comes to a corner, a balcony or a loggia is 0.70 m.
- **Entrance niche:** at grade; a `door_floor.py` slab, its top 0.02 m up,
  fills all of it.
- **Roof:** plant room 9.00 x 4.50 x 2.40 m, off centre toward the rear right.
  Six rows of panels 8 m long, 0.10-0.36 m over the deck, and four vents,
  0.03 m clear of it. Access is from the stair through the plant room's door,
  by the brief, so there is no wall ladder; drains are inside, so there are no
  gutters or downpipes.
- `check_layout()` holds the plan bounds, the street door's place, the runs'
  length, 0.6 m between openings and round corners on both window patterns, the
  windows clear of the bands, the count of flats and the roof fittings' spacing.

## Per-tier triangle counts

| Tier | Triangles | Ceiling |
| --- | ---: | ---: |
| `LOD0` | 3,272 | 12,000 |
| `LOD1` | 3,006 | 4,000 |
| `LOD2` | 944 | 1,500 |
| `LOD3` | 488 | 500 |

The recessed windows take most of `LOD0`, then the 28 balconies and seven
loggias. The block is a plain box and its bands are texture, so the count is
far under the ceiling; nothing is padded.

## LOD review

Review camera: perspective, 1920x1080, faces culled from behind. At the table's
35, 70 and 120 m, 50 degrees vertical FOV; and at 48, 106 and 212 m, about 1.8,
4 and 8 times the 26.5 m height, where a consumer switching by screen size
would change tier, 75 degrees. Views front, oblique, back, rear and left, at
noon and, at the second set, at night. Eye level, 1.7 m, off a street corner
and a yard corner at 48, 106 and 212 m. `LOD1`/`LOD2` in `dark_brown` and
`LOD2`/`LOD3` in `light_grey` at the table's distances, sun reversed.

| Switch | What changes |
| --- | --- |
| `LOD0` to `LOD1` | The slats' setback behind the band goes; the ground storey's screens go flat. |
| `LOD1` to `LOD2` | Windows go flat, seven storeys of wall one painted quad; the balconies stay open wells, their fronts without a rim. |
| `LOD2` to `LOD3` | The balconies close at their fronts' head; the loggias are painted on the wall; the vents go. |

Mean absolute difference per pixel, least to most over the views, in 1/255:

| Switch | Table's distance, 50 degrees | Screen-size distance, 75 degrees |
| --- | ---: | ---: |
| `LOD0`/`LOD1` | 0.4-1.1 | 0.2-0.5 |
| `LOD1`/`LOD2` | 1.5-4.4 | 0.9-2.4 |
| `LOD2`/`LOD3` | 0.1-1.3 | 0.1-0.8 |

The mean colour in the frame moves by at most 1.8/255 in any channel at the
second switch and 0.9/255 at the others.

- Every tier keeps the bands at each floor, the corners as real recesses, the
  windows' shift, the recessed door, the parapet, the plant room and the solar
  rows.
- **`LOD3`'s corners** are recesses 1.9 m high between a front's head and the
  slab above. The six upper balconies of a stack are closed boxes 0.03 m clear
  of the walls. From above, their tops show in place of the floors.
- **`LOD3`'s painted loggias** were compared from the west at 120 m in sun and
  shade and at 212 m from eye level: they read as the wells do, slightly
  smoother. Seven real ones do not fit the ceiling.
- Limits of the switches: at 70 m the reveals' shadows go in high sun, most on
  the west side. At 120 m from above the four vents vanish.
- **Night:** the lit light in the frame keeps within 1 % at the first switch
  and within 7 % at the second. At the third it falls by up to 13 % in the
  raised views, since the closed balconies hide the foot of the glass, and by
  3 % or less level with the building.

## Interior geometry

No buried partitions. The validator marks as hidden 34 triangles on `LOD0`,
`LOD1` and `LOD2`, under the solar rows, and 72 of 488 on `LOD3`: the same and
the backs of the far balcony boxes, 0.03 m from the walls. They are kept, since
joining the boxes would cut the walls' single quads at every floor.

## Known simplifications

- Brick, bands, plinth joints, sashes, sills, slats, oak battens, seams, coping
  and door furniture are in the textures; the slatted fronts are opaque.
- The west side's ground storey has the east side's openings.
- No rail or divider on the balconies, no lamps, house number, aerials,
  drains or cables on the roof.

## Texture set

One 1024 atlas. Seven PNGs, all 1024 x 1024: four albedos and one shared ORM,
normal map and emission mask.

- **Density:** 64 texels/m. A full-height band would need 1,574 px, so the walls
  repeat one 3.00 m storey per floor. **Deviations:** plant room 30 texels/m
  and solar rows 24; the roof band is compressed across the deck (17.4 m on
  36 px). Far tiers only: walls and balcony backs 16, balcony fronts 32.
- **Layout:** three bands that tile in U (plinth, wall, roof), balcony backs,
  entrance, windows and flat patches above them, the far tiers' regions on top,
  their walls lying on their side; the map is in `facade_atlas.py`.
  `check_regions()` and `check_bands()` fail the bake on an overlap or a stray
  id. The wall band carries its opposite end in 8 px gutters; `atlas.pad()`
  fills the rest last.
- **Far brick:** a toned bond without joints. Its colour, the band's and the
  slats' are set per variant to what the near regions average to in linear
  light (`colour()`).
- **Supersampling:** `atlas.SS` = 4 per axis.
- **Relief for the normal map:** bricks by `brickwork.py`; the band's
  stretchers 12 mm and soldiers 20 mm over the wall; sashes 12 mm, sills 25 mm;
  slats, oak battens and the plant room's seams.
- **Weathering:** `scripts/weathering.py` at the moderate level: soil on the
  plinth and in the niche, runs on the slats and the plant room, faded oak. The
  wall band takes noise only, since it repeats at every floor.
- **Mip review:** `review_atlas_mips.py` level 2 on `LOD1` at 70 m, 3 on `LOD2`
  at 120 m, 4 on `LOD3` at 240 m, oblique and rear. No moire from the coursing
  and no colour from a neighbouring region. The levels are harsher than use:
  at 120 and 240 m the far walls' 16 texels/m need about level 1 and 2. At
  level 3 the painted windows blur and keep their places and shift; at level 4
  they are soft stains, while bands and corners still read.

## Glazing treatment

`glazing.rooms()` on the finished albedo: the validator measures **sRGB 53
(linear 0.031)** in all four variants, 0.27-0.33x the trim round it. Roughness
0.09 (median), metallic 0.

The glass painted at the back of `LOD3`'s loggias is darker (sRGB 27, 29, 31)
and matte: on the wall plane it would mirror a sky that the real one, 1.8 m in
under a slab, does not see. The solar rows are not glazing: roughness 0.22,
outside the mask.

## Variant list

Four, colour only, on the same geometry, ORM, normal map and mask. A large
block, so each is one brick with a darker band of its own:

| Variant | Brick | Plant room |
| --- | --- | --- |
| `sand` (default) | sand | muted red-brown |
| `dark_brown` | dark brown | ochre |
| `light_grey` | light grey | grey-green |
| `brick_red` | brick red | slate blue |

Slats, frames, oak, plinth and roof keep their colours.

## Night lighting

- **Mask:** `pistetalo_tiilinauhat_emission.png`, shared by every tier and
  colour: every window, the glazing behind the balconies and loggias, and the
  entrance glass, in neutral grey by `glazing.night_rooms()`. So the corners
  are lit rooms behind dark fronts. Solar rows, screens and plant room stay
  dark. No other luminous regions.
- **Far tiers:** `level_far()` brings each painted window to the light of the
  near tiers' own region. The painted loggias get 0.45 of their back wall's
  light, as much as shows past the front and slabs.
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

The facts sidecar `export/pistetalo_tiilinauhat.model.json`:

- **footprint:** the wall outline, x -10.80 to 10.80, z -9.00 to 9.00;
- **storeys:** gross areas, 381.6 m2 at 0 (without the open niche) and
  356.4 m2 at 3 to 21 m (without the four balconies and the loggia);
  **dwellings** 35;
- **door:** `entrance` (main) at x 0, z 9.00, facing `+Z`, floor 0.02 m,
  storey 0. The threshold is on the outer wall plane, at the niche's mouth; the
  leaf stands 1.50 m behind it.

Rebuild:

```bash
cd buildings/residential/pistetalo_tiilinauhat
python3 facade_atlas.py export                          # every PNG in export/
blender --background source.blend --python build.py     # tiers, GLBs, preview, variants, sidecar
```

The first `source.blend` comes from the same command without the file.

## Review status

Completed in this repository:

- `scripts/validate_asset.py`: 0 FAIL and 0 WARN on the committed tree.
- `check_layout()`, `check_regions()` and `check_bands()` pass.
- Every separate solid of every exported tier closed, wound one way and facing
  outward.
- The six views, a second aerial, and views of the entrance, a corner, the
  balconies, the roof and two sides from eye level.
- The LOD pairs above, by day, at night and from eye level; the mip stress set;
  every colour at `LOD0` by day and night; the block between
  `pistetalo_element_tower` and `pistetalo_lasiparvekkeet` with 1.8 m figures,
  from the street and the yard, in two colours.
- After the first views the sand brick's contrast and the plant room's red were
  muted, the slats darkened against the band and the soffits toned down. After
  the LOD pairs the vents were kept through `LOD2`, the far brick got its
  tones, and `LOD3`'s balcony tops and painted loggias were darkened.

Pending, outside this repository:

- Consumer import, LOD switching and emission control.
- Consumer mip generation, compression and anisotropic filtering; the brick
  joints and the slats are the finest patterns.
- Performance in a representative scene.

## Tooling versions

- **Blender 5.3.1** (hash `6dba84d904e6`, built 2026-12-13), headless. A
  known-good diagnostic, not a pin.
- **Blender MCP addon: not used.**
- **CPython 3.14.10 with numpy 2.5.5, scipy 1.18.1 and Pillow 13.0.0** for the
  bake.
