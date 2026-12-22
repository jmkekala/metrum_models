# verkkoaita_run_10m

## Style brief

Four full bays of the chain-link steel fence (*verkkoaita*) with their posts as one piece, 10.00 m between its joint axes, for the long straight and level stretches of a works lot's edge. It looks as four `verkkoaita_panel` bays and four `verkkoaita_post` posts laid in a line look: the same mesh, rail, posts, heights and finishes.

A 1970s–90s Finnish works-yard fence that still reads current: woven 50 mm diamond mesh 2.0 m high in galvanised wire, a 42 mm tube top rail, round 60 mm galvanised posts set in concrete with only the tube showing above the ground. No barbed wire, no braces, no signs. Generic: no lettering or recognisable real fence.

## Category and secondary use

`props/boundary/`, the chain-link fence kit (`verkkoaita_*`): this run beside the full and half bays (`verkkoaita_panel`, `verkkoaita_panel_half`), the post `verkkoaita_post` and the sliding gates `verkkoaita_gate_*`. No secondary use.

## Footprint

LOD0 bounds (glTF): x −5.033 … 5.000, y 0 … 2.060, z −0.033 … 0.033, so 10.033 × 0.066 m in plan and 2.06 m high against a 1.80 m standing figure (the rail's top 0.22 m over its head, the caps 0.26 m).

| | x | z (across) | height y |
| --- | --- | --- | --- |
| Joint axes | −5.000 and 5.000 (pitch 10.000) | 0 | |
| Post axes | −5.000, −2.500, 0, 2.500 | 0 | |
| Mesh (a closed slab) | −5.000 … 5.000 | ±0.0025 | 0 … 1.979 |
| Top rail, 42.4 mm tube | −5.000 … 5.000 | ±0.0212 | 1.980 … 2.023 |
| Post tube, 60 mm | ±0.030 round each post axis | ±0.030 | 0 … 2.030 |
| its cap and dome, 66 mm | ±0.033 | ±0.033 | 2.030 … 2.060 |

The −X post overhangs its joint axis by its cap's radius; the pivot is the joint axes' midpoint, not the plan's centre (x −0.017).

Footprint in the facts sidecar (ground-level plan outline): the slab's rectangle and each post's 12-gon of radius 0.030 as one outline, 57 points.

## Construction

Built by `scripts/verkkoaita.py`, shared by the kit; `build.py` names the role (`run_10m`) and nothing else. Each tier is six closed solids in one mesh (five on `LOD3`): one mesh slab and one rail 10 m long, and the four posts, triangulated and checked closed with no zero-area face. The slab and the rail pass through the posts rather than stopping at each: four of each would cost 12 more triangles per bay for the slab alone. No vertex or edge is shared between two solids. Each solid's volume is positive on every tier: every face points outward.

- **Pivot (attachment point):** on the ground, on the centre line, midway between the joint axes. Authored: `asset_build.Asset(pivot=(0, 0, 0))`; every tier keeps LOD0's plan bounds.
- **Front:** none; it is symmetric about its centre line in shape and texture. Its ends differ (a post at −X, none at +X), so turning it 180° moves the open end to the other side.
- **Posts:** each tier's are `verkkoaita_post`'s of the same tier, vertex for vertex (positions within 0.3 µm, the same UVs).
- **Mesh:** the bays' slab, a closed 5 mm solid whose two broad faces carry the cutout, each seen from its own side (backface culling, not `doubleSided`). The run is 144 diamonds long, 36 to a bay, so a column of crossings falls on every post axis and on both joint axes, as on a bay's.
- **Materials:** two slots, `verkkoaita_run_10m` (opaque: rail and posts) and `verkkoaita_run_10m_cutout` (the slab).

### Joint rule

All coordinates are in the exported glTF frame: metres, +Y up, origin at the pivot.

- **Joint axes** are the vertical lines x = −5.00 and +5.00 on the centre line (z = 0).
- **Posts** stand at x = −5.00, −2.50, 0 and +2.50, part of the piece. There is none at +5.00: mesh and rail stop on that joint axis, and whatever comes next brings the post.
- **Run after run:** the next run's pivot 10.00 m further along local +X, the same yaw; its −X post stands on the joint. No post piece between them.
- **Run after bay:** the run's −X post closes the bay. No post piece on that joint.
- **Bay after run, a gate's post, or a free end:** a `verkkoaita_post` on the run's +X joint axis.
- **Corner:** any angle, as with bays. The arriving run's +X axis and the departing run's −X axis coincide on the corner point, and the departing run's post is the only one there. With the runs laid nose to tail round a lot, every corner gets one post.
- **Straight and level only:** the consumer neither scales nor shears a run, since both would deform its posts. Edges of other lengths take runs and then bays (scaled 0.8–1.2) for the rest; slopes take bays.

`verkkoaita.check_layout()` holds the posts to the bay axes with the +X joint's left out, the joint axes to half the length either side of the pivot, and a mesh crossing to every axis.

The facts sidecar carries no `line` block, as the brick runs' do not: the block has no key for posts inside a piece. The rule above is the statement of it.

## Per-tier triangle counts

| Tier | Triangles | Ceiling (this piece) | Four bays and four posts |
| --- | --- | --- | --- |
| `LOD0` | 512 | 550 | 632 |
| `LOD1` | 272 | 300 | 344 |
| `LOD2` | 136 | 160 | 208 |
| `LOD3` | 68 | 80 | 128 |

- The ceilings are this piece's alone (owner, 2026-12-22; `validate_asset.py`, `PIECE_BUDGETS`), over the boundary class's 200, 120, 80 and 48: it stands for eight pieces.
- `LOD0`: four posts of 118 (472), the slab (12) and the 8-sided rail (28).
- `LOD1`: four 8-sided posts of 62, the slab, a 4-sided rail (12).
- `LOD2`: four 8-sided plain cylinders of 28, the slab, the 4-sided rail.
- `LOD3`: four 4-sided posts of 12 and one closed box for mesh and rail (20), the bays' `LOD3`.

What it saves over laid pieces is the inner bays' slabs and rails, and seven placements in eight; the posts are nine tenths of `LOD0`.

## LOD review

The run's switch distances in the consumer are not measured. Two cases were reviewed, at 1920 × 1080, faces culled from behind, each piece's tier in the test line chosen by its distance:

- **By its length** (the rule of thumb, 1.8, 4 and 8 times 10 m): `LOD1` from 18 m, `LOD2` from 40 m, `LOD3` from 80 m at the consumer's 75° vertical FOV; the same screen size at 50° is 30, 66 and 132 m. Pairs rendered raised and oblique at 75° and nearly face-on at 50°: no pixel differs by more than 17 of 255, the frame's mean by under 0.01.
- **As the kit's bays and gates were measured** (5.0, 9.9 and 19.8 m, whatever the gate's length): pairs at 5, 10 and 20 m differ in under 0.05 % of pixels by more than 8 of 255, along the rail and the posts' edges.

