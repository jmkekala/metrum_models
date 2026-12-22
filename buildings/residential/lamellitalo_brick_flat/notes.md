# lamellitalo_brick_flat

## Style brief

A Finnish slab block (*lamellitalo*) of 1978-1984: three storeys of facing
brick on a low concrete plinth, under a flat felt roof with a deep dark sheet
edge. Eleven equal modules, one window a module and storey, and two stairs. On
the street side each stair is a full-height dark bay: a tall glazed strip in
stained boarding over a lobby one metre deep with a flat concrete canopy. On
the yard side every flat has a balcony recessed into the block behind a solid
front, in stacks of three. The gables are blank brick. As built: no glazed
balconies, no added insulation, no later canopies. A generic composite of its
type and period.

## Category and secondary use

`residential/`. 18 dwellings, three to a landing; no secondary use.

## Hero/landmark status

Ordinary building, no budget exception.

## Footprint

Walls **39.60 x 11.40 m**. Plan bounds of `LOD0` **40.68 x 12.45 m**, height
11.10 m (the wall ladder; the roof boxes reach 10.98 m and the roof's edge
10.10 m). The canopies, 0.90 m out, set the front; the roof's edge, 0.15 m out,
the rear and the -X end; the ladder's cage the +X end. So the walls' centre is
off the pivot, at x -0.39, z -0.375 in the exported frame.

## Story height

3.00 m: floors at 0.60, 3.60 and 6.60 m. Real blocks of the type are about
2.8 m; 3.00 keeps to the catalog's band.

## Door leaf height

- **Street doors:** two, leaf 1.00 x 2.10 m, a fixed light over it from 2.17 to
  2.47 m; the lobby is 2.40 m wide and 2.55 m high.
- **Balcony doors:** 18, 0.95 x 2.20 m, frame included. They are not in the
  sidecar.

## Window sills

Heights over the flat's floor, or over the ground where stated:

| Window | Size (m) | Sill | Head |
| --- | --- | ---: | ---: |
| Flats, street and yard | 1.80 x 1.35 | 0.90 | 2.25 |
| Beside the balcony doors | 1.50 x 1.35 | 0.85 | 2.20 |
| Stair strip, six lights | 1.20 x 6.12 | 3.20 over the ground | 9.32 |

The first floor is 0.60 m up, so the lowest sills are 1.50 m over the ground
outside, as such blocks have them.

## Eave overhang

0.15 m, under the 0.3-0.6 m default: the type has a flat roof whose sheet edge
only caps the wall. The edge is 0.45 m deep.

## Construction

- **Walls:** one closed ring, cut at 0.60, 3.569 and 6.538 m so the brick band
  can repeat every 38 courses without a seam. The upper cuts fall inside the
  balconies' slabs.
- **Modules:** 3.60 m each, the stairs in modules 3 and 9, on axes 10.80 m
  either side of the walls' centre. Yard modules, from either end: window,
  balcony, balcony, window, balcony, window, and mirrored.
- **Stair bays:** 2.40 m wide. The boarded strip is recessed 0.12 m and runs up
  to the roof slab; the lobby under it is 1.00 m deep, at grade, on a
  `door_floor.py` slab whose top is 0.02 m up. The leaf stands on the stair's
  axis. The canopy is 3.00 x 0.90 x 0.22 m, its underside at 2.58 m.
- **Balconies:** each stack is one recess, 3.30 m wide and 1.50 m deep, from the
  lowest slab into the roof slab; the roof is the top balcony's ceiling. Slabs
  0.20 m; fronts 1.00 m over the floor, 0.10 m thick, standing 0.08 m out of the
  brick and lapping it 0.05 m either side. Two neighbouring stacks have a
  0.30 m brick pier between them, and are mirrored.
- **Roof:** one slab, its felt 0.12 m under the capping, with inside drains, so
  there are no gutters or downpipes. Two sheet-clad boxes, 3.00 x 3.40 x 1.00 m,
  over the stairs, and ten vents.
- **Roof access:** a wall ladder on the +X gable, 1.10 m from the rear corner,
  with a safety cage from 2.5 m up: the lean kit of `roof_safety.py`, appended
  after the weld. A flat deck needs no more than that.

## Per-tier triangle counts

| Tier | Triangles | Ceiling |
| --- | ---: | ---: |
| `LOD0` | 2,712 | 12,000 |
| `LOD1` | 2,390 | 4,000 |
| `LOD2` | 1,448 | 1,500 |
| `LOD3` | 480 | 500 |

