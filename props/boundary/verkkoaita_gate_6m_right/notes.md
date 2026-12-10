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
- **Carriages:** both within the tail's zone (0.02 … 2.42 m from the edge plane), so the beam rides on both with the gate shut or open; their tops 1 mm under the beam. Boxes on the ground (the concrete foundation is the consumer's ground), the rollers painted on their sides; kept through `LOD2`, where each is a wedge (on `LOD1` too): the box's yard side and foot, its street side sloping up to the yard side's top.
- **Guide frame:** two 60 mm square legs straddling the leaf 15 mm clear of it each side, under a top bar at 2.03–2.09 m where the guide rollers ride. Standing 0.09 m off the edge plane, it is also where the leaf's nose would pass when closing. On `LOD2` the legs alone, each an upright triangular prism, its flat side outward and its apex toward the leaf, the leaf running through to its nose as on `LOD1`; on `LOD3` one such prism in the same plan bounds, its base on the nose (0.020) and its apex on the leaf's centre line at the legs' far face (0.150), the leaf starting 1 mm behind it. Never a box behind the leaf's end: a face there, 1 mm from the end's rim, gets no light, and seen through the mesh past the culled rim it reads as a black band (LOD review).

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
| `LOD1` | 120 | 120 |
| `LOD2` | 76 | 80 |
| `LOD3` | 48 | 48 |

- `LOD0`: the frame solid (92: its two faces, the outline's rim and every panel's and the tail's rim), the mesh slabs (36), the guide frame (28: a U of 8 points, extruded) and two carriages (24). Within the ceiling with an honest leaf: no overrun.
- `LOD1`: one solid the frame's depth, its faces carrying frame, mesh and tail (a hole texel) as regions, rims only round the outline; the three panels' two middle uprights kept: 33 a face, 10 rim, so 76; the guide's U (28); both carriages as wedges (8 each, 16), which keep the box's yard side and foot, their street side sloping to the yard side's top: as boxes they would bring the tier to 128.
- `LOD2`: as `LOD1` with one meshed panel (no middle uprights): 17 a face, 10 rim, so 44; the guide's two legs as triangular prisms (16); both carriages as wedges (16).
- `LOD3`: one slab of the beam, the end upright, the diagonal and the meshed part to the top (the middle uprights and the top member gone; the top's rim carries the frame's colour), starting 1 mm behind the guide: 13 a face, 14 rim, so 40; the guide one triangular prism (8); no carriages. The tail's diagonal is kept, since it is what reads as a sliding gate.
- Before the switch review of 2026-12-10 the tiers were 180 / 104 / 72 / 44: the guide's U through `LOD2` and a box on `LOD3`; the carriages to `LOD1` (4.5 m) or `LOD0` (6 m); no end upright on `LOD3`. `LOD3` now stands at its ceiling and `LOD2` 4 under it: `LOD2` has room for the carriages or the middle uprights, not both (8 a wedge, 16 an upright).

## LOD review

The consumer switches the gates with the bays, by screen size: `LOD1` from 5.0 m, `LOD2` from 9.9 m and `LOD3` from 19.8 m, drawn out to 500 m (its measurement, December 2026, at 1080p with a 75° vertical FOV; Review status), where 1 cm spans about 1.4, 0.7 and 0.36 px. They are much nearer than the 1.8, 4 and 8 times the piece's length (8.40 m) of the rule of thumb. The tiers are built for those distances (`scripts/verkkoaita.py`, the gate's tier table) and were reviewed there on 2026-12-10, before and after the rework (`review/review_2026_12_10_gates/`; before and after side by side in `compare/index.html`, each tier pair in `pairs_before/` and `pairs_after/`):

