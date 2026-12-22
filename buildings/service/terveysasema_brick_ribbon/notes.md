# terveysasema_brick_ribbon

## Style brief

A small Finnish health centre (*terveysasema*) of about 1985-95: two storeys of
facing brick on a 1.2 m module under a flat roof with a coloured sheet coping.
Windows and dark sheet panels tie into ribbons. On the street a glass double
door, level with the ground, stands under a steel canopy on two posts; beside
it is the waiting room's tall glazing with the building's name over it in
separate dark letters. The stair in the front right corner has its own exit,
the staff door is at the rear, and a sheet-clad ventilation room stands on the
roof. No cross of any colour and no ambulance bay. A generic composite of its
type and period.

## Category and secondary use

`service/`. No secondary use, no dwelling.

## Hero/landmark status

Ordinary building, no budget exception.

## Footprint

Walls **20.40 x 14.40 m**. Plan bounds of `LOD0` **20.50 x 17.03 m**, height
9.14 m (the ventilation room; the parapet is at 7.30 m and the wall ladder at
8.30 m). The coping, 0.05 m out, sets the sides, the canopy, 2.40 m out, the
front and the wall ladder the rear. So the walls' centre is off the pivot, at
z -1.085 in the exported frame.

## Story height

3.30 m: floors at 0.00 and 3.30 m, the deck at 6.90 m under a 0.40 m parapet.

## Door leaf height

- **Entrance:** a pair of leaves, 0.95 x 2.10 m each, between two narrow side
  lights, a transom light over them up to 2.70 m; the opening is 2.40 m wide.
- **Stair exit and staff door:** steel, 1.00 x 2.10 m.

## Window sills

Heights over the storey's floor, except the stair's:

| Window | Size (m) | Sill | Head |
| --- | --- | ---: | ---: |
| Ribbon windows, 25 | 2.40 x 1.40 | 0.90 | 2.30 |
| Waiting room | 7.20 x 2.30 | 0.40 | 2.70 |
| Stair | 1.20 x 2.60 | 3.00 over the ground | 5.60 |

## Eave overhang

None: a flat roof behind a parapet, whose coping stands 0.05 m out and is
0.25 m deep. The type has it so.

## Construction

- **Body:** walls, coping, the parapet's inside, the deck and the ground face
  are one closed solid. The deck is two halves mirrored about its middle line.
- **Module:** 1.20 m; every opening starts on it. Windows are at 3.60 m centres
  with a 1.20 m panel between two; a ribbon is one recess, 0.12 m deep. The
  street's upper ribbon has five windows; the waiting room, the entrance and
  the window beside it stand under them on the same lines.
- **Entrance:** at x +3.0 from the walls' centre, recessed 0.30 m, at grade, on
  a `door_floor.py` slab whose top is 0.02 m up. The stair exit and the staff
  door are recessed 0.15 m on slabs of their own.
- **Canopy:** 4.80 x 2.40 x 0.30 m, its underside at 2.80 m, on two round posts
  0.13 m thick; its channel edge and two lamps are painted.
- **Roof:** a ventilation room 6.00 x 4.00 x 2.20 m, set back 7.2 m from the
  street wall, and two cowls. Inside drains, so no gutters or downpipes.
- **Roof access:** a wall ladder on the rear wall's blank pier at the -X end:
  the lean kit of `roof_safety.py`, appended after the weld. The parapet is
  under 8 m, so it has no cage; a flat deck needs no more than that.
- **Appended solids:** the posts and the ladder touch nothing on any tier;
  `roof_safety.append(check=True)` fails the build if one does.

## Per-tier triangle counts

| Tier | Triangles | Ceiling |
| --- | ---: | ---: |
| `LOD0` | 1,092 | 12,000 |
| `LOD1` | 874 | 4,000 |
| `LOD2` | 700 | 1,500 |
| `LOD3` | 500 | 500 |

Low for its size: a plain box with long recesses instead of single windows, no
downpipes and one ladder. The openings are most of it on every tier. `LOD3` is
at its ceiling because its windows stay recessed: painted flush, at 436, the
white frames of `red_brick` gained a bright outline at the switch.

## LOD review

Review camera: perspective, 1920x1080, faces culled from behind. At the table's
35, 70 and 120 m, 50 degrees vertical FOV; and at 37, 82 and 164 m, 1.8, 4 and 8
times the 20.5 m length, where a consumer switching by screen size changes
tier, 75 degrees. Views front, oblique, back, rear and grazing at noon, under a
reversed sun and at night, and from a 1.7 m eye height face-on and at 35
degrees; on the final textures in the lightest colour (`white_brick`) and the
darkest (`red_brick`).

| Switch | What changes |
| --- | --- |
| `LOD0` to `LOD1` | Ladder rungs, posts and cowls thin. |
| `LOD1` to `LOD2` | The same again. Every recess stays. |
| `LOD2` to `LOD3` | The doors go flush; the ladder keeps its rails; posts and cowls thin to three and four sides; the louvre and the door on the ventilation room's ends go, the street side's louvres stay. |

The recessed ribbons, canopy, posts, sign, ventilation room with its cap, cowls and
coping stay on every tier.

Largest mean difference over a whole frame, of 255, in either colour:

| Switch | Distance, field of view | Day | Night |
| --- | --- | ---: | ---: |
| `LOD0` to `LOD1` | 35 m, 50 degrees; 37 m, 75 degrees | 0.2; 0.1 | 0.0; 0.0 |
| `LOD1` to `LOD2` | 70 m, 50 degrees; 82 m, 75 degrees | 0.1; 0.1 | 0.0; 0.0 |
| `LOD2` to `LOD3` | 120 m, 50 degrees; 164 m, 75 degrees | 0.3; 0.2 | 0.2; 0.1 |

