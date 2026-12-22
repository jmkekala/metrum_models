# lamellitalo_kolme_tiilta

## Style brief

A long Finnish slab block of about 2014-25, seven storeys, that reads as three
brick houses in a row. Each has its own brick, its own parapet and its own
street door; two dark slots part them, the middle house stands a quarter of a
metre back and its parapet climbs along the street. A shared ground storey of
ribbed dark brick with wide glazing carries all three. Street windows in dark
surrounds shift from floor to floor, one column of loggias cuts the end house,
and on the yard glazed bronze balcony boxes step sideways storey by storey. A
generic composite of its type and period.

## Category and secondary use

`residential/`. 54 dwellings on six storeys. The ground storey holds the
stairs, common rooms and stores; no shops and no signs.

## Hero/landmark status

Ordinary building, no budget exception.

## Footprint

Walls **61.20 x 11.95 m** (the middle house 11.70 m deep). Plan bounds of
`LOD0` **61.20 x 13.70 m**, height 24.00 m. The yard balconies set the bounds
behind and the outer houses' street walls in front, both 6.85 m from the pivot,
so the pivot is the plan bounds' centre with offset (0, 0). The walls' own
centre lies 0.875 m towards the street from it.

| House | x (m) | Street wall, z (m) | Parapet top (m) |
| --- | --- | ---: | --- |
| a | -30.60 to -10.80 | 6.85 | 21.90 |
| b | -9.60 to 9.60 | 6.60 | 22.20 rising to 24.00 |
| c | 10.80 to 30.60 | 6.85 | 22.60 |

The plan takes over an older block's plot: bounds within x +-30.65 and
z +-6.925 m, and street doors within 0.30 m of its own at x -21.60, 0 and
21.60, z 6.875. As built the doors are off by 0 in x and by -0.025 (a, c) and
-0.275 m (b) in z. `check_layout()` and `facts()` hold both.

## Story height

3.00 m: floors at 0, 3, 6, 9, 12, 15 and 18 m; the roof's felt at 21.30 m.

## Door leaf height

- **Street doors:** three, leaf 1.00 x 2.10 m between side lights under a
  transom light, at the back of a timber niche 3.00 x 2.60 m and 1.50 m deep.
- **Balcony and loggia doors** are not in the sidecar.

## Window sills

