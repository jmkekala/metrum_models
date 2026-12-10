# verkkoaita_post

## Style brief

The chain-link fence's round post: a 60 mm galvanised steel tube under a 66 mm cap with a low dome, 2.06 m to its top, set in concrete below the ground with only the tube showing. It stands on every joint axis of the kit's bays (`verkkoaita_panel`, `verkkoaita_panel_half`), at every corner whatever its angle, and at every free end.

A 1970s–90s Finnish works-yard fence that still reads current: woven 50 mm diamond mesh 2.0 m high on round posts at most 2.5 m apart, a tube top rail, no barbed wire, no braces. It encloses the works and plant buildings (`tehdas_brick_gable`, `konepaja_element_monitors`). Generic: no lettering or recognisable real fence.

## Category and secondary use

`props/boundary/`, the chain-link fence kit (`verkkoaita_*`): this post, the full bay `verkkoaita_panel` and the half bay `verkkoaita_panel_half`, and the sliding gates `verkkoaita_gate_4_5m_left`, `_4_5m_right`, `_6m_left` and `_6m_right`. No secondary use.

## Footprint

LOD0 bounds (glTF): x and z −0.033 … 0.033, y 0 … 2.060: 0.066 m round in plan, 2.06 m high against a 1.80 m standing figure (the cap 0.26 m over its head, 0.04 m over the bays' rail).

| | radius | height y |
| --- | --- | --- |
| Tube | 0.030 | 0 … 2.030 |
| Cap | 0.033 | 2.030 … 2.050 |
| Dome | to 0.024 at 2.057 | apex 2.060 |

Footprint in the facts sidecar (ground-level plan outline, glTF [x, z]): the tube's 12-gon of radius 0.030, a vertex on each axis.

## Construction

Built by `scripts/verkkoaita.py`, shared by the kit; `build.py` names the role (`post`) and nothing else. Each tier is one closed solid of revolution of the post's profile, triangulated and checked closed with no zero-area face.

- **Pivot (attachment point):** on the ground at the tube's axis, the centre of its ground contact. Authored: `asset_build.Asset(pivot=(0, 0, 0))`; every tier keeps LOD0's plan bounds (±0.033 m), a vertex on each axis at every tier.
- **Front:** none. The post is the same from every side (sides in multiples of four, its texture's U once round it).
- **Profile:** the tube shaded smooth; the cap's underside a flat ring (the shadow line under its lip), its side shaded smooth, the dome a smooth fan.
- **One material**, `verkkoaita_post`, opaque: the post carries no cutout.

### Joint rule

All coordinates in these notes are in the exported glTF frame: metres, +Y up, origin at the pivot.

- A post stands centred on every joint axis of the bays, at the ground there, plumb and unscaled, at any yaw: on a straight joint, on a corner of any angle and at a free end.
- The bays' mesh and rail end on the joint axis, their section within 0.0212 m of their centre line; the narrowest tier's inscribed radius is 0.023 m (`LOD3`, 4 sides at 0.033 m), so every bay end stays inside every tier of the post at every angle.
- Bays may be scaled 0.8–1.2 along their length and sheared up to 15 % to follow a slope; the post never is: its sidecar `line` states `scale_x` [1, 1] and `shear_max` 0.
- At an opening a post stands a post's radius outside each edge: the gate-side post, where the fence beside the parked gate starts, and the catch post on the far edge. Both are this plain post; the sliding gates (`verkkoaita_gate_*`) carry their own guide frame and need no distinct catch post, since the consumer keeps the openings open.

The sidecar states this in `line` (`model_facts.LINE_KEYS`): `role` `post`, `pitch_m` 0, `joints_x` [0], `joint_rule` `post`, `post_diameter_m` 0.066, `scale_x` [1, 1], `shear_max` 0. `model_facts.check()` holds its plan bounds to ±0.033.

## Per-tier triangle counts

| Tier | Triangles | Ceiling (`prop_boundary`) |
| --- | --- | --- |
| `LOD0` | 118 | 200 |
| `LOD1` | 62 | 120 |
| `LOD2` | 28 | 80 |
| `LOD3` | 12 | 48 |

- `LOD0`: 12 sides: the foot (10), tube (24), cap underside (24), cap side (24), dome ring (24) and apex fan (12).
- `LOD1`: 8 sides, the dome's ring dropped (the cap's rim rises straight to the apex): foot 6, tube, underside and cap side 16 each, fan 8.
- `LOD2`: 8 sides, one cylinder of the cap's radius from the ground to 2.06 m with a flat top: the post's line, its cap painted at the top of the band.
- `LOD3`: the same cylinder with 4 sides.

`LOD2` and `LOD3` stand at the cap's radius to keep the plan bounds; the 3 mm step from tube to cap is under a pixel beyond ~8 m, where the consumer shows `LOD2`.

## LOD review

The consumer switches by screen size, at about 1.8, 4 and 8 times the largest dimension (2.06 m): `LOD1` from ~3.7 m, `LOD2` from ~8.2 m, `LOD3` from ~16.5 m. Reviewed on the kit's test line (`scripts/review_fence_line.py`, `review/review_2026_12_09_verkkoaita/line*`), at the consumer's 75° vertical FOV, 1920 × 1080: each piece's tier by its screen size from the camera, and each tier forced on the whole line, near (4 m), at the corner (3 m), oblique (15 m), from 40 and 80 m.

- At the corner (3 m) the four tiers differ only in the cap's dome and the facets of `LOD3`'s square post seen edge-on; at the consumer's switches each tier is indistinguishable from its neighbour. A square `LOD3` post is about 2 px wide at 16 m.
- The posts stand plumb on every joint of the line, on level ground and on the 15 % slope, with no bay end showing past a post at the 127° corner.

**The consumer's measurement**, December 2026, at 1080p with a 75° vertical FOV, switching by screen size: the post shows `LOD1` from 7.7 m, `LOD2` from 15.4 m and `LOD3` from 30.9 m, and is drawn out to 500 m. These are the consumer's figures, not measured here: about twice the estimate above, so each tier first shows farther off than reviewed.

## Known simplifications

- No concrete footing above the ground, no post-to-rail or tension band fittings, no line-wire ties: under the relief threshold, and a works fence sets its footing below the ground.
- The cap is a plain cylinder with a low dome, not a pressed cap with a rail eye.

## Texture set

The kit's frame atlas, 512 × 512 at 64 texels/m (painted by `scripts/verkkoaita.py export`, written into each piece's `export/` under its name); see `verkkoaita_panel`'s notes for the layout. The post samples the **POST** band (rows 0–162, V = height from the ground, U once round the post over the band's whole width: no seam, a density deviation of ×43 around and 64 texels/m up), the soffit patch under its cap, the cap-top patch and the blank patch under its foot. Supersampling `atlas.SS` = 4; `atlas.pad()` last. Relief: the cap's rim 2 mm. Weathering (`scripts/weathering.py`, moderate): soil splash and a little rust at the foot, light runs under the cap, grime and faded finish as noise.

