# kivijalka_kuitusementti_door

## Style brief

The street door: a fully glazed aluminium leaf 1.00 x 2.11 m in a graphite frame, a long stainless pull bar and a kick plate, in a board-clad portal standing 0.10 m proud of the panels, with sheet corner profiles and a natural aluminium lining, under a slim steel canopy; two light precast steps over a board-clad base; sill 0.600.

One piece of `kivijalka_kuitusementti`, the dark-clad fibre-cement plinth storey kit: the base storey the consumer hangs in 3.000 m bands, panel by panel, from the plan-bounds rectangle of a building raised above a sloping street, the ground hiding each band's lower part. The kit reads as a retaining base storey under any building, not as one building's wall: the Finnish dark base storey of about 2000 to now, storey-high through-coloured fibre-cement boards in graphite on a ventilated batten frame, stacked in a grid with 10 mm open vertical joints (the black backing showing in them) at every panel edge and on the openings' jamb lines, colour-matched rivets on the battens, a sheet Z-flashing in each band's top joint (the floor line). The openings are the period's: single-light aluminium-clad windows and fixed cellar lights in dark graphite powder-coated frames, each opening lined with folded aluminium reveal flashings of the same coat that return 22 mm onto the board face, over a natural aluminium sheet sill; a fully glazed aluminium street door with a long stainless pull bar and a kick plate, in a board-clad portal with sheet corner profiles and a natural aluminium lining, under a slim steel canopy, on light precast steps over a board-clad base; the optional garage a light grey sectional door of flush steel sections in a graphite frame. Weathering at the catalog's moderate level: a thin dust film, paler rain runs from the Z-flashing and from the sill ends, faint fading of the through-colour in broad patches; nothing that follows the ground.

