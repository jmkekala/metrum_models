# punaherukka

## Style brief

A mature garden red currant bush (Ribes rubrum) in late summer with ripe
fruit, as it stands in a Finnish back yard behind a house: a loose
vase-shaped bush of a dozen-odd stems from one root clump, the old wood
arching outward under its load, a younger upright core, a bare foot and a
waist above it, dark matt leaves and red strigs hanging on the outer and
lower crown. Well kept, not pruned to a shape: some yellowing and leaf spot
of late summer, no neglect. Design C of the owner's choice: one bush per
member, this one the full-grown member of the `punaherukka` family; its
young sibling `punaherukka_nuori` shares the atlases and is not built yet.

## Species and form

- Ribes rubrum, red currant, garden form. Kind `shrub`.
- 14 stems from a clump about 0.22 m across (stem spread radius 0.106 m):
  - 5 old outer stems, grey-brown peeling bark, base diameter 21 mm,
    arching to an apex at 0.92–1.0 m and over to tips at 0.62–0.82 m,
    reaching 0.44–0.50 m out.
  - 4 middle-aged stems, base diameter 14 mm, tops at 0.92–1.02 m.
  - 5 young upright core stems, red-brown, base diameter 10 mm, tops at
    1.02–1.12 m.
- Bare foot: no shoot starts below 0.36 m on a stem; the crown's lowest
  card reaches 0.26 m on the arching outer wood. A waist above the foot,
  where the stems have not yet spread.
- Leaves: palmate, 3–5 lobed, toothed, about 5–8 cm across on reddish
  petioles; dark matt green above, paler and greyer beneath where a shoot
  turns them; light yellowing and leaf spot on about a third of the shoots.
- Fruit: strigs 8–15 cm long, two to four from one spur, 8–20 berries of
  8–12 mm each, largest at the strig's base; 26 bunches on the old and
  middle wood, outer and lower crown (above 0.40 m, beyond 0.20 m from the
  centre), hanging 4–9 cm clear of the stem.

## Dimensions

- Height 1.341 m (`LOD0`).
- Crown 1.416 m (`X`) x 1.501 m (Blender `Y`, exported `Z`), from 0.26 m,
  centred at (0.070, 0.801, 0.041) in the exported frame: the stems lean
  irregularly, so the crown is off the pivot by about 7 cm.
- Plan bounds (exported): `x` −0.638 to 0.777, `z` −0.710 to 0.791.
- Footprint: the hull of the stems at `y` ≤ 0.02 m, 0.18 x 0.19 m round the
  pivot.
- Against the review figures: the bush comes to the 1.8 m figure's chest
  and stands a little over the 1.1 m child's head (Review status).

## Construction

- Pivot: on the ground at the centre of the stem clump; every stem rises
  within 0.12 m of it (`check_layout()`), one pivot for every tier. No
  authored front: the consumer turns each bush by a seeded yaw.
- Built by `build.py` with the kit `scripts/vegetation.py` from the family
  layout in `scripts/punaherukka.py`; seed 1907.
- Stems: cubic paths, tubes on the opaque material, 4 sides x 6 segments
  (old), 3 x 5 (middle), 3 x 4 (young) on `LOD0`; radii taper from base to
  tip with the exponent 0.8; capped at the tip on the bark band's cut-end
  cell. Each stem carries a wood tint 0.92–1.0 in `COLOR_0` RGB.
- Side shoots: card pairs on the shoot cells, rooted on their stem at even
  arc steps from the foot to the tip (18 per old stem, 14 per middle, 8 per
  young), leaving the stem at ±1.9 rad about its outward direction and
  turned toward the light; beyond an old stem's apex they hang outward.
  Cells by place: young wood `shoot_d` (75 %) or `shoot_a`; older wood
  `shoot_a`, `shoot_b` (yellowing) and, low down, `shoot_c` (drooping, pale
  undersides). Five `shoot_e` cards lie near level over the young tips for
  the view from above. Scale 0.74–0.92 (young x 0.8), shrinking 15 % toward
  the tip.
- Strigs: crossed pairs on the six strig cells, hanging from points on the
  stem's outer side.
- Card normals: the kit's bent normal, per corner (0.6 outward from the
  crown's centre + 0.4 the face + 0.25 up), the same on both faces of a
  pair, so a card that straddles the crown's centre still shades as two
  sides of the crown.
