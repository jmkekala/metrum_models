# ravintola_brick_hip

## Style brief

A Finnish sit-down restaurant (*ravintola*) of about 1980, the kind built by a
main road or in a small centre: one storey of facing brick under a low hipped
roof of concrete tiles with deep, level eaves. The front right corner is cut
back under the same roof as a covered terrace with a deck, a planked timber rail
and tables. Big dining windows, a glazed entrance under a lit box sign, and the
kitchen's door, bins, cowls and extract housing at the rear. Not a chain and not
a drive-in: no mansard, no logo, no brewery marks. A generic composite of its
type and period.

## Category and secondary use

`commercial/`. No secondary use, no dwelling.

## Hero/landmark status

Ordinary building, no budget exception.

## Footprint

Walls **16.00 x 14.00 m**, less the terrace's 6.00 x 3.00 m corner. Plan bounds
of `LOD0` **17.20 x 15.56 m**, height 5.79 m (the housing's lid; the ridge is at
5.73 m). The eaves set the sides; the sign at the front and the wall ladder at
the rear reach equally far, 0.18 m past the eaves, so the pivot is the centre of
the walls.

## Story height

One storey. The soffit is level at 2.72 m, the roof's edge at 3.20 m; inside,
a ceiling of about 2.7 m. A single-storey building, so the 3.0-3.3 m band does
not apply to a repeat.

## Door leaf height

- **Entrance:** leaf 1.00 x 2.10 m beside a side light, a transom light over
  both up to 2.60 m; the opening is 1.80 m wide.
- **Terrace door:** glazed, 0.90 x 2.10 m, onto the deck.
- **Kitchen door:** steel, 1.00 x 2.10 m.

## Window sills

| Window | Size (m) | Sill | Head |
| --- | --- | ---: | ---: |
| Dining room, seven | 2.40 x 1.80 | 0.60 | 2.40 |
| Kitchen and toilets, four | 1.20 x 0.90 | 1.20 | 2.10 |

Heights over the ground, which is the floor. The panes on the terrace have the
same sills, 0.45 m over the deck.

## Eave overhang

0.60 m on all four sides, with a boarded soffit and a 0.48 m boarded fascia
under the gutter.

## Construction

- **Walls:** one closed ring round an L; it ends inside the roof.
- **Roof:** one hipped solid at 1:3 with a level underside, so the terrace's
  ceiling is its soffit and nothing is left between them. The ridge is 2.00 m
  long, front to back slopes 7.60 m of plan. Ridge and hip caps are prisms
  unioned on.
- **Terrace:** deck 0.15 m up, 6.00 x 3.00 m; two 0.18 m square posts; a rail
  1.00 m over the deck of four planks and a cap, with real gaps. The way onto
  the deck is the 1.25 m between the rail and the building's corner. Two tables
  with benches.
- **Entrance:** recessed 0.30 m, at grade, on a `door_floor.py` slab whose top
  is 0.02 m up; the kitchen door the same, recessed 0.12 m.
- **Sign:** a box 4.00 x 0.60 x 0.18 m on the fascia, over the door.
- **Kitchen plant on the rear slope:** an extract housing 1.00 x 1.00 m in plan,
  about 1.2 m over the tiles, and three round cowls.
- **Roof safety:** a wall ladder on the rear wall at x -4.5, a roof ladder and a
  walkway to the housing (`roof_safety.py`; the wall ladder lean, appended after
  the weld). It is under 8 m, so it has no cage. A two-bar snow guard runs
  along the street eave, over the entrance and the terrace.
- **Rainwater:** four downpipes (`downpipes.py`), one near each corner that has
  a wall.
- **Appended solids:** posts, rail, tables, sign, menu case, bins, ladder and
  snow guard are closed solids that touch nothing. `roof_safety.append(check=
  True)` fails the build if one does.

## Per-tier triangle counts

| Tier | Triangles | Ceiling |
| --- | ---: | ---: |
| `LOD0` | 2,220 | 12,000 |
| `LOD1` | 1,780 | 4,000 |
| `LOD2` | 946 | 1,500 |
| `LOD3` | 492 | 500 |

