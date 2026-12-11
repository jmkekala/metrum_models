# omenapuu_nuori

## Style brief

A younger, tidier Finnish yard apple tree of a 1970s–80s planting, still in
good shape: a short trunk about 17 cm across, a central leader that has not
been lost, and four regular scaffold limbs from about 0.75–0.9 m. The crown is
rounder and denser than the old trees', not yet spread wider than it is
tall by much, with few gaps and a single water sprout. Foliage in clumps at
the branch ends making an outer shell, bare inner wood. Late summer:
red-striped apples, mostly on the outer and lower crown. Bark grey to
grey-brown, less scaly than an old tree's, some silvery patches and lichen;
young shoots reddish-brown. Moderate weathering, no neglect. A member of
the `omenapuu` family beside `omenapuu_vanha` (the default) and
`omenapuu_kalteva`.

## Species and form

- Malus domestica, a seedling-rootstock yard tree some 40 years old;
  family `omenapuu` (`scripts/omenapuu.py`), members `omenapuu_vanha`,
  `omenapuu_kalteva` and `omenapuu_nuori` (this).
- Form: a round, dense dome on a near-plumb trunk.
  - Trunk: 2° off plumb, 0.9 m to the fork.
  - Limbs: a central leader (4–12° from the vertical) and four scaffold
    limbs at 42–48° from the vertical, rising to 62–68°, about 90° apart,
    leaving the trunk at 0.74–0.9 m.
  - Smaller wood: 30 laterals and one water sprout.
  - Crown: a near-round envelope; 4 % of the clump sites left out as gaps,
    against 22 % on `omenapuu_kalteva`.
- Fruit: the red-striped cultivar (`apple_red`, `fruit_red`).
- Designed from researched Finnish and Swedish yard and orchard apple trees;
  a generic composite, not any one tree.

## Dimensions

- Height 3.50 m (target 3.5).
- Crown widths 3.75 m (x) and 3.74 m (y), against a target of 3.8.
- Crown base 1.16 m: the lowest card.
- Trunk radius at the ground 0.130 m with the flare (0.085 m just above
  it, so 17 cm across), 0.074 m at the fork. The fork is at 0.9 m.
- Five limbs with the leader, 30 laterals, one water sprout, 73 leaf clumps
  of 5–8 card pairs.
- 26 apples on `LOD0`, each 7 cm across.
- Against the figures:
  - The 1.8 m standing figure and the 1.1 m child stand under the crown
    beside the trunk; the adult's head is among the lowest clumps at the
    crown's edge, as under a young tree.
  - The headroom annulus (0.4–1.0 m from the pivot's axis, below 1.85 m)
    holds only the trunk and the limbs.
  - Checked in the six views and an eye-level view on every tier.
- Sidecar footprint: the stem's hull at the ground, radius 0.130 m.

## Construction

- Built by `scripts/omenapuu.py`'s shape grammar from this member's `SHAPE`
  (plain numbers in `build.py`), through the kit `scripts/vegetation.py`.
  - The crown's envelope is an ellipsoid (centre 2.0 m, radii scaled to
    the target height and width).
  - 210 clump sites over its outer shell (Fibonacci directions, jittered,
    4 % left out as gaps, none below 1.55 m or near the trunk at head
    height).
  - The leader grows straight up to the shell's top; the scaffold limbs
    and laterals grow toward the shell (cubic curves that arch up high in
    the crown and droop a little low in it).
  - Each site is a clump of 5–8 leaf card pairs tangent to the shell and
    facing outward.
- **Wood:** closed tapered tubes (`Plant.tube()`), U once round on a bark
  band.
  - The trunk is a 10-sided tube with a root flare (radius 0.085 m plus a
    0.045 m flare) and a rounded knob inside the fork.
  - Limbs and the leader have 6 sides on `LOD0`, laterals and the sprout 3.
  - The tip of every tube is capped on the `cap` cell.
  - The trunk is cut by the ground at z = 0.
