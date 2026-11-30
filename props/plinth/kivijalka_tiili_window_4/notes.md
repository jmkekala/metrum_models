# kivijalka_tiili_window_4

## Style brief

A 4.000 m panel of facing brick with two white two-casement windows, each 1.20 x 1.40 m, centred at x -1.0 and +1.0, sill 0.90, head 2.30.

One piece of `kivijalka_tiili`, the facing brick plinth storey kit: the base storey the consumer hangs in 3.000 m bands, panel by panel, from the plan-bounds rectangle of a building raised above a sloping street, the ground hiding each band's lower part. The kit reads as a retaining base storey under any building, not as one building's wall: the Finnish terrace, block and shop base of the 1950s–80s, facing brick carried to the ground in stretcher bond, a red-brown wire-cut brick with moderate tone variation brick to brick (about one in seven a darker burn), grey recessed joints, light efflorescence and a slight soot film at the catalog's moderate weathering. 37 courses fill the band to 2.891 m; the 0.109 m left is a cast concrete band (the floor slab's edge) under a narrow dark sheet flashing, which reads as the floor line between two stacked bands and as the podium's edge under a building. Openings sit in the brick without surrounds: white painted two-casement timber windows (dark brown on the yellow brick) in shallow rendered reveals, a sheet head flashing over each (the steel lintel hidden behind it, the brick running straight over) and a sheet sill under it; the street door and the garage stand in plain light grey cast surrounds, which carry nothing that must line up with the coursing.