Heights over the storey's floor; a dark surround 0.12 m wide goes round each
(0.08 m round the stores'):

| Window | Size (m) | Sill | Head |
| --- | --- | ---: | ---: |
| Flats, all sides | 1.2 x 1.9 | 0.50 | 2.40 |
| Ground storey, wide glazing | 2.6 x 2.1 | 0.40 | 2.50 |
| Ground storey, stores | 1.1 x 0.5 | 1.90 | 2.40 |

## Eave overhang

**None**: flat roofs behind parapets.

## Construction

- **Walls:** one closed solid, meshed directly: three houses 19.80, 19.20 and
  19.80 m wide and two joints of 1.20 m between them.
- **Slots:** on the street each joint's wall stands at z 5.10, 1.50 m behind
  the middle house's front and 1.75 m behind the outer ones'. The houses'
  brick returns 0.25 m into the slot, then dark sheet. Each has its own
  `door_floor.py` slab, top 0.02 m, from its back to the middle house's front
  plane: a slot is no door, but it is a recess at grade and is floored like
  one. On the yard a flush strip of the same sheet carries the joint down the
  wall. The joints' caps are at 21.50 m, under every parapet.
- **Window shift:** +-0.45 m on alternate floors, the middle house against the
  outer two; the column over each street door does not shift.
- **Loggias:** six at x 27.80, 3.00 x 1.40 m, opaque bronze fronts 1.10 m high.
- **Yard balconies:** 54 boxes 4.00 x 1.73 x 2.75 m, three to a house and
  storey, shifted 1.20 m from floor to floor: opaque bronze front, dark
  glazing over it, set 0.08 m back in a frame on `LOD0`. Each is a closed
  solid standing 0.02 m clear of the wall.
- **Entrances:** the niches stand on a slab over their whole plan.
- **Parapets:** 0.30 m thick, on all four sides of each house, sheet capped.
  The middle one climbs 1.80 m over 19.20 m.
- **Roof:** a plant housing 1.70 m high on each house (the middle one's under
  the high end), a hatch and three vent housings, all at least 0.5 m clear of the
  parapets; they stand 0.02 m clear of the felt.
- **Rainwater:** inside drains, so no gutters and no downpipes.
- **Roof access:** from inside through the hatches, by the brief's decision, so
  no wall ladder.
- **Brick:** `lay_brick()` cuts each wall into pieces no larger than the
  brick's block, on whole bricks and even courses of one bond, and picks the
  cuts that cross fewest window edges. So the courses run on past every storey
  and round every corner of a house.

## Per-tier triangle counts

| Tier | Triangles | Ceiling |
| --- | ---: | ---: |
| `LOD0` | 7,512 | 12,000 |
| `LOD1` | 3,890 | 4,000 |
| `LOD2` | 1,166 | 1,500 |
| `LOD3` | 498 | 500 |

- `LOD0`: 176 recessed windows with their surrounds, the brick walls round them
  and 54 balcony boxes with a recessed front.
- `LOD1`: the boxes take 648 and the brick's cuts about 450. Recesses for the
  96 upper street windows would add 768 and break the ceiling, so they are flat here.
- `LOD2`: the 54 boxes take 648; the walls are painted elevations.
- `LOD3`: 54 separate boxes alone would take 648, so each stack is one box.

## LOD review

Review camera: perspective, 1920x1080. At the table's 35, 70 and 120 m,
50 degrees vertical FOV; and at 110, 245 and 490 m, 1.8, 4 and 8 times the
61.2 m length, 75 degrees, where a consumer switching by screen size would
change tier. Views front, oblique, rear and level at the back; at noon in
`brown_red_sand`, by night at 110, 245 (75 degrees) and 120 m (50 degrees), and
at eye level from the street and the yard at the three 75-degree distances. The
far switches also with the sun on the yard side, in `yellow_brown_grey`
(`LOD1`/`LOD2`) and `grey_white_brown` (`LOD2`/`LOD3`, at 120 and 245 m).

| Switch | What changes |
| --- | --- |
| `LOD0` to `LOD1` | Upper windows go flat with painted surrounds; the balconies' fronts go flush. The ground storey's street glazing stays recessed. |
| `LOD1` to `LOD2` | The walls become painted elevations; the loggias close level with their fronts' heads; the vent housings go. |
| `LOD2` to `LOD3` | A stack of balconies becomes one box as wide as both shifts, the boxes painted on it and the wall beside them as dark as the shade it stands in; the loggia column becomes one recess 0.60 m deep; the hatches go. |

Mean absolute difference per pixel inside the building's frame, least to most
over the four views, in 1/255:

| Switch | Noon, table's distance, 50 degrees | Noon, screen-size distance, 75 degrees | Sun on the yard, 50 degrees |
| --- | ---: | ---: | ---: |
| `LOD0`/`LOD1` | 0.5-1.6 | 0.2-0.9 | - |
| `LOD1`/`LOD2` | 0.4-2.5 | 0.2-0.8 | 0.7-1.2 |
| `LOD2`/`LOD3` | 0.3-1.9 | 0.1-1.0 | 0.2-10.0 at 120 m, 0.1-8.4 at 245 m |

The frame's mean colour moves by at most 1.0/255 in any channel, in every one
of them.

- Niches, slots with their slabs, the three parapets with the slope, and the
  plant housings are modelled on every tier.
- **Visible transition:** `LOD2` to `LOD3` from the yard with the sun on it.
  The floating boxes become striped towers, plainest on the palest brick: the
  colour and the lit level hold, the shadows between the boxes do not, and at
  245 m the change is still there. Fifty-four separate boxes do not fit
  `LOD3`'s ceiling. A consumer that switches by screen size makes the change
  near 490 m, where the block is about 88 px long; one that switches by
  distance should hold `LOD2` past the table's 120 m.

## Interior geometry

No buried partitions. The validator marks as hidden 370 of 7,512 triangles on
`LOD0`, 371 on `LOD1`, 128 on `LOD2` and 34 on `LOD3`: the backs of the balcony
boxes and the wall behind them, and the feet of the roof equipment with the felt
under them. All are loose solids 0.02 m clear of the building; joining
them would cut the walls and cost more.

## Known simplifications

- Surrounds, sashes, brick ribs, sheet seams, niche boards, balcony frames and
  door furniture are in the textures.
- Balcony glazing is opaque and dark, the room's window drawn behind it.
- On `LOD1` the upper windows are flat (above); on `LOD3` the balconies' shift
  is painted, not modelled.
- No door lamps, house numbers or aerials.

## Texture set

One 1024 atlas. Seven PNGs, all 1024 x 1024: four albedos and one shared ORM,
normal map and emission mask.

- **Density:** 64 texels/m on every brick, opening, balcony, niche and slab.
  **Deviations:** the slots' sheet 30 texels/m across and 4.4 up (it changes
  only across its seams), the roof felt about 6.5; the painted elevations of
  `LOD2` and `LOD3` 14 texels/m, `LOD3`'s balcony stacks 9; the parapets of
  those tiers about 26 along and 60 up.