- **Card pairs:** back-to-back faces 0.5 mm apart (`Plant.card()`),
  normals bent outward from the crown per corner (the kit's), and crown
  occlusion in `COLOR_0` RGB from the kit's sky rays.
- **Fruit:** on `LOD0`, 26 apples as closed spheres on the opaque material
  (4 segments x 3 rings, 12 triangles each, squashed 0.92), weighted
  toward the outer and lower crown under the clumps. Below `LOD0` they are
  crossed card pairs on the fruit cell, one pair per apple-bearing clump on
  `LOD1` (21), none from `LOD2`. The cell is `fruit_red` here.
- **Pivot:** on the ground at the trunk's base centre, one for every tier;
  no front (the consumer yaws it).
- **Headroom:** the layout check keeps everything but the trunk and limbs
  out of an annulus 0.4–1.0 m from the trunk's axis below 1.85 m, so a
  person can stand under the crown beside the trunk.
- `check_layout()` also holds the size within 8 % of the target, no branch
  below 0.3 m and no apple below 0.5 m.

## Wind data

Wind version 1 (CLAUDE.md, Vegetation), as exported:

- `COLOR_0` A, sway:
  - 0 at the trunk's base, rising to 0.02 at its top;
  - limbs (the leader too) from their joint's value to 0.40 at the tip;
  - laterals and sprouts to 0.66 at the tip;
  - leaf cards 0.62–0.80 at the top, their base at the branch's value there;
  - apples take their clump's branch value;
  - `LOD3`'s far cards run 0 at the ground to 0.45 at the top.
- `COLOR_0` RGB: crown occlusion on cards, 0.80–1.00
  (`vegetation.OCCLUSION`): on `LOD0` 0.802–1.00, mean 0.829; mean 0.889 on
  `LOD2`; 1 on `LOD3`'s far cards. 1 (no tint) on wood and fruit.
- `TEXCOORD_1` U, branch phase: one value per limb, shared by everything
  growing from it (its laterals, sprouts, cards and apples); the trunk 0.
- `TEXCOORD_1` V, flutter: 0 on wood and fruit; on cards 0.15 at the base
  to 1.0 at the tip (`LOD2` to 0.5, `LOD3` 0), authored as 1 − v and read
  back from the exported accessor by the validator.

## Per-tier triangle counts

Both card faces counted (the validator's first-mesh count is the opaque
material alone; the sidecar's are the whole tier).

| Tier | Triangles | Ceiling | Opaque (wood + fruit) | Card pairs |
| --- | ---: | ---: | ---: | ---: |
| `LOD0` | 3,460 | 4,000 | 1,736 (26 apples = 312) | 431 |
| `LOD1` | 992 | 1,200 | 368 | 156 (21 crossed fruit pairs among them) |
| `LOD2` | 246 | 250 | 126 | 30 |
| `LOD3` | 24 | 24 | 8 (the trunk to the fork, 3 sides) | 4 |

- The tiers are as `omenapuu_vanha`'s (the family's grammar).
- `LOD0` is the family's highest: the denser crown has more clumps and
  laterals. `LOD1` is lower than the old trees': its thin wood falls under
  the 3 cm radius that `LOD1` keeps.
- **`LOD2`** has 30 cluster cards, not the family's 35 (`lod2_cards` in
  `SHAPE`): the leader is a fifth limb kept as wood to the fork, and 35
  cards came to 266 triangles.
