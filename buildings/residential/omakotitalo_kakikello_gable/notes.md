# omakotitalo_kakikello_gable

## Style brief

A Finnish detached house (*omakotitalo*) of about 1978, of the kind called a
"cuckoo-clock" house. A ground storey of white sand-lime brick stands under a
45 degree tiled roof that is more than half the height. The gable faces the
street: its dark timber front, wider than the brick below it, stands out over
a full-width balcony on four posts, and the ridge leans out further than the
eaves, so the head of the gable lies in deep shadow. A front door in the
middle, one wide window on each side of it. A generic composite of its type
and period.

## Category and secondary use

`residential/`. One dwelling; no secondary use.

## Hero/landmark status

Ordinary building, no budget exception.

## Footprint

Brick walls **7.6 x 9.6 m**. Plan bounds of `LOD0` **8.98 x 12.70 m**, height
8.20 m (the chimney's top; the ridge is at 7.39 m). Outside the walls stand
the eaves (0.60 m), the balcony (1.50 m in front), the terrace (1.65 m) and the
roof's ends, whose ridge sets the bounds at front and rear, 2.10 and 1.00 m out
from the walls. On the west the wall ladder sets them, 0.18 m past the eave,
so the pivot is 0.09 m west of the walls' centre line.

## Story height

3.0 m: floors at 0.30 and 3.30 m. The upper floor is in the roof, 1.6 m or
more high over a strip 4.3 m wide along the ridge.

## Door leaf height

- **Front door:** 1.0 x 2.1 m, no fanlight.
- **Back door:** 0.9 x 2.1 m.
- **Balcony door:** 0.9 x 2.1 m, the left part of a 2.2 m set with a window
  over a boarded panel beside it.

## Window sills

Heights over the floor:

| Window | Size (m) | Sill | Head |
| --- | --- | ---: | ---: |
| Two at the front | 2.4 x 1.5 | 0.65 | 2.15 |
| Four at the sides | 1.4 x 1.3 | 0.85 | 2.15 |
| Rear, ground floor | 1.8 x 1.2 | 0.90 | 2.10 |
| Rear, upper floor | 1.8 x 1.2 | 0.90 | 2.10 |
| Bathroom, east side | 0.9 x 0.6 | 1.55 | 2.15 |

The bathroom's sill is over the 1.4 m limit on purpose, as such windows are;
its head lines up with the others'.

## Eave overhang

0.60 m at the eaves and at the rear rake's foot. The roof's ends are prowed:
the ridge reaches 0.40 m further than the eaves, so the rear rake is 1.00 m out
at the ridge, more than the 0.3-0.6 m default. The front end covers the
balcony, 0.20 m past its face at the eaves and 0.60 m at the ridge. Both are
marks of the type: the long roof shades the gable.

## Construction

- **Solids:** the brick body, the roof as one chevron slab, the balcony's deck
  and boarded front, the tie beam under the ridge, the boarded rear gable
  (0.16 m proud of the brick), four posts, terrace, steps, chimney, vent pipe,
  downpipes and roof kit, joined by `asset_build.union()` with
  `snap=asset_build.SNAP`. The walls run into the slab and the union trims them
  to the soffit; coplanar splits are dissolved at UV seams' limits afterwards.
- **Roof:** 45 degrees, the slab 0.34 m thick measured upright. Its last 0.07 m
  at each end is the barge board, hanging 0.10 m under the soffit.
- **Walls:** brick to the timber, with the front door and the side windows in
  strips of upright boarding. On the front the brick changes to boards at
  3.12 m, behind the balcony's deck, out of sight.
- **Terrace and steps:** the terrace is 0.15 m high, with one step at the front
  door; the back door has a landing and a tread. Two risers each, so no
  handrail. Every door stands on its landing or deck, so none needs a floor
  slab at grade.
- **Chimney:** 0.6 x 0.8 m on the west slope beside the ridge, 0.81 m over it,
  open at the top round a flue 1.0 m deep.
- **Rainwater:** one downpipe an eave, the east one at the street corner, the
  west one at the rear corner.
- **Roof kit:** a wall ladder on the west eave wall's rear half, about 4 m
  high and so without a cage, and a roof ladder that ends at the chimney's foot.
  It serves the chimney directly, so there is no walkway.
- **Tiers:** all from the same tables in `build.py`; every number the atlas
  shares is in `facade_atlas.py`.

## Per-tier triangle counts

| Tier | Triangles | Ceiling |
| --- | ---: | ---: |
| `LOD0` | 1,768 | 12,000 |
| `LOD1` | 1,324 | 4,000 |
| `LOD2` | 836 | 1,500 |
| `LOD3` | 498 | 500 |

On `LOD0` the roof kit takes 844 before the union and the downpipes 152; the
house itself about 770. The count is lower than other detached houses' because
the massing is one box under one roof with no dormers or quoins, and the
railing is painted on its board front.

## LOD review

Review camera: perspective, 1920x1080. At the table's switches, 35, 70 and
120 m, 50 degrees vertical FOV, views front, oblique and rear, noon and
reversed sun. At 23, 51 and 102 m, 1.8, 4 and 8 times the 12.70 m length, where
a consumer switching by screen size would change tier, 75 degrees: front,
oblique, rear and the ladder side, and again from an eye 1.7 m up.

| Switch | What changes |
| --- | --- |
| `LOD0` to `LOD1` | The casings go flush with the wall, the openings stay recessed; the ladders lose every other rung, the pipes go from 8 sides to 4. |
| `LOD1` to `LOD2` | The ladders keep every fourth rung and lose their brackets, the pipes run straight, without swan-neck or shoe. |
| `LOD2` to `LOD3` | The openings go flat, the barge boards no longer hang under the soffit, the front door's step goes, the wall ladder keeps its two rails and the roof ladder goes, the pipes have 3 sides. |

Pixels changed by more than 12/255 between the pair, of 2.07 million, least to
most over the views:

| Switch | Table's distance, 50 degrees | Screen-size distance, 75 degrees | Eye level, 75 degrees |
| --- | ---: | ---: | ---: |
| `LOD0`/`LOD1` | 48-1,041 | 197-1,136 | 128-568 |
| `LOD1`/`LOD2` | 15-74 | 7-129 | 28-52 |
| `LOD2`/`LOD3` | 86-213 | 25-60 | 49-76 |

- The largest change is the roof ladder's rungs thinning on the west slope at
  23 m, and the shadows in the reveals. No part of the house vanishes.
- The posts, balcony, tie beam, chimney, vent pipe and back steps are on every
  tier. An earlier `LOD3` without the vent pipe and the back steps lost them
  visibly at 102 m, so they were put back.
- `red` has the strongest contrast, white trim on red boards: 211 pixels
  changed at 102 m oblique between `LOD2` and `LOD3`.
- Night, `LOD2`/`LOD3` at 102 m: 90 pixels at the front, 192 at the rear.

## Interior geometry

No buried partitions; one closed shell on every tier, and on `LOD3` the wall
ladder's two rails as closed solids of their own. The validator marks 70 of
1,768 triangles hidden on `LOD0`, 54 on `LOD1`, 21 on `LOD2` and 10 on `LOD3`,
about 7 m2 of them vertical. The large ones are the balcony front's inner face
and the soffit's low corners behind it: exterior surface, seen only from the
balcony, and kept to close the shell.

## Known simplifications

- The railing is a solid boarded front: its gaps and stanchions are painted,
  as a see-through one would need alpha.
- Brick, boards, tiles, casings, sashes, gutters, the barge boards' laps and
  the door handles are in the textures.
- No lamps, house number, letter box or television aerial.
- The balcony is open to the roof on both sides; its floor is boards without
  a drain.
- The brick's courses meet at the corners but its bond does not turn them.

## Texture set

One 1024 atlas. Seven PNGs, all 1024 x 1024: four albedos and one shared ORM,
normal map and emission mask.

- **Density:** 64 texels/m. **Deviations:** upright boarding is true across the
  boards and stretched along them, 14-19 texels/m, and the soffit's boards
  1.3 texels/m along theirs, since nothing changes that way.
- **Layout:** eight bands that tile in U (plinth, brick, upright boards,
  balcony front, roof, eave, soffit, barge board), openings and flat patches
  above them; the map is in `facade_atlas.py`'s docstring. `check_regions()`
  and `check_bands()` fail the bake on an overlap or a wrong size.
  `atlas.pad()` fills the gutters last.
- **Brick:** `scripts/brickwork.py`, 38 courses from the plinth.
- **Roof:** concrete tiles, 0.25 m wide, 18 courses and a ridge tile.
- **Supersampling:** `atlas.SS` = 4 per axis.
- **Relief for the normal map:** boards 22 mm, tile rolls 30 mm and laps 22 mm,
  casings 20 mm, sills 35 mm, sashes 12 mm, the gutter 70 mm, barge boards 22
  and 44 mm.
- **Weathering:** `scripts/weathering.py` at the moderate level: splash on the
  plinth and the brick's foot (that band's V is height from the ground), the
  roof band, runs under the gutter, windows and doors.
