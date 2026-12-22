# rivitalo_kuisti_lauta

## Style brief

A Finnish terrace of about 1990: four timber dwellings of one and a half
storeys under one steep, coloured roof. Every front door stands in the gable of
its own small porch, and a gabled dormer sits over each porch, so the street
side reads as four small houses in a row. Upright boards with cover battens,
white corner boards, casings and glazing bars, a canted bay window beside each
porch, brick chimneys. The yard side is plainer: a wide shed-roofed dormer, a
glazed door on a terrace, a store and a board screen for each dwelling.

## Category and secondary use

`residential/`; four dwellings, no secondary use. The catalog's other terraces
have two full storeys under low roofs; this one has its upper floor in the
roof, and is boarded.

## Hero/landmark status

None. Ordinary budgets, one 1024 atlas.

## Footprint

- **Walls:** 30.0 x 9.4 m, four bays of 7.5 m. Each porch adds 2.6 x 1.42 m on
  the street side and each store 1.6 x 1.8 m on the yard side.
- **Plan bounds:** 30.90 x 15.14 m, 8.82 m high. The rakes set the width, the
  porch rakes and steps the street side (both 7.57 m out), the screens the
  yard side, also 7.57 m.
- The main walls' middle lies 1.00 m on the street side of the pivot.

`check_layout()` holds the plan inside 31.38 x 15.44 m and every front door
within 0.3 m of the door line of the plots the row is made for:

| Front doors | Exported x | Exported z | Off its mark in x / z |
| --- | --- | --- | --- |
| 1 to 4 | -11.16, -3.66, 3.84, 11.34 | 7.12 | 0.00 / 0.00 m |

## Story height

3.0 m, floors at 0.30 m and 3.30 m. The upper floor is under the roof: the
soffit meets the eave walls at 3.90 m, 0.60 m over it. Its stated area,
225.3 m2, counts only where the underside is 1.6 m or more over the floor, the
dormers included. The main ridge is at 7.82 m, the porches' at 4.20 m and the
street dormers' at 6.69 m.

## Door leaf height

2.10 m, front and yard, 1.0 m wide; the stores' 2.00 x 0.9 m. No transoms.

## Window sills

Heights over the floor of their own storey:

| Window | Size | Sill | Head |
| --- | --- | --- | --- |
| Street, and both gable storeys | 1.2 x 1.3 m | 0.80 m | 2.10 m |
| Bay window | front 0.82, sides 0.38 x 1.4 m | 0.70 m | 2.10 m |
| Yard | 1.8 x 1.4 m | 0.70 m | 2.10 m |
| Street dormer | 1.4 x 1.2 m | 1.25 m | 2.45 m |
| Yard dormer | 2.0 x 1.1 m | 1.25 m | 2.35 m |

The dormers' sills are high because they must clear the roof below; on the
street side also the porch's ridge, by 0.27 m to the casing's foot. Each gable
has one window a storey.

## Eave overhang

0.50 m at the main eaves and 0.45 m at the rakes, with soffit and fascia. The
porch roofs reach 0.45 m past their gables and 0.22 m past their sides; the
dormers' 0.28 and 0.22 m, the yard dormers' 0.25 and 0.18 m: small roofs with
overhangs in proportion.

## Construction

A closed wall prism, a chevron roof slab at 38 degrees, and the porches,
dormers, chimneys and small solids, joined by the exact boolean with
`snap=asset_build.SNAP`. Every tier comes from the same parameters in
`build.py` and `facade_atlas.py`.

### Porch, dormer and roof

- The porch roof runs back into the main one and meets it in two valleys. Its
  ridge ends 0.06 m behind the street wall; the dormer's face stands 0.35 m
  behind that wall. A strip of the main roof with a snow guard therefore lies
  between them, and the two read as separate forms.
- The dormers' walls and roofs all end inside the main roof. `check_layout()`
  holds the walls to it: walls that stop short leave a sealed pocket, or a slot
  under the overhang, which the topology checks pass.
- The yard dormers have shed roofs, 0.20 in slope.

### Doors and floors

- Every threshold is at 0.30 m: the front doors over one 0.15 m step, the yard
  and store doors at the terrace, whose top is at 0.28 m with a 0.14 m step
  before it. One riser needs no handrail.
- The stores stand against the yard wall beside the screens, each door facing
  its own terrace.

### Rainwater and roof safety