Generic: no lettering, brands or real building; no circles or arches on the panels (the consumer stretches a wall's panels 0.92–1.08 in x; the 14 mm rivet heads are a texel across, so the stretch does not show); the round lock cylinder is on the door, which is never stretched.

## Category and secondary use

`props/plinth/`, the plinth storey pieces; kit `kivijalka_kuitusementti` (eight pieces: `wall_4`, `wall_1`, `window_4`, `window_2`, `cellar_4`, `door`, `post` and the optional `garage`), the fifth and last of the five approved kits on the same meshes. No secondary use.

## Footprint

LOD0 bounds (glTF, metres): x -0.800 … 0.800, y 0.000 … 3.000, z 0.000 … 0.460, so 1.600 x 0.460 x 3.000 m (sill 0.600), exact to 1 mm against `scripts/plinth_kit.py`'s role table (validator). Leaf 1.00 x 2.11 m in a 0.05 m frame: 0.31 m over the 1.8 m figure, inside the 2.0–2.4 m band; the sill 0.60 m over the base's foot, two 0.15 m risers below it.

Facts sidecar footprint (plan outline at ground level, glTF [x, z]): (−0.800, 0), (0.800, 0), (0.800, 0.460), (−0.800, 0.460).

## Construction

Built by `scripts/plinth_kit.py`, which holds every kit's layout, atlas, solids, checks and facts; `build.py` names the piece and nothing else (`plinth_kit.piece_asset("kivijalka_kuitusementti_door", HERE)`). Kit: `kivijalka_kuitusementti` (`plinth_kit.KITS`): panel finish `kuitusementti_wall()` (the boards by `_ks_boards()`, `_ks_board_field()` and `_ks_paint_boards()`, the Z-flashing by `_ks_zflash()`), its own painters in the kit's hooks (`kuitusementti_window()`, `kuitusementti_door()`, `kuitusementti_garage()`, `kuitusementti_post()`) and in its shared-region parts (`kuitusementti_reveal()`, `kuitusementti_lining()`, `kuitusementti_drip()` (the first kit's `paint_sill_drip()` on the board ids), `kuitusementti_door_side()`, `kuitusementti_steps()`; the sheet sill is the first kit's), and its own layout check (`kuitusementti_problems()`, run with `check_layout()` before every bake and build). The mesh and UVs are kit 1's (`kivijalka_betoni`), the same solids for every kit: only the textures differ.

- **Pivot (attachment point):** on the mounting plane z = 0, at the bottom centre of the piece's width; nothing lies behind the plane. Authored (`asset_build.Asset(pivot=(0, 0, 0))`), not the plan's centre.
- **Front:** glTF +Z (Blender −Y), the face toward the street.
- **Solid:** The kit's shared door solid (`plinth_kit.door_solid()`): one prism of the side profile (base, lower tread to z 0.460 at y 0.450, riser, upper tread to z 0.330 at the sill 0.600, portal face at z 0.200 to y 3.000) with the opening cut 1.10 x 2.16 m into the portal back to the leaf at z 0.110; the upper tread runs on into the opening as the landing. A flat canopy 1.44 m wide and 0.08 m thick, its underside 2.28 m over the sill, reaches z 0.440. Portal and canopy front on the door region, steps unrolled on another, sides on a third, jambs and head on the lining strip. 60 triangles, under the 100 ceiling.
- Closed shell, back and bottom faces included; written with `shell_build.Builder`, welded, triangulated and checked closed (every edge on two faces, no zero-area face) in `plinth_kit.build_lod()`.
- Parameters: panel face z 0.100; boards storey-high, open joints 0.010 m (half on each board) 0.020 m deep to the black backing, at every panel edge, on the openings' jamb lines and at the band's foot; a 0.022 m Z-flashing nose 6 mm proud at the band's top; rivets 14 mm across, 0.040 m in from each board's edges and on battens at most 0.62 m apart, rows at most 0.55 m apart (seven on a full-height board, from 0.070 to 2.908); reveal flashings returning 0.022 m onto the face; window 1.20 x 1.40 m at sill 0.90, closing face z 0.030 (reveal 0.07 m), sheet sill falling 0.030 to the face; cellar light 0.80 x 0.50 m, head 2.70; door portal z 0.200, leaf z 0.110, treads 0.130 to z 0.460, sill 0.600; garage opening 2.50 m to a 2.45 m head, door z 0.110, sill 0.300, slab top 0.320; post 0.120 square.

### Openings

The street door: opening 1.100 x 2.160 m over the sill (0.600) in the portal's face (z 0.200), lined in natural aluminium back to the leaf at z 0.110; a 0.05 m graphite frame; the leaf 1.000 x 2.110 m, stiles and top rail 0.10 m, a 0.24 m bottom rail with a stainless kick plate, glass 0.80 x 1.77 m from 0.24 over the sill; a stainless pull bar 0.032 m thick from 0.78 to 1.88 m on the free stile on two stand-offs, the lock cylinder at 0.64 m. The portal: a 0.25 m board each side of the opening and one over it, open joints on the jamb lines, rivets, a 0.020 m sheet corner profile round its outer edges. Canopy 1.44 x 0.08 m, underside 2.28 m over the sill, a steel fascia with a folded drip edge. Steps: two 0.15 m risers, treads 0.13 m, light precast concrete with worn nosings; under them a board-clad base from the foot to 0.300.

### Boards and joints

Every panel edge is an open joint, painted half on each side: 5 mm of the black backing seen down a 20 mm deep slot (AO 0.35), the board's cut edge rounded 0.6 mm into it. Any two edges that meet therefore make one 10 mm joint, whatever the panels; the band's foot is painted the same way and its top carries the Z-flashing's nose (22 mm, 6 mm proud, a shadow line under it), so stacked bands meet on one horizontal joint over a sheet line, the floor line, and the band's top reads as the podium's edge under a building. No board crosses a panel edge: the vertical joints are fixed per region (`KS_JOINTS`: the wall region at 0, 1, 2 and 3 m, so `wall_4` is four 1 m boards and `wall_1` one; the window region at 0, 0.40 and 1.60 m, the jamb lines; the cellar region at 0, 0.60 and 1.40 m), so the joints of window and cellar panels run on from their openings' jambs to the band's top and foot. Each board takes its own tone (±2 %, batches) and the through-coloured face: faint clouding, a fine mottle and a faint streak along the board. The rivets sit on the battens behind the board edges and between them, the same seven rows on every full-height board, so the two boards at any panel edge show the same fixings; at 64 texels a metre a head is about one texel, read as a faint dot near and not at all far. The post is the sheet corner profile, the panels' joint's other half up its mounting edge.

### Tiling

Every panel region of the atlas is a function of (u, v) in metres: v wraps with the 3.000 m storey and u with the region's width, so the gutters hold what a neighbour at a joint shows; the texture noises are the region's own field blended near the joints into one field all regions share on a 1 m period (`Surface.noise()`). `wall_1` is the first metre of `wall_4`'s region and `window_2` the window region whole; `window_4` and `cellar_4` sample their 2 m regions twice. Measured on the atlas: the edge texel column at every joint of the wall, window and cellar regions (the 4 m region's 1 m joint included) agrees across them to 1/255 in albedo, exactly in ORM and in the normal map; the top and foot rows likewise to 1/255. Checked on the test walls (Review status).

## Per-tier triangle counts

| Tier | Triangles | Ceiling (`prop_plinth`, door) |
| --- | --- | --- |
| `LOD0` | 60 | 100 |

One tier: a plinth piece is already its simplest form (CLAUDE.md, Props). The same count as the other kits' `door`: the kits share their meshes. Geometry only for the shape and depth that read: the reveals, the proud portal and surround, the steps; the boards, joints, rivets, flashings, frames and door and garage detail are texture.

## LOD review

One tier, no switches. Reviewed on the assembled test walls and under four catalog buildings at the review camera (perspective, 50° vertical FOV, 1920 x 1080; noon sun, the review environment of `scripts/review_asset.py`), face-on, oblique and at eye level from the pavement, plus orthographic close-ups at about 19 px a texel, and on a 32 m run of identical panels near (4 m) and far (120 m) (Review status). The consumer culls and draws the one tier at every distance; mip filtering was stress-tested at mip 3 (1/8 resolution) on the assembled 12 %% wall and on the long run: no panel seam appears; the boards average to an even graphite with the joints fading to faint lines (at mip 3 a texel is 0.125 m) and the Z-flashing's floor line still reading; the rivets vanish; the windows keep their darker panes inside the graphite frames and the pale sill line; the door and garage keep their colours.

## Interior geometry

The back face on the mounting plane and the bottom face are kept by contract (closed shells): they face the ground or the band below, or lie against the consumer's wall face, and are never seen. No buried partitions.

## Known simplifications

- the boards, open joints, rivets, Z-flashing and reveal flashings' returns are painted (the joints 20 mm deep, the flashing 6 mm proud, the rivet heads 1.8 mm, in the normal map) on a flat face: the joints do not cut the silhouette at a panel's end or the band's top
- the vertical joints fall at every panel edge, so a long run of `wall_4` is 1 m boards throughout and the boards next to a window panel are 0.40 m (real boards are about 1.2 m, set out by the architect to the openings); the boards are as tall as the band, where a real base's boards stop at its own floor and at the ground
- the rivet heads are about a texel at 64 texels a metre: they read only near, as a faint dotted grid
- the period's frames are black or anthracite: the kit's graphite is the lightest of them, chosen so the glass stays darker than its casing (Glazing treatment)
- a real dark base of the period is as often charcoal brick; the kit takes the clad alternative, the brick being `kivijalka_tiili`'s
- the frames, sash, gasket, door hardware and garage sections are texture on the closing faces and the surround

## Texture set

The kit's one atlas, 512 x 512 at 64 texels/m, painted once by `python3 scripts/plinth_kit.py export props/plinth/kivijalka_kuitusementti_*` and written into each piece's `export/` under the piece's name (albedo per variant, ORM, normal, and emission on the glazed pieces). The layout is kit 1's, so the meshes and UVs are shared: three panel regions (the 4 m wall, the 2 m window and the 2 m cellar regions) and the door, garage, reveal, sill and slab regions with 4 px of continuation or bleed round every region and 8 px between any two. Supersampling `atlas.SS` = 4 (3.9 mm samples, so a joint's half and a rivet head are drawn over a sample or more before the box filter), box-filtered in linear light; `atlas.pad()` last, the roughness offsets carried with it.

Layout (px, V up): wall 4..260 x 4..196; window 268..396 x 4..196; door side 404..433 x 4..196; reveal strip 442..450 x 4..172; blank, top and cast patches at x 458, 474, 490; cellar 4..132 x 204..396; garage front 140..332 x 204..377; door front 340..442 x 204..358; steps 340..442 x 366..427; garage slab (`door_floor.py`) 140..300 x 385..392; window sill 140..217 x 401..407; post 452..460 x 204..396; the door's lining strip 468..476 x 204..354; soffit patch 484..492 x 204..212. Here the top and cast patches are both the anthracite sheet (`ID_FLASH`, `ID_CAST`): panel and portal tops, canopy ends, the canopy's underside at 0.72.

Relief in the height channel (metres, from the board face): open joints −20 mm, the boards' cut edges rounded 0.6 mm into them; the board face ±0.2 mm; rivet heads domed +1.8 mm; the Z-flashing's nose +6 mm with its drip fold; the reveal flashings' returns +2.5 to 3.5 mm; window frame 16 mm, sash 10–12 mm stepped back, gasket 3 mm; the sheet sill's nose 6–10 mm; the door frame 14 mm, leaf 10–12 mm, kick plate 13 mm, pull bar 55 mm on 30 mm stand-offs, lock 16 mm; the canopy fascia 3–5 mm; the post's fold rounded 1.5 mm; the garage sections 8 mm with 2 mm joints and a 3 mm groove, its frame 10 mm. Weathering (`scripts/weathering.py` fields, the catalog's moderate level): a thin dust film and specks, paler neutral rain runs (wash) from each band's Z-flashing and, with a dark run, from each sheet sill and its ends, faint fading of the through-colour in broad patches, dust in the cavities kept out of the joints; on the door and garage kicked-up dirt and handle grime; on the treads trodden dirt and a paler worn path; nothing on the panels follows height from the ground.

Unique textures per piece: 5 PNGs at 512 (albedo `graphite` and `dark_brown`, ORM, normal, emission), byte-identical across the kit's pieces; the two albedos share the ORM, normal and emission.

## Glazing treatment

Opaque glass in the door's leaf, painted by `glazing.rooms()` on the finished albedo from the base (52, 56, 60) sRGB (`KS_GLASS`, `glazing.BASE` lifted slightly). Measured over the fully covered glass texels: mean sRGB (53, 56, 59), panes from about 43 to 67 (5th–95th percentile) as their rooms vary; the same in both variants. Darker than its casing: the graphite frames and reveal flashings measure about (84, 87, 91), the natural aluminium sills and the door's lining (123, 126, 127). Roughness 0.08, metallic 0 (ORM), against the frames' 0.45. The validator's measure: `dark_brown`: glass sRGB 56, linear 0.036, 0.37x trim; `graphite`: glass sRGB 56, linear 0.036, 0.37x trim.

Brief-driven note: the period's frames are black or anthracite aluminium. Black frames (about sRGB 30) would be darker than the glass band (45–70) and break the rule that glass is darker than its casing, so the kit takes graphite grey (about RAL 7024), the lightest frame colour of the period's dark range, and keeps the glass in the band's lower half; the frames read dark against the sky and a shade lighter than the board, and the panes read darker inside them by day in sun and shade.

## Variant list

- `graphite` (default): board (64, 66, 68) sRGB, rivets (70, 72, 74); measured board (66, 67, 68), wall field (boards, joints, rivets, flashing) (66, 67, 68): a neutral dark graphite through-coloured board.
- `dark_brown`: board (68, 61, 56), rivets (74, 67, 62); measured board (70, 63, 57), field (69, 62, 57): a warm charcoal brown on the same maps.

Common to both: the black backing in the joints (22, 22, 22), anthracite sheet (Z-flashings, corner profiles, portal edges, canopy) (56, 58, 61), graphite frames and reveal flashings (86, 90, 94), natural aluminium sills and door lining (132, 135, 137), stainless hardware (168, 168, 165), the light grey sectional door (118, 121, 123), light precast steps (150, 149, 144), glass base (52, 56, 60) (`KS_GLASS`) under `glazing.rooms()`. One finish per kit is the contract's; `dark_brown` is an optional extra colour, nearly free (one more albedo on the same ORM, normal and emission). The consumer draws only the default (`graphite`) for now.

## Night lighting

`export/kivijalka_kuitusementti_door_emission.png`, the kit's mask: the glass only (window, cellar and door lights), each pane its own lit room by `glazing.night_rooms()`, neutral grey; frames, boards and doors black. Bound as `emissiveTexture` on the one tier with the factor zero (`window_emission`), so the piece ships unlit; reference lit factor `LIT_FACTOR` (1.0, 0.55, 0.23) in `variants.png` and the test wall's night frame. Control: per piece, one factor for all its panes; the consumer owns intensity, colour and schedule. No light spill simulated.

## Export

One material, `kivijalka_kuitusementti_door`, on the one tier: albedo → `baseColorTexture`, ORM → `metallicRoughnessTexture` and `occlusionTexture`, normal → `normalTexture` at scale 1, emission → `emissiveTexture` (factor 0); external PNGs, no `bufferView` (checked by the validator). glTF export by `asset_build.export_all()`: GLB, selection only, +Y up, modifiers applied, keep original textures, no cameras or lights; then `strip_embedded_images()` and the emission factor rewritten to zero.

Rebuild from the repository root, textures first (system Python with scipy and Pillow), then the piece in Blender:

```bash
python3 scripts/plinth_kit.py export props/plinth/kivijalka_kuitusementti_*
blender --background --python props/plinth/kivijalka_kuitusementti_door/build.py
blender --background --python props/plinth/kivijalka_kuitusementti_door/build.py -- facts
```

Facts sidecar `export/kivijalka_kuitusementti_door.model.json`: version 4, hero false, no storeys, dwellings 0, one door, `street` (entrance, main) at the sill: position y and `floor_y_m` 0.600, leaf 1.00 x 2.11 m, storey null, the footprint above, bounds from LOD0.

## Review status

Done here:

- `scripts/validate_asset.py props/plinth/kivijalka_kuitusementti_door prop_plinth`: 0 FAIL; the one WARN is the sidecar's `source.dirty` (written from an uncommitted tree; rewrite with `build.py -- facts` after the commit).
- `plinth_kit.py check` and `kuitusementti_problems()`: no problem (a board joint at every panel edge, openings on their columns' joints, boards 0.30–1.25 m wide, battens at most 0.62 m and rivet rows at most 0.55 m apart, the same rivet rows on every full-height board, the rivets clear of the joints, the door's full-height light, pull bar and lock, the flashing's return within the sill's ears).
- The atlas's joints measured: the edge texel column at every joint of the three panel regions agrees across them to 1/255 in albedo, exactly in ORM and in the normal map; the band's top and foot rows likewise.
- Test walls from the exported LOD0 files by `scripts/review_plinth_wall.py` (`review/review_2026_12_01/kit5/r4/`): three stacked bands of panels laid by the consumer's rule on an 8 %, a 12 % and a 25 % street, the front wall stretched 0.92 and the side 1.08, a corner closed by posts, the door hung by its sill over a wall panel and over a window panel, the garage on the 8 % street, a 1.8 m figure; face-on, oblique, eye level, a night frame with the emission on, and orthographic close-ups across panel joints at band joints, front-lit and raking, and of the corner. Every panel edge meets its neighbour on one 10 mm open joint and every band on one Z-flashing line, across and down, at either stretch; under raking light the joints read as dark slots with a lit board edge; the corner profile closes the corner with the joint's other half on both faces. In sun and in shade the windows read as darker panes inside graphite frames over a pale sill line, the door by its glass, light lining and stainless bar, the garage by its light grey sections. The walls read as a 2000s–2020s clad base: a dark grid of storey-high boards, single-light dark-framed windows.
- The same podium under `rivitalo_two_storey`, `lippakioski_corner_glazed`, `parturi_brick_pyramid` and `brick_clocktower_hall` on a 12 % street: it reads as a dark retaining base under each, younger than every one of them (a pairing question, not the kit's). Beside the other four kits on the identical 12 % wall (`review/review_2026_12_01/kit5/sheet_five_kits_wall12.png`) it reads as its own era at a glance: dark, a board grid of open joints in place of courses, stones, pour lines or washed elements, single-light dark-framed windows and a fully glazed door.
- A 32 m run (`review/review_2026_12_01/kit5/r4/longrun/`): 8 `wall_4` at the foot, 16 `window_2` over them, 8 `cellar_4` on top, face-on, oblique, at eye level, 4 m and 120 m away. Nothing repeats conspicuously beyond the boards' own rhythm; the boards' ±2 % tones repeat every 4 m but stay below notice.
- Mip-3 stress renders (`review_atlas_mips.py` textures) of the 12 % wall and of the long run: no panel seam; see LOD review.
- Glass against its casing measured on the atlas (Glazing treatment where the piece is glazed): the panes darker than the graphite frames by about 30 sRGB levels.
- The catalog preview and `variants.png` (day/night, the two colours).

Weaknesses kept: every panel edge is a joint, so the boards are 1 m on the plain panels and 0.40 m beside the windows, where real boards are about 1.2 m set out to the openings; the rivets are about a texel and read only near; the sill runs are the shared drip painter's soil-coloured dirt, which reads a little warm on the graphite board near; the dark wall reads flat far away (at mip 3 only the floor lines, windows and doors are left), as such bases do; the frames are graphite where the period's are often black (Glazing treatment); the canopy is the shared mesh's, where such entrances are more often recessed without one.

Pending in the consumer: the panels' laying and stretch, depth fighting where a door's or garage's top meets a panel's top face, mip filtering with its own sampler, the extra colour (only the default is drawn yet), the kit's pairing in `CATALOG.md` (not yet added).

## Tooling versions

Blender 5.3.0 (hash 02f0899d78e3), headless; the MCP addon was not used. System Python 3 with numpy 2.5.5, scipy 1.18.1, Pillow 13.0.0 for the atlas.