A small, plain volume: at `LOD0` most of the count is in the terrace's rail and
furniture, the recessed openings, the downpipes and the roof safety kit.

## LOD review

Review camera: perspective, 1920x1080, faces culled from behind. At the table's
35, 70 and 120 m, 50 degrees vertical FOV; and at 31, 69 and 138 m, 1.8, 4 and 8
times the 17.2 m length, where a consumer switching by screen size changes
tier, 75 degrees. Views front, oblique, back, rear and grazing at noon, under a
reversed sun and at night, and from a 1.7 m eye height face-on and at 35
degrees; on the final textures in the lightest colour (`white_brick`) and the
darkest (`brown_brick`).

| Switch | What changes |
| --- | --- |
| `LOD0` to `LOD1` | Ladder rungs, pipe bends and cowls thin. |
| `LOD1` to `LOD2` | Windows and the two smaller doors go flat; the benches lose their legs and the rail its short posts; downpipes become straight bars; the snow guard one bar. The entrance keeps its depth. |
| `LOD2` to `LOD3` | The entrance goes flat; the rail becomes a panel with its gaps painted; the tables, the hip caps, the roof ladder and the walkway go; the wall ladder keeps its rails. |

The terrace corner, posts, sign, menu case, housing, cowls, bins, downpipes and
snow guard stay on every tier.

Largest mean difference over a whole frame, of 255, in either colour:

| Switch | Distance, field of view | Day | Night |
| --- | --- | ---: | ---: |
| `LOD0` to `LOD1` | 35 m, 50 degrees; 31 m, 75 degrees | 0.3; 0.3 | 0.0; 0.0 |
| `LOD1` to `LOD2` | 70 m, 50 degrees; 69 m, 75 degrees | 0.5; 0.3 | 0.9; 0.6 |
| `LOD2` to `LOD3` | 120 m, 50 degrees; 138 m, 75 degrees | 0.5; 0.3 | 0.2; 0.1 |

The mean colour moves by 0.3 at most.

Visible limits: under a reversed sun at 120 m the hip caps' edge softens. At the
75 degree switches none of the differences stands out.

## Interior geometry

No buried partitions. The validator marks as hidden 196 triangles on `LOD0`
(8.8 %), 139 on `LOD1`, 55 on `LOD2` and a few on `LOD3`: the backs of the sign
and the menu case, 3 mm off what they hang on, the fascia and brick behind them,
the inner faces of the rail and the undersides of the tables. All are exterior
surface or closure faces, kept so each solid stays closed.

## Known simplifications

- Tile rolls and laps, the gutter, soffit and fascia boards, window frames,
  sills, door furniture, the housing's louvres and the deck's boards are in the
  textures.
- The menu case shows lines, not words.
- The bins stand open by the kitchen door; no screen.
- No terrace heaters, parasols, lamps, awnings or vent pipes.

## Texture set

One 1024 atlas. Seven PNGs, all 1024 x 1024: four albedos and one shared ORM,
normal map and emission mask.

- **Density:** 64 texels/m. **Deviations:** the tiles 40 texels/m up the slope,
  the deck 32, the sign's face 96 for its lettering.
- **Layout:** six bands that tile in U (wall, roof, fascia, gutter metal,
  soffit, rail), the entrance, doors, windows, deck, sign, housing and small
  parts above them; the map is in `facade_atlas.py`'s docstring.
  `check_regions()` and `check_bands()` fail the bake on an overlap or a stray
  id. `atlas.pad()` fills the gutters last.
- **Brick:** `scripts/brickwork.py`'s module in stretcher bond, V the height from
  the ground.
- **Lettering:** `scripts/lettering.py`, capitals 0.31 m high.
- **Supersampling:** `atlas.SS` = 4 per axis.
- **Relief for the normal map:** tile rolls 24 mm and laps 24 mm, brick faces
  6 mm with a 3 mm worn arris, sashes and door leaves 14 mm, sills 24 mm,
  louvres 20 mm.
- **Weathering:** `scripts/weathering.py` at the moderate level: splash and
  algae low on the brick, the sheltered courses under the eave, the roof band,
  runs on the fascia, windows, doors, bins, housing and slabs. Glass and the
  sign stay clean.
