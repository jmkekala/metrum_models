# verkkoaita_gate_6m_right

## Style brief

The chain-link fence's cantilever sliding gate for a 6.00 m clear opening (a car court aisle), parked open: the leaf stands slid back beside the opening on the yard side of the fence line, on two roller carriages under its bottom beam, through a guide frame at the opening's edge. Nothing of it enters the opening or stands on the fence line; the fence's posts and bays run on behind the parked leaf. This is the right-hand piece: it stands on the opening's +X edge and its leaf parks toward +x (seen from the street); `verkkoaita_gate_6m_left` is its mirror.

A works-yard gate of the fence's period and finish: a welded galvanised tube frame, square members, meshed with the same woven 50 mm diamond mesh as the bays over the part that closes the opening; behind it the cantilever tail, an open triangle braced by a diagonal from the top member's end down to the beam's end, the counterweight that lets the leaf ride free over the opening with no track across it. No motor, rack, lamps or signs: a manual gate, or one whose operator is out of view. The consumer keeps gate openings open, so only the parked state is built.

Generic: no lettering or recognisable real gate.

## Category and secondary use

`props/boundary/`, the chain-link fence kit (`verkkoaita_*`): the bays `verkkoaita_panel` and `verkkoaita_panel_half`, the post `verkkoaita_post`, and four sliding gates, 4.5 m and 6 m openings in both hands. No secondary use.

## Footprint