- **Bricks:** each of the three is a block 512 x 180 px, 8.00 x 2.8125 m, 32
  bricks by 36 courses, that tiles both ways; the ribbed ground storey is a
  band of 320 x 192 px, 5.00 m, that tiles in U.
- **Gutters:** the blocks start on the 16 px grid of mip 4 and carry 16 px of
  their own opposite edges on every side; beside each stand only its own
  house's elevations. `facade_atlas.py leaks` samples each block bilinearly at
  mips 2, 3 and 4 against the same brick tiled without end: the difference is
  0 at mips 2 and 3 in every variant and at most 3.5 % at a point, 0.6 % on
  average along an edge, at mip 4. No other brick reaches it.
- **Moire:** the block's courses stand on 5 px, so mips 2 to 4 beat against
  them. Measured on the blocks, the means of single rows span 6-16 % at mip 2
  and 3-6 % at mip 4, those of columns 9-12 and 5-9 %, bricks' own tones
  included; no lattice shows in the mip renders.
- **Layout:** the map is in `facade_atlas.py`'s docstring. `check_regions()`
  fails the bake on an overlap or a stray id. `atlas.pad()` fills the gutters
  last.
- **Painted elevations:** laid out from the finished maps and averaged down in
  linear light, so they keep the colour, roughness and lit level of the nearer
  tiers. The brick beside the boxes on `LOD3`'s stacks is painted at 0.45 of
  its level, for the shade between boxes 1.75 m deep.
- **Supersampling:** `atlas.SS` = 4 per axis.
- **Relief for the normal map:** brick joints as `brickwork.BRICK_FACE`, the
  ground storey's proud courses 22 mm, surrounds and sheet seams 20 mm, the
  door's frame 15 mm, the gaps between niche boards 15 mm and between balcony
  panels 12 mm deep, the pull handle 70 mm.
- **Weathering:** `scripts/weathering.py` at the moderate level on frames,
  bronze, timber, felt and slabs; the bricks carry noise on their block's
  period only.
- **Mip review:** `review_atlas_mips.py` level 2 on `LOD1` at 70 m, 3 on `LOD2`
  at 120 m and 4 on `LOD3` at 240 m, each against level 0. No leaks between
  bricks or at corners, slots and parapets. At level 4 the painted windows blur
  but stay, and the painted balconies merge.

## Glazing treatment

`glazing.rooms()` on the finished albedo: the validator measures
**sRGB 58 (linear 0.038)** in all four variants, 0.29-0.36x the trim round it.
Roughness 0.08, metallic 0. The balconies' own glass is a flat dark sRGB
(45, 50, 53) at roughness 0.12, outside the mask, with the rooms' windows drawn
behind it. Inside the Style Direction band, no departure.