- `scripts/review_fence_line.py --layout gate` at the consumer's 75° and 1920 × 1080: a level line with a 4.5 m and a 6 m opening, a gate on each, both leaves parked on 15 m of mixed, scaled bays between them, a post on every joint and the openings' posts from the sidecar, a 127° corner past the second opening; `--hands mirror` the same line mirrored, so all four pieces were laid. At each switch both tiers of the pair, the gates alone forced (`--gate-tier`; bays and posts at the consumer's own distances), with identical camera and light: each gate's leaf from the street 30° off face-on at eye level, face-on, raised 30°, and face-on from the yard, at the switch distance from the leaf's centre; noon and reverse sun.
- `scripts/review_asset.py --vfov 75 --cull`, each piece alone, front, oblique and rear at the same distances.
- Textures box-filtered to the level each distance draws (`scripts/review_atlas_mips.py`): the cutout at mips 2, 3 and 3, the frame atlas at 0, 0 and 1. Faces culled from behind as the consumer draws them (Cycles otherwise shows a slab's far face through its mesh).

| Part | `LOD0` | `LOD1` | `LOD2` | `LOD3` |
| --- | --- | --- | --- | --- |
| Members' depth | frame solid, panels open through it | painted on one slab | slab | slab |
| Guide | U: two legs, top bar | U | two legs, triangular prisms | one triangular prism, apex to the leaf |
| Carriages | boxes | wedges | wedges | — |
| Middle upright(s) | yes | yes | — | — |
| Top member | yes | yes | yes | the top rim's colour |
| Beam, end upright, diagonal, tail | yes | yes | yes | yes |

- **5.0 m** (`LOD0`/`LOD1`): before, the 6 m gate's carriages went here, dark blocks of about 40 × 13 px under the beam, plain from the yard; they now stay. What still changes is the members' depth: the beam's lit top inside each panel and the panel openings' sides, seen through the mesh from a raised or oblique view, a few px of shading along every member (most of the 10,000–75,000 px that differ by more than 24 levels in a frame); the outline, members, guide and carriages hold. A box guide was tried on `LOD1` and left out: its side toward the leaf's end, 1 mm from the end's rim, gets no light, and seen aslant through the leaf's mesh past the culled rim it reads as a black band some 15 px wide.
- **9.9 m** (`LOD1`/`LOD2`): the two middle uprights go, the one loss that shows: from the yard face-on, one line fewer across the leaf for each; from the street, behind the bays' mesh, hardly. The ceiling (80) holds the carriages or the uprights, not both: with the guide's legs, the 4.5 m gate's upright and carriages together need 92, the 6 m gate's two uprights 92 without any carriage; the carriages were kept, the larger dark shapes at the leaf's foot, as wedges (from the yard as boxes, from the street a sloped face seen through the mesh, 1–2 px of shading). The guide keeps both legs, each a prism whose flat side faces out; its 3 cm bar (2 px) goes. A box from the nose, tried here first, brought back the black band, 5–7 px wide.
- **19.8 m** (`LOD2`/`LOD3`): the carriages go (about 3 × 11 px), and the top member, which the bays' rail runs behind (1.98–2.02 m to its 1.94–2.00), so the leaf's top line only thins from about 3 px to the rail's 1.5. The guide's two legs become one prism, the same 13 cm (5 px) face-on. The end upright stays (before, it went here with the top member, a 2 px line across from the yard), and the earlier `LOD3` box's black band through the mesh is gone. `LOD3` has no room left for the carriages at 48.
- Pixels that differ by more than 24 levels between the two tiers of a pair (the 6 m gate from the street, noon), before and after: 25,687 and 26,215 at 5.0 m; 160 and 379 at 9.9 m; 384 and 608 at 19.8 m. The counts rise at 9.9 and 19.8 m because parts that went at a nearer switch, where they showed larger, now go there; what goes is a line of 1–3 px.
- Every tier keeps the leaf's outline, the meshed part, the beam, the end upright and the tail's diagonal; the tiers' plan bounds match `LOD0`'s, the guide's prisms standing in its bounds.
- In the line: no part enters an opening, the leaves clear every post and bay behind them, the guide stands just past the gate-side post.

## Interior geometry

The mesh slabs' edges lie 1 mm inside the frame's openings, the carriages' tops 1 mm under the beam, and on `LOD3` the leaf's end 1 mm behind the guide's apex: closure faces of closed solids, kept. The slabs' edges and the `LOD1`–`LOD3` tail regions sample a hole of the cutout tile, so they never show. The validator's hidden-surface test passes every tier; its candidates are the carriage tops under the beam.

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
- The catalog preview and `variants.png`; the gate line (LOD review) in both hands, from street and yard, near and far, at the corner, noon, morning and reverse sun, all three finishes; mip stress renders at mips 2 and 3.
- The tier pairs at the consumer's switch distances, 5.0, 9.9 and 19.8 m, both hands, culled from behind and with the mips those distances draw, before and after the tiers were reworked for them (LOD review; `review/review_2026_12_10_gates/`, `compare/index.html`).

Pending here: a parked gate on uneven ground (the leaf rides 90 mm over the ground, on carriages that stand on it). The consumer's decision, confirmed by its owner: it lays a parked leaf only where the ground under it varies by 60 mm or less.

Measured in the consumer (its figures, December 2026, at 1080p with a 75° vertical FOV; not measured here):

- The kit's cutout under its renderer: drawn with a dither rule that preserves coverage, reading the sidecar's `cutout` block, it holds 16.7–18.0 % of a test fence wall solid from 10 to 150 m (the tile's mip-0 coverage is 0.1797), where a plain alpha test at the shipped 0.33 keeps 15.6 % at 10 m, 0.01 % at 25 m and nothing beyond (`verkkoaita_panel`'s notes).
- Shadows through the mesh: the same rule runs in the shadow pass, so the mesh casts a veil-like shadow at any distance.
- Mips: built by its renderer from the PNGs as shipped, not repacked.
- Switch and cull distances: `LOD1` from 5.0 m, `LOD2` from 9.9 m, `LOD3` from 19.8 m, drawn out to 500 m (LOD review).
- Load: about 0.34 M triangles for 100 fenced factory lots seen from 40 m: a triangle count, not frame time or VRAM.
- Gates on uneven ground: the consumer lays a parked leaf only where the ground under it varies by 60 mm or less; elsewhere the opening stays open with its two posts.

Pending in the consumer: anisotropic filtering, its placer laying the gate by the sidecar's joints and keeping `park_x` straight, frame time, VRAM and the hardware they would run on (not stated).

## Tooling versions

Blender 5.3.0 (hash 02f0899d78e3), headless; the MCP addon was not used. System Python 3 with numpy 2.5.5, scipy 1.18.1, Pillow 13.0.0 for the textures.