LOD0 bounds (glTF): x 0.020 … 8.420, y 0 … 2.090, z −0.275 … −0.045, so 8.40 m along the line (the parked leaf, its nose 0.02 m off the edge plane) × 0.23 m across, 2.09 m high (the guide's top bar) against a 1.80 m standing figure: the leaf's top at 2.00 m, about the fence's rail.

| | along x (from the edge plane, toward +x) | across z | height y |
| --- | --- | --- | --- |
| Opening's edge plane (pivot) | 0 | the fence line, z = 0 | |
| Leaf, parked | 0.020 … 8.420 (8.40 m: 6.00 meshed, 2.40 tail) | −0.200 … −0.120 | 0.090 … 2.000 |
| Bottom beam | the leaf's whole length | as the leaf | 0.090 … 0.170 |
| Guide frame (two 60 mm legs, top bar) | 0.090 … 0.150 | −0.275 … −0.045 | 0 … 2.090 (bar 2.030 … 2.090) |
| Roller carriages (2), on the ground | centres 0.400 and 2.170, 0.30 long | −0.240 … −0.080 | 0 … 0.089 |

Footprint in the facts sidecar (ground-level plan outline, glTF [x, z]): the rectangle round what stands on the ground, the guide's legs and the carriages, x 0.090 … 2.320, z −0.275 … −0.045; the leaf rides 90 mm over the ground.

## Construction

Built by `scripts/verkkoaita.py`, shared by the kit; `build.py` names the role (`gate_6m_right`) and nothing else. Each tier is disjoint closed solids in one mesh, 1 mm or more apart, without a boolean (leaf, its mesh slabs, guide frame, carriages), triangulated and checked closed with no zero-area face. The left-hand pieces are the right-hand ones mirrored in x.

- **Pivot (attachment point):** on the ground on the fence line, on the opening's edge plane on the gate's side (glTF x = 0, z = 0): the gate's geometry lies wholly toward +x of it and on the yard side, so the pivot is outside the piece. Authored: `asset_build.Asset(pivot=(0, 0, 0))`; every tier keeps LOD0's plan bounds.
- **Front:** yes. The street is +Z (Blender −Y), the yard −Z: everything stands at z −0.045 or beyond, clear of the line's posts (radius 0.033). Rotating the piece 180° would put the leaf on the street side, so each hand is its own piece.
- **Materials:** two slots. Slot 0, `verkkoaita_gate_6m_right`, the opaque frame: leaf frame, guide, carriages, the slabs' edges. Slot 1, `verkkoaita_gate_6m_right_cutout`, the mesh, alpha-tested as the bays' (Texture set).
- **The leaf** (LOD0): the welded frame as one solid 80 mm deep, an elevation outline (beam, uprights, top member, diagonal) with the panels and the tail's triangle open through it: bottom beam 80 × 80 mm (0.090 … 0.170), top member 60 mm high (1.940 … 2.000), uprights 60 mm wide at the nose, two between and at the meshed part's end (6.00 m from the nose: the leaf's meshed part closes the opening exactly when shut), the diagonal 60 mm. 3 meshed panels (2.00 m centres), each a 5 mm closed slab on the frame's centre plane, 1 mm inside its opening, its faces on the cutout tile at the bays' mapping (U along x from the nose, V the height, 460.8 texels/m both ways), its edges on a hole texel.
- **Tail:** 2.40 m, 40 % of the opening (8.40 m overall, 1.40 × the opening). Cantilever gate makers give the tail as a third to a half of the opening; the 1.35 × overall of a heavy industrial maker sits at the low end, the 50 % that fence installers quote for chain-link gates at the high end. 40 % is a mid choice that keeps the parked piece short enough to leave fence between two openings.
- **Carriages:** both within the tail's zone (0.02 … 2.42 m from the edge plane), so the beam rides on both with the gate shut or open; their tops 1 mm under the beam. Boxes on the ground (the concrete foundation is the consumer's ground), the rollers painted on their sides.
- **Guide frame:** two 60 mm square legs straddling the leaf 15 mm clear of it each side, under a top bar at 2.03–2.09 m where the guide rollers ride. Standing 0.09 m off the edge plane, it is also where the leaf's nose would pass when closing.

### Joint rule

All coordinates in these notes are in the exported glTF frame: metres, +Y up, +Z toward the street, origin at the pivot.

- **The opening** runs from the pivot's edge plane (x = 0) to the far edge plane at x = −6.000: 6.00 m clear between the faces of the posts that bound it.
- **Posts at the opening.** A regular `verkkoaita_post` stands centred a post's radius outside each edge: the gate-side post at x = 0.033, the catch post at x = −6.033 (joint axes 6.066 m apart). The catch post is a plain kit post: the leaf is never closed in the consumer, and a closed slider's receiving bracket would stand in the opening, so no distinct catch post is built.
- **The fence beside it** starts at the gate-side post and runs on along +x as usual (bays, a post on every joint). It must run **straight and level** for at least 8.42 m from the edge plane (`park_x`), the stretch the parked leaf, guide and carriages stand beside on the yard side; posts on its joints stand anywhere along it, the gate clears them by 12 mm or more. Beyond the far edge the fence starts at the catch post. A corner may follow at any joint past `park_x`, or at the catch post.
- **Not scaled, not sheared.** The leaf runs level on its carriages and its panels hold its mesh at the bays' density: the consumer lays a gate as built, rotated about y only. An opening of another width takes the other gate piece; a sloping street needs the ground made level along `park_x` and the opening.
- **Hands.** `right` stands on the opening's +X edge, its leaf toward +x; `verkkoaita_gate_6m_left` mirrors it about x = 0. A 180° turn instead would put the leaf in the street.

The sidecar states this in `line`: `role` `gate`, `pitch_m` 6.066, `joints_x` [0.033, −6.033] (gate-side post, catch post), `joint_rule` `post`, `post_diameter_m` 0.066, `scale_x` [1, 1], `shear_max` 0, and `gate` (`model_facts.GATE_KEYS`): `kind` `cantilever_slide`, `opening_m` 6.0, `edges_x` [0, −6.000], `leaf_side` `+x`, `inner_side` `-z` (the yard), `state` `open`, `leaf_m` 8.4, `leaf_top_m` 2.0, `park_x` [0, 8.42]. `model_facts.check()` holds the posts a radius outside the edges, the bounds wholly on `leaf_side` (nothing in the opening) and on `inner_side` beyond the post's radius, and `park_x` to the bounds' far end.

## Per-tier triangle counts

| Tier | Triangles | Ceiling (`prop_boundary`) |
| --- | --- | --- |
| `LOD0` | 180 | 200 |
| `LOD1` | 104 | 120 |
| `LOD2` | 72 | 80 |
| `LOD3` | 44 | 48 |

- `LOD0`: the frame solid (92: its two faces, the outline's rim and every panel's and the tail's rim), the mesh slabs (36), the guide frame (28: a U of 8 points, extruded) and two carriages (24). Within the ceiling with an honest leaf: no overrun.
- `LOD1`: one solid the frame's depth, its faces carrying frame, mesh and tail (a hole texel) as regions, rims only round the outline; the three panels' two middle uprights kept and the carriages dropped (they would bring it to 128): 33 a face, 10 rim, guide 28.
- `LOD2`: as `LOD1` with one meshed panel (no middle uprights) and no carriages; guide 28.
- `LOD3`: one slab of the beam, the diagonal and the meshed part to the top (uprights and top member gone; the top's rim carries the frame's colour), starting behind the guide, which is a box from the nose; the tail's diagonal is kept, since it is what reads as a sliding gate at the `LOD2`/`LOD3` switch.

## LOD review

The consumer switches by screen size at about 1.8, 4 and 8 times the largest dimension (8.40 m): `LOD1` from ~15 m, `LOD2` from ~34 m, `LOD3` from ~67 m. Reviewed at its 75° vertical FOV, 1920 × 1080, with `scripts/review_fence_line.py --layout gate` (`review/review_2026_12_09_verkkoaita/gate/`): a level line with a 4.5 m opening and a 6 m opening, a gate on each, both leaves parked on 15 m of mixed, scaled bays between them, a post on every joint and the openings' posts from the sidecar, a bay and a 127° corner past the second opening; `--hands mirror` the same line mirrored, so all four pieces were laid. Views from the street and the yard at eye level (6 m), through the 6 m opening, at the corner, raised from the yard (15 m), from 40 and 80 m; and the 6 m gate at its three switch distances, 30° off face-on, each adjacent tier pair forced.

- Every tier keeps the leaf's outline, the meshed part and the tail's diagonal; the tiers' plan bounds match `LOD0`'s.
- `LOD0`/`LOD1`: the members lose their depth (seen through the mesh) and the 6 m gate its carriages, 9 cm high under the beam: not visible at 15 m.
- `LOD1`/`LOD2`: the middle uprights go, 6 cm wide, about 1 px at ~30 m.
- `LOD2`/`LOD3`: the uprights and top member go at ~60 m (under 1 px); the diagonal stays.
- In the line: no part enters an opening, the leaves clear every post and bay behind them, the guide stands just past the gate-side post.

**The consumer's measurement**, December 2026, at 1080p with a 75° vertical FOV, switching by screen size: the gates switch with the bays, `LOD1` from 5.0 m, `LOD2` from 9.9 m and `LOD3` from 19.8 m, and are drawn out to 500 m. These are the consumer's figures, not measured here, and much nearer than the estimate above from the leaf's length. The tier pairs have not been reviewed here at them: there the members' depth and the carriages (9 cm) go at 5.0 m, the two middle uprights (6 cm, about 4 px face-on) at 9.9 m, the uprights and top member (about 2 px) at 19.8 m. Pending here: the pairs at these distances. The cutout under the consumer's renderer is in Review status.

## Interior geometry

The mesh slabs' edges lie 1 mm inside the frame's openings, the carriages' tops 1 mm under the beam: closure faces of closed solids, kept. The slabs' edges and the `LOD1`–`LOD3` tail regions sample a hole of the cutout tile, so they never show. The validator's hidden-surface test finds nothing hidden on any tier.

## Known simplifications

- Parked open only; no closed or moving state.
- No rack, motor, operator, lamp, lock, catch or receiving bracket; no guide rollers (the top bar stands for them); no concrete foundation (the consumer's ground).
- No bottom tension wire or selvage knuckles on the leaf's mesh; the mesh is flat, as the bays'.
- The members are square tube of one depth (80 mm), the top member and uprights drawn narrower in elevation; no welds or end caps.

## Texture set

The kit's two texture sets (as the bays'), written into this piece's `export/` under its name.

- **Frame atlas**, 512 × 512 at 64 texels/m, `atlas.SS` = 4, `atlas.pad()` last. The gate uses its own rows: 200–340, the **GATE** band, tiling in U, V = height from the ground (0–2.09 m); every leaf and guide face projects on it with U = x + y, so faces along the line read along x and the guide's faces across it, and soil splash rises from the ground on V. Rows 348–356: the carriage's side (housing and two painted rollers) and its top. The bays' and post's rows (0–196) are as they were.
- **Cutout tile** (the mesh), 256 × 256 RGBA, the bays' tile, mapped at the same 460.8 texels/m (the sidecar's `cutout` block measures it from the shipped files: `alpha_cutoff` 0.33, `coverage` 0.1797, `texels_per_m` [460.8, 460.8], `cell_px` [32, 32], `cell_m` [0.0694, 0.0694]).

### Mip review

Whole-atlas mips 2 and 3 (`review_atlas_mips.py`) on the gate line from the street, raised from the yard and from 40 m (`review/review_2026_12_09_verkkoaita/gate/mips/`): the leaf's mesh holds and fades as the bays' does (diamonds to ~12 m, a dotted veil to ~25 m, then the frame alone); the frame band's single colour shows no leak at any level; the carriage patch stays in its own padding. In the consumer the leaf's mesh is drawn with the bays' dither rule, which keeps its coverage at every distance (Review status).

### Inventory

9 PNGs: the frame's 3 albedo (RGB), ORM and normal at 512; the mesh's 3 albedo (RGBA) and ORM at 256. Identical in every piece of the kit that carries them.

## Variant list

The kit's three finishes, leaf, guide and mesh alike: `galvanised` (default), `green`, `black` (the frame and wire colours of `verkkoaita_panel`'s notes). The carriages are zinc in every finish (112, 115, 113), rollers dark (46, 46, 46), as hardware is. Dielectric, one shared ORM.

