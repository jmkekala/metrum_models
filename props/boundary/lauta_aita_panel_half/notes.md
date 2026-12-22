# lauta_aita_panel_half

## Style brief

One half bay of a painted board fence (*lauta-aita*), 1.00 m between its joint axes, with no post: the posts are their own piece (`lauta_aita_post`), stood on every joint.

A Finnish house yard's fence of the 1980s to today: closed vertical boards, board on board, 1.20 m high under a flat cap, two rails on the yard side, opaque paint. Square posts carry it, set in the ground with only the timber showing. The consumer lays it along a lot's edges of any length at any angle: bays scaled 0.8–1.2 along their length, sheared to follow a slope, a post on every joint, corner and free end.

Generic: no pointed pickets, ornament or maker's detail, no recognisable real fence.

## Category and secondary use

`props/boundary/`, the board fence kit (`lauta_aita_*`): the full bay `lauta_aita_panel`, the half bay `lauta_aita_panel_half` and the post `lauta_aita_post`. No gate piece: an opening is left between two posts. No secondary use.

## Footprint

`LOD0` bounds (glTF): x −0.500 … 0.500, y 0 … 1.200, z −0.045 … 0.045: 1.00 × 0.09 m in plan, 1.20 m high, chest height on a 1.80 m standing figure. The cap sets the plan bounds on every tier.

| Part | z (yard … street) | height y |
| --- | --- | --- |
| Front boards, 6 of 21 × 145 mm at 166.7 mm centres | 0.020 … 0.042 | 0.080 … 1.172 |
| Back layer, closed, its face 22 mm behind the boards' | 0.004 … 0.020 | 0 … 1.172 |
| Rails, 45 × 95 mm | −0.040 … 0.005 | 0.240 … 0.335, 0.900 … 0.995 |
| Cap, 90 × 28 mm | −0.045 … 0.045 | 1.172 … 1.200 |

Footprint in the facts sidecar: the back layer's plan rectangle, the one part that reaches the ground.

## Construction

Built by `scripts/lauta_aita.py`, shared by the kit, with `scripts/yard_timber.py`'s solids and board painters; `build.py` names the role (`panel_half`) and nothing else. Each tier is closed solids joined into one mesh without a boolean, each run 1 mm into the one it is fixed to (5 mm into the cap): a clear millimetre between them let a line of daylight through under the cap.

- **Pivot (attachment point):** on the ground on the bay's centre line, midway between its joint axes. Authored: `pivot=(0, 0, 0)`.
- **Front:** authored. The boards face the street, glTF +Z (Blender −Y); the rails stand on the yard side.
- **No see-through gap.** Between the boards the back layer shows, in shade.
- **The foot.** The boards end 0.08 m over the ground. The back layer runs on down to it, painted there as the dark space under a fence: it closes the view under the boards and gives the bay the ground contact at y = 0 that the sidecar and the validator require. On a slope or in grass the ground may cut it.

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

The sidecar states this in `line` (`model_facts.LINE_KEYS`): `role` `bay`, `pitch_m` 1.0, `joints_x` [−0.5, 0.5], `joint_rule` `post`, `post_diameter_m` 0.095 (the square post's side), `scale_x` [0.8, 1.2], `shear_max` 0.15.

## Per-tier triangle counts

| Tier | Triangles | Ceiling (`prop_boundary`) | |
| --- | --- | --- | --- |
| `LOD0` | 120 | 200 | 6 boards (72), back layer 12, two rails 24, cap 12 |
| `LOD1` | 56 | 120 | the boards as one face over the back layer, an L-profiled solid 20, rails 24, cap 12 |
| `LOD2` | 56 | 80 | as `LOD1` |
| `LOD3` | 24 | 48 | one panel 12, cap 12; the rails and the foot painted |

## LOD review

The switches are the rule of thumb's, about 1.8, 4 and 8 times the largest dimension, not measured in the consumer: for the bays (both, by the full bay's 2.0 m) `LOD1` from 3.6 m, `LOD2` from 8 m, `LOD3` from 16 m; for the post (1.24 m) 2.2, 5 and 9.9 m. Reviewed at a 75° vertical FOV, 1920 × 1080, on a straight run of mixed bays with one tier forced at a time, face-on and 50° oblique from eye level on both sides, noon and reverse sun.

