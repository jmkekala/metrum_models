# punaherukka_nuori

## Style brief

A young, pruned garden red currant bush (Ribes rubrum) in late summer, as
it stands in a Finnish back yard a few years after planting: an open,
airy vase of mostly upright one- to three-year stems from a narrow clump,
the bare foot plainly visible, only the three oldest stems leaning out and
arching gently, and light fruiting, a few red strigs high on the older
wood. Kept tidy, not neglected: some yellowing and leaf spot of late
summer. The second member of the `punaherukka` family (design C, one bush
per member): it shares the family's atlases with the mature
`punaherukka`, and differs from it in stem count, posture, crown shape
and fruiting rather than in scale.

## Species and form

- Ribes rubrum, red currant, garden form. Kind `shrub`.
- 11 stems from a clump about 0.17 m across (stem spread radius 0.084 m):
  - 3 three-year stems, grey-brown bark, base diameter 16 mm, leaning out
    to an arch at 0.84–0.90 m and tips at 0.74–0.80 m, reaching 0.40–0.46 m
    out: the tip falls only a little below the curve's top.
  - 4 two-year stems, base diameter 12 mm, nearly upright, tops at
    0.86–0.94 m, 0.24–0.32 m out.
  - 4 one-year whips, red-brown, base diameter 9 mm, upright, tops at
    0.90–0.97 m, 0.10–0.18 m out.
- Crown: an open vase, narrow over the foot and widest near the top,
  where the mature bush is a broad dome with its outer wood arching over
  and down.
- Bare foot: no shoot starts below 0.47 m on a stem; the crown's lowest
  card reaches 0.28 m. The stems show between the foot and the crown from
  every side.
- Leaves: palmate, 3–5 lobed, toothed, about 5–7 cm across on reddish
  petioles; dark matt green above, paler beneath; the young wood carries
  the fresh, smaller-leaved shoot cell, the three-year wood some yellowing
  and leaf spot.
- Fruit: 10 strig bunches, 8 of them on the three-year stems high on their
  outer side (from half their length to the tip, above 0.50 m), 2 on
  two-year stems; strigs 8–15 cm, berries 8–12 mm, hanging 3–6 cm clear of
  the stem.

## Dimensions

- Height 1.176 m (`LOD0`).
- Crown 1.234 m (`X`) x 1.187 m (Blender `Y`, exported `Z`), from 0.28 m,
  centred at (0.045, 0.730, 0.071) in the exported frame.
- Plan bounds (exported): `x` −0.572 to 0.662, `z` −0.523 to 0.664.
- Footprint: the hull of the stems at `y` ≤ 0.02 m, about 0.13 x 0.12 m
  round the pivot.
- Against the review figures: the bush comes to the 1.8 m figure's lower
  chest and stands about level with the 1.1 m child's head (Review
  status). Beside the mature `punaherukka` (1.34 m, crown 1.42 x 1.50 m)
  it reads lower, narrower and more see-through.

## Construction

- Pivot: on the ground at the centre of the stem clump; every stem rises
  within 0.09 m of it (`check_layout()`, which also holds 9–12 stems and
  the three-year tips at 0.70–0.85 m), one pivot for every tier. No
  authored front: the consumer turns each bush by a seeded yaw.
- Built by `build.py` with the kit `scripts/vegetation.py` from the family
  layout in `scripts/punaherukka.py`; seed 2311.
- Stems: cubic paths, tubes on the opaque material, 4 sides x 5 segments
  (three-year), 3 x 4 (two- and one-year) on `LOD0`; radii taper with the
  exponent 0.9; capped on the cut-end cell. Each stem carries a wood tint
  0.93–1.0 in `COLOR_0` RGB.
- Side shoots: card pairs on the shoot cells at even arc steps from the
  foot to the tip, 11 per three-year stem, 9 per two-year, 7 per whip,
  leaving the stem within ±1.6 rad of its outward direction and mostly
  pointing up. Cells by age: whips `shoot_d` (85 %) or `shoot_a`;
  two-year `shoot_d` (45 %) or `shoot_a`; three-year `shoot_a`, `shoot_b`
  (yellowing, 25 %) and `shoot_c` (10 %). Three `shoot_e` cards lie near
  level over the whips' tips. Scale 0.68–0.84 (whips x 0.86), shrinking
  12 % toward the tip.
- Strigs: crossed pairs on the strig cells (`strig_a`–`f`), scale
  0.80–0.95.
- Card normals: the kit's bent normal per corner (0.6 outward from the
  crown's centre + 0.4 the face + 0.25 up), the same on both faces.