- **Mip review:** `review_atlas_mips.py` levels 2, 3 and 4 on `LOD1` to `LOD3`
  at 69 and 138 m, in the lightest and the darkest colour, front, oblique, rear
  and grazing. An earlier layout let white brick into the roof's edge and its
  neighbour patches into the hip caps at level 4; 12 rows of tile below the
  roof band, and each patch in its own 16 px cell, cured both. The sign's
  letters read to level 3 and blur into its face at level 4.

## Glazing treatment

`glazing.rooms()` on the finished albedo: the validator measures **sRGB 60
(linear 0.041)** in all four variants, 0.27x the trim round it. Roughness 0.05
to 0.10, median 0.08, metallic 0. Inside the Style Direction band, no departure.

## Variant list

Four, colour only, on the same geometry, ORM, normal map and mask:

| Variant | Brick | Roof | Trim |
| --- | --- | --- | --- |
| `yellow_brick` (default) | golden yellow | dark brown | brown |
| `red_brick` | red | dark grey | grey fascia, dark frames |
| `white_brick` | off-white sand-lime | brick red | red-brown |
| `brown_brick` | dark brown | near black | dark brown |

The terrace's timber and the soffit are stained pine in all four.

## Night lighting

- **Mask:** `ravintola_brick_hip_emission.png`, shared by every tier and colour:
  every window and glazed door, in neutral grey by `glazing.night_rooms()`, and
  the sign's face in its own warm white (sRGB 255, 228, 172), its letters dark.
  The sign is the 17,211 coloured pixels the validator reports.
- **Reference lit factor:** linear (1.0, 0.86, 0.66).
- **Default off:** `emissiveFactor [0, 0, 0]` on all four tiers, the
  `emissiveTexture` binding intact.
- **Control:** one factor per placed building, windows and sign together. The
  dining windows share two regions, so no window can be lit by itself.
- **`variants.png`:** four colours at `LOD0`, day above night at the reference
  factor, camera and exposure fixed. Light on the ground in the night row is the
  preview's bounce, simulated; spill is the consumer's.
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

The facts sidecar `export/ravintola_brick_hip.model.json`:

- **footprint:** the walls' L, without the terrace;
- **storeys:** one, 206.0 m2 gross at 0.00 m; no dwellings;
- **doors:** `main`, the entrance at x 0.60, z 7.00, facing `+Z`, floor 0.02 m;
  `terrace`, an entrance from the deck at x 2.00, z 5.40, facing `+X`, floor
  0.15 m; `kitchen`, a service door at x 1.40, z -7.00, facing `-Z`, floor
  0.02 m.

Rebuild:

```bash
cd buildings/commercial/ravintola_brick_hip
python3 facade_atlas.py export                          # every PNG in export/
blender --background source.blend --python build.py     # tiers, GLBs, preview, variants, sidecar
```

The first `source.blend` comes from the same command without the file.

## Review status

Completed in this repository:

- `scripts/validate_asset.py`: 0 FAIL. One WARN: `source.dirty`, the sidecar
  being written from an uncommitted tree.
- `check_layout()`, `check_regions()` and `check_bands()` pass.
- The six views, aerials off two corners, and eye views of the street side, the
  terrace, the entrance and the yard, with a 1.8 m figure.
- The LOD pairs above, day and night; every colour at `LOD0`; the mip stress
  set.
- After the first views the timber lost its orange, the snow guard was run along
  the whole street eave and the tables got their trestles; after the first LOD
  set the guard and the menu case were kept to `LOD3`.

Pending, outside this repository:

- Consumer import, LOD switching and emission control.
- Consumer mip generation, compression and anisotropic filtering; the tiles'
  laps and the brick bond are the finest patterns.
- Performance in a representative scene.

## Tooling versions

- **Blender 5.3.1** (hash `6dba84d904e6`, built 2026-12-13), headless. A
  known-good diagnostic, not a pin.
- **Blender MCP addon: not used.**
- **CPython 3.14.10 with numpy 2.5.5, scipy 1.18.1 and Pillow 13.0.0** for the
  bake.
