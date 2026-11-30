# kivijalka_betoni_window_4

## Style brief

A 4.000 m panel with two white two-casement windows, each 1.20 x 1.40 m, centred at x -1.0 and +1.0, sill 0.90, head 2.30.

One piece of `kivijalka_betoni`, the grey cast concrete plinth storey kit: the base storey the consumer hangs in 3.000 m bands, panel by panel, from the plan-bounds rectangle of a building raised above a sloping street, the ground hiding each band's lower part. The kit reads as a retaining base storey under any building, not as one building's wall: the Finnish house plinth of the 1940s–60s and later, cast concrete with a thin slammed finish (a cement slurry brushed on), neutral mid-grey, faint horizontal pour lines about 0.55 m apart showing through it, fine brush texture and the catalog's moderate weathering. No moulding at the top: a narrow dark sheet flashing (drip) in the top 0.035 m over a soft shadow line, which reads as the floor line between two stacked bands and as the edge of the podium under a building. Openings are plain: white painted two-casement timber windows in shallow reveals with a sheet sill, no surround; the street door and the garage stand in a plain smooth cast surround.

Generic: no lettering, brands or real building; no circles (the consumer stretches a wall's panels 0.92–1.08 in x).

## Category and secondary use

`props/plinth/`, the plinth storey pieces; kit `kivijalka_betoni` (eight pieces: `wall_4`, `wall_1`, `window_4`, `window_2`, `cellar_4`, `door`, `post` and the optional `garage`). No secondary use.

## Footprint

LOD0 bounds (glTF, metres): x -2.000 … 2.000, y 0 … 3.000, z 0 … 0.100, so 4.000 x 0.100 x 3.000 m, exact to 1 mm against `scripts/plinth_kit.py`'s role table. Sill 0.90 m (waist height of the 1.8 m figure), head 2.30 m: the windows of a storey that stands clear; the door leaf beside them is 2.11 m.

Facts sidecar footprint (plan outline at ground level, glTF [x, z]): (−2.000, 0), (2.000, 0), (2.000, 0.100), (−2.000, 0.100).

## Construction

Built by `scripts/plinth_kit.py`, which holds every kit's layout, atlas, solids, checks and facts; `build.py` names the piece and nothing else (`plinth_kit.piece_asset("kivijalka_betoni_window_4", HERE)`). Kit: `kivijalka_betoni` (`plinth_kit.KITS`), its panel finish `betoni_wall()`.

- **Pivot (attachment point):** on the mounting plane z = 0, at the bottom centre of the piece's width; nothing lies behind the plane. Authored (`asset_build.Asset(pivot=(0, 0, 0))`), not the plan's centre.
- **Front:** glTF +Z (Blender −Y), the face toward the street.
- **Solid:** The front split at x = 0 into two faces, each on the whole 2 m window region (window_2's), each with one opening; per opening a sloping sheet sill, two jambs, a head and the closing face (the frame plane at z 0.030), all on the atlas. The split costs one extra vertex on the top and bottom faces: 48 triangles, the role's ceiling exactly.
- Closed shell, back and bottom faces included; written with `shell_build.Builder`, welded, triangulated and checked closed (every edge on two faces, no zero-area face) in `plinth_kit.build_lod()`.
- Parameters: panel face z 0.100; window 1.20 x 1.40 m at sill 0.90, closing face z 0.030 (reveal 0.07 m), sheet sill falling 0.030 to the face; cellar light 0.80 x 0.50 m, head 2.70; door surround z 0.200, leaf z 0.110, treads 0.130 to z 0.460, sill 0.600; garage opening 2.50 m to a 2.45 m head, door z 0.110, sill 0.300, slab top 0.320; post 0.120 square; flashing 0.035 m.

### Openings

Two, centred at x −1.000 and +1.000: each a two-casement window, 1.200 wide x 1.400 high, sill 0.900 (the frame's foot), head 2.300; reveal 0.070 deep (closing face at z 0.030), its foot the sloping sheet sill falling to 0.870 at the panel's face, its painted nose down to 0.842.

Opening zones (`plinth_kit.opening_zone_problems()`, run by `plinth_kit.py check` and every build): cellar lights wholly at y >= 1.80, full windows' sills at y >= 0.90, nothing that must be seen in a panel's bottom 0.30 m. This piece passes.

### Tiling

Every panel region of the atlas is a function of (u, v) in metres: v wraps with the 3.000 m storey (the gutters under a region hold the flashing of the band below, those over it the foot of the band above) and u with the region's width (the side gutters hold what the neighbour at a joint shows). Each noise is the region's own field blended, near the joints, into one field all regions share on a 1 m period (`Surface.noise()`), so within 0.06 m of any panel edge every panel is the same texels; noises whose x scale approaches the module (the large tone, slurry patches and dirt blotches) fade to their mean toward the joints instead, since a 1 m field of that scale is nearly constant across x and would repeat one vertical profile at every joint. Pour lines and the flashing are functions of v. `wall_1` is the first metre of `wall_4`'s region and `window_2` the window region whole; `window_4` and `cellar_4` sample their 2 m regions twice. Checked on the test walls (Review status).

## Per-tier triangle counts

| Tier | Triangles | Ceiling (`prop_plinth`, window_4) |
| --- | --- | --- |
| `LOD0` | 48 | 48 |

One tier: a plinth piece is already its simplest form (CLAUDE.md, Props). Geometry only for the shape and depth that read: the reveals, the proud surround, the steps; the flashing, sills' drip, glazing bars, boards, door hardware and the garage's ribs are texture.

## LOD review

One tier, no switches. Reviewed on the assembled test walls and under four catalog buildings at the review camera (perspective, 50° vertical FOV, 1920 x 1080; noon sun, the review environment of `scripts/review_asset.py`), face-on, oblique and at eye level from the pavement, plus orthographic close-ups at about 19 px a texel (Review status). The consumer culls and draws the one tier at every distance; mip filtering was stress-tested at mip 3 (1/8 resolution) on the assembled wall: no panel seam appears, the white window frames bleed about a texel of halo onto the wall around them, the flashing line fades out.

## Interior geometry

The back face on the mounting plane and the bottom face are kept by contract (closed shells): they face the ground or the band below, or lie against the consumer's wall face, and are never seen. No buried partitions.

## Known simplifications

- the sheet sills cannot project past the panel's face (the bounds are exact at z 0.100): each sill is modelled as the sloping bottom of the reveal, and its folded nose 0.028 m deep and 0.025 m past each side of the opening is painted on the face with 10 mm of relief, its shadow line and a dark run beneath. window_2's four spare triangles are left unused so the three window pieces look alike
- the top flashing is painted, 8 mm of relief in the normal map, with the panel's top face on a dark sheet patch
- glazing bars, sashes and putty are texture on the closing face

## Texture set

The kit's one atlas, 512 x 512 at 64 texels/m, painted once by `python3 scripts/plinth_kit.py export props/plinth/kivijalka_betoni_*` and written into each piece's `export/` under the piece's name (albedo, ORM, normal, emission). 512 is the smallest square that holds the kit at 64 texels/m: the three panel regions (the 4 m wall, the 2 m window and the 2 m cellar regions, 24 m² of sheet) and the door, garage, reveal, sill and slab regions with 4 px of continuation or bleed round every region and 8 px between any two. Supersampling `atlas.SS` = 4, box-filtered in linear light; `atlas.pad()` last, the roughness offsets carried with it.

Layout (px, V up): wall 4..260 x 4..196; window 268..396 x 4..196; door side 404..433 x 4..196; reveal strip 442..450 x 4..172; blank, flashing and cast patches at x 458, 474, 490; cellar 4..132 x 204..396; garage front 140..332 x 204..377; door front 340..442 x 204..358; steps 340..442 x 366..427; garage slab (`door_floor.py`) 140..300 x 385..392; window sill 140..217 x 401..407; post 452..460 x 204..396; the door's lining strip 468..476 x 204..354; soffit patch 484..492 x 204..212. Rows 412..508 are free for a later kit's extras.

Relief in the height channel (metres): each pour lift's face stepped −1.6 to +0.8 mm against its neighbours (the step's strength wandering along the line), slurry grain 0.35 mm, brush drag 0.6 mm, pour lines −1 mm, pits −1 mm, the flashing's face 8 mm over the wall, the sill's nose 6–10 mm; the post's arrises 4 mm with 1.5 mm shadow lines; the door's casing 12 mm, the surrounds' outer shadow line −2.5 mm; window frame 14 mm, sashes 8 mm, putty bead 5 mm; door boards 10 mm with 6 mm grooves, frame 12 mm, light bead 16 mm, lever 40 mm; garage sections 8 mm, ribs 6 mm, joints 2 mm; cast arrises rounded over 4 mm. Each lift has its own tone (±5 %), the slurry's hand-slammed patches ±3 %, a horizontal brush drag. Weathering (`scripts/weathering.py` fields, the catalog's moderate level): a grime film and specks, a dark band under the flashing's drip edge with runs falling from it, a dark run under each sill and streaks from its ends, rain wash, light lime bloom; on the door kicked-up dirt and handle grime, on the treads trodden dirt and a paler worn path, the door's and garage's bases darker at their foot; nothing on the panels follows height from the ground.

Unique textures per piece: 4 PNGs at 512 (albedo `grey_concrete`, ORM, normal, emission), byte-identical across the kit's pieces; the unglazed pieces ship no emission.

## Glazing treatment

Opaque glass on the closing face, painted by `glazing.rooms()` on the finished albedo: measured glass sRGB 56 (linear 0.036), 0.28 times the white frame round it; roughness 0.08, metallic 0 (ORM). Glazing bars and sashes are texture.

## Variant list

- `grey_concrete` (default, the only one): wall (124, 123, 119) sRGB under its slurry tone, flashing (58, 60, 61), cast surround and steps (139, 138, 133), white window paint (206, 204, 196), deep green door (50, 70, 57), sheet sill (128, 130, 128), garage door (198, 198, 192). One finish per kit (CLAUDE.md, Props): a plinth stays neutral under every building colour.

## Night lighting

`export/kivijalka_betoni_window_4_emission.png`, the kit's mask: the glass only, each pane its own lit room by `glazing.night_rooms()`, neutral grey; frames, walls and the door black. Bound as `emissiveTexture` on the one tier with the factor zero (`window_emission`), so the piece ships unlit; reference lit factor `LIT_FACTOR` (1.0, 0.55, 0.23) in `variants.png` and the test wall's night frame. Control: per piece, one factor for all its panes; the consumer owns intensity, colour and schedule. No light spill simulated.

## Export

One material, `kivijalka_betoni_window_4`, on the one tier: albedo → `baseColorTexture`, ORM → `metallicRoughnessTexture` and `occlusionTexture`, normal → `normalTexture` at scale 1, emission → `emissiveTexture` (factor 0); external PNGs, no `bufferView` (checked by the validator). glTF export by `asset_build.export_all()`: GLB, selection only, +Y up, modifiers applied, keep original textures, no cameras or lights; then `strip_embedded_images()` and the emission factor rewritten to zero.

Rebuild from the repository root, textures first (system Python with scipy and Pillow), then the piece in Blender:

```bash
python3 scripts/plinth_kit.py export props/plinth/kivijalka_betoni_*
blender --background --python props/plinth/kivijalka_betoni_window_4/build.py
blender --background --python props/plinth/kivijalka_betoni_window_4/build.py -- facts
```

Facts sidecar `export/kivijalka_betoni_window_4.model.json`: version 4, hero false, no storeys, dwellings 0, no doors, the footprint above, bounds from LOD0.

## Review status

Done here:

- `scripts/validate_asset.py props/plinth/kivijalka_betoni_window_4 prop_plinth`: 0 FAIL; the one WARN is the sidecar's `source.dirty` (written from an uncommitted tree; rewrite with `build.py -- facts` after the commit).
- Test walls from the exported LOD0 files by `scripts/review_plinth_wall.py` (`review/review_2026_11_30/plinth/`): three stacked bands of panels laid by the consumer's rule (full windows only where 2.7 m or more shows over a panel's width, cellar lights from 1.2 to under 2.7 m, plain wall below) on an 8 %, a 12 % and a 25 % street, the front wall stretched 0.92 and the side 1.08, a corner closed by posts, the door hung by its sill at the higher pavement height over a wall panel and over a window panel, the garage on the 8 % street only (a fall of 0.30 m or less across it), a 1.8 m human figure; face-on, oblique, eye level, a night frame with the emission on, and orthographic close-ups across panel joints at band joints, front-lit and raking, and of the corner. No seam across or down at any stretch; the flashing reads as a floor line between bands and under the buildings.
- The same podium under `rivitalo_two_storey`, `parturi_brick_pyramid`, `kampaamo_tile_corner` and `lippakioski_corner_glazed` on a 12 % street.
- A mip-3 stress render of the 12 % wall (`review_atlas_mips.py` textures): no seam; a texel of white-frame halo round the windows.
- The catalog preview and `variants.png` (day/night).

Pending in the consumer: the panels' laying and stretch, depth fighting where a door's or garage's top meets a panel's top face, mip filtering with its own sampler, the kit's pairing in `CATALOG.md` (not yet added).

## Tooling versions

Blender 5.3.0 (hash 02f0899d78e3), headless; the MCP addon was not used. System Python 3 with numpy 2.5.5, scipy 1.18.1, Pillow 13.0.0 for the atlas.
