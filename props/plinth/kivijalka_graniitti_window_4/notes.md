# kivijalka_graniitti_window_4

## Style brief

A 4.000 m panel of coursed granite with two cream painted cross windows, each 1.20 x 1.40 m, centred at x −1.0 and +1.0, sill 0.90, head 2.30: a fixed post and transom, two casements below each with one glazing bar, two top lights; a dressed sill stone under each, a dressed lintel stone over it, dressed returns at its jambs.

One piece of `kivijalka_graniitti`, the coursed granite plinth storey kit: the base storey the consumer hangs in 3.000 m bands, panel by panel, from the plan-bounds rectangle of a building raised above a sloping street, the ground hiding each band's lower part. The kit reads as a retaining base storey under any building, not as one building's wall: the Finnish town base of about 1880–1930, grey granite split into rock-faced (lohkopinta) blocks laid in level courses 0.25–0.40 m tall, each face pitched up 14–26 mm from a drafted margin, in wide light grey pointing; block lengths 0.38–1.25 m, a few warmer and darker stones among them, a town's soot film, darker joints with a little moss, sparse lichen on the split faces and runs under the projecting stones at the catalog's moderate weathering. A dressed (bush-hammered) cap course 0.300 m tall tops every band as its water table and reads as the floor line between two stacked bands and as the podium's edge under a building. The openings are cut in the coursing as a mason sets them: a dressed sill stone and lintel stone at each window and dressed returns at its jambs, cream painted cross windows (a fixed post and transom), iron-barred cellar lights under the cap; the street door (boarded, strap-hinged) and the optional carriage doors stand in dressed granite surrounds, which carry nothing that must line up with the coursing.

