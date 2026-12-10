# verkkoaita_panel_half

## Style brief

One half bay of a chain-link steel fence (*verkkoaita*), 1.25 m between its joint axes, with no post: the filler that, with the full bay, fits any edge; the posts are their own piece (`verkkoaita_post`), stood on every joint.

A 1970s–90s Finnish works-yard fence that still reads current: woven 50 mm diamond mesh 2.0 m high in galvanised wire, a 42 mm tube top rail, round 60 mm galvanised posts set in concrete with only the tube showing above the ground. No barbed wire, no braces, no signs. It encloses the works and plant buildings (`tehdas_brick_gable`, `konepaja_element_monitors`) as the brick wall encloses the plant's lot. The consumer lays it along lot edges of any length at any angle: bays scaled 0.8–1.2 along their length to fit an edge, sheared to follow a slope, a post on every joint, corner and free end. At openings the kit's cantilever sliding gates (`verkkoaita_gate_*`: 4.5 m and 6 m, both hands) stand parked open beside them.

Generic: no lettering or recognisable real fence.

## Category and secondary use

`props/boundary/`, the chain-link fence kit (`verkkoaita_*`): this half bay, the full bay `verkkoaita_panel` and the post `verkkoaita_post`, and the sliding gates `verkkoaita_gate_4_5m_left`, `_4_5m_right`, `_6m_left` and `_6m_right`. No secondary use.

## Footprint

LOD0 bounds (glTF): x −0.625 … 0.625, y 0 … 2.023, z −0.021 … 0.021, so 1.25 × 0.042 m in plan and 2.02 m high against a 1.80 m standing figure (the rail's top 0.22 m over its head). The bay alone is not freestanding: it is laid between posts, whose caps rise to 2.06 m.

| | x | z (across) | height y |
| --- | --- | --- | --- |
| Joint axes | −0.625 and 0.625 (pitch 1.250) | 0 | |
| Mesh (a closed slab) | −0.625 … 0.625 | ±0.0025 | 0 … 1.979 |
| Top rail, 42.4 mm tube | −0.625 … 0.625 | ±0.0212 | 1.980 … 2.023 (centre 2.0014) |

Footprint in the facts sidecar (ground-level plan outline, glTF [x, z]): the slab's rectangle (−0.625, −0.0025) … (0.625, 0.0025).

## Construction

Built by `scripts/verkkoaita.py`, shared by the kit; `build.py` names the role (`panel_half`) and nothing else. Each tier is two disjoint closed solids, the mesh's slab and the rail, joined into one mesh without a boolean (they touch nothing: 1 mm between the slab's top and the rail), triangulated and checked closed with no zero-area face.

- **Pivot (attachment point):** on the ground, on the bay's centre line, midway between its joint axes (here the plan's centre). Authored: `asset_build.Asset(pivot=(0, 0, 0))`; every tier keeps LOD0's plan bounds.
- **Front:** none. The bay is symmetric about its centre line in shape and texture (the mesh is seen from either side, the rail is round), so the consumer may lay it either way round.
- **Materials:** two slots. Slot 0, `verkkoaita_panel_half`, the opaque frame: the rail and the slab's edges. Slot 1, `verkkoaita_panel_half_cutout`, the mesh: the slab's two faces, alpha-tested (Texture set).
- **The mesh** is a closed slab 5 mm thick, its two broad faces carrying the cutout and seen each from its own side (backface culling, not `doubleSided`); its top, bottom and ends sample a hole of the tile (alpha 0), so they never show. The diamond is 2.5/36 = 0.0694 m across each diagonal (a 49 mm mesh between parallel wires), 18 to this half bay and 36 to a full one: a column of crossings falls on every joint axis whatever the bay, and the bottom selvage's points stand on the ground. Its top selvage's points are at 1.979 m, 1 mm under the rail.
- **The rail** is a tube of 8 sides (`LOD0`), a vertex at its underside and on each axis, shaded smooth, its ends on the joint axes, inside the posts.

### Joint rule

