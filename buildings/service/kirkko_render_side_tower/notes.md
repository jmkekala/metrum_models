# kirkko_render_side_tower

## Style brief

A Finnish parish church of the 1930s-50s: a plain white rendered nave under a
steep dark sheet roof, a square tower beside its front corner with a louvred
bell stage, a small copper pyramid and a plain cross, and a low vestry at the
back on the tower's side. Tall nave windows of many small lights, a stone
surround round the main door, one round window in each gable; no other
ornament. A generic composite of its type and period, after no one church.

## Category and secondary use

`service/`. A church; no secondary use, no dwellings.

## Hero/landmark status

Ordinary building, no budget exception: the ordinary ceilings and a 1024 atlas.

## Footprint

Walls **17.0 x 24.15 m**: nave 12.0 x 24.0, tower 5.0 x 5.0 at the street
gable's -X side, vestry 5.0 x 7.0 on -X at the rear, 0.5 m short of the rear
gable. Plan bounds of `LOD0` **18.44 x 26.43 m**, height **28.50 m** (the
cross). The main steps set the bounds in front, the tower door's steps at -X,
the nave's eave at +X and its verge behind. The pivot is their centre, 2.92 m
toward the tower and 0.92 m toward the street from the nave's own centre.

## Story height

One floor, at 0.45 m. The nave is a single tall room: soffit at 6.40 m at the
wall, ridge at 13.83 m. The vestry's soffit is at 3.00 m. The tower's shaft
ends at 19.0 m, the bell stage at 22.5 and the pyramid at 26.5.

## Door leaf height

- **Main door:** a pair, 1.80 x **2.40 m** clear, under a 0.10 m bar and a row
  of transom lights 0.55 m high; the opening is 1.90 x 3.05 m, its stone
  surround 2.80 m wide and 4.00 m to its top.
- **Tower door and vestry door:** single boarded leaves, 1.00 x **2.10 m**.

## Window sills

Heights over the ground; the floor is at 0.45 m.

| Window | Size (m) | Sill | Head |
| --- | --- | ---: | ---: |
| Nave, five on +X, three on -X | 1.20 x 3.80 | 1.50 | 5.30 |
| Vestry gable | 1.00 x 1.20 | 1.35 (0.90 over the floor) | 2.55 |
| Gables, round | 1.60 across | 7.55 | 9.15 |
| Tower slits, seven | 0.36 x 1.20 | 3.10, 8.00, 12.90 | 4.30, 9.20, 14.10 |

## Eave overhang

0.30 m at the nave's and the vestry's eaves and verges: the low end of the
band, as steep plain roofs of the type have it. The pyramid stands 0.34 m out
from the bell stage.

## Construction

- **Solids:** nave, tower and vestry are three closed solids sharing the wall
  plane at x = -6.0 m. `asset_build.union()` with `snap=asset_build.SNAP` joins
  them with the roofs, steps, pipes, handrail and cross, and removes the walls
  they hide.
- **Tower:** its face stands 0.15 m before the gable's, so that the two read
  as separate masses under one paint. A 0.12 m set-back under the bell stage
  carries a copper ledge. Three slots a side, 0.60 x 2.30 m, recessed 0.26 m
  and closed by opaque painted louvres. The cross faces the street: 2.0 m over
  the tip, 1.10 m wide, bars 0.15 m.
- **Nave roof:** 50 degrees, one chevron slab 0.28 m thick measured upright,
  notched round the tower. Beside the tower the slope starts on the tower's
  wall, and a sheet saddle, 0.50 m high at the gable and falling to the
  tower's back corner, leads its water to the eave gutter.
- **Vestry roof:** 30 degrees, its ridge at 5.30 m dying into the nave's wall
  under the eave.
- **Portal:** the surround stands 0.16 m proud, the door 0.42 m back from the
  wall. Nave windows are recessed 0.34 m.
- **Steps:** three risers of 0.15 m to the main landing, 4.60 m wide and
  1.45 m deep; two risers at the side doors. Every threshold is 0.02 m over
  its landing. The main flight has a handrail on the right going up
  (`handrails.py`); the side flights are too low for one.
