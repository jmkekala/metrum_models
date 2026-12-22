# rivitalo_porrastettu_tiili

## Style brief

A Finnish terrace of the 1990s: six two-storey dwellings in three pairs, the
middle pair standing half a metre further out and 0.3 m taller, so that three
separate gable roofs step along the row. Light facing brick with one darker
stripe between the storeys, a white boarded band under the eaves that widens
into white gables, white windows with glazing bars, a coloured roof of
tile-profiled sheet, and at every front door a small canopy in the door's
colour on two slim props. Each dwelling has a deck, a pergola and board
screens on the yard side.

## Category and secondary use

`residential/`; six dwellings, no secondary use. The catalog's other two-storey
terrace is a boarded row of the 1970s under one roof; this one differs in era,
material, roof form and entrances.

## Hero/landmark status

None. Ordinary budgets, one 1024 atlas.

## Footprint

- **Walls:** 36.0 m along the street; the outer pairs 9.0 m deep and the
  middle one 10.0 m, stepping 0.52 m on the street side and 0.48 m on the
  yard side. 336 m2 in plan.
- **Plan bounds:** 36.70 x 13.54 m, 9.45 m high: the rakes set the width, the
  middle pair's canopies the street side, the yard screens the yard side, and
  the two sides are equal about the pivot.
- The walls' middle lies 0.77 m on the street side of the pivot.

`check_layout()` holds the plan inside 36.78 x 15.125 m and every front door
within 0.3 m of the door line of the plots the row is made for:

| Front doors | Exported x | Exported z | Off its mark in x / z |
| --- | --- | --- | --- |
| 1, 2, 5, 6 | -14.61, -8.61, 9.39, 15.39 | 5.25 | 0.00 / -0.26 m |
| 3, 4 | -2.61, 3.39 | 5.77 | 0.00 / +0.26 m |

## Story height

3.0 m, floors at 0.30 m and 3.30 m on every pair. The soffit meets the wall at
5.9 m on the outer pairs and 6.2 m on the middle one, 2.6 m or more over the
upper floor.

## Door leaf height

2.10 m, front and yard, 1.0 m wide. The front door has a glazed side light in
the same casing and no transom.

## Window sills

- **Street, ground storey:** 1.2 x 1.3 m, sill 0.90 m over the floor, head
  2.20 m.
- **Upper storey, all round:** 1.2 x 1.3 m (gables 0.9 x 1.3 m), sill 0.82 m,
  head 2.12 m.
- **Yard, ground storey:** 1.8 x 1.4 m, sill 0.70 m, head 2.10 m, level with
  the yard door's.

Each gable has one window a storey.

## Eave overhang

0.45 m at the eaves and 0.35 m at the rakes, with soffit and fascia; the
soffit falls with the slope.

## Construction

Three closed wall prisms, three chevron roof slabs, chimneys and small solids,
joined by the exact boolean with `snap=asset_build.SNAP`. Every tier comes from
the same parameters in `build.py` and `facade_atlas.py`.

### The stepped joins

The outer pairs' walls and roofs run 0.10 m into the middle pair, so the union
leaves neither a double wall nor a slit. A lower roof dies into the middle
pair's end wall, whose rake passes over it with 0.10 m or more between
(checked), and a sheet upstand covers the joint on `LOD0` and `LOD1`. The
middle pair's end wall shows its boards above the lower roof.

### Roofs

1:2.5 in tile-profiled sheet, ridges at 7.95 m on the outer pairs and 8.45 m on
the middle one. Barge boards hang 0.08 m under the soffit on `LOD0` and `LOD1`.
Three brick chimneys on the party lines, just behind the ridge, 1.0 m over it,
open round a flue 0.95 m deep on every tier.

### Entrances

A landing 0.28 m high with two risers, the door's sill 0.02 m over it; no
handrail is asked for below three risers. The canopy is 1.7 x 1.0 m, falling
0.2 m outward from 2.92 m, on two 70 mm props standing on the landing. Snow
guards stand on the roof above each door.

### Yard side

For each dwelling a deck 4.2 x 2.0 m at 0.28 m with one step at the door, and a
pergola of two posts, a beam and eight rafters. Seven board screens, 1.8 m high
and opaque, stand on the party lines and at both ends.

### Roof safety and rainwater

