# lauta_aita_post

## Style brief

The board fence's square post: 95 × 95 mm painted timber with a low bevelled top, 1.24 m high, 4 cm over the bays' cap. It stands on every joint axis of the kit's bays (`lauta_aita_panel`, `lauta_aita_panel_half`), at every corner and at every free end.

A Finnish house yard's fence of the 1980s to today: closed vertical boards, board on board, 1.20 m high under a flat cap, two rails on the yard side, opaque paint. Square posts carry it, set in the ground with only the timber showing. The consumer lays it along a lot's edges of any length at any angle: bays scaled 0.8–1.2 along their length, sheared to follow a slope, a post on every joint, corner and free end.

Generic: no pointed pickets, ornament or maker's detail, no recognisable real fence.

## Category and secondary use

`props/boundary/`, the board fence kit (`lauta_aita_*`): the full bay `lauta_aita_panel`, the half bay `lauta_aita_panel_half` and the post `lauta_aita_post`. No gate piece: an opening is left between two posts. No secondary use.

## Footprint

`LOD0` bounds (glTF): x and z −0.0475 … 0.0475, y 0 … 1.240: 0.095 × 0.095 m in plan, 1.24 m high against a 1.80 m standing figure. The sides rise to 1.225 m, the bevel 12 mm in and 15 mm up to the top. Footprint in the facts sidecar: the same square.

## Construction

Built by `scripts/lauta_aita.py`, shared by the kit; `build.py` names the role (`post`) and nothing else. One closed solid per tier.

- **Pivot (attachment point):** on the ground at the post's axis. Authored: `pivot=(0, 0, 0)`; every tier keeps `LOD0`'s plan bounds.
- **Front:** none. The four sides differ in grain alone.

### Joint rule

All coordinates in these notes are in the exported glTF frame: metres, +Y up, +Z the street side, origin at the pivot. The rule is the chain-link fence's (`verkkoaita_*`), with one addition, the square post's yaw.

- **Joint axes.** A bay's joint axes are the vertical lines x = ±pitch/2 on its centre line (z = 0). A `lauta_aita_post` stands centred on every joint axis, at the ground there, plumb and unscaled. Bays carry no post.
- **Straight joint.** The next bay has the same yaw and its joint axis on the same line. The axis falls in the middle of a gap between two boards (half a gap, 10.8 mm, at each bay's end), so the boards' rhythm runs on behind the post.
- **Corner.** Any angle. The bay stops on the axis and its section lies within 0.045 m of the centre line, less than the post's half width, 0.0475 m: turned about the axis, a bay's end stays inside the post at every angle, at every scale and shear, whatever the post's own yaw. On the inner side of a corner sharper than about 87° the two caps cross just outside the post, at one height (about 3 cm outside at 60°).
- **The post's yaw.** The post is square, so it looks right turned with the line it stands in; at a corner, with either bay. The sidecar has no key for it.
- **Free end.** A post on the open joint axis.
- **Scale.** 0.80–1.20 along x about the pivot: a full bay spans 1.60–2.40 m, a half 0.80–1.20 m, and the boards read as 116–174 mm wide.
- **Shear.** y += k x with |k| ≤ 0.15, after the scale. Boards stay plumb, cap and rails rake with the slope. The cap climbs 1 cm over the post's half diagonal at the most, 1.5 cm under the post's bevel.
- **Side.** The boards face the street (+Z), the rails the yard.

The sidecar states this in `line` (`model_facts.LINE_KEYS`): `role` `post`, `pitch_m` 0, `joints_x` [0], `joint_rule` `post`, `post_diameter_m` 0.095, `scale_x` [1, 1], `shear_max` 0. **The post is square: `post_diameter_m` is its side**, its plan size along the line, and the width of the circle inscribed in it; its corners reach 0.067 m from the axis.

## Per-tier triangle counts

| Tier | Triangles | Ceiling (`prop_boundary`) | |
| --- | --- | --- | --- |
| `LOD0` | 20 | 200 | sides 8, bevel 8, top 2, foot 2 |
| `LOD1` | 20 | 120 | the same |
| `LOD2` | 12 | 80 | a plain box to 1.24 m |
| `LOD3` | 12 | 48 | the same |

Far below the ceilings: a post is a box.

## LOD review

The switches are the rule of thumb's, about 1.8, 4 and 8 times the largest dimension, not measured in the consumer: for the bays (both, by the full bay's 2.0 m) `LOD1` from 3.6 m, `LOD2` from 8 m, `LOD3` from 16 m; for the post (1.24 m) 2.2, 5 and 9.9 m. Reviewed at a 75° vertical FOV, 1920 × 1080, on a straight run of mixed bays with one tier forced at a time, face-on and 50° oblique from eye level on both sides, noon and reverse sun.

The bevel goes at `LOD2`, where it is about 2 px high. In the pairs rendered with the bays (`LOD1` → `LOD2` at 8 m) the fence's mean luminance moves 0.1 % or less. The test line (`scripts/review_fence_line.py --family lauta_aita`) shows the post on straight joints, a 127° corner, a 15 % slope and a free end.

## Interior geometry

The foot is the solid's closure face, on the ground, kept. When laid, the bays' ends stand inside the post.

## Known simplifications

