# koulu_tiili_lautapiha

## Style brief

A modern Finnish town school of about 2020 for some 150 pupils aged 7 to 17:
two storeys, wide and low. Light brick toward the street, warm upright boards
toward the yard, and one low slope over both that runs 3 m out over the yard on
slim tall columns, so the pupils' side has a sheltered edge under a boarded
soffit. A glazed lobby two storeys high goes through the building a third of the
way along and is the clearest thing on both fronts. The windows are few and
large, in dark frames, spaced by the rooms behind them with solid brick between.
Muted colours; weathering at the shared moderate level.

## Category and secondary use

`buildings/service/`. A school; no secondary use.

## Hero/landmark status

No. Ordinary budgets, one 1024 texture set.

## Footprint

- Walls: 48.00 x 16.00 m, the sidecar's outline.
- With the roof, the entrance canopy and the wall ladder: 49.38 x 22.00 m in
  plan, 9.82 m high. The roof reaches 0.50 m over the street wall and 3.00 m
  over the yard; the canopy reaches 3.00 m toward the street, so the plan
  bounds are centred across the building.
- The ladder's cage makes the west side the longer one: the pivot, the centre
  of the plan bounds, lies 0.39 m west of the middle of the walls.
- Two floors of 768 m², 1,536 m² in all.

## Story height

3.60 m on the ground floor and 3.30 to 4.58 m above it, under the slope: the
upper floor is at 3.60 m, the soffit at 7.05 m over the street wall and 8.33 m
over the yard wall. More than the catalog's 3.0 to 3.3 m because classrooms, the
dining hall and the lobby carry ventilation ducts over a 3 m clear room.

## Door leaf height

- Main and yard entrances: a pair of glazed leaves, 2.00 x 2.20 m together,
  with a drawn transom at 2.20 to 2.33 m and the lobby's glazing above.
- Exit in the west gable: one steel leaf, 1.00 x 2.10 m, in a 1.20 x 2.25 m
  frame.

## Window sills

| Opening | Size (m) | Sill, ground floor | Sill, upper floor | Head |
| --- | --- | --- | --- | --- |
| classroom, 4 lights | 5.40 x 1.90 | 0.80 | 4.50 (0.90 over the floor) | 2.70 / 6.40 |
| classroom, 3 lights | 4.05 x 1.90 | 0.80 | 4.50 (0.90 over the floor) | 2.70 / 6.40 |
| hall and library | 6.00 x 2.40 | 0.30 | none | 2.70 |
| lobby | 8.00 x 6.40 | at grade | the same glazing | 6.40 |

Ground floor heads stand half a metre over the door leaf.

## Eave overhang

0.50 m over the street, with the gutter; 0.30 m at the gables; 3.00 m over the
yard, on columns, by the brief.

## Construction

- **Shell:** walls, recessed openings, soffits, roof edges, sheet and ground cap
  are one closed solid, meshed directly as planar faces that share their corners
  (`mill_build.Shell`). No boolean, and nothing lies buried under the roof.
- **Loose solids:** canopy, six columns, sign, clock, four downpipes, two plant
  housings, three cowls and the caged wall ladder are closed solids standing at
  least 5 mm clear of the shell and of each other. `mill_build.assemble()`
  refuses one that is open, faces inward or meets another.
- **Roof:** a single slope of 0.08 (1 in 12.5) rising toward the yard, 0.42 m
  thick at the edges. It is under 1:8, so the wall ladder is the only fixed
  route it needs. The ladder stands on the west gable next to the yard corner,
  where it is away from the street and from the entrances, with a cage because
  it is taller than 8 m.
- **Brick** starts its course again at 3.59 and 7.11 m, on bed joints, shifted by
  whole bricks, so the band's 265 rows cover the wall without a visible repeat.
- **Openings:** 0.18 m deep in brick, 0.12 m in boards; the lobby 1.00 m deep on
  the street and 0.30 m on the yard, its sides and head lined with the boards.
  The lobby and the exit stand on `door_floor` slabs, top 0.02 m.
- **Sign and clock:** `KOULU` on a tray 3.40 x 0.90 m between the ground and
  upper windows beside the entrance, clear above the canopy's top; a plain round
  dial of 1.10 m without numerals above it.
- **Yard rhythm:** the columns stand every 8 m, one on each side of the lobby, and
  every yard window lies inside a bay between two of them. `check_layout()` holds
  both.
- **Parameters:** the opening sizes, heights, slope and overhangs in
  `facade_atlas.py`; the window tables, canopy, columns, sign, clock and roof
  plant at the top of `build.py`. All four tiers are built from them.