- **Mip review:** `review_atlas_mips.py` level 3 on `LOD2` and level 4 on
  `LOD3`, both at 60 m: brick, boards, roof and trim keep their colours, with
  no leaks at the eaves or the casings. At level 4 the railing's gaps blur into
  the boards.

## Glazing treatment

`glazing.rooms()` on the finished albedo: the validator measures **sRGB 56
(linear 0.036)** in all four variants, 0.27-0.28x the trim round it. Roughness
0.09 (median), metallic 0. Inside the Style Direction band, no departure.

## Variant list

Four, colour only, on the same geometry, ORM, normal map and mask:

| Variant | Boards | Brick | Roof | Trim and frames |
| --- | --- | --- | --- | --- |
| `dark_brown` (default) | dark brown | white sand-lime | dark brown | darker brown |
| `brown` | mid brown | yellow | brown | dark brown |
| `red` | red-ochre paint | white | dark grey | white |
| `ochre` | golden stain | white | black | dark brown |

## Night lighting

- **Mask:** `omakotitalo_kakikello_gable_emission.png`, shared by every tier
  and colour: every window and the doors' lights, in neutral grey by
  `glazing.night_rooms()`. No other luminous regions.
- **Reference lit factor:** linear (1.0, 0.88, 0.72).
- **Default off:** `emissiveFactor [0, 0, 0]` on all four tiers, the
  `emissiveTexture` binding intact.