`LOD0` is about half of `lamellitalo_render_gable`'s: the brick openings have no
surrounds, the gables are blank, and there are no downpipes. Of `LOD1`,
the balconies' slabs and fronts take 618 triangles, the ladder and its cage 408
and the vents 192.

## LOD review

Review camera: perspective, 1920x1080, faces culled from behind. At the
table's 35, 70 and 120 m, 50 degrees vertical FOV; and at 70, 160 and 320 m,
about 1.8, 4 and 8 times the 40.7 m length, where a consumer switching by
screen size would change tier, 75 degrees. Views front, oblique, back, rear and
grazing, at noon, under a reversed sun and at night, on the final textures in
the lightest colour (`white_brick`) and the darkest (`brown_brick`).

| Switch | What changes |
| --- | --- |
| `LOD0` to `LOD1` | The ladder loses every other rung and hoop. |
| `LOD1` to `LOD2` | Windows and stair strips go flat; the ladder thins again; balconies and vents stand a hair clear of the building instead of joining it. The lobbies keep their depth. |
| `LOD2` to `LOD3` | The street wall becomes two painted quads, the yard wall painted pieces between the balcony stacks; the stacks stay recessed, with their floors painted on the back wall, and their fronts become wedges; the lobbies are painted; vents become small pyramids; the ladder keeps its rails and back strap. |

Largest mean difference over a whole frame, of 255, in either colour:

| Switch | Distance, field of view | Day | Night |
| --- | --- | ---: | ---: |
| `LOD0` to `LOD1` | 35 m, 50 degrees; 70 m, 75 degrees | 0.2; 0.1 | 0.0; 0.0 |
| `LOD1` to `LOD2` | 70 m, 50 degrees; 160 m, 75 degrees | 0.8; 0.4 | 1.5; 0.8 |
| `LOD2` to `LOD3` | 120 m, 50 degrees; 320 m, 75 degrees | 1.9; 0.5 | 3.5; 1.0 |

The mean colour moves by 0.6 at most by day and 1.4 at night.

Visible limits, all at `LOD2` to `LOD3` at 120 m: the lobbies lose their depth
under the canopies, the balconies' slabs their shaded undersides, and seen from
behind the vents turn from light to felt grey. At night lit windows differ in
level, since the painted walls give each window its own room. At 320 m none of
the day differences shows.

## Interior geometry

No buried partitions. The validator marks as hidden 101 triangles on
`LOD0`, 58 on `LOD1`, 194 on `LOD2` (13 %) and 35 on `LOD3`.

- On `LOD0` and `LOD1` they are the inner faces of the balconies' fronts and
  parts of the ladder: exterior surface.
- On `LOD2` and `LOD3` the balconies and vents, and on `LOD3` the canopies, are
  closed solids standing 3 mm clear of the building. The slabs' backs, ends and
  undersides near the wall, and the wall behind them, are hidden. Joined to
  the building, the balconies and vents put `LOD2` at 1,764 triangles, over its
  ceiling.

## Known simplifications

- The balconies' fronts are solid and their grooves painted.
- Brick, shutter joints, window frames, sills, door furniture, the bell plate,
  boarding and the roof's sheet and felt are in the textures.
- No roof drains, aerials, stair letters, house number or lobby lamps.
- `LOD3` leaves out the balconies' slabs and the lobbies' depth.

## Texture set

One 1024 atlas. Seven PNGs, all 1024 x 1024: four albedos and one shared ORM,
normal map and emission mask.

- **Density:** 64 texels/m. **Deviations:** the felt, 30 texels/m across the
  strips, and the last tier's painted walls, 20 texels/m.
- **Layout:** six bands that tile in U (plinth, brick, roof, roof edge, ribbed
  sheet, steel), with the stair strip, the entrance, three windows, two balcony
  back walls, a side wall, a balcony front, the painted walls, the entrance slab
  and flat patches above them; the map is in `facade_atlas.py`'s docstring.
  `check_regions()` and `check_bands()` fail the bake on an overlap or a stray
  id. `atlas.pad()` fills the gutters last.
- **Brick:** `scripts/brickwork.py`'s module in stretcher bond, wrapping in V
  every 38 courses (2.969 m): its last 18 rows fade into the rows below its
  first, in every channel, and 18 rows of gutter come from the other end.
- **Painted walls:** their plain brick colour is set per variant from the
  measured mean of the brick band, so the wall keeps its colour at the switch.
- **Supersampling:** `atlas.SS` = 4 per axis.
- **Relief for the normal map:** brick faces 6 mm with a 3 mm worn arris, boards
  10 mm, the balcony fronts' grooves 12 mm, frames 18 mm and sashes 12 mm,
  sills 22 mm, the roof edge's laps 10 and 26 mm, sheet ribs 22 mm.
