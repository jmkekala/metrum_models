# laituri_straight

## Style brief

The plain dock of a 1950s–60s lakeside cottage: heavy planks laid straight
across three stringers, on pairs of round timber piles driven into the bed,
the outermost pair left standing over the deck to tie a boat to. Home-built
and well used: brown stain worn thin along the middle, piles dark where the
water reaches. No ladder and no railing.

## Category and secondary use

`props/shore/`, a shore piece (CLAUDE.md, Props, Shore pieces). No secondary
use.

## Footprint

- **Plan bounds** (`LOD0`): 1.20 x 7.00 m (glTF x -0.600..0.600, z
  -7.000..0.000), y -1.850..0.600. Every tier has the same.
- **Deck outline** (the sidecar's footprint): the same 1.20 x 7.00 m
  rectangle.
- **Against the 1.8 m figure:** the deck takes one person walking, or two who
  turn aside; the end piles reach just over the knee.

## Construction

- **Pivot:** on the shore line at the middle of the root, on the ground at
  the shore edge. In Blender the dock runs toward `+Y`; nothing lies behind
  `y = 0`.
- **Front:** none authored; the class's frame alone gives its direction.
- **Deck height:** top 0.150 m over the ground at the shore edge, level, no
  step. The consumer sets the height over its own water.
- **Piles:** four pairs, 0.13 m round, axes at x ±0.525 and 1.0, 3.0, 5.0 and
  6.9 m out; feet at y -1.850, 2.0 m under the deck. The end pair rises 0.45
  m over the deck.
- **Parameters** (`laituri_straight_atlas.py`): planks 144 x 45 mm on a 153.8
  mm pitch, 10 mm gaps; stringers 150 x 50 mm at x 0 and ±0.41, so the
  planks reach 165 mm past them and the piles stand in that overhang;
  cross-beams 150 x 50 mm on the piles' landward side.
- **Method:** closed solids that run a few millimetres into each other
  (`scripts/laituri.py` on `scripts/yard_timber.py`'s `Kit`), no booleans.

## Per-tier triangle counts

| Tier | Triangles | Ceiling | What it keeps |
| --- | ---: | ---: | --- |
| `LOD0` | 352 | 600 | the planks as one slab, three stringers, four cross-beams, piles eight-sided, the risen pair's arrises broken |
| `LOD1` | 212 | 250 | the two outer stringers, all cross-beams, piles five-sided |
| `LOD2` | 112 | 120 | the stringers one solid, the two outer cross-beams, piles three-sided |
| `LOD3` | 48 | 48 | one solid with its sides sloping in under the planks' ends; each pile and the end cross-beam four triangles |

The eight piles take most of every tier. On `LOD3` a pile is a three-sided
bar that runs out to a point at the pile's foot: its top and foot stay, and
over the water it is within a few centimetres of its full width.

## LOD review

The consumer switches by screen size, at about 1.8, 4 and 8 times the
largest dimension: 12.6, 28 and 56 m. Reviewed there at 75° vertical FOV,
1920x1080, faces culled from behind, with a water plane 0.40 m under the
deck: from over the water at 1.35 m height oblique, from the side and end-on,
raised 30°, from the shore at 1.6 m and raised over the shore, under two sun
directions.

- **`LOD0`/`LOD1`, 12.6 m:** no visible change.
- **`LOD1`/`LOD2`, 28 m:** the two inner cross-beams go; under the deck they
  read as a slight thinning of the dark band. The end pair keeps its beam.
- **`LOD2`/`LOD3`, 56 m:** the cross-beam by the shore goes, in the bank's
  shade. The end pair keeps its beam as a four-triangle sliver with the beam's
  outline from the water. Every pile, the risen pair, the light plank edge and
  the shade under it stay.

No distance overrides. Cull distance is the consumer's.

## Interior geometry

42 of `LOD0`'s 352 triangles are hidden in the validator's sampled test: the
stringers' top faces and the piles' heads against the planks. They are
closure faces of separate closed solids, kept.

## Known simplifications

- **Painted, not modelled:** the gaps between the planks and their ends along
  the sides, nail heads, knots, drying cracks in the piles.
- **Not modelled:** bolts and pile shoes.

## Texture set

- **Size and density:** one 512 atlas at 64 texels/m on every face,
  supersampled at `atlas.SS` = 4, `atlas.pad()` last, regions 5 px apart.
  Generator: `laituri_straight_atlas.py` on `scripts/laituri.py`.
- **Regions:** the deck from above, a strip that wraps in U on 52 planks in 8
  m; the plank ends and the far tier's side on the same pitch, so gaps run
  on down the edge; the frame timber; two piles opened out, foot to top; flat
  patches for sawn ends.
- **Relief** (`atlas.normal_map()`, OpenGL): 10 mm gaps between planks,
  crowned planks, 4 mm cracks along the piles.
- **Weathering** (`scripts/weathering.py`, moderate): planks bleached and
  their stain worn off along the middle, a little dirt and green toward the
  edges. A pile darkens from y -0.08 to -0.32 and carries a thin green film
  about y -0.24, 0.23 to 0.47 m under the deck, soft enough for the
  consumer's own water level.
- **Mips:** the whole atlas at mips 2 and 3 on `LOD1` at 28 m and `LOD3` at
  56 m: no leaks, the plank lines blend evenly.
- **Unique textures:** 4 PNGs at 512: two albedos, and the ORM and the
  normal map both variants share. No emission.

## Variant list

Two, in the timber of a tarred or stained cottage and its sauna:

- `brown` (default): brown stain, deck (112, 92, 73), worn (132, 117, 99),
  frame (84, 66, 51), piles (92, 77, 62).
- `silvered`: bare timber gone silver grey, deck (136, 132, 124).

Only the albedo differs. `variants.png` is a day-only row of both: the prop
has no light.

## Export

One material, `laituri_straight`, on every tier: albedo to
`baseColorTexture`, ORM to `metallicRoughnessTexture` and
`occlusionTexture`, normal to `normalTexture` at scale 1. The PNGs are
external, each image a `uri` without a `bufferView`; the validator checks
this on every tier. The tiers reference `brown`; `silvered` swaps that one
file. Exported by `asset_build.export_all()`: GLB, +Y up, keep original
textures, no cameras or lights. The facts sidecar (version 4) states no
storeys, dwellings or doors.

Rebuild from the repository root:

```bash
python3 props/shore/laituri_straight/laituri_straight_atlas.py export
blender --background --python props/shore/laituri_straight/build.py
```

`-- facts` rewrites the sidecar alone, from a committed tree; `-- variants`
renders the sheet alone. In `preview.png` and `variants.png` the studio floor
lies at the piles' feet, since a floor at the pivot would hide them.

## Review status

Done here:

- **Validator:** `scripts/validate_asset.py … prop_shore` without a FAIL or
  WARN, the sidecar written from a clean tree.
- **Six views** and both raised corners; the dock at a shore with a water
  plane 0.40 m under the deck and the 1.8 m figure on it, both variants.
- **LOD pairs and mips** as under LOD review and Texture set.
- **Critique round:** the wear along the middle was too faint and the planks
  too even; `LOD3`'s side read darker from above until it sloped in under the
  planks; `LOD2` and `LOD3` had lost the cross-beam between the end piles.

Pending in the consumer: the dock's height over its water, the lake bed's cut
through the piles, how the bank meets the root, switch and cull distances,
its own mip generation and filtering.

## Tooling versions

Blender 5.3.1 (headless, `--background`); no MCP session was used.