`scripts/roof_safety.py`: a wall ladder on the middle pair's yard wall beside
the party line, under 8 m and so without a cage; a roof ladder; and walkways
just below the chimneys on all three roofs. They take the gutters' white; the
snow guards take the roof's colour. The wall ladder is the lean one, separate
from the walls. Six downpipes, one an eave of each pair (`scripts/downpipes.py`).

### Separate solids

Props and pergolas on every tier, and from `LOD2` also canopies, landings,
decks and screens, are closed solids that touch nothing (3 mm clear), added
after the union by `roof_safety.append(check=True)`.

## Per-tier triangle counts

| Tier | Triangles | Ceiling |
| --- | ---: | ---: |
| `LOD0` | 5,388 | 12,000 |
| `LOD1` | 3,438 | 4,000 |
| `LOD2` | 1,374 | 1,500 |
| `LOD3` | 494 | 500 |

- `LOD0`: 48 recessed openings with their casings are the largest share, then
  the roof kit (about 1,500), the pergolas (792), the downpipes (486) and the
  snow guards (288).
- `LOD1`: openings recessed at their casings' outer edge, simpler pipes, kit
  and guards.
- `LOD2`: the street and yard walls are one painted quad a dwelling; gable
  windows flush; posts and rafters three-sided, four rafters a pergola; guards
  one bar; no flashing, deck steps or chimney crowns.
- `LOD3`: no landings, props, pergola posts, rafters, ladders or snow guards.
  Canopies are wedges, screens three-sided, and decks, pergola beams and
  walkways nearly flat tetrahedra of four triangles.

Every tier keeps `LOD0`'s plan bounds and pivot, the chimneys, the canopies in
the doors' colour and the white gables.

## LOD review

Perspective, 1920 x 1080, `scripts/review_asset.py`; front, oblique, rear,
grazing and aerial views.

| Pair | 50 degrees | 75 degrees (1.8, 4 and 8 times 36.7 m) |
| --- | --- | --- |
| `LOD0`-`LOD1` | 35 m | 66 m |
| `LOD1`-`LOD2` | 70 m | 147 m |
| `LOD2`-`LOD3` | 120 m | 294 m |

- 50 degrees under noon and dusk light, 75 degrees under noon light.
- **Pixels that change by more than 40 levels of 255, at 75 degrees:** at most
  257 at `LOD0`-`LOD1`, 82 at `LOD1`-`LOD2` and none at `LOD2`-`LOD3`.
- **At the table's distances** the casings go flat at 35 m and the reveals'
  shadows go at 70 m, both visible side by side. At 120 m the landings, the
  roof ladder and the snow guards go.
- `LOD3` keeps each pergola as its beam: a slab with painted rafters hid the
  yard windows and read as a dark roof at 120 m.
- No distance override.

## Interior geometry

- No face lies inside the joins between the pairs (checked by position on
  `LOD0`).
- The hidden-surface test names 2.0-10.6 % of the triangles: small faces under
  the middle pair's rakes, and on `LOD2` the backs of the landings and decks
  3 mm off the walls and the walls behind them. Those are kept, as joining them
  cuts the walls and costs more.
- The solids' undersides on the ground are kept as closure.

## Known simplifications

- Glazing bars, casings' mouldings, the sheet's profile, the gutters, the brick
  stripe and the boards are textured.
- The canopies have no brackets or gutters, the decks no joists.
- Each pair's roof sheet is one drawing; the outer pairs' shorter slope takes
  the same rows, 9 % denser.
- Doors and windows of a kind share one region, so all six entrances are alike.
- No house numbers, letter boxes or lamps.

## Texture set

One 1024 atlas. Seven PNGs, all 1024 x 1024: four albedos and one shared ORM,
normal map and emission mask.

- **Density:** 64 texels/m. **Deviations:** the painted bays of `LOD2` and
  `LOD3` are 32 texels/m; the gables' upright boards, the soffit and the deck
  are true across their boards and stretched along them, since nothing changes
  that way.
- **Layout:** the wall and the roof are sheets one pair long, not tiling bands,
  so a wall's V is its height from the ground; beside them the openings and the
  two bays; above them the fascia, barge, soffit and gable strips, which tile
  in U; then the screen, canopy, deck and flat patches. `check_regions()` and
  `check_bands()` fail the bake on an overlap or a wrong size. `atlas.pad()`
  fills the gutters last.
- **Bays:** the street and yard elevations of one dwelling, composed from the
  finished maps at half density, so the far tiers show the near ones' own
  pixels.
