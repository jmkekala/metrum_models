# tyomaakyltti_metsa

## Style brief

The small sign a contractor sets up beside a forest landing's road: a landscape panel
in plain yellow with a thin dark line round it and one dark spruce, on two squared
timber posts. Sound and in use: faded paint with faint runs, greyed posts with drying
checks, splash and a little algae at their feet.

No text, number or mark, and deliberately no road sign: a landscape rectangle with a
tree, unlike the triangular and diamond warning signs.

## Category and secondary use

`props/street_furniture/`, a small prop (`prop_small`). No secondary use.

## Footprint

0.90 m wide, 0.135 m deep, 1.76 m high to the posts' tops, about the 1.8 m figure's
height; the panel from 1.00 to 1.70 m, its middle at the figure's chest. In the
exported frame x ±0.450, y 0 to 1.760, z −0.045 to 0.090.

**Ground contact:** two posts of 0.09 × 0.09 m, centred at x ±0.27.

## Construction

- **Pivot:** on the ground midway between the posts, the centre of the ground contact,
  not of the plan bounds: the panel hangs before the posts. Every tier keeps it and
  `LOD0`'s bounds.
- **Front:** authored; the panel faces Blender −Y, exported +Z.
- Closed solids: two posts with tops sloped 22 mm to the rear, two battens
  0.84 × 0.07 × 0.03 m, and the panel, a folded tray with an 18 mm rim. The battens
  run 3 mm into the posts and 4 mm into the panel. The second post is turned half
  round, so the two differ.

## Per-tier triangle counts

| Tier | Triangles | Band | Split |
| --- | ---: | --- | --- |
| `LOD0` | 108 | 50–300 | posts 56, panel 28, battens 24 |
| `LOD1` | 60 | 12–80 | posts 24, battens 24, panel 12 |
| `LOD2` | 36 | none | posts 24, panel 12 |

- `LOD1`: square posts without the planed arrises; the panel a flat box.
- `LOD2`: saves 24 triangles; the battens are painted on the panel's back.

## LOD review

Exported tiers, Cycles, perspective, 75° vertical FOV, 1920×1080, face-on, oblique,
raised front and raised rear, at about 1.8 and 4 times the 1.76 m height, where a
consumer that switches by screen size does so.

- `LOD0`/`LOD1` at 3.2 m: the posts' arrises sharpen and the rim behind the panel closes;
  outline, panel and colours stay.
- `LOD1`/`LOD2` at 7 m: at most 3 pixels differ by more than 24 levels, in any view.

Proposed switches: `LOD1` from 3.2 m, `LOD2` from 7 m. Culling is the consumer's.

## Interior geometry

The hidden-surface test reports 10, 6 and 0 triangles (9.3, 10.0 and 0 %): the battens'
faces against the panel and in the posts, closure faces.

## Known simplifications

The bolts, the border and the spruce are painted. The posts end at the ground.

## Texture set

One 256 sheet at 128 texels/m, twice the catalog's 64: at 64 the spruce would be 24
texels wide. Supersampled 4 × 4 (`atlas.SS`), `atlas.pad()` last; 195 of 256 rows used.

- `post` and `batten`: strips with U along the timber and V round it. A post's U is its
  height, so the splash stays at its foot.
- `face` and `back`: the panel's two sides; patches for ends and the rim.

Relief: arrises 3 mm, drying checks 4 mm, bolt heads 4 mm. Three unique 256 PNGs: one
albedo, ORM and normal map.

Mip 3 rendered on `LOD2` at 14 m, coarser than that distance samples: the line round the
panel fades and the spruce blurs to a dark cone; panel, posts and back keep their tones.

## Variant list

- `yellow` (default and only): a slightly faded yellow panel. A site sign has one colour.

## Export

One material, `tyomaakyltti_metsa`, on every tier: albedo, ORM (occlusion and
metallic-roughness) and normal map as external PNGs. No facts sidecar, as street
furniture.

    python3 props/street_furniture/tyomaakyltti_metsa/tyomaakyltti_atlas.py export
    blender --background --python props/street_furniture/tyomaakyltti_metsa/build.py

The first step writes the textures (system Python with scipy and Pillow), the second the
tiers, `preview.png` and `source.blend`. One unlit variant, so no `variants.png`.

## Review status

Done here:

- `scripts/validate_asset.py ... prop_small`.
- Front and rear three-quarter views beside a 1.8 m figure; a larger spruce and a less
  orange yellow after critique.
- Adjacent tiers and mip 3 (LOD review, Texture set). Every solid's volume checked
  outward by the build.

Pending in the consumer: switch and cull distances, its own mip generation and
filtering, texture compression.

## Tooling versions

Blender 5.3.1, headless, on the CPU; the MCP addon was not used. System Python with
numpy, scipy and Pillow for the atlas.