Mips: the frame atlas at mip 1, 2, 3 and 5 on the test line (`review/review_2026_12_09_verkkoaita/line_mips/`): the post band wraps in U, its cap colour stays on the cap, no leak. In the consumer (December 2026, at 1080p with a 75° vertical FOV) its renderer builds the mip chain itself from the PNGs as shipped, not repacked. Pending in the consumer: anisotropic filtering.

Unique textures: 5 PNGs at 512 (3 albedo, ORM, normal), identical to the bays' frame set.

## Variant list

Three finishes, the kit's names, posts, rail and wire alike:

- `galvanised` (default): weathered hot-dip zinc, tube (138, 141, 139), cap (124, 127, 126) sRGB.
- `green`: a muted moss-green coat, RAL 6005-like: (52, 71, 58), cap (45, 62, 51).
- `black`: a weathered black coat, RAL 9005-like: (37, 38, 38), cap (32, 33, 33).

Every finish a dielectric (metallic 0, roughness about 0.55): weathered zinc is a dull patina. Three rather than the props' 1–2: boundary pieces may carry three (Props).

## Export

One material, `verkkoaita_post`, on every tier: albedo → `baseColorTexture`, ORM → `metallicRoughnessTexture` and `occlusionTexture`, normal → `normalTexture` at scale 1, all external PNGs with no `bufferView` (checked by the validator on every tier). Opaque; no emission (`night_lit=False`); `variants.png` is the day row of the three finishes. glTF export by `asset_build.export_all()`: GLB, selection only, +Y up, modifiers applied, keep original textures, no cameras or lights.

Rebuild from the repository root:

```bash
python3 scripts/verkkoaita.py export props/boundary/verkkoaita_*
blender --background --python props/boundary/verkkoaita_post/build.py
blender --background --python props/boundary/verkkoaita_post/build.py -- facts
```

Facts sidecar `export/verkkoaita_post.model.json`: version 4, hero false, dwellings 0, no doors or storeys, the footprint above, the `line` block, bounds from `LOD0`.

## Review status

Done here:

- `scripts/validate_asset.py … prop_boundary`: 0 FAIL.
- Six views (`review/review_2026_12_09_verkkoaita/six_post/`), the catalog preview and `variants.png`.
- The kit's test line: posts on every joint of mixed, scaled and sheared bays, a 127° corner and a free end, near and far, noon, reverse and dusk, all three finishes, each tier forced, mip stress renders.

Measured in the consumer (its figures, December 2026, at 1080p with a 75° vertical FOV; not measured here):

- Switch and cull distances: `LOD1` from 7.7 m, `LOD2` from 15.4 m, `LOD3` from 30.9 m, drawn out to 500 m (LOD review).
- Mips: built by its renderer from the PNGs as shipped, not repacked.
- The kit's cutout under its renderer: drawn with a dither rule that preserves coverage, reading the sidecar's `cutout` block, it holds 16.7–18.0 % of a test fence wall solid from 10 to 150 m (the tile's mip-0 coverage is 0.1797), where a plain alpha test at the shipped 0.33 keeps 15.6 % at 10 m, 0.01 % at 25 m and nothing beyond (`verkkoaita_panel`'s notes); the post has no cutout.
- Shadows through the mesh: the same rule runs in the shadow pass, so the mesh casts a veil-like shadow at any distance.
- Load: about 0.34 M triangles for 100 fenced factory lots seen from 40 m: a triangle count, not frame time or VRAM.

Pending in the consumer: posts placed plumb at the ground on every joint by its placer, anisotropic filtering, frame time, VRAM and the hardware they would run on (not stated).

## Tooling versions

Blender 5.3.0 (hash 02f0899d78e3), headless; the MCP addon was not used. System Python 3 with numpy 2.5.5, scipy 1.18.1, Pillow 13.0.0 for the textures.