- **Brick:** `scripts/brickwork.py`, 67 courses from the ground to the white
  band; the stripe is courses 37 and 38. Pale joints close to the brick's tone.
- **Supersampling:** `atlas.SS` = 4 per axis.
- **Relief for the normal map:** tile rolls 22 mm and steps 14 mm, boards 5 mm,
  casings 20 mm, sills 35 mm, sashes 12 mm, glazing bars 8 mm, the gutter's
  radius 60 mm, canopy seams 22 mm, brick arrises 2 mm.
- **Weathering:** `scripts/weathering.py` at the moderate level: the plinth,
  splash at the brick's foot, runs under the band, the roof, windows, doors,
  the screens' feet and the decks.
- **Mip review:** `review_atlas_mips.py` level 2 on `LOD2` and `LOD3` and level
  3 on `LOD3`, at 120 m: roof, brick, gables, canopies and doors keep their
  colours, with no leaks at the eaves or round the bays.

## Glazing treatment

`glazing.rooms()` on the finished albedo: the validator measures **sRGB 58
(linear 0.039)** in all four variants, 0.28x the trim round it. Roughness 0.08,
metallic 0. Inside the Style Direction band, no departure.

## Variant list

Four, colour only, on the same geometry, ORM, normal map and mask. Boards,
frames, gutters and pipes are white in all of them:

| Variant | Brick | Roof | Doors and canopies |
| --- | --- | --- | --- |
| `yellow_brick` (default) | light yellow | muted red | muted red |
| `white_brick` | white | brown | grey blue |
| `red_brick` | red | dark grey | grey green |
| `sand_brick` | sand | muted green | dark green |

The red-brick one alone has a dark roof; its white frames and boards keep it in
the era.

## Night lighting

- **Mask:** `rivitalo_porrastettu_tiili_emission.png`, shared by every tier and
  colour: every window, the doors' lights and the side lights, in neutral grey
  by `glazing.night_rooms()`. No other luminous regions.
- **Reference lit factor:** linear (1.0, 0.88, 0.72).
- **Default off:** `emissiveFactor [0, 0, 0]` on all four tiers, the
  `emissiveTexture` binding intact.
- **Control:** one factor per placed building. All six dwellings share their
  regions, so no window or dwelling can be lit by itself.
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

The facts sidecar `export/rivitalo_porrastettu_tiili.model.json`:

- **footprint:** the three pairs' brick walls, a stepped outline of 12 points;
- **storeys:** 336 m2 at 0.30 m and at 3.30 m; **dwellings** 6;
- **doors:** `unit_1` to `unit_6` (entrance) facing `+Z`, `unit_4` the main one
  at (3.39, 5.77); `unit_1_yard` to `unit_6_yard` (service) facing `-Z` at z
  -3.75 on the outer pairs and -4.23 on the middle one. All floors 0.30 m.

Rebuild:

```bash
cd buildings/residential/rivitalo_porrastettu_tiili
python3 facade_atlas.py export                          # every PNG in export/
blender --background source.blend --python build.py     # tiers, GLBs, preview, variants, sidecar
```

The first `source.blend` comes from the same command without the file.

## Review status

Completed in this repository:

- `scripts/validate_asset.py`: 0 FAIL, 0 WARN.
- `check_layout()`, `check_regions()` and `check_bands()` pass; every solid on
  every exported tier is closed and faces outward (signed volume).
- The six views, aerials off two corners, eye views at the street, the yard,
  an entrance and a join, with a 1.8 m figure.
- The LOD pairs above; faces culled from behind on every tier; night on
  every tier from the front; every colour at `LOD0`; the mip stress set.
- Beside the catalog's other two-storey terrace at the same scale, from a
  raised street corner, from eye level and from the yard.
- After the first views the canopies' red and the red-brick variant were
  muted, and the walkways were kept on `LOD3`.

Pending, outside this repository:

- Consumer import, LOD switching and emission control.
- Consumer mip generation, compression and anisotropic filtering; the glazing
  bars and the brick joints are the finest patterns.
- Performance in a representative scene.

## Tooling versions

- **Blender 5.3.1** (hash `6dba84d904e6`, built 2026-12-13), headless. A
  known-good diagnostic, not a pin.
- **Blender MCP addon: not used.**
- **CPython 3.14.10 with numpy 2.5.5, scipy 1.18.1 and Pillow 13.0.0** for the
  bake.