- **`LOD3`** is three crossed vertical card pairs on `far_dome`, 60° apart,
  standing on the pivot, and a horizontal card on `far_top` at 0.64 of the
  height.
  - The vertical cards are 0.9 of the width the plan box allows
    (`far_scale`), and the top card the whole of `LOD0`'s plan box
    (`far_top` 1.0, against the family's 0.92): the young crown is denser
    than the cells were calibrated on, and these bring its area and tone
    in line with `LOD0`'s (LOD review).
  - The opaque trunk to the fork, 3 sides, at the pivot.

## LOD review

- **Switches** by screen height at 1080p and a 75° vertical FOV, from the
  kit's `SWITCH_PX`:

  | Switch | Screen height | Distance |
  | --- | ---: | ---: |
  | `LOD1` | 150 px | 16.4 m |
  | `LOD2` | 50 px | 49.3 m |
  | `LOD3` | 12 px | 205.2 m |
  | last tier drawn down to | 2 px | about 1,230 m |

- **Renders**, EEVEE in headless Blender 5.3, kept under
  `review/review_2026_12_11_omenapuu/`:
  - Each pair at its switch distance (1920x1080, 75°): eye level
    (camera at 1.6 m), 15° oblique and 35° raised, sun at 50° elevation.
  - Silhouette, round dome, leader and limb pattern hold at every switch.
  - At 150 px `LOD1`'s cluster cards read slightly coarser than `LOD0`'s
    sprays, with the same outline; the apples show as the fruit cells.
  - At 50 px `LOD2` drops the fruit and the laterals; the dome keeps its
    outline and the limbs their fan.
  - At 12 px `LOD3` keeps the crown's place and tone over the trunk.
- **Far-view calibration** against `LOD0`, by coverage-correct
  measurement:
  - Orthographic renders at 100 px/m on a transparent film, from 5 side
    yaws, 3 raised (45°) yaws and straight down, under a high front sun
    and a low back sun.
  - Measured: the covered area (alpha summed, m²) and the premultiplied
    mean colour.
  - This is what a coverage-preserving mip chain keeps as the tree shrinks
    from 12 px to 2 px; box-filtering the image keeps both numbers.

  | View | `LOD3` area vs `LOD0` | `LOD3` green vs `LOD0`, front sun / back sun |
  | --- | ---: | ---: |
  | Side | 4.52 vs 4.25 m² (+6 %) | +14 % / +3 % |
  | Raised 45° | 5.56 vs 5.41 m² (+3 %) | +9 % / −7 % |
  | Top | 5.61 vs 6.28 m² (−11 %) | +11 % / −3 % |

  - Averaged over both suns the far tier is within 1–8 % of `LOD0`'s
    colour and 3–11 % of its area.
  - With the family's far-card sizes (before `far_scale` and `far_top`)
    it was +18 % from the side and −24 % from above.
  - It is flat cards against a deep crown, so it answers the sun more
    strongly than `LOD0` does.
  - `LOD1` is within 7–10 % of `LOD0`'s area and 2 % of its colour;
    `LOD2` within 9–12 % and 7 %.
- The colours above were measured before the leaf grade (Texture set,
  Revision log) and not rendered again. The grade scales the leaf texels
  alike on every tier but lifts the card occlusion most where it was
  deepest, so by the means `LOD0` gains x2.74 (leaf luminance times its
  mean card occlusion), `LOD3` x2.65 (the far cells' texels; its cards
  carry no occlusion) and `LOD2` less than `LOD0`: `LOD3` sits about 3 %
  and `LOD2` about 9 % lower against `LOD0` than stated.
- **Small sizes:** `LOD3` next to `LOD0` and `LOD2` at 12, 6, 4 and 2 px,
  eye level and raised, from the same camera.
  - Blender samples the cutout through plain box-filtered mips, which thin
    `LOD0`'s small leaves; `LOD0` fades there faster than it will in the
    consumer.
  - So the orthographic measure above, not those renders, is the
    acceptance for 12–2 px.
- **Pending in the consumer:**
  - The switches with its coverage-preserving cell mips.
  - Card pairs seen from inside the crown: each pair carries the kit's
    bent outward normal on both faces. In EEVEE, a pair at the far side of
    the crown, seen through a gap, catches a flat grey sky reflection (its
    normal faces away from the camera).
  - Shadows (the consumer's) and wind on the exported weights.

## Known simplifications

- No leaves on the wood itself: every leaf is on a card pair, and the
  `LOD0` clumps leave the inner crown bare.
- Apples on `LOD0` are 12-triangle spheres without stalks; the stalk and the
  cavity are painted on the `apple_red` cell.
- Laterals are 3-sided on `LOD0` and end at the clumps; twigs inside a
  clump are painted on the cards.
- No pruning cuts on the wood: the `cut_stub` cell is unused here.
- No windfall, ladder, tree guard or stake (brief).
- Card pairs carry one normal on both faces (the kit's bent crown normal),
  so a pair at the far side of the crown, seen through a gap, is lit as the
  crown's outside there. In Blender's EEVEE that face, its normal away from
  the camera, picks up a flat sky reflection. Whether the consumer's shader
  does the same is pending (Review status).

## Texture set

Two atlases painted once by `scripts/omenapuu.py` (`atlas.Canvas`,
supersampled `atlas.SS` = 4, box-filtered in linear light) and written
byte-identical into every member's `export/`. Six unique 1024 textures in
all, shared by the family's three members:

- Opaque material: albedo `_albedo_ripe.png`, `_orm.png`, `_normal.png`.
- Cutout material: `_cutout_albedo_ripe.png` (RGBA), `_cutout_orm.png`,
  `_cutout_normal.png`.

### Opaque atlas (1024 RGB)

- **Bark bands**, full height, tiling in V at 256 texels/m (the class's
  deviation from 64). U runs once round each stem, so across U the
  density follows the stem's girth: about 200–300 texels/m on the trunk.
  - `bark_trunk` (x 8–296): grey-brown scaly plates over flaked
    under-bark, silvery patches, lichen, moderate algae and grime;
    plate relief 7 mm.
  - `bark_limb` (312–440): the same, smaller plates, 5 mm.
  - `bark_branch` (456–520): finer plates, 2.5 mm.
  - `bark_shoot` (536–568): smooth reddish-brown young bark with
    lenticels, 0.4 mm.
  - Gutters are padded periodically in U.
- **Cells:**
  - `cap` (600, 8, 120 x 120): a tube's end.
  - `cut_stub` (736, 8): an old saw cut with a callus rim, 4 mm, and
    checks −2 mm; unused on this member.
  - `apple_pale` (600, 144, 128 x 64) and `apple_red` (744, 144): an
    apple's skin round a sphere, about 580 texels/m, the stalk cavity at a
    pole. Only `apple_red` is sampled here.
- **ORM G (roughness):** bark 0.85–0.95, apple skin 0.34–0.36 (its stalk cavity 0.6), cut wood
  0.88–0.92; metallic 0.

### Cutout atlas (1024 RGBA, alpha cutoff 0.5)

Cells, each clear for 4 px inside its rect:

| Cell | Role | Rect (x, y, w x h px) | Card | Texels/m |
| --- | --- | --- | --- | ---: |
| `leaf_a`, `leaf_b`, `leaf_c` | leaf | (8 / 336 / 664, 8, 320 x 320) | `LOD0` sprays, 0.54–0.64 m | 500–590 |
| `cluster_a`, `cluster_b` | leaf | (8 / 384, 336, 368 x 368) | `LOD1` 0.68–0.80 m; `LOD2` 1.15–1.6 m | 460–540; 230–320 |
| `leaf_sprout` | leaf | (760, 336, 96 x 360) | a water sprout's strip, up to 0.18 x 0.69 m | 520 |
| `fruit_pale`, `fruit_red` | fruit | (864, 336 / 496, 152 x 152) | crossed pairs, 0.24 m | 630 |
| `far_dome`, `far_lean` | far | (8 / 368, 712, 352 x 304) | `LOD3`, the whole tree | about 65–70 |
| `far_top` | far | (728, 712, 288 x 288) | `LOD3`, the crown from above | about 60 |

- **Leaves:** ovate, 4–13 cm, toothed, on petioles.
  - Two-tone: dark green tops (sRGB about 69, 108, 47 after the leaf
    grade, painted 46, 74, 30) and pale greyish undersides.
  - A few young leaves; moderate late-summer yellowing and leaf spot.
  - Reddish-brown twigs.
  - Height channel:
    - a 3 mm midrib fold (2 mm on the clusters);
    - veins −0.4 mm;
    - each leaf tilted its own way (slope 0.3–0.8), so a card does not
      mirror the sky as one sheet.
  - ORM G: leaves 0.62–0.75, twigs 0.86.
- **Fruit cells:** three apples hanging from a spur among leaves. ORM G
  on the apples 0.34–0.36.
- **Far cells:** clumps of tiny leaf blobs over a dome, darker in the
  crown's shade, with the trunk and limbs as strokes.
  - Their normals are flat. Their colour and coverage are calibrated to
    `LOD0` (LOD review).
  - These and `LOD2`'s cluster cards are the density deviations below the
    class's 512–1,000 texels/m, drawn only at 50 px and less.
- **Leaf grade:** after painting, the leaf colours (leaf, young leaf,
  underside, yellowing, spot; far leaf, shade and light) are scaled in
  linear light, hue and the palette's variation kept.
  - x2.2 on the leaf, sprout and cluster cells (`LEAF_GAIN`), x2.75 on the
    far cells (`FAR_GAIN`), whose `LOD3` cards carry no `COLOR_0`
    occlusion.
  - Fruit cells, twigs and the far trunk keep their colours.
  - Measured: leaf texels (alpha 0.5 and over, leaf cells) mean linear
    RGB 0.110 0.190 0.052, luminance 0.163; the far cells' texels
    luminance 0.119; leaf luminance times `LOD0`'s mean card occlusion
    0.135.
- **Coverage per cell and mip** (share of texels kept by the alpha test
  at 0.5, mip 0 → 5, sampled bilinearly; the validator's):

  | Cell | mip 0 | 1 | 2 | 3 | 4 | 5 |
  | --- | ---: | ---: | ---: | ---: | ---: | ---: |
  | `leaf_a` | 33 % | 33 % | 33 % | 34 % | 35 % | 35 % |
  | `leaf_b` | 30 % | 30 % | 30 % | 30 % | 30 % | 31 % |
  | `leaf_c` | 28 % | 28 % | 28 % | 29 % | 30 % | 29 % |
  | `cluster_a` | 57 % | 57 % | 57 % | 58 % | 60 % | 67 % |
  | `cluster_b` | 54 % | 54 % | 54 % | 55 % | 56 % | 63 % |
  | `leaf_sprout` | 29 % | 29 % | 29 % | 27 % | 27 % | 16 % |
  | `fruit_red` | 38 % | 38 % | 38 % | 39 % | 46 % | 57 % |
  | `far_dome` | 27 % | 27 % | 27 % | 26 % | 24 % | 22 % |
  | `far_top` | 40 % | 41 % | 42 % | 43 % | 43 % | 39 % |

  - Coverage holds to mip 3 on every cell. The narrow sprout strip and the
    fruit cell drift by mip 5, where the consumer's coverage-preserving
    per-cell mips (its converter builds them) take over.
  - The 0.5 cutoff is kept: no cell thins at the switches where it is
    drawn.
  - The whole sheet's alpha keeps 35 % at every mip.

## Variant list

- `ripe` (default and only): late summer, apples ripe, a little yellowing
  and leaf spot. One variant per family (Vegetation).

## Export

- Four GLBs (`omenapuu_nuori_lod0.glb` … `_lod3.glb`), each one mesh with
  two materials, written by `vegetation.PlantAsset` (`asset_build`'s
  export).
  - `omenapuu_nuori`: opaque, back faces culled; albedo
    `_albedo_ripe.png`, ORM `_orm.png` (bound as metallic-roughness and
    occlusion), normal `_normal.png` at scale 1.
  - `omenapuu_nuori_cutout`: `MASK` at 0.5; albedo
    `_cutout_albedo_ripe.png`, ORM `_cutout_orm.png`, normal
    `_cutout_normal.png` at scale 1.
  - No `doubleSided`. External PNG URIs only, no `bufferView`.
  - Attributes `POSITION`, `NORMAL`, `TEXCOORD_0`, `TEXCOORD_1`, `COLOR_0`;
    no tangents; Draco and meshopt off.
  - The validator traces these on every tier.
- `export/omenapuu_nuori.model.json`, version 4 with the `vegetation`
  block, written by the build from a committed tree.
- Rebuild, from the repository root:

  ```bash
  python3 scripts/omenapuu.py export vegetation/trees/omenapuu_*
  blender --background --python vegetation/trees/omenapuu_nuori/build.py
  blender --background --python vegetation/trees/omenapuu_nuori/build.py -- facts   # sidecar alone, committed tree
  ```

  The first step paints the family's textures once and writes them
  byte-identical into every member's `export/`.

## Review status

Completed here:

- `validate_asset.py -- vegetation/trees/omenapuu_nuori vegetation_tree`:
  0 FAIL, 0 WARN with the sidecar written from a committed tree.
  - Every tier: both materials bound, `MASK` 0.5 on the cutout only, no
    `doubleSided`.
  - Card pairs 431 / 156 / 30 / 4; wood and fruit closed.
  - Wind attributes in range; the V flip read back from the accessor.
  - Plan bounds inside `LOD0`'s grown 10 %.
  - The `vegetation` block measured again.
- The game's `prepare_garden_models.py` accepts the member (run read-only,
  output to a scratch folder).
- The six views (orthographic front, rear, both sides, top; a raised 45°
  aerial) and an eye-level view on every tier, with the 1.8 m figure and
  the 1.1 m child.
- Tier pairs at each switch distance, eye level, oblique and raised.
- `LOD3` beside `LOD0` and `LOD2` at 12, 6, 4 and 2 px.
- The far-view calibration and the coverage per cell and mip (LOD review,
  Texture set).
- Palette: muted greens, grey bark, the red-striped fruit under the leaves; leaf
  spot and yellowing moderate.

Seen in the consumer (2026-12-11, its garden view), left as built by the
owner's choice:

- Pale, low-saturation speckles on sunlit cards, 1.7–4.7 % of the plant's
  pixels, seen from above at 40 m.

Pending in the consumer:

- Coverage-preserving mips at the switches, and the far tier from 12 px
  to 2 px.
- The back face of the card pairs inside the crown (LOD review).
- Wind on the exported sway, phase and flutter; shadows.
- Frame time with yards of trees.

## Tooling versions

- Blender 5.3.0 (02f0899d78e3), headless builds and review renders; the MCP
  addon was not used for this asset.
- System Python 3 with numpy, scipy and Pillow for the textures.

## Revision log

- 2026-12-11: leaf colour brightened in linear light, x2.2 on the leaf,
  sprout and cluster cells and x2.75 on the far cells (leaf texel
  luminance 0.075 to 0.163), and the cards' `COLOR_0` occlusion raised
  from 0.6–1.0 to 0.8–1.0 (`LOD0` mean 0.658 to 0.829): the owner's choice
  after an in-game comparison. Alpha, fruit, bark, the opaque atlas,
  ORMs, normal maps and geometry unchanged.