Generic: no lettering, brands or real building; no circles or arches on the panels (the consumer stretches a wall's panels 0.92–1.08 in x, a 1.0 m block becoming 0.92–1.08 m); the round strap ends and nail heads are on the door and garage, which are never stretched.

## Category and secondary use

`props/plinth/`, the plinth storey pieces; kit `kivijalka_graniitti` (eight pieces: `wall_4`, `wall_1`, `window_4`, `window_2`, `cellar_4`, `door`, `post` and the optional `garage`), the third of the five approved kits on the same meshes. No secondary use.

## Footprint

LOD0 bounds (glTF, metres): x -2.000 … 2.000, y 0 … 3.000, z 0 … 0.100, so 4.000 x 0.100 x 3.000 m, exact to 1 mm against `scripts/plinth_kit.py`'s role table. Sill 0.90 m (waist height of the 1.8 m figure), head 2.30 m: the windows of a storey that stands clear; the door leaf beside them is 2.11 m.

Facts sidecar footprint (plan outline at ground level, glTF [x, z]): (−2.000, 0), (2.000, 0), (2.000, 0.100), (−2.000, 0.100).

## Construction

Built by `scripts/plinth_kit.py`, which holds every kit's layout, atlas, solids, checks and facts; `build.py` names the piece and nothing else (`plinth_kit.piece_asset("kivijalka_graniitti_window_4", HERE)`). Kit: `kivijalka_graniitti` (`plinth_kit.KITS`): panel finish `graniitti_wall()`, its own painters in the kit's hooks (`graniitti_window()`, `graniitti_door()`, `graniitti_garage()`, `graniitti_post()`) and in its shared-region parts (`graniitti_reveal()`, `graniitti_lining()`, `graniitti_sill()`, `graniitti_door_side()`, `graniitti_steps()`; `graniitti_drip()` paints nothing, the sill stones being the wall's), its own layout check (`graniitti_problems()`, run with `check_layout()` before every bake and build) and its glass base (`GR_GLASS`). The mesh and UVs are kit 1's (`kivijalka_betoni`), the same solids for every kit: only the textures differ.

- **Pivot (attachment point):** on the mounting plane z = 0, at the bottom centre of the piece's width; nothing lies behind the plane. Authored (`asset_build.Asset(pivot=(0, 0, 0))`), not the plan's centre.
- **Front:** glTF +Z (Blender −Y), the face toward the street.
- **Solid:** The front split at x = 0 into two faces, each on the whole 2 m window region (window_2's), each with one opening; per opening a sloping sill (the top of the sill stone), two jambs, a head and the closing face (the frame plane at z 0.030), all on the atlas. 48 triangles, the role's ceiling exactly.
- Closed shell, back and bottom faces included; written with `shell_build.Builder`, welded, triangulated and checked closed (every edge on two faces, no zero-area face) in `plinth_kit.build_lod()`.
- Parameters: panel face z 0.100; bed joints at 0.000, 0.320, 0.620, 0.870, 1.160, 1.444, 1.740, 2.016, 2.300 and 2.700 (`GR_BEDS`), the cap from 2.700 to 3.000; pointing 0.018 m; split blocks 0.38–1.25 m, cap stones 0.40–1.60 m, vertical joints of neighbouring courses at least 0.15 m apart, nothing an opening leaves of a block under 0.25 m; window 1.20 x 1.40 m at sill 0.90, closing face z 0.030 (reveal 0.07 m), its sloping sill from 0.870 at the face; cellar light 0.80 x 0.50 m, head 2.70; door surround z 0.200, leaf z 0.110, treads 0.130 to z 0.460, sill 0.600; garage opening 2.50 m to a 2.45 m head, doors z 0.110, sill 0.300, slab top 0.320; post 0.120 square.

### Openings

Two, centred at x −1.000 and +1.000: each a cross window, 1.200 wide x 1.400 high, sill 0.900 (the frame's foot), head 2.300; reveal 0.070 deep (closing face at z 0.030), its foot the sloping top of the sill stone from 0.870 at the panel's face; a 0.055 m frame, a fixed post and a transom 0.070 m wide (the transom's centre 0.980 over the frame's foot, y 1.880), two casements under it each with one glazing bar at mid height, two top lights over it. The dressed sill stone 0.620–0.870, the lintel stone 2.300–2.700, both 1.50 m long and centred.

Opening zones (`plinth_kit.opening_zone_problems()`, run by `plinth_kit.py check` and every build): cellar lights wholly at y >= 1.80, full windows' sills at y >= 0.90, nothing that must be seen in a panel's bottom 0.30 m. This piece passes; the sill stone (from 0.620) is wall, not opening.

### Coursing

Ten courses on fixed bed joints, the same in every panel region, set by the shared openings: the windows' sill face at 0.870 and head at 2.300 and the cellar lights' head at 2.700 each fall on a bed. Upward from the band's foot: two courses (0.320, 0.300 m), the sill course (0.620–0.870, the window's sill stone), five window courses (0.290, 0.284, 0.296, 0.276, 0.284 m; the fourth, 2.016–2.300, holds the cellar light's sill stone), the lintel course (2.300–2.700, 0.400 m, the window's lintel stone), and the dressed cap (2.700–3.000). `graniitti_problems()` checks the beds against the openings, every course 0.24–0.41 m tall, the block lengths, the 0.15 m stagger between neighbouring courses (counting only joints that show), what an opening may leave of a block, the dressed stones' ears and centring, and the placed warm and dark stones; it runs before every bake and build.

### Coursing at the openings

Each window has a dressed sill stone 1.50 m long (0.25–1.75 m into its 2 m region, 0.15 m past each jamb) in the sill course, its top at 0.870 the panel-face edge of the sloping sill, and a dressed lintel stone of the same length and placing, 0.400 m tall, from the head to the next bed; both centred on the opening. The split blocks of the five window courses return dressed for 0.10 m beside each jamb (the block's squared end), and each course's joints either lie inside the opening or leave at least 0.25 m of block before a jamb, so no sliver of stone shows beside a window.

### Cap course

The band's top 0.300 m is a dressed (bush-hammered) granite cap course, stones 0.40–1.60 m long in the same pointing, their faces 8 mm over the pointing, flatter and lighter than the split faces, the top arris weathered round (4 mm over about 15 mm); the panel's top face is on a granite patch. It reads as the water table of an old base: a floor line between two stacked bands and the podium's edge under any building, and gives the next band's first course a level bed. Runs of soot under it on the split faces below; the cap itself stays cleaner.

### Tiling

Every panel region of the atlas is a function of (u, v) in metres: v wraps with the 3.000 m storey (the gutters under a region hold the cap of the band below, those over it the foot of the band above) and u with the region's width (the side gutters hold what the neighbour at a joint shows). Every course has one stone across every panel joint, a straddler whose ends lie the same distances either side of the joint at every joint of every region (`GR_JOINTS`), so blocks run unbroken across any panel edge in any order; between the straddlers each region lays its own lengths. A straddler's tone and bulge are hashed from its course alone, the same at every joint; every other block's tone (±12 %) and bulge from its index and course. The texture noises are the region's own field blended near the joints into one field all regions share on a 1 m period (`Surface.noise()`); noises whose x scale approaches the module fade to their mean toward the joints. The warm and dark stones are placed, not hashed (`GR_KINDS`: three warm and two dark in the 4 m wall region's 1–4 m, none touching), since the 2 m window and cellar regions repeat under every opening and an odd stone there would make a row of them along a wall. Down: the band above's first course sits on the band below's cap. `wall_1` is the first metre of `wall_4`'s region and `window_2` the window region whole; `window_4` and `cellar_4` sample their 2 m regions twice. Measured on the atlas: the three texel columns either side of every joint agree across the wall, window and cellar regions to 1/255 in albedo and ORM and 0 in the normal map, and the gutters across the storey wrap match the band's other end to 1/255. Checked on the test walls (Review status).

## Per-tier triangle counts

| Tier | Triangles | Ceiling (`prop_plinth`, window_4) |
| --- | --- | --- |
| `LOD0` | 48 | 48 |

One tier: a plinth piece is already its simplest form (CLAUDE.md, Props). The same count as `kivijalka_betoni_window_4` and `kivijalka_tiili_window_4`: the kits share their meshes. Geometry only for the shape and depth that read: the reveals, the proud surround, the steps; the coursing, split faces, dressed stones, cap, window bars, iron bars and door hardware are texture.

## LOD review

One tier, no switches. Reviewed on the assembled test walls and under four catalog buildings at the review camera (perspective, 50° vertical FOV, 1920 x 1080; noon sun, the review environment of `scripts/review_asset.py`), face-on, oblique and at eye level from the pavement, plus orthographic close-ups at about 19 px a texel (Review status). The consumer culls and draws the one tier at every distance; mip filtering was stress-tested at mip 3 (1/8 resolution) on the assembled 12 % wall: no panel seam appears; the courses soften to level bands with a darker line under each (the split faces' shaded lower margins), which keeps the coursing legible; the cap course stays a lighter band that marks the floor; the cream window frames bleed about a texel of halo onto the stone round them, as the other kits' white frames do; the boarded doors merge to a flat red-brown.

## Interior geometry

The back face on the mounting plane and the bottom face are kept by contract (closed shells): they face the ground or the band below, or lie against the consumer's wall face, and are never seen. No buried partitions.

## Known simplifications

- the coursing, pointing, split faces, margins and dressed stones are painted (the split faces about 30 mm over the pointing, in the normal map), on a flat face: the silhouette at a panel's end and at the band's top is straight, not the ragged edge a real rock-faced wall shows; the panel's top face is on a granite patch
- every panel joint falls inside a stone that crosses it: the meshes' ends are flat, so the stone continues in the texture of the next panel, whatever it is
- the sill and lintel stones cannot project past the panel's face (the bounds are exact at z 0.100): they are painted dressed and flush, the sill stone's top is the reveal's sloping floor; glazing bars, sashes, the transom and the iron bars are texture on the closing face

## Texture set

The kit's one atlas, 512 x 512 at 64 texels/m, painted once by `python3 scripts/plinth_kit.py export props/plinth/kivijalka_graniitti_*` and written into each piece's `export/` under the piece's name (albedo per variant, ORM, normal, and emission on the glazed pieces). The layout is kit 1's, so the meshes and UVs are shared: three panel regions (the 4 m wall, the 2 m window and the 2 m cellar regions) and the door, garage, reveal, sill and slab regions with 4 px of continuation or bleed round every region and 8 px between any two. Supersampling `atlas.SS` = 4, box-filtered in linear light; `atlas.pad()` last, the roughness offsets carried with it.

Layout (px, V up): wall 4..260 x 4..196; window 268..396 x 4..196; door side 404..433 x 4..196; reveal strip 442..450 x 4..172; blank, cap-top and cast patches at x 458, 474, 490; cellar 4..132 x 204..396; garage front 140..332 x 204..377; door front 340..442 x 204..358; steps 340..442 x 366..427; garage slab (`door_floor.py`) 140..300 x 385..392; window sill 140..217 x 401..407; post 452..460 x 204..396; the door's lining strip 468..476 x 204..354; soffit patch 484..492 x 204..212.

The granite is painted by `graniitti_wall()` on the region's (u, v) in metres: the courses of `GR_BEDS`, each block between the joints of `GR_JOINTS`; a split face rising from a drafted margin 12–30 mm wide (its width wandering along the arris) with lumpy relief, a dressed face on the cap, sill and lintel stones and on the 0.10 m jamb returns; the grain (dark mica and hornblende specks, light feldspar and quartz specks, a faint mottle), sparse glints of mica in the roughness. Relief in the height channel (metres, over the pointing): the margin's face 6 mm, the split face a further 14–26 mm by block with ±5.5 mm lumps and fine tool marks; dressed faces 8 mm with a 0.3 mm stipple, the cap's top arris rounded 4 mm; the pointing 1.5 mm with a little texture; window frame 14 mm, sashes 8 mm, putty bead 5 mm, iron bars 22 mm; the door's boards 6–10 mm with V-grooves, frame 12 mm, strap hinges 14 mm, nails 17 mm, lever 40 mm; the carriage doors' boards 6–10 mm, cover strip 15 mm, straps 16 mm, handle 30 mm; the surrounds' dressed faces 6 mm with a 25 mm chamfer at the door's arris and 14 mm joints. Weathering (`scripts/weathering.py` fields, the catalog's moderate level): a town's soot film and specks, darker joints with a little moss, sparse lichen on the split faces, a dark band and runs under the cap, a dark run under each sill stone with streaks from its ends, rain wash, dust in the cavities; on the door and garage rust on the iron, kicked-up dirt and handle grime, the bases darker at their foot; on the treads trodden dirt and a paler worn path; nothing on the panels follows height from the ground.

Unique textures per piece: 4 PNGs at 512 on the unglazed pieces (albedo `grey_granite` and `red_granite`, ORM, normal), 5 on the glazed ones (and the emission), byte-identical across the kit's pieces; the two albedos share the ORM, normal and emission.

## Glazing treatment

Opaque glass on the closing face, painted by `glazing.rooms()` on the finished albedo from the base (56, 61, 64) sRGB (`GR_GLASS`, `glazing.BASE` lifted an eighth: at the shared base the cross windows' many small lights drew darker room levels than the other kits' two big panes and their mean fell to sRGB 46, red 44, under the band's 45). Measured over the fully covered glass texels: mean sRGB (48, 52, 54), 51.5 over the channels, panes from about 41 to 69 (5th–95th percentile) as their rooms vary; the same in both variants. Darker than its casing in both: the cream frames measure about (190, 185, 170). Roughness 0.08, metallic 0 (ORM). The validator's measure: glass sRGB 51, linear 0.029, 0.28x trim, in both variants. Glazing bars, sashes, the transom and the cellar lights' iron bars are texture.

## Variant list

- `grey_granite` (default): split blocks (122, 121, 118) sRGB, the placed warm stones (132, 124, 119) and dark blue-grey stones (97, 98, 100), dressed stone (140, 138, 133), cap top (132, 130, 126), pointing (166, 164, 158): the grey granite of the old town bases.
- `red_granite`: split blocks (136, 102, 91), warm (148, 108, 94), dark (110, 92, 88), dressed (152, 122, 111), cap top (144, 116, 106), pointing (168, 162, 154): the red-brown coastal granite on the same maps.

Common to both: cream window paint (198, 192, 176), brown-red oxide door and carriage doors (96, 54, 44) with their frame (74, 46, 38), black iron (42, 41, 40), glass base (56, 61, 64) under `glazing.rooms()`. One finish per kit is the contract's; `red_granite` is an optional extra colour, nearly free (one more albedo on the same ORM, normal and emission). The consumer draws only the default (`grey_granite`) for now.

## Night lighting

`export/kivijalka_graniitti_window_4_emission.png`, the kit's mask: the glass only, each pane its own lit room by `glazing.night_rooms()`, neutral grey; frames, iron bars, walls and doors black. Bound as `emissiveTexture` on the one tier with the factor zero (`window_emission`), so the piece ships unlit; reference lit factor `LIT_FACTOR` (1.0, 0.55, 0.23) in `variants.png` and the test wall's night frame. Control: per piece, one factor for all its panes; the consumer owns intensity, colour and schedule. No light spill simulated.

## Export

One material, `kivijalka_graniitti_window_4`, on the one tier: albedo → `baseColorTexture`, ORM → `metallicRoughnessTexture` and `occlusionTexture`, normal → `normalTexture` at scale 1, emission → `emissiveTexture` (factor 0); external PNGs, no `bufferView` (checked by the validator). glTF export by `asset_build.export_all()`: GLB, selection only, +Y up, modifiers applied, keep original textures, no cameras or lights; then `strip_embedded_images()` and the emission factor rewritten to zero.

Rebuild from the repository root, textures first (system Python with scipy and Pillow), then the piece in Blender:

```bash
python3 scripts/plinth_kit.py export props/plinth/kivijalka_graniitti_*
blender --background --python props/plinth/kivijalka_graniitti_window_4/build.py
blender --background --python props/plinth/kivijalka_graniitti_window_4/build.py -- facts
```

Facts sidecar `export/kivijalka_graniitti_window_4.model.json`: version 4, hero false, no storeys, dwellings 0, no doors, the footprint above, bounds from LOD0.

## Review status

Done here:

- `scripts/validate_asset.py props/plinth/kivijalka_graniitti_window_4 prop_plinth`: 0 FAIL; the one WARN is the sidecar's `source.dirty` (written from an uncommitted tree; rewrite with `build.py -- facts` after the commit).
- Mesh and UVs identical to `kivijalka_betoni`'s and `kivijalka_tiili`'s same piece (positions, normals, UVs and indices compared in the GLBs).
- `plinth_kit.py check` and `graniitti_problems()`: no problem (the beds on the openings, course heights, block lengths, the 0.15 m stagger, no sliver at a jamb, the sill and lintel stones centred with 0.15 m ears, the placed stones).
- The atlas's panel edges measured: the three texel columns either side of every joint agree across the three panel regions to 1/255 in albedo and ORM and 0 in the normal map; the storey wrap to 1/255.
- Test walls from the exported LOD0 files by `scripts/review_plinth_wall.py` (`review/review_2026_12_01/graniitti/r2/`): three stacked bands of panels laid by the consumer's rule on an 8 %, a 12 % and a 25 % street, the front wall stretched 0.92 and the side 1.08, a corner closed by posts, the door hung by its sill over a wall panel and over a window panel, the garage on the 8 % street, a 1.8 m figure; face-on, oblique, eye level, a night frame with the emission on, and orthographic close-ups across panel joints at band joints, front-lit and raking, and of the corner. No seam across or down at any stretch: the stones that cross the joints run on unbroken and the courses stay level across every joint and band; the cap reads as a floor line between bands; the dressed quoins of the post read as the corner. Under raking light the split faces' pitched ends throw near-black shadows at one end of each block, as a real rock face does; front-lit they read as pillowed blocks with a shaded lower margin.
- The same podium under `rintamamiestalo_side_entry`, `brick_clocktower_hall`, `rivitalo_two_storey` and `parturi_brick_pyramid` on a 12 % street. The granite base reads as the old town's retaining base under the timber house and the brick hall; under the barber's newer brick it reads as an older base than the building (a pairing question, not the kit's).
- A mip-3 stress render of the 12 % wall (`review_atlas_mips.py` textures). No seam; a texel of cream-frame halo round the windows.
- The catalog preview and `variants.png` (day/night, the two colours).

Weaknesses kept: the 2 m window and cellar regions repeat their few stones of their own under every opening (inherent in one region per role); the panels' silhouette is straight where a real rock-faced wall's is ragged; the post is a narrow dressed strip where a real quoin is wider.

Pending in the consumer: the panels' laying and stretch, depth fighting where a door's or garage's top meets a panel's top face, mip filtering with its own sampler, the extra colour (only the default is drawn yet), the kit's pairing in `CATALOG.md` (not yet added).

## Tooling versions

Blender 5.3.0 (hash 02f0899d78e3), headless; the MCP addon was not used. System Python 3 with numpy 2.5.5, scipy 1.18.1, Pillow 13.0.0 for the atlas.