**Beside bays on their own tiers.** If the run switches by its length it stays on a nearer tier than the bays next to it. At 6 and 12 m (run `LOD0`, bays `LOD1` and `LOD2`) and at 45 m (`LOD2` beside `LOD3`) the two read alike. **At 25 m face-on against the sky, the run's rail (`LOD1`) still shows its lit top and shaded underside, 17 and 12 of 255 off the sky, where the bays' rail (`LOD3`, painted on a box) is within 3**, so a rail line ends at the joint. It is the bays' own `LOD2` to `LOD3` step, seen side by side from about 20 to 40 m; in the raised, reverse-lit view at 25 m it does not show. Switching the run at the bays' distances removes it, as each tier of the run renders as the same tier of the bays.

**Against laid pieces.** The run beside its closing post, and four bays with five posts, from the same camera on `LOD0` (4 m), `LOD1` (8 m, oblique) and `LOD3` (4 m): no pixel differs by more than 14 of 255, the frame's mean by under 0.15.

## Interior geometry

- The slab and the rail run on through the posts, 0.06 m at each, and their −X ends lie inside the −X post; their +X ends lie inside the next piece's post when laid. These are parts of long faces or closure faces of closed solids, kept: cutting them out would add triangles.
- On `LOD3` the validator reports 18 of 68 triangles hidden (26.5 %, 0.8 m² vertical): halves of the 4-sided posts' faces behind the box's mesh faces, which it treats as opaque. The box is ±0.0212 m deep and the post ±0.033 m, the same overlap a laid bay and post have; the mesh is see-through, so these faces show.
- `LOD0`–`LOD2`: 4 to 8 closure triangles hidden, the slab's and rail's −X ends.

## Known simplifications

- As the bays' and the post's: no tension wire, ties, tension bars, post fittings or footing; the mesh is a flat lattice on one plane that reaches the ground.
- The wire's faint tone per zigzag (0.94–1.04) repeats every 8 diamonds and runs on through the run, where each laid bay (4.5 tiles) starts it anew, so in the second and fourth bays it stands half a tile over from a laid bay's. The wires themselves lie in the same place to under 0.001 px. The rail's faint mottle likewise runs on instead of restarting at each post.
- The four posts are the same post, unturned: their weathering repeats, as a laid line's does.

## Texture set