- `LOD1`: the three-year stems at 3 sides x 3 segments and the two-year
  stems at 3 x 2 (the whips go); 49 cluster cards (every second `LOD0`
  shoot, drawn in to 0.74 of its radius and 0.94 of its height, scaled
  0.50–0.58) on `cluster_a` for the two- and three-year wood and
  `cluster_c`, the young bush's cell, for the whips' shoots; 5 strig
  bunches scaled 1.1.
- `LOD2`: three crossed pairs, `far`, `far_young`, `far`, as wide as the
  crown's narrower plan axis (1.19 m) and as tall as the plant, standing
  on the crown's centre at 4 mm, their facings 120° apart (so the planes
  lie 60° apart) and each foot 1 cm out along its facing; one 3-sided foot
  tube 0.14 m tall (diameters 24 to 18 mm) on the opaque material.
  - The foot offset matters: a card through the crown's centre has no
    outer side, so without it the face term of its bent normal took its
    sign from rounding and the tier's brightness jumped by 45 % between
    otherwise equal builds. The facings round the whole circle balance
    the leans.
  - The mature bush's `far` cell flanks the young bush's: `far_young` alone
    measured 20 % thin and 28 % dark and green (it has no fruit), and the
    pair brings fill, fruit and hue to `LOD0`'s (LOD review). Choosing the
    cells and the placement is how this tier is calibrated: the family
    atlas is fixed, shared byte for byte with `punaherukka`.

## Wind data

Wind version 1 (CLAUDE.md, Vegetation):

- `COLOR_0` A, sway weight: 0 at every stem base, `0.25 f^1.4` along a stem
  (f its arc fraction), so 0.25 at the tips; a little more sway low down
  than the mature bush's `f^1.6`, as the young wood is whippier. A card
  takes its root's sway at its foot and up to 0.04 more at its top, 0.28 at
  most; strigs 0.01 more; the far cards 0 to 0.16; the `LOD2` foot 0 to
  0.005.
- `COLOR_0` RGB: on cards, crown occlusion from sky rays through the
  crown's ellipsoid, mapped to 0.8–1.0 (`vegetation.OCCLUSION`): on
  `LOD0`'s cards 0.827–1.0, mean 0.877, lighter than the mature bush's
  0.848 for the open crown; on `LOD2`'s 0.945–1.0, mean 0.976. On wood the
  stem's tint.
- `TEXCOORD_1` U, branch phase: one random value per stem, shared by its
  tube, shoots and strigs; 0.5 on the far cards.
- `TEXCOORD_1` V, flutter: 0 on wood and strigs; 0.1 at a shoot card's foot
  to 1.0 at its top; 0.4–1.0 on the level cards; 0–0.25 on the far cards.
  Authored as 1 − v for Blender's export; the validator checks the
  exported accessor.

## Per-tier triangle counts

| Tier | Triangles | Ceiling | Cards (pairs, area) | Wood |
| --- | ---: | ---: | --- | ---: |
| `LOD0` | 820 | 1,500 | 120 pairs, 7.71 m² (97 shoots, 3 level, 10 strig bunches x 2) | 340 |
| `LOD1` | 352 | 400 | 59 pairs, 7.43 m² (49 clusters, 5 strig bunches x 2) | 116 |
| `LOD2` | 20 | 60 | 3 pairs, 4.19 m² (far) | 8 |

Both faces of a pair count. `LOD0` is well under its ceiling: the bush is
meant to be open, with fewer stems and fewer shoots than the mature one
(1,490), and nothing is padded.

## LOD review

- Switches by screen height at 1080p and a 75° vertical FOV
  (`px ≈ 703.7 h / d`, h 1.176 m): `LOD1` at 150 px (5.52 m), `LOD2` at
  50 px (16.6 m), stated in the sidecar's `tiers`. `LOD2` is drawn down to
  2 px, about 410 m.
- Pairs rendered at each switch and at 1.2 x its distance, eye level and
  oblique, 75° FOV, 1920x1080, Cycles: `LOD0`/`LOD1` keep the vase, the
  bare foot and the strigs; `LOD1`/`LOD2` keep outline and colour, `LOD2`
  a little more speckled at 50 px and its foot's stems fainter, inside a
  pixel's grain, as on the mature bush.