## Export

Two materials on every tier:

- `verkkoaita_gate_6m_right` (opaque): albedo → `baseColorTexture`, ORM → `metallicRoughnessTexture` and `occlusionTexture`, normal → `normalTexture` at scale 1.
- `verkkoaita_gate_6m_right_cutout`: `alphaMode` `MASK`, `alphaCutoff` 0.33; RGBA albedo → `baseColorTexture`, the tile's ORM → `metallicRoughnessTexture` and `occlusionTexture`; no normal map; single-sided.

All images external PNGs with no `bufferView`. Unlit (`night_lit=False`); `variants.png` is the day row of the three finishes. glTF export by `asset_build.export_all()`: GLB, selection only, +Y up, modifiers applied, keep original textures, no cameras or lights.

Rebuild from the repository root:

```bash
python3 scripts/verkkoaita.py export props/boundary/verkkoaita_*
blender --background --python props/boundary/verkkoaita_gate_6m_right/build.py
blender --background --python props/boundary/verkkoaita_gate_6m_right/build.py -- facts
```

Facts sidecar `export/verkkoaita_gate_6m_right.model.json`: version 4, hero false, dwellings 0, no doors or storeys, the footprint above, the `line` block with its `gate` (Joint rule), the cutout textures and the `cutout` block, bounds from `LOD0`.