## Variant list

Four, colour only, on the same geometry, ORM, normal map and mask. Each is a
trio of muted bricks from the viewer's left; frames, bronze, timber and sheet
are the same in all. The block is large, but it is drawn as three houses, so
three bricks are its architecture and not a colour scheme over one body.

| Variant | House a | House b | House c |
| --- | --- | --- | --- |
| `brown_red_sand` (default) | brown | red | sand |
| `red_trio` | dark red | red | pale red |
| `grey_white_brown` | grey | off-white | brown |
| `yellow_brown_grey` | yellow | brown | grey |

## Night lighting

- **Mask:** `lamellitalo_kolme_tiilta_emission.png`, shared by every tier and
  colour, in neutral grey by `glazing.night_rooms()`: every wall window, the
  ground storey's glazing, the loggias' units and the street doors' glass.
- **Balconies:** the rooms' windows seen through their glazing are lit at 0.60
  of the others' level, so the yard side is lit too; the balcony glass itself
  is black.
- **Level between tiers:** the frame's mean differs by at most 1.3/255 between
  neighbouring tiers in any view, and by 0.3 or less from the yard between
  `LOD2` and `LOD3`. On `LOD3` the slices of wall windows
  painted beside the boxes are at half their light, since the outer stacks
  carry one the building has not.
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

Traced in all four GLBs: one mesh, one material; base colour to the
`brown_red_sand` albedo, metallic-roughness and occlusion to the ORM, normal at
scale 1, emission bound with factor zero; every image an external `uri`.

Pivot: ground level, centre of `LOD0`'s plan bounds, for every tier. Front
faces `-Y` in Blender, `+Z` in the glTF frame.

The facts sidecar `export/lamellitalo_kolme_tiilta.model.json`:

- **footprint:** the walls' outline at ground level, the slots its notches;
- **storeys:** gross areas inside the outer walls: 708.84 m2 on the ground
  storey and 718.14 m2 on each of the six above. The ground
  storey's leaves out the three niches, the others' the loggia; the slots and
  the balconies are in none;
- **dwellings:** 54: three to a stair and storey, one behind each yard balcony,
  over six storeys;
- **doors:** `stair_a`, `stair_b` (main) and `stair_c`, entrances at x -21.60,
  0 and 21.60, facing `+Z`, floor 0.02 m, storey 0. Each threshold is on its
  own house's street wall, z 6.85, 6.60 and 6.85, at the niche's mouth; the
  leaf stands 1.50 m behind it.

Rebuild:

```bash
cd buildings/residential/lamellitalo_kolme_tiilta
python3 facade_atlas.py export                          # every PNG in export/
blender --background source.blend --python build.py     # tiers, GLBs, preview, variants, sidecar
```

The first `source.blend` comes from the same command without the file.

## Review status

Completed in this repository:

- `scripts/validate_asset.py`: 0 FAIL.
- `check_layout()` and `check_regions()` pass; `facade_atlas.py leaks` as above.
- Every solid of every exported tier closed, consistently wound and facing
  outward, measured on the reimported GLBs.
- The six views, aerials off two corners, eye views of both long sides, close
  views of an entrance, the balconies, a slot, the loggias and the roofs, with
  a 1.8 m figure.
- The LOD pairs above by day and night, the mip set, every colour at `LOD0`.
- Beside the older slab block of the same plan and the later one that also
  takes that plan: neither can be mistaken for it.

Pending, outside this repository:

- Consumer import, LOD switching and emission control.
- Consumer mip generation, compression and anisotropic filtering; the brick
  coursing and the painted elevations are the finest patterns.
- Performance in a representative scene.

## Tooling versions

- **Blender 5.3.1** (built 2026-12-13), headless. A known-good diagnostic, not a pin.
- **Blender MCP addon: not used.**
- **CPython 3.14.10 with numpy 2.5.5, scipy 1.18.1 and Pillow 13.0.0** for the bake.