## Per-tier triangle counts

| Tier | Triangles | Ceiling | What it keeps |
| --- | ---: | ---: | --- |
| `LOD0` | 2,024 | 12,000 | everything |
| `LOD1` | 1,420 | 4,000 | fewer sides on columns, clock, cowls and pipes; fewer rungs |
| `LOD2` | 760 | 1,500 | windows and the exit flat; the lobby's recesses kept |
| `LOD3` | 484 | 500 | three-sided columns; square cowls; the ladder's bare rails |

Low for its size: the walls are long planes with 20 windows, and the frames,
rooms, boards, brick and roof seams are painted. Nothing was added to use the
budget.

## LOD review

Authoring review in Blender, 1920x1080, faces culled from behind. Not a
consumer measurement. Every pair front, oblique, eye-level back and rear.

- **75° vertical FOV:** pairs at 89, 198 and 396 m (1.8, 4 and 8 times the
  49.4 m length), by day.
- **50° vertical FOV:** pairs at 35, 70 and 120 m, by day and at night with the
  emission on.
- **Other colours:** `whitewash_ochre_red` at 70 and 120 m under a reversed sun;
  `red_brick_grey`, `LOD3` straight against `LOD0`, at 120 m.
- **Kept to `LOD3`:** roof outline and overhangs, all six columns, both lobby
  recesses with their slabs, the canopy, downpipes, sign, clock,
  both plant housings, the cowls as square stubs, the ladder's rails and strap.
- **Visible transition:** at 70 m and 50° the window reveals' shadow lines go as
  the windows turn flat at `LOD2`; it shows side by side, by day and at night,
  and moves nothing. At 198 m and 75° it cannot be made out. The other switches
  show no difference in the compared frames.

## Interior geometry

The hidden-surface test flags 3.7 to 5.6 % of a tier's triangles, 10 to 12 m² in the
upright: the backs and undersides of the small solids that stand 5 to 20 mm clear
of a wall or the roof (sign, clock, canopy, housings, cowls) and what they cover.
All are closure faces and are kept. The roof has no hidden underside inside the
walls and there are no partitions.

## Known simplifications

- No interior. The rooms, the lobby's sitting steps, gallery and lamps are
  painted behind the glass, neutral and dimmed; the same picture serves every
  window of a kind.
- Opening lights, vent panels, door leaves, handles, frames, roof seams, gutter
  and board joints are texture.
- The gutter has no returns at the gables, and the roof carries no snow guards.
- The columns stand on the ground without visible footings.

## Texture set

One 1024 atlas. Six PNGs, all 1024 x 1024: three albedos and one shared ORM,
normal map and emission mask.

- **Density:** 64 texels/m. **Deviations:** the lobby's glazing 48 texels/m; the
  boards 64 across and 22 along their length, where they carry only grain; the
  roof 64 across and 4.7 up the slope, where the felt has no pattern; the soffits
  64 across and 4 along; the lobby's floor slabs 32.
- **Layout:** four bands that tile in U over 16 m (brick over its plinth, boards
  with V the height from the ground, roof edge and gutter, felt), then the
  openings, clock, louvre, sign, slabs and flat cells; the map is in
  `facade_atlas.py`. `check_regions()` and `check_bands()` fail the bake on an
  overlap or a stray id. `atlas.pad()` fills the gutters last.
- **Supersampling:** `atlas.SS` = 4 per axis.
- **Relief for the normal map:** boards 18 and 30 mm by turns over open joints,
  the flashing between storeys 34 mm, brick arrises 2 mm, the gutter 67 mm,
  felt battens 45 mm, frames 20 mm, the lobby's mullions 45 mm, letters 40 mm.
  Glass is flat.
- **Lettering:** `scripts/lettering.py`, capitals 0.56 m.
- **Weathering:** `scripts/weathering.py` at the moderate level: plinth, splash
  at the wall's foot, light bloom on the brick, slight fading of the boards, runs
  on the roof edge, soil on the felt. Glass, letters and dial stay clean.
- **Mip review:** `review_atlas_mips.py` levels 2, 3 and 4 on `LOD1` to `LOD3` at
  70, 120 and 240 m, front, oblique, rear and back, beside the full atlas: no
  colour leaks between regions. The boards' joints fade into one tone at level
  3; `KOULU` reads at level 2 and is a light bar at level 4.

## Glazing treatment

