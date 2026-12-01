# kivijalka_pesubetoni_window_4

## Style brief

A 4.000 m panel of two 2.000 m washed-aggregate elements, each with one brown timber window 1.20 x 1.40 m centred at x −1.0 and +1.0, sill 0.90, head 2.30: a louvred vent panel 0.18 m wide at the left, a fixed post, one fixed light in its sash over the rest; a galvanised sheet sill.

One piece of `kivijalka_pesubetoni`, the exposed-aggregate precast plinth storey kit: the base storey the consumer hangs in 3.000 m bands, panel by panel, from the plan-bounds rectangle of a building raised above a sloping street, the ground hiding each band's lower part. The kit reads as a retaining base storey under any building, not as one building's wall: the Finnish precast base of about 1965–1990, storey-high concrete elements whose face was washed back to its gravel, light grey and white stones 6–11 mm with sparse dark grains 10–17 mm, between thin grey elastic sealant joints 15 mm wide, horizontal at every band's top and foot and vertical at every panel edge. The washed field runs to a square edge: only a narrow smooth arris strip (9 mm) lines each joint and each opening, and the reveals are smooth cast. The openings are the era's: varnished brown timber windows of one fixed light beside a narrow louvred vent panel, on a light galvanised sheet sill; cellar lights of the same make at their own size; a glazed street door in a muted blue-grey painted metal frame with a solid sheet kick panel and a vent grille, a black pull bar, under a canopy with a sheet fascia, in a washed surround on smooth precast steps; the optional garage an up-and-over door clad in stained boards laid in a chevron. Weathering at the catalog's moderate level: a film of dirt that lodges in the matrix between the stones, runs from each element's top joint and from the sill ends, sparse algae in the field; nothing that follows the ground.