## Review status

Done here:

- `scripts/validate_asset.py … prop_boundary`: 0 FAIL, 0 WARN (cutout approved; MASK at 0.33 on the cutout material; the line's gate checks).
- The catalog preview and `variants.png`; the gate line (LOD review) in both hands, from street and yard, near and far, at the corner, noon, morning and reverse sun, all three finishes; the tier pairs at the switch distances; mip stress renders at mips 2 and 3.

Pending here: the tier pairs at the consumer's switch distances (LOD review), and a parked gate on ground that varies by up to 100 mm (the leaf rides 90 mm over the ground, on carriages that stand on it).

Measured in the consumer (its figures, December 2026, at 1080p with a 75° vertical FOV; not measured here):

- The kit's cutout under its renderer: drawn with a dither rule that preserves coverage, reading the sidecar's `cutout` block, it holds 16.7–18.0 % of a test fence wall solid from 10 to 150 m (the tile's mip-0 coverage is 0.1797), where a plain alpha test at the shipped 0.33 keeps 15.6 % at 10 m, 0.01 % at 25 m and nothing beyond (`verkkoaita_panel`'s notes).
- Shadows through the mesh: the same rule runs in the shadow pass, so the mesh casts a veil-like shadow at any distance.
- Mips: built by its renderer from the PNGs as shipped, not repacked.
- Switch and cull distances: `LOD1` from 5.0 m, `LOD2` from 9.9 m, `LOD3` from 19.8 m, drawn out to 500 m (LOD review).
- Load: about 0.34 M triangles for 100 fenced factory lots seen from 40 m: a triangle count, not frame time or VRAM.
- Gates on uneven ground: the consumer lays a parked leaf only where the ground under it varies by 100 mm or less; elsewhere the opening stays open with its two posts.

Pending in the consumer: anisotropic filtering, its placer laying the gate by the sidecar's joints and keeping `park_x` straight, frame time, VRAM and the hardware they would run on (not stated).

## Tooling versions

Blender 5.3.0 (hash 02f0899d78e3), headless; the MCP addon was not used. System Python 3 with numpy 2.5.5, scipy 1.18.1, Pillow 13.0.0 for the textures.
