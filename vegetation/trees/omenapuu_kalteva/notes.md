# omenapuu_kalteva

## Style brief

An old Finnish yard apple tree that has gone over: a veteran on seedling
rootstock whose trunk leans about 15° and forks low, at about 0.8 m. One main
limb was sawn off long ago and left as a stub, so the crown is lopsided,
drawn out over the lean and gappier than its neighbours, and the cut has
thrown more water sprouts. Foliage in clumps at the branch ends making an
outer shell, sky and bare inner wood between. Late summer: pale
green-yellow Valkea kuulas-type apples, mostly on the outer and lower
crown. Bark dark grey to grey-brown, scaly and flaking, with silvery
patches and lichen; young shoots reddish-brown. Moderate weathering, no
neglect. A member of the `omenapuu` family beside `omenapuu_vanha` (the
default) and `omenapuu_nuori`.

## Species and form

- Malus domestica, an old seedling-rootstock yard tree; family `omenapuu`
  (`scripts/omenapuu.py`), members `omenapuu_vanha`, `omenapuu_kalteva`
  (this) and `omenapuu_nuori`.
- Form: a lopsided, open dome over a leaning trunk.
  - Trunk: 15° off plumb toward azimuth 235° (5° more at the top), forking
    at 0.8 m.
  - Limbs: three main limbs at 34–56° from the vertical; one continues
    the lean, two turn back across it. A fourth was sawn off and is a
    0.32 m stub toward 330°.
  - Smaller wood: 19 laterals and 7 water sprouts, more than the others'.
  - Crown: its envelope is offset 0.8 m over the lean and lopsided toward
    it (`lop` 0.4); 22 % of the clump sites are left out as gaps.
- Fruit: the pale Valkea kuulas-type cultivar (`apple_pale`, `fruit_pale`).
- Designed from researched Finnish and Swedish yard and orchard apple trees;
  a generic composite, not any one tree.

## Dimensions

- Height 4.00 m (target 4.0).
- Crown widths 5.07 m (x) and 4.92 m (y), against a target of 5.0; the
  crown's centre lies about 0.8 m from the pivot over the lean.
- Crown base 1.05 m: the lowest card, on the drooping lean side.
- Trunk radius at the ground 0.214 m with the flare (0.14 m just above
  it), so about 0.27 m across at the fork. The fork is at 0.8 m.
- Three main limbs and a cut stub, 19 laterals, 7 water sprouts, 67 leaf
  clumps of 5–8 card pairs.
- 26 apples on `LOD0`, each 7 cm across.
- Against the figures:
  - The 1.8 m standing figure and the 1.1 m child stand under the crown
    beside the trunk.
  - The headroom annulus (0.4–1.0 m from the pivot's axis, below 1.85 m)
    holds only the trunk and the limbs.
  - Toward the lean the skirt comes down to about 1.1 m; an adult ducks
    there.
  - Checked in the six views and an eye-level view on every tier.
- Sidecar footprint: the stem's hull at the ground, radius 0.217 m.

## Construction

- Built by `scripts/omenapuu.py`'s shape grammar from this member's `SHAPE`
  (plain numbers in `build.py`), through the kit `scripts/vegetation.py`.
  - The crown's envelope is an ellipsoid (centre 2.2 m, offset 0.8 m
    over the lean, lopsided toward it, radii scaled to the target height
    and width).
  - 165 clump sites over its outer shell (Fibonacci directions, jittered,
    22 % left out as gaps, none below 1.5 m or near the trunk at head
    height).
  - The limbs grow toward the shell, the laterals from the limbs to groups
    of sites (cubic curves that arch up high in the crown and droop low in
    it).
  - Each site is a clump of 5–8 leaf card pairs tangent to the shell and
    facing outward.
- **Wood:** closed tapered tubes (`Plant.tube()`), U once round on a bark
  band.
  - The trunk is a 10-sided tube, leaning, with a root flare (radius
    0.140 m plus a 0.070 m flare decaying over 0.13 m) and a rounded knob
    inside the fork.
  - Limbs have 6 sides on `LOD0`, laterals and sprouts 3.
  - The tip of every tube is capped on the `cap` cell.
  - The sawn limb is a 6-sided stub (`LOD0`; 5 on `LOD1`, 3 on `LOD2`)
    closed by the `cut_stub` cell: an old saw cut with a callus rim.
  - The trunk is cut by the ground at z = 0.