- Tiers against `LOD0`, Cycles, orthographic side views at four yaws,
  coverage of the plant's height squared and mean linear colour:

  | Render | Coverage | Mean linear RGB |
  | --- | ---: | --- |
  | `LOD0` 384 px, full | 0.272 | 0.0384 0.0395 0.0230 |
  | `LOD0` boxed to 2 px | 0.259 | 0.0375 0.0392 0.0223 |
  | `LOD1` 384 px, full | 0.291 | 0.0354 0.0385 0.0226 |
  | `LOD2` 384 px, full | 0.276 | 0.0406 0.0440 0.0241 |
  | `LOD2` 12 px, mip 4 | 0.251 | 0.0389 0.0439 0.0238 |
  | `LOD2` 6 px, mip 5 | 0.222 | 0.0404 0.0440 0.0240 |
  | `LOD2` 2 px, mip 7 | 0.310 | 0.0428 0.0477 0.0284 |

  The mips were made per cell and coverage-preserving (an alpha scale
  searched so the share at or above the cutoff equals mip 0's), emulating
  the consumer's. `LOD1` is within 7 % of `LOD0`'s coverage and 8 % of
  its colour. At full resolution `LOD2` is within 2 % of `LOD0`'s
  coverage, its colour 5–11 % lighter and a little greener; at 12 and 6 px
  it is 8 % and 18 % below `LOD0`'s coverage, at 2 px 20 % over, much as
  the mature bush's far tier. Pending in the consumer with its own mips.
- The table's colours were measured before the leaf grade (Texture set,
  Revision log) and not rendered again. By the means, the grade lifts
  `LOD0` x2.24 (leaf luminance times its mean card occlusion) and `LOD2`
  x2.32 (the `far_young` cell's luminance x2.26, its stems and berries
  unscaled, times its occlusion x1.02), so `LOD2` sits about 3 % higher
  against `LOD0` than the table says. The consumer's comparison is under
  Review status.

## Known simplifications

- Leaves, shoots and strigs are cards; berries, twigs and petioles are
  painted. No buds, no thorns (the species has none), no roots or ground
  litter.
- Stems are 3- or 4-sided tubes; spurs and side branches are painted on
  the shoot cells.
- `LOD2` shows the family's far cells, `far` among them, from every side:
  its three pairs keep the vase's outline and the colour, not its exact
  shape.
- One season and one look (`ripe`).
- No wind animation here: the data is in the mesh; the motion is the
  consumer's.

## Texture set

- The family's atlases, painted by `scripts/punaherukka.py` (supersampled
  `atlas.SS` = 4) and written into this member's `export/` under its name.
  The six PNGs are byte-identical to `punaherukka`'s (same SHA-256); no
  cell was added or repainted for this member.
- Cutout atlas, 1024 RGBA (`_cutout_albedo_ripe`, `_cutout_orm`,
  `_cutout_normal`). Densities, the class's deviations from 64 texels/m:
  shoot cells 640 texels/m (0.40 m), cluster cells 549 (0.70 m), strig
  cells 800 (0.16 x 0.24 m), the far cells about 215 on the 1.19 m far
  cards.
- Opaque atlas, 512 (`_albedo_ripe`, `_orm`, `_normal`): three bark bands
  at 256 texels/m along V, tiling in V, U once round the stem; a cut-end
  cell. Old bark carries light grime and algae (`weathering.py`).
- Relief in the height channel: leaf blades domed 1.2 mm with veins sunk
  0.4 mm, twigs rounded to their half-width, berries domed to 0.8 of their
  radius, bark to about 2 mm.
- Leaf grade: after painting, the leaf colours (top face, underside,
  veins, spots) are scaled in linear light, hue and the palette's variation
  kept: x2.0 on the leaf and cluster cells (`LEAF_GAIN`), x2.35 on the far
  cells' leaves (`FAR_GAIN`), whose crossed cards carry little `COLOR_0`
  occlusion. Strigs, twigs, stems and berries keep their colours. The gain
  stops at x2.0 so the leaf texels' mean green stays about 0.2 linear.
  Measured on this member's cells: leaf texels (alpha 0.5 and over, leaf
  cells) mean linear RGB 0.149 0.200 0.057, luminance 0.179; the
  `far_young` cell's `mean_rgb` 0.131 0.193 0.052; leaf luminance times
  `LOD0`'s mean card occlusion 0.157.
- ORM: B 0 throughout; G 0.66 leaf, 0.72 underside, 0.30–0.40 fruit;
  0.86–0.92 bark.
- Alpha cutoff 0.5 (`MASK`). Mip 0 coverage of the whole cutout atlas
  0.169. Share kept at the cutoff per cell this member uses, mips 0–6,
  each cell box-filtered on its own:

  | Cell | Size | Kept per mip |
  | --- | --- | --- |
  | `shoot_a` | 256 | 0.207 0.208 0.201 0.195 0.199 0.203 0.250 |
  | `shoot_b` | 256 | 0.210 0.208 0.205 0.198 0.211 0.234 0.188 |
  | `shoot_c` | 256 | 0.162 0.161 0.155 0.149 0.156 0.141 0.062 |
  | `shoot_d` | 256 | 0.126 0.127 0.121 0.119 0.133 0.094 0.000 |
  | `shoot_e` | 256 | 0.138 0.139 0.134 0.133 0.133 0.109 0.062 |
  | `cluster_a` | 384 | 0.244 0.244 0.241 0.238 0.243 0.236 0.250 |
  | `cluster_c` | 384 | 0.124 0.124 0.121 0.119 0.128 0.104 0.056 |
  | `far` | 256 | 0.187 0.186 0.170 0.160 0.125 0.062 0.000 |
  | `far_young` | 256 | 0.156 0.153 0.143 0.108 0.070 0.031 0.000 |
  | `strig_a`–`f` | 128 x 192 | 0.05–0.10 to mip 3, gone by mip 5–6 |

  A plain box-filtered chain thins the strigs and far cells from mip 4;
  the consumer's coverage-preserving mips hold them (LOD review).