`glazing.rooms()` on the finished albedo, then what stands in the room over it
at the glass's own roughness, dimmed and near neutral: a board, pin-ups and
chairs in a classroom, shelves and tables in the hall, sitting steps and a
gallery in the lobby. Mean of all panes **sRGB 65, 65, 63**, the same in the
three variants: inside the Style Direction band and darker than the frames
(80, 78, 76). Roughness 0.05 to 0.12, metallic 0. The validator measures sRGB 64
(linear 0.049), 0.30 to 0.36x the trim round it.

## Variant list

- `light_brick_honey` (default): warm pale grey-buff brick, honey-coloured
  boards.
- `red_brick_grey`: red-brown brick, pale grey boards.
- `whitewash_ochre_red`: white-washed brick, ochre-red boards.

Frames, roof, gutter, plinth, sign and clock are the same in all three.

## Night lighting

- **Mask:** `koulu_tiili_lautapiha_emission.png`, shared by every tier and
  colour. Glazing and glazed doors in neutral grey by `glazing.night_rooms()`,
  what stands in the room darker in front of its lit back wall.
- **Luminous fixtures, coloured:** the letters `KOULU` (255, 241, 208) and the
  clock's dial (238, 222, 184). The brief asks for both.
- **Reference lit factor:** linear (1.0, 0.95, 0.84).
- **Default off:** `emissiveFactor [0, 0, 0]` on all four tiers, the
  `emissiveTexture` binding intact.
- **Control:** one factor for windows, sign and clock together. Windows of a kind
  share one picture, so there is no control per window.
- **`variants.png`:** three colours at `LOD0`, day above night at the reference
  factor, camera and exposure fixed. Light on the ground is the preview's bounce;
  light under the canopy and the yard's soffit is the consumer's.
- **Pending in the consumer:** distant filtering under emission.

## Export

`.glb` + external PNGs through `scripts/asset_build.py`: `export_yup=True`,
`export_apply=True`, `export_keep_originals=True`, no cameras or lights;
emission exported lit and its factor rewritten to zero;
`strip_embedded_images()` on every tier. One mesh and one material slot a tier;
albedo, ORM (metallic-roughness and occlusion), normal map at scale 1 and
emission bound on all four, every image an external PNG.

Pivot: ground level, centre of `LOD0`'s plan bounds, for every tier; the ladder's
rails and cage strap hold the west bound on all four. Front faces `-Y` in
Blender, `+Z` in the glTF frame.

The facts sidecar `export/koulu_tiili_lautapiha.model.json`:

- **footprint:** the walls, 48.00 x 16.00 m, x -23.61 to 24.39;
- **storeys:** 768 m² at 0.00 and at 3.60;
- **doors**, all with their floor at 0.02 m:

| Id | Kind | Position (x, z) | Facing | Leaf (m) |
| --- | --- | --- | --- | --- |
| `main` | entrance, the main door | 8.39, 8.00 | `+Z` | 2.00 x 2.20 |
| `yard` | entrance | 8.39, -8.00 | `-Z` | 2.00 x 2.20 |
| `exit` | service | -23.61, -1.80 | `-X` | 1.00 x 2.10 |

`main` and `yard` stand on the wall plane; the glazing is set back 1.00 and
0.30 m behind it.

Rebuild:

```bash
cd buildings/service/koulu_tiili_lautapiha
python3 facade_atlas.py export                          # every PNG in export/
blender --background source.blend --python build.py     # tiers, GLBs, preview, variants, sidecar
```

The first `source.blend` comes from the same command without the file.

## Review status

Completed in this repository:

- `scripts/validate_asset.py`: 0 FAIL, 1 WARN (`source.dirty`, until the sidecar
  is rewritten from a committed tree).
- `check_layout()`, `check_regions()` and `check_bands()`.
- Every solid of every exported tier: closed, wound outward, positive volume, no
  overlapping coplanar triangles; the same bounds on all four tiers.
- The six views, two aerials and eye-level views of the street, the entrance, the
  yard and the west gable; the entrance and the yard at night; street and yard in
  the other two colours.
- The LOD pairs and mip levels above.

Pending, outside this repository:

- Consumer import, LOD switching and emission control.
- Consumer mip generation, compression and anisotropic filtering; the boards on
  the yard wall and its soffit are the finest pattern.
- Performance in a representative scene.

## Tooling versions

- Blender 5.3.1 (hash 6dba84d904e6), headless, Cycles on the CPU for the review
  renders. The MCP addon was not used.
- System Python 3.14 with numpy, scipy and Pillow for the textures.