- **Control:** one factor per placed building. The side windows share one
  region, and so do the two rear ones, so no window can be lit by itself.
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

The facts sidecar `export/omakotitalo_kakikello_gable.model.json`:

- **footprint:** the brick walls, 7.6 x 9.6 m;
- **storeys:** 72.96 m2 at 0.30 m and 41.28 m2 at 3.30 m, the upper one counted
  where the soffit is 1.6 m or more over the floor; **dwellings** 1;
- **doors:** `front` (entrance, main) at (0.09, 4.25) facing `+Z`, floor
  0.30 m; `back` (service) at (2.09, -5.35) facing `-Z`, floor 0.30 m;
  `balcony` at (-0.56, 4.25) facing `+Z`, floor 3.30 m.

Rebuild:

```bash
cd buildings/residential/omakotitalo_kakikello_gable
python3 facade_atlas.py export                          # every PNG in export/
blender --background source.blend --python build.py     # tiers, GLBs, preview, variants, sidecar
```

The first `source.blend` comes from the same command without the file.

## Review status

Completed in this repository:

- `scripts/validate_asset.py`: 0 FAIL. One WARN: `source.dirty`, the sidecar
  being written from an uncommitted tree.
- `check_layout()`, `check_regions()` and `check_bands()` pass.
- The six views, aerials off two corners, eye views at the front, the rear and
  the entrance, with a 1.8 m figure.
- The LOD pairs above; faces culled from behind on `LOD0` and `LOD3`; night on
  `LOD0`, `LOD2` and `LOD3`; every colour at `LOD0`; the mip stress set.
- After the first views the barge boards were made to hang under the soffit,
  for a shadow line round the gable, and the chimney was made slimmer with a
  dark crown; later the yellow brick and the golden boards were muted.

Pending, outside this repository:

- Consumer import, LOD switching and emission control.
- Consumer mip generation, compression and anisotropic filtering; the roof
  tiles and the railing's gaps are the finest patterns.
- Performance in a representative scene.

## Tooling versions

- **Blender 5.3.1** (hash `6dba84d904e6`, built 2026-12-13), headless. A
  known-good diagnostic, not a pin.
- **Blender MCP addon: not used.**
- **CPython 3.14.10 with numpy 2.5.5, scipy 1.18.1 and Pillow 13.0.0** for the
  bake.