- `LOD1`: the five old stems at 3 sides x 3 segments and three young core
  stems at 3 x 2; 46 cluster cards (every fourth `LOD0` shoot, drawn in to
  0.72 of its radius and 0.92 of its height, scaled 0.62–0.69) on
  `cluster_a` and `cluster_b`; 9 strig bunches scaled 1.1.
- `LOD2`: four crossed pairs on the `far` cell, 1.47 m wide (1.04 x the
  crown's narrower plan axis) and 1.34 m tall, standing on the crown's
  centre at 4 mm, at 45° steps; one 3-sided foot tube 0.14 m tall
  (diameters 28 to 20 mm) on the opaque material, under a pixel at the
  switch.

## Wind data

Wind version 1 (CLAUDE.md, Vegetation):

- `COLOR_0` A, sway weight: 0 at every stem base, `0.25 f^1.6` along a stem
  (f its arc fraction), so 0.25 at the tips. A card takes its root's
  sway at its foot and up to 0.04 more at its top, 0.28 at most; strigs
  0.01 more; the far cards 0 to 0.16; the `LOD2` foot 0 to 0.005.
- `COLOR_0` RGB: on cards, crown occlusion from sky rays through the
  crown's ellipsoid, mapped to 0.8–1.0 (`vegetation.OCCLUSION`): on
  `LOD0`'s cards 0.815–1.0, mean 0.848; on `LOD2`'s 0.942–1.0, mean 0.972.
  On wood the stem's tint.
- `TEXCOORD_1` U, branch phase: one random value per stem, shared by its
  tube, shoots and strigs; 0.5 on the far cards.
- `TEXCOORD_1` V, flutter: 0 on wood and strigs; 0.1 at a shoot card's foot
  to 1.0 at its top; 0.4–1.0 on the level cards; 0–0.25 on the far cards.
  Authored as 1 − v for Blender's export; the validator checks the
  exported accessor.

## Per-tier triangle counts

| Tier | Triangles | Ceiling | Cards (pairs, area) | Wood |
| --- | ---: | ---: | --- | ---: |
| `LOD0` | 1,490 | 1,500 | 243 pairs, 17.73 m² (186 shoots, 5 level, 26 strig bunches x 2) | 518 |
| `LOD1` | 398 | 400 | 64 pairs, 10.24 m² (46 clusters, 9 strig bunches x 2) | 142 |
| `LOD2` | 24 | 60 | 4 pairs, 7.90 m² (far) | 8 |

Both faces of a pair count. `LOD0` spends 65 % on the shoot cards, which
carry the bush's open, layered look; `LOD2` is well under its ceiling
because four crossed pairs already hold the silhouette at 50 px and below.

## LOD review

- Switches by screen height at 1080p and a 75° vertical FOV
  (`px ≈ 703.7 h / d`, h 1.341 m): `LOD1` at 150 px (6.29 m), `LOD2` at
  50 px (18.9 m), stated in the sidecar's `tiers`. `LOD2` is drawn down to
  2 px, about 470 m.
- Pairs rendered at each switch and at 1.2 x its distance, eye level and
  oblique, 75° FOV, 1920x1080, Cycles: `LOD0`/`LOD1` hold the silhouette,
  the waist and the strigs (mean colour within 6 %, coverage within 3 %);
  `LOD1`/`LOD2` keep outline and colour (coverage within 8 % eye level;
  `LOD2` reads a little more speckled at 50 px, inside a pixel's grain).
- Far cell against `LOD0`, Cycles, orthographic side views at four yaws,
  coverage of the plant's height squared and mean linear colour:

  | Render | Coverage | Mean linear RGB |
  | --- | ---: | --- |
  | `LOD0` 384 px, full | 0.351 | 0.0340 0.0347 0.0207 |
  | `LOD0` boxed to 2 px | 0.324 | 0.0320 0.0332 0.0193 |
  | `LOD1` 384 px, full | 0.347 | 0.0326 0.0351 0.0204 |
  | `LOD2` 384 px, full | 0.356 | 0.0330 0.0347 0.0204 |
  | `LOD2` 12 px, mip 4 | 0.304 | 0.0313 0.0341 0.0200 |
  | `LOD2` 6 px, mip 5 | 0.259 | 0.0317 0.0336 0.0201 |
  | `LOD2` 2 px, mip 7 | 0.380 | 0.0373 0.0418 0.0252 |

  The mips were made per cell and coverage-preserving (an alpha scale
  searched so the share at or above the cutoff equals mip 0's), emulating
  the consumer's. At full resolution `LOD2` is within 1 % of `LOD0`'s
  coverage and 3 % of its colour; at 12 and 6 px it is 13 % and 26 % below
  `LOD0`'s coverage at its own colour; at 2 px 17 % over, and about 20 %
  lighter, as the box-filtered cell keeps its lit leaves. Pending in the
  consumer with its own mips.
- The table's colours were measured before the leaf grade (Texture set,
  Revision log) and not rendered again. By the means, the grade lifts
  `LOD0` x2.35 (leaf luminance times its mean card occlusion) and `LOD2`
  x2.22 (the `far` cell's luminance x2.16, its stems and berries unscaled,
  times its occlusion x1.03), so `LOD2` sits about 5 % lower against
  `LOD0` than the table says. The consumer's comparison is under Review
  status.
- Six views, a row of three bushes and the tier pairs are in the review
  folder of the pass (Review status).

## Known simplifications

- Leaves, shoots and strigs are cards; berries, twigs and petioles are
  painted. No buds, no thorns (the species has none), no roots or ground
  litter; the stems meet the ground cleanly and the consumer's ground
  cover hides the join.
- Stems are 3- or 4-sided tubes; spurs and the stems' side branches are
  painted on the shoot cells.
- `LOD2` shows one far cell from every side: its four pairs keep the
  outline, not the asymmetry of the arching old stems.
- One season and one look (`ripe`); no blossom, unripe or bare state.
- No wind animation here: the data is in the mesh; the motion is the
  consumer's.

## Texture set

- Generator: `scripts/punaherukka.py` (family), supersampled `atlas.SS` = 4,
  written into each member's `export/` under the member's name.
- Cutout atlas, 1024 RGBA (`_cutout_albedo_ripe`, `_cutout_orm`,
  `_cutout_normal`): cells, not a tile. Densities, the class's deviations
  from 64 texels/m: shoot cells 640 texels/m (0.40 m), cluster cells 549
  (0.70 m), strig cells 800 (0.16 x 0.24 m), the far cell about 174 on its
  1.47 m card. Cells laid out on a 128 px grid; painting is clipped 2 px
  inside each cell (`check_cells()`); colour under the holes padded from the
  cell (`atlas.cutout()`).
- Opaque atlas, 512 (`_albedo_ripe`, `_orm`, `_normal`): three bark bands
  (old 8–168 px, middle 184–328, young 344–472 in U) at 256 texels/m along
  V, each tiling in V over the full height, U once round its stem (so the U
  density follows the radius), noise periodic per band and padded
  periodically, 8 px gutters; a cut-end cell for stem caps. Old bark
  carries light grime and algae (`weathering.py`).
- Relief in the height channel: leaf blades domed 1.2 mm with veins sunk
  0.4 mm, twigs and petioles rounded to their half-width, berries domed to
  0.8 of their radius, bark ridges and peeling plates to about 2 mm; bark
  normals anisotropic along the stem.
- Leaf grade: after painting, the leaf colours (top face, underside,
  veins, spots) are scaled in linear light, hue and the palette's variation
  kept: x2.0 on the leaf and cluster cells (`LEAF_GAIN`), x2.35 on the far
  cells' leaves (`FAR_GAIN`), whose crossed cards carry little `COLOR_0`
  occlusion. Strigs, twigs, stems and berries keep their colours. The gain
  stops at x2.0 so the leaf texels' mean green stays about 0.2 linear.
  Measured: leaf texels (alpha 0.5 and over, leaf cells) mean linear RGB
  0.157 0.206 0.059, luminance 0.185; the `far` cell's `mean_rgb` 0.118
  0.148 0.041; leaf luminance times `LOD0`'s mean card occlusion 0.157.
- ORM: B 0 throughout; G 0.66 leaf, 0.72 underside, 0.30–0.40 fruit;
  0.86–0.92 bark. R from the painted AO.
- Alpha cutoff 0.5 (`MASK`). Mip 0 coverage of the whole cutout atlas
  0.169. Per-cell share kept at the cutoff, mips 0–6, box-filtered:

  | Cell | Size | Kept per mip |
  | --- | --- | --- |
  | `shoot_a` | 256 | 0.207 0.208 0.201 0.195 0.199 0.203 0.250 |
  | `shoot_b` | 256 | 0.210 0.208 0.205 0.198 0.211 0.234 0.188 |
  | `shoot_c` | 256 | 0.162 0.161 0.155 0.149 0.156 0.141 0.062 |
  | `shoot_d` | 256 | 0.126 0.127 0.121 0.119 0.133 0.094 0.000 |
  | `shoot_e` | 256 | 0.138 0.139 0.134 0.133 0.133 0.109 0.062 |
  | `cluster_a` | 384 | 0.244 0.244 0.241 0.238 0.243 0.236 0.250 |
  | `cluster_b` | 384 | 0.226 0.225 0.219 0.212 0.210 0.188 0.083 |
  | `cluster_c` | 384 | 0.124 0.124 0.121 0.119 0.128 0.104 0.056 |
  | `far` | 256 | 0.187 0.186 0.170 0.160 0.125 0.062 0.000 |
  | `far_young` | 256 | 0.156 0.153 0.143 0.108 0.070 0.031 0.000 |
  | `strig_a`–`f` | 128 x 192 | 0.05–0.10 to mip 3, gone by mip 5–6 |

  A plain box-filtered chain thins the strigs and the far cell from mip 4;
  the consumer's coverage-preserving mips hold them (LOD review).
  `cluster_c` and `far_young` serve `punaherukka_nuori`.
- Unique textures: six, 1.8 MB on disk: three 1024 (cutout) and three 512
  (opaque), shared byte for byte with the family's other member.

## Variant list

- `ripe` (default, only): late summer, ripe red fruit, a third of the
  shoots yellowing.

## Export

- Two material slots on every tier, the same textures on each:
  - `punaherukka`, opaque, back faces culled: `baseColorTexture`
    `punaherukka_albedo_ripe.png`, `metallicRoughnessTexture` and
    `occlusionTexture` `punaherukka_orm.png`, `normalTexture`
    `punaherukka_normal.png` (scale 1).
  - `punaherukka_cutout`, `alphaMode` `MASK`, `alphaCutoff` 0.5, single
    sided: `punaherukka_cutout_albedo_ripe.png`, `punaherukka_cutout_orm.png`
    (metallic-roughness and occlusion), `punaherukka_cutout_normal.png`.
- Attributes `POSITION`, `NORMAL` (the bent card normals as custom split
  normals), `TEXCOORD_0`, `TEXCOORD_1` (from the UV map `wind_uv`), and
  `COLOR_0` (from the corner `FLOAT_COLOR` attribute `wind`); no other.
  Images external, no `bufferView` (`glb_images.py`).
- Rebuild, from the repository root:

  ```bash
  python3 scripts/punaherukka.py export punaherukka
  blender --background --python vegetation/shrubs/punaherukka/build.py
  blender --background --python vegetation/shrubs/punaherukka/build.py -- facts
  ```

  The first bakes the PNGs (system Python with scipy and Pillow); the
  second writes the tiers, `source.blend`, `preview.png` and the sidecar;
  the third rewrites the sidecar alone from a committed tree.

## Review status

Completed here:

- `validate_asset.py ... vegetation_shrub`: attributes and their ranges,
  flutter 0 on wood and fruit, card pairs, two materials, `MASK` at the
  sidecar's cutoff, every tier's plan within `LOD0`'s grown by 10 %, per-cell
  coverage per mip, the sidecar's vegetation block measured again from the
  files.
- The consumer's garden converter accepts the export (run read-only, output
  outside both repositories).
- Six views with a 1.8 m figure and a 1.1 m child; a row of three bushes
  1.6 m apart at seeded yaws, eye level and raised 45°; tier pairs at both
  switches and 1.2 x, eye level and oblique; `LOD2` at 12, 6 and 2 px
  against `LOD0` with per-cell coverage-preserving mips; a day cycle through
  `review_asset.py`.
- Cycles needs its transparent bounces raised (to 128) to render stacked
  cards; at the default 8 the inner cards render black. The review renders
  set it.

Seen in the consumer (2026-12-11, its garden view), left as built by the
owner's choice:

- The far tier reads about 12 % darker than the near tiers: `LOD2` at
  40 m against `LOD0` at 10 m.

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
  and cluster cells and x2.35 on the far cells (leaf texel luminance 0.096
  to 0.185), and the cards' `COLOR_0` occlusion raised from 0.6–1.0 to
  0.8–1.0 (`LOD0` mean 0.695 to 0.848): the owner's choice after an in-game
  comparison. Alpha, berries, stems, the opaque atlas, ORMs, normal maps
  and geometry unchanged.