- **Card pairs:** back-to-back faces 0.5 mm apart (`Plant.card()`),
  normals bent outward from the crown per corner (the kit's), and crown
  occlusion in `COLOR_0` RGB from the kit's sky rays.
- **Fruit:** on `LOD0`, 26 apples as closed spheres on the opaque material
  (4 segments x 3 rings, 12 triangles each, squashed 0.92), weighted
  toward the outer and lower crown under the clumps. Below `LOD0` they are
  crossed card pairs on the fruit cell, one pair per apple-bearing clump on
  `LOD1`, none from `LOD2`. The cell is `fruit_pale` here.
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
  - limbs from their joint's value to 0.40 at the tip;
  - laterals and sprouts to 0.66 at the tip;
  - leaf cards 0.62–0.80 at the top, their base at the branch's value there;
  - apples take their clump's branch value;
  - `LOD3`'s far cards run 0 at the ground to 0.45 at the top.
- `COLOR_0` RGB: crown occlusion on cards, 0.80–1.00
  (`vegetation.OCCLUSION`): on `LOD0` 0.800–1.00, mean 0.826; mean 0.873 on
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
| `LOD0` | 3,192 | 4,000 | 1,556 (26 apples = 312) | 409 |
| `LOD1` | 1,152 | 1,200 | 516 | 159 (one crossed fruit pair per apple-bearing clump among them) |
| `LOD2` | 234 | 250 | 94 | 35 |
| `LOD3` | 24 | 24 | 8 (the trunk to the fork, 3 sides) | 4 |

- The tiers are as `omenapuu_vanha`'s (the family's grammar), with the cut
  stub kept as wood on `LOD0`–`LOD2`.
- `LOD1` sits nearer its ceiling than the default member's: the lean
  leaves more limb length over 3 cm radius, and 7 sprouts keep their
  strips.
- The laterals were thinned (one per 3.5 clump sites) and the sprouts held
  at 7 to stay under 1,200.
- **`LOD3`** is three crossed vertical card pairs on `far_dome`, 60°
  apart, standing on the centre of `LOD0`'s plan box under the crown, not
  on the pivot.
  - Stood on the pivot, the lean put the crown off the cards' axis, and
    the plan box held them to about half the crown's width.
  - The `far_lean` cell was tried there. Its painted trunk leans across
    the card, so the three crossed copies show three trunks splayed like
    a tripod; the dome's one vertical trunk reads as one.
  - A horizontal card on `far_top` at 0.62 of the height, 0.92 of
    `LOD0`'s plan box, carries the crown from above.
  - The leaning opaque trunk to the fork stays at the pivot, 3 sides.

## LOD review

- **Switches** by screen height at 1080p and a 75° vertical FOV, from the
  kit's `SWITCH_PX`:

  | Switch | Screen height | Distance |
  | --- | ---: | ---: |
  | `LOD1` | 150 px | 18.8 m |
  | `LOD2` | 50 px | 56.3 m |
  | `LOD3` | 12 px | 234.6 m |
  | last tier drawn down to | 2 px | about 1,410 m |

- **Renders**, EEVEE in headless Blender 5.3, kept under
  `review/review_2026_12_11_omenapuu/`:
  - Each pair at its switch distance (1920x1080, 75°): eye level
    (camera at 1.6 m), 15° oblique and 35° raised, sun at 50° elevation.
  - Silhouette, lean, lopsided dome and limb pattern hold at every
    switch.
  - At 150 px `LOD1`'s cluster cards read slightly coarser than `LOD0`'s
    sprays, with the same outline and gaps.
  - At 50 px `LOD2` drops the fruit (two or three pixels each there) and
    the laterals.
  - At 12 px `LOD3` keeps the crown's place over the lean and its tone.
    The lean of the trunk itself, a pixel wide there, is carried by the
    opaque trunk alone.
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
  | Side | 8.00 vs 7.59 m² (+5 %) | +9 % / +14 % |
  | Raised 45° | 8.89 vs 9.16 m² (−3 %) | +3 % / −2 % |
  | Top | 8.43 vs 9.64 m² (−13 %) | +13 % / −4 % |

  - Averaged over both suns the far tier is within 1–5 % of `LOD0`
    raised and from above, and 12 % lighter from the side.
  - It is flat cards against a deep crown, so it answers the sun more
    strongly than `LOD0` does.
  - `LOD1` is within 6–10 % of `LOD0`'s area and 2 % of its colour;
    `LOD2` within 6 % and 7 %.