- **Weathering:** `scripts/weathering.py` at the moderate level: soil and runs
  on the plinth, runs on the balcony fronts, roof edge, roof boxes and sills,
  tide marks on the felt. The brick takes noise only, since its band repeats up
  the wall.
- **Mip review:** `review_atlas_mips.py` levels 2 and 3 on `LOD0`, `LOD2` and
  `LOD3` at 70 and 120 m, in the lightest and the darkest colour, front,
  oblique, rear and grazing. Bands, frames and the dark bays hold. An earlier
  layout let the brick into the felt along the roof's middle at level 3; a
  13-row gutter of felt and a wider one beside the painted street wall cured
  it. Left at level 3 on `LOD3`: soft windows, and a faint line where the
  street wall's two halves meet, on the darkest brick. That level is two
  coarser than `LOD3` samples face-on at 120 m.

## Glazing treatment

`glazing.rooms()` on the finished albedo: the validator measures **sRGB 56
(linear 0.035)** in all four variants, 0.27-0.28x the trim round it. Roughness
0.08 (median), metallic 0. Inside the Style Direction band, no departure.

## Variant list

Four, colour only, on the same geometry, ORM, normal map and mask:

| Variant | Brick | Balcony fronts | Balcony back walls |
| --- | --- | --- | --- |
| `red_brick` (default) | red | white | grey-brown boards |
| `brown_brick` | dark brown | white | beige boards |
| `yellow_brick` | yellow | dark brown | pale boards |
| `white_brick` | off-white sand-lime | dark brown | pale boards |

Window frames, plinth, canopies, felt and the ladder keep their colours; the
boarding, the roof edge, the roof boxes and the doors' stain vary a little.

## Night lighting

- **Mask:** `lamellitalo_brick_flat_emission.png`, shared by every tier and
  colour: every window, the balcony doors, the stair strips and the entrances'
  glass, in neutral grey by `glazing.night_rooms()`. No other luminous regions.
- **Reference lit factor:** linear (1.0, 0.88, 0.72).
- **Default off:** `emissiveFactor [0, 0, 0]` on all four tiers, the
  `emissiveTexture` binding intact.
- **Control:** one factor per placed building. Windows share three regions, so
  no flat or stair can be lit by itself.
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

The facts sidecar `export/lamellitalo_brick_flat.model.json`:

- **footprint:** the walls, 39.60 x 11.40 m, balcony recesses and lobbies
  included;
- **storeys:** 416.94 m2 gross at 0.60 m and 421.74 m2 at 3.60 and 6.60 m: the
  walls' 451.44 m2 less the six balcony recesses and, on the first, the two
  lobbies; **dwellings** 18;
- **doors:** `stair_a` (main) and `stair_b`, entrances at x -11.19 and 10.41,
  z 5.325, facing `+Z`, floor 0.02 m. They open into a hall at grade, 0.58 m
  under the first storey, so their `storey` is `null`.

Rebuild:

```bash
cd buildings/residential/lamellitalo_brick_flat
python3 facade_atlas.py export                          # every PNG in export/
blender --background source.blend --python build.py     # tiers, GLBs, preview, variants, sidecar
```

The first `source.blend` comes from the same command without the file.

## Review status

Completed in this repository:

- `scripts/validate_asset.py`: 0 FAIL. One WARN: `source.dirty`, the sidecar
  being written from an uncommitted tree.
- `check_layout()`, `check_regions()` and `check_bands()` pass.
- The six views, aerials off two corners, and eye views of the street side,
  the yard side, an entrance, the balconies and the ladder's corner, with a
  1.8 m figure.
- The LOD pairs above, day and night; every colour at `LOD0` from both sides;
  the mip stress set.
- After the first views the felt's two halves, which the weld had merged into
  crooked laps, were separated; the pale line under the roof's edge was made
  dark; the red brick was darkened, the
  yellow and white muted. After the first LOD set `LOD3` was given its vents, and
  darker lobbies.

Pending, outside this repository:

- Consumer import, LOD switching and emission control.
- Consumer mip generation, compression and anisotropic filtering; the brick
  bond and the balcony fronts' grooves are the finest patterns.
- Performance in a representative scene.

## Tooling versions

- **Blender 5.3.1** (hash `6dba84d904e6`, built 2026-12-13), headless. A
  known-good diagnostic, not a pin.
- **Blender MCP addon: not used.**
- **CPython 3.14.10 with numpy 2.5.5, scipy 1.18.1 and Pillow 13.0.0** for the
  bake.