- Nothing of the post's footing or shoe shows; the real ones stand in the ground or on a steel shoe near it.
- No fixings between the rails and the post.

## Texture set

One 512 × 512 set for the kit, painted once per piece by `scripts/lauta_aita.py export` and byte-identical in the three pieces' `export/`. Supersampling `atlas.SS` = 4, box-filtered in linear light; `atlas.pad()` last.

- **Density: 96 texels/m**, a deliberate deviation from 64. A board's step is then 16 px and its gap 2 px, on the mip grid down to mip 4, so all gaps filter alike; at 64 a step is 10.67 px and the 1.4 px gaps come out uneven, in threes.
- **Regions** (x, y, w, h in px, y up; 16 px gutters): `front` (224, 121, 192, 120), the street face with its gaps and the shaded strip under the boards; `layer` (16, 257, 192, 120), the back layer as `LOD0`'s modelled gaps show it; `back` (16, 121, 192, 120), the yard face with its rails; four post sides, 10 × 120 each; strips that wrap in U, V round the section, for the cap (rows 15–38) and the rails (rows 54–81); four 8 px patches (board edges, hidden ends, the post's top and bevel). Rows 393 and up are free. A half bay uses the first 6 boards of each face.
- **One painting for every tier.** `LOD0`'s board fronts sample the same `front` texels as the far tiers' panel, and the painted rails lie wholly behind the solid ones, so nothing shifts at a switch.
- **Gaps** are the paint at 0.18 of its linear level, set so that `LOD1`'s painted gaps weigh what `LOD0`'s modelled ones do in sun and in shade; never black. The strip under the boards is one dark earth tone, sRGB (36, 34, 29).
- **Relief** in the normal map: boards' rounded arrises 2 mm, gaps 4 mm (street) and 6 mm (yard), painted rails 12 mm: all kept low, as the nearer tiers model the depth.
- **Weathering** (`scripts/weathering.py`, moderate): algae and soil splash at the boards' feet, faint runs under the cap, the cap's and post tops' paint faded, and worn through in short lengths along the cap's edges.
- **ORM:** roughness about 0.72 on paint, 0.76 on the cap, 0.84–0.95 in the recesses; metallic 0.

### Mip review

Mean linear luminance of the street face at mips 1–5, sampled bilinearly, against mip 0: 0.0, −0.1, −0.2, −0.6 and −1.4 %; of the yard face 0.0, 0.0, −0.1, −0.8 and −2.2 % (the same in all three colours), so the fence does not darken with distance. At the consumer's camera mip 1 begins at about 15 m, mip 2 at 29 m, mip 3 at 59 m and mip 4 at 117 m, face-on. Whole-atlas mips (`scripts/review_atlas_mips.py`) on `LOD3`, face-on and oblique, mip 1 at 15 m, 2 at 30 m, 3 at 60 m and 4 at 117 m, against the full atlas supersampled: mean luminance within ±1.1 %, no moiré; the gaps fade out evenly between 30 and 60 m, and no colour leaks between regions.

### Inventory

5 PNGs at 512: three albedos, ORM, normal map. The same bytes in all three pieces.

## Variant list

Three opaque paints, on boards, rails, cap and posts alike:

- `dark_grey` (default): sRGB (84, 86, 88), the contemporary choice.
- `red_brown`: (106, 57, 45), the older yards' red.
- `light_grey`: (140, 141, 136), muted, never white.

They share the ORM and the normal map. Three, as boundary pieces may carry: a fence is painted with its house.

## Export

One material, `lauta_aita_post`, on every tier: albedo → `baseColorTexture`, ORM → `metallicRoughnessTexture` and `occlusionTexture`, normal → `normalTexture` at scale 1, all external PNGs with no `bufferView`. Opaque, no cutout, no emission (`night_lit=False`); `variants.png` is the day row of the three paints. glTF export by `asset_build.export_all()`: GLB, selection only, +Y up, modifiers applied, keep original textures, no cameras or lights.

Rebuild from the repository root:

```bash
python3 scripts/lauta_aita.py export props/boundary/lauta_aita_*
blender --background --python props/boundary/lauta_aita_post/build.py
blender --background --python props/boundary/lauta_aita_post/build.py -- facts
```

Facts sidecar `export/lauta_aita_post.model.json`: version 4, hero false, dwellings 0, no doors or storeys, the footprint and `line` above, bounds from `LOD0`.

## Review status

Done here:

- `scripts/validate_asset.py … prop_boundary`: 0 FAIL, 0 WARN from a clean tree.
- Six views and eye-level views of `LOD0` with a 1.8 m figure (`six_post`), the catalog preview, `variants.png`.
- The kit's test line, tier pairs at the switches, mip renders, and the fence round a small house from the street, raised and from the yard, in all three colours.

Renders in `review/night_2026_12_21/fence/`.

Pending in the consumer: the real switch and cull distances, scale, shear and the post's yaw applied by its placer, its mip chain and anisotropic filtering, the ground or grass against the shaded strip at the foot, frame time and memory.

## Tooling versions

Blender 5.3.1 (build 2026-12-13), headless; the MCP addon was not used. System Python 3 with numpy 2.5.5, scipy 1.18.1, Pillow 13.0.0 for the textures.