Generic: no lettering, brands or real building; no circles or arches on the panels (the consumer stretches a wall's panels 0.92–1.08 in x; the gravel is fine enough that the stretch does not show); the round lock cylinder is on the door, which is never stretched.

## Category and secondary use

`props/plinth/`, the plinth storey pieces; kit `kivijalka_pesubetoni` (eight pieces: `wall_4`, `wall_1`, `window_4`, `window_2`, `cellar_4`, `door`, `post` and the optional `garage`), the fourth of the five approved kits on the same meshes. No secondary use.

## Footprint

LOD0 bounds (glTF, metres): x -2.000 … 2.000, y 0 … 3.000, z 0 … 0.100, so 4.000 x 0.100 x 3.000 m, exact to 1 mm against `scripts/plinth_kit.py`'s role table (validator). Sill 0.90 m (waist height of the 1.8 m figure), head 2.30 m: the windows of a storey that stands clear; the door leaf beside them is 2.11 m.

Facts sidecar footprint (plan outline at ground level, glTF [x, z]): (−2.000, 0), (2.000, 0), (2.000, 0.100), (−2.000, 0.100).

## Construction

Built by `scripts/plinth_kit.py`, which holds every kit's layout, atlas, solids, checks and facts; `build.py` names the piece and nothing else (`plinth_kit.piece_asset("kivijalka_pesubetoni_window_4", HERE)`). Kit: `kivijalka_pesubetoni` (`plinth_kit.KITS`): panel finish `pesubetoni_wall()` (the gravel by `_pb_stones()`, the element faces by `_pb_paint_element()`), its own painters in the kit's hooks (`pesubetoni_window()`, `pesubetoni_door()`, `pesubetoni_garage()`, `pesubetoni_post()`) and in its shared-region parts (`pesubetoni_lining()`, `pesubetoni_drip()` (the first kit's `paint_sill_drip()` on the kit's face ids), `pesubetoni_door_side()`, `pesubetoni_steps()`; the reveal strip and the sheet sill are the first kit's), and its own layout check (`pesubetoni_problems()`, run with `check_layout()` before every bake and build). The mesh and UVs are kit 1's (`kivijalka_betoni`), the same solids for every kit: only the textures differ.

- **Pivot (attachment point):** on the mounting plane z = 0, at the bottom centre of the piece's width; nothing lies behind the plane. Authored (`asset_build.Asset(pivot=(0, 0, 0))`), not the plan's centre.
- **Front:** glTF +Z (Blender −Y), the face toward the street.
- **Solid:** The front split at x = 0 into two faces, each on the whole 2 m window region (window_2's), each with one opening; per opening a sloping sheet sill, two jambs, a head and the closing face (the frame plane at z 0.030), all on the atlas. 48 triangles, the role's ceiling exactly.
- Closed shell, back and bottom faces included; written with `shell_build.Builder`, welded, triangulated and checked closed (every edge on two faces, no zero-area face) in `plinth_kit.build_lod()`.
- Parameters: panel face z 0.100; element joints at every panel edge and at the band's top and foot, sealant 0.015 m (half on each element) 6 mm behind the face, a 9 mm smooth arris strip beside it, a 7 mm strip round each opening; the washed matrix 3.5 mm behind the smooth faces; fine gravel on a 0.010 m lattice, radii 0.36–0.62 of a cell, elongated up to 1.55:1, standing half its radius over the matrix; a sparse coarse layer on a 0.050 m lattice (42 % of cells), radii 0.11–0.17 of its cell, mostly dark; window 1.20 x 1.40 m at sill 0.90, closing face z 0.030 (reveal 0.07 m), sheet sill falling 0.030 to the face; cellar light 0.80 x 0.50 m, head 2.70; door surround z 0.200, leaf z 0.110, treads 0.130 to z 0.460, sill 0.600; garage opening 2.50 m to a 2.45 m head, door z 0.110, sill 0.300, slab top 0.320; post 0.120 square.

### Openings

Two, centred at x −1.000 and +1.000: each 1.200 wide x 1.400 high, sill 0.900 (the frame's foot), head 2.300; reveal 0.070 deep (closing face at z 0.030), its foot the galvanised sheet sill sloping from 0.870 at the panel's face, its nose 0.028 m down the face with 0.025 m ears. Each: a 0.055 m frame; the louvred vent panel from 0.055 to 0.235 m in from the left jamb (blades 0.034 m apart over dark slots); a fixed post 0.050 m; the sash 0.050 m round one fixed light 0.810 x 1.225 m (u 0.335–1.095, from 0.125 over the frame's foot). The washed field runs to the opening's 7 mm smooth arris strip.

Opening zones (`plinth_kit.opening_zone_problems()`, run by `plinth_kit.py check` and every build): cellar lights wholly at y >= 1.80, full windows' sills at y >= 0.90, nothing that must be seen in a panel's bottom 0.30 m. This piece passes.

### Elements and joints

Every panel edge is an element joint, painted half on each side: 7.5 mm of grey elastic sealant, slightly concave, 6 mm behind the face, then a 9 mm smooth arris strip rounded toward the joint, then the washed field. Any two edges that meet therefore make one 15 mm joint between two strips, whatever the panels; the band's top and foot are painted the same way, so stacked bands meet on one horizontal joint and the band's top reads as the floor line and as the podium's edge under a building. `wall_4` is two elements (1 m and 3 m, the joint at 1 m being `wall_1`'s right edge), `window_4` and `cellar_4` two of 2 m, `window_2` one; the post carries the other half of the joint on both its faces. The openings have a 7 mm smooth arris strip and smooth cast reveals; the field runs to it, as in the era's washed elements, which have no wide smooth margins.

### Washed gravel

`_pb_stones()` lays two layers of stones over the region's (u, v) in metres: a dense fine layer, one stone a 0.010 m cell (6–11 mm, jittered, elliptical, turned at random; 42 % grey, 33 % white, 11 % light warm, 4 % pink, 10 % dark by count), and a sparse coarse layer on a 0.050 m lattice (10–17 mm, 70 % dark), the higher stone taking a sample; each stone's kind and tone (±14 %) is hashed from its cell. The cells wrap with the region's width and the storey, so a region tiles in u and v; the stones need no blending at the joints because only the smooth strips meet there. The matrix between them (`ID_WALL`) is cement and fine sand, shadowed (AO 0.76–0.82) and rougher (0.95) than the stones (0.58–0.76). At 64 texels a metre a texel holds one or two stones: near it reads as a fine salt-and-pepper grain with dark specks, far as a light, slightly warm grey.

### Tiling

Every panel region of the atlas is a function of (u, v) in metres: v wraps with the 3.000 m storey (the gutters under a region hold the top of the band below, those over it the foot of the band above) and u with the region's width (the side gutters hold what a neighbour at a joint shows, the joint's other half). The texture noises (the element's broad cloud and wash depth, the weathering) are the region's own field blended near the joints into one field all regions share on a 1 m period (`Surface.noise()`), those whose x scale approaches the module fading to their mean. `wall_1` is the first metre of `wall_4`'s region and `window_2` the window region whole; `window_4` and `cellar_4` sample their 2 m regions twice. Measured on the atlas: the edge texel column at every joint of the wall, window and cellar regions (the 4 m region's 1 m joint included) agrees across them to 1/255 in albedo, 2/255 in ORM and 8/255 in the normal map (the first stones begin inside that texel); beyond it each element's field is its own, behind the joint. Checked on the test walls (Review status).

## Per-tier triangle counts

| Tier | Triangles | Ceiling (`prop_plinth`, window_4) |
| --- | --- | --- |
| `LOD0` | 48 | 48 |

One tier: a plinth piece is already its simplest form (CLAUDE.md, Props). The same count as the other kits' `window_4`: the kits share their meshes. Geometry only for the shape and depth that read: the reveals, the proud surround, the steps; the gravel, joints, arris strips, windows, louvres and door and garage detail are texture.

## LOD review

One tier, no switches. Reviewed on the assembled test walls and under four catalog buildings at the review camera (perspective, 50° vertical FOV, 1920 x 1080; noon sun, the review environment of `scripts/review_asset.py`), face-on, oblique and at eye level from the pavement, plus orthographic close-ups at about 19 px a texel, and on a 32 m run of identical panels near (4 m) and far (120 m) (Review status). The consumer culls and draws the one tier at every distance; mip filtering was stress-tested at mip 3 (1/8 resolution) on the assembled 12 % wall and on the long run: no panel seam appears; the gravel averages to an even light grey with only the faint broad cloud of each element left, as washed concrete reads at range; the 15 mm joints fade to faint lines (at mip 3 a texel is 0.125 m), so far away the element grid is carried by the band joints' shading and the openings; the brown window frames bleed about a texel of halo onto the field, as the other kits' frames do; the door and garage keep their colours.

## Interior geometry

The back face on the mounting plane and the bottom face are kept by contract (closed shells): they face the ground or the band below, or lie against the consumer's wall face, and are never seen. No buried partitions.

## Known simplifications

- the gravel, matrix, sealant joints and arris strips are painted (the stones up to about 3 mm over the matrix, the matrix 3.5 mm behind the smooth faces, the sealant 6 mm, in the normal map), on a flat face: the joints do not cut the silhouette at a panel's end or the band's top
- every panel edge is an element joint, so elements are as wide as the panels the consumer lays (1, 2, 3 or 4 m), where a real base's elements are 2.4–3.6 m; `wall_4` carries a joint 1 m from its left because `wall_1` is the first metre of its region
- the real bases of the era often had a smooth or painted plinth strip at their foot; the ground cuts these bands at any height, so the kit has none
- the frames, louvres, sash, glazing bead and sheet sill's nose are texture on the closing face and the panel; the louvres are opaque (dark slots, no see-through)

## Texture set

The kit's one atlas, 512 x 512 at 64 texels/m, painted once by `python3 scripts/plinth_kit.py export props/plinth/kivijalka_pesubetoni_*` and written into each piece's `export/` under the piece's name (albedo per variant, ORM, normal, and emission on the glazed pieces). The layout is kit 1's, so the meshes and UVs are shared: three panel regions (the 4 m wall, the 2 m window and the 2 m cellar regions) and the door, garage, reveal, sill and slab regions with 4 px of continuation or bleed round every region and 8 px between any two. Supersampling `atlas.SS` = 4 (3.9 mm samples, so a stone is drawn over several samples before the box filter), box-filtered in linear light; `atlas.pad()` last, the roughness offsets carried with it.

Layout (px, V up): wall 4..260 x 4..196; window 268..396 x 4..196; door side 404..433 x 4..196; reveal strip 442..450 x 4..172; blank, top and cast patches at x 458, 474, 490; cellar 4..132 x 204..396; garage front 140..332 x 204..377; door front 340..442 x 204..358; steps 340..442 x 366..427; garage slab (`door_floor.py`) 140..300 x 385..392; window sill 140..217 x 401..407; post 452..460 x 204..396; the door's lining strip 468..476 x 204..354; soffit patch 484..492 x 204..212.

Relief in the height channel (metres, from the smooth faces): stones up to about +0.5 mm over the faces' plane from the matrix at −3.5 mm (each half its radius proud), the matrix's sand ±0.5 mm; the sealant −6 mm, slightly concave; the arris strips rounded 3 mm down to the joint or opening over their first 4 mm; window frame 16 mm, sash 10 mm, louvre blades 4–14 mm leaning out at their foot over flat slots, glazing bead 4 mm; the sheet sill's nose 6–10 mm; the door's leaf 8–12 mm, light bead 16 mm, kick panel 6–8 mm, grille 10 mm with slots at 4 mm, pull bar 50 mm on 30 mm stand-offs, lock 14 mm; the canopy fascia 4–6 mm; the garage boards 6–10 mm with 4 mm V-grooves, cover strip 15 mm, handle 34 mm. Weathering (`scripts/weathering.py` fields, the catalog's moderate level): a film of dirt and specks thicker in the matrix (+0.06), runs from each element's top joint, a dark run under each sheet sill with streaks from its ends, sparse algae in the field, rain wash, dust in the cavities; on the door and garage kicked-up dirt and handle grime; on the treads trodden dirt and a paler worn path; nothing on the panels follows height from the ground.

Unique textures per piece: 5 PNGs at 512 (albedo `grey_gravel` and `brown_gravel`, ORM, normal, emission), byte-identical across the kit's pieces; the two albedos share the ORM, normal and emission.

## Glazing treatment

Opaque glass on the closing face, painted by `glazing.rooms()` on the finished albedo from the base (55, 59, 63) sRGB (`PB_GLASS`, `glazing.BASE` lifted a tenth: at the shared base the one big light per window drew a mean of sRGB (45, 48, 50), its red on the band's 45 floor). Measured over the fully covered glass texels: mean sRGB (49, 52, 56), 52.4 over the channels, panes from about 37 to 70 (5th–95th percentile) as their rooms vary; the same in both variants. Darker than its casing: the brown frames measure about (100, 68, 48), the door's blue-grey frame about (85, 98, 107). Roughness 0.08, metallic 0 (ORM). The validator's measure: glass sRGB 52, linear 0.031, 0.28x trim (`grey_gravel`), 0.31x (`brown_gravel`). The louvres, bead and sash are texture.

## Variant list

- `grey_gravel` (default): matrix (176, 175, 170) sRGB, stones grey (158, 158, 156), white (210, 209, 204), light warm (178, 170, 158), pink (172, 148, 138), dark (50, 50, 52); smooth faces (180, 179, 174); measured field mean sRGB (163, 161, 156): the light grey natural gravel of the era's washed elements.
- `brown_gravel`: matrix (156, 146, 132), stones (136, 126, 114), (186, 176, 160), (140, 112, 86), (150, 106, 84), (66, 58, 52); smooth faces (168, 160, 148); field mean sRGB (144, 132, 119): a brown sea-bed gravel on the same maps.

Common to both: varnished brown timber windows and louvres (104, 68, 44), galvanised sheet sills, kick panel and canopy fascia (150, 151, 148), the door's muted blue-grey paint (84, 100, 110), black pull bar and handle (40, 40, 40), stained garage boards (118, 84, 56) in a brown frame (72, 58, 48), grey sealant (112, 112, 109), glass base (55, 59, 63) (`PB_GLASS`) under `glazing.rooms()`. One finish per kit is the contract's; `brown_gravel` is an optional extra colour, nearly free (one more albedo on the same ORM, normal and emission). The consumer draws only the default (`grey_gravel`) for now.

## Night lighting

`export/kivijalka_pesubetoni_window_4_emission.png`, the kit's mask: the glass only (window, cellar and door lights), each pane its own lit room by `glazing.night_rooms()`, neutral grey; frames, louvres, walls and doors black. Bound as `emissiveTexture` on the one tier with the factor zero (`window_emission`), so the piece ships unlit; reference lit factor `LIT_FACTOR` (1.0, 0.55, 0.23) in `variants.png` and the test wall's night frame. Control: per piece, one factor for all its panes; the consumer owns intensity, colour and schedule. No light spill simulated.

## Export

One material, `kivijalka_pesubetoni_window_4`, on the one tier: albedo → `baseColorTexture`, ORM → `metallicRoughnessTexture` and `occlusionTexture`, normal → `normalTexture` at scale 1, emission → `emissiveTexture` (factor 0); external PNGs, no `bufferView` (checked by the validator). glTF export by `asset_build.export_all()`: GLB, selection only, +Y up, modifiers applied, keep original textures, no cameras or lights; then `strip_embedded_images()` and the emission factor rewritten to zero.

Rebuild from the repository root, textures first (system Python with scipy and Pillow), then the piece in Blender:

```bash
python3 scripts/plinth_kit.py export props/plinth/kivijalka_pesubetoni_*
blender --background --python props/plinth/kivijalka_pesubetoni_window_4/build.py
blender --background --python props/plinth/kivijalka_pesubetoni_window_4/build.py -- facts
```

Facts sidecar `export/kivijalka_pesubetoni_window_4.model.json`: version 4, hero false, no storeys, dwellings 0, no doors, the footprint above, bounds from LOD0.

## Review status

Done here:

- `scripts/validate_asset.py props/plinth/kivijalka_pesubetoni_window_4 prop_plinth`: 0 FAIL; the one WARN is the sidecar's `source.dirty` (written from an uncommitted tree; rewrite with `build.py -- facts` after the commit).
- `plinth_kit.py check` and `pesubetoni_problems()`: no problem (whole gravel cells across every region and the storey, washed field of at least 0.10 m between every opening and a joint, the vent panels, the door's light, kick panel, grille and pull bar).
- The atlas's joints measured: the edge texel column at every joint of the three panel regions agrees across them to 1/255 in albedo, 2/255 in ORM and 8/255 in the normal map.
- Test walls from the exported LOD0 files by `scripts/review_plinth_wall.py` (`review/review_2026_12_01/pesubetoni/r2/`): three stacked bands of panels laid by the consumer's rule on an 8 %, a 12 % and a 25 % street, the front wall stretched 0.92 and the side 1.08, a corner closed by posts, the door hung by its sill over a wall panel and over a window panel, the garage on the 8 % street, a 1.8 m figure; face-on, oblique, eye level, a night frame with the emission on, and orthographic close-ups across panel joints at band joints, front-lit and raking, and of the corner. Every panel edge meets its neighbour on one 15 mm sealant joint, across and down, at either stretch; under raking light the joints read recessed (a shadow on one lip) and the gravel as a fine grain; the post closes the corner with the same joint on both faces. The walls read as a 1970s element-built base: a grid of storey-high elements, a light speckled grey, brown louvred windows.
- The same podium under `rivitalo_two_storey`, `lippakioski_corner_glazed`, `parturi_brick_pyramid` and `brick_clocktower_hall` on a 12 % street: it reads as a retaining precast base under each; under the barber's 1960s–70s brick it fits its era, under the clocktower hall it is younger than the building (a pairing question, not the kit's). Beside the other three kits on the identical 12 % wall it reads as its own era at a glance: lighter, an element grid in place of courses or pour lines, brown louvred windows.
- A 32 m run (`review/review_2026_12_01/pesubetoni/r2/longrun/`): 8 `wall_4` at the foot, 16 `window_2` over them, 8 `cellar_4` on top, face-on, oblique, at eye level, 4 m and 120 m away. No stone pattern or weathering patch repeats conspicuously; the only rhythm is the elements' own (see the weaknesses).
- Mip-3 stress renders (`review_atlas_mips.py` textures) of the 12 % wall and of the long run: no panel seam; see LOD review.
- The catalog preview and `variants.png` (day/night, the two colours).

Weaknesses kept: every panel edge is a joint, so the elements are as wide as the panels the consumer lays, and a long run of `wall_4` shows a rhythm of a 1 m and a 3 m element (the joint 1 m from each panel's left, which `wall_1` needs), where a real base has elements of one width; the 2 m window and cellar regions repeat their gravel under every opening (not visible at this grain); the 15 mm joints fade to faint lines at mip 3; at night the louvres stay dark; the chevron garage door is the era's general type, not taken from a reference.

Pending in the consumer: the panels' laying and stretch, depth fighting where a door's or garage's top meets a panel's top face, mip filtering with its own sampler, the extra colour (only the default is drawn yet), the kit's pairing in `CATALOG.md` (not yet added).

## Tooling versions

Blender 5.3.0 (hash 02f0899d78e3), headless; the MCP addon was not used. System Python 3 with numpy 2.5.5, scipy 1.18.1, Pillow 13.0.0 for the atlas.