The mean colour moves by 0.2 at most.

Visible limit: none that stands out at the switches; close up, the last tier's
posts show their three sides.

## Interior geometry

No buried partitions. The validator marks as hidden 61 triangles on `LOD0`
(5.6 %), 25 on `LOD1`, 8 on `LOD2` and a few on `LOD3`. On the first three they
are the posts' tops, 3 mm under the canopy. On `LOD3` they are also the faces
where canopy, ventilation room, its cap and the cowls stand 3 mm clear of what
they rest on: closure faces, kept so each solid stays closed.

## Known simplifications

- Window frames, sills, the panels' folds, door furniture, the coping's joints,
  the canopy's channel and lamps, the sheet's ribs and the louvres are in the
  textures; the letters are painted, with a painted shade under them.
- No blinds, opening hours, bell, bicycle stand, benches or cooling units; no
  roof drains or aerials.
- `LOD3` paints the doors flush.

## Texture set

One 1024 atlas. Seven PNGs, all 1024 x 1024: four albedos and one shared ORM,
normal map and emission mask.

- **Density:** 64 texels/m. **Deviations:** the felt 16 texels/m, the
  ventilation room's sheet, louvres and door and the canopy's soffit 32.
- **Layout:** five bands that tile in U (wall, felt, sheet, coping, canopy
  edge), the glazing, doors, windows, panel, sign and small parts above them;
  the map is in `facade_atlas.py`'s docstring. `check_regions()` and
  `check_bands()` fail the bake on an overlap or a stray id. `atlas.pad()`
  fills the gutters last.
- **Brick:** `scripts/brickwork.py`'s module in stretcher bond, V the height from
  the ground over both storeys, so no course repeats up the wall.
- **Sign:** the letters stand on a copy of the wall band behind them, taken
  whole pixels off after the weathering, so the region's edges do not show.
- **Lettering:** `scripts/lettering.py`, capitals 0.45 m high.
- **Supersampling:** `atlas.SS` = 4 per axis.
- **Relief for the normal map:** brick faces 6 mm with a 3 mm worn arris, frames
  14 mm and vents 22 mm, sills 24 mm, sheet ribs 28 mm, the canopy's flanges
  25 mm, letters 35 mm.
- **Weathering:** `scripts/weathering.py` at the moderate level: splash and
  algae low on the brick, runs under the coping, on the coping, the canopy's
  edge and the sheet, soil on the felt, windows, doors and slabs. Glass and the
  letters stay clean.
- **Mip review:** `review_atlas_mips.py` levels 2, 3 and 4 on `LOD1` to `LOD3`
  at 82 and 164 m, in the lightest and the darkest colour, front, oblique, rear
  and grazing. Coping, canopy, ribbons and panels keep
  their colours. The sign reads at levels 2 and 3 and is a grey
  line at level 4; on red brick, dark on dark, it goes first.

## Glazing treatment

`glazing.rooms()` on the finished albedo: the validator measures **sRGB 51
(linear 0.029)** in all four variants, 0.23-0.26x the trim round it. Roughness
0.06 to 0.10, median 0.08, metallic 0. Inside the Style Direction band, no
departure.

## Variant list

Four, colour only, on the same geometry, ORM, normal map and mask:

| Variant | Walls | Trim (coping, canopy, frames, doors) |
| --- | --- | --- |
| `white_brick` (default) | off-white sand-lime brick | dark red |
| `red_brick` | red brick | off-white |
| `pale_tile` | pale yellow-grey tile, on the brick's relief | blue |
| `yellow_brick` | yellow brick | brown |

The ribbons' panels stay dark in all four, a little tinted to the trim.

## Night lighting

- **Mask:** `terveysasema_brick_ribbon_emission.png`, shared by every tier and
  colour: every window and the doors' glass, in neutral grey by
  `glazing.night_rooms()`. The sign is unlit; no other luminous regions.
- **Reference lit factor:** linear (1.0, 0.94, 0.82).
- **Default off:** `emissiveFactor [0, 0, 0]` on all four tiers, the
  `emissiveTexture` binding intact.
- **Control:** one factor per placed building. The ribbon windows share three
  regions, so no room can be lit by itself.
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

The facts sidecar `export/terveysasema_brick_ribbon.model.json`:

- **footprint:** the walls, 20.40 x 14.40 m;
- **storeys:** 293.76 m2 gross at 0.00 and 3.30 m; no dwellings;
- **doors:** `main`, the entrance at x 3.00, z 6.115, facing `+Z`; `stair`, the
  stair's exit, at x 10.20, z 4.315, facing `+X`; `staff` at x 7.80, z -8.285,
  facing `-Z`; the last two are service doors. All floors 0.02 m.

Rebuild:

```bash
cd buildings/service/terveysasema_brick_ribbon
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
  entrance, the stair's exit and the yard, with a 1.8 m figure.
- The LOD pairs above, day and night; every colour at `LOD0`; the mip stress
  set.
- After the first views the felt's strips, which read as floorboards, were
  calmed, the sign was raised clear of the canopy and the trim's red darkened;
  after the first LOD pairs the windows' recesses, the ventilation room's
  coloured cap and the cowls' shape were kept to `LOD3`.

Pending, outside this repository:

- Consumer import, LOD switching and emission control.
- Consumer mip generation, compression and anisotropic filtering; the brick bond
  and the sheet's ribs are the finest patterns.
- Performance in a representative scene.

## Tooling versions

- **Blender 5.3.1** (hash `6dba84d904e6`, built 2026-12-13), headless. A
  known-good diagnostic, not a pin.
- **Blender MCP addon: not used.**
- **CPython 3.14.10 with numpy 2.5.5, scipy 1.18.1 and Pillow 13.0.0** for the
  bake.