The kit's two texture sets, painted once by `scripts/verkkoaita.py export` and written into each piece's `export/` under its name; byte-identical to the bays'. Layout, painting, relief and weathering are in `verkkoaita_panel`'s notes.

- **Frame atlas:** 512 × 512 at 64 texels/m, supersampling `atlas.SS` = 4, `atlas.pad()` last. The run samples the POST band (rows 0–162, V = height, U once round a post), the RAIL band (rows 164–178, tiling in U along x) and the soffit, cap and blank patches.
- **Cutout tile:** 256 × 256 RGBA, 8 × 8 diamonds at 460.8 texels/m, a deliberate density deviation for a 3–4 mm wire; it repeats 18 times along the run. Alpha tested at 0.33.
- **The cutout is approved** for the kit's mesh (owner, 2026-12-09; `CUTOUT_APPROVED`).

Mips: area the 0.33 cutoff keeps at mips 0–5, sampled bilinearly: 20, 23, 23, 9, 0 and 0 %. Whole-atlas mips 1, 2 and 3 rendered with the run beside bays at 6, 12 and 25 m: the run and the bays thin alike, posts and rail hold, no colour leaks between regions. The mesh beyond about 25 m under a plain alpha test is the consumer's, whose coverage-preserving rule reads the sidecar's `cutout` block.

Inventory: 9 PNGs, the frame's 3 albedo, ORM and normal at 512 and the mesh's 3 RGBA albedo and ORM at 256; none unique to this piece.

## Variant list

The kit's three finishes, posts, rail and wire alike; three as boundary pieces may carry (Props):

- `galvanised` (default): weathered hot-dip zinc, frame (138, 141, 139), cap (124, 127, 126), wire (146, 149, 147) sRGB.
- `green`: a muted moss-green coat: frame (52, 71, 58), cap (45, 62, 51), wire (56, 76, 62).
- `black`: a weathered black coat: frame (37, 38, 38), cap (32, 33, 33), wire (42, 43, 43).

## Export

Two materials on every tier:

- `verkkoaita_run_10m` (opaque): albedo → `baseColorTexture`, ORM → `metallicRoughnessTexture` and `occlusionTexture`, normal → `normalTexture` at scale 1.
- `verkkoaita_run_10m_cutout`: `alphaMode` `MASK`, `alphaCutoff` 0.33; RGBA albedo → `baseColorTexture`, the tile's ORM → `metallicRoughnessTexture` and `occlusionTexture`; no normal map; single-sided.

All images external PNGs with no `bufferView`. No emission: unlit (`night_lit=False`); `variants.png` is the day row of the three finishes. glTF export by `asset_build.export_all()`: GLB, selection only, +Y up, modifiers applied, keep original textures, no cameras or lights.

Rebuild from the repository root:

```bash
python3 scripts/verkkoaita.py export props/boundary/verkkoaita_run_10m
blender --background --python props/boundary/verkkoaita_run_10m/build.py
blender --background --python props/boundary/verkkoaita_run_10m/build.py -- facts
```

Facts sidecar `export/verkkoaita_run_10m.model.json`: version 4, hero false, dwellings 0, no doors or storeys, the footprint above, no `line` block, and the `cutout` block with the bays' values: `alpha_cutoff` 0.33, `coverage` 0.1797, `texels_per_m` [460.8, 460.8], `cell_px` [32, 32], `cell_m` [0.0694, 0.0694].

## Review status

Done here:

- `scripts/validate_asset.py … prop_boundary`: 0 FAIL.
- The exported tiers compared with `verkkoaita_panel`'s and `verkkoaita_post`'s: posts vertex for vertex, the mesh's texel positions, the +X end's section, the lattice's phase at both joints, every solid closed and outward, plan bounds equal on every tier.
- A test line of bays, two runs, a 127° corner, a third run, bays and a closing post: joins bay–run, run–run, run–bay and the corner from outside, above and inside, one post on each; both sides of the line; noon and reverse sun; faces culled from behind.
- The six views, the catalog preview, `variants.png`; green and black beside bays of the same finish.
- The kit's other pieces unchanged: their textures and the tiers of the panel, half panel, post and one gate rebuilt from the changed script are byte-identical.

Pending in the consumer: the run's switch distances (LOD review), its cutout rule on a 10 m piece, the placer's use of the joint rule (no post piece on a run's −X joint), depth where rail and mesh pass through the posts, anisotropic filtering, frame time and VRAM.

## Tooling versions

Blender 5.3.1 (hash 6dba84d904e6), headless; the MCP addon was not used. System Python 3 with numpy 2.5.5, scipy 1.18.1, Pillow 13.0.0 for the textures.