- **Downpipes:** five in front, at the party lines and the ends, since the
  porches cut the eave; four behind.
- **Kit:** a wall ladder and a roof ladder on the yard eave between the two
  middle dormers, and one walkway under the ridge that serves both chimneys.
  The ladder's brackets are placed by hand, the top one clear of the steep
  soffit.
- **Snow guards** over the four entrances (`roof_safety.snow_guards()`), 3.7 m
  long. They sample the roof's own colour.

## Per-tier triangle counts

| Tier | Triangles | Ceiling |
| --- | ---: | ---: |
| `LOD0` | 4,402 | 12,000 |
| `LOD1` | 3,036 | 4,000 |
| `LOD2` | 1,234 | 1,500 |
| `LOD3` | 490 | 500 |

- **`LOD0`:** recessed openings with raised casings, the bay windows, the
  downpipes and the roof kit take most of it.
- **`LOD1`:** the bay windows' casings go flat, pipes and kit are thinned.
- **`LOD2`:** openings are painted, each bay window is one solid, the pipes are
  three-sided, the ladders keep every fourth rung.
- **`LOD3`:** see below. The bay windows, steps, pipes, ladders and snow guards
  go; the walkway stays as a plank.

### The last tier's porches and dormers

Each is one solid, walls and roof together. The walls lean out from their foot
to the eaves, 0.22 m at the sides, so the roof keeps its full outline without a
slab of its own. Their faces sample sheets of their own, drawn out to the
eaves.

## LOD review

Perspective, 1920 x 1080, `scripts/review_asset.py`; front, oblique and rear
views, and an aerial for the last pair.

| Pair | 50 degrees | 75 degrees (1.8, 4 and 8 times 30.9 m) |
| --- | --- | --- |
| `LOD0`-`LOD1` | 35 m | 56 m |
| `LOD1`-`LOD2` | 70 m | 124 m |
| `LOD2`-`LOD3` | 120 m | 247 m |

- 50 degrees under noon and dusk light, 75 degrees under noon light.
- **Pixels that change by more than 40 levels of 255, at 75 degrees:** at most
  23 at `LOD0`-`LOD1`, 34 at `LOD1`-`LOD2` and 80 at `LOD2`-`LOD3`.
- **At the table's distances:** at most 1,209, 1,232 and 2,075. The reveals'
  shadows go at 70 m. At 120 m the porch gables lose the shadow under their
  rakes and their sides are seen to lean, by about 2 px; the bay windows go
  flat, and the steps and the roof ladder go.
- `LOD2` and `LOD3` were also compared with `LOD0` at 120 m, from the front and
  oblique.
- No distance override.

## Interior geometry

- No sealed pockets or doubled solids: the winding number just outside every
  face is zero on all four tiers, but for slivers with no measurable area.
- The hidden-surface test names 1.6-7.3 % of the triangles. On `LOD0` and
  `LOD1` they are the feet of the snow guards and the clips of the pipes. On
  `LOD2` they are the backs of the bay windows, stores and terraces 3 mm off
  the walls, and the walls behind them; on `LOD3` the stores'. Those are kept,
  as joining them cuts the walls and costs more.
- The solids' undersides on the ground are kept as closure.

## Known simplifications

- Battens, glazing bars, casings' mouldings, the sheet's profile and the
  gutters are textured.
- The porches and dormers have no gutters or pipes of their own, the terraces
  no joists.
- Doors and windows of a kind share one region, so the four dwellings are
  alike.
- The screens are opaque boards on both sides, without posts.
- No house numbers, letter boxes or lamps.

## Texture set

One 1024 atlas. Seven PNGs, all 1024 x 1024: four albedos and one shared ORM,
normal map and emission mask.

- **Density:** 64 texels/m. **Deviations:** the painted elevations of `LOD2`
  and `LOD3` and the last tier's porch and dormer faces are 32 texels/m; the
  gables' boards are stretched along their length, where nothing changes.
- **Layout:** the wall is a sheet one gable long, its V the height from the
  ground; the roof a sheet one dwelling long that joins itself. Porch front,
  dormers, store and bay window are painted whole with their openings in place,
  so recessed and flat tiers sample the same texels. Between them the openings
  and far elevations; above, the fascia, barge, soffit and gable strips, which
  tile in U. `check_regions()` and `check_bands()` fail the bake on an overlap
  or a wrong size. `atlas.pad()` fills the gutters.