All coordinates in these notes are in the exported glTF frame: metres, +Y up, +Z across the bay, origin at the pivot.

- **Joint axes.** The bay's joint axes are the vertical lines x = −0.625 and +0.625 on its centre line (z = 0). A `verkkoaita_post` stands centred on every joint axis, at the ground there, plumb. Bays carry no post.
- **Straight joint.** The next bay along the line has the same yaw and its pivot (pitch + pitch′)/2 further along local +X (each pitch after its x scale), so the joint axes coincide; one post stands on them.
- **Corner.** Any angle: the two bays' joint axes coincide on the corner point, each with its own yaw, and one post stands there. The mesh and rail stop on the axis, their section within 0.0212 m of the centre line, inside the narrowest post tier's inscribed radius (0.023 m, `LOD3`'s 4-sided post), so a bay meets its post alike at every angle.
- **Free end.** A post on the open joint axis.
- **Scale.** The consumer may scale a bay along x by 0.80–1.20 about its pivot to fit an edge: a full bay spans 2.00–3.00 m and a half 1.00–1.50 m, so one full and one half bay reach 3.00–4.50 m, and every edge of 1 m or more is reachable with whole bays. The diamonds stretch with it (at 0.8 and 1.2 they are 20 % narrower or wider), and nothing on the bay sits at a fixed spacing along it.
- **Shear.** To follow a slope the consumer shears a bay vertically about its pivot, y += k x with |k| ≤ 0.15 (15 %), so both its ends land on the ground at their posts. Posts stay plumb and unscaled; the mesh and rail rake with the slope, as real chain link does on a slope. Applied after the x scale.
- **Gate.** At an opening a regular post stands a post's radius outside each edge (the gate-side post and the catch post), and a `verkkoaita_gate_*` piece's leaf stands parked on the yard side beside the opening, behind the bays and posts that continue from the gate-side post, which run straight and level for its `park_x` (the gate's notes and sidecar `line.gate`).

The sidecar states this in `line` (`model_facts.LINE_KEYS`): `role` `bay`, `pitch_m` 1.25, `joints_x` [−0.625, 0.625], `joint_rule` `post`, `post_diameter_m` 0.066, `scale_x` [0.8, 1.2], `shear_max` 0.15. `model_facts.check()` holds the bay's LOD0 bounds to its joints in x and within the post's radius in z.

### No multi-bay run

A longer piece (say four bays with posts) was considered and not built: its interior posts would be scaled and sheared with it (no longer plumb or round), its `LOD3` would not hold four bays' worth of mesh and posts in 48 triangles, and the consumer instances bays and posts anyway, so it would save nothing but placements.

## Per-tier triangle counts

| Tier | Triangles | Ceiling (`prop_boundary`) |
| --- | --- | --- |
| `LOD0` | 40 | 200 |
| `LOD1` | 24 | 120 |
| `LOD2` | 24 | 80 |
| `LOD3` | 20 | 48 |

- `LOD0`: the slab (12) and the rail as an 8-sided tube (16 sides, two 8-gon ends of 6 each).
- `LOD1`, `LOD2`: the slab and a 4-sided rail (8 sides, ends of 2 each). The same geometry: a box with the rail painted on its top strip would save 4 triangles but lose the rail's shaded underside, which reads at 8–10 m, where the consumer shows `LOD2`.
- `LOD3`: one closed box of the rail's width (±0.0212 m) to the rail's top: the mesh on its sides to 1.979 m, the rail painted round its top strip and over its top, hexagonal ends on a dark patch inside the posts.

Far below the ceilings: the bay is a plane and a tube. The mesh's wires are texture on every tier, since their geometry would cost thousands of triangles; the cutout is what the brief approved for it.

## LOD review

The consumer switches by screen size, at about 1.8, 4 and 8 times the largest dimension (its height, 2.02 m): `LOD1` from ~3.6 m, `LOD2` from ~8 m, `LOD3` from ~16 m. Reviewed at its 75° vertical FOV, 1920 × 1080, with `scripts/review_fence_line.py` (`review/review_2026_12_09_verkkoaita/line*`): a test line of full and half bays at x scales 0.8, 1.0 and 1.2 on level ground, an outside corner of 127°, a second run up a 15 % slope with its bays sheared, a free end, a 1.8 m figure; each piece's tier chosen by its screen size from the camera, and each tier forced on the whole line for pairs, near (4 m, eye level), at the corner (3 m), oblique (15 m, raised) and from 40 and 80 m.

- Every tier keeps the mesh, its colour and density, the rail's line and the bay's outline; `LOD0`–`LOD2` are indistinguishable from 3 m on, and `LOD3`'s painted rail reads as a flat band only from under ~5 m, inside `LOD1`'s range.
- Corner, slope and scale: posts plumb on every joint, mesh and rail raking with the slope, no gap or overlap showing at any joint, the stretched bays' diamonds within what real fences show.
- Six views of each piece (`six_*`), the catalog preview, noon, reverse and dusk sun, both sides of the line.

**The consumer's measurement**, December 2026, at 1080p with a 75° vertical FOV, switching by screen size: the bays and the gates show `LOD1` from 5.0 m, `LOD2` from 9.9 m and `LOD3` from 19.8 m, and are drawn out to 500 m. These are the consumer's figures, not measured here; the half bay switches with the full bay, farther than the estimate above from its own height, so each tier first shows farther off than reviewed. The cutout under the consumer's renderer is in Texture set. The half bay's tiers are the full bay's cut to its pitch and were reviewed on the same line, beside it.

## Interior geometry

The slab's ends and the rail's ends lie on the joint axes, inside the posts when laid; they are closure faces of closed solids, kept. The slab's edge faces (top, bottom, ends) sample a hole of the cutout tile, so the 5 mm faces never show as a line. The validator's hidden-surface test finds nothing hidden on any tier.

## Known simplifications

- No bottom tension wire, no line wire ties, no knuckle or twist ends at the selvages, no tension bars, bands or post-to-rail fittings: under the relief threshold, and a sub-pixel wire shimmers. The top selvage's points stop under the rail.
- The mesh is a flat lattice on one plane, not woven in depth; it does not sag between posts.
- The mesh reaches the ground (the validator and sidecar need ground contact); a security fence's 50 mm gap would show as grass under it.
- No concrete footing: the posts' footings are below ground, as built.

## Texture set

Two texture sets, two material slots.

### Frame atlas

One 512 × 512 atlas at 64 texels/m, shared by the kit (painted once by `scripts/verkkoaita.py export` and written into each piece's `export/` under its name). Supersampling `atlas.SS` = 4, box-filtered in linear light; `atlas.pad()` last.

- rows 0–162, **POST** band, tiling in U, V = height from the ground (0–2.45 m): the post tube to 2.03 m, its cap above. U runs once round a post over the band's whole width, so the post has no seam: 512 texels round a 0.19 m tube, a density deviation of ×43 around and 64 texels/m up; its noise is stretched by the same factor to come out round.
- rows 164–178, **RAIL** band, tiling in U along x, V round the tube from its underside (its 0.133 m circumference over 8.5 rows).
- rows 182–196, patches: blank (dark, the ends inside the posts), soffit (the cap's underside), cap top.
- rows 200–356: the sliding gates' (`verkkoaita_gate_*`): the GATE band (200–340, V = height) and the carriage's patches; unused by the bays and the post, whose rows are unchanged by them. Rows 360–510 are free.

Relief heights for the normal map: the cap's rim 2 mm, zinc's faint mottle 0.15 mm. Weathering (`scripts/weathering.py`, moderate): soil splash and a little rust at the post's foot, light runs under the cap, dust on the rail's top side, grime and faded finish as noise.

### Cutout tile (the mesh)

A 256 × 256 RGBA tile of 8 × 8 diamonds that repeats in U and V across the slab: 460.8 texels/m, a deliberate density deviation (×7.2) for a 3–4 mm wire. Drawn wire 1.8 px (3.9 mm), a knot of 1.8 px radius at each crossing where the zigzags hook, each zigzag its own faint tone, overlap shading toward the crossings. Alpha is the wires' supersampled coverage (mean 0.165, so the mesh hides about 17 % of what is behind it face-on); the colour under the holes is padded from the wires (`atlas.cutout()`), so filtering adds no dark fringe. The same alpha in all three variants.

The lattice stands 4 px off the tile's origin (`OFFSET_PX`), chosen for the mip chain: both wire families then run along the diagonals of mip 1 and mip 2 texel blocks, and every crossing lies at a mip 3 texel's centre (an odd offset loses one wire family at mip 2).

The alpha cutoff is 0.33, not glTF's default 0.5, chosen from the coverage of a box-filtered chain with each level sampled bilinearly, as a GPU's plain alpha test samples it (`verkkoaita.py coverage`; the validator prints the same at the exported cutoff). Area kept at mips 0–3: at 0.33, 20, 23, 23 and 9 %; at 0.5, 17, 15, 6 and 0 % (mip 2 only dots at the crossings, mip 3 nothing). At 0.33 whole diamonds hold through mip 2 at a near-even weight and the crossings show as dots at mip 3, for a wire drawn about 10 % heavier near.

### Mip review

Whole-atlas mips (`review_atlas_mips.py`, alpha box-filtered with the colour) at mip 1, 2, 3 and 5 on the test line, near, at the corner, oblique (noon and reverse sun) and from 40 m (`review/review_2026_12_09_verkkoaita/line_mips/`). Face-on, mip 1 begins at about 3 m, mip 2 at 6 m and mip 3 at 12 m (704/d px per metre at the consumer's camera against 460.8 texels/m); grazing views reach each level sooner. Under a plain alpha test the mesh reads as diamonds to ~12 m, as a dotted veil to ~25 m (mip 3), and from mip 4 (~25 m) is gone, leaving posts and rail: the fence then reads as its frame, a line of posts under a rail. No colour leaks between frame regions at any level; the frame atlas's bands wrap in U and its patches sit in their own padding.

The veil a real fence shows beyond ~30 m is the consumer's. **The consumer's measurement**, December 2026, at 1080p with a 75° vertical FOV: it draws the cutout with a dither rule that preserves coverage, reading the sidecar's `cutout` block, in the shadow pass too, so the mesh casts a veil-like shadow at any distance; its renderer builds the mip chain itself from the PNGs as shipped, not repacked. Share of a test fence wall drawn solid, against the tile's mip-0 coverage of 0.1797, and its change from frame to frame with the camera moving:

| Distance | Drawn solid, dither rule | Drawn solid, plain alpha test at 0.33 | Change frame to frame |
| --- | --- | --- | --- |
| 10 m | 16.67 % | 15.6 % | 5.4 % |
| 25 m | 16.70 % | 0.01 % | 3.6 % |
| 60 m | 16.84 % | 0 | 0.35 % |
| 150 m | 17.98 % | 0 | 0 % |

These are the consumer's figures, not measured here. Pending in the consumer: anisotropic filtering.

### Inventory

9 PNGs per bay: the frame's 3 albedo (RGB), ORM and normal at 512; the mesh's 3 albedo (RGBA) and ORM at 256. Identical in the two bays; the post ships the frame's 5.

## Variant list

Three finishes, posts, rail and wire alike, matching the kit's other pieces by name:

- `galvanised` (default): weathered hot-dip zinc, frame (138, 141, 139), cap (124, 127, 126), wire (146, 149, 147) sRGB.
- `green`: a muted moss-green coat, RAL 6005-like: frame (52, 71, 58), wire (56, 76, 62).
- `black`: a weathered black coat, RAL 9005-like: frame (37, 38, 38), wire (42, 43, 43).

Weathered zinc is a dull patina, not bright metal, so every finish is a dielectric (metallic 0, roughness about 0.55) and they share one ORM; the coated wire is PVC or powder over steel. Three rather than the props' 1–2: boundary pieces may carry three (Props), and works yards use all three.

## Export

Two materials on every tier:

- `verkkoaita_panel_half` (opaque): albedo → `baseColorTexture`, ORM → `metallicRoughnessTexture` and `occlusionTexture`, normal → `normalTexture` at scale 1.
- `verkkoaita_panel_half_cutout`: `alphaMode` `MASK`, `alphaCutoff` 0.33 (Texture set); RGBA albedo → `baseColorTexture`, the tile's ORM → `metallicRoughnessTexture` and `occlusionTexture`; no normal map; single-sided.

All images external PNGs with no `bufferView` (checked by the validator on every tier). No emission: unlit (`night_lit=False`); `variants.png` is the day row of the three finishes. glTF export by `asset_build.export_all()`: GLB, selection only, +Y up, modifiers applied, keep original textures, no cameras or lights.

Rebuild from the repository root:

```bash
python3 scripts/verkkoaita.py export props/boundary/verkkoaita_*
blender --background --python props/boundary/verkkoaita_panel_half/build.py
blender --background --python props/boundary/verkkoaita_panel_half/build.py -- facts
```

Facts sidecar `export/verkkoaita_panel_half.model.json`: version 4, hero false, dwellings 0, no doors or storeys, the footprint above, the `line` block, `textures.cutout_orm` and each variant's `cutout` albedo, bounds from `LOD0`, and the `cutout` block measured from the shipped files: `alpha_cutoff` 0.33, `coverage` 0.1797 (texels at or over the cutoff, mip 0), `texels_per_m` [460.8, 460.8], `cell_px` [32, 32] and `cell_m` [0.0694, 0.0694] (one diamond).

## Review status

Done here:

- `scripts/validate_asset.py … prop_boundary`: 0 FAIL (cutout approved; MASK at 0.33 on the cutout material, its ORM bound; RGBA albedos with one alpha; coverage per mip printed).
- Six views (`review/review_2026_12_09_verkkoaita/six_panel_half/`), the catalog preview and `variants.png`.
- The test line (Joint rule, LOD review): mixed full and half bays at scale 0.8, 1.0 and 1.2, a 15 % sheared run on a slope, a 127° corner with its post, a free end, near and far, both sides, noon, reverse and dusk, all three finishes; each tier on the whole line; mip stress renders at mip 1–5.
- Byte-identity of the shared tooling's change: `tiilimuuri_run_10m` and `tiilimuuri_gate_left` rebuilt from the changed scripts export byte-identical `.glb` files, and the brick atlas byte-identical PNGs.

Measured in the consumer (its figures, December 2026, at 1080p with a 75° vertical FOV; not measured here):

- The kit's cutout under its renderer: drawn with a dither rule that preserves coverage, reading the sidecar's `cutout` block, it holds 16.7–18.0 % of a test fence wall solid from 10 to 150 m (the tile's mip-0 coverage is 0.1797), where a plain alpha test at the shipped 0.33 keeps 15.6 % at 10 m, 0.01 % at 25 m and nothing beyond (Texture set).
- Shadows through the mesh: the same rule runs in the shadow pass, so the mesh casts a veil-like shadow at any distance.
- Mips: built by its renderer from the PNGs as shipped, not repacked.
- Switch and cull distances: `LOD1` from 5.0 m, `LOD2` from 9.9 m, `LOD3` from 19.8 m, drawn out to 500 m (LOD review).
- Load: about 0.34 M triangles for 100 fenced factory lots seen from 40 m: a triangle count, not frame time or VRAM.

Pending in the consumer: anisotropic filtering, scale and shear applied by its placer, depth at the joints (bays' ends lie inside the posts; no coplanar faces), frame time, VRAM and the hardware they would run on (not stated).

## Tooling versions

Blender 5.3.0 (hash 02f0899d78e3), headless; the MCP addon was not used. System Python 3 with numpy 2.5.5, scipy 1.18.1, Pillow 13.0.0 for the textures.