- The colours above were measured before the leaf grade (Texture set,
  Revision log) and not rendered again. The grade scales the leaf texels
  alike on every tier but lifts the card occlusion most where it was
  deepest, so by the means `LOD0` gains x2.76 (leaf luminance times its
  mean card occlusion), `LOD3` x2.65 (the far cells' texels; its cards
  carry no occlusion) and `LOD2` less than `LOD0`: `LOD3` sits about 4 %
  and `LOD2` about 7 % lower against `LOD0` than stated.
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
  `LOD0` clumps leave the inner crown bare, as the brief asks.
- Apples on `LOD0` are 12-triangle spheres without stalks; the stalk and the
  cavity are painted on the `apple_red` cell.
- Laterals are 3-sided on `LOD0` and end at the clumps; twigs inside a
  clump are painted on the cards.
- The sawn limb is a straight stub with its cut on `cut_stub`, no
  wound wood or rot.
- `LOD3`'s far cards use the upright `far_dome` cell, centred under the
  crown. The opaque trunk at the pivot keeps the lean, but the cards'
  painted trunk stands under the crown's centre, about 0.8 m away. Both
  are a pixel wide at the 12 px switch.
- No windfall, ladder or swing (brief).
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
    checks −2 mm, closing this member's sawn limb.
  - `apple_pale` (600, 144, 128 x 64) and `apple_red` (744, 144): an
    apple's skin round a sphere, about 580 texels/m, the stalk cavity at a
    pole. Only `apple_pale` is sampled here.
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
  | `fruit_pale` | 39 % | 39 % | 39 % | 39 % | 46 % | 58 % |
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

- Four GLBs (`omenapuu_kalteva_lod0.glb` … `_lod3.glb`), each one mesh with
  two materials, written by `vegetation.PlantAsset` (`asset_build`'s
  export).
  - `omenapuu_kalteva`: opaque, back faces culled; albedo
    `_albedo_ripe.png`, ORM `_orm.png` (bound as metallic-roughness and
    occlusion), normal `_normal.png` at scale 1.
  - `omenapuu_kalteva_cutout`: `MASK` at 0.5; albedo
    `_cutout_albedo_ripe.png`, ORM `_cutout_orm.png`, normal
    `_cutout_normal.png` at scale 1.
  - No `doubleSided`. External PNG URIs only, no `bufferView`.
  - Attributes `POSITION`, `NORMAL`, `TEXCOORD_0`, `TEXCOORD_1`, `COLOR_0`;
    no tangents; Draco and meshopt off.
  - The validator traces these on every tier.
- `export/omenapuu_kalteva.model.json`, version 4 with the `vegetation`
  block, written by the build from a committed tree.
- Rebuild, from the repository root:

  ```bash
  python3 scripts/omenapuu.py export vegetation/trees/omenapuu_*
  blender --background --python vegetation/trees/omenapuu_kalteva/build.py
  blender --background --python vegetation/trees/omenapuu_kalteva/build.py -- facts   # sidecar alone, committed tree
  ```

  The first step paints the family's textures once and writes them
  byte-identical into every member's `export/`.

## Review status

Completed here:

- `validate_asset.py -- vegetation/trees/omenapuu_kalteva vegetation_tree`:
  0 FAIL, 0 WARN with the sidecar written from a committed tree.
  - Every tier: both materials bound, `MASK` 0.5 on the cutout only, no
    `doubleSided`.
  - Card pairs 409 / 159 / 35 / 4; wood, stub and fruit closed.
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
- Palette: muted greens, grey bark, the pale fruit under the leaves; leaf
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
  from 0.6–1.0 to 0.8–1.0 (`LOD0` mean 0.652 to 0.826): the owner's choice
  after an in-game comparison. Alpha, fruit, bark, the opaque atlas,
  ORMs, normal maps and geometry unchanged.