- **Far sheets** are composed from the finished maps at half density, so the
  far tiers show the near ones' own pixels.
- **Roof pattern:** one for every variant, a tile-profiled steel sheet with
  0.1875 m waves in 19 courses. It suits the sheet colours, and at 64 texels/m
  the brown and the red read as tile.
- **Supersampling:** `atlas.SS` = 4 per axis.
- **Relief for the normal map:** battens 22 mm, casings 22 mm on the battens,
  sills 35 mm, sashes 12 mm, glazing bars 8 mm, tile rolls 22 mm and steps
  14 mm, the gutter's radius 60 mm.
- **Weathering:** `scripts/weathering.py` at the moderate level.
- **Mip review:** `review_atlas_mips.py` level 2 on `LOD2` and level 3 on
  `LOD3` at 120 m, front, oblique and rear: roof, boards, trim and windows keep
  their colours, with no leaks. At level 3 the roof's waves, 1.5 texels each,
  show as a faint wider stripe.

## Glazing treatment

`glazing.rooms()` on the finished albedo: the validator measures **sRGB 49
(linear 0.027)** in all four variants, 0.23x the trim round it. Roughness 0.08,
metallic 0. Inside the Style Direction band, no departure.

## Variant list

Four, colour only, on the same geometry, ORM, normal map and mask. Corner
boards, casings, sashes, gutters and pipes are white in all of them:

| Variant | Boards | Roof | Front doors |
| --- | --- | --- | --- |
| `yellow` (default) | ochre yellow | muted green | dark green |
| `red` | red ochre | dark grey | grey blue |
| `white` | off-white | brown | brown red |
| `pale_blue` | grey blue | muted red | dark blue |

The red one alone has a dark roof; its white frames keep it in the era.

## Night lighting

- **Mask:** `rivitalo_kuisti_lauta_emission.png`, shared by every tier and
  colour: every window and the glazed doors' lights, in neutral grey by
  `glazing.night_rooms()`. No other luminous regions.
- **Reference lit factor:** linear (1.0, 0.88, 0.72).
- **Default off:** `emissiveFactor [0, 0, 0]` on all four tiers, the
  `emissiveTexture` binding intact.
- **Control:** one factor per placed building. The dwellings share their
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

The facts sidecar `export/rivitalo_kuisti_lauta.model.json`:

- **footprint:** the walls with the porches and stores;
- **storeys:** 296.8 m2 at 0.30 m (the porches in, the stores out) and
  225.3 m2 at 3.30 m; **dwellings** 4;
- **doors:** `unit_1` to `unit_4` (entrance) facing `+Z`, `unit_3` the main
  one; `unit_1_yard` to `unit_4_yard` (service) facing `-Z` at z -3.70;
  `unit_1_store` to `unit_4_store` (store) facing `-X`. All floors 0.30 m.

Rebuild:

```bash
cd buildings/residential/rivitalo_kuisti_lauta
python3 facade_atlas.py export                          # every PNG in export/
blender --background source.blend --python build.py     # tiers, GLBs, preview, variants, sidecar
```

The first `source.blend` comes from the same command without the file.

## Review status

Completed in this repository:

- `scripts/validate_asset.py`: 0 FAIL, 0 WARN.
- `check_layout()`, `check_regions()` and `check_bands()` pass. Every solid on
  every exported tier is closed, faces outward by signed volume, and has no
  two neighbouring faces wound against each other.
- The six views and eye views at the street, an entrance, a valley and the
  yard.
- The LOD pairs above; faces culled from behind on every tier, with no pixel
  changed; night on every tier; every colour at `LOD0`; the mip stress set.
- Beside `rivitalo_brick_gable` at the same scale, with a 1.8 m figure, from a
  raised street corner and from the yard.

Pending, outside this repository:

- Consumer import, LOD switching and emission control.
- Consumer mip generation, compression and anisotropic filtering; the glazing
  bars and the roof's waves are the finest patterns.
- Performance in a representative scene.

## Tooling versions

- **Blender 5.3.1** (hash `6dba84d904e6`, built 2026-12-13), headless. A
  known-good diagnostic, not a pin.
- **Blender MCP addon: not used.**
- **CPython 3.14.10 with numpy 2.5.5, scipy 1.18.1 and Pillow 13.0.0** for the
  bake.