- **Rainwater:** gutters on the nave's and the vestry's eaves. Two pipes on
  +X, two on -X (at the tower's back corner and before the vestry), one at
  each vestry eave. The pyramid drips free, without a gutter.
- **Roof safety kit:** none. The roof carries no stack or housing, and the
  bell stage is reached from inside the tower.
- **Snow guards:** two bars over the vestry door, and along the nave's eave
  between the vestry and the tower.
- **No clock:** the design left it open, and the plain shaft reads better.

## Per-tier triangle counts

| Tier | Triangles | Ceiling |
| --- | ---: | ---: |
| `LOD0` | 2,076 | 12,000 |
| `LOD1` | 1,652 | 4,000 |
| `LOD2` | 1,436 | 1,500 |
| `LOD3` | 486 | 500 |

Few openings and three plain volumes, so `LOD0` stays at a sixth of its
ceiling. The pipes, the snow guards and the 12 slots are its largest parts.

## LOD review

Review camera: perspective, 1920x1080. At the table's 35, 70 and 120 m, 50
degrees vertical FOV; and at 50, 115 and 230 m, about 1.8, 4 and 8 times the
28.5 m height, where a consumer switching by screen size would change tier, 75
degrees with faces culled from behind. Views front, oblique, rear, grazing and
tower side, at noon and in reversed sun, dusk too at 120 m.

| Switch | What changes |
| --- | --- |
| `LOD0` to `LOD1` | Pipes from 8 sides to 4, round windows from 20 to 12, thinner snow guards. |
| `LOD1` to `LOD2` | Pipes straight, one snow guard bar without brackets, the cross's bars 0.16 m. |
| `LOD2` to `LOD3` | Openings and slots flat; steps become ramps; the handrail, snow guards, saddle and vestry pipes go; each slope and each wall above 6.5 m is one face; the cross's bars 0.18 m. |

Mean absolute difference per pixel in the cropped frames, least to most over
the views and lights, in 1/255:

| Switch | Table's distance, 50 degrees | Screen-size distance, 75 degrees |
| --- | ---: | ---: |
| `LOD0`/`LOD1` | 0.01-0.08 | 0.01-0.06 |
| `LOD1`/`LOD2` | 0.01-0.05 | 0.01-0.04 |
| `LOD2`/`LOD3` | 0.13-0.73 | 0.15-0.32 |

- The frame's mean colour moves by at most 0.36/255 in any channel.
- The largest change is at `LOD2`/`LOD3` in reversed sun, where the reveals'
  shadows go: the nave windows then read a little paler. At night the transom
  lights, hidden by the reveal from a raised camera, show on `LOD3`.
- `cream` and `light_grey` were compared from front, oblique and rear at noon
  (50, 115, 230 and, for `LOD2`/`LOD3`, 120 m): 0.01-0.64, inside the ranges
  above.
- Tower, slots, pyramid, cross, roof, window stripes and doors are on every
  tier. The cross still reads at 300 m from a raised camera at 50 degrees.
- `LOD3` was also looked at from 500 m.

## Interior geometry

No buried partitions. The validator marks as hidden 56 of 2,076 triangles on
`LOD0`, 16 on `LOD1`, 5 on `LOD2` and 7 on `LOD3`: faces of the pipes turned to
the wall, small cuts beside them, and the brackets of the snow guards.

## Known simplifications

- Louvres, glazing bars, door panels, hinges, sheet seams, gutters, plinth
  joints and sills are in the textures.
- No bell, lightning conductor, lamps, notice board or churchyard wall.
- On `LOD3` the render on the shaft and gables is drawn up 2.5 and 1.5 times
  its height, and the roof's sheet up to 3 times, to save the cuts between
  their periods.

## Texture set

One 1024 atlas. Seven PNGs, all 1024 x 1024: four albedos and one shared ORM,
normal map and emission mask.

- **Density:** 64 texels/m. **Deviation:** the copper pyramid, 32 texels/m,
  since nothing comes nearer to it than 20 m.
- **Layout:** five bands that tile in U (plinth and render's foot, render,
  roof, ridge, eave), with the openings, the bell stage, the portal, the round
  window, the copper and flat patches above them; the map is in
  `facade_atlas.py`'s docstring. `check_regions()` and `check_bands()` fail the
  bake on an overlap or a stray id. `atlas.pad()` fills the gutters last.
- **Render:** wraps in V every 314 px (4.91 m), its last rows fading into its
  first rows mirrored. The plinth band's top 64 rows are the render's last,
  with the ground's dirt added, and lie directly under it, so the nave's walls
  are one strip and only the shaft and the gables are cut where it repeats.
- **Roof:** standing-seam sheet, a seam every 0.59 m, wrapping in V every
  3.22 m up the slope. One sheet pattern serves painted steel and copper alike.
- **Padding:** the pipe strip lies among the dark sheet bands, and the small
  dark patches beside the copper, away from the white render.
- **Supersampling:** `atlas.SS` = 4 per axis.
- **Relief for the normal map:** render 1.6 mm (one sigma), casings 12 mm,
  sills 40 mm, sashes 22 mm, roof seams 28 mm, the gutter 70 mm, plinth
  joints 12 mm, door panels 22 mm.
- **Weathering:** `scripts/weathering.py` at the moderate level: soil on the
  plinth and the render over it, runs under every sill in an apron of render
  that belongs to the window's region, dust under the copper eave, faint green
  runs under the slots. Elsewhere the render takes noise only, since its band
  repeats up the wall.
- **Mip review:** `review_atlas_mips.py` levels 2 and 3 on `LOD1` and `LOD3` at
  120 m, in `white`, `cream` and `light_grey`. The pipes, gutters, doors and
  slots keep their dark colours, with no pale rim from the render, and the
  windows keep their contrast. Two transitions show: the glazing bars merge
  into the panes at level 3, and the roof's seams thin out unevenly there.

## Glazing treatment

`glazing.rooms()` on the finished albedo: the validator measures **sRGB 54
(linear 0.034)** in all four variants, 0.24-0.26x the trim round it. Roughness
0.08, metallic 0. Inside the Style Direction band, no departure. The bars are
27 mm; the nave windows have 4 x 12 lights.

## Variant list

Four, colour only, on the same geometry, ORM, normal map and mask. The pyramid,
ledge and slot sills are green copper in all of them; gutters and pipes follow
the roof.

| Variant | Render | Roof |
| --- | --- | --- |
| `white` (default) | white | dark brown sheet |
| `cream` | warm cream | black sheet |
| `pale_apricot` | pale apricot | red-brown sheet |
| `light_grey` | light grey | green copper |

## Night lighting

- **Mask:** `kirkko_render_side_tower_emission.png`, shared by every tier and
  colour: nave, round, vestry and slit windows and the transom lights, in
  neutral grey by `glazing.night_rooms()`. The bell stage stays dark. No other
  luminous regions.
- **Reference lit factor:** linear (1.0, 0.86, 0.66).
- **Default off:** `emissiveFactor [0, 0, 0]` on all four tiers, the
  `emissiveTexture` binding intact.
- **Control:** one factor per placed building. The nave windows share one
  region, so the nave lights evenly, as one room.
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

The facts sidecar `export/kirkko_render_side_tower.model.json`:

- **footprint:** nave, tower and vestry, twelve corners, without steps;
- **storeys:** 348.0 m2 gross at 0.45 m; the tower's upper levels are not
  listed; **dwellings** 0;
- **doors:** `main` (entrance), `tower` (service, facing `-X`) and `vestry`
  (entrance, facing `+Z`), floors at 0.47, 0.32 and 0.32 m, all on the one
  storey.

Rebuild:

```bash
cd buildings/service/kirkko_render_side_tower
python3 facade_atlas.py export                          # every PNG in export/
blender --background source.blend --python build.py     # tiers, GLBs, preview, variants, sidecar
```

The first `source.blend` comes from the same command without the file.

## Review status

Completed in this repository:

- `scripts/validate_asset.py`: 0 FAIL. One WARN: `source.dirty`, the sidecar
  being written from an uncommitted tree.
- `check_layout()`, `check_regions()` and `check_bands()` pass.
- The six views, aerials off three corners, and eye views of the street, both
  long sides, the portal, the tower door, the roof notch and the bell stage,
  with a 1.8 m figure.
- `LOD0` from a raised camera at 35, 50, 100, 150 and 300 m, front and rear.
- The LOD pairs above in `white`; at 120 m and the three screen-size distances
  at noon in `cream` and `light_grey` too; the mip set; night on every tier.
- After the first views the render's trowel marks, which read as masonry, were
  made even in both directions; the runs under the sills and the dirt over the
  plinth were strengthened; `light_grey` was darkened to stand apart from
  `white`. After the reversed-sun set the roof's patches of sheen were
  evened out and the louvres darkened.

Pending, outside this repository:

- Consumer import, LOD switching and emission control.
- Consumer mip generation, compression and anisotropic filtering; the glazing
  bars and louvres are the finest patterns.
- Performance in a representative scene.

## Tooling versions

- **Blender 5.3.1** (hash `6dba84d904e6`, built 2026-12-13), headless. A
  known-good diagnostic, not a pin.
- **Blender MCP addon: not used.**
- **CPython 3.14.10 with numpy 2.5.5, scipy 1.18.1 and Pillow 13.0.0** for the
  bake.