- Unique textures: six, 1.8 MB on disk, three 1024 and three 512, the same
  files as `punaherukka`'s.

## Variant list

- `ripe` (default, only): late summer, ripe red fruit.

## Export

- Two material slots on every tier, the same textures on each:
  - `punaherukka_nuori`, opaque, back faces culled: `baseColorTexture`
    `punaherukka_nuori_albedo_ripe.png`, `metallicRoughnessTexture` and
    `occlusionTexture` `punaherukka_nuori_orm.png`, `normalTexture`
    `punaherukka_nuori_normal.png` (scale 1).
  - `punaherukka_nuori_cutout`, `alphaMode` `MASK`, `alphaCutoff` 0.5,
    single sided: `punaherukka_nuori_cutout_albedo_ripe.png`,
    `punaherukka_nuori_cutout_orm.png` (metallic-roughness and occlusion),
    `punaherukka_nuori_cutout_normal.png`.
- Attributes `POSITION`, `NORMAL` (the bent card normals as custom split
  normals), `TEXCOORD_0`, `TEXCOORD_1` (from the UV map `wind_uv`), and
  `COLOR_0` (from the corner `FLOAT_COLOR` attribute `wind`); no other.
  Images external, no `bufferView` (`glb_images.py`).
- Rebuild, from the repository root:

  ```bash
  python3 scripts/punaherukka.py export punaherukka_nuori
  blender --background --python vegetation/shrubs/punaherukka_nuori/build.py
  blender --background --python vegetation/shrubs/punaherukka_nuori/build.py -- facts
  ```

  The first bakes the family's PNGs into this member's `export/` (system
  Python with scipy and Pillow); the second writes the tiers,
  `source.blend`, `preview.png` and the sidecar; the third rewrites the
  sidecar alone from a committed tree.

## Review status

Completed here:

- `validate_asset.py ... vegetation_shrub`: attributes and their ranges,
  flutter 0 on wood and fruit, card pairs, two materials, `MASK` at the
  sidecar's cutoff, every tier's plan within `LOD0`'s grown by 10 %,
  per-cell coverage per mip, the sidecar's vegetation block measured again
  from the files.
- The consumer's garden converter accepts both members together as a
  family (run read-only, output outside both repositories).
- The six PNGs compared by SHA-256 against `punaherukka`'s: identical.
- Six views with a 1.8 m figure and a 1.1 m child; a row of three bushes
  1.6 m apart at seeded yaws, and a mixed row alternating with the mature
  `punaherukka`, eye level and raised 45°; tier pairs at both switches and
  1.2 x, eye level and oblique; `LOD1` and `LOD2` against `LOD0` at 384,
  12, 6 and 2 px with per-cell coverage-preserving mips.
- Cycles renders with transparent bounces raised (to 64–128) so stacked
  cards do not render black.

Seen in the consumer (2026-12-11, its garden view), left as built by the
owner's choice:

- The family's far tier reads about 12 % darker than the near tiers:
  `LOD2` at 40 m against `LOD0` at 10 m.

Pending in the consumer:

- Wind motion from the vertex data, sway scale and phase.
- Its coverage-preserving mips and the far tier at 12, 6 and 2 px against
  the near tiers; the 2 px overshoot recorded under LOD review.
- Shadows of the cards, the tier merge and switching by screen size.
- Compression of the opaque albedo, ORM and normals.

## Tooling versions

- Blender 5.3.0, headless; the Blender MCP was not used.
- Python 3.14.10 with numpy 2.5.5, scipy 1.18.1, Pillow 13.0.0 for the
  atlases.

## Revision log

- 2026-12-11: leaf colour brightened in linear light, x2.0 on the leaf
  and cluster cells and x2.35 on the far cells (leaf texel luminance 0.093
  to 0.179), and the cards' `COLOR_0` occlusion raised from 0.6–1.0 to
  0.8–1.0 (`LOD0` mean 0.753 to 0.877): the owner's choice after an in-game
  comparison. Alpha, berries, stems, the opaque atlas, ORMs, normal maps
  and geometry unchanged.
