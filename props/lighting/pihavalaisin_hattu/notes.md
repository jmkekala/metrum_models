# pihavalaisin_hattu

## Style brief

The yard lamp of a Finnish housing company's paths and parking: a post-top
light, a ribbed plastic cone under a wide flat metal hat, on a stepped
galvanised pole with a hatch near its foot. A common form on
Finnish yards, at a height people walk under. Dulled zinc, dust and leaf stain on the hat,
dirt gathered at the cone's foot, splash and a trace of rust at the ground.

Generic: no maker's mark, number or sticker.

## Category and secondary use

`props/lighting/`, a medium prop (`prop_medium`). No secondary use.

## Footprint

0.58 m across the hat and 3.50 m high, about twice the 1.8 m figure. In the
exported frame x and z ±0.290, y 0 to 3.500.

**Ground contact:** the pole, 0.108 m across: a rectangle of 0.108 x 0.108 m
centred on the pivot. No base plate; the pole stands in the ground.

## Construction

- **Pivot:** on the ground on the pole's axis, also the plan bounds' centre.
  Every tier keeps it and `LOD0`'s bounds.
- **Front:** none, the lamp is round; the painted hatch looks toward Blender
  −Y, exported +Z.
- Two closed solids of revolution. The pole: 108 mm to 1.00 m, a shoulder to
  1.05 m, 60 mm to 3.12 m. The head: holder from 3.08 m, the cone from radius
  0.086 at 3.19 m to 0.158 at 3.40 m, the hat of radius 0.29 to 3.50 m. The
  pole ends 40 mm inside the head.
- The head has corners on both plan axes on every tier, which holds the bounds.

## Per-tier triangle counts

| Tier | Triangles | Band | Split |
| --- | ---: | --- | --- |
| `LOD0` | 282 | 200–800 | sixteen-sided head 222, eight-sided pole 60 |
| `LOD1` | 162 | 40–200 | twelve-sided head 118, six-sided pole 44 |
| `LOD2` | 90 | none | eight-sided head 62, four-sided pole 28 |

`LOD2` saves 72 triangles and keeps every part: a yard shows many lamps far
off, and the lit cone is what reads.

## LOD review

Perspective, 75° vertical FOV, pixels of a 1920x1080 frame, noon sun, each view
face-on, oblique and from above. A consumer that switches by screen size does
so at about 1.8, 4 and 8 times the largest dimension (3.50 m), so adjacent tiers
were compared there: `LOD0`/`LOD1` at 6.3 m, `LOD1`/`LOD2` at 14.0 and 28.0 m.

At 6.3 m the hat's edge loses its 13 mm thickness and a few corners. At 14.0 m
the hat is an octagon 29 px wide and one cone from edge to top; the step in
the pole, the hatch and the cone stay. By night the lit cone has the same
size, colour and height on every tier at 4, 10 and 30 m.

Proposed switches: `LOD1` from 6.3 m, `LOD2` from 14.0 m. Culling is the
consumer's.

## Interior geometry

The hidden-surface test reports 8 triangles a tier (2.8, 4.9 and 8.9 %): the
pole's end inside the holder and the holder's underside round it, closure
faces.

## Known simplifications

The cone is an opaque skin: the lamp inside is a slight shade in its paint.
Ribs, hatch, screws and the hat's caps are painted. The hat's underside is
plain.

## Texture set

One 512 sheet at 128 texels/m, twice the catalog's 64, for the cone's ribs and
the hatch. Supersampled 4 x 4 (`atlas.SS`), `atlas.pad()` last; 219 of 512 rows used.

- `lens`: a band that wraps once round the cone in U with 96 ribs.
- `holder` and `rim`: strips round the head. `hat` and `below`: discs.
- `pole`: U is height, V half the girth, laid twice and mirrored, so it has no
  seam and the hatch shows once.

Relief: ribs 2.5 mm, hatch 2 mm proud with a 2 mm joint, the hat's pressed edge
1.6 mm, its caps 5 mm. Five unique 512 PNGs: two albedo; ORM, normal map and
emission shared.

Mips 2 to 4, of the whole atlas, rendered on `LOD0`, `LOD1` and `LOD2` at the three
switch distances, each two or more levels coarser than that distance samples
(mip 2 falls due at about 22 m, mip 3 at 44 m, mip 4 at 88 m). The ribs and the
hatch's joint average out at mip 2; the cone, the hat and the pole keep their
own tones to mip 4.

## Glazing treatment

The cone is translucent ribbed plastic, not a window, so it departs from the
glass band: albedo sRGB 182/183/176 (median), 135 to 203 with the ribs and
dirt; roughness about 0.35, metallic 0. Dark glass would read as an unlit
black cone by day, which such a lamp never is. `scripts/glazing.py` is not
used; there is no room behind it.

## Variant list

- `zinc` (default): galvanised pole, grey hat and holder.
- `black`: pole, hat and holder painted black.

The cone is the same in both.

## Night lighting

`pihavalaisin_hattu_emission.png` is bound on every tier with the emission
factor zero, so the lamp ships unlit. Only the cone is lit; every other texel is
black. The mask holds the light's own colour, a slightly warm white (linear
1.0, 0.80, 0.55 at its brightest, sRGB 254/230/195), brightest at mid-height
and fading to its foot and head with the ribs showing. The validator reports it
as a coloured luminous fixture, not as glazing.

Reference lit factor (1, 1, 1): the colour is in the mask. One control for the
whole lamp. `variants.png` shows the night row with that factor, camera and
exposure as in the day row. No light source stands in the preview; the glow on
the hat's underside is the renderer's from the emissive surface.

Pending in the consumer: the light it casts, brightness against its night
exposure, glow, and whether a distant cone keeps a pixel.

## Export

One material, `pihavalaisin_hattu`, on every tier: albedo to `baseColorTexture`,
ORM to `metallicRoughnessTexture` and `occlusionTexture`, the normal map to
`normalTexture` at scale 1, emission to `emissiveTexture` with the factor zero. Read back from all three `.glb`
files: external PNGs, no `bufferView` on an image, opaque, single-sided, no
custom attribute. The tiers reference the default albedo; another variant is
the same mesh with that one file swapped. No facts sidecar.

    python3 props/lighting/pihavalaisin_hattu/pihavalaisin_atlas.py export
    blender --background --python props/lighting/pihavalaisin_hattu/build.py

The first step writes the textures (system Python with scipy and Pillow), the
second the tiers, `preview.png`, `variants.png` and `source.blend`; with
`-- variants` it renders `variants.png` alone. Export options are
`asset_build.export_all()`'s.

## Review status

Done here:

- `scripts/validate_asset.py ... prop_medium`: 0 FAIL, 0 WARN.
- Six views beside a 1.8 m figure, an eye-level view and close views; one
  critique round with fixes.
- Adjacent tiers at the three switch distances (LOD review).
- Mips 2, 3 and 4 against the full-size textures, noon light, default variant
  (Texture set).
- Every tier's `.glb` read back: each loose solid closed and facing outward,
  plan bounds and ground level the same on every tier, bindings traced.
- `preview.png` and `variants.png` looked at.
- Lit on all three tiers, from the exported files, at 4, 10 and 30 m by night;
  unlit in the tier views.

Pending in the consumer: switch and cull distances, its own mip generation and
filtering, texture compression, the night look.

## Tooling versions

Blender 5.3.1 (hash 6dba84d904e6), headless, `-t 4`, Cycles on the CPU; the MCP
addon was not used. System Python 3.14.10 with numpy 2.5.5, scipy 1.18.1 and
Pillow 13.0.0 for the atlas.