Generic: no lettering, brands or real building; no circles or arches (the consumer stretches a wall's panels 0.92–1.08 in x, a 0.25 m brick becoming 0.23–0.27 m).

## Category and secondary use

`props/plinth/`, the plinth storey pieces; kit `kivijalka_tiili` (eight pieces: `wall_4`, `wall_1`, `window_4`, `window_2`, `cellar_4`, `door`, `post` and the optional `garage`), the second of the five approved kits on the same meshes. No secondary use.

## Footprint

LOD0 bounds (glTF, metres): x -2.000 … 2.000, y 0 … 3.000, z 0 … 0.100, so 4.000 x 0.100 x 3.000 m, exact to 1 mm against `scripts/plinth_kit.py`'s role table. Sill 0.90 m (waist height of the 1.8 m figure), head 2.30 m: the windows of a storey that stands clear; the door leaf beside them is 2.11 m.

Facts sidecar footprint (plan outline at ground level, glTF [x, z]): (−2.000, 0), (2.000, 0), (2.000, 0.100), (−2.000, 0.100).

## Construction

Built by `scripts/plinth_kit.py`, which holds every kit's layout, atlas, solids, checks and facts; `build.py` names the piece and nothing else (`plinth_kit.piece_asset("kivijalka_tiili_window_4", HERE)`). Kit: `kivijalka_tiili` (`plinth_kit.KITS`): panel finish `tiili_wall()`, and its own painters in the kit's hooks: `tiili_window()` (the shared casements plus the head flashing), `tiili_door()` (`paint_door_front()` with no casing and `flush_leaf()`), `tiili_garage()` (`paint_garage()` with `upandover_door()`) and `tiili_post()`. The mesh and UVs are kit 1's (`kivijalka_betoni`), byte for byte: only the textures differ.

- **Pivot (attachment point):** on the mounting plane z = 0, at the bottom centre of the piece's width; nothing lies behind the plane. Authored (`asset_build.Asset(pivot=(0, 0, 0))`), not the plan's centre.
- **Front:** glTF +Z (Blender −Y), the face toward the street.
- **Solid:** The front split at x = 0 into two faces, each on the whole 2 m window region (window_2's), each with one opening; per opening a sloping sheet sill, two jambs, a head and the closing face (the frame plane at z 0.030), all on the atlas. 48 triangles, the role's ceiling exactly.
- Closed shell, back and bottom faces included; written with `shell_build.Builder`, welded, triangulated and checked closed (every edge on two faces, no zero-area face) in `plinth_kit.build_lod()`.
- Parameters: panel face z 0.100; brick 0.25 x 0.078125 m (16 x 5 px) with 1 px joints, 37 courses to 2.891 m, a 1 px mortar bed, the cast band to 2.970 and the flashing's 0.030 m face; window 1.20 x 1.40 m at sill 0.90, closing face z 0.030 (reveal 0.07 m), sheet sill falling 0.030 to the face; cellar light 0.80 x 0.50 m, head 2.70; door surround z 0.200, leaf z 0.110, treads 0.130 to z 0.460, sill 0.600; garage opening 2.50 m to a 2.45 m head, door z 0.110, sill 0.300, slab top 0.320; post 0.120 square.

### Openings

Two, centred at x −1.000 and +1.000: each a two-casement window, 1.200 wide x 1.400 high, sill 0.900 (the frame's foot), head 2.300; reveal 0.070 deep (closing face at z 0.030), its foot the sloping sheet sill falling to 0.870 at the panel's face, its painted nose down to 0.842; the painted head flashing from 2.300 to 2.344 (the next bed joint), 0.025 m past each jamb.

Opening zones (`plinth_kit.opening_zone_problems()`, run by `plinth_kit.py check` and every build): cellar lights wholly at y >= 1.80, full windows' sills at y >= 0.90, nothing that must be seen in a panel's bottom 0.30 m. This piece passes.

### Coursing at the openings

The openings are the kit's shared mesh (all five kits have UV-identical geometry), so they cannot move onto the brick module, and they do not start or end on it: the window's jambs at 0.40 and 1.60 m into its 2 m region fall 0.025 m off a perpend in odd courses and 0.15 m off one in even courses; its head (2.300) falls 0.034 m into course 29, its sill face (0.870) 0.011 m into course 11; the cellar light's jambs (0.60, 1.40) fall 0.10 m off a perpend, its head (2.700) 0.044 m into course 34. Recorded departures, handled as a mason would: a cut brick at a jamb shorter than 0.06 m joins its neighbour (the perpend is dropped), so no sliver shows beside an opening; the cut course over each head is covered by the sheet head flashing up to the next bed joint, so the brick over it starts on a whole course; the cut course under each sill is under the sill's painted nose.

### Top course

The 0.109 m over course 37 is a 1 px mortar bed, a light grey cast concrete band 0.079 m tall (about a course's height, flush with the brick faces, arrises rounded 4 mm) and a narrow dark sheet flashing in the top 0.030 m with a drip edge 8 mm proud and its shadow on the band. Chosen over a rowlock or soldier course, which cannot fit 0.109 m with a brick 0.12 m wide or 0.25 m long and would read as one building's coping: the grey band between brick and a dark line reads as the slab edge of a floor, both between stacked bands and under any building, and gives the next band's course 0 a level bed to stand on.

### Tiling

Every panel region of the atlas is a function of (u, v) in metres: v wraps with the 3.000 m storey (the gutters under a region hold the flashing of the band below, those over it the foot of the band above) and u with the region's width (the side gutters hold what the neighbour at a joint shows). The bond is stretcher bond on (u, v): course r from the band's foot, odd courses shifted half a brick, so every joint (u a whole metre) is a perpend in even courses and the middle of a brick in odd ones, and the half-brick offsets carry on unbroken across any joint in any order. A brick that straddles a joint takes a tone and burn hashed from its course alone, the same at every joint of every region, so both halves match; every other brick's are hashed from its index and course. The brick's texture noises are the region's own field blended near the joints into one field all regions share on a 1 m period (`Surface.noise()`); noises whose x scale approaches the module (brick batches, soot blotches) fade to their mean toward the joints. Down: course 0 of the band above sits on the lower band's flashing over its concrete band, as on a slab edge; both courses either side of the band are unshifted, so their perpends line up across it, as they would over a real slab edge. `wall_1` is the first metre of `wall_4`'s region and `window_2` the window region whole; `window_4` and `cellar_4` sample their 2 m regions twice. Measured on the atlas: in odd courses the three texel columns either side of every joint agree to 2/255 across the wall, window and cellar regions, the normal map to 0; in even courses only the perpend's mortar column is shared (the bricks either side are different bricks). Checked on the test walls (Review status).

## Per-tier triangle counts

| Tier | Triangles | Ceiling (`prop_plinth`, window_4) |
| --- | --- | --- |
| `LOD0` | 48 | 48 |

One tier: a plinth piece is already its simplest form (CLAUDE.md, Props). The same count as `kivijalka_betoni_window_4`: the kits share their meshes. Geometry only for the shape and depth that read: the reveals, the proud surround, the steps; the brick, joints, top course, flashings, glazing bars, door hardware and the garage's ribs are texture.

## LOD review

One tier, no switches. Reviewed on the assembled test walls and under five catalog buildings at the review camera (perspective, 50° vertical FOV, 1920 x 1080; noon sun, the review environment of `scripts/review_asset.py`), face-on, oblique and at eye level from the pavement, plus orthographic close-ups at about 19 px a texel (Review status). The consumer culls and draws the one tier at every distance; mip filtering was stress-tested at mip 3 (1/8 resolution) on the assembled 12 % wall: no panel seam appears, the brick and its joints dissolve to an even red-brown, the white window frames bleed about a texel of halo onto the brick round them, and the concrete band and flashing soften to a darker line that still marks the floor.

## Interior geometry

The back face on the mounting plane and the bottom face are kept by contract (closed shells): they face the ground or the band below, or lie against the consumer's wall face, and are never seen. No buried partitions.

## Known simplifications

- the sheet sills cannot project past the panel's face (the bounds are exact at z 0.100): each sill is modelled as the sloping bottom of the reveal, and its folded nose 0.028 m deep and 0.025 m past each side of the opening is painted on the face with 10 mm of relief, its shadow line and a dark run beneath
- the head flashing over each opening is painted on the brick face (6–10 mm of relief) and the steel lintel behind it is not modelled; the reveals are a smooth light render (the shared reveal strip also lines the garage's cast jambs, so it cannot carry brick coursing)
- glazing bars, sashes and putty are texture on the closing face
- the brick, joints, concrete band and top flashing are painted (brick faces 6 mm proud of the joints, the flashing's drip 8 mm, in the normal map), the panel's top face on a dark sheet patch

## Texture set

The kit's one atlas, 512 x 512 at 64 texels/m, painted once by `python3 scripts/plinth_kit.py export props/plinth/kivijalka_tiili_*` and written into each piece's `export/` under the piece's name (albedo per variant, ORM, normal, emission). The layout is kit 1's, so the meshes and UVs are shared: three panel regions (the 4 m wall, the 2 m window and the 2 m cellar regions) and the door, garage, reveal, sill and slab regions with 4 px of continuation or bleed round every region and 8 px between any two. Supersampling `atlas.SS` = 4, box-filtered in linear light; `atlas.pad()` last, the roughness offsets carried with it.

Layout (px, V up): wall 4..260 x 4..196; window 268..396 x 4..196; door side 404..433 x 4..196; reveal strip 442..450 x 4..172; blank, flashing and cast patches at x 458, 474, 490; cellar 4..132 x 204..396; garage front 140..332 x 204..377; door front 340..442 x 204..358; steps 340..442 x 366..427; garage slab (`door_floor.py`) 140..300 x 385..392; window sill 140..217 x 401..407; post 452..460 x 204..396; the door's lining strip 468..476 x 204..354; soffit patch 484..492 x 204..212.

The brick is the catalog's module (`scripts/brickwork.py`: 0.25 m stretcher, 0.078125 m course, 16 x 5 px, 1 px joints) laid by `tiili_wall()` on the region's (u, v) in metres. Each brick's shade is 0.92 + 0.16 times a hash of its index and course (±8 %), 14 % of bricks on the darker burn's id; a wire-cut drag along the face, grain, pits and faint brick-batch clouds. Relief in the height channel (metres): brick faces 6 mm proud of the recessed joints with 1.5 mm rounded arrises, drag 0.3 mm, pits −0.8 mm; the cast band flush with the brick, arrises 4 mm; the flashing's drip 8 mm over the band; head flashing 8–10 mm, sill nose 6–10 mm; window frame 14 mm, sashes 8 mm, putty bead 5 mm; the steel door leaf 6–10 mm with rounded edges, frame 12 mm, light bead 16 mm, lever 40 mm; the garage's ribs 4 mm deep, top rail 2 mm, handle 30 mm; cast arrises rounded over 4 mm. Weathering (`scripts/weathering.py` fields, the catalog's moderate level): a light soot film and specks, a dark band and runs under the concrete band and flashing, light efflorescence in patches, in the joints and in short runs under the band, rain wash, dust in the joints' cavities, a dark run under each sill and head flashing with streaks from their ends; on the door kicked-up dirt and handle grime, on the treads trodden dirt and a paler worn path, the door's and garage's bases darker at their foot; nothing on the panels follows height from the ground.

Unique textures per piece: 6 PNGs at 512 (albedo `red_brick`, `yellow_brick` and `brown_brick`, ORM, normal, emission), byte-identical across the kit's pieces; the three albedos share the ORM, normal and emission; the unglazed pieces ship no emission.

## Glazing treatment

Opaque glass on the closing face, painted by `glazing.rooms()` on the finished albedo: measured glass sRGB 56 (linear 0.036), 0.29 times the 99th-percentile albedo in `red_brick` and `brown_brick` (0.30 in `yellow_brick`); against its own casement the glass is darker in every variant, the dark brown frames of `yellow_brick` included (their luminance about sRGB 65, the glass's mean 56; a lit pane's room level may approach them); roughness 0.08, metallic 0 (ORM). Glazing bars and sashes are texture.

## Variant list

- `red_brick` (default): brick (114, 73, 62) sRGB and its darker burn (90, 59, 51), mortar (125, 123, 118), the catalog's red brick (`scripts/boundary_wall.py`, the plant's); white window paint (206, 204, 196) and sheet (178, 178, 172), grey-blue steel door (62, 74, 84), brown garage door (86, 64, 50).
- `yellow_brick`: brick (188, 166, 122) / (164, 142, 104), mortar (160, 156, 148); dark brown window paint (84, 61, 47) and sheet (78, 58, 46), the 1970s yellow brick's own, red-brown steel door (104, 56, 44), brown garage door.
- `brown_brick`: brick (80, 59, 57) / (62, 46, 45), mortar (108, 106, 102); white windows and sheet as `red_brick`, blue-grey steel door (60, 68, 76), white garage door (196, 194, 186).

Common to all: cast band, surrounds and steps (150, 148, 142), flashing (58, 60, 61), glass base (50, 54, 57) under `glazing.rooms()`. One finish per kit is the contract's; the yellow and brown files are optional extra colours, nearly free (one more albedo each on the same ORM, normal and emission), matching the catalog's brick buildings and the boundary walls. The consumer draws only the default (`red_brick`) for now.

## Night lighting

`export/kivijalka_tiili_window_4_emission.png`, the kit's mask: the glass only, each pane its own lit room by `glazing.night_rooms()`, neutral grey; frames, walls and the door black. Bound as `emissiveTexture` on the one tier with the factor zero (`window_emission`), so the piece ships unlit; reference lit factor `LIT_FACTOR` (1.0, 0.55, 0.23) in `variants.png` and the test wall's night frame. Control: per piece, one factor for all its panes; the consumer owns intensity, colour and schedule. No light spill simulated.

## Export

One material, `kivijalka_tiili_window_4`, on the one tier: albedo → `baseColorTexture`, ORM → `metallicRoughnessTexture` and `occlusionTexture`, normal → `normalTexture` at scale 1, emission → `emissiveTexture` (factor 0); external PNGs, no `bufferView` (checked by the validator). glTF export by `asset_build.export_all()`: GLB, selection only, +Y up, modifiers applied, keep original textures, no cameras or lights; then `strip_embedded_images()` and the emission factor rewritten to zero.

Rebuild from the repository root, textures first (system Python with scipy and Pillow), then the piece in Blender:

```bash
python3 scripts/plinth_kit.py export props/plinth/kivijalka_tiili_*
blender --background --python props/plinth/kivijalka_tiili_window_4/build.py
blender --background --python props/plinth/kivijalka_tiili_window_4/build.py -- facts
```

Facts sidecar `export/kivijalka_tiili_window_4.model.json`: version 4, hero false, no storeys, dwellings 0, no doors, the footprint above, bounds from LOD0.

## Review status

Done here:

- `scripts/validate_asset.py props/plinth/kivijalka_tiili_window_4 prop_plinth`: 0 FAIL; the one WARN is the sidecar's `source.dirty` (written from an uncommitted tree; rewrite with `build.py -- facts` after the commit).
- Mesh and UVs byte-identical to `kivijalka_betoni_window_4`'s (positions, normals, UVs and indices compared in the GLBs).
- Test walls from the exported LOD0 files by `scripts/review_plinth_wall.py` (`review/review_2026_11_30/plinth/kivijalka_tiili_*`): three stacked bands of panels laid by the consumer's rule on an 8 %, a 12 % and a 25 % street, the front wall stretched 0.92 and the side 1.08, a corner closed by posts, the door hung by its sill over a wall panel and over a window panel, the garage on the 8 % street, a 1.8 m figure; face-on, oblique, eye level, a night frame with the emission on, and orthographic close-ups across panel joints at band joints, front-lit and raking, and of the corner. No seam across or down at any stretch; the bond runs on unbroken across every joint and the half-brick offsets hold; the concrete band and flashing read as a floor line between bands and under the buildings; the brick post reads as the brick wrapping the corner.
- The same podium under `rivitalo_two_storey`, `rivitalo_brick_gable`, `parturi_brick_pyramid`, `kampaamo_tile_corner` and `lippakioski_corner_glazed` on a 12 % street. The brick base reads as the building's own base storey under the brick terraces and the barber's, and as a retaining base under the timber terrace and the kiosk.
- A mip-3 stress render of the 12 % wall (`review_atlas_mips.py` textures). No seam; a texel of white-frame halo round the windows.
- The catalog preview and `variants.png` (day/night, the three colours).

Pending in the consumer: the panels' laying and stretch, depth fighting where a door's or garage's top meets a panel's top face, mip filtering with its own sampler, the extra colours (only the default is drawn yet), the kit's pairing in `CATALOG.md` (not yet added).

## Tooling versions

Blender 5.3.0 (hash 02f0899d78e3), headless; the MCP addon was not used. System Python 3 with numpy 2.5.5, scipy 1.18.1, Pillow 13.0.0 for the atlas.