Rendered pairs, the change in mean linear luminance over a stretch of the fence and the RMS difference in 8-bit levels, the worst of the views:

| Switch | Street side | Yard side |
| --- | --- | --- |
| `LOD0` → `LOD1`, 3.6 m | +0.8 %, 4.6 | 0.0 %, 0.0 |
| `LOD1` → `LOD2`, 8 m | −0.1 %, 0.2 (the posts' tops alone) | 0.0 %, 0.1 |
| `LOD2` → `LOD3`, 16 m | +0.9 %, 3.3 | +1.8 %, 7.3 (sun on the yard side) |

- **`LOD0` → `LOD1`:** the boards stay in place and in tone. What is left is parallax: a modelled gap narrows as it is seen from the side, a painted one does not. Six solids of two boards each (120 triangles, the ceiling) were tried and rejected: every other gap then differs from its neighbours, which reads worse than the even painted ones.
- **The strip under the boards** stays recessed through `LOD2`: painted flush it catches the sun and jumps at 4 m. That is the 8 triangles over a plain panel.
- **The rails** stay solid through `LOD2`: with the sun on the yard side their shadows are its strongest lines (RMS 9.7 at 8 m without them).
- **`LOD3`** is reached at 16 m, where the painted rails keep their lines but not the full strength of their shadows: visible in a side-by-side, not a change of outline or colour.

The test line (`scripts/review_fence_line.py --family lauta_aita`): full and half bays at 0.8, 1.0 and 1.2, a 127° corner, a sheared run up a 15 % slope and a free end, tiers by distance, from the street at eye level, raised, from the yard and from 40 m.

## Interior geometry

Kept closure faces, all of closed solids: the boards' backs, 1 mm inside the back layer; the rails' faces, likewise; the tops, 5 mm inside the cap; and the ends, which stand inside the posts when laid. The validator counts 31 of `LOD0`'s 120 triangles hidden, 7 on `LOD1` and `LOD2`, 3 on `LOD3`. A union would remove the boards' backs but split the back layer round every board, for more triangles than it saves.

## Known simplifications

- Board on board is built as front boards before one closed layer; the layer's own boards are painted on its yard face.
- A gap is dark, not see-through: a real fence of this type shows none face-on either, but lets a little light through at an angle.
- Screws are painted dots; no end grain on the boards' tops, which the cap covers.
- The boards widen and narrow with the bay's scale.
- Every full bay carries the same 6 painted boards.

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

One material, `lauta_aita_panel_half`, on every tier: albedo → `baseColorTexture`, ORM → `metallicRoughnessTexture` and `occlusionTexture`, normal → `normalTexture` at scale 1, all external PNGs with no `bufferView`. Opaque, no cutout, no emission (`night_lit=False`); `variants.png` is the day row of the three paints. glTF export by `asset_build.export_all()`: GLB, selection only, +Y up, modifiers applied, keep original textures, no cameras or lights.

Rebuild from the repository root:

```bash
python3 scripts/lauta_aita.py export props/boundary/lauta_aita_*
blender --background --python props/boundary/lauta_aita_panel_half/build.py
blender --background --python props/boundary/lauta_aita_panel_half/build.py -- facts
```

Facts sidecar `export/lauta_aita_panel_half.model.json`: version 4, hero false, dwellings 0, no doors or storeys, the footprint and `line` above, bounds from `LOD0`.

## Review status

Done here:

- `scripts/validate_asset.py … prop_boundary`: 0 FAIL, 0 WARN from a clean tree.
- Six views and eye-level views of `LOD0` with a 1.8 m figure (`six_panel_half`), the catalog preview, `variants.png`.
- The kit's test line, tier pairs at the switches, mip renders, and the fence round a small house from the street, raised and from the yard, in all three colours.

Renders in `review/night_2026_12_21/fence/`.

Pending in the consumer: the real switch and cull distances, scale, shear and the post's yaw applied by its placer, its mip chain and anisotropic filtering, the ground or grass against the shaded strip at the foot, frame time and memory.

## Tooling versions

Blender 5.3.1 (build 2026-12-13), headless; the MCP addon was not used. System Python 3 with numpy 2.5.5, scipy 1.18.1, Pillow 13.0.0 for the textures.
